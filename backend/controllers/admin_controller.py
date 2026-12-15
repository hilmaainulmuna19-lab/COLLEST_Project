
"""Ringkasan statistik dashboard dan log aktivitas (semua dihitung dari database)."""

from database import fetch_all, fetch_one
from errors import ApiError


def _count(sql):
    """Mengambil hasil COUNT dari database dengan pemeriksaan None."""
    row = fetch_one(sql)

    if row is None:
        raise ApiError(500, "Gagal mengambil data statistik dashboard.")

    return int(row["n"] or 0)


def stats():
    ev = fetch_one(
        "SELECT "
        "SUM(status = 'published' AND registration_deadline >= CURDATE()) AS open_events, "
        "SUM(NOT (status = 'published' AND registration_deadline >= CURDATE())) AS closed_events, "
        "COUNT(*) AS total_events "
        "FROM events"
    )

    if ev is None:
        raise ApiError(500, "Gagal mengambil statistik event.")

    apps = {
        row["status"]: row["n"]
        for row in fetch_all(
            "SELECT status, COUNT(*) AS n "
            "FROM applications GROUP BY status"
        )
    }

    orders = {
        row["status"]: row["n"]
        for row in fetch_all(
            "SELECT status, COUNT(*) AS n "
            "FROM vendor_orders GROUP BY status"
        )
    }

    return {
        "events": {
            "open": int(ev["open_events"] or 0),
            "closed": int(ev["closed_events"] or 0),
            "total": int(ev["total_events"] or 0),
        },

        "applications": {
            "total": sum(apps.values()),
            "pending": apps.get("pending", 0),
            "accepted": apps.get("accepted", 0),
            "rejected": apps.get("rejected", 0),
        },

        "vendors": {
            "total": _count("SELECT COUNT(*) AS n FROM vendors"),
            "active": _count(
                "SELECT COUNT(*) AS n FROM vendors WHERE is_active = 1"
            ),
        },

        "vendor_orders": {
            "total": sum(orders.values()),
            **{
                status: orders.get(status, 0)
                for status in ("sent", "contacted", "confirmed", "cancelled")
            },
        },

        "users": {
            "total": _count("SELECT COUNT(*) AS n FROM users"),
            "organizers": _count(
                "SELECT COUNT(*) AS n FROM users WHERE role = 'organizer'"
            ),
        },

        "rundowns": _count("SELECT COUNT(*) AS n FROM rundowns"),
    }


def activity_logs(args):
    try:
        limit = max(1, min(int(args.get("limit", 50)), 200))
    except (ValueError, TypeError):
        limit = 50

    return fetch_all(
        "SELECT l.id, l.user_id, u.username, l.action, l.entity_type, "
        "l.entity_id, l.description, l.created_at "
        "FROM activity_logs l "
        "LEFT JOIN users u ON u.id = l.user_id "
        "ORDER BY l.created_at DESC, l.id DESC "
        "LIMIT %s",
        (limit,),
    )
