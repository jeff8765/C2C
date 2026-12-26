# -*- coding: utf-8 -*-
"""k_plant - single large plants for map resources: painted leaves with ribs, broad crowns on limbs, berries, blossoms.

    pic = leaves(rings=[(0.55, 9, 0.44, 0.17)], col=('#2c5a1e', '#9cc24a'), rib='#d9e08a')      one layer of foliage from above
    F = Plant(NAME, [pic, pic2, 'leafy'], seed, bark, n=512)      up to 4 pictures or kinds of trees_v2
    F.broad(x, y, z, h, r, trunk=4, clumps=20)                    broad tree: flared trunk, limbs, leaf clumps on an ellipsoid
    F.clump(p, r, normal, which, tone)                            one domed layer that looks along its normal
    F.stem(path, radii, tone, tint=fn(z))                         stem or limb; tint = colour factors by height
    T = ground(NAME, seed, n)                                     Tile of 124 units for a resource (use tex=256 in finish)
All light is baked for the fixed sun; resources are 80 to 110 units wide and 30 to 65 high."""
import math

import numpy as np

import patch
import sculpt as sc
import trees_v2
from sculpt import C, lerp, sstep, tint      # noqa: F401

Q = 4


def ground(name, seed, n, half=62.0):
    return patch.Tile(name, seed, n=min(n, 512), half=half)


def spot(T, r=44.0, soft=16.0, grit=7.0, wobble=0.22, cx=0.0, cy=0.0, sx=1.0, sy=1.0, seed=0):
    """Soft ragged patch 0..1 round (cx, cy)."""
    X, Y = (T.X - cx) / sx, (T.Y - cy) / sy
    a = np.arctan2(Y, X)
    k = r * (1 + wobble * sc.fbm(np.cos(a) * 1.8, np.sin(a) * 1.8, 1.0, 4, T.seed * 3 + seed))
    return sstep(0, soft, k - np.hypot(X, Y) + grit * T.noise(8, 4, 600 + seed)) * sstep(T.half, T.half - 4, np.maximum(np.abs(T.X), np.abs(T.Y)))


# ================================================================================================ leaf pictures
def _shape(kind, m=15):
    """(position along the leaf 0..1, half width 0..1)"""
    t = np.linspace(0, 1, m)
    if kind == 'heart':
        w = np.sin(math.pi * t ** 0.52) * (1 - 0.10 * t)
        w[0] = 0.35
    elif kind == 'lance':
        w = np.sin(math.pi * t ** 0.85) ** 1.15
    elif kind == 'round':
        w = np.sqrt(np.clip(1 - (2 * t - 1) ** 2, 0, 1))
    else:                                                    # oval with a drawn-out tip
        w = np.sin(math.pi * t ** 0.78) ** 0.9 * (1 - 0.25 * t ** 6)
    return t, w


class Pic(object):
    """RGBA picture painted at four times its size; everything is given in fractions of the picture's half width."""

    def __init__(self, n=224, seed=1, base='#4a6a2a'):
        self.n, self.S = n, n * Q
        self.rng = np.random.default_rng(seed * 31 + 5)
        self.img = np.zeros((self.S, self.S, 3), np.float32) + C(base).astype(np.float32)
        self.al = np.zeros((self.S, self.S), np.float32)
        self.c, self.R = self.S / 2.0, self.S / 2.0 - 2 * Q

    def px(self, x, y):
        return self.c + x * self.R, self.c - y * self.R

    def poly(self, P, col, a=1.0):
        import cv2
        p = np.array([[self.px(x, y) for x, y in P]]) * 8
        cv2.fillPoly(self.img, p.astype(np.int32), [float(v) for v in np.clip(col, 0, 1)], cv2.LINE_8, 3)
        cv2.fillPoly(self.al, p.astype(np.int32), a, cv2.LINE_8, 3)

    def line(self, p, q, col, w):
        import cv2
        a, b = [tuple(int(v * 8) for v in self.px(*e)) for e in (p, q)]
        cv2.line(self.img, a, b, [float(v) for v in np.clip(col, 0, 1)], max(int(w * self.R), 1), cv2.LINE_8, 3)
        cv2.line(self.al, a, b, 1.0, max(int(w * self.R), 1), cv2.LINE_8, 3)

    def ball(self, x, y, r, col):
        import cv2
        for k, (d, s, f) in enumerate(((0, 1.12, 0.40), (0, 1.0, 0.85), (0.16, 0.72, 1.15), (0.34, 0.30, 1.75))):
            cx, cy = self.px(x + 0.79 * d * r, y - 0.61 * d * r)
            c = np.clip(C(col) * f + (0.10 if k == 3 else 0), 0, 1)
            cv2.circle(self.img, (int(cx * 8), int(cy * 8)), int(s * r * self.R * 8), [float(v) for v in c], -1, cv2.LINE_8, 3)
            cv2.circle(self.al, (int(cx * 8), int(cy * 8)), int(s * r * self.R * 8), 1.0, -1, cv2.LINE_8, 3)

    def leaf(self, x, y, ang, l, w, dark, light, t=0.5, rib=None, kind='oval', bend=0.0, edge=0.42):
        """Leaf from its base (x, y); t = brightness 0..1."""
        d, n = np.array([math.cos(ang), math.sin(ang)]), np.array([-math.sin(ang), math.cos(ang)])
        s, h = _shape(kind)
        mid = np.array([np.array([x, y]) + d * l * q + n * bend * l * math.sin(math.pi * q * 0.5) for q in s])
        c = (C(dark) + (C(light) - C(dark)) * t) * (1 + self.rng.normal(0, 0.05, 3))
        g = 0.035 + 0.05 * w
        out = np.concatenate([mid + n * (w * h[:, None] + g * (h[:, None] > 0.02)), (mid - n * (w * h[:, None] + g * (h[:, None] > 0.02)))[::-1]])
        self.poly(out, C(dark) * edge)
        left, right = mid + n * (w * h)[:, None], mid - n * (w * h)[:, None]
        sun = n @ np.array([0.79, -0.61])                                  # which half looks to the sun
        self.poly(np.concatenate([left, mid[::-1]]), c * (1 + 0.20 * sun))
        self.poly(np.concatenate([right, mid[::-1]]), c * (1 - 0.20 * sun))
        if rib is not None:
            for a, b in zip(mid[:-3], mid[1:-2]):
                self.line(a, b, C(rib), 0.016)
            for q in (3, 5, 7, 9):
                for sg in (1, -1):
                    e = mid[min(q + 2, len(mid) - 1)] + sg * n * w * h[min(q + 2, len(h) - 1)] * 0.82
                    self.line(mid[q], e, lerp(c, rib, 0.40), 0.008)

    def done(self):
        import cv2
        n = self.n
        a = cv2.resize(self.al, (n, n), interpolation=cv2.INTER_AREA)
        rgb = cv2.resize(self.img * self.al[..., None], (n, n), interpolation=cv2.INTER_AREA) / np.maximum(a, 1e-3)[..., None]
        m = (a > 0.05).astype(np.float32)
        fill = cv2.blur(rgb * m[..., None], (11, 11)) / np.maximum(cv2.blur(m, (11, 11)), 1e-3)[..., None]
        rgb = np.where(m[..., None] > 0, rgb, np.where(fill.sum(-1, keepdims=True) > 0, fill, self.img.mean((0, 1))))
        a = np.clip(a * 1.6, 0, 1)
        a[[0, -1]], a[:, [0, -1]] = 0, 0
        return np.concatenate([np.clip(rgb, 0, 1), a[..., None]], -1)


def leaves(rings, col, n=224, seed=1, rib=None, kind='oval', twig=None, extra=None):
    """Rosette from above. rings = [(start radius, count, length, half width)] from the outside to the inside."""
    p = Pic(n, seed, col[0])
    if twig:
        for k in range(rings[0][1]):
            a = 2 * math.pi * (k + 0.5) / rings[0][1] + p.rng.normal(0, 0.1)
            p.line((0, 0), (0.7 * math.cos(a), 0.7 * math.sin(a)), C(twig), 0.03)
    for i, (r0, m, l, w) in enumerate(rings):
        ph = p.rng.random() * 6.28
        for k in range(m):
            a = ph + 2 * math.pi * k / m + p.rng.normal(0, 0.35 / m * 2)
            q = r0 * (0.92 + 0.16 * p.rng.random())
            t = np.clip(0.25 + 0.55 * (i + 1.0) / len(rings) + p.rng.normal(0, 0.14) + 0.12 * (math.cos(a) * 0.79 - math.sin(a) * 0.61), 0, 1)
            p.leaf(q * math.cos(a), q * math.sin(a), a + p.rng.normal(0, 0.22), l * (0.88 + 0.24 * p.rng.random()), w * (0.9 + 0.2 * p.rng.random()), col[0], col[1], t, rib, kind,
                   p.rng.normal(0, 0.10))
    if extra:
        extra(p)
    return p.done()


def sprays(col, n=224, seed=1, nleaf=170, l=0.17, w=0.055, twig='#5a4a36', rib=None, accent=None, naccent=0.0, kind='oval', reach=0.80):
    """Irregular layer of many small leaves on twigs (camphor, oak, sandalwood); accent = colour of young leaves."""
    p = Pic(n, seed, col[0])
    tw = [(k * 2 * math.pi / 11 + p.rng.normal(0, 0.22), 0.45 + 0.45 * p.rng.random()) for k in range(11)]
    for a, r in tw:
        p.line((0, 0), (r * math.cos(a), r * math.sin(a)), C(twig), 0.022)
    pts = []
    for k in range(nleaf):
        a, r = tw[k % len(tw)]
        q = r * p.rng.random() ** 0.55
        x, y = q * math.cos(a) + p.rng.normal(0, 0.13), q * math.sin(a) + p.rng.normal(0, 0.13)
        if math.hypot(x, y) < reach:
            pts.append((x, y))
    pts.sort(key=lambda e: -math.hypot(*e))
    for k, (x, y) in enumerate(pts):
        a = math.atan2(y, x) + p.rng.normal(0, 0.9)
        t = np.clip(0.30 + 0.70 * k / len(pts) + p.rng.normal(0, 0.16) + 0.15 * (x * 0.79 - y * 0.61), 0, 1)
        c = (accent, accent) if accent and p.rng.random() < naccent else col
        p.leaf(x, y, a, l * (0.75 + 0.5 * p.rng.random()), w * (0.8 + 0.4 * p.rng.random()), c[0], c[1], t, rib, kind, 0.0, 0.72)
    return p.done()


# ================================================================================================ plants
class Plant(trees_v2.Foliage):
    def __init__(self, name, pics, seed=1, bark='#5a4636', palettes=None, n=512):
        kinds = [k if isinstance(k, str) else 'leafy' for k in pics]
        super(Plant, self).__init__(name, kinds, seed, bark, palettes, n)
        s = n * 7 // 16
        for i, k in enumerate(pics):
            if not isinstance(k, str):
                import cv2
                x, y = (i % 2) * s, (i // 2) * s
                self.img[y:y + s, x:x + s] = np.clip(cv2.resize(k.astype(np.float32), (s, s), interpolation=cv2.INTER_AREA), 0, 1) if k.shape[0] != s else k

    def clump(self, p, r, nrm, which=0, tone=1.0, dome=0.30, turn=None, side=0.16):
        """Domed square layer at p that looks along nrm; brighter towards the sun."""
        n = np.asarray(nrm, float) / np.linalg.norm(nrm)
        a = np.cross(n, (0.13, 0.99, 0.02) if abs(n[1]) < 0.9 else (1.0, 0.0, 0.0))
        a /= np.linalg.norm(a)
        b = np.cross(n, a)
        t0 = self.rng.random() * 6.28 if turn is None else turn
        u0, v0, u1, v1 = self.box[which]
        p = np.asarray(p, float)
        V, UV, col = [p + n * dome * r], [((u0 + u1) / 2, (v0 + v1) / 2)], [tone]
        for k, (du, dv) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
            t = t0 + math.pi / 4 + k * math.pi / 2
            d = math.cos(t) * a + math.sin(t) * b
            V.append(p + 1.414 * r * d - n * 0.12 * r)
            UV.append((u0 + du * (u1 - u0), v0 + dv * (v1 - v0)))
            col.append(tone * (1 + side * float(d @ np.array([0.567, -0.434, 0.70]))))
        c = np.clip(np.array(col), 0, 1)
        self.ms.append(trees_v2._mesh(V, [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1)], UV, np.stack([c, c, c, np.ones(5)], 1)))

    def stem(self, path, radii, seg=6, tone=1.0, tint=None):
        m = trees_v2.outward(*trees_v2.tube(path, radii, seg, self.bark))
        c = np.tile([tone, tone, tone, 1.0], (len(m.v), 1))
        if tint is not None:
            c[:, :3] = np.clip(c[:, :3] * np.array([tint(z) for z in m.v[:, 2]]), 0, 1)
        m.c = c
        self.ms.append(m)

    def broad(self, x, y, z, h, r, trunk=3.5, limbs=6, clumps=20, which=(0,), start=0.42, tone=1.0, tint=None, size=0.44, low=-0.40, lean=(0.0, 0.0), squash=1.0,
              seg=8, limbtone=0.85, fork=0.30):
        """Broad tree of height h with a crown of radius r. fork = height of the first fork (part of h)."""
        rng = self.rng
        cz, rz = z + h * (start + 1.0) / 2.0, h * (1.0 - start) / 2.0
        c = np.array([x + lean[0], y + lean[1], cz])
        zf = z + h * fork
        f = np.array([x + 0.45 * lean[0], y + 0.45 * lean[1], zf])
        self.stem([(x, y, z - 2.5), (x, y, z + 0.8), (x + 0.1 * lean[0], y + 0.1 * lean[1], z + 0.35 * h * fork), tuple(f), tuple(f + (0, 0, 1.5))],
                  [trunk * 1.75, trunk * 1.32, trunk, trunk * 0.92, trunk * 0.7], seg, 1.0, tint)
        ph = rng.random() * 6.28
        for k in range(limbs):                                              # limbs rise from the fork into the crown
            a = ph + 2 * math.pi * k / limbs + rng.normal(0, 0.2)
            e = c + np.array([math.cos(a) * r * 0.62, math.sin(a) * r * 0.62 * squash, rz * (-0.15 + 0.35 * rng.random())])
            m = f * 0.45 + e * 0.55 + np.array([0, 0, -0.10 * r + 0.04 * h])
            self.stem([tuple(f - (0, 0, 1.0)), tuple(m), tuple(e)], [trunk * 0.62, trunk * 0.40, trunk * 0.14], 4, limbtone)
        self.disc((c[0], c[1], cz - 0.15 * rz), r * 0.80, which[0], droop=0.10, tone=tone * 0.42, side=0.05)     # the dark inside closes the gaps
        for k in range(clumps):
            zt = 1 - (k + 0.5) / clumps * (1 - low)
            q = math.sqrt(max(0.0, 1 - zt * zt))
            a = ph + 2.39996 * k + rng.normal(0, 0.12)
            d = np.array([q * math.cos(a), q * math.sin(a), zt])
            j = 1 + rng.normal(0, 0.05)
            p = c + d * np.array([r * 0.78 * j, r * 0.78 * j * squash, rz * 0.86])
            n = d * np.array([1, 1, 1.25]) + np.array([0, 0, 0.45])
            n /= np.linalg.norm(n)
            lit = 0.46 + 0.62 * max(0.0, float(n @ sc.SUN)) * (0.80 + 0.20 * zt)
            self.clump(p, r * size * (0.88 + 0.26 * rng.random()), n, which[k % len(which)], tone * lit)
        self.spots.append((x + lean[0], y + lean[1], h, r, 0.70))
        return c, rz


def _lobes(rng, m, spread=0.56, size=0.46):
    """m lobes of a crown: one on top, the others round it at unequal heights: (dx, dy, dz, radius) in parts of r."""
    out = [(rng.normal(0, 0.06), 0.10 + rng.normal(0, 0.05), 0.42, size * 1.12)]
    ph = rng.random() * 6.28
    for k in range(m - 1):
        a = ph + 2 * math.pi * k / (m - 1.0) + rng.normal(0, 0.16)
        out.append((spread * math.cos(a) * (0.9 + 0.2 * rng.random()), spread * math.sin(a) * (0.9 + 0.2 * rng.random()), -0.12 + 0.30 * rng.random(), size * (0.82 + 0.30 * rng.random())))
    return out


def lobed(F, x, y, z, h, r, trunk=3.0, m=7, which=(0,), low=0.50, fork=0.36, tone=1.0, tint=None, lean=(0.0, 6.0), squash=0.82, spread=0.56, size=0.46, limbtone=0.8, seg=8,
          per=6, leaf=0.62, flat=0.62, cut=None):
    """Tree whose crown is made of m separate leafy lobes on their own limbs; the crown's underside is at low * h.
    lean = shift of the crown (north = away from the camera, so that the trunk shows)."""
    rng = F.rng
    c = np.array([x + lean[0], y + lean[1], z + h * (low + 0.42 * (1 - low))])
    f = np.array([x + 0.55 * lean[0], y + 0.55 * lean[1], z + h * fork])
    path = [(x, y, z - 2.5), (x, y, z + 0.8), (x + 0.1 * lean[0], y + 0.12 * lean[1], z + 0.3 * h * fork), (x + 0.32 * lean[0], y + 0.34 * lean[1], z + 0.72 * h * fork), tuple(f), tuple(f + (0, 0, 1.5))]
    rad = [trunk * 1.85, trunk * 1.35, trunk, trunk * 0.92, trunk * 0.95, trunk * 0.7]
    if cut is None:
        F.stem(path, rad, seg, 1.0, tint)
    else:                                                    # bark taken up to the height cut: a clear edge, the bark above stands proud
        zz = [q[2] for q in path]

        def at(q):
            return tuple(float(np.interp(q, zz, [e[i] for e in path])) for i in (0, 1)) + (q,)

        def rr(q):
            return float(np.interp(q, zz, rad))
        lo = [q for q in zz if q < cut - 0.3] + [cut - 0.05]
        hi = [cut + 0.05] + [q for q in zz if q > cut + 0.3]
        F.stem([at(q) for q in lo] + [at(cut + 1.0)], [0.93 * rr(q) for q in lo] + [0.5 * rr(cut)], seg, 1.0, tint)
        F.stem([at(q) for q in hi], [1.10 * rr(q) for q in hi], seg, 1.0, tint)
    up = h * (1 - low)
    for dx, dy, dz, s in _lobes(rng, m, spread, size):
        p = c + np.array([dx * r, dy * r * squash, dz * up])
        q = f * 0.5 + p * 0.5 + np.array([0, 0, -0.05 * h])
        F.stem([tuple(f - (0, 0, 1.2)), tuple(q), tuple(p)], [trunk * 0.66, trunk * 0.42, trunk * 0.12], 4, limbtone, tint)
        R = s * r
        F.disc((p[0], p[1], p[2] - 0.22 * R), R * 0.92, which[0], droop=0.05, tone=tone * 0.50, side=0.08, tilt=0.05)              # shaded underside
        hi = 0.86 + 0.16 * (dz + 0.12) / 0.54
        for k in range(per):
            if k == 0:
                d = np.array([0.0, 0.0, 1.0])
            else:
                a = 2 * math.pi * k / (per - 1.0) + rng.normal(0, 0.25)
                e = 0.42 + 0.22 * rng.random()
                d = np.array([math.cos(a) * math.sqrt(1 - e * e), math.sin(a) * math.sqrt(1 - e * e), e])
            nn = d + np.array([0, -0.10, 0.55])
            nn /= np.linalg.norm(nn)
            lit = 0.60 + 0.46 * max(0.0, float((d * [1, 1, 0.8]) @ sc.SUN))
            F.clump(p + d * np.array([R * 0.62, R * 0.62, R * flat]), R * leaf * (0.92 + 0.2 * rng.random()), nn, which[int(rng.integers(len(which)))], tone * lit * hi, dome=0.26)
        F.spots.append((p[0], p[1], p[2] - z + 0.4 * R, R * 1.05, 0.95))
    return c


def frond(col=('#2f6a22', '#b4e062'), rib='#dfe89a', n=224, seed=1, pairs=15, l=0.86, w=0.036):
    """One feathery palm leaf, its rib along the picture's x axis from left to right."""
    p = Pic(n, seed, col[0])
    for q in np.linspace(0.05, 0.98, pairs):
        for s in (1, -1):
            k = l * (0.35 + 0.65 * math.sin(math.pi * min(0.10 + q * 0.80, 1)))
            a = s * (1.20 - 0.62 * q) + p.rng.normal(0, 0.05)
            t = 0.55 + 0.20 * s + p.rng.normal(0, 0.20)
            p.leaf(-0.97 + 1.90 * q, 0.0, a, k * (0.94 + 0.12 * p.rng.random()), w, col[0], col[1], np.clip(t, 0, 1), None, 'lance', -0.10 * s, 0.75)
    p.line((-1.0, 0), (0.95, 0), C(rib), 0.035)
    return p.done()


def crown(F, x, y, z, r, which, m=9, up=0.42, droop=0.55, w=0.42, tone=1.0, turn=None):
    """Palm crown of m arched fronds (each a strip of three pieces), brighter towards the sun."""
    rng = F.rng
    u0, v0, u1, v1 = F.box[which]
    t0 = rng.random() * 6.28 if turn is None else turn
    for k in range(m):
        a = t0 + 2 * math.pi * k / m + rng.normal(0, 0.12)
        d, s = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
        L = r * (0.90 + 0.2 * rng.random())
        rise = up * (0.8 + 0.4 * rng.random())
        V, UV, col = [], [], []
        for q in (0.0, 0.34, 0.68, 1.0):
            c = np.array([x, y, z]) + d * L * (q - 0.10 * q * q) + np.array([0, 0, L * (rise * q - (rise + droop) * q * q)])
            nn = np.array([0, 0, 1.0]) - d * (rise - 2 * (rise + droop) * q)
            nn /= np.linalg.norm(nn)
            lit = tone * (0.62 + 0.45 * max(0.0, float(nn @ sc.SUN)) + 0.10 * float(d @ sc.SUN)) * (0.80 + 0.20 * min(1.0, 2.2 * q))
            for e in (1, -1):
                V.append(c + s * e * w * L * 0.5 - np.array([0, 0, 0.05 * w * L]))
                UV.append((u0 + (u1 - u0) * q, v0 + (v1 - v0) * (0.5 - 0.5 * e)))
                col.append(np.clip([lit, lit, lit, 1.0], 0, 1))
        f = []
        for b in (0, 2, 4):
            f += [(b, b + 1, b + 3), (b, b + 3, b + 2)]
        F.ms.append(trees_v2._mesh(V, f, UV, np.array(col)))
    F.spots.append((x, y, z, r * 0.62, 0.95))


def turned(B, x, y, prof, key, seg=10, z=None, tone=1.0, top=None, stamp=True, sunk=True, planar=False):
    """Turned body (basket, sack, jar): prof = [(radius, height), ...] from the foot up; light runs smoothly round it."""
    z0, ph = B.z if z is None else z, 0.4
    P = ([(prof[0][0] * 0.96, prof[0][1] - 6.0)] if sunk else []) + list(prof)
    top_h = max(P[-1][1], 1e-3)
    for i in range(len(P) - 1):
        (r0, h0), (r1, h1) = P[i], P[i + 1]
        sl = (r0 - r1) / max(h1 - h0, 1e-3)
        for k in range(seg):
            a, b = 2 * math.pi * k / seg + ph, 2 * math.pi * (k + 1) / seg + ph
            pts = [(x + r0 * math.cos(a), y + r0 * math.sin(a), z0 + h0), (x + r0 * math.cos(b), y + r0 * math.sin(b), z0 + h0),
                   (x + r1 * math.cos(b), y + r1 * math.sin(b), z0 + h1), (x + r1 * math.cos(a), y + r1 * math.sin(a), z0 + h1)]
            v0, v1 = 1 - max(h0, 0) / top_h, 1 - max(h1, 0) / top_h
            uv = [(k / seg, v0), ((k + 1) / seg, v0), ((k + 1) / seg, v1), (k / seg, v1)]
            if planar:
                g = 0.49 / P[0][0]
                uv = [(0.5 + g * (q[0] - x), 0.5 - g * (q[1] - y)) for q in pts]
            n = (math.cos((a + b) / 2), math.sin((a + b) / 2), sl)
            mid = float(np.mean(patch.face_light(n, B.ambient)))
            la, lb = [float(np.mean(patch.face_light((math.cos(t), math.sin(t), sl), B.ambient))) / mid for t in (a, b)]
            foot = 0.80 if i <= 1 and sunk else 1.0
            m = 3 if r1 < 0.01 else 4
            B.poly(pts[:m], uv[:m], key, tone, light=n, ao=[la * foot, lb * foot, lb, la][:m])
    r1, h1 = P[-1]
    if r1 > 0.01:
        B.poly([(x + r1 * math.cos(2 * math.pi * k / seg + ph), y + r1 * math.sin(2 * math.pi * k / seg + ph), z0 + h1) for k in range(seg)],
               [(0.5 + 0.5 * math.cos(6.283 * k / seg), 0.5 - 0.5 * math.sin(6.283 * k / seg)) for k in range(seg)], top or key, tone)
    if stamp:
        R = max(q[0] for q in prof)
        B.T.B = np.where(np.hypot(B.T.X - x, B.T.Y - y) < R, np.maximum(B.T.B, P[-1][1] * 0.9 + z0 - B.z), B.T.B)


def heap(B, x, y, r, h, key, seg=9, z=None, tone=1.05):
    """Rounded heap (nuts, berries, ore)."""
    turned(B, x, y, [(r, 0.0), (r * 0.86, 0.42 * h), (r * 0.52, 0.80 * h), (0.0, h)], key, seg, z, tone, sunk=False, planar=True)


def weave(col='#b08a4c', h=48, w=96, rows=7, cols=22):
    """Basket work."""
    y, x = (np.mgrid[0:h, 0:w] + 0.5) / np.array([h, w]).reshape(2, 1, 1)
    r = np.floor(y * rows)
    a = np.sin(math.pi * (y * rows - r)) ** 0.6
    b = 0.5 + 0.5 * np.cos(2 * math.pi * (x * cols / 2 + 0.5 * np.mod(r, 2)))
    return np.concatenate([np.clip(tint(col, (0.55 + 0.40 * a) * (0.72 + 0.42 * b)), 0, 1), np.ones((h, w, 1))], -1)


def cloth(col='#cdb487', h=48, w=96, seed=1, folds=11):
    """Sackcloth with folds that run together at the neck."""
    y, x = (np.mgrid[0:h, 0:w] + 0.5) / np.array([h, w]).reshape(2, 1, 1)
    f = np.sin(2 * math.pi * (x * folds + 0.25 * np.sin(6 * x + seed))) * sstep(0.45, 0.08, y)
    c = tint(col, 0.97 + 0.14 * f + 0.12 * sc.fbm(x * 5, y * 3, 1.0, 3, seed))
    c = lerp(c, '#7a5c38', 0.8 * np.exp(-((y - 0.13) / 0.035) ** 2))                          # cord
    return np.concatenate([np.clip(c, 0, 1), np.ones((h, w, 1))], -1)


def balls(cols, base='#5a3a1c', n=64, m=46, r=0.15, seed=1):
    """Heap of round things from above (nuts, berries, fruit). Opaque."""
    p = Pic(n, seed, base)
    pts = sorted([(p.rng.uniform(-1, 1), p.rng.uniform(-1, 1)) for _ in range(m)], key=lambda e: p.rng.random())
    for k, (x, y) in enumerate(pts):
        p.ball(x, y, r * (0.85 + 0.3 * p.rng.random()), cols[k % len(cols)])
    o = p.done()
    o[..., 3] = 1
    return o


def roots(col=('#8a6236', '#f2dfae'), base='#5b3d20', n=96, m=16, seed=1):
    """Heap of forked roots from above. Opaque."""
    p = Pic(n, seed, base)
    for k in range(m):
        x, y, a = p.rng.uniform(-0.75, 0.75), p.rng.uniform(-0.75, 0.75), p.rng.random() * 6.28
        t = 0.55 + 0.45 * p.rng.random()
        for da, l in ((0.0, 0.42), (2.75, 0.55), (-2.75, 0.52), (2.2, 0.22), (-2.2, 0.22)):
            p.leaf(x, y, a + da, l, 0.10 if l > 0.3 else 0.05, col[0], col[1], t, None, 'lance', p.rng.normal(0, 0.2), 0.6)
    o = p.done()
    o[..., 3] = 1
    return o


def sticks(h=72, w=144, m=15, col=('#7a2f1a', '#cf7444'), base='#cdb67c', seed=1, across=True):
    """Bark quills or sticks side by side on a mat, seen from above. Opaque."""
    import cv2
    rng, S = np.random.default_rng(seed + 40), 4
    y, x = (np.mgrid[0:h * S, 0:w * S] + 0.5) / S
    img = np.clip(tint(base, 0.86 + 0.16 * np.sin(y * 1.9) + 0.05 * np.sin(x * 0.7)), 0, 1).astype(np.float32)
    for k in range(m):
        cx = (k + 0.5 + 0.22 * rng.normal()) * w / m
        a, b = h * (0.06 + 0.10 * rng.random()), h * (0.94 - 0.10 * rng.random())
        dx = rng.normal(0, 0.02 * w)
        t, r = 0.5 + 0.5 * rng.random(), 0.38 * w / m * (0.8 + 0.3 * rng.random())
        c = C(col[0]) + (C(col[1]) - C(col[0])) * t
        for off, k2, f in ((0.9, 1.0, 0.30), (0.0, 1.0, 0.75), (-0.22, 0.62, 1.10), (-0.42, 0.22, 1.45), (0.55, 0.16, 0.45)):
            p, q = [(int((u + off * r) * S * 8), int((v + (0.8 if off == 0.9 else 0)) * S * 8)) for u, v in ((cx - dx, a), (cx + dx, b))]
            col3 = [0.16, 0.10, 0.05] if off == 0.9 else [float(v) for v in np.clip(c * f, 0, 1)]
            cv2.line(img, p, q, col3, max(int(2 * r * k2 * S), 1), cv2.LINE_8, 3)
    img = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)
    return np.concatenate([np.clip(img, 0, 1), np.ones((h, w, 1))], -1)


SACK = [(3.4, 0.0), (4.1, 1.6), (3.9, 4.2), (2.7, 6.0), (3.1, 6.9)]
BASKET = [(3.3, 0.0), (4.3, 2.4), (4.7, 4.6)]


def logs(B, x, y, rot, m, L, r, side, end, tone=1.0, layers=2, z=None):
    """Stack of round billets, their ends to the viewer's side; keys of a bark and a cut-wood cell."""
    W, z = B.frame(x, y, rot), B.z if z is None else z
    for k in range(layers):
        for i in range(m - k):
            v = (i - (m - k - 1) / 2.0) * 2.05 * r
            zc = z + r * 0.95 + k * 1.72 * r
            ring = [(v + r * math.cos(2 * math.pi * j / 6 + 0.3), zc + r * math.sin(2 * math.pi * j / 6 + 0.3)) for j in range(6)]
            for j in range(6):
                (v0, z0), (v1, z1) = ring[j], ring[(j + 1) % 6]
                if max(z0, z1) <= zc - 0.4 * r and k == 0:
                    continue
                B.poly([W(L / 2, v0, z0), W(L / 2, v1, z1), W(-L / 2, v1, z1), W(-L / 2, v0, z0)], [(1, j / 6.0), (1, (j + 1) / 6.0), (0, (j + 1) / 6.0), (0, j / 6.0)], side, tone)
            for s in (1, -1):
                P = [W(s * L / 2, p, q) for p, q in ring][::s]
                B.poly(P, [(0.5 + 0.48 * math.cos(6.283 * j / 6), 0.5 + 0.48 * math.sin(6.283 * j / 6)) for j in range(6)], end, tone)
    B.stamp(x, y, rot, L, 2 * r * m, r * (1 + 1.7 * (layers - 1)) + r)


def cutwood(col='#d9b070', n=48, seed=1, heart='#b9803e'):
    """End of a log: growth rings, a darker heart, bark round it. RGBA."""
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / n * 2 - 1
    r = np.hypot(x, y) * (1 + 0.05 * np.sin(3 * np.arctan2(y, x) + seed))
    c = lerp(heart, col, sstep(0.15, 0.55, r))
    c = tint(c, 0.92 + 0.12 * np.sin(r * 26))
    c = lerp(c, '#5a4430', sstep(0.86, 0.92, r))
    return np.concatenate([np.clip(c, 0, 1), np.ones((n, n, 1))], -1)
