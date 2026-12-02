from __future__ import annotations

from datetime import datetime, timezone

from ._db import execute, fetchall, fetchone


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def add_or_replace_membership(course_id: int, user_id: int, role_in_course: str):
    with __import__("sqlite3").connect(__import__("db").DB_PATH) as conn:
        conn.row_factory = __import__("sqlite3").Row
        conn.execute(
            "INSERT OR REPLACE INTO memberships (membership_id, course_id, user_id, role_in_course, created_at) "
            "VALUES ((SELECT membership_id FROM memberships WHERE course_id = ? AND user_id = ?), ?, ?, ?, ?)",
            (course_id, user_id, course_id, user_id, role_in_course, now_iso()),
        )
        conn.commit()
        cur = conn.execute("SELECT membership_id FROM memberships WHERE course_id = ? AND user_id = ?", (course_id, user_id))
        row = cur.fetchone()
        return row["membership_id"]


def get_membership(membership_id: int):
    return fetchone("SELECT * FROM memberships WHERE membership_id = ?", (membership_id,))


def get_membership_by_course_and_user(course_id: int, user_id: int):
    return fetchone("SELECT * FROM memberships WHERE course_id = ? AND user_id = ?", (course_id, user_id))


def list_memberships_for_course(course_id: int):
    return fetchall("SELECT * FROM memberships WHERE course_id = ? ORDER BY membership_id ASC", (course_id,))


def list_memberships_for_user(user_id: int):
    return fetchall("SELECT * FROM memberships WHERE user_id = ? ORDER BY membership_id ASC", (user_id,))


def delete_membership(membership_id: int):
    execute("DELETE FROM memberships WHERE membership_id = ?", (membership_id,))