# Snap fits, living hinges, press fits, sliding fits

Load this for clips, lids, hinges, dovetails, sliders and anything that bends or slides. Labels: **src**, **est**.

## Cantilever snap fit

- Print the beam **flat**: bend direction in the layer plane. A beam that bends across layers breaks at the first cycle. (general practice)
- Strain limit: keep beam strain below the material limit. Common design strain for snap fits: PETG about 2-4 percent, PLA about 1-2 percent (brittle, so PLA snaps are single use), est; use the datasheet if available.
- Beam length at least 5-8 x its thickness, est. Thicken at the root or use a taper, with a fillet radius of 0.5 x thickness or more at the root, est.
- Deflection d for a rectangular beam: strain = 1.5 x t x d / L^2 (t = thickness, d = tip deflection, L = length). (the standard cantilever snap-fit formula for a constant rectangular section, derived from beam bending.)
- Hook lead-in angle 30 degrees, return angle 60-90 degrees for a permanent clip, est.
- Wall at least 3 perimeters for the beam, no infill reliance.
- PLA clips relax and crack over time. For repeated use choose PETG/ASA, or nylon (PA) for fatigue.

- Lip plus tabs holding a plate in a pocket (45 degree lip, slot, tooth, preload): `retention-locks.md`. The lip must be longer than the tab slot by 0.8 mm or more.

## Living hinge

- PETG or TPU/PP only. PLA living hinges crack. (general practice)
- Hinge skin lying in the layer plane: 2-3 layers, i.e. about 0.4-0.6 mm at 0.2 mm layers. Under 1 layer is not printed at all. (general practice.) Bend axis along the layer lines.
- Make the hinge long (full width) and add a 1-2 mm radius at both transitions, est.
- Print flat, hinge face on the bed, not standing.

## Print-in-place hinges and moving joints

- Start at 0.4 mm or more per side (0.8 mm or more in total) between moving surfaces printed together (estimate). A common general-practice figure is 0.76 mm total as the point below which FDM parts fuse (see tests/protocols/ in the GitHub repo), so 0.3 per side (0.6 total) is under it. Verify with a coupon (test-coupons.md) before printing the hinge.
- No overhang under the pin: use chamfered or conical pins at 45 degrees so the hinge prints without support.
- Separate the pieces right after printing (a quick twist), then loosen.

## Press fits

- FDM holes print slightly small, shafts slightly large (est). Press fit interference of about 0.1-0.2 mm diametral for a 5-10 mm pin, est, only after a coupon.
- Prefer a clearance fit + adhesive/screw over a press fit for a first print. A press fit needs a measured coupon (see test-coupons.md).

## Sliding fits (dovetail, rail, drawer)

- Sliding clearance 0.2-0.4 mm per side for a smooth slide, est (0.4 mm nozzle, PLA/PETG). Tighter sticks, looser rattles; verify with a coupon.
- Dovetail slot flank angle 45-60 degrees: the flank is a self-supporting overhang only if it is 45 degrees or steeper from horizontal. Flat dovetail ceiling wider than 30 mm (near the limit from 25 mm) needs support or a redesign (SKILL.md bridge rule).
- Elephant foot makes the first 0.2-0.6 mm of a slot narrower on the bed face. Add a 0.3-0.5 mm chamfer on the slot mouth at the bed side, est.
- Run the slide direction **along** the layers; stand-up rails drag on layer ridges.
- Orient the sliding face on the **top or side**, not on the bed face (the bed face is the smoothest but loses 0.1-0.3 mm to elephant foot, est).

## Common failure map

| Symptom | Cause | Fix |
|---|---|---|
| Snap beam cracks at root | load across layers, sharp corner | print flat, fillet, PETG |
| Hinge splits | PLA, or hinge too thin/too thick | PETG/TPU, 0.4-0.6 mm skin |
| Print-in-place fuses | clearance too small | 0.4 or more per side, coupon first |
| Slider sticks at one end | elephant foot narrows bed-side | chamfer the bed edge |
