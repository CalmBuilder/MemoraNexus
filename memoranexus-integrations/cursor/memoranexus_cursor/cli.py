"""CLI for installing the MemoraNexus Cursor plugin into a project."""

import argparse
import hashlib
import importlib.util
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

# Plugin files to copy (relative to the plugin_data directory).
# Preserves directory structure.
_PLUGIN_FILES = [
    ".cursor-plugin/plugin.json",
    "hooks/hooks.json",
    "rules/memoranexus-memory.mdc",
    "scripts/lib/__init__.py",
    "scripts/lib/bank.py",
    "scripts/lib/client.py",
    "scripts/lib/config.py",
    "scripts/lib/content.py",
    "scripts/lib/daemon.py",
    "scripts/lib/llm.py",
    "scripts/lib/rules_file.py",
    "scripts/lib/state.py",
    "scripts/session_start.py",
    "scripts/retain.py",
    "settings.json",
    "skills/memoranexus-recall/SKILL.md",
]

# Marker used to identify MemoraNexus's own entries when merging/stripping
# project .cursor/hooks.json. Commands point at this install path.
_HOOK_MARKER = ".cursor-plugin/memoranexus-memory"

# Artefacts the sessionStart hook writes into the workspace. Kept in sync with
# scripts/lib/rules_file.py by hand — the CLI deliberately does not import the
# plugin scripts, which ship as data rather than as an importable package.
_SESSION_RULES_RELPATH = Path(".cursor") / "rules" / "memoranexus-session.mdc"
_GITIGNORE_COMMENT = "# Added by memoranexus-cursor plugin — session rules are regenerated each session."
_GITIGNORE_LINE = "/.cursor/rules/memoranexus-session.mdc"

_USER_CONFIG_DIR = Path.home() / ".memoranexus"
_USER_CONFIG_FILE = _USER_CONFIG_DIR / "cursor.json"


def _plugin_data_dir() -> Path:
    """Return the path to the bundled plugin data shipped with this package."""
    return Path(__file__).resolve().parent / "plugin_data"


def _copy_plugin(dest: Path) -> None:
    """Copy plugin files into *dest*, creating directories as needed.

    Aborts if anything is missing from the bundled payload. A partial copy is
    never useful — ``session_start.py`` imports every ``lib/`` module, so a
    single absent file turns each hook invocation into a silent ImportError.
    Reporting "Done!" over an install that copied nothing is how #3864 stayed
    invisible for so long.
    """
    src_root = _plugin_data_dir()
    missing = [rel for rel in _PLUGIN_FILES if not (src_root / rel).exists()]
    if missing:
        print(
            f"Error: bundled plugin payload is incomplete ({len(missing)} of "
            f"{len(_PLUGIN_FILES)} files missing under {src_root}):",
            file=sys.stderr,
        )
        for rel in missing:
            print(f"  - {rel}", file=sys.stderr)
        print(
            "This build is broken. Install the published package "
            "(`pip install memoranexus-cursor`) rather than a source checkout.",
            file=sys.stderr,
        )
        sys.exit(1)

    for rel in _PLUGIN_FILES:
        dst = dest / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_root / rel, dst)


def _scaffold_config(api_url: str | None, api_token: str | None, bank_id: str) -> bool:
    """Create ~/.memoranexus/cursor.json if it does not already exist."""
    if os.path.lexists(_USER_CONFIG_FILE):
        print(f"  Config already exists at {_USER_CONFIG_FILE}, skipping.")
        try:
            if _USER_CONFIG_FILE.is_symlink():
                raise ValueError("config is a symbolic link")
            existing = json.loads(_USER_CONFIG_FILE.read_text(encoding="utf-8"))
            if not isinstance(existing, dict):
                raise ValueError("config is not an object")
            if (api_url is not None and api_url != existing.get("memoranexusApiUrl")) or (
                api_token is not None and api_token != existing.get("memoranexusApiToken")
            ):
                raise ValueError("requested API settings differ from the existing config")
        except (OSError, ValueError):
            print(
                "  MCP setup skipped: the requested connection cannot be reconciled with "
                f"the existing {_USER_CONFIG_FILE}. Hooks use that config and environment overrides.",
                file=sys.stderr,
            )
            return False
        return True

    config: dict = {"bankId": bank_id}
    if api_url:
        config["memoranexusApiUrl"] = api_url
    if api_token:
        config["memoranexusApiToken"] = api_token

    _USER_CONFIG_DIR.mkdir(mode=0o700, parents=True, exist_ok=True)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
    try:
        fd = os.open(_USER_CONFIG_FILE, flags, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(json.dumps(config, indent=2) + "\n")
    except OSError as e:
        print(f"  Config was not created: {e}", file=sys.stderr)
        return False
    print(f"  Created {_USER_CONFIG_FILE}")
    return True


def _load_rules_helper():
    module_path = Path(__file__).resolve().parent / "plugin_data" / "scripts" / "lib" / "rules_file.py"
    if not module_path.is_file():
        module_path = Path(__file__).resolve().parent.parent / "scripts" / "lib" / "rules_file.py"
    spec = importlib.util.spec_from_file_location("_memoranexus_cursor_rules", module_path)
    if spec is None or spec.loader is None:
        raise ImportError("cannot load session rule helper")
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    return helper


def _mcp_signature(entry: dict) -> dict:
    raw = json.dumps(entry, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return {"sha256": hashlib.sha256(raw).hexdigest()}


def _write_json(path: Path, value: dict) -> None:
    """Write to a new temporary file and replace, never following a symlink."""
    fd, temporary = tempfile.mkstemp(prefix=".memoranexus-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(json.dumps(value, indent=2) + "\n")
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def _setup_mcp(project: Path, api_url: str | None, api_token: str | None, bank_id: str) -> None:
    """Write .cursor/mcp.json to connect Cursor to MemoraNexus's MCP endpoint.

    Uses the single-bank MCP endpoint so that recall/retain/reflect tools
    are scoped to the configured bank without requiring a bank_id parameter.
    """
    if not api_url:
        return

    mcp_dir = project / ".cursor"
    mcp_file = mcp_dir / "mcp.json"
    if mcp_dir.is_symlink() or mcp_file.is_symlink():
        print(f"  MCP setup skipped: refusing symbolic link at {mcp_file}", file=sys.stderr)
        return

    # Build the MCP server URL — single-bank endpoint
    mcp_url = f"{api_url.rstrip('/')}/mcp/{bank_id}/"

    # Build the server config
    server_config: dict = {"url": mcp_url}
    if api_token:
        server_config["headers"] = {"Authorization": f"Bearer {api_token}"}

    # Merge with existing mcp.json if present
    existing: dict = {}
    if mcp_file.exists():
        try:
            existing = json.loads(mcp_file.read_text(encoding="utf-8"))
            if not isinstance(existing, dict) or not isinstance(existing.get("mcpServers", {}), dict):
                raise ValueError("expected an object with an mcpServers object")
        except (ValueError, OSError) as e:
            print(f"  MCP setup skipped: cannot safely read {mcp_file}: {e}", file=sys.stderr)
            return

    servers = existing.get("mcpServers", {})
    try:
        helper = _load_rules_helper()
        owner_file = helper._ownership_file(str(project), create=True) + ".mcp"
        if "memoranexus" in servers and helper._read_ownership(owner_file) != _mcp_signature(servers["memoranexus"]):
            print(
                f"  Preserved existing memoranexus MCP entry in {mcp_file}; ownership is unverified.", file=sys.stderr
            )
            return
    except (ImportError, OSError, TypeError, ValueError) as e:
        print(f"  MCP setup skipped: cannot verify entry ownership: {e}", file=sys.stderr)
        return
    servers["memoranexus"] = server_config
    existing["mcpServers"] = servers

    mcp_dir.mkdir(parents=True, exist_ok=True)
    _write_json(mcp_file, existing)
    try:
        helper._save_ownership(owner_file, _mcp_signature(server_config))
    except OSError as e:
        print(f"  MCP entry could not be marked as plugin-owned: {e}", file=sys.stderr)
    print(f"  MCP config written to {mcp_file}")


def _memoranexus_hook_entry(definition: dict) -> bool:
    """True if a hooks.json entry belongs to this plugin install."""
    return _HOOK_MARKER in json.dumps(definition)


def _hook_interpreter() -> str:
    """Interpreter name to invoke the hook scripts with.

    Windows ships ``python.exe`` and has no ``python3`` on PATH, so a
    hardcoded ``python3`` makes every hook a silent no-op there. Cursor runs
    hooks through the shell, so a bare name (resolved off PATH) is what we
    want — not ``sys.executable``, which points at whatever interpreter
    happened to run ``init`` and may live in a throwaway virtualenv.
    """
    return "python" if sys.platform == "win32" else "python3"


def _project_hooks_block() -> dict:
    """Hooks Cursor loads from the project ``.cursor/hooks.json``.

    Paths are workspace-relative so they work without ``CURSOR_PLUGIN_ROOT``
    (which is only set for packages installed under ``~/.cursor/plugins``).

    ``retain.py`` is registered on both ``stop`` and ``sessionEnd``:

    * ``stop`` fires each time an agent loop ends — the granularity that
      periodic auto-retain wants.
    * ``sessionEnd`` fires once when the conversation ends, and carries the
      same ``transcript_path``. It is the final flush.

    Without the flush, every conversation shorter than ``retainEveryNTurns``
    is lost outright: at the default of 10, a seven-turn chat fires ``stop``
    seven times, the turn gate rejects all seven, and nothing is ever stored.

    Both events land in the same script; ``retain.py`` skips a run with no
    new messages since the last retain, so the overlap cannot double-store.
    """
    python = _hook_interpreter()
    return {
        "version": 1,
        "hooks": {
            "sessionStart": [
                {
                    "command": f"{python} {_HOOK_MARKER}/scripts/session_start.py",
                    "timeout": 15,
                }
            ],
            "stop": [
                {
                    "command": f"{python} {_HOOK_MARKER}/scripts/retain.py",
                    "timeout": 15,
                }
            ],
            "sessionEnd": [
                {
                    "command": f"{python} {_HOOK_MARKER}/scripts/retain.py",
                    "timeout": 15,
                }
            ],
        },
    }


def _setup_hooks(project: Path) -> None:
    """Write/merge project ``.cursor/hooks.json`` so Cursor registers the hooks.

    Dropping files under ``.cursor-plugin/`` alone does not register hooks with
    the IDE; Cursor only loads ``.cursor/hooks.json`` (workspace) or
    ``~/.cursor/hooks.json`` (user). Idempotent: existing MemoraNexus entries are
    replaced, other hooks are preserved.
    """
    cursor_dir = project / ".cursor"
    hooks_file = cursor_dir / "hooks.json"
    hooks_block = _project_hooks_block()
    if cursor_dir.is_symlink() or hooks_file.is_symlink():
        print(f"  Hooks setup skipped: refusing symbolic link at {hooks_file}", file=sys.stderr)
        return False

    existing: dict = {}
    if hooks_file.exists():
        try:
            existing = json.loads(hooks_file.read_text(encoding="utf-8"))
            if not isinstance(existing, dict) or not isinstance(existing.get("hooks", {}), dict):
                raise ValueError("expected an object with a hooks object")
            if any(not isinstance(bucket, list) for bucket in existing.get("hooks", {}).values()):
                raise ValueError("each hook event must be a list")
        except (ValueError, OSError) as e:
            print(f"  Hooks setup skipped: cannot safely read {hooks_file}: {e}", file=sys.stderr)
            return False

    existing.setdefault("version", hooks_block.get("version", 1))
    existing.setdefault("hooks", {})

    for event, definitions in hooks_block.get("hooks", {}).items():
        bucket = [d for d in existing["hooks"].get(event, []) if not _memoranexus_hook_entry(d)]
        bucket.extend(definitions)
        existing["hooks"][event] = bucket

    cursor_dir.mkdir(parents=True, exist_ok=True)
    _write_json(hooks_file, existing)
    print(f"  Hooks registered in {hooks_file}")
    return True


def _remove_hooks(project: Path) -> None:
    """Strip this plugin's entries from project ``.cursor/hooks.json``."""
    hooks_file = project / ".cursor" / "hooks.json"
    if hooks_file.is_symlink() or hooks_file.parent.is_symlink() or not hooks_file.exists():
        return
    try:
        data = json.loads(hooks_file.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or not isinstance(data.get("hooks", {}), dict):
            return
        if any(not isinstance(bucket, list) for bucket in data.get("hooks", {}).values()):
            return
    except (ValueError, OSError):
        return

    hooks = data.get("hooks", {})
    changed = False
    for event, definitions in list(hooks.items()):
        kept = [d for d in definitions if not _memoranexus_hook_entry(d)]
        if len(kept) != len(definitions):
            changed = True
        if kept:
            hooks[event] = kept
        else:
            del hooks[event]

    if not changed:
        return

    if hooks:
        data["hooks"] = hooks
        _write_json(hooks_file, data)
        print(f"  Removed memoranexus hooks from {hooks_file}")
    else:
        other_keys = {k for k in data if k not in ("version", "hooks")}
        if other_keys:
            data["hooks"] = {}
            _write_json(hooks_file, data)
            print(f"  Removed memoranexus hooks from {hooks_file}")
        else:
            hooks_file.unlink()
            print(f"  Removed {hooks_file}")


def _remove_session_rules(project: Path) -> None:
    """Delete only an unmodified, verified plugin rule and our ignore block.

    ``sessionStart`` regenerates the rules file on every run, so leaving it
    behind after ``uninstall`` would keep injecting a dead session's memories
    into every agent turn — the file is ``alwaysApply: true``.
    """
    rules_file = project / _SESSION_RULES_RELPATH
    if rules_file.exists() or rules_file.is_symlink():
        try:
            helper = _load_rules_helper()
            if not helper.rotate_session_rules(str(project)):
                return
            print(f"  Removed {rules_file}")
        except (ImportError, OSError) as e:
            print(f"  Preserved {rules_file}: could not verify ownership ({e}).", file=sys.stderr)
            return

    gitignore = project / ".gitignore"
    if gitignore.is_symlink() or not gitignore.exists():
        return
    try:
        lines = gitignore.read_bytes().splitlines(keepends=True)
    except OSError:
        return

    kept = []
    index = 0
    removed = False
    while index < len(lines):
        if (
            not removed
            and lines[index].strip() == _GITIGNORE_COMMENT.encode("utf-8")
            and index + 1 < len(lines)
            and lines[index + 1].strip() == _GITIGNORE_LINE.encode("utf-8")
        ):
            removed = True
            index += 2
        else:
            kept.append(lines[index])
            index += 1
    if len(kept) == len(lines):
        return

    try:
        gitignore.write_bytes(b"".join(kept))
        print(f"  Removed memoranexus entry from {gitignore}")
    except OSError:
        pass


def cmd_init(args: argparse.Namespace) -> None:
    """Install the MemoraNexus plugin into a Cursor project."""
    project = Path(args.project).resolve()
    if not project.is_dir():
        print(f"Error: {project} is not a directory.", file=sys.stderr)
        sys.exit(1)

    dest = project / ".cursor-plugin" / "memoranexus-memory"
    if dest.exists() and not args.force:
        print(f"Plugin already installed at {dest}.")
        print("  Use --force to overwrite.")
        return

    print(f"Installing MemoraNexus plugin into {dest} ...")
    _copy_plugin(dest)
    print("  Plugin files copied.")

    # Register hooks with Cursor IDE (project .cursor/hooks.json).
    # The bundled hooks/hooks.json alone is not enough — Cursor only loads
    # workspace/user hooks.json, not files under .cursor-plugin/.
    hooks_ready = _setup_hooks(project)

    config_matches = _scaffold_config(args.api_url, args.api_token, args.bank_id)

    # Set up MCP for on-demand recall/retain/reflect tools
    if not args.no_mcp and config_matches:
        _setup_mcp(project, args.api_url, args.api_token, args.bank_id)

    print()
    if hooks_ready:
        print("Done! Fully quit and reopen Cursor to activate the plugin.")
    else:
        print("Installation incomplete: fix hooks.json and rerun init --force.", file=sys.stderr)


def cmd_uninstall(args: argparse.Namespace) -> None:
    """Remove the MemoraNexus plugin from a Cursor project."""
    project = Path(args.project).resolve()
    dest = project / ".cursor-plugin" / "memoranexus-memory"
    if not dest.exists():
        print("Plugin not found — nothing to remove.")
        return
    shutil.rmtree(dest)
    print(f"Removed {dest}")

    # Clean up MCP config
    mcp_file = project / ".cursor" / "mcp.json"
    if mcp_file.exists() and not mcp_file.is_symlink() and not mcp_file.parent.is_symlink():
        try:
            mcp_config = json.loads(mcp_file.read_text(encoding="utf-8"))
            if not isinstance(mcp_config, dict) or not isinstance(mcp_config.get("mcpServers", {}), dict):
                raise ValueError("invalid MCP config")
            servers = mcp_config.get("mcpServers", {})
            if "memoranexus" in servers:
                helper = _load_rules_helper()
                owner_file = helper._ownership_file(str(project), create=False) + ".mcp"
                if helper._read_ownership(owner_file) != _mcp_signature(servers["memoranexus"]):
                    print(f"  Preserved unverified memoranexus MCP entry in {mcp_file}.", file=sys.stderr)
                else:
                    del servers["memoranexus"]
                    if servers or any(k != "mcpServers" for k in mcp_config):
                        mcp_config["mcpServers"] = servers
                        _write_json(mcp_file, mcp_config)
                        print(f"  Removed memoranexus from {mcp_file}")
                    else:
                        mcp_file.unlink()
                        print(f"  Removed {mcp_file}")
                    try:
                        os.unlink(owner_file)
                    except OSError:
                        pass
        except (ImportError, ValueError, TypeError, OSError) as e:
            print(f"  Preserved MCP config {mcp_file}: {e}", file=sys.stderr)

    _remove_hooks(project)
    _remove_session_rules(project)


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="memoranexus-cursor",
        description="MemoraNexus memory plugin for Cursor",
    )
    sub = parser.add_subparsers(dest="command")

    # -- init --
    init_p = sub.add_parser("init", help="Install the plugin into a Cursor project")
    init_p.add_argument(
        "project",
        nargs="?",
        default=".",
        help="Path to the Cursor project (default: current directory)",
    )
    init_p.add_argument("--force", action="store_true", help="Overwrite existing installation")
    init_p.add_argument("--api-url", default=None, help="MemoraNexus API URL (e.g. http://localhost:8888)")
    init_p.add_argument("--api-token", default=None, help="MemoraNexus API token")
    init_p.add_argument("--bank-id", default="cursor", help="Memory bank ID (default: cursor)")
    init_p.add_argument("--no-mcp", action="store_true", help="Skip MCP integration setup")
    init_p.set_defaults(func=cmd_init)

    # -- uninstall --
    uninst_p = sub.add_parser("uninstall", help="Remove the plugin from a Cursor project")
    uninst_p.add_argument(
        "project",
        nargs="?",
        default=".",
        help="Path to the Cursor project (default: current directory)",
    )
    uninst_p.set_defaults(func=cmd_uninstall)

    args = parser.parse_args()
    if not hasattr(args, "func"):
        parser.print_help()
        sys.exit(1)
    args.func(args)


if __name__ == "__main__":
    main()
