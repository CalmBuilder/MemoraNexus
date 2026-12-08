#!/usr/bin/env python3
"""Recreate historical examples as labelled, editable illustrations.

The star chart uses approximate samples from the old graphic; it does not
purport to be new repository metrics or a fresh GitHub measurement.
"""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "memoranexus-docs/static/img/blog"


def text(x: float, y: float, value: str, size: int = 20, color: str = "#d8e9f7", weight: int = 400, anchor: str = "start") -> str:
    return (f'<text x="{x:g}" y="{y:g}" font-family="system-ui,sans-serif" '
            f'font-size="{size}" font-weight="{weight}" fill="{color}" '
            f'text-anchor="{anchor}">{html.escape(value)}</text>\n')


def frame(title: str, subtitle: str, height: int) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{height}" viewBox="0 0 1200 {height}" role="img" aria-labelledby="title desc">\n'
            f'<title id="title">{html.escape(title)}</title><desc id="desc">{html.escape(subtitle)}</desc>\n'
            f'<rect width="1200" height="{height}" fill="#0a2035"/>\n'
            + text(54, 49, "MemoraNexus", 22, "#f4fbff", 700)
            + '<path d="M54 66 H1146" stroke="#33516c"/>\n'
            + text(600, 112, title, 36, "#f4fbff", 700, "middle")
            + text(600, 144, subtitle, 17, "#b5d4e6", 400, "middle"))


def close(height: int, note: str) -> str:
    return ('<path d="M54 %d H1146" stroke="#33516c"/>\n' % (height - 55)
            + text(54, height - 24, note, 14, "#b5d4e6")
            + text(1146, height - 24, "Remember. Reflect. Evolve.", 14, "#b5d4e6", 400, "end")
            + '</svg>\n')


def mental_model() -> str:
    value = frame("Mental model history: Alice's career", "Fictional upstream example · reconstructed illustration, not a screenshot", 830)
    value += text(600, 187, "History: change 2 of 2 · 2026-03-10 17:32:09", 16, "#a9c8dd", 400, "middle")
    for x, title, color in ((55, "BEFORE", "#ff9b9b"), (620, "AFTER", "#8de1ad")):
        value += f'<rect x="{x}" y="213" width="525" height="520" rx="14" fill="#102d43" stroke="#345875"/>\n'
        value += text(x + 25, 250, title, 21, color, 700)
    before = [
        "Summary of Alice's career", "Prior to March 10, 2026:",
        "Records show Alice works at Google.", "March 10, 2026 — same-day events:",
        "Alice started working at Anthropic", "to work on Claude Code.",
        "Another entry states Alice was fired", "from Anthropic, with the recorded phrase:",
        '"because it broke Claude Code."',
        "Following those events, a record shows", "Alice was re-hired at Google.",
    ]
    after = [
        "Alice — Career summary", "A timeline from stored memories:",
        '"Alice works at Google." (recorded as', "current/previous employment)",
        "2026-03-10: Alice started working at", "Anthropic to work on Claude Code.",
        "2026-03-10: Alice was fired from", "Anthropic; the memory connects this", 'to "it broke Claude Code."',
        "2026-03-10: Alice was re-hired", "at Google.",
    ]
    for i, line in enumerate(before):
        value += text(80, 291 + i * 35, line, 17, "#ffd4d4")
    for i, line in enumerate(after):
        value += text(645, 291 + i * 35, line, 17, "#d3f9dd")
    return value + close(830, "Fictional names and events · historical example, not current product behavior")


def knowledge_page() -> str:
    value = frame("Knowledge-page download", "Historical example · reconstructed illustration, not a screenshot", 900)
    value += '<rect x="55" y="178" width="1090" height="620" rx="16" fill="#102d43" stroke="#345875"/>\n'
    value += text(88, 225, "Fictional bank: acme-support", 19, "#b6d4e9", 600)
    value += text(88, 271, "Billing & refunds", 29, "#f4fbff", 700)
    value += '<rect x="887" y="236" width="220" height="52" rx="10" fill="#194c69" stroke="#65cfc8"/>\n'
    value += text(997, 269, "Download PDF / Markdown", 15, "#edfbff", 700, "middle")
    value += text(88, 307, "Historical example: 12 memories · in sync · refreshed 7 minutes ago", 15, "#a9c8dd")
    value += text(88, 351, "This fictional page summarizes example billing and refund terms.", 18)
    value += text(88, 393, "INVOICING AND BILLING", 17, "#65d4cb", 700)
    lines = [
        "• Invoices are issued on the first day of every month.",
        "• VAT applies to EU customers unless a valid VAT ID is provided.",
        "• Customers may switch from monthly to annual billing; remaining credit is retained.",
    ]
    for i, line in enumerate(lines):
        value += text(88, 428 + i * 32, line, 17)
    value += text(88, 552, "REFUND POLICIES", 17, "#65d4cb", 700)
    lines = [
        "• Monthly plans: full refund if requested within 30 days of purchase.",
        "  The example policy was updated in October 2026, from 14 days.",
        "• Annual plans: prorated refund based on unused months.",
        "• Approved refunds return to the original payment method within 5–7 business days.",
    ]
    for i, line in enumerate(lines):
        value += text(88, 587 + i * 32, line, 17)
    value += text(88, 756, "ACME and these terms are fictional examples, not customer or product policy.", 16, "#ffd997", 600)
    return value + close(900, "Historical material · availability and behavior must be verified separately")


def star_history() -> str:
    data = json.loads(Path(__file__).with_name("star-history-estimates.json").read_text())
    value = frame("Historical GitHub star comparison", "Approximate reconstruction from a historical image · not current project data", 880)
    value += text(600, 178, "Approximate sample points only; source data and current counts were not independently verified.", 15, "#ffd997", 500, "middle")
    # Dates are approximate years derived from the original chart axis. Star counts
    # are pixel estimates rounded to the nearest 100, never new API measurements.
    left, right, top, bottom = 150, 1125, 300, 750
    xcoord = lambda year: left + (year - 2023.45) / 3.0 * (right - left)
    ycoord = lambda stars: bottom - stars / 60000 * (bottom - top)
    for i, item in enumerate(data["series"]):
        x, y = 165 + (i % 3) * 335, 215 + (i // 3) * 32
        value += f'<path d="M{x} {y-5} h34" stroke="{item["color"]}" stroke-width="5"/>\n'
        value += text(x + 43, y, item["name"], 15)
    for stars in range(0, 60001, 10000):
        y = ycoord(stars)
        value += f'<path d="M{left} {y:g} H{right}" stroke="#33516c"/>\n'
        value += text(left - 12, y + 5, f"{stars // 1000}k", 15, "#b5d4e6", 400, "end")
    for year in (2024, 2025, 2026):
        x = xcoord(year)
        value += f'<path d="M{x:g} {top} V{bottom}" stroke="#28485f"/>\n'
        value += text(x, bottom + 28, str(year), 15, "#b5d4e6", 400, "middle")
    for item in data["series"]:
        points = " ".join(f"{xcoord(year):.1f},{ycoord(stars):.1f}" for year, stars in item["points"])
        value += f'<polyline points="{points}" fill="none" stroke="{item["color"]}" stroke-width="3.5" stroke-linejoin="round"/>\n'
    value += text(left, 283, "GitHub stars (approximate)", 16, "#b5d4e6", 500)
    return value + close(880, "Historical upstream and third-party projects · plotted values are estimates, not exact records")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    outputs = {
        OUT / "release0417/mm-brand.svg": mental_model(),
        OUT / "version-1-1-0-page-downloads-brand.svg": knowledge_page(),
        OUT / "star-history-comparison-brand.svg": star_history(),
    }
    stale = []
    for path, content in outputs.items():
        if args.check:
            if not path.is_file() or path.read_text() != content:
                stale.append(str(path.relative_to(ROOT)))
        else:
            path.write_text(content)
    print(f"{len(outputs)} archival illustrations {'checked' if args.check else 'created'}.")
    if stale:
        print("Out of date:", *stale, sep="\n")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
