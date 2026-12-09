"""LiteLLM callback handlers for MemoraNexus memory integration.

This module implements LiteLLM's CustomLogger interface to intercept
LLM calls and integrate with MemoraNexus for memory injection and storage.

HTTP: the async hooks call MemoraNexus with aiohttp on the running event loop.
The sync hooks still use ``requests``: LiteLLM calls ``log_pre_api_call``
synchronously (for native-async providers, on the event-loop thread itself; it
never calls ``async_log_pre_api_call``), and the recalled memories must be in
``messages`` before the provider request is sent, so that hook has no async
form to move to.
"""

import asyncio
import copy
import fnmatch
import hashlib
import logging
import threading
import time
import weakref
from collections import OrderedDict
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import aiohttp
import requests
from litellm.integrations.custom_logger import CustomLogger
from litellm.types.utils import ModelResponse

from .config import (
    MemoraNexusCallSettings,
    MemoraNexusConfig,
    MemoraNexusDefaults,  # Backward compatibility alias
    MemoryInjectionMode,
    _merge_call_settings,
    get_config,
    get_defaults,
)


def _memoranexus_enable_active() -> bool:
    """Return True if enable() is currently active.

    Imported lazily to avoid a circular import with the top-level
    ``memoranexus_litellm`` module. Used by the callback's pre-call hooks
    to short-circuit when enable() is also wired up — without this,
    both the monkeypatch and the callback would inject memories on the
    same request, producing duplicate context.
    """
    try:
        from . import _is_config_scoped, _memory_call_active, _scope_started_hook, is_enabled

        return bool(_memory_call_active.get() or (is_enabled() and (not _scope_started_hook or _is_config_scoped())))
    except Exception:
        return False


logger = logging.getLogger(__name__)


class MemoraNexusError(Exception):
    """Exception raised when a MemoraNexus operation fails.

    This is raised when inject_memories=True and recall fails,
    or when store_conversations=True and store fails.
    """

    pass


# Applied per phase (connect, and each socket read), as requests' timeout=30 is.
_HTTP_TIMEOUT_SECONDS = 30.0


@dataclass(frozen=True)
class _MemoraNexusRequest:
    """A MemoraNexus API call: where it goes and its JSON body."""

    url: str
    body: Dict[str, Any]


@dataclass(frozen=True)
class _StorePlan:
    """What a successful LLM call contributes to the bank, worked out before any HTTP."""

    bank_id: str
    new_conversation_text: str
    metadata: Dict[str, str]
    dedup_key: str


class MemoraNexusCallback(CustomLogger):
    """LiteLLM custom logger that integrates with MemoraNexus memory system.

    This callback handler:
    1. Injects relevant memories into prompts before LLM calls
    2. Stores conversations to MemoraNexus after successful LLM calls

    Features:
    - Works with 100+ LLM providers via LiteLLM
    - Deduplication to avoid storing duplicate conversations
    - Configurable memory injection modes
    - Support for entity observations in recall

    NOTE: MemoraNexusCallback and enable() are mutually exclusive injection paths.
    Use one or the other — not both. Registering MemoraNexusCallback in
    litellm.callbacks while enable() is active causes double memory injection.
    Prefer enable() for most use cases; use MemoraNexusCallback directly only if
    you need LiteLLM's native callback lifecycle (e.g., failure hooks).

    Usage:
        >>> from memoranexus_litellm import configure, enable
        >>> configure(bank_id="my-agent")
        >>> enable()
        >>>
        >>> # Now all LiteLLM calls will have memory integration
        >>> import litellm
        >>> response = litellm.completion(
        ...     model="gpt-4",
        ...     messages=[{"role": "user", "content": "What did we discuss?"}]
        ... )
    """

    def __init__(self):
        """Initialize the MemoraNexus callback handler."""
        super().__init__()
        self._http_session: Optional[requests.Session] = None
        # One aiohttp session per event loop: a session binds to the loop that
        # created it. The lock guards these maps only (no await inside it).
        self._aiohttp_sessions: "weakref.WeakKeyDictionary[asyncio.AbstractEventLoop, aiohttp.ClientSession]" = (
            weakref.WeakKeyDictionary()
        )
        self._http_lock = threading.Lock()
        # Track recently stored conversation hashes for deduplication.
        # OrderedDict gives us true LRU eviction (popitem(last=False)
        # removes the *oldest* entry, unlike set.pop() which is arbitrary)
        # and the lock makes the cache safe across the sync
        # log_success_event path (LiteLLM runs it on an executor thread) and
        # the async path on the event loop.
        self._recent_hashes: "OrderedDict[str, None]" = OrderedDict()
        self._hash_lock = threading.Lock()
        self._max_hash_cache = 1000
        self._request_configs: "OrderedDict[str, MemoraNexusConfig]" = OrderedDict()
        self._request_contexts: Dict[str, str] = {}
        self._request_messages: Dict[str, List[Dict[str, Any]]] = {}
        self._request_started: Dict[str, float] = {}
        self._expired_request_ids = set()
        self._max_active_requests = 1000
        self._request_lifetime_seconds = 900
        self._max_expired_requests = 100000
        self._request_lock = threading.Lock()

    def _get_effective_settings(self, kwargs: Dict[str, Any], config=None) -> MemoraNexusCallSettings:
        """Get effective per-call settings from kwargs with fallback to defaults.

        Uses the unified _merge_call_settings function which automatically handles
        all MemoraNexusCallSettings fields. When a new field is added to the dataclass,
        it automatically works here.

        Per-call kwargs use memoranexus_* prefix (e.g., memoranexus_bank_id, memoranexus_budget).

        Note: memoranexus_query is handled separately in log_pre_api_call since it's
        always per-call (no sensible default for dynamic queries).
        """
        defaults = (config.default_settings if config else get_defaults()) or MemoraNexusCallSettings()
        params = kwargs.get("litellm_params") or {}
        metadata = params.get("metadata", {}) if isinstance(params, dict) else {}
        overrides = dict(metadata) if isinstance(metadata, dict) else {}
        overrides.update(kwargs)
        return _merge_call_settings(defaults, overrides)

    @staticmethod
    def _request_id(kwargs):
        params = kwargs.get("litellm_params") or {}
        return kwargs.get("litellm_call_id") or (params.get("litellm_call_id") if isinstance(params, dict) else None)

    @staticmethod
    def _storage_messages(messages):
        """Keep only fields used by retain; do not cache image/audio payloads."""
        result = []
        for message in messages:
            content = message.get("content", "")
            if isinstance(content, list):
                content = [
                    {"type": "text", "text": part.get("text", "")}
                    for part in content
                    if isinstance(part, dict) and part.get("type") == "text"
                ]
            elif not isinstance(content, str):
                content = ""
            result.append(
                {
                    "role": message.get("role", ""),
                    "content": content,
                    "tool_calls": copy.deepcopy(message.get("tool_calls") or []),
                }
            )
        return result

    def _capture_request_config(self, kwargs, messages):
        config = copy.deepcopy(get_config())
        request_id = self._request_id(kwargs)
        if request_id and config:
            with self._request_lock:
                if request_id in self._request_configs:
                    return self._request_configs[request_id]
                now = time.monotonic()
                expired = [
                    key
                    for key, started in self._request_started.items()
                    if now - started >= self._request_lifetime_seconds
                ]
                for key in expired:
                    self._request_started.pop(key, None)
                    self._request_configs.pop(key, None)
                    self._request_contexts.pop(key, None)
                    self._request_messages.pop(key, None)
                    self._expired_request_ids.add(key)
                if request_id in self._expired_request_ids:
                    raise MemoraNexusError("Memory callback request expired; start a new request with a new call ID.")
                if len(self._expired_request_ids) >= self._max_expired_requests:
                    raise MemoraNexusError("Memory callback expired-request limit reached; clean up the callback.")
                if len(self._request_configs) >= self._max_active_requests:
                    raise MemoraNexusError(
                        "Too many unfinished memory callback requests; clean up the callback before retrying."
                    )
                config.default_settings = self._get_effective_settings(kwargs, config)
                self._request_configs[request_id] = config
                self._request_messages[request_id] = self._storage_messages(messages)
                self._request_started[request_id] = now
        return config

    def _take_request_state(self, kwargs):
        request_id = self._request_id(kwargs)
        if request_id:
            with self._request_lock:
                self._request_contexts.pop(request_id, None)
                self._request_started.pop(request_id, None)
                return self._request_configs.pop(request_id, None), self._request_messages.pop(request_id, None)
        # Direct invocations of the callback outside LiteLLM have no call ID.
        return copy.deepcopy(get_config()), None

    def _settings_for_request(self, kwargs, config):
        return config.default_settings if self._request_id(kwargs) else self._get_effective_settings(kwargs, config)

    def _cached_context(self, kwargs):
        request_id = self._request_id(kwargs)
        with self._request_lock:
            return (
                (request_id in self._request_contexts, self._request_contexts.get(request_id))
                if request_id
                else (False, None)
            )

    def _remember_context(self, kwargs, context):
        request_id = self._request_id(kwargs)
        if request_id:
            with self._request_lock:
                if request_id in self._request_configs:
                    self._request_contexts[request_id] = context or ""

    def _apply_context(self, messages, context, config):
        if not context:
            return

        # LiteLLM may carry the already-injected message into a fallback attempt.
        def contains_context(message):
            content = message.get("content", "")
            if isinstance(content, str):
                return context in content
            return isinstance(content, list) and any(
                isinstance(part, dict) and context in str(part.get("text", "")) for part in content
            )

        if any(contains_context(message) for message in messages):
            return
        updated_messages = self._inject_memories_into_messages(messages, context, config)
        messages.clear()
        messages.extend(updated_messages)

    @staticmethod
    def _headers(config: MemoraNexusConfig) -> Dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if config.api_key:
            headers["Authorization"] = f"Bearer {config.api_key}"
        return headers

    def _get_http_session(self) -> requests.Session:
        """Get or create the requests Session used by the sync hooks (thread-safe)."""
        if self._http_session is None:
            with self._http_lock:
                if self._http_session is None:
                    self._http_session = requests.Session()
        return self._http_session

    def _get_aiohttp_session(self) -> aiohttp.ClientSession:
        """The running loop's aiohttp session, created on first use."""
        loop = asyncio.get_running_loop()
        with self._http_lock:
            # Drop sessions of loops that have closed (e.g. a caller's per-call
            # asyncio.run). The session holds its loop, so the weak map alone never
            # releases it; its close() needs that loop, so release the connector
            # synchronously — BaseConnector._close is the sync half of close().
            for dead in [dead for dead in self._aiohttp_sessions if dead.is_closed()]:
                stale = self._aiohttp_sessions.pop(dead)
                connector = stale.connector
                stale.detach()
                if connector is not None:
                    connector._close()
            session = self._aiohttp_sessions.get(loop)
            if session is None or session.closed:
                session = aiohttp.ClientSession(
                    timeout=aiohttp.ClientTimeout(
                        total=None, connect=_HTTP_TIMEOUT_SECONDS, sock_read=_HTTP_TIMEOUT_SECONDS
                    )
                )
                self._aiohttp_sessions[loop] = session
            return session

    def _http_post(self, url: str, json_data: dict, config: MemoraNexusConfig) -> dict:
        """Make a synchronous HTTP POST request (sync hooks only).

        Raises:
            MemoraNexusError: If the request fails for any reason.
        """
        try:
            response = self._get_http_session().post(
                url, json=json_data, headers=self._headers(config), timeout=_HTTP_TIMEOUT_SECONDS
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            if config.verbose:
                logger.error(f"HTTP POST failed: {e}")
            raise MemoraNexusError(f"MemoraNexus API request failed: {e}") from e

    async def _ahttp_post(self, url: str, json_data: dict, config: MemoraNexusConfig) -> dict:
        """Async HTTP POST on the running loop.

        Raises:
            MemoraNexusError: If the request fails for any reason.
        """
        try:
            async with self._get_aiohttp_session().post(url, json=json_data, headers=self._headers(config)) as response:
                response.raise_for_status()
                return await response.json(content_type=None)
        except Exception as e:
            if config.verbose:
                logger.error(f"HTTP POST failed: {e}")
            raise MemoraNexusError(f"MemoraNexus API request failed: {e}") from e

    def _should_skip_model(self, model: str, config: MemoraNexusConfig) -> bool:
        """Check if this model should be excluded from interception."""
        for pattern in config.excluded_models:
            if fnmatch.fnmatch(model.lower(), pattern.lower()):
                return True
        return False

    def _extract_user_query(self, messages: List[Dict[str, Any]]) -> Optional[str]:
        """Extract the user's query from the last user message."""
        for msg in reversed(messages):
            role = msg.get("role", "")
            if role == "user":
                content = msg.get("content")
                if isinstance(content, str):
                    return content
                elif isinstance(content, list):
                    # Handle structured content (e.g., vision messages)
                    text_parts = []
                    for item in content:
                        if isinstance(item, dict) and item.get("type") == "text":
                            text_parts.append(item.get("text", ""))
                    if text_parts:
                        return " ".join(text_parts)
        return None

    def _compute_conversation_hash(
        self,
        user_input: str,
        assistant_output: str,
    ) -> str:
        """Compute a hash for deduplication."""
        content = f"{user_input.strip().lower()}|{assistant_output.strip().lower()}"
        return hashlib.md5(content.encode()).hexdigest()[:16]

    def _is_duplicate(self, conv_hash: str) -> bool:
        """Check if this conversation was recently stored.

        Thread-safe under concurrent sync + async callback paths, with
        true LRU eviction (oldest hash dropped first) when the cache is
        full.
        """
        with self._hash_lock:
            if conv_hash in self._recent_hashes:
                # Touch to mark as most-recently-used.
                self._recent_hashes.move_to_end(conv_hash)
                return True

            self._recent_hashes[conv_hash] = None
            if len(self._recent_hashes) > self._max_hash_cache:
                self._recent_hashes.popitem(last=False)

        return False

    def _format_memories(self, results: List[Any], settings: MemoraNexusDefaults, config: MemoraNexusConfig) -> str:
        """Format memory recall results into a context string.

        Results can be RecallResult objects (with .text, .type attributes)
        or dicts (with get() method).
        """
        if not results:
            return ""

        # Apply limit if set, otherwise use all results
        results_to_use = results[: settings.max_memories] if settings.max_memories else results
        memory_lines = []
        for i, result in enumerate(results_to_use, 1):
            # Handle both RecallResult objects and dicts
            if hasattr(result, "text"):
                text = result.text or ""
                fact_type = getattr(result, "type", "world") or "world"
                weight = getattr(result, "weight", 0.0) or 0.0
            else:
                text = result.get("text", "")
                fact_type = result.get("type", result.get("fact_type", "world"))
                weight = result.get("weight", 0.0)

            if text:
                # Include metadata for context
                type_label = fact_type.upper() if fact_type else "MEMORY"
                line = f"{i}. [{type_label}] {text}"
                if weight > 0 and config.verbose:
                    line += f" (relevance: {weight:.2f})"
                memory_lines.append(line)

        if not memory_lines:
            return ""

        return "# Relevant Memories\nThe following information from memory may be relevant:\n\n" + "\n".join(
            memory_lines
        )

    def _inject_memories_into_messages(
        self,
        messages: List[Dict[str, Any]],
        memory_context: str,
        config: MemoraNexusConfig,
    ) -> List[Dict[str, Any]]:
        """Inject memory context into the messages list."""
        if not memory_context:
            return messages

        updated_messages = list(messages)  # Make a copy

        if config.injection_mode == MemoryInjectionMode.SYSTEM_MESSAGE:
            # Find existing system message or create new one
            for i, msg in enumerate(updated_messages):
                if msg.get("role") == "system":
                    # Append to existing system message
                    existing_content = msg.get("content", "")
                    updated_messages[i] = {
                        **msg,
                        "content": (
                            existing_content + [{"type": "text", "text": memory_context}]
                            if isinstance(existing_content, list)
                            else f"{existing_content}\n\n{memory_context}"
                        ),
                    }
                    return updated_messages

            # No system message found, prepend one
            updated_messages.insert(0, {"role": "system", "content": memory_context})

        elif config.injection_mode == MemoryInjectionMode.PREPEND_USER:
            # Find the last user message and prepend context
            for i in range(len(updated_messages) - 1, -1, -1):
                if updated_messages[i].get("role") == "user":
                    original_content = updated_messages[i].get("content", "")
                    if isinstance(original_content, str):
                        updated_messages[i] = {
                            **updated_messages[i],
                            "content": f"{memory_context}\n\n---\n\n{original_content}",
                        }
                    elif isinstance(original_content, list):
                        updated_messages[i] = {
                            **updated_messages[i],
                            "content": [{"type": "text", "text": memory_context}] + original_content,
                        }
                    break

        return updated_messages

    @staticmethod
    def _require_bank_id(settings: MemoraNexusDefaults) -> str:
        bank_id = settings.bank_id
        if not bank_id:
            raise MemoraNexusError(
                "No bank_id configured. Call set_defaults(bank_id=...) "
                "or pass memoranexus_bank_id=... to the completion call."
            )
        return bank_id

    def _recall_request(
        self, query: str, settings: MemoraNexusDefaults, config: MemoraNexusConfig
    ) -> _MemoraNexusRequest:
        """Build the recall call. Raises MemoraNexusError when no bank_id is configured."""
        bank_id = self._require_bank_id(settings)

        request_data: Dict[str, Any] = {
            "query": query,
            "budget": settings.budget or "mid",
            "max_tokens": settings.max_memory_tokens or 4096,
        }
        if settings.fact_types:
            request_data["types"] = settings.fact_types
        if settings.recall_tags:
            request_data["tags"] = settings.recall_tags
            request_data["tags_match"] = settings.recall_tags_match

        # Add trace parameter for debugging
        if settings.trace:
            request_data["trace"] = True

        # Add include options for entity observations
        # include_entities=True -> include: {entities: {}}
        # include_entities=False -> include: {entities: null}
        if settings.include_entities:
            request_data["include"] = {"entities": {}}
        else:
            request_data["include"] = {"entities": None}

        return _MemoraNexusRequest(
            url=f"{config.memoranexus_api_url}/v1/default/banks/{bank_id}/memories/recall",
            body=request_data,
        )

    @staticmethod
    def _recall_results(response: Optional[dict]) -> List[Dict[str, Any]]:
        if response and "results" in response:
            return response["results"]
        return []

    def _recall_memories_sync(
        self, query: str, settings: MemoraNexusDefaults, config: MemoraNexusConfig
    ) -> List[Dict[str, Any]]:
        """Recall relevant memories from MemoraNexus (sync) using direct HTTP.

        Raises:
            MemoraNexusError: If inject_memories=True and recall fails.
        """
        request = self._recall_request(query, settings, config)
        try:
            response = self._http_post(request.url, request.body, config)
        except MemoraNexusError as e:
            if config.verbose:
                logger.error(f"Failed to recall memories: {e}")
            raise MemoraNexusError(f"Memory recall failed: {e}") from e
        return self._recall_results(response)

    async def _recall_memories_async(
        self, query: str, settings: MemoraNexusDefaults, config: MemoraNexusConfig
    ) -> List[Dict[str, Any]]:
        """Recall relevant memories from MemoraNexus (async, aiohttp on the running loop).

        Raises:
            MemoraNexusError: If inject_memories=True and recall fails.
        """
        request = self._recall_request(query, settings, config)
        try:
            response = await self._ahttp_post(request.url, request.body, config)
        except MemoraNexusError as e:
            if config.verbose:
                logger.error(f"Failed to recall memories: {e}")
            raise MemoraNexusError(f"Memory recall failed: {e}") from e
        return self._recall_results(response)

    def _reflect_request(
        self, query: str, settings: MemoraNexusDefaults, config: MemoraNexusConfig
    ) -> _MemoraNexusRequest:
        """Build the reflect call. Raises MemoraNexusError when no bank_id is configured."""
        bank_id = self._require_bank_id(settings)

        request_data: Dict[str, Any] = {
            "query": query,
            "budget": settings.budget or "mid",
            "max_tokens": settings.max_memory_tokens or 4096,
        }

        # Add context if provided (shapes reasoning but not retrieval)
        if settings.reflect_context:
            request_data["context"] = settings.reflect_context

        # Add response_schema for structured output
        if settings.reflect_response_schema:
            request_data["response_schema"] = settings.reflect_response_schema

        # Add tags filtering
        if settings.recall_tags:
            request_data["tags"] = settings.recall_tags
            request_data["tags_match"] = settings.recall_tags_match

        # Add include options for facts if requested
        if settings.reflect_include_facts:
            request_data["include"] = {"facts": {}}

        return _MemoraNexusRequest(
            url=f"{config.memoranexus_api_url}/v1/default/banks/{bank_id}/reflect",
            body=request_data,
        )

    @staticmethod
    def _reflect_text(response: Optional[dict], settings: MemoraNexusDefaults) -> Optional[str]:
        if not response:
            return None
        # Handle structured output if schema was provided
        if settings.reflect_response_schema and "structured_output" in response:
            # Return structured output as JSON string for injection
            import json

            return json.dumps(response["structured_output"], indent=2)
        # Otherwise return text response
        return response.get("text", "")

    def _reflect_sync(self, query: str, settings: MemoraNexusDefaults, config: MemoraNexusConfig) -> Optional[str]:
        """Generate a reflection response from MemoraNexus (sync) using direct HTTP.

        Returns:
            The reflect response text, or None if no response.

        Raises:
            MemoraNexusError: If inject_memories=True and reflect fails.
        """
        request = self._reflect_request(query, settings, config)
        try:
            response = self._http_post(request.url, request.body, config)
        except MemoraNexusError as e:
            if config.verbose:
                logger.error(f"Failed to reflect: {e}")
            raise MemoraNexusError(f"Reflect failed: {e}") from e
        return self._reflect_text(response, settings)

    async def _reflect_async(
        self, query: str, settings: MemoraNexusDefaults, config: MemoraNexusConfig
    ) -> Optional[str]:
        """Generate a reflection response from MemoraNexus (async, aiohttp on the running loop).

        Returns:
            The reflect response text, or None if no response.

        Raises:
            MemoraNexusError: If inject_memories=True and reflect fails.
        """
        request = self._reflect_request(query, settings, config)
        try:
            response = await self._ahttp_post(request.url, request.body, config)
        except MemoraNexusError as e:
            if config.verbose:
                logger.error(f"Failed to reflect: {e}")
            raise MemoraNexusError(f"Reflect failed: {e}") from e
        return self._reflect_text(response, settings)

    def _plan_store(
        self,
        messages: List[Dict[str, Any]],
        response: ModelResponse,
        model: str,
        settings: MemoraNexusDefaults,
        config: MemoraNexusConfig,
    ) -> Optional[_StorePlan]:
        """Work out what to store for this LLM call, or None when there is nothing to store.

        IMPORTANT: This intentionally sends the FULL conversation history each call,
        not just the new messages. This is required because MemoraNexus's retain API
        with document_id performs an UPSERT (replace), not an append.

        If we only sent deltas (new messages), MemoraNexus would only have the latest
        fragment and lose all prior context. By sending the full conversation each
        time, MemoraNexus always has the complete context to extract meaningful facts.

        Example with delta-only (WRONG):
            Call 1: "USER: deliver to Alex\\nASSISTANT_TOOL_CALLS: look_at_business"
            Call 2: "TOOL_RESULT: TechStart Labs\\nASSISTANT_TOOL_CALLS: go_up"  # Lost context!

        Example with full conversation (CORRECT):
            Call 1: "USER: deliver to Alex\\nASSISTANT_TOOL_CALLS: look_at_business"
            Call 2: "USER: deliver to Alex\\nASSISTANT_TOOL_CALLS: look_at_business\\n
                     TOOL_RESULT: TechStart Labs\\nASSISTANT_TOOL_CALLS: go_up"  # Full context!

        Each upsert replaces the previous, so the final stored document contains
        the complete conversation for MemoraNexus to process.

        Raises:
            MemoraNexusError: If no bank_id is configured.
        """
        bank_id = self._require_bank_id(settings)

        # Streaming responses (CustomStreamWrapper) don't have .choices — skip storage
        if not hasattr(response, "choices"):
            if config.verbose:
                logger.debug("Skipping storage for streaming response (no .choices attribute)")
            return None

        # Extract assistant response from the LLM response
        assistant_output = ""
        assistant_tool_calls = []
        if response.choices and len(response.choices) > 0:
            choice = response.choices[0]
            if hasattr(choice, "message") and choice.message:
                assistant_output = choice.message.content or ""
                # Also capture tool calls
                if hasattr(choice.message, "tool_calls") and choice.message.tool_calls:
                    for tc in choice.message.tool_calls:
                        if hasattr(tc, "function"):
                            assistant_tool_calls.append(f"{tc.function.name}({tc.function.arguments})")

        # Skip if no content AND no tool calls - nothing to store
        if not assistant_output and not assistant_tool_calls:
            return None

        # Build conversation items - each message becomes a separate item
        # All linked by document_id for MemoraNexus to process together
        items = []
        for msg in messages:
            role = msg.get("role", "").upper()
            content = msg.get("content", "")

            # Skip system messages - they're instructions, not conversation
            if role == "SYSTEM":
                continue

            # Handle tool messages (results from tool calls)
            if role == "TOOL":
                items.append(f"TOOL_RESULT: {content}")
                continue

            # Handle assistant messages with tool calls
            tool_calls = msg.get("tool_calls", [])
            if tool_calls:
                tc_strs = []
                for tc in tool_calls:
                    if hasattr(tc, "function"):
                        tc_strs.append(f"{tc.function.name}({tc.function.arguments})")
                    elif isinstance(tc, dict) and "function" in tc:
                        func = tc["function"]
                        tc_strs.append(f"{func.get('name', '')}({func.get('arguments', '')})")
                if tc_strs:
                    items.append(f"ASSISTANT_TOOL_CALLS: {'; '.join(tc_strs)}")
                if content:
                    items.append(f"ASSISTANT: {content}")
                continue

            # Handle structured content (e.g., vision messages)
            if isinstance(content, list):
                text_parts = []
                for item in content:
                    if isinstance(item, dict) and item.get("type") == "text":
                        text_parts.append(item.get("text", ""))
                content = " ".join(text_parts)

            if content:
                # Map roles to clearer labels
                label = "USER" if role == "USER" else "ASSISTANT"
                items.append(f"{label}: {content}")

        # Add the new assistant response (text or tool calls)
        if assistant_output:
            items.append(f"ASSISTANT: {assistant_output}")
        if assistant_tool_calls:
            items.append(f"ASSISTANT_TOOL_CALLS: {'; '.join(assistant_tool_calls)}")

        if not items:
            return None

        # Use last user message for deduplication hash
        user_input = self._extract_user_query(messages) or ""

        # Deduplication check - include tool calls if no text content
        dedup_output = assistant_output or ";".join(assistant_tool_calls)
        scope = (
            config.memoranexus_api_url,
            config.api_key,
            bank_id,
            settings.effective_document_id,
            tuple(settings.tags or ()),
            "\n\n".join(items),
            user_input,
            dedup_output,
        )
        conv_hash = hashlib.sha256(repr(scope).encode()).hexdigest()
        if self._is_duplicate(conv_hash):
            if config.verbose:
                logger.debug(f"Skipping duplicate conversation: {conv_hash}")
            return None

        # Build metadata
        metadata = {
            "source": "litellm",
            "model": model,
        }

        # Add token usage if available
        if hasattr(response, "usage") and response.usage:
            if hasattr(response.usage, "total_tokens"):
                metadata["tokens"] = str(response.usage.total_tokens)

        # Build the full conversation as a single item for now
        # (Future: could store each message as separate item in same document)
        return _StorePlan(
            bank_id=bank_id, new_conversation_text="\n\n".join(items), metadata=metadata, dedup_key=conv_hash
        )

    @staticmethod
    def _store_request(
        plan: _StorePlan,
        model: str,
        settings: MemoraNexusDefaults,
        config: MemoraNexusConfig,
    ) -> _MemoraNexusRequest:
        """Build the retain call. With a session document, the server appends this turn to it.

        Only the new turn is sent: reading the document and storing the joined text with
        replace lost turns when stores overlapped or the read failed (#5378).
        """
        item_data: Dict[str, Any] = {
            "content": plan.new_conversation_text,
            "context": f"conversation:litellm:{model}",
            "metadata": plan.metadata,
            "document_id": settings.effective_document_id,  # Group by session/document
        }
        if settings.effective_document_id:
            item_data["update_mode"] = "append"
        if settings.tags:
            item_data["tags"] = settings.tags

        return _MemoraNexusRequest(
            url=f"{config.memoranexus_api_url}/v1/default/banks/{plan.bank_id}/memories",
            body={"items": [item_data]},
        )

    def _store_conversation_sync(
        self,
        messages: List[Dict[str, Any]],
        response: ModelResponse,
        model: str,
        settings: MemoraNexusDefaults,
        config: MemoraNexusConfig,
    ) -> None:
        """Store the conversation to MemoraNexus (sync) using direct HTTP. See ``_plan_store``.

        Raises:
            MemoraNexusError: If store_conversations=True and store fails.
        """
        plan = self._plan_store(messages, response, model, settings, config)
        if plan is None:
            return

        request = self._store_request(plan, model, settings, config)
        try:
            self._http_post(request.url, request.body, config)
            if config.verbose:
                logger.info(f"Stored conversation to MemoraNexus bank: {plan.bank_id}")
        except Exception as e:
            with self._hash_lock:
                self._recent_hashes.pop(plan.dedup_key, None)
            if config.verbose:
                logger.error(f"Failed to store conversation: {e}")
            raise MemoraNexusError(f"Memory storage failed: {e}") from e

    async def _store_conversation_async(
        self,
        messages: List[Dict[str, Any]],
        response: ModelResponse,
        model: str,
        settings: MemoraNexusDefaults,
        config: MemoraNexusConfig,
    ) -> None:
        """Store the conversation to MemoraNexus (async, aiohttp on the running loop). See ``_plan_store``.

        Raises:
            MemoraNexusError: If store_conversations=True and store fails.
        """
        plan = self._plan_store(messages, response, model, settings, config)
        if plan is None:
            return

        request = self._store_request(plan, model, settings, config)
        try:
            await self._ahttp_post(request.url, request.body, config)
            if config.verbose:
                logger.info(f"Stored conversation to MemoraNexus bank: {plan.bank_id}")
        except Exception as e:
            with self._hash_lock:
                self._recent_hashes.pop(plan.dedup_key, None)
            if config.verbose:
                logger.error(f"Failed to store conversation: {e}")
            raise MemoraNexusError(f"Memory storage failed: {e}") from e

    # ========== LiteLLM CustomLogger Interface ==========

    def log_pre_api_call(
        self,
        model: str,
        messages: List[Dict[str, Any]],
        kwargs: Dict[str, Any],
    ) -> None:
        """Called before making the API call (sync).

        This is where we inject memories into the messages.
        """
        if _memoranexus_enable_active():
            return

        config = self._capture_request_config(kwargs, messages)
        if not config:
            return

        # Get effective settings (kwargs override defaults)
        settings = self._settings_for_request(kwargs, config)
        if not settings.inject_memories:
            return
        if not settings.bank_id:
            raise MemoraNexusError(
                "No bank_id configured. Either call set_defaults(bank_id=...) "
                "or pass memoranexus_bank_id=... to the completion call."
            )

        if self._should_skip_model(model, config):
            return

        cached, memory_context = self._cached_context(kwargs)
        if cached:
            self._apply_context(messages, memory_context, config)
            return

        # Use memoranexus_query if provided, otherwise fall back to the last user message
        custom_query = settings.query or kwargs.get("memoranexus_query")
        user_query = custom_query or self._extract_user_query(messages)
        if not user_query:
            return

        # Use reflect or recall based on settings
        if settings.use_reflect:
            # Use reflect API for disposition-aware reasoning
            reflect_response = self._reflect_sync(user_query, settings, config)
            if not reflect_response:
                self._remember_context(kwargs, "")
                return

            # Format reflect response as context
            memory_context = f"# Relevant Context from Memory\n{reflect_response}"
        else:
            # Use recall API for raw fact retrieval
            memories = self._recall_memories_sync(user_query, settings, config)
            if not memories:
                self._remember_context(kwargs, "")
                return

            # Format and inject memories
            memory_context = self._format_memories(memories, settings, config)

        self._remember_context(kwargs, memory_context)
        self._apply_context(messages, memory_context, config)

        if config.verbose:
            mode = "reflect" if settings.use_reflect else "recall"
            logger.info(f"Injected memory context via {mode}")

    async def async_log_pre_api_call(
        self,
        model: str,
        messages: List[Dict[str, Any]],
        kwargs: Dict[str, Any],
    ) -> None:
        """Called before making the API call (async).

        This is where we inject memories into the messages.
        """
        if _memoranexus_enable_active():
            return

        config = self._capture_request_config(kwargs, messages)
        if not config:
            return

        # Get effective settings (kwargs override defaults)
        settings = self._settings_for_request(kwargs, config)
        if not settings.inject_memories:
            return
        if not settings.bank_id:
            raise MemoraNexusError(
                "No bank_id configured. Either call set_defaults(bank_id=...) "
                "or pass memoranexus_bank_id=... to the completion call."
            )

        if self._should_skip_model(model, config):
            return

        cached, memory_context = self._cached_context(kwargs)
        if cached:
            self._apply_context(messages, memory_context, config)
            return

        # Use memoranexus_query if provided, otherwise fall back to the last user message
        custom_query = settings.query or kwargs.get("memoranexus_query")
        user_query = custom_query or self._extract_user_query(messages)
        if not user_query:
            return

        # Use reflect or recall based on settings
        if settings.use_reflect:
            # Use reflect API for disposition-aware reasoning
            reflect_response = await self._reflect_async(user_query, settings, config)
            if not reflect_response:
                self._remember_context(kwargs, "")
                return

            # Format reflect response as context
            memory_context = f"# Relevant Context from Memory\n{reflect_response}"
        else:
            # Use recall API for raw fact retrieval
            memories = await self._recall_memories_async(user_query, settings, config)
            if not memories:
                self._remember_context(kwargs, "")
                return

            # Format and inject memories
            memory_context = self._format_memories(memories, settings, config)

        self._remember_context(kwargs, memory_context)
        self._apply_context(messages, memory_context, config)

        if config.verbose:
            mode = "reflect" if settings.use_reflect else "recall"
            logger.info(f"Injected memory context via {mode}")

    def log_success_event(
        self,
        kwargs: Dict[str, Any],
        response_obj: Any,
        start_time: float,
        end_time: float,
    ) -> None:
        """Called after successful API call (sync).

        This is where we store the conversation.
        """
        if _memoranexus_enable_active():
            return
        config, original_messages = self._take_request_state(kwargs)
        if not config:
            return

        # Get effective settings (kwargs override defaults)
        settings = self._settings_for_request(kwargs, config)
        if not settings.store_conversations:
            return
        if not settings.bank_id:
            # bank_id validation already done in log_pre_api_call
            return

        model = kwargs.get("model", "unknown")
        if self._should_skip_model(model, config):
            return

        messages = original_messages if original_messages is not None else kwargs.get("messages", [])
        if not messages:
            return

        # Store the conversation
        self._store_conversation_sync(messages, response_obj, model, settings, config)

    async def async_log_success_event(
        self,
        kwargs: Dict[str, Any],
        response_obj: Any,
        start_time: float,
        end_time: float,
    ) -> None:
        """Called after successful API call (async).

        This is where we store the conversation.
        """
        if _memoranexus_enable_active():
            return
        config, original_messages = self._take_request_state(kwargs)
        if not config:
            return

        # Get effective settings (kwargs override defaults)
        settings = self._settings_for_request(kwargs, config)
        if not settings.store_conversations:
            return
        if not settings.bank_id:
            # bank_id validation already done in async_log_pre_api_call
            return

        model = kwargs.get("model", "unknown")
        if self._should_skip_model(model, config):
            return

        messages = original_messages if original_messages is not None else kwargs.get("messages", [])
        if not messages:
            return

        # Store the conversation
        await self._store_conversation_async(messages, response_obj, model, settings, config)

    def log_failure_event(
        self,
        kwargs: Dict[str, Any],
        response_obj: Any,
        start_time: float,
        end_time: float,
    ) -> None:
        """Called after failed API call (sync)."""
        # We don't store failed conversations
        # A failure may be followed by a fallback with the same call ID.
        pass

    async def async_log_failure_event(
        self,
        kwargs: Dict[str, Any],
        response_obj: Any,
        start_time: float,
        end_time: float,
    ) -> None:
        """Called after failed API call (async)."""
        # We don't store failed conversations
        # Keep the original target until a successful fallback or eviction.
        pass

    def close(self) -> None:
        """Clean up resources.

        An aiohttp session can only be closed on its own loop (``aclose()`` does
        that for the running one); here the per-loop sessions are just dropped.
        """
        with self._http_lock:
            if self._http_session is not None:
                try:
                    self._http_session.close()
                except Exception:
                    pass
                self._http_session = None
            self._aiohttp_sessions.clear()
        self._recent_hashes.clear()
        with self._request_lock:
            self._request_configs.clear()
            self._request_contexts.clear()
            self._request_messages.clear()
            self._request_started.clear()
            self._expired_request_ids.clear()

    async def aclose(self) -> None:
        """Close the running loop's aiohttp session, then release everything ``close()`` does."""
        with self._http_lock:
            session = self._aiohttp_sessions.pop(asyncio.get_running_loop(), None)
        if session is not None and not session.closed:
            await session.close()
        self.close()


# Global callback instance
_callback: Optional[MemoraNexusCallback] = None


def get_callback() -> MemoraNexusCallback:
    """Get the global callback instance, creating it if necessary."""
    global _callback
    if _callback is None:
        _callback = MemoraNexusCallback()
    return _callback


def cleanup_callback() -> None:
    """Clean up the global callback instance."""
    global _callback
    if _callback is not None:
        _callback.close()
        _callback = None
