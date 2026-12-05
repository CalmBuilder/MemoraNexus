#!/usr/bin/env python3
"""Reconstruct historical installation demos as labelled, non-runnable art."""
from __future__ import annotations

import argparse
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "memoranexus-docs/static/img/blog"
helpers = runpy.run_path(str(Path(__file__).with_name("redraw-archival-examples.py")))
frame, close, text = helpers["frame"], helpers["close"], helpers["text"]


def reembed() -> str:
    height = 810
    value = frame("Historical re-embedding example", "Reconstructed from an upstream demo · not a current terminal capture", height)
    value += text(600, 184, "Historical row counts and timings are examples, not measurements of this deployment.", 15, "#ffd997", 600, "middle")
    value += '<rect x="55" y="215" width="1090" height="470" rx="14" fill="#102d43" stroke="#345875"/>\n'
    lines = [
        "1. Load a local embedding model: 384 dimensions, CPU.",
        "2. Re-embed schema public: memory-unit batch A: 16,312 rows.",
        "3. Re-embed schema public: memory-unit batch B: 14 rows.",
        "4. Mental models: 0 rows.",
        "5. Build vector indexes for world facts and observations.",
        "6. Swap the new vectors: 16,326 rows in total.",
        "7. Restart every server using the new model, then finish the migration.",
    ]
    for i, line in enumerate(lines):
        value += text(88, 265 + i * 50, line, 18)
    value += text(88, 635, "Check current documentation, backups and compatibility before any real migration.", 16, "#ffd997", 600)
    return value + close(height, "Historical workflow illustration · no command is supplied for direct execution")


def coding_agents() -> str:
    height = 1050
    value = frame("Historical coding-agent installation", "Seven detected agents · reconstructed illustration, not a terminal capture", height)
    value += text(600, 184, "Historical example: 7 agents in 3.2 s · not a current measurement or verified installation.", 15, "#ffd997", 600, "middle")
    rows = [
        ("prime-agent", "Skill directory; extension registered in .prime/agent/settings.json"),
        ("claude-code", "Hooks and skill; MCP server registered at user scope"),
        ("codex", "Hooks in .codex/hooks.json; section in .codex/config.toml; skill in .agents/skills"),
        ("cursor-cli", "Hooks in .cursor/hooks.json; MCP in .cursor/mcp.json; skill in .cursor/skills"),
        ("copilot-cli", "Skill and hooks under .copilot; MCP in .copilot/mcp-config.json"),
        ("grok-build", "Skill in .grok/skills; hooks and MCP in .grok/config.toml"),
        ("dsh", "Skill in .agents/skills; plugin in .dsh/cordis.patch.yml for every profile"),
    ]
    for i, (name, detail) in enumerate(rows):
        y = 230 + i * 92
        value += f'<rect x="55" y="{y}" width="1090" height="74" rx="10" fill="#102d43" stroke="#345875"/>\n'
        value += text(80, y + 29, name, 18, "#65d4cb", 700)
        value += text(80, y + 55, detail, 15)
    value += text(55, 918, "MemoraNexus packages are not published; individual integrations require separate validation.", 16, "#ffd997", 600)
    return value + close(height, "Historical illustration · paths describe an upstream example, not an instruction to install")


def chatgpt_login() -> str:
    height = 700
    value = frame("Historical ChatGPT sign-in example", "Reconstructed illustration · not a live sign-in page", height)
    value += text(600, 188, "The third-party authentication flow has not been validated for this deployment.", 15, "#ffd997", 600, "middle")
    value += '<rect x="300" y="235" width="600" height="300" rx="18" fill="#102d43" stroke="#345875"/>\n'
    value += '<circle cx="600" cy="303" r="24" fill="#4cc79b"/>\n'
    value += text(600, 310, "✓", 25, "#09283b", 700, "middle")
    value += text(600, 365, "Sign-in received", 25, "#f4fbff", 700, "middle")
    value += text(600, 410, "The historical demo continued setup in the terminal.", 17, "#d8e9f7", 400, "middle")
    value += text(600, 443, "The browser tab could then be closed.", 17, "#d8e9f7", 400, "middle")
    return value + close(height, "Illustration only · not evidence of a successful login or a supported authentication provider")


def chat_sdk() -> str:
    height = 630
    value = frame("Historical Chat SDK integration", "Reconstructed illustration · third-party integration not verified", height)
    value += text(600, 185, "The @memoranexus/chat package is not currently published.", 16, "#ffd997", 600, "middle")
    for x, label, detail in ((65, "Chat SDK", "Message handler"), (445, "Memory adapter", "@memoranexus/chat"), (825, "Memory bank", "Recall and retain")):
        value += f'<rect x="{x}" y="240" width="310" height="180" rx="14" fill="#102d43" stroke="#345875"/>\n'
        value += text(x + 155, 303, label, 22, "#f4fbff", 700, "middle")
        value += text(x + 155, 347, detail, 16, "#65d4cb", 600, "middle")
    value += '<path d="M385 328 H435 M420 315 L435 328 L420 341 M765 328 H815 M800 315 L815 328 L800 341" fill="none" stroke="#65cfc8" stroke-width="4"/>\n'
    return value + close(height, "Historical source describes the upstream adapter · no install command is supplied")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    outputs = {
        OUT / "version-1-2-1-reembed-brand.svg": reembed(),
        OUT / "memoranexus-coding-agents-install-all-brand.svg": coding_agents(),
        OUT / "version-1-1-0-chatgpt-login-brand.svg": chatgpt_login(),
        OUT / "vercel-chat-brand.svg": chat_sdk(),
    }
    stale = []
    for path, content in outputs.items():
        if args.check:
            if not path.is_file() or path.read_text() != content:
                stale.append(str(path.relative_to(ROOT)))
        else:
            path.write_text(content)
    print(f"{len(outputs)} historical installation illustrations {'checked' if args.check else 'created'}.")
    if stale:
        print("Out of date:", *stale, sep="\n")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
