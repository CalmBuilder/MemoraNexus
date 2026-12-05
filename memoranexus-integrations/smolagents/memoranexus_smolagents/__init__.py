"""MemoraNexus-SmolAgents: Persistent memory tools for AI agents.

Provides MemoraNexus-backed Tool subclasses for SmolAgents agents,
giving them long-term memory via retain, recall, and reflect tools.

Basic usage::

    from smolagents import CodeAgent, HfApiModel
    from memoranexus_smolagents import create_memoranexus_tools

    tools = create_memoranexus_tools(
        bank_id="user-123",
        memoranexus_api_url="http://localhost:8888",
        api_key="example-api-key",
    )

    agent = CodeAgent(
        tools=tools,
        model=HfApiModel(),
    )

    agent.run("Remember that I prefer dark mode")
"""

from .config import (
    MemoraNexusSmolAgentsConfig,
    configure,
    get_config,
    reset_config,
)
from .errors import MemoraNexusError
from .tools import (
    MemoraNexusRecallTool,
    MemoraNexusReflectTool,
    MemoraNexusRetainTool,
    create_memoranexus_tools,
    memory_instructions,
)

__version__ = "0.1.0"

__all__ = [
    "configure",
    "get_config",
    "reset_config",
    "MemoraNexusSmolAgentsConfig",
    "MemoraNexusError",
    "MemoraNexusRetainTool",
    "MemoraNexusRecallTool",
    "MemoraNexusReflectTool",
    "create_memoranexus_tools",
    "memory_instructions",
]
