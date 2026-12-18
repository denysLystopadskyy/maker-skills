---
name: fdm-part-design
description: Use when designing, reviewing or choosing material for a part that will be 3D printed (FDM) on a Bambu Lab X2D from Autodesk Fusion - wall holders, organizers, brackets, enclosures, clips, hinges, snap fits, retention locks (lip plus snap tabs holding a tile or lid in a pocket), threads, inserts, camera or travel gear - or when asked about print orientation, supports, overhangs, bridges, slots, tolerances, fit or clearance, PLA vs PETG vs ASA, heat, or whether a part will print without supports. Not for Fusion API scripting or Bambu Studio setting paths.
---

# FDM part design for the Bambu Lab X2D

Design the part so it prints right the first time. Printability is proven by a slicer check on the exported model, never by reasoning alone.

## Answer shape

For a design or review of a part, use all five parts. When the question is one decision (material, orientation, a fit), answer only the parts it touches, in this order. Whenever the answer says or implies the part will print, it ends with the verdict. When the reply also carries a `Manual recipe` (see `fusion-design`), the verdict goes just before it.

1. **Orientation**: which face goes on the bed, and the physical reason.
2. **Rule check**: a short table, one row per risky feature: measured value | limit | status. Take values from the model's dimensions, not from a guess.
3. **Fits**: clearance per side for each mating pair, and the coupon to print before the full part.
4. **Material**: pick from temperature and load (materials-and-environment.md).
5. **Verdict**: `OK`, `FAILED` or `NOT CHECKED`, plus what the check cannot see.

## Core rules (general FDM practice; every number is a default to verify, not a Bambu limit)

| Topic | Rule |
|---|---|
| Orientation | Largest flat face on the bed. Load runs along layers, never across them. Thin bendy features lie flat. |
| Overhang | Faces at 45 degrees or steeper from horizontal print without support. Chamfer 45 degrees instead of a flat underside. |
| Bridge | Use the **real unsupported span** (the widest flat ceiling, not the feature depth). The X2D process profile `0.20mm Standard @BBL X2D` has `max_bridge_length = 10` and `bridge_no_support = 0` (read from the sliced G-code header; see tests/protocols/slice-baseline.md in the GitHub repo), so the slicer puts support under any longer bridge when support is on. Practical limit 30 mm without intermediate support (estimate, general practice): OK up to 30 mm, "near the limit" from 25 mm, FAILED above 30 mm. The slicer does **not** warn about a long bridge: a 100 mm slot printed with supports off gave `warn=""` (slot101, see tests/protocols/slice-baseline.md in the GitHub repo). The span rule is yours to apply. Above 30 mm: redesign into narrow spans, change orientation, split the part, or accept support with an interface. Slicer tweaks (slow, cool, thick bridges) do not rescue a long span. |
| Protrusions on the bed face | Never. A bump, boss or rib on the face that sits on the bed holds the part up on a point: it lifts the part off the bed and the first layer fails (a 0.6 mm bump on the bed face made the slicer warn "floating cantilever"). Put the bump face **up**, or move the bump. |
| Round horizontal hole | Up to about 10 mm diameter prints as is. Larger: teardrop it or stand the hole vertical. |
| Walls | Free-standing wall at least 2 x nozzle (0.8 mm for 0.4). Use multiples of the line width. Skin lying in the layer plane (hinge, floor): 2 layers or more. |
| Feature height | A multiple of the layer height. 0.6 mm = 3 layers at 0.2 mm. A feature under one layer is not printed. |
| Elephant foot | The first 0.2-0.6 mm is squashed wider on the bed face (estimate): pegs grow, holes and slots shrink. Chamfer bed-side edges 0.3-0.5 mm, especially slot mouths and mating faces. |
| Retention lock (lip plus snap tabs) | A 45 degree rear lip must be longer than the tab slot: `LIP_L - TAB_SLOT >= 0.8` mm (2.0 with a 1.0 slot passes, 1.5 with 1.0 fails). Slot wider than the tab travel, tab flexes in the layer plane. From one simulation, est; the full-size fit coupon decides. Details in retention-locks.md | 
| Clearance | 0.2-0.5 mm per side for sliding or free fit (estimate, 0.4 nozzle, PLA; add about 0.1 for PETG). Print-in-place gaps start at 0.4 mm or more per side (estimate). Press fits and print-in-place gaps only after a coupon. Table in test-coupons.md. |
| Holes and pins | 1 mm or wider, vertical where possible. Embossed text at least 1 mm high. |
| Sharp edges | Knife edges under 45 degrees thin out: blunt or open them. |
| Heat | PLA softens near its glass transition, about 55-60 C (general practice), and creeps under steady load. Above about 45 C (estimate) or with constant load, use PETG or ASA. |
| Build volume | Check the part fits the printer lying its best way. Say so when the volume was assumed. Single nozzle: 256 x 256 mm, 261 high. Dual nozzle: the second extruder (Bowden, `printer_extruder_id` 2; check the UI numbering in the Bambu Studio GUI) reaches only X >= 20.5 mm (height 256), so features printed by the Bowden extruder must sit at X >= 20.5 (conservative whole-part limit 235.5 x 256 mm). Src: Bambu profile `Bambu Lab X2D 0.4 nozzle.json`, `extruder_printable_area` entry 2 (entry 1: Direct Drive, full 256 x 256, 261 high). |

The rule table is general FDM practice, not a shop's own limits, and the numbers were not individually verified against vendor sources. Slicer-measured values come from the baseline slices recorded in tests/protocols/slice-baseline.md in the GitHub repo; numbers marked estimate are mine; the coupon decides.

## Before you claim it prints: run the slicer check

Never write "prints without supports", "no supports needed", "will print fine" or "will work" until `slice_check.sh` ran on the exported model and reported it. Reasoning gives a **design judgment**; label it that way.

1. Export the part from Fusion as STL or 3MF. If there is no file yet, say so and give the verdict `NOT CHECKED` with the run command to use later.
2. Run (bash, with a Bash timeout of at least 300 s, one pass at a time; plugin-relative path; the plugin root is the folder that holds `skills/`, so go up two levels from this skill's base directory if the variable is empty):

```bash
bash "${CLAUDE_PLUGIN_ROOT}/skills/bambu-studio-x2d/scripts/slice_check.sh" MODEL.stl --material pla --nozzle 0.4
```

   Use `--material petg` for PETG. Never invent a process, machine or filament preset; the script resolves the real X2D profiles.
3. Read the output. **The verdict comes from the `nosupport` pass plus the span rule.** The `support` pass is informational: it shows where the slicer would put support, not whether the part passes (the X2D profile adds support under any bridge above 10 mm, so even a 25 mm slot shows `support_layers=21`).

| Output | Verdict |
|---|---|
| `nosupport` pass `warn=""`, and the widest flat ceiling or bridge is 30 mm or less (from 25 mm say "near the limit"), other rules pass | `OK` |
| `nosupport` pass `warn=""`, but a flat ceiling or bridge spans more than 30 mm with nothing under it | `FAILED`: redesign (narrow spans, re-orient, split) or accept interface support. A clean pass does not clear the span rule: the slicer warns only on floating cantilevers, not on long bridges |
| `nosupport` pass `warn=""` but the widest flat span could not be measured | `NOT CHECKED` (span unknown) |
| `warn` contains "floating cantilever" | `FAILED`: re-orient or redesign (bump or feature on the bed face) |
| `warn` non-empty, not "floating cantilever" | Report the text. `FAILED` if it names a defect in a rule above; otherwise `OK` with the warning listed; if unsure, `NOT CHECKED` |
| `support` pass with `support_layers` above 0 | Informational: `support_z` and `support_xy` show where support would go (`support_xy` is the support footprint plus brim, not the part span). Use it to locate the problem feature |
| exit 4 after the `nosupport` line already printed (the support pass failed) | The verdict needs only the `nosupport` pass: give it, and say the informational support pass did not run |
| exit 5, `PASS=dual ... NOT_CHECKED` | `NOT CHECKED`: dual material is not checkable headless; verify in the Bambu Studio GUI (multi-material.md). Also for any multi-material design, even when only one file is sliced |
| exit 2 or 4 before any `nosupport` line (missing slicer or profile, slicer error, nozzle 0.6 currently fails) | `NOT CHECKED`: report the error text, do not guess |

Verdict contract: `OK` means every checked rule passed (warnings may remain, list them). `FAILED` means a rule or the slicer failed. `NOT CHECKED` means something could not be judged, and it is never a pass.

What the check cannot see: bridge sag and surface quality (the span rule above covers it), dimensional accuracy of fits, tree support removal and surface finish, tolerance stack-ups, residual stress and warping, long-term creep, and anything dual-material. Say which of these matter for the part.

## Red flags and counters

If you are about to write one of these, stop and apply the counter.

| Thought or phrase | Counter |
|---|---|
| "Bambu bridges well, 100 mm is at the edge of what it does" | The profile's `max_bridge_length` is 10 mm and 30 mm is the practical limit (estimate; from 25 mm it is near the limit). A 100 mm span is three to four times past it. |
| "The slicer gave no warning, so the bridge is fine" | The slicer does not warn on long bridges (slot101, 100 mm, `warn=""`). Apply the span rule yourself. |
| "Slow it down, cool the bridge, thick bridges, then sand the ceiling" | Settings do not fix a span that long. Redesign, or plan for support. |
| "Only the ceiling needs help, the rest of the slot is fine" | List every feature in the rule table. The rest passing does not make the part pass. |
| "Yes, supports needed" / "no supports needed" from reasoning only | It is a design judgment. Run `slice_check.sh` or give `NOT CHECKED`. |
| "I'll check it in the slicer later" | The answer you give now is the one that gets printed. State the verdict now, with NOT CHECKED if needed. |
| "Short disc coupons are enough" | A coupon uses the same material, nozzle, layer height and orientation as the real feature, and covers the real mating shape (peg and ring slice, not a washer). |
| "The sim says strain is fine, so the lock is OK" | Strain does not check the lip: compute `LIP_L - TAB_SLOT` (at least 0.8 mm), the slot against the tab travel, then print the full-size fit coupon (retention-locks.md). |
| "Set XY compensation to tighten the fit" | XY compensation stays 0 unless calibrated on the final profile; tune the fit in the model with coupons. Coupon and final part share one process. |
| "Model 41.5 and it should fit" | One guessed diameter is a gamble. Give a range from the clearance rule and a stepped coupon. |
| "The bump is small, it will squish into the first layer" | Never put a protrusion on the bed face. The part rests on the bump. |
| "It is only 60 C, PLA is fine" | 60 C is above PLA's glass transition (55-60 C). Under steady load it creeps. Pick PETG or ASA. |

## Recipes

**Peg or pin into a hole (diameter D).** Clearance 0.2-0.5 mm per side, so the peg is D minus 0.4 to D minus 1.0 (D = 42: 41.0 to 41.6). Print a boundary coupon: 3-5 short pegs, steps of 0.1-0.2 mm (41.0 / 41.2 / 41.4 / 41.6), 5-10 mm long, same material, nozzle, layer height and orientation as the real peg, tried in a slice of the real ring. Pick the step that assembles by hand and write it into a Fusion user parameter.

**Wide dovetail or slot in the bed face.** Report the real ceiling span against the 10 mm profile limit and the 30 mm practical limit. Then offer: narrow slots or ribs of 30 mm or less; turn the part so the slot opens sideways or up; split it; or interface support with the cost to surface finish. Then check the exported model.

**Feature on a large face.** Face with the feature goes up. If both large faces carry features, move one feature, add a 0.3-0.5 mm chamfer, or accept a printed raft/support and say what it costs.

## References (load only what the part needs)

- `references/mounting-and-loads.md`: wall holders, hooks, shelves, organizers, brackets, layer-direction strength.
- `references/threads-fasteners-inserts.md`: screws, heat-set inserts, captive nuts, bolt holes.
- `references/snap-fits-and-hinges.md`: snap fits, living hinges, print-in-place, press and sliding fits, dovetails.
- `references/electronics-enclosures.md`: boards, ports, lids, vents, heat.
- `references/materials-and-environment.md`: PLA/PETG/ASA/TPU/PA, heat, creep, UV, moisture.
- `references/multi-material.md`: PLA interface under PETG, TPU inserts, colour text, purge cost, and why dual material is NOT CHECKED headless.
- `references/test-coupons.md`: the boundary-coupon recipe, clearance table and the full-size fit coupon.
- `references/retention-locks.md`: rear lip plus snap tabs for a tile or lid in a pocket: geometry, the lip/slot rule, process rules for a fit, verification ladder.

Do not add features nobody asked for (no draft, ribs or supports in the model unless the process needs them), and do not shrink a requested feature to make a print go through. If a dimension that changes the result is missing, ask for it; a value you pick instead is a stated assumption.
