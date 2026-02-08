from pydantic import BaseModel


class DischargeRequest(BaseModel):
    patient_id: int
    admitted_date: str
    discharge_date: str
    diagnosis: str
    treatment: str
    prescription: str


class DischargeResponse(BaseModel):
    discharge_id: int
    summary: str
