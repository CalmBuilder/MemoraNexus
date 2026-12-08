#!/usr/bin/env python3
"""Draw five editable diagrams from documented concepts; no raster editing."""

from __future__ import annotations

import argparse
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PREFIX = "memoranexus-docs/static/img/"


def text(x: int, y: int, content: str, cls: str = "label", anchor: str = "middle") -> str:
    return f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{anchor}">{escape(content)}</text>'


def box(x: int, y: int, w: int, h: int, title: str, sub: str, color: str = "#58cfc2") -> str:
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="#102a43" stroke="{color}" stroke-opacity=".65"/>'
        + text(x + w // 2, y + h // 2 - 3, title)
        + text(x + w // 2, y + h // 2 + 24, sub, "small")
    )


def arrow(x1: int, y1: int, x2: int, y2: int, double: bool = False) -> str:
    start = ' marker-start="url(#arrow-start)"' if double else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="arrow"{start} marker-end="url(#arrow)"/>'


def frame(title: str, subtitle: str, body: str, footer: str) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675" role="img" aria-labelledby="title desc">
<title id="title">{escape(title)}</title><desc id="desc">{escape(subtitle)}. {escape(footer)}</desc>
<defs>
 <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#071729"/><stop offset="1" stop-color="#123956"/></linearGradient>
 <marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0 0 L10 5 L0 10Z" fill="#65cfc8"/></marker>
 <marker id="arrow-start" markerWidth="10" markerHeight="10" refX="2" refY="5" orient="auto"><path d="M10 0 L0 5 L10 10Z" fill="#65cfc8"/></marker>
 <style>
 .brand {{ font: 700 22px system-ui,sans-serif; fill:#f4fbff; }}
 .title {{ font: 700 42px system-ui,sans-serif; fill:#f4fbff; letter-spacing:-.5px; }}
 .subtitle {{ font: 400 19px system-ui,sans-serif; fill:#b3c8d8; }}
 .label {{ font: 700 21px system-ui,sans-serif; fill:#f4fbff; }}
 .small {{ font: 400 15px system-ui,sans-serif; fill:#b5c9db; }}
 .footer {{ font: 400 14px system-ui,sans-serif; fill:#a8c0d4; }}
 .arrow {{ stroke:#65cfc8; stroke-width:3; fill:none; }}
 </style>
</defs>
<rect width="1200" height="675" fill="url(#bg)"/>
<text x="58" y="56" class="brand">MemoraNexus</text>
<path d="M58 79H1142" stroke="#cce8ff" opacity=".16"/>
<text x="600" y="132" text-anchor="middle" class="title">{escape(title)}</text>
<text x="600" y="166" text-anchor="middle" class="subtitle">{escape(subtitle)}</text>
{body}
<path d="M58 608H1142" stroke="#cce8ff" opacity=".16"/>
<text x="58" y="640" class="footer">{escape(footer)}</text>
<text x="1142" y="640" class="footer" text-anchor="end">Remember. Reflect. Evolve.</text>
</svg>
'''


def shared_memory() -> str:
    body = box(445, 227, 310, 104, "Shared memory bank", "a common source of context")
    for x, start_x, title, sub in [
        (90, 505, "Cursor", "code"),
        (465, 600, "OpenClaw", "chat"),
        (840, 695, "Vapi", "voice"),
    ]:
        body += arrow(start_x, 331, x + 135, 442, True)
        body += box(x, 442, 270, 92, title, sub)
    body += text(600, 574, "A fact retained by one can be recalled by the others", "small")
    return frame(
        "One memory, three surfaces",
        "Code, chat and voice can share a memory bank",
        body,
        "Illustrative integrations; verify each connection and configure authorization for your deployment.",
    )


def recall_reflect() -> str:
    body = box(92, 235, 440, 100, "Recall", "retrieve and rank relevant memories")
    body += box(668, 235, 440, 100, "Reflect", "reason over memory and synthesize")
    body += arrow(312, 335, 312, 412)
    body += arrow(888, 335, 888, 412)
    body += box(92, 412, 440, 95, "Relevant memories", "facts and context for the caller", "#69aef4")
    body += box(668, 412, 440, 95, "Answer and evidence", "uses a configured language model", "#69aef4")
    return frame("Recall and Reflect", "Two ways to read and use an agent's memory", body, "Illustrative flow; available options depend on configuration.")


def retain() -> str:
    labels = [
        ("Input", "text or documents"),
        ("Extract", "facts from content"),
        ("Resolve", "identify entities"),
        ("Connect", "build relationships"),
        ("Consolidate", "update observations"),
    ]
    body = ""
    for i, (title, sub) in enumerate(labels):
        x = 55 + i * 231
        body += box(x, 296, 200, 112, title, sub)
        if i < len(labels) - 1:
            body += arrow(x + 201, 352, x + 226, 352)
    body += text(600, 484, "Consolidation runs asynchronously after the write", "small")
    return frame(
        "Inside Retain",
        "How content can become structured, connected memory",
        body,
        "Configured extraction mode matters; chunks mode stores text without an LLM extraction call.",
    )


def migrate() -> str:
    labels = [
        ("Export", "original text"),
        ("Map", "choose memory banks"),
        ("Retain", "write the content"),
        ("Rebuild", "embeddings and links"),
    ]
    body = ""
    for i, (title, sub) in enumerate(labels):
        x = 62 + i * 285
        body += box(x, 296, 235, 112, title, sub)
        if i < len(labels) - 1:
            body += arrow(x + 236, 352, x + 279, 352)
    body += text(600, 485, "Migrate source text rather than reusing incompatible vectors", "small")
    return frame(
        "From vectors to connected memory",
        "A conceptual migration workflow",
        body,
        "Reprocessing depends on configuration and may incur model or embedding costs.",
    )


def overview() -> str:
    body = box(72, 291, 250, 140, "Application", "agent or client")
    body += box(816, 243, 310, 246, "Memory bank", "facts · experience · observations", "#69aef4")
    body += text(971, 415, "mental models", "small")
    body += arrow(330, 292, 807, 292)
    body += text(570, 276, "RETAIN  /  store", "label")
    body += arrow(807, 366, 330, 366)
    body += text(570, 350, "RECALL  /  retrieve", "label")
    body += arrow(807, 444, 330, 444)
    body += text(570, 430, "REFLECT  /  reason", "label")
    return frame(
        "The memory engine",
        "Retain, recall and reflect work with a shared bank of memories",
        body,
        "Conceptual view; reflection and extraction require appropriately configured models.",
    )


ART = {
    PREFIX + "blog/shared-memory-across-ai-tools-brand.svg": shared_memory,
    PREFIX + "blog/recall-vs-reflect-brand.svg": recall_reflect,
    PREFIX + "blog/inside-retain-agent-memory-brand.svg": retain,
    PREFIX + "blog/migrate-agent-memory-vector-database-brand.svg": migrate,
    PREFIX + "memoranexus-overview-brand.svg": overview,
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
    print(f"{len(ART)} memory diagrams {'checked' if args.check else 'created'}.")
    if stale:
        print("Out of date:", *stale, sep="\n")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
