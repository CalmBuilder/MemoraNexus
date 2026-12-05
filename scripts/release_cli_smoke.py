#!/usr/bin/env python3
"""Exercise a native CLI against a temporary, local-only mock API."""

from __future__ import annotations

import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import subprocess
import threading
from urllib.parse import parse_qs, urlsplit


def run_smoke(binary: Path, version: str) -> None:
    binary = binary.resolve(strict=True)
    for option in ("--version", "--help"):
        result = subprocess.run([str(binary), option], check=True, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=20)
        if option == "--version" and result.stdout.strip() != f"memoranexus {version}":
            raise ValueError(f"Unexpected CLI version: {result.stdout!r}")
        if option == "--help" and "bank" not in result.stdout.lower():
            raise ValueError("CLI help does not list the bank command")

    requests: list[tuple[str, int, str]] = []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            request = urlsplit(self.path)
            query = parse_qs(request.query)
            offset = int(query.get("offset", ["0"])[0])
            requests.append((request.path, offset, self.headers.get("User-Agent", "")))
            if request.path != "/v1/default/banks" or offset not in (0, 1):
                self.send_error(404)
                return
            item = {
                "bank_id": ("release-smoke-first", "release-smoke-second")[offset],
                "disposition": {"skepticism": 3, "literalism": 3, "empathy": 3},
            }
            body = json.dumps({"banks": [item], "total": 2, "limit": 100, "offset": offset}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format: str, *args: object) -> None:
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            env = os.environ.copy()
            env["MEMORANEXUS_API_URL"] = f"http://127.0.0.1:{server.server_port}"
            env["NO_PROXY"] = env["no_proxy"] = "127.0.0.1,localhost"
            env.pop("MEMORANEXUS_PROFILE", None)
            env.pop("MEMORANEXUS_API_KEY", None)
            result = subprocess.run(
                [str(binary), "--output", "json", "bank", "list"],
                check=True, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=20, env=env,
            )
        finally:
            server.shutdown()
            thread.join(timeout=5)

    banks = json.loads(result.stdout)
    if [bank["bank_id"] for bank in banks] != ["release-smoke-first", "release-smoke-second"]:
        raise ValueError(f"Unexpected CLI bank listing: {banks!r}")
    expected = [("/v1/default/banks", offset, f"memoranexus-cli/{version}") for offset in (0, 1)]
    if requests != expected:
        raise ValueError(f"Unexpected CLI API requests: {requests!r}")
    print(f"Verified {binary.name}: --version, --help and two-page bank list against local mock API.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    run_smoke(args.binary, args.version)


if __name__ == "__main__":
    main()
