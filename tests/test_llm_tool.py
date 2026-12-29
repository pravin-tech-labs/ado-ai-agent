import pytest

from tools.llm_tool import LLMTool


def test_llm_tool_is_abstract():
    with pytest.raises(TypeError):
        LLMTool()