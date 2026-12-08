"""LLM provider protocol and configuration helpers."""

import os
from typing import Optional, Protocol

from codelesson.exceptions import ConfigurationError


class LLMProvider(Protocol):
    """Protocol implemented by all Codelesson LLM backends."""

    name: str
    model: str

    def generate(self, prompt: str) -> str:
        """Return completion text for the given prompt."""
        ...


def detect_provider() -> str:
    """Resolve active LLM provider name from environment variables."""
    explicit = os.getenv("LLM_PROVIDER")
    if explicit:
        return explicit.strip().upper()
    if os.getenv("GEMINI_PROJECT_ID") or os.getenv("GEMINI_API_KEY"):
        return "GEMINI"
    raise ConfigurationError(
        "No LLM provider configured. Set LLM_PROVIDER or GEMINI_API_KEY."
    )


def get_active_model_name(provider: Optional[str] = None) -> str:
    """Return the configured model name for the active provider."""
    prov = provider or detect_provider()
    if prov == "GEMINI":
        return os.getenv("GEMINI_MODEL", "gemini-2.5-pro")
    return os.getenv(f"{prov}_MODEL", "default")
