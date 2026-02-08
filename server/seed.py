"""
Seed Script
-----------
Creates default users:
- 1 Doctor
- 2 Nurses
"""

from core.database import Base, engine, SessionLocal
from modules.users.model import User
from core.security import hash_password


# -----------------------------
# Create Tables
# -----------------------------
print("Creating tables if not exists...")
Base.metadata.create_all(bind=engine)


# -----------------------------
# DB Session
# -----------------------------
db = SessionLocal()


# -----------------------------
# Seed Users Data
# -----------------------------
seed_users = [
    {"email": "doctor@hospital.com", "password": "doctor123", "role": "doctor"},
    {"email": "nurse1@hospital.com", "password": "nurse123", "role": "nurse"},
    {"email": "nurse2@hospital.com", "password": "nurse123", "role": "nurse"},
]


# -----------------------------
# Insert Logic
# -----------------------------
def seed_users_to_db():
    print("Seeding users...")

    for u in seed_users:

        # Check if user exists
        existing = db.query(User).filter(User.email == u["email"]).first()

        if existing:
            print(f"User already exists → {u['email']}")
            continue

        new_user = User(
            email=u["email"],
            password=hash_password(u["password"]),  # ARGON2 hashing
            role=u["role"],
        )

        db.add(new_user)
        print(f"Inserted → {u['email']} ({u['role']})")

    db.commit()
    print("Seed completed successfully ✅")


# -----------------------------
# Run Seed
# -----------------------------
if __name__ == "__main__":
    seed_users_to_db()
