from . import db


class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    roll_no = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    department = db.Column(db.String(20), nullable=False)
    year = db.Column(db.Integer, nullable=False)
    cgpa = db.Column(db.Float, nullable=False)

    fields = {"roll_no": str, "name": str, "email": str, "department": str, "year": int, "cgpa": float}
    limits = {"year": (1, 4), "cgpa": (0, 10)}
    searchable = ("roll_no", "name", "email", "department")
    range_field = "cgpa"
