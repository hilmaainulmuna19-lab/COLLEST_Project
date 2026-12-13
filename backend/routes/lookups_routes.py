"""Rute CRUD untuk kategori event, kategori vendor, dan area layanan (satu pola, tiga tabel)."""
from flask import Blueprint

from controllers import lookups_controller as c
from errors import ok
from security import organizer_required
from validation import json_body

bp = Blueprint("lookups", __name__, url_prefix="/api")


def _register(kind):
    def list_all():
        return ok(c.list_all(kind))

    @organizer_required
    def create():
        return ok(c.create(kind, json_body()), 201)

    @organizer_required
    def update(rid):
        return ok(c.update(kind, rid, json_body()))

    @organizer_required
    def delete(rid):
        c.delete(kind, rid)
        return ok({"deleted": rid})

    bp.add_url_rule(f"/{kind}", f"{kind}_list", list_all, methods=["GET"])
    bp.add_url_rule(f"/{kind}", f"{kind}_create", create, methods=["POST"])
    bp.add_url_rule(f"/{kind}/<int:rid>", f"{kind}_update", update, methods=["PUT"])
    bp.add_url_rule(f"/{kind}/<int:rid>", f"{kind}_delete", delete, methods=["DELETE"])


for _kind in c.LOOKUPS:
    _register(_kind)
