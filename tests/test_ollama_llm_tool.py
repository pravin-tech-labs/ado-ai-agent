import pytest

from tools.ollama_llm_tool import OllamaLLMTool


def test_ollama_llm_tool_initialization():
    tool = OllamaLLMTool()

    assert tool.model == "llama3.2"
    assert tool.base_url == "http://localhost:11434"


def test_ollama_llm_tool_custom_model():
    tool = OllamaLLMTool(
        model="custom-model",
        base_url="http://localhost:1234/",
    )

    assert tool.model == "custom-model"
    assert tool.base_url == "http://localhost:1234"


@pytest.mark.parametrize(
    "model",
    [
        "",
        "   ",
    ],
)
def test_ollama_llm_tool_rejects_empty_model(model):
    with pytest.raises(ValueError, match="Model cannot be empty."):
        OllamaLLMTool(model=model)


@pytest.mark.parametrize(
    "base_url",
    [
        "",
        "   ",
    ],
)
def test_ollama_llm_tool_rejects_empty_base_url(base_url):
    with pytest.raises(ValueError, match="Base URL cannot be empty."):
        OllamaLLMTool(base_url=base_url)


@pytest.mark.parametrize(
    "prompt",
    [
        "",
        "   ",
    ],
)
def test_ollama_llm_tool_rejects_empty_prompt(prompt):
    tool = OllamaLLMTool()

    with pytest.raises(ValueError, match="Prompt cannot be empty."):
        tool.generate_response(prompt)


def test_ollama_llm_tool_rejects_invalid_prompt_type():
    tool = OllamaLLMTool()

    with pytest.raises(ValueError, match="Prompt must be a string."):
        tool.generate_response(123)