from __future__ import annotations

from datetime import datetime, timezone

from ._db import execute, fetchall, fetchone


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def create_assignment(course_id: int, created_by: int, title: str, description: str, due_at):
    assignment_id = execute(
        "INSERT INTO assignments (course_id, created_by, title, description, due_at, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (course_id, created_by, title, description, due_at, now_iso(), now_iso()),
    )
    return get_assignment(assignment_id)


def get_assignment(assignment_id: int):
    return fetchone("SELECT * FROM assignments WHERE assignment_id = ?", (assignment_id,))


def list_assignments(course_id: int):
    return fetchall("SELECT * FROM assignments WHERE course_id = ? ORDER BY assignment_id DESC", (course_id,))


def update_assignment(assignment_id: int, title: str, description: str, due_at):
    execute(
        "UPDATE assignments SET title = ?, description = ?, due_at = ?, updated_at = ? WHERE assignment_id = ?",
        (title, description, due_at, now_iso(), assignment_id),
    )


def delete_assignment(assignment_id: int):
    execute("DELETE FROM assignments WHERE assignment_id = ?", (assignment_id,))


def list_submissions_for_assignment(assignment_id: int):
    return fetchall("SELECT * FROM submissions WHERE assignment_id = ? ORDER BY submission_id ASC", (assignment_id,))