
import pytest

from agent.git_change_summarizer import GitChangeSummarizer


def test_summarize_rejects_non_string_input():
    summarizer = GitChangeSummarizer()

    with pytest.raises(ValueError, match="Staged changes must be a string"):
        summarizer.summarize(None)


def test_summarize_rejects_empty_input():
    summarizer = GitChangeSummarizer()

    with pytest.raises(ValueError, match="Staged changes cannot be empty"):
        summarizer.summarize("   ")


def test_summarize_returns_staged_changes():
    summarizer = GitChangeSummarizer()

    staged_changes = """
diff --git a/agent/agent.py b/agent/agent.py
+def generate_commit_message():
+    pass
"""

    result = summarizer.summarize(staged_changes)

    assert "agent/agent.py" in result
    assert "generate_commit_message" in result


def test_extract_added_file():
    summarizer = GitChangeSummarizer()

    diff = """diff --git a/new.py b/new.py
new file mode 100644
"""

    result = summarizer._extract_file_changes(diff)

    assert result == ["Added: new.py"]


def test_extract_modified_file():
    summarizer = GitChangeSummarizer()

    diff = """diff --git a/agent.py b/agent.py
index 1234567..abcdef0 100644
--- a/agent.py
+++ b/agent.py
"""

    result = summarizer._extract_file_changes(diff)

    assert result == ["Modified: agent.py"]


def test_extract_deleted_file():
    summarizer = GitChangeSummarizer()

    diff = """diff --git a/old.py b/old.py
deleted file mode 100644
"""

    result = summarizer._extract_file_changes(diff)

    assert result == ["Deleted: old.py"]


def test_extract_multiple_files():
    summarizer = GitChangeSummarizer()

    diff = """diff --git a/agent.py b/agent.py
index 1234567..abcdef0 100644
diff --git a/new.py b/new.py
new file mode 100644
"""

    result = summarizer._extract_file_changes(diff)

    assert result == [
        "Modified: agent.py",
        "Added: new.py",
    ]


def test_extract_added_code():
    summarizer = GitChangeSummarizer()

    diff = "+def generate_commit_message():"

    result = summarizer._extract_code_changes(diff)

    assert result == ["Added: def generate_commit_message():"]


def test_extract_removed_code():
    summarizer = GitChangeSummarizer()

    diff = "-def old_method():"

    result = summarizer._extract_code_changes(diff)

    assert result == ["Removed: def old_method():"]


def test_ignore_diff_file_headers():
    summarizer = GitChangeSummarizer()

    diff = """--- a/agent.py
+++ b/agent.py
+def new_method():
"""

    result = summarizer._extract_code_changes(diff)

    assert result == ["Added: def new_method():"]


def test_ignore_empty_code_changes():
    summarizer = GitChangeSummarizer()

    diff = """+
-
"""

    result = summarizer._extract_code_changes(diff)

    assert result == []


def test_summarize_combines_file_and_code_changes():
    summarizer = GitChangeSummarizer()

    diff = """diff --git a/agent.py b/agent.py
index 1234567..abcdef0 100644
--- a/agent.py
+++ b/agent.py
+def generate_commit_message():
"""

    result = summarizer.summarize(diff)

    assert "Files changed: 1" in result
    assert "Modified: agent.py" in result
    assert "Added: def generate_commit_message():" in result

def test_summarizer_respects_max_code_changes():
    summarizer = GitChangeSummarizer(max_code_changes=2)

    diff = """diff --git a/agent.py b/agent.py
index 1234567..abcdef0 100644
--- a/agent.py
+++ b/agent.py
+def first():
+def second():
+def third():
"""

    result = summarizer.summarize(diff)

    assert "Added: def first():" in result
    assert "Added: def second():" in result
    assert "Added: def third():" not in result
    assert "1 additional code changes omitted." in result


@pytest.mark.parametrize("value", [0, -1, True, "10"])
def test_summarizer_rejects_invalid_max_code_changes(value):
    with pytest.raises(ValueError):
        GitChangeSummarizer(max_code_changes=value)


def test_remove_duplicate_code_changes():
    summarizer = GitChangeSummarizer()

    code_changes = [
        "Added: def login():",
        "Added: def logout():",
        "Added: def login():",
        "Removed: def old_login():",
    ]

    result = summarizer._remove_duplicate_changes(code_changes)

    assert result == [
        "Added: def login():",
        "Added: def logout():",
        "Removed: def old_login():",
    ]


def test_summarizer_respects_max_summary_chars():
    summarizer = GitChangeSummarizer(max_summary_chars=100)

    long_summary = "A" * 200

    result = summarizer._limit_summary_size(long_summary)

    assert len(result) <= 100
    assert result.endswith("... Summary truncated due to size limit.")


@pytest.mark.parametrize("value", [0, -1, 50, True, "100"])
def test_summarizer_rejects_invalid_max_summary_chars(value):
    with pytest.raises(ValueError):
        GitChangeSummarizer(max_summary_chars=value)


def test_modified_file_containing_new_file_mode_text():
    summarizer = GitChangeSummarizer()

    diff = """diff --git a/agent.py b/agent.py
index 1234567..abcdef0 100644
--- a/agent.py
+++ b/agent.py
@@ -1,2 +1,3 @@
 message = "existing"
+description = "new file mode"
"""

    result = summarizer._extract_file_changes(diff)

    assert result == ["Modified: agent.py"]


def test_summarizer_respects_max_file_changes():
    summarizer = GitChangeSummarizer(max_file_changes=2)

    diff = """diff --git a/first.py b/first.py
index 1234567..abcdef0 100644
diff --git a/second.py b/second.py
index 1234567..abcdef0 100644
diff --git a/third.py b/third.py
index 1234567..abcdef0 100644
"""

    result = summarizer.summarize(diff)

    assert "Modified: first.py" in result
    assert "Modified: second.py" in result
    assert "Modified: third.py" not in result
    assert "1 additional file changes omitted." in result


@pytest.mark.parametrize("value", [0, -1, True, "10"])
def test_summarizer_rejects_invalid_max_file_changes(value):
    with pytest.raises(ValueError):
        GitChangeSummarizer(max_file_changes=value)


def test_summarizer_preserves_code_changes_with_many_long_file_paths():
    summarizer = GitChangeSummarizer(
        max_summary_chars=200,
        max_file_changes=100,
    )

    long_path = "a" * 150

    diff = f"""diff --git a/{long_path}.py b/{long_path}.py
index 1234567..abcdef0 100644
--- a/{long_path}.py
+++ b/{long_path}.py
+def important_new_feature():
"""

    result = summarizer.summarize(diff)

    assert "Added: def important_new_feature():" in result
    assert len(result) <= 200


def test_summarizer_handles_oversized_code_line():
    summarizer = GitChangeSummarizer(max_summary_chars=200)

    long_code = "x" * 1000

    diff = f"""diff --git a/agent.py b/agent.py
index 1234567..abcdef0 100644
--- a/agent.py
+++ b/agent.py
+{long_code}
"""

    result = summarizer.summarize(diff)

    assert len(result) <= 200
    assert "Added: " not in result
    assert result.endswith("... Summary truncated due to size limit.")
