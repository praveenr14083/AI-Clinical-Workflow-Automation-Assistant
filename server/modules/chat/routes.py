from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from core.database import SessionLocal
from modules.chat.schema import ChatRequest, ChatResponse
from modules.chat.service import ask_patient_question
from core.auth import require_clinical_access

router = APIRouter(prefix="/chat", tags=["Patient Chat"])


# -----------------------------
# DB Dependency
# -----------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# -----------------------------
# Chat Endpoint
# -----------------------------
@router.post("/", response_model=ChatResponse)
def patient_chat(
    data: ChatRequest,
    db: Session = Depends(get_db),
    user=Depends(require_clinical_access),
):
    answer = ask_patient_question(db, data.question)
    return ChatResponse(answer=answer)
