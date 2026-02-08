from passlib.hash import argon2
from jose import jwt
from datetime import datetime, timedelta
from core.config import JWT_SECRET, JWT_ALGO


# -------------------------
# PASSWORD HASHING
# -------------------------
def hash_password(password: str) -> str:
    return argon2.hash(password)


def verify_password(password: str, hashed: str) -> bool:
    return argon2.verify(password, hashed)


# -------------------------
# JWT TOKEN
# -------------------------
def create_access_token(data: dict):
    payload = data.copy()
    payload["exp"] = datetime.utcnow() + timedelta(hours=12)

    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGO)
