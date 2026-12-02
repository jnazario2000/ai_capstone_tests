from __future__ import annotations

from typing import Any

from .schema import connect, now_iso


def create_post(course_id: int, author_id: int, title: str, body: str) -> int:
    with connect() as conn:
        cur = conn.execute(
            """
            INSERT INTO posts(course_id, author_id, title, body, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (course_id, author_id, title, body, now_iso(), now_iso()),
        )
        conn.commit()
        lastrowid = cur.lastrowid
        if lastrowid is None:
            raise RuntimeError("failed to create post")
        return int(lastrowid)


def get_post(post_id: int) -> dict[str, Any] | None:
    with connect() as conn:
        row = conn.execute("SELECT * FROM posts WHERE post_id = ?", (post_id,)).fetchone()
        return dict(row) if row else None


def list_posts_for_course(course_id: int) -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute("SELECT * FROM posts WHERE course_id = ? ORDER BY post_id ASC", (course_id,)).fetchall()
        return [dict(r) for r in rows]


def update_post(post_id: int, title: str, body: str) -> None:
    with connect() as conn:
        conn.execute(
            "UPDATE posts SET title = ?, body = ?, updated_at = ? WHERE post_id = ?",
            (title, body, now_iso(), post_id),
        )
        conn.commit()


def delete_post(post_id: int) -> None:
    with connect() as conn:
        conn.execute("DELETE FROM posts WHERE post_id = ?", (post_id,))
        conn.commit()