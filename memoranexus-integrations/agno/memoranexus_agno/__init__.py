"""MemoraNexus-Agno: Persistent memory tools for AI agents.

Provides a MemoraNexus-backed Toolkit for Agno agents,
giving them long-term memory via retain, recall, and reflect tools.

Basic usage::

    from agno.agent import Agent
    from agno.models.openai import OpenAIChat
    from memoranexus_agno import MemoraNexusTools, memory_instructions

    agent = Agent(
        model=OpenAIChat(id="gpt-4o-mini"),
        tools=[MemoraNexusTools(
            bank_id="user-123",
            memoranexus_api_url="http://localhost:8888",
        )],
        instructions=[memory_instructions(
            bank_id="user-123",
            memoranexus_api_url="http://localhost:8888",
        )],
    )

    agent.print_response("What do you remember about my preferences?")
"""

from .config import (
    MemoraNexusAgnoConfig,
    configure,
    get_config,
    reset_config,
)
from .errors import MemoraNexusError
from .tools import MemoraNexusTools, memory_instructions

__version__ = "0.1.0"

__all__ = [
    "configure",
    "get_config",
    "reset_config",
    "MemoraNexusAgnoConfig",
    "MemoraNexusError",
    "MemoraNexusTools",
    "memory_instructions",
]
