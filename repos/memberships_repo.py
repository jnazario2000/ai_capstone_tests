from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from .schema import get_conn


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def upsert_membership(course_id: int, user_id: int, role_in_course: str) -> int:
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO memberships (course_id, user_id, role_in_course, created_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(course_id, user_id) DO UPDATE SET
                role_in_course = excluded.role_in_course
            """,
            (course_id, user_id, role_in_course, now_iso()),
        )
        row = conn.execute(
            "SELECT membership_id FROM memberships WHERE course_id = ? AND user_id = ?",
            (course_id, user_id),
        ).fetchone()
    return int(row["membership_id"]) if row else 0


def get_membership(course_id: int, user_id: int):
    with get_conn() as conn:
        return conn.execute(
            "SELECT * FROM memberships WHERE course_id = ? AND user_id = ?",
            (course_id, user_id),
        ).fetchone()


def list_members(course_id: int) -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT membership_id, user_id, role_in_course
            FROM memberships
            WHERE course_id = ?
            ORDER BY membership_id
            """,
            (course_id,),
        ).fetchall()
    return [dict(r) for r in rows]


def list_memberships_for_user(user_id: int) -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT membership_id, course_id, user_id, role_in_course, created_at
            FROM memberships
            WHERE user_id = ?
            ORDER BY membership_id
            """,
            (user_id,),
        ).fetchall()
    return [dict(r) for r in rows]


def update_membership_role(membership_id: int, role_in_course: str) -> None:
    with get_conn() as conn:
        conn.execute(
            "UPDATE memberships SET role_in_course = ? WHERE membership_id = ?",
            (role_in_course, membership_id),
        )


def delete_membership(membership_id: int) -> None:
    with get_conn() as conn:
        conn.execute("DELETE FROM memberships WHERE membership_id = ?", (membership_id,))