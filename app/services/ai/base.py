"""Provider-agnostic AI abstraction layer.

This defines the *interface* every concrete AI provider must implement. No
specific vendor (OpenAI, Anthropic, Gemini, Replicate, etc.) is referenced here
or wired by default — the active provider is selected at runtime via the
``AI_PROVIDER`` environment variable and resolved through the registry.

Actual AI feature implementations (resume generation, image background removal,
upscaling, ...) are intentionally NOT built yet; this layer only establishes the
seam so they can be added later without touching call sites.
"""
from __future__ import annotations

import abc
from dataclasses import dataclass, field
from typing import Any


@dataclass
class AIMessage:
    role: str  # "system" | "user" | "assistant"
    content: str


@dataclass
class TextGenerationRequest:
    messages: list[AIMessage]
    model: str | None = None
    max_tokens: int | None = None
    temperature: float = 0.7
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class TextGenerationResult:
    text: str
    model: str
    provider: str
    tokens_used: int = 0
    raw: dict[str, Any] = field(default_factory=dict)


class AIProviderError(RuntimeError):
    """Raised when a provider cannot fulfil a request."""


class AIProvider(abc.ABC):
    """Abstract base class for all AI providers.

    Concrete providers are constructed with their configuration (api key, base
    url, default model) and must implement :meth:`generate_text`. Additional
    capability methods (e.g. ``remove_background``, ``upscale_image``) can be
    added to this interface as those features are designed.
    """

    name: str = "base"

    def __init__(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        default_model: str | None = None,
    ) -> None:
        self.api_key = api_key
        self.base_url = base_url
        self.default_model = default_model

    @abc.abstractmethod
    def generate_text(self, request: TextGenerationRequest) -> TextGenerationResult:
        """Generate text from a structured prompt."""

    def health_check(self) -> dict[str, Any]:
        """Lightweight readiness probe for the provider."""
        return {"provider": self.name, "configured": bool(self.api_key)}
