from app.engine.providers.base import BaseProvider, LLMResponse


def test_llm_response_creation():
    resp = LLMResponse(
        content="Hello",
        tokens_in=10,
        tokens_out=5,
        latency_ms=100.0,
    )
    assert resp.content == "Hello"
    assert resp.tokens_in == 10
    assert resp.tokens_out == 5
    assert resp.latency_ms == 100.0
    assert resp.raw_response == {}


def test_llm_response_with_raw():
    resp = LLMResponse(
        content="Hi",
        tokens_in=1,
        tokens_out=1,
        latency_ms=50.0,
        raw_response={"key": "value"},
    )
    assert resp.raw_response == {"key": "value"}
