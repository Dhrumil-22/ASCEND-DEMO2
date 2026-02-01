from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db, login

@login.user_loader
def load_user(id):
    return User.query.get(int(id))

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), index=True)
    email = db.Column(db.String(120), index=True, unique=True)
    password_hash = db.Column(db.String(128))
    role = db.Column(db.String(20)) # 'student', 'alumni', 'admin'
    profile_pic = db.Column(db.String(120), default='default.jpg') # New: Profile Picture
    
    # Relationships
    student_profile = db.relationship('Student', backref='user', uselist=False)
    alumni_profile = db.relationship('Alumni', backref='user', uselist=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.email}>'

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    batch_year = db.Column(db.Integer)
    branch = db.Column(db.String(64))
    skills = db.Column(db.String(256)) # Comma separated skills
    
    questions = db.relationship('Question', backref='student', lazy='dynamic')
    referrals = db.relationship('Referral', backref='student', lazy='dynamic')

class Company(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), index=True, unique=True)
    industry = db.Column(db.String(64))
    
    alumni = db.relationship('Alumni', backref='company', lazy='dynamic')
    questions = db.relationship('Question', backref='company', lazy='dynamic')

class Alumni(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    current_company_id = db.Column(db.Integer, db.ForeignKey('company.id'))
    trust_score = db.Column(db.Integer, default=50)
    is_verified = db.Column(db.Boolean, default=False)
    accepting_questions = db.Column(db.Boolean, default=True)
    bio = db.Column(db.Text) # New: Mentor Bio
    
    responses = db.relationship('Response', backref='mentor', lazy='dynamic')
    referral_requests = db.relationship('Referral', backref='mentor', lazy='dynamic')

class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    body = db.Column(db.String(1000))
    timestamp = db.Column(db.DateTime, index=True, default=datetime.utcnow)
    urgency = db.Column(db.String(20)) # 'standard', 'high'
    status = db.Column(db.String(20), default='open') # 'open', 'answered', 'closed'
    skills_context = db.Column(db.Text) # New: Structured Context
    
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'))
    company_id = db.Column(db.Integer, db.ForeignKey('company.id'))
    
    responses = db.relationship('Response', backref='question', lazy='dynamic')

class Response(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    body = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, index=True, default=datetime.utcnow)
    
    question_id = db.Column(db.Integer, db.ForeignKey('question.id'))
    mentor_id = db.Column(db.Integer, db.ForeignKey('alumni.id'))
    
    feedback = db.relationship('Feedback', backref='response', uselist=False)

class Feedback(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    rating = db.Column(db.Integer) # 1-5
    outcome = db.Column(db.String(64)) # 'Helpful', 'Interview', 'Referral'
    
    response_id = db.Column(db.Integer, db.ForeignKey('response.id'))

class Referral(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    status = db.Column(db.String(20), default='pending') # 'pending', 'approved', 'rejected'
    resume_link = db.Column(db.String(256))
    portfolio_link = db.Column(db.String(256)) # New: Portfolio Link
    timestamp = db.Column(db.DateTime, index=True, default=datetime.utcnow)
    
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'))
    mentor_id = db.Column(db.Integer, db.ForeignKey('alumni.id'))
