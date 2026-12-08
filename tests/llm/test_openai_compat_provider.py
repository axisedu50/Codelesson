from unittest.mock import MagicMock, patch

import pytest
import requests

from codelesson.exceptions import ConfigurationError, LLMError
from codelesson.llm.providers import OpenAICompatibleProvider


def test_openai_compat_success_and_errors(monkeypatch):
    monkeypatch.setenv("OLLAMA_MODEL", "llama3")
    monkeypatch.setenv("OLLAMA_BASE_URL", "http://localhost:11434")
    prov = OpenAICompatibleProvider("OLLAMA")

    ok_resp = MagicMock()
    ok_resp.json.return_value = {"choices": [{"message": {"content": "answer"}}]}
    with patch("codelesson.llm.providers.requests.post", return_value=ok_resp):
        assert prov.generate("hi") == "answer"

    with patch(
        "codelesson.llm.providers.requests.post",
        side_effect=requests.exceptions.Timeout(),
    ):
        with pytest.raises(LLMError, match="timed out"):
            prov.generate("hi")

    bad_resp = MagicMock()
    bad_resp.json.return_value = {"unexpected": []}
    with patch("codelesson.llm.providers.requests.post", return_value=bad_resp):
        with pytest.raises(LLMError, match="Invalid response"):
            prov.generate("hi")


def test_openai_compat_missing_env(monkeypatch):
    monkeypatch.delenv("XAI_MODEL", raising=False)
    with pytest.raises(ConfigurationError):
        OpenAICompatibleProvider("XAI")
