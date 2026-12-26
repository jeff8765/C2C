# -*- coding: utf-8 -*-
"""sculpt - high-detail landscape landmarks on light meshes.

Why: the first 46 natural wonders were modelled as smooth surfaces with soft gradients and read as plastic toys on the
game's gritty terrain. Here a landmark is sculpted as a dense height map (default 768 x 768 over the plot) with
fractal noise and real erosion; a light mesh is fitted to it; and the relief the mesh cannot carry - fine normals, cast
shadow, ambient occlusion - is baked into the texture.

The trick that makes it work: the game's sun is FIXED (art/terrain/lights/sunlight.nif) and these features never
rotate (bGenerateRotations 0), so the finished light can be painted into the texture. Every vertex normal points
straight up: the engine then multiplies the whole model by the same 0.30 + 0.95 x 0.70 = 0.965, whatever the shape,
and the texture holds albedo x light of the dense surface, 1.0 = open flat ground. (Up normals also stay evenly lit
should the game turn a model about its axis - only the painted shadows would turn with it.)

The foot: triangles that touch the faded zone go into a second, blended part that writes depth; it slopes on down
below the ground, so there is a soft contact whether the game's ground lies at the model's origin or 10 units lower.

Conventions: arrays are images, row 0 = NORTH edge, column 0 = WEST edge, so an array is directly the texture under
the planar mapping u = east, v = south. World units as in README.md (plot 180, +Z up).

    L = Land(n=768, size=180, seed=5)          L.X, L.Y, L.R, L.A = coordinate grids
    L.H = ...                                  height map in world units, 0 = ground
    L.H, L.flow = erode(L.H, L.dx, 90000)      hydraulic erosion
    L.foot(L.outline(80), 20)                  soft ragged foot (sets L.alpha, pulls the rim below ground)
    L.D = ...                                  extra relief only the light sees (trees, boulders, cracks)
    parts, textures = L.finish(name, albedo)   fitted mesh + baked texture; main() previews and saves
"""
import math
import os
import sys

import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import Delaunay

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import meshkit as mk     # noqa: E402
import nifkit            # noqa: E402
import texkit as tk      # noqa: E402
from sculpt_nb import _frac2, _frac3, _worley, _drops, _thermal, _crest, _ao, _shadow, _fit_err, _touch      # noqa: E402

SUN = np.array([0.567, -0.434, 0.700]) / np.linalg.norm([0.567, -0.434, 0.700])
DIF = 0.95
OUT = os.path.join(HERE, 'out')
OUT2 = os.path.join(HERE, 'out_v2')
C, sstep = tk.C, tk.smoothstep


# ================================================================================================ noise (numba)
def _two(X, Y, scale):
    X, Y = np.broadcast_arrays(np.asarray(X, np.float64), np.asarray(Y, np.float64))
    return np.ascontiguousarray(X).ravel() * scale, np.ascontiguousarray(Y).ravel() * scale, X.shape


def fbm(X, Y, scale, octaves=5, seed=0, gain=0.5, lac=2.03):
    """Fractal noise, about -1..1."""
    x, y, s = _two(X, Y, scale)
    return _frac2(x, y, octaves, seed, gain, lac, 0).reshape(s)


def ridge(X, Y, scale, octaves=6, seed=0, gain=0.5, lac=2.03):
    """Ridged multifractal, about 0..1 (1 = crest)."""
    x, y, s = _two(X, Y, scale)
    return _frac2(x, y, octaves, seed, gain, lac, 1).reshape(s)


def billow(X, Y, scale, octaves=5, seed=0, gain=0.5, lac=2.03):
    x, y, s = _two(X, Y, scale)
    return _frac2(x, y, octaves, seed, gain, lac, 2).reshape(s)


def cells(X, Y, scale, seed=0, jitter=1.0):
    """Worley cells: distance to the nearest and second nearest point (in cell units) and a random id per cell."""
    x, y, s = _two(X, Y, scale)
    a, b, c = _worley(x, y, seed, jitter)
    return a.reshape(s), b.reshape(s), c.reshape(s)


def warp(X, Y, amp, scale, seed=0, octaves=3):
    return X + amp * fbm(X, Y, scale, octaves, seed), Y + amp * fbm(X, Y, scale, octaves, seed + 977)


def fbm3(P, scale, octaves=5, seed=0, gain=0.5, lac=2.03, mode=0):
    """3D fractal noise at points (...,3); mode 0 plain, 1 ridged, 2 billow; scale a number or per axis."""
    P = np.asarray(P, np.float64)
    q = np.ascontiguousarray(P.reshape(-1, 3) * np.asarray(scale, np.float64))
    return _frac3(q, octaves, seed, gain, lac, mode).reshape(P.shape[:-1])


# ================================================================================================ erosion
def erode(H, dx, drops=90000, seed=1, inertia=0.08, capacity=3.0, minslope=0.01, ero=0.35, dep=0.3, evap=0.02, life=60, hard=None, wet=None):
    """Hydraulic erosion by rolling drops. Returns (H, flow): flow = water that crossed each cell, 0..1 (log scale).
    drops is meant for n = 768 and scales with the grid; hard 0..1 = how easily the rock is cut; wet 0..1 = rain."""
    h = np.ascontiguousarray(np.asarray(H, np.float64) / dx).copy()
    fl = np.zeros_like(h)
    hd = np.ones_like(h) if hard is None else np.ascontiguousarray(np.broadcast_to(np.asarray(hard, np.float64), h.shape)).copy()
    wt = np.ones_like(h) if wet is None else np.ascontiguousarray(np.broadcast_to(np.asarray(wet, np.float64), h.shape)).copy()
    k = h.shape[0] / 768.0
    _drops(h, int(drops * k * k), int(seed), inertia, capacity, minslope, ero, dep, evap, max(int(life * k), 20), hd, fl, wt)
    f = np.log1p(ndi.gaussian_filter(fl, 0.7))
    return h * dx, np.clip(f / max(np.percentile(f, 99.7), 1e-6), 0, 1)


def thermal(H, dx, angle=38.0, iters=30, k=0.4):
    """Loose rock slides until no slope is steeper than `angle` degrees (a number or a map): scree and dunes."""
    t = np.tan(np.radians(np.broadcast_to(np.asarray(angle, np.float64), H.shape))) * dx
    return _thermal(np.ascontiguousarray(H).copy(), np.ascontiguousarray(t).copy(), k, int(iters))


def crest(X, Y, pts, heights, left, right, curve=0.0):
    """Ridge with a sharp crest along the polyline pts [(x, y)], crest heights at each point, falling away with slope
    `left` / `right` (rise over run, seen along the line); curve > 0 flattens the foot: dunes, aretes, crater rims.
    A shorter list of heights is spread evenly along the line."""
    P = np.asarray(pts, np.float64)
    heights = np.atleast_1d(np.asarray(heights, np.float64))
    if 1 < len(heights) != len(P):
        heights = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(heights)), heights)
    return _crest(np.ascontiguousarray(X).astype(np.float64), np.ascontiguousarray(Y).astype(np.float64), P,
                  np.broadcast_to(np.asarray(heights, np.float64), (len(P),)).copy(), float(left), float(right), float(curve))


def smax(a, b, k):
    """Smooth maximum: blends over a height difference of k."""
    return np.maximum(a, b) + np.maximum(k - np.abs(a - b), 0) ** 2 / (4 * k)


def smin(a, b, k):
    return -smax(-a, -b, k)


def smooth_line(pts, n=60):
    return mk.spline(pts, n)


# ================================================================================================ light
def normals(H, dx, sigma=0.0):
    h = ndi.gaussian_filter(H, sigma / dx) if sigma else H
    gy, gx = np.gradient(h, dx)
    n = np.stack([-gx, gy, np.ones_like(h)], -1)              # rows run south, so dz/dy = -gy
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


def ao(H, dx, radius=26.0, dirs=16, steps=10):
    return _ao(np.ascontiguousarray(H).astype(np.float64), dx, radius, dirs, steps)


def low_sun(elevation):
    """The game's sun, same compass direction, at another height above the horizon (degrees; the game's own is 44)."""
    q, e = math.hypot(SUN[0], SUN[1]), math.radians(elevation)
    return np.array([SUN[0] / q * math.cos(e), SUN[1] / q * math.cos(e), math.sin(e)])


def shadow(H, dx, soft=0.10, length=170.0, sun=SUN):
    return _shadow(np.ascontiguousarray(H).astype(np.float64), dx, sun[0], sun[1], sun[2], soft, length)


def shoulder(img, knee=0.86):
    """Roll highlights off softly instead of clipping them to flat white."""
    o = np.clip(img - knee, 0, None)
    return np.where(img > knee, knee + (1 - knee) * np.tanh(o / (1 - knee) * 0.75), img)


# ================================================================================================ mesh fitting
def fit(H, mask, nvert, weight=None, coarse=13):
    """Points (col, row) and triangles of a mesh with about nvert vertices that follows H inside mask: start from a
    coarse grid plus the mask's outline, then keep adding the worst-fitting pixel of the worst triangles."""
    n = H.shape[0]
    W = np.ones_like(H) if weight is None else np.ascontiguousarray(weight).astype(np.float64)
    H = np.ascontiguousarray(H).astype(np.float64)
    used = np.zeros(H.shape, np.uint8)
    g = np.linspace(0, n - 1, coarse).round().astype(int)
    pts = [(j, i) for i in g for j in g if mask[i, j]]
    rim = mask & ~ndi.binary_erosion(mask)
    ry, rx = np.nonzero(rim)
    c = np.array([rx.mean(), ry.mean()])
    order = np.argsort(np.arctan2(ry - c[1], rx - c[0]))
    pts += [(rx[k], ry[k]) for k in order[::max(1, len(order) // 72)]]
    P = np.unique(np.array(pts, np.int64), axis=0)
    used[P[:, 1], P[:, 0]] = 1
    while True:
        T = Delaunay(P.astype(np.float64)).simplices.astype(np.int64)
        cx, cy = P[T, 0].mean(1), P[T, 1].mean(1)
        T = T[mask[np.clip(cy.round().astype(int), 0, n - 1), np.clip(cx.round().astype(int), 0, n - 1)]]
        if len(P) >= nvert:
            break
        px, py = P[:, 0].astype(np.float64), P[:, 1].astype(np.float64)
        e, ei, ej = _fit_err(px, py, H[P[:, 1], P[:, 0]], T, H, W, used)
        k = min(nvert - len(P), max(60, len(P) // 3))
        pick = np.argsort(-e)[:k]
        pick = pick[e[pick] > 1e-3]
        if not len(pick):
            break
        new = np.unique(np.stack([ej[pick], ei[pick]], 1), axis=0)
        new = new[(used[new[:, 1], new[:, 0]] == 0) & mask[new[:, 1], new[:, 0]]]
        if not len(new):
            break
        used[new[:, 1], new[:, 0]] = 1
        P = np.vstack([P, new])
    # counter-clockwise seen from above (rows run south, so the sign flips)
    a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
    s = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    T = np.where((s > 0)[:, None], T[:, ::-1], T)
    return P, T[np.abs(s) > 0]


# ================================================================================================ colour helpers
def lerp(a, b, t):
    """Blend images: a, b colour or HxWx3, t HxW."""
    a = C(a) if isinstance(a, (str, tuple)) else np.asarray(a, np.float64)
    b = C(b) if isinstance(b, (str, tuple)) else np.asarray(b, np.float64)
    t = np.clip(t, 0, 1)[..., None]
    return a * (1 - t) + b * t


def ramp(t, stops):
    return tk.ramp(np.asarray(t, np.float64), stops)


def tint(col, k):
    """Colour (name or array) times a brightness map."""
    return (C(col) if isinstance(col, (str, tuple)) else np.asarray(col, np.float64)) * np.asarray(k)[..., None]


# ================================================================================================ the landmark
class Land(object):
    def __init__(self, n=768, size=180.0, seed=1):
        self.n, self.size, self.dx, self.seed = n, float(size), float(size) / n, seed
        c = (np.arange(n) + 0.5) * self.dx - size / 2
        self.X, self.Y = np.meshgrid(c, -c)
        self.R, self.A = np.hypot(self.X, self.Y), np.arctan2(self.Y, self.X)
        self.H, self.D = np.zeros((n, n)), np.zeros((n, n))
        self.alpha = np.ones((n, n))
        self.flow = np.zeros((n, n))

    def blur(self, a, units):
        return ndi.gaussian_filter(a, units / self.dx)

    # ---- outline and foot
    def outline(self, r, wobble=0.14, lobes=1 / 40.0, seed=0):
        """Distance inside (+) or outside (-) a ragged round outline of mean radius r, in units."""
        q = 1 + wobble * fbm(self.X, self.Y, lobes, 4, self.seed + 71 + seed)
        return r * q - self.R

    def fade(self, inside, width=16.0, grit=0.55, seed=0):
        """Alpha of a soft foot from a distance-inside map: broken up by noise so it dissolves instead of blurring."""
        t = inside / width
        t = t + grit * fbm(self.X, self.Y, 1 / 7.0, 4, self.seed + 5 + seed) * sstep(-0.6, 0.2, t) * sstep(1.6, 0.8, t)
        return sstep(0.0, 1.0, t)

    def foot(self, inside, width=18.0, top=4.0, low=-12.0, rise=0.9, grit=0.55, seed=0, round_=5.0, curve=0.055):
        """The ground contact. inside = distance inside the outline (units, may be negative). Over `width` units the
        height is capped from `top` above ground at full opacity down to `low` where the alpha ends; further in the cap
        climbs with slope `rise`, soon steeper by `curve` (large = a cliff at the edge), and meets the landmark over `round_` units of height."""
        self.alpha = self.fade(inside, width, grit, seed)
        t = np.clip(inside / width, -0.6, 1.0)
        cap = top + (top - low) * (t - 1.0)
        d = np.maximum(inside - width, 0)
        cap = cap + d * rise + curve * d * d
        self.H = smin(self.H, cap, round_) if round_ else np.minimum(self.H, cap)
        return self.alpha

    # ---- relief helpers
    def cavity(self, units):
        """> 0 on crests, < 0 in hollows, in units of height, at the given scale."""
        h = self.H + self.D
        return h - self.blur(h, units)

    def pts(self, sigma=0.6):
        """(P, N) of the dense surface for photo grain and 3D noise."""
        return np.stack([self.X, self.Y, self.H], -1), normals(self.H + self.D, self.dx, sigma)

    def photo(self, name, size=60.0, seed=0, chroma=False, sharp=4.0):
        """Photographic grain (photos.py): about -1..1, mean 0."""
        import photos
        P, N = self.pts()
        return photos.sample(name, P, N, size, seed + self.seed, chroma, sharp)

    def noise(self, period, octaves=5, seed=0, gain=0.5):
        return fbm(self.X, self.Y, 1.0 / period, octaves, self.seed * 13 + seed, gain)

    def ridges(self, period, octaves=6, seed=0):
        return ridge(self.X, self.Y, 1.0 / period, octaves, self.seed * 13 + seed)

    def bumps(self, mask, spacing, radius, height, seed=0, jitter=0.95, shape='cone', vary=0.45):
        """Scatter small bodies (trees, boulders) as relief for the light bake. Returns (relief, cover, id):
        cover 0..1 = inside a body, id = random number per body. mask 0..1 thins them out."""
        f1, _, idd = cells(self.X, self.Y, 1.0 / spacing, self.seed + 400 + seed, jitter)
        r = f1 * spacing
        rad = radius * (1 - vary + 2 * vary * ((idd * 7.13) % 1.0))
        on = ((idd * 3.77) % 1.0) < mask
        t = np.clip(1 - r / np.maximum(rad, 1e-3), 0, 1)
        h = t ** 0.8 if shape == 'cone' else np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1))
        return np.where(on, h * height * (rad / radius), 0.0), np.where(on, sstep(0.0, 0.25, t), 0.0), idd

    def snow(self, line, soft=14.0, slope=(0.52, 0.72), noise=16.0, seed=0, hollow=0.5):
        """0..1 snow cover: above `line` (units), on surfaces flatter than slope (N.z: none .. full), gathered in
        hollows and broken up by noise."""
        N = normals(self.H, self.dx, 0.8)
        z = self.H + noise * fbm(self.X, self.Y, 1 / 22.0, 5, self.seed + 90 + seed)
        cv = np.clip(-self.cavity(2.2) / 0.8, -1, 1)
        b = N[..., 2] + hollow * 0.22 * cv + 0.10 * fbm(self.X, self.Y, 1 / 3.5, 4, self.seed + 91 + seed)
        return sstep(line - soft, line + soft, z) * sstep(slope[0], slope[1], b)

    def arcs(self, cx, cy, period, length, width=0.07, seed=0, patch=26.0, cover=0.15):
        """Short lens-shaped cracks that run round (cx, cy), side by side: crevasses, pressure ridges. 0..1.
        period = distance between neighbours, length = of one crack, width = of its middle as a share of the period."""
        x, y = self.X - cx, self.Y - cy
        r = np.hypot(x, y) + 1.2 * self.noise(18, 3, 501 + seed)
        a = np.arctan2(y, x)
        R0 = max(np.median(r), 1.0)
        q = r / period + 0.5 * self.noise(5 * period, 3, 504 + seed)
        k = np.floor(q)
        e = fbm(np.cos(a) * R0 / length + k * 7.31, np.sin(a) * R0 / length + k * 3.17, 1.0, 2, self.seed * 13 + 502 + seed)
        w = width * sstep(0.02, 0.45, e) * sstep(cover - 0.25, cover + 0.15, self.noise(patch, 3, 503 + seed))
        return sstep(w, w * 0.25, np.abs(q - k - 0.5)) * sstep(0.0, 0.25 * width, w)

    def trees(self, mask, spacing=2.6, radius=1.7, height=3.4, seed=0, dark='#24361c', light='#4c6530'):
        """Forest seen from above: adds crowns to self.D and returns (colour, cover) to lay over the ground."""
        h, c, idd = self.bumps(mask, spacing, radius, height, 60 + seed, 1.0, 'dome', 0.35)
        h2, c2, id2 = self.bumps(mask, spacing * 0.8, radius * 0.8, height * 0.8, 61 + seed, 1.0, 'dome', 0.35)
        c, idd, h = np.maximum(c, c2), np.where(h2 > h, id2, idd), np.maximum(h, h2)
        self.D = self.D + h
        k = np.clip(0.55 * idd + 0.45 * h / max(height, 1e-6) + 0.2 * self.noise(24, 3, 504 + seed), 0, 1)
        return lerp(dark, light, k), c

    # ---- light and output
    def light(self, HD, ao_radius=26.0, ao_strength=0.9, shadow_strength=0.9, sun_soft=0.10, ambient=0.36,
              sky=(0.84, 0.97, 1.16), sun=(1.05, 1.0, 0.90), bounce=0.05, elevation=None):
        """RGB light of the dense surface, 1.0 on open flat ground. elevation = height of the sun in degrees (44 = the
        game's); a lower one gives dunes and craters their long shadows."""
        dx = self.dx
        SUN = low_sun(elevation) if elevation else globals()['SUN']
        N = normals(HD, dx)
        A = 1 - ao_strength * (1 - ao(HD, dx, ao_radius) * (0.4 + 0.6 * ao(HD, dx, ao_radius / 6.0, 12, 6)))
        S = 1 - shadow_strength * (1 - shadow(HD, dx, sun_soft, sun=SUN))
        nl = np.clip(N @ SUN, 0, None)
        self.N, self.ao_map, self.sun_map = N, A, S
        warm = np.array([1.1, 1.0, 0.85])
        L = (ambient * A * (0.55 + 0.45 * N[..., 2]))[..., None] * np.asarray(sky)
        L = L + (DIF * nl * S * (0.45 + 0.55 * A))[..., None] * np.asarray(sun)
        L = L + (bounce * np.clip(0.3 - N[..., 0], 0, 1) * A)[..., None] * warm
        flat = ambient * np.asarray(sky) + DIF * SUN[2] * np.asarray(sun) + bounce * 0.3 * warm
        return L / flat.mean()

    def finish(self, name, albedo, nvert=2300, tex=512, emissive=None, vweight=None, uvwarp=0.0, sharpen=0.35,
               fit_sigma=0.8, flat_rim=0.8, **light):
        """Fit the mesh, bake the light, split the soft rim off. Returns (parts, textures).
        albedo HxWx3 (0..1); self.D = relief that only the light sees, not the mesh; emissive HxWx3 is added unlit
        (lava); uvwarp 0..1 gives steep rows and columns more texels; **light = arguments of light()."""
        dx, H = self.dx, self.H
        for what, a in (('heights L.H', H), ('light relief L.D', np.asarray(self.D)), ('colours', np.asarray(albedo))):
            if not np.isfinite(a).all():
                raise ValueError('%s: %s hold %d undefined numbers (nan/inf) - a fractional power or root of a negative number?' % (name, what, int((~np.isfinite(a)).sum())))
        mask = self.alpha > 0.004
        lab, k = ndi.label(mask)
        if k > 1:                                           # crumbs of the ragged fade would need their own outline
            sz = ndi.sum(mask, lab, range(1, k + 1))
            mask = np.isin(lab, 1 + np.nonzero(sz > 0.004 * mask.sum())[0])
        mask = ndi.binary_dilation(mask, iterations=2)
        Hf = ndi.gaussian_filter(H, fit_sigma / dx) if fit_sigma else H
        Hf = np.where(H > Hf + 2.5, H, Hf)                   # keep thin spires at full height
        w = np.clip(normals(H, dx, 1.0)[..., 2], 0.15, 1) ** 0.8 * (0.25 + 0.75 * np.clip(self.alpha, 0, 1))
        if vweight is not None:
            w = w * vweight
        P, T = fit(Hf, mask, nvert, w)
        px, py = P[:, 0].astype(np.float64), P[:, 1].astype(np.float64)
        lit = self.light(H + self.D, **light)
        w = (flat_rim * (1 - np.clip(self.alpha, 0, 1)) ** 0.7)[..., None]
        img = np.clip(albedo, 0, 1) * (lit * (1 - w) + w)
        if emissive is not None:
            img = img + emissive
        if sharpen:
            img = img + sharpen * (img - ndi.gaussian_filter(img, (1.2, 1.2, 0)))
        img = shoulder(np.clip(img, 0, None))
        self.baked = img
        # texture space: planar, optionally stretched towards steep rows and columns
        c = np.arange(self.n)
        fu = fv = (c + 0.5) / self.n
        if uvwarp:
            gy, gx = np.gradient(ndi.gaussian_filter(H, 1.0 / dx), dx)
            st = np.sqrt(1 + gx * gx + gy * gy)
            fu, fv = _equalise(np.percentile(st, 85, axis=0), uvwarp), _equalise(np.percentile(st, 85, axis=1), uvwarp)
        out = _resample(np.concatenate([img, self.alpha[..., None]], -1), tex, fu, fv)
        V = np.stack([-self.size / 2 + (px + 0.5) * dx, self.size / 2 - (py + 0.5) * dx, Hf[P[:, 1], P[:, 0]]], 1)
        uv = np.stack([np.interp(px, c, fu), np.interp(py, c, fv)], 1)
        rim = _touch(px, py, T, ndi.binary_dilation(self.alpha < 0.995, iterations=2))
        parts, fn = [], name + '.dds'
        for tag, sel, kind in (('core', ~rim, 'opaque'), ('rim', rim, 'blend_zw')):
            if sel.any():
                parts.append(nifkit.Part(tag, _sub(V, T[sel], uv), fn, kind=kind))
        self.mesh = (V, T, uv)
        return parts, {fn: (out, 'dxt5' if rim.any() else 'dxt1')}


def _sub(V, T, uv):
    idx, inv = np.unique(T.ravel(), return_inverse=True)
    return mk.Mesh(V[idx], inv.reshape(-1, 3), uv[idx], np.tile([0.0, 0.0, 1.0], (len(idx), 1)))


def _equalise(steep, k):
    d = 1 + k * (ndi.gaussian_filter1d(steep, len(steep) / 40.0) - 1)
    c = np.cumsum(d)
    return (c - d / 2) / c[-1]


def _resample(img, tex, fu, fv):
    import cv2
    n, ss = img.shape[0], 2
    q = (np.arange(tex * ss) + 0.5) / (tex * ss)
    mx = np.interp(q, fu, np.arange(n)).astype(np.float32)
    my = np.interp(q, fv, np.arange(n)).astype(np.float32)
    big = cv2.remap(img.astype(np.float32), np.tile(mx, (tex * ss, 1)), np.tile(my[:, None], (1, tex * ss)),
                    cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return resize(big, tex)


def resize(img, n):
    """Area-average down / smooth up to n x n (channels last)."""
    import cv2
    a = np.asarray(img, np.float32)
    if a.shape[0] == n:
        return np.clip(a, 0, 1)
    return np.clip(cv2.resize(a, (n, n), interpolation=cv2.INTER_AREA if a.shape[0] > n else cv2.INTER_CUBIC), 0, 1)


def save(name, parts, textures, root=OUT2, meta=None):
    """Write textures and model into <root>/<name>/ and verify both by reading them back (nifkit.write, texkit.verify_dds)."""
    d = os.path.join(root, name)
    os.makedirs(d, exist_ok=True)
    rep = []
    for fn, (img, fmt) in textures.items():
        r = tk.save(img, os.path.join(d, fn), fmt)
        if 'min_rgb' not in tk.verify_dds.__code__.co_varnames:           # a pool worker that still holds the older texkit
            import importlib
            importlib.reload(tk)
        v = tk.verify_dds(os.path.join(d, fn), min_rgb=26.0 if name.startswith('hz_impr') else 30.0)     # painted ground has fine flowers
        rep.append('%s %d %s %.0f dB' % (fn, r['w'], fmt, v['psnr_rgb']))
    q = nifkit.write(os.path.join(d, name + '.nif'), parts)
    if meta is not None:
        import json
        json.dump(meta, open(os.path.join(d, 'meta.json'), 'w'), indent=1)
    lo, hi = q['bounds']
    line = '%s: %d tris, %d verts, x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f | %s' % (
        name, q['tris'], q['verts'], lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], '; '.join(rep))
    with open(os.path.join(d, 'report.txt'), 'w') as f:
        f.write(line + '\n')
    print(line)
    return os.path.join(d, name + '.nif')


def main(name, terrains, build, zoom=1.0):
    """python scenes_v2/<name>.py [draft] [save] [nocmp] [pic=OUT.png] [t=terrain,terrain]
    draft = coarse and quick; save = write and verify out_v2/<name>/; a picture beside the present model is always made."""
    import time
    a = sys.argv[1:]
    o = dict(x.split('=', 1) for x in a if '=' in x)
    t0 = time.time()
    parts, tex = build(512 if 'draft' in a else 768)
    t1 = time.time()
    pic = o.get('pic', os.path.join(OUT2, '_pics', name + '.png'))
    if 'save' in a:
        save(name, parts, tex)
    import glview
    glview.quick(parts, tex, o['t'].split(',') if 't' in o else [terrains[0]], pic, zoom=zoom, label=name,
                 compare=None if 'nocmp' in a else os.path.join(OUT, name, name + '.nif'))
    print('%s: built in %.0f s, all %.0f s -> %s' % (name, t1 - t0, time.time() - t0, pic))
