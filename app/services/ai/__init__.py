"""Provider-agnostic AI service package."""
from app.services.ai.base import (
    AIMessage,
    AIProvider,
    AIProviderError,
    TextGenerationRequest,
    TextGenerationResult,
)
from app.services.ai.registry import (
    available_providers,
    get_ai_provider,
    register_provider,
)

__all__ = [
    "AIMessage",
    "AIProvider",
    "AIProviderError",
    "TextGenerationRequest",
    "TextGenerationResult",
    "available_providers",
    "get_ai_provider",
    "register_provider",
]
