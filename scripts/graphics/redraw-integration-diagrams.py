#!/usr/bin/env python3
"""Recreate historical integration illustrations as editable vector diagrams.

These illustrations describe the historical articles, not verified current
integrations. Their labels deliberately distinguish the two.
"""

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
PREFIX = "memoranexus-docs/static/img/blog/"
FOOTER = "Historical illustration; verify integration and authorization in your deployment."


def prompt_preview() -> str:
    body = box(105, 233, 990, 115, "System message", "Core extraction instructions and memory format")
    body += arrow(600, 351, 600, 397)
    body += box(105, 400, 990, 125, "User message", "Input content and optional retain_mission")
    body += text(600, 563, "Preview the messages before applying configuration", "small")
    return frame("Prompt preview", "See the messages used for a retain operation", body, FOOTER)


def knowledge_tools() -> str:
    body = box(55, 234, 273, 115, "MCP client", "one connection")
    body += arrow(331, 291, 411, 291)
    body += box(415, 226, 730, 132, "Memory and knowledge base", "Retain and recall alongside seven page tools")
    tools = [
        "get_knowledge_base_tree", "search_knowledge_base", "get_knowledge_page",
        "create_knowledge_folder", "create_knowledge_page", "update_knowledge_node", "delete_knowledge_node",
    ]
    for i, name in enumerate(tools):
        column, row = divmod(i, 4)
        body += text(82 + column * 520, 413 + row * 39, name, "small", "start")
    body += text(600, 574, "Names shown are the names in the historical article", "small")
    return frame("Knowledge base over MCP", "Seven historical page tools on the same connection", body, FOOTER)


def haystack() -> str:
    body = box(75, 230, 225, 110, "User", "question")
    body += arrow(304, 285, 390, 285)
    body += box(395, 230, 320, 110, "Haystack agent", "model and response")
    body += arrow(720, 285, 898, 285)
    body += box(900, 230, 220, 110, "Response", "answer")
    body += arrow(495, 417, 495, 344)
    body += text(425, 382, "RECALL", "small")
    body += arrow(620, 344, 620, 416)
    body += text(680, 382, "RETAIN", "small")
    body += box(365, 420, 390, 104, "Persistent memory bank", "sessions 1 · 2 · 3")
    body += text(600, 564, "Recall before a turn; retain after a turn", "small")
    return frame("Persistent memory for Haystack", "A historical agent integration flow", body, FOOTER)


def strands() -> str:
    body = box(70, 248, 300, 120, "Strands agent", "reads with ls · cat · grep")
    body += arrow(374, 307, 457, 307)
    body += box(462, 218, 655, 112, "kestrel/", "workspace memory as files")
    for i, item in enumerate(("pages/deploying-kestrel.md", "memories/index.md", "memories/<topic>.md")):
        body += text(522, 380 + i * 53, item, "label", "start")
    body += text(790, 561, "Browse and read project context", "small")
    return frame("Agent memory as files", "A historical Strands integration concept", body, FOOTER)


def coding_agents() -> str:
    body = box(433, 415, 334, 112, "Shared memory bank", "one source of project context")
    for i, name in enumerate(("pi", "Qwen Code", "DeepAgents Dcode", "opencode 2")):
        x = 55 + i * 285
        body += box(x, 230, 245, 100, name, "coding agent")
        body += arrow(x + 122, 334, 475 + i * 83, 411, True)
    body += text(600, 565, "Four historical harnesses sharing memory", "small")
    return frame("Coding agents and shared memory", "Project context can move between agent sessions", body, FOOTER)


def eliza() -> str:
    body = box(75, 260, 260, 125, "User", "conversation")
    body += arrow(338, 322, 425, 322, True)
    body += box(430, 260, 300, 125, "elizaOS agent", "reply")
    body += arrow(735, 290, 834, 290)
    body += text(784, 277, "RETAIN", "small")
    body += arrow(834, 358, 735, 358)
    body += text(784, 345, "RECALL", "small")
    body += box(840, 244, 280, 158, "Memory bank", "persistent context")
    body += text(600, 501, "Recall before a reply · retain after the turn", "label")
    return frame("Persistent memory for elizaOS", "A historical conversation integration", body, FOOTER)


def omnigent() -> str:
    body = ""
    for i, label in enumerate(("Claude Code / Codex", "Cursor / OpenCode", "Hermes / Pi")):
        y = 220 + i * 112
        body += box(65, y, 260, 88, label, "agent")
        body += arrow(330, y + 44, 435, 327 + i * 39)
    body += box(440, 296, 280, 140, "Omnigent", "agent orchestration")
    body += arrow(725, 366, 810, 366, True)
    body += box(815, 296, 305, 140, "Memory bank", "retain · recall · reflect")
    body += text(600, 566, "Multiple harnesses can share a single bank", "small")
    return frame("One bank across agent harnesses", "A historical Omnigent integration", body, FOOTER)


def oh_my_pi() -> str:
    body = box(65, 263, 305, 140, "Coding agent", "session context")
    body += arrow(375, 291, 523, 291)
    body += text(450, 276, "RETAIN", "small")
    body += arrow(523, 371, 375, 371)
    body += text(450, 356, "RECALL", "small")
    body += box(530, 231, 600, 203, "Memory bank", "preferences · project conventions · decisions")
    body += text(830, 383, "project tags · mental models", "small")
    body += '<path d="M1080 438 C1135 500 1025 520 995 440" class="arrow" marker-end="url(#arrow)"/>'
    body += text(1080, 511, "REFLECT", "small")
    body += text(600, 571, "Recall at session start · retain at session end", "label")
    return frame("Memory for a coding agent", "A historical oh-my-pi integration", body, FOOTER)


def move_bank() -> str:
    body = box(80, 253, 425, 185, "Source memory bank", "documents · facts")
    body += text(292, 395, "mental models · attachments", "small")
    body += arrow(513, 347, 675, 347)
    body += box(683, 253, 435, 185, "Destination", "portable memory")
    body += text(600, 526, "Conceptual migration: check supported formats and versions", "small")
    return frame("Move a memory bank", "A historical illustration of memory portability", body, FOOTER)


def eve() -> str:
    body = box(80, 252, 290, 145, "eve agent", "conversation")
    body += arrow(376, 290, 690, 290)
    body += text(535, 275, "RETAIN AFTER TURN", "small")
    body += arrow(690, 361, 376, 361)
    body += text(535, 346, "RECALL BEFORE TURN", "small")
    body += box(695, 252, 425, 145, "Memory bank", "persistent context across turns")
    body += text(600, 512, "Remember context between conversations", "label")
    return frame("Persistent memory for eve", "A historical agent integration flow", body, FOOTER)


ART = {
    PREFIX + "prompt-preview-brand.svg": prompt_preview,
    PREFIX + "knowledge-base-mcp-tools-brand.svg": knowledge_tools,
    PREFIX + "haystack-persistent-memory-brand.svg": haystack,
    PREFIX + "strands-stash-brand.svg": strands,
    PREFIX + "coding-agents-050-four-harnesses-brand.svg": coding_agents,
    PREFIX + "eliza-agent-memory-brand.svg": eliza,
    PREFIX + "omnigent-persistent-memory-brand.svg": omnigent,
    PREFIX + "oh-my-pi-memoranexus-memory-brand.svg": oh_my_pi,
    PREFIX + "move-a-memory-bank-brand.svg": move_bank,
    PREFIX + "eve-persistent-memory-brand.svg": eve,
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    stale = []
    for name, draw in ART.items():
        path = ROOT / name
        svg = draw()
        if args.check:
            if not path.is_file() or path.read_text() != svg:
                stale.append(name)
        else:
            path.write_text(svg)
    print(f"{len(ART)} integration diagrams {'checked' if args.check else 'created'}.")
    if stale:
        print("Out of date:", *stale, sep="\n")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
