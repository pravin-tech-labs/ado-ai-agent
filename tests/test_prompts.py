import pytest

from agent.prompts import AIDecisionPromptBuilder
from models.agent_state import AgentState


def test_build_ai_decision_prompt():
    builder = AIDecisionPromptBuilder()

    state = AgentState(
        current_branch="main",
        base_branch="main",
        changed_files=["app.py", "README.md"],
        target_branch="",
        commit_message="",
        committed=False,
        pushed=False,
        pr_created=False,
    )

    prompt = builder.build(state)

    assert "Current branch: main" in prompt
    assert "Base branch: main" in prompt
    assert "app.py" in prompt
    assert "README.md" in prompt

    assert "create_branch" in prompt
    assert "stage_changes" in prompt
    assert "commit" in prompt
    assert "push" in prompt
    assert "create_pr" in prompt

    assert "ACTION:" in prompt
    assert "REASONING:" in prompt


def test_build_prompt_for_completed_workflow():
    builder = AIDecisionPromptBuilder()

    state = AgentState(
        current_branch="feature/test",
        base_branch="main",
        changed_files=["app.py"],
        target_branch="feature/test",
        commit_message="Implement test feature",
        committed=True,
        pushed=True,
        pr_created=True,
    )

    prompt = builder.build(state)

    assert "Current branch: feature/test" in prompt
    assert "Target branch: feature/test" in prompt
    assert "Committed: True" in prompt
    assert "Pushed: True" in prompt
    assert "Pull request created: True" in prompt


def test_build_rejects_invalid_state():
    builder = AIDecisionPromptBuilder()

    with pytest.raises(
        ValueError,
        match="State must be an AgentState.",
    ):
        builder.build("invalid state")