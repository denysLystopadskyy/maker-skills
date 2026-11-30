#!/usr/bin/env python3
"""Generate closed, manifold, outward-oriented binary STL fixtures (mm, Z up, resting on Z=0).

Usage: python3 make_fixtures.py OUT_DIR

Writes slot25.stl, slot101.stl (dovetail-slot blocks) and bump_rail.stl.
Each solid is one watertight shell: faces are polygons that meet only along
shared, matching edges (no internal faces, no T-junctions). Stdlib only.
"""
import math
import os
import struct
import sys

TAN60 = math.tan(math.radians(60))


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _normal(t):
    n = _cross(_sub(t[1], t[0]), _sub(t[2], t[0]))
    ln = math.sqrt(sum(c * c for c in n)) or 1.0
    return tuple(c / ln for c in n)


def write_stl(path, tris):
    """Write a binary STL; normals are computed from the CCW winding."""
    with open(path, "wb") as f:
        f.write(b"maker-skills fixture".ljust(80, b"\0"))
        f.write(struct.pack("<I", len(tris)))
        for t in tris:
            f.write(struct.pack("<12fH", *_normal(t), *t[0], *t[1], *t[2], 0))


def _newell(poly):
    n = [0.0, 0.0, 0.0]
    for i, p in enumerate(poly):
        q = poly[(i + 1) % len(poly)]
        n[0] += (p[1] - q[1]) * (p[2] + q[2])
        n[1] += (p[2] - q[2]) * (p[0] + q[0])
        n[2] += (p[0] - q[0]) * (p[1] + q[1])
    return n


def face(poly, outward):
    """Triangulate a simple planar polygon (ear clipping, no new vertices),
    wound CCW as seen from the side `outward` points to."""
    n = _newell(poly)
    if sum(a * b for a, b in zip(n, outward)) < 0:
        poly = poly[::-1]
        n = [-c for c in n]
    axis = max(range(3), key=lambda i: abs(n[i]))
    u, v = (axis + 1) % 3, (axis + 2) % 3  # CCW about +axis
    flip = -1 if n[axis] < 0 else 1

    def p2(p):
        return (p[u] * flip, p[v])

    def area2(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    idx = list(range(len(poly)))
    out = []
    while len(idx) > 3:
        for k in range(len(idx)):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            a, b, c = p2(poly[i0]), p2(poly[i1]), p2(poly[i2])
            if area2(a, b, c) <= 1e-12:
                continue
            if any(j not in (i0, i1, i2) and all(
                    s >= -1e-12 for s in (area2(a, b, p2(poly[j])), area2(b, c, p2(poly[j])),
                                          area2(c, a, p2(poly[j]))))
                   for j in idx):
                continue
            out.append((poly[i0], poly[i1], poly[i2]))
            idx.pop(k)
            break
        else:
            raise ValueError("cannot triangulate polygon")
    out.append(tuple(poly[i] for i in idx))
    return out


def slot_block(width, narrow, length=70.0, thick=8.0, depth=4.3, slot_len=64.0):
    """Block with a dovetail slot: narrow opening `narrow` on the bed face (Z=0),
    60 degree flanks widening upward to the ceiling at Z=depth; slot is open at Y=0
    and closed at Y=slot_len."""
    w, a = width / 2, narrow / 2
    b = a + depth / TAN60
    c, s, L, H = depth, slot_len, length, thick
    A0, B0, C0, D0 = (-a, 0, 0), (-b, 0, c), (b, 0, c), (a, 0, 0)
    A1, B1, C1, D1 = (-a, s, 0), (-b, s, c), (b, s, c), (a, s, 0)
    tris = []
    # front (Y=0): rectangle with the dovetail notch cut out of the bed edge
    tris += face([(-w, 0, 0), A0, B0, C0, D0, (w, 0, 0), (w, 0, H), (-w, 0, H)], (0, -1, 0))
    tris += face([(-w, L, 0), (w, L, 0), (w, L, H), (-w, L, H)], (0, 1, 0))
    tris += face([(-w, 0, 0), (-w, L, 0), (-w, L, H), (-w, 0, H)], (-1, 0, 0))
    tris += face([(w, 0, 0), (w, L, 0), (w, L, H), (w, 0, H)], (1, 0, 0))
    tris += face([(-w, 0, H), (w, 0, H), (w, L, H), (-w, L, H)], (0, 0, 1))
    # bed face (Z=0): U-shaped, material either side of the slot plus the closed end
    tris += face([(-w, 0, 0), A0, A1, D1, D0, (w, 0, 0), (w, L, 0), (-w, L, 0)], (0, 0, -1))
    # slot: flanks, ceiling, closed end wall (all face into the slot void)
    tris += face([A0, B0, B1, A1], (1, 0, -1))      # left flank, normal toward slot interior
    tris += face([D0, C0, C1, D1], (-1, 0, -1))     # right flank
    tris += face([B0, C0, C1, B1], (0, 0, -1))      # ceiling
    tris += face([A1, B1, C1, D1], (0, -1, 0))      # end wall
    return tris


def bump_rail():
    """Rail 20x64x4 (Z 0.6..4.6) on a 12x3x0.6 bump (Y 6..9) at Z=0..0.6."""
    rx, ry, z0, z1 = 10.0, 64.0, 0.6, 4.6
    bx, by0, by1 = 6.0, 6.0, 9.0
    O = [(-rx, 0, z0), (rx, 0, z0), (rx, ry, z0), (-rx, ry, z0)]
    I = [(-bx, by0, z0), (bx, by0, z0), (bx, by1, z0), (-bx, by1, z0)]
    tris = []
    for i in range(4):  # rail underside: frame around the bump footprint
        j = (i + 1) % 4
        tris += face([O[i], O[j], I[j], I[i]], (0, 0, -1))
    T = [(x, y, z1) for x, y, _ in O]
    tris += face(T, (0, 0, 1))
    for i in range(4):  # rail sides
        j = (i + 1) % 4
        mid = ((O[i][0] + O[j][0]) / 2, (O[i][1] + O[j][1]) / 2)
        cx, cy = 0, ry / 2
        tris += face([O[i], O[j], T[j], T[i]], (mid[0] - cx, mid[1] - cy, 0))
    # bump: bottom on Z=0 and four sides (its top is the hole in the rail underside)
    B0 = [(x, y, 0.0) for x, y, _ in I]
    tris += face(B0, (0, 0, -1))
    for i in range(4):
        j = (i + 1) % 4
        mid = ((I[i][0] + I[j][0]) / 2, (I[i][1] + I[j][1]) / 2)
        tris += face([B0[i], B0[j], I[j], I[i]], (mid[0], mid[1] - (by0 + by1) / 2, 0))
    return tris


def main(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    write_stl(os.path.join(out_dir, "slot25.stl"), slot_block(60, 20))
    write_stl(os.path.join(out_dir, "slot101.stl"), slot_block(120, 96))
    write_stl(os.path.join(out_dir, "bump_rail.stl"), bump_rail())


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: make_fixtures.py OUT_DIR")
    main(sys.argv[1])
