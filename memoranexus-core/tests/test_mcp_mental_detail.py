"""MCP detail regression using only synthetic rows, with no network or database."""

import asyncio
import json
import socket

import pytest
from fastmcp import FastMCP

from memoranexus_api.engine.memory_engine import MemoryEngine
from memoranexus_api.mcp_tools import MCPToolsConfig, _register_get_mental_model


class SyntheticMemory:
    def __init__(self):
        self.calls = []

    async def get_mental_model(self, *, bank_id, mental_model_id, detail, request_context):
        self.calls.append((bank_id, mental_model_id, detail, request_context))
        row = {
            "id": mental_model_id,
            "bank_id": bank_id,
            "name": "synthetic model",
            "tags": ["synthetic"],
            "last_refreshed_at": None,
            "last_memory_seen_at": None,
            "created_at": None,
            "source_query": "synthetic query",
            "max_tokens": 42,
            "trigger": {},
            "content": "synthetic body",
            "reflect_response": {"text": "synthetic response"},
            "structured_content": {"synthetic": True},
        }
        return MemoryEngine._row_to_mental_model(None, row, detail=detail)


def _registered_tool(multi_bank):
    memory = SyntheticMemory()
    server = FastMCP("synthetic-test")
    config = MCPToolsConfig(bank_id_resolver=lambda: "session-bank", include_bank_id_param=multi_bank)
    _register_get_mental_model(server, memory, config)
    tools = {
        key.split(":")[1].split("@")[0]: value
        for key, value in server._local_provider._components.items()
        if key.startswith("tool:")
    }
    return tools["get_mental_model"], memory


def _invoke(tool, multi_bank, detail=None):
    args = {"mental_model_id": "synthetic-mm"}
    if detail is not None:
        args["detail"] = detail
    if multi_bank:
        args["bank_id"] = "other-bank"
    result = asyncio.run(tool.fn(**args))
    if multi_bank:
        assert isinstance(result, str)
        return json.loads(result)
    assert isinstance(result, dict)
    return result


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def blocked(*args, **kwargs):
        raise AssertionError("network access is not allowed in this test")

    monkeypatch.setattr(socket.socket, "connect", blocked)


@pytest.mark.parametrize("multi_bank", [False, True])
@pytest.mark.parametrize(
    "detail,engine_detail,has_content,has_response",
    [
        ("basic", "metadata", False, False),
        ("metadata", "metadata", False, False),
        ("content", "content", True, False),
        ("full", "full", True, True),
        (None, "full", True, True),
    ],
)
def test_supported_detail_preserves_expected_fields_and_bank(
    multi_bank, detail, engine_detail, has_content, has_response
):
    tool, memory = _registered_tool(multi_bank)
    result = _invoke(tool, multi_bank, detail)
    assert "error" not in result
    assert result["bank_id"] == ("other-bank" if multi_bank else "session-bank")
    assert result["id"] == "synthetic-mm"
    assert len(memory.calls) == 1
    assert memory.calls[0][2] == engine_detail
    assert ("content" in result) is has_content
    assert ("source_query" in result) is has_content
    assert ("reflect_response" in result) is has_response
    assert ("structured_content" in result) is has_response


@pytest.mark.parametrize("multi_bank", [False, True])
@pytest.mark.parametrize("invalid", ["config", "metdata", "Basic", "", "full "])
def test_unknown_detail_returns_error_without_reading_model(multi_bank, invalid):
    tool, memory = _registered_tool(multi_bank)
    result = _invoke(tool, multi_bank, invalid)
    assert "error" in result
    assert "detail" in result["error"].lower()
    assert "content" not in result
    assert memory.calls == []


@pytest.mark.parametrize("multi_bank", [False, True])
@pytest.mark.parametrize("detail", ["basic", "metdata"])
def test_mcp_call_tool_response_requires_checking_error_payload(multi_bank, detail):
    memory = SyntheticMemory()
    server = FastMCP("synthetic-protocol-test")
    config = MCPToolsConfig(bank_id_resolver=lambda: "session-bank", include_bank_id_param=multi_bank)
    _register_get_mental_model(server, memory, config)
    result = asyncio.run(server.call_tool("get_mental_model", {"mental_model_id": "synthetic-mm", "detail": detail}))
    payload = json.loads(result.content[0].text)
    assert result.is_error is False  # Existing MCP convention: errors are payloads.
    if detail == "basic":
        assert "error" not in payload
        assert "content" not in payload
        assert len(memory.calls) == 1
    else:
        assert "detail" in payload["error"].lower()
        assert "content" not in payload
        assert memory.calls == []
