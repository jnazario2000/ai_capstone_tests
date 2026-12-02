from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from db import get_connection


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def upsert_membership(course_id: int, user_id: int, role_in_course: str) -> int:
    with get_connection() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO memberships (membership_id, course_id, user_id, role_in_course, created_at) VALUES ((SELECT membership_id FROM memberships WHERE course_id = ? AND user_id = ?), ?, ?, ?, ?)",
            (course_id, user_id, course_id, user_id, role_in_course, now_iso()),
        )
        conn.commit()
        row = conn.execute("SELECT membership_id FROM memberships WHERE course_id = ? AND user_id = ?", (course_id, user_id)).fetchone()
        return int(row["membership_id"])


def list_members(course_id: int) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT membership_id, course_id, user_id, role_in_course, created_at FROM memberships WHERE course_id = ? ORDER BY membership_id",
            (course_id,),
        ).fetchall()
        return [dict(r) for r in rows]


def list_memberships_for_user(user_id: int) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute("SELECT membership_id, course_id, user_id, role_in_course, created_at FROM memberships WHERE user_id = ? ORDER BY membership_id", (user_id,)).fetchall()
        return [dict(r) for r in rows]


def is_member(course_id: int, user_id: int) -> bool:
    with get_connection() as conn:
        row = conn.execute("SELECT 1 FROM memberships WHERE course_id = ? AND user_id = ?", (course_id, user_id)).fetchone()
        return row is not None


def get_role(course_id: int, user_id: int) -> str | None:
    with get_connection() as conn:
        row = conn.execute("SELECT role_in_course FROM memberships WHERE course_id = ? AND user_id = ?", (course_id, user_id)).fetchone()
        return row["role_in_course"] if row else None


def update_role(course_id: int, membership_id: int, role_in_course: str) -> None:
    with get_connection() as conn:
        conn.execute("UPDATE memberships SET role_in_course = ? WHERE course_id = ? AND membership_id = ?", (role_in_course, course_id, membership_id))
        conn.commit()


def delete_membership(course_id: int, membership_id: int) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM memberships WHERE course_id = ? AND membership_id = ?", (course_id, membership_id))
        conn.commit()