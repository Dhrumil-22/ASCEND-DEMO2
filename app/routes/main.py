from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app import db
from flask import Blueprint

main = Blueprint('main', __name__)
from app.models import Question, Company, Alumni, Response, Feedback, Referral, Student
from app.matching import MatchMentor
from app.queue_manager import queue_manager
from app.trust_calc import TrustCalculator
from datetime import datetime

@main.route('/')
def index():
    return render_template('index.html')

@main.route('/companies')
def companies():
    industry_filter = request.args.get('industry')
    query = Company.query
    if industry_filter:
        query = query.filter_by(industry=industry_filter)
    
    companies = query.all()
    
    # Get unique industries for filter
    industries = db.session.query(Company.industry).distinct().all()
    industries = [i[0] for i in industries]
    
    return render_template('main/companies.html', companies=companies, industries=industries)


@main.route('/dashboard/student')
@login_required
def student_dashboard():
    if current_user.role != 'student':
        return redirect(url_for('main.index'))
    
    my_questions = Question.query.filter_by(student_id=current_user.student_profile.id).order_by(Question.timestamp.desc()).all()
    companies = Company.query.all()
    
    # Calculate Queue Position for Open Questions
    for q in my_questions:
        if q.status == 'open':
            # Count how many open questions for same company are ahead (older timestamp or high priority)
            # Simplified FIFO logic:
            ahead_count = Question.query.filter(
                Question.company_id == q.company_id,
                Question.status == 'open',
                Question.timestamp < q.timestamp
            ).count()
            q.queue_position = ahead_count + 1
        else:
            q.queue_position = None
            
    return render_template('main/student_dashboard.html', questions=my_questions, companies=companies)

@main.route('/dashboard/mentor')
@login_required
def mentor_dashboard():
    if current_user.role != 'alumni':
        return redirect(url_for('main.index'))
    
    mentor = current_user.alumni_profile
    # Get questions assigned to this mentor's company (Logic from DESIGN: "View Queue -> See questions assigned by Algorithm")
    # Actually, the matching algorithm picks a mentor. 
    # But we don't store the assignment in DB until they *answer* in the current model (Response).
    # We might need to query the QueueManager? 
    # Or simplified: Mentor sees Open questions for their company.
    
    # Let's show Open questions for their company
    if mentor.current_company_id:
        # Check queue
        # For simplicity in this implementation, we query DB for OPEN questions for the company
        # QueueManager manages the *order*, but DB is source of truth.
        assigned_questions = Question.query.filter_by(
            company_id=mentor.current_company_id, 
            status='open'
        ).all()
        # Sort by urgency/timestamp logic could apply here
    else:
        assigned_questions = []

    my_responses = Response.query.filter_by(mentor_id=mentor.id).order_by(Response.timestamp.desc()).all()
    
    return render_template('main/mentor_dashboard.html', questions=assigned_questions, responses=my_responses, mentor=mentor)

@main.route('/ask', methods=['POST'])
@login_required
def ask_question():
    if current_user.role != 'student':
        abort(403)
        
    company_id = request.form.get('company_id')
    body = request.form.get('body')
    context = request.form.get('context')
    urgency = request.form.get('urgency', 'standard')
    
    if not company_id or not body:
        flash('Please fill all fields')
        return redirect(url_for('main.student_dashboard'))
        
    question = Question(
        body=body,
        skills_context=context,
        urgency=urgency,
        student_id=current_user.student_profile.id,
        company_id=company_id,
        status='open'
    )
    db.session.add(question)
    db.session.commit()
    
    # Add to Queue
    queue_manager.add_question(question)
    
    # Trigger matching immediately? Or let Mentor pick?
    # Design says: "Assigns the best available mentor".
    # Since we don't have an 'assigned_to_mentor' field on Question, 
    # we just put it in the queue. Mentors of that company will see it.
    
    flash('Question posted successfully!')
    return redirect(url_for('main.student_dashboard'))

@main.route('/question/<int:id>', methods=['GET', 'POST'])
@login_required
def view_question(id):
    question = Question.query.get_or_404(id)
    
    # Answer logic
    if request.method == 'POST':
        if current_user.role != 'alumni':
            abort(403)
            
        mentor = current_user.alumni_profile
        
        # Strict Verification Check
        if not mentor.is_verified:
            flash('Your account is pending verification. You cannot answer questions yet.')
            return redirect(url_for('main.view_question', id=id))
            
        body = request.form.get('body')
        response = Response(
            body=body,
            question_id=question.id,
            mentor_id=mentor.id
        )
        db.session.add(response)
        question.status = 'answered'
        
        # Update Trust
        TrustCalculator.update_trust_score(mentor, 'helpful_answer')
        
        db.session.commit()
        flash('Answer submitted!')
        return redirect(url_for('main.mentor_dashboard'))

    return render_template('main/view_question.html', question=question)

@main.route('/profile', methods=['GET', 'POST'])
@login_required
def edit_profile():
    if request.method == 'POST':
        current_user.name = request.form.get('name')
        
        if current_user.role == 'student':
            student = current_user.student_profile
            student.batch_year = request.form.get('batch_year')
            student.branch = request.form.get('branch')
            student.skills = request.form.get('skills')
            
        elif current_user.role == 'alumni':
            alumni = current_user.alumni_profile
            alumni.bio = request.form.get('bio')
            alumni.current_company_id = int(request.form.get('company_id'))
            
        if 'profile_pic' in request.files:
            file = request.files['profile_pic']
            if file and file.filename != '':
                from werkzeug.utils import secure_filename
                import os
                from flask import current_app
                
                filename = secure_filename(file.filename)
                # Ensure unique filename to avoid overwrites (append timestamp)
                timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
                filename = f"{timestamp}_{filename}"
                
                file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
                current_user.profile_pic = filename
        
        db.session.commit()
        flash('Profile updated successfully.')
        return redirect(url_for('main.edit_profile'))
    
    companies = Company.query.all()
    return render_template('main/profile.html', companies=companies)

@main.route('/knowledge_base')
def knowledge_base():
    query = request.args.get('q')
    results = []
    
    if query:
        # Search in Question Body or Response Body
        # We only want Answered questions
        results = Question.query.filter(
            Question.status == 'answered'
        ).outerjoin(Response).filter(
            (Question.body.contains(query)) | 
            (Response.body.contains(query)) |
            (Question.skills_context.contains(query))
        ).all()
        
    return render_template('main/knowledge_base.html', results=results)

@main.route('/toggle_availability')
@login_required
def toggle_availability():
    if current_user.role != 'alumni':
        abort(403)
    
    mentor = current_user.alumni_profile
    mentor.accepting_questions = not mentor.accepting_questions
    db.session.commit()
    return redirect(url_for('main.mentor_dashboard'))
