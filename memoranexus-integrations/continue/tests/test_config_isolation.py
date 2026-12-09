"""Synthetic regression tests: credentials stay with the selected service."""

from http.client import HTTPConnection
from threading import Thread
from types import SimpleNamespace
import json

import pytest

from memoranexus_continue import build_context_items, build_server, configure
from memoranexus_continue._client import resolve_client
from memoranexus_continue.config import MemoraNexusContinueConfig
import memoranexus_continue._client as client_module


@pytest.fixture
def fake_clients(monkeypatch):
    created = []

    class FakeClient:
        def __init__(self, **kwargs):
            self.options = kwargs
            self.recall_calls = []
            self.closed = False
            created.append(self)

        def recall(self, **kwargs):
            self.recall_calls.append(kwargs)
            return SimpleNamespace(results=[SimpleNamespace(text="synthetic fact")])

        def close(self):
            self.closed = True

    monkeypatch.setattr(client_module, "MemoraNexus", FakeClient)
    monkeypatch.setenv("MEMORANEXUS_API_URL", "http://service-a.invalid")
    monkeypatch.setenv("MEMORANEXUS_API_KEY", "environment-key-a")
    configure(memoranexus_api_url="http://service-a.invalid", api_key="global-key-a", bank_id="bank-a")
    return created


@pytest.mark.parametrize("custom_key", ["custom-key-b", None, ""])
def test_direct_custom_config_keeps_url_and_key_together(fake_clients, custom_key):
    cfg = MemoraNexusContinueConfig(
        memoranexus_api_url="http://service-b.invalid", api_key=custom_key, bank_id="bank-b"
    )
    items = build_context_items({"query": "synthetic"}, config=cfg)
    assert items[0].content.endswith("synthetic fact")
    client = fake_clients[0]
    assert client.options["base_url"] == "http://service-b.invalid"
    assert client.options.get("api_key") == (custom_key or None)
    assert client.recall_calls[0]["bank_id"] == "bank-b"


def test_default_global_configuration_still_works(fake_clients):
    build_context_items({"query": "synthetic"})
    assert fake_clients[0].options["base_url"] == "http://service-a.invalid"
    assert fake_clients[0].options["api_key"] == "global-key-a"


def test_injected_client_is_used_without_constructing_another(fake_clients):
    class Injected:
        def recall(self, **kwargs):
            return SimpleNamespace(results=[SimpleNamespace(text="injected fact")])

    cfg = MemoraNexusContinueConfig(memoranexus_api_url="http://service-b.invalid", bank_id="bank-b")
    assert build_context_items({"query": "synthetic"}, config=cfg, client=Injected())[0].content.endswith(
        "injected fact"
    )
    assert fake_clients == []


def test_legacy_url_override_does_not_borrow_different_target_key(fake_clients):
    resolve_client(memoranexus_api_url="http://service-b.invalid")
    resolve_client(memoranexus_api_url="http://service-a.invalid/")
    resolve_client(memoranexus_api_url="http://service-b.invalid", api_key="explicit-b")
    assert fake_clients[0].options.get("api_key") is None
    assert fake_clients[1].options["api_key"] == "global-key-a"
    assert fake_clients[2].options["api_key"] == "explicit-b"


def test_conflicting_resolution_options_are_rejected(fake_clients):
    with pytest.raises(ValueError):
        resolve_client(memoranexus_api_url="http://service-a.invalid", config=MemoraNexusContinueConfig())
    assert fake_clients == []


@pytest.mark.parametrize("custom_key", ["custom-key-b", None])
def test_http_server_uses_custom_config_and_closes_each_client(fake_clients, custom_key):
    cfg = MemoraNexusContinueConfig(
        memoranexus_api_url="http://service-b.invalid", api_key=custom_key, bank_id="bank-b", host="127.0.0.1", port=0
    )
    server = build_server(config=cfg)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        for _ in range(2):
            conn = HTTPConnection(*server.server_address, timeout=3)
            conn.request("POST", "/", json.dumps({"query": "synthetic"}), {"Content-Type": "application/json"})
            resp = conn.getresponse()
            assert resp.status == 200
            assert json.loads(resp.read())[0]["content"].endswith("synthetic fact")
            conn.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)
    assert len(fake_clients) == 2
    for client in fake_clients:
        assert client.options["base_url"] == "http://service-b.invalid"
        assert client.options.get("api_key") == custom_key
        assert client.recall_calls[0]["bank_id"] == "bank-b"
        assert client.closed


@pytest.mark.parametrize("key, expected", [(None, None), ("", None), ("explicit-b", "explicit-b")])
def test_configure_different_target_never_borrows_environment_key(fake_clients, key, expected):
    cfg = configure(memoranexus_api_url="http://service-b.invalid", api_key=key, bank_id="bank-b")
    build_context_items({"query": "synthetic"}, config=cfg)
    assert fake_clients[0].options["base_url"] == "http://service-b.invalid"
    assert fake_clients[0].options.get("api_key") == expected


def test_configure_matching_target_inherits_environment_key(fake_clients):
    cfg = configure(memoranexus_api_url="http://service-a.invalid/", bank_id="bank-a")
    build_context_items({"query": "synthetic"}, config=cfg)
    assert fake_clients[0].options["api_key"] == "environment-key-a"


def test_configure_matching_target_can_disable_environment_key(fake_clients):
    cfg = configure(memoranexus_api_url="http://service-a.invalid", api_key="", bank_id="bank-a")
    build_context_items({"query": "synthetic"}, config=cfg)
    assert fake_clients[0].options.get("api_key") is None


def test_cli_explicit_url_does_not_borrow_other_target_key(fake_clients, monkeypatch):
    import memoranexus_continue.cli as cli

    captured = []
    monkeypatch.setattr(cli, "run", lambda cfg: captured.append(cfg))
    assert cli.main(["--api-url", "http://service-b.invalid", "--bank-id", "bank-b"]) == 0
    build_context_items({"query": "synthetic"}, config=captured[0])
    assert fake_clients[0].options["base_url"] == "http://service-b.invalid"
    assert fake_clients[0].options.get("api_key") is None


@pytest.mark.parametrize("api_key", [None, ""])
@pytest.mark.parametrize("same_url_argument", [False, True])
def test_legacy_helper_does_not_reread_environment_for_other_target(fake_clients, api_key, same_url_argument):
    configure(memoranexus_api_url="http://service-b.invalid", api_key=api_key, bank_id="bank-b")
    resolve_client(memoranexus_api_url="http://service-b.invalid" if same_url_argument else None)
    assert fake_clients[0].options["base_url"] == "http://service-b.invalid"
    assert fake_clients[0].options.get("api_key") is None
