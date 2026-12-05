"""
Configuration for memoranexus-agentcore.

Supports global configuration (via configure()) and per-adapter overrides.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field

DEFAULT_MEMORANEXUS_API_URL = "http://localhost:8888"
MEMORANEXUS_API_URL_ENV = "MEMORANEXUS_API_URL"
MEMORANEXUS_API_KEY_ENV = "MEMORANEXUS_API_KEY"
MEMORANEXUS_API_TOKEN_ENV = "MEMORANEXUS_API_TOKEN"


@dataclass
class MemoraNexusAgentCoreConfig:
    """Global configuration for the AgentCore–MemoraNexus adapter."""

    memoranexus_api_url: str = DEFAULT_MEMORANEXUS_API_URL
    """MemoraNexus server URL."""

    api_key: str | None = None
    """Optional server API key; configure() reads MEMORANEXUS_API_KEY or MEMORANEXUS_API_TOKEN."""

    recall_budget: str = "mid"
    """Recall search depth: 'low', 'mid', or 'high'."""

    recall_max_tokens: int = 1500
    """Maximum tokens in the recalled memory block."""

    retain_async: bool = True
    """If True, retain is fire-and-forget (does not block the turn response)."""

    timeout: float = 15.0
    """HTTP timeout in seconds for MemoraNexus API calls."""

    tags: list[str] = field(default_factory=list)
    """Default tags added to all retained memories."""

    verbose: bool = False
    """Log memory operations."""


_global_config: MemoraNexusAgentCoreConfig | None = None


def configure(
    memoranexus_api_url: str | None = None,
    api_key: str | None = None,
    recall_budget: str = "mid",
    recall_max_tokens: int = 1500,
    retain_async: bool = True,
    timeout: float = 15.0,
    tags: list[str] | None = None,
    verbose: bool = False,
) -> MemoraNexusAgentCoreConfig:
    """Set the global MemoraNexus configuration for AgentCore adapters.

    Call once at application startup, before creating any adapters.

    Example:
        from memoranexus_agentcore import configure

        configure(
            memoranexus_api_url="http://localhost:8888",
            api_key=os.environ["MEMORANEXUS_API_KEY"],
        )
    """
    global _global_config

    resolved_url = memoranexus_api_url or os.environ.get(MEMORANEXUS_API_URL_ENV) or DEFAULT_MEMORANEXUS_API_URL
    resolved_key = api_key or os.environ.get(MEMORANEXUS_API_KEY_ENV) or os.environ.get(MEMORANEXUS_API_TOKEN_ENV)

    _global_config = MemoraNexusAgentCoreConfig(
        memoranexus_api_url=resolved_url,
        api_key=resolved_key,
        recall_budget=recall_budget,
        recall_max_tokens=recall_max_tokens,
        retain_async=retain_async,
        timeout=timeout,
        tags=tags or [],
        verbose=verbose,
    )
    return _global_config


def get_config() -> MemoraNexusAgentCoreConfig | None:
    """Return the current global config, or None if not yet configured."""
    return _global_config


def reset_config() -> None:
    """Reset the global config to None. Useful in tests."""
    global _global_config
    _global_config = None
