from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any

from .schema import get_conn


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def create_quiz(
    course_id: int,
    created_by: int,
    title: str,
    description: str,
    open_at: Any,
    due_at: Any,
) -> int:
    with get_conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO quizzes (
                course_id, created_by, title, description, open_at, due_at, created_at, updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (course_id, created_by, title, description, open_at, due_at, now_iso(), now_iso()),
        )
        return int(cur.lastrowid)


def list_quizzes(course_id: int) -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM quizzes WHERE course_id = ? ORDER BY quiz_id DESC",
            (course_id,),
        ).fetchall()
    return [dict(r) for r in rows]


def get_quiz(quiz_id: int) -> dict[str, Any] | None:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM quizzes WHERE quiz_id = ?", (quiz_id,)).fetchone()
    return dict(row) if row else None


def upsert_quiz_question(quiz_id: int, question_id: int, points: int, position: int) -> None:
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO quiz_questions (quiz_id, question_id, points, position)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(quiz_id, question_id) DO UPDATE SET
                points = excluded.points,
                position = excluded.position
            """,
            (quiz_id, question_id, points, position),
        )


def delete_quiz_question(quiz_id: int, question_id: int) -> None:
    with get_conn() as conn:
        conn.execute(
            "DELETE FROM quiz_questions WHERE quiz_id = ? AND question_id = ?",
            (quiz_id, question_id),
        )


def start_attempt(quiz_id: int, course_id: int, student_id: int) -> int:
    with get_conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO quiz_attempts (quiz_id, course_id, student_id, started_at, submitted_at)
            VALUES (?, ?, ?, ?, NULL)
            """,
            (quiz_id, course_id, student_id, now_iso()),
        )
        return int(cur.lastrowid)


def upsert_answer(attempt_id: int, question_id: int, answer_json: Any) -> int:
    answer_value = answer_json if isinstance(answer_json, str) else json.dumps(answer_json, ensure_ascii=False)
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO quiz_answers (attempt_id, question_id, answer_json, created_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(attempt_id, question_id) DO UPDATE SET
                answer_json = excluded.answer_json
            """,
            (attempt_id, question_id, answer_value, now_iso()),
        )
        row = conn.execute(
            "SELECT answer_id FROM quiz_answers WHERE attempt_id = ? AND question_id = ?",
            (attempt_id, question_id),
        ).fetchone()
    return int(row["answer_id"]) if row else 0


def submit_attempt(attempt_id: int) -> None:
    with get_conn() as conn:
        conn.execute(
            "UPDATE quiz_attempts SET submitted_at = ? WHERE attempt_id = ?",
            (now_iso(), attempt_id),
        )


def list_my_attempts(student_id: int) -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM quiz_attempts WHERE student_id = ? ORDER BY attempt_id DESC",
            (student_id,),
        ).fetchall()
    return [dict(r) for r in rows]