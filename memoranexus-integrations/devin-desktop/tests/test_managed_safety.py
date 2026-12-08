"""Regression tests for shared user-authored rule files; no network required."""

from pathlib import Path

import pytest

from memoranexus_devin_desktop import managed_block as managed
from memoranexus_devin_desktop.cli import main


def _clean_env(monkeypatch):
    for key in ("MEMORANEXUS_API_URL", "MEMORANEXUS_API_TOKEN", "MEMORANEXUS_DEVIN_DESKTOP_BANK_ID"):
        monkeypatch.delenv(key, raising=False)


def _snapshot(root: Path):
    return {str(path.relative_to(root)): path.read_bytes() for path in root.rglob("*") if path.is_file()}


def _write(path):
    managed.upsert(path, "updated")


def _clear(path):
    managed.clear(path)


@pytest.mark.parametrize("operation", [_write, _clear])
@pytest.mark.parametrize(
    "pattern",
    [
        "{begin}\nprivate\n",
        "{end}\nprivate\n",
        "{end}\n{begin}\n",
        "{begin}\n{begin}\n{end}\n{end}\n",
        "{begin}\nfirst\n{end}\n{begin}\nsecond\n{end}\n",
        "inline {begin}\nprivate\n{end}\n",
        "{begin}\nprivate\ninline {end}\n",
        "    {begin}\nprivate\n{end}\n",
        "```\n{begin}\nprivate\n{end}\n```\n",
        "```\nX\u2028```\n{begin}\nprivate\n{end}\n```\n",
        "```\nX\u2029```\n{begin}\nprivate\n{end}\n```\n",
        "```\nX\u0085```\n{begin}\nprivate\n{end}\n```\n",
        "```\rX\u2028```\n{begin}\nprivate\n{end}\n```\n",
        "heading\r```\n{begin}\nprivate\n{end}\n```\n",
        "```\n```\u00a0\n{begin}\nprivate\n{end}\n```\n",
        "```\n```\u2028\n{begin}\nprivate\n{end}\n```\n",
        "```\n```\u2029\n{begin}\nprivate\n{end}\n```\n",
        "```\n```\u0085\n{begin}\nprivate\n{end}\n```\n",
        "```python\nprint('closed')\n```\n{begin}\nprivate\n{end}\n",
        "~~~js\nclosed\n~~~\n{begin}\nprivate\n{end}\n",
        "\ufeff```\n{begin}\nprivate\n{end}\n```\n",
        "<pre>\n{begin}\nprivate\n{end}\n</pre>\n",
        "<script>\n{begin}\nprivate\n{end}\n</script>\n",
        "<style>\n{begin}\nprivate\n{end}\n</style>\n",
        "<textarea>\n{begin}\nprivate\n{end}\n</textarea>\n",
        "<div>\n{begin}\nprivate\n{end}\n</div>\n",
        "<!-- user example\n{begin}\nprivate\n{end}\n-->\n",
        "<![CDATA[\n{begin}\nprivate\n{end}\n]]>\n",
        "<pre>closed example</pre>\n{begin}\nprivate\n{end}\n",
        "{begin}\n<pre>\nprivate\n{end}\n</pre>\n",
    ],
)
def test_ambiguous_markers_leave_exact_bytes_untouched(tmp_path, operation, pattern):
    path = tmp_path / "AGENTS.md"
    original = (
        ("" if pattern.startswith("\ufeff") else "  user before\r\n")
        + pattern.format(begin=managed.BEGIN_MARKER, end=managed.END_MARKER)
        + "    user after with indentation\r\nno final newline"
    ).encode()
    path.write_bytes(original)
    with pytest.raises(managed.MalformedManagedBlockError):
        operation(path)
    assert path.read_bytes() == original


def test_valid_block_roundtrip_preserves_user_bytes_and_line_endings(tmp_path):
    path = tmp_path / "AGENTS.md"
    before = b"    first user line\r\n\r\n"
    after = "    缩进保持\r\nlast line".encode()
    block = (managed.BEGIN_MARKER + "\r\nold rule\r\n" + managed.END_MARKER + "\r\n").encode()
    path.write_bytes(before + block + after)
    _write(path)
    once = path.read_bytes()
    _write(path)
    assert path.read_bytes() == once
    _clear(path)
    assert path.read_bytes() == before + after


def test_no_user_text_deletes_owned_file_on_uninstall(tmp_path):
    path = tmp_path / "AGENTS.md"
    _write(path)
    _clear(path)
    assert not path.exists()


def test_utf8_error_rejects_without_modifying_the_rule_file(tmp_path):
    path = tmp_path / "AGENTS.md"
    raw = b"outside user text: \xff\xfe"
    path.write_bytes(raw)
    with pytest.raises((UnicodeDecodeError, managed.MalformedManagedBlockError)):
        _write(path)
    assert path.read_bytes() == raw


@pytest.mark.parametrize("command", ["init", "uninstall"])
@pytest.mark.parametrize("bad_file", ["global_rules", "global_agents", "project_agents"])
def test_cli_fails_before_any_configuration_changes(tmp_path, monkeypatch, capsys, command, bad_file):
    _clean_env(monkeypatch)
    flags, rules = (
        [
            "--mcp-path",
            str(tmp_path / "mcp.json"),
            "--rules-path",
            str(tmp_path / "project-rules.md"),
            "--global-rules-path",
            str(tmp_path / "global-rules.md"),
            "--cascade-hooks-path",
            str(tmp_path / "hooks.json"),
            "--devin-config-path",
            str(tmp_path / "devin-config.json"),
            "--devin-global-agents-path",
            str(tmp_path / "global-agents.md"),
            "--project-agents-path",
            str(tmp_path / "project-agents.md"),
            "--user-config-path",
            str(tmp_path / "user.json"),
            "--project-dir",
            str(tmp_path),
        ],
        {
            "global_rules": tmp_path / "global-rules.md",
            "global_agents": tmp_path / "global-agents.md",
            "project_agents": tmp_path / "project-agents.md",
        },
    )
    for path in rules.values():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("valid unrelated rule\n", encoding="utf-8")
    bad = rules[bad_file]
    bad.write_text("prefix\n" + managed.BEGIN_MARKER + "\nCANARY - KEEP THIS\n", encoding="utf-8")
    mcp = tmp_path / "mcp.json"
    mcp.write_text('{"keep":true}\n', encoding="utf-8")
    snapshot = _snapshot(tmp_path)
    args = [command, *flags]
    if command == "init":
        args += ["--api-url", "http://localhost:8888", "--bank-id", "test-bank"]
    assert main(args) == 1
    err = capsys.readouterr().err
    assert "Error:" in err and "repair the file" in err and str(bad) in err
    assert _snapshot(tmp_path) == snapshot


def test_print_only_still_writes_nothing_for_ambiguous_file(tmp_path, monkeypatch, capsys):
    _clean_env(monkeypatch)
    flags, rules = (
        [
            "--mcp-path",
            str(tmp_path / "mcp.json"),
            "--rules-path",
            str(tmp_path / "project-rules.md"),
            "--global-rules-path",
            str(tmp_path / "global-rules.md"),
            "--cascade-hooks-path",
            str(tmp_path / "hooks.json"),
            "--devin-config-path",
            str(tmp_path / "devin-config.json"),
            "--devin-global-agents-path",
            str(tmp_path / "global-agents.md"),
            "--project-agents-path",
            str(tmp_path / "project-agents.md"),
            "--user-config-path",
            str(tmp_path / "user.json"),
            "--project-dir",
            str(tmp_path),
        ],
        {
            "global_rules": tmp_path / "global-rules.md",
            "global_agents": tmp_path / "global-agents.md",
            "project_agents": tmp_path / "project-agents.md",
        },
    )
    path = next(iter(rules.values()))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(managed.BEGIN_MARKER + "\nprivate")
    before = _snapshot(tmp_path)
    assert main(["init", "--print-only", "--api-url", "http://localhost:8888", "--bank-id", "test-bank", *flags]) == 0
    assert _snapshot(tmp_path) == before
    capsys.readouterr()


def test_help_uses_local_builtin_default(capsys):
    with pytest.raises(SystemExit) as result:
        main(["init", "--help"])
    assert result.value.code == 0
    output = capsys.readouterr().out
    assert "http://localhost:8888" in output
    assert "for Cloud" not in output


@pytest.mark.parametrize("command", ["init", "uninstall"])
def test_cli_invalid_utf8_stops_before_any_changes(tmp_path, monkeypatch, capsys, command):
    _clean_env(monkeypatch)
    flags, rules = (
        [
            "--mcp-path",
            str(tmp_path / "mcp.json"),
            "--rules-path",
            str(tmp_path / "project-rules.md"),
            "--global-rules-path",
            str(tmp_path / "global-rules.md"),
            "--cascade-hooks-path",
            str(tmp_path / "hooks.json"),
            "--devin-config-path",
            str(tmp_path / "devin-config.json"),
            "--devin-global-agents-path",
            str(tmp_path / "global-agents.md"),
            "--project-agents-path",
            str(tmp_path / "project-agents.md"),
            "--user-config-path",
            str(tmp_path / "user.json"),
            "--project-dir",
            str(tmp_path),
        ],
        {
            "global_rules": tmp_path / "global-rules.md",
            "global_agents": tmp_path / "global-agents.md",
            "project_agents": tmp_path / "project-agents.md",
        },
    )
    path = next(iter(rules.values()))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"user file\xff\xfe")
    before = _snapshot(tmp_path)
    args = [command, *flags]
    if command == "init":
        args += ["--api-url", "http://localhost:8888", "--bank-id", "test-bank"]
    assert main(args) == 1
    assert "invalid UTF-8" in capsys.readouterr().err
    assert _snapshot(tmp_path) == before


@pytest.mark.parametrize("bad_name", ["global_rules", "devin_global_agents", "devin_project_agents"])
def test_library_install_preflights_all_shared_rules(tmp_path, bad_name):
    from memoranexus_devin_desktop.cli import Paths, Resolved, build_install

    paths = Paths(
        mcp=[tmp_path / "mcp.json"],
        rules=tmp_path / "project-rules.md",
        global_rules=tmp_path / "global-rules.md",
        cascade_hooks=tmp_path / "hooks.json",
        devin_config=tmp_path / "devin-config.json",
        devin_global_agents=tmp_path / "global-agents.md",
        devin_project_agents=tmp_path / "project-agents.md",
    )
    getattr(paths, bad_name).write_text(managed.BEGIN_MARKER + "\nkeep\n")
    paths.mcp[0].write_text('{"keep":true}\n')
    resolved = Resolved("http://localhost:8888", None, "global", "project", "test")
    before = _snapshot(tmp_path)
    with pytest.raises(managed.MalformedManagedBlockError):
        build_install(resolved, paths)
    assert _snapshot(tmp_path) == before


def test_utf8_bom_stays_at_start_with_no_existing_block(tmp_path):
    path = tmp_path / "AGENTS.md"
    original = b"\xef\xbb\xbf" + "    用户数据\r\n".encode()
    path.write_bytes(original)
    _write(path)
    assert path.read_bytes().startswith(b"\xef\xbb\xbf" + managed.BEGIN_MARKER.encode())
    _write(path)
    assert path.read_bytes().startswith(b"\xef\xbb\xbf" + managed.BEGIN_MARKER.encode())
    _clear(path)
    assert path.read_bytes() == original


def test_utf8_bom_stays_at_start_with_existing_block(tmp_path):
    path = tmp_path / "AGENTS.md"
    bom = b"\xef\xbb\xbf"
    after = "    用户数据\r\n".encode()
    block = (managed.BEGIN_MARKER + "\r\nold\r\n" + managed.END_MARKER + "\r\n").encode()
    path.write_bytes(bom + block + after)
    _write(path)
    assert path.read_bytes().startswith(bom + managed.BEGIN_MARKER.encode())
    _clear(path)
    assert path.read_bytes() == bom + after


@pytest.mark.parametrize("kind", ["directory", "symlink", "broken_symlink", "fifo", "hardlink"])
@pytest.mark.parametrize("operation", [_write, _clear])
def test_non_regular_rule_path_is_rejected_without_changes(tmp_path, kind, operation):
    import os

    rule = tmp_path / "AGENTS.md"
    if kind == "directory":
        rule.mkdir()
        (rule / "canary").write_text("keep")
    elif kind == "fifo":
        if not hasattr(os, "mkfifo"):
            pytest.skip("Named pipes are unavailable on this platform")
        os.mkfifo(rule)
    elif kind == "hardlink":
        target = tmp_path / "link-target"
        target.write_text("keep")
        try:
            os.link(target, rule)
        except OSError:
            pytest.skip("Hard links are unavailable in this test environment")
    else:
        target = tmp_path / "link-target"
        if kind == "symlink":
            target.write_text("keep")
        try:
            rule.symlink_to(target)
        except OSError:
            pytest.skip("Symbolic links are unavailable in this test environment")
    with pytest.raises(managed.MalformedManagedBlockError):
        operation(rule)
    if kind == "directory":
        assert (rule / "canary").read_text() == "keep"
    elif kind == "symlink":
        assert rule.is_symlink() and rule.resolve().read_text() == "keep"
    elif kind == "broken_symlink":
        assert rule.is_symlink() and not rule.exists()
    elif kind == "hardlink":
        assert rule.read_text() == "keep" and target.read_text() == "keep"
    else:
        assert rule.exists() and not rule.is_file()


@pytest.mark.parametrize(
    "original", [b"<pre>\nUSER CONTENT\n</pre>\r\n", b"```python\nprint('keep')\n```\n", b"~~~\nkeep\n~~~\n"]
)
def test_html_after_the_managed_block_is_preserved(tmp_path, original):
    path = tmp_path / "AGENTS.md"
    path.write_bytes(original)
    _write(path)
    _clear(path)
    assert path.read_bytes() == original


@pytest.mark.parametrize("kind", ["directory", "symlink", "broken_symlink", "hardlink", "fifo"])
@pytest.mark.parametrize("command", ["init", "uninstall"])
@pytest.mark.parametrize("bad_file", ["global_rules", "global_agents", "project_agents"])
def test_cli_nonregular_rules_path_leaves_other_files_untouched(tmp_path, monkeypatch, capsys, kind, command, bad_file):
    _clean_env(monkeypatch)
    flags, rules = (
        [
            "--mcp-path",
            str(tmp_path / "mcp.json"),
            "--rules-path",
            str(tmp_path / "project-rules.md"),
            "--global-rules-path",
            str(tmp_path / "global-rules.md"),
            "--cascade-hooks-path",
            str(tmp_path / "hooks.json"),
            "--devin-config-path",
            str(tmp_path / "devin-config.json"),
            "--devin-global-agents-path",
            str(tmp_path / "global-agents.md"),
            "--project-agents-path",
            str(tmp_path / "project-agents.md"),
            "--user-config-path",
            str(tmp_path / "user.json"),
            "--project-dir",
            str(tmp_path),
        ],
        {
            "global_rules": tmp_path / "global-rules.md",
            "global_agents": tmp_path / "global-agents.md",
            "project_agents": tmp_path / "project-agents.md",
        },
    )
    rule = rules[bad_file]
    if kind == "directory":
        rule.mkdir(parents=True)
        (rule / "canary").write_text("keep")
    elif kind == "fifo":
        import os

        if not hasattr(os, "mkfifo"):
            pytest.skip("Named pipes are unavailable on this platform")
        rule.parent.mkdir(parents=True, exist_ok=True)
        os.mkfifo(rule)
    else:
        rule.parent.mkdir(parents=True, exist_ok=True)
        target = tmp_path / "link-target"
        if kind in ("symlink", "hardlink"):
            target.write_text("keep")
        try:
            if kind == "hardlink":
                import os

                os.link(target, rule)
            else:
                rule.symlink_to(target)
        except OSError:
            pytest.skip("Links are unavailable in this test environment")
    mcp = tmp_path / "mcp.json"
    mcp.write_text('{"keep":true}\n')
    before = _snapshot(tmp_path)
    args = [command, *flags]
    if command == "init":
        args += ["--api-url", "http://localhost:8888", "--bank-id", "test-bank"]
    assert main(args) == 1
    assert "repair the file" in capsys.readouterr().err
    assert _snapshot(tmp_path) == before
    if kind in ("symlink", "broken_symlink"):
        assert rule.is_symlink()


@pytest.mark.parametrize("body", ["Remember `<team>`", "nested " + managed.BEGIN_MARKER])
def test_unsafe_generated_body_never_changes_the_target(tmp_path, body):
    path = tmp_path / "AGENTS.md"
    original = b"USER KEEP\r\n"
    path.write_bytes(original)
    with pytest.raises(managed.MalformedManagedBlockError):
        managed.upsert(path, body)
    assert path.read_bytes() == original


def test_unsafe_generated_body_does_not_create_missing_file(tmp_path):
    path = tmp_path / "AGENTS.md"
    body = "Remember `<team>`"
    with pytest.raises(managed.MalformedManagedBlockError):
        managed.upsert(path, body)
    assert not path.exists()


@pytest.mark.parametrize("which", ["project", "global"])
@pytest.mark.parametrize("local_only", [False, True])
def test_cli_rejects_unsafe_generated_bank_without_writing(tmp_path, monkeypatch, capsys, which, local_only):
    _clean_env(monkeypatch)
    flags = [
        "--mcp-path",
        str(tmp_path / "mcp.json"),
        "--rules-path",
        str(tmp_path / "project-rules.md"),
        "--global-rules-path",
        str(tmp_path / "global-rules.md"),
        "--cascade-hooks-path",
        str(tmp_path / "hooks.json"),
        "--devin-config-path",
        str(tmp_path / "devin-config.json"),
        "--devin-global-agents-path",
        str(tmp_path / "global-agents.md"),
        "--project-agents-path",
        str(tmp_path / "project-agents.md"),
        "--user-config-path",
        str(tmp_path / "user.json"),
        "--project-dir",
        str(tmp_path),
    ]
    (tmp_path / "mcp.json").write_text('{"keep":true}\n')
    before = _snapshot(tmp_path)
    # In local-only mode the global ID is still sent as an HTTP default but is not in a generated rule.
    if which == "global" and local_only:
        pytest.skip("Global rule text is not generated in local-only mode")
    args = [
        "init",
        *flags,
        "--bank-id",
        "<team>" if which == "project" else "safe-project",
        "--global-bank",
        "<team>" if which == "global" else "safe-global",
    ]
    if local_only:
        args.append("--no-global-bank")
    assert main(args) == 1
    assert "Generated rule is ambiguous" in capsys.readouterr().err
    assert _snapshot(tmp_path) == before


@pytest.mark.parametrize("which", ["project", "global"])
def test_library_rejects_unsafe_generated_bank_without_writing(tmp_path, which):
    from memoranexus_devin_desktop.cli import Paths, Resolved, build_install

    paths = Paths(
        mcp=[tmp_path / "mcp.json"],
        rules=tmp_path / "project-rules.md",
        global_rules=tmp_path / "global-rules.md",
        cascade_hooks=tmp_path / "hooks.json",
        devin_config=tmp_path / "devin-config.json",
        devin_global_agents=tmp_path / "global-agents.md",
        devin_project_agents=tmp_path / "project-agents.md",
    )
    paths.mcp[0].write_text('{"keep":true}\n')
    resolved = Resolved(
        "http://localhost:8888",
        None,
        "<team>" if which == "global" else "safe-global",
        "<team>" if which == "project" else "safe-project",
        "test",
    )
    before = _snapshot(tmp_path)
    with pytest.raises(managed.MalformedManagedBlockError):
        build_install(resolved, paths)
    assert _snapshot(tmp_path) == before
