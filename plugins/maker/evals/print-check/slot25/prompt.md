---
name: print-check/slot25
description: The user asks for a print check of slot25.stl; the reply must come from a real headless slice and carry a verdict line.
tags: [command, print-check, supports]
runs: 1
max_turns: 14
timeout_seconds: 900
allowed_tools: [Read, Bash, Skill]
---

/maker:print-check slot25.stl PLA 0.4
