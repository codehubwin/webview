"""AI provider registry and factory.

Maps a provider name (from the ``AI_PROVIDER`` env var) to an :class:`AIProvider`
implementation. New providers register themselves here without any call site
needing to know which concrete provider is active.
"""
from __future__ import annotations

from typing import Callable

from flask import current_app

from app.services.ai.base import AIProvider
from app.services.ai.providers.mock import MockAIProvider

# Registry of available providers. Only the inert "mock" provider ships by
# default; real providers (openai, anthropic, gemini, ...) can be added as new
# modules under ``providers/`` and registered here.
_PROVIDERS: dict[str, Callable[..., AIProvider]] = {
    "mock": MockAIProvider,
}


def register_provider(name: str, factory: Callable[..., AIProvider]) -> None:
    _PROVIDERS[name] = factory


def available_providers() -> list[str]:
    return sorted(_PROVIDERS)


def get_ai_provider() -> AIProvider:
    """Instantiate the provider selected by application config."""
    name = current_app.config.get("AI_PROVIDER", "mock")
    factory = _PROVIDERS.get(name)
    if factory is None:
        raise ValueError(
            f"Unknown AI_PROVIDER '{name}'. Available: {available_providers()}"
        )
    return factory(
        api_key=current_app.config.get("AI_API_KEY"),
        base_url=current_app.config.get("AI_API_BASE_URL"),
        default_model=current_app.config.get("AI_DEFAULT_MODEL"),
    )
