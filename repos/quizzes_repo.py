from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any

from db import get_connection


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _json_or_none(value: Any) -> str | None:
    if value is None or value == "":
        return None
    if isinstance(value, str):
        return value
    return json.dumps(value)


def create_quiz(course_id: int, created_by: int, title: str, description: str, open_at: Any = None, due_at: Any = None) -> int:
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO quizzes (course_id, created_by, title, description, open_at, due_at, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (course_id, created_by, title, description, open_at, due_at, now_iso(), now_iso()),
        )
        conn.commit()
        return int(cur.lastrowid)


def list_quizzes(course_id: int) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM quizzes WHERE course_id = ? ORDER BY quiz_id DESC", (course_id,)).fetchall()
        return [dict(r) for r in rows]


def get_quiz(quiz_id: int) -> dict[str, Any]:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM quizzes WHERE quiz_id = ?", (quiz_id,)).fetchone()
        return dict(row) if row else {}


def update_quiz(quiz_id: int, title: str, description: str, open_at: Any = None, due_at: Any = None) -> None:
    with get_connection() as conn:
        conn.execute(
            "UPDATE quizzes SET title = ?, description = ?, open_at = ?, due_at = ?, updated_at = ? WHERE quiz_id = ?",
            (title, description, open_at, due_at, now_iso(), quiz_id),
        )
        conn.commit()


def delete_quiz(quiz_id: int) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM quiz_questions WHERE quiz_id = ?", (quiz_id,))
        conn.execute("DELETE FROM quiz_answers WHERE attempt_id IN (SELECT attempt_id FROM quiz_attempts WHERE quiz_id = ?)", (quiz_id,))
        conn.execute("DELETE FROM quiz_attempts WHERE quiz_id = ?", (quiz_id,))
        conn.execute("DELETE FROM quizzes WHERE quiz_id = ?", (quiz_id,))
        conn.commit()


def upsert_quiz_question(quiz_id: int, question_id: int, points: int, position: int) -> None:
    with get_connection() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO quiz_questions (quiz_id, question_id, points, position) VALUES (?, ?, ?, ?)",
            (quiz_id, question_id, points, position),
        )
        conn.commit()


def delete_quiz_question(quiz_id: int, question_id: int) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM quiz_questions WHERE quiz_id = ? AND question_id = ?", (quiz_id, question_id))
        conn.commit()


def list_quiz_questions(quiz_id: int) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM quiz_questions WHERE quiz_id = ? ORDER BY position, question_id", (quiz_id,)).fetchall()
        return [dict(r) for r in rows]


def start_attempt(quiz_id: int, course_id: int, student_id: int) -> int:
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO quiz_attempts (quiz_id, course_id, student_id, started_at, submitted_at) VALUES (?, ?, ?, ?, NULL)",
            (quiz_id, course_id, student_id, now_iso()),
        )
        conn.commit()
        return int(cur.lastrowid)


def save_answer(attempt_id: int, question_id: int, answer_json: Any) -> int:
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT OR REPLACE INTO quiz_answers (answer_id, attempt_id, question_id, answer_json, created_at) VALUES ((SELECT answer_id FROM quiz_answers WHERE attempt_id = ? AND question_id = ?), ?, ?, ?, ?)",
            (attempt_id, question_id, attempt_id, question_id, _json_or_none(answer_json) or "null", now_iso()),
        )
        conn.commit()
        return int(cur.lastrowid)


def submit_attempt(attempt_id: int) -> None:
    with get_connection() as conn:
        conn.execute("UPDATE quiz_attempts SET submitted_at = ? WHERE attempt_id = ?", (now_iso(), attempt_id))
        conn.commit()


def list_my_attempts(user_id: int) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM quiz_attempts WHERE student_id = ? ORDER BY attempt_id DESC", (user_id,)).fetchall()
        return [dict(r) for r in rows]