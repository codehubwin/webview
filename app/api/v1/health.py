"""Health & metadata endpoints."""
from __future__ import annotations

from flask.views import MethodView
from flask_smorest import Blueprint

from app.services.ai import available_providers

blp = Blueprint(
    "health",
    "health",
    url_prefix="/api/v1",
    description="Service health and metadata",
)


@blp.route("/health")
class Health(MethodView):
    def get(self):
        """Liveness probe."""
        return {"status": "ok"}


@blp.route("/meta")
class Meta(MethodView):
    def get(self):
        """Service metadata (API version, available AI providers)."""
        return {
            "api_version": "v1",
            "ai_providers": available_providers(),
        }
