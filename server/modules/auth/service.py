from modules.users.model import User
from core.security import verify_password, create_access_token


def login_user(db, email, password):

    user = db.query(User).filter(User.email == email).first()

    if not user:
        return None

    if not verify_password(password, user.password):
        return None

    token = create_access_token({"user_id": user.id, "role": user.role})

    return token, user.role
