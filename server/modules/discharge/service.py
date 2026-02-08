from modules.discharge.rag_pipeline import generate_summary
from modules.patients.service import get_patient
from modules.discharge.model import Discharge


def create_discharge(db, discharge_request):

    patient = get_patient(db, discharge_request.patient_id)

    if not patient:
        return None

    # Generate AI Summary
    summary = generate_summary(patient, discharge_request)

    # Save to DB
    discharge = Discharge(
        patient_id=discharge_request.patient_id,
        admitted_date=discharge_request.admitted_date,
        discharge_date=discharge_request.discharge_date,
        diagnosis=discharge_request.diagnosis,
        treatment=discharge_request.treatment,
        prescription=discharge_request.prescription,
        ai_summary=summary,
    )

    db.add(discharge)
    db.commit()
    db.refresh(discharge)

    return discharge
