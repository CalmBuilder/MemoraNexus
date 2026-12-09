"""Tests for the Cursor sessionStart rules-file workaround.

The workaround module writes a workspace .cursor/rules/memoranexus-session.mdc
file because Cursor's native sessionStart additionalContext path is broken.
These tests pin the on-disk shape (frontmatter, rotation behaviour, gitignore
handling) so the bug fix is mechanical when Cursor restores the native path.
"""

from __future__ import annotations

import os
import hashlib
import json
from pathlib import Path
from unittest import mock

import pytest

from scripts.lib.rules_file import (
    GITIGNORE_RELPATH,
    RULES_FILE_RELPATH,
    ensure_gitignored,
    format_rule_content,
    rotate_session_rules,
    write_session_rules,
)


class TestFormatRuleContent:
    def test_includes_frontmatter_with_alwaysApply(self):
        out = format_rule_content("body", "preamble", "2026-06-02 12:00 UTC")
        # alwaysApply: true is what makes Cursor's rules engine inject this
        # file at every turn — pin it exactly.
        assert out.startswith("---\n")
        assert "alwaysApply: true\n" in out
        # frontmatter terminates before the body
        assert "---\n\n<!--" in out

    def test_includes_bug_link_so_future_readers_understand_purpose(self):
        out = format_rule_content("body", "preamble", "now")
        assert "forum.cursor.com" in out
        assert "158452" in out  # the staff-acknowledged thread

    def test_wraps_memories_in_memoranexus_memories_block(self):
        out = format_rule_content("MEMORY_TEXT", "PREAMBLE_TEXT", "T")
        assert "<memoranexus_memories>" in out
        assert "</memoranexus_memories>" in out
        assert "PREAMBLE_TEXT" in out
        assert "MEMORY_TEXT" in out
        # The pre/post-amble appear inside, not duplicated outside
        before, _, after = out.partition("<memoranexus_memories>")
        assert "MEMORY_TEXT" not in before
        assert "MEMORY_TEXT" in after


class TestRotateSessionRules:
    def test_removes_our_unchanged_file(self, tmp_path):
        target = tmp_path / RULES_FILE_RELPATH
        assert write_session_rules(str(tmp_path), "stale")
        rotate_session_rules(str(tmp_path))
        assert not target.exists()

    def test_preserves_unknown_rule(self, tmp_path, capsys):
        target = tmp_path / RULES_FILE_RELPATH
        target.parent.mkdir(parents=True)
        target.write_text("user rule")
        rotate_session_rules(str(tmp_path))
        assert target.read_text() == "user rule"
        assert "Preserved existing session rule" in capsys.readouterr().err

    def test_preserves_edited_plugin_rule(self, tmp_path):
        target = tmp_path / RULES_FILE_RELPATH
        assert write_session_rules(str(tmp_path), "generated")
        target.write_text("user edited this")
        rotate_session_rules(str(tmp_path))
        assert target.read_text() == "user edited this"

    def test_workspace_cannot_claim_a_user_rule_using_plugin_data(self, tmp_path, monkeypatch):
        target = tmp_path / RULES_FILE_RELPATH
        target.parent.mkdir(parents=True)
        content = format_rule_content("user memory", "user preamble", "now")
        target.write_text(content)
        info = target.stat()
        forged_dir = tmp_path / "workspace-controlled-state"
        forged_dir.mkdir()
        project_hash = hashlib.sha256(os.path.normcase(os.path.realpath(tmp_path)).encode()).hexdigest()
        (forged_dir / f"{project_hash}.json").write_text(
            json.dumps(
                {"device": info.st_dev, "inode": info.st_ino, "sha256": hashlib.sha256(content.encode()).hexdigest()}
            )
        )
        monkeypatch.setenv("CURSOR_PLUGIN_DATA", str(forged_dir))
        assert not rotate_session_rules(str(tmp_path))
        assert target.read_text() == content

    def test_edit_after_ownership_check_is_preserved(self, tmp_path, capsys):
        import scripts.lib.rules_file as module

        target = tmp_path / RULES_FILE_RELPATH
        assert write_session_rules(str(tmp_path), "generated")
        original_check = module._is_owned

        def concurrent_edit(workspace, path):
            owned = original_check(workspace, path)
            target.write_text("user edited between check and rotation")
            return owned

        with mock.patch.object(module, "_is_owned", side_effect=concurrent_edit):
            assert not rotate_session_rules(str(tmp_path))
        assert target.read_text() == "user edited between check and rotation"
        assert "changed during rotation" in capsys.readouterr().err

    def test_editor_holding_old_file_can_still_save_to_recovery_copy(self, tmp_path):
        target = tmp_path / RULES_FILE_RELPATH
        assert write_session_rules(str(tmp_path), "generated")
        with target.open("r+", encoding="utf-8") as editor:
            assert rotate_session_rules(str(tmp_path))
            editor.seek(0)
            editor.write("late edit")
            editor.truncate()
            editor.flush()
        recovery = tmp_path / "fake-home" / ".memoranexus-cursor-owned-rules" / "archive"
        copies = list(recovery.glob("session-*/session-rule.preserved"))
        assert len(copies) == 1
        assert copies[0].read_text() == "late edit"

    def test_cross_filesystem_rotation_leaves_original_file(self, tmp_path):
        target = tmp_path / RULES_FILE_RELPATH
        assert write_session_rules(str(tmp_path), "generated")
        with mock.patch("os.rename", side_effect=OSError("cross-device move")):
            assert not rotate_session_rules(str(tmp_path))
        assert target.read_text() == "generated"

    def test_no_op_when_file_missing(self, tmp_path):
        # Must not raise — stale-file delete is best-effort
        rotate_session_rules(str(tmp_path))
        # nothing to assert; passing without exception is success

    def test_no_op_when_workspace_root_is_falsy(self):
        rotate_session_rules("")
        rotate_session_rules(None)

    def test_logs_through_debug_fn(self, tmp_path):
        target = tmp_path / RULES_FILE_RELPATH
        assert write_session_rules(str(tmp_path), "stale")
        seen: list[str] = []
        rotate_session_rules(str(tmp_path), debug_fn=seen.append)
        assert any("Removed stale" in m for m in seen)


class TestWriteSessionRules:
    def test_creates_parent_dirs_and_writes_content(self, tmp_path):
        wrote = write_session_rules(str(tmp_path), "RULE_BODY")
        assert wrote is True
        path = tmp_path / RULES_FILE_RELPATH
        assert path.exists()
        assert path.read_text() == "RULE_BODY"

    def test_preserves_existing_file(self, tmp_path, capsys):
        path = tmp_path / RULES_FILE_RELPATH
        path.parent.mkdir(parents=True)
        path.write_text("OLD")
        assert not write_session_rules(str(tmp_path), "NEW")
        assert path.read_text() == "OLD"
        assert "Preserved existing session rule" in capsys.readouterr().err

    def test_updates_our_unchanged_file(self, tmp_path):
        path = tmp_path / RULES_FILE_RELPATH
        assert write_session_rules(str(tmp_path), "OLD")
        assert write_session_rules(str(tmp_path), "NEW")
        assert path.read_text() == "NEW"

    def test_preserves_symlink_and_target(self, tmp_path):
        target = tmp_path / "user.txt"
        target.write_text("user content")
        path = tmp_path / RULES_FILE_RELPATH
        path.parent.mkdir(parents=True)
        path.symlink_to(target)
        assert not write_session_rules(str(tmp_path), "NEW")
        rotate_session_rules(str(tmp_path))
        assert path.is_symlink()
        assert target.read_text() == "user content"

    def test_preserves_hardlinked_edited_rule(self, tmp_path):
        path = tmp_path / RULES_FILE_RELPATH
        assert write_session_rules(str(tmp_path), "OLD")
        linked = tmp_path / "user.txt"
        os.link(path, linked)
        assert not write_session_rules(str(tmp_path), "NEW")
        rotate_session_rules(str(tmp_path))
        assert path.read_text() == linked.read_text() == "OLD"

    def test_will_not_follow_symlinked_rules_directory(self, tmp_path):
        outside = tmp_path / "outside"
        outside.mkdir()
        (tmp_path / ".cursor").mkdir()
        (tmp_path / ".cursor" / "rules").symlink_to(outside, target_is_directory=True)
        assert not write_session_rules(str(tmp_path), "NEW")
        assert list(outside.iterdir()) == []

    def test_changed_file_during_creation_is_not_claimed(self, tmp_path):
        import scripts.lib.rules_file as module

        path = tmp_path / RULES_FILE_RELPATH
        original = module._file_identity

        def replace_content(candidate):
            path.write_text("user changed it")
            return original(candidate)

        with mock.patch.object(module, "_file_identity", side_effect=replace_content):
            assert not write_session_rules(str(tmp_path), "generated")
        assert path.read_text() == "user changed it"
        assert not rotate_session_rules(str(tmp_path))

    def test_ownership_write_failure_preserves_the_rule(self, tmp_path, capsys):
        import scripts.lib.rules_file as module

        with mock.patch.object(module, "_save_ownership", side_effect=OSError("record write failed")):
            assert not write_session_rules(str(tmp_path), "generated")
        path = tmp_path / RULES_FILE_RELPATH
        assert path.read_text() == "generated"
        assert "Preserved unverified session rule" in capsys.readouterr().err

    def test_returns_false_when_workspace_root_is_falsy(self):
        assert write_session_rules("", "x") is False
        assert write_session_rules(None, "x") is False

    def test_returns_false_and_logs_on_write_error(self, tmp_path):
        seen: list[str] = []
        # Force mkdir to raise — simulates a read-only workspace
        with mock.patch("os.mkdir", side_effect=OSError("read-only")):
            wrote = write_session_rules(str(tmp_path), "BODY", debug_fn=seen.append)
        assert wrote is False
        assert any("Could not write" in m for m in seen)


class TestEnsureGitignored:
    def _init_git_dir(self, root: Path) -> None:
        """Minimal '.git' marker — ensure_gitignored only checks existence."""
        (root / ".git").mkdir()

    def test_skips_when_not_a_git_repo(self, tmp_path):
        # No .git → no need to gitignore against anything
        appended = ensure_gitignored(str(tmp_path))
        assert appended is False
        assert not (tmp_path / GITIGNORE_RELPATH).exists()

    def test_appends_when_file_does_not_exist(self, tmp_path):
        self._init_git_dir(tmp_path)
        appended = ensure_gitignored(str(tmp_path))
        assert appended is True
        text = (tmp_path / GITIGNORE_RELPATH).read_text()
        assert "/.cursor/rules/memoranexus-session.mdc" in text
        # Includes a human-readable explanation
        assert "memoranexus-cursor" in text

    def test_appends_when_existing_gitignore_lacks_entry(self, tmp_path):
        self._init_git_dir(tmp_path)
        gitignore = tmp_path / GITIGNORE_RELPATH
        gitignore.write_text("node_modules/\n.env\n")
        appended = ensure_gitignored(str(tmp_path))
        assert appended is True
        text = gitignore.read_text()
        # Existing content is preserved
        assert "node_modules/" in text
        assert ".env" in text
        # Plus our pattern
        assert "/.cursor/rules/memoranexus-session.mdc" in text

    def test_idempotent_when_entry_already_present(self, tmp_path):
        self._init_git_dir(tmp_path)
        gitignore = tmp_path / GITIGNORE_RELPATH
        gitignore.write_text("/.cursor/rules/memoranexus-session.mdc\n")
        before = gitignore.read_text()
        appended = ensure_gitignored(str(tmp_path))
        assert appended is False
        assert gitignore.read_text() == before

    def test_idempotent_when_bare_relative_form_is_present(self, tmp_path):
        # Some users write `.cursor/rules/memoranexus-session.mdc` without the
        # leading slash; that's still a valid gitignore match — don't dupe.
        self._init_git_dir(tmp_path)
        gitignore = tmp_path / GITIGNORE_RELPATH
        gitignore.write_text(".cursor/rules/memoranexus-session.mdc\n")
        appended = ensure_gitignored(str(tmp_path))
        assert appended is False

    def test_handles_existing_file_without_trailing_newline(self, tmp_path):
        self._init_git_dir(tmp_path)
        gitignore = tmp_path / GITIGNORE_RELPATH
        gitignore.write_text(".env")  # no trailing newline
        ensure_gitignored(str(tmp_path))
        text = gitignore.read_text()
        # Pattern lives on its own line, not glued to the prior entry
        assert ".env/" not in text  # didn't get smashed together
        assert "/.cursor/rules/memoranexus-session.mdc" in text

    def test_returns_false_when_workspace_root_is_falsy(self):
        assert ensure_gitignored("") is False
        assert ensure_gitignored(None) is False
