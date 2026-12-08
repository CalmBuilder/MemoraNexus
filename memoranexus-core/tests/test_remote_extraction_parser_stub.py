"""Unit tests for the remote extraction parser using a local stub service.

The live-API tests are in ``test_remote_extraction_parser.py`` and skip without a token.
"""

from dataclasses import dataclass, field

import pytest
from aiohttp import web

from memoranexus_api.engine.aiohttp_session import MEMORANEXUS_USER_AGENT
from memoranexus_api.engine.parsers.base import UnsupportedFileTypeError
from memoranexus_api.engine.parsers.remote_extraction import RemoteExtractionParser, create_remote_extraction_parser
from tests.aiohttp_stub import stub_server

# A pre-signed query string: its percent-escapes must reach the server untouched.
_SIGNATURE = "X-Amz-Signature=ab%2Fcd%3D%3D"


@dataclass
class _Upstream:
    extraction_statuses: list[dict]
    fail: dict[str, int] = field(default_factory=dict)  # step path suffix -> status
    uploaded: list[tuple[bytes, str | None, str | None]] = field(default_factory=list)
    polls: int = 0

    async def handler(self, request: web.Request) -> web.StreamResponse:
        path = request.path
        for suffix, status in self.fail.items():
            if path.endswith(suffix):
                return web.Response(status=status, text=f"refused at {suffix}")
        if request.method == "POST" and path.endswith("/org/org-1/files"):
            assert request.headers["Authorization"] == "Bearer tok"
            assert request.headers["User-Agent"] == MEMORANEXUS_USER_AGENT
            body = await request.json()
            assert body == {"name": "doc.pdf", "contentType": "application/pdf"}
            upload_url = f"{request.scheme}://{request.host}/presigned/upload?{_SIGNATURE}"
            return web.json_response({"fileId": "file-1", "uploadUrl": upload_url})
        if request.method == "PUT" and path == "/presigned/upload":
            assert request.raw_path.partition("?")[2] == _SIGNATURE
            self.uploaded.append(
                (await request.read(), request.headers.get("Content-Type"), request.headers.get("Authorization"))
            )
            return web.Response(status=200)
        if request.method == "POST" and path.endswith("/org/org-1/extraction"):
            assert await request.json() == {"fileId": "file-1"}
            return web.json_response({"extractionId": "ext-1"})
        if request.method == "GET" and path.endswith("/org/org-1/extraction/ext-1"):
            self.polls += 1
            statuses = self.extraction_statuses
            return web.json_response(statuses.pop(0) if len(statuses) > 1 else statuses[0])
        raise AssertionError(f"unexpected request: {request.method} {path}")


async def _convert(upstream: _Upstream, *, timeout: float = 10.0) -> str:
    async with stub_server(upstream.handler) as base_url:
        parser = RemoteExtractionParser(
            token="tok", org_id="org-1", poll_interval=0.0, timeout=timeout, base_url=f"{base_url}/v1/"
        )
        return await parser.convert(b"%PDF-bytes", "doc.pdf")


@pytest.mark.asyncio
async def test_convert_uploads_to_presigned_url_and_polls_until_ready():
    upstream = _Upstream(
        extraction_statuses=[
            {"ready": False},
            {"ready": True, "data": {"success": True, "text": "Hello from MemoraNexus"}},
        ]
    )

    assert await _convert(upstream) == "Hello from MemoraNexus"
    assert upstream.polls == 2
    # Raw bytes with the guessed type, and no bearer token sent to the presigned URL.
    assert upstream.uploaded == [(b"%PDF-bytes", "application/pdf", None)]


@pytest.mark.asyncio
async def test_extraction_failure_raises_runtime_error():
    upstream = _Upstream(extraction_statuses=[{"ready": True, "data": {"success": False, "error": "corrupt"}}])

    with pytest.raises(RuntimeError, match="corrupt"):
        await _convert(upstream)


@pytest.mark.asyncio
async def test_timeout_raises_runtime_error():
    upstream = _Upstream(extraction_statuses=[{"ready": False}])

    with pytest.raises(RuntimeError, match="timed out"):
        await _convert(upstream, timeout=0.0)


@pytest.mark.asyncio
async def test_client_error_is_an_unsupported_file_type():
    upstream = _Upstream(extraction_statuses=[], fail={"/org/org-1/files": 415})

    with pytest.raises(UnsupportedFileTypeError, match="file upload init.*415.*refused at"):
        await _convert(upstream)


@pytest.mark.asyncio
async def test_server_error_is_a_runtime_error():
    upstream = _Upstream(extraction_statuses=[], fail={"/org/org-1/extraction": 503})

    with pytest.raises(RuntimeError, match="start extraction.*503") as exc:
        await _convert(upstream)
    assert not isinstance(exc.value, UnsupportedFileTypeError)


@pytest.mark.parametrize(
    ("base_url", "token", "org_id"),
    [
        (None, "tok", "org-1"),
        ("", "tok", "org-1"),
        ("   ", "tok", "org-1"),
        ("http://127.0.0.1:1/v1", None, "org-1"),
        ("http://127.0.0.1:1/v1", "tok", None),
    ],
)
def test_parser_is_not_created_without_endpoint_and_credentials(base_url, token, org_id):
    assert create_remote_extraction_parser(base_url=base_url, token=token, org_id=org_id) is None


def test_constructor_requires_an_explicit_or_configured_endpoint(monkeypatch):
    monkeypatch.delenv("MEMORANEXUS_API_FILE_PARSER_REMOTE_EXTRACTION_BASE_URL", raising=False)
    with pytest.raises(ValueError, match="MEMORANEXUS_API_FILE_PARSER_REMOTE_EXTRACTION_BASE_URL"):
        RemoteExtractionParser(token="tok", org_id="org-1")


@pytest.mark.parametrize("base_url", [None, ""])
def test_explicitly_empty_endpoint_is_rejected_by_direct_constructor(monkeypatch, base_url):
    monkeypatch.setenv("MEMORANEXUS_API_FILE_PARSER_REMOTE_EXTRACTION_BASE_URL", "http://127.0.0.1:1/v1")
    with pytest.raises(ValueError, match="MEMORANEXUS_API_FILE_PARSER_REMOTE_EXTRACTION_BASE_URL"):
        RemoteExtractionParser(token="tok", org_id="org-1", base_url=base_url)


def test_empty_environment_disables_direct_constructor(monkeypatch):
    monkeypatch.setenv("MEMORANEXUS_API_FILE_PARSER_REMOTE_EXTRACTION_BASE_URL", "")
    with pytest.raises(ValueError, match="MEMORANEXUS_API_FILE_PARSER_REMOTE_EXTRACTION_BASE_URL"):
        RemoteExtractionParser(token="tok", org_id="org-1")


def test_invalid_environment_endpoint_is_rejected_before_network(monkeypatch):
    monkeypatch.setenv("MEMORANEXUS_API_FILE_PARSER_REMOTE_EXTRACTION_BASE_URL", "http://bad host/v1")
    with pytest.raises(ValueError, match="MEMORANEXUS_API_FILE_PARSER_REMOTE_EXTRACTION_BASE_URL"):
        RemoteExtractionParser(token="tok", org_id="org-1")


@pytest.mark.asyncio
async def test_old_constructor_uses_environment_endpoint_with_local_stub(monkeypatch):
    upstream = _Upstream(extraction_statuses=[{"ready": True, "data": {"success": True, "text": "local result"}}])
    async with stub_server(upstream.handler) as base_url:
        monkeypatch.setenv("MEMORANEXUS_API_FILE_PARSER_REMOTE_EXTRACTION_BASE_URL", f"{base_url}/v1/")
        parser = RemoteExtractionParser("tok", "org-1", 0.0, 10.0)
        assert await parser.convert(b"%PDF-bytes", "doc.pdf") == "local result"
    assert upstream.uploaded == [(b"%PDF-bytes", "application/pdf", None)]


@pytest.mark.asyncio
async def test_explicit_endpoint_overrides_empty_environment_with_local_stub(monkeypatch):
    monkeypatch.setenv("MEMORANEXUS_API_FILE_PARSER_REMOTE_EXTRACTION_BASE_URL", "")
    upstream = _Upstream(extraction_statuses=[{"ready": True, "data": {"success": True, "text": "local result"}}])
    assert await _convert(upstream) == "local result"
    assert upstream.uploaded == [(b"%PDF-bytes", "application/pdf", None)]


def test_configured_endpoint_and_credentials_create_a_parser():
    parser = create_remote_extraction_parser(base_url="http://127.0.0.1:1/v1", token="tok", org_id="org-1")
    assert isinstance(parser, RemoteExtractionParser)


@pytest.mark.parametrize(
    "base_url",
    [
        "not-a-url",
        "ftp://example.test/v1",
        "http://user:pass@example.test/v1",
        "http://example.test/v1?x=1",
        "http://bad host/v1",
        "http://%00/v1",
        "http://bad..host/v1",
        "http://127.0.0.999/v1",
        "http://example.test:99999/v1",
    ],
)
def test_invalid_endpoint_rejected_before_sending_any_file(base_url):
    with pytest.raises(ValueError, match="MEMORANEXUS_API_FILE_PARSER_REMOTE_EXTRACTION_BASE_URL"):
        create_remote_extraction_parser(base_url=base_url, token="tok", org_id="org-1")


@pytest.mark.parametrize(
    "base_url",
    ["http://localhost:8080/v1", "https://extract.example.test/v1", "http://[::1]:8080/v1"],
)
def test_valid_endpoint_forms_are_accepted_without_network_access(base_url):
    assert isinstance(
        create_remote_extraction_parser(base_url=base_url, token="tok", org_id="org-1"), RemoteExtractionParser
    )
