"""LLM provider implementations and environment detection."""

import os
from typing import Dict, Optional, Protocol

import requests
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


def validate_llm_config() -> tuple[str, str]:
    """Validate environment configuration and return (provider, model)."""
    prov = detect_provider()
    if prov == "GEMINI":
        if not (os.getenv("GEMINI_PROJECT_ID") or os.getenv("GEMINI_API_KEY")):
            raise ConfigurationError(
                "GEMINI_PROJECT_ID or GEMINI_API_KEY must be set."
            )
        return prov, get_active_model_name(prov)
    if not os.getenv(f"{prov}_MODEL"):
        raise ConfigurationError(f"{prov}_MODEL is required.")
    if not os.getenv(f"{prov}_BASE_URL"):
        raise ConfigurationError(f"{prov}_BASE_URL is required.")
    return prov, get_active_model_name(prov)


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


class OpenAICompatibleProvider:
    """Generic OpenAI-compatible chat completions provider."""

    def __init__(
        self,
        provider_name: str,
        temperature: float = 0.7,
        timeout: int = 120,
    ) -> None:
        self.name = provider_name.upper()
        self.temperature = temperature
        self.timeout = timeout
        self.model = os.getenv(f"{self.name}_MODEL", "")
        self.base_url = os.getenv(f"{self.name}_BASE_URL", "")
        self.api_key = os.getenv(f"{self.name}_API_KEY", "")
        if not self.model:
            raise ConfigurationError(f"{self.name}_MODEL is required.")
        if not self.base_url:
            raise ConfigurationError(f"{self.name}_BASE_URL is required.")

    def generate(self, prompt: str) -> str:
        """POST prompt to /v1/chat/completions and extract message text."""
        url = f"{self.base_url.rstrip('/')}/v1/chat/completions"
        headers: Dict[str, str] = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": self.temperature,
        }
        try:
            resp = requests.post(
                url, headers=headers, json=payload, timeout=self.timeout
            )
            resp.raise_for_status()
            data = resp.json()
            return str(data["choices"][0]["message"]["content"])
        except requests.exceptions.HTTPError as exc:
            raise LLMError(f"HTTP error from {self.name}: {exc}") from exc
        except requests.exceptions.ConnectionError as exc:
            raise LLMError(
                f"Failed to connect to {self.name} at {self.base_url}."
            ) from exc
        except requests.exceptions.Timeout as exc:
            raise LLMError(f"Request to {self.name} timed out.") from exc
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            raise LLMError(
                f"Invalid response payload from {self.name}."
            ) from exc
        except requests.exceptions.RequestException as exc:
            raise LLMError(f"Request failure for {self.name}: {exc}") from exc


def build_provider(provider_name: Optional[str] = None) -> LLMProvider:
    """Instantiate the configured LLMProvider."""
    prov = (provider_name or detect_provider()).upper()
    if prov == "GEMINI":
        return GeminiProvider()
    return OpenAICompatibleProvider(provider_name=prov)
