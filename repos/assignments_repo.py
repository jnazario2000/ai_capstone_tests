from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from db import get_connection


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def create_assignment(course_id: int, created_by: int, title: str, description: str, due_at) -> int:
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO assignments (course_id, created_by, title, description, due_at, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (course_id, created_by, title, description, due_at, now_iso(), now_iso()),
        )
        conn.commit()
        return int(cur.lastrowid)


def list_assignments(course_id: int) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM assignments WHERE course_id = ? ORDER BY assignment_id DESC", (course_id,)).fetchall()
        return [dict(r) for r in rows]


def get_assignment(assignment_id: int) -> dict[str, Any]:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM assignments WHERE assignment_id = ?", (assignment_id,)).fetchone()
        return dict(row) if row else {}


def update_assignment(assignment_id: int, title: str, description: str, due_at) -> None:
    with get_connection() as conn:
        conn.execute("UPDATE assignments SET title = ?, description = ?, due_at = ?, updated_at = ? WHERE assignment_id = ?", (title, description, due_at, now_iso(), assignment_id))
        conn.commit()


def delete_assignment(assignment_id: int) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM submissions WHERE assignment_id = ?", (assignment_id,))
        conn.execute("DELETE FROM assignments WHERE assignment_id = ?", (assignment_id,))
        conn.commit()