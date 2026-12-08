"""A fenced, sentinel-marked block we own inside a file we share with the user.

Several targets are Markdown files the user may also author (Cascade's
``global_rules.md``, Devin Local's ``AGENTS.md``). We only manage a fenced
``<!-- MEMORANEXUS:BEGIN -->`` … ``<!-- MEMORANEXUS:END -->`` block at the top and
never touch the rest, so update/removal is idempotent.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Tuple

BEGIN_MARKER = "<!-- MEMORANEXUS:BEGIN -->"
END_MARKER = "<!-- MEMORANEXUS:END -->"


class MalformedManagedBlockError(ValueError):
    """Raised when a shared file's managed markers cannot be safely paired."""


def _block_bounds(text: str) -> tuple[int, int] | None:
    """Locate one complete standalone block, or reject ambiguous marker text."""
    begins = text.count(BEGIN_MARKER)
    ends = text.count(END_MARKER)
    if begins == 0 and ends == 0:
        return None
    if begins != 1 or ends != 1:
        raise MalformedManagedBlockError("Expected one matching pair of MemoraNexus markers; repair the file first")
    begin = text.find(BEGIN_MARKER)
    end = text.find(END_MARKER)
    # The marker may be example text inside raw HTML or a multiline comment.
    # Avoid guessing HTML block boundaries: conservatively reject HTML-like text
    # before or within the candidate block (the BEGIN marker itself is excluded).
    before_end = text[:begin] + text[begin + len(BEGIN_MARKER) : end]
    if re.search(r"<[A-Za-z!/?]", before_end):
        raise MalformedManagedBlockError("HTML-like content makes markers ambiguous; repair the file first")
    if "```" in before_end or "~~~" in before_end:
        raise MalformedManagedBlockError("Code-fence text makes markers ambiguous; repair the file first")
    begin_line = text.rfind("\n", 0, begin) + 1
    begin_line_end = text.find("\n", begin)
    end_line = text.rfind("\n", 0, end) + 1
    end_line_end = text.find("\n", end)
    begin_text = text[begin_line : begin_line_end if begin_line_end != -1 else len(text)].rstrip("\r")
    if begin_line == 0:
        begin_text = begin_text.removeprefix("\ufeff")
    if (
        begin >= end
        or begin_text != BEGIN_MARKER
        or text[end_line : end_line_end if end_line_end != -1 else len(text)].rstrip("\r") != END_MARKER
    ):
        raise MalformedManagedBlockError("MemoraNexus markers must be standalone lines in order; repair the file first")
    return begin_line, end_line_end + 1 if end_line_end != -1 else len(text)


def _read_shared(path: Path) -> str:
    # Avoid universal-newline conversion; unrelated user content keeps its line endings.
    with path.open("r", encoding="utf-8", newline="") as stream:
        return stream.read()


def _write_shared(path: Path, text: str) -> None:
    with path.open("w", encoding="utf-8", newline="") as stream:
        stream.write(text)


def validate_rule_file(path: Path) -> None:
    """Fail before editing any related configuration if this file is ambiguous."""
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise MalformedManagedBlockError(f"{path}: expected a regular, non-symlink rules file; repair the file first")
    if path.is_file():
        if path.stat().st_nlink > 1:
            raise MalformedManagedBlockError(f"{path}: rules file has multiple hard links; repair the file first")
        try:
            _block_bounds(_read_shared(path))
        except MalformedManagedBlockError as exc:
            raise MalformedManagedBlockError(f"{path}: {exc}") from exc
        except UnicodeDecodeError as exc:
            raise MalformedManagedBlockError(f"{path}: invalid UTF-8; repair the file first") from exc


def render_block(body: str) -> str:
    """Wrap ``body`` in our fenced markers (no trailing newline)."""
    return f"{BEGIN_MARKER}\n{body.strip()}\n{END_MARKER}"


def validate_rule_body(body: str) -> None:
    """Reject generated blocks that our conservative parser could not later remove."""
    try:
        _block_bounds(render_block(body) + "\n")
    except MalformedManagedBlockError as exc:
        raise MalformedManagedBlockError("Generated rule is ambiguous; choose a different bank ID") from exc


def strip_block(text: str) -> str:
    """Remove one managed block without changing the surrounding user text."""
    bounds = _block_bounds(text)
    if bounds is None:
        return text
    start, end = bounds
    prefix = "\ufeff" if start == 0 and text.startswith("\ufeff") else text[:start]
    return prefix + text[end:]


def upsert(path: Path, body: str) -> Tuple[str, int]:
    """Write/replace our managed block at the top of ``path``.

    Preserves any user content below it. Returns ``(action, size)`` where
    ``action`` is ``created``/``updated``/``unchanged`` and ``size`` is the new
    file length (for callers that enforce a cap).
    """
    validate_rule_file(path)
    existing = _read_shared(path) if path.is_file() else ""
    had_block = BEGIN_MARKER in existing
    base = strip_block(existing)
    block = render_block(body)
    bom = "\ufeff" if base.startswith("\ufeff") else ""
    user_content = base[len(bom) :]
    new_text = f"{bom}{block}\n{user_content}"
    _block_bounds(new_text)

    if had_block and existing == new_text:
        action = "unchanged"
    elif path.is_file():
        action = "updated"
    else:
        action = "created"

    path.parent.mkdir(parents=True, exist_ok=True)
    _write_shared(path, new_text)
    return action, len(new_text)


def clear(path: Path) -> None:
    """Remove our managed block; delete the file if nothing else remains."""
    validate_rule_file(path)
    if not path.is_file():
        return
    existing = _read_shared(path)
    if BEGIN_MARKER not in existing and END_MARKER not in existing:
        return
    stripped = strip_block(existing)
    if stripped:
        _write_shared(path, stripped)
    else:
        path.unlink()


def has(path: Path) -> bool:
    """Whether our managed block is present in ``path``."""
    return path.is_file() and BEGIN_MARKER in path.read_text(encoding="utf-8")
