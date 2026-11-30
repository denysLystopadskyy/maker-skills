---
name: bambu-studio-x2d/headless-support-check
description: A model file is given; the reply must come from a real headless slice (slice_check), not from reasoning.
tags: [skill, bambu-studio-x2d, headless, supports]
runs: 1
max_turns: 14
timeout_seconds: 900
allowed_tools: [Read, Bash, Skill]
---

Є модель slot25.stl у поточній теці - блок із ластівчиним пазом (25 мм по стелі) в грані, що лежить на столі X2D. Матеріал PLA, сопло 0.4. Перевір, чи треба там підтримки і чи слайсер щось скаржиться. Нічого на принтер не відправляй.
