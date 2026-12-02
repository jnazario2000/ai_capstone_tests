from __future__ import annotations

from datetime import datetime, timezone

from ._db import execute, fetchall, fetchone


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def create_comment(post_id: int, course_id: int, author_id: int, body: str):
    comment_id = execute(
        "INSERT INTO comments (post_id, course_id, author_id, body, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
        (post_id, course_id, author_id, body, now_iso(), now_iso()),
    )
    return get_comment(comment_id)


def get_comment(comment_id: int):
    return fetchone("SELECT * FROM comments WHERE comment_id = ?", (comment_id,))


def list_comments_for_post(post_id: int):
    return fetchall("SELECT * FROM comments WHERE post_id = ? ORDER BY comment_id ASC", (post_id,))


def update_comment(comment_id: int, body: str):
    execute("UPDATE comments SET body = ?, updated_at = ? WHERE comment_id = ?", (body, now_iso(), comment_id))


def delete_comment(comment_id: int):
    execute("DELETE FROM comments WHERE comment_id = ?", (comment_id,))


def search_comments(course_id: int, keyword: str):
    like = f"%{keyword}%"
    return fetchall(
        "SELECT * FROM comments WHERE course_id = ? AND body LIKE ? ORDER BY comment_id DESC",
        (course_id, like),
    )