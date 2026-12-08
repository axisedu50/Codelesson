from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from codelesson.exceptions import ConfigurationError, LLMError
from codelesson.llm.providers import GeminiProvider, detect_provider


def test_detect_provider(monkeypatch):
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    monkeypatch.delenv("GEMINI_PROJECT_ID", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with pytest.raises(ConfigurationError):
        detect_provider()

    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    assert detect_provider() == "GEMINI"

    monkeypatch.setenv("LLM_PROVIDER", "openrouter")
    assert detect_provider() == "OPENROUTER"


def test_gemini_provider_api_key_and_vertex(monkeypatch):
    monkeypatch.delenv("GEMINI_PROJECT_ID", raising=False)
    monkeypatch.setenv("GEMINI_API_KEY", "abc")
    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = SimpleNamespace(text="ok")
    with patch("codelesson.llm.providers.genai.Client", return_value=mock_client) as cls:
        prov = GeminiProvider()
        assert prov.generate("hello") == "ok"
        cls.assert_called_once_with(api_key="abc")

    monkeypatch.setenv("GEMINI_PROJECT_ID", "proj-1")
    mock_client.models.generate_content.side_effect = RuntimeError("quota")
    with patch("codelesson.llm.providers.genai.Client", return_value=mock_client):
        prov = GeminiProvider()
        with pytest.raises(LLMError, match="quota"):
            prov.generate("hello")
