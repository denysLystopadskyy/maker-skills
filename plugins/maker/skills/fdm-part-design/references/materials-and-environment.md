# Materials and environment

Load this when the part sees heat, sun, water, chemicals, a constant load, or when someone asks PLA vs PETG vs ASA. Labels: **src**, **est**.

## Temperature table (what each material can live at)

| Material | Glass transition / softening | Notes |
|---|---|---|
| PLA | Tg about 55-60 C (general practice, commonly quoted); HDT at 0.45 MPa about 55-60 C (estimate, vendor datasheets) | Stiff, brittle, creeps and sags near 50 C under load. |
| PETG | Tg about 80 C (estimate); HDT at 0.45 MPa about 70 C (estimate, vendor datasheets vary) | Tougher than PLA, creeps less, more stringing, welds to PLA interface layers poorly. |
| ASA / ABS | Tg about 95-105 C (estimate); HDT about 90 C (estimate, vendor datasheets vary) | UV stable (ASA). Warps: needs an enclosed chamber and a brim. |
| TPU | flexible, 85A-95A Shore | Soft inserts, gaskets, feet. |
| PA (nylon) | Tg about 50-70 C, HDT higher with glass or carbon fibre | Absorbs water. Dry before printing. |

Rule: a **sustained** load at a temperature above about 0.8 x Tg(C) (est) is a creep risk. For sustained loads use a margin of 15-20 C below the glass transition, est.

## Creep and relaxation

- Creep = a part under constant load slowly deforms (sags, opens). It runs faster as temperature rises toward Tg. PLA hooks, shelf brackets and clips that carry steady weight in a warm room, car, window sill or near a heat source deform over days to months.
- Short-term numbers (HDT, tensile strength) hide creep. HDT is a short test at a fixed stress; derate for continuous loads (general practice).
- Fix: switch to PETG/ASA, thicker section, fewer unsupported cantilevers, more perimeters, load along layers (mounting-and-loads.md).

## Environments

| Environment | Pick | Why |
|---|---|---|
| Indoor, cool, light load | PLA | Cheap, stiff, prints clean. |
| Warm (hair dryer attachments, radiator, car interior, window in sun, about 45-70 C) | PETG or ASA | PLA is near or above Tg. |
| Outdoor, UV, rain | ASA, or PETG for short exposure | PLA degrades and warps in sun; PETG yellows less. |
| Contact with oils, solvents, detergents | PETG, PA, ASA (check compatibility) | PLA is attacked by some solvents. |
| Food contact | Follow the filament maker's food-safety statement; layer lines trap bacteria. Not a design rule I can certify. | |
| Flexible feet, gaskets | TPU | See multi-material.md. |
| Dishwasher / hot water | not recommended for PLA/PETG; consider PP or a bought part | |

## Printing notes that change design

- PLA: low shrink, tight tolerances easy, cooling-friendly (bridges and overhangs are cleanest). 
- PETG: needs more clearance (est 0.1 mm more than PLA), stringing, strong layers; it sticks to a smooth PEI plate very strongly, so use a glue stick release layer or a textured plate for large flat faces (general practice).
- ASA/ABS: warps; avoid long flat bases, add a brim and corner radii, enclose.
- Moisture: PETG, PA and TPU absorb water; dry the spool or the part prints weak and stringy (general practice).

## When the user did not state the environment

Ask one question: maximum temperature and whether the part carries a constant load. If no answer, pick the PLA/PETG split at 45 C (estimate, same threshold as SKILL.md) and say it is assumed.
