"""MemoraNexus-Pipecat: Persistent memory for voice AI pipelines.

Provides a MemoraNexus-backed FrameProcessor for Pipecat pipelines,
giving them long-term memory via automatic recall and retain.

Basic usage::

    from pipecat.pipeline.pipeline import Pipeline
    from memoranexus_pipecat import MemoraNexusMemoryService

    memory = MemoraNexusMemoryService(
        bank_id="user-123",
        memoranexus_api_url="http://localhost:8888",
    )

    pipeline = Pipeline([
        transport.input(),
        stt_service,
        user_aggregator,
        memory,            # recall before LLM, retain after each turn
        llm_service,
        assistant_aggregator,
        tts_service,
        transport.output(),
    ])
"""

from .config import (
    MemoraNexusPipecatConfig,
    configure,
    get_config,
    reset_config,
)
from .errors import MemoraNexusPipecatError
from .memory import _VERSION as __version__
from .memory import MemoraNexusMemoryService

__all__ = [
    "configure",
    "get_config",
    "reset_config",
    "MemoraNexusPipecatConfig",
    "MemoraNexusPipecatError",
    "MemoraNexusMemoryService",
]
