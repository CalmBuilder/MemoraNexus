#!/usr/bin/env python3
"""Redraw historical third-party examples as clearly labelled illustrations.

These are reconstructions of visible historical examples, not screenshots or
claims that third-party integrations work in the current deployment.
"""
from __future__ import annotations

import argparse
import html
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "memoranexus-docs/static/img/blog"
helpers = runpy.run_path(str(Path(__file__).with_name("redraw-archival-examples.py")))
frame, close, text = helpers["frame"], helpers["close"], helpers["text"]
render_cover = runpy.run_path(str(Path(__file__).with_name("redraw-social-covers.py")))["render"]


def entities() -> str:
    rows = [
        ("CAP-SEC-001", "Identity and Access Management", "B-C", "1", "IAM, Access Control"),
        ("CAP-INT-003", "Data Format Transformation", "B-C", "1", "Data Conversion, Format Xform"),
        ("CAP-INT-002", "Reliable Message Routing", "B-C", "1", "Message Routing, Async Routing"),
        ("CAP-INT-001", "Enterprise System Interoperability", "B-C", "1", "System Integration, Interop"),
        ("CAP-DAT-001", "Secure Document Storage", "B-C", "—", "Doc Storage, File Vault"),
        ("CAP-DOC-002", "Normalize Unstructured Content", "B-C", "1", "Content Normalization, Text Cleanup"),
        ("CAP-DOC-001", "Ingest and Classify Documentation", "B-C", "—", "Doc Ingestion, Document Classification"),
        ("EXT-SIE-001", "SIEM", "EXT", "1", "Security Monitor, SIEM"),
        ("EXT-MEM-001", "MemoraNexus", "EXT", "1", "MN"),
        ("EXT-IDP-001", "Identity Provider", "EXT", "1", "IDP, OAuth Server, SSO"),
        ("EXT-PAY-001", "Payment Provider", "EXT", "1", "Stripe, PayPal, Payment Gateway"),
        ("EXT-ERP-001", "Legacy ERP", "EXT", "1", "SAP, ERP"),
        ("EXT-TES-001", "Tesseract OCR", "EXT", "1", "Tesseract, OCR"),
        ("EXT-DOC-001", "Docling Service", "EXT", "1", "Docling"),
        ("SVC-AUD-001", "Audit Logger", "A-S", "1", "AL, Audit Log"),
        ("SVC-XFR-001", "Data Transformation Service", "A-S", "—", "DTS, Data Xform Service"),
        ("SVC-DOC-001", "Document Ingestion Service", "A-S", "—", "DIS, Doc Ingest Service"),
        ("SEC-LAY-001", "Security Layer", "A-C", "1", "SL, Auth Layer, SecLayer"),
        ("XFR-ENG-001", "Transform Engine", "A-C", "2", "TE, Transformer"),
        ("MSG-RTR-001", "Message Router", "A-C", "1", "MR, Router"),
        ("EIG-001", "Enterprise Integration Gateway", "A-C", "1", "EIG, Integration GW"),
        ("EXT-DAE-001", "Extract Daemon", "A-C", "1", "ED, Pipeline Driver"),
        ("FIL-STR-001", "File Store", "A-C", "1", "FS"),
    ]
    height = 1425
    value = frame("architxt entity namespace", "Historical third-party example · illustration, not a screenshot", height)
    value += text(60, 183, "Visible example rows from a historical 27-entity view; third-party integration is not verified.", 15, "#ffd997")
    cols = ((60, "ENTITY ID"), (235, "NAME"), (580, "TYPE"), (655, "DOCS"), (730, "ALIASES"))
    for x, label in cols:
        value += text(x, 224, label, 14, "#65d4cb", 700)
    for i, row in enumerate(rows):
        y = 251 + i * 46
        value += f'<rect x="50" y="{y - 25}" width="1100" height="44" rx="5" fill="{"#102d43" if i % 2 == 0 else "#123349"}"/>\n'
        for (x, _), field in zip(cols, row):
            value += text(x, y + 3, field, 14)
    value += text(60, 1351, "The memory-engine entity ID, name and alias were adapted for the new brand.", 14, "#b5d4e6")
    return value + close(height, "Historical data · row labels do not verify a current integration")


def comparison() -> str:
    height = 850
    value = frame("Comparing historical mental models", "architxt and a remote memory bank · illustration, not a screenshot", height)
    value += text(600, 182, "Historical example: 108 mental models · current integration not verified", 16, "#ffd997", 600, "middle")
    cards = ((55, "Only on architxt", "0"), (430, "On both", "108"), (805, "Only on bank", "0"))
    for x, title, number in cards:
        value += f'<rect x="{x}" y="220" width="340" height="405" rx="14" fill="#102d43" stroke="#345875"/>\n'
        value += text(x + 20, 258, title, 20, "#75d8d4", 700)
        value += text(x + 315, 258, number, 22, "#effcff", 700, "end")
    value += text(75, 301, "No local-only models shown.", 15)
    value += text(825, 301, "No bank-only models shown.", 15)
    labels = ["CAP-SEC-001 · identity and access", "CAP-INT-003 · data transformation", "CAP-INT-002 · message routing", "CAP-INT-001 · interoperability", "CAP-DAT-001 · document storage", "CAP-DOC-002 · normalize content", "CAP-DOC-001 · document ingestion", "EXT-SIE-001 · SIEM", "EXT-MEM-001 · memory engine", "EXT-IDP-001 · identity provider"]
    for i, label in enumerate(labels):
        value += text(450, 298 + i * 27, label, 14)
    value += text(55, 670, "Compared fields in the historical view", 17, "#65d4cb", 700)
    value += text(55, 705, "Name · query · tags · tokens · refresh mode · refresh after · exclude models", 15)
    value += text(55, 732, "Exclude models list · tag match · push/pull between architxt and the bank", 15)
    return value + close(height, "Model IDs are abbreviated; the memory-engine ID is adapted for the new brand")


def writenode() -> str:
    height = 760
    value = frame("Historical cross-site memory example", "writenode and a video page · illustration, not a screenshot", height)
    value += text(600, 186, "Historical third-party behavior; current integration is not verified.", 16, "#ffd997", 600, "middle")
    value += '<rect x="55" y="222" width="330" height="400" rx="14" fill="#102d43" stroke="#345875"/>\n'
    value += text(80, 267, "Page context", 20, "#65d4cb", 700)
    value += text(80, 308, "YouTube home page", 18)
    value += text(80, 345, "Example visible video:", 16, "#a9c8dd")
    value += text(80, 373, "Jon Bellion — GUILLOTINE", 16)
    value += text(80, 400, "(Live from Forest Hills)", 16)
    value += '<path d="M395 420 H445 M430 407 L445 420 L430 433" fill="none" stroke="#65cfc8" stroke-width="4"/>\n'
    for i, lines in enumerate((
        ("Referenced video", "Jon Bellion — WASH", "(Live from Forest Hills)"),
        ("Saved interest", "Interest in musician Jon Bellion;", "multiple saved links are referenced."),
        ("Browsing context", "The YouTube TV home page", "was accessed in the example."),
    )):
        y = 222 + i * 136
        value += f'<rect x="465" y="{y}" width="675" height="112" rx="12" fill="#102d43" stroke="#345875"/>\n'
        value += text(490, y + 32, lines[0], 17, "#65d4cb", 700)
        value += text(490, y + 62, lines[1], 16)
        value += text(490, y + 88, lines[2], 16)
    return value + close(height, "Historical sample text; this is not a live YouTube or writenode screenshot")


def inkling() -> str:
    value = render_cover({"lines": ["Inkling and", "Agent Memory"], "kind": "HISTORICAL UPSTREAM", "tag": "INTEGRATION NOT VERIFIED"}, 177)
    marker = '<g transform="translate(908 230)"'
    value = value[:value.index(marker)]
    value += '<rect x="760" y="215" width="370" height="190" rx="14" fill="#102d43" stroke="#65cfc8"/>\n'
    value += text(945, 255, "Inkling", 23, "#f4fbff", 700, "middle")
    value += text(945, 286, "Historical source attributed the model to", 14, "#d8e9f7", 400, "middle")
    value += text(945, 311, "Thinking Machines Lab", 15, "#d8e9f7", 600, "middle")
    value += text(945, 335, "and described open weights / Apache 2.0", 14, "#d8e9f7", 400, "middle")
    value += text(945, 373, "Structured, dated facts", 16, "#65d4cb", 600, "middle")
    return value + '</svg>\n'


def benchmark() -> str:
    height = 1100
    value = frame("Historical benchmark query example", "Agent Memory Benchmark · longmemeval / s / upstream RAG · illustration, not a screenshot", height)
    value += text(600, 183, "Upstream historical result; not a measurement of this MemoraNexus deployment.", 16, "#ffd997", 600, "middle")
    value += '<rect x="55" y="215" width="1090" height="145" rx="14" fill="#102d43" stroke="#345875"/>\n'
    value += text(80, 255, "94.6% · 473 / 500 correct", 24, "#80e0ba", 700)
    value += text(80, 289, "Answer model: gemini-3.1-pro-preview · Judge: gemini-2.5-flash-lite", 15)
    value += text(80, 320, "Ingest/doc: 2662.1 ms · Recall p50: 2694 ms · Context: 43,624 tokens", 15)
    value += '<rect x="55" y="385" width="1090" height="225" rx="14" fill="#102d43" stroke="#345875"/>\n'
    value += text(80, 422, "Query: What degree did I graduate with?", 19, "#f4fbff", 700)
    value += text(80, 457, "System answer: You graduated with a degree in Business Administration.", 16)
    value += text(80, 489, "Gold answer: Business Administration", 16)
    value += text(80, 522, "Judge verdict: Correct — the response directly answers the degree question.", 16, "#80e0ba")
    value += text(80, 555, "Example reasoning references a memory dated May 30, 2023.", 15)
    value += text(80, 585, "This query: recall 2560 ms · 42,513 tokens", 15, "#a9c8dd")
    value += text(55, 654, "QUESTION TYPE", 16, "#65d4cb", 700)
    rows = [("single-session-user", "70", "97.1%"), ("multi-session", "133", "91.0%"), ("single-session-preference", "30", "76.7%"), ("temporal-reasoning", "133", "97.0%"), ("knowledge-update", "78", "97.4%"), ("single-session-assistant", "56", "100.0%")]
    for i, (label, count, score) in enumerate(rows):
        y = 690 + i * 49
        value += f'<rect x="55" y="{y - 25}" width="1090" height="43" rx="5" fill="{"#102d43" if i % 2 == 0 else "#123349"}"/>\n'
        value += text(75, y + 2, label, 15) + text(800, y + 2, f"{count} questions", 15) + text(1105, y + 2, score, 15, "#80e0ba", 700, "end")
    return value + close(height, "Historical upstream benchmark example · values and models require independent verification")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    outputs = {
        OUT / "architxt-entities-brand.svg": entities(),
        OUT / "architxt-memoranexus-compare-brand.svg": comparison(),
        OUT / "writenode-cross-site-youtube-brand.svg": writenode(),
        OUT / "inkling-agent-memory-memoranexus-brand.svg": inkling(),
        OUT / "amb/explorer-2-brand.svg": benchmark(),
    }
    stale = []
    for path, content in outputs.items():
        if args.check:
            if not path.is_file() or path.read_text() != content:
                stale.append(str(path.relative_to(ROOT)))
        else:
            path.write_text(content)
    print(f"{len(outputs)} third-party archival illustrations {'checked' if args.check else 'created'}.")
    if stale:
        print("Out of date:", *stale, sep="\n")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
