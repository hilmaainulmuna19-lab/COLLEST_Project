"""
Koneksi Python -> MySQL/MariaDB (mysql-connector-python) dengan connection pool.

Pemakaian:
    rows = fetch_all("SELECT * FROM events WHERE status = %s", ("published",))
    row  = fetch_one("SELECT * FROM users WHERE id = %s", (5,))

    with transaction() as tx:          # beberapa perintah, semua berhasil atau semua batal
        new_id = tx.run("INSERT INTO ...", (...))
        tx.run("UPDATE ...", (...))

SEMUA query memakai parameter (%s). Jangan pernah menyambung nilai dari pengguna ke string SQL.
"""
from contextlib import contextmanager

import mysql.connector
from mysql.connector import pooling

from config import Config

_pool = None


def _get_pool():
    global _pool
    if _pool is None:
        _pool = pooling.MySQLConnectionPool(
            pool_name="collest_pool",
            pool_size=Config.DB_POOL_SIZE,
            host=Config.DB_HOST,
            port=Config.DB_PORT,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            database=Config.DB_NAME,
            charset="utf8mb4",
            collation="utf8mb4_unicode_ci",
            autocommit=False,
        )
    return _pool


def _get_conn():
    """Ambil koneksi; kalau semua sedang dipakai, tunggu sebentar (maks ~10 detik) alih-alih gagal."""
    import time
    for _ in range(100):
        try:
            return _get_pool().get_connection()
        except pooling.PoolError:
            time.sleep(0.1)
    return _get_pool().get_connection()


def reset_pool() -> None:
    """Dipakai pengujian saat berpindah database."""
    global _pool
    _pool = None


def ping() -> bool:
    conn = _get_conn()
    try:
        cur = conn.cursor()
        cur.execute("SELECT 1")
        cur.fetchone()
        cur.close()
        return True
    finally:
        conn.close()


class Tx:
    """Pembungkus kursor kecil supaya controller tidak mengurus kursor secara manual."""

    def __init__(self, cursor):
        self._cur = cursor

    def all(self, sql, params=()):
        self._cur.execute(sql, params)
        return self._cur.fetchall()

    def one(self, sql, params=()):
        self._cur.execute(sql, params)
        row = self._cur.fetchone()
        self._cur.fetchall()  # kosongkan sisa hasil
        return row

    def run(self, sql, params=()):
        """INSERT/UPDATE/DELETE. Mengembalikan lastrowid (untuk INSERT)."""
        self._cur.execute(sql, params)
        return self._cur.lastrowid

    @property
    def rowcount(self):
        return self._cur.rowcount


@contextmanager
def transaction():
    conn = _get_conn()
    cur = conn.cursor(dictionary=True)
    try:
        yield Tx(cur)
        conn.commit()
    except BaseException:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()


def fetch_all(sql, params=()):
    with transaction() as tx:
        return tx.all(sql, params)


def fetch_one(sql, params=()):
    with transaction() as tx:
        return tx.one(sql, params)


def execute(sql, params=()):
    with transaction() as tx:
        return tx.run(sql, params)


def in_clause(values):
    """Placeholder untuk IN (...): in_clause([1,2,3]) -> '%s,%s,%s'. Wajib berisi minimal 1 nilai."""
    return ",".join(["%s"] * len(values))


MySQLError = mysql.connector.Error
