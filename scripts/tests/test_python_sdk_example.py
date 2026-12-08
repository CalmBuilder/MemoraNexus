"""Ensure the runnable Python SDK example does not touch a fixed business bank."""

import contextlib
import io
import runpy
import sys
from pathlib import Path
from types import ModuleType, SimpleNamespace
from unittest import TestCase
from unittest.mock import patch

EXAMPLE = Path(__file__).resolve().parents[2] / "memoranexus-docs/examples/api/python-sdk.py"


class _FakeClient:
    banks: set[str] = set()
    mcp_enabled = True

    def __init__(self, *args, **kwargs):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    @classmethod
    def _record(cls, bank_id):
        cls.banks.add(bank_id)

    def create_bank(self, bank_id, **kwargs):
        self._record(bank_id)

    def retain(self, bank_id, **kwargs):
        self._record(bank_id)

    def retain_batch(self, bank_id, **kwargs):
        self._record(bank_id)

    def recall(self, bank_id, **kwargs):
        self._record(bank_id)
        return SimpleNamespace(results=[], chunks={})

    def reflect(self, bank_id, **kwargs):
        self._record(bank_id)
        return SimpleNamespace(text="example")

    def get_version(self):
        return SimpleNamespace(api_version="test", features=SimpleNamespace(mcp=self.mcp_enabled))

    def list_mental_models(self, bank_id, **kwargs):
        self._record(bank_id)
        return []

    def list_directives(self, bank_id, **kwargs):
        self._record(bank_id)
        return []

    def list_memories(self, bank_id, **kwargs):
        self._record(bank_id)
        return []

    def close(self):
        pass

    def delete_bank(self, bank_id):
        raise AssertionError(f"The example must not delete a bank automatically: {bank_id}")

    async def aretain(self, **kwargs):
        return self.retain(**kwargs)

    async def arecall(self, **kwargs):
        return self.recall(**kwargs)

    async def areflect(self, **kwargs):
        return self.reflect(**kwargs)

    async def aclose(self):
        pass


class PythonSdkExampleTests(TestCase):
    def run_example(self, *, mcp_enabled=True):
        _FakeClient.banks = set()
        _FakeClient.mcp_enabled = mcp_enabled
        client_module = ModuleType("memoranexus_client")
        client_module.MemoraNexus = _FakeClient
        with patch.dict(sys.modules, {"memoranexus_client": client_module}):
            with contextlib.redirect_stdout(io.StringIO()):
                runpy.run_path(str(EXAMPLE), run_name="__main__")
        self.assertEqual(len(_FakeClient.banks), 1)
        bank = next(iter(_FakeClient.banks))
        self.assertRegex(bank, r"^python-sdk-example-[0-9a-f]{32}$")
        return bank

    def test_no_deletion_by_default(self):
        self.run_example()

    def test_consecutive_runs_use_different_banks(self):
        self.assertNotEqual(self.run_example(), self.run_example())

    def test_disabled_mcp_does_not_interrupt_http_examples(self):
        self.run_example(mcp_enabled=False)
