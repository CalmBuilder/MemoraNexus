"""Offline checks of local plugin manifests; no marketplace or client is contacted.

Current third-party marketplace acceptance requirements and client compatibility are
not verified by these tests.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

PLUGIN_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = PLUGIN_DIR.parent.parent
MCP_JSON = PLUGIN_DIR / "mcp.json"
KEBAB = re.compile(r"^[a-z0-9][a-z0-9.-]*$")


class VariablesSchema(BaseModel):
    # Property names are whatever the plugin declares, so this stays a dynamic mapping.
    properties: dict[str, Any] = {}


class PluginManifest(BaseModel):
    model_config = ConfigDict(extra="allow", populate_by_name=True)

    name: str
    description: str
    version: str
    homepage: str | None = None
    logo: str
    skills: str
    mcp_servers: str = Field(alias="mcpServers")
    variables: VariablesSchema = VariablesSchema()


class McpServer(BaseModel):
    model_config = ConfigDict(extra="forbid")

    url: str
    headers: dict[str, str] | None = None


class McpConfig(BaseModel):
    # Keyed by server id, which the plugin chooses.
    mcp_servers: dict[str, McpServer] = Field(alias="mcpServers")


class MarketplaceEntry(BaseModel):
    model_config = ConfigDict(extra="allow")

    name: str
    source: str
    version: str


class Marketplace(BaseModel):
    model_config = ConfigDict(extra="allow")

    name: str
    plugins: list[MarketplaceEntry]


def _plugin() -> PluginManifest:
    return PluginManifest.model_validate_json((PLUGIN_DIR / ".cursor-plugin" / "plugin.json").read_text())


def _mcp() -> McpConfig:
    return McpConfig.model_validate_json(MCP_JSON.read_text())


def _marketplace() -> Marketplace:
    return Marketplace.model_validate_json((REPO_ROOT / ".cursor-plugin" / "marketplace.json").read_text())


def _assert_relative_inside(base: Path, rel: str) -> Path:
    assert not rel.startswith("/"), f"absolute path: {rel}"
    assert ".." not in Path(rel).parts, f"path escapes the plugin: {rel}"
    target = (base / rel).resolve()
    assert target.exists(), f"missing: {rel}"
    return target


def test_name_is_kebab_case_and_described() -> None:
    plugin = _plugin()
    assert KEBAB.match(plugin.name)
    assert plugin.description.strip()


def test_component_paths_are_relative_and_exist() -> None:
    plugin = _plugin()
    for rel in (plugin.skills, plugin.mcp_servers, plugin.logo):
        _assert_relative_inside(PLUGIN_DIR, rel)


def test_logo_is_a_square_svg() -> None:
    # This verifies the local resource only, not marketplace size requirements.
    from xml.etree import ElementTree
    svg = ElementTree.parse(PLUGIN_DIR / _plugin().logo).getroot()
    assert svg.tag.endswith("}svg")
    view_box = [float(value) for value in svg.attrib["viewBox"].split()]
    assert len(view_box) == 4 and view_box[2] > 0 and view_box[2] == view_box[3]


def test_mcp_example_defaults_to_local_without_credentials() -> None:
    # This local example does not prove OAuth support or third-party client behavior.
    servers = _mcp().mcp_servers
    assert list(servers) == ["memoranexus"]
    assert servers["memoranexus"].url == "http://localhost:8888/mcp"
    assert servers["memoranexus"].headers is None
    assert "${" not in MCP_JSON.read_text()


def test_every_mcp_variable_is_declared() -> None:
    used = set(re.findall(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}", MCP_JSON.read_text()))
    declared = set(_plugin().variables.properties)
    assert used <= declared, f"undeclared variables: {used - declared}"


def test_marketplace_lists_this_plugin() -> None:
    plugin = _plugin()
    marketplace = _marketplace()
    assert KEBAB.match(marketplace.name)
    names = [entry.name for entry in marketplace.plugins]
    assert len(names) == len(set(names)), "plugin names must be unique"
    entry = next(entry for entry in marketplace.plugins if entry.name == plugin.name)
    assert _assert_relative_inside(REPO_ROOT, entry.source) == PLUGIN_DIR
    assert entry.version == plugin.version


def test_readme_documents_configuration() -> None:
    readme = (PLUGIN_DIR / "README.md").read_text()
    assert "grok-bot::shared" in readme
    assert "OAuth" in readme


def test_docs_source_exists_and_homepage_is_optional() -> None:
    # No official website has been configured. If an operator later supplies a
    # homepage, only its syntax is checked here, not ownership or reachability.
    from urllib.parse import urlsplit
    homepage = _plugin().homepage
    if homepage is not None:
        parsed = urlsplit(homepage)
        assert parsed.scheme in ("http", "https") and parsed.hostname
    assert (REPO_ROOT / "memoranexus-docs" / "docs-integrations" / f"{PLUGIN_DIR.name}.md").exists()
