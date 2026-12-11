import os
import secrets

from flask import Flask

from models import db
from routes import auth, grid
from seed import seed


def create_app(database="sqlite:///college.db"):
    app = Flask(__name__)
    app.config.update(SQLALCHEMY_DATABASE_URI=database, SECRET_KEY=os.getenv("SECRET_KEY") or secrets.token_hex(32), SESSION_COOKIE_SAMESITE="Lax")
    db.init_app(app)
    app.register_blueprint(auth.bp)
    app.register_blueprint(grid.bp)
    app.add_url_rule("/", "index", lambda: app.send_static_file("index.html"))
    with app.app_context():
        db.create_all()
        seed()
    return app


if __name__ == "__main__":
    create_app().run(port=5000)
