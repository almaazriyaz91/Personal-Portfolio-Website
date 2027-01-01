from getpass import getpass
from app.database import SessionLocal
from app import crud, models
from app.auth import hash_password

def create_admin():
    print("\n=================== ADMIN CREATION ===================\n")

    username = input("Enter Admin Username: ").strip()

    if not username:
        print("Username cannot be empty.")
        return

    db = SessionLocal()

    try:
        existing_admin = crud.get_admin_by_username(
            db,
            username
        )

        if existing_admin:
            print("Admin username already exists!")
            return

        password = getpass("Enter Admin Password: ")
        confirm_password = getpass("Confirm Admin Password: ")

        if len(password) < 12:
            print("Password must contain at least 12 characters.")
            return

        if password != confirm_password:
            print("Passwords do not match!")
            return

        admin = models.AdminUser(
            username=username,
            password_hash=hash_password(password),
            is_active=True
        )

        db.add(admin)
        db.commit()

        print("\nAdmin Account Created Successfully!")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    create_admin()