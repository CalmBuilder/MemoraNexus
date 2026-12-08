"""Shared test fixtures for Cursor MemoraNexus plugin tests."""

import os
import sys

import pytest

# Ensure scripts/lib is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))


@pytest.fixture(autouse=True)
def isolate_user_configuration(monkeypatch, tmp_path):
    """Tests must never read or modify a real Cursor user's configuration."""
    fake_home = tmp_path / "fake-home"
    fake_home.mkdir(mode=0o700)
    expanduser = os.path.expanduser
    monkeypatch.setattr(os.path, "expanduser", lambda path: str(fake_home) if path == "~" else expanduser(path))
    for name in tuple(os.environ):
        if name.startswith("MEMORANEXUS_") or name in ("CURSOR_PLUGIN_ROOT", "CURSOR_PLUGIN_DATA"):
            monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("CURSOR_PLUGIN_DATA", str(tmp_path / "plugin-data"))
    import memoranexus_cursor.cli as cli

    monkeypatch.setattr(cli, "_USER_CONFIG_DIR", fake_home / ".memoranexus")
    monkeypatch.setattr(cli, "_USER_CONFIG_FILE", fake_home / ".memoranexus" / "cursor.json")
