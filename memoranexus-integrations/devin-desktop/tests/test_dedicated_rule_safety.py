"""Protect preexisting project rules without connecting to any service."""

import os
from pathlib import Path

import pytest

from memoranexus_devin_desktop.cli import main
from memoranexus_devin_desktop.rules import (
    SENTINEL,
    UnsafeDedicatedRuleError,
    clear_rule,
    render_rule,
    write_rule,
)


def _snapshot(root: Path):
    return {str(path.relative_to(root)): path.read_bytes() for path in root.rglob("*") if path.is_file()}


def _flags(root: Path):
    return [
        "--mcp-path",
        str(root / "mcp.json"),
        "--rules-path",
        str(root / "project-rule.md"),
        "--global-rules-path",
        str(root / "global-rules.md"),
        "--cascade-hooks-path",
        str(root / "hooks.json"),
        "--devin-config-path",
        str(root / "devin-config.json"),
        "--devin-global-agents-path",
        str(root / "global-agents.md"),
        "--project-agents-path",
        str(root / "project-agents.md"),
        "--user-config-path",
        str(root / "user.json"),
        "--project-dir",
        str(root),
    ]


def _clear_env(monkeypatch):
    for key in (
        "MEMORANEXUS_API_URL",
        "MEMORANEXUS_API_TOKEN",
        "MEMORANEXUS_DEVIN_DESKTOP_BANK_ID",
        "MEMORANEXUS_DEVIN_DESKTOP_GLOBAL_BANK",
    ):
        monkeypatch.delenv(key, raising=False)


@pytest.mark.parametrize(
    "content",
    [
        b"USER CONTENT WITHOUT SENTINEL\r\n",
        ("USER CONTENT\n" + SENTINEL + "\nUSER'S ADDITION\n").encode(),
        (render_rule("project", "global") + "\nUSER'S ADDITION\n").encode(),
        render_rule("project", "global").replace("Use what's relevant", "Use MY CUSTOM TEXT").encode(),
        b"USER DATA\xff\xfe",
    ],
)
def test_init_refuses_user_owned_or_modified_file_without_mutation(tmp_path, content):
    path = tmp_path / "project-rule.md"
    path.write_bytes(content)
    with pytest.raises(UnsafeDedicatedRuleError):
        write_rule(path, "another-project", "another-global")
    assert path.read_bytes() == content


@pytest.mark.parametrize(
    "content",
    [
        ("USER CONTENT\n" + SENTINEL + "\nUSER'S ADDITION\n").encode(),
        (render_rule("project", "global") + "\nUSER'S ADDITION\n").encode(),
        render_rule("project", "global").replace("Use what's relevant", "Use MY CUSTOM TEXT").encode(),
        b"USER DATA \xff " + SENTINEL.encode(),
    ],
)
def test_uninstall_refuses_unrecognized_sentinel_file_without_mutation(tmp_path, content):
    path = tmp_path / "project-rule.md"
    path.write_bytes(content)
    with pytest.raises(UnsafeDedicatedRuleError):
        clear_rule(path)
    assert path.read_bytes() == content


def test_uninstall_leaves_a_foreign_unmarked_file_intact(tmp_path):
    path = tmp_path / "project-rule.md"
    content = b"USER DATA WITHOUT MARKER\r\n"
    path.write_bytes(content)
    clear_rule(path)
    assert path.read_bytes() == content


@pytest.mark.parametrize("old_global", ["global", None])
@pytest.mark.parametrize("newline", ["\n", "\r\n"])
def test_complete_known_template_can_be_updated_and_removed(tmp_path, old_global, newline):
    path = tmp_path / "project-rule.md"
    raw = render_rule("old-project", old_global).replace("\n", newline).encode()
    path.write_bytes(raw)
    write_rule(path, "new-project", "new-global")
    assert path.read_text() == render_rule("new-project", "new-global")
    clear_rule(path)
    assert not path.exists()


@pytest.mark.parametrize("bad_bank", ["bank`with-backtick", "bank\nwith-newline"])
def test_generated_rule_must_also_be_recognizable_before_write(tmp_path, bad_bank):
    path = tmp_path / "project-rule.md"
    with pytest.raises(UnsafeDedicatedRuleError):
        write_rule(path, bad_bank, "global")
    assert not path.exists()


@pytest.mark.parametrize("command", ["init", "uninstall"])
def test_cli_refuses_modified_file_before_modifying_other_config(tmp_path, monkeypatch, capsys, command):
    _clear_env(monkeypatch)
    rule = tmp_path / "project-rule.md"
    rule.write_text(render_rule("old-project", "old-global") + "\nKEEP USER TEXT\n")
    (tmp_path / "mcp.json").write_text('{"keep":true}\n')
    before = _snapshot(tmp_path)
    args = [command, *_flags(tmp_path)]
    if command == "init":
        args += ["--api-url", "http://localhost:8888", "--bank-id", "new-project"]
    assert main(args) == 1
    assert "not an exact recognized generated file" in capsys.readouterr().err
    assert _snapshot(tmp_path) == before


@pytest.mark.parametrize("which", ["project", "global"])
def test_cli_checks_generated_rule_before_modifying_any_config(tmp_path, monkeypatch, capsys, which):
    _clear_env(monkeypatch)
    (tmp_path / "mcp.json").write_text('{"keep":true}\n')
    before = _snapshot(tmp_path)
    args = [
        "init",
        *_flags(tmp_path),
        "--api-url",
        "http://localhost:8888",
        "--bank-id",
        "project`bad" if which == "project" else "project",
        "--global-bank",
        "global`bad" if which == "global" else "global",
    ]
    assert main(args) == 1
    assert "cannot be safely identified" in capsys.readouterr().err
    assert _snapshot(tmp_path) == before


@pytest.mark.parametrize("kind", ["directory", "symlink", "hardlink"])
@pytest.mark.parametrize("command", ["init", "uninstall"])
def test_cli_rejects_linked_or_nonregular_rule_before_modifying_other_config(
    tmp_path, monkeypatch, capsys, kind, command
):
    _clear_env(monkeypatch)
    rule, target = tmp_path / "project-rule.md", tmp_path / "target.md"
    if kind == "directory":
        rule.mkdir()
        (rule / "keep").write_text("USER")
    else:
        target.write_text(render_rule("project", "global"))
        try:
            if kind == "symlink":
                rule.symlink_to(target)
            else:
                os.link(target, rule)
        except OSError:
            pytest.skip("Links are unavailable in this test environment")
    (tmp_path / "mcp.json").write_text('{"keep":true}\n')
    before = _snapshot(tmp_path)
    args = [command, *_flags(tmp_path)]
    if command == "init":
        args += ["--api-url", "http://localhost:8888", "--bank-id", "project"]
    assert main(args) == 1
    assert "inspect it first" in capsys.readouterr().err
    assert _snapshot(tmp_path) == before
