"""LLM service layer: factory functions with shared session and logging.

Centralizes LLM creation for both the main agent (ChatBedrock) and
browser-use agent (ChatAWSBedrock). Provides shared boto3 session
and structured logging for all LLM operations.
"""

from typing import Any

import boto3
from langchain_aws import ChatBedrock

from open_manus.core.config import Settings, get_settings
from open_manus.core.logging import get_logger

logger = get_logger(__name__)

_boto3_session: boto3.Session | None = None


def _get_boto3_session(config: Settings | None = None) -> boto3.Session:
    """Get or create a shared boto3 session."""
    global _boto3_session
    if _boto3_session is None:
        if config is None:
            config = get_settings()
        _boto3_session = boto3.Session(region_name=config.aws_region)
        logger.info("boto3 session created", region=config.aws_region)
    return _boto3_session


def create_agent_llm(config: Settings | None = None) -> ChatBedrock:
    """Create LLM client for the main agent.

    Uses langchain-aws ChatBedrock for LangGraph compatibility.

    Args:
        config: Settings instance. If None, uses global config.
    """
    if config is None:
        config = get_settings()

    logger.info("creating agent LLM", model=config.model_id)
    return ChatBedrock(
        model_id=config.model_id,  # type: ignore[call-arg]
        region_name=config.aws_region,
    )


def create_browser_llm(config: Settings | None = None) -> Any:
    """Create LLM client for browser-use agent.

    Uses browser-use's ChatAWSBedrock with shared boto3 session.
    Returns Any because browser-use types aren't publicly stable.

    Args:
        config: Settings instance. If None, uses global config.
    """
    from browser_use.llm.aws.chat_bedrock import ChatAWSBedrock

    if config is None:
        config = get_settings()

    session = _get_boto3_session(config)
    logger.info("creating browser LLM", model=config.model_id)
    return ChatAWSBedrock(
        model=config.model_id,
        aws_region=config.aws_region,
        session=session,
    )
