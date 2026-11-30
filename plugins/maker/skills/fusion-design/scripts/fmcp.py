#!/usr/bin/env python3
"""Minimal stdlib client for the local Autodesk Fusion MCP server.

Usage:
  python3 fmcp.py [--port 27182] list
  python3 fmcp.py [--port 27182] call TOOL ARGS.json
  python3 fmcp.py [--port 27182] run-script FILE.py [--read-only]

`run-script` wraps FILE.py into fusion_mcp_execute (featureType "script").
Pass --read-only only for scripts that never create, modify or delete anything.
Each invocation opens its own MCP session, so no state is kept on disk.

Exit codes: 0 ok, 1 tool or protocol error or no answer in time (300 s, env FMCP_TIMEOUT; the script may still be running), 2 bad usage, 3 Fusion MCP not reachable.
"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request

HOST = "127.0.0.1"
DEFAULT_PORT = 27182
TIMEOUT = float(os.environ.get("FMCP_TIMEOUT", 300))  # model builds can take a while


class Unreachable(Exception):
    pass


class TimedOut(Exception):
    pass


def post(url, body, sid=None):
    headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
    if sid:
        headers["Mcp-Session-Id"] = sid
    req = urllib.request.Request(url, json.dumps(body).encode(), headers)
    try:
        # No proxy: the Fusion MCP server is local, and proxy env vars must not see the script.
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(req, timeout=TIMEOUT) as r:
            return r.headers.get("Mcp-Session-Id"), r.read().decode()
    except urllib.error.HTTPError:
        raise
    except (urllib.error.URLError, OSError) as e:
        reason = getattr(e, "reason", e)
        if isinstance(e, TimeoutError) or isinstance(reason, TimeoutError):
            raise TimedOut(str(e))
        raise Unreachable(str(e))


def parse(text):
    """Return the JSON-RPC message from a plain JSON or an SSE (data: ...) body."""
    text = text.strip()
    if not text:
        return {}
    if text.startswith("{"):
        return json.loads(text)
    for line in text.splitlines():
        if line.startswith("data:"):
            return json.loads(line[5:].strip())
    raise ValueError("unrecognised MCP response: " + text[:200])


def open_session(url):
    sid, text = post(url, {"jsonrpc": "2.0", "id": 0, "method": "initialize", "params": {
        "protocolVersion": "2025-03-26", "capabilities": {},
        "clientInfo": {"name": "maker-fmcp", "version": "1"}}})
    msg = parse(text)
    if "error" in msg:
        raise RuntimeError("initialize failed: " + json.dumps(msg["error"]))
    post(url, {"jsonrpc": "2.0", "method": "notifications/initialized"}, sid)
    return sid


def rpc(url, sid, method, params=None, rid=1):
    body = {"jsonrpc": "2.0", "id": rid, "method": method}
    if params is not None:
        body["params"] = params
    _, text = post(url, body, sid)
    msg = parse(text)
    if "error" in msg:
        raise RuntimeError(json.dumps(msg["error"]))
    return msg.get("result", {})


def call_tool(url, sid, name, arguments):
    """Print the text content of a tool result; return 0, or 1 when the tool reports isError."""
    res = rpc(url, sid, "tools/call", {"name": name, "arguments": arguments}, rid=2)
    texts = [c.get("text", "") for c in res.get("content", []) if c.get("type") == "text"]
    code = 1 if res.get("isError") else 0
    out = "\n".join(texts)
    try:  # script results arrive as {"success": bool, "message": "<script output>"}
        inner = json.loads(out)
        if isinstance(inner, dict) and "success" in inner and "message" in inner:
            out = inner["message"].rstrip("\n")
            code = code or (0 if inner["success"] else 1)
    except ValueError:
        pass
    print(out if out else json.dumps(res, indent=2))
    return code


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", type=int, default=DEFAULT_PORT)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="print tool names")
    c = sub.add_parser("call", help="call TOOL with a JSON arguments file")
    c.add_argument("tool")
    c.add_argument("args", nargs="?", help="ARGS.json (default: {})")
    r = sub.add_parser("run-script", help="run a Python file inside Fusion")
    r.add_argument("file")
    r.add_argument("--read-only", action="store_true", help="script only reads the design")
    a = ap.parse_args(argv)

    url = f"http://{HOST}:{a.port}/mcp"
    try:
        if a.cmd == "call":
            arguments = json.load(open(a.args)) if a.args else {}
        elif a.cmd == "run-script":
            src = open(a.file).read()
            if not re.search(r"^def run\(", src, re.M):
                # without run() the server re-runs the previous script's run()
                print("fmcp: script must define 'def run(_context):'", file=sys.stderr)
                return 2
            obj = {"script": src}
            if a.read_only:
                obj["readOnly"] = True
            arguments = {"featureType": "script", "object": obj}
    except (OSError, ValueError) as e:
        print(f"fmcp: {e}", file=sys.stderr)
        return 2

    in_call = False
    try:
        sid = open_session(url)
        in_call = True
        if a.cmd == "list":
            for t in rpc(url, sid, "tools/list").get("tools", []):
                print(t["name"])
            return 0
        name = a.tool if a.cmd == "call" else "fusion_mcp_execute"
        return call_tool(url, sid, name, arguments)
    except TimedOut:
        if in_call:
            print(f"fmcp: no answer within {TIMEOUT:g} s. The script may still be running in Fusion: "
                  "check Fusion before running it again", file=sys.stderr)
            return 1
        print(f"Fusion MCP not reachable on {HOST}:{a.port} \u2014 start Fusion and enable "
              "Preferences > General > API > Fusion MCP Server", file=sys.stderr)
        return 3
    except Unreachable:
        print(f"Fusion MCP not reachable on {HOST}:{a.port} — start Fusion and enable "
              "Preferences > General > API > Fusion MCP Server", file=sys.stderr)
        return 3
    except (RuntimeError, ValueError, urllib.error.HTTPError) as e:
        print(f"fmcp: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
