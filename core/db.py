from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import streamlit as st

from core.models import Generation

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "app_history.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS generations (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    feature       TEXT    NOT NULL,
    title         TEXT,
    input_summary TEXT    NOT NULL,
    output        TEXT    NOT NULL,
    model         TEXT    NOT NULL,
    is_favorite   INTEGER NOT NULL DEFAULT 0,
    created_at    TEXT    NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_generations_feature ON generations(feature);
CREATE INDEX IF NOT EXISTS idx_generations_created_at ON generations(created_at);
CREATE INDEX IF NOT EXISTS idx_generations_favorite ON generations(is_favorite);
"""


@st.cache_resource
def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_connection()
    conn.executescript(SCHEMA)
    conn.commit()


def save_generation(
    feature: str,
    title: str,
    input_summary: dict,
    output: str,
    model: str,
) -> int:
    conn = get_connection()
    created_at = datetime.now(timezone.utc).isoformat()
    cur = conn.execute(
        """
        INSERT INTO generations (feature, title, input_summary, output, model, is_favorite, created_at)
        VALUES (?, ?, ?, ?, ?, 0, ?)
        """,
        (feature, title, json.dumps(input_summary, ensure_ascii=False), output, model, created_at),
    )
    conn.commit()
    return cur.lastrowid


def list_generations(
    feature: str | None = None,
    favorites_only: bool = False,
    search: str | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
) -> list[Generation]:
    conn = get_connection()
    clauses = []
    params: list = []

    if feature:
        clauses.append("feature = ?")
        params.append(feature)
    if favorites_only:
        clauses.append("is_favorite = 1")
    if search:
        clauses.append("(title LIKE ? OR output LIKE ?)")
        like = f"%{search}%"
        params.extend([like, like])
    if date_from:
        clauses.append("created_at >= ?")
        params.append(date_from)
    if date_to:
        clauses.append("created_at <= ?")
        params.append(date_to)

    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    rows = conn.execute(
        f"SELECT * FROM generations {where} ORDER BY created_at DESC",
        params,
    ).fetchall()
    return [Generation.from_row(row) for row in rows]


def get_generation(gen_id: int) -> Generation | None:
    conn = get_connection()
    row = conn.execute("SELECT * FROM generations WHERE id = ?", (gen_id,)).fetchone()
    return Generation.from_row(row) if row else None


def toggle_favorite(gen_id: int) -> None:
    conn = get_connection()
    conn.execute(
        "UPDATE generations SET is_favorite = 1 - is_favorite WHERE id = ?",
        (gen_id,),
    )
    conn.commit()


def delete_generation(gen_id: int) -> None:
    conn = get_connection()
    conn.execute("DELETE FROM generations WHERE id = ?", (gen_id,))
    conn.commit()


def count_all() -> int:
    conn = get_connection()
    return conn.execute("SELECT COUNT(*) FROM generations").fetchone()[0]


def count_favorites() -> int:
    conn = get_connection()
    return conn.execute("SELECT COUNT(*) FROM generations WHERE is_favorite = 1").fetchone()[0]
