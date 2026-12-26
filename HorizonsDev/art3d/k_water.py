# -*- coding: utf-8 -*-
"""k_water - what the water, ice, cloud and small-body wonders need beyond the kit (sculpt.py, extras.py).

    Flow(X, Y)              paint carried along by a flow: add stream functions stage by stage, .origin(T) tells for every
                            pixel where its paint started; sample any noise there and you get streaks, spirals, folds
    decal(...)              a flat (or gently shaped) picture floating on water, cloud or salt, clear cells left out
    sea(parts, n)           drafts only: lifts a sea wonder by 5.8, so that the previewer's water stands where the game's
                            water really stands (measured in the old game pictures: 5.8 under the model's origin)
    mirror(L, lit, ...)     what still water reflects towards the game's camera (it always looks north, 50 degrees down)
    Wall(...)               a standing curtain with its own picture: ice front, waterfall, cliff
    Body(...)               a free body in space: sphere mesh with any relief, baked sun, shade and self-shadow
    fountain(...)           picture of an erupting geyser: thrown water with falling drops
"""
import math

import numpy as np
from scipy import ndimage as ndi

import extras as ex
import meshkit as mk
import nifkit
import sculpt as sc
from k_water_nb import _mirror, _star_light, _trace

UP = np.array([0.0, 0.0, 1.0])
SEA = 5.8
PITCH = math.tan(math.radians(50))


# ================================================================================================ pictures over a box
def box_grid(n, box):
    """Coordinate grids of an n x n picture over box = (west, east, south, north); row 0 = north."""
    x0, x1, y0, y1 = box
    q = (np.arange(n) + 0.5) / n
    return np.meshgrid(x0 + q * (x1 - x0), y1 - q * (y1 - y0))


def rgba(col, a):
    return np.concatenate([np.clip(col, 0, 1), np.clip(a, 0, 1)[..., None]], -1)


def blur(a, px):
    return ndi.gaussian_filter(a, (px, px, 0) if a.ndim == 3 else px, mode='nearest')


def relief(h, dx, strength=1.0, sun=(0.79, -0.61)):
    """Soft light on a flat picture from a height-like map (thick clouds, foam): about 1 +- strength."""
    gy, gx = np.gradient(h, dx)
    s = -(gx * sun[0] - gy * sun[1])
    return 1 + strength * s / np.sqrt(1 + s * s)


def water(H, dx, deep='#0a2f3c', body='#1c6a70', sky='#a9c6d6', zenith='#3f6f9a', gloss=0.6, sun=1.0):
    """Colour of open water with surface heights H, seen from the south, 50 degrees down: own colour (lighter where a
    slope lets the light through), mirrored sky, glitter of the sun."""
    N = sc.normals(H, dx)
    V = ex.VIEW
    nv = np.clip(N @ V, 0.02, 1)
    R = 2 * nv[..., None] * N - V
    up = np.clip(R[..., 2], 0, 1)
    sk = sc.lerp(sky, zenith, sc.sstep(0.1, 0.95, up))
    fr = np.clip(0.06 + 0.94 * (1 - nv) ** 3.2, 0, 1) * gloss * 1.6
    nl = np.clip(N @ sc.SUN, 0, 1)
    own = sc.lerp(deep, body, np.clip((nl - 0.52) * 2.1, 0, 1))
    h = V + sc.SUN
    h = h / np.linalg.norm(h)
    sp = np.clip(N @ h, 0, 1)
    glit = sun * (0.55 * sp ** 220 + 0.16 * sp ** 40)
    return own * (1 - np.clip(fr, 0, 0.9))[..., None] + sk * np.clip(fr, 0, 0.9)[..., None] + glit[..., None] * np.array([1.0, 0.98, 0.92])


def decal(name, fn, img, box, nx=20, ny=20, z=1.0, kind='blend', **kw):
    """Part: picture img (its alpha decides which cells exist) over box; z a number or z(X, Y)."""
    x0, x1, y0, y1 = box
    gx, gy = np.linspace(x0, x1, nx + 1), np.linspace(y1, y0, ny + 1)
    X, Y = np.meshgrid(gx, gy)
    Z = z(X, Y) if callable(z) else np.full(X.shape, float(z))
    a = img[..., 3]
    n, m = a.shape
    f = []
    for i in range(ny):
        for j in range(nx):
            q = a[max(i * n // ny - 2, 0):(i + 1) * n // ny + 2, max(j * m // nx - 2, 0):(j + 1) * m // nx + 2]
            if q.max() > 0.012:
                p, r = i * (nx + 1) + j, (i + 1) * (nx + 1) + j
                f += [(r, r + 1, p + 1), (r, p + 1, p)] if (i + j) % 2 else [(r, r + 1, p), (r + 1, p + 1, p)]
    V = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
    UV = np.stack([(X.ravel() - x0) / (x1 - x0), (y1 - Y.ravel()) / (y1 - y0)], 1)
    idx, inv = np.unique(np.array(f).ravel(), return_inverse=True)
    me = mk.Mesh(V[idx], inv.reshape(-1, 3), UV[idx], np.tile(UP, (len(idx), 1)))
    return nifkit.Part(name, me, fn, kind=kind, **kw)


def sea(parts, tex, n, terrain='coast_tropical'):
    """Last call of a sea wonder: return kw.sea(parts, tex, n, TERRAINS[0]). Drafts (n < 700) get the game's real sea for
    the picture: the water stands 5.8 under the model's origin and hides everything below it. Saved models stay as they are."""
    if n < 700:
        import terrains
        for p in parts:
            p.v = p.v + np.array([0.0, 0.0, SEA])
        w = terrains.water_plane()
        a = np.asarray(w['img'])[..., :3]
        t = np.tile(np.asarray(terrains.get(terrain)['tiles'][0]), (3, 3, 1))
        fl = np.stack([ndi.zoom(t[..., k], a.shape[0] / t.shape[0], order=1) for k in range(3)], -1)[:a.shape[0], :a.shape[1]]
        s, u = 2.5 * float(w['repeat_units']), 5.0
        v = np.array([[-s, -s, 0.05], [s, -s, 0.05], [s, s, 0.05], [-s, s, 0.05]])
        m = mk.Mesh(v, np.array([[0, 1, 2], [0, 2, 3]]), np.array([[0, u], [u, u], [u, 0], [0, 0.0]]), np.tile(UP, (4, 1)))
        parts = parts + [nifkit.Part('preview_sea', m, 'preview_sea.dds', emissive=(0.035, 0.035, 0.035))]
        tex = dict(tex, **{'preview_sea.dds': (np.clip(a * w['alpha'] + fl * (1 - w['alpha']), 0, 1), 'dxt1')})
    return parts, tex


def strokes(n, box, P, W, A, q=2):
    """0..1 picture of many soft brush strokes (cirrus fibres, foam lines, spray): P (K, M, 2) points in world units,
    W (K, M) widths in units, A (K, M) strength. Strokes lie over each other like thin veils."""
    import cv2
    x0, x1, y0, y1 = box
    N = n * q
    ku, kv = N / (x1 - x0), N / (y1 - y0)
    acc = np.zeros((N, N), np.float32)
    U = np.stack([(P[..., 0] - x0) * ku, (y1 - P[..., 1]) * kv], -1)
    Wp = np.maximum(W * ku, 1.0)
    for k in range(len(P)):
        u, w, a = U[k], Wp[k], A[k]
        m = int(w.max()) + 3
        lo, hi = np.floor(u.min(0)).astype(int) - m, np.ceil(u.max(0)).astype(int) + m
        lo, hi = np.maximum(lo, 0), np.minimum(hi, N)
        if (hi - lo < 2).any():
            continue
        roi = np.zeros((hi[1] - lo[1], hi[0] - lo[0]), np.float32)
        for i in np.argsort((a[:-1] + a[1:])):                                # strongest pieces last
            s = 0.5 * (a[i] + a[i + 1])
            if s > 0.004:
                p, r = (u[i] - lo) * 16, (u[i + 1] - lo) * 16
                cv2.line(roi, (int(p[0]), int(p[1])), (int(r[0]), int(r[1])), float(s), max(int(round(0.5 * (w[i] + w[i + 1]))), 1), cv2.LINE_AA, 4)
        v = acc[lo[1]:hi[1], lo[0]:hi[0]]
        v += roi * (1 - v)
    return cv2.resize(acc, (n, n), interpolation=cv2.INTER_AREA).astype(np.float64)


_RIP = {}


def ripples(X, Y):
    """The ripples of the game's own water sheet at these world places, about -1..1 (Water.dds, 480 units a tile)."""
    if 'a' not in _RIP:
        import terrains
        w = terrains.water_plane()
        g = np.asarray(w['img'])[..., :3] @ np.array([0.3, 0.59, 0.11])
        g = g - ndi.gaussian_filter(g, 24, mode='wrap')
        _RIP['a'], _RIP['u'] = np.tanh(g / (2.2 * g.std())), float(w['repeat_units'])
    a, u = _RIP['a'], _RIP['u']
    m = a.shape[0]
    return ndi.map_coordinates(a, [(-Y / u * m) % m, (X / u * m) % m], order=1, mode='grid-wrap')


# ================================================================================================ flows
class Flow(object):
    """f = Flow(X, Y); f.add(psi)  one steady stage; u = dpsi/dy, v = -dpsi/dx (psi falls outwards = anticlockwise).
    x0, y0 = f.origin(T, dt) : the paint now at (X, Y) was at (x0, y0) before all stages ran T time units each."""

    def __init__(self, X, Y):
        self.X, self.Y = X, Y
        self.dx = float(X[0, 1] - X[0, 0])
        self.dy = float(Y[0, 0] - Y[1, 0])
        self.U, self.V = [], []

    def add(self, psi, u=0.0, v=0.0):
        gy, gx = np.gradient(psi)
        self.U.append((-gy / self.dy + u).astype(np.float32))
        self.V.append((-gx / self.dx + v).astype(np.float32))
        return self

    def origin(self, T, dt=1.0, X=None, Y=None):
        X, Y = self.X if X is None else X, self.Y if Y is None else Y
        # square cells are assumed by the kernel: stretch y when the box is not square
        k = self.dx / self.dy
        U, V = np.stack(self.U), np.stack(self.V) * k
        n = max(int(round(T / dt)), 1)
        ox, oy = _trace(X.ravel().astype(np.float64), Y.ravel().astype(np.float64) * k, U, V, self.X[0, 0] - self.dx / 2,
                        (self.Y[0, 0] + self.dy / 2) * k, self.dx, n, T / n)
        return ox.reshape(X.shape), oy.reshape(X.shape) / k


def sharp(x0, y0, dx):
    """keep = sharp(x0, y0, dx); keep(size): 1 where paint patches of that size are still wider than a pixel, 0 where the
    flow has drawn them out finer (they would only give speckle)."""
    ay, ax = np.gradient(x0, dx)
    by, bx = np.gradient(y0, dx)
    k = np.sqrt(ax * ax + ay * ay + bx * bx + by * by)
    k = ndi.gaussian_filter(np.minimum(k, 60.0), 1.0)
    return lambda size: sc.sstep(0.62, 0.22, k * dx / size)


# ================================================================================================ mirrors
def mirror(H, on, level, dx, length=90.0):
    """(row, hit) of the thing every water pixel reflects: img[row, column] where hit > 0, else the sky."""
    m = _mirror(np.ascontiguousarray(H).astype(np.float64), np.ascontiguousarray(on).astype(np.float64), float(level), float(dx), PITCH, length)
    return np.clip(m, 0, None).astype(int), (m >= 0).astype(np.float64)


def reflect(img, H, on, level, dx, sky=(0.62, 0.74, 0.88), wobble=None, soft=0.6):
    """Colour picture of the reflections: img = lit colours of the land."""
    row, hit = mirror(H, on, level, dx)
    j = np.arange(H.shape[1])[None, :].repeat(H.shape[0], 0)
    if wobble is not None:
        j = np.clip(j + (wobble / dx).astype(int), 0, H.shape[1] - 1)
        hit = np.take_along_axis(hit, j, 1)
        row = np.take_along_axis(row, j, 1)
    c = img[row, j]
    s = np.broadcast_to(np.asarray(sky, np.float64), c.shape)
    o = c * hit[..., None] + s * (1 - hit[..., None])
    return blur(o, soft / dx) if soft else o


# ================================================================================================ lines on the map
class Line(object):
    """A smooth line through points on the map, sampled evenly: .P (n, 2), .T direction, .R its right-hand side,
    .s length so far. at(X, Y) -> (signed distance: + on the left, - on the right; index of the nearest sample)."""

    def __init__(self, points, n=1024, smooth=0.0):
        from scipy.interpolate import splprep, splev
        t, _ = splprep(np.asarray(points, float).T, s=smooth, k=3)
        P = np.stack(splev(np.linspace(0, 1, 6000), t), 1)
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        self.s = np.linspace(0, s[-1], n)
        self.P = np.stack([np.interp(self.s, s, P[:, 0]), np.interp(self.s, s, P[:, 1])], 1)
        self.tangents()

    def tangents(self):
        self.T = np.gradient(self.P, axis=0)
        self.T = self.T / np.maximum(np.linalg.norm(self.T, axis=1, keepdims=True), 1e-9)
        self.R = np.stack([self.T[:, 1], -self.T[:, 0]], 1)
        return self

    def shifted(self, d):
        """The line moved to its right by d (n,)."""
        return Line((self.P + self.R * np.asarray(d)[:, None])[::16], len(self.s))

    def at(self, X, Y):
        from scipy.spatial import cKDTree
        q = np.stack([X.ravel(), Y.ravel()], 1)
        d, i = cKDTree(self.P).query(q)
        v = q - self.P[i]
        side = np.where((v * self.R[i]).sum(1) > 0, -1.0, 1.0)
        return (d * side).reshape(X.shape), i.reshape(X.shape)


# ================================================================================================ standing curtains
class Wall(object):
    """A curtain that follows a line on the map and stands from z0 to z1: P(row, column), row 0 = top edge.
        W = Wall(path (K, 2) with the free side on its RIGHT hand..., z0, z1, w=512, h=96)
        W.out = W.out + relief          units towards the free side (h, w)
        W.build();  img = colour * W.light(L.H, L.dx, L.size)
        mesh = W.mesh(seg, nrow, box=atlas box)
    Seen from the camera the path runs from west to east, so its right hand is south: the free side."""

    def __init__(self, path, z0, z1, w=512, h=96):
        P = np.asarray(path, np.float64)
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        self.length, self.w, self.h = s[-1], w, h
        self.s = (np.arange(w) + 0.5) / w * s[-1]
        self.x, self.y = np.interp(self.s, s, P[:, 0]), np.interp(self.s, s, P[:, 1])
        tx, ty = np.gradient(self.x), np.gradient(self.y)
        tx, ty = ndi.gaussian_filter1d(tx, w / 60.0), ndi.gaussian_filter1d(ty, w / 60.0)
        q = np.hypot(tx, ty)
        self.nx, self.ny = ty / q, -tx / q
        self.t = np.repeat((1 - (np.arange(h) + 0.5) / h)[:, None], w, 1)            # 1 at the top edge
        self.S = np.repeat(self.s[None], h, 0)
        z0, z1 = [np.broadcast_to(np.asarray(z, np.float64), (w,)) for z in (z0, z1)]
        self.z = z0 + (z1 - z0) * self.t
        self.out = np.zeros((h, w))

    def build(self):
        self.P = np.stack([self.x + self.nx * self.out, self.y + self.ny * self.out, self.z], -1)
        ps = np.gradient(self.P, axis=1)
        pt = -np.gradient(self.P, axis=0)
        N = np.cross(ps, pt)
        self.N = N / np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9)
        return self

    def light(self, ground=None, dx=None, size=None, ambient=0.50, sky=(0.84, 0.97, 1.16), sun=(1.05, 1.0, 0.90), ao=0.75, bounce=0.06, shade=1.0):
        A, S = np.ones(self.z.shape), np.ones(self.z.shape)
        if ground is not None:
            A, S = ex.probe(self.P, self.N, ground, dx, size)
            S = 1 - shade * (1 - S)
        A = 1 - ao * (1 - A)
        nl = np.clip(self.N @ sc.SUN, 0, None)
        warm = np.array([1.1, 1.0, 0.85])
        L = (ambient * A * (0.62 + 0.38 * np.abs(self.N[..., 2])))[..., None] * np.asarray(sky)
        L = L + (sc.DIF * nl * S * (0.5 + 0.5 * A))[..., None] * np.asarray(sun)
        L = L + (bounce * np.clip(0.35 - self.N[..., 0] * 0.6, 0, 1) * A)[..., None] * warm
        flat = ambient * np.asarray(sky) + sc.DIF * sc.SUN[2] * np.asarray(sun) + bounce * 0.2 * warm
        return L / flat.mean()

    def mesh(self, seg=60, nrow=6, box=(0, 0, 1, 1), lo=0.0, hi=1.0, rows=None):
        """lo..hi = the part of the length that this mesh covers: its picture (img[:, lo:hi]) fills the atlas box."""
        rows = np.linspace(0, self.h - 1, nrow).round().astype(int) if rows is None else np.asarray(rows)
        nrow = len(rows)
        c0, c1 = lo * self.w, min(hi * self.w, self.w - 1)                      # neighbours share a column: no gap between them
        cols = np.linspace(c0, c1, seg + 1).round().astype(int)
        V = self.P[np.ix_(rows, cols)].reshape(-1, 3)
        uu, vv = np.meshgrid((cols - c0 + 0.5) / (c1 - c0 + 1), (rows + 0.5) / self.h)
        UV = np.stack([box[0] + uu.ravel() * (box[2] - box[0]), box[1] + vv.ravel() * (box[3] - box[1])], 1)
        k, f = seg + 1, []
        for a in range(nrow - 1):
            for j in range(seg):
                t0, b0 = a * k + j, (a + 1) * k + j
                f += [(b0, b0 + 1, t0 + 1), (b0, t0 + 1, t0)] if (a + j) % 2 else [(b0, b0 + 1, t0), (b0 + 1, t0 + 1, t0)]
        return mk.Mesh(V, np.array(f), UV, np.tile(UP, (len(V), 1)))


# ================================================================================================ bodies in space
def sphere_dirs(n=26):
    i = np.arange(n) + 0.5
    z, a = 1 - 2 * i / n, np.pi * (1 + 5 ** 0.5) * i
    r = np.sqrt(1 - z * z)
    return np.stack([r * np.cos(a), r * np.sin(a), z], 1)


def rot(rx=0.0, ry=0.0, rz=0.0):
    """Rotation matrix, degrees, x first then y then z."""
    a, b, c = np.radians([rx, ry, rz])
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return Z @ Y @ X


class Body(object):
    """A star-shaped body: radius r(direction) on an equirectangular map whose poles lie on its own x axis.
        B = Body((46, 25, 23), w=512, h=256)      half axes; B.D = unit directions (h, w, 3), B.r = radius map
        B.r = B.r * (1 + 0.1 * B.noise(3.0, 5, 1))   relief, features per unit of direction (3 = a few lumps)
        B.place(centre, M)                        fills B.P, B.N (world)
        light_bodies([B, ...])                    fills B.ao, B.sun
        B.mesh(seg, rows, box)"""

    def __init__(self, axes, w=512, h=256, power=2.0):
        self.w, self.h, self.axes = w, h, np.asarray(axes, np.float64)
        t = (np.arange(h) + 0.5) / h * np.pi
        p = (np.arange(w) + 0.5) / w * 2 * np.pi
        T, Q = np.meshgrid(t, p, indexing='ij')
        self.T, self.Q = T, Q
        self.D = np.stack([np.cos(T), np.sin(T) * np.cos(Q), np.sin(T) * np.sin(Q)], -1)
        self.r = (np.abs(self.D / self.axes) ** power).sum(-1) ** (-1.0 / power)

    def noise(self, freq, octaves=5, seed=0, mode=0):
        return sc.fbm3(self.D, freq, octaves, seed, mode=mode)

    def local(self):
        return self.D * self.r[..., None]

    def smooth(self, a, px):
        """Blur on the map, less across columns near the poles is ignored: keep px small."""
        return ndi.gaussian_filter(a, px, mode=('nearest', 'wrap'))

    def dent(self, d, radius, depth, rim=0.0, seed=0, flat=0.0):
        """Crater round direction d: radius and depth in units; rim = height of its lip."""
        p = self.local()
        d = np.asarray(d, np.float64) / np.linalg.norm(d)
        i = np.argmax(self.D @ d)
        c = p.reshape(-1, 3)[i]
        q = np.linalg.norm(p - c, axis=-1) / radius
        if seed:
            q = q * (1 + 0.10 * sc.fbm3(p, 1.6 / radius, 3, seed))
        bowl = np.clip(1 - q * q, 0, 1)
        self.r = self.r - depth * np.minimum(bowl, 1 - flat) / (1 - flat) + rim * np.exp(-((q - 1.06) / 0.16) ** 2)
        return q

    def place(self, centre=(0, 0, 0), M=None):
        self.C, self.M = np.asarray(centre, np.float64), np.eye(3) if M is None else M
        p = self.local()
        a = np.roll(p, -1, 1) - np.roll(p, 1, 1)
        b = np.empty_like(p)
        b[1:-1] = p[2:] - p[:-2]
        b[0], b[-1] = p[1] - p[0], p[-1] - p[-2]
        N = np.cross(b, a)
        N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-12)
        N = np.where((N * self.D).sum(-1, keepdims=True) < 0, -N, N)
        self.p = p
        self.P, self.N = p @ self.M.T + self.C, N @ self.M.T
        return self

    def mesh(self, seg=48, rows=26, box=(0, 0, 1, 1)):
        t = (np.linspace(0, 1, rows + 1) * (self.h - 1)).round().astype(int)
        c = np.linspace(0, self.w, seg + 1).round().astype(int)
        V = self.P[np.ix_(t, c % self.w)].copy()
        V[0], V[-1] = V[0, :-1].mean(0), V[-1, :-1].mean(0)
        uu, vv = np.meshgrid(c / self.w, (t + 0.5) / self.h)
        UV = np.stack([box[0] + uu.ravel() * (box[2] - box[0]), box[1] + vv.ravel() * (box[3] - box[1])], 1)
        k, f = seg + 1, []
        for a in range(rows):
            for j in range(seg):
                p, q = a * k + j, (a + 1) * k + j
                if a > 0:
                    f.append((p, q + 1, p + 1))
                if a < rows - 1:
                    f.append((p, q, q + 1))
        m = mk.Mesh(V.reshape(-1, 3), np.array(f), UV, np.tile(UP, (V.shape[0] * V.shape[1], 1)))
        fn = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])
        if ((m.v[m.f].mean(1) - self.C) * fn).sum() < 0:
            m.f = m.f[:, ::-1].copy()
        return m


def low_phase(k=0.4):
    """The game's sun, but turned more to the side of what the camera sees (k 0 = as it is, 0.4 = 58 degrees between
    sun and camera, 0.6 = 70): same direction on the screen, stronger modelling. For bodies that hang free in space."""
    s = sc.SUN - k * ex.VIEW
    return s / np.linalg.norm(s)


def join(a, b, k=10.0):
    """Two bodies that touch grow together: fills the crease with a fillet about k/4 thick. Fills .near (1 at the crease)."""
    def gap(p, q):
        d = (p.P - q.C) @ q.M
        r = np.linalg.norm(d, axis=-1)
        t = np.arccos(np.clip(d[..., 0] / np.maximum(r, 1e-9), -1, 1)) / np.pi * q.h - 0.5
        f = np.mod(np.arctan2(d[..., 2], d[..., 1]), 2 * np.pi) / (2 * np.pi) * q.w - 0.5
        return r - ndi.map_coordinates(q.r, [t, f], order=1, mode='grid-wrap')
    ga, gb = gap(a, b), gap(b, a)
    for p, g in ((a, ga), (b, gb)):
        p.near = np.clip(1 - np.maximum(g, 0) / k, 0, 1)
        p.r = p.r + 0.30 * k * p.near ** 2
        p.place(p.C, p.M)
    return a, b


def light_bodies(bodies, reach=14.0, soft=0.05, nd=26, sun=None):
    """Fills .ao, .sun (0..1 not in shadow) and .lit (brightness of a dusty airless surface in the sun, 0..about 1.1)."""
    sun = sc.SUN if sun is None else sun
    C = np.stack([b.C for b in bodies])
    M = np.stack([b.M.T for b in bodies])                         # world -> body
    R = np.stack([b.r for b in bodies])
    for b in bodies:
        A, S = _star_light(b.P.reshape(-1, 3), b.N.reshape(-1, 3), C, M, R, np.asarray(sun, np.float64), sphere_dirs(nd), float(reach), float(soft))
        b.ao, b.sun = A.reshape(b.P.shape[:2]), S.reshape(b.P.shape[:2])
        m0, m = np.clip(b.N @ sun, 0, 1), np.clip(b.N @ ex.VIEW, 0, 1)
        b.lit = b.sun * (0.55 * 2 * m0 / (m0 + m + 0.08) + 0.50 * m0)
    return bodies


SCREEN_X, SCREEN_U = np.array([1.0, 0.0, 0.0]), np.array([0.0, math.sin(math.radians(50)), math.cos(math.radians(50))])       # right and up on the screen


def card(name, fn, at, x0, x1, u0, u1, uv=(0, 0, 1, 1), nx=1, ny=1, kind='blend', **kw):
    """A picture that hangs in the air and faces the camera: at = its anchor in the world, x0..x1 to the right and
    u0..u1 upwards on the screen (units); uv = its rectangle in the texture (left, top, right, bottom)."""
    gx, gy = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, ny + 1))
    a, b = (x0 + (x1 - x0) * gx).ravel(), (u1 + (u0 - u1) * gy).ravel()
    V = np.asarray(at, np.float64) + a[:, None] * SCREEN_X + b[:, None] * SCREEN_U
    UV = np.stack([uv[0] + (uv[2] - uv[0]) * gx.ravel(), uv[1] + (uv[3] - uv[1]) * gy.ravel()], 1)
    f, k = [], nx + 1
    for i in range(ny):
        for j in range(nx):
            p, r = i * k + j, (i + 1) * k + j
            f += [(r, r + 1, p), (r + 1, p + 1, p)]
    return nifkit.Part(name, mk.Mesh(V, np.array(f), UV, np.tile(UP, (len(V), 1))), fn, kind=kind, **kw)


# ================================================================================================ thrown water
def puffs(h, w, items, light=(0.80, 0.50, 0.34), white=(1.0, 1.0, 1.0), shade=(0.60, 0.66, 0.74), seed=1, ragged=0.42):
    """Steam, spray, cloud as a picture (h, w, 4), straight alpha: items = [(x, y, radius, strength)] in pixels (y down),
    drawn one over the other, each a woolly ball lit from `light` (right, up, towards the viewer)."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float64)
    m = max(h, w)
    n1, n2 = sc.fbm(x, y, 1 / (0.085 * m), 4, seed), sc.fbm(x, y, 1 / (0.030 * m), 4, seed + 1)
    lt = np.asarray(light) / np.linalg.norm(light)
    rng = np.random.default_rng(seed)
    C3, A = np.zeros((h, w, 3)), np.zeros((h, w))
    wh, sh = np.asarray(white, np.float64), np.asarray(shade, np.float64)
    for px, py, r, a in items:
        x0, x1, y0, y1 = max(int(px - 1.6 * r), 0), min(int(px + 1.6 * r) + 2, w), max(int(py - 1.6 * r), 0), min(int(py + 1.6 * r) + 2, h)
        if x1 - x0 < 2 or y1 - y0 < 2:
            continue
        s = (slice(y0, y1), slice(x0, x1))
        i, j = rng.integers(0, h), rng.integers(0, w)
        ri, rj = (np.arange(y0, y1) + i) % h, (np.arange(x0, x1) + j) % w
        a1, a2 = n1[np.ix_(ri, rj)], n2[np.ix_(ri, rj)]
        dx, dy = (x[s] - px) / r, (py - y[s]) / r
        d = np.hypot(dx, dy) * (1 + ragged * a1 + 0.6 * ragged * a2)
        k = np.clip(1 - d * d, 0, 1)
        al = a * k ** 0.8 * np.clip(0.80 + 0.9 * a2, 0, 1.4)
        nz = np.sqrt(k)
        l = np.clip((dx + 0.5 * a1) * lt[0] + (dy + 0.5 * a2) * lt[1] + nz * lt[2], -0.4, 1)
        c = sh + (wh - sh) * np.clip(0.42 + 0.72 * l, 0, 1)[..., None]
        al = np.clip(al, 0, 1)
        C3[s] = c * al[..., None] + C3[s] * (1 - al[..., None])
        A[s] = al + A[s] * (1 - al)
    return np.concatenate([np.clip(C3 / np.maximum(A, 1e-4)[..., None], 0, 1), A[..., None]], -1)


def over(a, b):
    """Picture a (straight alpha) laid over picture b."""
    aa, ba = a[..., 3:], b[..., 3:]
    o = aa + ba * (1 - aa)
    return np.concatenate([(a[..., :3] * aa + b[..., :3] * ba * (1 - aa)) / np.maximum(o, 1e-4), o], -1)


def upright(name, fn, at, x0, x1, h, uv=(0, 0, 1, 1), nx=1, ny=2, lean=0.0, kind='blend', **kw):
    """A picture that stands upright and faces south (for plumes): width x0..x1 about at, height h; lean = shift north at the top."""
    gx, gy = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, ny + 1))
    a, b = (x0 + (x1 - x0) * gx).ravel(), (1 - gy).ravel()
    V = np.stack([at[0] + a, at[1] + lean * b, at[2] + h * b], 1)
    UV = np.stack([uv[0] + (uv[2] - uv[0]) * gx.ravel(), uv[1] + (uv[3] - uv[1]) * gy.ravel()], 1)
    f, k = [], nx + 1
    for i in range(ny):
        for j in range(nx):
            p, r = i * k + j, (i + 1) * k + j
            f += [(r, r + 1, p), (r + 1, p + 1, p)]
    return nifkit.Part(name, mk.Mesh(V, np.array(f), UV, np.tile(UP, (len(V), 1))), fn, kind=kind, **kw)


def fountain(n=256, seed=3, jets=190, wide=0.42, tall=0.93):
    """RGBA picture of a geyser at its height: v = 1 at the pool. Water thrown up in many jets, breaking into drops that
    fall back outside, a dense white core below, a veil of spray round it."""
    import cv2
    rng = np.random.default_rng(seed)
    q = 3
    N = n * q
    a = np.zeros((N, N), np.float32)
    s = np.zeros((N, N), np.float32)
    for k in range(jets):
        h = tall * (0.30 + 0.70 * rng.random() ** 0.55)
        x0 = 0.5 + 0.045 * rng.normal()
        top = 0.5 + (x0 - 0.5) * 1.5 + 0.5 * wide * rng.normal() * 0.42 * (0.35 + 0.65 * h)
        v = np.linspace(0, 1 + 0.55 * rng.random(), 40)                       # 1 = top of the arc
        x = x0 + (top - x0) * v ** 1.15
        y = h * (1 - (1 - v) ** 2)
        w = 0.010 + 0.012 * rng.random()
        lum = 0.75 + 0.25 * rng.random()
        for i in range(39):
            p, r = (int(x[i] * N * 8), int((1 - y[i]) * N * 8)), (int(x[i + 1] * N * 8), int((1 - y[i + 1]) * N * 8))
            t = v[i]
            al = (0.55 - 0.33 * min(t, 1)) if t < 1 else 0.13
            if t > 0.55 and rng.random() < 0.35:                             # breaks into drops
                continue
            m = np.zeros_like(a) if False else None
            cv2.line(s, p, r, float(lum), max(int(w * N * (0.5 + 0.8 * min(t, 1.2))), 1), cv2.LINE_AA, 3)
            cv2.line(a, p, r, float(max(al, 0)), max(int(w * N * (0.5 + 0.8 * min(t, 1.2))), 1), cv2.LINE_AA, 3)
    y, x = np.mgrid[0:N, 0:N] / float(N)
    t = 1 - y
    u = np.abs(x - 0.5 + 0.02 * sc.fbm(x, y, 6.0, 3, seed)) * 2
    core = np.clip(1 - (u / (0.10 + 0.30 * wide * t)) ** 2, 0, 1) * sc.sstep(tall, 0.25, t + 0.15 * sc.fbm(x, y, 9.0, 4, seed + 1))
    veil = np.clip(1 - (u / (0.16 + 0.85 * wide * t ** 0.8)) ** 2, 0, 1) * sc.sstep(tall * 1.02, 0.35, t + 0.25 * sc.fbm(x, y, 5.0, 4, seed + 2))
    a = ndi.gaussian_filter(a, 0.8 * q)
    a = 1 - (1 - np.clip(a, 0, 1)) * (1 - 0.85 * core) * (1 - 0.42 * veil * (0.6 + 0.6 * sc.billow(x, y, 9.0, 4, seed + 3)))
    g = ndi.gaussian_filter(np.where(a > 0.02, s, 0), 1.0 * q) + 0.35 * core
    lit = np.clip(0.80 + 0.26 * g - 0.22 * sc.sstep(0.05, -0.35, (x - 0.5) / (0.1 + wide * t)), 0.55, 1.05)
    a = a * sc.sstep(0.0, 0.015, t) * sc.sstep(1.0, 0.9, np.abs(x - 0.5) * 2)
    img = np.concatenate([lit[..., None] * np.array([0.955, 0.98, 1.0]), a[..., None]], -1).astype(np.float32)
    return np.clip(cv2.resize(img, (n, n), interpolation=cv2.INTER_AREA), 0, 1)
