"""Round 11 "Grandeur" - batch PG, wonders of the Americas and Oceania: 24 wonders (20 World, 4 National), icon +
splash from one scene each.  Painter r11-art-w3, 2026-11-28.  Requests: staging/PG/art_PG.tsv, facts:
staging/PG/notes_PG.md.

    python icons_r11_pg.py [ids] [--procs 4]                        -> art/out/r11_pg/ icons, sheets, lint
    $env:PAINT_MODE='splash'; python icons_r11_pg.py; Remove-Item Env:PAINT_MODE

Works of living indigenous traditions (the Great Law of Peace, Pu'uhonua o Honaunau, Potato Park) are drawn as
architecture and landscape: no ceremony, no persons standing in for a living people (decision 8)."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
import kit_scenery as KS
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


def b3_forest(X, Z, D_, dark='#0f3a1c', mid='#357a30', light='#9cc452', k=1.0, seed=0, deep=2.4):
    """treetops seen from above, on ground coordinates in metres; deep = how far one tree reaches into the picture"""
    f = np.clip(1500.0 / np.maximum(D_, 1) - 0.18, 0, 1)
    li, tn = b3_crowns(X / 17.0 * k + 0.6 * b3_tx(X * 0.002, Z * 0.002, 1.2, 94), Z / (17.0 * deep) * k, seed)
    c = b3_tx(X * 0.0009 * k, Z * 0.0007 * k + 0.4 * seed, 1.7, 93)
    return b3_ramp(0.44 + (0.80 * (li - 0.48) + 0.20 * (tn - 0.5)) * f + 0.11 * c, (0, dark), (0.5, mid), (1.0, light))


def b3_leafs(cv, x, y, s, n, seed, spread=(-2.6, -0.5), col=('#1f4a22', '#3a7a30', '#8fc04a'), light=(-0.5, -0.8)):
    """a spray of long leaves that starts at (x, y)"""
    rn = np.random.default_rng(seed)
    for i in range(n):
        a = spread[0] + (spread[1] - spread[0]) * (i + 0.5) / n + rn.uniform(-0.14, 0.14)
        L = s * rn.uniform(0.75, 1.1)
        dx, dy = math.cos(a), math.sin(a)
        sag = 0.32 * L * abs(dx)
        P = np.array([(x + dx * L * t, y + dy * L * t + sag * t * t) for t in np.linspace(0, 1, 9)])
        wd = 0.095 * s * np.sin(np.pi * np.clip(np.linspace(0.04, 1.0, 9), 0, 1)) ** 0.7
        d = np.gradient(P, axis=0)
        d /= np.hypot(d[:, 0], d[:, 1])[:, None]
        nn = np.stack([-d[:, 1], d[:, 0]], 1)
        lu = float(np.clip(0.5 + 0.6 * (nn[4] @ np.array(light)), 0, 1))
        up, lo = np.concatenate([P + nn * wd[:, None], P[::-1]]), np.concatenate([P, (P - nn * wd[:, None])[::-1]])
        t1, t2 = b3_ramp(np.array([[lu]]), (0, col[0]), (0.5, col[1]), (1, col[2]))[0, 0], b3_ramp(np.array([[1 - lu]]), (0, col[0]), (0.5, col[1]), (1, col[2]))[0, 0]
        b3_fill(cv, up, t1)
        b3_fill(cv, lo, t2)
        b3_ln(cv, P, np.linspace(0.010, 0.003, 9) * s, lighten(col[2], 0.15), 0.8)


def b3_valley(cv, cam, river, air, s_, LIT, SHD):
    """the river winds away between its banks of red earth and slopes full of trees"""
    lg = lambda z: np.log(np.maximum(z, 610.0) / 610.0)
    xm = lambda z: 315 + 0.070 * z * (1 - np.cos(3.4 * lg(z)))                                   # its middle line
    sh = lambda z: -9 - 0.050 * z * (1 - np.cos(4.3 * lg(z)))                                    # the shore of the lake on the other side

    def at(z, c):
        """c: -2 = the shore of the lake, -1 .. 1 = the river, from there on the land to the right -> X, metres from the water's edge"""
        l = np.maximum(-c - 1, 0) * (xm(z) - 155 - sh(z))
        r = 260 * np.expm1(1.2 * np.maximum(c - 1, 0))
        return xm(z) + 155 * np.clip(c, -1, 1) - l + r, np.where(np.abs(c) <= 1, 155 * (np.abs(c) - 1), l + r)

    def hgt(z, c):
        X, e = at(z, c)
        n = b3_tx(X * 0.00042, z * 0.00030, 1.8, 97)
        lf = 190 + 5 * b3_sm(300, 0, X - sh(z)) + 26 * b3_sm(230, 800, e) * b3_sm(0, 420, X - sh(z)) * (0.6 + n)
        rg = 60 + 50 * b3_sm(180, 2400, e) * (0.9 + n) + 8 * n
        return np.where(e <= 0, 2.0, 2 + 11 * b3_sm(0, 9, e) + np.where(c < 0, (lf - 13) * b3_sm(6, 176, e), (rg - 13) * b3_sm(6, 150, e)))

    def land(z, c, D_):
        X, e = at(z, c)
        d, q = 0.004, 5.0
        xa, xb = at(z, c - d)[0], at(z, c + d)[0]
        hx = (hgt(z, c + d) - hgt(z, c - d)) / np.maximum(xb - xa, 0.05)
        hz = (hgt(z + q, c) - hgt(z - q, c)) / (2 * q) - hx * (at(z + q, c)[0] - at(z - q, c)[0]) / (2 * q)
        l = np.clip((-hx * s_[0] + s_[1] - hz * s_[2]) / np.sqrt(hx * hx + hz * hz + 1), 0, 1)
        cl = b3_sm(0.35, 1.25, b3_tx(X * 0.00016 + 0.35, z * 0.00010, 1.9, 98))                   # shadows of the clouds
        l = (0.06 + l) * (1 - 0.62 * cl)
        f = b3_forest(X, z, D_, seed=3)
        n1 = b3_tx(z * 0.009, X * 0.004, 1.3, 99)
        ea = C('#bd6a3c') * (0.92 + 0.10 * b3_tx(X * 0.05, z * 0.012, 1.0, 26))[..., None]
        f = b3_lerp(ea, f, b3_sm(9, 16, e + 6 * n1))
        f = f * b3_lit('#ffffff', l, LIT, SHD)
        w = river(X - xm(z) + 315, 2.0, z, D_)
        sk = b3_sm(620, 3600, D_) * (0.80 + 0.10 * b3_tx(X * 0.004, z * 0.0016, 1.1, 25))
        w = b3_lerp(w, C('#d9edf6'), np.clip(sk, 0, 1))
        bar = b3_sm(-38 * np.clip(b3_tx(z * 0.0021, np.sign(c) * 0.21, 1.2, 96), 0, 1.4) - 1, 2, e)    # banks of sand
        w = b3_lerp(w, C('#ecd9a8'), bar)
        return b3_lerp(air(f, D_, 4600), air(w, D_, 7000), b3_sm(1.0, -1.0, e))
    zz = np.concatenate([np.linspace(560, 1400, 34), np.geomspace(1430, 30000, 62)])
    cs = np.array(list(np.linspace(-2, -1.35, 14)) + [-1.27, -1.20, -1.14, -1.09, -1.05, -1.025, -1.008, -1.0, -0.6, 0.0, 0.6, 1.0, 1.02, 1.045, 1.08, 1.13, 1.19, 1.26, 1.34, 1.44, 1.56, 1.7, 1.9, 2.1, 2.4, 2.7, 3.0, 3.4, 3.8, 4.2, 4.7, 5.2])
    Z_, C_ = np.meshgrid(zz, cs, indexing='ij')
    b3_sheet(cv, cam, np.stack([at(Z_, C_)[0], hgt(Z_, C_), Z_], -1), zz, cs, land)


def b3_itaipu_life(cv, cam, s_, LIT, SHD, cr, za, zb, rn):
    """cranes, lorries and people on the dam; the water in the air, its rainbow; the toucan that looks on"""
    if not ICON:
        for z, x0, x1, y, h, c in ((372, 90, 124, 62, 34, '#f0b428'), (196, 88, 124, 62, 30, '#f0a020'), (330, -7, 10, cr, 22, '#e8742a'), (150, -7, 10, cr, 20, '#e8742a')):       # gantry cranes
            for dz in (12, 0):
                for x in (x1, x0):
                    cam.box(cv, (x - 1.1, x + 1.1), (y, y + h), (z + dz - 1.1, z + dz + 1.1), c, s_, LIT, SHD)
                cam.box(cv, (x0 - 1.5, x1 + 1.5), (y + h, y + h + 3.4), (z + dz - 1.3, z + dz + 1.3), c, s_, LIT, SHD)
            m = (x0 + x1) / 2
            cam.box(cv, (m - 5, m + 5), (y + h + 1, y + h + 8), (z - 1, z + 13), '#f4ead0', s_, LIT, SHD)
        K_ = 1.5
        L = [(142.0, z, 1, c) for z, c in ((86, '#f2b52a'), (124, '#e8e4da'), (238, '#d8402c'), (330, '#f2b52a'))] + [(150.0, z, -1, c) for z, c in ((104, '#3f7fc0'), (176, '#f2b52a'), (286, '#e8e4da'))]
        for x, z, d, c in sorted(L, key=lambda q: -q[1]):                                                       # lorries on the lower road
            p = [cam.p(q) for q in ((x - 2, 44.1, z - 6 * K_), (x + 2, 44.1, z - 6 * K_), (x + 1, 44.1, z + 9 * K_), (x - 4, 44.1, z + 9 * K_))]
            b3_fill(cv, p, '#3a3c48', 0.5)
            w = 1.5 * K_
            fr, bk = ((z + 2.2 * K_, z + 4.6 * K_), (z - 4.6 * K_, z + 1.8 * K_))
            if d < 0:
                fr, bk = (z - 4.6 * K_, z - 2.2 * K_), (z - 1.8 * K_, z + 4.6 * K_)
            for (a, b), h0, h1, cc in sorted(((fr, 45.2, 44 + 3.0 * K_, '#fbf6ea' if c != '#e8e4da' else '#c03a2a'), (bk, 45.6, 44 + 2.9 * K_, c)), key=lambda q: -q[0][0]):
                cam.box(cv, (x - w, x + w), (44.2, 45.6), (a, b), '#2c2c32', s_, LIT, SHD)
                cam.box(cv, (x - w, x + w), (h0, h1), (a, b), cc, s_, LIT, SHD)
        for i in range(34):                                                                                    # people in helmets
            z = 92 + 200 * rn.random() ** 1.5
            x, y = ((155.0 + 3 * rn.random(), 44.0) if i % 2 else (104 + 20 * rn.random(), 62.0))
            p, k = cam.p((x, y, z)), cam.s((x, y, z)) * 1.9
            e = cam.p((x - 2.0, y, z + 3.6))
            b3_ln(cv, [p, e], 0.8 * k, '#3a3c50', 0.5)
            b3_mini(cv, p[0], p[1], 1.9 * k, ('#f27a1e', '#f4d22a', '#3f7fc0', '#f27a1e')[i % 4], ('#c08a62', '#8a5a3a')[i % 2], 'cap', '#fffdf4', False, True, (0, 1, 0, 3)[i % 4], 1, 1, legs='#2f3a56')
    # ------------------------------------------------------------------------------- the leap of the water
    M = []
    for i in range(26):                                                                                        # the mist that drifts away from the pool
        x, y = cam.p((285 + 190 * rn.random(), 10 + 105 * rn.random() ** 1.5, za + (zb - za) * (1.9 * rn.random() - 0.1)))
        M.append((x, y, rn.uniform(0.040, 0.090), 0.24))
    b3_cloud(cv, M, 5, '#f2f9ff', '#a9c4d8', (-0.5, -0.85), 0.5, 0.62, 0.7)
    g = 9.81
    q_ = np.linspace(0, 1, 26)

    def leap(v, an, wob):
        an = math.radians(an)
        T = (v * math.sin(an) + math.sqrt((v * math.sin(an)) ** 2 + 2 * g * 100)) / g
        return lambda t, z: (206 + v * math.cos(an) * T * t, 103 + v * math.sin(an) * T * t - 0.5 * g * (T * t) ** 2 + wob * t * math.sin(z * 0.16 + 5 * t), z + (z - (za + zb) / 2) * 0.16 * t)
    hi, lo = leap(29.5, 30, 3.0), leap(24.0, 20, 2.0)

    def water(tone, dark, light, thin):
        def fn(t, z, D_):
            n1 = b3_tx(z * 0.030, t * 0.16, 1.0, 84)
            n2 = b3_tx(z * 0.110, t * 0.42 + 0.02 * n1, 0.9, 85)
            n3 = b3_tx(z * 0.020 + 0.2, t * 0.75, 1.3, 86)
            l = tone + 0.10 * n1 + 0.13 * n2 + 0.10 * n3 * t
            gap = np.minimum(np.abs(((z - za) / (zb - za) * 3) % 1), 1 - ((z - za) / (zb - za) * 3) % 1)
            w = 1 - 0.55 * b3_sm(0.055, 0.0, gap) * (1 - t)
            w = w * (1 - b3_sm(0.35, 1.0, t) * np.clip(thin + 0.42 * n3 + 0.30 * n2, 0, 0.92))
            return b3_ramp(l, (0, dark), (0.5, mix(dark, light, 0.6)), (1, light)), np.clip(w, 0, 1)
        return fn
    zs = np.linspace(za + 2, zb - 2, 13)
    b3_sheet(cv, cam, [[lo(t, z) for z in zs] for t in q_], q_, zs, water(0.34, '#5f8fae', '#d6e8f2', 0.10))
    vs = np.linspace(0, 1, 6)
    b3_sheet(cv, cam, [[tuple(np.array(lo(t, za + 2)) * (1 - v) + np.array(hi(t, za + 2)) * v) for v in vs] for t in q_], q_, vs,
             lambda t, v, D_: (b3_ramp(0.30 + 0.45 * v + 0.13 * b3_tx(v * 0.55 + 0.1, t * 0.35, 1.0, 87) + 0.08 * b3_tx(v * 1.3, t * 0.8, 0.8, 88), (0, '#6c9ab6'), (0.5, '#c6dfec'), (1, '#ffffff')),
                               np.clip(1 - b3_sm(0.4, 1.0, t) * (0.15 + 0.35 * b3_tx(v * 0.4, t * 0.6, 1.2, 89)), 0, 1)))
    b3_sheet(cv, cam, [[hi(t, z) for z in zs] for t in q_], q_, zs, water(0.80, '#8fb6cc', '#ffffff', 0.16))
    B = []
    for i in range(30):                                                                                        # where it strikes the river
        z = za + (zb - za) * (1.3 * rn.random() - 0.15)
        x, y = cam.p((350 + 60 * (rn.random() - 0.5), 4 + 30 * rn.random() ** 2, z))
        B.append((x, y, rn.uniform(0.022, 0.050), 0.42))
    b3_cloud(cv, B, 3, '#ffffff', '#a4c0d4', (-0.55, -0.8), 0.9, 0.88, 1.3)
    for i in range(150):                                                                                       # drops thrown out of the arc
        t = rn.uniform(0.1, 0.95)
        x, y = cam.p(np.array(hi(t, za + (zb - za) * rn.random())) + (rn.normal(0, 3), rn.uniform(0, 9) * (0.3 + t), 0))
        cv.over('#ffffff', ell(x, y, rn.uniform(0.0010, 0.0026)) * rn.uniform(0.4, 0.95))
    # the rainbow in it
    if not ICON:
        cx_, cy_, r0 = 0.800, 0.985, 0.500
        r = np.hypot(XN - cx_, YN - cy_)
        m = b3_sm(0.80, 1.00, XN) * (0.55 + 0.45 * b3_sm(0.95, 0.60, YN))
        for i, c in enumerate(('#7a3fe0', '#3a74f0', '#18b8c8', '#46d040', '#ffee3a', '#ff9420', '#ff3f34')):
            q = np.exp(-((r - r0 - 0.0088 * i) / 0.0068) ** 2) * m
            cv.over(c, q * 0.40)
            cv.add(c, q * 0.10)
        b3_toucan(cv)


def b3_toucan(cv):
    """a branch in the near corner with leaves and a toco toucan"""
    b3_leafs(cv, 1.27, 0.90, 0.30, 7, 3, (-2.9, -1.6), ('#12351c', '#2a6428', '#7fb040'))
    S(cv, KP.tube([(1.30, 0.905), (1.16, 0.918), (1.03, 0.905), (0.93, 0.925), (0.86, 0.915)], [0.040, 0.034, 0.027, 0.018, 0.007]), '#7a5a3c', bv=0.010, gl=0.15, sh=0.35, ol=0.6)
    cv.over('#d8b47e', KP.tube([(1.30, 0.892), (1.16, 0.906), (1.03, 0.895), (0.93, 0.918), (0.87, 0.911)], [0.008, 0.008, 0.007, 0.005, 0.002]) * 0.75)
    for x, y, s, n, a, sd in ((0.90, 0.918, 0.105, 4, (-3.0, -1.2), 5), (0.985, 0.912, 0.11, 4, (0.5, 2.6), 6), (1.22, 0.915, 0.20, 5, (0.6, 2.7), 8)):
        b3_leafs(cv, x, y, s, n, sd, a, ('#17401f', '#33782c', '#93c448'))
    x, y, s = 1.105, 0.900, 0.205
    q = lambda u, v: (x + u * s, y - v * s)
    M_ = lambda P, n=6: KP.curve_m([q(*p) for p in P], n)
    S(cv, M_([(0.16, 0.22), (0.30, 0.02), (0.38, -0.32), (0.30, -0.36), (0.18, -0.10), (0.06, 0.12)]), '#15151c', bv=0.010, gl=0.5, sh=0.3, ol=0.6)                      # tail
    body = M_([(-0.10, 0.80), (0.05, 0.84), (0.17, 0.74), (0.26, 0.52), (0.28, 0.28), (0.18, 0.08), (0.0, 0.02), (-0.13, 0.12), (-0.20, 0.34), (-0.20, 0.58)])
    S(cv, body, '#191a22', bv=0.030, gl=0.6, sh=0.4, ol=0.6)
    cv.over('#5f7a9c', blur(np.clip(body - shift(body, 0.010, 0.009), 0, 1), 0.003) * body * 0.65)
    S(cv, M_([(-0.20, 0.80), (-0.05, 0.76), (0.01, 0.60), (-0.05, 0.44), (-0.17, 0.42), (-0.235, 0.56), (-0.245, 0.70)]) * union(body, ell(*q(-0.10, 0.80), 0.16 * s)), '#fff4d8', bv=0.014, gl=0.3, sh=0.05, ol=0.35)
    S(cv, ell(*q(-0.085, 0.845), 0.155 * s, 0.145 * s), '#191a22', bv=0.020, gl=0.5, sh=0.15, ol=0.55)
    cv.over('#fff4d8', M_([(-0.23, 0.80), (-0.12, 0.76), (-0.03, 0.70), (-0.10, 0.62), (-0.22, 0.66)]) * 0.98)
    S(cv, M_([(0.02, 0.60), (0.18, 0.62), (0.27, 0.40), (0.29, 0.10), (0.20, 0.02), (0.07, 0.24)]), '#22242e', bv=0.012, gl=0.6, sh=0.25, ol=0.5)                         # wing
    for i in range(3):
        cv.over('#6a86aa', KP.tube([q(0.07 + 0.05 * i, 0.46 - 0.03 * i), q(0.16 + 0.035 * i, 0.24), q(0.20 + 0.03 * i, 0.06)], [0.002, 0.004, 0.002]) * 0.6)
    bill = M_([(-0.17, 0.955), (-0.36, 0.985), (-0.60, 0.930), (-0.765, 0.80), (-0.795, 0.675), (-0.745, 0.700), (-0.62, 0.745), (-0.40, 0.760), (-0.185, 0.755)])
    S(cv, bill, hgrad('#ff7a14', '#ffc02e', x - 0.78 * s, x - 0.18 * s), bv=0.016, gl=0.7, sh=0.3, ol=0.6)
    cv.over('#e8501a', blur(M_([(-0.20, 0.80), (-0.45, 0.815), (-0.70, 0.75), (-0.78, 0.68), (-0.60, 0.745), (-0.40, 0.76), (-0.19, 0.755)]), 0.004) * bill * 0.6)
    cv.over('#1a1418', M_([(-0.715, 0.855), (-0.775, 0.79), (-0.80, 0.67), (-0.74, 0.70), (-0.675, 0.735), (-0.70, 0.79)]) * bill)
    cv.over('#1a1418', M_([(-0.155, 0.96), (-0.195, 0.955), (-0.205, 0.85), (-0.195, 0.755), (-0.155, 0.75)], 4))
    cv.over('#5a1c10', KP.tube([q(-0.20, 0.835), q(-0.45, 0.850), q(-0.72, 0.765)], [0.003, 0.0035, 0.002]) * 0.8)
    cv.over('#ffa030', ell(*q(-0.095, 0.875), 0.075 * s, 0.070 * s))
    cv.over('#3f8ae8', ell(*q(-0.095, 0.875), 0.046 * s))
    cv.over('#0c0a10', ell(*q(-0.097, 0.875), 0.031 * s))
    cv.over('#ffffff', ell(*q(-0.108, 0.889), 0.011 * s))
    for u in (-0.05, 0.08):
        S(cv, KP.tube([q(u, 0.05), q(u - 0.02, -0.03)], [0.030 * s, 0.026 * s]), '#6a8ab0', bv=0.003, gl=0.3, sh=0.1)
        for e in (-0.045, 0.0, 0.045):
            S(cv, KP.tube([q(u - 0.02, -0.02), q(u - 0.02 + e, -0.075)], [0.024 * s, 0.014 * s]), '#7a9ac0', bv=0.003, gl=0.3, sh=0.1)

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)


# ===================================================================================== own motifs
def xl(pad=0.04):
    return pad if ICON else XMIN - 0.05


def xr(pad=0.04):
    return 1 - pad if ICON else XMAX + 0.05


def stepped(cv, cx, base, w, h, n, col, stair=None, top_w=None, shade=0.18):
    """a stepped platform of n terraces (Mesoamerican / Andean), optional central stair colour"""
    top_w = top_w or w * 0.55
    for i in range(n):
        ww = w - (w - top_w) * i / max(1, n - 1)
        y1 = base - h * i / n
        y0 = base - h * (i + 1) / n
        S(cv, poly([(cx - ww / 2, y1), (cx + ww / 2, y1), (cx + ww / 2 - 0.012, y0), (cx - ww / 2 + 0.012, y0)]),
          vgrad(lighten(col, 0.08), darken(col, shade), y0, y1), bv=0.006, gl=0.15, sh=0.3, ol=0.45)
    if stair:
        sw = top_w * 0.32
        S(cv, poly([(cx - sw / 2 - 0.02, base), (cx + sw / 2 + 0.02, base), (cx + sw / 2, base - h), (cx - sw / 2, base - h)]), stair, bv=0.004, gl=0.1, sh=0.1, ol=0.35)
        cv.over(darken(stair, 0.35), lines([((cx - sw / 2 - 0.02 * (1 - t), base - h * t), (cx + sw / 2 + 0.02 * (1 - t), base - h * t)) for t in np.linspace(0.05, 0.95, 9)], mw(0.006, 0.0025)) * 0.6)


def gum_tree(cv, cx, base, s, leaf='#7a9a7a', trunk='#e8e2d4'):
    """a eucalypt: pale slender trunk with peeling bark, open grey-green crown in clumps"""
    P = KP.tube([(cx, base), (cx + s * 0.03, base - s * 0.34), (cx + s * 0.012, base - s * 0.58), (cx - s * 0.04, base - s * 0.80)], [s * 0.066, s * 0.048, s * 0.038, s * 0.020])
    for q in ([(cx + s * 0.024, base - s * 0.44), (cx + s * 0.11, base - s * 0.62), (cx + s * 0.20, base - s * 0.74)], [(cx + s * 0.004, base - s * 0.58), (cx - s * 0.08, base - s * 0.70), (cx - s * 0.18, base - s * 0.80)]):
        P = union(P, KP.tube(q, [s * 0.030, s * 0.022, s * 0.012]))
    S(cv, P, trunk, bv=s * 0.016, gl=0.25, sh=0.2, ol=0.45)
    cv.over('#a08a72', P * np.clip(KS.samp(KS.tile(1.3, 66, sx=2.4, sy=0.7), (XN - cx) / s * 0.8, YN / s * 0.5) * 0.7 - 0.2, 0, 0.7))
    r = np.random.default_rng(int(abs(cx * 977 + base * 311 + s * 5003)) + 11)
    cl = []
    for dx, dy, rr, z in ((-0.20, 0.82, 0.105, 0.3), (-0.11, 0.87, 0.10, 0.6), (-0.01, 0.95, 0.115, 0.4), (0.08, 0.89, 0.10, 0.7), (0.21, 0.79, 0.105, 0.3), (0.13, 0.75, 0.09, 0.8), (-0.05, 0.80, 0.085, 0.9), (-0.25, 0.77, 0.075, 0.5), (0.27, 0.74, 0.070, 0.5)):
        cl.append((cx + s * (dx + 0.03 * (r.random() - 0.5)), base - s * (dy + 0.03 * (r.random() - 0.5)), s * rr * (0.9 + 0.25 * r.random()), z))
    if not ICON:
        cv.mul(blur(union(*[ell(x, y + 0.02 * s, rr * 1.25, rr * 1.1) for x, y, rr, z in cl]), 0.05 * s), 0.42)
    KS.crown(cv, cl, lighten(leaf, 0.16), int(abs(cx) * 100) + 5, ragged=0.42, light=0.45)


def llama(cv, cx, base, s, d=1, col='#f2ece0', patch=None):
    """a llama in profile: long neck, small head, banana ears, four slim legs"""
    for k, dk in ((-0.24, 0.25), (0.20, 0.25), (-0.16, 0.0), (0.28, 0.0)):
        thin(cv, line([(cx + d * k * s, base - s * 0.40), (cx + d * k * s, base)], s * 0.07), darken(col, dk + 0.05), sh=0.1)
    S(cv, ell(cx, base - s * 0.46, s * 0.34, s * 0.14), col, bv=0.02, gl=0.2, sh=0.3)
    S(cv, poly([(cx + d * s * 0.18, base - s * 0.50), (cx + d * s * 0.32, base - s * 0.98), (cx + d * s * 0.42, base - s * 0.98), (cx + d * s * 0.32, base - s * 0.44)]), col, bv=0.012, gl=0.2, sh=0.2)
    S(cv, ell(cx + d * s * 0.42, base - s * 0.98, s * 0.10, s * 0.055), col, bv=0.01, gl=0.2, sh=0.1)
    for e in (-0.02, 0.03):
        S(cv, ell(cx + d * s * (0.36 + e), base - s * 1.09, s * 0.018, s * 0.05), darken(col, 0.1), bv=0.004, sh=0)
    D(cv, ell(cx + d * s * 0.42, base - s * 0.99, s * 0.012), '#1a1410')
    if patch:
        D(cv, ell(cx - d * s * 0.06, base - s * 0.48, s * 0.16, s * 0.09), patch)
    S(cv, ell(cx - d * s * 0.34, base - s * 0.50, s * 0.05, s * 0.07), col, bv=0.006, sh=0.1)


def bird(cv, x, y, s, col='#e83a2a', d=1, beak=True, up=True):
    """a flying bird seen from the side: body, two raised wings, a long curved beak (ibis)"""
    S(cv, ell(x, y, s * 0.4, s * 0.12), col, bv=0.006, gl=0.3, sh=0.1, ol=0.35)
    for k in (-0.1, 0.12):
        S(cv, poly([(x + k * s, y - s * 0.02), (x + k * s - d * s * 0.25, y - s * (0.55 if up else -0.4)), (x + k * s + d * s * 0.15, y - s * 0.02)]), darken(col, 0.1), bv=0.004, sh=0, ol=0.35)
    if beak:
        thin(cv, line(bez((x + d * s * 0.4, y), (x + d * s * 0.6, y - s * 0.02), (x + d * s * 0.72, y + s * 0.12), 6), s * 0.05), darken(col, 0.2), sh=0)


def stone_courses(cv, m, col, x0, x1, y0, y1, dy=0.035, dx=0.07, a=0.45):
    """joint lines of a cut-stone wall inside mask m"""
    segs = [((x0, y), (x1, y)) for y in np.arange(y0 + dy, y1, dy)]
    for i, y in enumerate(np.arange(y0, y1, dy)):
        segs += [((x, y), (x, y + dy)) for x in np.arange(x0 + (dx / 2 if i % 2 else 0), x1, dx)]
    cv.over(darken(col, 0.4), lines(segs, mw(0.006, 0.0025)) * m * a)


def antenna(cv, x, base, s, ang=28):
    """an ALMA-type 12 m antenna: pedestal, yoke, white dish turned up to the sky with its feed legs"""
    S(cv, rect(x - s * 0.12, base - s * 0.34, x + s * 0.12, base), '#e8eaec', bv=0.008, gl=0.4, sh=0.35)
    S(cv, union(rect(x - s * 0.2, base - s * 0.52, x - s * 0.13, base - s * 0.30), rect(x + s * 0.13, base - s * 0.52, x + s * 0.2, base - s * 0.30), rect(x - s * 0.2, base - s * 0.36, x + s * 0.2, base - s * 0.30)),
      '#d8dade', bv=0.006, gl=0.4, sh=0.3)
    cx_, cy_ = x - s * 0.05, base - s * 0.60
    S(cv, rot(rect(cx_ - s * 0.10, cy_, cx_ + s * 0.10, cy_ + s * 0.14), ang, cx_, cy_), '#c8ccd2', bv=0.006, sh=0.2)
    dm = rot(ell(cx_, cy_, s * 0.48, s * 0.16), ang, cx_, cy_)
    S(cv, dm, rgrad(cx_ - s * 0.1, cy_ - s * 0.05, s * 0.5, '#ffffff', '#b8bec8'), bv=s * 0.05, gl=0.7, sh=0.4)
    cv.mul(rot(ell(cx_ + s * 0.02, cy_ + s * 0.02, s * 0.36, s * 0.09), ang, cx_, cy_), 0.12)
    fx, fy = cx_ - s * 0.16, cy_ - s * 0.30
    legs = [tp([(k * 0.36, 0.0)], cx_, cy_, s, ang)[0] for k in (-1, 1)]
    thin(cv, lines([(p, (fx, fy)) for p in legs], mw(0.008, 0.003)), '#e8eaec', sh=0)
    S(cv, ell(fx, fy, s * 0.035), '#f4f6f8', bv=0.004, gl=0.5, sh=0.1)


def haze(cv, col, y0, y1, a=0.5):
    cv.over(col, np.clip(1 - np.abs(YN - (y0 + y1) / 2) / ((y1 - y0) / 2), 0, 1) * a)


def pylon(cv, x, base, h, col='#8a8e96'):
    thin(cv, lines([((x - h * 0.16, base), (x, base - h)), ((x + h * 0.16, base), (x, base - h)), ((x - h * 0.2, base - h * 0.75), (x + h * 0.2, base - h * 0.75)),
                    ((x - h * 0.14, base - h * 0.55), (x + h * 0.14, base - h * 0.55)), ((x - h * 0.1, base - h * 0.3), (x + h * 0.1, base - h * 0.55))], mw(0.008, 0.003)), col, sh=0.1)


def potatoes(cv, cx, cy, w, h, n, rng):
    cols = ['#6a2a6a', '#e8c040', '#c83a3a', '#8a4a9a', '#f0d890', '#a8603a', '#e87a8a', '#3a2a4a']
    for i in range(n):
        x = cx + (rng.random() - 0.5) * w
        y = cy + (rng.random() - 0.5) * h
        r = 0.022 + 0.018 * rng.random()
        S(cv, rot(ell(x, y, r * 1.3, r), rng.random() * 180, x, y), cols[i % len(cols)], bv=r * 0.5, gl=0.4, sh=0.3, ol=0.5)


def weave_basket(cv, cx, base, w, h, c1='#c83a2a', c2='#e8a030'):
    m = poly([(cx - w / 2, base - h), (cx + w / 2, base - h), (cx + w * 0.38, base), (cx - w * 0.38, base)])
    S(cv, m, vgrad(c1, darken(c1, 0.3), base - h, base), bv=0.012, gl=0.2, sh=0.4)
    cv.over(c2, lines([((cx - w / 2, y), (cx + w / 2, y)) for y in np.arange(base - h + 0.03, base, 0.05)], mw(0.014, 0.006)) * m * 0.8)
    cv.over('#2a1a1a', lines([((cx + k * w * 0.1, base - h), (cx + k * w * 0.08, base)) for k in range(-4, 5)], mw(0.006, 0.0025)) * m * 0.4)
    S(cv, ell(cx, base - h, w / 2 + 0.01, 0.025), darken(c2, 0.2), bv=0.008, gl=0.3, sh=0.2)
    return m


# ===================================================================================== Classical (3)
@wonder('classical', 'country', horizon=0.68, tod='day', ground='#7a9a5a', flank=None, people='none')
def hz_monte_alban(cv):
    """Monte Alban (Zapotec capital, from c. 500 BC): a mountaintop levelled by hand above the three valleys of
    Oaxaca; the South Platform, the arrow-shaped Building J, the carved 'Danzantes' slabs."""
    K.hills(cv, 0.62, '#a8bccc', 0.025)                               # the far ranges beyond the valleys, in haze
    t0, t1, ty = (0.08, 0.92, 0.60) if ICON else (-0.06, 1.06, 0.60)
    mt = poly([(xl(-0.05), 1.02), (xl(-0.05), 0.96), (t0 - 0.06, ty + 0.03), (t0, ty), (t1, ty), (t1 + 0.06, ty + 0.03), (xr(-0.05), 0.96), (xr(-0.05), 1.02)])
    S(cv, mt, vgrad('#7aa04a', '#2a4a1e', ty, 1.0), bv=0.02, gl=0.1, sh=0.35, ol=0.45)
    cv.img = np.clip(cv.img * (1 - 0.2 * mt[..., None] * band(ty + 0.05, 2)[..., None] * np.clip(noise(cv.rng, 24, 2)[..., None] - 0.3, 0, 1)), 0, 1)
    cv.over('#a8c870', poly([(t0, ty), (t1, ty), (t1 + 0.03, ty + 0.03), (t0 - 0.03, ty + 0.03)]))     # the levelled plaza
    lime = '#ece0c4'
    stepped(cv, 0.60, ty + 0.01, 0.66, 0.20, 3, lime, stair='#f6eedc', top_w=0.48)    # the South Platform
    stepped(cv, 0.52, ty - 0.19, 0.16, 0.06, 2, lighten(lime, 0.05), top_w=0.11)       # temple bases on top
    stepped(cv, 0.74, ty - 0.19, 0.14, 0.05, 2, lighten(lime, 0.05), top_w=0.10)
    stepped(cv, 0.17, ty + 0.01, 0.20, 0.11, 2, lime, top_w=0.12)
    S(cv, poly([(0.36, ty + 0.025), (0.42, ty - 0.01), (0.50, ty - 0.005), (0.48, ty + 0.025)]), darken(lime, 0.06), bv=0.004, gl=0.2, sh=0.3)   # Building J, askew
    if not ICON:
        stepped(cv, 0.04, ty + 0.01, 0.16, 0.10, 3, lime, stair='#f6eedc', top_w=0.08)
        stepped(cv, 0.92, ty + 0.01, 0.12, 0.07, 2, lime, top_w=0.08)
        for i, x in enumerate(np.arange(0.06, 0.30, 0.045)):            # carved slabs of the Danzantes along a wall
            S(cv, rect(x, ty + 0.04, x + 0.035, ty + 0.10), '#d8ccae', bv=0.004, sh=0.3)
            cv.over('#7a6a52', line([(x + 0.017, ty + 0.05), (x + 0.010 + 0.01 * (i % 2), ty + 0.07), (x + 0.025, ty + 0.09)], 0.003) * 0.7)
        for x in (0.30, 0.46, 0.80):
            person(cv, x, ty + 0.015, 0.05, d=1, coat='#e8dcc0', legs='#8a6a4a')


@wonder('classical', 'country', horizon=0.24, tod='dusk', ground='#4a7a3a', people='none')
def hz_newark_earthworks(cv):
    """The Newark Earthworks (Hopewell, c. AD 1-400): an octagon of earthen walls joined to a circle; the Moon's
    18.6-year cycle is marked by its rise over the octagon's gateways."""
    cv.over(vgrad('#2a2050', '#b87a8a', 0.0, 0.245), band(-1, 0.245))
    cv.over(vgrad('#6a5a8a', '#2a4a2a', 0.22, 0.4), band(0.22, 0.34) * 0.6)
    ox, oy = (0.36, 0.66) if ICON else (0.30, 0.66)
    oct_out = [(ox + 0.32 * math.cos(math.radians(22.5 + 45 * i)), oy + 0.17 * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]
    oct_in = [(ox + 0.25 * math.cos(math.radians(22.5 + 45 * i)), oy + 0.13 * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]
    cxx, cyy = (0.76, 0.40) if ICON else (0.84, 0.40)
    # the avenue
    S(cv, poly([(ox + 0.20, oy - 0.13), (cxx - 0.10, cyy + 0.06), (cxx - 0.06, cyy + 0.08), (ox + 0.26, oy - 0.10)]), '#6aa04a', bv=0.006, sh=0.2, ol=0.35)
    S(cv, sub(ell(cxx, cyy, 0.18, 0.08), ell(cxx, cyy, 0.14, 0.06)), '#7ab05a', bv=0.012, gl=0.2, sh=0.35, ol=0.5)
    walls = Z()
    for i in range(8):
        if i == 6:                                                       # the north-east gateway, toward the moonrise
            continue
        a, b = oct_out[i], oct_out[(i + 1) % 8]
        c, d = oct_in[(i + 1) % 8], oct_in[i]
        g = 0.18
        a2 = (a[0] + (b[0] - a[0]) * g, a[1] + (b[1] - a[1]) * g)
        d2 = (d[0] + (c[0] - d[0]) * g, d[1] + (c[1] - d[1]) * g)
        walls = union(walls, poly([a2, b, c, d2]))
    S(cv, walls, vgrad('#8ac05a', '#4a7a2a', oy - 0.17, oy + 0.17), bv=0.016, gl=0.2, sh=0.4, ol=0.5)
    for p in oct_in:                                                     # the small mounds that block each gateway
        S(cv, ell(p[0] + (ox - p[0]) * 0.18, p[1] + (oy - p[1]) * 0.18, 0.02, 0.012), '#7ab05a', bv=0.006, sh=0.3, ol=0.4)
    mx, my = (0.62, 0.14) if ICON else (0.50, 0.12)
    cv.add('#d8e0ff', np.clip(1 - np.hypot(XN - mx, YN - my) / 0.25, 0, 1) ** 2 * 0.5)
    K.planet(cv, mx, my, 0.07, 'moon')
    cv.add('#e8ecff', blur(line([(mx, my + 0.08), (ox + 0.12, oy - 0.15)], 0.01), 0.01) * 0.25)
    if not ICON:
        for x in np.arange(XMIN, XMAX, 0.07):
            K.tree(cv, x, 0.25 + 0.01 * math.sin(x * 9), 0.06, kind='round', leaf='#2a4a2a')
        for x, y in ((oct_out[2][0] + 0.02, oct_out[2][1] - 0.01), (oct_out[3][0], oct_out[3][1] - 0.01), (cxx + 0.16, cyy - 0.02)):
            person(cv, x, y, 0.07, d=1, coat='#3a3a4a', legs='#2a2a30')


@wonder('classical', 'desert', tod='noon', ground='#c89a5a', horizon=0.40, people='crowd')
def hz_puquios_of_nasca(cv):
    """The puquios of Nasca (from c. AD 500): spiralling stone funnels that let air and people down to underground
    aqueducts in one of the driest valleys on Earth."""
    if not ICON:
        K.hills(cv, 0.30, '#a07a58', 0.06, seed_scale=4)
        K.hills(cv, 0.36, '#8a6448', 0.04, seed_scale=6)
        cv.over(vgrad('#5a9a3a', '#3a7a2a', 0.40, 0.48), band(0.40, 0.47) * rect(XMIN, 0, XMAX, 1))
    def funnel(cx, cy, r, h):
        cv.over('#d8b07a', ell(cx, cy, r * 1.25, r * 0.5))
        for k in range(7):                                             # rings of rounded stones, narrowing downward
            f = 1 - k / 7.0
            rr, yy = r * f, cy + h * (k / 7.0)
            m = sub(ell(cx, yy, rr, rr * 0.42), ell(cx, yy + h * 0.06, rr * 0.86, rr * 0.36))
            S(cv, m, vgrad('#b8a68a', '#5a4e40', yy - rr * 0.42, yy + rr * 0.42), bv=0.004 + 0.01 * f, gl=0.2, sh=0.15, ol=0.4)
            cv.over('#3a3028', lines([((cx + rr * math.cos(math.radians(a)), yy + rr * 0.42 * math.sin(math.radians(a))),
                                        (cx + rr * 0.9 * math.cos(math.radians(a)), yy + rr * 0.38 * math.sin(math.radians(a)))) for a in range(0, 360, 16)],
                                      mw(0.006, 0.0025)) * m * 0.5)
        yb = cy + h
        S(cv, ell(cx, yb + 0.01, r * 0.14, r * 0.06), '#1a2028', bv=0.004, sh=0)
        cv.add('#7ad8ff', ell(cx, yb + 0.012, r * 0.10, r * 0.018) * 0.95)
        cv.glow(ell(cx, yb + 0.012, r * 0.1, r * 0.02), '#9ae8ff', 0.02, 0.6)
        # the spiral path down the wall
        pts = [(cx + r * (1 - t * 0.9) * math.cos(math.radians(200 + 520 * t)), cy + h * t + r * (1 - t * 0.9) * 0.4 * math.sin(math.radians(200 + 520 * t))) for t in np.linspace(0, 0.95, 40)]
        cv.over('#e8d0a8', line(pts, mw(0.014, 0.006)) * 0.7)
    if not ICON:
        for x, r in ((-0.10, 0.12), (1.10, 0.12), (1.02, 0.07)):
            funnel(x, 0.56 if r > 0.1 else 0.48, r, r * 0.6)
    funnel(0.5, 0.56, 0.42 if ICON else 0.36, 0.30 if ICON else 0.26)


# ===================================================================================== Medieval (3 + NW)
@wonder('medieval', 'sea', tod='day', water='#1aa0a8', horizon=0.48, people='none')
def hz_nan_madol(cv):
    """Nan Madol (Pohnpei, c. AD 1180-1628): islets on the reef walled with basalt columns laid crosswise like logs,
    the corners rising higher; canals between them."""
    if not ICON:
        for x in (-0.16, 1.14):
            S(cv, ell(x, 0.62, 0.12, 0.03), '#3a3a34', bv=0.008, sh=0.2)
            for i in range(4):
                S(cv, rect(x - 0.10, 0.60 - i * 0.025, x + 0.10, 0.62 - i * 0.025), '#26262a', bv=0.004, sh=0.1)
            K.tree(cv, x + 0.04, 0.52, 0.20, kind='palm', leaf='#2a7a3a')
    for x in (0.18, 0.34, 0.70, 0.86):                                  # palms and mangroves inside the walls
        K.tree(cv, x, 0.42, 0.24 + 0.06 * ((x * 10) % 2), kind='palm', leaf='#2a7a3a')
    S(cv, union(*[ell(x, 0.42, 0.10, 0.06) for x in (0.24, 0.5, 0.78)]), '#1e5a2a', bv=0.02, gl=0.1, sh=0.2)
    S(cv, ell(0.5, 0.80, 0.50 if ICON else 0.56, 0.06), '#3a3a34', bv=0.01, sh=0.3)
    x0, x1, base, lh = (0.06, 0.94, 0.80, 0.042)
    for i in range(9):                                                   # alternating courses: headers end-on, then stretchers
        y1 = base - i * lh
        y0 = y1 - lh
        rise = max(0, i - 5)
        if i >= 6:
            segs_ = [(x0 - 0.02 * rise, x0 + 0.16), (x1 - 0.16, x1 + 0.02 * rise)]
        else:
            segs_ = [(x0 - 0.004 * i, x1 + 0.004 * i)]
        for a, b in segs_:
            if i % 2 == 0:
                for x in np.arange(a, b - 0.02, 0.045):
                    # art fix pass (the ends read as boulders in the splash): flat-faced hexagonal column ends, a
                    # lit facet edge and a dark joint round each one
                    S(cv, regpoly(x + 0.022, (y0 + y1) / 2, lh * 0.56, 6, 0.0), '#4e4e56', bv=0.0015, gl=0.2, sh=0.25, ol=0.9)
                    D(cv, regpoly(x + 0.022, (y0 + y1) / 2, lh * 0.40, 6, 0.0), '#5e5e66', bv=0.001, ol=0.5)
                    cv.over('#8a8a94', line([(x + 0.022 - lh * 0.48, (y0 + y1) / 2 - lh * 0.12), (x + 0.022 - lh * 0.24, y0 + lh * 0.04), (x + 0.022 + lh * 0.24, y0 + lh * 0.04)], mw(0.003, 0.0015)) * 0.8)
            else:
                xs = a
                k = 0
                while xs < b - 0.02:
                    L = 0.20 + 0.08 * ((k * 7) % 3)
                    S(cv, rect(xs, y0 + 0.004, min(b, xs + L), y1 - 0.004), vgrad('#5a5a60', '#18181c', y0, y1), bv=0.004, gl=0.35, sh=0.25, ol=0.7)
                    cv.over('#7a7a84', rect(xs + 0.004, y0 + 0.007, min(b, xs + L) - 0.004, y0 + 0.007 + lh * 0.18) * 0.7)   # the prism's lit facet
                    xs += L + 0.006
                    k += 1
    D(cv, rect(0.44, 0.62, 0.56, 0.80), '#0e1a1a', depth=-1)
    if not ICON:                                                         # an outrigger canoe in the canal
        S(cv, poly([(0.70, 0.90), (1.02, 0.89), (0.99, 0.92), (0.73, 0.925)]), '#7a5030', bv=0.006, gl=0.3, sh=0.2)
        thin(cv, lines([((0.80, 0.90), (0.82, 0.96)), ((0.92, 0.90), (0.93, 0.96))], 0.004), '#5a3a20', sh=0)
        S(cv, rrect(0.76, 0.955, 0.98, 0.965, 0.004), '#8a6040', bv=0.003, sh=0.1)
        S(cv, poly([(0.86, 0.89), (0.86, 0.72), (0.94, 0.88)]), '#e8d8b0', bv=0.006, gl=0.3, sh=0.2)


@wonder('medieval', 'desert', tod='noon', ground='#d8b878', horizon=0.30, people='crowd')
def hz_pueblo_bonito(cv):
    """Pueblo Bonito (Chaco Canyon, c. 850-1150): a D-shaped great house of banded sandstone four and five storeys
    high, kivas in its plazas, roads running straight across the mesa."""
    cv.over(vgrad('#e8b860', '#b8783a', 0.10, 0.34), poly([(xl(-0.05), 0.34), (xl(-0.05), 0.14), (0.3, 0.12), (0.7, 0.14), (xr(-0.05), 0.12), (xr(-0.05), 0.34)]))
    cv.over('#8a5a2a', lines([((xl(-0.05), y), (xr(-0.05), y + 0.004)) for y in (0.18, 0.23, 0.28)], mw(0.008, 0.003)) * 0.5)
    if not ICON:
        cv.over('#b89a6a', lines([((-0.05, 0.82), (-0.30, 0.98)), ((1.05, 0.78), (1.30, 0.86))], 0.006) * 0.8)
    cx, fy = 0.5, 0.80
    sand = '#d8b070'
    for k, (rx, ry, hh) in enumerate(((0.46, 0.40, 0.10), (0.38, 0.32, 0.075), (0.30, 0.25, 0.05))):
        top = sub(ell(cx, fy - hh, rx, ry) * band(-1, fy - hh), ell(cx, fy - hh + 0.02, rx - 0.07, ry - 0.06) * band(-1, fy - hh + 0.03))
        side = sub(ell(cx, fy, rx, ry) * band(-1, fy), ell(cx, fy - hh, rx, ry) * band(-1, fy - hh))
        S(cv, side, vgrad('#b8803a', '#8a5a2a', fy - ry - hh, fy), bv=0.004, gl=0.1, sh=0.3, ol=0.5)
        cv.over('#6a4422', lines([((cx - rx, y), (cx + rx, y)) for y in np.arange(fy - ry - hh, fy, 0.012)], mw(0.004, 0.0015)) * side * 0.35)
        S(cv, top, vgrad('#f0cc88', '#c8964e', fy - ry - hh, fy), bv=0.004, gl=0.15, sh=0.15, ol=0.45)
        # art fix pass (the radial lines made the D read as a fan / terraces): room walls are short cross-walls on each
        # roof band only, and every storey face carries rows of small dark doorways (the T-shaped doors of Chaco)
        ring_ = sub(ell(cx, fy - hh, rx, ry) * band(-1, fy - hh), ell(cx, fy - hh, rx - 0.06, ry - 0.05) * band(-1, fy - hh))
        cv.over('#8a5a2a', lines([((cx + (rx - 0.07) * math.cos(math.radians(a)), fy - hh + (ry - 0.06) * math.sin(math.radians(a))),
                                   (cx + (rx + 0.01) * math.cos(math.radians(a)), fy - hh + (ry + 0.01) * math.sin(math.radians(a)))) for a in range(186, 360, 12)], mw(0.005, 0.002)) * ring_ * 0.7)
        for a in range(190, 352, 8 + 2 * k):
            dx, dy = cx + rx * math.cos(math.radians(a)), fy + ry * math.sin(math.radians(a)) - hh * 0.55
            if dy < fy - 0.005:
                D(cv, union(rect(dx - 0.008, dy - 0.012, dx + 0.008, dy + 0.0), rect(dx - 0.004, dy, dx + 0.004, dy + 0.014)), '#2a1a10', depth=-1)
    S(cv, rect(cx - 0.46, fy - 0.03, cx + 0.46, fy + 0.02), '#c8904a', bv=0.004, sh=0.3, ol=0.5)            # the straight south wall
    cv.over('#6a4422', lines([((cx - 0.46 + 0.03 * i, fy - 0.03), (cx - 0.46 + 0.03 * i, fy + 0.02)) for i in range(31)], mw(0.004, 0.0015)) * 0.4)
    for x, y, r in ((0.40, 0.64, 0.055), (0.60, 0.66, 0.05), (0.50, 0.72, 0.045), (0.30, 0.72, 0.035), (0.70, 0.73, 0.035)):     # kivas
        S(cv, ell(x, y, r, r * 0.42), '#e6c486', bv=0.004, gl=0.2, sh=0.1, ol=0.55)
        D(cv, ell(x, y + 0.002, r * 0.78, r * 0.32), '#6a4a2a', depth=-1)
        D(cv, ell(x, y, r * 0.12, r * 0.06), '#2a1a10')
    if not ICON:
        for x in (0.30, 0.42, 0.62):
            person(cv, x, 0.43 + 0.01 * (x > 0.5), 0.06, d=1, coat='#c84a2a', legs='#5a3a2a')


@wonder('medieval', 'desert', tod='noon', ground='#c8a070', horizon=0.62, people='workers')
def hz_chan_chan(cv):
    """Chan Chan (Chimu capital, c. 850-1470): walled palace compounds of adobe with lattice friezes of fish,
    pelicans and waves, home of the finest metalworkers of the Andes."""
    if not ICON:
        cv.over('#4a8ab0', band(0.58, 0.62) * 0.8)
        for x in np.arange(XMIN, XMAX, 0.24):
            S(cv, rect(x, 0.52, x + 0.18, 0.62), '#b88a5a', bv=0.004, sh=0.2, ol=0.3)
    x0, x1, y0, y1 = (0.04, 0.96, 0.12, 0.88) if ICON else (-0.02, 1.02, 0.18, 0.80)
    wall = '#a8784a'
    m = rect(x0, y0, x1, y1)
    S(cv, m, vgrad('#c8946a', '#8a5a34', y0, y1), bv=0.008, gl=0.1, sh=0.4)
    cv.img = np.clip(cv.img * (1 - 0.12 * m[..., None] * noise(cv.rng, 18, 2)[..., None]), 0, 1)
    h = y1 - y0
    # upper and lower bands: the diamond lattice (raised bars, dark openings)
    for ya, yb in ((y0 + h * 0.06, y0 + h * 0.34), (y0 + h * 0.70, y0 + h * 0.96)):
        band_m = rect(x0 + 0.02, ya, x1 - 0.02, yb)
        D(cv, band_m, darken(wall, 0.45), depth=-1)
        step = (yb - ya) / 2
        bars = [((x, ya), (x + (yb - ya), yb)) for x in np.arange(x0 - (yb - ya), x1, step)] + [((x, yb), (x + (yb - ya), ya)) for x in np.arange(x0 - (yb - ya), x1, step)]
        S(cv, lines(bars, mw(0.024, 0.01)) * band_m, '#d0a070', bv=0.006, gl=0.2, sh=0.25, ol=0.35)
    # middle band: fish and seabirds in relief
    ym = y0 + h * 0.52
    D(cv, rect(x0 + 0.02, y0 + h * 0.38, x1 - 0.02, y0 + h * 0.66), darken(wall, 0.15), depth=-1)
    xs = np.arange(x0 + 0.10, x1 - 0.05, 0.20 if ICON else 0.16)
    for i, x in enumerate(xs):
        if i % 2 == 0:
            fish(cv, x, ym, 0.16 if ICON else 0.12, col='#d8a878', belly='#e8c090', d=1)
        else:
            s = 0.15 if ICON else 0.11
            S(cv, union(ell(x, ym + s * 0.05, s * 0.32, s * 0.16), ell(x + s * 0.30, ym - s * 0.22, s * 0.08), poly([(x + s * 0.12, ym), (x + s * 0.26, ym - s * 0.24), (x + s * 0.32, ym - s * 0.16), (x + s * 0.22, ym + s * 0.04)])),
              '#d8a878', bv=0.008, gl=0.2, sh=0.25)
            S(cv, poly([(x + s * 0.36, ym - s * 0.24), (x + s * 0.62, ym - s * 0.12), (x + s * 0.36, ym - s * 0.18)]), '#e8b880', bv=0.004, sh=0.1)
    for x, y in ((0.30, ym + 0.06), (0.62, ym - 0.05), (0.84, y0 + h * 0.2)):
        glowdot(cv, x, y, 0.008, '#ffe080', 0.8)
    if not ICON:                                                            # metalworkers in the courtyard
        S(cv, rect(XMIN - 0.05, 0.80, XMAX + 0.05, 1.02), '#c8a070', bv=0.004, sh=0.3)
        for x, d in ((0.24, 1), (0.42, -1), (0.66, 1)):
            S(cv, rect(x + d * 0.05 - 0.03, 0.90, x + d * 0.05 + 0.03, 0.95), '#3a3a3a', bv=0.006, gl=0.5, sh=0.3)
            person(cv, x, 0.97, 0.20, d=d, pose='raise', coat='#e8dcc0', legs='#8a6a4a', head='hair', weapon_='baton')
            glowdot(cv, x + d * 0.05, 0.895, 0.01, '#ffd060', 0.9)


@wonder('medieval', 'forest', national=True, tod='dusk', horizon=0.62, people='none')
def hz_haudenosaunee_grand_council(cv):
    """The Great Law of Peace of the Haudenosaunee: the Tree of Peace, a great white pine with an eagle at its top
    and four white roots running to the four directions. Landscape and symbol only - no ceremony, no persons."""
    cv.over(vgrad('#4a3a6a', '#c88a6a', 0.0, 0.62), band(-1, 0.60) * 0.6)
    cv.over(vgrad('#8ab0c8', '#3a5a7a', 0.60, 0.70), band(0.60, 0.68) * 0.9)          # the lake
    if not ICON:
        for x in (-0.14, 1.12):                                          # bark longhouses among the trees
            S(cv, union(rect(x - 0.12, 0.70, x + 0.12, 0.80), ell(x, 0.70, 0.12, 0.06) * band(-1, 0.70)), '#7a5a3a', bv=0.02, gl=0.2, sh=0.4)
            cv.over('#4a3420', lines([((x + k * 0.04, 0.64), (x + k * 0.04, 0.80)) for k in range(-3, 4)], 0.003) * union(rect(x - 0.12, 0.70, x + 0.12, 0.80), ell(x, 0.70, 0.12, 0.06)) * 0.5)
            D(cv, rect(x - 0.02, 0.74, x + 0.02, 0.80), '#2a1a10', depth=-1)
    # four white roots, running out to the four directions
    roots = [[(0.5, 0.86), (0.30, 0.88), (0.06 if ICON else -0.2, 0.90)], [(0.5, 0.86), (0.70, 0.88), (0.94 if ICON else 1.2, 0.90)],
             [(0.5, 0.86), (0.46, 0.92), (0.38, 0.99)], [(0.5, 0.86), (0.56, 0.93), (0.66, 0.99)]]
    for r in roots:
        S(cv, taper(r, mw(0.05, 0.03), mw(0.014, 0.006)), '#f4f0e6', bv=0.01, gl=0.4, sh=0.35)
    # the white pine: a tall straight trunk, flat tiers of needles
    S(cv, taper([(0.5, 0.88), (0.5, 0.14)], 0.07, 0.02), vgrad('#6a5040', '#3a2a20', 0.1, 0.9), bv=0.012, gl=0.2, sh=0.4)
    for i, (y, w) in enumerate(((0.76, 0.40), (0.64, 0.38), (0.53, 0.34), (0.42, 0.30), (0.32, 0.24), (0.23, 0.17))):
        off = 0.03 * (1 if i % 2 else -1)
        S(cv, union(ell(0.5 + off - w * 0.45, y, w * 0.38, 0.045), ell(0.5 + off + w * 0.45, y - 0.01, w * 0.36, 0.042), ell(0.5 + off, y - 0.02, w * 0.3, 0.05)),
          vgrad('#3a7a4a', '#1a4a2a', y - 0.05, y + 0.04), bv=0.018, gl=0.15, sh=0.3)
    # the eagle at the crown
    ex, ey = 0.5, 0.14
    S(cv, union(ell(ex, ey, 0.05, 0.065), poly([(ex - 0.03, ey + 0.04), (ex + 0.03, ey + 0.04), (ex + 0.015, ey + 0.10), (ex - 0.015, ey + 0.10)])), '#4a2e1a', bv=0.012, gl=0.3, sh=0.3)
    S(cv, ell(ex + 0.012, ey - 0.06, 0.03, 0.027), '#f8f6f0', bv=0.008, gl=0.4, sh=0.1)
    S(cv, poly([(ex + 0.035, ey - 0.065), (ex + 0.06, ey - 0.05), (ex + 0.036, ey - 0.045)]), '#f0b030', bv=0.003, sh=0)
    # the council fire at the foot of the tree
    K.flame(cv, 0.24 if ICON else 0.22, 0.90, 0.10)


@wonder('renaissance', 'coast', national=True, tod='day', water='#1aa0b8', ground='#2a2a2c', horizon=0.42, people='none')
def hz_puuhonua_o_honaunau(cv):
    """Pu'uhonua o Honaunau (Hawai'i): a place of refuge on a lava shore, its great wall of fitted lava stone, the
    Hale o Keawe with its carved ki'i. Architecture and landscape only."""
    S(cv, poly([(xl(-0.05), 0.62), (0.30, 0.58), (0.70, 0.60), (xr(-0.05), 0.56), (xr(-0.05), 1.02), (xl(-0.05), 1.02)]), vgrad('#3a3a3c', '#141416', 0.56, 1.0), bv=0.01, gl=0.15, sh=0.3)
    # the great wall of fitted lava stone, left
    wl = poly([(xl(-0.05), 0.52), (0.40, 0.56), (0.40, 0.74), (xl(-0.05), 0.72)])
    S(cv, wl, vgrad('#4a4a4c', '#1a1a1c', 0.52, 0.74), bv=0.01, gl=0.2, sh=0.4)
    stones = [(x + 0.02 * ((i * 3) % 2), y) for i, (x, y) in enumerate((x, y) for x in np.arange(xl(-0.05), 0.40, 0.05) for y in np.arange(0.56, 0.73, 0.04))]
    cv.over('#0a0a0c', ells([(x, y, 0.026, 0.02) for x, y in stones], soft=0.6) * 0 + lines([((x - 0.025, y + 0.02), (x + 0.025, y + 0.018)) for x, y in stones] + [((x + 0.025, y - 0.02), (x + 0.022, y + 0.02)) for x, y in stones], mw(0.006, 0.0025)) * wl * 0.6)
    # the temple house: low stone platform, thatched walls, steep thatched roof
    hx = 0.66
    S(cv, rect(hx - 0.22, 0.68, hx + 0.22, 0.76), '#2a2a2c', bv=0.008, gl=0.2, sh=0.4)
    S(cv, rect(hx - 0.15, 0.54, hx + 0.15, 0.68), vgrad('#c8a050', '#8a6a30', 0.54, 0.68), bv=0.008, gl=0.2, sh=0.3)
    S(cv, poly([(hx - 0.19, 0.55), (hx, 0.24), (hx + 0.19, 0.55)]), vgrad('#e8c870', '#a07a30', 0.24, 0.55), bv=0.012, gl=0.25, sh=0.35)
    cv.over('#7a5a20', lines([((hx - 0.19 + 0.38 * t, 0.55), (hx, 0.26)) for t in np.linspace(0.08, 0.92, 9)], mw(0.006, 0.0025)) * poly([(hx - 0.19, 0.55), (hx, 0.24), (hx + 0.19, 0.55)]) * 0.4)
    D(cv, rect(hx - 0.03, 0.60, hx + 0.03, 0.68), '#2a1a0e', depth=-1)
    # carved wooden ki'i before it: tall posts with crested heads
    for x, h in ((0.36, 0.34), (0.46, 0.28), (0.90, 0.30)) if ICON else ((0.36, 0.34), (0.46, 0.28), (0.90, 0.30), (0.98, 0.24)):
        base = 0.82
        S(cv, rect(x - 0.022, base - h, x + 0.022, base), vgrad('#7a5030', '#3a2414', base - h, base), bv=0.008, gl=0.2, sh=0.4)
        S(cv, union(ell(x, base - h, 0.03, 0.035), poly([(x - 0.035, base - h - 0.01), (x, base - h - 0.07), (x + 0.035, base - h - 0.01)])), '#6a4428', bv=0.008, gl=0.2, sh=0.3)
        D(cv, union(rect(x - 0.02, base - h + 0.015, x + 0.02, base - h + 0.025), ell(x, base - h + 0.05, 0.015, 0.008)), '#2a1608')
    for x, lean in ((0.12, 1), (0.92, -1)) if ICON else ((0.12, 1), (0.92, -1), (-0.15, 1), (1.18, -1)):
        S(cv, taper([(x, 0.86), (x + lean * 0.06, 0.50), (x + lean * 0.12, 0.24)], 0.035, 0.022), '#8a6a4a', bv=0.006, sh=0.2)
        tx, ty = x + lean * 0.12, 0.24
        for a in (-160, -120, -60, -20, 30, 200):
            S(cv, taper(bez((tx, ty), (tx + 0.14 * math.cos(math.radians(a)), ty + 0.14 * math.sin(math.radians(a)) - 0.03), (tx + 0.2 * math.cos(math.radians(a)), ty + 0.2 * math.sin(math.radians(a)) + 0.05), 8), 0.035, 0.006), '#3a8a3a', bv=0.006, gl=0.2, sh=0.15)


# ===================================================================================== Renaissance (3 + NW)
@wonder('renaissance', 'country', tod='day', ground='#5a8a3a', horizon=0.70, people='crowd', flank='trees')
def hz_guarani_missions(cv):
    """The Jesuit missions of the Guarani (1609-1767): mission towns round a great grass square, their churches of
    red sandstone carved by Guarani masons; famous for their musicians and instrument makers."""
    for x in (0.08, 0.92, 0.0, 1.0):
        K.tree(cv, x, 0.84, 0.36, kind='round', leaf='#2a6a2a')
    red, dark = '#b8583a', '#7a3220'
    cx = 0.5
    S(cv, rect(cx - 0.30, 0.40, cx + 0.30, 0.86), vgrad('#c8684a', '#8a3a24', 0.4, 0.86), bv=0.01, gl=0.15, sh=0.4)
    # the baroque gable: a curved pediment with volutes and a cross-less finial
    gab = union(poly([(cx - 0.22, 0.40), (cx - 0.12, 0.26), (cx + 0.12, 0.26), (cx + 0.22, 0.40)]), ell(cx, 0.26, 0.12, 0.08) * band(-1, 0.27))
    S(cv, gab, vgrad('#d0745a', '#a04a30', 0.18, 0.40), bv=0.01, gl=0.2, sh=0.35)
    for k in (-1, 1):
        S(cv, ell(cx + k * 0.22, 0.385, 0.035), red, bv=0.012, gl=0.3, sh=0.3)
        D(cv, ell(cx + k * 0.22, 0.385, 0.016), dark, depth=-1)
    S(cv, rect(cx - 0.32, 0.385, cx + 0.32, 0.41), '#d8805e', bv=0.006, gl=0.3, sh=0.3)
    for x in (cx - 0.27, cx - 0.15, cx + 0.15, cx + 0.27):            # pilasters
        S(cv, rect(x - 0.022, 0.42, x + 0.022, 0.86), '#c8684a', bv=0.008, gl=0.25, sh=0.25)
        S(cv, rect(x - 0.03, 0.42, x + 0.03, 0.44), '#e0906e', bv=0.004, sh=0.1)
    door = union(rect(cx - 0.08, 0.60, cx + 0.08, 0.86), ell(cx, 0.60, 0.08))
    S(cv, union(rect(cx - 0.10, 0.58, cx + 0.10, 0.86), ell(cx, 0.58, 0.10)), '#d8805e', bv=0.01, gl=0.3, sh=0.2)
    D(cv, door, '#2a140c', depth=-1)
    for x in (cx - 0.21, cx + 0.21):                                    # niches with carved saints
        D(cv, union(rect(x - 0.03, 0.50, x + 0.03, 0.62), ell(x, 0.50, 0.03)), dark, depth=-1)
        S(cv, union(ell(x, 0.52, 0.012), rect(x - 0.015, 0.53, x + 0.015, 0.61)), '#e0a080', bv=0.004, sh=0.1)
    D(cv, ell(cx, 0.31, 0.04), '#3a1a10', depth=-1)
    S(cv, union(rect(cx - 0.008, 0.10, cx + 0.008, 0.20), rect(cx - 0.03, 0.13, cx + 0.03, 0.145)), '#d8805e', bv=0.004, sh=0.2)
    if not ICON:                                                        # musicians on the steps, a procession across the square
        S(cv, rect(cx - 0.36, 0.86, cx + 0.36, 0.90), '#c8a080', bv=0.004, sh=0.3)
        for x, w in ((cx - 0.20, 'staff'), (cx + 0.20, 'staff')):
            person(cv, x, 0.94, 0.18, d=1 if x < cx else -1, pose='hold', coat='#f0e8d8', legs='#8a6a4a', head='hair')
        for x in (-0.20, -0.08, 1.06, 1.18):
            house(cv, x, 0.84, 0.12, 0.10, wall=PLASTER, roof='hip', roofc=TILE, windows='arched', door=False)


@wonder('renaissance', 'country', tod='day', ground='#6a8a3a', horizon=0.56, people='crowd')
def hz_erie_canal(cv):
    """The Erie Canal (1817-25): 363 miles and 83 locks from the Hudson to Lake Erie; the 'Flight of Five' at
    Lockport; opened with a chain of cannon salutes from Buffalo to New York."""
    rng = cv.rng
    for _ in range(10 if ICON else 24):                                  # autumn woods on the ridge
        x = 0.04 + 0.92 * rng.random() if ICON else randx(rng)
        K.tree(cv, x, 0.58 + 0.02 * rng.random(), 0.12 + 0.06 * rng.random(), kind='round', leaf=('#c84a2a', '#e08a2a', '#b83a2a', '#d8a030', '#6a8a3a')[int(rng.integers(5))])
    if not ICON:                                                          # the flight of locks climbing the ridge, a town with spires
        for i in range(4):
            S(cv, rect(-0.25 + i * 0.10, 0.62 - i * 0.04, -0.15 + i * 0.10, 0.70), '#9a9890', bv=0.004, sh=0.3)
            cv.over('#3a7a6a', rect(-0.24 + i * 0.10, 0.625 - i * 0.04, -0.16 + i * 0.10, 0.64 - i * 0.04))
        for x in (1.05, 1.14):
            house(cv, x, 0.58, 0.05, 0.08, wall='#f4f2ec', roof='spire', roofc='#f4f2ec', rh=0.12, windows='slits', door=False)
    # the towpath and the lock walls of cut stone
    S(cv, rect(xl(-0.05), 0.60, xr(-0.05), 0.66), '#a89a78', bv=0.004, sh=0.2)
    lw = rect(xl(-0.05), 0.66, xr(-0.05), 0.76)
    S(cv, lw, vgrad('#b8b4aa', '#7a7670', 0.66, 0.76), bv=0.006, gl=0.1, sh=0.3)
    stone_courses(cv, lw, '#a8a49a', xl(-0.05), xr(-0.05), 0.66, 0.76, dy=0.025, dx=0.06)
    cv.over(vgrad('#4a8a6a', '#1a4a3a', 0.76, 1.0), band(0.76, 1.02))
    cv.add('#ffffff', lines([((x, y), (x + 0.08, y)) for x, y in ((0.1, 0.86), (0.5, 0.92), (0.3, 0.97), (0.8, 0.88))], mw(0.006, 0.002)) * 0.3)
    # the lock gate on the right: heavy timber leaves and a long balance beam
    gx = 0.80
    S(cv, rect(gx - 0.02, 0.58, gx + 0.14, 0.96), '#5a3a22', bv=0.01, gl=0.25, sh=0.4)
    cv.over('#3a2414', lines([((gx - 0.02, y), (gx + 0.14, y)) for y in np.arange(0.62, 0.96, 0.05)], mw(0.008, 0.003)) * 0.8)
    S(cv, line([(gx + 0.12, 0.60), (gx - 0.18 if ICON else gx - 0.22, 0.56)], mw(0.03, 0.012)), '#6a4428', bv=0.006, gl=0.3, sh=0.3)
    # the narrow boat, towed by a mule on the towpath
    bx = 0.40
    S(cv, poly([(bx - 0.30, 0.82), (bx + 0.30, 0.82), (bx + 0.26, 0.90), (bx - 0.27, 0.90)]), '#7a4a2a', bv=0.008, gl=0.3, sh=0.3)
    S(cv, rect(bx - 0.18, 0.76, bx + 0.14, 0.82), '#e8dcc0', bv=0.006, gl=0.2, sh=0.2)
    D(cv, union(*[rect(bx - 0.15 + i * 0.07, 0.78, bx - 0.11 + i * 0.07, 0.80) for i in range(4)]), '#3a2a1a')
    S(cv, rect(bx - 0.20, 0.745, bx + 0.16, 0.765), '#a8342a', bv=0.004, sh=0.2)
    thin(cv, line([(bx - 0.26, 0.80), (0.08 if ICON else -0.02, 0.50)], mw(0.006, 0.0025)), '#e8dcc0', sh=0)
    horse(cv, 0.14 if ICON else 0.02, 0.62, 0.16 if ICON else 0.12, d=-1, col='#7a6a5a', kind='mule', legs='walk')
    if not ICON:                                                          # the cannon of the salute on the bank
        cannon(cv, 1.04, 0.58, 0.16, d=-1, metal='#3a3a40')
        K.puff(cv, 0.94, 0.52, 0.06, 5)


@wonder('renaissance', 'country', tod='day', ground='#3a7a3a', horizon=0.70, people='none')
def hz_citadelle_laferriere(cv):
    """The Citadelle Laferriere (Haiti, 1805-20): the fortress of independence on Bonnet a l'Eveque, its prow-shaped
    bastion facing north over the plain; ruins of Sans-Souci palace below."""
    cv.over('#3a8ac8', band(0.66, 0.71) * 0.9)
    pk = poly([(xl(-0.05), 1.02), (xl(-0.05), 0.86), (0.04, 0.74), (0.14, 0.60), (0.30, 0.55), (0.52, 0.52), (0.80, 0.55), (0.94, 0.62), (xr(-0.05), 0.80), (xr(-0.05), 1.02)])
    S(cv, pk, vgrad('#4a8a3a', '#1a4a1e', 0.48, 1.0), bv=0.03, gl=0.1, sh=0.3)
    cv.img = np.clip(cv.img * (1 - 0.25 * pk[..., None] * np.clip(noise(cv.rng, 30, 2)[..., None] - 0.3, 0, 1)), 0, 1)
    stone = '#b8a888'
    # the fortress: sheer walls some 40 m high; the prow - a sharp corner bastion - pointing at the viewer
    # art fix pass (it read as a block): the prow is a SHARP corner, its foot lower and its crest higher than the
    # receding faces, the lit face and the shaded face strongly apart
    px_, top, bot = 0.44, 0.12, 0.66
    left = poly([(px_, top), (0.10, top + 0.14), (0.12, bot - 0.12), (px_, bot)])
    right = poly([(px_, top), (0.94, top + 0.12), (0.94, bot - 0.12), (px_, bot)])
    S(cv, left, vgrad('#dccca8', '#9a8a68', top, bot), bv=0.008, gl=0.2, sh=0.45)
    S(cv, right, vgrad('#9a8c70', '#5a4e3c', top, bot), bv=0.008, gl=0.1, sh=0.45)
    cv.img = np.clip(cv.img * (1 - 0.18 * union(left, right)[..., None] * np.clip(noise(cv.rng, 20, 2)[..., None] - 0.2, 0, 1)), 0, 1)
    cv.over('#3a3024', line([(px_, top), (px_, bot)], mw(0.008, 0.003)) * 0.6)
    for i, f in enumerate((0.16,)):                                         # a tier of gun ports, high up
        pass
    for f in (0.22, 0.42, 0.62):                                            # three tiers of gun ports, in perspective
        yl = [(px_ + (0.11 - px_) * t, top + 0.14 * t + (bot - top - 0.26 * t) * f) for t in np.linspace(0.12, 0.88, 4)]
        yr = [(px_ + (0.94 - px_) * t, top + 0.12 * t + (bot - top - 0.24 * t) * f) for t in np.linspace(0.10, 0.90, 6)]
        D(cv, union(*[rect(x - 0.011, y - 0.011, x + 0.011, y + 0.011) for x, y in yl + yr]), '#1a1410', depth=-1)
    S(cv, poly([(0.56, top + 0.10), (0.56, top + 0.04), (0.88, top + 0.08), (0.88, top + 0.13)]), '#8a7c62', bv=0.006, gl=0.15, sh=0.3)   # the upper battery
    S(cv, poly([(0.56, top + 0.04), (0.62, top + 0.02), (0.90, top + 0.06), (0.88, top + 0.08)]), '#c8b898', bv=0.004, sh=0.1)
    cv.over('#fff4dc', line([(px_, top), (px_, bot)], mw(0.010, 0.004)) * 0.35)        # light on the prow's edge
    if not ICON:
        for x, y, r in ((-0.20, 0.62, 0.08), (0.0, 0.66, 0.10), (1.02, 0.62, 0.09), (1.18, 0.66, 0.07)):     # clouds below the summit
            K.puff(cv, x, y, r, 4)
        S(cv, rect(1.00, 0.86, 1.22, 0.94), '#d8c8a8', bv=0.006, sh=0.3)          # Sans-Souci's ruins
        D(cv, union(*[union(rect(x, 0.88, x + 0.025, 0.94), ell(x + 0.0125, 0.88, 0.0125)) for x in np.arange(1.02, 1.20, 0.045)]), '#2a2018', depth=-1)


@wonder('renaissance', 'interior', national=True, people='none')
def hz_botanical_expedition(cv):
    """The Royal Botanical Expedition of New Granada (1783-1816, Jose Celestino Mutis): some 6,700 plant plates
    painted in brilliant colour by a school of local artists; cinchona among them."""
    def plant(x, base, s):
        thin(cv, line(bez((x, base), (x + s * 0.05, base - s * 0.5), (x - s * 0.02, base - s * 0.95), 10), mw(0.012, 0.004)), '#3a6a2a', sh=0)
        for k, (dy, d) in enumerate(((0.25, -1), (0.42, 1), (0.58, -1), (0.72, 1))):
            leaf(cv, x + d * s * 0.12, base - s * dy, s * 0.26, col='#3a8a3a', ang=-35 if d > 0 else 215)
        for dx, dy in ((0.0, 0.98), (0.10, 0.88), (-0.10, 0.86), (0.05, 0.78)):
            fx, fy = x + dx * s, base - dy * s
            S(cv, union(*[ell(fx + s * 0.04 * math.cos(a), fy + s * 0.04 * math.sin(a), s * 0.035) for a in np.linspace(0, 6.28, 6)]), '#e0303a', bv=0.006, gl=0.4, sh=0.2)
            D(cv, ell(fx, fy, s * 0.018), '#f8d040')
    if ICON:
        cv.fill(vgrad('#6a4424', '#2a1a0e', 0.0, 1.0))
        S(cv, rrect(0.04, 0.10, 0.96, 0.92, 0.02), '#2a4a2a', bv=0.01, gl=0.2, sh=0.5)          # the portfolio, open
        S(cv, rect(0.08, 0.14, 0.48, 0.88), '#efe4c8', bv=0.006, gl=0.1, sh=0.2)
        S(cv, rect(0.52, 0.14, 0.92, 0.88), '#f4ecd4', bv=0.006, gl=0.1, sh=0.2)
        cv.over('#8a7a5a', line(bez((0.28, 0.82), (0.30, 0.5), (0.26, 0.24), 10), 0.008) * 0.6)    # the pencil sketch
        for y in (0.36, 0.52, 0.68):
            cv.over('#8a7a5a', ell(0.24 if y != 0.52 else 0.34, y, 0.06, 0.025, soft=0.6) * 0.25)
        plant(0.72, 0.84, 0.64)
        return
    # splash: the study in Mariquita / Santa Fe - painters at long tables, the botanist with a cinchona branch
    window_view(cv, rect(0.62, 0.10, 0.94, 0.52), lambda c: (K.sky(c, 'day', horizon=0.40), K.mountains(c, 0.52, '#4a8a4a', n=3, height=0.25, snow=False)),
                frame='#5a3a22', bars=[((0.78, 0.10), (0.78, 0.52)), ((0.62, 0.30), (0.94, 0.30))])
    for x in (-0.20, 0.08):                                               # specimen cases
        S(cv, rect(x, 0.16, x + 0.22, 0.70), '#6a4424', bv=0.01, sh=0.4)
        for y in np.arange(0.20, 0.66, 0.11):
            D(cv, rect(x + 0.02, y, x + 0.20, y + 0.09), '#d8e4d0', depth=-1)
            leaf(cv, x + 0.11, y + 0.045, 0.06, col='#4a8a3a', ang=-20)
    S(cv, rect(XMIN - 0.05, 0.80, XMAX + 0.05, 0.85), '#7a4a24', bv=0.008, gl=0.3, sh=0.4)
    for x in np.arange(XMIN + 0.08, XMAX - 0.05, 0.22):
        S(cv, rect(x - 0.06, 0.785, x + 0.06, 0.80), '#f4ecd4', bv=0.003, sh=0.2)
        plant(x, 0.80, 0.03)
    busts(cv, list(np.arange(XMIN + 0.08, XMAX - 0.05, 0.22)), 0.93, 0.12, ['#3a4a6a', '#6a3a2a', '#e8e0d0', '#4a5a3a'])
    P = person(cv, 0.50, 0.80, 0.42, d=-1, pose='raise', coat='#2a2a3a', legs='#3a3430', head='hair', headc='#e8e4dc', belt='#c8a050')
    hx, hy = P['a1'][1]
    plant(hx, hy + 0.02, 0.12)


# ===================================================================================== Industrial (3)
@wonder('industrial', 'mountain', tod='day', horizon=0.56, people='none')
def hz_central_andean_railway(cv):
    """The Ferrocarril Central Andino (1870-1908, Ernest Malinowski): from Callao over the Andes at 4,782 m, through
    zigzags and 58 bridges - Verrugas among them."""
    a0, a1 = xl(-0.05), xr(-0.05)
    deck = 0.44
    cv.over(vgrad('#b9c2cc', '#8e8a84', 0.50, 0.75), poly([(0.06, 0.505), (0.94, 0.505), (0.94, 1.03), (0.06, 1.03)]))
    riv = lambda: (KP.tube([(0.512, 0.640), (0.500, 0.700), (0.520, 0.760), (0.492, 0.835), (0.516, 0.920), (0.504, 1.06)], [0.006, 0.013, 0.024, 0.042, 0.066, 0.100]))
    for (pts, c, q, hz_, sz) in (([(a0, 0.485), (0.18, 0.500), (0.34, 0.545), (0.455, 0.605), (0.530, 0.675)], '#a49c98', 11, 0.62, 0.030),       # spurs that interlock, one behind the other
                                 ([(a1, 0.480), (0.82, 0.495), (0.67, 0.540), (0.555, 0.600), (0.478, 0.690)], '#a09894', 12, 0.55, 0.030),
                                 ([(a0, 0.470), (0.10, 0.495), (0.27, 0.560), (0.385, 0.655), (0.468, 0.780), (0.486, 0.86)], '#a69684', 13, 0.34, 0.046),
                                 ([(a1, 0.465), (0.92, 0.490), (0.75, 0.555), (0.635, 0.650), (0.560, 0.770), (0.540, 0.86)], '#9c8c7c', 14, 0.30, 0.046),
                                 ([(a0, 0.46), (0.08, 0.49), (0.24, 0.575), (0.34, 0.69), (0.405, 0.84), (0.425, 1.03)], '#a89078', 1, 0.10, 0.075),
                                 ([(a1, 0.45), (0.94, 0.48), (0.77, 0.565), (0.665, 0.69), (0.605, 0.83), (0.585, 1.03)], '#94806c', 2, 0.10, 0.075)):
        m = poly(KS.crest(pts, q, rough=0.12) + [(pts[-1][0], 1.03), (pts[0][0], 1.03)])
        cv.mul(blur(m, 0.012), 0.16)
        KS.rock_wall(cv, m, c, q, size=mw(0.10, sz), tall=1.1, strata=0.6, turf='#98985c')
        KS.rock_face(cv, m, q, a=0.8, ribs=0.9)
        cv.over('#b9c8d8', m * hz_ * np.clip(1.25 - (YN - 0.46) / 0.5, 0.35, 1))
        if q in (14, 2):                                                 # the Rimac
            rv = riv() * (YN < 0.88 if q == 14 else 1.0)
            cv.over(vgrad('#a4c4d0', '#4a7c90', 0.56, 1.0), rv)
            cv.over('#ffffff', rv * np.clip(KS.samp(KS.tile(1.2, 66, sx=1.6, sy=0.8), XN * 2.4, YN * 1.6) * 0.5 - 0.15, 0, 0.8))             # white water
        if q == 1 and not ICON:                                          # below the bridge the line comes up in zigzags
            zz = [(0.420, 0.965), (0.225, 0.905), (0.385, 0.835), (0.215, 0.772), (0.325, 0.708), (0.190, 0.655)]
            cv.over('#40362e', line([(x, y + 0.007) for x, y in zz], 0.012) * m * 0.55)
            cv.over('#efe2c8', line(zz, 0.0052) * m * 0.90)
    for (pts, q) in (([(a0, 0.235), (0.00, 0.255), (0.075, 0.335), (0.135, 0.47), (0.180, 0.66), (0.205, 1.03)], 5),               # the near walls
                     ([(a1, 0.195), (1.00, 0.235), (0.925, 0.325), (0.865, 0.47), (0.825, 0.66), (0.800, 1.03)], 6)):
        m = poly(KS.crest(pts, q, rough=0.14) + [(pts[0][0], 1.03)])
        cv.mul(blur(m, 0.022), 0.32)
        KS.rock_wall(cv, m, '#857a74', q, size=mw(0.17, 0.115), tall=1.25, strata=0.6, turf='#8f8f5a')
        KS.rock_face(cv, m, q, a=0.9, snow=0.315, ribs=1.0)
        if not ICON:                                                     # the ledge cut for the line, and its tunnel
            k = 1 if pts[0][0] < 0.5 else -1
            e = 0.5 - k * 0.355
            x_t = 0.5 - k * 0.64
            led = rect(min(x_t - k * 0.03, e), deck - 0.002, max(x_t - k * 0.03, e), deck + 0.052)
            cv.mul(blur(rect(min(x_t, e), deck - 0.155, max(x_t, e), deck), 0.012) * m, 0.42)
            S(cv, led, '#b8a890', bv=0.005, gl=0.15, sh=0.35, ol=0.5)
            cv.over('#5e5144', lines([((x, deck), (x, deck + 0.052)) for x in np.arange(-0.24, 1.24, 0.031)] + [((-0.3, deck + 0.026), (1.3, deck + 0.026))], 0.0022) * led * 0.6)
            S(cv, union(rect(x_t - 0.052, deck - 0.125, x_t + 0.052, deck), ell(x_t, deck - 0.125, 0.052)), '#c4b49a', bv=0.006, gl=0.15, sh=0.35, ol=0.5)
            D(cv, union(rect(x_t - 0.036, deck - 0.118, x_t + 0.036, deck), ell(x_t, deck - 0.118, 0.036)), '#0c0a0a', depth=-1)
    for x in (0.36, 0.64):                                               # the steel trestle towers on their masonry feet
        b0, b1 = deck + 0.035, 0.955
        f = lambda t: 0.028 + 0.044 * t
        S(cv, poly([(x - 0.084, 0.945), (x + 0.084, 0.945), (x + 0.100, 1.04), (x - 0.100, 1.04)]), '#b4a48c', bv=0.008, gl=0.15, sh=0.4)
        lv = [0.0, 0.19, 0.38, 0.58, 0.79, 1.0]
        Y_ = lambda t: b0 + (b1 - b0) * t
        web = [((x - f(t), Y_(t)), (x + f(t), Y_(t))) for t in lv[1:-1]]
        for t0, t1 in zip(lv, lv[1:]):
            web += [((x - f(t0), Y_(t0)), (x + f(t1), Y_(t1))), ((x + f(t0), Y_(t0)), (x - f(t1), Y_(t1)))]
        S(cv, lines(web, mw(0.009, 0.0042)), '#94402e', bv=0.002, gl=0.2, sh=0.25, ol=0.4)
        S(cv, lines([((x - f(0), b0), (x - f(1), b1)), ((x + f(0), b0), (x + f(1), b1))], mw(0.017, 0.0105)), '#b85640', bv=0.004, gl=0.3, sh=0.35, ol=0.5)
    x0, x1 = (0.04, 0.96) if ICON else (0.115, 0.885)
    S(cv, rect(x0, deck, x1, deck + 0.035), '#a04630', bv=0.004, gl=0.3, sh=0.4)
    cv.over('#4a1a10', lines([((x, deck + 0.004), (x + 0.03, deck + 0.031)) for x in np.arange(x0, x1, 0.03)] + [((x + 0.03, deck + 0.004), (x, deck + 0.031)) for x in np.arange(x0, x1, 0.03)], mw(0.005, 0.002)) * rect(x0, deck, x1, deck + 0.035) * 0.6)
    # the locomotive
    lx = 0.46
    S(cv, rrect(lx - 0.14, deck - 0.10, lx + 0.06, deck - 0.02, 0.03), '#1e1e22', bv=0.012, gl=0.5, sh=0.3)
    S(cv, rect(lx + 0.04, deck - 0.15, lx + 0.14, deck - 0.02), '#2a2a30', bv=0.008, gl=0.4, sh=0.3)
    D(cv, rect(lx + 0.07, deck - 0.13, lx + 0.12, deck - 0.09), '#ffd890')
    S(cv, rect(lx - 0.11, deck - 0.16, lx - 0.07, deck - 0.10), '#1e1e22', bv=0.006, gl=0.4, sh=0.2)
    if not ICON:
        S(cv, ell(lx - 0.022, deck - 0.103, 0.017, 0.016), '#c89a4a', bv=0.006, gl=0.8, sh=0.2)                                      # brass dome, lamp and buffer beam
        cv.glow(ell(lx - 0.147, deck - 0.082, 0.006), '#ffe0a0', 0.012, 0.9)
        S(cv, rect(lx - 0.158, deck - 0.040, lx - 0.138, deck - 0.020), '#b8342a', bv=0.003, gl=0.3, sh=0.2)
    D(cv, rect(lx - 0.14, deck - 0.065, lx + 0.06, deck - 0.05), '#b8342a')
    for x in (lx - 0.10, lx - 0.04, lx + 0.02, lx + 0.10):
        wheel(cv, x, deck - 0.02, 0.025, col='#b8342a', spokes=6)
    K.puff(cv, lx - 0.085, deck - 0.20, 0.07, 6, drift=(0.055, -0.045))
    if not ICON:
        for i, x in enumerate((0.70, 0.86, 1.02)):
            S(cv, rect(x - 0.07, deck - 0.09, x + 0.07, deck - 0.02), '#8a3a2a' if i % 2 else '#6a6a70', bv=0.008, gl=0.3, sh=0.3)
            cv.over('#1c1a1a', union(*[rect(x + o - 0.010, deck - 0.075, x + o + 0.010, deck - 0.050) for o in (-0.045, -0.015, 0.015, 0.045)]) * 0.55)
            for k in (-1, 1):
                wheel(cv, x + k * 0.04, deck - 0.02, 0.02, col='#2a2a2a', spokes=4)


@wonder('industrial', 'desert', tod='day', ground='#b8582a', horizon=0.56, people='workers')
def hz_goldfields_pipeline(cv):
    """The Goldfields Water Supply Scheme (C. Y. O'Connor, opened 1903): 530 km of steel pipe and eight pumping
    stations carrying water from Mundaring Weir to the goldfields of Kalgoorlie."""
    rng = cv.rng
    for _ in range(18 if ICON else 40):                                    # saltbush and mulga scrub
        x, y = (0.02 + 0.96 * rng.random()) if ICON else randx(rng), 0.58 + 0.40 * rng.random() ** 1.5
        r = 0.008 + 0.03 * (y - 0.56)
        S(cv, ell(x, y, r * 1.5, r), '#7a8a6a', bv=0.004, gl=0.1, sh=0.2, ol=0.3)
    if not ICON:
        for x in (1.06, 1.16):                                           # headframes of the mines on the horizon
            thin(cv, lines([((x - 0.03, 0.56), (x, 0.42)), ((x + 0.03, 0.56), (x, 0.42)), ((x - 0.02, 0.50), (x + 0.02, 0.50))], 0.004), '#5a4a3a', sh=0)
            S(cv, ell(x, 0.42, 0.012), '#5a4a3a', bv=0.003, sh=0)
        house(cv, -0.12, 0.74, 0.20, 0.14, wall=BRICK, roof='gable', roofc='#7a7a80', courses='brick', windows='arched', door=True)
        chimney(cv, -0.02, 0.62, 0.30, w=0.04)
        S(cv, union(rect(1.04, 0.70, 1.22, 0.82), ell(1.13, 0.70, 0.09, 0.02)), '#9aa0a8', bv=0.01, gl=0.5, sh=0.3)
        cv.add('#c8e8ff', blur(ell(1.13, 0.66, 0.04, 0.06), 0.02) * 0.8)
    vx, vy = (0.80, 0.56)
    for t in np.linspace(0.06, 1.0, 9):                                   # low supports under the pipe
        x = vx + ((0.0 if ICON else -0.25) - vx) * t
        y = vy + (0.90 - vy) * t
        S(cv, rect(x - 0.03 * t, y, x + 0.03 * t, y + 0.06 * t), '#c8bca8', bv=0.004, sh=0.3)
    x0 = 0.0 if ICON else -0.25
    pipe = poly([(vx, vy - 0.004), (x0 - 0.02, 0.90 - 0.12), (x0 + 0.02, 0.90 + 0.01), (vx, vy + 0.004)])
    S(cv, pipe, '#c8ccd4', bv=0.02, gl=0.9, sh=0.4)
    cv.add('#ffffff', line([(vx, vy - 0.002), (x0, 0.90 - 0.09)], mw(0.012, 0.005)) * 0.7)
    cv.over('#6a6e76', lines([((x0 + (vx - x0) * t, 0.84 - (0.84 - vy) * t), (x0 + (vx - x0) * t + 0.004, 0.90 - (0.90 - vy) * t + 0.01)) for t in np.linspace(0.05, 0.9, 8)], mw(0.008, 0.003)) * pipe * 0.7)


@wonder('industrial', 'country', tod='day', ground='#3a6a3a', horizon=0.40, people='pilgrims')
def hz_las_lajas_sanctuary(cv):
    """Las Lajas Sanctuary (Colombia, 1916-49): a grey-and-white Gothic Revival basilica built on a bridge across the
    gorge of the Guaitara River."""
    gl_ = poly([(xl(-0.05), 0.18), (0.18, 0.22), (0.28, 0.60), (0.30, 1.02), (xl(-0.05), 1.02)])
    gr = poly([(xr(-0.05), 0.16), (0.82, 0.22), (0.72, 0.60), (0.70, 1.02), (xr(-0.05), 1.02)])
    for m in (gl_, gr):
        S(cv, m, vgrad('#4a8a4a', '#1a3a22', 0.16, 1.0), bv=0.02, gl=0.1, sh=0.4)
        cv.img = np.clip(cv.img * (1 - 0.3 * m[..., None] * np.clip(noise(cv.rng, 25, 2)[..., None] - 0.35, 0, 1)), 0, 1)
    cv.over('#5a8aa8', poly([(0.40, 1.02), (0.60, 1.02), (0.58, 0.90), (0.44, 0.90)]))
    haze(cv, '#e8eef2', 0.78, 0.98, 0.6)
    # the bridge: arches springing from both cliffs
    br = sub(rect(0.22, 0.66, 0.78, 0.92), union(union(rect(0.30, 0.78, 0.48, 0.93), ell(0.39, 0.78, 0.09, 0.06)), union(rect(0.52, 0.78, 0.70, 0.93), ell(0.61, 0.78, 0.09, 0.06))))
    S(cv, br, vgrad('#b8b8b0', '#6a6a66', 0.66, 0.92), bv=0.008, gl=0.2, sh=0.4)
    stone_courses(cv, br, '#a8a8a0', 0.22, 0.78, 0.66, 0.92, dy=0.03, dx=0.05, a=0.3)
    # the church: grey and white bands, a tall central spire, two side spires
    def banded(m, y0, y1):
        S(cv, m, '#c8c8c4', bv=0.008, gl=0.25, sh=0.4)
        cv.over('#f4f4f0', lines([((0.0, y), (1.0, y)) for y in np.arange(y0, y1, 0.04)], mw(0.016, 0.007)) * m * 0.9)
    nave = rect(0.34, 0.42, 0.66, 0.66)
    banded(nave, 0.43, 0.66)
    for x, top, w in ((0.36, 0.26, 0.05), (0.64, 0.26, 0.05), (0.5, 0.10, 0.07)):
        tw = rect(x - w, top + 0.10, x + w, 0.66)
        banded(tw, top + 0.12, 0.66)
        S(cv, poly([(x - w - 0.006, top + 0.10), (x, top - (0.06 if x != 0.5 else 0.08)), (x + w + 0.006, top + 0.10)]), '#9a9a98', bv=0.006, gl=0.3, sh=0.3)
        D(cv, union(rect(x - 0.012, top + 0.15, x + 0.012, top + 0.22), ell(x, top + 0.15, 0.012)), '#2a2a3a', depth=-1)
    D(cv, union(rect(0.46, 0.56, 0.54, 0.66), ell(0.5, 0.56, 0.04)), '#2a2a30', depth=-1)
    S(cv, ell(0.5, 0.48, 0.035), '#6a7aa8', bv=0.006, gl=0.6, sh=0)
    if not ICON:                                                              # the waterfall on the cliff behind
        cv.over('#f4f8fc', blur(poly([(0.90, 0.24), (0.93, 0.24), (0.96, 0.80), (0.89, 0.80)]), 0.008) * 0.8)
        haze(cv, '#f4f8fc', 0.76, 0.86, 0.3)


# ===================================================================================== Atomic (3 + NW)
@wonder('atomic', 'city', tod='day', ground='#d8d2c4', horizon=0.72, people='crowd')
def hz_brasilia_cathedral(cv):
    """The Cathedral of Brasilia (Oscar Niemeyer, 1958-70): sixteen curved concrete columns rising from a circle
    like raised hands, glass between them; bronze evangelists before it, a reflecting pool around."""
    cx, base = 0.5, 0.80
    yw, ytop = 0.52, 0.16
    rb, rw, rt = 0.34, 0.11, 0.24
    def rib_pts(th):
        pts = []
        for t in np.linspace(0, 1, 18):
            y = base + (ytop - base) * t
            r = rb + (rw - rb) * (t / 0.62) ** 0.7 if t < 0.62 else rw + (rt - rw) * ((t - 0.62) / 0.38) ** 1.2
            pts.append((cx + r * math.cos(th), y + r * 0.22 * math.sin(th)))
        return pts
    ths = [math.radians(11.25 + 22.5 * i) for i in range(16)]
    back = [th for th in ths if math.sin(th) < 0]
    front = [th for th in ths if math.sin(th) >= 0]
    for th in back:
        S(cv, taper(rib_pts(th), mw(0.03, 0.016), mw(0.016, 0.008)), '#c8ccd0', bv=0.006, gl=0.2, sh=0.1, ol=0.3)
    # the glass between the ribs (seen through the front)
    glass = poly([p for p in rib_pts(ths[0])] + [p for p in rib_pts(math.radians(168.75))][::-1])
    cv.over(vgrad('#4a9ac8', '#3a8a8a', ytop, base), glass * 0.65)
    cv.add('#c8f0ff', glass * band(ytop, ytop + 0.18) * 0.25)
    for th in front:
        S(cv, taper(rib_pts(th), mw(0.05, 0.03), mw(0.022, 0.012)), vgrad('#ffffff', '#c8ccd2', ytop, base), bv=0.012, gl=0.5, sh=0.3)
    S(cv, ell(cx, base, rb + 0.03, 0.05) * band(base - 0.005, 9), '#e8e8e4', bv=0.006, sh=0.2)
    cv.over(vgrad('#4a8ac8', '#2a5a9a', base, 1.0), band(base + 0.03, 1.02) * rect(xl(-0.05), 0, xr(-0.05), 1) * 0.85)
    cv.add('#ffffff', ell(cx, base + 0.10, 0.30, 0.03, soft=3) * 0.3)
    for x in (0.18, 0.28, 0.72, 0.82):                                       # the bronze evangelists
        S(cv, union(ell(x, base - 0.12, 0.012, 0.016), rect(x - 0.016, base - 0.11, x + 0.016, base + 0.03)), '#6a5a3a', bv=0.006, gl=0.5, sh=0.3)
    if not ICON:
        S(cv, rect(1.10, 0.30, 1.14, 0.84), '#f4f4f2', bv=0.008, gl=0.3, sh=0.3)
        S(cv, rect(1.06, 0.28, 1.18, 0.30), '#f4f4f2', bv=0.004, sh=0.2)
        for y in (0.42, 0.54, 0.66):
            bell(cv, 1.12, y, 0.08)


@wonder('atomic', 'mountain', tod='day', horizon=0.52, people='workers')
def hz_snowy_mountains_scheme(cv):
    """The Snowy Mountains Scheme (1949-74): 16 dams, 7 power stations and 225 km of tunnels in the Australian Alps,
    built by some 100,000 workers from more than 30 countries."""
    cv.over(vgrad('#5a9ad0', '#2a6aa0', 0.42, 0.50), band(0.40, 0.48) * 0.9)          # the lake behind the crest
    for (pts, q) in (([(xl(-0.05), 0.285), (-0.10, 0.300), (0.04, 0.345), (0.13, 0.385), (0.205, 0.455), (0.245, 0.56), (0.262, 1.03)], 3), ([(xr(-0.05), 0.290), (1.10, 0.305), (0.97, 0.340), (0.88, 0.375), (0.800, 0.450), (0.757, 0.56), (0.738, 1.03)], 4)):
        pts = [p for p in pts if xl(-0.05) - 1e-6 <= p[0] <= xr(-0.05) + 1e-6]
        m = poly(KS.crest(pts, q, rough=0.10) + [(pts[0][0], 1.03)])
        cv.mul(blur(m, 0.02), 0.25)
        KS.woods(cv, m, '#5f7f56', mw(0.034, 0.017), q, grow=2.4, y0=0.32, other='#8a9a72', share=0.35)
        KS.rock_face(cv, m, q + 11, a=0.75, ribs=1.1)
        sn = m * np.clip((0.405 - YN) / 0.05 + 0.55 * KS.samp(KS.tile(1.2, 66), XN * 1.7, YN * 1.7), 0, 1)
        cv.over('#f2f7fd', sn * 0.80)                                                # the last snow among the snow gums
        ab = poly(KS.crest([(q == 3 and 0.150 or 0.850, 0.470), (q == 3 and 0.245 or 0.755, 0.452), (q == 3 and 0.290 or 0.710, 1.03)], q + 5, rough=0.10) + [(q == 3 and 0.130 or 0.870, 1.03), (q == 3 and 0.100 or 0.900, 0.78)])
        KS.rock_wall(cv, blur(ab, 0.004), '#8f887c', q, size=mw(0.10, 0.060), tall=1.2, turf='#7f9468')      # bare rock where the dam is keyed in
    # the arch dam, curving away upstream
    top = [(x, 0.46 - 0.10 * math.sin(math.pi * (x - 0.22) / 0.56)) for x in np.linspace(0.22, 0.78, 20)]
    bot = [(x, 0.96 + 0.03 * math.sin(math.pi * (x - 0.26) / 0.48)) for x in np.linspace(0.74, 0.26, 20)]
    dm = poly(top + bot)
    S(cv, dm, hgrad('#e8e6e0', '#8a8a86', 0.22, 0.78), bv=0.012, gl=0.2, sh=0.4)
    cv.over('#6a6a66', lines([((0.24, y), (0.76, y + 0.02)) for y in np.arange(0.52, 0.96, 0.06)], mw(0.006, 0.0025)) * dm * 0.35)
    S(cv, poly(top + [(x, y + 0.025) for x, y in top[::-1]]), '#d8d6d0', bv=0.004, gl=0.3, sh=0.2)
    for u in np.linspace(0.30, 0.70, 6):                                             # construction joints, damp streaks below them
        jx = [(u + (u - 0.5) * 0.10 * (1 - t), 0.46 - 0.10 * math.sin(math.pi * (u - 0.22) / 0.56) + 0.03 + (0.50 + 0.05 * math.sin(math.pi * u)) * t) for t in np.linspace(0, 1, 8)]
        cv.over('#5c5a54', line(jx, mw(0.005, 0.0022)) * dm * 0.45)
        cv.over('#4c4a44', blur(line(jx, 0.018), 0.008) * dm * 0.18)
    n_ = KS.samp(KS.tile(1.3, 66, sx=2.6, sy=0.5), XN * 2.6, YN * 0.42)                # water over the spillway: three gates, tearing into foam
    for i, gx in enumerate((0.452, 0.500, 0.548)):
        gt = 0.46 - 0.10 * math.sin(math.pi * (gx - 0.22) / 0.56)
        D(cv, rect(gx - 0.018, gt + 0.004, gx + 0.018, gt + 0.034), '#2c3a44', depth=-1)
        fl = KP.tube([(gx, gt + 0.022), (gx + (gx - 0.5) * 0.12, 0.62), (gx + (gx - 0.5) * 0.24, 0.80), (gx + (gx - 0.5) * 0.36, 0.99)], [0.030, 0.038, 0.050, 0.066])
        cv.over(vgrad('#cfe6f4', '#ffffff', 0.42, 0.90), fl * np.clip(0.80 + 0.30 * n_, 0, 1))
        cv.over('#7fa8c6', fl * np.clip(-n_ * 0.55 - 0.05, 0, 0.65))
    pool = band(0.955, 1.03) * rect(0.255, 0.90, 0.745, 1.05)
    cv.over(vgrad('#bfdcea', '#5a8ea8', 0.955, 1.02), pool)
    for px_, r_ in ((0.40, 0.050), (0.46, 0.062), (0.54, 0.062), (0.60, 0.050)):
        K.puff(cv, px_, 0.985, r_, 4, col='#f6fafd', drift=(0.0, -0.016), a=0.75)
    for x, s in ((0.08, 0.30), (0.18, 0.22), (0.90, 0.28), (0.84, 0.20)) if ICON else ((0.08, 0.30), (0.18, 0.22), (0.90, 0.28), (-0.16, 0.34), (1.14, 0.32)):
        gum_tree(cv, x, 0.98 if s > 0.25 else 0.86, s)
    if not ICON:
        for x in (-0.20, 1.20, 1.04):
            pylon(cv, x, 0.34 if x != 1.04 else 0.40, 0.16)
        thin(cv, lines([((-0.24, 0.20), (-0.20, 0.19)), ((1.04, 0.25), (1.20, 0.19))], 0.002), '#4a4a4a', sh=0)
        D(cv, union(rect(1.00, 0.84, 1.08, 0.94), ell(1.04, 0.84, 0.04)), '#141414', depth=-1)


@wonder('atomic', 'snow', tod='night', horizon=0.56, people='none')
def hz_vostok_station(cv):
    """Vostok Station (founded 1957): the coldest place measured on Earth (-89.2 C, 1983); its ice cores (1998) read
    420,000 years of climate; Lake Vostok lies beneath."""
    cv.over(vgrad('#0a1440', '#2a4a8a', 0.0, 0.56), band(-1, 0.56))
    K.stars(cv, 30, region=lambda x, y: y < 0.4)
    cv.over(vgrad('#c8d8ec', '#8aa0c0', 0.56, 1.0), band(0.56, 1.02))
    rng = cv.rng
    for _ in range(20 if ICON else 50):
        glowdot(cv, (0.04 + 0.92 * rng.random()) if ICON else randx(rng), 0.1 + 0.8 * rng.random(), 0.003, '#e8f4ff', 0.6)
    hs = ((0.20, 0.10, '#e8e8ec'), (0.40, 0.12, '#e8642a'), (0.62, 0.10, '#d8dce2'), (0.80, 0.08, '#e8e8ec')) if ICON else \
         ((-0.15, 0.10, '#e8e8ec'), (0.10, 0.12, '#d8dce2'), (0.40, 0.12, '#e8642a'), (0.70, 0.10, '#d8dce2'), (1.05, 0.12, '#e8e8ec'))
    if not ICON:                                                                                  # the southern lights over the station
        t_ = noise(cv.rng, 2.2, 3)
        yb = 0.30 + 0.10 * np.sin(XN * 4.2 + 1.2) + 0.10 * (t_ - 0.5)
        cur = np.clip(1 - np.abs(YN - yb) / 0.02, 0, 1) * 0.5 + np.exp(-np.clip(yb - YN, 0, 2) / 0.11) * (YN < yb)
        cv.add('#3affa0', blur(cur.astype(np.float32), 0.004) * (0.35 + 0.65 * noise(cv.rng, 14, 2)) * band(-1, 0.50) * 0.34)
        cv.add('#a060ff', np.exp(-np.abs(yb - 0.17 - YN) / 0.07).astype(np.float32) * band(-1, 0.50) * 0.12)
    for x, w, c in hs:
        for q_ in (-0.36, 0.36):                                                                   # huts on stilts, lit windows, snow on the roof
            thin(cv, line([(x + q_ * w, 0.56), (x + q_ * w, 0.590)], mw(0.010, 0.005)), '#3a3e48', sh=0)
        S(cv, rrect(x - w / 2, 0.490, x + w / 2, 0.572, 0.008), vgrad(lighten(c, 0.06), darken(c, 0.30), 0.49, 0.572), bv=0.006, gl=0.3, sh=0.3)
        S(cv, KP.curve_m([(x - w * 0.53, 0.497), (x - w * 0.46, 0.480), (x + w * 0.10, 0.474), (x + w * 0.48, 0.482), (x + w * 0.53, 0.497)], 4), '#f4f8fc', bv=0.005, gl=0.2, sh=0.05, ol=0.3)
        win = rects([(x + w * (j * 0.24 - 0.36), 0.514, x + w * (j * 0.24 - 0.22), 0.540) for j in range(3)])
        cv.glow(win, '#ffc860', 0.012, 0.8)
        D(cv, win, '#ffe4a0')
        D(cv, rect(x + w * 0.34, 0.512, x + w * 0.44, 0.570), darken(c, 0.55), depth=-1)
    if not ICON:                                                                                   # the drilling mast beside the main hut
        dm = lines([((0.555, 0.575), (0.585, 0.20)), ((0.645, 0.575), (0.615, 0.20))] + [((0.555 + 0.030 * (0.575 - y) / 0.375, y), (0.645 - 0.030 * (0.575 - y + 0.05) / 0.375, y - 0.05)) for y in np.arange(0.575, 0.24, -0.05)]
                   + [((0.645 - 0.030 * (0.575 - y) / 0.375, y), (0.555 + 0.030 * (0.575 - y + 0.05) / 0.375, y - 0.05)) for y in np.arange(0.575, 0.24, -0.05)], 0.0045)
        thin(cv, dm, '#c04a30', sh=0.1)
        glowdot(cv, 0.60, 0.195, 0.006, '#ff5040', 0.9)
    for x in (0.30, 0.54, 0.90) if ICON else (0.30, 0.54, 0.90, -0.05, 1.18):
        thin(cv, line([(x, 0.57), (x, 0.36)], mw(0.008, 0.003)), '#c8ccd2', sh=0)
        glowdot(cv, x, 0.36, 0.006, '#ff5040', 0.8)
    # the ice core: a long glassy cylinder with faint annual bands, held up in fur mittens
    cx, cy, L, r, ang = (0.50, 0.70, 0.92, 0.085, 16) if ICON else (0.50, 0.70, 0.80, 0.07, 16)
    red = ('#c8402c', '#7a2014')
    for g, t in ((-1, -0.25), (1, 0.23)):                               # parka sleeves from below, mittens whose fingers reach round behind the core
        lo = lambda a, b: tp([(t * L + a, b)], cx, cy, 1, ang)[0]
        wx, wy = lo(0.0, r + 0.085)
        slv = KP.tube([(wx + g * 0.035, 1.12), (wx + g * 0.012, 0.5 * (wy + 1.10)), (wx, wy + 0.012)], [0.215, 0.190, 0.150])
        S(cv, slv, hgrad('#4058a0', '#1a2448', wx - 0.10, wx + 0.10), bv=0.035, gl=0.25, sh=0.4)
        KP.folds(cv, slv, [[(wx - 0.09, wy + 0.10), (wx, wy + 0.125), (wx + 0.09, wy + 0.095)], [(wx - 0.09, wy + 0.17), (wx + 0.01, wy + 0.20), (wx + 0.10, wy + 0.165)]], 0.030, 0.45)
        S(cv, KP.curve_m([lo(-0.052, r + 0.075), lo(-0.074, r + 0.012), lo(-0.078, -r * 0.4), lo(-0.066, -r - 0.034), lo(-0.030, -r - 0.054), lo(0.028, -r - 0.054), lo(0.066, -r - 0.032), lo(0.078, -r * 0.4),
                          lo(0.074, r + 0.012), lo(0.052, r + 0.075)], 6), vgrad(red[0], red[1], wy - 0.26, wy), bv=0.030, gl=0.3, sh=0.4)
    core = poly(tp([(-L / 2, -r), (L / 2, -r), (L / 2, r), (-L / 2, r)], cx, cy, 1, ang))
    core = union(core, rot(ell(cx + L / 2 * math.cos(math.radians(ang)), cy - L / 2 * math.sin(math.radians(ang)), r * 0.35, r), ang, cx + L / 2 * math.cos(math.radians(ang)), cy - L / 2 * math.sin(math.radians(ang))))
    S(cv, core, vgrad('#f4fbff', '#7aaad0', cy - 0.2, cy + 0.15), bv=r * 0.6, gl=0.9, sh=0.45, ol=0.5)
    cv.over('#5a80a8', rot(lines([((cx + t * L, cy - r), (cx + t * L + 0.006, cy + r)) for t in np.linspace(-0.45, 0.45, 15)], mw(0.008, 0.003)), ang, cx, cy) * core * 0.45)
    cv.add('#ffffff', rot(rect(cx - L * 0.45, cy - r * 0.55, cx + L * 0.45, cy - r * 0.3), ang, cx, cy) * 0.6)
    fr = np.random.default_rng(11)
    for g, t in ((-1, -0.25), (1, 0.23)):                               # the heel of each mitten under the core, the thumb over it, the fur cuff
        lo = lambda a, b: tp([(t * L + a, b)], cx, cy, 1, ang)[0]
        heel = KP.curve_m([lo(-0.052, r + 0.080), lo(-0.077, r + 0.020), lo(-0.074, r - 0.026), lo(-0.030, r - 0.040), lo(0.030, r - 0.040), lo(0.074, r - 0.026), lo(0.077, r + 0.020), lo(0.052, r + 0.080)], 6)
        thumb = KP.tube([lo(g * 0.052, r + 0.030), lo(g * 0.050, r * 0.35), lo(g * 0.020, -r * 0.42)], [0.066, 0.060, 0.046])
        S(cv, heel, red[0], bv=0.022, gl=0.25, sh=0.30)
        S(cv, thumb, lighten(red[0], 0.06), bv=0.018, gl=0.3, sh=0.40)
        KP.folds(cv, heel, [[lo(-0.045, r + 0.010), lo(-0.010, r + 0.026), lo(0.040, r + 0.012)], [lo(-0.030, r + 0.046), lo(0.0, r + 0.056), lo(0.036, r + 0.044)]], 0.014, 0.45)
        wx, wy = lo(0.0, r + 0.095)
        fur = union(*[ell(wx + 0.092 * a + 0.010 * fr.normal(), wy + 0.016 * a * a + 0.014 * fr.normal(), 0.024 + 0.008 * fr.random(), 0.021 + 0.007 * fr.random()) for a in np.linspace(-1, 1, 13)])
        S(cv, fur, vgrad('#fbf6ea', '#c8bca4', wy - 0.03, wy + 0.04), bv=0.014, gl=0.15, sh=0.3)
        cv.mul(lines([((wx + 0.10 * a, wy - 0.024), (wx + 0.10 * a + 0.010 * fr.normal(), wy + 0.034)) for a in np.linspace(-0.95, 0.95, 17)], mw(0.006, 0.003)) * fur, 0.30)


@wonder('atomic', 'desert', national=True, tod='day', ground='#b8582a', horizon=0.68, people='none')
def hz_aerial_medical_service(cv):
    """The Aerial Medical Service (John Flynn; first flight from Cloncurry, 1928, in the DH.50 'Victory'), with
    Alfred Traeger's pedal radio linking the outback homesteads."""
    def biplane(cx, cy, s, d=1):
        S(cv, poly([(cx - d * s * 0.20, cy - s * 0.17), (cx + d * s * 0.26, cy - s * 0.17), (cx + d * s * 0.22, cy - s * 0.13), (cx - d * s * 0.22, cy - s * 0.13)]), '#c8ccd4', bv=0.008, gl=0.6, sh=0.3)
        thin(cv, lines([((cx + d * s * k, cy - s * 0.15), (cx + d * s * k, cy + s * 0.05)) for k in (-0.12, 0.16)], mw(0.008, 0.003)), '#4a4e56', sh=0)
        fus = poly([(cx + d * s * 0.42, cy - s * 0.05), (cx + d * s * 0.30, cy - s * 0.08), (cx - d * s * 0.42, cy - s * 0.02), (cx - d * s * 0.44, cy + s * 0.01), (cx + d * s * 0.30, cy + s * 0.06), (cx + d * s * 0.42, cy + s * 0.04)])
        S(cv, fus, vgrad('#f4f6f8', '#9aa0a8', cy - s * 0.08, cy + s * 0.06), bv=0.012, gl=0.7, sh=0.35)
        D(cv, poly([(cx + d * s * 0.24, cy - s * 0.02), (cx - d * s * 0.40, cy + s * 0.0), (cx - d * s * 0.40, cy + s * 0.015), (cx + d * s * 0.24, cy + s * 0.02)]) * fus, '#c8302a')
        D(cv, rect(min(cx + d * s * 0.04, cx + d * s * 0.14), cy - s * 0.07, max(cx + d * s * 0.04, cx + d * s * 0.14), cy - s * 0.03), '#2a3a4a')
        S(cv, poly([(cx - d * s * 0.36, cy - s * 0.03), (cx - d * s * 0.46, cy - s * 0.16), (cx - d * s * 0.40, cy - s * 0.16), (cx - d * s * 0.30, cy - s * 0.03)]), '#c8ccd4', bv=0.006, gl=0.5, sh=0.2)
        S(cv, poly([(cx - d * s * 0.18, cy + s * 0.05), (cx + d * s * 0.28, cy + s * 0.05), (cx + d * s * 0.24, cy + s * 0.08), (cx - d * s * 0.20, cy + s * 0.08)]), '#aab0b8', bv=0.006, gl=0.5, sh=0.2)
        thin(cv, lines([((cx + d * s * 0.16, cy + s * 0.06), (cx + d * s * 0.12, cy + s * 0.16)), ((cx + d * s * 0.20, cy + s * 0.06), (cx + d * s * 0.12, cy + s * 0.16))], mw(0.008, 0.003)), '#4a4e56', sh=0)
        wheel(cv, cx + d * s * 0.12, cy + s * 0.17, s * 0.035, col='#1a1a1a', spokes=0)
        D(cv, ell(cx + d * s * 0.44, cy - s * 0.005, s * 0.012, s * 0.13), '#3a3a3a')
        cv.add('#ffffff', ell(cx + d * s * 0.44, cy - s * 0.005, s * 0.01, s * 0.12) * 0.25)
    if ICON:
        biplane(0.50, 0.40, 0.86, d=1)
        return
    S(cv, poly([(-0.30, 0.86), (1.30, 0.80), (1.30, 0.86), (-0.30, 0.94)]), '#c87a4a', bv=0.003, sh=0)      # the airstrip
    house(cv, 1.04, 0.80, 0.30, 0.13, wall='#b8bcc0', roof='hip', roofc='#9aa0a8', courses=None, windows='rows', door=True)
    cv.over('#a8acb0', lines([((x, 0.67), (x, 0.80)) for x in np.arange(0.90, 1.19, 0.015)], 0.002) * rect(0.89, 0.67, 1.19, 0.80) * 0.5)
    S(cv, rect(0.86, 0.66, 1.22, 0.68), '#8a8e94', bv=0.004, sh=0.3)
    biplane(0.38, 0.74, 0.62, d=1)
    person(cv, 0.64, 0.92, 0.22, d=1, pose='walk', coat='#d8ccb0', legs='#5a4a3a', head='topi')
    S(cv, rect(0.66, 0.84, 0.70, 0.87), '#3a2a1a', bv=0.004, sh=0.2)
    for x, s, c in ((0.86, 0.20, '#5a6a8a'), (0.92, 0.16, '#a84a3a'), (0.96, 0.11, '#e8c060')):
        person(cv, x, 0.90, s, d=-1, pose='walk', coat=c, legs='#4a3a2a')
    gum_tree(cv, -0.14, 0.86, 0.34)


# ===================================================================================== Information (5)
@wonder('information', 'country', tod='dusk', ground='#3a5a3a', horizon=0.66, people='crowd', flank='trees')
def hz_rothko_chapel(cv):
    """The Rothko Chapel (Houston, 1971): a windowless brick octagon holding fourteen dark canvases by Mark Rothko;
    Barnett Newman's Broken Obelisk stands in its reflecting pool."""
    cv.over(vgrad('#2a1a3a', '#a86a6a', 0.0, 0.66), band(-1, 0.66) * 0.55)
    # the chapel: three faces of the octagon, plain brick, a raised skylight
    brick = '#a8644a'
    S(cv, rect(0.46, 0.38, 0.76, 0.70), vgrad('#b8704e', '#7a4430', 0.38, 0.70), bv=0.004, gl=0.1, sh=0.4)
    S(cv, poly([(0.34, 0.42), (0.46, 0.38), (0.46, 0.70), (0.34, 0.68)]), vgrad('#8a4a34', '#5a2e20', 0.38, 0.70), bv=0.004, gl=0.1, sh=0.3)
    S(cv, poly([(0.76, 0.38), (0.90, 0.42), (0.90, 0.68), (0.76, 0.70)]), vgrad('#c88060', '#8a5038', 0.38, 0.70), bv=0.004, gl=0.1, sh=0.3)
    cv.over('#5a2a1a', lines([((0.34, y), (0.90, y)) for y in np.arange(0.40, 0.70, 0.018)], mw(0.005, 0.002)) * rect(0.34, 0.38, 0.90, 0.70) * 0.35)
    S(cv, poly([(0.48, 0.38), (0.54, 0.30), (0.68, 0.30), (0.74, 0.38)]), '#8a7a72', bv=0.006, gl=0.3, sh=0.3)
    D(cv, rect(0.56, 0.58, 0.66, 0.70), '#140a18', depth=-1)
    if not ICON:
        cv.over('#3a1a4a', rect(0.575, 0.60, 0.645, 0.70) * 0.9)
    # the reflecting pool and the Broken Obelisk standing in it (cor-ten steel)
    pool = rect(xl(0.02), 0.74, xr(0.02), 0.94)
    S(cv, pool, vgrad('#2a2a3a', '#0e0e16', 0.74, 0.94), bv=0.004, gl=0.5, sh=0.2, ol=0.5)
    cv.add('#a86a6a', pool * band(0.76, 0.80) * 0.25)
    ox = 0.24
    pyr = poly([(ox - 0.12, 0.82), (ox, 0.62), (ox + 0.12, 0.82)])
    obl = poly([(ox, 0.62), (ox - 0.035, 0.52), (ox - 0.045, 0.12), (ox - 0.02, 0.14), (ox + 0.0, 0.10), (ox + 0.025, 0.15), (ox + 0.045, 0.13), (ox + 0.035, 0.52)])
    S(cv, pyr, hgrad('#8a4a2a', '#3a1e12', ox - 0.12, ox + 0.12), bv=0.008, gl=0.2, sh=0.4)
    S(cv, obl, hgrad('#7a3e22', '#2a140c', ox - 0.05, ox + 0.05), bv=0.008, gl=0.2, sh=0.4)
    cv.over(vgrad('#4a2414', '#1a0a06', 0.82, 0.94), poly([(ox - 0.12, 0.82), (ox, 0.94), (ox + 0.12, 0.82)]) * 0.5)


@wonder('information', 'mountain', tod='day', horizon=0.42, people='none')
def hz_potato_park(cv):
    """The Potato Park (Parque de la Papa, Pisac, Peru, 2000): a landscape cared for by Quechua communities that
    keeps some 1,300 varieties of potato alive in their fields. Fields, crops and llamas; no persons."""
    for i, y in enumerate(np.arange(0.44, 1.0, 0.07)):                     # the terraces climbing the slope
        c = ('#6aa040', '#5a9038', '#7aac48', '#4a8030', '#8ab850', '#5a9a3a', '#6a9a3a', '#7aa848')[i % 8]
        S(cv, poly([(xl(-0.05), y + 0.02), (xr(-0.05), y - 0.02), (xr(-0.05), y + 0.07), (xl(-0.05), y + 0.09)]), c, bv=0.006, gl=0.1, sh=0.25, ol=0.35)
        cv.over('#8a7a5a', line([(xl(-0.05), y + 0.02), (xr(-0.05), y - 0.02)], mw(0.008, 0.003)) * 0.8)
    rng = cv.rng
    if not ICON:
        house(cv, 1.10, 0.62, 0.16, 0.10, wall='#9a8a70', roof='gable', roofc='#c8a860', courses='stone', windows='none', door=True)
        for x, c in ((-0.16, '#f2ece0'), (-0.05, '#6a4a2a'), (1.00, '#e8dcc8')):
            llama(cv, x, 0.86, 0.20, d=1 if x < 0 else -1, col=c, patch='#8a6a4a' if c == '#f2ece0' else None)
        for x in (0.12, 0.88):                                              # harvest laid on woven cloths
            m = poly([(x - 0.12, 0.92), (x + 0.12, 0.90), (x + 0.14, 0.98), (x - 0.14, 1.0)])
            S(cv, m, '#c83a2a', bv=0.004, sh=0.2)
            cv.over('#f0c040', lines([((x - 0.14, y), (x + 0.14, y - 0.02)) for y in (0.93, 0.96)], 0.006) * m)
            potatoes(cv, x, 0.94, 0.18, 0.04, 9, rng)
    weave_basket(cv, 0.5, 0.92, 0.62 if ICON else 0.46, 0.30 if ICON else 0.24)
    potatoes(cv, 0.5, 0.62 if ICON else 0.67, 0.46 if ICON else 0.36, 0.10, 16 if ICON else 14, rng)


@wonder('information', 'river', tod='day', ground='#3a7a2a', horizon=0.30, people='none')
def hz_itaipu_dam(cv):
    LIT, SHD = '#fff2d2', '#6f86ae'
    s_ = np.array((0.34, 0.68, -0.65))
    s_ /= np.linalg.norm(s_)
    cam = B3Cam((205.0, 232.0, -40.0), yaw=-24.0, f=0.92, cx=0.400, cy=0.285) if not ICON else B3Cam((185.0, 226.0, 60.0), yaw=-27.0, f=0.95, cx=0.52, cy=0.24)
    cr, hz = 196.0, cam.cy
    air = lambda c, D_, k=5200.0: c + (C('#bcd6e6') - c) * (1 - np.exp(-np.maximum(D_, 0) / k))[..., None]
    KS.free_sky(cv, '#1f6cc4', '#cfe4ee', '#ffffff', horizon=hz + 0.01, clouds=0.78, shade='#9ab0cc', glow_=0.06)
    # ------------------------------------------------------------------------------- the lake up to the horizon, its forest shores
    refl = np.clip(b3_tx(XN * 0.5, YN * 3.2, 1.7, 14), -1, 2)

    def lake(X, Y, Z, D_):
        f = np.clip(420 / D_, 0, 1)
        rp = b3_tx(X * 0.012, Z * 0.030, 1.0, 15) * f + 0.6 * b3_tx(X * 0.0011, Z * 0.0040, 1.6, 16)
        c = b3_ramp(np.clip(D_ / 3600.0, 0, 1) + 0.05 * rp, (0, '#14607e'), (0.25, '#2a83a4'), (0.7, '#7ab6cc'), (1.0, '#b6d6e2'))
        return c * (1 + 0.06 * rp)[..., None]
    cam.paint(cv, [(-9, 190, -39), (-9, 190, 9000), (-14000, 190, 9000), (-14000, 190, -39)], lake)
    rn = np.random.default_rng(1984)
    b3_fill(cv, [(XMIN - 0.05, hz + 0.006)] + [(x, hz - 0.004 - 0.006 * float(b3_tx(np.array([[x * 0.8]]), np.array([[0.3]]), 1.4, 17)[0, 0]) - 0.006) for x in np.arange(XMIN - 0.05, XMAX + 0.06, 0.012)] + [(XMAX + 0.05, hz + 0.006)], '#7fa6b0')
    for (x0, x1, z, th, k) in ((-3200, -1500, 3000, 95, 0.75), (-1250, -300, 1900, 60, 0.55), (-2300, -1300, 1500, 55, 0.45), (-700, -330, 1150, 34, 0.25)):
        xs = np.linspace(x0, x1, 40)
        tp = [cam.p((x, 190 + 26 * (0.65 + 0.35 * math.sin(0.021 * x + z)) * math.sin(math.pi * (i + 0.5) / 40) ** 0.35, z + th)) for i, x in enumerate(xs)]
        bt = [cam.p((x, 190, z - th * math.sin(math.pi * (i + 0.5) / 40))) for i, x in enumerate(xs)]
        yy = [p[1] for p in tp + bt]
        b3_fill(cv, tp + bt[::-1], lambda X, Y: b3_lerp(b3_ramp((Y - min(yy)) / max(max(yy) - min(yy), 1e-4) + 0.22 * b3_tx(X * 3.2, Y * 6, 0.9, 18), (0, '#8fba5a'), (0.45, '#4a8a44'), (1, '#1f5030')), C('#a9cbd6'), np.full(X.shape, k, np.float32)))
        b3_ln(cv, bt, 0.0022, '#e6dcc0', 0.6)

    # ------------------------------------------------------------------------------- the land beyond the dam, the river
    cam.paint(cv, [(-9, 195, 560), (-9, 195, 60000), (6000, 60, 60000), (520, 60, 560)], lambda X, Y, Z, D_: air(b3_forest(X, Z, D_) * b3_lit('#ffffff', 0.70, LIT, SHD), D_, 4200))
    cam.paint(cv, [(520, 60, 500), (900, 60, 60000), (60000, 60, 60000), (60000, 60, 500)], lambda X, Y, Z, D_: air(b3_forest(X, Z, D_, seed=3) * b3_lit('#ffffff', 0.72, LIT, SHD), D_, 4200))

    def river(X, Y, Z, D_):
        f = np.clip(520 / D_, 0, 1)
        f = f * b3_sm(1500, 500, D_)
        st = b3_tx(X * 0.0050 + 0.0010 * Z, Z * 0.0012, 1.2, 24) * (0.25 + 0.75 * f)
        rp = b3_tx(X * 0.022, Z * 0.012, 0.9, 25) * f
        c = b3_ramp(0.42 + 0.14 * st + 0.13 * rp, (0, '#0f4a4a'), (0.5, '#2f8274'), (1.0, '#9fd4bc'))
        u = (Z % 34.0) / 34.0 - 0.5
        bo = np.exp(-((X - 178) / 26.0) ** 2) * (0.55 + 0.45 * np.cos(u * 6.28)) + 1.5 * np.exp(-((X - 350) / 95.0) ** 2 - ((Z - 500) / 130.0) ** 2)
        fo = b3_sm(0.35, 1.0, bo + 0.34 * st + 0.22 * rp)
        return air(c + (C('#f4fbf6') - c) * (0.85 * fo)[..., None], D_, 5200)
    cam.paint(cv, [(160, 2, -30), (160, 2, 660), (470, 2, 660), (470, 2, -30)], river)
    b3_valley(cv, cam, river, air, s_, LIT, SHD)

    # ------------------------------------------------------------------------------- the spillway: three chutes of white water, a ski jump, the arc in the air
    za, zb = 432.0, 552.0
    prof = [(6, 184), (30, 168), (70, 140), (110, 118), (150, 103), (178, 97), (196, 99), (208, 104)]
    pX, pY = np.array([p[0] for p in prof], float), np.array([p[1] for p in prof], float)
    cam.paint(cv, [(x, y, zb + 5) for x, y in prof] + [(208, 2, zb + 5), (6, 2, zb + 5)], b3_lit('#d8d0be', 0.3, LIT, SHD).reshape(3))
    for i in range(len(prof) - 1):
        (xa, ya), (xb, yb) = prof[i], prof[i + 1]

        def flow(X, Y, Z, D_, i=i):
            u = (Z - za) / (zb - za) * 3
            v = b3_tx(X * 0.0026, Z * 0.045, 1.0, 28) + 0.7 * b3_tx(X * 0.0070, Z * 0.10, 0.8, 29)
            c = b3_ramp(0.70 + 0.15 * v + 0.0011 * (X - 60), (0, '#5f9aa8'), (0.4, '#a9d0da'), (0.75, '#eef7f8'), (1, '#ffffff'))
            wl = np.minimum(u % 1, 1 - u % 1) * (zb - za) / 3
            return np.where((wl < 2.2)[..., None], C('#cfc6b2') * b3_lit('#ffffff', 0.8, LIT, SHD), c)
        cam.paint(cv, [(xa, ya, za), (xb, yb, za), (xb, yb, zb), (xa, ya, zb)], flow)
    side = lambda X, Y, Z, D_: C('#cdc4b0') * b3_lit('#ffffff', 0.62, LIT, SHD) * (0.93 + 0.07 * b3_tx(X * 0.010, Y * 0.004, 1.3, 30))[..., None] * (1 - 0.20 * (np.abs(((X / 16.0) % 1) - 0.5) > 0.45))[..., None] * (1 - 0.35 * b3_sm(70, 10, Y))[..., None]
    cam.paint(cv, [(x, y + 7, za) for x, y in prof] + [(208, 60, za), (170, 2, za), (6, 2, za)], side)
    cam.paint(cv, [(208, 60, za), (208, 111, za), (208, 111, zb), (208, 60, zb)], b3_lit('#b8b09e', 0.25, LIT, SHD).reshape(3))
    b3_ln(cv, [cam.p((x, y + 7, za)) for x, y in prof], 0.0035, '#fff8e4', 0.8)
    for k in range(15):                                                                                        # piers and gates on its crest
        z = zb - k * (zb - za) / 14
        cam.box(cv, (-2, 16), (172, 205), (z - 1.7, z + 1.7), '#d8cfba', s_, LIT, SHD)
    cam.box(cv, (0, 9), (203, 208), (za - 2, zb + 2), '#e4dcc8', s_, LIT, SHD)

    # ------------------------------------------------------------------------------- the dam: a wall of hollow blocks, the white pipes on it
    P0, P1 = np.array((12.0, 178.0)), np.array((88.0, 56.0))                                                    # its slope, seen from the end
    d2 = (P1 - P0) / np.hypot(*(P1 - P0))
    nf = np.array((-d2[1], d2[0], 0.0))
    nf = nf if nf[0] > 0 else -nf
    d3 = np.array((d2[0], d2[1], 0.0))
    R_, off, stp = 6.0, 8.5, 34.0
    A0 = np.array((P0[0], P0[1], 0.0)) + nf * off
    mv = np.cross(s_, d3)
    mv /= np.linalg.norm(mv)
    Zs = np.arange(-17.0, 418.0, stp)
    conc = C('#d6ccb8')

    def face(X, Y, Z, D_):
        sl = (X - P0[0]) * d2[0] + (Y - P0[1]) * d2[1]
        u = ((Z + 17.0) / stp) % 1
        v = np.abs(u - 0.5) * stp                                                                              # distance from the middle between two pipes
        st = b3_tx(Z * 0.020, sl * 0.0030, 1.3, 31)
        c = conc * (0.92 + 0.07 * st + 0.04 * b3_tx(Z * 0.05, sl * 0.05, 1.2, 32))[..., None]
        c = c * (1 - 0.10 * ((sl / 7.5) % 1 < 0.06) - 0.20 * np.clip(0.5 - sl / 60, 0, 0.5) * (1 + st))[..., None]
        rib = b3_sm(4.6, 4.0, v)                                                                               # the deep joint between two hollow blocks
        c = c * (1 - 0.42 * rib * b3_sm(1.2, 2.4, v) - 0.72 * b3_sm(2.4, 1.2, v))[..., None]
        q = (X - A0[0]) * mv[0] + (Y - A0[1]) * mv[1] + (Z + 17.0) * mv[2]
        per = abs(stp * mv[2])
        q = np.abs((q + per / 2) % per - per / 2)
        sh = b3_sm(R_ + 0.7, R_ - 0.7, q)
        ao = 1 - 0.38 * np.exp(-((u + 0.5) % 1 - 0.5) ** 2 / 0.022)
        return air(c * (b3_lit('#ffffff', 0.86 * (1 - sh), LIT, SHD)) * ao[..., None], D_)
    zn, zf = -39.0, 424.0
    q3 = lambda p, z: (p[0], p[1], z)
    cam.paint(cv, [q3(P0, zn), q3(P0, zf), q3(P1, zf), q3(P1, zn)], face)
    cam.paint(cv, [(12, 178, zn), (12, 178, zf), (12, cr, zf), (12, cr, zn)], lambda X, Y, Z, D_: conc * b3_lit('#ffffff', 0.40, LIT, SHD) * (0.92 + 0.08 * b3_tx(Z * 0.02, Y * 0.01, 1.3, 33))[..., None] * (1 - 0.35 * (np.abs((Z / 8.5) % 1 - 0.5) > 0.46))[..., None])

    def road(X, Y, Z, D_):
        c = C('#9a9690') * (0.95 + 0.05 * b3_tx(X * 0.1, Z * 0.02, 1.2, 34))[..., None]
        c = np.where(((np.abs(X - 1.5) < 0.35) & ((Z / 9.0) % 1 < 0.55))[..., None], C('#f6ecc0'), c)
        c = np.where((np.abs(X - 1.5) > 6.5)[..., None], C('#ddd4c2'), c)
        return air(c * b3_lit('#ffffff', 0.90, LIT, SHD), D_)
    cam.paint(cv, [(-9, cr, zn), (-9, cr, zf + 160), (12, cr, zf + 160), (12, cr, zn)], road)
    b3_ln(cv, [cam.p((12, cr + 1, z)) for z in np.linspace(zn + 2, zf + 160, 40)], [1.6 * cam.s((12, cr, z)) for z in np.linspace(zn + 2, zf + 160, 40)], '#f2ead8')
    b3_ln(cv, [cam.p((-9, cr + 1, z)) for z in np.linspace(zn + 2, zf + 160, 40)], [1.3 * cam.s((-9, cr, z)) for z in np.linspace(zn + 2, zf + 160, 40)], '#cfc8ba')

    # ------------------------------------------------------------------------------- the power house at its foot
    def deck(X, Y, Z, D_):
        tn, jt = b3_blocks(Z, X, 17.0, 9.0, 3, 0.45, 0.0)
        c = C('#cbbfa6') * (0.90 + 0.10 * tn + 0.05 * b3_tx(X * 0.02, Z * 0.02, 1.4, 35))[..., None] * (1 - 0.22 * jt)[..., None]
        sk = (np.abs(X - 113) < 3.2) & (np.abs((Z / 17.0) % 1 - 0.5) < 0.36)
        c = np.where(sk[..., None], b3_ramp(((Z / 17.0) % 1), (0, '#5f8fb4'), (0.6, '#a9d2e4'), (1, '#4f7ea6')), c)
        sh = b3_sm(101.0, 99.5, X)
        return air(c * b3_lit('#ffffff', 0.90 * (1 - 0.8 * sh), LIT, SHD), D_)

    def low(X, Y, Z, D_):
        c = C('#8f8a84') * (0.94 + 0.06 * b3_tx(X * 0.05, Z * 0.02, 1.3, 36))[..., None]
        c = np.where(((np.abs(X - 146) < 0.40) & ((Z / 10.0) % 1 < 0.5))[..., None], C('#fff6d8'), c)
        c = np.where((np.abs(X - 146) > 7.6)[..., None], C('#d6ccb6'), c)
        c = np.where((np.abs(np.abs(X - 146) - 7.2) < 0.35)[..., None], C('#f4c84a'), c)
        return air(c * b3_lit('#ffffff', 0.90 * (1 - 0.75 * b3_sm(134.5, 133.0, X)), LIT, SHD), D_)

    def wall(X, Y, Z, D_):
        u = (Z / 17.0) % 1
        c = C('#d8ceba') * (0.94 + 0.05 * b3_tx(Z * 0.02, Y * 0.02, 1.3, 37))[..., None]
        gl = (np.abs(u - 0.5) < 0.40) & (np.abs(Y - 33) < 6.5)
        c = np.where(gl[..., None], b3_ramp((Y - 26) / 13 + 0.15 * np.sin(Z * 0.7), (0, '#23506e'), (0.6, '#5f9cbc'), (1, '#c8e4ea')) * (1 - 0.35 * (np.abs((u * 6) % 1 - 0.5) > 0.42))[..., None], c)
        ga = (np.abs(u - 0.5) < 0.30) & (Y < 19) & (Y > 3)
        c = np.where(ga[..., None], C('#37505a'), c)
        return air(c * b3_lit('#ffffff', 0.36, LIT, SHD) * (1.05 - 0.35 * b3_sm(12, 0, Y))[..., None], D_)
    zn2, zf2 = -36.0, 428.0
    cam.paint(cv, [(160, 2, zn2), (160, 2, zf2), (160, 44, zf2), (160, 44, zn2)], wall)
    cam.paint(cv, [(128, 44, zn2), (128, 44, zf2), (160, 44, zf2), (160, 44, zn2)], low)
    cam.paint(cv, [(128, 44, zn2), (128, 44, zf2), (128, 62, zf2), (128, 62, zn2)], lambda X, Y, Z, D_: air(np.where((((Z / 8.5) % 1 > 0.22) & (np.abs(Y - 53) < 5))[..., None], b3_ramp((Y - 47) / 11, (0, '#2c5670'), (1, '#8fc0d2')), C('#e2d8c4')) * b3_lit('#ffffff', 0.36, LIT, SHD), D_))
    cam.paint(cv, [(84, 62, zn2), (84, 62, zf2), (128, 62, zf2), (128, 62, zn2)], deck)
    for x, y in ((128, 63), (160, 45)):
        b3_ln(cv, [cam.p((x, y, z)) for z in np.linspace(zn2 + 2, zf2, 40)], [1.5 * cam.s((x, y, z)) for z in np.linspace(zn2 + 2, zf2, 40)], '#fbf3e0')

    # ------------------------------------------------------------------------------- the pipes, from the far end to us
    def steel(s, n, D_):
        l = np.clip(n[0] * s_[0] + n[1] * s_[1] + n[2] * s_[2], 0, 1)
        o = np.clip(0.5 + 0.5 * (n[0] * nf[0] + n[1] * nf[1]), 0, 1)
        c = C('#fbfaf6') * (C(SHD) * (0.34 + 0.50 * o)[..., None] + C(LIT) * (0.66 * l ** 0.9)[..., None] + C('#e8c89a') * (0.24 * (1 - o))[..., None])
        j = np.abs((s / 11.8) % 1 - 0.5) * 11.8
        c = c * (1 - 0.22 * b3_sm(0.75, 0.35, j))[..., None] + (0.10 * l * b3_sm(0.6, 0.2, np.abs(j - 1.1)))[..., None]
        v = [cam.e[k] for k in range(3)]
        hv = s_ - cam.w
        hv = hv / np.linalg.norm(hv)
        sp = np.clip(n[0] * hv[0] + n[1] * hv[1] + n[2] * hv[2], 0, 1) ** 30
        return air(np.clip(c, 0, 1) + (0.16 * sp)[..., None], D_)
    Lp = float(np.hypot(*(P1 - P0)))
    for z in Zs[::-1]:
        a, b = np.array((P0[0], P0[1], z)) + nf * off - d3 * 6, np.array((P0[0], P0[1], z)) + nf * off + d3 * (Lp - 2)
        for t in (0.26, 0.50, 0.74):                                                                           # saddles
            c = np.array((P0[0], P0[1], z)) + d3 * (Lp * t)
            cam.box(cv, (c[0] - 1, c[0] + 7), (c[1] - 5, c[1] + 4), (z - 6.8, z + 6.8), '#bfb5a2', s_, LIT, SHD)
        cam.box(cv, (12, 26), (172, 192), (z - 8.5, z + 8.5), '#e2d9c6', s_, LIT, SHD)                          # the intake
        b3_tube3(cv, cam, a, b, R_, steel)
        for t in (0.0, 1.0):
            c = a + (b - a) * (0.035 + 0.93 * t)
            b3_tube3(cv, cam, c - d3 * 1.3, c + d3 * 1.3, R_ + 1.0, steel)
        cam.box(cv, (84, 101), (60, 68), (z - 9, z + 9), '#d9cfbb', s_, LIT, SHD)                               # where it goes into the power house
    b3_itaipu_life(cv, cam, s_, LIT, SHD, cr, za, zb, rn)


@wonder('information', 'desert', tod='night', ground='#7a3420', horizon=0.62, people='none')
def hz_alma_observatory(cv):
    """ALMA (Chajnantor plateau, 5,000 m, inaugurated 2013): 66 antennas working as one telescope, moved between
    pads by two giant transporters."""
    mw_ = blur(rot(ell(0.5, 0.30, 1.0, 0.07), -25, 0.5, 0.30), 0.04)                # the Milky Way
    cv.add('#c8d0ff', mw_ * 0.35 * np.clip(noise(cv.rng, 12, 3) + 0.3, 0, 1))
    K.stars(cv, 60, region=lambda x, y: y < 0.6)
    for x, h in ((0.22, 0.14), (0.70, 0.20)) if ICON else ((-0.12, 0.16), (0.22, 0.12), (0.70, 0.20), (1.10, 0.15)):   # volcano cones
        vo = KS.volcano(cv, x, 0.63, h * 1.08, h * 3.8, '#6a4a50', snow=0.63 - h * 0.70, seed=int(20 * x) + 7, crater=0.10, haze=0.35, hazec='#2c2444')
        cv.mul(vo, 0.34)                                                       # by starlight
    dishes = ((0.82, 0.70, 0.16), (0.60, 0.70, 0.18), (0.34, 0.71, 0.18), (0.14, 0.74, 0.20), (0.70, 0.84, 0.32), (0.30, 0.94, 0.42))
    if not ICON:
        dishes = ((-0.10, 0.70, 0.16), (1.10, 0.72, 0.18), (1.00, 0.68, 0.12), (-0.20, 0.74, 0.14)) + dishes
    for x, b, s in dishes:
        antenna(cv, x, b, s)
    if not ICON:                                                              # the transporter with an antenna on its back
        for x in np.arange(-0.232, 0.03, 0.0435):                              # its many wheels
            S(cv, ell(x, 0.948, 0.021), '#34363e', bv=0.006, gl=0.5, sh=0.4, ol=0.6)
            S(cv, ell(x, 0.948, 0.009), '#b8bcc6', bv=0.003, gl=0.6, sh=0.1, ol=0.4)
        bed = rrect(-0.262, 0.872, 0.036, 0.930, 0.008)
        S(cv, bed, vgrad('#ffd640', '#a87a14', 0.872, 0.930), bv=0.010, gl=0.45, sh=0.35)
        cv.over('#2a2418', lines([((x, 0.932), (x + 0.018, 0.914)) for x in np.arange(-0.26, 0.03, 0.024)], 0.0065) * bed * 0.8)
        S(cv, poly([(0.036, 0.930), (0.036, 0.846), (0.066, 0.846), (0.084, 0.888), (0.084, 0.930)]), vgrad('#ffd640', '#a87a14', 0.846, 0.930), bv=0.008, gl=0.45, sh=0.3)      # the driver's cab
        D(cv, poly([(0.044, 0.884), (0.044, 0.856), (0.062, 0.856), (0.073, 0.884)]), '#ffe9b0')
        cv.glow(ell(0.088, 0.915, 0.006), '#fff0c0', 0.012, 1.0)
        cv.add('#ffe8b0', blur(poly([(0.086, 0.912), (0.30, 0.950), (0.30, 1.01), (0.086, 0.922)]), 0.010) * np.clip(1 - (XN - 0.086) / 0.22, 0, 1) * 0.45)
        antenna(cv, -0.11, 0.876, 0.20)


@wonder('information', 'coast', tod='day', water='#2a6aa8', ground='#2a6a2a', horizon=0.56, people='none')
def hz_guiana_space_centre(cv):
    """The Guiana Space Centre (Kourou, from 1968): 5 degrees north of the Equator, launching eastward over the
    Atlantic; Ariane rockets rise from its jungle pads."""
    rng = cv.rng
    S(cv, poly([(xl(-0.05), 0.66), (0.40, 0.70), (xr(-0.05), 0.64), (xr(-0.05), 1.02), (xl(-0.05), 1.02)]), vgrad('#3a8a3a', '#1a4a1e', 0.64, 1.0), bv=0.01, gl=0.1, sh=0.3)
    for _ in range(14 if ICON else 36):
        x = (0.02 + 0.96 * rng.random()) if ICON else randx(rng)
        S(cv, ell(x, 0.70 + 0.04 * rng.random(), 0.05, 0.035), ('#2a6a2a', '#3a7a2a', '#1e5a24')[int(rng.integers(3))], bv=0.012, gl=0.15, sh=0.2, ol=0.35)
    rx_, base = 0.52, 0.74
    K.mast(cv, 0.76, base, 0.44, col='#c8ccd2', beacon='#ff5a4a')
    # the exhaust and the steam clouds billowing from the pad
    fire_jet(cv, (rx_, base - 0.02), (rx_, 0.96), 0.05, 0.12)
    cv.glow(ell(rx_, 0.86, 0.12, 0.1), '#ffb050', 0.06, 0.9)
    puffs(cv, [(rx_ - 0.24, 0.84, 0.09), (rx_ - 0.14, 0.80, 0.1), (rx_ + 0.14, 0.81, 0.1), (rx_ + 0.26, 0.85, 0.09), (rx_ - 0.36, 0.88, 0.07), (rx_ + 0.38, 0.89, 0.07)], col='#f4f2ee', a=0.95)
    cv.add('#ffc080', blur(ell(rx_, 0.80, 0.3, 0.08), 0.03) * 0.5)
    # the rocket: a white core stage and two boosters
    for k in (-1, 1):
        bx = rx_ + k * 0.07
        S(cv, union(rect(bx - 0.03, 0.36, bx + 0.03, base - 0.02), ell(bx, 0.36, 0.03, 0.05) * band(-1, 0.37)), hgrad('#ffffff', '#b8bcc4', bx - 0.03, bx + 0.03), bv=0.012, gl=0.6, sh=0.3)
        D(cv, rect(bx - 0.03, base - 0.06, bx + 0.03, base - 0.04), '#3a3a40')
    S(cv, union(rect(rx_ - 0.045, 0.16, rx_ + 0.045, base - 0.04), ell(rx_, 0.16, 0.045, 0.09) * band(-1, 0.17)), hgrad('#ffffff', '#a8acb4', rx_ - 0.045, rx_ + 0.045), bv=0.016, gl=0.7, sh=0.35)
    D(cv, rect(rx_ - 0.045, 0.30, rx_ + 0.045, 0.315), '#c8ccd2')
    if not ICON:                                                              # scarlet ibis wheeling away over the mangroves
        for i, (x, y) in enumerate(((-0.18, 0.30), (-0.10, 0.26), (-0.04, 0.34), (-0.14, 0.40), (1.02, 0.22), (1.10, 0.28), (1.16, 0.20), (0.02, 0.22))):
            bird(cv, x, y, 0.06, col='#e8402a', d=-1 if x < 0.5 else 1, up=i % 2 == 0)


if __name__ == '__main__':
    run('icons_r11_pg', ICONS, 'r11_pg')
