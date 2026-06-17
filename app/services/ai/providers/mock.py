"""Inert default AI provider.

The ``mock`` provider implements the :class:`AIProvider` interface without making
any external calls. It is the default so the application runs with zero AI
credentials and so call sites can be developed/tested before a real provider is
chosen. It deliberately does NOT perform real generation.
"""
from __future__ import annotations

from app.services.ai.base import (
    AIProvider,
    TextGenerationRequest,
    TextGenerationResult,
)


class MockAIProvider(AIProvider):
    name = "mock"

    def generate_text(self, request: TextGenerationRequest) -> TextGenerationResult:
        model = request.model or self.default_model or "mock-model"
        last_user = next(
            (m.content for m in reversed(request.messages) if m.role == "user"),
            "",
        )
        preview = (last_user[:80] + "...") if len(last_user) > 80 else last_user
        return TextGenerationResult(
            text=(
                "[mock AI response] No AI provider is configured. "
                f"Echoing prompt preview: {preview!r}"
            ),
            model=model,
            provider=self.name,
            tokens_used=0,
            raw={"note": "mock provider - configure AI_PROVIDER to enable real AI"},
        )
