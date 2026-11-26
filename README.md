# RoadGuard AI: AI-Based Road Damage Detection and Repair Priority System

[![Python](https://img.shields.io/badge/Python-3.14%2B-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Framework-Flask%203.x-black.svg)](https://flask.palletsprojects.com/)
[![YOLOv8](https://img.shields.io/badge/Model-YOLOv8%20Nano-green.svg)](https://github.com/ultralytics/ultralytics)
[![Database](https://img.shields.io/badge/Database-SQLite3-blue.svg)](https://www.sqlite.org/)
[![License](https://img.shields.io/badge/License-Academic%20Capstone-lightgrey.svg)]()

> **Academic Capstone Project — B.Tech Computer Science & Engineering**  
> An automated, end-to-end civic infrastructure management system that leverages Artificial Intelligence (Computer Vision) and multi-criteria rule-based triage algorithms to detect visible road hazards and prioritize municipal repair dispatches.

---

## 1. Project Overview & Abstract

Municipal corporations and public works departments face continuous logistical challenges in monitoring extensive road networks. Traditional road condition monitoring relies heavily on manual on-site patrols or sporadic citizen complaints, leading to delayed repair dispatches and escalating road degradation.

**RoadGuard AI** addresses this challenge by providing a unified web-based platform where citizens and municipal staff upload road photographs. A custom-trained **YOLOv8 Nano (YOLOv8n)** object detection model localizes road defects (**Cracks**, **Potholes**, and **Manholes**). The application evaluates defect bounding boxes alongside citizen-reported corridor traffic levels to calculate an explainable, rule-based **Damage Severity** and **Repair Priority** score. Reports are stored in an ACID-compliant **SQLite** database, and an authenticated administrative dashboard enables municipal officers to review AI-annotated evidence, monitor real-time distribution charts (Chart.js), filter reports, and manage repair workflows (`Pending` &rarr; `In Progress` &rarr; `Repaired` / `Completed`).

> [!IMPORTANT]  
> **Engineering Decision-Support Disclaimer:**  
> RoadGuard AI provides automated visual triage recommendations to help authorities prioritize on-site physical inspections. The system does not measure physical pothole depth, sub-base soil stability, structural load-bearing capacity, or certified accident probability from two-dimensional photographs.

---

## 2. Problem Statement & Objectives

### Problem Statement
Urban and arterial road networks deteriorate continuously due to heavy vehicular traffic, weather wear, and poor drainage. Manual identification of road damage is slow, error-prone, subjective, and labor-intensive. When road damage reports are logged without standardized severity criteria, municipal departments struggle to decide which roads require urgent intervention.

### Core Objectives
1. **Automated Visual Detection:** Detect surface road hazards (**Cracks**, **Potholes**, **Manholes**) from standard mobile camera photographs using deep learning.
2. **Transparent Severity Assessment:** Calculate visible damage severity (`High`, `Medium`, `Low`, `No damage detected`) using bounding-box area proxy and defect counts.
3. **Multi-Criteria Triage Prioritization:** Combine AI severity with road traffic volume (`High`, `Medium`, `Low`) to generate explainable repair urgency tiers (`Critical`, `High`, `Medium`, `Low`).
4. **Relational Data Persistence:** Persist every validated report, detection payload (JSON), and status in an ACID-compliant SQLite database.
5. **Municipal Governance Portal:** Provide authenticated officers with interactive metrics, real-time Chart.js visual analytics, multi-parameter search/filtering, and workflow status updating.

---

## 3. Technology Stack

| Domain | Technology | Justification |
| :--- | :--- | :--- |
| **Backend Framework** | Python 3, Flask 3.1 | Lightweight, modular WSGI micro-framework offering straightforward routing and zero unnecessary enterprise overhead. |
| **Artificial Intelligence** | Ultralytics YOLOv8 Nano (`YOLOv8n`) | State-of-the-art anchor-free object detector optimized for fast local laptop CPU inference. |
| **Deep Learning Runtime** | PyTorch, Torchvision | Accelerated neural network tensor execution. |
| **Image Processing** | Pillow (PIL) | Server-side image decoding, format validation, decompression bomb defense, and byte streams. |
| **Database** | SQLite3 (`instance/road_damage.db`) | Serverless, zero-configuration relational database with native parameterized query execution. |
| **Authentication & Security** | Werkzeug Security (`scrypt`), Flask Sessions | Secure cryptographic password hashing and HTTP session state guards. |
| **Frontend & Templating** | HTML5, CSS3, Vanilla JavaScript, Jinja2 | Reusable master layout (`base.html`), responsive grid styling, and client-side thumbnail previews. |
| **Visual Analytics** | Chart.js 4.4 (CDN) | Interactive canvas-based Doughnut and Bar charts rendering live SQLite counts. |

---

## 4. System Architecture

The following diagram illustrates the complete end-to-end dataflow from citizen submission to administrative dispatch:

```mermaid
flowchart TD
    subgraph Client["Public User / Citizen"]
        A["Capture Road Photograph"] --> B["Enter Location & Traffic Volume"]
        B --> C["Upload via Web Portal (POST /)"]
    end

    subgraph Server["Flask Application Server (app.py)"]
        C --> D["Validate File Format & Size (&le; 10 MB)"]
        D --> E["Save to static/uploads/ (UUID Name)"]
        E --> F["Load Trained YOLOv8n (models/road_damage_best.pt)"]
        F --> G["YOLO Object Inference (conf &ge; 0.15)"]
        G --> H["Save Annotated Image (result.plot())"]
        G --> I["Severity Calculation (ai/severity.py)"]
        I --> J["Repair Priority Calculation (ai/priority.py)"]
        J --> K["Persist to SQLite Database (database.py)"]
        K --> L["Render Analysis Result (index.html)"]
    end

    subgraph Admin["Municipal Administration Portal"]
        M["Admin Login (/admin/login)"] --> N["Session Authentication Guard (@login_required)"]
        N --> O["Admin Dashboard (/admin/dashboard)"]
        O --> P["Chart.js Real-Time Analytics"]
        O --> Q["Filter & Search Reports"]
        O --> R["Inspect Report Details (/admin/report/&lt;id&gt;)"]
        R --> S["Update Workflow Status (Pending &rarr; Completed)"]
        S --> K
    end
```

---

## 5. Project Folder Structure

```
Road_Damage_Detection/
│
├── app.py                      # Flask application factory, routing & error handlers
├── database.py                 # SQLite database schema, helpers & connection pooling
├── create_admin.py             # CLI tool to register admin users securely
├── run_all_tests.py            # Master test runner executing all 7 automated test suites
├── requirements.txt            # Python package dependencies
├── .env.example                # Environment configuration template (SECRET_KEY)
├── .gitignore                  # Git ignore rules (ignores .venv, .db, .pyc, uploads)
├── README.md                   # Complete project documentation
├── VIVA_QUESTIONS.md           # 40+ Technical viva questions & answers for examination
├── PRESENTATION_GUIDE.md       # Slide-by-slide presentation script & demo guide
│
├── ai/                         # AI Decision Support Modules
│   ├── __init__.py
│   ├── severity.py             # Visual damage severity calculation (Cracks & Potholes)
│   └── priority.py             # Rule-based repair priority triage algorithm
│
├── models/
│   ├── PLACE_MODEL_HERE.txt
│   └── road_damage_best.pt     # Trained YOLOv8 Nano model weights (~6.48 MB)
│
├── instance/
│   └── road_damage.db          # SQLite relational database (auto-created)
│
├── static/
│   ├── css/
│   │   └── style.css           # Civic-tech stylesheet with responsive breakpoints
│   ├── js/
│   │   └── script.js           # Client-side image preview & loading feedback
│   └── uploads/                # Directory storing original & annotated JPG/PNG images
│       └── .gitkeep
│
├── templates/                  # Jinja2 HTML Templates
│   ├── base.html               # Master layout (header, nav, footer, scripts)
│   ├── index.html              # Public homepage (Hero, How It Works, Upload form & Results)
│   ├── login.html              # Municipal authority authentication page
│   ├── dashboard.html          # Admin dashboard with KPIs, Chart.js, filters & report table
│   └── report_details.html     # Detailed individual report inspection & status editor
│
└── tests/                      # Automated Test Suites (100% Pass)
    ├── test_priority.py        # Unit tests for repair priority matrix
    ├── test_severity.py        # Unit tests for damage severity rules
    ├── test_database.py        # Unit tests for SQLite CRUD & stats
    ├── test_auth.py            # Unit tests for admin login, hashing & session guards
    ├── test_dashboard.py       # Unit tests for dashboard filters, charts & status updates
    ├── test_frontend.py        # Integration tests for base.html template inheritance
    └── test_integration.py     # End-to-end Flask upload & YOLO inference test
```

---

## 6. AI Model & Dataset Information

### Model Architecture
- **Model:** YOLOv8 Nano (`YOLOv8n`) by Ultralytics.
- **Model File:** `models/road_damage_best.pt` (Size: 6.48 MB).
- **Parameters:** ~3.2 Million.
- **Inference Runtime:** Local CPU execution via PyTorch.
- **Confidence Threshold:** `0.15` (15%).

### Detected Classes
| Class ID | Defect Name | Role in Severity Calculation |
| :---: | :--- | :--- |
| `0` | **Cracks** | Included as structural road damage. |
| `1` | **Manholes** | Detected for infrastructure mapping; **excluded** from road damage severity calculations because standard utility manholes are intentional street fixtures. |
| `2` | **Potholes** | Included as high-hazard structural damage; triggers priority escalation. |

### Training & Validation Metrics
- **Dataset Source:** Roboflow Road Damage Dataset.
- **Training Platform:** Google Colab utilizing a Tesla T4 GPU (16 GB VRAM).
- **Precision:** `51.72%`
- **Recall:** `51.97%`
- **mAP50:** `49.99%`
- **mAP50-95:** `21.86%`

> [!NOTE]  
> **Academic Note on Validation Metrics:**  
> In object detection, **mAP50** (mean Average Precision at IoU 0.50) of ~50% is a solid baseline for real-world unconstrained road photography with varying camera angles, lighting, and shadow occlusions. These metrics represent multi-class detection bounding box overlap and must **not** be confused with or exaggerated as 50% classification accuracy.

---

## 7. Severity & Repair Priority Calculation Logic

### A. Damage Severity (`ai/severity.py`)
Severity is calculated strictly from detected visible damage instances (**Cracks** and **Potholes** only; **Manholes** are filtered out):

1. **Bounding-Box Coverage Proxy:**
   $$\text{Coverage \%} = \min\left( \frac{\sum \text{Box Area}}{\text{Image Area}} \times 100, 100 \right)$$
2. **Severity Rules:**
   - **High Severity:** $\ge 5$ damage detections **OR** Bounding-box coverage $\ge 20\%$.
   - **Medium Severity:** $\ge 2$ damage detections **OR** Bounding-box coverage $\ge 8\%$.
   - **Low Severity:** Visible damage detected, but does not meet Medium or High thresholds.
   - **No damage detected:** Zero cracks or potholes detected above the confidence threshold.

### B. Repair Priority Algorithm (`ai/priority.py`)
Repair priority assigns an operational urgency tier based on severity, citizen-reported corridor traffic, and defect characteristics:

| Estimated Severity | Road Traffic Level | Additional Condition | Assigned Priority | Operational Recommendation |
| :--- | :--- | :--- | :---: | :--- |
| **High** | High | Any | **Critical** | Immediate dispatch required; high safety and congestion hazard. |
| **High** | Medium | $\ge 2$ Potholes | **Critical** | Active wheel/axle impact hazard on arterial road; urgent intervention. |
| **High** | Medium | Cracks only | **High** | Scheduled urgent inspection within 24–48 hours. |
| **High** | Low | Any | **High** | Extensive surface failure; schedule repair before sub-base degrades. |
| **Medium** | High | Any | **High** | Heavy vehicle volume can accelerate moderate damage into failure. |
| **Medium** | Medium | Any | **Medium** | Standard scheduled road maintenance within regular cycle. |
| **Medium** | Low | Any | **Medium** | Safe for normal transit; queue for standard maintenance. |
| **Low** | High | Any | **Medium** | Surface wear monitored closely to prevent heavy-load crack spread. |
| **Low** | Medium | Any | **Low** | Routine preventive surface treatment and monitoring. |
| **Low** | Low | Any | **Low** | Minor defect on residential/rural street; routine review. |
| **No damage** | Any | Any | **Low** | No visible structural damage; routine monitoring. |

---

## 8. Database Architecture

The SQLite database is stored at `instance/road_damage.db`. It is automatically initialized on application startup.

### Table: `reports`
| Column Name | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique report tracking identifier |
| `location` | TEXT | NOT NULL | User-submitted street / road location |
| `traffic_level` | TEXT | NOT NULL | Corridor traffic volume (`Low`, `Medium`, `High`) |
| `image_filename` | TEXT | NOT NULL | Stored filename of original upload in `static/uploads/` |
| `annotated_image_filename` | TEXT | NOT NULL | Stored filename of YOLO-annotated photo in `static/uploads/` |
| `damage_detections` | TEXT | NOT NULL | JSON string storing list of detection dicts `[{"name": "...", "confidence": ...}]` |
| `damage_count` | INTEGER | NOT NULL DEFAULT 0 | Count of detected cracks + potholes |
| `severity` | TEXT | NOT NULL | Severity classification (`High`, `Medium`, `Low`, `No damage detected`) |
| `coverage` | REAL | NOT NULL DEFAULT 0.0 | Estimated percentage bounding-box coverage proxy |
| `repair_priority` | TEXT | NOT NULL | Priority urgency tier (`Critical`, `High`, `Medium`, `Low`) |
| `priority_reason` | TEXT | NOT NULL | Plain-English triage rationale for municipal officers |
| `status` | TEXT | NOT NULL DEFAULT 'Pending' | Workflow state (`Pending`, `Under Review`, `In Progress`, `Repaired`, `Completed`, `Rejected`) |
| `created_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Submission timestamp |

### Table: `admin_users`
| Column Name | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique user identifier |
| `username` | TEXT | UNIQUE NOT NULL | Administrator username |
| `password_hash` | TEXT | NOT NULL | Cryptographic password hash generated via Werkzeug `scrypt` |
| `created_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Registration timestamp |

---

## 9. Installation & Setup Guide (Windows 11)

Follow these simple, step-by-step PowerShell instructions to run the application on your laptop:

### Step 1: Open PowerShell in the Project Directory
```powershell
cd D:\Road_Damage_Detection
```

### Step 2: Activate the Virtual Environment
```powershell
& ".\.venv\Scripts\Activate.ps1"
```
*(If PowerShell restricts script execution, run: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` and retry).*

### Step 3: Install Required Dependencies
```powershell
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables
Copy the example environment file to `.env`:
```powershell
Copy-Item .env.example .env
```

### Step 5: Create a Secure Administrator Account
Run the interactive CLI tool:
```powershell
python create_admin.py
```
*(Enter your desired username and password when prompted. The tool hashes the password using `scrypt` before saving to SQLite).*

### Step 6: Run the Master Test Suite
Verify that all 7 test suites pass on your system:
```powershell
python run_all_tests.py
```

### Step 7: Launch the Flask Application
```powershell
python app.py
```

### Step 8: Access the Web Portal
- **Public Reporting Portal:** Open your browser to [http://127.0.0.1:5000/](http://127.0.0.1:5000/)
- **Municipal Admin Dashboard:** Navigate to [http://127.0.0.1:5000/admin/login](http://127.0.0.1:5000/admin/login) and log in with your credentials.

---

## 10. Automated Test Results

The project includes 7 exhaustive automated test suites. Below are the verified test execution results from `run_all_tests.py`:

```
**********************************************************************
 ROADGUARD AI - MASTER TEST SUITE RUNNER
**********************************************************************

======================================================================
 RUNNING SUITE: Repair Priority Engine (tests/test_priority.py)
======================================================================
 [PASS] High Severity + High Traffic -> Critical
 [PASS] High Severity + Medium Traffic (>=2 Potholes) -> Critical
 [PASS] High Severity + Medium Traffic (Cracks only) -> High
 [PASS] High Severity + Low Traffic -> High
 [PASS] Medium Severity + High Traffic -> High
 [PASS] Medium Severity + Medium Traffic -> Medium
 [PASS] Low Severity + High Traffic -> Medium
 [PASS] Low Severity + Low Traffic -> Low
 [PASS] No damage detected -> Low
 [PASS] Invalid Traffic Level fallback -> Medium
ALL 10 PRIORITY TESTS PASSED SUCCESSFULLY!

======================================================================
 RUNNING SUITE: Damage Severity Engine (tests/test_severity.py)
======================================================================
 [PASS] Empty detections -> No damage detected
 [PASS] Manhole-only detections -> No damage detected (excluded from road damage)
 [PASS] 1 small pothole -> Low severity
 [PASS] 2 damage detections -> Medium severity
 [PASS] 5 damage detections -> High severity
 [PASS] High bounding box coverage (>= 20%) -> High severity
ALL SEVERITY TESTS PASSED SUCCESSFULLY!

======================================================================
 RUNNING SUITE: SQLite Database & Persistence (tests/test_database.py)
======================================================================
 [PASS] Database file and tables verified
 [PASS] Inserted report with parameterized SQL
 [PASS] Retrieved report by ID with parsed JSON detections
 [PASS] Updated report status
 [PASS] Filtered and searched reports successfully
 [PASS] Aggregated statistics calculated
ALL DATABASE TESTS PASSED SUCCESSFULLY!

======================================================================
 RUNNING SUITE: Admin Authentication & Security (tests/test_auth.py)
======================================================================
 [PASS] Admin user created with hashed password
 [PASS] Confirmed password is cryptographically hashed (scrypt, never plain text)
 [PASS] verify_admin_password correctly accepts valid and rejects invalid passwords
 [PASS] Unauthorized access to /admin/dashboard blocked and redirected to /admin/login
 [PASS] GET /admin/login renders login form
 [PASS] POST /admin/login with wrong password returns 401 Unauthorized
 [PASS] POST /admin/login with correct password succeeds and redirects to dashboard
 [PASS] Authorized dashboard view rendered with active session
 [PASS] Logout terminated session; access to dashboard blocked again
ALL ADMIN AUTHENTICATION TESTS PASSED SUCCESSFULLY!

======================================================================
 RUNNING SUITE: Admin Dashboard & Management (tests/test_dashboard.py)
======================================================================
 [PASS] Unauthenticated dashboard access blocked
 [PASS] Authenticated dashboard view rendered with stats and charts
 [PASS] Location search verified
 [PASS] Severity filter verified
 [PASS] Priority filter verified
 [PASS] Status filter verified
 [PASS] Report detail page rendered with AI detections and confidence scores
 [PASS] Non-existent report correctly returned 404
 [PASS] Report status successfully updated to 'In Progress'
 [PASS] Report status successfully updated to 'Completed'
 [PASS] Invalid status update rejected without database corruption
 [PASS] Real database distribution sums verified
ALL ADMIN DASHBOARD & REPORT MANAGEMENT TESTS PASSED SUCCESSFULLY!

======================================================================
 RUNNING SUITE: Frontend & Template Inheritance (tests/test_frontend.py)
======================================================================
 [PASS] Homepage renders civic hero, How It Works, upload form, and base template layout
 [PASS] Login page correctly extends base.html
 [PASS] Admin dashboard correctly extends base.html with Chart.js canvases
 [PASS] Report details page correctly extends base.html
ALL FRONTEND & TEMPLATE INHERITANCE TESTS PASSED SUCCESSFULLY!

======================================================================
 RUNNING SUITE: End-to-End AI & Upload Flow (tests/test_integration.py)
======================================================================
 [PASS] GET / returned 200 OK
 [PASS] POST / succeeded with full AI inference and response rendering
 [PASS] Database record verified with AI bounding boxes and repair priority
FULL INTEGRATION TEST PASSED SUCCESSFULLY!

######################################################################
 FINAL TEST SUMMARY
######################################################################
 [PASS] SUCCESS   : Repair Priority Engine              (tests/test_priority.py)
 [PASS] SUCCESS   : Damage Severity Engine              (tests/test_severity.py)
 [PASS] SUCCESS   : SQLite Database & Persistence       (tests/test_database.py)
 [PASS] SUCCESS   : Admin Authentication & Security     (tests/test_auth.py)
 [PASS] SUCCESS   : Admin Dashboard & Management        (tests/test_dashboard.py)
 [PASS] SUCCESS   : Frontend & Template Inheritance     (tests/test_frontend.py)
 [PASS] SUCCESS   : End-to-End AI & Upload Flow         (tests/test_integration.py)
######################################################################
 >>> ALL 7 TEST SUITES COMPLETED AND PASSED WITH 100% SUCCESS! <<<
######################################################################
```

---

## 11. Known Limitations & Future Scope

### System Limitations
1. **2D Visual Proxy Only:** Standard RGB photographs cannot measure true pothole depth, volumetric asphalt loss, or sub-base drainage failure.
2. **Environmental Conditions:** Model accuracy can be affected by nighttime darkness, rainwater puddles reflecting sky light, or heavy debris/leaves covering cracks.
3. **Manual Traffic Input:** Road traffic volume is entered by the user or officer; live vehicular traffic density is not dynamically pulled from GPS or municipal sensors.

### Future Scope & Enhancements
1. **GPS Geolocation & Leaflet Map:** Integrate browser HTML5 Geolocation to automatically capture latitude/longitude coordinates and display reported damage on an interactive GIS map.
2. **Stereo Vision / LiDAR Depth Estimation:** Incorporate smartphone LiDAR sensors or stereo vision cameras to measure millimeter pothole depth.
3. **Automated Drone / Dashcam Video Ingestion:** Extend the Flask pipeline to accept video feeds from municipal patrol vehicles, running batch frame inference.
4. **Automated Municipal Work-Order Dispatch:** Integrate SMS / WhatsApp API notifications to alert field maintenance contractors immediately when a `Critical` report is logged.

---

## 12. Conclusion

RoadGuard AI demonstrates a complete, reliable, and professional civic technology software solution. By bridging state-of-the-art computer vision (YOLOv8 Nano) with transparent, explainable decision-support algorithms, secure relational data persistence (SQLite), and a modern, responsive web application (Flask + Chart.js), the project delivers an impactful tool suitable for final-year college presentation and real-world municipal infrastructure triage.
