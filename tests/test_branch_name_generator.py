
import pytest

from agent.branch_name_generator import BranchNameGenerator
from tools.llm_tool import LLMTool


class FakeLLMTool(LLMTool):

    def __init__(self, response: str):
        self.response = response
        self.received_prompt = ""

    def generate_response(self, prompt: str) -> str:
        self.received_prompt = prompt
        return self.response


def test_generate_branch_name():
    llm = FakeLLMTool("github-pull-request-automation")
    generator = BranchNameGenerator(llm)

    result = generator.generate(
        "Add GitHub pull request automation"
    )

    assert result == "github-pull-request-automation"
    assert "Add GitHub pull request automation" in llm.received_prompt


def test_generate_branch_name_strips_surrounding_whitespace():
    llm = FakeLLMTool("  github-pull-request-automation  ")
    generator = BranchNameGenerator(llm)

    result = generator.generate("Add GitHub automation")

    assert result == "github-pull-request-automation"


@pytest.mark.parametrize(
    "response",
    [
        "",
        "   ",
        "Feature/GitHub-Automation",
        "github pull request",
        "github_automation",
        "github.automation",
        "GitHub-automation",
    ],
)
def test_generate_rejects_invalid_branch_name(response):
    llm = FakeLLMTool(response)
    generator = BranchNameGenerator(llm)

    with pytest.raises(
        ValueError,
        match="LLM returned",
    ):
        generator.generate("Add GitHub automation")


@pytest.mark.parametrize(
    "task_description",
    [
        "",
        "   ",
    ],
)
def test_generate_rejects_empty_task_description(task_description):
    llm = FakeLLMTool("github-automation")
    generator = BranchNameGenerator(llm)

    with pytest.raises(
        ValueError,
        match="Task description cannot be empty.",
    ):
        generator.generate(task_description)


def test_generate_rejects_invalid_task_type():
    llm = FakeLLMTool("github-automation")
    generator = BranchNameGenerator(llm)

    with pytest.raises(
        ValueError,
        match="Task description must be a string.",
    ):
        generator.generate(123)


def test_constructor_rejects_invalid_llm_tool():
    with pytest.raises(
        ValueError,
        match="LLM tool must be an instance of LLMTool.",
    ):
        BranchNameGenerator("invalid")
