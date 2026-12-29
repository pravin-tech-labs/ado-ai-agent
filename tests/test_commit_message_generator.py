
import pytest

from agent.commit_message_generator import CommitMessageGenerator
from tools.llm_tool import LLMTool


class FakeLLMTool(LLMTool):
    def __init__(self, response: str):
        self.response = response
        self.received_prompt = None

    def generate_response(self, prompt: str) -> str:
        self.received_prompt = prompt
        return self.response


def test_generate_commit_message():
    llm_tool = FakeLLMTool("Add AI-powered branch name generation")

    generator = CommitMessageGenerator(llm_tool)

    message = generator.generate(
        "Added BranchNameGenerator and integrated it into Agent."
    )

    assert message == "Add AI-powered branch name generation"
    assert llm_tool.received_prompt is not None
    assert "Added BranchNameGenerator" in llm_tool.received_prompt


def test_generate_commit_message_strips_whitespace():
    generator = CommitMessageGenerator(
        FakeLLMTool("  Add unit tests  ")
    )

    message = generator.generate("Added unit tests.")

    assert message == "Add unit tests"


@pytest.mark.parametrize(
    "response",
    [
        "",
        "   ",
    ],
)
def test_generate_rejects_empty_response(response):
    generator = CommitMessageGenerator(FakeLLMTool(response))

    with pytest.raises(ValueError, match="LLM returned an empty commit message"):
        generator.generate("Added unit tests.")


@pytest.mark.parametrize(
    "response",
    [
        "Add unit tests\nUpdate documentation",
        "A" * 73,
    ],
)
def test_generate_rejects_invalid_response(response):
    generator = CommitMessageGenerator(FakeLLMTool(response))

    with pytest.raises(ValueError, match="LLM returned an invalid commit message"):
        generator.generate("Added unit tests.")


def test_generate_rejects_empty_changes():
    generator = CommitMessageGenerator(FakeLLMTool("Add unit tests"))

    with pytest.raises(ValueError, match="Changes cannot be empty"):
        generator.generate("   ")


def test_generate_rejects_invalid_changes_type():
    generator = CommitMessageGenerator(FakeLLMTool("Add unit tests"))

    with pytest.raises(ValueError, match="Changes must be a string"):
        generator.generate(None)


def test_generator_rejects_invalid_llm_dependency():
    with pytest.raises(ValueError, match="LLM tool must be an instance"):
        CommitMessageGenerator(None)
