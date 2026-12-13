"""
Koneksi Python -> MySQL/MariaDB (mysql-connector-python)
dengan connection pool.

Pemakaian:
    rows = fetch_all("SELECT * FROM events WHERE status = %s", ("published",))
    row = fetch_one("SELECT * FROM users WHERE id = %s", (5,))

    with transaction() as tx:
        new_id = tx.run("INSERT INTO ...", (...))
        tx.run("UPDATE ...", (...))

Semua query menggunakan parameter (%s).
Jangan menyambungkan input pengguna langsung ke string SQL.
"""

from contextlib import contextmanager
from typing import Any

import time
import mysql.connector
from mysql.connector import pooling, Error as MySQLError
from mysql.connector.errors import PoolError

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
    """Mengambil koneksi dengan percobaan ulang ketika pool penuh."""

    for _ in range(100):
        try:
            return _get_pool().get_connection()
        except PoolError:
            time.sleep(0.1)

    return _get_pool().get_connection()


def reset_pool() -> None:
    """Mereset pool, misalnya ketika pengujian database."""

    global _pool
    _pool = None


def ping() -> bool:
    """Memeriksa koneksi database."""

    conn = _get_conn()

    try:
        cur = conn.cursor()
        try:
            cur.execute("SELECT 1")
            cur.fetchone()
            return True
        finally:
            cur.close()
    finally:
        conn.close()


class Tx:
    """Pembungkus cursor untuk operasi database."""

    def __init__(self, cursor: Any):
        self._cur = cursor

    def all(self, sql, params=()):
        self._cur.execute(sql, params)
        return self._cur.fetchall()

    def one(self, sql, params=()):
        self._cur.execute(sql, params)
        row = self._cur.fetchone()
        self._cur.fetchall()
        return row

    def run(self, sql, params=()):
        """Menjalankan INSERT, UPDATE, atau DELETE."""

        self._cur.execute(sql, params)
        return self._cur.lastrowid

    @property
    def rowcount(self):
        return self._cur.rowcount


@contextmanager
def transaction():
    """Menjalankan transaksi dengan commit dan rollback otomatis."""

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
    """Membuat placeholder untuk query IN (...)."""

    if not values:
        raise ValueError("in_clause membutuhkan minimal satu nilai.")

    return ",".join(["%s"] * len(values))