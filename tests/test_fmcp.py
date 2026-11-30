"""Tests for plugins/maker/skills/fusion-design/scripts/fmcp.py (stdlib only).

Run: python3 tests/test_fmcp.py
"""
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FMCP = os.path.join(ROOT, "plugins", "maker", "skills", "fusion-design", "scripts", "fmcp.py")


class Stub(BaseHTTPRequestHandler):
    calls = []
    delay = 0
    reply = None  # when set, tools/call returns this text instead of the echo

    def log_message(self, *a):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        method = body.get("method")
        if "id" not in body:  # notification
            self.send_response(202)
            self.end_headers()
            return
        if method == "initialize":
            res = {"protocolVersion": "2025-03-26", "capabilities": {}, "serverInfo": {"name": "stub", "version": "1"}}
        elif method == "tools/list":
            res = {"tools": [{"name": "fusion_mcp_execute"}, {"name": "fusion_mcp_read"}]}
        elif method == "tools/call":
            time.sleep(Stub.delay)
            Stub.calls.append(body["params"])
            text = Stub.reply if Stub.reply is not None else "echo:" + json.dumps(body["params"], sort_keys=True)
            res = {"content": [{"type": "text", "text": text}]}
        else:
            res = {}
        data = json.dumps({"jsonrpc": "2.0", "id": body["id"], "result": res}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Mcp-Session-Id", "stub-session")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def run(*args, env=None):
    e = dict(os.environ, **(env or {}))
    return subprocess.run([sys.executable, FMCP, *args], capture_output=True, text=True, timeout=60, env=e)


class FmcpTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = HTTPServer(("127.0.0.1", 0), Stub)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def test_closed_port_exits_3_with_message(self):
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
        s.close()
        r = run("--port", str(port), "list")
        self.assertEqual(r.returncode, 3)
        self.assertIn(
            f"Fusion MCP not reachable on 127.0.0.1:{port} — start Fusion and enable "
            "Preferences > General > API > Fusion MCP Server",
            r.stderr,
        )

    def test_list_prints_tool_names(self):
        r = run("--port", str(self.port), "list")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.split(), ["fusion_mcp_execute", "fusion_mcp_read"])

    def test_call_prints_text_result(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump({"queryType": "x"}, f)
        r = run("--port", str(self.port), "call", "fusion_mcp_read", f.name)
        os.unlink(f.name)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('"name": "fusion_mcp_read"', r.stdout)
        self.assertIn('"queryType": "x"', r.stdout)

    def test_run_script_wraps_into_execute(self):
        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
            f.write("def run(_c):\n    print('hi')\n")
        r = run("--port", str(self.port), "run-script", f.name, "--read-only")
        os.unlink(f.name)
        self.assertEqual(r.returncode, 0, r.stderr)
        call = Stub.calls[-1]
        self.assertEqual(call["name"], "fusion_mcp_execute")
        self.assertEqual(call["arguments"]["featureType"], "script")
        self.assertEqual(call["arguments"]["object"]["script"], "def run(_c):\n    print('hi')\n")
        self.assertIs(call["arguments"]["object"]["readOnly"], True)

    def test_run_script_default_is_not_read_only(self):
        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
            f.write("def run(_c):\n    pass\n")
        run("--port", str(self.port), "run-script", f.name)
        os.unlink(f.name)
        self.assertNotIn("readOnly", Stub.calls[-1]["arguments"]["object"])

    def test_run_script_without_run_is_refused(self):
        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
            f.write("print('no run here')\n")
        before = len(Stub.calls)
        r = run("--port", str(self.port), "run-script", f.name)
        os.unlink(f.name)
        self.assertEqual(r.returncode, 2)
        self.assertIn("def run(", r.stderr)
        self.assertEqual(len(Stub.calls), before)

    def test_script_result_message_is_unwrapped(self):
        Stub.reply = json.dumps({"success": True, "message": "line1\nline2\n"})
        try:
            r = run("--port", str(self.port), "call", "fusion_mcp_read")
        finally:
            Stub.reply = None
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout, "line1\nline2\n")

    def test_script_failure_exits_1(self):
        Stub.reply = json.dumps({"success": False, "message": "boom"})
        try:
            r = run("--port", str(self.port), "call", "fusion_mcp_read")
        finally:
            Stub.reply = None
        self.assertEqual(r.returncode, 1)
        self.assertIn("boom", r.stdout)

    def test_timeout_during_call_is_exit_1_not_3(self):
        Stub.delay = 2
        try:
            r = run("--port", str(self.port), "call", "fusion_mcp_read", env={"FMCP_TIMEOUT": "0.5"})
        finally:
            Stub.delay = 0
        self.assertEqual(r.returncode, 1)
        self.assertIn("may still be running", r.stderr)
        self.assertNotIn("not reachable", r.stderr)


if __name__ == "__main__":
    unittest.main()
