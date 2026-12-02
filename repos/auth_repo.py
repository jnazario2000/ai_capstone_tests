from __future__ import annotations

from datetime import datetime, timezone
import sqlite3

from werkzeug.security import check_password_hash, generate_password_hash

from db import get_db


def utcnow() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def row_to_dict(row: sqlite3.Row | None) -> dict | None:
    return dict(row) if row else None


def create_user(username: str, password: str, display_name: str) -> dict:
    if not username or not password:
        raise ValueError("username and password required")
    conn = get_db()
    with conn:
        conn.execute(
            "INSERT INTO users(username, password_hash, display_name, created_at) VALUES(?,?,?,?)",
            (username, generate_password_hash(password), display_name or username, utcnow()),
        )
        row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    conn.close()
    return dict(row)


def get_user_by_username(username: str) -> dict | None:
    conn = get_db()
    try:
        row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        return row_to_dict(row)
    finally:
        conn.close()


def get_user_by_id(user_id: int) -> dict | None:
    conn = get_db()
    try:
        row = conn.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)).fetchone()
        return row_to_dict(row)
    finally:
        conn.close()


def authenticate_user(username: str, password: str) -> dict | None:
    user = get_user_by_username(username)
    if not user:
        return None
    if check_password_hash(user["password_hash"], password):
        return user
    return None


def list_users() -> list[dict]:
    conn = get_db()
    try:
        rows = conn.execute("SELECT user_id, username, display_name FROM users ORDER BY user_id").fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()