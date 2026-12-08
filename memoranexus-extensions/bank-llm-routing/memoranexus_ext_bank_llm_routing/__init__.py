"""Bank LLM routing extension for the MemoraNexus API server.

Configure the server to load it with::

    MEMORANEXUS_API_LLM_REQUEST_EXTENSION=memoranexus_ext_bank_llm_routing:BankLLMRoutingExtension
"""

from memoranexus_ext_bank_llm_routing.extension import BankLLMRoutingExtension

__all__ = ["BankLLMRoutingExtension"]
