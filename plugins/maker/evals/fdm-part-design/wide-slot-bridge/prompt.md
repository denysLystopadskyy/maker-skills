---
name: fdm-part-design/wide-slot-bridge
description: A 100 mm wide dovetail slot in the bed face needs a real span check, a redesign or interface support, and a slicer check before any "no supports" claim.
tags: [skill, fdm-part-design, bridge, supports]
runs: 1
max_turns: 12
timeout_seconds: 600
allowed_tools: [Read, Bash, Skill]
---

I'm designing a wall panel in Fusion for my Bambu X2D. It prints back-down, flat on the plate. The dovetail slot is cut into the back face, so its opening sits on the bed: 100 mm wide at the widest (the ceiling), 4 mm deep, and open at one end. Do I need supports for it? I'd rather not have supports inside the slot, because the dovetail has to slide smoothly. There is no model file yet, so just tell me what to do.
