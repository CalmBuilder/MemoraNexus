"""Shared MemoraNexus client resolution logic."""

from __future__ import annotations

import os
from importlib import metadata
from typing import Any

from memoranexus_client import MemoraNexus

from .config import DEFAULT_MEMORANEXUS_API_URL, MEMORANEXUS_API_KEY_ENV, AiderConfig

try:
    _VERSION = metadata.version("memoranexus-aider")
except metadata.PackageNotFoundError:
    _VERSION = "0.0.0"
_USER_AGENT = f"memoranexus-aider/{_VERSION}"


def resolve_client(config: AiderConfig) -> MemoraNexus:
    """Build a MemoraNexus client from config, falling back to ``MEMORANEXUS_API_KEY``."""
    url = config.memoranexus_api_url or DEFAULT_MEMORANEXUS_API_URL
    key = config.memoranexus_api_token or os.environ.get(MEMORANEXUS_API_KEY_ENV)
    kwargs: dict[str, Any] = {"base_url": url, "timeout": 30.0, "user_agent": _USER_AGENT}
    if key:
        kwargs["api_key"] = key
    return MemoraNexus(**kwargs)
