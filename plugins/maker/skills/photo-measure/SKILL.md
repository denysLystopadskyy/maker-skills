---
name: photo-measure
description: Use when a photo shows the printed measuring plate (beige and red, 220 mm square, coded corner squares, cm rulers, CSI-style scale) and real sizes are needed from it - width, depth, height, hole spacing or diameter of an item on or beside the plate, "how big is this", "measure this from the photo", dimensions for a holder, case or bracket - or when the plate must be calibrated or a photo of it retaken. Not for photos without the plate, and not for measuring a CAD model.
---

# Sizes from a photo of the measuring plate

`scripts/measure.py` finds the plate, removes the camera angle and returns millimetres with an error range. You choose the points and the level; it does the geometry. Do not write your own solver and do not scale by eye from the rulers.

```bash
M="${CLAUDE_PLUGIN_ROOT}/skills/photo-measure/scripts/run.sh"     # variable empty: run.sh is in scripts/ beside this file
bash "$M" check PHOTO
bash "$M" view PHOTO -o view.png --level plate+H --area x0,y0,x1,y1       # flattened picture, axes in plate mm
bash "$M" view PHOTO -o raw.png --raw --area u0,v0,u1,v1                  # original picture, axes in photo pixels
bash "$M" height PHOTO --foot x,y --foot-level plate --top u,v -o h.png   # foot in plate mm, top in photo pixels
bash "$M" size PHOTO --level plate+H --seg x1,y1,x2,y2 --seg x1,y1,x2,y2 -o proof.png
```

The first run installs OpenCV into `~/.cache/maker-photo-measure` (needs network). Write pictures to a temp folder, or to a subfolder when you may only use the photo's folder. `check` shows `heights_possible`: false means exit 4 is coming for anything above the plate (below).

**The photo file.** Use the path in the message. Image pasted without a path: take the newest image in `~/.claude/uploads/${CLAUDE_SESSION_ID}/` and open it to confirm it is the same picture. None there: ask for the file.

## Coordinates and levels

Coordinates are plate mm: origin at the printed 0, x right, y up, the same numbers as on the rulers (10 = 1 cm). Points beside the plate are fine (x above 210 or below -10).

A level is the height of the plane that holds the points. The wrong level is the main source of error: a top 40 mm up, shot from 60 cm, reads about 7 % too big on `plate`.

| What you measure | Level |
|---|---|
| Flat item or footprint on the plate | `plate` |
| Top face of an item H mm tall on the plate | `plate+H` |
| Footprint of an item beside the plate | `table` (3 mm below the pattern) |
| Top face of an item H mm tall beside the plate | `table+H` |
| Face of a big item that the plate leans flat against | `table` |

## Steps

1. `check`. Exit 3: plate not readable, ask for a retake. Read the warnings and pass on those that matter.
2. Look at the photo. Is the item flat (under about 2 mm), or does it have height?
3. Item with height: get H first. Use the user's number if they gave one. Otherwise take a vertical edge that is visible from bottom to top, usually the corner nearest the camera. Read its foot (plate mm) in `view` at the foot's level and its top (photo pixels) in `view --raw`, each with a tight `--area`, then run `height`. The top snaps to the corner. Repeat on a second vertical edge if one is visible; they should agree within ±. Note "off the vertical": the foot and the top are not on the same edge, pick again. No vertical edge visible: ask for the height.
4. `view` at the level of the face with a tight `--area` that still holds the whole face (beside the plate it can run far past 210). Read the points off the axes.
5. `size` with one `--seg` per dimension. Cross both sides at a right angle near their middle, and place the ends within 1 mm of the edges. They snap, and `from_mm`/`to_mm` are the snapped points. For a turned item, tilt the segment with it.
6. Open the proof pictures of `size` and `height`. The pink end marks must sit on the edges you meant. A note "two edges" means a thin strip of side wall, a chamfer or a shadow next to the edge: move that end onto the right edge and run again with `--no-snap`, or keep the wide ±.

Exit 4 means this photo cannot answer: it was taken straight down and has no lens data. Width and depth at `plate` are then only upper limits for an item with height. Ask in one question for the height and whether the photo is an uncropped 1x phone photo, or for a new photo from about 45 degrees. With the height and a yes, add `--lens 26` to `view` and `size` and say that the lens is assumed.

## Answer

One table: dimension, mm, ± from the script. Round sizes to 0.5 mm, or to 1 mm when ± is above 1; round ± up to one decimal. Width is the longer side of the top face unless the user says otherwise. The ± of `size` already covers a 2 % error in H. Then one line with what limits it (calibration, angle, distance from the plate, a point picked by eye). If the sizes are for a printed part that must fit, name the dimensions to confirm with calipers (a steel ruler above 150 mm); clearances are in `fdm-part-design`.

± assumes that you picked the right edges. Rounded edges, glossy or transparent items and shadows need a closer look at the proof.

## Better photo

All four corner squares in frame, sharp, no glare. 1x or 2x camera, never 0.5x. Plate at least a quarter of the picture width. Straight down for flat things, about 45 degrees when height matters. Big item: plate right beside it on the same surface, or leaning flat on the face to measure. Send the original file: cropping and screenshots remove the lens data.

## Calibrate (once per printed plate)

With calipers, outer edge to outer edge of two neighbouring corner squares, nominal 184 mm, along the bottom (x) and the left side (y):

```bash
bash "$M" calibrate --x 183.7 --y 183.8
```

It is saved in `~/.config/maker/measuring-plate.json` and used from then on. Without it, ± includes 0.3 % for the print.
