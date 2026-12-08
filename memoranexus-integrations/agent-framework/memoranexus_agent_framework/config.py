"""Global configuration for the MemoraNexus Agent Framework integration."""

import os
from dataclasses import dataclass
from typing import Optional

DEFAULT_MEMORANEXUS_API_URL = "http://localhost:8888"
MEMORANEXUS_API_KEY_ENV = "MEMORANEXUS_API_KEY"


@dataclass
class MemoraNexusAgentFrameworkConfig:
    """Connection and default settings for the Agent Framework integration.

    Attributes:
        memoranexus_api_url: URL of the MemoraNexus API server.
        api_key: API key for MemoraNexus authentication.
        budget: Default recall budget level (low/mid/high).
        max_tokens: Default maximum tokens for recall results.
        tags: Default tags applied when storing memories.
        recall_tags: Default tags to filter when recalling memories.
        recall_tags_match: Tag matching mode (any/all/any_strict/all_strict).
        context: Source label for retain operations.
        mission: Bank mission for fact extraction context.
        verbose: Enable verbose logging.
    """

    memoranexus_api_url: str = DEFAULT_MEMORANEXUS_API_URL
    api_key: Optional[str] = None
    budget: str = "mid"
    max_tokens: int = 4096
    tags: Optional[list[str]] = None
    recall_tags: Optional[list[str]] = None
    recall_tags_match: str = "any"
    context: str = "agent-framework"
    mission: Optional[str] = None
    verbose: bool = False


_global_config: Optional[MemoraNexusAgentFrameworkConfig] = None


def configure(
    memoranexus_api_url: Optional[str] = None,
    api_key: Optional[str] = None,
    budget: str = "mid",
    max_tokens: int = 4096,
    tags: Optional[list[str]] = None,
    recall_tags: Optional[list[str]] = None,
    recall_tags_match: str = "any",
    context: str = "agent-framework",
    mission: Optional[str] = None,
    verbose: bool = False,
) -> MemoraNexusAgentFrameworkConfig:
    """Configure the MemoraNexus connection and default settings.

    Args:
        memoranexus_api_url: MemoraNexus API URL (default: http://localhost:8888).
        api_key: API key. Falls back to the MEMORANEXUS_API_KEY env var.
        budget: Default recall budget (low/mid/high).
        max_tokens: Default max tokens for recall.
        tags: Default tags for retain operations.
        recall_tags: Default tags to filter recall.
        recall_tags_match: Tag matching mode.
        context: Source label for retain operations.
        mission: Bank mission for fact extraction context.
        verbose: Enable verbose logging.

    Returns:
        The configured MemoraNexusAgentFrameworkConfig.
    """
    global _global_config

    resolved_url = memoranexus_api_url or DEFAULT_MEMORANEXUS_API_URL
    resolved_key = api_key or os.environ.get(MEMORANEXUS_API_KEY_ENV)

    _global_config = MemoraNexusAgentFrameworkConfig(
        memoranexus_api_url=resolved_url,
        api_key=resolved_key,
        budget=budget,
        max_tokens=max_tokens,
        tags=tags,
        recall_tags=recall_tags,
        recall_tags_match=recall_tags_match,
        context=context,
        mission=mission,
        verbose=verbose,
    )

    return _global_config


def get_config() -> Optional[MemoraNexusAgentFrameworkConfig]:
    """Get the current global configuration."""
    return _global_config


def reset_config() -> None:
    """Reset global configuration to None."""
    global _global_config
    _global_config = None
