import os

from flask import Flask, jsonify

from config import Config
from app.extensions import cors, db, jwt, migrate


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    if os.environ.get("DATABASE_URL"):
        # Config.SQLALCHEMY_DATABASE_URI is baked in at first import of the
        # config module, so re-read the env var here too — otherwise tests
        # that set DATABASE_URL per-test (see tests/conftest.py) would all
        # share whichever URI was current the first time this module loaded.
        app.config["SQLALCHEMY_DATABASE_URI"] = os.environ["DATABASE_URL"]

    db.init_app(app)
    jwt.init_app(app)
    migrate.init_app(app, db)
    cors.init_app(app)

    with app.app_context():
        from app import models  # noqa: F401  (registers models with SQLAlchemy)
        from app.api import register_api

        register_api(app)

    @app.get("/api/health")
    def health():
        return jsonify(status="ok")

    return app
