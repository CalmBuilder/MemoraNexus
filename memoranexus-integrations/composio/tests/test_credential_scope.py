"""Ensure configured credentials never follow an unrelated explicit URL."""

from unittest.mock import patch
import pytest
from memoranexus_composio import (
    configure,
    memory_instructions,
    register_memoranexus_tools,
    reset_config,
)
from memoranexus_composio.tools import _resolve_client


class FakeComposio:
    class Experimental:
        @staticmethod
        def tool(fn):
            return fn

    experimental = Experimental()


@pytest.fixture(autouse=True)
def clean_config(monkeypatch):
    reset_config()
    monkeypatch.delenv("MEMORANEXUS_API_KEY", raising=False)
    yield
    reset_config()


@pytest.mark.parametrize(
    "explicit_url,explicit_key,expected_key",
    [
        (None, None, "old-key"),
        ("http://configured:8888", None, "old-key"),
        ("http://configured:8888/", None, "old-key"),
        ("", None, "old-key"),
        ("http://other:8888", None, None),
        ("https://configured:8888", None, None),
        ("http://configured:8889", None, None),
        ("http://configured:8888/other", None, None),
        ("http://configured:8888", "", None),
        ("http://other:8888", "", None),
        ("http://other:8888", "new-key", "new-key"),
    ],
)
def test_key_fallback_is_limited_to_configured_target(
    explicit_url, explicit_key, expected_key
):
    configure(memoranexus_api_url="http://configured:8888/", api_key="old-key")
    with patch("memoranexus_composio.tools.MemoraNexus") as client:
        register_memoranexus_tools(
            FakeComposio(), memoranexus_api_url=explicit_url, api_key=explicit_key
        )
    assert client.call_args.kwargs.get("api_key") == expected_key
    assert client.call_args.kwargs["base_url"] == (
        explicit_url or "http://configured:8888/"
    )


@pytest.mark.parametrize("caller", ["register", "memory_instructions"])
def test_cross_target_never_passes_old_key_on_public_paths(caller):
    configure(memoranexus_api_url="http://configured:8888", api_key="old-key")
    with patch("memoranexus_composio.tools.MemoraNexus") as client:
        client.return_value.recall.return_value.results = []
        if caller == "register":
            register_memoranexus_tools(
                FakeComposio(), memoranexus_api_url="http://other:8888"
            )
        else:
            memory_instructions(
                bank_id="example", memoranexus_api_url="http://other:8888"
            )
    assert "api_key" not in client.call_args.kwargs


def test_existing_client_has_precedence():
    sentinel = object()
    assert _resolve_client(sentinel, "http://other:8888", "new-key") is sentinel


def test_configure_empty_key_disables_environment_fallback(monkeypatch):
    monkeypatch.setenv("MEMORANEXUS_API_KEY", "environment-key")
    assert configure(api_key="").api_key == ""
    with patch("memoranexus_composio.tools.MemoraNexus") as client:
        register_memoranexus_tools(FakeComposio())
    assert "api_key" not in client.call_args.kwargs


def test_configure_none_still_reads_environment(monkeypatch):
    monkeypatch.setenv("MEMORANEXUS_API_KEY", "environment-key")
    assert (
        configure(memoranexus_api_url="http://configured:8888", api_key=None).api_key
        == "environment-key"
    )


def test_configure_explicit_key_overrides_environment(monkeypatch):
    monkeypatch.setenv("MEMORANEXUS_API_KEY", "environment-key")
    assert configure(api_key="explicit-key").api_key == "explicit-key"


def test_direct_url_does_not_read_environment_without_configure(monkeypatch):
    monkeypatch.setenv("MEMORANEXUS_API_KEY", "environment-key")
    with patch("memoranexus_composio.tools.MemoraNexus") as client:
        register_memoranexus_tools(
            FakeComposio(), memoranexus_api_url="http://other:8888"
        )
    assert "api_key" not in client.call_args.kwargs
