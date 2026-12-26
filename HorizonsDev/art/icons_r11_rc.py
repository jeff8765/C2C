"""Round 11 "Grandeur" - thread RC, the Crown: court ceremonial, coronation, orders of knighthood, regalia and the
symbols of nations (13 buildings, 5 of them World / National Wonders with splashes, 2 unit buttons).

    python icons_r11_rc.py [ids] [--procs 4]                                -> art/out/r11_rc/icon, big, sheets, lint
    $env:PAINT_MODE='splash'; python icons_r11_rc.py; Remove-Item Env:PAINT_MODE     -> the 5 splashes

Painter r11-art-b1, 2026-11-28. House rules applied: NO flags (furled and cased colours in the Hall of Flags, lamp
posts on Independence Square, pinnacle beasts instead of banners at St George's, a laurel-covered bier on the Altar
of the Fatherland), no living royal likenesses, no persons at worship (the Chapel Royal shows its stalls, book and
organ; Reims' splash shows the crowd before the west front). figure() is copied from icons_r11_wm (never imported).
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_threads_a import hat_m, HATC
from icons_r8_units_a import fig as _fig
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


def b3_reims_front(k=10.0, lamp=0.30):
    """the west front of Reims as a relief: three portals, the rose between the open bays, the gallery of kings, the two towers"""
    R = B3Relief(-29.0, 29.0, 80.0, k, '#efd29a')
    X, Y = R.X, R.Y
    tn, jt = b3_blocks(X, Y, 1.35, 0.62, 4, 0.07)
    st = 1 + 0.10 * (tn - 0.5) - 0.10 * jt + 0.07 * b3_tx(X * 0.045, Y * 0.045, 1.6, 3) + 0.05 * b3_tx(X * 0.10, Y * 0.02, 1.3, 5)
    R.c *= st[..., None]
    full = (slice(None), slice(None))

    def glass(w, s):
        """leaded panes: dark from outside, with the light of the candles behind the colours"""
        Xw, Yw = R.X[w], R.Y[w]
        i, j = np.floor(Xw / 0.45), np.floor(Yw / 0.55)
        h = b3_hash(i, j, 3)
        c = b3_ramp(h, (0, '#1a2550'), (0.35, '#27408c'), (0.55, '#5c1c3a'), (0.70, '#23306a'), (0.86, '#8f6a2c'), (1, '#2c5a78'))
        c = c * (0.85 + 0.35 * b3_hash(j, i, 9))[..., None]
        R.put(w, s, None, c)
        R.lamp[w] = np.clip(c * 1.6, 0, 1) * (s * lamp)[..., None]

    # ------------------------------------------------------------------------------- behind: the gable of the nave between the towers
    R.tri(0, 47, 9.5, 61, -3.0, 0.8, '#e2cfa4')
    R.crockets(0, 47, 9.5, 61, 9, 0.42, 1.0)
    # ------------------------------------------------------------------------------- walls and buttresses
    R.rect(-27, 0, 27, 49, 0.0)
    BT = (-25.2, -9.4, 9.4, 25.2)
    for x in BT:
        R.rect(x - 1.8, 0, x + 1.8, 22.5, 3.4)
        R.rect(x - 1.6, 22.5, x + 1.6, 40, 2.0)

    # ------------------------------------------------------------------------------- the bay of the rose
    w = R.win(-7.8, 20, 7.8, 40)
    s = R.arch(w, 0, 29.5, 15.2, 0.62)
    R.put(w, R.on(s), 0.2 - 1.9 * np.clip(s / 1.3, 0, 1) + 0.40 * np.abs(np.sin(math.pi * np.clip(s / 1.3, 0, 1) * 3)))
    for g in (-1, 1):                                                       # small prophets in the great arch
        for i in range(7):
            a = 0.10 + 0.155 * i
            rr = 15.2 * 0.62 - 0.62
            R.man(g * (rr * math.cos(a) - (15.2 * 0.62 - 7.6)), 29.5 + rr * math.sin(a) - 0.5, 1.5, None, i)
    rx, ry, RR = 0.0, 30.4, 6.1
    w = R.win(rx - RR - 0.5, ry - RR - 0.5, rx + RR + 0.5, ry + RR + 0.5)
    dx, dy = R.X[w] - rx, R.Y[w] - ry
    r, a = np.hypot(dx, dy), np.arctan2(dy, dx)
    R.put(w, R.on(RR - r), -2.6)
    glass(w, R.on(RR - r))
    n12 = 2 * math.pi / 12
    a1 = (a / n12 - np.round(a / n12)) * n12                                # from the middle of a petal
    a2 = (a / n12 + 0.5 - np.round(a / n12 + 0.5)) * n12                    # from a spoke
    e = lambda r0, da: np.sqrt(np.maximum(r * r + r0 * r0 - 2 * r * r0 * np.cos(da), 0))
    bar = np.full(r.shape, 9.0, np.float32)
    for q in (np.abs(r - 5.85) - 0.26, np.abs(r - 1.75) - 0.17, np.where((r > 1.7) & (r < 4.5), np.abs(r * np.sin(a2)) - 0.13, 9), np.where(r > 4.35, np.abs(e(4.35, a1) - 1.06) - 0.12, 9),
              np.abs(e(5.05, a2) - 0.42) - 0.10, np.abs(e(3.6, a1) - 0.40) - 0.08, np.abs(e(1.0, a1 * 2) - 0.45) - 0.08):
        bar = np.minimum(bar, q)
    st_ = np.clip(-bar * k * 1.3 + 0.5, 0, 1) * R.on(RR - r)
    R.put(w, st_, -1.35 + 0.25 * np.clip(-bar / 0.12, 0, 1), C('#ecd6aa') * st[w][..., None])
    R.lamp[w] *= (1 - st_)[..., None]
    for i in range(13):                                                     # the glazed gallery under the rose
        x = -6.0 + i
        R.shaft(x, 21.4, 23.6, 0.12, -1.4)
    R.rect(-7.4, 23.6, 7.4, 24.2, -0.6)

    # ------------------------------------------------------------------------------- the open bays beside it, tabernacles on the buttresses
    for g in (-1, 1):
        x = g * 17.3
        w = R.win(x - 5.6, 22, x + 5.6, 40)
        s = R.arch(w, x, 31.0, 10.6, 0.72)
        R.put(w, R.on(s), 0.3 - 1.6 * np.clip(s / 0.9, 0, 1) + 0.3 * np.abs(np.sin(math.pi * np.clip(s / 0.9, 0, 1) * 2)))
        for h in (-1, 1):
            w = R.win(x + h * 2.1 - 1.9, 23.6, x + h * 2.1 + 1.9, 38)
            s = np.minimum(R.arch(w, x + h * 2.1, 31.4, 3.5, 1.0), R.Y[w] - 23.6)
            R.put(w, R.on(s), -5.5, b3_ramp((R.Y[w] - 23) / 12.0 + 0.10 * (R.X[w] - x - h * 2.1), (0, '#3e4058'), (0.45, '#59607e'), (1.0, '#7f93b8')))
            R.shaft(x + h * 4.25, 23.0, 31.4, 0.24, -0.8)
        R.shaft(x, 23.0, 31.6, 0.30, -0.6)
        w = R.win(x - 1.5, 33.6, x + 1.5, 36.8)
        rr = np.hypot(R.X[w] - x, R.Y[w] - 35.3)
        R.put(w, R.on(1.15 - rr), -4.0, '#6a7696')
        R.put(w, R.on(0.16 - np.abs(rr - 1.15)), -0.7)
        R.tri(x, 38.0, 6.0, 44.5, 0.8, 0.45)
    for i, x in enumerate(BT):
        R.rect(x - 2.1, 22.0, x + 2.1, 23.2, 3.8)
        w = R.win(x - 1.4, 23.2, x + 1.4, 33)
        s = R.arch(w, x, 30.0, 2.5, 0.9)
        R.put(w, R.on(s), 0.6)
        R.man(x, 24.0, 6.2, 1.0, i, crown=1.0 * (i in (0, 3)), bulge=0.20)
        for h in (-1, 1):
            R.shaft(x + h * 1.55, 23.2, 31.0, 0.20, 2.7)
        R.tri(x, 30.8, 2.1, 35.6, 3.0, 0.35)
        R.crockets(x, 30.8, 2.1, 35.6, 5, 0.26, 0.7)
        for h in (-1, 1):
            R.tri(x + h * 1.75, 31.2, 0.5, 38.2, 2.8)
        w = R.win(x - 1.15, 34.5, x + 1.15, 47.0)
        hw = 1.15 * np.clip((47.0 - R.Y[w]) / 12.5, 0, 1)
        u = np.clip((R.X[w] - x) / np.maximum(hw, 1e-3), -1, 1)
        R.put(w, R.on(hw - np.abs(R.X[w] - x)), 2.4 + 1.3 * hw * (1 - np.abs(u)))
        R.crockets(x, 34.5, 1.15, 47.0, 10, 0.24, 0.8)

    # ------------------------------------------------------------------------------- the three portals
    def portal(x, wd, ys, e_, so, depth, n, zf, gb, gy, ga, ns):
        """opening wd wide, arch springing at ys, splayed over so metres and depth deep with n orders; gable half width gb from gy to ga"""
        top = ys + R.rise(wd, e_)
        for g in (-1, 1):
            R.rect(x + g * (gb + 0.1) - 0.5, 0, x + g * (gb + 0.1) + 0.5, gy + 2.0, zf - 0.2)
        R.tri(x, gy, gb, ga, zf, 0.62)
        w = R.win(x - gb, 0, x + gb, ga)
        lw = np.minimum(gb - np.abs(R.X[w] - x), (gy + 0.2) - R.Y[w])
        R.put(w, R.on(lw), zf)
        s = R.arch(w, x, ys, wd, e_)
        t = np.clip(s / so, 0, 1)
        roll = np.abs(np.sin(math.pi * n * t))
        Rr = wd * e_
        th = np.arctan2(np.maximum(R.Y[w] - ys, 0), np.abs(R.X[w] - x) + Rr - wd / 2)
        fig = (0.5 + 0.5 * np.cos(th * (Rr - s) * 2 * math.pi / 1.30)) ** 0.7 * (R.Y[w] > ys)
        fold = 0.5 + 0.5 * np.sin(th * (Rr - s) * 2 * math.pi / 0.26)
        R.put(w, R.on(s), zf - depth * t + roll * (0.30 + 0.34 * fig + 0.06 * fold * fig) * (s < so))
        # door and glazed tympanum
        hw = wd / 2 - so
        di = R.arch(w, x, ys, 2 * hw, e_ * wd / (2 * hw) * 0.78)
        R.put(w, R.on(di) * (R.Y[w] > ys), zf - depth - 1.0)
        glass(w, R.on(di) * (R.Y[w] > ys))
        cy_ = ys + 0.42 * hw + 0.25
        rr = np.hypot(R.X[w] - x, R.Y[w] - cy_)
        aa = np.arctan2(R.Y[w] - cy_, R.X[w] - x)
        br = np.minimum(np.abs(rr - 0.72 * hw) - 0.14, np.where((rr < 0.72 * hw) & (rr > 0.22 * hw), np.abs(rr * np.sin((aa / (math.pi / 4) - np.round(aa / (math.pi / 4))) * math.pi / 4)) - 0.08, 9))
        R.put(w, np.clip(-br * k + 0.5, 0, 1) * R.on(di) * (R.Y[w] > ys), zf - depth - 0.4)
        for g in (-1, 1):
            xa, xb = sorted((x + g * 0.40, x + g * hw))
            R.rect(xa, 0.4, xb, ys - 0.75, zf - depth - 1.1, '#7a3a22')
            ww = R.win(xa, 0.4, xb, ys - 0.75)
            R.put(ww, 1.0 * ((R.X[ww] - xa) % 0.52 < 0.10), None, '#3e1c12')
            for y in (1.6, 3.6, 5.4):
                if y < ys - 1.2:
                    R.rect(xa, y, xb, y + 0.22, zf - depth - 0.95, '#4a3a30')
        R.rect(x - hw, ys - 0.75, x + hw, ys + 0.15, zf - depth - 0.5)
        R.rect(x - 0.40, 0, x + 0.40, ys - 0.5, zf - depth - 0.3)
        R.man(x, 2.6, min(3.8, ys - 3.4), zf - depth, 7)
        # the great statues in the splays, canopies above, the draped plinth below
        for g in (-1, 1):
            for i in range(ns):
                f_ = (i + 0.5) / ns
                sx = x + g * (hw + 0.25 + (so - 0.35) * f_)
                zz = zf - depth * (1 - f_)
                R.rect(sx - 0.55, 2.9, sx + 0.55, 3.35, zz + 0.45)
                R.man(sx, 3.3, 3.75, zz, 3 * i + g, bulge=0.26)
                R.tri(sx, 7.0, 0.55, 8.2, zz + 0.6)
        w = R.win(x - gb, 0.3, x + gb, 2.8)
        s = R.arch(w, x, ys, wd, e_)
        R.put(w, 1.0 * (s < so), None, None, False, 0.10 * np.abs(np.sin(R.X[w] * 5.0)) * np.clip((2.8 - R.Y[w]) * 3, 0, 1))
        R.crockets(x, gy + 0.6, gb, ga, 9 if wd > 13 else 7, 0.46, 1.1)
        return top

    def gable_group(x, y, z, kind):
        if kind == 0:                                                       # a crowned pair on a bench, angels beside and above
            R.rect(x - 2.6, y, x + 2.6, y + 0.45, z + 0.7)
            R.man(x - 0.95, y + 0.4, 3.6, z, 1, 1.0, True)
            R.man(x + 0.95, y + 0.4, 3.6, z, 2, 1.0, True)
            for g in (-1, 1):
                R.man(x + g * 2.75, y + 0.1, 2.3, z, 4 + g)
                R.man(x + g * 1.25, y + 4.3, 1.5, z, 8 + g)
            for i in range(9):
                an = math.pi * (i + 0.5) / 9
                R.bump(x + 0.95 * math.cos(an), y + 4.5 + 1.35 * math.sin(an), 0.18, 0.30, 0.4)
        elif kind == 1:                                                     # a great cross between mourners
            R.rect(x - 0.17, y, x + 0.17, y + 5.4, z + 0.6)
            R.rect(x - 1.35, y + 3.55, x + 1.35, y + 3.9, z + 0.6)
            R.man(x, y + 1.0, 3.4, z + 0.45, 0)
            for g in (-1, 1):
                R.man(x + g * 1.25, y, 2.5, z, 5 + g)
                R.man(x + g * 2.25, y, 1.9, z, 9 + g)
        else:                                                               # a seated judge between angels
            R.man(x, y + 0.2, 4.0, z, 3, 0, True)
            for g in (-1, 1):
                R.man(x + g * 1.45, y, 2.6, z, 6 + g)
                R.man(x + g * 2.40, y, 1.8, z, 11 + g)
    portal(-17.3, 11.6, 8.2, 0.80, 2.9, 4.0, 4, 3.0, 6.3, 13.0, 25.0, 3)
    portal(17.3, 11.6, 8.2, 0.80, 2.9, 4.0, 4, 3.0, 6.3, 13.0, 25.0, 3)
    portal(0.0, 14.6, 8.6, 0.80, 3.9, 5.2, 5, 4.2, 8.0, 14.6, 29.0, 4)
    gable_group(0.0, 20.8, 4.2, 0)
    gable_group(-17.3, 17.8, 3.0, 1)
    gable_group(17.3, 17.8, 3.0, 2)
    for x in BT:                                                            # the row of statues goes on over the buttresses
        for i in (-1, 0, 1):
            R.rect(x + 1.15 * i - 0.5, 2.9, x + 1.15 * i + 0.5, 3.35, 3.8)
            R.man(x + 1.15 * i, 3.3, 3.75, 3.4, int(x) + i, bulge=0.26)
            R.tri(x + 1.15 * i, 7.0, 0.56, 8.3, 4.0)
        for y in (11.5, 16.5):
            R.rect(x - 1.95, y, x + 1.95, y + 0.4, 3.8)
        R.tri(x, 17.4, 1.7, 21.6, 3.9, 0.3)

    # ------------------------------------------------------------------------------- the gallery of kings
    R.rect(-27.3, 39.2, 27.3, 40.6, 3.0, r=0.3)
    R.rect(-27, 40.6, 27, 49.4, 1.9)
    n = 19
    p_ = 54.0 / n
    for i in range(n):
        x = -27 + p_ * (i + 0.5)
        w = R.win(x - p_ / 2, 40.6, x + p_ / 2, 49.4)
        s = R.arch(w, x, 46.2, p_ * 0.80, 0.85)
        R.put(w, R.on(s), 0.3)
        R.man(x, 41.2, 5.6, 0.7, i * 5 + 1, 1.0, bulge=0.20)
    for i in range(n + 1):
        R.shaft(-27 + p_ * i, 40.6, 46.6, 0.18, 2.2)
    for i in range(n):
        x = -27 + p_ * (i + 0.5)
        R.tri(x, 47.0, p_ * 0.47, 51.2, 2.5, 0.26)
        R.crockets(x, 47.0, p_ * 0.47, 51.2, 4, 0.20, 0.6)
    R.rect(-27, 48.9, 27, 49.5, 2.3)

    # ------------------------------------------------------------------------------- the towers
    for g in (-1, 1):
        x = g * 17.3
        R.rect(x - 8.6, 49.4, x + 8.6, 74.6, 0.0)
        for h in (-1, 1):
            xo = x + h * 2.75
            w = R.win(xo - 2.7, 51.0, xo + 2.7, 73)
            s = np.minimum(R.arch(w, xo, 66.0, 4.9, 0.95), R.Y[w] - 51.4)
            R.put(w, R.on(s), 0.2 - 1.2 * np.clip(s / 0.7, 0, 1) + 0.3 * np.abs(np.sin(math.pi * np.clip(s / 0.7, 0, 1) * 2)))
            s2 = s - 0.72
            R.put(w, R.on(s2), -5.0, b3_ramp((R.Y[w] - 50) / 22.0, (0, '#4a4a62'), (1.0, '#5f6a8a')))
            u = R.X[w] - xo                                                 # daylight through the opposite window
            hole = R.on(np.minimum(np.minimum(R.arch(w, xo - 0.35, 65.0, 2.5, 0.95), R.Y[w] - 54.5), 0.55 * 2.5 - np.abs(u + 0.35)))
            R.a[w] = R.a[w] * (1 - hole * R.on(s2) * 0.92)
            R.shaft(xo, 51.4, 66.0, 0.17, -0.6)
            R.a[R.win(xo - 0.2, 51.4, xo + 0.2, 66.0)] = np.maximum(R.a[R.win(xo - 0.2, 51.4, xo + 0.2, 66.0)], 0.0)
            for y in (56.6, 61.4):
                R.rect(xo - 1.8, y, xo + 1.8, y + 0.28, -0.9)
            R.tri(xo, 67.6, 2.9, 75.6, 0.9, 0.40)
            R.crockets(xo, 67.6, 2.9, 75.6, 6, 0.28, 0.7)
        R.shaft(x, 50.0, 67.5, 0.42, 0.6)
        R.rect(x - 9.0, 73.6, x + 9.0, 75.2, 1.3, r=0.25)
        w = R.win(x - 9.0, 73.9, x + 9.0, 74.9)
        R.put(w, 1.0 * (np.abs(((R.X[w] / 0.9) % 1) - 0.5) < 0.24), 0.6)
        for h in (-1, 1):                                                   # the open turrets at the corners
            xt, rt = x + h * 7.9, 2.0
            w = R.win(xt - rt, 49.4, xt + rt, 76)
            u = np.clip((R.X[w] - xt) / rt, -1, 1)
            on = R.on(rt - np.abs(R.X[w] - xt))
            R.put(w, on, 0.6 + 1.9 * np.sqrt(1 - u * u))
            ph = np.arcsin(u) / (math.pi / 5)
            fr = np.abs(ph - np.round(ph))
            yy = (R.Y[w] - 49.4) % 8.6
            op = (fr < 0.34) & (yy > 1.1) & (yy < 7.2 + 0.9 * (1 - (fr / 0.34) ** 2)) & (np.abs(u) < 0.96)
            R.put(w, op * on, -0.9, '#77789a')
            for j in range(4):
                R.rect(xt - rt - 0.25, 49.4 + 8.6 * j - 0.1, xt + rt + 0.25, 49.4 + 8.6 * j + 0.55, 2.7, r=0.2)
            w = R.win(xt - 1.9, 75.6, xt + 1.9, 79.9)
            hw = 1.75 * np.clip((79.9 - R.Y[w]) / 4.3, 0, 1)
            u = np.clip((R.X[w] - xt) / np.maximum(hw, 1e-3), -1, 1)
            R.put(w, R.on(hw - np.abs(R.X[w] - xt)), 1.2 + 1.2 * hw * (1 - np.abs(u)))
    # the wear of two hundred years: dark runs under the ledges
    run = b3_tx(X * 0.22, Y * 0.018, 1.2, 21)
    R.c *= (1 - 0.16 * np.clip(run - 0.3, 0, 1.4))[..., None]
    return R


def b3_townhouse(cv, cam, x0, x1, z, eave, ridge, wall, seed, lit, shade, deep=12.0, cloth=None, beam='#4a2e1e', gable=True):
    """a timber-framed house whose gable looks at the square"""
    xm = (x0 + x1) / 2

    def front(X, Y, Z, D_, x0=x0, x1=x1, l=0.62, seed=seed):
        st = 3.1
        u = (X - x0) / (x1 - x0)
        fl = np.floor((Y - 3.4) / st)
        v = (Y - 3.4) / st - fl
        n = max(3, int(round((x1 - x0) / 1.7)))
        c_ = u * n
        i = np.floor(c_)
        fx = c_ - i
        c = np.broadcast_to(C(wall), X.shape + (3,)) * (0.95 + 0.08 * b3_tx(X * 0.12, Y * 0.12, 1.6, 6))[..., None]
        dg = np.abs(fx - 0.5 - (v - 0.5) * np.where((i + fl) % 2 > 0, 0.95, -0.95))
        bm = np.minimum(np.minimum(fx, 1 - fx) * (x1 - x0) / n, np.minimum(v, 1 - v) * st)
        t = (bm < 0.13) | ((dg < 0.07) & ((i + 2 * fl + seed) % 3 == 0))
        wi = ((i + fl + seed) % 2 == 0) & (np.abs(fx - 0.5) < 0.30) & (np.abs(v - 0.55) < 0.27)
        wf = ((i + fl + seed) % 2 == 0) & (np.abs(fx - 0.5) < 0.38) & (np.abs(v - 0.55) < 0.33)
        up = Y > 3.4
        c = np.where((up & t)[..., None], C(beam), c)
        c = np.where((up & wf)[..., None], C('#6a452c'), c)
        c = np.where((up & wi)[..., None], C('#2c3148') + 0.22 * b3_hash(i, fl, seed)[..., None], c)
        if cloth is not None:                                               # carpets hung from the windows for the feast
            k = np.floor(i / 2) + fl
            c = np.where((up & (np.abs(fx - 0.5) < 0.36) & (v < 0.30) & ((i + fl + seed) % 2 == 0))[..., None], b3_ramp((b3_hash(i, fl, seed + 3)), (0, cloth[0]), (0.5, cloth[1]), (1, cloth[2])) * (0.8 + 0.25 * np.cos(X * 9))[..., None], c)
        d = np.abs(((X - x0) % 3.4) - 1.7)
        c = np.where((~up & (d < 1.15) & (Y < 2.6 + 0.5 * np.sqrt(np.clip(1 - (d / 1.15) ** 2, 0, 1))))[..., None], C('#2a1c1a'), c)
        c = np.where(((Y > 3.05) & (Y < 3.5))[..., None], C(beam) * 1.15, c)
        return c * b3_lit('#ffffff', l * np.ones_like(X), lit, shade)
    cam.paint(cv, [(x1, 0, z), (x1, 0, z + deep), (x1, eave, z + deep), (x1, eave, z)], lambda X, Y, Z, D_: front(Z, Y, X, D_, z, z + deep, 0.03, seed + 1))
    pts = [(x0, 0, z), (x1, 0, z), (x1, eave, z), (xm, ridge, z), (x0, eave, z)] if gable else [(x0, 0, z), (x1, 0, z), (x1, eave, z), (x0, eave, z)]
    slate = lambda X, Y, Z, D_: C('#7d4a3a') * b3_lit('#ffffff', 0.12, lit, shade) * (1 - 0.18 * ((Y / 0.6) % 1 > 0.8))[..., None]
    if gable:
        cam.paint(cv, [(x1 + 0.5, eave - 0.4, z - 0.6), (x1 + 0.5, eave - 0.4, z + deep), (xm, ridge + 0.2, z + deep), (xm, ridge + 0.2, z - 0.6)], slate)
    else:
        cam.paint(cv, [(x0 - 0.4, eave - 0.2, z - 0.5), (x1 + 0.4, eave - 0.2, z - 0.5), (x1 - 1.5, ridge, z + deep / 2), (x0 + 1.5, ridge, z + deep / 2)],
                  lambda X, Y, Z, D_: C('#8a5140') * b3_lit('#ffffff', 0.80, lit, shade) * (1 - 0.22 * ((Y / 0.55) % 1 > 0.8))[..., None])
    cam.paint(cv, pts, front)
    if gable:
        for g in (x0 - 0.5, x1 + 0.5):
            b3_ln(cv, cam.pp([(g, eave - 0.4, z - 0.3), (xm, ridge + 0.2, z - 0.3)]), 0.55 * cam.s((xm, ridge, z)), b3_lit('#9a6240', 0.7 if g < xm else 0.3, lit, shade).reshape(3))


def b3_herald(cv, x, b, s, coat, coat2, skin, hairc, ang):
    """a trumpeter of the crown, from the side, facing left: puffed sleeves, a tabard in two colours, a long silver-gilt trumpet with a cloth"""
    q = lambda u, v: (x - u * s, b - v * s)
    ow = dict(ol=0.55)
    for e, c in ((0.075, darken(coat2, 0.25)), (-0.045, coat2)):               # hose and shoes
        S(cv, KP.tube([q(e * 0.4, 0.46), q(e * 0.8 + 0.01, 0.25), q(e, 0.045)], [0.115 * s, 0.082 * s, 0.054 * s]), c, bv=0.024 * s, gl=0.2, sh=0.25, **ow)
        S(cv, KP.curve_m([q(e - 0.035, 0.055), q(e + 0.035, 0.055), q(e + 0.125, 0.012), q(e + 0.120, -0.006), q(e - 0.040, -0.006)], 4), '#3a2016', bv=0.012 * s, gl=0.4, sh=0.2, **ow)
    hx, hy, r = x - 0.045 * s, b - 0.900 * s, 0.082 * s
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    mx, my = hx - 0.92 * r, hy + 0.42 * r                                       # the mouthpiece
    t = lambda L, o=0.0: (mx - L * s * ca - o * s * sa, my - L * s * sa + o * s * ca)
    S(cv, KP.tube([q(-0.02, 0.735), q(0.135, 0.625), t(0.30)], [0.120 * s, 0.092 * s, 0.056 * s]), darken(coat, 0.30), bv=0.028 * s, gl=0.2, sh=0.25, **ow)      # the far arm
    body = KP.curve_m([q(0.015, 0.815), q(0.085, 0.760), q(0.110, 0.640), q(0.090, 0.520), q(0.135, 0.330), q(0.020, 0.300), q(-0.115, 0.335), q(-0.085, 0.520), q(-0.115, 0.650), q(-0.095, 0.770), q(-0.045, 0.812)], 5)
    S(cv, body, coat, bv=0.050 * s, gl=0.25, sh=0.4, **ow)
    half = KP.curve_m([q(0.000, 0.83), q(0.002, 0.55), q(0.012, 0.28), q(-0.20, 0.28), q(-0.20, 0.84)], 3) * body
    cv.over(lighten(coat2, 0.04), half * 0.92)
    KP.folds(cv, body, [[q(0.05, 0.56), q(0.07, 0.42), q(0.09, 0.31)], [q(-0.02, 0.56), q(-0.02, 0.42), q(-0.025, 0.31)], [q(-0.06, 0.56), q(-0.075, 0.42), q(-0.09, 0.32)]], 0.022 * s, 0.42)
    cv.over('#f4c65a', union(KP.tube([q(0.135, 0.340), q(0.020, 0.312), q(-0.115, 0.345)], [0.022 * s] * 3), KP.tube([q(0.0, 0.81), q(0.002, 0.55), q(0.010, 0.31)], [0.012 * s] * 3)) * 0.95)
    S(cv, KP.tube([q(0.092, 0.520), q(0.0, 0.505), q(-0.086, 0.520)], [0.034 * s] * 3), '#4a2a18', bv=0.008 * s, gl=0.4, sh=0.1)
    S(cv, KP.tube([(hx, hy + 0.55 * r), (x - 0.012 * s, b - 0.785 * s)], [0.95 * r, 1.05 * r]), darken(skin, 0.12), bv=0.02 * s, gl=0.1, sh=0)
    KP.head(cv, hx, hy, s, -1, skin)
    cv.over(np.clip(C(skin) * np.float32([1.10, 0.74, 0.68]), 0, 1), blur(ell(hx - 0.34 * r, hy + 0.36 * r, 0.40 * r, 0.32 * r), 0.10 * r) * 0.75)               # blown cheeks
    S(cv, KP.curve_m([(hx + 0.95 * r, hy + 0.95 * r), (hx + 1.10 * r, hy + 0.10 * r), (hx + 0.90 * r, hy - 0.60 * r), (hx - 0.20 * r, hy - 0.62 * r), (hx + 0.10 * r, hy - 0.10 * r), (hx + 0.30 * r, hy + 0.55 * r), (hx + 0.55 * r, hy + 1.00 * r)], 5), hairc, bv=0.016 * s, gl=0.35, sh=0.05)
    S(cv, KP.curve_m([(hx - 1.15 * r, hy - 0.50 * r), (hx - 0.95 * r, hy - 1.18 * r), (hx, hy - 1.48 * r), (hx + 1.05 * r, hy - 1.18 * r), (hx + 1.22 * r, hy - 0.45 * r), (hx, hy - 0.60 * r)], 5), coat2, bv=0.02 * s, gl=0.3, sh=0.15, **ow)
    S(cv, KP.tube([(hx + 0.5 * r, hy - 1.05 * r), (hx + 1.6 * r, hy - 2.0 * r), (hx + 2.7 * r, hy - 1.55 * r)], [0.22 * r, 0.62 * r, 0.14 * r]), '#fbf6ea', bv=0.012 * s, gl=0.3, sh=0.12)
    cl = [t(0.28 + 0.36 * v, 0.018 + 0.0) for v in np.linspace(0, 1, 7)] + [(t(0.28 + 0.36 * v, 0.018)[0] + 0.012 * s * math.sin(7 * v), t(0.28 + 0.36 * v, 0.018)[1] + (0.25 + 0.012 * math.sin(9 * v)) * s) for v in np.linspace(1, 0, 9)]      # the cloth under the trumpet
    cm = poly(cl)
    S(cv, cm, coat, bv=0.012 * s, gl=0.2, sh=0.25)
    x0_, x1_ = min(p[0] for p in cl), max(p[0] for p in cl)
    KP.folds(cv, cm, [[(x0_ + (x1_ - x0_) * e, hy - 0.5 * s), (x0_ + (x1_ - x0_) * (e + 0.02), hy), (x0_ + (x1_ - x0_) * e, hy + 0.3 * s)] for e in (0.2, 0.45, 0.72)], 0.026 * s, 0.42)
    cv.over('#ffd468', np.clip(cm - shift(cm, 0, -0.018 * s), 0, 1) * 0.95)
    tr = union(KP.tube([t(0.0), t(0.5), t(0.86)], [0.020 * s, 0.024 * s, 0.032 * s], 0.0), poly([t(0.84, -0.016), t(0.93, -0.030), t(1.00, -0.075), t(1.00, 0.075), t(0.93, 0.030), t(0.84, 0.016)]))
    S(cv, tr, '#f0c65a', bv=0.010 * s, gl=1.0, sh=0.35, ol=0.6)
    for L in (0.12, 0.50, 0.80):
        S(cv, KP.tube([t(L - 0.012), t(L + 0.012)], [0.042 * s] * 2, 0.0), '#ffe49a', bv=0.008 * s, gl=1.0, sh=0.1)
    cv.over('#fffbe4', KP.tube([t(0.05, -0.005), t(0.84, -0.008)], [0.005 * s, 0.008 * s], 0.0) * 0.9)
    S(cv, KP.tube([q(-0.035, 0.755), q(0.045, 0.590), t(0.175, 0.010)], [0.150 * s, 0.112 * s, 0.062 * s]), lighten(coat2, 0.06), bv=0.034 * s, gl=0.25, sh=0.4, **ow)       # the near arm, its hand under the tube
    for g in (0.155, 0.185, 0.215, 0.245):
        S(cv, KP.tube([t(g, 0.036), t(g + 0.004, 0.004), t(g + 0.004, -0.018)], [0.032 * s, 0.030 * s, 0.024 * s]), skin, bv=0.008 * s, gl=0.2, sh=0.12, ol=0.45)


def b3_canopy(cv, cam, cor, k0, e1, e2, LIT, SHD):
    """a cloth of blue and gold on four poles; e1, e2 = its directions on the ground"""
    y0, y1 = 3.45, 4.20
    for X, Z in cor:
        b3_ln(cv, [cam.p((X, 1.9, Z)), cam.p((X, y0 + 0.3, Z))], 0.13 * cam.s((X, 2, Z)), '#f0c04a')
    P = [np.array(k0) + e1 * a * 2.25 + e2 * b * 2.0 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    top = (float(k0[0]), y1 + 1.0, float(k0[1]))
    eye = np.array((cam.e[0], cam.e[2]))
    for i in range(4):
        p, q = P[i], P[(i + 1) % 4]
        d = (q - p) / np.hypot(*(q - p))
        n = np.array((d[1], -d[0]))
        if n @ (eye - p) <= 0:
            continue
        l = float(np.clip(n @ np.array((-0.60, -0.58)), 0, 1))
        cam.paint(cv, [(p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], y1, q[1]), (p[0], y1, p[1])],
                  lambda X, Y, Z, D_: np.where((Y < y0 + 0.16 + 0.07 * np.cos(((X - p[0]) * d[0] + (Z - p[1]) * d[1]) * 11))[..., None], C('#ffd860'), C('#2a50b0') * (0.80 + 0.28 * np.cos(((X - p[0]) * d[0] + (Z - p[1]) * d[1]) * 5.6))[..., None])
                  * b3_lit('#ffffff', l, LIT, SHD))
        cam.paint(cv, [(p[0], y1, p[1]), (q[0], y1, q[1]), top], b3_lit('#ecc050', 0.25 + 0.75 * l, LIT, SHD).reshape(3))
    (x, y), k = cam.p(top), cam.s(top)
    cv.over('#ffe48a', ell(x, y - 0.12 * k, 0.17 * k))

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
L0, L1 = XMIN - 0.06, XMAX + 0.06


def lx(pad=0.0):
    return pad if ICON else L0


def rx_(pad=0.0):
    return 1 - pad if ICON else L1


# ===================================================================================== people (thread-local copies)
MORE_POSES = {
    'look': dict(h=(-0.02, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                 a1=[(0.06, 0.62), (0.08, 0.47)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
    'bow': dict(h=(0.30, 0.50), n=(0.22, 0.52), p=(-0.02, 0.40), l1=[(0.06, 0.22), (0.04, 0.0)], l2=[(-0.04, 0.22), (-0.06, 0.0)],
                a1=[(0.26, 0.36), (0.30, 0.20)], a2=[(0.22, 0.36), (0.26, 0.20)]),
    'sit': dict(h=(0.02, 0.76), n=(0.0, 0.64), p=(-0.02, 0.32), l1=[(0.20, 0.32), (0.20, 0.0)], l2=[(0.17, 0.31), (0.15, 0.0)],
                a1=[(0.08, 0.46), (0.22, 0.46)], a2=[(0.06, 0.46), (0.18, 0.47)]),
    'candle': dict(h=(0.02, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                   a1=[(0.14, 0.66), (0.22, 0.78)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
    'carry': dict(h=(0.02, 0.92), n=(0.01, 0.80), p=(0.0, 0.46), l1=[(0.08, 0.25), (0.13, 0.0)], l2=[(-0.04, 0.23), (-0.10, 0.02)],
                  a1=[(0.10, 0.74), (0.06, 0.90)], a2=[(0.06, 0.74), (0.02, 0.90)]),
    'guard': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.05, 0.24), (0.07, 0.0)], l2=[(-0.04, 0.24), (-0.07, 0.0)],
                  a1=[(0.12, 0.62), (0.16, 0.66)], a2=[(-0.07, 0.62), (-0.08, 0.48)]),
}
HATM_KINDS = ('top', 'boater', 'bowler', 'wig', 'toque', 'basin', 'bonnet', 'long', 'bun', 'coif', 'veil', 'skull', 'futou', 'tonsure')


def figure(cv, cx, base, s, d=1, pose='stand', coat='#7a3a2a', legs=None, robe=None, skin=None, hat='hair', hatc=None, armc=None, sh=0.2):
    """A person (copied from icons_r11_wm.figure): round-8 hats, extra poses, robe = a long robe to the feet;
    hat may be a function hat(P) that draws custom headgear."""
    J = dict(MORE_POSES.get(pose) or POSES.get(pose)) if isinstance(pose, str) else dict(pose)
    P, T = pz(cx, base, s, d, **J)
    skin = SKINS[1] if skin is None else skin
    hx, hy = P['h']
    hr = s * 0.077
    back, top = (hat_m(hx, hy, hr, hat, d) if (isinstance(hat, str) and hat in HATM_KINDS) else (None, None))
    hc = (HATC.get(hat, '#2a1e16') if isinstance(hat, str) else '#2a1e16') if hatc is None else hatc
    seat = isinstance(pose, str) and pose in ('sit', 'kneel')
    if robe is not None and not seat:
        P.pop('l1', None)
        P.pop('l2', None)

    def before():
        if back is not None:
            S(cv, back, hc, bv=hr * 0.4, gl=0.25, sh=0.1, ol=0.45)
        if robe is not None:
            n_, p_ = P['n'], P['p']
            hem = base if not seat else p_[1] + s * 0.06
            S(cv, poly([(n_[0] - s * 0.09, n_[1] + s * 0.02), (n_[0] + s * 0.09, n_[1] + s * 0.02), (p_[0] + s * 0.15, hem), (p_[0] - s * 0.15, hem)]),
              vgrad(lighten(robe, 0.08), darken(robe, 0.2), n_[1], hem), bv=s * 0.04, gl=0.2, sh=sh, ol=0.5)

    def mid():
        if callable(hat):
            hat(P)
        elif hat in HEADGEAR and hat not in ('none',):
            headgear(cv, hat, hx, hy, s, d, hatc)
        elif top is not None:
            KP.put_on(cv, hat, top, hc, hx, hy, hr, d, skin)
    _fig(cv, P, s, coat, legc=legs, armc=armc, skin=skin, feet='#2a2018', mid=mid, before=before)
    return P


def broad_hat(cv, s, col='#1a1a1e', plume='#f4f2ec', brim=2.4):
    """-> hat(P): a broad-brimmed cavalier hat with an ostrich plume."""
    def f(P):
        hx, hy = P['h']
        rx, ry = s * 0.072, s * 0.082
        d = P.get('dir', 1)
        S(cv, ell(hx, hy - ry * 0.5, rx * brim, ry * 0.25), darken(col, 0.05), bv=rx * 0.15, gl=0.3, sh=0, ol=0.45)
        S(cv, ell(hx, hy - ry * 0.85, rx * 0.95, ry * 0.6) * band(-9, hy - ry * 0.5), col, bv=rx * 0.3, gl=0.3, sh=0, ol=0.45)
        S(cv, taper([(hx + d * rx * 0.3, hy - ry * 1.0), (hx - d * rx * 1.2, hy - ry * 1.5), (hx - d * rx * 2.4, hy - ry * 0.9)], rx * 0.7, rx * 0.35), plume, bv=rx * 0.2, gl=0.3, sh=0, ol=0.4)
    return f


def tudor_bonnet(cv, s, col='#141416', band_='#c8281e'):
    """-> hat(P): the Yeomen's flat black Tudor bonnet with a coloured band of ribbons."""
    def f(P):
        hx, hy = P['h']
        rx, ry = s * 0.072, s * 0.082
        S(cv, union(ell(hx, hy - ry * 0.75, rx * 1.55, ry * 0.32), rect(hx - rx * 1.0, hy - ry * 1.15, hx + rx * 1.0, hy - ry * 0.75), ell(hx, hy - ry * 1.15, rx * 1.0, ry * 0.2)),
          col, bv=rx * 0.25, gl=0.3, sh=0, ol=0.45)
        D(cv, rect(hx - rx * 1.0, hy - ry * 0.95, hx + rx * 1.0, hy - ry * 0.80), band_)
        for k in (-0.6, 0.0, 0.6):
            D(cv, ell(hx + k * rx, hy - ry * 0.87, rx * 0.18), '#2a5a3a')
    return f


# ===================================================================================== thread motifs
def lion_sejant(cv, cx, base, s, d=1, col=GOLD, roar=True):
    """A gilded lion sitting upright on its haunches, mane spread, mouth open (s = height)."""
    m = union(ell(cx - d * s * 0.06, base - s * 0.22, s * 0.26, s * 0.20), poly([(cx - d * s * 0.10, base - s * 0.30), (cx + d * s * 0.16, base - s * 0.70), (cx + d * s * 0.26, base - s * 0.60), (cx + d * s * 0.12, base - s * 0.18)]))
    S(cv, m, rgrad(cx - s * 0.1, base - s * 0.5, s * 0.9, lighten(col, 0.35), darken(col, 0.4)), bv=s * 0.06, gl=0.8, sh=0.4)
    S(cv, taper([(cx + d * s * 0.18, base - s * 0.55), (cx + d * s * 0.22, base - s * 0.02)], s * 0.10, s * 0.08), darken(col, 0.08), bv=s * 0.03, gl=0.8, sh=0.2)
    S(cv, ell(cx + d * s * 0.27, base - s * 0.03, s * 0.08, s * 0.04), col, bv=s * 0.02, gl=0.8, sh=0.2)
    mx, my = cx + d * s * 0.18, base - s * 0.72
    for rr, n_, dk in ((0.285, 15, 0.30), (0.225, 13, 0.14)):                                                          # the mane: two rings of pointed locks
        pts_ = []
        for i in range(2 * n_):
            a_ = math.pi * i / n_ + dk
            k_ = s * rr * ((1.0 + 0.16 * max(0.0, math.sin(a_))) if i % 2 else 0.80)
            pts_.append((mx + k_ * math.cos(a_ + (0.10 if i % 2 else 0)), my + s * 0.03 + k_ * 1.04 * math.sin(a_ + (0.10 if i % 2 else 0))))
        S(cv, KP.curve_m(pts_, 4), rgrad(mx - s * 0.05, my - s * 0.08, s * 0.4, lighten(col, 0.1), darken(col, 0.40 + dk)), bv=s * 0.035, gl=0.6, sh=0.25)
    S(cv, ell(mx + d * s * 0.05, my, s * 0.14, s * 0.15), rgrad(mx, my - s * 0.06, s * 0.25, lighten(col, 0.35), darken(col, 0.25)), bv=s * 0.04, gl=0.8, sh=0.1)
    S(cv, ell(mx + d * s * 0.10, my + s * 0.08, s * 0.09, s * 0.06), lighten(col, 0.15), bv=s * 0.03, gl=0.8, sh=0.1)          # the muzzle
    for k in (-1, 1):
        S(cv, ell(mx + d * s * 0.05 + k * s * 0.10, my - s * 0.13, s * 0.04, s * 0.035), col, bv=s * 0.015, gl=0.6, sh=0)     # ears
    if roar:
        D(cv, ell(mx + d * s * 0.11, my + s * 0.12, s * 0.05, s * 0.025), '#7a1a10')
    D(cv, ells([(mx + d * s * 0.02, my - s * 0.03, s * 0.02, s * 0.016), (mx + d * s * 0.13, my - s * 0.03, s * 0.02, s * 0.016)]), '#3a2a08')
    D(cv, ell(mx + d * s * 0.10, my + s * 0.05, s * 0.025, s * 0.015), '#5a3a10')
    thin(cv, line([(cx - d * s * 0.28, base - s * 0.10), (cx - d * s * 0.40, base - s * 0.30), (cx - d * s * 0.34, base - s * 0.42)], mw(0.012, 0.005)), darken(col, 0.1), sh=0.1)


def gold_tree(cv, cx, base, s, col=GOLD, birds=True):
    """The Magnaura's golden tree with mechanical singing birds on its branches."""
    thin(cv, line([(cx, base), (cx, base - s * 0.62)], mw(0.03, 0.012)), darken(col, 0.15), sh=0.3)
    br = [((cx, base - s * 0.40), (cx - s * 0.28, base - s * 0.70)), ((cx, base - s * 0.48), (cx + s * 0.26, base - s * 0.78)),
          ((cx, base - s * 0.60), (cx - s * 0.12, base - s * 0.94)), ((cx, base - s * 0.62), (cx + s * 0.12, base - s * 0.98))]
    for a, b in br:
        thin(cv, line([a, b], mw(0.018, 0.007)), darken(col, 0.1), sh=0.2)
    leaves = [(b[0] + (i - 1) * s * 0.06, b[1] + (i % 2) * s * 0.04) for a, b in br for i in range(3)]
    S(cv, union(*[ell(x, y, s * 0.05, s * 0.03) for x, y in leaves]), rgrad(cx, base - s * 0.8, s * 0.6, lighten(col, 0.4), darken(col, 0.2)), bv=0.006, gl=0.9, sh=0.2)
    if birds:
        for (x, y), c in zip([br[0][1], br[1][1], br[3][1]], ('#e8f0f0', '#7ad0c8', '#e8a0c0')):
            S(cv, union(ell(x, y - s * 0.03, s * 0.045, s * 0.03), ell(x + s * 0.04, y - s * 0.05, s * 0.022), poly([(x - s * 0.04, y - s * 0.03), (x - s * 0.08, y - s * 0.0), (x - s * 0.03, y - s * 0.01)])), c, bv=0.004, gl=0.7, sh=0.2)


def throne(cv, cx, base, s, col=GOLD, cushion='#7a1a4a'):
    """A Byzantine golden throne seen from the front: high rounded back, arms, a purple cushion (s = height)."""
    S(cv, union(rect(cx - s * 0.30, base - s * 0.62, cx + s * 0.30, base), ell(cx, base - s * 0.62, s * 0.30, s * 0.30) * band(-9, base - s * 0.62)),
      rgrad(cx - s * 0.1, base - s * 0.7, s * 0.9, lighten(col, 0.35), darken(col, 0.35)), bv=s * 0.06, gl=0.85, sh=0.4)
    D(cv, union(rect(cx - s * 0.20, base - s * 0.62, cx + s * 0.20, base - s * 0.30), ell(cx, base - s * 0.62, s * 0.20, s * 0.20) * band(-9, base - s * 0.62)), cushion)
    for k in (-1, 1):
        S(cv, rect(cx + k * s * 0.30 - s * 0.06, base - s * 0.40, cx + k * s * 0.30 + s * 0.06, base - s * 0.02), lighten(col, 0.1), bv=s * 0.03, gl=0.8, sh=0.3)
        S(cv, ell(cx + k * s * 0.30, base - s * 0.42, s * 0.07), lighten(col, 0.2), bv=s * 0.03, gl=0.9, sh=0.2)
    S(cv, rect(cx - s * 0.32, base - s * 0.32, cx + s * 0.32, base - s * 0.24), cushion, bv=s * 0.03, gl=0.4, sh=0.2)
    for k in (-0.15, 0.0, 0.15):
        D(cv, ell(cx + k * s, base - s * 0.82 + abs(k) * s * 0.3, s * 0.03), '#3ac8a0' if k else '#e83a5a')


def open_book(cv, cx, cy, w, h, cover='#5a1a2a', page='#f4ecd8', lines_=True):
    S(cv, poly([(cx - w / 2 - 0.02, cy - h * 0.40), (cx, cy - h * 0.34), (cx + w / 2 + 0.02, cy - h * 0.40), (cx + w / 2, cy + h / 2 + 0.02), (cx, cy + h / 2 + 0.04), (cx - w / 2, cy + h / 2 + 0.02)]), cover, bv=0.01, gl=0.3, sh=0.45)
    lp = poly([(cx - w / 2, cy - h * 0.44), (cx - w * 0.2, cy - h / 2), (cx, cy - h * 0.40), (cx, cy + h / 2), (cx - w * 0.2, cy + h * 0.44), (cx - w / 2, cy + h * 0.48)])
    rp = poly([(cx, cy - h * 0.40), (cx + w * 0.2, cy - h / 2), (cx + w / 2, cy - h * 0.44), (cx + w / 2, cy + h * 0.48), (cx + w * 0.2, cy + h * 0.44), (cx, cy + h / 2)])
    S(cv, lp, hgrad(page, darken(page, 0.12), cx - w / 2, cx), bv=0.01, gl=0.2, sh=0.1)
    S(cv, rp, hgrad(darken(page, 0.12), page, cx, cx + w / 2), bv=0.01, gl=0.2, sh=0.1)
    if lines_:
        cv.over('#6a5040', lines([((cx - w * 0.42, cy - h * 0.25 + i * h * 0.12), (cx - w * 0.06, cy - h * 0.27 + i * h * 0.12)) for i in range(6)] +
                                 [((cx + w * 0.06, cy - h * 0.27 + i * h * 0.12), (cx + w * 0.42, cy - h * 0.25 + i * h * 0.12)) for i in range(6)], mw(0.006, 0.0025)) * union(lp, rp) * 0.5)
    return lp, rp


def gothic_window(cv, x, y0, y1, w, glass='#3a5ab0', frame='#e8dcc0', mullions=2):
    m = union(rect(x - w / 2, y0 + w * 0.5, x + w / 2, y1), poly([(x - w / 2, y0 + w * 0.5), (x - w * 0.3, y0 + w * 0.1), (x, y0), (x + w * 0.3, y0 + w * 0.1), (x + w / 2, y0 + w * 0.5)]))
    S(cv, m, vgrad(lighten(glass, 0.25), darken(glass, 0.25), y0, y1), bv=0.004, gl=0.6, sh=0, ol=0.5)
    cv.over(frame, lines([((x + w * (k / (mullions + 1) - 0.5), y0 + w * 0.4), (x + w * (k / (mullions + 1) - 0.5), y1)) for k in range(1, mullions + 1)] +
                         [((x - w / 2, y0 + (y1 - y0) * 0.55), (x + w / 2, y0 + (y1 - y0) * 0.55))], mw(0.006, 0.0025)) * m * 0.9)
    return m


def pinnacle(cv, x, base, h, w=0.03, col='#e8dcc0'):
    S(cv, union(rect(x - w / 2, base - h * 0.55, x + w / 2, base), poly([(x - w * 0.6, base - h * 0.55), (x, base - h), (x + w * 0.6, base - h * 0.55)])), vgrad(lighten(col, 0.1), darken(col, 0.2), base - h, base), bv=0.004, gl=0.3, sh=0.25)


def crown_st(cv, cx, cy, s, gold=GOLD, cap='#5a1a6a', ermine=True):
    """A royal crown in the form of the restoration regalia: a jewelled circlet, crosses and fleurs, two arches
    over a purple velvet cap, an orb and cross at the top (s = height)."""
    w = s * 0.86
    S(cv, ell(cx, cy - s * 0.06, w * 0.46, s * 0.36) * band(-9, cy + s * 0.10), rgrad(cx - w * 0.15, cy - s * 0.25, s * 0.6, lighten(cap, 0.25), darken(cap, 0.35)), bv=s * 0.08, gl=0.4, sh=0.3)
    for k in (-1, 1):
        S(cv, arc(cx + k * w * 0.02, cy + s * 0.12, w * 0.40, s * 0.50, 180 if k < 0 else 270, 270 if k < 0 else 360, mw(0.03, 0.012)), gold, bv=0.008, gl=0.9, sh=0.2)
    S(cv, arc(cx, cy + s * 0.12, w * 0.10, s * 0.50, 180, 360, mw(0.028, 0.011)), gold, bv=0.008, gl=0.9, sh=0.2)
    for k in (-0.36, 0.0, 0.36):                                                        # crosses pattee and fleurs on the rim
        x = cx + k * w
        S(cv, union(rect(x - s * 0.025, cy + s * 0.02, x + s * 0.025, cy + s * 0.16), poly([(x - s * 0.07, cy + s * 0.05), (x - s * 0.02, cy + s * 0.08), (x - s * 0.02, cy + s * 0.11), (x - s * 0.07, cy + s * 0.14)]),
                    poly([(x + s * 0.07, cy + s * 0.05), (x + s * 0.02, cy + s * 0.08), (x + s * 0.02, cy + s * 0.11), (x + s * 0.07, cy + s * 0.14)])), gold, bv=0.006, gl=0.9, sh=0.2)
    S(cv, rrect(cx - w * 0.48, cy + s * 0.16, cx + w * 0.48, cy + s * 0.30, s * 0.04), rgrad(cx - w * 0.2, cy + s * 0.18, w, lighten(gold, 0.3), darken(gold, 0.3)), bv=s * 0.04, gl=0.9, sh=0.35)
    for i, x in enumerate(np.linspace(cx - w * 0.38, cx + w * 0.38, 5)):
        S(cv, ell(x, cy + s * 0.23, s * 0.035, s * 0.04), ('#c8283a', '#2a6ad8', '#1e9a5a', '#2a6ad8', '#c8283a')[i], bv=0.006, gl=0.9, sh=0.1)
    if ermine:
        S(cv, rrect(cx - w * 0.50, cy + s * 0.30, cx + w * 0.50, cy + s * 0.40, s * 0.04), '#f4f2ec', bv=s * 0.03, gl=0.3, sh=0.3)
        D(cv, ells([(cx + t * w, cy + s * 0.35, s * 0.012, s * 0.02) for t in np.linspace(-0.4, 0.4, 7)]), '#1a1a1a')
    oy = cy - s * 0.40
    S(cv, ell(cx, oy, s * 0.07), rgrad(cx - s * 0.02, oy - s * 0.02, s * 0.1, lighten(gold, 0.4), darken(gold, 0.3)), bv=0.01, gl=0.9, sh=0.2)
    S(cv, union(rect(cx - s * 0.015, oy - s * 0.17, cx + s * 0.015, oy - s * 0.05), rect(cx - s * 0.05, oy - s * 0.13, cx + s * 0.05, oy - s * 0.10)), gold, bv=0.004, gl=0.9, sh=0.2)


def orb(cv, cx, cy, r, gold=GOLD):
    S(cv, ell(cx, cy, r), rgrad(cx - r * 0.35, cy - r * 0.4, r * 1.6, lighten(gold, 0.45), darken(gold, 0.35)), bv=r * 0.3, gl=0.9, sh=0.4)
    D(cv, union(rect(cx - r, cy - r * 0.08, cx + r, cy + r * 0.08), rect(cx - r * 0.08, cy - r, cx + r * 0.08, cy)), lighten(gold, 0.15))
    for t in (-0.6, 0.0, 0.6):
        D(cv, ell(cx + t * r, cy, r * 0.09), '#2a6ad8' if t else '#c8283a')
    S(cv, union(rect(cx - r * 0.1, cy - r * 1.6, cx + r * 0.1, cy - r * 0.95), rect(cx - r * 0.3, cy - r * 1.42, cx + r * 0.3, cy - r * 1.24)), gold, bv=0.004, gl=0.9, sh=0.2)


def sceptre(cv, x0, y0, x1, y1, gold=GOLD):
    thin(cv, line([(x0, y0), (x1, y1)], mw(0.024, 0.01)), gold, sh=0.35)
    for t in (0.3, 0.6):
        q = (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)
        S(cv, ell(q[0], q[1], 0.018, 0.018), lighten(gold, 0.1), bv=0.004, gl=0.9, sh=0.1)
    S(cv, ell(x1, y1, 0.035), '#f0f4f8', bv=0.008, gl=0.9, sh=0.2)
    cv.add('#ffffff', star(x1 - 0.008, y1 - 0.01, 0.03, 4, 0.2) * 0.8)


# ===================================================================================== Court Ceremonial (Classical)
@building('classical', 'interior')
def hz_office_of_ceremonies(cv):
    cv.fill(vgrad('#5a2a5a', '#2e1430', 0.0, 0.62))                                                  # purple wall, a gold mosaic band
    D(cv, rect(-0.1, 0.10, 1.1, 0.16), '#c89a3a')
    cv.over('#f4d878', union(*[rect(x, 0.115, x + 0.02, 0.145) for x in np.arange(-0.1, 1.1, 0.04)]) * 0.6)
    for x in (0.16, 0.84):
        S(cv, rect(x - 0.05, 0.16, x + 0.05, 0.62), vgrad('#a8384a', '#5a1a2a', 0.16, 0.62), bv=0.012, gl=0.5, sh=0.3)   # porphyry columns
    S(cv, rect(-0.1, 0.62, 1.1, 1.1), vgrad('#e8e2d4', '#a8a090', 0.62, 1.0), bv=0.008, sh=0.3)
    open_book(cv, 0.50, 0.74, 0.70, 0.28, cover='#5a1a2a')
    cv.over('#c8281e', union(rect(0.20, 0.66, 0.30, 0.68), rect(0.68, 0.66, 0.80, 0.68)) * 0.0)
    D(cv, rect(0.495, 0.86, 0.505, 0.97), '#a8281e')
    # the staff of office laid across, gilded knob at its head
    S(cv, taper([(0.08, 0.92), (0.84, 0.50)], 0.035, 0.028), vgrad('#7a4a24', '#3a2010', 0.5, 0.92), bv=0.008, gl=0.4, sh=0.45)
    for t in (0.25, 0.5, 0.75):
        q = (0.08 + 0.76 * t, 0.92 - 0.42 * t)
        D(cv, rot(rect(q[0] - 0.008, q[1] - 0.022, q[0] + 0.008, q[1] + 0.022), 29, q[0], q[1]), GOLD)
    S(cv, ell(0.86, 0.49, 0.055), rgrad(0.84, 0.47, 0.08, '#fff0a0', '#a8781a'), bv=0.016, gl=0.9, sh=0.4)
    S(cv, ell(0.86, 0.43, 0.02), GOLD, bv=0.004, gl=0.9, sh=0.2)


@wonder('classical', 'hall', people='none', splash=lambda cv: _magnaura_splash(cv))
def hz_magnaura(cv):
    cv.fill(vgrad('#3a1a3a', '#1e0e20', 0.0, 0.74))
    cv.over('#c89a3a', band(0.04, 0.10))
    cv.over('#ffe08a', union(*[ell(x, 0.07, 0.008) for x in np.arange(XMIN, XMAX, 0.03)]) * 0.6)
    cv.add('#c89a3a', blur(ell(0.5, 0.20, 0.5, 0.22), 0.08) * 0.35)                                   # gold mosaic glow of the apse
    for x in ((0.06, 0.94) if ICON else (-0.20, 0.06, 0.94, 1.20)):
        S(cv, rect(x - 0.045, 0.10, x + 0.045, 0.80), vgrad('#ece6dc', '#a8a094', 0.1, 0.8), bv=0.01, gl=0.4, sh=0.3)
        S(cv, rect(x - 0.06, 0.10, x + 0.06, 0.14), GOLD, bv=0.006, gl=0.7, sh=0.2)
    cv.over(vgrad('#8a3040', '#4a1420', 0.74, 1.0), band(0.74, 1.02))                                  # porphyry floor
    cv.over('#e8d8c8', lines([((x, 0.74), (x - 0.2, 1.0)) for x in np.arange(XMIN, XMAX + 0.2, 0.12)], mw(0.006, 0.0025)) * band(0.74, 1.02) * 0.3)
    # the throne raised high on its column, the lions at its foot, the tree beside it
    S(cv, rect(0.40, 0.48, 0.60, 0.86), vgrad('#a8384a', '#5a1a2a', 0.48, 0.86), bv=0.012, gl=0.5, sh=0.4)
    S(cv, rect(0.37, 0.46, 0.63, 0.50), GOLD, bv=0.006, gl=0.8, sh=0.3)
    S(cv, rect(0.34, 0.86, 0.66, 0.92), GOLD, bv=0.006, gl=0.7, sh=0.35)
    throne(cv, 0.50, 0.46, 0.32)
    lion_sejant(cv, 0.24, 0.92, 0.30, d=1)
    lion_sejant(cv, 0.76, 0.92, 0.30, d=-1)
    gold_tree(cv, 0.86 if ICON else 0.96, 0.74, 0.40)


def _magnaura_splash(cv):
    # the envoy bowing low before the throne; the robed emperor raised high; courtiers along the columns
    S(cv, KP.curve_m([(0.452, 0.385), (0.548, 0.385), (0.572, 0.440), (0.576, 0.462), (0.424, 0.462), (0.428, 0.440)], 5), '#4a1558', bv=0.012, gl=0.3, sh=0.15)      # the robe over the knees
    KP.bust(cv, 0.50, 0.352, 0.052, 0.062, 0.50, 0.290, 0.034, '#5a1a6a', SKINS[1], '#4a3222', front=True, sh=0.1)
    beard = KP.curve_m([(0.471, 0.300), (0.480, 0.312), (0.500, 0.309), (0.520, 0.312), (0.529, 0.300), (0.524, 0.322), (0.500, 0.337), (0.476, 0.322)], 4)
    cv.over('#4a3222', beard * 0.85)
    S(cv, rect(0.466, 0.243, 0.534, 0.264), GOLD, bv=0.004, gl=0.8, sh=0.1)                              # the crown, its jewels and pendants
    S(cv, ells([(0.500, 0.238, 0.009, 0.010), (0.478, 0.241, 0.005, 0.006), (0.522, 0.241, 0.005, 0.006)]), GOLD, bv=0.003, gl=0.8, sh=0)
    cv.over('#c8203a', ells([(0.500, 0.254, 0.006, 0.006)]))
    cv.over('#2a9a7a', ells([(0.480, 0.254, 0.004, 0.004), (0.520, 0.254, 0.004, 0.004)]))
    cv.over('#f4ecd8', ells([(k, 0.268 + 0.010 * j, 0.0035, 0.0045) for k in (0.462, 0.538) for j in range(4)]))
    D(cv, union(rect(0.488, 0.345, 0.512, 0.462), KP.tube([(0.452, 0.352), (0.500, 0.372), (0.548, 0.352)], [0.018, 0.020, 0.018])), GOLD)
    cv.over('#c8203a', ells([(0.500, 0.372 + 0.026 * j, 0.005, 0.006) for j in range(4)]))
    figure(cv, 1.06, 0.96, 0.28, d=-1, pose='bow', coat='#5a4a3a', robe='#5a4a3a', hat='hair', hatc='#6a4a2a')
    for i, x in enumerate((-0.22, -0.14, 1.20)):
        figure(cv, x, 0.96, 0.26, d=1 if x < 0.5 else -1, pose='look', coat=('#e8e0d0', '#2a4a7a', '#8a2a3a')[i], robe=('#e8e0d0', '#2a4a7a', '#8a2a3a')[i], hat='hair')


# ===================================================================================== Coronation Rites (Medieval)
@building('medieval', 'interior')
def hz_chapel_royal(cv):
    cv.fill(vgrad('#e8dcc0', '#a89878', 0.0, 0.70))
    gothic_window(cv, 0.50, 0.04, 0.40, 0.28, glass='#3a5ab0', mullions=2)
    for x0 in (0.08, 0.68):                                                                        # organ pipes on the screen
        S(cv, rect(x0, 0.10, x0 + 0.24, 0.50), '#6a4424', bv=0.008, sh=0.3)
        for i in range(6):
            h = 0.30 - abs(i - 2.5) * 0.04
            x = x0 + 0.02 + i * 0.037
            S(cv, union(rect(x, 0.46 - h, x + 0.026, 0.46), poly([(x, 0.46 - h), (x + 0.013, 0.46 - h - 0.02), (x + 0.026, 0.46 - h)])), hgrad('#f0e0a0', '#a88a3a', x, x + 0.026), bv=0.004, gl=0.8, sh=0.2)
    cv.over(vgrad('#8a6a48', '#4a3420', 0.70, 1.0), band(0.70, 1.02))
    for x0, x1 in ((-0.1, 0.30), (0.70, 1.1)):                                                     # carved oak choir stalls
        S(cv, rect(x0, 0.54, x1, 0.90), vgrad('#7a4a24', '#3a2010', 0.54, 0.9), bv=0.01, gl=0.3, sh=0.4)
        for x in np.arange(x0 + 0.04, x1, 0.09):
            S(cv, poly([(x - 0.03, 0.54), (x, 0.46), (x + 0.03, 0.54)]), '#6a3e1e', bv=0.004, gl=0.3, sh=0.2)
            D(cv, union(rect(x - 0.03, 0.60, x + 0.03, 0.74), ell(x, 0.60, 0.03, 0.02)), '#2a1608', depth=-1)
    # the choir lectern with one open book, red and white choir robes hung beside it
    S(cv, rect(0.47, 0.66, 0.53, 0.94), '#5a3418', bv=0.006, gl=0.3, sh=0.4)
    S(cv, rect(0.40, 0.92, 0.60, 0.96), '#5a3418', bv=0.006, sh=0.3)
    S(cv, poly([(0.30, 0.66), (0.70, 0.66), (0.66, 0.58), (0.34, 0.58)]), '#6a3e1e', bv=0.008, gl=0.3, sh=0.4)
    open_book(cv, 0.50, 0.55, 0.44, 0.14, cover='#a8281e')
    cv.over('#2a1e14', lines([((0.32 + 0.04 * i, 0.53), (0.32 + 0.04 * i, 0.555)) for i in range(9)], mw(0.006, 0.002)) * 0.5)
    for x, c in ((0.15, '#c8281e'), (0.85, '#c8281e')):
        S(cv, poly([(x - 0.07, 0.94), (x - 0.05, 0.62), (x + 0.05, 0.62), (x + 0.07, 0.94)]), c, bv=0.012, gl=0.3, sh=0.35)
        S(cv, poly([(x - 0.08, 0.80), (x - 0.06, 0.60), (x + 0.06, 0.60), (x + 0.08, 0.80), (x, 0.83)]), '#f8f6f0', bv=0.012, gl=0.3, sh=0.25)
        S(cv, ell(x, 0.585, 0.04, 0.02), '#4a3420', bv=0.004, gl=0.4, sh=0.2)


@wonder('medieval', 'town', flank=['town'], tod='day', people='none', ground='#c8bca0', splash=lambda cv: _reims_splash(cv))
def hz_reims_cathedral(cv):
    LIT, SHD = '#ffe2aa', '#747cae'
    R = b3_reims_front(lamp=1.0 if ICON else 0.30)
    px = lambda x, y: ((x + 29.0) * R.k, (R.h - y) * R.k)
    if ICON:
        im, a = R.light(lit='#ffe6ae', shade='#aaa4bc')
        k = 0.92 / 43.0
        b3_set(cv, b3_cv2.GaussianBlur(im, (0, 0), 0.8), b3_cv2.GaussianBlur(a, (0, 0), 0.8), [px(-21.5, 0), px(21.5, 0), px(21.5, 46), px(-21.5, 46)], [(0.04, 0.955), (0.96, 0.955), (0.96, 0.955 - 46 * k), (0.04, 0.955 - 46 * k)])
        return
    rn = np.random.default_rng(1429)
    sun = (-0.60, 0.55, -0.58)
    cam = B3Cam((40.0, 5.0, -68.0), yaw=-21.5, f=0.665, cx=0.64, cy=0.75)
    lit = lambda c, l: b3_lit(c, l, LIT, SHD).reshape(3)
    # ------------------------------------------------------------------------------- a summer evening, clouds in the low sun
    KS.free_sky(cv, '#2f6cc0', '#f6dcb0', '#fff0d2', horizon=0.74, clouds=0.60, shade='#8896c0', glow_=0.16)
    cv.add('#ffc070', np.exp(-((YN - 0.70) / 0.20) ** 2) * np.clip(0.75 - 0.6 * XN, 0, 1) * 0.35)
    # ------------------------------------------------------------------------------- the nave behind the towers, in the shade: roof, flying buttresses
    lead = lambda X, Y, Z, D_: C('#8f9ab4') * b3_lit('#ffffff', 0.10, LIT, SHD) * (1 - 0.14 * (np.abs(((Z / 1.4) % 1) - 0.5) > 0.44))[..., None]
    cam.paint(cv, [(9.4, 38.5, 19), (9.4, 38.5, 135), (0, 56, 135), (0, 56, 19)], lead)
    pane = lambda X, Y, Z, D_, y0, y1: (np.abs(((Z - 22.2) / 7.5) % 1 - 0.5) < 0.30) & (Y > y0) & (Y < y1 - 3 * np.abs(((Z - 22.2) / 7.5) % 1 - 0.5))
    wall_ = lambda y0, y1: (lambda X, Y, Z, D_: np.where(pane(X, Y, Z, D_, y0, y1)[..., None], C('#2f3658'), C('#dcc59a') * b3_lit('#ffffff', 0.04, LIT, SHD) * (0.95 + 0.06 * b3_tx(Z * 0.05, Y * 0.05, 1.5, 8))[..., None]))
    cam.paint(cv, [(9, 18, 19), (9, 18, 135), (9, 38.6, 135), (9, 38.6, 19)], wall_(22, 37))
    cam.paint(cv, [(20, 15, 19), (20, 15, 135), (9, 20, 135), (9, 20, 19)], lead)
    cam.paint(cv, [(20, 0, 19), (20, 0, 135), (20, 15.4, 135), (20, 15.4, 19)], wall_(4, 14))
    for i in range(14, -1, -1):
        z = 25.5 + 7.5 * i
        l = 0.75 * float(b3_sm(48, 62, z))
        for y0, y1 in ((29.5, 36.0), (22.0, 29.0)):
            cam.paint(cv, [(20.5, y0, z), (9, y1, z), (9, y1 - 1.7, z), (14, y1 - 4.4, z), (20.5, y0 - 2.4, z)], lit('#e2cb9e', l))
        cam.box(cv, (20, 26.5), (0, 31.5), (z, z + 1.8), '#e2cb9e', sun, LIT, SHD, l)
        for x in (21.6, 25.0):
            cam.paint(cv, [(x - 1.2, 31.5, z), (x + 1.2, 31.5, z), (x, 43.0, z)], lit('#ecd8ac', l + 0.05))
            cam.paint(cv, [(x + 1.2, 31.5, z), (x + 1.2, 31.5, z + 1.8), (x, 43.0, z + 0.9)], lit('#d0ba92', 0.02))
    # ------------------------------------------------------------------------------- the west front and the shaded side of the right tower
    im, a = R.light(lit='#ffe0a2', shade='#a3a2c8')
    sh_, _ = R.light(lit=LIT, shade='#8a90bc', sunny=0.0)
    q = lambda x, y: px(x, y)
    b3_set(cv, sh_, a, [q(8.1, 0), q(27.2, 0), q(27.2, 80), q(8.1, 80)], cam.pp([(27, 0, 0), (27, 0, 19), (27, 80, 19), (27, 80, 0)]), 7)
    b3_set(cv, im, a, [q(-29, 0), q(29, 0), q(29, 80), q(-29, 80)], cam.pp([(-29, 0, 0), (29, 0, 0), (29, 80, 0), (-29, 80, 0)]))

    # ------------------------------------------------------------------------------- the square
    def ground(X, Y, Z, D_):
        tn, jt = b3_blocks(X, Z, 1.9, 1.2, 6, 0.03 + 0.0022 * D_)
        c = C('#e2cda4') * (0.93 + 0.13 * tn + 0.05 * b3_tx(X * 0.03, Z * 0.03, 1.6, 4))[..., None] * (1 - 0.24 * jt * np.clip(30 / D_, 0.1, 1))[..., None]
        s = np.zeros_like(X)
        for t in np.arange(0.5, 32, 1.6):                               # the shadow of the house at the left
            x, z, h = X + sun[0] * t, Z + sun[2] * t, sun[1] * t
            top = 12.0 + 7.0 * np.clip(1 - np.abs(x + 36.5) / 7.5, 0, 1)
            s = np.maximum(s, b3_sm(-44.4, -43.6, x) * b3_sm(-28.6, -29.4, x) * b3_sm(-46.4, -45.6, z) * b3_sm(-29.6, -30.4, z) * b3_sm(top + 0.6, top - 0.6, h))
        return c * b3_lit('#ffffff', 0.82 * (1 - s), LIT, SHD)
    cam.paint(cv, [(-400, 0, -66), (300, 0, -66), (300, 0, 60), (-400, 0, 60)], ground)
    b3_set(cv, im, a, [q(-29, 0), q(29, 0), q(29, 80), q(-29, 80)], cam.pp([(-29, 0, 0), (29, 0, 0), (29, 80, 0), (-29, 80, 0)]))
    cv.add('#ffd79a', np.exp(-((YN - 0.80) / 0.075) ** 2) * b3_sm(0.30, 0.42, XN) * b3_sm(0.84, 0.72, XN) * 0.20)      # golden dust over the square
    # the row of houses at the left, the archbishop's hall at the right
    walls = ('#f2dcae', '#e8b98a', '#f4e6c8', '#d9a878', '#efd0b0', '#e6d8b4', '#f0c79a')
    x = -190.0
    i = 0
    while x < -38:
        w_ = 10.0 + 3.0 * rn.random()
        b3_townhouse(cv, cam, x, x + w_, -5.0 + 2 * rn.random(), 11.5 + 3 * rn.random(), 19.5 + 3.5 * rn.random(), walls[i % 7], i, LIT, SHD, cloth=('#a82a34', '#2a4a9a', '#e0a83a') if i % 3 else None)
        x += w_ + 0.3
        i += 1
    hall = lambda X, Y, Z, D_: np.where(((np.abs(((X - 30) / 6.2) % 1 - 0.5) < 0.22) & (Y > 5) & (Y < 13.2 - 6 * np.abs(((X - 30) / 6.2) % 1 - 0.5)))[..., None], C('#33395c'), C('#ead3a2') * b3_lit('#ffffff', 0.66, LIT, SHD) * (1 - 0.10 * b3_blocks(X, Y, 1.6, 0.8, 2, 0.08)[1])[..., None])
    cam.paint(cv, [(33, 16.5, 9.5), (110, 16.5, 9.5), (108, 27, 16), (35, 27, 16)], lambda X, Y, Z, D_: C('#6f7f9c') * b3_lit('#ffffff', 0.72, LIT, SHD) * (1 - 0.12 * ((X / 1.3) % 1 > 0.86))[..., None])
    cam.paint(cv, [(34, 0, 10), (109, 0, 10), (109, 17, 10), (34, 17, 10)], hall)
    for i in range(12):
        cam.box(cv, (33.4 + 6.2 * i, 34.6 + 6.2 * i), (0, 18.5), (8.6, 10), '#ead3a2', sun, LIT, SHD)
        x, y = cam.p((34 + 6.2 * i, 18.5, 9))
        k = cam.s((34 + 6.2 * i, 18.5, 9))
        b3_fill(cv, [(x - 0.7 * k, y), (x + 0.7 * k, y), (x, y - 3.4 * k)], lit('#f0dcae', 0.7))
    for x, z, s in ((118, 2, 15), (127, -6, 18), (112, -12, 13)):              # trees of the palace garden
        p, k = cam.p((x, 0, z)), cam.s((x, 0, z))
        KS.tree(cv, p[0], p[1], s * k, leaf='#5f8a3a')
    b3_townhouse(cv, cam, -44, -29, -46.0, 12.0, 20.0, '#eec894', 3, LIT, SHD, 16.0, ('#a82a34', '#23489c', '#e0a83a'))
    for i, (h_, t_) in enumerate(((0.32, 26), (0.64, 26), (0.96, 26))):          # steps before the doors
        cam.box(cv, (-27.5 + 0.5 * i, 27.5 - 0.5 * i), (h_ - 0.32, h_), (-8.5 + 1.1 * i, 0.0 if i == 2 else -7.4 + 1.1 * i), '#ecdab4', sun, LIT, SHD)

    # ------------------------------------------------------------------------------- the carpet, the crowd, the procession
    A, Q, B = np.array((0.0, -7.8)), np.array(b3_ground(cam, 0.485, 0.868)), np.array(b3_ground(cam, 0.185, 1.03))
    path = lambda t: A * (1 - t) ** 2 + 2 * Q * t * (1 - t) + B * t * t
    T_ = np.linspace(0, 1, 60)
    P = np.array([path(t) for t in T_])
    d = np.gradient(P, axis=0)
    d /= np.hypot(d[:, 0], d[:, 1])[:, None]
    n = np.stack([-d[:, 1], d[:, 0]], 1)
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    rib = lambda a_, b_: [cam.p((x, 0.0, z)) for x, z in P + n * a_] + [cam.p((x, 0.0, z)) for x, z in (P + n * b_)[::-1]]
    b3_fill(cv, rib(-1.75, 1.75), lit('#e8b23c', 0.8))
    b3_fill(cv, rib(-1.45, 1.45), lambda X, Y: b3_lit('#b0202c', 0.80 + 0.12 * b3_tx(X * 3, Y * 9, 1.2, 8), LIT, SHD))
    KM = 1.32                                                                     # people a little larger than the building's scale
    folk = []

    def shadow(X, Z, h):
        p0, p1 = cam.p((X, 0, Z)), cam.p((X + 1.05 * h, 0, Z + 1.0 * h))
        k = cam.s((X, 0, Z))
        b3_ln(cv, [p0, ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2), p1], [0.42 * k, 0.50 * k, 0.24 * k], '#5a4a70', 0.50)

    def add(X, Z, h, fn):
        folk.append((cam.d((X, 0, Z)), X, Z, h, fn))
    cols = ('#a8323a', '#2f4f98', '#4f7a3c', '#8a5a34', '#6a3f7a', '#c8923a', '#3f7f88', '#b8603a', '#7a7f8c', '#d8c8a8', '#5a2a30', '#2f5a4a')
    sk = ('#ecc4a4', '#e0b08a', '#d09a72', '#c08a62')
    tries = 0
    got = []
    while len(got) < 150 and tries < 6000:
        tries += 1
        x, y = rn.uniform(-0.27, 1.27), 0.812 + 0.215 * rn.random() ** 1.5
        X, Z = b3_ground(cam, x, y)
        dd = np.hypot(P[:, 0] - X, P[:, 1] - Z)
        j = int(dd.argmin())
        side = float((np.array((X, Z)) - P[j]) @ n[j])
        if dd[j] < 4.3 or dd[j] > (17 if Z < -30 else 26) or (x > 0.93 and y > 0.90) or (x > 0.62 and y > 0.965) or Z > -9.5:
            continue
        if any((X - a_) ** 2 + ((Z - b_) * 0.8) ** 2 < 1.25 ** 2 for a_, b_ in got):
            continue
        got.append((X, Z))
        # which way do they look: towards the carpet
        w_ = P[j] - np.array((X, Z))
        back = float(w_[0] * cam.w[0] + w_[1] * cam.w[2]) > 1.5
        lk = float(np.sign(w_[0] * cam.r[0] + w_[1] * cam.r[2]))
        k_ = int(rn.integers(0, 1000))
        add(X, Z, (1.62 + 0.18 * rn.random()) * KM, lambda p, s, k_=k_, back=back, lk=lk: b3_mini(cv, p[0], p[1], s, cols[k_ % 12], sk[k_ % 4], ('hood', 'coif', 'cap', 'bare', 'veil', 'cap', 'bare', 'hood')[k_ % 8],
            ('#7a2a30', '#f2ead8', '#2a3a6a', '#4a3020', '#f4efe2', '#6a2a2a', '#a87a42', '#3f5a34')[k_ % 8], k_ % 3 != 0, back, (0, 0, 1, 2, 0, 3)[k_ % 6], 1 if k_ % 2 else -1, look=lk))
    for i, s_ in enumerate(np.arange(4, L[-1] - 2, 5.2)):                          # men-at-arms hold the way free
        j = int(np.searchsorted(L, s_))
        for g in (-1, 1):
            X, Z = P[j] + n[j] * g * 3.1

            def guard(p, s, g=g):
                b3_ln(cv, [(p[0] + 0.21 * s, p[1]), (p[0] + 0.21 * s, p[1] - 1.42 * s)], 0.030 * s, '#7a5232')
                b3_mini(cv, p[0], p[1], s, '#35599c', sk[1], 'helm', '#c8ccd4', False, g > 0, 0, 1, legs='#b8323a')
                b3_fill(cv, [(p[0] + 0.21 * s, p[1] - 1.62 * s), (p[0] + 0.235 * s, p[1] - 1.42 * s), (p[0] + 0.34 * s, p[1] - 1.44 * s), (p[0] + 0.35 * s, p[1] - 1.27 * s), (p[0] + 0.23 * s, p[1] - 1.24 * s), (p[0] + 0.185 * s, p[1] - 1.42 * s)], '#e6ecf4')
            add(X, Z, 1.80 * KM, guard)

    def walk(s_, off, h, fn):
        j = int(np.clip(np.searchsorted(L, s_), 0, len(L) - 1))
        X, Z = P[j] + n[j] * off
        add(X, Z, h * KM, fn)

    def candle(p, s, col='#f6f0e2'):
        b3_mini(cv, p[0], p[1], s, col, sk[0], 'bare', '#6a4a2c', True, True, 3)
        b3_ln(cv, [(p[0] + 0.12 * s, p[1] - 0.60 * s), (p[0] + 0.12 * s, p[1] - 1.02 * s)], 0.036 * s, '#fff6dc')
        b3_fill(cv, [(p[0] + 0.12 * s + 0.030 * s * math.cos(a_), p[1] - 1.07 * s + 0.055 * s * math.sin(a_)) for a_ in np.arange(0, 6.28, 0.6)], '#ffc84a')

    def cope(p, s, col, hat, hc, staff=False):
        b3_mini(cv, p[0], p[1], s, col, sk[0], hat, hc, True, True, 0)
        b3_ln(cv, [(p[0], p[1] - 0.80 * s), (p[0], p[1] - 0.03 * s)], 0.055 * s, '#f0c050', 0.95)
        b3_ln(cv, [(p[0] - 0.18 * s, p[1] - 0.045 * s), (p[0], p[1] - 0.025 * s), (p[0] + 0.18 * s, p[1] - 0.045 * s)], 0.040 * s, '#f0c050', 0.95)
        if staff:
            a_ = np.linspace(-0.4, 4.6, 12)
            b3_ln(cv, [(p[0] + 0.24 * s, p[1]), (p[0] + 0.24 * s, p[1] - 1.18 * s)] + [(p[0] + 0.24 * s + 0.055 * s - 0.055 * s * math.cos(v), p[1] - 1.20 * s - 0.065 * s * math.sin(v)) for v in a_[1:]], 0.030 * s, '#f4cc58')
    LL = L[-1]
    walk(3.0, 0.0, 1.75, lambda p, s: (b3_ln(cv, [(p[0], p[1] - 0.6 * s), (p[0], p[1] - 1.75 * s)], 0.040 * s, '#ffd860'), b3_ln(cv, [(p[0] - 0.13 * s, p[1] - 1.52 * s), (p[0] + 0.13 * s, p[1] - 1.52 * s)], 0.040 * s, '#ffd860'),
                                        b3_mini(cv, p[0], p[1], s, '#f6f0e2', sk[0], 'bare', '#5a4030', True, True, 2)))
    for i, s_ in enumerate(np.arange(5.5, 0.40 * LL, 2.4)):
        for g in (-0.75, 0.75):
            walk(s_, g, 1.70, candle if i % 2 == 0 else (lambda p, s: b3_mini(cv, p[0], p[1], s, '#3a3040', sk[0], 'bare', '#8a7a6a', True, True, 3)))
    for i, s_ in enumerate((0.45 * LL, 0.45 * LL + 2.8)):
        for g in (-0.80, 0.80):
            walk(s_, g, 1.75, lambda p, s, i=i, g=g: cope(p, s, ('#fbf6e8', '#b83a4a')[(i + (g > 0)) % 2], 'mitre', '#fffaf0', g > 0))
    for i, s_ in enumerate((0.58 * LL, 0.58 * LL + 2.6, 0.58 * LL + 5.0)):
        for g in (-0.85, 0.85):
            walk(s_, g, 1.78, lambda p, s, i=i, g=g: cope(p, s, ('#7a2a8a', '#2f6f4a', '#c8602a', '#23489c', '#a8283a', '#e0a83a')[2 * i + (g > 0)], ('crown', 'cap', 'crown')[i], ('#ffd050', '#5a2030', '#ffd050')[i]))

    def king(p, s):
        """the king from behind: blue mantle edged with ermine, its train spread out over the carpet, a cape of ermine, the crown"""
        x, y = p
        tr = b3_cr([(x - 0.17 * s, y - 0.62 * s), (x + 0.17 * s, y - 0.62 * s), (x + 0.27 * s, y - 0.08 * s), (x + 0.12 * s, y + 0.20 * s), (x - 0.36 * s, y + 0.30 * s), (x - 0.46 * s, y + 0.15 * s), (x - 0.28 * s, y - 0.08 * s)], 6)
        c = np.array((x - 0.06 * s, y - 0.10 * s))
        b3_fill(cv, tr + (0.05 * s, 0.03 * s), '#4a2040', 0.55)
        b3_fill(cv, c + (tr - c) * 1.13, '#fdf8ee')
        b3_fill(cv, tr, lambda X, Y: b3_lit('#2a52b8', np.clip(0.72 - 1.2 * (X - x) / s + 0.20 * np.sin((X - x) / s * 26 + (Y - y) / s * 9), 0.08, 1), LIT, SHD))
        for u, v in ((-0.08, -0.42), (0.06, -0.38), (-0.12, -0.24), (0.02, -0.22), (0.14, -0.20), (-0.18, -0.06), (-0.04, -0.04), (0.10, -0.03), (-0.30, 0.08), (-0.16, 0.10), (-0.01, 0.10), (0.09, 0.10), (-0.32, 0.20), (-0.18, 0.20)):
            b3_fill(cv, [(x + u * s, y + (v - 0.030) * s), (x + (u + 0.020) * s, y + v * s), (x + u * s, y + (v + 0.030) * s), (x + (u - 0.020) * s, y + v * s)], '#ffd860')
        b3_mini(cv, x, y - 0.16 * s, 0.84 * s, '#2a52b8', sk[0], 'crown', '#ffd050', True, True, 0)
        b3_fill(cv, tr[tr[:, 1] < y - 0.30 * s], '#2a52b8')
        cp = [(x - 0.150 * s, y - 0.79 * s), (x, y - 0.83 * s), (x + 0.150 * s, y - 0.79 * s), (x + 0.185 * s, y - 0.60 * s), (x, y - 0.55 * s), (x - 0.185 * s, y - 0.60 * s)]
        b3_fill(cv, b3_cr(cp, 6), lambda X, Y: b3_lit('#fffaf0', np.clip(0.8 - 2.2 * (X - x) / s, 0.1, 1), LIT, SHD))
        for u, v in ((-0.10, 0.70), (0.0, 0.66), (0.10, 0.70), (-0.05, 0.60), (0.05, 0.60), (-0.12, 0.62), (0.13, 0.62), (0.0, 0.76)):
            b3_ln(cv, [(x + u * s, y - v * s), (x + u * s, y - (v - 0.035) * s)], 0.018 * s, '#2a2228')
    s_ = 0.905 * LL
    j = int(np.searchsorted(L, s_))
    kx, kz = P[j]
    KH = 2.05 * KM

    def bearer(p, s):
        b3_mini(cv, p[0], p[1], s, '#e6c25a', sk[1], 'bare', '#6a4426', False, True, 1, 1, legs='#a82a3a')
    e1 = np.array((cam.r[0], cam.r[2])) * math.cos(0.22) + np.array((cam.w[0], cam.w[2])) * math.sin(0.22)      # the canopy stands almost square to us
    e2 = np.array((-e1[1], e1[0]))
    cor = [tuple(np.array((kx, kz)) + e1 * a_ + e2 * b_) for a_, b_ in ((-1.95, 1.7), (1.95, 1.7), (-1.95, -1.7), (1.95, -1.7))]
    for (X, Z) in cor:
        add(X, Z, 1.76 * KM, bearer)
    add(kx, kz, KH, king)
    for g in (-0.9, 0.7):
        walk(s_ + 3.4, g, 1.35, lambda p, s: b3_mini(cv, p[0], p[1], s, '#f4ecd8', sk[0], 'bare', '#c89a4a', False, True, 2, legs='#2f4f98'))
    folk.sort(key=lambda f_: -f_[0])
    done = False
    for dep, X, Z, h, fn in folk:
        if not done and dep < cam.d((kx, 0, kz - 2.2)):                           # the canopy over the king
            b3_canopy(cv, cam, cor, (kx, kz), e1, e2, LIT, SHD)
            done = True
        shadow(X, Z, h)
        fn(cam.p((X, 0, Z)), h * cam.s((X, 0, Z)))
    if not done:
        b3_canopy(cv, cam, cor, (kx, kz), e1, e2, LIT, SHD)
    # ------------------------------------------------------------------------------- rooks round the towers, two heralds of the crown in front
    for x, y, s in ((0.30, 0.13, 0.011), (0.335, 0.10, 0.009), (0.27, 0.19, 0.008), (0.56, 0.205, 0.008), (0.60, 0.17, 0.007), (0.86, 0.10, 0.012), (0.91, 0.15, 0.009), (0.885, 0.21, 0.008), (0.20, 0.27, 0.008)):
        a_ = rn.uniform(-0.4, 0.4)
        b3_ln(cv, [(x - s, y - 0.55 * s * (1 + a_)), (x - 0.45 * s, y - 0.35 * s), (x, y), (x + 0.45 * s, y - 0.42 * s), (x + s, y - 0.62 * s * (1 - a_))], [0.0012, 0.0036, 0.0050, 0.0036, 0.0012], '#1c1a26')
    b3_herald(cv, 1.185, 1.045, 0.315, '#23489c', '#c02c38', '#e2b18a', '#8a5a2c', 33)
    b3_herald(cv, 1.075, 1.085, 0.345, '#23489c', '#c02c38', '#ecc4a0', '#3a2618', 30)


def _reims_splash(cv):
    """the coronation procession is part of the scene itself"""
    return


# ===================================================================================== Orders of Knighthood (Medieval)
@building('medieval', 'interior')
def hz_heralds_college(cv):
    cv.fill(vgrad('#5a3a28', '#2e1e14', 0.0, 1.0))
    cv.over('#3a2414', lines([((x, 0.0), (x, 1.0)) for x in np.arange(0.0, 1.05, 0.2)], mw(0.01, 0.004)) * 0.6)
    # a long armorial roll unrolled behind
    S(cv, rect(0.06, 0.70, 0.94, 0.82), vgrad('#f4ead0', '#c8b488', 0.7, 0.82), bv=0.008, gl=0.2, sh=0.4)
    for i, x in enumerate(np.arange(0.12, 0.94, 0.10)):
        c = ('#2a4a9a', '#a8281e', '#2a6a3a', '#e8c040')[i % 4]
        S(cv, poly([(x - 0.03, 0.72), (x + 0.03, 0.72), (x + 0.03, 0.77), (x, 0.80), (x - 0.03, 0.77)]), c, bv=0.003, gl=0.4, sh=0.1, ol=0.4)
    for x in (0.06, 0.94):
        S(cv, ell(x, 0.76, 0.03, 0.07), '#d8c49a', bv=0.008, gl=0.3, sh=0.3)
    # the herald's trumpet behind the shield
    S(cv, union(taper([(0.10, 0.20), (0.80, 0.56)], 0.022, 0.03), rot(ell(0.86, 0.59, 0.07, 0.10), 63, 0.86, 0.59)), vgrad('#ffe890', '#a8781a', 0.2, 0.66), bv=0.01, gl=0.9, sh=0.4)
    D(cv, rot(ell(0.86, 0.59, 0.05, 0.075), 63, 0.86, 0.59), '#5a3a0a')
    # the shield, quartered red and blue: gold lions in the red, gold towers in the blue
    sh_m = poly([(0.26, 0.16), (0.74, 0.16), (0.74, 0.44), (0.50, 0.68), (0.26, 0.44)])
    S(cv, sh_m, '#c8a040', bv=0.02, gl=0.7, sh=0.5)
    inner = poly([(0.29, 0.19), (0.71, 0.19), (0.71, 0.43), (0.50, 0.64), (0.29, 0.43)])
    for (x0, y0, x1, y1), c in (((0.29, 0.19, 0.50, 0.41), '#b8221e'), ((0.50, 0.19, 0.71, 0.41), '#22408a'), ((0.29, 0.41, 0.50, 0.70), '#22408a'), ((0.50, 0.41, 0.71, 0.70), '#b8221e')):
        S(cv, rect(x0, y0, x1, y1) * inner, c, bv=0.006, gl=0.4, sh=0, ol=0.35)
    for (x, y) in ((0.395, 0.30), (0.605, 0.50)):                                                # lions rampant, simplified
        S(cv, union(ell(x, y, 0.04, 0.06), ell(x + 0.02, y - 0.06, 0.03), poly([(x - 0.02, y + 0.04), (x - 0.05, y + 0.09), (x - 0.01, y + 0.06)]),
                    poly([(x + 0.02, y + 0.03), (x + 0.05, y + 0.09), (x + 0.03, y + 0.04)]), line([(x - 0.03, y), (x - 0.07, y - 0.05)], mw(0.014, 0.006)), line([(x + 0.03, y - 0.03), (x + 0.07, y - 0.08)], mw(0.014, 0.006))),
          GOLD, bv=0.004, gl=0.8, sh=0.1, ol=0.4)
    for (x, y) in ((0.605, 0.30), (0.395, 0.50)):
        S(cv, union(rect(x - 0.035, y - 0.03, x + 0.035, y + 0.06), *[rect(x + k * 0.025 - 0.01, y - 0.06, x + k * 0.025 + 0.01, y - 0.03) for k in (-1, 0, 1)]), GOLD, bv=0.004, gl=0.8, sh=0.1, ol=0.4)
        D(cv, union(rect(x - 0.01, y + 0.02, x + 0.01, y + 0.06), ell(x, y + 0.02, 0.01)), '#22408a')


@wonder('medieval', 'town', flank=['trees'], tod='day', people='none', ground='#7a9a5a', splash=lambda cv: _garter_splash(cv))
def hz_st_georges_chapel(cv):
    if not ICON:
        _garter_choir(cv)
        return
    stone = '#e8dcc0'
    S(cv, rect(0.04, 0.34, 0.96, 0.86), vgrad(lighten(stone, 0.08), darken(stone, 0.2), 0.34, 0.86), bv=0.01, gl=0.2, sh=0.4)
    S(cv, rect(0.02, 0.30, 0.98, 0.35), lighten(stone, 0.1), bv=0.006, sh=0.3)
    crenels = Z()
    for x in np.arange(0.04, 0.96, 0.04):
        crenels = union(crenels, rect(x, 0.27, x + 0.02, 0.305))
    S(cv, crenels, stone, bv=0.003, sh=0.2)
    for i, x in enumerate(np.linspace(0.13, 0.87, 5)):                                          # tall traceried windows between buttresses
        gothic_window(cv, x, 0.38, 0.80, 0.12, glass='#3a5aa8', frame=stone, mullions=3)
    for x in np.linspace(0.04, 0.96, 6):
        S(cv, rect(x - 0.02, 0.34, x + 0.02, 0.86), lighten(stone, 0.05), bv=0.004, sh=0.3)
        pinnacle(cv, x, 0.30, 0.12, w=0.03, col=stone)
        S(cv, union(ell(x, 0.14, 0.022, 0.026), rect(x - 0.012, 0.15, x + 0.012, 0.18)), '#d8c8a0', bv=0.004, gl=0.4, sh=0.2)     # a heraldic beast on each pinnacle
        D(cv, ell(x + 0.012, 0.13, 0.008, 0.006), '#c8a040')
    S(cv, rect(0.02, 0.86, 0.98, 0.90), darken(stone, 0.1), bv=0.004, sh=0.3)


def _garter_choir(cv):
    """Splash: the choir of St George's: fan vault, oak stalls, the knights' helms, crests and swords above them."""
    stone = '#e8dcc0'
    vy = 0.47                                                                              # one point perspective towards the east window
    q = lambda X, Y, z: (0.5 + X / z, vy + Y / z)
    ze = 3.7
    cv.fill(vgrad('#efe4c8', '#a89878', 0.0, 0.8))
    cv.img = np.clip(cv.img * (0.94 + 0.12 * noise(cv.rng, 7, 3)[..., None]), 0, 1)
    ribs = []
    for zm in np.arange(0.8, ze, 0.55):                                                     # the fan vault: ribs spread from every shaft
        for side in (-1, 1):
            for u in np.linspace(-1, 1, 7):
                a, b = q(side * 0.80, -0.46, zm), q(side * 0.06, -0.86, max(0.62, zm + 0.52 * u))
                m_ = q(side * 0.56, -0.76, max(0.66, zm + 0.26 * u))
                ribs.append(((a, m_, b), 0.0075 / zm))
    for pts, w in ribs:
        r_ = line(bez(pts[0], pts[1], pts[2], 12), max(0.0022, w))
        cv.over('#8a7a5c', shift(r_, 0.004, 0.005) * 0.42)
        cv.over('#fbf4e0', r_ * 0.85)
    for zm in np.arange(0.8 + 0.275, ze, 0.55):                                             # bosses along the crown of the vault
        x_, y_ = q(0, -0.86, zm)
        S(cv, ell(x_, y_, 0.030 / zm, 0.020 / zm), GOLD, bv=0.004, gl=0.7, sh=0.2, ol=0.4)
    x0, y0 = q(-0.80, -0.46, ze)
    x1, y1 = q(0.80, 0.50, ze)
    yc = q(0, -0.86, ze)[1]
    ew = poly([(x0, y1), (x0, y0)] + bez((x0, y0), (x0 + 0.035, yc + 0.012), (0.5, yc), 12) + bez((0.5, yc), (x1 - 0.035, yc + 0.012), (x1, y0), 12) + [(x1, y0), (x1, y1)])
    S(cv, ew, vgrad('#e4d8bc', '#b0a080', yc, y1), bv=0.004, gl=0.1, sh=0)                               # the east wall under the last arch of the vault
    gx0, gx1, gy0, gy1 = 0.5 - 0.158, 0.5 + 0.158, 0.262, 0.545
    gm = gothic_window(cv, 0.50, gy0, gy1, gx1 - gx0, glass='#3a5ab0', frame=stone, mullions=6)
    r2 = np.random.default_rng(77)
    for i in range(7):                                                                      # figures in coloured glass between the mullions
        xa = gx0 + (gx1 - gx0) * (i + 0.5) / 7
        for j in range(4):
            ya = gy0 + 0.055 + 0.060 * j
            c_ = ('#e0483a', '#f0c040', '#3f8fe0', '#48a860', '#a860c8', '#f4ecd0')[int(r2.integers(0, 6))]
            cv.over(c_, union(ell(xa, ya + 0.012, 0.0135, 0.022), ell(xa, ya - 0.014, 0.007, 0.008)) * gm * 0.85)
    cv.glow(gm, '#cfe0ff', 0.05, 0.45)
    S(cv, rect(0.42, 0.555, 0.58, y1), '#a8281e', bv=0.004, gl=0.3, sh=0.2)                 # the altar, its gold cloth, candles
    cv.over('#e8c060', union(rect(0.42, 0.555, 0.58, 0.565), rect(0.496, 0.565, 0.504, y1)))
    for x in (0.45, 0.55):
        S(cv, rect(x - 0.002, 0.530, x + 0.002, 0.555), '#f8f0dc', bv=0, sh=0)
        glowdot(cv, x, 0.526, 0.004, '#ffe090', 0.9)
    fl = poly([q(-0.80, 0.52, ze), q(0.80, 0.52, ze), q(0.80, 0.52, 0.55), q(-0.80, 0.52, 0.55)])
    cv.over(vgrad('#d8d0c0', '#efe8da', 0.60, 1.0), fl)                                      # black and white marble
    zz = 0.52 / np.maximum(YN - vy, 1e-3)
    xx = (XN - 0.5) * zz
    chk = ((np.floor(xx / 0.16 + 100) + np.floor(zz / 0.16)) % 2).astype(np.float32)
    cv.over('#2a2622', fl * blur(chk, 0.0015) * 0.86)
    cv.add('#cfe0ff', blur(ell(0.5, 0.80, 0.16, 0.14), 0.05) * fl * 0.20)                    # light of the window on the floor
    heral = (('#b8281e', '#f0c84a', 'chev'), ('#2a4a9a', '#f4f0e4', 'bend'), ('#f0c84a', '#2a2622', 'quar'), ('#f4f0e4', '#a8281e', 'pale'), ('#2f7a42', '#f0c84a', 'fess'), ('#6a2a7a', '#f4f0e4', 'chev'),
             ('#2a2622', '#e8b83a', 'bend'), ('#a8281e', '#f4f0e4', 'quar'))
    zs = np.arange(3.20, 0.7, -0.40)
    for n_, z in enumerate(zs):                                                             # the stalls, bay by bay, from the altar towards us
        zb, za = z + 0.20, max(0.55, z - 0.20)
        for side in (-1, 1):
            X = side * 0.80
            dim = 0.10 if side > 0 else 0.0
            wood = lambda t: darken(t, dim)
            S(cv, poly([q(X, -0.02, zb), q(X, -0.02, za), q(X, 0.52, za), q(X, 0.52, zb)]), vgrad(wood('#8a5a2e'), wood('#3a2212'), vy, vy + 0.5 / z), bv=0.008 / z, gl=0.3, sh=0.3)
            ap = [q(X, 0.40, zb), q(X, 0.13, zb), q(X, 0.07, z), q(X, 0.13, za), q(X, 0.40, za)]
            nb = poly([((p[0] - q(X, 0.2, z)[0]) * 0.72 + q(X, 0.2, z)[0], p[1]) for p in ap])
            cv.over('#1e120a', nb * 0.80)                                                    # the seat in its niche
            cv.over(wood('#a8281e'), poly([q(X, 0.36, zb - 0.05), q(X, 0.36, za + 0.05), q(X, 0.40, za + 0.05), q(X, 0.40, zb - 0.05)]) * 0.9)
            cp = [q(X, -0.02, zb), q(X, -0.10, zb - 0.06), q(X, -0.24, z), q(X, -0.10, za + 0.06), q(X, -0.02, za), q(X * 0.93, 0.03, za), q(X * 0.93, 0.03, zb)]
            S(cv, poly(cp), vgrad(wood('#a06c38'), wood('#6a4020'), vy - 0.24 / z, vy), bv=0.010 / z, gl=0.4, sh=0.35)      # the carved canopy
            tx, ty = q(X, -0.105, z)
            D(cv, union(ell(tx, ty, 0.016 / z, 0.024 / z), ell(tx, ty + 0.03 / z, 0.010 / z, 0.018 / z)), '#3a2212', depth=-1)
            hx, hy = q(X * 0.97, -0.300, z)                                                  # the helm: a steel sallet with a gold torse and its crest
            k = 1.0 / z
            c1, c2, kind = heral[(2 * n_ + (side > 0)) % 8]
            mant = KP.curve_m([(hx - 0.030 * k, hy - 0.030 * k), (hx - 0.058 * k, hy + 0.005 * k), (hx - 0.050 * k, hy + 0.050 * k), (hx - 0.024 * k, hy + 0.066 * k), (hx + 0.024 * k, hy + 0.066 * k),
                               (hx + 0.050 * k, hy + 0.050 * k), (hx + 0.058 * k, hy + 0.005 * k), (hx + 0.030 * k, hy - 0.030 * k)], 4)
            S(cv, mant, c1, bv=0.010 * k, gl=0.3, sh=0.25)
            S(cv, KP.curve_m([(hx - 0.034 * k, hy + 0.040 * k), (hx - 0.036 * k, hy - 0.010 * k), (hx, hy - 0.046 * k), (hx + 0.036 * k, hy - 0.010 * k), (hx + 0.034 * k, hy + 0.040 * k), (hx, hy + 0.060 * k)], 4),
              vgrad('#f4f8fc', '#7a828e', hy - 0.05 * k, hy + 0.06 * k), bv=0.012 * k, gl=0.9, sh=0.2)
            cv.over('#14161a', union(rect(hx - 0.026 * k, hy - 0.004 * k, hx + 0.026 * k, hy + 0.006 * k), rect(hx - 0.003 * k, hy + 0.006 * k, hx + 0.003 * k, hy + 0.046 * k)) * 0.85)
            S(cv, rrect(hx - 0.034 * k, hy - 0.048 * k, hx + 0.034 * k, hy - 0.034 * k, 0.006 * k), GOLD, bv=0.004 * k, gl=0.8, sh=0.1)
            if n_ % 3 == 0:                                                                  # crests: a demi-eagle, a tower, a plume
                cr = union(ell(hx, hy - 0.080 * k, 0.012 * k, 0.026 * k), poly([(hx - 0.008 * k, hy - 0.070 * k), (hx - 0.046 * k, hy - 0.118 * k), (hx - 0.030 * k, hy - 0.062 * k)]),
                           poly([(hx + 0.008 * k, hy - 0.070 * k), (hx + 0.046 * k, hy - 0.118 * k), (hx + 0.030 * k, hy - 0.062 * k)]), ell(hx + side * -0.008 * k, hy - 0.112 * k, 0.010 * k))
            elif n_ % 3 == 1:
                cr = union(rect(hx - 0.018 * k, hy - 0.100 * k, hx + 0.018 * k, hy - 0.048 * k), *[rect(hx + (j - 1) * 0.016 * k - 0.006 * k, hy - 0.114 * k, hx + (j - 1) * 0.016 * k + 0.006 * k, hy - 0.098 * k) for j in range(3)])
            else:
                cr = union(*[KP.tube([(hx, hy - 0.048 * k), (hx + j * 0.020 * k, hy - 0.092 * k), (hx + j * 0.040 * k, hy - 0.104 * k)], [0.012 * k, 0.020 * k, 0.012 * k]) for j in (-1, 0, 1)])
            S(cv, cr, c2, bv=0.007 * k, gl=0.5, sh=0.15)
            xa, ya = q(side * 0.80, -0.74, z)                                                # the banner on its pole, square to the aisle
            xb, yb = q(side * 0.47, -0.74, z)
            S(cv, line([(xa, ya), (xb, yb)], 0.012 * k), '#8a6a3a', bv=0.003 * k, gl=0.4, sh=0.2)
            S(cv, ell(xb, yb, 0.012 * k), GOLD, bv=0.004 * k, gl=0.8, sh=0.1)
            x0_, x1_ = min(xb, q(side * 0.75, 0, z)[0]), max(xb, q(side * 0.75, 0, z)[0])
            yt, h_ = ya + 0.004 * k, 0.27 * k
            w_ = x1_ - x0_
            us = np.linspace(0, 1, 13)
            bn = poly([(x0_ + u * w_, yt) for u in us] + [(x0_ + u * w_, yt + h_ + 0.008 * k * math.sin(7 * u + n_)) for u in us[::-1]])
            S(cv, bn, c1, bv=0.006 * k, gl=0.2, sh=0.35, ol=0.5)
            mx, my = x0_ + w_ / 2, yt + h_ / 2
            fg = {'chev': lambda: line([(x0_, my + 0.30 * h_), (mx, my - 0.18 * h_), (x1_, my + 0.30 * h_)], 0.20 * h_), 'bend': lambda: line([(x0_, yt), (x1_, yt + h_)], 0.24 * h_),
                  'quar': lambda: union(rect(x0_, yt, mx, my), rect(mx, my, x1_, yt + h_ * 1.1)), 'pale': lambda: rect(mx - 0.16 * w_, yt, mx + 0.16 * w_, yt + h_ * 1.1), 'fess': lambda: rect(x0_, my - 0.15 * h_, x1_, my + 0.15 * h_)}[kind]()
            cv.over(c2, fg * bn * 0.95)
            if kind in ('fess', 'pale'):
                cv.over(c1, union(*[star(mx + (j * 0.26 * w_ if kind == 'fess' else 0), my + (j * 0.26 * h_ if kind == 'pale' else 0), 0.085 * h_, 5, 0.45) for j in (-1, 0, 1)]) * bn)
            KP.folds(cv, bn, [[(x0_ + u * w_, yt), (x0_ + (u + 0.03) * w_, my), (x0_ + u * w_, yt + h_)] for u in (0.18, 0.46, 0.78)], 0.075 * w_, 0.34)
            cv.over('#e8c060', shift(line([(x0_ + u * w_, yt + h_ + 0.008 * k * math.sin(7 * u + n_)) for u in us], 0.008 * k), 0, -0.004 * k) * 0.9)
    for x, b, s in ((0.435, 0.905, 0.27), (0.575, 0.935, 0.29)):                              # two knights in blue velvet mantles walk up to the altar
        KP.street(cv, x, b, s, '#20306e', hat='broad', hatc='#16161c', skin='#d8a888', sh=0.35)
        S(cv, KP.robe_m([(x - 0.10 * s, b - 0.78 * s), (x + 0.10 * s, b - 0.78 * s), (x + 0.24 * s, b - 0.02 * s), (x - 0.24 * s, b - 0.02 * s)]), vgrad('#3448a0', '#182458', b - 0.8 * s, b), bv=0.012, gl=0.35, sh=0.3)
        KP.drape(cv, KP.robe_m([(x - 0.10 * s, b - 0.78 * s), (x + 0.10 * s, b - 0.78 * s), (x + 0.24 * s, b - 0.02 * s), (x - 0.24 * s, b - 0.02 * s)]), [(x - 0.10 * s, b - 0.78 * s), (x + 0.10 * s, b - 0.78 * s), (x + 0.24 * s, b - 0.02 * s), (x - 0.24 * s, b - 0.02 * s)], 0.34)
        S(cv, KP.tube([(x - 0.12 * s, b - 0.765 * s), (x, b - 0.735 * s), (x + 0.12 * s, b - 0.765 * s)], [0.030 * s, 0.034 * s, 0.030 * s]), '#f4f0e6', bv=0.004, gl=0.3, sh=0.1)
        S(cv, union(*[KP.tube([(x + 0.02 * s, b - 0.985 * s), (x + (0.05 + 0.03 * j) * s, b - (1.06 + 0.015 * j) * s), (x + (0.12 + 0.03 * j) * s, b - (1.02 + 0.02 * j) * s)], [0.020 * s, 0.036 * s, 0.018 * s]) for j in range(3)]),
          '#fbfaf4', bv=0.006, gl=0.3, sh=0.1)                                                 # white ostrich plumes
    cv.mul(np.clip((np.abs(XN - 0.5) - 0.42) * 1.6, 0, 1), 0.35)


def _garter_splash(cv):
    pass


@building('renaissance', 'interior')
def hz_noble_academy(cv):
    cv.fill(vgrad('#d8c8a0', '#9a8a6a', 0.0, 0.62))
    S(cv, rect(-0.1, 0.62, 1.1, 1.1), vgrad('#6a3418', '#3a1a0a', 0.62, 1.0), bv=0.008, sh=0.3)
    open_book(cv, 0.46, 0.80, 0.62, 0.22, cover='#2a3a5a')
    for ang, c in ((-36, '#d8dde4'), (36, '#d8dde4')):                                          # two fencing foils crossed
        x0, y0 = (0.10, 0.88) if ang < 0 else (0.82, 0.88)
        x1, y1 = (0.80, 0.20) if ang < 0 else (0.12, 0.20)
        S(cv, line([(x0 + (x1 - x0) * 0.16, y0 + (y1 - y0) * 0.16), (x1, y1)], mw(0.012, 0.005)), c, bv=0.003, gl=0.9, sh=0.3)
        S(cv, ell(x1, y1, 0.012), '#3a3a40', bv=0.003, gl=0.5, sh=0.1)
        q = (x0 + (x1 - x0) * 0.16, y0 + (y1 - y0) * 0.16)
        S(cv, ell(q[0], q[1], 0.045, 0.03), '#c8ccd4', bv=0.008, gl=0.9, sh=0.3)
        S(cv, line([(x0, y0), q], mw(0.024, 0.01)), '#3a2a1a', bv=0.004, gl=0.4, sh=0.3)
    S(cv, line(bez((0.12, 0.40), (0.40, 0.56), (0.50, 0.96), 14), mw(0.016, 0.006)), '#4a2a14', bv=0.004, gl=0.5, sh=0.3)     # the riding whip
    S(cv, ell(0.12, 0.40, 0.02), '#c8a040', bv=0.004, gl=0.8, sh=0.2)
    # a plumed hat beside
    S(cv, ell(0.80, 0.68, 0.16, 0.04), '#1a1a1e', bv=0.008, gl=0.3, sh=0.35)
    S(cv, ell(0.80, 0.63, 0.08, 0.06) * band(-9, 0.66), '#1a1a1e', bv=0.012, gl=0.3, sh=0.2)
    S(cv, taper([(0.84, 0.60), (0.92, 0.52), (0.96, 0.60)], 0.05, 0.03), '#a8281e', bv=0.008, gl=0.3, sh=0.2)


@wonder('renaissance', 'interior', national=True, people='none', splash=lambda cv: _jewel_house_splash(cv))
def hz_capstone_crown(cv):
    if ICON:
        cv.fill(rgrad(0.5, 0.40, 0.8, '#3a1a4a', '#0e0614'))
    else:
        _jewel_house_room(cv)
    cv.over(vgrad('#4a1a5a', '#1e0a26', 0.70, 1.0), band(0.72, 1.02) * rect(lx(), 0, rx_(), 1))          # the velvet
    cv.over('#2a0e30', lines([((x, 0.72), (x, 1.0)) for x in np.arange(lx(), rx_(), 0.06)], mw(0.006, 0.0025)) * band(0.72, 1.02) * 0.4)
    cv.add('#ffe8a0', blur(ell(0.5, 0.50, 0.42, 0.30), 0.06) * 0.25)
    sceptre(cv, 0.10, 0.92, 0.90, 0.70)
    crown_st(cv, 0.42, 0.50, 0.56)
    orb(cv, 0.80, 0.70, 0.10)


def _jewel_house_room(cv):
    cv.fill(vgrad('#5a5450', '#2a2622', 0.0, 0.72))
    for x in np.arange(XMIN, XMAX, 0.24):                                                        # the vaulted stone chamber
        cv.over('#3a3430', arc(x + 0.12, 0.40, 0.12, 0.30, 180, 360, 0.01) * 0.8)
        S(cv, rect(x - 0.02, 0.36, x + 0.02, 0.72), '#6a625a', bv=0.006, sh=0.2)
    cv.add('#ffcc66', blur(ell(0.5, 0.45, 0.6, 0.4), 0.1) * 0.35)


def _jewel_house_splash(cv):
    # behind the iron grille: the keeper holding up a candle to the visitors in wide hats and lace collars
    cv.over('#141414', lines([((x, 0.0), (x, 1.0)) for x in np.arange(-0.02, 1.04, 0.09)] + [((-0.04, 0.10), (1.04, 0.10))], 0.006) * rect(-0.04, 0, 1.04, 1))
    P = figure(cv, 1.08, 0.98, 0.34, d=-1, pose='candle', coat='#3a2a2a', legs='#2a2a2a', hat='hair', hatc='#7a7a76')
    hx, hy = P['a1'][1]
    S(cv, rect(hx - 0.008, hy - 0.06, hx + 0.008, hy), '#f4ecd8', bv=0.003, sh=0.1)
    glowdot(cv, hx, hy - 0.075, 0.014, '#fff0b0', 1.0)
    cv.glow(ell(hx, hy - 0.07, 0.1), '#ffcc66', 0.08, 0.5)
    for i, x in enumerate((-0.22, -0.12)):
        Pv = figure(cv, x, 0.98, 0.32, d=1, pose='look', coat=('#2a2a3a', '#5a2a2a')[i], robe=('#2a2a3a', '#5a2a2a')[i] if i else None, legs='#2a2a30', hat=broad_hat(cv, 0.32, '#1a1a1e', plume='#1a1a1e', brim=2.0))
        S(cv, ell(Pv['n'][0], Pv['n'][1] + 0.02, 0.04, 0.02), '#f4f2ec', bv=0.004, gl=0.3, sh=0, ol=0.4)


# ===================================================================================== National Symbols (Industrial)
@building('industrial', 'interior')
def hz_hall_of_flags(cv):
    cv.fill(vgrad('#8a5a34', '#4a2e18', 0.0, 0.76))                                                 # panelled wall
    for x in np.arange(0.04, 1.0, 0.24):
        D(cv, rect(x, 0.10, x + 0.20, 0.70), '#7a4a28', depth=-1)
    laurel(cv, 0.50, 0.22, 0.24)
    cv.over(vgrad('#6a4a30', '#3a2414', 0.76, 1.0), band(0.76, 1.02))
    # three colours furled and cased on their poles in brass stands, tasselled cords hanging
    for x, case in ((0.22, '#a8222a'), (0.50, '#22388a'), (0.78, '#1e6a3a')):
        thin(cv, line([(x, 0.90), (x, 0.12)], mw(0.022, 0.009)), '#6a4a2a', sh=0.35)
        S(cv, poly([(x, 0.08), (x - 0.03, 0.14), (x, 0.16), (x + 0.03, 0.14)]), BRASS, bv=0.006, gl=0.9, sh=0.3)          # spear finial
        fm = poly([(x - 0.01, 0.18), (x + 0.05, 0.22), (x + 0.07, 0.36), (x + 0.04, 0.56), (x + 0.012, 0.74), (x - 0.012, 0.74), (x - 0.03, 0.50), (x - 0.03, 0.26)])
        S(cv, fm, vgrad(lighten(case, 0.15), darken(case, 0.25), 0.18, 0.74), bv=0.014, gl=0.4, sh=0.4)               # cloth furled round the pole
        cv.over(darken(case, 0.45), lines([((x - 0.03, 0.24 + 0.08 * i), (x + 0.06, 0.30 + 0.08 * i)) for i in range(6)], mw(0.008, 0.003)) * fm * 0.6)
        D(cv, union(rect(x - 0.04, 0.33, x + 0.07, 0.345), rect(x - 0.035, 0.52, x + 0.05, 0.535)), '#c8a040')
        thin(cv, line(bez((x + 0.01, 0.18), (x + 0.08, 0.30), (x + 0.06, 0.46), 10), mw(0.008, 0.003)), '#c8a040', sh=0.1)
        S(cv, union(ell(x + 0.06, 0.48, 0.016, 0.012), poly([(x + 0.045, 0.48), (x + 0.075, 0.48), (x + 0.08, 0.54), (x + 0.04, 0.54)])), '#c8a040', bv=0.004, gl=0.6, sh=0.2)
        S(cv, union(ell(x, 0.92, 0.07, 0.025), rect(x - 0.03, 0.84, x + 0.03, 0.92)), vgrad('#ffe890', '#a8781a', 0.84, 0.94), bv=0.01, gl=0.9, sh=0.4)


def quadriga(cv, cx, base, s, d=1, col='#c8a040'):
    """A gilded four-horse chariot group with a winged figure, seen from the side (s = height)."""
    for i in range(3):
        horse(cv, cx + d * (0.10 - i * 0.05) * s, base, s * 0.55, d=d, col=darken(col, 0.06 * i) if False else col, legs='gallop', head='fwd', bridle=None)
    S(cv, union(ell(cx - d * s * 0.30, base - s * 0.24, s * 0.12, s * 0.14), rect(cx - d * s * 0.30 - s * 0.12, base - s * 0.24, cx - d * s * 0.30 + s * 0.12, base - s * 0.10)), col, bv=0.008, gl=0.8, sh=0.3)
    S(cv, union(ell(cx - d * s * 0.30, base - s * 0.62, s * 0.05), rect(cx - d * s * 0.30 - s * 0.05, base - s * 0.58, cx - d * s * 0.30 + s * 0.05, base - s * 0.30)), col, bv=0.006, gl=0.8, sh=0.2)
    S(cv, poly([(cx - d * s * 0.30, base - s * 0.52), (cx - d * s * 0.55, base - s * 0.80), (cx - d * s * 0.46, base - s * 0.48)]), col, bv=0.006, gl=0.8, sh=0.2)


@wonder('industrial', 'city', flank=['cypress'], tod='day', people='none', ground='#d8d2c4', splash=lambda cv: _vittoriano_splash(cv))
def hz_altar_of_the_fatherland(cv):
    marble = '#f6f4ee'
    # the long curved colonnade on top, propylaea with quadrigas at both ends
    xs = np.linspace(0.12, 0.88, 13) if ICON else np.linspace(-0.12, 1.12, 19)
    S(cv, rect(xs[0] - 0.04, 0.44, xs[-1] + 0.04, 0.50), marble, bv=0.008, sh=0.35)
    # art fix pass (white on white): the shaded wall of the portico BEHIND the columns, so the colonnade stands out
    S(cv, rect(xs[0] - 0.02, 0.22, xs[-1] + 0.02, 0.44), vgrad('#8a8c90', '#a8a8a8', 0.22, 0.44), bv=0.004, gl=0.1, sh=0.1)
    for x in xs:
        dy = 0.03 * (1 - ((x - 0.5) / (xs[-1] - 0.5)) ** 2)
        S(cv, rect(x - 0.016, 0.22 + dy, x + 0.016, 0.44), hgrad('#ffffff', '#c8c4b8', x - 0.016, x + 0.016), bv=0.004, gl=0.3, sh=0.25)
    S(cv, poly([(xs[0] - 0.05, 0.22), (0.5, 0.25), (xs[-1] + 0.05, 0.22), (xs[-1] + 0.05, 0.18), (0.5, 0.21), (xs[0] - 0.05, 0.18)]), marble, bv=0.006, sh=0.3)
    for x, d in ((xs[0] - 0.02, 1), (xs[-1] + 0.02, -1)):
        S(cv, rect(x - 0.07, 0.16, x + 0.07, 0.50), vgrad('#ffffff', '#d8d4c8', 0.16, 0.5), bv=0.01, sh=0.35)
        quadriga(cv, x, 0.16, 0.14 if ICON else 0.18, d=d)
    # the great stairs and the terrace
    S(cv, rect(lx(0.02), 0.50, rx_(0.02), 0.60), marble, bv=0.008, sh=0.35)
    S(cv, poly([(0.30, 0.60), (0.70, 0.60), (0.86, 0.92), (0.14, 0.92)]), vgrad('#f4f2ec', '#c8c4b8', 0.6, 0.92), bv=0.008, sh=0.3)
    cv.over('#8a8678', lines([((0.30 - 0.16 * t, 0.60 + 0.32 * t), (0.70 + 0.16 * t, 0.60 + 0.32 * t)) for t in np.linspace(0.05, 1, 12)], mw(0.007, 0.003)) * 0.85)
    for x0, x1 in ((lx(0.02), 0.28), (0.72, rx_(0.02))):
        S(cv, rect(x0, 0.60, x1, 0.92), vgrad('#e4e0d6', '#a8a498', 0.6, 0.92), bv=0.008, sh=0.3)
        cv.over('#7a766a', lines([((x0 + 0.02, y), (x1 - 0.02, y)) for y in (0.68, 0.76, 0.84)], mw(0.005, 0.002)) * 0.6)
    # the gilded equestrian statue on its plinth in front
    S(cv, rect(0.36, 0.56, 0.64, 0.74), vgrad('#f8f6f0', '#c8c4b8', 0.56, 0.74), bv=0.008, gl=0.3, sh=0.5)
    cv.over('#c8a040', rect(0.38, 0.66, 0.62, 0.70) * 0.8)                                  # the gilt frieze of the altar
    A = horse(cv, 0.50, 0.56, 0.27, d=1, col='#c8a040', legs='walk', head='high', bridle=None)
    bx, by = A['back']
    P, T = pz(bx, by + 0.004, 0.22, 1, p=(0.0, 0.0), n=(0.03, 0.36), h=(0.05, 0.48), l1=[(0.14, -0.13), (0.09, -0.34)],
              a1=[(0.10, 0.18), (0.21, 0.21)], a2=[(0.10, 0.20), (0.21, 0.18)])
    _fig(cv, P, 0.22, '#c8a040', legc='#b8902e', skin='#d8b050', feet='#a8801e')


def _vittoriano_splash(cv):
    # 4 November 1921: soldiers in grey-green carrying the laurel-covered coffin up the stair, the crowd below
    for i, x in enumerate((0.44, 0.50, 0.56)):
        figure(cv, x, 0.86, 0.12, d=-1, pose='carry', coat='#6a7458', legs='#5a6448', hat='cap', hatc='#5a6448')
    S(cv, rrect(0.42, 0.72, 0.58, 0.76, 0.01), '#5a3a20', bv=0.006, gl=0.4, sh=0.3)
    cv.over('#4a8a3a', union(*[ell(x, 0.72, 0.012, 0.008) for x in np.arange(0.43, 0.58, 0.02)]))
    for row in range(2):
        for i, x in enumerate(np.arange(XMIN + 0.02 + row * 0.03, XMAX, 0.06)):
            if 0.12 < x < 0.88:
                continue
            figure(cv, x, 0.97 + row * 0.03, 0.15, d=1 if x < 0.5 else -1, pose='look', coat=('#3a3a40', '#5a4a3a', '#2a3a5a', '#6a6a60')[(i + row) % 4], legs='#2a2a30', hat=('bowler', 'hair', 'cap')[i % 3])


# ===================================================================================== Self-Determination (Atomic)
@building('atomic', 'city', tod='day', ground='#d8d0bc')
def hz_independence_square(cv):
    cv.over('#c8c0a8', poly([(0.30, 0.66), (0.70, 0.66), (1.1, 1.02), (-0.1, 1.02)]))                         # the paved square in perspective
    cv.over('#a8a088', lines([((0.5 + (x - 0.5) * 0.35, 0.66), (x, 1.02)) for x in np.arange(-0.1, 1.15, 0.12)] + [((-0.1, y), (1.1, y)) for y in (0.74, 0.84, 0.96)], mw(0.005, 0.002)) * 0.6)
    # the monumental arch at the end
    arch = sub(rect(0.30, 0.20, 0.70, 0.66), union(rect(0.42, 0.40, 0.58, 0.67), ell(0.50, 0.40, 0.08)))
    S(cv, arch, vgrad('#ffffff', '#c8c4b8', 0.2, 0.66), bv=0.012, gl=0.3, sh=0.45)
    S(cv, rect(0.28, 0.17, 0.72, 0.22), '#f4f2ec', bv=0.006, sh=0.3)
    D(cv, rect(0.33, 0.26, 0.67, 0.30), '#2a8a5a')
    cv.over('#e8c040', union(*[ell(x, 0.28, 0.008) for x in np.arange(0.35, 0.66, 0.04)]))
    S(cv, union(ell(0.50, 0.14, 0.04, 0.03), rect(0.48, 0.14, 0.52, 0.17)), GOLD, bv=0.006, gl=0.9, sh=0.3)
    # flower beds and lamp posts along the sides, a fountain in the middle
    for k in (-1, 1):
        for t in (0.25, 0.55, 0.9):
            x = 0.5 + k * (0.24 + 0.36 * t)
            y = 0.66 + 0.34 * t
            thin(cv, line([(x, y), (x, y - 0.20 * (0.5 + t))], mw(0.012, 0.005)), '#2a2a30', sh=0.2)
            glowdot(cv, x, y - 0.20 * (0.5 + t), 0.012 * (0.6 + t), '#fff4c0', 0.7)
            S(cv, ell(x - k * 0.06, y, 0.05 * (0.5 + t), 0.015 * (0.5 + t)), '#c83a3a', bv=0.004, gl=0.3, sh=0.2)
            cv.over('#3a8a3a', ell(x - k * 0.06, y - 0.004, 0.05 * (0.5 + t), 0.008 * (0.5 + t)) * 0.8)
    S(cv, ell(0.50, 0.84, 0.12, 0.035), '#c8c4b8', bv=0.008, gl=0.3, sh=0.3)
    S(cv, ell(0.50, 0.835, 0.10, 0.025), '#5aa8d8', bv=0.004, gl=0.7, sh=0)
    cv.add('#e8f8ff', blur(union(ell(0.50, 0.78, 0.015, 0.05), ell(0.48, 0.74, 0.01, 0.02), ell(0.52, 0.74, 0.01, 0.02)), 0.008) * 0.8)


# ===================================================================================== Digital Statehood (Transhuman)
@building('transhuman', 'lab')
def hz_state_data_exchange(cv):
    cv.fill(rgrad(0.5, 0.5, 0.75, '#0e1a2a', '#020408'))
    docs = ((0.22, 0.20), (0.78, 0.20), (0.78, 0.80), (0.22, 0.80))
    for i, (x, y) in enumerate(docs):                                                             # curved data links: the ring and the four documents
        x2, y2 = docs[(i + 1) % 4]
        cv.add('#3ae0ff', line(bez((x, y), (0.5 + (x + x2 - 1.0) * 0.9, 0.5 + (y + y2 - 1.0) * 0.9), (x2, y2), 16), mw(0.008, 0.003)) * 0.5)
        mx, my = 0.5 + (x - 0.5) * 0.42, 0.5 + (y - 0.5) * 0.42
        cv.add('#3ae0ff', line([(mx, my), (x, y)], mw(0.012, 0.005)) * 0.85)
        cv.glow(line([(mx, my), (x, y)], mw(0.012, 0.005)), '#3ac8ff', 0.02, 0.5)
        glowdot(cv, 0.5 + (x - 0.5) * 0.7, 0.5 + (y - 0.5) * 0.7, 0.012, '#bff4ff', 0.9)
    hexm = sub(regpoly(0.5, 0.5, 0.19, 6, 0.0), regpoly(0.5, 0.5, 0.15, 6, 0.0))
    S(cv, hexm, '#3ac8e8', bv=0.006, gl=0.8, sh=0, ol=0.4)
    cv.glow(hexm, '#3ac8ff', 0.04, 0.6)
    S(cv, ell(0.5, 0.5, 0.09), rgrad(0.48, 0.48, 0.12, '#fff0a0', '#a8781a'), bv=0.02, gl=0.9, sh=0.2)
    S(cv, star(0.5, 0.5, 0.06, 5, 0.45), '#fff4c0', bv=0.004, gl=0.8, sh=0)
    for (x, y) in docs:                                                                           # each document carries a gold seal
        S(cv, rect(x - 0.075, y - 0.09, x + 0.075, y + 0.09), vgrad('#f4f8fc', '#a8c4d8', y - 0.09, y + 0.09), bv=0.008, gl=0.6, sh=0.3)
        cv.over('#5a7a9a', lines([((x - 0.05, y - 0.05 + 0.025 * i), (x + 0.05, y - 0.05 + 0.025 * i)) for i in range(3)], mw(0.006, 0.0025)) * 0.7)
        S(cv, star(x + 0.03, y + 0.05, 0.03, 12, 0.75), GOLD, bv=0.004, gl=0.9, sh=0.2)
        cv.glow(rect(x - 0.075, y - 0.09, x + 0.075, y + 0.09), '#3ac8ff', 0.03, 0.4)


@building('transhuman', 'lab')
def hz_digital_citizenship_office(cv):
    cv.fill(rgrad(0.5, 0.42, 0.75, '#141a24', '#020306'))
    cv.add('#ffd890', blur(ell(0.5, 0.36, 0.30, 0.20), 0.06) * 0.35)
    hand(cv, 0.50, 0.80, 0.50, skin=SKINS[2], kind='open')
    cv.glow(ell(0.5, 0.60, 0.2, 0.05), '#7fe8ff', 0.06, 0.6)
    # the glowing passport card floating above the hand
    card = rot(rrect(0.24, 0.20, 0.76, 0.50, 0.04), 8, 0.5, 0.35)
    S(cv, card, vgrad('#e8fbff', '#7ac8e8', 0.18, 0.52), bv=0.012, gl=0.8, sh=0.3)
    cv.glow(card, '#5ae0ff', 0.04, 0.6)
    cv.add('#c89a3a', rot(ring(0.36, 0.35, 0.07, 0.07, mw(0.014, 0.006)), 8, 0.5, 0.35))                    # the habitat-ring emblem
    S(cv, rot(ell(0.36, 0.35, 0.03), 8, 0.5, 0.35), GOLD, bv=0.004, gl=0.9, sh=0)
    cv.over('#2a5a7a', rot(lines([((0.50, 0.28 + 0.045 * i), (0.70 - 0.04 * (i % 2), 0.28 + 0.045 * i)) for i in range(4)], mw(0.008, 0.003)), 8, 0.5, 0.35) * 0.8)


# ===================================================================================== units
@unit('town', 'medieval', tod='day')
def hz_yeomen_of_the_guard(cv):
    s = 0.80
    P = figure(cv, 0.44, 0.94, s, d=1, pose='guard', coat='#c01a1e', legs='#c01a1e', hat=tudor_bonnet(cv, s))
    n_, p_ = P['n'], P['p']
    tor = torso_m(n_, p_, s * 0.2, s * 0.16)
    cv.over(GOLD, union(*[rect(p_[0] - s * 0.12, y, p_[0] + s * 0.12, y + s * 0.012) for y in (n_[1] + s * 0.06, p_[1] - s * 0.02)]) * tor)
    S(cv, poly([(p_[0] - s * 0.12, p_[1] - s * 0.04), (p_[0] + s * 0.12, p_[1] - s * 0.04), (p_[0] + s * 0.15, p_[1] + s * 0.14), (p_[0] - s * 0.15, p_[1] + s * 0.14)]), '#c01a1e', bv=0.01, gl=0.3, sh=0.2)   # the skirted tunic
    D(cv, rect(p_[0] - s * 0.15, p_[1] + s * 0.10, p_[0] + s * 0.15, p_[1] + s * 0.125), GOLD)
    bx, by = (n_[0] + p_[0]) / 2 + s * 0.01, (n_[1] + p_[1]) / 2
    S(cv, ell(bx, by + s * 0.02, s * 0.045), '#e8384a', bv=0.006, gl=0.5, sh=0.1)                          # the rose badge with a crown above
    D(cv, ell(bx, by + s * 0.02, s * 0.018), '#f4e8c0')
    S(cv, union(rect(bx - s * 0.035, by - s * 0.055, bx + s * 0.035, by - s * 0.03), *[poly([(bx + k * s * 0.03 - s * 0.01, by - s * 0.055), (bx + k * s * 0.03, by - s * 0.08), (bx + k * s * 0.03 + s * 0.01, by - s * 0.055)]) for k in (-1, 0, 1)]), GOLD, bv=0.003, gl=0.8, sh=0)
    S(cv, ell(n_[0], n_[1] + s * 0.01, s * 0.07, s * 0.025), '#f4f2ec', bv=0.004, gl=0.3, sh=0, ol=0.4)          # ruff
    hx, hy = P['a1'][1]
    thin(cv, line([(hx + 0.01, 0.94), (hx + 0.01, 0.10)], mw(0.02, 0.008)), '#5a3a20', sh=0.3)                # the partisan
    S(cv, poly([(hx + 0.01, 0.02), (hx - 0.02, 0.10), (hx - 0.06, 0.10), (hx - 0.03, 0.14), (hx + 0.05, 0.14), (hx + 0.08, 0.10), (hx + 0.04, 0.10)]), '#d8dde4', bv=0.006, gl=0.9, sh=0.3)
    D(cv, rect(hx - 0.005, 0.14, hx + 0.025, 0.17), GOLD)
    S(cv, ell(hx, hy, s * 0.045), SKINS[1], bv=0.006, sh=0.1)


@unit('country', 'renaissance', tod='day')
def hz_musketeers_of_the_guard(cv):
    s = 0.78
    P = figure(cv, 0.46, 0.94, s, d=1, pose='shoulder', coat='#2a4ab0', legs='#2a2a34', hat=broad_hat(cv, s, '#1a1a1e', plume='#f4f2ec'))
    n_, p_ = P['n'], P['p']
    tab = poly([(n_[0] - s * 0.10, n_[1] + s * 0.03), (n_[0] + s * 0.10, n_[1] + s * 0.03), (p_[0] + s * 0.13, p_[1] + s * 0.12), (p_[0] - s * 0.13, p_[1] + s * 0.12)])
    S(cv, tab, '#1e44b0', bv=0.012, gl=0.3, sh=0.2)                                                       # the blue casaque
    cx, cy = (n_[0] + p_[0]) / 2, (n_[1] + p_[1]) / 2 + s * 0.02
    S(cv, union(rect(cx - s * 0.018, cy - s * 0.14, cx + s * 0.018, cy + s * 0.14), rect(cx - s * 0.10, cy - s * 0.02, cx + s * 0.10, cy + s * 0.02)) * tab, '#f4f4f0', bv=0.004, gl=0.4, sh=0)   # its white cross
    for (x, y) in ((cx, cy - s * 0.14), (cx, cy + s * 0.14), (cx - s * 0.10, cy), (cx + s * 0.10, cy)):
        S(cv, ell(x, y, s * 0.022) * tab, '#f4f4f0', bv=0.003, gl=0.4, sh=0)
    D(cv, union(rect(n_[0] - s * 0.10, n_[1] + s * 0.03, n_[0] + s * 0.10, n_[1] + s * 0.05), rect(p_[0] - s * 0.13, p_[1] + s * 0.10, p_[0] + s * 0.13, p_[1] + s * 0.12)), '#c8ccd4')
    S(cv, ell(n_[0], n_[1] + s * 0.02, s * 0.07, s * 0.03), '#f4f2ec', bv=0.004, gl=0.3, sh=0, ol=0.4)
    hx, hy = P['a1'][1]                                                                                    # the musket on the shoulder
    S(cv, taper([(hx + s * 0.04, hy + s * 0.12), (hx - s * 0.02, hy - s * 0.02)], s * 0.06, s * 0.04), '#6a4020', bv=0.006, gl=0.3, sh=0.3)
    S(cv, taper([(hx - s * 0.02, hy - s * 0.02), (hx - s * 0.18, hy - s * 0.56)], s * 0.026, s * 0.02), '#3a3a40', bv=0.004, gl=0.7, sh=0.3)
    S(cv, ell(hx, hy, s * 0.045), SKINS[1], bv=0.006, sh=0.1)
    sword(cv, p_[0] - s * 0.16, p_[1] + s * 0.18, s * 0.48, ang=-150, blade='#d8dde4', hilt='#c8ccd4', grip='#2a2a2a')    # the rapier at his side


if __name__ == '__main__':
    run('icons_r11_rc', ICONS, 'r11_rc', procs=4)
