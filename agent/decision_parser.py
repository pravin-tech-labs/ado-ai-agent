from models.ai_decision import AIDecision
from agent.actions import AgentAction


class AIDecisionParser:
    """
    Parses an LLM response into an AIDecision.
    """

    def parse(self, response: str) -> AIDecision:
        if not isinstance(response, str):
            raise ValueError("LLM response must be a string.")

        response = response.strip()

        if not response:
            raise ValueError("LLM response cannot be empty.")

        action = ""
        reasoning = ""

        for line in response.splitlines():
            line = line.strip()

            if line.upper().startswith("ACTION:"):
                action = line.split(":", 1)[1].strip()

            elif line.upper().startswith("REASONING:"):
                reasoning = line.split(":", 1)[1].strip()

        if not action:
            raise ValueError(
                "LLM response does not contain an ACTION."
            )

        try:
            agent_action = AgentAction(action.lower())
        except ValueError as exc:
            raise ValueError(
                f"Unsupported agent action: {action}"
            ) from exc

        return AIDecision(
            action=agent_action,
            reasoning=reasoning,
        )