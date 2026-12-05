#!/usr/bin/env python3
"""Draw attributed, reviewable upstream release summaries as standalone SVGs.

The editable content is in historical_release_figure_data.json.  Rendering is
fully local: it does not read old bitmap files, call a model or start a service.
Set MEMORANEXUS_CHART_FONT to use a different installed CJK font.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

from redraw_historical_numeric_figures import (
    BACKGROUND, BLUE, GRID, INK, MUTED, OUT_DIR, ROOT, TEAL, save, setup_font,
)

DATA = Path(__file__).with_name("historical_release_figure_data.json")


def wrap(text: str, maximum: int = 80) -> list[str]:
    """Wrap prose without splitting words or code identifiers."""
    return textwrap.wrap(text, width=maximum, break_long_words=False, break_on_hyphens=False)


def draw_release(key: str, data: dict, preview: Path | None, out_dir: Path) -> None:
    version = data["version"]
    assert key == version.replace(".", "-")
    assert len(data["panels"]) in (4, 6)
    assert (ROOT / data["source"]).is_file()
    fig = plt.figure(figsize=(18, 16), facecolor=BACKGROUND)
    fig.text(0.045, 0.965, "MEMORANEXUS  /  HISTORICAL MATERIAL", color=TEAL, weight="bold", fontsize=15, va="top")
    fig.text(0.045, 0.925, f"Historical upstream release {version}", color=INK, weight="bold", fontsize=27, va="top")
    fig.text(0.045, 0.885, "Historical summary; not a MemoraNexus release or a feature guarantee.", color=MUTED, fontsize=14, va="top")

    labels = []
    rows = (0.845, 0.610, 0.375) if len(data["panels"]) == 6 else (0.845, 0.505)
    xs = (0.045, 0.51)
    width = 0.445
    height = 0.215 if len(data["panels"]) == 6 else 0.300
    for index, panel in enumerate(data["panels"]):
        col, row = index % 2, index // 2
        x, top = xs[col], rows[row]
        bottom = top - height
        fig.patches.append(FancyBboxPatch(
            (x, bottom), width, height,
            transform=fig.transFigure, boxstyle="round,pad=0.005,rounding_size=0.008",
            facecolor="white", edgecolor=GRID, linewidth=1.2, zorder=0,
        ))
        labels.append((fig.text(x + 0.013, top - 0.013, panel["title"], color=TEAL if col == 0 else BLUE,
                                fontsize=15, weight="bold", va="top"), x, bottom, width, height))
        y = top - 0.043
        for heading, body in panel["items"]:
            lines = wrap(body)
            labels.append((fig.text(x + 0.013, y, heading, color=INK, fontsize=11.8,
                                    weight="bold", va="top"), x, bottom, width, height))
            y -= 0.018
            for line in lines:
                labels.append((fig.text(x + 0.013, y, line, color=MUTED, fontsize=10.8,
                                        va="top"), x, bottom, width, height))
                y -= 0.015
            y -= 0.005

    fig.text(0.045, 0.105, "Figures and compatibility claims reflect historical upstream material, not measurements of this project; third-party integrations are unverified.",
             color=INK, fontsize=12, va="top")
    fig.text(0.045, 0.080, "Cloud services are not configured; scopes and tag filters do not replace authentication or authorization.", color=TEAL, fontsize=12, va="top")
    fig.text(0.045, 0.056, f"Source: historical upstream {version} release article; behavior may differ in the current version.",
             color=MUTED, fontsize=10.5, va="top")

    # Refuse to produce visually cropped content; include every panel item in
    # the accessible description because glyphs are saved as vector paths.
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    inverse = fig.transFigure.inverted()
    for label, x, bottom, card_width, card_height in labels:
        bbox = label.get_window_extent(renderer=renderer).transformed(inverse)
        if bbox.x0 < x or bbox.x1 > x + card_width or bbox.y0 < bottom or bbox.y1 > bottom + card_height:
            raise ValueError(f"Panel content does not fit in {key}: {label.get_text()!r}")
    desc = f"Historical upstream release {version}; not a MemoraNexus release or feature guarantee. "
    for panel in data["panels"]:
        desc += panel["title"] + ". "
        desc += " ".join(f"{heading}: {body}" for heading, body in panel["items"]) + " "
    desc += "Figures are historical upstream data; third-party integrations are unverified; cloud services are not configured."
    save(fig, out_dir / f"version-{key}-release-brand.svg", f"Historical upstream release {version} summary", desc, preview)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", nargs="+", help="Version keys to render, e.g. 0-10-2")
    parser.add_argument("--preview-dir", type=Path, help="Optional directory for local PNG previews")
    parser.add_argument("--output-dir", type=Path, default=OUT_DIR)
    args = parser.parse_args()
    data = json.loads(DATA.read_text())
    selected = args.only if args.only else list(data)
    missing = set(selected) - data.keys()
    if missing:
        parser.error(f"Unknown version keys: {', '.join(sorted(missing))}")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    setup_font()
    for key in selected:
        draw_release(key, data[key], args.preview_dir, args.output_dir)
        print(f"Rendered upstream version {data[key]['version']}")


if __name__ == "__main__":
    main()
