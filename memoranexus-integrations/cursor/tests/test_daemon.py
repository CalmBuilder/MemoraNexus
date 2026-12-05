"""Tests for the cloud-default + useLocalDaemon resolution in lib.daemon.

Pinned by the V2 audit (2026-06-02) that flagged Goal-5 (Default to Cloud)
as failing because an empty ``memoranexusApiUrl`` previously fell through to
the local daemon path rather than the hosted backend.
"""

from __future__ import annotations

import subprocess
from unittest.mock import patch

import pytest

from lib import daemon
from lib.config import DEFAULT_MEMORANEXUS_API_URL
from lib.daemon import get_api_url


class TestGetApiUrlResolution:
    def test_explicit_url_wins(self):
        config = {"memoranexusApiUrl": "http://my-server:9000", "apiPort": 9077}
        assert get_api_url(config) == "http://my-server:9000"

    def test_empty_url_no_local_server_no_useLocalDaemon_falls_back_to_cloud(self):
        """Goal-5 regression pin: no URL + no daemon opt-in → hosted backend."""
        config = {"memoranexusApiUrl": "", "apiPort": 65535, "useLocalDaemon": False}
        with patch("lib.daemon._check_health", return_value=False):
            assert get_api_url(config) == DEFAULT_MEMORANEXUS_API_URL

    def test_empty_url_with_running_local_server_uses_local(self):
        """Backward-compat: a developer who already started a daemon keeps it."""
        config = {"memoranexusApiUrl": "", "apiPort": 9077, "useLocalDaemon": False}
        with patch("lib.daemon._check_health", return_value=True):
            assert get_api_url(config) == "http://127.0.0.1:9077"

    def test_useLocalDaemon_true_without_allow_daemon_start_still_falls_back(self):
        """Recall path (allow_daemon_start=False) never starts a daemon on its own."""
        config = {"memoranexusApiUrl": "", "apiPort": 65535, "useLocalDaemon": True}
        with patch("lib.daemon._check_health", return_value=False):
            assert get_api_url(config, allow_daemon_start=False) == DEFAULT_MEMORANEXUS_API_URL

    def test_useLocalDaemon_true_with_daemon_start_failure_falls_back_to_cloud(self):
        """If the opt-in daemon start fails, fall back to the hosted backend
        rather than hard-erroring — the plugin should keep working."""
        config = {"memoranexusApiUrl": "", "apiPort": 65535, "useLocalDaemon": True}
        with (
            patch("lib.daemon._check_health", return_value=False),
            patch(
                "lib.daemon._ensure_daemon_running",
                side_effect=RuntimeError("memoranexus-embed not found"),
            ),
        ):
            assert get_api_url(config, allow_daemon_start=True) == DEFAULT_MEMORANEXUS_API_URL

    def test_env_var_MEMORANEXUS_USE_LOCAL_DAEMON_takes_effect(self, monkeypatch):
        """MEMORANEXUS_USE_LOCAL_DAEMON env var is in the load_config override map."""
        from lib.config import load_config

        monkeypatch.setenv("CURSOR_PLUGIN_ROOT", "/nonexistent")
        monkeypatch.setenv("MEMORANEXUS_USE_LOCAL_DAEMON", "true")
        cfg = load_config()
        assert cfg["useLocalDaemon"] is True


class TestEmbedCommandResolution:
    def test_explicit_source_path_takes_priority(self, tmp_path, monkeypatch):
        checkout = tmp_path / "embed"
        checkout.mkdir()
        monkeypatch.setattr(daemon.shutil, "which", lambda name: f"/bin/{name}")
        config = {"embedPackagePath": str(checkout), "allowPackageDownload": True}
        assert daemon._get_embed_command(config) == ["uv", "run", "--directory", str(checkout), "memoranexus-embed"]
        assert daemon._is_embed_available(config)

    def test_monorepo_source_precedes_installed_binary(self, tmp_path, monkeypatch):
        monkeypatch.setattr(daemon, "_local_embed_checkout", lambda: tmp_path)
        monkeypatch.setattr(daemon.shutil, "which", lambda name: f"/bin/{name}")
        assert daemon._get_embed_command({}) == ["uv", "run", "--directory", str(tmp_path), "memoranexus-embed"]

    def test_installed_binary_used_without_checkout(self, monkeypatch):
        monkeypatch.setattr(daemon, "_local_embed_checkout", lambda: None)
        monkeypatch.setattr(
            daemon.shutil,
            "which",
            lambda name: "/bin/memoranexus-embed" if name in {"memoranexus-embed", "/bin/memoranexus-embed"} else None,
        )
        assert daemon._get_embed_command({}) == ["/bin/memoranexus-embed"]
        assert daemon._is_embed_available({})

    def test_no_local_package_never_downloads_without_permission(self, monkeypatch):
        monkeypatch.setattr(daemon, "_local_embed_checkout", lambda: None)
        monkeypatch.setattr(daemon.shutil, "which", lambda name: "/bin/uvx" if name == "uvx" else None)
        for config in ({}, {"embedVersion": "latest"}, {"allowPackageDownload": "false"}):
            with pytest.raises(RuntimeError, match="downloads are disabled"):
                daemon._get_embed_command(config)
            assert not daemon._is_embed_available(config)

    def test_explicit_opt_in_enables_versioned_uvx_and_forwards_permission(self, monkeypatch):
        monkeypatch.setattr(daemon, "_local_embed_checkout", lambda: None)
        monkeypatch.setattr(daemon.shutil, "which", lambda name: "/bin/uvx" if name == "uvx" else None)
        config = {"allowPackageDownload": True, "embedVersion": "1.2.3"}
        assert daemon._get_embed_command(config) == ["uvx", "memoranexus-embed@1.2.3"]
        assert daemon._is_embed_available(config)
        with patch("lib.daemon.subprocess.run", return_value=subprocess.CompletedProcess([], 0)) as run:
            daemon._run_embed(config, ["daemon", "status"])
        assert run.call_args.kwargs["env"]["MEMORANEXUS_EMBED_ALLOW_PACKAGE_DOWNLOAD"] == "1"

    def test_env_var_controls_download_opt_in(self, monkeypatch):
        from lib.config import load_config

        monkeypatch.setattr("lib.config._load_settings_file", lambda *_args: None)
        monkeypatch.setenv("MEMORANEXUS_EMBED_ALLOW_PACKAGE_DOWNLOAD", "true")
        assert load_config()["allowPackageDownload"] is True
        monkeypatch.setenv("MEMORANEXUS_EMBED_ALLOW_PACKAGE_DOWNLOAD", "false")
        assert load_config()["allowPackageDownload"] is False


class TestDocumentIdIsUniquePerRetain:
    """Pin the V2 audit fix: full-session retains used to share document_id=
    session_id and silently dropped earlier turns. Each retain now creates
    a distinct document so multi-turn sessions accumulate."""

    def test_retain_module_constructs_timestamp_suffixed_document_id(self):
        # Light-touch source pin — the document_id derivation is a single
        # f-string that mixes session_id with a millisecond wall clock.
        # We just confirm the source still has the expected shape; the
        # behavioural test is the live E2E retain roundtrip.
        src = open("scripts/retain.py").read()
        assert 'document_id = f"{session_id}-{int(time.time() * 1000)}"' in src
        assert "document_id = session_id" not in src


def test_client_sends_plugin_user_agent():
    from lib.client import USER_AGENT, MemoraNexusClient

    assert USER_AGENT != "memoranexus-cursor/0.0.0"
    assert MemoraNexusClient("http://hs.test")._headers()["User-Agent"] == USER_AGENT
