# Bambu Studio settings map (X2D)

Labels: **wiki** = the path is on a Bambu Lab wiki page read 2026-12-18 (tags in `wiki-notes.md`), not checked in the user's build; **UI-verified** = the path was checked in the user's Bambu Studio (Bambu Studio 02.09). **key-verified** = the setting key exists in the X2D process or filament profile JSON (`0.20mm Standard @BBL X2D`), so the setting exists, but the exact tab and label were not checked: say "check in your version". **est** = estimate or general practice, not a Bambu spec.

Profile defaults below were read from the resolved system profile `0.20mm Standard @BBL X2D` (read at runtime from the user's Bambu Studio install; profiles are never copied into this repo).

## Path form

`Tab -> Section -> Setting`. Tabs of the Process settings in Bambu Studio: Quality, Strength, Speed, Support, Multimaterial, Others. Turn on the Advanced toggle next to the Process preset to see every setting. Object-level overrides: right-click the object -> Add settings / Add modifier.

## UI-verified settings

| Tab -> Section -> Setting | X2D default | `PLA test (economy)` | `PETG final` (start, est) |
|---|---|---|---|
| Quality -> Layer height | 0.2 | 0.2 (keep) | 0.2 |
| Quality -> Precision -> Elephant foot compensation | 0.15 | 0.15 | 0.15; raise to 0.2-0.3 if the first layer still flares (est) |
| Quality -> Ironing -> Ironing type | no ironing | no ironing | no ironing; top surface only if it must be smooth |
| Quality -> Wall generator | classic in this profile; Arachne available | Arachne | Arachne |
| Quality -> Seam -> Seam position | aligned | aligned | rear or aligned; hide on a non-visible edge (the wiki names the option "Back": check the label in your version) |
| Strength -> Walls -> Wall loops | 2 | 2 | 3 |
| Strength -> Top/bottom shells -> Top shell layers | 5 | 3 | 5 |
| Strength -> Top/bottom shells -> Bottom shell layers | 3 | 3 | 4 |
| Strength -> Infill -> Sparse infill density | 15% | 10% | 15-20% |
| Strength -> Infill -> Sparse infill pattern | grid | Gyroid | Gyroid |
| Support -> Support -> Enable support | off | per slice_check result | per slice_check result |
| Support -> Support -> Type | tree(auto) | keep unless the check says otherwise | normal(auto) under a flat ceiling you care about, est |
| Prepare -> Plate type (plate selector on the Prepare tab) | per plate | PLA: cool or textured plate | textured plate (PETG HF has no cool-plate temperature) |
| Print (printer calibration) -> Bed Leveling, Flow Dynamics Calibration | - | - | run Flow Dynamics for a new filament |
| Object right-click -> Add settings, Add modifier | - | - | use to change walls or infill for one region |

"Economy" means walls, infill and test-piece size. Do not raise Layer height for a test: bridges, overhangs and fits change with layer height, so the test no longer predicts the final part.

## wiki paths for fit-critical parts (value is the project's choice, est unless noted)

| Tab -> Section -> Setting | Value for a snap or lock part | Why |
|---|---|---|
| Quality -> Precision -> XY Hole Compensation (wiki W1) | 0 until calibrated | Calibrate on the final profile and filament (a hole grows by twice the value); closed holes only. The Madeira project kept 0 and tuned the fit in the model with coupons |
| Quality -> Precision -> XY Contour Compensation (wiki W1) | 0 until calibrated | Outer size only. Same profile for coupon and final |
| Quality -> Precision -> Elephant foot compensation (UI-verified, wiki W2) | 0.15, on for coupon and final | Slots and tab slits go through the first layer. The value is per plate type |
| Quality -> Advanced -> Order of Walls (wiki W4; some items need Developer mode) | inner/outer (default) | Better 45 degree overhangs, e.g. an underside lip |
| Quality -> Seam -> Seam position (UI-verified) + seam painting (wiki W3) | rear/aligned, then check the Preview | Nearest and Aligned prefer corners, which can land on a tab face or tooth; paint the seam away |
| Quality -> Wall generator (UI-verified) | Arachne for fine detail; Classic if Arachne shows discontinuous walls on a tab (wiki W5, W6) | Same generator for coupon and final |
| Quality -> Ironing type (UI-verified, wiki W14) | no ironing on a relief; top surfaces only on a flat top | Ironing helps only on flat tops and adds time |
| Variable layer height (wiki W12; the page does not say where the toggle sits, check in your version) | off for a precise slab or lock | Needs the same setting on all objects for a multicolour prime tower |

Process for coupons: the coupon uses the same process preset as the final part for everything that sets geometry: layer height, elephant foot, XY hole and contour compensation, wall generator and order, nozzle, filament line, plate type, speed. Cheap coupons cut size and infill only. `PLA test (economy)` has Wall loops 2: for a snap tab that carries load use the final wall loops instead (the snap-fit reference asks for 3 perimeters on the beam). Whether the wall count changes the fit was not tested in the Madeira project, which printed coupons with 2 walls and the final part with 3.

## key-verified settings (check the tab and label in your version)

| Setting key | Meaning | Note |
|---|---|---|
| `support_top_z_distance` (default 0.2) | gap between support and the part above | bigger gap = easier removal, rougher ceiling (est) |
| `support_interface_top_layers` (default 2), `support_interface_spacing` (0.5) | interface layers under the part | more layers = smoother ceiling, harder removal (est) |
| `support_filament`, `support_interface_filament` (default 0 = use the object filament) | filament for the support body and for the interface | the dual-material setting; UI label "Support/raft base" and "Support/raft interface" |
| `enable_prime_tower` (default 1), `prime_tower_width` (35) | prime tower for filament changes | needed when two filaments print in one object |
| `wall_filament`, `sparse_infill_filament`, `solid_infill_filament` | filament per feature | assign per feature in the GUI |
| `raft_layers` | raft under the part | alternative to a brim for warping parts (est) |
| `brim_type` (Others -> Bed adhesion -> Brim type; check in your version) | brim around the part | PLA test: none unless the part is tall and thin; PETG: brim for tall or thin parts (est) |
| `skirt_loops` | skirt loops | 0 skips the skirt |
| `bridge_speed`, `bridge_flow`, `detect_thin_wall`, `max_bridge_length` (10 in the headless baseline) | bridge and thin wall behaviour | tuning these does not rescue a long span (see `fdm-part-design`) |

## Dual nozzle and dual material in the GUI

1. Add both filaments in the filament list on the Prepare tab (PETG as filament 1, PLA as filament 2). Assign each filament to its nozzle (check in your version where the nozzle choice sits).
2. Support -> Support -> Enable support: on. Set the support type for the geometry.
3. Support/raft interface filament = filament 2 (PLA). Support/raft base filament: filament 1 to save purge, or filament 2.
4. Enable the prime tower (`enable_prime_tower`).
5. Slice, open the preview: check the interface layers are PLA, the tower size, filament changes, time and grams.
6. Headless check for dual material is `NOT CHECKED` (exit 5). Do not probe the CLI.

## Filament drying (est, not Bambu specs; check the filament's spool label and the Bambu Lab wiki)

| Filament | Dry | Time | Signs it is wet |
|---|---|---|---|
| PLA | about 45-50 C | 4-6 h | popping, stringing, rough surface |
| PETG | about 65 C | 4-6 h | stringing, bubbles, cloudy surface |

Dry before a final print, and before judging bridge or ceiling quality. Keep the spool in a sealed box with desiccant after drying (est).
