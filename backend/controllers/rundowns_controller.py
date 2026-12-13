"""Rundown acara: satu rundown berisi banyak sesi berurutan berdasarkan jam mulai."""
from database import fetch_all, fetch_one, in_clause, transaction
from errors import ApiError
from security import current_user
from serialization import hhmm, minutes_to_hhmm
from validation import Fields, time_to_minutes

MAX_SESSIONS = 200


def _format(rundown, sessions):
    out = {
        "id": rundown["id"], "user_id": rundown["user_id"], "event_id": rundown["event_id"],
        "event_title": rundown.get("event_title"), "title": rundown["title"],
        "start_time": hhmm(rundown["start_time"]), "updated_at": rundown["updated_at"], "sessions": [],
    }
    total = 0
    for s in sessions:
        start = hhmm(s["start_time"])
        h, m = start.split(":")
        out["sessions"].append({
            "id": s["id"], "title": s["title"], "start_time": start, "duration_minutes": s["duration_minutes"],
            "end_time": minutes_to_hhmm(int(h) * 60 + int(m) + s["duration_minutes"]), "pic": s["pic"]})
        total += s["duration_minutes"]
    out["total_minutes"] = total
    out["end_time"] = out["sessions"][-1]["end_time"] if out["sessions"] else out["start_time"]
    return out


def _load(where, params):
    rows = fetch_all(
        "SELECT r.id, r.user_id, r.event_id, e.title AS event_title, r.title, r.start_time, r.updated_at "
        f"FROM rundowns r LEFT JOIN events e ON e.id = r.event_id WHERE {where} ORDER BY r.updated_at DESC, r.id DESC", params)
    if not rows:
        return []
    ids = [r["id"] for r in rows]
    sessions = fetch_all(
        f"SELECT id, rundown_id, title, start_time, duration_minutes, pic FROM rundown_sessions "
        f"WHERE rundown_id IN ({in_clause(ids)}) ORDER BY rundown_id, start_time, id", ids)
    by = {}
    for s in sessions:
        by.setdefault(s["rundown_id"], []).append(s)
    return [_format(r, by.get(r["id"], [])) for r in rows]


def _owned(rid):
    user = current_user()
    found = _load("r.id = %s", (rid,))
    # bukan milik sendiri -> 404 (tidak membocorkan rundown orang lain)
    if not found or found[0]["user_id"] != user["id"]:
        raise ApiError(404, "Rundown tidak ditemukan.")
    return found[0]


def list_mine():
    return _load("r.user_id = %s", (current_user()["id"],))


def current():
    rows = _load("r.user_id = %s", (current_user()["id"],))
    return rows[0] if rows else None


def get(rid):
    return _owned(rid)


def _validate(data):
    f = Fields(data)
    title = f.text("title", "Judul rundown", 150, required=False) or "Rundown Acara"
    start = f.time("start_time", "Jam mulai acara")
    event_id = f.integer("event_id", "Event", minimum=1, required=False)
    if event_id and not fetch_one("SELECT id FROM events WHERE id = %s", (event_id,)):
        f._fail("event_id", "Event tidak ditemukan.")

    sessions = []
    raw = data.get("sessions")
    if not isinstance(raw, list):
        f._fail("sessions", "Daftar sesi harus berupa array.")
    elif len(raw) > MAX_SESSIONS:
        f._fail("sessions", f"Maksimal {MAX_SESSIONS} sesi.")
    else:
        for i, s in enumerate(raw):
            if not isinstance(s, dict):
                f._fail(f"sessions[{i}]", "Sesi tidak valid.")
                continue
            sf = Fields(s)
            item = {
                "title": sf.text("title", "Nama aktivitas", 150),
                "start_time": sf.time("start_time", "Jam mulai sesi"),
                "duration_minutes": sf.integer("duration_minutes", "Durasi", minimum=1, maximum=1440),
                "pic": sf.text("pic", "PIC", 100, required=False),
            }
            f.merge(sf, f"sessions[{i}]")
            sessions.append(item)
    f.done()
    sessions.sort(key=lambda s: time_to_minutes(s["start_time"]))  # urutan rundown = urutan jam mulai
    return {"title": title, "start_time": start, "event_id": event_id, "sessions": sessions}


def _write_sessions(tx, rid, sessions):
    tx.run("DELETE FROM rundown_sessions WHERE rundown_id = %s", (rid,))
    for s in sessions:
        tx.run("INSERT INTO rundown_sessions (rundown_id, title, start_time, duration_minutes, pic) VALUES (%s,%s,%s,%s,%s)",
               (rid, s["title"], s["start_time"], s["duration_minutes"], s["pic"]))


def create(data):
    v = _validate(data)
    with transaction() as tx:
        rid = tx.run("INSERT INTO rundowns (user_id, event_id, title, start_time) VALUES (%s,%s,%s,%s)",
                     (current_user()["id"], v["event_id"], v["title"], v["start_time"]))
        _write_sessions(tx, rid, v["sessions"])
    return _owned(rid)


def update(rid, data):
    _owned(rid)
    v = _validate(data)
    with transaction() as tx:
        # updated_at disentuh eksplisit supaya /rundowns/current tetap menunjuk rundown terakhir diubah
        tx.run("UPDATE rundowns SET event_id=%s, title=%s, start_time=%s, updated_at=CURRENT_TIMESTAMP WHERE id=%s",
               (v["event_id"], v["title"], v["start_time"], rid))
        _write_sessions(tx, rid, v["sessions"])
    return _owned(rid)


def delete(rid):
    _owned(rid)
    with transaction() as tx:
        tx.run("DELETE FROM rundowns WHERE id = %s", (rid,))


def admin_list(args):
    where, params = "1=1", []
    if str(args.get("event_id", "")).isdigit():
        where, params = "r.event_id = %s", (int(args["event_id"]),)
    return _load(where, params)
