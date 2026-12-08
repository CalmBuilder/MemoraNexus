#!/usr/bin/env python3
"""Redraw historical hosted-service and training illustrations.

The figures explicitly describe upstream historical material. They do not
represent a currently configured cloud service or an available course.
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
CLOUD = "Historical upstream material. No MemoraNexus managed cloud is configured."
COURSE = "Historical upstream material. Courses and certificates are not currently offered."


def feature_grid(title: str, subtitle: str, features: tuple[str, ...]) -> str:
    body = ""
    for i, feature in enumerate(features):
        body += box(55 + (i % 3) * 375, 236 + (i // 3) * 135, 340, 100, feature, "historical upstream feature")
    body += text(600, 554, "Archived service update; not a list of current hosted capabilities", "small")
    return frame(title, subtitle, body, CLOUD)


def october() -> str:
    return feature_grid("Upstream cloud: October 2026", "Historical hosted-service update", (
        "Upstream 1.0", "Memlake storage", "Document import", "Reflect evidence", "Bank aliases", "Time and tag filters"))


def summer() -> str:
    return feature_grid("Upstream cloud: June–August 2026", "Historical hosted-service update", (
        "Knowledge base", "Scheduled models", "Design system", "Single sign-on", "MFA enforcement", "Memory Defense"))


def oauth() -> str:
    body = box(70, 270, 290, 140, "Memory service", "historical hosted service")
    body += arrow(365, 340, 445, 340)
    body += box(450, 270, 290, 140, "OAuth", "authorization flow", "#69aef4")
    body += arrow(745, 340, 825, 340)
    body += box(830, 270, 290, 140, "MCP client", "agent connection")
    body += text(600, 510, "A historical integration concept; configure and verify access controls separately", "small")
    return frame("OAuth for MCP clients", "Historical upstream hosted-service announcement", body, CLOUD)


def screenshot_memory() -> str:
    body = '<rect x="70" y="223" width="480" height="210" rx="18" fill="#102a43" stroke="#58cfc2" stroke-opacity=".65"/>'
    body += text(310, 270, "Example input", "label")
    body += text(310, 301, "report.pdf with a screenshot", "small")
    body += text(310, 355, "VISIONCHECK_7781", "label")
    body += text(310, 386, "req_c4f09ab2e7d15", "small")
    body += arrow(558, 328, 635, 328)
    body += '<rect x="642" y="223" width="480" height="210" rx="18" fill="#102a43" stroke="#69aef4" stroke-opacity=".65"/>'
    body += text(882, 270, "Example recall", "label")
    body += text(882, 301, "the error and its source attachment", "small")
    body += text(882, 355, "VISIONCHECK_7781", "label")
    body += text(882, 386, "req_c4f09ab2e7d15", "small")
    body += text(600, 522, "Historical multimodal example; configure and verify the required models", "small")
    return frame("Remembering a screenshot", "An upstream 0.10.0 hosted-service illustration", body, CLOUD)


def enterprise() -> str:
    body = box(220, 230, 760, 180, "Enterprise cloud features", "historical upstream overview")
    body += text(600, 494, "No hosted enterprise controls have been validated in this deployment", "label")
    return frame("Historical enterprise cloud", "An archived upstream feature overview", body, CLOUD)


def academy_cover() -> str:
    body = box(225, 230, 750, 180, "Learn agent memory by doing", "historical upstream training")
    body += text(600, 491, "Hands-on lessons and certificates were described upstream", "label")
    return frame("An upstream training program", "An archived course announcement", body, COURSE)


def academy_path() -> str:
    items = (
        ("Agent Memory", "Explained", ("Why agents forget", "What agent memory means", "What memory can enable"), "3 lessons · ~6 min", "3 / 3"),
        ("Give Your Agent", "Memory", ("Interactive quickstart", "Store and recall a memory", "Get a grounded answer"), "4 lessons · ~16 min", "4 / 4"),
        ("Build a Memory", "Powered Agent", ("Store and recall context", "Scope and refresh memory", "MCP, LangGraph, CrewAI"), "8 lessons · ~32 min", "8 / 8"),
        ("Take It to", "Production", ("Deployment choices", "Models, monitoring, scale", "Move data between banks"), "5 lessons · ~21 min", "2 / 5"),
    )
    body = ""
    for i, (title, subtitle, topics, lessons, progress) in enumerate(items):
        x = 45 + i * 285
        body += f'<rect x="{x}" y="214" width="255" height="325" rx="18" fill="#102a43" stroke="#58cfc2" stroke-opacity=".65"/>'
        body += text(x + 127, 254, title, "label")
        body += text(x + 127, 282, subtitle, "label")
        for j, topic in enumerate(topics):
            body += text(x + 127, 332 + j * 33, topic, "small")
        body += text(x + 127, 459, lessons, "small")
        body += text(x + 127, 492, f"Sample progress: {progress}", "small")
    body += text(600, 577, "Course topics and progress shown are historical examples", "small")
    return frame("Historical learning path", "Four courses described in an upstream article", body, COURSE)


def academy_lesson() -> str:
    body = box(155, 210, 890, 80, "Example response", "Short answers, aiming for Friday")
    items = (("Project", "memory layer"), ("Stack", "TypeScript"), ("Deadline", "Friday"), ("Style", "terse"))
    for i, (title, subtitle) in enumerate(items):
        body += box(90 + (i % 2) * 555, 323 + (i // 2) * 105, 465, 78, title, subtitle)
    body += text(600, 565, "Static reconstruction of a historical 42-second lesson; video requires re-recording", "small")
    return frame("Why an agent forgets", "A non-playable illustration of a historical lesson", body, COURSE)


ART = {
    PREFIX + "memoranexus-cloud-october-brand.svg": october,
    PREFIX + "memoranexus-cloud-june-august-updates-brand.svg": summer,
    PREFIX + "memoranexus-cloud-mcp-oauth-brand.svg": oauth,
    PREFIX + "memoranexus-cloud-0-10-0-brand.svg": screenshot_memory,
    PREFIX + "memoranexus-cloud-enterprise-features-brand.svg": enterprise,
    PREFIX + "memoranexus-academy-brand.svg": academy_cover,
    PREFIX + "academy-path-brand.svg": academy_path,
    PREFIX + "academy-lesson-brand.svg": academy_lesson,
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
    print(f"{len(ART)} hosted-history illustrations {'checked' if args.check else 'created'}.")
    if stale:
        print("Out of date:", *stale, sep="\n")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
