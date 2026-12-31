
from tools.llm_tool import LLMTool
from models.pr_content import PullRequestContent
from agent.pr_description_prompt_builder import (
    PRDescriptionPromptBuilder,
)

class PRDescriptionGenerator:
    """
    Generates pull request titles and descriptions using an LLM.
    """

    def __init__(
        self,
        llm_tool: LLMTool,
        prompt_builder: PRDescriptionPromptBuilder | None = None,
    ):
        if not isinstance(llm_tool, LLMTool):
            raise ValueError("LLM tool must be an instance of LLMTool.")

        self.llm_tool = llm_tool
        self.prompt_builder = (
            prompt_builder
            if prompt_builder is not None
            else PRDescriptionPromptBuilder()
        )

    def generate(self, change_summary: str) -> PullRequestContent:
        if not isinstance(change_summary, str):
            raise ValueError("Change summary must be a string.")

        change_summary = change_summary.strip()

        if not change_summary:
            raise ValueError("Change summary cannot be empty.")

        prompt = self.prompt_builder.build(change_summary)

        response = self.llm_tool.generate_response(prompt)

        return self._parse_response(response)

    def _parse_response(self, response: str) -> PullRequestContent:
        if not isinstance(response, str):
            raise ValueError("LLM response must be a string.")

        response = response.strip()

        if not response:
            raise ValueError("LLM returned an empty response.")

        if "TITLE:" not in response or "DESCRIPTION:" not in response:
            raise ValueError("LLM response has an invalid format.")

        title_part, description_part = response.split(
            "DESCRIPTION:", 1
        )

        title = title_part.split("TITLE:", 1)[1].strip()
        description = description_part.strip()

        if not title:
            raise ValueError("Generated PR title cannot be empty.")

        if len(title) > 72:
            raise ValueError("Generated PR title exceeds 72 characters.")

        if not description:
            raise ValueError("Generated PR description cannot be empty.")

        return PullRequestContent(
            title=title,
            description=description,
        )
