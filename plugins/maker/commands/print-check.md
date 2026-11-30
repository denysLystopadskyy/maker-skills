---
description: Headless print check of a model file for the Bambu Lab X2D - no-support and support slices, verdict and settings
argument-hint: <model-path> [PLA|PETG] [nozzle]
---

Check the model at `$ARGUMENTS` for printing on the Bambu Lab X2D. The first word is the model path (`.stl`, `.3mf` or `.obj`); quote the path if it contains spaces. Optional words after it: material (`PLA` default, or `PETG`) and nozzle (`0.4` default). Never send anything to a printer.

1. If the path is missing or the file does not exist, stop and say `NOT CHECKED` with the reason. Do not ask the user to hand-draw a model.
   If the user says the part uses two materials or filaments, or the 3MF holds several objects meant for different materials, do not slice it as one: run `slice_check.sh MODEL --filaments petg,pla-interface` (it exits 5 by design) and give `NOT CHECKED - dual material is verified in the Bambu Studio preview`.
2. Run both passes with the slicer check from the `bambu-studio-x2d` skill (`scripts/slice_check.sh`, command shape in its "Running the headless check" section). Use the material and nozzle given, `--material petg` for PETG. Run one pass at a time with a Bash timeout of at least 300 s, and do not retry a failed run in a loop.
3. Take the verdict from the `nosupport` pass plus the span rule in the `fdm-part-design` skill. Name the widest flat span you checked, say how you measured it (from the design dimensions or the model's own coordinates; never from `support_xy`), and compare it with the limit the rule gives. The `support` pass is informational only: report where support would go and whether it sits inside the feature, not whether the part fails.
4. Exit codes: exit 5 (dual material) gives `NOT CHECKED`. Exit 2 or 4 (slicer, profile or model error) gives `NOT CHECKED` with the error text only if it happened before the nosupport line was printed. If the nosupport line already printed and the support pass failed, the verdict comes from the nosupport pass (report the support pass as not run). Never guess a verdict.
5. Reply in this shape, in the user's language, with Bambu Studio setting names kept in English:
   - Verdict line, first line of the reply, in one of these forms:
     `<model>: OK - widest flat span <n> mm against the 30 mm limit (<how measured>)`
     `<model>: FAILED - <floating cantilever warning text | widest flat span <n> mm against the 30 mm limit (<how measured>)>`
     `<model>: NOT CHECKED - <reason: no file, exit code and error text, dual material, or span not measured>`
     Measure the span from the design dimensions you know (Fusion sizes, the user's numbers) or from the model's own coordinates (STL/3MF vertices). `support_xy` is the support footprint plus brim, not the part span; use it only on the Support line, to locate the feature. If the slicer ran clean but the span cannot be measured, the verdict is NOT CHECKED with that reason; still report the warning. Keep OK and add "near the limit" when the span is 25 mm or more (the rule: OK up to 30 mm, above 30 mm FAILED, an estimate). Never invent a span.
   - Warning: the `nosupport` warning text, or "none" when it is empty.
   - Support: "only if enabled" with its location (`support_xy` against the part size), or "none".
   - Time and grams from the `nosupport` pass.
   - Settings: the print-setting rows from the `bambu-studio-x2d` settings map that apply to this model and material, in the `Tab -> Section -> Setting | value | why` form.
   - Limits: what the check cannot see (bridge sag, surface quality, fit tolerances, warping, dual material), as the `fdm-part-design` skill lists them.
