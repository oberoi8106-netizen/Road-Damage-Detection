"""
database.py
===========
SQLite Database Management Module for RoadGuard AI System.

Handles:
- Database connection and configuration.
- Automatic table initialization (users, admin_users, reports).
- Safe migrations (adding user_id to reports table).
- Safe parameterized queries to prevent SQL injection.
- Normal user registration, authentication, and retrieval.
- Admin authentication and retrieval.
- Connecting submitted reports to user accounts.
- Per-user dashboard metrics and personal reports retrieval.
- Aggregate statistical calculations for municipal control center.
"""

import json
import re
import sqlite3
from pathlib import Path
from werkzeug.security import generate_password_hash, check_password_hash

# Paths
BASE_DIR = Path(__file__).resolve().parent
INSTANCE_DIR = BASE_DIR / "instance"
INSTANCE_DIR.mkdir(parents=True, exist_ok=True)
DATABASE_PATH = INSTANCE_DIR / "road_damage.db"

# Valid report statuses
VALID_STATUSES = {"Pending", "Under Review", "In Progress", "Repaired", "Completed", "Rejected"}

# Email regex pattern
EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")


def get_db_connection():
    """
    Establish and return a connection to the SQLite database.
    Configures row_factory to sqlite3.Row for dictionary-like access.
    """
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """
    Initialize database tables if they do not already exist.
    Performs safe migrations for existing installations.
    Tables:
    1. users (Citizens / Normal Users)
    2. admin_users (Municipal Officers / Administrators)
    3. reports (Road damage reports linked optionally to users)
    """
    conn = get_db_connection()
    try:
        cursor = conn.cursor()

        # 1. Normal Users Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 2. Admin Users Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS admin_users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 3. Road Damage Reports Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                location TEXT NOT NULL,
                traffic_level TEXT NOT NULL,
                image_filename TEXT NOT NULL,
                annotated_image_filename TEXT NOT NULL,
                damage_detections TEXT NOT NULL,
                damage_count INTEGER NOT NULL DEFAULT 0,
                severity TEXT NOT NULL,
                coverage REAL NOT NULL DEFAULT 0.0,
                repair_priority TEXT NOT NULL,
                priority_reason TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        """)

        # Safe Migration: Check if user_id column exists in reports table
        cursor.execute("PRAGMA table_info(reports)")
        existing_columns = [row[1] for row in cursor.fetchall()]
        if "user_id" not in existing_columns:
            cursor.execute("ALTER TABLE reports ADD COLUMN user_id INTEGER REFERENCES users(id)")
            print("[DATABASE] Safely migrated reports table: added user_id column")

        conn.commit()
        print(f"[DATABASE] Initialized SQLite database successfully at: {DATABASE_PATH}")
    finally:
        conn.close()


# --------------------------------------------------
# NORMAL USER MANAGEMENT
# --------------------------------------------------

def create_user(full_name, email, password):
    """
    Register a new normal user with secure password hashing.

    Parameters:
    -----------
    full_name : str
    email : str
    password : str

    Returns:
    --------
    int: User ID of newly created user.

    Raises:
    -------
    ValueError: If validation fails or email already registered.
    """
    cleaned_name = str(full_name).strip() if full_name else ""
    cleaned_email = str(email).strip().lower() if email else ""

    if not cleaned_name or len(cleaned_name) < 2:
        raise ValueError("Please provide a valid full name (at least 2 characters).")

    if not cleaned_email or not EMAIL_REGEX.match(cleaned_email):
        raise ValueError("Please provide a valid email address.")

    if not password or len(password) < 8:
        raise ValueError("Password must be at least 8 characters long.")

    if not re.search(r"[A-Za-z]", password) or not re.search(r"[0-9]", password):
        raise ValueError("Password must contain at least one letter and one number.")

    existing_user = get_user_by_email(cleaned_email)
    if existing_user:
        raise ValueError("An account with this email address already exists.")

    password_hash = generate_password_hash(password)

    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO users (full_name, email, password_hash)
            VALUES (?, ?, ?)
        """, (cleaned_name, cleaned_email, password_hash))
        conn.commit()
        user_id = cursor.lastrowid
        print(f"[DATABASE] Registered user '{cleaned_name}' <{cleaned_email}> (ID: {user_id})")
        return user_id
    except sqlite3.IntegrityError:
        raise ValueError("An account with this email address already exists.")
    finally:
        conn.close()


def get_user_by_email(email):
    """
    Retrieve user record by email (case-insensitive).
    Returns dict or None.
    """
    if not email:
        return None
    cleaned_email = str(email).strip().lower()
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE email = ?", (cleaned_email,))
        row = cursor.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def get_user_by_id(user_id):
    """
    Retrieve user record by ID.
    Returns dict or None (omits sensitive password hash by default for security).
    """
    if not user_id:
        return None
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT id, full_name, email, created_at FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def verify_user_password(email, password):
    """
    Verify normal user credentials safely using Werkzeug's check_password_hash.
    Returns user dict on success, None on failure.
    """
    user = get_user_by_email(email)
    if not user:
        return None

    if check_password_hash(user["password_hash"], password):
        return {
            "id": user["id"],
            "full_name": user["full_name"],
            "email": user["email"],
            "created_at": user["created_at"]
        }

    return None


def get_all_users():
    """
    Retrieve all registered users with their submitted report counts.
    Used exclusively by municipal administrators.
    """
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 
                u.id, 
                u.full_name, 
                u.email, 
                u.created_at,
                COUNT(r.id) AS report_count
            FROM users u
            LEFT JOIN reports r ON u.id = r.user_id
            GROUP BY u.id
            ORDER BY u.id DESC
        """)
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def get_user_count():
    """Return total count of registered normal users."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM users")
        return cursor.fetchone()[0]
    finally:
        conn.close()


# --------------------------------------------------
# REPORT SUBMISSION & USER LINKING
# --------------------------------------------------

def insert_report(
    location,
    traffic_level,
    image_filename,
    annotated_image_filename,
    damage_detections,
    damage_count,
    severity,
    coverage,
    repair_priority,
    priority_reason,
    status="Pending",
    user_id=None
):
    """
    Save a successfully analyzed road damage report into SQLite.
    Associates the report with user_id if provided.
    Legacy/unassigned reports store user_id as NULL.

    Returns:
    --------
    int: The generated report ID.
    """
    if isinstance(damage_detections, (list, dict)):
        detections_json = json.dumps(damage_detections)
    else:
        detections_json = str(damage_detections)

    if status not in VALID_STATUSES:
        status = "Pending"

    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO reports (
                user_id,
                location,
                traffic_level,
                image_filename,
                annotated_image_filename,
                damage_detections,
                damage_count,
                severity,
                coverage,
                repair_priority,
                priority_reason,
                status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            user_id,
            location,
            traffic_level,
            image_filename,
            annotated_image_filename,
            detections_json,
            int(damage_count),
            severity,
            float(coverage),
            repair_priority,
            priority_reason,
            status
        ))
        conn.commit()
        report_id = cursor.lastrowid
        print(f"[DATABASE] Saved report #{report_id} (user_id={user_id}) for location '{location}'")
        return report_id
    finally:
        conn.close()


def get_reports_by_user(user_id):
    """
    Retrieve all reports submitted by a specific user.
    Strictly isolated for user dashboard to prevent IDOR.
    """
    if not user_id:
        return []
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM reports 
            WHERE user_id = ? 
            ORDER BY id DESC
        """, (user_id,))
        rows = cursor.fetchall()
        reports = []
        for r in rows:
            rep = dict(r)
            try:
                rep["parsed_detections"] = json.loads(rep["damage_detections"])
            except Exception:
                rep["parsed_detections"] = []
            reports.append(rep)
        return reports
    finally:
        conn.close()


def get_user_report_statistics(user_id):
    """
    Compute aggregate counts for a single user:
    - total_reports
    - pending_reports
    - in_progress_reports
    - completed_reports
    """
    if not user_id:
        return {
            "total_reports": 0,
            "pending_reports": 0,
            "in_progress_reports": 0,
            "completed_reports": 0
        }

    conn = get_db_connection()
    try:
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM reports WHERE user_id = ?", (user_id,))
        total = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM reports WHERE user_id = ? AND status = 'Pending'", (user_id,))
        pending = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM reports WHERE user_id = ? AND status = 'In Progress'", (user_id,))
        in_progress = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM reports WHERE user_id = ? AND status IN ('Completed', 'Repaired')", (user_id,))
        completed = cursor.fetchone()[0]

        return {
            "total_reports": total,
            "pending_reports": pending,
            "in_progress_reports": in_progress,
            "completed_reports": completed
        }
    finally:
        conn.close()


# --------------------------------------------------
# ALL REPORTS & ADMIN REPORT MANAGEMENT
# --------------------------------------------------

def get_all_reports(status=None, severity=None, priority=None, search=None):
    """
    Retrieve reports from the database with optional filtering and search.
    Joins user table to provide citizen ownership details.
    Ordered by most recent first.
    """
    conn = get_db_connection()
    try:
        query = """
            SELECT 
                r.*,
                u.full_name AS citizen_name,
                u.email AS citizen_email
            FROM reports r
            LEFT JOIN users u ON r.user_id = u.id
            WHERE 1=1
        """
        params = []

        if status:
            query += " AND r.status = ?"
            params.append(status)

        if severity:
            query += " AND r.severity = ?"
            params.append(severity)

        if priority:
            query += " AND r.repair_priority = ?"
            params.append(priority)

        if search:
            query += " AND r.location LIKE ?"
            params.append(f"%{search}%")

        query += " ORDER BY r.id DESC"

        cursor = conn.cursor()
        cursor.execute(query, tuple(params))
        rows = cursor.fetchall()
        reports = []
        for row in rows:
            rep = dict(row)
            try:
                rep["parsed_detections"] = json.loads(rep["damage_detections"])
            except Exception:
                rep["parsed_detections"] = []
            reports.append(rep)
        return reports
    finally:
        conn.close()


def get_report_by_id(report_id):
    """
    Retrieve a single report by its ID including owner user details if present.
    Returns dict or None.
    """
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 
                r.*,
                u.full_name AS citizen_name,
                u.email AS citizen_email
            FROM reports r
            LEFT JOIN users u ON r.user_id = u.id
            WHERE r.id = ?
        """, (report_id,))
        row = cursor.fetchone()
        if row:
            report_dict = dict(row)
            try:
                report_dict["parsed_detections"] = json.loads(report_dict["damage_detections"])
            except Exception:
                report_dict["parsed_detections"] = []
            return report_dict
        return None
    finally:
        conn.close()


def update_report_status(report_id, new_status):
    """
    Update the processing status of a report.
    Returns True if updated, False if report_id not found or status invalid.
    """
    if new_status not in VALID_STATUSES:
        raise ValueError(f"Invalid status: {new_status}. Must be one of: {VALID_STATUSES}")

    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE reports
            SET status = ?
            WHERE id = ?
        """, (new_status, report_id))
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()


def get_report_statistics():
    """
    Compute aggregate statistics and distribution breakdowns for reports:
    - total_reports
    - pending_reports
    - repaired_reports
    - high_severity_reports
    - critical_priority_reports
    - registered_users_count
    - severity_counts (High, Medium, Low, No damage detected)
    - priority_counts (Critical, High, Medium, Low)
    - status_counts (Pending, Under Review, In Progress, Repaired, Completed, Rejected)
    """
    conn = get_db_connection()
    try:
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM reports")
        total = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM reports WHERE status = 'Pending'")
        pending = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM reports WHERE status IN ('Repaired', 'Completed')")
        repaired = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM reports WHERE severity = 'High'")
        high_severity = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM reports WHERE repair_priority = 'Critical'")
        critical_priority = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM users")
        user_count = cursor.fetchone()[0]

        # Severity breakdown
        cursor.execute("SELECT severity, COUNT(*) FROM reports GROUP BY severity")
        raw_sev = dict(cursor.fetchall())
        severity_counts = {
            "High": raw_sev.get("High", 0),
            "Medium": raw_sev.get("Medium", 0),
            "Low": raw_sev.get("Low", 0),
            "No damage detected": raw_sev.get("No damage detected", 0)
        }

        # Priority breakdown
        cursor.execute("SELECT repair_priority, COUNT(*) FROM reports GROUP BY repair_priority")
        raw_pri = dict(cursor.fetchall())
        priority_counts = {
            "Critical": raw_pri.get("Critical", 0),
            "High": raw_pri.get("High", 0),
            "Medium": raw_pri.get("Medium", 0),
            "Low": raw_pri.get("Low", 0)
        }

        # Status breakdown
        cursor.execute("SELECT status, COUNT(*) FROM reports GROUP BY status")
        status_counts = dict(cursor.fetchall())

        return {
            "total_reports": total,
            "pending_reports": pending,
            "repaired_reports": repaired,
            "high_severity_reports": high_severity,
            "critical_priority_reports": critical_priority,
            "registered_users_count": user_count,
            "severity_counts": severity_counts,
            "priority_counts": priority_counts,
            "status_counts": status_counts
        }
    finally:
        conn.close()


# --------------------------------------------------
# ADMIN AUTHENTICATION
# --------------------------------------------------

def create_admin_user(username, password):
    """
    Create a new admin user with a securely hashed password.
    """
    cleaned_user = str(username).strip()
    if not cleaned_user or len(cleaned_user) < 3:
        raise ValueError("Admin username must be at least 3 characters long.")

    if not password or len(password) < 6:
        raise ValueError("Admin password must be at least 6 characters long.")

    password_hash = generate_password_hash(password)

    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO admin_users (username, password_hash)
            VALUES (?, ?)
        """, (cleaned_user, password_hash))
        conn.commit()
        admin_id = cursor.lastrowid
        print(f"[DATABASE] Created admin user '{cleaned_user}' (ID: {admin_id})")
        return admin_id
    finally:
        conn.close()


def get_admin_by_username(username):
    """Find an admin user by username."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM admin_users WHERE username = ?", (username.strip(),))
        row = cursor.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def verify_admin_password(username, password):
    """
    Verify admin credentials safely using Werkzeug's check_password_hash.
    Returns admin dict on success, None on failure.
    """
    admin = get_admin_by_username(username)
    if not admin:
        return None

    if check_password_hash(admin["password_hash"], password):
        return admin

    return None


def get_admin_count():
    """Return total count of admin users."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM admin_users")
        return cursor.fetchone()[0]
    finally:
        conn.close()


# Auto-initialize database and perform migrations
init_db()
