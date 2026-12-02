from __future__ import annotations

from typing import Any

from db import get_connection
from repos.schema import now_iso


def create_user(username: str, password_hash: str, display_name: str) -> int:
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO users (username, password_hash, display_name, created_at) VALUES (?, ?, ?, ?)",
            (username, password_hash, display_name, now_iso()),
        )
        conn.commit()
        return int(cur.lastrowid or 0)


def get_user_by_id(user_id: int) -> dict[str, Any] | None:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)).fetchone()
        return dict(row) if row else None


def get_user_by_username(username: str) -> dict[str, Any] | None:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        return dict(row) if row else None


def list_users() -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute("SELECT user_id, username, display_name, created_at FROM users ORDER BY user_id").fetchall()
        return [dict(r) for r in rows]