#!/usr/bin/env python3
"""Create five attributed diagrams from the historical OpenBot workflow.

These diagrams are conceptual redrawings, not screenshots and not evidence
of a current listing, integration, cloud service, authorization or connection.
No third-party service, browser or model is contacted.

Regenerate the article share image with::

    MPLCONFIGDIR=/tmp/mn-chart-mpl python scripts/rebrand/redraw_historical_openbot_figures.py \
        --only marketplace --preview-dir memoranexus-docs/static/img/blog
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle

from redraw_historical_numeric_figures import (
    BACKGROUND, BLUE, GRID, INK, MUTED, OUT_DIR, TEAL, VIOLET, save, setup_font,
)


def canvas(title: str):
    fig = plt.figure(figsize=(16, 9), facecolor=BACKGROUND)
    fig.text(0.045, 0.96, "MEMORANEXUS  /  HISTORICAL INTEGRATION EXAMPLE", color=TEAL,
             weight="bold", fontsize=13.5, va="top")
    fig.text(0.045, 0.895, title, color=INK, weight="bold", fontsize=24, va="top")
    fig.text(0.045, 0.835, "Upstream workflow diagram  ·  Not a screenshot  ·  Current integration unverified",
             color=MUTED, fontsize=12.5, va="top")
    ax = fig.add_axes([0.05, 0.27, 0.90, 0.49])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.set_axis_off()
    fig.text(0.05, 0.17, "This diagram does not establish a current marketplace listing, authorization or connection.",
             color=INK, fontsize=12)
    fig.text(0.05, 0.12, "MemoraNexus cloud services are not configured; OpenBot compatibility has not been verified.",
             color=TEAL, weight="bold", fontsize=12)
    return fig, ax


def card(ax, x, y, width, height, title: str, lines: list[str], *, color=TEAL):
    ax.add_patch(FancyBboxPatch(
        (x, y), width, height, boxstyle="round,pad=0.5,rounding_size=2",
        linewidth=1.3, edgecolor=GRID, facecolor="white",
    ))
    ax.text(x + 2.5, y + height - 7, title, ha="left", va="top", color=color,
            weight="bold", fontsize=14)
    for i, line in enumerate(lines):
        ax.text(x + 2.5, y + height - 19 - 8 * i, line, ha="left", va="top",
                color=INK, fontsize=11.5)


def arrow(ax, start: tuple[float, float], end: tuple[float, float]):
    ax.annotate("", xy=end, xytext=start,
                arrowprops={"arrowstyle": "-|>", "color": TEAL, "lw": 2, "mutation_scale": 14})


def finish(fig, out_dir: Path, preview: Path | None, name: str, title: str, desc: str):
    description = ("Historical upstream OpenBot workflow diagram, not a screenshot. " + desc +
                   " This does not establish a current integration or marketplace listing. "
                   "MemoraNexus cloud services are not configured.")
    save(fig, out_dir / name, title, description, preview)


def marketplace(out_dir: Path, preview: Path | None):
    fig, ax = canvas("Find an app in the historical marketplace")
    card(ax, 1, 31, 27, 43, "1  Marketplace", ["Open the Apps section", "from the marketplace."], color=BLUE)
    card(ax, 36, 31, 27, 43, "2  Productivity", ["Browse or search the", "productivity category."], color=TEAL)
    card(ax, 71, 31, 28, 43, "3  Historical listing", ["The original image showed", "an upstream memory app", "with a Connect action."], color=VIOLET)
    arrow(ax, (28, 53), (35, 53))
    arrow(ax, (63, 53), (70, 53))
    finish(fig, out_dir, preview, "openbot-marketplace-apps-brand.svg", "Historical marketplace navigation",
           "The original workflow opens marketplace Apps, browses Productivity and finds the historical upstream memory app.")


def listing(out_dir: Path, preview: Path | None):
    fig, ax = canvas("Three prompts in the historical app listing")
    card(ax, 1, 29, 30, 45, "RECALL", ["What is already known", "about this project", "before we start?"], color=BLUE)
    card(ax, 35, 29, 30, 45, "RETAIN", ["Keep the decisions and", "open questions from", "this conversation."], color=TEAL)
    card(ax, 69, 29, 30, 45, "REFLECT", ["What patterns appear", "in the last month", "of work?"], color=VIOLET)
    finish(fig, out_dir, preview, "openbot-memoranexus-listing-brand.svg", "Historical app listing prompts",
           "The historical listing showed example prompts for recalling project knowledge, retaining decisions and open questions, and reflecting on recent work.")


def connect(out_dir: Path, preview: Path | None):
    fig, ax = canvas("Historical connection choices")
    card(ax, 1, 31, 26, 44, "Start connection", ["The upstream dialog", "offered two paths."], color=BLUE)
    card(ax, 43, 55, 55, 36, "Browser sign-in", ["Continue in the browser, then review", "the organization access request."], color=TEAL)
    card(ax, 43, 6, 55, 36, "API key alternative", ["The historical dialog also offered", "an API key option."], color=VIOLET)
    arrow(ax, (27, 58), (42, 72))
    arrow(ax, (27, 48), (42, 24))
    finish(fig, out_dir, preview, "openbot-connect-memoranexus-brand.svg", "Historical connection choices",
           "The original upstream connection dialog offered browser sign-in or an API key alternative. No current hosted sign-in or API key service is claimed.")


def approve(out_dir: Path, preview: Path | None):
    fig, ax = canvas("Review the historical MCP access request")
    card(ax, 1, 24, 28, 56, "1  Organization", ["Choose an organization", "to authorize (example)."], color=BLUE)
    card(ax, 36, 24, 29, 56, "2  Review MCP access", ["Access the selected org's", "MCP server using your role.", "Name and email visible.", "Treat like creating an API key."], color=TEAL)
    card(ax, 72, 24, 27, 56, "3  Decision", ["The historical flow", "offered approve and", "continue."], color=VIOLET)
    arrow(ax, (29, 52), (35, 52))
    arrow(ax, (65, 52), (71, 52))
    finish(fig, out_dir, preview, "openbot-approve-mcp-brand.svg", "Historical MCP access approval example",
           "The upstream approval example asked an authorized person to choose an organization, review access using their role, note that name and email were visible, and treat approval with the same care as creating an API key before continuing.")


def connected(out_dir: Path, preview: Path | None):
    fig, ax = canvas("A historical connected state")
    card(ax, 4, 25, 42, 55, "Historical status", ["The original image showed", "a green Connected indicator.", "This is only an illustration."], color=TEAL)
    ax.add_patch(Circle((10, 38), 2, color=TEAL))
    card(ax, 57, 25, 39, 55, "Follow-up described", ["The article then described", "enabling the app for", "selected agents."], color=BLUE)
    arrow(ax, (46, 52), (56, 52))
    finish(fig, out_dir, preview, "openbot-memoranexus-connected-brand.svg", "Historical connected-state example",
           "The original image showed a Connected status; the article then described enabling the app for selected agents. This conceptual diagram is not evidence of a live connection.")


DRAW = {
    "marketplace": marketplace,
    "listing": listing,
    "connect": connect,
    "approve": approve,
    "connected": connected,
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", nargs="+", choices=DRAW.keys())
    parser.add_argument("--preview-dir", type=Path)
    parser.add_argument("--output-dir", type=Path, default=OUT_DIR)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    setup_font()
    for key in args.only or DRAW:
        DRAW[key](args.output_dir, args.preview_dir)
        print(f"Rendered historical OpenBot diagram: {key}")


if __name__ == "__main__":
    main()
