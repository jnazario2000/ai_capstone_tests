from __future__ import annotations

from datetime import datetime, timezone

from werkzeug.security import check_password_hash, generate_password_hash

from repos import users_repo


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def seed_default_admin() -> None:
    if users_repo.get_user_by_username("admin"):
        return
    users_repo.create_user("admin", generate_password_hash("admin123"), "Admin", now_iso())


def register_user(username: str, password: str, display_name: str) -> int:
    if not username or not password or not display_name:
        raise ValueError("missing fields")
    if users_repo.get_user_by_username(username):
        raise ValueError("username already exists")
    return users_repo.create_user(username, generate_password_hash(password), display_name, now_iso())


def authenticate(username: str, password: str):
    user = users_repo.get_user_by_username(username)
    if not user or not check_password_hash(user["password_hash"], password):
        return None
    return {k: user[k] for k in ("user_id", "username", "display_name", "created_at")}