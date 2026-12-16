import argparse
from getpass import getpass
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.user import User, UserRole

def main():
    parser = argparse.ArgumentParser(description="Create a doctor/admin account.")
    parser.add_argument("--role", choices=["doctor", "admin"], required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--email", required=True)
    parser.add_argument("--specialization", default=None)
    args = parser.parse_args()
    password = getpass("Password (min 8 characters): ")
    if len(password) < 8:
        raise SystemExit("Password must contain at least 8 characters.")
    db: Session = SessionLocal()
    try:
        if db.query(User).filter(User.email == args.email).first():
            raise SystemExit("Email already registered.")
        user = User(full_name=args.name, email=args.email,
                    password_hash=hash_password(password), role=UserRole(args.role),
                    specialization=args.specialization if args.role == "doctor" else None)
        db.add(user); db.commit()
        print(f"Created {args.role}: {args.email} (id={user.id})")
    finally:
        db.close()

if __name__ == "__main__":
    main()
