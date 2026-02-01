from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, current_user
from app import db
from flask import Blueprint

auth = Blueprint('auth', __name__)
from app.models import User, Student, Alumni
from werkzeug.security import check_password_hash # Already imported in models but explicit here if needed for logic

@auth.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        remember = True if request.form.get('remember') else False
        
        user = User.query.filter_by(email=email).first()
        
        if not user or not user.check_password(password):
            flash('Please check your login details and try again.')
            return redirect(url_for('auth.login'))
            
        login_user(user, remember=remember)
        
        # Redirect based on role
        if user.role == 'student':
            return redirect(url_for('main.student_dashboard'))
        elif user.role == 'alumni':
            return redirect(url_for('main.mentor_dashboard'))
        elif user.role == 'admin':
            return redirect(url_for('admin.dashboard'))
        else:
            return redirect(url_for('main.index'))
            
    return render_template('auth/login.html')

@auth.route('/register', methods=['GET', 'POST'])
def register():
    from app.models import Company # Import here to avoid circular if any
    
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
        
    if request.method == 'POST':
        email = request.form.get('email')
        name = request.form.get('name')
        password = request.form.get('password')
        role = request.form.get('role') # 'student' or 'alumni'
        company_id = request.form.get('company_id')
        
        user = User.query.filter_by(email=email).first()
        if user:
            flash('Email address already exists')
            return redirect(url_for('auth.register'))
            
        new_user = User(email=email, name=name, role=role)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit() # Commit to get ID
        
        # Create role specific profile
        if role == 'student':
            # Initialize empty student profile
            new_student = Student(user_id=new_user.id)
            db.session.add(new_student)
        elif role == 'alumni':
            # Initialize alumni profile
            new_alumni = Alumni(user_id=new_user.id)
            if company_id:
                new_alumni.current_company_id = int(company_id)
            db.session.add(new_alumni)
            
        db.session.commit()
        
        flash('Account created successfully! Please log in.')
        return redirect(url_for('auth.login'))
    
    companies = Company.query.all()
    return render_template('auth/register.html', companies=companies)

@auth.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('main.index'))
