from flask import Blueprint, request

from controllers import vendors_controller as c
from errors import ok
from security import organizer_required
from validation import json_body

bp = Blueprint("vendors", __name__, url_prefix="/api/vendors")


@bp.get("")
def list_vendors():
    return ok(c.list_vendors(request.args))


@bp.get("/<ident>")
def get_vendor(ident):
    return ok(c.get_vendor(ident))  # ident: id angka atau slug


@bp.post("")
@organizer_required
def create_vendor():
    return ok(c.create_vendor(json_body()), 201)


@bp.put("/<int:vid>")
@organizer_required
def update_vendor(vid):
    return ok(c.update_vendor(vid, json_body()))


@bp.patch("/<int:vid>/active")
@organizer_required
def set_active(vid):
    return ok(c.set_active(vid, json_body()))


@bp.delete("/<int:vid>")
@organizer_required
def delete_vendor(vid):
    c.delete_vendor(vid)
    return ok({"deleted": vid})
