from __future__ import annotations

from typing import Any

from db import get_connection
from repos.schema import now_iso


def add_or_replace_membership(course_id: int, user_id: int, role_in_course: str) -> int:
    with get_connection() as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO memberships (membership_id, course_id, user_id, role_in_course, created_at)
            VALUES (
                COALESCE((SELECT membership_id FROM memberships WHERE course_id = ? AND user_id = ?), NULL),
                ?, ?, ?, ?
            )
            """,
            (course_id, user_id, course_id, user_id, role_in_course, now_iso()),
        )
        conn.commit()
        row = conn.execute(
            "SELECT membership_id FROM memberships WHERE course_id = ? AND user_id = ?",
            (course_id, user_id),
        ).fetchone()
        if row is None:
            raise RuntimeError("membership upsert failed")
        return int(row["membership_id"])


def get_membership(membership_id: int) -> dict[str, Any] | None:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM memberships WHERE membership_id = ?", (membership_id,)).fetchone()
        return dict(row) if row else None


def get_membership_by_course_and_user(course_id: int, user_id: int) -> dict[str, Any] | None:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM memberships WHERE course_id = ? AND user_id = ?",
            (course_id, user_id),
        ).fetchone()
        return dict(row) if row else None


def list_memberships() -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM memberships ORDER BY membership_id").fetchall()
        return [dict(r) for r in rows]


def list_course_members(course_id: int) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM memberships WHERE course_id = ? ORDER BY membership_id",
            (course_id,),
        ).fetchall()
        return [dict(r) for r in rows]


def list_user_memberships(user_id: int) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM memberships WHERE user_id = ? ORDER BY membership_id",
            (user_id,),
        ).fetchall()
        return [dict(r) for r in rows]


def delete_membership(membership_id: int) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM memberships WHERE membership_id = ?", (membership_id,))
        conn.commit()