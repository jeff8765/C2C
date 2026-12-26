"""Round 17 "Mosaic" - batch FL (Classical): 18 ordinary-building buttons, 6 World Wonders + 1 National Wonder (icon 64 +
splash 720 x 480 from ONE scene each), of content/r17/staging/FL/_work/art_FL.tsv. Painter r17-art2, 2026-12-19.

    python icons_r17_fl.py [ids] --procs 3                                                         -> out/r17_fl/icon
    $env:PAINT_MODE='splash'; python icons_r17_fl.py [ids] --procs 3; Remove-Item Env:PAINT_MODE   -> out/r17_fl/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import lightpool, bez3                                     # noqa: F401
from icons_r11_wm import figure, blobm, tex, smoke, palm_tree, spread_tree       # noqa: F401
from icons_r12_ke import water, rocks                                            # noqa: F401
from icons_r11_rm import doric_temple                                            # noqa: F401
import kit_people as KP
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


def b3_mosaic(n=1000, R=6.0):
    """the pebble mosaic in plan, -R .. R metres both ways: a flower with tendrils in a ring of waves, palmettes in the corners"""
    g = np.zeros((n, n, 3), np.uint8)
    k = n / (2 * R)
    c8 = lambda c: tuple(int(round(255 * float(t))) for t in C(c))
    P = lambda q: np.round((np.array(q, np.float64) + R) * k * 16).astype(np.int32)
    fl = lambda q, c: b3_cv2.fillPoly(g, [P(q)], c8(c), b3_cv2.LINE_AA, 4)
    ci = lambda x, y, r, c: b3_cv2.circle(g, tuple(int(v) for v in P([(x, y)])[0]), int(r * k * 16), c8(c), -1, b3_cv2.LINE_AA, 4)
    sq = lambda r, c: fl([(-r, -r), (r, -r), (r, r), (-r, r)], c)
    po = lambda r, a: (r * math.cos(a), r * math.sin(a))

    def ln(q, w0, w1, c):
        q = np.array(q, float)
        d = np.gradient(q, axis=0)
        d /= np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-9)[:, None]
        w = np.linspace(w0, w1, len(q))[:, None] / 2
        o = np.stack([-d[:, 1], d[:, 0]], 1) * w
        fl(np.concatenate([q + o, (q - o)[::-1]]), c)

    white, dark, red, ochre, grey = '#f6ecd4', '#2f2e3a', '#b8452c', '#e2a93a', '#8fa3a0'
    sq(6.0, white)
    sq(5.80, dark)
    sq(5.62, white)
    for q in range(4):                                                # running waves along the four sides
        ca, sa = math.cos(q * math.pi / 2), math.sin(q * math.pi / 2)
        for i in range(12):
            t = np.linspace(0, 1, 9)
            x = -5.1 + 0.85 * i
            w = [(x + 0.85 * u, 5.50 - 0.46 * u ** 0.55) for u in t] + [(x + 0.62, 5.07), (x + 0.52, 5.22), (x + 0.70, 5.34), (x + 0.85, 5.50)]
            fl([(a * ca - b * sa, a * sa + b * ca) for a, b in w], dark)
    sq(4.92, dark)
    sq(4.80, '#a94f36')
    for sx in (-1, 1):                                                # palmettes in the corners
        for sy in (-1, 1):
            cx, cy, a0 = sx * 4.55, sy * 4.55, math.atan2(-sy, -sx)
            for j in range(-3, 4):
                a = a0 + 0.24 * j
                L = 1.25 - 0.10 * abs(j)
                ln([(cx + L * t * math.cos(a), cy + L * t * math.sin(a)) for t in np.linspace(0.18, 1, 6)], 0.06, 0.20, white)
            ci(cx, cy, 0.26, ochre)
    ci(0, 0, 4.72, white)
    ci(0, 0, 4.55, dark)
    for i in range(30):                                               # the ring of waves
        a0, da = 2 * math.pi * i / 30, 2 * math.pi / 30
        w = [po(3.98 + 0.44 * u ** 0.55, a0 + da * u) for u in np.linspace(0, 1, 9)] + [po(4.40, a0 + 0.62 * da), po(4.24, a0 + 0.55 * da), po(4.12, a0 + 0.76 * da), po(3.98, a0 + da)]
        fl(w, white)
    ci(0, 0, 3.98, white)
    ci(0, 0, 3.80, '#33323f')
    for i in range(8):                                                # eight tendrils that roll up round a blossom
        a0, s_ = math.pi / 4 * i, 1 if i % 2 else -1
        cx, cy = po(2.72, a0 + 0.10 * s_)
        T_ = np.linspace(0, 1, 60)
        b0 = a0 + math.pi + s_ * 0.9
        rr = 0.92 * (1 - 0.72 * T_)
        sp = [(cx + r * math.cos(b0 + s_ * 2 * math.pi * 1.55 * t), cy + r * math.sin(b0 + s_ * 2 * math.pi * 1.55 * t)) for r, t in zip(rr, T_)]
        ln([po(1.15, a0 - s_ * 0.18), po(1.45, a0 - s_ * 0.22)] + sp[:3], 0.12, 0.13, white)
        ln(sp, 0.13, 0.05, white)
        for j in (6, 14, 22):                                         # leaves on the tendril
            x, y = sp[j]
            a = math.atan2(y - cy, x - cx)
            fl([(x, y), (x + 0.30 * math.cos(a + 0.35), y + 0.30 * math.sin(a + 0.35)), (x + 0.46 * math.cos(a + s_ * 0.6), y + 0.46 * math.sin(a + s_ * 0.6)), (x + 0.24 * math.cos(a - 0.4), y + 0.24 * math.sin(a - 0.4))], grey)
        for j in range(6):
            a = j * math.pi / 3 + a0
            ci(cx + 0.17 * math.cos(a), cy + 0.17 * math.sin(a), 0.105, red if i % 2 else ochre)
        ci(cx, cy, 0.09, white)
    for m_, r0, r1, wd, c in ((16, 0.5, 1.42, 0.26, white), (8, 0.35, 1.16, 0.40, red), (8, 0.2, 0.84, 0.32, ochre), (8, 0.1, 0.52, 0.22, white)):
        for i in range(m_):                                           # the great flower
            a = 2 * math.pi * (i + 0.5 * (r1 < 1.2)) / m_
            pt = []
            for t in np.linspace(0, 1, 9):
                r = r0 + (r1 - r0) * t
                pt.append((r, wd * math.sin(math.pi * min(1.0, 0.18 + 0.80 * t)) ** 0.7 * 0.62))
            q = [(r * math.cos(a) - w * math.sin(a), r * math.sin(a) + w * math.cos(a)) for r, w in pt] + [(r * math.cos(a) + w * math.sin(a), r * math.sin(a) - w * math.cos(a)) for r, w in pt[::-1]]
            fl(q, dark)
            q = [(r * math.cos(a) - 0.80 * w * math.sin(a), r * math.sin(a) + 0.80 * w * math.cos(a)) for r, w in pt] + [(r * math.cos(a) + 0.80 * w * math.sin(a), r * math.sin(a) - 0.80 * w * math.cos(a)) for r, w in pt[::-1]]
            fl(q, c)
    ci(0, 0, 0.20, ochre)
    return b3_cv2.GaussianBlur(g.astype(np.float32) / 255, (5, 5), 1.1)


def b3_doric(cv, cam, x, z, y0, h, r, sun, l, lit='#fff1d2', shade='#7d7ba2', bounce='#ffcf9a', bn=(0, 0, 1), col='#f4ead4'):
    """a Doric column of the height h and the lower radius r at (x, z); l = how much sun reaches it; bounce = light thrown back from the side bn"""
    (px, yb), (_, yt), s = cam.p((x, y0, z)), cam.p((x, y0 + h, z)), cam.s((x, y0, z))
    hs = h * 0.905                                                    # the shaft
    ys = yb + (yt - yb) * 0.905
    w0, w1 = r * s, 0.78 * r * s
    q = b3_pm([(px - w0, yb)] + [(px - (w0 + (w1 - w0) * t ** 1.35), yb + (ys - yb) * t) for t in np.linspace(0, 1, 8)] + [(px + (w0 + (w1 - w0) * t ** 1.35), yb + (ys - yb) * t) for t in np.linspace(1, 0, 8)])
    if q is None:
        return
    w, m = q
    e = np.array([cam.e[0] - x, 0, cam.e[2] - z])
    e /= np.linalg.norm(e)
    rt = np.array([-e[2], 0, e[0]])
    if rt @ cam.r < 0:
        rt = -rt
    T_ = np.clip((YN[w] - yb) / (ys - yb), 0, 1)
    u = np.clip((XN[w] - px) / (w0 + (w1 - w0) * T_ ** 1.35), -0.999, 0.999)
    th = np.arcsin(u)
    fl = np.sin(20 * th) * np.clip(w0 * U / 9.0, 0, 1) * (0 if ICON else 1)                # flutes, as far as there is room for them
    n = lambda a: [np.cos(a) * e[i] + np.sin(a) * rt[i] for i in (0, 2)]
    nx, nz = n(th + 0.34 * fl)
    lam = np.clip(nx * sun[0] + nz * sun[2], 0, 1) * 1.15 * l
    c = b3_lit(col, lam, lit, shade)
    bo = np.clip(nx * bn[0] + nz * bn[2], 0, 1) * (1 - 0.6 * np.clip(lam, 0, 1)) * (0.35 + 0.65 * (1 - T_))
    c = c + C(bounce) * bo[..., None] * 0.20
    c = c * (1 - 0.10 * np.abs(fl) ** 2)[..., None] * (1 - 0.35 * b3_sm(0.93, 1.0, T_))[..., None]
    b3_put(cv, w, c, m)
    ca, ce = b3_lit(col, 0.95 * l, lit, shade), b3_lit(col, 0.55 * l, lit, shade)
    ye = yb + (yt - yb) * 0.955
    b3_fill(cv, [(px - w1, ys), (px - w1 * 1.24, ys + 0.45 * (ye - ys)), (px - w1 * 1.46, ye), (px + w1 * 1.46, ye), (px + w1 * 1.24, ys + 0.45 * (ye - ys)), (px + w1, ys)],
            lambda X, Y: b3_lerp(ca, ce * 0.72, np.clip((X - px) / (2.6 * w1) + 0.5, 0, 1)))
    a = 1.16 * r
    cam.box(cv, (x - a, x + a), (y0 + h * 0.955, y0 + h), (z - a, z + a), col, sun, lit, shade, l)


def b3_robed(cv, x, b, s, robe, wrap=None, skin='#d8a47c', hairc='#3a2618', back=False, arm='down', wreath=None, look=0.0, side=1, lit=1.0, mood=1, trim=None, beard=False):
    """a standing person in chiton and himation, from the front or from behind; arm: down, cup, up, out, jug, lyre"""
    q = lambda u, v: (x + side * u * s, b - v * s)
    f = lambda c: C(c) * (0.62 + 0.38 * lit) * (np.float32([0.86, 0.90, 1.08]) if lit < 0.6 else 1.0)
    hr = 0.082 * s
    ow = 0.0024 + 0.010 * s
    G = lambda m, c, bv, sh=0.2, ol=0.5, gl=0.15: S(cv, m, c, bv=bv * s, gl=gl, sh=sh, ol=ol, ow=ow * 0.55)
    G(union(ell(*q(-0.055, 0.010), 0.045 * s, 0.018 * s), ell(*q(0.065, 0.006), 0.045 * s, 0.018 * s)), f('#7a4a2a'), 0.010)
    A = {'down': ([(-0.150, 0.735), (-0.195, 0.590), (-0.170, 0.450)], [(0.150, 0.735), (0.200, 0.590), (0.180, 0.450)]),
         'cup': ([(-0.150, 0.735), (-0.200, 0.600), (-0.120, 0.505)], [(0.150, 0.735), (0.260, 0.660), (0.285, 0.830)]),
         'up': ([(-0.150, 0.735), (-0.200, 0.590), (-0.175, 0.450)], [(0.150, 0.740), (0.250, 0.850), (0.260, 1.010)]),
         'out': ([(-0.150, 0.735), (-0.200, 0.590), (-0.150, 0.460)], [(0.150, 0.735), (0.260, 0.650), (0.400, 0.690)]),
         'jug': ([(-0.150, 0.735), (-0.215, 0.600), (-0.090, 0.560)], [(0.150, 0.735), (0.230, 0.600), (0.300, 0.620)]),
         'lyre': ([(-0.150, 0.735), (-0.220, 0.590), (-0.040, 0.580)], [(0.150, 0.735), (0.235, 0.620), (0.170, 0.700)])}[arm]
    arms = lambda k: (G(KP.tube([q(*p) for p in A[k]], [0.070 * s, 0.058 * s, 0.042 * s]), f(skin), 0.020), G(ell(*q(*A[k][2]), 0.030 * s, 0.032 * s), f(skin), 0.012, 0.1))
    if back:
        arms(1)
    body = KP.curve_m([q(0, 0.825), q(-0.075, 0.810), q(-0.150, 0.765), q(-0.168, 0.680), q(-0.140, 0.560), q(-0.150, 0.420), q(-0.180, 0.200), q(-0.200, 0.035), q(-0.100, 0.020), q(0.0, 0.028), q(0.100, 0.020),
                       q(0.200, 0.035), q(0.180, 0.200), q(0.150, 0.420), q(0.140, 0.560), q(0.168, 0.680), q(0.150, 0.765), q(0.075, 0.810)], 5)
    G(body, f(robe), 0.045, 0.3)
    KP.folds(cv, body, [[q(u * 0.55, 0.60), q(u * 0.8, 0.32), q(u, 0.04)] for u in (-0.14, -0.085, -0.02, 0.05, 0.115)], 0.020 * s, 0.40)
    if trim:
        cv.over(f(trim), body * band(b - 0.062 * s, b - 0.034 * s) * 0.9)
    if wrap is not None:                                             # the himation: over one shoulder, round the hips, its end hangs down
        wr = KP.curve_m([q(-0.165, 0.690), q(-0.145, 0.770), q(-0.070, 0.812), q(-0.015, 0.770), q(0.060, 0.600), q(0.165, 0.470), q(0.180, 0.330), q(0.120, 0.170), q(0.010, 0.120), q(-0.130, 0.150),
                         q(-0.190, 0.180), q(-0.170, 0.420), q(-0.180, 0.580)], 5)
        G(wr, f(wrap), 0.035, 0.28)
        KP.folds(cv, wr, [[q(-0.11, 0.77), q(-0.02, 0.56), q(0.13, 0.41)], [q(-0.14, 0.70), q(-0.06, 0.47), q(0.12, 0.31)], [q(-0.16, 0.58), q(-0.08, 0.36), q(0.07, 0.21)], [q(-0.165, 0.40), q(-0.10, 0.25), q(0.0, 0.15)]], 0.022 * s, 0.42)
    arms(0)
    if not back:
        arms(1)
    hx, hy = q(0.004, 0.905)
    G(KP.tube([(hx, hy + 0.5 * hr), (hx, hy + 1.35 * hr)], [0.80 * hr, 0.95 * hr]), f(darken(skin, 0.10)), 0.012, 0.0)
    hm, ears, bh = KP.back_head_m(hx, hy, hr)
    if back:
        G(union(hm, ears), f(skin), 0.020)
        G(bh, f(hairc), 0.018, 0.0)
    else:
        G(union(hm, ears), f(skin), 0.020)
        b3_face(cv, hx, hy, hr, f(skin), hairc, mood, look * side)
        if beard:
            G(KP.curve_m([(hx + a * hr, hy + c * hr) for a, c in ((-0.86, 0.10), (-0.62, 0.86), (0.0, 1.28), (0.62, 0.86), (0.86, 0.10), (0.52, 0.42), (0.0, 0.36), (-0.52, 0.42))], 4), f(hairc), 0.012, 0.0)
        G(KP.curve_m([(hx + a * hr, hy + c * hr) for a, c in ((-1.03, 0.12), (-1.03, -0.55), (-0.55, -1.08), (0, -1.22), (0.55, -1.08), (1.03, -0.55), (1.03, 0.12), (0.86, -0.26), (0.55, -0.52), (0, -0.60), (-0.55, -0.52), (-0.86, -0.26))], 4), f(hairc), 0.012, 0.0)
    if wreath:
        for i in range(9):
            t = -1.25 + 2.5 * i / 8
            lx, ly = hx + 1.04 * hr * math.sin(t), hy - 0.42 * hr - 0.16 * hr * math.cos(t) * (1 if not back else -1)
            cv.over(f(wreath), KP.tube([(lx, ly), (lx + 0.20 * hr * math.sin(t), ly - 0.42 * hr)], [0.26 * hr, 0.08 * hr]))
    hd = q(*A[1][2])
    if arm == 'cup':
        G(KP.curve_m([(hd[0] - 0.055 * s, hd[1] - 0.050 * s), (hd[0] + 0.055 * s, hd[1] - 0.050 * s), (hd[0] + 0.022 * s, hd[1] - 0.012 * s), (hd[0], hd[1] + 0.022 * s), (hd[0] - 0.022 * s, hd[1] - 0.012 * s)], 4), f('#f0c04a'), 0.010, 0.1, gl=0.9)
    elif arm == 'jug':
        G(union(ell(hd[0], hd[1] - 0.010 * s, 0.052 * s, 0.062 * s), KP.tube([(hd[0], hd[1] - 0.05 * s), (hd[0] + side * 0.012 * s, hd[1] - 0.105 * s)], [0.040 * s, 0.050 * s])), f('#a8522c'), 0.014, 0.1, gl=0.5)
    elif arm == 'lyre':
        lx, ly = q(0.115, 0.690)
        fr = union(KP.tube([(lx - 0.075 * s, ly + 0.05 * s), (lx - 0.100 * s, ly - 0.08 * s), (lx - 0.055 * s, ly - 0.20 * s)], [0.030 * s, 0.024 * s, 0.020 * s]),
                   KP.tube([(lx + 0.075 * s, ly + 0.05 * s), (lx + 0.100 * s, ly - 0.08 * s), (lx + 0.055 * s, ly - 0.20 * s)], [0.030 * s, 0.024 * s, 0.020 * s]), KP.tube([(lx - 0.095 * s, ly - 0.175 * s), (lx + 0.095 * s, ly - 0.175 * s)], [0.018 * s] * 2))
        for u in (-0.03, -0.01, 0.01, 0.03):
            cv.over('#fff6dc', line([(lx + u * s, ly + 0.04 * s), (lx + u * s, ly - 0.175 * s)], 0.0022) * 0.9)
        G(fr, f('#d8a040'), 0.008, 0.15, gl=0.8)
        G(ell(lx, ly + 0.055 * s, 0.085 * s, 0.060 * s), f('#8a4a22'), 0.018, 0.15, gl=0.5)
        G(ell(*q(-0.040, 0.580), 0.030 * s, 0.030 * s), f(skin), 0.012, 0.1)


def b3_cam_poly(cam, pts, y=0.0):
    """mask of a patch on the ground, points (x, z)"""
    return poly(cam.pp([(x, y, z) for x, z in pts]))


def b3_onlooker(cv, x, hy, hr, robe, wrap, hairc, lady):
    """a guest close to us, from behind, in the shade of the gallery with the evening light on the left edge"""
    q = lambda u, v: (x + u * hr, hy + v * hr)
    cu = lambda pts, n=6: KP.curve_m([q(*p) for p in pts], n)
    f = lambda c: C(c) * np.float32([0.60, 0.58, 0.74])
    skin = '#e2ae86'
    fs = lambda c: C(c) * np.float32([0.86, 0.76, 0.80])

    def rim(m, a=0.9, w=0.0045):
        cv.over('#ffd896', blur(np.clip(m - shift(m, w, 0.4 * w), 0, 1), 0.0010) * a)

    if not lady:                                                      # the raised arm with the golden cup
        arm_ = KP.tube([q(-1.55, 2.35), q(-3.05, 1.70), q(-3.30, -0.35)], [0.95 * hr, 0.72 * hr, 0.46 * hr])
        S(cv, arm_, fs(skin), bv=0.20 * hr, gl=0.2, sh=0.35)
        rim(arm_)
        cup = cu([(-4.15, -1.95), (-3.95, -1.25), (-3.55, -0.92), (-3.42, -0.55), (-3.72, -0.42), (-2.88, -0.42), (-3.18, -0.55), (-3.05, -0.92), (-2.65, -1.25), (-2.45, -1.95)], 4)
        for g in (-1, 1):
            S(cv, KP.tube([q(-3.30 + g * 0.62, -1.15), q(-3.30 + g * 1.28, -1.55), q(-3.30 + g * 1.22, -2.35), q(-3.30 + g * 0.82, -1.90)], [0.13 * hr] * 4), '#e8b040', bv=0.05 * hr, gl=0.9, sh=0.2)
        S(cv, cup, hgrad('#ffe9a0', '#a8661c', x - 4.0 * hr, x - 2.6 * hr), bv=0.16 * hr, gl=1.0, sh=0.3)
        cv.over('#6a1030', ell(*q(-3.30, -1.93), 0.80 * hr, 0.16 * hr))
        cv.over('#fff0b8', sub(ell(*q(-3.30, -1.93), 0.88 * hr, 0.20 * hr), ell(*q(-3.30, -1.93), 0.78 * hr, 0.14 * hr)))
        for k in range(4):                                            # the fingers round its stem
            S(cv, KP.tube([q(-3.62, -0.10 - 0.21 * k), q(-3.28, -0.16 - 0.21 * k), q(-2.98, -0.08 - 0.21 * k)], [0.22 * hr, 0.25 * hr, 0.21 * hr]), fs(lighten(skin, 0.1)), bv=0.07 * hr, gl=0.2, sh=0.15, ol=0.45)
    neck = KP.tube([q(0, 0.5), q(0, 1.75)], [1.02 * hr, 1.25 * hr])
    S(cv, neck, fs(darken(skin, 0.08)), bv=0.25 * hr, gl=0.15, sh=0.1)
    body = cu([(0, 1.42), (-0.62, 1.50), (-1.75, 1.86), (-2.18, 2.45), (-2.20, 3.60), (-2.05, 5.0), (-2.30, 8.0), (2.35, 8.0), (2.10, 5.0), (2.25, 3.60), (2.18, 2.45), (1.75, 1.86), (0.62, 1.50)])
    S(cv, body, f(robe), bv=0.55 * hr, gl=0.15, sh=0.45)
    KP.folds(cv, body, [[q(u * 0.55, 2.1), q(u * 0.85, 3.6), q(u, 6.5)] for u in (-1.7, -1.15, -0.55, 0.1, 0.75, 1.4)], 0.17 * hr, 0.42)
    if lady:                                                          # the shawl across her back
        wr = cu([(-2.24, 3.05), (-1.10, 3.30), (0.40, 3.02), (2.22, 2.60), (2.30, 4.1), (1.2, 4.75), (-0.8, 5.1), (-2.25, 4.9)])
        edge = [[q(-2.2, 3.35), q(-0.9, 3.65), q(0.6, 3.35), q(2.2, 2.95)], [q(-2.2, 3.85), q(-0.7, 4.20), q(0.8, 3.80), q(2.2, 3.35)], [q(-2.2, 4.40), q(-0.6, 4.70), q(0.9, 4.25), q(2.2, 3.75)]]
    else:                                                             # the himation over the right shoulder
        wr = cu([(-0.35, 1.50), (0.62, 1.48), (1.78, 1.86), (2.22, 2.5), (2.30, 4.2), (2.35, 8.0), (-2.30, 8.0), (-2.22, 4.35), (-1.55, 3.55), (-0.85, 2.55)])
        edge = [[q(0.10, 1.72), q(-0.35, 3.0), q(-2.0, 4.75)], [q(0.60, 1.72), q(0.25, 3.4), q(-1.9, 5.6)], [q(1.15, 1.85), q(0.90, 3.8), q(-1.2, 6.4)], [q(1.70, 2.15), q(1.55, 4.0), q(0.1, 6.8)]]
    S(cv, wr, f(wrap), bv=0.32 * hr, gl=0.15, sh=0.3)
    KP.folds(cv, wr, edge, 0.19 * hr, 0.46)
    if not lady:                                                      # its purple border
        b_ = KP.tube([q(-0.28, 1.56), q(-0.82, 2.55), q(-1.50, 3.52), q(-2.16, 4.34)], [0.26 * hr] * 4) * body
        cv.over(f('#8a1f7e'), b_ * 0.95)
        cv.over('#e8b850', KP.tube([q(-0.13, 1.60), q(-0.66, 2.60), q(-1.36, 3.60), q(-2.10, 4.48)], [0.06 * hr] * 4) * body * 0.9)
    rim(body, 0.85)
    hm, ears, bh = KP.back_head_m(x, hy, hr)
    S(cv, union(hm, ears), fs(skin), bv=0.4 * hr, gl=0.2, sh=0.2)
    if lady:
        hh = cu([(0, -1.22), (-0.62, -1.08), (-1.06, -0.45), (-1.04, 0.22), (-0.62, 0.72), (0, 0.86), (0.62, 0.72), (1.04, 0.22), (1.06, -0.45), (0.62, -1.08)])
        S(cv, hh, f(lighten(hairc, 0.10)), bv=0.35 * hr, gl=0.45, sh=0.15)
        S(cv, cu([(0, -0.42), (-0.46, -0.22), (-0.56, 0.24), (-0.30, 0.66), (0, 0.76), (0.30, 0.66), (0.56, 0.24), (0.46, -0.22)]), f(lighten(hairc, 0.18)), bv=0.22 * hr, gl=0.5, sh=0.3)      # the knot of hair
        KP.folds(cv, hh, [[q(u * 0.5, -1.10), q(u, -0.45), q(u * 0.7, 0.10)] for u in (-0.85, -0.55, 0.55, 0.85)] + [[q(-0.35, -0.05), q(0.0, 0.20), q(0.30, 0.55)], [q(-0.40, 0.25), q(-0.10, 0.45), q(0.12, 0.70)]], 0.07 * hr, 0.5)
        for g in (-1, 1):
            cv.over('#f6c850', ell(*q(g * 1.10, 0.62), 0.10 * hr, 0.16 * hr))
        band_ = [q(-1.04, -0.40), q(-0.5, -0.62), q(0, -0.68), q(0.5, -0.62), q(1.04, -0.40)]
        S(cv, KP.tube(band_, [0.13 * hr] * 5), '#c89ad8', bv=0.03 * hr, gl=0.3, sh=0.15)
        for i, u in enumerate((-0.86, -0.52, -0.16, 0.20, 0.56, 0.88)):
            fx, fy = q(u, -0.60 + 0.24 * u * u)
            cv.over(('#fff2f6', '#ffb0c8', '#fff0b0')[i % 3], union(*[ell(fx + 0.10 * hr * math.cos(a), fy + 0.10 * hr * math.sin(a), 0.085 * hr) for a in np.arange(5) * 1.257]))
            cv.over('#e8a030', ell(fx, fy, 0.055 * hr))
    else:
        rr = np.random.default_rng(8)
        S(cv, bh, f(hairc), bv=0.3 * hr, gl=0.3, sh=0.1)
        for i in range(46):                                           # curls
            a, d = rr.random() * 6.283, math.sqrt(rr.random()) * 0.92
            cx, cy = q(d * math.cos(a), -0.28 + 0.82 * d * math.sin(a))
            cv.over(f(lighten(hairc, 0.24 * rr.random() + (0.16 if math.cos(a) < 0 else 0.02))), sub(ell(cx, cy, 0.17 * hr), ell(cx + 0.045 * hr, cy + 0.055 * hr, 0.13 * hr)) * bh * 0.85)
        for i in range(17):                                           # the golden wreath of oak leaves
            t = -1.35 + 2.70 * i / 16
            lx, ly = q(1.08 * math.sin(t), -0.36 + 0.30 * math.cos(t))
            for g in (-1, 1):
                a = -math.pi / 2 + g * 0.75 + 0.5 * t
                ex, ey = lx + 0.44 * hr * math.cos(a + (0 if g < 0 else 0.4)), ly + 0.44 * hr * math.sin(a) * (1 if g < 0 else -0.8)
                S(cv, KP.tube([(lx, ly), (0.5 * (lx + ex), 0.5 * (ly + ey)), (ex, ey)], [0.09 * hr, 0.21 * hr, 0.05 * hr]), '#f0be48' if t < 0.6 else '#b88428', bv=0.04 * hr, gl=0.9, sh=0.12, ol=0.4)
    rim(hm, 0.8)

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
ERA = 'classical'
TOGA = ('#f2ece0', '#e4d8c0', '#d8c8a8', '#c8b48a', '#a8b8c8', '#b86a4a')


# ===================================================================================== helpers
def rarch(cx, spring, w, bottom):
    return union(rect(cx - w / 2, spring, cx + w / 2, bottom), ell(cx, spring, w / 2, w / 2) * band(-9, spring + 0.002))


def cypress(cv, x, base, h, w=None, col='#2a4a2a'):
    w = w or h * 0.16
    pts = [(x + w * math.sin(math.pi * t) ** 0.7 * (1 - 0.25 * t), base - h * t) for t in np.linspace(0, 1, 14)]
    S(cv, poly(pts + [(2 * x - px, py) for px, py in pts[::-1]]), vgrad(lighten(col, 0.12), darken(col, 0.2), base - h, base), bv=w * 0.5, gl=0.2, sh=0.3)


def umbrella_pine(cv, x, base, h, col='#3a6a34'):
    thin(cv, union(line([(x, base), (x + h * 0.04, base - h * 0.7)], max(0.008, h * 0.05)),
                   line([(x + h * 0.02, base - h * 0.45), (x - h * 0.16, base - h * 0.70)], max(0.006, h * 0.03))), '#6a4a30', sh=0.3)
    S(cv, union(ell(x + h * 0.04, base - h * 0.80, h * 0.44, h * 0.14), ell(x - h * 0.17, base - h * 0.74, h * 0.24, h * 0.10),
                ell(x + h * 0.26, base - h * 0.75, h * 0.24, h * 0.10)), vgrad(lighten(col, 0.15), darken(col, 0.2), base - h * 0.95, base - h * 0.65), bv=0.02, gl=0.2, sh=0.3)


def olive(cv, x, base, h, leaf='#8a9a6a'):
    thin(cv, union(line([(x, base), (x - h * 0.10, base - h * 0.35), (x - h * 0.02, base - h * 0.55)], h * 0.09),
                   line([(x, base), (x + h * 0.10, base - h * 0.30), (x + h * 0.16, base - h * 0.50)], h * 0.07)), '#6a5a4a', sh=0.2)
    blobs = [(-0.26, 0.58, 0.14), (-0.10, 0.70, 0.16), (0.08, 0.76, 0.15), (0.24, 0.64, 0.14), (0.02, 0.56, 0.13), (-0.18, 0.80, 0.11), (0.20, 0.84, 0.10)]
    S(cv, union(*[ell(x + dx * h, base - dy * h, r * h, r * h * 0.8) for dx, dy, r in blobs]), vgrad(lighten(leaf, 0.15), darken(leaf, 0.2), base - h, base - h * 0.4), bv=0.01, gl=0.2, sh=0.25)
    cv.add('#e8f0e0', union(*[ell(x + (dx - 0.04) * h, base - (dy + 0.04) * h, r * h * 0.4, r * h * 0.25) for dx, dy, r in blobs]) * 0.25)


def tesserate(cv, m, q, grout='#2e2620', ga=0.55, jit=0.07):
    """Turn the painted picture inside mask m into a mosaic: square tesserae of side q, each the mean colour of its
    square, a little uneven in tone, set in dark grout."""
    p = max(2, int(round(q * U)))
    img = cv.img
    H_, W_ = img.shape[:2]
    Hp, Wp = -(-H_ // p) * p, -(-W_ // p) * p
    pad = np.pad(img, ((0, Hp - H_), (0, Wp - W_), (0, 0)), mode='edge')
    t = pad.reshape(Hp // p, p, Wp // p, p, 3).mean(axis=(1, 3))
    t = t * (1 + (cv.rng.random(t.shape[:2]) - 0.5)[..., None] * jit * 2)
    big = np.repeat(np.repeat(t, p, 0), p, 1)[:H_, :W_]
    mm = np.clip(m, 0, 1)[..., None]
    cv.img = np.clip(img * (1 - mm) + big * mm, 0, 1).astype(np.float32)
    yy, xx = np.indices((H_, W_))
    g = max(1, p // 5)
    gm = (((yy % p) < g) | ((xx % p) < g)).astype(np.float32) * m
    cv.over(grout, gm * ga)


def carved_rows(cv, m, x0, x1, y0, y1, rows, col, rng, a=0.7, w=None):
    """Rows of short carved strokes (an inscription that cannot be read): dashes of random length per row."""
    segs = []
    h = (y1 - y0) / rows
    for j in range(rows):
        y = y0 + h * (j + 0.5)
        x = x0
        while x < x1:
            L = h * (0.25 + 0.6 * rng.random())
            segs.append(((x, y), (min(x1, x + L), y)))
            x += L + h * (0.18 + 0.2 * rng.random())
    cv.over(col, lines(segs, w or mw(0.007, 0.0022)) * m * a)


def back_head(cv, x, y, s, coat='#f2ece0', hair='#2a1e16', skin=SKINS[1]):
    """A seated listener seen from behind: shoulders in a cloak, the back of the head."""
    S(cv, union(ell(x, y + s * 0.62, s * 0.52, s * 0.36), rect(x - s * 0.52, y + s * 0.62, x + s * 0.52, y + s * 1.3)),
      vgrad(lighten(coat, 0.06), darken(coat, 0.22), y + s * 0.3, y + s * 1.2), bv=s * 0.12, gl=0.2, sh=0.2, ol=0.5)
    S(cv, ell(x, y + s * 0.28, s * 0.14, s * 0.12), skin, bv=s * 0.05, gl=0.1, sh=0, ol=0.4)
    S(cv, ell(x, y, s * 0.23, s * 0.27), skin, bv=s * 0.08, gl=0.2, sh=0.1, ol=0.5)
    S(cv, ell(x, y - s * 0.04, s * 0.23, s * 0.25) * band(-9, y + s * 0.14), hair, bv=s * 0.08, gl=0.3, sh=0, ol=0.45)


def back_head(cv, x, y, s, coat='#f2ece0', hair='#2a1e16', skin=SKINS[1]):  # noqa: F811  (December 2026: the older one above stays as reference)
    KP.bust(cv, x, y + s * 0.40, s * 1.2, s * 0.50, x, y, s * 0.235, coat, skin, hair, 'hair', sh=0.2, ol=0.5)


def crowd_backs(cv, x0, x1, y, s, rng, coats=TOGA[:5], hairs=('#2a1e16', '#5a4a3a', '#3a2a1e', '#8a8a86'), skip=None, step=None):
    """A row of seated listeners seen from behind, cheaply: one shape call per colour."""
    step = step or s * 0.95
    xs = [x + (rng.random() - 0.5) * s * 0.2 for x in np.arange(x0, x1, step)]
    if skip:
        xs = [x for x in xs if not skip(x)]
    groups = {}
    for x in xs:
        groups.setdefault(int(rng.integers(len(coats))), []).append(x)
    for ci, gx in groups.items():
        m = union(*[union(ell(x, y + s * 0.62, s * 0.50, s * 0.34), rect(x - s * 0.5, y + s * 0.62, x + s * 0.5, y + s * 1.2)) for x in gx])
        S(cv, m, vgrad(lighten(coats[ci], 0.06), darken(coats[ci], 0.22), y + s * 0.3, y + s * 1.2), bv=s * 0.1, gl=0.2, sh=0.15, ol=0.5)
    S(cv, union(*[ell(x, y, s * 0.22, s * 0.26) for x in xs]), SKINS[1], bv=s * 0.08, gl=0.2, sh=0.1, ol=0.5)
    groups = {}
    for x in xs:
        groups.setdefault(int(rng.integers(len(hairs))), []).append(x)
    for hi, gx in groups.items():
        S(cv, union(*[ell(x, y - s * 0.04, s * 0.22, s * 0.24) for x in gx]) * band(-9, y + s * 0.12), hairs[hi], bv=s * 0.08, gl=0.3, sh=0, ol=0.45)


def crowd_backs(cv, x0, x1, y, s, rng, coats=TOGA[:5], hairs=('#2a1e16', '#5a4a3a', '#3a2a1e', '#8a8a86'), skip=None, step=None):  # noqa: F811  (December 2026: the older one above stays as reference)
    step = step or s * 0.95
    xs = [x + (rng.random() - 0.5) * s * 0.2 for x in np.arange(x0, x1, step)]
    if skip:
        xs = [x for x in xs if not skip(x)]
    cs = [coats[int(rng.integers(len(coats)))] for x in xs]
    hs = [hairs[int(rng.integers(len(hairs)))] for x in xs]
    r2 = KP._rng(cv, 984)
    for x, c, h in zip(xs, cs, hs):
        y_ = y + (r2.random() - 0.5) * 0.10 * s
        KP.bust(cv, x, y_ + s * 0.40, s * 1.15, s * 0.48, x, y_, s * 0.225, c, (SKINS[1], SKINS[1], SKINS[0], SKINS[2 % len(SKINS)])[int(r2.integers(4))], h, 'hair', sh=0.15, ol=0.5)


def kline(cv, x0, x1, top, h, frame='#6a3a22', mat='#e8d8b0', pillow='#b84a2a', end=1):
    """A dining couch seen from the front: turned legs, mattress, a raised head end with a cushion."""
    S(cv, rect(x0, top + h * 0.35, x1, top + h * 0.55), frame, bv=0.005, gl=0.3, sh=0.3)
    for x in (x0 + 0.015, x1 - 0.015):
        S(cv, rect(x - 0.008, top + h * 0.5, x + 0.008, top + h), frame, bv=0.004, gl=0.3, sh=0.25)
    S(cv, rrect(x0 - 0.005, top + h * 0.12, x1 + 0.005, top + h * 0.4, h * 0.08), vgrad(lighten(mat, 0.1), darken(mat, 0.15), top, top + h * 0.4), bv=0.01, gl=0.3, sh=0.25)
    ex = x0 if end < 0 else x1
    S(cv, ell(ex - end * 0.03, top + h * 0.10, 0.035, h * 0.14), pillow, bv=0.01, gl=0.3, sh=0.2)


def oil_lamp(cv, x, y, s, lit=True, col='#b8784a'):
    S(cv, union(ell(x, y, s * 0.5, s * 0.26), poly([(x + s * 0.3, y - s * 0.1), (x + s * 0.8, y - s * 0.05), (x + s * 0.8, y + s * 0.08), (x + s * 0.3, y + s * 0.12)])), col, bv=s * 0.15, gl=0.4, sh=0.3, ol=0.5)
    if lit:
        cv.glow(ell(x + s * 0.8, y - s * 0.25, s * 0.12, s * 0.22), '#ffb840', s * 1.2, 0.9)
        cv.over('#fff4c0', ell(x + s * 0.8, y - s * 0.22, s * 0.06, s * 0.14))


def krater(cv, cx, base, s, body='#1e1812', clay='#c8683a', stand=True):
    """A red-figure calyx krater on a tripod stand (s = height of the vessel)."""
    if stand:
        for k in (-1, 0, 1):
            thin(cv, line([(cx + k * s * 0.08, base - s * 0.2), (cx + k * s * 0.32, base)], mw(0.016, 0.006)), '#8a6a3a', sh=0.25)
        S(cv, ell(cx, base - s * 0.22, s * 0.22, s * 0.05), '#a8823a', bv=0.006, gl=0.6, sh=0.2)
        base = base - s * 0.22
    y0 = base - s
    pts = [(cx - s * 0.48, y0), (cx - s * 0.42, y0 + s * 0.42), (cx - s * 0.24, y0 + s * 0.78), (cx - s * 0.12, y0 + s * 0.82),
           (cx - s * 0.16, base - s * 0.04), (cx - s * 0.22, base)]
    m = poly(pts + [(2 * cx - x, y) for x, y in pts[::-1]])
    S(cv, m, hgrad(lighten(body, 0.22), body, cx - s * 0.48, cx + s * 0.3), bv=s * 0.08, gl=0.7, sh=0.35)
    S(cv, ell(cx, y0, s * 0.48, s * 0.07), clay, bv=s * 0.03, gl=0.4, sh=0)
    D(cv, ell(cx, y0, s * 0.42, s * 0.05), '#2a1a10', depth=-1)
    zone = m * band(y0 + s * 0.12, y0 + s * 0.52)
    figs = union(*[union(ell(cx + k * s * 0.17, y0 + s * 0.22, s * 0.035, s * 0.04), poly([(cx + k * s * 0.17 - s * 0.05, y0 + s * 0.50), (cx + k * s * 0.17 - s * 0.02, y0 + s * 0.26),
                                                                                    (cx + k * s * 0.17 + s * 0.03, y0 + s * 0.26), (cx + k * s * 0.17 + s * 0.06, y0 + s * 0.50)]))
                   for k in (-2, -1, 0, 1, 2)])
    cv.over(clay, figs * zone * 0.95)
    cv.over(clay, m * (band(y0 + s * 0.08, y0 + s * 0.11) + band(y0 + s * 0.55, y0 + s * 0.58)))
    for k in (-1, 1):
        S(cv, arc(cx + k * s * 0.36, y0 + s * 0.62, s * 0.09, s * 0.06, 0, 180, mw(0.012, 0.005)), body, bv=0.004, gl=0.5, sh=0.2)


def exedra_bench(cv, cx, cy, rx, ry, col=MARBLE, h=0.05):
    """A curved marble bench with a high back seen from in front of the curve (ends near, middle far)."""
    up = band(-9, cy + 0.001)
    back = sub(ell(cx, cy, rx * 1.07, ry * 1.6), ell(cx, cy, rx, ry)) * up
    S(cv, back, vgrad(lighten(col, 0.06), darken(col, 0.18), cy - ry * 1.6, cy), bv=0.008, gl=0.35, sh=0.35)
    a, b = rx * 0.84, ry * 0.70
    seat = sub(ell(cx, cy, rx, ry), ell(cx, cy, a, b)) * up
    S(cv, seat, lighten(col, 0.04), bv=0.006, gl=0.5, sh=0.25)
    face = sub(ell(cx, cy, a, b), ell(cx, cy + h, a, b)) * band(-9, cy + h)
    S(cv, face, darken(col, 0.18), bv=0.004, gl=0.1, sh=0.0, ol=0.4)
    for k in (-1, 1):
        S(cv, rect(cx + k * (rx + a) / 2 - (rx - a) * 0.6, cy - 0.01, cx + k * (rx + a) / 2 + (rx - a) * 0.6, cy + h), darken(col, 0.08), bv=0.004, gl=0.3, sh=0.3)


def column(cv, x, base, h, w, col=MARBLE, cap=True):
    S(cv, rect(x - w / 2, base - h, x + w / 2, base), hgrad(lighten(col, 0.1), darken(col, 0.25), x - w / 2, x + w / 2), bv=w * 0.25, gl=0.4, sh=0.3, ol=0.45)
    if cap:
        S(cv, rect(x - w * 0.8, base - h - w * 0.35, x + w * 0.8, base - h), col, bv=w * 0.12, gl=0.3, sh=0.2, ol=0.4)


def statue(cv, x, base, h, col='#f4f0e8'):
    """A white marble statue on a plinth (a draped standing figure, simplified)."""
    S(cv, rect(x - h * 0.16, base - h * 0.18, x + h * 0.16, base), darken(col, 0.08), bv=h * 0.03, gl=0.3, sh=0.3)
    b = base - h * 0.18
    S(cv, union(poly([(x - h * 0.10, b), (x - h * 0.07, b - h * 0.55), (x + h * 0.07, b - h * 0.55), (x + h * 0.11, b)]),
                ell(x, b - h * 0.66, h * 0.06, h * 0.07), line([(x + h * 0.06, b - h * 0.52), (x + h * 0.13, b - h * 0.35)], h * 0.04)),
      hgrad(lighten(col, 0.05), darken(col, 0.25), x - h * 0.1, x + h * 0.1), bv=h * 0.04, gl=0.4, sh=0.3, ol=0.45)


def leopard(cv, x, base, s, d=1, col='#d8a040', ang=0.0):
    """A leopard leaping (body length s)."""
    Q = lambda a, b: (x + d * a * s, base - b * s)
    m = union(ell(*Q(0.0, 0.32), s * 0.36, s * 0.13), ell(*Q(0.40, 0.42), s * 0.12, s * 0.10),
              taper([Q(0.25, 0.30), Q(0.45, 0.12), Q(0.58, 0.05)], s * 0.08, s * 0.05),
              taper([Q(0.15, 0.28), Q(0.30, 0.10), Q(0.40, 0.0)], s * 0.08, s * 0.05),
              taper([Q(-0.25, 0.30), Q(-0.40, 0.12), Q(-0.32, 0.0)], s * 0.09, s * 0.05),
              taper([Q(-0.20, 0.28), Q(-0.48, 0.20), Q(-0.56, 0.02)], s * 0.09, s * 0.05),
              taper([Q(-0.34, 0.36), Q(-0.60, 0.46), Q(-0.78, 0.40)], s * 0.05, s * 0.03),
              poly([Q(0.36, 0.50), Q(0.38, 0.58), Q(0.43, 0.51)]))
    if ang:
        m = rot(m, ang, x, base - s * 0.3)
    S(cv, m, col, bv=s * 0.05, gl=0.3, sh=0.3, ol=0.55)
    rng = np.random.default_rng(7)
    spots = ells([(x + d * (rng.random() - 0.45) * s * 0.66, base - s * (0.24 + 0.18 * rng.random()), s * 0.022, s * 0.02) for _ in range(22)])
    if ang:
        spots = rot(spots, ang, x, base - s * 0.3)
    cv.over('#3a2410', spots * m * 0.9)


def ostrich(cv, x, base, s, d=1):
    S(cv, union(taper([(x - d * s * 0.05, base - s * 0.45), (x - d * s * 0.08, base - s * 0.2), (x - d * s * 0.02, base)], s * 0.04, s * 0.025),
                taper([(x + d * s * 0.05, base - s * 0.45), (x + d * s * 0.12, base - s * 0.2), (x + d * s * 0.14, base)], s * 0.04, s * 0.025)), '#e8b8a0', bv=0.004, sh=0.2)
    S(cv, ell(x, base - s * 0.55, s * 0.22, s * 0.14), '#2a2420', bv=s * 0.05, gl=0.3, sh=0.3)
    cv.over('#f4f0e8', ell(x - d * s * 0.18, base - s * 0.6, s * 0.08, s * 0.06))
    S(cv, union(taper([(x + d * s * 0.15, base - s * 0.62), (x + d * s * 0.20, base - s * 0.85), (x + d * s * 0.22, base - s * 1.0)], s * 0.035, s * 0.025),
                ell(x + d * s * 0.25, base - s * 1.0, s * 0.05, s * 0.035)), '#e8b8a0', bv=0.004, gl=0.3, sh=0.2)


def merchant_ship(cv, cx, wl, L, d=1, hull='#6a4a2a', sail='#efe2c0', furled=True):
    """A Roman merchant ship (corbita): round hull, swan-neck sternpost, one mast with a square sail."""
    stern, bow = cx - d * L / 2, cx + d * L / 2
    h = L * 0.14
    hm = poly([(stern, wl - h * 1.1), (bow, wl - h * 0.9), (bow - d * L * 0.08, wl + h * 0.5), (stern + d * L * 0.1, wl + h * 0.5)])
    S(cv, hm, vgrad(lighten(hull, 0.15), darken(hull, 0.3), wl - h, wl + h * 0.5), bv=0.01, gl=0.3, sh=0.25)
    cv.over(darken(hull, 0.4), lines([((stern, wl - h * 0.6), (bow, wl - h * 0.45)), ((stern, wl - h * 0.1), (bow, wl - h * 0.05))], mw(0.006, 0.002)) * hm * 0.6)
    S(cv, taper(bez3((stern, wl - h), (stern - d * L * 0.06, wl - h * 1.8), (stern - d * L * 0.02, wl - h * 2.6), (stern + d * L * 0.05, wl - h * 2.5), n=12), L * 0.035, L * 0.018), hull, bv=0.005, gl=0.3, sh=0.2)
    mx = cx + d * L * 0.02
    thin(cv, line([(mx, wl - h), (mx, wl - L * 0.75)], mw(0.014, 0.005)), '#5a3a22', sh=0.25)
    yd = wl - L * 0.72
    thin(cv, line([(mx - L * 0.32, yd), (mx + L * 0.32, yd)], mw(0.012, 0.004)), '#5a3a22', sh=0.2)
    if furled:
        S(cv, rrect(mx - L * 0.32, yd - L * 0.012, mx + L * 0.32, yd + L * 0.03, L * 0.015), sail, bv=0.005, gl=0.3, sh=0.2)
    else:
        S(cv, poly([(mx - L * 0.32, yd), (mx + L * 0.32, yd), (mx + L * 0.30, wl - L * 0.25), (mx - L * 0.30, wl - L * 0.25)]), vgrad(sail, darken(sail, 0.12), yd, wl), bv=0.01, gl=0.3, sh=0.25)
    thin(cv, line([(bow, wl - h * 0.9), (mx, wl - L * 0.74)], mw(0.005, 0.002)), '#3a2a1a', sh=0)


# ===================================================================================== buildings
@building(ERA, 'town', tod='day', horizon=0.62)
def hz_fullonica(cv):
    wall = rect(XL, 0.30, XR, 0.66)
    S(cv, wall, vgrad('#e8e0cc', '#bcb29c', 0.30, 0.66), bv=0.006, gl=0.2, sh=0.3)
    cv.over('#9a8e78', lines([((XL, y), (XR, y)) for y in np.arange(0.36, 0.66, 0.06)] +
                             [((x + 0.04 * (i % 2), y), (x + 0.04 * (i % 2), y + 0.06)) for i, y in enumerate(np.arange(0.30, 0.66, 0.06)) for x in np.arange(XL, XR, 0.13)], mw(0.006, 0.002)) * wall * 0.5)
    for x in (0.07, 0.93):                                                   # the drying frame
        S(cv, rect(x - 0.016, 0.14, x + 0.016, 0.70), '#7a5232', bv=0.006, gl=0.3, sh=0.3)
    S(cv, rect(0.04, 0.13, 0.96, 0.165), '#7a5232', bv=0.006, gl=0.3, sh=0.35)
    for (x0, x1, c) in ((0.11, 0.33, '#f6f2ea'), (0.36, 0.62, '#efe6d2'), (0.65, 0.89, '#e8c070')):
        n = 7
        hem = [(x0 + (x1 - x0) * i / n, 0.47 + 0.035 * math.sin(i * 1.7 + x0 * 20)) for i in range(n + 1)]
        S(cv, poly([(x0, 0.16), (x1, 0.16)] + hem[::-1]), vgrad(lighten(c, 0.06), darken(c, 0.14), 0.16, 0.5), bv=0.01, gl=0.3, sh=0.4)
        cv.over(darken(c, 0.25), lines([((x, 0.18), (x + 0.004, 0.45)) for x in np.linspace(x0 + 0.03, x1 - 0.03, 4)], mw(0.006, 0.002)) * 0.4)
        for (hx, hy) in hem[1:-1:2]:
            drop(cv, hx, hy + 0.035, 0.03, '#5ab0e8')
    pave = band(0.66, 1.02)
    cv.over(vgrad('#c8bca4', '#9a8e78', 0.66, 1.0), pave)
    cv.over('#7a6e5a', lines([((XL, y), (XR, y)) for y in (0.74, 0.86)], mw(0.006, 0.002)) * pave * 0.5)
    for i, cx in enumerate((0.20, 0.50, 0.80)):                              # the treading tubs
        w, top, base, ry = 0.26, 0.70 if i != 1 else 0.72, 0.92 if i != 1 else 0.95, 0.045
        S(cv, ell(cx, top, w / 2, ry), '#d8d0bc', bv=0.006, gl=0.4, sh=0.3)
        D(cv, ell(cx, top, w / 2 * 0.84, ry * 0.72), vgrad('#7ac0e0', '#3a88b8', top - ry, top + ry), depth=-1)
        if i == 1:
            P = figure(cv, cx, top + 0.10, 0.40, d=1, pose='stand', coat='#c8a878', robe=None, legs='#c8926a', skin=SKINS[2], hat='hair')
            cv.over('#5aa8d8', ell(cx, top + 0.06, w / 2 * 0.8, 0.05) * band(top + 0.01, 9) * 0.55)
        body = sub(union(rect(cx - w / 2, top, cx + w / 2, base), ell(cx, base, w / 2, ry) * band(base, 9)), ell(cx, top, w / 2, ry))
        S(cv, body, hgrad('#f0eadc', '#a89e88', cx - w / 2, cx + w / 2), bv=0.01, gl=0.3, sh=0.35)
        D(cv, arc(cx, top, w / 2, ry, 0, 180, mw(0.014, 0.005)), '#f4f0e4')


@building(ERA, 'town', tod='day', horizon=0.58)
def hz_ludus_litterarius(cv):
    S(cv, rect(XL, 0.20, XR, 0.62), vgrad('#e8d4b0', '#c8ae84', 0.2, 0.62), bv=0.004, gl=0.1, sh=0.2)
    cv.over('#a84a2e', band(0.50, 0.62) * 0.75)
    for x in (0.06, 0.94):
        S(cv, rect(x - 0.014, 0.10, x + 0.014, 0.66), '#6a4a2a', bv=0.005, gl=0.3, sh=0.3)
    awning(cv, 0.04, 0.96, 0.05, col='#a8382a', stripe='#f2e6c8', drop=0.15)
    S(cv, rect(XL, 0.62, XR, 1.02), vgrad('#b8a07a', '#8a7454', 0.62, 1.0), bv=0.0, gl=0.0, sh=0.0, ol=0.0)
    S(cv, rect(0.04, 0.64, 0.96, 0.70), vgrad('#9a6a3a', '#6a4422', 0.64, 0.7), bv=0.008, gl=0.4, sh=0.4)
    for x in (0.10, 0.90):
        S(cv, rect(x - 0.02, 0.70, x + 0.02, 0.92), '#5a3a1e', bv=0.006, gl=0.3, sh=0.3)
    # the opened diptych: two wooden frames filled with honey wax, written lines scratched in it
    for (x0, x1, sk) in ((0.13, 0.49, -0.02), (0.51, 0.87, 0.02)):
        fr = poly([(x0, 0.40 + sk), (x1, 0.40 - sk), (x1 + 0.02, 0.64 - sk), (x0 - 0.02, 0.64 + sk)])
        S(cv, fr, '#7a4a26', bv=0.008, gl=0.4, sh=0.4)
        wx = poly([(x0 + 0.03, 0.425 + sk), (x1 - 0.03, 0.425 - sk), (x1 - 0.015, 0.615 - sk), (x0 + 0.015, 0.615 + sk)])
        D(cv, wx, vgrad('#f0b84a', '#c88a2a', 0.42, 0.62), depth=-1)
        segs = [((x0 + 0.05, y + sk * (1 - 2 * 0.1)), (x0 + 0.05 + (x1 - x0 - 0.1) * (0.6 + 0.4 * ((i * 37) % 5) / 5), y + sk * (1 - 2 * 0.8))) for i, y in enumerate(np.arange(0.455, 0.60, 0.032))]
        cv.over('#6a3e14', lines(segs, mw(0.008, 0.003)) * wx * 0.75)
    cv.over('#5a3a1e', lines([((0.49, 0.40), (0.51, 0.40)), ((0.49, 0.64), (0.51, 0.64))], mw(0.012, 0.004)) * 0.8)
    st = taper([(0.30, 0.76), (0.74, 0.55)], mw(0.028, 0.012), mw(0.014, 0.006))   # the bronze stylus, spatula end up
    S(cv, st, hgrad('#f0c878', '#8a5a20', 0.3, 0.74), bv=0.006, gl=0.8, sh=0.4)
    S(cv, rot(rrect(0.255, 0.75, 0.315, 0.795, 0.01), -25, 0.285, 0.77), '#c8903a', bv=0.006, gl=0.8, sh=0.3)
    S(cv, union(rect(0.70, 0.70, 0.88, 0.84), ell(0.79, 0.70, 0.09, 0.025)), vgrad('#a85a2a', '#6a3418', 0.68, 0.84), bv=0.01, gl=0.3, sh=0.3)
    cv.over('#e8d8b0', ells([(0.75, 0.70, 0.02, 0.012), (0.80, 0.695, 0.02, 0.012), (0.84, 0.70, 0.018, 0.012)]))


@building(ERA, 'interior', horizon=0.68)
def hz_andron(cv):
    cv.over(vgrad('#b8503a', '#8a3424', 0.0, 0.42), band(-1, 0.42))
    cv.over('#1e1410', band(0.42, 0.68))
    cv.over('#e8c890', band(0.405, 0.42))
    cv.over('#d8b070', lines([((XL, 0.12), (XR, 0.12))], mw(0.01, 0.004)) * 0.6)
    fl = band(0.68, 1.02)
    cv.over(vgrad('#d8c8a8', '#a8987a', 0.68, 1.0), fl)
    cv.over('#8a7a5a', ring(0.5, 0.86, 0.36, 0.10, mw(0.012, 0.004)) * 0.6)
    cv.over('#6a3a28', ring(0.5, 0.86, 0.30, 0.07, mw(0.01, 0.004)) * 0.5)
    lightpool(cv, 0.5, 0.5, 0.6, '#ffc060', 0.35)
    kline(cv, 0.20, 0.80, 0.50, 0.20, pillow='#2a4a8a')                       # couches along three walls
    for k in (-1, 1):
        x_in, x_out = 0.5 + k * 0.34, 0.5 + k * 0.62
        S(cv, poly([(x_in, 0.56), (x_in + k * 0.02, 0.60), (x_out, 0.94), (x_out - k * 0.06, 0.80)]), vgrad('#efe0bc', '#b8a07a', 0.56, 0.94), bv=0.01, gl=0.3, sh=0.3)
        S(cv, poly([(x_in + k * 0.02, 0.60), (x_out, 0.94), (x_out, 0.99), (x_in + k * 0.02, 0.64)]), '#6a3a22', bv=0.004, gl=0.3, sh=0.3)
        S(cv, ell(x_in + k * 0.04, 0.58, 0.03, 0.04), '#b84a2a', bv=0.008, gl=0.3, sh=0.2)
    krater(cv, 0.50, 0.98, 0.44)
    for x in (0.14, 0.80):
        S(cv, rect(x - 0.01, 0.30, x + 0.07, 0.32), '#e8c890', bv=0.003, gl=0.3, sh=0.3)
        oil_lamp(cv, x + 0.02, 0.28, 0.05)


@building(ERA, 'hall', horizon=0.70)
def hz_dikasterion(cv):
    cv.over(vgrad('#a8a49c', '#7a766e', 0.0, 0.70), band(-1, 0.70))
    for x in np.arange(XL + 0.04, XR, 0.22):
        column(cv, x, 0.70, 0.56, 0.06, col='#c8c4ba')
    S(cv, rect(0.30, 0.50, 0.70, 0.62), '#8a867e', bv=0.006, gl=0.2, sh=0.35)
    for x in (0.40, 0.60):                                                    # the two voting urns on the dais
        S(cv, union(ell(x, 0.43, 0.05, 0.06), rect(x - 0.018, 0.34, x + 0.018, 0.40), ell(x, 0.34, 0.03, 0.01), rect(x - 0.03, 0.48, x + 0.03, 0.50)),
          hgrad('#e8b860', '#7a4a1a', x - 0.05, x + 0.05), bv=0.01, gl=0.7, sh=0.3)
    S(cv, rect(XL, 0.84, XR, 1.02), vgrad('#9a968c', '#6a665e', 0.84, 1.0), bv=0.008, gl=0.2, sh=0.4)
    for (x, c) in ((0.08, TOGA[1]), (0.92, TOGA[2])):
        back_head(cv, x, 0.70, 0.22, coat=c, hair=('#2a1e16', '#5a4a3a', '#3a2a1e', '#8a8a86')[int(x * 10) % 4])
    back_head(cv, 0.30, 0.74, 0.24, coat=TOGA[3], hair='#8a8a86')
    # the juror in front, his raised hand holding a bronze ballot: a disc with an axle through its centre
    back_head(cv, 0.56, 0.70, 0.27, coat=TOGA[0], hair='#3a2a1e')
    S(cv, taper([(0.68, 0.90), (0.76, 0.62), (0.70, 0.50)], mw(0.085, 0.035), mw(0.06, 0.025)), vgrad('#f4f0e4', '#c8bca0', 0.5, 0.9), bv=0.02, gl=0.2, sh=0.3)
    thin(cv, taper([(0.70, 0.52), (0.62, 0.36)], mw(0.05, 0.02), mw(0.04, 0.016)), SKINS[1], sh=0.3, ol=0.5)
    S(cv, ell(0.61, 0.33, 0.045, 0.05), SKINS[1], bv=0.012, gl=0.2, sh=0.1, ol=0.5)
    S(cv, ell(0.60, 0.22, 0.11, 0.105), rgrad(0.57, 0.19, 0.14, '#f8d890', '#9a6420'), bv=0.02, gl=0.8, sh=0.35)
    D(cv, ring(0.60, 0.22, 0.075, 0.072, mw(0.01, 0.004)), '#b07a30')
    S(cv, rect(0.59, 0.15, 0.61, 0.29), '#7a5220', bv=0.004, gl=0.6, sh=0.2)
    for i in range(3):
        S(cv, ell(0.585 + 0.012 * i, 0.30 + 0.004 * i, 0.016, 0.03), SKINS[1], bv=0.006, gl=0.2, sh=0.05, ol=0.45)


@building(ERA, 'interior', horizon=0.70)
def hz_composite_bow_workshop(cv):
    cv.over(vgrad('#e8cc8a', '#c8a464', 0.0, 0.70), band(-1, 0.70))
    cv.add('#fff4d0', blur(rect(0.0, 0.0, 0.5, 0.7), 0.12) * 0.25)
    for x in (0.30, 0.70):                                                    # pegs
        S(cv, rect(x - 0.012, 0.40, x + 0.012, 0.47), '#5a3a1e', bv=0.004, gl=0.3, sh=0.4)
    pts = [(0.08, 0.16), (0.13, 0.27), (0.24, 0.38), (0.38, 0.43), (0.50, 0.44)]
    pts = pts + [(1 - x, y) for (x, y) in pts[-2::-1]]
    limb = union(taper(pts[:5], mw(0.024, 0.012), mw(0.07, 0.035)), taper(pts[4:], mw(0.07, 0.035), mw(0.024, 0.012)))
    S(cv, shift(limb, 0.0, 0.012), '#f0e2c0', bv=0.008, gl=0.3, sh=0.45)                # sinew back
    S(cv, limb, hgrad('#e8a840', '#8a4a14', 0.0, 1.0), bv=0.012, gl=0.75, sh=0.0)        # horn belly
    cv.over('#5a2a08', lines([((x, y - 0.006), (x + 0.01, y + 0.006)) for (x, y) in (pts[1], pts[2], pts[-2], pts[-3])], mw(0.012, 0.004)) * 0.7)
    S(cv, rect(0.47, 0.40, 0.53, 0.48), '#4a2a14', bv=0.006, gl=0.4, sh=0.1)
    cv.over('#2a1608', lines([((0.47, y), (0.53, y + 0.008)) for y in np.arange(0.405, 0.48, 0.014)], mw(0.006, 0.002)) * 0.8)
    thin(cv, line([(0.085, 0.165), (0.915, 0.165)], mw(0.007, 0.0025)), '#f8f0d8', sh=0.1, ol=0.3)
    S(cv, rect(XL, 0.70, XR, 0.78), vgrad('#8a5a30', '#5a3418', 0.70, 0.78), bv=0.008, gl=0.4, sh=0.4)
    S(cv, rect(XL, 0.78, XR, 1.02), '#4a2c16', bv=0.0, gl=0.0, sh=0.0, ol=0.0)
    for (x, s, c) in ((0.22, 0.13, '#9a5a32'), (0.40, 0.10, '#7a6a5a')):       # glue pots, one steaming
        S(cv, union(ell(x, 0.68, s * 0.55, s * 0.5), rect(x - s * 0.4, 0.58, x + s * 0.4, 0.66)), vgrad(lighten(c, 0.15), darken(c, 0.2), 0.56, 0.72), bv=0.01, gl=0.3, sh=0.3)
        D(cv, ell(x, 0.585, s * 0.38, s * 0.1), '#c89a40', depth=-1)
    thin(cv, line([(0.40, 0.58), (0.46, 0.48)], mw(0.014, 0.005)), '#7a5a34', sh=0.2)
    smoke(cv, 0.22, 0.52, 0.05, n=3, col='#f4efe4', a=0.45)
    for i in range(5):                                                         # horn strips and a sinew bundle
        S(cv, rrect(0.56 + 0.012 * i, 0.645 - 0.004 * i, 0.80 + 0.012 * i, 0.665 - 0.004 * i, 0.008), '#c88a3a' if i % 2 else '#a86a28', bv=0.004, gl=0.5, sh=0.25)
    S(cv, union(ell(0.88, 0.66, 0.06, 0.025), rect(0.84, 0.64, 0.95, 0.68)), '#f0e4c4', bv=0.008, gl=0.3, sh=0.3)


def stirrup(cv, cx, top, s, col='#5a5e66'):
    """An iron stirrup hanging from its eye: a rounded loop with a flat tread."""
    m = union(sub(ell(cx, top + s * 0.55, s * 0.36, s * 0.45), ell(cx, top + s * 0.62, s * 0.26, s * 0.36)), rect(cx - s * 0.34, top + s * 0.86, cx + s * 0.34, top + s * 1.0),
              rrect(cx - s * 0.08, top, cx + s * 0.08, top + s * 0.16, s * 0.03))
    m = m * band(-9, top + s * 1.0)
    S(cv, m, hgrad('#a8acb4', col, cx - s * 0.36, cx + s * 0.36), bv=s * 0.06, gl=0.8, sh=0.4)
    D(cv, rect(cx - s * 0.05, top + s * 0.04, cx + s * 0.05, top + s * 0.12), '#1a1a1e', depth=-1)


@building(ERA, 'workshop', horizon=0.74)
def hz_loriners_workshop(cv):
    cv.glow(ell(0.86, 0.80, 0.16, 0.12), '#ff8a2a', 0.15, 0.7)
    S(cv, rect(0.47, 0.0, 0.53, 0.28), vgrad('#8a5a30', '#5a3418', 0.0, 0.28), bv=0.01, gl=0.3, sh=0.4)      # the leather strap
    S(cv, rect(0.20, 0.24, 0.80, 0.29), vgrad('#8a5a30', '#5a3418', 0.24, 0.29), bv=0.01, gl=0.3, sh=0.4)
    for x in (0.25, 0.75):
        S(cv, rect(x - 0.022, 0.28, x + 0.022, 0.38), '#6a4020', bv=0.006, gl=0.3, sh=0.3)
        stirrup(cv, x, 0.36, 0.30)
    # the jointed snaffle bit: two cheek rings and a two-piece mouthpiece
    for (cx, cy) in ((0.40, 0.46), (0.60, 0.46)):
        S(cv, ring(cx, cy, 0.05, 0.05, mw(0.018, 0.008)), '#9aa0a8', bv=0.006, gl=0.8, sh=0.35)
    S(cv, union(rrect(0.43, 0.44, 0.50, 0.475, 0.012), rrect(0.50, 0.445, 0.57, 0.48, 0.012)), '#8a9098', bv=0.008, gl=0.8, sh=0.35)
    D(cv, ell(0.50, 0.46, 0.012, 0.016), '#3a3e44')
    thin(cv, union(line([(0.40, 0.41), (0.47, 0.28)], mw(0.016, 0.006)), line([(0.60, 0.41), (0.53, 0.28)], mw(0.016, 0.006))), '#6a4020', sh=0.2)
    anvil(cv, 0.42, 0.80, 0.34, col='#3a3e46', hammer=True)
    cv.glow(ell(0.90, 0.92, 0.10, 0.05), '#ffb040', 0.06, 0.9)
    for (x, y) in ((0.84, 0.70), (0.80, 0.64), (0.88, 0.60)):
        glowdot(cv, x, y, 0.008, '#ffc060', 0.8)


@building(ERA, 'interior', horizon=0.52)
def hz_ink_stick_workshop(cv):
    cv.over(vgrad('#efe6cc', '#d8c8a0', 0.0, 0.52), band(-1, 0.52))
    cv.over('#b8a070', lines([((x, 0.0), (x, 0.50)) for x in np.arange(XL, XR, 0.05)], mw(0.008, 0.003)) * 0.45)   # bamboo blind
    cv.over('#8a7040', lines([((XL, y), (XR, y)) for y in (0.14, 0.34)], mw(0.008, 0.003)) * 0.6)
    tbl = band(0.50, 1.02)
    cv.over(vgrad('#9a2a1a', '#5a140c', 0.50, 1.0), tbl)                                                  # red lacquer table
    cv.add('#ffb8a0', blur(ell(0.35, 0.58, 0.4, 0.04), 0.03) * 0.25)
    cv.over('#1a0a06', band(0.495, 0.51))
    stone = rrect(0.12, 0.60, 0.80, 0.94, 0.06)                                 # the inkstone
    S(cv, shift(stone, 0.0, 0.02), '#2a2c30', bv=0.02, gl=0.3, sh=0.5)
    S(cv, stone, vgrad('#6a6c72', '#3a3c42', 0.6, 0.94), bv=0.02, gl=0.35, sh=0.0)
    D(cv, rrect(0.18, 0.66, 0.56, 0.89, 0.04), '#4a4c52', depth=-1)
    D(cv, ell(0.68, 0.77, 0.08, 0.12), '#0c0c10', depth=-1)
    cv.add('#8a90b0', ell(0.66, 0.72, 0.03, 0.02) * 0.5)
    cv.over('#0e0e12', ell(0.47, 0.80, 0.08, 0.04) * 0.9)
    ink = rot(rrect(0.24, 0.66, 0.80, 0.76, 0.012), 24, 0.52, 0.71)               # the inkstick, gold-leaf cloud on it
    S(cv, ink, hgrad('#3a3a40', '#0a0a0c', 0.2, 0.8), bv=0.014, gl=0.6, sh=0.4)
    gold = rot(union(ell(0.42, 0.71, 0.05, 0.022), ell(0.50, 0.705, 0.045, 0.02), ell(0.58, 0.712, 0.05, 0.022), rect(0.40, 0.712, 0.62, 0.725)), 24, 0.52, 0.71)
    D(cv, gold, '#e8c050')
    cv.over('#a87a20', rot(lines([((0.44, 0.712), (0.60, 0.712))], mw(0.006, 0.002)), 24, 0.52, 0.71) * 0.6)
    S(cv, rect(0.84, 0.83, 0.96, 0.87), '#3a2a1e', bv=0.004, gl=0.3, sh=0.4)    # brush on its rest
    thin(cv, line([(0.86, 0.70), (0.97, 0.40)], mw(0.026, 0.01)), '#d8c078', sh=0.35, ol=0.5)
    S(cv, poly([(0.845, 0.70), (0.875, 0.705), (0.84, 0.80), (0.835, 0.78)]), '#141416', bv=0.006, gl=0.4, sh=0.3)


@building(ERA, 'country', tod='day', horizon=0.62)
def hz_exedra(cv):
    cv.over('#5a8aa8', band(0.56, 0.62) * 0.6)
    umbrella_pine(cv, 0.36, 0.70, 0.66, col='#3a6a34')
    lawn = band(0.62, 1.02)
    cv.over(vgrad('#8aa860', '#5a7a3a', 0.62, 1.0), lawn)
    pav = ell(0.48, 0.84, 0.50, 0.13)
    cv.over(vgrad('#b8a888', '#8a7a5a', 0.72, 0.97), pav)
    cv.mul(blur(ell(0.46, 0.74, 0.34, 0.08), 0.02), 0.35)
    exedra_bench(cv, 0.46, 0.80, 0.36, 0.13, h=0.06)
    S(cv, rect(0.80, 0.42, 0.90, 0.90), hgrad('#f4f0e8', '#b8b0a0', 0.80, 0.90), bv=0.01, gl=0.4, sh=0.4)   # a herm-pillar with a bronze bust
    S(cv, rect(0.785, 0.40, 0.915, 0.43), '#e8e2d4', bv=0.006, gl=0.3, sh=0.3)
    S(cv, union(ell(0.85, 0.355, 0.075, 0.05), rect(0.78, 0.355, 0.92, 0.40)), hgrad('#c89050', '#5a3010', 0.78, 0.92), bv=0.02, gl=0.7, sh=0.3)
    S(cv, ell(0.85, 0.28, 0.045, 0.058), hgrad('#d8a060', '#6a3a14', 0.80, 0.90), bv=0.015, gl=0.8, sh=0.2)
    S(cv, ell(0.85, 0.245, 0.048, 0.03) * band(-9, 0.27), '#6a4018', bv=0.008, gl=0.6, sh=0)


@building(ERA, 'country', tod='day', horizon=0.52)
def hz_pozzolana_pit(cv):
    cone = poly([(0.00, 0.52), (0.22, 0.30), (0.34, 0.26), (0.44, 0.30), (0.70, 0.52)])
    S(cv, cone, vgrad('#7a8098', '#9aa0a8', 0.26, 0.52), bv=0.01, gl=0.15, sh=0.0, ol=0.3)
    smoke(cv, 0.33, 0.22, 0.05, n=4, col='#e8e4e0', a=0.55, drift=(0.03, -0.04))
    S(cv, rect(XL, 0.52, XR, 1.02), vgrad('#8a8a6a', '#6a6a50', 0.52, 0.62), bv=0.0, gl=0.0, sh=0.0, ol=0.0)
    pit = poly([(XL, 0.62), (0.08, 0.60), (0.20, 0.64), (0.92, 0.62), (XR, 0.64), (XR, 1.02), (XL, 1.02)])
    cv.over(vgrad('#4a4a4e', '#2a2a2e', 0.6, 1.0), pit)
    for i, (y0, c) in enumerate(((0.64, '#6a6a6e'), (0.74, '#58585c'), (0.86, '#4a4a50'))):   # stepped cut faces of ash
        face = poly([(XL, y0), (XR, y0 - 0.01), (XR, y0 + 0.06), (XL, y0 + 0.065)])
        S(cv, face, vgrad(lighten(c, 0.15), c, y0, y0 + 0.06), bv=0.006, gl=0.15, sh=0.3, ol=0.4)
        cv.over(darken(c, 0.4), lines([((x, y0 + 0.005), (x + 0.01, y0 + 0.055)) for x in np.arange(XL + i * 0.02, XR, 0.05)], mw(0.007, 0.0025)) * face * 0.6)
    tex(cv, pit, 0.25, 40)
    kx, kb = 0.78, 0.60                                                      # the lime kiln at the edge
    S(cv, union(rect(kx - 0.11, kb - 0.20, kx + 0.11, kb), ell(kx, kb - 0.20, 0.11, 0.03)), hgrad('#c8b89a', '#7a6a54', kx - 0.11, kx + 0.11), bv=0.012, gl=0.2, sh=0.4)
    cv.over('#8a7a60', lines([((kx - 0.11, y), (kx + 0.11, y)) for y in np.arange(kb - 0.17, kb, 0.04)], mw(0.006, 0.002)) * 0.5)
    D(cv, rarch(kx, kb - 0.07, 0.07, kb), '#2a1408', depth=-1)
    cv.glow(ell(kx, kb - 0.03, 0.03, 0.025), '#ff9a3a', 0.04, 0.9)
    smoke(cv, kx, kb - 0.26, 0.05, n=3, col='#f4f0ea', a=0.5)
    S(cv, union(ell(0.94, 0.62, 0.07, 0.04) * band(-9, 0.62), rect(0.87, 0.615, 1.01, 0.63)), '#f6f4ee', bv=0.01, gl=0.3, sh=0.3)
    S(cv, union(ell(0.20, 0.60, 0.11, 0.04), rect(0.11, 0.48, 0.29, 0.60)), vgrad('#d8b878', '#9a7a42', 0.48, 0.62), bv=0.012, gl=0.3, sh=0.4)  # basket of ash
    cv.over('#7a5a2a', lines([((0.11, y), (0.29, y)) for y in np.arange(0.50, 0.60, 0.022)] + [((x, 0.48), (x, 0.60)) for x in np.arange(0.12, 0.29, 0.03)], mw(0.006, 0.002)) * rect(0.11, 0.48, 0.29, 0.60) * 0.6)
    S(cv, ell(0.20, 0.48, 0.10, 0.035), '#5a5a60', bv=0.008, gl=0.2, sh=0.1)
    figure(cv, 0.50, 0.86, 0.26, d=-1, pose='work', coat='#a8784a', legs='#c8926a', skin=SKINS[2], hat='hair')
    thin(cv, line([(0.43, 0.70), (0.36, 0.82)], mw(0.014, 0.005)), '#6a4a2a', sh=0.2)
    S(cv, poly([(0.34, 0.80), (0.40, 0.83), (0.35, 0.86)]), '#8a8e96', bv=0.004, gl=0.6, sh=0.2)


@building(ERA, 'river', tod='day', horizon=0.34)
def hz_mill_race(cv):
    hill = poly([(XL, 0.36), (0.3, 0.34), (0.7, 0.40), (XR, 0.44), (XR, 0.80), (XL, 0.70)])
    S(cv, hill, vgrad('#8ab858', '#5a8a3a', 0.34, 0.8), bv=0.0, gl=0.0, sh=0.0, ol=0.3)
    riv = poly([(XL, 0.80), (XR, 0.84), (XR, 1.02), (XL, 1.02)])
    water(cv, riv, '#6aaad0', '#2a6a9a', 0.8, 1.0, n=8, a=0.35)
    S(cv, poly([(XL, 0.70), (XR, 0.80), (XR, 0.84), (XL, 0.76)]), '#7a9a50', bv=0.004, gl=0.1, sh=0.2, ol=0.3)
    pts = [(XL, 0.44), (0.20, 0.50), (0.45, 0.555), (0.66, 0.60)]           # the leat along the contour
    S(cv, union(*[line([pts[i], pts[i + 1]], 0.075 + 0.02 * i) for i in range(3)]), '#a8a494', bv=0.01, gl=0.3, sh=0.4)
    ch = union(*[line([pts[i], pts[i + 1]], 0.045 + 0.015 * i) for i in range(3)])
    D(cv, ch, vgrad('#8ad0f0', '#3a90c8', 0.4, 0.62), depth=-1)
    cv.add('#ffffff', union(*[line([(x, y - 0.006), (x + 0.04, y + 0.002)], mw(0.006, 0.002)) for (x, y) in ((0.05, 0.475), (0.28, 0.52), (0.50, 0.565))]) * 0.6)
    cv.over('#6a665a', lines([((x, y - 0.03), (x, y + 0.03)) for (x, y) in ((0.10, 0.475), (0.32, 0.525), (0.55, 0.575))], mw(0.006, 0.002)) * 0.5)
    b = house(cv, 0.80, 0.82, 0.24, 0.22, wall='#d8ccb0', roof='gable', roofc='#b0533a', windows='slits', courses='stone', door=True)   # the mill house
    S(cv, ring(0.66, 0.74, 0.10, 0.10, mw(0.024, 0.01)), '#6a4a2a', bv=0.006, gl=0.3, sh=0.4)
    for a in range(0, 180, 30):
        r = math.radians(a)
        thin(cv, line([(0.66 - math.cos(r) * 0.10, 0.74 - math.sin(r) * 0.10), (0.66 + math.cos(r) * 0.10, 0.74 + math.sin(r) * 0.10)], mw(0.012, 0.005)), '#7a5a34', sh=0.1)
    S(cv, ell(0.66, 0.74, 0.02, 0.02), '#4a3a2a', bv=0.004, sh=0.1)
    cv.add('#ffffff', blur(poly([(0.64, 0.60), (0.69, 0.60), (0.70, 0.70), (0.63, 0.70)]), 0.01) * 0.7)
    for x in (0.08, 0.30):
        cypress(cv, x, 0.42 + x * 0.1, 0.22)


@building(ERA, 'harbour', tod='day', horizon=0.48)
def hz_bottomry_office(cv):
    merchant_ship(cv, 0.58, 0.60, 0.62, d=-1, hull='#6a4224')
    S(cv, rect(XL, 0.66, XR, 1.02), vgrad('#c8bca0', '#9a8e74', 0.66, 1.0), bv=0.008, gl=0.2, sh=0.4)
    cv.over('#7a6e58', lines([((XL, 0.72), (XR, 0.72))] + [((x, 0.66), (x - 0.04, 1.02)) for x in np.arange(XL, XR, 0.16)], mw(0.006, 0.002)) * 0.5)
    S(cv, rect(0.88, 0.52, 0.92, 0.72), '#8a8274', bv=0.006, gl=0.2, sh=0.3)    # a bollard and the mooring line
    thin(cv, line([(0.90, 0.54), (0.78, 0.56)], mw(0.008, 0.003)), '#8a6a3a', sh=0)
    sheet = rot(rect(0.10, 0.70, 0.56, 0.94), 6, 0.33, 0.82)                   # the loan contract with its wax seal
    S(cv, sheet, vgrad('#f4ead0', '#d8c8a0', 0.7, 0.94), bv=0.008, gl=0.3, sh=0.5)
    cv.over('#7a6a4a', rot(lines([((0.14, y), (0.50 - 0.06 * (i % 2), y)) for i, y in enumerate(np.arange(0.74, 0.90, 0.028))], mw(0.008, 0.003)), 6, 0.33, 0.82) * 0.55)
    thin(cv, rot(line([(0.10, 0.88), (0.04, 0.96)], mw(0.012, 0.004)), 6, 0.33, 0.82), '#b0302a', sh=0.1)
    S(cv, ell(0.47, 0.88, 0.055, 0.045), rgrad(0.45, 0.86, 0.07, '#e0403a', '#8a1a14'), bv=0.014, gl=0.6, sh=0.3)
    D(cv, ring(0.47, 0.88, 0.03, 0.025, mw(0.008, 0.003)), '#7a1410')
    for i in range(6):                                                         # a stack of silver coins
        y = 0.90 - i * 0.032
        S(cv, union(rect(0.66, y - 0.02, 0.86, y), ell(0.76, y - 0.02, 0.10, 0.03), ell(0.76, y, 0.10, 0.03) * band(y, 9)), hgrad('#f4f6f8', '#8a9098', 0.66, 0.86), bv=0.006, gl=0.8, sh=0.35)
    S(cv, ell(0.76, 0.90 - 5 * 0.032 - 0.02, 0.10, 0.03), '#e8ecf0', bv=0.008, gl=0.8, sh=0)
    D(cv, ell(0.76, 0.90 - 5 * 0.032 - 0.02, 0.05, 0.014), '#b8bec6')


@building(ERA, 'interior', horizon=0.82)
def hz_burial_club(cv):
    cv.fill(vgrad('#3a1e14', '#2a160e', 0.0, 1.0))
    wall = rect(XL, 0.0, XR, 0.82)
    cv.over(vgrad('#a8482e', '#7a2e1c', 0.0, 0.82), wall)
    cv.over('#5a2014', lines([((XL, y), (XR, y)) for y in np.arange(0.02, 0.82, 0.026)], mw(0.006, 0.002)) * wall * 0.45)
    rng = cv.rng
    for j, y in enumerate((0.10, 0.34, 0.58)):                                 # rows of niches, ash urns in them
        for i, x in enumerate(np.arange(0.12 + 0.07 * (j % 2), 0.95, 0.26)):
            D(cv, rarch(x, y + 0.04, 0.14, y + 0.17), '#1e0e08', depth=-1)
            D(cv, rect(x - 0.09, y + 0.17, x + 0.09, y + 0.19), '#c8b8a0')
            for k in (-1, 1):
                S(cv, union(ell(x + k * 0.032, y + 0.145, 0.026, 0.025), ell(x + k * 0.032, y + 0.115, 0.014, 0.006)), '#9a7a5a', bv=0.006, gl=0.3, sh=0.2)
            if (i + j) % 2 == 0:
                oil_lamp(cv, x - 0.01, y + 0.09, 0.03)
    lightpool(cv, 0.5, 0.5, 0.7, '#ffb040', 0.30)
    S(cv, rect(XL, 0.80, XR, 1.02), vgrad('#6a5a48', '#3a3028', 0.8, 1.0), bv=0.0, gl=0.0, sh=0.0, ol=0.0)
    chest = rect(0.28, 0.72, 0.72, 0.95)                                       # the club's strongbox
    S(cv, union(chest, ell(0.50, 0.72, 0.22, 0.05) * band(-9, 0.72)), vgrad('#8a5a30', '#4a2a14', 0.66, 0.95), bv=0.012, gl=0.4, sh=0.45)
    D(cv, union(rect(0.33, 0.68, 0.37, 0.95), rect(0.63, 0.68, 0.67, 0.95), rect(0.28, 0.80, 0.72, 0.83)), '#4a4e56')
    S(cv, rrect(0.47, 0.78, 0.53, 0.86, 0.008), '#d8b04a', bv=0.006, gl=0.8, sh=0.2)
    D(cv, ell(0.50, 0.815, 0.008, 0.012), '#2a1a08', depth=-1)


@building(ERA, 'town', tod='noon', horizon=0.34)
def hz_tesserae_cutters_yard(cv):
    S(cv, rect(XL, 0.12, XR, 0.36), vgrad('#e8d4ac', '#c4a878', 0.12, 0.36), bv=0.004, gl=0.1, sh=0.2)
    S(cv, rect(XL, 0.36, XR, 1.02), vgrad('#c8b08a', '#a08a64', 0.36, 1.0), bv=0.0, gl=0.0, sh=0.0, ol=0.0)
    rng = cv.rng
    cols = ('#c8302a', '#e0a83a', '#f4f0e6', '#1e1c1c', '#3a7a5a')

    def cubes(cx, cy, rx, ry, cs, n, sz):
        for _ in range(n):
            a, r = rng.random() * 2 * math.pi, math.sqrt(rng.random())
            x, y = cx + math.cos(a) * rx * r, cy + math.sin(a) * ry * r
            c = cs[int(rng.integers(len(cs)))]
            S(cv, rot(rect(x - sz / 2, y - sz / 2, x + sz / 2, y + sz / 2), rng.random() * 60, x, y), c, bv=sz * 0.25, gl=0.4, sh=0.15, ol=0.5)
    for (bx, by, r, cs) in ((0.18, 0.50, 0.12, ('#c8302a', '#b8281e')), (0.82, 0.50, 0.12, ('#e0a83a', '#d89830')),
                            (0.15, 0.84, 0.13, ('#f4f0e6', '#e8e4da')), (0.85, 0.84, 0.13, ('#1e1c1c', '#2e2a28'))):
        S(cv, union(ell(bx, by + r * 0.55, r, r * 0.35), rect(bx - r, by, bx + r, by + r * 0.55)), vgrad('#d8b878', '#8a6a3a', by, by + r), bv=0.012, gl=0.3, sh=0.4)
        cv.over('#7a5a2a', lines([((bx - r, y), (bx + r, y)) for y in np.arange(by + 0.02, by + r * 0.8, 0.025)], mw(0.006, 0.002)) * union(ell(bx, by + r * 0.55, r, r * 0.35), rect(bx - r, by, bx + r, by + r * 0.55)) * 0.5)
        S(cv, ell(bx, by, r, r * 0.33), '#4a3a24', bv=0.006, gl=0.1, sh=0)
        cubes(bx, by - 0.01, r * 0.85, r * 0.26, cs, 26, mw(0.034, 0.016))
    cubes(0.50, 0.92, 0.30, 0.06, cols, 30, mw(0.03, 0.014))
    S(cv, union(rect(0.36, 0.56, 0.64, 0.80), ell(0.50, 0.56, 0.14, 0.04)), hgrad('#a89c88', '#6a6050', 0.36, 0.64), bv=0.012, gl=0.2, sh=0.45)   # the cutting block
    S(cv, poly([(0.46, 0.56), (0.50, 0.47), (0.54, 0.56)]), '#9aa0a8', bv=0.006, gl=0.8, sh=0.2)
    thin(cv, line([(0.60, 0.70), (0.76, 0.36)], mw(0.022, 0.008)), '#7a5a34', sh=0.35)                              # the mosaicist's hammer
    S(cv, rot(rrect(0.66, 0.31, 0.86, 0.37, 0.01), -18, 0.76, 0.34), hgrad('#c8ccd2', '#5a5e66', 0.66, 0.86), bv=0.01, gl=0.8, sh=0.3)
    cubes(0.50, 0.53, 0.05, 0.015, cols, 6, mw(0.03, 0.014))


@building(ERA, 'coast', tod='dusk', horizon=0.56, water='#3a4a78', clouds=0.0)
def hz_fishermens_lookout(cv):
    cv.over(vgrad('#6a1e3a', '#f0603a', 0.0, 0.56), band(-1, 0.56))
    cv.glow(ell(0.30, 0.54, 0.09, 0.06), '#ffd070', 0.12, 0.9)
    cv.over('#ffe8a0', ell(0.30, 0.55, 0.06, 0.05) * band(-9, 0.56))
    cv.add('#ff9a5a', blur(rect(0.18, 0.57, 0.42, 0.75), 0.02) * band(0.57, 0.75) * 0.35)
    for (x, y, s) in ((0.20, 0.18, 0.08), (0.55, 0.26, 0.11), (0.80, 0.12, 0.07)):
        cv.over('#c84a4a', blur(ell(x, y, s, s * 0.18), 0.02) * 0.6)
    head = poly([(0.38, 1.02), (0.46, 0.80), (0.58, 0.70), (0.74, 0.66), (0.86, 0.62), (0.98, 0.64), (XR, 0.66), (XR, 1.02)])
    S(cv, head, vgrad('#7a6a64', '#3a3230', 0.6, 1.0), bv=0.02, gl=0.2, sh=0.3)
    tex(cv, head, 0.25, 30)
    cv.over('#2a2422', lines([((0.50, 0.86), (0.62, 0.80)), ((0.70, 0.90), (0.84, 0.82)), ((0.88, 0.78), (0.96, 0.74))], mw(0.008, 0.003)) * head * 0.6)
    hut = union(rect(0.72, 0.50, 0.97, 0.66), poly([(0.70, 0.51), (0.85, 0.46), (0.99, 0.51)]))   # a dry-stone shelter with slab roof
    S(cv, hut, vgrad('#9a8c82', '#5a524c', 0.46, 0.66), bv=0.01, gl=0.2, sh=0.4)
    cv.over('#3a3430', lines([((0.72, y), (0.97, y)) for y in (0.55, 0.60)] + [((x, 0.50), (x, 0.66)) for x in (0.78, 0.86, 0.93)], mw(0.006, 0.002)) * hut * 0.6)
    D(cv, rect(0.80, 0.56, 0.86, 0.66), '#1e1814', depth=-1)
    pose = dict(h=(0.01, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.05, 0.24), (0.08, 0.0)], l2=[(-0.03, 0.24), (-0.07, 0.0)],
                a1=[(0.12, 0.80), (0.06, 0.95)], a2=[(-0.05, 0.62), (-0.08, 0.47)])
    figure(cv, 0.56, 0.72, 0.38, d=-1, pose=pose, coat='#4a5a6a', legs='#3a3028', skin=SKINS[3], hat='cap', hatc='#7a5a3a', wang=80)
    for (x, y) in ((0.10, 0.62), (0.20, 0.66)):
        cv.over('#2a1e1a', poly([(x - 0.04, y), (x + 0.04, y), (x + 0.03, y + 0.012), (x - 0.03, y + 0.012)]))


def celestial_globe(cv, cx, cy, r):
    S(cv, ell(cx, cy, r, r), rgrad(cx - r * 0.4, cy - r * 0.4, r * 1.9, '#3a5ab8', '#08102e'), bv=r * 0.3, gl=0.6, sh=0.4)
    m = ell(cx, cy, r * 0.97, r * 0.97)
    cv.over('#d8b048', union(arc(cx, cy, r, r * 0.30, 0, 360, mw(0.008, 0.003)), arc(cx, cy, r * 0.30, r, 0, 360, mw(0.008, 0.003)),
                             rot(arc(cx, cy, r, r * 0.42, 0, 360, mw(0.01, 0.004)), 23, cx, cy)) * m * 0.7)
    rng = np.random.default_rng(11)
    pts = [(cx + (rng.random() - 0.5) * r * 1.6, cy + (rng.random() - 0.5) * r * 1.6) for _ in range(26)]
    pts = [p for p in pts if (p[0] - cx) ** 2 + (p[1] - cy) ** 2 < (r * 0.9) ** 2]
    cv.over('#f0d070', lines([(pts[i], pts[i + 1]) for i in range(0, len(pts) - 1, 2)] + [(pts[i], pts[i + 2]) for i in range(0, len(pts) - 2, 3)], mw(0.007, 0.0025)) * m * 0.6)
    for (x, y) in pts:
        cv.over('#fff0b0', star(x, y, mw(0.018, 0.008), 5, 0.45) * m)
    # a constellation figure: a crab's round body and claws in gold line
    cv.over('#e8c050', union(ring(cx + r * 0.25, cy + r * 0.25, r * 0.16, r * 0.12, mw(0.01, 0.004)), arc(cx + r * 0.08, cy + r * 0.10, r * 0.10, r * 0.10, 180, 330, mw(0.01, 0.004)),
                             arc(cx + r * 0.42, cy + r * 0.10, r * 0.10, r * 0.10, 210, 360, mw(0.01, 0.004))) * m * 0.85)
    cv.add('#ffffff', ell(cx - r * 0.42, cy - r * 0.45, r * 0.22, r * 0.14) * 0.25)


@building(ERA, 'workshop', horizon=0.76)
def hz_celestial_globe_workshop(cv):
    cv.add('#ffd8a0', blur(ell(0.5, 0.4, 0.5, 0.4), 0.1) * 0.25)
    S(cv, rect(XL, 0.76, XR, 0.82), vgrad('#9a6a3a', '#6a4422', 0.76, 0.82), bv=0.008, gl=0.4, sh=0.4)
    S(cv, union(rect(0.38, 0.70, 0.62, 0.76), poly([(0.45, 0.70), (0.47, 0.60), (0.53, 0.60), (0.55, 0.70)])), hgrad('#e8b860', '#7a4a1a', 0.38, 0.62), bv=0.01, gl=0.7, sh=0.4)
    cx, cy, r = 0.50, 0.36, 0.27
    S(cv, sub(ell(cx, cy, r + 0.045, r + 0.045), ell(cx, cy, r + 0.012, r + 0.012)) * band(cy - 0.02, 9), hgrad('#f0c870', '#7a4a1a', cx - r, cx + r), bv=0.01, gl=0.8, sh=0.35)
    celestial_globe(cv, cx, cy, r)
    S(cv, sub(ell(cx, cy, r + 0.04, r + 0.04), ell(cx, cy, r + 0.01, r + 0.01)) * band(-9, cy - 0.02) * band(-9, 9), hgrad('#f0c870', '#7a4a1a', cx - r, cx + r), bv=0.01, gl=0.8, sh=0.2)
    S(cv, rot(rect(cx - 0.012, cy - r - 0.07, cx + 0.012, cy + r + 0.07), -23, cx, cy) * sub(Z() + 1, ell(cx, cy, r * 0.98, r * 0.98)), '#b08030', bv=0.004, gl=0.7, sh=0.2)
    S(cv, rect(0.47, 0.66, 0.53, 0.70), '#9a6a2a', bv=0.004, gl=0.6, sh=0.2)
    thin(cv, union(line([(0.80, 0.75), (0.86, 0.60)], mw(0.012, 0.005)), line([(0.92, 0.75), (0.86, 0.60)], mw(0.012, 0.005))), '#c8a050', sh=0.3)  # dividers
    S(cv, ell(0.86, 0.60, 0.014, 0.014), '#c8a050', bv=0.004, gl=0.7, sh=0.2)


@building(ERA, 'interior', horizon=0.80)
def hz_heliocaminus(cv):
    wall = rect(XL, 0.0, XR, 0.80)
    cv.over(vgrad('#b8603e', '#8a4028', 0.0, 0.80), wall)
    cv.over('#6a2a18', lines([((XL, y), (XR, y)) for y in np.arange(0.02, 0.8, 0.03)], mw(0.006, 0.002)) * wall * 0.4)
    win = rarch(0.50, 0.30, 0.66, 0.70)                                         # the great glazed window, facing the sun
    S(cv, sub(rarch(0.50, 0.30, 0.74, 0.72), win), '#d8c8a8', bv=0.01, gl=0.3, sh=0.3)
    cv.over(vgrad('#fff4c0', '#c8e0a0', 0.0, 0.70), win)
    cv.glow(ell(0.36, 0.22, 0.06), '#fff8d0', 0.12, 0.9)
    cv.over('#fffbe8', ell(0.36, 0.22, 0.05))
    cv.over('#8ac8a0', win * 0.35)
    cv.over('#6a9a70', lines([((0.50 + 0.11 * k, 0.0), (0.50 + 0.11 * k, 0.70)) for k in (-2, -1, 0, 1, 2)] + [((0.17, y), (0.83, y)) for y in (0.26, 0.42, 0.56)], mw(0.016, 0.006)) * win)
    cv.over('#4a6a48', lines([((0.50 + 0.11 * k, 0.0), (0.50 + 0.11 * k, 0.70)) for k in (-2, -1, 0, 1, 2)] + [((0.17, y), (0.83, y)) for y in (0.26, 0.42, 0.56)], mw(0.006, 0.0025)) * win * 0.8)
    S(cv, rect(0.14, 0.70, 0.86, 0.74), '#e8dcc0', bv=0.006, gl=0.3, sh=0.3)
    fl = band(0.80, 1.02)
    cv.over(vgrad('#c8a878', '#8a6a44', 0.8, 1.0), fl)
    beam = blur(poly([(0.20, 0.72), (0.80, 0.72), (1.05, 1.02), (0.30, 1.02)]), 0.04)
    cv.add('#fff0b0', beam * 0.35)
    kline(cv, 0.24, 0.80, 0.72, 0.22, frame='#5a3420', mat='#f0e0b8', pillow='#3a6a4a')
    cv.add('#fff4c0', beam * band(0.70, 1.0) * 0.2)


@building(ERA, 'interior', horizon=0.82)
def hz_school_of_optics(cv):
    cv.fill(vgrad('#2a2a34', '#14141a', 0.0, 1.0))
    cv.over(vgrad('#3a3440', '#22202a', 0.82, 1.0), band(0.82, 1.02))
    win = rect(0.04, 0.06, 0.20, 0.30)
    cv.over('#fff4d0', win)
    cv.add('#fff0c0', blur(poly([(0.05, 0.10), (0.20, 0.06), (0.36, 0.52), (0.22, 0.62)]), 0.03) * 0.30)
    mx, my = 0.30, 0.56                                                         # the concave bronze mirror on its stand
    thin(cv, line([(mx, my), (mx + 0.02, 0.86)], mw(0.02, 0.008)), '#6a4a20', sh=0.3)
    S(cv, ell(mx + 0.02, 0.87, 0.09, 0.025), '#7a5420', bv=0.006, gl=0.5, sh=0.4)
    S(cv, rot(ell(mx, my, 0.08, 0.20), -12, mx, my), hgrad('#7a4a1a', '#f0c870', mx - 0.08, mx + 0.08), bv=0.02, gl=0.8, sh=0.4)
    D(cv, rot(ell(mx + 0.015, my, 0.055, 0.16), -12, mx, my), rgrad(mx + 0.04, my - 0.04, 0.2, '#fff8d8', '#c89a40'))
    tx, ty = 0.74, 0.46                                                         # the wax tablet on an easel, figures of rays and circles
    thin(cv, union(line([(tx - 0.10, 0.88), (tx, 0.18)], mw(0.016, 0.006)), line([(tx + 0.12, 0.88), (tx + 0.02, 0.18)], mw(0.016, 0.006))), '#6a4422', sh=0.3)
    tab = rect(tx - 0.17, ty - 0.20, tx + 0.17, ty + 0.18)
    S(cv, tab, '#6a4422', bv=0.01, gl=0.3, sh=0.4)
    wax = rect(tx - 0.145, ty - 0.175, tx + 0.145, ty + 0.155)
    D(cv, wax, vgrad('#f4d070', '#c89a3a', ty - 0.2, ty + 0.2), depth=-1)
    cv.over('#6a3e10', union(arc(tx - 0.02, ty, 0.09, 0.09, 120, 240, mw(0.01, 0.004)), lines([((tx - 0.12, ty - 0.12), (tx + 0.10, ty)), ((tx - 0.12, ty + 0.12), (tx + 0.10, ty)), ((tx - 0.12, ty), (tx + 0.12, ty))], mw(0.008, 0.003)),
                             ring(tx + 0.10, ty, 0.015, 0.015, mw(0.008, 0.003))) * wax * 0.8)
    beam = poly([(mx + 0.03, my - 0.13), (mx + 0.04, my + 0.12), (tx - 0.13, ty + 0.05), (tx - 0.13, ty - 0.03)])
    cv.add('#fff4c8', blur(beam, 0.02) * 0.55)
    cv.glow(ell(tx - 0.12, ty + 0.01, 0.03, 0.05), '#fff8e0', 0.06, 0.9)


@building(ERA, 'hall', horizon=0.78)
def hz_declamation_hall(cv):
    cv.over(vgrad('#c8483a', '#8a2a22', 0.0, 0.78), band(-1, 0.78))
    for (x0, x1) in ((0.10, 0.36), (0.64, 0.90)):
        D(cv, rect(x0, 0.10, x1, 0.46), '#2a2a2a')
        D(cv, rect(x0 + 0.02, 0.12, x1 - 0.02, 0.44), '#a83a2e')
    cv.over('#e8c890', band(0.48, 0.50))
    cv.over('#2a1a14', band(0.50, 0.78) * 0.35)
    S(cv, rect(0.30, 0.66, 0.74, 0.76), vgrad('#a8784a', '#6a4422', 0.66, 0.76), bv=0.008, gl=0.3, sh=0.4)   # the dais
    S(cv, rect(0.26, 0.74, 0.78, 0.80), vgrad('#8a5a34', '#5a361c', 0.74, 0.80), bv=0.008, gl=0.3, sh=0.4)
    figure(cv, 0.50, 0.67, 0.50, d=1, pose='raise', coat='#f4f0e6', robe='#f0ead8', skin=SKINS[1], hat='hair', hatc='#3a2a1e')
    S(cv, poly([(0.44, 0.30), (0.40, 0.64), (0.47, 0.64), (0.52, 0.32)]), '#e8e0cc', bv=0.01, gl=0.3, sh=0.2)   # the toga's fold over the shoulder
    crowd_backs(cv, 0.04, 1.0, 0.86, 0.17, cv.rng, step=0.19)


# ===================================================================================== World Wonders
def canopus(cv, s=1.0):
    """The Canopus at Tivoli in perspective: the long pool, columns and statues along its sides, the curved colonnade
    at its far end and the half-domed Serapeum behind."""
    VPx = 0.5
    far, near = 0.50, 1.02
    nw, fw = (0.86 if ICON else 0.92), 0.26
    pool = poly([(VPx - fw / 2, far), (VPx + fw / 2, far), (VPx + nw / 2, near), (VPx - nw / 2, near)])
    # the Serapeum: a brick half-dome open toward the pool
    S(cv, union(rect(0.26, 0.24, 0.74, 0.50), ell(0.50, 0.24, 0.24, 0.05)), vgrad('#c06a48', '#8a4430', 0.2, 0.5), bv=0.01, gl=0.2, sh=0.35)
    hd = rarch(0.50, 0.33, 0.30, 0.50)
    D(cv, hd, vgrad('#3a2a24', '#6a4a3a', 0.18, 0.5), depth=-1)
    cv.over('#9a6a50', union(*[arc(0.50, 0.33, 0.15 - 0.03 * k, 0.15 - 0.03 * k, 180, 360, mw(0.008, 0.003)) for k in range(4)]) * hd * 0.6)
    cv.add('#ffd8a0', blur(ell(0.5, 0.46, 0.1, 0.04), 0.02) * hd * 0.4)
    # the curved colonnade at the end: arches alternating with straight lintels
    n = 7
    for i in range(n):
        x = 0.24 + 0.52 * i / (n - 1)
        h = 0.14
        column(cv, x, far, h, 0.018)
    for i in range(n - 1):
        x0, x1 = 0.24 + 0.52 * i / (n - 1), 0.24 + 0.52 * (i + 1) / (n - 1)
        if i % 2 == 0:
            S(cv, arc((x0 + x1) / 2, far - 0.14, (x1 - x0) / 2, 0.04, 180, 360, mw(0.016, 0.006)), MARBLE, bv=0.004, gl=0.4, sh=0.2)
        else:
            S(cv, rect(x0, far - 0.155, x1, far - 0.135), MARBLE, bv=0.004, gl=0.4, sh=0.2)
    water(cv, pool, '#7adcd8', '#2a9aa8', far, near, n=12, a=0.35)
    cv.add('#ffffff', blur(poly([(0.47, far), (0.53, far), (0.56, near), (0.44, near)]), 0.03) * 0.2)
    S(cv, sub(poly([(VPx - fw / 2 - 0.03, far - 0.005), (VPx + fw / 2 + 0.03, far - 0.005), (VPx + nw / 2 + 0.12, near), (VPx - nw / 2 - 0.12, near)]), pool), '#e8e0cc', bv=0.004, gl=0.3, sh=0.0, ol=0.4)
    # the columns and statues along the long sides, receding to the far end
    for k in (-1, 1):
        for t in np.linspace(0.0, 1.0, 6 if ICON else 8):
            tt = t ** 1.6
            y = far + (near - far) * tt
            x = VPx + k * (fw / 2 + (nw / 2 - fw / 2) * tt + 0.03 + 0.06 * tt)
            hh = 0.14 + 0.42 * tt
            if ICON and (x < 0.04 or x > 0.96):
                continue
            if int(round(t * 10)) % 2 == 0:
                column(cv, x, y, hh, 0.016 + 0.05 * tt)
            else:
                statue(cv, x, y, hh * 0.8)


def _hadrian_splash(cv):
    rng = cv.rng
    for (x0, x1, top) in ((-0.25, -0.02, 0.30), (1.00, 1.25, 0.32)):           # terraced ruins of brick and concrete
        S(cv, rect(x0, top, x1, 0.50), vgrad('#b8704e', '#7a4430', top, 0.5), bv=0.008, gl=0.2, sh=0.3)
        for x in np.arange(x0 + 0.03, x1, 0.06):
            D(cv, rarch(x, top + 0.06, 0.035, 0.48), '#4a2a1e', depth=-1)
    # the island pavilion inside its moat (the Maritime Theatre), far right
    S(cv, ell(1.13, 0.47, 0.10, 0.022), '#7adcd8', bv=0.004, gl=0.5, sh=0)
    S(cv, ell(1.13, 0.465, 0.07, 0.016), '#e8e0cc', bv=0.004, gl=0.3, sh=0)
    for x in np.linspace(1.07, 1.19, 7):
        column(cv, x, 0.465, 0.05, 0.006, cap=False)
    for (x, d) in ((-0.15, 1), (-0.05, 1), (1.05, -1), (1.18, -1)):
        figure(cv, x, 0.96, 0.16, d=d, pose='walk', coat=TOGA[int(rng.integers(6))], robe=TOGA[int(rng.integers(5))], skin=SKINS[int(rng.integers(4))])


@wonder(ERA, 'country', tod='day', horizon=0.48, ground='#7a9a50', people='none', clouds=0.2, splash=_hadrian_splash)
def hz_hadrians_villa(cv):
    cv.over('#8aa060', band(0.42, 0.52) * 0.8)
    for x in ((0.10, 0.18, 0.84, 0.92) if ICON else (-0.20, -0.10, 0.06, 0.14, 0.86, 0.94, 1.10, 1.20)):
        cypress(cv, x, 0.50, 0.30 + 0.06 * math.sin(x * 13), col='#2a4a2a')
    for x in (0.30, 0.70):
        umbrella_pine(cv, x, 0.26, 0.20)
    canopus(cv)


def _gortyn_wall(cv, cx, rx, top0, bot0, kt, kb, rng, rows):
    xs = np.linspace(cx - rx, cx + rx, 41)
    top = [(x, top0 - kt * ((x - cx) / rx) ** 2) for x in xs]
    bot = [(x, bot0 + kb * ((x - cx) / rx) ** 2) for x in xs]
    m = poly(top + bot[::-1])
    S(cv, m, vgrad('#d8d4c8', '#9a968a', top0, bot0), bv=0.01, gl=0.2, sh=0.4)
    segs = []
    for j in range(1, 5):                                                 # courses of the blocks, following the curve
        t = j / 5
        segs += [((xs[i], top[i][1] + (bot[i][1] - top[i][1]) * t), (xs[i + 1], top[i + 1][1] + (bot[i + 1][1] - top[i + 1][1]) * t)) for i in range(40)]
    for i in range(2, 40, 3):
        segs.append(((xs[i], top[i][1]), (xs[i], bot[i][1])))
    cv.over('#6a665c', lines(segs, mw(0.006, 0.002)) * m * 0.6)
    # the twelve columns of inscription: rows of carved strokes
    marks = []
    for i in range(40):
        x0_, x1_ = xs[i], xs[i + 1]
        t0, b0 = top[i][1], bot[i][1]
        hh = b0 - t0
        for k in range(rows):
            y = t0 + hh * (0.08 + 0.84 * k / rows)
            if rng.random() < 0.85:
                marks.append(((x0_ + (x1_ - x0_) * 0.1, y), (x0_ + (x1_ - x0_) * (0.5 + 0.45 * rng.random()), y)))
    cv.over('#2e2a24', lines(marks, mw(0.011, 0.0022)) * m * 0.85)
    return m


def _gortyn_splash(cv):
    rng = cv.rng
    for (x, h) in ((-0.20, 0.26), (-0.06, 0.20), (1.08, 0.24), (1.22, 0.20)):
        olive(cv, x, 0.90, h)


@wonder(ERA, 'country', tod='day', horizon=0.56, ground='#a8a070', people='none', clouds=0.15, splash=_gortyn_splash)
def hz_gortyn_code(cv):
    rng = cv.rng
    K.mountains(cv, 0.58, '#8a9ab0', n=3 if ICON else 5, height=0.18 if ICON else 0.22, snow=True)
    if not ICON:                                                                # the Roman odeon's brick arches behind
        for x in np.arange(-0.20, 1.25, 0.16):
            if 0.15 < x < 0.85:
                continue
            S(cv, rect(x, 0.30, x + 0.15, 0.62), vgrad('#c07050', '#8a4a34', 0.3, 0.62), bv=0.008, gl=0.2, sh=0.3)
            D(cv, rarch(x + 0.075, 0.40, 0.09, 0.62), '#5a3a2a', depth=-1)
        S(cv, union(rect(0.10, 0.18, 0.90, 0.36), ell(0.50, 0.36, 0.40, 0.04)), vgrad('#c07050', '#8a4a34', 0.18, 0.36), bv=0.01, gl=0.2, sh=0.35)
        D(cv, rarch(0.50, 0.30, 0.34, 0.40), '#6a4a3a', depth=-1)
    gr = band(0.56, 1.02)
    cv.over(vgrad('#b8ae84', '#8a8060', 0.56, 1.0), gr)
    if ICON:
        S(cv, rect(-0.05, 0.10, 1.05, 0.30), vgrad('#c07050', '#8a4a34', 0.1, 0.3), bv=0.008, gl=0.2, sh=0.3)
        D(cv, union(*[rarch(x, 0.20, 0.13, 0.32) for x in (0.12, 0.37, 0.63, 0.88)]), '#4a3028', depth=-1)
        olive(cv, 0.12, 0.56, 0.30)
        olive(cv, 0.90, 0.56, 0.28)
        _gortyn_wall(cv, 0.50, 0.42, 0.40, 0.80, 0.10, 0.08, rng, 6)
    else:
        _gortyn_wall(cv, 0.50, 0.52, 0.40, 0.80, 0.12, 0.10, rng, 12)
        for (x, d, c) in ((0.24, 1, '#3a6a8a'), (0.30, 1, '#c8a878'), (0.80, -1, '#8a4a3a')):
            figure(cv, x, 0.98, 0.20, d=d, pose='point' if c == '#3a6a8a' else 'stand', coat=c, legs='#3a3a40', skin=SKINS[1], hat='hair')


def _aigai_splash(cv):
    if ICON:
        return


@wonder(ERA, 'country', tod='dusk', horizon=0.42, ground='#b89a5a', people='none', clouds=0.2, splash=_aigai_splash)
def hz_palace_of_aigai(cv):
    r_ = np.random.default_rng(336)
    sun = (-0.70, 0.60, -0.39)
    cam = B3Cam((0.0, 7.6, -8.0), f=1.0, cy=0.30) if ICON else B3Cam((0.0, 6.5, -6.0), f=0.95, cy=0.36)
    LIT, SHD = '#ffe2a8', '#6a689a'
    A, Z1, HC, EH, DP = (7.0, 19.0, 5.4, 1.5, 4.0) if ICON else (11.0, 32.0, 5.0, 1.3, 5.0)                    # half width of the court, its far end, columns, entablature, depth of the halls
    # ---------------------------------------------------------------------------------------------- the evening sky, the Pierian mountains
    KS.free_sky(cv, '#4a6cb4', '#ffce8e', '#ffe9c6', horizon=0.31, clouds=0.40, shade='#b58fa8', glow_=0.25)
    cv.add('#ff9a50', np.exp(-((YN - 0.20) / 0.13) ** 2) * np.clip(0.9 - 0.75 * XN, 0, 1) * 0.34)
    far = [(XL, 0.40), (XL, 0.205), (-0.20, 0.185), (-0.13, 0.150), (-0.09, 0.158), (-0.02, 0.105), (0.03, 0.085), (0.07, 0.100), (0.12, 0.130), (0.17, 0.122), (0.24, 0.165), (0.30, 0.190), (0.36, 0.180), (0.43, 0.215),
           (0.52, 0.225), (0.60, 0.205), (0.66, 0.175), (0.71, 0.180), (0.77, 0.135), (0.83, 0.092), (0.87, 0.100), (0.93, 0.062), (0.98, 0.072), (1.05, 0.120), (1.12, 0.130), (1.20, 0.175), (XR, 0.190), (XR, 0.40)]
    fm = poly(far)
    cv.over(vgrad('#a593bd', '#cfa9a6', 0.06, 0.32), fm)
    KS.rock_face(cv, fm, 41, a=0.75, ribs=1.1, snow=0.095)
    cv.over('#ffd9ae', blur(fm, 0.004) * b3_sm(0.15, 0.33, YN) * 0.62)
    near = poly([(XL, 0.42), (XL, 0.255), (-0.16, 0.235), (-0.06, 0.225), (0.05, 0.240), (0.15, 0.262), (0.27, 0.268), (0.40, 0.285), (0.55, 0.288), (0.68, 0.272), (0.80, 0.262), (0.92, 0.238), (1.05, 0.222), (1.16, 0.236), (XR, 0.250), (XR, 0.42)])
    cv.over(vgrad('#7f8f62', '#a8a06a', 0.22, 0.34), near)
    KS.rock_face(cv, near, 12, a=0.6, ribs=0.8)
    for i in range(70):                                               # woods on the nearer slopes
        x = -0.28 + 1.56 * r_.random()
        y = 0.262 + 0.05 * r_.random()
        KS.dabs(cv, np.array([x, x - 0.003]), np.array([y, y - 0.004]), 0.010, 0.006, 0.0, np.array([C('#3f5638'), C('#6f8048')]), 0.75)
    for x, b, h in ((0.105, 0.315, 0.150), (0.137, 0.315, 0.120), (0.835, 0.315, 0.135), (0.868, 0.315, 0.165), (0.900, 0.315, 0.115), (0.395, 0.312, 0.060), (0.560, 0.312, 0.070), (0.585, 0.312, 0.052)):
        cy_ = KP.curve_m([(x, b - h), (x + 0.10 * h, b - 0.62 * h), (x + 0.135 * h, b - 0.25 * h), (x + 0.06 * h, b), (x - 0.06 * h, b), (x - 0.135 * h, b - 0.25 * h), (x - 0.10 * h, b - 0.62 * h)], 5)
        S(cv, cy_, hgrad('#6f7a3c', '#1f3428', x - 0.10 * h, x + 0.12 * h), bv=0.05 * h, gl=0.05, sh=0.1, ol=0.3)

    # ---------------------------------------------------------------------------------------------- walls, roofs
    def plaster(X, Y, Z, D_, along, l):
        c = b3_ramp(Y, (0.0, '#8a3a2c'), (1.18, '#96402f'), (1.20, '#efe2c4'), (1.42, '#f2e6cc'), (1.44, '#d9a24c'), (4.6, '#cf9546'), (6.0, '#b37c3c'))      # red dado, white band, yellow wall
        c = c * (1 + 0.05 * b3_tx(along * 0.11, Y * 0.13, 1.6, 7))[..., None]
        return c * b3_lit('#ffffff', l, LIT, '#54507a') * (0.72 + 0.28 * np.clip(1.25 - Y / 6.0, 0, 1))[..., None]

    def tiles(along, up, l, D_):
        rib = 0.5 + 0.5 * np.cos(2 * math.pi * along / 0.56)
        row = up / 0.70 - np.floor(up / 0.70)
        fine = np.clip(26.0 / D_, 0.25, 1.0)
        c = C('#c9683c') * (1 + 0.14 * (b3_hash(np.floor(along / 0.56), np.floor(up / 0.70), 5) - 0.5))[..., None]
        return c * b3_lit('#ffffff', l, LIT, SHD) * (1 - fine * (0.34 * (1 - rib) ** 2 + 0.22 * (row > 0.86)))[..., None]

    def entab(along, Y, D_, l, gap):
        """architrave, red fillet, blue triglyphs between painted metopes, cornice"""
        y = Y - HC
        c = np.where((y < 0.52)[..., None], C('#f3e8d0'), C('#efe2c6'))
        c = np.where(((y > 0.52) & (y < 0.60))[..., None], C('#b23a28'), c)
        a = along / (gap / 2)
        a = np.abs(a - np.round(a)) * (gap / 2)
        t = (y > 0.60) & (y < 1.08)
        tri = t & (a < 0.22)
        c = np.where(tri[..., None], C('#2f4f94') * (0.80 + 0.35 * (np.cos(a * 2 * math.pi / 0.147) > -0.3))[..., None], c)
        c = np.where((t & (a >= 0.22))[..., None], C('#f0dcb4') - 0.10 * b3_sm(0.10, 0.02, np.abs(np.hypot(a - 0.61, y - 0.84) - 0.13))[..., None], c)
        c = c * (1 - 0.45 * b3_sm(1.00, 1.09, y) * (y < 1.10))[..., None]
        return c.astype(np.float32) * b3_lit('#ffffff', l, LIT, SHD)

    gx, gz, cr = (14.0 / 5, 2.9, 0.62) if ICON else (22.0 / 9, 2.6, 0.43)
    # the floor of the court: slabs in the sun, the long shadow of the left hall with the spikes of its roof edge
    M = b3_mosaic()
    MZ, MR = (9.6, 6.2) if ICON else (15.2, 6.0)
    kM = M.shape[0] / (2 * MR)

    def floor(X, Y, Z, D_):
        tn, jt = b3_blocks(X, Z, 2.1, 1.35, 3, 0.05 + 0.0015 * D_)
        c = C('#e3c79a') * (0.90 + 0.17 * tn + 0.05 * b3_tx(X * 0.07, Z * 0.07, 1.5, 9))[..., None] * (1 - 0.30 * jt)[..., None]
        ins = (np.abs(X) < MR - 0.02) & (np.abs(Z - MZ) < MR - 0.02)
        dz = D_ * D_ / (cam.f * U * float(cam.e[1]))                                # metres of floor in one row of pixels
        g = 0
        for o in (-0.4, -0.2, 0.0, 0.2, 0.4):
            g = g + b3_look(M, (X + MR) * kM, (MR + MZ - (Z + o * dz)) * kM) / 5
        peb = 0.90 + 0.22 * b3_hash(np.floor(X / 0.10), np.floor(Z / 0.10), 2) * np.clip(18.0 / D_, 0, 1)
        c = np.where(ins[..., None], g * peb[..., None] * (1 + 0.05 * b3_tx(X * 0.1, Z * 0.1, 1.5, 11))[..., None], c)
        edge = (-4.6 if ICON else -5.4) + 0.30 * np.abs(((Z / 1.3) % 1.0) - 0.5)
        l = b3_sm(-0.22, 0.22, X - edge) * (1.0 if ICON else b3_sm(3.6, 4.4, Z))
        g2 = np.exp(-((X - 3.0) / 9.0) ** 2) * 0.12                     # the pale glare of the evening sun
        return c * b3_lit('#ffffff', l, LIT, '#69669a') + C('#ffd08a') * (g2 * l)[..., None]
    cam.paint(cv, [(-A, 0, 0.6), (A, 0, 0.6), (A, 0, Z1), (-A, 0, Z1)], floor)

    def side_hall(sd):
        """the hall on the left (sd = -1, in its own shade) or on the right (sd = 1, in the sun)"""
        l = 1.0 if sd > 0 else 0.0
        zs = np.arange(5.4, Z1 - 0.4, gz)
        cam.paint(cv, [(sd * (A + DP), 0, 2), (sd * (A + DP), 0, Z1 + DP), (sd * (A + DP), HC + 0.3, Z1 + DP), (sd * (A + DP), HC + 0.3, 2)],
                  lambda X, Y, Z, D_: plaster(X, Y, Z, D_, Z, 0.10 + (0.16 if sd < 0 else 0.10) * np.exp(-Y / 1.6) + 0.95 * (sd > 0) * b3_sm(0.75, 0.35, Y) * (np.abs((Z - 4.0) / gz - np.round((Z - 4.0) / gz)) > 0.17)))
        for z in (12.0, 19.8, 27.6):                                    # doors to the banqueting rooms: dark, one with lamplight
            cam.paint(cv, [(sd * (A + DP - 0.02), 0, z), (sd * (A + DP - 0.02), 0, z + 1.9), (sd * (A + DP - 0.02), 3.3, z + 1.9), (sd * (A + DP - 0.02), 3.3, z)], '#efe0bd' if sd > 0 else '#a59ab0')
            cam.paint(cv, [(sd * (A + DP - 0.04), 0, z + 0.22), (sd * (A + DP - 0.04), 0, z + 1.68), (sd * (A + DP - 0.04), 3.08, z + 1.68), (sd * (A + DP - 0.04), 3.08, z + 0.22)],
                      lambda X, Y, Z, D_: b3_ramp(Y, (0.0, '#ffb452'), (1.4, '#b85e26'), (3.0, '#3a1e18')))
        cam.paint(cv, [(sd * A, 0.32, 2), (sd * (A + DP), 0.32, 2), (sd * (A + DP), 0.32, Z1), (sd * A, 0.32, Z1)],
                  lambda X, Y, Z, D_: b3_lit('#d8bd92', l * b3_sm(3.2, 1.6, np.abs(X) - A) * (np.abs((Z - 1.55 * 0.39 / 0.7 * (np.abs(X) - A)) / gz - 0.077 - np.round(Z / gz - 0.077)) > 0.15) + 0.12, LIT, '#5c5888'))
        cam.paint(cv, [(sd * A, 0, 2), (sd * A, 0, Z1), (sd * A, 0.32, Z1), (sd * A, 0.32, 2)], b3_lit('#efe2c6', l * 0.9, LIT, SHD).reshape(3))
        for z in zs[::-1]:
            b3_doric(cv, cam, sd * (A + 0.45), z, 0.32, HC - 0.32, cr, sun, l, LIT, '#8480a8' if sd > 0 else '#8b86ae', bn=(1, 0, 0) if sd < 0 else (-0.6, 0, -0.8))
        x0 = sd * (A + 0.02)
        cam.paint(cv, [(x0, HC, 2), (x0, HC, Z1), (sd * (A + 0.9), HC, Z1), (sd * (A + 0.9), HC, 2)], b3_lit('#e8d8b8', 0.05, LIT, '#5c5888').reshape(3))
        cam.paint(cv, [(x0, HC, 2), (x0, HC, Z1), (x0, HC + EH, Z1), (x0, HC + EH, 2)], lambda X, Y, Z, D_: entab(Z - zs[0], Y, D_, l * 0.92, gz))
        x1 = sd * (A - 0.42)
        cam.paint(cv, [(x1, HC + 1.08, 2), (x1, HC + 1.08, Z1 - 0.4), (x1, HC + EH + 0.06, Z1 - 0.4), (x1, HC + EH + 0.06, 2)], b3_lit('#f6ecd6', l, LIT, SHD).reshape(3))
        nr = np.array([-sd * 0.42, 0.91, 0.0])
        cam.paint(cv, [(x1, HC + EH, 2), (x1, HC + EH, Z1 - 0.42), (sd * (A + 5.6), HC + EH + 2.7, Z1 + 5.6), (sd * (A + 5.6), HC + EH + 2.7, 2)],
                  lambda X, Y, Z, D_: tiles(Z, (np.abs(X) - A + 0.42) * 1.10, max(0.0, float(nr @ np.array(sun))) * 1.05, D_))
        for z in np.arange(3.0, Z1 - 0.4, 0.56 * 2):                    # antefixes along the eaves
            (ax, ay), k = cam.p((x1, HC + EH, z)), cam.s((x1, HC + EH, z))
            if -0.3 < ax < 1.3:
                b3_fill(cv, [(ax - 0.10 * k, ay), (ax - 0.12 * k, ay - 0.16 * k), (ax, ay - 0.30 * k), (ax + 0.12 * k, ay - 0.16 * k), (ax + 0.10 * k, ay)], b3_lit('#e8c48a', 0.9 * l + 0.05, LIT, SHD).reshape(3))

    # ---------------------------------------------------------------------------------------------- the far hall
    cam.paint(cv, [(-A - DP, 0, Z1 + DP), (A + DP, 0, Z1 + DP), (A + DP, HC + 0.4, Z1 + DP), (-A - DP, HC + 0.4, Z1 + DP)], lambda X, Y, Z, D_: plaster(X, Y, Z, D_, X, 0.10 + 0.20 * np.exp(-Y / 1.3)))
    for x in (() if ICON else (-8.55, -3.66, 3.66, 8.55)):
        cam.paint(cv, [(x - 0.8, 0, Z1 + DP - 0.02), (x + 0.8, 0, Z1 + DP - 0.02), (x + 0.8, 3.2, Z1 + DP - 0.02), (x - 0.8, 3.2, Z1 + DP - 0.02)], lambda X, Y, Z, D_: b3_ramp(Y, (0.0, '#ffb95a'), (1.6, '#a8521f'), (3.2, '#33191a')))
    cam.paint(cv, [(-1.5, 0, Z1 + DP - 0.02), (1.5, 0, Z1 + DP - 0.02), (1.5, 4.1, Z1 + DP - 0.02), (-1.5, 4.1, Z1 + DP - 0.02)], '#f0e2c0')
    cam.paint(cv, [(-1.2, 0, Z1 + DP - 0.04), (1.2, 0, Z1 + DP - 0.04), (1.2, 3.8, Z1 + DP - 0.04), (-1.2, 3.8, Z1 + DP - 0.04)], lambda X, Y, Z, D_: b3_ramp(Y, (0.0, '#ffd27a'), (1.8, '#d8792e'), (3.8, '#4a2018')))
    cam.paint(cv, [(-A, 0.32, Z1), (A, 0.32, Z1), (A, 0.32, Z1 + DP), (-A, 0.32, Z1 + DP)], b3_lit('#d8bd92', 0.12, LIT, '#5c5888').reshape(3))
    cam.paint(cv, [(-A, 0, Z1), (A, 0, Z1), (A, 0.32, Z1), (-A, 0.32, Z1)], lambda X, Y, Z, D_: b3_lit('#efe2c6', 0.62 * b3_sm(-5.6, -5.0, X), LIT, SHD))
    for i in range(6 if ICON else 10):
        x = -A + gx * i
        b3_doric(cv, cam, x, Z1 + 0.45, 0.32, HC - 0.32, cr, sun, 1.0 if x > -9 else 0.25, LIT, '#8480a8', bn=(0, 0, -1))
    cam.paint(cv, [(-A, HC, Z1), (A, HC, Z1), (A, HC + EH, Z1), (-A, HC + EH, Z1)], lambda X, Y, Z, D_: entab(X + A, Y, D_, 0.62, gx))
    cam.paint(cv, [(-A + 0.4, HC + 1.08, Z1 - 0.42), (A - 0.4, HC + 1.08, Z1 - 0.42), (A - 0.4, HC + EH + 0.06, Z1 - 0.42), (-A + 0.4, HC + EH + 0.06, Z1 - 0.42)], b3_lit('#f6ecd6', 0.7, LIT, SHD).reshape(3))
    cam.paint(cv, [(-A + 0.42, HC + EH, Z1 - 0.42), (A - 0.42, HC + EH, Z1 - 0.42), (A + 5.6, HC + EH + 2.7, Z1 + 5.6), (-A - 5.6, HC + EH + 2.7, Z1 + 5.6)], lambda X, Y, Z, D_: tiles(X, (Z - Z1 + 0.42) * 1.10, 0.86, D_))
    for x in np.arange(-A + 1.0, A - 0.6, 1.12):
        (ax, ay), k = cam.p((x, HC + EH, Z1 - 0.42)), cam.s((x, HC + EH, Z1 - 0.42))
        b3_fill(cv, [(ax - 0.10 * k, ay), (ax - 0.12 * k, ay - 0.18 * k), (ax, ay - 0.34 * k), (ax + 0.12 * k, ay - 0.18 * k), (ax + 0.10 * k, ay)], b3_lit('#f0cf96', 0.9, LIT, SHD).reshape(3))
    # purple cloths between the columns of the far hall
    for i in ((1, 3) if ICON else (1, 3, 5, 7)):
        xa, xb = -A + gx * i + 0.34, -A + gx * (i + 1) - 0.34
        n_ = 14
        lo = [(xa + (xb - xa) * t, HC - 0.10 - 0.95 - 0.55 * math.sin(math.pi * t), Z1 + 0.40) for t in np.linspace(0, 1, n_)]
        cam.paint(cv, [(xa, HC - 0.05, Z1 + 0.40), (xb, HC - 0.05, Z1 + 0.40)] + lo[::-1],
                  lambda X, Y, Z, D_, xa=xa: b3_lit('#8e2a86', np.clip(0.55 + 0.42 * np.sin((X - xa) * 9.5 + 0.8 * (Y - 4.0) * np.sign(X - xa - 0.88)), 0, 1), '#ffdcc0', '#6a5a9a'))
        b3_ln(cv, cam.pp(lo), 0.0028, '#ffd070', 0.95)
    side_hall(-1)
    side_hall(1)
    if ICON:
        return
    for z in (13.2, 18.4, 23.6):                                      # and in the sunlit hall on the right, drawn aside at a column
        z0, z1 = z + 0.42, z + gz - 0.42
        x = A + 0.42
        nn = 12
        lo = [(x, HC - 1.0 - 2.4 * (1 - t) ** 1.7, z0 + (z1 - z0) * t) for t in np.linspace(0, 1, nn)]
        cam.paint(cv, [(x, HC - 0.02, z0), (x, HC - 0.02, z1)] + lo[::-1],
                  lambda X, Y, Z, D_, z0=z0: b3_lit('#9a2c8c', np.clip(0.62 + 0.45 * np.sin((Z - z0) * 11 + 1.1 * (HC - Y)), 0, 1), '#ffdcc0', '#5e4e92'))
        b3_ln(cv, cam.pp(lo), 0.0034, '#ffd070', 0.95)

    # ---------------------------------------------------------------------------------------------- the guests
    def shadow(X, Z, h):
        dx, dz = 0.70 / 0.60 * h, 0.39 / 0.60 * h
        if X < -5.2:
            return cv.mul(blur(ell(*cam.p((X, 0, Z)), 0.30 * cam.s((X, 0, Z)), 0.09 * cam.s((X, 0, Z))), 0.004), 0.35)
        m = b3_cam_poly(cam, [(X - 0.20, Z + 0.10), (X + 0.20, Z - 0.14), (X + dx * 0.80 + 0.20, Z + dz * 0.80 - 0.14), (X + dx, Z + dz - 0.10), (X + dx + 0.06, Z + dz + 0.10), (X + dx * 0.80 - 0.16, Z + dz * 0.80 + 0.14)])
        cv.over('#4a3866', blur(m, 0.0012) * 0.82)

    def guest(X, Z, h, *a, **k):
        shadow(X, Z, h)
        x, y = cam.p((X, 0, Z))
        b3_robed(cv, x, y, h * cam.s((X, 0, Z)), *a, lit=1.0 if X > -5.0 else 0.35, **k)

    W_, G_ = '#f4ead2', '#7fae3a'
    skn = ('#e0ad84', '#d49a6c', '#c78a5e', '#b87a50')
    guest(-3.6, 29.0, 1.75, W_, '#8e2a86', skn[0], wreath=G_, arm='out')
    guest(-1.9, 29.3, 1.72, '#d9b45a', None, skn[1], '#2a1a12', wreath=G_, arm='cup', side=-1)
    guest(5.4, 28.4, 1.75, '#7fa3c8', W_, skn[2], wreath=G_, back=True)
    guest(6.7, 28.0, 1.70, W_, '#c4572f', skn[0], wreath=G_, side=-1, arm='out')
    guest(-8.4, 24.5, 1.75, '#c9b8a0', '#6a4a8a', skn[1], wreath=G_, arm='down')
    guest(-7.2, 25.2, 1.72, '#b86a4a', None, skn[0], wreath=G_, side=-1, arm='cup')
    guest(8.4, 25.6, 1.75, W_, '#2f6f8f', skn[0], '#6a4a2a', wreath='#f2c84a', side=-1, arm='cup', mood=2)
    guest(9.5, 25.0, 1.68, '#e8c98a', '#a83a2a', skn[1], wreath=G_, side=-1, arm='down')
    guest(-0.9, 21.9, 1.62, '#ffb636', '#ffd873', skn[0], '#5a3418', wreath='#fff4d0', arm='down', trim='#8e2a86')      # the bride in saffron, the bridegroom at her side
    guest(0.2, 21.8, 1.80, W_, '#8e2a86', skn[1], '#2a1a12', wreath='#f2c84a', side=-1, arm='out', trim='#f2c84a')
    # couches with purple covers at the right, a mixing bowl, the boy with the jug, the singer with the lyre
    for X, Z in ((8.0, 19.6), (7.5, 15.9)):
        for a, b_ in ((X - 1.0, Z - 0.42), (X + 1.0, Z - 0.42), (X - 1.0, Z + 0.42), (X + 1.0, Z + 0.42)):
            cam.box(cv, (a - 0.06, a + 0.06), (0, 0.55), (b_ - 0.06, b_ + 0.06), '#c98a3a', sun, LIT, SHD)
        cv.over('#4c3f6e', blur(b3_cam_poly(cam, [(X - 0.9, Z - 0.45), (X + 1.1, Z - 0.45), (X + 1.9, Z + 0.1), (X + 1.9, Z + 0.9), (X - 0.2, Z + 0.9)]), 0.003) * 0.5)
        cam.box(cv, (X - 1.12, X + 1.12), (0.42, 0.74), (Z - 0.48, Z + 0.48), '#93308c', sun, '#ffe0c8', '#6a5a9a', tex=lambda X_, Y_, Z_, D_: 1 + 0.16 * np.sin(X_ * 13) * (Y_ < 0.735))
        cam.box(cv, (X + 0.72, X + 1.12), (0.74, 1.02), (Z - 0.44, Z + 0.44), '#f0dcae', sun, LIT, SHD)
        (x, y), s = cam.p((X + 0.55, 0.74, Z)), 1.70 * cam.s((X, 0.74, Z))
        leg = KP.tube([(x - 0.02 * s, y - 0.09 * s), (x - 0.32 * s, y - 0.12 * s), (x - 0.62 * s, y - 0.045 * s)], [0.21 * s, 0.17 * s, 0.09 * s])
        S(cv, leg, '#f2e6cc' if Z > 14 else '#4f86a0', bv=0.04 * s, gl=0.15, sh=0.3)
        KP.folds(cv, leg, [[(x - 0.05 * s, y - 0.17 * s), (x - 0.32 * s, y - 0.15 * s), (x - 0.58 * s, y - 0.05 * s)], [(x - 0.10 * s, y - 0.09 * s), (x - 0.32 * s, y - 0.08 * s), (x - 0.54 * s, y - 0.02 * s)]], 0.02 * s, 0.4)
        S(cv, KP.tube([(x, y - 0.10 * s), (x + 0.10 * s, y - 0.30 * s), (x + 0.12 * s, y - 0.40 * s)], [0.22 * s, 0.25 * s, 0.13 * s]), skn[1] if Z > 14 else '#f2e6cc', bv=0.04 * s, gl=0.15, sh=0.25)
        S(cv, KP.tube([(x + 0.03 * s, y - 0.36 * s), (x - 0.10 * s, y - 0.30 * s), (x - 0.18 * s, y - 0.42 * s)], [0.07 * s, 0.06 * s, 0.05 * s]), skn[1], bv=0.02 * s, gl=0.15, sh=0.25)
        S(cv, KP.curve_m([(x - 0.245 * s, y - 0.475 * s), (x - 0.125 * s, y - 0.475 * s), (x - 0.165 * s, y - 0.43 * s), (x - 0.185 * s, y - 0.39 * s), (x - 0.205 * s, y - 0.43 * s)], 4), '#f0c04a', bv=0.01 * s, gl=0.9, sh=0.1)
        hx, hy, hr = x + 0.115 * s, y - 0.51 * s, 0.085 * s
        b3_head(cv, hx, hy, hr, skn[0 if Z > 14 else 2], '#3a2618', 2 if Z < 14 else 1, -0.6)
        for i in range(9):
            t = -1.25 + 2.5 * i / 8
            lx, ly = hx + 1.04 * hr * math.sin(t), hy - 0.42 * hr - 0.16 * hr * math.cos(t)
            cv.over('#f2c84a' if Z < 14 else G_, KP.tube([(lx, ly), (lx + 0.20 * hr * math.sin(t), ly - 0.42 * hr)], [0.26 * hr, 0.08 * hr]))
    (x, y), k = cam.p((4.9, 0, 12.6)), cam.s((4.9, 0, 12.6))              # the bronze krater on its stand
    cv.over('#4c3f6e', blur(b3_cam_poly(cam, [(4.6, 12.5), (5.2, 12.5), (6.7, 13.4), (6.4, 13.8), (5.6, 13.6)]), 0.002) * 0.55)
    kr = KP.curve_m([(x - 0.42 * k, y - 1.25 * k), (x + 0.42 * k, y - 1.25 * k), (x + 0.33 * k, y - 1.05 * k), (x + 0.36 * k, y - 0.75 * k), (x + 0.14 * k, y - 0.42 * k), (x + 0.12 * k, y - 0.25 * k), (x + 0.30 * k, y),
                     (x - 0.30 * k, y), (x - 0.12 * k, y - 0.25 * k), (x - 0.14 * k, y - 0.42 * k), (x - 0.36 * k, y - 0.75 * k), (x - 0.33 * k, y - 1.05 * k)], 5)
    for g in (-1, 1):
        S(cv, KP.tube([(x + g * 0.36 * k, y - 0.70 * k), (x + g * 0.56 * k, y - 0.95 * k), (x + g * 0.42 * k, y - 1.30 * k)], [0.07 * k, 0.06 * k, 0.09 * k]), '#b8762a', bv=0.02 * k, gl=0.9, sh=0.2)
    S(cv, kr, hgrad('#ffd27a', '#7a4214', x - 0.4 * k, x + 0.4 * k), bv=0.07 * k, gl=0.9, sh=0.3)
    cv.over('#5a1028', ell(x, y - 1.25 * k, 0.36 * k, 0.07 * k))
    cv.over('#ffe2a0', sub(ell(x, y - 1.25 * k, 0.42 * k, 0.09 * k), ell(x, y - 1.25 * k, 0.36 * k, 0.07 * k)) * 0.9)
    guest(3.7, 12.2, 1.45, '#e8d2a4', None, skn[2], '#2a1a12', wreath=G_, arm='jug')
    guest(-7.6, 13.4, 1.76, W_, '#3f7f9a', skn[0], '#a8763a', wreath=G_, arm='lyre', mood=2)
    guest(-6.4, 15.6, 1.72, '#c4572f', None, skn[1], wreath=G_, arm='cup', side=-1)
    guest(-8.9, 15.2, 1.74, '#d8c49a', '#8e2a86', skn[2], '#8a8480', wreath=G_, arm='down', beard=True)

    for X, Z in ((-9.2, 20.6), (-6.7, 10.6)):                          # braziers in the shade of the hall
        (x, y), k = cam.p((X, 0, Z)), cam.s((X, 0, Z))
        cv.add('#ff9a3c', np.clip(1 - np.hypot((XN - x) / (3.4 * k), (YN - y) / (1.25 * k)), 0, 1) ** 1.6 * 0.55)
        for g in (-0.24, 0.02, 0.26):
            S(cv, KP.tube([(x + g * k, y + (0.05 if g == 0.02 else 0) * k), (x + 0.45 * g * k, y - 0.55 * k), (x + 0.75 * g * k, y - 1.0 * k)], [0.05 * k] * 3), '#a8682a', bv=0.02 * k, gl=0.8, sh=0.2)
        S(cv, KP.curve_m([(x - 0.36 * k, y - 1.12 * k), (x + 0.36 * k, y - 1.12 * k), (x + 0.20 * k, y - 0.90 * k), (x - 0.20 * k, y - 0.90 * k)], 4), hgrad('#ffcf7a', '#6a3a14', x - 0.3 * k, x + 0.3 * k), bv=0.04 * k, gl=0.9, sh=0.2)
        KS.flame(cv, x, y - 1.10 * k, 0.72 * k)

    # ---------------------------------------------------------------------------------------------- the parapet in front, two guests look down on the feast
    b3_fill(cv, [(XL, 0.925), (XR, 0.925), (XR, 1.02), (XL, 1.02)], lambda X, Y: b3_lit('#e8d8b8', 0.26, LIT, '#5a5686') * (0.92 + 0.10 * b3_tx(X * 0.8, Y * 0.8, 1.4, 14))[..., None])
    b3_fill(cv, [(XL, 0.905), (XR, 0.905), (XR, 0.930), (XL, 0.930)], lambda X, Y: b3_lit('#fff0d2', 0.75, LIT, '#5a5686') * (0.95 + 0.07 * b3_tx(X * 0.9, Y * 2.0, 1.4, 15))[..., None])
    cv.mul(band(0.930, 0.950) * np.clip((0.950 - YN) / 0.020, 0, 1), 0.5)
    b3_fill(cv, [(-0.12, 0.900), (0.33, 0.900), (0.30, 1.03), (-0.13, 1.03)], lambda X, Y: b3_lit('#8e2a86', np.clip(0.42 + 0.40 * np.sin(X * 78 + 1.2 * np.sin(X * 23) + 6 * (Y - 0.93)) + 0.9 * b3_sm(0.925, 0.905, Y), 0, 1), '#ffd8c0', '#4a3c7a'))
    for g, d_ in ((-0.115, -0.010), (0.325, -0.030)):
        b3_ln(cv, [(g, 0.901), (g + d_, 1.03)], 0.012, '#f2c050', 0.92)
    b3_onlooker(cv, 0.900, 0.790, 0.046, '#3f7f9c', '#e8b04a', '#4a2a18', True)
    b3_onlooker(cv, 1.105, 0.742, 0.052, '#f2e8d2', '#f4ecda', '#33201a', False)


def _hippodrome_icon(cv):
    """From above and to one side: the long U of the track, the spina with its monuments, stands full of people."""
    cv.over(vgrad('#6a7a8a', '#9aa0a0', 0.0, 0.18), band(-1, 0.18))
    S(cv, rect(-0.05, 0.12, 1.05, 1.05), vgrad('#5a6a7a', '#3a4a58', 0.1, 1.0), bv=0.0, gl=0.0, sh=0.0, ol=0.0)
    outer = union(ell(0.50, 0.24, 0.40, 0.14), rect(0.10, 0.24, 0.90, 0.98))
    inner = union(ell(0.50, 0.28, 0.30, 0.10), rect(0.20, 0.28, 0.80, 0.90))
    stands = sub(outer, inner)
    S(cv, stands, vgrad('#c8bca0', '#9a8e74', 0.1, 1.0), bv=0.01, gl=0.2, sh=0.3)
    rng = cv.rng
    dots = ells([(0.10 + 0.80 * rng.random(), 0.10 + 0.90 * rng.random(), 0.012, 0.012) for _ in range(500)])
    cv.over('#2a5ab8', dots * stands * 0.4)
    dots2 = ells([(0.10 + 0.80 * rng.random(), 0.10 + 0.90 * rng.random(), 0.012, 0.012) for _ in range(400)])
    cv.over('#2a8a3a', dots2 * stands * 0.4)
    cv.over(vgrad('#f0d088', '#c8a058', 0.2, 0.9), inner)                              # the sand track
    cv.over('#a8884a', union(*[arc(0.50, 0.28, 0.30 - 0.03 * k, 0.10 - 0.01 * k, 180, 360, mw(0.006, 0.002)) for k in (1, 2)]) * 0.5)
    S(cv, rrect(0.47, 0.36, 0.53, 0.86, 0.02), '#d8ccb0', bv=0.006, gl=0.3, sh=0.4)    # the spina
    S(cv, poly([(0.48, 0.70), (0.497, 0.38), (0.503, 0.38), (0.52, 0.70)]), hgrad('#f0b898', '#a86a50', 0.48, 0.52), bv=0.004, gl=0.4, sh=0.45)   # obelisk of Theodosius
    S(cv, rect(0.475, 0.70, 0.525, 0.75), '#e8e0cc', bv=0.004, gl=0.3, sh=0.3)
    S(cv, taper([(0.50, 0.80), (0.50, 0.66)], mw(0.022, 0.01), mw(0.014, 0.006)), hgrad('#d8a050', '#6a4418', 0.48, 0.52), bv=0.004, gl=0.7, sh=0.35)  # serpent column
    cv.over('#5a3410', lines([((0.49, y), (0.51, y - 0.01)) for y in np.arange(0.67, 0.80, 0.02)], mw(0.006, 0.002)) * 0.7)
    for (x, y, d) in ((0.34, 0.60, 1), (0.66, 0.46, -1)):                               # chariots racing
        for k in range(4):
            S(cv, ell(x - d * 0.02 * k + 0.0, y + 0.012 * k - 0.02, 0.012, 0.035), '#f4f0e8' if x < 0.5 else '#3a2a1e', bv=0.004, gl=0.3, sh=0.3)
        S(cv, ell(x, y + 0.05, 0.022, 0.016), '#2a5ab8' if x < 0.5 else '#2a8a3a', bv=0.004, gl=0.4, sh=0.3)
    S(cv, rect(0.16, 0.90, 0.84, 0.98), '#c8b894', bv=0.006, gl=0.3, sh=0.4)          # the starting gates and the gilded horses
    D(cv, union(*[rarch(0.22 + 0.08 * i, 0.93, 0.05, 0.98) for i in range(8)]), '#4a3a2a', depth=-1)
    for i in range(4):
        x = 0.41 + 0.06 * i
        S(cv, union(ell(x, 0.865, 0.028, 0.014), ell(x + 0.022, 0.845, 0.008, 0.016), rect(x - 0.02, 0.865, x - 0.012, 0.895), rect(x + 0.012, 0.865, x + 0.02, 0.895)),
          hgrad('#ffe090', '#a87a20', x - 0.03, x + 0.03), bv=0.004, gl=0.8, sh=0.3)


def _hippodrome_scene(cv):
    """Splash: from the stands, the track running across, chariots racing past the spina, the palace domes behind."""
    rng = cv.rng
    cv.over(vgrad('#5a8ac8', '#c8d8e4', 0.0, 0.30), band(-1, 0.30))
    for (x, r) in ((-0.10, 0.07), (0.04, 0.05), (0.92, 0.06), (1.10, 0.09)):          # domes of the Great Palace behind
        S(cv, rect(x - r * 1.1, 0.24, x + r * 1.1, 0.34), '#d8c8a8', bv=0.006, gl=0.2, sh=0.3)
        S(cv, ell(x, 0.24, r, r * 0.9) * band(-9, 0.24), '#a8b0b8', bv=0.01, gl=0.5, sh=0.3)
    stand = poly([(XL, 0.30), (XR, 0.30), (XR, 0.46), (XL, 0.46)])                    # the far stands, packed
    S(cv, stand, vgrad('#b8ac90', '#8a7e64', 0.3, 0.46), bv=0.0, gl=0.0, sh=0.0, ol=0.3)
    for j, y in enumerate(np.arange(0.31, 0.46, 0.022)):
        cv.over('#2a5ab8' if j % 2 else '#2a8a3a', ells([(x, y, 0.009, 0.008) for x in np.arange(XL + 0.01 * j, XR, 0.018)]) * 0.6)
        cv.over('#e8c8a0', ells([(x + 0.009, y - 0.003, 0.005, 0.005) for x in np.arange(XL + 0.01 * j, XR, 0.036)]) * 0.6)
    S(cv, rect(XL, 0.46, XR, 0.49), '#d8ccb0', bv=0.004, gl=0.3, sh=0.4)
    cv.over(vgrad('#e8c880', '#c8a058', 0.49, 1.0), band(0.49, 1.02))                   # the sand
    S(cv, rect(XL, 0.60, XR, 0.66), vgrad('#e8e0cc', '#b8ae94', 0.6, 0.66), bv=0.006, gl=0.3, sh=0.4)   # the spina
    S(cv, poly([(0.44, 0.60), (0.495, 0.10), (0.505, 0.10), (0.56, 0.60)]), hgrad('#f0c0a0', '#a86a50', 0.44, 0.56), bv=0.006, gl=0.4, sh=0.45)   # obelisk
    S(cv, poly([(0.495, 0.10), (0.50, 0.08), (0.505, 0.10)]), '#d8a080', bv=0.002, sh=0)
    cv.over('#8a4a3a', lines([((0.49, y), (0.51, y)) for y in np.arange(0.2, 0.55, 0.05)], mw(0.006, 0.0025)) * 0.5)
    S(cv, rect(0.42, 0.52, 0.58, 0.60), '#efe6d2', bv=0.006, gl=0.3, sh=0.35)
    S(cv, taper([(0.72, 0.60), (0.72, 0.36)], 0.03, 0.022), hgrad('#d8a050', '#6a4418', 0.70, 0.74), bv=0.006, gl=0.7, sh=0.35)   # serpent column
    cv.over('#5a3410', lines([((0.705, y), (0.735, y - 0.015)) for y in np.arange(0.38, 0.60, 0.025)], mw(0.006, 0.002)) * 0.7)
    for k in (-1, 0, 1):
        S(cv, ell(0.72 + k * 0.02, 0.35, 0.012, 0.008), '#a87a30', bv=0.003, gl=0.6, sh=0.2)
    S(cv, taper([(0.20, 0.60), (0.20, 0.30)], 0.05, 0.03), hgrad('#c8bcaa', '#7a7064', 0.18, 0.22), bv=0.006, gl=0.3, sh=0.35)   # the walled obelisk
    for (x, y, d, c, s) in ((0.08, 0.86, 1, '#2a5ab8', 0.34), (0.66, 0.94, 1, '#2a8a3a', 0.40), (-0.18, 0.80, 1, '#c83a2a', 0.26), (1.06, 0.78, 1, '#f0e8d0', 0.24)):
        cx_ = x
        for k in range(4):                                                     # a four-horse chariot at full gallop
            horse(cv, cx_ + s * 0.25 - k * s * 0.03, y - k * s * 0.03, s * 0.5, d=d, col=('#8a5a34', '#f0ece4', '#3a2a1e', '#a86a3a')[k], legs='gallop', head='fwd', tail='flow')
        S(cv, union(rect(cx_ - s * 0.28, y - s * 0.30, cx_ - s * 0.12, y - s * 0.14), ell(cx_ - s * 0.2, y - s * 0.08, s * 0.09, s * 0.09)), c, bv=0.008, gl=0.4, sh=0.3)
        D(cv, ring(cx_ - s * 0.2, y - s * 0.08, s * 0.07, s * 0.07, 0.004), '#3a2a1a')
        figure(cv, cx_ - s * 0.18, y - s * 0.20, s * 0.42, d=1, pose='hold', coat=c, legs=c, skin=SKINS[2], hat='helmet', hatc='#c8c8c0')
    for (x, y) in ((0.30, 0.97), (0.95, 0.99)):
        cv.over('#d8c8a0', blur(ell(x, y, 0.12, 0.03), 0.02) * 0.5)


@wonder(ERA, 'town', tod='day', horizon=0.20, ground='#c8a868', people='none', clouds=0.15)
def hz_hippodrome_of_constantinople(cv):
    if ICON:
        _hippodrome_icon(cv)
    else:
        _hippodrome_scene(cv)


def bema(cv, cx, base, w, h, col='#d8c090'):
    """The speakers' platform of the Pnyx: a block cut from the living rock with three steps on its face, the
    scarp of cut rock behind it."""
    for k in range(3):
        ww = w * (1.0 - 0.18 * k)
        y0, y1 = base - h * 0.16 * k, base - h * 0.16 * (k + 1)
        S(cv, rect(cx - ww / 2, y1, cx + ww / 2, y0), vgrad(lighten(col, 0.1), darken(col, 0.15), y1, y0), bv=0.006, gl=0.3, sh=0.35)
        D(cv, rect(cx - ww / 2, y1, cx + ww / 2, y1 + h * 0.03), lighten(col, 0.18))
    top = base - h * 0.48
    S(cv, rect(cx - w * 0.30, base - h, cx + w * 0.30, top), vgrad(lighten(col, 0.05), darken(col, 0.2), base - h, top), bv=0.008, gl=0.2, sh=0.4)
    tex(cv, rect(cx - w * 0.5, base - h, cx + w * 0.5, base), 0.2, 30)


def acropolis(cv, cx, base, s):
    hill = poly([(cx - s * 0.7, base), (cx - s * 0.48, base - s * 0.12), (cx - s * 0.30, base - s * 0.20), (cx + s * 0.34, base - s * 0.21), (cx + s * 0.52, base - s * 0.12), (cx + s * 0.75, base)])
    S(cv, hill, vgrad('#b8a07a', '#7a6a4e', base - s * 0.2, base), bv=0.01, gl=0.15, sh=0.2, ol=0.35)
    S(cv, rect(cx - s * 0.32, base - s * 0.25, cx + s * 0.36, base - s * 0.19), '#c8b890', bv=0.004, gl=0.2, sh=0.2)
    doric_temple(cv, cx - s * 0.12, cx + s * 0.22, base - s * 0.25, s * 0.18, col='#efe4cc')
    S(cv, rect(cx - s * 0.32, base - s * 0.33, cx - s * 0.22, base - s * 0.25), '#e8dcc4', bv=0.004, gl=0.2, sh=0.2)


def _pnyx_splash(cv):
    rng = cv.rng
    for j, y in enumerate(np.arange(0.68, 1.02, 0.055)):                             # citizens seated on the slope
        s = 0.05 + 0.014 * j
        crowd_backs(cv, XL + 0.03 * (j % 2), XR, y, s, rng, skip=(lambda x, y=y: 0.32 < x < 0.68 and y < 0.80), step=s * 1.05)
    figure(cv, 0.50, 0.555, 0.17, d=-1, pose='raise', coat='#f2ece0', robe='#e8dcc8', skin=SKINS[1], hat='hair')


@wonder(ERA, 'country', tod='day', horizon=0.46, ground='#a89a6a', people='none', clouds=0.2, splash=_pnyx_splash)
def hz_pnyx(cv):
    cv.over(vgrad('#2a6ab8', '#a8d0ec', 0.0, 0.46), band(-1, 0.46))
    if ICON:
        acropolis(cv, 0.68, 0.48, 0.62)
    else:
        acropolis(cv, 0.86, 0.46, 0.55)
        K.hills(cv, 0.46, '#9aa880', 0.02)
    slope = band(0.46, 1.02)
    cv.over(vgrad('#c8b080', '#8a7a52', 0.46, 1.0), slope)
    tex(cv, slope, 0.25, 30)
    rng = cv.rng
    for _ in range(18 if ICON else 40):
        x, y = XL + (XR - XL) * rng.random(), 0.5 + 0.5 * rng.random()
        S(cv, blobm(x, y, 0.02 + 0.02 * (y - 0.5), 0.012 + 0.01 * (y - 0.5), rng, 0.3, 7), '#6a7a4a', bv=0.004, gl=0.1, sh=0.2, ol=0.3)
    if ICON:
        S(cv, poly([(0.0, 0.70), (0.08, 0.52), (0.60, 0.50), (0.62, 0.70)]), vgrad('#c8b088', '#9a8660', 0.5, 0.7), bv=0.008, gl=0.2, sh=0.3)
        bema(cv, 0.34, 0.90, 0.56, 0.42)
    else:
        S(cv, rect(0.10, 0.36, 0.90, 0.60), vgrad('#c8b088', '#9a8660', 0.36, 0.6), bv=0.008, gl=0.2, sh=0.3)
        tex(cv, rect(0.10, 0.36, 0.90, 0.60), 0.25, 30)
        bema(cv, 0.50, 0.70, 0.36, 0.24)


def stud_wall(cv, x0, x1, base, h, col='#c8a878'):
    S(cv, rect(x0, base - h, x1, base), vgrad(lighten(col, 0.08), darken(col, 0.18), base - h, base), bv=0.006, gl=0.2, sh=0.35)
    cv.over(darken(col, 0.3), lines([((x0, y), (x1, y)) for y in np.arange(base - h + 0.02, base, 0.025)], mw(0.006, 0.002)) * rect(x0, base - h, x1, base) * 0.4)
    cv.over(darken(col, 0.15), union(*[rect(x, base - h - 0.012, x + 0.015, base - h) for x in np.arange(x0, x1, 0.03)]))


def gatehouse(cv, cx, base, w, h):
    """A Persian columned gatehouse: slender columns with double-bull capitals under a flat roof."""
    S(cv, rect(cx - w / 2 - 0.01, base - h - 0.04, cx + w / 2 + 0.01, base - h), '#b8946a', bv=0.006, gl=0.2, sh=0.35)
    D(cv, rect(cx - w / 2 - 0.01, base - h - 0.03, cx + w / 2 + 0.01, base - h - 0.02), '#2a5a8a')
    for x in np.linspace(cx - w / 2 + 0.01, cx + w / 2 - 0.01, 4):
        S(cv, rect(x - 0.008, base - h, x + 0.008, base), '#d8c8a8', bv=0.004, gl=0.3, sh=0.3)
        S(cv, union(ell(x - 0.014, base - h + 0.008, 0.012, 0.008), ell(x + 0.014, base - h + 0.008, 0.012, 0.008)), '#c8b088', bv=0.003, gl=0.3, sh=0.2)


def _stud_splash(cv):
    rng = cv.rng
    stud_wall(cv, -0.25, 0.30, 0.66, 0.06)
    gatehouse(cv, -0.02, 0.66, 0.14, 0.10)
    for (x, y, s, c, g) in ((0.80, 0.70, 0.12, '#7a4a28', 'gallop'), (0.94, 0.72, 0.13, '#3a2a1e', 'gallop'), (1.10, 0.71, 0.12, '#a87a4a', 'gallop'),
                            (-0.16, 0.76, 0.12, '#8a5a34', 'stand'), (0.20, 0.74, 0.10, '#c8c4bc', 'stand'), (1.18, 0.82, 0.14, '#5a3a22', 'walk')):
        horse(cv, x, y, s, d=-1 if x > 0.5 else 1, col=c, legs=g, head='fwd' if g == 'gallop' else 'high', tail='flow' if g == 'gallop' else 'hang', bridle=None)
    for (x, d, c) in ((0.06, 1, '#a83a2a'), (1.02, -1, '#2a5a8a')):
        figure(cv, x, 0.97, 0.24, d=d, pose='hold', coat=c, legs='#6a5a3a', skin=SKINS[2], hat='hood', hatc='#e8dcc0')


@wonder(ERA, 'meadow', tod='day', horizon=0.56, ground='#6a9a40', people='none', clouds=0.25, national=True, splash=_stud_splash)
def hz_royal_stud(cv):
    K.mountains(cv, 0.58, '#7a8aa8', n=3 if ICON else 6, height=0.26, snow=True)
    pl = band(0.56, 1.02)
    cv.over(vgrad('#8ab858', '#4a8a30', 0.56, 1.0), pl)
    tex(cv, pl, 0.15, 40)
    if ICON:
        A = horse(cv, 0.50, 0.92, 0.62, d=1, col='#c8c8c4', shade='#7a7a80', mane='#e8e8ec', legs='stand', head='high', tail='hang', bridle='#7a2a1a')
    else:
        A = horse(cv, 0.50, 0.92, 0.40, d=1, col='#c8c8c4', shade='#7a7a80', mane='#e8e8ec', legs='stand', head='high', tail='hang', bridle='#7a2a1a')
        P = figure(cv, 0.80, 0.95, 0.30, d=-1, pose='hold', coat='#c84a2a', legs='#4a3a2a', skin=SKINS[2], hat='hood', hatc='#f0e4c8')
        thin(cv, line([A['mouth'], P['a1'][1]], 0.004), '#5a2a1a', sh=0)
    Q = A['Q']
    rng = np.random.default_rng(5)
    u = 0.62 if ICON else 0.40
    spots = ells([(Q(a, b)[0], Q(a, b)[1], 0.028 * u, 0.022 * u) for a, b in [(-0.4 + 0.8 * rng.random(), 0.56 + 0.2 * rng.random()) for _ in range(30)]])
    cv.over('#8a8a8e', spots * ell(*Q(0.0, 0.66), 0.42 * u, 0.15 * u) * 0.55)


def hunt_panel(cv, x0, y0, x1, y1, q):
    """The mosaic of the hunter on horseback spearing a leopard, inside a geometric border; then set in tesserae."""
    w, h = x1 - x0, y1 - y0
    bd = min(w, h) * 0.12
    S(cv, rect(x0, y0, x1, y1), '#1e1a18', bv=0.0, gl=0.0, sh=0.3, ol=0.4)
    cv.over('#f2ead8', rect(x0 + bd * 0.25, y0 + bd * 0.25, x1 - bd * 0.25, y1 - bd * 0.25))
    cv.over('#1e1a18', rect(x0 + bd * 0.5, y0 + bd * 0.5, x1 - bd * 0.5, y1 - bd * 0.5))
    n = max(4, int(w / (bd * 0.9)))                                       # the border: a row of stepped squares (a simple meander)
    for i in range(n):
        x = x0 + bd * 0.5 + (w - bd) * (i + 0.5) / n
        for y in (y0 + bd * 0.75, y1 - bd * 0.75):
            cv.over('#c8903a', regpoly(x, y, bd * 0.18, 4, 45))
    m = max(3, int(h / (bd * 0.9)))
    for i in range(m):
        y = y0 + bd * 0.5 + (h - bd) * (i + 0.5) / m
        for x in (x0 + bd * 0.75, x1 - bd * 0.75):
            cv.over('#c8903a', regpoly(x, y, bd * 0.18, 4, 45))
    ix0, iy0, ix1, iy1 = x0 + bd, y0 + bd, x1 - bd, y1 - bd
    iw, ih = ix1 - ix0, iy1 - iy0
    cv.over(vgrad('#f4ecd8', '#e0d4b8', iy0, iy1), rect(ix0, iy0, ix1, iy1))
    gb = iy0 + ih * 0.92
    cv.over('#a8a070', rect(ix0, gb - ih * 0.02, ix1, gb + ih * 0.01) * 0.8)
    S(cv, blobm(ix0 + iw * 0.86, gb - ih * 0.12, iw * 0.06, ih * 0.14, cv.rng, 0.3, 7), '#3a6a3a', bv=0.004, gl=0.1, sh=0.0, ol=0.4)
    A = horse(cv, ix0 + iw * 0.36, gb, iw * 0.52, d=1, col='#b85a2a', legs='gallop', head='fwd', tail='flow', bridle='#1e1a18')
    sx, sy = A['back']
    rs = iw * 0.52 * 0.66
    P = figure(cv, sx, sy + rs * 0.40, rs, d=1, pose='ride', coat='#c8302a', legs='#e8c8a0', skin='#c8865a', hat='hair', hatc='#2a1a10', wang=10)
    hx, hy = P['a1'][1]
    tip = (ix0 + iw * 0.84, gb - ih * 0.34)
    thin(cv, line([(hx - iw * 0.10, hy - ih * 0.04), tip], mw(0.014, 0.005)), '#4a3020', sh=0.0)
    S(cv, poly([tip, (tip[0] - iw * 0.05, tip[1] - ih * 0.03), (tip[0] - iw * 0.05, tip[1] + ih * 0.02)]), '#8a8e96', bv=0.002, sh=0)
    leopard(cv, ix0 + iw * 0.80, gb - ih * 0.06, iw * 0.40, d=-1, col='#e8a030', ang=-22)
    if q:
        tesserate(cv, rect(x0, y0, x1, y1), q)


def _villa_corridor(cv):
    """Splash: the Corridor of the Great Hunt seen from the raised walkway: the long mosaic floor running away, the
    modern roof with its glazing above, visitors along the rail."""
    rng = cv.rng
    cv.fill(vgrad('#c8d8e4', '#e8e4d8', 0.0, 0.40))
    S(cv, poly([(XL, 0.0), (XR, 0.0), (XR, 0.10), (XL, 0.22)]), vgrad('#6a5a4a', '#4a3e34', 0.0, 0.22), bv=0.006, gl=0.2, sh=0.4)   # the roof
    cv.over('#e8f0f4', union(*[poly([(x, 0.02), (x + 0.10, 0.02), (x + 0.10, 0.08 - 0.08 * (x - XL) / (XR - XL) + 0.02), (x, 0.10 - 0.08 * (x - XL) / (XR - XL) + 0.02)]) for x in np.arange(XL + 0.05, XR, 0.22)]) * 0.8)
    S(cv, rect(XL, 0.20, XR, 0.42), vgrad('#d8c8a8', '#b8a480', 0.2, 0.42), bv=0.006, gl=0.2, sh=0.3)     # the back wall (old masonry)
    cv.over('#9a8a6a', lines([((XL, y), (XR, y)) for y in np.arange(0.24, 0.42, 0.04)], mw(0.006, 0.002)) * 0.4)
    for x in np.arange(XL + 0.08, XR, 0.30):
        S(cv, rect(x - 0.02, 0.20, x + 0.02, 0.42), '#c8b894', bv=0.006, gl=0.2, sh=0.3)
    floor = rect(XL, 0.42, XR, 1.02)
    cv.over('#efe6d0', floor)
    # the scenes of the floor, side by side: ship being loaded, caged beasts, ostriches, the leopard hunt
    merchant_ship(cv, -0.06, 0.66, 0.34, d=1, hull='#7a4a2a', sail='#e8dcc0')
    cv.over('#3a7aa8', rect(-0.25, 0.66, 0.16, 0.74) * 0.7)
    S(cv, rect(0.12, 0.60, 0.26, 0.70), '#8a6a3a', bv=0.004, gl=0.2, sh=0.2)
    cv.over('#3a2a1a', lines([((x, 0.60), (x, 0.70)) for x in np.arange(0.13, 0.26, 0.02)], 0.003))
    for (x, y, c) in ((0.32, 0.64, '#c8303a'), (0.40, 0.66, '#3a6a8a')):
        figure(cv, x, y + 0.08, 0.14, d=-1, pose='carry', coat=c, legs='#e0b890', skin='#b87a50', hat='hair')
    ostrich(cv, 0.98, 0.70, 0.18, d=-1)
    ostrich(cv, 1.06, 0.72, 0.16, d=-1)
    hunt_panel(cv, 0.50, 0.46, 0.86, 0.74, 0.0)
    leopard(cv, 1.16, 0.95, 0.16, d=-1, col='#e0a040', ang=0)
    A = horse(cv, -0.08, 0.98, 0.16, d=1, col='#f0ece4', legs='gallop', head='fwd', tail='flow')
    figure(cv, 0.12, 0.98, 0.16, d=1, pose='brace', coat='#c8902a', legs='#e0b890', skin='#b87a50', hat='hair', weapon_='spear', wang=20)
    for (x, y) in ((0.40, 0.92), (0.70, 0.90), (0.90, 0.96)):
        S(cv, blobm(x, y, 0.03, 0.02, rng, 0.3, 7), '#5a8a4a', bv=0.004, gl=0.1, sh=0.0, ol=0.4)
    tesserate(cv, floor, 0.008)
    cv.over('#7a6a50', band(0.42, 0.44))
    for x in np.arange(XL, XR, 0.12):                                            # the walkway rail and visitors
        S(cv, rect(x - 0.004, 0.30, x + 0.004, 0.42), '#3a3e44', bv=0.002, gl=0.4, sh=0.2)
    S(cv, rect(XL, 0.29, XR, 0.305), '#4a4e56', bv=0.003, gl=0.5, sh=0.3)
    for (x, c) in ((-0.10, '#3a6a9a'), (-0.04, '#c8503a'), (0.92, '#e8d070'), (1.12, '#4a8a5a')):
        figure(cv, x, 0.42, 0.16, d=1 if x < 0.5 else -1, pose='point' if c == '#c8503a' else 'stand', coat=c, legs='#3a3a44', skin=SKINS[int(rng.integers(4))], hat='hair')
    cv.add('#fff4d8', blur(poly([(0.2, 0.10), (0.5, 0.10), (0.7, 1.0), (0.3, 1.0)]), 0.06) * 0.15)


@wonder(ERA, 'interior', people='none', horizon=0.98)
def hz_villa_romana_del_casale(cv):
    if ICON:
        cv.fill('#1e1a18')
        hunt_panel(cv, 0.05, 0.05, 0.95, 0.95, 0.026)
    else:
        _villa_corridor(cv)


if __name__ == '__main__':
    run(__name__, ICONS, 'r17_fl', procs=3)
