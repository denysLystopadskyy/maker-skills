# Bambu Lab wiki notes for precise fits and multicolour prints

Load this when a setting decides a fit (XY compensation, elephant foot, seam, wall order), when a print has several colours (prime tower, flush, filament grouping), or when someone asks about adaptive layer height or ironing. Facts here come from the Bambu Lab wiki, read in a browser on **2026-12-18**. The wiki returns HTTP 402 to automated fetches, so read it through a browser: open the page, then run `document.querySelector('main').innerText` in the page.

Labels: **wiki** = text read from the page named by the tag (index at the end); **wiki-H2** = the page is written for the H2D, the X2D shares the idea but check the number; **project** = seen in the Madeira relief project on the user's X2D with Bambu Studio 02.09 (not on the wiki); **unverified** = not found on a page I read; **est** = estimate. The wiki describes Bambu Studio in general: the exact label in the user's version still needs "check in your version" unless `settings-map.md` marks it UI-verified.

## Fit and accuracy

| Topic | Fact | Tag |
|---|---|---|
| XY Hole Compensation | Path Process -> Quality -> Precision. Adjusts closed holes only; a value of 0.15 grows the hole diameter by 0.30 (twice the value). Works on closed paths in a layer: a hole with an opening in its side leaves unclosed layers and the compensation then causes layer separation at the hole | W1 |
| XY Contour Compensation | Same path. Adjusts the outer size, hole sizes stay. Wiki caliper method: Bambu reusable spool reference 55 mm, value = (55 - measured) / 2 | W1 |
| Calibrate with the final profile | Print the calibration model with the same Process profile and filament as the final part; the value is per filament, repeat when the material changes | W1 |
| Check other causes first | Material shrinkage, elephant foot, wet filament, flow dynamics not tuned, holes under about 1 mm, no chamfer or lead-in on holes, seam position near the hole | W1 |
| Elephant foot compensation | Path Process -> Quality -> Precision -> Elephant foot compensation. Shrinks the first-layer contour. Wiki calls out assemblies, snaps, rails, shaft holes. Value is per build plate type, measure again after changing plate | W2 |
| Elephant foot measurement | Print with the value 0 and Brim type No-brim, cool the plate fully, measure mid-side (not corners), value = mean of the X and Y deviation (bottom size minus top size) | W2 |
| Elephant foot in Preview | With it on, a brim can look detached in the Preview; the Preview does not simulate the squish. Normal | W2 |
| Seam position | Four options on the wiki page: Nearest, Aligned, Back, Random. Nearest and Aligned prefer concave then convex non-overhang vertices; Back puts the seam behind the model. `settings-map.md` and the project say "rear": the wiki says Back, so say "check the label in your version" | W3 |
| Seam in Preview | The white points in the Preview are the seams of the layer shown (page Fig. 2-2). White dots on a relief are not a defect | W3 |
| Seam gap | Default 15% of the nozzle diameter | W3 |
| Seam painting | The page says the auto seam can be overridden by painting the seam by hand (a GIF shows it; the text does not say where the tool sits: check in your version). Use it to move a seam off a tab face or a mating face | W3 |
| Scarf seam | Since Bambu Studio 1.9; per-filament enable since 1.10; Quality -> Override filament scarf seam setting, then Scarf seam type None / Contour / Contour and Hole. Some settings need Develop mode (Ctrl+P). Not evaluated on the X2D | W3 |
| Order of Walls | Process -> Quality -> Advanced (some items need Developer mode). Three options: inner/outer (default, better overhangs because the inner wall supports the outer), outer/inner (seams more visible, outer wall cools first), inner/outer/inner | W4 |
| Precise wall | **Unverified.** No wiki page found. Release notes only: 2.3.0 fixed the move direction in Arachne mode, 2.5.0 fixed an outer wall error when the order is not inner/outer. Do not recommend a value; do not confuse it with Precise Z height | W16 |
| Precise Z height | A different feature: since 1.9 it fine-tunes the last 5 layers so the object height matches. Not active under 6 layers | W13 |
| Wall generator | Process -> Quality -> Wall generator. Classic keeps one line width and one seam per layer but can drop very fine detail (small text) unless Detect thin wall is on. Arachne varies the width, keeps small detail, can make discontinuous walls. Arachne minimum feature size default 25% of the nozzle | W5, W6 |
| Ironing | Process -> Quality -> Ironing type: No ironing (default), Top Surfaces, Topmost Surface, All Solid Layer. Works only on flat tops; adds time; low flow plus low speed risks thermal creep in PLA, PETG, TPU; the nozzle drags on the top and can pull a weakly bonded part off the plate. Ironing inset since 1.10 | W14 |
| Layer height limits | Reasonable range 20-70% of the nozzle diameter: 0.08-0.28 mm for 0.4. First layer height 50% of the nozzle (0.2 mm) in system presets | W13 |

## Variable layer height

| Fact | Tag |
|---|---|
| Enable it on a selected object; drag ranges, or use the Adaptive detail/speed slider; Smooth radius and Keep min exist | W12 |
| Range is the printer's layer height limit (0.08-0.28 for a 0.4 nozzle) | W12 |
| With several objects and several colours the prime tower can be on only if every object has the same variable layer height. The tower must match the object height layer by layer | W12 |
| Not supported with organic tree support | W12 |
| Project judgment (not wiki): do not use it on a part with a flat slab and mating or lock features. The fit was designed and coupon-tested on one layer height, the layer boundaries move, and more layers mean more colour changes | project |

## Prime tower and flush

| Topic | Fact | Tag |
|---|---|---|
| Enable | Process (Global) -> Others -> Enable. On by default, but generated only for a multicolour job (or Smooth timelapse). The map lists a Multimaterial tab for the key: say "check in your version" | W7 |
| Height | Grows with the model and stops at the layer of the last colour change; it still starts at layer 1. Changes only near the top waste clean filament on the tower foundation; changes only near the bottom end the tower early (example 14.76 g vs 9.05 g with the part flipped) | W7, W8 |
| Prime volume | Since Studio 2.0 set per filament in the filament settings. "Filament change volume" also covers the prime after a switch between nozzles on a multi-extruder printer | W7 |
| Tower depth | Grows with the number of changes in a layer and with the prime volume | W7 |
| Position | Since 2.0 freely movable on the plate; the real shape and height show only after slicing | W7 |
| By-object print | The prime tower cannot be enabled in by-object printing mode | W7 |
| Flush volumes | From/to colour decides: dark to light needs more than light to dark. Flushing Volumes button in the project filaments section. Multiplier 1.00 default; 0.8-0.9 can save filament, test it; too low shows as discoloured layers | W8 |
| Changes per layer | Normally the number of filaments on the layer minus 1, because the last filament of a layer starts the next layer | W8 |
| What drives waste | Wiki: the number of filament changes on each layer decides the waste. More layers mean more changes: 0.2 -> 0.28 mm cut changes 153 -> 111 and waste 83 -> 61 g on the test cube. Orientation can change it by a large factor | W8 |
| Flush into objects' infill | Redirects flush into hidden infill. Light or transparent colours and few wall loops let it show through. Use with care on a thin-walled part | W8 |
| Flush into objects' support | On by default, needs the prime tower | W8 |
| Layer order | Plate settings: first layer and other-layer filament sequence, Auto or Customize. Auto starts a layer with the last filament of the previous layer and picks the lowest flush order | W8 |
| Dual-nozzle conflict | Flush into infill or support, painted or embedded colour areas, modifier and height-range filaments count towards a filament's printable area; a path outside the area of that filament's nozzle gives a slicer error | W10 (wiki-H2) |

## Dual-nozzle grouping on Bambu Studio

| Topic | Fact | Tag |
|---|---|---|
| Modes | Filament-Saving (default), Convenience, Custom; the X2D adds Quality mode. Filament-saving only minimises flush and can put filaments where you do not want them | W9 |
| Quality mode (X2D) | If a support filament is assigned by hand, the right auxiliary nozzle prints only the support filament and the left nozzle the main filament | W9 |
| Custom | After slicing: Filament Grouping -> Regroup filament -> Custom, move filaments between the left and right nozzle, slice again. Or choose Custom from the floating window of the Slice button before slicing. The X2D first-print guide names the same Slice Plate -> Regroup filament flow | W9, W11 |
| Fixed after slicing | Once a filament is grouped to a nozzle, the send-print dialog cannot map it to a filament on the other nozzle | W9 |
| Several plates | The strategy in the Slice floating window applies to all plates and overrides per-plate settings; use the single-plate view (grouping icon beside the plate) for a per-plate scheme | W9 |
| Without an AMS on a nozzle | The slicer allows that nozzle one filament from the external spool | W9 |
| AMS to nozzle | On the X2D the AMS on the upper inlet of the filament buffer goes to the left hotend, on the lower inlet to the right (auxiliary) hotend; Auto Mode - Detect on the printer screen finds it | W11 |
| H2D lines on that page | Rules about TPU on either nozzle, 320 mm height and "prefer the right nozzle" are written for H2D/H2C. They contradict the X2D reference (`x2d-dual-nozzle.md`: nozzle 1 is the detail nozzle). Do not apply them to the X2D | W9 |
| Printable range numbers | The page gives H2D numbers (left 0-325, right 25-350). The X2D numbers are in `x2d-dual-nozzle.md` (right nozzle X >= 20.5). The check logic is the same | W10 (wiki-H2) |
| Colour per part | Bind a filament to an object or part: Object list, right click, or the keys 1-9 on the selected object | W15 |

## Project observations (not on the wiki)

- "Set to Optimal" is a button the user reported in the grouping window; it was **not seen** on a page I read and not in the project docs. The user says it can undo a hand layout (red in AMS, grey on nozzle 2), which was kept with Regroup -> Custom. Mechanism unverified; the wiki's "optimal grouping (most filament-saving)" (W9) is the likely meaning. User-reported, Bambu Studio 02.09.
- After import of a multi-part 3MF every part had filament 1 until each part was assigned. Observed.
- On import, the auto grouping put all five filaments in Main nozzle. The project's explanation is that the slicer did not know the AMS held only four slots (est); the wiki says only that the slicer uses the AMS-to-nozzle pairing it is given (W9).

## Open questions

1. Seam label: wiki "Back", the project settings-map "rear" (UI-verified in 02.09 per the project). One of them is the label in the user's build.
2. Prime tower tab: wiki says Process -> Others; `settings-map.md` lists a Multimaterial tab but only says to check which tab holds it. Check in the GUI.
3. Precise wall: no definition read; ask the user to read the tooltip in their build before any rule is written.
4. Whether wall loops must match between a coupon and the final part for a snap tab was not tested (the project printed coupons with 2 walls, the final part with 3).

## Source index (all read 2026-12-18)

| Tag | URL |
|---|---|
| W1 | https://wiki.bambulab.com/en/software/bambu-studio/xy-hole-contour-compensation |
| W2 | https://wiki.bambulab.com/en/software/bambu-studio/parameter/elephant-foot |
| W3 | https://wiki.bambulab.com/en/software/bambu-studio/Seam |
| W4 | https://wiki.bambulab.com/en/software/bambu-studio/parameter/quality-advance-settings |
| W5 | https://wiki.bambulab.com/en/software/bambu-studio/wall-generator |
| W6 | https://wiki.bambulab.com/en/software/bambu-studio/WallGenerator |
| W7 | https://wiki.bambulab.com/en/software/bambu-studio/parameter/prime-tower |
| W8 | https://wiki.bambulab.com/en/software/bambu-studio/reduce-wasting-during-filament-change |
| W9 | https://wiki.bambulab.com/en/software/bambu-studio/manual/dual-nozzles-slicing-filament-grouping |
| W10 | https://wiki.bambulab.com/en/h2/manual/printable-range-for-dual-nozzles |
| W11 | https://wiki.bambulab.com/en/x2d/manual/first-print |
| W12 | https://wiki.bambulab.com/en/software/bambu-studio/adaptive-layer-height |
| W13 | https://wiki.bambulab.com/en/software/bambu-studio/layer-height |
| W14 | https://wiki.bambulab.com/en/software/bambu-studio/parameter/ironing |
| W15 | https://wiki.bambulab.com/en/software/bambu-studio/multi-color-printing |
| W16 | https://wiki.bambulab.com/en/software/bambu-studio/release/release-note-2-3-0 and .../release-note-2-5-0 (only the lines that mention Precise Wall, flush and seam were read) |

Not read in full: the Slicing Parameter Table page (first part only), release notes other than the two above. Search-engine summaries of the wiki were used only to find URLs, never as a source for a fact.
