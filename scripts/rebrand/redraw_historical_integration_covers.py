#!/usr/bin/env python3
"""Create historical integration covers using the existing MemoraNexus logo.

The 3-D logo PNG is embedded without altering its bytes. All other elements are
native SVG. The illustrations are editorial covers, not evidence that a third
party is connected. No external service or model is called.
"""
from __future__ import annotations

import argparse
import base64
from html import escape
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
LOGO = ROOT / 'assets/memoranexus-logo-3d.png'
DEFAULT_OUT = ROOT / 'memoranexus-docs/static/img/blog'

COVERS = {
    'adding-memory-to-codex-with-memoranexus': ('OpenAI Codex', 'Persistent memory for coding sessions', '#3067b6', 'CODE', 'Codex'),
    'agentcore-persistent-memory': ('AWS AgentCore', 'Multi-turn memory across agent sessions', '#7153aa', 'AGENT', 'AgentCore'),
    'agno-persistent-memory': ('Agno', 'Long-term memory for agent workflows', '#cf694d', 'AGENT', 'Agno'),
    'autogen-persistent-memory': ('AutoGen', 'Memory tools for multi-agent systems', '#626b85', 'AGENT', 'AutoGen'),
    'claude-code-telegram': ('Claude Code + Telegram', 'An agent conversation across channels', '#bf7350', 'CHAT', 'Claude + Telegram'),
    'cline-persistent-memory': ('Cline', 'Agent memory and lifecycle hooks', '#347e83', 'CODE', 'Cline'),
    'cursor-persistent-memory': ('Cursor', 'Memory in editor and command line', '#646b8a', 'CODE', 'Cursor'),
    'devin-desktop-persistent-memory': ('Devin Desktop', 'Desktop agent memory across tasks', '#486d9b', 'CODE', 'Devin Desktop'),
    'streamlit-chatbot-memory': ('Streamlit chatbot memory', 'Historical 80-line chatbot example', '#ba5b59', 'CHAT', 'Streamlit'),
    'vapi-persistent-memory': ('Vapi voice agent memory', 'A historical voice-call memory example', '#526f9c', 'VOICE', 'Vapi'),
    'vercel-ai-sdk-persistent-memory': ('Vercel AI SDK memory', 'A historical five-tool memory example', '#566c82', 'CODE', 'Vercel AI SDK'),
    'grok-bot-agent-memory': ('Grok Bot and shared memory', 'Historical example with Claude Code and Hermes', '#5968a2', 'AGENT', 'Grok Bot'),
    'knowledge-pages-coding-agents': ('Knowledge Pages for Claude Code', 'An agent writing and reading its own docs', '#bb7558', 'BOOK', 'Claude Code'),
    'bank-strategy-agent-memory': ('One bank or many?', 'A field guide to structuring agent memory', '#168b84', 'BANK', 'Memory banks'),
    'meta-muse-agent-memory': ('Meta Muse and memory', 'A historical entire-memory exploration', '#7660a7', 'AGENT', 'Meta Muse'),
    'hermes-memoranexus-open-stack': ('An open agent memory stack', 'Open model, agent and memory: self-hosted', '#22887c', 'STACK', 'Hermes Agent'),
    'hermes-desktop-memory-provider': ('Hermes Desktop memory', 'A historical one-click provider example', '#758279', 'AGENT', 'Hermes Desktop'),
    'templates-hub-memoranexus-050': ('Bank Templates Hub', 'Historical upstream 0.5.0 template hub', '#287fb1', 'BOOK', 'Templates Hub'),
}

SYMBOLS = {
    'CODE': '<path d="M1210 355 l-38 37 38 37 M1340 355 l38 37 -38 37 M1291 335 l-31 114" fill="none" stroke="currentColor" stroke-width="15" stroke-linecap="round" stroke-linejoin="round"/>',
    'AGENT': '<circle cx="1275" cy="392" r="31" fill="none" stroke="currentColor" stroke-width="13"/><circle cx="1200" cy="350" r="15" fill="currentColor"/><circle cx="1350" cy="350" r="15" fill="currentColor"/><circle cx="1200" cy="434" r="15" fill="currentColor"/><circle cx="1350" cy="434" r="15" fill="currentColor"/><path d="M1215 357 l32 18 M1335 357 l-32 18 M1215 427 l32 -18 M1335 427 l-32 -18" fill="none" stroke="currentColor" stroke-width="9"/>',
    'CHAT': '<rect x="1212" y="320" width="126" height="151" rx="22" fill="none" stroke="currentColor" stroke-width="12"/><path d="M1238 356 h76 M1238 384 h63 M1238 412 h48" fill="none" stroke="currentColor" stroke-width="9" stroke-linecap="round"/><circle cx="1275" cy="447" r="6" fill="currentColor"/>',
    'VOICE': '<path d="M1200 390 v-20 M1225 415 v-70 M1250 440 v-120 M1275 450 v-140 M1300 440 v-120 M1325 415 v-70 M1350 390 v-20" fill="none" stroke="currentColor" stroke-width="12" stroke-linecap="round"/>',
    'BOOK': '<path d="M1208 330 h51 q16 0 16 16 v110 q0 -16 -16 -16 h-51 z M1342 330 h-51 q-16 0 -16 16 v110 q0 -16 16 -16 h51 z" fill="none" stroke="currentColor" stroke-width="10" stroke-linejoin="round"/><path d="M1228 355 h28 M1228 380 h28 M1294 355 h28 M1294 380 h28" stroke="currentColor" stroke-width="7" stroke-linecap="round"/>',
    'BANK': '<ellipse cx="1275" cy="340" rx="72" ry="23" fill="none" stroke="currentColor" stroke-width="10"/><path d="M1203 340 v85 c0 13 32 23 72 23 s72 -10 72 -23 v-85 M1203 383 c0 13 32 23 72 23 s72 -10 72 -23" fill="none" stroke="currentColor" stroke-width="10"/>',
    'STACK': '<path d="M1275 315 l80 40 -80 40 -80 -40 z M1195 385 l80 40 80 -40 M1195 416 l80 40 80 -40" fill="none" stroke="currentColor" stroke-width="10" stroke-linejoin="round" stroke-linecap="round"/>',
}


def cover(key: str, topic: str, subtitle: str, color: str, symbol: str, card_label: str, logo_uri: str) -> str:
    title = f'Historical integration illustration: {topic}'
    boundaries = {
        'bank-strategy-agent-memory': 'Historical guidance · Bank selection does not replace authorization',
        'templates-hub-memoranexus-050': 'Historical upstream hub · Current availability unverified',
    }
    boundary = boundaries.get(key, 'Historical illustration · Third-party integration unverified')
    qualification = (f'{boundary}. ' if key in boundaries else
                     'Third-party integration has not been verified in this project. ')
    desc = (f'Editorial cover for the historical upstream article about {topic}. '
            f'{subtitle}. {qualification}'
            'The MemoraNexus logo is the existing project asset; this is not a product screenshot.')
    title, desc, topic, subtitle, card_label, boundary = map(escape, (title, desc, topic, subtitle, card_label, boundary))
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" viewBox="0 0 1600 900" role="img" aria-labelledby="cover-title cover-description">
  <title id="cover-title">{title}</title>
  <desc id="cover-description">{desc}</desc>
  <defs>
    <linearGradient id="background" x1="0" x2="1" y1="0" y2="1"><stop stop-color="#ffffff"/><stop offset="1" stop-color="#e7f4f4"/></linearGradient>
    <linearGradient id="ribbon" x1="0" x2="1"><stop stop-color="#008e89"/><stop offset="1" stop-color="{color}"/></linearGradient>
  </defs>
  <rect width="1600" height="900" fill="url(#background)"/>
  <path d="M0 810 C270 665 435 898 740 748 S1260 662 1600 780 V900 H0Z" fill="#dcefee"/>
  <path d="M-60 710 C260 550 415 778 725 632 S1260 550 1660 668" fill="none" stroke="#c8e5e3" stroke-width="3"/>
  <circle cx="1410" cy="105" r="245" fill="{color}" opacity="0.055"/>
  <image x="65" y="48" width="900" height="300" preserveAspectRatio="xMidYMid meet" href="{logo_uri}"/>
  <rect x="76" y="380" width="10" height="215" rx="5" fill="url(#ribbon)"/>
  <text x="109" y="418" fill="#55707a" font-family="Arial, sans-serif" font-size="24" font-weight="700" letter-spacing="2">HISTORICAL UPSTREAM MATERIAL</text>
  <text x="108" y="495" fill="#102c42" font-family="Arial, sans-serif" font-size="54" font-weight="700">{topic}</text>
  <text x="109" y="553" fill="#3e6070" font-family="Arial, sans-serif" font-size="29">{subtitle}</text>
  <rect x="1062" y="264" width="426" height="316" rx="36" fill="#ffffff" stroke="#d1e3e3" stroke-width="3"/>
  <g color="{color}">{SYMBOLS[symbol]}</g>
  <text x="1275" y="526" text-anchor="middle" fill="#334d5d" font-family="Arial, sans-serif" font-size="23" font-weight="700">{card_label}</text>
  <rect x="76" y="682" width="1140" height="57" rx="28" fill="#e2f1ef"/>
  <text x="103" y="718" fill="#08766f" font-family="Arial, sans-serif" font-size="23" font-weight="700">{boundary}</text>
  <text x="79" y="790" fill="#56717b" font-family="Arial, sans-serif" font-size="21">Editorial cover only; not a screenshot or a current service announcement.</text>
</svg>
'''


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, default=DEFAULT_OUT)
    parser.add_argument('--only', nargs='+', choices=COVERS)
    parser.add_argument('--png-dir', type=Path, help='Optional social-preview PNG output directory')
    parser.add_argument('--chromium', type=Path, help='Local Chromium executable required with --png-dir')
    args = parser.parse_args()
    if args.png_dir and (not args.chromium or not args.chromium.is_file()):
        parser.error('--png-dir requires a local Chromium executable via --chromium')
    args.output_dir.mkdir(parents=True, exist_ok=True)
    if args.png_dir:
        args.png_dir.mkdir(parents=True, exist_ok=True)
    logo_uri = 'data:image/png;base64,' + base64.b64encode(LOGO.read_bytes()).decode('ascii')
    for key in args.only or COVERS:
        svg = (args.output_dir / f'{key}-brand.svg').resolve()
        svg.write_text(cover(key, *COVERS[key], logo_uri))
        if args.png_dir:
            png = (args.png_dir / f'{key}-brand.png').resolve()
            with tempfile.TemporaryDirectory(prefix='mn-cover-browser-') as profile:
                subprocess.run([
                    str(args.chromium.resolve()), '--headless', '--no-sandbox', '--disable-gpu',
                    '--disable-background-networking', '--disable-sync', '--hide-scrollbars',
                    '--force-device-scale-factor=1', '--window-size=1600,900',
                    f'--user-data-dir={profile}', f'--screenshot={png}', svg.as_uri(),
                ], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        print(f'Rendered historical cover: {key}')


if __name__ == '__main__':
    main()
