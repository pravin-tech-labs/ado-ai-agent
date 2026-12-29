import pytest

from tools.openai_llm_tool import OpenAILLMTool


def test_openai_llm_tool_requires_api_key(monkeypatch):
    monkeypatch.setattr(
        "tools.openai_llm_tool.settings",
        type(
            "TestSettings",
            (),
            {
                "openai_api_key": "",
            },
        )(),
    )

    with pytest.raises(ValueError, match="not configured"):
        OpenAILLMTool()


def test_openai_llm_tool_rejects_non_string_api_key():
    with pytest.raises(
        ValueError,
        match="must be a string",
    ):
        OpenAILLMTool(api_key=123)


def test_openai_llm_tool_rejects_empty_prompt(monkeypatch):
    monkeypatch.setattr(
        "tools.openai_llm_tool.OpenAI",
        lambda api_key: object(),
    )

    tool = OpenAILLMTool(api_key="test-key")

    with pytest.raises(
        ValueError,
        match="Prompt cannot be empty",
    ):
        tool.generate_response("   ")

def test_generate_response(monkeypatch):
    class FakeResponse:
        output_text = "Create a feature branch."

    class FakeResponses:
        def create(self, **kwargs):
            assert kwargs["model"] == "gpt-5-mini"
            assert kwargs["input"] == "Create a branch for login tests."

            return FakeResponse()

    class FakeClient:
        def __init__(self, api_key):
            assert api_key == "test-key"
            self.responses = FakeResponses()

    monkeypatch.setattr(
        "tools.openai_llm_tool.OpenAI",
        FakeClient,
    )

    tool = OpenAILLMTool(api_key="test-key")

    result = tool.generate_response(
        "Create a branch for login tests."
    )

    assert result == "Create a feature branch."