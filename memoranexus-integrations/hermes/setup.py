"""`hermes memory setup` wizard for the MemoraNexus provider (``post_setup``)."""

from __future__ import annotations

import contextlib
import json
import os
import sys
from pathlib import Path
from urllib.parse import urlsplit

from agent.secret_scope import get_secret
from hermes_cli.secret_prompt import masked_secret_prompt

from . import templates as _hs_templates
from .embedded import _embedded_profile_env_path, _load_simple_env, _materialize_embedded_profile_env
from .settings import (
    _DEFAULT_API_URL,
    _DEFAULT_IDLE_TIMEOUT,
    _DEFAULT_LOCAL_URL,
    _DEFAULT_TIMEOUT,
    _MIN_CLIENT_VERSION,
    _PROVIDER_DEFAULT_MODELS,
)

_MODE_VALUES = ["local_external", "local_embedded", "cloud"]
_MODE_ITEMS = [
    ("Local External", "Connect to an existing MemoraNexus instance"),
    # Measured from the resolved wheel set: 482 MB on macOS arm64, 3.2 GB on Linux x86_64
    # (the CUDA wheels torch pulls there). "~200MB" was wrong by 1.5x / 16x.
    ("Local Embedded", "Run MemoraNexus locally (downloads 0.5-3 GB, needs LLM key)"),
    ("Remote server", "Connect to your own endpoint; no managed cloud is configured"),
]


def _secret_prompt(label: str) -> str:
    """Masked prompt on a TTY; plain readline when stdin is piped."""
    sys.stdout.write(label)
    sys.stdout.flush()
    return masked_secret_prompt("") if sys.stdin.isatty() else sys.stdin.readline().strip()


def _select(title: str, items: list, values: list, current) -> str | None:
    """Curses pick from *values*, defaulting to *current*; None when cancelled."""
    from hermes_cli.memory_setup import _CANCELLED, _curses_select, _print_cancelled_setup

    default = values.index(current) if current in values else 0
    idx = _curses_select(title, items, default=default, cancel_returns=_CANCELLED)
    if idx == _CANCELLED:
        _print_cancelled_setup()
        return None
    return values[idx]


def _write_env(env_path: Path, env_writes: dict) -> None:
    """Update keys in place (BOM-tolerant read: a Notepad BOM would glue U+FEFF onto
    the first key and duplicate the line), append the rest."""
    env_path.parent.mkdir(parents=True, exist_ok=True)
    existing = env_path.read_text(encoding="utf-8-sig").splitlines() if env_path.exists() else []
    updated = set()
    new_lines = []
    for line in existing:
        key = line.split("=", 1)[0].strip() if "=" in line and not line.startswith("#") else None
        new_lines.append(f"{key}={env_writes[key]}" if key in env_writes else line)
        updated.add(key)
    new_lines.extend(f"{k}={v}" for k, v in env_writes.items() if k not in updated)
    env_path.write_text("\n".join(new_lines) + "\n", encoding="utf-8")


def _prompt_embedded_llm(llm_provider: str, provider_config: dict, env_writes: dict, hermes_env: Path) -> None:
    """local_embedded wizard step: endpoint (openai_compatible only), model, LLM key."""
    if llm_provider == "openai_compatible":
        existing_base_url = provider_config.get("llm_base_url", "")
        prompt = "  LLM endpoint URL (e.g. http://192.168.1.10:8080/v1)" + (
            f" [{existing_base_url}]" if existing_base_url else ""
        )
        if val := input(prompt + ": ").strip():
            provider_config["llm_base_url"] = val
    elif llm_provider == "openrouter":
        provider_config["llm_base_url"] = "https://openrouter.ai/api/v1"
    current_model = provider_config.get("llm_model") or _PROVIDER_DEFAULT_MODELS.get(llm_provider, "gpt-6-luna")
    val = input(f"  LLM model [{current_model}]: ").strip()
    provider_config["llm_model"] = val or current_model
    llm_key = _secret_prompt("  LLM API key: ")
    env_writes["MEMORANEXUS_LLM_API_KEY"] = llm_key or _load_simple_env(hermes_env).get("MEMORANEXUS_LLM_API_KEY", "")


def _check_mode_dependencies(mode: str) -> None:
    """Report whether what this mode needs in-process is importable.

    There is nothing to install here any more. Every mode needs only ``memoranexus-sdk`` plus,
    for local_embedded, ``memoranexus-embed`` — both declared in this plugin's ``pyproject.toml``
    and installed with the plugin. The MemoraNexus server is no longer a dependency of this venv:
    local_embedded starts it as a separate process (an installed ``memoranexus-api`` binary, else
    ``uvx memoranexus-api``), which is what makes the mode installable on package-manager Hermes at
    all — ``memoranexus-all`` cannot resolve against Hermes' pinned extras.
    """
    from .embedded import _check_local_runtime, _local_runtime_hint

    if mode != "local_embedded":
        print("  ✓ Dependencies up to date")
        return
    status = _check_local_runtime()
    if status.available:
        print("  ✓ Dependencies up to date")
        print("  The MemoraNexus server runs as a separate process; first use downloads it if needed.")
        return
    print(f"  ⚠ Missing from this environment: {status.reason}")
    print(f" {_local_runtime_hint(status.reason).strip()}")


def run_setup(provider, hermes_home: str, config: dict) -> None:
    """Interactive wizard. Installs nothing: dependencies arrive through Hermes' package manager."""
    from hermes_cli.config import save_config

    from . import _load_config

    print("\n  Configuring MemoraNexus memory:\n")

    # The file itself, never provider._config: that one has this chat's chats entry merged in.
    existing_config = _load_config()
    if not isinstance(existing_config, dict):
        existing_config = {}

    mode = _select("  Select mode", _MODE_ITEMS, _MODE_VALUES, existing_config.get("mode"))
    if mode is None:
        return
    provider_config: dict = dict(existing_config, mode=mode)
    env_writes: dict = {}
    hermes_env = Path(hermes_home) / ".env"

    llm_provider = ""
    if mode == "local_embedded":
        llm_items = [(p, f"default model: {m}") for p, m in _PROVIDER_DEFAULT_MODELS.items()]
        llm_provider = _select(
            "  Select LLM provider", llm_items, list(_PROVIDER_DEFAULT_MODELS), provider_config.get("llm_provider")
        )
        if llm_provider is None:
            return
        provider_config["llm_provider"] = llm_provider

    print("\n  Checking dependencies...")
    _check_mode_dependencies(mode)

    if mode == "cloud":
        print("\n  Use a server endpoint and any API key supplied by its operator. No managed cloud is configured.\n")
        current_url = (
            provider_config.get("api_url")
            or provider_config.get("apiUrl")
            or get_secret("MEMORANEXUS_API_URL", "")
            or ""
        )
        hint = f" [{current_url}]" if current_url else ""
        url = input(f"  API URL (required){hint}: ").strip() or current_url
        try:
            parsed = urlsplit(url)
            valid_url = parsed.scheme in {"http", "https"} and bool(parsed.hostname)
        except ValueError:
            valid_url = False
        if not valid_url:
            print("  Cloud mode requires an explicit HTTP(S) API URL; setup cancelled.")
            return
        provider_config["api_url"] = url
        existing_key = (
            provider_config.get("apiKey")
            or provider_config.get("api_key")
            or get_secret("MEMORANEXUS_API_KEY", "")
            or ""
        )
        masked = f"...{existing_key[-4:]}" if len(existing_key) > 4 else "set"
        api_key = _secret_prompt(f"  API key (current: {masked}, blank to keep): " if existing_key else "  API key: ")
        if not (api_key or existing_key):
            print("  Cloud mode requires an API key; setup cancelled.")
            return
        if api_key:
            env_writes["MEMORANEXUS_API_KEY"] = api_key
    elif mode == "local_external":
        val = input(f"  MemoraNexus API URL [{_DEFAULT_LOCAL_URL}]: ").strip()
        provider_config["api_url"] = val or _DEFAULT_LOCAL_URL
        if api_key := _secret_prompt("  API key (optional, blank to skip): "):
            env_writes["MEMORANEXUS_API_KEY"] = api_key
    else:
        _prompt_embedded_llm(llm_provider, provider_config, env_writes, hermes_env)

    provider_config.setdefault("bank_id", "hermes")
    provider_config.setdefault("recall_budget", "mid")
    # Preserve explicit 0 timeouts instead of treating them as blank.
    timeouts = [("timeout", "MEMORANEXUS_TIMEOUT", _DEFAULT_TIMEOUT)]
    if mode == "local_embedded":
        timeouts.append(("idle_timeout", "MEMORANEXUS_IDLE_TIMEOUT", _DEFAULT_IDLE_TIMEOUT))
    for key, env_key, default in timeouts:
        value = provider_config.get(key)
        provider_config[key] = value = default if value is None else value
        env_writes[env_key] = str(value)
    config["memory"]["provider"] = "memoranexus"
    save_config(config)
    provider.save_config(provider_config, hermes_home)
    if env_writes:
        _write_env(hermes_env, env_writes)

    # Starter template (best-effort) only where the API is reachable now
    # (local_embedded's daemon isn't up).
    if _hs_templates.supported_for_mode(mode):
        from hermes_cli.memory_setup import _CANCELLED, _curses_select

        default_url = _DEFAULT_LOCAL_URL if mode == "local_external" else _DEFAULT_API_URL
        _hs_templates.run_template_step(
            api_url=provider_config.get("api_url") or default_url,
            bank_id=provider_config.get("bank_id", "hermes"),
            api_key=env_writes.get("MEMORANEXUS_API_KEY") or os.environ.get("MEMORANEXUS_API_KEY", "") or None,
            select=_curses_select,
            cancelled=_CANCELLED,
        )

    if mode == "local_embedded":
        materialized_config = dict(provider_config)
        with contextlib.suppress(Exception):
            materialized_config = json.loads(
                (Path(hermes_home) / "memoranexus" / "config.json").read_text(encoding="utf-8-sig")
            )
        llm_api_key = (
            env_writes.get("MEMORANEXUS_LLM_API_KEY", "")
            or _load_simple_env(hermes_env).get("MEMORANEXUS_LLM_API_KEY", "")
            or _load_simple_env(_embedded_profile_env_path(materialized_config)).get("MEMORANEXUS_API_LLM_API_KEY", "")
        )
        _materialize_embedded_profile_env(materialized_config, llm_api_key=llm_api_key or None)

    print(f"\n  ✓ MemoraNexus memory configured ({mode} mode)")
    if env_writes:
        print("  API keys saved to .env")
    print("\n  Start a new session to activate.\n")
