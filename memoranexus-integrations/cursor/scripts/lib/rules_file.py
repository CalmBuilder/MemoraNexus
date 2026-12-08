"""Workaround for Cursor's broken sessionStart ``additionalContext`` path.

Cursor's ``sessionStart`` hook accepts ``additionalContext`` JSON output but
silently drops it before the agent's composer handle is ready — a race
condition acknowledged by Cursor staff (Dean Rie, 2026-04-20 in forum thread
158452) and still present as of Cursor 3.6.31 (verified 2026-06-02). The
documented workaround is to write recalled memories to a workspace
``.cursor/rules/<name>.mdc`` file with ``alwaysApply: true``; the rules engine
reliably injects those into the agent's context.

This module isolates that fallback so ``session_start.py`` stays focused on
the recall flow itself. The hook still emits ``additionalContext`` to stdout
for forward-compat: when Cursor fixes the bug we drop the rules-file write
and the same plugin works on the cleaner native path.

Tracking the upstream bug:
https://forum.cursor.com/t/sessionstart-hook-additional-context-is-never-injected-into-agents-initial-system-context/158452
"""

from __future__ import annotations

import hashlib
import json
import os
import stat
import sys
import tempfile
from typing import Callable, Optional

RULES_FILE_RELPATH = os.path.join(".cursor", "rules", "memoranexus-session.mdc")
GITIGNORE_RELPATH = ".gitignore"
BUG_LINK = (
    "https://forum.cursor.com/t/sessionstart-hook-additional-context-is-never-"
    "injected-into-agents-initial-system-context/158452"
)
# Git ignore patterns use forward slashes on every platform, including Windows.
_GITIGNORE_LINE = "/.cursor/rules/memoranexus-session.mdc"


def _safe_rules_parent(workspace_root: str, create: bool) -> str:
    """Do not follow a workspace rule directory redirected through a symlink."""
    parent = os.path.realpath(workspace_root)
    for name in (".cursor", "rules"):
        parent = os.path.join(parent, name)
        if create:
            try:
                os.mkdir(parent, 0o700)
            except FileExistsError:
                pass
        info = os.lstat(parent)
        if not stat.S_ISDIR(info.st_mode):
            raise OSError(f"Not a real directory: {parent}")
    return parent


def _ownership_file(workspace_root: str, create: bool) -> str:
    """Locate the ownership record in the user's private configuration area.

    CURSOR_PLUGIN_DATA is deliberately not used: it may be controlled by the
    workspace and must not be able to claim ownership of a user's rules.
    """
    # Keep this separate from ~/.memoranexus, which older installations may
    # have created group-writable. Its permissions must not weaken ownership.
    base = os.path.realpath(os.path.expanduser("~"))
    for name in (None, ".memoranexus-cursor-owned-rules"):
        if name is not None:
            base = os.path.join(base, name)
            if create:
                try:
                    os.mkdir(base, 0o700)
                except FileExistsError:
                    pass
        info = os.lstat(base)
        if not stat.S_ISDIR(info.st_mode):
            raise OSError(f"Not a real directory: {base}")
        if os.name != "nt" and (info.st_uid != os.getuid() or info.st_mode & 0o022):
            raise OSError(f"Ownership directory is not private: {base}")
    project = os.path.normcase(os.path.realpath(workspace_root)).encode("utf-8")
    return os.path.join(base, hashlib.sha256(project).hexdigest() + ".json")


def _file_identity(path: str) -> dict:
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(path, flags)
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise OSError("Rule is not a regular file with a single link")
        digest = hashlib.sha256()
        while True:
            chunk = os.read(fd, 65536)
            if not chunk:
                break
            digest.update(chunk)
        current = os.lstat(path)
        if (current.st_dev, current.st_ino) != (info.st_dev, info.st_ino):
            raise OSError("Rule changed while checking ownership")
        return {"device": info.st_dev, "inode": info.st_ino, "sha256": digest.hexdigest()}
    finally:
        os.close(fd)


def _read_ownership(record_path: str) -> dict | None:
    try:
        before = os.lstat(record_path)
        if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1 or before.st_size > 4096:
            return False
        fd = os.open(record_path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
        with os.fdopen(fd, encoding="utf-8") as record_file:
            info = os.fstat(record_file.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                return False
            if (before.st_dev, before.st_ino) != (info.st_dev, info.st_ino):
                return False
            if os.name != "nt" and (info.st_uid != os.getuid() or info.st_mode & 0o077):
                return False
            record = json.load(record_file)
        return record if isinstance(record, dict) else None
    except (OSError, ValueError, TypeError):
        return None


def _is_owned(workspace_root: str, path: str) -> bool:
    try:
        record = _read_ownership(_ownership_file(workspace_root, create=False))
        return record is not None and record == _file_identity(path)
    except OSError:
        return False


def _save_ownership(record_path: str, identity: dict) -> None:
    fd, temporary = tempfile.mkstemp(prefix=".rules-", dir=os.path.dirname(record_path))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as record_file:
            json.dump(identity, record_file)
        os.replace(temporary, record_path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def _warn_unowned(path: str) -> None:
    print(
        f"[MemoraNexus] Preserved existing session rule {path}: it is not "
        "verified as plugin-generated or has been edited. Move or remove it "
        "manually to enable the session rule fallback.",
        file=sys.stderr,
    )


def format_rule_content(memories_formatted: str, preamble: str, current_time: str) -> str:
    """Build the .mdc rules-file body with frontmatter + memory block.

    The frontmatter uses ``alwaysApply: true`` so Cursor injects the content
    into every agent turn within the workspace. The header comment makes the
    file obviously safe to delete if a user stumbles across it.
    """
    return (
        "---\n"
        "description: Session memories recalled by the MemoraNexus plugin. Safe to delete; will be regenerated.\n"
        "alwaysApply: true\n"
        "---\n\n"
        f"<!-- Generated by the memoranexus-cursor sessionStart hook at {current_time}.\n"
        "     Workaround for Cursor's sessionStart additionalContext race condition:\n"
        f"     {BUG_LINK} -->\n\n"
        "<memoranexus_memories>\n"
        f"{preamble}\n"
        f"Current time - {current_time}\n\n"
        f"{memories_formatted}\n"
        "</memoranexus_memories>\n"
    )


def rotate_session_rules(
    workspace_root: Optional[str],
    debug_fn: Optional[Callable[[str], None]] = None,
) -> bool:
    """Remove a prior unmodified plugin-owned rule, preserving unknown files.

    Called at the top of every ``sessionStart`` invocation — if recall later
    returns nothing, the workspace ends up with no rules file rather than
    showing the previous session's memories.
    """
    if not workspace_root:
        return False
    path = os.path.join(workspace_root, RULES_FILE_RELPATH)
    try:
        _safe_rules_parent(workspace_root, create=False)
        if not os.path.lexists(path):
            return False
        if not _is_owned(workspace_root, path):
            _warn_unowned(path)
            return False
        record_path = _ownership_file(workspace_root, create=False)
        expected = _read_ownership(record_path)
        if expected is None:
            _warn_unowned(path)
            return False

        # Move instead of unlinking: an editor may still hold this inode open
        # and write to it after our ownership check. Preserve the moved file in
        # a private recovery directory so those writes can never be destroyed.
        archive_root = os.path.join(os.path.dirname(record_path), "archive")
        try:
            os.mkdir(archive_root, 0o700)
        except FileExistsError:
            pass
        info = os.lstat(archive_root)
        if not stat.S_ISDIR(info.st_mode) or (
            os.name != "nt" and (info.st_uid != os.getuid() or info.st_mode & 0o022)
        ):
            raise OSError(f"Recovery directory is not private: {archive_root}")
        archive_dir = tempfile.mkdtemp(prefix="session-", dir=archive_root)
        archived = os.path.join(archive_dir, "session-rule.preserved")
        try:
            os.rename(path, archived)
        except OSError:
            os.rmdir(archive_dir)
            raise
        try:
            still_owned = _file_identity(archived) == expected
        except OSError:
            still_owned = False
        if not still_owned:
            # Restore a concurrently edited regular file without overwriting a
            # new file at the original path. Keep the archive in all cases.
            try:
                os.link(archived, path, follow_symlinks=False)
            except (OSError, NotImplementedError):
                pass
            print(
                f"[MemoraNexus] A session rule changed during rotation. It was "
                f"preserved at {archived}; check the original path as well.",
                file=sys.stderr,
            )
            return False
        try:
            os.unlink(record_path)
        except OSError:
            pass
        if debug_fn:
            debug_fn(f"Removed stale session rules: {path}; preserved at {archived}")
        return True
    except FileNotFoundError:
        pass
    except OSError as e:
        if debug_fn:
            debug_fn(f"Could not remove session rules at {path}: {e}")
        print(f"[MemoraNexus] Session rule was preserved at {path}: {e}", file=sys.stderr)
    return False


def write_session_rules(
    workspace_root: Optional[str],
    content: str,
    debug_fn: Optional[Callable[[str], None]] = None,
) -> bool:
    """Write the rules file. Returns True on success, False on any failure."""
    if not workspace_root:
        return False
    path = os.path.join(workspace_root, RULES_FILE_RELPATH)
    identity = None
    try:
        _safe_rules_parent(workspace_root, create=True)
        record_path = _ownership_file(workspace_root, create=True)
        if os.path.lexists(path) and not rotate_session_rules(workspace_root, debug_fn):
            return False
        # O_EXCL is essential: never overwrite a file created after the check.
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
        fd = os.open(path, flags, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            f.write(content)
            f.flush()
            info = os.fstat(f.fileno())
        expected = {
            "device": info.st_dev,
            "inode": info.st_ino,
            "sha256": hashlib.sha256(content.encode("utf-8")).hexdigest(),
        }
        if _file_identity(path) != expected:
            raise OSError("Session rule changed during creation")
        identity = expected
        _save_ownership(record_path, identity)
        if debug_fn:
            debug_fn(f"Wrote session rules: {path}")
        return True
    except OSError as e:
        # Never unlink here: an editor may have changed the file after the
        # ownership check or may still hold its inode open for writing.
        if identity is not None:
            print(f"[MemoraNexus] Preserved unverified session rule at {path}.", file=sys.stderr)
        if debug_fn:
            debug_fn(f"Could not write session rules at {path}: {e}")
        print(f"[MemoraNexus] Could not write session rule at {path}: {e}", file=sys.stderr)
        return False


def ensure_gitignored(
    workspace_root: Optional[str],
    debug_fn: Optional[Callable[[str], None]] = None,
) -> bool:
    """Append the rules-file path to the workspace ``.gitignore`` if absent.

    No-op when the workspace is not a git repository (no ``.git`` entry) —
    the rules file is still useful there, just nothing to gitignore against.
    Idempotent: matches either ``/.cursor/rules/memoranexus-session.mdc`` or
    the bare relative form. Returns True only when a line was appended.
    """
    if not workspace_root:
        return False
    git_marker = os.path.join(workspace_root, ".git")
    if not os.path.exists(git_marker):
        return False
    gitignore_path = os.path.join(workspace_root, GITIGNORE_RELPATH)
    try:
        if os.path.islink(gitignore_path):
            raise OSError("Refusing to modify a symbolic-link .gitignore")
        existing = ""
        if os.path.exists(gitignore_path):
            with open(gitignore_path, encoding="utf-8") as f:
                existing = f.read()
        for raw in existing.splitlines():
            stripped = raw.strip()
            if not stripped or stripped.startswith("#"):
                continue
            if stripped in (_GITIGNORE_LINE, _GITIGNORE_LINE.lstrip("/")):
                return False
        # Always start the block on a fresh line.
        sep = "" if existing == "" or existing.endswith("\n") else "\n"
        block = (
            f"{sep}\n# Added by memoranexus-cursor plugin — session rules are regenerated each session.\n"
            f"{_GITIGNORE_LINE}\n"
        )
        with open(gitignore_path, "a", encoding="utf-8") as f:
            f.write(block)
        if debug_fn:
            debug_fn(f"Appended {_GITIGNORE_LINE} to {gitignore_path}")
        return True
    except OSError as e:
        if debug_fn:
            debug_fn(f"Could not update {gitignore_path}: {e}")
        return False
