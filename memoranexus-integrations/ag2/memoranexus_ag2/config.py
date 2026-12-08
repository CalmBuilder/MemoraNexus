"""Global configuration for MemoraNexus-AG2 integration."""

import hashlib
import hmac
import os
import secrets
from dataclasses import dataclass, field
from typing import Optional

DEFAULT_MEMORANEXUS_API_URL = "http://localhost:8888"
MEMORANEXUS_API_KEY_ENV = "MEMORANEXUS_API_KEY"
MEMORANEXUS_API_URL_ENV = "MEMORANEXUS_API_URL"

# Store a keyed fingerprint, not a second copy of a mutable public credential.
_CREDENTIAL_FINGERPRINT_KEY = secrets.token_bytes(32)


def _key_fingerprint(key: Optional[str]) -> Optional[bytes]:
    if not isinstance(key, str) or not key:
        return None
    try:
        return hmac.digest(_CREDENTIAL_FINGERPRINT_KEY, key.encode("utf-8"), hashlib.sha256)
    except UnicodeEncodeError:
        return None


def _key_matches_binding(key: Optional[str], fingerprint: Optional[bytes]) -> bool:
    current = _key_fingerprint(key)
    return current is not None and fingerprint is not None and hmac.compare_digest(current, fingerprint)


def _same_target(a: Optional[str], b: Optional[str]) -> bool:
    """Compare like the SDK: strip trailing slashes, otherwise preserve the URL."""
    return isinstance(a, str) and isinstance(b, str) and bool(a) and bool(b) and a.rstrip("/") == b.rstrip("/")


@dataclass
class MemoraNexusAG2Config:
    """Connection and default settings for the AG2 integration.

    Attributes:
        memoranexus_api_url: URL of the MemoraNexus API server.
        api_key: API key for MemoraNexus authentication.
        budget: Default recall budget level (low/mid/high).
        max_tokens: Default maximum tokens for recall results.
        tags: Default tags applied when storing memories.
        recall_tags: Default tags to filter when searching memories.
        recall_tags_match: Tag matching mode (any/all/any_strict/all_strict).
        verbose: Enable verbose logging.
    """

    memoranexus_api_url: str = DEFAULT_MEMORANEXUS_API_URL
    api_key: Optional[str] = None
    budget: str = "mid"
    max_tokens: int = 4096
    tags: Optional[list[str]] = None
    recall_tags: Optional[list[str]] = None
    recall_tags_match: str = "any"
    verbose: bool = False
    # Returned configs are mutable. An implicit key remains associated with the
    # original target and value even if public fields are changed afterwards.
    _api_key_bound_url: Optional[str] = field(default=None, init=False, repr=False, compare=False)
    _api_key_fingerprint: Optional[bytes] = field(default=None, init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        self._api_key_fingerprint = _key_fingerprint(self.api_key)
        self._api_key_bound_url = self.memoranexus_api_url if self._api_key_fingerprint is not None else None


_global_config: Optional[MemoraNexusAG2Config] = None


def configure(
    memoranexus_api_url: Optional[str] = None,
    api_key: Optional[str] = None,
    budget: str = "mid",
    max_tokens: int = 4096,
    tags: Optional[list[str]] = None,
    recall_tags: Optional[list[str]] = None,
    recall_tags_match: str = "any",
    verbose: bool = False,
) -> MemoraNexusAG2Config:
    """Configure MemoraNexus connection and default settings.

    Args:
        memoranexus_api_url: MemoraNexus API URL (default: http://localhost:8888).
        api_key: Explicit key; an empty string sends no key. When omitted, the
            environment key is inherited only if the selected URL matches
            MEMORANEXUS_API_URL (or localhost when that variable is unset).
            This does not disable server-side authentication.
        budget: Default recall budget (low/mid/high).
        max_tokens: Default max tokens for recall.
        tags: Default tags for retain operations.
        recall_tags: Default tags to filter recall/search.
        recall_tags_match: Tag matching mode.
        verbose: Enable verbose logging.

    Returns:
        The configured MemoraNexusAG2Config.
    """
    global _global_config

    resolved_url = memoranexus_api_url or DEFAULT_MEMORANEXUS_API_URL
    environment_url = os.environ.get(MEMORANEXUS_API_URL_ENV) or DEFAULT_MEMORANEXUS_API_URL
    if api_key is not None:
        resolved_key = api_key or None
    elif _same_target(resolved_url, environment_url):
        resolved_key = os.environ.get(MEMORANEXUS_API_KEY_ENV) or None
    else:
        resolved_key = None

    _global_config = MemoraNexusAG2Config(
        memoranexus_api_url=resolved_url,
        api_key=resolved_key,
        budget=budget,
        max_tokens=max_tokens,
        tags=tags,
        recall_tags=recall_tags,
        recall_tags_match=recall_tags_match,
        verbose=verbose,
    )

    return _global_config


def get_config() -> Optional[MemoraNexusAG2Config]:
    """Get the current global configuration."""
    return _global_config


def reset_config() -> None:
    """Reset global configuration to None."""
    global _global_config
    _global_config = None
