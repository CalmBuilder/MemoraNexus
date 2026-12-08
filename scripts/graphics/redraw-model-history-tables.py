#!/usr/bin/env python3
"""Recreate upstream historical model tables as readable, editable SVG.

Values are transcribed from the historical screenshots and are deliberately
labelled as upstream results, not measurements of the current project.
"""

from __future__ import annotations

import argparse
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
IMG = "memoranexus-docs/static/img/"
BLOG = IMG + "blog/"

DECISION = {
    "title": "Historical decision model comparison",
    "subtitle": "Historical source decision model: 0.8B parameters · 8 languages · 65,536 token context · vLLM",
    "headers": ["Model", "Overall|mean", "LoCoMo", "LongMem|Eval", "Wikipedia|revisions", "Refreshes|skipped", "New facts|caught", "Dialogue|NLI", "SQuAD /|HotpotQA", "Decision|Index"],
    "rows": [
        ["Historical source model", "75.6", "93.0", "97.5", "79.5", "89.4", "71.4", "75.8", "61.8", "36.1"],
        ["StartLux-Decision 0.8B Instant", "74.5", "91.5", "100.0", "68.5", "45.0", "87.7", "83.0", "66.8", "53.8"],
        ["d3-lite", "73.4", "83.0", "100.0", "72.0", "47.2", "92.3", "88.0", "67.8", "36.9"],
        ["decider-0.8b (7 of 8 measured)", "66.6", "94.0", "97.5", "56.0", "78.3", "37.7", "51.7", "50.7", "—"],
    ],
}
RERANKER = {
    "title": "Historical reranker comparison",
    "subtitle": "Historical source reranker: 114M parameters · 8 languages · 8,192 token context · CPU or GPU",
    "headers": ["Model", "Overall|mean", "NanoBEIR", "BRIGHT", "MIRACL", "Multilingual|bank", "KnowMe|Bench", "MemBench", "ConvoMem", "Max input|tokens", "50 memories|CPU ms", "50 chunks|CPU ms"],
    "rows": [
        ["Historical source reranker", "56.0", "71.3", "15.1", "57.7", "51.5", "52.3", "77.1", "66.7", "8,192", "1,459.8", "21,252.8"],
        ["gte-reranker-modernbert-base", "51.3", "71.0", "11.2", "39.1", "41.6", "57.3", "72.8", "66.3", "8,192", "9,344.2", "133,384.4"],
        ["bge-reranker-base", "50.4", "61.4", "9.5", "51.1", "46.8", "50.0", "70.5", "63.6", "512", "7,870.9", "58,415.6"],
        ["mxbai-rerank-xsmall-v1", "48.1", "62.9", "11.5", "47.9", "42.7", "46.6", "64.0", "61.4", "512", "2,685", "40,870.1"],
        ["ms-marco-MiniLM-L12-v2", "43.3", "65.8", "8.5", "21.5", "26.7", "46.0", "72.3", "62.1", "512", "1,820.1", "17,951.9"],
        ["ms-marco-MiniLM-L6-v2", "44.1", "65.4", "12.1", "20.9", "26.1", "47.4", "74.6", "61.9", "512", "915.7", "9,036.6"],
    ],
}
EMBEDDINGS = {
    "title": "Historical embedding model comparison",
    "subtitle": "Historical source embedding model: 112M · 8,192 tokens · 384 / 256 / 128 / 64 dimensions · 8 languages · CPU/GPU, stock TEI · long inputs at each model's own limit",
    "headers": ["Model", "Overall|mean", "NanoBEIR", "MIRACL", "BEAM 1M", "LongEmbed,|needle, passkey", "LMEB", "Query latency|ms on CPU"],
    "rows": [
        ["Historical source embeddings", "56.8", "61.3", "52.0", "37.5", "75.1", "52.3", "16.5"],
        ["multilingual-e5-small", "50.3", "58.2", "53.8", "37.2", "34.5", "49.8", "26.3"],
        ["granite-embedding-97m-multilingual-r2", "54.6", "58.7", "51.6", "37.5", "68.1", "46.9", "75.4"],
        ["bge-small-en-v1.5", "40.9", "62.6", "19.6", "35.9", "23.9", "49.5", "26"],
        ["snowflake-arctic-embed-s", "40.1", "62.4", "22.0", "32.8", "32.5", "50.0", "26.7"],
        ["e5-small-v2", "42.3", "61.0", "19.3", "35.0", "33.8", "50.9", "26.3"],
        ["all-MiniLM-L6-v2", "34.7", "56.2", "10.7", "37.6", "21.6", "41.5", "14.1"],
    ],
}
CHECKPOINT = {
    "title": "Historical decision checkpoint results",
    "subtitle": "Historical source decision model · 11/27 compared with 11/03 · n/a means not reported",
    "headers": ["Benchmark / sample", "11/27", "Change", "11/03"],
    "rows": [
        ["System eval: all operations (68 cases)", "90.9", "+10.0", "80.9"],
        ["System eval: recall (23 cases)", "88.4", "+20.3", "68.1"],
        ["System eval: reflect (15 cases)", "100.0", "+4.5", "95.5"],
        ["System eval: consolidation (14 cases)", "86.9", "-1.2", "88.1"],
        ["System eval: mental model refresh (16 cases)", "89.6", "+10.4", "79.2"],
        ["Recall: LoCoMo (200 questions)", "95.0", "+2.0", "93.0"],
        ["Recall: LongMemEval (40 questions)", "100.0", "+2.5", "97.5"],
        ["Page refresh: Wikipedia (400 cases)", "96.2", "+29.0", "67.2"],
        ["Consolidation: Dialogue NLI (400 pairs)", "79.2", "+3.4", "75.8"],
        ["Reflect: SQuAD 2.0 / HotpotQA (400 questions)", "67.8", "+6.0", "61.8"],
        ["Decision Index (37 benchmarks)", "42.6", "+6.5", "36.1"],
        ["Reranking: NanoBEIR nDCG@10 (649 queries)", "0.659", "+0.059", "0.600"],
        ["Reranking: BRIGHT nDCG@10 (1,384 queries)", "0.184", "+0.042", "0.142"],
        ["Knowledge: ViDoRe V3 nDCG@10 (2,419 queries)", "0.665", "—", "n/a"],
        ["Knowledge: ATM-Bench Recall@10 (1,013 questions)", "0.896", "—", "n/a"],
        ["Knowledge: LegalBench-RAG Recall@5 (776 questions)", "0.858", "—", "n/a"],
        ["Knowledge: SupportBench (114 questions)", "85.1", "—", "n/a"],
    ],
}
NEMOTRON = {
    "title": "Historical embedding leaderboard",
    "subtitle": "Upstream screenshot · retrieval, speed and cost score · original speed score column was cropped",
    "headers": ["Model", "Total|score", "MRR", "R@1", "R@3", "R@5", "Visible time|s / recall"],
    "rows": [
        ["Nemotron 3.5 Embed 1B", "81.0", "0.852", "77.6%", "92.0%", "94.8%", "1.36"],
        ["all-MiniLM-L6-v2", "81.0", "0.850", "78.6%", "90.2%", "93.1%", "1.30"],
        ["BGE Small EN v1.5", "80.8", "0.850", "77.9%", "90.7%", "92.4%", "1.38"],
        ["BGE Base EN v1.5", "80.8", "0.849", "77.9%", "91.9%", "93.6%", "1.35"],
        ["BGE Large EN v1.5", "79.1", "0.831", "76.0%", "88.6%", "92.0%", "1.50"],
        ["text-embedding-3-small", "77.9", "0.850", "79.3%", "89.7%", "92.0%", "1.55"],
        ["embed-english-light-v3.0", "67.9", "0.790", "69.5%", "88.0%", "92.2%", "1.99"],
        ["embed-english-v3.0", "66.1", "0.764", "64.5%", "86.1%", "91.6%", "1.95"],
    ],
}
RETAIN = {
    "title": "Historical retain leaderboard",
    "subtitle": "Upstream screenshot · scores and prices at that time · quality, speed, cost and schema reliability",
    "headers": ["Model / provider", "Total|score", "LoCoMo|quality score", "Speed|score", "Latency s /|tokens/s", "Cost|score", "Input / output|USD per 1M", "Reliability|score", "Schema|tests"],
    "rows": [
        ["openai/gpt-oss-20b · Groq", "81.2", "83.9", "57.0", "7.5 / 2,434", "91.7", "$0.05 / $0.08", "100.0", "50 / 50"],
        ["gpt-4.1-nano · OpenAI", "79.7", "87.2", "54.0", "8.5 / 263", "81.6", "$0.07 / $0.30", "100.0", "50 / 50"],
        ["openai/gpt-oss-120b · Groq", "79.7", "84.7", "55.4", "8.1 / 1,604", "84.7", "$0.10 / $0.16", "100.0", "50 / 50"],
        ["gpt-4o-mini · OpenAI", "74.3", "81.0", "52.5", "9.0 / 183", "69.0", "$0.15 / $0.60", "100.0", "50 / 50"],
        ["llama-3.3-70b-versatile · Groq", "73.7", "85.5", "67.4", "4.8 / 306", "50.4", "$0.59 / $0.79", "84.0", "42 / 50"],
        ["gemini-2.5-flash-lite · Google", "73.3", "84.7", "38.7", "15.8 / 621", "76.9", "$0.10 / $0.40", "96.0", "48 / 50"],
        ["gpt-4.1-mini · OpenAI", "73.2", "86.4", "39.3", "15.4 / 229", "69.0", "$0.15 / $0.60", "100.0", "50 / 50"],
    ],
}


def draw(data: dict, dark: bool = False) -> str:
    headers, rows = data["headers"], data["rows"]
    width, left, right = 2400, 48, 48
    height = 360 + len(rows) * 76
    first = 680 if len(headers) <= 5 else 570
    cell = (width - left - right - first) / (len(headers) - 1)
    bg, fg, muted, grid = ("#0b1d2d", "#edf8ff", "#b2c9da", "#35546b") if dark else ("#f8fbfd", "#152b40", "#50687b", "#c9d8e1")
    band = "#14354c" if dark else "#e5f4f3"
    lines = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
             f'<title id="title">{escape(data["title"])}</title><desc id="desc">{escape(data["subtitle"])}. Historical upstream data, not a current project measurement.</desc>',
             f'<rect width="{width}" height="{height}" fill="{bg}"/>',
             f'<text x="48" y="58" font-family="system-ui,sans-serif" font-size="31" font-weight="700" fill="{fg}">MemoraNexus</text>',
             f'<text x="48" y="122" font-family="system-ui,sans-serif" font-size="46" font-weight="700" fill="{fg}">{escape(data["title"])}</text>',
             f'<text x="48" y="163" font-family="system-ui,sans-serif" font-size="25" fill="{muted}">{escape(data["subtitle"])}</text>']
    xcenters = [left + 18] + [left + first + cell * (j + .5) for j in range(len(headers) - 1)]
    for j, header in enumerate(headers):
        for k, part in enumerate(header.split("|")):
            anchor = "start" if j == 0 else "middle"
            lines.append(f'<text x="{xcenters[j]:.1f}" y="{220 + 32*k}" text-anchor="{anchor}" font-family="system-ui,sans-serif" font-size="23" font-weight="600" fill="{muted}">{escape(part)}</text>')
    for i, row in enumerate(rows):
        if len(row) != len(headers):
            raise ValueError(f"{data['title']}: wrong number of cells in {row[0]}")
        y = 315 + 76 * i
        if i % 2 == 0:
            lines.append(f'<rect x="{left}" y="{y-39}" width="{width-left-right}" height="72" fill="{band}" opacity=".6"/>')
        lines.append(f'<line x1="{left}" y1="{y+35}" x2="{width-right}" y2="{y+35}" stroke="{grid}"/>')
        for j, value in enumerate(row):
            anchor = "start" if j == 0 else "middle"
            size = 22 if j == 0 and len(value) > 36 else 25
            weight = "600" if j == 0 else "400"
            lines.append(f'<text x="{xcenters[j]:.1f}" y="{y+6}" text-anchor="{anchor}" font-family="system-ui,sans-serif" font-size="{size}" font-weight="{weight}" fill="{fg}">{escape(value)}</text>')
    lines.append(f'<text x="48" y="{height-22}" font-family="system-ui,sans-serif" font-size="22" fill="{muted}">Historical upstream results and prices; not a measurement or ranking of the current MemoraNexus project.</text>')
    lines.append('</svg>')
    return "\n".join(lines) + "\n"


ART = {
    BLOG + "memoranexus-models/decision-light-brand.svg": (DECISION, False),
    BLOG + "memoranexus-models/decision-dark-brand.svg": (DECISION, True),
    BLOG + "memoranexus-models/reranker-light-brand.svg": (RERANKER, False),
    BLOG + "memoranexus-models/reranker-dark-brand.svg": (RERANKER, True),
    BLOG + "memoranexus-models/embeddings-light-brand.svg": (EMBEDDINGS, False),
    BLOG + "memoranexus-models/embeddings-dark-brand.svg": (EMBEDDINGS, True),
    BLOG + "historical-decision-1127/results-light-brand.svg": (CHECKPOINT, False),
    BLOG + "historical-decision-1127/results-dark-brand.svg": (CHECKPOINT, True),
    BLOG + "nemotron-3-5-embed-leaderboard-brand.svg": (NEMOTRON, True),
    BLOG + "release-0414/leaderboard-brand.svg": (RETAIN, True),
    IMG + "leaderboard-brand.svg": (RETAIN, True),
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    stale = []
    for name, (data, dark) in ART.items():
        path = ROOT / name
        value = draw(data, dark)
        if args.check:
            if not path.is_file() or path.read_text() != value:
                stale.append(name)
        else:
            path.write_text(value)
    print(f"{len(ART)} historical model tables {'checked' if args.check else 'created'}.")
    if stale:
        print("Out of date:", *stale, sep="\n")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
