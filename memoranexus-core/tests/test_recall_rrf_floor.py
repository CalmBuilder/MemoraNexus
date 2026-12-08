"""RRF has no meaningful reranker relevance score to filter on.

These integration tests use deterministic in-process models. Run against a
dedicated test database: the shared seeded fixture writes fixed test IDs.
"""

import hashlib
import math

import pytest

from memoranexus_api.engine.cross_encoder import MultiCrossEncoder
from memoranexus_api.engine.embeddings import Embeddings
from memoranexus_api.engine.response_models import MinScores
from memoranexus_api.extensions.operation_validator import OperationValidationError
from tests.test_recall_min_score import _ids, _recall, _StubReranker, seeded_memory  # noqa: F401


class _LocalDeterministicEmbeddings(Embeddings):
    @property
    def provider_name(self) -> str:
        return "test-deterministic"

    @property
    def dimension(self) -> int:
        return 384

    async def initialize(self) -> None:
        pass

    async def encode(self, texts: list[str]) -> list[list[float]]:
        vectors = []
        for text in texts:
            digest = hashlib.sha256(text.encode()).digest()
            values = [1.0 + digest[i % len(digest)] / 1024 for i in range(self.dimension)]
            norm = math.sqrt(sum(value * value for value in values))
            vectors.append([value / norm for value in values])
        return vectors


@pytest.fixture(scope="session")
def embeddings():
    return _LocalDeterministicEmbeddings()


@pytest.fixture(scope="session")
def cross_encoder():
    return _StubReranker("cohere")


@pytest.mark.parametrize("reranking", ["rrf", "interleave"])
async def test_reranker_floor_is_rejected_without_real_reranking(seeded_memory, reranking):
    engine, bank_id = seeded_memory
    with pytest.raises(OperationValidationError) as exc:
        await _recall(engine, bank_id, reranking=reranking, min_scores=MinScores(reranker=0.5))
    assert exc.value.status_code == 400


async def test_reranker_floor_is_rejected_for_rrf_provider(seeded_memory, monkeypatch):
    engine, bank_id = seeded_memory
    monkeypatch.setattr(engine._cross_encoder_reranker, "cross_encoder", _StubReranker("rrf"))
    with pytest.raises(OperationValidationError) as exc:
        await _recall(engine, bank_id, min_scores=MinScores(reranker=0.5))
    assert exc.value.status_code == 400


async def test_reranker_floor_is_rejected_when_bank_disables_reranking(seeded_memory):
    engine, bank_id = seeded_memory
    await engine._config_resolver.update_bank_config(bank_id, {"enable_reranking": False})
    with pytest.raises(OperationValidationError) as exc:
        await _recall(engine, bank_id, min_scores=MinScores(reranker=0.5))
    assert exc.value.status_code == 400


async def test_real_reranker_floor_still_filters(seeded_memory):
    engine, bank_id = seeded_memory
    baseline = await _recall(engine, bank_id)
    scores = [item.scores.reranker for item in baseline.results if item.scores.reranker is not None]
    assert len(scores) >= 2
    threshold = max(scores)
    floored = await _recall(engine, bank_id, min_scores=MinScores(reranker=threshold))
    assert floored.results
    assert _ids(floored) <= _ids(baseline)
    assert all(item.scores.reranker is not None and item.scores.reranker >= threshold for item in floored.results)


@pytest.mark.memory_backend_incompatible
async def test_reranker_floor_is_skipped_after_failover_to_rrf(seeded_memory, monkeypatch):
    engine, bank_id = seeded_memory
    chain = MultiCrossEncoder([_StubReranker("cohere", fail=True), _StubReranker("rrf")])
    monkeypatch.setattr(engine._cross_encoder_reranker, "cross_encoder", chain)
    baseline = await _recall(engine, bank_id)
    floored = await _recall(engine, bank_id, min_scores=MinScores(reranker=0.99))
    assert len(baseline.results) >= 2
    assert _ids(floored) == _ids(baseline)
    assert all(r.scores.reranker is None for r in floored.results)
