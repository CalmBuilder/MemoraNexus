"""Global configuration for the MemoraNexus-Continue context-provider adapter.

The adapter is an HTTP endpoint that Continue's built-in ``http`` context
provider calls. Settings resolve from explicit :func:`configure` arguments,
falling back to environment variables so the server runs with nothing but
``MEMORANEXUS_API_KEY`` and ``MEMORANEXUS_CONTINUE_BANK_ID`` set.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Literal

DEFAULT_MEMORANEXUS_API_URL = "http://localhost:8888"
MEMORANEXUS_API_KEY_ENV = "MEMORANEXUS_API_KEY"
MEMORANEXUS_API_URL_ENV = "MEMORANEXUS_API_URL"
MEMORANEXUS_BANK_ID_ENV = "MEMORANEXUS_CONTINUE_BANK_ID"
MEMORANEXUS_HOST_ENV = "MEMORANEXUS_CONTINUE_HOST"
MEMORANEXUS_PORT_ENV = "MEMORANEXUS_CONTINUE_PORT"

DEFAULT_BUDGET: Literal["low", "mid", "high"] = "mid"
DEFAULT_MAX_TOKENS = 2048
DEFAULT_RECALL_TAGS_MATCH: Literal["any", "all", "any_strict", "all_strict"] = "any"
DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8123
DEFAULT_ITEM_NAME = "MemoraNexus Memory"
DEFAULT_PREAMBLE = (
    "Relevant long-term memory recalled from MemoraNexus for this project (use what's relevant, ignore the rest):"
)

Budget = Literal["low", "mid", "high"]
TagsMatch = Literal["any", "all", "any_strict", "all_strict"]


@dataclass
class MemoraNexusContinueConfig:
    """Connection and default settings for the Continue adapter.

    Attributes:
        memoranexus_api_url: URL of the MemoraNexus API server.
        api_key: API key for MemoraNexus authentication.
        bank_id: Memory bank recalled against (Continue's request may override
            it via ``options.bankId``).
        budget: Recall budget level (low/mid/high).
        max_tokens: Maximum tokens for recall results.
        recall_types: Fact types to filter (world, experience, observation).
        recall_tags: Tags to filter recalled memories.
        recall_tags_match: Tag matching mode (any/all/any_strict/all_strict).
        item_name: Title shown for the injected context item in Continue.
        preamble: Text prepended to the recalled memory block.
        host: Interface the adapter HTTP server binds to.
        port: Port the adapter HTTP server listens on.
    """

    memoranexus_api_url: str = DEFAULT_MEMORANEXUS_API_URL
    api_key: str | None = None
    bank_id: str | None = None
    budget: Budget = DEFAULT_BUDGET
    max_tokens: int = DEFAULT_MAX_TOKENS
    recall_types: list[str] | None = None
    recall_tags: list[str] | None = None
    recall_tags_match: TagsMatch = DEFAULT_RECALL_TAGS_MATCH
    item_name: str = DEFAULT_ITEM_NAME
    preamble: str = DEFAULT_PREAMBLE
    host: str = DEFAULT_HOST
    port: int = DEFAULT_PORT


_global_config: MemoraNexusContinueConfig | None = None


def _env_int(name: str, default: int) -> int:
    raw = os.environ.get(name)
    if raw is None or raw == "":
        return default
    try:
        return int(raw)
    except ValueError:
        return default


def configure(
    memoranexus_api_url: str | None = None,
    api_key: str | None = None,
    bank_id: str | None = None,
    budget: Budget = DEFAULT_BUDGET,
    max_tokens: int = DEFAULT_MAX_TOKENS,
    recall_types: list[str] | None = None,
    recall_tags: list[str] | None = None,
    recall_tags_match: TagsMatch = DEFAULT_RECALL_TAGS_MATCH,
    item_name: str = DEFAULT_ITEM_NAME,
    preamble: str = DEFAULT_PREAMBLE,
    host: str | None = None,
    port: int | None = None,
) -> MemoraNexusContinueConfig:
    """Configure the adapter, falling back to environment variables.

    Args:
        memoranexus_api_url: MemoraNexus API URL (falls back to ``MEMORANEXUS_API_URL``
            then ``http://localhost:8888``).
        api_key: API key. An explicit empty string prevents sending an inherited key. If
            omitted, ``MEMORANEXUS_API_KEY`` is used only when the resolved URL
            matches ``MEMORANEXUS_API_URL`` (or the local default).
        bank_id: Default bank id (falls back to ``MEMORANEXUS_CONTINUE_BANK_ID``).
        budget: Recall budget (low/mid/high).
        max_tokens: Max tokens for recall.
        recall_types: Fact types to filter.
        recall_tags: Tags to filter recalled memories.
        recall_tags_match: Tag matching mode.
        item_name: Title for the injected Continue context item.
        preamble: Text prepended to the recalled memory block.
        host: Adapter bind host (falls back to ``MEMORANEXUS_CONTINUE_HOST``).
        port: Adapter listen port (falls back to ``MEMORANEXUS_CONTINUE_PORT``).

    Returns:
        The configured :class:`MemoraNexusContinueConfig`.
    """
    global _global_config

    environment_url = os.environ.get(MEMORANEXUS_API_URL_ENV) or DEFAULT_MEMORANEXUS_API_URL
    resolved_url = memoranexus_api_url or environment_url
    # A key from the environment belongs to that environment's target, not a
    # different URL supplied programmatically or via --api-url. An explicit
    # empty key intentionally disables the environment credential.
    if api_key is not None:
        resolved_key = api_key or None
    elif resolved_url.rstrip("/") == environment_url.rstrip("/"):
        resolved_key = os.environ.get(MEMORANEXUS_API_KEY_ENV)
    else:
        resolved_key = None
    resolved_bank = bank_id or os.environ.get(MEMORANEXUS_BANK_ID_ENV)
    resolved_host = host or os.environ.get(MEMORANEXUS_HOST_ENV) or DEFAULT_HOST
    resolved_port = port if port is not None else _env_int(MEMORANEXUS_PORT_ENV, DEFAULT_PORT)

    _global_config = MemoraNexusContinueConfig(
        memoranexus_api_url=resolved_url,
        api_key=resolved_key,
        bank_id=resolved_bank,
        budget=budget,
        max_tokens=max_tokens,
        recall_types=recall_types,
        recall_tags=recall_tags,
        recall_tags_match=recall_tags_match,
        item_name=item_name,
        preamble=preamble,
        host=resolved_host,
        port=resolved_port,
    )

    return _global_config


def get_config() -> MemoraNexusContinueConfig:
    """Get the current global configuration, creating a default one if needed."""
    if _global_config is None:
        return configure()
    return _global_config


def reset_config() -> None:
    """Reset global configuration to None."""
    global _global_config
    _global_config = None
