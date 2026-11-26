"""
create_admin.py
===============
Interactive CLI Setup Tool to Create an Administrator Account.

Security:
- Passwords are never stored in plain text.
- Uses Werkzeug generate_password_hash.
- Accepts command-line arguments for automated setups or prompts interactively.

Usage:
------
Interactive prompt:
    python create_admin.py

Command line flags:
    python create_admin.py --username admin --password MySecurePassword123
"""

import argparse
import getpass
import sys
from pathlib import Path

# Add project root to sys.path
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from database import create_admin_user, get_admin_by_username


def main():
    parser = argparse.ArgumentParser(description="Create a secure admin user for Road Damage Portal")
    parser.add_argument("--username", help="Administrator username", default=None)
    parser.add_argument("--password", help="Administrator password", default=None)
    args = parser.parse_args()

    print("=" * 60)
    print(" Road Damage Detection System - Administrator Setup")
    print("=" * 60)

    username = args.username
    password = args.password

    # Prompt interactively if not passed via arguments
    if not username:
        username = input("Enter admin username [default: admin]: ").strip()
        if not username:
            username = "admin"

    existing = get_admin_by_username(username)
    if existing:
        print(f"\n[INFO] Admin user '{username}' already exists in the database.")
        print("To create a different user, run this script with another username.")
        return

    if not password:
        while True:
            p1 = getpass.getpass("Enter admin password (min 6 characters): ")
            p2 = getpass.getpass("Confirm admin password: ")
            if p1 != p2:
                print("[ERROR] Passwords do not match. Please try again.\n")
                continue
            if len(p1) < 6:
                print("[ERROR] Password must be at least 6 characters long.\n")
                continue
            password = p1
            break

    try:
        admin_id = create_admin_user(username, password)
        print("\n" + "=" * 60)
        print(f"[SUCCESS] Admin user '{username}' successfully created with ID #{admin_id}!")
        print("Password has been securely hashed and stored in SQLite.")
        print("You can now log in at http://127.0.0.1:5000/admin/login")
        print("=" * 60)
    except Exception as exc:
        print(f"\n[ERROR] Failed to create admin user: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()
