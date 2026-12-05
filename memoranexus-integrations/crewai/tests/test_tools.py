"""Unit tests for MemoraNexusReflectTool."""

from unittest.mock import MagicMock, patch

from memoranexus_crewai import MemoraNexusReflectTool, configure, reset_config
from memoranexus_crewai.errors import MemoraNexusError

import pytest


def _passthrough(fn, *args, **kwargs):
    """Replace call_sync with direct call for testing."""
    return fn(*args, **kwargs)


class TestReflectTool:
    def setup_method(self):
        reset_config()
        configure(memoranexus_api_url="http://localhost:8888")

    def teardown_method(self):
        reset_config()

    @patch("memoranexus_crewai.tools.call_sync", side_effect=_passthrough)
    def test_reflect_returns_text(self, _mock_cs):
        tool = MemoraNexusReflectTool(bank_id="test-bank")
        mock_client = MagicMock()
        mock_result = MagicMock()
        mock_result.text = "The user is a Python developer who..."
        mock_client.reflect.return_value = mock_result
        tool._local.client = mock_client

        result = tool._run("What do you know about the user?")

        assert result == "The user is a Python developer who..."
        mock_client.reflect.assert_called_once()

    @patch("memoranexus_crewai.tools.call_sync", side_effect=_passthrough)
    def test_reflect_empty_returns_fallback(self, _mock_cs):
        tool = MemoraNexusReflectTool(bank_id="test-bank")
        mock_client = MagicMock()
        mock_result = MagicMock()
        mock_result.text = ""
        mock_client.reflect.return_value = mock_result
        tool._local.client = mock_client

        result = tool._run("anything")
        assert "No relevant memories" in result

    @patch("memoranexus_crewai.tools.call_sync", side_effect=_passthrough)
    def test_reflect_passes_context(self, _mock_cs):
        tool = MemoraNexusReflectTool(
            bank_id="test-bank",
            reflect_context="Agent is a delivery robot.",
        )
        mock_client = MagicMock()
        mock_result = MagicMock()
        mock_result.text = "Synthesized answer"
        mock_client.reflect.return_value = mock_result
        tool._local.client = mock_client

        tool._run("Where is Alice?")

        call_kwargs = mock_client.reflect.call_args[1]
        assert call_kwargs["context"] == "Agent is a delivery robot."
        assert call_kwargs["bank_id"] == "test-bank"
        assert call_kwargs["budget"] == "mid"

    @patch("memoranexus_crewai.tools.call_sync", side_effect=_passthrough)
    def test_reflect_passes_budget(self, _mock_cs):
        tool = MemoraNexusReflectTool(bank_id="test-bank", budget="high")
        mock_client = MagicMock()
        mock_result = MagicMock()
        mock_result.text = "answer"
        mock_client.reflect.return_value = mock_result
        tool._local.client = mock_client

        tool._run("query")

        call_kwargs = mock_client.reflect.call_args[1]
        assert call_kwargs["budget"] == "high"

    @patch("memoranexus_crewai.tools.call_sync", side_effect=_passthrough)
    def test_reflect_raises_memoranexus_error_on_failure(self, _mock_cs):
        tool = MemoraNexusReflectTool(bank_id="test-bank")
        mock_client = MagicMock()
        mock_client.reflect.side_effect = RuntimeError("timeout")
        tool._local.client = mock_client

        with pytest.raises(MemoraNexusError, match="Reflect failed"):
            tool._run("query")

    def test_tool_metadata(self):
        tool = MemoraNexusReflectTool(bank_id="test-bank")
        assert tool.name == "memoranexus_reflect"
        assert "reflect" in tool.description.lower()
        assert "memories" in tool.description.lower()
