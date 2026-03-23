from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Optional
from uuid import UUID, uuid4

from itsdangerous import BadSignature, Signer


SECRET_KEY = "kr2-super-secret-key"
SESSION_COOKIE_NAME = "session_token"
SESSION_MAX_AGE_SECONDS = 300
SESSION_REFRESH_AFTER_SECONDS = 180

signer = Signer(SECRET_KEY)

# Простое in-memory хранилище для демонстрации контрольной работы.
# В реальном проекте это должно храниться в БД/Redis.
USER_CREDENTIALS = {
    "user123": "password123",
    "admin": "admin123",
}

USER_PROFILES = {
    "user123": {
        "username": "user123",
        "full_name": "Test User",
        "role": "student",
    },
    "admin": {
        "username": "admin",
        "full_name": "Admin User",
        "role": "teacher",
    },
}

ACTIVE_SESSIONS: dict[str, dict[str, str]] = {}


@dataclass
class SessionState:
    user_id: str
    username: str
    refreshed_token: Optional[str] = None


class UnauthorizedError(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


def authenticate_user(username: str, password: str) -> bool:
    return USER_CREDENTIALS.get(username) == password


def create_session(username: str) -> tuple[str, str]:
    user_id = str(uuid4())
    timestamp = int(time.time())
    ACTIVE_SESSIONS[user_id] = {
        "username": username,
        "created_at": str(timestamp),
    }
    return user_id, build_signed_token(user_id, timestamp)


def build_signed_token(user_id: str, timestamp: int) -> str:
    payload = f"{user_id}.{timestamp}"
    return signer.sign(payload).decode("utf-8")


def validate_session_token(token: str) -> SessionState:
    if not token:
        raise UnauthorizedError("Unauthorized")

    try:
        unsigned_value = signer.unsign(token).decode("utf-8")
    except BadSignature as exc:
        raise UnauthorizedError("Invalid session") from exc

    parts = unsigned_value.split(".")
    if len(parts) != 2:
        raise UnauthorizedError("Invalid session")

    user_id, timestamp_raw = parts

    try:
        UUID(user_id)
        last_activity_ts = int(timestamp_raw)
    except (ValueError, TypeError) as exc:
        raise UnauthorizedError("Invalid session") from exc

    now = int(time.time())
    if last_activity_ts > now:
        raise UnauthorizedError("Invalid session")

    elapsed = now - last_activity_ts
    if elapsed > SESSION_MAX_AGE_SECONDS:
        ACTIVE_SESSIONS.pop(user_id, None)
        raise UnauthorizedError("Session expired")

    session_info = ACTIVE_SESSIONS.get(user_id)
    if session_info is None:
        raise UnauthorizedError("Unauthorized")

    refreshed_token = None
    if SESSION_REFRESH_AFTER_SECONDS <= elapsed <= SESSION_MAX_AGE_SECONDS:
        refreshed_token = build_signed_token(user_id, now)

    return SessionState(
        user_id=user_id,
        username=session_info["username"],
        refreshed_token=refreshed_token,
    )


def get_profile_payload(user_id: str, username: str) -> dict[str, str | bool]:
    profile = USER_PROFILES.get(username, {"username": username})
    return {
        "user_id": user_id,
        "username": profile.get("username", username),
        "full_name": profile.get("full_name", username),
        "role": profile.get("role", "user"),
        "authenticated": True,
    }
