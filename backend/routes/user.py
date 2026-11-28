from flask import Blueprint, request

from models import public_user, update_user_name, update_user_password, verify_login
from utils import fail, login_required, ok

user_bp = Blueprint("user", __name__, url_prefix="/api/user")


@user_bp.get("/profile")
@login_required
def profile(user):
    return ok({"user": public_user(user)})


@user_bp.put("/profile")
@login_required
def update_profile(user):
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    if not name:
        return fail("Please enter your name.")
    return ok({"user": public_user(update_user_name(user["id"], name))})


@user_bp.post("/password")
@login_required
def change_password(user):
    data = request.get_json(silent=True) or {}
    current_password = data.get("current_password") or ""
    new_password = data.get("new_password") or ""
    if not verify_login(user["email"], current_password):
        return fail("Current password is incorrect.")
    if len(new_password) < 8:
        return fail("New password must be at least 8 characters long.")
    update_user_password(user["id"], new_password)
    return ok({"message": "Password updated."})