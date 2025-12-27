import os
import sys

# Add the app directory to the Python path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app import create_app, db
from app.models import User
from werkzeug.security import generate_password_hash


def setup_database():
    app = create_app()

    with app.app_context():
        # Create all tables
        db.create_all()

        # Check if admin user exists
        admin_exists = User.query.filter_by(username='admin').first()

        if not admin_exists:
            # Create admin user
            admin = User(
                username='admin',
                email=os.environ.get('ADMIN_EMAIL', 'admin@example.com'),
                password_hash=generate_password_hash(os.environ.get('ADMIN_PASSWORD', 'admin123')),
                is_admin=True,
                is_confirmed=True
            )
            db.session.add(admin)
            db.session.commit()
            print("Admin user created successfully!")
        else:
            print("Admin user already exists.")

        print("Database setup completed!")


if __name__ == '__main__':
    setup_database()