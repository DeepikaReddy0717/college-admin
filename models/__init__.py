from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from .student import Student
from .faculty import Faculty
from .user import User
