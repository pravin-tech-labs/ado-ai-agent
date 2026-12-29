
from agent.prompts import CommitMessagePromptBuilder
from tools.llm_tool import LLMTool


class CommitMessageGenerator:
    """
    Generates Git commit messages using an LLM.
    """

    def __init__(
        self,
        llm_tool: LLMTool,
        prompt_builder: CommitMessagePromptBuilder | None = None,
    ):
        if not isinstance(llm_tool, LLMTool):
            raise ValueError("LLM tool must be an instance of LLMTool.")

        self.llm_tool = llm_tool
        self.prompt_builder = (
            prompt_builder
            if prompt_builder is not None
            else CommitMessagePromptBuilder()
        )

    def generate(self, changes: str) -> str:
        if not isinstance(changes, str):
            raise ValueError("Changes must be a string.")

        changes = changes.strip()

        if not changes:
            raise ValueError("Changes cannot be empty.")

        prompt = self.prompt_builder.build(changes)
        response = self.llm_tool.generate_response(prompt)

        commit_message = response.strip()

        if not commit_message:
            raise ValueError("LLM returned an empty commit message.")

        if "\n" in commit_message or len(commit_message) > 72:
            raise ValueError("LLM returned an invalid commit message.")

        return commit_message
