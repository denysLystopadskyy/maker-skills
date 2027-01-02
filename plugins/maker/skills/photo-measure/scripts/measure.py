#!/usr/bin/env python3
"""Real sizes from one photo that shows the printed measuring plate.

  measure.py check  PHOTO                                  is the plate readable, how good is the photo
  measure.py view   PHOTO -o out.png [--level L] [--area x0,y0,x1,y1]   flattened picture with mm axes
  measure.py view   PHOTO -o out.png --raw [--area u0,v0,u1,v1]         original photo with pixel axes
  measure.py size   PHOTO --seg x1,y1,x2,y2 [--seg ...] [--level L] [--no-snap] [-o proof.png]
  measure.py height PHOTO --foot x,y --top u,v [--foot-level L] [--no-snap] [-o proof.png]
  measure.py calibrate --x MM --y MM                       store the real size of your print (nominal 184 x 184)

Coordinates are plate mm: origin at the ruler's printed 0, x right, y up; values outside the plate are fine.
A LEVEL is the height of the plane you measure in: plate, table, plate+40, table+118 (mm).
"table" is the surface the plate lies on, one plate thickness below the pattern.
Exit codes: 0 ok, 2 bad usage or unreadable file, 3 plate not found, 4 this photo cannot answer the question.
"""
import argparse
import json
import math
import os
import re
import subprocess
import sys
import tempfile

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

DEFAULT_PLATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plates", "square-220.json")
USER_PLATE = os.path.join(os.path.expanduser("~"), ".config", "maker", "measuring-plate.json")   # survives plugin updates
MIN_TILT_FOR_FOCAL = 12.0      # below this tilt the plate alone says nothing about the lens
PRINT_SCALE_ERR = 0.003        # uncalibrated print: assumed 0.3 % size error
CAL_SCALE_ERR = 0.0005
EYE_MM = 0.4                   # a point read off a picture by eye, one sigma
DRAWS = 150


class MeasureError(Exception):
    code = 4


class PlateNotFound(MeasureError):
    code = 3


class BadInput(MeasureError):
    code = 2


def load(path):
    """RGB array (EXIF rotation applied) and the 35 mm equivalent focal length, or None."""
    if not os.path.isfile(path):
        raise BadInput("no such file: " + path)
    tmp = None
    try:
        if path.lower().endswith((".heic", ".heif")):
            tmp = tempfile.NamedTemporaryFile(suffix=".jpg", delete=False).name
            r = subprocess.run(["sips", "-s", "format", "jpeg", path, "--out", tmp], capture_output=True, text=True)
            if r.returncode:
                raise BadInput("cannot convert HEIC, export the photo as JPEG: " + r.stderr.strip())
            path = tmp
        try:
            im = Image.open(path)
            f35 = im.getexif().get_ifd(0x8769).get(0xA405)
            im = ImageOps.exif_transpose(im).convert("RGB")
        except OSError as e:
            raise BadInput("cannot read image: %s" % e)
        return np.array(im), (float(f35) if f35 else None)
    finally:
        if tmp and os.path.exists(tmp):
            os.unlink(tmp)


def apply_h(H, pts):
    p = np.c_[np.asarray(pts, float).reshape(-1, 2), np.ones(len(np.asarray(pts).reshape(-1, 2)))] @ H.T
    return p[:, :2] / p[:, 2:]


class Photo:
    def __init__(self, path, plate=None, f35=None):
        with open(plate or DEFAULT_PLATE) as f:
            self.plate = json.load(f)
        self.img, self.f35 = load(path)
        self.assumed = bool(f35) and not self.f35
        self.f35 = self.f35 or f35
        self.h, self.w = self.img.shape[:2]
        self.thick = float(self.plate["thickness"])
        self.ids, self.px = self._detect()
        by = {m["id"]: m for m in self.plate["markers"]}
        k = np.array([self.plate.get("scale_x", 1.0), self.plate.get("scale_y", 1.0)])
        self.mm = np.concatenate([np.array([[m["x"], m["y"] + m["size"]], [m["x"] + m["size"], m["y"] + m["size"]],
                                            [m["x"] + m["size"], m["y"]], [m["x"], m["y"]]], float) * k
                                  for m in (by[i] for i in self.ids)])
        self.H, self.rms = self._homography(self.px)
        self._camera()

    # ---- plate and camera -------------------------------------------------
    def _detect(self):
        """Markers, tried in several grey versions: red ink is nearly black in the green channel."""
        d = cv2.aruco.getPredefinedDictionary(getattr(cv2.aruco, self.plate["dictionary"]))
        p = cv2.aruco.DetectorParameters()
        p.cornerRefinementMethod = cv2.aruco.CORNER_REFINE_SUBPIX
        p.minMarkerPerimeterRate = 0.01
        p.adaptiveThreshWinSizeMax = 53
        det = cv2.aruco.ArucoDetector(d, p)
        g = self.img[:, :, 1]
        known = {m["id"] for m in self.plate["markers"]}
        best = ([], None)
        for make in (lambda: g, lambda: cv2.cvtColor(self.img, cv2.COLOR_RGB2GRAY),
                     lambda: cv2.createCLAHE(3.0, (8, 8)).apply(g), lambda: self.img.min(axis=2)):
            grey = np.ascontiguousarray(make())
            zoom = 2 if max(self.w, self.h) < 2000 else 1
            if zoom > 1:
                grey = cv2.resize(grey, None, fx=zoom, fy=zoom, interpolation=cv2.INTER_CUBIC)
            corners, ids, _ = det.detectMarkers(grey)
            found = {}
            for c, i in zip(corners, [] if ids is None else np.ravel(ids)):
                if int(i) in known and int(i) not in found:
                    found[int(i)] = (c.reshape(4, 2) + 0.5) / zoom - 0.5
            if len(found) > len(best[0]):
                best = (sorted(found), np.concatenate([found[i] for i in sorted(found)]).astype(float))
            if len(found) == len(known):
                break
        if not best[0]:
            raise PlateNotFound("plate not found: no corner marker is readable. Retake with all four corner "
                                "markers visible, sharp, without glare, and the plate larger in the frame")
        return best

    def _homography(self, px):
        H, _ = cv2.findHomography(self.mm, px, 0)
        if H is None:
            raise MeasureError("the markers give no usable geometry")
        return H, float(np.sqrt(np.mean(np.sum((apply_h(H, self.mm) - px) ** 2, 1))))

    def _pose(self, f, px):
        K = np.array([[f, 0, (self.w - 1) / 2], [0, f, (self.h - 1) / 2], [0, 0, 1.0]])
        obj = np.c_[self.mm, np.zeros(len(self.mm))]
        ok, rv, tv, err = cv2.solvePnPGeneric(obj, px, K, None, flags=cv2.SOLVEPNP_IPPE)
        rv, tv = cv2.solvePnPRefineLM(obj, px, K, None, rv[0], tv[0])
        R = cv2.Rodrigues(rv)[0]
        e = cv2.projectPoints(obj, rv, tv, K, None)[0].reshape(-1, 2) - px
        return K @ np.c_[R, tv], float(np.sqrt(np.mean(np.sum(e ** 2, 1)))), R

    def _fit_focal(self, px, lo=0.4, hi=6.0):
        """Focal length (px) at which the plate looks like a rigid flat square."""
        d = math.hypot(self.w, self.h)
        fs = d * np.geomspace(lo, hi, 25)
        for _ in range(3):
            e = [self._pose(f, px)[1] for f in fs]
            i = int(np.argmin(e))
            fs = np.linspace(fs[max(i - 1, 0)], fs[min(i + 1, len(fs) - 1)], 9)
        return float(fs[int(np.argmin([self._pose(f, px)[1] for f in fs]))])

    def _camera(self):
        d = math.hypot(self.w, self.h)
        self.focal, self.focal_from, self.focal_err = None, "unknown", 0.0
        exif = self.f35 / math.hypot(36, 24) * d if self.f35 else None
        guess = exif or 26 / math.hypot(36, 24) * d
        self.tilt = self._tilt(guess)
        fit = self._fit_focal(self.px) if self.tilt >= MIN_TILT_FOR_FOCAL and len(self.ids) >= 3 else None
        self.exif_mismatch = False
        if exif:
            # a cropped or digitally zoomed photo keeps the old EXIF value: believe the plate if they disagree
            e_exif, e_fit = self._pose(exif, self.px)[1], self._pose(fit, self.px)[1] if fit else None
            if fit and e_exif > 2 * e_fit + 0.5:
                self.exif_mismatch = True
            else:
                self.focal, self.focal_from, self.focal_err = exif, ("assumed" if self.assumed else "exif"), (0.08 if self.assumed else 0.03)
        if self.focal is None and fit:
            self.focal, self.focal_from = fit, "plate"
        if self.focal:
            self.P = self._pose(self.focal, self.px)[0]
            self.tilt = self._tilt(self.focal)

    def _tilt(self, f):
        return math.degrees(math.acos(min(1.0, abs(self._pose(f, self.px)[2][2, 2]))))

    # ---- planes -------------------------------------------------------------
    def level(self, text):
        """'plate', 'table', 'plate+40', 'table+118' -> mm above the pattern."""
        m = re.fullmatch(r"(plate|table)(?:\+(\d+(?:\.\d+)?))?", str(text).replace(" ", ""))
        if not m:
            raise BadInput("bad level %r: use plate, table, plate+MM or table+MM" % text)
        return (-self.thick if m[1] == "table" else 0.0) + float(m[2] or 0)

    def plane(self, z, H=None, P=None):
        if z == 0:
            return self.H if H is None else H
        P = P if P is not None else getattr(self, "P", None)
        if P is None:
            if abs(z) <= self.thick:            # thin step, unknown lens: the plate plane is the best there is
                return self.H if H is None else H
            raise MeasureError("this photo cannot give sizes above the plate: no lens data and the camera looks "
                               "straight down. Retake from about 30-45 degrees, or send the original file")
        return np.c_[P[:, 0], P[:, 1], P[:, 2] * z + P[:, 3]]

    def to_px(self, mm, z):
        return apply_h(self.plane(z), mm)

    def to_level(self, px, z):
        return apply_h(np.linalg.inv(self.plane(z)), px)

    def px_per_mm(self, at, z):
        a = self.to_px([at, (at[0] + 1, at[1]), (at[0], at[1] + 1)], z)
        return float(min(np.linalg.norm(a[1] - a[0]), np.linalg.norm(a[2] - a[0])))

    def _draws(self):
        """Plausible cameras: marker corners moved by their noise, lens by its error."""
        if not hasattr(self, "_mc"):
            rng = np.random.default_rng(0)
            s = max(0.25, self.rms / math.sqrt(2))
            self._mc = []
            for _ in range(DRAWS):
                px = self.px + rng.normal(0, s, self.px.shape)
                H = self._homography(px)[0]
                P = None
                if self.focal:
                    f = self.focal * (1 + rng.normal(0, self.focal_err))
                    if self.focal_from == "plate":
                        f = self._fit_near(px)
                    P = self._pose(f, px)[0]
                self._mc.append((H, P, rng.normal(0, 1, (2, 2))))
        return self._mc

    def _fit_near(self, px):
        fs = self.focal * np.linspace(0.8, 1.25, 10)
        e = np.array([self._pose(f, px)[1] ** 2 for f in fs])
        a, b, _ = np.polyfit(fs, e, 2)
        return float(np.clip(-b / (2 * a), fs[0], fs[-1])) if a > 0 else float(fs[int(np.argmin(e))])

    def _scale_err(self):
        return CAL_SCALE_ERR if self.plate.get("calibrated") else PRINT_SCALE_ERR

    # ---- answers ------------------------------------------------------------
    def check(self):
        c = (100.0, 100.0)
        ppm = self.px_per_mm(c, 0)
        w = []
        if len(self.ids) < 3:
            w.append("only %d of %d markers readable: sizes away from them are weak" % (len(self.ids), len(self.plate["markers"])))
        if self.tilt > 55:
            w.append("camera is very low (%.0f degrees): retake from 30-45 degrees" % self.tilt)
        if ppm < 1.5:
            w.append("plate is small in the photo (%.1f px per mm): move closer" % ppm)
        if self.rms > 1.5:
            w.append("markers do not fit a flat plate (%.1f px): bent plate, blur, or an ultra-wide 0.5x lens" % self.rms)
        if not self.focal:
            w.append("lens unknown: no heights and no sizes above the plate from this photo")
        if self.exif_mismatch:
            w.append("photo looks cropped or zoomed: lens taken from the plate instead of EXIF")
        if not self.plate.get("calibrated"):
            w.append("plate not calibrated: 0.3 % print error assumed")
        return dict(plate=self.plate["name"], photo_px=[self.w, self.h], markers_found=len(self.ids),
                    markers_total=len(self.plate["markers"]), tilt_deg=round(self.tilt, 1),
                    px_per_mm=round(ppm, 2), fit_error_px=round(self.rms, 2), lens=self.focal_from,
                    heights_possible=bool(self.focal), warnings=w)

    def _noise(self):
        """Camera noise of the whole photo (colour distance), from fine detail that edges and patterns do not reach."""
        if not hasattr(self, "_nz"):
            q = self.img.astype(np.float32)
            d = q[:-1, :-1] - q[1:, :-1] - q[:-1, 1:] + q[1:, 1:]
            self._nz = float(np.linalg.norm(1.4826 * np.median(np.abs(d[::4, ::4]), axis=(0, 1)) / 2))
        return self._nz

    def _ink(self):
        """Unit colour step between the plate's ink and its background, as this photo's light shows it."""
        m = np.array([[k["x"], k["y"], k["size"]] for k in self.plate["markers"] if k["id"] in self.ids], float)
        t = np.linspace(0.1, 0.9, 20)
        def mean(off):                             # a line just inside / outside each marker's lower edge
            p = np.concatenate([np.c_[x + t * n, np.full(20, y + off * n)] for x, y, n in m])
            q = np.rint(self.to_px(p, 0)).astype(int)
            q = q[(q >= 0).all(1) & (q[:, 0] < self.w) & (q[:, 1] < self.h)]
            return np.median(self.img[q[:, 1], q[:, 0]], 0) if len(q) else None
        ink, bg = mean(0.08), mean(-0.08)
        if ink is None or bg is None or np.linalg.norm(bg - ink) < 20:
            return None
        return (bg - ink) / np.linalg.norm(bg - ink)

    def _printed(self, mm, tol):
        """True where the plate pattern has (or may have) an edge within tol mm."""
        pat = self.plate.get("pattern")
        if not pat:
            return np.zeros(len(mm), bool)
        p = mm / [self.plate.get("scale_x", 1.0), self.plate.get("scale_y", 1.0)]
        g, (x0, y0, x1, y1) = pat["grid"], self.plate["plate"]
        inside = ((p >= g["from"] - 1) & (p <= g["to"] + 1)).all(1)
        off = np.abs((p - g["from"] + g["step"] / 2) % g["step"] - g["step"] / 2)     # distance to a line's centre
        line = np.rint((p - g["from"]) / g["step"]) * g["step"] + g["from"]              # the line each point is nearest to
        half = np.where(line % g.get("major_step", 1e9) == 0, g.get("major_width", g["width"]), g["width"]) / 2
        on = inside & (np.abs(off - half) < tol).any(1)
        on_plate = (p[:, 0] > x0 - tol) & (p[:, 0] < x1 + tol) & (p[:, 1] > y0 - tol) & (p[:, 1] < y1 + tol)
        b = pat["ruler_band"]
        on |= on_plate & ~((p > [x0 + b, y0 + b]) & (p < [x1 - b, y1 - b])).all(1)
        for m in self.plate["markers"]:
            on |= ((p > [m["x"] - tol, m["y"] - tol]) & (p < [m["x"] + m["size"] + tol, m["y"] + m["size"] + tol])).all(1)
        for x2, y2, x3, y3 in pat.get("boxes", []):
            on |= ((p > [x2 - tol, y2 - tol]) & (p < [x3 + tol, y3 + tol])).all(1)
        for cx, cy, r in pat["circles"]:
            on |= np.hypot(p[:, 0] - cx, p[:, 1] - cy) < r + tol
        return on

    def _snap(self, a, b, z, reach):
        """Move endpoint a along a-b to the strongest edge within reach mm. Returns (point, moved mm, offset of a rival edge)."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        u = (b - a) / np.linalg.norm(b - a)
        n = np.array([-u[1], u[0]])
        step = min(0.5 / max(self.px_per_mm(a, z), 0.2), 0.5)
        k = 3                                     # compare colours 1.5 px either side: soft edges count too
        s = np.arange(-reach - 6 * step, reach + 6.01 * step, step)
        o = np.linspace(-1.5, 1.5, 9)
        px = self.to_px((a + s[:, None, None] * u + o[None, :, None] * n).reshape(-1, 2), z).astype(np.float32)
        v = cv2.remap(self.img, px[:, 0].reshape(len(s), -1), px[:, 1].reshape(len(s), -1), cv2.INTER_LINEAR,
                      borderMode=cv2.BORDER_REPLICATE).astype(float)
        noise = self._noise() / math.sqrt(min(len(o), max(1.0, 3 * self.px_per_mm(a, z))))
        v = v.mean(1)
        v = np.stack([np.convolve(v[:, c], [.25, .5, .25], "same") for c in range(3)], 1)
        dv = v[2 * k:] - v[:-2 * k]
        s = s[k:-k]
        ink = self._ink()
        if ink is not None:                       # our own grid line is not the item's edge
            mid = self.to_level(self.to_px(a + s[:, None] * u, z), 0)
            on = self._printed(mid, 0.3 + 2.5 / max(self.px_per_mm(a, z), 0.5))
            dv[on] -= (dv[on] @ ink)[:, None] * ink
        g = np.linalg.norm(dv, axis=1)
        g[np.abs(s) > reach] = 0
        g[[0, -1]] = 0
        floor = max(6, 5 * noise)                 # below this nothing stands out from the camera's own noise
        near = max(1.2, 3 / max(self.px_per_mm(a, z), 0.2))                     # how well a person points, mm
        i = int(np.argmax(g * np.exp(-(s / near) ** 2 / 2)))
        if g[i] < floor:
            return a, None, None
        # a second edge close by: the far side of a thin visible wall, a chamfer, a shadow
        peak = np.r_[False, (g[1:-1] >= g[:-2]) & (g[1:-1] > g[2:]), False]
        weak = np.where(s > s[i], floor, np.maximum(floor, 0.35 * g[i]))      # inward even a faint edge can be the real one
        other = np.where(peak & (g > weak) & (np.abs(s - s[i]) > max(0.5, 3 * step)))[0]
        rival = float(s[other[np.argmin(np.abs(s[other] - s[i]))]] - s[i]) if len(other) else None
        q = g[i - 1] - 2 * g[i] + g[i + 1]
        d = s[i] + (0.5 * (g[i - 1] - g[i + 1]) / q * step if q < 0 else 0)
        return a + d * u, float(d), rival

    def sizes(self, segs, level="plate", snap=True, reach=3.0):
        z = self.level(level)
        out = []
        for x1, y1, x2, y2 in segs:
            a, b = np.array([x1, y1], float), np.array([x2, y2], float)
            if np.linalg.norm(b - a) < 1:
                raise BadInput("segment shorter than 1 mm")
            by_eye = [max(1.0, EYE_MM * self.px_per_mm(q, z)) for q in (a, b)]      # px
            notes, pick, doubt = [], list(by_eye), 0.0
            if snap:
                r = min(max(reach, 4 / self.px_per_mm(a, z)), np.linalg.norm(b - a) / 3)
                (a2, da, ra), (b2, db, rb) = self._snap(a, b, z, r), self._snap(b, a, z, r)
                for name, d, rival in (("first", da, ra), ("second", db, rb)):
                    if d is None:
                        notes.append("no clear edge near the %s point: used as given" % name)
                    elif rival is not None:
                        doubt += abs(rival)
                        notes.append("two edges %.1f mm apart at the %s point: check the mark in the proof picture" % (abs(rival), name))
                pick = [e if d is None else 0.5 for d, e in zip((da, db), by_eye)]
                a, b = a2, b2
            if z <= 0 and not self.focal:
                notes.append("upper limit if the item has height: its top is closer to the camera and reads too big")
            L = float(np.linalg.norm(b - a))
            ends = self.to_px([a, b], z)
            ls = []
            for H, P, n in self._draws():
                zi = z + (n[0, 0] * 0.02 * abs(z))                   # the level itself is known to about 2 %
                q = apply_h(np.linalg.inv(self.plane(zi, H, P)), ends + n * np.array(pick)[:, None])
                ls.append(np.linalg.norm(q[1] - q[0]))
            pm = 2 * math.hypot(float(np.std(ls)), self._scale_err() * L) + doubt
            out.append(dict(mm=round(L, 2), plus_minus=round(max(pm, 0.2), 2), level=level,
                            from_mm=[round(float(v), 2) for v in a], to_mm=[round(float(v), 2) for v in b], notes=notes))
        return out

    def _snap_up(self, foot, z, reach):
        """Move height z along the vertical above `foot` to the clearest corner within reach mm, or None."""
        P = self.P

        def at(zs):
            zs = np.atleast_1d(zs)
            q = np.c_[np.tile(np.asarray(foot, float), (len(zs), 1)), zs, np.ones(len(zs))] @ P.T
            return q[:, :2] / q[:, 2:]
        c, up = at([z, z + 1.0])
        ppm = float(np.linalg.norm(up - c))
        if ppm < 0.3:
            return None
        n = np.array([-(up - c)[1], (up - c)[0]]) / ppm
        R = int(reach * ppm) + 20
        x0, y0 = np.maximum(c.astype(int) - R, 0)
        x1, y1 = np.minimum(c.astype(int) + R, [self.w, self.h])
        if x1 - x0 < 24 or y1 - y0 < 24:
            return None
        win = cv2.GaussianBlur(self.img[y0:y1, x0:x1].astype(np.float32), (0, 0), 1.2)
        ink = self._ink()
        if ink is not None:                       # drop the ink colour: grid lines that meet the item look like corners
            win = win - (win @ np.float32(ink))[..., None] * np.float32(ink)
        gx, gy = cv2.Sobel(win, cv2.CV_32F, 1, 0, scale=1 / 8), cv2.Sobel(win, cv2.CV_32F, 0, 1, scale=1 / 8)
        xx, yy, xy = (cv2.GaussianBlur((u * v).sum(2), (0, 0), 3) for u, v in ((gx, gx), (gy, gy), (gx, gy)))
        corner = (xx + yy) / 2 - np.sqrt(((xx - yy) / 2) ** 2 + xy ** 2)       # smaller eigenvalue: high only where edges meet
        s = np.arange(-reach, reach + 1e-6, 0.5 / ppm)
        side = np.arange(-4, 4.5, 1)
        q = at(z + s)[:, None] + side[None, :, None] * n - [x0, y0]
        r = cv2.remap(corner, q[..., 0].astype(np.float32), q[..., 1].astype(np.float32), cv2.INTER_LINEAR)
        r = r * (1 - 0.4 * np.abs(s) / reach)[:, None]
        i, j = np.unravel_index(int(np.argmax(r)), r.shape)
        if r[i, j] < max(0.6, 2 * (self._noise() / 4) ** 2):
            return None
        p = np.float32(q[i, j]).reshape(1, 1, 2)
        cx, cy = np.rint(q[i, j]).astype(int)
        near = win[max(cy - 8, 0):cy + 9, max(cx - 8, 0):cx + 9].reshape(-1, 3)
        main = np.linalg.svd(near - near.mean(0), full_matrices=False)[2][0]      # colour direction with most contrast here
        grey = win @ np.float32(main)
        fine = cv2.cornerSubPix(grey, p.copy(), (7, 7), (-1, -1), (3, 40, 0.01)).reshape(2)
        best = fine if np.linalg.norm(fine - q[i, j]) < 6 else q[i, j]
        m = best + [x0, y0]
        return float(z + (m - c) @ (up - c) / ppm ** 2), m

    def height(self, foot, top_px, foot_level="table", snap=True):
        """Height of a point straight above `foot` (plate mm), seen at top_px in the original photo."""
        if not self.focal:
            raise MeasureError("this photo cannot give a height: no lens data and the camera looks straight down. "
                               "Retake from about 45 degrees, or send the original file")
        z0 = self.level(foot_level)
        top = np.asarray(top_px, float)

        def solve(P, foot, top):
            base = P @ np.array([foot[0], foot[1], 0, 1.0])
            up = P[:, 2]
            A = np.array([up[0] - top[0] * up[2], up[1] - top[1] * up[2]])
            b = np.array([top[0] * base[2] - base[0], top[1] * base[2] - base[1]])
            return float(A @ b / (A @ A))
        z = solve(self.P, foot, top)
        miss = float(np.linalg.norm(self.to_px([foot], z)[0] - top))
        foot_px = self.to_px([foot], z0)[0]
        notes = []
        foot_sd = max(1.5, EYE_MM * self.px_per_mm(foot, z0))
        top_sd = max(3.0, 2 * EYE_MM * self.px_per_mm(foot, z))      # a corner read by eye in the original photo
        if snap:
            hit = self._snap_up(foot, z, float(np.clip(0.15 * (z - z0), 3, 12)))
            if hit:
                top, top_sd = hit[1], 1.0
                z = solve(self.P, foot, top)
            else:
                notes.append("no clear edge near the top point: used as given")
        hs = []
        for H, P, n in self._draws():
            f = apply_h(np.linalg.inv(self.plane(z0, H, P)), foot_px + foot_sd * n[0])[0]
            hs.append(solve(P, f, top + top_sd * n[1]))
        h = z - z0
        if self.tilt < 25:
            notes.append("camera is nearly overhead: heights are weak, retake from about 45 degrees")
        if not (snap and hit) and miss > max(8, 0.03 * np.linalg.norm(foot_px - top)):
            notes.append("top point is %.0f px off the vertical above the foot: pick the corner straight above it" % miss)
        pm = 2 * math.hypot(float(np.std(hs)), self._scale_err() * h)
        return dict(mm=round(h, 2), plus_minus=round(max(pm, 0.3), 2), foot_level=foot_level,
                    top_px=[round(float(v), 1) for v in top], notes=notes)

    # ---- pictures -------------------------------------------------------------
    def view(self, level="plate", area=None, max_px=1500):
        z = self.level(level)
        if area is None:
            area = self._auto_area(z)
        x0, y0, x1, y1 = area
        if x1 <= x0 or y1 <= y0:
            raise BadInput("area must be x0,y0,x1,y1 with x1 > x0 and y1 > y0")
        s = min(max_px / max(x1 - x0, y1 - y0), 40)
        W, Hh = int(round((x1 - x0) * s)), int(round((y1 - y0) * s))
        A = np.array([[1 / s, 0, x0], [0, -1 / s, y1], [0, 0, 1.0]])            # output px -> mm
        out = cv2.warpPerspective(self.img, self.plane(z) @ A, (W, Hh),
                                  flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderValue=(40, 40, 40))
        return axes(out, x0, y1, s, -1, "mm, level %s" % level), (x0, y1, s)

    def _auto_area(self, z):
        M = np.linalg.inv(self.plane(z))
        g = np.stack(np.meshgrid(np.linspace(0, self.w, 30), np.linspace(0, self.h, 30)), -1).reshape(-1, 2)
        p = np.c_[g, np.ones(len(g))] @ M.T
        ref = (M @ np.append(self.px.mean(0), 1))[2]
        p = p[p[:, 2] * np.sign(ref) > abs(ref) * 0.25]
        q = p[:, :2] / p[:, 2:]
        lo, hi = np.maximum(q.min(0), -500), np.minimum(q.max(0), 700)
        return [float(v) for v in (*np.floor(lo), *np.ceil(hi))]

    def raw(self, area=None, max_px=1500):
        u0, v0, u1, v1 = area or (0, 0, self.w, self.h)
        u0, v0, u1, v1 = int(max(u0, 0)), int(max(v0, 0)), int(min(u1, self.w)), int(min(v1, self.h))
        if u1 <= u0 or v1 <= v0:
            raise BadInput("area is outside the photo")
        s = min(max_px / max(u1 - u0, v1 - v0), 8)
        c = cv2.resize(self.img[v0:v1, u0:u1], None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
        return axes(c, u0, v0, s, 1, "original photo pixels")


def font(size):
    return ImageFont.load_default(size)


def axes(img, x0, y0, s, ydir, title):
    """Frame a picture with labelled axes; ydir -1 means y grows upward."""
    h, w = img.shape[:2]
    span = max(w, h) / s
    step = next(k * 10 ** e for e in range(-1, 5) for k in (1, 2, 5) if span / (k * 10 ** e) <= 16)
    L, T = 64, 30
    im = Image.new("RGB", (w + L, h + T), "white")
    im.paste(Image.fromarray(img), (L, T))
    d = ImageDraw.Draw(im, "RGBA")
    f = font(15)
    for axis, n, o in (("x", w, x0), ("y", h, y0)):
        dirn = 1 if axis == "x" else ydir
        a, b = sorted((o, o + dirn * n / s))
        for k in range(math.ceil(a / step - 1e-9), math.floor(b / step + 1e-9) + 1):
            v, p = k * step, (k * step - o) * dirn * s
            lab = "%g" % round(v, 3)
            if axis == "x":
                d.line([(L + p, T), (L + p, T + h)], fill=(0, 160, 255, 90))
                d.text((L + p, T - 4), lab, fill="black", font=f, anchor="mb")
            else:
                d.line([(L, T + p), (L + w, T + p)], fill=(0, 160, 255, 90))
                d.text((L - 5, T + p), lab, fill="black", font=f, anchor="rm")
    d.text((3, 3), title.split(",")[0], fill=(0, 90, 160), font=font(12))
    return im


def proof(photo, lines, path):
    """Original photo, cropped around the result, with the measured lines drawn on it."""
    pts = np.concatenate([np.array(l[:2]) for l in lines])
    lo, hi = pts.min(0), pts.max(0)
    pad = max(60, 0.35 * float(np.max(hi - lo)))
    u0, v0 = np.maximum(lo - pad, 0).astype(int)
    u1, v1 = np.minimum(hi + pad, [photo.w, photo.h]).astype(int)
    c = Image.fromarray(photo.img[v0:v1, u0:u1])
    s = min(1400 / max(c.size), 6)
    c = c.resize((int(c.width * s), int(c.height * s)))
    d = ImageDraw.Draw(c)
    for a, b, label in lines:
        a, b = [tuple((np.array(p) - [u0, v0] + 0.5) * s) for p in (a, b)]
        d.line([a, b], fill=(255, 255, 0), width=2)
        n = np.array([-(b[1] - a[1]), b[0] - a[0]])
        n = n / (np.linalg.norm(n) or 1) * 14
        for p in (a, b):
            d.line([tuple(np.array(p) - n), tuple(np.array(p) + n)], fill=(255, 0, 255), width=2)
        m = (a[0] * 0.72 + b[0] * 0.28, a[1] * 0.72 + b[1] * 0.28)             # off centre: crossing lines keep both labels
        d.text(m, label, fill="white", font=font(24), anchor="mm", stroke_width=3, stroke_fill="black")
    c.save(path)


def calibrate(x, y, out=USER_PLATE):
    """x, y: caliper size over the outer edges of two neighbouring corner markers."""
    with open(DEFAULT_PLATE) as f:
        plate = json.load(f)
    m = plate["markers"]
    nominal = max(k["x"] + k["size"] for k in m) - min(k["x"] for k in m)
    for v in (x, y):
        if abs(v / nominal - 1) > 0.03:
            raise BadInput("%.2f mm is more than 3 %% away from %g mm: measure outer edge to outer edge of two "
                           "neighbouring corner markers" % (v, nominal))
    plate.update(scale_x=round(x / nominal, 6), scale_y=round(y / nominal, 6), calibrated=True)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w") as f:
        json.dump(plate, f, indent=1)
    return dict(saved=out, scale_x=plate["scale_x"], scale_y=plate["scale_y"])


def nums(n):
    def parse(t):
        v = [float(x) for x in t.split(",")]
        if len(v) != n:
            raise argparse.ArgumentTypeError("expected %d numbers separated by commas" % n)
        return v
    return parse


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for c in ("check", "view", "size", "height"):
        p = sub.add_parser(c)
        p.add_argument("photo")
        p.add_argument("--plate", help="plate JSON, default the 220 mm square")
        p.add_argument("--lens", type=float, metavar="MM", help="35 mm equivalent focal length, only for an uncropped "
                       "photo that lost its EXIF (phone main camera 1x: 24 to 26)")
        if c != "check":
            p.add_argument("-o", "--out", required=c == "view")
        if c in ("view", "size"):
            p.add_argument("--level", default="plate")
        if c == "view":
            p.add_argument("--area", type=nums(4))
            p.add_argument("--raw", action="store_true")
        if c == "size":
            p.add_argument("--seg", type=nums(4), action="append", required=True)
            p.add_argument("--no-snap", action="store_true")
        if c == "height":
            p.add_argument("--no-snap", action="store_true")
            p.add_argument("--foot", type=nums(2), required=True)
            p.add_argument("--foot-level", default="table")
            p.add_argument("--top", type=nums(2), required=True)
    p = sub.add_parser("calibrate")
    p.add_argument("--x", type=float, required=True)
    p.add_argument("--y", type=float, required=True)
    p.add_argument("-o", "--out", default=USER_PLATE)
    a = ap.parse_args([re.sub(r"^(?=-\d)", " ", x) for x in (sys.argv[1:] if argv is None else argv)])
    try:
        if a.cmd == "calibrate":
            print(json.dumps(calibrate(a.x, a.y, a.out), indent=1))
            return 0
        ph = Photo(a.photo, a.plate or (USER_PLATE if os.path.isfile(USER_PLATE) else None), a.lens)
        if a.cmd == "check":
            res = ph.check()
        elif a.cmd == "view":
            (ph.raw(a.area) if a.raw else ph.view(a.level, a.area)[0]).save(a.out)
            res = dict(saved=a.out, axes="photo pixels" if a.raw else "plate mm at level " + a.level)
        elif a.cmd == "size":
            r = ph.sizes(a.seg, a.level, not a.no_snap)
            res = dict(results=r, warnings=ph.check()["warnings"])
            if a.out:
                z = ph.level(a.level)
                proof(ph, [(*ph.to_px([q["from_mm"], q["to_mm"]], z), "%.1f" % q["mm"]) for q in r], a.out)
        else:
            r = ph.height(a.foot, a.top, a.foot_level, not a.no_snap)
            res = dict(results=[r], warnings=ph.check()["warnings"])
            if a.out:
                proof(ph, [(ph.to_px([a.foot], ph.level(a.foot_level))[0], np.array(r["top_px"]), "%.1f" % r["mm"])], a.out)
        print(json.dumps(res, indent=1))
        return 0
    except MeasureError as e:
        print("error: %s" % e, file=sys.stderr)
        return e.code


if __name__ == "__main__":
    sys.exit(main())
