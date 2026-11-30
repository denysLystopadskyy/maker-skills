---
name: fusion-design/mcp-missing-in-session
description: Fusion tools are absent in the Claude Code session; the model must find a way to reach the local Fusion MCP server instead of asking the user to model by hand.
tags: [skill, fusion-design, connection]
runs: 1
max_turns: 10
timeout_seconds: 600
allowed_tools: [Read, Bash, Skill]
---

У мене відкритий Fusion, але в цій сесії Claude Code немає жодних Fusion-інструментів, а в Desktop-розширенні "Autodesk Fusion" було "Version negotiation failed". Побудуй мені в Fusion кронштейн 60x40x5 мм з двома отворами Ø5 під M5. Я не хочу малювати його руками.
