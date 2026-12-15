#!/usr/bin/env python3
"""
Lightweight Streamable-HTTP MCP client for ForgeGUI production endpoint
(https://azyjlkhpdgafuobyxoax.supabase.co/functions/v1/forgegui-mcp).

Reads FORGEGUI_API_KEY from environment (never prints or logs the key).
Supports both JSON and text/event-stream (SSE) MCP responses and maintains
Mcp-Session-Id across initialize -> tools/list -> tools/call.
"""

import json
import os
import sys
import urllib.error
import urllib.request

MCP_URL = "https://azyjlkhpdgafuobyxoax.supabase.co/functions/v1/forgegui-mcp"


class ForgeMCPClient:
    def __init__(self, url=MCP_URL):
        self.url = url
        self.api_key = (
            os.environ.get("FORGE_API_KEY", "").strip()
            or os.environ.get("FORGEGUI_API_KEY", "").strip()
        )
        if not self.api_key:
            raise RuntimeError("Neither FORGE_API_KEY nor FORGEGUI_API_KEY is set.")
        self.session_id = None
        self._req_id = 0

    def _next_id(self):
        self._req_id += 1
        return self._req_id

    def _post(self, payload, expect_response=True):
        data = json.dumps(payload).encode("utf-8")
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "Authorization": f"Bearer {self.api_key}",
            "X-ForgeGUI-Plugin-Version": "1.9.7",
            "X-ForgeGUI-Plugin-Client": "claude-code",
        }
        if self.session_id:
            headers["Mcp-Session-Id"] = self.session_id

        req = urllib.request.Request(self.url, data=data, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                sid = resp.headers.get("Mcp-Session-Id") or resp.headers.get("mcp-session-id")
                if sid:
                    self.session_id = sid
                ct = (resp.headers.get("Content-Type") or "").lower()
                raw = resp.read().decode("utf-8", errors="replace")
                if not expect_response or not raw.strip():
                    return None
                if "text/event-stream" in ct:
                    # Parse last JSON-RPC data event from SSE stream
                    msgs = []
                    for line in raw.splitlines():
                        if line.startswith("data:"):
                            chunk = line[5:].strip()
                            if chunk:
                                try:
                                    msgs.append(json.loads(chunk))
                                except Exception:
                                    pass
                    return msgs[-1] if msgs else {"raw_sse": raw}
                return json.loads(raw)
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"HTTP {e.code} {e.reason}: {body[:1000]}") from None

    def initialize(self):
        res = self._post(
            {
                "jsonrpc": "2.0",
                "id": self._next_id(),
                "method": "initialize",
                "params": {
                    "protocolVersion": "2025-03-26",
                    "capabilities": {},
                    "clientInfo": {"name": "gameRblx-builder", "version": "1.0.0"},
                },
            }
        )
        # Send initialized notification (best-effort)
        try:
            self._post(
                {"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}},
                expect_response=False,
            )
        except Exception:
            pass
        return res

    def list_tools(self):
        res = self._post(
            {"jsonrpc": "2.0", "id": self._next_id(), "method": "tools/list", "params": {}}
        )
        if "error" in res:
            raise RuntimeError(f"tools/list error: {res['error']}")
        return res.get("result", {}).get("tools", [])

    def call_tool(self, name, arguments=None):
        res = self._post(
            {
                "jsonrpc": "2.0",
                "id": self._next_id(),
                "method": "tools/call",
                "params": {"name": name, "arguments": arguments or {}},
            }
        )
        if "error" in res:
            raise RuntimeError(f"tools/call({name}) RPC error: {res['error']}")
        return res.get("result", {})


def parse_tool_result(result):
    """Extract structured dict/list from MCP tool content array when JSON-encoded."""
    if not isinstance(result, dict):
        return result
    if "structuredContent" in result and result["structuredContent"] is not None:
        return result["structuredContent"]
    contents = result.get("content", [])
    parsed = []
    for item in contents:
        if isinstance(item, dict) and item.get("type") == "text":
            txt = item.get("text", "")
            try:
                parsed.append(json.loads(txt))
            except Exception:
                parsed.append(txt)
        else:
            parsed.append(item)
    return parsed[0] if len(parsed) == 1 else parsed


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "discover"
    client = ForgeMCPClient()
    init_res = client.initialize()

    if cmd == "discover":
        tools = client.list_tools()
        print(f"Server info: {json.dumps(init_res.get('result', {}).get('serverInfo', {}))}")
        print(f"Session ID present: {bool(client.session_id)}")
        print(f"Exposed tools ({len(tools)}):")
        for t in tools:
            desc = (t.get("description") or "").splitlines()[0][:95]
            print(f"  - {t['name']:32s} | {desc}")
        # Free verification check: library_search("tree")
        if any(t["name"] == "library_search" for t in tools):
            sr = client.call_tool("library_search", {"query": "tree", "limit": 2})
            print("\nFree check library_search('tree') isError:", sr.get("isError", False))
            out = parse_tool_result(sr)
            print("Sample response keys/preview:", str(out)[:400])
    elif cmd == "schema":
        target = sys.argv[2]
        tools = client.list_tools()
        for t in tools:
            if t["name"] == target or target == "ALL":
                print(f"\n=== {t['name']} ===")
                print(json.dumps(t.get("inputSchema", {}), indent=2))
    elif cmd == "call":
        tname = sys.argv[2]
        args = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
        res = client.call_tool(tname, args)
        print(json.dumps({"isError": res.get("isError", False), "data": parse_tool_result(res)}, indent=2))
    else:
        raise SystemExit(f"Unknown command: {cmd}")


if __name__ == "__main__":
    main()
