# -*- coding: utf-8 -*-
"""k_space - helpers of the airless and icy landmarks (Tycho .. Triton): impact craters, crater fields, bright rays,
ice rafts, stripes that fork, and `seat`, which puts a relief on the plot without a bucket or a plate.

The idea of seat(): these places are holes and ripples in FLAT ground, but a model cannot dig into the game's terrain.
So the mesh stands on a low, wide swell, while the baked light sees only the true relief G (0 = the plain). The eye
believes the light: the crater looks sunk into the plain, although its floor lies a little above it."""
import math

import numpy as np
from scipy import ndimage as ndi

from sculpt import *      # noqa: F401,F403


def polar(L, a, r, k, per, octaves=4, seed=0, mode=0):
    """Noise that closes round a centre and is drawn out along the radius: k features around, per = length outwards."""
    q = np.stack([np.cos(a) * k / 6.28, np.sin(a) * k / 6.28, r / per], -1)
    return fbm3(q, 1.0, octaves, L.seed * 13 + seed, mode=mode)


def around(L, a, k, octaves=3, seed=0):
    """Wobble as a function of the angle only, -1..1."""
    return fbm(np.cos(a) * k / 6.28 + 3.1, np.sin(a) * k / 6.28 - 1.7, 1.0, octaves, L.seed * 13 + seed)


def seat(L, G, ins, width=30.0, hi=8.0, top=3.0, low=-11.0, rise=0.30, curve=0.010, k=0.8, grit=0.55, soft=5.0, seed=0, north=5.0):
    """ins = units inside the outline of the fade. The swell climbs from `low` at the outline over `top` (width units
    inside) to `hi`; k = share of the relief G that the mesh carries. The light sees G alone."""
    L.alpha = L.fade(ins, width, grit, seed)
    t = np.clip(ins / width, -0.6, 1.0)
    d = np.maximum(ins - width, 0)
    back = north * sstep(0.1, 0.9, np.sin(L.A)) * sstep(25, 60, L.R)        # the far side slopes less: the camera sees it edge-on
    M = top + (top - low - back) * (t - 1.0) + d * rise + curve * d * d
    L.M = smin(M, np.full(M.shape, float(hi)), soft)
    L.H = L.M + k * G * sstep(-0.1, 0.8, t)
    L.D = G - L.H
    return L.alpha


# ================================================================================================ craters
def _win(L, cx, cy, reach):
    n, h = L.n, L.size / 2
    j0, j1 = int((cx - reach + h) / L.dx), int((cx + reach + h) / L.dx) + 2
    i0, i1 = int((h - cy - reach) / L.dx), int((h - cy + reach) / L.dx) + 2
    return slice(max(i0, 0), max(min(i1, n), 0)), slice(max(j0, 0), max(min(j1, n), 0))


def crater(L, G, cx, cy, R, depth=0.40, rim=0.15, flat=0.0, wob=0.07, seed=0, ej=2.6, erase=1.0, peak=0.0, mark=None, inner=None, value=1.0):
    """Stamp one simple crater into G (in place): depth and rim height in radii, flat = share of the radius that is level
    floor, peak = height of a central peak in radii. mark / inner: maps that take the ejecta blanket / the bowl (0..1)."""
    w = _win(L, cx, cy, 3.4 * R)
    if w[0].stop - w[0].start < 2 or w[1].stop - w[1].start < 2:
        return G
    x, y = L.X[w] - cx, L.Y[w] - cy
    a = np.arctan2(y, x)
    c = np.hypot(x, y) / R * (1 + wob * fbm(np.cos(a) * 1.6 + cx * 0.37, np.sin(a) * 1.6 + cy * 0.37, 1.0, 3, 700 + seed))
    g = G[w]
    ring = (c > 0.9) & (c < 1.25)
    base = g[ring].mean() if ring.any() else g.mean()
    q = np.clip((c - flat) / (1 - flat), 0, 1)
    p = np.where(c < 1, -depth * R * (1 - q ** 2.2) + rim * R * q ** 6, rim * R * np.exp(-(np.maximum(c, 1) - 1) * ej))
    if peak:
        p = p + peak * R * np.clip(1 - c / 0.28, 0, 1) ** 1.2
    k = erase * sstep(1.22, 0.86, c)
    G[w] = g * (1 - k) + base * k + p * sstep(3.3, 2.2, c)
    if mark is not None:
        mark[w] = np.maximum(mark[w], value * np.exp(-(np.maximum(c - 0.85, 0) / 0.75) ** 2))
    if inner is not None:
        inner[w] = np.maximum(inner[w], value * sstep(1.05, 0.80, c))
    return G


def pocks(L, G, n, rmin, rmax, seed=0, power=1.9, chance=None, mark=None, inner=None, reach=90.0, **k):
    """n craters with the size law of real ones (many small, few big), the big ones first. chance(x, y) = 0..1."""
    rng = np.random.default_rng(L.seed * 1000 + seed)
    u = rng.random(n)
    R = rmin * (1 - u * (1 - (rmin / rmax) ** power)) ** (-1.0 / power)
    P = rng.random((n, 3))
    G = G.copy()
    out = []
    for i in np.argsort(-R):
        x, y = (P[i, 0] * 2 - 1) * reach, (P[i, 1] * 2 - 1) * reach
        if x * x + y * y > reach * reach or (chance is not None and P[i, 2] > chance(x, y)):
            continue
        crater(L, G, x, y, R[i], seed=i, mark=mark, inner=inner, value=0.55 + 0.45 * ((i * 0.618) % 1.0), **k)
        out.append((x, y, R[i]))
    return G, out


def ray(L, cx, cy, ang, start, length, w0=1.0, w1=2.4, off=0.0, seed=0, gaps=0.6, bend=0.0):
    """One bright streak 0..1 leaving (cx, cy) at `ang` degrees, `off` units beside the centre: feathered, clumpy, gapped."""
    q = math.radians(ang)
    x, y = L.X - cx, L.Y - cy
    u, v = x * math.cos(q) + y * math.sin(q), -x * math.sin(q) + y * math.cos(q) - off
    t = (u - start) / float(length)
    s = L.seed * 13 + 900 + seed * 7
    v = v - bend * np.clip(t, 0, 2) ** 2 + 0.9 * fbm(u, v * 0.0, 1 / 13.0, 3, s) + 0.55 * L.noise(4.5, 3, 950 + seed)
    w = w0 + (w1 - w0) * np.clip(t, 0, 1.2)
    core = np.exp(-(np.abs(v) / w) ** 1.6)
    clump = 1 - gaps + gaps * (0.55 + 1.5 * fbm(u, v * 1.6, 1 / 7.0, 4, s + 3))
    return np.clip(core * sstep(0.0, 0.10, t) * sstep(1.0, 0.30, t) * clump * 1.25, 0, 1)


# ================================================================================================ rafts
def voronoi(X, Y, P):
    """Exact straight-edged cells round the points P (k, 2): (index of the owner, distance to the nearest edge)."""
    P = np.asarray(P, np.float64)
    best, own = np.full(X.shape, 1e18), np.zeros(X.shape, int)
    for i, (px, py) in enumerate(P):
        d = (X - px) ** 2 + (Y - py) ** 2
        m = d < best
        best, own = np.where(m, d, best), np.where(m, i, own)
    edge = np.full(X.shape, 1e9)
    ox, oy = P[own, 0], P[own, 1]
    for i, (px, py) in enumerate(P):
        dx, dy = px - ox, py - oy
        ln = np.hypot(dx, dy)
        e = ((X - px) ** 2 + (Y - py) ** 2 - best) / np.maximum(2 * ln, 1e-9)
        edge = np.where(own == i, edge, np.minimum(edge, e))
    return own, edge


def sites(n, reach, min_dist, seed=0, tries=4000):
    """Points at least min_dist apart (a number or a function of x, y) inside a disc: seeds for voronoi()."""
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(tries):
        x, y = (rng.random(2) * 2 - 1) * reach
        if x * x + y * y > reach * reach:
            continue
        d = min_dist(x, y) if callable(min_dist) else min_dist
        if all((x - a) ** 2 + (y - b) ** 2 > d * d for a, b in out):
            out.append((x, y))
            if len(out) >= n:
                break
    return np.array(out)


def scallop(L, a, k, octaves=3, seed=0):
    """Bites round a rim: rounded bays with sharp points between them, about -0.5..1, k features around."""
    return billow(np.cos(a) * k / 6.28 + 1.3, np.sin(a) * k / 6.28 + 5.1, 1.0, octaves, L.seed * 13 + seed)


def ground(L, terrain, variant=0, soft=0.0):
    """The game's own ground (one tile covers one plot) as a colour map: what the outer zone of a landmark has to turn into."""
    import cv2
    import terrains
    t = terrains.get(terrain)['tiles']
    img = cv2.resize(np.asarray(t[variant % len(t)], np.float32), (L.n, L.n), interpolation=cv2.INTER_CUBIC).astype(np.float64)
    if soft:
        m = ndi.gaussian_filter(img, (soft / L.dx, soft / L.dx, 0))
        img = m + 0.5 * (img - m)
    return np.clip(img / 0.965, 0, 1)                       # 0.965 = what the engine makes of our normals


# ================================================================================================ small bodies in open space
# Asteroids, comets, little worlds as the game's camera sees them. All of it in the camera's own axes: x to the right on the
# screen, y up on the screen, z towards the camera. No seam, no pole in view: the middle of a body's picture is the point
# that looks at the camera, distance from the middle = angle, so the texture is sharpest where it is seen.
AX = np.array([[1.0, 0.0, 0.0], [0.0, math.sin(math.radians(50)), math.cos(math.radians(50))], [0.0, -math.cos(math.radians(50)), math.sin(math.radians(50))]])
COVER = math.radians(127.0)
SUNLIT, COOL = np.array([1.06, 1.0, 0.91]), np.array([0.80, 0.92, 1.12])


def to_world(p, at):
    return np.asarray(at, np.float64) + np.asarray(p, np.float64) @ AX


def sunlight(k=0.40):
    """The game's sun in the camera's axes, turned a little more to the side (k = 0: as it is, 35 degrees from the camera;
    0.4: 58 degrees): it still comes from the same side of the screen, but it models a small body much better."""
    s = AX @ SUN - np.array([0.0, 0.0, k])
    return s / np.linalg.norm(s)


def spin(rx=0.0, ry=0.0, rz=0.0):
    """Rotation about the screen's x, then y (up), then z (towards the camera), degrees. Columns = the body's axes."""
    a, b, c = (math.radians(q) for q in (rx, ry, rz))
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return Z @ Y @ X


def ellipsoid(a, b, c, power=2.0):
    """shape(directions in the body's own axes) -> radius; power < 2 = lemon and spinning top, > 2 = brick"""
    ax = np.array([a, b, c], np.float64)
    return lambda q: (np.abs(q / ax) ** power).sum(-1) ** (-1.0 / power)


def chipped(axes, planes=16, seed=0, soft=22.0, vary=0.30):
    """An angular boulder: an ellipsoid cut by `planes` flat faces; soft = sharpness of the edges."""
    rng = np.random.default_rng(seed)
    i = np.arange(planes) + 0.5
    ph, z = i * math.pi * (3 - math.sqrt(5)), 1 - 2 * i / planes
    n = np.stack([np.sqrt(1 - z * z) * np.cos(ph), np.sqrt(1 - z * z) * np.sin(ph), z], -1) + 0.42 * rng.normal(size=(planes, 3))
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    n = n @ np.linalg.qr(rng.normal(size=(3, 3)))[0]
    h = np.linalg.norm(n * np.asarray(axes, np.float64), axis=1) * (1 - vary * rng.random(planes))
    return lambda q: ((np.maximum(np.tensordot(q, n.T, 1), 0) / h) ** soft).sum(-1) ** (-1.0 / soft)


def lobes(parts, k=4.0, seed=0, planes=14, vary=0.28, soft=14.0):
    """A body of two or more lobes that grow into each other at the origin (it must lie inside every lobe): one shape, no
    seam. parts = [(centre, half axes)]; k = how soft the neck is; every lobe is cut by some flat faces."""
    rng = np.random.default_rng(seed)
    fs = []
    for c, ax in parts:
        c, ax = np.asarray(c, np.float64), np.asarray(ax, np.float64)
        i = np.arange(planes) + 0.5
        ph, z = i * math.pi * (3 - math.sqrt(5)), 1 - 2 * i / planes
        n = np.stack([np.sqrt(1 - z * z) * np.cos(ph), np.sqrt(1 - z * z) * np.sin(ph), z], -1) + 0.40 * rng.normal(size=(planes, 3))
        n /= np.linalg.norm(n, axis=1, keepdims=True)
        h = np.linalg.norm(n * ax, axis=1) * (1.04 - vary * rng.random(planes)) + n @ c
        assert ((c / ax) ** 2).sum() < 1, 'the origin must lie inside every lobe'
        fs.append((c, ax, n[h > 2.0], h[h > 2.0]))

    def shape(q):
        out = None
        for c, ax, n, h in fs:
            u, v = q / ax, c / ax
            A, B, K = (u * u).sum(-1), (u * v).sum(-1), (v * v).sum() - 1
            t = (B + np.sqrt(np.maximum(B * B - A * K, 0))) / A
            t = (t ** -soft + ((np.maximum(np.tensordot(q, n.T, 1), 0) / h) ** soft).sum(-1)) ** (-1.0 / soft)
            out = t if out is None else smax(out, t, k)
        return out
    return shape


def tube(half, knots, bend=0.0, power=2.4, flat=1.0):
    """A long body: half its length, [(t, half thickness)] for t = -1..1 along it, bend = how far the ends curve up (y)."""
    from scipy.interpolate import PchipInterpolator
    thick = PchipInterpolator(*zip(*knots))

    def shape(q):
        lo, hi = np.zeros(q.shape[:-1]), np.full(q.shape[:-1], 1.4 * half)
        for _ in range(24):
            r = 0.5 * (lo + hi)
            t = q[..., 0] * r / half
            c = thick(np.clip(t, -1, 1))
            f = np.abs(t) ** power + ((q[..., 1] * r - bend * (t * t - 0.2)) ** 2 + (q[..., 2] * r / flat) ** 2) / c ** 2
            lo, hi = np.where(f < 1, r, lo), np.where(f < 1, hi, r)
        return 0.5 * (lo + hi)
    return shape


class Stone(object):
    """S = Stone(shape, (x, y, z), spin(...), n)     centre in the camera's axes, relative to the model's middle
       S.r = S.r + ...                               relief in units; S.q = directions in the body's own axes, S.p() = points
       S.dent / S.rocks / S.cracks                   craters, boulders, polygon cracks
       light_stones([S, ...]); col = ...; S.shade(col)
       S.mesh(box, ...)                              box = its square in the texture"""

    def __init__(self, shape, centre=(0.0, 0.0, 0.0), turn=None, n=512):
        self.n, self.C = n, np.asarray(centre, np.float64)
        self.B = np.eye(3) if turn is None else np.asarray(turn, np.float64)
        t = (np.arange(n) + 0.5) / n * 2 - 1
        a, b = np.meshgrid(t, -t)
        rho = np.hypot(a, b)
        self.th = np.minimum(rho * COVER, math.pi)
        s = np.sin(self.th) / np.maximum(rho, 1e-9)
        self.d = np.stack([a * s, b * s, np.cos(self.th)], -1)
        self.q = self.d @ self.B
        self.r = shape(self.q)
        self.tone = np.zeros((n, n))
        self.seen = self.th < math.radians(124)

    def p(self):
        """points of the surface in the body's own axes (units)"""
        return self.q * self.r[..., None]

    def noise(self, period, octaves=5, seed=0, mode=0):
        """fractal noise on the surface, features about `period` units wide"""
        return fbm3(self.p(), 1.0 / period, octaves, seed, mode=mode)

    def blur(self, a, units):
        return ndi.gaussian_filter(a, units / max(float(np.median(self.r)), 1e-6) / COVER * self.n / 2)

    def pix(self, d):
        d = np.asarray(d, np.float64)
        h = math.hypot(d[0], d[1])
        rho = math.atan2(h, d[2]) / COVER / max(h, 1e-12)
        return (0.5 - rho * d[1] * 0.5) * self.n - 0.5, (rho * d[0] * 0.5 + 0.5) * self.n - 0.5

    def window(self, d, half):
        """slices round direction d that hold everything within `half` units of the surface point there"""
        i, j = self.pix(d)
        i0, j0 = int(np.clip(i, 0, self.n - 1)), int(np.clip(j, 0, self.n - 1))
        r0, th = self.r[i0, j0], float(self.th[i0, j0])
        w = int(half / max(r0, 1e-6) / COVER * self.n / 2 * max(1.0, th / max(math.sin(th), 0.25)) * 1.25) + 3
        return (slice(max(i0 - w, 0), min(i0 + w + 1, self.n)), slice(max(j0 - w, 0), min(j0 + w + 1, self.n))), r0

    def local(self, d, half):
        """window, coordinates x, y on the tangent plane and height z over it, for things that sit at direction d"""
        d = np.asarray(d, np.float64) / np.linalg.norm(d)
        w, r0 = self.window(d, half)
        v = self.d[w] * self.r[w][..., None] - d * r0
        e1 = np.cross([0.0, 1.0, 0.0] if abs(d[1]) < 0.9 else [1.0, 0.0, 0.0], d)
        e1 /= np.linalg.norm(e1)
        e2 = np.cross(d, e1)
        return w, v @ e1, v @ e2, v @ d

    def dent(self, d, radius, depth=0.30, rim=0.08, flat=0.0, wob=0.10, seed=0, mark=None, inner=None):
        """Crater at direction d (camera axes): depth and rim in radii. mark / inner take its apron / its bowl (0..1)."""
        w, x, y, z = self.local(d, 3.2 * radius)
        dist = np.sqrt(x * x + y * y + z * z)
        a = np.arctan2(y, x)
        c = dist / radius * (1 + wob * fbm(np.cos(a) * 1.6 + 0.37 * seed, np.sin(a) * 1.6, 1.0, 3, 700 + seed))
        k = np.clip((c - flat) / (1 - flat), 0, 1)
        self.r[w] += np.where(c < 1, -depth * radius * (1 - k ** 2.0) + rim * radius * k ** 6, rim * radius * np.exp(-(np.maximum(c, 1) - 1) * 3.4))
        if mark is not None:
            sp = 0.55 + 0.9 * fbm(np.cos(a) * 2.6 + seed, np.sin(a) * 2.6, 1.0, 3, 720 + seed)
            mark[w] = np.maximum(mark[w], sstep(3.0, 0.9, c + 1.3 * (0.6 - sp)))
        if inner is not None:
            inner[w] = np.maximum(inner[w], sstep(1.04, 0.75, c))
        return c

    def rocks(self, n, smin, smax, seed=0, power=2.0, high=(0.35, 0.80), steep=(1.2, 3.2), long=1.6, where=None, reach=122.0):
        """n loose boulders, many small and few big, flat-topped and angular; S.tone = one number -1..1 per boulder (0 = none)."""
        rng = np.random.default_rng(seed)
        u = rng.random(n)
        size = smin * (1 - u * (1 - (smin / smax) ** power)) ** (-1.0 / power)
        z = 1 - rng.random(n) * (1 - math.cos(math.radians(reach)))
        ph = rng.random(n) * 2 * math.pi
        D = np.stack([np.sqrt(1 - z * z) * np.cos(ph), np.sqrt(1 - z * z) * np.sin(ph), z], -1)
        for i in np.argsort(-size):
            s = size[i]
            i0, j0 = (int(np.clip(q, 0, self.n - 1)) for q in self.pix(D[i]))
            if where is not None and rng.random() > where[i0, j0]:
                continue
            w, x, y, _ = self.local(D[i], 1.5 * s)
            t = rng.random() * math.pi
            x, y = (x * math.cos(t) + y * math.sin(t)) / (1 + (long - 1) * rng.random()), -x * math.sin(t) + y * math.cos(t)
            h = s * rng.uniform(*high) + x * rng.uniform(-0.45, 0.45) + y * rng.uniform(-0.45, 0.45)
            k = int(rng.integers(5, 9))
            for a in 2 * math.pi * (np.arange(k) + 0.8 * rng.random(k)) / k:
                h = np.minimum(h, rng.uniform(*steep) * (s * rng.uniform(0.72, 1.05) - (x * math.cos(a) + y * math.sin(a))))
            h = np.maximum(h, 0)
            self.r[w] += h
            self.tone[w] = np.where(h > 0.12 * s, 2 * rng.random() - 1 + 1e-3, self.tone[w])

    def cracks(self, period, seed=0, warped=0.0):
        """Straight-edged polygons on the surface: (distance to the nearest crack in units, one number 0..1 per plate)."""
        from scipy.spatial import cKDTree
        p = self.p()
        if warped:
            p = p + warped * np.stack([fbm3(p, 1.0 / (2.5 * warped + period), 3, seed + k) for k in range(3)], -1)
        g = p / period
        lo, hi = np.floor(g.min((0, 1))) - 2, np.ceil(g.max((0, 1))) + 2
        q = np.stack(np.meshgrid(*[np.arange(a, b) for a, b in zip(lo, hi)], indexing='ij'), -1).reshape(-1, 3)
        q = q + 0.5 + 0.9 * (np.random.default_rng(seed).random(q.shape) - 0.5)
        f, i = cKDTree(q).query(g.reshape(-1, 3), k=2)
        e = (f[:, 1] ** 2 - f[:, 0] ** 2) / np.maximum(2 * np.linalg.norm(q[i[:, 1]] - q[i[:, 0]], axis=1), 1e-6)
        return (e * period).reshape(self.r.shape), np.mod(i[:, 0] * 0.6180339, 1.0).reshape(self.r.shape)

    def facets(self, period, seed=0, warped=0.0):
        """Broken rock: every cell gets its own little tilted plane, about -0.5..0.5, with sharp steps between them."""
        from scipy.spatial import cKDTree
        p = self.p()
        if warped:
            p = p + warped * np.stack([fbm3(p, 1.0 / period, 3, seed + k) for k in range(3)], -1)
        g = p / period
        lo, hi = np.floor(g.min((0, 1))) - 2, np.ceil(g.max((0, 1))) + 2
        q = np.stack(np.meshgrid(*[np.arange(a, b) for a, b in zip(lo, hi)], indexing='ij'), -1).reshape(-1, 3)
        rng = np.random.default_rng(seed)
        q = q + rng.random(q.shape)
        n = rng.normal(size=q.shape)
        n /= np.linalg.norm(n, axis=1, keepdims=True)
        i = cKDTree(q).query(g.reshape(-1, 3))[1]
        return (((g.reshape(-1, 3) - q[i]) * n[i]).sum(1) + 0.5 * (rng.random(len(q))[i] - 0.5)).reshape(self.r.shape)

    def place(self):
        P = self.d * self.r[..., None]
        a, b = np.gradient(P, axis=1), -np.gradient(P, axis=0)
        N = np.cross(a, b)
        N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-12)
        self.P, self.N = P + self.C, np.where((N * self.d).sum(-1, keepdims=True) < 0, -N, N)
        return self

    def cavity(self, units):
        """> 0 in hollows, < 0 on edges and crests (units of height)"""
        return self.blur(self.r, units) - self.r

    def shade(self, col, ambient=0.34, key=1.12, rim=0.42, open_=0.62, sunc=SUNLIT, skyc=COOL, floor=0.05):
        """Colour x light: sun, a cool fill that keeps the dark side readable, and a cool edge on the limb away from the sun."""
        ao = np.clip(self.ao, 0, 1)
        back = np.array([-self.S[0], 0.35 - self.S[1], -0.50])
        back /= np.linalg.norm(back)
        edge = np.clip(self.N @ back, 0, 1) ** 1.4 * sstep(-0.35, 0.25, self.N[..., 2])
        lit = (ambient * ((1 - open_) + open_ * ao))[..., None] * skyc + (key * self.lit * (0.35 + 0.65 * ao))[..., None] * sunc
        out = np.asarray(col) * lit + (rim * edge * (0.4 + 0.6 * ao))[..., None] * (0.55 * np.asarray(col) + floor * 2.2) * skyc
        return out

    def patch(self, img, k, sharpen=0.35):
        """the picture (n, n, 3) as a k x k square for the texture"""
        import cv2
        a = np.clip(shoulder(np.clip(img, 0, None)), 0, 1).astype(np.float32)
        a = cv2.resize(a, (k, k), interpolation=cv2.INTER_AREA if self.n >= k else cv2.INTER_CUBIC)
        if sharpen:
            a = a + sharpen * (a - cv2.GaussianBlur(a, (0, 0), 1.0))
        return np.clip(a, 0, 1).astype(np.float64)

    def mesh(self, at, box, seg=44, limb=2, inner=(13, 27, 41, 54, 66), edge=(76, 84, 91, 98), outer=(110, 128, 152), detail=0.35):
        """Closed mesh in the world. seg = points per ring, limb = how many times more on the rings near the outline."""
        rings = [(a, seg if a > 16 else max(seg // 2, 6)) for a in inner] + [(a, seg * limb) for a in edge]
        rings += [(a, max(seg >> i, 5)) for i, a in enumerate(outer)]
        px = COVER * 1.0
        V, UV, start = [], [], []

        def add(th, ph, sm):
            ph = np.atleast_1d(ph)
            rho = min(th / px, 1.0)
            a, b = rho * np.cos(ph), rho * np.sin(ph)
            src = self._smooth(sm)
            R = ndi.map_coordinates(src, [(0.5 - b * 0.5) * self.n - 0.5, (a * 0.5 + 0.5) * self.n - 0.5], order=1, mode='nearest')
            d = np.stack([math.sin(th) * np.cos(ph), math.sin(th) * np.sin(ph), np.full(len(ph), math.cos(th))], -1)
            start.append((sum(len(v) for v in V), len(ph)))
            V.append(d * R[:, None] + self.C)
            UV.append(np.stack([0.5 + 0.5 * a, 0.5 - 0.5 * b], -1))
        add(0.0, np.zeros(1), 0.5 * self.n / seg)
        for a, k in rings:
            add(math.radians(a), (np.arange(k) + (0.5 if k == seg // 2 else 0.0)) * 2 * math.pi / k, detail * math.pi * 0.7 * self.n / k * 0.5)
        add(math.pi * 0.999, np.zeros(1), 0.5 * self.n / seg)
        f = []
        for (s0, k0), (s1, k1) in zip(start[:-1], start[1:]):
            i = j = 0
            o0, o1 = (0.5 if k0 == seg // 2 else 0.0), (0.5 if k1 == seg // 2 else 0.0)
            n0, n1 = (k0 if k0 > 1 else 0), (k1 if k1 > 1 else 0)
            while i < n0 or j < n1:
                go0 = j >= n1 or (i < n0 and (i + 1 + o0) / k0 <= (j + 1 + o1) / k1)
                if go0:
                    f.append((s0 + i % k0, s1 + j % k1, s0 + (i + 1) % k0))
                    i += 1
                else:
                    f.append((s0 + i % k0, s1 + j % k1, s1 + (j + 1) % k1))
                    j += 1
        V, UV = np.vstack(V), np.vstack(UV)
        f = np.array([t for t in f if len(set(t)) == 3])
        m = np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]])
        out = ((V[f].mean(1) - self.C) * m).sum(1) < 0
        f[out] = f[out][:, ::-1]
        uv = np.stack([box[0] + UV[:, 0] * (box[2] - box[0]), box[1] + UV[:, 1] * (box[3] - box[1])], -1)
        return mk.Mesh(to_world(V, at), f, uv, np.tile([0.0, 0.0, 1.0], (len(V), 1)))

    def _smooth(self, px):
        key = round(float(px), 1)
        if not hasattr(self, '_sm'):
            self._sm = {}
        if key not in self._sm:
            self._sm[key] = ndi.gaussian_filter(self.r, key) if key > 0.3 else self.r
        return self._sm[key]


def radius(S, d):
    """radius of S in directions d (camera axes)"""
    h = np.hypot(d[..., 0], d[..., 1])
    rho = np.arctan2(h, d[..., 2]) / COVER / np.maximum(h, 1e-12)
    return ndi.map_coordinates(S.r, [(0.5 - rho * d[..., 1] * 0.5) * S.n - 0.5, (rho * d[..., 0] * 0.5 + 0.5) * S.n - 0.5], order=1, mode='nearest')


def fillet(a, b, k=6.0, steps=14):
    """Two bodies that touch grow a soft neck. Returns two maps 0..1: how near the neck is on a and on b."""
    new, near = [], []
    for s, o in ((a, b), (b, a)):
        t = s.r.copy()
        for _ in range(steps):
            v = s.d * t[..., None] + s.C - o.C
            h = np.maximum(np.linalg.norm(v, axis=-1), 1e-6)
            f = h - radius(o, v / h[..., None])
            q = np.maximum(k - np.abs(t - s.r - f), 0) ** 2 / (4 * k)
            t = 0.5 * t + 0.5 * (s.r + q)
        new.append(t)
        near.append(np.clip(np.maximum(4 * q / k, sstep(0.5, -1.0, f)), 0, 1))
    a.r, b.r = new
    return near


def path_mesh(pts, width, at, box, along=None):
    """A thin band that follows pts (camera axes) and always turns its flat side to the camera; box = its strip in the texture,
    u runs along it. width = a number or one per point."""
    p = np.asarray(pts, np.float64)
    t = np.gradient(p, axis=0)
    e = np.stack([-t[:, 1], t[:, 0], np.zeros(len(p))], -1)
    e /= np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-9)
    w = np.broadcast_to(np.asarray(width, np.float64), (len(p),))[:, None] / 2
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    s = s / s[-1] if along is None else np.asarray(along)
    V = to_world(np.concatenate([p + e * w, p - e * w]), at)
    u = box[0] + (box[2] - box[0]) * s
    uv = np.concatenate([np.stack([u, np.full(len(p), box[1])], -1), np.stack([u, np.full(len(p), box[3])], -1)])
    n = len(p)
    f = [(i, i + n, i + 1) for i in range(n - 1)] + [(i + 1, i + n, i + n + 1) for i in range(n - 1)]
    return mk.Mesh(V, np.array(f), uv, np.tile([0.0, 0.0, 1.0], (2 * n, 1)))


def ball(n=40):
    """n directions spread evenly over the sphere"""
    i = np.arange(n) + 0.5
    ph, z = i * math.pi * (3 - math.sqrt(5)), 1 - 2 * i / n
    return np.stack([np.sqrt(1 - z * z) * np.cos(ph), np.sqrt(1 - z * z) * np.sin(ph), z], -1)


def light_stones(stones, sun=None, reach=9.0, soft=0.06, nd=44, lift=0.12, dust=0.55):
    """Sky and sun on all bodies, with the shadows they throw on themselves and on each other. Fills .ao, .sun, .lit;
    dust 0..1 = how much the surface shines like dust (flat and full to the edge) instead of like chalk."""
    from k_space_nb import _body_light
    sun = sunlight() if sun is None else np.asarray(sun, np.float64)
    m = max(s.n for s in stones)
    R = np.stack([s.place().r if s.n == m else ndi.zoom(s.place().r, m / float(s.n), order=1, mode='nearest', grid_mode=True) for s in stones])
    C = np.stack([s.C for s in stones])
    for s in stones:
        A, V = _body_light(s.P.reshape(-1, 3), s.N.reshape(-1, 3), s.seen.ravel(), C, R, COVER, sun, ball(nd), float(reach), float(soft), float(lift))
        s.ao, s.sun, s.S = A.reshape(s.r.shape), V.reshape(s.r.shape), sun
        m0, mv = np.clip(s.N @ sun, 0, 1), np.clip(s.N[..., 2], 0, 1)
        s.lit = s.sun * (dust * 1.7 * m0 / (m0 + mv + 0.10) + (1 - dust) * 1.05 * m0)
    return stones


def stone_part(name, fn, stone, at, box, **k):
    """opaque part of one body; box = (x, y, size) of its square in a 512 texture, in pixels"""
    x, y, s = box
    e = 0.75
    uv = ((x + e) / 512.0, (y + e) / 512.0, (x + s - e) / 512.0, (y + s - e) / 512.0)
    return nifkit.Part(name, stone.mesh(at, uv, **k), fn, emissive=(0.05, 0.05, 0.05))


def paste(tex, img, box):
    """lay a picture into the 512 texture (x, y, size in pixels of a 512 atlas); tex may be larger than 512"""
    q = tex.shape[0] / 512.0
    x, y, s = (int(round(v * q)) for v in box)
    tex[y:y + s, x:x + s, :img.shape[2]] = img
    return tex
