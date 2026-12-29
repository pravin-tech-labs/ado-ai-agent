import pytest

from agent.prompts import BranchNamePromptBuilder


def test_build_branch_name_prompt():
    builder = BranchNamePromptBuilder()

    prompt = builder.build(
        "Add GitHub pull request automation"
    )

    assert "Add GitHub pull request automation" in prompt
    assert "Return only the branch name." in prompt
    assert "Use lowercase letters." in prompt
    assert "Use hyphens between words." in prompt
    assert "Do not use a slash." in prompt


@pytest.mark.parametrize(
    "task_description",
    [
        "",
        "   ",
    ],
)
def test_build_branch_name_prompt_rejects_empty_task(
    task_description,
):
    builder = BranchNamePromptBuilder()

    with pytest.raises(
        ValueError,
        match="Task description cannot be empty.",
    ):
        builder.build(task_description)


def test_build_branch_name_prompt_rejects_invalid_type():
    builder = BranchNamePromptBuilder()

    with pytest.raises(
        ValueError,
        match="Task description must be a string.",
    ):
        builder.build(123)