from app.engine.agent import AgentExecutor
from app.engine.providers.base import BaseProvider, LLMResponse
from app.engine.tools.calculator import CalculatorTool


class MockProvider(BaseProvider):
    """Mock provider that returns scripted responses."""

    def __init__(self, responses):
        self._responses = iter(responses)

    def chat(self, messages, temperature=0.0):
        text = next(self._responses)
        return LLMResponse(content=text, tokens_in=10, tokens_out=20, latency_ms=50)

    def name(self):
        return "MockProvider"

    def model_id(self):
        return "mock-1.0"


def test_agent_final_answer():
    provider = MockProvider([
        "Thought: I know this.\nFinal Answer: 42"
    ])
    agent = AgentExecutor(provider=provider, tools=[])
    result = agent.run("What is the answer?")
    assert result["status"] == "completed"
    assert result["answer"] == "42"
    assert len(result["steps"]) == 1


def test_agent_tool_call():
    provider = MockProvider([
        "Thought: I need to calculate.\nAction: calculator\nAction Input: 2 + 2",
        "Thought: I have the answer.\nFinal Answer: 4",
    ])
    agent = AgentExecutor(provider=provider, tools=[CalculatorTool()])
    result = agent.run("What is 2 + 2?")
    assert result["status"] == "completed"
    assert result["answer"] == "4"
    assert len(result["steps"]) == 2
    assert result["steps"][0]["step_type"] == "tool_call"
    assert result["steps"][0]["tool_output"] == "4"


def test_agent_max_steps():
    # Provider never gives a final answer
    provider = MockProvider([
        "I'm just rambling without following the format."
    ] * 20)
    agent = AgentExecutor(provider=provider, tools=[])
    result = agent.run("Tell me something")
    assert result["status"] == "max_steps_exceeded"


def test_agent_unknown_tool():
    provider = MockProvider([
        "Thought: Let me use a tool.\nAction: nonexistent_tool\nAction Input: test",
        "Thought: That didn't work.\nFinal Answer: I couldn't find a tool.",
    ])
    agent = AgentExecutor(provider=provider, tools=[CalculatorTool()])
    result = agent.run("Use a tool")
    assert result["status"] == "completed"
    assert "Error" in result["steps"][0]["tool_output"]


def test_agent_on_step_callback():
    steps_received = []

    def on_step(step):
        steps_received.append(step)

    provider = MockProvider([
        "Thought: Easy.\nFinal Answer: done"
    ])
    agent = AgentExecutor(provider=provider, tools=[], on_step=on_step)
    agent.run("Do something")
    assert len(steps_received) == 1


def test_agent_mixed_action_and_final_answer():
    """When a model outputs both Action and Final Answer, we must execute the tool first."""
    provider = MockProvider([
        "Thought: Let me calculate.\nAction: calculator\nAction Input: 5 * 5\nFinal Answer: 25",
        "Thought: Now I know.\nFinal Answer: 25",
    ])
    agent = AgentExecutor(provider=provider, tools=[CalculatorTool()])
    result = agent.run("What is 5 * 5?")
    assert result["status"] == "completed"
    assert result["steps"][0]["step_type"] == "tool_call"
    assert result["steps"][0]["tool_name"] == "calculator"


def test_parser_action_before_final_answer():
    """Verify the parser returns tool_call when both Action and Final Answer present,
    and that the Action Input is cleanly extracted (not polluted with Final Answer text)."""
    agent = AgentExecutor(provider=MockProvider([]), tools=[])
    text = "Thought: I should search.\nAction: web_search\nAction Input: test query\nFinal Answer: some answer"
    parsed = agent._parse_response(text)
    assert parsed["type"] == "tool_call"
    assert parsed["action"] == "web_search"
    assert parsed["action_input"] == "test query"


def test_parser_action_input_no_extra_text():
    """Action Input should not contain text from subsequent Thought/Final Answer lines."""
    agent = AgentExecutor(provider=MockProvider([]), tools=[])
    text = (
        "Thought: Let me look this up.\n"
        "Action: wikipedia\n"
        "Action Input: France\n"
        "Thought: I expect to find the capital.\n"
        "Final Answer: Paris"
    )
    parsed = agent._parse_response(text)
    assert parsed["type"] == "tool_call"
    assert parsed["action_input"] == "France"


def test_parser_final_answer_only():
    """Final Answer without Action should still be parsed correctly."""
    agent = AgentExecutor(provider=MockProvider([]), tools=[])
    text = "Thought: I know this.\nFinal Answer: Paris"
    parsed = agent._parse_response(text)
    assert parsed["type"] == "final_answer"
    assert parsed["answer"] == "Paris"
