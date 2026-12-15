
"""
===============================================================================
PANDUAN ALUR AUTENTIKASI, REGISTER PANITIA (2FA), & CRUD USER (BACKEND)
===============================================================================
1. REGISTER:
   - Mahasiswa (user) dapat mendaftar tanpa kode khusus.
   - Panitia (organizer) wajib memasukkan panitia_code.
   - Password disimpan dalam bentuk hash.

2. LOGIN:
   - Memeriksa username/email dan password.
   - Memeriksa role akun.
   - Panitia wajib melewati verifikasi kode khusus.

3. CRUD USER:
   - Read profil sendiri.
   - Update profil.
   - Update password.
   - Organizer dapat melihat dan mengubah akun pengguna.
===============================================================================
"""

import hmac

from werkzeug.security import check_password_hash, generate_password_hash

from config import Config
from database import fetch_all, fetch_one, transaction
from errors import ApiError
from security import (
    PUBLIC_USER_COLUMNS,
    check_login_allowed,
    clear_login_failures,
    current_user,
    require_user,
    log_activity,
    login_user,
    logout_user,
    record_login_failure,
)
from validation import NIM_RE, USERNAME_RE, Fields, like_pattern


# Hash pembanding agar waktu respons tidak mudah dibedakan
# ketika username ditemukan atau tidak ditemukan.
_DUMMY_HASH = generate_password_hash("tidak-dipakai")

LOGIN_ROLES = {
    "user": "Mahasiswa",
    "organizer": "Panitia (Organizer)",
}


def _verify_panitia_code(raw_code):
    """Memeriksa kode khusus panitia."""

    expected = (Config.PANITIA_CODE or "").strip()
    provided = raw_code.strip() if isinstance(raw_code, str) else ""

    if not provided:
        raise ApiError(
            422,
            "Kode khusus panitia (2FA) wajib diisi untuk role Panitia.",
            {"panitia_code": "Kode khusus panitia wajib diisi."},
        )

    if not expected or not hmac.compare_digest(provided, expected):
        raise ApiError(
            403,
            "Kode khusus panitia (2FA) salah. Hubungi admin panitia untuk mendapatkan kode yang benar.",
            {"panitia_code": "Kode khusus panitia salah."},
        )


def _public(user):
    """Menghapus informasi sensitif dari data user."""

    if user is None:
        return None

    columns = [
        column.strip()
        for column in PUBLIC_USER_COLUMNS.split(",")
    ]

    result = {key: user[key] for key in columns}
    result["is_active"] = bool(result["is_active"])

    return result


def get_user(uid):
    """Mengambil data publik seorang user."""

    row = fetch_one(
        f"SELECT {PUBLIC_USER_COLUMNS} FROM users WHERE id = %s",
        (uid,),
    )

    return _public(row)


def _check_password_rule(f, key, label="Kata sandi"):
    """Memeriksa aturan panjang dan kewajiban password."""

    password = f.data.get(key)

    if not isinstance(password, str) or not password:
        f._fail(key, f"{label} wajib diisi.")
        return None

    if len(password) < 8:
        f._fail(key, f"{label} minimal 8 karakter.")
        return None

    if len(password) > 128:
        f._fail(key, f"{label} maksimal 128 karakter.")
        return None

    return password


def register(data):
    """Mendaftarkan akun mahasiswa atau panitia."""

    f = Fields(data)

    role = f.enum(
        "role",
        "Jenis akun",
        ("user", "organizer"),
        required=False,
        default="user",
    )

    username = f.text(
        "username",
        "Username",
        30,
        min_len=3,
    )

    username = username.lower() if username else username

    if username and not USERNAME_RE.match(username):
        f._fail(
            "username",
            "Username 3–30 karakter: huruf kecil, angka, titik, atau garis bawah.",
        )

    email = f.email()

    nim = f.text("nim", "NIM", 20)

    if nim and not NIM_RE.match(nim):
        f._fail(
            "nim",
            "NIM hanya berisi angka (5–20 digit).",
        )

    full_name = f.text(
        "full_name",
        "Nama lengkap",
        100,
        min_len=2,
    )

    password = _check_password_rule(f, "password")

    f.done()

    # Pemeriksaan tambahan untuk memastikan password bukan None.
    if password is None:
        raise ApiError(422, "Kata sandi tidak valid.")

    # Verifikasi kode khusus untuk akun panitia.
    if role == "organizer":
        _verify_panitia_code(data.get("panitia_code"))

    taken = fetch_all(
        "SELECT username, email, nim FROM users "
        "WHERE username = %s OR email = %s OR nim = %s",
        (username, email, nim),
    )

    errors = {}

    for row in taken:
        if row["username"] == username:
            errors["username"] = "Username sudah dipakai."

        if row["email"] == email:
            errors["email"] = "Email sudah terdaftar."

        if row["nim"] == nim:
            errors["nim"] = "NIM sudah dipakai akun lain."

    if errors:
        raise ApiError(
            409,
            next(iter(errors.values())),
            errors,
        )

    with transaction() as tx:
        uid = tx.run(
            "INSERT INTO users "
            "(username, email, nim, full_name, password_hash, role) "
            "VALUES (%s,%s,%s,%s,%s,%s)",
            (
                username,
                email,
                nim,
                full_name,
                generate_password_hash(password),
                role,
            ),
        )

        if role == "organizer":
            log_activity(
                tx,
                "user.register_organizer",
                "user",
                uid,
                f"Panitia baru mendaftar dengan kode 2FA: {username}",
            )

    login_user(uid)

    return get_user(uid)


def login(data):
    """Memproses login mahasiswa dan panitia."""

    ident = data.get("username")
    password = data.get("password")
    role = data.get("role")

    if (
        not isinstance(ident, str)
        or not ident.strip()
        or not isinstance(password, str)
        or not password
    ):
        raise ApiError(
            422,
            "Username dan kata sandi wajib diisi.",
        )

    if not isinstance(role, str) or role not in LOGIN_ROLES:
        raise ApiError(
            422,
            "Pilih jenis akun: Mahasiswa atau Panitia (Organizer).",
            {"role": "Pilih jenis akun."},
        )

    ident = ident.strip().lower()

    check_login_allowed(ident)

    user = fetch_one(
        "SELECT * FROM users WHERE username = %s OR email = %s",
        (ident, ident),
    )

    # Pastikan user ditemukan sebelum mengakses kolomnya.
    if user is None:
        check_password_hash(_DUMMY_HASH, password)
        record_login_failure(ident)
        raise ApiError(401, "Username atau kata sandi salah.")

    valid = check_password_hash(
        user["password_hash"],
        password,
    )

    if not valid or not user["is_active"]:
        record_login_failure(ident)
        raise ApiError(
            401,
            "Username atau kata sandi salah.",
        )

    # Memeriksa kecocokan role akun.
    if user["role"] != role:
        record_login_failure(ident)

        raise ApiError(
            403,
            f"Akun ini bukan akun {LOGIN_ROLES[role]}. "
            "Pilih jenis akun yang sesuai.",
            {"role": "Jenis akun tidak sesuai."},
        )

    # Verifikasi kode khusus panitia.
    if role == "organizer":
        try:
            _verify_panitia_code(data.get("panitia_code"))
        except ApiError:
            record_login_failure(ident)
            raise

    clear_login_failures(ident)

    login_user(user["id"])

    return _public(user)


def logout():
    """Mengakhiri sesi login."""

    logout_user()


def me():
    """Mengambil profil user yang sedang login."""

    return _public(current_user())


def update_profile(data):
    """Memperbarui nama lengkap dan email user."""

    user = require_user()

    f = Fields(data)

    full_name = f.text(
        "full_name",
        "Nama lengkap",
        100,
        min_len=2,
    )

    email = f.email()

    f.done()

    existing = fetch_one(
        "SELECT id FROM users WHERE email = %s AND id <> %s",
        (email, user["id"]),
    )

    if existing is not None:
        raise ApiError(
            409,
            "Email sudah terdaftar.",
            {"email": "Email sudah terdaftar."},
        )

    with transaction() as tx:
        tx.run(
            "UPDATE users SET full_name = %s, email = %s WHERE id = %s",
            (full_name, email, user["id"]),
        )

    return get_user(user["id"])


def change_password(data):
    """Memperbarui password user."""

    user = require_user()

    f = Fields(data)

    current = data.get("current_password")

    if not isinstance(current, str) or not current:
        f._fail(
            "current_password",
            "Kata sandi saat ini wajib diisi.",
        )

    new = _check_password_rule(
        f,
        "new_password",
        "Kata sandi baru",
    )

    f.done()

    if not isinstance(current, str):
        raise ApiError(422, "Kata sandi saat ini tidak valid.")

    if new is None:
        raise ApiError(422, "Kata sandi baru tidak valid.")

    row = fetch_one(
        "SELECT password_hash FROM users WHERE id = %s",
        (user["id"],),
    )

    if row is None:
        raise ApiError(404, "Data pengguna tidak ditemukan.")

    if not check_password_hash(row["password_hash"], current):
        raise ApiError(
            422,
            "Kata sandi saat ini salah.",
            {"current_password": "Kata sandi saat ini salah."},
        )

    with transaction() as tx:
        tx.run(
            "UPDATE users SET password_hash = %s WHERE id = %s",
            (
                generate_password_hash(new),
                user["id"],
            ),
        )


# ==========================================================
# KHUSUS ORGANIZER
# ==========================================================

def admin_list_users(args):
    """Menampilkan daftar pengguna."""

    where = []
    params = []

    if args.get("role") in ("user", "organizer"):
        where.append("role = %s")
        params.append(args["role"])

    q = (args.get("q") or "").strip()

    if q:
        like = like_pattern(q)

        where.append(
            "(username LIKE %s OR full_name LIKE %s "
            "OR email LIKE %s OR nim LIKE %s)"
        )

        params += [like] * 4

    sql = (
        f"SELECT {PUBLIC_USER_COLUMNS} FROM users"
        + (" WHERE " + " AND ".join(where) if where else "")
        + " ORDER BY id"
    )

    users = fetch_all(sql, params)

    return [
        public_user
        for user in users
        if (public_user := _public(user)) is not None
    ]


def admin_update_user(uid, data):
    """Mengubah role atau status aktif pengguna."""

    me_ = require_user()

    target = fetch_one(
        f"SELECT {PUBLIC_USER_COLUMNS} FROM users WHERE id = %s",
        (uid,),
    )

    if target is None:
        raise ApiError(
            404,
            "Pengguna tidak ditemukan.",
        )

    f = Fields(data)

    role = f.enum(
        "role",
        "Role",
        ("user", "organizer"),
        required=False,
    )

    active = f.boolean("is_active")

    f.done()

    if role is None and active is None:
        raise ApiError(
            422,
            "Tidak ada perubahan yang dikirim (role atau is_active).",
        )

    if uid == me_["id"] and (
        (role is not None and role != target["role"])
        or active is False
    ):
        raise ApiError(
            409,
            "Anda tidak bisa menurunkan role atau menonaktifkan akun Anda sendiri.",
        )

    with transaction() as tx:
        if role is not None:
            tx.run(
                "UPDATE users SET role = %s WHERE id = %s",
                (role, uid),
            )

        if active is not None:
            tx.run(
                "UPDATE users SET is_active = %s WHERE id = %s",
                (int(active), uid),
            )

        log_activity(
            tx,
            "user.update",
            "user",
            uid,
            f"Mengubah akun {target['username']}: "
            f"role={role or '-'}, "
            f"aktif={active if active is not None else '-'}",
        )

    return get_user(uid)
