"""MemoraNexus-Claude-Agent-SDK: Persistent memory for Claude agents.

Provides an in-process MCP server with MemoraNexus memory tools and
automatic memory hooks for the Claude Agent SDK.

Basic usage with tools::

    from claude_agent_sdk import query, ClaudeAgentOptions
    from memoranexus_claude_agent_sdk import create_memoranexus_server

    server = create_memoranexus_server(
        bank_id="my-agent",
        memoranexus_api_url="http://localhost:8888",
    )

    async for msg in query(
        prompt="What do you remember about my preferences?",
        options=ClaudeAgentOptions(
            mcp_servers={"memoranexus": server},
            allowed_tools=["mcp__memoranexus__*"],
        ),
    ):
        print(msg)

With automatic memory hooks::

    from memoranexus_claude_agent_sdk import create_memoranexus_server, create_memory_hooks

    server = create_memoranexus_server(bank_id="my-agent", memoranexus_api_url="http://localhost:8888")
    hooks = create_memory_hooks(bank_id="my-agent", memoranexus_api_url="http://localhost:8888")

    async for msg in query(
        prompt="Help me refactor the auth module.",
        options=ClaudeAgentOptions(
            mcp_servers={"memoranexus": server},
            allowed_tools=["mcp__memoranexus__*"],
            hooks=hooks,
        ),
    ):
        print(msg)
"""

from ._version import __version__
from .config import (
    MemoraNexusClaudeAgentSDKConfig,
    configure,
    get_config,
    reset_config,
)
from .errors import MemoraNexusError
from .hooks import MemoryHookConfig, create_memory_hooks
from .tools import create_memoranexus_server, create_memoranexus_tools

__all__ = [
    "__version__",
    "configure",
    "get_config",
    "reset_config",
    "MemoraNexusClaudeAgentSDKConfig",
    "MemoraNexusError",
    "create_memoranexus_server",
    "create_memoranexus_tools",
    "create_memory_hooks",
    "MemoryHookConfig",
]
