from app import create_app, db
from app.models import Company, User, Alumni
# Note: Admin model doesn't exist separately, it's a role on User.

app = create_app('default')

def seed():
    with app.app_context():
        # Create Companies
        companies = [
            {'name': 'Google', 'industry': 'Technology'},
            {'name': 'Microsoft', 'industry': 'Technology'},
            {'name': 'Amazon', 'industry': 'Technology'},
            {'name': 'Goldman Sachs', 'industry': 'Finance'},
            {'name': 'McKinsey', 'industry': 'Consulting'}
        ]
        
        for c_data in companies:
            if not Company.query.filter_by(name=c_data['name']).first():
                c = Company(name=c_data['name'], industry=c_data['industry'])
                db.session.add(c)
        
        # Create Admin User
        if not User.query.filter_by(email='admin@ascend.com').first():
            u = User(name='System Admin', email='admin@ascend.com', role='admin')
            u.set_password('admin123')
            db.session.add(u)
            
        db.session.commit()
        print("Database seeded with Companies and Admin user.")

if __name__ == '__main__':
    seed()
