from flask import Blueprint, request

from controllers import events_controller as c
from errors import ok
from security import organizer_required
from validation import json_body

bp = Blueprint("events", __name__, url_prefix="/api/events")


@bp.get("")
def list_events():
    return ok(c.list_events(request.args))


@bp.get("/<int:eid>")
def get_event(eid):
    return ok(c.get_event(eid))


@bp.post("")
@organizer_required
def create_event():
    return ok(c.create_event(json_body()), 201)


@bp.put("/<int:eid>")
@organizer_required
def update_event(eid):
    return ok(c.update_event(eid, json_body()))


@bp.patch("/<int:eid>/status")
@organizer_required
def set_status(eid):
    return ok(c.set_status(eid, json_body()))


@bp.delete("/<int:eid>")
@organizer_required
def delete_event(eid):
    c.delete_event(eid)
    return ok({"deleted": eid})
