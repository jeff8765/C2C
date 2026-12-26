# -*- coding: utf-8 -*-
"""k_farm - parcels of farmland for tile improvements: grain, potatoes, fallow, stubble, flax, pasture. T = patch.Tile."""
import math

import numpy as np

import sculpt as sc
from sculpt import lerp, sstep, tint


class Fields(object):
    """Colour, relief and cover of a patchwork: f.parcel(...) per field, then col, a = f.done(grass)."""

    def __init__(self, T, verge=2.2):
        self.T = T
        self.col = np.zeros(T.X.shape + (3,))
        self.on = np.zeros(T.X.shape)
        self.H = np.zeros(T.X.shape)
        self.k = 0
        self.wob = (1.3 * T.noise(26, 3, 201), 1.3 * T.noise(26, 3, 202))

    def parcel(self, cx, cy, w, d, rot=0.0, kind='grain', along=None, corner=3.0, curve=0.0):
        """Field of w x d units, turned by rot degrees; rows run along its longer side; curve bends the rows (furlong)."""
        T, k = self.T, self.k
        self.k += 1
        a = math.radians(rot)
        X, Y = T.X - cx + self.wob[0], T.Y - cy + self.wob[1]
        u, v = X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a)
        v = v + curve * np.sin(u / max(w, 1) * math.pi)
        qx, qy = np.abs(u) - w / 2.0 + corner, np.abs(v) - d / 2.0 + corner
        sd = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - corner     # < 0 inside
        sd = sd + 0.5 * T.noise(4, 3, 210)
        m = sstep(0.7, -0.7, sd)
        if (w >= d) if along is None else along == 'u':
            s, t = v, u
        else:
            s, t = u, v
        c, h = getattr(self, kind)(s, t, sd, k)
        self.col = lerp(self.col, c, m)
        self.H = self.H * (1 - m) + h * m
        self.on = np.maximum(self.on, m)
        return u, v, sd

    # -- kinds: s = across the rows, t = along them
    def grain(self, s, t, sd, k, base=('#c99a34', '#e3c063'), tall=2.0):
        T = self.T
        lodge = T.noise(20, 4, 220 + k)                                       # wind lies in the corn
        tram = sstep(0.55, 0.25, np.abs(np.mod(s + 7, 14) - 7) - 0.15) + sstep(0.55, 0.25, np.abs(np.mod(s + 5.2, 14) - 7) - 0.15)
        c = lerp(base[0], base[1], 0.5 + 0.7 * lodge + 0.16 * np.sin(s * 3.2 + 2 * T.noise(8, 3, 230 + k)))
        c = tint(c, 1 + 0.18 * T.photo('grass', 22.5, k) + 0.10 * T.photo('sand', 30, k))
        c = lerp(c, '#8d6c34', 0.45 * np.clip(tram, 0, 1))
        return c, tall * sstep(0.0, -1.0, sd) + 0.35 * lodge - 0.8 * np.clip(tram, 0, 1) + 0.25 * T.noise(1.6, 2, 240 + k)

    def flax(self, s, t, sd, k):
        T = self.T
        c, h = self.grain(s, t, sd, k, ('#6d8a4a', '#8ea05a'), 1.2)
        f1, _, i = T.cells(2.2, 275 + k)
        bloom = sstep(0.55, 0.30, f1) * sstep(-0.35, 0.25, T.noise(22, 4, 276 + k)) * (i > 0.15)
        return lerp(c, lerp('#7f97c4', '#a9b8dc', i), 0.8 * bloom), h

    def rape(self, s, t, sd, k):
        return self.grain(s, t, sd, k, ('#d2b61c', '#f0da3c'), 1.6)

    def potatoes(self, s, t, sd, k, leaf=('#54802e', '#8aad44'), pitch=3.4):
        T = self.T
        r = np.abs(np.mod(s, pitch) - pitch / 2) / (pitch / 2)                 # 0 = middle between, 1 = on the ridge
        plant = 0.5 + 0.5 * np.sin(t * 2.6 + 9 * np.floor(s / pitch))
        cover = sstep(0.38, 0.62, r + 0.16 * plant + 0.25 * T.noise(3, 3, 250 + k) + 0.18 * T.noise(24, 3, 251 + k))
        soil = tint('#6a4a30', 1 + 0.22 * T.photo('earth', 30, k))
        c = lerp(soil, tint(lerp(leaf[0], leaf[1], plant), 1 + 0.25 * T.photo('lush', 30, k)), cover)
        return c, 1.5 * r * cover + 0.3 * r

    def cabbage(self, s, t, sd, k):
        return self.potatoes(s, t, sd, k, ('#5f8a62', '#9fc08c'), 4.2)

    def fallow(self, s, t, sd, k):
        T = self.T
        r = np.abs(np.mod(s + 0.5 * T.noise(18, 3, 260 + k), 2.6) - 1.3) / 1.3
        c = tint(lerp('#54382a', '#8a6444', r * 0.8 + 0.25 * T.noise(16, 4, 261 + k)), 1 + 0.25 * T.photo('earth', 30, k))
        return c, 0.9 * r + 0.3 * T.noise(1.8, 2, 262 + k)

    def stubble(self, s, t, sd, k):
        T = self.T
        r = 0.5 + 0.5 * np.sin(s * 2 * math.pi / 1.9)
        c = lerp('#b99a5c', '#d8c080', r)
        c = lerp(c, '#8c7440', 0.4 * sstep(0.0, 0.5, T.noise(18, 4, 270 + k)))
        return tint(c, 1 + 0.18 * T.photo('grass', 22.5, k)), 0.3 * r

    def pasture(self, s, t, sd, k):
        T = self.T
        c = lerp('#6f852a', '#93a03c', 0.5 + 0.8 * T.noise(20, 4, 280 + k))
        c = lerp(c, '#a99a62', 0.6 * sstep(0.22, 0.5, T.noise(14, 4, 281 + k)))            # worn patches
        return tint(c, 1 + 0.2 * T.photo('grass', 30, k)), 0.4 * T.noise(5, 3, 282 + k)

    def track(self, pts, width=3.0, col='#a88d66'):
        """Cart track with two ruts and a green middle, drawn over the fields."""
        T = self.T
        d, _ = T.line(T.X + self.wob[0], T.Y + self.wob[1], pts)
        d = d + 0.35 * T.noise(5, 3, 290)
        m = sstep(width, width - 1.2, d)
        rut = np.exp(-((d - 0.48 * width) / (0.24 * width)) ** 2)
        c = lerp('#83904a', tint(col, 1 + 0.2 * T.photo('sand', 30)), np.clip(0.35 + 0.9 * rut, 0, 1))
        self.col = lerp(self.col, c, m)
        self.H = self.H * (1 - m) - 0.35 * rut * m
        self.on = np.maximum(self.on, 0.92 * m)
        return m

    def yard(self, cx, cy, rx, ry, col='#a08a68', soft=5.0):
        T = self.T
        q = np.hypot((T.X - cx) / rx, (T.Y - cy) / ry) + 0.16 * T.noise(16, 4, 295)
        m = sstep(1.0, 1.0 - soft / max(rx, ry), q)
        c = tint(col, 1 + 0.22 * T.photo('earth', 30, 5) + 0.12 * T.noise(10, 4, 296))
        self.col = lerp(self.col, c, m)
        self.H = self.H * (1 - m) + m * 0.2 * T.noise(4, 3, 297)
        self.on = np.maximum(self.on, 0.95 * m)
        return m

    def done(self, reach=4.5, verge=('#6b7a22', '#879434')):
        """Grass verges round everything, melting outwards. Sets T.H; returns (colour, cover)."""
        T = self.T
        grass = tint(lerp(verge[0], verge[1], 0.5 + 0.9 * T.noise(12, 4, 298)), 1 + 0.22 * T.photo('grass', 30) + 0.12 * T.photo('scrub', 45))
        near = T.L.blur(self.on, reach)
        ground = sstep(0.04, 0.42, near + 0.10 * T.noise(7, 4, 299)) * sstep(92, 86, np.maximum(np.abs(T.X), np.abs(T.Y)))
        T.H = T.H + self.H * self.on + (1 - self.on) * 0.6 * T.noise(3.5, 3, 300) * ground
        return lerp(grass, self.col, self.on), np.maximum(0.98 * self.on * sstep(92.5, 90, np.maximum(np.abs(T.X), np.abs(T.Y))), 0.80 * ground)


def cow(B, x, y, rot, s=1.0, key='coat', tone=1.0, graze=False):
    """Grazing animal of 26 triangles: body, neck and head, legs as two dark slabs."""
    W, z = B.frame(x, y, rot), B.z

    def bx(u0, u1, v, z0, z1, t):
        a, b, c, d = (u0, -v), (u1, -v), (u1, v), (u0, v)
        P = [a, b, c, d]
        for k in range(4):
            p, q = P[k], P[(k + 1) % 4]
            B.poly([W(p[0] * s, p[1] * s, z + z0 * s), W(q[0] * s, q[1] * s, z + z0 * s), W(q[0] * s, q[1] * s, z + z1 * s), W(p[0] * s, p[1] * s, z + z1 * s)],
                   [(0, 1), (1, 1), (1, 0), (0, 0)], key, t)
        B.poly([W(p[0] * s, p[1] * s, z + z1 * s) for p in P], [(0, 1), (1, 1), (1, 0), (0, 0)], key, t)
    bx(-1.7, 1.5, 0.62, 0.9, 2.3, tone)
    bx(1.4, 2.6, 0.32, 0.3 if graze else 1.9, 1.2 if graze else 2.8, tone * 0.9)
    for u in (-1.4, 1.1):
        B.poly([W((u - 0.2) * s, -0.5 * s, z - 1), W((u + 0.25) * s, -0.5 * s, z - 1), W((u + 0.25) * s, -0.5 * s, z + 1.0 * s), W((u - 0.2) * s, -0.5 * s, z + 1.0 * s)],
               [(0, 1), (1, 1), (1, 0), (0, 0)], key, tone * 0.55)
    B.stamp(x, y, rot, 3.6 * s, 1.4 * s, 2.0 * s)


def bale(B, x, y, rot, key='hay', r=1.7, w=2.6, seg=7):
    """Round straw bale lying on its side."""
    W, z = B.frame(x, y, rot), B.z
    ring = [(r * math.cos(2 * math.pi * k / seg), r * 0.95 + r * math.sin(2 * math.pi * k / seg)) for k in range(seg)]
    for k in range(seg):
        (v0, z0), (v1, z1) = ring[k], ring[(k + 1) % seg]
        B.poly([W(-w / 2, v0, z + z0), W(-w / 2, v1, z + z1), W(w / 2, v1, z + z1), W(w / 2, v0, z + z0)][::-1], [(0, 0), (0, 0.3), (1, 0.3), (1, 0)], key)
    for s in (1, -1):
        P = [W(s * w / 2, v, z + q) for v, q in ring][::s]
        B.poly(P, [(0.5 + 0.5 * math.cos(6.283 * k / seg), 0.5 + 0.5 * math.sin(6.283 * k / seg)) for k in range(seg)], key, 0.9)
    B.stamp(x, y, rot, w, 2 * r, 1.8 * r)


def hedge(F, T, pts, r=4.0, which=2, step=5.0, seed=1, gaps=0.08, tone=0.92, trees=0.0, tree_kind=0):
    """Hedge of bushes along a line (plan points), with gaps and now and then a tree."""
    rng = np.random.default_rng(seed)
    P = sc.smooth_line(pts, 200)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    for q in np.arange(0, s[-1], step):
        if rng.random() < gaps:
            continue
        x, y = np.interp(q, s, P[:, 0]) + rng.normal(0, 0.5), np.interp(q, s, P[:, 1]) + rng.normal(0, 0.5)
        if rng.random() < trees:
            F.leafy(x, y, T_Z, 15 + 5 * rng.random(), 5.5 + 1.5 * rng.random(), layers=4, which=tree_kind, tone=1.0)
        else:
            F.bush(x, y, T_Z - 0.6, r * (0.85 + 0.35 * rng.random()), which=which, tone=tone)


T_Z = 2.5
