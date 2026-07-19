import sqlite3
from pathlib import Path
from datetime import datetime

from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field
from langchain_core.prompts import PromptTemplate

DB_PATH = Path(__file__).resolve().parent / "translator.db"

llm = ChatOpenAI(model="gpt-4o-mini")


class Translator(BaseModel):
    translated_text: str = Field(
        description="The translated text."
    )


template = PromptTemplate(
    template="""
Translate the following text into {language}.

Text:
{text}
""",
    input_variables=["text", "language"]
)

chain = template | llm.with_structured_output(Translator)


def _connect():
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = _connect()
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS language_translator (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                original_text TEXT NOT NULL,
                translated_text TEXT NOT NULL,
                target_language TEXT NOT NULL,
                created_date TEXT NOT NULL,
                created_time TEXT NOT NULL
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


init_db()


def insert_to_db(original_text, translated_text, target_language):
    now = datetime.now()
    conn = _connect()
    try:
        cursor = conn.execute(
            """
            INSERT INTO language_translator
            (original_text, translated_text, target_language,
             created_date, created_time)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                original_text,
                translated_text,
                target_language,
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
            SELECT id, original_text, translated_text, target_language,
                   created_date, created_time
            FROM language_translator
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def translate_text(text, language):
    response = chain.invoke({
        "text": text,
        "language": language
    })
    row_id = insert_to_db(text, response.translated_text, language)
    print(f"[translator] saved id={row_id} -> {DB_PATH}")
    return response.translated_text
