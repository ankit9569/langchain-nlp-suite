import sqlite3
from pathlib import Path
from datetime import datetime

from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field
from langchain_core.prompts import PromptTemplate

DB_PATH = Path(__file__).resolve().parent / "spam.db"

llm = ChatOpenAI(model="gpt-4o-mini")


class SpamClassifier(BaseModel):
    classification: str = Field(
        description="Classify the message as either Spam or Ham."
    )


template = PromptTemplate(
    template="""
    Classify the following message.

    Message:
    {prompt}

    Return only:
    - Spam
    - Ham
    """,
    input_variables=["prompt"]
)

chain = template | llm.with_structured_output(SpamClassifier)


def _connect():
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = _connect()
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS spam_classifier (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message TEXT NOT NULL,
                classification TEXT NOT NULL,
                created_date TEXT NOT NULL,
                created_time TEXT NOT NULL
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


init_db()


def insert_to_db(message, classification):
    now = datetime.now()
    conn = _connect()
    try:
        cursor = conn.execute(
            """
            INSERT INTO spam_classifier
            (message, classification, created_date, created_time)
            VALUES (?, ?, ?, ?)
            """,
            (
                message,
                classification,
                now.date().isoformat(),
                now.time().strftime("%H:%M:%S"),
            ),
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def get_recent_records(limit=10):
    conn = _connect()
    try:
        rows = conn.execute(
            """
            SELECT id, message, classification, created_date, created_time
            FROM spam_classifier
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def classify_message(message):
    response = chain.invoke({"prompt": message})
    row_id = insert_to_db(message, response.classification)
    print(f"[spam] saved id={row_id} -> {DB_PATH}")
    return response.classification
