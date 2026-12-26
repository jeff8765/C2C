"""Round 11 "Grandeur" - batch PC: wonders of East and Central Asia (20 World Wonders + 4 National Wonders), each an
icon AND a splash from one scene body (r11kit `@wonder`).  Requests: staging/PC/art_PC.tsv; looks: staging/PC/notes_PC.md.

    python icons_r11_pc.py [ids] [--procs 4]                       -> art/out/r11_pc/icon, big, sheets, lint
    $env:PAINT_MODE='splash'; python icons_r11_pc.py; Remove-Item Env:PAINT_MODE      -> the 24 splashes
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
import cv2
import kit_people as KP
import kit_scenery as KS
import paint as PT
import paint_light as LT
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


def b3_spline(pts, n):
    """n points at equal steps along a smooth curve through pts -> (points, directions, lengths)"""
    p = np.array(pts, float)
    e = np.concatenate([[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]])
    q = []
    for i in range(1, len(e) - 2):
        a, b, c, d = e[i - 1], e[i], e[i + 1], e[i + 2]
        for t in np.arange(40) / 40.0:
            q.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    q = np.array(q + [p[-1]])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    u = np.linspace(0, s[-1], n)
    P = np.stack([np.interp(u, s, q[:, k]) for k in range(q.shape[1])], 1)
    T = np.gradient(P, axis=0)
    return P, T / np.linalg.norm(T, axis=1)[:, None], u


def b3_sea(cv, cam, y, sun, deep, near, sky, glow, x0=None, rough=1.0, m=None, glint=1.0):
    """the sea on the plane Y = y: every pixel mirrors the sky according to the slope of its wave; sky = (horizon, middle, zenith), glow = colour of the sun"""
    hz = cam.cy
    w = (slice(max(0, int((hz + 0.0015) * U)), H), slice(0, W))
    X, Y, Z, D_ = cam.plane((0, y, 0), (0, 1, 0), w)
    X, Z, D_ = X.astype(np.float32), Z.astype(np.float32), np.clip(D_, 0.5, 60000).astype(np.float32)
    sx, sz, lost = np.zeros_like(X), np.zeros_like(X), np.zeros_like(X)
    for i, (l, a, b) in enumerate(((46.0, 0.050, 1.6), (17.0, 0.070, 1.3), (6.5, 0.085, 1.1), (2.4, 0.080, 1.0))):
        q = l * cam.f * U / D_                                          # pixels per wave
        f = b3_sm(1.2, 5.0, q * np.clip((cam.e[1] - y) / D_ * 2.2, 0.03, 1))
        u, v = (X * 0.92 + Z * 0.38) / (l * 9), (Z * 0.92 - X * 0.38) / (l * 5.5)
        sx += a * rough * f * b3_tx(u, v, b, 111 + i)
        sz += a * rough * f * b3_tx(u + 0.37, v + 0.21, b, 121 + i)
        lost += (a * rough) ** 2 * (1 - f)
    dx, dy, dz = X - cam.e[0], y - cam.e[1], Z - cam.e[2]
    r = np.sqrt(dx * dx + dy * dy + dz * dz)
    dx, dy, dz = dx / r, dy / r, dz / r
    k = 1 / np.sqrt(1 + sx * sx + sz * sz)
    nx, ny, nz = -sx * k, k, -sz * k
    c = np.clip(-(dx * nx + dy * ny + dz * nz), 0.02, 1)
    rx, ry, rz = dx + 2 * c * nx, np.abs(dy + 2 * c * ny), dz + 2 * c * nz
    F = 0.03 + 0.80 * (1 - c) ** 4
    az = np.clip((rx * sun[0] + rz * sun[2]) / (np.hypot(rx, rz) * math.hypot(sun[0], sun[2]) + 1e-6), -1, 1)
    sk_ = b3_ramp(np.clip(ry, 0, 1), (0, sky[0]), (0.22, sky[1]), (0.8, sky[2])) + C(glow) * (0.38 * np.clip(az, 0, 1) ** 6 * np.exp(-ry * 3.5))[..., None]
    body = b3_ramp(np.clip(D_ / 900.0, 0, 1) + 0.08 * b3_tx(X * 0.0016, Z * 0.0009, 1.6, 131), (0, near), (1, deep))
    body = body * (1 + 0.9 * np.clip(sx * -sun[0] + sz * -sun[2], -0.25, 0.35))[..., None]
    col = body * (1 - F)[..., None] + sk_ * F[..., None]
    g2 = 0.0011 + 2.2 * lost
    dl = np.clip(rx * sun[0] + ry * sun[1] + rz * sun[2], -1, 1)
    gl = np.exp(-(1 - dl) * 2 / (4 * g2 + 0.004)) * np.clip(0.004 / g2, 0.16, 1.25)
    col = col + C(glow) * (1.9 * glint * gl)[..., None]
    b3_put(cv, w, col, np.ones_like(X) if m is None else m[w])
    return w


def b3_dolphin(cv, x, y, L, rot=0.0, flip=1, skin='#f3c9c2', belly='#fff0ea', seed=1):
    """a Chinese white dolphin in the air (head to the left), L long, turned by rot degrees"""
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    q = lambda u, v: (x + flip * (u * ca - v * sa) * L, y - (u * sa + v * ca) * L)
    T_ = lambda P, w: KP.tube([q(*p) for p in P], [k * L for k in w])
    M_ = lambda P, n=6: KP.curve_m([q(*p) for p in P], n)
    S(cv, M_([(0.385, -0.115), (0.420, -0.060), (0.500, -0.015), (0.575, -0.020), (0.520, -0.085), (0.480, -0.145), (0.500, -0.225), (0.470, -0.285), (0.415, -0.240), (0.385, -0.170)]), darken(skin, 0.12), bv=0.018 * L, gl=0.6, sh=0.2, ol=0.5)     # flukes
    S(cv, M_([(-0.150, 0.010), (-0.115, -0.075), (-0.060, -0.165), (-0.030, -0.150), (-0.045, -0.060), (-0.070, 0.010)]), darken(skin, 0.18), bv=0.012 * L, gl=0.5, sh=0.2, ol=0.5)            # far flipper
    body = M_([(-0.345, 0.150), (-0.300, 0.205), (-0.200, 0.245), (-0.050, 0.262), (0.100, 0.225), (0.250, 0.120), (0.370, -0.035), (0.425, -0.130), (0.400, -0.155), (0.325, -0.080), (0.200, 0.010), (0.050, 0.055), (-0.100, 0.060), (-0.230, 0.070), (-0.315, 0.100)])
    beak = M_([(-0.300, 0.175), (-0.385, 0.140), (-0.470, 0.118), (-0.485, 0.098), (-0.460, 0.086), (-0.380, 0.090), (-0.290, 0.095)])
    fin = M_([(0.030, 0.235), (0.075, 0.300), (0.135, 0.330), (0.130, 0.270), (0.160, 0.190), (0.090, 0.200)])
    S(cv, fin, darken(skin, 0.06), bv=0.012 * L, gl=0.6, sh=0.15, ol=0.5)
    S(cv, beak, lighten(skin, 0.10), bv=0.018 * L, gl=0.6, sh=0.25, ol=0.55)
    S(cv, body, skin, bv=0.060 * L, gl=0.75, sh=0.35, ol=0.55)
    bl = M_([(-0.320, 0.105), (-0.230, 0.115), (-0.080, 0.110), (0.080, 0.090), (0.230, 0.010), (0.380, -0.125), (0.300, -0.090), (0.150, 0.000), (-0.05, 0.030), (-0.250, 0.040)])
    cv.over(belly, blur(bl, 0.022 * L) * body * 0.75)
    cv.over('#7fb8c0', blur(np.clip(body - shift(body, 0.0, -0.022 * L), 0, 1), 0.010 * L) * body * 0.55)                       # light from the water on the belly
    cv.over('#ffffff', KP.tube([q(-0.300, 0.190), q(-0.190, 0.228), q(-0.040, 0.244), q(0.100, 0.205), q(0.230, 0.115)], [0.004 * L, 0.014 * L, 0.016 * L, 0.012 * L, 0.003 * L]) * 0.85)
    rn = np.random.default_rng(seed)
    for _ in range(16):                                                                                                        # grey freckles on the back
        u = rn.uniform(-0.22, 0.30)
        v = float(np.interp(u, [-0.3, -0.05, 0.1, 0.25, 0.37], [0.175, 0.20, 0.17, 0.075, -0.06])) - 0.05 * rn.random()
        cv.over('#a08a92', ell(*q(u, v), rn.uniform(0.004, 0.008) * L) * body * 0.55)
    cv.over(darken(skin, 0.45), KP.tube([q(-0.470, 0.103), q(-0.390, 0.112), q(-0.315, 0.108), q(-0.285, 0.122)], [0.003 * L, 0.006 * L, 0.006 * L, 0.004 * L]) * 0.85)
    cv.over('#2a2026', ell(*q(-0.262, 0.147), 0.012 * L))
    cv.over('#ffffff', ell(*q(-0.266, 0.152), 0.004 * L))
    S(cv, M_([(-0.205, 0.075), (-0.190, -0.020), (-0.140, -0.120), (-0.100, -0.130), (-0.095, -0.040), (-0.125, 0.065)]), skin, bv=0.014 * L, gl=0.6, sh=0.25, ol=0.5)                            # near flipper
    return q


def b3_ship(cv, cam, x0, z, l, sun, LIT, SHD, air, rn):
    """a container ship seen from the side, on its way over the tunnel"""
    D0 = np.float32(cam.d((x0, 0, z)))
    hz_ = lambda c: air(c, np.full(c.shape[:-1], D0, np.float32), 4200)
    q = lambda u, y: (x0 + u, y, z)
    (ax, ay), (bx, by) = cam.p(q(-10, 0)), cam.p(q(l + 30, 0))
    b3_fill(cv, [(ax, ay), (bx, by), (bx - 0.01, by + 0.030), (ax + 0.01, ay + 0.030)], lambda X, Y: np.broadcast_to(C('#1f4f5c'), X.shape + (3,)), 0.45)
    cols = np.array([C(c) for c in ('#c8402e', '#2f6fb4', '#e0a030', '#3f8a5a', '#d8d2c4', '#8a3a5a', '#e07a2e', '#4a5a78')])

    def boxes(X, Y, Z, D_):
        u, v = (X - x0 - 62) / 13.0, (Y - 21) / 3.6
        i, j = np.floor(u), np.floor(v)
        c = cols[(b3_hash(i, j, 3) * 7.99).astype(int)] * (0.95 + 0.25 * b3_hash(i, j, 4))[..., None]
        ed = np.minimum(np.minimum(u - i, 1 - u + i) * 13, np.minimum(v - j, 1 - v + j) * 3.6)
        gap = (np.floor(u / 4) * 4 + 3.86 < u)
        c = c * (1 - 0.45 * b3_sm(0.7, 0.2, ed))[..., None]
        hi = 6.0 - 1.6 * b3_hash(np.floor(u / 4), 7, 1) - 2.2 * b3_sm(l - 95, l - 62, X - x0)
        return hz_((c * b3_lit('#ffffff', 0.45, LIT, '#b4c4d2')).astype(np.float32)), ((v < np.floor(hi)) & ~gap).astype(np.float32)
    cam.paint(cv, [q(62, 21), q(l - 22, 21), q(l - 22, 45), q(62, 45)], boxes)
    b3_fill(cv, [cam.p(q(u, y)) for u, y in ((2, 0), (-3, 20), (0, 24), (60, 23), (l - 40, 21), (l + 4, 27), (l + 16, 27), (l + 2, 8), (l - 4, 0))], lambda X, Y: hz_((b3_ramp((Y - cam.p(q(0, 22))[1]) / (22 * cam.s(q(0, 0))), (0, '#2f5f9a'), (0.72, '#234a80'), (0.74, '#a83a30'), (1.0, '#7a2a28'))).astype(np.float32)))
    b3_ln(cv, [cam.p(q(-3, 22.6)), cam.p(q(60, 23)), cam.p(q(l - 40, 21.4)), cam.p(q(l + 14, 27.4))], 0.0016, '#ffe9c0')
    for a, b, y0, y1, c in ((22, 58, 22, 58, '#f6eede'), (18, 62, 58, 63, '#fffaf0'), (30, 42, 63, 72, '#e4dccc'), (4, 16, 22, 46, '#d8d2c6'), (4, 16, 38, 46, '#c8402e')):
        b3_fill(cv, [cam.p(q(a, y0)), cam.p(q(b, y0)), cam.p(q(b, y1)), cam.p(q(a, y1))], hz_(C(c).reshape(1, 1, 3) * np.float32([0.88, 0.92, 1.0]))[0, 0])
        b3_fill(cv, [cam.p(q(a, y0)), cam.p(q(a + 5, y0)), cam.p(q(a + 5, y1)), cam.p(q(a, y1))], '#ffeec8', 0.8)
    for y in np.arange(28, 58, 5.5):
        b3_ln(cv, [cam.p(q(28, y)), cam.p(q(56, y))], 1.8 * cam.s(q(0, 0)), '#4a6a84', 0.8)
    for i in range(3):
        b3_ln(cv, [cam.p(q(u, 0.8 + 0.6 * math.sin(u * 0.05 + i))) for u in np.linspace(l + 2, -70 - 30 * i, 30)], [0.0008 + 0.0022 * t for t in np.linspace(0, 1, 30)], '#ffffff', 0.45)


B3_ZT = (238, 312)                                              # where the two towers of the bridge stand


def b3_life(cv, cam, P, T_, Nn, s, at, sun, LIT, SHD, rn):
    """towers with their stays, lamps, traffic; dolphins, a boat, gulls and an airliner"""
    U3 = np.array((0.0, 1.0, 0.0))
    cars = []
    pos = np.arange(12, s[at(470)], 16.0)
    for k, u in enumerate(pos):
        for g in (-1, 1):
            if rn.random() < 0.62:
                i = int(np.abs(s - (u + rn.uniform(-3, 3) + 5 * g)).argmin())
                lane = (4.2, 7.9, 11.6)[int(rn.integers(0, 3))]
                cars.append((cam.d(P[i]), i, g * lane, g, int(rn.integers(0, 100))))
    posts = [(cam.d(P[i]), i, None, 0, 0) for i in [int(np.abs(s - u).argmin()) for u in np.arange(6, s[at(465)], 34.0)]]
    H_ = 104.0
    tow = [(cam.d(P[at(z)]), at(z), 'T', 0, 0) for z in B3_ZT]
    for d, i, v, g, k in sorted(cars + posts + tow, key=lambda q: -q[0]):
        c, t, n, sc = P[i], T_[i], Nn[i], cam.s(P[i])
        th = np.array((t[0], 0, t[2]))
        if v == 'T':
            q = lambda a, y, b=0.0: cam.p(c + th * a + U3 * y + n * b)
            # stays to both sides, first the far ones
            for e in (1, -1):
                for m in range(9):
                    a, y = e * (13 + 5.6 * m), H_ * (0.50 + 0.052 * m)
                    jx = int(np.abs(s - (s[i] + a)).argmin())
                    A_, B_ = c + U3 * y + th * e * 1.0, P[jx] + U3 * 1.0
                    w_ = [max(0.0010, 0.42 * cam.s(A_)), max(0.0010, 0.42 * cam.s(B_))]
                    b3_ln(cv, [cam.p(A_), cam.p(B_)], w_, '#fff6e0' if e > 0 else '#ffffff', 0.92)
            # the tower like a sail: a slender mast and a curved fin
            ys = np.linspace(0, 1, 26)
            mast = lambda b: [q(2.6 * (1 - 0.62 * y) + 0.5, y * H_, b) for y in ys] + [q(-2.6 * (1 - 0.62 * y) + 0.5, y * H_, b) for y in ys[::-1]]
            sail = lambda b: [q(-2.0 - 13.5 * math.sin(math.pi * min(1, y / 0.93) ** 0.8) ** 1.0 * (1 - 0.35 * y), 6 + y * H_ * 0.88, b) for y in ys] + [q(-2.0 - 9.4 * math.sin(math.pi * min(1, y / 0.93) ** 0.8) * (1 - 0.35 * y), 6 + y * H_ * 0.88, b) for y in ys[::-1]]
            for sh in (sail, mast):
                b3_fill(cv, sh(2.1), '#7f9ab8')
                b3_fill(cv, sh(0.9), '#a9bfd2')
                pts = np.array(sh(-2.1))
                x0, x1 = pts[:, 0].min(), pts[:, 0].max()
                b3_fill(cv, sh(-2.1), lambda X, Y: b3_ramp((X - x0) / (x1 - x0), (0, '#fff6e2'), (0.35, '#f4efe6'), (0.8, '#c4d2de'), (1, '#9db4ca')))
            for y in (0.30, 0.46, 0.62):
                b3_ln(cv, [q(-8.0, y * H_, -2), q(0, y * H_ + 1.5, -2)], 1.0 * sc, '#e4e8ea')
            p = q(0.5, H_ + 1.5)
            cv.over('#ff6a4a', ell(p[0], p[1], 0.0030))
        elif v is None:
            for b in (-16.4, 16.4):
                A_ = c + n * b
                p0, p1, p2 = cam.p(A_), cam.p(A_ + U3 * 10.5), cam.p(A_ + U3 * 11.4 - n * np.sign(b) * 3.4)
                b3_ln(cv, [p0, p1, p2], [max(0.0011, 0.36 * sc), max(0.0010, 0.26 * sc), max(0.0009, 0.22 * sc)], '#f2f0ea' if b < 0 else '#d4dce2')
        else:
            typ = 'bus' if k < 16 else 'truck' if k < 34 else 'car'
            col = {'bus': '#f2b22a', 'truck': ('#f4efe2', '#3f78b8', '#d84a34')[k % 3], 'car': ('#fbf8f0', '#c8342c', '#2f5fa4', '#30343c', '#c8ccd2', '#e8e0cc')[k % 6]}[typ]
            l, w, h = {'bus': (12.5, 3.2, 3.9), 'truck': (13.5, 3.2, 4.3), 'car': (5.6, 2.5, 1.7)}[typ]
            o = (c + n * v)[[0, 2]]
            y = c[1]
            tt = t[[0, 2]]
            nn = n[[0, 2]]
            b3_fill(cv, [cam.p((o[0] + tt[0] * a + nn[0] * b, y + 0.05, o[1] + tt[1] * a + nn[1] * b)) for a, b in ((-l / 2, -w / 2), (l / 2, -w / 2), (l / 2, w / 2 + 1.1 * h), (-l / 2, w / 2 + 1.1 * h))], '#3c4458', 0.55)
            b3_obox(cv, cam, o, tt, l, w, y + 0.5, y + (h if typ != 'car' else 1.15), col, sun, LIT, '#8ea4c0')
            if typ == 'car':
                b3_obox(cv, cam, o - tt * 0.2, tt, 0.52 * l, w * 0.86, y + 1.1, y + 1.95, '#4a6078', sun, LIT, '#8ea4c0')
                b3_obox(cv, cam, o - tt * 0.2, tt, 0.40 * l, w * 0.80, y + 1.9, y + 2.02, col, sun, LIT, '#8ea4c0')
            elif typ == 'bus':
                for b in (-w / 2 - 0.02, w / 2 + 0.02):
                    if (cam.e[[0, 2]] - (o + nn * b)) @ (nn * np.sign(b)) > 0:
                        cam.paint(cv, [(o[0] + tt[0] * a + nn[0] * b, y + z, o[1] + tt[1] * a + nn[1] * b) for a, z in ((-5.8, 2.0), (5.8, 2.0), (5.8, 3.3), (-5.8, 3.3))], '#2f4456')
            for b in (-0.36 * w, 0.36 * w):
                p = cam.p((o[0] - tt[0] * l / 2 + nn[0] * b, y + 1.0, o[1] - tt[1] * l / 2 + nn[1] * b))
                cv.over('#ff5a3a' if g > 0 else '#fff6d0', ell(p[0], p[1], max(0.0010, 0.26 * sc)) * 0.9)
    if ICON:
        return
    # ------------------------------------------------------------------------------- a fishing boat stops to look at the dolphins
    bx, by, bs = 0.905, 0.590, 0.100
    q = lambda u, v: (bx + u * bs, by - v * bs)
    cv.over('#0f4a54', blur(KP.curve_m([q(-0.50, 0.0), q(0.0, -0.05), q(0.52, 0.0), q(0.36, -0.17), q(-0.36, -0.16)], 4), 0.003) * 0.6)
    b3_fill(cv, b3_cr([q(-0.60, 0.26), q(-0.44, 0.17), q(0.0, 0.13), q(0.40, 0.17), q(0.62, 0.30), q(0.47, 0.02), q(0.0, -0.04), q(-0.46, 0.02)], 5), lambda X, Y: b3_ramp((X - bx) / bs * 0.8 + 0.5, (0, '#c88a50'), (0.5, '#8a5232'), (1, '#6a3a26')))
    b3_ln(cv, [q(-0.60, 0.26), q(-0.44, 0.17), q(0.0, 0.13), q(0.40, 0.17), q(0.62, 0.30)], 0.030 * bs, '#ffe0a8')
    b3_ln(cv, [q(-0.50, 0.09), q(0.0, 0.045), q(0.52, 0.12)], 0.030 * bs, '#3f8a9c')
    b3_fill(cv, [q(-0.36, 0.16), q(-0.36, 0.44), q(-0.02, 0.44), q(-0.02, 0.13)], '#e8e0cc')
    b3_fill(cv, [q(-0.42, 0.44), q(-0.36, 0.52), q(0.00, 0.52), q(0.05, 0.44)], '#3f8a6a')
    b3_fill(cv, [q(-0.30, 0.25), q(-0.30, 0.38), q(-0.10, 0.38), q(-0.10, 0.25)], '#3a5a70')
    b3_ln(cv, [q(-0.20, 0.52), q(-0.20, 0.86)], 0.018 * bs, '#e8dcc4')
    for u, h, c, hat, hc, arm in ((0.10, 0.36, '#d8562e', 'cap', '#f0dca0', 0), (0.24, 0.35, '#3a6ab0', 'cap', '#f0dca0', 1), (0.38, 0.25, '#f0c040', 'bare', '#1c1614', 2)):
        x, y = q(u, 0.13)
        b3_rimmed(cv, x, y, h * bs, lambda: b3_mini(cv, x, y, h * bs, c, '#d8a078', hat, hc, False, False, arm, 1, -1, 0.9, look=1.0), '#ffe2ac', 0.06, (-0.9, -0.5), 0.8)
    # ------------------------------------------------------------------------------- two white dolphins
    for x, y, L, rot, fl, sd in ((1.075, 0.700, 0.215, -10, 1, 4), (0.930, 0.800, 0.285, 12, 1, 2)):
        ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        g = lambda u, v: (x + (u * ca - v * sa) * L, y - (u * sa + v * ca) * L)
        tx, ty = g(0.50, -0.20)
        wy = y + 0.30 * L
        cv.over('#0c4c58', blur(ell(x + 0.02, wy + 0.055 * L, 0.42 * L, 0.055 * L), 0.012 * L) * 0.55)                # its shadow on the sea
        for k, a in ((1.0, 0.75), (1.5, 0.5), (2.1, 0.30)):                                                       # rings where it left the water
            cv.over('#e6fbf6', ring(tx, wy, 0.17 * L * k, 0.045 * L * k, 0.012 * L) * a)
        b3_cloud(cv, [(tx + rn.uniform(-0.10, 0.10) * L, wy - 0.20 * L * rn.random(), 0.050 * L + 0.03 * L * rn.random(), 0.6) for _ in range(12)], sd, '#ffffff', '#a8ccd6', (-0.8, -0.5), 0.9, 0.95, 3.0, 0.02)
        for _ in range(46):
            a, r = rn.uniform(-2.7, -0.4), rn.uniform(0.05, 0.42) * L
            cv.over('#ffffff', ell(tx + r * math.cos(a), wy + 0.9 * r * math.sin(a), rn.uniform(0.0012, 0.0032)) * rn.uniform(0.5, 1.0))
        q = b3_dolphin(cv, x, y, L, rot, fl, seed=sd)
        for _ in range(16):                                                                                       # drops that run off its body
            u = rn.uniform(-0.3, 0.45)
            px, py = q(u, -0.02 - 0.30 * rn.random())
            cv.over('#f4ffff', ell(px, py, 0.0014, 0.0026) * rn.uniform(0.5, 1.0))
    # ------------------------------------------------------------------------------- an airliner comes in to land, gulls
    ax, ay, a_ = 0.965, 0.105, 0.085
    q = lambda u, v: (ax + u * a_, ay - v * a_)
    S(cv, KP.curve_m([q(-0.02, 0.02), q(0.20, 0.22), q(0.28, 0.22), q(0.16, 0.0)], 3), '#c4d0da', bv=0.002, sh=0.1, ol=0.4)
    S(cv, KP.tube([q(-0.52, -0.055), q(-0.42, -0.02), q(0.0, 0.0), q(0.40, 0.045), q(0.52, 0.075)], [0.030 * a_, 0.105 * a_, 0.115 * a_, 0.085 * a_, 0.030 * a_]), '#fbf8f0', bv=0.003, gl=0.5, sh=0.1, ol=0.5)
    S(cv, poly([q(0.36, 0.06), q(0.50, 0.27), q(0.58, 0.27), q(0.52, 0.07)]), '#c8342c', bv=0.002, sh=0.1, ol=0.4)
    S(cv, KP.curve_m([q(-0.10, -0.02), q(0.22, -0.26), q(0.32, -0.27), q(0.12, 0.00)], 3), '#dfe6ec', bv=0.002, sh=0.15, ol=0.5)
    S(cv, KP.tube([q(0.0, -0.14), q(0.12, -0.13)], [0.06 * a_, 0.05 * a_]), '#8fa6bc', bv=0.002, sh=0.1, ol=0.4)
    for x, y, z in ((0.235, 0.120, 0.017), (0.290, 0.090, 0.013), (0.330, 0.140, 0.011), (1.150, 0.555, 0.020), (1.205, 0.525, 0.015)):
        a = rn.uniform(-0.3, 0.4)
        b3_ln(cv, [(x - z, y - 0.50 * z * (1 + a)), (x - 0.5 * z, y - 0.42 * z), (x, y), (x + 0.5 * z, y - 0.48 * z), (x + z, y - 0.55 * z * (1 - a))], [0.0010, 0.0032, 0.0046, 0.0032, 0.0010], '#ffffff')
        b3_ln(cv, [(x - 0.10 * z, y + 0.02 * z), (x + 0.12 * z, y + 0.14 * z)], 0.0034, '#d8dee4')


class Clay:
    """A small sculptor.  Solid parts (ellipsoids, limbs, free surfaces) are pressed into one height field inside a window of the picture and
    melt into each other (k = width of the seam).  fire() lights the finished piece as a whole: key light with the shadows that the parts throw
    on each other, light from the sky and from the ground, dark hollows, gloss or metal.  Units: picture heights; z comes towards the viewer."""

    def __init__(s, x0, y0, x1, y1, col='#c8a878'):
        s.j, s.i = max(0, int(PT.X0 + x0 * PT.U)), max(0, int(y0 * PT.U))
        j1, i1 = min(PT.W, int(PT.X0 + x1 * PT.U) + 1), min(PT.H, int(y1 * PT.U) + 1)
        s.X, s.Y = PT.XN[s.i:i1, s.j:j1], PT.YN[s.i:i1, s.j:j1]
        s.z = np.full(s.X.shape, -9.0, np.float32)
        s.c = np.ones(s.X.shape + (3,), np.float32) * PT.C(col)
        s.m = np.zeros(s.X.shape, np.float32)

    # ------------------------------------------------------------------------------------------------ parts
    def _w(s, x0, y0, x1, y1):
        h, w = s.z.shape
        a, b = max(0, int(PT.X0 + x0 * PT.U) - s.j - 1), min(w, int(PT.X0 + x1 * PT.U) - s.j + 2)
        c, d = max(0, int(y0 * PT.U) - s.i - 1), min(h, int(y1 * PT.U) - s.i + 2)
        return (slice(c, d), slice(a, b)) if a < b and c < d else None

    def put(s, w, zz, k=0.0, col=None, mt=None):
        """press the heights zz (-9 = nothing) into the window w; col = colour or h x w x 3, mt = metal 0..1"""
        z = s.z[w]
        zz = np.asarray(zz, np.float32)
        if k > 0:
            h = np.clip(0.5 + 0.5 * (zz - z) / k, 0, 1)
            s.z[w] = z + (zz - z) * h + np.where(zz > -5, k * h * (1 - h), 0) * (z > -5)
        else:
            h = (zz > z).astype(np.float32)
            s.z[w] = np.maximum(z, zz)
        if col is not None:
            q = col if isinstance(col, np.ndarray) and col.ndim == 3 else PT.C(col)
            s.c[w] += (q - s.c[w]) * h[..., None]
        if mt is not None:
            s.m[w] += (mt - s.m[w]) * h

    def ell(s, x, y, z, rx, ry=None, rz=None, ang=0.0, k=0.0, col=None, mt=None, p=2.0):
        """ellipsoid; ang turns it clockwise on the screen; p > 2 = boxier"""
        ry = rx if ry is None else ry
        rz = min(rx, ry) if rz is None else rz
        r = max(rx, ry)
        w = s._w(x - r, y - r, x + r, y + r)
        if w is None:
            return
        dx, dy = s.X[w] - x, s.Y[w] - y
        if ang:
            ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            dx, dy = dx * ca + dy * sa, dy * ca - dx * sa
        u, v = np.abs(dx / rx), np.abs(dy / ry)
        q = 1 - (u * u + v * v if p == 2.0 else u ** p + v ** p)
        s.put(w, np.where(q > 0, z + rz * np.sqrt(np.maximum(q, 0)), -9.0), k, col, mt)

    @staticmethod
    def way(P, n=5):
        """smooth way through the points (any number of columns)"""
        P = np.array(P, np.float64)
        if len(P) < 3 or n < 2:
            return P
        Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
        out = []
        for i in range(1, len(Q) - 2):
            a, b, c, d = Q[i - 1:i + 3]
            for t in np.arange(n) / n:
                out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
        out.append(P[-1])
        return np.array(out)

    def limb(s, pts, k=0.0, col=None, n=5, flat=1.0, mt=None):
        """a rounded limb along points (x, y, z, radius); flat < 1 = pressed flat"""
        q = 6
        F = s.way(pts, n * q) if len(pts) > 2 else np.array(pts[0], np.float64) + np.linspace(0, 1, q + 1)[:, None] * (np.array(pts[1], np.float64) - np.array(pts[0], np.float64))
        F[:, 3] = np.maximum(F[:, 3], 0.0004)
        P, way = F[::q], np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(F[:, 0]), np.diff(F[:, 1])) + 1e-9)])          # radius and height run smoothly along the way
        r = F[:, 3].max()
        w = s._w(F[:, 0].min() - r, F[:, 1].min() - r, F[:, 0].max() + r, F[:, 1].max() + r)
        if w is None:
            return
        X_, Y_ = s.X[w], s.Y[w]
        zz = np.full(X_.shape, -9.0, np.float32)
        ox, oy = float(X_[0, 0]) * PT.U, float(Y_[0, 0]) * PT.U
        for i in range(len(P) - 1):
            (xa, ya), (xb, yb) = P[i, :2], P[i + 1, :2]
            dx, dy = xb - xa, yb - ya
            rm = F[i * q:i * q + q + 1, 3].max()
            a0, a1 = max(0, int((min(xa, xb) - rm) * PT.U - ox) - 1), min(X_.shape[1], int((max(xa, xb) + rm) * PT.U - ox) + 3)
            b0, b1 = max(0, int((min(ya, yb) - rm) * PT.U - oy) - 1), min(X_.shape[0], int((max(ya, yb) + rm) * PT.U - oy) + 3)
            if a1 <= a0 or b1 <= b0:
                continue
            o = (slice(b0, b1), slice(a0, a1))
            px, py = X_[o] - xa, Y_[o] - ya
            t = (px * dx + py * dy) / (dx * dx + dy * dy + 1e-12)
            ok = np.ones(t.shape, bool) if i == 0 else t >= 0                          # round ends only at the two ends and in the outer corner of a bend
            if i < len(P) - 2:
                ok &= (t <= 1) | ((px - dx) * (P[i + 2, 0] - xb) + (py - dy) * (P[i + 2, 1] - yb) < 0)
            t = np.clip(t, 0, 1)
            g = way[i * q] + (way[i * q + q] - way[i * q]) * t
            d2 = np.where(ok, np.interp(g, way, F[:, 3]) ** 2 - (px - dx * t) ** 2 - (py - dy * t) ** 2, -1.0)
            zz[o] = np.maximum(zz[o], np.where(d2 > 0, np.interp(g, way, F[:, 2]) + flat * np.sqrt(np.maximum(d2, 0)), -9.0))
        s.put(w, zz, k, col, mt)

    def skirt(s, x, y0, y1, w0, w1, z=0.0, deep=0.8, col=None, n=7, amp=0.10, lean=0.0, ph=0.0, hem=0.12, k=0.0, mt=None, bell=1.0, top=0.0):
        """cloth that hangs from y0 to y1, half as wide as w0 .. w1, with n folds; hem = how far the edge sags towards the viewer"""
        def fn(X_, Y_):
            t = np.clip((Y_ - y0) / (y1 - y0), 0, 1)
            w = w0 + (w1 - w0) * t ** bell
            u = (X_ - x - lean * (Y_ - y0)) / w
            c = np.sqrt(np.clip(1 - u * u, 0, 1))
            a = np.arcsin(np.clip(u, -1, 1))
            f = np.cos(n * a + ph) + 0.45 * np.cos(2.1 * n * a + 1.7 + 2 * ph)
            zz = z + deep * w * c + amp * w * f * t ** 0.8 * (0.25 + 0.75 * c)
            return np.where((np.abs(u) < 1) & (Y_ > y0 - top * w0 * c) & (Y_ < y1 + hem * w1 * (c - 0.5) + 0.05 * w1 * f), zz, -9.0)
        q = max(w0, w1) + abs(lean) * (y1 - y0) + 0.01
        s.field(x - q, y0 - top * w0, x + q, y1 + 0.6 * abs(hem) * w1 + 0.12 * w1, fn, k, col, mt)

    def field(s, x0, y0, x1, y1, fn, k=0.0, col=None, mt=None):
        """a free surface: fn(X, Y) -> heights, -9 where there is nothing"""
        w = s._w(x0, y0, x1, y1)
        if w is not None:
            s.put(w, fn(s.X[w], s.Y[w]), k, col, mt)

    def push(s, x, y, rx, ry, dz, ang=0.0, p=2.0):
        """a soft hollow (dz < 0) or swelling"""
        r = 2.2 * max(rx, ry)
        w = s._w(x - r, y - r, x + r, y + r)
        if w is None:
            return
        dx, dy = s.X[w] - x, s.Y[w] - y
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        dx, dy = (dx * ca + dy * sa) / rx, (dy * ca - dx * sa) / ry
        s.z[w] += dz * np.exp(-(dx * dx + dy * dy) ** (p / 2)) * (s.z[w] > -5)

    def wave(s, fn, x0=-9, y0=-9, x1=9, y1=9):
        """heights + fn(X, Y) wherever there is a piece already"""
        w = s._w(x0, y0, x1, y1)
        if w is not None:
            s.z[w] += (fn(s.X[w], s.Y[w]) * (s.z[w] > -5)).astype(np.float32)

    def tint(s, x, y, rx, ry, col, a=1.0, ang=0.0, soft=0.35, mt=None):
        """a patch of colour on the piece"""
        r = 1.3 * max(rx, ry)
        w = s._w(x - r, y - r, x + r, y + r)
        if w is None:
            return
        dx, dy = s.X[w] - x, s.Y[w] - y
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        q = np.sqrt(((dx * ca + dy * sa) / rx) ** 2 + ((dy * ca - dx * sa) / ry) ** 2)
        q = np.clip((1 + soft * 0.5 - q) / max(soft, 1e-3), 0, 1) * a
        s.c[w] += (PT.C(col) - s.c[w]) * q[..., None]
        if mt is not None:
            s.m[w] += (mt - s.m[w]) * q

    def ink(s, m, col, a=1.0, dz=0.0):
        """colour (and depth) by a mask of the whole picture"""
        q = np.asarray(m[s.i:s.i + s.z.shape[0], s.j:s.j + s.z.shape[1]], np.float32) * a
        s.c += (PT.C(col) - s.c) * q[..., None]
        if dz:
            s.z += dz * q * (s.z > -5)

    def soft(s, r):
        """smooth the whole form (r in picture heights); the outline stays"""
        on = (s.z > -5).astype(np.float32)
        q = LT.gauss(np.ascontiguousarray(np.where(on > 0, s.z, 0).astype(np.float32)), r * PT.U) / np.maximum(LT.gauss(on, r * PT.U), 1e-3)
        s.z = np.where(on > 0, q, -9.0).astype(np.float32)

    def stain(s, fn, x0=-9, y0=-9, x1=9, y1=9):
        """colours x (1 + fn(X, Y)) in a part of the window"""
        w = s._w(x0, y0, x1, y1)
        if w is not None:
            s.c[w] *= np.clip(1 + fn(s.X[w], s.Y[w]), 0, 3)[..., None].astype(np.float32)

    def at(s, x, y, other=0.0):
        """height of the piece at a point"""
        i, j = int(y * PT.U) - s.i, int(PT.X0 + x * PT.U) - s.j
        h, w = s.z.shape
        return float(s.z[i, j]) if 0 <= i < h and 0 <= j < w and s.z[i, j] > -5 else other

    # ------------------------------------------------------------------------------------------------ light
    def fire(s, cv, light=(-0.50, -0.62, 0.60), key='#fff0d8', sky='#9db8e0', low='#c09a68', kk=0.95, ks=0.40, kl=0.22, gloss=0.12, shine=20, ao=0.80,
             cast=0.75, reach=0.12, metal=0.0, line=0.5, rim=None, haze=None, a=1.0, fade=None, mirror=None):
        """light the piece and set it into the picture.  rim = (colour, strength, x, y): light from behind; haze = (colour, share);
        fade = mask of the whole picture that the piece is multiplied with; mirror = (above, beside, below, hardness): what polished metal reflects"""
        on = s.z > -5
        if s.z.size == 0 or not on.any():
            return s
        U_ = PT.U
        f = U_ / 960.0
        ys, xs = np.nonzero(on.any(1))[0], np.nonzero(on.any(0))[0]
        pad = int(0.012 * U_) + 2
        i0, i1 = max(0, ys[0] - pad), min(on.shape[0], ys[-1] + pad + 1)
        j0, j1 = max(0, xs[0] - pad), min(on.shape[1], xs[-1] + pad + 1)
        on, z, c, mt = on[i0:i1, j0:j1], s.z[i0:i1, j0:j1], s.c[i0:i1, j0:j1], np.maximum(s.m[i0:i1, j0:j1], metal)
        h, w = z.shape
        lowest = float(z[on].min()) - 0.02
        zf = np.ascontiguousarray(np.where(on, z, lowest), np.float32)

        def slope(ax):
            q = np.diff(z, axis=ax) * U_
            pad_ = [(0, 0), (0, 0)]
            pad_[ax] = (1, 0)
            l_ = np.pad(q, pad_, constant_values=99.0)
            pad_[ax] = (0, 1)
            r_ = np.pad(q, pad_, constant_values=99.0)
            g = np.where((np.abs(l_) < 5) & (np.abs(r_) < 5), 0.5 * (l_ + r_), np.where(np.abs(l_) < np.abs(r_), l_, r_))
            return LT.gauss(np.clip(g, -5, 5).astype(np.float32), 0.75 * f)
        gx, gy = slope(1), slope(0)
        q = 1 / np.sqrt(1 + gx * gx + gy * gy)
        nx, ny, nz = -gx * q, -gy * q, q
        l0, l1, l2 = np.array(light, np.float64) / math.sqrt(sum(t * t for t in light))
        raw = nx * l0 + ny * l1 + nz * l2
        shd = np.zeros_like(zf)
        if cast:                                           # what stands between a point and the light
            st = math.hypot(l0, l1) + 1e-6
            ux, uy, rise = l0 / st, l1 / st, l2 / st
            d = 2.5 / U_
            while d < reach:
                M = np.float32([[1, 0, ux * d * U_], [0, 1, uy * d * U_]])
                zs = cv2.warpAffine(zf, M, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_CONSTANT, borderValue=lowest)
                np.maximum(shd, np.clip((zs - zf - rise * d) / (0.22 * d + 0.0015), 0, 1), out=shd)
                d *= 1.22
            shd = LT.gauss(shd, 1.3 * f) * cast
        occ = np.zeros_like(zf)                            # hollows
        for (sc, wt) in ((0.004, 0.45), (0.013, 0.50), (0.042, 0.45)):
            occ += wt * np.clip((LT.gauss(zf, sc * U_) - zf) / (1.15 * sc), 0, 1)
        edge = np.clip((zf - LT.gauss(zf, 0.0035 * U_)) / 0.0035, 0, 1) * on
        occ = np.clip(occ, 0, 1) * ao
        dif = np.clip(raw, 0, 1) * (1 - shd)
        dif = 0.88 * dif + 0.12 * np.clip(0.5 + 0.5 * raw, 0, 1)
        up = 0.5 - 0.5 * ny
        lit = PT.C(key) * (kk * dif)[..., None] + PT.C(sky) * (ks * up)[..., None] + PT.C(low) * (kl * (1 - up))[..., None]
        rgb = c * lit * (1 - occ)[..., None] * (1 + 0.16 * edge)[..., None]
        hn = math.sqrt(l0 * l0 + l1 * l1 + (l2 + 1) ** 2)
        sp = np.clip((nx * l0 + ny * l1 + nz * (l2 + 1)) / hn, 0, 1)
        rgb = rgb + PT.C(key) * (gloss * sp ** shine * (1 - shd))[..., None]
        if mt.max() > 0:                                   # metal mirrors: bright sky, dark band at the horizon, light from the ground, the lamp itself
            rx, ry, rz = 2 * nz * nx, 2 * nz * ny, 2 * nz * nz - 1
            e = 0.30 + 0.34 * KS.step(-0.05, 0.80, -ry) + 0.13 * KS.step(0.25, 0.95, ry) - 0.17 * np.exp(-((ry - 0.12) / 0.17) ** 2)
            ld = np.clip(rx * l0 + ry * l1 + rz * l2, -1, 1)
            e = e + 0.62 * np.exp(-((1 - ld) / 0.085)) + 0.24 * np.exp(-((1 - ld) / 0.40)) + 0.10 * np.clip(-rx, 0, 1)
            if mirror is not None:
                e = 0.46 + (e - 0.50) * mirror[3]
            t = np.clip((e * (1 - 0.55 * shd) + 0.16 * dif) * (1 - 0.85 * occ) + 0.06 * edge, 0, 1.15)[..., None]
            dark, mid, hot = c * 0.13, c * 0.98, c * 0.25 + PT.C(key) * 0.80
            mc = np.where(t < 0.5, dark + (mid - dark) * np.clip(t / 0.5, 0, 1) ** 1.15, mid + (hot - mid) * np.clip((t - 0.5) / 0.55, 0, 1))
            if mirror is not None:
                a_, b_ = KS.step(-0.05, 0.75, -ry), KS.step(0.05, 0.80, ry)
                mc = mc * (PT.C(mirror[0]) * a_[..., None] + PT.C(mirror[2]) * b_[..., None] + PT.C(mirror[1]) * (1 - a_ - b_)[..., None])
            rgb = rgb + (mc - rgb) * mt[..., None]
        if rim is not None:
            rgb = rgb + PT.C(rim[0]) * (rim[1] * np.clip(nx * rim[2] + ny * rim[3], 0, 1) ** 2 * (1 - nz) * (1 - occ))[..., None]
        if haze is not None:
            rgb = rgb + (PT.C(haze[0]) - rgb) * haze[1]
        rgb = np.clip(rgb, 0, 1).astype(np.float32)
        of = on.astype(np.float32)
        q = LT.gauss(of, 1.4)
        ext = LT.gauss(np.ascontiguousarray(rgb * of[..., None]), 1.4) / np.maximum(q, 1e-3)[..., None]
        rgb = np.where(on[..., None], rgb, ext)
        m = LT.gauss(of, max(0.35, 0.8 * f)) * a
        if fade is not None:
            m = m * fade[s.i + i0:s.i + i1, s.j + j0:s.j + j1]
        v = cv._own()[s.i + i0:s.i + i1, s.j + j0:s.j + j1]
        if line:
            r = max(1, int(round(1.6 * f)))
            o = LT.gauss(cv2.dilate(of, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))), max(0.4, 1.1 * f)) * a
            if fade is not None:
                o = o * fade[s.i + i0:s.i + i1, s.j + j0:s.j + j1]
            v *= (1 - line * o)[..., None]
        LT.over(v, np.ascontiguousarray(rgb, np.float32), np.ascontiguousarray(m, np.float32))
        return s

    def mask(s):
        """the outline of the piece as a mask of the whole picture"""
        m = PT.Z()
        m[s.i:s.i + s.z.shape[0], s.j:s.j + s.z.shape[1]] = s.z > -5
        return LT.gauss(m, 0.8 * PT.U / 960.0)

    # ------------------------------------------------------------------------------------------------ people
    def folk(s, x, base, h, d=1, top='#c86a30', low=None, skin='#8a5a3c', hair='#1c1612', hat='hair', hatc='#f0e4c8', arm=None, arm2=None, lean=0.0, stride=0.10,
             robe=None, sit=False, back=False, bare=False, sash=None, beard=None, z=0.0, slim=1.0, sleeve=1.0, wide=1.0):
        """a small person, h tall (standing).  d = 1 looks to the right, -1 to the left, back = seen from behind.  arm / arm2 = near and far arm:
        ((elbow), (hand)) as (forward, up) in parts of h.  robe = height of the hem or None (legs).  bare = bare chest.  -> place of the near hand"""
        low = top if low is None else low
        P = lambda a, b: (x + d * a * h, base - b * h)
        up = 0.0 if not sit else -0.42
        neck = (lean * 0.32, 0.795 + up)
        hd = (lean * 0.38 + (0.012 if not back else 0.0), 0.895 + up)
        body = skin if bare else top

        def L(pts, k, col, zz=0.0, mt=None):
            s.limb([P(a, b) + (z + (c_ + zz) * h, r * h * slim) for (a, b, c_, r) in pts], k * h, col, 4, mt=mt)
        if sit:
            for (g, e) in ((-1, -0.02), (1, 0.03)):
                L([(0.02 * g, 0.075, e, 0.066), (0.15 * g, 0.060, e + 0.03, 0.050), (0.02 * g + 0.04, 0.035, e + 0.05, 0.036)], 0.02, low)
            s.ell(*P(0, 0.085), z, 0.105 * h, 0.065 * h, 0.09 * h, k=0.03 * h, col=low)
        elif robe is None:
            for (g, e) in ((-1, -0.045), (1, 0.02)):
                f = stride * 0.5 * g
                L([(0.0, 0.50, e, 0.066), (f * 0.62 + 0.022, 0.27, e + 0.01, 0.047), (f, 0.055, e, 0.030)], 0.015, low)
                s.ell(*P(f + 0.022, 0.020), z + e * h, 0.044 * h, 0.020 * h, 0.03 * h, col='#3a281c' if low != skin else skin)
        else:
            for (g, e) in ((-1, -0.04), (1, 0.01)):
                f = stride * 0.42 * g
                L([(f * 0.8, robe + 0.10, e, 0.034), (f, 0.045, e, 0.025)], 0.0, skin)
                s.ell(*P(f + 0.024, 0.018), z + e * h, 0.040 * h, 0.018 * h, 0.03 * h, col=skin)
            fx, fy = P(0.0, 0.0)
            s.skirt(fx, fy - 0.585 * h, fy - robe * h, 0.074 * h * slim, (0.104 + 0.22 * stride) * h * slim, z, 0.85, low, 6, 0.10, d * 0.012, 0.8 * d, 0.22, 0.030 * h)
        # far arm, trunk, head, near arm
        sh = (neck[0] + 0.012, neck[1] - 0.045)
        A2 = arm2 if arm2 is not None else ((sh[0] + 0.045, sh[1] - 0.18), (sh[0] + 0.075, sh[1] - 0.33))
        L([(sh[0], sh[1], -0.055, 0.037), (A2[0][0], A2[0][1], -0.06, 0.029), (A2[1][0], A2[1][1], -0.05, 0.022)], 0.0, body if sleeve > 0.6 else skin)
        s.ell(*P(A2[1][0] + 0.008, A2[1][1]), z - 0.05 * h, 0.026 * h, 0.024 * h, col=skin)
        hip = 0.50 + up
        L([(0.0, hip, 0, 0.080), (lean * 0.15, hip + 0.12, 0.004, 0.073), (lean * 0.26, hip + 0.215, 0.004, 0.084)], 0.03, body)
        L([(neck[0] - 0.056, neck[1] - 0.052, 0.0, 0.042), (neck[0], neck[1] - 0.030, 0.0, 0.050), (neck[0] + 0.056, neck[1] - 0.052, 0.0, 0.042)], 0.04, body)
        if sash is not None:                               # a cloth over one shoulder, the other stays bare
            L([(neck[0] - 0.05, neck[1] - 0.01, 0.075, 0.034 * wide), (lean * 0.2 + 0.01, hip + 0.15, 0.080, 0.045 * wide), (0.05, hip + 0.02, 0.070, 0.042 * wide)], 0.02, sash)
            L([(neck[0] - 0.07, neck[1] - 0.02, 0.03, 0.036 * wide), (lean * 0.1 - 0.06, hip + 0.10, 0.03, 0.050 * wide), (-0.03, hip - 0.02, 0.05, 0.056 * wide)], 0.02, sash)
        L([(neck[0], neck[1] - 0.02, 0.0, 0.034), (hd[0] - 0.004, hd[1] - 0.05, 0.0, 0.031)], 0.02, skin)
        hx, hy = P(*hd)
        r = 0.060 * h
        s.ell(hx, hy, z + 0.02 * h, r * 0.96, r * 1.22, r, k=0.012 * h, col=skin)
        if not back:
            s.ell(hx + d * r * 0.62, hy + r * 0.10, z + 0.055 * h, r * 0.26, r * 0.22, r * 0.25, k=0.010 * h, col=skin)          # nose
            s.ell(hx + d * r * 0.35, hy + r * 0.78, z + 0.035 * h, r * 0.42, r * 0.36, r * 0.40, k=0.012 * h, col=beard or skin)  # chin
            if beard:
                s.ell(hx + d * r * 0.30, hy + r * 1.05, z + 0.045 * h, r * 0.40, r * 0.55, r * 0.40, k=0.010 * h, col=beard)
            if r * PT.U > 6:
                s.tint(hx + d * r * 0.42, hy - r * 0.10, r * 0.13, r * 0.10, '#1c1210', 0.9)
                s.tint(hx + d * r * 0.40, hy - r * 0.32, r * 0.24, r * 0.07, '#241812', 0.7)
                s.tint(hx + d * r * 0.50, hy + r * 0.52, r * 0.20, r * 0.06, '#5a2c22', 0.7)
        if hat != 'bald' and back:
            s.ell(hx, hy - r * 0.16, z + 0.045 * h, r * 1.03, r * 1.20, r * 1.04, col=hair)
        elif hat != 'bald':
            s.ell(hx - d * 0.10 * r, hy - r * 0.62, z + 0.020 * h, r * 1.03, r * 0.80, r * 1.04, col=hair)
            s.ell(hx - d * 0.52 * r, hy - r * 0.10, z + 0.024 * h, r * 0.66, r * 1.00, r * 0.98, k=0.006 * h, col=hair)
        else:
            s.ell(hx - d * r * 0.18, hy + r * 0.12, z + 0.078 * h, r * 0.16, r * 0.26, r * 0.12, col=skin)
        if hat == 'bun':
            s.ell(hx - d * r * 1.05, hy + r * 0.18, z + 0.03 * h, r * 0.50, col=hair)
        elif hat == 'knot':
            s.ell(hx - d * r * 0.1, hy - r * 1.45, z + 0.03 * h, r * 0.46, r * 0.42, col=hair)
        elif hat == 'long':
            L([(hd[0] - 0.045, hd[1], 0.035, 0.040), (hd[0] - 0.065, hd[1] - 0.12, 0.045, 0.036), (hd[0] - 0.060, hd[1] - 0.24, 0.050, 0.016)], 0.01, hair)
        elif hat == 'turban':
            s.ell(hx - d * r * 0.10, hy - r * 0.62, z + 0.030 * h, r * 1.34, r * 0.66, r * 1.25, ang=-10 * d, col=hatc)
            s.ell(hx - d * r * 0.20, hy - r * 0.98, z + 0.035 * h, r * 1.02, r * 0.52, r * 1.05, ang=14 * d, k=0.006 * h, col=hatc)
            s.ell(hx + d * r * 0.42, hy - r * 1.05, z + 0.075 * h, r * 0.34, r * 0.32, r * 0.32, k=0.004 * h, col=hatc)
        elif hat == 'veil' and back:
            s.ell(hx, hy - r * 0.10, z + 0.080 * h, r * 1.16, r * 1.36, r * 1.10, col=hatc)
            s.skirt(hx, hy + r * 0.5, hy + 0.42 * h, r * 1.05, 0.135 * h, z + 0.07 * h, 0.9, hatc, 6, 0.09, 0.0, 0.4, 0.2, 0.02 * h)
        elif hat == 'veil':
            s.ell(hx - d * r * 0.30, hy - r * 0.14, z + 0.030 * h, r * 1.20, r * 1.34, r * 1.12, col=hatc)
            L([(hd[0] - 0.05, hd[1] - 0.02, 0.02, 0.050), (hd[0] - 0.07, hd[1] - 0.17, 0.02, 0.066), (hd[0] - 0.07, hd[1] - 0.34, 0.02, 0.058)], 0.02, hatc)
        elif hat == 'fur':                                 # Mongol hat: fur brim, pointed crown
            s.ell(hx, hy - r * 1.05, z + 0.02 * h, r * 0.86, r * 0.80, r * 0.8, k=0.004 * h, col=hatc)
            s.ell(hx, hy - r * 1.80, z + 0.02 * h, r * 0.24, r * 0.34, r * 0.24, k=0.012 * h, col=hatc)
            s.ell(hx, hy - r * 0.66, z + 0.030 * h, r * 1.30, r * 0.42, r * 1.25, col='#4a3422')
        elif hat == 'straw':
            s.ell(hx, hy - r * 0.62, z + 0.03 * h, r * 1.95, r * 0.40, r * 1.5, col=hatc)
            s.ell(hx, hy - r * 0.98, z + 0.05 * h, r * 0.86, r * 0.62, r * 0.85, k=0.01 * h, col=hatc)
        elif hat == 'cap':
            s.ell(hx - d * r * 0.05, hy - r * 0.55, z + 0.035 * h, r * 1.10, r * 0.86, r * 1.08, col=hatc)
        if hat == 'veil' and back:
            return P(0, 0.5)
        A = arm if arm is not None else ((sh[0] - 0.045, sh[1] - 0.17), (sh[0] + 0.010, sh[1] - 0.33))
        if sleeve > 0.6 or sleeve <= 0:
            L([(sh[0] - 0.02, sh[1] + 0.005, 0.070, 0.040), (A[0][0], A[0][1], 0.095, 0.031), (A[1][0], A[1][1], 0.105, 0.023)], 0.012, body if sleeve > 0 else skin)
        else:
            L([(sh[0] - 0.02, sh[1] + 0.005, 0.070, 0.034), (A[0][0], A[0][1], 0.095, 0.027), (A[1][0], A[1][1], 0.105, 0.021)], 0.012, skin)
            L([(sh[0] - 0.02, sh[1] + 0.005, 0.072, 0.043), (sh[0] - 0.02 + 0.6 * (A[0][0] - sh[0]), sh[1] + 0.6 * (A[0][1] - sh[1]), 0.090, 0.040)], 0.012, body)
        hx2, hy2 = P(*A[1])
        s.ell(hx2, hy2, z + 0.110 * h, 0.026 * h, 0.024 * h, 0.022 * h, col=skin)
        ux, uy = A[1][0] - A[0][0], A[1][1] - A[0][1]                                       # fingers and thumb
        q = math.hypot(ux, uy) or 1.0
        ux, uy = ux / q, uy / q
        L([(A[1][0], A[1][1], 0.112, 0.019), (A[1][0] + 0.042 * ux, A[1][1] + 0.042 * uy, 0.112, 0.013), (A[1][0] + 0.066 * ux, A[1][1] + 0.066 * uy, 0.108, 0.008)], 0.004, skin)
        L([(A[1][0], A[1][1], 0.120, 0.011), (A[1][0] + 0.024 * ux + 0.022 * abs(uy), A[1][1] + 0.024 * uy + 0.022 * abs(ux), 0.120, 0.008)], 0.004, skin)
        return hx2, hy2


def lions4(cl, cx, top, s, col='#dcb988', bow=0.022, z0=0.0, bold=False, one=False):
    """The lion capital of Ashoka's pillars, s high from the manes to the foot of the bell: four lions back to back (one looks at us, two are seen
    from the side), the drum with the wheel, a galloping horse and a bull, the bell of lotus leaves.  bold = fewer, larger curls and a larger face for small pictures.
    one = 1 or -1: only the lion that looks at us, sitting on his haunches (the feet at 0.555 s), his tail at the right or left."""
    dark, soft = darken(col, 0.80), darken(col, 0.18)

    g = [1.0]                                              # size of the face (about its middle)

    def at_(x, y):
        return cx + x * g[0] * s, top + (0.13 + (y - 0.13) * g[0]) * s

    def E(x, y, z, rx, ry, rz, ang=0.0, k=0.0, c=None):
        f = g[0] * s
        cl.ell(*at_(x, y), z0 + z * s, rx * f, ry * f, rz * f, ang, k * f, c)

    def J(pts, k=0.0, c=None, n=4):
        cl.limb([at_(a, b) + (z0 + e * s, q * g[0] * s) for (a, b, e, q) in pts], k * g[0] * s, c, n)

    def push(x, y, rx, ry, dz, ang=0.0):
        cl.push(*at_(x, y), rx * g[0] * s, ry * g[0] * s, dz * g[0] * s, ang)

    def tint(x, y, rx, ry, c, a):
        cl.tint(*at_(x, y), rx * g[0] * s, ry * g[0] * s, c, a)

    def on(x, y, other=0.0):
        return (cl.at(*at_(x, y), z0 + other * s) - z0) / s

    def lock(x, y, dx, dy, q, lift=0.004, curl=0.35):
        """one curl of a mane: thick in the middle, the tip turns aside"""
        z = on(x, y) + lift
        g = 1 if (x + 1e-6) * 7919 % 0.2 > 0.1 else -1
        J([(x - 0.1 * dx, y - 0.1 * dy, z, q * 0.60), (x + dx * 0.42, y + dy * 0.42, z + 0.35 * q, q * 0.98), (x + dx * 0.88, y + dy * 0.88, z + 0.15 * q, q * 0.62),
           (x + dx * 1.10 - g * curl * dy * 0.45, y + dy * 1.10 + g * curl * dx * 0.45, z, q * 0.22)], 0.0025, col, 4)

    # -- the drum: a wheel in the middle and at each side, animals between them
    R_ = 0.206

    def drum(X_, Y_):
        u, v = (X_ - cx) / s, (Y_ - top) / s
        a = np.sqrt(np.clip(1 - (u / R_) ** 2, 0, 1))
        v = v - bow * (1 - a)
        z = 0.90 * R_ * a - 0.03
        z = z + 0.008 * (np.exp(-((v - 0.563) / 0.008) ** 4) + np.exp(-((v - 0.690) / 0.010) ** 4)) - 0.003 * np.exp(-((v - 0.578) / 0.004) ** 2)
        ph = np.arcsin(np.clip(u / R_, -1, 1))
        for c in (0.0, -1.10, 1.10):
            du, dv = (ph - c) * R_, v - 0.628
            d, an = np.hypot(du, dv), np.arctan2(dv, du)
            z = z + 0.0085 * np.exp(-((d - 0.046) / 0.0060) ** 2) + 0.010 * np.exp(-(d / 0.0105) ** 4) + 0.0055 * np.clip(np.cos(16 * an) * 2.2, 0, 1) * (d < 0.044) * (d > 0.010)
        return np.where((np.abs(u) < R_) & (v > 0.552) & (v < 0.704), z0 + z * s, -9.0)
    # -- the bell
    TT, WW = cl.way([(0, 0.166), (0.05, 0.180), (0.10, 0.166), (0.14, 0.174), (0.18, 0.152), (0.30, 0.170), (0.50, 0.198), (0.70, 0.211), (0.86, 0.204), (0.95, 0.190), (1.0, 0.172)], 14).T

    def bell_(X_, Y_):
        u, v = (X_ - cx) / s, (Y_ - top) / s
        t0 = (v - 0.700) / 0.300
        w = np.interp(t0, TT, WW)
        a = np.sqrt(np.clip(1 - (u / w) ** 2, 0, 1))
        t = (v - bow * 0.9 * (1 - a) - 0.700) / 0.300
        w = np.interp(t, TT, WW)
        a = np.sqrt(np.clip(1 - (u / w) ** 2, 0, 1))
        q = np.arcsin(np.clip(u / w, -1, 1)) / (math.pi / 8)
        f = np.abs(q - np.round(q)) * 2                    # 0 on the rib of a leaf, 1 in the groove
        leaf = np.where(t > 0.18, 0.016 * (1 - f ** 2.6) + 0.004 * np.exp(-(f / 0.13) ** 2) - 0.012, 0.0045 * np.sin(q * 26 + t * 60) * (t < 0.12))
        z = 0.92 * w * a - 0.035 + leaf
        tip = 1.0 - 0.055 * np.clip((f - 0.35) / 0.65, 0, 1) ** 2
        return np.where((np.abs(u) < w) & (t > 0.0) & (t < tip), z0 + z * s, -9.0)
    if one:
        for d in (-1, 1):
            E(d * 0.110, 0.440, 0.010, 0.092, 0.110, 0.100, c=col)
            E(d * 0.150, 0.535, 0.075, 0.060, 0.026, 0.050, k=0.012, c=col)
            for i in range(3):
                E(d * (0.172 + 0.016 * i), 0.541, 0.108 - 0.012 * i, 0.012, 0.014, 0.014, k=0.002, c=col)
        J([(one * 0.150, 0.500, 0.00, 0.018), (one * 0.232, 0.470, 0.02, 0.0165), (one * 0.250, 0.385, 0.03, 0.0150), (one * 0.212, 0.315, 0.03, 0.0140), (one * 0.232, 0.262, 0.03, 0.0130)], 0.004, col)
        for (x, y, a, b) in ((0.232, 0.262, -0.030, -0.062), (0.234, 0.258, 0.010, -0.082), (0.236, 0.262, 0.044, -0.056)):                          # the tuft: three flames
            J([(one * x, y, 0.035, 0.012), (one * (x + 0.45 * a), y + 0.5 * b, 0.040, 0.020), (one * (x + a), y + b, 0.035, 0.004)], 0.004, col)
    else:
        cl.field(cx - 0.25 * s, top + 0.68 * s, cx + 0.25 * s, top + 1.04 * s, bell_, 0.0, col)
        cl.field(cx - 0.25 * s, top + 0.53 * s, cx + 0.25 * s, top + 0.74 * s, drum, 0.0, col)
    z = on(-0.105, 0.628) + 0.002 if not one else -99.0    # the galloping horse
    J([(-0.136, 0.632, z - 0.012, 0.014), (-0.110, 0.627, z, 0.0145), (-0.086, 0.626, z + 0.010, 0.014)], 0, col)
    J([(-0.086, 0.622, z + 0.010, 0.011), (-0.073, 0.602, z + 0.016, 0.0080), (-0.060, 0.607, z + 0.022, 0.0060)], 0.003, col)
    for (a, b, c_, d_) in ((-0.088, 0.634, -0.062, 0.646), (-0.092, 0.636, -0.071, 0.664), (-0.134, 0.638, -0.152, 0.654), (-0.130, 0.640, -0.141, 0.668)):
        J([(a, b, z + 0.4 * (a + 0.105), 0.0075), (c_, d_, z + 0.4 * (c_ + 0.105) - 0.002, 0.0046)], 0.002, col)
    J([(-0.146, 0.626, z - 0.016, 0.0060), (-0.160, 0.614, z - 0.028, 0.0042)], 0.002, col)
    z = on(0.105, 0.628) + 0.002 if not one else -99.0     # the bull
    J([(0.080, 0.625, z + 0.010, 0.0165), (0.108, 0.621, z, 0.0175), (0.130, 0.626, z - 0.012, 0.0140)], 0, col)
    E(0.122, 0.606, z - 0.006, 0.013, 0.010, 0.010, k=0.006, c=col)
    J([(0.130, 0.614, z - 0.010, 0.0120), (0.146, 0.622, z - 0.020, 0.0100), (0.156, 0.634, z - 0.028, 0.0070)], 0.004, col)
    J([(0.144, 0.611, z - 0.018, 0.0040), (0.157, 0.599, z - 0.026, 0.0026)], 0.0, col)
    for a in (0.076, 0.090, 0.124, 0.137):
        J([(a, 0.636, z - 0.45 * (a - 0.105), 0.0075), (a + 0.002, 0.665, z - 0.45 * (a - 0.105), 0.0052)], 0.002, col)
    # -- the lions at the sides
    for d in () if one else (-1, 1):
        E(d * 0.108, 0.345, -0.05, 0.100, 0.212, 0.11, c=col)
        E(d * 0.150, 0.320, -0.03, 0.074, 0.150, 0.085, k=0.04, c=col)
        J([(d * 0.176, 0.37, 0.010, 0.043), (d * 0.182, 0.45, 0.022, 0.031), (d * 0.176, 0.525, 0.022, 0.029)], 0.02, col)
        E(d * 0.198, 0.536, 0.030, 0.044, 0.023, 0.034, k=0.010, c=col)
        for i in range(3):
            E(d * (0.214 + 0.012 * i), 0.541 + 0.001 * i, 0.050 - 0.012 * i, 0.010, 0.013, 0.012, k=0.002, c=col)
        E(d * 0.142, 0.112, -0.005, 0.068, 0.070, 0.066, k=0.02, c=col)                            # skull
        E(d * 0.190, 0.176, -0.010, 0.038, 0.026, 0.018, c=dark)                                    # the open mouth
        J([(d * 0.150, 0.100, 0.012, 0.050), (d * 0.196, 0.114, 0.024, 0.041), (d * 0.232, 0.121, 0.024, 0.031)], 0.018, col)
        E(d * 0.254, 0.100, 0.024, 0.014, 0.013, 0.016, ang=d * 25, k=0.006, c=soft)
        E(d * 0.212, 0.147, 0.040, 0.033, 0.016, 0.022, ang=d * 4, k=0.012, c=col)
        J([(d * 0.142, 0.196, 0.012, 0.038), (d * 0.186, 0.214, 0.018, 0.024), (d * 0.222, 0.207, 0.020, 0.019)], 0.012, col)
        E(d * 0.222, 0.224, 0.018, 0.013, 0.016, 0.014, k=0.010, c=col)
        J([(d * 0.236, 0.148, 0.034, 0.0068), (d * 0.233, 0.172, 0.034, 0.0022)], 0, lighten(col, 0.4))
        J([(d * 0.217, 0.200, 0.030, 0.0058), (d * 0.218, 0.182, 0.030, 0.0020)], 0, lighten(col, 0.4))
        for i in range(3):                                                                           # whiskers cut into the lip
            push(d * (0.206 + 0.010 * i), (0.132 + 0.007 * i), 0.011, 0.0018, -0.0035, d * 12)
        J([(d * 0.158, 0.078, 0.036, 0.012), (d * 0.182, 0.076, 0.050, 0.015), (d * 0.204, 0.092, 0.050, 0.009)], 0.010, col)             # brow
        push(d * 0.187, 0.098, 0.015, 0.009, -0.014)
        E(d * 0.186, 0.099, on(d * 0.186, 0.099) - 0.004, 0.0115, 0.0090, 0.011, c=lighten(col, 0.1))
        tint(d * 0.188, 0.099, 0.0185, 0.0125, dark, 0.35)
        tint(d * 0.189, 0.099, 0.0080, 0.0080, dark, 1.0)
        for (x, y, dx, dy) in (((0.120, 0.056, -0.050, -0.006), (0.116, 0.096, -0.044, 0.030), (0.126, 0.146, -0.030, 0.052), (0.130, 0.192, -0.016, 0.056)) if bold else
                               ((0.136, 0.050, -0.044, -0.014), (0.106, 0.058, -0.040, 0.000), (0.130, 0.074, -0.044, 0.012),
                                (0.106, 0.092, -0.036, 0.026), (0.126, 0.112, -0.032, 0.036), (0.100, 0.130, -0.020, 0.042), (0.130, 0.150, -0.024, 0.042),
                                (0.108, 0.170, -0.012, 0.046), (0.136, 0.192, -0.014, 0.046))):
            lock(d * x, y, d * dx, dy, 0.0225 if bold else 0.0140, 0.010)
        for j, y in enumerate((0.242, 0.304, 0.366) if bold else (0.232, 0.270, 0.308, 0.346, 0.384)):
            for x in np.linspace(0.112, 0.206 - 0.006 * abs(j - 1.0), 3 if bold else 4) + (0.012 if j % 2 else 0.0):
                lock(d * x, y, d * (0.006 + 0.10 * (x - 0.13)), 0.070 if bold else 0.046, 0.0225 if bold else 0.0150, 0.004)
        E(d * 0.128, 0.058, 0.052, 0.019, 0.025, 0.014, ang=-d * 28, c=col)                          # ear
        push(d * 0.130, 0.060, 0.009, 0.013, -0.012, -d * 28)
    # -- the lion that looks at us
    E(0, 0.365, 0.02, 0.112, 0.200, 0.13, c=col)
    E(0, 0.215, 0.03, 0.128, 0.175, 0.12, k=0.03, c=col)
    for d in (-1, 1):
        J([(d * 0.062, 0.385, 0.125, 0.044), (d * 0.068, 0.455, 0.140, 0.031), (d * 0.067, 0.525, 0.142, 0.029)], 0.018, col)
        E(d * 0.069, 0.537, 0.165, 0.043, 0.024, 0.042, k=0.010, c=col)
        for i in range(4):
            E(d * 0.069 + (i - 1.5) * 0.0195, 0.545, 0.196 - 0.004 * abs(i - 1.5), 0.0105, 0.0135, 0.016, k=0.003, c=col)
    for a in np.linspace(-90, 270, 16 if bold else 25)[:-1]:                                        # rays of the mane, two rings
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        lock(0.092 * c, 0.122 + 0.098 * q, 0.050 * c, 0.050 * q, 0.0250 if bold else 0.0160, 0.004)
    for (y, n, w) in (((0.250, 5, 0.100), (0.312, 4, 0.084), (0.374, 3, 0.052)) if bold else
                      ((0.240, 7, 0.108), (0.276, 6, 0.100), (0.312, 7, 0.100), (0.350, 6, 0.084), (0.388, 5, 0.066), (0.424, 4, 0.046))):
        for x in np.linspace(-w, w, n):
            lock(x + 1e-4, y, 0.16 * x, 0.074 if bold else 0.050, 0.0255 if bold else 0.0168, 0.006)
    for a in np.linspace(-90, 270, 14 if bold else 21)[:-1]:
        c, q = math.cos(math.radians(a + 8)), math.sin(math.radians(a + 8))
        lock(0.066 * c, 0.122 + 0.074 * q, 0.046 * c, 0.046 * q, 0.0230 if bold else 0.0165, 0.012)
    g[0] = 1.14 if bold else 1.0
    E(0, 0.112, 0.120, 0.074, 0.078, 0.082, k=0.004, c=col)
    for d in (-1, 1):
        E(d * 0.046, 0.146, 0.158, 0.032, 0.036, 0.036, k=0.016, c=col)
    E(0, 0.196, 0.178, 0.041, 0.030, 0.012, c=dark)                                                 # the open mouth
    J([(0, 0.052, 0.180, 0.016), (0, 0.094, 0.208, 0.0185), (0, 0.130, 0.230, 0.0215)], 0.018, col)
    for d in (-1, 1):
        E(d * 0.023, 0.160, 0.222, 0.029, 0.0205, 0.026, ang=d * 14, k=0.007, c=col)
        J([(d * 0.047, 0.166, 0.186, 0.013), (d * 0.051, 0.194, 0.176, 0.011), (d * 0.036, 0.220, 0.186, 0.013)], 0.008, col)
    E(0, 0.226, 0.186, 0.037, 0.016, 0.030, k=0.009, c=col)
    E(0, 0.244, 0.182, 0.022, 0.018, 0.022, k=0.010, c=col)
    E(0, 0.207, 0.192, 0.020, 0.011, 0.012, c=darken(col, 0.35))                                   # tongue
    for d in (-1, 1):
        J([(d * 0.023, 0.176, 0.234, 0.0068), (d * 0.0215, 0.195, 0.230, 0.0022)], 0, lighten(col, 0.45))
        J([(d * 0.018, 0.216, 0.212, 0.0055), (d * 0.0185, 0.203, 0.212, 0.0020)], 0, lighten(col, 0.45))
    for d in (-1, 1):
        for i in range(3):
            push(d * (0.030 + 0.004 * i), (0.150 + 0.008 * i), 0.012, 0.0018, -0.0035, d * (24 - 8 * i))
    E(0, 0.140, 0.244, 0.0255, 0.0130, 0.015, k=0.003, c=soft)
    for d in (-1, 1):
        tint(d * 0.0100, 0.143, 0.0058, 0.0040, dark, 0.8)
        push(d * 0.036, 0.100, 0.019, 0.013, -0.022)
        z = on(d * 0.036, 0.101)
        E(d * 0.036, 0.101, z - 0.003, 0.0165, 0.0130, 0.014, c=lighten(col, 0.12))
        tint(d * 0.036, 0.101, 0.0240, 0.0165, dark, 0.40)
        tint(d * 0.035, 0.102, 0.0092, 0.0094, dark, 1.0)
        J([(d * 0.057, 0.106, z + 0.004, 0.0052), (d * 0.036, 0.0870, z + 0.012, 0.0062), (d * 0.015, 0.109, z + 0.008, 0.0050)], 0.002, col)
        J([(d * 0.060, 0.080, z + 0.012, 0.0110), (d * 0.034, 0.072, z + 0.024, 0.0130), (d * 0.012, 0.087, z + 0.030, 0.0095)], 0.008, col)
        E(d * 0.071, 0.050, 0.128, 0.0235, 0.0255, 0.018, ang=d * 25, c=col)
        push(d * 0.072, 0.052, 0.011, 0.013, -0.014)


def visage3(cl, x, y, r, skin='#d8a888', z0=0.0, eyes='open', iris='#5a4630', brow=None, lips=None, long_=1.0, ears=True, lobes=1.0, mt=None, smile=0.03, tone=0.55):
    """A human face that looks at us, modelled: (x, y) = between the eyes, r = half its width.  eyes 'open' or 'closed' (lowered lids)."""
    dark = darken(skin, tone)

    def E(a, b, c, rx, ry, rz, ang=0.0, k=0.0, col=None, m=None):
        cl.ell(x + a * r, y + b * long_ * r, z0 + c * r, rx * r, ry * long_ * r, rz * r, ang, k * r, col, mt if m is None else m)

    def J(pts, k=0.0, col=None, n=5, m=None):
        cl.limb([(x + a * r, y + b * long_ * r, z0 + c * r, q * r) for (a, b, c, q) in pts], k * r, col, n, mt=mt if m is None else m)

    def on(a, b):
        return (cl.at(x + a * r, y + b * long_ * r, z0) - z0) / r

    def push(a, b, rx, ry, dz, ang=0.0):
        cl.push(x + a * r, y + b * long_ * r, rx * r, ry * r, dz * r, ang)

    def tint(a, b, rx, ry, col, al, ang=0.0, soft=0.35):
        cl.tint(x + a * r, y + b * long_ * r, rx * r, ry * r, col, al, ang, soft)
    if ears:
        for d in (-1, 1):
            E(d * 0.985, 0.16, -0.12, 0.13, 0.30, 0.16, d * -8, 0, skin)
            if lobes > 1:
                J([(d * 0.99, 0.34, -0.10, 0.10), (d * 0.985, 0.34 + 0.30 * lobes, -0.10, 0.085)], 0.05, skin)
            push(d * 1.00, 0.12, 0.055, 0.17, -0.10)
    E(0, -0.42, -0.12, 0.99, 1.14, 0.98, col=skin)
    E(0, 0.26, 0.00, 0.90, 1.02, 0.88, k=0.25, col=skin)
    push(0, -0.62, 0.52, 0.30, 0.05)
    push(0, 1.05, 0.26, 0.20, 0.13)
    push(0, 0.80, 0.42, 0.26, 0.06)
    for d in (-1, 1):
        push(d * 0.54, 0.34, 0.27, 0.23, 0.085)
        push(d * 0.41, 0.03, 0.27, 0.15, -0.17)
        push(d * 0.66, 0.80, 0.20, 0.28, -0.07)
        push(d * 0.36, 0.62, 0.05, 0.17, -0.030, d * -28)                                             # fold from the nose to the corner of the mouth
        push(d * 0.80, -0.32, 0.14, 0.30, -0.06)
    z = on(0, -0.10)
    J([(0, -0.42, z - 0.19, 0.10), (0, -0.14, z - 0.075, 0.095), (0, 0.14, z + 0.010, 0.108), (0, 0.40, z + 0.090, 0.140)], 0.15, skin)              # nose
    E(0, 0.450, z + 0.095, 0.150, 0.115, 0.145, k=0.09, col=skin)
    for d in (-1, 1):
        E(d * 0.155, 0.485, z - 0.010, 0.105, 0.085, 0.120, k=0.085, col=skin)
        tint(d * 0.090, 0.562, 0.058, 0.030, dark, 0.80)
    for d in (-1, 1):
        z = on(d * 0.41, 0.04)
        if eyes == 'open':
            E(d * 0.41, 0.045, z - 0.045, 0.215, 0.135, 0.150, col='#f0e8dc', m=0.0)
            tint(d * 0.405, 0.040, 0.098, 0.100, iris, 1.0, soft=0.2)
            tint(d * 0.405, 0.040, 0.050, 0.052, '#120c0a', 1.0, soft=0.3)
            tint(d * 0.405 - 0.035, 0.000, 0.022, 0.022, '#ffffff', 1.0)
            tint(d * 0.410, -0.075, 0.220, 0.060, dark, 0.55, soft=0.8)
            J([(d * 0.64, 0.085, z + 0.02, 0.028), (d * 0.42, -0.085, z + 0.105, 0.040), (d * 0.185, 0.075, z + 0.045, 0.028)], 0.012, skin)
            J([(d * 0.63, 0.100, z + 0.02, 0.020), (d * 0.41, 0.185, z + 0.065, 0.028), (d * 0.200, 0.095, z + 0.045, 0.020)], 0.020, skin)
        else:                                                                                        # lowered lids, a fine line below
            E(d * 0.41, 0.030, z - 0.110, 0.300, 0.165, 0.215, d * 4, k=0.045, col=skin)
            for i in range(9):
                a = -1 + i / 4.0
                tint(d * 0.41 + 0.26 * a, 0.095 + 0.055 * (1 - a * a), 0.050, 0.026, dark, 0.90, soft=0.6)
                push(d * 0.41 + 0.26 * a, 0.095 + 0.055 * (1 - a * a), 0.045, 0.018, -0.026)
        zb = on(d * 0.42, -0.26)
        if eyes == 'open':
            for i in range(9):
                t = i / 8.0
                push(d * (0.12 + 0.66 * t), -0.165 - 0.115 * math.sin(math.pi * min(1.0, 0.18 + 0.72 * t)), 0.13, 0.060, 0.024, d * (-22 + 44 * t))
        else:                                                                                        # the high arched brows of a statue
            J([(d * 0.86, -0.07, on(d * 0.82, -0.08) - 0.030, 0.026), (d * 0.52, -0.330, zb - 0.014, 0.036), (d * 0.22, -0.225, zb + 0.004, 0.036), (d * 0.10, -0.020, on(d * 0.10, -0.02) - 0.020, 0.030)], 0.040, skin)
        if brow is not None:
            for i in range(9):
                t = i / 8.0
                tint(d * (0.14 + 0.60 * t), -0.185 - 0.115 * math.sin(math.pi * min(1.0, 0.25 + 0.72 * t)), 0.070, 0.038 * (1 - 0.45 * t), brow, 0.75, soft=0.7)
    lp = lips or mix(skin, '#a04a40', 0.45)
    z = on(0, 0.80)
    J([(-0.33, 0.795 - smile, z - 0.075, 0.026), (-0.12, 0.750, z + 0.020, 0.046), (0, 0.772, z + 0.030, 0.042), (0.12, 0.750, z + 0.020, 0.046), (0.33, 0.795 - smile, z - 0.075, 0.026)], 0.030, lp)
    J([(-0.26, 0.850 - 0.5 * smile, z - 0.050, 0.034), (0, 0.900, z + 0.030, 0.064), (0.26, 0.850 - 0.5 * smile, z - 0.050, 0.034)], 0.030, lp)
    for i in range(11):
        a = -1 + i / 5.0
        tint(0.33 * a, 0.820 - smile * a * a, 0.045, 0.017, dark, 0.85, soft=0.7)
        push(0.33 * a, 0.820 - smile * a * a, 0.045, 0.014, -0.020)
    push(0, 0.655, 0.045, 0.075, -0.030)
    push(0, 0.985, 0.20, 0.045, -0.035)
    return r


def curls3(cl, x, y, r, col, z0=0.0, mt=None, n=7, size=0.150):
    """the tight snail curls and the top-knot of a Buddha, for a face made with visage3"""
    P = lambda a, b: (x + a * r, y + b * r)
    cl.ell(x, y - 0.62 * r, z0 - 0.10 * r, 1.06 * r, 1.10 * r, 1.02 * r, k=0.0, col=darken(col, 0.35), mt=mt)
    cl.ell(x, y - 1.66 * r, z0 - 0.05 * r, 0.50 * r, 0.42 * r, 0.50 * r, k=0.10 * r, col=darken(col, 0.35), mt=mt)
    put = []                                                                                          # all places first, then the curls: they sit side by side, not on each other
    for j in range(n):
        b = -0.76 - size * j
        w = 1.03 * math.sqrt(max(0.0, 1 - ((b + 0.62) / 1.10) ** 2))
        k = max(3, int(round(math.pi * w / (size * 1.80))))
        for i in range(k + 1):
            a = math.sin(math.radians(-90 + 180 * (i + 0.5 * (j % 2)) / k)) * w
            if abs(a) < w * 1.001:
                f = math.sqrt(max(0.05, 1 - (a / max(w, 1e-3)) ** 2))
                px, py = P(a, b + 0.10 * (1 - f))
                put.append((px, py, cl.at(px, py, z0) - 0.035 * r, size * r * (0.45 + 0.55 * f), size * r * 0.95, size * 0.95 * r))
    for d in (-1, 1):                                                                                 # in front of the ears
        for j in range(4):
            px, py = P(d * (0.955 - 0.012 * j), -0.62 + 0.15 * j)
            put.append((px, py, cl.at(px, py, z0) - 0.03 * r, size * 0.55 * r, size * 0.90 * r, size * 0.9 * r))
    for (b, w, k) in ((-1.52, 0.46, 5), (-1.68, 0.48, 5), (-1.84, 0.40, 4), (-1.98, 0.22, 2)) if size < 0.17 else ((-1.55, 0.44, 4), (-1.75, 0.40, 3), (-1.93, 0.22, 2)):
        for i in range(k):
            a = -w + 2 * w * (i + 0.5) / k
            px, py = P(a, b)
            put.append((px, py, cl.at(px, py, z0) - 0.03 * r, size * 0.90 * r, size * 0.90 * r, size * 0.86 * r))
    for (px, py, z, rx, ry, rz) in put:
        cl.ell(px, py, z, rx, ry, rz, k=0.004 * r, col=col, mt=mt)


def strand3(cl, pts, w, col, k=0.0, wave=0.0, turns=2.0, ph=0.0, n=4, flat=1.0, mt=None):
    """a lock of hair along points (x, y, z): thick in the middle, waving"""
    F = Clay.way(pts, 8)
    m = len(F)
    out = []
    for i, q in enumerate(F):
        t = i / (m - 1.0)
        a, b = F[max(0, i - 1)], F[min(m - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        e = math.hypot(dx, dy) or 1.0
        s_ = wave * math.sin(turns * 2 * math.pi * t + ph) * t ** 0.6
        out.append((q[0] - dy / e * s_, q[1] + dx / e * s_, q[2], w * (0.35 + 0.65 * math.sin(math.pi * min(1.0, 0.16 + 0.84 * t)) ** 0.7)))
    cl.limb(out[::max(1, 8 // n)] + ([out[-1]] if (m - 1) % max(1, 8 // n) else []), k, col, 2, flat, mt)


def fingers3(cl, x, y, z, s, ang, side=1, skin='#d8a888', mt=None, curl=0.0, spread=0.10, k=0.12):
    """An open hand, palm towards us: (x, y) = middle of the palm, s = length of the hand, ang = direction of the fingers (0 = up, clockwise),
    side = where the thumb is (1 = right)."""
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    P = lambda a, b, c, q: (x + (a * ca + b * sa) * s, y + (a * sa - b * ca) * s, z + c * s, q * s)
    J = lambda pts, kk, n=4: cl.limb([P(*p) for p in pts], kk * s, skin, n, mt=mt)
    cl.ell(*P(0, -0.02, 0, 0)[:3], 0.215 * s, 0.245 * s, 0.120 * s, ang, 0, skin, mt)
    q = P(0, 0.10, 0, 0)
    cl.push(q[0], q[1], 0.20 * s, 0.07 * s, 0.022 * s, ang)
    for i, (a, l_) in enumerate(((-0.150, 0.37), (-0.050, 0.42), (0.052, 0.40), (0.150, 0.31))):
        a, e = a * side * -1, (a * side * -1) * (1 + 2.2 * spread)
        J([(a, 0.13, 0.03, 0.060), (a + 0.3 * (e - a), 0.13 + l_ * 0.55, 0.05 + 0.05 * curl, 0.053), (e, 0.13 + l_ * (1 - 0.25 * curl), 0.03 + 0.22 * curl, 0.040)], 0.035)
        for t in (0.46, 0.76):
            q = P(a + t * (e - a), 0.13 + l_ * t, 0, 0)
            cl.push(q[0], q[1], 0.050 * s, 0.010 * s, -0.012 * s, ang)
    J([(side * 0.12, -0.12, 0.06, 0.085), (side * 0.235, 0.02, 0.10, 0.066), (side * 0.275, 0.18, 0.10, 0.046)], 0.06)
    q = P(side * -0.05, -0.05, 0, 0)
    cl.push(q[0], q[1], 0.09 * s, 0.11 * s, -0.035 * s, ang)


def strokes3(segs, w):
    """many thin strokes ((x0, y0), (x1, y1)) as one mask of the whole picture"""
    m = np.zeros((PT.H, PT.W), np.uint8)
    q = lambda p: (int(round((PT.X0 + p[0] * PT.U) * 8)), int(round(p[1] * PT.U * 8)))
    for (a, b) in segs:
        cv2.line(m, q(a), q(b), 255, max(1, int(round(w * PT.U))), cv2.LINE_AA, 3)
    return LT.gauss(m.astype(np.float32) / 255.0, 0.5 * PT.U / 960.0)


def dots3(cv, L):
    """many small round spots (x, y, rx, ry, colour), painted directly (quick)"""
    im = cv._own()
    for (x, y, rx, ry, col) in L:
        cv2.ellipse(im, (int((PT.X0 + x * PT.U) * 16), int(y * PT.U * 16)), (max(8, int(rx * PT.U * 16)), max(8, int(ry * PT.U * 16))), 0, 0, 360, tuple(float(t) for t in PT.C(col)), -1, cv2.LINE_8, 4)


def firs3(cv, L, seed=3, haze='#c4d6de', share=0.0):
    """a wood of firs (x, base, height, colour): tiers of hanging boughs with a lit side, painted directly (quick)"""
    r = np.random.default_rng(seed)
    im = cv._own()

    def pol(pts, c):
        q = np.round(np.array([[(PT.X0 + x * PT.U) * 8, y * PT.U * 8] for (x, y) in pts])).astype(np.int32)
        cv2.fillPoly(im, [q], tuple(float(t) for t in c), cv2.LINE_8, 3)
    for (x, y, s, leaf) in L:
        t_ = lambda c, d: PT.C(c) * d + (PT.C(haze) - PT.C(c) * d) * share
        pol([(x - 0.018 * s, y), (x + 0.018 * s, y), (x + 0.010 * s, y - 0.3 * s), (x - 0.010 * s, y - 0.3 * s)], t_('#6a4c36', 0.9))
        n = 8
        for j in range(n):
            t = j / n
            w = 0.265 * s * (1 - t) ** 0.88 * (0.90 + 0.20 * r.random())
            yb, yt = y - s * (0.085 + 0.80 * t), y - s * min(1.0, 0.34 + 0.80 * t)
            m = 9
            low = [(x - w + 2 * w * i / m, yb - 0.045 * s * (1 - abs(2.0 * i / m - 1)) * 0 + (0.030 if i % 2 else -0.012) * s * (0.6 + 0.8 * r.random()) - 0.030 * s * abs(2.0 * i / m - 1) ** 2 * -0.6) for i in range(m + 1)]
            d = 0.80 + 0.25 * t
            pol([(x, yt)] + low, t_(leaf, 0.58 * d))
            k = 4
            pol([(x, yt)] + low[:k] + [(x - 0.16 * w, yb - 0.075 * s)], t_(leaf, 1.12 * d))
            pol([(x, yt), low[0], low[1], (x - 0.42 * w, yb - 0.085 * s)], t_(leaf, 1.42 * d))


def dusk3(cv, pts, a=0.35, soft=0.006):
    """a cast shadow on the ground: polygon, soft edge"""
    cv.mul(PT.blur(PT.poly(pts), soft), a)


def lean3(cv, x, base, w, l, slope=0.30, a=0.35, soft=0.006):
    """the long shadow of something w wide that stands at (x, base): it falls l to the side and slope * |l| towards us"""
    dusk3(cv, [(x - w, base - 0.35 * w), (x + w, base - 0.35 * w), (x + w * 0.9 + l, base + slope * abs(l)), (x - w * 0.9 + l, base + slope * abs(l) + 0.4 * w)], a, soft)


def shaft3(cl, x, y0, y1, w0, w1, col='#dcb988', z0=0.0):
    """the round shaft of a pillar, w0 / w1 = half its width at the top and at the foot"""
    def fn(X_, Y_):
        w = w0 + (w1 - w0) * np.clip((Y_ - y0) / (y1 - y0), 0, 1)
        u = (X_ - x) / w
        c = np.sqrt(np.clip(1 - u * u, 0, 1))
        return np.where((np.abs(u) < 1) & (Y_ > y0) & (Y_ < y1 + 0.22 * w * c), z0 + 0.95 * w * c, -9.0)
    q = max(w0, w1)
    cl.field(x - q, y0, x + q, y1 + 0.3 * q, fn, 0.0, col)


def marks3(x, y0, y1, w0, w1, ya, yb, dy, seed=3, h=0.62):
    """rows of small invented signs round a shaft (see shaft3) between ya and yb"""
    arc_ = lambda x_, y_, r_, a0, a1, n=8: [(x_ + r_ * math.cos(math.radians(a0 + (a1 - a0) * i / n)), y_ + r_ * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    chain = lambda q: [q[i] + q[i + 1] for i in range(len(q) - 1)]
    G = (chain(arc_(0, 0, 0.62, 0, 360)), chain(arc_(0, -0.45, 0.45, 0, 360)) + [(0, 0.0, 0, 1)], [(0, -0.8, 0, 0.8), (-0.7, 0, 0.7, 0)], chain([(-0.6, 0.9), (0, -0.7), (0.6, 0.9)]),
         [(-0.7, 0.8, 0.7, 0.8), (0, -0.8, 0, 0.8)], chain(arc_(0, 0.1, 0.70, 180, 360)) + [(0, 0.1, 0, 0.9)], chain(arc_(0, -0.2, 0.60, 0, 180)) + chain(arc_(0, 0.62, 0.10, 0, 360, 4)),
         chain(arc_(0, -0.42, 0.42, 200, 450)) + chain(arc_(0, 0.42, 0.42, 270, 20)), [(0, -0.9, 0, 0.9), (-0.55, -0.35, -0.55, 0.35), (0.55, -0.35, 0.55, 0.35)],
         chain(arc_(-0.45, -0.5, 0.12, 0, 360, 4)) + chain(arc_(0.45, -0.5, 0.12, 0, 360, 4)) + chain(arc_(0, 0.5, 0.12, 0, 360, 4)), chain(arc_(0.1, 0, 0.6, 60, 300)) + [(-0.5, 0, 0.6, 0)])
    r = np.random.default_rng(seed)
    out = []
    y = ya
    while y < yb:
        w = w0 + (w1 - w0) * (y - y0) / (y1 - y0)
        a = -1.20 + 0.08 * r.random()
        while a < 1.18:
            for (p, q, u, v) in G[int(r.integers(len(G)))]:
                f = 0.50 * h * dy
                sag = 0.10 * w * math.cos(a)
                out.append(((x + w * math.sin(a + p * f * 0.62 / w), y + q * f + sag), (x + w * math.sin(a + u * f * 0.62 / w), y + v * f + sag)))
            a += (1.05 if r.random() < 0.85 else 1.7) * h * dy / w
        y += dy
    return out


def hound3(cl, x, base, h, d=1, col='#a8703c', z0=0.0):
    """A village dog that sits and listens."""
    dk = darken(col, 0.35)

    def J(pts, k=0.0, c=None, n=4):
        cl.limb([(x + d * a * h, base - b * h, z0 + e * h, q * h) for (a, b, e, q) in pts], k * h, c, n)
    J([(-0.30, 0.06, -0.02, 0.040), (-0.52, 0.08, 0.0, 0.035), (-0.62, 0.22, 0.0, 0.020)], 0.0, dk)
    J([(-0.16, 0.22, 0.0, 0.200), (-0.02, 0.46, 0.0, 0.165), (0.10, 0.66, 0.0, 0.120)], 0.0, col)
    J([(0.12, 0.50, -0.05, 0.065), (0.17, 0.25, -0.05, 0.045), (0.16, 0.03, -0.05, 0.040)], 0.02, dk)
    J([(-0.20, 0.20, 0.10, 0.130), (0.00, 0.10, 0.12, 0.080), (0.10, 0.04, 0.12, 0.050)], 0.04, col)
    J([(0.08, 0.52, 0.08, 0.075), (0.12, 0.26, 0.09, 0.048), (0.13, 0.04, 0.09, 0.042)], 0.03, col)
    J([(0.10, 0.70, 0.02, 0.110), (0.16, 0.84, 0.03, 0.115)], 0.04, col)
    J([(0.18, 0.86, 0.04, 0.100), (0.32, 0.88, 0.05, 0.060), (0.42, 0.89, 0.05, 0.044)], 0.03, col)
    cl.ell(x + d * 0.46 * h, base - 0.905 * h, z0 + 0.06 * h, 0.028 * h, col='#1a1210')
    J([(0.08, 0.92, 0.10, 0.045), (0.03, 0.98, 0.10, 0.035), (0.00, 0.86, 0.12, 0.026)], 0.01, dk)
    cl.tint(x + d * 0.24 * h, base - 0.905 * h, 0.020 * h, 0.018 * h, '#120c0a', 0.95)


def bar3(cl, x0, y0, x1, y1, w0, w1, col, z0=0.0, square=False, k=0.0):
    """a round (or squared) beam with sawn ends from (x0, y0) to (x1, y1), w0 / w1 = half its width"""
    n = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / n, (y1 - y0) / n

    def fn(X_, Y_):
        t = ((X_ - x0) * ux + (Y_ - y0) * uy) / n
        w = w0 + (w1 - w0) * np.clip(t, 0, 1)
        u = ((Y_ - y0) * ux - (X_ - x0) * uy) / w
        c = np.sqrt(np.clip(1 - u * u, 0, 1)) if not square else np.clip((1 - np.abs(u)) / 0.22, 0, 1) ** 0.5 * 0.55 + 0.25
        return np.where((np.abs(u) < 1) & (t > 0) & (t < 1), z0 + w * c, -9.0)
    q = max(w0, w1)
    cl.field(min(x0, x1) - q, min(y0, y1) - q, max(x0, x1) + q, max(y0, y1) + q, fn, k, col)


def rope3(cl, pts, w, col='#cdab74', sag=0.0, z0=0.0, n=10):
    """a laid rope through points (x, y); sag = how far each piece hangs through"""
    out = []
    for (a, b) in zip(pts[:-1], pts[1:]):
        L_ = math.hypot(b[0] - a[0], b[1] - a[1])
        for i in range(n):
            t = i / n
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + 4 * sag * L_ * t * (1 - t), z0, w))
    out.append((pts[-1][0], pts[-1][1], z0, w))
    cl.limb(out, 0, col, 1)


def wrap3(cl, x, y, ux, uy, w, r, col='#cdab74', turns=3, z0=0.0):
    """turns of rope round a beam: (x, y) on its axis, (ux, uy) = its direction, w = half its width"""
    for i in range(turns):
        a, b = x + ux * r * 1.8 * (i - (turns - 1) / 2), y + uy * r * 1.8 * (i - (turns - 1) / 2)
        cl.limb([(a - uy * w * 1.04 * math.sin(f), b + ux * w * 1.04 * math.sin(f), z0 + w * math.cos(f), r) for f in np.linspace(-1.5, 1.5, 9)], 0, col, 2)


def heap3(cl, x, base, rx, ry, col, seed=1, rough=0.10, z0=0.0, top=None):
    """a heap of earth or stones with a broken surface"""
    ph = np.random.default_rng(seed).random(2)
    a, b = KS.tile(1.5, 93), KS.tile(1.0, 94)

    def fn(X_, Y_):
        u, v = (X_ - x) / rx, (base - Y_) / ry
        n_ = KS.samp(a, X_ * 0.9 / max(ry, 0.02) * 0.06 + ph[0], Y_ * 0.9 / max(ry, 0.02) * 0.06 + ph[1])
        m_ = KS.samp(b, X_ * 1.6 + ph[1], Y_ * 1.6 + ph[0])
        q = 1 - np.abs(u) ** 2.2 - np.clip(v, 0, 9) ** 1.8 - np.clip(-v, 0, 9) ** 2 * 4 + rough * n_
        return np.where(q > 0, z0 + 0.8 * ry * np.sqrt(np.clip(q, 0, 2)) + 0.10 * ry * n_ + 0.03 * ry * m_, -9.0)
    cl.field(x - 1.25 * rx, base - 1.4 * ry, x + 1.25 * rx, base + 0.6 * ry, fn, 0.0, col)


def figtree3(cv, x, base, s, leaf='#4f7a34', bark='#7a624c', seed=7, haze=None, st=None):
    """A banyan: a bundle of trunks, wide arms, roots that hang down from the arms, a broad crown.  s = its height."""
    st = st or {}
    r = np.random.default_rng(seed)
    P = lambda a, b: (x + a * s, base - b * s)
    back = [(P(-0.62 + 1.24 * r.random(), 0) [0], base - s * (0.66 + 0.22 * r.random()), s * (0.085 + 0.05 * r.random()), 0.3 * r.random()) for _ in range(20)]
    KS.crown(cv, back, darken(leaf, 0.35), seed + 1, 0.36, 0.60, 0.16)
    t = Clay(x - 0.85 * s, base - 1.0 * s, x + 0.85 * s, base + 0.06 * s, bark)
    hang = [(-0.60, 0.70), (-0.50, 0.68), (-0.42, 0.67), (-0.33, 0.64), (0.31, 0.64), (0.40, 0.66), (0.47, 0.68), (0.58, 0.70), (0.64, 0.72), (-0.25, 0.62), (0.24, 0.62)]
    for i, (a, b) in enumerate(hang):
        q = 0.006 + 0.010 * (i % 3 == 0)
        e = 0.0 if i % 3 == 0 else 0.10 + 0.32 * r.random()
        t.limb([P(a, b) + (-0.02 * s, q * s), P(a + 0.012 * (r.random() - 0.5), (b + e) / 2) + (-0.02 * s, q * s * 0.8), P(a + 0.02 * (r.random() - 0.5), e) + (-0.02 * s, q * s * (1.3 if e == 0 else 0.4))], 0, darken(bark, 0.12), 3)
    for (a, b, u, v, q) in ((-0.10, 0.44, -0.62, 0.74, 0.045), (0.10, 0.44, 0.62, 0.74, 0.045), (-0.04, 0.46, -0.30, 0.82, 0.040), (0.05, 0.46, 0.26, 0.84, 0.040)):
        t.limb([P(a, b) + (0.02 * s, q * s), P(0.55 * a + 0.45 * u, 0.42 * b + 0.58 * v) + (0.02 * s, 0.8 * q * s), P(u, v) + (0, 0.4 * q * s)], 0.02 * s)
    for (a, q, l_) in ((-0.115, 0.050, -0.05), (-0.045, 0.070, 0.0), (0.040, 0.066, 0.01), (0.110, 0.046, 0.05), (0.0, 0.055, 0.0)):
        t.limb([P(a * 1.5, -0.01) + (0.0, q * 1.35 * s), P(a, 0.12) + (0.02 * s, q * s), P(a * 0.75 + 0.3 * l_, 0.32) + (0.02 * s, 0.85 * q * s), P(a * 1.2 + l_, 0.50) + (0.0, 0.8 * q * s)], 0.022 * s)
    t.wave(lambda X_, Y_: 0.008 * s * np.sin(X_ / s * 150 + 5 * KS.samp(KS.tile(1.6, 91), X_ / s * 0.4, Y_ / s * 0.15)))
    t.fire(cv, line=0.35, haze=haze, **st)
    front = [(x + s * (-0.66 + 1.32 * r.random()), base - s * (0.76 + 0.20 * r.random() ** 1.5), s * (0.080 + 0.055 * r.random()), r.random()) for _ in range(34)]
    front = [(a, b + 0.35 * abs(a - x) ** 2 / s, c, d) for (a, b, c, d) in front]
    KS.crown(cv, front, leaf, seed + 2, 0.36, 0.58, 0.34)

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)


# ===================================================================================== own motifs (kit candidates)
def ends():
    """x of the picture's left / right edge with a little overdraw (central square in icon mode, full width in splash)."""
    return (-0.05, 1.05) if ICON else (XMIN - 0.05, XMAX + 0.05)


def ea_roof(cv, cx, y, w, h, col='#4a4e54', ridge=0.6, tip=0.03, lift=0.5, under='#2a2220', ridgec=None, lines_=True):
    """An East Asian tiled roof (or eave band) in front view: lower edge at y, w wide, h tall, the corners swept up by
    `lift` * h and out by `tip`; `ridge` = ridge length as a share of w (small = pointed hip roof)."""
    L, R = cx - w / 2, cx + w / 2
    lt, rt = (L - tip, y - h * lift), (R + tip, y - h * lift)
    bot = bez(lt, (cx - w * 0.30, y + h * 0.12), (cx, y + h * 0.02), 10) + bez((cx, y + h * 0.02), (cx + w * 0.30, y + h * 0.12), rt, 10)[1:]
    top = bez(rt, (R - w * 0.05, y - h * 0.62), (cx + w * ridge / 2, y - h), 8)[1:] + bez((cx - w * ridge / 2, y - h), (L + w * 0.05, y - h * 0.62), lt, 8)[:-1]
    m = poly(bot + top)
    if under:
        D(cv, rect(L + w * 0.08, y - h * 0.1, R - w * 0.08, y + h * 0.30), under, depth=-1)
    S(cv, m, vgrad(lighten(col, 0.18), darken(col, 0.25), y - h, y), bv=0.01, gl=0.3, sh=0.35)
    if lines_:
        cv.over(darken(col, 0.35), lines([((cx + t * w * 0.5, y + h * 0.1), (cx + t * w * max(ridge, 0.1) * 0.5, y - h)) for t in np.linspace(-0.92, 0.92, 13)],
                                         mw(0.006, 0.0025)) * m * 0.45)
    if ridge > 0.12:
        D(cv, line([(cx - w * ridge / 2, y - h), (cx + w * ridge / 2, y - h)], mw(0.016, 0.007)), ridgec or darken(col, 0.3))
    return m


def parch(x0, x1, ys, bottom, k=0.72):
    """Pointed (two-centred) arch opening: springing line ys, span x0..x1, down to bottom."""
    w = x1 - x0
    r = k * w
    return union(inter(ell(x0 + r, ys, r), ell(x1 - r, ys, r)) * band(-9, ys + 0.002), rect(x0, ys, x1, bottom))


def reflect(cv, wl, a=0.42, tint='#2a5a7a', y1=1.0, ripple=1.5):
    """Mirror everything above the water line wl into the water below it (blend a), with a slight ripple."""
    H = cv.img.shape[0]
    rw = int(round(wl * (H - 1)))
    n = min(rw, int(round(y1 * (H - 1))) - rw)
    if n <= 2:
        return
    src = cv.img[rw - n:rw][::-1].copy()
    k = np.arange(n)
    for i in range(n):
        sft = int(round(ripple * math.sin(k[i] * 0.55) * (1 + i / max(1, n))))
        if sft:
            src[i] = np.roll(src[i], sft, axis=0)
    t = np.array(C(tint), np.float32) if not isinstance(tint, np.ndarray) else tint
    fade = np.linspace(1.0, 0.45, n)[:, None, None]
    dst = cv.img[rw + 1:rw + 1 + n]
    cv.img[rw + 1:rw + 1 + n] = dst * (1 - a * fade) + (src * 0.75 + t * 0.25) * a * fade


def karst(cv, x, base, w, h, col, sh=0.15, skew=None):
    """A karst tower hill: steep, slightly bulging flanks rising to a narrow, lopsided rounded crown."""
    k = skew if skew is not None else (cv.rng.random() - 0.5) * 0.5
    side = [(x - w * 0.5, base + 0.01), (x - w * 0.44, base - h * 0.30), (x - w * 0.36, base - h * 0.62), (x - w * (0.26 - k * 0.2), base - h * 0.86),
            (x - w * (0.10 - k * 0.3), base - h), (x + w * (0.08 + k * 0.3), base - h * 0.98), (x + w * (0.24 + k * 0.1), base - h * 0.84),
            (x + w * 0.34, base - h * 0.58), (x + w * 0.42, base - h * 0.28), (x + w * 0.5, base + 0.01)]
    m = poly(bez(side[0], side[1], side[2], 6) + bez(side[2], side[3], side[4], 6)[1:] + bez(side[4], (x + k * w * 0.2, base - h * 1.04), side[5], 6)[1:] +
             bez(side[5], side[6], side[7], 6)[1:] + bez(side[7], side[8], side[9], 6)[1:])
    S(cv, m, hgrad(lighten(col, 0.18), darken(col, 0.30), x - w * 0.5, x + w * 0.5), bv=0.008, gl=0.0, sh=sh, ol=0.4)
    cv.mul(m * np.clip((noise(cv.rng, 26, 2) - 0.42) * 2.0, 0, 1), 0.30)          # scrub on the limestone
    cv.over(darken(col, 0.4), lines([((x + dx * w * 0.3, base - h * 0.75), (x + dx * w * 0.36, base)) for dx in (-0.8, 0.2, 0.9)], mw(0.006, 0.0025)) * m * 0.35)
    return m


def birch(cv, x, base, h, w=0.018, lean=0.0, leaf=None):
    """A birch: white trunk with dark bark marks; bare twigs (leaf=None) or a light crown."""
    m = taper([(x, base), (x + lean, base - h)], w, w * 0.45)
    if leaf:
        cv.over(leaf, blur(ells([(x + lean + dx * h * 0.12, base - h * (0.8 + dy * 0.12), h * 0.12, h * 0.1) for dx, dy in ((-1, 0), (1, 0.3), (0, -0.6), (-0.6, 0.9), (0.7, 1.1))]), 0.006) * 0.9)
    else:
        tw = []
        for i in range(5):
            t = 0.55 + 0.09 * i
            bx, by = x + lean * t, base - h * t
            s = 1 if i % 2 else -1
            tw.append([(bx, by), (bx + s * h * 0.10, by - h * 0.10), (bx + s * h * 0.13, by - h * 0.18)])
        cv.over('#4a3a34', lines(tw, mw(0.007, 0.0025)) * 0.85)
    S(cv, m, '#eeeae2', bv=0.004, gl=0.3, sh=0.25, ol=0.5)
    n = max(3, int(h / 0.035))
    segs = []
    for i in range(n):
        t = (i + 0.3 + 0.4 * cv.rng.random()) / n
        yy, xx = base - h * t, x + lean * t
        segs.append(((xx - w * 0.5, yy), (xx + w * 0.05, yy - 0.004)))
    cv.over('#2a2420', lines(segs, mw(0.008, 0.003)) * m * 0.9)


def willow(cv, x, base, s, leaf='#8ab84a'):
    S(cv, taper([(x, base), (x + s * 0.05, base - s * 0.55)], s * 0.08, s * 0.04), '#5a4a32', bv=0.004, sh=0.2)
    crown = union(ell(x, base - s * 0.70, s * 0.30, s * 0.18), ell(x + s * 0.12, base - s * 0.62, s * 0.2, s * 0.14))
    S(cv, crown, leaf, bv=0.02, gl=0.15, sh=0.2, ol=0.35)
    st = [[(x + dx * s, base - s * 0.62), (x + dx * s * 1.1, base - s * 0.35), (x + dx * s * 1.15, base - s * 0.12)] for dx in np.linspace(-0.3, 0.32, 9)]
    S(cv, lines(st, mw(0.014, 0.006)), darken(leaf, 0.08), bv=0.004, gl=0.1, sh=0.1, ol=0.3)


def lion(cv, cx, base, s, d=1, col='#d8dce4', mane=None):
    """A seated lion in profile (statue or automaton), facing d."""
    mane = mane or darken(col, 0.12)
    S(cv, ell(cx - d * s * 0.12, base - s * 0.22, s * 0.24, s * 0.20), col, bv=s * 0.08, gl=0.6, sh=0.35)       # haunch
    S(cv, union(rect(cx + d * s * 0.06 - s * 0.05, base - s * 0.40, cx + d * s * 0.06 + s * 0.05, base),
                rect(cx + d * s * 0.18 - s * 0.045, base - s * 0.40, cx + d * s * 0.18 + s * 0.045, base)), col, bv=s * 0.03, gl=0.5, sh=0.3)
    S(cv, poly([(cx - d * s * 0.2, base - s * 0.34), (cx + d * s * 0.16, base - s * 0.62), (cx + d * s * 0.26, base - s * 0.36), (cx, base - s * 0.12)]), col, bv=s * 0.06, gl=0.5, sh=0.2)
    S(cv, ell(cx + d * s * 0.17, base - s * 0.66, s * 0.17, s * 0.16), mane, bv=s * 0.07, gl=0.5, sh=0.3)       # mane
    S(cv, ell(cx + d * s * 0.27, base - s * 0.64, s * 0.09, s * 0.08), col, bv=s * 0.04, gl=0.6, sh=0.1)       # face
    S(cv, line([(cx - d * s * 0.32, base - s * 0.1), (cx - d * s * 0.42, base - s * 0.34), (cx - d * s * 0.36, base - s * 0.44)], s * 0.04), col, bv=0.004, gl=0.4, sh=0.2)


def kneel_pose():
    """A figure kneeling / sitting on its heels at a low desk, arms forward (body units)."""
    return dict(h=(0.04, 0.64), n=(0.02, 0.53), p=(-0.03, 0.22), l1=[(0.17, 0.12), (-0.04, 0.02)], l2=[(0.15, 0.10), (-0.06, 0.02)],
                a1=[(0.12, 0.40), (0.25, 0.34)], a2=[(0.10, 0.42), (0.22, 0.38)])


def tophat(cv, P, s, col='#1a1a1e'):
    hx, hy = P['h']
    S(cv, union(rect(hx - s * 0.05, hy - s * 0.2, hx + s * 0.05, hy - s * 0.05), rect(hx - s * 0.08, hy - s * 0.07, hx + s * 0.08, hy - s * 0.045)),
      col, bv=s * 0.015, gl=0.4, sh=0)


def locomotive(cv, cx, rail, L, d=1, col='#22242a', wheelc='#a8281e', trim='#c8a040', smoke=True):
    """A steam locomotive in side view, front towards d; L = length; rail = rail height (wheels stand on it)."""
    def X(u):
        return cx + d * u * L

    def Y(v):
        return rail - v * L

    def R(u0, v0, u1, v1):
        return rect(min(X(u0), X(u1)), Y(max(v0, v1)), max(X(u0), X(u1)), Y(min(v0, v1)))
    if smoke:
        puffs(cv, [(X(0.38 - 0.16 * i), Y(0.50 + 0.07 * i), L * (0.06 + 0.035 * i)) for i in range(6)], col='#eeeeec', a=0.9)
    for u in (-0.16, 0.0, 0.16):
        wheel(cv, X(u), Y(0.075), 0.074 * L, col=wheelc, spokes=10)
    wheel(cv, X(0.34), Y(0.045), 0.044 * L, col=wheelc, spokes=8)
    S(cv, R(-0.46, 0.13, 0.44, 0.16), darken(col, 0.1), bv=0.004, sh=0.3)
    S(cv, R(-0.22, 0.155, 0.36, 0.30), vgrad(lighten(col, 0.3), darken(col, 0.2), Y(0.30), Y(0.155)), bv=0.02, gl=0.7, sh=0.3)
    S(cv, R(0.33, 0.145, 0.43, 0.31), darken(col, 0.1), bv=0.012, gl=0.5, sh=0.3)
    D(cv, union(*[R(u, 0.155, u + 0.014, 0.30) for u in (-0.05, 0.12, 0.27)]), trim)
    S(cv, union(R(0.36, 0.30, 0.40, 0.42), R(0.35, 0.405, 0.41, 0.435)), col, bv=0.006, gl=0.5, sh=0.3)
    S(cv, ell(X(0.13), Y(0.305), 0.036 * L, 0.032 * L) * band(-9, Y(0.30)), trim, bv=0.01, gl=0.7, sh=0.2)
    S(cv, R(-0.46, 0.13, -0.22, 0.40), col, bv=0.008, gl=0.4, sh=0.3)
    S(cv, R(-0.49, 0.39, -0.20, 0.425), darken(col, 0.25), bv=0.006, gl=0.4, sh=0.3)
    D(cv, R(-0.40, 0.27, -0.29, 0.35), '#ffd890')
    S(cv, poly([(X(0.43), Y(0.13)), (X(0.51), Y(0.005)), (X(0.40), Y(0.005))]), wheelc, bv=0.006, gl=0.3, sh=0.3)
    glowdot(cv, X(0.44), Y(0.28), 0.018 * L, '#fff2c0', 0.8)
    thin(cv, line([(X(-0.16), Y(0.06)), (X(0.16), Y(0.06)), (X(0.30), Y(0.14))], mw(0.014, 0.006)), '#c8ccd2', sh=0.2)


def tender(cv, cx, rail, L, col='#22242a', wheelc='#a8281e'):
    for u in (-0.28, 0.0, 0.28):
        wheel(cv, cx + u * L, rail - 0.12 * L, 0.11 * L, col=wheelc, spokes=8)
    S(cv, rect(cx - 0.5 * L, rail - 0.62 * L, cx + 0.5 * L, rail - 0.2 * L), vgrad(lighten(col, 0.2), darken(col, 0.2), rail - 0.62 * L, rail - 0.2 * L), bv=0.01, gl=0.4, sh=0.3)
    S(cv, ell(cx, rail - 0.62 * L, 0.42 * L, 0.08 * L) * band(-9, rail - 0.62 * L), '#2a2a2a', bv=0.01, gl=0.2, sh=0.1)


def carriage(cv, cx, rail, L, col='#3a5a3a', roof='#5a5a5a', lit=False):
    for u in (-0.36, -0.24, 0.24, 0.36):
        wheel(cv, cx + u * L, rail - 0.06 * L, 0.055 * L, col='#2a2a2a', spokes=6)
    S(cv, rrect(cx - 0.5 * L, rail - 0.36 * L, cx + 0.5 * L, rail - 0.1 * L, 0.01), vgrad(lighten(col, 0.2), darken(col, 0.2), rail - 0.36 * L, rail - 0.1 * L), bv=0.01, gl=0.4, sh=0.3)
    S(cv, ell(cx, rail - 0.36 * L, 0.5 * L, 0.05 * L) * band(-9, rail - 0.355 * L), roof, bv=0.006, gl=0.3, sh=0.1)
    D(cv, union(*[rect(cx + u * L - 0.035 * L, rail - 0.31 * L, cx + u * L + 0.035 * L, rail - 0.22 * L) for u in np.linspace(-0.4, 0.4, 7)]), '#ffd890' if lit else '#2a3a4a')


def truss_span(cv, x0, x1, deck, h, col='#4a4e56'):
    """A bowstring / hump truss span of an iron railway bridge between x0 and x1, deck at `deck`."""
    ts = np.linspace(0, 1, 9)
    top = [(x0 + t * (x1 - x0), deck - h * (0.25 + 0.75 * math.sin(math.pi * t) ** 0.6)) for t in ts]
    bot = [(x0 + t * (x1 - x0), deck) for t in ts]
    segs = [top, bot] + [[top[i], bot[i]] for i in range(9)] + [[top[i], bot[i + 1]] for i in range(4)] + [[top[i + 1], bot[i]] for i in range(4, 8)]
    thin(cv, lines(segs, mw(0.012, 0.005)), col, sh=0.3)


def container_ship(cv, cx, wl, L, d=1, hull='#2a3a5a'):
    hh = L * 0.09
    S(cv, poly([(cx - L / 2, wl - hh), (cx + L / 2 + d * L * 0.03, wl - hh * 1.2), (cx + L * 0.46, wl + hh * 0.3), (cx - L * 0.46, wl + hh * 0.3)]),
      vgrad(lighten(hull, 0.15), darken(hull, 0.3), wl - hh, wl + hh * 0.3), bv=0.008, gl=0.4, sh=0.2)
    D(cv, rect(cx - L * 0.47, wl - hh * 0.1, cx + L * 0.47, wl + hh * 0.08), '#a83a2a')
    cols = ('#c8463a', '#3a7ac8', '#e0a040', '#4a9a5a', '#d8d8d4', '#8a4a8a')
    k = 0
    for i in range(7):
        for j in range(2):
            x = cx - d * L * 0.30 + d * i * L * 0.075
            S(cv, rect(x - L * 0.035, wl - hh - (j + 1) * L * 0.045, x + L * 0.035, wl - hh - j * L * 0.045), cols[(i * 3 + j * 2) % 6], bv=0.003, gl=0.2, sh=0.1, ol=0.3)
            k += 1
    bx = cx - d * L * 0.42
    S(cv, rect(bx - L * 0.05, wl - hh - L * 0.16, bx + L * 0.05, wl - hh), '#f2f2f0', bv=0.004, gl=0.3, sh=0.2)
    D(cv, rect(bx - L * 0.045, wl - hh - L * 0.15, bx + L * 0.045, wl - hh - L * 0.13), '#2a3a4a')


def pilgrims_row(cv, x0, x1, base, s, n, era='medieval', heads=('hair', 'hood', 'cap'), coats=None, d=1):
    coats = coats or ['#7a3a2a', '#2a4a7a', '#4a6a3a', '#8a6a3a', '#5a4a6a', '#c8b48a']
    for i, x in enumerate(np.linspace(x0, x1, n)):
        person(cv, x + (cv.rng.random() - 0.5) * 0.02, base + 0.01 * (i % 2), s * (0.9 + 0.2 * cv.rng.random()), d=d,
               pose='walk' if i % 2 else 'stand', coat=coats[i % len(coats)], legs='#3a3430', skin=SKINS[i % 5], head=heads[i % len(heads)])


# ===================================================================================== Classical
@wonder('classical', 'desert', people='none', tod='noon')
def hz_mogao_caves(cv):
    xa, xb = ends()
    # the long conglomerate cliff above the Daquan river, cave doors on four levels joined by galleries
    cliff = poly([(xa, 0.22), (0.15, 0.18), (0.55, 0.21), (0.85, 0.17), (xb, 0.20), (xb, 0.86), (xa, 0.86)])
    S(cv, cliff, vgrad('#e2b878', '#a06c3c', 0.17, 0.86), bv=0.02, gl=0.1, sh=0.3)
    cv.mul(cliff * np.clip((noise(cv.rng, 16, 2) - 0.5) * 1.6, 0, 1), 0.22)
    cv.over('#8a5a30', lines([((x, 0.2), (x + 0.02, 0.86)) for x in np.arange(xa + 0.07, xb, 0.19)], mw(0.006, 0.0025)) * cliff * 0.35)
    caves, walks = Z(), []
    for j, y in enumerate((0.31, 0.45, 0.59, 0.73)):
        for x in np.arange(xa + 0.03 + 0.035 * (j % 2), xb, 0.075):
            if abs(x - 0.5) < 0.23:
                continue
            caves = union(caves, rect(x - 0.017, y - 0.028, x + 0.017, y + 0.026), ell(x, y - 0.028, 0.017, 0.016))
        walks.append([(xa, y + 0.034), (xb, y + 0.034)])
    D(cv, caves, '#3a2010', depth=-1)
    S(cv, lines(walks, mw(0.014, 0.006)), '#e8c890', bv=0.004, gl=0.2, sh=0.45)
    if not ICON:       # one open cave: a seated figure in a niche before a halo, blue-green murals around
        m = union(rect(-0.20, 0.47, -0.02, 0.68), ell(-0.11, 0.47, 0.09, 0.05))
        S(cv, m, '#7a4a2a', bv=0.008, sh=0.2, depth=-1)
        cv.over(vgrad('#3a8a9a', '#2a5a7a', 0.44, 0.68), m * 0.85)
        cv.over('#c84a2a', lines([((-0.20, 0.52 + 0.04 * j), (-0.02, 0.52 + 0.04 * j)) for j in range(4)], mw(0.006, 0.0025)) * m * 0.35)
        S(cv, ell(-0.11, 0.54, 0.05, 0.055), '#e0b040', bv=0.008, gl=0.5, sh=0.1)
        S(cv, poly([(-0.155, 0.66), (-0.13, 0.57), (-0.09, 0.57), (-0.065, 0.66)]), '#c86a3a', bv=0.008, gl=0.3, sh=0.2)
        S(cv, ell(-0.11, 0.548, 0.018, 0.022), '#e8c8a0', bv=0.006, gl=0.3, sh=0.1)
        S(cv, rect(-0.17, 0.655, -0.05, 0.68), '#8a6a4a', bv=0.004, sh=0.2)
    # the nine-storey wooden gate tower against the cliff (red pillars, cream lattice, dark tiled eaves)
    red, cream, roofc = '#b33a2a', '#ead6a8', '#3a4646'
    hs = 0.074
    for i in range(9):
        w = 0.42 - 0.02 * i
        yb = 0.86 - i * hs
        wall = rect(0.5 - w * 0.40, yb - hs * 0.66, 0.5 + w * 0.40, yb)
        S(cv, wall, cream, bv=0.005, gl=0.2, sh=0.3)
        cv.over(red, lines([((0.5 + k * w * 0.133, yb - hs * 0.66), (0.5 + k * w * 0.133, yb)) for k in range(-3, 4)], mw(0.014, 0.006)) * wall)
    for i in range(9):
        w = 0.42 - 0.02 * i
        yb = 0.86 - i * hs
        ea_roof(cv, 0.5, yb - hs * 0.60, w + 0.06, hs * 0.42, roofc, ridge=0.78, tip=0.025, lift=0.7, under=None, lines_=False)
    ea_roof(cv, 0.5, 0.86 - 9 * hs + hs * 0.42, 0.30, 0.10, roofc, ridge=0.05, tip=0.03, lift=0.6, under=None)
    S(cv, union(rect(0.493, 0.10, 0.507, 0.16), ell(0.5, 0.10, 0.016)), GOLD, bv=0.004, gl=0.7, sh=0.2)
    D(cv, union(rect(0.46, 0.79, 0.54, 0.86), ell(0.5, 0.79, 0.04, 0.03)), '#3a2010', depth=-1)
    if not ICON:       # poplars along the river and a camel caravan passing below
        for x in list(np.arange(XMIN + 0.04, 0.22, 0.07)) + list(np.arange(0.80, XMAX, 0.07)):
            S(cv, ell(x, 0.80, 0.022, 0.10), '#6a9a3a', bv=0.012, gl=0.2, sh=0.2)
            thin(cv, line([(x, 0.86), (x, 0.88)], mw(0.008, 0.004)), '#5a4a32')
        cv.over(vgrad('#d8b070', '#b08850', 0.86, 1.0), band(0.86, 1.02))
        for i, x in enumerate((0.76, 0.98, 1.18)):
            mounted(cv, x, 0.98, 0.26, mount='camel', d=-1, coat=('#7a3a2a', '#2a4a7a', '#c8b48a')[i], head='turban', saddlecloth=('#2a4a8a', '#8a2a2a', '#3a6a3a')[i])


@wonder('classical', 'country', people='none', tod='day', horizon=0.44)
def hz_lingqu_canal(cv):
    xa, xb = ends()
    # karst towers on the horizon, a misty middle row, two green ones close by
    for i, x in enumerate(np.arange(xa + 0.02, xb, 0.13)):
        karst(cv, x + 0.03 * math.sin(i * 2.1), 0.47, 0.11 + 0.03 * (i % 3), 0.20 + 0.07 * ((i * 7) % 3), mix('#3e8a4a', '#a8c8d8', 0.3), sh=0)
    cv.over('#e8f0f0', blur(band(0.42, 0.48), 0.02) * 0.3)
    for x, h in ((0.04, 0.40), (0.96, 0.34)) + (((-0.18, 0.30), (1.17, 0.42)) if not ICON else ()):
        karst(cv, x, 0.60, 0.20, h, '#2e7a36')
    water = vgrad('#8ad8e0', '#1a6a8a', 0.46, 1.0)
    # the Xiang coming down from the hills, split by the stone ploughshare: river to the left, canal to the right
    up = poly([(0.46, 0.47), (0.54, 0.47), (0.66, 0.62), (0.32, 0.62)])
    left = poly([(0.32, 0.62), (0.50, 0.62), (0.42, 0.78), (0.30, 1.02), (xa, 1.02), (xa, 0.92), (0.14, 0.84)])
    canal = poly(bez((0.53, 0.62), (0.70, 0.70), (xb, 0.70), 12) + bez((xb, 0.775), (0.70, 0.775), (0.55, 0.68), 12))
    cv.over(water, union(up, left, canal))
    bank = lines([bez((0.53, 0.62), (0.70, 0.70), (xb, 0.70), 12), bez((0.55, 0.68), (0.70, 0.775), (xb, 0.775), 12)], mw(0.016, 0.007))
    S(cv, bank, '#a8a8a0', bv=0.004, gl=0.2, sh=0.3)
    plough = poly([(0.515, 0.60), (0.58, 0.66), (0.56, 0.70), (0.47, 0.78), (0.45, 0.72)])
    S(cv, plough, vgrad('#c8c8c0', '#7a7a74', 0.6, 0.78), bv=0.014, gl=0.3, sh=0.4)
    cv.over('#5a5a56', lines([((0.47, 0.70 + 0.025 * k), (0.57, 0.65 + 0.025 * k)) for k in range(3)], mw(0.006, 0.0025)) * plough * 0.6)
    cv.add('#ffffff', lines([bez((0.46, 0.60), (0.50, 0.57), (0.53, 0.59), 8), bez((0.43, 0.64), (0.47, 0.60), (0.50, 0.61), 8),
                             bez((0.55, 0.62), (0.58, 0.61), (0.61, 0.64), 8)], mw(0.012, 0.005)) * 0.55)
    # a flat grain boat poled along the canal
    bx, by = 0.80, 0.735
    S(cv, poly([(bx - 0.12, by - 0.02), (bx + 0.12, by - 0.03), (bx + 0.10, by + 0.012), (bx - 0.10, by + 0.012)]), '#7a5030', bv=0.008, gl=0.3, sh=0.2)
    S(cv, ell(bx - 0.02, by - 0.02, 0.07, 0.04) * band(-9, by - 0.02), '#c8a860', bv=0.01, gl=0.2, sh=0.2)
    person(cv, bx + 0.08, by - 0.02, 0.13, d=-1, pose='brace', coat='#4a5a6a', head='conical', weapon_='staff', wang=60)
    if not ICON:       # Qin soldiers and labourers on the stone banks
        for i, x in enumerate((-0.20, -0.12, -0.04)):
            person(cv, x, 0.90 + 0.02 * i, 0.22, d=1, pose='walk', coat='#3a3a40', legs='#2a2a2a', head='helmet', headc='#5a5a5a', weapon_='spear', armour='#5a4a3a')
        for i, x in enumerate((1.04, 1.13, 1.21)):
            person(cv, x, 0.66 + 0.012 * i, 0.16, d=-1, pose='carry' if i % 2 else 'stand', coat='#8a7a5a', legs='#5a4a3a', head='conical')


@wonder('classical', 'interior', people='none')
def hz_zhang_heng_seismoscope(cv):
    xa, xb = ends()
    cv.over(vgrad('#8a2a1e', '#3a100a', 0.0, 0.76), band(-1, 0.76))           # lacquer-red hall in lamplight
    cv.add('#ffb860', blur(ell(0.5, 0.45, 0.45, 0.42), 0.1) * 0.28)
    cv.over(vgrad('#6a4a2a', '#2a1a10', 0.76, 1.0), band(0.76, 1.02))
    if not ICON:
        for x in (-0.16, 1.16):
            S(cv, rect(x - 0.035, 0.0, x + 0.035, 0.80), '#7a1a12', bv=0.012, gl=0.3, sh=0.3)
            thin(cv, line([(x + 0.10, 0.80), (x + 0.10, 0.40)], mw(0.012, 0.005)), '#5a4a2a')
            glowdot(cv, x + 0.10, 0.37, 0.03, '#ffd070', 1.0)
    # the bronze vessel ("houfeng didong yi"): domed lid, eight dragons on the shoulder, eight toads below
    prof = [(0.30, 0.19), (0.34, 0.245), (0.42, 0.275), (0.54, 0.27), (0.66, 0.23), (0.75, 0.185), (0.79, 0.195)]
    body = poly([(0.5 - w, y) for y, w in prof] + [(0.5 + w, y) for y, w in prof[::-1]])
    S(cv, body, rgrad(0.40, 0.42, 0.42, '#9ac0a0', '#2a4434'), bv=0.04, gl=0.5, sh=0.45)
    D(cv, union(band(0.355, 0.37), band(0.69, 0.705)) * body, '#c8a050')
    S(cv, union(ell(0.5, 0.30, 0.20, 0.09) * band(-9, 0.305), ell(0.5, 0.205, 0.035, 0.03)), rgrad(0.45, 0.24, 0.25, '#a8c8a8', '#3a5a44'), bv=0.02, gl=0.6, sh=0.3)
    for th in (-72, -36, 36, 72, 0):
        sn, cs = math.sin(math.radians(th)), math.cos(math.radians(th))
        x, c = 0.5 + 0.255 * sn, 0.55 + 0.45 * cs
        dx = 0.05 * sn
        S(cv, line([(x - dx * 0.3, 0.33), (x + dx * 0.6, 0.39), (x + dx, 0.45)], 0.034 * c), '#b8963e', bv=0.008, gl=0.6, sh=0.3)
        S(cv, ell(x + dx, 0.465, 0.028 * c, 0.024), '#c8a24a', bv=0.01, gl=0.6, sh=0.3)
        D(cv, ell(x + dx, 0.49, 0.012 * c, 0.008), '#2a1a0a')
        if th:
            S(cv, ell(x + dx, 0.50, 0.015), rgrad(x + dx - 0.005, 0.495, 0.02, '#fff0b0', '#a87a20'), bv=0.006, gl=0.9, sh=0.2)
    S(cv, ell(0.5, 0.64, 0.02), rgrad(0.495, 0.635, 0.025, '#fff0b0', '#a87a20'), bv=0.008, gl=0.9, sh=0.3)   # the ball that fell
    cv.add('#fff4c0', lines([((0.49, 0.53), (0.49, 0.60)), ((0.51, 0.54), (0.51, 0.61))], mw(0.008, 0.003)) * 0.5)
    for th in (-72, -36, 36, 72, 0):
        sn, cs = math.sin(math.radians(th)), math.cos(math.radians(th))
        x, y, c = 0.5 + 0.36 * sn, 0.83 + 0.06 * cs, 0.6 + 0.4 * cs
        S(cv, ell(x, y, 0.065 * c, 0.042 * c), '#6a8a5a', bv=0.02, gl=0.4, sh=0.35)
        S(cv, ell(x, y - 0.04 * c, 0.045 * c, 0.034 * c), '#7a9a68', bv=0.016, gl=0.5, sh=0.2)
        D(cv, ell(x, y - 0.06 * c, 0.028 * c, 0.016 * c), '#1a1a10', depth=-1)
        for k in (-1, 1):
            D(cv, ell(x + k * 0.028 * c, y - 0.072 * c, 0.01 * c), '#c8a24a')
    if not ICON:       # the astronomer leans in; courtiers start back
        person(cv, 0.0, 0.94, 0.50, d=1, pose='hold', coat='#1e1e2a', legs='#1e1e2a', head='cap', headc='#101014', cape='#3a2a4a')
        for i, (x, c) in enumerate(((1.02, '#a83a2a'), (1.12, '#3a6a4a'), (1.21, '#8a6a2a'))):
            person(cv, x, 0.93 + 0.01 * i, 0.44 - 0.03 * i, d=-1, pose='raise' if i == 0 else 'stand', coat=c, legs=c, head='cap', headc='#101014')


# ===================================================================================== Medieval
@wonder('medieval', 'country', people='none', tod='day', horizon=0.60)
def hz_zhaozhou_bridge(cv):
    xa, xb = ends()
    WL = 0.76
    for x in ((0.03, 0.97) if ICON else (-0.18, -0.02, 1.02, 1.18)):
        willow(cv, x, WL - 0.02, 0.36 if ICON else 0.42)
    S(cv, poly([(xa, 0.68), (0.06, 0.70), (0.10, WL + 0.01), (xa, WL + 0.01)]), '#7a9a50', bv=0.01, sh=0.2)
    S(cv, poly([(xb, 0.68), (0.94, 0.70), (0.90, WL + 0.01), (xb, WL + 0.01)]), '#7a9a50', bv=0.01, sh=0.2)
    stone = '#d6d2c8'
    deck = [(x, 0.50 + 0.12 * ((x - 0.5) / 0.5) ** 2) for x in np.linspace(-0.10, 1.10, 31)]
    body = poly(deck + [(1.10, WL + 0.02), (-0.10, WL + 0.02)])
    R1, R2, cy = 0.604, 0.646, 1.194
    opening = ell(0.5, cy, R1)
    small = Z()
    for x, r, top in ((0.14, 0.036, 0.588), (0.265, 0.025, 0.548), (0.86, 0.036, 0.588), (0.735, 0.025, 0.548)):
        small = union(small, ell(x, top + r, r), rect(x - r, top + r, x + r, top + 0.14))
    S(cv, sub(sub(body, opening), small), vgrad('#e8e4dc', '#a8a49a', 0.5, WL), bv=0.012, gl=0.2, sh=0.35)
    cv.over('#8a867c', lines([((-0.1, y), (1.1, y)) for y in np.arange(0.56, WL, 0.03)], mw(0.005, 0.002)) * sub(sub(body, opening), small) * 0.35)
    ring_ = sub(inter(ell(0.5, cy, R2), body), opening)
    D(cv, ring_, stone)
    cv.over('#7a766e', lines([((0.5 + R1 * math.cos(a), cy + R1 * math.sin(a)), (0.5 + R2 * math.cos(a), cy + R2 * math.sin(a)))
                              for a in np.radians(np.arange(200, 341, 4))], mw(0.006, 0.0025)) * ring_ * 0.7)
    for x, r, top in ((0.14, 0.036, 0.588), (0.265, 0.025, 0.548), (0.86, 0.036, 0.588), (0.735, 0.025, 0.548)):
        D(cv, sub(ell(x, top + r, r + 0.012), ell(x, top + r, r)) * band(-9, top + r), stone)
    rail = [(x, y - 0.035) for x, y in deck]
    S(cv, union(line(rail, mw(0.014, 0.006)), lines([((x, y - 0.035), (x, y)) for x, y in deck[::2]], mw(0.012, 0.005))), '#c8c4ba', bv=0.004, gl=0.3, sh=0.3)
    cv.over(vgrad('#a8d4f0', '#3a6a9a', WL, 1.0), band(WL, 1.02) * 0.8)
    reflect(cv, WL, a=0.5, tint='#3a6a9a')
    if not ICON:       # travellers and a cart on the gentle slope
        for i, x in enumerate((0.20, 0.32, 0.62)):
            person(cv, x, 0.50 + 0.12 * ((x - 0.5) / 0.5) ** 2 - 0.035, 0.13, d=1 if i < 2 else -1, pose='walk', coat=('#3a4a7a', '#8a3a2a', '#5a6a3a')[i], head='conical' if i else 'hair')
        x = 0.76
        y = 0.50 + 0.12 * ((x - 0.5) / 0.5) ** 2 - 0.035
        S(cv, rect(x - 0.06, y - 0.07, x + 0.04, y - 0.025), '#8a6a3a', bv=0.006, gl=0.2, sh=0.2)
        wheel(cv, x - 0.01, y - 0.02, 0.025, col='#5a3a20', spokes=8)
        person(cv, x + 0.08, y + 0.005, 0.13, d=-1, pose='carry', coat='#6a5a4a', head='conical')


@wonder('medieval', 'steppe', tod='day', flank=['trees'], people='pilgrims')
def hz_yingxian_pagoda(cv):
    wood, dark, tile, stone = '#7a5436', '#3e2818', '#585c62', '#bcb4a2'
    cx = 0.5
    if not ICON:       # the temple courtyard halls at its foot
        for x in (-0.05, 1.05):
            S(cv, rect(x - 0.14, 0.72, x + 0.14, 0.86), '#a8442e', bv=0.008, sh=0.3)
            ea_roof(cv, x, 0.72, 0.36, 0.09, tile, ridge=0.6, tip=0.03, lift=0.5)
        for x, y in ((0.20, 0.24), (0.26, 0.20), (0.78, 0.30), (0.84, 0.27), (0.72, 0.17)):
            cv.over('#2a2a30', lines([[(x - 0.02, y - 0.012), (x, y), (x + 0.02, y - 0.012)]], 0.005))
    S(cv, rect(cx - 0.31, 0.845, cx + 0.31, 0.90), stone, bv=0.01, gl=0.2, sh=0.35)
    S(cv, rect(cx - 0.26, 0.80, cx + 0.26, 0.85), lighten(stone, 0.06), bv=0.01, gl=0.2, sh=0.3)
    # the octagonal timber tower: five storeys, each on a bracketed balcony, under deep eaves
    lay = [(0.80, 0.38, 0.11)]
    y = 0.80 - 0.11
    for w in (0.33, 0.305, 0.28, 0.255):
        y -= 0.03
        lay.append((y, w, 0.068))
        y -= 0.068
    for yb, w, hw in lay:
        m = rect(cx - w / 2, yb - hw, cx + w / 2, yb)
        S(cv, m, vgrad(lighten(wood, 0.1), darken(wood, 0.15), yb - hw, yb), bv=0.006, gl=0.2, sh=0.3)
        cv.mul(rect(cx - w / 2, yb - hw, cx - w * 0.28, yb), 0.22)
        cv.mul(rect(cx + w * 0.28, yb - hw, cx + w / 2, yb), 0.38)
        cv.over(dark, lines([((x, yb - hw), (x, yb)) for x in (cx - w * 0.28, cx - w * 0.12, cx + w * 0.12, cx + w * 0.28)], mw(0.012, 0.005)) * 0.8)
        D(cv, rect(cx - w * 0.07, yb - hw * 0.78, cx + w * 0.07, yb), '#2a1a0e', depth=-1)
    for i, (yb, w, hw) in enumerate(lay):
        ea_roof(cv, cx, yb - hw + 0.012, w + 0.17, 0.05 if i else 0.06, tile, ridge=0.72, tip=0.025, lift=0.45, under=dark)
        if i == 0:
            ea_roof(cv, cx, yb - hw * 0.35, w + 0.20, 0.035, tile, ridge=0.85, tip=0.02, lift=0.4, under=None)
    for yb, w, hw in lay[1:]:
        S(cv, rect(cx - w / 2 - 0.03, yb - 0.006, cx + w / 2 + 0.03, yb + 0.02), dark, bv=0.004, sh=0.2)
        cv.over('#c8a878', lines([((cx - w / 2 - 0.03, yb - 0.004), (cx + w / 2 + 0.03, yb - 0.004))] +
                                 [((x, yb - 0.004), (x, yb + 0.018)) for x in np.linspace(cx - w / 2 - 0.02, cx + w / 2 + 0.02, 9)], mw(0.006, 0.0025)) * 0.8)
    top = lay[-1][0] - lay[-1][2]
    ea_roof(cv, cx, top + 0.012, 0.30, 0.10, tile, ridge=0.04, tip=0.025, lift=0.45, under=dark)
    S(cv, line([(cx, top - 0.08), (cx, top - 0.20)], mw(0.014, 0.006)), '#4a4a4e', bv=0.004, gl=0.5, sh=0.2)
    S(cv, union(*[ell(cx, top - 0.11 - 0.025 * k, 0.018 - 0.003 * k, 0.007) for k in range(3)], ell(cx, top - 0.205, 0.012)), '#5a5a60', bv=0.004, gl=0.6, sh=0.1)


@wonder('medieval', 'hall', people='none')
def hz_silver_tree_karakorum(cv):
    # The fountain of Master Guillaume of Paris in the palace of Karakorum, 1254, as the friar William of Rubruck tells it: it stands in the nave of the
    # hall; gilded serpents pour wine, mares' milk, mead and rice wine into silver bowls; at the far end the khan sits high up between two flights of steps.
    sv, gd = '#a9b5c6', '#dda63a'
    glass = ('#f4f7ff', '#dcb9a6', '#86a898', 1.42)                                                     # what the silver mirrors: windows, red hall, green floor
    st = dict(light=(-0.60, -0.60, 0.53), key='#fff4e0', sky='#a6b8d8', low='#a85a34', kk=1.0)
    drinks = ('#8e1626', '#f6f1e4', '#dc9a26', '#ead9a6')

    def leaf(cl, x, y, z, l, w, ang, col):
        """a pointed leaf of beaten silver with a sharp midrib; (x, y) = its stalk"""
        ca, sa = math.cos(ang), math.sin(ang)

        def fn(X_, Y_):
            dx, dy = X_ - x, Y_ - y
            u, v = (dx * ca + dy * sa) / l, (dy * ca - dx * sa) / w
            r_ = np.abs(v) / np.maximum(np.interp(u, (0, 0.12, 0.38, 0.70, 1.0), (0.10, 0.62, 1.0, 0.70, 0.02)), 1e-3)
            return np.where((u > 0) & (u < 1) & (r_ < 1), z + 0.75 * w * (1 - r_) + 0.22 * l * u * (1 - u), -9.0)
        cl.field(min(x, x + l * ca) - w, min(y, y + l * sa) - w, max(x, x + l * ca) + w, max(y, y + l * sa) + w, fn, 0.0, col)

    def bowl(cl, x, y, r, col, drink):
        """a silver bowl on a foot, its rim at y, full to the brim"""
        def fn(X_, Y_):
            u, v = (X_ - x) / r, (Y_ - y) / (0.74 * r)
            q = 1 - np.abs(u) ** 2.2 - np.clip(v, 0, 9) ** 2.4
            return np.where((q > 0) & (v > -0.02), 0.9 * r * np.sqrt(np.clip(q, 0, 1)) + 0.03 * r * np.cos(np.arcsin(np.clip(u, -1, 1)) * 14) * np.clip(v, 0, 1), -9.0)
        cl.skirt(x, y + 0.66 * r, y + 1.02 * r, 0.22 * r, 0.46 * r, 0.0, 0.8, col, 1, 0.0, hem=0.30, bell=1.8)
        cl.ell(x, y, -0.30 * r, 0.96 * r, 0.26 * r, 0.40 * r, col=darken(col, 0.3))
        cl.field(x - r, y - 0.05 * r, x + r, y + 0.8 * r, fn, 0.0, col)
        cl.limb([(x + r * math.sin(a), y - 0.25 * r * math.cos(a), 0.62 * r * -math.cos(a) + 0.30 * r, 0.060 * r) for a in np.linspace(-math.pi, math.pi, 17)], 0, lighten(col, 0.2), 2)
        cl.tint(x, y - 0.01 * r, 0.93 * r, 0.215 * r, drink, 1.0, soft=0.06, mt=0.0)

    def silver_tree(cl, x, base, s, bold=False):
        """trunk, boughs, leaves, fruit -> places of the four mouths"""
        P = lambda a, b, c=0.0, q=0.0: (x + a * s, base - b * s, c * s, q * s)
        J = lambda pts, k=0.0, col=sv, n=5: cl.limb([P(*p) for p in pts], k * s, col, n)
        r = np.random.default_rng(12)
        f = 1.45 if bold else 1.0
        J([(0, 0.075, 0, 0.052), (0.006, 0.12, 0, 0.049), (-0.006, 0.28, 0, 0.044), (0.004, 0.46, 0, 0.040), (0, 0.62, 0, 0.031), (0, 0.78, 0, 0.022), (0, 0.93, 0, 0.013)])
        cl.wave(lambda X_, Y_: 0.0055 * s * np.cos(7.5 * np.arcsin(np.clip((X_ - x) / (0.055 * s), -1, 1)) + 15 * (base - Y_) / s) * (Y_ > base - 0.8 * s), x - 0.07 * s, base - 0.8 * s, x + 0.07 * s, base)
        for (a, b, c, w) in ((-0.225, 0.012, 0.00, 0.020), (0.215, 0.012, 0.00, 0.020), (-0.165, 0.000, 0.04, 0.022), (0.170, 0.000, 0.04, 0.022), (-0.095, -0.014, 0.08, 0.024), (0.105, -0.014, 0.08, 0.024), (-0.020, -0.022, 0.10, 0.025), (0.045, -0.020, 0.095, 0.020)):
            J([(a * 0.15, 0.150, 0.15 * c, 0.024), (a * 0.30, 0.072, 0.5 * c, w), (a * 0.62, 0.030 + 0.4 * b, 0.85 * c, 0.72 * w), (a, b, c, 0.0045)], 0.022)
        B = [[(0, 0.45, 0.0, 0.028), (-0.12, 0.60, 0.03, 0.023), (-0.26, 0.665, 0.05, 0.018), (-0.385, 0.610, 0.06, 0.011)],
             [(0, 0.47, 0.0, 0.028), (0.12, 0.615, 0.03, 0.023), (0.26, 0.675, 0.05, 0.018), (0.385, 0.615, 0.06, 0.011)],
             [(0, 0.56, 0.0, 0.024), (-0.09, 0.73, 0.01, 0.019), (-0.20, 0.825, 0.02, 0.014), (-0.315, 0.815, 0.02, 0.008)],
             [(0, 0.58, 0.0, 0.024), (0.09, 0.745, 0.01, 0.019), (0.20, 0.835, 0.02, 0.014), (0.315, 0.820, 0.02, 0.008)],
             [(0, 0.68, 0.0, 0.019), (-0.04, 0.82, 0.01, 0.015), (-0.105, 0.925, 0.01, 0.010), (-0.180, 0.950, 0.01, 0.006)],
             [(0, 0.70, 0.0, 0.019), (0.045, 0.835, 0.01, 0.015), (0.110, 0.930, 0.01, 0.010), (0.185, 0.950, 0.01, 0.006)],
             [(0, 0.44, 0.03, 0.024), (-0.055, 0.565, 0.09, 0.020), (-0.115, 0.615, 0.12, 0.015), (-0.170, 0.575, 0.13, 0.009)],
             [(0, 0.46, 0.03, 0.024), (0.060, 0.580, 0.09, 0.020), (0.120, 0.625, 0.12, 0.015), (0.172, 0.585, 0.13, 0.009)]]
        ley, nuts = [], []
        for i, b in enumerate(B):
            J(b, 0.012)
            W = cl.way(b, 12)
            for j, t in enumerate(np.linspace(0.30, 1.0, 5 if bold else 9)):
                q = W[int(t * (len(W) - 1))]
                q0 = W[max(0, int(t * (len(W) - 1)) - 2)]
                an = math.atan2(-(q[1] - q0[1]), q[0] - q0[0]) + (1 if j % 2 else -1) * (0.65 + 0.35 * r.random()) * (0.0 if t == 1.0 else 1.0)
                l_ = (0.055 + 0.045 * r.random()) * (1.0 if t < 1 else 0.7)
                e = (q[0] + l_ * math.cos(an), q[1] - l_ * math.sin(an))
                z = q[2] + 0.02 * (r.random() - 0.3)
                J([(q[0], q[1], q[2], 0.0062 * f), ((q[0] + e[0]) / 2 + 0.006, (q[1] + e[1]) / 2 + 0.004, z, 0.0050 * f), (e[0], e[1], z, 0.0032 * f)], 0.003)
                for (u, g) in ((1.0, 0.0), (0.80, 0.85), (0.62, -0.85), (0.42, 0.95), (0.25, -0.95))[:3 if bold else 5]:
                    ley.append((q[0] + (e[0] - q[0]) * u, q[1] + (e[1] - q[1]) * u, z + 0.010 + 0.030 * r.random(), an + g + 0.35 * (r.random() - 0.5), (0.046 + 0.014 * r.random()) * f))
                if j % 3 == 1:
                    nuts.append((e[0] - 0.006, e[1] - 0.028, z + 0.035))
        for (a, b, c, an, l_) in sorted(ley, key=lambda q: q[2]):
            leaf(cl, *P(a, b, c)[:3], l_ * s, 0.33 * l_ * s, an, mix(sv, '#6f819e' if c < 0.055 else '#dfe7f4', 0.10 + 0.55 * r.random()))
        for (a, b, c) in nuts:
            cl.ell(*P(a, b, c)[:3], 0.0165 * f * s, 0.0175 * f * s, 0.0165 * f * s, col='#e6c98e')
            J([(a, b + 0.014 * f, c, 0.003), (a + 0.003, b + 0.034, c - 0.01, 0.003)])
        # the gilded serpents: their tails wind round the trunk, their heads bend down over the bowls
        out = []
        for (g, th, b0, b1, way_) in ((-1, 0.4, 0.09, 0.40, [(-0.10, 0.560, 0.075, 0.0175), (-0.24, 0.655, 0.105, 0.0180), (-0.360, 0.645, 0.115, 0.0170), (-0.415, 0.580, 0.120, 0.0165)]),
                                      (1, 0.4 + math.pi, 0.09, 0.40, [(0.10, 0.575, 0.075, 0.0175), (0.24, 0.665, 0.105, 0.0180), (0.360, 0.650, 0.115, 0.0170), (0.415, 0.585, 0.120, 0.0165)]),
                                      (-1, 2.0, 0.14, 0.43, [(-0.045, 0.535, 0.120, 0.0165), (-0.095, 0.590, 0.165, 0.0165), (-0.140, 0.575, 0.180, 0.0160), (-0.156, 0.520, 0.180, 0.0155)]),
                                      (1, 2.0 + math.pi, 0.14, 0.43, [(0.050, 0.545, 0.120, 0.0165), (0.100, 0.600, 0.165, 0.0165), (0.142, 0.585, 0.180, 0.0160), (0.156, 0.530, 0.180, 0.0155)])):
            hel = []
            m = 26
            for i in range(m + 1):
                t = i / m
                b = b0 + (b1 - b0) * t
                a_ = th + g * 2 * math.pi * 1.75 * t
                w = 0.052 + 0.010 * (1 - t)
                hel.append((w * math.cos(a_), b, w * math.sin(a_), (0.004 + 0.0135 * min(1.0, 1.6 * t)) * (1.15 if bold else 1.0)))
            J(hel, 0, gd, 1)
            J([hel[-1]] + way_, 0, gd, 5)
            (xa, ya, za, _), (xb, yb, zb, rb) = way_[-2:]
            n = math.hypot(xb - xa, yb - ya)
            ux, uy = (xb - xa) / n * 0.5, (yb - ya) / n
            n = math.hypot(ux, uy)
            ux, uy = ux / n, uy / n                                                                       # the head looks this way
            px, py = -uy * g, ux * g                                                                       # and this is the side of the forehead
            H = lambda a, b, c, q: (xb + (a * ux + b * px) * f, yb + (a * uy + b * py) * f, zb + c * f, q * f)
            J([H(-0.004, 0, 0.004, 0.0185), H(0.022, 0.004, 0.008, 0.0205), H(0.046, 0.006, 0.008, 0.0140), H(0.072, 0.012, 0.006, 0.0085)], 0.004, gd)                  # skull and upper jaw
            J([H(0.012, -0.010, 0.002, 0.0125), H(0.036, -0.024, 0.002, 0.0090), H(0.058, -0.030, 0.002, 0.0055)], 0.004, gd)                                                 # lower jaw
            for (u, v) in ((0.004, 0.030), (-0.016, 0.028)):
                J([H(0.010 + u, 0.012, 0.006, 0.0070), H(-0.012 + u, v + 0.004, 0.004, 0.0030)], 0.003, gd)                                                                         # crest
            e = P(*H(0.030, 0.008, 0.0, 0.0)[:2])
            cl.tint(e[0], e[1], 0.0075 * f * s, 0.0062 * f * s, '#3a0c08', 1.0, soft=0.2, mt=0.0)
            m_ = P(*H(0.040, -0.008, 0.0, 0.0)[:2])
            out.append((m_[0], m_[1], ux))
        return out

    def angel(cl, x, base, h):
        """a small winged angel, gilded silver, who blows a long trumpet (to the right)"""
        P = lambda a, b, c=0.0, q=0.0: (x + a * h, base - b * h, c * h, q * h)
        for g in (-1, 1):
            W = lambda t: (g * (0.05 + 0.40 * math.sin(1.45 * t)), 0.66 + 0.40 * t ** 0.8 - 0.10 * t ** 4)         # the arm of the wing, t = 0 at the shoulder
            for i in range(11):                                                                              # long feathers that hang from it, a second row above them
                t = 1.0 - i / 11.0
                (x0, y0), an, l_ = W(t), math.radians(16 - 82 * (1 - t) ** 0.9), 0.30 + 0.12 * math.sin(math.pi * min(1.0, 1.25 * t))
                cl.limb([P(x0, y0, -0.06 - 0.006 * i, 0.030), P(x0 + g * 0.6 * l_ * math.cos(an), y0 + 0.6 * l_ * math.sin(an), -0.04 - 0.006 * i, 0.037),
                         P(x0 + g * l_ * math.cos(an - 0.25), y0 + l_ * math.sin(an - 0.25), -0.06 - 0.006 * i, 0.016)], 0, '#dfe6f2', 4, 0.5)
                cl.limb([P(x0 - g * 0.01, y0 + 0.02, 0.0 - 0.004 * i, 0.028), P(x0 + g * 0.42 * l_ * math.cos(an), y0 + 0.42 * l_ * math.sin(an), -0.004 * i, 0.026)], 0.004, '#c9d3e3', 3, 0.6)
            cl.limb([P(*W(t), 0.02, 0.040 - 0.016 * t) for t in (0.0, 0.25, 0.5, 0.75, 1.0)], 0.01, '#dfe6f2', 4)
        cl.folk(x, base, h, 1, top='#e8d8a8', low='#e8d8a8', robe=0.02, hat='long', hair='#d8a03a', skin='#f2dcb4', arm=((0.15, 0.74), (0.24, 0.88)), arm2=((0.16, 0.76), (0.34, 0.92)), z=0.02)
        cl.limb([P(0.075, 0.885, 0.12, 0.012), P(0.40, 0.985, 0.12, 0.014), P(0.62, 1.055, 0.12, 0.020), P(0.70, 1.080, 0.12, 0.048)], 0, '#e2a834', 5)

    leap = lambda mx: 0.046 if abs(mx - 0.355) > 0.2 else 0.022                                        # how far a jet springs outwards

    def streams(cl, M_, ys, f=1.0):
        for ((mx, my, ux), y, c) in zip(M_, ys, drinks):
            x1, n = mx + leap(mx) * (1 if ux > 0 else -1), 22
            at_ = lambda t: (mx + (x1 - mx) * t, my + (y - my) * (0.22 * t + 0.78 * t * t))
            for (ph, am, w, cc) in ((0.0, 0.0, 1.0, c), (0.6, 0.0042, 0.42, lighten(c, 0.30)), (2.6, 0.0046, 0.34, lighten(c, 0.12))):       # one thick strand and two that wind round it
                cl.limb([(at_(i / n)[0] + am * f * math.sin(ph + 9 * i / n), at_(i / n)[1], 0.12 + 0.004 * math.cos(ph + 9 * i / n), w * f * (0.0082 - 0.0042 * (i / n) ** 0.6 + 0.0010 * math.sin(i * 1.9) * (i / n))) for i in range(n + 1)], 0.001, cc, 2)
            for (a, b, q) in ((-0.015, 0.001, 0.0050), (-0.005, 0.003, 0.0075), (0.006, 0.0025, 0.0070), (0.016, 0.0, 0.0045), (-0.021, -0.012, 0.0022), (0.019, -0.016, 0.0024), (0.011, -0.026, 0.0018)):
                cl.ell(x1 + a * f, y + b * f, 0.12, q * 1.2 * f, q * (0.6 if b > -0.005 else 1.2) * f, q * f, col=lighten(c, 0.35))

    if ICON:
        cv.over(rgrad(0.5, 0.42, 0.85, '#a8362a', '#3c0a0c'), band(-1, 2))
        cv.over('#c8902e', lines([((x + k * 0.09, y), (x, y + 0.09)) for x in np.arange(-0.1, 1.2, 0.18) for y in np.arange(0.0, 0.72, 0.18) for k in (-1, 1)], 0.010) * 0.22)
        cv.over(vgrad('#3c7a62', '#123226', 0.78, 1.0), band(0.78, 2))
        cv.mul(blur(ell(0.52, 0.93, 0.42, 0.06), 0.03), 0.5)
        cl = Clay(0, 0, 1, 1.05)
        silver_tree(cl, 0.5, 0.905, 0.675, True)
        cl.fire(cv, metal=0.92, line=0.7, mirror=glass, **st)
        cl = Clay(0, 0, 1, 1.05)
        angel(cl, 0.5, 0.315, 0.215)
        cl.fire(cv, metal=0.55, line=0.6, **st)
        for g in (-1, 1):
            cl = Clay(0, 0, 1, 1.05)
            lions4(cl, 0.5 + g * 0.265, 0.590, 0.62, sv, bold=True, one=g)
            cl.fire(cv, metal=0.88, line=0.7, mirror=glass, **st)
        return

    # ---- the hall: the eye looks along the nave, slightly from the left; every pixel takes the surface that is nearest to it
    vx, vy, fl, ce, xl, xr, zb = 0.90, 0.42, 0.48, 1.02, 2.30, 1.05, 4.6
    q = lambda X_, Y_, Z_: (vx + X_ / Z_, vy + Y_ / Z_)
    r = np.random.default_rng(5)
    dx, dy = XN - vx, YN - vy
    big = 99.0
    zf, zc = np.where(dy > 1e-3, fl / np.maximum(dy, 1e-3), big), np.where(dy < -1e-3, ce / np.maximum(-dy, 1e-3), big)
    zl, zr = np.where(dx < -1e-3, xl / np.maximum(-dx, 1e-3), big), np.where(dx > 1e-3, xr / np.maximum(dx, 1e-3), big)
    Z_ = np.minimum(np.minimum(np.minimum(zf, zc), np.minimum(zl, zr)), zb)
    Xw, Yw = dx * Z_, dy * Z_
    side = (Z_ == zl) | (Z_ == zr)
    floor_, ceil_, back_ = (Z_ == zf) & ~side, (Z_ == zc) & ~side, Z_ == zb
    n1 = noise(np.random.default_rng(2), 7, 4)
    px_ = 1.2 * Z_ / U                                                                                   # one pixel, measured in the hall

    def seam(v, w):
        """a thin line where v is a whole number"""
        return np.clip(1.5 - np.abs(v - np.round(v)) / np.maximum(w, 1e-6), 0, 1)
    im = np.zeros(XN.shape + (3,), 'f4')
    # walls: red hangings with golden roundels, a blue frieze, a panelled foot
    a, b = np.where(back_, Xw, Z_), Yw
    s_ = 0.34
    u, v = a / s_, (b + 0.1) / s_
    row = np.floor(v + 0.5)
    u = u + 0.5 * (row % 2)
    d = np.hypot(u - np.round(u), v - np.round(v))
    aa = np.clip(px_ / s_, 0.01, 0.2)
    gold_ = np.clip((0.045 - np.abs(d - 0.36)) / aa + 0.5, 0, 1) + np.clip((0.12 - d) / aa + 0.5, 0, 1) * 0.8
    an = np.arctan2(v - np.round(v), u - np.round(u))
    gold_ = np.clip(gold_ + np.clip((0.24 + 0.05 * np.cos(6 * an) - d) / aa, 0, 1) * np.clip((d - 0.17) / aa, 0, 1) * 0.7, 0, 1)
    w_ = C('#8e2a20') * (0.80 + 0.35 * n1)[..., None]
    w_ = w_ + (C('#c98f34') - w_) * (gold_ * 0.62)[..., None]
    fr = KS.step(-0.70, -0.72, b)
    w_ = w_ + (C('#27497c') - w_) * fr[..., None]
    w_ = w_ + (C('#d8a848') - w_) * (np.clip(seam(b / 0.30 - 0.36, 0.05), 0, 1) * (fr > 0) + np.exp(-((b + 0.71) / 0.014) ** 2) + np.exp(-((b - 0.20) / 0.014) ** 2)).clip(0, 1)[..., None] * 0.85
    ft = KS.step(0.19, 0.21, b)
    w_ = w_ + (C('#5a2a18') * (0.8 + 0.4 * n1)[..., None] - w_) * ft[..., None]
    w_ = np.where((ft > 0.5)[..., None], w_ * (1 - 0.5 * np.clip(seam(a / 0.24, 0.08), 0, 1))[..., None], w_)
    # floor: green glazed tiles, a carpet that leads to the khan
    i, j = np.floor(Xw / 0.14), np.floor(Z_ / 0.14)
    hs = np.modf(np.abs(np.sin(i * 12.9898 + j * 78.233) * 43758.5453))[0]
    g_ = C('#1d5244') + (C('#5d9c78') - C('#1d5244')) * np.clip(0.15 + 0.60 * hs + 0.45 * (n1 - 0.5), 0, 1)[..., None]
    jo = np.clip(seam(Xw / 0.14, 0.030 + 0.8 * px_ / 0.14) + seam(Z_ / 0.14, 0.030 + 1.2 * px_ * Z_ / 0.14), 0, 1) * np.clip(1.6 - Z_ / 2.6, 0, 1)
    g_ = g_ * (1 - 0.62 * jo)[..., None]
    cx_ = Xw + 0.50
    car = np.clip((0.235 - np.abs(cx_)) / (2 * px_) + 0.5, 0, 1) * np.clip((Z_ - 1.32) / (0.02 + px_), 0, 1)
    pat = np.clip(1.3 - np.abs(np.abs(cx_) - 0.195) / 0.013, 0, 1) + np.clip(1.2 - np.abs(np.hypot((np.abs(cx_) - 0.0) / 1.0, (Z_ / 0.30 - np.round(Z_ / 0.30)) * 0.30) - 0.085) / 0.014, 0, 1)
    c_ = C('#a02a22') + (C('#d8a040') - C('#a02a22')) * np.clip(pat, 0, 1)[..., None] * 0.8
    g_ = g_ + (c_ - g_) * car[..., None]
    # ceiling: beams and gilded coffers
    k_ = C('#4a1f14') * (0.75 + 0.5 * n1)[..., None]
    be = np.clip(seam(Xw / 0.40 + 0.25, 0.11) + seam(Z_ / 0.40, 0.13), 0, 1)
    k_ = k_ + (C('#8a4426') - k_) * be[..., None]
    ro = np.hypot(Xw / 0.40 + 0.25 - np.floor(Xw / 0.40 + 0.25) - 0.5, Z_ / 0.40 - np.floor(Z_ / 0.40) - 0.5)
    k_ = k_ + (C('#d09a3c') - k_) * (np.clip(1.4 - np.abs(ro - 0.20) / 0.035, 0, 1) + np.clip(1.4 - ro / 0.06, 0, 1)).clip(0, 1)[..., None] * 0.75
    im = np.where(floor_[..., None], g_, np.where(ceil_[..., None], k_, w_))
    # light: day from the high windows at the left, lamps, a glow at the far end; the corners stay dark
    lt = np.where(floor_, 0.95, np.where(ceil_, 0.40, np.where(Z_ == zr, 0.98, 0.66)))
    lt = lt * (0.62 + 0.55 * np.exp(-((Z_ - 2.6) / 1.9) ** 2)) + 0.55 * np.exp(-(((XN - 0.79) / 0.17) ** 2 + ((YN - 0.40) / 0.16) ** 2))
    lt = lt * (1 - 0.45 * np.clip((0.02 - XN) / 0.27, 0, 1) ** 1.5)
    im = im * lt[..., None] * C('#ffe6c4')
    hz_ = np.clip((Z_ - 1.4) / 3.2, 0, 1) ** 1.2 * 0.38
    im = im + (C('#c98a52') - im) * hz_[..., None]
    cv._own()[:] = np.clip(im, 0, 1)
    for X0_ in (-1.30, 0.34):                                                                        # the painted beams that lie on the two rows of columns
        zp = np.where(dx * X0_ > 1e-4, X0_ / np.where(np.abs(dx) < 1e-4, 1e-4, dx), 99.0)
        yp, pz = dy * zp, 1.2 * zp / U
        m = np.clip((yp + 0.93) / pz + 0.5, 0, 1) * np.clip((-0.72 - yp) / pz + 0.5, 0, 1) * (zp < zb) * (zp > 0.7)
        t = zp / 0.34
        o_ = np.hypot((t - np.round(t)) * 0.34, yp + 0.825)
        bc = np.where((np.round(t) % 2 > 0)[..., None], C('#2b5f92'), C('#2f7c5a'))
        bc = bc + (C('#e0aa44') - bc) * np.clip(np.clip((0.052 - o_) / pz, 0, 1) - np.clip((0.030 - o_) / pz, 0, 1) + np.clip((0.013 - np.abs(np.abs(yp + 0.825) - 0.088)) / pz, 0, 1) + np.clip((0.012 - np.abs(np.abs(t - np.round(t)) - 0.5) * 0.34) / pz, 0, 1), 0, 1)[..., None]
        bc = bc + (C('#c98a52') - bc) * (np.clip((zp - 1.4) / 3.2, 0, 1) ** 1.2 * 0.45)[..., None]
        v_ = cv._own()
        v_ += (bc * 0.80 - v_) * m[..., None]
    a, b = (Xw - 0.10) - 0.12 * (Z_ - 1.2), Z_ - 1.20                                                  # sunlight from a window behind us lies on the tiles
    m = np.clip((0.215 - np.abs(a)) / 0.012, 0, 1) * np.clip((0.150 - np.abs(b)) / 0.010, 0, 1) * floor_ * (1 - 0.60 * np.clip(seam(a / 0.108, 0.07) + seam(b / 0.10, 0.09), 0, 1))
    cv.add('#ffd49a', blur(m, 0.0025) * 0.40)
    # windows high up in the left wall, and the light that falls through them
    for zw in (2.25, 2.95, 3.65):
        W_ = [q(-xl, -0.66, zw), q(-xl, -0.66, zw + 0.36), q(-xl, -0.26, zw + 0.36), q(-xl, -0.26, zw)]
        cv.over('#5a2a18', blur(poly([(x_ + 0.012 * g, y_ + 0.012 * e) for (x_, y_), (g, e) in zip(W_, ((-1, -1), (1, -1), (1, 1), (-1, 1)))]), 0.001))
        m = poly(W_)
        cv.over(vgrad('#fff6da', '#ffd893', W_[0][1], W_[3][1]), m)
        for t in (0.143, 0.286, 0.429, 0.571, 0.714, 0.857):
            p0, p1 = q(-xl, -0.66, zw + 0.36 * t), q(-xl, -0.26, zw + 0.36 * t)
            cv.over('#8a4a26', line([p0, p1], 0.0022) * m * 0.9)
        for t in (-0.60, -0.54, -0.38, -0.32):
            cv.over('#8a4a26', line([q(-xl, t, zw), q(-xl, t, zw + 0.36)], 0.0022) * m * 0.9)
        for (t0, t1) in ((-0.54, -0.38),):
            cv.over('#8a4a26', lines([(q(-xl, t0, zw + 0.36 * i / 7), q(-xl, t1, zw + 0.36 * (i + 1) / 7)) for i in range(7)] + [(q(-xl, t1, zw + 0.36 * i / 7), q(-xl, t0, zw + 0.36 * (i + 1) / 7)) for i in range(7)], 0.0020) * m * 0.8)
        cv.add('#ffe6b4', blur(m, 0.030) * 0.55)
        e0, e1 = q(-0.75, 0.48, zw - 0.55), q(-0.30, 0.48, zw - 0.25)
        cv.add('#ffe0a8', blur(poly([W_[0], W_[1], e1, e0]) * np.clip(1.15 - (YN - W_[0][1]) / (e0[1] - W_[0][1]), 0, 1), 0.010) * 0.30)

    # ---- the far end: two flights of steps, the khan and his wife high up under a canopy
    k = Clay(0.60, 0.15, 1.00, 0.56)
    kx = vx - 0.50 / zb
    cv.over('#e9c070', blur(ell(kx, 0.345, 0.115, 0.105), 0.010) * 0.55)
    cv.over('#d8a848', lines([((kx + g * 0.012, 0.208), (kx + g * 0.055, 0.150)) for g in (-1, 1)] + [((kx, 0.205), (kx, 0.150))], 0.0024) * 0.8)
    k.ell(kx, 0.352, -0.03, 0.072, 0.082, 0.006, col=gd, mt=0.5)                                      # a golden disc behind the throne
    k.ell(kx, 0.352, -0.028, 0.061, 0.071, 0.006, col='#a3281f', mt=0.0)
    for i in range(16):
        t = i * math.pi / 8
        k.ell(kx + 0.0665 * math.cos(t), 0.352 + 0.0765 * math.sin(t), -0.022, 0.0055, col='#f0c860', mt=0.4)
    k.skirt(kx, 0.232, 0.262, 0.100, 0.118, -0.02, 0.35, '#c9d4e4', 9, 0.06, hem=0.10)                # the canopy
    k.ell(kx, 0.232, -0.02, 0.100, 0.022, 0.030, col='#2f5f9a')
    k.ell(kx, 0.208, -0.01, 0.010, 0.012, 0.010, col='#f0c860', mt=0.5)
    k.ell(kx, 0.456, -0.02, 0.070, 0.024, 0.020, col='#7c1f1a', p=8)                                    # the high seat
    k.field(kx - 0.066, 0.444, kx + 0.066, 0.524, lambda X_, Y_: np.where(np.abs(X_ - kx) < 0.066, 0.0 + 0.004 * (np.abs(np.modf((X_ - kx + 1) / 0.022)[0] - 0.5) < 0.40), -9.0), 0, '#8e241c')
    for i in range(6):
        k.ell(kx - 0.055 + 0.022 * i, 0.486, 0.004, 0.0068, 0.0140, 0.003, col='#e0aa44', mt=0.3)
    for y in (0.446, 0.521):
        k.limb([(kx - 0.068, y, 0.005, 0.0042), (kx + 0.068, y, 0.005, 0.0042)], 0, '#e0aa44', mt=0.4)
    for g in (-1, 1):                                                                                   # steps up at one side, down at the other
        for i in range(8):
            t = i / 7.0
            k.ell(kx + g * (0.076 + 0.052 * t), 0.4505 + 0.0700 * t + 0.006, 0.012, 0.0085, 0.0075, 0.012, col='#d9c9ae', p=6)
            k.ell(kx + g * (0.076 + 0.052 * t), 0.4505 + 0.0700 * t + 0.020 + 0.03 * (1 - t), 0.006, 0.0085, 0.014 + 0.028 * (1 - t), 0.010, col='#a8896a', p=6)
        k.limb([(kx + g * 0.070, 0.424, 0.024, 0.0036), (kx + g * 0.134, 0.500, 0.024, 0.0036)], 0, '#e0aa44', mt=0.4)
        for t in (0.0, 0.5, 1.0):
            k.limb([(kx + g * (0.070 + 0.064 * t), 0.424 + 0.076 * t, 0.024, 0.0030), (kx + g * (0.070 + 0.064 * t), 0.450 + 0.074 * t, 0.024, 0.0030)], 0, '#e0aa44', mt=0.4)
    for (x_, e, c, hat) in ((kx - 0.014, 1.0, '#e9e4d6', 'fur'), (kx + 0.036, 0.84, '#b8323a', 'boq')):
        k.skirt(x_, 0.392, 0.440, 0.0125 * e, 0.0270 * e, 0.01, 0.7, c, 5, 0.10, hem=0.15)
        k.limb([(x_ - 0.017 * e, 0.394, 0.022, 0.0085 * e), (x_, 0.385, 0.024, 0.0100 * e), (x_ + 0.017 * e, 0.394, 0.022, 0.0085 * e)], 0.004, c)
        for g in (-1, 1):
            k.limb([(x_ + g * 0.018 * e, 0.394, 0.024, 0.0068 * e), (x_ + g * 0.023 * e, 0.412, 0.028, 0.0062 * e), (x_ + g * 0.010 * e, 0.420, 0.034, 0.0050 * e)], 0.002, c)
        k.ell(x_, 0.366, 0.028, 0.0088 * e, 0.0112 * e, 0.0090 * e, col='#d8a070')
        for g in (-1, 1):
            k.tint(x_ + g * 0.0036 * e, 0.3655, 0.0020, 0.0013, '#1c1210', 0.9)
        if hat == 'fur':
            k.limb([(x_ - 0.004, 0.3745, 0.034, 0.0022), (x_, 0.3725, 0.036, 0.0024), (x_ + 0.004, 0.3745, 0.034, 0.0022)], 0, '#2a1a12')
            k.ell(x_, 0.379, 0.034, 0.0030, 0.0050, 0.003, col='#2a1a12')
            k.ell(x_, 0.3565, 0.030, 0.0130, 0.0056, 0.0120, col='#4a3222')
            k.ell(x_, 0.3480, 0.026, 0.0085, 0.0085, 0.0085, k=0.002, col='#d8a83c')
        else:
            k.limb([(x_, 0.357, 0.030, 0.0060), (x_, 0.338, 0.030, 0.0056), (x_, 0.322, 0.030, 0.0090)], 0, '#c8303a')
            k.ell(x_, 0.318, 0.030, 0.0100, 0.0040, 0.009, col='#e8c050')
    k.fire(cv, haze=('#e0a868', 0.10), line=0.35, **dict(st, light=(-0.45, -0.55, 0.70)))
    cv.add('#ffd890', np.exp(-(((XN - kx) / 0.15) ** 2 + ((YN - 0.37) / 0.14) ** 2)) * 0.16)

    # ---- columns, lamps and guests from the far end to the front
    def column(X0_, Z0_):
        (x_, y1), y0, w = q(X0_, fl, Z0_), vy - ce / Z0_, 0.060 / Z0_
        hz = ('#c98a52', 0.34 * min(1.0, max(0.0, (Z0_ - 1.3) / 2.8)))
        cv.over('#a03a2a', blur(rect(x_ - w * 0.8, y1, x_ + w * 0.8, y1 + 0.30 / Z0_) * np.clip(1 - (YN - y1) / (0.30 / Z0_), 0, 1), 0.004) * 0.34)     # mirrored in the glaze
        c = Clay(x_ - 4 * w, max(-0.02, y0 - 0.01), x_ + 4 * w, y1 + 0.02)
        y0 = vy - 0.72 / Z0_
        c.limb([(x_, max(y0, -0.2) + w, 0, w), (x_, y1 - 1.3 * w, 0, w)], 0, '#a62c1e')
        c.skirt(x_, y1 - 0.62 * w, y1 - 0.20 * w, 1.10 * w, 1.55 * w, 0, 0.85, '#a8a296', 1, 0.0, hem=0.18, top=0.10)
        c.skirt(x_, y1 - 0.20 * w, y1 + 0.16 * w, 1.62 * w, 1.70 * w, -0.1 * w, 0.85, '#8e897e', 1, 0.0, hem=0.18)
        for t in (-0.62, -0.59, -0.40):
            y_ = vy + t / Z0_
            c.limb([(x_ + 1.02 * w * math.sin(t_), y_ + 0.16 * w * math.cos(t_), w * math.cos(t_), 0.11 * w) for t_ in np.linspace(-1.5, 1.5, 11)], 0, '#dda63a', 2, mt=0.5)
        for (t, wd, hh, col) in ((0.035, 1.45, 0.020, '#dda63a'), (0.010, 1.9, 0.022, '#2f6a8a')):                                                 # a capital under the beam
            c.ell(x_, y0 + t / Z0_, 0.0, wd * w, hh / Z0_, 1.5 * w, col=col, p=5)
        c.fire(cv, gloss=0.45, shine=30, haze=hz, line=0.45, **st)

    def lamp(X0_, Y0_, Z0_):
        x_, y_ = q(X0_, Y0_, Z0_)
        e = 1.0 / Z0_
        cv.over('#3a2416', line([(x_, vy - ce / Z0_), (x_, y_ - 0.05 * e)], 0.0022) * 0.8)
        c = Clay(x_ - 0.12 * e, y_ - 0.1 * e, x_ + 0.12 * e, y_ + 0.1 * e)
        c.limb([(x_ + 0.055 * e * math.sin(t), y_ - 0.014 * e * math.cos(t), -0.03 * e * math.cos(t), 0.0070 * e) for t in np.linspace(-math.pi, math.pi, 15)], 0, gd, 2, mt=0.6)
        c.ell(x_, y_ + 0.020 * e, 0, 0.030 * e, 0.022 * e, col=gd, mt=0.6)
        for g in (-1, 0, 1):
            c.limb([(x_ + 0.052 * e * g, y_, 0.0, 0.0030 * e), (x_, y_ - 0.055 * e, 0.0, 0.0030 * e)], 0, gd, mt=0.6)
        c.fire(cv, line=0.4, **st)
        for g in (-0.9, -0.3, 0.35, 0.95):
            fx_, fy_ = x_ + 0.052 * e * g, y_ + (0.008 - 0.016 * (abs(g) < 0.5)) * e
            cv.add('#ffb040', blur(ell(fx_, fy_ - 0.014 * e, 0.030 * e, 0.034 * e), 0.016 * e) * 0.55)
            cv.over('#fff2c0', blur(ell(fx_, fy_ - 0.014 * e, 0.0062 * e, 0.0150 * e), 0.0015))
        cv.add('#ff9c40', np.exp(-(((XN - x_) ** 2 + (YN - y_) ** 2) / (0.17 * e) ** 2)) * 0.20)

    def guest(c, X0_, Z0_, d, coat, hatc, woman, cup=True):
        """a guest who sits on the floor, cup in hand"""
        x_, y_ = q(X0_, fl, Z0_)
        h = 0.46 / Z0_
        ar = ((0.11, 0.24), (0.21, 0.36)) if cup else ((0.10, 0.22), (0.19, 0.17))
        hx, hy = c.folk(x_, y_, h, d, top=coat, low=coat, sit=True, hat='hair' if woman else 'fur', hatc=hatc, skin='#d8a070', hair='#1a1210', arm=ar, slim=1.15)
        if cup:
            c.ell(hx + d * 0.012 * h, hy - 0.012 * h, 0.12 * h, 0.030 * h, 0.022 * h, 0.03 * h, col='#e8ecf2', mt=0.6)
        if woman:                                                                                       # the tall hat of the Mongol ladies
            a_, b_ = x_ + d * 0.006 * h, y_ - 0.475 * h
            c.limb([(a_, b_ - 0.050 * h, 0.03 * h, 0.036 * h), (a_ - d * 0.006 * h, b_ - 0.160 * h, 0.03 * h, 0.033 * h), (a_ - d * 0.012 * h, b_ - 0.235 * h, 0.03 * h, 0.056 * h)], 0, hatc)
            c.ell(a_ - d * 0.012 * h, b_ - 0.275 * h, 0.035 * h, 0.062 * h, 0.018 * h, 0.05 * h, col='#e8c050', mt=0.3)
            c.ell(a_, b_ - 0.045 * h, 0.03 * h, 0.066 * h, 0.022 * h, 0.06 * h, col='#e8c050', mt=0.3)
            c.limb([(a_ - d * 0.012 * h, b_ - 0.29 * h, 0.03 * h, 0.006 * h), (a_ - d * 0.03 * h, b_ - 0.37 * h, 0.03 * h, 0.010 * h)], 0, '#f2f2ee')

    def table(c, X0_, Z0_, w):
        x_, y_ = q(X0_, fl, Z0_)
        e = 1.0 / Z0_
        c.ell(x_, y_ - 0.055 * e, 0, w * e, 0.012 * e, 0.03 * e, col='#b8482a', p=6)
        for g in (-0.85, 0.85):
            c.limb([(x_ + g * w * e, y_ - 0.05 * e, 0.01, 0.008 * e), (x_ + g * w * e, y_, 0.01, 0.008 * e)], 0, '#7a2a18')
        for (a_, b_, cc) in ((-0.55, 0.020, '#e8ecf2'), (0.0, 0.026, '#dda63a'), (0.5, 0.018, '#e8ecf2')):
            c.ell(x_ + a_ * w * e, y_ - 0.074 * e, 0.02 * e, b_ * e, 0.014 * e, 0.02 * e, col=cc, mt=0.7)
            c.ell(x_ + a_ * w * e, y_ - 0.084 * e, 0.02 * e, 0.8 * b_ * e, 0.010 * e, 0.02 * e, col=('#c8823a', '#d8503a', '#e8c878')[int(2 * a_ + 1.2)], mt=0.0)
    men = ('#2f5f9a', '#8a4a2a', '#3f7a52', '#7a2f5a', '#c8913a', '#4a5a7a', '#a83a2a')
    wom = ('#c8323a', '#e0a838', '#3a7a8a', '#a8487a', '#6a8a3a', '#d8602a', '#e8dcc4')
    lad = sorted([(z, 'cl') for z in (4.15, 3.35, 2.65, 2.05, 1.55)] + [(z, 'cr') for z in (4.15, 3.35, 2.65, 2.05, 1.55)] + [(z, 'la') for z in (3.7, 2.35)] +
                 [(z, 'gl') for z in (3.85, 3.55, 3.05, 2.75, 2.40, 2.15, 1.88, 1.66)] + [(z, 'gr') for z in (3.9, 3.5, 3.1, 2.75, 2.4, 2.1, 1.82)], reverse=True)
    for i_, (z, k_) in enumerate(lad):
        hz = ('#d09a62', 0.30 * min(1.0, max(0.0, (z - 1.3) / 2.8)))
        if k_ == 'cl':
            column(-1.30, z)
        elif k_ == 'cr':
            column(0.34, z)
        elif k_ == 'la':
            lamp(-0.92, -0.52, z)
            lamp(-0.06, -0.52, z)
        elif k_ == 'gl':
            x_, y_ = q(-1.04, fl, z)
            dusk3(cv, [(x_ - 0.06 / z, y_ - 0.02 / z), (x_ + 0.25 / z, y_ - 0.01 / z), (x_ + 0.28 / z, y_ + 0.03 / z), (x_ - 0.05 / z, y_ + 0.02 / z)], 0.4, 0.005)
            c = Clay(x_ - 0.3 / z, y_ - 0.42 / z, x_ + 0.4 / z, y_ + 0.05)
            guest(c, -1.04 + 0.03 * math.sin(7 * z), z, 1, men[i_ % 7], ('#c8323a', '#dda63a', '#e8dcc4')[i_ % 3], False, i_ % 3 != 0)
            if i_ % 2:
                table(c, -0.83, z - 0.02, 0.10)
            c.fire(cv, haze=hz, line=0.5, **st)
        else:
            x_, y_ = q(0.17, fl, z)
            dusk3(cv, [(x_ - 0.10 / z, y_ - 0.02 / z), (x_ + 0.18 / z, y_ - 0.02 / z), (x_ + 0.20 / z, y_ + 0.03 / z), (x_ - 0.06 / z, y_ + 0.03 / z)], 0.4, 0.005)
            c = Clay(x_ - 0.3 / z, y_ - 0.50 / z, x_ + 0.3 / z, y_ + 0.05)
            guest(c, 0.17, z, -1, wom[i_ % 7], wom[(i_ * 3 + 2) % 7], True, i_ % 3 != 1)
            c.fire(cv, haze=hz, line=0.5, **st)
    # a cup-bearer on his way up the nave, an envoy who bows and leads a tame leopard
    c = Clay(0.60, 0.35, 1.05, 0.80)
    x_, y_ = q(-0.56, fl, 2.75)
    hx, hy = c.folk(x_, y_, 0.165, 1, top='#3f7a8a', low='#3f7a8a', robe=0.08, hat='fur', hatc='#c8323a', skin='#d8a070', arm=((0.11, 0.66), (0.24, 0.72)))
    c.ell(hx + 0.006, hy - 0.004, 0.02, 0.018, 0.0042, 0.012, col=gd, mt=0.6)
    for a_ in (-0.008, 0.004, 0.016):
        c.ell(hx + a_, hy - 0.012, 0.022, 0.0050, 0.0070, 0.005, col='#e8ecf2', mt=0.6)
    x_, y_ = q(-0.03, fl, 1.80)
    dusk3(cv, [(x_ - 0.03, y_ - 0.01), (x_ + 0.12, y_ - 0.01), (x_ + 0.13, y_ + 0.02), (x_ - 0.02, y_ + 0.02)], 0.4, 0.006)
    c.folk(x_, y_, 0.250, -1, top='#f2ead8', low='#f2ead8', robe=0.06, hat='turban', hatc='#e8963a', skin='#8a5a3c', beard='#1c1410', lean=0.45, arm=((0.18, 0.60), (0.30, 0.66)), sash='#c8323a', wide=0.6)
    hound3(c, x_ - 0.078, y_ + 0.012, 0.125, -1, '#e0a850')
    for (a_, b_) in ((0.02, 0.30), (0.10, 0.22), (0.16, 0.34), (0.05, 0.45), (0.13, 0.50), (-0.02, 0.55), (0.06, 0.62), (0.20, 0.16), (-0.03, 0.40), (0.11, 0.38), (-0.06, 0.70)):
        c.tint(x_ - 0.078 + a_ * 0.125 * 1.0, y_ + 0.012 - b_ * 0.125, 0.0040, 0.0034, '#4a2a10', 0.85)
    c.fire(cv, haze=('#d09a62', 0.08), **st)

    # ---- the tree
    tx, ty, ts = 0.355, 0.895, 0.725
    cv.mul(blur(ell(tx + 0.05, ty + 0.010, 0.38, 0.050), 0.022), 0.55)
    cv.add('#cfdcec', blur(ell(tx, 0.965, 0.10, 0.06), 0.030) * 0.16)
    cv.mul(np.exp(-(((XN - tx) / 0.34) ** 2 + ((YN - 0.36) / 0.30) ** 2)), 0.22)                     # the hall steps back behind the silver
    c = Clay(-0.02, 0.10, 0.74, 1.0, sv)
    M_ = silver_tree(c, tx, ty, ts)
    c.fire(cv, metal=0.92, line=0.60, reach=0.09, rim=('#ffb070', 0.45, 0.9, 0.2), mirror=glass, **st)
    c = Clay(0.15, 0.0, 0.62, 0.24, sv)
    angel(c, tx, 0.232, 0.178)
    c.fire(cv, metal=0.58, line=0.5, **st)
    for g in (-1, 1):
        c = Clay(tx + g * 0.200 - 0.16, 0.55, tx + g * 0.200 + 0.16, 1.0, sv)
        lions4(c, tx + g * 0.205, 0.905 - 0.555 * 0.455, 0.455, sv, bold=True, one=g)
        c.fire(cv, metal=0.90, line=0.6, mirror=glass, **st)
    ys = (0.905, 0.910, 0.940, 0.940)
    o = [M_[0], M_[1], M_[2], M_[3]]
    c = Clay(-0.05, 0.75, 0.78, 1.02, sv)
    pl = [(o[i][0] + leap(o[i][0]) * (1 if o[i][2] > 0 else -1), ys[i], (0.056, 0.056, 0.050, 0.050)[i], drinks[i]) for i in range(4)]
    for (x_, y_, r_, dr) in pl:
        cv.mul(blur(ell(x_ + 0.02, y_ + 1.02 * r_, 0.06, 0.012), 0.008), 0.5)
        bowl(c, x_, y_, r_, sv, dr)
    c.m[:] = np.where(c.z > -5, np.where(np.abs(c.c - C(sv)).sum(-1) < 0.8, 1, 0), 0) * 0.88
    for (x_, y_, r_, dr) in pl:
        c.tint(x_, y_ - 0.01 * r_, 0.93 * r_, 0.215 * r_, dr, 1.0, soft=0.06, mt=0.0)
    c.fire(cv, line=0.6, mirror=glass, **st)
    c = Clay(-0.05, 0.40, 0.78, 1.0)
    streams(c, o, ys)
    c.fire(cv, gloss=0.75, shine=22, line=0.35, cast=0, a=0.94, **st)
    for (x_, y_, e) in ((0.215, 0.205, 1.0), (0.330, 0.255, 0.7), (0.470, 0.215, 1.1), (0.545, 0.330, 0.8), (0.150, 0.350, 0.8), (0.405, 0.330, 0.6), (0.590, 0.445, 0.7), (0.130, 0.470, 0.6)):
        cv.add('#ffffff', blur(union(ell(x_, y_, 0.0170 * e, 0.0016), ell(x_, y_, 0.0016, 0.0230 * e), ell(x_, y_, 0.0050 * e, 0.0050 * e)), 0.0012) * 0.95)        # sparks of light on the silver

    # ---- in front: the friar from Flanders, barefoot, and the proud master from Paris
    c = Clay(-0.27, 0.40, 0.10, 1.05)
    for x_ in (-0.185, -0.080):
        lean3(cv, x_, 0.985, 0.03, 0.12, 0.10, 0.45, 0.008)
    x_, y_, h = -0.190, 0.992, 0.455
    c.folk(x_, y_, h, 1, top='#7a6248', low='#7a6248', robe=0.05, hat='hair', hair='#6a4a30', skin='#e0b490', arm=((0.05, 0.62), (0.13, 0.80)), arm2=((0.14, 0.62), (0.25, 0.56)), beard='#7a5638')
    c.ell(x_ - 0.002 * h, y_ - 0.968 * h, 0.034 * h, 0.040 * h, 0.017 * h, 0.030 * h, ang=-8, col='#e0b490')                                             # tonsure, hood, cord
    c.limb([(x_ - 0.075 * h, y_ - 0.775 * h, 0.05 * h, 0.030 * h), (x_ - 0.010 * h, y_ - 0.768 * h, 0.075 * h, 0.032 * h), (x_ + 0.058 * h, y_ - 0.775 * h, 0.055 * h, 0.026 * h)], 0.006 * h, '#6a543c')
    c.limb([(x_ - 0.088 * h, y_ - 0.545 * h, 0.03 * h, 0.0085 * h), (x_, y_ - 0.530 * h, 0.105 * h, 0.0085 * h), (x_ + 0.085 * h, y_ - 0.545 * h, 0.03 * h, 0.0085 * h)], 0, '#e8dcc0')
    c.limb([(x_ + 0.030 * h, y_ - 0.532 * h, 0.105 * h, 0.0075 * h), (x_ + 0.040 * h, y_ - 0.40 * h, 0.115 * h, 0.0075 * h), (x_ + 0.036 * h, y_ - 0.30 * h, 0.118 * h, 0.0085 * h)], 0, '#e8dcc0')
    x_, y_, h = -0.082, 0.988, 0.440
    c.folk(x_, y_, h, 1, top='#2f62a0', low='#2f62a0', robe=0.25, hat='cap', hatc='#b83a2a', hair='#8a5a30', skin='#e6bc98', arm=((0.12, 0.66), (0.25, 0.78)), arm2=((0.04, 0.60), (0.10, 0.50)), stride=0.16)
    for (g, z) in ((-1, -0.04), (1, 0.01)):                                                          # hose and shoes, a belt with a hammer
        f = 0.16 * 0.42 * g
        c.limb([(x_ + f * 0.8 * h, y_ - 0.34 * h, z * h, 0.037 * h), (x_ + f * 0.95 * h, y_ - 0.17 * h, z * h, 0.036 * h), (x_ + f * h, y_ - 0.045 * h, z * h, 0.027 * h)], 0, '#8e2f2a')
        c.ell(x_ + (f + 0.030) * h, y_ - 0.018 * h, (z + 0.01) * h, 0.052 * h, 0.021 * h, 0.03 * h, col='#3a2a1e')
    c.limb([(x_ - 0.080 * h, y_ - 0.530 * h, 0.03 * h, 0.012 * h), (x_, y_ - 0.515 * h, 0.095 * h, 0.012 * h), (x_ + 0.080 * h, y_ - 0.530 * h, 0.03 * h, 0.012 * h)], 0, '#5a3a22')
    c.limb([(x_ + 0.022 * h, y_ - 0.53 * h, 0.115 * h, 0.009 * h), (x_ + 0.030 * h, y_ - 0.38 * h, 0.125 * h, 0.008 * h)], 0, '#a87a4a')
    c.limb([(x_ - 0.012 * h, y_ - 0.545 * h, 0.12 * h, 0.017 * h), (x_ + 0.056 * h, y_ - 0.540 * h, 0.12 * h, 0.017 * h)], 0, '#5a626e', mt=0.6)
    c.fire(cv, **st)
    # ---- a low table with cups at the right edge
    c = Clay(0.93, 0.78, 1.27, 1.05)
    c.ell(1.115, 0.945, 0.0, 0.130, 0.020, 0.06, col='#b03a24', p=7)
    c.ell(1.115, 0.972, -0.01, 0.122, 0.016, 0.05, col='#7a2418', p=7)
    for x_ in (1.005, 1.225):
        c.limb([(x_, 0.965, 0.02, 0.012), (x_ + 0.004, 1.03, 0.02, 0.010)], 0, '#7a2418')
    for (x_, y_, r_, cc, fo) in ((1.045, 0.905, 0.034, '#dda63a', '#d8503a'), (1.190, 0.912, 0.030, '#c4ccd6', '#e0b060')):
        for (a_, b_) in ((-0.5, 0.1), (0.1, -0.15), (0.55, 0.12), (-0.1, 0.25), (0.3, 0.3)):
            c.ell(x_ + a_ * r_, y_ + b_ * r_ - 0.004, 0.02, 0.40 * r_, col=fo, mt=0.0)
        c.field(x_ - r_, y_, x_ + r_, y_ + r_, lambda X_, Y_, x_=x_, y_=y_, r_=r_: np.where((np.abs(X_ - x_) / r_) ** 2.2 + (np.clip(Y_ - y_, 0, 9) / (0.8 * r_)) ** 2.2 < 1, 0.03 + r_ * np.sqrt(np.clip(1 - ((X_ - x_) / r_) ** 2 - ((Y_ - y_) / (0.8 * r_)) ** 2, 0, 1)), -9.0), 0, cc, 0.8)
    c.limb([(1.118, 0.925, 0.03, 0.022), (1.118, 0.890, 0.03, 0.026), (1.120, 0.855, 0.03, 0.011), (1.124, 0.835, 0.03, 0.013)], 0, sv, mt=0.88)          # an ewer
    c.limb([(1.140, 0.905, 0.03, 0.006), (1.163, 0.885, 0.03, 0.005), (1.168, 0.852, 0.03, 0.005)], 0, sv, mt=0.88)
    c.limb([(1.110, 0.848, 0.03, 0.004), (1.088, 0.860, 0.03, 0.004), (1.094, 0.895, 0.03, 0.004)], 0, sv, mt=0.88)
    c.fire(cv, gloss=0.3, mirror=glass, **st)


@wonder('medieval', 'steppe', tod='dusk', flank=['domes'], people='pilgrims')
def hz_yasawi_mausoleum(cv):
    brick, turq = '#c8a06a', '#3ab4b4'
    # the great ribbed turquoise dome on its tiled drum, behind and to the right; a smaller dome
    S(cv, ell(0.30 if ICON else 0.10, 0.44, 0.07, 0.06) * band(-9, 0.445), '#2a8a9a', bv=0.02, gl=0.6, sh=0.2)
    drum = rect(0.64, 0.38, 0.92, 0.56)
    S(cv, drum, brick, bv=0.01, sh=0.3)
    D(cv, rect(0.64, 0.42, 0.92, 0.50), '#2a5aa8')
    cv.over('#e8d8a8', lines([((x, 0.42), (x + 0.02, 0.46)) for x in np.arange(0.64, 0.92, 0.04)] + [((x + 0.02, 0.46), (x + 0.04, 0.42)) for x in np.arange(0.64, 0.92, 0.04)],
                             mw(0.006, 0.0025)) * 0.7)
    dome = ell(0.78, 0.39, 0.16, 0.20) * band(-9, 0.39)
    S(cv, dome, rgrad(0.72, 0.28, 0.22, '#9af0ec', '#1a7a84'), bv=0.03, gl=0.7, sh=0.3)
    cv.over('#126068', lines([[(0.78 + 0.16 * k * math.cos(math.radians(t)), 0.39 - 0.20 * math.sin(math.radians(t))) for t in np.linspace(0, 180, 18)]
                              for k in (-0.75, -0.45, -0.15, 0.15, 0.45, 0.75)], mw(0.007, 0.003)) * dome * 0.7)
    S(cv, line([(0.78, 0.19), (0.78, 0.13)], mw(0.012, 0.005)), GOLD, bv=0.004, gl=0.7, sh=0.1)
    # the long hall walls with blue glazed-brick lozenges
    hall = rect(0.06 if ICON else -0.12, 0.50, 0.96 if ICON else 1.12, 0.87)
    S(cv, hall, vgrad(lighten(brick, 0.06), darken(brick, 0.15), 0.5, 0.87), bv=0.01, sh=0.3)
    cv.over('#2a5aa8', lines([[(x, 0.56), (x + 0.03, 0.62), (x, 0.68), (x - 0.03, 0.62), (x, 0.56)] for x in np.arange(-0.10, 1.12, 0.08)], mw(0.008, 0.003)) * hall * 0.8)
    D(cv, union(*[parch(x - 0.022, x + 0.022, 0.74, 0.84) for x in np.arange(-0.08, 1.12, 0.08) if not 0.06 < x < 0.70]), '#5a3a22', depth=-1)
    # the huge unfinished portal: bare brick, deep pointed niche, scaffold beams still in the wall, round towers
    for x in (0.10, 0.62):
        S(cv, rect(x - 0.05, 0.17, x + 0.05, 0.87), hgrad(lighten(brick, 0.2), darken(brick, 0.3), x - 0.05, x + 0.05), bv=0.02, gl=0.2, sh=0.35)
    pt = rect(0.14, 0.15, 0.58, 0.87)
    S(cv, pt, vgrad(lighten(brick, 0.1), darken(brick, 0.12), 0.15, 0.87), bv=0.012, gl=0.15, sh=0.4)
    cv.over(darken(brick, 0.3), lines([((0.14, y), (0.58, y)) for y in np.arange(0.18, 0.87, 0.026)], mw(0.005, 0.002)) * pt * 0.35)
    D(cv, parch(0.22, 0.50, 0.40, 0.87, k=0.68), '#4a2e1c', depth=-1)
    cv.over('#2a1a10', parch(0.25, 0.47, 0.44, 0.87, k=0.68) * 0.6)
    S(cv, union(*[rect(x - 0.008, y - 0.006, x + 0.024, y + 0.006) for x in (0.17, 0.53) for y in (0.24, 0.36, 0.48, 0.60, 0.72)]), '#6a4a2a', bv=0.003, sh=0.3)


# ===================================================================================== Renaissance
@wonder('renaissance', 'interior', people='none')
def hz_jikji(cv):
    xa, xb = ends()
    cv.over(vgrad('#5a3a26', '#2a1a10', 0, 0.60), band(-1, 0.60))
    if not ICON:       # a window on the mountain temple, pages drying on a cord
        win = rect(0.84, 0.10, 1.16, 0.46)
        cv.over(vgrad('#9ac0dc', '#e0ecf0', 0.1, 0.46), win)
        S(cv, poly([(0.84, 0.46), (0.95, 0.28), (1.06, 0.36), (1.16, 0.26), (1.16, 0.46)]), '#5a7a5a', bv=0.01, sh=0)
        S(cv, rect(0.96, 0.36, 1.06, 0.42), '#b84a3a', bv=0.004, sh=0)
        ea_roof(cv, 1.01, 0.36, 0.16, 0.05, '#3a3e44', ridge=0.5, under=None, lines_=False)
        S(cv, sub(rect(0.82, 0.08, 1.18, 0.48), win), '#4a2a1a', bv=0.01, sh=0.3)
        thin(cv, line([(-0.24, 0.12), (0.30, 0.16)], mw(0.006, 0.0025)), '#c8b48a', sh=0)
        for x in (-0.18, -0.06, 0.06, 0.18):
            S(cv, rect(x - 0.045, 0.14, x + 0.045, 0.27), '#f2e8d0', bv=0.004, gl=0.2, sh=0.3)
            cv.over('#2a2a2a', lines([((x + k * 0.016, 0.16), (x + k * 0.016, 0.25)) for k in (-2, -1, 0, 1, 2)], mw(0.004, 0.0018)) * 0.6)
    S(cv, poly([(xa, 0.60), (xb, 0.60), (xb, 1.02), (xa, 1.02)]), vgrad('#a83a2a', '#5a1a12', 0.6, 1.0), bv=0.01, gl=0.4, sh=0.2)
    # the open book (second volume of the Jikji), its pages printed in columns
    cov = poly([(0.06, 0.48), (0.38, 0.53), (0.70, 0.48), (0.72, 0.84), (0.38, 0.89), (0.04, 0.84)])
    S(cv, cov, '#7a5a3a', bv=0.01, gl=0.2, sh=0.45)
    for k in (-1, 1):
        pg = poly(bez((0.38, 0.52), (0.38 + k * 0.16, 0.44), (0.38 + k * 0.31, 0.49), 10) + [(0.38 + k * 0.32, 0.82)] +
                  bez((0.38 + k * 0.32, 0.82), (0.38 + k * 0.16, 0.79), (0.38, 0.87), 10))
        S(cv, pg, vgrad('#f6eed8', '#d8c8a0', 0.45, 0.87), bv=0.012, gl=0.3, sh=0.2)
        cv.over('#1e1a16', lines([((0.38 + k * t, 0.53 - 0.05 * math.sin(math.pi * t / 0.31) + 0.02), (0.38 + k * t, 0.78 - 0.03 * math.sin(math.pi * t / 0.31)))
                                  for t in np.arange(0.05, 0.30, 0.035)], mw(0.009, 0.0035)) * pg * 0.55)
        cv.mul(lines([((0.38 + k * t, y), (0.38 + k * t, y + 0.012)) for t in np.arange(0.05, 0.30, 0.035) for y in np.arange(0.52, 0.78, 0.03)], mw(0.012, 0.005)) * pg, 0.0)
    D(cv, line([(0.38, 0.52), (0.38, 0.87)], mw(0.008, 0.003)), '#8a7a5a')
    # a tray of cast metal type and loose sorts
    tray = rect(0.70, 0.66, 0.96, 0.88)
    S(cv, tray, '#6a4424', bv=0.012, gl=0.3, sh=0.45)
    for i in range(4):
        for j in range(3):
            x, y = 0.735 + i * 0.06, 0.70 + j * 0.06
            S(cv, rect(x - 0.022, y - 0.022, x + 0.022, y + 0.022), rgrad(x - 0.01, y - 0.01, 0.04, '#e8c880', '#7a5a2a'), bv=0.006, gl=0.7, sh=0.15, ol=0.4)
    for x, y in ((0.62, 0.92), (0.69, 0.94)):
        S(cv, rect(x - 0.022, y - 0.022, x + 0.022, y + 0.022), rgrad(x - 0.01, y - 0.01, 0.04, '#e8c880', '#7a5a2a'), bv=0.006, gl=0.7, sh=0.3, ol=0.45)
    if not ICON:       # monks setting type and lifting a fresh page
        person(cv, -0.14, 0.94, 0.46, d=1, pose='hold', coat='#6a6a62', legs='#5a5a52', head='none', skin=SKINS[1])
        P = person(cv, 1.12, 0.94, 0.46, d=-1, pose='raise', coat='#7a6a5a', legs='#5a5a52', head='none', skin=SKINS[2])
        hx, hy = P['a1'][1]
        S(cv, rect(hx - 0.05, hy - 0.10, hx + 0.03, hy), '#f6eed8', bv=0.004, gl=0.2, sh=0.3)


@wonder('renaissance', 'desert', tod='noon', flank=['domes'], people='crowd', horizon=0.72)
def hz_registan(cv):
    xa, xb = ends()
    sand, cob, turq, gold = '#d8bc8a', '#1e3c8c', '#36b0bc', '#e8c050'
    cv.over(vgrad('#e2cca0', '#a88a5a', 0.72, 1.0), band(0.72, 1.02))
    cv.over('#8a6a40', lines([((0.5 + t * 0.12, 0.72), (0.5 + t * 1.2, 1.02)) for t in np.linspace(-5, 5, 21)] +
                             [((xa, y), (xb, y)) for y in (0.78, 0.85, 0.94)], mw(0.006, 0.0025)) * band(0.72, 1.02) * 0.3)
    # turquoise ribbed domes behind the side portals
    for x, y in ((0.24, 0.27), (0.76, 0.27)) + (((-0.05, 0.30), (1.05, 0.30)) if not ICON else ()):
        dm = ell(x, y, 0.075, 0.10) * band(-9, y)
        S(cv, rect(x - 0.065, y - 0.01, x + 0.065, y + 0.06), '#3a6ab0', bv=0.006, sh=0.2)
        S(cv, dm, rgrad(x - 0.03, y - 0.06, 0.1, '#9af0ec', '#1a7a84'), bv=0.02, gl=0.7, sh=0.2)
        cv.over('#146a72', lines([((x + k * 0.075, y), (x + k * 0.03, y - 0.09)) for k in (-0.6, -0.2, 0.2, 0.6)], mw(0.006, 0.0025)) * dm * 0.6)

    def portal(Q, lion=False, wings=False):
        def M(pts):
            return poly([Q(u, v) for u, v in pts])
        if wings:      # the madrasa's two-storey arcaded facade running from the portal towards the square's back and out to the side
            for u0, u1 in ((1.0, 1.26),) + (((-0.95, 0.0),) if not ICON else ()):
                S(cv, M([(u0, 0.42), (u1, 0.42), (u1, 1.0), (u0, 1.0)]), sand, bv=0.008, gl=0.15, sh=0.3)
                D(cv, union(*[M([(u + 0.03, vv), (u + 0.09, vv), (u + 0.09, vv + 0.2), (u + 0.03, vv + 0.2)]) for u in np.arange(u0 + 0.01, u1 - 0.08, 0.12) for vv in (0.52, 0.76)]), '#2a3a6a', depth=-1)
                cv.over(cob, lines([[Q(u0, 0.46), Q(u1, 0.46)]], mw(0.01, 0.004)) * 0.8)
        S(cv, M([(0, 0), (1, 0), (1, 1), (0, 1)]), sand, bv=0.012, gl=0.15, sh=0.35)
        S(cv, M([(0.07, 0.05), (0.93, 0.05), (0.93, 1), (0.07, 1)]), cob, bv=0.01, gl=0.3, sh=0.1)
        arch = [(0.20, 1.0), (0.20, 0.42)] + [(0.5 - 0.30 * math.cos(math.radians(a)) * (1 - 0.15 * math.sin(math.radians(a))), 0.42 - 0.24 * math.sin(math.radians(a)) ** 1.3)
                                               for a in np.linspace(0, 180, 15)] + [(0.80, 0.42), (0.80, 1.0)]
        S(cv, M(arch), '#2a4aa0', bv=0.01, gl=0.4, sh=0.1)
        D(cv, M([(u * 0.92 + 0.04, v * 0.9 + 0.1) for u, v in arch]), '#14204a', depth=-1)
        cv.over(gold, lines([[Q(0.07, 0.05), Q(0.93, 0.05), Q(0.93, 1.0)], [Q(0.07, 1.0), Q(0.07, 0.05)], [Q(0.15, 0.12), Q(0.85, 0.12)]], mw(0.008, 0.003)) * 0.8)
        cv.over(turq, lines([[Q(u, 0.25), Q(u + 0.06, 0.31)] for u in np.arange(0.1, 0.85, 0.12)], mw(0.008, 0.003)) * 0.7)
        if lion and not ICON:
            for u in (0.08, 0.92):
                S(cv, M([(u - 0.06, 0.12), (u + 0.06, 0.12), (u + 0.06, 0.18), (u - 0.06, 0.18)]), '#e08a2a', bv=0.004, gl=0.3, sh=0)
                S(cv, ell(*Q(u + (0.08 if u < 0.5 else -0.08), 0.10), 0.018), '#f8d050', bv=0.006, gl=0.6, sh=0)
    for k in (-1, 1):
        x = 0.5 + k * 0.205
        S(cv, rect(min(x, x + k * 0.07), 0.46, max(x, x + k * 0.07), 0.74), sand, bv=0.008, sh=0.3)
        D(cv, union(*[parch(x + k * 0.035 - 0.012, x + k * 0.035 + 0.012, 0.52 + j * 0.11, 0.58 + j * 0.11) for j in range(2)]), '#2a3a6a', depth=-1)
    portal(lambda u, v: (0.37 + 0.26 * u, 0.27 + 0.47 * v))
    portal(lambda u, v: (0.03 + 0.27 * u, (0.15 + 0.16 * u) + ((0.86 - 0.12 * u) - (0.15 + 0.16 * u)) * v), wings=True)
    portal(lambda u, v: (0.97 - 0.27 * u, (0.15 + 0.16 * u) + ((0.86 - 0.12 * u) - (0.15 + 0.16 * u)) * v), lion=True, wings=True)
    if not ICON:       # minarets at the outer corners
        for x in (-0.08, 1.08):
            S(cv, poly([(x - 0.03, 0.88), (x - 0.02, 0.08), (x + 0.02, 0.08), (x + 0.03, 0.88)]), sand, bv=0.012, gl=0.2, sh=0.3)
            cv.over(cob, lines([((x - 0.03, y), (x + 0.03, y + 0.04)) for y in np.arange(0.12, 0.86, 0.06)], mw(0.008, 0.003)) * rect(x - 0.03, 0.08, x + 0.03, 0.88) * 0.6)
            S(cv, rect(x - 0.035, 0.06, x + 0.035, 0.09), turq, bv=0.004, gl=0.4, sh=0.2)


@wonder('renaissance', 'country', tod='day', ground='#8a9a58', horizon=0.62, people='none')
def hz_hwaseong_fortress(cv):
    xa, xb = ends()
    for y, col in ((0.56, '#c8843a'), (0.62, '#a85a2a')):
        K.hills(cv, y, col, 0.05)
    for _ in range(int(40 * (XMAX - XMIN))):
        x, y = xa + (xb - xa) * cv.rng.random(), 0.54 + 0.12 * cv.rng.random()
        cv.over(('#e0a030', '#c8502a', '#8a7a30')[int(cv.rng.integers(3))], ell(x, y, 0.02, 0.016) * 0.8)
    # the wall climbs over the hill from the left and on to the right; dark-brick parapet with crenels
    stone, grey = '#b8b4a8', '#4a4a50'
    def wy(x):
        return 0.60 - 0.05 * math.sin((x + 0.3) * 2.2) if x < 0.5 else 0.58 - 0.12 * (x - 0.5)
    xs = np.linspace(xa, xb, 40)
    wall = poly([(x, wy(x)) for x in xs] + [(xb, 0.86), (xa, 0.86)])
    S(cv, wall, vgrad(lighten(stone, 0.1), darken(stone, 0.2), 0.5, 0.86), bv=0.01, gl=0.15, sh=0.3)
    cv.over('#6a6a64', lines([((xa, y), (xb, y)) for y in np.arange(0.52, 0.86, 0.035)], mw(0.005, 0.002)) * wall * 0.35)
    par = poly([(x, wy(x) - 0.05) for x in xs] + [(x, wy(x)) for x in xs[::-1]])
    S(cv, par, grey, bv=0.006, gl=0.2, sh=0.2)
    D(cv, union(*[rect(x - 0.008, wy(x) - 0.05, x + 0.008, wy(x) - 0.028) for x in np.arange(xa + 0.02, xb, 0.05)]), '#1a1a1e', depth=-1)
    # the gate: granite base with an arched passage, a two-storey pavilion with painted eaves
    cx = 0.5
    S(cv, rect(cx - 0.22, 0.48, cx + 0.22, 0.88), vgrad('#d0ccc0', '#8a867c', 0.48, 0.88), bv=0.012, gl=0.2, sh=0.4)
    cv.over('#6a665e', lines([((cx - 0.22, y), (cx + 0.22, y)) for y in np.arange(0.52, 0.88, 0.045)] +
                             [((x + (0.03 if int(y * 100) % 2 else 0), y), (x + (0.03 if int(y * 100) % 2 else 0), y + 0.045)) for y in np.arange(0.48, 0.88, 0.045) for x in np.arange(cx - 0.20, cx + 0.2, 0.07)],
                             mw(0.005, 0.002)) * rect(cx - 0.22, 0.48, cx + 0.22, 0.88) * 0.4)
    D(cv, union(rect(cx - 0.07, 0.68, cx + 0.07, 0.88), ell(cx, 0.68, 0.07)), '#1e1a16', depth=-1)
    S(cv, rect(cx - 0.17, 0.38, cx + 0.17, 0.48), '#b83a2a', bv=0.006, sh=0.3)
    D(cv, union(*[rect(x - 0.012, 0.38, x + 0.012, 0.48) for x in np.linspace(cx - 0.16, cx + 0.16, 5)]), '#8a2a1e')
    D(cv, rect(cx - 0.17, 0.38, cx + 0.17, 0.405), '#2a8a6a')
    ea_roof(cv, cx, 0.385, 0.54, 0.09, '#3e4248', ridge=0.66, tip=0.05, lift=0.6, under='#2a7a5a')
    S(cv, rect(cx - 0.11, 0.22, cx + 0.11, 0.31), '#b83a2a', bv=0.006, sh=0.3)
    D(cv, rect(cx - 0.11, 0.22, cx + 0.11, 0.245), '#2a8a6a')
    D(cv, union(*[rect(x - 0.03, 0.255, x + 0.03, 0.30) for x in (cx - 0.06, cx + 0.06)]), '#e8d8b0')
    ea_roof(cv, cx, 0.235, 0.40, 0.11, '#3e4248', ridge=0.5, tip=0.05, lift=0.65, under='#2a7a5a')
    if not ICON:       # the beacon tower and the wooden lifting crane of the builders
        S(cv, rect(1.06, 0.30, 1.20, 0.60), '#9a8a7a', bv=0.01, sh=0.3)
        for k in range(5):
            S(cv, rect(1.07 + k * 0.027, 0.24, 1.09 + k * 0.027, 0.30), '#8a7a6a', bv=0.004, sh=0.2)
        fr = [[(-0.20, 0.88), (-0.13, 0.50), (-0.06, 0.88)], [(-0.17, 0.70), (-0.09, 0.70)], [(-0.13, 0.50), (-0.03, 0.56)]]
        thin(cv, lines(fr, mw(0.014, 0.006)), '#7a5a34', sh=0.3)
        wheel(cv, -0.13, 0.56, 0.04, col='#7a5a34', spokes=6)
        thin(cv, line([(-0.03, 0.56), (-0.03, 0.72)], mw(0.004, 0.0018)), '#3a3a3a', sh=0)
        S(cv, rect(-0.06, 0.72, 0.0, 0.76), '#a8a49a', bv=0.004, sh=0.2)
        for i, x in enumerate((-0.22, -0.02, 0.06)):
            person(cv, x, 0.95, 0.17, d=1 if i < 2 else -1, pose='carry' if i == 1 else 'brace', coat=('#e8e0cc', '#c8b48a', '#e8e0cc')[i], legs='#5a4a3a', head='hair')


# ===================================================================================== Industrial
@wonder('industrial', 'town', tod='day', flank=['town'], people='none')
def hz_tomioka_silk_mill(cv):
    brick, timber, roofc = '#b4523a', '#6a5444', '#4a4e56'
    x0, x1 = (0.03, 0.97) if ICON else (-0.18, 1.18)
    wall = rect(x0, 0.48, x1, 0.86)
    S(cv, wall, vgrad(lighten(brick, 0.08), darken(brick, 0.15), 0.48, 0.86), bv=0.008, gl=0.15, sh=0.35)
    cv.over(darken(brick, 0.35), lines([((x0, y), (x1, y)) for y in np.arange(0.50, 0.86, 0.016)], mw(0.004, 0.0018)) * wall * 0.35)
    bays = np.arange(x0, x1 + 0.001, 0.0675 if ICON else 0.068)
    cv.over(timber, lines([((x, 0.48), (x, 0.86)) for x in bays] + [((x0, 0.485), (x1, 0.485)), ((x0, 0.67), (x1, 0.67)), ((x0, 0.855), (x1, 0.855))],
                          mw(0.012, 0.005)) * 0.95)
    cx = 0.5
    wins = Z()
    for i in range(len(bays) - 1):
        xm = (bays[i] + bays[i + 1]) / 2
        if abs(xm - cx) < 0.05:
            continue
        for y0, y1 in ((0.51, 0.63), (0.70, 0.82)):
            wins = union(wins, rect(xm - 0.016, y0 + 0.016, xm + 0.016, y1), ell(xm, y0 + 0.016, 0.016))
    S(cv, wins, '#f2f0ea', bv=0.003, gl=0.3, sh=0.1, ol=0.4)
    D(cv, wins * (1 - lines([((x, 0.5), (x, 0.84)) for x in bays + 0.034], mw(0.008, 0.0035))), '#4a6a84')
    D(cv, union(rect(cx - 0.05, 0.66, cx + 0.05, 0.86), ell(cx, 0.66, 0.05)), '#3a2a20', depth=-1)
    S(cv, sub(ell(cx, 0.66, 0.065), ell(cx, 0.66, 0.05)) * band(-9, 0.665), '#d8c8a8', bv=0.004, gl=0.2, sh=0.1)
    if not ICON:       # an opened bay: the reeling floor under its skylights, women at the reels
        inn = rect(0.62, 0.50, 1.10, 0.85)
        cv.over(vgrad('#f4ecd8', '#c8b090', 0.5, 0.85), inn)
        cv.add('#fff8e0', blur(rect(0.64, 0.50, 1.08, 0.56), 0.01) * 0.6)
        for x in np.arange(0.68, 1.08, 0.10):
            S(cv, rect(x - 0.035, 0.74, x + 0.035, 0.78), '#7a5a3a', bv=0.004, sh=0.2)
            wheel(cv, x, 0.70, 0.03, col='#9a8a6a', spokes=6)
            cv.add('#ffffff', line([(x - 0.03, 0.74), (x, 0.70)], 0.002) * 0.8)
        for i, x in enumerate(np.arange(0.70, 1.08, 0.10)):
            person(cv, x + 0.04, 0.85, 0.17, d=-1, pose='hold', coat=('#3a4a7a', '#7a3a4a', '#3a5a5a', '#5a3a6a')[i % 4], legs='#2a2a3a', head='hair')
        S(cv, sub(rect(0.60, 0.48, 1.12, 0.86), inn), timber, bv=0.006, sh=0.2)
    # the long tiled roof with its raised ventilation ridge
    S(cv, poly([(x0 - 0.02, 0.49), (x0 + 0.03, 0.36), (x1 - 0.03, 0.36), (x1 + 0.02, 0.49)]), vgrad(lighten(roofc, 0.15), darken(roofc, 0.25), 0.36, 0.49), bv=0.01, gl=0.3, sh=0.35)
    cv.over(darken(roofc, 0.35), lines([((x, 0.49), (x + 0.006, 0.36)) for x in np.arange(x0, x1, 0.022)], mw(0.005, 0.002)) * band(0.36, 0.49) * 0.4)
    S(cv, rect(x0 + 0.08, 0.31, x1 - 0.08, 0.365), '#e8e4dc', bv=0.004, sh=0.2)
    cv.over('#5a5a5a', lines([((x, 0.315), (x, 0.36)) for x in np.arange(x0 + 0.09, x1 - 0.08, 0.02)], mw(0.005, 0.002)) * 0.6)
    S(cv, poly([(x0 + 0.06, 0.315), (x0 + 0.09, 0.28), (x1 - 0.09, 0.28), (x1 - 0.06, 0.315)]), roofc, bv=0.006, gl=0.3, sh=0.3)
    # baskets of white cocoons and a skein of raw silk in front
    for x in (0.12, 0.88) if ICON else (-0.06, 0.14, 0.40):
        S(cv, union(ell(x, 0.92, 0.09, 0.035), rect(x - 0.08, 0.87, x + 0.08, 0.92)), '#b08a50', bv=0.008, gl=0.2, sh=0.4)
        S(cv, union(*[ell(x + dx, 0.865 + dy, 0.022, 0.016) for dx, dy in ((-0.05, 0), (-0.015, -0.01), (0.02, 0), (0.05, -0.005), (0.0, 0.01))]), '#fbfaf4', bv=0.01, gl=0.5, sh=0.2)


@wonder('industrial', 'tundra', tod='day', ground=SNOW, people='none')
def hz_trans_siberian_railway(cv):
    xa, xb = ends()
    if ICON:
        for i, x in enumerate(np.arange(-0.02, 1.05, 0.075)):
            K.tree(cv, x, 0.66 + 0.02 * (i % 2), 0.20 + 0.05 * ((i * 3) % 2), kind='pine', leaf='#2a4a34')
        for x, h in ((0.12, 0.40), (0.24, 0.46), (0.70, 0.42), (0.86, 0.48)):
            birch(cv, x, 0.70, h, w=0.016)
        S(cv, poly([(xa, 0.80), (xb, 0.80), (xb, 0.86), (xa, 0.86)]), '#8a8078', bv=0.006, gl=0.1, sh=0.2)
        thin(cv, lines([((xa, 0.80), (xb, 0.80))], mw(0.014, 0.006)), '#5a5a60', sh=0.2)
        tender(cv, 0.11, 0.80, 0.18)
        locomotive(cv, 0.52, 0.80, 0.66, d=1)
        for x, h in ((0.04, 0.80), (0.95, 0.78)):
            birch(cv, x, 0.98, h, w=0.03)
        cv.over(SNOW, blur(band(0.86, 1.02), 0.01) * 0.6)
        return
    # splash: the train crossing a wide Siberian river on an iron truss bridge; the taiga to the horizon
    for i, x in enumerate(np.arange(XMIN, XMAX, 0.06)):
        K.tree(cv, x, 0.60 + 0.015 * (i % 3), 0.13 + 0.04 * ((i * 5) % 3) / 2, kind='pine', leaf=mix('#2a4a34', '#9ab0c0', 0.35))
    cv.over(vgrad('#8ab4cc', '#3a6a88', 0.62, 1.0), band(0.62, 1.02))
    for _ in range(18):
        x, y = XMIN + (XMAX - XMIN) * cv.rng.random(), 0.70 + 0.28 * cv.rng.random()
        cv.over('#eef4f8', ell(x, y, 0.03 + 0.03 * cv.rng.random(), 0.008) * 0.85)
    deck = 0.56
    for x in np.arange(-0.25, 1.30, 0.30):
        S(cv, rect(x - 0.025, deck, x + 0.025, 0.74), '#9a948a', bv=0.008, gl=0.1, sh=0.3)
    for x in np.arange(-0.25, 1.25, 0.30):
        truss_span(cv, x + 0.01, x + 0.29, deck, 0.11)
    S(cv, rect(XMIN - 0.05, deck - 0.004, XMAX + 0.05, deck + 0.012), '#3a3e44', bv=0.004, sh=0.3)
    reflect(cv, 0.66, a=0.25, tint='#3a6a88')
    locomotive(cv, 0.86, deck, 0.34, d=1)
    tender(cv, 0.64, deck, 0.09)
    for i, x in enumerate((0.48, 0.32, 0.16, 0.0, -0.16)):
        carriage(cv, x, deck, 0.155, col=('#3a5a3a', '#2a4a6a')[i % 2])
    # the wooden station on the near bank, settlers waiting
    S(cv, rect(-0.25, 0.86, 0.10, 1.02), '#e8eef2', bv=0.01, sh=0.2)
    house(cv, -0.12, 0.92, 0.22, 0.12, wall='#8a6a4a', roof='gable', roofc='#5a6a5a', courses='timber', windows='rows')
    for i, x in enumerate((0.02, 0.08, 0.14, 0.20)):
        person(cv, x, 0.97, 0.15, d=-1, pose='stand' if i % 2 else 'carry', coat=('#5a3a2a', '#3a4a5a', '#7a2a2a', '#4a4a3a')[i], legs='#2a2a2a', head='cap' if i % 2 else 'hood')


@wonder('industrial', 'forest', tod='day', people='none')
def hz_meiji_jingu(cv):
    xa, xb = ends()
    # a deep planted forest: dark canopy, tall trunks, shafts of sunlight; a broad gravel path
    can = band(-1, 0.78) * (1 - blur(ell(0.5, 0.06, 0.12, 0.14), 0.04))
    cv.over(vgrad('#2a4a28', '#162a16', 0.0, 0.78), can)
    n = noise(cv.rng, 10, 3)
    cv.over('#3e6a34', np.clip((n - 0.5) * 3, 0, 1) * can * 0.6)
    for i, x in enumerate(np.arange(xa, xb, 0.055)):
        if 0.36 < x < 0.64:
            continue
        w = 0.012 + 0.012 * ((i * 7) % 3)
        S(cv, rect(x - w, 0.10 + 0.1 * ((i * 3) % 4) / 4, x + w, 0.80), '#3a2a1e', bv=0.004, gl=0.1, sh=0.1, ol=0.3)
    for x in (0.18, 0.80) + ((-0.12, 1.12) if not ICON else ()):
        cv.add('#fff4c0', blur(poly([(x, -0.05), (x + 0.07, -0.05), (x + 0.20, 0.92), (x + 0.10, 0.92)]), 0.03) * 0.16)
    cv.over(vgrad('#3a5a30', '#24401e', 0.78, 1.0), band(0.78, 1.02))
    path = poly([(0.44, 0.62), (0.56, 0.62), (0.84, 1.02), (0.16, 1.02)])
    cv.over(vgrad('#a8a49a', '#dcd8cc', 0.62, 1.0), path)
    cv.mul(path * np.clip((noise(cv.rng, 40, 1) - 0.5) * 2, 0, 1), 0.15)
    if not ICON:       # the shrine's copper-green roof beyond, worshippers walking
        S(cv, rect(0.43, 0.56, 0.57, 0.62), '#c8b48a', bv=0.004, sh=0.2)
        ea_roof(cv, 0.5, 0.565, 0.22, 0.06, '#5aa08a', ridge=0.7, tip=0.02, lift=0.4, under=None)
        for i, (x, y, s) in enumerate(((0.38, 0.86, 0.18), (0.60, 0.80, 0.14), (0.70, 0.93, 0.20), (0.30, 0.97, 0.22))):
            person(cv, x, y, s, d=1 if i % 2 else -1, pose='walk', coat=('#2a2a2e', '#5a6a7a', '#e8e0d0', '#3a3a4a')[i], legs='#2a2a2e', head='hair')
    # the great torii of plain cypress
    wood = '#8e7660'
    for k in (-1, 1):
        x = 0.5 + k * 0.26
        S(cv, poly([(x - 0.045, 0.94), (x + 0.045, 0.94), (x + 0.035 - k * 0.012, 0.22), (x - 0.035 - k * 0.012, 0.22)]),
          hgrad(lighten(wood, 0.15), darken(wood, 0.25), x - 0.045, x + 0.045), bv=0.012, gl=0.2, sh=0.4)
        S(cv, rect(x - 0.06, 0.90, x + 0.06, 0.94), darken(wood, 0.3), bv=0.006, sh=0.3)
    S(cv, rect(0.15, 0.34, 0.85, 0.385), wood, bv=0.01, gl=0.2, sh=0.4)
    S(cv, rect(0.48, 0.22, 0.52, 0.34), wood, bv=0.006, gl=0.2, sh=0.3)
    S(cv, rect(0.12, 0.205, 0.88, 0.245), darken(wood, 0.05), bv=0.008, gl=0.2, sh=0.35)
    kas = poly(bez((0.03, 0.12), (0.5, 0.20), (0.97, 0.12), 16) + bez((0.93, 0.19), (0.5, 0.235), (0.07, 0.19), 16))
    S(cv, kas, vgrad(lighten(wood, 0.1), darken(wood, 0.3), 0.12, 0.23), bv=0.012, gl=0.25, sh=0.45)


# ===================================================================================== Atomic
@wonder('atomic', 'coast', tod='day', people='none')
def hz_tanegashima_space_center(cv):
    xa, xb = ends()
    # a green cape above a white beach and the blue sea
    cape = poly([(xa, 0.66), (0.10, 0.64), (0.62, 0.66), (0.80, 0.70), (0.92, 0.80), (xb, 0.86), (xb, 1.02), (xa, 1.02)])
    S(cv, cape, vgrad('#6aaa4a', '#3a6a2a', 0.64, 1.0), bv=0.01, gl=0.1, sh=0.2)
    cv.over('#f4f0e0', line(bez((0.62, 0.665), (0.84, 0.70), (xb, 0.87), 14), mw(0.02, 0.008)) * 0.9)
    S(cv, rect(0.24, 0.74, 0.66, 0.80), '#b8b8b4', bv=0.008, gl=0.1, sh=0.3)
    # the tall service tower
    tw = rect(0.66, 0.18, 0.76, 0.76)
    S(cv, tw, '#d8dce2', bv=0.006, gl=0.3, sh=0.35)
    cv.over('#6a7480', lines([((0.66, y), (0.76, y + 0.05)) for y in np.arange(0.18, 0.74, 0.05)] + [((0.76, y), (0.66, y + 0.05)) for y in np.arange(0.18, 0.74, 0.05)],
                             mw(0.006, 0.0025)) * tw * 0.8)
    S(cv, rect(0.60, 0.17, 0.80, 0.20), '#c84a2a', bv=0.004, sh=0.2)
    # the rocket rising on its flame: a white core with two solid boosters
    y0 = 0.68
    puffs(cv, [(0.30 + 0.06 * i, 0.79 - 0.012 * (i % 2), 0.08 + 0.01 * (i % 3)) for i in range(7)] + (
        [(x, 0.80, 0.09) for x in np.arange(XMIN, 0.25, 0.09)] + [(x, 0.80, 0.09) for x in np.arange(0.70, XMAX, 0.09)] if not ICON else []), col='#f2f2f0', a=0.95)
    fire_jet(cv, (0.47, y0), (0.47, 0.84), 0.06, 0.10)
    for x in (0.41, 0.53):
        fire_jet(cv, (x, y0 - 0.01), (x, 0.80), 0.03, 0.06)
    cv.glow(ell(0.47, 0.76, 0.12, 0.06), '#ffb040', 0.06, 0.8)
    for x in (0.41, 0.53):
        S(cv, union(rect(x - 0.022, 0.40, x + 0.022, y0 - 0.01), poly([(x - 0.022, 0.40), (x, 0.35), (x + 0.022, 0.40)])), '#f4f4f2', bv=0.01, gl=0.5, sh=0.3)
    core = union(rect(0.445, 0.16, 0.495, y0), ell(0.47, 0.16, 0.025, 0.06) * band(-9, 0.16))
    S(cv, core, hgrad('#ffffff', '#b8bcc4', 0.445, 0.495), bv=0.012, gl=0.6, sh=0.35)
    D(cv, union(band(0.30, 0.312), band(0.50, 0.512)) * core, '#4a5a7a')
    if not ICON:       # spectators on a distant beach
        for i, x in enumerate(np.arange(0.96, 1.22, 0.05)):
            person(cv, x, 0.95, 0.11, d=-1, pose='raise' if i % 3 == 0 else 'stand', coat=('#e84a3a', '#3a7ac8', '#f2f2f0', '#e8b030')[i % 4], legs='#3a3a4a', head='hair')


@wonder('atomic', 'sea', tod='dusk', people='none', horizon=0.70)
def hz_akashi_kaikyo_bridge(cv):
    xa, xb = ends()
    if not ICON:       # city lights on one shore, a green island on the other
        S(cv, poly([(XMIN - 0.05, 0.70), (XMIN - 0.05, 0.62), (-0.06, 0.66), (0.02, 0.70)]), '#3a3a4a', bv=0.004, sh=0)
        for x in np.arange(XMIN, 0.0, 0.025):
            h = 0.02 + 0.06 * cv.rng.random()
            S(cv, rect(x, 0.70 - h, x + 0.02, 0.70), '#4a4a5e', bv=0.002, sh=0, ol=0.2)
            glowdot(cv, x + 0.01, 0.70 - h * 0.5, 0.004, '#ffd890', 0.7)
        S(cv, poly([(1.0, 0.70), (1.08, 0.64), (1.20, 0.62), (XMAX + 0.05, 0.64), (XMAX + 0.05, 0.70)]), '#3a6a3a', bv=0.01, sh=0)
    deck = 0.60
    T = (0.25, 0.75)
    top = 0.12

    def cab(x):
        if T[0] <= x <= T[1]:
            return deck - 0.05 - (deck - 0.05 - top) * ((x - 0.5) / 0.25) ** 2
        xe = xa if x < T[0] else xb
        tx = T[0] if x < T[0] else T[1]
        t = (x - tx) / (xe - tx)
        return top + (deck - 0.02 - top) * t - 0.06 * math.sin(math.pi * t)
    xs = np.linspace(xa, xb, 90)
    S(cv, lines([((x, cab(x)), (x, deck)) for x in np.arange(xa, xb, 0.022)], mw(0.004, 0.0018)), '#e8eaee', bv=0, gl=0.2, sh=0, ol=0.2)
    for x in T:
        for dx in (-0.028, 0.028):
            S(cv, poly([(x + dx - 0.016, deck + 0.10), (x + dx + 0.016, deck + 0.10), (x + dx * 0.7 + 0.012, top - 0.01), (x + dx * 0.7 - 0.012, top - 0.01)]),
              hgrad('#ffffff', '#a8b0b8', x + dx - 0.016, x + dx + 0.016), bv=0.008, gl=0.5, sh=0.3)
        S(cv, union(*[rect(x - 0.03, y, x + 0.03, y + 0.014) for y in (top + 0.01, 0.30, 0.45)]), '#d8dce2', bv=0.004, gl=0.4, sh=0.2)
        cv.over('#8a929c', lines([((x - 0.025, y), (x + 0.025, y + 0.15)) for y in (0.15, 0.31)] + [((x + 0.025, y), (x - 0.025, y + 0.15)) for y in (0.15, 0.31)],
                                 mw(0.006, 0.0025)) * 0.8)
    S(cv, line([(x, cab(x)) for x in xs], mw(0.014, 0.006)), '#f2f2f0', bv=0.004, gl=0.6, sh=0.3)
    gird = rect(xa, deck, xb, deck + 0.035)
    S(cv, gird, '#e8eaee', bv=0.006, gl=0.4, sh=0.35)
    cv.over('#7a828c', lines([((x, deck), (x + 0.02, deck + 0.035)) for x in np.arange(xa, xb, 0.02)], mw(0.005, 0.002)) * gird * 0.6)
    reflect(cv, 0.70, a=0.40, tint='#3a3a6a')
    ship(cv, 0.40, 0.86, 0.26, kind='liner', d=1, hull='#2a2a34', upper='#e8e4dc', funnel='#c8a030')
    if not ICON:
        ship(cv, 1.10, 0.80, 0.16, kind='tug', d=-1, hull='#5a2a2a')


# ===================================================================================== Information
@wonder('information', 'country', tod='dawn', people='none', horizon=0.40)
def hz_fast_telescope(cv):
    xa, xb = ends()
    for i, x in enumerate(np.arange(xa + 0.03, xb, 0.12)):
        karst(cv, x, 0.44, 0.13 + 0.02 * (i % 2), 0.18 + 0.05 * ((i * 5) % 3) / 2, mix('#3a7a4a', '#d8b0c0', 0.3), sh=0)
    cv.over('#f8e8f0', blur(band(0.40, 0.47), 0.02) * 0.45)
    for x, h in ((0.02, 0.36), (0.98, 0.32)) + (((-0.16, 0.30), (1.15, 0.36)) if not ICON else ()):
        karst(cv, x, 0.70, 0.22, h, '#2e7034')
    cx, cy, rx, ry = 0.5, 0.66, 0.40, 0.155
    tow = [(cx + (rx + 0.03) * math.cos(math.radians(a)), cy + (ry + 0.012) * math.sin(math.radians(a))) for a in range(0, 360, 60)]
    for x, y in tow:
        if y < cy:
            S(cv, line([(x, y), (x, y - 0.26)], mw(0.012, 0.005)), '#c8ccd2', bv=0.004, gl=0.5, sh=0.2)
    S(cv, ell(cx, cy + 0.015, rx + 0.04, ry + 0.035), '#2e5a2e', bv=0.02, sh=0.2)
    dish = ell(cx, cy, rx, ry)
    S(cv, dish, vgrad('#f4f6f8', '#8a94a0', cy - ry, cy + ry), bv=0.02, gl=0.6, sh=0.2)
    cv.mul(ell(cx, cy - ry * 0.35, rx * 0.86, ry * 0.6), 0.10)
    cv.over('#6a7480', lines([((cx + t, cy - ry), (cx + t + 0.18, cy + ry)) for t in np.arange(-0.6, 0.45, 0.04)] +
                             [((cx + t, cy - ry), (cx + t - 0.18, cy + ry)) for t in np.arange(-0.45, 0.6, 0.04)] +
                             [((cx - rx, y), (cx + rx, y)) for y in np.arange(cy - ry, cy + ry, 0.022)], mw(0.004, 0.0016)) * dish * 0.45)
    S(cv, ring(cx, cy, rx, ry, mw(0.012, 0.005)), '#9aa2ac', bv=0.004, gl=0.6, sh=0)
    cab = (cx + 0.02, 0.40)
    tops = [(x, y - 0.26) for x, y in tow]
    cv.over('#e8ecf0', lines([(t, cab) for t in tops], mw(0.005, 0.002)) * 0.9)
    for x, y in tow:
        if y >= cy:
            S(cv, line([(x, y), (x, y - 0.26)], mw(0.014, 0.006)), '#d8dce2', bv=0.004, gl=0.5, sh=0.2)
    S(cv, regpoly(cab[0], cab[1], 0.035, 6), '#4a4e56', bv=0.008, gl=0.6, sh=0.3)
    cv.over('#fff2f4', blur(band(0.80, 0.90), 0.02) * 0.35)


@wonder('information', 'sea', tod='day', people='none', horizon=0.52, water='#3a8a84', clouds=0.15)
def hz_hong_kong_zhuhai_macao_bridge(cv):
    LIT, SHD = '#ffe2b0', '#6f92b8'
    sun = np.array((-0.60, 0.215, 0.80))
    sun /= np.linalg.norm(sun)
    cam = B3Cam((0.0, 80.0, 0.0), 0.0, 0.0, 0.90, 0.47, 0.32) if not ICON else B3Cam((4.0, 84.0, 62.0), 2.0, 0.0, 0.92, 0.42, 0.36)
    hz = cam.cy
    rn = np.random.default_rng(2018)
    e = cam.e
    air = lambda c, D_, k=2600.0, h='#d6dfe2': c + (C(h) - c) * (1 - np.exp(-np.maximum(D_, 0) / k))[..., None]
    # ------------------------------------------------------------------------------- morning: the sun above the hills of Lantau
    dsun = float(sun @ cam.w)
    sx, sy = cam.cx + cam.f * float(sun @ cam.r) / dsun, cam.cy - cam.f * float(sun @ cam.u) / dsun
    KS.free_sky(cv, '#3f8ad0', '#fbe2b4', '#fff4da', horizon=hz, clouds=0.66, shade='#a9b2c8', glow_=0.10)
    r = np.hypot(XN - max(sx, XMIN + 0.02), YN - sy)
    cv.add('#ffcf80', np.exp(-(r / 0.34) ** 2) * 0.55 * (YN < hz + 0.02))
    cv.add('#fff2cc', np.exp(-(r / 0.10) ** 2) * 0.80 * (YN < hz + 0.02))
    cv.over('#fffbe8', ell(max(sx, XMIN + 0.02), sy, 0.030))

    def ridge(x0, x1, h, seed, c0, c1, k, y=hz):
        xs = np.linspace(x0, x1, 160)
        t = (xs - x0) / (x1 - x0)
        n = b3_tx(xs * 0.42 + 0.17 * seed, np.full_like(xs, 0.13 * seed), 1.9, 141)
        n2 = b3_tx(xs * 1.7, np.full_like(xs, 0.31 * seed), 1.4, 142)
        yy = y - h * np.clip(np.sin(np.pi * np.clip(t, 0, 1)) ** 0.6 * (0.62 + 0.30 * n + 0.05 * n2), 0.0, 1.4)
        top = np.interp(XN[0], xs, yy, left=y, right=y)
        m = np.clip((YN - top[None, :]) * U + 0.5, 0, 1) * (YN < y + 0.002)
        dn = np.clip((YN - top[None, :]) / max(h, 1e-3), 0, 1.4)
        rv = np.abs(b3_tx(XN * 0.95 + 0.3 * seed + 0.10 * dn, YN * 0.55, 1.7, 143)) + 0.35 * np.abs(b3_tx(XN * 2.1 + 0.25 * dn, YN * 1.0, 1.4, 144))      # ravines that run down the slopes
        g = np.gradient(KS.L2.gauss(rv.astype(np.float32), 0.0016 * U), axis=1) * U * 0.013
        c = b3_ramp(0.18 + 0.62 * dn + np.clip(g, -0.24, 0.24), (0, c0), (1, c1))
        cv.img = (cv.img * (1 - m[..., None] * k) + c * m[..., None] * k).astype(np.float32)
    ridge(XMIN - 0.4, 0.72, 0.135, 3, '#8fb0c4', '#d8dcd0', 0.90)
    ridge(XMIN - 0.2, 0.40, 0.082, 8, '#4f8a78', '#a8c4a8', 0.92)
    ridge(0.95, XMAX + 0.5, 0.060, 5, '#7fa8bc', '#cfdadc', 0.80)
    x = 0.56                                                                                                   # the towers of the city in the haze
    while x < XMAX + 0.05 and not ICON:
        w = rn.uniform(0.007, 0.016)
        h = 0.020 + 0.075 * rn.random() ** 2.2 * (0.35 + 0.65 * math.exp(-((x - 0.80) / 0.17) ** 2)) + 0.045 * math.exp(-((x - 1.10) / 0.06) ** 2) * rn.random()
        c = mix('#86a6bc', '#d3dbdc', rn.uniform(0.25, 0.65))
        b3_fill(cv, [(x, hz + 0.001), (x, hz - h), (x + w * 0.5, hz - h - 0.003 * (rn.random() < 0.4)), (x + w, hz - h), (x + w, hz + 0.001)], c)
        b3_fill(cv, [(x, hz), (x, hz - h), (x + 0.28 * w, hz - h), (x + 0.28 * w, hz)], '#f4dfb4', 0.75)
        if rn.random() < 0.15:
            b3_ln(cv, [(x + w / 2, hz - h), (x + w / 2, hz - h - 0.014)], 0.0014, c)
        x += w * rn.uniform(0.9, 1.7)
    # ------------------------------------------------------------------------------- the sea
    b3_sea(cv, cam, 0.0, sun, '#3f9c98', '#0f6f78', ('#f2dfba', '#a9cbd8', '#4a92cc'), '#ffd592')
    cv.over('#efe2c4', np.exp(-((YN - hz) / 0.010) ** 2) * 0.55)

    # the line of the road: from the lower left in a long S to the island
    LINE = [(-72, 20, 30), (-46, 20, 72), (-8, 20, 114), (32, 20.5, 152), (58, 22, 196), (46, 24, 244), (2, 25, 284), (-46, 24, 322), (-66, 21, 368), (-44, 15, 416), (0, 8, 452), (44, 5, 482), (80, -1, 520)]
    P, T_, s = b3_spline(LINE, 190)
    Nn = np.stack([T_[:, 2], np.zeros(len(T_)), -T_[:, 0]], 1)
    Nn /= np.linalg.norm(Nn, axis=1)[:, None]                                                                  # to the right of the road
    at = lambda z: int(np.abs(P[:, 2] - z).argmin())
    rows = lambda vs, ys, a=0, b=None: [[P[i] + Nn[i] * v + np.array((0, y, 0)) for v, y in zip(vs, ys)] for i in range(a, b or len(P))]
    # its image in the water
    i1 = at(420)
    mir = [[(P[i] + Nn[i] * v) * np.array((1, -1, 1)) for v in (-17, 17)] for i in range(0, i1)]
    b3_sheet(cv, cam, mir, s[:i1], (0.0, 1.0), lambda u, v, D_: (np.broadcast_to(C('#1f5f68'), u.shape + (3,)), np.clip(0.42 + 0.30 * b3_tx(u * 0.030 + v, D_ * 0.021 + v * 0.5, 0.9, 151), 0, 0.75)))

    # ------------------------------------------------------------------------------- far away: the second island, ships
    def island(cx_, cz, a, b, rot, h=5.0, grass=True):
        A = np.arange(0, 6.2832, 0.10)
        o = np.stack([a * np.sign(np.cos(A)) * np.abs(np.cos(A)) ** 0.86, b * np.sin(A) * (1 - 0.16 * np.cos(A))], 1)
        c_, s_ = math.cos(rot), math.sin(rot)
        o = np.stack([cx_ + o[:, 0] * c_ - o[:, 1] * s_, cz + o[:, 0] * s_ + o[:, 1] * c_], 1)
        k = 0.88
        D0 = cam.d((cx_, 0, cz))
        b3_fill(cv, [cam.p((cx_ + (x - cx_) * 1.04, -2.5, cz + (z - cz) * 1.04)) for x, z in o], '#1f6a70', 0.55)
        b3_fill(cv, [cam.p((x, 0, z)) for x, z in o], lambda X, Y: air(C('#a89c88') * (0.85 + 0.20 * b3_tx(X * 5, Y * 9, 0.8, 152))[..., None] * b3_lit('#ffffff', 0.35, LIT, SHD), np.full(X.shape, D0), 3200))
        top = [cam.p((cx_ + (x - cx_) * k, h, cz + (z - cz) * k)) for x, z in o]
        b3_fill(cv, top, lambda X, Y: air(C('#d8c9a4') * b3_lit('#ffffff', 0.60, LIT, SHD) * (0.95 + 0.07 * b3_tx(X * 3, Y * 6, 1.0, 153))[..., None], np.full(X.shape, D0), 3200))
        if grass:
            b3_fill(cv, [cam.p((cx_ + (x - cx_) * k * 0.86, h + 0.5, cz + (z - cz) * k * 0.80)) for x, z in o], lambda X, Y: air(b3_ramp(0.5 + 0.18 * b3_tx(X * 4, Y * 9, 0.9, 154), (0, '#3f7a3a'), (0.5, '#6aa04a'), (1, '#b0c860')) * b3_lit('#ffffff', 0.62, LIT, SHD), np.full(X.shape, D0), 3200))
        return o
    if not ICON:
        island(1150, 1500, 260, 110, 0.1)
        for i in range(6):
            b3_obox(cv, cam, (1010 + 38 * i, 1490), (1, 0.1), 34, 40, 5, 22 + 5 * math.sin(i * 0.6), '#f4efe4', sun, LIT, '#94aec4')
        b3_ship(cv, cam, 235, 800, 330, sun, LIT, SHD, air, rn)
        for x, z, l in ((-330, 900, 70), (-150, 1500, 90), (520, 2100, 160), (-520, 1700, 110)):                 # smaller ones on the shining water
            a = [cam.p((x + u * l, v * l, z)) for u, v in ((-0.5, 0.0), (-0.54, 0.09), (0.56, 0.11), (0.5, 0.0))]
            b3_fill(cv, a, '#4a5a6a', 0.9)
            b3_fill(cv, [cam.p((x + u * l, v * l, z)) for u, v in ((-0.44, 0.09), (-0.44, 0.26), (-0.26, 0.26), (-0.26, 0.09))], '#f0dcb4')
            b3_fill(cv, [cam.p((x + u * l, v * l, z)) for u, v in ((-0.18, 0.10), (-0.18, 0.17), (0.42, 0.17), (0.42, 0.10))], '#a8705a', 0.85)
    # ------------------------------------------------------------------------------- the island with the mouth of the tunnel
    IX, IZ = 118.0, 545.0
    island(IX, IZ, 165, 92, 0.10)
    for i in range(44):                                                                                        # palms and shrubs along its shore
        a = 0.1 + 6.2 * i / 44
        x, z = IX + 128 * math.cos(a), IZ + 64 * math.sin(a)
        if abs(x - 40 - (z - 450) * 0.52) < 34 and z < 560:
            continue
        p, k = cam.p((x, 5, z)), cam.s((x, 5, z))
        cv.over('#2f6a34', ell(p[0], p[1] - 3.0 * k, 4.2 * k, 3.6 * k))
        cv.over('#a9c45a', ell(p[0] - 1.2 * k, p[1] - 4.2 * k, 2.2 * k, 1.7 * k) * 0.8)

    # ------------------------------------------------------------------------------- piers, girder, road
    for z in (425, 392, 356, B3_ZT[1], 284, B3_ZT[0], 196, 152, 118, 86):
        i = at(z)
        c, t, y = P[i][[0, 2]], T_[i][[0, 2]], P[i][1]
        big = z in B3_ZT
        (px, py), k = cam.p((c[0], 0, c[1])), cam.s((c[0], 0, c[1]))
        b3_ln(cv, [(px, py), (px + 0.3 * k, py + 0.5 * y * k), (px, py + 1.0 * y * k)], [9 * k, 9 * k, 6 * k], '#1f5a64', 0.45)
        b3_obox(cv, cam, c, t, 13 if not big else 20, 17 if not big else 26, -0.5, 2.4, '#cfc8b8', sun, LIT, SHD)
        b3_obox(cv, cam, c, t, 4.4 if not big else 7, 8.5 if not big else 13, 2.0, y - 6.5, '#ece6d8', sun, LIT, SHD)
        b3_obox(cv, cam, c, t, 4.8 if not big else 8, 13.5 if not big else 16, y - 7.5, y - 4.6, '#ece6d8', sun, LIT, SHD)
        b3_ln(cv, [(px - 9 * k, py + 0.6 * k), (px, py + 1.6 * k), (px + 9 * k, py + 0.6 * k)], 0.9 * k, '#eafcf4', 0.65)
    na = at(470)
    for g in (-1, 1):
        b3_sheet(cv, cam, rows((g * 17, g * 8.5), (-1.7, -5.0), 0, na), s[:na], (0.0, 1.0), lambda u, v, D_: air(C('#c4cad0') * b3_lit('#ffffff', 0.05, LIT, SHD) * (0.92 - 0.25 * v)[..., None], D_))
        b3_sheet(cv, cam, rows((g * 17, g * 17), (0.0, -1.8), 0, na), s[:na], (0.0, 1.0),
                 lambda u, v, D_, g=g: air(C('#f6f1e6') * b3_lit('#ffffff', 0.55 if g < 0 else 0.10, LIT, '#8fa9c8') * (1 - 0.18 * ((u / 11.0) % 1 < 0.05))[..., None], D_))

    def tarmac(u, v, D_):
        a = np.abs(v)
        f = np.clip(260 / D_, 0.2, 1)
        c = C('#7d8088') * (0.96 + 0.05 * b3_tx(u * 0.010, v * 0.10, 1.2, 155) + 0.03 * b3_tx(u * 0.05, v * 0.05, 0.9, 156))[..., None]
        ln = (np.abs(a - 2.4) < 0.24) | (np.abs(a - 13.5) < 0.24) | (((np.abs(a - 6.1) < 0.20) | (np.abs(a - 9.8) < 0.20)) & ((u / 15.0) % 1 < 0.42))
        c = c + (C('#fff8e6') - c) * (ln * (0.35 + 0.60 * f))[..., None]
        c = np.where((a < 1.5)[..., None], C('#e9e2d2'), c)
        c = np.where(((a > 1.5) & (a < 2.0))[..., None], C('#565a66'), c)
        c = np.where((a > 15.7)[..., None], C('#f6efe0'), c)
        sh = b3_sm(-13.4, -14.6, v) * (a < 15.7)                                                               # the shadow of the parapet
        return air(c * b3_lit('#ffffff', 0.80 * (1 - 0.8 * sh), LIT, SHD), D_, 3400)
    b3_sheet(cv, cam, rows((-17, 0, 17), (0, 0, 0)), s, (-17.0, 0.0, 17.0), tarmac)
    for v, y, w in ((-17, 1.3, 0.75), (17, 1.3, 0.75), (0, 1.0, 0.8)):
        L = [P[i] + Nn[i] * v + np.array((0, y, 0)) for i in range(0, na) if cam.d(P[i]) > 25]
        b3_ln(cv, cam.pp(L), [max(0.0012, w * cam.s(q)) for q in L], '#fff6e2' if v else '#cfd4d6')

    # ------------------------------------------------------------------------------- the mouth of the tunnel, a white shell; the house like a ship
    j = at(488)
    c, t = P[j], T_[j]
    n = Nn[j]
    f3 = lambda a, y, b: c * np.array((1, 0, 1)) + n * a + np.array((0, y, 0)) + t * np.array((1, 0, 1)) * b
    A = np.linspace(0, math.pi, 25)
    for b0, sc in ((34, 0.84), (0, 1.0)):
        b3_fill(cv, [cam.p(f3(math.cos(a) * 27 * sc, 5 + math.sin(a) * 19 * sc, b0)) for a in A], lambda X, Y: b3_ramp((X - cam.p(f3(-27, 5, 0))[0]) / (54 * cam.s(c)), (0, '#fff4dc'), (0.55, '#d8dee4'), (1, '#8fa8c0')))
    for b0 in np.linspace(34, 0, 9):
        sc = 1.0 - 0.16 * b0 / 34
        b3_ln(cv, [cam.p(f3(math.cos(a) * 27 * sc, 5 + math.sin(a) * 19 * sc, b0)) for a in A], 0.9 * cam.s(c), '#fffaf0' if int(b0) % 2 == 0 else '#c4d2de')
    b3_fill(cv, [cam.p(f3(math.cos(a) * 21.5, 3 + math.sin(a) * 14.5, -1)) for a in A], lambda X, Y: b3_ramp((Y - cam.p(f3(0, 17.5, -1))[1]) / (14.5 * cam.s(c)), (0, '#0e1c2c'), (0.55, '#1d3448'), (1, '#4a5a68')))
    for a_ in (-9, 9):                                                                                         # lamps that run down into the dark
        for q in range(7):
            p = cam.p(f3(a_ * (1 - 0.10 * q), 12.5 - 1.3 * q, 0))
            cv.over('#ffd98a', ell(p[0], p[1], (0.0024 - 0.00025 * q)) * 0.95)
    b3_fill(cv, [cam.p(f3(a, 1.5, b)) for a, b in ((-15, -14), (15, -14), (13, 0), (-13, 0))], '#6a6e78')
    for i, (w, y0, y1) in enumerate(((104, 5, 12), (92, 12, 18), (74, 18, 24), (40, 24, 31))):
        b3_obox(cv, cam, (196 + 3 * i, 540 + 4 * i), (1, 0.10), w, 34 - 4 * i, y0, y1, '#fbf6ea', sun, LIT, '#9db6cc')
        b3_ln(cv, [cam.p((196 + 3 * i + u * w, y0 + 0.55 * (y1 - y0), 540 + 4 * i + u * w * 0.10 - (17.4 - 2 * i))) for u in (-0.48, 0.48)], 2.4 * cam.s((196, 10, 540)), '#3f6f8c', 0.9)
    b3_ln(cv, [cam.p((215, 31, 555)), cam.p((215, 52, 555))], 0.0016, '#fbf6ea')

    b3_life(cv, cam, P, T_, Nn, s, at, sun, LIT, SHD, rn)


@wonder('information', 'country', tod='noon', people='none', horizon=0.40, ground='#c8a060')
def hz_south_north_water_transfer(cv):
    xa, xb = ends()
    vx, vy = 0.74, 0.405          # the canal comes in from the near left and runs dead straight to the far north

    def trap(nl, nr, wf):
        return poly([(vx - wf, vy), (vx + wf, vy), (nr, 1.02), (nl, 1.02)])
    for i, x in enumerate(np.arange(xa - 1.0, xb + 0.6, 0.05)):          # dry furrowed plain
        cv.over('#a88448', line([(vx + (x - vx) * 0.03, vy), (x, 1.02)], mw(0.006, 0.0025)) * band(vy, 1.02) * 0.35)
    S(cv, trap(-0.46, 0.98, 0.05), '#7ab048', bv=0.004, gl=0.1, sh=0)
    for nx_, f in ((-0.40, -0.044), (0.90, 0.044)):
        cv.over('#3e7a32', blur(poly([(vx + f - 0.003, vy), (vx + f + 0.003, vy), (nx_ + 0.04, 1.02), (nx_ - 0.04, 1.02)]), 0.004))
    S(cv, trap(-0.20, 0.70, 0.028), vgrad('#d0d0ca', '#eeeeea', vy, 1.0), bv=0.006, gl=0.2, sh=0.15)
    wat = trap(-0.08, 0.58, 0.02)
    S(cv, wat, vgrad('#6ab8ec', '#0e5aa0', vy, 1.0), bv=0.01, gl=0.7, sh=0)
    cv.add('#ffffff', lines([((vx + (0.25 - vx) * t - 0.05, vy + 0.62 * t), (vx + (0.25 - vx) * t + 0.05, vy + 0.62 * t)) for t in (0.35, 0.55, 0.8)], mw(0.008, 0.003)) * wat * 0.45)
    cv.over('#8a9aa8', union(*[rect(vx + dx - 0.006, vy - h, vx + dx + 0.006, vy + 0.002) for dx, h in ((-0.04, 0.03), (-0.02, 0.05), (0.0, 0.04), (0.02, 0.06), (0.045, 0.03))]) * 0.8)
    # the pumping station beside the channel
    house(cv, 0.86, 0.66, 0.20, 0.10, wall='#eceae4', roof='flat', windows='band', winc='#3a6a9a', door=False)
    S(cv, poly([(0.74, 0.69), (0.78, 0.66), (0.80, 0.68), (0.76, 0.71)]), '#4a6a8a', bv=0.004, sh=0.2)
    if not ICON:       # poplar rows along the banks
        for i, t in enumerate(np.linspace(0.15, 0.9, 9)):
            for nx_ in (-0.46, 0.98):
                x, y = vx + (nx_ - vx) * t, vy + (1.02 - vy) * t
                S(cv, ell(x, y - 0.05 * t, 0.006 + 0.02 * t, 0.02 + 0.06 * t), '#4a8a3a', bv=0.006, sh=0.2)


@wonder('information', 'city', tod='dusk', people='none')
def hz_shanghai_tower(cv):
    xa, xb = ends()
    for x, w, h in ((0.12, 0.12, 0.30), (0.26, 0.08, 0.42), (0.78, 0.10, 0.36), (0.90, 0.10, 0.26)) + (
            ((-0.18, 0.10, 0.26), (-0.06, 0.10, 0.34), (1.08, 0.12, 0.40), (1.20, 0.08, 0.24)) if not ICON else ()):
        b = rect(x - w / 2, 0.86 - h, x + w / 2, 0.86)
        S(cv, b, vgrad('#5a5a8a', '#2a2a4a', 0.86 - h, 0.86), bv=0.006, gl=0.3, sh=0.2)
        cv.over('#ffd88a', lines([((x - w / 2 + 0.01, y), (x + w / 2 - 0.01, y)) for y in np.arange(0.88 - h, 0.86, 0.03)], mw(0.006, 0.0025)) * b * 0.6)
    # the twisting glass tower: a rounded triangle in plan, turning 120 degrees as it rises, tapering to a sloped crown
    lft = bez((0.35, 0.88), (0.40, 0.42), (0.455, 0.09), 20)
    rgt = bez((0.565, 0.05), (0.61, 0.42), (0.65, 0.88), 20)
    tw = poly(lft + rgt)
    S(cv, tw, hgrad('#c8d8ec', '#4a5a80', 0.36, 0.65), bv=0.02, gl=0.8, sh=0.35)
    seam = bez((0.63, 0.86), (0.36, 0.48), (0.545, 0.07), 24)
    cv.mul(line(seam, mw(0.03, 0.012)) * tw, 0.35)
    cv.add('#ffffff', line([(x + 0.012, y) for x, y in seam], mw(0.01, 0.004)) * tw * 0.55)
    for y in np.arange(0.14, 0.86, 0.082):
        cv.over('#e8f0f8', band(y, y + mw(0.008, 0.004)) * tw * 0.6)
        cv.over('#6ab070', band(y + 0.008, y + 0.022) * tw * rect(0.0, 0, 0.5 + 0.1 * math.sin(y * 9), 1) * 0.35)
    cv.add('#c8a8ff', blur(poly([(0.56, 0.05), (0.64, 0.6), (0.60, 0.88), (0.52, 0.2)]), 0.02) * tw * 0.25)
    S(cv, line([(0.455, 0.09), (0.565, 0.05)], mw(0.012, 0.005)), '#e8eef6', bv=0.003, gl=0.6, sh=0)
    cv.over(vgrad('#2a2a4a', '#14142a', 0.86, 1.0), band(0.86, 1.02))
    cv.add('#ffd88a', lines([((x, 0.88 + 0.03 * ((i * 7) % 4)), (x + 0.04, 0.88 + 0.03 * ((i * 7) % 4))) for i, x in enumerate(np.arange(xa, xb, 0.07))], mw(0.006, 0.0025)) * 0.5)
    if not ICON:
        boat(cv, 0.86, 0.94, 0.16, d=-1, hull='#e8e4dc')
        boat(cv, -0.10, 0.92, 0.12, d=1, hull='#8a3a2a')


@wonder('information', 'country', tod='day', people='none', horizon=0.60, clouds=0.2)
def hz_spring_temple_buddha(cv):
    gold = '#dfa436'
    st = dict(light=(-0.68, -0.46, 0.58), key='#fff0cc', sky='#a9c0ec', low='#c89a58', kk=1.0)

    def lotus(cl, x, y, R_, h, n, th0, col, down=False, mt=0.6):
        """a ring of lotus petals: feet at y, tips h above (or below) it"""
        FT, FW = cl.way([(-0.2, 0.62), (0.0, 0.80), (0.25, 0.97), (0.48, 1.0), (0.70, 0.84), (0.88, 0.46), (0.97, 0.13), (1.0, 0.01)], 10).T
        for i in range(n):
            a = (i - (n - 1) / 2.0 + th0) * 168.0 / (n - 1)
            if abs(a) > 88:
                continue
            c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
            px, w = x + R_ * q, 0.66 * R_ * math.radians(168.0 / (n - 1)) * (0.26 + 0.74 * c)
            g = -1 if down else 1

            def petal(X_, Y_, px=px, w=w, c=c, q=q):
                t = np.clip(g * (y - Y_) / h, -0.2, 1.05)
                f = w * np.interp(t, FT, FW)
                u = (X_ - px - 0.16 * q * h * t ** 2) / np.maximum(f, 1e-5)
                zz = 0.55 * R_ * c + 0.62 * w * np.sqrt(np.clip(1 - u * u, 0, 1)) + 0.22 * h * t ** 2 + 0.06 * w * np.exp(-(u / 0.14) ** 2)
                return np.where((np.abs(u) < 1) & (t > -0.19) & (t < 1.0), zz, -9.0)
            cl.field(px - 1.4 * w, y - 1.1 * h, px + 1.4 * w, y + 1.1 * h, petal, 0.0, col, mt)

    def statue(cl, cx, base, h, folds=19, mt=0.68):
        """the standing Buddha, h from the feet to the hairline; wider below, for he is seen from his feet"""
        F_ = lambda b: 1.10 - 0.16 * b
        P = lambda a, b, c=0.0, q=0.0: (cx + a * F_(b) * h, base - b * h, c * h, q * F_(b) * h)
        J = lambda pts, k=0.0, col=gold, n=5, flat=1.0, m=mt: cl.limb([P(*p) for p in pts], k * h, col, n, flat, m)
        BB, WW = cl.way([(0.0, 0.122), (0.03, 0.130), (0.10, 0.135), (0.25, 0.137), (0.45, 0.143), (0.60, 0.154), (0.71, 0.160), (0.785, 0.142), (0.822, 0.098), (0.850, 0.050)], 10).T

        def robe(X_, Y_):
            b = (base - Y_) / h
            u = (X_ - cx) / (h * F_(b))
            w = np.interp(b, BB, WW)
            v = np.clip(np.abs(u) / w, 0, 1)
            c = np.sqrt(np.clip(1 - v ** 2.4, 0, 1))
            z = 0.118 * c + 0.020 * np.exp(-((b - 0.52) / 0.16) ** 2) * c + 0.016 * np.exp(-((b - 0.74) / 0.06) ** 2) * c
            # folds that hang in U-shaped bows between the arms, over two legs; the pleats of the under-robe below the hem
            ns_ = KS.samp(KS.tile(1.8, 95), u * 1.3 + 0.3, b * 0.9 + 0.2)
            g = b - 0.150 * v ** 2.1 + 0.0050 * ns_
            r_ = (0.5 + 0.5 * np.cos(2 * math.pi * folds * (g - 0.12 * g * g))) ** 1.5
            win = KS.step(0.070, 0.115, b + 0.02 * v ** 2) * KS.step(0.640, 0.585, b) * (1 - v ** 8)
            z = z + 0.0165 * (15.0 / folds) * (r_ - 0.4) * win * np.clip(0.80 + 0.30 * ns_, 0.3, 1.3)
            z = z + 0.013 * np.exp(-((np.abs(u) - 0.066) / 0.040) ** 2) * KS.step(0.03, 0.10, b) * KS.step(0.44, 0.25, b)
            z = z + 0.0100 * np.exp(-((b - 0.058 + 0.018 * v ** 2) / 0.0075) ** 2)
            z = z + (0.0070 * np.cos(u * 150 + 1.5) - 0.012) * KS.step(0.056, 0.046, b + 0.018 * v ** 2)
            chest = KS.step(0.012, -0.004, np.abs(u) - 0.092 * np.clip((b - 0.655) / 0.165, 0, 1)) * (b > 0.655)
            z = z - 0.014 * chest
            sh_ = KS.step(0.64, 0.70, b) * (1 - chest)                                             # cloth drawn over the shoulders
            z = z + 0.0050 * np.cos((np.abs(u) * 1.0 + 0.55 * b) * 150) * sh_ * c
            return np.where((v < 1) & (b > -0.004 + 0.012 * c * 0) & (b < 0.85), z * h, -9.0)
        for d in (-1, 1):                                                                             # feet
            cl.ell(*P(d * 0.058, 0.004, 0.110)[:3], 0.050 * h, 0.024 * h, 0.050 * h, d * 8, 0, gold, mt)
            for i in range(5):
                cl.ell(*P(d * (0.026 + 0.0160 * i), -0.0145 + 0.0020 * i, 0.168 - 0.004 * i)[:3], (0.0108 - 0.0008 * i) * h, (0.0112 - 0.0008 * i) * h, 0.012 * h, k=0.001 * h, col=gold, mt=mt)
        cl.field(cx - 0.24 * h, base - 0.87 * h, cx + 0.24 * h, base + 0.02 * h, robe, 0.0, gold, mt)
        J([(0, 0.795, 0.060, 0.046), (0, 0.860, 0.050, 0.046)], 0.02)                                # neck with its three folds
        for b in (0.828, 0.843, 0.858):
            cl.push(*P(0, b)[:2], 0.040 * h, 0.0022 * h, -0.005 * h)
        J([(-0.094, 0.822, 0.075, 0.0105), (-0.056, 0.745, 0.118, 0.0115), (0.004, 0.652, 0.146, 0.0120), (0.012, 0.600, 0.150, 0.0110)], 0.004)
        J([(0.094, 0.822, 0.075, 0.0105), (0.054, 0.745, 0.118, 0.0115), (0.004, 0.668, 0.140, 0.0110)], 0.004)
        J([(-0.040, 0.664, 0.134, 0.0085), (0.0, 0.672, 0.140, 0.0095), (0.040, 0.664, 0.134, 0.0085)], 0.004)                 # girdle and its bow
        for d in (-1, 1):
            cl.ell(*P(d * 0.017, 0.668, 0.150)[:3], 0.017 * h, 0.011 * h, 0.010 * h, d * 14, 0.003 * h, gold, mt)
            J([(d * 0.006, 0.660, 0.150, 0.0062), (d * 0.014, 0.600, 0.156, 0.0070), (d * 0.010, 0.535, 0.156, 0.0050)], 0.003)
        # sleeves: long falls of cloth from the wrists
        for (d, b0, b1, a0, z) in ((-1, 0.615, 0.235, 0.176, 0.095), (1, 0.495, 0.135, 0.186, 0.090)):
            x0, y0 = P(d * a0, b0)[:2]
            y1 = base - b1 * h
            cl.skirt(x0, y0, y1, 0.036 * h, 0.056 * h, z * h, 0.75, gold, 5, 0.17, d * 0.050, 0.6 * d, 0.10, 0.012 * h, mt)
        def pleats(pts, half, n, amp, bow):
            """folds of cloth that hang in bows round an arm (pts = its axis, half = half its width)"""
            A_ = np.array([P(*p)[:2] for p in pts])
            ln = np.hypot(*(A_[1:] - A_[:-1]).T)
            at_ = np.concatenate([[0], np.cumsum(ln)])

            def fn(X_, Y_):
                bd, bt, bs = np.full(X_.shape, 9.0, 'f4'), np.zeros(X_.shape, 'f4'), np.zeros(X_.shape, 'f4')
                for (p, q, l_, s0) in zip(A_[:-1], A_[1:], ln, at_[:-1]):
                    ux, uy = (q - p) / l_
                    t = np.clip((X_ - p[0]) * ux + (Y_ - p[1]) * uy, 0, l_)
                    s = (Y_ - p[1]) * ux - (X_ - p[0]) * uy
                    e = np.hypot(X_ - p[0] - ux * t, Y_ - p[1] - uy * t)
                    m = e < bd
                    bd, bt, bs = np.where(m, e, bd), np.where(m, t + s0, bt), np.where(m, s, bs)
                v = np.clip(bd / (half * h), 0, 1)
                f = np.cos(2 * math.pi * n * (bt / at_[-1] - bow * v ** 2 + 0.05 * np.sin(bs / h * 60)))
                return amp * h * (0.5 + 0.5 * f) ** 1.6 * (1 - v ** 6) * KS.step(0.0, 0.16, bt / at_[-1])
            x_, y_ = A_[:, 0], A_[:, 1]
            w_ = half * h * 1.2
            cl.wave(fn, x_.min() - w_, y_.min() - w_, x_.max() + w_, y_.max() + w_)
        # the raised hand (without fear) and the lowered one (a wish is granted)
        J([(-0.122, 0.780, 0.020, 0.050), (-0.176, 0.690, 0.040, 0.049), (-0.184, 0.595, 0.085, 0.045)], 0.03)
        J([(-0.184, 0.595, 0.085, 0.045), (-0.174, 0.612, 0.125, 0.042), (-0.166, 0.634, 0.150, 0.040)], 0.03)
        pleats([(-0.122, 0.780), (-0.176, 0.690), (-0.186, 0.560)], 0.047, 6, 0.012, 0.16)
        J([(-0.166, 0.625, 0.160, 0.030), (-0.158, 0.690, 0.180, 0.026)], 0.0)
        J([(0.122, 0.780, 0.020, 0.050), (0.180, 0.680, 0.040, 0.049), (0.192, 0.560, 0.070, 0.045)], 0.03)
        J([(0.192, 0.560, 0.070, 0.045), (0.190, 0.515, 0.110, 0.042), (0.186, 0.480, 0.130, 0.040)], 0.03)
        pleats([(0.122, 0.780), (0.180, 0.680), (0.192, 0.560), (0.186, 0.460)], 0.047, 9, 0.012, 0.13)
        J([(0.186, 0.485, 0.135, 0.030), (0.182, 0.415, 0.150, 0.026)], 0.0)
        x0, y0 = P(-0.154, 0.722)[:2]
        fingers3(cl, x0, y0, 0.185 * h, 0.165 * h, -3, 1, gold, mt, 0.10, 0.02)
        x0, y0 = P(0.180, 0.385)[:2]
        fingers3(cl, x0, y0, 0.150 * h, 0.160 * h, 183, -1, gold, mt, 0.05, 0.02)
        r_ = 0.064 * h
        x0, y0 = P(0, 0.924)[:2]
        curls3(cl, x0, y0, r_, darken(gold, 0.14), 0.045 * h, 1.0, n=5, size=0.195)
        visage3(cl, x0, y0, r_, lighten(gold, 0.10), 0.045 * h, 'closed', lobes=1.7, mt=0.42, lips=gold, smile=0.045, tone=0.72)
        cl.ell(x0, y0 - 0.44 * r_, cl.at(x0, y0 - 0.44 * r_) - 0.02 * r_, 0.075 * r_, 0.075 * r_, 0.07 * r_, col='#fff0c0')
    if ICON:
        cl = Clay(0, 0, 1, 1)
        statue(cl, 0.5, 0.765, 0.660, 9)
        cl.fire(cv, gloss=0.25, shine=18, line=0.7, **st)
        cl = Clay(0, 0.6, 1, 1)
        cl.skirt(0.5, 0.835, 0.885, 0.205, 0.225, 0, 0.8, gold, 1, 0.0, hem=0.10, mt=0.6)
        lotus(cl, 0.5, 0.835, 0.205, 0.095, 7, 0, gold)
        cv.mul(blur(ell(0.56, 0.955, 0.40, 0.05), 0.02), 0.40)
        b = Clay(0, 0.8, 1, 1.05, '#d8cfc0')                                                         # the stone steps he stands on
        for (y0, y1, w) in ((0.965, 1.06, 0.405), (0.915, 0.968, 0.325), (0.870, 0.918, 0.250)):
            b.skirt(0.5, y0, y1, w, w, -0.4 * w, 0.8, '#e2d8c6', 1, 0.0, hem=0.06)
        b.fire(cv, line=0.7, **st)
        cl.fire(cv, line=0.7, **st)
        return
    # ---- a morning after rain: high clouds, light from the left, wooded hills
    KS.free_sky(cv, '#2f6ab4', '#dfe9f0', '#fff6e4', 0.80, 0.95, shade='#8ea0be')
    r = np.random.default_rng(8)
    cv.add('#fff0c4', np.exp(-(((XN - 0.5) / 0.26) ** 2 + ((YN - 0.17) / 0.24) ** 2)) * 0.50)
    a = np.arctan2(YN - 0.15, XN - 0.5)
    d = np.hypot(XN - 0.5, YN - 0.15)
    cv.add('#fff2cc', np.clip(np.sin(a * 17) + 0.6 * np.sin(a * 29 + 1), 0, 1) * np.exp(-((d - 0.16) / 0.26) ** 2) * 0.07)
    KS.hills(cv, 0.640, '#8fb0b8', 0.10, 3)
    cv.over('#e4ecee', blur(band(0.690, 0.735), 0.020) * 0.55)
    KS.hills(cv, 0.700, '#5f9268', 0.075, 4)
    cv.over('#e8f0ec', blur(band(0.755, 0.800), 0.018) * (0.4 + 0.6 * noise(np.random.default_rng(3), 5, 3)) * 0.65)
    for g in (-1, 1):                                                                                 # the woods climb on both sides
        cl_ = []
        for i in range(56):
            t = r.random()
            x = 0.5 + g * (0.245 + 0.56 * t)
            cl_.append((x, 0.845 - 0.10 * t - 0.055 * math.sin(5 * t + g) + 0.13 * r.random(), 0.026 + 0.022 * r.random(), r.random()))
        KS.crown(cv, cl_, '#3f7a3c' if g < 0 else '#36703a', 11 + g, 0.36, 0.62, 0.36)
    for (x, b, s) in ((-0.215, 0.90, 0.27), (-0.145, 0.915, 0.21), (1.215, 0.90, 0.27), (1.150, 0.915, 0.20)):
        KS.tree(cv, x, b, s, 'pine', leaf='#2c5f3c', trunk='#6a4a34')
    # ---- halls with curved roofs at both sides
    def roof(cl, x, y, w, h, col):
        """a tiled roof with upturned corners: ridge at y, eaves h below"""
        def fn(X_, Y_):
            u = np.clip((X_ - x) / w, -1, 1)
            t = (Y_ - y) / (h * (1 - 0.30 * np.abs(u) ** 5))
            e = 0.62 + 0.38 * np.clip(t, 0, 1) ** 1.7
            zz = 0.6 * h * np.clip(t, 0, 1) ** 0.8 + 0.035 * w * np.abs(np.sin(u / e * 26)) ** 0.7
            return np.where((np.abs(u) < e) & (t > 0) & (t < 1), zz, -9.0)
        cl.field(x - w, y, x + w, y + h, fn, 0.0, col)
        cl.limb([(x - 0.66 * w, y - 0.10 * h, 0.12 * h, 0.05 * h), (x - 0.58 * w, y + 0.02 * h, 0.12 * h, 0.055 * h), (x, y + 0.03 * h, 0.12 * h, 0.055 * h), (x + 0.58 * w, y + 0.02 * h, 0.12 * h, 0.055 * h), (x + 0.66 * w, y - 0.10 * h, 0.12 * h, 0.05 * h)], 0, darken(col, 0.25))
    for (x, b, w, g) in ((0.030, 0.870, 0.105, -1), (0.970, 0.870, 0.105, 1)):
        cl = Clay(x - 0.2, 0.5, x + 0.2, 1.0, '#a83a28')
        for (y, ww, hh) in ((b - 0.068, 0.80 * w, 0.068), (b - 0.158, 0.52 * w, 0.050)):
            cl.field(x - ww, y, x + ww, y + hh, lambda X_, Y_, ww=ww: np.where(np.abs(X_ - x) < ww, 0.012 * np.abs(np.sin((X_ - x) / ww * 7.85)) ** 6, -9.0), 0, '#a83c2a')
            cl.stain(lambda X_, Y_, ww=ww: -0.62 * (np.abs(np.sin((X_ - x) / ww * 7.85)) < 0.72), x - ww, y + 0.012, x + ww, y + hh)
        roof(cl, x, b - 0.120, 1.22 * w, 0.058, '#d8a03a')
        roof(cl, x, b - 0.200, 0.90 * w, 0.050, '#d8a03a')
        cl.fire(cv, haze=('#dfe8ea', 0.10), **st)
    cv.over('#eef4f2', blur(band(0.860, 0.885), 0.012) * np.clip(np.abs(XN - 0.5) * 4 - 0.8, 0, 1) * 0.45)
    # ---- the stairs
    ys = 0.900 + (1.035 - 0.900) * (np.arange(0, 10) / 9.0) ** 1.45
    wd = lambda y: 0.215 + 0.335 * (y - 0.900) / 0.13
    cv.over('#6f9450', poly([(-0.30, 0.905), (1.30, 0.905), (1.30, 1.05), (-0.30, 1.05)]) * 0.0)
    KS.free_ground(cv, 0.895, '#6f9a4c', '#335a2c', 0.4, 12)
    for (y0, y1) in zip(ys[:-1], ys[1:]):
        m = poly([(0.5 - wd(y0), y0), (0.5 + wd(y0), y0), (0.5 + wd(y1), y1), (0.5 - wd(y1), y1)])
        yt = y0 + 0.36 * (y1 - y0)                                                                  # tread in the light, riser in half shade
        cv.over(hgrad('#f4ecdc', '#cfc6b8', 0.5 - wd(y1), 0.5 + wd(y1)), m)
        cv.over(vgrad('#8e8478', '#b4a898', yt, y1), m * band(yt, y1 + 0.01))
        cv.mul(m * band(yt, yt + 0.10 * (y1 - y0) + 0.0012), 0.35)
    n_ = noise(np.random.default_rng(4), 24, 3)
    cv.mul(poly([(0.5 - wd(0.9), 0.9), (0.5 + wd(0.9), 0.9), (0.5 + wd(1.03), 1.03), (0.5 - wd(1.03), 1.03)]) * np.clip(1.5 * n_ - 0.5, 0, 1), 0.18)
    b = Clay(-0.27, 0.85, 1.27, 1.03, '#d8cfc0')
    for g in (-1, 1):                                                                                 # balustrades with posts
        P_ = lambda y, up: (0.5 + g * (wd(y) + 0.018), y - up * (0.30 + 0.70 * (y - 0.900) / 0.13))
        b.limb([P_(0.902, 0.052) + (0, 0.0040), P_(1.03, 0.080) + (0, 0.0125)], 0, '#e0d8ca')
        for y in (0.903, 0.914, 0.930, 0.952, 0.982, 1.022):
            s_ = 0.30 + 0.70 * (y - 0.900) / 0.13
            p0, p1 = P_(y, 0.0), P_(y, 0.092)
            bar3(b, p0[0], p0[1] + 0.004, p1[0], p1[1], 0.0105 * s_ + 0.002, 0.0100 * s_ + 0.002, '#d8cfc0', 0.006)
            b.ell(p1[0], p1[1] - 0.008 * s_, 0.008, 0.0115 * s_ + 0.002, 0.0145 * s_ + 0.002, col='#e6dece')
    b.fire(cv, **st)
    # ---- pedestal, throne of petals, the Buddha
    cv.mul(blur(ell(0.60, 0.900, 0.30, 0.018), 0.012), 0.35)
    cl = Clay(0.1, 0.70, 0.9, 1.0, '#b8482e')
    cl.skirt(0.5, 0.872, 0.898, 0.268, 0.280, -0.02, 0.8, '#e0d6c4', 1, 0.0, hem=0.05)
    cl.skirt(0.5, 0.838, 0.872, 0.225, 0.232, -0.01, 0.8, '#a83c2a', 1, 0.0, hem=0.05)
    for i in range(11):
        t = math.radians(-75 + 15 * i)
        x = 0.5 + 0.231 * math.sin(t)
        cl.limb([(x, 0.846, 0.185 * math.cos(t), 0.0052), (x, 0.878, 0.185 * math.cos(t), 0.0052)], 0, '#e2a83c', mt=0.5)
    cl.fire(cv, **st)
    cl = Clay(0.1, 0.62, 0.9, 1.0, gold)
    cl.skirt(0.5, 0.800, 0.850, 0.190, 0.205, 0.0, 0.62, darken(gold, 0.30), 1, 0.0, hem=0.05, mt=0.6)
    lotus(cl, 0.5, 0.838, 0.206, 0.036, 11, 0, darken(gold, 0.08), True)
    lotus(cl, 0.5, 0.828, 0.205, 0.084, 9, 0.5, darken(gold, 0.04))
    lotus(cl, 0.5, 0.838, 0.222, 0.076, 9, 0, lighten(gold, 0.05))
    cl.fire(cv, gloss=0.25, **st)
    cl = Clay(0.2, 0.0, 0.8, 0.85, gold)
    statue(cl, 0.5, 0.784, 0.708)
    cl.fire(cv, gloss=0.22, shine=22, line=0.45, rim=('#cfe0ff', 0.35, 0.9, -0.2), ao=0.9, **dict(st, ks=0.30, kl=0.18))
    # ---- incense, and people who climb to him
    KS.puff(cv, 0.226, 0.905, 0.015, 7, '#f4f2f0', (-0.007, -0.026), 0.55)
    KS.puff(cv, 0.180, 0.735, 0.034, 6, '#f4f2f0', (-0.018, -0.030), 0.34)
    cl = Clay(-0.27, 0.70, 1.27, 1.03)
    cl.ell(0.225, 0.950, 0.0, 0.040, 0.026, 0.035, col='#6a5a3a', mt=0.5)                           # a bronze vessel on three feet
    cl.ell(0.225, 0.932, 0.0, 0.044, 0.010, 0.040, col='#8a7444', mt=0.5)
    for a in (-0.026, 0.0, 0.026):
        cl.limb([(0.225 + a, 0.962, 0.02, 0.0070), (0.225 + a * 1.2, 0.992, 0.02, 0.0055)], 0, '#6a5a3a', mt=0.5)
    for a in (-0.034, 0.034):
        cl.limb([(0.225 + a, 0.930, 0.0, 0.0045), (0.225 + a * 1.15, 0.908, 0.0, 0.0050), (0.225 + a * 0.75, 0.905, 0.0, 0.0045)], 0, '#8a7444', mt=0.5)
    for (a, q) in ((-0.014, 0.905), (0.0, 0.898), (0.012, 0.903)):
        cl.limb([(0.225 + a, 0.930, 0.01, 0.0014), (0.225 + a, q, 0.01, 0.0014)], 0, '#b8402a')
    cl.fire(cv, **st)
    P2 = Clay(-0.27, 0.60, 1.27, 1.04)
    sk = ('#e0b088', '#d09a70', '#c88f66')
    far = ((0.420, 0.912, '#c83a2e', 'hair'), (0.445, 0.914, '#e8c04a', 'bun'), (0.520, 0.911, '#3f6aa8', 'hair'), (0.570, 0.915, '#efe8dc', 'cap'), (0.490, 0.920, '#d88a2a', 'bald'), (0.610, 0.922, '#6a8a4a', 'straw'), (0.385, 0.924, '#8a5a9a', 'bun'))
    for i, (x, b_, c, ht) in enumerate(far):
        P2.folk(x, b_, 0.050 + 0.10 * (b_ - 0.910), (-1) ** i, top=c, low='#4a4652', back=True, hat=ht, hatc='#e8d8a8', skin=sk[i % 3], stride=0.22)
    for i, (x, b_, h_, c, low, ht, hc, rb) in enumerate(((0.345, 0.965, 0.100, '#d88a2a', '#d88a2a', 'bald', None, 0.06), (0.378, 0.968, 0.100, '#c8741e', '#c8741e', 'bald', None, 0.06),
                                                         (0.560, 0.962, 0.098, '#3a7a86', '#3a4256', 'straw', '#e6d09a', None), (0.655, 0.975, 0.112, '#e6dccb', '#6a6a78', 'bun', None, None),
                                                         (0.692, 0.980, 0.070, '#e84a3a', '#3a4a7a', 'hair', None, None))):
        P2.folk(x, b_, h_, 1 if x < 0.5 else -1, top=c, low=low, back=True, hat=ht, hatc=hc or '#ffffff', skin=sk[i % 3], robe=rb, stride=0.20, arm=((0.02, 0.60), (0.06, 0.74)) if i != 3 else ((0.09, 0.56), (0.16, 0.44)))
    P2.folk(0.268, 0.990, 0.135, -1, top='#5a5a6a', low='#4a4650', hat='bun', hair='#b8b4b0', skin=sk[0], arm=((0.13, 0.68), (0.22, 0.76)), arm2=((0.12, 0.66), (0.20, 0.76)), lean=0.25)
    for a in (-0.004, 0.0, 0.004):
        P2.limb([(0.238 + a, 0.888, 0.03, 0.0012), (0.234 + 2 * a, 0.862, 0.03, 0.0012)], 0, '#c84a2a')
    P2.fire(cv, **st)
    P3 = Clay(-0.27, 0.60, 1.27, 1.04)                                                              # the nearest: a family that looks up
    P3.folk(0.800, 1.055, 0.285, -1, top='#c8402e', low='#33405e', back=True, hat='long', skin=sk[0], arm=((-0.02, 0.60), (0.12, 0.52)))
    P3.folk(0.885, 1.060, 0.310, -1, top='#e2dccf', low='#4a4a52', back=True, hat='hair', skin=sk[1])
    P3.fire(cv, **st)
    P4 = Clay(0.70, 0.55, 1.10, 0.822)
    P4.folk(0.886, 0.902, 0.200, -1, top='#efb83a', low='#3a6a9a', back=True, hat='hair', skin=sk[0], arm=((0.12, 0.90), (0.25, 1.06)))
    for a in (-0.022, 0.020):
        P4.ell(0.886 + a, 0.812, 0.012, 0.0125, 0.0105, 0.012, k=0.004, col='#3a6a9a')
    P4.fire(cv, **st)


# ===================================================================================== National Wonders
@wonder('medieval', 'interior', national=True, people='none')
def hz_hanlin_academy(cv):
    xa, xb = ends()
    cv.over(rgrad(0.5, 0.42, 0.9, '#a83a2a', '#4a1010'), band(-1, 0.76))
    if not ICON:       # shelves of scrolls, scholars at low desks, a courtyard pine through the door
        for x0 in (-0.24, 0.86):
            S(cv, rect(x0, 0.08, x0 + 0.38, 0.62), '#4a2a1a', bv=0.01, sh=0.3)
            for r in range(4):
                for c in range(8):
                    S(cv, ell(x0 + 0.03 + c * 0.045, 0.14 + r * 0.13, 0.018), ('#e8d8a8', '#d8c080', '#c8a860')[(r + c) % 3], bv=0.006, gl=0.3, sh=0.1)
        door = rect(0.36, 0.06, 0.64, 0.50)
        cv.over(vgrad('#bfe0f5', '#e8f0e0', 0.06, 0.5), door)
        K.tree(cv, 0.50, 0.50, 0.40, kind='pine', leaf='#2a5a3a')
        S(cv, sub(rect(0.34, 0.04, 0.66, 0.52), door), '#5a2a1a', bv=0.01, sh=0.3)
    cv.over(vgrad('#6a4428', '#3a2414', 0.76, 1.0), band(0.76, 1.02))
    # the unrolled yellow silk, the inkstone and the brush
    sc = rect(0.12, 0.20, 0.88, 0.56) if ICON else rect(0.28, 0.62, 0.72, 0.78)
    y0, y1 = (0.20, 0.56) if ICON else (0.62, 0.78)
    x0, x1 = (0.12, 0.88) if ICON else (0.28, 0.72)
    S(cv, sc, vgrad('#ffe27a', '#d8a830', y0, y1), bv=0.01, gl=0.3, sh=0.4)
    cv.over('#1e1a16', lines([((x, y0 + 0.04 + 0.01 * ((i * 3) % 4)), (x, y1 - 0.05 - 0.02 * ((i * 5) % 3))) for i, x in enumerate(np.arange(x0 + 0.06, x1 - 0.04, (x1 - x0) / 11))],
                             mw(0.012, 0.004)) * sc * 0.75)
    cv.over(vgrad('#ffe27a', '#d8a830', y0, y1), lines([((x0, y), (x1, y)) for y in np.arange(y0 + 0.03, y1, (y1 - y0) / 7)], mw(0.008, 0.003)) * sc * 0.8)
    for x in (x0, x1):
        S(cv, rect(x - 0.022, y0 - 0.02, x + 0.022, y1 + 0.02), '#3a2214', bv=0.008, gl=0.4, sh=0.3)
        S(cv, union(ell(x, y0 - 0.025, 0.026, 0.012), ell(x, y1 + 0.025, 0.026, 0.012)), GOLD, bv=0.004, gl=0.7, sh=0.1)
    if ICON:
        S(cv, rrect(0.12, 0.66, 0.60, 0.88, 0.03), '#2a2a2e', bv=0.02, gl=0.5, sh=0.45)
        D(cv, rrect(0.15, 0.69, 0.42, 0.85, 0.02), '#121216', depth=-1)
        S(cv, ell(0.51, 0.77, 0.06, 0.06), rgrad(0.5, 0.75, 0.07, '#3a3a4a', '#08080c'), bv=0.01, gl=0.9, sh=0, depth=-1)
        S(cv, taper([(0.92, 0.94), (0.40, 0.72)], 0.032, 0.026), hgrad('#c8a860', '#8a6a30', 0.4, 0.92), bv=0.008, gl=0.5, sh=0.4)
        S(cv, taper([(0.42, 0.73), (0.30, 0.68)], 0.040, 0.004), '#1a1410', bv=0.008, gl=0.4, sh=0.3)
        D(cv, union(*[rect(0.40 + t * 0.52 - 0.004, 0.72 + t * 0.22 - 0.016, 0.40 + t * 0.52 + 0.004, 0.72 + t * 0.22 + 0.016) for t in (0.35, 0.7)]), '#6a4a20')
    else:
        for i, x in enumerate((-0.12, 0.10, 0.90, 1.12)):
            S(cv, rect(x - 0.08, 0.80, x + 0.08, 0.84), '#5a2a1a', bv=0.006, sh=0.3)
            S(cv, rect(x - 0.05, 0.79, x + 0.04, 0.80), '#f2e8c8', bv=0.002, sh=0)
            person(cv, x - 0.05 * (1 if x < 0.5 else -1), 0.92, 0.36, d=1 if x < 0.5 else -1, pose=kneel_pose(), wang=82, coat=('#3a3a6a', '#6a2a2a', '#2a4a3a', '#5a3a1a')[i], legs='#2a2a3a', head='cap', headc='#141418')
        P = person(cv, 0.62, 0.96, 0.40, d=-1, pose='hold', coat='#7a1e1e', legs='#3a1a1a', head='cap', headc='#141418')
        hx, hy = P['a1'][1]
        S(cv, rect(hx - 0.06, hy - 0.03, hx + 0.01, hy + 0.01), '#ffd860', bv=0.004, gl=0.3, sh=0.2)


@wonder('renaissance', 'country', tod='day', national=True, flank=['pines'], people='none', horizon=0.48)
def hz_kyujanggak(cv):
    xa, xb = ends()
    S(cv, poly([(xa, 0.56), (0.2, 0.44), (0.5, 0.40), (0.8, 0.44), (xb, 0.56), (xb, 0.70), (xa, 0.70)]), '#4a8a3a', bv=0.01, gl=0.1, sh=0.2)
    for x in (0.10, 0.20, 0.82, 0.92):
        K.tree(cv, x, 0.56, 0.22, kind='pine', leaf='#2a5a32')
    # the two-storey royal library pavilion on its stone terrace
    cx = 0.5
    S(cv, rect(cx - 0.27, 0.56, cx + 0.27, 0.62), '#c8c0b0', bv=0.008, gl=0.2, sh=0.35)
    S(cv, rect(cx - 0.21, 0.44, cx + 0.21, 0.56), '#e8dcc0', bv=0.006, sh=0.3)
    D(cv, union(*[rect(x - 0.01, 0.44, x + 0.01, 0.56) for x in np.linspace(cx - 0.20, cx + 0.20, 6)]), '#b83a2a')
    S(cv, rect(cx - 0.24, 0.415, cx + 0.24, 0.44), '#7a3a2a', bv=0.004, sh=0.3)
    cv.over('#e8d0a0', lines([((x, 0.418), (x, 0.438)) for x in np.arange(cx - 0.23, cx + 0.24, 0.02)], mw(0.005, 0.002)) * 0.8)
    S(cv, rect(cx - 0.19, 0.32, cx + 0.19, 0.415), '#e8dcc0', bv=0.006, sh=0.3)
    D(cv, union(*[rect(x - 0.025, 0.34, x + 0.025, 0.40) for x in np.linspace(cx - 0.13, cx + 0.13, 4)]), '#3a6a5a')
    D(cv, union(*[rect(x - 0.009, 0.32, x + 0.009, 0.415) for x in np.linspace(cx - 0.18, cx + 0.18, 5)]), '#b83a2a')
    D(cv, rect(cx - 0.19, 0.32, cx + 0.19, 0.335), '#2a8a6a')
    ea_roof(cv, cx, 0.325, 0.62, 0.13, '#3e4248', ridge=0.52, tip=0.05, lift=0.6, under='#2a7a5a')
    for k in (-1, 1):
        S(cv, rect(cx + k * 0.12 - 0.02, 0.62, cx + k * 0.12 + 0.02, 0.66), '#a8a090', bv=0.004, sh=0.2)
    # the square lotus pond with its round island
    pond = poly([(0.10, 0.68), (0.90, 0.68), (0.98, 0.95), (0.02, 0.95)])
    S(cv, poly([(0.08, 0.665), (0.92, 0.665), (1.0, 0.965), (0.0, 0.965)]), '#bab2a2', bv=0.008, gl=0.2, sh=0.3)
    cv.over(vgrad('#6aaad0', '#2a5a8a', 0.68, 0.95), pond)
    cv.add('#ffffff', lines([((0.2, y), (0.8, y)) for y in (0.74, 0.86)], mw(0.006, 0.0025)) * pond * 0.25)
    S(cv, ell(0.5, 0.81, 0.11, 0.045), '#6a9a4a', bv=0.012, gl=0.2, sh=0.3)
    K.tree(cv, 0.5, 0.81, 0.16, kind='pine', leaf='#2a5a32')
    for i, (x, y) in enumerate(((0.20, 0.76), (0.27, 0.90), (0.75, 0.74), (0.82, 0.88), (0.36, 0.72), (0.66, 0.92), (0.14, 0.86), (0.88, 0.80))):
        S(cv, ell(x, y, 0.035, 0.014), '#4a8a3a', bv=0.004, gl=0.3, sh=0.1, ol=0.3)
        if i % 2:
            S(cv, ell(x + 0.01, y - 0.012, 0.012, 0.01), '#f0a0b8', bv=0.004, gl=0.4, sh=0.1, ol=0.3)
    if not ICON:       # scholars carrying books along the path; the young king in red watching
        for i, x in enumerate((-0.20, -0.12, -0.04)):
            P = person(cv, x, 0.93 + 0.01 * i, 0.24, d=1, pose='carry', coat=('#2a3a6a', '#3a5a6a', '#2a3a6a')[i], legs='#2a2a3a', head='cap', headc='#141418')
            S(cv, rect(P['a1'][1][0] - 0.02, P['a1'][1][1] - 0.04, P['a1'][1][0] + 0.03, P['a1'][1][1]), '#f2e8c8', bv=0.003, sh=0.2)
        person(cv, 1.12, 0.94, 0.28, d=-1, pose='stand', coat='#b02a2a', legs='#7a1a1a', head='cap', headc='#141418')


@wonder('industrial', 'harbour', tod='day', national=True, people='none')
def hz_iwakura_mission(cv):
    xa, xb = ends()
    # the foreign shore: chimneys and a dome
    for x in np.arange(xa, xb, 0.09):
        cv.over('#9aa0a8', rect(x, 0.57, x + 0.07, 0.625))
    for x in (0.10, 0.80) + ((-0.15, 1.10) if not ICON else ()):
        S(cv, rect(x - 0.01, 0.46, x + 0.01, 0.625), '#8a6a5a', bv=0.003, sh=0, ol=0.3)
        K.puff(cv, x + 0.02, 0.43, 0.04, 4)
    S(cv, ell(0.30, 0.575, 0.05, 0.05) * band(-9, 0.575), '#a8b0b8', bv=0.01, gl=0.4, sh=0)
    # the side-wheel paddle steamer arriving
    wl, L, cx = 0.80, 0.86, 0.50
    hh = 0.06
    for mx in (0.26, 0.72):
        thin(cv, line([(mx, wl - hh), (mx, 0.22)], mw(0.012, 0.005)), '#4a3a2a', sh=0.2)
        for y, w in ((0.30, 0.10), (0.42, 0.13)):
            S(cv, rect(mx - w, y - 0.012, mx + w, y + 0.006), '#e8e0cc', bv=0.004, gl=0.2, sh=0.2)
    S(cv, poly([(cx - L / 2, wl - hh), (cx + L / 2 + 0.03, wl - hh - 0.02), (cx + L / 2 - 0.02, wl + 0.02), (cx - L / 2 + 0.03, wl + 0.02)]),
      vgrad('#3a3a42', '#121216', wl - hh, wl + 0.02), bv=0.01, gl=0.4, sh=0.2)
    D(cv, rect(cx - L / 2, wl - hh + 0.008, cx + L / 2 + 0.02, wl - hh + 0.02), '#e8e4dc')
    S(cv, rect(0.42, 0.60, 0.62, wl - hh), '#e8e4dc', bv=0.006, gl=0.3, sh=0.2)
    S(cv, union(rect(0.585, 0.40, 0.625, 0.62), rect(0.578, 0.39, 0.632, 0.41)), '#1a1a1e', bv=0.006, gl=0.4, sh=0.3)
    K.puff(cv, 0.58, 0.36, 0.06, 5)
    pb = ell(0.50, wl - hh + 0.01, 0.13, 0.13) * band(-9, wl - hh + 0.01)
    S(cv, pb, '#1e1e24', bv=0.012, gl=0.4, sh=0.3)
    cv.over('#c8a040', lines([((0.50, wl - hh + 0.01), (0.50 + 0.12 * math.cos(math.radians(a)), wl - hh + 0.01 - 0.12 * math.sin(math.radians(a)))) for a in range(15, 180, 20)],
                             mw(0.006, 0.0025)) * pb * 0.8)
    D(cv, sub(pb, ell(0.50, wl - hh + 0.01, 0.115, 0.115)), '#c8a040')
    # the delegation on deck: frock coats and top hats, one in formal kimono, one with a notebook
    for i, x in enumerate((0.16, 0.24, 0.32, 0.72, 0.80)):
        kim = i == 2
        P = person(cv, x, wl - hh, 0.15, d=1, pose='hold' if i == 3 else 'stand', coat='#3a3a48' if kim else '#16161c', legs='#6a6a72' if kim else '#1e1e24',
                   skin=SKINS[1], head='hair')
        if not kim:
            tophat(cv, P, 0.15)
        if i == 3:
            S(cv, rect(P['a1'][1][0] - 0.005, P['a1'][1][1] - 0.02, P['a1'][1][0] + 0.02, P['a1'][1][1] + 0.005), '#f4f0e4', bv=0.002, sh=0.1)
    cv.over('#c8ccd2', line([(cx - L / 2 + 0.02, wl - hh - 0.05), (cx + L / 2, wl - hh - 0.06)], mw(0.006, 0.0025)) * 0.7)


@wonder('atomic', 'tundra', tod='dusk', national=True, ground='#e4ecf4', people='none')
def hz_akademgorodok(cv):
    xa, xb = ends()
    for i, x in enumerate(np.arange(xa, xb, 0.06)):
        K.tree(cv, x, 0.62 + 0.01 * (i % 2), 0.22 + 0.06 * ((i * 7) % 3) / 2, kind='pine', leaf='#1e3a2a')
    if not ICON:       # the wide frozen reservoir to the right
        cv.over(vgrad('#c8d8ec', '#8aa8c8', 0.66, 0.80), poly([(0.94, 0.66), (XMAX + 0.05, 0.64), (XMAX + 0.05, 0.84), (1.02, 0.80)]))
    # a plain modern institute: long white block, ribbon windows lit warm
    blk = rect(0.08, 0.48, 0.92, 0.80)
    S(cv, blk, vgrad('#c4ccd8', '#8a94a8', 0.48, 0.80), bv=0.008, gl=0.2, sh=0.35)
    S(cv, rect(0.07, 0.465, 0.93, 0.485), '#9aa2b2', bv=0.004, sh=0.2)
    rows = union(*[rect(0.11, y, 0.89, y + 0.032) for y in (0.51, 0.585, 0.66)])
    cv.over('#ffd27a', rows)
    cv.glow(rows, '#ffbe50', 0.03, 0.55)
    cv.over('#7a6a5a', lines([((x, 0.50), (x, 0.70)) for x in np.arange(0.11, 0.90, 0.055)], mw(0.008, 0.003)) * rows * 0.7)
    D(cv, rect(0.43, 0.72, 0.57, 0.80), '#ffe6a8')
    cv.glow(rect(0.43, 0.72, 0.57, 0.80), '#ffcc66', 0.03, 0.5)
    S(cv, rect(0.40, 0.70, 0.60, 0.72), '#c8ccd0', bv=0.004, sh=0.3)
    for x, h, w in ((0.08, 0.80, 0.024), (0.20, 0.66, 0.02), (0.74, 0.72, 0.022), (0.88, 0.86, 0.026)) + (
            ((-0.16, 0.8, 0.026), (-0.06, 0.7, 0.02), (1.08, 0.82, 0.024), (1.20, 0.7, 0.02)) if not ICON else ()):
        birch(cv, x, 0.96, h, w=w, lean=0.01)
    cv.over('#f4f8fc', band(0.92, 1.02) * 0.6)
    if not ICON:
        for i, x in enumerate((0.26, 0.34, 0.62)):
            P = person(cv, x, 0.93, 0.18, d=1 if i < 2 else -1, pose='walk', coat=('#3a3a4a', '#6a3a2a', '#2a4a5a')[i], legs='#2a2a2a', head='cap')


if __name__ == '__main__':
    run('icons_r11_pc', ICONS, 'r11_pc', procs=4)
