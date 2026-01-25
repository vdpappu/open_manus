"""Integration tests for the agent."""

import pytest

from open_manus.agent import create_agent


@pytest.mark.integration
class TestAgentCreation:
    """Tests for agent creation."""

    def test_agent_creates_successfully(self) -> None:
        """Test that agent can be created."""
        agent = create_agent()
        assert agent is not None

    def test_agent_is_compiled_graph(self) -> None:
        """Test that agent is a LangGraph CompiledStateGraph."""
        agent = create_agent()
        assert "CompiledStateGraph" in str(type(agent))


@pytest.mark.integration
@pytest.mark.slow
class TestAgentExecution:
    """Tests that make actual LLM calls - use sparingly."""

    def test_fibonacci_calculation(self) -> None:
        """Test the milestone: Fibonacci 10 should return 55."""
        agent = create_agent()
        result = agent.invoke({
            "messages": [("user", "Calculate Fibonacci number at index 10 where F(0)=0, F(1)=1. Just print the number.")]
        })

        messages = result.get("messages", [])
        # Check that we got a response
        assert len(messages) > 0

        # The last AI message should contain 55
        last_ai_message = None
        for msg in reversed(messages):
            if msg.type == "ai" and msg.content:
                last_ai_message = msg.content
                break

        assert last_ai_message is not None
        assert "55" in last_ai_message

    def test_simple_math(self) -> None:
        """Test simple math calculation."""
        agent = create_agent()
        result = agent.invoke({
            "messages": [("user", "What is 7 * 8? Just give me the number.")]
        })

        messages = result.get("messages", [])
        assert len(messages) > 0

        # Should contain 56 somewhere in the response
        full_response = " ".join(
            msg.content for msg in messages
            if hasattr(msg, "content") and msg.content
        )
        assert "56" in full_response
