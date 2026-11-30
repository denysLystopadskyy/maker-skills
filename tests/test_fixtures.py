"""Tests for the generated FDM fixtures (tests/fixtures/make_fixtures.py)."""
import math
import os
import struct
import subprocess
import sys
import tempfile
import unittest
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "fixtures", "make_fixtures.py")
NAMES = ("slot25.stl", "slot101.stl", "bump_rail.stl")
TAN60 = math.tan(math.radians(60))


def read_stl(path):
    with open(path, "rb") as f:
        data = f.read()
    (n,) = struct.unpack_from("<I", data, 80)
    assert len(data) == 84 + 50 * n, "header triangle count does not match file size"
    tris = []
    for i in range(n):
        v = struct.unpack_from("<12f", data, 84 + 50 * i)
        tris.append(tuple(tuple(round(c, 4) for c in v[3 + 3 * k:6 + 3 * k]) for k in range(3)))
    return tris


def signed_volume(tris):
    vol = 0.0
    for a, b, c in tris:
        vol += (a[0] * (b[1] * c[2] - b[2] * c[1])
                - a[1] * (b[0] * c[2] - b[2] * c[0])
                + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6.0
    return vol


def slot_volume(block_w, narrow):
    depth = 4.3
    half_top = narrow / 2 + depth / TAN60
    area = (narrow / 2 + half_top) * depth
    return block_w * 70 * 8 - area * 64


class FixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        subprocess.run([sys.executable, SCRIPT, cls.tmp.name], check=True)
        cls.meshes = {n: read_stl(os.path.join(cls.tmp.name, n))
                      for n in NAMES if os.path.exists(os.path.join(cls.tmp.name, n))}

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_files_exist(self):
        for n in NAMES:
            self.assertTrue(os.path.isfile(os.path.join(self.tmp.name, n)), n)

    def test_closed_manifold(self):
        for n, tris in self.meshes.items():
            und = Counter()
            directed = Counter()
            for t in tris:
                for i in range(3):
                    a, b = t[i], t[(i + 1) % 3]
                    und[frozenset((a, b))] += 1
                    directed[(a, b)] += 1
            self.assertTrue(all(c == 2 for c in und.values()), n + ": edge not used exactly twice")
            for (a, b), c in directed.items():
                self.assertEqual(c, 1, n + ": duplicate directed edge")
                self.assertEqual(directed.get((b, a)), 1, n + ": inconsistent winding")

    def test_outward_normals_volume(self):
        expect = {"slot25.stl": slot_volume(60, 20), "slot101.stl": slot_volume(120, 96),
                  "bump_rail.stl": 20 * 64 * 4 + 12 * 3 * 0.6}
        for n, tris in self.meshes.items():
            self.assertGreater(signed_volume(tris), 0, n)
            self.assertAlmostEqual(signed_volume(tris), expect[n], delta=0.05, msg=n)

    def test_bump_rail_flat_area_at_z0(self):
        tris = self.meshes["bump_rail.stl"]
        self.assertEqual(min(v[2] for t in tris for v in t), 0)
        area = 0.0
        for t in tris:
            if all(v[2] == 0 for v in t):
                ax, ay = t[1][0] - t[0][0], t[1][1] - t[0][1]
                bx, by = t[2][0] - t[0][0], t[2][1] - t[0][1]
                cross = ax * by - ay * bx
                self.assertLess(cross, 0, "flat Z=0 triangle must face -Z")
                area += abs(cross) / 2
        self.assertLessEqual(area, 36 + 1e-6)
        self.assertAlmostEqual(area, 36, places=3)

    def test_slot101_bbox(self):
        pts = [v for t in self.meshes["slot101.stl"] for v in t]
        mins = [min(p[i] for p in pts) for i in range(3)]
        maxs = [max(p[i] for p in pts) for i in range(3)]
        self.assertEqual([round(maxs[i] - mins[i], 3) for i in range(3)], [120, 70, 8])
        self.assertEqual(mins[2], 0)

    def test_slot_geometry(self):
        tris = self.meshes["slot25.stl"]
        z0_xs = {v[0] for t in tris for v in t if v[2] == 0 and v[1] == 0}
        self.assertTrue({-10.0, 10.0} <= z0_xs)
        ceil = {v[0] for t in tris for v in t if v[2] == 4.3}
        self.assertAlmostEqual(max(ceil), 10 + 4.3 / TAN60, places=3)


if __name__ == "__main__":
    unittest.main()
