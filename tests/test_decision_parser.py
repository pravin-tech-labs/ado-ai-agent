import pytest

from agent.decision_parser import AIDecisionParser
from agent.actions import AgentAction


def test_parse_valid_ai_decision():
    parser = AIDecisionParser()

    response = """
    ACTION: CREATE_BRANCH
    REASONING: Changes exist on the base branch.
    """

    decision = parser.parse(response)

    assert decision.action == AgentAction.CREATE_BRANCH
    assert decision.reasoning == (
        "Changes exist on the base branch."
    )


def test_parse_action_without_reasoning():
    parser = AIDecisionParser()

    response = "ACTION: STAGE_CHANGES"

    decision = parser.parse(response)

    assert decision.action == AgentAction.STAGE_CHANGES
    assert decision.reasoning == ""


def test_parse_case_insensitive_labels():
    parser = AIDecisionParser()

    response = """
    action: COMMIT
    reasoning: Changes are already staged.
    """

    decision = parser.parse(response)

    assert decision.action == AgentAction.COMMIT
    assert decision.reasoning == (
        "Changes are already staged."
    )


@pytest.mark.parametrize(
    "response",
    [
        "",
        "   ",
    ],
)
def test_parse_rejects_empty_response(response):
    parser = AIDecisionParser()

    with pytest.raises(
        ValueError,
        match="LLM response cannot be empty.",
    ):
        parser.parse(response)


def test_parse_rejects_invalid_response_type():
    parser = AIDecisionParser()

    with pytest.raises(
        ValueError,
        match="LLM response must be a string.",
    ):
        parser.parse(123)


def test_parse_rejects_response_without_action():
    parser = AIDecisionParser()

    response = "REASONING: Nothing needs to be done."

    with pytest.raises(
        ValueError,
        match="LLM response does not contain an ACTION.",
    ):
        parser.parse(response)

def test_parse_rejects_unsupported_action():
    parser = AIDecisionParser()

    response = """
    ACTION: DELETE_REPOSITORY
    REASONING: Remove the repository.
    """

    with pytest.raises(
        ValueError,
        match="Unsupported agent action: DELETE_REPOSITORY",
    ):
        parser.parse(response)