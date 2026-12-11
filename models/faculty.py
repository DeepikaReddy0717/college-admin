from . import db


class Faculty(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    emp_id = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    department = db.Column(db.String(20), nullable=False)
    designation = db.Column(db.String(40), nullable=False)
    experience = db.Column(db.Integer, nullable=False)

    fields = {"emp_id": str, "name": str, "email": str, "department": str, "designation": str, "experience": int}
    limits = {"experience": (0, 60)}
    searchable = ("emp_id", "name", "email", "department", "designation")
    range_field = "experience"
