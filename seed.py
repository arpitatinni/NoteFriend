from app import create_app, db
from app.models import Department, Course, User
from flask_bcrypt import Bcrypt

app = create_app()
bcrypt = Bcrypt(app)

with app.app_context():
    db.create_all()

    # Only seed if empty
    if Department.query.count() == 0:

        # Departments
        cse = Department(name='CSE')
        eee = Department(name='EEE')
        bba = Department(name='BBA')
        db.session.add_all([cse, eee, bba])
        db.session.commit()

        # Courses
        courses = [
            Course(name='Data Structures',        code='CSE301', department_id=cse.id),
            Course(name='Algorithms',              code='CSE302', department_id=cse.id),
            Course(name='Database Systems',        code='CSE303', department_id=cse.id),
            Course(name='Operating Systems',       code='CSE401', department_id=cse.id),
            Course(name='Computer Networks',       code='CSE402', department_id=cse.id),
            Course(name='Circuit Analysis',        code='EEE201', department_id=eee.id),
            Course(name='Digital Electronics',     code='EEE202', department_id=eee.id),
            Course(name='Principles of Marketing', code='BBA301', department_id=bba.id),
        ]
        db.session.add_all(courses)
        db.session.commit()

        # Admin user
        hashed_pw = bcrypt.generate_password_hash('admin123').decode('utf-8')
        admin = User(username='admin', email='admin@examarchive.com',
                     password=hashed_pw, is_admin=True)
        db.session.add(admin)
        db.session.commit()

        print("✅ Database seeded successfully!")
        print("   Admin login → email: admin@examarchive.com / password: admin123")
    else:
        print("Database already has data, skipping seed.")