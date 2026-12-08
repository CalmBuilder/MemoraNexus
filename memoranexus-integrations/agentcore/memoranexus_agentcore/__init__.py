"""
memoranexus-agentcore
===================

Persistent memory for Amazon Bedrock AgentCore Runtime agents using MemoraNexus.

AgentCore Runtime sessions are ephemeral — they terminate on inactivity and
reprovision fresh. This package adds durable cross-session memory so agents
remember users, decisions, and patterns across any number of Runtime sessions.

Quick start:
    from memoranexus_agentcore import MemoraNexusRuntimeAdapter, TurnContext, configure

    configure(
        memoranexus_api_url="http://localhost:8888",
        api_key=os.environ["MEMORANEXUS_API_KEY"],
    )

    adapter = MemoraNexusRuntimeAdapter(agent_name="support-agent")

    # In your AgentCore Runtime handler:
    context = TurnContext(
        runtime_session_id=event["sessionId"],
        user_id=event["userId"],           # from validated auth context
        agent_name="support-agent",
        tenant_id=event.get("tenantId"),
    )

    result = await adapter.run_turn(
        context=context,
        payload={"prompt": user_message},
        agent_callable=my_agent,
    )
"""

from __future__ import annotations

from .adapter import MemoraNexusRuntimeAdapter, RecallPolicy, RetentionPolicy
from .bank import BankResolver, TurnContext, default_bank_resolver
from .config import (
    MemoraNexusAgentCoreConfig,
    configure,
    get_config,
    reset_config,
)
from .errors import BankResolutionError, MemoraNexusAgentCoreError

__version__ = "0.1.0"

__all__ = [
    # Adapter
    "MemoraNexusRuntimeAdapter",
    "RecallPolicy",
    "RetentionPolicy",
    # Identity + bank
    "TurnContext",
    "BankResolver",
    "default_bank_resolver",
    # Configuration
    "configure",
    "get_config",
    "reset_config",
    "MemoraNexusAgentCoreConfig",
    # Errors
    "MemoraNexusAgentCoreError",
    "BankResolutionError",
]
