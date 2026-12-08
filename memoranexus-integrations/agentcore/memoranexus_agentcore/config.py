"""
Configuration for memoranexus-agentcore.

Supports global configuration (via configure()) and per-adapter overrides.
"""

from __future__ import annotations

import hashlib
import hmac
import os
import secrets
from dataclasses import dataclass, field

DEFAULT_MEMORANEXUS_API_URL = "http://localhost:8888"
MEMORANEXUS_API_URL_ENV = "MEMORANEXUS_API_URL"
MEMORANEXUS_API_KEY_ENV = "MEMORANEXUS_API_KEY"
MEMORANEXUS_API_TOKEN_ENV = "MEMORANEXUS_API_TOKEN"

# Per-process key: the config only stores a keyed fingerprint, not a second
# plaintext copy of an earlier credential after the public field is changed.
_CREDENTIAL_FINGERPRINT_KEY = secrets.token_bytes(32)


def _key_fingerprint(key: str | None) -> bytes | None:
    if not isinstance(key, str) or not key:
        return None
    try:
        return hmac.digest(_CREDENTIAL_FINGERPRINT_KEY, key.encode("utf-8"), hashlib.sha256)
    except UnicodeEncodeError:
        # An invalid mutated field must not become an implicitly inherited key.
        return None


def _key_matches_binding(key: str | None, fingerprint: bytes | None) -> bool:
    current = _key_fingerprint(key)
    return current is not None and fingerprint is not None and hmac.compare_digest(current, fingerprint)


@dataclass
class MemoraNexusAgentCoreConfig:
    """Global configuration for the AgentCore–MemoraNexus adapter."""

    memoranexus_api_url: str = DEFAULT_MEMORANEXUS_API_URL
    """MemoraNexus server URL."""

    api_key: str | None = None
    """Optional key bound to the selected URL when this config is created."""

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

    # Keep the key associated with the target selected when the config was
    # created, even if the publicly returned config object is later mutated.
    _api_key_bound_url: str | None = field(default=None, init=False, repr=False, compare=False)
    _api_key_fingerprint: bytes | None = field(default=None, init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        self._api_key_bound_url = self.memoranexus_api_url if self.api_key else None
        self._api_key_fingerprint = _key_fingerprint(self.api_key)


def _key_for_target(
    explicit_key: str | None, target_url: str, inherited_key: str | None, inherited_url: str | None
) -> str | None:
    """Inherit only for the same target; an explicit empty key sends no API key."""
    if explicit_key is not None:
        return explicit_key or None
    if inherited_key and inherited_url and target_url.rstrip("/") == inherited_url.rstrip("/"):
        return inherited_key
    return None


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

    Call once at application startup, before creating any adapters. An implicit
    environment key is used only when the selected URL matches the environment
    URL (or the built-in local default). Pass an explicit key for a different
    URL. Pass an empty string to avoid sending an API key. Server-side authentication
    still applies. Existing
    adapters keep their original configuration snapshot.

    Example:
        from memoranexus_agentcore import configure

        configure(
            memoranexus_api_url="http://localhost:8888",
            api_key=os.environ["MEMORANEXUS_API_KEY"],
        )
    """
    global _global_config

    env_url = os.environ.get(MEMORANEXUS_API_URL_ENV) or DEFAULT_MEMORANEXUS_API_URL
    resolved_url = memoranexus_api_url or env_url
    env_key = os.environ.get(MEMORANEXUS_API_KEY_ENV) or os.environ.get(MEMORANEXUS_API_TOKEN_ENV)
    resolved_key = _key_for_target(api_key, resolved_url, env_key, env_url)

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
