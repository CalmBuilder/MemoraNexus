#!/usr/bin/env python3
"""Recreate historical benchmark charts from recorded numbers, without raster edits.

Usage: python scripts/graphics/redraw-historical-charts.py [--check]
The JSON data file is reviewed against the original historical figures. These
results are explicitly labeled as historical, not current product measurements.
"""

from __future__ import annotations

import argparse
import io
import json
from pathlib import Path

import matplotlib

matplotlib.use("svg")
import matplotlib.pyplot as plt
from matplotlib.ticker import ScalarFormatter

ROOT = Path(__file__).resolve().parents[2]
DATA = Path(__file__).with_name("historical-embedding-charts.json")
BG = "#101d32"
FG = "#eaf1fa"
MUTED = "#a9bcd1"
GRID = "#33465c"
NEUTRAL = "#6b819a"
ACCENT = "#31c1b7"
BLUE = "#62aff4"
FOOTER = "Historical upstream results · not a measurement of MemoraNexus"

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "svg.fonttype": "none",
        "svg.hashsalt": "memoranexus-historical-embedding-charts-v1",
        "axes.unicode_minus": False,
        "savefig.facecolor": BG,
    }
)


def style(ax: plt.Axes) -> None:
    ax.set_facecolor(BG)
    ax.tick_params(colors=MUTED, labelsize=10, length=0, pad=8)
    for spine in ax.spines.values():
        spine.set_visible(False)


def heading(fig: plt.Figure, title: str, subtitle: str) -> None:
    fig.text(0.06, 0.93, "MEMORANEXUS  /  HISTORICAL BENCHMARKS", color=ACCENT, fontsize=10, fontweight="bold")
    fig.text(0.06, 0.865, title, color=FG, fontsize=20, fontweight="bold")
    fig.text(0.06, 0.818, subtitle, color=MUTED, fontsize=11)
    fig.text(0.06, 0.055, FOOTER, color=MUTED, fontsize=9)


def bar_chart(chart: dict) -> plt.Figure:
    fig = plt.figure(figsize=(12, 7), facecolor=BG)
    heading(fig, chart["title"], chart["metric"])
    ax = fig.add_axes([0.25, 0.16, 0.66, 0.59])
    style(ax)
    labels = [row[0] for row in chart["series"]]
    values = [float(row[1]) for row in chart["series"]]
    positions = list(range(len(labels)))
    colors = [ACCENT if i == chart["highlight"] else NEUTRAL for i in positions]
    bars = ax.barh(positions, values, color=colors, height=0.57, zorder=3)
    ax.set_yticks(positions, labels=labels)
    ax.invert_yaxis()
    ax.set_xlim(0, chart["axis_max"] * 1.12)
    ax.set_xlabel(chart["metric"], color=MUTED, labelpad=12, fontsize=10)
    ax.grid(axis="x", color=GRID, alpha=0.7, linewidth=0.65, zorder=0)
    ax.set_axisbelow(True)
    for bar, row in zip(bars, chart["series"]):
        label = str(row[1])
        ax.text(
            bar.get_width() + chart["axis_max"] * 0.012,
            bar.get_y() + bar.get_height() / 2,
            label,
            va="center",
            color=FG,
            fontsize=10,
            fontweight="bold",
        )
    return fig


def scatter_chart(chart: dict) -> plt.Figure:
    fig = plt.figure(figsize=(12, 7), facecolor=BG)
    heading(fig, chart["title"], chart["metric"])
    ax = fig.add_axes([0.11, 0.18, 0.51, 0.56])
    style(ax)
    ax.set_xscale("log")
    ax.set_xlim(5, 100)
    ax.set_ylim(60, 90)
    ax.set_xticks([5, 10, 20, 50, 100], labels=["5", "10", "20", "50", "100"])
    ax.xaxis.set_major_formatter(ScalarFormatter())
    ax.set_yticks([60, 70, 80, 90])
    ax.grid(color=GRID, alpha=0.65, linewidth=0.65, zorder=0)
    ax.set_axisbelow(True)
    ax.set_xlabel("Query latency, p50 (ms; log scale)", color=MUTED, labelpad=10)
    ax.set_ylabel("Retrieval quality, mean (%)", color=MUTED, labelpad=10)
    for i, (label, latency, quality) in enumerate(chart["series"]):
        ax.scatter(
            latency,
            quality,
            s=80 if i == 0 else 55,
            color=ACCENT if i == 0 else NEUTRAL,
            zorder=3,
        )
        # The numbered legend preserves labels and exact values without overlap.
        ax.annotate(str(i + 1), (latency, quality), xytext=(5, 4), textcoords="offset points", color=FG, fontsize=8)
        fig.text(
            0.66,
            0.725 - i * 0.065,
            f"{i + 1}. {label}  ·  {quality}%  /  {latency} ms",
            color=FG if i == 0 else MUTED,
            fontsize=8.5,
        )
    return fig


def render(fig: plt.Figure, title: str) -> str:
    buffer = io.StringIO()
    fig.savefig(buffer, format="svg", metadata={"Date": None, "Title": title, "Description": FOOTER})
    plt.close(fig)
    svg = buffer.getvalue()
    # Keep the text accessible to assistive technology as well as in RDF metadata.
    pos = svg.index(">", svg.index("<svg")) + 1
    return svg[:pos] + f"\n<title>{title}</title>\n<desc>{FOOTER}</desc>" + svg[pos:]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="verify the committed SVGs match the data and generator")
    args = parser.parse_args()
    data = json.loads(DATA.read_text())
    work = [(chart, bar_chart(chart)) for chart in data["charts"]]
    work.append((data["latency"], scatter_chart(data["latency"])))
    stale = []
    for chart, fig in work:
        target = ROOT / chart["file"]
        svg = render(fig, chart["title"])
        if args.check:
            if not target.exists() or target.read_text() != svg:
                stale.append(str(target.relative_to(ROOT)))
        else:
            target.write_text(svg)
        print(f"{'checked' if args.check else 'wrote'} {target.relative_to(ROOT)}")
    if stale:
        print("Charts differ from their source data/generator:", ", ".join(stale))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
