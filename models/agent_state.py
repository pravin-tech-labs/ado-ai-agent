from dataclasses import dataclass, field


@dataclass
class AgentState:
    """
    Represents the current state of the AI Agent workflow.
    """

    current_branch: str = ""
    base_branch: str = ""

    # All files detected by Git
    changed_files: list[str] = field(default_factory=list)

    # Files approved by the user for staging
    selected_files: list[str] = field(default_factory=list)

    target_branch: str = ""

    commit_message: str = ""

    staged: bool = False
    committed: bool = False
    pushed: bool = False
    pr_created: bool = False
    pull_request_url: str = ""
    error: str | None = None