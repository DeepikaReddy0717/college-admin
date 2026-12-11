import math

from flask import Blueprint, jsonify, request
from sqlalchemy import func, or_
from sqlalchemy.exc import IntegrityError

from models import Faculty, Student, db
from .auth import login_required

bp = Blueprint("grid", __name__, url_prefix="/api")
RESOURCES = {"students": Student, "faculty": Faculty}


def to_dict(row):
    return {key: getattr(row, key) for key in ("id", *row.fields)}


def clean(model, data):
    values = {}
    for key, kind in model.fields.items():
        raw = str(data.get(key, "")).strip()
        if not raw:
            raise ValueError(f"{key} is required")
        try:
            values[key] = kind(raw)
        except ValueError:
            raise ValueError(f"{key} must be a number")
        if key in model.limits:
            low, high = model.limits[key]
            if not low <= values[key] <= high:
                raise ValueError(f"{key} must be between {low} and {high}")
    if "@" not in values["email"]:
        raise ValueError("email is not valid")
    return values


def save(model, row):
    try:
        values = clean(model, request.get_json(silent=True) or {})
        for key, value in values.items():
            setattr(row, key, value)
        db.session.add(row)
        db.session.commit()
    except ValueError as error:
        return jsonify(error=str(error)), 400
    except IntegrityError:
        db.session.rollback()
        return jsonify(error="ID or email already exists"), 409
    return jsonify(to_dict(row))


@bp.get("/stats")
@login_required
def stats():
    result = {}
    for name, model in RESOURCES.items():
        groups = db.session.query(model.department, func.count()).group_by(model.department).all()
        result[name] = {"total": model.query.count(), "departments": dict(groups)}
    return jsonify(result)


@bp.route("/<any(students, faculty):name>", methods=["GET", "POST"])
@login_required
def collection(name):
    model = RESOURCES[name]
    if request.method == "POST":
        return save(model, model())
    query = model.query
    term = request.args.get("search", "").strip()
    if term:
        query = query.filter(or_(*(getattr(model, f).icontains(term, autoescape=True) for f in model.searchable)))
    column = getattr(model, model.range_field)
    low = request.args.get("min", type=float)
    high = request.args.get("max", type=float)
    if low is not None:
        query = query.filter(column >= low)
    if high is not None:
        query = query.filter(column <= high)
    sort = request.args.get("sort", "id")
    order = getattr(model, sort if sort in model.fields else "id")
    if request.args.get("order") == "desc":
        order = order.desc()
    total = query.count()
    pages = max(1, math.ceil(total / 8))
    page = min(max(1, request.args.get("page", 1, type=int)), pages)
    rows = query.order_by(order, model.id).offset((page - 1) * 8).limit(8).all()
    return jsonify(rows=[to_dict(r) for r in rows], total=total, page=page, pages=pages)


@bp.route("/<any(students, faculty):name>/<int:item_id>", methods=["PUT", "DELETE"])
@login_required
def item(name, item_id):
    model = RESOURCES[name]
    row = db.get_or_404(model, item_id)
    if request.method == "PUT":
        return save(model, row)
    db.session.delete(row)
    db.session.commit()
    return jsonify(ok=True)
