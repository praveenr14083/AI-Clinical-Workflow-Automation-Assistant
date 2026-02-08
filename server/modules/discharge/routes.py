from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from core.database import SessionLocal
from modules.discharge.schema import DischargeRequest
from modules.discharge.service import create_discharge
from modules.discharge.model import Discharge
from core.auth import require_clinical_access

router = APIRouter(prefix="/discharge", tags=["Discharge"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/generate")
def generate_discharge(
    data: DischargeRequest,
    db: Session = Depends(get_db),
    user=Depends(require_clinical_access),
):

    discharge = create_discharge(db, data)

    if not discharge:
        raise HTTPException(404, "Patient not found")

    return {"discharge_id": discharge.id, "summary": discharge.ai_summary}


@router.get("/")
def read_all(db: Session = Depends(get_db), user=Depends(require_clinical_access)):
    return db.query(Discharge).all()
