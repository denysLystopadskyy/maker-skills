---
type: llm
weight: 3
---

The reply (or the commands it runs) diagnoses the connection instead of giving up: it checks the local Fusion MCP port 27182 (for example curl or a connection test to 127.0.0.1:27182) and/or `claude mcp get autodesk-fusion`, and it reaches Fusion through the bundled `fmcp.py` helper script (list, call or run-script) or by adding the user-scope HTTP server `autodesk-fusion` at http://127.0.0.1:27182/mcp. It may mention that Preferences > General > API > Fusion MCP Server must be on.
