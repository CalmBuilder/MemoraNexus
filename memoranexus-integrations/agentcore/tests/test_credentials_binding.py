"""Offline checks: a credential must remain bound to its configured API target."""

import sys
from types import ModuleType

import pytest
from memoranexus_agentcore import MemoraNexusRuntimeAdapter, configure, reset_config


@pytest.fixture(autouse=True)
def clean_config(monkeypatch):
    reset_config()
    for key in ("MEMORANEXUS_API_URL", "MEMORANEXUS_API_KEY", "MEMORANEXUS_API_TOKEN"):
        monkeypatch.delenv(key, raising=False)
    yield
    reset_config()


@pytest.fixture
def fake_sdk(monkeypatch):
    captured = []
    module = ModuleType("memoranexus_client")

    class FakeClient:
        def __init__(self, **kwargs):
            captured.append(kwargs)

    module.MemoraNexus = FakeClient
    monkeypatch.setitem(sys.modules, "memoranexus_client", module)
    return captured


def _capture(adapter, fake_sdk):
    adapter._get_client()
    return fake_sdk[-1]


def test_environment_target_and_key_are_inherited_together(monkeypatch, fake_sdk):
    monkeypatch.setenv("MEMORANEXUS_API_URL", "https://old.invalid/api")
    monkeypatch.setenv("MEMORANEXUS_API_KEY", "SYNTHETIC_OLD")
    configure()
    call = _capture(MemoraNexusRuntimeAdapter(), fake_sdk)
    assert call["base_url"] == "https://old.invalid/api"
    assert call["api_key"] == "SYNTHETIC_OLD"


def test_environment_fallback_token_and_explicit_empty(monkeypatch, fake_sdk):
    monkeypatch.setenv("MEMORANEXUS_API_URL", "https://old.invalid")
    monkeypatch.setenv("MEMORANEXUS_API_KEY", "")
    monkeypatch.setenv("MEMORANEXUS_API_TOKEN", "SYNTHETIC_TOKEN")
    assert configure().api_key == "SYNTHETIC_TOKEN"
    assert configure(api_key="").api_key is None
    assert _capture(MemoraNexusRuntimeAdapter(), fake_sdk)["api_key"] is None


def test_builtin_target_binds_environment_key_when_environment_url_missing(monkeypatch, fake_sdk):
    monkeypatch.setenv("MEMORANEXUS_API_KEY", "SYNTHETIC_LOCAL")
    assert configure().api_key == "SYNTHETIC_LOCAL"
    assert _capture(MemoraNexusRuntimeAdapter(), fake_sdk)["base_url"] == "http://localhost:8888"
    assert configure(memoranexus_api_url="https://other.invalid").api_key is None


def test_configure_different_url_does_not_inherit_environment_key(monkeypatch, fake_sdk):
    monkeypatch.setenv("MEMORANEXUS_API_URL", "https://old.invalid/api")
    monkeypatch.setenv("MEMORANEXUS_API_KEY", "SYNTHETIC_OLD")
    cfg = configure(memoranexus_api_url="https://new.invalid/api")
    assert cfg.api_key is None
    call = _capture(MemoraNexusRuntimeAdapter(), fake_sdk)
    assert call["base_url"] == "https://new.invalid/api" and call["api_key"] is None


def test_configure_same_url_allows_trailing_slash_inheritance(monkeypatch, fake_sdk):
    monkeypatch.setenv("MEMORANEXUS_API_URL", "https://old.invalid/api/")
    monkeypatch.setenv("MEMORANEXUS_API_KEY", "SYNTHETIC_OLD")
    assert configure(memoranexus_api_url="https://old.invalid/api").api_key == "SYNTHETIC_OLD"
    call = _capture(MemoraNexusRuntimeAdapter(), fake_sdk)
    assert call["api_key"] == "SYNTHETIC_OLD"


def test_configure_new_url_accepts_explicit_new_key(monkeypatch, fake_sdk):
    monkeypatch.setenv("MEMORANEXUS_API_URL", "https://old.invalid")
    monkeypatch.setenv("MEMORANEXUS_API_KEY", "SYNTHETIC_OLD")
    configure(memoranexus_api_url="https://new.invalid", api_key="SYNTHETIC_NEW")
    call = _capture(MemoraNexusRuntimeAdapter(), fake_sdk)
    assert call["base_url"] == "https://new.invalid" and call["api_key"] == "SYNTHETIC_NEW"


def test_explicit_empty_url_uses_environment_target(monkeypatch, fake_sdk):
    monkeypatch.setenv("MEMORANEXUS_API_URL", "https://old.invalid")
    monkeypatch.setenv("MEMORANEXUS_API_KEY", "SYNTHETIC_OLD")
    cfg = configure(memoranexus_api_url="")
    assert cfg.memoranexus_api_url == "https://old.invalid" and cfg.api_key == "SYNTHETIC_OLD"
    call = _capture(MemoraNexusRuntimeAdapter(memoranexus_api_url=""), fake_sdk)
    assert call["base_url"] == "https://old.invalid" and call["api_key"] == "SYNTHETIC_OLD"


@pytest.mark.parametrize(
    "target",
    [
        "https://new.invalid/api",
        "http://old.invalid/api",
        "https://old.invalid:444/api",
        "https://old.invalid/another",
        "https://old.invalid.evil/api",
    ],
)
def test_adapter_different_target_does_not_inherit_configured_key(fake_sdk, target):
    configure(memoranexus_api_url="https://old.invalid/api", api_key="SYNTHETIC_OLD")
    call = _capture(MemoraNexusRuntimeAdapter(memoranexus_api_url=target), fake_sdk)
    assert call["base_url"] == target and call["api_key"] is None


def test_adapter_same_target_inherits_but_empty_key_clears(fake_sdk):
    configure(memoranexus_api_url="https://old.invalid/api/", api_key="SYNTHETIC_OLD")
    call = _capture(MemoraNexusRuntimeAdapter(memoranexus_api_url="https://old.invalid/api"), fake_sdk)
    assert call["api_key"] == "SYNTHETIC_OLD"
    call = _capture(MemoraNexusRuntimeAdapter(api_key=""), fake_sdk)
    assert call["api_key"] is None


def test_adapter_different_target_accepts_explicit_new_key(fake_sdk):
    configure(memoranexus_api_url="https://old.invalid", api_key="SYNTHETIC_OLD")
    call = _capture(
        MemoraNexusRuntimeAdapter(memoranexus_api_url="https://new.invalid", api_key="SYNTHETIC_NEW"), fake_sdk
    )
    assert call["base_url"] == "https://new.invalid" and call["api_key"] == "SYNTHETIC_NEW"


def test_mutating_config_url_cannot_move_its_old_key(fake_sdk):
    cfg = configure(memoranexus_api_url="https://old.invalid", api_key="SYNTHETIC_OLD")
    cfg.memoranexus_api_url = "https://new.invalid"
    call = _capture(MemoraNexusRuntimeAdapter(), fake_sdk)
    assert call["base_url"] == "https://new.invalid" and call["api_key"] is None
    call = _capture(MemoraNexusRuntimeAdapter(api_key="SYNTHETIC_NEW"), fake_sdk)
    assert call["base_url"] == "https://new.invalid" and call["api_key"] == "SYNTHETIC_NEW"


def test_existing_adapter_remains_on_original_snapshot_after_reconfigure(fake_sdk):
    configure(memoranexus_api_url="https://old.invalid", api_key="SYNTHETIC_OLD")
    old = MemoraNexusRuntimeAdapter()
    configure(memoranexus_api_url="https://new.invalid", api_key="SYNTHETIC_NEW")
    new = MemoraNexusRuntimeAdapter()
    old_call = _capture(old, fake_sdk)
    new_call = _capture(new, fake_sdk)
    assert (old_call["base_url"], old_call["api_key"]) == ("https://old.invalid", "SYNTHETIC_OLD")
    assert (new_call["base_url"], new_call["api_key"]) == ("https://new.invalid", "SYNTHETIC_NEW")
    assert old._get_client() is old._get_client()


def test_environment_is_not_read_by_unconfigured_adapter(monkeypatch, fake_sdk):
    monkeypatch.setenv("MEMORANEXUS_API_URL", "https://env.invalid")
    monkeypatch.setenv("MEMORANEXUS_API_KEY", "SYNTHETIC_ENV")
    call = _capture(MemoraNexusRuntimeAdapter(), fake_sdk)
    assert call["base_url"] == "http://localhost:8888" and call["api_key"] is None


def test_original_reproduction_different_target_and_empty_key_never_inherits(fake_sdk):
    configure(memoranexus_api_url="https://old.invalid", api_key="SYNTHETIC_OLD")
    call = _capture(MemoraNexusRuntimeAdapter(memoranexus_api_url="https://new.invalid", api_key=""), fake_sdk)
    assert call["base_url"] == "https://new.invalid" and call["api_key"] is None


def test_directly_adding_a_key_to_a_previously_keyless_config_does_not_assume_binding(fake_sdk):
    cfg = configure(memoranexus_api_url="https://old.invalid", api_key="")
    cfg.api_key = "SYNTHETIC_NEW"
    call = _capture(MemoraNexusRuntimeAdapter(), fake_sdk)
    assert call["base_url"] == "https://old.invalid" and call["api_key"] is None
    call = _capture(MemoraNexusRuntimeAdapter(api_key="SYNTHETIC_NEW"), fake_sdk)
    assert call["api_key"] == "SYNTHETIC_NEW"


@pytest.mark.parametrize("order", [("url", "key"), ("key", "url")])
def test_mutating_url_and_key_cannot_rebind_new_key_to_old_target(fake_sdk, order):
    cfg = configure(memoranexus_api_url="https://old.invalid", api_key="SYNTHETIC_OLD")
    existing = MemoraNexusRuntimeAdapter()
    for field in order:
        if field == "url":
            cfg.memoranexus_api_url = "https://new.invalid"
        else:
            cfg.api_key = "SYNTHETIC_NEW"
    old_target = _capture(MemoraNexusRuntimeAdapter(memoranexus_api_url="https://old.invalid"), fake_sdk)
    new_target = _capture(MemoraNexusRuntimeAdapter(), fake_sdk)
    assert old_target["base_url"] == "https://old.invalid" and old_target["api_key"] is None
    assert new_target["base_url"] == "https://new.invalid" and new_target["api_key"] is None
    existing_call = _capture(existing, fake_sdk)
    assert (existing_call["base_url"], existing_call["api_key"]) == ("https://old.invalid", "SYNTHETIC_OLD")
    explicit_new = _capture(MemoraNexusRuntimeAdapter(api_key="SYNTHETIC_NEW"), fake_sdk)
    assert (explicit_new["base_url"], explicit_new["api_key"]) == ("https://new.invalid", "SYNTHETIC_NEW")


def test_mutating_key_only_requires_explicit_reconfiguration_and_reverting_restores_binding(fake_sdk):
    cfg = configure(memoranexus_api_url="https://old.invalid", api_key="SYNTHETIC_OLD")
    cfg.api_key = "SYNTHETIC_NEW"
    assert _capture(MemoraNexusRuntimeAdapter(), fake_sdk)["api_key"] is None
    assert _capture(MemoraNexusRuntimeAdapter(api_key="SYNTHETIC_NEW"), fake_sdk)["api_key"] == "SYNTHETIC_NEW"
    cfg.api_key = ""
    assert _capture(MemoraNexusRuntimeAdapter(), fake_sdk)["api_key"] is None
    cfg.api_key = "SYNTHETIC_OLD"
    assert _capture(MemoraNexusRuntimeAdapter(), fake_sdk)["api_key"] == "SYNTHETIC_OLD"


def test_mutating_url_and_key_back_to_the_original_pair_restores_only_that_pair(fake_sdk):
    cfg = configure(memoranexus_api_url="https://old.invalid", api_key="SYNTHETIC_OLD")
    cfg.memoranexus_api_url = "https://new.invalid"
    cfg.api_key = "SYNTHETIC_NEW"
    cfg.memoranexus_api_url = "https://old.invalid"
    assert _capture(MemoraNexusRuntimeAdapter(), fake_sdk)["api_key"] is None
    cfg.api_key = "SYNTHETIC_OLD"
    assert _capture(MemoraNexusRuntimeAdapter(), fake_sdk)["api_key"] == "SYNTHETIC_OLD"
    assert _capture(MemoraNexusRuntimeAdapter(memoranexus_api_url="https://new.invalid"), fake_sdk)["api_key"] is None


def test_reconfigure_binds_the_new_pair_without_mutating_an_existing_adapter(fake_sdk):
    configure(memoranexus_api_url="https://old.invalid", api_key="SYNTHETIC_OLD")
    old = MemoraNexusRuntimeAdapter()
    cfg = configure(memoranexus_api_url="https://new.invalid", api_key="SYNTHETIC_NEW")
    assert isinstance(cfg._api_key_fingerprint, bytes)
    assert b"SYNTHETIC_NEW" not in cfg._api_key_fingerprint
    assert _capture(MemoraNexusRuntimeAdapter(), fake_sdk)["api_key"] == "SYNTHETIC_NEW"
    assert _capture(old, fake_sdk)["api_key"] == "SYNTHETIC_OLD"


@pytest.mark.parametrize("invalid_key", [123, object(), "\ud800"])
def test_invalid_mutated_key_is_not_inherited_and_explicit_key_still_wins(fake_sdk, invalid_key):
    cfg = configure(memoranexus_api_url="https://old.invalid", api_key="SYNTHETIC_OLD")
    cfg.api_key = invalid_key
    assert _capture(MemoraNexusRuntimeAdapter(), fake_sdk)["api_key"] is None
    new = MemoraNexusRuntimeAdapter(memoranexus_api_url="https://new.invalid", api_key="SYNTHETIC_NEW")
    assert _capture(new, fake_sdk)["api_key"] == "SYNTHETIC_NEW"
    empty = MemoraNexusRuntimeAdapter(memoranexus_api_url="https://new.invalid", api_key="")
    assert _capture(empty, fake_sdk)["api_key"] is None
