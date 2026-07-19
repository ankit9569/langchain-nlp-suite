import sqlite3
from pathlib import Path

from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field
from langchain_core.prompts import PromptTemplate

DB_PATH = Path(__file__).resolve().parent / "review.db"

llm = ChatOpenAI(model="gpt-4o-mini")


class Review(BaseModel):
    sentiment: str = Field(
        description="Provide sentiment of given review as Positive, Negative or Neutral"
    )


template = PromptTemplate(
    template="{prompt}",
    input_variables=["prompt"]
)

chain = template | llm.with_structured_output(Review)


def _connect():
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = _connect()
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS reviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                review TEXT NOT NULL,
                sentiment TEXT NOT NULL
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


init_db()


def insert_to_db(review, sentiment):
    conn = _connect()
    try:
        cursor = conn.execute(
            "INSERT INTO reviews (review, sentiment) VALUES (?, ?)",
            (review, sentiment),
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
            SELECT id, review, sentiment
            FROM reviews
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def analyze_review(review):
    response = chain.invoke({"prompt": review})
    row_id = insert_to_db(review, response.sentiment)
    print(f"[review] saved id={row_id} -> {DB_PATH}")
    return response.sentiment
