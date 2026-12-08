"""MemoraNexus-Pydantic AI: Persistent memory tools for AI agents.

Provides MemoraNexus-backed tools and instructions for Pydantic AI agents,
giving them long-term memory across runs.

Basic usage::

    from memoranexus_client import MemoraNexus
    from memoranexus_pydantic_ai import MemoraNexusMemory
    from pydantic_ai import Agent

    client = MemoraNexus(base_url="http://localhost:8888", api_key="example-api-key")

    agent = Agent(
        "openai:gpt-4o",
        capabilities=[MemoraNexusMemory(client=client, bank_id="user-123")],
    )

    result = await agent.run("What do you remember about my preferences?")
"""

from .config import (
    MemoraNexusPydanticAIConfig,
    configure,
    get_config,
    reset_config,
)
from .errors import MemoraNexusError
from .tools import MemoraNexusMemory, create_memoranexus_tools, memory_instructions

__version__ = "0.1.0"

__all__ = [
    "configure",
    "get_config",
    "reset_config",
    "MemoraNexusPydanticAIConfig",
    "MemoraNexusError",
    "MemoraNexusMemory",
    "create_memoranexus_tools",
    "memory_instructions",
]
