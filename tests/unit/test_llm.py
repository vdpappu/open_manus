"""Unit tests for LLM service layer."""

import pytest

from open_manus.services.llm import _get_boto3_session, create_agent_llm


@pytest.mark.unit
class TestLLMService:
    """Tests for LLM factory functions."""

    def test_create_agent_llm_returns_chat_bedrock(self) -> None:
        """create_agent_llm should return a ChatBedrock instance."""
        from langchain_aws import ChatBedrock

        llm = create_agent_llm()
        assert isinstance(llm, ChatBedrock)

    def test_boto3_session_is_reused(self) -> None:
        """_get_boto3_session should return the same session on repeated calls."""
        from open_manus.services import llm

        llm._boto3_session = None  # Reset
        s1 = _get_boto3_session()
        s2 = _get_boto3_session()
        assert s1 is s2
        llm._boto3_session = None  # Cleanup
