#!/usr/bin/env python3
"""Recreate brand artwork and selected historical article illustrations.

Historical figures are explicitly labelled and carry only the numbers present
in the upstream originals. Brand marks use the project's approved new artwork.
"""

from __future__ import annotations

import argparse
import base64
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("memory_diagrams", Path(__file__).with_name("redraw-memory-diagrams.py"))
assert SPEC and SPEC.loader
diagrams = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(diagrams)
box, arrow, text, frame = diagrams.box, diagrams.arrow, diagrams.text, diagrams.frame
BLOG = "memoranexus-docs/static/img/blog/"
HISTORICAL = "Historical upstream illustration; not a measurement of the current project."


def brand_art() -> str:
    mark = (ROOT / "memoranexus-docs/static/img/memoranexus-mark.svg").read_bytes()
    uri = "data:image/svg+xml;base64," + base64.b64encode(mark).decode("ascii")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675" role="img" aria-labelledby="title desc">
<title id="title">MemoraNexus — Unified Memory Engine</title><desc id="desc">Remember. Reflect. Evolve.</desc>
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#061b2c"/><stop offset="1" stop-color="#154260"/></linearGradient></defs>
<rect width="1200" height="675" fill="url(#bg)"/>
<circle cx="600" cy="277" r="197" fill="#13ac9d" opacity=".08"/>
<image x="455" y="67" width="290" height="290" href="{uri}"/>
<text x="600" y="413" text-anchor="middle" fill="#f2fbff" font-family="system-ui,sans-serif" font-size="56" font-weight="700">MemoraNexus</text>
<text x="600" y="466" text-anchor="middle" fill="#b8d9e3" font-family="system-ui,sans-serif" font-size="26">Unified Memory Engine</text>
<path d="M485 496H715" stroke="#75cfc6" opacity=".5"/>
<text x="600" y="538" text-anchor="middle" fill="#cae7e9" font-family="system-ui,sans-serif" font-size="21">Remember. Reflect. Evolve.</text>
</svg>'''


def deepseek_cover() -> str:
    body = box(80, 240, 310, 138, "Coding agent", "project sessions")
    body += arrow(395, 310, 500, 310, True)
    body += '<rect x="505" y="218" width="605" height="225" rx="18" fill="#102a43" stroke="#58cfc2" stroke-opacity=".65"/>'
    body += text(807, 267, "Project memory", "label")
    body += text(807, 312, "Uses pnpm, never npm", "small")
    body += text(807, 347, "PR titles follow Conventional Commits", "small")
    body += text(807, 382, "A previously decided tie-break rule", "small")
    body += text(600, 516, "Illustrative project conventions recalled across sessions", "label")
    return frame("Project memory for DeepSeek Harness", "A historical coding-agent integration example", body, HISTORICAL)


def not_forgetful() -> str:
    body = box(80, 274, 265, 140, "Bot", "conversation")
    body += arrow(350, 345, 460, 345)
    body += box(465, 254, 280, 180, "Memory engine", "persistent context")
    body += arrow(750, 345, 860, 345)
    body += box(865, 274, 255, 140, "Agent", "uses context")
    body += text(600, 521, "A memory layer can provide context across interactions", "small")
    return frame("An agent with memory", "A conceptual view of the memory layer", body, "Illustrative example; actual behavior depends on the application and configuration.")


def learned_summer() -> str:
    body = '<path d="M110 360H1090" stroke="#65cfc8" stroke-width="4"/>'
    versions = ("0.8.5", "0.8.6", "0.9.0", "0.9.1", "0.9.2", "0.10.0")
    for i, version in enumerate(versions):
        x = 135 + i * 185
        body += f'<circle cx="{x}" cy="360" r="12" fill="#65cfc8"/>'
        body += text(x, 318, version, "label")
    body += text(600, 450, "A historical upstream release timeline", "label")
    return frame("A summer of memory", "A historical article covering six upstream releases", body, HISTORICAL)


def open_source_systems() -> str:
    names = ("Mem0", "Cognee", "Graphiti / Zep", "Letta", "Upstream project")
    body = ""
    for i, name in enumerate(names):
        body += box(50 + i * 225, 280, 200, 120, name, "historical comparison")
    body += text(600, 496, "The upstream article surveyed several open-source memory systems", "small")
    return frame("Open-source memory systems", "A historical survey of options for agent memory", body, HISTORICAL)


def knowledge_chart() -> str:
    rows = (("Memory + knowledge", 85.1, "linked banks"), ("All in memory", 74.6, "manuals and chats"), ("All in knowledge", 71.1, "all kept as documents"))
    body = ""
    for i, (label, value, detail) in enumerate(rows):
        y = 235 + 100 * i
        body += text(290, y + 30, label, "label", "end")
        body += text(290, y + 53, detail, "small", "end")
        body += f'<rect x="315" y="{y}" width="730" height="62" rx="8" fill="#24445c"/>'
        body += f'<rect x="315" y="{y}" width="{730 * value / 100:.2f}" height="62" rx="8" fill="{"#50c9bc" if i == 0 else "#5188af"}"/>'
        body += text(1075, y + 40, f"{value:.1f}%", "label")
    body += text(600, 568, "114 questions · 32 manuals · 837 PDF pages · 260 support chats", "small")
    return frame("SupportBench: memory and documents", "Historical upstream benchmark · same model answering through reflect", body, HISTORICAL)


def memlake_chart() -> str:
    body = box(75, 213, 500, 104, "Memlake", "3M-memory bank: 90 ms p99")
    body += box(625, 213, 500, 104, "PostgreSQL", "210k-memory bank: 5.3 s p99", "#69aef4")
    body += box(75, 335, 500, 104, "Historical monthly estimate", "Memlake: approximately $1.7k")
    body += box(625, 335, 500, 104, "Historical extrapolation", "PostgreSQL at 3M: approximately $73k", "#69aef4")
    body += box(190, 457, 820, 77, "Separate fleet experiment", "100M synthetic memories · 20 banks · 73–80 ms p99")
    body += text(600, 570, "Bank sizes and workloads differ; see the original article for conditions", "small")
    return frame("Memlake historical comparison", "Upstream engine-level benchmark; workloads and hardware differ", body, HISTORICAL)


ART = {
    "memoranexus-integrations/hermes/docs/banner-brand.svg": brand_art,
    "memoranexus-docs/static/img/social-card-brand.svg": brand_art,
    "memoranexus-docs/static/img/memoranexus-github-banner-brand.svg": brand_art,
    "memoranexus-docs/static/img/blog-default-brand.svg": brand_art,
    BLOG + "deepseek-harness-memory-cover-brand.svg": deepseek_cover,
    BLOG + "your-agent-is-not-forgetful-brand.svg": not_forgetful,
    BLOG + "what-memoranexus-learned-this-summer-brand.svg": learned_summer,
    BLOG + "open-source-agent-memory-systems-brand.svg": open_source_systems,
    BLOG + "knowledge-banks/cover-brand.svg": knowledge_chart,
    BLOG + "memlake/cover-brand.svg": memlake_chart,
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    stale = []
    for name, draw in ART.items():
        path = ROOT / name
        value = draw()
        if args.check:
            if not path.is_file() or path.read_text() != value:
                stale.append(name)
        else:
            path.write_text(value)
    print(f"{len(ART)} brand and historical illustrations {'checked' if args.check else 'created'}.")
    if stale:
        print("Out of date:", *stale, sep="\n")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
