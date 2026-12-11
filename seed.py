import os

from werkzeug.security import generate_password_hash

from models import Faculty, Student, User, db


def seed():
    if User.query.first():
        return
    db.session.add(User(username="admin", password_hash=generate_password_hash(os.getenv("ADMIN_PASSWORD", "admin123"))))
    names = ["Aarav", "Diya", "Kiran", "Meera", "Rahul", "Sana", "Vikram", "Anjali", "Farhan", "Lakshmi", "Nikhil", "Pooja"]
    departments = ["CSE", "ECE", "MECH", "CIVIL"]
    for i, name in enumerate(names):
        db.session.add(Student(roll_no=f"S{1001 + i}", name=name, email=f"{name.lower()}@college.edu", department=departments[i % 4], year=i % 4 + 1, cgpa=round(6.5 + (i * 7 % 30) / 10, 1)))
    for i, name in enumerate(["Dr. Rao", "Dr. Iyer", "Prof. Khan", "Prof. Das", "Dr. Reddy", "Prof. Nair"]):
        db.session.add(Faculty(emp_id=f"F{101 + i}", name=name, email=f"f{101 + i}@college.edu", department=departments[i % 4], designation=["Professor", "Assistant Professor", "Associate Professor"][i % 3], experience=3 + i * 4))
    db.session.commit()
