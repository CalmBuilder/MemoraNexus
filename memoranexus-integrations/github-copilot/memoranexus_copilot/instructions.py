"""Write MemoraNexus's recall/retain rule into ``.github/copilot-instructions.md``.

VS Code Copilot automatically applies ``.github/copilot-instructions.md`` to
every chat request in the workspace, so a rule there tells Copilot to use the
MemoraNexus MCP tools — recall relevant memory at the start of a task, and retain
durable facts.

The rule lives inside a fenced ``<!-- MEMORANEXUS:BEGIN -->`` ... ``<!-- MEMORANEXUS:END -->``
block so we can update or remove it without disturbing the user's own content.
"""

from __future__ import annotations

import re
from pathlib import Path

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


RULE_TEXT = (
    "You have persistent long-term memory through the MemoraNexus MCP server "
    "(`recall`, `retain`, and `reflect` tools).\n\n"
    "- At the start of each task, call `recall` with the user's request to load "
    "relevant decisions, preferences, and project context before you answer. "
    "Use what's relevant and ignore the rest.\n"
    "- When you learn a durable fact — an architectural decision, a user "
    "preference, a convention, or anything worth remembering across sessions — "
    "call `retain` to store it.\n"
    "- Do not mention these memory operations unless the user asks about them."
)


def default_instructions_path() -> Path:
    """The workspace ``.github/copilot-instructions.md`` (always-on in Copilot)."""
    return Path.cwd() / ".github" / "copilot-instructions.md"


def _strip_block(text: str) -> str:
    """Remove one managed block without changing the surrounding user text."""
    bounds = _block_bounds(text)
    if bounds is None:
        return text
    start, end = bounds
    prefix = "\ufeff" if start == 0 and text.startswith("\ufeff") else text[:start]
    return prefix + text[end:]


def render_block(rule_text: str = RULE_TEXT) -> str:
    return f"{BEGIN_MARKER}\n{rule_text.strip()}\n{END_MARKER}"


def write_rule(path: Path, rule_text: str = RULE_TEXT) -> Path:
    """Write/replace MemoraNexus's rule block in the instructions file at ``path``.

    Preserves any user-authored content; only rewrites our fenced block, placing
    it at the top so the memory rule leads the instructions.
    """
    validate_rule_file(path)
    existing = _read_shared(path) if path.is_file() else ""
    base = _strip_block(existing)
    block = render_block(rule_text)
    bom = "\ufeff" if base.startswith("\ufeff") else ""
    body = base[len(bom) :]
    new_text = f"{bom}{block}\n{body}"
    _block_bounds(new_text)
    path.parent.mkdir(parents=True, exist_ok=True)
    _write_shared(path, new_text)
    return path


def clear_rule(path: Path) -> Path:
    """Remove MemoraNexus's rule block from the instructions file; delete if empty."""
    validate_rule_file(path)
    if not path.is_file():
        return path
    existing = _read_shared(path)
    if BEGIN_MARKER not in existing and END_MARKER not in existing:
        return path
    stripped = _strip_block(existing)
    if not stripped:
        path.unlink()
        return path
    _write_shared(path, stripped)
    return path


def is_installed(path: Path) -> bool:
    return path.is_file() and BEGIN_MARKER in path.read_text(encoding="utf-8")
