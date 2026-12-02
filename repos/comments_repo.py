from __future__ import annotations

from typing import Any

from db import get_connection
from repos.schema import now_iso


def create_comment(post_id: int, course_id: int, author_id: int, body: str) -> int:
    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO comments (post_id, course_id, author_id, body, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (post_id, course_id, author_id, body, now_iso(), now_iso()),
        )
        conn.commit()
        return int(cur.lastrowid or 0)


def get_comment(comment_id: int) -> dict[str, Any] | None:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM comments WHERE comment_id = ?", (comment_id,)).fetchone()
        return dict(row) if row else None


def list_comments(post_id: int | None = None, *, course_id: int | None = None) -> list[dict[str, Any]]:
    with get_connection() as conn:
        if post_id is not None:
            rows = conn.execute("SELECT * FROM comments WHERE post_id = ? ORDER BY comment_id", (post_id,)).fetchall()
        elif course_id is not None:
            rows = conn.execute("SELECT * FROM comments WHERE course_id = ? ORDER BY comment_id", (course_id,)).fetchall()
        else:
            rows = conn.execute("SELECT * FROM comments ORDER BY comment_id").fetchall()
        return [dict(r) for r in rows]


def update_comment(comment_id: int, body: str) -> None:
    with get_connection() as conn:
        conn.execute(
            "UPDATE comments SET body = ?, updated_at = ? WHERE comment_id = ?",
            (body, now_iso(), comment_id),
        )
        conn.commit()


def delete_comment(comment_id: int) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM comments WHERE comment_id = ?", (comment_id,))
        conn.commit()