
import pytest

from agent.prompts import CommitMessagePromptBuilder


def test_build_commit_message_prompt():
    builder = CommitMessagePromptBuilder()

    prompt = builder.build(
        "Added BranchNameGenerator class and integrated it into Agent."
    )

    assert "Generate a concise and meaningful Git commit message" in prompt
    assert "Added BranchNameGenerator class" in prompt
    assert "Return only the commit message" in prompt


def test_build_commit_message_prompt_strips_whitespace():
    builder = CommitMessagePromptBuilder()

    prompt = builder.build("  Added unit tests  ")

    assert "Added unit tests" in prompt


@pytest.mark.parametrize(
    "changes",
    [
        "",
        "   ",
    ],
)
def test_build_commit_message_prompt_rejects_empty_changes(changes):
    builder = CommitMessagePromptBuilder()

    with pytest.raises(ValueError, match="Changes cannot be empty"):
        builder.build(changes)


def test_build_commit_message_prompt_rejects_invalid_input():
    builder = CommitMessagePromptBuilder()

    with pytest.raises(ValueError, match="Changes must be a string"):
        builder.build(None)
