#!/usr/bin/env python3
"""Recreate historical guide illustrations with current authorization caveats."""
from __future__ import annotations

import argparse
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("memory_diagrams", Path(__file__).with_name("redraw-memory-diagrams.py"))
assert SPEC and SPEC.loader
diagrams = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(diagrams)
box, arrow, text, frame = diagrams.box, diagrams.arrow, diagrams.text, diagrams.frame
IMG = "memoranexus-docs/static/img/"
SAFE = "Banks and tags organize data; authentication and authorization must be implemented separately."


def requirements() -> str:
    body = box(55, 240, 340, 150, "Session history", "user context across conversations")
    body += box(430, 240, 340, 150, "Learn preferences", "use relevant past interactions")
    body += box(805, 240, 340, 150, "Personalized replies", "apply context to user needs")
    body += text(600, 480, "Use only data the caller is authorized to access", "label")
    return frame("Per-user memory requirements", "Three application goals for personalized agents", body, SAFE)


def full_guide() -> str:
    body = ""
    for i, (title, subtitle) in enumerate((
        ("Session history", "context across conversations"),
        ("Learn preferences", "use relevant past interactions"),
        ("Personalized replies", "apply context to user needs"),
    )):
        body += box(55 + i * 375, 202, 340, 94, title, subtitle)
    steps = (
        ("1 · Connect", "SDK or HTTP API"),
        ("2 · Identify", "user and metadata"),
        ("3 · Retain", "save memory with context"),
        ("4 · Organize", "configure mental models"),
        ("5 · Recall", "query relevant memory"),
        ("6 · Use", "send context to the model"),
    )
    for i, (title, subtitle) in enumerate(steps):
        x, y = 55 + (i % 3) * 375, 330 + (i // 3) * 111
        body += box(x, y, 340, 84, title, subtitle, "#69aef4")
    body += text(600, 579, "Model-based extraction and reasoning require a configured model", "small")
    return frame("Per-user agent memory", "Personalized assistants: requirements and a six-step conceptual workflow", body, SAFE)


def partitioning() -> str:
    body = box(80, 250, 440, 135, "Memory banks", "organize users or applications")
    body += text(600, 325, "+", "title")
    body += box(680, 250, 440, 135, "Tags", "filter memories within a bank", "#69aef4")
    body += text(600, 485, "The application must authenticate callers and enforce access rules", "label")
    return frame("Organizing memory by user", "A conceptual view of banks and tags", body, SAFE)


def wrapper_code() -> str:
    body = '<rect x="75" y="211" width="1050" height="305" rx="18" fill="#0a2337" stroke="#58cfc2" stroke-opacity=".65"/>'
    lines = (
        "from openai import OpenAI",
        "from memoranexus_litellm import wrap_openai",
        "",
        'client = wrap_openai(OpenAI(), bank_id="example-bank")',
        "response = client.chat.completions.create(",
        '    model="YOUR_MODEL",',
        '    messages=[{"role": "user", "content": "Tell me about Alice"}],',
        ")",
    )
    for i, line in enumerate(lines):
        body += text(112, 253 + 32 * i, line, "small", "start")
    body += text(600, 564, "Illustrative wrapper usage; configure your own model and integration", "small")
    return frame("Adding memory to an LLM client", "An illustrative Python wrapper example", body, "Verify integration compatibility and configure credentials before use.")


def hermes_migration() -> str:
    steps = (("Inspect", "existing configuration"), ("Choose", "memory provider"), ("Migrate", "review compatible data"), ("Verify", "recall in a test session"))
    body = ""
    for i, (title, subtitle) in enumerate(steps):
        x = 55 + 285 * i
        body += box(x, 280, 235, 125, title, subtitle)
        if i < len(steps) - 1:
            body += arrow(x + 240, 342, x + 279, 342)
    body += text(600, 510, "Migration is a historical guide, not a verified installed integration", "small")
    return frame("Memory migration with Hermes", "A historical integration guide", body, "Verify the target integration, versions and authorization in your deployment.")


ART = {
    IMG + "per-user-memory-requirements-brand.svg": requirements,
    IMG + "per-user-memory-brand.svg": full_guide,
    IMG + "blog/per-user-multi-tenant-agent-memory-brand.svg": partitioning,
    IMG + "migration-code-brand.svg": wrapper_code,
    IMG + "blog/migrate-memoranexus-hermes-brand.svg": hermes_migration,
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    stale = []
    for name, draw in ART.items():
        path, value = ROOT / name, draw()
        if args.check:
            if not path.is_file() or path.read_text() != value:
                stale.append(name)
        else:
            path.write_text(value)
    print(f"{len(ART)} context guide illustrations {'checked' if args.check else 'created'}.")
    if stale:
        print("Out of date:", *stale, sep="\n")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
