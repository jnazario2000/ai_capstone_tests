from __future__ import annotations

from typing import Any

from .schema import get_conn


def now_iso() -> str:
    from datetime import datetime, timezone

    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def create_assignment(course_id: int, created_by: int, title: str, description: str, due_at) -> int:
    with get_conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO assignments (course_id, created_by, title, description, due_at, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (course_id, created_by, title, description, due_at, now_iso(), now_iso()),
        )
        return int(cur.lastrowid)


def list_assignments(course_id: int) -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM assignments WHERE course_id = ? ORDER BY assignment_id DESC",
            (course_id,),
        ).fetchall()
    return [dict(r) for r in rows]


def get_assignment(assignment_id: int):
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM assignments WHERE assignment_id = ?", (assignment_id,)).fetchone()
    return dict(row) if row else None