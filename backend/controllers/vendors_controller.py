
"""Katalog vendor: vendor, paket/layanan, spesifikasi, area layanan."""

import re
import unicodedata

from database import fetch_all, fetch_one, transaction
from errors import ApiError
from security import current_user, log_activity
from validation import Fields, like_pattern


VENDOR_COLS = """
  v.id, v.slug, v.category_id, c.name AS category, v.name, v.owner_name, v.address,
  v.ready_hours, v.pricing_model, v.terms, v.default_specs, v.is_active, v.created_at, v.updated_at
"""

VENDOR_FROM = "FROM vendors v JOIN vendor_categories c ON c.id = v.category_id"


def _in_clause(values):
    """Membuat placeholder SQL IN sesuai jumlah nilai."""
    if not values:
        raise ValueError("IN clause tidak boleh menggunakan daftar kosong.")

    return ", ".join(["%s"] * len(values))


def _is_organizer():
    user = current_user()
    return bool(user is not None and user["role"] == "organizer")


def _attach_details(vendors, only_available):
    if not vendors:
        return vendors

    ids = [vendor["id"] for vendor in vendors]
    placeholders = _in_clause(ids)

    areas = fetch_all(
        "SELECT x.vendor_id, a.id, a.name "
        "FROM vendor_service_areas x "
        "JOIN service_areas a ON a.id = x.area_id "
        f"WHERE x.vendor_id IN ({placeholders}) "
        "ORDER BY a.id",
        ids,
    )

    specs = fetch_all(
        "SELECT vendor_id, spec_text "
        "FROM vendor_specs "
        f"WHERE vendor_id IN ({placeholders}) "
        "ORDER BY vendor_id, sort_order, id",
        ids,
    )

    package_sql = (
        "SELECT id, vendor_id, label, price, unit, note, "
        "is_overtime, is_available, sort_order "
        f"FROM vendor_packages WHERE vendor_id IN ({placeholders})"
        + (" AND is_available = 1" if only_available else "")
        + " ORDER BY vendor_id, sort_order, id"
    )

    packages = fetch_all(package_sql, ids)

    by_vendor = {
        vendor_id: {
            "areas": [],
            "specs": [],
            "packages": [],
        }
        for vendor_id in ids
    }

    for area in areas:
        by_vendor[area["vendor_id"]]["areas"].append({
            "id": area["id"],
            "name": area["name"],
        })

    for spec in specs:
        by_vendor[spec["vendor_id"]]["specs"].append(
            spec["spec_text"]
        )

    for package in packages:
        by_vendor[package["vendor_id"]]["packages"].append({
            "id": package["id"],
            "label": package["label"],
            "price": package["price"],
            "unit": package["unit"],
            "note": package["note"],
            "is_overtime": bool(package["is_overtime"]),
            "is_available": bool(package["is_available"]),
        })

    for vendor in vendors:
        vendor["is_active"] = bool(vendor["is_active"])
        vendor.update(by_vendor[vendor["id"]])

    return vendors


def list_vendors(args):
    organizer = _is_organizer()

    where = []
    params = []

    if not (
        organizer
        and args.get("include_inactive") in ("1", "true")
    ):
        where.append("v.is_active = 1")

    category = (args.get("category") or "").strip()

    if category:
        if category.isdigit():
            where.append("v.category_id = %s")
            params.append(int(category))
        else:
            where.append("c.name = %s")
            params.append(category)

    area = (args.get("area") or "").strip()

    if area:
        where.append(
            "EXISTS ("
            "SELECT 1 FROM vendor_service_areas x "
            "JOIN service_areas a ON a.id = x.area_id "
            "WHERE x.vendor_id = v.id AND a.name = %s"
            ")"
        )
        params.append(area)

    query = (args.get("q") or "").strip()

    if query:
        like = like_pattern(query)

        where.append(
            "(v.name LIKE %s OR c.name LIKE %s OR v.owner_name LIKE %s)"
        )

        params.extend([like] * 3)

    sql = (
        f"SELECT {VENDOR_COLS} {VENDOR_FROM}"
        + (" WHERE " + " AND ".join(where) if where else "")
        + " ORDER BY v.id"
    )

    return _attach_details(
        fetch_all(sql, params),
        only_available=not organizer,
    )


def get_vendor(ident):
    """ident berupa ID angka atau slug vendor."""
    organizer = _is_organizer()

    column = "v.id" if str(ident).isdigit() else "v.slug"

    row = fetch_one(
        f"SELECT {VENDOR_COLS} {VENDOR_FROM} WHERE {column} = %s",
        (ident,),
    )

    if row is None:
        raise ApiError(404, "Vendor tidak ditemukan.")

    if not row["is_active"] and not organizer:
        raise ApiError(404, "Vendor tidak ditemukan.")

    return _attach_details(
        [row],
        only_available=not organizer,
    )[0]


# -----------------------------------------------------------------
# VALIDASI
# -----------------------------------------------------------------

def _slugify(name):
    normalized = (
        unicodedata.normalize("NFKD", name)
        .encode("ascii", "ignore")
        .decode()
    )

    slug = re.sub(
        r"[^a-z0-9]+",
        "-",
        normalized.lower(),
    ).strip("-")

    return ("v-" + slug)[:34].rstrip("-")


def _unique_slug(tx, name):
    base = _slugify(name)
    slug = base
    number = 1

    while tx.one(
        "SELECT id FROM vendors WHERE slug = %s",
        (slug,),
    ) is not None:
        number += 1
        slug = f"{base}-{number}"

    return slug


def _validate(data):
    f = Fields(data)

    name = f.text("name", "Nama vendor", 120)
    owner = f.text("owner_name", "Nama pemilik", 80)
    address = f.text("address", "Alamat", 255)
    ready = f.text("ready_hours", "Jam ready", 150)
    pricing = f.text("pricing_model", "Sistem harga", 100)
    terms = f.text("terms", "Syarat pemesanan", 2000)

    default_specs = f.text(
        "default_specs",
        "Template spesifikasi",
        2000,
        required=False,
    )

    active = f.boolean("is_active", True)

    # Validasi kategori.
    category_id = None
    raw_category = data.get("category_id")

    if raw_category in (None, ""):
        f._fail(
            "category_id",
            "Kategori wajib dipilih.",
        )

    elif not str(raw_category).isdigit():
        f._fail(
            "category_id",
            "Kategori tidak ditemukan.",
        )

    else:
        category = fetch_one(
            "SELECT id FROM vendor_categories WHERE id = %s",
            (raw_category,),
        )

        if category is None:
            f._fail(
                "category_id",
                "Kategori tidak ditemukan.",
            )
        else:
            category_id = int(raw_category)

    # Validasi area layanan.
    area_ids = []
    raw_areas = data.get("area_ids")

    if not isinstance(raw_areas, list) or not raw_areas:
        f._fail(
            "area_ids",
            "Pilih minimal satu area layanan.",
        )

    else:
        try:
            area_ids = sorted({
                int(area_id)
                for area_id in raw_areas
            })

        except (TypeError, ValueError):
            f._fail(
                "area_ids",
                "Area layanan tidak valid.",
            )

        else:
            found = fetch_all(
                "SELECT id FROM service_areas "
                f"WHERE id IN ({_in_clause(area_ids)})",
                area_ids,
            )

            if len(found) != len(area_ids):
                f._fail(
                    "area_ids",
                    "Ada area layanan yang tidak ditemukan.",
                )

    # Validasi spesifikasi.
    specs = []
    raw_specs = data.get("specs") or []

    if not isinstance(raw_specs, list):
        f._fail(
            "specs",
            "Spesifikasi harus berupa array.",
        )

    else:
        for spec in raw_specs:
            if not isinstance(spec, str):
                f._fail(
                    "specs",
                    "Spesifikasi harus berupa teks.",
                )

            elif spec.strip():
                cleaned_spec = spec.strip()

                if len(cleaned_spec) > 255:
                    f._fail(
                        "specs",
                        "Setiap spesifikasi maksimal 255 karakter.",
                    )

                specs.append(cleaned_spec)

    # Validasi paket.
    packages = []
    raw_packages = data.get("packages")

    if not isinstance(raw_packages, list) or not raw_packages:
        f._fail(
            "packages",
            "Isi minimal satu paket/layanan.",
        )

    else:
        for i, package in enumerate(raw_packages):
            if not isinstance(package, dict):
                f._fail(
                    f"packages[{i}]",
                    "Paket tidak valid.",
                )
                continue

            pf = Fields(package)

            package_id = pf.integer(
                "id",
                "ID paket",
                minimum=1,
                required=False,
            )

            label = pf.text(
                "label",
                "Nama paket",
                150,
            )

            price = pf.integer(
                "price",
                "Harga",
                minimum=0,
                maximum=9_999_999_999,
            )

            unit = pf.text(
                "unit",
                "Satuan",
                30,
            )

            note = pf.text(
                "note",
                "Catatan",
                300,
                required=False,
            )

            overtime = pf.boolean(
                "is_overtime",
                False,
            )

            available = pf.boolean(
                "is_available",
                True,
            )

            f.merge(pf, f"packages[{i}]")

            packages.append({
                "id": package_id,
                "label": label,
                "price": price,
                "unit": unit,
                "note": note,
                "is_overtime": overtime,
                "is_available": available,
            })

    f.done()

    # Pemeriksaan tipe setelah validasi Fields selesai.
    if (
        name is None
        or owner is None
        or address is None
        or ready is None
        or pricing is None
        or terms is None
        or active is None
        or category_id is None
    ):
        raise ApiError(
            422,
            "Data vendor belum lengkap atau tidak valid.",
        )

    if not area_ids:
        raise ApiError(
            422,
            "Pilih minimal satu area layanan.",
        )

    # Pastikan semua nilai paket yang wajib tersedia.
    for i, package in enumerate(packages):
        if (
            package["label"] is None
            or package["price"] is None
            or package["unit"] is None
            or package["is_overtime"] is None
            or package["is_available"] is None
        ):
            raise ApiError(
                422,
                "Data paket belum lengkap atau tidak valid.",
                {f"packages[{i}]": "Periksa kembali data paket."},
            )

    return {
        "name": name,
        "owner_name": owner,
        "address": address,
        "ready_hours": ready,
        "pricing_model": pricing,
        "terms": terms,
        "default_specs": default_specs,
        "is_active": active,
        "category_id": category_id,
        "area_ids": area_ids,
        "specs": specs,
        "packages": packages,
    }


# -----------------------------------------------------------------
# MENYIMPAN DATA TURUNAN
# -----------------------------------------------------------------

def _write_children(tx, vendor_id, vendor):
    # Area layanan.
    tx.run(
        "DELETE FROM vendor_service_areas WHERE vendor_id = %s",
        (vendor_id,),
    )

    for area_id in vendor["area_ids"]:
        tx.run(
            "INSERT INTO vendor_service_areas "
            "(vendor_id, area_id) VALUES (%s, %s)",
            (vendor_id, area_id),
        )

    # Spesifikasi.
    tx.run(
        "DELETE FROM vendor_specs WHERE vendor_id = %s",
        (vendor_id,),
    )

    for index, spec_text in enumerate(vendor["specs"], start=1):
        tx.run(
            "INSERT INTO vendor_specs "
            "(vendor_id, spec_text, sort_order) "
            "VALUES (%s, %s, %s)",
            (vendor_id, spec_text, index),
        )

    # Paket yang sudah tersimpan.
    existing_rows = tx.all(
        "SELECT id FROM vendor_packages WHERE vendor_id = %s",
        (vendor_id,),
    )

    existing = {
        package["id"]
        for package in existing_rows
    }

    incoming = {
        package["id"]
        for package in vendor["packages"]
        if package["id"] is not None
    }

    if incoming - existing:
        raise ApiError(
            422,
            "Ada paket yang bukan milik vendor ini.",
        )

    # Hapus paket lama yang tidak lagi dikirim.
    for package_id in existing - incoming:
        used_row = tx.one(
            "SELECT COUNT(*) AS n "
            "FROM vendor_order_items WHERE package_id = %s",
            (package_id,),
        )

        if used_row is None:
            raise ApiError(
                500,
                "Gagal memeriksa riwayat penggunaan paket.",
            )

        used = int(used_row["n"] or 0)

        if used > 0:
            # Paket yang memiliki riwayat pesanan tidak dihapus.
            tx.run(
                "UPDATE vendor_packages "
                "SET is_available = 0 WHERE id = %s",
                (package_id,),
            )

        else:
            tx.run(
                "DELETE FROM vendor_packages WHERE id = %s",
                (package_id,),
            )

    # Simpan paket baru atau perbarui paket lama.
    for order, package in enumerate(
        vendor["packages"],
        start=1,
    ):
        # Nilai boolean sudah dipastikan bukan None di _validate().
        args = (
            package["label"],
            package["price"],
            package["unit"],
            package["note"],
            int(package["is_overtime"]),
            int(package["is_available"]),
            order,
        )

        package_id = package["id"]

        if package_id is not None:
            tx.run(
                "UPDATE vendor_packages "
                "SET label = %s, price = %s, unit = %s, note = %s, "
                "is_overtime = %s, is_available = %s, sort_order = %s "
                "WHERE id = %s",
                args + (package_id,),
            )

        else:
            tx.run(
                "INSERT INTO vendor_packages "
                "(label, price, unit, note, is_overtime, "
                "is_available, sort_order, vendor_id) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                args + (vendor_id,),
            )


# -----------------------------------------------------------------
# CRUD VENDOR
# -----------------------------------------------------------------

def create_vendor(data):
    vendor = _validate(data)

    with transaction() as tx:
        slug = _unique_slug(
            tx,
            vendor["name"],
        )

        vendor_id = tx.run(
            "INSERT INTO vendors "
            "(slug, category_id, name, owner_name, address, "
            "ready_hours, pricing_model, terms, default_specs, is_active) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (
                slug,
                vendor["category_id"],
                vendor["name"],
                vendor["owner_name"],
                vendor["address"],
                vendor["ready_hours"],
                vendor["pricing_model"],
                vendor["terms"],
                vendor["default_specs"],
                int(vendor["is_active"]),
            ),
        )

        _write_children(
            tx,
            vendor_id,
            vendor,
        )

        log_activity(
            tx,
            "vendor.create",
            "vendor",
            vendor_id,
            f"Menambahkan vendor {vendor['name']}",
        )

    return get_vendor(vendor_id)


def update_vendor(vid, data):
    existing = fetch_one(
        "SELECT id FROM vendors WHERE id = %s",
        (vid,),
    )

    if existing is None:
        raise ApiError(
            404,
            "Vendor tidak ditemukan.",
        )

    vendor = _validate(data)

    with transaction() as tx:
        tx.run(
            "UPDATE vendors SET "
            "category_id = %s, name = %s, owner_name = %s, "
            "address = %s, ready_hours = %s, pricing_model = %s, "
            "terms = %s, default_specs = %s, is_active = %s "
            "WHERE id = %s",
            (
                vendor["category_id"],
                vendor["name"],
                vendor["owner_name"],
                vendor["address"],
                vendor["ready_hours"],
                vendor["pricing_model"],
                vendor["terms"],
                vendor["default_specs"],
                int(vendor["is_active"]),
                vid,
            ),
        )

        _write_children(
            tx,
            vid,
            vendor,
        )

        log_activity(
            tx,
            "vendor.update",
            "vendor",
            vid,
            f"Mengubah vendor {vendor['name']}",
        )

    return get_vendor(vid)


def set_active(vid, data):
    f = Fields(data)

    active = f.boolean("is_active")

    if active is None:
        f._fail(
            "is_active",
            "is_active wajib diisi (true/false).",
        )

    f.done()

    # Pemeriksaan eksplisit agar Pylance mengenali active sebagai bool.
    if active is None:
        raise ApiError(
            422,
            "Status aktif vendor tidak valid.",
        )

    row = fetch_one(
        "SELECT id, name FROM vendors WHERE id = %s",
        (vid,),
    )

    if row is None:
        raise ApiError(
            404,
            "Vendor tidak ditemukan.",
        )

    with transaction() as tx:
        tx.run(
            "UPDATE vendors SET is_active = %s WHERE id = %s",
            (int(active), vid),
        )

        activity = (
            "diaktifkan"
            if active
            else "dinonaktifkan"
        )

        log_activity(
            tx,
            "vendor.active",
            "vendor",
            vid,
            f"Vendor {row['name']} {activity}",
        )

    return get_vendor(vid)


def delete_vendor(vid):
    row = fetch_one(
        "SELECT id, name FROM vendors WHERE id = %s",
        (vid,),
    )

    if row is None:
        raise ApiError(
            404,
            "Vendor tidak ditemukan.",
        )

    count_row = fetch_one(
        "SELECT COUNT(*) AS n "
        "FROM vendor_order_items WHERE vendor_id = %s",
        (vid,),
    )

    if count_row is None:
        raise ApiError(
            500,
            "Gagal memeriksa riwayat pesanan vendor.",
        )

    count = int(count_row["n"] or 0)

    if count > 0:
        raise ApiError(
            409,
            f"Vendor ini sudah ada di {count} pesanan sehingga tidak bisa dihapus. "
            "Nonaktifkan saja agar tidak tampil di katalog.",
        )

    with transaction() as tx:
        tx.run(
            "DELETE FROM vendors WHERE id = %s",
            (vid,),
        )

        log_activity(
            tx,
            "vendor.delete",
            "vendor",
            vid,
            f"Menghapus vendor {row['name']}",
        )
