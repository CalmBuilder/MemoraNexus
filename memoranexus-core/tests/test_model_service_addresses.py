"""Independent model endpoints remain compatible with a shared inference gateway."""

import pytest

from memoranexus_api.config import MemoraNexusConfig
from memoranexus_api.engine import cross_encoder, embeddings


def test_separate_addresses_and_indexed_reranker(monkeypatch):
    values = {
        "MEMORANEXUS_API_EMBEDDINGS_PROVIDER": "memoranexus",
        "MEMORANEXUS_API_EMBEDDINGS_MEMORANEXUS_API_KEY": "embed-key",
        "MEMORANEXUS_API_EMBEDDINGS_MEMORANEXUS_BASE_URL": "https://embed.example/v1/",
        "MEMORANEXUS_API_RERANKER_PROVIDER": "memoranexus",
        "MEMORANEXUS_API_RERANKER_MEMORANEXUS_API_KEY": "rank-key",
        "MEMORANEXUS_API_RERANKER_MEMORANEXUS_BASE_URL": "https://rank.example/",
        "MEMORANEXUS_API_RERANKER_1_PROVIDER": "memoranexus",
        "MEMORANEXUS_API_RERANKER_1_MEMORANEXUS_API_KEY": "backup-key",
        "MEMORANEXUS_API_RERANKER_1_MEMORANEXUS_BASE_URL": "https://backup.example/v1",
        "MEMORANEXUS_API_QUERY_EMBEDDINGS_MEMORANEXUS_BASE_URL": "https://query.example",
    }
    for key, value in values.items():
        monkeypatch.setenv(key, value)
    config = MemoraNexusConfig.from_env()
    assert embeddings._create_embeddings(config).base_url == "https://embed.example/v1"
    assert embeddings._create_embeddings(config.query_embeddings).base_url == "https://query.example/v1"
    primary, backup = config.reranker_chain()
    assert cross_encoder.create_cross_encoder(primary).base_url == "https://rank.example/v1/rerank"
    assert cross_encoder.create_cross_encoder(backup).base_url == "https://backup.example/v1/rerank"
    assert {"embeddings_memoranexus_base_url", "reranker_memoranexus_base_url"} <= config.get_credential_fields()


def test_shared_address_remains_the_fallback(monkeypatch):
    for key, value in {
        "MEMORANEXUS_API_EMBEDDINGS_PROVIDER": "memoranexus",
        "MEMORANEXUS_API_EMBEDDINGS_MEMORANEXUS_API_KEY": "embed-key",
        "MEMORANEXUS_API_RERANKER_PROVIDER": "memoranexus",
        "MEMORANEXUS_API_RERANKER_MEMORANEXUS_API_KEY": "rank-key",
    }.items():
        monkeypatch.setenv(key, value)
    monkeypatch.setattr(embeddings, "MEMORANEXUS_INFERENCE_URL", "https://shared.example/v1/")
    monkeypatch.setattr(cross_encoder, "MEMORANEXUS_INFERENCE_URL", "https://shared.example/v1/")
    config = MemoraNexusConfig.from_env()
    assert embeddings._create_embeddings(config).base_url == "https://shared.example/v1"
    assert cross_encoder.create_cross_encoder(config.reranker_chain()[0]).base_url == "https://shared.example/v1/rerank"


def test_missing_inference_address_names_the_override(monkeypatch):
    monkeypatch.setenv("MEMORANEXUS_API_EMBEDDINGS_PROVIDER", "memoranexus")
    monkeypatch.setattr(embeddings, "MEMORANEXUS_INFERENCE_URL", "")
    with pytest.raises(ValueError, match="EMBEDDINGS_MEMORANEXUS_BASE_URL"):
        embeddings._create_embeddings(MemoraNexusConfig.from_env())
