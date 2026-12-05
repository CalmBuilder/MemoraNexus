"""Shared MemoraNexus client resolution logic."""

from __future__ import annotations

import os
from importlib import metadata
from typing import Any

from memoranexus_client import MemoraNexus

from .config import DEFAULT_MEMORANEXUS_API_URL, MEMORANEXUS_API_KEY_ENV, get_config

try:
    _VERSION = metadata.version("memoranexus-continue")
except metadata.PackageNotFoundError:
    _VERSION = "0.0.0"
_USER_AGENT = f"memoranexus-continue/{_VERSION}"


def resolve_client(
    client: MemoraNexus | None = None,
    memoranexus_api_url: str | None = None,
    api_key: str | None = None,
) -> MemoraNexus:
    """Resolve a MemoraNexus client from explicit args or global config.

    Falls back to the configured/default API URL and the ``MEMORANEXUS_API_KEY``
    env var so the adapter works with nothing but the env var set. The API key
    is optional at construction time — a missing key only fails when a recall
    is actually made.
    """
    if client is not None:
        return client

    config = get_config()
    url = memoranexus_api_url or config.memoranexus_api_url or DEFAULT_MEMORANEXUS_API_URL
    key = api_key or config.api_key or os.environ.get(MEMORANEXUS_API_KEY_ENV)

    kwargs: dict[str, Any] = {"base_url": url, "timeout": 30.0, "user_agent": _USER_AGENT}
    if key:
        kwargs["api_key"] = key
    return MemoraNexus(**kwargs)
