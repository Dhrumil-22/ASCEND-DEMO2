from flask import render_template, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from app import db
from flask import Blueprint

admin = Blueprint('admin', __name__)
from app.models import User, Alumni, Question, Response

@admin.route('/dashboard')
@login_required
def dashboard():
    if current_user.role != 'admin':
        abort(403)
        
    stats = {
        'users': User.query.count(),
        'alumni': Alumni.query.count(),
        'verified_alumni': Alumni.query.filter_by(is_verified=True).count(),
        'questions': Question.query.count(),
        'responses': Response.query.count()
    }
    
    pending_alumni = Alumni.query.filter_by(is_verified=False).all()
    
    return render_template('admin/dashboard.html', stats=stats, pending_alumni=pending_alumni)

@admin.route('/verify/<int:id>')
@login_required
def verify_alumni(id):
    if current_user.role != 'admin':
        abort(403)
        
    alumni = Alumni.query.get_or_404(id)
    alumni.is_verified = True
    db.session.commit()
    
    flash(f'Verified alumni: {alumni.user.name}')
    return redirect(url_for('admin.dashboard'))
