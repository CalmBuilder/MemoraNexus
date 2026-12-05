"""Every span inside a bank-scoped operation carries memoranexus.bank_id.

Per-bank routing (an OTel collector sending each bank's spans to its own backend project)
keys on this attribute. The model-call spans that carry token counts are opened deep
inside the operation, so without the processor only the operation span had the bank and
every costed span routed to the catch-all.
"""

from dataclasses import dataclass

import pytest
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from opentelemetry.trace import Tracer

from memoranexus_api.engine.llm_trace import operation_run
from memoranexus_api.schema_context import _current_bank_id
from memoranexus_api.tracing import bank_id_span_processor


@dataclass
class Traced:
    tracer: Tracer
    exporter: InMemorySpanExporter


@pytest.fixture
def traced() -> Traced:
    exporter = InMemorySpanExporter()
    provider = TracerProvider()
    provider.add_span_processor(bank_id_span_processor())
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    return Traced(tracer=provider.get_tracer(__name__), exporter=exporter)


def test_child_spans_in_a_bank_operation_get_the_bank(traced: Traced) -> None:
    with operation_run("bank-a", "retain"):
        with traced.tracer.start_as_current_span("memoranexus.retain"):
            traced.tracer.start_span("memoranexus.retain_extract_facts").end()

    assert {s.name: s.attributes.get("memoranexus.bank_id") for s in traced.exporter.get_finished_spans()} == {
        "memoranexus.retain": "bank-a",
        "memoranexus.retain_extract_facts": "bank-a",
    }


def test_bank_bound_without_an_operation_run_is_used(traced: Traced) -> None:
    """Worker tasks bind the bank (``_bind_bank_id``) before any operation run exists."""
    token = _current_bank_id.set("bank-b")
    try:
        traced.tracer.start_span("memoranexus.consolidation").end()
    finally:
        _current_bank_id.reset(token)

    assert traced.exporter.get_finished_spans()[0].attributes["memoranexus.bank_id"] == "bank-b"


def test_spans_outside_a_bank_operation_get_no_bank(traced: Traced) -> None:
    traced.tracer.start_span("memoranexus.startup_check").end()

    assert "memoranexus.bank_id" not in traced.exporter.get_finished_spans()[0].attributes


def test_an_explicit_bank_attribute_is_kept(traced: Traced) -> None:
    with operation_run("bank-a", "reflect"):
        traced.tracer.start_span("x", attributes={"memoranexus.bank_id": "bank-b"}).end()

    assert traced.exporter.get_finished_spans()[0].attributes["memoranexus.bank_id"] == "bank-b"
