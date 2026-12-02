from __future__ import annotations

from typing import Any

from .schema import connect, now_iso


def create_comment(post_id: int, course_id: int, author_id: int, body: str) -> int:
    with connect() as conn:
        cur = conn.execute(
            """
            INSERT INTO comments(post_id, course_id, author_id, body, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (post_id, course_id, author_id, body, now_iso(), now_iso()),
        )
        conn.commit()
        lastrowid = cur.lastrowid
        if lastrowid is None:
            raise RuntimeError("failed to create comment")
        return int(lastrowid)


def get_comment(comment_id: int) -> dict[str, Any] | None:
    with connect() as conn:
        row = conn.execute("SELECT * FROM comments WHERE comment_id = ?", (comment_id,)).fetchone()
        return dict(row) if row else None


def list_comments_for_post(post_id: int) -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute("SELECT * FROM comments WHERE post_id = ? ORDER BY comment_id ASC", (post_id,)).fetchall()
        return [dict(r) for r in rows]


def list_comments_for_course(course_id: int) -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute("SELECT * FROM comments WHERE course_id = ? ORDER BY comment_id ASC", (course_id,)).fetchall()
        return [dict(r) for r in rows]


def update_comment(comment_id: int, body: str) -> None:
    with connect() as conn:
        conn.execute("UPDATE comments SET body = ?, updated_at = ? WHERE comment_id = ?", (body, now_iso(), comment_id))
        conn.commit()


def delete_comment(comment_id: int) -> None:
    with connect() as conn:
        conn.execute("DELETE FROM comments WHERE comment_id = ?", (comment_id,))
        conn.commit()