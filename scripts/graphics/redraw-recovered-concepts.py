#!/usr/bin/env python3
"""Redraw historical branded covers with editable, illustrative diagrams.

These are new vector illustrations, not screenshots or verification of an
upstream integration. The original cover subjects are recorded in the inventory.
"""
from __future__ import annotations

import argparse
import html
import json
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = Path(__file__).with_name("recovered-concept-inventory.json")
render_cover = runpy.run_path(str(Path(__file__).with_name("redraw-social-covers.py")))["render"]


def box(x: int, y: int, label: str, width: int = 124) -> str:
    return (f'<rect x="{x}" y="{y}" width="{width}" height="37" rx="9" '
            'fill="#153a56" stroke="#69d4d1" stroke-opacity=".8"/>'
            f'<text x="{x + width / 2:g}" y="{y + 24}" text-anchor="middle" '
            'font-family="system-ui,sans-serif" font-size="13" fill="#e3f8ff">'
            f'{html.escape(label)}</text>')


def diagram(kind: str) -> str:
    # This is a conceptual drawing: no logo from an external service is reused.
    connector = '<path d="M0 0" fill="none"/>'
    if kind in {"swarm", "tools"}:
        labels = ["Agent A", "Agent B", "Agent C", "Agent D"] if kind == "swarm" else ["Tool A", "Tool B", "Tool C", "Tool D"]
        connector += '<path d="M850 221 L966 293 M1090 221 L974 293 M850 406 L966 334 M1090 406 L974 334" fill="none" stroke="#65cfc8" stroke-width="3"/>'
        connector += box(788, 201, labels[0]) + box(1028, 201, labels[1]) + box(788, 390, labels[2]) + box(1028, 390, labels[3])
        connector += box(907, 294, "Memory bank", 128)
    elif kind == "clients":
        for i, label in enumerate(("Client A", "Client B", "Client C", "Client D")):
            y = 211 + i * 52
            connector += f'<path d="M909 {y + 18} C947 {y + 18} 949 314 996 314" fill="none" stroke="#65cfc8" stroke-width="2" opacity=".85"/>'
            connector += box(785, y, label)
        connector += box(996, 296, "Shared bank", 140)
    elif kind == "code":
        for i, label in enumerate(("Code", "Conventions", "Known bugs", "Decisions")):
            y = 211 + i * 52
            connector += f'<path d="M909 {y + 18} C947 {y + 18} 949 314 996 314" fill="none" stroke="#65cfc8" stroke-width="2" opacity=".85"/>'
            connector += box(785, y, label)
        connector += box(996, 296, "Memory bank", 140)
    elif kind == "chat":
        connector += box(788, 236, "Speaker + time", 158) + box(788, 294, "Conversation", 158) + box(788, 352, "Context", 158)
        connector += '<path d="M950 312 H1003 M990 299 L1003 312 L990 325" fill="none" stroke="#65cfc8" stroke-width="3"/>'
        connector += box(1007, 294, "Extracted facts", 140)
    elif kind == "freshness":
        connector += box(787, 212, "Mental models: stale", 320)
        connector += box(787, 272, "Observations: slightly stale", 320)
        connector += box(787, 332, "Raw facts: up to date", 320)
        connector += '<path d="M1112 229 H1122 V351 H1112 M1119 344 L1112 351 L1119 358" fill="none" stroke="#65cfc8" stroke-width="2"/>'
        connector += '<text x="947" y="402" text-anchor="middle" font-family="system-ui,sans-serif" font-size="12" fill="#b5c9dc">Example only · verify original sources</text>'
    elif kind == "architxt":
        connector += '<path d="M887 222 H910 M1025 222 H1036 M990 293 L837 245 M887 310 H925 M1055 307 H1058 V290 H1060 M1055 313 H1058 V338 H1060 M990 330 V367" fill="none" stroke="#65cfc8" stroke-width="2"/>'
        connector += box(785, 204, "Message router", 102) + box(910, 204, "Transform", 115) + box(1036, 204, "Audit logger", 102)
        connector += box(785, 291, "External client", 102) + box(925, 291, "Enterprise gateway", 130)
        connector += box(1060, 272, "SIEM", 78) + box(1060, 320, "ERP", 78) + box(925, 367, "Memory adapter", 130)
    elif kind == "parallel":
        for i, label in enumerate(("Semantic", "Keyword", "Graph", "Temporal")):
            y = 211 + i * 52
            connector += f'<path d="M909 {y + 18} C947 {y + 18} 949 314 996 314" fill="none" stroke="#65cfc8" stroke-width="2"/>'
            connector += box(785, y, label)
        connector += box(996, 296, "Combine", 140)
    elif kind == "continuity":
        connector += box(785, 226, "Capture", 128) + box(785, 290, "Mode classifier", 128) + box(785, 354, "Per-user bank", 128)
        connector += '<path d="M849 265 V286 M849 329 V350 M918 373 H956" fill="none" stroke="#65cfc8" stroke-width="3"/>'
        connector += box(961, 354, "Relevant recall", 158)
    elif kind == "gears":
        # Linked circles stand for interacting operations; no performance data is implied.
        for x, y, r in ((870, 263, 55), (978, 306, 55), (1082, 266, 44), (1052, 385, 40)):
            connector += (f'<circle cx="{x}" cy="{y}" r="{r}" fill="#153a56" stroke="#65cfc8" stroke-width="5"/>'
                          f'<circle cx="{x}" cy="{y}" r="{r // 3}" fill="none" stroke="#65cfc8" stroke-width="4"/>')
        connector += '<path d="M921 283 L927 286 M1029 287 L1040 283 M1015 351 L1021 356" stroke="#65cfc8" stroke-width="6"/>'
    else:
        raise ValueError(f"unknown diagram: {kind}")
    return f'<g aria-label="Illustrative diagram">{connector}</g>\n'


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    stale = []
    entries = json.loads(DATA.read_text())
    for index, entry in enumerate(entries):
        output = ROOT / "memoranexus-docs/static/img/blog" / (Path(entry["old"]).stem + "-brand.svg")
        value = render_cover({**entry, "kind": "HISTORICAL UPSTREAM"}, index + 150)
        if entry["diagram"] == "architxt":
            value = value.replace(
                '<rect x="76" y="444"',
                '<text x="76" y="402" font-family="system-ui,sans-serif" font-size="26" fill="#b5c9dc">The Temporal Mosaic</text>\n<rect x="76" y="444"',
                1,
            )
        marker = '<g transform="translate(908 230)"'
        start = value.index(marker)
        value = value[:start] + diagram(entry["diagram"]) + '</svg>\n'
        if args.check:
            if not output.is_file() or output.read_text() != value:
                stale.append(str(output.relative_to(ROOT)))
        else:
            output.write_text(value)
    print(f"{len(entries)} recovered conceptual covers {'checked' if args.check else 'created'}.")
    if stale:
        print("Out of date:", *stale, sep="\n")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
