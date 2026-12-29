from models.ai_decision import AIDecision


def test_ai_decision_defaults():
    decision = AIDecision(
        action="create_branch"
    )

    assert decision.action == "create_branch"
    assert decision.reasoning == ""


def test_ai_decision_with_reasoning():
    decision = AIDecision(
        action="create_branch",
        reasoning="Repository has uncommitted changes.",
    )

    assert decision.action == "create_branch"
    assert decision.reasoning == (
        "Repository has uncommitted changes."
    )