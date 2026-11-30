# Bambu Studio settings map (X2D)

Labels: **UI-verified** = the path was checked in the user's Bambu Studio (Bambu Studio 02.09). **key-verified** = the setting key exists in the X2D process or filament profile JSON (`0.20mm Standard @BBL X2D`), so the setting exists, but the exact tab and label were not checked: say "check in your version". **est** = estimate or general practice, not a Bambu spec.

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
| Quality -> Seam -> Seam position | aligned | aligned | rear or aligned; hide on a non-visible edge |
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
