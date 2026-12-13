from flask import Blueprint

from controllers import rundowns_controller as c
from errors import ok
from security import login_required
from validation import json_body

bp = Blueprint("rundowns", __name__, url_prefix="/api/rundowns")


@bp.get("")
@login_required
def list_mine():
    return ok(c.list_mine())


@bp.get("/current")
@login_required
def current():
    return ok(c.current())  # rundown terakhir diubah, atau null


@bp.get("/<int:rid>")
@login_required
def get(rid):
    return ok(c.get(rid))


@bp.post("")
@login_required
def create():
    return ok(c.create(json_body()), 201)


@bp.put("/<int:rid>")
@login_required
def update(rid):
    return ok(c.update(rid, json_body()))


@bp.delete("/<int:rid>")
@login_required
def delete(rid):
    c.delete(rid)
    return ok({"deleted": rid})
