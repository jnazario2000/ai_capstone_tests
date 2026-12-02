from __future__ import annotations

from typing import Any

from .schema import get_conn
from .users_repo import get_user_by_id


def _row_to_dict(row) -> dict[str, Any]:
    return dict(row) if row else {}


def create_course(title: str, description: str, created_by: int) -> int:
    with get_conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO courses (title, description, created_by, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (title, description, created_by, _now_iso()),
        )
        return int(cur.lastrowid)


def list_courses() -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM courses ORDER BY course_id DESC").fetchall()
    return [dict(r) for r in rows]


def get_course(course_id: int) -> dict[str, Any] | None:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM courses WHERE course_id = ?", (course_id,)).fetchone()
    return dict(row) if row else None


def update_course(course_id: int, title: str, description: str) -> None:
    with get_conn() as conn:
        conn.execute(
            "UPDATE courses SET title = ?, description = ? WHERE course_id = ?",
            (title, description, course_id),
        )


def delete_course(course_id: int) -> None:
    with get_conn() as conn:
        conn.execute("DELETE FROM courses WHERE course_id = ?", (course_id,))
        conn.execute("DELETE FROM memberships WHERE course_id = ?", (course_id,))
        conn.execute("DELETE FROM posts WHERE course_id = ?", (course_id,))
        conn.execute("DELETE FROM comments WHERE course_id = ?", (course_id,))
        conn.execute("DELETE FROM assignments WHERE course_id = ?", (course_id,))
        conn.execute("DELETE FROM uploads WHERE course_id = ?", (course_id,))
        conn.execute("DELETE FROM submissions WHERE course_id = ?", (course_id,))
        conn.execute("DELETE FROM questions WHERE course_id = ?", (course_id,))
        conn.execute("DELETE FROM quizzes WHERE course_id = ?", (course_id,))
        conn.execute("DELETE FROM quiz_attempts WHERE course_id = ?", (course_id,))


def _now_iso() -> str:
    from datetime import datetime, timezone

    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()