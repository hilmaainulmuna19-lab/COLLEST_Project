from flask import Blueprint, request

from controllers import admin_controller as admin
from controllers import rundowns_controller as rundowns
from errors import ok
from security import organizer_required

bp = Blueprint("admin", __name__, url_prefix="/api/admin")


@bp.get("/stats")
@organizer_required
def stats():
    return ok(admin.stats())


@bp.get("/activity-logs")
@organizer_required
def logs():
    return ok(admin.activity_logs(request.args))


@bp.get("/rundowns")
@organizer_required
def rundowns_list():
    return ok(rundowns.admin_list(request.args))
