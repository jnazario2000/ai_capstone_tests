from __future__ import annotations

from typing import Any

from .schema import get_conn


def now_iso() -> str:
    from datetime import datetime, timezone

    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def create_post(course_id: int, author_id: int, title: str, body: str) -> int:
    with get_conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO posts (course_id, author_id, title, body, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (course_id, author_id, title, body, now_iso(), now_iso()),
        )
        return int(cur.lastrowid)


def list_posts(course_id: int) -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM posts WHERE course_id = ? ORDER BY post_id DESC",
            (course_id,),
        ).fetchall()
    return [dict(r) for r in rows]


def get_post(post_id: int):
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM posts WHERE post_id = ?", (post_id,)).fetchone()
    return dict(row) if row else None


def update_post(post_id: int, title: str, body: str) -> None:
    with get_conn() as conn:
        conn.execute(
            "UPDATE posts SET title = ?, body = ?, updated_at = ? WHERE post_id = ?",
            (title, body, now_iso(), post_id),
        )


def delete_post(post_id: int) -> None:
    with get_conn() as conn:
        conn.execute("DELETE FROM comments WHERE post_id = ?", (post_id,))
        conn.execute("DELETE FROM posts WHERE post_id = ?", (post_id,))


def create_comment(course_id: int, post_id: int, author_id: int, body: str) -> int:
    with get_conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO comments (post_id, course_id, author_id, body, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (post_id, course_id, author_id, body, now_iso(), now_iso()),
        )
        return int(cur.lastrowid)


def list_comments(course_id: int, post_id: int) -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT * FROM comments
            WHERE course_id = ? AND post_id = ?
            ORDER BY comment_id ASC
            """,
            (course_id, post_id),
        ).fetchall()
    return [dict(r) for r in rows]


def search_posts(course_id: int, keyword: str) -> list[dict[str, Any]]:
    pattern = f"%{keyword}%"
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT * FROM posts
            WHERE course_id = ? AND (title LIKE ? OR body LIKE ?)
            ORDER BY post_id DESC
            """,
            (course_id, pattern, pattern),
        ).fetchall()
    return [dict(r) for r in rows]


def search_comments(course_id: int, keyword: str) -> list[dict[str, Any]]:
    pattern = f"%{keyword}%"
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT * FROM comments
            WHERE course_id = ? AND body LIKE ?
            ORDER BY comment_id DESC
            """,
            (course_id, pattern),
        ).fetchall()
    return [dict(r) for r in rows]