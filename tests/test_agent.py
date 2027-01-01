
import pytest

from agent import agent
from agent.agent import Agent
from agent.actions import AgentAction
from agent.branch_name_generator import BranchNameGenerator
from agent.commit_message_generator import CommitMessageGenerator
from tools.llm_tool import LLMTool


class FakeLLMTool(LLMTool):

    def __init__(self, response: str):
        self.response = response

    def generate_response(self, prompt: str) -> str:
        return self.response

class FakeGitChangeSummarizer:

    def __init__(self, summary: str):
        self.summary = summary
        self.received_changes = None

    def summarize(self, staged_changes: str) -> str:
        self.received_changes = staged_changes
        return self.summary


class FakeCommitMessageGenerator:

    def __init__(self, response: str):
        self.response = response
        self.received_changes = None

    def generate(self, changes: str) -> str:
        self.received_changes = changes
        return self.response

class FakePRDescriptionGenerator:

    def __init__(self, result):
        self.result = result
        self.received_summary = None

    def generate(self, change_summary: str):
        self.received_summary = change_summary
        return self.result

class FakeGitHubPRTool:

    def __init__(self):
        self.received_request = None

    def create_pull_request(self, request):
        self.received_request = request
        return "https://github.com/test/repo/pull/123"

def create_test_agent(
    repo_path,
    llm_response,
    commit_message_response="Add test changes",
):
    branch_name_generator = BranchNameGenerator(
        FakeLLMTool(llm_response)
    )

    commit_message_generator = CommitMessageGenerator(
        FakeLLMTool(commit_message_response)
    )

    return Agent(
        repo_path,
        branch_name_generator=branch_name_generator,
        commit_message_generator=commit_message_generator,
    )


def test_agent_inspect_repository(temp_repo):
    agent = Agent(temp_repo)

    state = agent.inspect_repository()

    assert state.current_branch == "master"
    assert state.changed_files == []


def test_agent_inspect_repository_with_changes(temp_repo):
    agent = Agent(temp_repo)

    test_file = temp_repo / "test.txt"
    test_file.write_text("modified content")

    state = agent.inspect_repository()

    assert state.current_branch
    assert "test.txt" in state.changed_files
    assert state.committed is False
    assert state.pushed is False
    assert state.pr_created is False


def test_agent_decides_no_action_for_clean_repository(temp_repo):
    agent = Agent(temp_repo)

    agent.inspect_repository()

    action = agent.determine_next_action()

    assert action == AgentAction.NO_ACTION


def test_agent_decides_create_branch_for_repository_changes(temp_repo):
    agent = Agent(temp_repo)

    test_file = temp_repo / "test.txt"
    test_file.write_text("modified content")

    agent.inspect_repository()

    action = agent.determine_next_action()

    assert action == AgentAction.CREATE_BRANCH


def test_agent_decides_create_branch_on_base_branch(temp_repo):
    agent = Agent(temp_repo)

    agent.state.base_branch = agent.state.current_branch

    test_file = temp_repo / "test.txt"
    test_file.write_text("modified content")

    agent.inspect_repository()

    action = agent.determine_next_action()

    assert action == AgentAction.CREATE_BRANCH


def test_agent_decides_stage_changes_on_feature_branch(temp_repo):
    agent = Agent(temp_repo)

    agent.state.base_branch = "main"

    test_file = temp_repo / "test.txt"
    test_file.write_text("modified content")

    agent.inspect_repository()

    agent.state.current_branch = "feature/login-fix"

    action = agent.determine_next_action()

    assert action == AgentAction.STAGE_CHANGES


def test_generate_branch_name(temp_repo):
    agent = create_test_agent(
        temp_repo,
        "fix-login-validation",
    )

    branch_name = agent.generate_branch_name(
        "Fix Login Validation"
    )

    assert branch_name == "feature/fix-login-validation"


def test_generate_branch_name_with_special_characters(temp_repo):
    agent = create_test_agent(
        temp_repo,
        "fix-login-validation-timeout",
    )

    branch_name = agent.generate_branch_name(
        "Fix login: validation & timeout!"
    )

    assert branch_name == "feature/fix-login-validation-timeout"


def test_generate_branch_name_with_empty_description(temp_repo):
    agent = create_test_agent(
        temp_repo,
        "fix-login-validation",
    )

    with pytest.raises(
        ValueError,
        match="Task description cannot be empty",
    ):
        agent.generate_branch_name("   ")


def test_create_feature_branch_updates_agent_state(temp_repo):
    agent = create_test_agent(
        temp_repo,
        "add-login-tests",
    )

    test_file = temp_repo / "test.txt"
    test_file.write_text("modified content")

    agent.inspect_repository()

    branch_name = agent.create_feature_branch(
        "Add login tests"
    )

    assert branch_name == "feature/add-login-tests"
    assert agent.state.target_branch == branch_name
    assert agent.state.current_branch == branch_name
    assert agent.git_tool.get_current_branch() == branch_name

def test_create_feature_branch_handles_existing_branch(temp_repo):
    agent = create_test_agent(
        temp_repo,
        "add-login-tests",
    )

    # Create the branch beforehand to simulate a collision.
    agent.git_tool.repo.create_head("feature/add-login-tests")

    test_file = temp_repo / "test.txt"
    test_file.write_text("modified content")

    agent.inspect_repository()

    branch_name = agent.create_feature_branch(
        "Add login tests"
    )

    assert branch_name == "feature/add-login-tests-2"
    assert agent.state.target_branch == branch_name
    assert agent.git_tool.get_current_branch() == branch_name

def test_create_feature_branch_handles_multiple_collisions(temp_repo):
    agent = create_test_agent(
        temp_repo,
        "add-login-tests",
    )

    agent.git_tool.repo.create_head("feature/add-login-tests")
    agent.git_tool.repo.create_head("feature/add-login-tests-2")

    test_file = temp_repo / "test.txt"
    test_file.write_text("modified content")

    agent.inspect_repository()

    branch_name = agent.create_feature_branch(
        "Add login tests"
    )

    assert branch_name == "feature/add-login-tests-3"
    assert agent.git_tool.get_current_branch() == branch_name

def test_create_feature_branch_preserves_changes(temp_repo):
    agent = create_test_agent(
        temp_repo,
        "preserve-local-changes",
    )

    test_file = temp_repo / "test.txt"
    test_file.write_text("modified content")

    agent.inspect_repository()
    agent.create_feature_branch("Preserve local changes")

    assert "test.txt" in agent.git_tool.get_all_changed_files()


def test_create_feature_branch_requires_changes(temp_repo):
    agent = Agent(temp_repo)

    agent.inspect_repository()

    with pytest.raises(RuntimeError):
        agent.create_feature_branch("Add login tests")


def test_create_feature_branch_rejects_empty_description(temp_repo):
    agent = create_test_agent(
        temp_repo,
        "add-login-tests",
    )

    test_file = temp_repo / "test.txt"
    test_file.write_text("modified content")

    agent.inspect_repository()

    with pytest.raises(ValueError):
        agent.create_feature_branch("")

    assert agent.state.target_branch == ""


def test_stage_changes_stages_detected_files(temp_repo):
    agent = create_test_agent(
        temp_repo,
        "stage-changes",
    )

    test_file = temp_repo / "test.txt"
    test_file.write_text("modified content")

    agent.inspect_repository()
    agent.create_feature_branch("Stage changes")

    agent.state.selected_files = agent.state.changed_files.copy()
    staged_files = agent.stage_changes()

    assert "test.txt" in staged_files

    status = agent.git_tool.get_repository_status()

    assert "test.txt" in status.staged_files
    assert "test.txt" not in status.modified_files


def test_stage_changes_requires_selected_files(temp_repo):
    agent = create_test_agent(temp_repo, "stage-changes")

    with pytest.raises(
        RuntimeError,
        match="No files selected for staging",
    ):
        agent.stage_changes()


def test_commit_changes_updates_agent_state(temp_repo):
    agent = create_test_agent(
        temp_repo,
        "commit-changes",
        "Add updated test content",
    )

    test_file = temp_repo / "test.txt"
    test_file.write_text("modified content")

    agent.inspect_repository()
    agent.create_feature_branch("Commit changes")
    agent.state.selected_files = agent.state.changed_files.copy()
    agent.stage_changes()

    commit_message = agent.commit_changes()

    assert commit_message == "Add updated test content"
    assert agent.state.commit_message == "Add updated test content"
    assert agent.state.committed is True
    assert agent.state.staged is False
    assert not agent.git_tool.get_staged_files()

def test_generate_commit_message_from_staged_changes(temp_repo):
    agent = create_test_agent(
        temp_repo,
        "create-feature-branch",
        "Add login validation tests",
    )

    test_file = temp_repo / "test.txt"
    test_file.write_text("modified content")

    agent.inspect_repository()
    agent.create_feature_branch("Add feature")
    agent.state.selected_files = agent.state.changed_files.copy()
    agent.stage_changes()

    commit_message = agent.generate_commit_message()

    assert commit_message == "Add login validation tests"

def test_commit_changes_generates_message_automatically(temp_repo):
    agent = create_test_agent(
        temp_repo,
        "create-feature-branch",
        "Add login validation tests",
    )

    test_file = temp_repo / "test.txt"
    test_file.write_text("modified content")

    agent.inspect_repository()
    agent.create_feature_branch("Add feature")
    agent.state.selected_files = agent.state.changed_files.copy()
    agent.stage_changes()

    commit_message = agent.commit_changes()

    assert commit_message == "Add login validation tests"
    assert agent.state.commit_message == "Add login validation tests"
    assert agent.state.committed is True
    assert not agent.git_tool.get_staged_files()

def test_commit_changes_requires_staged_files(temp_repo):
    agent = create_test_agent(
        temp_repo,
        "commit-without-staging",
        "Add commit message",
    )

    test_file = temp_repo / "test.txt"
    test_file.write_text("modified content")

    agent.inspect_repository()
    agent.create_feature_branch("Commit without staging")

    with pytest.raises(
        RuntimeError,
        match="No staged files available to commit",
    ):
        agent.commit_changes()

    assert agent.state.committed is False

def test_commit_changes_rejects_empty_message(temp_repo):
    agent = create_test_agent(
        temp_repo,
        "empty-commit-message",
        "",
    )

    test_file = temp_repo / "test.txt"
    test_file.write_text("modified content")

    agent.inspect_repository()
    agent.create_feature_branch("Empty commit message")
    agent.state.selected_files = agent.state.changed_files.copy()
    agent.stage_changes()

    with pytest.raises(
        ValueError,
        match="LLM returned an empty commit message",
    ):
        agent.commit_changes()

    assert agent.state.committed is False

def test_push_changes_requires_commit(temp_repo):
    agent = create_test_agent(
        temp_repo,
        "push-changes",
    )

    test_file = temp_repo / "test.txt"
    test_file.write_text("modified content")

    agent.inspect_repository()
    agent.create_feature_branch("Push changes")

    with pytest.raises(RuntimeError):
        agent.push_changes()

    assert agent.state.pushed is False


def test_push_changes_requires_target_branch(temp_repo):
    agent = Agent(temp_repo)

    agent.state.committed = True

    with pytest.raises(RuntimeError):
        agent.push_changes()

    assert agent.state.pushed is False


def test_prepare_pull_request_returns_pr_details(temp_repo):
    agent = Agent(temp_repo)

    agent.state.base_branch = "main"
    agent.state.target_branch = "feature/add-login-tests"
    agent.state.commit_message = "Add login tests"
    agent.state.pushed = True

    pr_details = agent.prepare_pull_request()

    assert pr_details == {
        "source_branch": "feature/add-login-tests",
        "target_branch": "main",
        "title": "Add login tests",
    }


def test_prepare_pull_request_requires_push(temp_repo):
    agent = Agent(temp_repo)

    agent.state.target_branch = "feature/add-login-tests"
    agent.state.base_branch = "main"
    agent.state.commit_message = "Add login tests"

    with pytest.raises(RuntimeError):
        agent.prepare_pull_request()


def test_prepare_pull_request_requires_target_branch(temp_repo):
    agent = Agent(temp_repo)

    agent.state.base_branch = "main"
    agent.state.commit_message = "Add login tests"
    agent.state.pushed = True

    with pytest.raises(RuntimeError):
        agent.prepare_pull_request()


def test_determine_next_action_full_workflow():
    agent = Agent()

    agent.state.changed_files = ["app.py"]
    agent.state.current_branch = "main"
    agent.state.base_branch = "main"

    # Step 1: Create feature branch
    assert agent.determine_next_action() == AgentAction.CREATE_BRANCH

    # Step 2: Stage changes
    agent.state.current_branch = "feature/test"
    assert agent.determine_next_action() == AgentAction.STAGE_CHANGES

    # Step 3: Commit staged changes
    agent.state.staged = True
    assert agent.determine_next_action() == AgentAction.COMMIT

    # Step 4: Push committed changes
    agent.state.staged = False
    agent.state.committed = True
    assert agent.determine_next_action() == AgentAction.PUSH

    # Step 5: Create pull request
    agent.state.pushed = True
    assert agent.determine_next_action() == AgentAction.CREATE_PR

    # Step 6: Workflow completed
    agent.state.pr_created = True
    assert agent.determine_next_action() == AgentAction.NO_ACTION

def test_create_pull_request(monkeypatch):
    from models.pr_content import PullRequestContent

    fake_pr_tool = FakeGitHubPRTool()

    fake_summarizer = FakeGitChangeSummarizer(
        summary="Added automated login tests."
    )

    fake_generator = FakePRDescriptionGenerator(
        PullRequestContent(
            title="Add automated login tests",
            description="## Overview\nAutomated login test improvements."
        )
    )

    agent = Agent(
        git_change_summarizer=fake_summarizer,
        pr_description_generator=fake_generator,
    )

    agent.pr_tool = fake_pr_tool
    agent.state.pushed = True
    agent.state.target_branch = "feature/login-tests"
    agent.state.base_branch = "main"
    agent.state.commit_message = "Add login tests"

    monkeypatch.setattr(
        agent.git_tool,
        "get_branch_changes",
        lambda base_branch: "Login test changes",
    )

    result = agent.create_pull_request()

    assert result == "https://github.com/test/repo/pull/123"

    assert fake_pr_tool.received_request.source_branch == (
        "feature/login-tests"
    )
    assert fake_pr_tool.received_request.target_branch == "main"
    assert fake_pr_tool.received_request.title == (
        "Add automated login tests"
    )
    assert fake_pr_tool.received_request.description == (
        "## Overview\nAutomated login test improvements."
    )

    assert agent.state.pull_request_url == result
    assert agent.state.pr_created is True

def test_generate_commit_message_uses_summarized_changes(temp_repo):
    expected_summary = "Added login validation and error handling"
    expected_commit_message = "Add login validation"

    summarizer = FakeGitChangeSummarizer(expected_summary)
    generator = FakeCommitMessageGenerator(expected_commit_message)

    agent = Agent(
        temp_repo,
        commit_message_generator=generator,
        git_change_summarizer=summarizer,
    )

    test_file = temp_repo / "test.txt"
    test_file.write_text("modified content")

    agent.inspect_repository()
    agent.state.selected_files = agent.state.changed_files.copy()
    agent.stage_changes()

    commit_message = agent.generate_commit_message()

    assert summarizer.received_changes
    assert "modified content" in summarizer.received_changes

    assert generator.received_changes == expected_summary
    assert commit_message == expected_commit_message

def test_generate_pr_content():
    from models.pr_content import PullRequestContent

    fake_summarizer = FakeGitChangeSummarizer(
        summary="Added GitHub PR automation."
    )

    fake_generator = FakePRDescriptionGenerator(
        PullRequestContent(
            title="Add GitHub PR automation",
            description="Automate GitHub pull request creation."
        )
    )

    agent = Agent(
        git_change_summarizer=fake_summarizer,
        pr_description_generator=fake_generator,
    )

    agent.state.base_branch = "main"
    agent.state.target_branch = "feature/test-pr"

    agent.git_tool.get_branch_changes = lambda base_branch: (
        "committed diff"
    )

    result = agent.generate_pr_content()

    assert result.title == "Add GitHub PR automation"
    assert result.description == "Automate GitHub pull request creation."
    assert fake_summarizer.received_changes == "committed diff"
    assert fake_generator.received_summary == "Added GitHub PR automation."

def test_create_pull_request_uses_ai_generated_content():
    from models.pr_content import PullRequestContent

    fake_pr_tool = FakeGitHubPRTool()

    fake_generator = FakePRDescriptionGenerator(
        PullRequestContent(
            title="Implement Automated PR Generation",
            description="## Overview\nAutomated PR generation using Ollama."
        )
    )

    agent = Agent(
        pr_description_generator=fake_generator,
    )

    agent.pr_tool = fake_pr_tool
    agent.state.pushed = True
    agent.state.target_branch = "feature/pr-generation"
    agent.state.base_branch = "main"
    agent.state.current_branch = "feature/pr-generation"
    agent.state.commit_message = "Add automated PR generation"

    agent.git_tool.get_branch_changes = lambda base_branch: (
        "Added PR generation."
    )

    result = agent.create_pull_request()

    assert result == "https://github.com/test/repo/pull/123"
    assert fake_pr_tool.received_request.title == (
        "Implement Automated PR Generation"
    )
    assert fake_pr_tool.received_request.description == (
        "## Overview\nAutomated PR generation using Ollama."
    )
    assert agent.state.pr_created is True

def test_run_workflow_success(monkeypatch):
    agent = Agent()
    execution_order = []

    def fake_inspect():
        execution_order.append("inspect")
        agent.state.changed_files = ["app.py"]
        agent.state.current_branch = "main"
        agent.state.base_branch = "main"
        return agent.state

    def fake_select_files():
        execution_order.append("select_files")
        agent.state.selected_files = agent.state.changed_files.copy()
        return agent.state.selected_files

    def fake_create_branch(task_description):
        execution_order.append("create_branch")
        agent.state.target_branch = "feature/test-workflow"
        agent.state.current_branch = "feature/test-workflow"
        return agent.state.target_branch

    def fake_stage():
        execution_order.append("stage")
        agent.state.staged = True
        return ["app.py"]

    def fake_commit():
        execution_order.append("commit")
        agent.state.staged = False
        agent.state.committed = True
        agent.state.commit_message = "Add workflow automation"
        return agent.state.commit_message

    def fake_push():
        execution_order.append("push")
        agent.state.pushed = True
        return agent.state.target_branch

    def fake_create_pr():
        execution_order.append("create_pr")
        agent.state.pr_created = True
        agent.state.pull_request_url = (
            "https://github.com/test/repo/pull/123"
        )
        return agent.state.pull_request_url

    monkeypatch.setattr(agent, "inspect_repository", fake_inspect)
    monkeypatch.setattr(agent, "select_files", fake_select_files)
    monkeypatch.setattr(agent, "create_feature_branch", fake_create_branch)
    monkeypatch.setattr(agent, "stage_changes", fake_stage)
    monkeypatch.setattr(agent, "commit_changes", fake_commit)
    monkeypatch.setattr(agent, "push_changes", fake_push)
    monkeypatch.setattr(agent, "create_pull_request", fake_create_pr)

    result = agent.run_workflow("Add workflow automation")

    assert result == "https://github.com/test/repo/pull/123"

    assert execution_order == [
        "inspect",
        "select_files",
        "create_branch",
        "stage",
        "commit",
        "push",
        "create_pr",
    ]

    assert agent.state.selected_files == ["app.py"]
    assert agent.state.pr_created is True

def test_run_workflow_stops_when_staging_fails(monkeypatch):
    agent = Agent()

    def fake_inspect():
        agent.state.changed_files = ["app.py"]
        agent.state.current_branch = "main"
        agent.state.base_branch = "main"
        return agent.state

    def fake_select_files():
        agent.state.selected_files = agent.state.changed_files.copy()
        return agent.state.selected_files

    def fake_create_branch(task_description):
        agent.state.target_branch = "feature/test-workflow"
        agent.state.current_branch = "feature/test-workflow"
        return agent.state.target_branch

    def fake_stage():
        raise RuntimeError("Staging failed")

    monkeypatch.setattr(agent, "inspect_repository", fake_inspect)
    monkeypatch.setattr(agent, "select_files", fake_select_files)
    monkeypatch.setattr(agent, "create_feature_branch", fake_create_branch)
    monkeypatch.setattr(agent, "stage_changes", fake_stage)

    with pytest.raises(RuntimeError, match="Staging failed"):
        agent.run_workflow("Add workflow automation")

    assert agent.state.error == "Staging failed"
    assert agent.state.selected_files == ["app.py"]
    assert agent.state.staged is False

def test_inspect_repository_preserves_existing_changed_files():
    agent = Agent()

    agent.state.changed_files = ["app.py"]
    agent.git_tool.get_repository_status = lambda: type(
        "Status", (), {"branch": "feature/test"}
    )()
    agent.git_tool.get_all_changed_files = lambda: []

    agent.inspect_repository()

    assert agent.state.changed_files == ["app.py"]


def test_run_workflow_stops_when_action_makes_no_progress(monkeypatch):
    agent = Agent()

    def fake_inspect():
        agent.state.changed_files = ["app.py"]
        agent.state.current_branch = "feature/test"
        agent.state.base_branch = "main"
        agent.state.target_branch = "feature/test"
        return agent.state

    def fake_select_files():
        agent.state.selected_files = agent.state.changed_files.copy()
        return agent.state.selected_files

    def fake_stage():
        return ["app.py"]

    monkeypatch.setattr(agent, "inspect_repository", fake_inspect)
    monkeypatch.setattr(agent, "select_files", fake_select_files)
    monkeypatch.setattr(agent, "stage_changes", fake_stage)

    with pytest.raises(
        RuntimeError,
        match="Workflow made no progress after action: stage_changes",
    ):
        agent.run_workflow("Test workflow")

    assert agent.state.staged is False
    assert agent.state.error is not None
    assert agent.state.selected_files == ["app.py"]

def test_select_files_selects_all_files(monkeypatch):
    agent = Agent()

    agent.state.changed_files = [
        "agent.py",
        "config.py",
        "tests.py",
    ]

    monkeypatch.setattr("builtins.input", lambda _: "all")

    selected_files = agent.select_files()

    assert selected_files == [
        "agent.py",
        "config.py",
        "tests.py",
    ]
    assert agent.state.selected_files == selected_files


def test_select_files_selects_specific_files(monkeypatch):
    agent = Agent()

    agent.state.changed_files = [
        "agent.py",
        "config.py",
        "tests.py",
        "utils.py",
        "main.py",
    ]

    monkeypatch.setattr("builtins.input", lambda _: "1,3,5")

    selected_files = agent.select_files()

    assert selected_files == [
        "agent.py",
        "tests.py",
        "main.py",
    ]
    assert agent.state.selected_files == selected_files


def test_select_files_rejects_empty_selection(monkeypatch):
    agent = Agent()

    agent.state.changed_files = ["agent.py"]

    monkeypatch.setattr("builtins.input", lambda _: "")

    with pytest.raises(
        ValueError,
        match="File selection cannot be empty",
    ):
        agent.select_files()


def test_select_files_rejects_invalid_file_numbers(monkeypatch):
    agent = Agent()

    agent.state.changed_files = [
        "agent.py",
        "config.py",
    ]

    monkeypatch.setattr("builtins.input", lambda _: "1,5")

    with pytest.raises(
        ValueError,
        match="file numbers are invalid",
    ):
        agent.select_files()


def test_select_files_rejects_duplicate_selections(monkeypatch):
    agent = Agent()

    agent.state.changed_files = [
        "agent.py",
        "config.py",
    ]

    monkeypatch.setattr("builtins.input", lambda _: "1,1")

    with pytest.raises(
        ValueError,
        match="Duplicate file selections",
    ):
        agent.select_files()


def test_select_files_rejects_invalid_text(monkeypatch):
    agent = Agent()

    agent.state.changed_files = [
        "agent.py",
        "config.py",
    ]

    monkeypatch.setattr("builtins.input", lambda _: "abc")

    with pytest.raises(
        ValueError,
        match="Invalid selection",
    ):
        agent.select_files()
