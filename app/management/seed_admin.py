import argparse
from sqlmodel import Session, select
from app.db.session import engine, init_db
from app.models.user import User, GlobalRole
from app.core.security import get_password_hash

def seed_admin(email: str, password: str):
    init_db()
    with Session(engine) as session:
        exists = session.exec(select(User)).first()
        if exists:
            print("DB already has users. Seed aborted.")
            return
        user = User(email=email.lower().strip(), password_hash=get_password_hash(password), role=GlobalRole.admin)
        session.add(user)
        session.commit()
        session.refresh(user)
        print("Admin created:", user.email)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--email", required=True)
    parser.add_argument("--password", required=True)
    args = parser.parse_args()
    if len(args.password) < 8:
        raise SystemExit("Password must be at least 8 characters")
    seed_admin(args.email, args.password)