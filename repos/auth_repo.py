from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from werkzeug.security import check_password_hash, generate_password_hash

from .schema import get_conn


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def seed_admin() -> None:
    with get_conn() as conn:
        conn.execute(
            """
            INSERT OR IGNORE INTO users (username, password_hash, display_name, created_at)
            VALUES (?, ?, ?, ?)
            """,
            ("admin", generate_password_hash("admin123"), "Admin", now_iso()),
        )


def create_user(username: str, password: str, display_name: str) -> dict[str, Any]:
    username = username.strip()
    display_name = display_name.strip()
    if not username or not password or not display_name:
        raise ValueError("missing fields")

    with get_conn() as conn:
        existing = conn.execute("SELECT user_id FROM users WHERE username = ?", (username,)).fetchone()
        if existing:
            raise ValueError("username already exists")
        cur = conn.execute(
            """
            INSERT INTO users (username, password_hash, display_name, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (username, generate_password_hash(password), display_name, now_iso()),
        )
        user = conn.execute(
            "SELECT user_id, username, display_name FROM users WHERE user_id = ?",
            (cur.lastrowid,),
        ).fetchone()
    return dict(user) if user else {}


def verify_login(username: str, password: str) -> dict[str, Any] | None:
    with get_conn() as conn:
        user = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    if not user:
        return None
    if not check_password_hash(str(user["password_hash"]), password):
        return None
    return dict(user)