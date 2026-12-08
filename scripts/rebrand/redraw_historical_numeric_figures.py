#!/usr/bin/env python3
"""Redraw three historical charts from their documented numeric tables.

Requires matplotlib and a CJK font. Set MEMORANEXUS_CHART_FONT if the default
Noto font is installed at a different location. The SVGs include glyph paths,
so viewers do not need the source font. Optional --preview-dir writes PNGs to
a separate directory for human review; it never reads or edits the old images.
"""

from __future__ import annotations

import argparse
import html
import json
import os
from pathlib import Path
import re

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager, ticker


ROOT = Path(__file__).resolve().parents[2]
DATA_FILE = Path(__file__).with_name("historical_numeric_figure_data.json")
OUT_DIR = ROOT / "memoranexus-docs/static/img/blog"

BACKGROUND = "#f5f9f8"
INK = "#132e43"
MUTED = "#526779"
GRID = "#dce7e5"
BLUE = "#176da4"
TEAL = "#008c83"
VIOLET = "#7256a7"
ORANGE = "#c47631"
CORAL = "#c65f5b"
GRAY = "#71808b"


def setup_font() -> None:
    preferred = os.environ.get(
        "MEMORANEXUS_CHART_FONT",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    )
    path = Path(preferred)
    if not path.is_file():
        raise SystemExit("A CJK font is required; set MEMORANEXUS_CHART_FONT to its file.")
    font_manager.fontManager.addfont(str(path))
    name = font_manager.FontProperties(fname=str(path)).get_name()
    plt.rcParams.update(
        {
            "font.family": name,
            "axes.unicode_minus": False,
            "svg.fonttype": "path",
            "svg.hashsalt": "memoranexus-historical-numeric-figures-v1",
            "savefig.facecolor": BACKGROUND,
        }
    )


def table_rows(text: str) -> list[list[str]]:
    rows = []
    for line in text.splitlines():
        if line.startswith("|") and line.endswith("|"):
            rows.append(
                [
                    re.sub(r"\*\*|`", "", cell).strip()
                    for cell in line.strip("|").split("|")
                ]
            )
    return rows


def numeric_cell(text: str) -> float:
    return float(text.replace(",", "").replace("%", "").replace("MB", "").strip())


def validate_data(data: dict) -> None:
    """Fail before writing any image if values diverge from source tables."""
    growth = data["growth"]
    rows = table_rows((ROOT / growth["source"]).read_text())
    for series in growth["series"]:
        matches = [row for row in rows if len(row) == 9 and row[0] == series["source_label"]]
        assert len(matches) == 1, f"Missing or duplicate growth series: {series['source_label']}"
        assert [numeric_cell(x) for x in matches[0][1:]] == series["values"]
    for item in growth["day_222"]:
        matches = [row for row in rows if len(row) == 3 and row[0] == item["source_label"]]
        assert len(matches) == 1 and numeric_cell(matches[0][1]) == item["stars"]
    assert growth["days"] == [30, 60, 90, 120, 150, 180, 210, 222]

    memory = data["memory"]
    rows = table_rows((ROOT / memory["source"]).read_text())
    for label, key in (("before", "split_before_mb"), ("after", "split_after_mb")):
        matches = [row for row in rows if len(row) == 4 and row[0] == label]
        assert len(matches) == 1 and [numeric_cell(x) for x in matches[0][1:]] == memory[key]
    for source_label, index in (("Sizing", 0), ("Chunking", 1)):
        matches = [row for row in rows if len(row) == 3 and source_label in row[0]]
        stage = memory["stages_45mb"][index]
        assert len(matches) == 1 and [numeric_cell(x) for x in matches[0][1:]] == [
            stage["before_mb"], stage["after_mb"]
        ]
    assert memory["stages_45mb"][2]["before_mb"] == memory["split_before_mb"][1]
    assert memory["stages_45mb"][2]["after_mb"] == memory["split_after_mb"][1]

    beam = data["beam"]
    rows = table_rows((ROOT / beam["source"]).read_text())
    for item in beam["tiers"]:
        matches = [row for row in rows if len(row) == 5 and row[0] == item["tier"]]
        assert len(matches) == 1 and [numeric_cell(x) for x in matches[0][1:]] == [
            item["upstream"], item["honcho"], item["light"], item["rag"]
        ]
    assert beam["tiers"][-1]["upstream"] == 64.1
    assert beam["tiers"][-1]["honcho"] == 40.6


def frame(title: str, subtitle: str):
    fig = plt.figure(figsize=(16, 9), facecolor=BACKGROUND)
    fig.text(0.045, 0.955, "MEMORANEXUS  /  HISTORICAL MATERIAL", color=TEAL, weight="bold", fontsize=14)
    fig.text(0.045, 0.895, title, color=INK, weight="bold", fontsize=27)
    fig.text(0.045, 0.85, subtitle, color=MUTED, fontsize=13.5)
    return fig


def style_axis(ax) -> None:
    ax.set_facecolor("white")
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(axis="both", labelcolor=MUTED, colors=MUTED, length=0, labelsize=10.5)


def save(fig, output: Path, title: str, description: str, preview_dir: Path | None) -> None:
    fig.savefig(output, format="svg", metadata={"Date": None, "Creator": "MemoraNexus", "Title": title})
    content = output.read_text()
    root_start = content.index("<svg ")
    root_end = content.index(">", root_start)
    content = (
        content[:root_end]
        + ' role="img" aria-labelledby="chart-title chart-description"'
        + content[root_end : root_end + 1]
        + f"\n<title id=\"chart-title\">{html.escape(title)}</title>"
        + f"\n<desc id=\"chart-description\">{html.escape(description)}</desc>"
        + content[root_end + 1 :]
    )
    output.write_text(content)
    if preview_dir is not None:
        preview_dir.mkdir(parents=True, exist_ok=True)
        fig.savefig(preview_dir / (output.stem + ".png"), dpi=100)
    plt.close(fig)


def draw_growth(data: dict, preview_dir: Path | None) -> None:
    fig = frame(
        "Open-source memory projects: historical age-matched growth",
        "Article samples from days 30–222 after repository creation  ·  Observed 2026-06-09",
    )
    ax = fig.add_axes([0.075, 0.49, 0.63, 0.29])
    style_axis(ax)
    ax.grid(axis="y", color=GRID, linewidth=0.9)
    colors = [TEAL, VIOLET, BLUE, ORANGE]
    for series, color in zip(data["series"], colors, strict=True):
        ax.plot(
            data["days"], series["values"], marker="o", markersize=4.5, linewidth=2.1,
            color=color, label=series["name"],
        )
    ax.set_xlim(25, 229)
    ax.set_ylim(0, 17500)
    ax.set_xticks(data["days"])
    ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda value, _: f"{value:,.0f}"))
    ax.set_xlabel("Days since repository creation", color=MUTED, fontsize=11)
    ax.set_ylabel("GitHub stars", color=MUTED, fontsize=11)
    ax.legend(loc="upper left", frameon=False, ncol=2, fontsize=9.5)

    right = fig.add_axes([0.745, 0.45, 0.215, 0.33])
    right.set_axis_off()
    right.text(0, 1, "Historical day-222 totals", color=INK, fontsize=14, weight="bold", va="top")
    for i, item in enumerate(data["day_222"]):
        y = 0.89 - 0.115 * i
        right.text(0, y, item["name"], color=TEAL if i == 0 else INK, fontsize=10.5, va="center")
        right.text(1, y, f"{item['stars']:,}", color=INK, fontsize=10.5, ha="right", va="center")

    tabax = fig.add_axes([0.055, 0.18, 0.89, 0.19])
    tabax.set_axis_off()
    table = tabax.table(
        cellText=[[item["name"], *[f"{n:,}" for n in item["values"]]] for item in data["series"]],
        colLabels=["Historical project", *[str(x) for x in data["days"]]],
        cellLoc="center", loc="center",
        colWidths=[0.19, *([0.101] * 8)],
    )
    table.auto_set_font_size(False)
    table.set_fontsize(10.2)
    table.scale(1, 1.75)
    for (row, col), cell in table.get_celld().items():
        cell.set_edgecolor(GRID)
        cell.set_linewidth(0.7)
        cell.set_facecolor("#e8f2f0" if row == 0 else "white")
        cell.get_text().set_color(TEAL if row == 1 and col == 0 else INK)
        if row == 0:
            cell.get_text().set_weight("bold")

    fig.text(0.055, 0.112, "The original used calendar dates; this chart connects only the published age-matched sample points.", color=MUTED, fontsize=11)
    fig.text(0.055, 0.075, "Historical upstream data, not MemoraNexus repository measurements; day-222 total is about 2.3x Mem0.", color=MUTED, fontsize=11)
    save(
        fig, OUT_DIR / "fastest-growing-oss-ai-memory-brand.svg",
        "Historical upstream GitHub growth samples",
        "Four projects are compared at days 30, 60, 90, 120, 150, 180, 210 and 222. The upstream project had 16,035 stars on day 222; Mem0 had 6,942. These are not MemoraNexus repository data.",
        preview_dir,
    )


def draw_memory(data: dict, preview_dir: Path | None) -> None:
    fig = frame(
        "Retain pipeline: historical peak memory allocations",
        "Upstream 0.9.2 before/after  ·  Python allocation peaks for individual documents in separate runs",
    )
    left = fig.add_axes([0.075, 0.36, 0.405, 0.39])
    style_axis(left)
    left.grid(axis="y", color=GRID, linewidth=0.9)
    pos = list(range(len(data["body_sizes_mb"])))
    width = 0.34
    before = left.bar([x - width / 2 for x in pos], data["split_before_mb"], width, color=CORAL, label="Before")
    after = left.bar([x + width / 2 for x in pos], data["split_after_mb"], width, color=TEAL, label="After")
    left.bar_label(before, labels=[f"{x:.1f}" for x in data["split_before_mb"]], padding=3, fontsize=10)
    left.bar_label(after, labels=[f"{x:.1f}" for x in data["split_after_mb"]], padding=3, fontsize=10)
    left.set_xticks(pos, [f"{n} MB" for n in data["body_sizes_mb"]])
    left.set_ylim(0, 240)
    left.set_title("Sub-batch split and screen", loc="left", color=INK, fontsize=14, pad=12)
    left.set_xlabel("Input document size", color=MUTED, fontsize=11)
    left.set_ylabel("Peak allocation (MB)", color=MUTED, fontsize=11)
    left.legend(loc="upper left", frameon=False, fontsize=10)

    right = fig.add_axes([0.57, 0.36, 0.38, 0.39])
    style_axis(right)
    right.grid(axis="y", color=GRID, linewidth=0.9)
    stages = data["stages_45mb"]
    pos = list(range(len(stages)))
    before = right.bar([x - width / 2 for x in pos], [x["before_mb"] for x in stages], width, color=CORAL)
    after = right.bar([x + width / 2 for x in pos], [x["after_mb"] for x in stages], width, color=TEAL)
    right.bar_label(before, labels=[f'{x["before_mb"]:.1f}' for x in stages], padding=3, fontsize=10)
    right.bar_label(after, labels=[f'{x["after_mb"]:.1f}' for x in stages], padding=3, fontsize=10)
    right.set_xticks(pos, [x["name"] for x in stages])
    right.set_ylim(0, 450)
    right.set_title("45 MB document: operation stages", loc="left", color=INK, fontsize=14, pad=12)
    right.set_ylabel("Peak allocation (MB)", color=MUTED, fontsize=11)

    fig.text(0.075, 0.247, "The original includes a 4 MB document but gives no exact peak for it; no value is invented here.", color=INK, fontsize=12)
    fig.text(0.075, 0.205, "tracemalloc measures Python allocation peaks, not process RSS or model VRAM; the split-and-screen stage was measured separately.", color=MUTED, fontsize=11)
    fig.text(0.075, 0.163, "The input body still occupies memory; concurrency and budgets affect total worker usage.", color=MUTED, fontsize=11)
    fig.text(0.075, 0.096, "Historical upstream measurements, not measurements of the current MemoraNexus version.", color=TEAL, fontsize=11, weight="bold")
    save(
        fig, OUT_DIR / "retain-memory-budget-brand.svg",
        "Historical upstream Retain peak allocations",
        "Split and screen for 16, 45 and 90 MB documents: before peaks were 55.6, 113.9 and 204.4 MB; after peaks were 25.5, 25.5 and 25.6 MB. No exact 4 MB value is supplied.",
        preview_dir,
    )


def draw_beam(data: dict, preview_dir: Path | None) -> None:
    fig = frame(
        "BEAM: historical upstream 10M comparison",
        "Context length: 10 million tokens  ·  Scores in percent  ·  Historical article data",
    )
    last = data["tiers"][-1]
    labels = ["Upstream (historical)", "Honcho", "LIGHT baseline", "RAG baseline"]
    values = [last["upstream"], last["honcho"], last["light"], last["rag"]]
    ax = fig.add_axes([0.22, 0.40, 0.40, 0.34])
    style_axis(ax)
    ax.grid(axis="x", color=GRID, linewidth=0.9)
    bars = ax.barh(range(4), values, height=0.5, color=[TEAL, BLUE, GRAY, "#98a7af"])
    ax.invert_yaxis()
    ax.set_yticks(range(4), labels)
    ax.set_xlim(0, 80)
    ax.set_xlabel("BEAM score (%)", color=MUTED, fontsize=11)
    ax.bar_label(bars, labels=[f"{value:.1f}%" for value in values], padding=5, fontsize=12, color=INK)

    table_ax = fig.add_axes([0.66, 0.39, 0.30, 0.34])
    table_ax.set_axis_off()
    table_ax.text(0, 1.08, "All tiers from the article", color=INK, fontsize=14, weight="bold")
    table = table_ax.table(
        cellText=[
            [row["tier"], *[f'{row[key]:.1f}%' for key in ("upstream", "honcho", "light", "rag")]]
            for row in data["tiers"]
        ],
        colLabels=["Length", "Upstream", "Honcho", "LIGHT", "RAG"],
        cellLoc="center", loc="center",
        colWidths=[0.15, 0.20, 0.24, 0.20, 0.18],
    )
    table.auto_set_font_size(False)
    table.set_fontsize(10.4)
    table.scale(1.05, 2.0)
    for (row, col), cell in table.get_celld().items():
        cell.set_edgecolor(GRID)
        cell.set_linewidth(0.7)
        cell.set_facecolor("#e8f2f0" if row == 0 else ("#edf7f5" if row == 4 else "white"))
        cell.get_text().set_color(INK)
        if row == 0 or row == 4:
            cell.get_text().set_weight("bold")

    fig.text(0.075, 0.27, "10M: 64.1% vs 40.6% is a 23.5 percentage-point difference (about 57.9% relative).", color=INK, fontsize=13)
    fig.text(0.075, 0.222, "LIGHT and RAG are Llama-4-Maverick baselines; see the historical article for other model configurations.", color=MUTED, fontsize=11)
    fig.text(0.075, 0.174, "Historical upstream results, not measurements of the current MemoraNexus version or deployment.", color=TEAL, fontsize=11, weight="bold")
    save(
        fig, OUT_DIR / "beam-benchmark-chart-brand.svg",
        "Historical upstream BEAM 10M comparison",
        "Upstream project 64.1%, Honcho 40.6%, LIGHT baseline 26.6%, RAG baseline 24.9%. These are historical upstream data, not MemoraNexus measurements.",
        preview_dir,
    )


def main() -> None:
    global OUT_DIR
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview-dir", type=Path)
    parser.add_argument("--output-dir", type=Path, default=OUT_DIR)
    args = parser.parse_args()
    OUT_DIR = args.output_dir
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    data = json.loads(DATA_FILE.read_text())
    validate_data(data)
    setup_font()
    draw_growth(data["growth"], args.preview_dir)
    draw_memory(data["memory"], args.preview_dir)
    draw_beam(data["beam"], args.preview_dir)
    print("Validated source tables and redrew three historical SVG figures.")


if __name__ == "__main__":
    main()
