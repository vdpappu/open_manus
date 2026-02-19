"""Logging configuration using structlog."""

import logging

import structlog


def setup_logging(level: int = logging.INFO) -> None:
    """Configure structlog with console-friendly output.

    Call once at application startup (main.py entry point).
    """
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.stdlib.add_log_level,
            structlog.stdlib.add_logger_name,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.dev.ConsoleRenderer(),
        ],
        wrapper_class=structlog.stdlib.BoundLogger,
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )

    # Set stdlib root logger level so structlog messages pass through
    logging.basicConfig(level=level, format="%(message)s", handlers=[logging.StreamHandler()])


def get_logger(name: str) -> structlog.stdlib.BoundLogger:
    """Get a structlog logger for the given module name."""
    return structlog.get_logger(name)  # type: ignore[no-any-return]
