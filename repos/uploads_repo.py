from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from db import UPLOADS_DIR, ensure_data_dirs, get_connection
from werkzeug.utils import secure_filename


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def save_upload(course_id: int, uploaded_by: int, file_storage) -> int:
    ensure_data_dirs()
    original_name = file_storage.filename or "upload"
    safe_name = secure_filename(original_name) or "upload"
    unique_name = f"{now_iso().replace(':', '').replace('-', '').replace('+', 'Z')}_{safe_name}"
    storage_path = UPLOADS_DIR / unique_name
    file_storage.save(storage_path)

    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO uploads (course_id, uploaded_by, original_name, storage_path, created_at) VALUES (?, ?, ?, ?, ?)",
            (course_id, uploaded_by, original_name, str(storage_path), now_iso()),
        )
        conn.commit()
        return int(cur.lastrowid)


def list_uploads(course_id: int) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM uploads WHERE course_id = ? ORDER BY upload_id DESC", (course_id,)).fetchall()
        return [dict(r) for r in rows]


def get_upload(upload_id: int) -> dict[str, Any]:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM uploads WHERE upload_id = ?", (upload_id,)).fetchone()
        return dict(row) if row else {}


def delete_upload(upload_id: int) -> None:
    with get_connection() as conn:
        row = conn.execute("SELECT storage_path FROM uploads WHERE upload_id = ?", (upload_id,)).fetchone()
        if row:
            try:
                Path(row["storage_path"]).unlink(missing_ok=True)
            except TypeError:
                p = Path(row["storage_path"])
                if p.exists():
                    p.unlink()
        conn.execute("DELETE FROM uploads WHERE upload_id = ?", (upload_id,))
        conn.commit()