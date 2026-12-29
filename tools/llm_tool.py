from abc import ABC, abstractmethod


class LLMTool(ABC):
    """
    Abstract interface for Large Language Model operations.
    """

    @abstractmethod
    def generate_response(self, prompt: str) -> str:
        """
        Send a prompt to the LLM and return its response.
        """
        raise NotImplementedError