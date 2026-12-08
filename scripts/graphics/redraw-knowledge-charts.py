#!/usr/bin/env python3
"""Render light and dark vector charts from reviewed historical benchmark data."""

from __future__ import annotations

import argparse
import io
import json
from pathlib import Path
from xml.sax.saxutils import escape

import matplotlib

matplotlib.use("svg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
DATA = Path(__file__).with_name("historical-knowledge-charts.json")
TARGET = Path("memoranexus-docs/static/img/blog/knowledge-banks")
FOOTER = "Historical upstream results and prices · not current MemoraNexus measurements or pricing"
THEMES = {
    "light": {"bg": "#ffffff", "fg": "#16253b", "muted": "#526a80", "neutral": "#9aafc2", "grid": "#d7e3ed"},
    "dark": {"bg": "#101d32", "fg": "#eaf1fa", "muted": "#b7c7d8", "neutral": "#6b819a", "grid": "#33465c"},
}
ACCENT = "#13a99f"

plt.rcParams.update(
    {"font.family": "DejaVu Sans", "svg.fonttype": "none", "svg.hashsalt": "memoranexus-knowledge-history-v1"}
)


def render(chart: dict, theme_name: str) -> str:
    theme = THEMES[theme_name]
    fig = plt.figure(figsize=(14, 8), facecolor=theme["bg"])
    fig.text(0.05, 0.935, "MEMORANEXUS  /  HISTORICAL BENCHMARKS", color=ACCENT, fontsize=10, fontweight="bold")
    fig.text(0.05, 0.875, chart["title"], color=theme["fg"], fontsize=20, fontweight="bold")
    fig.text(0.05, 0.825, chart["subtitle"], color=theme["muted"], fontsize=10.5)
    fig.text(0.05, 0.052, FOOTER, color=theme["muted"], fontsize=9)
    ax = fig.add_axes([0.31, 0.16, 0.50, 0.58], facecolor=theme["bg"])
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(colors=theme["muted"], labelsize=9.3, length=0, pad=8)
    rows = chart["rows"]
    positions = list(range(len(rows)))
    colors = [ACCENT if i in chart["highlight"] else theme["neutral"] for i in positions]
    bars = ax.barh(positions, [row[1] for row in rows], color=colors, height=0.58, zorder=3)
    ax.set_yticks(positions, labels=[row[0] for row in rows])
    ax.invert_yaxis()
    ax.set_xlim(0, chart["axis_max"] * 1.14)
    ax.set_xlabel(chart["metric"], color=theme["muted"], labelpad=10)
    ax.grid(axis="x", color=theme["grid"], alpha=0.7, linewidth=0.7)
    ax.set_axisbelow(True)
    for bar, row in zip(bars, rows):
        ax.text(bar.get_width()+1, bar.get_y()+bar.get_height()/2, str(row[1]),
                va="center", fontsize=9.5, fontweight="bold", color=theme["fg"])
        if row[2]:
            # Prices were present in the original chart and are historical.
            ax.text(chart["axis_max"]*1.16, bar.get_y()+bar.get_height()/2, row[2],
                    va="center", fontsize=8.5, color=theme["muted"])
    output = io.StringIO()
    fig.savefig(output, format="svg", facecolor=theme["bg"],
                metadata={"Date": None, "Title": chart["title"], "Description": FOOTER})
    plt.close(fig)
    svg = output.getvalue()
    pos = svg.index(">", svg.index("<svg")) + 1
    return svg[:pos] + f"\n<title>{escape(chart['title'])}</title>\n<desc>{escape(FOOTER)}</desc>" + svg[pos:]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--output-root", type=Path, default=ROOT)
    args = parser.parse_args()
    entries = json.loads(DATA.read_text())["charts"]
    stale = []
    for chart in entries:
        for theme in THEMES:
            rel = TARGET / f"{chart['basename']}-{theme}-brand.svg"
            target = args.output_root / rel
            value = render(chart, theme)
            if args.check:
                if not target.is_file() or target.read_text() != value:
                    stale.append(str(rel))
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(value)
            print(f"{'checked' if args.check else 'rendered'} {rel}")
    if stale:
        print("Out of date:", *stale, sep="\n")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
