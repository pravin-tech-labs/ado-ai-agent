class GitChangeSummarizer:
    """
    Summarizes staged Git changes into concise information
    suitable for AI-based commit message generation.
    """

    def __init__(
        self,
        max_code_changes: int = 100,
        max_summary_chars: int = 8000,
        max_file_changes: int = 100,
    ):
        if not isinstance(max_code_changes, int) or isinstance(max_code_changes, bool):
            raise ValueError("Maximum code changes must be an integer.")

        if max_code_changes <= 0:
            raise ValueError("Maximum code changes must be greater than zero.")

        if not isinstance(max_summary_chars, int) or isinstance(max_summary_chars, bool):
            raise ValueError("Maximum summary characters must be an integer.")

        if max_summary_chars <= 50:
            raise ValueError("Maximum summary characters must be greater than 50.")

        if not isinstance(max_file_changes, int) or isinstance(max_file_changes, bool):
            raise ValueError("Maximum file changes must be an integer.")

        if max_file_changes <= 0:
            raise ValueError("Maximum file changes must be greater than zero.")

        self.max_code_changes = max_code_changes
        self.max_summary_chars = max_summary_chars
        self.max_file_changes = max_file_changes
    
    def summarize(self, staged_changes: str) -> str:
        if not isinstance(staged_changes, str):
            raise ValueError("Staged changes must be a string.")

        staged_changes = staged_changes.strip()

        if not staged_changes:
            raise ValueError("Staged changes cannot be empty.")

        all_file_changes = self._extract_file_changes(staged_changes)
        file_changes = all_file_changes[:self.max_file_changes]
        omitted_files = len(all_file_changes) - len(file_changes)
        all_code_changes = self._extract_code_changes(staged_changes)
        all_code_changes = self._remove_duplicate_changes(all_code_changes)
        code_changes = all_code_changes[:self.max_code_changes]
        omitted_changes = len(all_code_changes) - len(code_changes)

        summary = [
            f"Files changed: {len(all_file_changes)}",
            "",
            f"Code changes (showing {len(code_changes)} of {len(all_code_changes)}):",
            *code_changes,
        ]

        if omitted_changes:
            summary.append(
                f"... {omitted_changes} additional code changes omitted."
            )

        summary.extend([
            "",
            f"File changes (showing {len(file_changes)} of {len(all_file_changes)}):",
            *file_changes,
        ])

        if omitted_files:
            summary.append(
                f"... {omitted_files} additional file changes omitted."
            )

        final_summary = "\n".join(summary)

        return self._limit_summary_size(final_summary)
    
    
    def _extract_file_changes(self, staged_changes: str) -> list[str]:
        file_changes = []

        diff_sections = staged_changes.split("diff --git ")

        for section in diff_sections[1:]:
            lines = section.splitlines()

            if not lines:
                continue

            header = lines[0]

            if " b/" not in header:
                continue

            file_path = header.split(" b/", 1)[1]

            # Only inspect Git metadata before the first diff hunk.
            metadata = section.split("@@", 1)[0]
            metadata_lines = metadata.splitlines()

            if any(line.startswith("new file mode ") for line in metadata_lines):
                change_type = "Added"

            elif any(line.startswith("deleted file mode ") for line in metadata_lines):
                change_type = "Deleted"

            elif any(line.startswith("rename from ") for line in metadata_lines):
                change_type = "Renamed"

            else:
                change_type = "Modified"

            file_changes.append(f"{change_type}: {file_path}")

        return file_changes

    def _extract_code_changes(self, staged_changes: str) -> list[str]:
        code_changes = []

        for line in staged_changes.splitlines():
            if line.startswith(("+++ ", "--- ")):
                continue

            if line.startswith("+"):
                change = line[1:].strip()

                if change:
                    code_changes.append(f"Added: {change}")

            elif line.startswith("-"):
                change = line[1:].strip()

                if change:
                    code_changes.append(f"Removed: {change}")

        return code_changes

    
    def _remove_duplicate_changes(self, code_changes: list[str]) -> list[str]:
        return list(dict.fromkeys(code_changes))

    def _limit_summary_size(self, summary: str) -> str:
        marker = "... Summary truncated due to size limit."

        if len(summary) <= self.max_summary_chars:
            return summary

        lines = summary.splitlines()
        result = []

        for line in lines:
            candidate = "\n".join(result + [line])

            if len(candidate) + len(marker) + 1 > self.max_summary_chars:
                break

            result.append(line)

        return "\n".join(result).rstrip() + "\n" + marker
