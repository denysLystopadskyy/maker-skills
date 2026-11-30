#!/usr/bin/env python3
"""Resolve a Bambu system profile's `inherits` chain into one flat JSON file.

Usage: flatten_profile.py ROOT KIND SRC DST [--keep-inherits] [--set=KEY=VALUE]... [--cool-plate-from-textured]

ROOT is the BBL system profile dir, KIND the sub dir holding parents
(filament, process or machine). Child keys override parent keys; the
`inherits` key is dropped. The Bambu Studio CLI does not resolve `inherits`
for filament files (density/cost fall back to 0, so grams read 0.00).

--keep-inherits         do not flatten, only apply the overrides (the CLI resolves
                        `inherits` itself for process/machine files).
--set=KEY=VALUE         force a string value (used for process overrides).
--cool-plate-from-textured
                        copy *textured_plate_temp* into *cool_plate_temp*.
                        The CLI slices STL input on the Cool Plate and rejects
                        filaments whose cool_plate_temp is 0 (PETG HF); this
                        only unblocks the geometry/support check, the G-code is
                        never printed.
"""
import json
import os
import sys


def flatten(root, kind, d, seen=()):
    parent = d.get("inherits")
    if not parent:
        return dict(d)
    if parent in seen:
        raise SystemExit("inherits loop at " + parent)
    path = os.path.join(root, kind, parent + ".json")
    if not os.path.isfile(path):
        raise SystemExit("missing parent profile: " + path)
    base = flatten(root, kind, json.load(open(path)), seen + (parent,))
    base.update({k: v for k, v in d.items() if k != "inherits"})
    return base


def main(argv):
    if len(argv) < 5:
        sys.stderr.write(__doc__)
        return 2
    root, kind, src, dst = argv[1:5]
    keep = "--keep-inherits" in argv[5:]
    out = json.load(open(src)) if keep else flatten(root, kind, json.load(open(src)))
    if not keep:
        out.pop("inherits", None)
    for arg in argv[5:]:
        if arg == "--keep-inherits":
            continue
        if arg == "--cool-plate-from-textured":
            for suffix in ("", "_initial_layer"):
                key = "textured_plate_temp" + suffix
                if key in out:
                    out["cool_plate_temp" + suffix] = out[key]
        elif arg.startswith("--set="):
            k, _, v = arg[6:].partition("=")
            out[k] = v
        else:
            sys.stderr.write("unknown option " + arg + "\n")
            return 2
    with open(dst, "w") as fh:
        json.dump(out, fh, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
