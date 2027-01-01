from config.settings import settings
from tools.llm_tool import LLMTool
from tools.ollama_llm_tool import OllamaLLMTool
from tools.openai_llm_tool import OpenAILLMTool


class LLMFactory:
    """
    Creates the configured LLM provider.
    """

    @staticmethod
    def create() -> LLMTool:
        provider = settings.llm_provider

        if provider == "ollama":
            return OllamaLLMTool(
                model=settings.ollama_model,
                base_url=settings.ollama_base_url,
            )

        if provider == "openai":
            return OpenAILLMTool(
                api_key=settings.openai_api_key,
            )

        raise ValueError(
            f"Unsupported LLM provider: '{provider}'. "
            "Supported providers are: ollama, openai."
        )