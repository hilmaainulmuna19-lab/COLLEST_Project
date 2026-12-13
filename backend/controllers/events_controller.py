"""Event + struktur kepanitiaan (divisi -> peran -> benefit)."""
from database import fetch_all, fetch_one, in_clause, transaction
from errors import ApiError
from security import current_user, log_activity
from serialization import hhmm
from validation import Fields, like_pattern, to_time

EVENT_COLS = """
  e.id, e.title, e.category_id, c.name AS category, c.display_name AS category_display,
  e.organizer_name, e.location, e.starts_on, e.start_time, e.end_time,
  e.registration_deadline, e.status, e.description,
  (e.status = 'published' AND e.registration_deadline >= CURDATE()) AS is_open,
  e.created_at, e.updated_at
"""
EVENT_FROM = "FROM events e JOIN event_categories c ON c.id = e.category_id"


# ----------------------------------------------------------------- membaca
def _format(row):
    row["start_time"] = hhmm(row["start_time"])
    row["end_time"] = hhmm(row["end_time"])
    row["is_open"] = bool(row["is_open"])
    return row


def _attach_tree(events, with_counts):
    if not events:
        return events
    ids = [e["id"] for e in events]
    ph = in_clause(ids)
    divs = fetch_all(
        f"SELECT id, event_id, name, description, slots, sort_order FROM committee_divisions "
        f"WHERE event_id IN ({ph}) ORDER BY event_id, sort_order, id", ids)
    roles = fetch_all(
        f"SELECT r.id, r.division_id, r.name FROM committee_roles r "
        f"JOIN committee_divisions d ON d.id = r.division_id WHERE d.event_id IN ({ph}) ORDER BY r.id", ids)
    bens = fetch_all(
        f"SELECT b.role_id, b.benefit_text FROM role_benefits b JOIN committee_roles r ON r.id = b.role_id "
        f"JOIN committee_divisions d ON d.id = r.division_id WHERE d.event_id IN ({ph}) "
        f"ORDER BY b.role_id, b.sort_order, b.id", ids)
    accepted = fetch_all(
        f"SELECT r.division_id, COUNT(*) AS n FROM applications a JOIN committee_roles r ON r.id = a.role_id "
        f"JOIN committee_divisions d ON d.id = r.division_id "
        f"WHERE a.status = 'accepted' AND d.event_id IN ({ph}) GROUP BY r.division_id", ids)
    accepted_by_div = {a["division_id"]: a["n"] for a in accepted}

    benefits_by_role = {}
    for b in bens:
        benefits_by_role.setdefault(b["role_id"], []).append(b["benefit_text"])
    roles_by_div = {}
    for r in roles:
        roles_by_div.setdefault(r["division_id"], []).append(
            {"id": r["id"], "name": r["name"], "benefits": benefits_by_role.get(r["id"], [])})
    divs_by_event = {}
    for d in divs:
        divs_by_event.setdefault(d["event_id"], []).append({
            "id": d["id"], "name": d["name"], "description": d["description"], "slots": d["slots"],
            "accepted_count": accepted_by_div.get(d["id"], 0), "roles": roles_by_div.get(d["id"], [])})

    counts = {}
    if with_counts:
        rows = fetch_all(
            f"SELECT d.event_id, COUNT(*) AS n FROM applications a JOIN committee_roles r ON r.id = a.role_id "
            f"JOIN committee_divisions d ON d.id = r.division_id WHERE d.event_id IN ({ph}) GROUP BY d.event_id", ids)
        counts = {r["event_id"]: r["n"] for r in rows}

    for e in events:
        e["divisions"] = divs_by_event.get(e["id"], [])
        if with_counts:
            e["total_applications"] = counts.get(e["id"], 0)
    return events


def _is_organizer():
    u = current_user()
    return bool(u and u["role"] == "organizer")


def list_events(args):
    where, params = [], []
    q = (args.get("q") or "").strip()
    if q:
        like = like_pattern(q)
        where.append("(e.title LIKE %s OR e.location LIKE %s OR e.organizer_name LIKE %s OR c.name LIKE %s OR c.display_name LIKE %s)")
        params += [like] * 5
    cat = (args.get("category") or "").strip()
    if cat and cat.lower() != "semua":
        if cat.isdigit():
            where.append("e.category_id = %s"); params.append(int(cat))
        else:
            where.append("c.name = %s"); params.append(cat)
    if args.get("open") in ("1", "true"):
        where.append("e.status = 'published' AND e.registration_deadline >= CURDATE()")
    sql = f"SELECT {EVENT_COLS} {EVENT_FROM}" + (" WHERE " + " AND ".join(where) if where else "") \
          + " ORDER BY e.starts_on, e.id"
    events = [_format(r) for r in fetch_all(sql, params)]
    return _attach_tree(events, with_counts=_is_organizer())


def get_event(eid):
    row = fetch_one(f"SELECT {EVENT_COLS} {EVENT_FROM} WHERE e.id = %s", (eid,))
    if not row:
        raise ApiError(404, "Event tidak ditemukan.")
    return _attach_tree([_format(row)], with_counts=_is_organizer())[0]


# ----------------------------------------------------------------- validasi
def _validate(data):
    f = Fields(data)
    title = f.text("title", "Judul event", 150)
    organizer = f.text("organizer_name", "Penyelenggara", 100)
    location = f.text("location", "Lokasi", 200)
    starts_on = f.date("starts_on", "Tanggal pelaksanaan")
    deadline = f.date("registration_deadline", "Deadline pendaftaran")
    start_time = f.time("start_time", "Jam mulai", required=False)
    end_time = f.time("end_time", "Jam selesai", required=False)
    status = f.enum("status", "Status", ("published", "closed"), required=False, default="published")
    description = f.text("description", "Deskripsi", 5000, required=False)
    if starts_on and deadline and deadline > starts_on:
        f._fail("registration_deadline", "Deadline pendaftaran tidak boleh setelah tanggal pelaksanaan.")
    if start_time and end_time and end_time <= start_time:
        f._fail("end_time", "Jam selesai harus setelah jam mulai.")

    category_id = None
    raw_cat = data.get("category_id")
    if raw_cat not in (None, ""):
        row = fetch_one("SELECT id FROM event_categories WHERE id = %s", (raw_cat,)) if str(raw_cat).isdigit() else None
        category_id = row["id"] if row else f._fail("category_id", "Kategori tidak ditemukan.")
    elif data.get("category"):
        row = fetch_one("SELECT id FROM event_categories WHERE name = %s", (str(data["category"]).strip(),))
        category_id = row["id"] if row else f._fail("category", "Kategori tidak ditemukan.")
    else:
        f._fail("category_id", "Kategori wajib dipilih.")

    divisions = _validate_divisions(f, data.get("divisions"))
    f.done()
    return {"title": title, "organizer_name": organizer, "location": location, "starts_on": starts_on,
            "registration_deadline": deadline, "start_time": start_time, "end_time": end_time,
            "status": status, "description": description, "category_id": category_id, "divisions": divisions}


def _validate_divisions(f, raw):
    if not isinstance(raw, list) or not raw:
        f._fail("divisions", "Isi minimal satu divisi.")
        return []
    out, names = [], set()
    for i, d in enumerate(raw):
        if not isinstance(d, dict):
            f._fail(f"divisions[{i}]", "Divisi tidak valid.")
            continue
        sub = Fields(d)
        name = sub.text("name", "Nama divisi", 100)
        desc = sub.text("description", "Deskripsi divisi", 300, required=False)
        slots = sub.integer("slots", "Kuota", minimum=1, maximum=10000, required=False)
        did = sub.integer("id", "ID divisi", minimum=1, required=False)
        if name:
            if name.lower() in names:
                sub._fail("name", f"Nama divisi '{name}' dipakai dua kali.")
            names.add(name.lower())
        roles = _validate_roles(sub, d.get("roles"))
        f.merge(sub, f"divisions[{i}]")
        out.append({"id": did, "name": name, "description": desc, "slots": slots, "roles": roles})
    return out


def _validate_roles(sub, raw):
    if not isinstance(raw, list) or not raw:
        sub._fail("roles", "Setiap divisi minimal punya satu peran.")
        return []
    out, names = [], set()
    for j, r in enumerate(raw):
        if isinstance(r, str):
            r = {"name": r}
        if not isinstance(r, dict):
            sub._fail(f"roles[{j}]", "Peran tidak valid.")
            continue
        rf = Fields(r)
        name = rf.text("name", "Nama peran", 80)
        rid = rf.integer("id", "ID peran", minimum=1, required=False)
        benefits = []
        for b in (r.get("benefits") or []):
            if not isinstance(b, str):
                rf._fail("benefits", "Benefit harus berupa teks.")
            elif b.strip():
                if len(b.strip()) > 120:
                    rf._fail("benefits", "Benefit maksimal 120 karakter.")
                benefits.append(b.strip())
        if name:
            if name.lower() in names:
                rf._fail("name", f"Peran '{name}' dipakai dua kali dalam divisi yang sama.")
            names.add(name.lower())
        sub.merge(rf, f"roles[{j}]")
        out.append({"id": rid, "name": name, "benefits": benefits})
    return out


# ----------------------------------------------------------------- menulis
def _count_applications(tx, role_ids):
    if not role_ids:
        return None
    ph = in_clause(role_ids)
    return tx.one(
        f"SELECT r.name AS role_name, d.name AS division_name, COUNT(*) AS n FROM applications a "
        f"JOIN committee_roles r ON r.id = a.role_id JOIN committee_divisions d ON d.id = r.division_id "
        f"WHERE a.role_id IN ({ph}) GROUP BY r.id, d.id ORDER BY n DESC LIMIT 1", role_ids)


def _sync_roles(tx, division_id, division_name, roles):
    existing = {r["id"]: r for r in tx.all("SELECT id, name FROM committee_roles WHERE division_id = %s", (division_id,))}
    incoming_ids = {r["id"] for r in roles if r["id"]}
    if incoming_ids - set(existing):
        raise ApiError(422, f"Ada peran yang bukan milik divisi '{division_name}'.")
    removed = list(set(existing) - incoming_ids)
    blocked = _count_applications(tx, removed)
    if blocked:
        raise ApiError(409, f"Peran '{blocked['role_name']}' di divisi '{blocked['division_name']}' sudah punya "
                            f"{blocked['n']} pendaftar, jadi tidak bisa dihapus.")
    for rid in removed:
        tx.run("DELETE FROM committee_roles WHERE id = %s", (rid,))
    for r in roles:
        if r["id"]:
            tx.run("UPDATE committee_roles SET name = %s WHERE id = %s", (r["name"], r["id"]))
            rid = r["id"]
            tx.run("DELETE FROM role_benefits WHERE role_id = %s", (rid,))
        else:
            rid = tx.run("INSERT INTO committee_roles (division_id, name) VALUES (%s, %s)", (division_id, r["name"]))
        for k, text in enumerate(r["benefits"], start=1):
            tx.run("INSERT INTO role_benefits (role_id, benefit_text, sort_order) VALUES (%s,%s,%s)", (rid, text, k))


def _sync_divisions(tx, event_id, divisions):
    existing = {d["id"]: d for d in tx.all("SELECT id, name FROM committee_divisions WHERE event_id = %s", (event_id,))}
    incoming_ids = {d["id"] for d in divisions if d["id"]}
    if incoming_ids - set(existing):
        raise ApiError(422, "Ada divisi yang bukan milik event ini.")
    removed = list(set(existing) - incoming_ids)
    if removed:
        role_ids = [r["id"] for r in tx.all(
            f"SELECT id FROM committee_roles WHERE division_id IN ({in_clause(removed)})", removed)]
        blocked = _count_applications(tx, role_ids)
        if blocked:
            raise ApiError(409, f"Divisi '{blocked['division_name']}' sudah punya {blocked['n']} pendaftar, "
                                f"jadi tidak bisa dihapus.")
        for did in removed:
            tx.run("DELETE FROM committee_divisions WHERE id = %s", (did,))
    for order, d in enumerate(divisions, start=1):
        if d["id"]:
            tx.run("UPDATE committee_divisions SET name=%s, description=%s, slots=%s, sort_order=%s WHERE id=%s",
                   (d["name"], d["description"], d["slots"], order, d["id"]))
            did = d["id"]
        else:
            did = tx.run("INSERT INTO committee_divisions (event_id, name, description, slots, sort_order) "
                         "VALUES (%s,%s,%s,%s,%s)", (event_id, d["name"], d["description"], d["slots"], order))
        _sync_roles(tx, did, d["name"], d["roles"])


def create_event(data):
    v = _validate(data)
    user = current_user()
    with transaction() as tx:
        eid = tx.run(
            "INSERT INTO events (category_id, created_by, title, organizer_name, location, starts_on, start_time, "
            "end_time, registration_deadline, status, description) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
            (v["category_id"], user["id"], v["title"], v["organizer_name"], v["location"], v["starts_on"],
             v["start_time"], v["end_time"], v["registration_deadline"], v["status"], v["description"]))
        _sync_divisions(tx, eid, v["divisions"])
        log_activity(tx, "event.create", "event", eid, f"Menambahkan event {v['title']}")
    return get_event(eid)


def update_event(eid, data):
    if not fetch_one("SELECT id FROM events WHERE id = %s", (eid,)):
        raise ApiError(404, "Event tidak ditemukan.")
    v = _validate(data)
    with transaction() as tx:
        tx.run(
            "UPDATE events SET category_id=%s, title=%s, organizer_name=%s, location=%s, starts_on=%s, start_time=%s, "
            "end_time=%s, registration_deadline=%s, status=%s, description=%s WHERE id=%s",
            (v["category_id"], v["title"], v["organizer_name"], v["location"], v["starts_on"], v["start_time"],
             v["end_time"], v["registration_deadline"], v["status"], v["description"], eid))
        _sync_divisions(tx, eid, v["divisions"])
        log_activity(tx, "event.update", "event", eid, f"Mengubah event {v['title']}")
    return get_event(eid)


def set_status(eid, data):
    f = Fields(data)
    status = f.enum("status", "Status", ("published", "closed"))
    f.done()
    ev = fetch_one("SELECT id, title FROM events WHERE id = %s", (eid,))
    if not ev:
        raise ApiError(404, "Event tidak ditemukan.")
    with transaction() as tx:
        tx.run("UPDATE events SET status = %s WHERE id = %s", (status, eid))
        log_activity(tx, "event.status", "event", eid, f"Status event {ev['title']} menjadi {status}")
    return get_event(eid)


def delete_event(eid):
    ev = fetch_one("SELECT id, title FROM events WHERE id = %s", (eid,))
    if not ev:
        raise ApiError(404, "Event tidak ditemukan.")
    n = fetch_one(
        "SELECT COUNT(*) AS n FROM applications a JOIN committee_roles r ON r.id = a.role_id "
        "JOIN committee_divisions d ON d.id = r.division_id WHERE d.event_id = %s", (eid,))["n"]
    if n:
        raise ApiError(409, f"Event ini sudah punya {n} pendaftar sehingga tidak bisa dihapus. "
                            f"Tutup pendaftarannya dengan mengubah status menjadi 'closed'.")
    with transaction() as tx:
        tx.run("DELETE FROM events WHERE id = %s", (eid,))
        log_activity(tx, "event.delete", "event", eid, f"Menghapus event {ev['title']}")
