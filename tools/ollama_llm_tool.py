import requests

from tools.llm_tool import LLMTool


class OllamaLLMTool(LLMTool):
    """
    Ollama implementation of the LLM tool.
    Uses a locally running Ollama model.
    """

    BASE_URL = "http://localhost:11434"

    def __init__(
        self,
        model: str = "llama3.2",
        base_url: str = BASE_URL,
    ):
        if not isinstance(model, str):
            raise ValueError("Model must be a string.")

        model = model.strip()

        if not model:
            raise ValueError("Model cannot be empty.")

        if not isinstance(base_url, str):
            raise ValueError("Base URL must be a string.")

        base_url = base_url.strip().rstrip("/")

        if not base_url:
            raise ValueError("Base URL cannot be empty.")

        self.model = model
        self.base_url = base_url

    def generate_response(self, prompt: str) -> str:
        """
        Send a prompt to the local Ollama model
        and return the generated response.
        """
        if not isinstance(prompt, str):
            raise ValueError("Prompt must be a string.")

        prompt = prompt.strip()

        if not prompt:
            raise ValueError("Prompt cannot be empty.")

        response = requests.post(
            f"{self.base_url}/api/generate",
            json={
                "model": self.model,
                "prompt": prompt,
                "stream": False,
            },
            timeout=120,
        )

        response.raise_for_status()

        data = response.json()

        return data["response"]