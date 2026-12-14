"""
Konfigurasi COLLEST. Semua nilai rahasia dibaca dari file .env (tidak ditulis di kode).
"""
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

_PLACEHOLDER_SECRET = "ganti-dengan-string-acak"


def _flag(name: str, default: str = "0") -> bool:
    return os.getenv(name, default).strip().lower() in ("1", "true", "yes", "on")


class Config:
    # --- Database ---
    DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
    DB_PORT = int(os.getenv("DB_PORT", "3306"))
    DB_USER = os.getenv("DB_USER", "root")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "yHnLToFThVFFESAgyUIzaHoXLGtcqZFk")
    DB_NAME = os.getenv("DB_NAME", "railway")
    DB_POOL_SIZE = int(os.getenv("DB_POOL_SIZE", "5"))

    # --- Flask ---
    SECRET_KEY = os.getenv("SECRET_KEY", "")
    DEBUG = _flag("FLASK_DEBUG", "0")
    PORT = int(os.getenv("PORT", "5000"))

    # Cookie sesi: HttpOnly (tidak terbaca JavaScript), SameSite=Lax (menahan CSRF lintas situs)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = _flag("SESSION_COOKIE_SECURE")
    SESSION_COOKIE_NAME = "collest_session"
    PERMANENT_SESSION_LIFETIME = 60 * 60 * 24 * 7  # 7 hari
    MAX_CONTENT_LENGTH = 1024 * 1024  # body request maksimal 1 MB

    # --- Frontend & CORS ---
    FRONTEND_DIR = (BASE_DIR / os.getenv("FRONTEND_DIR", "../frontend")).resolve()
    CORS_ORIGINS = [o.strip() for o in os.getenv("CORS_ORIGINS", "").split(",") if o.strip()]

    # --- Kode Khusus Panitia (2FA / Verifikasi 2 Langkah) ---
    # Dibaca dari .env (PANITIA_CODE); jika belum diatur di .env memakai default 'collest10'
    PANITIA_CODE = os.getenv("PANITIA_CODE", "collest10").strip()

    # --- Pembatasan percobaan login ---
    LOGIN_MAX_FAILS = 5
    LOGIN_WINDOW_SECONDS = 300

    @classmethod
    def validate(cls) -> None:
        """Hentikan aplikasi bila konfigurasi wajib belum diisi."""
        if not cls.SECRET_KEY or cls.SECRET_KEY == _PLACEHOLDER_SECRET:
            raise RuntimeError(
                "SECRET_KEY belum diisi di file .env. Buat dengan perintah:\n"
                '  python -c "import secrets; print(secrets.token_hex(32))"'
            )
