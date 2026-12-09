"""Tests for installing the memoranexus CLI (#6532: Windows had no working install path)."""

import subprocess
import sys

import pytest

from aiohttp import web

from memoranexus_embed import __version__, daemon_client

from .http_stub import reply, serve


def test_windows_download_url_matches_release_asset() -> None:
    expected = (
        f"https://github.com/CalmBuilder/MemoraNexus/releases/download/v{__version__}/memoranexus-windows-amd64.exe"
    )
    assert daemon_client.cli_windows_download_url(__version__) == expected
    assert daemon_client.cli_windows_download_url(f"v{__version__}") == expected


def test_windows_install_downloads_exe_into_install_dir(tmp_path, monkeypatch) -> None:
    async def exe(_request: web.Request) -> web.StreamResponse:
        return web.Response(body=b"MZ fake exe")

    install_dir = tmp_path / "home" / ".local" / "bin"
    monkeypatch.setattr(daemon_client, "CLI_INSTALL_DIRS", [install_dir])
    with serve(exe) as stub:
        monkeypatch.setattr(daemon_client, "CLI_RELEASE_BASE_URL", stub.base_url)
        assert daemon_client._install_cli_windows("9.9.9")

    assert stub.paths == ["/v9.9.9/memoranexus-windows-amd64.exe"]
    # find_cli_binary looks for this exact name on Windows.
    assert (install_dir / "memoranexus.exe").read_bytes() == b"MZ fake exe"
    assert list(install_dir.iterdir()) == [install_dir / "memoranexus.exe"]


def test_windows_install_failure_leaves_nothing_behind(tmp_path, monkeypatch, capsys) -> None:
    install_dir = tmp_path / "bin"
    monkeypatch.setattr(daemon_client, "CLI_INSTALL_DIRS", [install_dir])
    with serve(reply(404, text="Not Found")) as stub:
        monkeypatch.setattr(daemon_client, "CLI_RELEASE_BASE_URL", stub.base_url)
        assert not daemon_client._install_cli_windows("9.9.9")

    assert list(install_dir.iterdir()) == []
    err = capsys.readouterr().err
    assert "404" in err
    assert "Download it by hand" in err


def test_posix_installer_failure_shows_undecodable_output(monkeypatch, capsys) -> None:
    def fake_run(*args, **kwargs):
        assert "text" not in kwargs
        return subprocess.CompletedProcess(args, 1, stdout=b"", stderr=b"\xff\xfe curl: (22) 404")

    installer_command = daemon_client.cli_installer_command
    monkeypatch.setattr(daemon_client, "CLI_INSTALLER_URLS", ("https://example.invalid/install.sh",))
    monkeypatch.setattr(
        daemon_client, "cli_installer_command", lambda: installer_command(daemon_client.CLI_INSTALLER_URLS)
    )
    monkeypatch.setattr(subprocess, "run", fake_run)

    assert not daemon_client._install_cli_posix("1.2.1")

    err = capsys.readouterr().err
    assert "exit code 1" in err
    assert "curl: (22) 404" in err


def test_posix_installer_reports_unconfigured_url(monkeypatch, capsys) -> None:
    monkeypatch.setattr(daemon_client, "CLI_INSTALLER_URLS", ())

    assert not daemon_client._install_cli_posix("1.0.0")
    assert "MEMORANEXUS_CLI_INSTALLER_URL" in capsys.readouterr().err


@pytest.mark.skipif(sys.platform != "win32", reason="downloads and runs the real Windows CLI binary")
def test_windows_forwarding_installs_real_cli_and_runs_it(tmp_path, monkeypatch, capfd) -> None:
    """End to end on Windows: no CLI anywhere -> run_cli downloads the release .exe and runs it."""
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    monkeypatch.setattr(daemon_client, "CLI_INSTALL_DIRS", [tmp_path / ".local" / "bin"])
    monkeypatch.setattr("shutil.which", lambda *args, **kwargs: None)
    monkeypatch.setenv("MEMORANEXUS_EMBED_CLI_VERSION", __version__)
    # --version never calls the API; this just keeps run_cli from starting a daemon.
    monkeypatch.setenv("MEMORANEXUS_EMBED_API_URL", "http://127.0.0.1:9")

    exit_code = daemon_client.run_cli(["--version"], config={}, profile="default")

    out = capfd.readouterr().out
    print(out)
    assert exit_code == 0
    assert (tmp_path / ".local" / "bin" / "memoranexus.exe").exists()
    assert __version__ in out
