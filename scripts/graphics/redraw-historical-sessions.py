#!/usr/bin/env python3
"""Redraw historical session examples as diagrams, never as real screenshots."""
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
FOOT = "Historical upstream example, redrawn as a diagram; the integration is not verified here."


def eve_preference() -> str:
    body = box(100, 250, 440, 140, "User preference", "When asked for code, use Rust")
    body += arrow(545, 320, 650, 320)
    body += box(655, 250, 445, 140, "Memory", "store the preference for later", "#69aef4")
    body += text(600, 503, "An illustrative first conversation", "small")
    return frame("Teaching a preference", "A historical Eve integration example", body, FOOT)


def eve_recall() -> str:
    body = box(55, 231, 510, 128, "A later request", "Write a function to parse CSV")
    body += box(635, 231, 510, 128, "Recalled preference", "Return an example in Rust", "#69aef4")
    body += arrow(570, 294, 630, 294)
    body += box(175, 414, 850, 103, "Simple parser example", "Split lines and fields; trim surrounding quote marks")
    body += text(600, 553, "The example does not handle quoted commas, embedded newlines or escaped quotes", "small")
    body += text(600, 581, "For complex CSV, use a dedicated library such as the Rust csv crate", "small")
    return frame("Applying a remembered preference", "A historical Eve conversation example", body, FOOT)


def harness_memory() -> str:
    body = box(80, 229, 470, 137, "Conversation document", "source:chat · harness:dsh")
    body += box(650, 229, 470, 137, "Conventions document", "source:upload · harness:dsh", "#69aef4")
    body += text(600, 449, "Two historical example documents in one project memory bank", "label")
    body += text(600, 493, "The original image showed document IDs, tags and metadata", "small")
    return frame("Project memory documents", "A historical coding-agent integration example", body, FOOT)


def harness_retain() -> str:
    body = box(75, 235, 455, 152, "Two project rules", "pnpm only · Conventional Commits PR titles")
    body += arrow(535, 311, 655, 311)
    body += box(660, 235, 465, 152, "Stored conventions", "a document for future sessions", "#69aef4")
    body += text(600, 484, "The source session retained both conventions", "label")
    return frame("Retaining project conventions", "A historical DeepSeek Harness session example", body, FOOT)


def harness_recall() -> str:
    body = box(100, 218, 460, 118, "A new session", "asks for project conventions")
    body += arrow(565, 276, 635, 276)
    body += box(640, 218, 460, 118, "Historical response", "retrieves the saved rules", "#69aef4")
    body += '<rect x="75" y="369" width="500" height="165" rx="18" fill="#102a43" stroke="#58cfc2" stroke-opacity=".65"/>'
    body += text(325, 407, "Package management", "label")
    body += text(325, 447, "pnpm only; no npm or package-lock.json", "small")
    body += text(325, 480, "Use pnpm even without pnpm-lock.yaml", "small")
    body += '<rect x="625" y="369" width="500" height="165" rx="18" fill="#102a43" stroke="#69aef4" stroke-opacity=".65"/>'
    body += text(875, 407, "Pull request titles", "label")
    body += text(875, 447, "Conventional Commits: create, rename, review", "small")
    body += text(875, 480, "Examples: feat:, fix(scope):, chore:", "small")
    body += text(600, 574, "Example conventions are specific to that historical project", "small")
    return frame("Recalling project conventions", "A historical DeepSeek Harness session example", body, FOOT)


ART = {
    PREFIX + "eve-teach-preference-brand.svg": eve_preference,
    PREFIX + "eve-recall-rust-brand.svg": eve_recall,
    PREFIX + "deepseek-harness-memory-brand.svg": harness_memory,
    PREFIX + "deepseek-harness-retain-brand.svg": harness_retain,
    PREFIX + "deepseek-harness-recall-brand.svg": harness_recall,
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
    print(f"{len(ART)} historical session illustrations {'checked' if args.check else 'created'}.")
    if stale:
        print("Out of date:", *stale, sep="\n")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
