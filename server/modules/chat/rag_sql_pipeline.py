import re
from groq import Groq
from sqlalchemy import text

from core.config import GROQ_API_KEY
from modules.chat.prompts import SQL_SYSTEM_PROMPT, EXPLAIN_SYSTEM_PROMPT

client = Groq(api_key=GROQ_API_KEY)


# -----------------------------
# Clean SQL Output
# -----------------------------
def clean_sql(sql: str):
    sql = re.sub(r"```sql", "", sql, flags=re.IGNORECASE)
    sql = re.sub(r"```", "", sql)
    return sql.strip()


# -----------------------------
# Question → SQL
# -----------------------------
def question_to_sql(question: str):

    prompt = f"""
Convert user question into SQL query.

Question:
{question}
"""

    res = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": SQL_SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
    )

    sql = res.choices[0].message.content
    return clean_sql(sql)


# -----------------------------
# Execute SQL
# -----------------------------
def run_sql(db, sql: str):
    return db.execute(text(sql)).fetchall()


# -----------------------------
# Explain Result using LLM
# -----------------------------
def explain_result(question: str, result):

    prompt = f"""
User Question:
{question}

Database Result:
{result}

Explain clearly.
"""

    res = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": EXPLAIN_SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
    )

    return res.choices[0].message.content.strip()


# -----------------------------
# MAIN RAG PIPELINE
# -----------------------------
def patient_chat_rag(db, question: str):

    try:
        sql_query = question_to_sql(question)
        db_result = run_sql(db, sql_query)

        if not db_result:
            return "Information not available"

        return explain_result(question, db_result)

    except Exception:
        return "Information not available"
