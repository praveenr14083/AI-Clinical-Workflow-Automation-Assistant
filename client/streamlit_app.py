import streamlit as st
import requests
import pandas as pd
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
import io
from datetime import datetime

# --- Configuration ---
API_BASE_URL = "http://localhost:8000"

st.set_page_config(page_title="Clinical Automation", layout="wide", page_icon="🏥")

# --- Styling ---
st.markdown(
    """
<style>
.main { background-color: #f8f9fa; }
.stButton>button {
    width: 100%;
    border-radius: 5px;
    height: 3em;
    background-color: #007bff;
    color: white;
}
</style>
""",
    unsafe_allow_html=True,
)

# --- Session State ---
if "access_token" not in st.session_state:
    st.session_state.access_token = None
if "role" not in st.session_state:
    st.session_state.role = None
if "user_email" not in st.session_state:
    st.session_state.user_email = None
if "messages" not in st.session_state:
    st.session_state.messages = []


# ------------------------------------------------
# API Helper
# ------------------------------------------------
def api_request(method, endpoint, data=None, params=None):
    headers = {}
    if st.session_state.access_token:
        headers["Authorization"] = f"Bearer {st.session_state.access_token}"

    try:
        url = f"{API_BASE_URL}{endpoint}"

        if method == "GET":
            res = requests.get(url, headers=headers, params=params)
        elif method == "POST":
            res = requests.post(url, headers=headers, json=data)
        else:
            return None

        if res.status_code == 401:
            st.warning("Session expired. Please login again.")
            st.session_state.access_token = None
            st.rerun()

        return res

    except Exception as e:
        st.error(f"API Error: {e}")
        return None


# ------------------------------------------------
# Safe Dataframe Viewer
# ------------------------------------------------
def safe_dataframe(res, expected_cols=None):
    if not res or res.status_code != 200:
        st.error("Failed to fetch data")
        return

    data = res.json()

    if not data:
        st.info("No data available")
        return

    df = pd.DataFrame(data)

    if expected_cols:
        available = [c for c in expected_cols if c in df.columns]

        if available:
            st.dataframe(df[available], use_container_width=True)
        else:
            st.warning("Unexpected data format")
            st.write(df)
    else:
        st.dataframe(df, use_container_width=True)


def generate_pdf(summary_text, patient_name):

    import re

    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=25 * mm,
        rightMargin=25 * mm,
        topMargin=20 * mm,
        bottomMargin=25 * mm,
    )

    # -----------------------------
    # CLEAN TEXT
    # -----------------------------
    clean_summary = re.sub(r"[\*\■\•]+", "", summary_text)

    # Remove signature from AI text (we will add manually)
    clean_summary = re.sub(r"Signature:.*", "", clean_summary, flags=re.IGNORECASE)

    # -----------------------------
    # SPLIT INTO PARAGRAPHS
    # -----------------------------
    paragraphs = [p.strip() for p in clean_summary.split(".") if p.strip()]

    # -----------------------------
    # STYLES
    # -----------------------------
    title_style = ParagraphStyle(
        name="TitleStyle",
        fontSize=18,
        leading=22,
        textColor=colors.HexColor("#0B5394"),
        alignment=1,
        spaceAfter=12,
        fontName="Helvetica-Bold",
    )

    subtitle_style = ParagraphStyle(
        name="SubtitleStyle",
        fontSize=12,
        alignment=1,
        spaceAfter=14,
        fontName="Helvetica",
    )

    section_style = ParagraphStyle(
        name="SectionStyle",
        fontSize=14,
        leading=18,
        textColor=colors.HexColor("#0B5394"),
        spaceAfter=10,
        fontName="Helvetica-Bold",
    )

    normal_style = ParagraphStyle(
        name="NormalStyle",
        fontSize=11,
        leading=18,
        spaceAfter=8,
        fontName="Helvetica",
    )

    footer_style = ParagraphStyle(
        name="FooterStyle",
        fontSize=9,
        alignment=1,
        textColor=colors.grey,
    )

    # -----------------------------
    # BUILD DOCUMENT
    # -----------------------------
    elements = []

    # HEADER
    elements.append(Paragraph("CLINICAL AUTOMATION SYSTEM", title_style))
    elements.append(Paragraph("AI Assisted Discharge Summary", subtitle_style))
    elements.append(Spacer(1, 12))

    # -----------------------------
    # PATIENT INFO TABLE
    # -----------------------------
    patient_data = [
        ["Patient Name", patient_name],
        ["Generated Date", datetime.now().strftime("%d %b %Y %I:%M %p")],
    ]

    table = Table(patient_data, colWidths=[140, 300])

    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#E8F0FE")),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )

    elements.append(table)
    elements.append(Spacer(1, 20))

    # -----------------------------
    # CLINICAL SUMMARY
    # -----------------------------
    elements.append(Paragraph("Clinical Summary", section_style))

    for para in paragraphs:
        elements.append(Paragraph(para + ".", normal_style))

    elements.append(Spacer(1, 40))

    # -----------------------------
    # SIGNATURE AREA (Hospital Standard)
    # -----------------------------
    sign_table = Table(
        [
            ["Doctor / Authorized Signatory", ""],
            ["Signature:", "________________________"],
            ["Date:", datetime.now().strftime("%d %b %Y")],
        ],
        colWidths=[200, 240],
    )

    sign_table.setStyle(
        TableStyle(
            [
                ("LINEBELOW", (1, 1), (1, 1), 0.5, colors.black),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )

    elements.append(sign_table)

    elements.append(Spacer(1, 20))

    # -----------------------------
    # FOOTER
    # -----------------------------
    elements.append(
        Paragraph(
            "Generated by Clinical Automation System",
            footer_style,
        )
    )

    # -----------------------------
    # BUILD PDF
    # -----------------------------
    doc.build(elements)

    buffer.seek(0)
    return buffer


# ------------------------------------------------
# LOGIN PAGE
# ------------------------------------------------
def login_page():
    st.title("🏥 Clinical Automation Login")

    with st.form("login"):
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")

        if st.form_submit_button("Login"):
            try:
                res = requests.post(
                    f"{API_BASE_URL}/auth/login",
                    json={"email": email, "password": password},
                )

                if res.status_code == 200:
                    data = res.json()

                    st.session_state.access_token = data["access_token"]
                    st.session_state.role = data["role"]
                    st.session_state.user_email = email

                    st.success("Login success")

                    st.rerun()

                else:
                    st.error("Invalid credentials")

            except Exception as e:
                st.error(f"Login Error: {e}")


# ------------------------------------------------
# DASHBOARD
# ------------------------------------------------
def dashboard_page():
    st.title("📊 Dashboard")

    users = api_request("GET", "/users/")
    patients = api_request("GET", "/patients/")
    discharge = api_request("GET", "/discharge/")

    u = len(users.json()) if users and users.status_code == 200 else 0
    p = len(patients.json()) if patients and patients.status_code == 200 else 0
    d = len(discharge.json()) if discharge and discharge.status_code == 200 else 0

    c1, c2, c3 = st.columns(3)
    c1.metric("Users", u)
    c2.metric("Patients", p)
    c3.metric("Summaries", d)


# ------------------------------------------------
# USER MANAGEMENT
# ------------------------------------------------
def user_management_page():
    if st.session_state.role not in ["admin", "doctor"]:
        st.error("Access Denied")
        return

    st.title("👤 User Management")

    with st.form("create_user"):
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        role = st.selectbox("Role", ["doctor", "nurse", "admin"])

        if st.form_submit_button("Create"):
            res = api_request(
                "POST",
                "/users/create",
                {"email": email, "password": password, "role": role},
            )

            if res and res.status_code == 200:
                st.success("User created")
                st.rerun()
            else:
                st.error("Failed")

    st.subheader("All Users")
    res = api_request("GET", "/users/")
    safe_dataframe(res, ["id", "email", "role", "created_at"])


# ------------------------------------------------
# PATIENT MANAGEMENT
# ------------------------------------------------
def patient_management_page():
    st.title("🛌 Patient Records")

    with st.form("create_patient"):
        name = st.text_input("Name")
        age = st.number_input("Age", 0, 120)
        address = st.text_area("Address")

        if st.form_submit_button("Register"):
            res = api_request(
                "POST", "/patients/", {"name": name, "age": age, "address": address}
            )

            if res and res.status_code == 200:
                st.success("Patient Registered")
                st.rerun()
            else:
                st.error("Failed")

    st.subheader("All Patients")
    res = api_request("GET", "/patients/")
    safe_dataframe(res, ["id", "name", "age", "address", "created_at"])


# ------------------------------------------------
# DISCHARGE PAGE
# ------------------------------------------------
def discharge_page():
    st.title("📄 AI Discharge Summary Generator")

    # ---------------------------------
    # Load Patients
    # ---------------------------------
    patients_res = api_request("GET", "/patients/")

    if not patients_res or patients_res.status_code != 200:
        st.error("Unable to load patients")
        return

    patients = patients_res.json()

    if not patients:
        st.warning("No patients found. Please register patient first.")
        return

    patient_options = {
        f"{p.get('name', 'Unknown')} (ID:{p.get('id')})": p.get("id") for p in patients
    }

    # ---------------------------------
    # Discharge Form
    # ---------------------------------
    with st.form("discharge_form"):

        st.subheader("👤 Patient Selection")

        patient_label = st.selectbox("Select Patient", list(patient_options.keys()))
        patient_id = patient_options[patient_label]

        st.divider()

        st.subheader("📅 Admission Details")

        col1, col2 = st.columns(2)

        with col1:
            admitted_date = st.date_input("Admitted Date")

        with col2:
            discharge_date = st.date_input("Discharge Date")

        st.divider()

        st.subheader("🩺 Clinical Information")

        diagnosis = st.text_area("Diagnosis")
        treatment = st.text_area("Treatment Given")
        prescription = st.text_area("Prescription On Discharge")

        submit = st.form_submit_button("✨ Generate AI Summary")

    # ---------------------------------
    # Submit Logic
    # ---------------------------------
    if submit:

        payload = {
            "patient_id": patient_id,
            "admitted_date": str(admitted_date),
            "discharge_date": str(discharge_date),
            "diagnosis": diagnosis,
            "treatment": treatment,
            "prescription": prescription,
        }

        with st.spinner("Generating AI Summary..."):
            res = api_request("POST", "/discharge/generate", payload)

        if res and res.status_code == 200:
            data = res.json()

            st.session_state.last_summary = data.get("summary")
            st.session_state.last_patient = patient_label

            st.success("✅ Summary Generated Successfully")

        else:
            st.error("❌ Failed to generate summary")

    # ---------------------------------
    # Show Generated Summary
    # ---------------------------------
    if "last_summary" in st.session_state:

        st.divider()
        st.subheader(f"🧾 Generated Summary — {st.session_state.last_patient}")

        st.info(st.session_state.last_summary)

        pdf_file = generate_pdf(
            st.session_state.last_summary, st.session_state.last_patient
        )

        st.download_button(
            "⬇ Download Summary PDF",
            data=pdf_file,
            file_name=f"Summary_{st.session_state.last_patient}.pdf",
            mime="application/pdf",
        )

    # ---------------------------------
    # Previous Discharges Table
    # ---------------------------------
    st.divider()
    st.subheader("📚 Previous Discharge Records")

    discharge_res = api_request("GET", "/discharge/")

    safe_dataframe(
        discharge_res,
        [
            "id",
            "patient_id",
            "admitted_date",
            "discharge_date",
            "diagnosis",
            "created_at",
        ],
    )


# ------------------------------------------------
# CHAT PAGE
# ------------------------------------------------
def chat_page():
    st.title("💬 Patient Assistant")

    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])

    if prompt := st.chat_input("Ask about patient..."):
        st.session_state.messages.append({"role": "user", "content": prompt})

        res = api_request("POST", "/chat/", {"question": prompt})

        if res and res.status_code == 200:
            ans = res.json()["answer"]
            st.session_state.messages.append({"role": "assistant", "content": ans})
            st.rerun()


# ------------------------------------------------
# MAIN APP
# ------------------------------------------------
if not st.session_state.access_token:
    login_page()
else:
    st.sidebar.title("🏥 Clinical System")
    st.sidebar.write(st.session_state.user_email)
    st.sidebar.write(st.session_state.role)

    menu = ["Dashboard", "Patients", "Discharge", "Chat"]
    if st.session_state.role in ["admin", "doctor"]:
        menu.insert(1, "Users")

    choice = st.sidebar.radio("Menu", menu)

    if st.sidebar.button("Logout"):
        st.session_state.access_token = None
        st.rerun()

    if choice == "Dashboard":
        dashboard_page()
    elif choice == "Users":
        user_management_page()
    elif choice == "Patients":
        patient_management_page()
    elif choice == "Discharge":
        discharge_page()
    elif choice == "Chat":
        chat_page()
