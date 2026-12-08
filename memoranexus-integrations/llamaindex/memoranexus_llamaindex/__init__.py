"""MemoraNexus memory integration for LlamaIndex agents.

Provides two complementary patterns:

- **Tools** (``MemoraNexusToolSpec``, ``create_memoranexus_tools``):
  Agent-driven memory via LlamaIndex's ``BaseToolSpec``.
  The agent decides when to retain/recall/reflect.

- **Memory** (``MemoraNexusMemory``):
  Automatic memory via LlamaIndex's ``BaseMemory`` interface.
  Messages are stored on ``put()`` and recalled on ``get()``.

Usage::

    from memoranexus_llamaindex import MemoraNexusToolSpec, create_memoranexus_tools
    from memoranexus_llamaindex import MemoraNexusMemory
"""

from .config import (
    MemoraNexusLlamaIndexConfig,
    configure,
    get_config,
    reset_config,
)
from .errors import MemoraNexusError
from .memory import MemoraNexusMemory
from .tools import MemoraNexusToolSpec, create_memoranexus_tools

__version__ = "0.1.2"

__all__ = [
    "configure",
    "get_config",
    "reset_config",
    "MemoraNexusLlamaIndexConfig",
    "MemoraNexusError",
    "MemoraNexusToolSpec",
    "create_memoranexus_tools",
    "MemoraNexusMemory",
]
