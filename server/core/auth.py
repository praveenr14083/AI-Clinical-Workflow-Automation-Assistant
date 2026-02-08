from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
from sqlalchemy.orm import Session

from core.config import JWT_SECRET, JWT_ALGO
from core.database import SessionLocal
from modules.users.model import User

security = HTTPBearer()


# -------------------------
# Get Current User
# -------------------------
def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
):
    token = credentials.credentials

    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGO])
        user_id = payload.get("user_id")

        if not user_id:
            raise HTTPException(401, "Invalid token")

    except JWTError:
        raise HTTPException(401, "Invalid token")

    with SessionLocal() as db:
        user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(401, "User not found")

    return user


# -------------------------
# FULL ACCESS
# Doctor + Admin
# -------------------------
def require_full_access(current_user: User = Depends(get_current_user)):
    if current_user.role not in ["doctor", "admin"]:
        raise HTTPException(403, "Full access required")
    return current_user


# -------------------------
# CLINICAL ACCESS
# Doctor + Nurse + Admin
# -------------------------
def require_clinical_access(current_user: User = Depends(get_current_user)):
    if current_user.role not in ["doctor", "nurse", "admin"]:
        raise HTTPException(403, "Clinical access required")
    return current_user
