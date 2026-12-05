"""MemoraNexus-OpenAI-Agents: Persistent memory tools for OpenAI Agents SDK.

Provides ``FunctionTool`` instances that give OpenAI agents long-term memory
via MemoraNexus's retain/recall/reflect APIs.

Basic usage::

    from memoranexus_client import MemoraNexus
    from memoranexus_openai_agents import create_memoranexus_tools

    client = MemoraNexus(base_url="http://localhost:8888")
    tools = create_memoranexus_tools(client=client, bank_id="user-123")

    agent = Agent(name="assistant", tools=tools)
"""

from ._version import __version__
from .config import (
    MemoraNexusOpenAIAgentsConfig,
    configure,
    get_config,
    reset_config,
)
from .errors import MemoraNexusError
from .tools import create_memoranexus_tools, memory_instructions

__all__ = [
    "__version__",
    "configure",
    "get_config",
    "reset_config",
    "MemoraNexusOpenAIAgentsConfig",
    "MemoraNexusError",
    "create_memoranexus_tools",
    "memory_instructions",
]
