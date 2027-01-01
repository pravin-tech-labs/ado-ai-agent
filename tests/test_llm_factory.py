import pytest
from unittest.mock import patch

from tools.llm_factory import LLMFactory
from tools.ollama_llm_tool import OllamaLLMTool
from tools.openai_llm_tool import OpenAILLMTool


def test_create_ollama_provider():
    with patch("tools.llm_factory.settings") as mock_settings:
        mock_settings.llm_provider = "ollama"
        mock_settings.ollama_model = "llama3.2"
        mock_settings.ollama_base_url = "http://localhost:11434"

        llm_tool = LLMFactory.create()

        assert isinstance(llm_tool, OllamaLLMTool)
        assert llm_tool.model == "llama3.2"


def test_create_openai_provider():
    with patch("tools.llm_factory.settings") as mock_settings:
        mock_settings.llm_provider = "openai"
        mock_settings.openai_api_key = "test-api-key"

        with patch("tools.llm_factory.OpenAILLMTool") as mock_openai:
            LLMFactory.create()

            mock_openai.assert_called_once_with(
                api_key="test-api-key"
            )


def test_create_rejects_unsupported_provider():
    with patch("tools.llm_factory.settings") as mock_settings:
        mock_settings.llm_provider = "unsupported"

        with pytest.raises(
            ValueError,
            match="Unsupported LLM provider",
        ):
            LLMFactory.create()