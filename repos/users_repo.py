from __future__ import annotations

import sqlite3
from typing import Any

from .schema import get_conn


def list_users() -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute("SELECT user_id, username, display_name FROM users ORDER BY user_id").fetchall()
    return [dict(r) for r in rows]


def get_user_by_id(user_id: int) -> sqlite3.Row | None:
    with get_conn() as conn:
        return conn.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)).fetchone()