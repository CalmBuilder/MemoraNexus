#!/usr/bin/env python3
"""Redraw historical concept figures as vector diagrams, without old bitmaps.

Requires matplotlib and a CJK font (MEMORANEXUS_CHART_FONT may override the
default). Optional --preview-dir writes PNGs only to the supplied directory.
All examples are illustrative; this script does not call models or services.
"""

from __future__ import annotations

import argparse
from decimal import Decimal
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

from redraw_historical_numeric_figures import (
    BACKGROUND,
    BLUE,
    GRID,
    INK,
    MUTED,
    ORANGE,
    OUT_DIR,
    TEAL,
    VIOLET,
    frame,
    save as save_svg,
    setup_font,
    style_axis,
)


def canvas(title: str, subtitle: str):
    fig = frame(title, subtitle)
    ax = fig.add_axes([0.045, 0.18, 0.91, 0.61])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.set_axis_off()
    return fig, ax


def card(ax, x, y, width, height, title, lines, *, color=TEAL, fill="white", fontsize=12):
    ax.add_patch(
        FancyBboxPatch(
            (x, y), width, height, boxstyle="round,pad=0.5,rounding_size=2",
            linewidth=1.5, edgecolor=color, facecolor=fill,
        )
    )
    labels = [ax.text(x + 2, y + height - 5, title, ha="left", va="top", color=color,
                      weight="bold", fontsize=fontsize + 1)]
    for index, line in enumerate(lines):
        labels.append(ax.text(x + 2, y + height - 12 - 6 * index, line, ha="left", va="top",
                              color=INK, fontsize=fontsize))
    for label in labels:
        label._memoranexus_card_bounds = (x, y, width, height)


def arrow(ax, start, end, color=TEAL):
    ax.annotate(
        "", xy=end, xytext=start,
        arrowprops={"arrowstyle": "-|>", "color": color, "lw": 2, "mutation_scale": 15},
    )


def save(fig, output: Path, title: str, description: str, preview_dir: Path | None):
    # Fail instead of silently clipping English labels inside the concept cards.
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    for ax in fig.axes:
        for label in ax.texts:
            bounds = getattr(label, "_memoranexus_card_bounds", None)
            if bounds is None:
                continue
            x, y, width, height = bounds
            left, bottom = ax.transData.transform((x, y))
            right, top = ax.transData.transform((x + width, y + height))
            box = label.get_window_extent(renderer)
            if box.x0 < left - 2 or box.x1 > right + 2 or box.y0 < bottom - 2 or box.y1 > top + 2:
                raise ValueError(f"Card text exceeds bounds in {output.name}: {label.get_text()!r}")
    save_svg(fig, output, title, description, preview_dir)


def footer(fig, first: str, second: str):
    fig.text(0.055, 0.11, first, color=MUTED, fontsize=11)
    fig.text(0.055, 0.075, second, color=TEAL, fontsize=11, weight="bold")


def draw_provenance(preview_dir: Path | None):
    fig, ax = canvas(
        "Where facts came from: attachment provenance",
        "Historical illustration  ·  Error, request ID and bank name are fictional",
    )
    card(ax, 1, 36, 24, 50, "Input", [
        "Text: an upload failed",
        "Screenshot #1: PNG error",
        "ATTACHMENT_DIMENSION_MISMATCH",
        "req_example_001 / demo-support",
    ], fontsize=10.5)
    card(ax, 36, 44, 25, 35, "Extract and attribute", [
        "Read attachments in order",
        "Record needed attachment IDs",
        "Discard invalid IDs; do not guess",
    ], color=BLUE, fontsize=10.5)
    card(ax, 72, 58, 27, 28, "Fact A: size mismatch", [
        "Source: screenshot #1",
        "Attach only needed images",
    ], fontsize=10.5)
    card(ax, 72, 18, 27, 28, "Fact B: text-only content", [
        "Source: example text",
        "Do not auto-cite nearby images",
    ], color=VIOLET, fontsize=10.5)
    arrow(ax, (25, 61), (35, 61))
    arrow(ax, (61, 62), (71, 72))
    arrow(ax, (61, 58), (71, 32))
    footer(
        fig, "Attachment attribution is model-dependent and may be inaccurate; unresolved references are not guessed.",
        "Historical upstream illustration, not a real screenshot; behavior depends on model, extraction mode and configuration.",
    )
    save(
        fig, OUT_DIR / "screenshot-agent-memory-brand.svg",
        "Historical illustration: per-fact attachment provenance",
        "Fictional text and PNG error screenshot enter extraction. A fact that uses the screenshot cites it; a text-only fact does not automatically cite it. Unresolved attachment IDs are discarded.",
        preview_dir,
    )


def draw_facts(preview_dir: Path | None):
    fig, ax = canvas(
        "Move facts, then consolidate for the target task",
        "Six sources are illustrative  ·  Original documents and facts provide traceable evidence",
    )
    for i in range(6):
        y = 78 - i * 12
        card(ax, 2, y, 23, 10, f"Source {i + 1}: doc / fact", [], color=BLUE, fontsize=9.5)
        arrow(ax, (25, y + 5), (35, 52), color="#83a4ac")
    card(ax, 36, 34, 24, 36, "Target bank", [
        "Import source documents and facts",
        "Optionally omit old observations",
        "Keep sources for verification",
    ], fontsize=10.5)
    card(ax, 73, 34, 25, 36, "Re-consolidate for target", [
        "Synthesize relevant facts",
        "Create traceable observations",
        "Configure and run consolidation",
    ], color=VIOLET, fontsize=10.5)
    arrow(ax, (60, 52), (72, 52))
    footer(
        fig, "The six sources are examples; distinguish original facts, old observations and newly consolidated results.",
        "Historical upstream illustration; consolidation may call a model and incur costs. Behavior depends on version and configuration.",
    )
    save(
        fig, OUT_DIR / "bring-facts-not-beliefs-brand.svg",
        "Historical illustration: migrate facts and re-consolidate",
        "Documents or facts from six example sources enter a target bank. Old observations can be omitted, then the target task is re-consolidated with sources retained.",
        preview_dir,
    )


def draw_prompt(preview_dir: Path | None):
    fig = frame(
        "On-demand retrieval and continuously loaded context",
        "The article uses a six-week, approximately 2,000-token example; the curve is not measured",
    )
    ax = fig.add_axes([0.095, 0.35, 0.84, 0.38])
    style_axis(ax)
    weeks = [1, 2, 3, 4, 5, 6]
    # Positions illustrate the direction only: the article supplies no measured
    # intermediate weekly series. The vertical axis intentionally has no ticks.
    curve = [0.17, 0.23, 0.36, 0.52, 0.72, 0.94]
    ax.fill_between(weeks, curve, 0.12, color="#f8dedc", alpha=0.85)
    ax.plot(weeks, curve, color="#c65f5b", linewidth=3)
    ax.plot([1, 6], [0.26, 0.26], color=TEAL, linewidth=2.5)
    ax.scatter([6], [0.94], color="#c65f5b", s=40, zorder=3)
    ax.annotate("Week 6: ~2,000 tokens\n(article example)", xy=(6, 0.94), xytext=(5.78, 1.03),
                ha="right", color="#a64645", fontsize=12)
    ax.text(1.05, 0.29, "Context needed for this task (illustrative)", color=TEAL, fontsize=11)
    ax.set_xlim(1, 6.1)
    ax.set_ylim(0.12, 1.13)
    ax.set_xticks([1, 2, 3, 4, 5, 6], [f"Week {w}" for w in weeks])
    ax.set_yticks([])
    ax.set_xlabel("Time (example)", fontsize=11, color=MUTED)
    ax.set_ylabel("Context size (no numeric scale)", fontsize=11, color=MUTED)
    footer(
        fig, "The curve and intermediate points are illustrative, not weekly measurements; retrieval can also miss information.",
        "Actual token use and cost depend on model, context, caching, retrieval and number of calls.",
    )
    save(
        fig, OUT_DIR / "stop-growing-your-system-prompt-brand.svg",
        "Historical illustration: prompts and retrieval",
        "The article assumes approximately 2,000 tokens of continuously loaded prompt after six weeks. The curve and intermediate points are illustrative, not measurements. Costs depend on model, caching and other conditions.",
        preview_dir,
    )


def draw_jev(preview_dir: Path | None):
    # These six example probabilities are printed in the historical image.
    values = [Decimal("0.41"), Decimal("0.23"), Decimal("0.14"),
              Decimal("0.09"), Decimal("0.07"), Decimal("0.06")]
    assert sum(values) == Decimal("1.00")
    fig = frame(
        "Jev candidate ranking: a historical example",
        "Six example probabilities in one Choice  ·  They sum to 1 within the group",
    )
    ax = fig.add_axes([0.19, 0.34, 0.70, 0.41])
    style_axis(ax)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    bars = ax.barh(range(6), [float(value) for value in values], height=0.55,
                   color=[TEAL, BLUE, VIOLET, "#7771b4", "#9b90c1", "#b2a9cf"])
    ax.invert_yaxis()
    ax.set_yticks(range(6), [f"c{i}" for i in range(6)])
    ax.set_xlim(0, 0.5)
    ax.set_xlabel("Choice example probability (within one candidate set)", fontsize=11, color=MUTED)
    ax.bar_label(bars, labels=[f"{value:.2f}" for value in values], padding=5, color=INK, fontsize=12)
    fig.text(0.075, 0.245, "The upstream article describes ranking pools over 250 in rounds; only six candidates are shown.", color=INK, fontsize=12)
    footer(
        fig, "The article distinguishes Choice probability from normalized rank score; rank score is not absolute relevance.",
        "Historical upstream example; no model, interface or cloud service is claimed as verified in this project.",
    )
    save(
        fig, OUT_DIR / "jev-reranking-brand.svg",
        "Historical upstream Jev six-candidate example",
        "Example probabilities are c0 0.41, c1 0.23, c2 0.14, c3 0.09, c4 0.07 and c5 0.06; they sum to 1 and are not measurements of this project.",
        preview_dir,
    )


def draw_copilot(preview_dir: Path | None):
    fig, ax = canvas(
        "Coding-session memory: a refund example",
        "Historical Copilot CLI lifecycle  ·  Refund, Stripe and code are examples",
    )
    card(ax, 1, 35, 27, 45, "1  Session starts", [
        "sessionStart: recall project memory",
        "Recall the prior payment convention",
        "Example: amounts use integer cents",
    ], fontsize=10.5)
    card(ax, 37, 35, 28, 45, "2  Coding task", [
        "Request: add a refund function",
        "Use Stripe and integer-cent convention",
        "Example: refund_payment()",
    ], color=BLUE, fontsize=10.5)
    card(ax, 74, 35, 25, 45, "3  Save session", [
        "sessionEnd: retain session",
        "agentStop: retain per frequency",
        "Later sessions can query it",
    ], color=VIOLET, fontsize=10.5)
    arrow(ax, (28, 57), (36, 57))
    arrow(ax, (65, 57), (73, 57))
    footer(
        fig, "The source describes recall at session start and subagent start, not on every prompt.",
        "Historical workflow illustration; Copilot integration, payment code and third-party services are unverified here.",
    )
    save(
        fig, OUT_DIR / "github-copilot-persistent-memory-brand.svg",
        "Historical illustration: Copilot session memory and refund",
        "At session start, recall a project convention that Stripe amounts use integer cents; use it in an example refund function and retain the session according to configuration.",
        preview_dir,
    )


def draw_aider(preview_dir: Path | None):
    fig, ax = canvas(
        "Aider project conventions across sessions",
        "Historical upstream example  ·  Third-party installation and compatibility require verification",
    )
    card(ax, 1, 30, 30, 56, "Prior project conventions", [
        "uses uv, never pip",
        "Last week: repository pattern",
        "Tests live next to source files",
        "Retrieve relevant project context",
    ], fontsize=10.5)
    card(ax, 39, 45, 26, 34, "Before each session", [
        "recall relevant project memory",
        "Load context file via --read",
        "Not recalled for every message",
    ], color=BLUE, fontsize=10.5)
    card(ax, 74, 55, 25, 26, "Aider session", [
        "Work on a new coding task",
        "Refer to recalled conventions",
    ], color=VIOLET, fontsize=10.5)
    card(ax, 74, 14, 25, 27, "After the session", [
        "retain session per configuration",
        "Available to later sessions",
    ], fontsize=10.5)
    arrow(ax, (31, 62), (38, 62))
    arrow(ax, (65, 62), (73, 68))
    arrow(ax, (86.5, 55), (86.5, 42), color=VIOLET)
    footer(
        fig, "These conventions describe a fictional project, not requirements for every project.",
        "Historical workflow illustration; functionality and third-party installation require verification in the current environment.",
    )
    save(
        fig, OUT_DIR / "aider-persistent-memory-brand.svg",
        "Historical illustration: Aider reads project memory",
        "Example conventions: use uv, never pip; repository pattern; tests alongside source. Recall before each Aider session and retain according to configuration afterward.",
        preview_dir,
    )


def draw_use_cases(preview_dir: Path | None):
    fig, ax = canvas(
        "Eight use cases for agent memory",
        "Based on eight sections of the historical upstream article  ·  Examples only",
    )
    cases = [
        ("1  Coding assistants", "Conventions and decisions"),
        ("2  User-facing products", "User-specific context"),
        ("3  Support and accounts", "Issues and prior records"),
        ("4  Voice agents", "History across calls"),
        ("5  Chat-platform agents", "Memory for chat tasks"),
        ("6  Custom agents", "Frameworks or custom apps"),
        ("7  Multi-agent work", "Share authorized memory"),
        ("8  Event automations", "Event-driven read and write"),
    ]
    colors = [TEAL, BLUE, VIOLET, ORANGE, BLUE, VIOLET, TEAL, ORANGE]
    for index, ((title, detail), color) in enumerate(zip(cases, colors, strict=True)):
        x = 1 + (index % 4) * 25
        y = 56 if index < 4 else 16
        card(ax, x, y, 22, 28, title, [detail], color=color, fontsize=10)
    footer(
        fig, "Banks and tags organize and filter; multi-user or multi-agent access requires separate authentication and authorization.",
        "Historical upstream use cases; third-party platforms, frameworks and scenarios are not verified in this project.",
    )
    save(
        fig, OUT_DIR / "agent-memory-use-cases-brand.svg",
        "Eight agent-memory use cases from the historical article",
        "Eight historical examples: coding assistants, user-facing products, support and accounts, voice, chat platforms, custom agents, multi-agent collaboration and event automation.",
        preview_dir,
    )


def draw_agent_plugin(preview_dir: Path | None):
    plugin = Path(__file__).resolve().parents[2] / "memoranexus-integrations/agent-plugin"
    paths = [
        "plugin.json",
        "mcp.json",
        "skills/memoranexus-memory/SKILL.md",
    ]
    for path in paths:
        if not (plugin / path).is_file():
            raise SystemExit(f"Missing local plugin file: {path}")
    fig, ax = canvas(
        "Agent Plugin: manifest, MCP and skill",
        "Historical specification example  ·  Paths checked against the current repository",
    )
    card(ax, 2, 22, 39, 64, "memoranexus-integrations/agent-plugin/", [], fontsize=10)
    for index, line in enumerate([
        "plugin.json",
        "mcp.json",
        "skills/",
        "  └── memoranexus-memory/",
        "        └── SKILL.md",
    ]):
        ax.text(5, 72 - index * 9, line, color=INK, fontsize=13, family="monospace", va="center")
    card(ax, 58, 58, 40, 28, "Configuration", [
        "plugin.json: plugin manifest",
        "mcp.json: MCP connection config",
    ], color=BLUE, fontsize=10.5)
    card(ax, 58, 19, 40, 28, "Skill instructions", [
        "SKILL.md: when to use memory",
        "recall  ·  retain  ·  reflect",
    ], color=VIOLET, fontsize=10.5)
    arrow(ax, (41, 72), (57, 72))
    arrow(ax, (41, 35), (57, 35))
    footer(
        fig, "The source describes a combination of MCP and a skill; it is not itself a session lifecycle hook.",
        "Local file structure only; third-party client compatibility and available services require separate verification.",
    )
    save(
        fig, OUT_DIR / "agent-plugins-persistent-memory-brand.svg",
        "Historical illustration: Agent Plugin file structure",
        "The current repository contains plugin.json, mcp.json and skills/memoranexus-memory/SKILL.md. This file structure does not establish verified third-party integration.",
        preview_dir,
    )


def main():
    global OUT_DIR
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview-dir", type=Path)
    parser.add_argument("--output-dir", type=Path, default=OUT_DIR)
    parser.add_argument("--only", action="append", choices=[
        "provenance", "facts", "prompt", "jev", "copilot", "aider", "use-cases", "agent-plugin"
    ])
    args = parser.parse_args()
    OUT_DIR = args.output_dir
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    setup_font()
    functions = {
        "provenance": draw_provenance,
        "facts": draw_facts,
        "prompt": draw_prompt,
        "jev": draw_jev,
        "copilot": draw_copilot,
        "aider": draw_aider,
        "use-cases": draw_use_cases,
        "agent-plugin": draw_agent_plugin,
    }
    for name in args.only or functions:
        functions[name](args.preview_dir)
    print("Redrew historical concept figures without reading old images.")


if __name__ == "__main__":
    main()
