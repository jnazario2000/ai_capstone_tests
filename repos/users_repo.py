from __future__ import annotations

from datetime import datetime, timezone

from ._db import fetchall, fetchone, execute


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def create_user(username: str, password: str, display_name: str):
    user_id = execute(
        "INSERT INTO users (username, password_hash, display_name, created_at) VALUES (?, ?, ?, ?)",
        (username, password, display_name, now_iso()),
    )
    return get_user_by_id(user_id)


def get_user_by_id(user_id: int):
    return fetchone("SELECT * FROM users WHERE user_id = ?", (user_id,))


def get_user_by_username(username: str):
    return fetchone("SELECT * FROM users WHERE username = ?", (username,))


def list_users():
    return fetchall("SELECT * FROM users ORDER BY user_id ASC")