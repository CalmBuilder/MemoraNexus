"""The independently installed provider must not require a monorepo checkout."""

import re
import tomllib
from pathlib import Path
from urllib.parse import urlsplit


def test_plugin_dependencies_use_matching_release_wheels() -> None:
    project = tomllib.loads((Path(__file__).parents[1] / "pyproject.toml").read_text())
    sources = project["tool"]["uv"]["sources"]
    versions = set()

    for package in ("memoranexus-sdk", "memoranexus-embed"):
        source = sources[package]
        assert "path" not in source, f"{package} must work outside the monorepo"
        url = urlsplit(source["url"])
        assert url.scheme == "https" and url.hostname == "github.com"
        match = re.fullmatch(
            rf"/CalmBuilder/MemoraNexus/releases/download/v(\d+\.\d+\.\d+)/"
            rf"{package.replace('-', '_')}-(\d+\.\d+\.\d+)-py3-none-any\.whl",
            url.path,
        )
        assert match is not None and match.group(1) == match.group(2)
        versions.add(match.group(1))

    assert len(versions) == 1, "SDK and embedded manager must come from the same release"
