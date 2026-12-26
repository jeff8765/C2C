"""Round 14 "Cavalcade" - thread NK "the Clockwork Ark" (things built to last): 4 technology icons, 10 building icons,
2 World Wonders and the capstone (icon + splash from one scene each), of content/r14/staging/NK/_work/art_NK.tsv.
Painter r14-art-t1, 2026-12-06. No digits anywhere (the foundry's date plate is struck with marks, not numbers).

    python icons_r14_nk.py [ids] --procs 4                                                         -> out/r14_nk/icon
    $env:PAINT_MODE='splash'; python icons_r14_nk.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r14_nk/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import lightpool, bez3                                     # noqa: F401
from icons_r11_wm import figure, crowd, tex, specks, blobm, smoke                # noqa: F401
from icons_r11_ph import glowline, sun                                           # noqa: F401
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


def b3_lathe(cv, cx, by, s, prof, k, fn, a=1.0, step=1.7):
    """a turned body seen a little from above: prof = (height, radius) from the foot upwards in units of s, by = ground, k = how flat its circles
    look; fn(nx, ny, nz, v, u) -> colours"""
    P = np.array(prof, float)
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    n = int(np.clip(L[-1] * s * U / step, 14, 280))
    t = np.linspace(0, L[-1], n + 1)
    V, R = np.interp(t, L, P[:, 0]), np.interp(t, L, P[:, 1])
    th = np.linspace(-math.pi / 2, math.pi / 2, 25)
    sn, cs = np.sin(th), np.cos(th)
    for i in range(n):
        dv, dr = V[i + 1] - V[i], R[i + 1] - R[i]
        d = math.hypot(dv, dr) or 1.0
        nr, nv = dv / d, -dr / d
        r0, r1, y0, y1 = R[i] * s, R[i + 1] * s, by - V[i] * s + 0.8 / U, by - V[i + 1] * s
        rm = max(0.5 * (r0 + r1), 1e-4)
        for g in ((-1, 1) if nv > 0.05 else (1,)):
            if g > 0 and nr * 0.98 + nv * k < 0:
                continue
            pts = [(cx + r0 * p, y0 + g * k * r0 * c) for p, c in zip(sn, cs)] + [(cx + r1 * p, y1 + g * k * r1 * c) for p, c in zip(sn[::-1], cs[::-1])]

            def col(X, Y):
                u = np.clip((X - cx) / rm, -1, 1)
                return fn(u * nr, np.full(u.shape, nv, np.float32), g * np.sqrt(1 - u * u) * nr, V[i], u)
            b3_fill(cv, pts, col, a)


def b3_brass(nx, ny, nz, v, u):
    e = 0.36 + 0.20 * ny + 0.70 * np.exp(-((nx + 0.52) / 0.13) ** 2) + 0.30 * np.exp(-((nx - 0.60) / 0.15) ** 2) - 0.20 * np.exp(-((nx + 0.12) / 0.20) ** 2) - 0.28 * np.abs(u) ** 5
    return b3_ramp(e, (0, '#2c1806'), (0.25, '#7a4a10'), (0.5, '#c8902c'), (0.72, '#f4cf66'), (1, '#fffce8'))


def b3_mahogany(nx, ny, nz, v, u):
    g = b3_tx(u * 0.16 + 0.4 * v, np.full(u.shape, v * 2.6), 1.2, 161) * np.clip(1.2 - np.abs(ny), 0, 1)
    e = 0.30 + 0.20 * ny + 0.60 * np.exp(-((nx + 0.54) / 0.10) ** 2) + 0.16 * np.exp(-((nx - 0.56) / 0.18) ** 2) - 0.18 * np.abs(u) ** 4 + 0.045 * g
    return b3_ramp(e, (0, '#1c0b06'), (0.28, '#5c2a14'), (0.5, '#96522a'), (0.76, '#dca068'), (1, '#fff2d8'))


def b3_sulphur(seed):
    def fn(nx, ny, nz, v, u):
        a = np.arcsin(np.clip(u, -0.999, 0.999)) * 0.10
        b = b3_tx(a + 0.13 * seed, np.full(u.shape, v * 1.5), 1.1, 162)
        c = b3_tx(a * 0.35 + 0.41 * seed, np.full(u.shape, v * 0.45), 1.5, 163)
        e = 0.44 - 0.42 * nx + 0.16 * nz + 0.14 * ny + 0.075 * b + 0.07 * c - 0.14 * np.abs(u) ** 6 + 0.30 * np.exp(-((nx + 0.50) / 0.085) ** 2) * (0.8 + 0.3 * b)
        return b3_ramp(e, (0, '#4e3204'), (0.25, '#a06a08'), (0.5, '#e2b016'), (0.72, '#f8de50'), (1, '#fffbd0'))
    return fn


def b3_leaflet(cv, x, y, s, rot, bend=0.2, tone=1.0, back=False):
    """a leaf torn from the calendar, in flight"""
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))

    def q(u, v):
        w = v + bend * (1 - (2 * u) ** 2) * 0.5
        return (x + (u * ca - w * sa) * s, y + (u * sa + w * ca) * s)
    e = [q(u, -0.60) for u in np.linspace(-0.45, 0.45, 9)] + [q(0.45, v) for v in (-0.2, 0.2)] + [q(u, 0.60 + 0.012 * (i % 2)) for i, u in enumerate(np.linspace(0.45, -0.45, 9))] + [q(-0.45, v) for v in (0.2, -0.2)]
    b3_fill(cv, e, lambda X, Y: C('#fff8e6' if not back else '#e6dcc4') * tone * np.clip(0.93 - 0.30 * ((X - x) * ca + (Y - y) * sa) / s * np.sign(bend or 1), 0.6, 1.08)[..., None])
    if not back:
        b3_fill(cv, [q(u, -0.58) for u in np.linspace(-0.43, 0.43, 9)] + [q(u, -0.34) for u in np.linspace(0.43, -0.43, 9)], C('#d0382e') * tone)
        for v, a, b in ((-0.10, -0.32, 0.32), (0.12, -0.32, 0.20), (0.34, -0.32, 0.27)):
            b3_ln(cv, [q(u, v) for u in np.linspace(a, b, 7)], 0.035 * s, '#a89a88', 0.8)
    b3_ln(cv, e[:9], 0.02 * s, '#ffffff', 0.7)


def b3_bell(cv, cx, by, s, full=True):
    """the apparatus on its turned base under the glass bell; by = the table, s = its height with the glass knob"""
    K_ = 0.150
    base = [(0.0, 0.350), (0.010, 0.372), (0.030, 0.378), (0.046, 0.366), (0.052, 0.340), (0.066, 0.330), (0.078, 0.338), (0.090, 0.352), (0.104, 0.352), (0.114, 0.340), (0.117, 0.325), (0.118, 0.0)]
    cv.over('#160a06', blur(ell(cx + 0.05 * s, by + 0.018 * s, 0.44 * s, 0.080 * s), 0.022 * s) * 0.70)
    b3_lathe(cv, cx, by, s, base, K_, b3_mahogany)
    f = 0.118
    v_ = lambda v: by - v * s
    # the glass: its outline
    vs, rs = np.array([0.105, 0.62, 0.70, 0.78, 0.85, 0.905, 0.94, 0.955]), np.array([0.290, 0.290, 0.283, 0.260, 0.216, 0.150, 0.075, 0.0])
    vv = np.linspace(0.105, 0.955, 200)
    rr = np.interp(vv, vs, rs)
    rr = np.where(vv > 0.62, 0.290 * np.sqrt(np.clip(1 - np.maximum((vv - 0.62) / 0.335, 0) ** 2.2, 0, 1)), rr)
    V = (by - YN) / s
    R_ = np.interp(V, vv, rr, left=0.290, right=0.0).astype(np.float32)
    X = (XN - cx) / s
    low = f + 0.004 - K_ * np.sqrt(np.clip(0.290 ** 2 - X * X, 0, None))
    ed = np.minimum(R_ - np.abs(X), (V - low))                                               # distance to its edge (sideways)
    m = np.clip(ed * s * U + 0.5, 0, 1) * (V < 0.956) * (V > low - 0.01)
    u = np.clip(X / np.maximum(R_, 1e-3), -1, 1)
    # what stands behind it is bent at the sides
    fr = 1 - np.sqrt(np.clip(1 - u * u, 0, 1))
    jj, ii = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    b = b3_cv2.remap(cv._own(), (jj + (cx * U + X0 - jj) * 0.34 * fr ** 1.6).astype(np.float32), ii, b3_cv2.INTER_LINEAR, borderMode=b3_cv2.BORDER_REFLECT)
    cv.img = (cv.img + (b * np.float32([0.95, 1.0, 0.99]) - cv.img) * m[..., None]).astype(np.float32)
    cv.over('#0a1a1c', ring(cx, v_(f), 0.300 * s, 0.300 * K_ * s, 0.018 * s) * 0.75)            # the groove in the wood
    # posts and cross-piece
    for g in (-1, 1):
        b3_lathe(cv, cx + g * 0.212 * s, v_(f) + 0.004 * s, s, [(0, 0.030), (0.012, 0.030), (0.018, 0.016), (0.030, 0.012), (0.33, 0.0095), (0.345, 0.016), (0.36, 0.0095), (0.640, 0.0105), (0.652, 0.019), (0.668, 0.019)], K_, b3_brass)
    S(cv, rrect(cx - 0.236 * s, v_(0.806), cx + 0.236 * s, v_(0.772), 0.010 * s), hgrad('#f2cc62', '#9a6a20', cx - 0.24 * s, cx + 0.24 * s), bv=0.010 * s, gl=0.9, sh=0.4, ol=0.6)
    cv.over('#fffbe6', rect(cx - 0.225 * s, v_(0.801), cx + 0.225 * s, v_(0.796)) * 0.75)
    for g in (-1, 1):
        b3_lathe(cv, cx + g * 0.212 * s, v_(0.804), s, [(0, 0.012), (0.012, 0.018), (0.026, 0.018), (0.038, 0.0)], K_, b3_brass)
    # the two dry piles in their coat of sulphur, a brass cap below and above, the bells
    px = 0.108
    for g in (-1, 1):
        x = cx + g * px * s
        cv.over('#120a04', blur(rect(x - 0.040 * s, v_(0.775), x + 0.075 * s, v_(0.40)), 0.014 * s) * 0.28)
        bump = [(0.0, 0.040)] + [(0.004 + 0.012 * i, 0.0555 + 0.0026 * math.sin(2.1 * i + g) + 0.0018 * math.sin(5.3 * i)) for i in range(27)] + [(0.325, 0.050)]
        b3_lathe(cv, x, v_(0.436), s, bump, K_ * 0.7, b3_sulphur(2 + g))
        for j in range(4):                                                                   # drops of sulphur that ran down
            q = x + (-0.036 + 0.024 * j) * s
            S(cv, KP.tube([(q, v_(0.475)), (q, v_(0.446 - 0.010 * ((j * 7 + g) % 3)))], [0.018 * s, 0.013 * s]), '#dca812' if j else '#f6da4c', bv=0.006 * s, gl=0.6, sh=0.1, ol=0.25)
        b3_lathe(cv, x, v_(0.756), s, [(0, 0.050), (0.004, 0.062), (0.018, 0.062), (0.022, 0.034), (0.030, 0.030)], K_ * 0.7, b3_brass)
        b3_lathe(cv, x, v_(0.440), s, [(-0.012, 0.030), (-0.008, 0.046), (0.006, 0.048), (0.010, 0.040)], K_ * 0.7, b3_brass)
        b3_lathe(cv, x, v_(0.392), s, [(0.0, 0.010), (0.040, 0.010)], K_, b3_brass)
        bell = [(0.0, 0.074), (0.004, 0.077), (0.010, 0.074), (0.020, 0.063), (0.038, 0.054), (0.062, 0.049), (0.084, 0.042), (0.100, 0.028), (0.108, 0.013), (0.118, 0.016), (0.126, 0.012), (0.132, 0.0)]
        cv.over('#2a1606', ell(x, v_(0.273), 0.073 * s, 0.017 * s))
        b3_lathe(cv, x, v_(0.276), s, bell, 0.19, b3_brass)
        cv.over('#fff6cc', KP.tube([(x - 0.066 * s, v_(0.272)), (x - 0.02 * s, v_(0.263)), (x + 0.05 * s, v_(0.266))], [0.002 * s, 0.004 * s, 0.002 * s]) * 0.8)
        cv.over('#7a4a14', KP.tube([(x - 0.050 * s, v_(0.318)), (x, v_(0.310)), (x + 0.050 * s, v_(0.318))], [0.0035 * s] * 3) * 0.65)
    # the thread, the ball: just now it strikes the bell on the right
    bx, byy = cx + 0.0125 * s, v_(0.260)
    tx, ty = cx, v_(0.775)
    r = 0.0240 * s
    for t, a in ((-0.017, 0.16), (-0.010, 0.22), (0.002, 0.30)):
        cv.over('#dfe8f0', ell(cx + t * s, byy - 0.001 * s, r) * a)
        b3_ln(cv, [(tx, ty), (cx + t * s, byy)], 0.0018 * s, '#e8e4d8', a * 0.8)
    b3_ln(cv, [(tx, ty), (bx, byy)], max(0.0032 * s, 0.0016), '#f8f2e0', 0.95)
    cv.over('#fff6cc', ell(tx, ty, 0.008 * s))
    e = np.hypot(XN - bx, YN - byy) / r
    n = np.sqrt(np.clip(1 - e * e, 0, 1))
    sp = 0.30 + 0.45 * np.clip(-0.5 * (XN - bx) / r - 0.62 * (YN - byy) / r + 0.55 * n, 0, 1) + 1.0 * np.exp(-(((XN - bx) / r + 0.36) ** 2 + ((YN - byy) / r + 0.42) ** 2) / 0.05)
    cv.over(b3_ramp(sp, (0, '#2a3038'), (0.4, '#8a98a8'), (0.75, '#e4ecf2'), (1, '#ffffff')), np.clip((1 - e) * r * U + 0.5, 0, 1))
    # the spark
    sx, sy = cx + (px - 0.070) * s, v_(0.274)
    for q, a, c in ((0.110, 0.30, '#4a8aff'), (0.045, 0.55, '#7ab8ff'), (0.017, 0.95, '#e8f6ff')):
        cv.add(c, np.exp(-((XN - sx) ** 2 + (YN - sy) ** 2) / (q * s) ** 2) * a)
    rn = np.random.default_rng(1840)
    for i in range(9):
        a = i * 0.698 + 0.25
        L = (0.020 + 0.030 * rn.random()) * s
        p = [(sx + L * t * math.cos(a) + rn.uniform(-0.12, 0.12) * L * t, sy + L * t * math.sin(a) + rn.uniform(-0.12, 0.12) * L * t) for t in (0, 0.35, 0.7, 1.0)]
        b3_ln(cv, p, np.array([0.0046, 0.0032, 0.0022, 0.0008]) * s, '#eaf6ff')
    cv.over('#ffffff', ell(sx, sy, 0.0075 * s))
    if full:
        for g in (-1, 1):                                                                    # its small voice
            for i in range(3):
                w = np.abs(YN - v_(0.32)) < 0.040 * s + 0.010 * s * i
                cv.over('#fff0b4', ring(cx + g * px * s, v_(0.32), (0.098 + 0.021 * i) * s, (0.098 + 0.021 * i) * s, 0.0042 * s) * (g * (XN - cx - g * px * s) > 0) * w * (0.55 - 0.13 * i))
    # the glass before it: bright rims, the window mirrored in it
    k = np.clip(ed * s, 0, None)
    cv.over('#0b2226', m * b3_sm(0.034, 0.010, k) * b3_sm(0.0, 0.004, k) * 0.34)
    cv.add('#cfeaf0', m * fr ** 2.2 * 0.20)
    cv.over('#f2fffc', m * b3_sm(0.0052, 0.0012, k) * (0.45 + 0.45 * b3_sm(0.2, -0.6, u)))
    cv.over('#ffe2ac', m * np.exp(-((k - 0.015) / 0.0040) ** 2) * b3_sm(0.4, 0.9, u) * 0.55)
    cv.over('#f4ffff', m * np.exp(-((k - 0.017) / 0.0034) ** 2) * b3_sm(-0.4, -0.9, u) * 0.60)
    wu, wv = (u + 0.80) / 0.32, (V + 0.05 * u - 0.40) / 0.36                                 # the panes of the window
    pane = b3_sm(0.0, 0.05, wu) * b3_sm(1.0, 0.95, wu) * b3_sm(0.0, 0.03, wv) * b3_sm(1.0, 0.97, wv) * b3_sm(0.020, 0.045, np.abs(wu - 0.5)) * b3_sm(0.010, 0.024, np.abs(wv - 0.36)) * b3_sm(0.010, 0.024, np.abs(wv - 0.70))
    cv.over('#fff8e4', m * pane * (0.20 + 0.34 * np.clip(wv, 0, 1)))
    wu, wv = (u - 0.60) / 0.16, (V - 0.24) / 0.20
    cv.over('#ffe6b8', m * b3_sm(0, 0.1, wu) * b3_sm(1, 0.9, wu) * b3_sm(0, 0.05, wv) * b3_sm(1, 0.95, wv) * b3_sm(0.03, 0.08, np.abs(wu - 0.5)) * b3_sm(0.02, 0.05, np.abs(wv - 0.5)) * 0.18)
    cv.over('#ffffff', m * np.exp(-((V - 0.875 + 0.25 * (u + 0.35) ** 2) / 0.010) ** 2) * b3_sm(-0.85, -0.45, u) * b3_sm(0.12, -0.20, u) * 0.75)
    cv.over('#eafcfa', ring(cx, v_(f + 0.004), 0.290 * s, 0.290 * K_ * s, 0.007 * s) * (YN > v_(f + 0.004)) * 0.70)
    e = np.hypot(XN - cx, YN - v_(0.978)) / (0.026 * s)                                      # the knob
    cv.over('#8fb8bc', rect(cx - 0.012 * s, v_(0.965), cx + 0.012 * s, v_(0.948)) * 0.8)
    cv.over(b3_ramp(0.35 + 0.5 * e ** 3 + 0.8 * np.exp(-((XN - cx + 0.010 * s) ** 2 + (YN - v_(0.988)) ** 2) / (0.007 * s) ** 2), (0, '#2a4a50'), (0.4, '#7fb0b4'), (0.85, '#e0f8f8'), (1, '#ffffff')), np.clip((1 - e) * 0.026 * s * U + 0.5, 0, 1) * 0.88)


def b3_listener(cv, hx, hy, r, tilt=-11):
    """a student bends down to the glass, one hand behind the ear: from the side, facing left"""
    ca, sa = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    q = lambda u, v: (hx + (u * ca - v * sa) * r, hy + (u * sa + v * ca) * r)
    p = lambda u, v: (hx + u * r, hy + v * r)                                                 # not turned with the head
    M_ = lambda P, n=6: KP.curve_m([q(*e) for e in P], n)
    N_ = lambda P, n=6: KP.curve_m([p(*e) for e in P], n)
    T_ = lambda P, w: KP.tube([q(*e) for e in P], [k * r for k in w])
    P_ = lambda P, w: KP.tube([p(*e) for e in P], [k * r for k in w])
    skin, coat, hair = '#d79d74', '#4d6b46', '#3a2114'
    cord = lambda m, a=0.30: cv.over('#1c2e1c', m * a * np.clip(np.sin((XN * 0.92 + YN * 0.38) * 2 * np.pi / (0.105 * r)), 0, 1))
    warm = lambda m, w=0.07, a=0.55, c='#ffdca0': cv.over(c, blur(np.clip(m - shift(m, w * r, 0.6 * w * r), 0, 1), 0.02 * r) * m * a)
    # the arm on the far side rests on the table
    far = P_([(-0.10, 2.50), (-0.72, 3.55), (-1.15, 4.35)], [0.85, 0.66, 0.50])
    S(cv, far, darken(coat, 0.28), bv=0.20 * r, gl=0.15, sh=0.35)
    S(cv, P_([(-1.08, 4.20), (-1.24, 4.46)], [0.50, 0.46]), '#f2ead6', bv=0.06 * r, gl=0.2, sh=0.2)
    S(cv, N_([(-1.02, 4.45), (-1.40, 4.38), (-1.85, 4.52), (-2.16, 4.72), (-2.14, 4.84), (-1.70, 4.84), (-1.10, 4.84)], 5), skin, bv=0.10 * r, gl=0.25, sh=0.3, ol=0.6)
    for a, b in (((-1.60, 4.58), (-2.10, 4.76)), ((-1.52, 4.70), (-1.98, 4.82))):
        cv.over(darken(skin, 0.45), P_([a, b], [0.02, 0.035]) * 0.6)
    # the body, bent forward
    body = N_([(0.45, 1.20), (1.00, 1.02), (1.75, 1.15), (2.50, 1.60), (3.10, 2.60), (3.20, 5.60), (-0.05, 5.60), (-0.42, 4.30), (-0.62, 3.10), (-0.40, 2.15), (0.00, 1.62)])
    S(cv, body, coat, bv=0.55 * r, gl=0.15, sh=0.45, ol=0.6)
    cord(body)
    KP.folds(cv, body, [[p(0.2, 2.6), p(0.0, 3.6), p(0.25, 5.0)], [p(0.7, 2.7), p(0.8, 3.8), p(0.9, 5.2)], [p(1.2, 1.5), p(1.9, 1.75), p(2.5, 2.4)]], 0.16 * r, 0.40)
    warm(body, 0.09, 0.50)
    # neck, scarf behind, head
    S(cv, T_([(0.28, 0.75), (0.42, 1.35), (0.62, 1.90)], [0.98, 0.98, 1.20]), darken(skin, 0.16), bv=0.25 * r, gl=0.15, sh=0.2)
    S(cv, M_([(0.15, -1.22), (0.72, -1.08), (1.12, -0.55), (1.16, 0.05), (1.00, 0.52), (0.62, 0.82), (0.30, 0.55), (0.10, -0.2)]), hair, bv=0.25 * r, gl=0.3, sh=0.2)
    face = M_([(-0.70, -0.74), (-0.83, -0.44), (-0.885, -0.18), (-0.815, -0.04), (-0.90, 0.10), (-1.105, 0.285), (-1.06, 0.375), (-0.885, 0.405), (-0.955, 0.50), (-0.865, 0.565), (-0.925, 0.645), (-0.825, 0.745), (-0.86, 0.88),
               (-0.73, 1.02), (-0.42, 1.03), (-0.10, 0.90), (0.18, 0.66), (0.55, 0.45), (0.80, 0.0), (0.72, -0.62), (0.25, -1.04), (-0.35, -1.04)], 6)
    S(cv, face, skin, bv=0.30 * r, gl=0.25, sh=0.35, ol=0.6)
    cv.over(np.clip(C(skin) * np.float32([1.10, 0.74, 0.66]), 0, 1), blur(ell(*q(-0.42, 0.36), 0.24 * r, 0.18 * r), 0.09 * r) * face * 0.65)               # cheek
    cv.over(darken(skin, 0.35), blur(M_([(-0.60, 0.98), (-0.20, 0.86), (0.16, 0.62), (0.30, 0.80), (-0.10, 1.10), (-0.60, 1.10)]), 0.04 * r) * face * 0.55)
    cv.over('#ffe2b8', blur(np.clip(face - shift(face, 0.085 * r, 0.03 * r), 0, 1), 0.022 * r) * face * 0.75)                                              # light of the window on the profile
    # eye, brow, nose, mouth
    cv.over(darken(skin, 0.30), blur(ell(*q(-0.62, 0.02), 0.17 * r, 0.12 * r), 0.04 * r) * face * 0.50)
    cv.over('#fffaf0', M_([(-0.755, 0.03), (-0.68, -0.050), (-0.56, -0.025), (-0.48, 0.045), (-0.58, 0.095), (-0.70, 0.095)], 5))
    cv.over('#4a2a14', ell(*q(-0.675, 0.030), 0.050 * r, 0.070 * r))
    cv.over('#0c0806', ell(*q(-0.685, 0.032), 0.026 * r, 0.040 * r))
    cv.over('#ffffff', ell(*q(-0.690, 0.005), 0.016 * r))
    cv.over('#24130a', T_([(-0.79, 0.02), (-0.69, -0.075), (-0.56, -0.055), (-0.46, 0.035)], [0.022, 0.050, 0.046, 0.020]))
    cv.over(darken(skin, 0.40), T_([(-0.68, -0.135), (-0.58, -0.150), (-0.47, -0.075)], [0.012, 0.026, 0.012]) * 0.7)
    cv.over(hair, T_([(-0.835, -0.215), (-0.70, -0.325), (-0.52, -0.330), (-0.38, -0.235)], [0.045, 0.085, 0.075, 0.025]) * 0.95)
    cv.over(darken(skin, 0.42), T_([(-0.985, 0.355), (-0.925, 0.315), (-0.865, 0.330)], [0.018, 0.040, 0.020]) * 0.75)
    cv.over(darken(skin, 0.28), blur(T_([(-0.86, 0.32), (-0.80, 0.42), (-0.74, 0.54)], [0.03, 0.045, 0.02]), 0.015 * r) * 0.55)
    cv.over('#b8564a', M_([(-0.955, 0.500), (-0.880, 0.480), (-0.76, 0.530), (-0.68, 0.545), (-0.76, 0.590), (-0.865, 0.640), (-0.925, 0.640), (-0.870, 0.570)], 4) * 0.85)
    cv.over('#4a1814', T_([(-0.875, 0.567), (-0.78, 0.568), (-0.665, 0.520)], [0.018, 0.030, 0.014]))
    # ear
    S(cv, M_([(0.06, 0.02), (0.14, -0.14), (0.29, -0.13), (0.35, 0.02), (0.30, 0.20), (0.21, 0.36), (0.11, 0.40), (0.08, 0.26)]), lighten(skin, 0.04), bv=0.05 * r, gl=0.25, sh=0.2, ol=0.6)
    cv.over(darken(skin, 0.42), T_([(0.13, 0.00), (0.22, -0.06), (0.27, 0.03), (0.22, 0.14), (0.15, 0.22)], [0.020, 0.032, 0.036, 0.034, 0.018]) * 0.75)
    # hair: a soft untidy crop
    rn = np.random.default_rng(7)
    top = M_([(-0.73, -0.62), (-0.78, -0.92), (-0.52, -1.24), (-0.08, -1.40), (0.42, -1.36), (0.90, -1.08), (1.18, -0.58), (1.20, 0.02), (1.02, 0.46), (0.80, 0.42), (0.60, 0.20), (0.42, -0.10), (0.30, -0.34), (0.10, -0.38), (-0.04, -0.16), (-0.12, -0.42), (-0.30, -0.66), (-0.52, -0.72)])
    S(cv, top, hair, bv=0.24 * r, gl=0.35, sh=0.25, ol=0.55)
    for i in range(70):                                                                       # locks
        a = rn.uniform(-2.75, 0.35)
        R0 = rn.uniform(0.72, 1.18)
        c = (0.18 + 0.98 * R0 * math.cos(a), -0.28 + 1.02 * R0 * math.sin(a))
        an = a + math.pi / 2 + rn.uniform(-0.55, 0.55)
        L = rn.uniform(0.14, 0.30)
        P = [q(c[0] + L * t * math.cos(an) + 0.05 * math.sin(7 * t + i), c[1] + L * t * math.sin(an) + 0.05 * math.cos(6 * t + i)) for t in np.linspace(-0.5, 0.5, 6)]
        l = float(np.clip(0.5 - 0.55 * math.cos(a) - 0.35 * math.sin(a) + rn.uniform(-0.2, 0.2), 0, 1))
        w = np.array([0.02, 0.055, 0.075, 0.075, 0.05, 0.015]) * r
        b3_ln(cv, P, w, mix('#22110a', '#7e4a28', l), 0.80)
    for (u, v, a) in ((-0.80, -0.86, 2.6), (-0.50, -1.27, 2.0), (0.62, -1.30, 0.4), (1.16, -0.72, 0.9), (1.20, 0.20, 1.6)):                                 # loose ends
        b3_ln(cv, [q(u, v), q(u + 0.12 * math.cos(a), v + 0.10 * math.sin(a) - 0.06), q(u + 0.22 * math.cos(a), v + 0.20 * math.sin(a) - 0.05)], [0.07 * r, 0.05 * r, 0.01 * r], '#5a341e')
    # round spectacles
    cv.add('#bfe0ff', ell(*q(-0.665, 0.02), 0.155 * r, 0.205 * r) * 0.10)
    cv.over('#c89a3a', ring(*q(-0.665, 0.02), 0.165 * r, 0.215 * r, 0.036 * r))
    cv.over('#fff2b8', ring(*q(-0.668, 0.016), 0.165 * r, 0.215 * r, 0.012 * r) * (XN < q(-0.66, 0)[0]) * 0.9)
    cv.over('#b88a30', T_([(-0.50, -0.02), (-0.20, -0.06), (0.10, -0.05)], [0.035, 0.030, 0.026]))
    cv.over('#eaf6ff', T_([(-0.765, 0.13), (-0.735, 0.19), (-0.68, 0.21)], [0.010, 0.030, 0.010]) * 0.8)
    # the scarf of a college
    for P, w in (([(1.05, 0.98), (0.72, 1.42), (0.18, 1.62), (-0.30, 1.50)], [0.50, 0.66, 0.66, 0.42]), ([(-0.12, 1.66), (-0.42, 2.45), (-0.38, 3.35)], [0.52, 0.56, 0.60])):
        m = P_(P, w)
        S(cv, m, '#23386a', bv=0.16 * r, gl=0.2, sh=0.4, ol=0.6)
        A = np.array(P, float)
        t = np.gradient(A, axis=0)
        t /= np.hypot(t[:, 0], t[:, 1])[:, None]
        nn = np.stack([-t[:, 1], t[:, 0]], 1)
        for o, c, ww in ((0.24, '#f2e6c8', 0.16), (-0.24, '#f2e6c8', 0.16), (0.0, '#b8323a', 0.20)):
            sm_ = P_([tuple(a + b * o * k) for a, b, k in zip(A, nn, w)], [ww * k for k in w]) * m
            cv.over(c, sm_ * 0.92)
        KP.folds(cv, m, [[p(*(a * 0.98 + b * 0.36 * k)) for a, b, k in zip(A, nn, w)], [p(*(a - b * 0.36 * k)) for a, b, k in zip(A, nn, w)]], 0.10 * r, 0.40)
        warm(m, 0.06, 0.55)
    for i in range(8):
        x = -0.66 + 0.082 * i
        cv.over(('#23386a', '#f2e6c8', '#b8323a', '#f2e6c8')[i % 4], P_([(x, 3.30), (x + 0.02 * (i % 3 - 1), 3.62)], [0.055, 0.035]))
    # the near arm, the hand cupped behind the ear
    S(cv, P_([(1.55, 2.00), (2.00, 2.75), (1.95, 3.55)], [1.15, 1.05, 0.95]), coat, bv=0.28 * r, gl=0.15, sh=0.45, ol=0.6)
    fore = P_([(2.02, 3.55), (1.50, 2.55), (0.98, 1.62)], [0.98, 0.82, 0.60])
    S(cv, fore, lighten(coat, 0.05), bv=0.24 * r, gl=0.18, sh=0.45, ol=0.6)
    cord(union(fore, P_([(1.55, 2.00), (2.00, 2.75), (1.95, 3.55)], [1.15, 1.05, 0.95])), 0.28)
    KP.folds(cv, fore, [[p(1.75, 3.35), p(1.62, 2.95), p(1.70, 2.6)], [p(1.95, 3.0), p(1.65, 2.6), p(1.42, 2.1)]], 0.13 * r, 0.42)
    warm(fore, 0.08, 0.60)
    S(cv, P_([(1.02, 1.70), (0.90, 1.47)], [0.60, 0.56]), '#f4ecd8', bv=0.08 * r, gl=0.2, sh=0.25)
    S(cv, P_([(0.66, 0.62), (0.66, 0.16), (0.46, -0.30), (0.30, -0.46)], [0.25, 0.23, 0.19, 0.13]), darken(skin, 0.10), bv=0.08 * r, gl=0.25, sh=0.25, ol=0.6)      # three fingers behind the ear, one behind the other
    q3 = P_([(0.72, 0.62), (0.75, 0.18), (0.58, -0.24), (0.43, -0.38)], [0.25, 0.23, 0.19, 0.13])
    S(cv, q3, darken(skin, 0.03), bv=0.08 * r, gl=0.25, sh=0.25, ol=0.6)
    S(cv, P_([(0.80, 0.66), (0.83, 0.26), (0.70, -0.10), (0.57, -0.22)], [0.25, 0.23, 0.18, 0.13]), lighten(skin, 0.03), bv=0.08 * r, gl=0.25, sh=0.25, ol=0.6)
    S(cv, N_([(0.70, 1.50), (0.54, 1.18), (0.50, 0.86), (0.58, 0.56), (0.78, 0.44), (0.99, 0.60), (1.06, 0.95), (1.06, 1.32), (1.02, 1.56)]), skin, bv=0.16 * r, gl=0.25, sh=0.35, ol=0.6)
    S(cv, P_([(0.88, 0.72), (0.91, 0.40), (0.81, 0.12), (0.70, 0.02)], [0.24, 0.21, 0.17, 0.12]), lighten(skin, 0.07), bv=0.08 * r, gl=0.25, sh=0.25, ol=0.6)
    S(cv, P_([(0.64, 1.05), (0.46, 0.80), (0.30, 0.62)], [0.25, 0.21, 0.15]), lighten(skin, 0.05), bv=0.07 * r, gl=0.25, sh=0.2, ol=0.6)                    # the thumb under the ear
    cv.over('#ffe2b8', blur(np.clip(q3 - shift(q3, 0.05 * r, 0.0), 0, 1), 0.015 * r) * 0.45)
    for (a, b) in (((0.66, 1.14), (0.58, 0.90)), ((0.93, 1.30), (0.96, 1.02))):
        cv.over(darken(skin, 0.38), P_([a, b], [0.02, 0.03]) * 0.4)

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05


# ===================================================================================== helpers
def tube(cv, cx, base, w, h, lit=1.0):
    """A glowing vacuum tube: glass envelope with a tipped top, the orange-lit electrodes inside, a black base and pins."""
    env = union(rrect(cx - w / 2, base - h, cx + w / 2, base - h * 0.12, w * 0.45), poly([(cx - w * 0.08, base - h), (cx, base - h - w * 0.25), (cx + w * 0.08, base - h)]))
    cv.glow(ell(cx, base - h * 0.5, w * 0.4, h * 0.3), '#ff9a30', w * 0.5, 0.8 * lit)
    S(cv, env, '#d8e8ec', bv=w * 0.2, gl=0.9, sh=0.35, ol=0.5)
    D(cv, rect(cx - w * 0.22, base - h * 0.75, cx + w * 0.22, base - h * 0.28), '#5a5e66', gl=0.5)
    cv.glow(rect(cx - w * 0.05, base - h * 0.70, cx + w * 0.05, base - h * 0.32), '#ffb040', w * 0.15, 1.0 * lit)
    cv.over('#ffe0a0', rect(cx - w * 0.03, base - h * 0.68, cx + w * 0.03, base - h * 0.34) * lit)
    cv.add('#ffffff', rect(cx - w * 0.38, base - h * 0.9, cx - w * 0.28, base - h * 0.2) * env * 0.4)
    S(cv, rrect(cx - w * 0.52, base - h * 0.14, cx + w * 0.52, base, w * 0.1), '#1e1e22', bv=w * 0.1, gl=0.4, sh=0.3)


def bathtub(x0, x1, y_top, y_floor):
    """points of the bathtub (failure-rate) curve: falling, flat, rising."""
    pts = []
    for t in np.linspace(0, 1, 40):
        y = y_floor - (y_floor - y_top) * (math.exp(-t * 14) + 0.85 * max(0, (t - 0.72) / 0.28) ** 2)
        pts.append((x0 + (x1 - x0) * t, y))
    return pts


def graph_paper(cv, x0, y0, x1, y1, ang=0.0, col='#eef4fa', ink='#7aa8d8'):
    R = (lambda m: rot(m, ang, (x0 + x1) / 2, (y0 + y1) / 2))
    S(cv, R(rect(x0, y0, x1, y1)), col, bv=0.006, gl=0.2, sh=0.4)
    g = lines([((x, y0), (x, y1)) for x in np.arange(x0 + 0.04, x1, 0.04)] + [((x0, y), (x1, y)) for y in np.arange(y0 + 0.04, y1, 0.04)], mw(0.004, 0.0015))
    cv.over(ink, R(g) * 0.55)
    return R


def screen_(cv, x0, y0, x1, y1, bg='#0a1a24'):
    S(cv, rect(x0, y0, x1, y1), '#2a2e36', bv=0.006, gl=0.4, sh=0.35)
    D(cv, rect(x0 + 0.01, y0 + 0.01, x1 - 0.01, y1 - 0.01), bg)


def bell_(cv, cx, top, w, col=BRASS):
    """A small bell, mouth down."""
    m = union(ell(cx, top + w * 0.35, w * 0.35, w * 0.35) * band(-9, top + w * 0.35), poly([(cx - w * 0.35, top + w * 0.35), (cx + w * 0.35, top + w * 0.35), (cx + w * 0.52, top + w * 0.82), (cx - w * 0.52, top + w * 0.82)]))
    S(cv, m, rgrad(cx - w * 0.2, top + w * 0.2, w * 0.9, lighten(col, 0.4), darken(col, 0.35)), bv=w * 0.12, gl=0.8, sh=0.35)
    D(cv, rect(cx - w * 0.54, top + w * 0.76, cx + w * 0.54, top + w * 0.86), darken(col, 0.15))


def truss_span(cv, x0, x1, deck, h, col='#6a7480'):
    """A Warren truss span on the deck line: chords, diagonals."""
    n = 6
    xs = np.linspace(x0, x1, n + 1)
    segs = [((x0, deck), (x1, deck)), ((x0 + (x1 - x0) / (2 * n), deck - h), (x1 - (x1 - x0) / (2 * n), deck - h))]
    for i in range(n):
        xm = (xs[i] + xs[i + 1]) / 2
        segs += [((xs[i], deck), (xm, deck - h)), ((xm, deck - h), (xs[i + 1], deck))]
    thin(cv, lines(segs, mw(0.016, 0.006)), col, sh=0.3, ol=0.5)


def drone(cv, cx, cy, s, col='#f2f4f6'):
    """A small quadcopter seen from the side: body, four arms, rotor blurs, a camera."""
    S(cv, rrect(cx - s * 0.18, cy - s * 0.06, cx + s * 0.18, cy + s * 0.06, s * 0.04), col, bv=s * 0.04, gl=0.6, sh=0.3)
    thin(cv, line([(cx - s * 0.50, cy - s * 0.04), (cx + s * 0.50, cy - s * 0.04)], mw(0.01, 0.004)), '#3a3e46', sh=0.1)
    for k in (-1, 1):
        cv.over('#c8d0d8', ell(cx + k * s * 0.50, cy - s * 0.10, s * 0.22, s * 0.035) * 0.8)
        thin(cv, line([(cx + k * s * 0.50, cy - s * 0.04), (cx + k * s * 0.50, cy - s * 0.10)], mw(0.008, 0.003)), '#3a3e46', sh=0)
    S(cv, ell(cx, cy + s * 0.10, s * 0.06, s * 0.06), '#2a2e36', bv=0.004, gl=0.6, sh=0.2)
    glowdot(cv, cx + s * 0.16, cy, s * 0.02, '#5af08a', 0.9)


def kintsugi_gear(cv, cx, cy, s, col='#9aa4b0'):
    """A gear wheel broken across and mended with a gold seam."""
    gear(cv, cx, cy, s, col=col, teeth=11, hole=0.30)
    seam = [(cx - s * 0.52, cy - s * 0.12), (cx - s * 0.22, cy - s * 0.02), (cx - s * 0.08, cy - s * 0.16), (cx + s * 0.10, cy + s * 0.04), (cx + s * 0.28, cy - s * 0.04), (cx + s * 0.52, cy + s * 0.14)]
    cv.glow(line(seam, s * 0.06), '#ffd860', s * 0.06, 0.8)
    S(cv, line(seam, max(s * 0.05, mw(0.012, 0.005))), '#f0c040', bv=s * 0.02, gl=0.9, sh=0.15, ol=0.45)


# ===================================================================================== technologies
@tech('atomic')
def hz_tech_reliability_engineering(cv):
    """The bathtub curve of failure rates on a sheet of graph paper, over one glowing vacuum tube."""
    R = graph_paper(cv, 0.08, 0.10, 0.92, 0.62, ang=4)
    cv.over('#1a1a2a', R(line(bathtub(0.14, 0.86, 0.16, 0.52), mw(0.022, 0.008))))
    cv.over('#1a1a2a', R(lines([((0.12, 0.14), (0.12, 0.58)), ((0.12, 0.58), (0.88, 0.58))], mw(0.01, 0.004))) * 0.8)
    tube(cv, 0.50, 0.92, 0.22, 0.46)


@tech('information')
def hz_tech_predictive_maintenance(cv):
    """A gear wheel with a small vibration sensor clipped to its hub, a jagged trace rising above."""
    gear(cv, 0.44, 0.62, 0.54, col='#a8b0bc', teeth=12, hole=0.28)
    S(cv, rrect(0.56, 0.52, 0.70, 0.62, 0.015), '#2a2e36', bv=0.01, gl=0.6, sh=0.35)
    glowdot(cv, 0.665, 0.545, 0.008, '#5aff8a', 0.9)
    thin(cv, line([(0.63, 0.52), (0.70, 0.40)], mw(0.008, 0.003)), '#2a2e36', sh=0.1)
    rng = cv.rng
    pts = [(0.10 + 0.80 * t, 0.30 - 0.12 * t - (0.04 + 0.10 * t) * (rng.random() - 0.5) * 2) for t in np.linspace(0, 1, 26)]
    glowline(cv, pts, mw(0.012, 0.005), '#5aff8a', core='#e8ffe8', strength=0.9)


@tech('nanotech', field='field')
def hz_tech_self_healing_materials(cv):
    """A magnified slice of polymer: a hairline crack has burst a row of tiny capsules and amber healing agent flows in."""
    cx, cy, r = 0.48, 0.48, 0.38
    S(cv, ell(cx, cy, r + 0.035, r + 0.035), '#3a3e46', bv=0.03, gl=0.6, sh=0.45)
    S(cv, ell(cx, cy, r, r), vgrad('#e8e8e4', '#b8b8b4', cy - r, cy + r), bv=0.01, gl=0.2, sh=0.0)
    lens = ell(cx, cy, r, r)
    crack = [(0.08, 0.30), (0.26, 0.40), (0.36, 0.36), (0.50, 0.50), (0.62, 0.46), (0.76, 0.60), (0.92, 0.66)]
    cv.over('#2a2a2e', line(crack, mw(0.012, 0.004)) * lens)
    cv.over('#e8a020', blur(line(crack[1:6], mw(0.03, 0.012)), 0.006) * lens * 0.8)
    for i, (x, y) in enumerate([(0.24, 0.52), (0.36, 0.56), (0.48, 0.62), (0.60, 0.62), (0.72, 0.72), (0.30, 0.26), (0.46, 0.32), (0.62, 0.32), (0.76, 0.44)]):
        burst = i in (1, 2, 3, 6, 7)
        S(cv, ell(x, y, 0.045, 0.045) * lens, '#f4f0e0' if not burst else '#e8b040', bv=0.012, gl=0.7, sh=0.25)
        if burst:
            D(cv, ell(x, y, 0.025, 0.025), '#c87a10', depth=-1)
    cv.add('#ffffff', ell(cx - 0.14, cy - 0.18, 0.10, 0.05) * 0.25)
    S(cv, taper([(0.76, 0.76), (0.92, 0.92)], 0.06, 0.07), '#2a2a2e', bv=0.02, gl=0.5, sh=0.4)


@tech('stellar')
def hz_tech_deep_time_engineering(cv):
    """A long-lived probe with a wide dish far beyond a faint, small Sun; a gold disc fixed to its side."""
    sun(cv, 0.16, 0.20, 0.02, halo=3.0)
    cx, cy = 0.56, 0.58
    S(cv, rot(rect(cx - 0.07, cy - 0.06, cx + 0.07, cy + 0.08), -15, cx, cy), '#c8ccd4', bv=0.01, gl=0.6, sh=0.4)
    thin(cv, line([(cx + 0.04, cy + 0.06), (cx + 0.30, cy + 0.26)], mw(0.012, 0.004)), '#9aa0a8', sh=0.1)
    S(cv, ell(cx + 0.31, cy + 0.27, 0.035, 0.035), '#4a4e56', bv=0.008, gl=0.5, sh=0.2)
    thin(cv, line([(cx - 0.06, cy + 0.04), (cx - 0.30, cy + 0.22)], mw(0.008, 0.003)), '#9aa0a8', sh=0.1)
    dr = 0.26
    S(cv, rot(ell(cx - 0.02, cy - 0.16, dr, dr * 0.34), -15, cx - 0.02, cy - 0.16), rgrad(cx - 0.12, cy - 0.22, dr * 1.6, '#ffffff', '#8a9098'), bv=0.03, gl=0.8, sh=0.4)
    D(cv, rot(ell(cx - 0.02, cy - 0.15, dr * 0.84, dr * 0.24), -15, cx - 0.02, cy - 0.16), '#b8bcc4')
    thin(cv, line([(cx - 0.02, cy - 0.15), (cx - 0.02, cy - 0.34)], mw(0.008, 0.003)), '#8a8e96', sh=0.1)
    S(cv, ell(cx + 0.02, cy + 0.03, 0.055, 0.055), rgrad(cx, cy + 0.01, 0.08, '#fff0a0', '#a87a1a'), bv=0.015, gl=0.9, sh=0.3)
    D(cv, ring(cx + 0.02, cy + 0.03, 0.03, 0.03, mw(0.006, 0.002)), '#c8962a')


# ===================================================================================== Atomic buildings
@building('atomic', 'lab')
def hz_life_test_laboratory(cv):
    """Long racks of small lamps and relays burning on test; the few that have failed hang dark with red tags."""
    cv.over(vgrad('#b8bcb8', '#8a8e8a', 0.0, 0.78), band(-1, 0.78))
    rng = cv.rng
    for j, y0 in enumerate((0.10, 0.36, 0.62)):
        S(cv, rect(0.06, y0, 0.94, y0 + 0.22), '#4a4e56', bv=0.008, gl=0.3, sh=0.4)
        D(cv, rect(0.08, y0 + 0.02, 0.92, y0 + 0.20), '#2a2c30', depth=-1)
        for i, x in enumerate(np.arange(0.12, 0.92, 0.08)):
            dead = rng.random() < 0.14
            if dead:
                S(cv, ell(x, y0 + 0.08, 0.025, 0.025), '#3a3a3e', bv=0.006, gl=0.5, sh=0.2)
                thin(cv, line([(x, y0 + 0.10), (x + 0.01, y0 + 0.15)], mw(0.006, 0.002)), '#e8e4dc', sh=0)
                S(cv, rot(rect(x - 0.012, y0 + 0.15, x + 0.022, y0 + 0.19), -15, x, y0 + 0.17), '#d8281e', bv=0.004, gl=0.4, sh=0.2)
            else:
                cv.glow(ell(x, y0 + 0.08, 0.02, 0.02), '#ffb040', 0.025, 0.8)
                S(cv, ell(x, y0 + 0.08, 0.022, 0.022), '#ffe8a0', bv=0.006, gl=0.8, sh=0.1)
                D(cv, rect(x - 0.015, y0 + 0.13, x + 0.015, y0 + 0.17), '#8a8e96')


@building('atomic', 'interior')
def hz_failure_analysis_laboratory(cv):
    """A magnifying glass over a snapped steel bar, its jagged fracture face catching the light."""
    S(cv, rect(XL, 0.66, XR, 0.80), '#5a5048', bv=0.008, gl=0.2, sh=0.4)
    jag = [(0.50, 0.50), (0.53, 0.54), (0.49, 0.58), (0.54, 0.62), (0.50, 0.66)]
    S(cv, poly([(0.08, 0.50)] + jag + [(0.08, 0.66)]), vgrad('#d8dce2', '#6a7078', 0.50, 0.66), bv=0.02, gl=0.7, sh=0.45)
    right = [(p[0] + 0.08, p[1] + 0.02) for p in jag]
    S(cv, poly(right + [(0.92, 0.68), (0.92, 0.52)]), vgrad('#d8dce2', '#6a7078', 0.52, 0.68), bv=0.02, gl=0.7, sh=0.45)
    face = poly([(p[0] + 0.08, p[1] + 0.02) for p in jag] + [(0.60, 0.68), (0.66, 0.64), (0.62, 0.58), (0.67, 0.54), (0.63, 0.50)])
    S(cv, face, '#b8bcc4', bv=0.004, gl=0.9, sh=0.0)
    specks(cv, face, 20, 0.004, '#f4f8ff', 1.0)
    cx, cy, r = 0.56, 0.32, 0.20
    S(cv, taper([(cx + r * 0.7, cy + r * 0.7), (0.94, 0.62)], 0.05, 0.06), '#2a2a2e', bv=0.012, gl=0.5, sh=0.4)
    S(cv, ring(cx, cy, r, r, 0.04), '#3a3e46', bv=0.01, gl=0.7, sh=0.4)
    cv.over('#d8ecf8', ell(cx, cy, r - 0.02, r - 0.02) * 0.25)
    m = ell(cx, cy, r - 0.02, r - 0.02)
    cv.over('#9aa0a8', poly([(0.40, 0.30), (0.56, 0.24), (0.52, 0.34), (0.60, 0.40), (0.50, 0.46), (0.40, 0.46)]) * m * 0.0)
    D(cv, poly([(0.48, 0.20), (0.54, 0.26), (0.49, 0.32), (0.55, 0.38), (0.50, 0.44), (0.62, 0.44), (0.67, 0.38), (0.61, 0.32), (0.66, 0.26), (0.60, 0.20)]) * m, '#c8ccd4', gl=0.9)
    specks(cv, m * poly([(0.48, 0.20), (0.66, 0.20), (0.66, 0.44), (0.48, 0.44)]), 14, 0.006, '#ffffff', 0.9)
    cv.add('#ffffff', ell(cx - r * 0.4, cy - r * 0.45, r * 0.22, r * 0.1) * 0.5)


@building('atomic', 'lab')
def hz_environmental_test_chamber(cv):
    """A round steel thermal-vacuum chamber, its heavy door swung open; a small gold-foiled satellite on a stand inside."""
    cv.over(vgrad('#c8ccd0', '#9aa0a6', 0.0, 0.80), band(-1, 0.80))
    cx, cy, r = 0.44, 0.48, 0.32
    S(cv, ell(cx, cy, r, r), rgrad(cx - 0.1, cy - 0.1, r * 1.6, '#c8ccd4', '#5a6068'), bv=0.04, gl=0.6, sh=0.45)
    D(cv, ell(cx, cy, r * 0.82, r * 0.82), vgrad('#2a3038', '#4a5058', cy - r, cy + r), depth=-1)
    cv.over('#e8f4ff', ring(cx, cy, r * 0.80, r * 0.80, mw(0.012, 0.005)) * 0.5)
    thin(cv, line([(cx, cy + r * 0.80), (cx, cy + 0.10)], mw(0.02, 0.008)), '#8a9098', sh=0.2)
    S(cv, rect(cx - 0.09, cy - 0.06, cx + 0.09, cy + 0.10), '#e8c050', bv=0.012, gl=0.8, sh=0.35)
    cv.over('#a87a1a', lines([((cx - 0.09, cy - 0.02 + k * 0.04), (cx + 0.09, cy + k * 0.04)) for k in range(4)], mw(0.006, 0.002)) * rect(cx - 0.09, cy - 0.06, cx + 0.09, cy + 0.10) * 0.6)
    for k in (-1, 1):
        S(cv, rect(cx + k * 0.10 if k > 0 else cx - 0.22, cy - 0.01, cx + 0.22 if k > 0 else cx - 0.10, cy + 0.05), '#2a4ab0', bv=0.006, gl=0.7, sh=0.3)
    S(cv, poly([(0.78, 0.18), (0.94, 0.24), (0.94, 0.76), (0.78, 0.82)]), hgrad('#9aa0a8', '#c8ccd4', 0.78, 0.94), bv=0.03, gl=0.6, sh=0.45)
    D(cv, ells([(0.86, y, 0.012, 0.012) for y in (0.30, 0.50, 0.70)]), '#5a6068')
    specks(cv, ring(cx, cy, r * 0.92, r * 0.92, 0.03), 30, 0.005, '#ffffff', 0.9)


@building('atomic', 'interior')
def hz_standards_and_derating_office(cv):
    """A thick binder of rules on the desk, a downward-sloping line drawn on its cover."""
    S(cv, rect(XL, 0.76, XR, 0.86), '#7a5a3a', bv=0.008, gl=0.3, sh=0.4)
    S(cv, rect(0.20, 0.22, 0.84, 0.78), '#f4f2ea', bv=0.01, gl=0.3, sh=0.4)
    cv.over('#c8c4b8', lines([((0.82, y), (0.84, y)) for y in np.arange(0.24, 0.78, 0.012)], mw(0.004, 0.0015)) * 0.8)
    S(cv, rect(0.16, 0.18, 0.80, 0.76), vgrad('#2a3a7a', '#141e4a', 0.18, 0.76), bv=0.02, gl=0.5, sh=0.45)
    S(cv, rect(0.12, 0.18, 0.22, 0.76), '#1a2860', bv=0.012, gl=0.5, sh=0.35)
    for y in (0.30, 0.64):
        S(cv, ell(0.17, y, 0.03, 0.03), '#c8ccd4', bv=0.008, gl=0.8, sh=0.2)
    S(cv, rect(0.32, 0.28, 0.72, 0.66), '#f4f4f0', bv=0.006, gl=0.2, sh=0.25)
    cv.over('#8a96b8', lines([((0.36, 0.32), (0.36, 0.62)), ((0.36, 0.62), (0.68, 0.62))], mw(0.008, 0.003)))
    cv.over('#c8281e', line([(0.38, 0.36), (0.50, 0.38), (0.66, 0.56)], mw(0.016, 0.006)))
    cv.over('#2a3a7a', line([(0.38, 0.44), (0.66, 0.44)], mw(0.008, 0.003)) * 0.6)


@wonder('atomic', 'hall', people='none')
def hz_oxford_electric_bell(cv):
    if ICON:
        cv.fill(b3_ramp(np.clip(0.75 - 0.9 * np.hypot(XN - 0.40, YN - 0.42), 0, 1), (0, '#101c20'), (0.5, '#25484c'), (1, '#4a7f7c')))
        cv.over(vgrad('#6a3a1e', '#2a140a', 0.86, 1.0), band(0.86, 1.02))
        b3_bell(cv, 0.515, 0.955, 0.965, full=False)
        return
    rn = np.random.default_rng(1840)
    # ------------------------------------------------------------------------------- the wall of the old laboratory, the late sun through a window
    wall = b3_ramp(0.42 + 0.05 * b3_tx(XN * 0.5, YN * 0.5, 1.7, 171) - 0.22 * np.clip(0.35 - XN, 0, 1) - 0.18 * YN, (0, '#0f2022'), (0.5, '#35585a'), (1, '#7f9c90'))
    cv._own()[:] = wall
    for y, w in ((0.565, 0.016), (0.60, 0.006)):                                               # wainscot
        S(cv, rect(XL, y, XR, y + w), '#5a341e', bv=0.004, gl=0.3, sh=0.3)
    cv.over(vgrad('#4c2a18', '#2c170d', 0.606, 0.86), band(0.606, 0.87))
    for x in np.arange(-0.29, 1.3, 0.24):
        cv.over('#1a0d07', ring(0, 0, 1, 1, 0) * 0 + np.clip(rrect(x + 0.02, 0.635, x + 0.22, 0.835, 0.006) - rrect(x + 0.026, 0.642, x + 0.214, 0.828, 0.005), 0, 1) * 0.8)
        cv.over('#8a5432', rect(x + 0.022, 0.831, x + 0.218, 0.834) * 0.6)
    sl = lambda x, y: ((x - 0.665 - 0.16 * (y - 0.03)) / 0.56, (y - 0.015 - 0.10 * (x - 0.665)) / 0.50)      # the picture of the window on the wall
    wu, wv = sl(XN, YN)
    sun_ = b3_sm(0, 0.03, wu) * b3_sm(1, 0.97, wu) * b3_sm(-0.2, 0.03, wv) * b3_sm(1, 0.97, wv) * (0.25 + 0.75 * b3_sm(0.012, 0.030, np.abs((wu * 3) % 1 - 0.0) * (1 - (wu * 3) % 1))) * (0.25 + 0.75 * b3_sm(0.020, 0.045, np.abs(wv - 0.52)))
    sun_ = KS.L2.gauss(sun_.astype(np.float32), 0.004 * U) * (0.88 + 0.10 * b3_tx(XN * 0.8, YN * 0.8, 1.6, 172))
    cv.img = (cv.img * (1 - 0.62 * sun_[..., None]) + C('#ffbe68') * (0.70 * sun_)[..., None]).astype(np.float32)
    # a cabinet full of old apparatus on the left, in the half dark
    S(cv, rect(-0.31, 0.02, 0.135, 0.80), '#2c170d', bv=0.008, gl=0.2, sh=0.5)
    cv.over(hgrad('#0e1a1e', '#1c3236', -0.27, 0.11), rect(-0.285, 0.050, 0.108, 0.785))
    for y in (0.300, 0.545, 0.775):
        S(cv, rect(-0.30, y, 0.12, y + 0.016), '#5c341e', bv=0.004, gl=0.3, sh=0.4)
    glass = lambda x, y, w, h, c: (S(cv, KP.curve_m([(x - 0.18 * w, y - h), (x + 0.18 * w, y - h), (x + 0.16 * w, y - 0.62 * h), (x + 0.5 * w, y - 0.12 * h), (x + 0.42 * w, y), (x - 0.42 * w, y), (x - 0.5 * w, y - 0.12 * h), (x - 0.16 * w, y - 0.62 * h)], 3), c, bv=0.010, gl=0.9, sh=0.2, ol=0.5),
                                   cv.over('#eaffff', rect(x - 0.12 * w, y - 0.96 * h, x - 0.05 * w, y - 0.60 * h) * 0.6))
    glass(-0.19, 0.300, 0.075, 0.125, '#3f7f8a')
    glass(-0.10, 0.300, 0.055, 0.095, '#a8622a')
    glass(0.045, 0.545, 0.070, 0.120, '#4a8a5a')
    b3_lathe(cv, 0.035, 0.300, 0.16, [(0, 0.28), (0.05, 0.28), (0.08, 0.10), (0.42, 0.07), (0.48, 0.10)] + [(0.70 + 0.24 * math.sin(a), 0.26 * math.cos(a)) for a in np.linspace(-1.2, 1.5, 12)], 0.15, b3_brass)      # a globe of brass
    b3_lathe(cv, -0.205, 0.545, 0.17, [(0, 0.26), (0.62, 0.26), (0.66, 0.14), (0.74, 0.12), (0.76, 0.04), (0.98, 0.035), (1.0, 0.07), (1.08, 0.0)], 0.15, lambda nx, ny, nz, v, u: b3_brass(nx, ny, nz, v, u) * (0.45 if v < 0.42 else 1.0))     # a Leyden jar
    S(cv, union(KP.tube([(-0.075, 0.535), (-0.100, 0.470), (-0.070, 0.405)], [0.020, 0.018, 0.016]), KP.tube([(-0.098, 0.500), (-0.050, 0.372)], [0.030, 0.026]), rrect(-0.125, 0.520, -0.035, 0.545, 0.008), rect(-0.105, 0.485, -0.045, 0.494)), '#a8782a', bv=0.008, gl=0.9, sh=0.4, ol=0.6)          # a microscope
    x = -0.285
    while x < 0.095:                                                                            # books below
        w, h = rn.uniform(0.016, 0.032), rn.uniform(0.13, 0.19)
        c = ('#6a2a22', '#2a4a5a', '#7a5a2a', '#3a4a2a', '#5a2f4a', '#8a6a3a')[int(rn.integers(0, 6))]
        S(cv, rect(x, 0.775 - h, x + w, 0.775), c, bv=0.005, gl=0.3, sh=0.3)
        for v in (0.18, 0.26, 0.80):
            cv.over('#d8b050', rect(x + 0.002, 0.775 - h + v * h, x + w - 0.002, 0.775 - h + v * h + 0.003) * 0.7)
        x += w + 0.001
    cv.over('#050c10', rect(-0.285, 0.050, 0.108, 0.785) * 0.25)
    cv.over('#bfe0e4', poly([(-0.20, 0.05), (-0.12, 0.05), (-0.26, 0.785), (-0.285, 0.785), (-0.285, 0.55)]) * 0.10)
    # the calendar on the wall, the clock
    kx, ky = 0.800, 0.045
    cv.over('#3a1c10', blur(rect(kx - 0.075, ky + 0.012, kx + 0.105, ky + 0.235), 0.008) * 0.55)
    S(cv, rrect(kx - 0.085, ky - 0.015, kx + 0.085, ky + 0.215, 0.006), '#6a3a22', bv=0.006, gl=0.3, sh=0.3)
    for i in range(5):
        cv.over('#e8dcc0' if i % 2 else '#c8b898', rect(kx - 0.070 + 0.0022 * i, ky + 0.012 + 0.0022 * i, kx + 0.066 + 0.0022 * i, ky + 0.186 + 0.0030 * i))
    cv.over('#fff6e0', rect(kx - 0.070, ky + 0.012, kx + 0.066, ky + 0.186))
    cv.over('#c8342c', rect(kx - 0.070, ky + 0.012, kx + 0.066, ky + 0.050))
    for y, a in ((0.080, 0.100), (0.105, 0.080), (0.130, 0.100), (0.155, 0.055)):
        cv.over('#a08c78', rect(kx - 0.052, ky + y, kx - 0.052 + a, ky + y + 0.006) * 0.75)
    b3_fill(cv, [(kx + 0.066, ky + 0.120), (kx + 0.066, ky + 0.186), (kx + 0.020, ky + 0.186)], '#d8c8a4')
    b3_fill(cv, [(kx + 0.066, ky + 0.120), (kx + 0.022, ky + 0.150), (kx + 0.020, ky + 0.186)], '#fffaf0')                         # the corner curls up
    for x in (-0.045, 0.0, 0.045):
        cv.over('#e8c060', ell(kx + x, ky + 0.004, 0.007))
    qx, qy, qr = 1.125, 0.140, 0.098
    cv.over('#3a1c10', blur(ell(qx + 0.022, qy + 0.016, 1.08 * qr), 0.008) * 0.6)
    S(cv, ell(qx, qy, qr * 1.08), '#b8842c', bv=0.016, gl=0.9, sh=0.3, ol=0.6)
    cv.over(b3_ramp(np.hypot(XN - qx + 0.02, YN - qy + 0.03) / qr, (0, '#fffcf0'), (0.8, '#f0e4c8'), (1.3, '#c8b48c')), ell(qx, qy, qr * 0.92))
    for i in range(12):
        a = i * math.pi / 6
        b3_ln(cv, [(qx + 0.70 * qr * math.sin(a), qy - 0.70 * qr * math.cos(a)), (qx + 0.84 * qr * math.sin(a), qy - 0.84 * qr * math.cos(a))], 0.0060 if i % 3 == 0 else 0.0034, '#2a1a14')
    for a, L, w in ((2.05, 0.46, 0.0085), (5.65, 0.68, 0.0060)):
        b3_ln(cv, [(qx - 0.12 * qr * math.sin(a), qy + 0.12 * qr * math.cos(a)), (qx + 0.6 * L * qr * math.sin(a), qy - 0.6 * L * qr * math.cos(a)), (qx + L * qr * math.sin(a), qy - L * qr * math.cos(a))], [w * 0.7, w, 0.0015], '#1e120e')
    b3_ln(cv, [(qx, qy), (qx + 0.70 * qr * math.sin(3.6), qy - 0.70 * qr * math.cos(3.6))], 0.0022, '#c8342c')
    cv.over('#c8902c', ell(qx, qy, 0.008))
    cv.over('#ffffff', KP.tube([(qx - 0.74 * qr, qy - 0.10 * qr), (qx - 0.58 * qr, qy - 0.55 * qr), (qx - 0.10 * qr, qy - 0.78 * qr)], [0.002, 0.012, 0.002]) * 0.6)
    b3 = KS.L2.gauss
    im = cv._own()
    im[:] = b3_cv2.GaussianBlur(im, (0, 0), 0.0019 * U)                                         # it lies behind, a little out of focus
    # shafts of light with dust in them
    ray = b3_sm(0.0, 0.22, XN) * np.clip(1 - np.abs((YN - 0.02 - 0.24 * (XN + 0.05)) / (0.15 + 0.13 * XN) - 0.5) * 1.6, 0, 1)
    cv.add('#ffc878', ray * 0.13)
    for i in range(70):
        x, y = rn.uniform(0.0, 1.2), rn.uniform(0.03, 0.6)
        cv.over('#fff0cc', ell(x, y, rn.uniform(0.0010, 0.0024)) * rn.uniform(0.2, 0.7))
    # leaves of the calendar sail away behind the glass
    for x, y, s_, a, b_, bk in ((0.700, 0.200, 0.052, 24, 0.30, False), (0.665, 0.070, 0.044, -38, -0.25, False), (0.185, 0.115, 0.050, 52, 0.35, True), (0.560, 0.030, 0.040, 15, 0.25, True)):
        b3_leaflet(cv, x, y, s_, a, b_, 0.94, bk)
    # ------------------------------------------------------------------------------- the table
    ty = 0.835
    def table():
        X, Z = (XN - 0.42) / np.maximum(YN - 0.62, 0.05), 1 / np.maximum(YN - 0.62, 0.05)
        g = b3_tx(X * 0.10, Z * 0.55, 1.4, 173) + 0.6 * b3_tx(X * 0.22, Z * 2.6, 1.0, 174)
        return b3_ramp(0.42 + 0.10 * g + 0.55 * np.exp(-((XN - 0.80) / 0.40) ** 2 - ((YN - 0.90) / 0.09) ** 2) * 0.5, (0, '#2a120a'), (0.4, '#6a341a'), (0.75, '#b0683a'), (1, '#f0b478'))
    cv.over(table(), band(ty, 1.02))
    cv.over('#e8a868', band(ty, ty + 0.005) * 0.6)
    b3_bell(cv, 0.395, 0.930, 0.880)
    # a cup of tea, a notebook with a pencil, leaves on the table
    bk = lambda u, v: (0.085 + u * 0.150 - v * 0.030, 0.905 + v * 0.085 + u * 0.030)
    cv.over('#160a06', blur(poly([bk(-0.02, 0.05), bk(1.05, 0.05), bk(1.05, 1.12), bk(-0.02, 1.12)]), 0.006) * 0.5)
    b3_leaflet(cv, -0.055, 0.965, 0.075, 62, 0.10)
    b3_leaflet(cv, 0.010, 0.900, 0.062, -20, 0.22)
    b3_lathe(cv, -0.150, 0.955, 0.100, [(0, 0.38), (0.03, 0.62), (0.07, 0.72), (0.09, 0.70)], 0.26, lambda nx, ny, nz, v, u: b3_ramp(0.50 - 0.45 * nx + 0.25 * ny + 0.5 * np.exp(-((nx + 0.5) / 0.1) ** 2), (0, '#5a7a90'), (0.5, '#dfe8ea'), (1, '#ffffff')))
    S(cv, np.clip(ell(-0.092, 0.905, 0.030, 0.026) - ell(-0.094, 0.905, 0.018, 0.015), 0, 1), '#dfe8ea', bv=0.005, gl=0.6, sh=0.2, ol=0.5)
    b3_lathe(cv, -0.150, 0.952, 0.100, [(0, 0.22), (0.04, 0.26), (0.20, 0.38), (0.45, 0.47), (0.78, 0.50), (0.80, 0.47)], 0.26, lambda nx, ny, nz, v, u: b3_ramp(0.50 - 0.45 * nx + 0.10 * ny + 0.5 * np.exp(-((nx + 0.5) / 0.1) ** 2) - (0.45 if 0.50 < v < 0.58 else 0), (0, '#4a6a88'), (0.5, '#dfe8ea'), (1, '#ffffff')))
    cv.over('#7a3a14', ell(-0.150, 0.874, 0.045, 0.0112))
    cv.over('#d88a3a', ell(-0.158, 0.873, 0.020, 0.0045) * 0.8)
    for i, (x, w) in enumerate(((-0.165, 0.9), (-0.138, 1.2))):                                 # steam
        P = [(x + 0.014 * math.sin(7 * t + 2 * i) * (0.4 + t), 0.865 - 0.17 * t) for t in np.linspace(0, 1, 12)]
        cv.over('#fff6e4', blur(KP.tube(P, list(0.010 * w * (0.5 + np.linspace(0, 1, 12)))), 0.005) * 0.30)
    b3_leaflet(cv, 0.835, 0.915, 0.070, 100, 0.12)
    # ------------------------------------------------------------------------------- the student
    b3_listener(cv, 0.985, 0.405, 0.128)
    # two leaves pass before us
    b3_leaflet(cv, 0.090, 0.640, 0.085, -28, 0.36)
    b3_leaflet(cv, -0.120, 0.420, 0.070, 34, -0.34)


# ===================================================================================== Information buildings
@building('information', 'interior')
def hz_prognostics_centre(cv):
    """A wall of screens: gauges and falling health lines, a small turbine drawn on each."""
    cv.fill(vgrad('#141c2a', '#0a0e16', 0.0, 1.0))
    for j, y0 in enumerate((0.10, 0.40)):
        for i, x0 in enumerate((0.06, 0.37, 0.68)):
            screen_(cv, x0, y0, x0 + 0.27, y0 + 0.26)
            if (i + j) % 2 == 0:
                cv.over('#5af08a', line([(x0 + 0.04, y0 + 0.08), (x0 + 0.12, y0 + 0.09), (x0 + 0.18, y0 + 0.13), (x0 + 0.23, y0 + 0.21)], mw(0.01, 0.004)))
            else:
                a = math.radians(-60 + 60 * i)
                cv.over('#ffb040', arc(x0 + 0.135, y0 + 0.16, 0.08, 0.08, 200, 340, mw(0.01, 0.004)))
                cv.over('#ffe0a0', line([(x0 + 0.135, y0 + 0.16), (x0 + 0.135 + 0.07 * math.sin(a), y0 + 0.16 - 0.07 * math.cos(a))], mw(0.01, 0.004)))
            tx, ty = x0 + 0.22, y0 + 0.06
            cv.over('#9ad8ff', union(*[rot(ell(tx + 0.018, ty, 0.018, 0.006), k * 120, tx, ty) for k in range(3)]) * 0.9)
    S(cv, rect(XL, 0.74, XR, 0.80), '#3a4250', bv=0.006, gl=0.4, sh=0.35)
    crowd(cv, 0.14, 0.86, 0.90, 0.16, ['#3a4a6a', '#5a5a62', '#2a3a5a'], hats=('hair',), dim=0.3)


@building('information', 'workshop')
def hz_sensor_retrofit_works(cv):
    """A worn old electric motor, a small new wireless sensor box and its antenna strapped on with a steel band."""
    S(cv, rect(XL, 0.80, XR, 0.90), '#4a4c50', bv=0.006, gl=0.2, sh=0.3)
    S(cv, rect(0.20, 0.72, 0.74, 0.82), '#3a5a4a', bv=0.01, gl=0.3, sh=0.4)
    m = union(rrect(0.14, 0.34, 0.70, 0.74, 0.06))
    S(cv, m, vgrad('#6a8a6a', '#2a4a34', 0.34, 0.74), bv=0.03, gl=0.4, sh=0.45)
    cv.over('#1e3424', lines([((x, 0.36), (x, 0.72)) for x in np.arange(0.20, 0.68, 0.04)], mw(0.008, 0.003)) * m * 0.6)
    specks(cv, m, 30, 0.008, '#8a5a2a', 0.6)
    S(cv, ell(0.70, 0.54, 0.05, 0.18), '#5a7a5a', bv=0.02, gl=0.4, sh=0.3)
    S(cv, rect(0.74, 0.50, 0.92, 0.58), '#b8bcc4', bv=0.01, gl=0.8, sh=0.35)
    S(cv, rrect(0.30, 0.20, 0.52, 0.38, 0.02), '#f4f6f8', bv=0.012, gl=0.6, sh=0.4)
    D(cv, rect(0.30, 0.34, 0.52, 0.36), '#2a6ab0')
    glowdot(cv, 0.48, 0.25, 0.01, '#5aff8a', 0.9)
    thin(cv, line([(0.34, 0.20), (0.34, 0.06)], mw(0.012, 0.004)), '#2a2a2e', sh=0.2)
    S(cv, ell(0.34, 0.06, 0.012, 0.012), '#2a6ab0', bv=0.004, gl=0.6, sh=0.1)
    D(cv, rect(0.28, 0.34, 0.54, 0.37) * 0 + rect(0.40, 0.20, 0.42, 0.74), '#c8ccd4')


@wonder('information', 'forest', tod='day', horizon=0.56, people='none', clouds=0.5)
def hz_future_library(cv):
    """The Future Library, Nordmarka forest outside Oslo (from 2014): a thousand spruces planted to print an anthology
    in 2114; each year a writer gives a sealed manuscript in a forest ceremony. Icon: the young spruces and one tied
    manuscript box on a stump. Splash: the clearing, people in rain jackets, the box handed over."""
    cv.over(vgrad('#b8c4c8', '#dce2e0', 0.0, 0.56), band(-1, 0.565))
    K.hills(cv, 0.56, '#7a8a84', 0.04)
    cv.over('#e8ecea', band(0.48, 0.60) * 0.35)
    cv.over(vgrad('#5a7a3a', '#3a5a2a', 0.56, 1.0), band(0.56, 1.02))
    rng = cv.rng
    xs = np.arange(XMIN + 0.02, XMAX, 0.07)
    for row, (y, h) in enumerate(((0.60, 0.12), (0.68, 0.16), (0.80, 0.22))):
        for x in xs:
            if row == 2 and 0.28 < x < 0.72:
                continue
            xx = x + (rng.random() - 0.5) * 0.04 + row * 0.03
            spruce(cv, xx, y + 0.02 * rng.random(), h * (0.8 + 0.4 * rng.random()))
    cv.over('#eef2f0', band(0.62, 0.72) * 0.25)
    S(cv, ell(0.50, 0.86, 0.10, 0.03), '#c8a878', bv=0.006, gl=0.3, sh=0.3)
    S(cv, rect(0.40, 0.80, 0.60, 0.86), vgrad('#b08a5a', '#7a5a3a', 0.80, 0.86), bv=0.008, gl=0.3, sh=0.4)
    S(cv, ell(0.50, 0.80, 0.10, 0.03), '#d8b888', bv=0.006, gl=0.3, sh=0.2)
    cv.over('#a8885a', ring(0.50, 0.80, 0.05, 0.015, mw(0.004, 0.0015)) * 0.8)
    if ICON:
        S(cv, rect(0.40, 0.66, 0.60, 0.79), '#f6f2e8', bv=0.01, gl=0.4, sh=0.4)
        cv.over('#b8a888', lines([((0.40, 0.725), (0.60, 0.725)), ((0.50, 0.66), (0.50, 0.79))], mw(0.012, 0.004)))
        return
    for i, x in enumerate((0.16, 0.26, 0.74, 0.84, -0.06, 1.06, 1.16)):
        figure(cv, x, 0.96, 0.30, d=1 if x < 0.5 else -1, pose='stand', coat=('#c83a2a', '#2a6ab0', '#e8b020', '#3a8a5a', '#6a3a8a')[i % 5], legs='#2a2a30', skin=SKINS[i % 4], hat='hair')
    P = figure(cv, 0.38, 0.96, 0.34, d=1, pose='offer', coat='#2a4a6a', legs='#2a2a30', skin=SKINS[1], hat='hair')
    figure(cv, 0.62, 0.96, 0.34, d=-1, pose='offer', coat='#8a5a3a', legs='#2a2a30', skin=SKINS[2], hat='bun')
    S(cv, rect(0.45, 0.70, 0.55, 0.77), '#f6f2e8', bv=0.006, gl=0.4, sh=0.35)
    cv.over('#b8a888', lines([((0.45, 0.735), (0.55, 0.735)), ((0.50, 0.70), (0.50, 0.77))], mw(0.006, 0.002)))


def spruce(cv, x, base, h, col='#2a5a34'):
    m = poly([(x - h * 0.28, base - h * 0.1), (x, base - h), (x + h * 0.28, base - h * 0.1)])
    m = union(m, poly([(x - h * 0.22, base - h * 0.42), (x, base - h * 1.02), (x + h * 0.22, base - h * 0.42)]))
    S(cv, m, vgrad(lighten(col, 0.1), darken(col, 0.2), base - h, base), bv=0.006, gl=0.2, sh=0.25, ol=0.45)
    S(cv, rect(x - h * 0.025, base - h * 0.12, x + h * 0.025, base), '#5a3a24', bv=0.003, sh=0.1)


# ===================================================================================== Nanotech buildings
@building('nanotech', 'industrial', tod='day', horizon=0.66, clouds=0.2)
def hz_self_healing_materials_works(cv):
    """A grey concrete beam with a crack being closed from inside by a glowing white seam."""
    x0, y0, x1, y1, ex, ey = 0.06, 0.40, 0.80, 0.70, 0.12, -0.10
    S(cv, poly([(x0, y0), (x1, y0), (x1 + ex, y0 + ey), (x0 + ex, y0 + ey)]), '#c8c4bc', bv=0.01, gl=0.3, sh=0.35)
    S(cv, poly([(x1, y0), (x1 + ex, y0 + ey), (x1 + ex, y1 + ey), (x1, y1)]), '#8a8680', bv=0.01, gl=0.2, sh=0.35)
    face = rect(x0, y0, x1, y1)
    S(cv, face, vgrad('#b8b4ac', '#8a8680', y0, y1), bv=0.012, gl=0.2, sh=0.45)
    tex(cv, face, 0.15, 40)
    specks(cv, face, 30, 0.005, '#6a6660', 0.6)
    crack = [(0.40, y1), (0.43, 0.62), (0.39, 0.56), (0.44, 0.50), (0.41, 0.44), (0.45, y0)]
    cv.over('#2a2a2a', line(crack, mw(0.014, 0.005)) * face)
    cv.glow(line(crack[:4], mw(0.016, 0.006)) * face, '#c8ffe0', 0.02, 0.9)
    cv.over('#f4fff8', line(crack[:4], mw(0.012, 0.005)) * face)
    S(cv, rect(0.10, 0.70, 0.18, 0.86), '#6a6660', bv=0.006, gl=0.2, sh=0.3)
    S(cv, rect(0.68, 0.70, 0.76, 0.86), '#6a6660', bv=0.006, gl=0.2, sh=0.3)


@building('nanotech', 'river', tod='day', horizon=0.50, clouds=0.3)
def hz_bridge_hospital(cv):
    """A steel truss bridge with one span wrapped in a broad white bandage while it heals; a small drone checks it."""
    cv.over(vgrad('#5a9ac8', '#2a6a9a', 0.60, 1.0), band(0.60, 1.02))
    for x in (0.06, 0.50, 0.94):
        S(cv, rect(x - 0.035, 0.56, x + 0.035, 0.92), vgrad('#b8b4ac', '#7a766e', 0.56, 0.92), bv=0.008, gl=0.2, sh=0.4)
    S(cv, rect(XL, 0.54, XR, 0.58), '#5a646e', bv=0.004, gl=0.3, sh=0.4)
    truss_span(cv, 0.06, 0.50, 0.54, 0.18)
    truss_span(cv, 0.50, 0.94, 0.54, 0.18)
    band_ = poly([(0.20, 0.34), (0.40, 0.34), (0.40, 0.60), (0.20, 0.60)])
    S(cv, band_, vgrad('#ffffff', '#d8dce0', 0.34, 0.60), bv=0.02, gl=0.4, sh=0.4)
    cv.over('#c8ccd0', lines([((0.20, y), (0.40, y + 0.02)) for y in np.arange(0.37, 0.58, 0.045)], mw(0.006, 0.002)) * band_ * 0.8)
    drone(cv, 0.70, 0.22, 0.16)


def ark_hall(cv):
    """Splash of the capstone: the vast test hall in perspective - receding bays of portal frames with rigs under rams
    and heat lamps, one great slow gear train on its plinth, the seal on the far end wall, a failure-curve chart on the
    side wall, the broken blade under the inspection lamp in front, small engineers with clipboards."""
    vx, vy = 0.50, 0.42

    def P(X, f, h=0.0):
        """lateral X, depth scale f, height h above the floor (in near-plane units) -> picture point"""
        return (vx + X * f, vy + (0.62 - h) * f)
    fe = 0.22
    cv.fill(vgrad('#b8c4d0', '#8a96a4', 0.0, 1.0))
    cv.over(vgrad('#2a3444', '#4a5668', -0.02, 0.32), poly([(XL, -0.02), (XR, -0.02), P(0.82, fe, 1.08), P(-0.82, fe, 1.08)]))
    cv.over(vgrad('#a8b0b8', '#6a727c', 0.55, 1.02), poly([(XL, 1.04), (XR, 1.04), P(0.82, fe), P(-0.82, fe)]))
    cv.over('#5a626c', lines([(P(X, 1.6), P(X, fe)) for X in np.arange(-0.8, 0.81, 0.2)], mw(0.006, 0.002)) * 0.35)
    for side in (-1, 1):
        cv.over('#9aa4b0' if side < 0 else '#8a94a0', poly([P(side * 0.82, 1.6, 1.08), P(side * 0.82, fe, 1.08), P(side * 0.82, fe), P(side * 0.82, 1.6)]) * 0.7)
    S(cv, poly([P(-0.82, fe, 1.08), P(0.82, fe, 1.08), P(0.82, fe), P(-0.82, fe)]), vgrad('#c8d0da', '#a8b2bc', 0.30, 0.56), bv=0.004, gl=0.2, sh=0.2)
    # the seal on the far end wall
    S(cv, ell(0.50, 0.40, 0.065, 0.065), rgrad(0.48, 0.38, 0.09, '#2a4a9a', '#0e1a4a'), bv=0.008, gl=0.5, sh=0.3)
    D(cv, ring(0.50, 0.40, 0.058, 0.058, 0.004), '#e8c050')
    kintsugi_gear(cv, 0.50, 0.40, 0.085)
    # bays: portal frames, skylights, lights; rigs between frames (far to near)
    fs = [1.0 / (1.0 + 0.6 * k) for k in range(6)]
    for k in range(5, -1, -1):
        f = fs[k]
        if k < 5:
            fm = (f + fs[k + 1]) / 2
            for side in (-1, 1):
                X = side * 0.52
                if (k + (side > 0)) % 2 == 0:
                    bx0, bx1 = P(X - 0.14, fm)[0], P(X + 0.14, fm)[0]
                    yb = P(X, fm)[1]
                    S(cv, rect(min(bx0, bx1), yb - 0.15 * fm, max(bx0, bx1), yb), '#4a525c', bv=0.004, gl=0.3, sh=0.35)
                    cv.glow(ell((bx0 + bx1) / 2, yb - 0.22 * fm, 0.05 * fm, 0.02 * fm), '#ff7a2a', 0.06 * fm, 0.8)
                    S(cv, rect((bx0 + bx1) / 2 - 0.05 * fm, yb - 0.24 * fm, (bx0 + bx1) / 2 + 0.05 * fm, yb - 0.21 * fm), '#e86a2a', bv=0.002, gl=0.5, sh=0.2)
                else:
                    bx0, bx1 = P(X - 0.18, fm)[0], P(X + 0.18, fm)[0]
                    yb = P(X, fm)[1]
                    S(cv, rect(min(bx0, bx1), yb - 0.08 * fm, max(bx0, bx1), yb - 0.05 * fm), '#c87a2a', bv=0.003, gl=0.4, sh=0.3)
                    S(cv, rect((bx0 + bx1) / 2 - 0.015 * fm, yb - 0.40 * fm, (bx0 + bx1) / 2 + 0.015 * fm, yb - 0.08 * fm), '#d8dce2', bv=0.003, gl=0.7, sh=0.3)
                    S(cv, rect(min(bx0, bx1) - 0.02 * fm, yb - 0.46 * fm, max(bx0, bx1) + 0.02 * fm, yb - 0.40 * fm), '#2a4a8a', bv=0.003, gl=0.4, sh=0.3)
                    thin(cv, lines([((min(bx0, bx1), yb - 0.05 * fm), (min(bx0, bx1), yb)), ((max(bx0, bx1), yb - 0.05 * fm), (max(bx0, bx1), yb))], mw(0.008, 0.003) * fm), '#4a525c', sh=0.1)
        for side in (-1, 1):
            xa, yt = P(side * 0.80, f, 1.0)
            _, yf = P(side * 0.80, f)
            S(cv, rect(xa - 0.025 * f, yt, xa + 0.025 * f, yf), hgrad('#5a646e', '#3a424c', xa - 0.025 * f, xa + 0.025 * f), bv=0.004, gl=0.4, sh=0.35)
        thin(cv, lines([(P(-0.80, f, 1.0), P(0.80, f, 1.0)), (P(-0.80, f, 1.0), P(0.0, f, 1.08)), (P(0.0, f, 1.08), P(0.80, f, 1.0))], mw(0.012, 0.004) * f + 0.001), '#3a424c', sh=0.1)
        glowdot(cv, P(0.0, f, 0.96)[0], P(0.0, f, 0.96)[1], 0.012 * f + 0.002, '#fffbe8', 0.9)
    for side in (-1, 1):
        thin(cv, line([P(side * 0.74, 1.6, 0.86), P(side * 0.74, fe, 0.86)], mw(0.012, 0.004)), '#3a424c', sh=0.1)
    S(cv, poly([P(-0.74, fs[2], 0.88), P(0.74, fs[2], 0.88), P(0.74, fs[2], 0.83), P(-0.74, fs[2], 0.83)]), '#e8b020', bv=0.003, gl=0.5, sh=0.3)
    # the failure-curve chart on the left wall
    def W(u, v):
        f = 0.86 - 0.24 * u
        return P(-0.80, f, 0.70 - 0.34 * v)
    S(cv, poly([W(0, 0), W(1, 0), W(1, 1), W(0, 1)]), '#f4f4f0', bv=0.004, gl=0.2, sh=0.25)
    cv.over('#2a3a7a', line([W(0.08, 0.1), W(0.08, 0.9), W(0.94, 0.9)], mw(0.006, 0.002)))
    cv.over('#c8281e', line([W(0.10 + 0.82 * (x - 0.10) / 0.80, 0.12 + 0.74 * y) for x, y in bathtub(0.10, 0.90, 0.0, 1.0)], mw(0.008, 0.003)))
    # the great slow mechanism: a gear train on a plinth, centre right, motion arcs
    S(cv, rect(0.60, 0.70, 1.20, 0.77), vgrad('#6a727c', '#3a424c', 0.70, 0.77), bv=0.006, gl=0.3, sh=0.4)
    gear(cv, 0.82, 0.44, 0.50, col='#7a8898', teeth=24, hole=0.16)
    gear(cv, 1.12, 0.57, 0.24, col='#9aa4b0', teeth=12, hole=0.22)
    S(cv, ell(0.82, 0.44, 0.04, 0.04), '#2a4a8a', bv=0.008, gl=0.6, sh=0.3)
    cv.over('#ffffff', arc(0.82, 0.44, 0.30, 0.30, 200, 250, mw(0.006, 0.002)) * 0.5)
    S(cv, rect(0.66, 0.66, 0.70, 0.71), '#3a424c', bv=0.003, gl=0.3, sh=0.3)
    S(cv, rect(0.94, 0.66, 0.98, 0.71), '#3a424c', bv=0.003, gl=0.3, sh=0.3)
    # people, small: far, mid, near
    for (x, base, s, i) in ((0.44, 0.64, 0.05, 0), (0.56, 0.66, 0.055, 1), (0.30, 0.72, 0.08, 2), (0.62, 0.86, 0.11, 0)):
        figure(cv, x, base, s, d=1 if i % 2 else -1, pose='hold', coat='#f6f6f2', robe='#f6f6f2', skin=SKINS[i + 1], hat='hair')
    # the inspection table in front: the broken turbine blade under a hanging lamp
    cv.add('#fff8e0', blur(poly([(-0.02, 0.62), (0.06, 0.62), (0.22, 0.86), (-0.18, 0.86)]), 0.03) * 0.30)
    thin(cv, line([(0.02, -0.02), (0.02, 0.58)], mw(0.006, 0.002)), '#2a2e36', sh=0)
    S(cv, poly([(-0.03, 0.62), (0.07, 0.62), (0.05, 0.58), (-0.01, 0.58)]), '#2a2e36', bv=0.004, gl=0.5, sh=0.2)
    cv.glow(rect(-0.02, 0.615, 0.06, 0.625), '#fffbe8', 0.02, 0.9)
    S(cv, rect(-0.20, 0.86, 0.24, 0.89), '#e8ecf0', bv=0.006, gl=0.5, sh=0.4)
    thin(cv, lines([((-0.16, 0.89), (-0.16, 1.02)), ((0.20, 0.89), (0.20, 1.02))], mw(0.012, 0.005)), '#8a9098', sh=0.2)
    blade = poly([(-0.14, 0.86), (-0.12, 0.82), (0.02, 0.80), (0.14, 0.81), (0.16, 0.85), (0.02, 0.86)])
    S(cv, blade, hgrad('#e8ecf4', '#8a9098', -0.14, 0.16), bv=0.008, gl=0.8, sh=0.35)
    cv.over('#2a2a2e', line([(0.08, 0.805), (0.065, 0.83), (0.085, 0.86)], mw(0.006, 0.002)))
    for (x, i) in ((-0.22, 1), (0.30, 2)):
        figure(cv, x, 0.99, 0.15, d=1 if x < 0 else -1, pose='hold', coat='#f6f6f2', robe='#f6f6f2', skin=SKINS[i], hat='hair')

@wonder('nanotech', 'hall', national=True, people='none')
def hz_capstone_clockwork_ark(cv):
    """The Institute of Reliability: a vast test hall, its seal (a cracked gear made whole by a golden seam) on the end
    wall over a broken turbine blade under the inspection lamp; in the splash, rigs under rams and heat lamps, engineers
    with clipboards, a wall chart of failure curves."""
    if not ICON:
        return ark_hall(cv)
    cv.fill(vgrad('#c8d0d8', '#98a2ac', 0.0, 0.74))
    cv.over(vgrad('#7a848e', '#4a525a', 0.74, 1.0), band(0.74, 1.02))
    S(cv, ell(0.50, 0.30, 0.20 if ICON else 0.15, 0.20 if ICON else 0.15), rgrad(0.46, 0.26, 0.26, '#2a4a9a', '#0e1a4a'), bv=0.02, gl=0.5, sh=0.4)
    D(cv, ring(0.50, 0.30, 0.18 if ICON else 0.135, 0.18 if ICON else 0.135, 0.008), '#e8c050')
    kintsugi_gear(cv, 0.50, 0.30, 0.26 if ICON else 0.19)
    S(cv, rect(0.16, 0.66, 0.84, 0.72), '#e8ecf0', bv=0.008, gl=0.5, sh=0.4)
    thin(cv, lines([((0.22, 0.72), (0.22, 0.90)), ((0.78, 0.72), (0.78, 0.90))], mw(0.02, 0.008)), '#8a9098', sh=0.3)
    blade = poly([(0.28, 0.66), (0.30, 0.60), (0.52, 0.56), (0.70, 0.58), (0.72, 0.64), (0.50, 0.66)])
    S(cv, blade, hgrad('#d8dce4', '#8a9098', 0.28, 0.72), bv=0.012, gl=0.8, sh=0.35)
    cv.over('#2a2a2e', line([(0.60, 0.57), (0.58, 0.61), (0.61, 0.65)], mw(0.008, 0.003)))
    cv.add('#fff8e0', blur(poly([(0.46, 0.52), (0.54, 0.52), (0.76, 0.70), (0.24, 0.70)]), 0.03) * 0.35)


# ===================================================================================== Stellar buildings
@building('stellar', 'workshop')
def hz_millennial_workshop(cv):
    """A large bronze gear and a hand file on a stone workbench; a slow pendulum swings behind."""
    cv.over(vgrad('#5a4a3a', '#2a221a', 0.0, 0.70), band(-1, 0.70))
    lightpool(cv, 0.5, 0.45, 0.55, '#ffd090', 0.35)
    thin(cv, line([(0.74, 0.0), (0.66, 0.46)], mw(0.012, 0.004)), '#8a7a5a', sh=0.1)
    S(cv, ell(0.655, 0.50, 0.07, 0.07), rgrad(0.64, 0.48, 0.09, '#f0c870', '#8a6a2a'), bv=0.02, gl=0.8, sh=0.35)
    cv.over('#c8a060', arc(0.74, 0.0, 0.50, 0.50, 95, 125, mw(0.006, 0.002)) * 0.4)
    S(cv, rect(XL, 0.70, XR, 0.80), vgrad('#a8a49a', '#7a766e', 0.70, 0.80), bv=0.01, gl=0.2, sh=0.4)
    tex(cv, rect(XL, 0.70, XR, 0.80), 0.2, 30)
    S(cv, rect(XL, 0.80, XR, 1.02), '#5a564e', bv=0.006, gl=0.1, sh=0.2)
    gear(cv, 0.34, 0.50, 0.52, col='#c88a3a', teeth=14, hole=0.22)
    S(cv, rot(rect(0.58, 0.700, 0.90, 0.722), 8, 0.74, 0.71), '#8a8e96', bv=0.004, gl=0.7, sh=0.35)
    cv.over('#5a5e66', rot(lines([((x, 0.700), (x + 0.008, 0.722)) for x in np.arange(0.60, 0.88, 0.012)], mw(0.004, 0.0015)), 8, 0.74, 0.71) * 0.7)
    S(cv, rot(rrect(0.50, 0.685, 0.60, 0.735, 0.02), 8, 0.55, 0.71), '#7a4a22', bv=0.01, gl=0.5, sh=0.35)


@building('stellar', 'industrial', tod='dusk', horizon=0.60, clouds=0.1)
def hz_long_life_foundry(cv):
    """A glowing heat of metal poured into a thick mould; beside it a plate struck with the long date (as marks)."""
    cv.fill(vgrad('#2a2420', '#120e0c', 0.0, 1.0))
    lightpool(cv, 0.48, 0.70, 0.55, '#ff8a2a', 0.45)
    S(cv, poly([(0.08, 0.12), (0.40, 0.12), (0.48, 0.32), (0.38, 0.40), (0.10, 0.40)]), vgrad('#4a4e56', '#2a2e34', 0.12, 0.40), bv=0.02, gl=0.4, sh=0.45)
    D(cv, rect(0.10, 0.14, 0.38, 0.20), '#ff8a2a')
    stream = [(0.44, 0.34), (0.48, 0.44), (0.50, 0.58)]
    cv.glow(line(stream, 0.06), '#ffb040', 0.05, 1.0)
    S(cv, line(stream, mw(0.055, 0.02)), '#ffe8a0', bv=0.006, gl=0.9, sh=0.0, ol=0.2)
    S(cv, rect(0.26, 0.58, 0.74, 0.86), vgrad('#5a5e66', '#2a2e34', 0.58, 0.86), bv=0.03, gl=0.5, sh=0.45)
    D(cv, rect(0.32, 0.60, 0.68, 0.70), '#1a1a1e', depth=-1)
    cv.glow(rect(0.34, 0.62, 0.66, 0.70), '#ff8a2a', 0.03, 0.9)
    cv.over('#ffd070', rect(0.34, 0.63, 0.66, 0.70))
    S(cv, rect(0.78, 0.66, 0.94, 0.80), '#b8bcc4', bv=0.008, gl=0.7, sh=0.35)
    D(cv, lines([((0.80 + 0.018 * k, 0.69), (0.80 + 0.018 * k, 0.72)) for k in range(7)] + [((0.80 + 0.018 * k, 0.74), (0.80 + 0.018 * k, 0.77)) for k in range(4)], mw(0.008, 0.003)), '#5a5e66')
    for (x, y) in ((0.52, 0.56), (0.56, 0.50), (0.44, 0.52)):
        glowdot(cv, x, y, 0.006, '#ffd070', 0.9)


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_nk', procs=4)
