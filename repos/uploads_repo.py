from __future__ import annotations

import os
from typing import Any

from db import UPLOAD_DIR
from .schema import connect, now_iso


def create_upload_record(course_id: int, uploaded_by: int, original_name: str, storage_path: str) -> int:
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    with connect() as conn:
        cur = conn.execute(
            """
            INSERT INTO uploads(course_id, uploaded_by, original_name, storage_path, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (course_id, uploaded_by, original_name, storage_path, now_iso()),
        )
        conn.commit()
        lastrowid = cur.lastrowid
        if lastrowid is None:
            raise RuntimeError("failed to create upload record")
        return int(lastrowid)


def get_upload(upload_id: int) -> dict[str, Any] | None:
    with connect() as conn:
        row = conn.execute("SELECT * FROM uploads WHERE upload_id = ?", (upload_id,)).fetchone()
        return dict(row) if row else None


def list_uploads_for_course(course_id: int) -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute("SELECT * FROM uploads WHERE course_id = ? ORDER BY upload_id ASC", (course_id,)).fetchall()
        return [dict(r) for r in rows]


def delete_upload_record(upload_id: int) -> None:
    with connect() as conn:
        conn.execute("DELETE FROM uploads WHERE upload_id = ?", (upload_id,))
        conn.commit()