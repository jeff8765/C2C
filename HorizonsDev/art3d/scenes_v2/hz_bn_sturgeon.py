# -*- coding: utf-8 -*-
"""Sturgeon: three big armoured fish at the surface of dark green water. One leaps half out of it in a crown of spray, one cruises
in front, back and plates above the water, a third follows behind; rings of ripples run out from the leap."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scipy.interpolate import CubicSpline      # noqa: E402
from sculpt import *      # noqa: E402,F401,F403
import extras as ex       # noqa: E402
import k_reef as kr       # noqa: E402
import k_sea as ks        # noqa: E402
import k_water as kw      # noqa: E402

NAME = 'hz_bn_sturgeon'
TERRAINS = ['coast', 'coast_polar', 'coast_tropical', 'lake_shore', 'lake']
Z, UP = kr.Z, np.array([0.0, 0.0, 1.0])
LEAP = (9.0, 13.0)                                     # where the leaping fish breaks the surface
# spine from the snout to the root of the tail, radius, whole length, end of the modelled part (1 = with tail), segments, roll
LEAPER = ([(-30, 11.0, 47.5), (-21, 11.3, 43.5), (-10, 12, 34.5), (-1, 12.5, 22.5), (5.5, 13, 9.5), (9.5, 13, -4)], 7.8, 96.0, 0.70, 18, -24)
CRUISER = ([(50, -30, 4.4), (38, -27.5, 3.2), (19, -23.5, 2.4), (0, -22, 2.0), (-18, -24.5, 2.6), (-33, -30, 5.0)], 7.6, 86.0, 1.0, 24, 0)
FOLLOWER = ([(60, 23, 1.4), (49, 27.5, 0.4), (36, 32.5, 0.0), (22, 35, 0.0), (9, 34.5, 0.8), (-2, 32, 2.6)], 5.8, 68.0, 1.0, 14, 0)
GIRTH = [(0.0, 0.10), (0.03, 0.21), (0.08, 0.36), (0.14, 0.57), (0.21, 0.83), (0.30, 1.0), (0.42, 0.99), (0.55, 0.86), (0.68, 0.66), (0.80, 0.45), (0.90, 0.29), (0.96, 0.20), (1.0, 0.07)]
SPAN = 215.0                                           # the skin's picture goes this many degrees to either side of the back


def girth(s):
    return CubicSpline(*np.array(GIRTH).T)(s)


def put(box, u, v):
    return np.stack(np.broadcast_arrays(box[0] + (box[2] - box[0]) * u, box[1] + (box[3] - box[1]) * v), -1)


class Fish(object):
    def __init__(self, B, spec, boxes, tone=1.0):
        pts, self.R, self.length, end, seg, roll = spec
        pts = np.asarray(pts, float)
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
        self.curve, self.total, self.end, self.B, self.box, self.tone = CubicSpline(d, pts), d[-1], end, B, boxes, tone
        self.roll = math.radians(roll)
        s = np.r_[0.0, 0.02, 0.05, 0.09, np.linspace(0.14, 1.0, seg)] * end
        self.body(s)

    def frame(self, s):
        """point, tangent to the tail, back, side (towards the camera's left when the fish swims right), radius at s = 0 .. 1 of the fish"""
        s = np.atleast_1d(np.asarray(s, float))
        t = np.clip(s / self.end, 0, 1) * self.total
        P, T = self.curve(t), kr.unit(self.curve(t, 1))
        D = kr.unit(UP - (T @ UP)[:, None] * T)
        S = np.cross(T, D)
        D, S = math.cos(self.roll) * D + math.sin(self.roll) * S, math.cos(self.roll) * S - math.sin(self.roll) * D
        return P, T, D, S, girth(s) * self.R

    def at(self, s, ang, out=1.0):
        P, T, D, S, r = self.frame(s)
        a = np.radians(ang)
        n = np.cos(a)[..., None] * D + np.sin(a)[..., None] * S if np.ndim(a) else math.cos(a) * D + math.sin(a) * S
        return P + (r * out)[:, None] * n, n

    def body(self, s, across=8):
        P, T, D, S, r = self.frame(s)
        mid = np.degrees(np.unwrap(np.arctan2(S @ kr.VIEW, D @ kr.VIEW)))
        ang = mid[:, None] + np.linspace(-98, 98, across)
        a = np.radians(ang)
        n = np.cos(a)[..., None] * D[:, None] + np.sin(a)[..., None] * S[:, None]
        g = np.gradient(r, s * self.length)
        N = kr.unit(n - g[:, None, None] * T[:, None])
        V = P[:, None] + (r[:, None] * (1 + 0.05 * np.cos(2 * a)))[..., None] * n
        self.B.grid(V, np.full(V.shape, self.tone), put(self.box['skin'], np.repeat(s[:, None], across, 1), 0.5 + ang / (2 * SPAN)), N, balls=None)
        t = np.linspace(s[0], s[-1], 24)
        self.B.Q.append(np.c_[self.frame(t)[0], 0.95 * girth(t) * self.R])
        k = 6                                               # the blunt snout
        w = np.linspace(0, 2 * math.pi, k + 1)
        ring = P[0] + r[0] * (np.cos(w)[:, None] * D[0] + np.sin(w)[:, None] * S[0])
        self.B.grid(np.stack([ring, np.tile(P[0] - 0.8 * r[0] * T[0], (k + 1, 1))]), np.full((2, k + 1, 3), self.tone), np.tile(put(self.box['skin'], 0.004, 0.5), (2, k + 1, 1)),
                    np.stack([kr.unit(ring - P[0]) - 0.5 * T[0], np.tile(-T[0], (k + 1, 1))]))

    def flat(self, P, box, uv, tris, light=None, tone=1.0):
        P = np.asarray(P, float)
        n = kr.unit(np.cross(P[1] - P[0], P[2] - P[0]))
        n = n if n @ kr.VIEW > 0 else -n
        self.B.add(P, tris, put(box, np.array(uv)[:, 0], np.array(uv)[:, 1]), np.tile(kr.unit(n + 0.35 * UP) if light is None else light, (len(P), 1)), np.full((len(P), 3), tone * self.tone))

    def plates(self, s, ang=0.0, size=1.0):
        """bony plates: four-sided spikes that point backwards"""
        for q in s:
            P, T, D, S, r = [v[0] for v in self.frame(q)]
            a = math.radians(ang)
            n, b = math.cos(a) * D + math.sin(a) * S, math.cos(a) * S - math.sin(a) * D
            l, w, h = 0.028 * self.length * size, 0.42 * r * size + 0.35, (0.21 * r + 0.75) * size
            c = P + 0.97 * r * n
            q4 = [c - l * T, c + w * b - 0.16 * r * n, c + 0.8 * l * T, c - w * b - 0.16 * r * n]
            tip = c + h * n + 0.45 * l * T
            for i in range(4):
                self.flat([q4[i], q4[(i + 1) % 4], tip], self.box['plate'], [(0, 1), (1, 1), (0.5, 0)], [(0, 1, 2)])

    def tail(self):
        """like a shark's: the long upper lobe carries on the spine"""
        P, T, D, S, r = [v[0] for v in self.frame(1.0)]
        q = np.array([(-0.045, 0.019), (0.040, 0.040), (0.090, 0.095), (0.160, 0.165), (0.132, 0.095), (0.092, 0.040), (0.074, 0.006), (0.090, -0.028), (0.086, -0.066), (0.040, -0.044), (-0.045, -0.019)])
        uv = np.c_[np.clip(q[:, 0] / 0.16, 0, 1), 0.42 - q[:, 1] / 0.165 * 0.42]
        self.flat(P + self.length * (q[:, :1] * T + q[:, 1:] * D), self.box['fin'], uv, [(0, 1, 6), (1, 5, 6), (1, 2, 5), (2, 4, 5), (2, 3, 4), (0, 6, 10), (10, 6, 9), (6, 7, 9), (7, 8, 9)])

    def dorsal(self, s=0.755):
        a, _ = self.at(s, 0.0, 0.85)
        P, T, D, S, r = [v[0] for v in self.frame(s + 0.05)]
        q = np.array([(0, 0), (0.026, 0.036), (0.055, 0.064), (0.082, 0.070), (0.080, 0.042), (0.098, 0.012), (0.10, -0.012)])
        self.flat(a[0] + self.length * (q[:, :1] * T + q[:, 1:] * D), self.box['fin'], np.c_[q[:, 0] / 0.10, 0.95 - q[:, 1] / 0.075], [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5), (0, 5, 6)])

    def pectoral(self, side, s=0.215, down=112.0, k=1.0, drop=0.20, sweep=1.0):
        a, _ = self.at(s, side * down, 0.85)
        P, T, D, S, r = [v[0] for v in self.frame(s + 0.03)]
        q = np.array([(0, 0), (0.045, 0.004), (0.090, 0.030), (0.122, 0.078), (0.118, 0.108), (0.085, 0.104), (0.045, 0.084), (0.0, 0.062)])
        self.flat(a[0] + self.length * k * (q[:, :1] * kr.unit(side * S - drop * D) + sweep ** np.clip(q[:, :1] / 0.06, 0, 1) * q[:, 1:] * T), self.box['fin'], np.c_[q[:, 0] / 0.122, 0.1 + q[:, 1] / 0.13], [(0, 1, 7), (1, 6, 7), (1, 2, 6), (2, 5, 6), (2, 3, 5), (3, 4, 5)])

    def barbels(self, sides):
        for i, g in enumerate(sides):
            s = 0.050 + 0.014 * i
            (a, n) = self.at(s, g, 0.9)
            P, T, D, S, r = [v[0] for v in self.frame(s)]
            e = a[0] + (0.060 - 0.006 * i) * self.length * kr.unit(-D + (0.10 + 0.16 * i) * T)
            self.flat([a[0] - 0.40 * T, a[0] + 0.40 * T, e], self.box['fin'], [(0.75, 0.4), (0.85, 0.4), (0.8, 0.5)], [(0, 1, 2)])


def skin(w=768, h=336):
    """The hide unrolled: snout left, tail right, the back in the middle row, the belly above and below."""
    s, g = np.meshgrid((np.arange(w) + 0.5) / w, np.linspace(-SPAN, SPAN, h))
    f = np.abs(np.mod(g + 180, 360) - 180)                 # 0 = back, 180 = belly
    x, y = s * 90.0, f / 180 * 22.0                        # units
    n1, n2 = fbm(x, y, 1 / 9.0, 5, 3), fbm(x, y, 1 / 1.6, 4, 4)
    c = ramp((f + 16 * n1) / 180, [(0.0, '#4c4e39'), (0.20, '#706a49'), (0.38, '#9a8b60'), (0.455, '#b5a578'), (0.50, '#eadfc3'), (0.58, '#faf4e4'), (1.0, '#fffcf4')])
    c = tint(c, 1 + 0.16 * n2 + 0.10 * n1)
    a, b, k = cells(x, y, 1 / 1.7, 5, 0.95)
    c = tint(c, 1 - 0.30 * sstep(0.34, 0.18, a) * (k > 0.55) * sstep(118, 95, f) + 0.22 * sstep(0.26, 0.12, a) * (k < 0.25) * sstep(118, 95, f))

    def row(c, at, period, lo, hi, long, wide, pale, dark):
        t = (s - lo) / period
        i = np.mod(t, 1.0) - 0.5
        d = np.abs(i) / long + np.abs(f - at) / (wide * (0.55 + 0.45 * np.clip(girth(s), 0, 1)))
        on = (s > lo) & (s < hi)
        c = lerp(c, dark, 0.60 * sstep(1.45, 1.05, d) * on)
        c = lerp(c, tint(np.broadcast_to(C(pale), c.shape), 1.08 - 0.30 * np.abs(f - at) / wide - 0.25 * i), sstep(1.05, 0.92, d) * on)
        return lerp(c, '#fffbea', 0.75 * sstep(0.30, 0.10, np.abs(f - at) / wide) * sstep(0.95, 0.7, d) * on)

    c = row(c, 80.0, 0.0285, 0.205, 0.985, 0.47, 11.0, '#ddd0aa', '#4a4731')
    c = row(c, 141.0, 0.062, 0.24, 0.64, 0.40, 10.0, '#fff8e6', '#b5a681')
    c = row(c, 0.0, 0.0500, 0.20, 0.80, 0.50, 20.0, '#a79b74', '#2e3022')
    # the head: plates with pale seams, gill cover, eye
    e1, e2, ek = cells(x + 0.8 * n1, y, 1 / 3.1, 9, 0.85)
    hd = sstep(0.205, 0.185, s + 0.012 * np.cos(np.radians(f * 1.4)))
    c = lerp(c, tint(c, (1.10 - 0.30 * e1)) + (0.20 * sstep(0.10, 0.02, e2 - e1))[..., None], 0.9 * hd * sstep(125, 100, f))
    gill = s - (0.198 + 0.020 * np.sin(np.radians(np.clip(f - 30, 0, 130) * 1.38)))
    c = lerp(c, '#25241a', 0.85 * np.exp(-(gill / 0.0042) ** 2) * sstep(28, 45, f) * sstep(158, 140, f))
    c = lerp(c, '#f0e4c4', 0.45 * np.exp(-((gill + 0.010) / 0.005) ** 2) * sstep(28, 45, f) * sstep(158, 140, f))
    d = np.hypot((s - 0.105) * 90, (f - 66) / 180 * 22 * 0.80)
    c = lerp(c, '#d8c288', sstep(1.55, 1.25, d))
    c = lerp(c, '#0e0f0c', sstep(1.05, 0.85, d))
    c = lerp(c, '#ffffff', 0.9 * sstep(0.42, 0.25, np.hypot((s - 0.105) * 90 - 0.35, (f - 66) / 180 * 22 * 0.80 + 0.40)))
    c = lerp(c, '#d9b99f', 0.45 * sstep(0.05, 0.0, s))
    # wet: a broken line of light where the sun mirrors itself
    wet = np.exp(-((f - 37 - 9 * n1) / 6.5) ** 2) * np.clip(0.55 + 1.3 * n2 + 0.8 * n1, 0, 1)
    return np.clip(c + (0.55 * wet * sstep(0.02, 0.08, s) * sstep(1.0, 0.9, s))[..., None] * np.array([0.95, 1.0, 1.0]), 0, 1)


def fin(n=128):
    x, y = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n))
    a = np.arctan2(y - 0.45, x + 0.45)
    c = lerp(lerp('#57523a', '#8a7e58', np.clip(0.5 + 0.30 * np.sin(a * 75) + 0.8 * fbm(x, y, 5, 3, 6), 0, 1)), '#dccfa6', 0.80 * sstep(0.66, 1.0, x + 0.10 * fbm(x, y, 7, 3, 7)))
    return np.clip(c, 0, 1)


def plate(n=64):
    x, y = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n))
    c = lerp('#f6e9c2', '#8f8359', sstep(0.05, 0.95, y))
    return np.clip(tint(c, 1 + 0.10 * np.sin(np.arctan2(x - 0.5, y + 0.1) * 24)), 0, 1)


def spray(w, h, seed, jets, wide=0.5, tall=0.92):
    """A crown of water thrown up: jets that break into drops; straight alpha."""
    import cv2
    q = 4
    rng = np.random.default_rng(seed)
    m, tone = np.zeros((h * q, w * q), np.float32), np.zeros((h * q, w * q), np.float32)

    def blob(x, y, r, b):
        c = (int(x * w * q * 16), int((0.985 - y) * h * q * 16))
        cv2.circle(m, c, int(r * q * 16), 1.0, -1, cv2.LINE_AA, 4)
        cv2.circle(tone, c, int(r * q * 16), float(b), -1, cv2.LINE_AA, 4)

    for i in range(jets):
        x0 = 0.5 + rng.normal(0, 0.12) * wide / 0.5
        out = (x0 - 0.5) / 0.22
        vx, top = 0.19 * out + rng.normal(0, 0.04), tall * rng.uniform(0.30, 1.0) * math.exp(-0.45 * abs(out))
        b, r0 = rng.uniform(0.74, 0.96), rng.uniform(2.0, 4.2)
        cut = rng.uniform(0.35, 0.60)
        for t in np.linspace(0, 1.35, 70):
            y = top * (1 - (1 - t) ** 2)
            if y < 0:
                break
            if t < cut:                                         # a rope of water, thinner and thinner
                blob(x0 + vx * t, y, r0 * (1 - 0.75 * t / cut) + 0.5, b + 0.16 * math.sin(26 * t + i))
            elif rng.random() < 0.16:                           # then drops
                blob(x0 + vx * t + rng.normal(0, 0.012), y + rng.normal(0, 0.012), rng.uniform(0.9, 2.3), rng.uniform(0.88, 1.0))
    for x in np.clip(rng.normal(0.5, 0.13 * wide / 0.5, 130), 0.1, 0.9):      # the boil at the foot
        e = math.exp(-((x - 0.5) / (0.20 * wide / 0.5)) ** 2)
        blob(x, rng.uniform(-0.02, 0.20) * e, rng.uniform(1.3, 4.6) * (0.35 + 0.65 * e), rng.uniform(0.70, 1.0))
    m, tone = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA), cv2.resize(tone, (w, h), interpolation=cv2.INTER_AREA)
    c = lerp('#6f9f9b', '#ffffff', np.clip((tone / np.maximum(m, 0.05) - 0.45) / 0.50, 0, 1))
    i = ndi.distance_transform_edt(m < 0.3, return_distances=False, return_indices=True)
    m[:6] = 0                                                   # clear margin: small mip levels must not pick up the neighbours
    m[:, :5] = 0
    m[:, -5:] = 0
    return np.concatenate([np.clip(c[tuple(i)], 0, 1), m[..., None]], -1)


def atlas():
    A = ex.Atlas(256, 3)
    o = lambda a: np.concatenate([a, np.ones(a.shape[:2] + (1,))], -1)      # noqa: E731
    box = dict(skin=A.add(o(skin()), 256, 118, False), back=A.add(spray(150, 104, 5, 60, 0.5, 0.87), 156, 110, False), fin=A.add(o(fin()), 60, 60, False), plate=A.add(o(plate()), 30, 40, False))
    A.x, A.y, A.row = 162, 178, 0
    box['front'] = A.add(spray(88, 66, 8, 26, 0.55, 0.78), 94, 72, False)
    for k in ('back', 'front'):
        x0, y0, x1, y1 = box[k]
        box[k] = (x0 + 3 / 256.0, y0 + 4 / 256.0, x1 - 3 / 256.0, y1)
    return A.image(), box


def build(n=768):
    L = kr.plain(n, 134, 47)
    X, Y, dx = L.X, L.Y, L.dx
    a = np.arctan2(Y + 1, X)
    ins = (1 + 0.14 * fbm(np.cos(a) * 1.5, np.sin(a) * 1.5, 1.0, 4, 2) - np.hypot((X - 1) / 67.0, (Y + 1) / 52.0)) * 52 + 3.0 * L.noise(9, 4, 1)
    img, box = atlas()
    B = kr.Bodies()
    f1 = Fish(B, LEAPER, box, 1.22)
    f1.plates(np.linspace(0.235, 0.62, 9))
    f1.pectoral(1, s=0.225, down=118, k=1.12, drop=1.0, sweep=1.6)
    f1.pectoral(-1, s=0.235, down=125, k=1.0, drop=0.9)
    f1.barbels([158, 158, 158])
    f2 = Fish(B, CRUISER, box, 1.20)
    f2.plates(np.linspace(0.225, 0.76, 12))
    f2.dorsal()
    f2.tail()
    f2.pectoral(-1, down=88.0, drop=0.0)
    f2.pectoral(1, down=88.0, drop=0.0)
    f3 = Fish(B, FOLLOWER, box, 1.05)
    f3.plates(np.linspace(0.24, 0.74, 10))
    f3.dorsal()
    f3.tail()
    B.light(deep=0.5, sea=(2.0, 2.1, 1.9))
    # ---- the water: rings from the leap, bow waves of the swimmers
    cx, cy = LEAP
    r = np.hypot(X - cx, Y - cy) + 1.6 * L.noise(16, 3, 3)
    h = 0.90 * np.cos(2 * math.pi * r / 9.0) * np.exp(-np.maximum(r - 12, 0) / 30) * sstep(9, 16, r)
    wash = np.zeros(X.shape)
    for f, s0 in ((f2, 0.10), (f3, 0.12)):
        P, T, D, S, rr = f.frame(np.linspace(0.02, 1.0, 60))
        t = kr.unit(T[8, :2])
        u, v = (X - P[4, 0]) * t[0] + (Y - P[4, 1]) * t[1], (X - P[4, 0]) * -t[1] + (Y - P[4, 1]) * t[0]
        k = np.abs(v) - 0.33 * np.maximum(u, 0) - 3.0
        h += 0.55 * np.exp(-(k / 2.0) ** 2) * sstep(-3, 4, u) * np.exp(-np.maximum(u, 0) / 38) - 0.38 * np.exp(-((k + 3.4) / 2.0) ** 2) * sstep(-3, 4, u) * np.exp(-np.maximum(u, 0) / 38)
        half = np.sqrt(np.clip(rr ** 2 - (Z - P[:, 2]) ** 2, 0, None))
        side = np.stack([-T[:, 1], T[:, 0]], 1)
        shape = kr.paint(L, [np.r_[P[:, :2] + side * half[:, None], (P[:, :2] - side * half[:, None])[::-1]]], 3) > 0.5
        wash = np.maximum(wash, kr.foam(L, shape, 0.75, 3, rows=1, thin=0.10) * (0.35 + 0.65 * sstep(26, 4, u)))
    h += 0.16 * kw.ripples(X, Y) + 0.10 * L.noise(5, 3, 5)
    sea = kw.water(1.15 * h, dx, '#12332f', '#2f6656', '#a9c9c0', '#3b6c6a', 0.66)
    # ---- what is under water: bellies, fins, tails
    dim = np.zeros(X.shape)
    for f in (f2, f3):
        t = B.v[B.f]
        low = t[..., 2].min(1) < Z + 0.3
    dim = kr.paint(L, [p[:, :2] for p in t[low & (t[..., 2].max(1) > -9)]], 2, 0.9)
    sea = lerp(sea, '#5d6a45', 0.45 * dim)
    # ---- mirror image, shadow, foam
    mc, ma = B.mirror(L)
    sea = lerp(sea, sea * 0.4 + mc * 0.6, 0.48 * L.blur(ma, 0.7) * np.clip(0.8 + 0.9 * h + 0.7 * fbm(X * 0.5, Y * 2.0, 1 / 2.6, 3, 14), 0, 1.3))
    sea = sea * (1 - 0.32 * B.shadow(L, 1.4) * sstep(2, 26, ins))[..., None]
    b1, b2 = L.noise(2.4, 4, 6), L.noise(7, 4, 7)
    ring = sstep(14.0, 7.5, np.hypot(X - cx, (Y - cy) * 1.08) + 5.0 * b2 + 2.2 * b1)
    lace = sstep(27, 11, r + 7 * b2) * sstep(0.20, 0.42, np.abs(L.noise(3.4, 4, 8)) * -1.0 + 0.45 + 0.25 * b2)
    d1, d2, dk = cells(X, Y, 1 / 2.7, 21, 0.95)
    drops = sstep(0.30, 0.16, d1) * (dk > 0.55) * sstep(31, 16, r + 4 * b2)
    foot = np.maximum(sstep(1.25, 0.75, np.hypot((X - cx) / 17.0, (Y - cy - 4.0) / 5.0) + 0.25 * b1 + 0.2 * b2), sstep(1.25, 0.75, np.hypot((X - cx - 0.5) / 13.0, (Y - cy + 8.6) / 4.6) + 0.25 * b1 + 0.2 * b2))
    white = np.clip(np.maximum(np.maximum(np.maximum(ring, foot), 0.62 * lace), np.maximum(0.85 * drops, wash)), 0, 1)
    sea = lerp(sea, lerp('#cfe6df', '#ffffff', np.clip(0.6 + 1.2 * b1, 0, 1)), 0.93 * white)
    L.alpha = np.maximum(sstep(0, 19, ins), 0.0)
    parts, tex = L.finish(NAME, np.clip(sea, 0, 1), nvert=90, ambient=0.60, ao_strength=0.0, sharpen=0.40, fit_sigma=0.5)
    parts.append(B.part('fish', NAME + '_b.dds'))
    for nm, key, y, x0, x1, tall in (('spray1', 'back', cy + 4.5, cx - 21, cx + 21, 29.0), ('spray2', 'front', cy - 8.0, cx - 15, cx + 16, 17.0)):
        parts.append(kw.upright(nm, NAME + '_b.dds', (0.0, y, Z - 0.6), x0, x1, tall, box[key], 1, 1, 0.45 * tall, 'cutout_nb', double_sided=True))
    tex[NAME + '_b.dds'] = (img, 'dxt5')
    return ks.lift(parts, tex, n, TERRAINS[0])


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
