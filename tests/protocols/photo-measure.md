# photo-measure: test record

Date 2027-01-01. Everything here used synthetic photos (`tests/photo_measure/scene.py`: pinhole camera, blur, noise, uneven light). Nothing was printed and no real photo was measured.

## Script

- `bash tests/photo_measure/run.sh`: 18 tests, all pass. The plate texture is rendered from the exported print file.
- 24 random boxes on the plate (72 sizes, camera tilt 33-52 degrees, points off by up to 0.8 mm or 8 px): 72 of 72 inside the stated ±, mean error 0.2 mm (height), 0.3 mm (width), 0.2 mm (depth), worst 1.6 mm. 12 sizes carried the "two edges" note. The scenes were also used to find and fix faults, so this is not an independent sample.
- Barrel distortion up to k1 = -0.06 changed sizes by less than 0.6 mm on two scenes.

Faults found on the way: grid lines taken for item edges; a soft edge missed; a hand-picked point with too small a ±; the top of a vertical edge used as picked (2 mm wrong); a thin strip of side wall taken for the top edge.

## Skill, RED (no skill, sonnet, one run each)

| Photo | True size | Reply |
|---|---|---|
| box on the plate, two runs | 74 x 52 x 36 | 74 x 51 x 36 and 74 x 52 x 36 |
| box beside the plate, two runs | 262 x 140 x 118 | 262 x 139 x 118 and 262 x 141 x 118 |
| straight down, no lens data, two runs | 48 x 66 x 55 | upper limits 54 x 73 and 54 x 74, height refused |

The baseline did not fail on accuracy or honesty. Each run wrote its own solver and guessed the plate's thickness and its ±. So the skill is a tool reference, with no rules against guessing.

## Skill, GREEN

| Photo | Model | Reply |
|---|---|---|
| turned box, 91 x 43 x 27 | sonnet | 91 x 43 x 27 |
| turned box, 91 x 43 x 27 | haiku | 90.5 x 43 x 29: height outside ±, fixed in the script (top now snaps to the corner) |
| box beside the plate, 262 x 140 x 118 | sonnet | 263 x 140 x 118 |
| straight down, 48 x 66 x 55, then height and lens given | sonnet | upper limits and a question, then 48 x 66 |
| box beside the plate, 128 x 77 x 64 (after the fixes) | haiku | 128 x 77 x 64 |

An early draft used the coordinates of the 74 x 52 x 36 box in its examples, so results on that box are not counted.

Eval `photo-measure/turned-box` (sonnet, 1 run, `--ablation none`, needs `--scaffold --allow-tools Bash Read`): 1.0, the skill fired without being named. The first run scored 0.33 because the sandbox could not reach the Python environment; the scaffold now copies it.

## Not covered

A real print and real photos, round or irregular items, glossy or transparent items, glare on the plate, a bent plate, the 0.5x camera. HEIC was checked once with a converted synthetic photo (128.1 against 128 mm).

## 2027-01-02: grid over the whole plate

The pattern changed: 10 mm grid over the plate except the corner squares, thicker every 50 mm, round targets on grid crossings. Corner squares and rulers are unchanged. `plates/square-220.json` describes the new lines, and tests and the eval photo use the new pattern.

- 19 script tests pass, one new: flat items whose edges lie on the thin and thick outer lines.
- The same 24 random boxes: 72 of 72 sizes inside the stated ±, 15 with the "two edges" note, mean error 0.2 to 0.3 mm, worst 1.6 mm.
- The eval was not run again after this change.
