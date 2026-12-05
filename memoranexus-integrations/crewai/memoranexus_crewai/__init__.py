"""MemoraNexus-CrewAI: Persistent memory for AI agent crews.

Provides a MemoraNexus-backed Storage implementation for CrewAI's
ExternalMemory system, giving your crews long-term memory across runs.

Basic usage::

    from memoranexus_crewai import configure, MemoraNexusStorage
    from crewai.memory.external.external_memory import ExternalMemory
    from crewai import Crew

    configure(
        memoranexus_api_url="http://localhost:8888",
        api_key="example-api-key",
    )

    crew = Crew(
        agents=[...],
        tasks=[...],
        external_memory=ExternalMemory(
            storage=MemoraNexusStorage(bank_id="my-crew")
        ),
    )

Per-agent banks::

    storage = MemoraNexusStorage(
        bank_id="crew-shared",
        per_agent_banks=True,
    )
"""

from .config import (
    MemoraNexusCrewAIConfig,
    configure,
    get_config,
    reset_config,
)
from .errors import MemoraNexusError
from .storage import MemoraNexusStorage
from .tools import MemoraNexusReflectTool

__version__ = "0.1.0"

__all__ = [
    "configure",
    "get_config",
    "reset_config",
    "MemoraNexusCrewAIConfig",
    "MemoraNexusStorage",
    "MemoraNexusReflectTool",
    "MemoraNexusError",
]
