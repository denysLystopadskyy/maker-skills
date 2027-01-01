"""Synthetic photos of the measuring plate with boxes of known size (pinhole camera, blur, noise, shading).
World frame = plate frame: mm, x right, y up the plate, z out of the patterned face. Table is z = -3."""
import math, os
import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = cv2.cvtColor(cv2.imread(os.path.join(HERE, "plate.png")), cv2.COLOR_BGR2RGB)
TABLE = -3.0


class Cam:
    def __init__(self, tilt=25, azimuth=20, dist=600, target=(100, 100, 0), f35=26, w=4032, h=3024, roll=0):
        self.w, self.h, self.f35 = w, h, f35
        f = f35 / math.hypot(36, 24) * math.hypot(w, h)
        self.K = np.array([[f, 0, (w - 1) / 2], [0, f, (h - 1) / 2], [0, 0, 1.0]])
        t, a = math.radians(tilt), math.radians(azimuth)
        tgt = np.array(target, float)
        self.pos = tgt + dist * np.array([math.sin(t) * math.sin(a), -math.sin(t) * math.cos(a), math.cos(t)])
        z = (tgt - self.pos) / np.linalg.norm(tgt - self.pos)
        up = np.array([0, 1.0, 0]) if t < 1.4 else np.array([0, 0, 1.0])
        x = np.cross(z, up); x /= np.linalg.norm(x)
        y = np.cross(z, x)
        r = math.radians(roll)
        x, y = math.cos(r) * x + math.sin(r) * y, -math.sin(r) * x + math.cos(r) * y
        self.R = np.stack([x, y, z])

    def project(self, pts):
        c = (np.asarray(pts, float) - self.pos) @ self.R.T
        p = c @ self.K.T
        return p[:, :2] / p[:, 2:]


def box_faces(x, y, w, d, z0, h, rot=0):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    q = [(x + c * a - s * b, y + s * a + c * b) for a, b in ((0, 0), (w, 0), (w, d), (0, d))]
    lo = [(*p, z0) for p in q]; hi = [(*p, z0 + h) for p in q]
    return [("top", hi)] + [("side%d" % i, [lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i]]) for i in range(4)]


def render(cam, boxes=(), light=1.0, blur=1.0, noise=3.0, seed=1, plate_scale=1.0, hide=None):
    rng = np.random.default_rng(seed)
    g = cv2.resize(rng.normal(0, 1, (60, 80)).astype(np.float32), (cam.w, cam.h), interpolation=cv2.INTER_CUBIC)
    img = np.clip(np.array([120, 104, 92], np.float32) + 7 * g[..., None], 0, 255).astype(np.uint8)

    def paint(quad, tex):
        th, tw = tex.shape[:2]
        src = np.float32([[0, th], [tw, th], [tw, 0], [0, 0]]) - 0.5
        H = cv2.getPerspectiveTransform(src, np.float32(cam.project(quad)))
        # alpha blend, so a half covered edge pixel is half box: a plain mask would grow every box by about 1 px
        x0, y0 = np.maximum(np.floor(cam.project(quad).min(0)).astype(int) - 2, 0)
        x1, y1 = np.minimum(np.ceil(cam.project(quad).max(0)).astype(int) + 3, [cam.w, cam.h])
        if x1 <= x0 or y1 <= y0: return
        S = 3                                      # supersample
        H = np.array([[S, 0, (S - 1) / 2], [0, S, (S - 1) / 2], [0, 0, 1.0]]) @ np.array([[1, 0, -x0], [0, 1, -y0], [0, 0, 1.0]]) @ H
        size = (int(x1 - x0) * S, int(y1 - y0) * S)
        al = cv2.warpPerspective(np.full((th, tw), 255, np.uint8), H, size, flags=cv2.INTER_NEAREST)
        t = cv2.warpPerspective(tex, H, size, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        al = cv2.resize(al, None, fx=1 / S, fy=1 / S, interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255
        t = cv2.resize(t, None, fx=1 / S, fy=1 / S, interpolation=cv2.INTER_AREA)
        img[y0:y1, x0:x1] = np.rint(img[y0:y1, x0:x1] * (1 - al) + t * al).astype(np.uint8)

    def rect(x0, y0, x1, y1, z): return [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
    s = plate_scale
    paint(rect(-10 * s, -10 * s, 210 * s, 210 * s, 0), TEX)
    if hide:                                       # cover part of the plate: x0,y0,x1,y1
        paint(rect(*hide, 0.1), np.full((50, 50, 3), 70, np.uint8))
    for b in boxes:
        b = dict(b); col = np.array(b.pop("color", (38, 84, 140)), float)
        faces = [f for f in box_faces(**b)]
        faces.sort(key=lambda f: -np.linalg.norm(np.mean(f[1], 0) - cam.pos))
        for name, q in faces:
            n = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))
            if np.dot(n, cam.pos - np.array(q[0])) <= 0: continue
            k = 1.0 if name == "top" else 0.62 + 0.08 * int(name[-1])
            paint(q, np.full((200, 200, 3), np.clip(col * k, 0, 255), np.uint8))
    out = img.astype(np.float32) * light
    out *= np.linspace(0.85, 1.1, cam.w, dtype=np.float32)[None, :, None]   # uneven light
    if blur: out = cv2.GaussianBlur(out, (0, 0), blur)
    out += rng.normal(0, noise, out.shape).astype(np.float32)
    return np.clip(out, 0, 255).astype(np.uint8)


def save(path, cam, img, exif=True):
    from PIL import Image
    im = Image.fromarray(img); e = Image.Exif()
    if exif: e.get_ifd(0x8769)[0xA405] = int(cam.f35)
    im.save(path, quality=92, exif=e)
