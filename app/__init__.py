"""Application factory.

Usage::

    from app import create_app
    app = create_app()

The active configuration is selected via the ``FLASK_ENV`` environment variable
(``development`` | ``testing`` | ``production``).
"""
from __future__ import annotations

from dotenv import load_dotenv
from flask import Flask, jsonify

from app.api import register_api
from app.config import get_config
from app.extensions import api, cors, db, jwt, migrate

# Load .env as early as possible so config picks up the values.
load_dotenv()


def create_app(config_name: str | None = None) -> Flask:
    app = Flask(__name__)
    config_class = get_config(config_name)
    app.config.from_object(config_class())

    _init_extensions(app)
    _register_jwt_handlers()
    register_api(api)
    _register_error_handlers(app)

    return app


def _init_extensions(app: Flask) -> None:
    db.init_app(app)
    # Import models so Alembic autogenerate sees them.
    from app import models  # noqa: F401

    migrate.init_app(app, db)
    jwt.init_app(app)
    cors.init_app(
        app,
        resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}},
        supports_credentials=True,
    )
    api.init_app(app)


def _register_jwt_handlers() -> None:
    @jwt.expired_token_loader
    def _expired(_jwt_header, _jwt_payload):
        return jsonify(message="Token has expired.", code="token_expired"), 401

    @jwt.invalid_token_loader
    def _invalid(reason):
        return jsonify(message="Invalid token.", code="token_invalid"), 401

    @jwt.unauthorized_loader
    def _missing(reason):
        return jsonify(message="Authorization required.", code="authorization_required"), 401


def _register_error_handlers(app: Flask) -> None:
    @app.errorhandler(413)
    def _too_large(_err):
        return jsonify(message="Uploaded file is too large."), 413
