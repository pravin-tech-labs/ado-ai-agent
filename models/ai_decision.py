from dataclasses import dataclass

from agent.actions import AgentAction


@dataclass
class AIDecision:
    """
    Represents a decision returned by the AI model.
    """

    action: AgentAction
    reasoning: str = ""