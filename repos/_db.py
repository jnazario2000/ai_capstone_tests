from __future__ import annotations

import sqlite3
from typing import Any, Iterable

from db import DB_PATH, ensure_data_dirs


def get_conn() -> sqlite3.Connection:
    ensure_data_dirs()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def row_to_dict(row: sqlite3.Row | None) -> dict[str, Any] | None:
    if row is None:
        return None
    return dict(row)


def rows_to_dicts(rows: Iterable[sqlite3.Row]) -> list[dict[str, Any]]:
    return [dict(row) for row in rows]


def execute(sql: str, params: tuple[Any, ...] = ()) -> int:
    with get_conn() as conn:
        cur = conn.execute(sql, params)
        conn.commit()
        if cur.lastrowid is None:
            raise RuntimeError("database operation did not return a row id")
        return int(cur.lastrowid)


def fetchone(sql: str, params: tuple[Any, ...] = ()) -> dict[str, Any] | None:
    with get_conn() as conn:
        cur = conn.execute(sql, params)
        return row_to_dict(cur.fetchone())


def fetchall(sql: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
    with get_conn() as conn:
        cur = conn.execute(sql, params)
        return rows_to_dicts(cur.fetchall())