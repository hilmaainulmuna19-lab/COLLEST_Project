"""Konversi tipe MySQL ke JSON: Decimal -> angka, TIME -> 'HH:MM', DATE/DATETIME -> ISO."""
from datetime import date, datetime, timedelta
from decimal import Decimal

from flask.json.provider import DefaultJSONProvider


def hhmm(value):
    """timedelta (TIME dari MySQL) -> 'HH:MM'. Nilai None tetap None."""
    if value is None:
        return None
    if isinstance(value, timedelta):
        minutes = int(value.total_seconds() // 60) % (24 * 60)
        return f"{minutes // 60:02d}:{minutes % 60:02d}"
    return str(value)[:5]


def minutes_to_hhmm(total):
    total %= 24 * 60
    return f"{total // 60:02d}:{total % 60:02d}"


class CollestJSONProvider(DefaultJSONProvider):
    ensure_ascii = False
    sort_keys = False

    @staticmethod
    def default(o):
        if isinstance(o, Decimal):
            return int(o) if o == o.to_integral_value() else float(o)
        if isinstance(o, timedelta):
            return hhmm(o)
        if isinstance(o, datetime):
            return o.strftime("%Y-%m-%d %H:%M:%S")
        if isinstance(o, date):
            return o.isoformat()
        return DefaultJSONProvider.default(o)
