"""Global configuration for MemoraNexus-Pipecat integration."""

from __future__ import annotations

import os
from dataclasses import dataclass

DEFAULT_MEMORANEXUS_API_URL = "http://localhost:8888"
MEMORANEXUS_API_KEY_ENV = "MEMORANEXUS_API_KEY"


@dataclass
class MemoraNexusPipecatConfig:
    """Connection and default settings for the Pipecat integration.

    Attributes:
        memoranexus_api_url: URL of the MemoraNexus API server.
        api_key: API key for MemoraNexus authentication.
        recall_budget: Default recall budget level (low/mid/high).
        recall_max_tokens: Default maximum tokens for recall results.
    """

    memoranexus_api_url: str = DEFAULT_MEMORANEXUS_API_URL
    api_key: str | None = None
    recall_budget: str = "mid"
    recall_max_tokens: int = 4096


_global_config: MemoraNexusPipecatConfig | None = None


def configure(
    memoranexus_api_url: str | None = None,
    api_key: str | None = None,
    recall_budget: str = "mid",
    recall_max_tokens: int = 4096,
) -> MemoraNexusPipecatConfig:
    """Configure MemoraNexus connection and default settings.

    Args:
        memoranexus_api_url: MemoraNexus API URL (default: production).
        api_key: API key. Falls back to MEMORANEXUS_API_KEY env var.
        recall_budget: Default recall budget (low/mid/high).
        recall_max_tokens: Default max tokens for recall.

    Returns:
        The configured MemoraNexusPipecatConfig.
    """
    global _global_config

    resolved_url = memoranexus_api_url or DEFAULT_MEMORANEXUS_API_URL
    resolved_key = api_key or os.environ.get(MEMORANEXUS_API_KEY_ENV)

    _global_config = MemoraNexusPipecatConfig(
        memoranexus_api_url=resolved_url,
        api_key=resolved_key,
        recall_budget=recall_budget,
        recall_max_tokens=recall_max_tokens,
    )

    return _global_config


def get_config() -> MemoraNexusPipecatConfig | None:
    """Get the current global configuration."""
    return _global_config


def reset_config() -> None:
    """Reset global configuration to None."""
    global _global_config
    _global_config = None
