
"""Format error API yang seragam dan penanganan error database."""

import logging
from typing import Any, Optional

from flask import Flask, Response, current_app, jsonify
from mysql.connector import Error as MySQLError
import werkzeug.exceptions

log = logging.getLogger("collest")


class ApiError(Exception):
    def __init__(
        self,
        status: int,
        message: str,
        fields: Optional[dict[str, str]] = None,
    ) -> None:
        super().__init__(message)
        self.status: int = status
        self.message: str = message
        self.fields: dict[str, str] = fields or {}


def ok(data: Any = None, status: int = 200) -> tuple[Response, int]:
    return jsonify({"data": data}), status


def _error_response(
    status: int,
    message: str,
    fields: Optional[dict[str, str]] = None,
) -> tuple[Response, int]:
    body: dict[str, Any] = {
        "error": {
            "message": message
        }
    }

    if fields:
        body["error"]["fields"] = fields

    return jsonify(body), status


def _from_mysql(
    err: MySQLError,
) -> Optional[tuple[int, str, Optional[dict[str, str]]]]:
    """Menerjemahkan error database menjadi pesan yang aman."""

    errno = getattr(err, "errno", None)
    error_text = str(err)

    if errno == 1062:
        if "uq_users_email" in error_text:
            return 409, "Email sudah terdaftar.", {
                "email": "Email sudah terdaftar."
            }

        if "uq_users_username" in error_text:
            return 409, "Username sudah dipakai.", {
                "username": "Username sudah dipakai."
            }

        if "uq_users_nim" in error_text:
            return 409, "NIM sudah dipakai akun lain.", {
                "nim": "NIM sudah dipakai akun lain."
            }

        if "uq_applications_user" in error_text:
            return 409, "Akun ini sudah terdaftar di satu event.", None

        return 409, "Data sudah ada (duplikat).", None

    if errno == 1451:
        return (
            409,
            "Data ini masih dipakai oleh data lain sehingga tidak bisa dihapus.",
            None,
        )

    if errno == 1452:
        return 422, "Data merujuk ke item yang tidak ada.", None

    if errno in (3819, 4025):
        return 422, "Data tidak memenuhi aturan validasi database.", None

    if errno in (2002, 2003, 2013):
        return (
            503,
            "Tidak dapat terhubung ke database. Pastikan MySQL di XAMPP sudah di-Start.",
            None,
        )

    if errno == 1045:
        return (
            503,
            "Login database ditolak. Periksa DB_USER dan DB_PASSWORD di file .env.",
            None,
        )

    if errno in (1044, 1049):
        return (
            503,
            "Database tidak ditemukan atau tidak bisa diakses. "
            "Jalankan schema.sql atau `python init_db.py`, "
            "lalu periksa DB_NAME di .env.",
            None,
        )

    return None


def register_error_handlers(app: Flask) -> None:

    @app.errorhandler(ApiError)
    def _api_error(e: ApiError) -> tuple[Response, int]:
        return _error_response(e.status, e.message, e.fields)

    @app.errorhandler(MySQLError)
    def _db_error(e: MySQLError) -> tuple[Response, int]:
        mapped = _from_mysql(e)

        if mapped is not None:
            return _error_response(*mapped)

        log.exception("Database error")

        if current_app.debug:
            msg: str = f"Kesalahan database: {e}"
        else:
            msg = "Terjadi kesalahan pada database."

        return _error_response(500, msg)

    @app.errorhandler(werkzeug.exceptions.HTTPException)
    def _http_error(e: werkzeug.exceptions.HTTPException) -> tuple[Response, int]:
        messages = {
            404: "Alamat tidak ditemukan.",
            405: "Metode HTTP tidak diizinkan untuk alamat ini.",
            413: "Data yang dikirim terlalu besar.",
        }

        status = e.code or 500
        message: str = (
            messages.get(status)
            or e.description
            or "Terjadi kesalahan HTTP."
        )

        return _error_response(status, message)

    @app.errorhandler(Exception)
    def _unexpected(e: Exception) -> tuple[Response, int]:
        log.exception("Unhandled error")

        if current_app.debug:
            msg: str = f"{type(e).__name__}: {e}"
        else:
            msg = "Terjadi kesalahan pada server."

        return _error_response(500, msg)
