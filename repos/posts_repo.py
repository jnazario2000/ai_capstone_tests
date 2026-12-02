from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from db import get_connection


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def create_post(course_id: int, author_id: int, title: str, body: str) -> int:
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO posts (course_id, author_id, title, body, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
            (course_id, author_id, title, body, now_iso(), now_iso()),
        )
        conn.commit()
        return int(cur.lastrowid)


def list_posts(course_id: int) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM posts WHERE course_id = ? ORDER BY post_id DESC", (course_id,)).fetchall()
        return [dict(r) for r in rows]


def get_post(post_id: int) -> dict[str, Any]:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM posts WHERE post_id = ?", (post_id,)).fetchone()
        return dict(row) if row else {}


def update_post(post_id: int, title: str, body: str) -> None:
    with get_connection() as conn:
        conn.execute("UPDATE posts SET title = ?, body = ?, updated_at = ? WHERE post_id = ?", (title, body, now_iso(), post_id))
        conn.commit()


def delete_post(post_id: int) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM comments WHERE post_id = ?", (post_id,))
        conn.execute("DELETE FROM posts WHERE post_id = ?", (post_id,))
        conn.commit()


def create_comment(post_id: int, course_id: int, author_id: int, body: str) -> int:
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO comments (post_id, course_id, author_id, body, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
            (post_id, course_id, author_id, body, now_iso(), now_iso()),
        )
        conn.commit()
        return int(cur.lastrowid)


def list_comments(post_id: int) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM comments WHERE post_id = ? ORDER BY comment_id", (post_id,)).fetchall()
        return [dict(r) for r in rows]


def get_comment(comment_id: int) -> dict[str, Any]:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM comments WHERE comment_id = ?", (comment_id,)).fetchone()
        return dict(row) if row else {}


def update_comment(comment_id: int, body: str) -> None:
    with get_connection() as conn:
        conn.execute("UPDATE comments SET body = ?, updated_at = ? WHERE comment_id = ?", (body, now_iso(), comment_id))
        conn.commit()


def delete_comment(comment_id: int) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM comments WHERE comment_id = ?", (comment_id,))
        conn.commit()


def search_posts(course_id: int, keyword: str) -> list[dict[str, Any]]:
    term = f"%{keyword}%"
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM posts WHERE course_id = ? AND (title LIKE ? OR body LIKE ?) ORDER BY post_id DESC", (course_id, term, term)).fetchall()
        return [dict(r) for r in rows]


def search_comments(course_id: int, keyword: str) -> list[dict[str, Any]]:
    term = f"%{keyword}%"
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM comments WHERE course_id = ? AND body LIKE ? ORDER BY comment_id DESC", (course_id, term)).fetchall()
        return [dict(r) for r in rows]