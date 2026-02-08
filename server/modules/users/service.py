from modules.users.model import User
from core.security import hash_password


def create_user(db, email, password, role):
    user = User(email=email, password=hash_password(password), role=role)
    db.add(user)
    db.commit()
    return user


def get_all_users(db):
    return db.query(User).all()
