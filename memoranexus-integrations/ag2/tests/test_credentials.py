"""Offline regression tests for pairing AG2 server targets and credentials."""

from unittest.mock import MagicMock, patch

import pytest
from memoranexus_ag2 import configure, create_memoranexus_tools, register_memoranexus_tools, reset_config
from memoranexus_ag2._client import resolve_client
from memoranexus_ag2.errors import MemoraNexusError

LOCAL = "http://localhost:8888"
URL_A = "https://synthetic-a.invalid/api"
URL_B = "https://synthetic-b.invalid/api"
KEY_A = "synthetic-key-a"
KEY_B = "synthetic-key-b"


@pytest.fixture(autouse=True)
def isolated_environment(monkeypatch):
    monkeypatch.delenv("MEMORANEXUS_API_URL", raising=False)
    monkeypatch.delenv("MEMORANEXUS_API_KEY", raising=False)
    reset_config()
    yield
    reset_config()


def captured_client(url=None, key=None, client=None):
    with patch("memoranexus_ag2._client.MemoraNexus") as factory:
        result = resolve_client(client, url, key)
    return factory.call_args.kwargs if factory.called else None, result


@pytest.mark.parametrize(
    ("env_url", "arg_url", "arg_key", "expected_url", "expected_key"),
    [
        (None, None, None, LOCAL, KEY_A),
        (None, LOCAL + "/", None, LOCAL + "/", KEY_A),
        (None, URL_B, None, URL_B, None),
        (None, None, "", LOCAL, None),
        (None, URL_B, KEY_B, URL_B, KEY_B),
        (URL_A, None, None, LOCAL, None),
        (URL_A, URL_A, None, URL_A, KEY_A),
        (URL_A, URL_A + "/", None, URL_A + "/", KEY_A),
        (URL_A, URL_B, None, URL_B, None),
        (URL_A, URL_B, "", URL_B, None),
        (URL_A, URL_B, KEY_B, URL_B, KEY_B),
    ],
)
def test_configure_binds_implicit_environment_key(monkeypatch, env_url, arg_url, arg_key, expected_url, expected_key):
    monkeypatch.setenv("MEMORANEXUS_API_KEY", KEY_A)
    if env_url is not None:
        monkeypatch.setenv("MEMORANEXUS_API_URL", env_url)
    cfg = configure(memoranexus_api_url=arg_url, api_key=arg_key)
    assert cfg.memoranexus_api_url == expected_url
    assert cfg.api_key == expected_key
    kwargs, _ = captured_client()
    assert kwargs["base_url"] == expected_url
    assert kwargs.get("api_key") == expected_key


@pytest.mark.parametrize(
    ("target", "explicit_key", "expected_key"),
    [
        (None, None, KEY_A),
        (URL_A, None, KEY_A),
        (URL_A + "/", None, KEY_A),
        (URL_B, None, None),
        (URL_B, "", None),
        (URL_A, "", None),
        (URL_B, KEY_B, KEY_B),
        (URL_A, KEY_B, KEY_B),
        (URL_A + "/different-path", None, None),
    ],
)
def test_tool_client_inherits_only_same_target(target, explicit_key, expected_key):
    configure(memoranexus_api_url=URL_A, api_key=KEY_A)
    kwargs, _ = captured_client(target, explicit_key)
    assert kwargs["base_url"] == (target or URL_A)
    assert kwargs.get("api_key") == expected_key


def test_explicit_client_bypasses_resolution():
    configure(memoranexus_api_url=URL_A, api_key=KEY_A)
    external = MagicMock()
    kwargs, result = captured_client(URL_B, "", external)
    assert kwargs is None
    assert result is external


def test_no_global_config_preserves_explicit_url_and_missing_url_error():
    kwargs, _ = captured_client(URL_B, KEY_B)
    assert kwargs["base_url"] == URL_B and kwargs["api_key"] == KEY_B
    with pytest.raises(MemoraNexusError, match="No MemoraNexus API URL"):
        captured_client()


def test_environment_key_not_read_by_client_without_config(monkeypatch):
    monkeypatch.setenv("MEMORANEXUS_API_URL", URL_A)
    monkeypatch.setenv("MEMORANEXUS_API_KEY", KEY_A)
    kwargs, _ = captured_client(URL_A)
    assert kwargs.get("api_key") is None


def test_configure_empty_key_and_no_arg_client_do_not_reinstate_environment(monkeypatch):
    monkeypatch.setenv("MEMORANEXUS_API_URL", URL_A)
    monkeypatch.setenv("MEMORANEXUS_API_KEY", KEY_A)
    configure(memoranexus_api_url=URL_A, api_key="")
    kwargs, _ = captured_client()
    assert kwargs.get("api_key") is None


@pytest.mark.parametrize("mutation", ["url", "key", "both", "bad_key", "surrogate_key"])
def test_public_mutations_cannot_rebind_an_implicit_key(mutation):
    cfg = configure(memoranexus_api_url=URL_A, api_key=KEY_A)
    if mutation in ("url", "both"):
        cfg.memoranexus_api_url = URL_B
    if mutation in ("key", "both"):
        cfg.api_key = KEY_B
    if mutation == "bad_key":
        cfg.api_key = 42
    if mutation == "surrogate_key":
        cfg.api_key = "\ud800"
    kwargs, _ = captured_client()
    assert kwargs.get("api_key") is None


def test_explicit_new_key_wins_even_when_global_key_was_mutated_to_invalid_type():
    cfg = configure(memoranexus_api_url=URL_A, api_key=KEY_A)
    cfg.api_key = 42
    kwargs, _ = captured_client(URL_B, KEY_B)
    assert kwargs["base_url"] == URL_B and kwargs["api_key"] == KEY_B


def test_reconfigure_rebinds_new_target_and_key():
    configure(memoranexus_api_url=URL_A, api_key=KEY_A)
    configure(memoranexus_api_url=URL_B, api_key=KEY_B)
    kwargs, _ = captured_client()
    assert kwargs["base_url"] == URL_B and kwargs["api_key"] == KEY_B


def test_return_to_bound_url_keeps_unchanged_key():
    cfg = configure(memoranexus_api_url=URL_A, api_key=KEY_A)
    cfg.memoranexus_api_url = URL_B
    assert captured_client()[0].get("api_key") is None
    cfg.memoranexus_api_url = URL_A + "/"
    assert captured_client()[0].get("api_key") == KEY_A


def test_explicit_mutated_key_requires_configure_to_rebind():
    cfg = configure(memoranexus_api_url=URL_A, api_key=KEY_A)
    cfg.api_key = KEY_B
    assert captured_client()[0].get("api_key") is None
    configure(memoranexus_api_url=URL_A, api_key=KEY_B)
    assert captured_client()[0]["api_key"] == KEY_B


@pytest.mark.parametrize("registration", [False, True])
def test_create_and_register_paths_do_not_carry_key_to_new_target(registration):
    configure(memoranexus_api_url=URL_A, api_key=KEY_A)
    with patch("memoranexus_ag2._client.MemoraNexus") as factory:
        factory.return_value = MagicMock()
        if registration:
            agent, executor = MagicMock(), MagicMock()
            register_memoranexus_tools(agent, executor, bank_id="synthetic", memoranexus_api_url=URL_B)
        else:
            create_memoranexus_tools(bank_id="synthetic", memoranexus_api_url=URL_B)
    assert factory.call_args.kwargs["base_url"] == URL_B
    assert "api_key" not in factory.call_args.kwargs


def test_existing_tools_keep_their_original_client_after_reconfigure():
    configure(memoranexus_api_url=URL_A, api_key=KEY_A)
    with patch("memoranexus_ag2._client.MemoraNexus") as factory:
        first_client = factory.return_value
        old = create_memoranexus_tools(bank_id="synthetic")
        configure(memoranexus_api_url=URL_B, api_key=KEY_B)
        factory.return_value = MagicMock()
        new = create_memoranexus_tools(bank_id="synthetic")
        new_client = factory.return_value
    old[0]("one")
    new[0]("two")
    first_client.retain.assert_called_once()
    new_client.retain.assert_called_once()


def test_real_sdk_client_receives_only_appropriate_synthetic_key():
    configure(memoranexus_api_url=URL_A, api_key=KEY_A)
    old_target = resolve_client(None, None, None)
    new_target = resolve_client(None, URL_B, None)
    assert old_target._api_client.configuration.access_token == KEY_A
    assert new_target._api_client.configuration.access_token is None
    assert old_target._api_client.default_headers.get("Authorization") == "Bearer " + KEY_A
    assert new_target._api_client.default_headers.get("Authorization") is None
