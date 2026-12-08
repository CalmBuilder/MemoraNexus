"""Shared MemoraNexus client resolution logic."""

from importlib import metadata
from typing import Any, Optional

from memoranexus_client import MemoraNexus

from .config import _key_matches_binding, _same_target, get_config
from .errors import MemoraNexusError

try:
    _VERSION = metadata.version("memoranexus-ag2")
except metadata.PackageNotFoundError:
    _VERSION = "0.0.0"
_USER_AGENT = f"memoranexus-ag2/{_VERSION}"


def resolve_client(
    client: Optional[MemoraNexus],
    memoranexus_api_url: Optional[str],
    api_key: Optional[str],
) -> MemoraNexus:
    """Resolve a MemoraNexus client from explicit args or global config."""
    if client is not None:
        return client

    config = get_config()
    url = memoranexus_api_url or (config.memoranexus_api_url if config else None)
    if api_key is not None:
        # An explicit empty key means do not send an API key.
        key = api_key or None
    elif config is not None:
        # Snapshot each field before validating the pair. Both the target and
        # credential may have been changed on the public, mutable config object.
        inherited_key = config.api_key
        bound_url = config._api_key_bound_url
        fingerprint = config._api_key_fingerprint
        key = (
            inherited_key
            if _same_target(url, bound_url) and _key_matches_binding(inherited_key, fingerprint)
            else None
        )
    else:
        key = None

    if url is None:
        raise MemoraNexusError(
            "No MemoraNexus API URL configured. Pass client= or memoranexus_api_url=, or call configure() first."
        )

    kwargs: dict[str, Any] = {"base_url": url, "timeout": 30.0, "user_agent": _USER_AGENT}
    if key:
        kwargs["api_key"] = key
    return MemoraNexus(**kwargs)
