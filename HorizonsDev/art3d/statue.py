# -*- coding: utf-8 -*-
"""statue - smooth solid forms (statues, animals, people, boulders) from distance functions. December 2026.

    S = Solid()
    S.ball((x, y, z), (rx, ry, rz), '#d8c8a0', turn=20)            ellipsoid, turned round z (degrees)
    S.limb(a, b, ra, rb, col)                                       tapered limb between two points
    S.block(centre, half, col, r=0.3, turn=0, tilt=0)               rounded block
    S.cut_ball(...) / S.cut_block(...)                              the same shapes taken away
    m = S.mesh(0.55, blend=0.5, texel=0.06)                         meshkit.Mesh with true normals, uv and vertex colours

The parts of one Solid melt into each other (`blend` = width of the seam in world units), so a figure is one skin, not a
heap of primitives. The mesh comes from surface nets on a grid of `step` units: triangles ~ 2 x area / step^2.

Light: city wonders are turned with their lot (45, 135, 225, 315 degrees), so nothing may be baked that has a direction.
The vertex colour carries the paint and the ambient occlusion (it REPLACES the material's ambient + diffuse colour in the
game); sun and shade come from the game itself through the true normals. The texture is one neutral stone tile.
"""
import math

import numpy as np

import meshkit as mk
import sculpt as sc


def _rot(turn=0.0, tilt=0.0):
    """Columns = local axes: turned round z by `turn`, then nodding forward (round the local x axis) by `tilt` degrees."""
    a, b = math.radians(turn), math.radians(tilt)
    Rz = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.0]])
    Rx = np.array([[1.0, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
    return Rz @ Rx


def _ell(P, c, r, R):
    q = (P - c) @ R
    k0 = np.linalg.norm(q / r, axis=1)
    k1 = np.linalg.norm(q / (r * r), axis=1)
    return np.where(k1 > 1e-9, k0 * (k0 - 1) / np.maximum(k1, 1e-9), -r.min())


def _cap(P, a, b, ra, rb):
    pa, ba = P - a, b - a
    h = np.clip(pa @ ba / max(ba @ ba, 1e-9), 0, 1)
    return np.linalg.norm(pa - h[:, None] * ba, axis=1) - (ra + (rb - ra) * h)


def _box(P, c, h, r, R):
    q = np.abs((P - c) @ R) - h + r
    return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r


class Solid(object):
    def __init__(self):
        self.items = []

    # -- parts
    def _put(self, f, col, lo, hi, cut=False):
        self.items.append((f, None if col is None else np.asarray(sc.C(col), np.float64), np.asarray(lo, float), np.asarray(hi, float), cut))
        return self

    def ball(self, c, r, col='#ffffff', turn=0.0, tilt=0.0, cut=False):
        c, r = np.asarray(c, float), np.asarray((r, r, r) if np.isscalar(r) else r, float)
        R, m = _rot(turn, tilt), r.max()
        return self._put(lambda P: _ell(P, c, r, R), col, c - m, c + m, cut)

    def limb(self, a, b, ra, rb, col='#ffffff', cut=False):
        a, b, m = np.asarray(a, float), np.asarray(b, float), max(ra, rb)
        return self._put(lambda P: _cap(P, a, b, ra, rb), col, np.minimum(a, b) - m, np.maximum(a, b) + m, cut)

    def path(self, pts, rs, col='#ffffff'):
        for k in range(len(pts) - 1):
            self.limb(pts[k], pts[k + 1], rs[k], rs[k + 1], col)
        return self

    def block(self, c, h, col='#ffffff', r=0.25, turn=0.0, tilt=0.0, cut=False):
        c, h = np.asarray(c, float), np.asarray(h, float)
        R, m = _rot(turn, tilt), np.linalg.norm(h)
        return self._put(lambda P: _box(P, c, h, min(r, h.min() * 0.95), R), col, c - m, c + m, cut)

    # -- the distance of all parts together
    def dist(self, P, blend=0.5):
        d = np.full(len(P), 1e3)
        for f, col, lo, hi, cut in self.items:
            q = f(P)
            if cut:
                q = -q
                k = np.maximum(blend * 0.5 - np.abs(d - q), 0) / (blend * 0.5)
                d = np.maximum(d, q) + k * k * blend * 0.125
            else:
                k = np.maximum(blend - np.abs(d - q), 0) / blend
                d = np.minimum(d, q) - k * k * blend * 0.25
        return d

    def paint(self, P, soft=0.22):
        w = np.zeros(len(P))
        c = np.zeros((len(P), 3))
        for f, col, lo, hi, cut in self.items:
            if cut and col is None:
                continue
            k = np.exp(-np.clip(np.abs(f(P)) if cut else f(P), -soft, 60 * soft) / soft)
            w += k
            c += k[:, None] * col
        return c / np.maximum(w, 1e-30)[:, None]

    def grad(self, P, blend, e):
        g = np.stack([self.dist(P + e * np.eye(3)[i], blend) - self.dist(P - e * np.eye(3)[i], blend) for i in range(3)], 1)
        return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)

    # -- the skin
    def mesh(self, step=0.6, blend=0.5, texel=0.07, ao=0.85, reach=3.0, soft=0.22, floor=None, drop=None):
        """floor: nothing below this height is drawn (the foot stands on or in something); drop: normals of the underside."""
        lo = np.min([i[2] for i in self.items if not i[4]], 0) - 1.6 * step
        hi = np.max([i[3] for i in self.items if not i[4]], 0) + 1.6 * step
        if floor is not None:
            lo[2] = floor - 0.5 * step
        n = np.ceil((hi - lo) / step).astype(int) + 1
        ax = [lo[i] + step * np.arange(n[i]) for i in range(3)]
        G = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3)
        D = np.concatenate([self.dist(g, blend) for g in np.array_split(G, max(1, len(G) // 60000))]).reshape(n)
        V, F = surface_nets(D)
        V = lo + V * step
        for _ in range(2):                                         # onto the true surface
            d, g = self.dist(V, blend), self.grad(V, blend, 0.2 * step)
            V = V - np.clip(d, -0.6 * step, 0.6 * step)[:, None] * g
        N = self.grad(V, blend, 0.25 * step)
        occ, wsum = np.zeros(len(V)), 0.0
        for k, t in enumerate((0.10, 0.22, 0.45, 1.0)):
            t *= reach
            w = 0.62 ** k
            occ += w * np.clip((t - self.dist(V + N * t, blend)) / t, 0, 1)
            wsum += w
        a = np.clip(1 - ao * occ / wsum, 0.18, 1) * (0.80 + 0.20 * np.clip(N[:, 2] * 0.5 + 0.5, 0, 1))
        if floor is not None:
            a *= 0.72 + 0.28 * np.clip((V[:, 2] - floor) / (0.5 * reach), 0, 1)
            keep = V[F].min(1)[:, 2] > floor - 1e-6
            F = F[keep]
            u, inv = np.unique(F, return_inverse=True)
            V, N, a, F = V[u], N[u], a[u], inv.reshape(-1, 3)
        C = np.clip(self.paint(V, soft) * warm(a), 0, 1)
        UV = np.stack([(V[:, 0] * 0.8 + V[:, 1] * 0.6) * texel, (V[:, 2] + 0.35 * V[:, 1] - 0.3 * V[:, 0]) * texel], 1)
        return mk.Mesh(V, F, UV, N, np.concatenate([C, np.ones((len(C), 1))], 1))


def warm(a):
    """Occlusion as a colour: hollows turn warm (brownish), not grey."""
    a = np.asarray(a, float)[..., None]
    return a ** np.array([0.80, 1.0, 1.28])


def surface_nets(D):
    """Vertices (in grid units) and triangles (outside = positive) of the zero surface of the 3D field D."""
    nx, ny, nz = D.shape
    S = D < 0
    c = np.stack([S[i:nx - 1 + i, j:ny - 1 + j, k:nz - 1 + k] for i in (0, 1) for j in (0, 1) for k in (0, 1)], -1)
    act = c.any(-1) & ~c.all(-1)
    idx = np.full(act.shape, -1, np.int64)
    I = np.argwhere(act)
    idx[act] = np.arange(len(I))
    off = np.array([(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)])
    val = np.stack([D[I[:, 0] + o[0], I[:, 1] + o[1], I[:, 2] + o[2]] for o in off], 1)
    acc, cnt = np.zeros((len(I), 3)), np.zeros(len(I))
    for a in range(8):
        for b in range(a + 1, 8):
            if np.abs(off[a] - off[b]).sum() != 1:
                continue
            x = (val[:, a] < 0) != (val[:, b] < 0)
            t = np.where(x, val[:, a] / np.where(x, val[:, a] - val[:, b], 1), 0)
            acc += np.where(x[:, None], off[a] + t[:, None] * (off[b] - off[a]), 0)
            cnt += x
    V = I + acc / np.maximum(cnt, 1)[:, None]
    F = []
    for ax in range(3):
        u, v = (ax + 1) % 3, (ax + 2) % 3
        s0 = np.take(S, np.arange(D.shape[ax] - 1), ax)
        s1 = np.take(S, np.arange(1, D.shape[ax]), ax)
        E = np.argwhere(s0 != s1)
        E = E[(E[:, u] > 0) & (E[:, v] > 0) & (E[:, u] < D.shape[u] - 1) & (E[:, v] < D.shape[v] - 1)]
        inside = s0[E[:, 0], E[:, 1], E[:, 2]]

        def cell(du, dv):
            q = E.copy()
            q[:, u] += du
            q[:, v] += dv
            return idx[q[:, 0], q[:, 1], q[:, 2]]
        a, b, c_, d = cell(-1, -1), cell(0, -1), cell(0, 0), cell(-1, 0)
        ok = (a >= 0) & (b >= 0) & (c_ >= 0) & (d >= 0)
        for keep, order in ((inside & ok, (a, b, c_, d)), (~inside & ok, (a, d, c_, b))):
            q = np.stack([o[keep] for o in order], 1)
            # split along the shorter diagonal: rounder forms
            if len(q):
                l1 = np.linalg.norm(V[q[:, 0]] - V[q[:, 2]], axis=1)
                l2 = np.linalg.norm(V[q[:, 1]] - V[q[:, 3]], axis=1)
                k = l1 <= l2
                F += [q[k][:, [0, 1, 2]], q[k][:, [0, 2, 3]], q[~k][:, [0, 1, 3]], q[~k][:, [1, 2, 3]]]
    return V, np.concatenate(F)


def tinted(m, col, ao=None):
    """Give a plain mesh a vertex colour (paint x optional occlusion per vertex)."""
    c = np.tile(np.asarray(sc.C(col), np.float64), (len(m.v), 1))
    if ao is not None:
        c = c * np.asarray(ao)[:, None]
    m.c = np.concatenate([np.clip(c, 0, 1), np.ones((len(c), 1))], 1)
    return m


def stone_tile(n=128, seed=3, grain=0.10, pits=0.35):
    """Neutral stone that repeats without a seam: mean near 0.93, fine grain, a few darker pits and faint veins."""
    rng = np.random.default_rng(seed)

    def per(sig):
        import scipy.ndimage as ndi
        a = ndi.gaussian_filter(rng.normal(size=(n, n)), sig, mode='wrap')
        return a / a.std()
    v = 0.93 + grain * (0.32 * per(n / 40.0) + 0.26 * per(n / 14.0) + 0.16 * per(0.8))
    v -= pits * 0.10 * np.clip(per(n / 70.0) - 1.3, 0, 1.5)
    v -= 0.05 * np.exp(-(per(n / 9.0) / 0.10) ** 2)
    return np.repeat(np.clip(v, 0, 1)[..., None], 3, 2)


def person(S, p, facing, h, skin='#7a4a2e', kilt='#e8e2d2', hair='#1c1612', lean=0.0, arms='down', stride=0.10, shirt=None, fat=1.0):
    """A small figure, h high, standing at p and looking along `facing` (degrees, 0 = -y); lean in degrees forward;
    fat = thicker limbs for figures that are only a few pixels high in the game."""
    a = math.radians(facing)
    fw, sd = np.array([math.sin(a), -math.cos(a), 0]), np.array([math.cos(a), math.sin(a), 0])
    up = np.array([0, 0, 1.0])
    b = math.radians(lean)
    ax = up * math.cos(b) + fw * math.sin(b)
    p = np.asarray(p, float)
    hip = p + up * 0.50 * h + fw * 0.02 * h
    neck = hip + ax * 0.34 * h
    for s, f in ((-1, 1), (1, -1)):
        S.limb(hip + sd * s * 0.07 * h, p + sd * s * 0.08 * h + fw * f * stride * h, 0.080 * h * fat, 0.050 * h * fat, skin)
    S.limb(hip - ax * 0.10 * h, hip + ax * 0.06 * h, 0.155 * h, 0.115 * h, kilt)
    S.limb(hip + ax * 0.05 * h, neck - ax * 0.03 * h, 0.105 * h, 0.140 * h, shirt or skin)
    head = neck + ax * 0.12 * h + fw * 0.02 * h
    S.ball(head, 0.088 * h * fat ** 0.5, skin)
    S.ball(head + up * 0.025 * h - fw * 0.03 * h, 0.098 * h * fat ** 0.5, hair)
    for s in (-1, 1):
        sh = neck + sd * s * 0.155 * h - ax * 0.03 * h
        if arms == 'pull':
            q = [sh, sh + fw * 0.16 * h - ax * 0.10 * h, sh + fw * 0.30 * h * (1 if s > 0 else -0.4) - ax * 0.12 * h - sd * s * 0.10 * h]
        elif arms == 'pour':
            q = [sh, sh + fw * 0.17 * h - ax * 0.06 * h, sh + fw * 0.32 * h - ax * 0.10 * h - sd * s * 0.08 * h]
        elif arms == 'up':
            q = [sh, sh + sd * s * 0.08 * h + ax * 0.12 * h, sh + sd * s * 0.05 * h + ax * 0.30 * h]
        else:
            q = [sh, sh + sd * s * 0.04 * h - ax * 0.18 * h, sh + sd * s * 0.02 * h - ax * 0.34 * h + fw * 0.05 * h]
        S.path(q, [0.048 * h * fat, 0.042 * h * fat, 0.036 * h * fat], shirt or skin)
    return head


def road(pts, half, z=0.35, batter=0.4, base=-20.0, col='#c9b184', paint=None, seed=1, step=1.6, rough=0.5, texel=0.07, crown=0.15):
    """A strip of ground (causeway, garden, low mound) that ends in its own battered sides below the city's ground.
    pts: centre line [(x, y), ...]; half: half width at each point; paint(X, Y, C) -> C recolours the top's vertices."""
    import texkit
    pts, half = np.asarray(pts, float), np.asarray(half, float)
    L = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    n = max(3, int(L[-1] / step) + 1)
    t = np.linspace(0, L[-1], n)
    c = np.stack([np.interp(t, L, pts[:, 0]), np.interp(t, L, pts[:, 1])], 1)
    h = np.interp(t, L, half)
    d = np.gradient(c, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    s = np.stack([-d[:, 1], d[:, 0]], 1)
    m = max(3, int(2 * h.max() / step) + 1)
    u = np.linspace(-1, 1, m)
    P = c[:, None, :] + s[:, None, :] * (u[None, :, None] * h[:, None, None])
    edge = np.zeros((n, m), bool)
    edge[[0, -1]], edge[:, [0, -1]] = True, True
    q = np.concatenate([P.reshape(-1, 2), np.zeros((n * m, 1))], 1)
    w = np.stack([texkit.fbm(q, 0.23, 2, seed) - 0.5, texkit.fbm(q, 0.23, 2, seed + 5) - 0.5], 1).reshape(n, m, 2) * 2 * rough
    out = np.zeros((n, m, 2))
    out[:, 0], out[:, -1] = -s, s
    out[0] += -d[0]
    out[-1] += d[-1]
    P = P + w * (0.5 + 1.1 * edge)[..., None]
    U = np.abs(u)[None, :].repeat(n, 0)
    Z = z + crown * (1 - U ** 2) + 0.10 * (texkit.fbm(q, 0.5, 2, seed + 9) - 0.5).reshape(n, m)
    C = np.tile(np.asarray(sc.C(col), float), (n, m, 1)) * (0.90 + 0.22 * texkit.fbm(q, 0.6, 3, seed + 3).reshape(n, m))[..., None]
    if paint is not None:
        C = paint(P[..., 0], P[..., 1], C)
    V = [np.concatenate([P, Z[..., None]], -1).reshape(-1, 3)]
    i = (np.arange(n - 1)[:, None] * m + np.arange(m - 1)[None, :]).ravel()
    F = [np.stack([i, i + 1, i + m + 1], 1), np.stack([i, i + m + 1, i + m], 1)]
    N = [np.tile([0.0, 0.0, 1.0], (n * m, 1))]
    Cs = [C.reshape(-1, 3)]
    # the sides: a short rounded shoulder, then the battered slope down to the base
    ring = [(0, k) for k in range(m)] + [(k, m - 1) for k in range(1, n)] + [(n - 1, k) for k in range(m - 2, -1, -1)] + [(k, 0) for k in range(n - 2, 0, -1)]
    R = np.array(ring)
    p0 = np.concatenate([P[R[:, 0], R[:, 1]], Z[R[:, 0], R[:, 1]][:, None]], 1)
    o = out[R[:, 0], R[:, 1]]
    o = o / np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-9)
    c0 = C[R[:, 0], R[:, 1]]
    rows = [(0.0, 0.0, 1.0), (0.5, -0.45, 0.86), (0.5 + batter * (z - base) * 0.35, base * 0.35, 0.74), (0.5 + batter * (z - base), base, 0.55)]
    k0 = n * m
    K = len(R)
    for r, (dx, zz, br) in enumerate(rows):
        v = np.concatenate([p0[:, :2] + o * dx, (p0[:, 2] if r == 0 else np.full(K, zz))[:, None]], 1)
        V.append(v)
        nn = np.concatenate([o * (0.35 if r == 0 else 0.9), np.full((K, 1), 0.94 if r == 0 else 0.42)], 1)
        N.append(nn / np.linalg.norm(nn, axis=1, keepdims=True))
        Cs.append(c0 * br)
    for r in range(len(rows) - 1):
        a_, b_ = k0 + r * K + np.arange(K), k0 + r * K + (np.arange(K) + 1) % K
        F += [np.stack([a_, a_ + K, b_ + K], 1), np.stack([a_, b_ + K, b_], 1)]
    V, N, Cs = np.concatenate(V), np.concatenate(N), np.concatenate(Cs)
    F = np.concatenate(F)
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    bad = (fn * (N[F].sum(1))).sum(1) < 0
    F[bad] = F[bad][:, ::-1]
    UV = np.stack([V[:, 0] * texel + 0.3 * V[:, 2] * texel, V[:, 1] * texel + V[:, 2] * texel], 1)
    return mk.Mesh(V, F, UV, N, np.concatenate([np.clip(Cs, 0, 1), np.ones((len(V), 1))], 1))


def occlude(C, X, Y, spots, k=0.45):
    """Darken ground colours C at (X, Y) round things that stand on it: spots = [(x, y, rx, ry), ...]."""
    s = np.zeros(X.shape)
    for x, y, rx, ry in spots:
        s = np.maximum(s, np.exp(-np.maximum(np.hypot((X - x) / rx, (Y - y) / ry) - 0.7, 0) ** 2 / 0.35))
    return C * (1 - k * s)[..., None]


GLOW = (0.11, 0.105, 0.095)            # emissive colour of the solid parts: the sides away from the sun keep their colours


class City(object):
    """Built things for city wonders: boxes, frusta, columns and cards that share one atlas, with TRUE normals (the lot turns,
    so no light is baked; the vertex colour holds paint x occlusion only).
        W = City(NAME); W.cell('wall', picture, 60, 40); W.box(...); W.finish(parts, tex)"""

    def __init__(self, name, n=256, base=-20.0):
        import extras as ex
        self.name, self.base = name, base
        self.at, self.boxes = ex.Atlas(n, pad=2), {}
        self.solid, self.cut = [], []
        self.alpha = False

    def cell(self, key, img, w, h, wrap=False):
        img = np.asarray(img, np.float32)
        if img.shape[2] == 3:
            img = np.concatenate([img, np.ones(img.shape[:2] + (1,), np.float32)], 2)
        self.boxes[key] = self.at.add(img, w, h, wrap=wrap)
        self.alpha |= bool(img[..., 3].min() < 0.99)

    def _uv(self, key, uv):
        a, b, c, d = self.boxes[key]
        uv = np.asarray(uv, float)
        return np.stack([a + uv[:, 0] * (c - a), b + uv[:, 1] * (d - b)], 1)

    def face(self, pts, key, uv=((0, 1), (1, 1), (1, 0), (0, 0)), tone=1.0, ao=None, n=None, cut=False, col='#ffffff'):
        """Convex face, points counter-clockwise from outside (first two = the lower edge); ao = factor per point."""
        P = np.asarray(pts, float)
        k = len(P)
        if n is None:
            n = np.cross(P[1] - P[0], P[2] - P[0])
            n = np.tile(n / max(np.linalg.norm(n), 1e-9), (k, 1))
        else:
            n = np.asarray(n, float)
            n = np.tile(n, (k, 1)) if n.ndim == 1 else n
        c = np.asarray(sc.C(col), float) * tone * warm(np.ones(k) if ao is None else ao)
        f = np.array([(0, i, i + 1) for i in range(1, k - 1)])
        (self.cut if cut else self.solid).append(mk.Mesh(P, f, self._uv(key, np.asarray(uv, float)[:k]), n, np.concatenate([np.clip(c, 0, 1), np.ones((k, 1))], 1)))

    @staticmethod
    def frame(x, y, rot):
        a = math.radians(rot)
        c, s = math.cos(a), math.sin(a)
        return lambda u, v, z: (x + u * c - v * s, y + u * s + v * c, z)

    def frustum(self, x, y, rot, b0, b1, z0, z1, side, top=None, tone=1.0, foot=0.74, down=False, sides='swne', uv=(0, 0, 1, 1), col='#ffffff', toptone=1.0):
        """Block with base b0 = (w, d) at z0 and top b1 at z1. down = its sides run on below the ground (same batter)."""
        G = self.frame(x, y, rot)
        q = lambda b, z: [G(-b[0] / 2, -b[1] / 2, z), G(b[0] / 2, -b[1] / 2, z), G(b[0] / 2, b[1] / 2, z), G(-b[0] / 2, b[1] / 2, z)]
        lo, hi = q(b0, z0), q(b1, z1)
        u0, v0, u1, v1 = uv
        if down:
            k = (z0 - self.base) / max(z1 - z0, 1e-6)
            k = min(k, 6.0)
            deep = q((b0[0] + (b0[0] - b1[0]) * k, b0[1] + (b0[1] - b1[1]) * k), self.base)
        for i, nm in enumerate('sen' + 'w'):
            if nm not in sides:
                continue
            j = (i + 1) % 4
            key = side[nm] if isinstance(side, dict) else side
            self.face([lo[i], lo[j], hi[j], hi[i]], key, [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], tone, (foot, foot, 1, 1), col=col)
            if down:
                self.face([deep[i], deep[j], lo[j], lo[i]], key, [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], tone, (0.45, 0.45, foot, foot), col=col)
        if top:
            self.face(hi, top, [(0, 1), (1, 1), (1, 0), (0, 0)], tone * toptone, col=col)

    def box(self, x, y, rot, w, d, z0, z1, side, top=None, **k):
        self.frustum(x, y, rot, (w, d), (w, d), z0, z1, side, top, **k)

    def drum(self, x, y, prof, key, seg=16, turn=1.0, tone=1.0, ao=None, cap=None, col='#ffffff', smooth=True, a0=0.0, v=None):
        """Turned body: prof = [(r, z), ...] from foot to top; the picture runs `turn` times round it."""
        prof = np.asarray(prof, float)
        L = np.r_[0, np.cumsum(np.hypot(*np.diff(prof, axis=0).T))]
        vv = 1 - L / L[-1] if v is None else np.asarray(v, float)
        ao = np.ones(len(prof)) if ao is None else np.asarray(ao, float)
        d = np.gradient(prof, axis=0) if len(prof) > 2 else np.tile(prof[1] - prof[0], (2, 1))
        for k in range(len(prof) - 1):
            e = prof[k + 1] - prof[k]
            for i in range(seg):
                a, b = a0 + 2 * math.pi * i / seg, a0 + 2 * math.pi * (i + 1) / seg
                (r0, z0), (r1, z1) = prof[k], prof[k + 1]
                P = [(x + r0 * math.cos(a), y + r0 * math.sin(a), z0), (x + r0 * math.cos(b), y + r0 * math.sin(b), z0),
                     (x + r1 * math.cos(b), y + r1 * math.sin(b), z1), (x + r1 * math.cos(a), y + r1 * math.sin(a), z1)]
                m = (a + b) / 2
                N = []
                for (t, j) in ((a, k), (b, k), (b, k + 1), (a, k + 1)):
                    g = d[j] if smooth else e
                    t = t if smooth else m
                    N.append((g[1] * math.cos(t), g[1] * math.sin(t), -g[0]))
                N = np.array(N)
                N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
                u0, u1 = (i * turn / seg) % 1.0, 0
                u1 = u0 + turn / seg
                keep = [0, 1, 2, 3] if r1 > 1e-3 else [0, 1, 2]
                if r0 <= 1e-3:
                    keep = [0, 2, 3]
                uv = np.array([(u0, vv[k]), (u1, vv[k]), (u1, vv[k + 1]), (u0, vv[k + 1])])
                self.face(np.array(P)[keep], key, uv[keep], tone, np.array([ao[k], ao[k], ao[k + 1], ao[k + 1]])[keep], N[keep], col=col)
        if cap:
            r, z = prof[-1]
            for i in range(seg):
                a, b = a0 + 2 * math.pi * i / seg, a0 + 2 * math.pi * (i + 1) / seg
                self.face([(x, y, z), (x + r * math.cos(a), y + r * math.sin(a), z), (x + r * math.cos(b), y + r * math.sin(b), z)], cap,
                          [(0.5, 0.5), (0.5 + 0.5 * math.cos(a), 0.5 - 0.5 * math.sin(a)), (0.5 + 0.5 * math.cos(b), 0.5 - 0.5 * math.sin(b))], tone, n=(0, 0, 1.0), col=col)

    def card(self, p, q, z0, z1, key, uv=(0, 0, 1, 1), tone=1.0, foot=0.7, col='#ffffff'):
        a, b, c, d = uv
        self.face([(p[0], p[1], z0), (q[0], q[1], z0), (q[0], q[1], z1), (p[0], p[1], z1)], key, [(a, d), (c, d), (c, b), (a, b)], tone, (foot, foot, 1, 1), n=(0, 0, 1.0), cut=True, col=col)

    def finish(self, parts, tex, name='built', glow=GLOW):
        """glow = a little light of its own, so that the sides away from the sun keep their colours."""
        import nifkit
        fn = '%s_b.dds' % self.name
        img = self.at.image()
        if self.solid:
            parts.append(nifkit.Part(name, mk.merge(self.solid), fn, kind='opaque', emissive=glow))
        if self.cut:
            m = mk.merge(self.cut)
            parts.append(nifkit.Part(name + '_cut', m, fn, kind='cutout_nb', double_sided=True, threshold=110, emissive=glow))
        tex[fn] = (img if self.alpha else img[..., :3], 'dxt5' if self.alpha else 'dxt1')


def city_foliage(name, kinds, **k):
    """trees_v2.Foliage without the light side baked in (city lots turn)."""
    import trees_v2

    class F(trees_v2.Foliage):
        def disc(self, p, r, which=0, droop=0.3, tone=1.0, side=0.0, tilt=0.12):
            return trees_v2.Foliage.disc(self, p, r, which, droop, tone, 0.0, tilt)

        def finish(self, parts, tex, name='trees', glow=(0.10, 0.11, 0.07)):
            trees_v2.Foliage.finish(self, parts, tex, name)
            parts[-1].emissive = glow
    return F(name, kinds, **k)
