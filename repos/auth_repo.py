from __future__ import annotations

import hashlib
import hmac
import sqlite3
from typing import Any

from .schema import connect, now_iso


def _row_to_dict(row: sqlite3.Row | None) -> dict[str, Any] | None:
    return dict(row) if row is not None else None


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def verify_password(password: str, password_hash: str) -> bool:
    return hmac.compare_digest(hash_password(password), password_hash)


def create_user(username: str, password: str, display_name: str) -> int:
    with connect() as conn:
        cur = conn.execute(
            """
            INSERT INTO users(username, password_hash, display_name, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (username, hash_password(password), display_name, now_iso()),
        )
        conn.commit()
        lastrowid = cur.lastrowid
        if lastrowid is None:
            raise RuntimeError("failed to create user")
        return int(lastrowid)


def get_user_by_id(user_id: int) -> dict[str, Any] | None:
    with connect() as conn:
        row = conn.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)).fetchone()
        return _row_to_dict(row)


def get_user_by_username(username: str) -> dict[str, Any] | None:
    with connect() as conn:
        row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        return _row_to_dict(row)


def list_users() -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute("SELECT * FROM users ORDER BY user_id ASC").fetchall()
        return [dict(r) for r in rows]