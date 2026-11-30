# Mounting, wall loads and organizers

Load this for wall holders, hooks, shelves, brackets, clips and anything that carries weight.

Labels: **src** = published source named in the line; **est** = estimate, check with a coupon or a real load test.

## Layer direction decides strength

- FDM parts are weakest between layers. Load a hook, tab or clip so the force runs **along** the layers (tension across layers is where it breaks). (general practice: FDM parts are anisotropic.)
- A cantilever tab that bends about a horizontal axis should lie **flat** in the layer plane (the bend runs along the layer lines), not stand up on the bed.
- Rule of thumb: print the part so the thin bendy feature is long in X or Y, not tall in Z. (est)

## Walls, perimeters, infill for load

- Wall thickness in multiples of the line width: 0.4 mm nozzle gives about 0.42-0.45 mm lines, so 0.8 / 1.2 / 1.6 mm walls. Free-standing wall minimum 2 x nozzle = 0.8 mm. (general practice, see SKILL.md rule table.)
- For load-bearing parts add perimeters (4+ walls, est) before adding infill. Perimeters carry more than infill per gram.
- Fillet inside corners where a tab meets a body: radius at least 1-2 mm, est. A sharp inside corner is a crack start.
- Never rely on a single-perimeter thin web for load.

## Screws into a wall and into the part

- Wall fixing is the wall's job: use the anchor and screw that match the wall (plasterboard, brick, wood). The printed part only has to spread the load.
- Screw head pocket: counterbore deeper than the head height + 0.5 mm; countersink angle matches the screw (90 degrees for metric flat-head, est). Keep 2 mm or more of material under the head, est.
- Keyhole slot for a hang-on mount: the big end = head diameter + 0.5 mm clearance, the slot = shank + 0.4 mm, est. Print the keyhole so the head ledge is in the layer plane (printed with the keyhole face up or down), not standing on edge.
- Slotted holes (not round) for mounting screws give 1-2 mm adjustment against wall errors. (est)

## Hooks, shelves, organizers

- Hook tip: leave a lip of at least 10 percent of the hooked item's width, est, and round it so it does not wedge.
- Shelf lip or bin front that tilts: add a gusset or a 45 degree chamfer under every horizontal underside, so the shelf prints without support (overhang rule).
- Dividers and slots for tools: slot width = tool width + 0.4-0.6 mm, est. Check one slot with a coupon before printing the whole organizer.
- Magnet pockets: press-fit depth = magnet thickness + 0.2-0.3 mm for a cover layer or leave the pocket open with a pause. Pocket diameter = magnet diameter + 0.1-0.2 mm for a snug fit, est; verify with a coupon (see test-coupons.md).
- Large flat bases warp in PETG/ASA/ABS: round the corners (radius 3 mm or more, est), keep the footprint small or add brim/mouse ears. (general practice)

## Common failure map

| Symptom | Likely cause | Design fix |
|---|---|---|
| Hook snaps at its root | load across layers, sharp inside corner | rotate so the hook curve lies in the layer plane, add fillet |
| Wall bracket pulls out a screw | head sits on a thin skin | thicker boss, washer pocket, more perimeters |
| Organizer slots too tight | no clearance modelled | tool + 0.4-0.6 mm, coupon first |
| Corners lift off the bed | long flat footprint | corner radius, brim, enclosure for ASA/ABS |
