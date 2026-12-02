from __future__ import annotations

import os
import shutil
import uuid
from typing import Any

from db import UPLOADS_DIR, get_connection
from repos.schema import now_iso


def save_upload(course_id: int, uploaded_by: int, upload_file) -> int:
    original_name = os.path.basename(getattr(upload_file, "filename", "") or "upload.bin")
    storage_name = f"{uuid.uuid4().hex}_{original_name}"
    storage_path = os.path.join(str(UPLOADS_DIR), storage_name)
    upload_file.save(storage_path)
    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO uploads (course_id, uploaded_by, original_name, storage_path, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (course_id, uploaded_by, original_name, storage_path, now_iso()),
        )
        conn.commit()
        return int(cur.lastrowid)


def get_upload(upload_id: int) -> dict[str, Any] | None:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM uploads WHERE upload_id = ?", (upload_id,)).fetchone()
        return dict(row) if row else None


def list_uploads(course_id: int) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM uploads WHERE course_id = ? ORDER BY upload_id", (course_id,)).fetchall()
        return [dict(r) for r in rows]


def delete_upload(upload_id: int) -> None:
    upload = get_upload(upload_id)
    if upload and os.path.exists(upload["storage_path"]):
        try:
            os.remove(upload["storage_path"])
        except OSError:
            pass
    with get_connection() as conn:
        conn.execute("DELETE FROM uploads WHERE upload_id = ?", (upload_id,))
        conn.commit()