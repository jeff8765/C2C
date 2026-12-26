# -*- coding: utf-8 -*-
"""k_inlay - a ground cover that carries a road (versions of the covers of round 12 for tiles with a road, see k_road.py).

The outline of the road is cut into the mesh of the cover (a planar arrangement of all lines, shapely), and the path lies on exactly those triangles,
RIBBON higher: so nothing can come through, whatever the engine does with the points. (The engine does NOT bend these models over the relief, as this
note said until 2026-12-24: run v3road1, covers on single hills stand level at the height of the hill top, with bare ground round the foot. The worlds of
C2C_Sol that get covers are flat, and nothing in the game makes hills there.)

    A = Arrangement(outlines)                   the plane cut by a coarse grid and by all outlines
    plate(A, texture, alpha, core, width, dark) the cover as one mesh with a soft shade round `core` (vertex colours): bed of a path, shadow of a track
    ribbon(A, v, f, uv, texture)                the path on it

Beside a plot without a cover the engine draws the road itself, and the fringe of the cover (up to 18 units over the edge) would hide its beginning:
    reach(v, f, uv, steps)                      the strip carried on a little over the edge of the plot
    mouth(step, rng)                            opening in the fringe where a road leaves over the middle of a side: plate(..., cut=...)
    (over the corners: k_ground.corners, the fringe of ALL covers steps back there, because the plots beside a diagonal road do not know of it)

TILT: neighbouring plates overlap by their tongues and would flicker at one height. All plates have the same small slope: so of two neighbours
one always lies higher, whatever versions they are, and heights by variety are not needed.

TWO SORTS OF COVER. Those of Venus are alpha-tested, write depth and lie on plane(). Those of Mars and Moon are soft pictures with gaps, level at LEVEL
(z=level), without depth. A plain one is of kind 'blend': the engine draws it at the end, over roads. One that carries a road is of kind 'under': drawn at once,
its parts in the order of the file - ground, what lies on it, station - and before units and improvements.
    plate(..., fade=near(region, 5))            only a patch of the picture, with a soft rim (alpha of the points)
"""
import os
import sys

import numpy as np
import shapely
from shapely.geometry import LineString, Polygon
from shapely.ops import polygonize, unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import meshkit as mk          # noqa: E402
import nifkit                 # noqa: E402

LIFT = 6.0                                  # k_ground.LIFT
HALF = 108.0
LINES = (-108.0, -90.0, -45.0, 0.0, 45.0, 90.0, 108.0)         # cells: empty ones are left out; the shadow of a diagonal lane fades from 45 to 90
MID = 2.1                                   # height of the middle above the ground; up to 60 units from it all is below 2.5, the height of the pictures of improvements
SLOPE = (0.45 / 180.0, 0.15 / 180.0)        # difference to the neighbour in the east 0.45, north 0.15, north-east 0.60, south-east 0.30
RIM = 0.45                                  # from 45 units outward the cover rises that much until the edge of the plot. The ground of flat plots rises up to 2.0 over
#                                             their middle there: it looked through the lowest corner (south-west, 1.8) as a hair line (run v3road3)
RIBBON = 0.8                                # a path lies that much over its cover: above every tongue of a neighbour and above 2.5
SHADOW = (-0.81, 0.62)                      # where the shadow of a thing at height 1 falls (glview.SUN)
SNAP = 0.01
LEVEL = 2.3 - LIFT                          # soft covers: k_ground.Z


def plane(x, y):
    """height of the cover above the ORIGIN of the model"""
    rim = np.clip((np.maximum(np.abs(x), np.abs(y)) - 45.0) / 45.0, 0, 1)
    return MID - LIFT + SLOPE[0] * np.asarray(x) + SLOPE[1] * np.asarray(y) + RIM * rim


def level(x, y):
    """soft covers lie flat"""
    return LEVEL + 0.0 * np.asarray(x)


def deck(x, y):
    """under a path on a soft cover: with RIBBON it lies 3.1 above the ground, about where the engine has its own; the slope is for strips that overlap"""
    return LEVEL + SLOPE[0] * np.asarray(x) + SLOPE[1] * np.asarray(y)


def near(g, soft):
    """for plate(fade=): 1 in g, 0 from `soft` units beside it. Both outlines (g and g.buffer(soft)) belong into the arrangement"""
    return lambda xy: np.clip(1 - shapely.distance(shapely.points(xy), g) / soft, 0, 1)


def away(g, soft):
    """the opposite: 0 in g"""
    return lambda xy: np.clip(shapely.distance(shapely.points(xy), g) / soft, 0, 1)


class Arrangement(object):
    """faces of the plane cut by lines, triangulated; every point only once, no point in the middle of an edge"""

    def __init__(self, outlines=(), lines=LINES, across=None):
        """lines = x of the coarse grid; across = y, if they are others"""
        lines, across = sorted(lines), sorted(across or lines)
        a, b, c, d = lines[0], lines[-1], across[0], across[-1]
        ls = [LineString([(x, c), (x, d)]) for x in lines] + [LineString([(a, y), (b, y)]) for y in across]
        box = Polygon([(a, c), (b, c), (b, d), (a, d)])
        for o in outlines:
            c = o.boundary.intersection(box) if o.geom_type != 'LineString' else o.intersection(box)
            if not c.is_empty:
                ls.append(c)
        u = shapely.unary_union(ls, grid_size=SNAP)
        self.v, self.f, self.of = [], [], []             # points, triangles, face of every triangle
        idx = {}
        self.faces = []
        for p in polygonize(u):
            if p.area < 0.05:
                continue
            k = len(self.faces)
            self.faces.append(p)
            for t in shapely.constrained_delaunay_triangles(p).geoms:
                q = list(t.exterior.coords)[:3]
                if t.area < 1e-4:
                    continue
                if (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0]) < 0:
                    q = q[::-1]
                r = []
                for x, y in q:
                    w = (int(round(x / SNAP)), int(round(y / SNAP)))
                    if w not in idx:
                        idx[w] = len(self.v)
                        self.v.append((x, y))
                    r.append(idx[w])
                if len(set(r)) == 3:
                    self.f.append(r)
                    self.of.append(k)
        self.v, self.f, self.of = np.array(self.v, float), np.array(self.f, np.int64), np.array(self.of)
        c = self.v[self.f].mean(1)
        self.centre = c

    def inside(self, poly):
        """triangles in the polygon"""
        shapely.prepare(poly)
        return shapely.contains_xy(poly, self.centre[:, 0], self.centre[:, 1])


def compact(v, f, *more):
    u, inv = np.unique(np.asarray(f).ravel(), return_inverse=True)
    return (np.asarray(v)[u], inv.reshape(-1, 3)) + tuple(np.asarray(m)[u] for m in more)


def shade(xy, core, width, dark):
    """1 far from `core`, `dark` in it, smooth in between"""
    if core is None or core.is_empty:
        return np.ones(len(xy))
    d = shapely.distance(shapely.points(xy), core)
    t = np.clip(d / width, 0, 1)
    return dark + (1 - dark) * t


def reach(v, f, uv, steps, past=5.0, corner=8.0, half=90.0):
    """The strip (v, f, uv) carried on until `past` units over the edge of the plot (`corner` units over a corner), its picture too. steps = [(dx, dy)] of
    its arms. Straight on over a side; over a corner the game's pieces go on turned by 5 degrees to the left on average (from 1 to 9 for the middle half
    of them), and so does the strip. 8 units are the best length: shorter, and the fringes of the two plots beside the road hide a notch of it at the rim
    of a covered area; longer, and spikes stick out beside the next piece at every corner between two covers (runs v3road2, v3road4).
    All path pieces of the game end on the edge itself, in the middle of a side or in a corner, at a right angle to their way (measured 2026-12-24)"""
    v, uv, f = np.asarray(v, float), np.asarray(uv, float), [tuple(t) for t in f]
    _, w = np.unique(np.round(v[:, :2] * 20).astype(np.int64), axis=0, return_inverse=True)
    w = w.reshape(-1)
    n = {}
    for t in f:
        for i in range(3):
            k = tuple(sorted((w[t[i]], w[t[(i + 1) % 3]])))
            n[k] = n.get(k, 0) + 1
    V, U, more = list(v), list(uv), []
    for step in steps:
        d = np.array(step, float) / np.hypot(*step)
        edge, side = half * np.hypot(*step), np.array([-d[1], d[0]])
        best = None
        for t in f:
            for i in range(3):
                a, b, c = t[i], t[(i + 1) % 3], t[(i + 2) % 3]
                if n[tuple(sorted((w[a], w[b])))] != 1:                          # an edge between two triangles
                    continue
                m, e = (v[a, :2] + v[b, :2]) / 2, v[b, :2] - v[a, :2]
                s, long = m @ d - edge, np.hypot(*e)
                if abs(m @ side) < 14 and s > -8 and long > 4 and abs(e @ side) > 0.6 * long and (best is None or s > best[0]):
                    best = (s, a, b, c, np.array([e[1], -e[0]]) / long)
        assert best is not None, step
        s, a, b, c, o = best
        far = past if 0 in step else corner
        if s >= far - 0.5:
            continue
        o = o if o @ d > 0 else -o                                               # straight on
        if 0 not in step:
            o = d * np.cos(np.radians(5.0)) + side * np.sin(np.radians(5.0))
        A, B, C = v[a, :2], v[b, :2], v[c, :2]
        M = np.linalg.inv(np.column_stack([B - A, C - A]))
        k = len(V)
        for p in (a, b):
            q = v[p, :2] + o * (far - s)
            x, y = M @ (q - A)
            V.append(np.array([q[0], q[1], v[p, 2]]))
            U.append(uv[a] + x * (uv[b] - uv[a]) + y * (uv[c] - uv[a]))
        more += [(a, k, b), (b, k, k + 1)]
    v, f = np.array(V), np.array(f + more, np.int64)
    q = v[f][:, :, :2]                                                           # all triangles the same way round, seen from above
    turn = (q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 1, 1] - q[:, 0, 1]) * (q[:, 2, 0] - q[:, 0, 0]) < 0
    f[turn] = f[turn][:, ::-1]
    return v, f, np.array(U)


def mouth(step, rng, half=90.0):
    """Funnel with an uneven rim, from 3.5 units over the edge of the plot outward. step = (1, 0), (0, 1), (-1, 0), (0, -1)"""
    d = np.array(step, float)
    side = np.array([-d[1], d[0]])
    s, w = [3.5, 7.0, 11.0, 15.0, 24.0], [5.6, 6.6, 8.6, 11.5, 18.0]
    l, r = [[q * (1 + 0.22 * rng.uniform(-1, 1) * (k > 0)) for k, q in enumerate(w)] for _ in range(2)]
    return Polygon([d * (half + a) + side * b for a, b in zip(s, l)] + [d * (half + a) - side * b for a, b in zip(s[::-1], r[::-1])])


def plate(A, texture, alpha, core=None, width=5.0, dark=0.6, half=HALF, tone=(1.0, 1.0, 1.0), cut=None, z=plane, kind='cutout_nb', north=0.0, least=0.45,
          fade=None, name='ground'):
    """The cover: picture `texture` over -half..half, triangles that show nothing of it (alpha) left out.
    core = outline of what is dark, or a function of the points (0..1); cut = polygon that stays open (its outline must be in A)
    Soft covers: z=level, kind='under', least=0.02, north = units by which the picture is shifted (k_ground.NORTH); fade = alpha of the points (near, away)"""
    n = alpha.shape[0]
    top = half + north
    keep = np.zeros(len(A.f), bool)
    q = A.v[A.f]
    lo, hi = q.min(1), q.max(1)
    s = n / (2.0 * half)
    i0, i1 = np.floor((top - hi[:, 1]) * s).astype(int), np.ceil((top - lo[:, 1]) * s).astype(int)
    j0, j1 = np.floor((lo[:, 0] + half) * s).astype(int), np.ceil((hi[:, 0] + half) * s).astype(int)
    for k in range(len(A.f)):
        a = alpha[max(i0[k], 0):max(i1[k] + 1, 0), max(j0[k], 0):max(j1[k] + 1, 0)]
        keep[k] = a.size > 0 and a.max() > least
    if cut is not None and not cut.is_empty:
        keep &= ~A.inside(cut)
    if fade is not None:
        keep &= fade(A.v)[A.f].max(1) > 0
    if not keep.any():
        return None
    v, f = compact(A.v, A.f[keep])
    c = core(v) if callable(core) else shade(v, core, width, dark)
    uv = np.stack([(v[:, 0] + half) / (2 * half), (top - v[:, 1]) / (2 * half)], 1)
    m = mk.Mesh(np.column_stack([v, z(v[:, 0], v[:, 1])]), f, uv, np.tile([0.0, 0.0, 1.0], (len(v), 1)))
    o = np.ones(len(v)) if fade is None else fade(v)
    if c.min() < 0.999 or o.min() < 0.999:
        m.c = np.column_stack([np.clip(1 - (1 - c) * t, 0, 1) for t in tone] + [o])
    return nifkit.Part(name, m, texture, kind=kind)


def ribbon(A, v, f, uv, texture, kind='cutout_nb', up=RIBBON, name='road', base=plane, **k):
    """The strip (v, f, uv) laid on the triangles of the arrangement; where it crosses itself, one lies on the other. base = height of the cover"""
    T = v[f][:, :, :2]
    area = (T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 1, 1] - T[:, 0, 1]) * (T[:, 2, 0] - T[:, 0, 0])
    P, F, U, seen = [], [], [], np.zeros(len(A.f), int)
    for t in range(len(f)):
        if abs(area[t]) < 1e-3:
            continue
        a, b, c = T[t]

        def bary(p):
            w1 = ((p[:, 0] - a[0]) * (c[1] - a[1]) - (p[:, 1] - a[1]) * (c[0] - a[0])) / area[t]
            w2 = ((b[0] - a[0]) * (p[:, 1] - a[1]) - (b[1] - a[1]) * (p[:, 0] - a[0])) / area[t]
            return np.stack([1 - w1 - w2, w1, w2], 1)
        on = np.where((bary(A.centre) > -1e-6).all(1))[0]
        for i in on:
            p = A.v[A.f[i]]
            n = len(P)
            w = bary(p)
            z = base(p[:, 0], p[:, 1]) + up + 0.12 * seen[i]
            seen[i] += 1
            for j in range(3):
                P.append((p[j, 0], p[j, 1], z[j]))
                U.append(w[j] @ uv[f[t]])
            F.append((n, n + 1, n + 2))
    P, U, F = np.array(P), np.array(U), np.array(F)
    # equal points once
    key = np.round(np.column_stack([P * 200, U * 2000])).astype(np.int64)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    m = mk.Mesh(P[first], inv.reshape(-1)[F], U[first], np.tile([0.0, 0.0, 1.0], (len(first), 1)))
    return nifkit.Part(name, m, texture, kind=kind, **k)


def footprint(v, f, flat=0.0):
    """outline of a mesh seen from above (shapely)"""
    t = v[f][:, :, :2]
    ar = np.abs((t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 1] - t[:, 0, 1]) - (t[:, 1, 1] - t[:, 0, 1]) * (t[:, 2, 0] - t[:, 0, 0]))
    p = [Polygon(q).buffer(0.01, quad_segs=1) for q in t[ar > 1e-2]]
    return unary_union(p).buffer(-0.01, quad_segs=1)


def cast(v, f):
    """outline of its shadow on the ground"""
    w = v.copy()
    w[:, 0] += SHADOW[0] * v[:, 2]
    w[:, 1] += SHADOW[1] * v[:, 2]
    return footprint(w, f)


def polygons(g):
    return [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > 0.5]


def tidy(g, tol=0.4, hole=6.0):
    """fewer points; small holes closed"""
    out = []
    for p in polygons(g):
        p = Polygon(p.exterior, [h for h in p.interiors if Polygon(h).area > hole]).simplify(tol)
        out += polygons(p.buffer(0))
    return unary_union(out) if out else Polygon()
