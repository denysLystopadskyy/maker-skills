# Layered colour mixing (flat, face-down prints)

Source: from one video ("Send to Print", Dec 2026), **unverified**: not tested on the X2D, numbers and tool behaviour are as the video states them. Not for reliefs or any part with real 3D height: it needs a flat picture seen through its top layers. For height-banded colour (topo, reliefs) see `fdm-part-design/references/multi-material.md`.

## Idea

- Print the picture face down on the bed. The first layers (the visible face) are 5 thin colour layers stacked; the eye mixes them, so a few spools give many colours.
- With 4 filaments and 5 layers there are 4^5 = 1024 stack recipes (order matters). 20 colours from 4 spools for a coaster is therefore within reach; the limit is how many recipes you can calibrate, not the count.
- Filament sets used: RYBW (red, yellow, blue, white) or CMYW (cyan, magenta, yellow, white).

## Tools named in the video

- ChromaPrint3D and Lumina Studio: pick a recipe per pixel colour and write the multi-colour model. Check the current versions yourself.
- Colour database: one per filament brand (and ideally per batch), because the same "red" mixes differently.
- Calibration board: print one with the real filaments, photograph or scan it, and build the colour database from it before the real print.

## Input

- Prefer SVG (flat colour regions) over a bitmap: edges stay clean. A bitmap gives noisy, speckled colour edges at layer scale.

## Cost and limits

- Each colour layer change is a filament change, so more layers and more regions mean more purge and time. Read the slice preview for the real numbers; do not guess.
- Do not use it for reliefs, text standing proud of a surface, or anything where height carries information.
