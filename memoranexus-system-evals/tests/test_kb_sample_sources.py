"""Sample sources must be explicit, isolated, and checked before use."""

import hashlib
import json
from pathlib import Path

import pytest

from memoranexus_system_evals import kb_edge_cases


def test_unconfigured_sample_fails_before_opening_http(monkeypatch):
    monkeypatch.delenv("MEMORANEXUS_EVAL_BROKEN_MEDIA", raising=False)
    monkeypatch.delenv("MEMORANEXUS_EVAL_BROKEN_MEDIA_URL", raising=False)
    monkeypatch.setattr(kb_edge_cases.httpx, "Client", lambda **kw: pytest.fail("no HTTP request should be made"))
    with pytest.raises(RuntimeError, match="MEMORANEXUS_EVAL_BROKEN_MEDIA"):
        kb_edge_cases.sample_dir()


def test_local_sample_takes_precedence_without_network(tmp_path, monkeypatch):
    monkeypatch.setenv("MEMORANEXUS_EVAL_BROKEN_MEDIA", str(tmp_path))
    monkeypatch.setenv("MEMORANEXUS_EVAL_BROKEN_MEDIA_URL", "https://example.invalid/sample")
    monkeypatch.setattr(kb_edge_cases.httpx, "Client", lambda **kw: pytest.fail("no HTTP request should be made"))
    assert kb_edge_cases.sample_dir() == tmp_path


@pytest.mark.parametrize("url", ["http://example.invalid/sample", "https://user:password@example.invalid/sample"])
def test_remote_source_must_be_https_without_credentials(monkeypatch, url):
    monkeypatch.delenv("MEMORANEXUS_EVAL_BROKEN_MEDIA", raising=False)
    monkeypatch.setenv("MEMORANEXUS_EVAL_BROKEN_MEDIA_URL", url)
    with pytest.raises(ValueError, match="HTTPS URL without embedded credentials"):
        kb_edge_cases.sample_dir()


def test_remote_sample_is_cached_per_source_and_checked(tmp_path, monkeypatch):
    monkeypatch.delenv("MEMORANEXUS_EVAL_BROKEN_MEDIA", raising=False)
    monkeypatch.setenv("MEMORANEXUS_EVAL_BROKEN_MEDIA_URL", "https://example.invalid/pinned/sample")
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path))
    data = b"sample content"
    manifest = json.dumps(
        {"cases": [{"file": "nested/example.txt", "sha256": hashlib.sha256(data).hexdigest()}]}
    ).encode()
    seen = []

    class Response:
        def __init__(self, content):
            self.content = content

        def raise_for_status(self):
            pass

    class Client:
        def __init__(self, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def get(self, url):
            seen.append(url)
            return Response(manifest if url.endswith("/manifest.json") else data)

    monkeypatch.setattr(kb_edge_cases.httpx, "Client", Client)
    root = kb_edge_cases.sample_dir()
    assert (root / "nested/example.txt").read_bytes() == data
    assert seen == [
        "https://example.invalid/pinned/sample/manifest.json",
        "https://example.invalid/pinned/sample/nested/example.txt",
    ]
    seen.clear()
    assert kb_edge_cases.sample_dir() == root
    assert seen == []
    monkeypatch.setenv("MEMORANEXUS_EVAL_BROKEN_MEDIA_URL", "https://example.invalid/another-revision")
    assert kb_edge_cases.sample_dir() != root
    assert len(seen) == 2


@pytest.mark.parametrize(
    ("file_name", "sha256", "message"),
    [
        ("../../outside.txt", "0" * 64, "Invalid broken-media file path"),
        ("file.txt", "0" * 64, "does not match its manifest sha256"),
    ],
)
def test_remote_sample_rejects_unsafe_paths_and_wrong_checksums(tmp_path, monkeypatch, file_name, sha256, message):
    monkeypatch.delenv("MEMORANEXUS_EVAL_BROKEN_MEDIA", raising=False)
    monkeypatch.setenv("MEMORANEXUS_EVAL_BROKEN_MEDIA_URL", "https://example.invalid/pinned/sample")
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path))
    manifest = json.dumps({"cases": [{"file": file_name, "sha256": sha256}]}).encode()

    class Response:
        def __init__(self, content):
            self.content = content

        def raise_for_status(self):
            pass

    class Client:
        def __init__(self, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def get(self, url):
            return Response(manifest if url.endswith("/manifest.json") else b"unexpected content")

    monkeypatch.setattr(kb_edge_cases.httpx, "Client", Client)
    with pytest.raises(ValueError, match=message):
        kb_edge_cases.sample_dir()
    assert not (tmp_path / "outside.txt").exists()
