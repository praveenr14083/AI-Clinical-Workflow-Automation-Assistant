from modules.patients.model import Patient


def create_patient(db, data):
    patient = Patient(**data)
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return patient


def get_patient(db, pid):
    return db.query(Patient).filter(Patient.id == pid).first()


def get_all_patients(db):
    return db.query(Patient).all()
