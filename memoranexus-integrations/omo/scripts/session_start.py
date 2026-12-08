#!/usr/bin/env python3
"""SessionStart hook: health check.

Fires once when an OMO session begins. Verifies the MemoraNexus server
is reachable (cloud or self-hosted).
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from lib.client import MemoraNexusClient
from lib.config import debug_log, load_config


def main():
    config = load_config()

    if not config.get("autoRecall") and not config.get("autoRetain"):
        debug_log(config, "Both autoRecall and autoRetain disabled, skipping session start")
        return

    # Consume stdin
    try:
        hook_input = json.load(sys.stdin)
    except (json.JSONDecodeError, EOFError):
        hook_input = {}

    debug_log(config, f"SessionStart hook, source: {hook_input.get('source', 'unknown')}")

    api_url = config.get("memoranexusApiUrl")
    if not api_url:
        debug_log(config, "No memoranexusApiUrl configured")
        return

    api_token = config.get("memoranexusApiToken")

    try:
        client = MemoraNexusClient(api_url, api_token)
        if client.health_check(timeout=3):
            debug_log(config, f"MemoraNexus server reachable at {api_url}")
        else:
            print(f"[MemoraNexus] Server not reachable at {api_url}", file=sys.stderr)
    except (RuntimeError, ValueError) as e:
        debug_log(config, f"Health check failed: {e}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"[MemoraNexus] SessionStart error: {e}", file=sys.stderr)
        sys.exit(0)
