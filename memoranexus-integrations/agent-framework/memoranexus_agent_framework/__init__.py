"""MemoraNexus memory integration for Microsoft Agent Framework.

Provides ``MemoraNexusProvider``, an Agent Framework ``ContextProvider`` that
automatically recalls relevant memories into an agent's context before each run
and retains the conversation afterward — persistent long-term memory with no MCP
and no tools the model must remember to call.

Usage::

    from agent_framework.openai import OpenAIChatClient
    from memoranexus_agent_framework import MemoraNexusProvider

    agent = OpenAIChatClient().as_agent(
        name="assistant",
        context_providers=[MemoraNexusProvider(bank_id="user-123")],
    )
"""

from .config import (
    MemoraNexusAgentFrameworkConfig,
    configure,
    get_config,
    reset_config,
)
from .errors import MemoraNexusError
from .provider import MemoraNexusProvider

__version__ = "0.1.0"

__all__ = [
    "configure",
    "get_config",
    "reset_config",
    "MemoraNexusAgentFrameworkConfig",
    "MemoraNexusError",
    "MemoraNexusProvider",
]
