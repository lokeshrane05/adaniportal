from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class User(db.Model, UserMixin):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), default='Employee', nullable=False)  # Admin or Employee
    department = db.Column(db.String(100), nullable=True)

    def is_admin(self):
        return self.role.lower() == 'admin'

class Attendance(db.Model):
    __tablename__ = 'attendance'
    id = db.Column(db.Integer, primary_key=True)
    employee_name = db.Column(db.String(100), nullable=False)
    employee_id = db.Column(db.String(50), nullable=False)
    date = db.Column(db.String(10), nullable=False)  # Format: YYYY-MM-DD
    status = db.Column(db.String(20), nullable=False)  # Present, Absent, On Leave
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class SafetyRules(db.Model):
    __tablename__ = 'safety_rules'
    id = db.Column(db.Integer, primary_key=True)
    category = db.Column(db.String(50), nullable=False)  # Boiler Safety, Turbine Safety, Electrical Safety, Fire Safety, PPE Guidelines
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Incidents(db.Model):
    __tablename__ = 'incidents'
    id = db.Column(db.Integer, primary_key=True)
    employee_name = db.Column(db.String(100), nullable=False)
    department = db.Column(db.String(100), nullable=False)
    incident_type = db.Column(db.String(50), nullable=False)  # Near Miss, Injury, Equipment Failure, Spill, etc.
    description = db.Column(db.Text, nullable=False)
    image = db.Column(db.String(200), nullable=True)  # Filename in static/uploads
    status = db.Column(db.String(30), default='Pending', nullable=False)  # Pending, Under Investigation, Closed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class QuizQuestions(db.Model):
    __tablename__ = 'quiz_questions'
    id = db.Column(db.Integer, primary_key=True)
    question = db.Column(db.Text, nullable=False)
    option_a = db.Column(db.String(200), nullable=False)
    option_b = db.Column(db.String(200), nullable=False)
    option_c = db.Column(db.String(200), nullable=False)
    option_d = db.Column(db.String(200), nullable=False)
    correct_answer = db.Column(db.String(1), nullable=False)  # A, B, C, D

class QuizResults(db.Model):
    __tablename__ = 'quiz_results'
    id = db.Column(db.Integer, primary_key=True)
    employee_name = db.Column(db.String(100), nullable=False)
    score = db.Column(db.Integer, nullable=False)
    date = db.Column(db.String(10), nullable=False)  # Format: YYYY-MM-DD

class Documents(db.Model):
    __tablename__ = 'documents'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    category = db.Column(db.String(100), nullable=False)  # SOP Documents, Emergency Procedures, Safety Manuals, Maintenance Guidelines
    file_path = db.Column(db.String(255), nullable=False)  # Path relative to static/uploads/docs
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)

class Alerts(db.Model):
    __tablename__ = 'alerts'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    priority = db.Column(db.String(20), default='Medium', nullable=False)  # High, Medium, Low
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class EmergencyContacts(db.Model):
    __tablename__ = 'emergency_contacts'
    id = db.Column(db.Integer, primary_key=True)
    department = db.Column(db.String(100), nullable=False)
    contact_person = db.Column(db.String(100), nullable=False)
    phone_number = db.Column(db.String(20), nullable=False)
