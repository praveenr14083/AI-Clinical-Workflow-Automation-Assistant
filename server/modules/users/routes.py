from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from core.database import SessionLocal
from modules.users.schema import UserCreate
from modules.users.service import create_user, get_all_users
from core.auth import require_full_access

router = APIRouter(prefix="/users", tags=["Users"])


def get_db():
    db = SessionLocal()
    yield db
    db.close()


@router.post("/create")
def create(
    data: UserCreate, db: Session = Depends(get_db), user=Depends(require_full_access)
):
    return create_user(db, data.email, data.password, data.role)


@router.get("/")
def read_all(db: Session = Depends(get_db), user=Depends(require_full_access)):
    return get_all_users(db)
