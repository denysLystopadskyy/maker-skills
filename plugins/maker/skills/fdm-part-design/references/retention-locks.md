# Retention lock: rear lip plus snap tabs for a plate in a pocket

Load this when a flat plate (map tile, lid, card, panel) must sit in a pocket and not lift out, with no magnets or glue, and must come out again with a thin blade. Source: the Madeira relief map project ("tile lock B", spec and coupon C2 v3, December 2026). Labels: **sim** = one 2D simulation from that project (tile 220 x 115 mm, 3 mm slab, PLA, E taken as 2500 MPa, an estimate); **printed** = the user printed the full-size coupon and reported good quality (click, hold and open slits were asked for; the measured values were not recorded); **est** = estimate, not measured.

## Lock B: the geometry

| Part | Value | Note |
|---|---|---|
| Rear lip (base) | 45 degree underside, overhang `LIP_L` = 2.0 mm at the top face, full pocket width | The 45 degree underside prints without support |
| Rear bevel (plate) | 45 degrees, `LIP_L` + 0.2 mm, cut as a bounded prism only in the top 2.2 mm of the slab (z = slab - 2.2 to slab) | Must remove background only: assert that no relief, mark or text lies within the bevel plus margin of that edge |
| Snap tabs (base) | 2 cantilever beams in the front wall at 1/4 and 3/4 of the width; length 15.0, thickness `TAB_T` 1.2, full base height | The beam runs along the wall and bends in the layer plane |
| Tab face | `TAB_PROUD` 1.1 mm proud of the pocket wall; plate play in that direction 1.0 mm | Preload = 1.1 - 1.0 = 0.1 mm |
| Tab release | U cut: slot `TAB_SLOT` 1.0 behind the tab, 1.0 end slit, 1.0 slit under the tab front at z 0-2 | The tab must not touch the floor |
| Tooth | 0.6 mm proud, 0.6 mm tall, 45 degree lead-in on top, flat retaining underside, 12 mm long, 0.5 mm clear of the end slit | |
| Plate notch | above each tooth: tooth + 0.5 mm release gap deep, 0.7 mm tall, tooth length + 1.0 long | The 0.5 gap is where the blade goes |

## Rules found

| Rule | Value | Why | Label |
|---|---|---|---|
| Lip longer than slot | `LIP_L - TAB_SLOT >= 0.8` mm. 2.0 - 1.0 = 1.0 passes; 1.5 - 1.0 = 0.5 FAILED | A 45 degree lip pushes the plate forward when someone lifts it; the tabs flex until they bottom out in the slot and the lock gives way | sim (the mechanism is geometric; the 0.8 margin is from this simulation) |
| Slot wider than tab travel | `TAB_SLOT` above the maximum tab deflection plus first-layer elephant-foot loss. Max deflection 0.35 / 0.70 / 0.90 mm for a plate -0.35 / nominal / +0.2 mm; 1.0 is the floor | A slot that is too narrow closes and fuses the tab | sim; the coupon decides |
| Tab strain | L 15, t 1.2, deflection 0.7: strain 0.56%, about 1.1 N per tab. Standard formula in `snap-fits-and-hinges.md` gives the same | PLA tolerates about 1-2% for a snap (general rule). Single use for PLA | sim, est |
| Preload | 0.00 to 0.30 mm over that size range; with a shrunk plate the tooth still covers it | Preload holds the plate against the rear wall | sim |
| Text or marks near the slot | at least 0.8 mm from the slot; measure the real bounding box in CAD | A slot next to lettering cuts into the legend | project |
| Slot and tooth printed open | slot, slits and the underside of the tooth must print open; check on the coupon | A 1.0 mm slot through the first layer is where elephant foot closes it | est |

## Process rules for a fit (what to copy from the final part to the coupon)

- XY Hole Compensation and XY Contour Compensation: 0 on both, until calibrated with the wiki procedure on the final profile (`bambu-studio-x2d/references/wiki-notes.md`). Do not use them to tighten a fit by feel: they move every wall including the slot and the tab thickness.
- Same process preset for coupon and final part for everything that sets geometry: layer height, elephant foot compensation, XY compensation, wall generator and order, nozzle, filament line (same PLA family), plate type, speed. Cheaper coupons cut size and infill only. Wall loops for a snap tab: use the final part's value (open question: not tested whether it changes the fit).
- Elephant foot: keep the compensation on (the slits go through the first layer) and chamfer the bed-side edges 0.3-0.5 mm (0.4 on the plate coupon).
- Seam: check the Preview; a seam or blob on a tab face or tooth sits exactly at the fit. Paint it away or move it to a non-mating face. Nearest and Aligned prefer corners.
- Wall order: keep inner/outer for the 45 degree lip (wiki: better overhangs).
- Colour does not matter, material does: a PLA Basic coupon in another colour predicts a PLA Basic part (est). A PETG final part needs a PETG coupon.

## Verification ladder before the real print

1. Numbers: the lip/slot rule, tab positions inside the wall away from side ribs, the simulation at plate size -0.35 / 0 / +0.2 (deflection below `TAB_SLOT`, lip cover at least 1.0).
2. CAD: unhealthy bodies 0, volume delta of every cut, point probes (lip solid, void under the lip, slot void, tab solid), a 3D insertion sweep at the simulated poses, text-to-slot clearance.
3. Headless slice, `--pass nosupport`, one per file: coupon base, coupon plate, full base. Expect `warn=""` and `support_layers=0`. A multicolour part is `NOT CHECKED`.
4. Full-size fit coupon, below. The slicer cannot see the click, the hold, or whether the slit printed open.

## Full-size fit coupon (pattern)

A slice through the real geometry at full depth and full height with a floor: one tab, two side walls with their ribs, the rear lip, about 10 mm of the front strip, 58 mm wide outside (50 inside). The plate coupon is the real 3 mm plate, 49 mm wide at full depth, with the bevel, one notch and the 0.4 bottom chamfer. At 0.2 mm layers the two parts took about 30 and 18 minutes (slicer, PLA). A thinner-tab variant (`TAB_T` 1.0) only if the first tab feels too stiff.

Test and report: insertion (rear edge under the lip, press the front until the tabs click), click on each tab, lift the coupon by the plate (it must hold), removal with a thin flat blade in the release gap, slit and slot open, no seam or blob on the tab. Say which of these were not tested.
