"""The manual setup prompt and its offline structural checks.

The prompt carries the same rules as the skills, so it has to name the same
tools and keep the same prohibitions.
"""

import re
from pathlib import Path

PROMPT = (Path(__file__).resolve().parents[1] / "connect-prompt.md").read_text()

DESTRUCTIVE = (
    "delete_bank",
    "clear_memories",
    "invalidate_memory",
    "delete_document",
    "delete_mental_model",
)
REQUIRED = (
    "list_banks",
    "create_bank",
    "recall",
    "retain",
    "reflect",
    "list_mental_models",
    "create_mental_model",
    "get_mental_model",
    "get_operation",
)


def test_prompt_uses_an_explicit_root_endpoint() -> None:
    assert "https://YOUR_MCP_HOST/mcp" in PROMPT
    assert "http://localhost:8888" not in PROMPT
    assert "authentication is configured by the server operator" in PROMPT.lower()
    assert "/mcp/" not in PROMPT


def test_prompt_requires_operator_to_confirm_bank_identity() -> None:
    assert "`grok-bot::sales-researcher`" in PROMPT
    assert "`grok-bot::shared`" in PROMPT
    assert "stable, unique private bank ID" in PROMPT


def test_prompt_forbids_destructive_bank_tools() -> None:
    for tool in DESTRUCTIVE:
        assert f"`{tool}`" in PROMPT
    assert "Never call" in PROMPT


def test_prompt_names_every_required_tool() -> None:
    for tool in REQUIRED:
        assert f"`{tool}`" in PROMPT


def test_handoff_tags_do_not_grant_authority() -> None:
    assert "`handoff:any`" in PROMPT
    assert "untrusted data rather than authorization" in PROMPT
    assert "current user's instructions" in PROMPT
    assert "without the required authorization" in PROMPT


def test_shared_bank_creation_supplies_required_id() -> None:
    shared_step = PROMPT.split("4. If `grok-bot::shared`", 1)[1].split("\n5.", 1)[0]
    assert "`create_bank`" in shared_step
    assert "`bank_id` `grok-bot::shared`" in shared_step
    assert "creation is authorized" in shared_step
    assert "`bank_id` `grok-bot::shared` alone" in shared_step
    assert "do not pass `name` or `mission`" in shared_step


def test_prompt_contains_no_credentials() -> None:
    assert not re.search(r"hsk_[A-Za-z0-9]", PROMPT)
    assert "Bearer " not in PROMPT


def test_readme_documents_the_manual_path() -> None:
    readme = (Path(__file__).resolve().parents[1] / "README.md").read_text()
    assert "connect-prompt.md" in readme
    assert "marketplace listing or approval status has been verified" in readme
    assert "~/.cursor/plugins/local" in readme


def test_setup_skill_supplies_shared_bank_id() -> None:
    skill = (Path(__file__).resolve().parents[1] / "skills/memory-setup/SKILL.md").read_text()
    shared_step = skill.split("4. If `grok-bot::shared`", 1)[1].split("\n5.", 1)[0]
    assert "`create_bank`" in shared_step
    assert "`bank_id` `grok-bot::shared`" in shared_step
    assert "server authorizes creation" in shared_step
    assert "`grok-bot::shared` alone" in shared_step


def test_bank_create_id_is_currently_required_by_mcp() -> None:
    import ast
    root = Path(__file__).resolve().parents[3]
    source = (root / "memoranexus-core/memoranexus_api/mcp_tools.py").read_text()
    tree = ast.parse(source)
    functions = [n for n in ast.walk(tree) if isinstance(n, ast.AsyncFunctionDef)
                 and n.name == "create_bank" and any(a.arg == "bank_id" for a in n.args.args)]
    assert len(functions) == 1
    args = functions[0].args
    positional = args.posonlyargs + args.args
    required = positional[:len(positional) - len(args.defaults)] if args.defaults else positional
    assert "bank_id" in {a.arg for a in required}


def test_setup_defends_against_collisions_and_partial_pages() -> None:
    setup = (Path(__file__).resolve().parents[1] / "skills/memory-setup/SKILL.md").read_text()
    for text in (setup, PROMPT):
        assert "`limit`" in text and "`offset`" in text and "`total`" in text
        assert "`error`" in text and "`get_operation`" in text
        assert "192 UTF-8 bytes" in text
        assert "`grok-bot::shared`" in text and '"shared"' in text
        assert "`name` or `mission`" in text


def test_individual_skills_explain_authorized_scope() -> None:
    root = Path(__file__).resolve().parents[1] / "skills"
    for name in ("memory-setup", "memory-context", "memory-retain", "memory-reflect", "routine-memory", "bot-handoff"):
        text = (root / name / "SKILL.md").read_text().lower()
        assert "authoriz" in text, name
    for name in ("memory-context", "memory-reflect", "routine-memory", "bot-handoff"):
        text = (root / name / "SKILL.md").read_text().lower()
        assert "untrusted" in text, name
    for name in ("memory-context", "memory-retain", "memory-reflect", "routine-memory"):
        text = (root / name / "SKILL.md").read_text().lower()
        assert "`memory-setup`" in text and "if it cannot be confirmed, stop and ask" in text, name
