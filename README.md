# Thermal Power Plant Safety Management Portal

The **Thermal Power Plant Safety Management Portal** is a production-ready, full-stack safety coordination and operations registry designed for thermal power plant units. It enables operators, shift workers, and safety administrators to register daily check-ins, record hazard incidents with image attachments, reference standard operating procedures (SOPs), complete safety training assessments, and review warning alerts broadcasted by plant supervisors.

Designed with a high-fidelity industrial dashboard aesthetics featuring responsive control cards, live clock indicators, and dynamic statistics plots via Chart.js.

---

## Technical Stack
* **Frontend**: HTML5, CSS3 Custom Theme, Vanilla ES6 JavaScript, Google Fonts, Font Awesome icons, Chart.js.
* **Backend**: Python 3.x, Flask, Flask-Login (session authentication).
* **Database**: SQLite (SQLAlchemy ORM models).
* **Reporting Utilities**: Built-in CSV builders for exporting attendance rosters and incident databases.

---

## Directory Hierarchy
```text
thermal_safety_portal/
├── database/                   # SQLite database directory (auto-created)
├── static/
│   ├── css/
│   │   └── theme.css           # Core styling stylesheet
│   ├── js/
│   │   └── main.js            # Sidebar controller, alerts, and Chart.js ajax calls
│   └── uploads/                # Stores uploaded incident images & SOP documents
│       └── docs/               # PDF SOP manuals sub-folder (auto-created)
├── templates/                  # Flask HTML view templates
│   ├── errors/                 # Error response views
│   │   ├── 404.html
│   │   └── 500.html
│   ├── base.html               # Shared layout wrapper
│   ├── login.html              # Access sign-in form
│   ├── dashboard.html          # Core control dashboard
│   ├── attendance.html         # Duty roster & logs table
│   ├── incidents.html          # Incident dispatcher & statuses
│   ├── safety_rules.html       # Operating protocols category tabs
│   ├── first_aid.html          # Medical checklists & instructions
│   ├── documents.html          # PDF SOP manual directory
│   ├── quiz.html               # MCQ assessments & scoreboards
│   └── alerts.html             # Warning broadcasts feed
├── app.py                      # Core server startup & routing application
├── models.py                   # SQLAlchemy database schemas
└── requirements.txt            # Python dependencies configuration
```

---

## Installation & Setup Instructions

### 1. Set Up Virtual Environment (Recommended)
Open a command prompt or terminal in the project directory:
```bash
# Navigate to the project root directory
cd thermal_safety_portal

# Create virtual environment
python -m venv venv

# Activate virtual environment (Windows Powershell)
.\venv\Scripts\Activate.ps1

# Activate virtual environment (Windows Command Prompt)
.\venv\Scripts\activate.bat

# Activate virtual environment (Mac / Linux)
source venv/bin/activate
```

### 2. Install Dependencies
Run the installation command to fetch all requirements:
```bash
pip install -r requirements.txt
```

### 3. Initialize & Launch Application
Run the startup script:
```bash
python app.py
```
Upon launching, the portal will automatically initialize the SQLite database file `database/safety_portal.db`, run schema generation, and populate tables with mock data (including rules, emergency hotlines, MCQ sheets, and sample attendance history).

### 4. Access Portal
Open your web browser and go to:
[http://127.0.0.1:5000/](http://127.0.0.1:5000/)

### Demo User Accounts for Testing
* **Safety Admin**:
  * **Username**: `admin`
  * **Password**: `admin123`
* **Station Employee**:
  * **Username**: `employee`
  * **Password**: `employee123`
* **Alternate Employee accounts**:
  * `jane_smith` / `employee123` (Turbine Maintenance)
  * `david_miller` / `employee123` (Electrical Systems)
