import re

from flask import Blueprint, request, session

from models import create_user, get_user_by_email, public_user, verify_login
from utils import current_user, fail, ok

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@auth_bp.post("/signup")
def signup():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    if not name:
        return fail("Please enter your name.")
    if not EMAIL_RE.match(email):
        return fail("Please enter a valid email address.")
    if len(password) < 8:
        return fail("Password must be at least 8 characters long.")
    if get_user_by_email(email):
        return fail("An account with this email already exists.", 409)
    user = create_user(name, email, password)   # hashed inside models, never plain text
    session["user_id"] = user["id"]
    session.permanent = True
    return ok({"user": public_user(user)})


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    user = verify_login(email, password)
    if not user:
        return fail("Invalid email or password.", 401)
    session["user_id"] = user["id"]
    session.permanent = True
    return ok({"user": public_user(user)})


@auth_bp.post("/logout")
def logout():
    session.clear()
    return ok({"message": "Logged out."})


@auth_bp.get("/me")
def me():
    user = current_user()
    if not user:
        return fail("Session expired. Please login again.", 401)
    return ok({"user": public_user(user)})


@auth_bp.post("/forgot")
def forgot():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    if not EMAIL_RE.match(email):
        return fail("Please enter a valid email address.")
    # Honest behaviour: no SMTP/email service is configured by default.
    return fail("Password reset emails are not configured on this server. "
                "Please contact the administrator.", 501)