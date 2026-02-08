from modules.chat.rag_sql_pipeline import patient_chat_rag


def ask_patient_question(db, question: str):
    return patient_chat_rag(db, question)
