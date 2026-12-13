from flask import Blueprint, request

from controllers import applications_controller as c
from errors import ok
from security import login_required, organizer_required
from validation import json_body

bp = Blueprint("applications", __name__, url_prefix="/api")


@bp.post("/applications")
@login_required
def create():
    return ok(c.create(json_body()), 201)


@bp.get("/applications/me")
@login_required
def mine():
    return ok(c.mine())


@bp.delete("/applications/me")
@login_required
def cancel_mine():
    c.cancel_mine()
    return ok({"cancelled": True})


@bp.get("/admin/applications")
@organizer_required
def admin_list():
    return ok(c.admin_list(request.args))


@bp.patch("/admin/applications/<int:app_id>")
@organizer_required
def admin_set_status(app_id):
    return ok(c.admin_set_status(app_id, json_body()))


@bp.delete("/admin/applications/<int:app_id>")
@organizer_required
def admin_delete(app_id):
    c.admin_delete(app_id)
    return ok({"deleted": app_id})
