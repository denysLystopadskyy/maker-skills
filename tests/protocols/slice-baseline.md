# slice_check.sh baseline (Bambu Studio 02.09.01.70, X2D, macOS)

Output lines recorded from real runs of `plugins/maker/skills/bambu-studio-x2d/scripts/slice_check.sh`
(run through `tests/test_slice_check.sh`; fixtures from `tests/fixtures/make_fixtures.py`).
`support_xy` is `<W>x<D>@<x0>,<y0>` in mm (plate coordinates).

## Observed lines

slot25.stl (path with spaces and Cyrillic), PLA Basic 0.4, process 0.20mm Standard:

    PASS=nosupport warn="" support_layers=0 support_z=none support_xy=none time_min=21 grams=15.09
    PASS=support warn="" support_layers=21 support_z=0.2-4.2 support_xy=32.5x68.2@122.0,88.9 time_min=25 grams=16.88

slot25.stl PETG HF 0.4, support pass:

    PASS=support warn="" support_layers=21 support_z=0.2-4.2 support_xy=32.5x68.2@122.0,88.9 time_min=26 grams=16.62

slot101.stl PLA, support pass:

    PASS=support warn="" support_layers=21 support_z=0.2-4.2 support_xy=106.8x68.3@84.8,88.9 time_min=54 grams=32.55

bump_rail.stl PLA (both passes):

    PASS=nosupport warn="It seems object in.stl has floating cantilever. Please re-orient the object or enable support generation." support_layers=0 support_z=none support_xy=none time_min=6 grams=3.53
    PASS=support support_layers=2 support_z=0.2-0.4 support_xy=22.3x68.9@127.1,93.6

(The support line of the bump_rail first run printed warn/time/grams shifted by a since-fixed field
parsing bug, so only its support_* fields are recorded here.)

## bump_rail: pinned behaviour

The slicer does BOTH: the no-support pass warns "floating cantilever" (the rail at Z 0.6 on a small
bump is detected as floating), and the support pass puts support at Z 0.2-0.4 (below Z 1) under the
rail. The test pins the warning on the nosupport pass.

## Deviation from the brief: support width of slot25

The brief expected `support_xy` width <= 30 for slot25. Observed 32.5 mm: the dovetail slot is about
25 mm at the ceiling, plus a first-layer support brim (`brim_type = auto_brim`); layers above 0.2 are
23.9-28.6 mm wide. The test uses <= 35 (the part is 60 mm wide; slot101 gives >= 90).

## Profile mapping (X2D)

| nozzle | process "Standard" | PLA filament | PETG filament |
|---|---|---|---|
| 0.2 | 0.10mm Standard @BBL X2D 0.2 nozzle | Bambu PLA Basic @BBL X2D 0.2 nozzle | Bambu PETG HF @BBL X2D 0.2 nozzle |
| 0.4 | 0.20mm Standard @BBL X2D | ... 0.4 nozzle | ... 0.4 nozzle |
| 0.6 | 0.30mm Standard @BBL X2D 0.6 nozzle | ... 0.6 nozzle | none (exit 2) |
| 0.8 | 0.40mm Standard @BBL X2D 0.8 nozzle | ... 0.8 nozzle | ... 0.8 nozzle |

Nozzle 0.3 has no machine profile: exit 2 listing `0.2 0.4 0.6 0.8`.

## CLI quirks found

- The CLI does not resolve `inherits` for filament JSONs: density/cost stay 0 and the G-code header
  says `total filament weight [g] : 0.00`. slice_check flattens the filament profile first (grams real).
- The CLI slices STL input on the Cool Plate and rejects PETG HF (cool_plate_temp 0): return_code -61
  "Cool Plate does not support filament 1". slice_check copies textured_plate_temp into
  cool_plate_temp of the flattened PETG copy (geometry check only). Setting `curr_bed_type` in a
  process or machine JSON segfaults the CLI, so it is not used.
- The CLI exits with 256+return_code on validation errors (195, 154), so an exit code >= 128 is not
  necessarily a crash. Signal exits are 134/138/139.
- The CLI writes `result.json` into the current directory even for `--help`; slice_check runs it in a
  temp dir. `result.json` is in .gitignore.
- Paths with spaces fail in the CLI, so the model is copied to `in.<ext>` in a temp dir.

## Dual material (exit 5, not checked)

`--filaments a,b` prints `PASS=dual status=NOT_CHECKED reason="Bambu Studio CLI 02.09 segfaults on
support_interface_filament with two filaments; verify in the GUI"` and exits 5 without starting the
slicer. Evidence: with `support_interface_filament=2` and a second loaded filament profile that is
flattened (full parameter set), the CLI exits 139 (SIGSEGV) after support generation (log ends at
"Detect overhangs for auto-lift"). The same inputs with `support_interface_filament=0` slice fine, as
do two sparse (unflattened) filaments, but then the interface filament is not actually used
(no tool changes in the G-code). Overriding `filament_map`, `filament_nozzle_map`,
`physical_extruder_map` and `enable_prime_tower` did not help (about 14 crashes in total while
investigating).

## Known limitation: nozzle 0.6

`--nozzle 0.6` (machine, process and PLA profiles all resolve) fails in the CLI: return_code -102,
"Found G-code in unprintable area of multi-extruder printers after slicing" (exit 4). Not yet
diagnosed (slicer launch budget exhausted). The test pins this; the 0.2 and 0.8 nozzles were not
tried.

## Bridge limits as resolved by the slicer (fix round 1 for fdm-part-design)

Run through a temp copy of `slice_check.sh` that keeps its temp dir (the real script deletes it), `--pass nosupport`, PLA Basic 0.4, process `0.20mm Standard @BBL X2D`. Two Bambu Studio launches in total, run one after the other, both exit 0.

slot25.stl, G-code header of the no-support pass (`grep -n` on `plate_1.gcode`):

    PASS=nosupport warn="" support_layers=0 support_z=none support_xy=none time_min=21 grams=15.09
    50:; bridge_no_support = 0
    353:; max_bridge_length = 10
    442:; print_settings_id = 0.20mm Standard @BBL X2D

So the resolved X2D process has `max_bridge_length = 10` and `bridge_no_support = 0`: with support enabled, the slicer supports any bridge longer than 10 mm. That is why the support pass of slot25 (a 25 mm ceiling) still shows `support_layers=21`: the support pass cannot tell a 25 mm span from a 101 mm one.

slot101.stl (ceiling about 100 mm), no-support pass:

    PASS=nosupport warn="" support_layers=0 support_z=none support_xy=none time_min=36 grams=24.96

The slicer does **not** warn about a 100 mm bridge when support is off (`warn=""`). Only floating cantilevers (bump_rail) produce a warning. The no-support pass therefore cannot clear a long span; the span rule (about 25-30 mm without intermediate support, an estimate and general practice) has to be applied from the geometry. The earlier "slot101 needs support" line above is the support pass, which shows where the slicer would put support, not a failed check.
