"""MemoraNexus memory integration for OpenHands (formerly OpenDevin).

Wires the MemoraNexus MCP server into OpenHands' ``config.toml`` and writes a
recall/retain rule into the project's ``AGENTS.md``, so the agent has
``recall``/``retain``/``reflect`` tools and uses them automatically.

CLI::

    memoranexus-openhands init --api-token example-api-key --bank-id my-project
"""

__version__ = "0.1.0"
