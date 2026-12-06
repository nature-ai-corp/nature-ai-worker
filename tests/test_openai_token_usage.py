from types import SimpleNamespace as NS
from unittest.mock import Mock
from nature_worker.providers.openai_chat import OpenAIChat

def response(usage):
    adapter = OpenAIChat.__new__(OpenAIChat)
    adapter.model = "test"
    adapter.client = Mock()
    adapter.client.chat.completions.create.return_value = NS(
        usage=usage, choices=[NS(message=NS(content="answer", tool_calls=[], model_extra={}), finish_reason="stop")])
    return adapter.chat("system", [], [])

def test_reported_usage():
    result = response(NS(prompt_tokens=100, completion_tokens=20, total_tokens=120,
                         prompt_tokens_details=NS(cached_tokens=40),
                         completion_tokens_details=NS(reasoning_tokens=5)))
    assert result.meta["usage"] == {"input_tokens":100,"output_tokens":20,"total_tokens":120,"cached_input_tokens":40,"reasoning_tokens":5}
    assert result.text == "answer"
    assert not result.tool_calls
    assert not result.truncated

def test_missing_usage():
    assert "usage" not in response(None).meta

def test_partial_usage():
    assert response(NS(prompt_tokens=0, completion_tokens=12)).meta["usage"] == {"input_tokens":0,"output_tokens":12}

def test_invalid_usage():
    assert response(NS(prompt_tokens=-1, completion_tokens=True, total_tokens="10")).meta["usage"] == {}
