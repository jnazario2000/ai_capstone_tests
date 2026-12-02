from __future__ import annotations

from datetime import datetime, timezone

from ._db import execute, fetchall, fetchone


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def create_course(title: str, description: str, created_by: int):
    course_id = execute(
        "INSERT INTO courses (title, description, created_by, created_at) VALUES (?, ?, ?, ?)",
        (title, description, created_by, now_iso()),
    )
    return get_course(course_id)


def get_course(course_id: int):
    return fetchone("SELECT * FROM courses WHERE course_id = ?", (course_id,))


def list_courses():
    return fetchall("SELECT * FROM courses ORDER BY course_id ASC")


def update_course(course_id: int, title: str, description: str):
    execute("UPDATE courses SET title = ?, description = ? WHERE course_id = ?", (title, description, course_id))


def delete_course(course_id: int):
    execute("DELETE FROM courses WHERE course_id = ?", (course_id,))