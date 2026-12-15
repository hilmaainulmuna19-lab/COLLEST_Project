
"""Event + struktur kepanitiaan (divisi -> peran -> benefit)."""

from database import fetch_all, fetch_one, transaction
from errors import ApiError
from security import require_user, log_activity
from serialization import hhmm
from validation import Fields, like_pattern


EVENT_COLS = """
    e.id, e.title, e.category_id, c.name AS category,
    c.display_name AS category_display,
    e.organizer_name, e.location, e.starts_on,
    e.start_time, e.end_time, e.registration_deadline,
    e.status, e.description,
    (e.status = 'published'
        AND e.registration_deadline >= CURDATE()) AS is_open,
    e.created_at, e.updated_at
"""

EVENT_FROM = """
    FROM events e
    JOIN event_categories c ON c.id = e.category_id
"""


# ==========================================================
# HELPER
# ==========================================================

def _in_clause(values):
    """Membuat placeholder SQL untuk klausa IN."""
    if not values:
        raise ValueError("Daftar nilai untuk IN tidak boleh kosong.")

    return ",".join(["%s"] * len(values))


# ==========================================================
# MEMBACA EVENT DAN STRUKTUR KEPANITIAAN
# ==========================================================

def _format(row):
    """Mengatur format waktu dan status event."""

    row["start_time"] = hhmm(row["start_time"])
    row["end_time"] = hhmm(row["end_time"])
    row["is_open"] = bool(row["is_open"])

    return row


def _attach_tree(events, with_counts):
    """Menggabungkan event dengan divisi, peran, benefit, dan jumlah pendaftar."""

    if not events:
        return events

    ids = [event["id"] for event in events]
    placeholders = _in_clause(ids)

    divs = fetch_all(
        f"""
        SELECT id, event_id, name, description, slots, sort_order
        FROM committee_divisions
        WHERE event_id IN ({placeholders})
        ORDER BY event_id, sort_order, id
        """,
        ids,
    )

    roles = fetch_all(
        f"""
        SELECT r.id, r.division_id, r.name
        FROM committee_roles r
        JOIN committee_divisions d ON d.id = r.division_id
        WHERE d.event_id IN ({placeholders})
        ORDER BY r.id
        """,
        ids,
    )

    benefits = fetch_all(
        f"""
        SELECT b.role_id, b.benefit_text
        FROM role_benefits b
        JOIN committee_roles r ON r.id = b.role_id
        JOIN committee_divisions d ON d.id = r.division_id
        WHERE d.event_id IN ({placeholders})
        ORDER BY b.role_id, b.sort_order, b.id
        """,
        ids,
    )

    accepted = fetch_all(
        f"""
        SELECT r.division_id, COUNT(*) AS n
        FROM applications a
        JOIN committee_roles r ON r.id = a.role_id
        JOIN committee_divisions d ON d.id = r.division_id
        WHERE a.status = 'accepted'
        AND d.event_id IN ({placeholders})
        GROUP BY r.division_id
        """,
        ids,
    )

    accepted_by_div = {
        row["division_id"]: row["n"]
        for row in accepted
    }

    benefits_by_role = {}

    for benefit in benefits:
        benefits_by_role.setdefault(
            benefit["role_id"], []
        ).append(benefit["benefit_text"])

    roles_by_div = {}

    for role in roles:
        roles_by_div.setdefault(
            role["division_id"], []
        ).append({
            "id": role["id"],
            "name": role["name"],
            "benefits": benefits_by_role.get(role["id"], []),
        })

    divs_by_event = {}

    for division in divs:
        divs_by_event.setdefault(
            division["event_id"], []
        ).append({
            "id": division["id"],
            "name": division["name"],
            "description": division["description"],
            "slots": division["slots"],
            "accepted_count": accepted_by_div.get(
                division["id"], 0
            ),
            "roles": roles_by_div.get(
                division["id"], []
            ),
        })

    counts = {}

    if with_counts:
        rows = fetch_all(
            f"""
            SELECT d.event_id, COUNT(*) AS n
            FROM applications a
            JOIN committee_roles r ON r.id = a.role_id
            JOIN committee_divisions d ON d.id = r.division_id
            WHERE d.event_id IN ({placeholders})
            GROUP BY d.event_id
            """,
            ids,
        )

        counts = {
            row["event_id"]: row["n"]
            for row in rows
        }

    for event in events:
        event["divisions"] = divs_by_event.get(
            event["id"], []
        )

        if with_counts:
            event["total_applications"] = counts.get(
                event["id"], 0
            )

    return events


def _is_organizer():
    """Memeriksa apakah pengguna yang login adalah organizer."""

    user = require_user()
    return user["role"] == "organizer"


def list_events(args):
    """Mengambil daftar event dengan filter pencarian."""

    where = []
    params = []

    q = (args.get("q") or "").strip()

    if q:
        like = like_pattern(q)

        where.append(
            "(e.title LIKE %s OR e.location LIKE %s "
            "OR e.organizer_name LIKE %s OR c.name LIKE %s "
            "OR c.display_name LIKE %s)"
        )

        params += [like] * 5

    category = (args.get("category") or "").strip()

    if category and category.lower() != "semua":
        if category.isdigit():
            where.append("e.category_id = %s")
            params.append(int(category))
        else:
            where.append("c.name = %s")
            params.append(category)

    if args.get("open") in ("1", "true"):
        where.append(
            "e.status = 'published' "
            "AND e.registration_deadline >= CURDATE()"
        )

    sql = (
        f"SELECT {EVENT_COLS} {EVENT_FROM}"
        + (" WHERE " + " AND ".join(where) if where else "")
        + " ORDER BY e.starts_on, e.id"
    )

    events = [
        _format(row)
        for row in fetch_all(sql, params)
    ]

    return _attach_tree(
        events,
        with_counts=_is_organizer(),
    )


def get_event(eid):
    """Mengambil detail satu event."""

    row = fetch_one(
        f"SELECT {EVENT_COLS} {EVENT_FROM} WHERE e.id = %s",
        (eid,),
    )

    if row is None:
        raise ApiError(404, "Event tidak ditemukan.")

    return _attach_tree(
        [_format(row)],
        with_counts=_is_organizer(),
    )[0]


# ==========================================================
# VALIDASI DATA EVENT
# ==========================================================

def _validate(data):
    """Memvalidasi data utama event dan struktur divisi."""

    f = Fields(data)

    title = f.text("title", "Judul event", 150)
    organizer = f.text("organizer_name", "Penyelenggara", 100)
    location = f.text("location", "Lokasi", 200)

    starts_on = f.date("starts_on", "Tanggal pelaksanaan")
    deadline = f.date(
        "registration_deadline",
        "Deadline pendaftaran",
    )

    start_time = f.time(
        "start_time",
        "Jam mulai",
        required=False,
    )

    end_time = f.time(
        "end_time",
        "Jam selesai",
        required=False,
    )

    status = f.enum(
        "status",
        "Status",
        ("published", "closed"),
        required=False,
        default="published",
    )

    description = f.text(
        "description",
        "Deskripsi",
        5000,
        required=False,
    )

    if starts_on and deadline and deadline > starts_on:
        f._fail(
            "registration_deadline",
            "Deadline pendaftaran tidak boleh setelah tanggal pelaksanaan.",
        )

    if start_time and end_time and end_time <= start_time:
        f._fail(
            "end_time",
            "Jam selesai harus setelah jam mulai.",
        )

    category_id = None
    raw_category = data.get("category_id")

    if raw_category not in (None, ""):
        if str(raw_category).isdigit():
            category = fetch_one(
                "SELECT id FROM event_categories WHERE id = %s",
                (raw_category,),
            )
        else:
            category = None

        if category is None:
            f._fail(
                "category_id",
                "Kategori tidak ditemukan.",
            )
        else:
            category_id = category["id"]

    elif data.get("category"):
        category = fetch_one(
            "SELECT id FROM event_categories WHERE name = %s",
            (str(data["category"]).strip(),),
        )

        if category is None:
            f._fail(
                "category",
                "Kategori tidak ditemukan.",
            )
        else:
            category_id = category["id"]

    else:
        f._fail(
            "category_id",
            "Kategori wajib dipilih.",
        )

    divisions = _validate_divisions(
        f,
        data.get("divisions"),
    )

    f.done()

    return {
        "title": title,
        "organizer_name": organizer,
        "location": location,
        "starts_on": starts_on,
        "registration_deadline": deadline,
        "start_time": start_time,
        "end_time": end_time,
        "status": status,
        "description": description,
        "category_id": category_id,
        "divisions": divisions,
    }


def _validate_divisions(f, raw):
    """Memvalidasi daftar divisi."""

    if not isinstance(raw, list) or not raw:
        f._fail(
            "divisions",
            "Isi minimal satu divisi.",
        )
        return []

    output = []
    names = set()

    for index, division in enumerate(raw):
        if not isinstance(division, dict):
            f._fail(
                f"divisions[{index}]",
                "Divisi tidak valid.",
            )
            continue

        sub = Fields(division)

        name = sub.text(
            "name",
            "Nama divisi",
            100,
        )

        description = sub.text(
            "description",
            "Deskripsi divisi",
            300,
            required=False,
        )

        slots = sub.integer(
            "slots",
            "Kuota",
            minimum=1,
            maximum=10000,
            required=False,
        )

        division_id = sub.integer(
            "id",
            "ID divisi",
            minimum=1,
            required=False,
        )

        if name:
            if name.lower() in names:
                sub._fail(
                    "name",
                    f"Nama divisi '{name}' dipakai dua kali.",
                )

            names.add(name.lower())

        roles = _validate_roles(
            sub,
            division.get("roles"),
        )

        f.merge(
            sub,
            f"divisions[{index}]",
        )

        output.append({
            "id": division_id,
            "name": name,
            "description": description,
            "slots": slots,
            "roles": roles,
        })

    return output


def _validate_roles(sub, raw):
    """Memvalidasi daftar peran dan benefit."""

    if not isinstance(raw, list) or not raw:
        sub._fail(
            "roles",
            "Setiap divisi minimal punya satu peran.",
        )
        return []

    output = []
    names = set()

    for index, role in enumerate(raw):
        if isinstance(role, str):
            role = {"name": role}

        if not isinstance(role, dict):
            sub._fail(
                f"roles[{index}]",
                "Peran tidak valid.",
            )
            continue

        rf = Fields(role)

        name = rf.text(
            "name",
            "Nama peran",
            80,
        )

        role_id = rf.integer(
            "id",
            "ID peran",
            minimum=1,
            required=False,
        )

        benefits = []
        raw_benefits = role.get("benefits")

        if raw_benefits is None:
            raw_benefits = []

        if not isinstance(raw_benefits, list):
            rf._fail(
                "benefits",
                "Daftar benefit tidak valid.",
            )
            raw_benefits = []

        for benefit in raw_benefits:
            if not isinstance(benefit, str):
                rf._fail(
                    "benefits",
                    "Benefit harus berupa teks.",
                )

            elif benefit.strip():
                cleaned = benefit.strip()

                if len(cleaned) > 120:
                    rf._fail(
                        "benefits",
                        "Benefit maksimal 120 karakter.",
                    )

                else:
                    benefits.append(cleaned)

        if name:
            if name.lower() in names:
                rf._fail(
                    "name",
                    f"Peran '{name}' dipakai dua kali dalam divisi yang sama.",
                )

            names.add(name.lower())

        sub.merge(
            rf,
            f"roles[{index}]",
        )

        output.append({
            "id": role_id,
            "name": name,
            "benefits": benefits,
        })

    return output


# ==========================================================
# SINKRONISASI DATA DIVISI DAN PERAN
# ==========================================================

def _count_applications(tx, role_ids):
    """Mengambil peran dengan jumlah pendaftar terbanyak."""

    if not role_ids:
        return None

    placeholders = _in_clause(role_ids)

    return tx.one(
        f"""
        SELECT
            r.name AS role_name,
            d.name AS division_name,
            COUNT(*) AS n
        FROM applications a
        JOIN committee_roles r ON r.id = a.role_id
        JOIN committee_divisions d ON d.id = r.division_id
        WHERE a.role_id IN ({placeholders})
        GROUP BY r.id, d.id
        ORDER BY n DESC
        LIMIT 1
        """,
        role_ids,
    )


def _sync_roles(tx, division_id, division_name, roles):
    """Memperbarui peran dan benefit dalam satu divisi."""

    existing = {
        role["id"]: role
        for role in tx.all(
            "SELECT id, name FROM committee_roles "
            "WHERE division_id = %s",
            (division_id,),
        )
    }

    incoming_ids = {
        role["id"]
        for role in roles
        if role["id"] is not None
    }

    if incoming_ids - set(existing):
        raise ApiError(
            422,
            f"Ada peran yang bukan milik divisi '{division_name}'.",
        )

    removed = list(set(existing) - incoming_ids)

    blocked = _count_applications(
        tx,
        removed,
    )

    if blocked is not None:
        raise ApiError(
            409,
            f"Peran '{blocked['role_name']}' di divisi "
            f"'{blocked['division_name']}' sudah punya "
            f"{blocked['n']} pendaftar, jadi tidak bisa dihapus.",
        )

    for role_id in removed:
        tx.run(
            "DELETE FROM committee_roles WHERE id = %s",
            (role_id,),
        )

    for role in roles:
        if role["id"] is not None:
            role_id = role["id"]

            tx.run(
                "UPDATE committee_roles SET name = %s WHERE id = %s",
                (role["name"], role_id),
            )

            tx.run(
                "DELETE FROM role_benefits WHERE role_id = %s",
                (role_id,),
            )

        else:
            role_id = tx.run(
                "INSERT INTO committee_roles (division_id, name) "
                "VALUES (%s, %s)",
                (division_id, role["name"]),
            )

        for order, benefit_text in enumerate(
            role["benefits"],
            start=1,
        ):
            tx.run(
                "INSERT INTO role_benefits "
                "(role_id, benefit_text, sort_order) "
                "VALUES (%s,%s,%s)",
                (role_id, benefit_text, order),
            )


def _sync_divisions(tx, event_id, divisions):
    """Memperbarui seluruh divisi dan peran dalam event."""

    existing = {
        division["id"]: division
        for division in tx.all(
            "SELECT id, name FROM committee_divisions "
            "WHERE event_id = %s",
            (event_id,),
        )
    }

    incoming_ids = {
        division["id"]
        for division in divisions
        if division["id"] is not None
    }

    if incoming_ids - set(existing):
        raise ApiError(
            422,
            "Ada divisi yang bukan milik event ini.",
        )

    removed = list(set(existing) - incoming_ids)

    if removed:
        placeholders = _in_clause(removed)

        role_rows = tx.all(
            f"SELECT id FROM committee_roles "
            f"WHERE division_id IN ({placeholders})",
            removed,
        )

        role_ids = [
            row["id"]
            for row in role_rows
        ]

        blocked = _count_applications(
            tx,
            role_ids,
        )

        if blocked is not None:
            raise ApiError(
                409,
                f"Divisi '{blocked['division_name']}' sudah punya "
                f"{blocked['n']} pendaftar, jadi tidak bisa dihapus.",
            )

        for division_id in removed:
            tx.run(
                "DELETE FROM committee_divisions WHERE id = %s",
                (division_id,),
            )

    for order, division in enumerate(
        divisions,
        start=1,
    ):
        if division["id"] is not None:
            division_id = division["id"]

            tx.run(
                "UPDATE committee_divisions "
                "SET name=%s, description=%s, slots=%s, sort_order=%s "
                "WHERE id=%s",
                (
                    division["name"],
                    division["description"],
                    division["slots"],
                    order,
                    division_id,
                ),
            )

        else:
            division_id = tx.run(
                "INSERT INTO committee_divisions "
                "(event_id, name, description, slots, sort_order) "
                "VALUES (%s,%s,%s,%s,%s)",
                (
                    event_id,
                    division["name"],
                    division["description"],
                    division["slots"],
                    order,
                ),
            )

        _sync_roles(
            tx,
            division_id,
            division["name"],
            division["roles"],
        )


# ==========================================================
# CREATE EVENT
# ==========================================================

def create_event(data):
    """Membuat event baru beserta divisi dan perannya."""

    user = require_user()
    values = _validate(data)

    with transaction() as tx:
        event_id = tx.run(
            "INSERT INTO events "
            "(category_id, created_by, title, organizer_name, location, "
            "starts_on, start_time, end_time, registration_deadline, "
            "status, description) "
            "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
            (
                values["category_id"],
                user["id"],
                values["title"],
                values["organizer_name"],
                values["location"],
                values["starts_on"],
                values["start_time"],
                values["end_time"],
                values["registration_deadline"],
                values["status"],
                values["description"],
            ),
        )

        _sync_divisions(
            tx,
            event_id,
            values["divisions"],
        )

        log_activity(
            tx,
            "event.create",
            "event",
            event_id,
            f"Menambahkan event {values['title']}",
        )

    return get_event(event_id)


# ==========================================================
# UPDATE EVENT
# ==========================================================

def update_event(eid, data):
    """Memperbarui event dan struktur kepanitiaannya."""

    existing = fetch_one(
        "SELECT id FROM events WHERE id = %s",
        (eid,),
    )

    if existing is None:
        raise ApiError(
            404,
            "Event tidak ditemukan.",
        )

    values = _validate(data)

    with transaction() as tx:
        tx.run(
            "UPDATE events SET "
            "category_id=%s, title=%s, organizer_name=%s, "
            "location=%s, starts_on=%s, start_time=%s, "
            "end_time=%s, registration_deadline=%s, "
            "status=%s, description=%s "
            "WHERE id=%s",
            (
                values["category_id"],
                values["title"],
                values["organizer_name"],
                values["location"],
                values["starts_on"],
                values["start_time"],
                values["end_time"],
                values["registration_deadline"],
                values["status"],
                values["description"],
                eid,
            ),
        )

        _sync_divisions(
            tx,
            eid,
            values["divisions"],
        )

        log_activity(
            tx,
            "event.update",
            "event",
            eid,
            f"Mengubah event {values['title']}",
        )

    return get_event(eid)


# ==========================================================
# MENGUBAH STATUS EVENT
# ==========================================================

def set_status(eid, data):
    """Mengubah status publikasi event."""

    f = Fields(data)

    status = f.enum(
        "status",
        "Status",
        ("published", "closed"),
    )

    f.done()

    event = fetch_one(
        "SELECT id, title FROM events WHERE id = %s",
        (eid,),
    )

    if event is None:
        raise ApiError(
            404,
            "Event tidak ditemukan.",
        )

    with transaction() as tx:
        tx.run(
            "UPDATE events SET status = %s WHERE id = %s",
            (status, eid),
        )

        log_activity(
            tx,
            "event.status",
            "event",
            eid,
            f"Status event {event['title']} menjadi {status}",
        )

    return get_event(eid)


# ==========================================================
# DELETE EVENT
# ==========================================================

def delete_event(eid):
    """Menghapus event yang belum memiliki pendaftar."""

    event = fetch_one(
        "SELECT id, title FROM events WHERE id = %s",
        (eid,),
    )

    if event is None:
        raise ApiError(
            404,
            "Event tidak ditemukan.",
        )

    count_row = fetch_one(
        """
        SELECT COUNT(*) AS n
        FROM applications a
        JOIN committee_roles r ON r.id = a.role_id
        JOIN committee_divisions d ON d.id = r.division_id
        WHERE d.event_id = %s
        """,
        (eid,),
    )

    if count_row is None:
        raise ApiError(
            500,
            "Gagal memeriksa jumlah pendaftar event.",
        )

    total_applications = int(count_row["n"] or 0)

    if total_applications > 0:
        raise ApiError(
            409,
            f"Event ini sudah punya {total_applications} pendaftar "
            "sehingga tidak bisa dihapus. "
            "Tutup pendaftarannya dengan mengubah status menjadi 'closed'.",
        )

    with transaction() as tx:
        tx.run(
            "DELETE FROM events WHERE id = %s",
            (eid,),
        )

        log_activity(
            tx,
            "event.delete",
            "event",
            eid,
            f"Menghapus event {event['title']}",
        )
