import os

from flask import Flask

from . import db, routes


def create_app(database_path=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-change-me")
    app.config["DATABASE"] = database_path or os.environ.get(
        "DATABASE_PATH", "/data/app.db"
    )
    db.init_db(app.config["DATABASE"])
    app.teardown_appcontext(db.close_db)
    app.register_blueprint(routes.bp)
    return app
