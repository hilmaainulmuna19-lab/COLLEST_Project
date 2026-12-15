
"""Sesi login, pengecekan peran, pembatasan percobaan login, dan pencatatan aktivitas."""

import time
from functools import wraps
from typing import Any, Callable, TypeVar, cast

from flask import g, request, session

from config import Config
from database import fetch_one
from errors import ApiError

F = TypeVar("F", bound=Callable[..., Any])

# ---------------------------------------------------------------------------
# Pengguna saat ini
# ---------------------------------------------------------------------------

PUBLIC_USER_COLUMNS = (
    "id, username, email, nim, full_name, role, is_active, created_at"
)


def current_user() -> dict[str, Any] | None:
    """Mengambil data pengguna yang sedang login."""
    if "_user" in g:
        return g._user

    user = None
    uid = session.get("uid")

    if uid:
        user = fetch_one(
            f"SELECT {PUBLIC_USER_COLUMNS} FROM users WHERE id = %s",
            (uid,),
        )

        if not user or not user["is_active"]:
            session.clear()
            user = None

    g._user = user
    return user


def require_user() -> dict[str, Any]:
    """Mengambil pengguna yang sudah terautentikasi."""
    user = current_user()

    if user is None:
        raise ApiError(401, "Silakan masuk terlebih dahulu.")

    return user


def login_user(user_id: int) -> None:
    """Membuat sesi login baru."""
    session.clear()
    session["uid"] = user_id
    session.permanent = True
    g.pop("_user", None)


def logout_user() -> None:
    """Mengakhiri sesi pengguna."""
    session.clear()
    g.pop("_user", None)


# ---------------------------------------------------------------------------
# Pengecekan login dan peran
# ---------------------------------------------------------------------------

def login_required(fn: F) -> F:
    @wraps(fn)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        require_user()
        return fn(*args, **kwargs)

    return cast(F, wrapper)


def roles_required(*roles: str) -> Callable[[F], F]:
    def deco(fn: F) -> F:
        @wraps(fn)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            user = require_user()

            if user["role"] not in roles:
                raise ApiError(
                    403,
                    "Anda tidak punya akses untuk tindakan ini.",
                )

            return fn(*args, **kwargs)

        return cast(F, wrapper)

    return deco


organizer_required = roles_required("organizer")


# ---------------------------------------------------------------------------
# Pembatasan percobaan login
# ---------------------------------------------------------------------------

_fails: dict[str, list[float]] = {}


def _login_key(identifier: str) -> str:
    return f"{request.remote_addr}|{identifier.lower()}"


def check_login_allowed(identifier: str) -> None:
    key = _login_key(identifier)
    now = time.time()

    recent = [
        t for t in _fails.get(key, [])
        if now - t < Config.LOGIN_WINDOW_SECONDS
    ]

    _fails[key] = recent

    if len(recent) >= Config.LOGIN_MAX_FAILS:
        wait = int(
            Config.LOGIN_WINDOW_SECONDS - (now - recent[0])
        ) + 1

        raise ApiError(
            429,
            f"Terlalu banyak percobaan login. Coba lagi dalam {wait} detik.",
        )


def record_login_failure(identifier: str) -> None:
    _fails.setdefault(_login_key(identifier), []).append(time.time())


def clear_login_failures(identifier: str) -> None:
    _fails.pop(_login_key(identifier), None)


def reset_login_throttle() -> None:
    _fails.clear()


# ---------------------------------------------------------------------------
# Log aktivitas
# ---------------------------------------------------------------------------

def log_activity(
    tx: Any,
    action: str,
    entity_type: str,
    entity_id: int | None = None,
    description: str | None = None,
) -> None:
    """Mencatat aktivitas dalam transaksi yang sedang berjalan."""
    user = current_user()

    tx.run(
        "INSERT INTO activity_logs "
        "(user_id, action, entity_type, entity_id, description) "
        "VALUES (%s, %s, %s, %s, %s)",
        (
            user["id"] if user is not None else None,
            action,
            entity_type,
            entity_id,
            (description or "")[:255] or None,
        ),
    )
