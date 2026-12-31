import pytest

from agent.pr_description_generator import PRDescriptionGenerator
from models.pr_content import PullRequestContent
from tools.llm_tool import LLMTool


class FakeLLMTool(LLMTool):

    def __init__(self, response: str):
        self.response = response
        self.received_prompt = None

    def generate_response(self, prompt: str) -> str:
        self.received_prompt = prompt
        return self.response


def test_generate_pr_content():
    llm_tool = FakeLLMTool(
        """TITLE: Add GitHub PR automation

DESCRIPTION:
## Overview
Implemented automated GitHub pull request generation.

## Key Changes
- Added PR content generator.
- Added prompt builder.
"""
    )

    generator = PRDescriptionGenerator(llm_tool)

    result = generator.generate("Added PR generation functionality.")

    assert isinstance(result, PullRequestContent)
    assert result.title == "Add GitHub PR automation"
    assert "automated GitHub pull request generation" in result.description
    assert llm_tool.received_prompt is not None


def test_generate_rejects_empty_summary():
    generator = PRDescriptionGenerator(
        FakeLLMTool("TITLE: Test\nDESCRIPTION:\nTest description")
    )

    with pytest.raises(ValueError, match="Change summary cannot be empty"):
        generator.generate("")


def test_generate_rejects_invalid_response():
    generator = PRDescriptionGenerator(
        FakeLLMTool("Invalid response")
    )

    with pytest.raises(ValueError, match="invalid format"):
        generator.generate("Some changes")


def test_generate_rejects_empty_title():
    generator = PRDescriptionGenerator(
        FakeLLMTool("TITLE:\nDESCRIPTION:\nSome description")
    )

    with pytest.raises(ValueError, match="title cannot be empty"):
        generator.generate("Some changes")


def test_generate_rejects_empty_description():
    generator = PRDescriptionGenerator(
        FakeLLMTool("TITLE: Add feature\nDESCRIPTION:")
    )

    with pytest.raises(ValueError, match="description cannot be empty"):
        generator.generate("Some changes")


def test_generate_rejects_title_over_72_characters():
    long_title = "A" * 73

    generator = PRDescriptionGenerator(
        FakeLLMTool(
            f"TITLE: {long_title}\nDESCRIPTION:\nSome description"
        )
    )

    with pytest.raises(ValueError, match="exceeds 72 characters"):
        generator.generate("Some changes")