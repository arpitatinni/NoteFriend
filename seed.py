from app import create_app, db
from app.models import User
from flask_bcrypt import Bcrypt

app = create_app()
bcrypt = Bcrypt(app)

with app.app_context():
    db.drop_all()    # delete old database completely
    db.create_all()  # create fresh with new structure

    hashed_pw = bcrypt.generate_password_hash('admin123').decode('utf-8')
    admin = User(
        username = 'admin',
        email    = 'admin@examarchive.com',
        password = hashed_pw,
        is_admin = True
    )
    db.session.add(admin)
    db.session.commit()

    print("✅ Fresh database created!")
    print("   Admin → email: admin@examarchive.com / password: admin123")