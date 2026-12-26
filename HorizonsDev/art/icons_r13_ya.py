"""Round 13 "Deep Time" - batch YA (Act II "The Long Seasons"): 30 story pictures (256 x 256, @event), 10 wonders (icon
64 + splash 720 x 480) and 2 buildings (icon) of staging/YA/art_YA.tsv. Painter r13-art, 2026-12-05.

Real people of the stories (explorers, scholars, scientists) appear only as the kit's faceless figures; no text: books,
tablets, graphs and inscriptions carry lines and marks only.

    $env:PAINT_MODE='event';  python icons_r13_ya.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r13_ya/event
    python icons_r13_ya.py [ids] --procs 4                                                         -> out/r13_ya/icon
    $env:PAINT_MODE='splash'; python icons_r13_ya.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r13_ya/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
import kit_scenery as KS
from icons_r8_world_b import tufts, blob, curve, ridge, dog, cow                # noqa: F401
from icons_r8_units_a import lightpool, bez3                                    # noqa: F401
from icons_r8_threads_a import window_view                                      # noqa: F401
from icons_r11_wm import figure, basket, palm_tree, blobm, tex, specks, smoke, sack, crowd, spread_tree   # noqa: F401
from icons_r11_ea import galley_ship                                            # noqa: F401
from icons_r11_pc import birch                                                  # noqa: F401
from icons_r12_ke import water, rapids, foam, rocks, scatter, reeds, church, oil_lamp, courses, rain   # noqa: F401
from icons_r13_fd import (fur, wade, spear_, campfire, ice_wall, standing_stone, birds, flake, swimmer, sketch, spruce_, larch,
                          snowfall, cloud_tower, bundle, acacia, FURS)          # noqa: F401
import math
import cv2 as b3_cv2
import kit_scenery as KS
import kit_people as KP


# ------------------------------------------------------------- a small camera for scenes in true perspective (b3_..., December 2026)
def b3_sm(a, b, x):
    """smooth step from 0 at a to 1 at b"""
    t = np.clip((np.asarray(x, np.float32) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def b3_ramp(t, *st):
    """colours along t: (t, colour), (t, colour) ..."""
    ts, cs = [float(a) for a, _ in st], np.array([C(c) for _, c in st])
    return np.stack([np.interp(t, ts, cs[:, k]) for k in range(3)], -1).astype(np.float32)


def b3_lerp(a, b, t):
    a, b = (q if isinstance(q, np.ndarray) and q.ndim == 3 else C(q) for q in (a, b))
    return (a + (b - a) * np.asarray(t, np.float32)[..., None]).astype(np.float32)


def b3_hash(a, b=0, k=0):
    q = np.sin(np.asarray(a, np.float64) * 12.9898 + np.asarray(b, np.float64) * 78.233 + k * 37.719) * 43758.5453
    return (q - np.floor(q)).astype(np.float32)


def b3_tx(u, v, beta=1.5, seed=1, sx=1.0, sy=1.0):
    """a cloudy texture, mean 0, deviation 1, one tile = 1.0"""
    u, v = np.broadcast_arrays(np.asarray(u, np.float32), np.asarray(v, np.float32))
    q = u.shape
    if u.ndim != 2:
        u, v = u.reshape(1, -1), v.reshape(1, -1)
    return KS.samp(KS.tile(beta, seed, sx=sx, sy=sy), u, v).astype(np.float32).reshape(q)


def b3_blocks(u, v, l, h, k=0, jw=0.02, jit=0.3):
    """cut stones, l long and h high, on the coordinates u, v -> (a tone 0..1 for each stone, its joints 0..1)"""
    r = np.floor(v / h)
    q = u / l + 0.5 * (r % 2) + jit * b3_hash(r, 3, k)
    c = np.floor(q)
    d = np.minimum(np.minimum(q - c, 1 - q + c) * l, np.minimum(v / h - r, 1 - v / h + r) * h)
    return b3_hash(c, r, k), 1 - b3_sm(0.0, jw, d)


def b3_pm(pts):
    """(window, weights) of a polygon, worked out only where it lies in the picture; None if it does not"""
    a = np.clip(np.array(pts, np.float64), -12, 12) * U
    a[:, 0] += X0
    x0, y0 = max(0, int(a[:, 0].min()) - 1), max(0, int(a[:, 1].min()) - 1)
    x1, y1 = min(W, int(a[:, 0].max()) + 3), min(H, int(a[:, 1].max()) + 3)
    if x1 - x0 < 1 or y1 - y0 < 1:
        return None
    s = 2 if (x1 - x0) * (y1 - y0) > 200000 else 4
    im = np.zeros(((y1 - y0) * s, (x1 - x0) * s), np.uint8)
    b3_cv2.fillPoly(im, [np.round((a - (x0, y0)) * s * 16).astype(np.int32)], 255, shift=4)
    return (slice(y0, y1), slice(x0, x1)), b3_cv2.resize(im, (x1 - x0, y1 - y0), interpolation=b3_cv2.INTER_AREA).astype(np.float32) / 255


def b3_c(c):
    """a colour name or a colour that may be brighter than 1"""
    return np.clip(c, 0, 1).astype(np.float32) if isinstance(c, np.ndarray) else C(c)


def b3_put(cv, w, col, a):
    """colours over the window w of the picture with the weights a"""
    v = cv._own()[w]
    v += (np.clip(col, 0, 1) - v) * np.clip(a, 0, 1)[..., None]


def b3_fill(cv, pts, col, a=1.0):
    """a flat polygon; col = colour or a function (x, y) -> colours"""
    q = b3_pm(pts)
    if q is not None:
        w, m = q
        b3_put(cv, w, col(XN[w], YN[w]) if callable(col) else b3_c(col), m * a)


def b3_ln(cv, pts, w, col, a=1.0):
    """a line of the width w (one number, or one for each point)"""
    p = np.array(pts, np.float64)
    if len(p) < 2:
        return
    d = np.gradient(p, axis=0)
    d /= np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-9)[:, None]
    n = np.stack([-d[:, 1], d[:, 0]], 1) * (np.broadcast_to(np.asarray(w, np.float64), (len(p),)) / 2)[:, None]
    b3_fill(cv, np.concatenate([p + n, (p - n)[::-1]]), col, a)


def b3_look(tex, u, v, edge=None):
    """the picture tex (h x w x 3) at the pixel coordinates u, v"""
    return b3_cv2.remap(tex, np.asarray(u, np.float32), np.asarray(v, np.float32), b3_cv2.INTER_LINEAR,
                        borderMode=b3_cv2.BORDER_REPLICATE if edge is None else b3_cv2.BORDER_CONSTANT, borderValue=0 if edge is None else edge)


class B3Cam:
    """a pinhole camera: eye (x to the right, y up, z into the picture), yaw to the right and pitch upwards in degrees, f = focal length in
    picture heights, (cx, cy) = where the axis meets the picture"""

    def __init__(self, eye, yaw=0.0, pitch=0.0, f=1.0, cx=0.5, cy=0.5):
        a, b = math.radians(yaw), math.radians(pitch)
        self.e, self.f, self.cx, self.cy = np.array(eye, float), f, cx, cy
        self.r = np.array([math.cos(a), 0.0, -math.sin(a)])
        self.w = np.array([math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)])
        self.u = np.array([-math.sin(a) * math.sin(b), math.cos(b), -math.cos(a) * math.sin(b)])

    def d(self, q):
        return float((np.array(q, float) - self.e) @ self.w)

    def s(self, q):
        """picture units per metre at the point q"""
        return self.f / max(1e-3, self.d(q))

    def p(self, q):
        a = np.array(q, float) - self.e
        k = self.f / max(1e-3, float(a @ self.w))
        return (self.cx + k * float(a @ self.r), self.cy - k * float(a @ self.u))

    def pp(self, pts):
        return [self.p(q) for q in pts]

    def clip(self, pts, near=0.3):
        P = [np.array(q, float) for q in pts]
        D_ = [float((q - self.e) @ self.w) for q in P]
        out = []
        for i in range(len(P)):
            a, b, da, db = P[i], P[(i + 1) % len(P)], D_[i], D_[(i + 1) % len(P)]
            if da >= near:
                out.append(a)
            if (da >= near) != (db >= near):
                out.append(a + (b - a) * ((near - da) / (db - da)))
        return out

    def plane(self, o, n, w):
        """for every pixel of the window w the point X, Y, Z where its ray meets the plane through o with the normal n, and the depth"""
        a, b = (XN[w] - self.cx) / self.f, (self.cy - YN[w]) / self.f
        d = [self.w[k] + a * self.r[k] + b * self.u[k] for k in range(3)]
        k = sum(float(n[i]) * d[i] for i in range(3))
        t = sum(float(n[i]) * (float(o[i]) - self.e[i]) for i in range(3)) / np.where(np.abs(k) < 1e-6, 1e-6, k)
        return [self.e[i] + t * d[i] for i in range(3)] + [t]

    def paint(self, cv, pts, fn, a=1.0, m=None):
        """a flat face in space: fn = colour or a function (X, Y, Z, depth) -> colours or (colours, weights)"""
        c = self.clip(pts)
        if len(c) < 3:
            return
        q = b3_pm([self.p(v) for v in c])
        if q is None:
            return
        w, k = q
        if m is not None:
            k = k * m[w]
        if not callable(fn):
            return b3_put(cv, w, b3_c(fn), k * a)
        P = np.array(pts, float)
        n = np.cross(P[1] - P[0], P[2] - P[0])
        g = fn(*self.plane(P[0], n / np.linalg.norm(n), w))
        b3_put(cv, w, g[0] if isinstance(g, tuple) else g, k * a * (g[1] if isinstance(g, tuple) else 1.0))

    def box(self, cv, x, y, z, col, sun=(-0.5, 0.6, -0.5), lit='#fff0d0', shade='#6a7096', k=1.0, tex=None):
        """a box between x = (x0, x1), y, z: its visible faces, lit from the direction sun; tex(X, Y, Z, depth) -> factor"""
        (x0, x1), (y0, y1), (z0, z1), e = x, y, z, self.e
        F = []
        if e[1] < y0:
            F.append(((0, -1, 0), [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]))
        if e[0] < x0:
            F.append(((-1, 0, 0), [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)]))
        if e[0] > x1:
            F.append(((1, 0, 0), [(x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)]))
        if e[2] < z0:
            F.append(((0, 0, -1), [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)]))
        if e[2] > z1:
            F.append(((0, 0, 1), [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]))
        if e[1] > y1:
            F.append(((0, 1, 0), [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)]))
        for n, q in F:
            c = b3_lit(col, max(0.0, sum(a * b for a, b in zip(n, sun))) * k, lit, shade)
            self.paint(cv, q, c if tex is None else (lambda X, Y, Z_, D_, c=c: c * tex(X, Y, Z_, D_)[..., None]))


def b3_lit(col, l, lit='#fff0d0', shade='#6a7096'):
    """the colour col in the light l (0 = shade .. 1 = full sun); l may be a field"""
    a = C(shade) * 0.92
    b = C(lit) * 1.12
    l = np.asarray(l, np.float32)
    return C(col) * (a + (b - a) * (np.clip(l, 0, 1) ** 0.75)[..., None])


def b3_face(cv, hx, hy, hr, skin, hairc='#3a281a', mood=1, look=0.0, eye='#20140c'):
    """a clear little face from the front: white eyes, brows, nose, mouth (mood 0 calm, 1 smile, 2 open)"""
    q = lambda x, y: (hx + (x + look * 0.24 * (1 - 0.45 * abs(x))) * hr, hy + y * hr)
    e = lambda x, y, a, b: ell(*q(x, y), a * hr, b * hr)
    dark, warm = C(skin) * np.float32([0.42, 0.28, 0.25]), np.clip(C(skin) * np.float32([1.06, 0.66, 0.60]), 0, 1)
    cv.over(warm, blur(union(e(-0.50, 0.34, 0.20, 0.15), e(0.50, 0.34, 0.20, 0.15)), 0.10 * hr) * 0.55)
    cv.over('#fbf6ec', union(e(-0.34, 0.02, 0.165, 0.150), e(0.34, 0.02, 0.165, 0.150)))
    cv.over(eye, union(e(-0.32 + 0.05 * look, 0.03, 0.095, 0.125), e(0.36 + 0.05 * look, 0.03, 0.095, 0.125)))
    cv.over(dark, blur(KP.tube([q(0.05, 0.10), q(0.10, 0.27), q(-0.03, 0.31)], [0.05 * hr, 0.08 * hr, 0.07 * hr]), 0.02 * hr) * 0.55)
    cv.over(mix(hairc, '#1c120c', 0.35), union(*[KP.tube([q(g * 0.54, -0.20), q(g * 0.35, -0.32), q(g * 0.15, -0.265)], [0.05 * hr, 0.10 * hr, 0.07 * hr]) for g in (-1, 1)]) * 0.9)
    if mood == 2:
        m = KP.curve_m([q(-0.26, 0.48), q(0, 0.50), q(0.26, 0.48), q(0.17, 0.72), q(0, 0.78), q(-0.17, 0.72)], 4)
        cv.over('#6a1c18', m)
        cv.over('#ffffff', m * band(-1, hy + 0.56 * hr))
    else:
        k = 0.10 if mood else 0.02
        cv.over(mix(dark, '#8a2a20', 0.35), KP.tube([q(-0.27, 0.54 - k), q(-0.12, 0.58 + 0.3 * k), q(0.10, 0.58 + 0.3 * k), q(0.27, 0.54 - k)], [0.05 * hr, 0.085 * hr, 0.085 * hr, 0.05 * hr]))


def b3_head(cv, hx, hy, hr, skin, hairc=None, mood=1, look=0.0, part=1, kind='hair'):
    """a head from the front with a clear face; kind: hair, long, bald"""
    q = lambda u, v: (hx + u * hr, hy + v * hr)
    hm, ears, _ = KP.back_head_m(hx, hy, hr)
    if kind == 'long':
        S(cv, KP.curve_m([q(*p) for p in ((0, -1.24), (-0.72, -1.08), (-1.18, -0.42), (-1.26, 0.55), (-1.12, 1.35), (-0.55, 1.45), (0, 1.35), (0.55, 1.45), (1.12, 1.35), (1.26, 0.55), (1.18, -0.42), (0.72, -1.08))], 5),
          hairc, bv=hr * 0.35, gl=0.35, sh=0.15, ol=0.5)
    S(cv, ears, darken(skin, 0.06), bv=hr * 0.08, gl=0.1, sh=0, ol=0.45)
    S(cv, hm, skin, bv=hr * 0.55, gl=0.25, sh=0.18, ol=0.55)
    b3_face(cv, hx, hy, hr, skin, hairc if hairc is not None else '#6a5a4a', mood, look)
    if hairc is not None and kind != 'bald':
        S(cv, KP.curve_m([q(-1.03, 0.10), q(-1.02, -0.55), q(-0.55, -1.06), q(0, -1.20), q(0.55, -1.06), q(1.02, -0.55), q(1.03, 0.10), q(0.88, -0.24), q(0.62, -0.50), q(-part * 0.28, -0.58), q(-0.62, -0.44), q(-0.88, -0.20)], 5),
          hairc, bv=hr * 0.25, gl=0.4, sh=0, ol=0.35)
    return hm


def b3_warp(cv, img, m, src, dst, tone=None):
    """set the flat painting img (with its mask m) into the picture: the four points src go to the four points dst; tone(x, y) -> factor"""
    f = lambda p: np.float32([[X0 + x * U, y * U] for x, y in p])
    M = b3_cv2.getPerspectiveTransform(f(src), f(dst))
    a = b3_cv2.warpPerspective(np.asarray(m, np.float32), M, (W, H), flags=b3_cv2.INTER_AREA)
    g = b3_cv2.warpPerspective(np.asarray(img, np.float32), M, (W, H), flags=b3_cv2.INTER_LINEAR, borderMode=b3_cv2.BORDER_REPLICATE)
    if tone is not None:
        g = np.clip(g * tone, 0, 1)
    cv.img = (cv.img + (g - cv.img) * np.clip(a, 0, 1)[..., None]).astype(np.float32)
    return a


def b3_cr(pts, n=5):
    """the points of a smooth closed outline through pts"""
    p = np.array(pts, np.float64)
    t = (np.arange(n) / n)[:, None, None]
    a, b, c, d = np.roll(p, 1, 0), p, np.roll(p, -1, 0), np.roll(p, -2, 0)
    q = 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)
    return q.transpose(1, 0, 2).reshape(-1, 2)


def b3_mini(cv, x, b, s, col, skin='#dcaa84', hat='bare', hc='#3a2618', robe=True, back=False, arm=0, side=1, sun=-1, lit=1.0, tint=(1.0, 0.98, 0.92), legs='#3a3238', look=0.0):
    """a small person (up to a tenth of the picture high), quickly done: x, b = feet, s = height; sun = side of the light, arm = 1 raised, 2 both raised, 3 to the front"""
    q = lambda u, v: (x + side * u * s, b - v * s)
    tn = np.float32(tint) * lit

    def g(pts, c, k=0.16, n=4, a=1.0):
        c = C(c) * tn
        b3_fill(cv, b3_cr([q(*p) for p in pts], n), lambda X, Y: c * np.clip(0.88 + 0.42 * sun * (X - x) / (k * s) * lit, 0.42, 1.30)[..., None], a)

    def limb(p0, p1, p2, w, c, h=None):
        P = np.array([q(*p0), q(*p1), q(*p2)])
        t = np.linspace(0, 1, 7)[:, None]
        L = P[0] * (1 - t) ** 2 + 2 * P[1] * t * (1 - t) * 1.0 + P[2] * t ** 2
        b3_ln(cv, L, np.linspace(w, w * 0.72, 7) * s, C(c) * tn * 0.92)
        if h is not None:
            b3_fill(cv, [(P[2][0] + 0.034 * s * math.cos(i), P[2][1] + 0.034 * s * math.sin(i)) for i in np.arange(0, 6.28, 0.7)], C(h) * tn)
    if robe:
        g(((0, 0.83), (-0.08, 0.815), (-0.150, 0.755), (-0.150, 0.60), (-0.125, 0.48), (-0.160, 0.25), (-0.185, 0.02), (0, 0.0), (0.185, 0.02), (0.160, 0.25), (0.125, 0.48), (0.150, 0.60), (0.150, 0.755), (0.08, 0.815)), col)
        for u in (-0.07, 0.01, 0.085):
            b3_ln(cv, [q(u * 0.6, 0.46), q(u, 0.22), q(u * 1.3, 0.03)], 0.016 * s, C(col) * tn * 0.55, 0.6)
    else:
        for e in (-1, 1):
            b3_ln(cv, [q(e * 0.05, 0.42), q(e * 0.060, 0.22), q(e * 0.070, 0.02)], [0.095 * s, 0.080 * s, 0.070 * s], C(legs) * tn * (1.0 if e * side == sun else 0.72))
            b3_fill(cv, [q(e * 0.070 - 0.045, 0.028), q(e * 0.070 + 0.045, 0.028), q(e * 0.070 + 0.050, -0.006), q(e * 0.070 - 0.050, -0.006)], '#1c1512')
        g(((0, 0.83), (-0.08, 0.815), (-0.150, 0.755), (-0.145, 0.60), (-0.120, 0.48), (-0.150, 0.30), (0, 0.285), (0.150, 0.30), (0.120, 0.48), (0.145, 0.60), (0.150, 0.755), (0.08, 0.815)), col)
        b3_ln(cv, [q(-0.118, 0.475), q(0, 0.460), q(0.118, 0.475)], 0.026 * s, C('#3a2418') * tn, 0.85)
    if arm in (0, 1, 3):
        limb((-0.135, 0.745), (-0.205, 0.60), (-0.165, 0.455), 0.070, col, skin)
    if arm in (1, 2):
        limb((0.130, 0.750), (0.225, 0.800), (0.225, 1.010), 0.070, col, skin)
    if arm == 2:
        limb((-0.130, 0.750), (-0.235, 0.800), (-0.215, 0.990), 0.070, col, skin)
    if arm == 0:
        limb((0.135, 0.745), (0.205, 0.60), (0.165, 0.455), 0.070, col, skin)
    if arm == 3:
        limb((0.135, 0.745), (0.180, 0.60), (0.060, 0.620), 0.070, col, skin)
    hx, hy, r = x + side * 0.004 * s, b - 0.905 * s, 0.078 * s
    o = lambda cx, cy, rx, ry, c, a=1.0: b3_fill(cv, [(cx + rx * math.cos(i), cy + ry * math.sin(i)) for i in np.arange(0, 6.28, 0.45)], c, a)
    b3_ln(cv, [(hx, hy + 0.5 * r), (hx, hy + 1.5 * r)], 0.9 * r, C(skin) * tn * 0.72)
    if hat in ('hood', 'coif', 'veil'):
        w = {'hood': 1.32, 'coif': 1.16, 'veil': 1.34}[hat]
        cc = C(hc) * tn
        b3_fill(cv, b3_cr([(hx, hy - 1.42 * r), (hx - 0.85 * w * r, hy - 0.95 * r), (hx - w * r, hy + 0.1 * r), (hx - (1.0 if hat != 'veil' else 1.25) * w * r, hy + (1.35 if hat != 'coif' else 0.85) * r), (hx, hy + (1.6 if hat != 'coif' else 1.0) * r),
                           (hx + (1.0 if hat != 'veil' else 1.25) * w * r, hy + (1.35 if hat != 'coif' else 0.85) * r), (hx + w * r, hy + 0.1 * r), (hx + 0.85 * w * r, hy - 0.95 * r)], 4),
                lambda X, Y: cc * np.clip(0.88 + 0.36 * sun * (X - x) / (1.2 * r) * lit, 0.45, 1.3)[..., None])
    if not back:
        fx = hx + look * 0.30 * r
        o(fx if hat in ('hood', 'coif', 'veil') else hx, hy, (0.78 if hat in ('hood', 'coif', 'veil') else 0.98) * r, (0.92 if hat in ('hood', 'coif', 'veil') else 1.08) * r, C(skin) * tn)
        o(hx - sun * 0.55 * r, hy + 0.1 * r, 0.42 * r, 0.85 * r, C(skin) * tn * 0.70, 0.55)
        if r * U > 3.5:
            for e in (-0.34, 0.34):
                o(fx + e * r, hy + 0.02 * r, 0.13 * r, 0.17 * r, '#24160f')
            b3_ln(cv, [(fx - 0.26 * r, hy + 0.52 * r), (fx, hy + 0.60 * r), (fx + 0.26 * r, hy + 0.52 * r)], 0.13 * r, '#8a3a2c', 0.8)
        if hat not in ('hood', 'coif', 'veil'):
            b3_fill(cv, b3_cr([(hx, hy - 1.22 * r), (hx - 0.80 * r, hy - 0.92 * r), (hx - 1.08 * r, hy - 0.1 * r), (hx - 0.78 * r, hy - 0.42 * r), (hx, hy - 0.60 * r), (hx + 0.78 * r, hy - 0.42 * r), (hx + 1.08 * r, hy - 0.1 * r), (hx + 0.80 * r, hy - 0.92 * r)], 4),
                    C(hc if hat == 'bare' else '#4a3020') * tn)
    elif hat not in ('hood', 'coif', 'veil'):
        o(hx, hy, 1.0 * r, 1.12 * r, C(hc if hat == 'bare' else '#4a3020') * tn)
        o(hx + sun * 0.40 * r, hy - 0.30 * r, 0.40 * r, 0.50 * r, lighten(hc if hat == 'bare' else '#4a3020', 0.25) * tn, 0.6)
    if hat == 'cap':
        g_ = C(hc) * tn
        b3_fill(cv, b3_cr([(hx, hy - 1.60 * r), (hx - 0.95 * r, hy - 1.25 * r), (hx - 1.28 * r, hy - 0.55 * r), (hx, hy - 0.42 * r), (hx + 1.28 * r, hy - 0.55 * r), (hx + 0.95 * r, hy - 1.25 * r)], 4), lambda X, Y: g_ * np.clip(0.9 + 0.4 * sun * (X - hx) / r, 0.5, 1.3)[..., None])
    elif hat == 'helm':
        b3_fill(cv, b3_cr([(hx, hy - 1.55 * r), (hx - 0.95 * r, hy - 1.05 * r), (hx - 1.10 * r, hy - 0.40 * r), (hx - 1.55 * r, hy - 0.22 * r), (hx + 1.55 * r, hy - 0.22 * r), (hx + 1.10 * r, hy - 0.40 * r), (hx + 0.95 * r, hy - 1.05 * r)], 4),
                lambda X, Y: C('#c4ccd8') * tn * np.clip(0.9 + 0.55 * sun * (X - hx) / r, 0.4, 1.4)[..., None])
    elif hat == 'mitre':
        b3_fill(cv, [(hx - 0.95 * r, hy - 0.45 * r), (hx - 1.05 * r, hy - 1.35 * r), (hx, hy - 2.75 * r), (hx + 1.05 * r, hy - 1.35 * r), (hx + 0.95 * r, hy - 0.45 * r)], lambda X, Y: C(hc) * tn * np.clip(0.95 + 0.4 * sun * (X - hx) / r, 0.5, 1.3)[..., None])
        b3_ln(cv, [(hx, hy - 0.45 * r), (hx, hy - 2.5 * r)], 0.26 * r, C('#e8b040') * tn)
        b3_ln(cv, [(hx - 0.95 * r, hy - 0.62 * r), (hx + 0.95 * r, hy - 0.62 * r)], 0.32 * r, C('#e8b040') * tn)
    elif hat == 'crown':
        b3_fill(cv, [(hx - 0.95 * r, hy - 0.50 * r), (hx - 1.10 * r, hy - 1.45 * r), (hx - 0.55 * r, hy - 1.00 * r), (hx, hy - 1.70 * r), (hx + 0.55 * r, hy - 1.00 * r), (hx + 1.10 * r, hy - 1.45 * r), (hx + 0.95 * r, hy - 0.50 * r)], C('#ffd050') * tn)


def b3_set(cv, img, a, src, dst, thin_=1):
    """the picture img (its own pixels) with the weights a, its four points src laid on the four points dst of the scene"""
    if thin_ > 1:
        img, a = b3_cv2.blur(img, (thin_, 1)), b3_cv2.blur(a, (thin_, 1))
    M = b3_cv2.getPerspectiveTransform(np.float32(src), np.float32([[X0 + x * U, y * U] for x, y in dst]))
    m = b3_cv2.warpPerspective(a, M, (W, H), flags=b3_cv2.INTER_LINEAR)
    on = Z()
    q = b3_pm(dst)
    if q is None:
        return on
    on[q[0]] = q[1]
    m = m * on
    g = b3_cv2.warpPerspective(img * a[..., None], M, (W, H), flags=b3_cv2.INTER_LINEAR) * on[..., None]
    cv.img = (cv.img * (1 - m[..., None]) + g).astype(np.float32)
    return m


def b3_ground(cam, x, y):
    """the point X, Z of the ground that lies at (x, y) in the picture"""
    d = cam.w + (x - cam.cx) / cam.f * cam.r + (cam.cy - y) / cam.f * cam.u
    t = -cam.e[1] / d[1]
    return float(cam.e[0] + t * d[0]), float(cam.e[2] + t * d[2])


def b3_rimmed(cv, x, b, s, draw, col='#ffb45a', wd=0.035, dir_=(0.0, -1.0), a=0.9):
    """draw() paints a small figure with the feet at (x, b) and the height s; afterwards its edge towards dir_ gets a line of light"""
    w = (slice(max(0, int((b - 1.8 * s) * U)), min(H, int((b + 0.25 * s) * U) + 1)), slice(max(0, int(X0 + (x - 0.9 * s) * U)), min(W, int(X0 + (x + 0.9 * s) * U) + 1)))
    old = cv._own()[w].copy()
    draw()
    new = cv._own()[w]
    if not new.size:
        return
    m = (np.abs(new - old).max(-1) > 0.025).astype(np.uint8)
    d = b3_cv2.distanceTransform(np.pad(m, 1), b3_cv2.DIST_L2, 5)[1:-1, 1:-1]
    g = KS.L2.gauss(d.astype(np.float32), max(0.8, 0.4 * wd * s * U))
    gx, gy = np.gradient(g, axis=1), np.gradient(g, axis=0)
    n = np.maximum(np.hypot(gx, gy), 1e-4)
    L = math.hypot(*dir_)
    e = np.exp(-(d / max(1.0, wd * s * U)) ** 2) * m * np.clip((-gx / n * dir_[0] - gy / n * dir_[1]) / L + 0.35, 0, 1)
    new += (C(col) - new) * np.clip(e * a, 0, 1)[..., None]


def b3_sheet(cv, cam, grid, us, vs, fn, a=1.0, front=None):
    """a curved surface: grid[i][j] = its point (X, Y, Z) for us[i], vs[j]; fn(u, v, depth) -> colours or (colours, weights);
    front = 1 or -1 paints only the quads that turn this side to us"""
    G = np.array(grid, float)
    D_ = (G - cam.e) @ cam.w
    k = cam.f / np.maximum(D_, 1e-3)
    px, py = X0 + (cam.cx + k * ((G - cam.e) @ cam.r)) * U, (cam.cy - k * ((G - cam.e) @ cam.u)) * U
    Q = []
    for i in range(len(us) - 1):
        for j in range(len(vs) - 1):
            c = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            d = [D_[q] for q in c]
            if min(d) < 0.4:
                continue
            P = np.float32([(px[q], py[q]) for q in c])
            if P[:, 0].max() < 0 or P[:, 0].min() > W or P[:, 1].max() < 0 or P[:, 1].min() > H or np.abs(P).max() > 60000:
                continue
            ar = 0.5 * float(np.dot(P[:, 0], np.roll(P[:, 1], -1)) - np.dot(P[:, 1], np.roll(P[:, 0], -1)))
            if abs(ar) < 0.02 or (front is not None and ar * front < 0):
                continue
            Q.append((sum(d) / 4, i, j, P, d))
    if not Q:
        return
    buf = np.zeros((H, W, 4), np.float32)
    for dm, i, j, P, d in sorted(Q, key=lambda q: -q[0]):
        x0, y0 = max(0, int(P[:, 0].min()) - 1), max(0, int(P[:, 1].min()) - 1)
        x1, y1 = min(W, int(P[:, 0].max()) + 2), min(H, int(P[:, 1].max()) + 2)
        if x1 <= x0 or y1 <= y0:
            continue
        M = b3_cv2.getPerspectiveTransform(P, np.float32([[0, 0], [1, 0], [1, 1], [0, 1]]))
        xx, yy = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
        den = M[2, 0] * xx + M[2, 1] * yy + M[2, 2]
        den = np.where(np.abs(den) < 1e-9, 1e-9, den)
        s, t = (M[0, 0] * xx + M[0, 1] * yy + M[0, 2]) / den, (M[1, 0] * xx + M[1, 1] * yy + M[1, 2]) / den
        es = 0.9 / max(2.0, 0.5 * (np.hypot(*(P[1] - P[0])) + np.hypot(*(P[2] - P[3]))))
        et = 0.9 / max(2.0, 0.5 * (np.hypot(*(P[3] - P[0])) + np.hypot(*(P[2] - P[1]))))
        on = (s > -es) & (s < 1 + es) & (t > -et) & (t < 1 + et)
        v = buf[y0:y1, x0:x1]
        v[on] = np.stack([us[i] + s * (us[i + 1] - us[i]), vs[j] + t * (vs[j + 1] - vs[j]), np.full(s.shape, dm), np.ones(s.shape)], -1)[on]
    r, c = np.flatnonzero(buf[..., 3].max(1) > 0), np.flatnonzero(buf[..., 3].max(0) > 0)
    if not len(r):
        return
    w = (slice(r[0], r[-1] + 1), slice(c[0], c[-1] + 1))
    b = buf[w]
    g = fn(b[..., 0], b[..., 1], np.maximum(b[..., 2], 0.4))
    col, wt = g if isinstance(g, tuple) else (g, 1.0)
    m = np.minimum(np.clip(KS.L2.gauss(np.pad(b[..., 3], 2), 0.8)[2:-2, 2:-2] * 1.9 - 0.45, 0, 1), b[..., 3])
    b3_put(cv, w, col, m * wt * a)


def b3_crowns(u, v, seed=0):
    """treetops on the coordinates u, v (one tree = 1): (light from the upper left 0..1, a tone for each tree 0..1)"""
    iu, iv = np.floor(u), np.floor(v)
    best, dx, dy, tn = np.full(np.shape(u), 9.0, np.float32), 0.0, 0.0, 0.0
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            p, q = iu + a, iv + b
            r = 0.62 + 0.30 * b3_hash(p, q, seed + 2)
            x, y = (u - p - 0.5 - 0.7 * (b3_hash(p, q, seed) - 0.5)) / r, (v - q - 0.5 - 0.7 * (b3_hash(p, q, seed + 1) - 0.5)) / r
            d = x * x + y * y
            k = d < best
            best, dx, dy, tn = np.where(k, d, best), np.where(k, x, dx), np.where(k, y, dy), np.where(k, b3_hash(p, q, seed + 3), tn)
    return np.clip(0.60 + 0.34 * (dy - dx) - 0.42 * b3_sm(0.35, 1.0, best), 0, 1).astype(np.float32), tn


def b3_cloud(cv, blobs, seed=1, lit='#ffffff', shade='#9fb4cc', L=(-0.5, -0.85), rough=0.5, a=1.0, fine=1.0, dep=0.05):
    """a cloud of spray: blobs = (x, y, radius, density); lit from the direction L"""
    x0, x1 = min(b[0] - 2.1 * b[2] for b in blobs), max(b[0] + 2.1 * b[2] for b in blobs)
    y0, y1 = min(b[1] - 2.1 * b[2] for b in blobs), max(b[1] + 2.1 * b[2] for b in blobs)
    w = (slice(max(0, int(y0 * U)), min(H, int(y1 * U) + 1)), slice(max(0, int(X0 + x0 * U)), min(W, int(X0 + x1 * U) + 1)))
    X, Y = XN[w], YN[w]
    if not X.size:
        return
    d = np.zeros_like(X)
    for x, y, r, q in blobs:
        d = d + q * np.exp(-((X - x) ** 2 + (Y - y) ** 2) / (r * r))
    d = np.minimum(d, 1.6)
    n = 0.62 * b3_tx(X * 1.1 * fine + 0.21 * seed, Y * 1.1 * fine, 1.6, 81) + 0.38 * b3_tx(X * 3.1 * fine, Y * 3.1 * fine + 0.13 * seed, 1.3, 82)
    v = d + rough * 0.42 * n * np.clip(d * 1.6, 0, 1)
    g = KS.L2.gauss(v.astype(np.float32), 0.004 * U)
    gx, gy = np.gradient(g, axis=1) * U * dep, np.gradient(g, axis=0) * U * dep
    l = np.clip(0.62 - (gx * L[0] + gy * L[1]) * 1.1 + 0.10 * n, 0, 1)
    b3_put(cv, w, b3_ramp(l, (0, shade), (0.55, mix(shade, lit, 0.62)), (1, lit)), b3_sm(0.10, 0.75, v) * a)


def b3_obox(cv, cam, c, t, l, w, y0, y1, col, sun, lit='#fff0d0', shade='#6a7096', top=1.0):
    """a box that stands at c = (x, z) with its long side along t = (x, z): l long, w wide, from y0 to y1"""
    c, t = np.array(c, float), np.array(t, float)
    t = t / np.hypot(*t)
    n = np.array((-t[1], t[0]))
    P = [c + t * a * l / 2 + n * b * w / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    e = np.array((cam.e[0], cam.e[2]))
    for i in range(4):
        p, q = P[i], P[(i + 1) % 4]
        m = np.array(((q - p)[1], -(q - p)[0])) / np.hypot(*(q - p))
        m = m if m @ (p - c) > 0 else -m
        if m @ (e - p) > 0:
            cam.paint(cv, [(p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], y1, q[1]), (p[0], y1, p[1])], b3_lit(col, max(0.0, m[0] * sun[0] + m[1] * sun[2]), lit, shade).reshape(3))
    if cam.e[1] > y1:
        cam.paint(cv, [(p[0], y1, p[1]) for p in P], b3_lit(col, max(0.0, sun[1]) * top, lit, shade).reshape(3))


def b3_tube3(cv, cam, A, B, R, fn):
    """a straight round pipe from A to B with the radius R; fn(s, n, depth) -> colours (s = metres along it, n = the normal of its skin)"""
    A, B, e = np.array(A, float), np.array(B, float), cam.e
    L = float(np.linalg.norm(B - A))
    d = (B - A) / L
    pts = [cam.p(P + a * R * 1.1 * cam.r + b * R * 1.1 * cam.u) for P in (A, B) for a in (-1, 1) for b in (-1, 1)]
    x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
    y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
    w = (slice(max(0, int(y0 * U)), min(H, int(y1 * U) + 2)), slice(max(0, int(X0 + x0 * U)), min(W, int(X0 + x1 * U) + 2)))
    if w[0].stop <= w[0].start or w[1].stop <= w[1].start:
        return
    a, b = (XN[w] - cam.cx) / cam.f, (cam.cy - YN[w]) / cam.f
    D_ = [cam.w[k] + a * cam.r[k] + b * cam.u[k] for k in range(3)]
    dd = sum(D_[k] * d[k] for k in range(3))
    Dp = [D_[k] - dd * d[k] for k in range(3)]
    ea = float((e - A) @ d)
    ep = (e - A) - ea * d
    qa, qb = sum(q * q for q in Dp), sum(Dp[k] * ep[k] for k in range(3))
    h = np.sqrt(np.maximum(ep @ ep - qb * qb / qa, 0))
    t = (-qb - np.sqrt(np.maximum(qb * qb - qa * (ep @ ep - R * R), 0))) / qa
    s = ea + t * dd
    n = [(ep[k] + t * Dp[k]) / R for k in range(3)]
    k = cam.f * U / np.maximum(t, 1e-3)
    m = np.clip((R - h) * k + 0.5, 0, 1) * np.clip(s * k + 0.5, 0, 1) * np.clip((L - s) * k + 0.5, 0, 1) * (t > 0)
    b3_put(cv, w, fn(s, n, t), m)


def b3_win_of(m, pad=0.0):
    """the window of the picture round the mask m, or None"""
    r, c = np.flatnonzero(m.max(1) > 0.02), np.flatnonzero(m.max(0) > 0.02)
    if not len(r):
        return None
    p = int(pad * U) + 3
    return slice(max(0, r[0] - p), min(H, r[-1] + p)), slice(max(0, c[0] - p), min(W, c[-1] + p))


def b3_fur(cv, m, col, amp=0.007, fire=(0.7, -0.5), wcol='#ffb055', rim=0.9, cool='#7fb4e4', cr=0.35, seed=3):
    """fur with the mask m: a ragged edge of hairs, the light of the fire on the side `fire`, moonlight on the other"""
    w = b3_win_of(m, 2 * amp)
    if w is None:
        return
    k, X, Y = (m[w] > 0.5).astype(np.uint8), XN[w], YN[w]
    dt = lambda q: b3_cv2.distanceTransform(q, b3_cv2.DIST_L2, 5)
    sd = (dt(k) - dt(1 - k)).astype(np.float32)
    g = KS.L2.gauss(sd, max(1.0, 0.8 * amp * U))
    gx, gy = np.gradient(g, axis=1), np.gradient(g, axis=0)
    n = np.maximum(np.hypot(gx, gy), 1e-4)
    nx, ny = -gx / n, -gy / n
    A = amp * U
    h1 = b3_tx(X * 1.9 + 0.17 * seed, Y * 1.9, 0.8, 52)
    h2 = b3_tx(X * 0.9 + 0.31 * seed, Y * 1.3, 1.1, 53)
    a = np.clip((sd + 0.55 * A * h1 + 0.35 * A * h2 + 0.15 * A) / 1.6 + 0.5, 0, 1)
    t = np.clip(sd / (3.4 * A), 0, 1)
    c = C(col) * (0.60 + 0.42 * np.sqrt(t) + 0.20 * h1 + 0.12 * h2)[..., None]
    e = np.exp(-np.clip(sd, 0, None) / (2.1 * A)) * (0.75 + 0.45 * h1)
    L = math.hypot(*fire)
    c = c + C(wcol) * (rim * np.clip(e, 0, 1.4) * np.clip(nx * fire[0] / L + ny * fire[1] / L + 0.10, 0, 1))[..., None]
    c = c + C(cool) * (cr * np.clip(e, 0, 1.4) * np.clip(-0.75 * nx - 0.66 * ny, 0, 1))[..., None]
    b3_put(cv, w, c, a)


class B3Relief:
    """a wall worked out as a relief: X from x0 to x1, Y from 0 (ground) up to h metres, k pixels per metre; z = how far each point stands
    out, c = its own colour, a = where there is stone.  light() gives the picture with the shadows that the sun throws on it."""

    def __init__(self, x0, x1, h, k=10.0, col='#e8cf9e'):
        self.x0, self.h, self.k = x0, h, k
        self.nw, self.nh = int(round((x1 - x0) * k)), int(round(h * k))
        j, i = np.meshgrid(np.arange(self.nw), np.arange(self.nh))
        self.X, self.Y = (x0 + (j + 0.5) / k).astype(np.float32), (h - (i + 0.5) / k).astype(np.float32)
        self.z, self.a = np.zeros((self.nh, self.nw), np.float32), np.zeros((self.nh, self.nw), np.float32)
        self.c = np.ascontiguousarray(np.broadcast_to(C(col), (self.nh, self.nw, 3))).copy()
        self.lamp = np.zeros((self.nh, self.nw, 3), np.float32)

    def win(self, x0, y0, x1, y1):
        k = self.k
        return (slice(max(0, int((self.h - y1) * k) - 1), min(self.nh, int((self.h - y0) * k) + 2)), slice(max(0, int((x0 - self.x0) * k) - 1), min(self.nw, int((x1 - self.x0) * k) + 2)))

    def put(self, w, m, z=None, col=None, solid=True, add=None):
        """in the window w, weights m: the height z (or add more), the colour col"""
        m = np.clip(m, 0, 1).astype(np.float32)
        if z is not None:
            self.z[w] += (z - self.z[w]) * m
        if add is not None:
            self.z[w] += add * m
        if col is not None:
            self.c[w] += ((col if isinstance(col, np.ndarray) and col.ndim == 3 else C(col)) - self.c[w]) * m[..., None]
        if solid:
            self.a[w] = np.maximum(self.a[w], m)

    def on(self, s):
        """weights from the distance s (metres) inside an outline"""
        return np.clip(s * self.k + 0.5, 0, 1)

    def rect(self, x0, y0, x1, y1, z, col=None, solid=True, r=0.0):
        w = self.win(x0, y0, x1, y1)
        X, Y = self.X[w], self.Y[w]
        s = np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Y - y0, y1 - Y))
        self.put(w, self.on(s), z if not r else z - r * (1 - np.sqrt(np.clip(1 - (1 - np.clip(s / r, 0, 1)) ** 2, 0, 1))), col, solid)

    def arch(self, w, x, ys, wd, e=0.8):
        """distance (metres) inside the outline of a pointed arch of the width wd that springs at ys; e = radius / width"""
        X, Y, R = np.abs(self.X[w] - x), self.Y[w], wd * e
        hw = np.where(Y < ys, wd / 2, np.sqrt(np.maximum(R * R - (Y - ys) ** 2, 0)) - (R - wd / 2))
        return hw - X

    @staticmethod
    def rise(wd, e=0.8):
        R = wd * e
        return math.sqrt(max(0.0, R * R - (R - wd / 2) ** 2))

    def bump(self, x, y, rx, ry, d, col=None):
        w = self.win(x - rx, y - ry, x + rx, y + ry)
        q = 1 - ((self.X[w] - x) / rx) ** 2 - ((self.Y[w] - y) / ry) ** 2
        self.put(w, np.clip(q * 6, 0, 1), None, col, True, d * np.sqrt(np.clip(q, 0, 1)))

    def shaft(self, x, y0, y1, r, z, col=None):
        """a round colonnette"""
        w = self.win(x - r, y0, x + r, y1)
        u = np.clip((self.X[w] - x) / r, -1, 1)
        self.put(w, self.on(np.minimum(r - np.abs(self.X[w] - x), np.minimum(self.Y[w] - y0, y1 - self.Y[w]))), z + r * np.sqrt(1 - u * u), col)
        for y in (y0 + 0.18, y1 - 0.20):
            self.rect(x - 1.45 * r, y - 0.20, x + 1.45 * r, y + 0.20, z + 1.15 * r, col)

    def tri(self, x, y0, half, y1, z, rim=0.0, col=None, up=0.45):
        """a steep gable: base y0, half width, apex y1; rim = width of its raised edge"""
        w = self.win(x - half, y0, x + half, y1)
        L = math.hypot(half, y1 - y0)
        s = np.minimum(((y1 - self.Y[w]) * half - np.abs(self.X[w] - x) * (y1 - y0)) / L, self.Y[w] - y0)
        self.put(w, self.on(s), z + (up * (s < rim) * np.sqrt(np.clip(1 - (2 * s / max(rim, 1e-3) - 1) ** 2, 0, 1)) if rim else 0), col)

    def crockets(self, x, y0, half, y1, n, r, z):
        for g in (-1, 1):
            for i in range(n):
                t = (i + 0.5) / n
                self.bump(x + g * (half * (1 - t) + 0.45 * r), y0 + (y1 - y0) * t + 0.2 * r, r, r, z)
        self.shaft(x, y1 - 0.4, y1 + 2.0 * r, 0.32 * r, z * 0.8)
        self.bump(x, y1 + 2.3 * r, 1.25 * r, 0.9 * r, z)

    def man(self, x, y, s, z=None, seed=0, crown=0.0, seat=False, bulge=0.22, col=None):
        """a statue of the height s with folds, standing (or sitting) on y"""
        w = self.win(x - 0.24 * s, y, x + 0.24 * s, y + s * 1.05)
        u, v = (self.X[w] - x) / s, (self.Y[w] - y) / s
        lean = 0.018 * math.sin(3.7 * seed)
        u = u - lean * np.sin(v * 3.1)
        hw = np.interp(v, [0, 0.04, 0.30, 0.50, 0.66, 0.76, 0.805, 0.83], [0.120, 0.128, 0.112, 0.100, 0.128, 0.122, 0.070, 0.0]) if not seat else np.interp(v, [0, 0.05, 0.28, 0.36, 0.48, 0.66, 0.76, 0.805, 0.83], [0.16, 0.175, 0.185, 0.17, 0.125, 0.140, 0.125, 0.07, 0.0])
        hw = np.maximum(hw, 1e-4)
        b = np.sqrt(np.clip(1 - (u / hw) ** 2, 0, 1)) * (v < 0.83)
        q = bulge * s * (0.62 * b + 0.05 * b * np.sin((u + 0.25 * lean) * 95 + 2.2 * np.sin(v * 9 + seed)) * (v < 0.72))
        q = q + bulge * s * 0.16 * np.exp(-((u - 0.03) ** 2 / 0.0035 + (v - 0.60) ** 2 / 0.0022))                       # the hands before the breast
        if seat:
            q = q + bulge * s * 0.45 * np.exp(-((v - 0.33) / 0.10) ** 2) * b
        hd = np.clip(1 - (u / 0.062) ** 2 - ((v - 0.895) / 0.082) ** 2, 0, 1)
        q = np.maximum(q, bulge * s * 0.62 * np.sqrt(hd) * 1.0)
        on = np.maximum(b > 0.02, hd > 0.02).astype(np.float32)
        if crown:
            cr = (np.abs(u) < 0.066) & (v > 0.955) & (v < 0.985 + 0.030 * np.abs(np.sin(u * 70)))
            q, on = np.where(cr, bulge * s * 0.55, q), np.maximum(on, cr)
        zz = (self.z[w] if z is None else z)
        self.put(w, on, zz + q, col)

    def light(self, sun=(-0.60, 0.55, 0.58), lit='#fff0cc', shade='#77789c', reach=11.0, sunny=1.0, bounce='#ffc27a', hs=1.0):
        z, k = self.z * hs, self.k
        gx, gy = b3_cv2.Sobel(z, b3_cv2.CV_32F, 1, 0, ksize=3, scale=k / 8), -b3_cv2.Sobel(z, b3_cv2.CV_32F, 0, 1, ksize=3, scale=k / 8)
        n = 1 / np.sqrt(1 + gx * gx + gy * gy)
        lam = np.clip((-gx * sun[0] - gy * sun[1] + sun[2]) * n, 0, 1.0)
        L = math.hypot(sun[0], sun[1])
        ux, uy, sl = sun[0] / L, sun[1] / L, sun[2] / L
        bl = np.zeros_like(z)
        if sunny:
            d = 0.12
            while d < reach:                                            # what stands between each point and the sun
                q = b3_cv2.warpAffine(z, np.float32([[1, 0, -d * ux * k], [0, 1, d * uy * k]]), (self.nw, self.nh), flags=b3_cv2.INTER_LINEAR, borderMode=b3_cv2.BORDER_CONSTANT, borderValue=-60)
                bl = np.maximum(bl, q - d * sl - z)
                d *= 1.0 if d < 0 else 1.06
                d += 0.10
        sh = b3_sm(0.02, 0.30, bl)
        ao = 1.0
        for r, g, most in ((0.5, 0.45, 0.48), (1.8, 0.26, 0.40), (5.0, 0.09, 0.25)):
            ao = ao * (1 - np.clip((KS.L2.gauss(z, r * k) - z) * g, -0.12, most))
        sky_ = 0.80 + 0.20 * gy * -n                                    # faces turned up get more of the sky
        amb = C(shade) * (ao * np.clip(sky_, 0.5, 1.1))[..., None]
        amb = amb + C(bounce) * (0.17 * np.exp(-self.Y / 14.0) * ao * np.clip(0.6 + 0.5 * gy * n, 0, 1.2))[..., None]
        img = self.c * (amb + C(lit) * (1.10 * sunny * lam ** 0.85 * (1 - sh) * np.clip(ao, 0.5, 1))[..., None]) + self.lamp
        return np.clip(img, 0, 1).astype(np.float32), self.a


def b3_icy(cv, m, r, seed=1, warm=None, a=0.92, tone=0.0, see=0.38, big=1.0):
    """a piece of clear ice with the mask m, rounded over r: it bends the light of what stands behind it, its edges shine; warm = field of firelight"""
    q = np.flatnonzero(m.max(1) > 0.02), np.flatnonzero(m.max(0) > 0.02)
    if not len(q[0]):
        return
    y0, y1, x0, x1 = max(0, q[0][0] - 3), min(H, q[0][-1] + 4), max(0, q[1][0] - 3), min(W, q[1][-1] + 4)
    w = (slice(y0, y1), slice(x0, x1))
    k = m[w]
    R_ = max(2.0, r * U)
    d = b3_cv2.distanceTransform((np.pad(k, 1) > 0.5).astype(np.uint8), b3_cv2.DIST_L2, 5)[1:-1, 1:-1]
    t = np.clip(d / R_, 0, 1)
    X, Y = XN[w], YN[w]
    lump = b3_tx(X * 2.6 * big + seed, Y * 2.6 * big, 1.5, 30 + seed % 7)
    z = R_ * np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)) * (1 + 0.10 * lump * t)
    z = KS.L2.gauss(z.astype(np.float32), max(0.8, 0.10 * R_))
    gx, gy = b3_cv2.Sobel(z, b3_cv2.CV_32F, 1, 0, ksize=3, scale=0.125), b3_cv2.Sobel(z, b3_cv2.CV_32F, 0, 1, ksize=3, scale=0.125)
    n = 1 / np.sqrt(1 + gx * gx + gy * gy)
    nx, ny = -gx * n, -gy * n
    jj, ii = np.meshgrid(np.arange(x0, x1, dtype=np.float32), np.arange(y0, y1, dtype=np.float32))
    back = b3_cv2.remap(cv._own(), jj - nx * 0.050 * U, ii - ny * 0.050 * U, b3_cv2.INTER_LINEAR, borderMode=b3_cv2.BORDER_REFLECT)
    vein = np.clip(1 - np.abs(b3_tx(X * 1.7 * big + 0.13 * seed + nx * 0.05, Y * 1.1 * big, 1.35, 41)) / 0.10, 0, 1) * t      # cracks and air in the ice
    v = 0.34 + tone + 0.10 * lump + 0.22 * (0.5 - 0.5 * ny) + 0.30 * np.clip(-0.55 * nx - 0.65 * ny, -0.5, 1)
    c = b3_ramp(v, (0.0, '#0a3448'), (0.25, '#1f7690'), (0.5, '#4fb4c8'), (0.75, '#a9e6ee'), (1.0, '#f2ffff'))
    c = c * (1 - see) + back * np.float32([0.80, 1.02, 1.08]) * see
    rim = (1 - n) ** 1.5
    c = c + C('#bff6ff') * (0.75 * np.clip(rim, 0, 1) * (0.45 + 0.55 * np.clip(-0.5 * nx - 0.6 * ny + 0.45, 0, 1)))[..., None] + C('#d8fbff') * (0.22 * vein)[..., None]
    if warm is not None:
        wf = warm[w]
        c = c + C('#ffab4c') * (wf * (0.28 + 0.95 * rim + 0.35 * np.clip(lump, 0, 1)))[..., None]
    sp = np.clip(-0.42 * nx - 0.62 * ny + 0.66 * n, 0, 1) ** 26                                                     # the glint of the moon
    c = c + sp[..., None] * 0.85
    ed = np.clip(1 - np.abs(d - 1.6 * U / 960) / (1.5 * U / 960), 0, 1)
    c = c + C('#e8ffff') * (0.42 * ed)[..., None]
    b3_put(cv, w, c, k * a)


def b3_ice_wall(R, k0, windows, warmth=1.0, bl=(0.95, 0.46), seed=3):
    """the light of an ice relief: clouded blocks with bright joints, the glow of the rooms behind it; windows = (x, y, reach, strength)"""
    X, Y, z, k = R.X, R.Y, R.z, R.k
    gx, gy = b3_cv2.Sobel(z, b3_cv2.CV_32F, 1, 0, ksize=3, scale=k / 8), -b3_cv2.Sobel(z, b3_cv2.CV_32F, 0, 1, ksize=3, scale=k / 8)
    n = 1 / np.sqrt(1 + gx * gx + gy * gy)
    nx, ny = -gx * n, -gy * n
    tn, jt = b3_blocks(X, Y, bl[0], bl[1], seed, 0.040)
    cl = b3_tx(X * 0.10 + 0.3 * tn, Y * 0.13, 1.5, 33)
    st = b3_tx(X * 0.35 + tn, Y * 0.06 + tn, 1.2, 35)
    v = 0.30 + 0.17 * (tn - 0.5) + 0.075 * cl + 0.035 * st + 0.022 * Y + 0.42 * (np.clip(-0.50 * nx + 0.62 * ny + 0.60 * n, 0, 1) - 0.60)
    c = b3_ramp(v, (0.0, '#0b3a50'), (0.25, '#1d7690'), (0.50, '#57bccd'), (0.75, '#b4ebf1'), (1.0, '#f6ffff'))
    gl = np.zeros_like(X)
    for (x, y, r, s) in windows:
        dd = np.hypot(X - x + 0.35 * (b3_hash(np.floor(Y / bl[1]), 5, 1) - 0.5), (Y - y) * 0.9)
        gl = np.maximum(gl, s * np.exp(-(dd / r) ** 2))
    gl = np.clip(gl * (0.45 + 0.95 * tn + 0.10 * cl), 0, 1) * warmth
    c = c + (b3_ramp(gl, (0, '#2a3a40'), (0.35, '#d87f34'), (0.7, '#ffbe62'), (1.0, '#fff0b8')) - c) * np.clip(gl * 1.10, 0, 0.92)[..., None]
    e = np.clip((1 - n) * 1.5, 0, 1)
    c = c + C('#c8f8ff') * (e * (0.10 + 0.55 * np.clip(-0.5 * nx + 0.62 * ny + 0.25, 0, 1)))[..., None]
    c = c * (1 - 0.30 * np.clip(0.5 * nx - 0.62 * ny - 0.2, 0, 1))[..., None]
    c = c + (C('#e6fdff') * 0.30 * (jt * (np.abs(gx) + np.abs(gy) < 0.8))[..., None])
    ao = 1 - np.clip((KS.L2.gauss(z, 0.25 * k) - z) * 1.3, 0, 0.42)
    return np.clip(c * ao[..., None] + R.lamp, 0, 1).astype(np.float32), R.a


def b3_ice_front(k=56.0):
    """the garden front of the ice palace without its porch: columns, six windows with candlelight, balustrade, statues on the roof"""
    R = B3Relief(-9.6, 9.6, 9.9, k)
    X, Y = R.X, R.Y
    R.rect(-9.2, 0, 9.2, 6.05, 0.0)
    R.rect(-9.35, 0, 9.35, 0.62, 0.22, r=0.06)
    win = []

    def window(x, i):
        R.rect(x - 0.78, 1.30, x + 0.78, 4.35, 0.10, r=0.05)
        w = R.win(x - 0.8, 1.4, x + 0.8, 4.9)
        s = np.minimum(R.arch(w, x, 3.55, 1.12, 0.52), R.Y[w] - 1.55)
        s0 = np.minimum(R.arch(w, x, 3.55, 1.50, 0.52), R.Y[w] - 1.38)
        R.put(w, R.on(s0), 0.16)
        R.put(w, R.on(s), -0.10)
        u, v = R.X[w] - x, R.Y[w] - 1.55
        lt = b3_ramp(np.hypot(u * 1.2, v - 1.5) / 1.8, (0, '#fff0b4'), (0.35, '#ffc860'), (0.8, '#e8822e'), (1.0, '#c05a20'))
        cur = np.clip((np.abs(u) - 0.24 - 0.10 * np.sin(v * 1.3) ** 2) / 0.10, 0, 1) * (v > 0.2)               # drawn curtains
        lt = lt * (1 - 0.42 * cur * (0.75 + 0.25 * np.sin(u * 60)))[..., None]
        if i in (1, 4):                                                                                        # somebody looks out
            g = -1 if i == 1 else 1
            hd = np.minimum(np.hypot(u - 0.05 * g, v - 1.42) - 0.15, np.where(v < 1.22, np.abs(u - 0.05 * g) - 0.13 - 0.16 * np.sqrt(np.clip(1.22 - v, 0, 0.6)), 9))
            wig = np.minimum(np.hypot(u - 0.05 * g, v - 1.52) - 0.19, 9)
            lt = np.where((np.minimum(hd, wig) < 0)[..., None], C('#6a2f22') * 1.0, lt)
        bar = np.minimum(np.abs(u) - 0.028, np.abs((v + 0.24) % 0.72 - 0.36) - 0.022)
        lt = np.where((bar < 0)[..., None], C('#b46a34'), lt)
        R.lamp[w] = R.lamp[w] * (1 - R.on(s))[..., None] + lt * R.on(s)[..., None]
        R.c[w] *= (1 - R.on(s))[..., None]
        R.tri(x, 4.42, 0.88, 4.92, 0.20, 0.10)
        win.append((x, 2.9, 1.45, 0.95))
    for i, x in enumerate((-7.95, -5.90, -3.85, 3.85, 5.90, 7.95)):
        window(x, i)
    for x in (-8.98, -6.92, -4.88, -2.95, 2.95, 4.88, 6.92, 8.98):                                              # columns in front of the wall
        R.rect(x - 0.34, 0.0, x + 0.34, 0.86, 0.42, r=0.05)
        R.shaft(x, 0.86, 5.15, 0.215, 0.24)
        R.rect(x - 0.31, 4.98, x + 0.31, 5.22, 0.50, r=0.04)
        for g in (-1, 1):
            R.bump(x + g * 0.22, 4.98, 0.12, 0.12, 0.20)
    R.rect(-9.4, 5.20, 9.4, 5.52, 0.40, r=0.05)
    R.rect(-9.4, 5.52, 9.4, 5.80, 0.30)
    for i in range(62):
        R.rect(-9.2 + 0.30 * i, 5.60, -9.06 + 0.30 * i, 5.76, 0.44)
    R.rect(-9.6, 5.80, 9.6, 6.05, 0.62, r=0.06)
    b3_baluster_row(R, -9.3, 9.3, 6.05, 1.02, 0.0, [-9.05, -6.92, -4.88, -2.95, 2.95, 4.88, 6.92, 9.05])
    for i, x in enumerate((-9.05, -6.92, -4.88, 4.88, 6.92, 9.05)):
        if i % 2 == 0:
            R.man(x, 7.10, 2.25, 0.1, i + 2, bulge=0.30)
        else:                                                                                                  # a vase with ice flowers
            R.shaft(x, 7.1, 7.42, 0.10, 0.1)
            R.bump(x, 7.72, 0.34, 0.38, 0.36)
            for a in np.arange(0.2, 3.2, 0.42):
                R.bump(x + 0.36 * math.cos(a), 8.12 + 0.34 * math.sin(a), 0.16, 0.16, 0.18)
    return R, win


def b3_baluster_row(R, x0, x1, y, h, z, posts, gap=0.33):
    """a balustrade: foot, small vase-shaped posts with air between them, hand rail, square posts at the given places"""
    R.rect(x0, y, x1, y + 0.14 * h, z + 0.12, r=0.03)
    n = int((x1 - x0) / gap)
    for i in range(n):
        x = x0 + (i + 0.5) * (x1 - x0) / n
        w = R.win(x - 0.14, y + 0.12 * h, x + 0.14, y + 0.86 * h)
        v = (R.Y[w] - y) / h
        hw = np.interp(v, [0.12, 0.20, 0.24, 0.40, 0.58, 0.70, 0.74, 0.80, 0.86], [0.10, 0.095, 0.055, 0.115, 0.075, 0.048, 0.085, 0.060, 0.10]) * h
        u = np.clip((R.X[w] - x) / hw, -1, 1)
        R.put(w, R.on(hw - np.abs(R.X[w] - x)), z + hw * np.sqrt(1 - u * u))
    R.rect(x0, y + 0.84 * h, x1, y + h, z + 0.16, r=0.04)
    for x in posts:
        R.rect(x - 0.21, y, x + 0.21, y + h, z + 0.20, r=0.05)
        R.rect(x - 0.26, y + 0.90 * h, x + 0.26, y + 1.06 * h, z + 0.25, r=0.04)


def b3_ice_porch(k=60.0):
    """the porch: four columns, the open door full of light, a gable with three statues"""
    R = B3Relief(-3.0, 3.0, 11.2, k)
    X, Y = R.X, R.Y
    R.rect(-2.75, 0.0, 2.75, 5.9, -0.9)
    w = R.win(-1.2, 0.5, 1.2, 5.2)
    s0, s = np.minimum(R.arch(w, 0, 3.7, 2.3, 0.52), R.Y[w] - 0.5), np.minimum(R.arch(w, 0, 3.7, 1.75, 0.52), R.Y[w] - 0.5)
    R.put(w, R.on(s0), -0.62)
    R.put(w, R.on(s), -1.3)
    u, v = R.X[w], R.Y[w] - 0.5
    lt = b3_ramp(np.hypot(u * 0.9, v - 2.7) / 3.0, (0, '#fff6cc'), (0.30, '#ffdc84'), (0.65, '#ffa83e'), (1.0, '#cc5a22'))
    ch = np.minimum(np.abs(np.hypot(u, (v - 3.1) * 2.2) - 0.42) - 0.05, np.where(v > 3.1, np.abs(u) - 0.02, 9))                      # a chandelier in the hall, its back wall
    lt = np.where((ch < 0)[..., None], C('#ffffff'), lt)
    lt = lt * (1 - 0.30 * (np.abs(np.abs(u) - 0.60) < 0.05))[..., None]
    R.lamp[w] = R.lamp[w] * (1 - R.on(s))[..., None] + lt * R.on(s)[..., None]
    for x in (-2.42, -1.42, 1.42, 2.42):
        R.rect(x - 0.36, 0.30, x + 0.36, 1.05, 0.10, r=0.05)
        R.shaft(x, 1.05, 5.05, 0.245, 0.0)
        R.rect(x - 0.35, 4.86, x + 0.35, 5.14, 0.34, r=0.04)
        for g in (-1, 1):
            R.bump(x + g * 0.25, 4.86, 0.14, 0.14, 0.22)
    R.rect(-2.92, 5.12, 2.92, 5.90, 0.22, r=0.05)
    R.rect(-3.0, 5.72, 3.0, 5.98, 0.42, r=0.05)
    R.tri(0, 5.98, 3.0, 7.75, 0.16, 0.26, up=0.26)
    for a in np.arange(0, 6.28, 0.52):                                                                         # a sun of ice in the gable
        R.bump(0.42 * math.cos(a), 6.62 + 0.42 * math.sin(a), 0.11, 0.11, 0.14)
    R.bump(0, 6.62, 0.30, 0.30, 0.22)
    for g in (-1, 1):
        R.bump(g * 1.10, 6.34, 0.42, 0.16, 0.16)
        R.bump(g * 1.72, 6.22, 0.26, 0.10, 0.12)
    R.man(0, 7.65, 2.7, 0.0, 1, bulge=0.30)
    for g in (-1, 1):
        R.man(g * 2.72, 6.2, 2.1, 0.0, 4 + g, bulge=0.30)
    for i in range(3):
        R.rect(-1.9 + 0.1 * i, 0.0 + 0.17 * i, 1.9 - 0.1 * i, 0.17 + 0.17 * i, 0.9 - 0.28 * i, r=0.03)
    return R, [(0, 3.0, 2.1, 1.0), (0, 5.2, 1.6, 0.45)]


def b3_jet(cv, pts, w, seed=1, a=1.0):
    """a jet of burning oil along the points pts with the widths w"""
    n = 46
    P = np.array(pts, np.float64)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    from_ = np.linspace(0, s[-1], n)
    q = np.stack([np.interp(from_, s, P[:, k]) for k in (0, 1)], 1)
    for _ in range(6):
        q[1:-1] = 0.25 * q[:-2] + 0.5 * q[1:-1] + 0.25 * q[2:]
    wd = np.interp(from_, s, w)
    m = 1.6 * max(w)
    X0_, X1_, Y0_, Y1_ = q[:, 0].min() - m, q[:, 0].max() + m, q[:, 1].min() - m, q[:, 1].max() + m
    win = (slice(max(0, int(Y0_ * U)), min(H, int(Y1_ * U) + 1)), slice(max(0, int(X0 + X0_ * U)), min(W, int(X0 + X1_ * U) + 1)))
    X, Y = XN[win], YN[win]
    best, T, D_ = np.full(X.shape, 9.0, np.float32), np.zeros_like(X), np.zeros_like(X)
    for i in range(n - 1):
        d = q[i + 1] - q[i]
        l2 = d @ d
        t = np.clip(((X - q[i][0]) * d[0] + (Y - q[i][1]) * d[1]) / l2, 0, 1)
        dx, dy = X - q[i][0] - t * d[0], Y - q[i][1] - t * d[1]
        r = np.hypot(dx, dy) / (wd[i] + (wd[i + 1] - wd[i]) * t)
        b = r < best
        best = np.where(b, r, best)
        T = np.where(b, (i + t) / (n - 1), T)
        D_ = np.where(b, np.sign(d[0] * dy - d[1] * dx) * r, D_)
    f1 = b3_tx(T * s[-1] * 1.1 - 0.10 * np.abs(D_), D_ * 0.055 + 0.3 * seed, 1.2, 61)
    f2 = b3_tx(T * s[-1] * 2.6, D_ * 0.11 + 0.7 * seed, 1.0, 62)
    e = best * (1 + 0.10 * f2) + (0.16 + 0.30 * T) * f1 + 0.10 * f2 + 0.20 * T ** 2 + 0.75 * b3_sm(0.80, 1.0, T)
    v = np.clip(1.05 - e, 0, 1)
    c = b3_ramp(v, (0.0, '#a01c08'), (0.18, '#e84a10'), (0.42, '#ff9420'), (0.68, '#ffd048'), (1.0, '#fffbe2'))
    b3_put(cv, win, c, b3_sm(0.02, 0.26, v) * a)
    g = Z()
    g[win] = b3_sm(0.0, 0.5, v)
    cv.add('#ff8a2a', KS.L2.gauss(g, 0.035 * U) * 0.55)
    cv.add('#ff7a20', KS.L2.gauss(g, 0.10 * U) * 0.50)


def b3_ice_elephant(cv, x, b, s, warm, glow=None):
    """the elephant of ice with its Persian rider, facing left; b = ground, s = height of the back"""
    q = lambda u, v: (x + u * s, b - v * s)
    T_ = lambda pts, w: KP.tube([q(*p) for p in pts], [k * s for k in w])
    M_ = lambda pts, n=5: KP.curve_m([q(*p) for p in pts], n)
    I = lambda m, r, seed, tone=0.0, see=0.30: b3_icy(cv, m, r * s, seed, warm, 0.96, tone, see, 1.6)
    I(T_([(-0.36, 0.50), (-0.41, 0.24), (-0.42, 0.02)], [0.22, 0.165, 0.18]), 0.09, 3, -0.16)               # legs on the far side
    I(T_([(0.30, 0.50), (0.26, 0.26), (0.24, 0.02)], [0.24, 0.165, 0.18]), 0.09, 4, -0.16)
    I(T_([(0.54, 0.78), (0.63, 0.62), (0.63, 0.42), (0.60, 0.33)], [0.045, 0.035, 0.030, 0.060]), 0.02, 5)       # tail
    I(M_([(-0.52, 0.72), (-0.43, 0.93), (-0.15, 1.005), (0.15, 0.985), (0.42, 0.90), (0.565, 0.70), (0.55, 0.47), (0.40, 0.35), (0.05, 0.30), (-0.30, 0.34), (-0.48, 0.50)]), 0.24, 1)
    I(T_([(0.40, 0.60), (0.46, 0.34), (0.42, 0.16), (0.42, 0.015)], [0.34, 0.215, 0.180, 0.205]), 0.10, 7, 0.03)
    I(T_([(-0.27, 0.56), (-0.25, 0.30), (-0.27, 0.14), (-0.27, 0.015)], [0.28, 0.205, 0.180, 0.205]), 0.10, 8, 0.03)
    for u in (0.42, -0.27):                                                                                   # toes
        for k in (-0.070, -0.022, 0.028):
            cv.over('#eaffff', ell(*q(u + k - 0.012, 0.026), 0.019 * s, 0.022 * s) * 0.75)
    I(M_([(-0.88, 0.80), (-0.84, 0.965), (-0.70, 1.055), (-0.55, 1.03), (-0.45, 0.90), (-0.46, 0.70), (-0.58, 0.585), (-0.74, 0.60), (-0.85, 0.68)]), 0.16, 2, 0.02)        # head
    I(T_([(-0.80, 0.80), (-0.93, 0.66), (-1.05, 0.66), (-1.125, 0.79), (-1.13, 0.95), (-1.19, 1.09)], [0.215, 0.180, 0.145, 0.115, 0.090, 0.082]), 0.075, 6, 0.05)            # trunk
    L = [(-0.80, 0.80), (-0.93, 0.66), (-1.05, 0.66), (-1.125, 0.79), (-1.13, 0.95), (-1.19, 1.09)]
    for t in np.arange(0.14, 0.96, 0.055):                                                                    # its rings
        i = min(4, int(t * 5))
        e = t * 5 - i
        px, py = L[i][0] + (L[i + 1][0] - L[i][0]) * e, L[i][1] + (L[i + 1][1] - L[i][1]) * e
        dx, dy = L[i + 1][0] - L[i][0], L[i + 1][1] - L[i][1]
        k = math.hypot(dx, dy)
        h = 0.43 * np.interp(t, [0, 0.2, 0.4, 0.6, 0.8, 1], [0.215, 0.180, 0.145, 0.115, 0.090, 0.082])
        b3_ln(cv, [q(px - dy / k * h, py + dx / k * h), q(px + 0.02 * dx / k, py + 0.02 * dy / k), q(px + dy / k * h, py - dx / k * h)], [0.004 * s, 0.013 * s, 0.004 * s], '#0d5468', 0.42)
    I(T_([(-0.74, 0.665), (-0.90, 0.545), (-1.03, 0.555), (-1.12, 0.645)], [0.075, 0.062, 0.045, 0.012]), 0.030, 9, 0.30, 0.15)                    # tusk
    ear = M_([(-0.62, 0.96), (-0.50, 1.045), (-0.34, 1.00), (-0.235, 0.86), (-0.235, 0.68), (-0.33, 0.52), (-0.43, 0.47), (-0.50, 0.55), (-0.55, 0.70), (-0.61, 0.82)])
    I(ear, 0.060, 10, 0.07, 0.25)
    for p in ([(-0.57, 0.92), (-0.42, 0.88), (-0.31, 0.74)], [(-0.55, 0.84), (-0.44, 0.76), (-0.36, 0.60)], [(-0.52, 0.97), (-0.40, 0.97), (-0.28, 0.86)]):
        b3_ln(cv, [q(*e) for e in b3_cr(p, 5)[:11]], 0.012 * s, '#0f5a70', 0.35)
    cv.over('#0a3446', union(ell(*q(-0.715, 0.835), 0.030 * s, 0.022 * s), KP.tube([q(-0.76, 0.865), q(-0.715, 0.878), q(-0.665, 0.852)], [0.006 * s, 0.012 * s, 0.006 * s])))
    cv.over('#ffffff', ell(*q(-0.722, 0.842), 0.008 * s))
    # the cloth on its back, with tassels
    cl = M_([(-0.22, 1.000), (0.02, 1.030), (0.27, 0.985), (0.275, 0.72), (0.255, 0.545), (0.02, 0.500), (-0.19, 0.545), (-0.225, 0.74)], 4)
    I(cl, 0.05, 12, 0.16, 0.12)
    for o, wd in ((0.030, 0.010), (0.075, 0.006)):
        b3_ln(cv, [q(-0.215 + o, 0.98), q(-0.215 + o, 0.76), q(-0.185 + o, 0.555 + o), q(0.02, 0.510 + o), q(0.25 - o, 0.555 + o), q(0.268 - o, 0.74), q(0.265 - o, 0.97)], wd * s, '#e9ffff', 0.75)
    for u in np.arange(-0.18, 0.27, 0.047):
        I(T_([(u, 0.545 - 0.03 * math.cos((u - 0.03) * 6)), (u, 0.475 - 0.03 * math.cos((u - 0.03) * 6))], [0.018, 0.034]), 0.012, 14, 0.25, 0.1)
    b3_fill(cv, [q(0.03, 0.88), q(0.10, 0.76), q(0.03, 0.64), q(-0.04, 0.76)], '#e9ffff', 0.55)
    b3_fill(cv, [q(0.03, 0.84), q(0.077, 0.76), q(0.03, 0.68), q(-0.017, 0.76)], '#2a8aa2', 0.75)
    # the rider: long coat, turban with a plume, a battle-axe on the shoulder
    I(T_([(0.13, 1.03), (0.10, 0.90), (0.03, 0.80)], [0.150, 0.105, 0.075]), 0.045, 15, 0.08)
    I(M_([(-0.055, 0.985), (-0.075, 1.12), (-0.085, 1.27), (0.0, 1.345), (0.10, 1.33), (0.165, 1.24), (0.175, 1.10), (0.20, 0.985), (0.07, 0.955)], 5), 0.085, 16, 0.10)
    I(T_([(0.10, 1.07), (-0.03, 1.02), (-0.09, 0.90), (-0.15, 0.875)], [0.135, 0.115, 0.085, 0.055]), 0.045, 17, 0.12)
    I(T_([(0.11, 1.27), (0.075, 1.12), (-0.06, 1.13)], [0.095, 0.080, 0.055]), 0.036, 18, 0.16)
    I(T_([(-0.11, 0.98), (-0.03, 1.33), (0.03, 1.62)], [0.022, 0.022, 0.022]), 0.012, 19, 0.35, 0.1)
    I(M_([(0.015, 1.52), (-0.11, 1.595), (-0.13, 1.53), (-0.115, 1.43), (0.0, 1.465)], 4), 0.03, 20, 0.30, 0.1)
    I(ell(*q(0.020, 1.405), 0.062 * s, 0.075 * s), 0.055, 21, 0.14)
    I(M_([(-0.045, 1.365), (0.0, 1.325), (0.06, 1.335), (0.06, 1.24), (-0.02, 1.21), (-0.055, 1.27)], 4), 0.03, 22, 0.0)                                 # beard
    I(M_([(-0.075, 1.445), (-0.060, 1.525), (0.020, 1.565), (0.105, 1.525), (0.125, 1.445), (0.03, 1.425)], 5), 0.045, 23, 0.24, 0.15)
    for e in (0.0, 0.03):
        b3_ln(cv, [q(-0.06 + e, 1.46), q(0.02 + e, 1.515), q(0.10 + 0.5 * e, 1.50)], 0.007 * s, '#1a7088', 0.5)
    I(T_([(0.02, 1.55), (0.045, 1.66), (0.10, 1.71)], [0.020, 0.040, 0.012]), 0.015, 24, 0.35, 0.1)
    return q(-1.205, 1.125)


def b3_icetree(cv, x, b, s, seed, warm, n=9):
    """an orange tree of ice in a tub, its leaves cut thin"""
    rn = np.random.default_rng(seed)
    q = lambda u, v: (x + u * s, b - v * s)
    b3_icy(cv, KP.curve_m([q(-0.13, 0.17), q(0.13, 0.17), q(0.105, 0.0), q(-0.105, 0.0)], 3), 0.05 * s, seed, warm, 0.95, 0.04)
    b3_icy(cv, poly([q(-0.15, 0.20), q(0.15, 0.20), q(0.15, 0.155), q(-0.15, 0.155)]), 0.018 * s, seed + 1, warm, 0.95, 0.16)
    tips = []
    tr = [KP.tube([q(0, 0.18), q(0.012, 0.36), q(-0.004, 0.55)], [0.070 * s, 0.052 * s, 0.044 * s])]
    for i in range(n):
        a = -1.35 + 2.7 * (i + 0.5) / n + rn.uniform(-0.1, 0.1)
        L = 0.24 + 0.14 * math.cos(a) + rn.uniform(-0.03, 0.03)
        p1, p2 = (0.35 * L * math.sin(a), 0.52 + 0.45 * L * math.cos(a) + 0.04), (L * math.sin(a), 0.56 + L * math.cos(a))
        tr.append(KP.tube([q(0, 0.50), q(*p1), q(*p2)], [0.030 * s, 0.022 * s, 0.010 * s]))
        tips += [p1, p2, (0.5 * (p1[0] + p2[0]), 0.5 * (p1[1] + p2[1]))]
    b3_icy(cv, union(*tr), 0.018 * s, seed + 2, warm, 0.95, 0.02)
    for lay in range(3):
        im = np.zeros((H, W), np.uint8)
        gl = []
        for (u, v) in tips:
            for _ in range(5 if lay < 2 else 3):
                a, r = rn.uniform(0, 6.28), 0.085 * math.sqrt(rn.random())
                c = (u + r * math.cos(a), v + r * math.sin(a) + 0.01)
                an, l, w = rn.uniform(0, 6.28), rn.uniform(0.034, 0.052), rn.uniform(0.012, 0.020)
                e = [(c[0] + l * t * math.cos(an) - w * math.sin(math.pi * (t + 1) / 2) * g * math.sin(an), c[1] + l * t * math.sin(an) + w * math.sin(math.pi * (t + 1) / 2) * g * math.cos(an))
                     for g in (1, -1) for t in (np.linspace(-1, 1, 6) if g > 0 else np.linspace(1, -1, 6))]
                b3_cv2.fillPoly(im, [np.round(np.array([((X0 + px * U) * 16, py * U * 16) for px, py in (q(*k) for k in e)])).astype(np.int32)], 255, b3_cv2.LINE_AA, 4)
                gl.append(q(*c))
        b3_icy(cv, im.astype(np.float32) / 255, 0.014 * s, seed + 5 + lay, warm, 0.62 + 0.14 * lay, -0.10 + 0.13 * lay, 0.42, 2.0)
        if lay == 2:
            for i in range(0, len(gl), 6):
                glowdot(cv, gl[i][0], gl[i][1], 0.007 * s / 0.4, '#f4ffff', 0.8)


def b3_furman(cv, x, y, hr, coat, hatc, d=1, look='side', skin='#d99c74', kind='fur', fire=(0.7, -0.5), collar='#4a3426', hairc='#4a3020', wide=1.0, seed=1, mood=0):
    """somebody in a winter coat before the fire: (x, y) = middle of the head, hr = its radius; look = side (profile towards d) or back"""
    q = lambda u, v: (x + u * hr, y + v * hr)
    k = wide
    m = KP.curve_m([q(-0.55 * k, 1.05), q(-1.55 * k, 1.42), q(-2.25 * k, 2.10), q(-2.65 * k, 3.6), q(-2.95 * k, 6.5), q(-3.0 * k, 9.5), q(3.0 * k, 9.5), q(2.95 * k, 6.5), q(2.65 * k, 3.6), q(2.25 * k, 2.10), q(1.55 * k, 1.42), q(0.55 * k, 1.05)], 5)
    S(cv, m, coat, bv=0.9 * hr, gl=0.12, sh=0.35, ol=0.55)
    KP.folds(cv, m, [[q(u * k, 2.2), q(u * 1.10 * k, 4.2), q(u * 1.16 * k, 8.5)] for u in (-1.75, -0.95, 0.10, 1.05, 1.80)], 0.34 * hr, 0.42)
    L = math.hypot(*fire)
    e = np.clip(m - shift(m, -0.24 * hr * fire[0] / L, -0.24 * hr * fire[1] / L), 0, 1)
    cv.over('#ffb25a', blur(e, 0.07 * hr) * m * 0.80)
    S(cv, KP.tube([q(0.0, 0.5), q(0.0, 1.5)], [1.1 * hr, 1.3 * hr]), darken(skin, 0.25), bv=0.3 * hr, gl=0.1, sh=0)
    if look == 'side':
        KP.head(cv, x, y, hr / 0.082, d, skin)
        cv.over('#ffc070', np.clip(ell(x + d * 0.42 * hr, y + 0.12 * hr, 0.52 * hr, 0.72 * hr) - ell(x + d * 0.10 * hr, y + 0.16 * hr, 0.62 * hr, 0.86 * hr), 0, 1) * 0.50)          # firelight on the face
        S(cv, KP.curve_m([q(-d * 0.98, 0.95), q(-d * 1.12, 0.10), q(-d * 0.95, -0.62), q(d * 0.10, -0.62), q(-d * 0.08, -0.08), q(-d * 0.26, 0.55), q(-d * 0.50, 1.02)], 5), hairc, bv=0.18 * hr, gl=0.3, sh=0.05)
    else:
        S(cv, ell(x, y, 0.95 * hr, 1.06 * hr), hairc, bv=0.4 * hr, gl=0.3, sh=0.1)
        cv.over(np.clip(C(skin) * 1.1, 0, 1), np.clip(ell(x + d * 0.24 * hr, y + 0.06 * hr, 0.90 * hr, 0.98 * hr) - ell(x - d * 0.02 * hr, y, 0.96 * hr, 1.08 * hr), 0, 1))
    if kind != 'shawl':
        b3_fur(cv, KP.tube([q(-1.35 * k, 1.62), q(-0.75, 1.20), q(0.0, 1.14 if look == 'side' else 1.02), q(0.75, 1.20), q(1.35 * k, 1.62)], [0.60 * hr, 0.82 * hr, 0.80 * hr, 0.82 * hr, 0.60 * hr]), collar, 0.17 * hr, fire, seed=seed)
    if kind == 'fur':
        b3_fur(cv, KP.curve_m([q(-1.16, -0.28), q(-1.18, -0.85), q(-0.80, -1.40), q(0.0, -1.58), q(0.80, -1.40), q(1.18, -0.85), q(1.16, -0.28), q(0.0, -0.42 if look == 'side' else 0.10)], 5), hatc, 0.17 * hr, fire, seed=seed + 1)
    elif kind == 'cap':                                                                                        # velvet cap with a fur brim
        S(cv, KP.curve_m([q(-1.02, -0.50), q(-1.10, -1.10), q(-0.55, -1.72), q(0.25, -1.80), q(1.02, -1.30), q(1.04, -0.50)], 5), hatc, bv=0.4 * hr, gl=0.3, sh=0.15)
        b3_fur(cv, KP.tube([q(-1.10, -0.42), q(0.0, -0.60 if look == 'side' else -0.30), q(1.10, -0.42)], [0.46 * hr, 0.56 * hr, 0.46 * hr]), collar, 0.15 * hr, fire, seed=seed + 2)
    elif kind == 'tricorn':
        S(cv, KP.tube([q(-d * 0.95, 0.35), q(-d * 1.05, 0.95), q(-d * 0.98, 1.75)], [0.60 * hr, 0.50 * hr, 0.24 * hr]), '#e8e2d6', bv=0.2 * hr, gl=0.3, sh=0.2)                # the queue of the wig
        S(cv, KP.curve_m([q(-1.75, -0.95), q(-0.90, -1.35), q(0.0, -1.55), q(0.90, -1.35), q(1.75, -0.95), q(1.0, -0.50), q(0.0, -0.42), q(-1.0, -0.50)], 5), hatc, bv=0.2 * hr, gl=0.3, sh=0.2)
        cv.over('#ffd27a', KP.tube([q(-1.70, -0.95), q(-0.9, -0.60), q(0.0, -0.50), q(0.9, -0.60), q(1.70, -0.95)], [0.10 * hr] * 5) * 0.9)
    elif kind == 'shawl':
        sh_ = KP.curve_m([q(d * 0.42, -1.02), q(-d * 0.35, -1.34), q(-d * 1.10, -0.85), q(-d * 1.28, 0.10), q(-d * 1.22, 1.10), q(-d * 1.9, 1.75), q(-d * 0.9, 2.55), q(d * 0.7, 2.35), q(d * 1.25, 1.55), q(d * 0.55, 1.12), q(-d * 0.02, 0.85), q(-d * 0.12, 0.10), q(d * 0.10, -0.55)], 6)
        S(cv, sh_, hatc, bv=0.3 * hr, gl=0.25, sh=0.25)
        KP.folds(cv, sh_, [[q(-d * 0.2, -1.1), q(-d * 0.75, 0.0), q(-d * 0.5, 1.2), q(d * 0.5, 1.6)], [q(-d * 0.75, -0.9), q(-d * 1.0, 0.4), q(-d * 0.9, 1.6), q(d * 0.2, 2.1)]], 0.18 * hr, 0.45)
        for i in range(9):
            t = i / 8.0
            cv.over(('#e8c04a', '#c83a3a', '#f4ead0')[i % 3], ell(*q(-d * (0.75 + 0.35 * math.sin(3.1 * t)), -0.7 + 2.6 * t), 0.11 * hr) * 0.85)
        e = np.clip(sh_ - shift(sh_, -0.16 * hr * fire[0] / L, -0.16 * hr * fire[1] / L), 0, 1)
        cv.over('#ffbe68', blur(e, 0.05 * hr) * sh_ * 0.75)
    if look == 'side':                                                                                         # breath in the frost
        cv.over('#dfe9f6', blur(union(ell(x + d * 1.75 * hr, y + 0.42 * hr, 0.42 * hr, 0.26 * hr), ell(x + d * 2.35 * hr, y + 0.22 * hr, 0.55 * hr, 0.36 * hr)), 0.22 * hr) * 0.42)


def b3_ice_side(U_, V_, g=0.0, seed=7):
    """clouded blocks of ice on the coordinates U_, V_ (metres), g = light behind them"""
    tn, jt = b3_blocks(U_, V_, 0.95, 0.46, seed, 0.045)
    cl = b3_tx(U_ * 0.10 + 0.3 * tn, V_ * 0.13, 1.5, 33)
    c = b3_ramp(0.26 + 0.16 * (tn - 0.5) + 0.07 * cl + 0.02 * V_, (0.0, '#0b3a50'), (0.25, '#1d7690'), (0.50, '#57bccd'), (0.75, '#b4ebf1'), (1.0, '#f6ffff'))
    g = np.clip(g * (0.6 + 0.8 * tn), 0, 1)
    c = c + (b3_ramp(g, (0, '#2a3a40'), (0.35, '#d87f34'), (0.7, '#ffbe62'), (1.0, '#fff0b8')) - c) * np.clip(g, 0, 0.9)[..., None]
    return c + C('#e6fdff') * (0.32 * jt)[..., None]

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
MUD = '#b08a5e'
LIME = '#e6dcc2'


# ===================================================================================== helpers
def log_rings(cv, cx, cy, rx, ry, n=22, wood='#c89a62', bark='#5a3e26', char=0.0, crack=True):
    """A sawn and polished cross-section of a log: bark rim, fine growth rings (narrow ones bunched), a crack."""
    S(cv, ell(cx, cy, rx, ry), bark, bv=rx * 0.08, gl=0.3, sh=0.35, ol=0.55)
    face = ell(cx, cy, rx * 0.90, ry * 0.90)
    cv.over(rgrad(cx, cy, max(rx, ry), lighten(wood, 0.15), darken(wood, 0.15)), face)
    rng = cv.rng
    t = 0.0
    rr = []
    while t < 0.95:
        t += (0.6 + 0.8 * rng.random()) / n * (0.35 if 0.55 < t < 0.68 else 1.0)
        rr.append(t)
    m = Z()
    for t in rr:
        m = union(m, ring(cx + rx * 0.02 * (1 - t), cy, rx * 0.88 * t, ry * 0.88 * t, max(0.0015, rx * 0.012)))
    cv.over(darken(wood, 0.45), m * face * 0.7)
    if crack:
        cv.over('#2a1a10', line([(cx + rx * 0.05, cy), (cx + rx * 0.88, cy - ry * 0.12)], max(0.002, rx * 0.02)) * face)
    if char:
        cv.over('#1a1410', (blur(ell(cx, cy, rx, ry), rx * 0.08) - blur(ell(cx, cy, rx * 0.72, ry * 0.72), rx * 0.1)).clip(0, 1) * char)
    D(cv, ell(cx + rx * 0.02, cy, rx * 0.04, ry * 0.04), darken(wood, 0.5))


def ice_core(cv, x0, x1, y, h, ash=None):
    m = rrect(x0, y - h / 2, x1, y + h / 2, h * 0.45)
    S(cv, m, vgrad('#f4fbff', '#8ab8d8', y - h / 2, y + h / 2), bv=h * 0.22, gl=0.8, sh=0.35, ol=0.5)
    rng = cv.rng
    x = x0 + h * 0.3
    k = 0
    while x < x1 - h * 0.3:
        w = h * (0.08 + 0.20 * rng.random())
        cv.over('#6a9ac0' if k % 2 else '#e8f6ff', rect(x, y - h / 2, x + w * 0.45, y + h / 2) * m * (0.35 if k % 2 else 0.2))
        x += w
        k += 1
    if ash is not None:
        cv.over('#2a2a30', rect(ash, y - h / 2, ash + h * 0.06, y + h / 2) * m * 0.85)
    cv.add('#ffffff', line([(x0 + h * 0.4, y - h * 0.28), (x1 - h * 0.4, y - h * 0.28)], h * 0.08) * 0.6)
    S(cv, ell(x1 - h * 0.05, y, h * 0.12, h * 0.48), '#d8eef8', bv=h * 0.06, gl=0.6, sh=0.2, ol=0.45)


def win(cv, x0, y0, x1, y1, fn, frame='#3a2a1c', bars=True, arch=False):
    m = rect(x0, y0, x1, y1) if not arch else union(rect(x0, y0 + (x1 - x0) / 2, x1, y1), ell((x0 + x1) / 2, y0 + (x1 - x0) / 2, (x1 - x0) / 2, (x1 - x0) / 2))
    b = [((x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2)), (((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1))] if bars else None
    window_view(cv, m, fn, frame=frame, bars=b)
    return m


def wall_room(cv, wall='#d8c8a8', floor='#7a5a3a', fy=0.70, dark=0.18):
    cv.fill(vgrad(lighten(wall, 0.05), darken(wall, dark), 0.0, fy))
    cv.img = np.clip(cv.img * (0.94 + 0.12 * noise(cv.rng, 7, 3)[..., None]), 0, 1)
    cv.over(vgrad(lighten(floor, 0.1), darken(floor, 0.3), fy, 1.0), band(fy, 1.02))


def desk(cv, y, col='#6a4a2e', x0=None, x1=None, legs=True):
    x0 = XL if x0 is None else x0
    x1 = XR if x1 is None else x1
    S(cv, rect(x0, y, x1, y + 0.035), vgrad(lighten(col, 0.15), darken(col, 0.1), y, y + 0.035), bv=0.008, gl=0.4, sh=0.4)
    cv.over(darken(col, 0.3), rect(x0, y + 0.035, x1, 1.02))
    cv.over(darken(col, 0.5), lines([((x, y + 0.04), (x, 1.02)) for x in np.arange(x0 + 0.1, x1, 0.25)], 0.004) * 0.5)


def ruled_page(cv, x0, y0, x1, y1, col='#f2e8d0', ink='#3a3a5a', rows=6, graph=False, a=0.7):
    S(cv, rect(x0, y0, x1, y1), col, bv=0.004, gl=0.2, sh=0.25, ol=0.35)
    h = (y1 - y0) / (rows + 1)
    if graph:
        pts = [(x0 + (x1 - x0) * (0.08 + 0.84 * t), y1 - (y1 - y0) * (0.18 + 0.55 * t ** 1.6 + 0.05 * math.sin(t * 19))) for t in np.linspace(0, 1, 14)]
        cv.over('#a8b8c8', lines([((x0 + (x1 - x0) * 0.08, y0 + h * k * 0.9 + h), (x1 - (x1 - x0) * 0.05, y0 + h * k * 0.9 + h)) for k in range(rows)], 0.0015) * 0.8)
        cv.over(ink, line(pts, 0.004) * a)
        return
    cv.over(ink, lines([((x0 + (x1 - x0) * 0.1, y0 + h * (k + 1)), (x1 - (x1 - x0) * (0.1 + 0.25 * ((k * 7) % 3) / 3), y0 + h * (k + 1))) for k in range(rows)], 0.0018) * a)


def flat_house(cv, x, base, w, h, col=LIME, door=True, win_=True):
    S(cv, rect(x - w / 2, base - h, x + w / 2, base), hgrad(lighten(col, 0.08), darken(col, 0.18), x - w / 2, x + w / 2), bv=0.006, gl=0.2, sh=0.3)
    S(cv, rect(x - w / 2 - 0.004, base - h - 0.008, x + w / 2 + 0.004, base - h), darken(col, 0.1), bv=0.003, sh=0.2)
    if door:
        D(cv, rect(x - w * 0.1, base - h * 0.5, x + w * 0.1, base), '#3a2e24', depth=-1)
    if win_ and w > 0.05:
        D(cv, rect(x + w * 0.22, base - h * 0.75, x + w * 0.36, base - h * 0.6), '#3a2e24', depth=-1)


def norse_ship(cv, cx, wl, L, d=1, hull='#5a3a22', sail='#c8422a', stripes=True, mast=True, beached=False):
    Q = lambda a, b: (cx + d * a * L, wl + b * L)
    if mast:
        thin(cv, line([Q(0.0, -0.04), Q(0.0, -0.62)], L * 0.02), '#4a3020')
        if sail:
            sm = poly([Q(-0.22, -0.56), Q(0.22, -0.56), Q(0.25, -0.16), Q(-0.25, -0.16)])
            S(cv, sm, sail, bv=0.006, gl=0.3, sh=0.25)
            if stripes:
                cv.over('#f2ead6', lines([(Q(-0.22 + 0.11 * k, -0.56), Q(-0.25 + 0.125 * k, -0.16)) for k in (1, 3)], L * 0.05) * sm * 0.9)
    m = poly([Q(-0.56, -0.20), Q(-0.50, -0.06), Q(-0.40, 0.04), Q(0.40, 0.04), Q(0.50, -0.06), Q(0.58, -0.22), Q(0.52, -0.08), Q(0.40, -0.06), Q(-0.40, -0.06),
              Q(-0.48, -0.10)])
    S(cv, m, vgrad(lighten(hull, 0.15), darken(hull, 0.25), wl - L * 0.2, wl + L * 0.05), bv=L * 0.025, gl=0.35, sh=0.3)
    cv.over(darken(hull, 0.4), line([Q(-0.44, -0.02), Q(0.44, -0.02)], 0.002) * 0.7)
    cv.over('#d8c8a0', ells([(*Q(-0.30 + 0.1 * k, -0.06), L * 0.025, L * 0.025) for k in range(7)]) * 0.9)
    if not beached:
        cv.add('#ffffff', line([Q(-0.45, 0.06), Q(0.45, 0.06)], 0.003) * 0.4)


def turf_house(cv, cx, base, w, h, wall='#7a6a52', turf='#6a9a3a', door=True):
    S(cv, rect(cx - w / 2, base - h * 0.45, cx + w / 2, base), vgrad(lighten(wall, 0.1), darken(wall, 0.3), base - h * 0.45, base), bv=0.008, gl=0.15, sh=0.35)
    cv.over(darken(wall, 0.4), lines([((cx - w / 2, base - h * 0.15 * k), (cx + w / 2, base - h * 0.15 * k - 0.003)) for k in (1, 2)], 0.003) * 0.5)
    roof = blob([(cx - w * 0.56, base - h * 0.40), (cx - w * 0.40, base - h * 0.90), (cx, base - h), (cx + w * 0.40, base - h * 0.90), (cx + w * 0.56, base - h * 0.40)])
    S(cv, roof, vgrad(lighten(turf, 0.15), darken(turf, 0.3), base - h, base - h * 0.4), bv=0.012, gl=0.15, sh=0.3)
    tex(cv, roof, 0.25, 40)
    if door:
        D(cv, rect(cx - w * 0.06, base - h * 0.34, cx + w * 0.06, base), '#2a2018', depth=-1)


def turf_church(cv, cx, base, w, h, wall='#7a6a52', turf='#6a9a3a', gable='#6a4a2e'):
    turf_house(cv, cx, base, w, h, wall, turf, door=False)
    S(cv, poly([(cx + w * 0.30, base), (cx + w * 0.30, base - h * 0.55), (cx + w * 0.42, base - h * 0.85), (cx + w * 0.54, base - h * 0.55), (cx + w * 0.54, base)]),
      vgrad(lighten(gable, 0.15), darken(gable, 0.2), base - h, base), bv=0.006, gl=0.3, sh=0.3)
    cv.over(darken(gable, 0.4), lines([((cx + w * (0.32 + 0.04 * k), base - h * 0.6), (cx + w * (0.32 + 0.04 * k), base)) for k in range(5)], 0.002) * 0.6)
    D(cv, rect(cx + w * 0.38, base - h * 0.36, cx + w * 0.46, base), '#2a1e14', depth=-1)
    thin(cv, union(line([(cx + w * 0.42, base - h * 0.85), (cx + w * 0.42, base - h * 1.10)], max(0.003, w * 0.02)),
                   line([(cx + w * 0.38, base - h * 1.00), (cx + w * 0.46, base - h * 1.00)], max(0.003, w * 0.02))), '#4a3020')


def goat(cv, x, base, s, d=1, col='#e8e0d0'):
    P = lambda u, v: (x + d * u * s, base - v * s)
    m = union(ell(*P(0.0, 0.62), s * 0.42, s * 0.22), lines([(P(u, 0.5), P(u, 0.0)) for u in (-0.30, -0.18, 0.18, 0.30)], s * 0.08),
              line([P(0.34, 0.70), P(0.50, 0.95)], s * 0.14), ell(*P(0.58, 0.96), s * 0.15, s * 0.09))
    S(cv, m, col, bv=s * 0.08, gl=0.2, sh=0.3, ol=0.55)
    cv.over('#3a3028', line([P(0.48, 1.02), P(0.36, 1.18), P(0.28, 1.14)], s * 0.05))


def donkey(cv, x, base, s, d=1, col='#8a8078', load=None):
    horse(cv, x, base, s, d=d, col=col, mane='#3a3430', bridle=None, legk=0.85)
    if load:
        S(cv, ell(x, base - s * 0.95, s * 0.30, s * 0.16), load, bv=s * 0.05, gl=0.2, sh=0.3)


def bare_tree(cv, x, base, h, col='#2a221c', crows=0):
    segs = [((x, base), (x + h * 0.02, base - h))]
    for i in range(6):
        t = 0.35 + 0.1 * i
        s_ = 1 if i % 2 else -1
        y = base - h * t
        segs.append(((x, y), (x + s_ * h * (0.30 - 0.03 * i), y - h * 0.18)))
        segs.append(((x + s_ * h * 0.15, y - h * 0.09), (x + s_ * h * 0.18, y - h * 0.24)))
    thin(cv, union(line([(x, base), (x + h * 0.02, base - h)], h * 0.05), lines(segs[1:], h * 0.018)), col, sh=0.1, ol=0.3, ow=0.002)
    if crows:
        cv.over('#111111', ells([(x + h * (0.18 * k - 0.15), base - h * (0.62 + 0.08 * k), h * 0.03, h * 0.022) for k in range(crows)]))


def vine_rows(cv, y0, y1, x0, x1, n, leaf='#5a8a2a', grape=None):
    for k in range(n):
        t = k / max(1, n - 1)
        y = y0 + (y1 - y0) * t
        s_ = 0.4 + 0.6 * t
        S(cv, curve([(x0, y), ((x0 + x1) / 2, y - 0.01), (x1, y + 0.005)], 0.03 * s_), leaf, bv=0.006, gl=0.2, sh=0.3, ol=0.4)
        cv.over('#4a3020', lines([((x, y + 0.005), (x, y + 0.04 * s_)) for x in np.arange(x0 + 0.02, x1, 0.06 * s_ + 0.02)], 0.003) * 0.7)
        if grape:
            cv.over(grape, ells([(x, y + 0.016 * s_, 0.008 * s_, 0.012 * s_) for x in np.arange(x0 + 0.04, x1, 0.08 * s_ + 0.03)]) * 0.9)


def booth(cv, x, base, w, h, c1='#c83a2a', c2='#f2ead6'):
    m = poly([(x - w / 2, base), (x - w / 2, base - h * 0.6), (x, base - h), (x + w / 2, base - h * 0.6), (x + w / 2, base)])
    S(cv, m, c2, bv=0.004, gl=0.2, sh=0.3, ol=0.5)
    cv.over(c1, lines([((x - w / 2 + (k + 0.5) * w / 6, base - h), (x - w / 2 + (k + 0.5) * w / 6, base)) for k in range(0, 6, 2)], w / 6) * m)
    thin(cv, line([(x, base - h), (x, base - h - h * 0.15)], 0.003), '#3a2a1c')
    D(cv, rect(x - w * 0.15, base - h * 0.4, x + w * 0.15, base), '#3a2a1c', depth=-1)


def arch_bridge(cv, x0, x1, deck, base, n, col='#8a8278', houses=False):
    m = rect(x0, deck, x1, base)
    w = (x1 - x0) / n
    for k in range(n):
        cx = x0 + w * (k + 0.5)
        m = sub(m, union(ell(cx, base, w * 0.32, (base - deck) * 0.55), rect(cx - w * 0.32, base - 0.001, cx + w * 0.32, base + 0.05)))
    S(cv, m, vgrad(lighten(col, 0.1), darken(col, 0.25), deck, base), bv=0.006, gl=0.2, sh=0.3)
    if houses:
        rng = cv.rng
        x = x0
        while x < x1:
            ww = w * (0.6 + 0.6 * rng.random())
            hh = (base - deck) * (0.7 + 0.6 * rng.random())
            S(cv, rect(x, deck - hh, x + ww, deck), ['#a8988a', '#8a7a6a', '#b8a890'][int(rng.random() * 3)], bv=0.004, sh=0.2)
            S(cv, poly([(x - 0.003, deck - hh), (x + ww / 2, deck - hh - hh * 0.4), (x + ww + 0.003, deck - hh)]), '#4a3a34', bv=0.003, sh=0.2)
            x += ww + 0.004


def glyph_animal(cv, kind, x, y, s, col, d=1, a=0.85):
    """Rock art: a flat painted or pecked animal silhouette."""
    P = lambda u, v: (x + d * u * s, y + v * s)
    if kind == 'giraffe':
        m = union(blob([P(-0.3, 0.0), P(0.2, -0.08), P(0.35, 0.05), P(0.25, 0.2), P(-0.3, 0.2)]), line([P(0.28, 0.0), P(0.58, -0.75)], s * 0.08),
                  ell(*P(0.64, -0.78), s * 0.10, s * 0.05), lines([(P(u, 0.15), P(u, 0.72)) for u in (-0.25, -0.12, 0.15, 0.27)], s * 0.06))
    elif kind == 'cow':
        m = union(ell(*P(0.0, 0.1), s * 0.40, s * 0.18), ell(*P(0.46, -0.02), s * 0.13, s * 0.09), lines([(P(u, 0.2), P(u, 0.55)) for u in (-0.30, -0.18, 0.18, 0.28)], s * 0.07),
                  curve([P(0.42, -0.08), P(0.30, -0.34), P(0.44, -0.46)], s * 0.05), curve([P(0.50, -0.08), P(0.62, -0.34), P(0.50, -0.46)], s * 0.05))
    else:   # hippo
        m = union(ell(*P(0.0, 0.1), s * 0.46, s * 0.24), ell(*P(0.50, 0.12), s * 0.18, s * 0.13), lines([(P(u, 0.25), P(u, 0.48)) for u in (-0.30, -0.12, 0.16, 0.30)], s * 0.10))
    cv.over(col, m * a)


def column_well(cv, cx, base, h, w, water_y):
    """The Nilometer column: an octagonal marble shaft with measuring lines, a capital and a cross-beam."""
    S(cv, rect(cx - w / 2, base - h, cx + w / 2, base), hgrad('#fbf8f0', '#a8a49a', cx - w / 2, cx + w / 2), bv=w * 0.2, gl=0.6, sh=0.35, ol=0.55)
    cv.over('#c8c4b8', lines([((cx - w * 0.2, base - h), (cx - w * 0.2, base)), ((cx + w * 0.18, base - h), (cx + w * 0.18, base))], max(0.002, w * 0.04)) * 0.6)
    marks = []
    for k in range(16):
        y = base - h * (0.06 + 0.055 * k)
        marks.append(((cx - w / 2, y), (cx + (w * 0.1 if k % 4 else w / 2), y)))
    cv.over('#3a3a3a', lines(marks, max(0.0018, w * 0.05)) * 0.8)
    S(cv, rect(cx - w * 0.85, base - h - w * 0.5, cx + w * 0.85, base - h), '#efeadc', bv=w * 0.15, gl=0.5, sh=0.3)
    S(cv, rect(cx - w * 3.2, base - h - w * 0.85, cx + w * 3.2, base - h - w * 0.5), '#7a5a3a', bv=w * 0.1, gl=0.3, sh=0.3)


@event('desert', 'industrial', tod='noon', horizon=0.62, ground='#e8cc90', clouds=0.0)
def hz_ya_animals_on_the_rock(cv):
    cv.over(vgrad('#3a7ac8', '#a8cce8', 0.0, 0.62), band(-1, 0.62))
    cliff = poly([(XL, 0.10), (0.12, 0.08), (0.40, 0.12), (0.66, 0.18), (0.74, 0.40), (0.72, 0.70), (XL, 0.74)])
    S(cv, cliff, vgrad('#d8945a', '#9a5a30', 0.08, 0.74), bv=0.02, gl=0.15, sh=0.35, ol=0.4)
    tex(cv, cliff, 0.35, 25)
    cv.over('#7a4422', lines([((XL, y), (0.72, y + 0.02)) for y in (0.26, 0.44, 0.58)], 0.004) * cliff * 0.5)
    glyph_animal(cv, 'giraffe', 0.18, 0.32, 0.16, '#f0d8b0')
    glyph_animal(cv, 'giraffe', 0.34, 0.30, 0.13, '#f0d8b0')
    glyph_animal(cv, 'cow', 0.20, 0.52, 0.13, '#8a2a1a')
    glyph_animal(cv, 'cow', 0.42, 0.50, 0.11, '#8a2a1a')
    glyph_animal(cv, 'hippo', 0.52, 0.32, 0.10, '#f0d8b0')
    sand = blob([(XL, 0.74), (0.40, 0.70), (0.72, 0.68), (XR, 0.66), (XR, 1.02), (XL, 1.02)])
    cv.over(vgrad('#eed6a0', '#c8a670', 0.66, 1.0), sand)
    camel(cv, 0.86, 0.90, 0.20, d=-1, col='#c89a5c')
    P = figure(cv, 0.66, 0.94, 0.34, d=-1, pose='hold', coat='#e8e0cc', robe='#ddd2b8', skin=SKINS[1], hat='keffiyeh', hatc='#f2ece0')
    hx, hy = P['a1'][1]
    S(cv, rect(hx - 0.04, hy - 0.025, hx + 0.004, hy + 0.025), '#3a3a3a', bv=0.004, gl=0.3, sh=0.2)


@event('river', 'ancient', tod='day', horizon=0.30, ground='#7aa848', clouds=0.1)
def hz_ya_gathering_on_the_river(cv):
    plat = poly([(XL, 0.22), (0.40, 0.24), (0.70, 0.30), (XR, 0.30), (XR, 0.42), (0.60, 0.44), (0.30, 0.40), (XL, 0.40)])
    S(cv, plat, vgrad('#eadab0', '#c8b080', 0.22, 0.44), bv=0.01, gl=0.15, sh=0.25, ol=0.3)
    fields = band(0.42, 1.02)
    cv.over(vgrad('#7ab048', '#4a8a2a', 0.42, 1.0), fields)
    cv.over('#5a9a34', lines([((XL, y), (XR, y + 0.03)) for y in np.arange(0.46, 1.0, 0.04)], 0.003) * fields * 0.5)
    riv = blob([(0.66, 0.42), (0.80, 0.42), (0.92, 0.60), (1.00, 0.80), (XR, 1.02), (0.84, 1.02), (0.78, 0.74)])
    water(cv, riv, '#4a8ac0', '#2a6aa0', 0.42, 1.0, n=8, a=0.4)
    for (x, b, h) in ((0.62, 0.50, 0.12), (0.60, 0.62, 0.15), (0.96, 0.52, 0.14)):
        palm_tree(cv, x, b, h, lean=0.02, col='#3a7a2a')
    for (x, w, h) in ((0.08, 0.08, 0.06), (0.16, 0.10, 0.08), (0.26, 0.07, 0.05), (0.12, 0.09, 0.05)):
        flat_house(cv, x, 0.56 if w != 0.09 else 0.62, w, h, col=MUD)
    for i in range(9):                                                            # herders coming down from the plateau
        t = i / 8.0
        x, b = 0.66 - 0.36 * t, 0.42 + 0.48 * t
        s = 0.05 + 0.13 * t
        if i % 3 == 0:
            figure(cv, x, b, s * 1.6, d=-1, pose='walk', coat='#e8dcc0', robe='#d8ccb0', skin=SKINS[3], hat='hair')
        elif i % 3 == 1:
            cow(cv, x, b, s, d=-1, body='#8a5a34', patch='#e8dcc8', horns='#e8dcc0')
        else:
            goat(cv, x, b, s * 0.8, d=-1, col='#d8ccb8' if i % 2 else '#4a3a30')


@event('steppe', 'ancient', tod='noon', horizon=0.34, ground='#b8a070', clouds=0.0)
def hz_ya_repeller_of_the_amorites(cv):
    cv.over(vgrad('#e8e0c8', '#f4ecd8', 0.0, 0.34), band(-1, 0.34) * 0.6)
    cv.over('#a08a5a', lines([((XL, y), (XR, y + 0.02)) for y in np.arange(0.38, 0.62, 0.03)], 0.004) * 0.5)
    wall = poly([(XL, 0.60), (0.36, 0.46), (0.86, 0.33), (XR, 0.31), (XR, 0.34), (0.86, 0.37), (0.36, 0.56), (XL, 0.76)])
    S(cv, wall, vgrad('#c89a64', '#8a6038', 0.31, 0.76), bv=0.008, gl=0.2, sh=0.35)
    cv.over('#7a5030', lines([((XL, 0.60 + k * 0.035), (XR, 0.31 + k * 0.006)) for k in range(5)], 0.002) * wall * 0.5)
    gate = poly([(0.30, 0.46), (0.42, 0.42), (0.42, 0.60), (0.30, 0.64)])
    S(cv, gate, vgrad('#d8aa70', '#9a6a40', 0.40, 0.64), bv=0.008, gl=0.2, sh=0.35)
    D(cv, poly([(0.33, 0.52), (0.39, 0.50), (0.39, 0.60), (0.33, 0.62)]), '#2a1e14', depth=-1)
    for x in (0.29, 0.44):
        P = figure(cv, x, 0.66, 0.12, d=1, pose='hold', coat='#e8e0cc', legs=SKINS[3], skin=SKINS[3], hat='hair')
        spear_(cv, P, 0.12, d=1, up=2.4)
    rng = cv.rng
    for i in range(9):
        x = 0.40 + 0.6 * (i / 8.0)
        b = 0.80 + 0.12 * rng.random()
        if i % 4 == 2:
            donkey(cv, x, b, 0.12, d=-1, col='#8a8078', load='#c8a878')
        else:
            P = figure(cv, x, b, 0.22 + 0.06 * rng.random(), d=-1, pose='carry' if i % 2 else 'stand', coat=['#c8b08a', '#8a5a3a', '#e0d4b8', '#6a5a4a'][i % 4],
                       robe=['#c8b08a', '#8a5a3a', '#e0d4b8', '#6a5a4a'][i % 4] if i % 3 == 0 else None, legs=SKINS[3], skin=SKINS[3], hat='long' if i % 3 == 0 else 'hair')
            if i % 2:
                bundle(cv, P, 0.24)
    cv.over('#8a7a50', lines([((x, 0.96), (x + 0.01, 0.92)) for x in np.arange(XL, 0.3, 0.03)], 0.003) * 0.7)


@event('interior', 'ancient')
def hz_ya_ankhtifi(cv):
    wall_room(cv, wall='#d8b884', floor='#8a6a44', fy=0.86, dark=0.35)
    reg = [(0.10, 0.26), (0.30, 0.46), (0.52, 0.72)]
    for (y0, y1) in reg:
        cv.over('#3a2a1a', line([(XL, y1 + 0.01), (XR, y1 + 0.01)], 0.006) * 0.8)
    for k in range(7):                                                            # top register: people carrying sacks of grain
        x = 0.06 + 0.13 * k
        P = figure(cv, x, 0.26, 0.15, d=1, pose='shoulder', coat='#f2ead8', legs='#a8543a', skin='#a8543a', hat='hair')
        S(cv, ell(P['n'][0] - 0.005, P['n'][1] - 0.012, 0.022, 0.015), '#d8b860', bv=0.004, gl=0.2, sh=0.1)
    cv.over('#3a6a9a', band(0.43, 0.46) * 0.8)                                    # middle: boats on a thin river
    for x in (0.18, 0.50, 0.82):
        cv.over('#2a1a10', poly([(x - 0.10, 0.415), (x + 0.10, 0.415), (x + 0.13, 0.40), (x + 0.08, 0.43), (x - 0.08, 0.43), (x - 0.13, 0.40)]))
        cv.over('#f2ead8', rect(x - 0.03, 0.34, x + 0.03, 0.40))
    P = figure(cv, 0.30, 0.72, 0.26, d=1, pose='offer', coat='#f2ead8', robe='#f2ead8', skin='#a8543a', hat='skull', hatc='#1a1410')   # the official handing out bread
    hx, hy = P['a1'][1]
    cv.over('#c88a3a', ell(hx + 0.015, hy - 0.01, 0.02, 0.014))
    for k in range(4):
        figure(cv, 0.52 + 0.11 * k, 0.72, 0.16, d=-1, pose='raise' if k % 2 else 'stand', coat='#f2ead8', legs='#a8543a', skin='#a8543a', hat='hair')
    oil_lamp(cv, 0.10, 0.90, 0.03)
    cv.add('#ffa050', blur(ell(0.12, 0.80, 0.5, 0.5), 0.1) * 0.15)


@event('interior', 'atomic')
def hz_ya_age_named_by_a_cave(cv):
    cv.fill(vgrad('#2a2826', '#0a0908', 0.0, 1.0))
    tex(cv, band(-1, 2), 0.4, 22)
    for (x, h) in ((0.10, 0.20), (0.22, 0.12), (0.80, 0.16), (0.92, 0.24), (0.66, 0.08)):   # stalactites
        S(cv, poly([(x - 0.03, -0.02), (x + 0.03, -0.02), (x + 0.004, h), (x - 0.004, h)]), hgrad('#8a8070', '#3a3630', x - 0.03, x + 0.03), bv=0.006, gl=0.6, sh=0.3)
    for (x0, x1) in ((0.06, 0.40), (0.96, 0.62)):                                 # two headlamp beams
        cv.add('#ffd8a0', blur(poly([(x0 - 0.02, 0.0), (x0 + 0.02, 0.0), (x1 + 0.16, 0.92), (x1 - 0.16, 0.92)]), 0.03) * 0.16)
    floor = blob([(XL, 0.82), (0.40, 0.78), (XR, 0.82), (XR, 1.02), (XL, 1.02)])
    S(cv, floor, vgrad('#5a5650', '#2a2826', 0.78, 1.0), bv=0.01, gl=0.6, sh=0.3)
    cv.add('#c8b8a0', ells([(0.2, 0.86, 0.06, 0.01), (0.8, 0.88, 0.08, 0.01)]) * 0.25)
    st = blob([(0.36, 0.86), (0.40, 0.66), (0.42, 0.44), (0.45, 0.26), (0.48, 0.16), (0.52, 0.15), (0.55, 0.24), (0.58, 0.44), (0.61, 0.66), (0.66, 0.86)])
    st = union(st, ells([(0.43, 0.70, 0.045, 0.06), (0.58, 0.62, 0.04, 0.07), (0.50, 0.80, 0.14, 0.06)]))
    S(cv, st, hgrad('#f0e0c0', '#7a6248', 0.38, 0.66), bv=0.03, gl=0.9, sh=0.45, ol=0.5)
    cv.over('#a8824e', lines([((0.34, y), (0.68, y + 0.006)) for y in np.arange(0.20, 0.86, 0.022)], 0.003) * st * 0.45)
    cv.add('#ffffff', curve([(0.48, 0.20), (0.45, 0.40), (0.44, 0.62)], 0.008) * st * 0.45)
    cv.add('#ffffff', ells([(0.47 + 0.08 * cv.rng.random(), 0.3 + 0.5 * cv.rng.random(), 0.004, 0.004) for _ in range(20)]) * st * 0.6)
    cv.over('#a8c8d8', ell(0.50, 0.135, 0.008, 0.012) * 0.8)                       # a drip on the tip
    S(cv, poly([(0.66, 0.92), (0.98, 0.88), (1.0, 0.98), (0.68, 1.0)]), '#c84a2a', bv=0.006, gl=0.2, sh=0.3)   # a cloth with the drill core
    S(cv, rrect(0.70, 0.91, 0.94, 0.94, 0.014), hgrad('#f0e0c0', '#a8906c', 0.70, 0.94), bv=0.006, gl=0.6, sh=0.3)
    cv.over('#a8824e', lines([((x, 0.91), (x, 0.94)) for x in np.arange(0.72, 0.94, 0.012)], 0.0015) * 0.6)
    lightpool(cv, 0.50, 0.50, 0.40, '#ffd8a0', 0.25)


@event('town', 'ancient', tod='smog', horizon=0.62, ground='#6a6050', clouds=0.0)
def hz_ya_tempest_stele(cv):
    cv.fill(vgrad('#3a2a20', '#8a6a48', 0.0, 0.62))
    cv.over('#5a4030', np.clip((noise(cv.rng, 5, 3) - 0.45) * 2, 0, 1) * band(-1, 0.6) * 0.5)
    cv.add('#e89a50', blur(ell(0.78, 0.50, 0.08, 0.08), 0.05) * 0.4)
    cv.over('#d8a070', ell(0.78, 0.50, 0.035))
    court = band(0.62, 1.02)
    cv.over(vgrad('#8a8070', '#4a443a', 0.62, 1.0), court)
    for x in (0.06, 0.20, 0.80, 0.94):                                            # temple columns
        S(cv, rect(x - 0.03, 0.18, x + 0.03, 0.66), hgrad('#c8b898', '#6a5e4a', x - 0.03, x + 0.03), bv=0.008, gl=0.2, sh=0.35)
        S(cv, rect(x - 0.045, 0.14, x + 0.045, 0.19), '#a89878', bv=0.006, sh=0.3)
    st = poly([(0.40, 0.86), (0.40, 0.30), (0.46, 0.24), (0.52, 0.28), (0.56, 0.22), (0.60, 0.30), (0.60, 0.86)])
    S(cv, st, hgrad('#8a8c90', '#3a3c40', 0.40, 0.60), bv=0.015, gl=0.3, sh=0.4, ol=0.5)
    marks = []
    for col_ in range(4):
        x = 0.425 + col_ * 0.045
        for k in range(14):
            y = 0.34 + k * 0.035
            marks.append((x, y, 0.010 if (k + col_) % 3 else 0.006, 0.008))
    cv.over('#2a2c30', ells(marks) * st * 0.8)
    cv.over('#2a2c30', lines([((0.42 + 0.045 * k, 0.32), (0.42 + 0.045 * k, 0.84)) for k in range(5)], 0.002) * st * 0.6)
    S(cv, poly([(0.62, 0.88), (0.70, 0.82), (0.74, 0.86), (0.68, 0.92)]), '#5a5c60', bv=0.006, gl=0.3, sh=0.3)   # a broken piece
    for (x, d_) in ((0.26, 1), (0.74, -1)):
        P = figure(cv, x, 0.96, 0.30, d=d_, pose='offer', coat='#f2ece0', robe='#ece4d0', skin=SKINS[3], hat='skull', hatc='#2a2a2a')
        hx, hy = P['a1'][1]
        oil_lamp(cv, hx - d_ * 0.01, hy - 0.01, 0.018)


@event('sea', 'ancient', tod='day', horizon=0.30, water='#2a6aa8', clouds=0.0)
def hz_ya_century_in_dispute(cv):
    for (pts) in ([(0.04, 0.40), (0.10, 0.34), (0.30, 0.32), (0.36, 0.38), (0.30, 0.42)], [(0.62, 0.38), (0.70, 0.32), (0.92, 0.33), (1.0, 0.40), (0.80, 0.43)]):
        S(cv, blob(pts), vgrad('#8a6a5a', '#4a3a34', 0.32, 0.43), bv=0.008, gl=0.2, sh=0.3)
    rng = cv.rng
    es = []
    for k in range(26):                                                           # a billowing ash column, widening as it rises
        t = k / 25.0
        y = 0.38 - 0.42 * t
        w = 0.025 + 0.13 * t ** 1.3
        es.append((0.48 + (rng.random() - 0.5) * w * 1.2, y, w * (0.6 + 0.4 * rng.random()), 0.03 + 0.05 * t))
    col_ = ells(es)
    S(cv, col_, vgrad('#e0dcd4', '#5a5450', -0.05, 0.38), bv=0.03, gl=0.2, sh=0.45, ol=0.4)
    cv.over('#3a3430', (blur(col_, 0.01) * hgrad('#000000', '#ffffff', 0.35, 0.65)[..., 0]).clip(0, 1) * col_ * 0.25)
    cv.over('#4a3a34', blob([(0.40, 0.37), (0.46, 0.35), (0.52, 0.35), (0.58, 0.38)]))
    slope = poly([(XL, 0.62), (0.30, 0.56), (0.70, 0.62), (XR, 0.58), (XR, 1.02), (XL, 1.02)])
    S(cv, slope, vgrad('#a88a6a', '#6a5038', 0.56, 1.0), bv=0.012, gl=0.15, sh=0.3)
    tex(cv, slope, 0.25, 30)
    for (x, b, w) in ((0.12, 0.70, 0.08), (0.22, 0.68, 0.07), (0.34, 0.72, 0.09), (0.62, 0.70, 0.08), (0.74, 0.74, 0.09), (0.86, 0.72, 0.08),
                      (0.08, 0.84, 0.11), (0.22, 0.88, 0.12), (0.40, 0.86, 0.10), (0.58, 0.90, 0.12), (0.78, 0.88, 0.11), (0.94, 0.86, 0.10)):
        flat_house(cv, x, b, w, w * 0.75, col='#f2eee4', door=b > 0.8, win_=True)
    cv.over('#ffffff', curve([(0.02, 0.425), (0.30, 0.43), (0.62, 0.435), (1.0, 0.43)], 0.004) * 0.5)


@event('harbour', 'ancient', tod='day', horizon=0.40, water='#2ab0b8', clouds=0.2)
def hz_ya_grain_for_ugarit(cv):
    hill = poly([(XL, 0.40), (XL, 0.14), (0.20, 0.12), (0.50, 0.22), (0.62, 0.40)])
    S(cv, hill, vgrad('#d8c8a0', '#a89a78', 0.12, 0.40), bv=0.01, gl=0.15, sh=0.3)
    for (x, b, w) in ((0.06, 0.24, 0.10), (0.18, 0.22, 0.09), (0.30, 0.28, 0.10), (0.42, 0.34, 0.09), (0.10, 0.36, 0.11), (0.26, 0.40, 0.10), (0.50, 0.40, 0.08)):
        flat_house(cv, x, b, w, w * 0.7, col='#e8dcc0')
    galley_ship(cv, 0.62, 0.70, 0.44, d=-1, hull='#5a3a22', sail='#e8dcc0', oars=False)
    for (x, y) in ((0.52, 0.64), (0.58, 0.635), (0.66, 0.64)):
        S(cv, ell(x, y, 0.022, 0.016), '#d8b870', bv=0.004, gl=0.2, sh=0.2)
    for x in (0.72, 0.76):
        S(cv, union(ell(x, 0.625, 0.012, 0.022), rect(x - 0.004, 0.595, x + 0.004, 0.61)), '#b86a3a', bv=0.004, gl=0.4, sh=0.2)
    quay = rect(XL, 0.80, XR, 1.02)
    S(cv, quay, vgrad('#c8b898', '#8a7a5e', 0.80, 1.0), bv=0.01, gl=0.2, sh=0.3)
    courses(cv, quay, 0.80, 1.0, 0.05, '#7a6a50', a=0.4)
    for (x, s, d_, p) in ((0.20, 0.30, 1, 'carry'), (0.32, 0.26, -1, 'stand'), (0.44, 0.28, 1, 'stand'), (0.84, 0.30, -1, 'shoulder'), (0.94, 0.26, -1, 'stand')):
        P = figure(cv, x, 0.94, s, d=d_, pose=p, coat=['#c8b08a', '#8a6a4a', '#e0d4b8'][int(x * 10) % 3], robe='#c8b08a' if p == 'stand' else None, legs=SKINS[3],
                   skin=SKINS[3], hat='hair')
        if p == 'shoulder':
            sack(cv, P['n'][0] - 0.02, P['n'][1] + 0.01, 0.05, col='#d8b870')
    sack(cv, 0.62, 0.92, 0.07, col='#d8b870')
    sack(cv, 0.70, 0.93, 0.06, col='#c8a860')


@event('night', 'ancient', tod='night', horizon=0.44, ground='#1a1a24', clouds=0.1)
def hz_ya_seven_ships(cv):
    cv.over('#f4f2e8', ell(0.84, 0.12, 0.04))
    cv.add('#d8e0f0', blur(ell(0.84, 0.12, 0.06), 0.04) * 0.3)
    hills = poly([(XL, 0.46), (XL, 0.30), (0.20, 0.26), (0.45, 0.32), (0.70, 0.28), (XR, 0.34), (XR, 0.46)])
    S(cv, hills, '#141420', bv=0.006, sh=0.2, ol=0.3)
    for (x, y) in ((0.10, 0.29), (0.48, 0.32), (0.76, 0.29)):                     # fires on the hills
        cv.glow(ell(x, y - 0.01, 0.01, 0.015), '#ff8a2a', 0.04, 0.9)
        K.flame(cv, x, y, 0.04)
    K.wall(cv, 0.14, 0.62, 0.46, 0.06, col='#3a3634', n=7)
    S(cv, rect(0.20, 0.28, 0.27, 0.46), '#3a3634', bv=0.006, gl=0.2, sh=0.3)
    S(cv, rect(0.19, 0.26, 0.28, 0.29), '#2a2826', bv=0.004, sh=0.2)
    figure(cv, 0.235, 0.265, 0.06, d=1, pose='hold', coat='#1a1a22', legs='#1a1a22', skin='#3a3030', hat='hair')
    sea = band(0.46, 1.02)
    water(cv, sea, '#14182a', '#06080e', 0.46, 1.0, n=14, col='#c8d0e8', a=0.3)
    cv.add('#c8d0e8', blur(poly([(0.82, 0.46), (0.86, 0.46), (0.94, 1.0), (0.74, 1.0)]), 0.03) * 0.12)
    for i, (x, y, L) in enumerate(((0.20, 0.56, 0.16), (0.42, 0.54, 0.14), (0.64, 0.55, 0.15), (0.86, 0.57, 0.15), (0.12, 0.70, 0.22), (0.44, 0.74, 0.24), (0.78, 0.80, 0.28))):
        galley_ship(cv, x, y, L, d=-1, hull='#0e0e12', sail='#2a2a32', oars=True)
        hx, hy = x - L * 0.55, y - L * 0.14                                       # the bird-headed prow
        cv.over('#0e0e12', union(line([(x - L * 0.46, y - L * 0.02), (hx, hy)], L * 0.03), ell(hx - L * 0.02, hy - L * 0.01, L * 0.04, L * 0.025),
                                 poly([(hx - L * 0.05, hy - L * 0.01), (hx - L * 0.10, hy + L * 0.0), (hx - L * 0.05, hy + L * 0.01)])))
        cv.add('#8090b0', line([(x - L * 0.4, y - L * 0.02), (x + L * 0.4, y - L * 0.02)], 0.002) * 0.4)


@event('lab', 'information')
def hz_ya_three_dry_years(cv):
    cv.fill(vgrad('#e8dcc4', '#a89878', 0.0, 0.62))

    def view(c):
        c.fill(vgrad('#c8dcec', '#f4ead4', 0.06, 0.40))
        c.over(vgrad('#d8b870', '#b8945a', 0.30, 0.56), band(0.30, 0.60))
        c.over('#a88a50', lines([((0.5, y), (0.95, y + 0.01)) for y in (0.36, 0.42, 0.48)], 0.004) * 0.5)
        c.add('#ffffff', blur(rect(0.5, 0.06, 0.95, 0.56), 0.05) * 0.15)
    win(cv, 0.52, 0.06, 0.92, 0.54, view)
    desk(cv, 0.62, col='#8a5a32')
    log_rings(cv, 0.36, 0.78, 0.26, 0.15, n=30, wood='#d8a870', bark='#6a4a2a')
    magnifier(cv, 0.74, 0.80, 0.22)
    S(cv, line([(0.56, 0.95), (0.70, 0.70)], 0.006), '#c8ccd2', bv=0.003, gl=0.6, sh=0.2)
    cv.add('#fff4d8', blur(rect(0.4, 0.5, 1.0, 1.0), 0.08) * 0.15)


@event('country', 'classical', tod='day', horizon=0.34, ground='#8aa848', clouds=0.2)
def hz_ya_vines_further_north(cv):
    K.mountains(cv, 0.36, '#9aa8c0', n=4, height=0.16)
    hill = poly([(XL, 0.46), (0.40, 0.38), (XR, 0.42), (XR, 1.02), (XL, 1.02)])
    cv.over(vgrad('#c8b070', '#a88a50', 0.38, 1.0), hill)
    for (x, b, h) in ((0.02, 0.48, 0.10), (0.14, 0.46, 0.09), (0.86, 0.45, 0.09), (0.96, 0.46, 0.10)):
        spread_tree(cv, x, b, h, h * 0.9, col='#9aa890', trunk='#5a4a3a', gnarl=0.5)
    for k in range(7):                                                            # rows of staked vines running into the hill
        xb = -0.30 + 0.27 * k
        xt = 0.30 + 0.07 * k
        row = []
        for j in range(9):
            t = j / 8.0
            x = xb + (xt - xb) * t
            y = 1.00 - 0.50 * t
            s = 0.07 * (1 - 0.8 * t)
            thin(cv, line([(x, y), (x, y - s * 1.6)], max(0.0015, s * 0.08)), '#5a3a22')
            row.append((x, y - s * 1.1, s * 0.55, s * 0.40))
        S(cv, ells(row), '#4a8a2a', bv=0.006, gl=0.25, sh=0.35, ol=0.45)
    P = figure(cv, 0.30, 0.94, 0.34, d=1, pose='work', coat='#e8dcc0', legs=SKINS[2], skin=SKINS[2], hat='hair')
    thin(cv, line([(0.42, 0.96), (0.42, 0.66)], 0.008), '#7a5a3a')
    S(cv, ells([(0.42, 0.70, 0.04, 0.03), (0.45, 0.76, 0.03, 0.025)]), '#4a8a2a', bv=0.006, gl=0.25, sh=0.35, ol=0.45)
    P = figure(cv, 0.76, 0.96, 0.32, d=-1, pose='hold', coat='#b84a32', legs=SKINS[2], skin=SKINS[2], hat='hair')
    hx, hy = P['a1'][1]
    S(cv, rect(hx - 0.04, hy - 0.025, hx + 0.004, hy + 0.025), '#8a5a32', bv=0.004, gl=0.3, sh=0.2)
    D(cv, rect(hx - 0.034, hy - 0.018, hx - 0.002, hy + 0.018), '#c8a040')


@event('mountain', 'information', tod='day', horizon=0.40, ground='#8a8a84', clouds=0.1)
def hz_ya_ice_on_the_pass(cv):
    K.mountains(cv, 0.46, '#a8b0bc', n=5, height=0.30)
    pass_ = band(0.44, 1.02)
    cv.over(vgrad('#8a8a86', '#5a5a56', 0.44, 1.0), pass_)
    ice = blob([(0.02, 0.52), (0.20, 0.49), (0.46, 0.50), (0.70, 0.48), (0.92, 0.52), (0.80, 0.58), (0.56, 0.60), (0.40, 0.62), (0.16, 0.60)])
    cv.over(vgrad('#b8ccd8', '#7a8a96', 0.48, 0.62), ice)
    cv.over('#5a5a58', lines([((0.06 + 0.11 * k, 0.53 + 0.01 * (k % 2)), (0.16 + 0.11 * k, 0.535)) for k in range(8)], 0.004) * ice * 0.5)   # dirt bands
    cv.add('#ffffff', curve([(0.10, 0.505), (0.40, 0.495), (0.70, 0.49)], 0.004) * ice * 0.6)
    cv.over('#4a5a64', blob([(0.10, 0.60), (0.50, 0.61), (0.80, 0.58), (0.86, 0.66), (0.50, 0.70), (0.14, 0.68)]) * 0.55)   # meltwater sheet
    cv.over('#6a8aa0', curve([(0.56, 0.62), (0.62, 0.74), (0.56, 0.88), (0.62, 1.02)], 0.018) * 0.8)
    cv.add('#e0f0ff', curve([(0.56, 0.62), (0.62, 0.74), (0.56, 0.88), (0.62, 1.02)], 0.004) * 0.6)
    rocks(cv, scatter(cv, cv.rng, XL, XR, 0.62, 1.0, 30, 0.02, 0.05), '#8a8a84')
    S(cv, curve([(0.12, 0.82), (0.24, 0.79), (0.38, 0.795), (0.48, 0.82)], 0.012), '#5a3a20', bv=0.004, gl=0.4, sh=0.3)   # the old wooden bow
    P = figure(cv, 0.62, 0.96, 0.34, d=-1, pose='kneel', coat='#c83a2a', legs='#3a3a4a', skin=SKINS[1], hat='cap', hatc='#2a4a8a')
    S(cv, rrect(0.78, 0.76, 0.90, 0.92, 0.02), '#3a5a3a', bv=0.008, gl=0.3, sh=0.3)


@event('town', 'classical', tod='dawn', horizon=0.56, ground='#c8b898', clouds=0.3)
def hz_ya_weather_diary_of_alexandria(cv):
    cv.over('#5a8ab0', band(0.50, 0.60) * 0.7)
    K.lighthouse(cv, 0.74, 0.56, h=0.44, w=0.10, col='#e8e0d0', stripe='#d8d0bc', beam=False)
    roof = band(0.62, 1.02)
    S(cv, roof, vgrad('#e8dcc4', '#b8a888', 0.62, 1.0), bv=0.01, gl=0.2, sh=0.3)
    S(cv, rect(XL, 0.60, XR, 0.64), '#d8ccb0', bv=0.006, gl=0.2, sh=0.3)
    S(cv, union(rect(0.74, 0.80, 0.86, 0.90), ell(0.80, 0.80, 0.08, 0.025)), '#e8e0cc', bv=0.006, gl=0.3, sh=0.3)   # the sundial
    thin(cv, line([(0.80, 0.80), (0.83, 0.74)], 0.006), '#3a3028')
    S(cv, union(ell(0.62, 0.86, 0.06, 0.03) * band(0.86, 9), rect(0.56, 0.84, 0.68, 0.86)), '#b88a3a', bv=0.006, gl=0.6, sh=0.3)   # bronze rain bowl
    D(cv, ell(0.62, 0.845, 0.055, 0.012), '#6a8aa0')
    P = figure(cv, 0.32, 0.94, 0.30, d=1, pose='sit', coat='#f2ece0', robe='#ece4d0', skin=SKINS[2], hat='hair', hatc='#e8e4dc')
    hx, hy = P['a1'][1]
    S(cv, rect(hx - 0.04, hy - 0.006, hx + 0.06, hy + 0.012), '#e8d8a0', bv=0.004, gl=0.3, sh=0.2)
    for x in (hx - 0.04, hx + 0.06):
        S(cv, ell(x, hy + 0.003, 0.006, 0.012), '#c8b070', bv=0.002, sh=0.1)
    S(cv, rect(0.18, 0.86, 0.40, 0.89), '#a88a60', bv=0.004, sh=0.2)


@event('town', 'medieval', tod='smog', horizon=0.62, ground='#9a9080', clouds=0.0)
def hz_ya_sun_without_brightness(cv):
    cv.fill(vgrad('#c8c8c4', '#e8e6e0', 0.0, 0.62))
    cv.over('#f8f8f4', ell(0.30, 0.18, 0.05))
    cv.add('#ffffff', blur(ell(0.30, 0.18, 0.08), 0.04) * 0.15)
    K.wall(cv, XL, XR, 0.62, 0.10, col='#b8ac94', n=12)
    for (x, ry, h) in ((0.60, 0.10, 0.20), (0.82, 0.07, 0.14), (0.16, 0.06, 0.12)):
        S(cv, rect(x - ry * 1.1, 0.52 - h * 0.3, x + ry * 1.1, 0.54), '#c8bca4', bv=0.006, gl=0.2, sh=0.3)
        K.dome(cv, x, 0.52 - h * 0.3, ry, ry * 0.9, col='#b8a468', finial='#b8a468', gloss=0.2)
    mk = band(0.62, 1.02)
    cv.over(vgrad('#a89c88', '#6a6050', 0.62, 1.0), mk)
    awning(cv, 0.02, 0.30, 0.70, col='#8a6a4a', stripe='#c8b898')
    awning(cv, 0.70, 0.98, 0.72, col='#6a7a8a', stripe='#c8c4b8')
    for (x, b, s, d_, i) in ((0.16, 0.96, 0.30, 1, 0), (0.30, 0.92, 0.26, 1, 1), (0.48, 0.95, 0.30, -1, 2), (0.66, 0.92, 0.24, -1, 3), (0.84, 0.97, 0.30, -1, 4)):
        figure(cv, x, b, s, d=d_, pose='point' if i == 2 else 'stand', coat=['#5a4a6a', '#7a5a3a', '#4a5a6a', '#8a3a2a', '#5a5a4a'][i],
               robe=['#5a4a6a', '#7a5a3a', '#4a5a6a', '#8a3a2a', '#5a5a4a'][i], skin=SKINS[2], hat='hood' if i % 2 else 'hair', hatc='#3a3a3a')


@event('interior', 'classical')
def hz_ya_letter_of_the_prefect(cv):
    wall_room(cv, wall='#8a8478', floor='#4a3a2a', fy=0.80, dark=0.4)

    def view(c):
        c.fill(vgrad('#b8c8dc', '#dce6ee', 0.08, 0.60))
        c.over('#f4f8ff', ell(0.70, 0.20, 0.04))
        c.add('#c8d8ff', blur(ell(0.70, 0.20, 0.07), 0.03) * 0.3)
        c.over(vgrad('#d8e0e8', '#a8b4c0', 0.44, 0.62), band(0.44, 0.64))
        for x in (0.52, 0.66, 0.80):
            bare_tree(c, x, 0.56, 0.16, col='#4a4448')
            c.over('#8a6a3a', ells([(x + 0.03 * k - 0.04, 0.47 + 0.02 * (k % 2), 0.006, 0.006) for k in range(4)]))
        c.over('#ffffff', ells([(0.45 + 0.5 * c.rng.random(), 0.45 + 0.17 * c.rng.random(), 0.003, 0.002) for _ in range(40)]) * 0.8)
    win(cv, 0.44, 0.08, 0.90, 0.58, view, frame='#3a2e22', arch=True)
    desk(cv, 0.66, col='#4a3424')
    S(cv, rect(0.18, 0.62, 0.40, 0.67), '#e8d8b0', bv=0.004, gl=0.2, sh=0.3)
    ruled_page(cv, 0.19, 0.625, 0.39, 0.665, rows=3, a=0.6)
    P = figure(cv, 0.18, 0.96, 0.48, d=1, pose='hold', coat='#2a2630', robe='#24222a', skin=SKINS[1], hat='hair', hatc='#4a3a2a')
    hx, hy = P['a1'][1]
    thin(cv, line([(hx, hy), (hx + 0.04, hy - 0.05)], 0.004), '#e8e0d0')
    oil_lamp(cv, 0.52, 0.64, 0.02)


@event('interior', 'medieval')
def hz_ya_failure_of_bread(cv):
    wall_room(cv, wall='#8a8a84', floor='#4a4440', fy=0.80, dark=0.45)
    rng = cv.rng
    cv.over('#5a5a56', lines([((XL, y), (XR, y)) for y in np.arange(0.06, 0.80, 0.07)], 0.003) * 0.5)
    cv.over('#5a5a56', lines([((x + (int(y * 14) % 2) * 0.06, y), (x + (int(y * 14) % 2) * 0.06, y + 0.07)) for y in np.arange(0.06, 0.80, 0.07) for x in np.arange(XL, XR, 0.12)], 0.003) * 0.5)

    def view(c):
        c.fill(vgrad('#8a929a', '#b8bcc0', 0.10, 0.50))
        c.over('#6a7a5a', band(0.40, 0.52))
        c.over('#d8dce0', lines([((0.62 + 0.2 * c.rng.random(), 0.1 + 0.4 * c.rng.random()), (0.60 + 0.2 * c.rng.random(), 0.2 + 0.3 * c.rng.random())) for _ in range(25)], 0.002) * 0.5)
    win(cv, 0.64, 0.10, 0.76, 0.50, view, frame='#5a5650', bars=False, arch=True)
    desk(cv, 0.64, col='#5a3a22')
    log_rings(cv, 0.68, 0.78, 0.20, 0.11, n=50, wood='#c89a62', bark='#4a3220', crack=False)
    P = figure(cv, 0.22, 0.96, 0.50, d=1, pose='hold', coat='#6a5a48', robe='#5a4a3a', skin=SKINS[1], hat='tonsure', hatc='#5a4030')
    S(cv, rect(0.30, 0.61, 0.44, 0.645), '#efe2c4', bv=0.004, gl=0.2, sh=0.2)
    ruled_page(cv, 0.31, 0.615, 0.43, 0.64, rows=3, a=0.5)
    hx, hy = P['a1'][1]
    quill(cv, hx + 0.02, hy - 0.04, 0.08, ang=-30)
    S(cv, rect(0.48, 0.56, 0.50, 0.64), '#f2e8c8', bv=0.003, gl=0.3, sh=0.2)
    K.flame(cv, 0.49, 0.56, 0.035)
    lightpool(cv, 0.49, 0.54, 0.30, '#ffc060', 0.3)
    del rng


@event('coast', 'medieval', tod='day', horizon=0.36, water='#3a7a9a', clouds=0.3)
def hz_ya_a_good_name(cv):
    K.mountains(cv, 0.38, '#7a7a78', n=5, height=0.22)
    cv.over('#f4f8fc', blob([(0.30, 0.20), (0.50, 0.14), (0.70, 0.18), (0.70, 0.22), (0.30, 0.24)]) * 0.9)
    meadow = poly([(XL, 0.56), (0.30, 0.50), (0.60, 0.52), (XR, 0.48), (XR, 1.02), (XL, 1.02)])
    cv.over(vgrad('#7ab84a', '#4a8a2a', 0.48, 1.0), meadow)
    tex(cv, meadow, 0.2, 40)
    cv.over('#d8c8a0', blur(curve([(XL, 0.565), (0.30, 0.505), (0.60, 0.525), (XR, 0.485)], 0.012), 0.004) * 0.8)
    norse_ship(cv, 0.24, 0.53, 0.26, d=-1, sail=None, mast=True, beached=True)
    turf_house(cv, 0.72, 0.66, 0.36, 0.14)
    for (x, s, c) in ((0.46, 0.10, '#8a5a34'), (0.58, 0.09, '#3a2a22'), (0.36, 0.11, '#a8744a')):
        cow(cv, x, 0.84 - (0.11 - s), s, d=1, body=c, patch='#e8dcc8', horns='#e8dcc0')
    for (x, i, p) in ((0.24, 0, 'walk'), (0.84, 1, 'hold'), (0.12, 3, 'walk')):
        figure(cv, x, 0.92, 0.28, d=1, pose=p, coat=FURS[i][0], legs='#4a4a5a', skin=SKINS[1], hat='hood' if i else 'hair', hatc=FURS[i][2])


@event('desert', 'industrial', tod='day', horizon=0.56, ground='#c89a6a', clouds=0.0)
def hz_ya_beam_hh_39(cv):
    for (x0, x1, b, h) in ((XL, 0.40, 0.62, 0.20), (0.62, XR, 0.64, 0.24)):          # ruined adobe walls behind
        m = poly([(x0, b), (x0, b - h), (x0 + 0.06, b - h - 0.03), (x0 + 0.14, b - h * 0.7), (x1 - 0.08, b - h * 0.9), (x1, b - h * 0.5), (x1, b)])
        S(cv, m, vgrad('#c87a52', '#8a4a2a', b - h, b), bv=0.008, gl=0.15, sh=0.35)
        courses(cv, m, b - h - 0.03, b, 0.035, '#7a3a20', a=0.35, x0=x0, x1=x1)
    S(cv, poly([(0.74, 0.40), (0.84, 0.28), (0.96, 0.40)]), '#e8e0cc', bv=0.006, gl=0.2, sh=0.3)   # camp tent
    donkey(cv, 0.12, 0.62, 0.12, d=1, col='#6a5a4a')
    P = figure(cv, 0.50, 1.30, 0.95, d=1, pose='hold', coat='#d8ccb0', legs='#6a5a44', skin=SKINS[1], hat='topi', hatc='#8a6a44')
    log_rings(cv, 0.52, 0.66, 0.21, 0.18, n=20, wood='#6a4a32', bark='#1a1410', char=0.8, crack=True)   # the charred beam section, rings showing
    for s_ in (-1, 1):
        S(cv, ell(0.52 + s_ * 0.20, 0.70, 0.035, 0.045), SKINS[1], bv=0.008, gl=0.3, sh=0.3, ol=0.5)


@event('steppe', 'medieval', tod='storm', horizon=0.42, ground='#6aa040', clouds=0.6)
def hz_ya_rain_for_the_khan(cv):
    cv.add('#ffffff', blur(band(0.20, 0.42), 0.05) * 0.15)
    for x in (0.70, 0.78, 0.86):
        yurt(cv, x, 0.46, 0.06, 0.04)
    lava = poly([(XL, 0.52), (0.10, 0.44), (0.30, 0.46), (0.42, 0.54), (XL, 0.62)])
    S(cv, lava, vgrad('#2a2a2a', '#141414', 0.44, 0.62), bv=0.008, gl=0.3, sh=0.3)
    for (x, b, h) in ((0.04, 0.46, 0.14), (0.16, 0.45, 0.10), (0.28, 0.48, 0.12)):
        spread_tree(cv, x, b, h, h * 0.9, col='#2a4a2a', trunk='#3a2a1e', feathery=False, gnarl=0.6)
    grass = band(0.56, 1.02)
    cv.over(vgrad('#7ab84a', '#4a8a2a', 0.56, 1.0), grass)
    tufts(cv, cv.rng, XL, XR, 0.56, 1.0, 80, 0.03, '#8ac85a')
    for (x, b, u, c, d_) in ((0.50, 0.62, 0.07, '#8a5a34', 1), (0.60, 0.64, 0.08, '#3a2a22', -1), (0.40, 0.74, 0.12, '#c8a078', 1), (0.68, 0.84, 0.16, '#6a4a2e', -1),
                             (0.24, 0.90, 0.18, '#e8e0d0', 1), (0.90, 0.70, 0.10, '#8a6a4a', -1)):
        horse(cv, x, b, u, d=d_, col=c, mane='#2a1c14', bridle=None, shaggy=True)


@event('town', 'medieval', tod='storm', horizon=0.40, ground='#6a6048', clouds=0.8)
def hz_ya_london_1258(cv):
    far_town(cv, 0.40, '#6a6a6a', 3)
    church(cv, 0.20, 0.40, 0.20, wall='#8a8478', roof='#4a4a50')
    fields = band(0.40, 0.54)
    cv.over(vgrad('#8a8050', '#6a603a', 0.40, 0.54), fields)
    for k in range(9):
        x = -0.15 + 0.15 * k
        cv.over('#6a7a88', poly([(x, 0.41), (x + 0.05, 0.41), (x + 0.03 + 0.06 * (k - 4), 0.54), (x - 0.03 + 0.06 * (k - 4), 0.54)]) * 0.7)   # water standing between the strips
    cv.over('#b8a058', lines([((XL + 1.5 * cv.rng.random(), y), (XL + 1.5 * cv.rng.random() + 0.04, y + 0.004)) for y in np.linspace(0.42, 0.53, 20)], 0.003) * 0.6)   # flattened grain
    river = band(0.54, 0.78)
    water(cv, river, '#5a6a70', '#3a4a50', 0.54, 0.78, n=10, a=0.3)
    cog_ship(cv, 0.46, 1.14, 0.76, 0.09)
    plank = poly([(0.50, 0.68), (0.53, 0.68), (0.36, 0.83), (0.32, 0.83)])
    S(cv, plank, '#8a6a44', bv=0.004, gl=0.3, sh=0.3)
    P = figure(cv, 0.44, 0.755, 0.18, d=-1, pose='shoulder', coat='#5a4a3a', legs='#3a3028', skin=SKINS[1], hat='hood', hatc='#4a4038')
    sack(cv, P['n'][0] + 0.01, P['n'][1] + 0.01, 0.05, col='#c8b080')
    wharf = band(0.82, 1.02)
    S(cv, wharf, vgrad('#7a5a3a', '#4a3424', 0.82, 1.0), bv=0.008, gl=0.2, sh=0.3)
    cv.over('#3a2818', lines([((x, 0.82), (x + 0.01, 1.0)) for x in np.arange(XL, XR, 0.06)], 0.003) * 0.6)
    for (x, b) in ((0.40, 0.92), (0.46, 0.93), (0.43, 0.88)):
        sack(cv, x, b, 0.06, col='#c8b080')
    for (x, s) in ((0.02, 0.24), (0.10, 0.22), (0.18, 0.24), (0.26, 0.20)):         # a thin crowd waiting
        figure(cv, x, 0.97, s, d=1, pose='stand', coat=['#5a4a3a', '#6a5a4a', '#4a4a3a'][int(x * 30) % 3], robe='#5a4a3a' if x > 0.15 else None, legs='#3a3028',
               skin=SKINS[1], hat='hood', hatc='#4a4038')
    rain(cv, 160, a=0.25)


@event('lab', 'information')
def hz_ya_mystery_eruption(cv):
    cv.fill(vgrad('#e8eef2', '#b8c4cc', 0.0, 0.62))
    S(cv, rect(0.52, 0.08, 0.90, 0.48), '#f4f2ec', bv=0.006, gl=0.2, sh=0.35)      # a poster of the volcano with its collapsed crater
    pm = rect(0.55, 0.11, 0.87, 0.45)
    cv.over(vgrad('#9ac4e0', '#d8e8f0', 0.11, 0.33), pm)
    cv.over(vgrad('#7a6a5a', '#4a5a3a', 0.24, 0.45), poly([(0.55, 0.45), (0.62, 0.32), (0.66, 0.26), (0.76, 0.26), (0.80, 0.32), (0.87, 0.45)]) * pm)
    cv.over('#3a3028', poly([(0.66, 0.26), (0.69, 0.30), (0.73, 0.30), (0.76, 0.26)]) * pm)
    cv.over('#3a6a9a', ell(0.71, 0.285, 0.025, 0.008) * pm)
    desk(cv, 0.62, col='#d0d4d8')
    ice_core(cv, 0.06, 0.60, 0.70, 0.10, ash=0.34)
    S(cv, rect(0.62, 0.78, 0.96, 0.86), '#c8a868', bv=0.004, gl=0.2, sh=0.3)        # a palm-leaf manuscript bound with string
    for k in range(3):
        S(cv, rect(0.62, 0.78 - 0.014 * k, 0.96, 0.792 - 0.014 * k), '#d8b878', bv=0.003, gl=0.2, sh=0.2)
    cv.over('#6a4a2a', lines([((0.66, 0.79), (0.92, 0.79)), ((0.66, 0.82), (0.90, 0.82)), ((0.66, 0.845), (0.91, 0.845))], 0.0015) * 0.5)
    thin(cv, union(line([(0.72, 0.74), (0.72, 0.87)], 0.004), line([(0.86, 0.74), (0.86, 0.87)], 0.004)), '#8a3a2a')


@event('coast', 'medieval', tod='arctic', horizon=0.42, water='#3a6a8a', clouds=0.3)
def hz_ya_wedding_at_hvalsey(cv):
    K.mountains(cv, 0.42, '#8a9098', n=4, height=0.18)
    for (x, y, w) in ((0.10, 0.50, 0.06), (0.30, 0.54, 0.05), (0.18, 0.60, 0.08), (0.40, 0.48, 0.04)):
        S(cv, blobm(x, y, w, w * 0.25, cv.rng, 0.3, 7), '#f2f6fa', bv=0.006, gl=0.5, sh=0.3)
    shore = poly([(0.40, 0.62), (0.60, 0.56), (XR, 0.54), (XR, 1.02), (XL, 1.02), (XL, 0.74)])
    cv.over(vgrad('#7a9a5a', '#4a6a3a', 0.54, 1.0), shore)
    tex(cv, shore, 0.2, 40)
    ch = poly([(0.44, 0.82), (0.44, 0.48), (0.56, 0.36), (0.68, 0.48), (0.68, 0.82)])   # the roofless gable end
    side = poly([(0.68, 0.82), (0.68, 0.50), (0.96, 0.54), (0.96, 0.82)])
    for m, c in ((side, '#7a7470'), (ch, '#9a948a')):
        S(cv, m, c, bv=0.01, gl=0.2, sh=0.35)
        rng = cv.rng
        es = [(0.44 + 0.52 * rng.random(), 0.36 + 0.46 * rng.random(), 0.016 + 0.01 * rng.random(), 0.010 + 0.006 * rng.random()) for _ in range(90)]
        cv.over(darken(c, 0.35), (blur(ells(es), 0.002) - ells([(e[0], e[1], e[2] * 0.8, e[3] * 0.7) for e in es])).clip(0, 1) * m * 0.7)
    D(cv, union(rect(0.53, 0.62, 0.59, 0.82), ell(0.56, 0.62, 0.03, 0.03)), '#2a2a2e', depth=-1)
    D(cv, union(rect(0.55, 0.44, 0.57, 0.52), ell(0.56, 0.44, 0.01)), '#2a2a2e', depth=-1)
    for (x, s, c, h) in ((0.20, 0.30, '#6a4a2e', 'hood'), (0.28, 0.28, '#8a7a5a', 'long'), (0.36, 0.30, '#4a4a5a', 'hair'), (0.80, 0.28, '#7a5a3a', 'hood')):
        figure(cv, x, 0.94, s, d=1, pose='stand', coat=c, robe=c, skin=SKINS[1], hat=h, hatc='#5a4a30' if h != 'long' else '#c8a050')


@event('mountain', 'renaissance', tod='day', horizon=0.40, ground='#6a8a4a', clouds=0.1)
def hz_ya_vow_against_the_glacier(cv):
    for (pts, c) in (([(XL, 0.50), (XL, 0.10), (0.02, 0.02), (0.18, 0.12), (0.30, 0.36), (0.36, 0.50)], '#6a6a72'),
                     ([(XR, 0.50), (XR, 0.12), (0.96, 0.00), (0.82, 0.10), (0.70, 0.36), (0.64, 0.50)], '#5a5a64')):
        S(cv, poly(pts), vgrad(lighten(c, 0.1), darken(c, 0.25), 0.0, 0.5), bv=0.015, gl=0.2, sh=0.35)
        tex(cv, poly(pts), 0.3, 24)
    cv.over('#f4f8fc', poly([(0.02, 0.02), (0.10, 0.06), (0.05, 0.10)]) * 0.9)
    glacier_tongue(cv, 0.20, 0.80, 0.02, 0.47, 0.48, n=7)
    mead = poly([(XL, 0.50), (0.36, 0.48), (0.64, 0.48), (XR, 0.50), (XR, 1.02), (XL, 1.02)])
    cv.over(vgrad('#7aa84a', '#4a7a2a', 0.48, 1.0), mead)
    for (x, h) in ((0.04, 0.24), (0.14, 0.30), (0.88, 0.28), (0.96, 0.22)):
        larch(cv, x, 0.64, h, col='#5a8a3a')
    S(cv, rect(0.62, 0.52, 0.74, 0.60), '#e8e0d0', bv=0.006, gl=0.2, sh=0.3)        # the chapel
    S(cv, poly([(0.61, 0.52), (0.68, 0.47), (0.75, 0.52)]), '#4a3a30', bv=0.004, sh=0.2)
    S(cv, union(rect(0.60, 0.45, 0.63, 0.54), poly([(0.595, 0.45), (0.615, 0.41), (0.635, 0.45)])), '#e8e0d0', bv=0.004, sh=0.2)
    path = curve([(0.20, 1.02), (0.36, 0.86), (0.30, 0.76), (0.50, 0.66), (0.64, 0.60)], 0.04)
    cv.over('#b8a888', path * 0.8)
    for i, (x, b) in enumerate(((0.24, 0.98), (0.32, 0.90), (0.36, 0.85), (0.32, 0.79), (0.40, 0.73), (0.48, 0.69), (0.55, 0.64))):
        s = 0.06 + 0.22 * (b - 0.6) / 0.38
        P = figure(cv, x, b, s, d=1, pose='hold' if i in (1, 4) else 'walk', coat=['#3a2a22', '#5a4a3a', '#2a2a3a', '#6a4a2a'][i % 4], legs='#2a2420',
                   skin=SKINS[1], hat='hair')
        if i == 1:
            hx, hy = P['a1'][1]
            thin(cv, union(line([(hx, hy + s * 0.2), (hx, hy - s * 0.7)], s * 0.04), line([(hx - s * 0.12, hy - s * 0.52), (hx + s * 0.12, hy - s * 0.52)], s * 0.04)), '#c8a030')
        if i == 4:
            hx, hy = P['a1'][1]
            thin(cv, line([(hx, hy + s * 0.2), (hx, hy - s * 0.7)], s * 0.03), '#4a3020')
            S(cv, rect(hx, hy - s * 0.7, hx + s * 0.25, hy - s * 0.4), '#8a2a3a', bv=0.003, sh=0.2)


@event('country', 'renaissance', tod='smog', horizon=0.50, ground='#8a9a5a', clouds=0.0)
def hz_ya_dry_fog_of_1783(cv):
    cv.fill(vgrad('#c8763a', '#e8c070', 0.0, 0.50))
    cv.over('#c85a3a', ell(0.70, 0.18, 0.045) * 0.9)
    cv.add('#e8803a', blur(ell(0.70, 0.18, 0.08), 0.04) * 0.3)
    church(cv, 0.30, 0.52, 0.34, wall='#9a8a74', roof='#5a4a40')
    for x in (0.56, 0.86):
        K.tree(cv, x, 0.52, 0.16, kind='round', leaf='#6a7a3a')
    mead = band(0.50, 1.02)
    cv.over(vgrad('#9aa860', '#6a7a3a', 0.50, 1.0), mead)
    tufts(cv, cv.rng, XL, XR, 0.56, 1.0, 50, 0.03, '#8a9a4a')
    cv.over('#d8a050', band(-1, 1.02) * 0.15)
    P = figure(cv, 0.64, 0.95, 0.40, d=1, pose='point', coat='#4a3a2a', legs='#e8e0d0', skin=SKINS[1], hat='tricorn', hatc='#1a1612')
    hx, hy = P['a2'][1]
    S(cv, rect(hx - 0.02, hy - 0.02, hx + 0.02, hy + 0.02), '#e8dcc0', bv=0.003, gl=0.2, sh=0.2)


@event('mountain', 'industrial', tod='storm', horizon=0.40, ground='#6a6a64', clouds=0.5)
def hz_ya_lake_behind_the_ice(cv):
    lake = poly([(0.20, 0.40), (0.80, 0.40), (0.78, 0.50), (0.22, 0.50)])
    water(cv, lake, '#1a2228', '#0a0e12', 0.40, 0.50, n=4, a=0.2)
    for pts, c in (([(XL, 0.20), (0.24, 0.36), (0.30, 1.02), (XL, 1.02)], '#5a5a58'), ([(XR, 0.18), (0.76, 0.36), (0.70, 1.02), (XR, 1.02)], '#4a4a48')):
        S(cv, poly(pts), vgrad(lighten(c, 0.1), darken(c, 0.3), 0.2, 1.0), bv=0.015, gl=0.15, sh=0.35)
        tex(cv, poly(pts), 0.3, 30)
    ice_wall(cv, 0.22, 0.78, 0.46, 0.90, jag=0.06, n=10, col='#dceaf4', shade='#5a88b0')
    D(cv, union(rect(0.44, 0.70, 0.54, 0.90), ell(0.49, 0.70, 0.05, 0.04)), '#1a2a3a', depth=-1)   # the tunnel cut into the ice
    for (x, b, s, d_) in ((0.40, 0.94, 0.24, 1), (0.60, 0.95, 0.26, -1), (0.48, 0.90, 0.14, 1)):
        P = figure(cv, x, b, s, d=d_, pose='work' if s > 0.2 else 'hold', coat='#3a3028', legs='#2a2420', skin=SKINS[1], hat='cap', hatc='#2a2420')
        hx, hy = P['a1'][1]
        cv.glow(ell(hx, hy + 0.01, 0.008, 0.01), '#ffa040', 0.04, 0.9)
        cv.over('#ffd080', ell(hx, hy + 0.01, 0.006, 0.009))
    cv.over('#8a8a86', band(0.92, 1.02))
    lightpool(cv, 0.50, 0.86, 0.3, '#ffa040', 0.25)


@event('country', 'industrial', tod='day', horizon=0.46, ground='#7aa848', clouds=0.3)
def hz_ya_running_machine(cv):
    road = poly([(0.46, 0.46), (0.54, 0.46), (1.10, 1.02), (-0.10, 1.02)])
    cv.over(vgrad('#c8b080', '#a8905e', 0.46, 1.0), road)
    house(cv, 0.50, 0.47, 0.16, 0.10, wall='#e8dcc0', roof='hip', roofc='#7a4a3a', windows='rows')
    for k in range(4):
        t = k / 3.0
        for s_ in (-1, 1):
            K.tree(cv, 0.50 + s_ * (0.12 + 0.30 * t), 0.48 + 0.14 * t, 0.08 + 0.10 * t, kind='round', leaf='#3f8a3c')
    b, r = 0.96, 0.08                                                             # the running machine, big and side-on
    w1, w2 = 0.24, 0.72
    for wx in (w1, w2):
        S(cv, ring(wx, b - r, r, r, 0.010), '#5a3a20', bv=0.003, gl=0.3, sh=0.2, ol=0.4)
        cv.over('#5a3a20', lines([((wx, b - r), (wx + r * math.cos(a), b - r + r * math.sin(a))) for a in np.linspace(0, math.pi * 2, 10, endpoint=False)], 0.003))
        D(cv, ell(wx, b - r, 0.012), '#3a2a1a')
    by = b - 2 * r - 0.005
    thin(cv, union(line([(w1, b - r), (w1 + 0.01, by)], 0.010), line([(w2, b - r), (w2 - 0.02, by - 0.06)], 0.010)), '#6a4020')
    S(cv, line([(w1 - 0.02, by), (w2, by - 0.01)], 0.020), '#8a5a30', bv=0.006, gl=0.4, sh=0.3, ol=0.5)   # the wooden beam
    thin(cv, line([(w2 - 0.08, by - 0.06), (w2 + 0.02, by - 0.065)], 0.008), '#3a2a1a')   # the steering bar
    s = 0.42
    ride = dict(h=(0.12, 0.84), n=(0.07, 0.71), p=(0.0, 0.40), l1=[(0.24, 0.24), (0.22, 0.0)], l2=[(-0.10, 0.22), (-0.40, 0.03)],
                a1=[(0.22, 0.60), (0.38, 0.56)], a2=[(0.20, 0.61), (0.36, 0.57)])
    hipx = 0.40
    figure(cv, hipx, by + 0.40 * s, s, d=1, pose=ride, coat='#2a3a5a', legs='#d8ccb0', skin=SKINS[1], hat='top', hatc='#1a1a1e')
    S(cv, poly([(hipx - 0.03, by - 0.10), (hipx + 0.04, by - 0.10), (hipx + 0.02, by + 0.01), (hipx - 0.10, by + 0.03)]), '#2a3a5a', bv=0.006, gl=0.3, sh=0.3, ol=0.5)   # coat tails
    cv.over('#c8b080', blur(ells([(0.22, by + 0.40 * s - 0.01, 0.05, 0.015), (0.14, by + 0.40 * s - 0.02, 0.04, 0.015)]), 0.01) * 0.7)

@event('city', 'industrial', tod='smog', horizon=0.40, ground='#e8eef2', clouds=0.2)
def hz_ya_last_frost_fair(cv):
    for (x, h) in ((0.12, 0.20), (0.40, 0.26), (0.78, 0.22)):
        S(cv, union(rect(x - 0.015, 0.40 - h * 0.5, x + 0.015, 0.40), poly([(x - 0.02, 0.40 - h * 0.5), (x, 0.40 - h), (x + 0.02, 0.40 - h * 0.5)])), '#6a6a70', bv=0.004, sh=0.2)
    arch_bridge(cv, XL, XR, 0.36, 0.50, 11, col='#8a8278', houses=True)
    ice = band(0.50, 1.02)
    cv.over(vgrad('#e8f0f4', '#b8c8d0', 0.50, 1.0), ice)
    cv.over('#a8b8c4', lines([((XL + 1.5 * cv.rng.random(), y), (XL + 1.5 * cv.rng.random() + 0.1, y)) for y in np.linspace(0.54, 0.98, 14)], 0.003) * 0.5)
    for (x, b, w, h, c) in ((0.10, 0.62, 0.12, 0.10, '#c83a2a'), (0.28, 0.60, 0.10, 0.09, '#2a5a9a'), (0.82, 0.62, 0.14, 0.11, '#c83a2a'), (0.96, 0.66, 0.10, 0.09, '#3a7a3a')):
        booth(cv, x, b, w, h, c1=c)
    elephant(cv, 0.52, 0.84, 0.26, d=1, col='#8c8a8e')
    figure(cv, 0.72, 0.88, 0.22, d=-1, pose='hold', coat='#6a2a2a', legs='#2a2420', skin=SKINS[1], hat='top', hatc='#1a1a1e')
    thin(cv, line([(0.66, 0.79), (0.70, 0.76)], 0.003), '#3a2a1a')
    for (x, b, s, c) in ((0.10, 0.92, 0.20, '#3a3a5a'), (0.22, 0.96, 0.22, '#7a3a2a'), (0.34, 0.86, 0.16, '#4a5a3a'), (0.90, 0.94, 0.20, '#5a3a4a')):
        figure(cv, x, b, s, d=1 if x < 0.5 else -1, pose='stand', coat=c, robe=c if x > 0.3 else None, legs='#2a2420', skin=SKINS[1], hat='bonnet' if x > 0.3 else 'top')
    smoke(cv, 0.80, 0.42, 0.05, n=4, col='#9a9a9a', a=0.5)


@event('interior', 'atomic')
def hz_ya_return_of_the_glaciers(cv):
    wall_room(cv, wall='#7a7060', floor='#4a3a2a', fy=0.60, dark=0.35)

    def view(c):
        c.fill(vgrad('#9a9a98', '#c8c4bc', 0.06, 0.48))
        for (x, h) in ((0.62, 0.30), (0.74, 0.24), (0.86, 0.32)):
            c.over('#6a4a3a', rect(x - 0.015, 0.48 - h, x + 0.015, 0.48))
            smoke(c, x + 0.02, 0.48 - h - 0.04, 0.04, n=4, col='#6a6a6a', a=0.6)
        c.over('#5a5250', band(0.40, 0.50))
    win(cv, 0.54, 0.06, 0.94, 0.48, view, frame='#3a3028')
    desk(cv, 0.58, col='#5a3a24')
    for (x0, y0, x1, y1, g) in ((0.06, 0.64, 0.46, 0.90, True), (0.50, 0.66, 0.86, 0.88, True), (0.30, 0.60, 0.58, 0.68, False)):
        ruled_page(cv, x0, y0, x1, y1, col='#f2ead6', ink='#1a3a8a', rows=6, graph=g, a=0.9)
    S(cv, rect(0.10, 0.92, 0.60, 0.95), '#e8dcc0', bv=0.003, gl=0.4, sh=0.2)        # slide rule
    cv.over('#3a3a3a', lines([((x, 0.92), (x, 0.935)) for x in np.arange(0.12, 0.60, 0.02)], 0.0012))
    S(cv, union(line([(0.12, 0.58), (0.16, 0.36)], 0.012), line([(0.16, 0.36), (0.26, 0.30)], 0.010)), '#2a4a3a', bv=0.004, gl=0.5, sh=0.2)   # desk lamp
    S(cv, poly([(0.22, 0.28), (0.34, 0.30), (0.32, 0.38), (0.24, 0.36)]), '#2a5a3a', bv=0.006, gl=0.6, sh=0.3)
    cv.add('#fff0b0', blur(poly([(0.26, 0.36), (0.32, 0.38), (0.50, 0.80), (0.10, 0.80)]), 0.04) * 0.3)
    S(cv, ell(0.12, 0.58, 0.04, 0.012), '#2a4a3a', bv=0.004, gl=0.4, sh=0.2)


def pylon(cv, cx, base, w, h, col='#d8b070', reliefs=True, gate=True):
    """An Egyptian temple gateway: two battered towers with a cornice, a gate between, carved ship-battle reliefs."""
    gw = w * 0.16
    for s_ in (-1, 1):
        x_in = cx + s_ * gw / 2
        x_out = cx + s_ * w / 2
        m = poly([(x_in, base), (x_out, base), (x_out - s_ * w * 0.05, base - h), (x_in, base - h)])
        S(cv, m, hgrad(lighten(col, 0.12) if s_ < 0 else col, darken(col, 0.12) if s_ < 0 else darken(col, 0.25), min(x_in, x_out), max(x_in, x_out)), bv=w * 0.02, gl=0.3, sh=0.35, ol=0.5)
        S(cv, rect(min(x_in, x_out - s_ * w * 0.06), base - h - h * 0.05, max(x_in, x_out - s_ * w * 0.06), base - h), darken(col, 0.08), bv=w * 0.01, gl=0.3, sh=0.3)
        if reliefs:
            rel = []
            xa, xb = sorted((x_in + s_ * w * 0.04, x_out - s_ * w * 0.08))
            for k in range(3):                                                    # three rows of ships and warriors
                y = base - h * (0.82 - 0.26 * k)
                for j in range(3):
                    x = xa + (xb - xa) * (j + 0.5) / 3
                    L = (xb - xa) / 3.6
                    rel.append(poly([(x - L * 0.5, y), (x + L * 0.5, y), (x + L * 0.6, y - L * 0.25), (x + L * 0.35, y + L * 0.12), (x - L * 0.35, y + L * 0.12), (x - L * 0.6, y - L * 0.25)]))
                    rel.append(line([(x, y), (x, y - L * 0.55)], max(0.0015, L * 0.04)))
                    rel.append(lines([((x - L * 0.3 + L * 0.2 * q, y), (x - L * 0.3 + L * 0.2 * q, y - L * 0.22)) for q in range(4)], max(0.0015, L * 0.05)))
            rm = union(*rel) if len(rel) > 1 else rel[0]
            cv.over(darken(col, 0.45), shift(rm, 0.002, 0.002) * m * 0.7)
            cv.over(lighten(col, 0.25), rm * m * 0.5)
            cv.over(darken(col, 0.35), lines([((xa, base - h * (0.82 - 0.26 * k) + h * 0.1), (xb, base - h * (0.82 - 0.26 * k) + h * 0.1)) for k in range(3)], max(0.0015, w * 0.004)) * m * 0.6)
    S(cv, rect(cx - gw / 2 - w * 0.01, base - h * 0.62, cx + gw / 2 + w * 0.01, base), darken(col, 0.05), bv=w * 0.01, gl=0.3, sh=0.3)
    S(cv, rect(cx - gw / 2 - w * 0.02, base - h * 0.68, cx + gw / 2 + w * 0.02, base - h * 0.60), darken(col, 0.1), bv=w * 0.01, sh=0.3)
    if gate:
        D(cv, rect(cx - gw * 0.30, base - h * 0.46, cx + gw * 0.30, base), '#2a1e14', depth=-1)


def ice_block_wall(cv, m, y0, y1, h, glow_=0.0):
    cv.over(vgrad('#d8f0ff', '#7ab0d8', y0, y1), m * 0.92)
    cv.add('#ffffff', lines([((XL, y), (XR, y)) for y in np.arange(y0, y1, h)], 0.002) * m * 0.6)
    rows = int((y1 - y0) / h) + 1
    vs = []
    for r in range(rows):
        off = (r % 2) * h * 0.9
        for x in np.arange(XL + off, XR, h * 1.8):
            vs.append(((x, y0 + r * h), (x, y0 + (r + 1) * h)))
    cv.add('#ffffff', lines(vs, 0.002) * m * 0.5)
    if glow_:
        cv.add('#ffc860', blur(m, 0.02) * m * glow_)


def ice_palace(cv, cx, base, w, h, glow_=0.25):
    body = rect(cx - w / 2, base - h * 0.62, cx + w / 2, base)
    ped = poly([(cx - w * 0.16, base - h * 0.62), (cx + w * 0.16, base - h * 0.62), (cx, base - h * 0.85)])
    tw = union(rect(cx - w * 0.05, base - h * 0.85, cx + w * 0.05, base - h * 0.62), poly([(cx - w * 0.06, base - h * 0.85), (cx, base - h), (cx + w * 0.06, base - h * 0.85)]))
    m = union(body, ped, tw)
    ice_block_wall(cv, m, base - h, base, h * 0.07, glow_)
    S(cv, rect(cx - w / 2 - 0.006, base - h * 0.64, cx + w / 2 + 0.006, base - h * 0.60), '#e8f8ff', bv=0.004, gl=0.7, sh=0.2)
    for k in range(7):                                                            # windows lit from within
        x = cx - w * 0.42 + k * w * 0.14
        wm = union(rect(x - w * 0.035, base - h * 0.48, x + w * 0.035, base - h * 0.18), ell(x, base - h * 0.48, w * 0.035, w * 0.035))
        cv.over('#ffd890', wm)
        cv.add('#ffb040', blur(wm, 0.01) * 0.5)
    cv.over('#ffd890', ell(cx, base - h * 0.74, w * 0.03, w * 0.03))
    D(cv, union(rect(cx - w * 0.05, base - h * 0.14, cx + w * 0.05, base), ell(cx, base - h * 0.14, w * 0.05, w * 0.03)), '#ffcc70', depth=-1)
    for s_ in (-1, 1):
        cv.over('#e8f8ff', lines([((cx + s_ * w * (0.5 - 0.06 * k), base - h * 0.64), (cx + s_ * w * (0.5 - 0.06 * k), base - h * 0.72)) for k in range(4)], w * 0.012))


def ice_elephant(cv, cx, base, u, d=1):
    elephant(cv, cx, base, u, d=d, col='#a8d4f0')
    cv.add('#ffffff', blur(ell(cx, base - u * 0.9, u * 0.6, u * 0.4), 0.02) * 0.25)


def theodolite(cv, x, base, h, col='#b88a3a'):
    thin(cv, lines([((x, base - h * 0.75), (x - h * 0.28, base)), ((x, base - h * 0.75), (x + h * 0.28, base)), ((x, base - h * 0.75), (x + h * 0.04, base))], h * 0.035), '#6a4a2a')
    S(cv, rect(x - h * 0.08, base - h * 0.85, x + h * 0.08, base - h * 0.75), col, bv=h * 0.02, gl=0.7, sh=0.3)
    S(cv, rrect(x - h * 0.20, base - h * 1.00, x + h * 0.16, base - h * 0.90, h * 0.04), col, bv=h * 0.02, gl=0.8, sh=0.3)
    S(cv, ell(x - h * 0.20, base - h * 0.95, h * 0.03, h * 0.05), '#3a3a3a', bv=h * 0.01, gl=0.6)


def stake(cv, x, base, h, col='#c83a2a'):
    thin(cv, line([(x, base), (x, base - h)], max(0.002, h * 0.07)), '#e8e0d0')
    cv.over(col, rect(x - h * 0.04, base - h, x + h * 0.04, base - h * 0.75))


def glacier_tongue(cv, x0, x1, top, snout, sx, col='#e8f4fc', shade='#6a9ac0', n=8):
    """A valley glacier: a snowfield in a cirque between peaks, a tongue bending down to a blue snout, dark lateral moraines."""
    w = (x1 - x0) / 2
    c = (x0 + x1) / 2
    h_ = snout - top
    pt = lambda u, t: (c + (sx - c) * t + w * u, top + h_ * t)                                       # u = across (-1 .. 1), t = down the ice (0 .. 1)
    side = [(-0.72, -0.10), (-0.65, 0.16), (-0.58, 0.38), (-0.70, 0.56), (-0.90, 0.74), (-0.97, 0.87), (-0.84, 0.965), (-0.45, 1.01), (0.0, 1.02)]
    m = KP.curve_m([pt(u, t) for u, t in side] + [pt(-u, t) for u, t in side[-2::-1]], 8)
    S(cv, m, vgrad(lighten(col, 0.35), mix(col, shade, 0.55), top, snout), bv=0.030, gl=0.3, sh=0.35, ol=0.4)
    r_ = np.random.default_rng(int(1000 * x1 + 100 * sx))
    wd = lambda t: float(np.interp(t, [-0.1, 0.16, 0.38, 0.56, 0.74, 0.87], [0.72, 0.65, 0.58, 0.70, 0.90, 0.97]))
    ls, le = [], []
    for k in range(5 * n):                                                                          # the icefall: short crevasses across, dense at the gate
        t = float(np.clip(0.30 + 0.17 * r_.normal(), 0.0, 0.62))
        a = float(r_.uniform(-0.9, 0.6))
        b = min(0.93, a + float(r_.uniform(0.18, 0.55)))
        pp = [pt(wd(t) * u, t - 0.055 * u * u + 0.006 * float(r_.normal())) for u in np.linspace(a, b, 5)]
        ls.append(curve(pp, max(0.0024, 0.011 * h_ * (0.4 + t))))
    edge = lambda f, a: pt(0.97 * f * math.cos(a), 0.42 + 0.60 * f * math.sin(a))                  # the lobe: polar coordinates round the foot of the fall
    for k in range(4 * n):                                                                          # its crevasses fan out towards the margin
        a = math.radians(float(r_.uniform(12, 168)))
        f = float(r_.uniform(0.50, 0.82))
        ls.append(curve([edge(f, a), edge(f + 0.07, a + 0.02), edge(min(0.985, f + float(r_.uniform(0.12, 0.24))), a + 0.03)], max(0.0024, 0.012 * h_)))
    le = [shift(q_, 0.0030, 0.0030) for q_ in ls]
    cv.over('#4a82b2', union(*ls) * m * 0.72)
    cv.over('#ffffff', union(*le) * m * 0.55)
    og = [curve([edge(f, math.radians(a)) for a in np.linspace(14, 166, 13)], 0.010 * h_) for f in (0.38, 0.50, 0.62, 0.74, 0.86)]
    cv.over('#86aece', union(*og) * m * 0.36)                                                       # ogives, the yearly bands
    for q_, a_ in (([(-u * 0.985, t) for u, t in side[1:6]], 0.8), ([(u * 0.985, t) for u, t in side[1:6]], 0.8), ([(0.05, -0.05), (0.11, 0.18), (0.10, 0.38), (0.17, 0.58), (0.27, 0.76), (0.31, 0.97)], 0.80)):
        mo = blur(KP.tube([pt(u, t) for u, t in q_], list(np.linspace(0.010, 0.030, len(q_)) * h_ * (2.0 if len(q_) == 5 else 1.5))), 0.0022 * h_ / 0.6)
        g_ = noise(cv.rng, 60, 1)
        cv.over(mix('#5a5650', '#8a847a', 0.4), np.clip((mo + 1.5 * (g_ - 0.5) - 0.42) * 2.6, 0, 1) * (mo > 0.04) * m * a_)      # lateral moraines and a medial one: loose stones that melt out
    foot = m * np.clip((YN - (snout - 0.16 * h_)) / (0.16 * h_), 0, 1)
    cv.over('#2f6ea8', foot * 0.45)                                                                 # blue ice at the front, the mouth of the melt stream
    cv.over('#0c2742', blur(ell(sx, snout + 0.010, 0.10 * w, 0.075 * h_), 0.002) * m * 0.9)
    return m


def curves_lines(cv, x0, x1, top, snout, sx, n):
    ls = []
    for k in range(n):
        t = (k + 0.5) / n
        y = top + (snout - top) * t
        w = (x1 - x0) * 0.5 * (1 - 0.6 * t)
        ls.append(curve([(sx - w, y - 0.01), (sx, y + 0.02), (sx + w, y - 0.01)], 0.003))
    return union(*ls)


def ski_plane(cv, cx, base, s, col='#c83a2a'):
    S(cv, union(ell(cx, base - s * 0.30, s * 0.55, s * 0.12), poly([(cx + s * 0.45, base - s * 0.34), (cx + s * 0.75, base - s * 0.50), (cx + s * 0.78, base - s * 0.30), (cx + s * 0.50, base - s * 0.26)])),
      col, bv=s * 0.04, gl=0.6, sh=0.3, ol=0.5)
    S(cv, rect(cx - s * 0.30, base - s * 0.48, cx + s * 0.30, base - s * 0.40), '#e8e4dc', bv=s * 0.02, gl=0.5, sh=0.3)
    D(cv, rect(cx - s * 0.30, base - s * 0.36, cx - s * 0.18, base - s * 0.30), '#2a3a4a')
    thin(cv, lines([((cx - s * 0.2, base - s * 0.2), (cx - s * 0.24, base - s * 0.04)), ((cx + s * 0.1, base - s * 0.2), (cx + s * 0.14, base - s * 0.04))], s * 0.025), '#3a3a3a')
    S(cv, rrect(cx - s * 0.40, base - s * 0.05, cx + s * 0.30, base, s * 0.02), '#d8d8dc', bv=s * 0.01, gl=0.5, sh=0.2)
    S(cv, union(line([(cx - s * 0.55, base - s * 0.48), (cx - s * 0.55, base - s * 0.12)], s * 0.025)), '#3a3a3a', bv=s * 0.01, sh=0.2)


def baroque_front(cv, cx, base, w, h, col='#f0e4c4', roof='#7a8a8a'):
    S(cv, rect(cx - w / 2, base - h, cx + w / 2, base), vgrad(lighten(col, 0.06), darken(col, 0.14), base - h, base), bv=0.008, gl=0.3, sh=0.3, ol=0.5)
    S(cv, poly([(cx - w / 2 - 0.005, base - h), (cx - w / 2 + 0.03, base - h - h * 0.35), (cx + w / 2 - 0.03, base - h - h * 0.35), (cx + w / 2 + 0.005, base - h)]), roof, bv=0.006, gl=0.3, sh=0.3)
    S(cv, rect(cx - w * 0.10, base - h * 1.18, cx + w * 0.10, base), darken(col, 0.04), bv=0.008, gl=0.3, sh=0.3)   # central pavilion
    S(cv, poly([(cx - w * 0.12, base - h * 1.18), (cx, base - h * 1.45), (cx + w * 0.12, base - h * 1.18)]), lighten(col, 0.04), bv=0.006, gl=0.3, sh=0.3)
    K.dome(cv, cx, base - h * 1.45, w * 0.035, w * 0.05, col=roof, finial='#c8a040', gloss=0.3)
    wins = []
    n = int(w / 0.035)
    for k in range(n):
        x = cx - w / 2 + (k + 0.5) * w / n
        for r in (0.30, 0.68):
            wins.append(rect(x - w / n * 0.22, base - h * (r + 0.22), x + w / n * 0.22, base - h * r))
    D(cv, union(*wins), '#4a5a6a', depth=-1)
    cv.over(darken(col, 0.2), line([(cx - w / 2, base - h * 0.52), (cx + w / 2, base - h * 0.52)], 0.003) * 0.7)


@wonder('medieval', 'river', tod='day', horizon=0.30, ground='#c8a878', people='none', clouds=0.2)
def hz_nilometer_of_roda(cv):
    if ICON:
        cv.fill(vgrad('#9ac8e8', '#e8dcc0', 0.0, 0.5))
        well = rect(0.10, 0.30, 0.90, 1.02)
        S(cv, well, hgrad('#e0c898', '#9a7a50', 0.10, 0.90), bv=0.02, gl=0.2, sh=0.35)
        cv.over(vgrad('#5a9a7a', '#2a5a4a', 0.78, 1.0), rect(0.18, 0.80, 0.82, 1.02))
        cv.over('#7a5a3a', lines([((0.12 + 0.05 * k, 0.40 + 0.05 * k), (0.12 + 0.05 * k + 0.05, 0.40 + 0.05 * k)) for k in range(8)], 0.02) * 0.8)
        column_well(cv, 0.56, 0.92, 0.70, 0.12, 0.80)
        cv.over('#5a9a7a', rect(0.18, 0.86, 0.82, 1.02) * 0.85)
        return
    cv.over(vgrad('#7ab0e0', '#c8e0f0', 0.0, 0.30), band(-1, 0.30))
    for (x, h) in ((XL + 0.05, 0.22), (0.02, 0.18), (1.0, 0.20), (XR - 0.04, 0.24)):
        palm_tree(cv, x, 0.34, h, lean=0.02, col='#3a7a2a')
    K.dome(cv, 0.50, 0.14, 0.13, 0.11, col='#e8dcc0', finial='#c8a040', gloss=0.2)   # the domed pavilion over the well
    S(cv, rect(0.34, 0.14, 0.66, 0.22), '#d8c4a0', bv=0.008, gl=0.2, sh=0.3)
    wall = rect(XL, 0.22, XR, 1.02)
    S(cv, wall, vgrad('#e8d0a0', '#8a6a44', 0.22, 1.0), bv=0.0, gl=0.0, sh=0.0)
    inner = poly([(-0.10, 0.28), (1.10, 0.28), (0.92, 1.02), (0.08, 1.02)])
    cv.over(vgrad('#c8a874', '#6a4c30', 0.28, 1.0), inner)
    courses(cv, inner, 0.28, 1.0, 0.04, '#5a4028', a=0.35)
    for s_ in (-1, 1):                                                            # stairs down the walls
        st = []
        for k in range(14):
            t = k / 13.0
            x = 0.50 + s_ * (0.56 - 0.08 * t)
            y = 0.34 + 0.48 * t
            st.append(rect(min(x, x - s_ * 0.10), y, max(x, x - s_ * 0.10), y + 0.03))
        S(cv, union(*st), vgrad('#e0c898', '#9a7a50', 0.34, 0.86), bv=0.004, gl=0.3, sh=0.35)
    S(cv, union(rect(XL, 0.22, XR, 0.28), rect(XL, 0.22, -0.10, 1.02), rect(1.10, 0.22, XR, 1.02)), vgrad('#e8d4a8', '#a8845a', 0.22, 1.0), bv=0.008, gl=0.2, sh=0.35)
    water(cv, rect(0.08, 0.80, 0.92, 1.02), '#5a9a7a', '#2a5a4a', 0.80, 1.0, n=10, a=0.35)
    column_well(cv, 0.50, 0.92, 0.62, 0.06, 0.80)
    cv.over('#4a8a6a', rect(0.08, 0.86, 0.92, 1.02) * 0.8)
    cv.add('#c8e8d8', lines([((0.40, 0.865), (0.60, 0.865))], 0.003) * 0.6)
    cv.add('#fff4d8', blur(poly([(0.20, 0.28), (0.60, 0.28), (0.80, 1.0), (0.40, 1.0)]), 0.06) * 0.15)


@wonder('classical', 'desert', tod='day', horizon=0.56, ground='#d8b880', people='none', clouds=0.0)
def hz_temple_of_ramesses_iii(cv):
    if ICON:
        cv.fill(vgrad('#7ab0e0', '#d8e8f4', 0.0, 0.8))
        pylon(cv, 0.58, 0.96, 0.80, 0.62)
        return
    cv.over(vgrad('#c8a070', '#a87a4a', 0.30, 0.56), poly([(XL, 0.56), (XL, 0.30), (0.10, 0.28), (0.40, 0.34), (0.70, 0.28), (1.0, 0.30), (XR, 0.34), (XR, 0.56)]))
    tex(cv, band(0.28, 0.56), 0.25, 30)
    encl = rect(XL, 0.50, XR, 0.66)
    S(cv, encl, vgrad('#9a7a54', '#6a5034', 0.50, 0.66), bv=0.006, gl=0.15, sh=0.3)
    cv.over('#5a4028', lines([((XL, y), (XR, y)) for y in np.arange(0.52, 0.66, 0.02)], 0.0015) * encl * 0.5)
    pylon(cv, 0.50, 0.86, 1.00, 0.52)
    S(cv, rect(XL, 0.86, XR, 1.02), vgrad('#e0c898', '#b89a6a', 0.86, 1.0), bv=0.006, gl=0.2, sh=0.3)
    for (x, s) in ((0.10, 0.12), (0.84, 0.13), (0.92, 0.11)):
        figure(cv, x, 0.96, s, d=1 if x < 0.5 else -1, pose='stand', coat='#f2ece0', robe='#ece4d0', skin=SKINS[3], hat='skull', hatc='#2a2a2a')


@wonder('classical', 'mountain', tod='day', horizon=0.40, ground='#7a9a5a', people='none', clouds=0.2)
def hz_via_claudia_augusta(cv):
    if ICON:
        K.mountains(cv, 0.50, '#a8b0bc', n=3, height=0.36)
        cv.over(vgrad('#7aa04a', '#4a7a2a', 0.46, 1.0), band(0.46, 1.02))
        road = poly([(0.50, 0.46), (0.56, 0.46), (0.98, 1.02), (0.30, 1.02)])
        S(cv, road, vgrad('#b8b4a8', '#7a766a', 0.46, 1.0), bv=0.01, gl=0.2, sh=0.3)
        cv.over('#5a5650', lines([((0.40 + 0.05 * k, 0.50 + 0.07 * k), (0.66 + 0.05 * k, 0.50 + 0.07 * k)) for k in range(8)], 0.006) * road * 0.6)
        S(cv, union(rect(0.12, 0.58, 0.26, 0.94), ell(0.19, 0.58, 0.07, 0.04)), hgrad('#d8d4c8', '#7a766a', 0.12, 0.26), bv=0.02, gl=0.4, sh=0.35, ol=0.6)
        return
    K.mountains(cv, 0.36, '#a8b0bc', n=6, height=0.30)
    for (x, y) in ((0.10, 0.14), (0.70, 0.12), (0.90, 0.16)):
        cv.over('#f4f8fc', blobm(x, y, 0.06, 0.02, cv.rng, 0.3, 7) * 0.9)
    cv.over(vgrad('#6a9a4a', '#3a6a2a', 0.34, 1.0), band(0.34, 1.02))
    water(cv, blob([(0.80, 0.42), (1.05, 0.40), (XR, 0.44), (1.20, 0.50), (0.90, 0.50)]), '#5a8ab8', '#3a6a98', 0.40, 0.50, n=4, a=0.3)
    up = [(0.50, 0.56), (0.62, 0.50), (0.42, 0.44), (0.56, 0.39), (0.50, 0.34)]      # switchbacks up to the pass
    S(cv, curve(up, 0.018), '#b8b4a8', bv=0.004, gl=0.2, sh=0.3)
    rng = cv.rng
    for k in range(26):
        x = XL + (XR - XL) * rng.random()
        b = 0.40 + 0.40 * rng.random()
        if b > 0.54 and abs(x - 0.50) < 0.08 + 0.95 * (b - 0.56):
            continue
        larch(cv, x, b, 0.08 + 0.25 * (b - 0.4), col='#6a9a3a')
    road = poly([(0.47, 0.56), (0.53, 0.56), (0.96, 1.02), (0.06, 1.02)])            # the paved road coming straight at us
    S(cv, road, vgrad('#a8a498', '#8a8678', 0.56, 1.0), bv=0.006, gl=0.2, sh=0.3)
    rows = []
    for j in range(18):
        t = (j / 17.0) ** 1.6
        y = 0.56 + 0.46 * t
        hw = 0.03 + 0.42 * t
        rows.append(((0.50 - hw, y), (0.50 + hw, y)))
        for q in range(-3, 4):
            x = 0.50 + hw * (q + 0.5 * (j % 2)) / 3.5
            rows.append(((x, y), (x, y + 0.004 + 0.03 * t)))
    cv.over('#5a5650', lines(rows, 0.0025) * road * 0.7)
    cv.over('#6a665a', union(line([(0.47, 0.56), (0.06, 1.02)], 0.008), line([(0.53, 0.56), (0.96, 1.02)], 0.008)) * 0.8)   # kerbs
    cx, b = 0.56, 0.74                                                            # an ox cart
    cow(cv, cx - 0.10, b, 0.09, d=-1, body='#c8b8a0', patch='#c8b8a0', horns='#e8dcc0')
    S(cv, rect(cx - 0.02, b - 0.09, cx + 0.12, b - 0.045), '#7a5030', bv=0.004, gl=0.3, sh=0.3)
    S(cv, ring(cx + 0.05, b - 0.025, 0.026, 0.026, 0.006), '#4a3020', bv=0.003, sh=0.2)
    for (x, bb, s) in ((0.38, 0.88, 0.16), (0.44, 0.90, 0.16), (0.50, 0.92, 0.16)):  # soldiers marching up
        P = figure(cv, x, bb, s, d=1, pose='shoulder', coat='#a8322a', legs=SKINS[2], skin=SKINS[2], hat='helmet', hatc='#a89a7a', weapon_=None)
        spear_(cv, P, s, d=1, up=2.2)
    S(cv, union(rect(0.02, 0.72, 0.12, 0.98), ell(0.07, 0.72, 0.05, 0.022)), hgrad('#e0dccc', '#7a766a', 0.02, 0.12), bv=0.01, gl=0.4, sh=0.35, ol=0.55)   # the milestone
    cv.over('#8a8678', lines([((0.035, 0.78 + 0.03 * k), (0.105, 0.78 + 0.03 * k)) for k in range(3)], 0.002) * 0.5)


@wonder('medieval', 'coast', tod='day', horizon=0.40, water='#3a7a9a', people='none', clouds=0.3)
def hz_brattahlid(cv):
    if ICON:
        cv.fill(vgrad('#8ab8e0', '#d8e8f0', 0.0, 0.5))
        water(cv, band(0.46, 0.62), '#3a7a9a', '#2a5a7a', 0.46, 0.62, n=4, a=0.3)
        cv.over(vgrad('#7ab84a', '#4a8a2a', 0.56, 1.0), poly([(XL, 0.62), (0.50, 0.56), (XR, 0.60), (XR, 1.02), (XL, 1.02)]))
        turf_house(cv, 0.36, 0.86, 0.48, 0.26)
        turf_church(cv, 0.74, 0.84, 0.22, 0.30)
        return
    K.mountains(cv, 0.40, '#7a8088', n=5, height=0.22)
    cv.over('#f4f8fc', poly([(XL, 0.20), (0.10, 0.17), (0.40, 0.19), (0.80, 0.16), (XR, 0.19), (XR, 0.24), (XL, 0.25)]) * 0.9)   # the ice cap
    for (x, y, w) in ((0.20, 0.46, 0.05), (0.62, 0.44, 0.03), (0.90, 0.48, 0.06)):
        S(cv, union(blobm(x, y, w, w * 0.3, cv.rng, 0.3, 7), poly([(x - w * 0.5, y), (x - w * 0.1, y - w * 0.6), (x + w * 0.3, y - w * 0.2), (x + w * 0.6, y)])), '#f2f8fc', bv=0.006, gl=0.5, sh=0.35)
    slope = poly([(XL, 0.58), (0.30, 0.54), (0.70, 0.56), (XR, 0.52), (XR, 1.02), (XL, 1.02)])
    cv.over(vgrad('#8ac85a', '#4a8a2a', 0.52, 1.0), slope)
    tex(cv, slope, 0.2, 40)
    cv.over('#d8c8a0', blur(curve([(XL, 0.585), (0.30, 0.545), (0.70, 0.565), (XR, 0.525)], 0.014), 0.004) * 0.8)
    norse_ship(cv, 0.06, 0.57, 0.24, d=1, sail='#c8422a', mast=True, beached=True)
    turf_house(cv, 0.46, 0.78, 0.52, 0.22)
    turf_church(cv, 0.94, 0.76, 0.22, 0.24)
    for (x, b, s, c) in ((0.10, 0.88, 0.10, '#8a5a34'), (0.22, 0.92, 0.11, '#3a2a22'), (0.80, 0.94, 0.10, '#a8744a')):
        cow(cv, x, b, s, d=1, body=c, patch='#e8dcc8', horns='#e8dcc0', graze=True)
    for (x, b) in ((0.62, 0.92), (0.68, 0.95), (0.72, 0.90), (1.04, 0.92)):
        S(cv, union(ell(x, b - 0.03, 0.03, 0.02), ell(x + 0.028, b - 0.035, 0.010, 0.008), lines([((x - 0.015, b - 0.02), (x - 0.015, b)), ((x + 0.015, b - 0.02), (x + 0.015, b))], 0.004)),
          '#f2ece0', bv=0.006, gl=0.2, sh=0.3, ol=0.5)


@wonder('medieval', 'coast', tod='day', horizon=0.40, water='#5a7a8a', people='none', clouds=0.5)
def hz_lanse_aux_meadows(cv):
    if ICON:
        cv.fill(vgrad('#a8b8c8', '#d8e0e8', 0.0, 0.5))
        water(cv, band(0.40, 0.66), '#5a7a8a', '#3a5a6a', 0.40, 0.66, n=4, a=0.3)
        norse_ship(cv, 0.62, 0.58, 0.48, d=-1, sail='#c8422a', mast=True)
        cv.over(vgrad('#8ab85a', '#5a8a3a', 0.66, 1.0), poly([(XL, 0.70), (0.50, 0.64), (XR, 0.68), (XR, 1.02), (XL, 1.02)]))
        turf_house(cv, 0.32, 0.94, 0.48, 0.24, door=True)
        return
    for x in np.linspace(XL, XR, 26):
        K.tree(cv, x, 0.42, 0.10 + 0.05 * abs(math.sin(x * 13)), kind='pine', leaf='#1e3a2a')
    meadow = poly([(XL, 0.42), (XR, 0.42), (XR, 0.58), (0.60, 0.62), (0.30, 0.66), (XL, 0.72)])
    cv.over(vgrad('#8ab85a', '#5a8a3a', 0.42, 0.72), meadow)
    tex(cv, meadow, 0.2, 40)
    for (x, b, w, h) in ((-0.08, 0.56, 0.30, 0.12), (0.30, 0.52, 0.24, 0.10), (0.56, 0.50, 0.18, 0.08)):
        turf_house(cv, x, b, w, h, turf='#7aa84a')
    smoke(cv, 0.76, 0.48, 0.05, n=5, col='#a8a8a8', a=0.6)
    S(cv, rect(0.72, 0.48, 0.80, 0.52), '#5a4a3a', bv=0.004, sh=0.3)
    cv.glow(ell(0.76, 0.49, 0.01, 0.006), '#ff8a2a', 0.02, 0.8)
    bay = poly([(XL, 0.74), (0.30, 0.68), (0.60, 0.64), (XR, 0.60), (XR, 1.02), (XL, 1.02)])
    water(cv, bay, '#6a8a9a', '#3a5a6a', 0.60, 1.0, n=12, a=0.3)
    beach = blob([(0.30, 0.70), (0.70, 0.64), (1.10, 0.62), (1.10, 0.82), (0.70, 0.86), (0.40, 0.80)])
    cv.over(vgrad('#c8b898', '#a89878', 0.62, 0.86), beach)
    norse_ship(cv, 0.76, 0.80, 0.48, d=-1, sail='#c8422a', mast=True, beached=True)
    for (x, b, p) in ((0.50, 0.84, 'work'), (1.02, 0.80, 'hold'), (0.94, 0.84, 'work')):
        figure(cv, x, b, 0.16, d=1 if x < 0.7 else -1, pose=p, coat=FURS[int(x * 10) % len(FURS)][0], legs='#4a4a5a', skin=SKINS[1], hat='hood', hatc='#5a4a3a')


@wonder('renaissance', 'snow', tod='arctic', horizon=0.50, ground='#e8eef2', people='none', clouds=0.0)
def hz_hunters_in_the_snow(cv):
    if ICON:
        cv.fill(vgrad('#a8b8b0', '#d8e0d8', 0.0, 0.6))
        cv.over('#8a9a94', band(0.40, 0.58) * 0.8)
        hill = poly([(XL, 0.62), (0.40, 0.56), (XR, 0.72), (XR, 1.02), (XL, 1.02)])
        cv.over(vgrad('#f4f6f8', '#c8d0d8', 0.56, 1.0), hill)
        for (x, b, s) in ((0.36, 0.82, 0.30), (0.52, 0.86, 0.30), (0.68, 0.90, 0.30)):
            P = figure(cv, x, b, s, d=-1, pose='shoulder', coat='#3a2a1e', legs='#2a2018', skin=SKINS[1], hat='hood', hatc='#2a2018')
        for (x, b) in ((0.24, 0.84), (0.82, 0.94)):
            dog(cv, x, b, 0.10, d=-1, col='#3a2e24')
        bare_tree(cv, 0.12, 0.72, 0.50, col='#2a221c', crows=1)
        return
    K.mountains(cv, 0.44, '#c8d0c8', n=6, height=0.26)
    vale = band(0.42, 1.02)
    cv.over(vgrad('#e8ece8', '#c8d0c8', 0.42, 0.8), vale)
    for (cx, cy, rx, ry) in ((0.62, 0.62, 0.20, 0.05), (0.92, 0.70, 0.16, 0.04), (0.40, 0.72, 0.14, 0.035), (1.14, 0.60, 0.10, 0.03)):   # frozen ponds
        S(cv, ell(cx, cy, rx, ry), vgrad('#a8c0b8', '#7a948c', cy - ry, cy + ry), bv=0.004, gl=0.5, sh=0.2)
        for k in range(8):
            x = cx + rx * 0.8 * (cv.rng.random() - 0.5) * 2 * 0.9
            y = cy + ry * 0.6 * (cv.rng.random() - 0.5) * 2
            figure(cv, x, y + 0.012, 0.035, d=1 if k % 2 else -1, pose='stand', coat=['#2a2420', '#8a2a2a', '#3a3a4a'][k % 3], legs='#1a1612', skin=SKINS[1], hat='hair')
    for (x, b, w, h) in ((0.30, 0.60, 0.08, 0.05), (0.50, 0.56, 0.07, 0.05), (0.80, 0.58, 0.09, 0.06), (1.00, 0.62, 0.08, 0.05), (0.20, 0.66, 0.07, 0.05)):
        house(cv, x, b, w, h, wall='#a8988a', roof='gable', roofc='#f2f4f4', windows=None)
    church(cv, 0.70, 0.54, 0.12, wall='#9a8a7a', roof='#f2f4f4')
    S(cv, ring(0.12, 0.70, 0.04, 0.04, 0.008), '#4a3a2a', bv=0.004, sh=0.2)        # the frozen mill wheel
    cv.over('#e8f4f8', lines([((0.10 + 0.01 * k, 0.70), (0.10 + 0.01 * k, 0.76)) for k in range(5)], 0.004) * 0.8)
    hill = poly([(XL, 0.56), (0.10, 0.58), (0.50, 0.76), (0.80, 0.92), (XR, 0.98), (XR, 1.02), (XL, 1.02)])
    S(cv, hill, vgrad('#f8fafa', '#d0d8dc', 0.56, 1.0), bv=0.01, gl=0.4, sh=0.3)
    for (x, b, h) in ((-0.10, 0.62, 0.42), (0.10, 0.66, 0.36), (0.32, 0.76, 0.34), (0.52, 0.84, 0.30)):
        bare_tree(cv, x, b, h, col='#2a221c', crows=1 if x > 0 else 0)
    for (x, y) in ((0.70, 0.30), (0.40, 0.24)):
        cv.over('#111111', union(ell(x, y, 0.012, 0.005), poly([(x - 0.02, y - 0.006), (x, y), (x + 0.02, y - 0.006), (x, y + 0.003)])))
    for (x, b, s) in ((0.08, 0.66, 0.20), (-0.02, 0.62, 0.18), (0.18, 0.70, 0.20)):
        P = figure(cv, x, b, s, d=-1, pose='shoulder', coat='#3a2a1e', legs='#2a2018', skin=SKINS[1], hat='hood', hatc='#2a2018')
        spear_(cv, P, s, d=-1, up=1.8)
    for (x, b) in ((0.26, 0.72), (0.30, 0.74), (0.04, 0.68), (-0.12, 0.62)):
        dog(cv, x, b, 0.07, d=-1, col='#3a2e24')


@wonder('renaissance', 'night', tod='dusk', horizon=0.50, ground='#d8e0ec', people='none', clouds=0.1)
def hz_ice_palace(cv):
    rn = np.random.default_rng(1740)
    R, win = b3_ice_front(30.0 if ICON else 56.0)
    P, win2 = b3_ice_porch(30.0 if ICON else 60.0)
    iw, aw = b3_ice_wall(R, None, win + [(0, 2.5, 3.0, 0.7)])
    ip, ap = b3_ice_wall(P, None, win2)
    cam = B3Cam((-8.5, 2.4, -15.0), yaw=24.0, f=0.80, cx=0.315, cy=0.615) if not ICON else B3Cam((-5.0, 2.4, -14.0), yaw=17.0, f=0.86, cx=0.46, cy=0.755)
    # ------------------------------------------------------------------------------- a clear frosty night
    hz = cam.cy
    sky = b3_ramp(np.clip(YN / hz, 0, 1), (0, '#040b26'), (0.45, '#0c2454'), (0.80, '#235088'), (1.0, '#5a8fb8'))
    wisp = np.clip(b3_tx(XN * 0.35 + 0.1, YN * 1.1, 1.7, 21) - 0.35, 0, 1) * b3_sm(0.02, 0.25, YN)
    cv._own()[:] = np.clip(sky + C('#5a86b4') * (0.20 * wisp)[..., None], 0, 1)
    if not ICON:
        st = np.zeros((H, W), np.float32)
        for i in range(420):
            x, y = int(rn.integers(2, W - 2)), int((rn.random() ** 1.3) * 0.58 * U)
            st[y, x] += rn.random() ** 9 * 10 + 0.45
        st = KS.L2.gauss(st, 0.75) * 3.0 + KS.L2.gauss(st * (st > 5), 2.4) * 5
        cv.add('#dfeaff', np.clip(st, 0, 1.2) * (1 - 0.8 * np.clip(wisp, 0, 1)) * b3_sm(0.60, 0.40, YN))
        mx, my, mr = -0.165, 0.105, 0.030
        for r, a in ((0.30, 0.16), (0.13, 0.22), (0.06, 0.25)):
            cv.add('#a8c8f4', np.exp(-((XN - mx) ** 2 + (YN - my) ** 2) / r ** 2) * a)
        cv.over('#f6f4e4', ell(mx, my, mr))
        cv.over('#d2d6d8', blur(union(ell(mx - 0.008, my - 0.006, 0.009, 0.007), ell(mx + 0.010, my + 0.008, 0.008, 0.006), ell(mx - 0.004, my + 0.014, 0.006)), 0.003) * 0.7)

    # ------------------------------------------------------------------------------- the town behind: the Admiralty with its gilded needle, low houses, lights
    if not ICON:
        far = '#1c3a66'
        x = 0.60
        while x < XR + 0.05:
            w = rn.uniform(0.05, 0.10)
            h = rn.uniform(0.035, 0.062)
            b3_fill(cv, [(x, hz + 0.01), (x, hz - h), (x + 0.02, hz - h - 0.018), (x + w - 0.02, hz - h - 0.018), (x + w, hz - h), (x + w, hz + 0.01)], mix(far, '#3f6f9c', 0.35 * rn.random()))
            b3_ln(cv, [(x, hz - h), (x + 0.02, hz - h - 0.018), (x + w - 0.02, hz - h - 0.018), (x + w, hz - h)], 0.004, '#a8c8e4', 0.75)
            for u in np.arange(x + 0.010, x + w - 0.008, 0.0125):
                if rn.random() < 0.45:
                    b3_fill(cv, [(u, hz - 0.55 * h), (u + 0.0042, hz - 0.55 * h), (u + 0.0042, hz - 0.30 * h), (u, hz - 0.30 * h)], '#ffc460', 0.9)
            x += w
        sx = 0.795
        b3_fill(cv, [(sx - 0.030, hz), (sx - 0.030, hz - 0.095), (sx + 0.030, hz - 0.095), (sx + 0.030, hz)], '#24477a')
        b3_fill(cv, [(sx - 0.019, hz - 0.095), (sx - 0.019, hz - 0.135), (sx + 0.019, hz - 0.135), (sx + 0.019, hz - 0.095)], '#2c5286')
        b3_fill(cv, [(sx - 0.016, hz - 0.135), (sx - 0.010, hz - 0.160), (sx, hz - 0.165), (sx + 0.010, hz - 0.160), (sx + 0.016, hz - 0.135)], '#d6a84a')
        b3_fill(cv, [(sx - 0.0065, hz - 0.160), (sx, hz - 0.330), (sx + 0.0065, hz - 0.160)], lambda X, Y: b3_ramp((X - sx) / 0.0065 * 0.5 + 0.5, (0, '#fff0b0'), (0.5, '#e0a83c'), (1, '#8a5a24')))
        b3_ln(cv, [(sx - 0.011, hz - 0.338), (sx + 0.011, hz - 0.341)], 0.004, '#ffe9a0')
        for u in (-0.012, 0.004):
            b3_fill(cv, [(sx + u, hz - 0.125), (sx + u + 0.007, hz - 0.125), (sx + u + 0.007, hz - 0.108), (sx + u, hz - 0.108)], '#ffc460')
        cv.over('#86aac8', np.exp(-((YN - hz) / 0.016) ** 2) * 0.55)

    # ------------------------------------------------------------------------------- snow, the light of the windows on it
    ex, ez = b3_ground(cam, 0.985, 0.905) if not ICON else b3_ground(cam, 0.80, 0.93)
    LAMPS = [(x, 0.0, 0.85) for x, _, _, _ in win] + [(0.0, -2.0, 2.4)]

    def snow(X, Y, Z, D_):
        f = 1 / (1 + (D_ / 26.0) ** 2)
        r = 0.9 * b3_tx(X * 0.035, Z * 0.060, 1.8, 71) + 0.5 * b3_tx(X * 0.16, Z * 0.25, 1.3, 72) * f
        c = b3_ramp(0.44 + 0.12 * r + 0.05 * b3_tx(X * 0.5, Z * 0.8, 1.1, 73) * f, (0, '#24508e'), (0.5, '#6f9ccf'), (1.0, '#cfe2f6'))
        w = np.zeros_like(X)
        for (x, z, s) in LAMPS:
            t = np.maximum(z - Z, 0)
            w += s * np.exp(-((X - x) / (0.70 + 0.16 * t)) ** 2) / (1 + (t / 5.0) ** 2) * (Z < z)
        w += 0.55 / (1 + ((X - ex + 1.5) ** 2 + (Z - ez) ** 2) / 9.0) * (1 if not ICON else 0.5)
        w = np.clip(0.62 * w * (0.92 + 0.22 * r), 0, 1.25)
        tr = 0.0
        for g in (-0.55, 0.55):                                                                                 # sledge tracks that lead to the door
            u = X + 0.02 * (Z + 2) ** 2 * 0.35 - g
            tr = tr + np.exp(-(u / 0.085) ** 2) * (Z < -5.4)
        ft = np.exp(-(((X * 1.7) % 1 - 0.5) ** 2 + ((Z * 1.25 + 0.5 * np.floor(X * 1.7)) % 1 - 0.5) ** 2) / 0.022) * (b3_hash(np.floor(X * 1.7), np.floor(Z * 1.25 + 0.5 * np.floor(X * 1.7)), 5) < 0.42) * (np.abs(X + 0.007 * (Z + 2) ** 2) < 7.5) * f
        c = c * (1 - 0.34 * np.clip(tr, 0, 1) - 0.30 * ft)[..., None]
        return np.clip(c * (1 - 0.35 * np.clip(w, 0, 1))[..., None] + b3_ramp(np.clip(w / 1.4, 0, 1), (0, '#000000'), (0.30, '#7a4018'), (0.65, '#d88a38'), (1.0, '#ffd48a')) * (0.95 - 0.25 * ft - 0.2 * np.clip(tr, 0, 1))[..., None], 0, 1)
    cam.paint(cv, [(-300, 0, -14.6), (300, 0, -14.6), (300, 0, 400), (-300, 0, 400)], snow)

    # ------------------------------------------------------------------------------- the palace
    px = lambda A, x, y: ((x - A.x0) * A.k, (A.h - y) * A.k)
    setp = lambda A, im, a, z, x0, x1, y1: b3_set(cv, im, a, [px(A, x0, 0), px(A, x1, 0), px(A, x1, y1), px(A, x0, y1)], cam.pp([(x0, 0, z), (x1, 0, z), (x1, y1, z), (x0, y1, z)]))
    cam.paint(cv, [(-9.2, 6.05, 0), (9.2, 6.05, 0), (9.2, 6.05, 4.6), (-9.2, 6.05, 4.6)], '#1d5a78')
    setp(R, iw, aw, 0.0, -9.6, 9.6, 9.9)
    for (x, y, r, s) in win + [(0, 3, 2, 1)]:                                                                  # the glow of the candles
        (gx, gy), k = cam.p((x, y, 0)), cam.s((x, y, 0))
        cv.add('#ff9a3a', np.exp(-((XN - gx) ** 2 + (YN - gy) ** 2) / (2.1 * k) ** 2) * 0.16 * s)
    zp = -2.1
    cam.paint(cv, [(-2.75, 0, zp), (-2.75, 0, 0), (-2.75, 5.9, 0), (-2.75, 5.9, zp)], lambda X, Y, Z, D_: b3_ice_side(Z, Y, 0.75 * np.exp(-((Z + 1.05) / 0.62) ** 2 - ((Y - 2.6) / 1.7) ** 2)))
    cam.paint(cv, [(-2.95, 5.72, zp), (-2.95, 5.72, 0), (-2.95, 5.98, 0), (-2.95, 5.98, zp)], '#c8f2f6')
    cam.paint(cv, [(-2.95, 5.98, zp), (-2.95, 5.98, 0), (0, 7.70, 0), (0, 7.70, zp)], '#2f86a0')
    setp(P, ip, ap, zp, -3.0, 3.0, 11.2)
    (gx, gy), k = cam.p((0, 3.0, zp)), cam.s((0, 3, zp))
    cv.add('#ffb050', np.exp(-((XN - gx) ** 2 + (YN - gy) ** 2) / (2.4 * k) ** 2) * 0.30)

    warm = np.zeros((H, W), np.float32)
    for (x, z, s) in LAMPS:
        (gx, gy), k = cam.p((x, 1.6, z)), cam.s((x, 1.6, z))
        warm += 0.42 * s * np.exp(-((XN - gx) ** 2 + (YN - gy) ** 2) / (3.0 * k) ** 2)
    warm = np.clip(warm, 0, 0.75)

    # ------------------------------------------------------------------------------- the balustrade before it, vases, two dolphins with burning naphtha
    zb = -5.4
    B = B3Relief(-14.0, 11.0, 2.4, 22.0 if ICON else 44.0)
    for x0, x1, po in ((-13.8, -2.3, (-13.6, -10.8, -8.0, -5.2, -2.5)), (2.3, 10.8, (2.5, 5.2, 7.9, 10.6))):
        b3_baluster_row(B, x0, x1, 0.0, 1.15, 0.0, po)
        for x in po:
            B.shaft(x, 1.22, 1.45, 0.08, 0.1)
            B.bump(x, 1.70, 0.27, 0.30, 0.30)
            for a in np.arange(0.2, 3.1, 0.48):
                B.bump(x + 0.25 * math.cos(a), 1.98 + 0.25 * math.sin(a), 0.12, 0.12, 0.14)
    ib, ab = b3_ice_wall(B, None, [(0, 0.8, 7.0, 0.30)], bl=(1.4, 0.6), seed=5)
    if not ICON:
        setp(B, ib, ab, zb, -14.0, 11.0, 2.4)
    for g in ((-1, 1) if not ICON else ()):
        (dx, dy), k = cam.p((g * 3.6, 0.0, zb - 0.7)), cam.s((g * 3.6, 0, zb - 0.7))
        t = lambda u, v: (dx - g * u * k, dy - v * k)
        b3_icy(cv, union(KP.tube([t(-0.95, 1.55), t(-0.80, 1.05), t(-0.35, 0.62), t(0.25, 0.60), t(0.62, 0.95)], [0.10 * k, 0.24 * k, 0.46 * k, 0.60 * k, 0.40 * k]), KP.tube([t(-1.35, 1.72), t(-0.95, 1.52), t(-0.62, 1.85)], [0.08 * k, 0.24 * k, 0.08 * k]),
                         rect(dx - 0.75 * k, dy - 0.32 * k, dx + 0.75 * k, dy)), 0.16 * k, 31 + g, warm, 0.95, 0.05, 0.3, 1.8)
        fx, fy = t(0.78, 1.16)
        b3_jet(cv, [(fx, fy), (fx - g * 0.16 * k, fy - 0.40 * k), (fx - g * 0.42 * k, fy - 0.78 * k)], [0.10 * k, 0.17 * k, 0.12 * k], 5 + g)

    # ------------------------------------------------------------------------------- the people of the town on the snow
    if not ICON:
        folk = []
        cols = ('#b03a40', '#3f66b4', '#c08a4c', '#d6c4a2', '#4f8460', '#94508c', '#cc6630', '#64749a')
        hats = ('hood', 'cap', 'cap', 'hood', 'cap', 'veil')
        hc = ('#a07850', '#5a4030', '#c0a07a', '#7a5a40', '#4a3a34', '#d8504a')
        tries = 0
        while len(folk) < 42 and tries < 5000:
            tries += 1
            x, y = rn.uniform(-0.24, 0.72), rn.uniform(0.735, 0.90)
            X, Z = b3_ground(cam, x, y)
            if Z > zb - 1.4 or abs(X + 0.007 * (Z + 2) ** 2) < 1.75 or (0.60 < x and y > 0.80) or (0.38 < x and y > 0.865) or any((X - a) ** 2 + (Z - c) ** 2 < 0.62 for a, c, _ in folk):
                continue
            folk.append((X, Z, int(rn.integers(0, 9999))))
        folk.sort(key=lambda f: -cam.d((f[0], 0, f[1])))
        for X, Z, k_ in folk:
            p, k = cam.p((X, 0, Z)), cam.s((X, 0, Z))
            d = np.array((X, Z - zp))
            d = d / np.hypot(*d)
            e = cam.p((X + 2.6 * d[0], 0, max(Z + 2.6 * d[1], -14.2)))
            b3_ln(cv, [p, ((p[0] + e[0]) / 2, (p[1] + e[1]) / 2), e], [0.42 * k, 0.55 * k, 0.50 * k], '#1c3a70', 0.48)
            h = (1.62 + 0.2 * b3_hash(k_, 1, 1)) * k * (0.62 if k_ % 7 == 0 else 1)
            sd = 1 if x > 0.5 else -1
            b3_rimmed(cv, p[0], p[1], h, lambda: b3_mini(cv, p[0], p[1], h, cols[k_ % 8], ('#d8a078', '#c88a62')[k_ % 2], hats[k_ % 6], hc[k_ % 5 + (k_ % 6 == 5) * (5 - k_ % 5)], k_ % 4 != 0, True, (0, 0, 1, 3, 0, 2)[(k_ // 7) % 6], 1 if k_ % 2 else -1, 1 if p[0] < 0.45 else -1, 0.62, (0.82, 0.90, 1.16)),
                      '#ffbe6a', 0.040, (float(np.clip(cam.p((0, 1, zp))[0] - p[0], -0.3, 0.3)) * 3, -0.75), 0.95)

    # ------------------------------------------------------------------------------- the ice trees, the elephant and its jet of fire
    if not ICON:
        b3_icetree(cv, 0.615, 0.795, 0.20, 5, warm)
        b3_icetree(cv, -0.055, 0.845, 0.34, 9, warm)
        wf = np.clip(warm + 1.05 * np.exp(-((XN - 0.60) ** 2 + (YN - 0.40) ** 2) / 0.21 ** 2), 0, 1)
        s = 0.335
        x, b = 1.005, 0.880
        cam_ = [(x - 0.66 * s, b - 0.02), (x + 0.86 * s, b - 0.02), (x + 0.90 * s, b + 0.030), (x - 0.70 * s, b + 0.030)]
        cv.over('#1c3a70', blur(poly([(x - 0.70 * s, b + 0.08), (x + 1.0 * s, b + 0.08), (x + 1.35 * s, b + 0.125), (x - 0.35 * s, b + 0.125)]), 0.010) * 0.55)
        b3_icy(cv, poly([(x - 0.70 * s, b + 0.028), (x + 0.92 * s, b + 0.028), (x + 0.92 * s, b + 0.105), (x - 0.70 * s, b + 0.105)]), 0.012, 41, wf, 0.97, -0.03, 0.2, 1.5)
        b3_icy(cv, poly(cam_), 0.010, 42, wf, 0.97, 0.16, 0.2, 1.5)
        for u in np.arange(-0.55, 0.92, 0.245):
            b3_ln(cv, [(x + u * s, b + 0.032), (x + u * s, b + 0.103)], 0.0028, '#dffcff', 0.75)
        b3_fur(cv, KP.tube([(x - 0.76 * s, b + 0.108), (x, b + 0.112), (x + 0.98 * s, b + 0.108)], [0.016] * 3), '#c4d8f0', 0.005, (-0.7, -0.6), '#ffd8a0', 0.5)
        tip = b3_ice_elephant(cv, x, b, s, wf)
        b3_jet(cv, [tip, (tip[0] - 0.022, tip[1] - 0.10), (tip[0] - 0.070, tip[1] - 0.215), (tip[0] - 0.155, tip[1] - 0.300), (tip[0] - 0.260, tip[1] - 0.315), (tip[0] - 0.345, tip[1] - 0.250)], [0.012, 0.022, 0.034, 0.046, 0.050, 0.040], 2)
        for i in range(26):                                                                                     # burning drops
            t = rn.random()
            x_, y_ = tip[0] - 0.05 - 0.32 * t + rn.uniform(-0.02, 0.02), tip[1] - 0.27 + 0.32 * rn.random() ** 1.4
            glowdot(cv, x_, y_, rn.uniform(0.0022, 0.0045), '#ffb040', 0.9)
        # a small dog barks at the giant
        dg = lambda u, v: (0.700 + u * 0.085, 0.925 - v * 0.085)
        cv.over('#16305e', blur(ell(0.690, 0.928, 0.055, 0.010), 0.006) * 0.6)
        D_ = union(KP.curve_m([dg(-0.40, 0.02), dg(-0.46, 0.30), dg(-0.28, 0.58), dg(0.02, 0.78), dg(0.20, 0.74), dg(0.24, 0.50), dg(0.18, 0.30), dg(0.20, 0.02), dg(0.08, 0.02), dg(0.04, 0.26), dg(-0.10, 0.12), dg(-0.06, 0.02)], 5),
                   KP.curve_m([dg(0.00, 0.72), dg(0.02, 1.00), dg(0.20, 1.10), dg(0.36, 1.06), dg(0.56, 1.10), dg(0.55, 1.00), dg(0.40, 0.94), dg(0.52, 0.86), dg(0.48, 0.80), dg(0.28, 0.78), dg(0.14, 0.66)], 5),
                   poly([dg(0.06, 1.02), dg(0.03, 1.24), dg(0.20, 1.10)]), KP.tube([dg(-0.38, 0.10), dg(-0.62, 0.20), dg(-0.70, 0.46), dg(-0.56, 0.60)], [0.010, 0.012, 0.010, 0.004]))
        b3_fur(cv, D_, '#8a5a34', 0.0032, (0.5, -0.8), rim=0.9)
        cv.over('#120c0a', union(ell(*dg(0.565, 1.085), 0.0035), ell(*dg(0.265, 1.01), 0.0028)))

    # ------------------------------------------------------------------------------- the crowd in furs before us
        F = (0.75, -0.45)
        b3_furman(cv, 0.335, 0.905, 0.031, '#8a2f40', '#2a2020', 1, 'back', kind='tricorn', fire=(0.35, -0.9), collar='#6a4c36', seed=11)
        b3_furman(cv, 0.225, 0.870, 0.035, '#a86c42', '#c23a36', 1, 'side', '#e0a680', 'shawl', F, seed=4)
        b3_furman(cv, -0.150, 0.862, 0.037, '#3a5c98', '#a8323e', 1, 'side', '#d89a72', 'cap', F, collar='#b08a5e', seed=6)
        # a father with his child on the shoulders: "Look there!"
        fx, fy, r = 0.060, 0.850, 0.041
        b3_furman(cv, fx, fy, r, '#6e4c34', '#8a6444', 1, 'back', '#d89a72', 'fur', F, collar='#3a281e', seed=8, wide=1.05)
        q = lambda u, v: (fx + u * r, fy + v * r)
        for g in (-1, 1):
            S(cv, KP.tube([q(g * 0.62, -1.75), q(g * 1.15, -0.60), q(g * 0.98, 0.85)], [0.62 * r, 0.56 * r, 0.46 * r]), '#3a3a5a', bv=0.18 * r, gl=0.15, sh=0.25)
            S(cv, ell(*q(g * 0.98, 1.05), 0.36 * r, 0.30 * r), '#5a3a26', bv=0.1 * r, gl=0.3, sh=0.2)
        bd = KP.curve_m([q(-0.95, -1.40), q(-0.98, -2.30), q(-0.70, -3.10), q(0.0, -3.30), q(0.70, -3.10), q(0.98, -2.30), q(0.95, -1.40), q(0.0, -1.20)], 5)
        S(cv, bd, '#b8302c', bv=0.4 * r, gl=0.15, sh=0.25)
        KP.folds(cv, bd, [[q(0.0, -3.0), q(0.05, -2.2), q(0.0, -1.3)], [q(-0.5, -2.6), q(-0.55, -2.0), q(-0.5, -1.4)]], 0.16 * r, 0.4)
        e = np.clip(bd - shift(bd, -0.13 * r, 0.09 * r), 0, 1)
        cv.over('#ffb85e', blur(e, 0.05 * r) * bd * 0.85)
        S(cv, KP.tube([q(0.55, -2.80), q(1.70, -3.05), q(2.85, -3.55)], [0.62 * r, 0.52 * r, 0.42 * r]), '#c83a32', bv=0.18 * r, gl=0.2, sh=0.25)
        b3_fur(cv, KP.tube([q(2.72, -3.32), q(2.92, -3.76)], [0.36 * r, 0.36 * r]), '#e8dcc8', 0.10 * r, F, rim=0.5)
        S(cv, union(ell(*q(3.25, -3.72), 0.36 * r, 0.28 * r), KP.tube([q(3.25, -3.74), q(3.85, -3.98)], [0.24 * r, 0.16 * r])), '#e0b030', bv=0.1 * r, gl=0.2, sh=0.2)
        S(cv, KP.tube([q(-0.55, -2.75), q(-0.85, -2.05), q(-0.40, -1.55)], [0.56 * r, 0.48 * r, 0.40 * r]), '#a82a28', bv=0.18 * r, gl=0.15, sh=0.2)
        KP.head(cv, *q(0.12, -4.10), 0.80 * r / 0.082, 1, '#eab48e')
        cv.over('#ffc070', np.clip(ell(*q(0.50, -4.0), 0.42 * r, 0.60 * r) - ell(*q(0.22, -3.96), 0.50 * r, 0.70 * r), 0, 1) * 0.5)
        b3_fur(cv, KP.tube([q(-0.62, -3.28), q(0.0, -3.12), q(0.62, -3.28)], [0.42 * r] * 3), '#e8dcc8', 0.10 * r, F, rim=0.55)
        b3_fur(cv, KP.curve_m([q(-0.80, -4.05), q(-0.86, -4.75), q(-0.40, -5.25), q(0.35, -5.30), q(0.95, -4.80), q(0.92, -4.42), q(0.20, -4.46), q(-0.28, -4.10), q(-0.42, -3.60), q(-0.78, -3.65)], 5), '#8a6a4a', 0.12 * r, F, seed=9)
        cv.over('#dfe9f6', blur(union(ell(*q(1.75, -3.95), 0.32 * r, 0.20 * r), ell(*q(2.20, -4.12), 0.42 * r, 0.28 * r)), 0.18 * r) * 0.45)
        # frost glitters in the air
        for i in range(90):
            x, y = rn.uniform(XL, XR), rn.uniform(0.15, 0.98)
            cv.over('#f2fbff', ell(x, y, rn.uniform(0.0010, 0.0024)) * rn.uniform(0.35, 0.95))


@wonder('atomic', 'snow', tod='dusk', horizon=0.50, ground='#e8eef4', people='none', clouds=0.0, sun=(0.84, 0.49, 0.04, '#ffb060'))
def hz_summit_station(cv):
    if ICON:
        cv.fill(vgrad('#2a4a7a', '#f0b070', 0.0, 0.60))
        cv.over(vgrad('#f4f6fa', '#c8d4e4', 0.60, 1.0), band(0.60, 1.02))
        geodome(cv, 0.56, 0.84, 0.30)
        flag_line(cv, [(0.06 + 0.07 * k, 0.70 + 0.05 * k) for k in range(4)], 0.22)
        return
    cv.over(vgrad('#2a4a7a', '#f0b070', 0.0, 0.50), band(-1, 0.50))
    sheet = band(0.50, 1.02)
    cv.over(vgrad('#f8d8b8', '#c8d4e4', 0.50, 1.0), sheet)
    cv.over('#ffffff', lines([((XL, y), (XR, y)) for y in np.arange(0.54, 1.0, 0.05)], 0.002) * 0.4)
    S(cv, poly([(0.92, 0.56), (0.97, 0.42), (1.02, 0.56)]), hgrad('#f0e8d8', '#9a8a70', 0.92, 1.02), bv=0.006, gl=0.4, sh=0.3)   # the drilling tent, far off
    S(cv, rect(0.70, 0.52, 0.80, 0.56), '#c83a2a', bv=0.004, gl=0.4, sh=0.3)
    geodome(cv, 0.30, 0.74, 0.26)                                                 # the station's dome
    flag_line(cv, [(1.18 - 0.11 * k, 0.98 - 0.06 * k) for k in range(8)], 0.20)    # a flag line marking the way across the ice
    ice_core(cv, 0.60, 0.94, 0.86, 0.035)
    for (x, c) in ((0.64, '#c83a2a'), (0.90, '#2a5a8a')):
        figure(cv, x, 0.92, 0.18, d=1, pose='carry', coat=c, legs='#2a2a3a', skin=SKINS[1], hat='hood', hatc='#2a2a2a')


@wonder('industrial', 'country', tod='day', horizon=0.42, ground='#8ab05a', people='none', clouds=0.3, national=True)
def hz_hohenheim_academy(cv):
    if ICON:
        cv.fill(vgrad('#8ab8e0', '#d8e8f0', 0.0, 0.5))
        baroque_front(cv, 0.58, 0.56, 0.74, 0.22)
        cv.over(vgrad('#8ab05a', '#5a8a30', 0.56, 1.0), band(0.56, 1.02))
        cv.over('#6a5a2a', lines([((XL, y), (XR, y + 0.02)) for y in np.arange(0.62, 1.0, 0.06)], 0.012) * 0.5)
        S(cv, union(line([(0.30, 0.90), (0.62, 0.78)], 0.03), poly([(0.26, 0.90), (0.36, 0.86), (0.32, 0.96)]), line([(0.58, 0.79), (0.70, 0.70)], 0.02)), '#4a4a50', bv=0.01, gl=0.6, sh=0.3, ol=0.6)
        return
    baroque_front(cv, 0.50, 0.46, 1.30, 0.16)
    for x in (XL + 0.03, XR - 0.03):
        K.tree(cv, x, 0.48, 0.18, kind='round', leaf='#4a8a3a')
    fields = band(0.46, 1.02)
    cv.over('#7aa84a', fields)
    plots = [(-0.20, 0.10, '#d8c060'), (0.12, 0.40, '#5a9a3a'), (0.42, 0.72, '#c8a850'), (0.74, 1.20, '#4a8a2a')]
    for (x0, x1, c) in plots:
        p = poly([(0.50 + (x0 - 0.50) * 0.55, 0.50), (0.50 + (x1 - 0.50) * 0.55, 0.50), (0.50 + (x1 - 0.50) * 1.6, 0.80), (0.50 + (x0 - 0.50) * 1.6, 0.80)])
        cv.over(c, p)
        cv.over(darken(c, 0.25), lines([((0.50 + (x0 - 0.50) * (0.55 + 1.05 * t), 0.50 + 0.30 * t), (0.50 + (x1 - 0.50) * (0.55 + 1.05 * t), 0.50 + 0.30 * t)) for t in np.linspace(0.05, 0.95, 8)], 0.003) * p * 0.6)
    cv.over('#c8b080', band(0.80, 1.02))
    S(cv, union(line([(0.62, 0.94), (0.82, 0.86)], 0.012), poly([(0.58, 0.95), (0.66, 0.92), (0.64, 0.98)]), line([(0.80, 0.87), (0.88, 0.80)], 0.008), line([(0.80, 0.87), (0.90, 0.84)], 0.008)),
      '#4a4a50', bv=0.004, gl=0.6, sh=0.3, ol=0.5)
    for (x, s, d_, c, p) in ((0.10, 0.20, 1, '#5a3a2a', 'offer'), (0.20, 0.18, -1, '#2a3a5a', 'stand'), (0.30, 0.19, -1, '#4a4a3a', 'stand'), (0.94, 0.19, -1, '#5a3a2a', 'point'),
                             (1.04, 0.18, -1, '#3a3a4a', 'stand')):
        figure(cv, x, 0.97, s, d=d_, pose=p, coat=c, legs='#d8ccb0' if c == '#5a3a2a' else '#3a3a3a', skin=SKINS[1], hat='top' if p != 'stand' else 'hair', hatc='#1a1a1e')
    cv.over('#c8a040', ells([(0.135 + 0.008 * k, 0.835, 0.003, 0.003) for k in range(3)]))


@wonder('industrial', 'mountain', tod='day', horizon=0.40, ground='#8a8a84', people='none', clouds=0.2, national=True)
def hz_glacier_survey(cv):
    if ICON:
        cv.fill(vgrad('#8ab8e0', '#d8e8f0', 0.0, 0.5))
        glacier_tongue(cv, 0.20, 1.00, -0.04, 0.56, 0.60, n=6)
        for (pts, c) in (([(XL, 0.62), (XL, 0.10), (0.20, 0.18), (0.32, 0.62)], '#6a6a72'), ([(XR, 0.62), (XR, 0.08), (0.94, 0.14), (0.86, 0.62)], '#5a5a64')):
            S(cv, poly(pts), vgrad(lighten(c, 0.1), darken(c, 0.25), 0.0, 0.62), bv=0.015, gl=0.2, sh=0.35)
            KS.rock_face(cv, poly(pts), int(10 * pts[2][0]) + 20, ribs=1.2)
        ice = band(0.60, 1.02)
        cv.over(vgrad('#c8d4dc', '#8a9aa4', 0.60, 1.0), ice)
        cv.over('#6a7a84', lines([((XL, 0.70 + 0.08 * k), (XR, 0.68 + 0.08 * k)) for k in range(4)], 0.003) * 0.4)
        x0, top, bot = 0.60, 0.16, 0.92                                           # a striped measuring stake drilled into the ice
        st = rect(x0 - 0.035, top, x0 + 0.035, bot)
        S(cv, st, '#f4f2ec', bv=0.01, gl=0.5, sh=0.3, ol=0.6)
        cv.over('#c8281e', union(*[rect(x0 - 0.035, top + k * 0.10, x0 + 0.035, top + k * 0.10 + 0.05) for k in range(8)]) * st)
        cv.over('#ffffff', ring(x0, bot, 0.06, 0.015, 0.004) * 0.7)
        return
    K.mountains(cv, 0.40, '#9aa0aa', n=5, height=0.32)
    far_ = cv.img.copy()                                                          # the peaks beyond, kept to stand behind the snow saddle
    vale = poly([(XL, 0.50), (0.30, 0.46), (0.80, 0.46), (XR, 0.50), (XR, 1.02), (XL, 1.02)])
    cv.over(vgrad('#8a8a84', '#5a5a56', 0.46, 1.0), vale)
    glacier_tongue(cv, 0.20, 0.96, -0.08, 0.57, 0.58, n=8)
    sad = np.interp(XN, [0.16, 0.28, 0.38, 0.47, 0.56, 0.65, 0.74, 0.84, 0.96], [0.285, 0.215, 0.172, 0.146, 0.134, 0.143, 0.165, 0.205, 0.270]).astype(np.float32)
    k_ = np.clip((sad - YN) / 0.003, 0, 1)[..., None]
    cv.img = np.asarray(cv.img * (1 - k_) + far_ * k_, np.float32)
    cv.over('#ffffff', np.exp(-((YN - sad - 0.012) / 0.014) ** 2) * (YN > sad - 0.002) * band(-1, 0.30) * 0.75)       # wind-blown snow on the saddle
    for (pts, c, q) in (([(XL, 0.17), (-0.14, 0.13), (-0.04, 0.045), (0.05, 0.075), (0.13, 0.035), (0.22, 0.095), (0.31, 0.125), (0.375, 0.200), (0.395, 0.300), (0.330, 0.410), (0.250, 0.535), (XL, 0.57)], '#8a8a92', 3),
                        ([(XR, 0.15), (1.13, 0.085), (1.05, 0.10), (0.98, 0.015), (0.91, 0.060), (0.84, 0.130), (0.775, 0.205), (0.755, 0.300), (0.830, 0.410), (0.905, 0.535), (XR, 0.57)], '#787882', 8)):   # the valley walls
        wl = poly(KS.crest(pts, q, rough=0.13, b=len(pts) - 2))
        cv.mul(blur(wl, 0.018), 0.30)                                             # their shadow on the ice
        KS.rock_wall(cv, wl, c, q, size=0.105, tall=1.25, strata=0.55)
        KS.rock_face(cv, wl, q + 20, a=0.95, snow=0.155, ribs=1.15)
    cv.over('#b4b0a6', blob([(0.28, 0.58), (0.44, 0.575), (0.58, 0.585), (0.74, 0.575), (0.88, 0.58), (0.76, 0.655), (0.42, 0.665)]) * 0.6)   # bare rock the ice has left
    rocks(cv, scatter(cv, cv.rng, XL, XR, 0.56, 1.0, 40, 0.015, 0.04), '#9a9a94')
    st_ = KP.tube([(0.58, 0.562), (0.555, 0.600), (0.600, 0.650), (0.690, 0.700), (0.86, 0.765), (1.10, 0.835), (1.42, 0.92)], [0.010, 0.014, 0.020, 0.026, 0.034, 0.050, 0.075])      # the milky melt stream
    cv.over(vgrad('#9cc4d8', '#6e9db8', 0.56, 0.86), st_ * 0.95)
    cv.over('#eaf6fa', st_ * np.clip(noise(cv.rng, 46, 2) - 0.56, 0, 1) * 3.0)
    for (x, b, h) in ((0.505, 0.605, 0.040), (0.450, 0.640, 0.046), (0.390, 0.680, 0.052), (0.325, 0.725, 0.060)):   # where the ice reached in earlier years
        stake(cv, x, b, h)
    theodolite(cv, 0.78, 0.92, 0.22)
    figure(cv, 0.90, 0.95, 0.30, d=-1, pose='point', coat='#4a3a2a', legs='#3a3a3a', skin=SKINS[1], hat='top', hatc='#1a1a1e')
    figure(cv, 0.06, 0.95, 0.28, d=1, pose='hold', coat='#5a4a3a', legs='#3a3a3a', skin=SKINS[1], hat='bowler', hatc='#2a2420')
    thin(cv, lines([((0.16, 0.80), (0.12, 0.96)), ((0.16, 0.80), (0.20, 0.96)), ((0.16, 0.80), (0.17, 0.96))], 0.006), '#4a3020')   # camera on its tripod
    S(cv, rect(0.12, 0.72, 0.22, 0.80), '#3a2a1e', bv=0.006, gl=0.4, sh=0.3)
    S(cv, ell(0.22, 0.76, 0.015, 0.02), '#2a2a2a', bv=0.004, gl=0.6, sh=0.2)
    cv.over('#1a1a1a', rect(0.08, 0.72, 0.12, 0.78))


@building('classical', 'country')
def hz_northern_vineyard(cv):
    cv.fill(vgrad('#8a929c', '#c8ccd0', 0.0, 0.45))
    cv.over('#a8aeb4', blobm(0.40, 0.18, 0.30, 0.08, cv.rng, 0.3, 8) * 0.8)
    hill = poly([(XL, 0.46), (0.40, 0.34), (XR, 0.42), (XR, 1.02), (XL, 1.02)])
    cv.over(vgrad('#9ac06a', '#5a8a3a', 0.34, 1.0), hill)
    for k in range(5):                                                            # staked hedgerows of vines running up the slope
        xb = -0.10 + 0.30 * k
        xt = 0.34 + 0.08 * k
        row = []
        for j in range(16):
            t = j / 15.0
            x = xb + (xt - xb) * t
            y = 1.00 - 0.60 * t
            s = 0.12 * (1 - 0.8 * t)
            if j % 3 == 0:
                thin(cv, line([(x, y), (x, y - s * 1.3)], max(0.003, s * 0.10)), '#4a3020')
            row.append((x, y - s * 0.85, s * 0.50, s * 0.38))
        S(cv, ells(row), '#3a7a2a', bv=0.01, gl=0.3, sh=0.35, ol=0.5)
        cv.over('#2a5a1e', ells([(e[0] + e[2] * 0.3, e[1] + e[3] * 0.3, e[2] * 0.3, e[3] * 0.3) for e in row[::2]]) * 0.5)
    for (x, y, r) in ((0.24, 0.90, 0.030), (0.56, 0.88, 0.030), (0.86, 0.90, 0.028)):
        S(cv, ells([(x + r * 0.9 * (j % 2) - r * 0.45, y + r * 0.9 * (j // 2), r * 0.6, r * 0.6) for j in range(5)]), '#5a2a6a', bv=0.006, gl=0.7, sh=0.35, ol=0.5)


@building('medieval', 'city')
def hz_frost_fair(cv):
    cv.fill(vgrad('#8a8c90', '#c8c8c4', 0.0, 0.5))
    arch_bridge(cv, -0.02, 1.02, 0.18, 0.46, 5, col='#7a7470')
    cv.over(vgrad('#f4f8fa', '#c8d4dc', 0.46, 1.0), band(0.46, 1.02))
    booth(cv, 0.28, 0.80, 0.30, 0.32, c1='#c83a2a')
    booth(cv, 0.72, 0.74, 0.24, 0.26, c1='#c83a2a')
    figure(cv, 0.58, 0.98, 0.26, d=1, pose='walk', coat='#2a2a3a', legs='#1a1a22', skin=SKINS[1], hat='hood', hatc='#2a2a3a')
    smoke(cv, 0.76, 0.46, 0.04, n=3, col='#8a8a8a', a=0.6)


@event('desert', 'industrial', tod='dusk', horizon=0.62, ground='#d8b080', clouds=0.1)
def hz_ya_cattle_to_camels(cv):
    cliff = poly([(XL, 0.08), (0.20, 0.06), (0.60, 0.10), (0.90, 0.08), (XR, 0.12), (XR, 0.74), (XL, 0.76)])
    S(cv, cliff, vgrad('#d8945a', '#9a5a30', 0.06, 0.76), bv=0.02, gl=0.15, sh=0.35, ol=0.4)
    tex(cv, cliff, 0.35, 25)
    cv.over('#7a4422', line([(0.50, 0.14), (0.52, 0.70)], 0.004) * cliff * 0.5)    # a crack between the older and the newer paintings
    red, pale = '#8a2a1a', '#f0d8b0'
    for (x, y, s) in ((0.16, 0.30, 0.20), (0.24, 0.54, 0.18)):                     # first: big spotted cattle
        glyph_animal(cv, 'cow', x, y, s, red)
        cv.over(pale, ells([(x - s * 0.15, y + s * 0.05, s * 0.10, s * 0.07), (x + s * 0.18, y + s * 0.12, s * 0.08, s * 0.06)]) * 0.9)
    for (x, y, s) in ((0.66, 0.30, 0.17), (0.86, 0.34, 0.15), (0.74, 0.56, 0.17)):    # then: a line of camels
        P = lambda u, v: (x + u * s, y + v * s)
        m = union(ell(*P(0.0, 0.0), s * 0.34, s * 0.12), ell(*P(-0.02, -0.12), s * 0.16, s * 0.12), curve([P(0.28, -0.02), P(0.48, 0.00), P(0.56, -0.30)], s * 0.07),
                  ell(*P(0.60, -0.32), s * 0.09, s * 0.05), lines([(P(u, 0.08), P(u, 0.55)) for u in (-0.24, -0.14, 0.16, 0.26)], s * 0.045))
        cv.over('#5a2a1a', m * 0.88)
    sand = blob([(XL, 0.76), (0.40, 0.72), (0.72, 0.70), (XR, 0.70), (XR, 1.02), (XL, 1.02)])
    cv.over(vgrad('#e8c898', '#b89060', 0.70, 1.0), sand)
    figure(cv, 0.62, 0.95, 0.30, d=-1, pose='walk', coat='#e8e0cc', robe='#ddd2b8', skin=SKINS[3], hat='keffiyeh', hatc='#e8e0cc')
    thin(cv, line([(0.54, 0.96), (0.56, 0.72)], 0.006), '#5a3a20')
    for (x, b, c) in ((0.30, 0.94, '#e8e0d0'), (0.40, 0.92, '#4a3a30'), (0.20, 0.96, '#c8b8a0'), (0.86, 0.94, '#4a3a30')):
        goat(cv, x, b, 0.08, d=-1, col=c)


@event('mountain', 'information', tod='day', horizon=0.30, ground='#8a8a84', clouds=0.2)
def hz_ya_stairs_to_the_ice(cv):
    K.mountains(cv, 0.30, '#9aa0aa', n=4, height=0.18)
    wall = poly([(XL, 0.18), (0.30, 0.22), (0.56, 0.40), (0.62, 0.70), (0.54, 1.02), (XL, 1.02)])
    S(cv, wall, hgrad('#8a8a88', '#5a5a5a', XL, 0.62), bv=0.015, gl=0.3, sh=0.35, ol=0.4)
    cv.over('#a8a8a4', lines([((XL + 0.1 * k, 0.20 + 0.03 * k), (0.10 + 0.1 * k, 0.30 + 0.06 * k)) for k in range(8)], 0.003) * wall * 0.5)   # ice-polished slabs
    cv.over('#4a4a4a', lines([((XL, 0.30 + 0.1 * k), (0.60, 0.42 + 0.1 * k)) for k in range(6)], 0.002) * wall * 0.4)
    gl = blob([(0.58, 0.92), (0.62, 0.74), (0.74, 0.70), (0.96, 0.66), (XR, 0.64), (XR, 1.02), (0.56, 1.02)])   # the shrunken glacier far below
    S(cv, gl, vgrad('#b8c8d0', '#7a8a94', 0.64, 1.0), bv=0.012, gl=0.3, sh=0.35)
    cv.over('#5a5650', lines([((0.62 + 0.06 * k, 0.70 + 0.015 * (k % 3)), (0.70 + 0.06 * k, 0.72 + 0.015 * (k % 3))) for k in range(8)], 0.004) * gl * 0.6)   # dirt
    cv.over('#6a7a84', lines([((0.64, 0.80 + 0.04 * k), (XR, 0.78 + 0.04 * k)) for k in range(5)], 0.002) * gl * 0.5)
    D(cv, union(rect(0.72, 0.84, 0.82, 0.96), ell(0.77, 0.84, 0.05, 0.04)), '#2a6aa8', depth=-1)   # the cave mouth cut into the ice
    cv.add('#8ad0ff', blur(ell(0.77, 0.88, 0.03, 0.05), 0.02) * 0.4)
    for (y, c) in ((0.26, '#e8c83a'), (0.38, '#e8c83a'), (0.52, '#e8c83a'), (0.66, '#e8c83a')):   # painted marks: where the ice once reached
        x = 0.30 + (y - 0.22) * 0.55
        cv.over(c, rect(x - 0.05, y, x + 0.03, y + 0.012) * wall)
        cv.over('#2a2a2a', rect(x - 0.05, y + 0.014, x - 0.03, y + 0.022) * wall * 0.8)
    pts = [(0.02, 0.16), (0.30, 0.30), (0.10, 0.44), (0.40, 0.58), (0.18, 0.72), (0.48, 0.86), (0.60, 0.92)]   # the steel staircase zig-zagging down
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        S(cv, line([(x0, y0), (x1, y1)], 0.014), '#a8acb0', bv=0.004, gl=0.7, sh=0.3, ol=0.5)
        thin(cv, line([(x0, y0 - 0.025), (x1, y1 - 0.025)], 0.003), '#5a5e62')
        n = int(abs(x1 - x0) / 0.025)
        cv.over('#4a4e52', lines([((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t), (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t - 0.025)) for t in np.linspace(0, 1, n)], 0.0015) * 0.8)
    for (x, y, s, d_, c) in ((0.22, 0.25, 0.08, 1, '#c83a2a'), (0.16, 0.39, 0.09, -1, '#2a5a9a'), (0.30, 0.52, 0.10, 1, '#e8b020'), (0.28, 0.645, 0.11, -1, '#3a7a3a'),
                             (0.40, 0.79, 0.12, 1, '#c83a2a')):
        figure(cv, x, y, s, d=d_, pose='walk', coat=c, legs='#2a2a3a', skin=SKINS[1], hat='cap' if d_ > 0 else 'hair', hatc='#2a2a3a')


def block_palace(cv, cx, base, w, h, glow_=0.3):
    """One simple palace of ice blocks: a long block hall, a raised centre with stepped top, a single glowing arch."""
    hall = rect(cx - w / 2, base - h * 0.55, cx + w / 2, base)
    mid = rect(cx - w * 0.20, base - h * 0.85, cx + w * 0.20, base)
    top = union(*[rect(cx - w * 0.20 + k * w * 0.08, base - h, cx - w * 0.20 + k * w * 0.08 + w * 0.05, base - h * 0.85) for k in range(5)])
    crn = union(*[rect(cx - w / 2 + k * w * 0.06, base - h * 0.63, cx - w / 2 + k * w * 0.06 + w * 0.035, base - h * 0.55) for k in range(17)])
    m = union(hall, mid, top, crn)
    ice_block_wall(cv, m, base - h, base, h * 0.08, glow_)
    cv.over('#4a7aa8', (m - shift(m, -0.004, -0.004)).clip(0, 1) * 0.5)
    arch = union(rect(cx - w * 0.09, base - h * 0.42, cx + w * 0.09, base), ell(cx, base - h * 0.42, w * 0.09, w * 0.09))
    cv.over('#ffcc70', arch)
    cv.add('#ffb040', blur(arch, 0.03) * 0.6)
    return m


def torch_post(cv, x, base, h):
    thin(cv, line([(x, base), (x, base - h)], max(0.004, h * 0.06)), '#4a3020')
    K.flame(cv, x, base - h, h * 0.35)
    cv.add('#ffa040', blur(ell(x, base - h - h * 0.1, h * 0.25, h * 0.25), h * 0.15) * 0.6)


def cog_ship(cv, x0, x1, wl, h, hull='#5a3a22'):
    """A broad merchant cog side-on: deep round hull with planking, a castle aft, one mast with its sail furled."""
    m = blob([(x0, wl - h), (x0 + (x1 - x0) * 0.1, wl - h * 0.1), (x0 + (x1 - x0) * 0.3, wl + h * 0.15), (x1 - (x1 - x0) * 0.25, wl + h * 0.15), (x1 - (x1 - x0) * 0.05, wl - h * 0.2), (x1, wl - h * 1.05)])
    m = union(m, rect(x0 + (x1 - x0) * 0.04, wl - h, x1 - (x1 - x0) * 0.02, wl - h * 0.4))
    S(cv, m, vgrad(lighten(hull, 0.15), darken(hull, 0.3), wl - h, wl + h * 0.15), bv=0.01, gl=0.35, sh=0.35, ol=0.55)
    cv.over(darken(hull, 0.45), lines([((x0, wl - h * (0.8 - 0.18 * k)), (x1, wl - h * (0.85 - 0.18 * k))) for k in range(5)], 0.002) * m * 0.7)
    castle = rect(x1 - (x1 - x0) * 0.26, wl - h * 1.55, x1, wl - h * 0.95)
    S(cv, castle, vgrad(lighten(hull, 0.2), darken(hull, 0.15), wl - h * 1.55, wl - h), bv=0.006, gl=0.3, sh=0.3, ol=0.5)
    cv.over(darken(hull, 0.4), lines([((x1 - (x1 - x0) * 0.26 + k * 0.02, wl - h * 1.55), (x1 - (x1 - x0) * 0.26 + k * 0.02, wl - h * 1.3)) for k in range(int((x1 - x0) * 0.26 / 0.02))], 0.002) * castle * 0.7)
    mx = (x0 + x1) / 2
    S(cv, line([(mx, wl - h), (mx, wl - h * 4.2)], 0.008), '#4a3020', bv=0.003, sh=0.2)
    S(cv, line([(mx - (x1 - x0) * 0.25, wl - h * 3.7), (mx + (x1 - x0) * 0.25, wl - h * 3.7)], 0.006), '#4a3020', bv=0.003, sh=0.2)
    S(cv, curve([(mx - (x1 - x0) * 0.24, wl - h * 3.64), (mx, wl - h * 3.50), (mx + (x1 - x0) * 0.24, wl - h * 3.64)], 0.016), '#c8b890', bv=0.004, gl=0.3, sh=0.3)
    thin(cv, lines([((mx, wl - h * 4.1), (x0 + 0.01, wl - h)), ((mx, wl - h * 4.1), (x1 - 0.01, wl - h * 1.5))], 0.0015), '#2a2018')


def geodome(cv, cx, base, r, col='#d8dce4'):
    m = ell(cx, base, r, r * 0.85) * band(-9, base)
    S(cv, m, hgrad(lighten(col, 0.08), darken(col, 0.25), cx - r, cx + r), bv=r * 0.08, gl=0.6, sh=0.35, ol=0.55)
    ls = [((cx - r, base - r * 0.85 * t), (cx + r, base - r * 0.85 * t)) for t in (0.3, 0.6, 0.85)]
    for k in range(-4, 5):
        ls.append(((cx + r * k / 4.5, base), (cx + r * k / 9.0, base - r * 0.85)))
    cv.over(darken(col, 0.35), lines(ls, max(0.0015, r * 0.015)) * m * 0.6)
    S(cv, rect(cx - r * 1.05, base, cx + r * 1.05, base + r * 0.12), '#5a5e66', bv=r * 0.03, sh=0.3)


def flag_line(cv, pts, h, col='#c83a2a'):
    for (x, b) in pts:
        s = h * (0.4 + 0.6 * b)
        thin(cv, line([(x, b), (x, b - s)], max(0.0015, s * 0.04)), '#2a2a2a')
        cv.over(col, poly([(x, b - s), (x + s * 0.35, b - s * 0.88), (x, b - s * 0.76)]))


if __name__ == '__main__':
    run(__name__, ICONS, 'r13_ya', procs=4)
