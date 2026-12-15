
"""Pendaftaran kepanitiaan oleh user, dan peninjauan oleh organizer."""

import secrets

from database import fetch_all, fetch_one, transaction
from errors import ApiError
from security import require_user, log_activity
from validation import Fields, like_pattern

_CODE_CHARS = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"

DETAIL_SELECT = "SELECT * FROM v_application_details"


def _new_code(tx):
    for _ in range(10):
        code = "COL-" + "".join(
            secrets.choice(_CODE_CHARS) for _ in range(5)
        )
        if not tx.one(
            "SELECT id FROM applications WHERE code = %s",
            (code,),
        ):
            return code

    raise ApiError(500, "Gagal membuat kode pendaftaran. Coba lagi.")


def get_detail(app_id):
    row = fetch_one(
        f"{DETAIL_SELECT} WHERE id = %s",
        (app_id,),
    )

    if row is None:
        raise ApiError(404, "Pendaftaran tidak ditemukan.")

    return row


def create(data):
    user = require_user()

    if user["role"] != "user":
        raise ApiError(
            403,
            "Akun panitia tidak dapat mendaftar kepanitiaan. "
            "Akun ini hanya untuk mengelola event.",
        )

    f = Fields(data)
    role_id = f.integer("role_id", "Peran", minimum=1)
    reason = f.text("reason", "Alasan bergabung", 2000)
    f.done()

    role = fetch_one(
        "SELECT r.id, r.name AS role_name, d.name AS division_name, "
        "e.id AS event_id, e.title, "
        "(e.status = 'published' AND e.registration_deadline >= CURDATE()) AS is_open "
        "FROM committee_roles r "
        "JOIN committee_divisions d ON d.id = r.division_id "
        "JOIN events e ON e.id = d.event_id "
        "WHERE r.id = %s",
        (role_id,),
    )

    if role is None:
        raise ApiError(404, "Peran kepanitiaan tidak ditemukan.")

    if not role["is_open"]:
        raise ApiError(409, "Pendaftaran event ini sudah ditutup.")

    existing = fetch_one(
        "SELECT id FROM applications WHERE user_id = %s",
        (user["id"],),
    )

    if existing is not None:
        raise ApiError(
            409,
            "Akun ini sudah terdaftar di satu event. "
            "Saat ini satu akun hanya bisa mendaftar satu event.",
        )

    with transaction() as tx:
        code = _new_code(tx)

        app_id = tx.run(
            "INSERT INTO applications (code, user_id, role_id, reason) "
            "VALUES (%s,%s,%s,%s)",
            (code, user["id"], role_id, reason),
        )

    return get_detail(app_id)


def mine():
    user = require_user()

    return fetch_one(
        f"{DETAIL_SELECT} WHERE user_id = %s",
        (user["id"],),
    )


def cancel_mine():
    user = require_user()

    row = fetch_one(
        "SELECT id, status FROM applications WHERE user_id = %s",
        (user["id"],),
    )

    if row is None:
        raise ApiError(404, "Anda belum punya pendaftaran.")

    if row["status"] != "pending":
        raise ApiError(
            409,
            "Pendaftaran yang sudah ditinjau panitia tidak bisa dibatalkan.",
        )

    with transaction() as tx:
        tx.run(
            "DELETE FROM applications WHERE id = %s",
            (row["id"],),
        )


# ---------------- khusus organizer ----------------

def admin_list(args):
    where = []
    params = []

    if str(args.get("event_id", "")).isdigit():
        where.append("event_id = %s")
        params.append(int(args["event_id"]))

    if args.get("status") in ("pending", "accepted", "rejected"):
        where.append("status = %s")
        params.append(args["status"])

    q = (args.get("q") or "").strip()

    if q:
        like = like_pattern(q)
        where.append(
            "(full_name LIKE %s OR nim LIKE %s "
            "OR username LIKE %s OR code LIKE %s)"
        )
        params += [like] * 4

    sql = (
        DETAIL_SELECT
        + (" WHERE " + " AND ".join(where) if where else "")
        + " ORDER BY created_at DESC, id DESC"
    )

    return fetch_all(sql, params)


def admin_set_status(app_id, data):
    f = Fields(data)
    status = f.enum(
        "status",
        "Status",
        ("pending", "accepted", "rejected"),
    )
    f.done()

    me = require_user()

    with transaction() as tx:

        row = tx.one(
            "SELECT a.id, a.code, a.status, "
            "d.id AS division_id, d.name AS division_name, d.slots "
            "FROM applications a "
            "JOIN committee_roles r ON r.id = a.role_id "
            "JOIN committee_divisions d ON d.id = r.division_id "
            "WHERE a.id = %s FOR UPDATE",
            (app_id,),
        )

        if row is None:
            raise ApiError(404, "Pendaftaran tidak ditemukan.")

        if (
            status == "accepted"
            and row["status"] != "accepted"
            and row["slots"] is not None
        ):
            count_row = tx.one(
                "SELECT COUNT(*) AS n "
                "FROM applications a "
                "JOIN committee_roles r ON r.id = a.role_id "
                "WHERE r.division_id = %s AND a.status = 'accepted'",
                (row["division_id"],),
            )

            if count_row is None:
                raise ApiError(500, "Gagal memeriksa kuota divisi.")

            taken = count_row["n"]

            if taken >= row["slots"]:
                raise ApiError(
                    409,
                    f"Kuota divisi '{row['division_name']}' "
                    f"sudah penuh ({row['slots']} orang).",
                )

        if status == "pending":
            tx.run(
                "UPDATE applications SET status='pending', "
                "reviewed_by=NULL, reviewed_at=NULL WHERE id=%s",
                (app_id,),
            )
        else:
            tx.run(
                "UPDATE applications SET status=%s, "
                "reviewed_by=%s, reviewed_at=NOW() WHERE id=%s",
                (status, me["id"], app_id),
            )

        log_activity(
            tx,
            f"application.{status}",
            "application",
            app_id,
            f"Pendaftaran {row['code']} menjadi {status}",
        )

    return get_detail(app_id)


def admin_delete(app_id):
    row = fetch_one(
        "SELECT id, code FROM applications WHERE id = %s",
        (app_id,),
    )

    if row is None:
        raise ApiError(404, "Pendaftaran tidak ditemukan.")

    with transaction() as tx:
        tx.run(
            "DELETE FROM applications WHERE id = %s",
            (app_id,),
        )

        log_activity(
            tx,
            "application.delete",
            "application",
            app_id,
            f"Menghapus pendaftaran {row['code']}",
        )
