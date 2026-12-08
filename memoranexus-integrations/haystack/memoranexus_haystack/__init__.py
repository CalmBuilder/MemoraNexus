"""MemoraNexus memory integration for Haystack agents.

Provides Haystack-compatible ``Tool`` instances backed by MemoraNexus's
retain/recall/reflect APIs. Use ``create_memoranexus_tools()`` to create
tools for any Haystack ``Agent``.

Usage::

    from memoranexus_haystack import create_memoranexus_tools
    from haystack.components.agents import Agent
    from haystack.components.generators.chat import OpenAIChatGenerator

    tools = create_memoranexus_tools(bank_id="user-123", client=client)
    agent = Agent(chat_generator=OpenAIChatGenerator(), tools=tools)
"""

from .config import (
    MemoraNexusHaystackConfig,
    configure,
    get_config,
    reset_config,
)
from .errors import MemoraNexusError
from .tools import MemoraNexusMemoryWrapper, create_memoranexus_tools

__version__ = "0.1.0"

__all__ = [
    "configure",
    "get_config",
    "reset_config",
    "MemoraNexusHaystackConfig",
    "MemoraNexusError",
    "create_memoranexus_tools",
    "MemoraNexusMemoryWrapper",
]
