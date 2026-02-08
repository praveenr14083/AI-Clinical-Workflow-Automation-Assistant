from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime
from core.database import Base


class Patient(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True)
    name = Column(String)
    age = Column(Integer)
    address = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
