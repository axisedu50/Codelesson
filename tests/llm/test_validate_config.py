import pytest

from codelesson.exceptions import ConfigurationError
from codelesson.llm.providers import validate_llm_config


def test_validate_llm_config(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "GEMINI")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_PROJECT_ID", raising=False)
    with pytest.raises(ConfigurationError):
        validate_llm_config()

    monkeypatch.setenv("GEMINI_API_KEY", "k")
    assert validate_llm_config() == ("GEMINI", "gemini-2.5-pro")
