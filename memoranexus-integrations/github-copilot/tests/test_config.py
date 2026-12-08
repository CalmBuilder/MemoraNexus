"""Tests for config loading."""

import json

from memoranexus_copilot.config import DEFAULT_BANK_ID, DEFAULT_MEMORANEXUS_API_URL, load_config


def test_defaults(tmp_path):
    cfg = load_config(config_file=tmp_path / "missing.json", env={})
    assert cfg.memoranexus_api_url == DEFAULT_MEMORANEXUS_API_URL
    assert cfg.memoranexus_api_token is None
    assert cfg.bank_id == DEFAULT_BANK_ID


def test_file_values(tmp_path):
    p = tmp_path / "copilot.json"
    p.write_text(json.dumps({"memoranexusApiToken": "t", "bankId": "proj"}))
    cfg = load_config(config_file=p, env={})
    assert cfg.memoranexus_api_token == "t"
    assert cfg.bank_id == "proj"


def test_env_overrides_file(tmp_path):
    p = tmp_path / "copilot.json"
    p.write_text(json.dumps({"bankId": "from-file"}))
    cfg = load_config(config_file=p, env={"MEMORANEXUS_COPILOT_BANK_ID": "from-env", "MEMORANEXUS_API_TOKEN": "k"})
    assert cfg.bank_id == "from-env"
    assert cfg.memoranexus_api_token == "k"


def test_malformed_file_falls_back(tmp_path):
    p = tmp_path / "copilot.json"
    p.write_text("{ broken")
    assert load_config(config_file=p, env={}).bank_id == DEFAULT_BANK_ID
