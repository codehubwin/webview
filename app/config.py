"""Application configuration loaded from environment variables.

Secrets and environment-specific values must never be hard-coded. They are read
from the process environment (optionally populated from a local ``.env`` file via
``python-dotenv``). See ``.env.example`` for the full list of supported keys.
"""
from __future__ import annotations

import os
from datetime import timedelta


def _bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _normalize_db_url(url: str) -> str:
    # SQLAlchemy 2.x requires the ``postgresql://`` scheme; many providers still
    # hand out the legacy ``postgres://`` form.
    if url.startswith("postgres://"):
        return url.replace("postgres://", "postgresql://", 1)
    return url


class BaseConfig:
    """Base configuration shared across all environments."""

    # Core Flask
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-insecure-change-me")
    JSON_SORT_KEYS = False
    PROPAGATE_EXCEPTIONS = True

    # Database
    SQLALCHEMY_DATABASE_URI = _normalize_db_url(
        os.environ.get("DATABASE_URL", "sqlite:///app.db")
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}

    # JWT auth
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", SECRET_KEY)
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(
        minutes=int(os.environ.get("JWT_ACCESS_TOKEN_MINUTES", "30"))
    )
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(
        days=int(os.environ.get("JWT_REFRESH_TOKEN_DAYS", "30"))
    )

    # Maximum accepted request body size (safety limit for JSON payloads).
    MAX_CONTENT_LENGTH = int(os.environ.get("MAX_CONTENT_MB", "10")) * 1024 * 1024

    # CORS - comma separated list of allowed origins
    CORS_ORIGINS = [
        o.strip()
        for o in os.environ.get("CORS_ORIGINS", "http://localhost:8080").split(",")
        if o.strip()
    ]

    # AI provider selection (provider-agnostic abstraction layer).
    # Defaults to the inert "mock" provider so no external provider is hard-coded.
    AI_PROVIDER = os.environ.get("AI_PROVIDER", "mock")
    AI_API_KEY = os.environ.get("AI_API_KEY")
    AI_API_BASE_URL = os.environ.get("AI_API_BASE_URL")
    AI_DEFAULT_MODEL = os.environ.get("AI_DEFAULT_MODEL")

    # OpenAPI / docs (flask-smorest)
    API_TITLE = "AI Resume Builder API"
    API_VERSION = "v1"
    OPENAPI_VERSION = "3.0.3"
    OPENAPI_URL_PREFIX = "/"
    OPENAPI_SWAGGER_UI_PATH = "/docs"
    OPENAPI_SWAGGER_UI_URL = "https://cdn.jsdelivr.net/npm/swagger-ui-dist/"
    OPENAPI_REDOC_PATH = "/redoc"
    OPENAPI_REDOC_URL = (
        "https://cdn.jsdelivr.net/npm/redoc@next/bundles/redoc.standalone.js"
    )


class DevelopmentConfig(BaseConfig):
    DEBUG = True


class TestingConfig(BaseConfig):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = os.environ.get("TEST_DATABASE_URL", "sqlite:///:memory:")
    JWT_SECRET_KEY = "testing-secret-key-that-is-long-enough-for-hs256"


class ProductionConfig(BaseConfig):
    DEBUG = False

    def __init__(self) -> None:
        # Fail fast if critical secrets are left at their insecure defaults.
        if self.SECRET_KEY == "dev-insecure-change-me":
            raise RuntimeError("SECRET_KEY must be set in production")


_CONFIG_MAP = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}


def get_config(name: str | None = None):
    """Return the config class for ``name`` (falls back to ``FLASK_ENV``)."""
    env = (name or os.environ.get("FLASK_ENV", "development")).lower()
    return _CONFIG_MAP.get(env, DevelopmentConfig)
