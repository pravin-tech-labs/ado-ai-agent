from agent.branch_name_generator import BranchNameGenerator
from tools.llm_factory import LLMFactory
from models.agent_state import AgentState
from tools.git_tool import GitTool
from agent.actions import AgentAction
from tools.github_pr_tool import GitHubPRTool
from models.pr_content import PullRequestContent
from models.pr_request import PullRequestRequest
from agent.commit_message_generator import CommitMessageGenerator
from agent.git_change_summarizer import GitChangeSummarizer
from agent.pr_description_generator import PRDescriptionGenerator

class Agent:
    """
    Core AI Agent responsible for orchestrating repository operations.
    """

    
    def __init__(
        self,
        repo_path: str = ".",
        branch_name_generator: BranchNameGenerator | None = None,
        commit_message_generator: CommitMessageGenerator | None = None,
        git_change_summarizer: GitChangeSummarizer | None = None,
        pr_description_generator: PRDescriptionGenerator | None = None,
        github_repository: str | None = None,
    ):
        self.git_tool = GitTool(repo_path)
        self.pr_tool = GitHubPRTool(repository=github_repository)
        self.state = AgentState()

        # Create an LLM only when a generator needs one.
        llm_tool = None

        if (
            branch_name_generator is None
            or commit_message_generator is None
            or pr_description_generator is None
        ):
            llm_tool = LLMFactory.create()

        self.branch_name_generator = (
            branch_name_generator
            if branch_name_generator is not None
            else BranchNameGenerator(llm_tool)
        )

        self.commit_message_generator = (
            commit_message_generator
            if commit_message_generator is not None
            else CommitMessageGenerator(llm_tool)
        )

        self.git_change_summarizer = (
            git_change_summarizer
            if git_change_summarizer is not None
            else GitChangeSummarizer()
        )

        self.pr_description_generator = (
            pr_description_generator
            if pr_description_generator is not None
            else PRDescriptionGenerator(llm_tool)
        )

    def inspect_repository(self) -> AgentState:
        """
        Inspect the repository and populate the agent state.
        """
        status = self.git_tool.get_repository_status()

        self.state.current_branch = status.branch

        if not self.state.base_branch:
            self.state.base_branch = status.branch

        if not self.state.changed_files:
            self.state.changed_files = self.git_tool.get_all_changed_files()

        return self.state


    def select_files(self) -> list[str]:
        """
        Allow the user to select files for the current workflow.
        """

        changed_files = self.state.changed_files

        if not changed_files:
            raise RuntimeError("No changed files available for selection.")

        print("\nDetected changed files:\n")

        for index, file_path in enumerate(changed_files, start=1):
            print(f"{index}. {file_path}")

        print("\nEnter file numbers separated by commas (e.g. 1,2,5)")
        print("Enter 'all' to select every file.")

        selection = input("\nYour selection: ").strip().lower()

        if not selection:
            raise ValueError("File selection cannot be empty.")

        if selection == "all":
            selected_files = changed_files.copy()
        else:
            try:
                selected_indices = [
                    int(value.strip())
                    for value in selection.split(",")
                ]
            except ValueError:
                raise ValueError(
                    "Invalid selection. Enter file numbers or 'all'."
                )

            if len(selected_indices) != len(set(selected_indices)):
                raise ValueError("Duplicate file selections are not allowed.")

            if any(
                index < 1 or index > len(changed_files)
                for index in selected_indices
            ):
                raise ValueError("One or more selected file numbers are invalid.")

            selected_files = [
                changed_files[index - 1]
                for index in selected_indices
            ]

        self.state.selected_files = selected_files

        print("\nSelected files:")
        for file_path in selected_files:
            print(f"- {file_path}")

        return selected_files

    def determine_next_action(self) -> AgentAction:
        """
        Determine the next action based on the current agent state.
        """
        if self.state.pr_created:
            return AgentAction.NO_ACTION

        if self.state.pushed:
            return AgentAction.CREATE_PR

        if self.state.committed:
            return AgentAction.PUSH

        if self.state.staged:
            return AgentAction.COMMIT

        if not self.state.changed_files:
            return AgentAction.NO_ACTION

        if self.state.current_branch == self.state.base_branch:
            return AgentAction.CREATE_BRANCH

        return AgentAction.STAGE_CHANGES

    def generate_branch_name(self, task_description: str) -> str:
        """
        Generate a feature branch name using the LLM.
        """
        branch_suffix = self.branch_name_generator.generate(
            task_description
        )

        branch_name = f"feature/{branch_suffix}"

        self.git_tool.validate_branch_name(branch_name)

        return branch_name

    def create_feature_branch(self, task_description: str) -> str:
        """Create a unique feature branch and save it in agent state."""
        if self.determine_next_action() != AgentAction.CREATE_BRANCH:
            raise RuntimeError(
                "Agent is not ready to create a feature branch."
            )

        base_branch_name = self.generate_branch_name(task_description)

        branch_name = base_branch_name
        suffix = 2

        while self.git_tool.is_branch_exists(branch_name):
            branch_name = f"{base_branch_name}-{suffix}"
            suffix += 1

            self.git_tool.validate_branch_name(branch_name)

        self.git_tool.create_branch(branch_name)

        self.state.target_branch = branch_name
        self.state.current_branch = branch_name

        return branch_name

    def stage_changes(self) -> list[str]:
        """
        Stage only files explicitly selected by the user.
        """

        if not self.state.selected_files:
            raise RuntimeError(
                "No files selected for staging."
            )

        # Clear previously staged changes.
        self.git_tool.unstage_all_files()

        # Stage only user-selected files.
        staged_files = self.git_tool.add_file(
            self.state.selected_files
        )

        self.state.staged = bool(staged_files)

        return staged_files
    
    def generate_commit_message(self) -> str:
        """Generate a commit message from staged Git changes."""

        staged_changes = self.git_tool.get_staged_changes()
        change_summary = self.git_change_summarizer.summarize(
            staged_changes
        )
        commit_message = self.commit_message_generator.generate(
            change_summary
        )
        return commit_message
    
    def commit_changes(self) -> str:
        """Commit staged changes using an AI-generated message."""

        if not self.git_tool.get_staged_files():
            raise RuntimeError("No staged files available to commit.")

        final_commit_message = self.generate_commit_message()

        if not final_commit_message.strip():
            raise ValueError("AI generated an empty commit message.")

        self.git_tool.commit_changes(final_commit_message)

        self.state.commit_message = final_commit_message
        self.state.committed = True
        self.state.staged = False

        return self.state.commit_message

    def push_changes(self) -> str:
        """Push the committed feature branch."""
        if not self.state.committed:
            raise RuntimeError(
                "Changes must be committed before pushing."
            )

        if not self.state.target_branch:
            raise RuntimeError(
                "Target branch is not available."
            )

        self.git_tool.push_changes(branch_name=self.state.target_branch)

        self.state.pushed = True

        return self.state.target_branch

    def prepare_pull_request(self) -> dict[str, str]:
        """Prepare the information required to create a pull request."""
        if not self.state.pushed:
            raise RuntimeError(
                "Changes must be pushed before creating a pull request."
            )

        if not self.state.target_branch:
            raise RuntimeError(
                "Target branch is not available."
            )

        if not self.state.base_branch:
            raise RuntimeError(
                "Base branch is not available."
            )

        if not self.state.commit_message:
            raise RuntimeError(
                "Commit message is not available."
            )

        return {
            "source_branch": self.state.target_branch,
            "target_branch": self.state.base_branch,
            "title": self.state.commit_message,
        }

    def create_pull_request(self) -> str:
        """
        Create a GitHub pull request using AI-generated content.
        """

        if not self.state.pushed:
            raise RuntimeError(
                "Changes must be pushed before creating a pull request."
            )

        if self.state.pr_created:
            raise RuntimeError(
                "Pull request has already been created."
            )

        pr_details = self.prepare_pull_request()

        pr_content = self.generate_pr_content()

        request = PullRequestRequest(
            source_branch=pr_details["source_branch"],
            target_branch=pr_details["target_branch"],
            title=pr_content.title,
            description=pr_content.description,
        )

        pr_url = self.pr_tool.create_pull_request(request)

        self.state.pull_request_url = pr_url
        self.state.pr_created = True

        return pr_url

    def generate_pr_content(self) -> PullRequestContent:
        """
        Generates pull request title and description
        using committed changes between branches.
        """

        if not self.state.target_branch:
            raise RuntimeError("Target branch is not configured.")

        branch_changes = self.git_tool.get_branch_changes(
            self.state.base_branch
        )

        change_summary = self.git_change_summarizer.summarize(
            branch_changes
        )

        return self.pr_description_generator.generate(
            change_summary
        )

    def run_workflow(self, task_description: str) -> str:
        """
        Execute or resume the Git and GitHub PR automation workflow.
        """

        try:
            print("\n[1/7] Inspecting repository...")
            self.inspect_repository()

            if not self.state.changed_files and not self.state.committed:
                raise RuntimeError(
                    "No changed files found in the repository."
                )

            print(
                f"Found {len(self.state.changed_files)} changed file(s)."
            )

            # Ask the user to select files before starting the workflow.
            if (
                not self.state.selected_files
                and not self.state.staged
                and not self.state.committed
            ):
                print("\n[2/7] Waiting for file selection...")
                self.select_files()

            while True:
                next_action = self.determine_next_action()

                if next_action == AgentAction.NO_ACTION:
                    if self.state.pr_created:
                        return self.state.pull_request_url

                    raise RuntimeError(
                        "No pending actions available for the workflow."
                    )

                previous_state = (
                    self.state.staged,
                    self.state.committed,
                    self.state.pushed,
                    self.state.pr_created,
                    self.state.current_branch,
                    self.state.target_branch,
                )

                if next_action == AgentAction.CREATE_BRANCH:
                    print("\n[3/7] AI is generating a feature branch name...")
                    branch = self.create_feature_branch(task_description)
                    print(f"Feature branch created: {branch}")

                elif next_action == AgentAction.STAGE_CHANGES:
                    print("\n[4/7] Staging selected files...")
                    staged_files = self.stage_changes()
                    print(f"Successfully staged {len(staged_files)} file(s).")

                elif next_action == AgentAction.COMMIT:
                    print("\n[5/7] AI is generating a commit message...")
                    commit_message = self.commit_changes()
                    print(f"Commit created: {commit_message}")

                elif next_action == AgentAction.PUSH:
                    print("\n[6/7] Pushing changes to GitHub...")
                    branch = self.push_changes()
                    print(f"Successfully pushed branch: {branch}")

                elif next_action == AgentAction.CREATE_PR:
                    print("\n[7/7] AI is generating pull request content...")
                    print("Creating GitHub pull request...")

                    pr_url = self.create_pull_request()

                    print("Pull request created successfully!")
                    return pr_url

                current_state = (
                    self.state.staged,
                    self.state.committed,
                    self.state.pushed,
                    self.state.pr_created,
                    self.state.current_branch,
                    self.state.target_branch,
                )

                if previous_state == current_state:
                    raise RuntimeError(
                        f"Workflow made no progress after action: "
                        f"{next_action.value}"
                    )

        except Exception as error:
            self.state.error = str(error)
            print(f"\nWorkflow error: {error}")
            raise
