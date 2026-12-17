"""Offline regressions for full-document preprocessing; all content is synthetic."""

import hashlib
import inspect
from types import SimpleNamespace

import pytest
from memoranexus_api.engine.memory_engine import MemoryEngine, iter_sub_batches
from memoranexus_api.engine.retain.fact_extraction import _sanitize_text
from memoranexus_api.engine.retain.orchestrator import redact_document_body
from memoranexus_api.extensions.builtin.memory_defense_regex import MemoryDefenseRegexExtension

TOKEN = "ghp_" + "Q" * 36
BODY = ("Synthetic harmless content for the large-document test. " * 180) + TOKEN
MARKER = "[REDACTED:github_token]"


def config(policy):
    return SimpleNamespace(memory_defense=policy, retain_max_attachments_per_chunk=3)


def policy(action):
    return {"enabled": True, "rules": [{"on": "sensitive_data", "action": action}]}


def split(policy_value, extension):
    # The baseline has no extension argument; exercise its real behavior too.
    extension_arg = (
        {"memory_defense_extension": extension}
        if "memory_defense_extension" in inspect.signature(iter_sub_batches).parameters
        else {}
    )
    batches = list(
        iter_sub_batches(
            [{"content": BODY, "document_id": "offline-synthetic-document"}],
            100,
            chunk_size=80,
            structured_chunk_size=None,
            config=config(policy_value),
            **extension_arg,
        )
    )
    assert len(batches) > 1
    assert all(batch.document_body is not None for batch in batches)
    assert all(batch.document_body is batches[0].document_body for batch in batches)
    return batches[0].document_body


@pytest.mark.parametrize(
    ("policy_value", "redacted"),
    [
        (None, False),
        ({"enabled": False, "rules": [{"on": "sensitive_data", "action": "redact"}]}, False),
        ({"enabled": True, "rules": []}, False),
        ({"enabled": True, "rules": [{"on": "other", "action": "redact"}]}, False),
        (policy("allow"), False),
        (policy("redact"), True),
        (policy("block"), True),
    ],
    ids=["absent", "disabled", "empty", "other-rule", "allow", "redact", "block"],
)
def test_builtin_full_document_follows_allow_without_changing_other_actions(policy_value, redacted):
    body = split(policy_value, MemoryDefenseRegexExtension({}))
    assert (MARKER in body.text) is redacted
    assert (TOKEN in body.text) is not redacted
    assert body.content_hash == hashlib.sha256((_sanitize_text(body.text) or "").encode()).hexdigest()


def test_excluded_pattern_stays_unchanged_when_redacting():
    p = {"enabled": True, "rules": [{"on": "sensitive_data", "action": "redact", "exclude": ["github_token"]}]}
    assert split(p, MemoryDefenseRegexExtension({})).text == BODY


class CustomRegexExtension(MemoryDefenseRegexExtension):
    """A custom implementation may interpret the same policy differently."""


@pytest.mark.parametrize("extension", [None, CustomRegexExtension({})], ids=["unspecified", "custom-subclass"])
def test_custom_or_unspecified_extension_keeps_previous_full_document_preprocessing(extension):
    body = split(policy("allow"), extension)
    assert MARKER in body.text
    assert TOKEN not in body.text


def test_invalid_reject_action_remains_invalid():
    with pytest.raises(ValueError, match="invalid action"):
        redact_document_body(BODY, config(policy("reject")))


@pytest.mark.parametrize(
    ("extension", "redacted"),
    [(MemoryDefenseRegexExtension({}), False), (CustomRegexExtension({}), True)],
    ids=["builtin-allow", "custom-compatibility"],
)
def test_real_retain_execution_passes_expected_body_to_stubbed_writer(monkeypatch, extension, redacted):
    """Exercise the actual engine batching path; the persistence layer is an in-memory stub."""
    import asyncio
    import time
    from unittest.mock import AsyncMock

    import memoranexus_api.engine.memories as memories
    import memoranexus_api.engine.memory_engine as engine_module
    import memoranexus_api.engine.retain.orchestrator as orchestrator

    batch_config = SimpleNamespace(retain_batch_tokens=100, retain_subbatch_concurrency=1)
    retain_config = config(policy("allow"))
    chunking = SimpleNamespace(chunk_size=80, structured_chunk_size=None, max_attachments_per_chunk=3)
    monkeypatch.setattr(engine_module, "get_config", lambda: batch_config)
    monkeypatch.setattr(memories, "get_memories", lambda: SimpleNamespace(store_owned_for=lambda bank_id: False))
    monkeypatch.setattr(orchestrator, "flush_document_bodies", AsyncMock())

    engine = object.__new__(MemoryEngine)
    engine._memory_defense = extension
    engine._resolve_retain_config = AsyncMock(return_value=retain_config)
    engine._retain_chunking_config = lambda resolved: chunking
    engine._get_backend = AsyncMock(return_value=object())
    observed_bodies = []

    async def fake_writer(**kwargs):
        observed_bodies.append(kwargs["full_document_body"])
        return SimpleNamespace(
            memory_ids=[[] for _ in kwargs["contents"]],
            usage=engine_module.TokenUsage(),
            processed_content_tokens=0,
        )

    engine._retain_batch_async_internal = fake_writer
    asyncio.run(
        engine._run_retain_execution(
            bank_id="offline-synthetic-bank",
            contents=[{"content": BODY, "document_id": "offline-synthetic-document"}],
            request_context=None,
            document_id=None,
            fact_type_override=None,
            document_tags=None,
            operation_id=None,
            strategy=None,
            outbox_callback=None,
            outbox_callback_factory=None,
            start_time=time.perf_counter(),
        )
    )
    assert len(observed_bodies) > 1
    assert all((MARKER in body) is redacted for body in observed_bodies)
    assert all((TOKEN in body) is not redacted for body in observed_bodies)


@pytest.mark.parametrize(("action", "redacted"), [("allow", False), ("redact", True)])
def test_existing_body_append_respects_builtin_rule(action, redacted):
    from memoranexus_api.engine.retain.orchestrator import append_document_body

    previous = "Previous synthetic token: " + TOKEN
    extension_arg = (
        {"memory_defense_extension": MemoryDefenseRegexExtension({})}
        if "memory_defense_extension" in inspect.signature(iter_sub_batches).parameters
        else {}
    )
    batches = list(
        iter_sub_batches(
            [{"content": BODY, "document_id": "offline-synthetic-document", "update_mode": "append"}],
            100,
            chunk_size=80,
            structured_chunk_size=None,
            config=config(policy(action)),
            append_base_text={"offline-synthetic-document": previous},
            **extension_arg,
        )
    )
    assert len(batches) > 1
    actual = batches[0].document_body
    assert actual is not None
    # Match an ordinary append: redaction screens the incoming tail and the
    # stored prefix remains byte-for-byte intact for the append guard.
    expected = append_document_body(previous, BODY.replace(TOKEN, MARKER) if redacted else BODY)
    assert actual.text == expected
    assert actual.content_hash == hashlib.sha256((_sanitize_text(expected) or "").encode()).hexdigest()
