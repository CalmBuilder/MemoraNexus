"""MemoraNexusCallback's async hooks against a real in-process MemoraNexus stub.

The async hooks talk to MemoraNexus with aiohttp on the running loop, so the
stub is a real ``aiohttp.web`` server: requests, status handling and JSON
parsing all go through the actual transport.
"""

import asyncio
import json
from dataclasses import dataclass, field
from types import SimpleNamespace
from typing import Any

import pytest
from aiohttp import web
from aiohttp.test_utils import TestServer

from memoranexus_litellm import cleanup, configure, reset_config, set_defaults
from memoranexus_litellm.callbacks import MemoraNexusCallback, MemoraNexusError

BANK = "bank-a"
RECALL = ("POST", f"/v1/default/banks/{BANK}/memories/recall")
REFLECT = ("POST", f"/v1/default/banks/{BANK}/reflect")
RETAIN = ("POST", f"/v1/default/banks/{BANK}/memories")


@dataclass
class Recorded:
    method: str
    path: str
    headers: dict[str, str]
    body: Any


@dataclass
class MemoraNexusStub:
    base_url: str = ""
    requests: list[Recorded] = field(default_factory=list)
    routes: dict[tuple[str, str], tuple[int, Any]] = field(default_factory=dict)

    def calls(self) -> list[tuple[str, str]]:
        return [(r.method, r.path) for r in self.requests]


@pytest.fixture
async def memoranexus():
    stub = MemoraNexusStub()

    async def dispatch(request: web.Request) -> web.StreamResponse:
        raw = await request.read()
        stub.requests.append(
            Recorded(request.method, request.path, dict(request.headers), json.loads(raw) if raw else None)
        )
        status, body = stub.routes.get((request.method, request.path), (404, {"detail": "not stubbed"}))
        return web.json_response(body, status=status)

    app = web.Application()
    app.router.add_route("*", "/{tail:.*}", dispatch)
    server = TestServer(app)
    await server.start_server()
    stub.base_url = str(server.make_url("")).rstrip("/")
    reset_config()
    configure(
        memoranexus_api_url=stub.base_url,
        api_key="tok",
        inject_memories=True,
        store_conversations=True,
    )
    set_defaults(bank_id=BANK)
    try:
        yield stub
    finally:
        cleanup()
        await server.close()


@pytest.fixture
async def callback():
    cb = MemoraNexusCallback()
    yield cb
    await cb.aclose()


def _llm_response(content: str) -> SimpleNamespace:
    message = SimpleNamespace(content=content, tool_calls=None)
    return SimpleNamespace(choices=[SimpleNamespace(message=message)], usage=None)


class TestAsyncPreCall:
    async def test_recall_injects_memories(self, memoranexus, callback):
        memoranexus.routes[RECALL] = (200, {"results": [{"text": "Alice likes cats", "type": "world"}]})
        messages = [{"role": "user", "content": "What does Alice like?"}]

        await callback.async_log_pre_api_call("gpt-4o-mini", messages, {})

        assert memoranexus.calls() == [RECALL]
        request = memoranexus.requests[0]
        assert request.body["query"] == "What does Alice like?"
        assert request.body["budget"] == "mid"
        assert request.headers["Authorization"] == "Bearer tok"
        assert "Alice likes cats" in json.dumps(messages)

    async def test_reflect_injects_answer(self, memoranexus, callback):
        memoranexus.routes[REFLECT] = (200, {"text": "Alice is a cat person"})
        messages = [{"role": "user", "content": "What does Alice like?"}]

        await callback.async_log_pre_api_call("gpt-4o-mini", messages, {"memoranexus_use_reflect": True})

        assert memoranexus.calls() == [REFLECT]
        assert "Alice is a cat person" in json.dumps(messages)

    async def test_recall_failure_raises(self, memoranexus, callback):
        memoranexus.routes[RECALL] = (500, {"detail": "boom"})
        messages = [{"role": "user", "content": "What does Alice like?"}]

        with pytest.raises(MemoraNexusError, match="Memory recall failed"):
            await callback.async_log_pre_api_call("gpt-4o-mini", messages, {})
        assert messages == [{"role": "user", "content": "What does Alice like?"}]


class TestAsyncSuccessEvent:
    def _kwargs(self) -> dict:
        return {
            "model": "gpt-4o-mini",
            "messages": [{"role": "user", "content": "Hello"}],
            "memoranexus_session_id": "sess-1",
        }

    async def test_session_turn_is_appended_by_the_server(self, memoranexus, callback):
        # Only the new turn is sent; the server joins it onto the session document (#5378).
        # Nothing is read first, so a failed read can no longer wipe earlier turns.
        memoranexus.routes[RETAIN] = (200, {"success": True})

        await callback.async_log_success_event(self._kwargs(), _llm_response("Hi there"), 0.0, 1.0)

        assert memoranexus.calls() == [RETAIN]
        item = memoranexus.requests[0].body["items"][0]
        assert item["content"] == "USER: Hello\n\nASSISTANT: Hi there"
        assert item["update_mode"] == "append"
        assert item["document_id"] == "sess-1"
        assert item["metadata"]["source"] == "litellm"
        assert memoranexus.requests[0].headers["Authorization"] == "Bearer tok"

    async def test_overlapping_stores_each_send_only_their_own_turn(self, memoranexus, callback):
        memoranexus.routes[RETAIN] = (200, {"success": True})
        first = {**self._kwargs(), "messages": [{"role": "user", "content": "turn 1"}]}
        second = {**self._kwargs(), "messages": [{"role": "user", "content": "turn 2"}]}

        await asyncio.gather(
            callback.async_log_success_event(first, _llm_response("reply 1"), 0.0, 1.0),
            callback.async_log_success_event(second, _llm_response("reply 2"), 0.0, 1.0),
        )

        items = [r.body["items"][0] for r in memoranexus.requests]
        assert sorted(i["content"] for i in items) == [
            "USER: turn 1\n\nASSISTANT: reply 1",
            "USER: turn 2\n\nASSISTANT: reply 2",
        ]
        assert all(i["update_mode"] == "append" for i in items)

    async def test_no_session_stores_without_update_mode(self, memoranexus, callback):
        memoranexus.routes[RETAIN] = (200, {"success": True})
        kwargs = {k: v for k, v in self._kwargs().items() if k != "memoranexus_session_id"}

        await callback.async_log_success_event(kwargs, _llm_response("Hi there"), 0.0, 1.0)

        assert "update_mode" not in memoranexus.requests[0].body["items"][0]

    async def test_store_failure_raises(self, memoranexus, callback):
        memoranexus.routes[RETAIN] = (503, {"detail": "unavailable"})

        with pytest.raises(MemoraNexusError, match="Memory storage failed"):
            await callback.async_log_success_event(self._kwargs(), _llm_response("Hi there"), 0.0, 1.0)

    async def test_duplicate_is_stored_once(self, memoranexus, callback):
        memoranexus.routes[RETAIN] = (200, {"success": True})

        await callback.async_log_success_event(self._kwargs(), _llm_response("Hi there"), 0.0, 1.0)
        await callback.async_log_success_event(self._kwargs(), _llm_response("Hi there"), 0.0, 1.0)

        assert memoranexus.calls().count(RETAIN) == 1


async def test_aclose_closes_the_loop_session(memoranexus):
    cb = MemoraNexusCallback()
    memoranexus.routes[RECALL] = (200, {"results": []})
    await cb.async_log_pre_api_call("gpt-4o-mini", [{"role": "user", "content": "hi"}], {})
    session = cb._get_aiohttp_session()
    assert not session.closed

    await cb.aclose()

    assert session.closed
