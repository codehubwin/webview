"""Versioned API registration.

API versioning strategy: each major version lives in its own subpackage
(``app/api/v1``, ``app/api/v2`` ...) and exposes a ``register_vN(api)`` function.
URLs are prefixed with ``/api/vN``. New versions are added side-by-side so older
clients keep working; breaking changes go into a new version rather than mutating
an existing one.
"""
from __future__ import annotations

from flask_smorest import Api

from app.api.v1 import register_v1


def register_api(api: Api) -> None:
    register_v1(api)
