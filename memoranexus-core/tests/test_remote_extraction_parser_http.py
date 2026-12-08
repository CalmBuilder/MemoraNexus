"""Offline HTTP checks for the optional remote extraction parser."""

import json
from unittest.mock import AsyncMock, MagicMock

import pytest
from httpx import ASGITransport, AsyncClient

from memoranexus_api import config as config_module
from memoranexus_api.api.http import create_app
from memoranexus_api.config import MemoraNexusConfig
from memoranexus_api.engine.parsers import FileParserRegistry
from memoranexus_api.engine.parsers.base import FileParser


@pytest.mark.asyncio
@pytest.mark.parametrize("allowlist", [None, ["markitdown", "remote_extraction"]])
async def test_unconfigured_remote_extraction_request_fails_before_enqueue(monkeypatch, allowlist):
    monkeypatch.setenv("MEMORANEXUS_API_LLM_PROVIDER", "mock")
    config = MemoraNexusConfig.from_env()
    config.enable_file_upload_api = True
    config.file_parser_allowlist = allowlist
    monkeypatch.setattr(config_module, "get_config", lambda: config)

    memory = MagicMock()
    memory.audit_logger = None
    memory._operation_validator = None
    memory._parser_registry = FileParserRegistry()
    memory.resolve_bank_alias = AsyncMock(return_value="bank-1")
    memory.refuse_knowledge_bank = AsyncMock()
    memory.submit_async_file_retain = AsyncMock()
    app = create_app(memory, initialize_memory=False)

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            "/v1/default/banks/bank-1/files/retain",
            files={"files": ("sample.txt", b"private document", "text/plain")},
            data={"request": json.dumps({"parser": "remote_extraction"})},
        )

    assert response.status_code == 400
    for field in ("BASE_URL", "TOKEN", "ORG_ID"):
        assert f"MEMORANEXUS_API_FILE_PARSER_REMOTE_EXTRACTION_{field}" in response.json()["detail"]
    memory.submit_async_file_retain.assert_not_awaited()


def test_file_upload_http_description_discloses_remote_extraction_destination(monkeypatch):
    monkeypatch.setenv("MEMORANEXUS_API_LLM_PROVIDER", "mock")
    config = MemoraNexusConfig.from_env()
    monkeypatch.setattr(config_module, "get_config", lambda: config)
    memory = MagicMock()
    memory.audit_logger = None
    app = create_app(memory, initialize_memory=False)
    description = app.openapi()["paths"]["/v1/default/banks/{bank_id}/files/retain"]["post"]["description"]
    assert "MEMORANEXUS_API_FILE_PARSER_REMOTE_EXTRACTION_BASE_URL" in description
    assert "explicitly configured service endpoint and credentials" in description
    assert "presigned URL" in description
    assert "another host" in description


class _NamedParser(FileParser):
    def __init__(self, parser_name):
        self._parser_name = parser_name

    async def convert(self, file_data, filename):
        raise AssertionError("The HTTP test must not invoke a parser")

    def name(self):
        return self._parser_name


def _offline_app(monkeypatch, *, allowlist=None, default_chain=None, registered=("markitdown", "second")):
    monkeypatch.setenv("MEMORANEXUS_API_LLM_PROVIDER", "mock")
    config = MemoraNexusConfig.from_env()
    config.enable_file_upload_api = True
    config.file_parser_allowlist = allowlist
    config.file_parser = default_chain or ["markitdown"]
    monkeypatch.setattr(config_module, "get_config", lambda: config)

    memory = MagicMock()
    memory.audit_logger = None
    memory._operation_validator = None
    memory._parser_registry = FileParserRegistry()
    for name in registered:
        memory._parser_registry.register(_NamedParser(name))
    memory.resolve_bank_alias = AsyncMock(return_value="bank-1")
    memory.refuse_knowledge_bank = AsyncMock()
    memory.submit_async_file_retain = AsyncMock(
        return_value={"operation_ids": ["00000000-0000-0000-0000-000000000001"]}
    )
    return create_app(memory, initialize_memory=False), memory


async def _post_chain(app, source, chain):
    request_data = {}
    if source == "request":
        request_data["parser"] = chain
    elif source == "file":
        request_data["parser"] = ["markitdown"]
        request_data["files_metadata"] = [{"parser": chain}]
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        return await client.post(
            "/v1/default/banks/bank-1/files/retain",
            files={"files": ("sample.txt", b"private document", "text/plain")},
            data={"request": json.dumps(request_data)},
        )


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("source", "chain", "allowlist", "expected"),
    [
        ("request", ["remote_extraction", "markitdown"], None, ["markitdown"]),
        (
            "request",
            ["markitdown", "remote_extraction", "second", "remote_extraction"],
            ["remote_extraction", "markitdown", "second"],
            ["markitdown", "second"],
        ),
        (
            "file",
            ["second", "remote_extraction", "markitdown"],
            ["remote_extraction", "markitdown", "second"],
            ["second", "markitdown"],
        ),
        ("server", ["remote_extraction", "second", "markitdown"], None, ["second", "markitdown"]),
    ],
)
async def test_unconfigured_remote_extraction_is_removed_from_the_actual_fallback_chain(
    monkeypatch, caplog, source, chain, allowlist, expected
):
    app, memory = _offline_app(monkeypatch, allowlist=allowlist, default_chain=chain if source == "server" else None)
    response = await _post_chain(app, source, chain)
    assert response.status_code == 200
    memory.submit_async_file_retain.assert_awaited_once()
    items = memory.submit_async_file_retain.await_args.kwargs["file_items"]
    assert items[0]["parser"] == expected
    assert "Remote extraction parser is not configured; skipping it" in caplog.text


@pytest.mark.asyncio
@pytest.mark.parametrize("source", ["request", "file", "server"])
async def test_explicit_allowlist_rejects_remote_extraction_before_fallback(monkeypatch, source):
    chain = ["remote_extraction", "markitdown"]
    app, memory = _offline_app(
        monkeypatch, allowlist=["markitdown"], default_chain=chain if source == "server" else None
    )
    response = await _post_chain(app, source, chain)
    assert response.status_code == 400
    assert "Parser(s) not available" in response.json()["detail"]
    memory.submit_async_file_retain.assert_not_awaited()


@pytest.mark.asyncio
async def test_unknown_parser_is_still_rejected_with_implicit_allowlist(monkeypatch):
    app, memory = _offline_app(monkeypatch)
    response = await _post_chain(app, "request", ["remote_extraction", "unknown", "markitdown"])
    assert response.status_code == 400
    assert "unknown" in response.json()["detail"]
    memory.submit_async_file_retain.assert_not_awaited()


@pytest.mark.asyncio
async def test_explicitly_allowed_unknown_parser_keeps_its_existing_behavior(monkeypatch):
    app, memory = _offline_app(monkeypatch, allowlist=["remote_extraction", "unknown", "markitdown"])
    response = await _post_chain(app, "request", ["remote_extraction", "unknown", "markitdown"])
    assert response.status_code == 200
    assert memory.submit_async_file_retain.await_args.kwargs["file_items"][0]["parser"] == ["unknown", "markitdown"]


@pytest.mark.asyncio
async def test_missing_remote_extraction_and_only_unregistered_alternative_is_rejected(monkeypatch):
    app, memory = _offline_app(monkeypatch, allowlist=["remote_extraction", "unknown"])
    response = await _post_chain(app, "request", ["remote_extraction", "unknown"])
    assert response.status_code == 400
    assert "REMOTE_EXTRACTION_BASE_URL" in response.json()["detail"]
    memory.submit_async_file_retain.assert_not_awaited()


@pytest.mark.asyncio
async def test_registered_remote_extraction_remains_in_the_requested_chain(monkeypatch):
    app, memory = _offline_app(monkeypatch, registered=("markitdown", "remote_extraction"))
    response = await _post_chain(app, "request", ["remote_extraction", "markitdown"])
    assert response.status_code == 200
    assert memory.submit_async_file_retain.await_args.kwargs["file_items"][0]["parser"] == [
        "remote_extraction",
        "markitdown",
    ]
