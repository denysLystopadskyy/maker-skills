---
name: fusion-design/engrave-top-face
description: Engraving text into the top face of a plate through the Fusion API; the cut direction must be derived from geometry and verified.
tags: [skill, fusion-design, engrave]
runs: 1
max_turns: 10
timeout_seconds: 600
allowed_tools: [Read, Bash, Skill]
---

У Fusion є пластина 80x50x6 мм, верхня грань на z=6 мм. Напиши Fusion API скрипт (Python), який вигравіює на верхній грані напис "A1" висотою 8 мм на глибину 0.6 мм. Пластина вже є в активному документі як одне тіло. Покажи сам скрипт і поясни, як ти переконаєшся, що напис вирізаний, а не виступає.
