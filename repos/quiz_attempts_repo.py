from __future__ import annotations

from typing import Any

from .schema import connect, now_iso


def create_attempt(quiz_id: int, course_id: int, student_id: int) -> int:
    with connect() as conn:
        cur = conn.execute(
            """
            INSERT INTO quiz_attempts(quiz_id, course_id, student_id, started_at, submitted_at)
            VALUES (?, ?, ?, ?, NULL)
            """,
            (quiz_id, course_id, student_id, now_iso()),
        )
        conn.commit()
        lastrowid = cur.lastrowid
        if lastrowid is None:
            raise RuntimeError("failed to create quiz attempt")
        return int(lastrowid)


def get_attempt(attempt_id: int) -> dict[str, Any] | None:
    with connect() as conn:
        row = conn.execute("SELECT * FROM quiz_attempts WHERE attempt_id = ?", (attempt_id,)).fetchone()
        return dict(row) if row else None


def create_or_replace_answer(attempt_id: int, question_id: int, answer_json: str) -> int:
    with connect() as conn:
        existing = conn.execute(
            "SELECT answer_id FROM quiz_answers WHERE attempt_id = ? AND question_id = ?",
            (attempt_id, question_id),
        ).fetchone()
        if existing:
            conn.execute(
                "UPDATE quiz_answers SET answer_json = ?, created_at = ? WHERE answer_id = ?",
                (answer_json, now_iso(), int(existing["answer_id"])),
            )
            conn.commit()
            return int(existing["answer_id"])
        cur = conn.execute(
            """
            INSERT INTO quiz_answers(attempt_id, question_id, answer_json, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (attempt_id, question_id, answer_json, now_iso()),
        )
        conn.commit()
        lastrowid = cur.lastrowid
        if lastrowid is None:
            raise RuntimeError("failed to create quiz answer")
        return int(lastrowid)


def submit_attempt(attempt_id: int) -> None:
    with connect() as conn:
        conn.execute("UPDATE quiz_attempts SET submitted_at = ? WHERE attempt_id = ?", (now_iso(), attempt_id))
        conn.commit()


def list_attempts_for_student(student_id: int) -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute("SELECT * FROM quiz_attempts WHERE student_id = ? ORDER BY attempt_id ASC", (student_id,)).fetchall()
        return [dict(r) for r in rows]