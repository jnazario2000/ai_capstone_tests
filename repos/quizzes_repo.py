from __future__ import annotations

from typing import Any

from .schema import connect, now_iso


def create_quiz(course_id: int, created_by: int, title: str, description: str, open_at: str | None, due_at: str | None) -> int:
    with connect() as conn:
        cur = conn.execute(
            """
            INSERT INTO quizzes(course_id, created_by, title, description, open_at, due_at, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (course_id, created_by, title, description, open_at, due_at, now_iso(), now_iso()),
        )
        conn.commit()
        lastrowid = cur.lastrowid
        if lastrowid is None:
            raise RuntimeError("failed to create quiz")
        return int(lastrowid)


def get_quiz(quiz_id: int) -> dict[str, Any] | None:
    with connect() as conn:
        row = conn.execute("SELECT * FROM quizzes WHERE quiz_id = ?", (quiz_id,)).fetchone()
        return dict(row) if row else None


def list_quizzes_for_course(course_id: int) -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute("SELECT * FROM quizzes WHERE course_id = ? ORDER BY quiz_id ASC", (course_id,)).fetchall()
        return [dict(r) for r in rows]


def update_quiz(quiz_id: int, title: str, description: str, open_at: str | None, due_at: str | None) -> None:
    with connect() as conn:
        conn.execute(
            "UPDATE quizzes SET title = ?, description = ?, open_at = ?, due_at = ?, updated_at = ? WHERE quiz_id = ?",
            (title, description, open_at, due_at, now_iso(), quiz_id),
        )
        conn.commit()


def delete_quiz(quiz_id: int) -> None:
    with connect() as conn:
        conn.execute("DELETE FROM quizzes WHERE quiz_id = ?", (quiz_id,))
        conn.commit()


def add_quiz_question(quiz_id: int, question_id: int, points: int, position: int) -> None:
    with connect() as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO quiz_questions(quiz_id, question_id, points, position)
            VALUES (?, ?, ?, ?)
            """,
            (quiz_id, question_id, points, position),
        )
        conn.commit()


def remove_quiz_question(quiz_id: int, question_id: int) -> None:
    with connect() as conn:
        conn.execute("DELETE FROM quiz_questions WHERE quiz_id = ? AND question_id = ?", (quiz_id, question_id))
        conn.commit()


def get_quiz_question_rows(quiz_id: int) -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute("SELECT * FROM quiz_questions WHERE quiz_id = ? ORDER BY position ASC", (quiz_id,)).fetchall()
        return [dict(r) for r in rows]