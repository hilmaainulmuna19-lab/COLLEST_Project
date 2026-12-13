from flask import Blueprint, request

from controllers import orders_controller as c
from errors import ok
from security import login_required, organizer_required
from validation import json_body

bp = Blueprint("orders", __name__, url_prefix="/api")


@bp.post("/vendor-orders")
@login_required
def create():
    return ok(c.create(json_body()), 201)


@bp.get("/vendor-orders/me")
@login_required
def mine():
    return ok(c.mine())


@bp.get("/vendor-orders/<int:oid>")
@login_required
def get_order(oid):
    return ok(c.get_order(oid))


@bp.patch("/vendor-orders/<int:oid>/cancel")
@login_required
def cancel(oid):
    return ok(c.cancel_mine(oid))


@bp.get("/admin/vendor-orders")
@organizer_required
def admin_list():
    return ok(c.admin_list(request.args))


@bp.patch("/admin/vendor-orders/<int:oid>")
@organizer_required
def admin_update(oid):
    return ok(c.admin_update(oid, json_body()))


@bp.delete("/admin/vendor-orders/<int:oid>")
@organizer_required
def admin_delete(oid):
    c.admin_delete(oid)
    return ok({"deleted": oid})
