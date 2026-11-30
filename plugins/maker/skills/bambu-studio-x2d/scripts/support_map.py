#!/usr/bin/env python3
"""Summarise where a Bambu Studio G-code file puts support material.

Usage: python3 support_map.py PLATE.gcode

Prints one JSON object:
  {"layers": <int>, "z_min": <float|null>, "z_max": <float|null>,
   "bbox": [x0, y0, x1, y1] | null}

Only extruding moves (G1/G2/G3 with a positive E in relative-extrusion
mode, as Bambu G-code uses) that happen inside a `; FEATURE: Support...`
block (Support, Support interface, Support transition) are counted.
`layers` is the number of distinct `; Z_HEIGHT:` layers that contain such
moves; z_min/z_max are the lowest/highest of those layer heights; bbox is the
XY bounding box (mm) of the extrusion start and end points. Empty result:
layers 0, z_min/z_max/bbox null.
"""
import json
import re
import sys

_AXIS = re.compile(r"([XYZE])(-?\d*\.?\d+)")


def support_map(path):
    z = None
    in_support = False
    x = y = None
    layers = set()
    x0 = y0 = x1 = y1 = None
    with open(path, "r", errors="replace") as fh:
        for raw in fh:
            line = raw.strip()
            if line.startswith(";"):
                if line.startswith("; Z_HEIGHT:"):
                    try:
                        z = round(float(line.split(":", 1)[1]), 4)
                    except ValueError:
                        pass
                elif line.startswith("; FEATURE:"):
                    in_support = line.split(":", 1)[1].strip().startswith("Support")
                continue
            if not line or line[0] != "G" or line[1:2] not in "123":
                continue
            code = line.split(None, 1)[0]
            if code not in ("G1", "G2", "G3"):
                continue
            ax = {k: float(v) for k, v in _AXIS.findall(line.split(";", 1)[0])}
            nx, ny = ax.get("X", x), ax.get("Y", y)
            if in_support and ax.get("E", 0.0) > 0 and nx is not None and ny is not None:
                pts = [(nx, ny)]
                if x is not None and y is not None:
                    pts.append((x, y))
                for px, py in pts:
                    x0 = px if x0 is None else min(x0, px)
                    x1 = px if x1 is None else max(x1, px)
                    y0 = py if y0 is None else min(y0, py)
                    y1 = py if y1 is None else max(y1, py)
                if z is not None:
                    layers.add(z)
            x, y = nx, ny
    return {
        "layers": len(layers),
        "z_min": min(layers) if layers else None,
        "z_max": max(layers) if layers else None,
        "bbox": [round(v, 3) for v in (x0, y0, x1, y1)] if x0 is not None else None,
    }


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.stderr.write(__doc__)
        sys.exit(2)
    print(json.dumps(support_map(sys.argv[1])))
