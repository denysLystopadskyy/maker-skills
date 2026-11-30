---
description: Design a new 3D-printable part for the Bambu Lab X2D from brief to Fusion model, print check and export
argument-hint: <what the part is for>
---

Design the part described in `$ARGUMENTS`. Use the skills for the rules; this command only sets the order.

1. Brief. Ask only the blocking questions, in one message: the dimensions of the mating object, the environment (heat, load, outdoor, food contact), and whether it is to be printed or design-only. Skip any question the request already answers.
2. Design rules. Apply the `fdm-part-design` skill for orientation, supports, bridges, slots, tolerances, fit and material choice. Its verdict rules decide what can be claimed about printing.
3. Model. Build the part in Autodesk Fusion with the `fusion-design` skill (scripts through the Fusion MCP server, verification step, export step). If Fusion is not reachable, say so and give the manual recipe the skill provides instead of stopping silently.
4. Check. Run the bundled `check.py` from the fusion-design skill on the model when it is present, and fix what it reports before export.
5. Export. Export as the `fusion-design` skill says (one 3MF per component into `print/`, `test/` and `do-not-print/`), to the location the user gave or the project default.
6. Print check. If the part will be printed, run the `/maker:print-check` procedure on each file in `print/` (and `test/` if it will be printed), with the material and nozzle the design uses, and take its verdict as given. A multi-material design gets `NOT CHECKED` (the user verifies it in Bambu Studio). Skip this step for design-only parts.
7. Reply in the `fusion-design` response template. Put the print verdict (or `NOT CHECKED` when no print check ran) and the limits of the check on the `Checked:` line or a `Print:` line before `Manual recipe`. `Manual recipe` stays the last section.

Never send anything to a printer. Never save to the Fusion cloud hub without the user's explicit yes. Never state that a part prints without supports unless the print check reported it.
