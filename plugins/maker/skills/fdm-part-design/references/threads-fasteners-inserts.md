# Threads, screws, heat-set inserts, nuts

Load this for any fastener, thread or insert. Labels: **src** = source named; **est** = estimate, verify with a coupon (test-coupons.md).

## Do not model fine threads for load

- Small printed threads (smaller than M8, est) are weak and need tuning. Prefer a metal screw into a pilot hole, a heat-set insert, or a captive nut.
- Large printed threads (jar lids, M20 and up, est) work: use a trapezoidal or buttress profile with a pitch of 2-4 mm, est, not a 60 degree thread. Add 0.3-0.5 mm radial clearance, est, and print with the axis vertical.

## Self-tapping screw into a printed hole

- Pilot hole is roughly the screw's **core** diameter, not its thread outer diameter. For M3 self-tapping into plastic use about 2.5 mm, est, and check with a coupon. (Estimate; verify with a coupon.)
- Boss wall: at least 1.5 x screw OD around the hole, est; four or more perimeters.
- Screw axis vertical (hole made of stacked layers) carries more pull-out than a horizontal hole for the same wall, est; either way avoid reusing the same hole many times.

## Heat-set (brass) inserts

- The manufacturer sets the hole size. Typical M3 insert (about 5.0 mm OD, 4-5 mm long, est): hole 4.0-4.2 mm. Always read the datasheet of the insert you bought and print a coupon (hole sizes step 0.1 mm).
- Hole depth = insert length + 1-2 mm so the melted plastic has a place to go and the screw does not bottom out. (estimate; read the datasheet of your insert.)
- Wall around the insert: at least 1.5 mm, est; best 2 mm or more.
- Insert in the top face (vertical axis) is the strongest orientation. A horizontal insert is possible but the ring of material around it is split across layers; add wall.
- Add a small chamfer or lead-in at the hole mouth so the insert starts straight, est. Leave 0.2-0.4 mm margin below the part surface so the insert ends flush or just below, not proud.

## Captive hex nut

- Pocket across-flats = nut AF + 0.2-0.4 mm, depth = nut thickness + 0.2-0.3 mm, est. Insert from a side slot, or pause the print and drop it in.
- A nut slot facing the bed or ceiling bridges over the slot. Bridge the slot width (the span rule applies; the slot is under 10 mm wide, so it is usually fine), or print the slot opening as a sacrificial 0.2 mm bridge layer.

## Clearance holes for bolts

- Hole prints slightly small. Model clearance holes at bolt diameter + 0.3-0.5 mm (M3 = 3.3-3.5 mm, est) for a loose fit; a coupon is faster than arguing.
- Horizontal round holes sag at the top: teardrop or diamond the top above about 10 mm diameter. (general practice)

## Common failure map

| Symptom | Cause | Fix |
|---|---|---|
| Insert pulls out | hole too large or wall too thin | smaller hole by 0.1 mm, wall at least 2 mm |
| Insert pushes plastic up as a ring | hole too shallow | depth = insert length + 1-2 mm |
| Screw does not enter | printed hole undersized | coupon with 0.1 mm steps |
| Screw strips plastic | pilot too large | pilot near core diameter, more perimeters |
