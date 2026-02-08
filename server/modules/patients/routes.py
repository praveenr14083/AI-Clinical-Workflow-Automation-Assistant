from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from core.database import SessionLocal
from modules.patients.schema import PatientCreate
from modules.patients.service import create_patient, get_patient, get_all_patients
from core.auth import require_clinical_access

router = APIRouter(prefix="/patients", tags=["Patients"])


def get_db():
    db = SessionLocal()
    yield db
    db.close()


@router.post("/")
def create(
    data: PatientCreate,
    db: Session = Depends(get_db),
    user=Depends(require_clinical_access),
):
    return create_patient(db, data.dict())


@router.get("/{pid}")
def read(
    pid: int, db: Session = Depends(get_db), user=Depends(require_clinical_access)
):
    return get_patient(db, pid)


@router.get("/")
def read_all(db: Session = Depends(get_db), user=Depends(require_clinical_access)):
    return get_all_patients(db)
