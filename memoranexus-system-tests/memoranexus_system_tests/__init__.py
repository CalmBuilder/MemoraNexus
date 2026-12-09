"""Support code for the MemoraNexus blackbox system tests.

Nothing here is imported by the product. The package exists so the tests
themselves stay short: they declare what the LLM says, then talk to a real
server through the public client.
"""

from .knowledge import KnowledgeBanks, UploadFile
from .mcp import McpSession, mcp_session
from .reflect import reflect_loop
from .rulebook import ChatRequest, LLMStub, Stubs
from .server import (
    MemoraNexusServer,
    StubServer,
    run_memoranexus_admin,
    start_memoranexus_server,
    start_memoranexus_worker,
    start_stub_server,
)
from .waiting import wait_until_settled

__all__ = [
    "ChatRequest",
    "MemoraNexusServer",
    "KnowledgeBanks",
    "LLMStub",
    "McpSession",
    "mcp_session",
    "StubServer",
    "Stubs",
    "start_memoranexus_server",
    "start_memoranexus_worker",
    "reflect_loop",
    "run_memoranexus_admin",
    "start_stub_server",
    "UploadFile",
    "wait_until_settled",
]
