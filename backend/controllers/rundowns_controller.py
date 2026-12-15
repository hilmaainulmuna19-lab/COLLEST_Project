
"""Rundown acara: satu rundown berisi banyak sesi berurutan berdasarkan jam mulai."""

from database import fetch_all, fetch_one, transaction
from errors import ApiError
from security import require_user
from serialization import hhmm, minutes_to_hhmm
from validation import Fields, time_to_minutes


MAX_SESSIONS = 200


def _in_clause(values):
    """Membuat placeholder SQL IN sesuai jumlah nilai."""
    if not values:
        raise ValueError("IN clause tidak boleh menggunakan daftar kosong.")

    return ", ".join(["%s"] * len(values))


def _format(rundown, sessions):
    rundown_start = hhmm(rundown["start_time"])

    if rundown_start is None:
        raise ApiError(500, "Jam mulai rundown tidak valid.")

    out = {
        "id": rundown["id"],
        "user_id": rundown["user_id"],
        "event_id": rundown["event_id"],
        "event_title": rundown.get("event_title"),
        "title": rundown["title"],
        "start_time": rundown_start,
        "updated_at": rundown["updated_at"],
        "sessions": [],
    }

    total = 0

    for session in sessions:
        start = hhmm(session["start_time"])

        if start is None:
            raise ApiError(500, "Jam mulai sesi rundown tidak valid.")

        hour_minute = start.split(":")

        if len(hour_minute) != 2:
            raise ApiError(500, "Format jam sesi rundown tidak valid.")

        hour, minute = hour_minute

        duration = session["duration_minutes"]

        if duration is None:
            raise ApiError(500, "Durasi sesi rundown tidak valid.")

        end_time = minutes_to_hhmm(
            int(hour) * 60 + int(minute) + int(duration)
        )

        out["sessions"].append({
            "id": session["id"],
            "title": session["title"],
            "start_time": start,
            "duration_minutes": duration,
            "end_time": end_time,
            "pic": session["pic"],
        })

        total += int(duration)

    out["total_minutes"] = total

    if out["sessions"]:
        out["end_time"] = out["sessions"][-1]["end_time"]
    else:
        out["end_time"] = out["start_time"]

    return out


def _load(where, params):
    rows = fetch_all(
        "SELECT r.id, r.user_id, r.event_id, "
        "e.title AS event_title, r.title, r.start_time, r.updated_at "
        "FROM rundowns r "
        "LEFT JOIN events e ON e.id = r.event_id "
        f"WHERE {where} "
        "ORDER BY r.updated_at DESC, r.id DESC",
        params,
    )

    if not rows:
        return []

    ids = [row["id"] for row in rows]

    sessions = fetch_all(
        "SELECT id, rundown_id, title, start_time, "
        "duration_minutes, pic "
        "FROM rundown_sessions "
        f"WHERE rundown_id IN ({_in_clause(ids)}) "
        "ORDER BY rundown_id, start_time, id",
        ids,
    )

    sessions_by_rundown = {}

    for session in sessions:
        sessions_by_rundown.setdefault(
            session["rundown_id"], []
        ).append(session)

    return [
        _format(
            row,
            sessions_by_rundown.get(row["id"], []),
        )
        for row in rows
    ]


def _owned(rid):
    user = require_user()

    found = _load(
        "r.id = %s",
        (rid,),
    )

    # Rundown milik pengguna lain tidak ditampilkan.
    if not found or found[0]["user_id"] != user["id"]:
        raise ApiError(
            404,
            "Rundown tidak ditemukan.",
        )

    return found[0]


def list_mine():
    user = require_user()

    return _load(
        "r.user_id = %s",
        (user["id"],),
    )


def current():
    user = require_user()

    rows = _load(
        "r.user_id = %s",
        (user["id"],),
    )

    if not rows:
        return None

    return rows[0]


def get(rid):
    return _owned(rid)


def _validate(data):
    f = Fields(data)

    title = (
        f.text(
            "title",
            "Judul rundown",
            150,
            required=False,
        )
        or "Rundown Acara"
    )

    start = f.time(
        "start_time",
        "Jam mulai acara",
    )

    event_id = f.integer(
        "event_id",
        "Event",
        minimum=1,
        required=False,
    )

    if event_id is not None:
        event = fetch_one(
            "SELECT id FROM events WHERE id = %s",
            (event_id,),
        )

        if event is None:
            f._fail(
                "event_id",
                "Event tidak ditemukan.",
            )

    sessions = []
    raw = data.get("sessions")

    if not isinstance(raw, list):
        f._fail(
            "sessions",
            "Daftar sesi harus berupa array.",
        )

    elif len(raw) > MAX_SESSIONS:
        f._fail(
            "sessions",
            f"Maksimal {MAX_SESSIONS} sesi.",
        )

    else:
        for i, session in enumerate(raw):
            if not isinstance(session, dict):
                f._fail(
                    f"sessions[{i}]",
                    "Sesi tidak valid.",
                )
                continue

            sf = Fields(session)

            item = {
                "title": sf.text(
                    "title",
                    "Nama aktivitas",
                    150,
                ),
                "start_time": sf.time(
                    "start_time",
                    "Jam mulai sesi",
                ),
                "duration_minutes": sf.integer(
                    "duration_minutes",
                    "Durasi",
                    minimum=1,
                    maximum=1440,
                ),
                "pic": sf.text(
                    "pic",
                    "PIC",
                    100,
                    required=False,
                ),
            }

            f.merge(sf, f"sessions[{i}]")
            sessions.append(item)

    f.done()

    # Pastikan jam mulai acara tersedia.
    if start is None:
        raise ApiError(
            422,
            "Jam mulai acara wajib diisi.",
        )

    # Pastikan data wajib setiap sesi tersedia.
    for i, session in enumerate(sessions):
        if (
            session["title"] is None
            or session["start_time"] is None
            or session["duration_minutes"] is None
        ):
            raise ApiError(
                422,
                "Data sesi belum lengkap.",
                {f"sessions[{i}]": "Nama, jam mulai, dan durasi wajib diisi."},
            )

    # Urutkan sesi berdasarkan jam mulai.
    sessions.sort(
        key=lambda session: time_to_minutes(session["start_time"])
    )

    return {
        "title": title,
        "start_time": start,
        "event_id": event_id,
        "sessions": sessions,
    }


def _write_sessions(tx, rid, sessions):
    tx.run(
        "DELETE FROM rundown_sessions WHERE rundown_id = %s",
        (rid,),
    )

    for session in sessions:
        tx.run(
            "INSERT INTO rundown_sessions "
            "(rundown_id, title, start_time, duration_minutes, pic) "
            "VALUES (%s, %s, %s, %s, %s)",
            (
                rid,
                session["title"],
                session["start_time"],
                session["duration_minutes"],
                session["pic"],
            ),
        )


def create(data):
    user = require_user()
    values = _validate(data)

    with transaction() as tx:
        rundown_id = tx.run(
            "INSERT INTO rundowns "
            "(user_id, event_id, title, start_time) "
            "VALUES (%s, %s, %s, %s)",
            (
                user["id"],
                values["event_id"],
                values["title"],
                values["start_time"],
            ),
        )

        _write_sessions(
            tx,
            rundown_id,
            values["sessions"],
        )

    return _owned(rundown_id)


def update(rid, data):
    _owned(rid)

    values = _validate(data)

    with transaction() as tx:
        # Memperbarui updated_at agar rundown terakhir yang diubah
        # tetap menjadi rundown yang ditampilkan pada endpoint current.
        tx.run(
            "UPDATE rundowns "
            "SET event_id = %s, title = %s, start_time = %s, "
            "updated_at = CURRENT_TIMESTAMP "
            "WHERE id = %s",
            (
                values["event_id"],
                values["title"],
                values["start_time"],
                rid,
            ),
        )

        _write_sessions(
            tx,
            rid,
            values["sessions"],
        )

    return _owned(rid)


def delete(rid):
    _owned(rid)

    with transaction() as tx:
        tx.run(
            "DELETE FROM rundowns WHERE id = %s",
            (rid,),
        )


def admin_list(args):
    where = "1=1"
    params = []

    event_id = args.get("event_id")

    if str(event_id or "").isdigit():
        where = "r.event_id = %s"
        params = [int(event_id)]

    return _load(where, params)
