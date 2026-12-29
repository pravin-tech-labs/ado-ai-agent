
from agent.prompts import BranchNamePromptBuilder
from tools.llm_tool import LLMTool


class BranchNameGenerator:
    """
    Generates Git branch names using an LLM.
    """

    def __init__(
        self,
        llm_tool: LLMTool,
        prompt_builder: BranchNamePromptBuilder | None = None,
    ):
        if not isinstance(llm_tool, LLMTool):
            raise ValueError("LLM tool must be an instance of LLMTool.")

        self.llm_tool = llm_tool
        self.prompt_builder = (
            prompt_builder
            if prompt_builder is not None
            else BranchNamePromptBuilder()
        )

    def generate(self, task_description: str) -> str:
        if not isinstance(task_description, str):
            raise ValueError("Task description must be a string.")

        task_description = task_description.strip()

        if not task_description:
            raise ValueError("Task description cannot be empty.")

        prompt = self.prompt_builder.build(task_description)

        response = self.llm_tool.generate_response(prompt)

        branch_name = response.strip()

        if not branch_name:
            raise ValueError("LLM returned an empty branch name.")

        if (
            "/" in branch_name
            or " " in branch_name
            or not branch_name.islower()
            or not all(
                character.isalnum() or character == "-"
                for character in branch_name
            )
        ):
            raise ValueError("LLM returned an invalid branch name.")

        return branch_name
