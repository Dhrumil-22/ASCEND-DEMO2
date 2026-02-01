import os
from app import create_app, db
from app.models import User, Student, Alumni, Company, Question, Response, Feedback, Referral

app = create_app(os.getenv('FLASK_CONFIG') or 'default')

@app.shell_context_processor
def make_shell_context():
    return {
        'db': db, 
        'User': User, 
        'Student': Student, 
        'Alumni': Alumni, 
        'Company': Company,
        'Question': Question,
        'Response': Response,
        'Feedback': Feedback,
        'Referral': Referral
    }

if __name__ == '__main__':
    app.run(debug=True)
