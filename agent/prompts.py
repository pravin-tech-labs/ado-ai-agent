from models.agent_state import AgentState


class AIDecisionPromptBuilder:
    """
    Builds prompts used by the AI Agent to determine the next action.
    """

    def build(self, state: AgentState) -> str:
        if not isinstance(state, AgentState):
            raise ValueError("State must be an AgentState.")

        return f"""
You are an AI agent responsible for managing a Git repository workflow.

Determine the next action based on the current agent state.

Allowed actions:
- no_action
- create_branch
- stage_changes
- commit
- push
- create_pr

Current repository state:
- Current branch: {state.current_branch}
- Base branch: {state.base_branch}
- Changed files: {state.changed_files}
- Target branch: {state.target_branch}
- Commit message: {state.commit_message}
- Committed: {state.committed}
- Pushed: {state.pushed}
- Pull request created: {state.pr_created}

Rules:
1. Follow the decision priority below in exact order.
2. Choose only one action from the allowed actions.
3. Do not invent new actions.

Decision priority:

1. If there are no changed files, choose no_action.
2. Otherwise, if the current branch is the same as the base branch, choose create_branch.
3. Otherwise, if changes are not committed, choose stage_changes.
4. Otherwise, if changes are committed but not pushed, choose push.
5. Otherwise, if changes are pushed but the pull request is not created, choose create_pr.
6. Otherwise, choose no_action.

Never skip a higher-priority rule to select a lower-priority action.

Respond using exactly this format:

ACTION: <action>
REASONING: <short explanation>
""".strip()

class BranchNamePromptBuilder:
    """
    Builds prompts used to generate Git branch names.
    """

    def build(self, task_description: str) -> str:
        if not isinstance(task_description, str):
            raise ValueError(
                "Task description must be a string."
            )

        task_description = task_description.strip()

        if not task_description:
            raise ValueError(
                "Task description cannot be empty."
            )

        return f"""
Generate a Git branch name for the following task:

Task:
{task_description}

Rules:
1. Return only the branch name.
2. Use lowercase letters.
3. Use hyphens between words.
4. Do not use spaces.
5. Do not use a slash.
6. Do not include explanations.
7. Keep the branch name concise and descriptive.

Example:
Task: Add GitHub pull request automation
Output: github-pull-request-automation
""".strip()


class CommitMessagePromptBuilder:
    """
    Builds prompts for generating Git commit messages.
    """

    def build(self, changes: str) -> str:
        if not isinstance(changes, str):
            raise ValueError("Changes must be a string.")

        changes = changes.strip()

        if not changes:
            raise ValueError("Changes cannot be empty.")

        return f"""
You are an expert software engineer.

Generate a concise and meaningful Git commit message based on the
following code changes.

Rules:
- Use imperative mood.
- Keep the message under 72 characters.
- Clearly describe the main change.
- Do not include quotes.
- Do not provide explanations.
- Return only the commit message.

Code changes:
{changes}
""".strip()
