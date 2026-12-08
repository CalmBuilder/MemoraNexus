#!/usr/bin/env python3
"""Redraw two upstream attachment examples as attributed vector diagrams.

These are historical illustrations, not screenshots of a live integration or
measurements of this deployment. No original raster is edited or incorporated.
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
FOOTER = "Historical upstream examples; diagrams are not current screenshots or measurements."


def document() -> str:
    body = box(85, 224, 460, 120, "Support thread #4471", "Example: nightly ingest stopped working")
    body += box(85, 390, 460, 110, "Document content", "1,442 characters · no tags · combined scope", "#69aef4")
    body += box(655, 257, 455, 150, "Inline attachment", "An example CLI error screenshot")
    body += arrow(550, 286, 648, 319)
    body += text(600, 558, "The historical example placed a screenshot inside the support thread", "small")
    return frame("An attachment in a document", "Historical support example · reconstructed as a diagram", body, FOOTER)


def recall() -> str:
    body = box(65, 245, 290, 108, 'Recall query: "error"', "Historical example · world facts")
    body += arrow(360, 299, 410, 299)
    body += '<rect x="418" y="210" width="712" height="210" rx="18" fill="#102a43" stroke="#69aef4" stroke-opacity=".65"/>'
    body += text(774, 242, "A matching fact · historical example", "label")
    body += text(445, 274, "Error: ATTACHMENT_DIMENSION_MISMATCH", "small", "start")
    body += text(445, 302, "Request: req_8f41c2ad9e6b47f0", "small", "start")
    body += text(445, 330, "Bank: acme-prod-eu-west-1", "small", "start")
    body += text(445, 358, "Operation: op_2f9c1b77-4d3a-4c81-9e52-7ab0c4d61f88", "small", "start")
    body += text(445, 386, "Occurred Sep 11, 2026 14:31 · mentioned 15:23", "small", "start")
    body += box(70, 466, 510, 90, "Source attachment", "The error screenshot attached to that fact")
    body += box(620, 466, 490, 90, "Historical result metadata", "8 results · 0.07 s · score 0.9627", "#69aef4")
    return frame("Recall with attachment provenance", "Historical support example · reconstructed as a diagram", body, FOOTER)


ART = {
    PREFIX + "version-0-10-0-document-attachment-brand.svg": document,
    PREFIX + "version-0-10-0-recall-attachment-brand.svg": recall,
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--output-root", type=Path, default=ROOT)
    args = parser.parse_args()
    stale = []
    for name, draw in ART.items():
        path, value = args.output_root / name, draw()
        if args.check:
            if not path.is_file() or path.read_text() != value:
                stale.append(name)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(value)
    print(f"{len(ART)} historical attachment diagrams {'checked' if args.check else 'created'}.")
    if stale:
        print("Out of date:", *stale, sep="\n")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
