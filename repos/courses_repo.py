from __future__ import annotations

from typing import Any

from db import get_connection
from repos.schema import now_iso


def create_course(title: str, description: str, created_by: int) -> int:
    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO courses (title, description, created_by, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (title, description, created_by, now_iso()),
        )
        course_id = int(cur.lastrowid or 0)
        conn.execute(
            """
            INSERT OR REPLACE INTO memberships (course_id, user_id, role_in_course, created_at)
            VALUES (?, ?, 'teacher', ?)
            """,
            (course_id, created_by, now_iso()),
        )
        conn.commit()
        return course_id


def get_course(course_id: int) -> dict[str, Any] | None:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM courses WHERE course_id = ?", (course_id,)).fetchone()
        return dict(row) if row else None


def list_courses() -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM courses ORDER BY course_id").fetchall()
        return [dict(r) for r in rows]


def update_course(course_id: int, title: str, description: str) -> None:
    with get_connection() as conn:
        conn.execute(
            "UPDATE courses SET title = ?, description = ? WHERE course_id = ?",
            (title, description, course_id),
        )
        conn.commit()


def delete_course(course_id: int) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM courses WHERE course_id = ?", (course_id,))
        conn.commit()