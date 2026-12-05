"""MemoraNexus-Strands: Persistent memory tools for AI agents.

Provides MemoraNexus-backed tool functions for Strands agents,
giving them long-term memory via retain, recall, and reflect tools.

Basic usage::

    from strands import Agent
    from memoranexus_strands import create_memoranexus_tools

    tools = create_memoranexus_tools(
        bank_id="user-123",
        memoranexus_api_url="http://localhost:8888",
        api_key="example-api-key",
    )

    agent = Agent(tools=tools)
    agent("Remember that I prefer dark mode")
"""

from .config import (
    MemoraNexusStrandsConfig,
    configure,
    get_config,
    reset_config,
)
from .errors import MemoraNexusError
from .tools import create_memoranexus_tools, memory_instructions

__version__ = "0.1.0"

__all__ = [
    "configure",
    "get_config",
    "reset_config",
    "MemoraNexusStrandsConfig",
    "MemoraNexusError",
    "create_memoranexus_tools",
    "memory_instructions",
]
