"""LLM provider implementations and environment detection."""

import os
from typing import Optional, Protocol

from google import genai

from codelesson.exceptions import ConfigurationError, LLMError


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


class GeminiProvider:
    """Google Gemini backend supporting API key and Vertex AI modes."""

    name = "GEMINI"

    def __init__(self, model: Optional[str] = None) -> None:
        self.model = model or os.getenv("GEMINI_MODEL", "gemini-2.5-pro")
        project_id = os.getenv("GEMINI_PROJECT_ID")
        api_key = os.getenv("GEMINI_API_KEY")
        if project_id:
            self.client = genai.Client(
                vertexai=True,
                project=project_id,
                location=os.getenv("GEMINI_LOCATION", "us-central1"),
            )
        elif api_key:
            self.client = genai.Client(api_key=api_key)
        else:
            raise ConfigurationError(
                "GEMINI_PROJECT_ID or GEMINI_API_KEY must be set."
            )

    def generate(self, prompt: str) -> str:
        """Generate text from Gemini for the provided prompt."""
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=[prompt],
            )
            return response.text or ""
        except Exception as exc:
            raise LLMError(f"Gemini request failed: {exc}") from exc
