from __future__ import annotations

from typing import Any

from db import get_connection
from repos.schema import now_iso


def create_attempt(quiz_id: int, course_id: int, student_id: int) -> int:
    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO quiz_attempts (quiz_id, course_id, student_id, started_at, submitted_at)
            VALUES (?, ?, ?, ?, NULL)
            """,
            (quiz_id, course_id, student_id, now_iso()),
        )
        conn.commit()
        return int(cur.lastrowid)


def get_attempt(attempt_id: int) -> dict[str, Any] | None:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM quiz_attempts WHERE attempt_id = ?", (attempt_id,)).fetchone()
        return dict(row) if row else None


def create_or_replace_answer(attempt_id: int, question_id: int, answer_json: str) -> int:
    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT OR REPLACE INTO quiz_answers (answer_id, attempt_id, question_id, answer_json, created_at)
            VALUES (
                COALESCE((SELECT answer_id FROM quiz_answers WHERE attempt_id = ? AND question_id = ?), NULL),
                ?, ?, ?, ?
            )
            """,
            (attempt_id, question_id, attempt_id, question_id, answer_json, now_iso()),
        )
        conn.commit()
        return int(cur.lastrowid) if cur.lastrowid else 0


def submit_attempt(attempt_id: int) -> None:
    with get_connection() as conn:
        conn.execute(
            "UPDATE quiz_attempts SET submitted_at = ? WHERE attempt_id = ?",
            (now_iso(), attempt_id),
        )
        conn.commit()


def list_my_attempts(student_id: int) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM quiz_attempts WHERE student_id = ? ORDER BY attempt_id",
            (student_id,),
        ).fetchall()
        return [dict(r) for r in rows]