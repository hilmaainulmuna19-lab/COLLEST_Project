"""Validasi input. Semua kesalahan dikumpulkan lalu dilempar sekaligus sebagai HTTP 422."""
import re
from datetime import date, datetime

from flask import request

from errors import ApiError

EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
USERNAME_RE = re.compile(r"^[a-z0-9_.]{3,30}$")
NIM_RE = re.compile(r"^[0-9]{5,20}$")
TIME_RE = re.compile(r"^([01]?\d|2[0-3]):([0-5]\d)(?::[0-5]\d)?$")


def json_body(required=True):
    """Ambil body JSON (harus object). Mengembalikan {} bila tidak wajib dan kosong."""
    if request.content_length in (None, 0) and not required:
        return {}
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ApiError(400, "Body permintaan harus berupa JSON object (Content-Type: application/json).")
    return data


def like_pattern(text):
    """Escape wildcard LIKE lalu bungkus %...% agar pencarian bersifat literal."""
    esc = text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{esc}%"


def to_time(value):
    """'09:00' / '9:00' / '09:00:00' -> 'HH:MM:SS' (atau None bila tidak valid)."""
    m = TIME_RE.match(str(value).strip()) if value is not None else None
    if not m:
        return None
    return f"{int(m.group(1)):02d}:{m.group(2)}:00"


def time_to_minutes(hms):
    h, m, _ = hms.split(":")
    return int(h) * 60 + int(m)


class Fields:
    """Pengumpul validasi. Pemakaian:
        f = Fields(data)
        title = f.text("title", "Judul", 150)
        f.done()   # melempar 422 bila ada yang salah
    """

    def __init__(self, data):
        self.data = data
        self.errors = {}

    def _fail(self, key, msg):
        self.errors.setdefault(key, msg)
        return None

    def _raw(self, key):
        v = self.data.get(key)
        if isinstance(v, str):
            v = v.strip()
        return v

    def text(self, key, label, max_len, required=True, min_len=1):
        v = self._raw(key)
        if v is None or v == "":
            return self._fail(key, f"{label} wajib diisi.") if required else None
        if not isinstance(v, str):
            return self._fail(key, f"{label} harus berupa teks.")
        if len(v) < min_len:
            return self._fail(key, f"{label} minimal {min_len} karakter.")
        if len(v) > max_len:
            return self._fail(key, f"{label} maksimal {max_len} karakter.")
        return v

    def integer(self, key, label, minimum=None, maximum=None, required=True):
        v = self.data.get(key)
        if v is None or v == "":
            return self._fail(key, f"{label} wajib diisi.") if required else None
        n = None
        if isinstance(v, bool):
            n = None
        elif isinstance(v, int):
            n = v
        elif isinstance(v, float) and v.is_integer():
            n = int(v)
        elif isinstance(v, str) and re.fullmatch(r"-?\d+", v.strip()):
            n = int(v.strip())
        if n is None:
            return self._fail(key, f"{label} harus berupa angka bulat.")
        if minimum is not None and n < minimum:
            return self._fail(key, f"{label} minimal {minimum}.")
        if maximum is not None and n > maximum:
            return self._fail(key, f"{label} maksimal {maximum}.")
        return n

    def date(self, key, label, required=True):
        v = self._raw(key)
        if v is None or v == "":
            return self._fail(key, f"{label} wajib diisi.") if required else None
        try:
            return datetime.strptime(str(v), "%Y-%m-%d").date()
        except ValueError:
            return self._fail(key, f"{label} harus berformat YYYY-MM-DD.")

    def time(self, key, label, required=True):
        v = self._raw(key)
        if v is None or v == "":
            return self._fail(key, f"{label} wajib diisi.") if required else None
        t = to_time(v)
        return t if t else self._fail(key, f"{label} harus berformat JJ:MM (24 jam).")

    def enum(self, key, label, choices, required=True, default=None):
        v = self._raw(key)
        if v is None or v == "":
            if required and default is None:
                return self._fail(key, f"{label} wajib diisi.")
            return default
        if v not in choices:
            return self._fail(key, f"{label} harus salah satu dari: {', '.join(choices)}.")
        return v

    def boolean(self, key, default=None):
        v = self.data.get(key, default)
        if v is None:
            return default
        if isinstance(v, bool):
            return v
        if v in (0, 1, "0", "1"):
            return bool(int(v))
        return self._fail(key, "Nilai harus true atau false.")

    def email(self, key="email", label="Email"):
        v = self.text(key, label, 120)
        if v and not EMAIL_RE.match(v):
            return self._fail(key, f"Format {label.lower()} tidak valid.")
        return v.lower() if v else v

    def merge(self, sub, prefix):
        """Gabungkan error dari validator anak, mis. 'divisions[0].name'."""
        for k, v in sub.errors.items():
            self.errors.setdefault(f"{prefix}.{k}", v)

    def done(self):
        if self.errors:
            first = next(iter(self.errors.values()))
            raise ApiError(422, first, self.errors)


def today():
    return date.today()
