from __future__ import annotations

import os
import sqlite3
from typing import Any

BASE_DIR = os.path.dirname(__file__)
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "app.db")


def get_db() -> sqlite3.Connection:
    os.makedirs(DATA_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    from repos.schema import create_tables

    os.makedirs(DATA_DIR, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        create_tables(conn)


def seed_admin() -> None:
    from repos.auth_repo import get_user_by_username, create_user

    if get_user_by_username("admin") is None:
        create_user("admin", "admin123", "Admin")