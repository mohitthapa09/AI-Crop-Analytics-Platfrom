from functools import wraps

from flask import jsonify, session

from models import get_user_by_id


def ok(data=None):
    return jsonify({"success": True, "data": data or {}})


def fail(message, status=400):
    return jsonify({"success": False, "message": message}), status


def current_user():
    uid = session.get("user_id")
    return get_user_by_id(uid) if uid else None


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        user = current_user()
        if not user:
            return fail("Session expired. Please login again.", 401)
        return fn(user, *args, **kwargs)
    return wrapper