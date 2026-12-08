"""MemoraNexus memory integration for Google ADK agents.

Provides two complementary patterns:

- **Automatic memory** (``MemoraNexusMemoryService``):
  Implements ADK's ``BaseMemoryService``. Pass an instance to
  ``Runner(memory_service=...)`` and sessions are retained on completion,
  with ``search_memory`` queries served from MemoraNexus.

- **Explicit tools** (``create_memoranexus_tools``):
  ADK ``FunctionTool`` wrappers for retain / recall / reflect, so agents can
  call MemoraNexus directly from inside a turn.

Usage::

    from memoranexus_google_adk import MemoraNexusMemoryService, create_memoranexus_tools
"""

from .config import (
    MemoraNexusAdkConfig,
    configure,
    get_config,
    reset_config,
)
from .errors import MemoraNexusError
from .memory import MemoraNexusMemoryService
from .tools import create_memoranexus_tools

__version__ = "0.1.0"

__all__ = [
    "configure",
    "get_config",
    "reset_config",
    "MemoraNexusAdkConfig",
    "MemoraNexusError",
    "MemoraNexusMemoryService",
    "create_memoranexus_tools",
]
