---
name: bambu-studio-x2d
description: Use when slicing or configuring a print in Bambu Studio for a Bambu Lab X2D - which setting to change and where (walls, infill, layer height, elephant foot, supports, brim, plate type), cheap PLA test print vs final PETG print, drying filament, dual material or dual nozzle setup (support interface filament, prime tower, which colour goes on the left or right nozzle, AMS plus external spool, nozzle switch vs filament change cost, Filament Grouping and Regroup, purge or flush cost, white dots in the Preview), precise-fit settings (XY hole or contour compensation, elephant foot, seam, wall order, adaptive layer height), or when a model file must be checked for supports and slicer warnings headless before printing. Not for design decisions (orientation, bridge rules, fits, material choice) and not for modelling in Fusion.
---

# Bambu Studio on the X2D: settings and the headless check

You own two things: the exact place of every slicer setting, and running the headless slice check. Design rules, the verdict contract (`OK` / `FAILED` / `NOT CHECKED`) and the span rule live in the `fdm-part-design` skill; use them, do not restate them. Never send a job to a printer.

## Language

Reply in the language the user writes in. Keep Bambu Studio UI names, tab names and setting names in English exactly as the app shows them (the user reads the app in English). Never translate a setting name.

## Settings answer shape

Give settings as table rows, one per setting, in the form `Tab -> Section -> Setting | value | why`. No prose-only advice. Use the full map in `references/settings-map.md`. Anything not marked verified there: say "check the exact label in your version". Never invent a preset name or a setting; the two presets below are suggestions to create, a fresh install has only Bambu's system presets.

Two working presets (details in the map):

| Preset | Use | Core values |
|---|---|---|
| `PLA test (economy)` | cheap test of fit and geometry | Layer height 0.2 (keep: coarser layers change bridges, overhangs and fit), Wall loops 2, Top/Bottom shell layers 3/3, Sparse infill 10% Gyroid, Elephant foot compensation 0.15 |
| `PETG final` | the real part | starting points in the map, tune after a test |

Cheap means fewer walls, less infill and a smaller test piece (cut to the feature that matters, see `fdm-part-design` coupons), never a coarser layer.

## Running the headless check

Run it before you say a model will print without supports or with no warnings. Reasoning gives a design judgment, labelled as such.

1. Need a model file (.stl / .3mf / .obj). No file: verdict `NOT CHECKED` and give the command for later. Do not ask the user to hand-draw one.
2. Run (plugin root is the folder that holds `skills/`):

```bash
bash "${CLAUDE_PLUGIN_ROOT}/skills/bambu-studio-x2d/scripts/slice_check.sh" MODEL.stl --material pla --nozzle 0.4
```

   `--material petg` for PETG. `--pass nosupport` or `--pass support` runs one pass when only one is needed (each pass is one slicer launch). Paths with spaces and non-ASCII are fine. Never invent a process, machine or filament preset; the script resolves the real X2D profiles. It never talks to a printer. Run it with a Bash timeout of at least 300 s, one pass at a time. Do not launch the Bambu Studio binary yourself and do not retry a failed run in a loop: every slicer crash opens a dialog on the user's screen.
3. Read two lines, one per pass:
   - `PASS=nosupport`: `warn` is the slicer warning ("" when none). A "floating cantilever" warning means the part rests on a point: `FAILED`, re-orient or move the feature (see `fdm-part-design`).
   - `PASS=support`: informational. `support_layers`, `support_z`, `support_xy` (`WxD@x0,y0` in mm) show where support would go if enabled. Compare `support_xy` with the part size and the feature: support limited to the slot or feature area (width about the feature width plus a brim) means "supports only inside the slot if enabled"; support the size of the whole part means something else is overhanging.
   Example, slot 25 mm wide at the ceiling, PLA 0.4: `PASS=nosupport warn="" support_layers=0` and `PASS=support support_layers=21 support_z=0.2-4.2 support_xy=32.5x68.2@122.0,88.9` in a 60 x 70 mm part. Say it as: "no warnings; supports only inside the slot if enabled" (32.5 mm wide is the 25 mm slot plus a brim, not the 60 mm part), 21 min, 15 g, then the verdict and the limits of the check.
4. Report in this shape: warning (none or text), support only if enabled and where, time and grams, then the verdict from `fdm-part-design` (nosupport pass plus the span rule: OK up to 30 mm, from 25 mm "near the limit", above 30 mm FAILED, an estimate; a clean pass does not clear a long bridge), then what the check cannot see.

| Exit | Meaning | Say |
|---|---|---|
| 0 | both passes done | the reading above |
| 2 | missing slicer, profile, model, bad usage, unsupported nozzle | `NOT CHECKED` with the error text |
| 4 | slicer error or crash; nozzle 0.6 is a known limitation; `cannot create temp dir` in a restricted shell | `NOT CHECKED`, error text; for the temp dir case run once from a writable directory, otherwise no retry loop |
| 5 | dual material requested | `NOT CHECKED`, see below |

PETG runs through a workaround that copies the textured-plate temperature into the cool-plate field. It is a geometry check only; the G-code is never printed and the temperatures are not a PETG recommendation.

## Dual material: GUI only, headless is NOT CHECKED

Bambu Studio CLI 02.09 crashes on a support interface filament with two filaments, so `slice_check.sh --filaments a,b` stops with exit 5 and `NOT_CHECKED` before the slicer starts. Never try to work around it. Verdict for any dual-material setup: `NOT CHECKED`; the user verifies in the Bambu Studio preview.

Typical setup, PETG part with a clean overhang or slot ceiling: PETG on nozzle 1 as the part, PLA on nozzle 2 as the support interface, support on, prime tower on. Rows:

| Tab -> Section -> Setting | Value |
|---|---|
| Support -> Support -> Enable support | on, type per the part |
| Support -> Support -> Support/raft interface filament (check the exact label in your version) | the PLA filament (nozzle 2) |
| Prime tower (enable) | on (check in your version which tab holds it; key `enable_prime_tower`) |

Then: assign each filament to its nozzle in the Prepare filament list, slice, read the preview (interface layers, tower, time, grams, purge). Why PLA under PETG and what it costs: `fdm-part-design/references/multi-material.md`.

## Dual nozzle: which nozzle for which colour

Nozzle 2 (right, auxiliary) is a remote extruder: 3 mm retraction on PLA Basic, manual Flow Dynamics K, 200 mm/s and 1000 mm/s^2 ceiling, and Bambu steers fine detail to nozzle 1. A nozzle switch needs no flush but still needs the prime tower. Put the finest-feature colour on nozzle 1 and count changes per layer band before choosing; full facts, evidence labels and the layout method are in `references/x2d-dual-nozzle.md`. Verdict stays `NOT CHECKED` (headless cannot slice dual).

## Precise fits and multicolour GUI traps

Wiki-sourced facts (XY compensation, elephant foot, seam, wall order, prime tower, flush, grouping, layer height, ironing) with URL tags and read date: `references/wiki-notes.md`. Symptom to action table for multi-part imports, wrong grouping, white dots, purge cost and adaptive layers: `references/multicolour-gui-traps.md`. Short form:

- Multicolour GUI order, give all steps whenever the user reports "all parts are filament 1" or a wrong grouping: (1) assign a filament to every part of a multi-part 3MF (object list, right click, or keys 1-9; the importer gives every part filament 1), no Arrange, move the parts as a group; (2) slice, then Filament Grouping -> Regroup filament -> Custom and move the filament for the other nozzle across; (3) after every slice read the grouping window again. Do not press "Set to Optimal" after a hand layout (user-reported to undo it; the mechanism is unverified, probably the automatic Filament-Saving grouping).
- White dots in the Preview are the seams overlay, not a defect.
- Purge follows the number of layers that contain a colour (k colours on a layer = k - 1 changes), not the colour's area.
- Adaptive layer height: not on a part with a precise flat slab or lock features; one fixed layer height, the same as the coupons.
- Fit parts: XY hole and contour compensation stay 0 unless calibrated on the final profile; coupons and final part use the same process (list in `fdm-part-design/references/retention-locks.md`).

## Many colours from few spools (flat prints)

Layered colour mixing for flat, face-down prints (coasters, logos, pictures), not reliefs: `references/layered-colour-mixing.md` (from one video, unverified).

## Plate type and drying

Plate type is set per plate at Prepare -> Plate type. PETG HF has no cool-plate temperature in the X2D profile, so it is not for the Cool Plate; use the textured plate. Drying is estimates, not Bambu specs: see the map. A wet filament (stringing, popping, rough surface) invalidates any print-quality conclusion from a slice.

## Red flags

| Thought | Counter |
|---|---|
| "Cheaper means 0.28 layers" | Keep 0.2. Save on walls, infill, size. |
| "Support pass shows support, so it fails" | The support pass is informational. Verdict is the nosupport pass plus the span rule. |
| "Let me run the slicer binary once more" | Use `slice_check.sh` only, once per pass. No probing, no loops. |
| "Dual check, I'll try the CLI" | Exit 5 is by design. Say `NOT CHECKED`. |
| "Fewest purge grams wins, so the detail colour goes on nozzle 2" | Nozzle 2 is the weaker nozzle for detail. Weigh purge against risk to the finest feature (`references/x2d-dual-nozzle.md`). |
| "Two nozzles means no prime tower" | Switching skips the flush, not the priming. Keep the tower on. |
| "Grouping is wrong, press Set to Optimal" | Reported to undo a hand layout (probably the automatic grouping). Use Regroup filament -> Custom and move the filament by hand. |
| "Make the red smaller to cut purge" | Purge follows the layers that contain red, not its area. Count changes per layer. |
| "Those white dots are a broken mesh" | Seams overlay. Toggle Seams off in the Preview legend to see. |
| "Variable layer height for smoother slopes" | Not on a part with a precise slab or lock. Fixed height, same as the coupons. |
| "I will translate the setting names" | UI names stay English. |
| "The label is probably this" | Not in the map as verified: say "check in your version". |
