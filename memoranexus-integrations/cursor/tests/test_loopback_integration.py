"""Exercise both real hook clients against a disposable local fake API."""

import importlib
import io
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest


def _stdin(value):
    return io.TextIOWrapper(io.BytesIO(json.dumps(value).encode("utf-8")))


def test_recall_and_retain_do_not_send_previous_server_token(monkeypatch, tmp_path, capsys):
    requests = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            requests.append((self.path, self.headers.get("Authorization"), body))
            response = (
                {"results": [{"text": "fake project memory", "type": "world"}]}
                if self.path.endswith("/recall")
                else {"success": True}
            )
            data = json.dumps(response).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        config_dir = tmp_path / "fake-home" / ".memoranexus"
        config_dir.mkdir(mode=0o700)
        (config_dir / "cursor.json").write_text(
            json.dumps(
                {
                    "memoranexusApiUrl": "http://old.invalid",
                    "memoranexusApiToken": "old-test-secret",
                }
            )
        )
        monkeypatch.setenv("CURSOR_PLUGIN_ROOT", "/nonexistent")
        monkeypatch.setenv("MEMORANEXUS_API_URL", f"http://127.0.0.1:{server.server_port}")
        monkeypatch.setenv("MEMORANEXUS_RETAIN_EVERY_N_TURNS", "1")

        import session_start
        import retain

        importlib.reload(session_start)
        importlib.reload(retain)
        monkeypatch.setattr("sys.stdin", _stdin({"workspace_roots": [str(tmp_path)]}))
        session_start.main()
        recall_output = json.loads(capsys.readouterr().out)
        assert "fake project memory" in recall_output["additionalContext"]
        assert "fake project memory" in (tmp_path / ".cursor" / "rules" / "memoranexus-session.mdc").read_text()

        transcript = tmp_path / "transcript.jsonl"
        transcript.write_text(json.dumps({"role": "user", "content": "fake user message"}) + "\n")
        monkeypatch.setattr("sys.stdin", _stdin({"conversation_id": "fake", "transcript_path": str(transcript)}))
        retain.main()

        assert len(requests) == 2
        assert all(auth is None for _, auth, _ in requests)
        assert requests[0][0].endswith("/memories/recall")
        assert requests[1][0].endswith("/memories")
        assert "fake user message" in requests[1][2]["items"][0]["content"]

        monkeypatch.setenv("MEMORANEXUS_API_TOKEN", "new-test-secret")
        monkeypatch.setattr("sys.stdin", _stdin({"workspace_roots": [str(tmp_path)]}))
        session_start.main()
        assert requests[2][1] == "Bearer new-test-secret"
    finally:
        server.shutdown()
        thread.join(timeout=5)
        server.server_close()


def test_cross_origin_redirect_never_forwards_authorization():
    from lib.client import MemoraNexusClient

    observed = []

    class Target(BaseHTTPRequestHandler):
        def do_GET(self):
            observed.append(self.headers.get("Authorization"))
            self.send_response(200)
            self.end_headers()

        def log_message(self, *args):
            pass

    target = HTTPServer(("127.0.0.1", 0), Target)

    class Redirect(BaseHTTPRequestHandler):
        def do_POST(self):
            self.send_response(302)
            self.send_header("Location", f"http://127.0.0.1:{target.server_port}/different-service")
            self.end_headers()

        def log_message(self, *args):
            pass

    source = HTTPServer(("127.0.0.1", 0), Redirect)
    servers = (target, source)
    threads = [threading.Thread(target=server.serve_forever, daemon=True) for server in servers]
    for thread in threads:
        thread.start()
    try:
        client = MemoraNexusClient(f"http://127.0.0.1:{source.server_port}", "synthetic-secret")
        with pytest.raises(RuntimeError, match="HTTP 302"):
            client.recall("fake", "fake query")
        assert observed == []
    finally:
        for server in servers:
            server.shutdown()
        for thread in threads:
            thread.join(timeout=5)
        for server in servers:
            server.server_close()


def test_https_downgrade_is_refused_even_on_same_host():
    import urllib.error
    import urllib.request

    from lib.client import _SameOriginRedirectHandler

    request = urllib.request.Request("https://example.invalid/path", headers={"Authorization": "Bearer fake"})
    with pytest.raises(urllib.error.HTTPError):
        _SameOriginRedirectHandler().redirect_request(request, None, 302, "Found", {}, "http://example.invalid/path")
