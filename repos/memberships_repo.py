from __future__ import annotations

import sqlite3
from typing import Any

from .schema import connect, now_iso


def _rows(rows: list[sqlite3.Row]) -> list[dict[str, Any]]:
    return [dict(r) for r in rows]


def get_membership(membership_id: int) -> dict[str, Any] | None:
    with connect() as conn:
        row = conn.execute("SELECT * FROM memberships WHERE membership_id = ?", (membership_id,)).fetchone()
        return dict(row) if row else None


def get_membership_for_course_user(course_id: int, user_id: int) -> dict[str, Any] | None:
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM memberships WHERE course_id = ? AND user_id = ?",
            (course_id, user_id),
        ).fetchone()
        return dict(row) if row else None


def add_or_replace_membership(course_id: int, user_id: int, role_in_course: str) -> int:
    existing = get_membership_for_course_user(course_id, user_id)
    with connect() as conn:
        if existing is None:
            cur = conn.execute(
                """
                INSERT INTO memberships(course_id, user_id, role_in_course, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (course_id, user_id, role_in_course, now_iso()),
            )
            conn.commit()
            lastrowid = cur.lastrowid
            if lastrowid is None:
                raise RuntimeError("failed to create membership")
            return int(lastrowid)
        conn.execute(
            """
            UPDATE memberships
            SET role_in_course = ?
            WHERE course_id = ? AND user_id = ?
            """,
            (role_in_course, course_id, user_id),
        )
        conn.commit()
        return int(existing["membership_id"])


def delete_membership(membership_id: int) -> None:
    with connect() as conn:
        conn.execute("DELETE FROM memberships WHERE membership_id = ?", (membership_id,))
        conn.commit()


def list_memberships() -> list[dict[str, Any]]:
    with connect() as conn:
        return _rows(conn.execute("SELECT * FROM memberships ORDER BY membership_id ASC").fetchall())


def list_memberships_for_course(course_id: int) -> list[dict[str, Any]]:
    with connect() as conn:
        return _rows(
            conn.execute(
                "SELECT * FROM memberships WHERE course_id = ? ORDER BY membership_id ASC",
                (course_id,),
            ).fetchall()
        )


def list_memberships_for_user(user_id: int) -> list[dict[str, Any]]:
    with connect() as conn:
        return _rows(
            conn.execute(
                "SELECT * FROM memberships WHERE user_id = ? ORDER BY membership_id ASC",
                (user_id,),
            ).fetchall()
        )