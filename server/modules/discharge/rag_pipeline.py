from groq import Groq
from core.config import GROQ_API_KEY
from modules.discharge.prompts import SYSTEM

client = Groq(api_key=GROQ_API_KEY)


def generate_summary(patient, discharge_data):

    prompt = f"""
Patient Name: {patient.name}
Age: {patient.age}
Address: {patient.address}

Admitted Date: {discharge_data.admitted_date}
Discharge Date: {discharge_data.discharge_date}

Diagnosis:
{discharge_data.diagnosis}

Treatment:
{discharge_data.treatment}

Prescription:
{discharge_data.prescription}

Generate professional discharge summary.
"""

    res = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": prompt},
        ],
    )

    return res.choices[0].message.content
