"""Run: <venv python> -m unittest discover -s tests/photo_measure   (needs opencv-python-headless, numpy, pillow)"""
import json, os, subprocess, sys, tempfile, unittest
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "../../plugins/maker/skills/photo-measure/scripts")]
import scene
import measure as M

CLI = os.path.join(HERE, "../../plugins/maker/skills/photo-measure/scripts/measure.py")


class T(unittest.TestCase):
    def shot(self, cam, boxes=(), exif=True, **k):
        p = os.path.join(self.tmp.name, "p.jpg")
        scene.save(p, cam, scene.render(cam, boxes, **k), exif)
        return p

    def setUp(self): self.tmp = tempfile.TemporaryDirectory()
    def tearDown(self): self.tmp.cleanup()

    def size(self, photo, *segs, level="plate"):
        return [r["mm"] for r in M.Photo(photo).sizes(segs, level)]

    def assertMm(self, got, want, tol):
        self.assertLessEqual(abs(got - want), tol, "got %.2f want %.2f tol %.2f" % (got, want, tol))

    def test_flat_item_on_plate_several_angles(self):
        for tilt, az, roll in ((0, 0, 0), (25, 20, 10), (45, -60, 90), (30, 170, 0)):
            with self.subTest(tilt=tilt, az=az):
                p = self.shot(scene.Cam(tilt, az, roll=roll), [dict(x=60, y=70, w=82, d=45, z0=0, h=0.5)])
                a, b = self.size(p, (59, 92, 143, 92), (101, 69, 101, 116), level="plate+0.5")
                self.assertMm(a, 82, 0.5); self.assertMm(b, 45, 0.5)

    def test_item_edges_on_and_next_to_grid_lines(self):
        for off in (-0.8, -0.4, 0, 0.4, 0.8):
            with self.subTest(off=off):
                p = self.shot(scene.Cam(20, 20), [dict(x=60 + off, y=70 + off, w=70, d=40, z0=0, h=0.5)])
                a, b = self.size(p, (59, 92, 131, 92), (101, 69, 101, 111), level="plate+0.5")
                self.assertMm(a, 70, 0.5); self.assertMm(b, 40, 0.5)

    def test_big_flat_item_reaching_the_outer_grid(self):
        for x, y, w, d in ((29.6, 62, 140.8, 70), (62, 30, 71, 130), (50, 100, 100, 50)):       # edges on thin and thick lines
            with self.subTest(x=x, y=y):
                p = self.shot(scene.Cam(25, 15), [dict(x=x, y=y, w=w, d=d, z0=0, h=0.5)])
                a, b = self.size(p, (x - 1, y + d / 2 + 3, x + w + 1, y + d / 2 + 3), (x + w / 2 + 3, y - 1, x + w / 2 + 3, y + d + 1), level="plate+0.5")
                self.assertMm(a, w, 0.6); self.assertMm(b, d, 0.6)

    def test_raised_top_needs_level(self):
        p = self.shot(scene.Cam(30, 20), [dict(x=60, y=70, w=80, d=50, z0=0, h=40)])
        good, = self.size(p, (59, 95, 141, 95), level="plate+40")
        self.assertMm(good, 80, 0.8)
        h0 = M.Photo(p)
        q = h0.to_level(h0.to_px([(60, 95), (140, 95)], 40), 0)      # same pixels read on the plate plane
        self.assertGreater(np.linalg.norm(q[1] - q[0]), 83)          # the error the level removes

    def test_soft_edge_between_top_and_its_own_side(self):
        for tilt, az in ((38, 22), (45, -35), (30, 60)):
            with self.subTest(tilt=tilt, az=az):
                p = self.shot(scene.Cam(tilt, az, 420, (100, 95, 10)), [dict(x=63, y=66, w=74, d=52, z0=0, h=36)])
                a, b = M.Photo(p).sizes([(62, 92, 138, 92), (100, 65, 100, 119)], "plate+36")
                self.assertEqual(a["notes"] + b["notes"], [])
                self.assertMm(a["mm"], 74, a["plus_minus"]); self.assertMm(b["mm"], 52, b["plus_minus"])

    def test_thin_visible_wall_is_flagged_and_widens_the_range(self):
        p = self.shot(scene.Cam(42, -10, 560, (95, 100, 10)), [dict(x=59.3, y=80, w=71.5, d=52, z0=0, h=17.6, color=(84, 135, 169))])
        r, = M.Photo(p).sizes([(58.3, 106, 131.5, 106)], "plate+17.6")
        self.assertTrue(any("two edges" in n for n in r["notes"]), r)
        self.assertMm(r["mm"], 71.5, r["plus_minus"])

    def test_hand_picked_point_gets_a_wider_range(self):
        ph = M.Photo(self.shot(scene.Cam(20, 10)))
        r, = ph.sizes([(60, 155, 140, 155)], snap=False)
        self.assertGreaterEqual(r["plus_minus"], 1.0)

    def test_item_beside_plate_on_table(self):
        cam = scene.Cam(35, 10, 1100, (260, 100, 0))
        p = self.shot(cam, [dict(x=240, y=20, w=300, d=150, z0=-3, h=1)])
        r, = self.size(p, (239, 95, 541, 95), level="table+1")
        self.assertMm(r, 300, 2.5)

    def test_height_of_standing_item(self):
        for exif in (True, False):
            with self.subTest(exif=exif):
                cam = scene.Cam(50, 15, 900, (150, 100, 40))
                p = self.shot(cam, [dict(x=230, y=60, w=60, d=60, z0=-3, h=150)], exif)
                top = cam.project([(230, 60, 147)])[0]
                r = M.Photo(p).height((230, 60), top, "table")
                self.assertMm(r["mm"], 150, 2.5)

    def test_height_survives_a_sloppy_top_point(self):
        for tilt, az, rot, (bx, by) in ((42, -28, -12, (91, 0)), (38, 22, 8, (0, 0)), (48, 10, 0, (0, 0))):
            cam = scene.Cam(tilt, az, 520, (95, 100, 10))
            p = self.shot(cam, [dict(x=58, y=72, w=91, d=43, z0=0, h=27, rot=rot, color=(150, 140, 60))])
            c, s = np.cos(np.radians(rot)), np.sin(np.radians(rot))
            foot = (58 + c * bx - s * by, 72 + s * bx + c * by)
            for off in ((2, -12), (-4, 10), (0, 0)):
                with self.subTest(tilt=tilt, off=off):
                    r = M.Photo(p).height(foot, cam.project([(*foot, 27)])[0] + off, "plate")
                    self.assertMm(r["mm"], 27, min(0.8, r["plus_minus"]))

    def test_flat_shot_without_exif_refuses_height(self):
        p = self.shot(scene.Cam(0, 0), [], exif=False)
        with self.assertRaises(M.MeasureError): M.Photo(p).height((100, 100), (2000, 1500), "plate")

    def test_overhead_without_exif_with_known_height_and_lens(self):
        p = self.shot(scene.Cam(3, 40, 520, w=1600, h=1200), [dict(x=70, y=62, w=48, d=66, z0=0, h=55)], exif=False)
        with self.assertRaises(M.MeasureError): M.Photo(p).sizes([(68, 95, 120, 95)], "plate+55")
        a, b = M.Photo(p, f35=25).sizes([(69, 95, 119, 95), (94, 61, 94, 129)], "plate+55")
        self.assertMm(a["mm"], 48, a["plus_minus"]); self.assertMm(b["mm"], 66, b["plus_minus"])

    def test_dim_and_pasted_small_photo(self):
        p = self.shot(scene.Cam(30, 20, 700, w=1280, h=960), [dict(x=60, y=70, w=82, d=45, z0=0, h=0.5)], light=0.4, noise=5)
        r, = self.size(p, (59, 92, 143, 92), level="plate+0.5")
        self.assertMm(r, 82, 1.0)

    def test_two_markers_still_work_with_warning(self):
        p = self.shot(scene.Cam(20, 0), [dict(x=60, y=70, w=82, d=45, z0=0, h=0.5)], hide=(-12, 155, 212, 212))
        ph = M.Photo(p); self.assertEqual(ph.check()["markers_found"], 2)
        self.assertTrue(any("markers" in w for w in ph.check()["warnings"]))
        self.assertMm(ph.sizes([(59, 92, 143, 92)], "plate+0.5")[0]["mm"], 82, 1.2)

    def test_uncertainty_covers_the_error_and_grows_far_away(self):
        misses = 0; n = 0
        for seed in range(6):
            p = self.shot(scene.Cam(20 + 5 * seed, 25 * seed), [dict(x=55, y=60, w=90, d=60, z0=0, h=0.5)], seed=seed)
            for r, t in zip(M.Photo(p).sizes([(54, 90, 146, 90), (100, 59, 100, 121)], "plate+0.5"), (90, 60)):
                n += 1; misses += abs(r["mm"] - t) > r["plus_minus"]
        self.assertLessEqual(misses, 1, "%d of %d outside the stated range" % (misses, n))
        ph = M.Photo(self.shot(scene.Cam(30, 0, 1500, (300, 100, 0))))
        near, = ph.sizes([(50, 100, 150, 100)], "plate", snap=False); far, = ph.sizes([(600, 100, 700, 100)], "plate", snap=False)
        self.assertGreater(far["plus_minus"], near["plus_minus"])

    def test_calibration_scales_result(self):
        p = self.shot(scene.Cam(20, 20), [dict(x=60, y=70, w=80, d=45, z0=0, h=0.5)], plate_scale=0.99)
        cfg = os.path.join(self.tmp.name, "c.json")
        plate = json.load(open(M.DEFAULT_PLATE)); plate.update(scale_x=0.99, scale_y=0.99, calibrated=True)
        json.dump(plate, open(cfg, "w"))
        self.assertMm(M.Photo(p, cfg).sizes([(59, 92, 141, 92)], "plate+0.5")[0]["mm"], 80, 0.5)

    def test_calibrate_command(self):
        out = os.path.join(self.tmp.name, "cal", "plate.json")
        self.assertAlmostEqual(M.calibrate(183.08, 184.92, out)["scale_x"], 0.995, 4)
        p = self.shot(scene.Cam(20, 20)); self.assertNotIn("plate not calibrated", str(M.Photo(p, out).check()))
        with self.assertRaises(M.BadInput): M.calibrate(200, 200, out)

    def test_no_plate_is_a_clear_error(self):
        from PIL import Image
        p = os.path.join(self.tmp.name, "n.jpg"); Image.new("RGB", (800, 600), (120, 110, 90)).save(p)
        r = subprocess.run([sys.executable, CLI, "check", p], capture_output=True, text=True)
        self.assertEqual(r.returncode, 3); self.assertIn("plate not found", r.stderr)

    def test_cli_writes_view_and_proof(self):
        p = self.shot(scene.Cam(25, 20), [dict(x=60, y=70, w=82, d=45, z0=0, h=0.5)])
        v, c = (os.path.join(self.tmp.name, n) for n in ("v.png", "c.png"))
        run = lambda *a: subprocess.run([sys.executable, CLI, *a], capture_output=True, text=True, check=True).stdout
        run("view", p, "-o", v); run("view", p, "--raw", "--area", "1000,1000,1500,1400", "-o", v)
        out = json.loads(run("size", p, "--plate", M.DEFAULT_PLATE, "--seg", "59,92,143,92", "--level", "plate+0.5", "-o", c))
        self.assertMm(out["results"][0]["mm"], 82, 0.5); self.assertTrue(os.path.getsize(v) and os.path.getsize(c))


if __name__ == "__main__": unittest.main()
