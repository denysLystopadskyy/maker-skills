# Electronics enclosures

Load this for cases for PCBs, Raspberry Pi/ESP boards, batteries, chargers, camera electronics and anything with heat or connectors. Labels: **src**, **est**.

## Planning order

1. Take real dimensions from the board datasheet or a measured board (calipers), not from a picture. Record the source.
2. Choose the split plane (lid line) so both halves print without support: base prints open side up, lid prints with the outside face on the bed.
3. Place posts, ports and vents, then wall thickness.

## Clearances and walls

- Wall: 2.0 mm (est) for a small case, 1.6 mm minimum for walls above 60 mm tall. Multiples of line width.
- PCB to wall clearance: 0.3-0.5 mm per side, est. Add 1 mm total on connector side for cable plugs.
- Standoffs: height = underside clearance of the board (components + solder joints, often 3-5 mm, est) and a pin diameter = hole diameter - 0.2-0.3 mm, est, or a tapped/heat-set insert hole.
- Port cut-outs: add 0.4-0.6 mm around USB/HDMI openings, est. Check against the real plug housing (cable plugs are bigger than the port).

## Lid and closure

- Screw lid: 4 corner bosses with heat-set inserts or self-tapping screws (threads-fasteners-inserts.md).
- Snap lid for PETG only; PLA snaps are single-use (snap-fits-and-hinges.md).
- Lip or rebate overlap 1.5-2 mm, est, with 0.2-0.3 mm clearance per side. Press the lid onto a coupon before committing.
- A lid with the outside face on the bed and the lip pointing up needs no support and has the cleanest outer face.

## Heat and ventilation

- PLA is soft above about 55-60 C (glass transition, general practice). A case near a voltage regulator, a power stage, a charger or a car dashboard should be PETG or ASA. See materials-and-environment.md.
- Vents: slots 1.5-2 mm wide, as vertical slots in side walls (no bridging). Horizontal round vent holes above about 10 mm diameter sag; use slots or teardrop holes (general practice).
- Batteries: Li-ion cells need free space and no sharp inside walls; keep cells away from the hottest part and do not seal them. This is general guidance, follow the cell and charger datasheets.
- ABS/ASA: print enclosed with the door closed; check the chamber setting in the slicer profile.

## Labels, buttons, light pipes

- Button caps and light pipes: wall 0.8-1.2 mm in translucent filament, est; test in the same material, since thin layers leak light in a different way.
- Engraved text 0.4-0.6 mm deep, embossed text at least 1 mm high, est. Colour text is a multi-material job (multi-material.md).

## Flat PCB and connector fit coupon

Print a 10-15 mm long slice of the port wall with 3 openings (nominal, +0.2, +0.4). Plug the real connector, then pick the opening.

## Common failure map

| Symptom | Cause | Fix |
|---|---|---|
| Lid does not close | lip clearance 0 | 0.2-0.3 per side, coupon |
| USB cable will not enter | opening sized to port, not plug | measure the plug housing |
| Posts snap | thin post on a long layer line | wider post, insert hole in a boss |
| Case warps | large flat base, PETG/ABS | corner radius, brim, rib |
