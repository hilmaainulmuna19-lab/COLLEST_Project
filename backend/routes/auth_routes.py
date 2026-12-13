from flask import Blueprint, request

from controllers import auth_controller as c
from errors import ok
from security import login_required, organizer_required
from validation import json_body

bp = Blueprint("auth", __name__, url_prefix="/api")


@bp.post("/auth/register")
def register():
    return ok(c.register(json_body()), 201)


@bp.post("/auth/login")
def login():
    return ok(c.login(json_body()))


@bp.post("/auth/logout")
def logout():
    c.logout()
    return ok({"logged_out": True})


@bp.get("/auth/me")
def me():
    return ok(c.me())  # null bila belum login (bukan error, supaya halaman publik bisa memeriksa tanpa 401)


@bp.put("/users/me")
@login_required
def update_profile():
    return ok(c.update_profile(json_body()))


@bp.put("/users/me/password")
@login_required
def change_password():
    c.change_password(json_body())
    return ok({"changed": True})


@bp.get("/admin/users")
@organizer_required
def admin_users():
    return ok(c.admin_list_users(request.args))


@bp.patch("/admin/users/<int:uid>")
@organizer_required
def admin_update_user(uid):
    return ok(c.admin_update_user(uid, json_body()))
