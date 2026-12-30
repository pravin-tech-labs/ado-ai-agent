
class PRDescriptionPromptBuilder:
    """
    Builds prompts for AI-powered pull request content generation.
    """

    def build(self, change_summary: str) -> str:
        if not isinstance(change_summary, str):
            raise ValueError("Change summary must be a string.")

        change_summary = change_summary.strip()

        if not change_summary:
            raise ValueError("Change summary cannot be empty.")

        return f"""
You are an experienced software engineer.

Generate a meaningful GitHub pull request title and description
based on the repository changes provided below.

Requirements:

1. Title:
   - Keep it concise and meaningful.
   - Maximum 72 characters.
   - Use imperative wording.

2. Description:
   - Provide a short overview of the changes.
   - List the key changes.
   - Include testing information only if supported by the input.
   - Do not invent functionality or test results.
   - Use clear Markdown formatting.

Return the result in exactly this format:

TITLE: <pull request title>

DESCRIPTION:
<detailed pull request description>

Repository changes:
{change_summary}
""".strip()
