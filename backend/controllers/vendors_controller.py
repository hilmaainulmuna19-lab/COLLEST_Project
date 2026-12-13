"""Katalog vendor: vendor, paket/layanan, spesifikasi, area layanan."""
import re
import unicodedata

from database import fetch_all, fetch_one, in_clause, transaction
from errors import ApiError
from security import current_user, log_activity
from validation import Fields, like_pattern

VENDOR_COLS = """
  v.id, v.slug, v.category_id, c.name AS category, v.name, v.owner_name, v.address,
  v.ready_hours, v.pricing_model, v.terms, v.default_specs, v.is_active, v.created_at, v.updated_at
"""
VENDOR_FROM = "FROM vendors v JOIN vendor_categories c ON c.id = v.category_id"


def _is_organizer():
    u = current_user()
    return bool(u and u["role"] == "organizer")


def _attach_details(vendors, only_available):
    if not vendors:
        return vendors
    ids = [v["id"] for v in vendors]
    ph = in_clause(ids)
    areas = fetch_all(
        f"SELECT x.vendor_id, a.id, a.name FROM vendor_service_areas x JOIN service_areas a ON a.id = x.area_id "
        f"WHERE x.vendor_id IN ({ph}) ORDER BY a.id", ids)
    specs = fetch_all(
        f"SELECT vendor_id, spec_text FROM vendor_specs WHERE vendor_id IN ({ph}) ORDER BY vendor_id, sort_order, id", ids)
    pk_sql = (f"SELECT id, vendor_id, label, price, unit, note, is_overtime, is_available, sort_order "
              f"FROM vendor_packages WHERE vendor_id IN ({ph})"
              + (" AND is_available = 1" if only_available else "") + " ORDER BY vendor_id, sort_order, id")
    packages = fetch_all(pk_sql, ids)

    by_v = {i: {"areas": [], "specs": [], "packages": []} for i in ids}
    for a in areas:
        by_v[a["vendor_id"]]["areas"].append({"id": a["id"], "name": a["name"]})
    for s in specs:
        by_v[s["vendor_id"]]["specs"].append(s["spec_text"])
    for p in packages:
        by_v[p["vendor_id"]]["packages"].append({
            "id": p["id"], "label": p["label"], "price": p["price"], "unit": p["unit"], "note": p["note"],
            "is_overtime": bool(p["is_overtime"]), "is_available": bool(p["is_available"])})
    for v in vendors:
        v["is_active"] = bool(v["is_active"])
        v.update(by_v[v["id"]])
    return vendors


def list_vendors(args):
    org = _is_organizer()
    where, params = [], []
    if not (org and args.get("include_inactive") in ("1", "true")):
        where.append("v.is_active = 1")
    cat = (args.get("category") or "").strip()
    if cat:
        if cat.isdigit():
            where.append("v.category_id = %s"); params.append(int(cat))
        else:
            where.append("c.name = %s"); params.append(cat)
    area = (args.get("area") or "").strip()
    if area:
        where.append("EXISTS (SELECT 1 FROM vendor_service_areas x JOIN service_areas a ON a.id = x.area_id "
                     "WHERE x.vendor_id = v.id AND a.name = %s)")
        params.append(area)
    q = (args.get("q") or "").strip()
    if q:
        like = like_pattern(q)
        where.append("(v.name LIKE %s OR c.name LIKE %s OR v.owner_name LIKE %s)")
        params += [like] * 3
    sql = f"SELECT {VENDOR_COLS} {VENDOR_FROM}" + (" WHERE " + " AND ".join(where) if where else "") + " ORDER BY v.id"
    return _attach_details(fetch_all(sql, params), only_available=not org)


def get_vendor(ident):
    """ident = id angka atau slug (frontend lama memakai slug seperti 'v-catering-01')."""
    org = _is_organizer()
    col = "v.id" if str(ident).isdigit() else "v.slug"
    row = fetch_one(f"SELECT {VENDOR_COLS} {VENDOR_FROM} WHERE {col} = %s", (ident,))
    if not row or (not row["is_active"] and not org):
        raise ApiError(404, "Vendor tidak ditemukan.")
    return _attach_details([row], only_available=not org)[0]


# ----------------------------------------------------------------- validasi
def _slugify(name):
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return ("v-" + s)[:34].rstrip("-")


def _unique_slug(tx, name):
    base, n, slug = _slugify(name), 1, None
    slug = base
    while tx.one("SELECT id FROM vendors WHERE slug = %s", (slug,)):
        n += 1
        slug = f"{base}-{n}"
    return slug


def _validate(data):
    f = Fields(data)
    name = f.text("name", "Nama vendor", 120)
    owner = f.text("owner_name", "Nama pemilik", 80)
    address = f.text("address", "Alamat", 255)
    ready = f.text("ready_hours", "Jam ready", 150)
    pricing = f.text("pricing_model", "Sistem harga", 100)
    terms = f.text("terms", "Syarat pemesanan", 2000)
    default_specs = f.text("default_specs", "Template spesifikasi", 2000, required=False)
    active = f.boolean("is_active", True)

    category_id = None
    raw = data.get("category_id")
    if raw in (None, ""):
        f._fail("category_id", "Kategori wajib dipilih.")
    elif not str(raw).isdigit() or not fetch_one("SELECT id FROM vendor_categories WHERE id = %s", (raw,)):
        f._fail("category_id", "Kategori tidak ditemukan.")
    else:
        category_id = int(raw)

    area_ids = []
    raw_areas = data.get("area_ids")
    if not isinstance(raw_areas, list) or not raw_areas:
        f._fail("area_ids", "Pilih minimal satu area layanan.")
    else:
        try:
            area_ids = sorted({int(a) for a in raw_areas})
        except (TypeError, ValueError):
            f._fail("area_ids", "Area layanan tidak valid.")
        else:
            found = fetch_all(f"SELECT id FROM service_areas WHERE id IN ({in_clause(area_ids)})", area_ids)
            if len(found) != len(area_ids):
                f._fail("area_ids", "Ada area layanan yang tidak ditemukan.")

    specs = []
    for s in (data.get("specs") or []):
        if not isinstance(s, str):
            f._fail("specs", "Spesifikasi harus berupa teks.")
        elif s.strip():
            if len(s.strip()) > 255:
                f._fail("specs", "Setiap spesifikasi maksimal 255 karakter.")
            specs.append(s.strip())

    packages = []
    raw_pk = data.get("packages")
    if not isinstance(raw_pk, list) or not raw_pk:
        f._fail("packages", "Isi minimal satu paket/layanan.")
    else:
        for i, p in enumerate(raw_pk):
            if not isinstance(p, dict):
                f._fail(f"packages[{i}]", "Paket tidak valid.")
                continue
            pf = Fields(p)
            pk = {
                "id": pf.integer("id", "ID paket", minimum=1, required=False),
                "label": pf.text("label", "Nama paket", 150),
                "price": pf.integer("price", "Harga", minimum=0, maximum=9_999_999_999),
                "unit": pf.text("unit", "Satuan", 30),
                "note": pf.text("note", "Catatan", 300, required=False),
                "is_overtime": pf.boolean("is_overtime", False),
                "is_available": pf.boolean("is_available", True),
            }
            f.merge(pf, f"packages[{i}]")
            packages.append(pk)
    f.done()
    return {"name": name, "owner_name": owner, "address": address, "ready_hours": ready, "pricing_model": pricing,
            "terms": terms, "default_specs": default_specs, "is_active": active, "category_id": category_id,
            "area_ids": area_ids, "specs": specs, "packages": packages}


# ----------------------------------------------------------------- menulis
def _write_children(tx, vendor_id, v):
    tx.run("DELETE FROM vendor_service_areas WHERE vendor_id = %s", (vendor_id,))
    for aid in v["area_ids"]:
        tx.run("INSERT INTO vendor_service_areas (vendor_id, area_id) VALUES (%s,%s)", (vendor_id, aid))
    tx.run("DELETE FROM vendor_specs WHERE vendor_id = %s", (vendor_id,))
    for i, text in enumerate(v["specs"], start=1):
        tx.run("INSERT INTO vendor_specs (vendor_id, spec_text, sort_order) VALUES (%s,%s,%s)", (vendor_id, text, i))

    existing = {p["id"] for p in tx.all("SELECT id FROM vendor_packages WHERE vendor_id = %s", (vendor_id,))}
    incoming = {p["id"] for p in v["packages"] if p["id"]}
    if incoming - existing:
        raise ApiError(422, "Ada paket yang bukan milik vendor ini.")
    for pid in existing - incoming:
        used = tx.one("SELECT COUNT(*) AS n FROM vendor_order_items WHERE package_id = %s", (pid,))["n"]
        if used:   # paket sudah pernah dipesan: jangan hapus (riwayat), cukup tandai tidak tersedia
            tx.run("UPDATE vendor_packages SET is_available = 0 WHERE id = %s", (pid,))
        else:
            tx.run("DELETE FROM vendor_packages WHERE id = %s", (pid,))
    for order, p in enumerate(v["packages"], start=1):
        args = (p["label"], p["price"], p["unit"], p["note"], int(p["is_overtime"]), int(p["is_available"]), order)
        if p["id"]:
            tx.run("UPDATE vendor_packages SET label=%s, price=%s, unit=%s, note=%s, is_overtime=%s, "
                   "is_available=%s, sort_order=%s WHERE id=%s", args + (p["id"],))
        else:
            tx.run("INSERT INTO vendor_packages (label, price, unit, note, is_overtime, is_available, sort_order, vendor_id) "
                   "VALUES (%s,%s,%s,%s,%s,%s,%s,%s)", args + (vendor_id,))


def create_vendor(data):
    v = _validate(data)
    with transaction() as tx:
        slug = _unique_slug(tx, v["name"])
        vid = tx.run(
            "INSERT INTO vendors (slug, category_id, name, owner_name, address, ready_hours, pricing_model, terms, "
            "default_specs, is_active) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
            (slug, v["category_id"], v["name"], v["owner_name"], v["address"], v["ready_hours"], v["pricing_model"],
             v["terms"], v["default_specs"], int(v["is_active"])))
        _write_children(tx, vid, v)
        log_activity(tx, "vendor.create", "vendor", vid, f"Menambahkan vendor {v['name']}")
    return get_vendor(vid)


def update_vendor(vid, data):
    if not fetch_one("SELECT id FROM vendors WHERE id = %s", (vid,)):
        raise ApiError(404, "Vendor tidak ditemukan.")
    v = _validate(data)
    with transaction() as tx:
        tx.run(
            "UPDATE vendors SET category_id=%s, name=%s, owner_name=%s, address=%s, ready_hours=%s, pricing_model=%s, "
            "terms=%s, default_specs=%s, is_active=%s WHERE id=%s",
            (v["category_id"], v["name"], v["owner_name"], v["address"], v["ready_hours"], v["pricing_model"],
             v["terms"], v["default_specs"], int(v["is_active"]), vid))
        _write_children(tx, vid, v)
        log_activity(tx, "vendor.update", "vendor", vid, f"Mengubah vendor {v['name']}")
    return get_vendor(vid)


def set_active(vid, data):
    f = Fields(data)
    active = f.boolean("is_active")
    if active is None:
        f._fail("is_active", "is_active wajib diisi (true/false).")
    f.done()
    row = fetch_one("SELECT id, name FROM vendors WHERE id = %s", (vid,))
    if not row:
        raise ApiError(404, "Vendor tidak ditemukan.")
    with transaction() as tx:
        tx.run("UPDATE vendors SET is_active = %s WHERE id = %s", (int(active), vid))
        log_activity(tx, "vendor.active", "vendor", vid, f"Vendor {row['name']} {'diaktifkan' if active else 'dinonaktifkan'}")
    return get_vendor(vid)


def delete_vendor(vid):
    row = fetch_one("SELECT id, name FROM vendors WHERE id = %s", (vid,))
    if not row:
        raise ApiError(404, "Vendor tidak ditemukan.")
    n = fetch_one("SELECT COUNT(*) AS n FROM vendor_order_items WHERE vendor_id = %s", (vid,))["n"]
    if n:
        raise ApiError(409, f"Vendor ini sudah ada di {n} pesanan sehingga tidak bisa dihapus. "
                            f"Nonaktifkan saja agar tidak tampil di katalog.")
    with transaction() as tx:
        tx.run("DELETE FROM vendors WHERE id = %s", (vid,))
        log_activity(tx, "vendor.delete", "vendor", vid, f"Menghapus vendor {row['name']}")
