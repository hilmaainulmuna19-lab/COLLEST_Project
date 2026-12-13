"""Sesi login, pengecekan peran, pembatasan percobaan login, dan pencatatan aktivitas."""
import time
from functools import wraps

from flask import g, request, session

from config import Config
from database import fetch_one
from errors import ApiError

# ---------------------------------------------------------------------------
# Pengguna saat ini (dibaca dari database pada setiap request, sehingga akun yang
# dinonaktifkan atau diubah rolenya langsung berlaku tanpa menunggu sesi habis)
# ---------------------------------------------------------------------------
PUBLIC_USER_COLUMNS = "id, username, email, nim, full_name, role, is_active, created_at"


def current_user():
    if "_user" in g:
        return g._user
    user = None
    uid = session.get("uid")
    if uid:
        user = fetch_one(f"SELECT {PUBLIC_USER_COLUMNS} FROM users WHERE id = %s", (uid,))
        if not user or not user["is_active"]:
            session.clear()
            user = None
    g._user = user
    return user


def login_user(user_id):
    session.clear()  # cegah session fixation
    session["uid"] = user_id
    session.permanent = True
    g.pop("_user", None)


def logout_user():
    session.clear()
    g.pop("_user", None)


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not current_user():
            raise ApiError(401, "Silakan masuk terlebih dahulu.")
        return fn(*args, **kwargs)
    return wrapper


def roles_required(*roles):
    def deco(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            user = current_user()
            if not user:
                raise ApiError(401, "Silakan masuk terlebih dahulu.")
            if user["role"] not in roles:
                raise ApiError(403, "Anda tidak punya akses untuk tindakan ini.")
            return fn(*args, **kwargs)
        return wrapper
    return deco


organizer_required = roles_required("organizer")

# ---------------------------------------------------------------------------
# Pembatasan percobaan login (di memori; cukup untuk satu proses server lokal)
# ---------------------------------------------------------------------------
_fails = {}


def _login_key(identifier):
    return f"{request.remote_addr}|{identifier.lower()}"


def check_login_allowed(identifier):
    key = _login_key(identifier)
    now = time.time()
    recent = [t for t in _fails.get(key, []) if now - t < Config.LOGIN_WINDOW_SECONDS]
    _fails[key] = recent
    if len(recent) >= Config.LOGIN_MAX_FAILS:
        wait = int(Config.LOGIN_WINDOW_SECONDS - (now - recent[0])) + 1
        raise ApiError(429, f"Terlalu banyak percobaan login. Coba lagi dalam {wait} detik.")


def record_login_failure(identifier):
    _fails.setdefault(_login_key(identifier), []).append(time.time())


def clear_login_failures(identifier):
    _fails.pop(_login_key(identifier), None)


def reset_login_throttle():
    _fails.clear()


# ---------------------------------------------------------------------------
# Log aktivitas
# ---------------------------------------------------------------------------
def log_activity(tx, action, entity_type, entity_id=None, description=None):
    """Catat aktivitas admin di transaksi yang sedang berjalan (ikut batal bila transaksi gagal)."""
    user = current_user()
    tx.run(
        "INSERT INTO activity_logs (user_id, action, entity_type, entity_id, description) "
        "VALUES (%s, %s, %s, %s, %s)",
        (user["id"] if user else None, action, entity_type, entity_id, (description or "")[:255] or None),
    )
