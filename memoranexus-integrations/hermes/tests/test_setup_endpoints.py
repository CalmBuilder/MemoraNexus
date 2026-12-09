"""Connection setup tests use temporary files and never contact a server."""

import builtins
from types import SimpleNamespace

import memoranexus_hermes as plugin
import pytest
from memoranexus_hermes import setup


@pytest.mark.parametrize(
    "url,key,saved",
    [
        ("", "unused", False),
        ("file:///tmp/server", "unused", False),
        ("https://memory.example.test", "", False),
        ("https://memory.example.test", "test-key", True),
    ],
)
def test_cloud_setup_requires_endpoint_and_key(hermes_env, monkeypatch, url, key, saved):
    writes = []
    config = {"memory": {"provider": "existing"}}
    provider = SimpleNamespace(save_config=lambda values, home: writes.append((values, home)))
    monkeypatch.setattr(plugin, "_load_config", lambda: {})
    monkeypatch.setattr(setup, "_select", lambda *args: "cloud")
    monkeypatch.setattr(setup, "_check_mode_dependencies", lambda *args: None)
    monkeypatch.setattr(setup._hs_templates, "supported_for_mode", lambda *args: False)
    monkeypatch.setattr(builtins, "input", lambda *args: url)
    monkeypatch.setattr(setup, "_secret_prompt", lambda *args: key)

    setup.run_setup(provider, str(hermes_env), config)

    assert bool(writes) is saved
    assert (config["memory"]["provider"] == "memoranexus") is saved
    if saved:
        assert writes[0][0]["api_url"] == url
        assert writes[0][0]["mode"] == "cloud"
