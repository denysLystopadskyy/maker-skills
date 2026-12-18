# Multicolour and dual-nozzle GUI traps (Bambu Studio on the X2D)

Load this when a multi-part or multi-colour 3MF is opened in the Bambu Studio GUI, when the Filament Grouping window shows the wrong nozzles, when the Preview looks odd, or when purge or time is higher than expected. Headless dual material is `NOT CHECKED` (exit 5); everything below is read in the GUI Preview. Labels as in `wiki-notes.md`: **wiki** (tag W1-W16 there), **project** (seen on the user's X2D, Studio 02.09), **est**.

## Symptom, cause, action

| Symptom | Cause | Action |
|---|---|---|
| Multi-part 3MF imports as one colour; every part shows filament 1 (project) | The importer gives each part the default filament | Assign every part: Object list, or right click -> filament, or select the part and press 1-9 (wiki W15). Expand the object first if the parts are nested under it. Never press Arrange on a registered multi-part model; move all parts together as a group (project) |
| After Slice, Filament Grouping puts all filaments in Main nozzle (project) | Automatic Filament-Saving or Convenience grouping, not your layout (wiki W9: it minimises flush, or follows the AMS contents) | Open Filament Grouping -> **Regroup filament** -> **Custom**, move the filament for the other nozzle across (here: grey to the Auxiliary/right nozzle), slice again (wiki W9, W11). Or pick Custom in the Slice button's floating window before slicing |
| "Set to Optimal" in the grouping window (user-reported, mechanism unverified) | Probably the automatic Filament-Saving grouping (W9) | Do not press it after a hand layout: the user reports it can move filaments back. After every re-slice read the grouping window again. Several plates: the floating-window strategy overrides per-plate grouping (W9); to keep one plate on Custom use the single-plate view |
| Slicer error about a filament outside its nozzle's area | The part, a painted or embedded colour area, a modifier, a height-range filament, flush into infill or support lands where that filament's nozzle cannot reach (wiki W10, H2D page, same logic on X2D) | Move the model so every part of that filament is inside the nozzle's area (right nozzle X >= 20.5, see `x2d-dual-nozzle.md`), or switch off flush into infill for that object |
| Many small white dots on the surface in Preview | They are the seams overlay: the start and end point of each closed contour on the layer (wiki W3) | Not a defect and not geometry. A relief has many contours, so many dots. Turn the Seams item off in the Preview legend to confirm (check the label in your version) |
| Purge or time is large for a colour that covers about 1% of the area | Waste follows the **number of layers that contain the colour**, not its area. Each layer with k filaments costs k - 1 changes or switches (wiki W8; tower depth also grows with the changes per layer, W7) | Making the colour smaller does not help. Count changes: layers per band times (colours on the nozzle in the band - 1) plus switches. Cut layers where the colour sits next to others (fewer, taller bands), or keep it on its own nozzle so it costs switches, not flushes. Read the Preview for grams |
| Waste is high with changes only near the top | The prime tower must reach the last change; the foundation is clean filament (wiki W8: 14.76 g vs 9.05 g) | Put the colour changes low if the design allows |
| Light or thin-walled relief shows odd colour inside | Flush into infill coloured the infill; it shows through light colours and few wall loops (wiki W8) | Switch off Flush into objects' infill for that object, or keep 3 or more wall loops |
| Adaptive / variable layer height looks attractive on a relief | Smoother slopes (wiki W12), but see below | Do not use it on a relief that has a precise flat slab or lock features (project judgment). Use one fixed layer height |
| Single-colour parts stacked as the colour plan (project judgment) | Looks cheaper in purge | Not a substitute for colour by height plus inlays: see `fdm-part-design/references/multi-material.md` |

## Why not adaptive layers on a precise relief (project judgment, backed by wiki facts)

- The slab, tab heights and pocket depth were designed and coupon-tested on one layer height. Variable layers move the layer boundaries and change bridges, overhangs and fit. Coupons then no longer predict the part.
- With several objects and colours the prime tower needs identical variable layer height on all objects (wiki W12), and more layers mean more colour changes (W8).
- Colour bands are set per layer range: if the layer stack moves, the band edges and the change count move too.
- `print-guide` of the Madeira project still lists variable layer height 0.08-0.2 as an option for the map; the lock part was not tested with it. Treat it as untested, not as approved.
- If smoother slopes are wanted: fix the layer height lower for the whole object (the Madeira process used 0.12), and re-run the coupons at that height.

## Preview checklist for a multicolour or dual-nozzle file (read in the GUI, verdict stays NOT CHECKED headless)

1. Colour by filament: every part has its colour; thin lines (red trails) do not vanish on slopes.
2. Grouping: each filament on the intended nozzle; no filament forced to Main only by the automatic mode.
3. No warning about a filament outside its nozzle's area; the prime tower is inside the area of every nozzle that uses it and does not touch the part.
4. Seams overlay: dots are seams; look at tab faces, teeth and mating faces for a seam or a blob and paint it away if needed.
5. Write down time, grams per filament, purge and prime tower size; compare with the estimate (`x2d-dual-nozzle.md`).
6. Layer count of a small feature: a 0.6 mm feature is 3 layers at 0.2 and 5 layers at 0.12.
