"""Tests for MCP server identity reported via serverInfo."""

from unittest.mock import MagicMock

from memoranexus_api import __version__ as MEMORANEXUS_VERSION
from memoranexus_api.api.mcp import create_mcp_server


def test_mcp_server_reports_memoranexus_version():
    """serverInfo.version should be MemoraNexus's version, not the FastMCP library version."""
    memory = MagicMock()
    server = create_mcp_server(memory, multi_bank=True)
    assert server.version == MEMORANEXUS_VERSION
