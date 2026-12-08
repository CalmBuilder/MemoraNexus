"""Shared MemoraNexus client resolution logic."""

from __future__ import annotations

from importlib import metadata
from typing import Any

from memoranexus_client import MemoraNexus

from .config import DEFAULT_MEMORANEXUS_API_URL, MemoraNexusContinueConfig, get_config

try:
    _VERSION = metadata.version("memoranexus-continue")
except metadata.PackageNotFoundError:
    _VERSION = "0.0.0"
_USER_AGENT = f"memoranexus-continue/{_VERSION}"


def resolve_client(
    client: MemoraNexus | None = None,
    memoranexus_api_url: str | None = None,
    api_key: str | None = None,
    *,
    config: MemoraNexusContinueConfig | None = None,
) -> MemoraNexus:
    """Resolve a client without mixing credentials from different configurations.

    An explicit ``config`` is authoritative, including a missing API key. With
    legacy explicit URL/key arguments, inherit the configured key only for the
    same target URL. An injected client always takes precedence.
    """
    if client is not None:
        return client

    if config is not None:
        if memoranexus_api_url is not None or api_key is not None:
            raise ValueError("Pass either config or explicit URL/key arguments")
        url = config.memoranexus_api_url or DEFAULT_MEMORANEXUS_API_URL
        key = config.api_key
    else:
        config = get_config()
        configured_url = config.memoranexus_api_url or DEFAULT_MEMORANEXUS_API_URL
        url = memoranexus_api_url or configured_url
        same_target = url.rstrip("/") == configured_url.rstrip("/")
        if api_key is not None:
            key = api_key
        elif same_target:
            key = config.api_key
        else:
            key = None

    kwargs: dict[str, Any] = {"base_url": url, "timeout": 30.0, "user_agent": _USER_AGENT}
    if key:
        kwargs["api_key"] = key
    return MemoraNexus(**kwargs)
