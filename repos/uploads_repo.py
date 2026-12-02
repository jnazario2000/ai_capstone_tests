from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from werkzeug.datastructures import FileStorage

from db import PROJECT_ROOT, ensure_data_dirs
from .schema import get_conn


def now_iso() -> str:
    from datetime import datetime, timezone

    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def uploads_dir() -> Path:
    ensure_data_dirs()
    return PROJECT_ROOT / "data" / "uploads"


def save_upload(course_id: int, uploaded_by: int, file: FileStorage) -> int:
    ensure_data_dirs()
    filename = file.filename or "upload"
    safe_name = filename.replace("/", "_").replace("\\", "_")
    path = uploads_dir() / f"{now_iso().replace(':', '-')}_{safe_name}"
    file.save(path)
    with get_conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO uploads (course_id, uploaded_by, original_name, storage_path, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (course_id, uploaded_by, filename, str(path), now_iso()),
        )
        return int(cur.lastrowid)


def list_uploads(course_id: int) -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM uploads WHERE course_id = ? ORDER BY upload_id DESC",
            (course_id,),
        ).fetchall()
    return [dict(r) for r in rows]


def get_upload(upload_id: int):
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM uploads WHERE upload_id = ?", (upload_id,)).fetchone()
    return dict(row) if row else None


def delete_upload(upload_id: int) -> None:
    with get_conn() as conn:
        row = conn.execute("SELECT storage_path FROM uploads WHERE upload_id = ?", (upload_id,)).fetchone()
        conn.execute("DELETE FROM uploads WHERE upload_id = ?", (upload_id,))
    if row:
        try:
            os.remove(row["storage_path"])
        except OSError:
            pass