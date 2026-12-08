"""Regression tests for import conflict handling; no model or database is used."""

from contextlib import asynccontextmanager
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from memoranexus_api.engine import memories
from memoranexus_api.engine.memories.pg.transfer import try_reserve_import_document
from memoranexus_api.engine.retain import fact_storage, orchestrator
from memoranexus_api.engine.transfer import importer
from memoranexus_api.engine.transfer.schema import TransferDocument


@pytest.fixture
def harness(monkeypatch):
    events = []

    class Connection:
        @asynccontextmanager
        async def transaction(self):
            events.append("begin")
            try:
                yield self
            except BaseException:
                events.append("rollback")
                raise
            else:
                events.append("commit")

    conn = Connection()

    @asynccontextmanager
    async def acquire(_backend):
        yield conn

    async def reserve(*, conn, bank_id, document_id):
        events.append(("reserve", document_id))
        return document_id != "occupied"

    async def lock(*, conn, ops, fq_table, bank_id, document_id):
        events.append(("lock", document_id))

    async def track(conn, bank_id, document_id, *args, **kwargs):
        events.append(("replace", document_id))

    async def insert(conn, resolver, bank_id, contents, *args, **kwargs):
        events.append("insert")
        return [[] for _ in contents]

    store = SimpleNamespace(
        store_owned_for=lambda _bank: False,
        begin_retain=AsyncMock(return_value=object()),
        supports_atomic_import_reservation=lambda _bank: True,
        try_reserve_import_document=reserve,
        lock_document_for_write=lock,
    )
    resolver = SimpleNamespace(discard_pending_stats=lambda: None, flush_pending_stats=AsyncMock())
    phase = SimpleNamespace(
        entities=SimpleNamespace(resolved_entities=[], entity_to_unit=[], unit_to_entity_ids={}),
        semantic_ann_links=[],
    )
    monkeypatch.setattr(memories, "get_memories", lambda: store)
    monkeypatch.setattr(importer, "acquire_with_retry", acquire)
    monkeypatch.setattr(orchestrator, "_pre_resolve_phase1", AsyncMock(return_value=phase))
    monkeypatch.setattr(orchestrator, "_insert_facts_and_links", insert)
    monkeypatch.setattr(fact_storage, "handle_document_tracking", track)

    def doc(doc_id):
        return importer._PreparedDocument(
            document=TransferDocument(id=doc_id),
            target_id=doc_id,
            extracted_facts=[],
            processed_facts=[],
            retained_index_by_original=[],
            legacy_causal_relations=[],
            chunk_meta=[],
        )

    async def run(ids, mode="skip", backend_type="postgresql"):
        return await importer._import_document_batch(
            backend=SimpleNamespace(backend_type=backend_type),
            entity_resolver=resolver,
            config=SimpleNamespace(store_document_text=True),
            bank_id="synthetic-bank",
            prepared=[doc(doc_id) for doc_id in ids],
            ops=object(),
            on_conflict=mode,
        )

    return SimpleNamespace(events=events, store=store, run=run, doc=doc)


@pytest.mark.asyncio
@pytest.mark.parametrize("mode", ["skip", "new-id"])
async def test_raced_id_aborts_batch_before_any_replacement(harness, mode):
    with pytest.raises(importer.DocumentImportRefusedError, match="batch was rolled back"):
        await harness.run(["occupied", "available"], mode)
    assert harness.events == ["begin", ("reserve", "available"), ("reserve", "occupied"), "rollback"]


@pytest.mark.asyncio
async def test_replace_locks_all_ids_in_stable_order_before_first_replacement(harness):
    await harness.run(["z-id", "a-id"], "replace")
    assert harness.events == [
        "begin",
        ("lock", "a-id"),
        ("lock", "z-id"),
        ("replace", "z-id"),
        ("replace", "a-id"),
        "insert",
        "commit",
    ]


@pytest.mark.asyncio
async def test_declared_but_unimplemented_store_reservation_is_non_retryable(harness):
    async def missing_reservation(**_kwargs):
        raise NotImplementedError

    harness.store.try_reserve_import_document = missing_reservation
    with pytest.raises(importer.DocumentImportRefusedError, match="did not implement"):
        await harness.run(["fresh"])
    assert harness.events == ["begin", "rollback"]


@pytest.mark.asyncio
async def test_duplicate_targets_refused_before_batch_transaction(harness):
    with pytest.raises(importer.DocumentImportRefusedError, match="duplicate"):
        await harness.run(["same", "same"])
    assert harness.events == []


@pytest.mark.asyncio
async def test_existing_document_is_skipped_during_initial_precheck(monkeypatch):
    store = SimpleNamespace(transfer_documents_existing=AsyncMock(return_value={"existing"}))
    monkeypatch.setattr(memories, "get_memories", lambda: store)
    existing = await importer._existing_document_ids(object(), "synthetic-bank", ["existing", "new"])
    assert importer._target_id_given("existing", "existing" in existing, "skip") is None
    assert importer._target_id_given("new", "new" in existing, "skip") == "new"
    store.transfer_documents_existing.assert_awaited_once()


@pytest.mark.asyncio
@pytest.mark.parametrize("mode", ["skip", "new-id", "replace"])
async def test_store_owned_modes_keep_their_existing_write_path(harness, monkeypatch, mode):
    harness.store.store_owned_for = lambda _bank: True
    write = AsyncMock(return_value=[[]])
    monkeypatch.setattr(importer, "_write_documents_to_store", write)
    await harness.run(["existing"], mode)
    write.assert_awaited_once()
    assert harness.events == []


@pytest.mark.asyncio
async def test_store_owned_duplicate_targets_are_refused_before_writing(harness, monkeypatch):
    harness.store.store_owned_for = lambda _bank: True
    write = AsyncMock()
    monkeypatch.setattr(importer, "_write_documents_to_store", write)
    with pytest.raises(importer.DocumentImportRefusedError, match="duplicate"):
        await harness.run(["same", "same"])
    write.assert_not_awaited()
    assert harness.events == []


@pytest.mark.asyncio
@pytest.mark.parametrize(("backend_type", "capable"), [("oracle", True), ("postgresql", False)])
async def test_unverified_sql_backends_keep_existing_write_path(harness, backend_type, capable):
    harness.store.supports_atomic_import_reservation = lambda _bank: capable
    await harness.run(["occupied"], backend_type=backend_type)
    assert harness.events == ["begin", ("replace", "occupied"), "insert", "commit"]


def test_old_postgres_subclass_does_not_implicitly_claim_reservation_support():
    from memoranexus_api.engine.memories.postgres import PostgresMemories

    class ExistingExtension(PostgresMemories):
        pass

    assert PostgresMemories({}).supports_atomic_import_reservation("synthetic-bank")
    assert not ExistingExtension({}).supports_atomic_import_reservation("synthetic-bank")


def test_postgres_subclass_can_explicitly_opt_in_to_reservation_contract():
    from memoranexus_api.engine.memories.postgres import PostgresMemories

    class ExplicitExtension(PostgresMemories):
        def supports_atomic_import_reservation(self, bank_id):
            return True

    assert ExplicitExtension({}).supports_atomic_import_reservation("synthetic-bank")


@pytest.mark.asyncio
@pytest.mark.parametrize(("status", "expected"), [("INSERT 0 1", True), ("INSERT 0 0", False)])
async def test_sql_reservation_uses_affected_row_count(status, expected):
    conn = SimpleNamespace(execute=AsyncMock(return_value=status))
    assert (
        await try_reserve_import_document(conn=conn, fq_table=lambda table: table, bank_id="b", document_id="d")
        is expected
    )
    query, doc_id, bank_id = conn.execute.await_args.args
    assert "ON CONFLICT (id, bank_id) DO NOTHING" in query
    assert (doc_id, bank_id) == ("d", "b")


@pytest.mark.asyncio
async def test_unknown_reservation_status_is_not_treated_as_success():
    conn = SimpleNamespace(execute=AsyncMock(return_value="unexpected"))
    with pytest.raises(importer.DocumentImportRefusedError, match="Unexpected"):
        await try_reserve_import_document(conn=conn, fq_table=lambda table: table, bank_id="b", document_id="d")


def test_concurrent_import_refusal_is_not_automatically_retried():
    from memoranexus_api.engine.memory_engine import _is_non_retryable_task_error

    assert _is_non_retryable_task_error(importer.DocumentImportRefusedError("synthetic conflict"))
