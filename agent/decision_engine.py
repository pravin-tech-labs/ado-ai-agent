from agent.decision_parser import AIDecisionParser
from agent.prompts import AIDecisionPromptBuilder
from models.agent_state import AgentState
from models.ai_decision import AIDecision
from tools.llm_tool import LLMTool


class AIDecisionEngine:
    """
    Uses an LLM to determine the next action for the AI Agent.
    """

    def __init__(
        self,
        llm_tool: LLMTool,
        prompt_builder: AIDecisionPromptBuilder | None = None,
        decision_parser: AIDecisionParser | None = None,
    ):
        if not isinstance(llm_tool, LLMTool):
            raise ValueError(
                "LLM tool must be an instance of LLMTool."
            )

        self.llm_tool = llm_tool
        self.prompt_builder = (
            prompt_builder
            if prompt_builder is not None
            else AIDecisionPromptBuilder()
        )
        self.decision_parser = (
            decision_parser
            if decision_parser is not None
            else AIDecisionParser()
        )

    def decide(self, state: AgentState) -> AIDecision:
        """
        Generate an AI decision from the current agent state.
        """
        if not isinstance(state, AgentState):
            raise ValueError(
                "State must be an AgentState."
            )

        prompt = self.prompt_builder.build(state)

        response = self.llm_tool.generate_response(prompt)

        return self.decision_parser.parse(response)