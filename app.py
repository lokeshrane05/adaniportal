import os
import csv
from io import StringIO
from datetime import datetime, timedelta
import random

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, Response, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

from models import db, User, Attendance, SafetyRules, Incidents, QuizQuestions, QuizResults, Documents, Alerts, EmergencyContacts

# Initialize Flask app
app = Flask(__name__)
app.secret_key = 'thermal-safety-portal-super-secret-key-12345'

# Database configuration
db_dir = os.path.join(app.root_path, 'database')
os.makedirs(db_dir, exist_ok=True)
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.join(db_dir, "safety_portal.db")}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# File uploads configuration
UPLOAD_FOLDER = os.path.join(app.root_path, 'static', 'uploads')
DOCS_FOLDER = os.path.join(UPLOAD_FOLDER, 'docs')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(DOCS_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['DOCS_FOLDER'] = DOCS_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max upload size

ALLOWED_IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
ALLOWED_DOC_EXTENSIONS = {'pdf'}

def allowed_image(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_IMAGE_EXTENSIONS

def allowed_doc(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_DOC_EXTENSIONS

# Initialize DB with App
db.init_app(app)

# Setup Flask-Login
login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.login_message_category = 'warning'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Daily safety tips helper
SAFETY_TIPS = [
    "Always wear your Class A hard hat, safety glasses, and steel-toed boots in the turbine hall.",
    "Verify lock-out/tag-out (LOTO) tags before beginning any boiler maintenance work.",
    "Maintain clear access routes to all emergency exits, fire extinguishers, and eye-wash stations.",
    "High pressure steam leaks are invisible. Use a wooden broom handle to scan for leaks before approaching piping.",
    "Ensure electrical panels are closed and locked after servicing to prevent dust accumulation and electrical arcs.",
    "Report even the minor near-miss incidents. They are crucial indicators of larger potential system failures.",
    "Verify gas and oxygen detectors are calibrated before entering confined spaces in the fuel silo area.",
    "Hydration is key. Drink plenty of water and take scheduled breaks when performing high-temperature unit maintenance."
]

# Database seeding helper
def seed_database():
    # 1. Create Users
    if not User.query.filter_by(username='admin').first():
        admin_user = User(
            username='admin',
            password_hash=generate_password_hash('admin123'),
            name='Safety Director',
            role='Admin',
            department='Safety Operations'
        )
        db.session.add(admin_user)

    if not User.query.filter_by(username='employee').first():
        emp_user = User(
            username='employee',
            password_hash=generate_password_hash('employee123'),
            name='John Doe',
            role='Employee',
            department='Boiler Operations'
        )
        db.session.add(emp_user)

    if not User.query.filter_by(username='jane_smith').first():
        emp2 = User(
            username='jane_smith',
            password_hash=generate_password_hash('employee123'),
            name='Jane Smith',
            role='Employee',
            department='Turbine Maintenance'
        )
        db.session.add(emp2)

    if not User.query.filter_by(username='david_miller').first():
        emp3 = User(
            username='david_miller',
            password_hash=generate_password_hash('employee123'),
            name='David Miller',
            role='Employee',
            department='Electrical Systems'
        )
        db.session.add(emp3)

    # 2. Create Safety Rules
    if not SafetyRules.query.first():
        rules = [
            SafetyRules(category='Boiler Safety', title='LOTO Protocol', description='Always apply Lock-Out/Tag-Out (LOTO) locks to steam valves before entering the boiler feed lines. Verify residual pressure is fully bled.'),
            SafetyRules(category='Boiler Safety', title='Feedwater Chemistry Check', description='Monitor and record feedwater chemical values every 4 hours to prevent drum corrosion and localized tube overheating.'),
            SafetyRules(category='Turbine Safety', title='Vibration Monitoring', description='Immediately report any turbine bearing vibration levels exceeding 10 mm/s. Initiate emergency shutdown protocols if vibration exceeds critical limits.'),
            SafetyRules(category='Turbine Safety', title='Lubrication System Checks', description='Inspect main turbine oil reservoir levels and pressure relief safety lines on every shift start to prevent catastrophic bearing friction.'),
            SafetyRules(category='Electrical Safety', title='Arc Flash PPE Requirements', description='All personnel within boundary limits of live 11kV electrical cabinets must wear Category 4 Arc Flash protection suit and insulated safety shield.'),
            SafetyRules(category='Electrical Safety', title='Grounding Verification', description='Verify that active earth ground connections are securely clamped to static structural beams before energizing high-voltage transformer units.'),
            SafetyRules(category='Fire Safety', title='Extinguisher Distribution', description='Keep all CO2 extinguishers clear of obstructions. CO2 systems are required within 15 meters of all generator enclosures.'),
            SafetyRules(category='Fire Safety', title='Coal Silo Spark Detectors', description='Inspect spark and infrared fire detectors weekly in fuel conveyor corridors. Report faulty systems immediately to security control.'),
            SafetyRules(category='PPE Guidelines', title='Standard Floor Access PPE', description='Class-A impact hard hat, ANSI-compliant protective eye-shields, high-visibility vest, and steel-toed oil-resistant boots are mandatory across all active zones.')
        ]
        db.session.bulk_save_objects(rules)

    # 3. Create Emergency Contacts
    if not EmergencyContacts.query.first():
        contacts = [
            EmergencyContacts(department='Plant Control Room', contact_person='Duty Supervisor', phone_number='555-0100'),
            EmergencyContacts(department='Fire Department & Rescue', contact_person='Fire Chief Operations', phone_number='555-0102'),
            EmergencyContacts(department='Medical Center / First Aid Station', contact_person='Dr. Sarah Connor', phone_number='555-0103'),
            EmergencyContacts(department='Plant Security Operations', contact_person='Security Gate Officer', phone_number='555-0104'),
            EmergencyContacts(department='Local Area Trauma Hospital', contact_person='Emergency Admissions Desk', phone_number='555-0199')
        ]
        db.session.bulk_save_objects(contacts)

    # 4. Create Alerts
    if not Alerts.query.first():
        alerts = [
            Alerts(title='High Temperature Warning: Boiler Unit 2', description='Boiler Unit 2 primary superheater thermal sensors showing values approaching 545°C. Maintenance crew dispatched for damper inspection.', priority='High'),
            Alerts(title='Scheduled Annual Fire & Evacuation Drill', description='Annual fire evacuation drill scheduled for Friday, June 5th at 10:00 AM. Please assemble at designated fire muster points A and B.', priority='Medium'),
            Alerts(title='Turbine Hall 1 Lubrication Oil Top-up', description='Maintenance on Turbine 1 auxiliary lube lines completed. Operations back to nominal standards.', priority='Low')
        ]
        db.session.bulk_save_objects(alerts)

    # 5. Create Quiz Questions
    if not QuizQuestions.query.first():
        questions = [
            QuizQuestions(
                question='What is the primary step before starting any maintenance work on high-pressure steam boilers?',
                option_a='Ensure LOTO tagout procedure is strictly followed and verified',
                option_b='Notify the local area medical department',
                option_c='Adjust the boiler feedwater supply valve slightly',
                option_d='Conduct a routine turbine vibration check',
                correct_answer='A'
            ),
            QuizQuestions(
                question='Which type of fire extinguisher is specifically designed and recommended for electrical fires?',
                option_a='Water Extinguisher',
                option_b='CO2 or Dry Chemical Extinguisher',
                option_c='Foam Extinguisher',
                option_d='Pressurized wet chemical fire tank',
                correct_answer='B'
            ),
            QuizQuestions(
                question='What class of hard hat is designed to offer protection against high-voltage electrical hazards?',
                option_a='Class C (Conductive)',
                option_b='Class G (General)',
                option_c='Class E (Electrical)',
                option_d='Class B (Basic)',
                correct_answer='C'
            ),
            QuizQuestions(
                question='If a coworker experiences high-voltage electric shock, what is your first immediate action?',
                option_a='Pull the worker away from the source with your bare hands',
                option_b='Safely isolate the power source or use a non-conductive object to separate the person from the wire',
                option_c='Immediately pour water on the affected contact zone',
                option_d='Apply a high-pressure tourniquet to the limbs',
                correct_answer='B'
            ),
            QuizQuestions(
                question='Which PPE item is crucial when working in high-decibel areas like the Steam Turbine Hall?',
                option_a='High-visibility vests',
                option_b='Hearing protection (Ear Plugs/Muffs rated above NRR 25dB)',
                option_c='ANSI steel-toed boots',
                option_d='Latex gloves',
                correct_answer='B'
            )
        ]
        db.session.bulk_save_objects(questions)

    # 6. Create Quiz Results
    if not QuizResults.query.first():
        results = [
            QuizResults(employee_name='John Doe', score=80, date=(datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d')),
            QuizResults(employee_name='Jane Smith', score=100, date=(datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')),
            QuizResults(employee_name='David Miller', score=60, date=datetime.now().strftime('%Y-%m-%d'))
        ]
        db.session.bulk_save_objects(results)

    # 7. Create Incidents
    if not Incidents.query.first():
        incidents = [
            Incidents(employee_name='John Doe', department='Boiler Operations', incident_type='Near Miss', description='Steam line joint flange showing minor steam leak whistling sound. Area cordoned off and gasket replaced.', image=None, status='Closed'),
            Incidents(employee_name='David Miller', department='Electrical Systems', incident_type='Equipment Failure', description='Transformer Unit 3 cooling fan short-circuited. Circuit breaker tripped as expected. Re-routing loads.', image=None, status='Under Investigation'),
            Incidents(employee_name='Jane Smith', department='Turbine Maintenance', incident_type='Minor Injury', description='Slight scrape on left wrist while tightening bolts on turbine casing. First aid applied. PPE sleeve compliance reviewed.', image=None, status='Pending')
        ]
        db.session.bulk_save_objects(incidents)

    # 8. Create Attendance
    if not Attendance.query.first():
        # Seed 7 days of attendance
        today = datetime.now()
        statuses = ['Present', 'Present', 'Present', 'Present', 'On Leave', 'Absent']
        names = ['John Doe', 'Jane Smith', 'David Miller']
        ids = ['EMP101', 'EMP102', 'EMP103']
        
        attendance_records = []
        for i in range(15):
            date_str = (today - timedelta(days=i)).strftime('%Y-%m-%d')
            for name, emp_id in zip(names, ids):
                # Avoid duplicates
                status = random.choice(statuses)
                attendance_records.append(Attendance(
                    employee_name=name,
                    employee_id=emp_id,
                    date=date_str,
                    status=status
                ))
        db.session.bulk_save_objects(attendance_records)

    # 9. Create Documents
    if not Documents.query.first():
        docs = [
            Documents(title='Standard Operating Procedure for Boiler Startup', category='SOP Documents', file_path='boiler_startup_sop.pdf'),
            Documents(title='Emergency Evacuation and Fire Assembly Protocol', category='Emergency Procedures', file_path='emergency_assembly.pdf'),
            Documents(title='Personal Protective Equipment Core Manual v3.0', category='Safety Manuals', file_path='ppe_manual_v3.pdf'),
            Documents(title='Main Turbine Bearing Maintenance Guidelines', category='Maintenance Guidelines', file_path='turbine_bearing_maint.pdf')
        ]
        db.session.bulk_save_objects(docs)

    db.session.commit()

# Context processor for templates
@app.context_processor
def inject_global_data():
    # Pick a random safety tip of the day
    random.seed(datetime.now().day)
    daily_tip = random.choice(SAFETY_TIPS)
    
    # Active high alerts count
    active_alerts = Alerts.query.order_on_name = Alerts.created_at.desc()
    high_priority_count = Alerts.query.filter_by(priority='High').count()
    
    return {
        'daily_tip': daily_tip,
        'active_alerts_count': Alerts.query.count(),
        'high_priority_alerts_count': high_priority_count
    }

# --- ROUTES ---

@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            flash(f'Welcome back, {user.name}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password.', 'danger')
            
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        name = request.form.get('name')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        department = request.form.get('department')
        role = request.form.get('role', 'Employee')
        
        if not username or not name or not password or not department:
            flash('All fields are required.', 'danger')
            return redirect(url_for('register'))
            
        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return redirect(url_for('register'))
            
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            flash('Username/Employee ID is already registered.', 'danger')
            return redirect(url_for('register'))
            
        new_user = User(
            username=username,
            password_hash=generate_password_hash(password),
            name=name,
            role=role,
            department=department
        )
        db.session.add(new_user)
        db.session.commit()
        flash('Account registered successfully! You can now log in.', 'success')
        return redirect(url_for('login'))
        
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have logged out successfully.', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    # Statistics calculations
    total_employees = User.query.filter(User.role != 'Admin').count()
    
    today_str = datetime.now().strftime('%Y-%m-%d')
    attendance_today = Attendance.query.filter_by(date=today_str, status='Present').count()
    
    incident_reports = Incidents.query.count()
    quiz_participation = QuizResults.query.count()
    
    # Latest safety alerts
    latest_alerts = Alerts.query.order_by(Alerts.created_at.desc()).limit(3).all()
    
    # Emergency Contacts
    emergency_contacts = EmergencyContacts.query.all()
    
    # Leaderboard (Top Quiz results)
    quiz_leaderboard = QuizResults.query.order_by(QuizResults.score.desc()).limit(5).all()

    # Pass the counts to the dashboard template
    return render_template('dashboard.html', 
                           total_employees=total_employees,
                           attendance_today=attendance_today,
                           incident_reports=incident_reports,
                           quiz_participation=quiz_participation,
                           latest_alerts=latest_alerts,
                           emergency_contacts=emergency_contacts,
                           quiz_leaderboard=quiz_leaderboard)

# --- ATTENDANCE MODULE ---

@app.route('/attendance', methods=['GET'])
@login_required
def attendance():
    page = request.args.get('page', 1, type=int)
    search_query = request.args.get('search', '', type=str)
    
    # Check if the employee has checked in today
    today_str = datetime.now().strftime('%Y-%m-%d')
    checked_in_today = False
    
    if not current_user.is_admin():
        user_attendance_today = Attendance.query.filter_by(
            employee_name=current_user.name, 
            date=today_str
        ).first()
        if user_attendance_today:
            checked_in_today = True

    # Main query based on role
    if current_user.is_admin():
        query = Attendance.query
        if search_query:
            query = query.filter(
                (Attendance.employee_name.like(f'%{search_query}%')) | 
                (Attendance.employee_id.like(f'%{search_query}%')) |
                (Attendance.date.like(f'%{search_query}%')) |
                (Attendance.status.like(f'%{search_query}%'))
            )
        records = query.order_by(Attendance.date.desc(), Attendance.created_at.desc()).paginate(page=page, per_page=10)
    else:
        query = Attendance.query.filter_by(employee_name=current_user.name)
        if search_query:
            query = query.filter(
                (Attendance.date.like(f'%{search_query}%')) |
                (Attendance.status.like(f'%{search_query}%'))
            )
        records = query.order_by(Attendance.date.desc()).paginate(page=page, per_page=10)

    return render_template('attendance.html', 
                           records=records, 
                           search=search_query,
                           checked_in_today=checked_in_today,
                           today_date=today_str)

@app.route('/attendance/mark', methods=['POST'])
@login_required
def mark_attendance():
    today_str = datetime.now().strftime('%Y-%m-%d')
    status = request.form.get('status', 'Present')
    
    # Check for existing attendance today
    existing = Attendance.query.filter_by(
        employee_name=current_user.name,
        date=today_str
    ).first()
    
    if existing:
        flash('You have already marked your attendance for today.', 'warning')
    else:
        new_record = Attendance(
            employee_name=current_user.name,
            employee_id=f'EMP{100 + current_user.id}',
            date=today_str,
            status=status
        )
        db.session.add(new_record)
        db.session.commit()
        flash('Attendance marked successfully!', 'success')
        
    return redirect(url_for('attendance'))

@app.route('/attendance/export')
@login_required
def export_attendance():
    # Only allow Admin (or export employee-specific data if employee)
    # The requirement says: "Export attendance and incidents to CSV" - usually Admin. Let's support both but Admin exports all.
    si = StringIO()
    cw = csv.writer(si)
    cw.writerow(['ID', 'Employee Name', 'Employee ID', 'Date', 'Status', 'Timestamp'])
    
    if current_user.is_admin():
        records = Attendance.query.order_by(Attendance.date.desc()).all()
    else:
        records = Attendance.query.filter_by(employee_name=current_user.name).order_by(Attendance.date.desc()).all()
        
    for r in records:
        cw.writerow([r.id, r.employee_name, r.employee_id, r.date, r.status, r.created_at])
        
    response = Response(si.getvalue(), mimetype='text/csv')
    response.headers['Content-Disposition'] = f'attachment; filename=attendance_export_{datetime.now().strftime("%Y%m%d%H%M%S")}.csv'
    return response


# --- SAFETY RULES MODULE ---

@app.route('/safety-rules', methods=['GET'])
@login_required
def safety_rules():
    search_query = request.args.get('search', '', type=str)
    category_filter = request.args.get('category', '', type=str)
    
    query = SafetyRules.query
    if search_query:
        query = query.filter(
            (SafetyRules.title.like(f'%{search_query}%')) | 
            (SafetyRules.description.like(f'%{search_query}%'))
        )
    if category_filter:
        query = query.filter_by(category=category_filter)
        
    rules = query.order_by(SafetyRules.category, SafetyRules.created_at.desc()).all()
    categories = ['Boiler Safety', 'Turbine Safety', 'Electrical Safety', 'Fire Safety', 'PPE Guidelines']
    
    return render_template('safety_rules.html', 
                           rules=rules, 
                           categories=categories,
                           selected_category=category_filter,
                           search=search_query)

@app.route('/safety-rules/add', methods=['POST'])
@login_required
def add_safety_rule():
    if not current_user.is_admin():
        flash('Permission denied. Admin role required.', 'danger')
        return redirect(url_for('safety_rules'))
        
    category = request.form.get('category')
    title = request.form.get('title')
    description = request.form.get('description')
    
    if not category or not title or not description:
        flash('All fields are required to create a safety rule.', 'danger')
    else:
        new_rule = SafetyRules(category=category, title=title, description=description)
        db.session.add(new_rule)
        db.session.commit()
        flash('Safety rule added successfully.', 'success')
        
    return redirect(url_for('safety_rules'))

@app.route('/safety-rules/edit/<int:rule_id>', methods=['POST'])
@login_required
def edit_safety_rule(rule_id):
    if not current_user.is_admin():
        flash('Permission denied. Admin role required.', 'danger')
        return redirect(url_for('safety_rules'))
        
    rule = SafetyRules.query.get_or_404(rule_id)
    rule.category = request.form.get('category')
    rule.title = request.form.get('title')
    rule.description = request.form.get('description')
    
    db.session.commit()
    flash('Safety rule updated successfully.', 'success')
    return redirect(url_for('safety_rules'))

@app.route('/safety-rules/delete/<int:rule_id>', methods=['POST'])
@login_required
def delete_safety_rule(rule_id):
    if not current_user.is_admin():
        flash('Permission denied. Admin role required.', 'danger')
        return redirect(url_for('safety_rules'))
        
    rule = SafetyRules.query.get_or_404(rule_id)
    db.session.delete(rule)
    db.session.commit()
    flash('Safety rule deleted successfully.', 'info')
    return redirect(url_for('safety_rules'))


# --- FIRST AID MODULE ---

@app.route('/first-aid')
@login_required
def first_aid():
    return render_template('first_aid.html')


# --- INCIDENT REPORTING MODULE ---

@app.route('/incidents', methods=['GET'])
@login_required
def incidents():
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', '', type=str)
    
    if current_user.is_admin():
        query = Incidents.query
        if status_filter:
            query = query.filter_by(status=status_filter)
        records = query.order_by(Incidents.created_at.desc()).paginate(page=page, per_page=10)
    else:
        # Show employee's own incident history
        query = Incidents.query.filter_by(employee_name=current_user.name)
        if status_filter:
            query = query.filter_by(status=status_filter)
        records = query.order_by(Incidents.created_at.desc()).paginate(page=page, per_page=10)
        
    return render_template('incidents.html', 
                           records=records, 
                           selected_status=status_filter)

@app.route('/incidents/submit', methods=['POST'])
@login_required
def submit_incident():
    incident_type = request.form.get('incident_type')
    description = request.form.get('description')
    
    # Process image upload
    file = request.files.get('image')
    filename = None
    if file and file.filename != '':
        if allowed_image(file.filename):
            filename = secure_filename(f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{file.filename}")
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        else:
            flash('Invalid image format. Allowed formats are png, jpg, jpeg, gif.', 'danger')
            return redirect(url_for('incidents'))
            
    if not incident_type or not description:
        flash('Incident type and description are required.', 'danger')
    else:
        new_incident = Incidents(
            employee_name=current_user.name,
            department=current_user.department or 'General Operations',
            incident_type=incident_type,
            description=description,
            image=filename,
            status='Pending'
        )
        db.session.add(new_incident)
        db.session.commit()
        flash('Incident report submitted successfully.', 'success')
        
    return redirect(url_for('incidents'))

@app.route('/incidents/update-status/<int:incident_id>', methods=['POST'])
@login_required
def update_incident_status(incident_id):
    if not current_user.is_admin():
        flash('Permission denied. Admin role required.', 'danger')
        return redirect(url_for('incidents'))
        
    incident = Incidents.query.get_or_404(incident_id)
    new_status = request.form.get('status')
    if new_status in ['Pending', 'Under Investigation', 'Closed']:
        incident.status = new_status
        db.session.commit()
        flash(f'Incident #{incident.id} status updated to {new_status}.', 'success')
    else:
        flash('Invalid incident status.', 'danger')
        
    return redirect(url_for('incidents'))

@app.route('/incidents/export')
@login_required
def export_incidents():
    # CSV generation
    si = StringIO()
    cw = csv.writer(si)
    cw.writerow(['ID', 'Employee Name', 'Department', 'Incident Type', 'Description', 'Status', 'Image Filename', 'Created At'])
    
    if current_user.is_admin():
        records = Incidents.query.order_by(Incidents.created_at.desc()).all()
    else:
        records = Incidents.query.filter_by(employee_name=current_user.name).order_by(Incidents.created_at.desc()).all()
        
    for r in records:
        cw.writerow([r.id, r.employee_name, r.department, r.incident_type, r.description, r.status, r.image, r.created_at])
        
    response = Response(si.getvalue(), mimetype='text/csv')
    response.headers['Content-Disposition'] = f'attachment; filename=incidents_export_{datetime.now().strftime("%Y%m%d%H%M%S")}.csv'
    return response


# --- SAFETY QUIZ MODULE ---

@app.route('/quiz', methods=['GET', 'POST'])
@login_required
def quiz():
    if request.method == 'POST':
        # Score computation
        questions = QuizQuestions.query.all()
        score = 0
        total = len(questions)
        
        for q in questions:
            user_ans = request.form.get(f'question_{q.id}')
            if user_ans == q.correct_answer:
                score += 1
                
        percentage = int((score / total) * 100) if total > 0 else 0
        
        # Save score
        result = QuizResults(
            employee_name=current_user.name,
            score=percentage,
            date=datetime.now().strftime('%Y-%m-%d')
        )
        db.session.add(result)
        db.session.commit()
        
        # Pass data to results dashboard template
        return render_template('quiz.html', 
                               quiz_finished=True, 
                               score=percentage, 
                               correct_count=score, 
                               total_count=total)
                               
    # Normal GET route
    questions = QuizQuestions.query.all()
    leaderboard = QuizResults.query.order_by(QuizResults.score.desc(), QuizResults.date.desc()).limit(10).all()
    
    return render_template('quiz.html', 
                           quiz_finished=False, 
                           questions=questions, 
                           leaderboard=leaderboard)


# --- DOCUMENT REPOSITORY ---

@app.route('/documents', methods=['GET'])
@login_required
def documents():
    search_query = request.args.get('search', '', type=str)
    category_filter = request.args.get('category', '', type=str)
    
    query = Documents.query
    if search_query:
        query = query.filter(Documents.title.like(f'%{search_query}%'))
    if category_filter:
        query = query.filter_by(category=category_filter)
        
    docs_list = query.order_by(Documents.uploaded_at.desc()).all()
    categories = ['SOP Documents', 'Emergency Procedures', 'Safety Manuals', 'Maintenance Guidelines']
    
    return render_template('documents.html', 
                           documents=docs_list, 
                           categories=categories,
                           selected_category=category_filter,
                           search=search_query)

@app.route('/documents/upload', methods=['POST'])
@login_required
def upload_document():
    if not current_user.is_admin():
        flash('Permission denied. Admin role required.', 'danger')
        return redirect(url_for('documents'))
        
    title = request.form.get('title')
    category = request.form.get('category')
    file = request.files.get('document')
    
    if not title or not category or not file or file.filename == '':
        flash('All fields and a valid PDF file are required.', 'danger')
        return redirect(url_for('documents'))
        
    if allowed_doc(file.filename):
        filename = secure_filename(f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{file.filename}")
        file.save(os.path.join(app.config['DOCS_FOLDER'], filename))
        
        new_doc = Documents(
            title=title,
            category=category,
            file_path=filename
        )
        db.session.add(new_doc)
        db.session.commit()
        flash('Document uploaded successfully.', 'success')
    else:
        flash('Invalid document format. Only PDF files are allowed.', 'danger')
        
    return redirect(url_for('documents'))

@app.route('/documents/download/<filename>')
@login_required
def download_document(filename):
    return send_from_directory(app.config['DOCS_FOLDER'], filename, as_attachment=True)


# --- SAFETY ALERT SYSTEM ---

@app.route('/alerts', methods=['GET'])
@login_required
def alerts():
    alerts_list = Alerts.query.order_by(Alerts.created_at.desc()).all()
    return render_template('alerts.html', alerts=alerts_list)

@app.route('/alerts/add', methods=['POST'])
@login_required
def add_alert():
    if not current_user.is_admin():
        flash('Permission denied. Admin role required.', 'danger')
        return redirect(url_for('alerts'))
        
    title = request.form.get('title')
    description = request.form.get('description')
    priority = request.form.get('priority', 'Medium')
    
    if not title or not description:
        flash('All fields are required to publish an alert.', 'danger')
    else:
        new_alert = Alerts(title=title, description=description, priority=priority)
        db.session.add(new_alert)
        db.session.commit()
        flash('Safety alert published successfully.', 'success')
        
    return redirect(url_for('alerts'))

@app.route('/alerts/delete/<int:alert_id>', methods=['POST'])
@login_required
def delete_alert(alert_id):
    if not current_user.is_admin():
        flash('Permission denied. Admin role required.', 'danger')
        return redirect(url_for('alerts'))
        
    alert = Alerts.query.get_or_404(alert_id)
    db.session.delete(alert)
    db.session.commit()
    flash('Safety alert removed.', 'info')
    return redirect(url_for('alerts'))


# --- EMERGENCY CONTACTS ---

@app.route('/emergency-contacts/add', methods=['POST'])
@login_required
def add_emergency_contact():
    if not current_user.is_admin():
        flash('Permission denied. Admin role required.', 'danger')
        return redirect(url_for('dashboard'))
        
    department = request.form.get('department')
    contact_person = request.form.get('contact_person')
    phone_number = request.form.get('phone_number')
    
    if not department or not contact_person or not phone_number:
        flash('All fields are required to add an emergency contact.', 'danger')
    else:
        new_contact = EmergencyContacts(
            department=department,
            contact_person=contact_person,
            phone_number=phone_number
        )
        db.session.add(new_contact)
        db.session.commit()
        flash('Emergency contact added successfully.', 'success')
        
    return redirect(url_for('dashboard'))

@app.route('/emergency-contacts/delete/<int:contact_id>', methods=['POST'])
@login_required
def delete_emergency_contact(contact_id):
    if not current_user.is_admin():
        flash('Permission denied. Admin role required.', 'danger')
        return redirect(url_for('dashboard'))
        
    contact = EmergencyContacts.query.get_or_404(contact_id)
    db.session.delete(contact)
    db.session.commit()
    flash('Emergency contact deleted.', 'info')
    return redirect(url_for('dashboard'))


# --- ANALYTICS API FOR CHART.JS ---

@app.route('/api/analytics/attendance')
@login_required
def api_attendance_trend():
    if not current_user.is_admin():
        return jsonify({'error': 'Unauthorized'}), 403
        
    # Get last 7 days of attendance
    today = datetime.now()
    dates = [(today - timedelta(days=i)).strftime('%Y-%m-%d') for i in range(6, -1, -1)]
    
    data = []
    for d in dates:
        p_count = Attendance.query.filter_by(date=d, status='Present').count()
        a_count = Attendance.query.filter_by(date=d, status='Absent').count()
        l_count = Attendance.query.filter_by(date=d, status='On Leave').count()
        data.append({
            'date': d,
            'present': p_count,
            'absent': a_count,
            'leave': l_count
        })
    return jsonify(data)

@app.route('/api/analytics/incidents')
@login_required
def api_incidents_stats():
    if not current_user.is_admin():
        return jsonify({'error': 'Unauthorized'}), 403
        
    # Incidents breakdown by status and type
    pending = Incidents.query.filter_by(status='Pending').count()
    investigation = Incidents.query.filter_by(status='Under Investigation').count()
    closed = Incidents.query.filter_by(status='Closed').count()
    
    # Breakdown by incident type
    types = db.session.query(Incidents.incident_type, db.func.count(Incidents.id)).group_by(Incidents.incident_type).all()
    type_labels = [t[0] for t in types]
    type_counts = [t[1] for t in types]
    
    return jsonify({
        'status': {
            'Pending': pending,
            'Under Investigation': investigation,
            'Closed': closed
        },
        'types': {
            'labels': type_labels,
            'counts': type_counts
        }
    })

@app.route('/api/analytics/quizzes')
@login_required
def api_quizzes_stats():
    if not current_user.is_admin():
        return jsonify({'error': 'Unauthorized'}), 403
        
    # Get quiz scores categories distribution (0-40, 40-70, 70-100)
    score_ranges = {
        'Low (0-40%)': QuizResults.query.filter(QuizResults.score <= 40).count(),
        'Medium (41-70%)': QuizResults.query.filter((QuizResults.score > 40) & (QuizResults.score <= 70)).count(),
        'High (71-100%)': QuizResults.query.filter(QuizResults.score > 70).count()
    }
    return jsonify(score_ranges)


# --- ERROR HANDLERS ---

@app.errorhandler(404)
def page_not_found(e):
    return render_template('errors/404.html'), 404

@app.errorhandler(500)
def internal_server_error(e):
    return render_template('errors/500.html'), 500


# Run Server
if __name__ == '__main__':
    with app.app_context():
        # Initialize tables
        db.create_all()
        # Seed default data
        seed_database()
        
    # Start web portal
    app.run(host='0.0.0.0', port=5000, debug=True)
