
"""CRUD tabel referensi kecil: kategori event, kategori vendor, area layanan."""

from database import fetch_all, fetch_one, transaction
from errors import ApiError
from security import log_activity
from validation import Fields


# Nama URL -> konfigurasi tabel dan kolom.
LOOKUPS = {
    "event-categories": {
        "table": "event_categories",
        "fields": {
            "name": (40, True),
            "display_name": (60, True),
        },
        "used_by": ("events", "category_id"),
        "label": "kategori event",
    },
    "vendor-categories": {
        "table": "vendor_categories",
        "fields": {
            "name": (60, True),
            "hint": (80, False),
        },
        "used_by": ("vendors", "category_id"),
        "label": "kategori vendor",
    },
    "service-areas": {
        "table": "service_areas",
        "fields": {
            "name": (40, True),
        },
        "used_by": ("vendor_service_areas", "area_id"),
        "label": "area layanan",
    },
}


def _cfg(kind):
    if kind not in LOOKUPS:
        raise ApiError(404, "Jenis data referensi tidak ditemukan.")

    return LOOKUPS[kind]


def list_all(kind):
    c = _cfg(kind)

    cols = ", ".join(["id", *c["fields"]])

    return fetch_all(
        f"SELECT {cols} FROM {c['table']} ORDER BY id"
    )


def _clean(kind, data):
    c = _cfg(kind)

    f = Fields(data)
    values = {}

    for col, (max_len, required) in c["fields"].items():
        values[col] = f.text(
            col,
            col.replace("_", " ").capitalize(),
            max_len,
            required=required,
        )

    f.done()

    return values


def _get(kind, rid):
    c = _cfg(kind)

    cols = ", ".join(["id", *c["fields"]])

    row = fetch_one(
        f"SELECT {cols} FROM {c['table']} WHERE id = %s",
        (rid,),
    )

    if row is None:
        raise ApiError(
            404,
            f"Data {c['label']} tidak ditemukan.",
        )

    return row


def _dup_check(kind, name, exclude_id=None):
    c = _cfg(kind)

    row = fetch_one(
        f"SELECT id FROM {c['table']} "
        "WHERE name = %s AND id <> %s",
        (name, exclude_id or 0),
    )

    if row is not None:
        raise ApiError(
            409,
            f"Nama {c['label']} sudah ada.",
            {"name": "Nama sudah ada."},
        )


def create(kind, data):
    c = _cfg(kind)
    v = _clean(kind, data)

    _dup_check(kind, v["name"])

    cols = ", ".join(v)
    placeholders = ", ".join(["%s"] * len(v))

    with transaction() as tx:
        rid = tx.run(
            f"INSERT INTO {c['table']} ({cols}) "
            f"VALUES ({placeholders})",
            tuple(v.values()),
        )

        log_activity(
            tx,
            f"{c['table']}.create",
            c["table"],
            rid,
            f"Menambahkan {c['label']} {v['name']}",
        )

    return _get(kind, rid)


def update(kind, rid, data):
    c = _cfg(kind)

    _get(kind, rid)

    v = _clean(kind, data)

    _dup_check(kind, v["name"], rid)

    sets = ", ".join(
        f"{col} = %s" for col in v
    )

    with transaction() as tx:
        tx.run(
            f"UPDATE {c['table']} SET {sets} WHERE id = %s",
            (*v.values(), rid),
        )

        log_activity(
            tx,
            f"{c['table']}.update",
            c["table"],
            rid,
            f"Mengubah {c['label']} {v['name']}",
        )

    return _get(kind, rid)


def delete(kind, rid):
    c = _cfg(kind)

    row = _get(kind, rid)

    used_table, used_col = c["used_by"]

    count_row = fetch_one(
        f"SELECT COUNT(*) AS n FROM {used_table} "
        f"WHERE {used_col} = %s",
        (rid,),
    )

    # Pastikan hasil query tidak None sebelum mengakses kolom n.
    if count_row is None:
        raise ApiError(
            500,
            "Gagal memeriksa penggunaan data referensi.",
        )

    n = int(count_row["n"] or 0)

    if n > 0:
        raise ApiError(
            409,
            f"{c['label'].capitalize()} '{row['name']}' "
            f"masih dipakai {n} data sehingga tidak bisa dihapus.",
        )

    with transaction() as tx:
        tx.run(
            f"DELETE FROM {c['table']} WHERE id = %s",
            (rid,),
        )

        log_activity(
            tx,
            f"{c['table']}.delete",
            c["table"],
            rid,
            f"Menghapus {c['label']} {row['name']}",
        )
