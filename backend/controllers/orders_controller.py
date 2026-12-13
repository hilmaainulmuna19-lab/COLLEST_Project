"""Pesanan vendor (vendor inquiries). Pesan WhatsApp tetap dibuat di frontend; di sini dicatat ke database."""
import secrets
from datetime import date

from database import fetch_all, fetch_one, in_clause, transaction
from errors import ApiError
from security import current_user, log_activity
from serialization import hhmm
from validation import Fields

STATUSES = ("sent", "contacted", "confirmed", "cancelled")
PUNCTUALITY = ("strict", "tolerant", "flexible")

ORDER_COLS = """
  o.id, o.code, o.user_id, u.full_name AS user_name, u.nim AS user_nim, o.rundown_id,
  o.event_name, o.event_location, o.event_date, o.start_time, o.end_time, o.participants,
  o.punctuality, o.status, o.admin_notes, o.sent_at, o.updated_at
"""
ORDER_FROM = "FROM vendor_orders o JOIN users u ON u.id = o.user_id"


def _attach_items(orders):
    if not orders:
        return orders
    ids = [o["id"] for o in orders]
    items = fetch_all(
        f"SELECT i.id, i.order_id, i.vendor_id, v.slug AS vendor_slug, v.name AS vendor_name, v.address AS vendor_address, "
        f"c.name AS category, i.package_id, p.label AS package_label, p.unit AS package_unit, "
        f"i.price_snapshot AS price, i.specs, i.notes "
        f"FROM vendor_order_items i JOIN vendors v ON v.id = i.vendor_id "
        f"JOIN vendor_categories c ON c.id = v.category_id JOIN vendor_packages p ON p.id = i.package_id "
        f"WHERE i.order_id IN ({in_clause(ids)}) ORDER BY i.order_id, i.id", ids)
    by_order = {}
    for it in items:
        by_order.setdefault(it["order_id"], []).append(it)
    for o in orders:
        o["start_time"], o["end_time"] = hhmm(o["start_time"]), hhmm(o["end_time"])
        o["items"] = by_order.get(o["id"], [])
    return orders


def _new_code(tx):
    stamp = date.today().strftime("%Y%m%d")
    for _ in range(10):
        code = f"ORD-{stamp}-{secrets.randbelow(10000):04d}"
        if not tx.one("SELECT id FROM vendor_orders WHERE code = %s", (code,)):
            return code
    raise ApiError(500, "Gagal membuat kode pesanan. Coba lagi.")


def create(data):
    user = current_user()
    f = Fields(data)
    event_name = f.text("event_name", "Nama acara", 150, required=False)
    event_location = f.text("event_location", "Lokasi acara", 200, required=False)
    event_date = f.date("event_date", "Tanggal acara")
    start = f.time("start_time", "Jam mulai")
    end = f.time("end_time", "Jam selesai")
    participants = f.integer("participants", "Jumlah peserta", minimum=1, maximum=1_000_000)
    punctuality = f.enum("punctuality", "Ketepatan waktu", PUNCTUALITY, required=False, default="strict")
    if event_date and event_date < date.today():
        f._fail("event_date", "Tanggal acara tidak boleh di masa lalu.")
    if start and end and end <= start:
        f._fail("end_time", "Jam selesai harus setelah jam mulai.")

    rundown_id = f.integer("rundown_id", "Rundown", minimum=1, required=False)
    if rundown_id and not fetch_one("SELECT id FROM rundowns WHERE id = %s AND user_id = %s", (rundown_id, user["id"])):
        f._fail("rundown_id", "Rundown tidak ditemukan.")

    raw_items = data.get("items")
    items = []
    if not isinstance(raw_items, list) or not raw_items:
        f._fail("items", "Pilih minimal satu vendor.")
    else:
        for i, it in enumerate(raw_items):
            if not isinstance(it, dict):
                f._fail(f"items[{i}]", "Item pesanan tidak valid.")
                continue
            sub = Fields(it)
            items.append({
                "vendor_id": sub.integer("vendor_id", "Vendor", minimum=1),
                "package_id": sub.integer("package_id", "Paket", minimum=1),
                "specs": sub.text("specs", "Spesifikasi kebutuhan", 4000),
                "notes": sub.text("notes", "Catatan", 2000, required=False),
            })
            f.merge(sub, f"items[{i}]")
    f.done()

    # Validasi terhadap database: vendor aktif, paket milik vendor & tersedia, satu vendor per kategori
    categories = set()
    resolved = []
    for i, it in enumerate(items):
        row = fetch_one(
            "SELECT v.id AS vendor_id, v.name AS vendor_name, v.is_active, v.category_id, "
            "p.id AS package_id, p.price, p.is_available "
            "FROM vendors v JOIN vendor_packages p ON p.vendor_id = v.id WHERE v.id = %s AND p.id = %s",
            (it["vendor_id"], it["package_id"]))
        if not row:
            raise ApiError(422, "Vendor atau paket tidak ditemukan, atau paket bukan milik vendor tersebut.",
                           {f"items[{i}]": "Vendor/paket tidak cocok."})
        if not row["is_active"] or not row["is_available"]:
            raise ApiError(409, f"{row['vendor_name']}: vendor atau paket ini sedang tidak tersedia.")
        if row["category_id"] in categories:
            raise ApiError(422, "Satu pesanan hanya boleh memuat satu vendor per jenis.")
        categories.add(row["category_id"])
        resolved.append({**it, "price": row["price"]})
    if len({it["vendor_id"] for it in resolved}) != len(resolved):
        raise ApiError(422, "Vendor yang sama tidak boleh dipesan dua kali dalam satu pesanan.")

    with transaction() as tx:
        code = _new_code(tx)
        oid = tx.run(
            "INSERT INTO vendor_orders (code, user_id, rundown_id, event_name, event_location, event_date, start_time, "
            "end_time, participants, punctuality) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
            (code, user["id"], rundown_id, event_name, event_location, event_date, start, end, participants, punctuality))
        for it in resolved:
            tx.run("INSERT INTO vendor_order_items (order_id, vendor_id, package_id, price_snapshot, specs, notes) "
                   "VALUES (%s,%s,%s,%s,%s,%s)", (oid, it["vendor_id"], it["package_id"], it["price"], it["specs"], it["notes"]))
    return get_order(oid, check_owner=False)


def get_order(oid, check_owner=True):
    row = fetch_one(f"SELECT {ORDER_COLS} {ORDER_FROM} WHERE o.id = %s", (oid,))
    if not row:
        raise ApiError(404, "Pesanan tidak ditemukan.")
    if check_owner:
        user = current_user()
        if user["role"] != "organizer" and row["user_id"] != user["id"]:
            raise ApiError(404, "Pesanan tidak ditemukan.")  # 404 agar tidak membocorkan keberadaan pesanan orang lain
    return _attach_items([row])[0]


def mine():
    user = current_user()
    rows = fetch_all(f"SELECT {ORDER_COLS} {ORDER_FROM} WHERE o.user_id = %s ORDER BY o.sent_at DESC, o.id DESC", (user["id"],))
    return _attach_items(rows)


def cancel_mine(oid):
    user = current_user()
    row = fetch_one("SELECT id, status, user_id FROM vendor_orders WHERE id = %s", (oid,))
    if not row or row["user_id"] != user["id"]:
        raise ApiError(404, "Pesanan tidak ditemukan.")
    if row["status"] != "sent":
        raise ApiError(409, "Pesanan yang sudah diproses admin tidak bisa dibatalkan dari sini.")
    with transaction() as tx:
        tx.run("UPDATE vendor_orders SET status = 'cancelled' WHERE id = %s", (oid,))
    return get_order(oid)


# ---------------- khusus organizer ----------------
def admin_list(args):
    where, params = [], []
    if args.get("status") in STATUSES:
        where.append("o.status = %s"); params.append(args["status"])
    sql = f"SELECT {ORDER_COLS} {ORDER_FROM}" + (" WHERE " + " AND ".join(where) if where else "") \
          + " ORDER BY o.sent_at DESC, o.id DESC"
    return _attach_items(fetch_all(sql, params))


def admin_update(oid, data):
    f = Fields(data)
    status = f.enum("status", "Status", STATUSES, required=False)
    notes = f.text("admin_notes", "Catatan admin", 4000, required=False)
    f.done()
    if status is None and "admin_notes" not in data:
        raise ApiError(422, "Tidak ada perubahan yang dikirim (status atau admin_notes).")
    row = fetch_one("SELECT id, code FROM vendor_orders WHERE id = %s", (oid,))
    if not row:
        raise ApiError(404, "Pesanan tidak ditemukan.")
    with transaction() as tx:
        if status is not None:
            tx.run("UPDATE vendor_orders SET status = %s WHERE id = %s", (status, oid))
        if "admin_notes" in data:
            tx.run("UPDATE vendor_orders SET admin_notes = %s WHERE id = %s", (notes, oid))
        log_activity(tx, "vendor_order.update", "vendor_order", oid,
                     f"Pesanan {row['code']}: status={status or '-'}")
    return get_order(oid)


def admin_delete(oid):
    row = fetch_one("SELECT id, code FROM vendor_orders WHERE id = %s", (oid,))
    if not row:
        raise ApiError(404, "Pesanan tidak ditemukan.")
    with transaction() as tx:
        tx.run("DELETE FROM vendor_orders WHERE id = %s", (oid,))
        log_activity(tx, "vendor_order.delete", "vendor_order", oid, f"Menghapus pesanan {row['code']}")
