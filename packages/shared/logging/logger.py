"""
Structured logging setup using structlog.

Provides JSON and text logging with context propagation.
"""

import logging
import sys
from typing import Any

import structlog
from structlog.types import FilteringBoundLogger

from packages.shared.config import get_settings


def setup_logging() -> None:
    """
    Configure structured logging for the application.

    Sets up structlog with appropriate processors based on environment.
    """
    settings = get_settings()

    # Configure processors based on format
    processors: list[Any] = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
    ]

    if settings.log_format == "json":
        processors.append(structlog.processors.JSONRenderer())
    else:
        # Development-friendly colored output
        processors.extend(
            [
                structlog.dev.set_exc_info,
                structlog.dev.ConsoleRenderer(colors=True),
            ]
        )

    structlog.configure(
        processors=processors,
        wrapper_class=structlog.stdlib.BoundLogger,
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )

    # Configure standard library logging
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=getattr(logging, settings.log_level),
    )


def get_logger(name: str | None = None) -> FilteringBoundLogger:
    """
    Get a logger instance.

    Args:
        name: Logger name, typically __name__ of the module

    Returns:
        FilteringBoundLogger: Configured logger instance
    """
    return structlog.get_logger(name)
