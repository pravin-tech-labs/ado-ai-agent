import pytest

from agent.actions import AgentAction
from agent.decision_engine import AIDecisionEngine
from models.agent_state import AgentState
from tools.llm_tool import LLMTool


class FakeLLMTool(LLMTool):
    """
    Fake LLM used for unit testing.
    """

    def __init__(self, response: str):
        self.response = response
        self.received_prompt = ""

    def generate_response(self, prompt: str) -> str:
        self.received_prompt = prompt
        return self.response


def test_decision_engine_returns_ai_decision():
    fake_llm = FakeLLMTool(
        """
        ACTION: CREATE_BRANCH
        REASONING: Changes exist on the base branch.
        """
    )

    engine = AIDecisionEngine(fake_llm)

    state = AgentState(
        current_branch="main",
        base_branch="main",
        changed_files=["app.py"],
    )

    decision = engine.decide(state)

    assert decision.action == AgentAction.CREATE_BRANCH
    assert decision.reasoning == (
        "Changes exist on the base branch."
    )


def test_decision_engine_sends_generated_prompt_to_llm():
    fake_llm = FakeLLMTool(
        """
        ACTION: NO_ACTION
        REASONING: Nothing needs to be done.
        """
    )

    engine = AIDecisionEngine(fake_llm)

    state = AgentState(
        current_branch="main",
        base_branch="main",
        changed_files=[],
    )

    engine.decide(state)

    assert "Current branch: main" in fake_llm.received_prompt
    assert "Changed files: []" in fake_llm.received_prompt


def test_decision_engine_rejects_invalid_state():
    fake_llm = FakeLLMTool(
        "ACTION: NO_ACTION"
    )

    engine = AIDecisionEngine(fake_llm)

    with pytest.raises(
        ValueError,
        match="State must be an AgentState.",
    ):
        engine.decide("invalid state")


def test_decision_engine_rejects_invalid_llm_tool():
    with pytest.raises(
        ValueError,
        match="LLM tool must be an instance of LLMTool.",
    ):
        AIDecisionEngine("invalid llm")


def test_decision_engine_rejects_invalid_llm_response():
    fake_llm = FakeLLMTool(
        "ACTION: INVALID_ACTION"
    )

    engine = AIDecisionEngine(fake_llm)

    state = AgentState(
        current_branch="main",
        base_branch="main",
        changed_files=["app.py"],
    )

    with pytest.raises(
        ValueError,
        match="Unsupported agent action: INVALID_ACTION",
    ):
        engine.decide(state)