"""API v1 blueprint registration."""
from __future__ import annotations

from flask_smorest import Api

from app.api.v1 import auth, health, resumes


def register_v1(api: Api) -> None:
    api.register_blueprint(health.blp)
    api.register_blueprint(auth.blp)
    api.register_blueprint(resumes.blp)
