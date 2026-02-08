from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from datetime import datetime
from core.database import Base


class Discharge(Base):
    __tablename__ = "discharges"

    id = Column(Integer, primary_key=True, index=True)

    patient_id = Column(Integer, ForeignKey("patients.id"))

    admitted_date = Column(String)
    discharge_date = Column(String)

    diagnosis = Column(String)
    treatment = Column(String)
    prescription = Column(String)

    ai_summary = Column(String)

    created_at = Column(DateTime, default=datetime.utcnow)
