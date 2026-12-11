from functools import wraps

from flask import Blueprint, jsonify, request, session
from werkzeug.security import check_password_hash

from models import User

bp = Blueprint("auth", __name__, url_prefix="/api")


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user" not in session:
            return jsonify(error="Please sign in"), 401
        return view(*args, **kwargs)
    return wrapped


@bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    user = User.query.filter_by(username=str(data.get("username", ""))).first()
    if not user or not check_password_hash(user.password_hash, str(data.get("password", ""))):
        return jsonify(error="Wrong username or password"), 401
    session["user"] = user.username
    return jsonify(user=user.username)


@bp.post("/logout")
def logout():
    session.clear()
    return jsonify(ok=True)


@bp.get("/me")
@login_required
def me():
    return jsonify(user=session["user"])
