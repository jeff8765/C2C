# -*- coding: utf-8 -*-
"""meshkit - geometry for landmark models.

Conventions (see README.md): model units = Civ4 world units (one plot is 180 x 180, GlobalDefines PLOT_SIZE), +Z up,
+X east, +Y north (the game camera looks north), origin = centre of the plot at ground level, triangles wind
counter-clockwise seen from the outside (that side is lit and, without double_sided, the only side drawn).

    m = Mesh(v, f, uv=None, n=None, c=None)            arrays: v (N,3), f (M,3) int, uv (N,2), n (N,3), c (N,4)
    m.copy() .translate(x,y,z) .scale(sx,sy,sz) .rotate_z(deg) .rotate_x(deg) .rotate_y(deg) .flip()
    m.smooth_normals()  m.crease_normals(angle_deg)  m.flat_normals()      (return self; crease/flat split vertices)
    merge(meshes)

Primitives (all closed or skirted so no hole shows from the game camera):
    grid(nx, ny, sx, sy)                 flat plane, z = 0
    field(nx, ny, sx, sy)                X, Y coordinate arrays (iy = row along +Y, ix = column along +X) for H = f(X, Y)
    heightfield(H, sx, sy, skirt=6)      mesh from H[iy, ix]; a skirt hangs from the rim to z = -skirt
    cone(r, h, seg)  cylinder(r, h, seg, r_top=None, caps=True)  prism = cylinder with few segments
    sphere(r, seg, rings)  ellipsoid(rx, ry, rz, ...)  dome(rx, ry, rz, ...)  box(sx, sy, sz)  torus(R, r, ...)
    disc(r, seg, z)  ring(r0, r1, seg, z)  polygon(points2d, z)        flat decals (face up)
    extrude(points2d, z0, z1, caps=True)  wall(path2d, height, thickness, closed=False)  spline(points2d, n)
Shaping: displace(m, amount, scale, ...), terrace(h, step, sharp), strata_offset(z, ...), edge_falloff(X, Y, ...)
Instancing: scatter(n, radius / rect, min_dist, seed) -> points; instance(mesh, points, scales, angles) -> Mesh
UV: planar_uv(m, ...)  cylindrical_uv(m, ...)  box_unwrap(m, texels, pad_px) -> new Mesh with an atlas
Budget: budget(meshes, textures) -> report string (and raises nothing; read the numbers)
"""
import math

import numpy as np

import texkit as _tk

PLOT = 180.0                       # GlobalDefines.xml PLOT_SIZE
BUDGET_TRIS = (1500, 6000)         # aim, see NIF_NOTES.md (existing natural wonders: 50 - 3,345 triangles)


class Mesh(object):
    def __init__(self, v, f, uv=None, n=None, c=None):
        self.v = np.asarray(v, np.float64).reshape(-1, 3)
        self.f = np.asarray(f, np.int64).reshape(-1, 3)
        self.uv = None if uv is None else np.asarray(uv, np.float64).reshape(-1, 2)
        self.n = None if n is None else np.asarray(n, np.float64).reshape(-1, 3)
        self.c = None if c is None else np.asarray(c, np.float64).reshape(len(self.v), -1)

    # -- info
    @property
    def ntri(self):
        return len(self.f)

    @property
    def nvert(self):
        return len(self.v)

    def bounds(self):
        return self.v.min(0), self.v.max(0)

    def __repr__(self):
        lo, hi = self.bounds()
        return 'Mesh(%d verts, %d tris, x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f)' % (
            self.nvert, self.ntri, lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])

    def copy(self):
        return Mesh(self.v.copy(), self.f.copy(), None if self.uv is None else self.uv.copy(),
                    None if self.n is None else self.n.copy(), None if self.c is None else self.c.copy())

    # -- transforms (in place, return self)
    def translate(self, x=0.0, y=0.0, z=0.0):
        self.v = self.v + np.array([x, y, z], np.float64)
        return self

    def scale(self, sx, sy=None, sz=None):
        s = np.array([sx, sx if sy is None else sy, sx if sz is None else sz], np.float64)
        self.v = self.v * s
        if self.n is not None:
            self.n = _unit(self.n / s)
        if np.prod(s) < 0:
            self.f = self.f[:, ::-1].copy()
        return self

    def _rot(self, R):
        self.v = self.v @ R.T
        if self.n is not None:
            self.n = self.n @ R.T
        return self

    def rotate_z(self, deg):
        a = math.radians(deg)
        return self._rot(np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]))

    def rotate_x(self, deg):
        a = math.radians(deg)
        return self._rot(np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]))

    def rotate_y(self, deg):
        a = math.radians(deg)
        return self._rot(np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]))

    def flip(self):
        self.f = self.f[:, ::-1].copy()
        if self.n is not None:
            self.n = -self.n
        return self

    # -- normals
    def face_normals(self, unit=True):
        v, f = self.v, self.f
        fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
        return _unit(fn) if unit else fn

    def smooth_normals(self):
        fn = self.face_normals(unit=False)
        n = np.zeros_like(self.v)
        for k in range(3):
            np.add.at(n, self.f[:, k], fn)
        self.n = _unit(n, default=(0, 0, 1))
        return self

    def flat_normals(self):
        """Every triangle gets its own three vertices and its face normal (faceted look)."""
        fn = self.face_normals()
        idx = self.f.reshape(-1)
        self.v = self.v[idx]
        self.uv = None if self.uv is None else self.uv[idx]
        self.c = None if self.c is None else self.c[idx]
        self.n = np.repeat(fn, 3, axis=0)
        self.f = np.arange(len(idx)).reshape(-1, 3)
        return self

    def crease_normals(self, angle=50.0):
        """Smooth shading, but edges sharper than `angle` degrees stay sharp (vertices there are split)."""
        fn_raw = self.face_normals(unit=False)
        fn = _unit(fn_raw)
        cosA = math.cos(math.radians(angle))
        F = len(self.f)
        corner_v = self.f.reshape(-1)
        corner_f = np.repeat(np.arange(F), 3)
        order = np.argsort(corner_v, kind='stable')
        cv = corner_v[order]
        starts = np.flatnonzero(np.r_[True, cv[1:] != cv[:-1]])
        ends = np.r_[starts[1:], len(cv)]
        cn = np.zeros((F * 3, 3))
        for s, e in zip(starts, ends):
            cs = order[s:e]
            faces = corner_f[cs]
            ns = fn[faces]
            w = fn_raw[faces]
            sim = (ns @ ns.T) >= cosA
            cn[cs] = _unit(sim.astype(np.float64) @ w)
        # weld corners of the same vertex whose normals agree
        key = np.concatenate([corner_v[:, None].astype(np.float64), np.round(cn * 1e4)], 1)
        uniq, inv = np.unique(key, axis=0, return_inverse=True)
        inv = inv.reshape(-1)
        first = np.zeros(len(uniq), np.int64)
        first[inv[::-1]] = np.arange(len(inv))[::-1]
        src = corner_v[first]
        self.v = self.v[src]
        self.uv = None if self.uv is None else self.uv[src]
        self.c = None if self.c is None else self.c[src]
        self.n = cn[first]
        self.f = inv.reshape(-1, 3)
        return self

    def colors(self, rgba):
        """Set one vertex colour for the whole mesh (vertex colours replace the material colour in game)."""
        c = np.asarray(rgba, np.float64)
        if len(c) == 3:
            c = np.r_[c, 1.0]
        self.c = np.tile(c, (self.nvert, 1))
        return self


def _unit(a, default=(0.0, 0.0, 1.0)):
    a = np.asarray(a, np.float64)
    ln = np.linalg.norm(a, axis=-1, keepdims=True)
    return np.where(ln > 1e-12, a / np.maximum(ln, 1e-12), np.asarray(default, np.float64))


def merge(meshes):
    meshes = [m for m in meshes if m is not None and m.ntri]
    off = 0
    V, F, UV, N, Cc = [], [], [], [], []
    has_uv = any(m.uv is not None for m in meshes)
    has_c = any(m.c is not None for m in meshes)
    for m in meshes:
        if m.n is None:
            m = m.copy().smooth_normals()
        V.append(m.v)
        F.append(m.f + off)
        N.append(m.n)
        if has_uv:
            UV.append(m.uv if m.uv is not None else np.zeros((m.nvert, 2)))
        if has_c:
            Cc.append(m.c if m.c is not None else np.ones((m.nvert, 4)))
        off += m.nvert
    return Mesh(np.vstack(V), np.vstack(F), np.vstack(UV) if has_uv else None, np.vstack(N),
                np.vstack(Cc) if has_c else None)


# ================================================================================================ primitives
def _grid_faces(nx, ny):
    """Faces of an nx-by-ny vertex grid laid out row by row (row = +Y), CCW seen from +Z."""
    i = np.arange((ny - 1) * (nx - 1))
    ix, iy = i % (nx - 1), i // (nx - 1)
    a = iy * nx + ix
    b, c, d = a + 1, a + nx + 1, a + nx
    # alternate the diagonal for a less directional look
    alt = ((ix + iy) % 2).astype(bool)
    f1 = np.where(alt[:, None], np.stack([a, b, d], 1), np.stack([a, b, c], 1))
    f2 = np.where(alt[:, None], np.stack([b, c, d], 1), np.stack([a, c, d], 1))
    return np.vstack([f1, f2])


def field(nx, ny, sx, sy=None, cx=0.0, cy=0.0):
    sy = sx if sy is None else sy
    xs = np.linspace(cx - sx / 2, cx + sx / 2, nx)
    ys = np.linspace(cy - sy / 2, cy + sy / 2, ny)
    return np.meshgrid(xs, ys)          # X[iy, ix], Y[iy, ix]


def grid(nx, ny, sx, sy=None, z=0.0):
    X, Y = field(nx, ny, sx, sy)
    return heightfield(np.full(X.shape, z), sx, sy, skirt=0)


def heightfield(H, sx, sy=None, cx=0.0, cy=0.0, skirt=6.0, uv=True):
    """Mesh from heights H[iy, ix] over an sx-by-sy rectangle centred at (cx, cy). The rim gets a skirt that hangs
    down to z = -skirt (outward facing) so that terrain bumps never open a gap under the model's edge.
    uv=True gives planar top-down uvs (u = east, v = south) - fine for flat-ish ground, use box_unwrap for cliffs."""
    H = np.asarray(H, np.float64)
    ny, nx = H.shape
    sy = sx if sy is None else sy
    X, Y = field(nx, ny, sx, sy, cx, cy)
    v = np.stack([X.ravel(), Y.ravel(), H.ravel()], 1)
    f = _grid_faces(nx, ny)
    m = Mesh(v, f)
    if skirt:
        ring = np.r_[np.arange(nx), np.arange(1, ny) * nx + nx - 1, (ny - 1) * nx + np.arange(nx - 2, -1, -1),
                     np.arange(ny - 2, 0, -1) * nx]              # CCW around the rim, seen from above
        low = v[ring].copy()
        low[:, 2] = np.minimum(low[:, 2], 0.0) - skirt
        base = len(v)
        m.v = np.vstack([v, low])
        k = len(ring)
        a = ring
        b = np.roll(ring, -1)
        c = base + (np.arange(k) + 1) % k
        d = base + np.arange(k)
        m.f = np.vstack([f, np.stack([a, d, c], 1), np.stack([a, c, b], 1)])
    if uv:
        planar_uv(m, extent=(cx - sx / 2, cx + sx / 2, cy - sy / 2, cy + sy / 2))
    return m.smooth_normals()


def cylinder(r, h, seg=24, r_top=None, caps=True, z0=0.0, smooth=None):
    """Upright (frustum when r_top differs) from z0 to z0 + h. smooth=None: smooth sides if seg > 8 else faceted."""
    r_top = r if r_top is None else r_top
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    ca, sa = np.cos(a), np.sin(a)
    bot = np.stack([r * ca, r * sa, np.full(seg, z0)], 1)
    top = np.stack([r_top * ca, r_top * sa, np.full(seg, z0 + h)], 1)
    i = np.arange(seg)
    j = (i + 1) % seg
    side = Mesh(np.vstack([bot, top]), np.vstack([np.stack([i, j, seg + j], 1), np.stack([i, seg + j, seg + i], 1)]))
    side.uv = np.stack([np.r_[i, i] / seg, np.r_[np.ones(seg), np.zeros(seg)]], 1)
    if smooth is None:
        smooth = seg > 8
    if smooth:
        side.smooth_normals()
    else:
        side.crease_normals(1.0)
    parts = [side]
    if caps:
        if r_top > 0:
            parts.append(disc(r_top, seg, z0 + h))
        if r > 0:
            parts.append(disc(r, seg, z0).flip())
    return merge(parts)


def cone(r, h, seg=24, z0=0.0, cap=True):
    return cylinder(r, h, seg, r_top=0.0, caps=cap, z0=z0)


def disc(r, seg=24, z=0.0):
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    v = np.vstack([[0, 0, z], np.stack([r * np.cos(a), r * np.sin(a), np.full(seg, z)], 1)])
    i = np.arange(seg)
    f = np.stack([np.zeros(seg, np.int64), 1 + i, 1 + (i + 1) % seg], 1)
    m = Mesh(v, f, n=np.tile([0.0, 0.0, 1.0], (seg + 1, 1)))
    planar_uv(m, extent=(-r, r, -r, r))
    return m


def ring(r0, r1, seg=48, z=0.0):
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    inner = np.stack([r0 * np.cos(a), r0 * np.sin(a), np.full(seg, z)], 1)
    outer = np.stack([r1 * np.cos(a), r1 * np.sin(a), np.full(seg, z)], 1)
    i = np.arange(seg)
    j = (i + 1) % seg
    f = np.vstack([np.stack([i, seg + i, seg + j], 1), np.stack([i, seg + j, j], 1)])
    m = Mesh(np.vstack([inner, outer]), f, n=np.tile([0.0, 0.0, 1.0], (2 * seg, 1)))
    planar_uv(m, extent=(-r1, r1, -r1, r1))
    return m


def ellipsoid(rx, ry=None, rz=None, seg=24, rings=12, z0=0.0, upper_only=False):
    ry = rx if ry is None else ry
    rz = rx if rz is None else rz
    th0 = 0.0 if upper_only else -np.pi / 2
    th = np.linspace(th0, np.pi / 2, rings + 1)
    ph = np.linspace(0, 2 * np.pi, seg + 1)
    T, P = np.meshgrid(th, ph, indexing='ij')                    # rows = latitude (bottom to top)
    v = np.stack([rx * np.cos(T) * np.cos(P), ry * np.cos(T) * np.sin(P), z0 + rz * np.sin(T)], -1).reshape(-1, 3)
    nx = seg + 1
    f = _grid_faces(nx, rings + 1)
    uv = np.stack([(P / (2 * np.pi)).ravel(), (1 - (T - th0) / (np.pi / 2 - th0)).ravel()], 1)
    m = Mesh(v, f, uv=uv)
    m = weld(m)
    # analytic normals (gradient of the implicit surface)
    q = m.v - np.array([0, 0, z0])
    m.n = _unit(q / np.array([rx * rx, ry * ry, rz * rz]))
    return m


def sphere(r, seg=24, rings=12, z0=0.0):
    return ellipsoid(r, r, r, seg, rings, z0)


def dome(rx, ry=None, rz=None, seg=24, rings=8, z0=0.0, cap=False):
    m = ellipsoid(rx, ry, rz, seg, rings, z0, upper_only=True)
    if cap:
        b = disc(1.0, seg, z0).flip()
        b.v[:, 0] *= rx
        b.v[:, 1] *= (rx if ry is None else ry)
        m = merge([m, b])
    return m


def box(sx, sy=None, sz=None, z0=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    x, y = sx / 2, sy / 2
    p = np.array([[-x, -y, z0], [x, -y, z0], [x, y, z0], [-x, y, z0],
                  [-x, -y, z0 + sz], [x, -y, z0 + sz], [x, y, z0 + sz], [-x, y, z0 + sz]])
    quads = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    f = []
    for a, b, c, d in quads:
        f += [(a, b, c), (a, c, d)]
    m = Mesh(p, f)
    planar_uv(m)
    return m.flat_normals()


def torus(R, r, seg=32, seg2=12, z0=0.0):
    u = np.linspace(0, 2 * np.pi, seg + 1)
    w = np.linspace(0, 2 * np.pi, seg2 + 1)
    U, W = np.meshgrid(u, w, indexing='ij')
    v = np.stack([(R + r * np.cos(W)) * np.cos(U), (R + r * np.cos(W)) * np.sin(U), z0 + r * np.sin(W)], -1).reshape(-1, 3)
    f = _grid_faces(seg2 + 1, seg + 1)
    m = Mesh(v, f, uv=np.stack([(U / (2 * np.pi)).ravel(), (W / (2 * np.pi)).ravel()], 1))
    m = weld(m)
    c = np.stack([R * np.cos(np.arctan2(m.v[:, 1], m.v[:, 0])), R * np.sin(np.arctan2(m.v[:, 1], m.v[:, 0])), np.full(m.nvert, z0)], 1)
    m.n = _unit(m.v - c)
    # make sure the winding agrees with the outward normals
    if (m.face_normals() * m.n[m.f].mean(1)).sum() < 0:
        m.f = m.f[:, ::-1].copy()
    return m


def weld(m, eps=1e-6):
    """Merge vertices at the same position (and same uv when present is ignored: the first uv wins)."""
    key = np.round(m.v / eps).astype(np.int64)
    uniq, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    inv = inv.reshape(-1)
    f = inv[m.f]
    keep = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])
    return Mesh(m.v[first], f[keep], None if m.uv is None else m.uv[first], None if m.n is None else m.n[first],
                None if m.c is None else m.c[first])


def triangulate(points):
    """Ear clipping of a simple polygon (K,2), any orientation. Returns (T,3) indices, CCW."""
    p = np.asarray(points, np.float64)
    n = len(p)
    area = 0.5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])
    idx = list(range(n)) if area > 0 else list(range(n))[::-1]
    tris = []

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    guard = 0
    while len(idx) > 3 and guard < 10000:
        guard += 1
        found = False
        for k in range(len(idx)):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            a, b, c = p[i0], p[i1], p[i2]
            if cross(a, b, c) <= 1e-12:
                continue
            inside = False
            for j in idx:
                if j in (i0, i1, i2):
                    continue
                q = p[j]
                if cross(a, b, q) >= 0 and cross(b, c, q) >= 0 and cross(c, a, q) >= 0:
                    inside = True
                    break
            if not inside:
                tris.append((i0, i1, i2))
                idx.pop(k)
                found = True
                break
        if not found:
            break
    if len(idx) == 3:
        tris.append(tuple(idx))
    return np.array(tris, np.int64)


def polygon(points, z=0.0):
    """Flat face-up polygon decal from 2D points (simple polygon, any orientation)."""
    p = np.asarray(points, np.float64)
    f = triangulate(p)
    m = Mesh(np.c_[p, np.full(len(p), z)], f, n=np.tile([0.0, 0.0, 1.0], (len(p), 1)))
    planar_uv(m)
    return m


def extrude(points, z0, z1, caps=True, smooth=False):
    """Vertical prism with an arbitrary simple polygon cross-section (CCW or CW), from z0 to z1."""
    p = np.asarray(points, np.float64)
    area = 0.5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])
    if area < 0:
        p = p[::-1]
    k = len(p)
    i = np.arange(k)
    j = (i + 1) % k
    v = np.vstack([np.c_[p, np.full(k, z0)], np.c_[p, np.full(k, z1)]])
    side = Mesh(v, np.vstack([np.stack([i, j, k + j], 1), np.stack([i, k + j, k + i], 1)]))
    per = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[p, p[:1]], axis=0), axis=1))][:k]
    side.uv = np.stack([np.r_[per, per] / max(per[-1], 1e-9), np.r_[np.ones(k), np.zeros(k)]], 1)
    if smooth:
        side.smooth_normals()
    else:
        side.crease_normals(35.0)
    parts = [side]
    if caps:
        parts.append(polygon(p, z1))
        if z0 > -1e9:
            parts.append(polygon(p, z0).flip())
    return merge(parts)


def spline(points, n=64, closed=False):
    """Catmull-Rom curve through 2D or 3D points, n samples."""
    p = np.asarray(points, np.float64)
    if closed:
        P = np.vstack([p[-1:], p, p[:2]])
    else:
        P = np.vstack([p[:1] * 2 - p[1:2], p, p[-1:] * 2 - p[-2:-1]])
    segs = len(P) - 3
    t = np.linspace(0, segs, n, endpoint=not closed)
    k = np.minimum(t.astype(int), segs - 1)
    u = (t - k)[:, None]
    p0, p1, p2, p3 = P[k], P[k + 1], P[k + 2], P[k + 3]
    return 0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u ** 2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)


def wall(path, height, thickness=4.0, closed=False, z0=0.0, heights=None):
    """Extruded wall along a 2D path (K,2): two faces, a top and (if open) end caps. heights (K,) varies the top."""
    p = np.asarray(path, np.float64)
    k = len(p)
    d = np.gradient(p, axis=0) if not closed else (np.roll(p, -1, 0) - np.roll(p, 1, 0))
    nrm = _unit(np.c_[d[:, 1], -d[:, 0]], default=(1, 0))[:, :2]
    hh = np.full(k, height) if heights is None else np.asarray(heights, np.float64)
    L = p + nrm * thickness / 2
    R = p - nrm * thickness / 2
    pts = [np.c_[L, np.full(k, z0)], np.c_[L, z0 + hh], np.c_[R, z0 + hh], np.c_[R, np.full(k, z0)]]
    v = np.vstack(pts)
    f = []
    rng_ = range(k if closed else k - 1)
    for s in range(4):
        for i in rng_:
            j = (i + 1) % k
            a, b = s * k + i, s * k + j
            c, d2 = ((s + 1) % 4) * k + j, ((s + 1) % 4) * k + i
            f += [(a, d2, c), (a, c, b)]
    m = Mesh(v, f)
    if not closed:
        for i, sgn in ((0, 1), (k - 1, -1)):
            q = [s * k + i for s in range(4)]
            cap = [(q[0], q[1], q[2]), (q[0], q[2], q[3])] if sgn < 0 else [(q[0], q[2], q[1]), (q[0], q[3], q[2])]
            m.f = np.vstack([m.f, cap])
    orient_outward(m)
    planar_uv(m)
    return m.crease_normals(40.0)


def column(r, h, seg=8, rings=6, taper=0.85, jitter=0.18, bend=0.0, seed=0, cap='dome', cap_h=0.35, z0=-3.0,
           cap_r=1.0):
    """Irregular rock column (pillar, hoodoo, sea stack, basalt column with jitter=0): `seg` sides, `rings` levels
    from z0 (below ground) to h, radius r tapering to r*taper, each vertex pushed in or out by up to `jitter`,
    the axis leaning by `bend` x h at the top in a random direction. cap: 'dome' (rounded, cap_h x r high, cap_r x the
    top radius - use > 1 for an overhanging crown of vegetation), 'flat' or None (open)."""
    rng = np.random.default_rng(seed)
    th = 2 * np.pi * (np.arange(seg) + rng.uniform(-0.2, 0.2, seg)) / seg
    lean = rng.uniform(0, 2 * np.pi)
    zs = np.linspace(z0, h, rings + 1)
    rows = []
    for k, z in enumerate(zs):
        t = (z - z0) / (h - z0)
        rr = r * (1 - (1 - taper) * t) * (1 + jitter * rng.uniform(-1, 1, seg))
        off = bend * h * t * t * np.array([math.cos(lean), math.sin(lean)])
        rows.append(np.stack([off[0] + rr * np.cos(th), off[1] + rr * np.sin(th), np.full(seg, z)], 1))
    v = np.vstack(rows)
    f = []
    for k in range(rings):
        for j in range(seg):
            a, b = k * seg + j, k * seg + (j + 1) % seg
            c, d = a + seg, b + seg
            f += [(a, b, d), (a, d, c)]
    top = rows[-1]
    ctr = top.mean(0)
    parts_v = [v]
    if cap == 'dome':
        T = rings * seg
        base = len(v)
        mid = ctr + (top - ctr) * 0.72 * cap_r
        mid[:, 2] = h + cap_h * r * 0.7
        apex = ctr + np.array([0, 0, cap_h * r])
        if abs(cap_r - 1) > 1e-6:
            rim = ctr + (top - ctr) * cap_r
            rim[:, 2] = h - 0.05 * r * (cap_r > 1)
            parts_v += [rim, mid, apex[None, :]]
            R, M, A = base, base + seg, base + 2 * seg
        else:
            parts_v += [mid, apex[None, :]]
            R, M, A = T, base, base + seg
        for j in range(seg):
            jn = (j + 1) % seg
            if R != T:         # ledge (crown narrower) or overhang (crown wider: its underside faces down)
                f += [(T + j, T + jn, R + jn), (T + j, R + jn, R + j)]
            f += [(R + j, R + jn, M + jn), (R + j, M + jn, M + j), (M + j, M + jn, A)]
    elif cap == 'flat':
        base = len(v)
        parts_v.append(ctr[None, :])
        T = rings * seg
        for j in range(seg):
            f.append((T + j, T + (j + 1) % seg, base))
    m = Mesh(np.vstack(parts_v), f)
    return m.crease_normals(48.0)


def polar_heightfield(radii, nseg, hfun, skirt=4.0, rot=0.0):
    """Heightfield on a polar grid (from M4's _m4_common.polar_mesh): a centre vertex + one ring of nseg vertices per
    radius (radii increasing, > 0); hfun(X, Y) -> heights. The outer ring gets a skirt down to min(z, 0) - skirt.
    Cheaper than a square grid for round things (craters, basins, calderas, domes)."""
    radii = np.asarray(radii, np.float64)
    a = np.linspace(0, 2 * np.pi, nseg, endpoint=False) + np.radians(rot)
    R, A = np.meshgrid(radii, a, indexing='ij')
    X, Y = R * np.cos(A), R * np.sin(A)
    Z = np.asarray(hfun(X, Y), np.float64)
    z0 = float(np.asarray(hfun(np.zeros((1, 1)), np.zeros((1, 1))), np.float64).ravel()[0])
    v = [np.array([[0.0, 0.0, z0]]), np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)]
    f = []
    nr = len(radii)
    j = np.arange(nseg)
    jn = (j + 1) % nseg
    f.append(np.stack([np.zeros(nseg, np.int64), 1 + j, 1 + jn], 1))
    for k in range(nr - 1):
        b0, b1 = 1 + k * nseg, 1 + (k + 1) * nseg
        alt = (j + k) % 2 == 0
        q1 = np.where(alt[:, None], np.stack([b0 + j, b1 + j, b1 + jn], 1), np.stack([b0 + j, b1 + j, b0 + jn], 1))
        q2 = np.where(alt[:, None], np.stack([b0 + j, b1 + jn, b0 + jn], 1), np.stack([b0 + jn, b1 + j, b1 + jn], 1))
        f += [q1, q2]
    v = np.vstack(v)
    f = np.vstack(f)
    ntop = len(f)
    if skirt:
        outer = 1 + (nr - 1) * nseg + j
        low = v[outer].copy()
        low[:, 2] = np.minimum(low[:, 2], 0.0) - skirt
        base = len(v)
        v = np.vstack([v, low])
        f = np.vstack([f, np.stack([outer, base + j, base + jn], 1), np.stack([outer, base + jn, outer[jn]], 1)])
    m = Mesh(v, f)
    if np.mean(m.face_normals()[:ntop, 2]) < 0:          # top faces must wind CCW seen from above
        m.f = m.f[:, ::-1].copy()
    return m.smooth_normals()


def drop_sunk(m, z=-3.9):
    """Remove the triangles lying entirely at or below z (from M4's _m4_common): ground sunk under the terrain is never
    seen and only wastes atlas space and triangles (Maxwell Montes: 5.4k -> 4.4k triangles). The triangles diving from
    the landmark into the terrain stay, so no gap opens. Call it BEFORE box_unwrap. For hill-capable landmarks that
    sink to -34 use z=-33.9."""
    keep = ~(m.v[m.f][:, :, 2] <= z).all(1)
    f = m.f[keep]
    used = np.unique(f)
    remap = -np.ones(len(m.v), np.int64)
    remap[used] = np.arange(len(used))
    out = Mesh(m.v[used], remap[f], None if m.uv is None else m.uv[used], None if m.n is None else m.n[used],
               None if m.c is None else m.c[used])
    for k in ('texel_density', 'charts'):
        if hasattr(m, k):
            setattr(out, k, getattr(m, k))
    return out


def slope_rim(m, r0, r1=89.0, depth=-34.0, shape='round', power=1.6):
    """The RULE of 2026-11-13 (README): no vertical side may show above the ground. Pull every vertex beyond r0 down
    toward `depth`, reaching it at r1, along a smooth curve (power > 1: gentle at first, steeper outside), so a disc's
    or plate's vertical rim becomes a slope that the game's uneven terrain swallows. shape 'round' measures the radius,
    'square' the larger of |x|, |y| (plates). Heights inside r0 are untouched; a vertex is only ever lowered. Call it on
    the finished mesh before box_unwrap / baking (or after - uvs stay, the texture stretches a little on the slope)."""
    r = np.hypot(m.v[:, 0], m.v[:, 1]) if shape == 'round' else np.maximum(np.abs(m.v[:, 0]), np.abs(m.v[:, 1]))
    t = np.clip((r - r0) / max(r1 - r0, 1e-6), 0, 1) ** power
    z = m.v[:, 2]
    m.v = m.v.copy()
    m.v[:, 2] = np.minimum(z, z + (depth - z) * t)
    if m.n is not None:
        moved = t > 0
        old = m.n.copy()
        m.smooth_normals()
        m.n[~moved] = old[~moved]
    return m


def signed_volume(m):
    v = m.v[m.f]
    return float(np.einsum('ij,ij->i', v[:, 0], np.cross(v[:, 1], v[:, 2])).sum() / 6.0)


def orient_outward(m):
    """Flip all triangles of a closed mesh if they wind inward (negative signed volume)."""
    if signed_volume(m) < 0:
        m.f = m.f[:, ::-1].copy()
        if m.n is not None:
            m.n = -m.n
    return m


# ================================================================================================ shaping
def displace(m, amount, scale, octaves=4, seed=0, along='normal', mask=None):
    """Push vertices by fbm noise (-amount..+amount). along='normal' | 'z' | 'xy'. mask (N,) scales it per vertex."""
    if m.n is None:
        m.smooth_normals()
    d = (2 * _tk.fbm(m.v, scale, octaves, seed) - 1) * amount
    if mask is not None:
        d = d * np.asarray(mask)
    if along == 'normal':
        m.v = m.v + m.n * d[:, None]
    elif along == 'z':
        m.v[:, 2] += d
    elif along == 'xy':
        h = _unit(np.c_[m.n[:, :2], np.zeros(m.nvert)], default=(0, 0, 0))
        m.v = m.v + h * d[:, None]
    return m.smooth_normals()


def terrace(h, step, sharp=0.8):
    """Stepped heights: sharp=0 leaves h, 1 gives hard steps of height `step` (mesas, stepped canyon walls)."""
    h = np.asarray(h, np.float64)
    q = np.floor(h / step) * step
    t = (h - q) / step
    s = np.clip((t - sharp / 2) / max(1 - sharp, 1e-6), 0, 1) if sharp < 1 else (t > 0.999).astype(float)
    s = s * s * (3 - 2 * s)
    return q + s * step


def strata_offset(z, period=8.0, amp=1.0):
    """Small in-and-out offsets per stratum (hard and soft layers): add along the normal for ledges on walls."""
    t = (np.asarray(z) / period) % 1.0
    return amp * (np.where(t < 0.3, 1.0, -0.4) * np.sin(np.pi * np.clip(t / 0.3, 0, 1)) ** 0.5)


def edge_falloff(X, Y, inner, outer, shape='round', cx=0.0, cy=0.0):
    """1 inside `inner`, 0 at `outer` (radius or half-width); multiply heights by it to land the rim on the ground."""
    if shape == 'round':
        r = np.sqrt((X - cx) ** 2 + (Y - cy) ** 2)
    else:
        r = np.maximum(np.abs(X - cx), np.abs(Y - cy))
    t = np.clip((outer - r) / max(outer - inner, 1e-9), 0, 1)
    return t * t * (3 - 2 * t)


# ================================================================================================ instancing
def scatter(n, radius=None, rect=None, min_dist=0.0, seed=0, inside=None, tries=60):
    """Dart-throwing points (K,2): in a disc of `radius` or rect (x0, x1, y0, y1), at least min_dist apart,
    optionally where inside(x, y) is True."""
    rng = np.random.default_rng(seed)
    pts = []
    for _ in range(n * tries):
        if len(pts) >= n:
            break
        if radius is not None:
            a, r = rng.random() * 2 * np.pi, radius * math.sqrt(rng.random())
            q = np.array([r * math.cos(a), r * math.sin(a)])
        else:
            x0, x1, y0, y1 = rect
            q = np.array([x0 + (x1 - x0) * rng.random(), y0 + (y1 - y0) * rng.random()])
        if inside is not None and not inside(q[0], q[1]):
            continue
        if min_dist and pts and np.min(np.linalg.norm(np.array(pts) - q, axis=1)) < min_dist:
            continue
        pts.append(q)
    return np.array(pts).reshape(-1, 2)


def instance(mesh, points, scales=1.0, angles=0.0, z=0.0):
    """Copies of mesh placed at points (K,2) (or (K,3)), each scaled (scalar, (K,) or (K,3)) and turned about Z."""
    pts = np.asarray(points, np.float64)
    K = len(pts)
    sc = np.broadcast_to(np.asarray(scales, np.float64), (K,) if np.ndim(scales) <= 1 else (K, 3))
    an = np.broadcast_to(np.asarray(angles, np.float64), (K,))
    zz = pts[:, 2] if pts.shape[1] == 3 else np.broadcast_to(np.asarray(z, np.float64), (K,))
    out = []
    for i in range(K):
        m = mesh.copy()
        s = sc[i]
        if np.ndim(s) == 0:
            m.scale(float(s))
        else:
            m.scale(*s)
        m.rotate_z(float(an[i]))
        m.translate(pts[i, 0], pts[i, 1], float(zz[i]))
        out.append(m)
    return merge(out)


# ================================================================================================ uv mapping
def planar_uv(m, axis='z', extent=None):
    """Project uvs along an axis: 'z' (top-down: u = east, v = south), 'x' or 'y' (side views, v = down).
    extent = (a0, a1, b0, b1) of the projected coordinates (default: the mesh bounds)."""
    if axis == 'z':
        a, b = m.v[:, 0], -m.v[:, 1]
        if extent is not None:
            extent = (extent[0], extent[1], -extent[3], -extent[2])
    elif axis == 'x':
        a, b = m.v[:, 1], -m.v[:, 2]
    else:
        a, b = m.v[:, 0], -m.v[:, 2]
    if extent is None:
        extent = (a.min(), a.max(), b.min(), b.max())
    a0, a1, b0, b1 = extent
    m.uv = np.stack([(a - a0) / max(a1 - a0, 1e-9), (b - b0) / max(b1 - b0, 1e-9)], 1)
    return m


def cylindrical_uv(m, cx=0.0, cy=0.0, z0=None, z1=None):
    """u = angle around (cx, cy) (0..1 from east, counter-clockwise), v = height (top 0, bottom 1).
    Note the seam at u = 0/1: use box_unwrap for a seam-correct atlas."""
    z0 = m.v[:, 2].min() if z0 is None else z0
    z1 = m.v[:, 2].max() if z1 is None else z1
    u = (np.arctan2(m.v[:, 1] - cy, m.v[:, 0] - cx) / (2 * np.pi)) % 1.0
    m.uv = np.stack([u, (z1 - m.v[:, 2]) / max(z1 - z0, 1e-9)], 1)
    return m


def box_unwrap(m, texels=512, pad_px=4, up_bias=0.42):
    """Automatic texture atlas: each triangle goes to the chart of its dominant axis (+Z wins while its normal's z is
    above up_bias, so gentle slopes stay on the top-down chart), each connected piece becomes one chart projected along
    that axis, all charts are scaled by ONE factor (uniform texel density) and shelf-packed into the unit square with
    pad_px texels between them. Returns a NEW mesh (vertices on chart borders are duplicated, normals carried over, so
    compute normals first). m.texel_density = texels per model unit."""
    if m.n is None:
        m = m.copy().smooth_normals()
    fn = m.face_normals()
    ax = np.abs(fn).argmax(1)
    sgn = np.sign(fn[np.arange(len(fn)), ax])
    group = np.where(ax == 2, np.where(sgn > 0, 4, 5), np.where(ax == 0, np.where(sgn > 0, 0, 1), np.where(sgn > 0, 2, 3)))
    group = np.where(fn[:, 2] > up_bias, 4, group)
    # connected components inside each group (union-find over shared vertices)
    parent = np.arange(len(m.f))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    owner = {}
    for t in range(len(m.f)):
        for vtx in m.f[t]:
            key = (int(vtx), int(group[t]))
            if key in owner:
                ra, rb = find(t), find(owner[key])
                if ra != rb:
                    parent[ra] = rb
            else:
                owner[key] = t
    roots = np.array([find(t) for t in range(len(m.f))])
    charts = {}
    for t, r in enumerate(roots):
        charts.setdefault(r, []).append(t)
    proj = {0: lambda p: (p[:, 1], -p[:, 2]), 1: lambda p: (-p[:, 1], -p[:, 2]), 2: lambda p: (-p[:, 0], -p[:, 2]),
            3: lambda p: (p[:, 0], -p[:, 2]), 4: lambda p: (p[:, 0], -p[:, 1]), 5: lambda p: (p[:, 0], p[:, 1])}
    V, N, Cc, UV, F = [], [], [], [], []
    rects = []
    off = 0
    for r, tris in charts.items():
        tris = np.array(tris)
        g = int(group[tris[0]])
        vids, inv = np.unique(m.f[tris].reshape(-1), return_inverse=True)
        a, b = proj[g](m.v[vids])
        a0, b0 = a.min(), b.min()
        rects.append([a.max() - a0, b.max() - b0])
        V.append(m.v[vids]); N.append(m.n[vids])
        if m.c is not None:
            Cc.append(m.c[vids])
        UV.append(np.stack([a - a0, b - b0], 1))
        F.append(inv.reshape(-1, 3) + off)
        off += len(vids)
    rects = np.array(rects)
    pad = pad_px / float(texels)
    lo, hi = 1e-6, 10.0
    for _ in range(40):                                  # binary search the largest common scale that packs
        s = (lo + hi) / 2
        if _shelf(rects * s, pad) is not None:
            lo = s
        else:
            hi = s
    pos = _shelf(rects * lo, pad)
    for k in range(len(UV)):
        UV[k] = UV[k] * lo + pos[k]
    out = Mesh(np.vstack(V), np.vstack(F), np.vstack(UV), np.vstack(N), np.vstack(Cc) if Cc else None)
    out.texel_density = lo * texels
    out.charts = len(rects)
    return out


def _shelf(sizes, pad):
    """Shelf packing of (w,h) rectangles into the unit square; returns lower-left positions or None if they do not fit."""
    order = np.argsort(-sizes[:, 1])
    pos = np.zeros_like(sizes)
    x = y = pad
    row_h = 0.0
    for i in order:
        w, h = sizes[i]
        if w + 2 * pad > 1 or h + 2 * pad > 1:
            return None
        if x + w + pad > 1:
            x = pad
            y += row_h + pad
            row_h = 0.0
        if y + h + pad > 1:
            return None
        pos[i] = (x, y)
        x += w + pad
        row_h = max(row_h, h)
    return pos


# ================================================================================================ budget
def budget(meshes, textures=()):
    """Report string: triangles, vertices, textures against the budgets in NIF_NOTES.md."""
    if not isinstance(meshes, (list, tuple)):
        meshes = [meshes]
    t = sum(m.ntri for m in meshes)
    v = sum(m.nvert for m in meshes)
    lo, hi = BUDGET_TRIS
    verdict = 'within the aim' if t <= hi else 'OVER the aim of %d - justify it or simplify' % hi
    s = '%d triangles, %d vertices in %d part(s): %s (%d-%d)' % (t, v, len(meshes), verdict, lo, hi)
    big = [m.nvert for m in meshes if m.nvert > 65535]
    if big:
        s += '; a part has more than 65535 vertices (16-bit indices): split it'
    for tx in textures:
        s += '; texture %s' % (tx,)
    return s
