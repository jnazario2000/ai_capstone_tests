from __future__ import annotations

from typing import Any

from .schema import connect, now_iso


def create_course(title: str, description: str, created_by: int) -> int:
    with connect() as conn:
        cur = conn.execute(
            """
            INSERT INTO courses(title, description, created_by, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (title, description, created_by, now_iso()),
        )
        conn.commit()
        lastrowid = cur.lastrowid
        if lastrowid is None:
            raise RuntimeError("failed to create course")
        return int(lastrowid)


def get_course(course_id: int) -> dict[str, Any] | None:
    with connect() as conn:
        row = conn.execute("SELECT * FROM courses WHERE course_id = ?", (course_id,)).fetchone()
        return dict(row) if row else None


def list_courses() -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute("SELECT * FROM courses ORDER BY course_id ASC").fetchall()
        return [dict(r) for r in rows]


def update_course(course_id: int, title: str, description: str) -> None:
    with connect() as conn:
        conn.execute(
            "UPDATE courses SET title = ?, description = ? WHERE course_id = ?",
            (title, description, course_id),
        )
        conn.commit()


def delete_course(course_id: int) -> None:
    with connect() as conn:
        conn.execute("DELETE FROM courses WHERE course_id = ?", (course_id,))
        conn.commit()