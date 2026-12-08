"""MemoraNexus-Composio: Persistent memory custom tools for AI agents.

Exposes MemoraNexus's retain, recall, and reflect operations as Composio
in-process custom tools. Each call selects a bank using the Composio context's
``user_id`` or a configured fallback. Bank selection is not authentication or
authorization; the application and server must enforce access separately.

Basic usage::

    from composio import Composio
    from memoranexus_composio import register_memoranexus_tools

    composio = Composio()
    tools = register_memoranexus_tools(
        composio,
        memoranexus_api_url="http://localhost:8888",
        api_key="example-api-key",
    )

    session = composio.create(
        user_id="user-123",  # becomes the MemoraNexus bank_id
        experimental={"custom_tools": tools},
    )
"""

from .config import (
    MemoraNexusComposioConfig,
    configure,
    get_config,
    reset_config,
)
from .errors import MemoraNexusError
from .tools import (
    RecallInput,
    ReflectInput,
    RetainInput,
    memory_instructions,
    register_memoranexus_tools,
)

__version__ = "0.1.0"

__all__ = [
    "configure",
    "get_config",
    "reset_config",
    "MemoraNexusComposioConfig",
    "MemoraNexusError",
    "register_memoranexus_tools",
    "memory_instructions",
    "RetainInput",
    "RecallInput",
    "ReflectInput",
]
