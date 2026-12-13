"""
Memuat database/schema.sql (dan seed.sql) ke MySQL memakai kredensial di .env.
Alternatif bila Anda tidak ingin memakai phpMyAdmin / perintah mysql.

    python init_db.py            # schema + seed
    python init_db.py --no-seed  # hanya schema
PERINGATAN: semua tabel di database target dihapus lalu dibuat ulang.
"""
import re
import sys
from pathlib import Path

import mysql.connector

from config import BASE_DIR, Config

SQL_DIR = (BASE_DIR / ".." / "database").resolve()


def split_statements(sql: str):
    """Pisahkan skrip SQL menjadi perintah, dengan memperhatikan tanda kutip dan komentar."""
    out, buf, i, n = [], [], 0, len(sql)
    quote = None
    while i < n:
        ch = sql[i]
        if quote:
            buf.append(ch)
            if ch == "\\" and i + 1 < n:
                buf.append(sql[i + 1]); i += 1
            elif ch == quote:
                if i + 1 < n and sql[i + 1] == quote:   # '' di dalam string
                    buf.append(sql[i + 1]); i += 1
                else:
                    quote = None
        elif ch in ("'", '"', "`"):
            quote = ch; buf.append(ch)
        elif ch == "-" and sql.startswith("--", i):
            while i < n and sql[i] != "\n":
                i += 1
            continue
        elif ch == ";":
            stmt = "".join(buf).strip()
            if stmt:
                out.append(stmt)
            buf = []
        else:
            buf.append(ch)
        i += 1
    tail = "".join(buf).strip()
    if tail:
        out.append(tail)
    return out


def load(db_name: str, with_seed=True, quiet=False):
    conn = mysql.connector.connect(host=Config.DB_HOST, port=Config.DB_PORT, user=Config.DB_USER,
                                   password=Config.DB_PASSWORD, charset="utf8mb4")
    cur = conn.cursor()
    cur.execute(f"CREATE DATABASE IF NOT EXISTS `{db_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
    cur.execute(f"USE `{db_name}`")
    files = ["schema.sql"] + (["seed.sql"] if with_seed else [])
    for name in files:
        stmts = split_statements((SQL_DIR / name).read_text(encoding="utf-8"))
        for s in stmts:
            head = re.sub(r"\s+", " ", s[:40]).upper()
            if head.startswith("USE ") or head.startswith("CREATE DATABASE"):
                continue  # database target ditentukan oleh DB_NAME
            cur.execute(s)
        conn.commit()
        if not quiet:
            print(f"OK  {name}: {len(stmts)} perintah dijalankan di database '{db_name}'")
    cur.close()
    conn.close()


if __name__ == "__main__":
    load(Config.DB_NAME, with_seed="--no-seed" not in sys.argv)
