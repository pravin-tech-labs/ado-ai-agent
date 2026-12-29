from openai import OpenAI

from config.settings import settings
from tools.llm_tool import LLMTool


class OpenAILLMTool(LLMTool):
    """
    OpenAI implementation of the LLM tool.
    """

    def __init__(self, api_key: str | None = None):
        api_key = (
            api_key
            if api_key is not None
            else settings.openai_api_key
        )

        if not isinstance(api_key, str):
            raise ValueError(
                "OpenAI API key must be a string."
            )

        api_key = api_key.strip()

        if not api_key:
            raise ValueError(
                "OpenAI API key is not configured."
            )

        self.api_key = api_key
        self.client = OpenAI(api_key=self.api_key)

    def generate_response(self, prompt: str) -> str:
        """
        Send a prompt to OpenAI and return the generated response.
        """
        if not isinstance(prompt, str):
            raise ValueError(
                "Prompt must be a string."
            )

        prompt = prompt.strip()

        if not prompt:
            raise ValueError(
                "Prompt cannot be empty."
            )

        response = self.client.responses.create(
            model="gpt-5-mini",
            input=prompt,
        )

        return response.output_text