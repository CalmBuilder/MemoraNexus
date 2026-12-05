"""Recall reranked by a real cross-encoder running in-process on ONNX Runtime (#5567).

Opt in with a local cross-encoder snapshot laid out like the Hugging Face repos
(``onnx/model.onnx`` plus the tokenizer files at the root), e.g. the
``BAAI/bge-reranker-v2-m3`` snapshot, via
MEMORANEXUS_TEST_ONNX_RERANKER_MODEL_DIR. Only the LLM and embedder are scripted
through the HTTP stub; the tokenizer, ORT session, DB and API are real, so the
ranking below is the model's, not the stub's.
"""

import os
import uuid
from collections.abc import Iterator
from contextlib import suppress
from pathlib import Path

import pytest
from memoranexus_client import MemoraNexus

from memoranexus_system_tests import start_memoranexus_server, wait_until_settled
from memoranexus_system_tests.payloads import consolidation, extracted, fact
from memoranexus_system_tests.server import MemoraNexusServer

MODEL_DIR = os.environ.get("MEMORANEXUS_TEST_ONNX_RERANKER_MODEL_DIR")
pytestmark = pytest.mark.skipif(not MODEL_DIR, reason="requires a local ONNX cross-encoder snapshot")


@pytest.fixture
def onnx_reranker_server(stub_server, tmp_path) -> Iterator[MemoraNexusServer]:
    root = Path(MODEL_DIR).resolve()
    server = start_memoranexus_server(
        stub_url=stub_server.url,
        log_path=tmp_path / "onnx-reranker-server.log",
        extra_env={
            "UV_NO_SYNC": "1",
            "MEMORANEXUS_API_RERANKER_PROVIDER": "onnx",
            "MEMORANEXUS_API_RERANKER_ONNX_MODEL_PATH": str(root / "onnx/model.onnx"),
            "MEMORANEXUS_API_RERANKER_ONNX_TOKENIZER_NAME_OR_PATH": str(root),
            # Two pairs per pass, so the three candidates span more than one batch.
            "MEMORANEXUS_API_RERANKER_ONNX_BATCH_SIZE": "2",
            "MEMORANEXUS_API_RERANKER_ONNX_THREADS": "2",
        },
    )
    try:
        yield server
    finally:
        server.stop()


async def test_recall_is_ranked_by_the_onnx_cross_encoder(onnx_reranker_server, llm):
    client = MemoraNexus(base_url=onnx_reranker_server.url)
    bank = f"systest-onnx-rerank-{uuid.uuid4().hex[:12]}"
    llm.on_step("extract_facts", contains="Berlin").returns(
        extracted(
            fact("Alice plays the cello", who="Alice", entities=["Alice", "cello"]),
            fact("Alice rides a blue bicycle", who="Alice", entities=["Alice", "bicycle"]),
            fact("Alice lives in Berlin", who="Alice", entities=["Alice", "Berlin"]),
        )
    )
    llm.on_step("consolidate").returns(consolidation())
    try:
        await client.aretain(bank_id=bank, content="Alice lives in Berlin, plays cello and cycles.")
        await wait_until_settled(client, bank)

        result = await client.arecall(bank_id=bank, query="Which city does Alice live in?", types=["world"])

        assert [r.text for r in result.results] == [
            "Alice lives in Berlin | Involving: Alice",
            "Alice rides a blue bicycle | Involving: Alice",
            "Alice plays the cello | Involving: Alice",
        ]
        rerank = [r.scores.reranker for r in result.results]
        assert all(score is not None and 0.0 < score < 1.0 for score in rerank)
        # The answer is the only relevant candidate: the model says so, the others it rejects.
        assert rerank[0] > 0.5 > max(rerank[1:])
    finally:
        with suppress(Exception):
            await client.banks.delete_bank(bank)
        await client.aclose()
