"""Configuration management for MemoraNexus Cursor plugin.

Loads settings from settings.json (plugin defaults) merged with environment
variable overrides. Follows the same layering as the Claude Code integration.
"""

import json
import os
import sys

# Default URL when no configuration is supplied: a local server on port 8888.
# No managed service is configured. Override with ``memoranexusApiUrl`` or set
# ``useLocalDaemon: True`` to enable the auto-managed local daemon path.
DEFAULT_MEMORANEXUS_API_URL = "http://localhost:8888"

DEFAULTS = {
    # Recall
    "autoRecall": True,
    "recallBudget": "mid",
    "recallMaxTokens": 1024,
    "recallTypes": ["world", "experience"],
    "recallContextTurns": 1,
    "recallMaxQueryChars": 800,
    "recallPromptPreamble": (
        "Relevant memories from past coding sessions (prioritize recent when "
        "conflicting). Only use memories that are directly useful to continue "
        "this conversation; ignore the rest:"
    ),
    # Retain
    "autoRetain": True,
    "retainMode": "full-session",
    "retainEveryNTurns": 10,
    "retainOverlapTurns": 2,
    "retainToolCalls": False,
    "retainContext": "cursor",
    "retainTags": [],
    "retainMetadata": {},
    # Connection
    "memoranexusApiUrl": "",
    "memoranexusApiToken": None,
    "apiPort": 9077,
    "daemonIdleTimeout": 300,
    "embedVersion": "latest",
    "embedPackagePath": None,
    "allowPackageDownload": False,
    # An empty URL falls back to the local default on port 8888. Starting a
    # separate managed daemon remains an explicit opt-in.
    "useLocalDaemon": False,
    # Workaround for Cursor's broken sessionStart additionalContext path.
    # See scripts/lib/rules_file.py for the upstream bug link.
    "useRulesFileFallback": True,
    "appendToGitignore": True,
    # Bank
    "bankId": "cursor",
    "bankIdPrefix": "",
    "dynamicBankId": False,
    "dynamicBankGranularity": ["agent", "project"],
    "bankMission": "",
    "retainMission": None,
    "agentName": "cursor",
    # LLM (for daemon mode)
    "llmProvider": None,
    "llmModel": None,
    "llmApiKeyEnv": None,
    # Misc
    "debug": False,
}

# Map env var names to config keys and their types
ENV_OVERRIDES = {
    "MEMORANEXUS_API_URL": ("memoranexusApiUrl", str),
    "MEMORANEXUS_API_TOKEN": ("memoranexusApiToken", str),
    "MEMORANEXUS_BANK_ID": ("bankId", str),
    "MEMORANEXUS_AGENT_NAME": ("agentName", str),
    "MEMORANEXUS_AUTO_RECALL": ("autoRecall", bool),
    "MEMORANEXUS_AUTO_RETAIN": ("autoRetain", bool),
    "MEMORANEXUS_RETAIN_MODE": ("retainMode", str),
    "MEMORANEXUS_RECALL_BUDGET": ("recallBudget", str),
    "MEMORANEXUS_RECALL_MAX_TOKENS": ("recallMaxTokens", int),
    "MEMORANEXUS_RECALL_MAX_QUERY_CHARS": ("recallMaxQueryChars", int),
    "MEMORANEXUS_RECALL_CONTEXT_TURNS": ("recallContextTurns", int),
    "MEMORANEXUS_API_PORT": ("apiPort", int),
    "MEMORANEXUS_DAEMON_IDLE_TIMEOUT": ("daemonIdleTimeout", int),
    "MEMORANEXUS_EMBED_VERSION": ("embedVersion", str),
    "MEMORANEXUS_EMBED_PACKAGE_PATH": ("embedPackagePath", str),
    "MEMORANEXUS_EMBED_ALLOW_PACKAGE_DOWNLOAD": ("allowPackageDownload", bool),
    "MEMORANEXUS_RETAIN_EVERY_N_TURNS": ("retainEveryNTurns", int),
    "MEMORANEXUS_RETAIN_CONTEXT": ("retainContext", str),
    "MEMORANEXUS_DYNAMIC_BANK_ID": ("dynamicBankId", bool),
    "MEMORANEXUS_BANK_MISSION": ("bankMission", str),
    "MEMORANEXUS_USE_LOCAL_DAEMON": ("useLocalDaemon", bool),
    "MEMORANEXUS_USE_RULES_FILE_FALLBACK": ("useRulesFileFallback", bool),
    "MEMORANEXUS_APPEND_TO_GITIGNORE": ("appendToGitignore", bool),
    "MEMORANEXUS_LLM_PROVIDER": ("llmProvider", str),
    "MEMORANEXUS_LLM_MODEL": ("llmModel", str),
    "MEMORANEXUS_DEBUG": ("debug", bool),
}

# Internal metadata records which endpoint a token was configured for. It is
# never read from a settings file or sent to the server.
_TOKEN_URL_KEY = "_memoranexusTokenApiUrl"


def _merge_settings(config: dict, values: dict) -> None:
    """Merge one configuration layer while keeping its token bound to its URL."""
    values = {k: v for k, v in values.items() if v is not None and k != _TOKEN_URL_KEY}
    config.update(values)
    if "memoranexusApiToken" in values:
        config[_TOKEN_URL_KEY] = config.get("memoranexusApiUrl") or DEFAULT_MEMORANEXUS_API_URL


def get_api_token(config: dict, api_url: str) -> str | None:
    """Return a token only when it belongs to the endpoint actually selected.

    An older token-only configuration is associated with the default local
    endpoint. Configure a URL alongside the token to use another endpoint.
    """
    token = config.get("memoranexusApiToken")
    if not token:
        return None
    token_url = config.get(_TOKEN_URL_KEY) or config.get("memoranexusApiUrl") or DEFAULT_MEMORANEXUS_API_URL
    if isinstance(token_url, str) and isinstance(api_url, str) and token_url.rstrip("/") == api_url.rstrip("/"):
        return token
    print(
        "[MemoraNexus] API token not sent: the selected API address differs "
        "from the address associated with that token. Configure the address "
        "and token together.",
        file=sys.stderr,
    )
    return None


def _cast_env(value: str, typ):
    """Cast environment variable string to target type. Returns None on failure."""
    try:
        if typ is bool:
            return value.strip().lower() in ("true", "1", "yes", "on")
        if typ is int:
            return int(value)
        return value
    except (ValueError, AttributeError):
        return None


def _load_settings_file(path: str, config: dict) -> None:
    """Merge a settings.json file into config in-place. Silently skips if missing."""
    if not os.path.exists(path):
        return
    try:
        with open(path) as f:
            file_config = json.load(f)
        if not isinstance(file_config, dict):
            raise ValueError("settings must be a JSON object")
        _merge_settings(config, file_config)
    except (json.JSONDecodeError, OSError, ValueError) as e:
        debug_log(config, f"Failed to load {path}: {e}")


def load_config() -> dict:
    """Load plugin configuration from settings.json + env overrides.

    Loading order (later entries win):
      1. Built-in defaults
      2. Plugin default settings.json  (CURSOR_PLUGIN_ROOT/settings.json)
      3. User config                   (~/.memoranexus/cursor.json)
      4. Environment variable overrides
    """
    config = dict(DEFAULTS)

    # 1. Plugin default settings.json
    plugin_root = os.environ.get("CURSOR_PLUGIN_ROOT", "")
    if not plugin_root:
        plugin_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    _load_settings_file(os.path.join(plugin_root, "settings.json"), config)

    # 2. User config
    user_config_path = os.path.join(os.path.expanduser("~"), ".memoranexus", "cursor.json")
    _load_settings_file(user_config_path, config)

    # Apply environment variable overrides
    env_settings = {}
    for env_name, (key, typ) in ENV_OVERRIDES.items():
        val = os.environ.get(env_name)
        if val is not None:
            cast_val = _cast_env(val, typ)
            if cast_val is not None:
                env_settings[key] = cast_val
    _merge_settings(config, env_settings)

    return config


def debug_log(config: dict, *args):
    """Log to stderr if debug mode is enabled."""
    if config.get("debug"):
        print("[MemoraNexus]", *args, file=sys.stderr)


def read_hook_input() -> dict:
    """Parse the hook JSON from stdin.

    Cursor on Windows prefixes hook stdin with a UTF-8 BOM, which plain
    ``json.load`` rejects; ``utf-8-sig`` drops it when present.
    """
    return json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
