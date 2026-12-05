"""Configuration management for MemoraNexus OMO plugin.

Loads settings from settings.json (plugin defaults) merged with environment
variable overrides.

Cloud-first: defaults to http://localhost:8888.
Set MEMORANEXUS_API_URL to use a self-hosted instance instead.
"""

import json
import os
import sys

DEFAULTS = {
    # Recall
    "autoRecall": True,
    "recallBudget": "mid",
    "recallMaxTokens": 1024,
    "recallTypes": ["world", "experience"],
    "recallContextTurns": 1,
    "recallMaxQueryChars": 800,
    "recallRoles": ["user", "assistant"],
    "recallPromptPreamble": (
        "Relevant memories from past conversations (prioritize recent when "
        "conflicting). Only use memories that are directly useful to continue "
        "this conversation; ignore the rest:"
    ),
    # Retain
    "autoRetain": True,
    "retainMode": "full-session",
    "retainRoles": ["user", "assistant"],
    "retainEveryNTurns": 10,
    "retainOverlapTurns": 2,
    "retainToolCalls": False,
    "retainContext": "omo",
    "retainTags": [],
    "retainMetadata": {},
    "recallAdditionalBanks": [],
    # Connection — cloud by default
    "memoranexusApiUrl": "http://localhost:8888",
    "memoranexusApiToken": None,
    "requestTimeoutSeconds": None,
    # Bank
    "bankId": None,
    "bankIdPrefix": "",
    "dynamicBankId": False,
    "dynamicBankGranularity": ["agent", "project"],
    "bankMission": "",
    "retainMission": None,
    "agentName": "omo",
    "resolveWorktrees": True,
    "directoryBankMap": {},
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
    "MEMORANEXUS_REQUEST_TIMEOUT_SECONDS": ("requestTimeoutSeconds", int),
    "MEMORANEXUS_DYNAMIC_BANK_ID": ("dynamicBankId", bool),
    "MEMORANEXUS_BANK_MISSION": ("bankMission", str),
    "MEMORANEXUS_DEBUG": ("debug", bool),
}


def _cast_env(value: str, typ):
    """Cast environment variable string to target type. Returns None on failure."""
    try:
        if typ is bool:
            return value.lower() in ("true", "1", "yes")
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
        config.update({k: v for k, v in file_config.items() if v is not None})
    except (json.JSONDecodeError, OSError) as e:
        debug_log(config, f"Failed to load {path}: {e}")


def load_config() -> dict:
    """Load plugin configuration from settings.json + env overrides.

    Loading order (later entries win):
      1. Built-in defaults (cloud URL pre-set)
      2. Plugin default settings.json  (PLUGIN_ROOT/settings.json)
      3. User config                   (~/.memoranexus/omo.json)
      4. Environment variable overrides
    """
    config = dict(DEFAULTS)

    # 1. Plugin default settings.json
    plugin_root = os.environ.get("PLUGIN_ROOT", "")
    if not plugin_root:
        plugin_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    _load_settings_file(os.path.join(plugin_root, "settings.json"), config)

    # 2. User config — stable, version-independent
    user_config_path = os.path.join(os.path.expanduser("~"), ".memoranexus", "omo.json")
    _load_settings_file(user_config_path, config)

    # Apply environment variable overrides
    for env_name, (key, typ) in ENV_OVERRIDES.items():
        val = os.environ.get(env_name)
        if val is not None:
            cast_val = _cast_env(val, typ)
            if cast_val is not None:
                config[key] = cast_val

    return config


def debug_log(config: dict, *args):
    """Log to stderr if debug mode is enabled."""
    if config.get("debug"):
        print("[MemoraNexus]", *args, file=sys.stderr)
