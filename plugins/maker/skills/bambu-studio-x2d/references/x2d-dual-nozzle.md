# X2D dual nozzle: which nozzle does what, and what each switch costs

Load this when a print uses both nozzles, or one nozzle other than nozzle 1, or more filaments than the AMS holds. Labels: **src-X2D** = stated on a Bambu X2D wiki or store page; **profile** = key in the X2D profiles shipped with Bambu Studio 02.09; **src-H2** = H2D/H2-series page that names the shared design; **review** = third-party measurement or forum report, not Bambu; **est** = estimate, not measured. Anything est or review: say so and send the user to the slice preview or a test piece.

## The two nozzles

| | Nozzle 1 (left, main) | Nozzle 2 (right, auxiliary) |
|---|---|---|
| Extruder | direct drive in the toolhead (profile `extruder_type` Direct Drive) | stepper extruder on the rear panel, PTFE tube (profile: `Bowden`) |
| Reach | X 0-256, Z to 260 | X >= 20.5 (235.5 wide), Z to 256 (src-X2D) |
| Retraction, machine | 0.8 mm at 30 mm/s | 2.0 mm at 20 mm/s (profile) |
| Retraction, PLA Basic profile | 0.4 mm | 3 mm (profile); PLA Matte gives `nil` on nozzle 2, so the machine 2.0 applies |
| Speed and acceleration | profile 0.12 High Quality: outer wall 60, inner 150 mm/s | outer wall 50, inner 100 mm/s; official ceiling 200 mm/s and 1000 mm/s^2 (src-X2D) |
| Flow Dynamics (K) | automatic | manual: calibrate in Studio, then assign the saved K to the filament (src-X2D; the store page footnote and the FAQ differ on whether nozzle 2 is supported, so test) |
| Detail quality | reference | Bambu: "slightly lower", "weaker extrusion response and detail control", prefer nozzle 1 for surface and detail (src-X2D) |
| Filaments | everything the X2D lists | no TPU, PLA Aero, PLA Silk (highly not recommended); PLA Basic and Matte fine; official Bambu PLA recommended (src-X2D) |

Both nozzles must be the same diameter (src-X2D). PLA melt flow limit is the same on both (21-22 mm^3/s profile); the difference is dynamics, not flow rate.

## Feeding: what can go on which nozzle

- An AMS on the upper buffer inlet feeds nozzle 1, on the lower inlet nozzle 2; one AMS plus an external spool on the other nozzle is the standard Combo setup (src-X2D). AMS on nozzle 2 and a spool on nozzle 1 also works, but puts the common colours on the weaker nozzle.
- Two AMS: one per nozzle; the binding is fixed unless a Filament Track Switch is fitted.
- Filament Track Switch (separate accessory, firmware >= 01.01.00.00, Studio >= 2.5.3): any AMS slot to either nozzle, alternating only, **no external spool** (src-X2D). It does not add colours to a single AMS setup.
- In Studio the nozzle without an AMS holds exactly one filament (src-H2; the grouping wiki page says the same for an external spool). Set Filament Grouping to Custom and assign each filament to its nozzle by hand; the automatic Filament-Saving mode optimises purge, not detail.

## What a change costs

| Event | Purge | Prime tower | Slicer time constant |
|---|---|---|---|
| AMS change in the same nozzle | flush, the colour pair decides (dark to light is the worst) | yes | unload 29 s + load 29 s (profile), plus flush time |
| Switch to the other nozzle | none (src-H2) | **still needed**: it restores pressure and cleans the nozzle (src-X2D FAQ) | 5 s (profile `machine_switch_extruder_time`) |

- Prime per nozzle switch is small: profile `filament_prime_volume` 30 mm^3 (PLA Basic) to 60 mm^3, about 0.04-0.07 g (est, the `_nc` key meaning is inferred). A switch costs a fraction of an AMS change, whose flush is 0.1-0.8 g for most PLA pairs in the table below (est).
- Real switch and change times on the X2D are not published; the slicer constants are lower bounds (est). Multicolor Benchy, 12 g model, stock settings: both nozzles about 20 g waste and 2.7 h, one nozzle about 70 g waste and 5.8 h (review, Notebookcheck). Skipping the prime tower made the print faster and much worse (review).
- The idle nozzle is closed by a flow blocker; the process default `standby_temperature_delta` is -5 C.
- Order the layers so the last filament of one layer starts the next: k colours in a layer cost k - 1 changes or switches per layer (wiki: Reduce Waste during Filament Change, read 2026-12-18; Plate settings -> filament sequence can override it). Waste follows the layers that contain a colour, not its area: `multicolour-gui-traps.md`.
- Flush volumes: `flush_data_dual_standard.txt` in the Studio install holds reference pairs in mm^3. Example (proxy colours): red to beige 630, beige to red 90, green to grey 240, grey to green 270. 1 cm^3 PLA is about 1.24 g. The real values are in the Flushing Volumes dialog.

## Alignment between nozzles

Nozzle Offset Calibration (Settings -> Print Calibration, or Auto/On before a print) uses a sensor behind the plate, stated accuracy 15-20 um (src-H2; the page names the X2D sensor). Quote this figure, not a guessed 0.05-0.1 mm. That is 2% of a 1.0 mm line. Visible misregistration comes from a badly seated nozzle, not from the sensor error. Colours printed by the same nozzle share one registration.

## Choosing the layout (a method, not a constant)

1. Split the model into layer bands and list the colours in each band.
2. The colour with the finest features (lines under 1.5 mm, small text, icons) goes on nozzle 1, the AMS side. Nozzle 2 gets the colour with the largest areas of lowest detail.
3. Count per layout: AMS changes per layer in each band (colours on nozzle 1 in the band minus 1), nozzle switches per layer (1 if the band uses both nozzles), then multiply by the band's layer count. Convert flush with the pair table.
4. Compare cost with the risk to the finest feature. A detail colour on nozzle 2 is cheapest in purge and worst for quality; Bambu's guidance is the opposite way round. Fewest changes is not the objective: state nozzle 2's detail limit, manual K and 3 mm retraction whenever a fine feature is on it.

Worked example (est; relief, 5 colours, 137 layers at 0.12 mm, fine red lines in 115 layers; bands: blue 22, blue+red 3, green+grey+red 38, green+red 14, beige+red 35, grey+red 17, red 8):

| Layout | AMS changes | Nozzle switches | Flush + tower | Risk to the red lines |
|---|---|---|---|---|
| Red on nozzle 2 | about 41 | 107-214 | about 18-33 g | highest |
| Grey on nozzle 2, red in AMS | about 93 | 55-93 | about 41-53 g | low |
| Blue on nozzle 2, red in AMS | about 145 | 4-7 | about 58-63 g | low, most waste |

Do not quote these numbers for another model; redo step 3.

## Verify before relying on it

Print a small tile with the same colours and bands, on the planned nozzles, prime tower on. Pass: line width within 0.1 mm of design, no gap at the start of a line after a switch, no ooze marks, no colour bleed into light bands. Then read changes, time and grams in the preview against the estimate.
