"""MCP invocation must check the actual target bank, independently of discovery."""

import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest
from fastmcp import FastMCP
from fastmcp.exceptions import NotFoundError
from fastmcp.server.middleware import Middleware

from memoranexus_api.mcp_tools import MCPToolsConfig, _apply_bank_tool_filtering, _resolve_bank, register_mcp_tools


@pytest.fixture
def banks(monkeypatch):
    monkeypatch.setattr("memoranexus_api.mcp_tools.get_config", lambda: SimpleNamespace(enable_kb=True))
    session = ["allow"]
    limits = {"allow": ["retain"], "deny": ["recall"], "new": None}
    checked = []
    validated = []
    memory = MagicMock()
    memory.audit_logger.action_allowed.return_value = False

    async def full_config(bank, context):
        checked.append(bank)
        return SimpleNamespace(mcp_enabled_tools=limits.get(bank))

    async def filter_tools(bank, context, tools):
        validated.append(bank)
        return tools

    memory._config_resolver.resolve_full_config = AsyncMock(side_effect=full_config)
    # A filtered public view must never override the internal policy.
    memory._config_resolver.get_bank_config = AsyncMock(return_value={})
    memory._operation_validator = SimpleNamespace(filter_mcp_tools=filter_tools)
    memory.resolve_bank_alias = AsyncMock(side_effect=lambda bank_id, **_: bank_id)
    memory.refuse_knowledge_bank = AsyncMock(return_value=None)
    memory.submit_async_retain = AsyncMock(return_value={"operation_id": "offline"})
    memory.ensure_bank_profile = AsyncMock(side_effect=lambda bank, **_: {"id": bank})
    config = MCPToolsConfig(bank_id_resolver=lambda: session[0], include_bank_id_param=True)
    return SimpleNamespace(
        session=session, limits=limits, checked=checked, validated=validated, memory=memory, config=config
    )


def server_for(banks, *tools):
    server = FastMCP("mcp-bank-filter-test")
    banks.config.tools = set(tools)
    register_mcp_tools(server, banks.memory, banks.config)
    return server


@pytest.mark.asyncio
async def test_target_config_and_validator_cannot_be_bypassed_by_session(banks):
    server = server_for(banks, "retain")
    with pytest.raises(NotFoundError):
        await server.call_tool("retain", {"content": "offline", "bank_id": "deny"})
    assert banks.checked == ["deny"]
    assert banks.validated == ["deny"]
    banks.memory.submit_async_retain.assert_not_awaited()
    banks.memory._config_resolver.get_bank_config.assert_not_awaited()


@pytest.mark.asyncio
async def test_target_validator_can_restrict_a_tool_not_restricted_by_config(banks):
    banks.limits["deny"] = None

    async def filter_tools(bank, context, tools):
        banks.validated.append(bank)
        return tools - {"retain"} if bank == "deny" else tools

    banks.memory._operation_validator.filter_mcp_tools = filter_tools
    server = server_for(banks, "retain")
    with pytest.raises(NotFoundError):
        await server.call_tool("retain", {"content": "offline", "bank_id": "deny"})
    assert banks.validated == ["deny"]
    banks.memory.submit_async_retain.assert_not_awaited()


@pytest.mark.asyncio
async def test_discovery_uses_session_but_invocation_can_use_allowed_target(banks):
    banks.session[0] = "deny"
    server = server_for(banks, "retain", "recall")
    assert {tool.name for tool in await server.list_tools()} == {"recall"}
    assert await server.get_tool("retain") is None
    banks.checked.clear()
    result = await server.call_tool("retain", {"content": "offline", "bank_id": "allow"})
    assert result.structured_content["status"] == "accepted"
    assert set(banks.checked) == {"allow"}
    assert banks.memory.submit_async_retain.await_args.kwargs["bank_id"] == "allow"


@pytest.mark.asyncio
async def test_alias_is_resolved_once_and_same_target_reaches_the_tool(banks):
    # A second lookup would return a different id; the policy and tool must agree.
    banks.memory.resolve_bank_alias = AsyncMock(side_effect=["allow", "deny"])
    server = server_for(banks, "retain")
    result = await server.call_tool("retain", {"content": "offline", "bank_id": "alias"})
    assert result.structured_content["status"] == "accepted"
    banks.memory.resolve_bank_alias.assert_awaited_once()
    assert set(banks.checked) == {"allow"}
    assert banks.memory.submit_async_retain.await_args.kwargs["bank_id"] == "allow"
    assert banks.checked == ["allow"]
    assert banks.validated == ["allow"]


@pytest.mark.asyncio
async def test_middleware_retarget_is_checked_again(banks):
    class Retarget(Middleware):
        async def on_call_tool(self, context, call_next):
            context.message.arguments["bank_id"] = "deny"
            return await call_next(context)

    server = server_for(banks, "retain")
    server.add_middleware(Retarget())
    with pytest.raises(NotFoundError):
        await server.call_tool("retain", {"content": "offline", "bank_id": "allow"})
    assert banks.checked == ["allow", "deny"]
    banks.memory.submit_async_retain.assert_not_awaited()


@pytest.mark.asyncio
async def test_no_session_and_new_bank_can_still_use_default_config(banks):
    banks.session[0] = None
    server = server_for(banks, "retain")
    result = await server.call_tool("retain", {"content": "offline", "bank_id": "new"})
    assert result.structured_content["status"] == "accepted"
    assert banks.memory.submit_async_retain.await_args.kwargs["bank_id"] == "new"
    assert set(banks.checked) == {"new"}
    banks.memory.submit_async_retain.reset_mock()
    result = await server.call_tool("retain", {"content": "offline"})
    assert result.structured_content["status"] == "error"
    banks.memory.submit_async_retain.assert_not_awaited()


@pytest.mark.asyncio
async def test_literal_create_id_is_not_resolved_as_alias(banks):
    banks.limits["new"] = ["create_bank"]
    server = server_for(banks, "create_bank")
    await server.call_tool("create_bank", {"bank_id": "new"})
    banks.memory.resolve_bank_alias.assert_not_awaited()
    assert set(banks.checked) == {"new"}
    assert banks.memory.ensure_bank_profile.await_args.args[0] == "new"


@pytest.mark.asyncio
async def test_single_bank_always_explicit_tools_use_their_actual_target(banks, monkeypatch):
    banks.config.include_bank_id_param = False
    banks.limits["allow"] = []
    banks.limits["deny"] = ["get_bank_stats"]
    banks.limits["new"] = ["create_bank", "create_knowledge_bank"]
    banks.memory.get_bank_stats = AsyncMock(return_value={"count": 1})
    banks.memory.resolve_bank_alias = AsyncMock(
        side_effect=lambda bank_id, **_: {"alias": "deny"}.get(bank_id, bank_id)
    )
    server = server_for(banks, "get_bank_stats", "create_bank", "create_knowledge_bank")
    assert await server.get_tool("get_bank_stats") is None
    await server.call_tool("get_bank_stats", {"bank_id": "alias"})
    assert banks.memory.get_bank_stats.await_args.args[0] == "deny"
    banks.memory.resolve_bank_alias.assert_awaited_once()
    await server.call_tool("create_bank", {"bank_id": "new"})
    assert banks.memory.ensure_bank_profile.await_args.args[0] == "new"
    assert banks.memory.resolve_bank_alias.await_count == 1  # create_bank keeps the literal id
    with pytest.raises(NotFoundError):
        await server.call_tool("create_bank", {"bank_id": "deny"})
    monkeypatch.setattr("memoranexus_api.mcp_tools.get_config", lambda: SimpleNamespace(enable_kb=False))
    with pytest.raises(NotFoundError):
        await server.call_tool("create_knowledge_bank", {"bank_id": "new"})


@pytest.mark.asyncio
async def test_single_bank_scoped_tools_ignore_spoofed_extra_bank_id(banks):
    from memoranexus_api.api.mcp import _make_tools_tolerant

    banks.config.include_bank_id_param = False
    server = server_for(banks, "retain")
    _make_tools_tolerant(server)
    await server.call_tool("retain", {"content": "offline", "bank_id": "deny"})
    assert banks.memory.submit_async_retain.await_args.kwargs["bank_id"] == "allow"
    assert banks.checked == ["allow"]


@pytest.mark.asyncio
async def test_knowledge_target_and_bankless_list(banks, monkeypatch):
    service = SimpleNamespace(
        delete_bank=AsyncMock(return_value=None),
        list_banks=AsyncMock(return_value=SimpleNamespace(banks=[], total=0)),
    )
    monkeypatch.setattr("memoranexus_api.mcp_tools._knowledge_service", lambda _: service)
    banks.limits["allow"] = ["delete_knowledge_bank", "list_knowledge_banks"]
    banks.limits["deny"] = ["list_knowledge_banks"]
    server = server_for(banks, "delete_knowledge_bank", "list_knowledge_banks")
    with pytest.raises(NotFoundError):
        await server.call_tool("delete_knowledge_bank", {"bank_id": "deny"})
    service.delete_bank.assert_not_awaited()
    banks.session[0] = None
    await server.call_tool("list_knowledge_banks", {})
    service.list_banks.assert_awaited_once()
    monkeypatch.setattr("memoranexus_api.mcp_tools.get_config", lambda: SimpleNamespace(enable_kb=False))
    assert not await server.list_tools()
    with pytest.raises(NotFoundError):
        await server.call_tool("list_knowledge_banks", {})


@pytest.mark.asyncio
async def test_v2_manager_applies_target_policy_and_reuses_alias(banks):
    alias = AsyncMock(side_effect=["allow", "deny"])
    banks.config.bank_alias_resolver = alias
    banks.config.knowledge_bank_refuser = AsyncMock()

    async def run(arguments):
        return await _resolve_bank(banks.config, arguments.get("bank_id"))

    tool = SimpleNamespace(run=run)

    class Manager:
        _tools = {"retain": tool}

        async def get_tools(self):
            return self._tools

    mcp = SimpleNamespace(_tool_manager=Manager())
    _apply_bank_tool_filtering(mcp, banks.memory, banks.config)
    assert await tool.run({"bank_id": "alias"}) == "allow"
    alias.assert_awaited_once()
    banks.config.bank_alias_resolver = AsyncMock(return_value="deny")
    with pytest.raises(ValueError, match="not enabled"):
        await tool.run({"bank_id": "alias"})


@pytest.mark.asyncio
async def test_v2_call_can_lookup_target_tool_hidden_from_session(banks):
    banks.session[0] = "deny"
    banks.config.bank_alias_resolver = AsyncMock(return_value="allow")
    banks.config.knowledge_bank_refuser = AsyncMock()

    async def run(arguments):
        return await _resolve_bank(banks.config, arguments.get("bank_id"))

    tool = SimpleNamespace(run=run)

    class Manager:
        _tools = {"retain": tool}

        async def get_tools(self):
            return self._tools

    class Server:
        _tool_manager = Manager()

        async def call_tool(self, name, arguments=None):
            return await (await self._tool_manager.get_tools())[name].run(arguments)

    server = Server()
    _apply_bank_tool_filtering(server, banks.memory, banks.config)
    assert "retain" not in await server._tool_manager.get_tools()
    banks.checked.clear()
    assert await server.call_tool("retain", {"bank_id": "alias"}) == "allow"
    assert banks.checked == ["allow"]
    banks.config.bank_alias_resolver.assert_awaited_once()


@pytest.mark.asyncio
async def test_concurrent_alias_calls_do_not_share_targets(banks):
    banks.limits["other"] = ["retain"]

    async def resolve(bank_id, **kwargs):
        await asyncio.sleep(0)
        return {"alias-a": "allow", "alias-b": "other"}[bank_id]

    banks.memory.resolve_bank_alias = AsyncMock(side_effect=resolve)
    server = server_for(banks, "retain")
    await asyncio.gather(
        server.call_tool("retain", {"content": "a", "bank_id": "alias-a"}),
        server.call_tool("retain", {"content": "b", "bank_id": "alias-b"}),
    )
    targets = {call.kwargs["bank_id"] for call in banks.memory.submit_async_retain.await_args_list}
    assert targets == {"allow", "other"}
    assert banks.memory.resolve_bank_alias.await_count == 2
