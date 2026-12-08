"""MemoraNexus-AutoGen: Persistent memory tools for AutoGen agents.

Provides ``FunctionTool`` instances that give AutoGen agents long-term memory
via MemoraNexus's retain/recall/reflect APIs.

Basic usage::

    from memoranexus_client import MemoraNexus
    from memoranexus_autogen import create_memoranexus_tools

    client = MemoraNexus(base_url="http://localhost:8888")
    tools = create_memoranexus_tools(client=client, bank_id="user-123")

    # Use with an AutoGen AssistantAgent
    agent = AssistantAgent(name="assistant", model_client=model, tools=tools)
"""

from .config import (
    MemoraNexusAutoGenConfig,
    configure,
    get_config,
    reset_config,
)
from .errors import MemoraNexusError
from .tools import create_memoranexus_tools

__version__ = "0.1.0"

__all__ = [
    "configure",
    "get_config",
    "reset_config",
    "MemoraNexusAutoGenConfig",
    "MemoraNexusError",
    "create_memoranexus_tools",
]
