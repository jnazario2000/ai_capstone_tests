from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from werkzeug.utils import secure_filename

from db import UPLOAD_DIR
from ._db import execute, fetchall, fetchone


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def create_upload(course_id: int, uploaded_by: int, file):
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    original_name = getattr(file, "filename", "upload.bin")
    safe_name = secure_filename(original_name) or "upload.bin"
    storage_name = f"{int(datetime.now(timezone.utc).timestamp() * 1000)}_{safe_name}"
    storage_path = str(Path(UPLOAD_DIR) / storage_name)
    file.save(storage_path)
    upload_id = execute(
        "INSERT INTO uploads (course_id, uploaded_by, original_name, storage_path, created_at) VALUES (?, ?, ?, ?, ?)",
        (course_id, uploaded_by, original_name, storage_path, now_iso()),
    )
    return get_upload(upload_id)


def get_upload(upload_id: int):
    return fetchone("SELECT * FROM uploads WHERE upload_id = ?", (upload_id,))


def list_uploads_for_course(course_id: int):
    return fetchall("SELECT * FROM uploads WHERE course_id = ? ORDER BY upload_id DESC", (course_id,))


def delete_upload(upload_id: int):
    upload = get_upload(upload_id)
    if upload is not None:
        try:
            Path(upload["storage_path"]).unlink(missing_ok=True)
        except Exception:
            pass
    execute("DELETE FROM uploads WHERE upload_id = ?", (upload_id,))