from __future__ import annotations

from typing import Any

from db import get_connection
from repos.schema import now_iso


def create_question(course_id: int, created_by: int, qtype: str, prompt: str, options_json: str | None, answer_json: str | None) -> int:
    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO questions (course_id, created_by, qtype, prompt, options_json, answer_json, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (course_id, created_by, qtype, prompt, options_json, answer_json, now_iso(), now_iso()),
        )
        conn.commit()
        return int(cur.lastrowid or 0)


def get_question(question_id: int) -> dict[str, Any] | None:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM questions WHERE question_id = ?", (question_id,)).fetchone()
        return dict(row) if row else None


def list_questions(course_id: int) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM questions WHERE course_id = ? ORDER BY question_id", (course_id,)).fetchall()
        return [dict(r) for r in rows]


def update_question(question_id: int, qtype: str, prompt: str, options_json: str | None, answer_json: str | None) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE questions
            SET qtype = ?, prompt = ?, options_json = ?, answer_json = ?, updated_at = ?
            WHERE question_id = ?
            """,
            (qtype, prompt, options_json, answer_json, now_iso(), question_id),
        )
        conn.commit()


def delete_question(question_id: int) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM questions WHERE question_id = ?", (question_id,))
        conn.commit()