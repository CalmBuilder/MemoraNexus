"""Regression tests for memory routing. All services and credentials are synthetic."""

import asyncio
import socket
import threading
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace

import litellm
import pytest

import memoranexus_litellm as mn
from memoranexus_litellm import wrappers
from memoranexus_litellm.callbacks import MemoraNexusCallback, MemoraNexusError


@pytest.fixture(autouse=True)
def isolated(monkeypatch):
    mn.cleanup()
    for name in (
        "callbacks",
        "input_callback",
        "success_callback",
        "failure_callback",
        "_async_success_callback",
        "_async_failure_callback",
    ):
        monkeypatch.setattr(litellm, name, [])
    # No test in this module may connect to a real service.
    monkeypatch.setattr(socket.socket, "connect", lambda *a, **k: pytest.fail("unexpected network access"))
    yield
    mn.cleanup()


def response():
    return SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content="synthetic reply", tool_calls=None))]
    )


def configure_a(**kwargs):
    kwargs.setdefault("sync_storage", True)
    return mn.configure(
        memoranexus_api_url="https://memory-a.invalid",
        api_key="key-a",
        bank_id="bank-a",
        session_id="session-a",
        **kwargs,
    )


def fake_client(events):
    class Client:
        def __init__(self, url, key):
            self.url, self.key = url, key

        def recall(self, **kwargs):
            # The real synchronous SDK cannot run on an active event loop.
            try:
                asyncio.get_running_loop()
            except RuntimeError:
                pass
            else:
                raise AssertionError("sync SDK ran inside an event loop")
            events.append(("recall", self.url, self.key, kwargs["bank_id"]))
            return [SimpleNamespace(text="synthetic memory", type="world")]

        def retain(self, **kwargs):
            events.append(("retain", self.url, self.key, kwargs["bank_id"], kwargs.get("document_id")))
            return SimpleNamespace(success=True, items_count=1)

        def close(self):
            pass

    return Client


def install_client(monkeypatch, events):
    client = fake_client(events)
    monkeypatch.setattr(mn, "_get_client", client)
    monkeypatch.setattr(wrappers, "_get_client", client)


def test_positional_call_and_inflight_config_change(monkeypatch):
    events = []
    install_client(monkeypatch, events)
    configure_a()

    def model(model, messages, **kwargs):
        assert model == "fake-model"
        assert "synthetic memory" in messages[0]["content"]
        mn.configure(
            memoranexus_api_url="https://memory-b.invalid",
            api_key="key-b",
            bank_id="bank-b",
            session_id="session-b",
            sync_storage=True,
        )
        return response()

    monkeypatch.setattr(litellm, "completion", model)
    mn.enable()
    mn.completion("fake-model", [{"role": "user", "content": "hello"}])
    assert events == [
        ("recall", "https://memory-a.invalid", "key-a", "bank-a"),
        ("retain", "https://memory-a.invalid", "key-a", "bank-a", "session-a"),
    ]


@pytest.mark.asyncio
async def test_async_call_runs_sync_sdk_outside_loop(monkeypatch):
    events = []
    install_client(monkeypatch, events)
    configure_a()

    async def model(model, messages, **kwargs):
        assert "synthetic memory" in messages[0]["content"]
        return response()

    monkeypatch.setattr(litellm, "acompletion", model)
    mn.enable()
    await mn.acompletion("fake-model", [{"role": "user", "content": "hello"}])
    assert [event[0] for event in events] == ["recall", "retain"]


@pytest.mark.asyncio
async def test_parallel_scopes_keep_debug_in_the_request_task(monkeypatch):
    events = []
    install_client(monkeypatch, events)

    async def model(*args, **kwargs):
        await asyncio.sleep(0)
        return response()

    monkeypatch.setattr(litellm, "acompletion", model)

    async def request(bank):
        with mn.memoranexus_memory(
            memoranexus_api_url=f"https://{bank}.invalid",
            bank_id=bank,
            api_key=f"key-{bank}",
            verbose=True,
            store_conversations=False,
        ):
            await litellm.acompletion(model="fake", messages=[{"role": "user", "content": f"query {bank}"}])
            debug = mn.get_last_injection_debug()
            assert debug and debug.bank_id == bank and debug.query == f"query {bank}"

            async def child():
                return mn.get_last_injection_debug()

            assert await asyncio.create_task(child()) is None

    await asyncio.gather(request("bank-a"), request("bank-b"))
    assert {event[3] for event in events} == {"bank-a", "bank-b"}
    assert not mn.is_enabled()


def test_background_store_keeps_original_config(monkeypatch):
    events = []
    install_client(monkeypatch, events)
    configure_a(inject_memories=False, sync_storage=False)
    waiting, resume, finished = threading.Event(), threading.Event(), threading.Event()
    real_retain = mn.retain

    def delayed_retain(**kwargs):
        waiting.set()
        assert resume.wait(5)
        try:
            return real_retain(**kwargs)
        finally:
            finished.set()

    monkeypatch.setattr(mn, "retain", delayed_retain)
    monkeypatch.setattr(litellm, "completion", lambda *a, **k: response())
    mn.completion(model="fake", messages=[{"role": "user", "content": "hello"}])
    assert waiting.wait(5)
    mn.configure(memoranexus_api_url="https://memory-b.invalid", api_key="key-b", bank_id="bank-b")
    resume.set()
    assert finished.wait(5)
    assert events == [("retain", "https://memory-a.invalid", "key-a", "bank-a", "session-a")]


@pytest.mark.asyncio
async def test_stream_keeps_config_until_consumed(monkeypatch):
    events = []
    install_client(monkeypatch, events)
    configure_a(inject_memories=False)

    async def chunks():
        yield SimpleNamespace(choices=[SimpleNamespace(delta=SimpleNamespace(content="hello"))])

    async def model(*args, **kwargs):
        return chunks()

    monkeypatch.setattr(litellm, "acompletion", model)
    stream = await mn.acompletion(model="fake", messages=[{"role": "user", "content": "hi"}], stream=True)
    mn.configure(memoranexus_api_url="https://memory-b.invalid", api_key="key-b", bank_id="bank-b")
    async for _ in stream:
        pass
    assert events == [("retain", "https://memory-a.invalid", "key-a", "bank-a", "session-a")]


@pytest.mark.parametrize("failure", [False, True])
def test_official_litellm_fallback_uses_one_request_bank(monkeypatch, failure):
    events = []
    install_client(monkeypatch, events)
    configure_a()
    mn.enable()
    primary = "litellm.RateLimitError" if failure else "synthetic"
    fallbacks = [{"model": "gpt-4o", "mock_response": "synthetic"}]
    result = mn.completion(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": "hello"}],
        mock_response=primary,
        fallbacks=fallbacks,
        memoranexus_bank_id="request-bank",
        num_retries=0,
    )
    assert result.choices[0].message.content == "synthetic"
    if failure:
        assert result._hidden_params["additional_headers"]["x-litellm-attempted-fallbacks"] == 1
    assert [event[0] for event in events] == ["recall", "retain"]
    assert all(event[3] == "request-bank" for event in events)


def test_model_list_is_rejected_before_memory_or_model_access(monkeypatch):
    events = []
    install_client(monkeypatch, events)
    configure_a()
    monkeypatch.setattr(litellm, "completion", lambda *a, **k: pytest.fail("model was called"))
    with pytest.raises(MemoraNexusError, match="model_list"):
        mn.completion(model="fake", messages=[{"role": "user", "content": "hello"}], model_list=[{"model_name": "x"}])
    assert not events


def test_memory_failure_is_not_silently_ignored(monkeypatch):
    configure_a()
    monkeypatch.setattr(mn, "_get_client", lambda *a: (_ for _ in ()).throw(RuntimeError("memory unavailable")))
    monkeypatch.setattr(litellm, "completion", lambda *a, **k: pytest.fail("model was called"))
    with pytest.raises(MemoraNexusError, match="memory unavailable"):
        mn.completion(model="fake", messages=[{"role": "user", "content": "hello"}])


def test_per_request_switches_and_session_are_respected(monkeypatch):
    events = []
    install_client(monkeypatch, events)
    configure_a()

    def model(*args, **kwargs):
        assert not any(key.startswith("memoranexus_") for key in kwargs)
        return response()

    monkeypatch.setattr(litellm, "completion", model)
    messages = [{"role": "user", "content": "hello"}]
    mn.completion(
        model="fake",
        messages=messages,
        memoranexus_inject_memories=False,
        memoranexus_store_conversations=False,
        memoranexus_session_id="session-b",
    )
    assert not events
    mn.completion(
        model="fake", messages=messages, memoranexus_inject_memories=False, memoranexus_session_id="session-b"
    )
    assert events == [("retain", "https://memory-a.invalid", "key-a", "bank-a", "session-b")]


def test_bank_mission_does_not_send_key_to_other_service(monkeypatch):
    import memoranexus_client

    configure_a()
    events = []

    class Client:
        def __init__(self, **kwargs):
            events.append((kwargs["base_url"], kwargs["api_key"]))

        def create_bank(self, **kwargs):
            pass

        def close(self):
            pass

    monkeypatch.setattr(memoranexus_client, "MemoraNexus", Client)
    mn.set_bank_mission("synthetic mission", memoranexus_api_url="https://other.invalid")
    assert events == [("https://other.invalid", None)]


def test_disable_does_not_overwrite_another_wrapper():
    configure_a(inject_memories=False, store_conversations=False)
    mn.enable()
    previous = litellm.completion
    other = lambda *a, **k: previous(*a, **k)
    litellm.completion = other
    try:
        with pytest.raises(RuntimeError, match="other wrapper"):
            mn.disable()
        assert litellm.completion is other
    finally:
        litellm.completion = previous
        mn.disable()


@pytest.mark.parametrize("operation", ["recall", "reflect", "retain"])
def test_manual_target_does_not_receive_other_service_key(monkeypatch, operation):
    events = []
    configure_a()

    class Client:
        def recall(self, **kwargs):
            return []

        def reflect(self, **kwargs):
            return SimpleNamespace(text="answer")

        def retain(self, **kwargs):
            return SimpleNamespace(success=True, items_count=1)

        def close(self):
            pass

    def client(url, key):
        events.append((url, key))
        return Client()

    monkeypatch.setattr(wrappers, "_get_client", client)
    getattr(wrappers, operation)(
        "synthetic",
        bank_id="target",
        memoranexus_api_url="https://other.invalid",
        **({"sync": True} if operation == "retain" else {}),
    )
    assert events == [("https://other.invalid", None)]


def test_callback_freezes_target_and_isolates_dedup(monkeypatch):
    configure_a(inject_memories=False)
    cb = MemoraNexusCallback()
    events = []
    monkeypatch.setattr(cb, "_http_post", lambda url, body, config: events.append((url, config.api_key)))
    messages = [{"role": "user", "content": "hello"}]
    first = {"litellm_call_id": "one", "model": "fake", "messages": messages}
    cb.log_pre_api_call("fake", messages, first)
    mn.configure(
        memoranexus_api_url="https://memory-b.invalid", api_key="key-b", bank_id="bank-b", inject_memories=False
    )
    cb.log_success_event(first, response(), 0, 1)
    second = {"litellm_call_id": "two", "model": "fake", "messages": messages}
    cb.log_pre_api_call("fake", messages, second)
    cb.log_success_event(second, response(), 0, 1)
    assert events == [
        ("https://memory-a.invalid/v1/default/banks/bank-a/memories", "key-a"),
        ("https://memory-b.invalid/v1/default/banks/bank-b/memories", "key-b"),
    ]


def test_callback_failed_store_can_retry(monkeypatch):
    config = configure_a(inject_memories=False)
    cb = MemoraNexusCallback()
    calls = []

    def post(*args):
        calls.append(1)
        if len(calls) == 1:
            raise MemoraNexusError("temporary failure")

    monkeypatch.setattr(cb, "_http_post", post)
    messages = [{"role": "user", "content": "hello"}]
    with pytest.raises(MemoraNexusError, match="temporary failure"):
        cb._store_conversation_sync(messages, response(), "fake", config.default_settings, config)
    cb._store_conversation_sync(messages, response(), "fake", config.default_settings, config)
    assert len(calls) == 2


def test_callback_retry_reuses_target_and_memory(monkeypatch):
    configure_a()
    cb = MemoraNexusCallback()
    events = []
    monkeypatch.setattr(
        cb,
        "_recall_memories_sync",
        lambda query, settings, config: events.append(("recall", config.api_key, settings.bank_id))
        or [{"text": "synthetic-memory-a", "type": "world"}],
    )
    monkeypatch.setattr(cb, "_http_post", lambda url, body, config: events.append(("retain", config.api_key, url)))
    messages = [{"role": "user", "content": "hello"}]
    kwargs = {"litellm_call_id": "retry-id", "model": "fake", "messages": messages}
    cb.log_pre_api_call("fake", messages, kwargs)
    cb.log_failure_event(kwargs, None, 0, 1)
    mn.configure(memoranexus_api_url="https://memory-b.invalid", api_key="key-b", bank_id="bank-b")
    cb.log_pre_api_call("fake", messages, kwargs)
    assert str(messages).count("synthetic-memory-a") == 1
    cb.log_success_event(kwargs, response(), 0, 1)
    assert events == [
        ("recall", "key-a", "bank-a"),
        ("retain", "key-a", "https://memory-a.invalid/v1/default/banks/bank-a/memories"),
    ]


def test_callback_multimodal_retry_preserves_input(monkeypatch):
    configure_a(injection_mode=mn.MemoryInjectionMode.PREPEND_USER)
    cb = MemoraNexusCallback()
    saved = []
    monkeypatch.setattr(cb, "_recall_memories_sync", lambda *args: [{"text": "synthetic-memory", "type": "world"}])
    monkeypatch.setattr(cb, "_http_post", lambda url, body, config: saved.append(body))
    original = [
        {"type": "text", "text": "describe this"},
        {"type": "image_url", "image_url": {"url": "https://example.invalid/image"}},
    ]
    messages = [{"role": "user", "content": original}]
    kwargs = {"litellm_call_id": "multi", "model": "fake", "messages": messages}
    cb.log_pre_api_call("fake", messages, kwargs)
    cb.log_failure_event(kwargs, None, 0, 1)
    cb.log_pre_api_call("fake", messages, kwargs)
    assert str(messages).count("synthetic-memory") == 1
    assert messages[0]["content"][1:] == original
    cb.log_success_event(kwargs, response(), 0, 1)
    content = saved[0]["items"][0]["content"]
    assert "USER: describe this" in content and "synthetic-memory" not in content


def test_callback_keeps_user_text_that_resembles_memory_heading(monkeypatch):
    configure_a(inject_memories=False)
    cb = MemoraNexusCallback()
    saved = []
    monkeypatch.setattr(cb, "_http_post", lambda url, body, config: saved.append(body))
    messages = [{"role": "user", "content": "# Relevant Memories\nThis is my own note."}]
    kwargs = {"litellm_call_id": "heading", "model": "fake", "messages": messages}
    cb.log_pre_api_call("fake", messages, kwargs)
    cb.log_success_event(kwargs, response(), 0, 1)
    assert "USER: # Relevant Memories\nThis is my own note." in saved[0]["items"][0]["content"]


@pytest.mark.parametrize("fallback", [False, True])
def test_official_callback_routes_metadata_and_retry_safely(monkeypatch, fallback):
    configure_a()
    events = []
    stored = threading.Event()

    class Callback(MemoraNexusCallback):
        def log_failure_event(self, kwargs, response_obj, start_time, end_time):
            super().log_failure_event(kwargs, response_obj, start_time, end_time)
            mn.configure(memoranexus_api_url="https://memory-b.invalid", api_key="key-b", bank_id="bank-b")

    cb = Callback()

    def post(url, body, config):
        if url.endswith("/recall"):
            events.append(("recall", config.api_key, url))
            return {"results": [{"text": "synthetic-memory", "type": "world"}]}
        events.append(("retain", config.api_key, url))
        stored.set()
        return {}

    monkeypatch.setattr(cb, "_http_post", post)
    monkeypatch.setattr(litellm, "callbacks", [cb])
    result = litellm.completion(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": "hello"}],
        metadata={"memoranexus_bank_id": "bank-request"},
        mock_response="litellm.RateLimitError" if fallback else "synthetic reply",
        fallbacks=[{"model": "gpt-4o", "mock_response": "synthetic reply"}] if fallback else None,
        num_retries=0,
    )
    assert result.choices[0].message.content == "synthetic reply"
    assert stored.wait(5)
    assert events == [
        ("recall", "key-a", "https://memory-a.invalid/v1/default/banks/bank-request/memories/recall"),
        ("retain", "key-a", "https://memory-a.invalid/v1/default/banks/bank-request/memories"),
    ]


def test_callback_capacity_and_expiry_do_not_retarget_pending_request(monkeypatch):
    configure_a(inject_memories=False)
    cb = MemoraNexusCallback()
    cb._max_active_requests = 1
    now = [100.0]
    monkeypatch.setattr("memoranexus_litellm.callbacks.time.monotonic", lambda: now[0])
    first = {"litellm_call_id": "first"}
    second = {"litellm_call_id": "second"}
    cb.log_pre_api_call("fake", [], first)
    with pytest.raises(MemoraNexusError, match="Too many"):
        cb.log_pre_api_call("fake", [], second)
    now[0] += cb._request_lifetime_seconds + 1
    cb.log_pre_api_call("fake", [], second)
    with pytest.raises(MemoraNexusError, match="expired"):
        cb.log_pre_api_call("fake", [], first)


def test_overlapping_temporary_scopes_stay_isolated(monkeypatch):
    events = []
    install_client(monkeypatch, events)
    monkeypatch.setattr(litellm, "completion", lambda *a, **k: response())
    both_entered, a_done = threading.Barrier(2), threading.Event()
    errors = []

    def request(bank):
        try:
            with mn.memoranexus_memory(
                memoranexus_api_url=f"https://{bank}.invalid",
                api_key=f"key-{bank}",
                bank_id=bank,
                store_conversations=False,
            ):
                both_entered.wait(timeout=5)
                if bank == "bank-b":
                    assert a_done.wait(5)
                litellm.completion(model="fake", messages=[{"role": "user", "content": "hello"}])
            if bank == "bank-a":
                a_done.set()
        except BaseException as exc:
            errors.append(exc)
            a_done.set()

    a = threading.Thread(target=request, args=("bank-a",))
    b = threading.Thread(target=request, args=("bank-b",))
    a.start()
    b.start()
    a.join(8)
    b.join(8)
    assert not a.is_alive() and not b.is_alive() and not errors
    assert set(events) == {
        ("recall", "https://bank-a.invalid", "key-bank-a", "bank-a"),
        ("recall", "https://bank-b.invalid", "key-bank-b", "bank-b"),
    }
    assert not mn.is_enabled()


@pytest.mark.asyncio
async def test_async_memory_does_not_close_default_executor_loop(monkeypatch):
    events = []
    install_client(monkeypatch, events)
    configure_a(store_conversations=False)

    async def model(*args, **kwargs):
        return response()

    monkeypatch.setattr(litellm, "acompletion", model)
    loop = asyncio.get_running_loop()
    executor = ThreadPoolExecutor(max_workers=1)
    old_default = loop._default_executor
    loop.set_default_executor(executor)
    owned_loop = await loop.run_in_executor(executor, asyncio.new_event_loop)
    try:
        from memoranexus_litellm import _async

        await loop.run_in_executor(executor, lambda: setattr(_async._local, "loop", owned_loop))
        await mn.acompletion(model="fake", messages=[{"role": "user", "content": "hello"}])
        assert not owned_loop.is_closed()
    finally:
        await loop.run_in_executor(executor, _async.close_loop)
        loop._default_executor = old_default
        executor.shutdown(wait=True)


@pytest.mark.asyncio
async def test_async_tool_stream_is_stored_without_blocking_loop(monkeypatch):
    configure_a(inject_memories=False)
    started, release = threading.Event(), threading.Event()
    saved = []

    def retain(**kwargs):
        started.set()
        assert release.wait(5)
        saved.append(kwargs["content"])

    async def chunks():
        yield SimpleNamespace(
            choices=[
                SimpleNamespace(
                    delta=SimpleNamespace(
                        content=None,
                        tool_calls=[
                            SimpleNamespace(index=0, function=SimpleNamespace(name="lookup", arguments='{"id":'))
                        ],
                    )
                )
            ]
        )
        yield SimpleNamespace(
            choices=[
                SimpleNamespace(
                    delta=SimpleNamespace(
                        content=None,
                        tool_calls=[SimpleNamespace(index=0, function=SimpleNamespace(name=None, arguments="1}"))],
                    )
                )
            ]
        )

    async def model(*args, **kwargs):
        return chunks()

    monkeypatch.setattr(mn, "retain", retain)
    monkeypatch.setattr(litellm, "acompletion", model)
    stream = await mn.acompletion(model="fake", messages=[{"role": "user", "content": "hello"}], stream=True)

    async def consume():
        async for _ in stream:
            pass

    task = asyncio.create_task(consume())
    for _ in range(100):
        if started.is_set():
            break
        await asyncio.sleep(0.01)
    try:
        assert started.is_set() and not task.done()
    finally:
        release.set()
    await task
    assert len(saved) == 1 and 'lookup({"id":1})' in saved[0]


@pytest.mark.asyncio
async def test_async_stream_closes_after_storage_failure(monkeypatch):
    configure_a(inject_memories=False)

    class Stream:
        closed = False

        async def aclose(self):
            self.closed = True

    stream = Stream()
    wrapper = mn._LiteLLMAsyncStreamWrapper(stream, [{"role": "user", "content": "hello"}], "fake")
    wrapper._collected_content.append("synthetic reply")
    monkeypatch.setattr(
        mn, "_store_conversation_from_text", lambda *a, **k: (_ for _ in ()).throw(MemoraNexusError("store failed"))
    )
    with pytest.raises(MemoraNexusError, match="store failed"):
        await wrapper.aclose()
    assert stream.closed
