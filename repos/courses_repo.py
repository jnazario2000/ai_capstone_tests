from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from db import get_connection


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def create_course(title: str, description: str, created_by: int) -> int:
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO courses (title, description, created_by, created_at) VALUES (?, ?, ?, ?)",
            (title, description, created_by, now_iso()),
        )
        conn.commit()
        return int(cur.lastrowid)


def list_courses_visible_to_user(user_id: int) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT c.course_id, c.title, c.description, c.created_by, c.created_at FROM courses c JOIN memberships m ON m.course_id = c.course_id WHERE m.user_id = ? ORDER BY c.course_id",
            (user_id,),
        ).fetchall()
        return [dict(r) for r in rows]


def list_courses() -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute("SELECT course_id, title, description, created_by, created_at FROM courses ORDER BY course_id").fetchall()
        return [dict(r) for r in rows]


def get_course(course_id: int) -> dict[str, Any]:
    with get_connection() as conn:
        row = conn.execute("SELECT course_id, title, description, created_by, created_at FROM courses WHERE course_id = ?", (course_id,)).fetchone()
        return dict(row) if row else {}


def update_course(course_id: int, title: str, description: str) -> None:
    with get_connection() as conn:
        conn.execute("UPDATE courses SET title = ?, description = ? WHERE course_id = ?", (title, description, course_id))
        conn.commit()


def delete_course(course_id: int) -> None:
    with get_connection() as conn:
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
        conn.commit()