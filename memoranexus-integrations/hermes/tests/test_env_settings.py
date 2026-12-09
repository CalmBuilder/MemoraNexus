"""Settings a profile can give through its environment (``.env``) when it has no
``memoranexus/config.json``: the retain label, both status-line indicators and synchronous recall."""

import json

import memoranexus_hermes as plugin
import pytest
from conftest import SECRETS, FakeClient


def _provider_from_env(monkeypatch, **env) -> plugin.MemoraNexusMemoryProvider:
    SECRETS.update(
        {
            "MEMORANEXUS_MODE": "cloud",
            "MEMORANEXUS_API_KEY": "test-key",
            "MEMORANEXUS_API_URL": "http://fixture.invalid",
            **env,
        }
    )
    instance = plugin.MemoraNexusMemoryProvider()
    monkeypatch.setattr(instance, "_new_cloud_client", lambda: FakeClient())
    monkeypatch.setattr(plugin, "_check_api_supports_update_mode_append", lambda *a, **k: True)
    instance.initialize("session-1")
    return instance


def test_the_environment_sets_the_retain_label_the_indicators_and_sync_recall(hermes_env, monkeypatch):
    instance = _provider_from_env(
        monkeypatch,
        MEMORANEXUS_RETAIN_CONTEXT="conversation between the support bot and a customer",
        MEMORANEXUS_RETAIN_INDICATOR="false",
        MEMORANEXUS_RECALL_INDICATOR="0",
        MEMORANEXUS_RECALL_SYNC="true",
    )
    assert instance._retain_context == "conversation between the support bot and a customer"
    assert instance._retain_indicator is False
    assert instance._recall_indicator is False
    assert instance._recall_sync is True
    instance.shutdown()


def test_unset_variables_keep_the_defaults(hermes_env, monkeypatch):
    instance = _provider_from_env(monkeypatch)
    assert instance._retain_context == plugin._RETAIN_CONTEXT_DEFAULT
    assert instance._retain_indicator is True
    assert instance._recall_indicator is True
    assert instance._recall_sync is False
    instance.shutdown()


def test_flags_read_the_usual_spellings():
    for value, expected in {
        "true": True,
        "TRUE": True,
        "1": True,
        "yes": True,
        "on": True,
        "false": False,
        "0": False,
        "no": False,
        "off": False,
    }.items():
        SECRETS["MEMORANEXUS_RECALL_SYNC"] = value
        assert plugin._scoped_flag("MEMORANEXUS_RECALL_SYNC", not expected) is expected
    SECRETS.pop("MEMORANEXUS_RECALL_SYNC")
    assert plugin._scoped_flag("MEMORANEXUS_RECALL_SYNC", True) is True


def test_a_config_file_still_takes_precedence(provider):
    SECRETS.update({"MEMORANEXUS_RECALL_SYNC": "true", "MEMORANEXUS_RETAIN_INDICATOR": "false"})
    instance, _ = provider({"recall_sync": False})
    assert instance._recall_sync is False
    assert instance._retain_indicator is True
    instance.shutdown()


@pytest.mark.parametrize("routed,expected_key", [(True, "profile-key"), (False, "shared-key"), (None, "shared-key")])
def test_a_routed_profile_never_reads_the_shared_config(hermes_env, monkeypatch, routed, expected_key):
    """#6754: a routed profile fell back to the process user's ~/.memoranexus/config.json. None is a
    Hermes older than v2026.9.21, which can't tell and keeps the legacy lookup."""
    shared = hermes_env / ".memoranexus" / "config.json"
    shared.parent.mkdir()
    shared.write_text(json.dumps({"mode": "cloud", "apiKey": "shared-key"}))
    SECRETS["MEMORANEXUS_API_KEY"] = "profile-key"
    if routed is not None:
        monkeypatch.setattr(plugin._secret_scope, "serves_routed_profile", lambda: routed, raising=False)

    assert plugin._load_config()["apiKey"] == expected_key
