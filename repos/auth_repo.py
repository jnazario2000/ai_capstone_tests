from __future__ import annotations

from .users_repo import get_user_by_username


def authenticate_user(username: str, password: str):
    user = get_user_by_username(username)
    if user is None or user["password_hash"] != password:
        return None
    return user


from .users_repo import get_user_by_id  # noqa: E402