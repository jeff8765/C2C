# -*- coding: utf-8 -*-
"""patch - tile improvements (v2): a soft painted ground that continues from tile to tile, small buildings, plants.

    T = Tile(NAME, seed)            512 x 512 dense tile, 186 units wide (the plot is 180): T.X east, T.Y north
    T.noise(period, oct, seed) -1..1   T.ridges(...) 0..1   T.cells(period, seed) -> f1, f2, id     all repeat every 180 units
    T.photo(name, size)             photographic grain (names in photos.py), size is rounded to a divisor of 180
    a = T.mask(depth, soft)         0..1 cover: ragged bays that fit the neighbour's bays; a block of tiles reads as one area
    T.H = relief in units (furrows, beds, banks, tussocks) - only the light sees it, the ground itself stays flat at z = 2.5
    B = Build(T)                    painted cells + houses, boxes, posts, cards; it stamps itself into the light
    F = trees_v2.Foliage(...)       trees; T.scatter(...) gives places that also keep their distance across the tile's edge
    return T.finish(col, a, F, B)   -> parts, textures (ground 512 or 256 with alpha, buildings 256, plants 256)

All light is baked: the sun stands in the south-east and never moves, improvements are never turned (checked in game
pictures: nine tiles, one orientation). Low triangle counts: a map shows a hundred of these at once - aim at 400 to 1,500.
Sea improvements: the water surface lies at z = -5.8 (see SCULPT_GUIDE.md).
"""
import math

import numpy as np

import extras as ex
import meshkit as mk
import nifkit
import patch_nb
import sculpt as sc
from sculpt import C, lerp, ramp, sstep, tint      # noqa: F401

UP = np.array([0.0, 0.0, 1.0])
PLOT = 180.0
SEA = -5.8


def face_light(n, ambient=0.50, sky=(0.90, 0.98, 1.10), sun=(1.05, 1.0, 0.90), full=0.86):
    """Colour factor of a flat face with normal n (flat ground = full, so that sunny roofs still have room above)."""
    n = np.asarray(n, float) / max(np.linalg.norm(n), 1e-9)
    L = ambient * (0.76 + 0.24 * n[2]) * np.asarray(sky) + sc.DIF * max(0.0, float(n @ sc.SUN)) * np.asarray(sun)
    flat = ambient * np.asarray(sky) + sc.DIF * sc.SUN[2] * np.asarray(sun)
    return np.clip(L / flat.mean() * full, 0, 1)


GROW = 10.0 / 9.0           # measured in game run v2impr1 (2026-12-22): neighbour plots repeat every 200.0 model units


class Tile(object):
    def __init__(self, name, seed=1, n=512, half=93.0):
        self.name, self.seed, self.n, self.half = name, seed, n, half
        self.L = sc.Land(n, 2 * half, seed)
        self.X, self.Y, self.dx, self.R = self.L.X, self.L.Y, self.L.dx, self.L.R
        self.u, self.v = np.ascontiguousarray((self.X + 90) / PLOT + 4), np.ascontiguousarray((self.Y + 90) / PLOT + 4)
        self.H, self.B = np.zeros(self.X.shape), np.zeros(self.X.shape)

    # -- patterns
    def noise(self, period, octaves=5, seed=0, gain=0.5):
        return patch_nb.fbm(self.u, self.v, max(1, int(round(PLOT / period))), octaves, self.seed * 13 + seed, gain, 0)

    def ridges(self, period, octaves=5, seed=0):
        return patch_nb.fbm(self.u, self.v, max(1, int(round(PLOT / period))), octaves, self.seed * 13 + seed, 0.5, 1)

    def cells(self, period, seed=0, jitter=1.0, stretch=1.0, bend=0.0):
        """Worley cells; stretch > 1: longer in x; bend = units of warping."""
        cx, cy = max(1, int(round(PLOT / (period * stretch)))), max(1, int(round(PLOT / period)))
        u, v = self.u, self.v
        if bend:
            u, v = u + bend / PLOT * self.noise(3 * period, 4, seed + 50), v + bend / PLOT * self.noise(3 * period, 4, seed + 51)
        return patch_nb.worley(np.ascontiguousarray(u), np.ascontiguousarray(v), cx, cy, self.seed * 17 + seed, jitter)

    def photo(self, name, size=45.0, seed=0):
        return self.L.photo(name, PLOT / max(1, round(PLOT / size)), seed)

    def edge(self, t, seed):
        """0..1 profile along an edge, the same on opposite edges."""
        u = np.ascontiguousarray((t + 90) / PLOT + 4)
        return np.clip(0.5 + 0.75 * patch_nb.fbm(u, np.zeros_like(u) + 0.37, 3, 3, self.seed * 29 + seed, 0.55, 0), 0, 1)

    def mask(self, depth=26.0, cut=5.0, soft=12.0, grit=5.0, seed=0):
        """Cover 0..1 of a patch that fills its tile: along the edges it meets the neighbour's patch in some places and
        leaves ragged bays in others."""
        g = grit * self.noise(9, 4, 70 + seed)
        dx, dy = 90 - np.abs(self.X), 90 - np.abs(self.Y)
        a = np.minimum(dx + depth * self.edge(self.Y, 1 + seed), dy + depth * self.edge(self.X, 2 + seed)) - cut + g
        return sstep(0, soft, a) * sstep(self.half, self.half - 2.5, np.maximum(np.abs(self.X), np.abs(self.Y)))

    def island(self, r=78.0, wobble=0.18, soft=14.0, grit=5.0, seed=0, p=2.6):
        """Cover of a single patch with a rounded ragged outline that ends inside its tile."""
        a = np.arctan2(self.Y, self.X)
        q = (np.abs(self.X) ** p + np.abs(self.Y) ** p) ** (1 / p)
        rr = r * (1 + wobble * sc.fbm(np.cos(a) * 1.7, np.sin(a) * 1.7, 1.0, 4, self.seed * 7 + seed))
        return sstep(0, soft, rr - q + grit * self.noise(9, 4, 71 + seed)) * sstep(self.half, self.half - 3, np.maximum(np.abs(self.X), np.abs(self.Y)))

    def at(self, field, x, y):
        i, j = int((self.half - y) / self.dx), int((x + self.half) / self.dx)
        return float(field[min(max(i, 0), self.n - 1), min(max(j, 0), self.n - 1)])

    def scatter(self, n, dist, seed=0, where=None, half=90.0, tries=60):
        """Up to n places with at least dist between them, also across the tile's edge; where = 0..1 field (chance)."""
        rng = np.random.default_rng(self.seed * 977 + seed)
        out = []
        for _ in range(n * tries):
            x, y = rng.uniform(-half, half, 2)
            if where is not None and rng.random() > self.at(where, x, y):
                continue
            if all(min(abs(x - a), PLOT - abs(x - a)) ** 2 + min(abs(y - b), PLOT - abs(y - b)) ** 2 > dist * dist for a, b in out):
                out.append((x, y))
                if len(out) >= n:
                    break
        return out

    @staticmethod
    def line(X, Y, pts, n=60):
        """(distance to a smooth line, position 0..1 along it)"""
        P = sc.smooth_line(pts, n)
        d, t = np.full(X.shape, 1e9), np.zeros(X.shape)
        for k in range(len(P) - 1):
            a, b = P[k], P[k + 1]
            ab = b - a
            s = np.clip(((X - a[0]) * ab[0] + (Y - a[1]) * ab[1]) / max(ab @ ab, 1e-9), 0, 1)
            q = np.hypot(X - a[0] - s * ab[0], Y - a[1] - s * ab[1])
            on = q < d
            d, t = np.where(on, q, d), np.where(on, (k + s) / (len(P) - 1), t)
        return d, t

    # -- output
    def shade(self, F, col, strength=0.5):
        """Tree shadows, those of the neighbour tile's trees too."""
        keep = F.spots
        F.spots = [(x + a, y + b) + tuple(r) for x, y, *r in keep for a in (-PLOT, 0, PLOT) for b in (-PLOT, 0, PLOT)
                   if abs(x + a) < 135 and abs(y + b) < 135]
        self.L.H = self.H
        out = F.shade(self.L, col, strength)
        F.spots = keep
        return out

    def finish(self, col, alpha, F=None, B=None, z=2.5, tex=512, tree_shade=0.5, cells=5, ambient=0.50, ao_strength=0.8, ao_radius=14.0, sharpen=0.4,
               emissive=None, **light):
        import cv2
        for what, a in (('T.H', self.H), ('colours', np.asarray(col)), ('cover', np.asarray(alpha))):
            if not np.isfinite(a).all():
                raise ValueError('%s: %s hold undefined numbers (nan/inf)' % (self.name, what))
        if F is not None and F.spots:
            col = self.shade(F, col, tree_shade)
        lit = self.L.light(self.H + self.B, ambient=ambient, ao_strength=ao_strength, ao_radius=ao_radius, **light)
        w = (0.7 * (1 - np.clip(alpha, 0, 1)) ** 0.7)[..., None]
        img = np.clip(col, 0, 1) * (lit * (1 - w) + w)
        if emissive is not None:
            img = img + emissive
        if sharpen:
            img = img + sharpen * (img - sc.ndi.gaussian_filter(img, (1.1, 1.1, 0)))
        img = sc.shoulder(np.clip(img, 0, None))
        self.baked = img
        out = np.concatenate([img, np.asarray(alpha)[..., None]], -1).astype(np.float32)
        if tex != self.n:
            out = cv2.resize(out, (tex, tex), interpolation=cv2.INTER_AREA if tex < self.n else cv2.INTER_LINEAR)
        out[[0, -1], :, 3] = 0
        out[:, [0, -1], 3] = 0
        g = np.linspace(-self.half, self.half, cells + 1)
        V = np.array([(x, y, z) for y in g for x in g])
        uv = np.stack([(V[:, 0] + self.half) / (2 * self.half), (self.half - V[:, 1]) / (2 * self.half)], 1)
        f, m = [], cells + 1
        for j in range(cells):
            for i in range(cells):
                y0, y1 = int((cells - 1 - j) * self.n / cells), int((cells - j) * self.n / cells)
                x0, x1 = int(i * self.n / cells), int((i + 1) * self.n / cells)
                if alpha[max(y0 - 2, 0):y1 + 2, max(x0 - 2, 0):x1 + 2].max() > 0.012:
                    a, b, c, d = j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i
                    f += [(a, b, c), (a, c, d)]
        used = np.unique(np.array(f))
        back = -np.ones(len(V), int)
        back[used] = np.arange(len(used))
        fn = self.name + '.dds'
        parts = [nifkit.Part('ground', mk.Mesh(V[used], back[np.array(f)], uv[used], np.tile(UP, (len(used), 1))), fn, kind='blend')]
        textures = {fn: (np.clip(out, 0, 1), 'dxt5')}
        if B is not None:
            B.finish(parts, textures)
        if F is not None and F.ms:
            F.finish(parts, textures)
        if self.name.startswith('hz_impr'):                  # the game shows improvements at 0.9 of their size: 200 units per plot
            for p in parts:
                p.v = p.v * GROW
        elif self.name.startswith('hz_bn'):                  # resources: drawn on 124 units, shown on 150 to be seen from afar
            for p in parts:
                p.v = p.v * 1.2
        return parts, textures


# ================================================================================================ painted surfaces
class Paint(object):
    """Small pictures (h x w x 4) for walls and roofs, painted 4 x finer than needed."""

    def __init__(self, seed=1):
        self.rng = np.random.default_rng(seed)
        self.k = 0

    def _base(self, col, h, w, grain=0.10, sx=20.0, sy=20.0):
        self.k += 1
        y, x = np.mgrid[0:h, 0:w].astype(np.float64)
        g = sc.fbm(x / w * sx, y / h * sy, 1.0, 4, 300 + self.k)
        return np.clip(C(col) * (1 + grain * g)[..., None], 0, 1)

    @staticmethod
    def _rgba(img):
        return np.concatenate([np.clip(img, 0, 1), np.ones(img.shape[:2] + (1,))], -1)

    def planks(self, col='#8a6a48', h=128, w=256, n=9, upright=False, grain=0.16):
        img = self._base(col, h, w, grain, 4 if not upright else 40, 40 if not upright else 4)
        y, x = np.mgrid[0:h, 0:w]
        t = (x / w if upright else y / h) * n
        i = np.floor(t).astype(int)
        tone = 0.86 + 0.28 * self.rng.random(n + 1)[np.clip(i, 0, n)]
        gap = np.minimum(t - i, 1 - (t - i))
        return self._rgba(img * tone[..., None] * (0.55 + 0.45 * sstep(0.02, 0.10, gap))[..., None])

    def logs(self, col='#7d5b3a', h=128, w=256, n=7):
        img = self._base(col, h, w, 0.18, 5, 50)
        t = np.mgrid[0:h, 0:w][0] / h * n
        r = 2 * (t - np.floor(t)) - 1
        return self._rgba(img * (0.45 + 0.75 * np.sqrt(np.clip(1 - r * r, 0, 1)) - 0.18 * r)[..., None])

    def stone(self, col='#9a9284', h=128, w=256, rows=8, mortar=0.6, vary=0.22):
        y, x = np.mgrid[0:h, 0:w].astype(np.float64)
        k = rows / float(h)
        f1, f2, idd = sc.cells(x * k * 0.72 + 0.10 * np.sin(y * k * 6), y * k, 1.0, 60 + self.k, 0.75)
        img = self._base(col, h, w, 0.14, 30, 30)
        return self._rgba(img * (1 - vary + 2 * vary * idd)[..., None] * (mortar + (1 - mortar) * sstep(0.02, 0.16, f2 - f1))[..., None])

    def plaster(self, col='#d9cfb8', h=128, w=256, timber=None, posts=5, foot='#8d857a'):
        img = self._base(col, h, w, 0.09, 14, 9)
        y, x = np.mgrid[0:h, 0:w]
        img = img * (1 - 0.16 * sstep(0.70, 1.0, y / h))[..., None]
        if timber:
            tb = self._base(timber, h, w, 0.15, 6, 40)
            t = x / w * posts
            m = (np.abs(t - np.round(t)) < 0.075) | (y / h < 0.07) | (np.abs(y / h - 0.52) < 0.035)
            d = np.abs((t - np.floor(t)) - (y / h * 1.9 - 0.95))
            m |= (d < 0.06) & (y / h > 0.52) & (np.floor(t).astype(int) % 2 == 0)
            img = np.where(m[..., None], tb, img)
        if foot:
            img = np.where((y / h > 0.90)[..., None], self._base(foot, h, w, 0.2, 40, 40), img)
        return self._rgba(img)

    def openings(self, img, windows=(), doors=(), glass='#2b3a46', frame='#e8e2d2', door='#5d3d26', lit=False):
        """windows / doors: (u centre, v top, width, height) in 0..1 of the wall."""
        h, w = img.shape[:2]
        y, x = (np.mgrid[0:h, 0:w] + 0.5) / np.array([h, w]).reshape(2, 1, 1)
        out = img.copy()

        def rect(u, v, a, b, grow=0.0):
            gx, gy = grow, grow * w / h
            return (np.abs(x - u) < a / 2 + gx) & (y > v - gy) & (y < v + b + gy)
        for u, v, a, b in windows:
            out[rect(u, v, a, b, 0.012), :3] = C(frame)
            m = rect(u, v, a, b)
            out[m, :3] = (C(glass) * (1.25 - 0.8 * ((y - v) / b))[..., None])[m] if not lit else C('#f3c668')
            out[m & ((np.abs(x - u) < 0.005) | (np.abs(y - v - b / 2) < 0.006 * w / h)), :3] = C(frame)
        for u, v, a, b in doors:
            out[rect(u, v, a, b, 0.012), :3] = C(frame) * 0.8
            m = rect(u, v, a, b)
            out[m, :3] = (C(door) * (0.9 + 0.2 * (np.floor(x * w / 7) % 2))[..., None])[m]
        return out

    def shingles(self, col='#7a4a34', h=128, w=256, rows=11, vary=0.24):
        """Roof tiles or slates, eaves at the bottom."""
        y, x = np.mgrid[0:h, 0:w]
        t = y / h * rows
        r = np.floor(t).astype(int)
        n = int(rows * w / h * 1.1)
        s = x / w * n + 0.5 * (r % 2)
        c = np.floor(s).astype(int)
        tone = self.rng.random((rows + 1, n + 2))[np.clip(r, 0, rows), np.clip(c, 0, n + 1)]
        img = self._base(col, h, w, 0.12, 20, 20)
        k = (1 - vary + 2 * vary * tone) * (0.72 + 0.34 * (t - r)) * (0.70 + 0.30 * sstep(0.0, 0.14, np.minimum(s - c, 1 - (s - c))))
        return self._rgba(img * k[..., None])

    def thatch(self, col='#b0914f', h=128, w=256):
        y, x = np.mgrid[0:h, 0:w].astype(np.float64)
        g = sc.fbm(x / w * 46, y / h * 5, 1.0, 4, 420 + self.k)
        img = self._base(col, h, w, 0.12, 9, 6)
        return self._rgba(img * (0.92 + 0.42 * g - 0.14 * (np.mod(y / h * 4, 1) > 0.88) - 0.2 * sstep(0.93, 1.0, y / h))[..., None])

    def metal(self, col='#9aa3a8', h=128, w=256, ribs=16):
        x = np.mgrid[0:h, 0:w][1] / w * ribs
        r = np.abs(x - np.floor(x) - 0.5) * 2
        return self._rgba(self._base(col, h, w, 0.07, 9, 14) * (0.90 + 0.22 * sstep(0.7, 0.95, r) - 0.25 * sstep(0.95, 1.0, r))[..., None])

    def sod(self, col='#66793a', h=128, w=256):
        y, x = np.mgrid[0:h, 0:w].astype(np.float64)
        g = sc.fbm(x / 7.0, y / 7.0, 1.0, 4, 440 + self.k)
        return self._rgba(self._base(col, h, w, 0.2, 8, 5) * (1 + 0.45 * g)[..., None])

    def blades(self, dark='#3f5a24', light='#9db04e', h=64, w=64, n=46, lean=0.30, heads=None, nheads=0, thick=1.3):
        """Card of grass, corn or reeds with alpha: roots at the bottom; heads = colour of ears or flowers."""
        import cv2
        q = 4
        img, al = np.zeros((h * q, w * q, 3), np.float32) + ((C(dark) + C(light)) / 2).astype(np.float32), np.zeros((h * q, w * q), np.float32)
        for k in range(n):
            t = self.rng.random()
            x0 = (0.12 + 0.76 * self.rng.random()) * w * q
            L = (0.50 + 0.45 * self.rng.random()) * h * q
            b = lean * (x0 / (w * q) - 0.5) * 2 + self.rng.normal(0, 0.16)
            c = C(dark) + (C(light) - C(dark)) * (0.15 + 0.85 * t)
            p = [(x0 + b * L * s * s, h * q - 1 - L * s) for s in np.linspace(0, 1, 7)]
            for a, e in zip(p[:-1], p[1:]):
                A, E = tuple(int(v) for v in a), tuple(int(v) for v in e)
                cv2.line(img, A, E, [float(v) for v in c], int(thick * q))
                cv2.line(al, A, E, 1.0, int(thick * q))
            if heads and k < nheads:
                hc = C(heads) * (0.8 + 0.35 * self.rng.random())
                e = tuple(int(v) for v in p[-1])
                cv2.circle(img, e, int(1.9 * q), [float(v) for v in hc], -1)
                cv2.circle(al, e, int(1.9 * q), 1.0, -1)
        a = cv2.resize(al, (w, h), interpolation=cv2.INTER_AREA)
        c = cv2.resize(img * al[..., None], (w, h), interpolation=cv2.INTER_AREA) / np.maximum(a, 1e-3)[..., None]
        c = np.where((a > 0.05)[..., None], c, (C(dark) + C(light)) / 2)
        a = np.clip(a * 1.7, 0, 1)
        a[0], a[:, [0, -1]] = 0, 0
        return np.concatenate([np.clip(c, 0, 1), a[..., None]], -1)

    def fence(self, col='#7a6248', h=32, w=128, posts=5, rails=2):
        y, x = (np.mgrid[0:h, 0:w] + 0.5) / np.array([h, w]).reshape(2, 1, 1)
        t = x * posts
        m = np.abs(t - np.floor(t) - 0.5) < 0.055 * posts * h / w * 1.6
        for r in range(rails):
            m |= np.abs(y - (0.28 + 0.36 * r)) < 0.075
        m &= y > 0.08
        return np.concatenate([self._base(col, h, w, 0.2, 20, 8), m[..., None].astype(float)], -1)


# ================================================================================================ small buildings
class Build(object):
    """Boxes, houses, posts and cards that share one 256 atlas. T = the tile whose light they stamp themselves into."""

    def __init__(self, T, n=256, z=2.5, base=-16.0, ambient=0.50):
        self.T, self.z, self.base, self.ambient = T, z, base, ambient
        self.at, self.box = ex.Atlas(n, pad=2), {}
        self.solid, self.cut = [], []
        self.has_alpha = False

    def cell(self, key, img, w, h):
        self.box[key] = self.at.add(np.asarray(img, np.float32), w, h, wrap=False)
        self.has_alpha |= bool(img[..., 3].min() < 0.99)

    def _uv(self, key, uv):
        a, b, c, d = self.box[key]
        uv = np.asarray(uv, float)
        return np.stack([a + uv[:, 0] * (c - a), b + uv[:, 1] * (d - b)], 1)

    def poly(self, pts, uv, key, tone=1.0, light=None, cut=False, ao=None):
        """Convex face, points counter-clockwise from outside. ao = factor per point."""
        P = np.asarray(pts, float)
        n = np.cross(P[1] - P[0], P[2] - P[0])
        c = face_light(n if light is None else light, self.ambient) * tone
        c = np.tile(np.append(np.clip(c, 0, 1), 1.0), (len(P), 1))
        if ao is not None:
            c[:, :3] *= np.asarray(ao, float)[:, None]
        f = [(0, k, k + 1) for k in range(1, len(P) - 1)]
        (self.cut if cut else self.solid).append(mk.Mesh(P, np.array(f), self._uv(key, uv), np.tile(UP, (len(P), 1)), c))

    @staticmethod
    def frame(x, y, rot):
        a = math.radians(rot)
        c, s = math.cos(a), math.sin(a)
        return lambda u, v, z: (x + u * c - v * s, y + u * s + v * c, z)

    def stamp(self, x, y, rot, w, d, height, ridge=None):
        """Body for the shadow bake: a box, or a gabled one (ridge along its width)."""
        a = math.radians(rot)
        X, Y = self.T.X - x, self.T.Y - y
        u, v = X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a)
        h = np.full(X.shape, float(height)) if ridge is None else ridge - (ridge - height) * np.abs(v) / (d / 2.0)
        self.T.B = np.where((np.abs(u) < w / 2.0) & (np.abs(v) < d / 2.0), np.maximum(self.T.B, h), self.T.B)

    def wall(self, W, p, q, z1, key, uv=(0, 0, 1, 1), tone=1.0):
        """Upright quad from p to q (local u, v; outside to the right of p -> q), foundation below the ground included."""
        z0, zb = self.z - 1.0, self.base
        a, b, c, d = uv
        lo, hi = 0.72, 1.0
        self.poly([W(*p, z0), W(*q, z0), W(*q, z1), W(*p, z1)], [(a, d), (c, d), (c, b), (a, b)], key, tone, ao=(lo, lo, hi, hi))
        if zb is not None:
            e = d - 0.03
            self.poly([W(*p, zb), W(*q, zb), W(*q, z0), W(*p, z0)], [(a, d), (c, d), (c, e), (a, e)], key, tone * 0.6)

    def house(self, x, y, rot, w, d, eave, ridge, wall='wall', end='end', roof='roof', over=1.2, tone=1.0, back=None):
        """Gabled house, ridge along its width w (east-west for rot = 0). Heights above the ground picture."""
        W, z = self.frame(x, y, rot), self.z
        E, G = z + eave, z + ridge
        a, b = w / 2.0, d / 2.0
        self.wall(W, (-a, -b), (a, -b), E, wall, tone=tone)
        self.wall(W, (a, b), (-a, b), E, back or wall, tone=tone)
        k = 1 - eave / float(ridge)
        for s in (1, -1):
            self.wall(W, (s * a, -s * b), (s * a, s * b), E, end, (0, k, 1, 1), tone)
            self.poly([W(s * a, -s * b, E), W(s * a, s * b, E), W(s * a, 0, G)], [(0, k), (1, k), (0.5, 0)], end, tone)
        m = (ridge - eave) / b
        o, lo = over, E - over * m
        self.poly([W(-a - o, -b - o, lo), W(a + o, -b - o, lo), W(a + o, 0, G + 0.15), W(-a - o, 0, G + 0.15)], [(0, 1), (1, 1), (1, 0), (0, 0)], roof, tone)
        self.poly([W(a + o, b + o, lo), W(-a - o, b + o, lo), W(-a - o, 0, G + 0.15), W(a + o, 0, G + 0.15)], [(0, 1), (1, 1), (1, 0), (0, 0)], roof, tone)
        self.stamp(x, y, rot, w + 2 * o, d + 2 * o, eave - over * m, ridge)

    def box3(self, x, y, rot, w, d, h, side='wall', top='roof', z=None, tone=1.0, stamp=True, base=True):
        W, z = self.frame(x, y, rot), self.z if z is None else z
        a, b = w / 2.0, d / 2.0
        c = [(-a, -b), (a, -b), (a, b), (-a, b)]
        for k in range(4):
            p, q = c[k], c[(k + 1) % 4]
            if base:
                self.wall(W, p, q, z + h, side, tone=tone)
            else:
                self.poly([W(*p, z), W(*q, z), W(*q, z + h), W(*p, z + h)], [(0, 1), (1, 1), (1, 0), (0, 0)], side, tone)
        self.poly([W(*p, z + h) for p in c], [(0, 1), (1, 1), (1, 0), (0, 0)], top, tone)
        if stamp:
            self.stamp(x, y, rot, w, d, z - self.z + h)

    def post(self, x, y, h, r, key, seg=4, z=None, top=None, r1=None, base=True, tone=1.0, stamp=True):
        """Upright round post, mast or tank with a flat or pointed top (r1 = radius at the top)."""
        z0, r1 = (self.base if base else (self.z if z is None else z)), r if r1 is None else r1
        zt = (self.z if z is None else z) + h
        for k in range(seg):
            a, b = 2 * math.pi * k / seg + 0.4, 2 * math.pi * (k + 1) / seg + 0.4
            n = (math.cos((a + b) / 2), math.sin((a + b) / 2), max(r - r1, 0.0) / max(h, 1e-3))
            u0, u1 = k / float(seg), (k + 1) / float(seg)
            self.poly([(x + r * math.cos(a), y + r * math.sin(a), z0), (x + r * math.cos(b), y + r * math.sin(b), z0),
                       (x + r1 * math.cos(b), y + r1 * math.sin(b), zt), (x + r1 * math.cos(a), y + r1 * math.sin(a), zt)][:4 if r1 > 0.01 else 3],
                      [(u0, 1), (u1, 1), (u1, 0), (u0, 0)][:4 if r1 > 0.01 else 3], key, tone, light=n)
        if r1 > 0.01:
            self.poly([(x + r1 * math.cos(2 * math.pi * k / seg + 0.4), y + r1 * math.sin(2 * math.pi * k / seg + 0.4), zt) for k in range(seg)],
                      [(0.5 + 0.5 * math.cos(6.283 * k / seg), 0.5 - 0.5 * math.sin(6.283 * k / seg)) for k in range(seg)], top or key, tone)
        if stamp and r > 0.7:
            self.T.B = np.where(np.hypot(self.T.X - x, self.T.Y - y) < r, np.maximum(self.T.B, h), self.T.B)

    def rock(self, x, y, r, h, key, seed=0, seg=7, tone=1.05, z=None):
        """Boulder: three jittered rings and a top, sunk into the ground."""
        rng = np.random.default_rng(seed + 900)
        z = self.z if z is None else z
        rings = []
        for q, k in ((-1.6, 1.0), (0.45 * h, 0.94), (0.86 * h, 0.58)):
            rings.append([(x + r * k * (0.82 + 0.36 * rng.random()) * math.cos(a), y + r * k * (0.82 + 0.36 * rng.random()) * math.sin(a), z + q + 0.12 * h * rng.normal())
                          for a in (np.arange(seg) + 0.4 * rng.random(seg)) * 2 * math.pi / seg])
        top = (x + 0.1 * r * rng.normal(), y + 0.1 * r * rng.normal(), z + h)
        for i in range(2):
            for j in range(seg):
                a, b, c, d = rings[i][j], rings[i][(j + 1) % seg], rings[i + 1][(j + 1) % seg], rings[i + 1][j]
                u0, u1, v0, v1 = j / seg, (j + 1) / seg, 1 - 0.4 * i, 0.6 - 0.35 * i
                self.poly([a, b, c], [(u0, v0), (u1, v0), (u1, v1)], key, tone)
                self.poly([a, c, d], [(u0, v0), (u1, v1), (u0, v1)], key, tone)
        for j in range(seg):
            self.poly([rings[2][j], rings[2][(j + 1) % seg], top], [(j / seg, 0.25), ((j + 1) / seg, 0.25), ((j + 0.5) / seg, 0)], key, tone)
        self.T.B = np.maximum(self.T.B, h * np.clip(1.25 - (np.hypot(self.T.X - x, self.T.Y - y) / r) ** 2, 0, 1))

    def card(self, p, q, z0, z1, key, uv=(0, 0, 1, 1), tone=1.0, ao=0.7):
        """Upright picture with alpha from p to q (plan), seen from both sides."""
        a, b, c, d = uv
        self.poly([(p[0], p[1], z0), (q[0], q[1], z0), (q[0], q[1], z1), (p[0], p[1], z1)], [(a, d), (c, d), (c, b), (a, b)], key, tone,
                  light=(0.35, -0.3, 0.75), cut=True, ao=(ao, ao, 1, 1))

    def cross(self, x, y, w, h, key, z=None, tone=1.0, turn=0.6):
        """A tuft of grass, a clump of reeds or flowers: two cards that face the camera (south, 50 degrees up) and lean back.
        Crossed upright cards show as little x-shapes from above."""
        z = self.z - 0.6 if z is None else z
        j = math.sin(turn * 7.3)
        for k, (a, s, off) in enumerate(((0.30 * j, 1.0, 0.0), (-0.45 * (1 if j >= 0 else -1), 0.72, -0.16 * w))):
            dx, dy = 0.5 * w * s * math.cos(a), 0.5 * w * s * math.sin(a)
            cx, cy, t = x + 0.10 * w * k * (1 if j >= 0 else -1), y + off, h * (1.0 if k == 0 else 0.78)
            lean = 0.42 * t
            u0, u1 = (0, 1) if (k == 0) == (j >= 0) else (1, 0)
            self.poly([(cx - dx, cy - dy, z), (cx + dx, cy + dy, z), (cx + dx, cy + dy + lean, z + t), (cx - dx, cy - dy + lean, z + t)],
                      [(u0, 1), (u1, 1), (u1, 0), (u0, 0)], key, tone, light=(0.35, -0.3, 0.75), cut=True, ao=(0.7, 0.7, 1, 1))

    def finish(self, parts, tex, name='buildings'):
        if not self.solid and not self.cut:
            return
        fn = self.T.name + '_b.dds'
        img = self.at.image()
        if self.solid:
            parts.append(nifkit.Part(name, mk.merge(self.solid), fn, kind='opaque'))
        if self.cut:
            parts.append(nifkit.Part(name + '_c', mk.merge(self.cut), fn, kind='cutout_nb', double_sided=True, threshold=110))
        tex[fn] = (img, 'dxt5') if self.has_alpha else (img[..., :3], 'dxt1')


def main(name, terrains, build):
    sc.main(name, terrains, build)
