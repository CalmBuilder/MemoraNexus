"""The two convenience namespaces must match the public Python SDK contract."""

from types import SimpleNamespace
from unittest.mock import Mock, create_autospec

import pytest
from memoranexus.api_namespaces import MentalModelsAPI as EmbeddedMentalModels
from memoranexus.client_wrapper import MentalModelsAPI as ServerMentalModels
from memoranexus_client import MemoraNexus
from memoranexus_client_api.models import CreateMentalModelRequest, UpdateMentalModelRequest


@pytest.fixture(params=["embedded", "server"])
def namespace(request):
    client = create_autospec(MemoraNexus, instance=True)
    if request.param == "embedded":
        owner = SimpleNamespace(_client=client, _ensure_started=Mock())
        return EmbeddedMentalModels(owner), client, owner._ensure_started
    return ServerMentalModels(client), client, None


def test_create_uses_source_query_and_supported_options(namespace):
    api, client, ensure_started = namespace
    trigger = {"refresh_after_consolidation": False}
    api.create("demo", "Preferences", "What does the user prefer?", ["profile"], 256, trigger, "profile")
    client.create_mental_model.assert_called_once_with(
        bank_id="demo", name="Preferences", source_query="What does the user prefer?",
        tags=["profile"], max_tokens=256, trigger=trigger, id="profile",
    )
    payload = {key: value for key, value in client.create_mental_model.call_args.kwargs.items() if key != "bank_id"}
    assert CreateMentalModelRequest.model_validate(payload).source_query == "What does the user prefer?"
    if ensure_started:
        ensure_started.assert_called_once()


def test_update_uses_source_query_and_supported_options(namespace):
    api, client, ensure_started = namespace
    trigger = {"refresh_after_consolidation": False}
    api.update("demo", "profile", source_query="What changed?", max_tokens=256, trigger=trigger)
    client.update_mental_model.assert_called_once_with(
        bank_id="demo", mental_model_id="profile", name=None, source_query="What changed?",
        tags=None, max_tokens=256, trigger=trigger,
    )
    payload = {
        key: value
        for key, value in client.update_mental_model.call_args.kwargs.items()
        if key not in {"bank_id", "mental_model_id"}
    }
    assert UpdateMentalModelRequest.model_validate(payload).source_query == "What changed?"
    if ensure_started:
        ensure_started.assert_called_once()


def test_content_is_not_accepted_as_a_source_query(namespace):
    api, client, _ = namespace
    with pytest.raises(TypeError):
        api.create(bank_id="demo", name="Preferences", content="a prewritten summary")
    client.create_mental_model.assert_not_called()
