"""A cookbook sync must never invent a source or modify pages before configuration."""

import json

import pytest

from memoranexus_dev import sync_cookbook


def test_missing_source_exits_before_touching_docs_or_network(monkeypatch):
    monkeypatch.delenv("MEMORANEXUS_COOKBOOK_REPO", raising=False)
    monkeypatch.setattr(sync_cookbook, "get_docs_dir", lambda: pytest.fail("documents must not be accessed"))
    monkeypatch.setattr(sync_cookbook.subprocess, "run", lambda *a, **k: pytest.fail("network must not be called"))
    with pytest.raises(SystemExit, match="MEMORANEXUS_COOKBOOK_REPO"):
        sync_cookbook.main()


@pytest.mark.parametrize("value", ["http://example.invalid/repo.git", "https://user:password@example.invalid/repo.git"])
def test_invalid_source_is_rejected(monkeypatch, value):
    monkeypatch.setenv("MEMORANEXUS_COOKBOOK_REPO", value)
    with pytest.raises(SystemExit, match="HTTPS URL without embedded credentials"):
        sync_cookbook.get_cookbook_repo()


def test_generated_pages_link_to_the_configured_repository(tmp_path, monkeypatch):
    source = "https://example.invalid/owner/cookbook.git"
    monkeypatch.setenv("MEMORANEXUS_COOKBOOK_REPO", source)
    repo = sync_cookbook.get_cookbook_repo()
    cookbook = tmp_path / "cookbook"
    notebooks = cookbook / "notebooks"
    apps = cookbook / "applications" / "demo"
    notebooks.mkdir(parents=True)
    apps.mkdir(parents=True)
    (notebooks / "demo.ipynb").write_text(json.dumps({"cells": [{"cell_type": "markdown", "source": ["# Demo\n"]}]}))
    (apps / "README.md").write_text('---\ndescription: "Example"\n---\n\n# Example\n')
    recipes_out = tmp_path / "recipes"
    apps_out = tmp_path / "apps"
    recipes_out.mkdir()
    apps_out.mkdir()
    assert len(sync_cookbook.process_notebooks(cookbook, recipes_out, repo)) == 1
    assert len(sync_cookbook.process_applications(cookbook, apps_out, repo)) == 1
    for path in (recipes_out / "demo.md", apps_out / "demo.md"):
        content = path.read_text()
        assert "https://example.invalid/owner/cookbook" in content
        assert "vectorize-io" not in content
