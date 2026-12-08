"""Batch imports preserve document identity and the store's write contract."""

import asyncio
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest

from memoranexus_api.cancellation import OperationCancelledError
from memoranexus_api.engine import memories as memories_pkg
from memoranexus_api.engine.memories.base import MemoriesExtension, RetainDocumentPart
from memoranexus_api.engine.retain import orchestrator
from memoranexus_api.engine.transfer import importer
from memoranexus_api.engine.transfer.schema import TransferDocument, TransferFact

T0 = datetime(2026, 1, 1, tzinfo=UTC)


def _prepared(count: int) -> list:
    return [
        importer._PreparedDocument(
            document=TransferDocument(
                id=f"src-{i}",
                original_text=f"body {i}",
                created_at=T0,
                facts=[
                    TransferFact(
                        text=f"fact {i}.{k}", fact_type="world", consolidated_at=T0.replace(minute=i, second=k)
                    )
                    for k in range(2)
                ],
            ),
            target_id=f"doc-{i}",
            extracted_facts=[],
            processed_facts=[],
            retained_index_by_original=[0, 1],
            legacy_causal_relations=[],
            chunk_meta=[],
        )
        for i in range(count)
    ]


@pytest.fixture
def store(monkeypatch):
    parts: list[RetainDocumentPart] = []
    session = MagicMock(add=AsyncMock(side_effect=parts.append), commit=AsyncMock(), abort=AsyncMock())
    store = MagicMock(
        store_owned_for=MagicMock(return_value=True),
        begin_retain=AsyncMock(return_value=session),
        restore_documents_created_at=AsyncMock(),
        restore_document_created_at=AsyncMock(),
        restore_fact_lifecycle=AsyncMock(),
    )
    store.parts = parts
    store.session = session
    monkeypatch.setattr(memories_pkg, "get_memories", lambda: store)

    async def facts_part(*, session, effective_doc_id, **_kwargs):
        await session.add(
            RetainDocumentPart(
                document_id=effective_doc_id,
                document_body="body",
                content_hash="h",
                chunk_offset=0,
                chunk_texts=[],
                facts=[MagicMock(), MagicMock()],
            )
        )
        return [[f"{effective_doc_id}-u0", f"{effective_doc_id}-u1"]]

    monkeypatch.setattr(orchestrator, "_streaming_session_retain", facts_part)
    return store


async def _import(prepared, *, backend=None, outbox_callback_factory=None):
    return await importer._import_document_batch(
        backend=backend,
        entity_resolver=None,
        config=None,
        bank_id="bank",
        prepared=prepared,
        ops=None,
        outbox_callback_factory=outbox_callback_factory,
    )


async def test_batch_preserves_per_document_data_with_one_session(store):
    imported = await _import(_prepared(3))

    store.begin_retain.assert_awaited_once()
    store.session.commit.assert_awaited_once()
    store.session.abort.assert_not_awaited()
    order = [(part.document_id, bool(part.facts)) for part in store.parts]
    for i in range(3):
        assert order.index((f"doc-{i}", False)) < order.index((f"doc-{i}", True))
    assert [batch.unit_ids for batch in imported] == [[f"doc-{i}-u0", f"doc-{i}-u1"] for i in range(3)]
    store.restore_documents_created_at.assert_awaited_once()
    assert store.restore_documents_created_at.await_args.kwargs["created_at_by_document"] == {
        f"doc-{i}": T0 for i in range(3)
    }
    store.restore_fact_lifecycle.assert_awaited_once()
    rows = store.restore_fact_lifecycle.await_args.kwargs["rows"]
    assert {row.unit_id: row.consolidated_at for row in rows}["doc-2-u1"] == T0.replace(minute=2, second=1)


async def test_failure_aborts_buffered_session_and_skips_followup_writes(store, monkeypatch):
    monkeypatch.setattr(orchestrator, "_streaming_session_retain", AsyncMock(side_effect=RuntimeError("failure")))
    with pytest.raises(importer.DocumentImportRefusedError, match="partially written") as error:
        await _import(_prepared(2))
    assert isinstance(error.value.__cause__, RuntimeError)
    store.session.abort.assert_awaited_once()
    store.session.commit.assert_not_awaited()
    store.restore_documents_created_at.assert_not_awaited()
    store.restore_fact_lifecycle.assert_not_awaited()


async def test_session_open_failure_keeps_its_original_error(store):
    store.begin_retain.side_effect = ConnectionError("store unavailable")
    with pytest.raises(ConnectionError, match="store unavailable"):
        await _import(_prepared(2))
    store.session.add.assert_not_awaited()


async def test_outbox_is_queued_before_a_lifecycle_restore_failure(store, monkeypatch):
    events = []
    store.session.commit.side_effect = lambda: events.append("store commit")

    async def lifecycle(**_kwargs):
        events.append("lifecycle")
        raise RuntimeError("lifecycle failure")

    store.restore_fact_lifecycle.side_effect = lifecycle

    class Connection:
        @asynccontextmanager
        async def transaction(self):
            yield self

    @asynccontextmanager
    async def acquire(_backend):
        yield Connection()

    def outbox_factory(documents):
        assert [doc["document_id"] for doc in documents] == ["doc-0", "doc-1"]

        async def callback(_conn):
            events.append("outbox")

        return callback

    monkeypatch.setattr(importer, "acquire_with_retry", acquire)
    with pytest.raises(importer.DocumentImportRefusedError, match="partially written") as error:
        await _import(_prepared(2), backend=object(), outbox_callback_factory=outbox_factory)
    assert str(error.value.__cause__) == "lifecycle failure"
    assert events == ["store commit", "outbox", "lifecycle"]


async def test_a_flushed_partial_batch_is_not_automatically_retried(store, monkeypatch):
    """A streaming store may have written a body before abort is called."""
    from memoranexus_api.engine.memory_engine import _is_non_retryable_task_error

    flushed = []
    store.session.add.side_effect = lambda part: flushed.append(part.document_id)
    monkeypatch.setattr(orchestrator, "_streaming_session_retain", AsyncMock(side_effect=RuntimeError("failure")))
    with pytest.raises(importer.DocumentImportRefusedError) as error:
        await _import(_prepared(2))
    assert flushed == ["doc-0"]
    store.session.abort.assert_awaited_once()
    assert _is_non_retryable_task_error(error.value)


@pytest.mark.parametrize("error", [OperationCancelledError("cancelled"), asyncio.CancelledError()])
async def test_cancellation_propagates_after_aborting_the_session(store, monkeypatch, error):
    monkeypatch.setattr(orchestrator, "_streaming_session_retain", AsyncMock(side_effect=error))
    with pytest.raises(type(error)):
        await _import(_prepared(2))
    store.session.abort.assert_awaited_once()
    store.session.commit.assert_not_awaited()


class _SingleDocumentStore:
    def __init__(self):
        self.asked = []
        self.stamped = {}

    async def transfer_document_exists(self, *, backend, fq_table, bank_id, document_id):
        self.asked.append(document_id)
        return document_id == "b"

    async def restore_document_created_at(self, *, conn, fq_table, bank_id, document_id, created_at):
        self.stamped[document_id] = created_at


async def test_batch_defaults_support_existing_single_document_stores():
    old_store = _SingleDocumentStore()
    found = await MemoriesExtension.transfer_documents_existing(
        old_store, backend=None, fq_table=None, bank_id="bank", document_ids=["a", "b", "c"]
    )
    assert found == {"b"} and old_store.asked == ["a", "b", "c"]
    await MemoriesExtension.restore_documents_created_at(
        old_store, conn=None, fq_table=None, bank_id="bank", created_at_by_document={"a": T0, "c": T0}
    )
    assert old_store.stamped == {"a": T0, "c": T0}


async def test_creation_time_fallback_continues_after_an_unsupported_document():
    stamped = {}

    async def stamp(*, document_id, created_at, **_kwargs):
        if document_id == "unsupported":
            raise NotImplementedError
        stamped[document_id] = created_at

    old_store = SimpleNamespace(
        restore_documents_created_at=AsyncMock(side_effect=NotImplementedError),
        restore_document_created_at=stamp,
    )
    await importer._restore_created_at(old_store, "bank", {"unsupported": T0, "supported": T0})
    assert stamped == {"supported": T0}
