from getpass import getpass

from backend.app.database import Base, engine, SessionLocal
from backend.app.models import User
from backend.app.security import hash_password


def create_admin():

    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        full_name = input("Admin full name: ").strip()
        email = input("Admin email: ").strip().lower()

        if not full_name or not email:
            print("Name and email are required.")
            return

        existing_user = db.query(User).filter(
            User.email == email
        ).first()

        if existing_user:
            print("This email is already registered.")
            return

        password = getpass("Admin password: ")
        confirm_password = getpass("Confirm password: ")

        if len(password) < 8:
            print("Password must contain at least 8 characters.")
            return

        if password != confirm_password:
            print("Passwords do not match.")
            return

        admin = User(
            full_name=full_name,
            email=email,
            hashed_password=hash_password(password),
            role="admin"
        )

        db.add(admin)
        db.commit()

        print("Administrator created successfully!")

    finally:
        db.close()


if __name__ == "__main__":
    create_admin()