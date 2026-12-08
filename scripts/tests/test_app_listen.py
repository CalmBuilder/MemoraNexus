#!/usr/bin/env python3
"""Isolated app.sh network tests; no Docker, database or model calls."""

import os
from pathlib import Path
import re
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from urllib.request import ProxyHandler, build_opener


REPOSITORY = Path(__file__).resolve().parents[2]
OPENER = build_opener(ProxyHandler({}))


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def host_address() -> str | None:
    # Connecting a UDP socket selects the outgoing interface without sending a
    # datagram; it lets the wildcard-listener test exercise a non-loopback IP.
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        try:
            sock.connect(("192.0.2.1", 9))
            address = sock.getsockname()[0]
            return None if address.startswith("127.") else address
        except OSError:
            return None


class AppListenTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="memoranexus-app-listen-")
        self.root = Path(self.temp.name)
        shutil.copy2(REPOSITORY / "app.sh", self.root / "app.sh")
        for name in ("uv.lock", "pyproject.toml", ".python-version", "package-lock.json", "package.json"):
            (self.root / name).write_text("{}\n")
        for name in ("memoranexus-core", "memoranexus-console", "memoranexus-clients/typescript"):
            (self.root / name).mkdir(parents=True)
        (self.root / "memoranexus-core/pyproject.toml").write_text("")
        for name in ("memoranexus-console/package.json", "memoranexus-clients/typescript/package.json"):
            (self.root / name).write_text("{}\n")
        (self.root / ".venv/bin").mkdir(parents=True)
        (self.root / ".venv/bin/python").symlink_to("/bin/true")
        (self.root / "node_modules/.bin").mkdir(parents=True)
        (self.root / "memoranexus-console/public").mkdir()
        self._executable(
            "node_modules/.bin/next",
            f"""#!{sys.executable}
import os, pathlib, sys
if os.environ.get('MEMORANEXUS_TEST_FAIL_BUILD') == '1':
    sys.exit(23)
assert sys.argv[1:] == ['build']
assert os.environ['NODE_ENV'] == 'production'
dist = pathlib.Path(os.environ['MEMORANEXUS_CONSOLE_DIST_DIR'])
server = dist / 'standalone/memoranexus-console'
(server / dist).mkdir(parents=True, exist_ok=True)
(server / dist / 'BUILD_ID').write_text('test')
(server / 'server.js').write_text('// fake server')
(dist / 'standalone/node_modules').mkdir(parents=True, exist_ok=True)
(dist / 'static').mkdir(parents=True, exist_ok=True)
(dist / 'static/main.js').write_text('// test asset')
""",
        )
        (self.root / "node_modules/memoranexus-sdk").mkdir()
        self.bin = self.root / "test-bin"
        self.bin.mkdir()
        self._executable("test-bin/uv", "#!/bin/sh\nexit 0\n")
        self._executable(
            ".venv/bin/memoranexus-api",
            f"""#!{sys.executable}
import http.server, os, pathlib, sys
marker = pathlib.Path('.memoranexus/test-api-launch-failed')
if os.environ.get('MEMORANEXUS_TEST_FAIL_API_LAUNCH_ONCE') == '1' and not marker.exists():
    marker.write_text('failed')
    snapshots = list(pathlib.Path('.memoranexus').glob('api-rollback.*/environment'))
    if len(snapshots) == 1:
        path = snapshots[0]
        pathlib.Path('.memoranexus/test-api-rollback-mode.txt').write_text(
            f'{{path.parent.stat().st_mode & 0o777:o}} {{path.stat().st_mode & 0o777:o}}'
        )
    sys.exit(42)
dependency_marker = os.environ.get('MEMORANEXUS_TEST_REQUIRED_LOCAL_MARKER')
if dependency_marker and not pathlib.Path(dependency_marker).exists():
    sys.exit(43)
host = sys.argv[sys.argv.index('--host') + 1]
port = int(sys.argv[sys.argv.index('--port') + 1])
pathlib.Path('.memoranexus/api-host.txt').write_text(host)
class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'ok')
    def log_message(self, *args):
        pass
http.server.HTTPServer((host, port), Handler).serve_forever()
""",
        )
        self._executable(
            "test-bin/npm",
            "#!/bin/sh\nexit 0\n",
        )
        self._executable(
            "test-bin/mv",
            """#!/bin/bash
if [[ "${MEMORANEXUS_TEST_FAIL_ACTIVATE:-}" == 1 && "$*" == *console-release.tmp.* ]]; then
    exit 1
fi
exec /bin/mv "$@"
""",
        )
        self._executable(
            "test-bin/rm",
            """#!/bin/bash
if [[ "${MEMORANEXUS_TEST_FAIL_REMOVE_PREVIOUS:-}" == 1 && "$*" == *console-release.previous ]]; then
    exit 1
fi
exec /bin/rm "$@"
""",
        )
        self._executable(
            "test-bin/node",
            f"""#!{sys.executable}
import http.server, os, pathlib, sys
marker = pathlib.Path('.memoranexus/test-launch-failed')
if (os.environ.get('MEMORANEXUS_TEST_FAIL_LAUNCH_ONCE') == '1'
        and os.environ.get('MEMORANEXUS_CONSOLE_MODE') == 'production'
        and not marker.exists()):
    marker.write_text('failed')
    sys.exit(42)
host = os.environ['HOSTNAME']
port = int(os.environ['PORT'])
pathlib.Path('.memoranexus/console-host.txt').write_text(host)
pathlib.Path('.memoranexus/dataplane-url.txt').write_text(os.environ['MEMORANEXUS_CP_DATAPLANE_API_URL'])
pathlib.Path('.memoranexus/console-node-options.txt').write_text(os.environ.get('NODE_OPTIONS', ''))
pathlib.Path('.memoranexus/console-node-mode.txt').write_text(os.environ.get('NODE_ENV', ''))
pathlib.Path('.memoranexus/console-script.txt').write_text(sys.argv[1])
base_file = pathlib.Path(sys.argv[1]).parent / '.memoranexus-base-path'
base_path = base_file.read_text().strip() if base_file.is_file() else os.environ.get('NEXT_PUBLIC_BASE_PATH', '')
class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if base_path and self.path == base_path + '/':
            self.send_response(308)
            self.send_header('Location', base_path)
            self.end_headers()
            return
        if base_path and not self.path.startswith(base_path + '/'):
            self.send_response(404)
            self.end_headers()
            return
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'ok')
    def log_message(self, *args):
        pass
http.server.HTTPServer((host, port), Handler).serve_forever()
""",
        )
        self.env = os.environ.copy()
        for key in list(self.env):
            if key.startswith("MEMORANEXUS_") or key.lower() in {
                "http_proxy", "https_proxy", "all_proxy", "no_proxy"
            }:
                self.env.pop(key)
        self.env["PATH"] = str(self.bin) + os.pathsep + self.env["PATH"]
        self.api_port, self.console_port = free_port(), free_port()

    def _executable(self, path: str, content: str):
        file = self.root / path
        file.write_text(content)
        file.chmod(0o755)

    def _configure(self, api_host: str | None = None, console_host: str | None = None):
        lines = [
            f"MEMORANEXUS_API_PORT={self.api_port}",
            f"MEMORANEXUS_CONSOLE_PORT={self.console_port}",
            "MEMORANEXUS_API_DATABASE_URL=postgresql://unused/unused",
            "MEMORANEXUS_API_LLM_PROVIDER=none",
            "MEMORANEXUS_API_RERANKER_PROVIDER=rrf",
        ]
        if api_host is not None:
            lines.append(f"MEMORANEXUS_API_HOST={api_host}")
        if console_host is not None:
            lines.append(f"MEMORANEXUS_CP_HOSTNAME={console_host}")
        (self.root / ".env.memoranexus").write_text("\n".join(lines) + "\n")

    def _app(self, *args, timeout=20):
        return subprocess.run(
            ["bash", "app.sh", *args],
            cwd=self.root,
            env=self.env,
            text=True,
            capture_output=True,
            timeout=timeout,
        )

    def tearDown(self):
        if any((self.root / ".memoranexus" / f"{name}.pid").exists() for name in ("api", "console")):
            self._app("stop")
        self.temp.cleanup()

    def test_help_is_english_and_succeeds(self):
        result = self._app("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("Usage:", result.stdout)
        self.assertIsNone(re.search(r"[\u4e00-\u9fff]", result.stdout))

    def test_new_configuration_comments_are_english(self):
        script = (self.root / "app.sh").read_text()
        functions = script.rsplit('\ncase "${1:-}" in\n', 1)[0]
        self.assertNotEqual(functions, script)
        (self.root / "app-functions.sh").write_text(functions + "\n")
        result = subprocess.run(
            ["bash", "-c", "source ./app-functions.sh; create_config"],
            cwd=self.root,
            env=self.env,
            text=True,
            capture_output=True,
            timeout=5,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        comments = [
            line for line in (self.root / ".env.memoranexus").read_text().splitlines()
            if line.lstrip().startswith("#")
        ]
        self.assertTrue(comments)
        self.assertTrue(all(not re.search(r"[\u4e00-\u9fff]", line) for line in comments))
        self.assertIn(
            "MEMORANEXUS_API_KB_EMBEDDINGS_PROVIDER=text",
            (self.root / ".env.memoranexus").read_text().splitlines(),
        )

    def test_defaults_listen_on_all_interfaces_and_remain_ready(self):
        self._configure()
        result = self._app("start")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual((self.root / ".memoranexus/api-host.txt").read_text(), "0.0.0.0")
        self.assertEqual((self.root / ".memoranexus/console-host.txt").read_text(), "0.0.0.0")
        self.assertEqual((self.root / ".memoranexus/console-node-mode.txt").read_text(), "production")
        self.assertEqual(
            (self.root / ".memoranexus/console-script.txt").read_text(),
            str(self.root / ".memoranexus/console-release/server.js"),
        )
        self.assertEqual(
            (self.root / ".memoranexus/dataplane-url.txt").read_text(),
            f"http://127.0.0.1:{self.api_port}",
        )
        status = self._app("status")
        self.assertEqual(status.returncode, 0)
        self.assertIn("api: running (ready)", status.stdout)
        self.assertIn("console: running (ready)", status.stdout)
        address = host_address()
        if address:
            for port in (self.api_port, self.console_port):
                with OPENER.open(f"http://{address}:{port}/", timeout=2) as response:
                    self.assertEqual(response.status, 200)
        self.assertEqual(self._app("stop").returncode, 0)
        restarted = self._app("start")
        self.assertEqual(restarted.returncode, 0, restarted.stdout + restarted.stderr)

    def test_explicit_bind_address_is_used_for_health_and_api_proxy(self):
        # Linux loopback aliases exercise a concrete address distinct from
        # 127.0.0.1 without exposing the test to the network.
        self._configure("127.0.0.2", "127.0.0.1")
        result = self._app("start")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual((self.root / ".memoranexus/api-host.txt").read_text(), "127.0.0.2")
        self.assertEqual((self.root / ".memoranexus/console-host.txt").read_text(), "localhost")
        self.assertIn(
            "--dns-result-order=ipv4first",
            (self.root / ".memoranexus/console-node-options.txt").read_text(),
        )
        self.assertEqual(
            (self.root / ".memoranexus/dataplane-url.txt").read_text(),
            f"http://127.0.0.2:{self.api_port}",
        )
        self.assertEqual(self._app("status").returncode, 0)

    def test_production_console_supports_a_base_path(self):
        self._configure()
        self.env["NEXT_PUBLIC_BASE_PATH"] = "/memoranexus"
        result = self._app("start")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(f":{self.console_port}/memoranexus", result.stdout)
        self.assertEqual(self._app("status").returncode, 0)
        with OPENER.open(f"http://127.0.0.1:{self.console_port}/memoranexus/dashboard", timeout=2) as response:
            self.assertEqual(response.status, 200)

    def test_failed_production_build_keeps_existing_services_running(self):
        self._configure()
        (self.root / ".memoranexus").mkdir()
        process_env = self.env | {
            "MEMORANEXUS_APP_ROOT": str(self.root),
            "HOSTNAME": "127.0.0.1",
            "PORT": str(self.console_port),
            "MEMORANEXUS_CP_DATAPLANE_API_URL": f"http://127.0.0.1:{self.api_port}",
            "NODE_ENV": "development",
        }
        processes = [
            subprocess.Popen(
                [str(self.root / ".venv/bin/memoranexus-api"), "--host", "127.0.0.1", "--port", str(self.api_port)],
                cwd=self.root, env=process_env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True,
            ),
            subprocess.Popen(
                [str(self.bin / "node"), "memoranexus-console/legacy-dev-server.js"],
                cwd=self.root, env=process_env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True,
            ),
        ]
        for name, process in zip(("api", "console"), processes):
            (self.root / ".memoranexus" / f"{name}.pid").write_text(f"{process.pid}\n")
            self.addCleanup(process.wait, timeout=5)
        for port in (self.api_port, self.console_port):
            for _ in range(50):
                try:
                    with OPENER.open(f"http://127.0.0.1:{port}/", timeout=1):
                        break
                except OSError:
                    time.sleep(0.1)
            else:
                self.fail(f"test server did not start on {port}")

        self.env["MEMORANEXUS_TEST_FAIL_BUILD"] = "1"
        result = self._app("start")
        self.assertNotEqual(result.returncode, 0)
        for process, port in zip(processes, (self.api_port, self.console_port)):
            self.assertIsNone(process.poll())
            with OPENER.open(f"http://127.0.0.1:{port}/", timeout=2) as response:
                self.assertEqual(response.status, 200)

    def test_restart_build_failure_keeps_previous_services_running(self):
        self._configure()
        first = self._app("start")
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        before = {
            name: (self.root / ".memoranexus" / f"{name}.pid").read_text()
            for name in ("api", "console")
        }
        self.env["MEMORANEXUS_TEST_FAIL_BUILD"] = "1"
        failed = self._app("restart")
        self.assertNotEqual(failed.returncode, 0)
        for name in ("api", "console"):
            self.assertEqual((self.root / ".memoranexus" / f"{name}.pid").read_text(), before[name])
        self.assertEqual(self._app("status").returncode, 0)

    def test_restart_all_api_failure_restores_old_api_and_keeps_console(self):
        self._configure("127.0.0.1", "127.0.0.1")
        started = self._app("start")
        self.assertEqual(started.returncode, 0, started.stdout + started.stderr)
        state = self.root / ".memoranexus"
        console_before = (state / "console.pid").read_text()
        old_api_port, old_console_port = self.api_port, self.console_port
        self.api_port, self.console_port = free_port(), free_port()
        self._configure("127.0.0.1", "127.0.0.1")
        self.env["MEMORANEXUS_TEST_FAIL_API_LAUNCH_ONCE"] = "1"
        try:
            result = self._app("restart", timeout=30)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Restoring the previous API", result.stdout)
            self.assertEqual((state / "console.pid").read_text(), console_before)
            for port in (old_api_port, old_console_port):
                with OPENER.open(f"http://127.0.0.1:{port}/", timeout=2) as response:
                    self.assertEqual(response.status, 200)
            self.assertEqual(list(state.glob("api-rollback.*")), [])
            self.assertEqual(list(state.glob("console-release.tmp.*")), [])
        finally:
            self.api_port, self.console_port = old_api_port, old_console_port
            self._configure("127.0.0.1", "127.0.0.1")
            self.env.pop("MEMORANEXUS_TEST_FAIL_API_LAUNCH_ONCE", None)

    def test_restart_all_console_failure_restores_old_api_and_proxy(self):
        self._configure("127.0.0.1", "127.0.0.1")
        started = self._app("start")
        self.assertEqual(started.returncode, 0, started.stdout + started.stderr)
        state = self.root / ".memoranexus"
        old_api_port, old_console_port = self.api_port, self.console_port
        self.api_port, self.console_port = free_port(), free_port()
        self._configure("127.0.0.1", "127.0.0.1")
        self.env["MEMORANEXUS_TEST_FAIL_LAUNCH_ONCE"] = "1"
        try:
            result = self._app("restart", timeout=30)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Restoring the previous API", result.stdout)
            self.assertIn("Restoring the previous production console", result.stdout)
            self.assertEqual((state / "dataplane-url.txt").read_text(), f"http://127.0.0.1:{old_api_port}")
            for port in (old_api_port, old_console_port):
                with OPENER.open(f"http://127.0.0.1:{port}/", timeout=2) as response:
                    self.assertEqual(response.status, 200)
            self.assertEqual(list(state.glob("api-rollback.*")), [])
        finally:
            self.api_port, self.console_port = old_api_port, old_console_port
            self._configure("127.0.0.1", "127.0.0.1")
            self.env.pop("MEMORANEXUS_TEST_FAIL_LAUNCH_ONCE", None)

    def test_restart_all_keeps_managed_database_running(self):
        self._configure()
        started = self._app("start")
        self.assertEqual(started.returncode, 0, started.stdout + started.stderr)
        state = self.root / ".memoranexus"
        before = {name: (state / f"{name}.pid").read_text() for name in ("api", "console")}
        self._executable(
            "test-bin/docker",
            """#!/bin/sh
case "$1" in
  ps) echo fake-postgres ;;
  inspect)
    case "$3" in
      *com.docker.compose.project.working_dir*) printf '%s\\n' "$MEMORANEXUS_TEST_COMPOSE_DIR" ;;
      *) echo 'running healthy' ;;
    esac ;;
  compose)
    printf '%s\\n' "$*" >> "$MEMORANEXUS_TEST_DOCKER_CALLS"
    case "$*" in *" ps -q "*) echo fake-postgres ;; esac ;;
  *) exit 91 ;;
esac
""",
        )
        self.env["MEMORANEXUS_TEST_COMPOSE_DIR"] = str(self.root / "docker")
        self.env["MEMORANEXUS_TEST_DOCKER_CALLS"] = str(state / "docker-calls")
        (self.root / ".env.memoranexus").write_text(
            f"MEMORANEXUS_API_PORT={self.api_port}\n"
            f"MEMORANEXUS_CONSOLE_PORT={self.console_port}\n"
            "MEMORANEXUS_DB_USER=test\nMEMORANEXUS_DB_PASSWORD=test\nMEMORANEXUS_DB_NAME=test\n"
        )
        try:
            result = self._app("restart", timeout=30)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("database was left running", result.stdout)
            calls = (state / "docker-calls").read_text().splitlines()
            self.assertEqual(len(calls), 1)
            self.assertIn(" ps -q --status running postgres", calls[0])
            for name in before:
                self.assertNotEqual((state / f"{name}.pid").read_text(), before[name])
        finally:
            self._configure()

    def test_restart_api_does_not_touch_console_or_database(self):
        self._configure()
        started = self._app("start")
        self.assertEqual(started.returncode, 0, started.stdout + started.stderr)
        state = self.root / ".memoranexus"
        api_before = (state / "api.pid").read_text()
        console_before = (state / "console.pid").read_text()
        self._executable(
            "test-bin/docker",
            "#!/bin/sh\nprintf '%s\\n' \"$*\" >> \"$MEMORANEXUS_TEST_DOCKER_CALLS\"\nexit 91\n",
        )
        self.env["MEMORANEXUS_TEST_DOCKER_CALLS"] = str(state / "docker-calls")
        self.env["MEMORANEXUS_TEST_FAIL_BUILD"] = "1"
        (self.root / ".env.memoranexus").write_text(
            f"MEMORANEXUS_API_PORT={self.api_port}\n"
            f"MEMORANEXUS_CONSOLE_PORT={self.console_port}\n"
            "MEMORANEXUS_DB_USER=test\n"
            "MEMORANEXUS_DB_PASSWORD=test\n"
            "MEMORANEXUS_DB_NAME=test\n"
        )
        try:
            result = self._app("restart", "api")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertNotEqual((state / "api.pid").read_text(), api_before)
            self.assertEqual((state / "console.pid").read_text(), console_before)
            self.assertFalse((state / "docker-calls").exists())
            self.assertEqual(list(state.glob("api-rollback.*")), [])
            with OPENER.open(f"http://127.0.0.1:{self.console_port}/", timeout=2) as response:
                self.assertEqual(response.status, 200)
        finally:
            self._configure()
            self.env.pop("MEMORANEXUS_TEST_FAIL_BUILD", None)

    def test_restart_api_with_occupied_new_port_keeps_old_api(self):
        self._configure("127.0.0.1", "127.0.0.1")
        started = self._app("start")
        self.assertEqual(started.returncode, 0, started.stdout + started.stderr)
        state = self.root / ".memoranexus"
        api_before = (state / "api.pid").read_text()
        old_api_port = self.api_port
        with socket.socket() as occupied:
            occupied.bind(("127.0.0.1", 0))
            occupied.listen()
            self.api_port = occupied.getsockname()[1]
            self._configure("127.0.0.1", "127.0.0.1")
            try:
                result = self._app("restart", "api")
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Cannot listen", result.stderr)
                self.assertEqual((state / "api.pid").read_text(), api_before)
                with OPENER.open(f"http://127.0.0.1:{old_api_port}/", timeout=2) as response:
                    self.assertEqual(response.status, 200)
            finally:
                self.api_port = old_api_port
                self._configure("127.0.0.1", "127.0.0.1")

    def test_restart_api_with_missing_local_ml_keeps_running_services(self):
        self._configure()
        started = self._app("start")
        self.assertEqual(started.returncode, 0, started.stdout + started.stderr)
        state = self.root / ".memoranexus"
        before = {name: (state / f"{name}.pid").read_text() for name in ("api", "console")}
        with (self.root / ".env.memoranexus").open("a") as config:
            config.write("MEMORANEXUS_API_EMBEDDINGS_PROVIDER=onnx\nMEMORANEXUS_API_KB_EMBEDDINGS_PROVIDER=local\n")
        (self.root / ".venv/bin/python").unlink()
        self._executable(
            ".venv/bin/python",
            "#!/bin/sh\ncase \"$*\" in *'import torch'*) exit 1 ;; *) exit 0 ;; esac\n",
        )
        result = self._app("restart", "api")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("requires compatible torch and sentence-transformers", result.stderr)
        for name in before:
            self.assertEqual((state / f"{name}.pid").read_text(), before[name])
        self.assertEqual(list(state.glob("api-rollback.*")), [])

    def test_split_embedding_providers_check_local_ml_before_restart(self):
        self._configure()
        started = self._app("start")
        self.assertEqual(started.returncode, 0, started.stdout + started.stderr)
        state = self.root / ".memoranexus"
        api_before = (state / "api.pid").read_text()
        (self.root / ".venv/bin/python").unlink()
        self._executable(
            ".venv/bin/python",
            "#!/bin/sh\ncase \"$*\" in *'import torch'*) exit 1 ;; *) exit 0 ;; esac\n",
        )
        for variable in (
            "MEMORANEXUS_API_QUERY_EMBEDDINGS_PROVIDER",
            "MEMORANEXUS_API_PASSAGE_EMBEDDINGS_PROVIDER",
            "MEMORANEXUS_API_KB_TEXT_EMBEDDINGS_PROVIDER",
        ):
            with self.subTest(variable=variable):
                self._configure()
                with (self.root / ".env.memoranexus").open("a") as config:
                    config.write("MEMORANEXUS_API_EMBEDDINGS_PROVIDER=onnx\nMEMORANEXUS_API_KB_EMBEDDINGS_PROVIDER=text\n")
                    config.write(f"{variable}=local\n")
                result = self._app("restart", "api")
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("requires compatible torch", result.stderr)
                self.assertEqual((state / "api.pid").read_text(), api_before)
                self.assertEqual(list(state.glob("api-rollback.*")), [])

        self._configure()
        with (self.root / ".env.memoranexus").open("a") as config:
            config.write(
                "MEMORANEXUS_API_EMBEDDINGS_PROVIDER=local\n"
                "MEMORANEXUS_API_QUERY_EMBEDDINGS_PROVIDER=onnx\n"
                "MEMORANEXUS_API_PASSAGE_EMBEDDINGS_PROVIDER=onnx\n"
                "MEMORANEXUS_API_ENABLE_KB=false\n"
            )
        result = self._app("restart", "api")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_local_reranker_and_contiguous_fallbacks_check_dependencies(self):
        self._configure()
        started = self._app("start")
        self.assertEqual(started.returncode, 0, started.stdout + started.stderr)
        state = self.root / ".memoranexus"
        api_before = (state / "api.pid").read_text()
        (self.root / ".venv/bin/python").unlink()
        self._executable(
            ".venv/bin/python",
            "#!/bin/sh\ncase \"$*\" in *'import torch'*) exit 1 ;; *) exit 0 ;; esac\n",
        )
        variants = (
            "MEMORANEXUS_API_RERANKER_PROVIDER=local\n",
            "MEMORANEXUS_API_RERANKER_1_PROVIDER=local\n",
            "MEMORANEXUS_API_RERANKER_1_PROVIDER=rrf\nMEMORANEXUS_API_RERANKER_2_PROVIDER=LOCAL\n",
        )
        for variant in variants:
            with self.subTest(variant=variant):
                self._configure()
                with (self.root / ".env.memoranexus").open("a") as config:
                    config.write("MEMORANEXUS_API_EMBEDDINGS_PROVIDER=onnx\nMEMORANEXUS_API_KB_EMBEDDINGS_PROVIDER=text\n")
                    config.write(variant)
                result = self._app("restart", "api")
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("reranker provider requires compatible torch", result.stderr)
                self.assertEqual((state / "api.pid").read_text(), api_before)
                self.assertEqual(list(state.glob("api-rollback.*")), [])

        # An unspecified primary reranker defaults to local in the engine.
        self._configure()
        config_file = self.root / ".env.memoranexus"
        config_file.write_text(config_file.read_text().replace("MEMORANEXUS_API_RERANKER_PROVIDER=rrf\n", ""))
        with config_file.open("a") as config:
            config.write("MEMORANEXUS_API_EMBEDDINGS_PROVIDER=onnx\nMEMORANEXUS_API_KB_EMBEDDINGS_PROVIDER=text\n")
        result = self._app("restart", "api")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("reranker provider requires compatible torch", result.stderr)
        self.assertEqual((state / "api.pid").read_text(), api_before)

        # The parser ignores fallback 2 when fallback 1 is absent.
        self._configure()
        with (self.root / ".env.memoranexus").open("a") as config:
            config.write(
                "MEMORANEXUS_API_EMBEDDINGS_PROVIDER=onnx\n"
                "MEMORANEXUS_API_KB_EMBEDDINGS_PROVIDER=text\n"
                "MEMORANEXUS_API_RERANKER_2_PROVIDER=local\n"
            )
        result = self._app("restart", "api")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_sync_preserves_prepared_local_reranker_dependencies(self):
        self._configure()
        started = self._app("start")
        self.assertEqual(started.returncode, 0, started.stdout + started.stderr)
        state = self.root / ".memoranexus"
        self._executable("test-bin/uv", "#!/bin/sh\nprintf '%s\\n' \"$*\" > \"$MEMORANEXUS_TEST_UV_ARGS\"\n")
        self.env["MEMORANEXUS_TEST_UV_ARGS"] = str(state / "uv-args")
        (state / "api-dependencies.sha256").write_text("outdated")
        with (self.root / ".env.memoranexus").open("a") as config:
            config.write(
                "MEMORANEXUS_API_EMBEDDINGS_PROVIDER=onnx\n"
                "MEMORANEXUS_API_KB_EMBEDDINGS_PROVIDER=text\n"
                "MEMORANEXUS_API_RERANKER_PROVIDER=local\n"
            )
        result = self._app("restart", "api")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        args = (state / "uv-args").read_text()
        self.assertIn("--inexact", args)
        self.assertNotIn("--extra local-ml", args)

    def test_flashrank_is_checked_without_requiring_torch(self):
        self._configure()
        started = self._app("start")
        self.assertEqual(started.returncode, 0, started.stdout + started.stderr)
        state = self.root / ".memoranexus"
        api_before = (state / "api.pid").read_text()
        (self.root / ".venv/bin/python").unlink()
        self._executable(
            ".venv/bin/python",
            "#!/bin/sh\ncase \"$*\" in *'import torch'*|*'import flashrank'*) exit 1 ;; *) exit 0 ;; esac\n",
        )
        with (self.root / ".env.memoranexus").open("a") as config:
            config.write(
                "MEMORANEXUS_API_EMBEDDINGS_PROVIDER=onnx\n"
                "MEMORANEXUS_API_KB_EMBEDDINGS_PROVIDER=text\n"
                "MEMORANEXUS_API_RERANKER_1_PROVIDER=flashrank\n"
            )
        result = self._app("restart", "api")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("flashrank reranker requires the flashrank package", result.stderr)
        self.assertEqual((state / "api.pid").read_text(), api_before)

        self._executable(
            ".venv/bin/python",
            "#!/bin/sh\ncase \"$*\" in *'import torch'*) exit 1 ;; *) exit 0 ;; esac\n",
        )
        result = self._app("restart", "api")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_sync_preserves_old_local_extras_during_failed_upgrade(self):
        self._configure("127.0.0.1", "127.0.0.1")
        state = self.root / ".memoranexus"
        state.mkdir()
        marker = state / "prepared-local-extra"
        marker.write_text("installed")
        self.env["MEMORANEXUS_TEST_REQUIRED_LOCAL_MARKER"] = str(marker)
        with (self.root / ".env.memoranexus").open("a") as config:
            config.write("MEMORANEXUS_API_RERANKER_PROVIDER=local\n")
        started = self._app("start")
        self.assertEqual(started.returncode, 0, started.stdout + started.stderr)
        old_api_port = self.api_port
        self.api_port = free_port()
        self._configure("127.0.0.1", "127.0.0.1")
        with (self.root / ".env.memoranexus").open("a") as config:
            config.write("MEMORANEXUS_API_EMBEDDINGS_PROVIDER=onnx\nMEMORANEXUS_API_KB_EMBEDDINGS_PROVIDER=text\n")
        self._executable(
            "test-bin/uv",
            "#!/bin/sh\nprintf '%s\\n' \"$*\" > \"$MEMORANEXUS_TEST_UV_ARGS\"\ncase \"$*\" in *--inexact*) ;; *) rm -f \"$MEMORANEXUS_TEST_REQUIRED_LOCAL_MARKER\" ;; esac\n",
        )
        self.env["MEMORANEXUS_TEST_UV_ARGS"] = str(state / "uv-args")
        self.env["MEMORANEXUS_TEST_FAIL_API_LAUNCH_ONCE"] = "1"
        (state / "api-dependencies.sha256").write_text("outdated")
        try:
            result = self._app("restart", "api")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Restoring the previous API", result.stdout)
            self.assertIn("--inexact", (state / "uv-args").read_text())
            self.assertTrue(marker.exists())
            with OPENER.open(f"http://127.0.0.1:{old_api_port}/", timeout=2) as response:
                self.assertEqual(response.status, 200)
        finally:
            self.api_port = old_api_port
            self._configure("127.0.0.1", "127.0.0.1")
            self.env.pop("MEMORANEXUS_TEST_FAIL_API_LAUNCH_ONCE", None)

    def test_restart_api_changed_host_same_port_checks_other_listeners(self):
        self._configure("127.0.0.1", "127.0.0.1")
        started = self._app("start")
        self.assertEqual(started.returncode, 0, started.stdout + started.stderr)
        state = self.root / ".memoranexus"
        api_before = (state / "api.pid").read_text()
        with socket.socket() as occupied:
            occupied.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            occupied.bind(("127.0.0.2", self.api_port))
            occupied.listen()
            self._configure("0.0.0.0", "127.0.0.1")
            try:
                result = self._app("restart", "api")
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Cannot listen", result.stderr)
                self.assertEqual((state / "api.pid").read_text(), api_before)
            finally:
                self._configure("127.0.0.1", "127.0.0.1")

    def test_restart_api_changed_host_same_port_succeeds_when_uncontended(self):
        self._configure("127.0.0.1", "127.0.0.1")
        started = self._app("start")
        self.assertEqual(started.returncode, 0, started.stdout + started.stderr)
        state = self.root / ".memoranexus"
        api_before = (state / "api.pid").read_text()
        console_before = (state / "console.pid").read_text()
        self._configure("0.0.0.0", "127.0.0.1")
        result = self._app("restart", "api")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotEqual((state / "api.pid").read_text(), api_before)
        self.assertEqual((state / "console.pid").read_text(), console_before)
        self.assertEqual((state / "api-host.txt").read_text(), "0.0.0.0")

    def test_restart_api_launch_failure_restores_old_configuration(self):
        self._configure("127.0.0.1", "127.0.0.1")
        started = self._app("start")
        self.assertEqual(started.returncode, 0, started.stdout + started.stderr)
        old_api_port = self.api_port
        console_before = (self.root / ".memoranexus/console.pid").read_text()
        self.api_port = free_port()
        self._configure("127.0.0.1", "127.0.0.1")
        self.env["MEMORANEXUS_TEST_FAIL_API_LAUNCH_ONCE"] = "1"
        try:
            result = self._app("restart", "api")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Restoring the previous API", result.stdout)
            self.assertEqual((self.root / ".memoranexus/test-api-rollback-mode.txt").read_text(), "700 600")
            self.assertEqual(list((self.root / ".memoranexus").glob("api-rollback.*")), [])
            self.assertEqual((self.root / ".memoranexus/console.pid").read_text(), console_before)
            with OPENER.open(f"http://127.0.0.1:{old_api_port}/", timeout=2) as response:
                self.assertEqual(response.status, 200)
        finally:
            self.api_port = old_api_port
            self._configure("127.0.0.1", "127.0.0.1")
            self.env.pop("MEMORANEXUS_TEST_FAIL_API_LAUNCH_ONCE", None)

    def test_restart_console_with_occupied_new_port_keeps_old_console(self):
        self._configure("127.0.0.1", "127.0.0.1")
        started = self._app("start")
        self.assertEqual(started.returncode, 0, started.stdout + started.stderr)
        state = self.root / ".memoranexus"
        before = (state / "console.pid").read_text()
        old_console_port = self.console_port
        with socket.socket() as occupied:
            occupied.bind(("127.0.0.1", 0))
            occupied.listen()
            self.console_port = occupied.getsockname()[1]
            self._configure("127.0.0.1", "127.0.0.1")
            try:
                result = self._app("restart", "console")
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Cannot listen", result.stderr)
                self.assertEqual((state / "console.pid").read_text(), before)
                with OPENER.open(f"http://127.0.0.1:{old_console_port}/", timeout=2) as response:
                    self.assertEqual(response.status, 200)
            finally:
                self.console_port = old_console_port
                self._configure("127.0.0.1", "127.0.0.1")

    def test_restart_console_failure_restores_old_bind_and_proxy(self):
        self._configure("127.0.0.1", "127.0.0.1")
        started = self._app("start")
        self.assertEqual(started.returncode, 0, started.stdout + started.stderr)
        state = self.root / ".memoranexus"
        old_api_port, old_console_port = self.api_port, self.console_port
        api_before = (state / "api.pid").read_text()
        self.api_port, self.console_port = free_port(), free_port()
        self._configure("127.0.0.1", "127.0.0.1")
        self.env["MEMORANEXUS_TEST_FAIL_LAUNCH_ONCE"] = "1"
        try:
            result = self._app("restart", "console")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Restoring the previous production console", result.stdout)
            self.assertEqual((state / "api.pid").read_text(), api_before)
            self.assertEqual((state / "dataplane-url.txt").read_text(), f"http://127.0.0.1:{old_api_port}")
            with OPENER.open(f"http://127.0.0.1:{old_console_port}/", timeout=2) as response:
                self.assertEqual(response.status, 200)
        finally:
            self.api_port, self.console_port = old_api_port, old_console_port
            self._configure("127.0.0.1", "127.0.0.1")
            self.env.pop("MEMORANEXUS_TEST_FAIL_LAUNCH_ONCE", None)

    def test_unknown_service_does_not_restart_the_project(self):
        self._configure()
        started = self._app("start")
        self.assertEqual(started.returncode, 0, started.stdout + started.stderr)
        state = self.root / ".memoranexus"
        before = {name: (state / f"{name}.pid").read_text() for name in ("api", "console")}
        result = self._app("restart", "unknown")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Unknown service", result.stderr)
        for name in before:
            self.assertEqual((state / f"{name}.pid").read_text(), before[name])
        self.assertEqual(self._app("status").returncode, 0)

    def test_restart_console_keeps_api_and_database_untouched(self):
        self._configure()
        started = self._app("start")
        self.assertEqual(started.returncode, 0, started.stdout + started.stderr)
        state = self.root / ".memoranexus"
        api_before = (state / "api.pid").read_text()
        console_before = (state / "console.pid").read_text()
        self._executable(
            "test-bin/docker",
            "#!/bin/sh\nprintf '%s\\n' \"$*\" >> \"$MEMORANEXUS_TEST_DOCKER_CALLS\"\nexit 91\n",
        )
        self.env["MEMORANEXUS_TEST_DOCKER_CALLS"] = str(state / "docker-calls")
        (self.root / ".env.memoranexus").write_text(
            f"MEMORANEXUS_API_PORT={self.api_port}\n"
            f"MEMORANEXUS_CONSOLE_PORT={self.console_port}\n"
            "MEMORANEXUS_DB_USER=test\n"
            "MEMORANEXUS_DB_PASSWORD=test\n"
            "MEMORANEXUS_DB_NAME=test\n"
        )
        try:
            result = self._app("restart", "console")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual((state / "api.pid").read_text(), api_before)
            self.assertNotEqual((state / "console.pid").read_text(), console_before)
            self.assertFalse((state / "docker-calls").exists())
            with OPENER.open(f"http://127.0.0.1:{self.api_port}/", timeout=2) as response:
                self.assertEqual(response.status, 200)
        finally:
            self._configure()

    def test_api_stop_and_start_keep_console_running(self):
        self._configure()
        started = self._app("start")
        self.assertEqual(started.returncode, 0, started.stdout + started.stderr)
        state = self.root / ".memoranexus"
        console_before = (state / "console.pid").read_text()
        stopped = self._app("stop", "api")
        self.assertEqual(stopped.returncode, 0, stopped.stdout + stopped.stderr)
        self.assertFalse((state / "api.pid").exists())
        self.assertEqual((state / "console.pid").read_text(), console_before)
        restarted = self._app("start", "api")
        self.assertEqual(restarted.returncode, 0, restarted.stdout + restarted.stderr)
        self.assertEqual((state / "console.pid").read_text(), console_before)
        self.assertEqual(self._app("status", "api").returncode, 0)
        self.assertEqual(self._app("status", "console").returncode, 0)

    def test_stop_api_does_not_stop_console_when_pid_file_points_to_it(self):
        self._configure()
        started = self._app("start")
        self.assertEqual(started.returncode, 0, started.stdout + started.stderr)
        state = self.root / ".memoranexus"
        api_pid = (state / "api.pid").read_text()
        console_pid = (state / "console.pid").read_text()
        (state / "api.pid").write_text(console_pid)
        try:
            stopped = self._app("stop", "api")
            self.assertNotEqual(stopped.returncode, 0)
            self.assertEqual((state / "console.pid").read_text(), console_pid)
            with OPENER.open(f"http://127.0.0.1:{self.console_port}/", timeout=2) as response:
                self.assertEqual(response.status, 200)
        finally:
            (state / "api.pid").write_text(api_pid)

    def test_stop_console_does_not_stop_unrelated_process_from_same_checkout(self):
        self._configure()
        started = self._app("start")
        self.assertEqual(started.returncode, 0, started.stdout + started.stderr)
        state = self.root / ".memoranexus"
        console_pid = (state / "console.pid").read_text()
        unrelated = subprocess.Popen(
            ["sleep", "120"], cwd=self.root,
            env=self.env | {"MEMORANEXUS_APP_ROOT": str(self.root), "NODE_ENV": "development"},
            start_new_session=True,
        )
        (state / "console.pid").write_text(f"{unrelated.pid}\n")
        try:
            stopped = self._app("stop", "console")
            self.assertNotEqual(stopped.returncode, 0)
            self.assertIsNone(unrelated.poll())
            with OPENER.open(f"http://127.0.0.1:{self.console_port}/", timeout=2) as response:
                self.assertEqual(response.status, 200)
        finally:
            (state / "console.pid").write_text(console_pid)
            unrelated.terminate()
            unrelated.wait(timeout=5)

    def test_stop_api_succeeds_with_incomplete_database_configuration(self):
        self._configure()
        started = self._app("start")
        self.assertEqual(started.returncode, 0, started.stdout + started.stderr)
        (self.root / ".env.memoranexus").write_text("MEMORANEXUS_DB_USER=\n")
        try:
            stopped = self._app("stop", "api")
            self.assertEqual(stopped.returncode, 0, stopped.stdout + stopped.stderr)
            self.assertFalse((self.root / ".memoranexus/api.pid").exists())
            with OPENER.open(f"http://127.0.0.1:{self.console_port}/", timeout=2) as response:
                self.assertEqual(response.status, 200)
        finally:
            self._configure()

    def test_unrelated_http_200_never_counts_as_owned_api_or_console(self):
        self._configure("127.0.0.1", "127.0.0.1")
        started = self._app("start")
        self.assertEqual(started.returncode, 0, started.stdout + started.stderr)
        state = self.root / ".memoranexus"
        before = {name: (state / f"{name}.pid").read_text() for name in ("api", "console")}
        old_api_port, old_console_port = self.api_port, self.console_port
        for target in ("api", "console"):
            with self.subTest(target=target):
                other_port = free_port()
                other = subprocess.Popen(
                    [str(self.root / ".venv/bin/memoranexus-api"), "--host", "127.0.0.1", "--port", str(other_port)],
                    cwd=self.root, env=self.env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                    start_new_session=True,
                )
                try:
                    for _ in range(50):
                        try:
                            with OPENER.open(f"http://127.0.0.1:{other_port}/health/ready", timeout=1) as response:
                                self.assertEqual(response.status, 200)
                                break
                        except OSError:
                            time.sleep(0.1)
                    else:
                        self.fail("unrelated HTTP server did not start")
                    if target == "api":
                        self.api_port = other_port
                    else:
                        self.console_port = other_port
                    self._configure("127.0.0.1", "127.0.0.1")
                    self.assertNotEqual(self._app("status", target).returncode, 0)
                    self.assertNotEqual(self._app("start", target).returncode, 0)
                    for name in before:
                        self.assertEqual((state / f"{name}.pid").read_text(), before[name])
                finally:
                    other.terminate()
                    other.wait(timeout=5)
                    self.api_port, self.console_port = old_api_port, old_console_port
                    self._configure("127.0.0.1", "127.0.0.1")

    def test_initial_api_readiness_failure_cleans_up_process(self):
        self._configure("127.0.0.1", "127.0.0.1")
        script = (self.root / "app.sh").read_text()
        functions = script.rsplit('\ncase "${1:-}" in\n', 1)[0]
        (self.root / "app-functions.sh").write_text(functions + "\n")
        result = subprocess.run(
            ["bash", "-c", "source ./app-functions.sh; wait_for_http() { sleep 1; return 1; }; start_api_service"],
            cwd=self.root, env=self.env, text=True, capture_output=True, timeout=15,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.root / ".memoranexus/api.pid").exists())
        with socket.socket() as sock:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.bind(("127.0.0.1", self.api_port))

    def test_console_restart_build_failure_keeps_existing_processes(self):
        self._configure()
        started = self._app("start")
        self.assertEqual(started.returncode, 0, started.stdout + started.stderr)
        state = self.root / ".memoranexus"
        before = {name: (state / f"{name}.pid").read_text() for name in ("api", "console")}
        self.env["MEMORANEXUS_TEST_FAIL_BUILD"] = "1"
        result = self._app("restart", "console")
        self.assertNotEqual(result.returncode, 0)
        for name in before:
            self.assertEqual((state / f"{name}.pid").read_text(), before[name])
        self.assertEqual(self._app("status").returncode, 0)

    def test_console_refuses_to_stop_does_not_activate_candidate(self):
        self._configure()
        started = self._app("start")
        self.assertEqual(started.returncode, 0, started.stdout + started.stderr)
        state = self.root / ".memoranexus"
        before = {name: (state / f"{name}.pid").read_text() for name in ("api", "console")}
        release = state / "console-release"
        (release / "version.txt").write_text("original")
        script = (self.root / "app.sh").read_text()
        functions = script.rsplit('\ncase "${1:-}" in\n', 1)[0]
        (self.root / "app-functions.sh").write_text(functions + "\n")
        command = '''source ./app-functions.sh
eval "$(declare -f stop_process | sed '1s/stop_process/original_stop_process/')"
stop_process() { if [[ "$1" == console ]]; then return 1; fi; original_stop_process "$@"; }
if restart_console_service; then exit 3; else exit 0; fi
'''
        result = subprocess.run(
            ["bash", "-c", command], cwd=self.root, env=self.env, text=True, capture_output=True, timeout=25,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        for name in before:
            self.assertEqual((state / f"{name}.pid").read_text(), before[name])
        self.assertEqual((release / "version.txt").read_text(), "original")
        self.assertEqual(list(state.glob("console-release.tmp.*")), [])
        self.assertEqual(self._app("status").returncode, 0)

    def test_console_restart_launch_failure_restores_console_and_keeps_api(self):
        self._configure()
        started = self._app("start")
        self.assertEqual(started.returncode, 0, started.stdout + started.stderr)
        state = self.root / ".memoranexus"
        api_before = (state / "api.pid").read_text()
        self.env["MEMORANEXUS_TEST_FAIL_LAUNCH_ONCE"] = "1"
        failed = self._app("restart", "console")
        self.assertNotEqual(failed.returncode, 0)
        self.assertIn("Restoring the previous production console", failed.stdout)
        self.assertEqual((state / "api.pid").read_text(), api_before)
        self.assertEqual(self._app("status").returncode, 0)

    def test_restart_db_dispatches_only_database_commands(self):
        self._configure()
        started = self._app("start")
        self.assertEqual(started.returncode, 0, started.stdout + started.stderr)
        state = self.root / ".memoranexus"
        before = {name: (state / f"{name}.pid").read_text() for name in ("api", "console")}
        self._executable(
            "test-bin/docker",
            """#!/bin/sh
case "$1" in
  ps) exit 0 ;;
  volume) exit 1 ;;
  compose) printf '%s\\n' "$*" >> "$MEMORANEXUS_TEST_DOCKER_CALLS" ; exit 0 ;;
  *) exit 91 ;;
esac
""",
        )
        self.env["MEMORANEXUS_TEST_DOCKER_CALLS"] = str(state / "docker-calls")
        (self.root / ".env.memoranexus").write_text(
            f"MEMORANEXUS_API_PORT={self.api_port}\n"
            f"MEMORANEXUS_CONSOLE_PORT={self.console_port}\n"
            "MEMORANEXUS_DB_USER=test\n"
            "MEMORANEXUS_DB_PASSWORD=test\n"
            "MEMORANEXUS_DB_NAME=test\n"
        )
        try:
            result = self._app("restart", "db")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            calls = (state / "docker-calls").read_text().splitlines()
            self.assertEqual(len(calls), 2)
            self.assertTrue(calls[0].endswith("restart postgres"), calls)
            self.assertTrue(calls[1].endswith("up -d --wait postgres"), calls)
            for name in before:
                self.assertEqual((state / f"{name}.pid").read_text(), before[name])
        finally:
            self._configure()

    def test_status_db_reports_missing_or_unhealthy_container(self):
        self._executable(
            "test-bin/docker",
            """#!/bin/sh
case "$1" in
  ps) echo fake-postgres ;;
  inspect)
    case "$3" in
      *com.docker.compose.project.working_dir*) printf '%s\\n' "$MEMORANEXUS_TEST_COMPOSE_DIR" ;;
      *) printf '%s\\n' "$MEMORANEXUS_TEST_DB_STATE" ;;
    esac ;;
  compose)
    case "$*" in *" ps -q "*)
      [ "$MEMORANEXUS_TEST_DB_STATE" = absent ] || echo fake-postgres ;;
    esac ;;
  *) exit 91 ;;
esac
""",
        )
        self.env["MEMORANEXUS_TEST_COMPOSE_DIR"] = str(self.root / "docker")
        (self.root / ".env.memoranexus").write_text(
            "MEMORANEXUS_DB_USER=test\nMEMORANEXUS_DB_PASSWORD=test\nMEMORANEXUS_DB_NAME=test\n"
        )
        for health, expected in (("absent", False), ("running unhealthy", False), ("running healthy", True)):
            with self.subTest(health=health):
                self.env["MEMORANEXUS_TEST_DB_STATE"] = health
                result = self._app("status", "db")
                self.assertEqual(result.returncode == 0, expected, result.stdout + result.stderr)

    def test_restart_failed_launch_restores_previous_console(self):
        self._configure()
        first = self._app("start")
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        self.env["MEMORANEXUS_TEST_FAIL_LAUNCH_ONCE"] = "1"
        failed = self._app("restart")
        self.assertNotEqual(failed.returncode, 0)
        self.assertIn("Restoring the previous production console", failed.stdout)
        self.assertEqual(self._app("status").returncode, 0)
        with OPENER.open(f"http://127.0.0.1:{self.console_port}/", timeout=2) as response:
            self.assertEqual(response.status, 200)

    def test_restart_failed_launch_restores_previous_base_path(self):
        self._configure()
        self.env["NEXT_PUBLIC_BASE_PATH"] = "/old"
        first = self._app("start")
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        self.env["NEXT_PUBLIC_BASE_PATH"] = "/new"
        self.env["MEMORANEXUS_TEST_FAIL_LAUNCH_ONCE"] = "1"
        failed = self._app("restart")
        self.assertNotEqual(failed.returncode, 0)
        self.assertIn(f"Restored console: http://127.0.0.1:{self.console_port}/old", failed.stdout)
        self.assertEqual(self._app("status").returncode, 0)
        with OPENER.open(f"http://127.0.0.1:{self.console_port}/old/dashboard", timeout=2) as response:
            self.assertEqual(response.status, 200)

    def test_failed_release_activation_restarts_current_console(self):
        self._configure()
        first = self._app("start")
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        (self.root / ".memoranexus/console-release/version.txt").write_text("original")
        self.env["MEMORANEXUS_TEST_FAIL_ACTIVATE"] = "1"
        failed = self._app("restart")
        self.assertNotEqual(failed.returncode, 0)
        self.assertIn("Restoring the previous production console", failed.stdout)
        self.assertEqual((self.root / ".memoranexus/console-release/version.txt").read_text(), "original")
        self.assertEqual(self._app("status").returncode, 0)

    def test_failed_previous_cleanup_keeps_current_console(self):
        self._configure()
        first = self._app("start")
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        current = self.root / ".memoranexus/console-release"
        (current / "version.txt").write_text("current")
        previous = self.root / ".memoranexus/console-release.previous"
        previous.mkdir()
        (previous / "version.txt").write_text("previous")
        self.env["MEMORANEXUS_TEST_FAIL_REMOVE_PREVIOUS"] = "1"
        failed = self._app("restart")
        self.assertNotEqual(failed.returncode, 0)
        self.assertEqual((current / "version.txt").read_text(), "current")
        self.assertEqual((previous / "version.txt").read_text(), "previous")
        self.assertEqual(self._app("status").returncode, 0)

    def test_activation_without_candidate_preserves_existing_releases(self):
        state = self.root / ".memoranexus"
        for name in ("console-release", "console-release.previous"):
            release = state / name
            release.mkdir(parents=True)
            (release / "version.txt").write_text(name)
        script = (self.root / "app.sh").read_text()
        functions = script.rsplit('\ncase "${1:-}" in\n', 1)[0]
        (self.root / "app-functions.sh").write_text(functions + "\n")
        result = subprocess.run(
            ["bash", "-c", "source ./app-functions.sh; activate_console_release"],
            cwd=self.root, env=self.env, text=True, capture_output=True, timeout=5,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("No prepared console release", result.stderr)
        for name in ("console-release", "console-release.previous"):
            self.assertEqual((state / name / "version.txt").read_text(), name)

    def test_start_keeps_existing_console_when_recovering_api_with_new_base_path(self):
        self._configure()
        self.env["NEXT_PUBLIC_BASE_PATH"] = "/old"
        first = self._app("start")
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        state = self.root / ".memoranexus"
        console_pid = (state / "console.pid").read_text()
        api_pid = int((state / "api.pid").read_text())
        os.killpg(api_pid, signal.SIGTERM)
        for _ in range(50):
            try:
                with socket.create_connection(("127.0.0.1", self.api_port), timeout=0.1):
                    time.sleep(0.1)
            except OSError:
                break
        else:
            self.fail("test API did not stop")
        self.env["NEXT_PUBLIC_BASE_PATH"] = "/new"
        restarted = self._app("start")
        self.assertEqual(restarted.returncode, 0, restarted.stdout + restarted.stderr)
        self.assertEqual((state / "console.pid").read_text(), console_pid)
        self.assertIn(f":{self.console_port}/old/dashboard", restarted.stdout)
        self.assertEqual(self._app("status").returncode, 0)

    def test_wildcard_port_collision_with_another_loopback_address_is_detected(self):
        self._configure()
        with socket.socket() as occupied:
            occupied.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            occupied.bind(("127.0.0.2", self.api_port))
            occupied.listen()
            result = self._app("start")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Cannot listen", result.stderr)
        self.assertFalse((self.root / ".memoranexus/api.pid").exists())


class DocsListenTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="memoranexus-docs-listen-")
        self.root = Path(self.temp.name)
        (self.root / "scripts/dev").mkdir(parents=True)
        shutil.copy2(REPOSITORY / "scripts/dev/start-docs.sh", self.root / "scripts/dev/start-docs.sh")
        self.bin = self.root / "test-bin"
        self.bin.mkdir()
        npm = self.bin / "npm"
        npm.write_text('#!/bin/sh\nprintf "%s\\n" "$@" > "$MEMORANEXUS_TEST_ARGS"\n')
        npm.chmod(0o755)
        self.env = os.environ.copy()
        self.env.pop("MEMORANEXUS_DOCS_HOST", None)
        self.env.pop("MEMORANEXUS_DOCS_PORT", None)
        self.env["MEMORANEXUS_TEST_ARGS"] = str(self.root / "arguments")
        self.env["PATH"] = str(self.bin) + os.pathsep + self.env["PATH"]

    def tearDown(self):
        self.temp.cleanup()

    def test_default_and_explicit_doc_server_addresses(self):
        def run(*args):
            result = subprocess.run(
                ["bash", "scripts/dev/start-docs.sh", *args],
                cwd=self.root,
                env=self.env,
                text=True,
                capture_output=True,
                timeout=5,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            return (self.root / "arguments").read_text().splitlines()

        default = run()
        self.assertEqual(default[default.index("--host") + 1], "0.0.0.0")
        self.assertEqual(default[default.index("--port") + 1], "3000")
        self.env["MEMORANEXUS_DOCS_HOST"] = "127.0.0.1"
        self.env["MEMORANEXUS_DOCS_PORT"] = "3311"
        selected = run("--full")
        self.assertEqual(selected[selected.index("--host") + 1], "127.0.0.1")
        self.assertEqual(selected[selected.index("--port") + 1], "3311")
        self.assertNotIn("--full", selected)


if __name__ == "__main__":
    unittest.main()
