"""
Pengujian berjalan di database TERPISAH (db_collest_test) sehingga data asli tidak tersentuh.
Skema + seed dimuat ulang sebelum setiap file tes.
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ["DB_NAME"] = "db_collest_test"           # harus sebelum config diimpor

import pytest  # noqa: E402

import database  # noqa: E402
import init_db  # noqa: E402
import security  # noqa: E402
from app import create_app  # noqa: E402


@pytest.fixture(scope="module")
def app():
    init_db.load("db_collest_test", with_seed=True, quiet=True)
    database.reset_pool()
    return create_app({"TESTING": True})


@pytest.fixture()
def client(app):
    security.reset_login_throttle()
    return app.test_client()


def login(client, username, password, role=None):
    """role: 'user' | 'organizer'. Bila tidak diisi, dipilih dari username contoh (panitia = organizer)."""
    if role is None:
        role = "organizer" if username == "panitia" else "user"
    return client.post("/api/auth/login", json={"username": username, "password": password, "role": role, "panitia_code": "collest10" if role == "organizer" else ""})


@pytest.fixture()
def organizer(app):
    security.reset_login_throttle()
    c = app.test_client()
    assert login(c, "panitia", "panitia123").status_code == 200
    return c


@pytest.fixture()
def student(app):
    security.reset_login_throttle()
    c = app.test_client()
    assert login(c, "mahasiswa", "collest123").status_code == 200
    return c
