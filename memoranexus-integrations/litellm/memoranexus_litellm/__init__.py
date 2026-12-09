"""MemoraNexus-LiteLLM: Universal LLM memory integration via LiteLLM.

This package provides automatic memory integration for any LLM provider
supported by LiteLLM (100+ providers including OpenAI, Anthropic, Groq,
Azure, AWS Bedrock, Google Vertex AI, and more).

Features:
- Automatic memory injection before LLM calls
- Automatic conversation storage after LLM calls
- Works with any LiteLLM-supported provider
- Multi-user support via separate bank_ids
- Per-call overrides via memoranexus_* kwargs
- Session grouping for conversation threading
- Direct recall API for manual memory queries
- Native client wrappers for OpenAI and Anthropic
- STRICT ERROR HANDLING: Raises MemoraNexusError on any memory operation failure

Error Handling:
    Unlike LiteLLM's callback system which silently swallows exceptions, this
    integration uses STRICT error handling. If memory injection fails (when
    inject_memories=True) or storage fails (when store_conversations=True),
    a MemoraNexusError will be raised and propagate to your code.

API Structure:
    1. configure() - All settings in one place
       - Connection: memoranexus_api_url, api_key
       - Bank setup: mission, bank_name
       - Behavior: verbose, sync_storage, excluded_models
       - Per-call defaults: bank_id, session_id, budget, etc.

    2. set_defaults() - Update per-call defaults after initial configuration
       - bank_id, session_id, budget, fact_types, etc.

    3. Per-call kwargs (memoranexus_* prefix) - Override any default per-call
       - memoranexus_bank_id, memoranexus_session_id, memoranexus_budget, etc.

Basic usage:
    >>> import memoranexus_litellm
    >>> from memoranexus_litellm import MemoraNexusError
    >>>
    >>> # Configure everything in one call
    >>> memoranexus_litellm.configure(
    ...     memoranexus_api_url="http://localhost:8888",
    ...     bank_id="user-123",
    ...     mission="Remember customer preferences and past interactions.",
    ...     verbose=True,
    ... )
    >>>
    >>> # Enable memory integration
    >>> memoranexus_litellm.enable()
    >>>
    >>> # Use litellm.completion() or memoranexus_litellm.completion() - both work
    >>> try:
    ...     response = memoranexus_litellm.completion(
    ...         model="gpt-4",
    ...         messages=[{"role": "user", "content": "What did we discuss?"}]
    ...     )
    ... except MemoraNexusError as e:
    ...     print(f"Memory operation failed: {e}")
    >>>
    >>> # Override per-call:
    >>> response = memoranexus_litellm.completion(
    ...     model="gpt-4",
    ...     messages=[...],
    ...     memoranexus_bank_id="different-bank",  # Override default bank_id
    ...     memoranexus_session_id="conv-123",     # Set session for this call
    ... )

Direct recall API:
    >>> from memoranexus_litellm import configure, set_defaults, recall
    >>> configure(memoranexus_api_url="http://localhost:8888")
    >>> set_defaults(bank_id="my-agent")
    >>>
    >>> # Query memories directly
    >>> memories = recall("what projects am I working on?")
    >>> for m in memories:
    ...     print(f"- [{m.fact_type}] {m.text}")

Native client wrappers:
    >>> from openai import OpenAI
    >>> from memoranexus_litellm import wrap_openai
    >>>
    >>> client = OpenAI()
    >>> wrapped = wrap_openai(client, bank_id="user-123")
    >>>
    >>> response = wrapped.chat.completions.create(
    ...     model="gpt-4",
    ...     messages=[{"role": "user", "content": "Hello!"}]
    ... )

Works with any LiteLLM-supported provider:
    >>> # OpenAI
    >>> memoranexus_litellm.completion(model="gpt-4", messages=[...])
    >>>
    >>> # Anthropic
    >>> memoranexus_litellm.completion(model="claude-3-opus-20240229", messages=[...])
    >>>
    >>> # Groq
    >>> memoranexus_litellm.completion(model="groq/llama-3.1-70b-versatile", messages=[...])
"""

import asyncio
import copy
import logging
import threading
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from contextvars import ContextVar, copy_context
from dataclasses import dataclass, fields
from typing import List, Optional

import litellm

from ._async import close_loop, ensure_loop, run_in_worker, run_sync
from .callbacks import (
    MemoraNexusCallback,
    MemoraNexusError,
    cleanup_callback,
    get_callback,
)
from .config import (
    USER_AGENT,
    MemoraNexusCallSettings,
    MemoraNexusConfig,
    MemoraNexusDefaults,
    MemoryInjectionMode,
    _begin_config_scope,
    _end_config_scope,
    _is_config_scoped,
    _merge_call_settings,
    configure,
    get_config,
    get_defaults,
    is_configured,
    reset_config,
    set_bank_mission,
    set_defaults,
)
from .wrappers import (
    MemoraNexusAnthropic,
    MemoraNexusOpenAI,
    RecallDebugInfo,
    RecallResponse,
    RecallResult,
    ReflectDebugInfo,
    ReflectResult,
    RetainDebugInfo,
    RetainResult,
    _close_client,
    _get_client,
    arecall,
    areflect,
    aretain,
    get_pending_retain_errors,
    recall,
    reflect,
    retain,
    wrap_anthropic,
    wrap_openai,
)

__version__ = "0.1.0"

# Track whether we've registered with LiteLLM
_enabled = False
_enabled_lock = threading.Lock()

# Store original functions for restoration
_original_completion = None
_original_acompletion = None
_memory_call_active = ContextVar("memoranexus_memory_call_active", default=False)
_scope_lock = threading.RLock()
_scope_count = 0
_scope_started_hook = False


def _worker_call(func, *args, **kwargs):
    """Run an SDK operation on a worker and close its thread-owned loop."""
    try:
        return func(*args, **kwargs)
    finally:
        close_loop()


def _sync_call(func, *args, **kwargs):
    """Keep the synchronous SDK away from an already-running event loop."""
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return func(*args, **kwargs)
    with ThreadPoolExecutor(max_workers=1) as executor:
        return executor.submit(copy_context().run, _worker_call, func, *args, **kwargs).result()


@dataclass
class InjectionDebugInfo:
    """Debug information from a memory injection operation.

    This is populated when verbose=True in the config and can be retrieved
    via get_last_injection_debug() after a completion() call.

    Attributes:
        mode: The injection mode used ("reflect" or "recall")
        query: The user query used for memory lookup
        bank_id: The bank ID used
        memory_context: The formatted memory context that was injected
        reflect_text: The raw reflect text (when mode="reflect")
        reflect_facts: The facts used to generate the reflect response (when reflect_include_facts=True)
        recall_results: The raw recall results (when mode="recall")
        results_count: Number of memories/results found
        injected: Whether memories were actually injected into the prompt
        error: Error message if injection failed (None on success)
    """

    mode: str  # "reflect" or "recall"
    query: str
    bank_id: str
    memory_context: str  # The formatted context that was injected
    reflect_text: Optional[str] = None  # Raw reflect response text
    reflect_facts: Optional[List[dict]] = None  # Facts used by reflect (when reflect_include_facts=True)
    recall_results: Optional[List[dict]] = None  # Raw recall results
    results_count: int = 0
    injected: bool = False
    error: Optional[str] = None  # Error message if injection failed


# Store the last injection debug info (populated when verbose=True)
_injection_debug = ContextVar("memoranexus_injection_debug", default=None)


def _debug_owner():
    try:
        task = asyncio.current_task()
    except RuntimeError:
        task = None
    return threading.get_ident(), task


def _begin_debug():
    slot = (_debug_owner(), [None])
    _injection_debug.set(slot)
    return slot[1]


def get_last_injection_debug() -> Optional[InjectionDebugInfo]:
    """Get debug info from the last memory injection operation.

    When verbose=True in the config, this returns information about
    what memories were injected into the last completion() call.

    Returns:
        InjectionDebugInfo if verbose mode captured injection info, None otherwise

    Example:
        >>> from memoranexus_litellm import configure, enable, completion, get_last_injection_debug
        >>> configure(bank_id="my-agent", verbose=True, use_reflect=True)
        >>> enable()
        >>> response = completion(model="gpt-4o-mini", messages=[...])
        >>> debug = get_last_injection_debug()
        >>> if debug:
        ...     print(f"Injected {debug.results_count} memories via {debug.mode}")
        ...     print(f"Reflect text: {debug.reflect_text}")
    """
    slot = _injection_debug.get()
    return slot[1][0] if slot and slot[0] == _debug_owner() else None


def clear_injection_debug() -> None:
    """Clear the stored injection debug info."""
    _injection_debug.set(None)


def _inject_memories(
    messages: List[dict],
    custom_query: Optional[str] = None,
    custom_reflect_context: Optional[str] = None,
    bank_id_override: Optional[str] = None,
    _config_snapshot: Optional[MemoraNexusConfig] = None,
) -> List[dict]:
    """Inject memories into messages list.

    Returns the modified messages list with memories injected into the system message.
    Uses reflect API when defaults.use_reflect=True, otherwise uses recall API.

    When verbose=True in config, stores debug info retrievable via get_last_injection_debug().

    Args:
        messages: List of message dicts to inject memories into
        custom_query: Optional custom query to use for memory lookup instead of user message
        custom_reflect_context: Optional context to pass to reflect API (overrides defaults.reflect_context)
        bank_id_override: Optional bank_id that overrides the default for this call
    """
    import logging

    # Clear previous debug info
    slot = _injection_debug.get()
    debug_slot = slot[1] if slot else _begin_debug()
    debug_slot[0] = None

    config = _config_snapshot if _config_snapshot is not None else get_config()
    defaults = config.default_settings if config else None

    if not config or not config.inject_memories:
        return messages

    if not bank_id_override and (not defaults or not defaults.bank_id):
        raise MemoraNexusError(
            "No bank_id configured. Either call set_defaults(bank_id=...) "
            "or pass memoranexus_bank_id=... to the completion call."
        )

    if not messages:
        return messages

    # Resolve query: custom_query arg > defaults.query > last user message
    if custom_query:
        user_query = custom_query
    elif defaults and defaults.query:
        user_query = defaults.query
    else:
        user_query = None
        for msg in reversed(messages):
            if msg.get("role") == "user":
                content = msg.get("content")
                if isinstance(content, str):
                    user_query = content
                    break
                elif isinstance(content, list):
                    text_parts = [
                        item.get("text", "")
                        for item in content
                        if isinstance(item, dict) and item.get("type") == "text"
                    ]
                    if text_parts:
                        user_query = " ".join(text_parts)
                        break
        if not user_query:
            return messages

    # Use bank_id_override if provided, otherwise fall back to defaults
    bank_id = bank_id_override or (defaults.bank_id if defaults else None)

    # Track debug info
    mode = "reflect" if defaults.use_reflect else "recall"
    reflect_text = None
    reflect_facts = None
    recall_results = None
    results_count = 0
    memory_context = ""

    # Create fresh client for this operation (closed in finally block).
    # Thread api_key explicitly — the hosted backend rejects un-keyed
    # recall/reflect with 401 even when the retain path of the same package
    # authenticates fine.
    client = None
    try:
        client = _get_client(config.memoranexus_api_url, config.api_key)

        # Use reflect API if use_reflect is enabled
        if defaults.use_reflect:
            # Build common reflect parameters
            reflect_kwargs = {
                "query": user_query,
                "budget": defaults.budget or "mid",
            }
            # Add context if provided (shapes reasoning but not retrieval)
            # Per-call context overrides default context
            if custom_reflect_context:
                reflect_kwargs["context"] = custom_reflect_context
            elif defaults.reflect_context:
                reflect_kwargs["context"] = defaults.reflect_context
            # Add response_schema for structured output
            if defaults.reflect_response_schema:
                reflect_kwargs["response_schema"] = defaults.reflect_response_schema
            # Add tags filtering
            if defaults.recall_tags:
                reflect_kwargs["tags"] = defaults.recall_tags
                reflect_kwargs["tags_match"] = defaults.recall_tags_match

            # If reflect_include_facts is enabled, use the API directly to include facts
            if defaults.reflect_include_facts:
                from memoranexus_client_api.models import (
                    reflect_include_options,
                    reflect_request,
                )

                request_obj = reflect_request.ReflectRequest(
                    include=reflect_include_options.ReflectIncludeOptions(facts={}),
                    **reflect_kwargs,
                )
                result = run_sync(client._api.reflect(bank_id, request_obj))
                # Extract facts from based_on
                if hasattr(result, "based_on") and result.based_on:
                    reflect_facts = [
                        {
                            "text": f.text if hasattr(f, "text") else str(f),
                            "type": getattr(f, "type", None),
                            "context": getattr(f, "context", None),
                        }
                        for f in result.based_on
                    ]
            else:
                result = client.reflect(
                    bank_id=bank_id,
                    **reflect_kwargs,
                )
            reflect_text = result.text if hasattr(result, "text") else str(result)

            if not reflect_text:
                # Store debug info for empty result
                if config.verbose:
                    debug_slot[0] = InjectionDebugInfo(
                        mode=mode,
                        query=user_query,
                        bank_id=bank_id,
                        memory_context="",
                        reflect_text="",
                        reflect_facts=reflect_facts,
                        results_count=0,
                        injected=False,
                    )
                return messages

            results_count = 1  # reflect returns a single synthesized response
            memory_context = f"# Relevant Context from Memory\n{reflect_text}"
        else:
            # Use recall API (original behavior)
            recall_kwargs = {
                "bank_id": bank_id,
                "query": user_query,
                "budget": defaults.budget or "mid",
                "max_tokens": defaults.max_memory_tokens or 4096,
                "types": defaults.fact_types,
            }
            if defaults.recall_tags:
                recall_kwargs["tags"] = defaults.recall_tags
                recall_kwargs["tags_match"] = defaults.recall_tags_match
            result = client.recall(**recall_kwargs)
            # client.recall() returns a list directly, not an object with .results
            if isinstance(result, list):
                results = result
            elif hasattr(result, "results"):
                results = result.results
            else:
                results = []
            # Convert to dicts for debug info
            recall_results = [
                {
                    "text": r.text if hasattr(r, "text") else str(r),
                    "type": getattr(r, "type", "world"),
                }
                for r in results
            ]

            if not results:
                # Store debug info for empty result
                if config.verbose:
                    debug_slot[0] = InjectionDebugInfo(
                        mode=mode,
                        query=user_query,
                        bank_id=bank_id,
                        memory_context="",
                        recall_results=[],
                        results_count=0,
                        injected=False,
                    )
                return messages

            # Format memories (apply limit if set, otherwise use all)
            results_to_use = results[: defaults.max_memories] if defaults.max_memories else results
            memory_lines = []
            for i, r in enumerate(results_to_use, 1):
                text = r.text if hasattr(r, "text") else str(r)
                fact_type = getattr(r, "type", "world")
                if text:
                    type_label = fact_type.upper() if fact_type else "MEMORY"
                    memory_lines.append(f"{i}. [{type_label}] {text}")

            if not memory_lines:
                if config.verbose:
                    debug_slot[0] = InjectionDebugInfo(
                        mode=mode,
                        query=user_query,
                        bank_id=bank_id,
                        memory_context="",
                        recall_results=recall_results,
                        results_count=0,
                        injected=False,
                    )
                return messages

            results_count = len(memory_lines)
            memory_context = (
                "# Relevant Memories\n"
                "The following information from memory may be relevant:\n\n" + "\n".join(memory_lines)
            )

        # Inject into messages based on injection_mode
        updated_messages = list(messages)
        injection_mode = defaults.injection_mode if defaults else MemoryInjectionMode.SYSTEM_MESSAGE

        if injection_mode == MemoryInjectionMode.PREPEND_USER:
            # Prepend memory context to the last user message
            for i in range(len(updated_messages) - 1, -1, -1):
                if updated_messages[i].get("role") == "user":
                    existing_content = updated_messages[i].get("content", "")
                    if isinstance(existing_content, str):
                        updated_messages[i] = {
                            **updated_messages[i],
                            "content": f"{memory_context}\n\n{existing_content}",
                        }
                    elif isinstance(existing_content, list):
                        updated_messages[i] = {
                            **updated_messages[i],
                            "content": [{"type": "text", "text": memory_context}] + existing_content,
                        }
                    break
        else:
            # SYSTEM_MESSAGE mode (default): add to/create system message
            found_system = False
            for i, msg in enumerate(updated_messages):
                if msg.get("role") == "system":
                    existing_content = msg.get("content", "")
                    updated_messages[i] = {
                        **msg,
                        "content": (
                            existing_content + [{"type": "text", "text": memory_context}]
                            if isinstance(existing_content, list)
                            else f"{existing_content}\n\n{memory_context}"
                        ),
                    }
                    found_system = True
                    break

            if not found_system:
                updated_messages.insert(0, {"role": "system", "content": memory_context})

        # Store debug info when verbose
        if config.verbose:
            debug_slot[0] = InjectionDebugInfo(
                mode=mode,
                query=user_query,
                bank_id=bank_id,
                memory_context=memory_context,
                reflect_text=reflect_text,
                reflect_facts=reflect_facts,
                recall_results=recall_results,
                results_count=results_count,
                injected=True,
            )
            logger = logging.getLogger("memoranexus_litellm")
            logger.info(f"Injected memories using {mode} into prompt")

        return updated_messages

    except ImportError as e:
        if config and config.verbose:
            logging.getLogger("memoranexus_litellm").warning(
                f"memoranexus_client not installed: {e}. Install with: pip install memoranexus-sdk"
            )
            debug_slot[0] = InjectionDebugInfo(
                mode="reflect" if (defaults and defaults.use_reflect) else "recall",
                query=user_query or "",
                bank_id=(defaults.bank_id if defaults else "") or "",
                memory_context="",
                results_count=0,
                injected=False,
                error=f"memoranexus_client not installed: {e}",
            )
        raise MemoraNexusError(f"Memory SDK is unavailable: {e}") from e
    except Exception as e:
        # Always set debug info on error when verbose mode is on
        if config and config.verbose:
            logging.getLogger("memoranexus_litellm").warning(f"Failed to inject memories: {e}")
            debug_slot[0] = InjectionDebugInfo(
                mode="reflect" if (defaults and defaults.use_reflect) else "recall",
                query=user_query or "",
                bank_id=(defaults.bank_id if defaults else "") or "",
                memory_context="",
                results_count=0,
                injected=False,
                error=str(e),
            )
        raise MemoraNexusError(f"Memory injection failed: {e}") from e
    finally:
        # Always close the client to avoid "Unclosed client session" warnings
        if client is not None:
            try:
                client.close()
            except Exception:
                pass


def _is_model_excluded(model: Optional[str], config) -> bool:
    """Return True if the model matches any configured excluded_models glob."""
    if not model or not config or not config.excluded_models:
        return False
    import fnmatch as _fnmatch

    model_lower = model.lower()
    for pattern in config.excluded_models:
        if _fnmatch.fnmatch(model_lower, pattern.lower()):
            return True
    return False


def _prepare_completion(args, kwargs):
    """Freeze connection and defaults before any model or memory operation."""
    config = copy.deepcopy(get_config())
    valid = {f"memoranexus_{field.name}" for field in fields(MemoraNexusCallSettings)}
    overrides = {key: kwargs.pop(key) for key in list(kwargs) if key in valid}
    unknown = [key for key in kwargs if key.startswith("memoranexus_")]
    if unknown:
        raise MemoraNexusError(f"Unknown MemoraNexus option(s): {', '.join(unknown)}")
    if config and overrides:
        config.default_settings = _merge_call_settings(config.default_settings, overrides)
    elif overrides:
        raise MemoraNexusError("MemoraNexus is not configured; call configure() first.")
    if "memoranexus_bank_id" in overrides and not overrides["memoranexus_bank_id"]:
        raise MemoraNexusError("memoranexus_bank_id must not be empty.")
    custom_query = overrides.get("memoranexus_query")
    custom_reflect_context = overrides.get("memoranexus_reflect_context")
    bank_id = overrides.get("memoranexus_bank_id")
    messages = kwargs.get("messages") if "messages" in kwargs else (args[1] if len(args) > 1 else None)
    model = kwargs.get("model") if "model" in kwargs else (args[0] if args else None)
    if config and (config.inject_memories or config.store_conversations) and kwargs.get("model_list"):
        raise MemoraNexusError(
            "LiteLLM model_list is not supported with automatic memory; use a single model or fallbacks."
        )
    return config, custom_query, custom_reflect_context, bank_id, messages, model


def _replace_messages(args, kwargs, messages):
    if len(args) > 1:
        args = (*args[:1], messages, *args[2:])
    else:
        kwargs["messages"] = messages
    return args


def _invoke_completion(original, *args, **kwargs):
    if _memory_call_active.get():
        return original(*args, **kwargs)
    _begin_debug()
    config, query, context, bank, messages, model = _prepare_completion(args, kwargs)
    if _is_model_excluded(model, config):
        return original(*args, **kwargs)
    if config and config.inject_memories and messages:
        injected = _sync_call(
            _inject_memories,
            messages,
            custom_query=query,
            custom_reflect_context=context,
            bank_id_override=bank,
            _config_snapshot=config,
        )
        args = _replace_messages(args, kwargs, injected)
    token = _memory_call_active.set(True)
    try:
        response = original(*args, **kwargs)
    finally:
        _memory_call_active.reset(token)
    if config and config.store_conversations and messages:
        if _is_streaming_response(response):
            return _LiteLLMStreamWrapper(response, messages, model or "unknown", bank, config)
        _sync_call(_store_conversation, messages, response, model or "unknown", bank, config)
    return response


async def _invoke_acompletion(original, *args, **kwargs):
    if _memory_call_active.get():
        return await original(*args, **kwargs)
    _begin_debug()
    config, query, context, bank, messages, model = _prepare_completion(args, kwargs)
    if _is_model_excluded(model, config):
        return await original(*args, **kwargs)
    if config and config.inject_memories and messages:
        injected = await run_in_worker(
            _inject_memories,
            messages,
            custom_query=query,
            custom_reflect_context=context,
            bank_id_override=bank,
            _config_snapshot=config,
        )
        args = _replace_messages(args, kwargs, injected)
    token = _memory_call_active.set(True)
    try:
        response = await original(*args, **kwargs)
    finally:
        _memory_call_active.reset(token)
    if config and config.store_conversations and messages:
        if _is_streaming_response(response):
            return _LiteLLMAsyncStreamWrapper(response, messages, model or "unknown", bank, config)
        await run_in_worker(_store_conversation, messages, response, model or "unknown", bank, config)
    return response


def _wrapped_completion(*args, **kwargs):
    if _scope_started_hook and not _is_config_scoped():
        return _original_completion(*args, **kwargs)
    return _invoke_completion(_original_completion, *args, **kwargs)


async def _wrapped_acompletion(*args, **kwargs):
    if _scope_started_hook and not _is_config_scoped():
        return await _original_acompletion(*args, **kwargs)
    return await _invoke_acompletion(_original_acompletion, *args, **kwargs)


def _check_direct_callback():
    wrapper_active = _enabled and (not _scope_started_hook or _is_config_scoped())
    if not wrapper_active and any(
        isinstance(cb, MemoraNexusCallback) for cb in (getattr(litellm, "callbacks", []) or [])
    ):
        raise MemoraNexusError("Use either the direct MemoraNexus wrapper or MemoraNexusCallback, not both.")


def enable(*, _from_scope: bool = False) -> None:
    """Enable MemoraNexus memory integration with LiteLLM.

    This monkeypatches litellm.completion and litellm.acompletion to:
    1. Inject relevant memories into prompts before LLM calls
    2. Store conversations to MemoraNexus after successful LLM calls

    STRICT ERROR HANDLING: Unlike LiteLLM's callback system which swallows
    exceptions, this integration raises MemoraNexusError on any failure. If
    memory injection fails (when inject_memories=True) or storage fails
    (when store_conversations=True), the error will propagate to your code.

    NOTE: enable() and MemoraNexusCallback are mutually exclusive injection paths.
    Do not register MemoraNexusCallback in litellm.callbacks while enable() is
    active — memories will be injected twice (once by the monkeypatch, once by
    the callback running inside the original litellm.completion).

    Must be called after configure() and set_defaults(bank_id=...).

    Example:
        >>> from memoranexus_litellm import configure, set_defaults, enable, MemoraNexusError
        >>> import litellm
        >>>
        >>> configure()
        >>> set_defaults(bank_id="my-agent")
        >>> enable()
        >>>
        >>> # Now litellm.completion() has memory integration
        >>> try:
        ...     response = litellm.completion(
        ...         model="gpt-4",
        ...         messages=[{"role": "user", "content": "Hello!"}]
        ...     )
        ... except MemoraNexusError as e:
        ...     print(f"Memory operation failed: {e}")

    Raises:
        RuntimeError: If configure() or set_defaults() hasn't been called
    """
    global _enabled, _original_completion, _original_acompletion, _scope_started_hook

    if not _from_scope:
        with _scope_lock:
            if _scope_count and _scope_started_hook:
                if _is_config_scoped():
                    raise RuntimeError("Cannot permanently enable from inside a temporary memory context.")
                config = get_config()
                if not config or not config.bank_id:
                    raise RuntimeError("Configure a global bank before enabling outside the temporary context.")
                _scope_started_hook = False

    with _enabled_lock:
        if _enabled:
            return  # Already enabled

        config = get_config()
        defaults = get_defaults()

        if not config:
            raise RuntimeError("MemoraNexus not configured. Call configure() before enable().")

        if not defaults or not defaults.bank_id:
            raise RuntimeError("MemoraNexus bank_id not set. Call set_defaults(bank_id=...) before enable().")

        # Own this thread's event loop now, before the first patched
        # completion drives the client, so the client's internal
        # get_event_loop() reuses our managed loop instead of auto-creating one.
        ensure_loop()

        # Guard against the double-injection footgun: if any MemoraNexusCallback
        # is already registered in litellm.callbacks, the request would flow
        # through both the monkeypatch AND the callback, injecting memories
        # twice.  Warn loudly so the user fixes their setup.
        try:
            registered = [cb for cb in (getattr(litellm, "callbacks", []) or []) if isinstance(cb, MemoraNexusCallback)]
            if registered:
                import warnings as _warnings

                _warnings.warn(
                    "enable() detected an existing MemoraNexusCallback in "
                    "litellm.callbacks. enable() and MemoraNexusCallback are "
                    "mutually exclusive — memories will be injected twice. "
                    "Remove the callback from litellm.callbacks before "
                    "calling enable().",
                    RuntimeWarning,
                    stacklevel=2,
                )
        except Exception:
            pass

        # Store original functions and monkeypatch for memory injection + storage
        _original_completion = litellm.completion
        _original_acompletion = litellm.acompletion
        litellm.completion = _wrapped_completion
        litellm.acompletion = _wrapped_acompletion

        _enabled = True

    if get_config() and get_config().verbose:
        defaults = get_defaults()
        print(f"MemoraNexus memory enabled for bank: {defaults.bank_id if defaults else 'unknown'}")


def disable() -> None:
    """Disable MemoraNexus memory integration with LiteLLM.

    This restores the original LiteLLM functions, stopping memory injection
    and conversation storage. Also closes any cached HTTP connections.

    Example:
        >>> from memoranexus_litellm import disable
        >>> disable()  # Stop memory integration
    """
    global _enabled, _original_completion, _original_acompletion

    with _scope_lock:
        if _scope_count:
            raise RuntimeError("Cannot disable MemoraNexus while memory contexts are active.")
        _disable_unscoped()


def _disable_unscoped() -> None:
    global _enabled, _original_completion, _original_acompletion
    with _enabled_lock:
        if not _enabled:
            return  # Already disabled

        if litellm.completion is not _wrapped_completion or litellm.acompletion is not _wrapped_acompletion:
            raise RuntimeError("LiteLLM functions changed after enable(); remove the other wrapper before disable().")

        # Restore original functions
        if _original_completion is not None:
            litellm.completion = _original_completion
            _original_completion = None
        if _original_acompletion is not None:
            litellm.acompletion = _original_acompletion
            _original_acompletion = None

        # Close cached HTTP client to avoid "Unclosed client session" warnings
        _close_client()

        _enabled = False

    config = get_config()
    if config and config.verbose:
        print("MemoraNexus memory disabled")


def is_enabled() -> bool:
    """Check if MemoraNexus memory integration is currently enabled.

    Returns:
        True if enable() has been called and not subsequently disabled
    """
    return _enabled


def cleanup() -> None:
    """Clean up all MemoraNexus resources.

    This disables the integration and closes any open connections.
    Call this when shutting down your application.

    Example:
        >>> from memoranexus_litellm import cleanup
        >>> cleanup()  # Clean up when done
    """
    disable()  # This already calls _close_client()
    cleanup_callback()
    reset_config()


# =============================================================================
# Convenience wrappers - use memoranexus_litellm.completion() directly
# =============================================================================


def _is_streaming_response(response) -> bool:
    """Check if the response is a streaming wrapper rather than a complete ModelResponse."""
    return not hasattr(response, "choices")


def _format_messages_for_storage(messages: List[dict]) -> List[str]:
    """Format conversation messages into storage items (without the response).

    Returns a list of formatted message strings.
    """
    items = []
    for msg in messages:
        role = msg.get("role", "").upper()
        content = msg.get("content", "")

        if role == "SYSTEM":
            continue
        if role == "TOOL":
            items.append(f"TOOL_RESULT: {content}")
            continue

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

        if isinstance(content, list):
            text_parts = []
            for item in content:
                if isinstance(item, dict) and item.get("type") == "text":
                    text_parts.append(item.get("text", ""))
            content = " ".join(text_parts)

        if content:
            label = "USER" if role == "USER" else "ASSISTANT"
            items.append(f"{label}: {content}")

    return items


def _stream_field(value, name, default=None):
    return value.get(name, default) if isinstance(value, dict) else getattr(value, name, default)


def _collect_stream_chunk(chunk, content, tool_calls):
    choices = _stream_field(chunk, "choices") or []
    if not choices:
        return
    delta = _stream_field(choices[0], "delta")
    if not delta:
        return
    text = _stream_field(delta, "content")
    if text:
        content.append(text)
    for fallback_index, call in enumerate(_stream_field(delta, "tool_calls") or []):
        index = _stream_field(call, "index", fallback_index)
        index = fallback_index if index is None else index
        current = tool_calls.setdefault(index, {"name": "", "arguments": ""})
        function = _stream_field(call, "function")
        if function:
            current["name"] += _stream_field(function, "name") or ""
            current["arguments"] += _stream_field(function, "arguments") or ""


def _format_stream_conversation(messages, content, tool_calls):
    assistant_output = "".join(content)
    if not assistant_output and not tool_calls:
        return ""
    items = _format_messages_for_storage(messages)
    if assistant_output:
        items.append(f"ASSISTANT: {assistant_output}")
    if tool_calls:
        calls = [f"{call['name']}({call['arguments']})" for _, call in sorted(tool_calls.items())]
        items.append(f"ASSISTANT_TOOL_CALLS: {'; '.join(calls)}")
    return "\n\n".join(items)


class _LiteLLMStreamWrapper:
    """Wraps a LiteLLM sync streaming response to collect chunks and store conversation on completion."""

    def __init__(
        self,
        stream,
        messages: List[dict],
        model: str,
        bank_id_override: Optional[str] = None,
        _config_snapshot: Optional[MemoraNexusConfig] = None,
    ):
        self._stream = stream
        self._messages = messages
        self._model = model
        self._bank_id_override = bank_id_override
        self._config_snapshot = _config_snapshot if _config_snapshot is not None else copy.deepcopy(get_config())
        self._collected_content: List[str] = []
        self._collected_tool_calls = {}
        self._finished = False

    def __iter__(self):
        return self

    def __next__(self):
        try:
            chunk = next(self._stream)
            _collect_stream_chunk(chunk, self._collected_content, self._collected_tool_calls)
            return chunk
        except StopIteration:
            self._store_if_needed()
            raise

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        try:
            self._store_if_needed()
        except BaseException:
            if hasattr(self._stream, "__exit__"):
                try:
                    self._stream.__exit__(exc_type, exc_val, exc_tb)
                except Exception:
                    logging.getLogger(__name__).exception("Failed to close stream after storage error")
            raise
        if hasattr(self._stream, "__exit__"):
            return self._stream.__exit__(exc_type, exc_val, exc_tb)

    def _store_if_needed(self):
        if self._finished:
            return
        self._finished = True
        conversation_text = _format_stream_conversation(
            self._messages, self._collected_content, self._collected_tool_calls
        )
        if conversation_text:
            _sync_call(
                _store_conversation_from_text,
                conversation_text,
                self._model,
                bank_id_override=self._bank_id_override,
                _config_snapshot=self._config_snapshot,
            )

    def close(self):
        try:
            self._store_if_needed()
        except BaseException:
            if hasattr(self._stream, "close"):
                try:
                    self._stream.close()
                except Exception:
                    logging.getLogger(__name__).exception("Failed to close stream after storage error")
            raise
        if hasattr(self._stream, "close"):
            self._stream.close()

    def __getattr__(self, name: str):
        return getattr(self._stream, name)


class _LiteLLMAsyncStreamWrapper:
    """Wraps a LiteLLM async streaming response to collect chunks and store conversation on completion."""

    def __init__(
        self,
        stream,
        messages: List[dict],
        model: str,
        bank_id_override: Optional[str] = None,
        _config_snapshot: Optional[MemoraNexusConfig] = None,
    ):
        self._stream = stream
        self._messages = messages
        self._model = model
        self._bank_id_override = bank_id_override
        self._config_snapshot = _config_snapshot if _config_snapshot is not None else copy.deepcopy(get_config())
        self._collected_content: List[str] = []
        self._collected_tool_calls = {}
        self._finished = False

    def __aiter__(self):
        return self

    async def __anext__(self):
        try:
            chunk = await self._stream.__anext__()
            _collect_stream_chunk(chunk, self._collected_content, self._collected_tool_calls)
            return chunk
        except StopAsyncIteration:
            await self._store_if_needed()
            raise

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        try:
            await self._store_if_needed()
        except BaseException:
            if hasattr(self._stream, "__aexit__"):
                try:
                    await self._stream.__aexit__(exc_type, exc_val, exc_tb)
                except Exception:
                    logging.getLogger(__name__).exception("Failed to close async stream after storage error")
            raise
        if hasattr(self._stream, "__aexit__"):
            return await self._stream.__aexit__(exc_type, exc_val, exc_tb)

    async def _store_if_needed(self):
        if self._finished:
            return
        self._finished = True
        conversation_text = _format_stream_conversation(
            self._messages, self._collected_content, self._collected_tool_calls
        )
        if conversation_text:
            await run_in_worker(
                _store_conversation_from_text,
                conversation_text,
                self._model,
                bank_id_override=self._bank_id_override,
                _config_snapshot=self._config_snapshot,
            )

    async def aclose(self):
        try:
            await self._store_if_needed()
        except BaseException:
            if hasattr(self._stream, "aclose"):
                try:
                    await self._stream.aclose()
                except Exception:
                    logging.getLogger(__name__).exception("Failed to close async stream after storage error")
            raise
        if hasattr(self._stream, "aclose"):
            await self._stream.aclose()

    def __getattr__(self, name: str):
        return getattr(self._stream, name)


def _format_conversation_for_storage(
    messages: List[dict],
    response,
) -> str:
    """Format conversation messages and response for storage to MemoraNexus.

    Returns the formatted conversation text, or empty string for streaming responses.
    """
    # Streaming responses (CustomStreamWrapper) don't have .choices — skip storage.
    # Streaming is handled by _LiteLLMStreamWrapper/_LiteLLMAsyncStreamWrapper instead.
    if _is_streaming_response(response):
        return ""

    items = _format_messages_for_storage(messages)

    # Add the response
    if response.choices and len(response.choices) > 0:
        choice = response.choices[0]
        if hasattr(choice, "message") and choice.message:
            assistant_content = choice.message.content or ""
            assistant_tool_calls = []
            if hasattr(choice.message, "tool_calls") and choice.message.tool_calls:
                for tc in choice.message.tool_calls:
                    if hasattr(tc, "function"):
                        assistant_tool_calls.append(f"{tc.function.name}({tc.function.arguments})")

            if assistant_content:
                items.append(f"ASSISTANT: {assistant_content}")
            if assistant_tool_calls:
                items.append(f"ASSISTANT_TOOL_CALLS: {'; '.join(assistant_tool_calls)}")

    return "\n\n".join(items)


_storage_logger = logging.getLogger("memoranexus_litellm.storage")

# Track storage errors from background threads - raised on next completion call
_pending_storage_errors: List[Exception] = []
_storage_error_lock = threading.Lock()


def _store_conversation_sync(
    conversation_text: str,
    bank_id: str,
    document_id: Optional[str],
    tags: Optional[List[str]],
    model: str,
    verbose: bool,
    _config_snapshot: Optional[MemoraNexusConfig] = None,
) -> None:
    """Actually store the conversation (runs in background thread).

    If document_id is set, the server appends this turn to that document. This used to
    GET the document and store the joined text with replace, which lost turns when two
    stores overlapped or the GET failed (#5378); the server-side append redoes itself on
    a race, so neither can happen.

    sync=True: this already runs in its own thread, so wait for the POST here and let
    a failure reach get_pending_storage_errors() instead of a second, unwatched thread.
    """
    global _pending_storage_errors
    try:
        retain(
            content=conversation_text,
            bank_id=bank_id,
            context=f"conversation:litellm:{model}",
            document_id=document_id,
            tags=tags,
            metadata={"source": "litellm", "model": model},
            update_mode="append" if document_id else None,
            sync=True,
            _config_snapshot=_config_snapshot,
        )
        if verbose:
            _storage_logger.info(f"Stored conversation to bank: {bank_id}")
    except Exception as e:
        _storage_logger.error(f"Failed to store conversation: {e}")
        # Store error to raise on next completion call
        with _storage_error_lock:
            _pending_storage_errors.append(MemoraNexusError(f"Background storage failed: {e}"))
    finally:
        close_loop()


def get_pending_storage_errors() -> List[Exception]:
    """Get any pending storage errors without raising them.

    Useful for checking/logging errors without interrupting flow.
    Clears the error queue after returning.

    Returns:
        List of MemoraNexusError exceptions from failed background storage operations
    """
    global _pending_storage_errors
    with _storage_error_lock:
        errors = list(_pending_storage_errors)
        _pending_storage_errors.clear()
        return errors


def _store_conversation_from_text(
    conversation_text: str,
    model: str,
    bank_id_override: Optional[str] = None,
    _config_snapshot: Optional[MemoraNexusConfig] = None,
) -> None:
    """Store pre-formatted conversation text to MemoraNexus.

    Used by stream wrappers which collect chunks and format the conversation themselves.
    Follows the same sync/async storage logic as _store_conversation.
    """
    config = _config_snapshot if _config_snapshot is not None else copy.deepcopy(get_config())
    defaults = config.default_settings if config else None

    if not config or not config.store_conversations:
        return
    effective_bank_id = bank_id_override or (defaults.bank_id if defaults else None)
    if not effective_bank_id:
        _storage_logger.warning("No bank_id configured for storage. Call set_defaults(bank_id=...).")
        return
    if not conversation_text:
        return

    if config.sync_storage:
        try:
            effective_doc_id = defaults.effective_document_id if defaults else None
            _sync_call(
                retain,
                content=conversation_text,
                bank_id=effective_bank_id,
                context=f"conversation:litellm:{model}",
                document_id=effective_doc_id,
                tags=defaults.tags if defaults else None,
                metadata={"source": "litellm", "model": model},
                update_mode="append" if effective_doc_id else None,
                sync=True,
                _config_snapshot=config,
            )
            if config.verbose:
                _storage_logger.info(f"Stored streamed conversation to bank: {effective_bank_id}")
        except Exception as e:
            raise MemoraNexusError(f"Failed to store conversation: {e}") from e
        return

    thread = threading.Thread(
        target=_store_conversation_sync,
        args=(
            conversation_text,
            effective_bank_id,
            defaults.effective_document_id if defaults else None,
            defaults.tags if defaults else None,
            model,
            config.verbose,
            config,
        ),
        daemon=True,
    )
    thread.start()


def _store_conversation(
    messages: List[dict],
    response,
    model: str,
    bank_id_override: Optional[str] = None,
    _config_snapshot: Optional[MemoraNexusConfig] = None,
) -> None:
    """Store conversation to MemoraNexus.

    By default, storage runs in a background thread for performance.
    If sync_storage=True in config, runs synchronously and raises errors.
    Use get_pending_storage_errors() to check for async storage failures.
    """
    config = _config_snapshot if _config_snapshot is not None else copy.deepcopy(get_config())
    defaults = config.default_settings if config else None

    if not config or not config.store_conversations:
        return

    effective_bank_id = bank_id_override or (defaults.bank_id if defaults else None)
    if not effective_bank_id:
        _storage_logger.warning("No bank_id configured for storage. Call set_defaults(bank_id=...).")
        return

    # Format conversation
    conversation_text = _format_conversation_for_storage(messages, response)

    if not conversation_text:
        return

    effective_doc_id = defaults.effective_document_id if defaults else None

    # Sync mode: run directly and raise errors
    if config.sync_storage:
        try:
            _sync_call(
                retain,
                content=conversation_text,
                bank_id=effective_bank_id,
                context=f"conversation:litellm:{model}",
                document_id=effective_doc_id,
                tags=defaults.tags if defaults else None,
                metadata={"source": "litellm", "model": model},
                update_mode="append" if effective_doc_id else None,
                sync=True,
                _config_snapshot=config,
            )
            if config.verbose:
                _storage_logger.info(f"Stored conversation to bank: {effective_bank_id}")
        except Exception as e:
            raise MemoraNexusError(f"Failed to store conversation: {e}") from e
        return

    # Async mode (default): run in background thread
    thread = threading.Thread(
        target=_store_conversation_sync,
        args=(
            conversation_text,
            effective_bank_id,
            effective_doc_id,
            defaults.tags if defaults else None,
            model,
            config.verbose,
            config,
        ),
        daemon=True,
    )
    thread.start()


def completion(*args, **kwargs):
    """Call LiteLLM completion with MemoraNexus memory integration.

    This wrapper handles memory injection and storage explicitly, ensuring
    that any MemoraNexus failures raise MemoraNexusError instead of failing silently.

    Args:
        *args: Positional arguments passed to litellm.completion()
        **kwargs: Keyword arguments passed to litellm.completion()
            Special memoranexus_* kwargs:
            - memoranexus_query: Custom query for memory lookup (overrides user message)

    Returns:
        LiteLLM ModelResponse object

    Raises:
        MemoraNexusError: If memory injection or storage fails

    Example:
        >>> import memoranexus_litellm
        >>>
        >>> memoranexus_litellm.configure(
        ...     memoranexus_api_url="http://localhost:8888",
        ... )
        >>> memoranexus_litellm.set_defaults(bank_id="my-agent")
        >>> memoranexus_litellm.enable()
        >>>
        >>> # Use directly - no need to import litellm separately
        >>> response = memoranexus_litellm.completion(
        ...     model="gpt-4o-mini",
        ...     messages=[{"role": "user", "content": "Hello!"}]
        ... )
        >>>
        >>> # With custom query for memory lookup
        >>> response = memoranexus_litellm.completion(
        ...     model="gpt-4o-mini",
        ...     messages=[{"role": "user", "content": "Please deliver package to Alice"}],
        ...     memoranexus_query="Where is Alice located?",  # Focused query for memory
        ... )
        >>>
        >>> # With custom reflect context (conversation history for reflect)
        >>> response = memoranexus_litellm.completion(
        ...     model="gpt-4o-mini",
        ...     messages=[...],
        ...     memoranexus_query="What should I do next?",
        ...     memoranexus_reflect_context="Step 1: Checked floor 1. Step 2: Found elevator.",
        ... )
    """
    _check_direct_callback()
    if _enabled and litellm.completion is _wrapped_completion and (not _scope_started_hook or _is_config_scoped()):
        return litellm.completion(*args, **kwargs)
    return _invoke_completion(litellm.completion, *args, **kwargs)


async def acompletion(*args, **kwargs):
    """Call LiteLLM async completion with MemoraNexus memory integration.

    This wrapper handles memory injection and storage explicitly, ensuring
    that any MemoraNexus failures raise MemoraNexusError instead of failing silently.

    Args:
        *args: Positional arguments passed to litellm.acompletion()
        **kwargs: Keyword arguments passed to litellm.acompletion()
            Special memoranexus_* kwargs:
            - memoranexus_query: Custom query for memory lookup (overrides user message)

    Returns:
        LiteLLM ModelResponse object

    Raises:
        MemoraNexusError: If memory injection or storage fails

    Example:
        >>> import memoranexus_litellm
        >>> import asyncio
        >>>
        >>> memoranexus_litellm.configure(
        ...     memoranexus_api_url="http://localhost:8888",
        ... )
        >>> memoranexus_litellm.set_defaults(bank_id="my-agent")
        >>> memoranexus_litellm.enable()
        >>>
        >>> async def main():
        ...     response = await memoranexus_litellm.acompletion(
        ...         model="gpt-4o-mini",
        ...         messages=[{"role": "user", "content": "Hello!"}]
        ...     )
        ...     return response
        >>>
        >>> asyncio.run(main())
    """
    _check_direct_callback()
    if _enabled and litellm.acompletion is _wrapped_acompletion and (not _scope_started_hook or _is_config_scoped()):
        return await litellm.acompletion(*args, **kwargs)
    return await _invoke_acompletion(litellm.acompletion, *args, **kwargs)


@contextmanager
def memoranexus_memory(
    memoranexus_api_url: Optional[str] = None,
    bank_id: Optional[str] = None,
    api_key: Optional[str] = None,
    store_conversations: bool = True,
    inject_memories: bool = True,
    injection_mode: MemoryInjectionMode = MemoryInjectionMode.SYSTEM_MESSAGE,
    max_memories: Optional[int] = None,
    max_memory_tokens: int = 4096,
    budget: str = "mid",
    fact_types: Optional[List[str]] = None,
    document_id: Optional[str] = None,
    session_id: Optional[str] = None,
    excluded_models: Optional[List[str]] = None,
    verbose: bool = False,
    include_entities: bool = True,
    trace: bool = False,
    use_reflect: bool = False,
    reflect_context: Optional[str] = None,
    tags: Optional[List[str]] = None,
    recall_tags: Optional[List[str]] = None,
    recall_tags_match: str = "any",
):
    """Context manager for temporary MemoraNexus memory integration.

    Use this to enable memory integration for a specific block of code,
    automatically cleaning up afterwards.

    Args:
        memoranexus_api_url: URL of the MemoraNexus API server
            (default: http://localhost:8888)
        bank_id: Memory bank ID for memory operations (required). For multi-user
            support, use different bank_ids per user (e.g., f"user-{user_id}")
        api_key: Optional API key for MemoraNexus authentication
        store_conversations: Whether to store conversations
        inject_memories: Whether to inject relevant memories
        injection_mode: How to inject memories
        max_memories: Maximum number of memories to inject (None = unlimited)
        max_memory_tokens: Maximum tokens for memory context
        budget: Budget for memory recall (low, mid, high)
        fact_types: List of fact types to filter (world, experience, opinion, observation)
        document_id: Document ID for grouping conversations (deprecated, use session_id)
        session_id: Session ID for grouping conversations (upsert behavior)
        excluded_models: List of model patterns to exclude
        verbose: Enable verbose logging
        include_entities: Include entity observations in recall (default True)
        trace: Enable trace info for debugging (default False)
        use_reflect: Use reflect API instead of recall (default False)
        reflect_context: Context for reflect reasoning
        tags: Tags to apply when storing conversations
        recall_tags: Tags to filter by when recalling memories
        recall_tags_match: Tag matching mode - any/all/any_strict/all_strict (default "any")

    Example:
        >>> from memoranexus_litellm import memoranexus_memory
        >>> import litellm
        >>>
        >>> with memoranexus_memory(bank_id="user-123"):
        ...     response = litellm.completion(model="gpt-4", messages=[...])
        >>> # Memory integration automatically disabled after context
        >>>
        >>> # With tag scoping
        >>> with memoranexus_memory(bank_id="user-123", tags=["session:abc"], recall_tags=["session:abc"]):
        ...     response = litellm.completion(model="gpt-4", messages=[...])
    """
    global _scope_count, _scope_started_hook
    token = _begin_config_scope()
    entered = False
    try:
        # Configure this thread/task only; other requests keep their own target.
        configure(
            memoranexus_api_url=memoranexus_api_url,
            api_key=api_key,
            store_conversations=store_conversations,
            inject_memories=inject_memories,
            injection_mode=injection_mode,
            excluded_models=excluded_models,
            verbose=verbose,
        )
        set_defaults(
            bank_id=bank_id,
            document_id=document_id,
            session_id=session_id,
            budget=budget,
            fact_types=fact_types,
            max_memories=max_memories,
            max_memory_tokens=max_memory_tokens,
            include_entities=include_entities,
            trace=trace,
            use_reflect=use_reflect,
            reflect_context=reflect_context,
            tags=tags,
            recall_tags=recall_tags,
            recall_tags_match=recall_tags_match,
        )
        with _scope_lock:
            if _scope_count == 0:
                _scope_started_hook = not is_enabled()
            if not is_enabled():
                enable(_from_scope=True)
            _scope_count += 1
            entered = True
        yield
    finally:
        try:
            if entered:
                with _scope_lock:
                    _scope_count -= 1
                    if _scope_count == 0 and _scope_started_hook:
                        _disable_unscoped()
                        _scope_started_hook = False
        finally:
            _end_config_scope(token)


__all__ = [
    # Main API
    "configure",
    "set_defaults",
    "set_bank_mission",
    "enable",
    "disable",
    "is_enabled",
    "cleanup",
    "memoranexus_memory",
    # LLM completion wrappers (convenience)
    "completion",
    "acompletion",
    # Direct memory APIs
    "recall",
    "arecall",
    "RecallResult",
    "RecallResponse",
    "RecallDebugInfo",
    "reflect",
    "areflect",
    "ReflectResult",
    "ReflectDebugInfo",
    "retain",
    "aretain",
    "RetainResult",
    "RetainDebugInfo",
    # Native client wrappers
    "wrap_openai",
    "wrap_anthropic",
    "MemoraNexusOpenAI",
    "MemoraNexusAnthropic",
    # Configuration
    "get_config",
    "get_defaults",
    "is_configured",
    "reset_config",
    "MemoraNexusConfig",
    "MemoraNexusDefaults",
    "MemoryInjectionMode",
    # Injection debug (verbose mode)
    "get_last_injection_debug",
    "clear_injection_debug",
    "InjectionDebugInfo",
    # Storage errors (async mode)
    "get_pending_storage_errors",
    "get_pending_retain_errors",
    # Callback (for advanced usage)
    "MemoraNexusCallback",
    "get_callback",
    "cleanup_callback",
    # Exceptions
    "MemoraNexusError",
]
