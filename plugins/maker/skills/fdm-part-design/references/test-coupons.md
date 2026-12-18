# Test coupons

A coupon is a small, fast print that answers one fit question before the full part is printed. Load this when the part has a press fit, sliding fit, insert hole, snap, thread, lid or any dimension that matters to within 0.5 mm. Labels: **src**, **est**.

## When to print one

- Always for the first print of: peg-in-hole, dovetail slide, heat-set insert hole, nut pocket, lid/rim, magnet pocket, snap hook, hinge pin, and any connector opening.
- Skip it only when a fit is not critical (a decorative bump) or the same printer, material, nozzle, layer height and orientation already passed.

## Boundary coupon recipe

1. Pick the target dimension D (for example a peg for a 42 mm ID ring: aim for 41.0-41.6 mm).
2. Print 3-5 short copies of the feature with diameters stepped 0.1-0.2 mm around D, for example 41.0 / 41.2 / 41.4 (est steps).
3. Make them 5-10 mm long (the feature depth), not the full length.
4. Label each coupon with its value by engraving or by number of dimples (a physical label, not a sticker).
5. Print with the **same** material, nozzle, layer height, orientation and speed as the real part.
6. Test the fit and choose: tight but assembling by hand (press), or smooth (slide). Put the chosen value back into the model (use a user parameter in Fusion) and say which one was chosen.

## Clearance targets (start values, est; verify with the coupon)

| Fit | Clearance per side (0.4 mm nozzle, PLA) |
|---|---|
| Press (needs force) | 0.00-0.10 |
| Snug sliding | 0.15-0.25 |
| Free sliding / drawer / peg in ring | 0.2-0.5 |
| Print-in-place gap | 0.4 or more (0.8 total; a common general-practice figure puts the fuse threshold at 0.76 mm total) |
| Loose / bolt clearance | 0.3-0.5 (bolt: hole = bolt + 0.3-0.5) |

PETG: add about 0.1 mm (est). Fine nozzle (0.2): the same clearances work, the surface is cleaner. Elephant foot: the first 0.2-0.6 mm is squashed wider on the bed face (pegs grow, holes and slots shrink), chamfer the bed-side edge 0.3-0.5 mm.

## Thin coupon for insert, nut or magnet pockets

- Strip with 5 holes, 0.1 mm steps. Press the real insert, nut or magnet in. Choose the hole that holds it with firm hand pressure.

## Full-size fit coupon (for a snap, lip or tab lock)

A boundary coupon of a peg does not test a lock. For a lip plus snap tabs print a slice of the real geometry at full depth and height with a floor (one tab, the side walls, the lip, a strip of the front wall) and the real mating plate, cut to the same width. Same process as the final part: layer height, elephant foot compensation, XY hole and contour compensation (0 unless calibrated), wall generator and order, nozzle, filament line, plate type. Economise on infill and width only. Details, rules and the report list: `retention-locks.md`.

## Reporting

After the coupon, tell the user the exact value chosen and the dimension in the model that changed. Never say the fit "will work" before the coupon has been printed or the same fit has been measured on this printer.
