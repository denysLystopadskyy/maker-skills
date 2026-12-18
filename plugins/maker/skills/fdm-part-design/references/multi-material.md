# Multi-material (dual nozzle, AMS) design notes

Load this when a design uses two filaments or colours: PLA interface under PETG, TPU inserts, colour text, multi-colour logos. Labels: **src**, **est**.

## Headless check is NOT_CHECKED: use the GUI

- `slice_check.sh --filaments a,b` (two entries) does **not** slice. It prints `PASS=dual status=NOT_CHECKED` and exits 5. The Bambu Studio CLI 02.09 segfaults on a support interface filament with two filaments (src: tests/protocols/slice-baseline.md in the GitHub repo).
- Verdict for any dual-material design is **NOT CHECKED**, never OK. Tell the user to open the model in Bambu Studio, assign the filaments, slice, and read the preview (support interface, purge/prime tower, filament changes, time and grams).
- Do not propose editing a Bambu process or machine preset to make the CLI work. Never invent presets.

## PLA as a support interface under PETG

- Idea: print the support interface layers in a different filament that does not bond to the main part, so supports peel off cleanly. PLA interface under PETG releases better than PETG on PETG (est, general practice: dissimilar-material interfaces are the documented reason the slicer has a separate support interface filament; verify in the preview).
- Applies where a flat overhang or bridge of PETG is unavoidable (for example a dovetail ceiling of 50-100 mm). The visible surface under the support gets a clean finish.
- Cost: filament changes, purge waste, a prime tower, longer time. Count the waste in the plan (below).
- Pair with an interface gap of 0.1-0.2 mm or the slicer default, est; check in the preview.

## TPU inserts and soft parts

- TPU does not bond reliably to PLA/PETG on a flat interface (est). Make a mechanical lock: dovetail, undercut, through-holes the TPU fills, or a snap rim.
- TPU on the X2D: nozzle 1 (left, direct drive) only; the X2D wiki says the right auxiliary extruder cannot print TPU. Bambu's TPU for AMS can go in an AMS on nozzle 1; softer TPU 95A and below wants an external spool on nozzle 1.
- TPU feet or gaskets: minimum wall 1.2 mm (est), 2 or more perimeters, slow print speed.

## Colour text, logos, inlays

- Text and logos in a second colour: the colour layer must be at least 0.2-0.6 mm thick (1-3 layers, est) and touch the body over its full area. The letter height is at least 1 mm for readable text (general practice).
- Use filament changes by layer (a single colour change at one height) when possible: one change costs far less than a full multi-colour face.
- Embossed text colour on the top face; on a vertical face every layer needs a change.
- Prefer a flush recessed inlay with a mechanical key over a painted-on layer when the text needs to survive wear.

## Topo / relief with colour bands (src: Madeira relief map project)

- Bands by height: one colour per layer range means each layer holds exactly one AMS colour, so the whole print has only a few filament changes (about one per band boundary, est; confirm in the slice preview), not a purge per layer.
- A second colour on the Bowden (second) extruder costs extruder switches, not flushes, as long as it stays on its own extruder (est), but the prime tower is still needed. Bambu rates nozzle 2 "slightly lower" for detail, so keep fine features (lines under 1.5 mm, small icons) on nozzle 1 and give nozzle 2 a colour with large areas; see `bambu-studio-x2d/references/x2d-dual-nozzle.md`. Features printed by the Bowden (second) extruder must lie at X >= 20.5 mm, see the Build volume row in `fdm-part-design`.
- Use PLA for the red marks on a PLA relief. PETG does not bond to PLA: a PETG mark on a PLA print peels off (est, from the Madeira project; confirm with a test piece).
- Markers (icons, numbers) follow the relief: terrain height plus about 0.6 mm, keyed about 0.4 mm into the surface. Do not flat-top them at "max terrain + 1 mm": on slopes at x2 vertical exaggeration flat tops became 3-6 mm pillars. Prominence comes from colour, not height.
- Multi-body text in Fusion: each glyph exports to 3MF as a separate object. A Fusion Join of disjoint bodies is a no-op and leaves them separate. Merge them by rewriting the exported 3MF into one object (many shells), or export one mesh, so Bambu Studio sees one part.

## Colour by height with inlays beats stacking single-colour parts

Printing each colour as its own part and stacking the finished parts looks cheaper on purge but is not a substitute for one object with colour by height plus inlays (the Madeira relief project's decision; the reasons below are design reasoning, est, not tested):

- Registration: separately printed parts do not register to each other on a sloped relief; one multi-part object keeps every colour in the same coordinates.
- No bond: stacked parts need glue or pins, and the first-layer flare of each part leaves a gap at every joint.
- The colour boundary on terrain is a slope, not a vertical step: a single-colour slab cut along it ends in a thin wedge that does not print (knife-edge rule).
- Fine marks (trails, icons) need to be keyed into the surface of the same object; a separate part cannot be keyed that way.
- Purge is not saved the way it looks: waste follows the layers that contain a colour (k colours on a layer = k - 1 changes, Bambu wiki "Reduce Waste during Filament Change", read 2026-12-18). Height bands keep most layers single-colour; only the layers with a mark add changes.

If purge is the problem, cut layers where colours sit together, keep the colour on its own nozzle, or read the Preview (`bambu-studio-x2d/references/multicolour-gui-traps.md`).

## Purge and cost

- Each filament change purges. Bambu multi-material prints produce waste (a purge tower and flushing; several grams per change, est; the real number comes from the slice preview).
- A part with 100 colour changes can waste more filament than the part itself (est). Reduce changes: group colours by layer, use one colour change per height, shrink the prime tower, and use the nozzle-per-filament feature of the dual nozzle where each filament stays on its own nozzle.
- Report purge/time/grams from the GUI preview when quoting a cost; do not guess.
