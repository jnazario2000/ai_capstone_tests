from __future__ import annotations

from datetime import datetime, timezone

from ._db import execute, fetchall, fetchone


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def create_post(course_id: int, author_id: int, title: str, body: str):
    post_id = execute(
        "INSERT INTO posts (course_id, author_id, title, body, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
        (course_id, author_id, title, body, now_iso(), now_iso()),
    )
    return get_post(post_id)


def get_post(post_id: int):
    return fetchone("SELECT * FROM posts WHERE post_id = ?", (post_id,))


def list_posts_for_course(course_id: int):
    return fetchall("SELECT * FROM posts WHERE course_id = ? ORDER BY post_id DESC", (course_id,))


def update_post(post_id: int, title: str, body: str):
    execute("UPDATE posts SET title = ?, body = ?, updated_at = ? WHERE post_id = ?", (title, body, now_iso(), post_id))


def delete_post(post_id: int):
    execute("DELETE FROM posts WHERE post_id = ?", (post_id,))


def search_posts(course_id: int, keyword: str):
    like = f"%{keyword}%"
    return fetchall(
        "SELECT * FROM posts WHERE course_id = ? AND (title LIKE ? OR body LIKE ?) ORDER BY post_id DESC",
        (course_id, like, like),
    )