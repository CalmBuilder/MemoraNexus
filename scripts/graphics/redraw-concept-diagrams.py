#!/usr/bin/env python3
"""Redraw reviewed historical illustrations as editable, conceptual SVGs.

Examples below are illustrative, not benchmarks or claims about deployment.
They preserve the source figures' ideas without editing the original bitmaps.
"""

from __future__ import annotations

import argparse
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
base = runpy.run_path(str(Path(__file__).with_name("redraw-memory-diagrams.py")))
text, box, arrow, frame = (base[name] for name in ("text", "box", "arrow", "frame"))
PREFIX = "memoranexus-docs/static/img/blog/"


def vector_graph() -> str:
    body = '<rect x="80" y="215" width="490" height="315" rx="18" fill="#102a43" stroke="#58cfc2" stroke-opacity=".65"/>'
    body += '<rect x="630" y="215" width="490" height="315" rx="18" fill="#102a43" stroke="#69aef4" stroke-opacity=".65"/>'
    body += text(325, 259, "Vector search") + text(325, 283, "similarity between representations", "small")
    body += text(875, 259, "Knowledge graph") + text(875, 283, "entities and their relationships", "small")
    for x, y in [(232,383),(285,352),(315,410),(370,360),(413,393),(263,450),(350,467),(418,450)]:
        body += f'<circle cx="{x}" cy="{y}" r="7" fill="#58cfc2"/>'
    points = [(775,355),(865,325),(968,365),(795,452),(910,460),(986,431)]
    for a, b in [(0,1),(0,3),(1,2),(1,4),(2,5),(3,4),(4,5)]:
        x1,y1=points[a]; x2,y2=points[b]
        body += f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#69aef4" stroke-width="2"/>'
    for x,y in points:
        body += f'<circle cx="{x}" cy="{y}" r="8" fill="#69aef4"/>'
    return frame("Knowledge graphs and vector search", "Two complementary ways to find information", body,
                 "Conceptual illustration based on a historical article; not a benchmark.")


def onboarding() -> str:
    body = '<path d="M230 495H900 M230 495V242" fill="none" stroke="#aac3d5" stroke-width="2"/>'
    body += '<path d="M232 490 C385 380 615 310 900 258" fill="none" stroke="#65d6c7" stroke-width="5"/>'
    body += '<path d="M232 470 H900" fill="none" stroke="#8ea9ff" stroke-width="5" stroke-dasharray="10 8"/>'
    body += text(920, 263, "Engineer", "label", "start")
    body += text(920, 468, "Agent", "label", "start")
    body += text(920, 492, "without saved memory", "small", "start")
    body += text(620, 542, "time on the project", "small")
    return frame("Onboarding an engineer and an agent", "Experience can accumulate when information is carried forward", body,
                 "Illustrative comparison only; the curves are not measured data.")


def context_memory() -> str:
    body = box(95, 250, 460, 165, "Context window", "information provided to a model request")
    body += box(645, 250, 460, 165, "Persistent memory", "stored information can be retrieved later", "#69aef4")
    body += text(325, 466, "Can be rebuilt from saved history", "small")
    body += text(875, 466, "May span multiple interactions", "small")
    return frame("Context window and memory", "A long context alone does not guarantee persistent memory", body,
                 "Illustrative comparison; persistence depends on application design and configuration.")


def reranking() -> str:
    body = box(75, 286, 300, 135, "Candidates", "300 in the upstream example")
    body += arrow(376, 354, 445, 354)
    body += box(450, 286, 300, 135, "Cross-encoder", "scores query and candidate together", "#69aef4")
    body += arrow(751, 354, 820, 354)
    body += box(825, 286, 300, 135, "Reranked results", "ordered by relevance")
    body += text(600, 481, "Reranking changes which memories reach the caller", "small")
    return frame("Cross-encoder reranking", "A historical example of refining a retrieved candidate set", body,
                 "The candidate count is historical; actual settings and models may vary.")


def entity_resolution() -> str:
    body = text(297, 220, "Mentions", "label") + text(915, 220, "Possible entity", "label")
    for y, mention in [(250,"Sarah"),(345,"she"),(440,"Sarah Chen")]:
        body += box(160, y, 280, 70, mention, "")
        body += arrow(445, y+35, 795, 380)
    body += box(800, 320, 230, 120, "Sarah Chen", "one entity", "#69aef4")
    return frame("Entity resolution in agent memory", "An example: several mentions can refer to the same person", body,
                 "Illustration with fictional names; pronouns can be ambiguous in practice.")


def scope_consolidation() -> str:
    body = box(285, 220, 630, 85, "One example fact", "Acme Robotics signed a 3-year lease for a 4,000 GPU cluster")
    body += arrow(450, 306, 300, 370) + arrow(750, 306, 900, 370)
    body += box(70, 375, 450, 130, "User scope · full detail", "3-year lease for a 4,000 GPU cluster")
    body += box(680, 375, 450, 130, "Company scope · trends", "Companies lease GPU clusters for models", "#69aef4")
    body += text(600, 558, "Different consolidation missions for the same source fact", "small")
    return frame("One bank, two audiences", "Historical example of per-scope consolidation", body,
                 "Fictional example; scopes alone do not enforce access control.")


ART = {
    PREFIX + "knowledge-graphs-vs-vector-search-brand.svg": vector_graph,
    PREFIX + "onboarding-engineer-vs-agent-brand.svg": onboarding,
    PREFIX + "context-window-is-not-memory-brand.svg": context_memory,
    PREFIX + "cross-encoder-reranking-agent-memory-brand.svg": reranking,
    PREFIX + "entity-resolution-agent-memory-brand.svg": entity_resolution,
    PREFIX + "per-scope-consolidation-brand.svg": scope_consolidation,
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--output-root", type=Path, default=ROOT)
    args = parser.parse_args()
    stale = []
    for name, draw in ART.items():
        path = args.output_root / name
        svg = draw()
        if args.check:
            if not path.is_file() or path.read_text() != svg:
                stale.append(name)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(svg)
    print(f"{len(ART)} conceptual diagrams {'checked' if args.check else 'created'}")
    if stale:
        print("Out of date:", *stale, sep="\n")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
