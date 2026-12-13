"""Format error API yang seragam dan penanganan error database."""
import logging

from flask import current_app, jsonify
from werkzeug.exceptions import HTTPException

from database import MySQLError

log = logging.getLogger("collest")


class ApiError(Exception):
    def __init__(self, status, message, fields=None):
        super().__init__(message)
        self.status = status
        self.message = message
        self.fields = fields or {}


def ok(data=None, status=200):
    return jsonify({"data": data}), status


def _error_response(status, message, fields=None):
    body = {"error": {"message": message}}
    if fields:
        body["error"]["fields"] = fields
    return jsonify(body), status


def _from_mysql(err: MySQLError):
    """Terjemahkan error database menjadi pesan yang aman. Controller sudah memvalidasi lebih dulu;
    ini jaring pengaman jika ada data yang lolos (mis. dua permintaan bersamaan)."""
    errno = getattr(err, "errno", None)
    text = str(err)
    if errno == 1062:
        if "uq_users_email" in text:
            return 409, "Email sudah terdaftar.", {"email": "Email sudah terdaftar."}
        if "uq_users_username" in text:
            return 409, "Username sudah dipakai.", {"username": "Username sudah dipakai."}
        if "uq_users_nim" in text:
            return 409, "NIM sudah dipakai akun lain.", {"nim": "NIM sudah dipakai akun lain."}
        if "uq_applications_user" in text:
            return 409, "Akun ini sudah terdaftar di satu event.", None
        return 409, "Data sudah ada (duplikat).", None
    if errno == 1451:
        return 409, "Data ini masih dipakai oleh data lain sehingga tidak bisa dihapus.", None
    if errno == 1452:
        return 422, "Data merujuk ke item yang tidak ada.", None
    if errno in (3819, 4025):  # CHECK constraint (MySQL / MariaDB)
        return 422, "Data tidak memenuhi aturan validasi database.", None
    # Masalah koneksi yang paling sering saat pemasangan awal (pesan membantu, tanpa membocorkan detail)
    if errno in (2002, 2003, 2013):
        return 503, "Tidak dapat terhubung ke database. Pastikan MySQL di XAMPP sudah di-Start.", None
    if errno == 1045:
        return 503, "Login database ditolak. Periksa DB_USER dan DB_PASSWORD di file .env.", None
    if errno in (1044, 1049):
        return 503, "Database tidak ditemukan atau tidak bisa diakses. Jalankan schema.sql atau `python init_db.py`, lalu periksa DB_NAME di .env.", None
    return None


def register_error_handlers(app):
    @app.errorhandler(ApiError)
    def _api_error(e):
        return _error_response(e.status, e.message, e.fields)

    @app.errorhandler(MySQLError)
    def _db_error(e):
        mapped = _from_mysql(e)
        if mapped:
            return _error_response(*mapped)
        log.exception("Database error")
        msg = f"Kesalahan database: {e}" if current_app.debug else "Terjadi kesalahan pada database."
        return _error_response(500, msg)

    @app.errorhandler(HTTPException)
    def _http_error(e):
        messages = {
            404: "Alamat tidak ditemukan.",
            405: "Metode HTTP tidak diizinkan untuk alamat ini.",
            413: "Data yang dikirim terlalu besar.",
        }
        return _error_response(e.code, messages.get(e.code, e.description))

    @app.errorhandler(Exception)
    def _unexpected(e):
        log.exception("Unhandled error")
        msg = f"{type(e).__name__}: {e}" if current_app.debug else "Terjadi kesalahan pada server."
        return _error_response(500, msg)
