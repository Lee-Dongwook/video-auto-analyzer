
from unittest.mock import patch

from app.infrastructure.llm.factory import get_llm_provider
from app.infrastructure.llm.ollama import OllamaProvider


def test_factory_returns_ollama_provider():
    with patch("app.infrastructure.llm.factory.settings") as mock_settings:
        mock_settings.llm_provider = "ollama"

        provider = get_llm_provider()

    assert isinstance(provider, OllamaProvider)


def test_factory_rejects_unsupported_provider():
    with patch("app.infrastructure.llm.factory.settings") as mock_settings:
        mock_settings.llm_provider = "unsupported"

        try:
            get_llm_provider()
            assert False, "Expected ValueError"
        except ValueError as error:
            assert "Unsupported LLM provider" in str(error)
