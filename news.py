import sqlite3
from pathlib import Path
from datetime import datetime

from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from pydantic import BaseModel, Field

DB_PATH = Path(__file__).resolve().parent / "news.db"

llm = ChatOpenAI(model="gpt-4o-mini")


class NewsHeadline(BaseModel):
    category: str = Field(
        description="The category of the news headline such as Politics, Sports, Business, Entertainment, Technology, Health, Education, Crime."
    )


template = PromptTemplate(
    template="{prompt}",
    input_variables=["prompt"]
)

chain = template | llm.with_structured_output(NewsHeadline)


def _connect():
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = _connect()
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS newsheadline (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                heading TEXT NOT NULL,
                category TEXT NOT NULL,
                created_date TEXT NOT NULL,
                created_time TEXT NOT NULL
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


init_db()


def insert_to_db(heading, category):
    now = datetime.now()
    conn = _connect()
    try:
        cursor = conn.execute(
            """
            INSERT INTO newsheadline
            (heading, category, created_date, created_time)
            VALUES (?, ?, ?, ?)
            """,
            (
                heading,
                category,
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
            SELECT id, heading, category, created_date, created_time
            FROM newsheadline
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def classify_news(headline):
    response = chain.invoke({"prompt": headline})
    row_id = insert_to_db(headline, response.category)
    print(f"[news] saved id={row_id} -> {DB_PATH}")
    return response.category
