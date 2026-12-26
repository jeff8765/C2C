"""Horizons round 6 "Atlas", batch AS: the 18 natural wonders of the Solar System (painter "space").

One scene function per wonder: in splash mode the 720 x 480 discovery painting (fin(cv), the wonder inside the central
480 x 480 square), in icon mode the 64 px button (fin(cv, 'jade')).

The paintings are rendered with a small ray caster written for this module: a camera, a planet as a sphere of its
true radius in km with an exaggerated height field (grids sampled bilinearly) marched per pixel, hard sun shadows,
an optional scattering atmosphere, screen-space sky bodies (Earth, Jupiter, Saturn, Neptune, Uranus) and a signed
distance tracer for the two small bodies (Halley, Arrokoth). Colours are painted per pixel from the hit position.
All module-level code is cheap; every scene is deterministic (fixed seeds).
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P

F = np.float64


# ============================================================== small maths
def nrm(v):
    v = np.asarray(v, F)
    return v / np.linalg.norm(v)


def sstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def cc(c):
    """colour -> float array (3,) or pass an array through."""
    if isinstance(c, np.ndarray):
        return c
    return C(c).astype(F)


def cmix(a, b, t):
    """mix two colours / colour arrays with a weight array t (broadcast to ...x3)."""
    a, b = cc(a), cc(b)
    t = np.asarray(t, F)[..., None]
    return a * (1 - t) + b * t


def dirv(az, el):
    """unit vector from azimuth (deg, 0 = +y 'north/forward', 90 = +x 'east/right') and elevation (deg)."""
    a, e = math.radians(az), math.radians(el)
    return nrm((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))


# ============================================================== noise at arbitrary points
def _h2(ix, iy, seed):
    h = (ix * 374761393 + iy * 668265263 + (seed * 2246822519 & 0xffffffff)) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    h = h ^ (h >> 16)
    return (h & 0xffffff).astype(F) / float(0xffffff)


def _h3(ix, iy, iz, seed):
    h = (ix * 374761393 + iy * 668265263 + iz * 1440662683 + (seed * 2246822519 & 0xffffffff)) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    h = h ^ (h >> 16)
    return (h & 0xffffff).astype(F) / float(0xffffff)


_NT = {}
_K2, _K3 = 3.0, 2.5          # lattice cells per noise unit in the blurred random tables


def _tab(dim):
    t = _NT.get(dim)
    if t is None:
        n = 512 if dim == 2 else 96
        g = np.random.default_rng(424242 + dim).random((n,) * dim)
        g = ndi.gaussian_filter(g, 1.25 if dim == 2 else 1.0, mode='wrap')
        g = (g - g.mean()) / g.std() * 0.2 + 0.5
        _NT[dim] = g
        t = g
    return t


def vn2(x, y, seed=0):
    """smooth noise ~0..1 (mean 0.5) at points x, y (any shape); feature size ~1 unit. Period 170 units."""
    ox = (seed * 61.37) % 512.0; oy = (seed * 23.71) % 512.0
    x, y = np.broadcast_arrays(np.asarray(x, F), np.asarray(y, F))
    c = np.stack([y * _K2 + oy, x * _K2 + ox])
    return ndi.map_coordinates(_tab(2), c, order=1, mode='grid-wrap')


def vn3(x, y, z, seed=0):
    o = (seed * 7.31) % 96.0
    x, y, z = np.broadcast_arrays(np.asarray(x, F), np.asarray(y, F), np.asarray(z, F))
    c = np.stack([z * _K3 + o, y * _K3 + o * 1.7, x * _K3 + o * 2.3])
    return ndi.map_coordinates(_tab(3), c, order=1, mode='grid-wrap')


_ROT = [(math.cos(a), math.sin(a)) for a in (0.0, 0.61, 1.27, 2.03, 2.71, 3.49, 4.11, 4.93)]


def fbm2(x, y, oct=4, seed=0, lac=2.03, gain=0.5):
    tot, amp, s, out = 0.0, 1.0, 1.0, 0.0
    x = np.asarray(x, F); y = np.asarray(y, F)
    for i in range(oct):
        ca, sa = _ROT[i % 8]
        out = out + amp * vn2((x * ca - y * sa) * s, (x * sa + y * ca) * s, seed + 17 * i)
        tot += amp; amp *= gain; s *= lac
    return (out / tot - 0.5) * (1.0 + 0.25 * (oct - 1)) + 0.5


def fbm3(x, y, z, oct=4, seed=0, lac=2.03, gain=0.5):
    tot, amp, s, out = 0.0, 1.0, 1.0, 0.0
    for i in range(oct):
        out = out + amp * vn3(x * s, y * s, z * s, seed + 17 * i)
        tot += amp; amp *= gain; s *= lac
    return (out / tot - 0.5) * (1.0 + 0.25 * (oct - 1)) + 0.5


def worley2(x, y, seed=0, jitter=0.9, centres=False):
    """-> F1 distance, F2 distance, cell id hash (0..1) of the nearest feature point (cells of size 1)
    [, x and y of that feature point]."""
    x = np.asarray(x, F); y = np.asarray(y, F)
    ix, iy = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
    f1 = np.full(x.shape, 9.0); f2 = np.full(x.shape, 9.0); idv = np.zeros(x.shape)
    fx = np.zeros(x.shape); fy = np.zeros(x.shape)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            cx, cy = ix + dx, iy + dy
            px = cx + 0.5 + (_h2(cx, cy, seed) - 0.5) * jitter
            py = cy + 0.5 + (_h2(cx, cy, seed + 1) - 0.5) * jitter
            d = np.hypot(x - px, y - py)
            hid = _h2(cx, cy, seed + 2)
            closer = d < f1
            f2 = np.where(closer, f1, np.minimum(f2, d))
            idv = np.where(closer, hid, idv)
            if centres:
                fx = np.where(closer, px, fx); fy = np.where(closer, py, fy)
            f1 = np.where(closer, d, f1)
    if centres:
        return f1, f2, idv, fx, fy
    return f1, f2, idv


def worley3(x, y, z, seed=0, jitter=0.9):
    """-> F1 distance and nearest cell hash for 3D points."""
    ix, iy, iz = [np.floor(a).astype(np.int64) for a in (x, y, z)]
    f1 = np.full(np.shape(x), 9.0); idv = np.zeros(np.shape(x))
    for dz in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                cx, cy, cz = ix + dx, iy + dy, iz + dz
                px = cx + 0.5 + (_h3(cx, cy, cz, seed) - 0.5) * jitter
                py = cy + 0.5 + (_h3(cx, cy, cz, seed + 1) - 0.5) * jitter
                pz = cz + 0.5 + (_h3(cx, cy, cz, seed + 2) - 0.5) * jitter
                d = np.sqrt((x - px) ** 2 + (y - py) ** 2 + (z - pz) ** 2)
                closer = d < f1
                idv = np.where(closer, _h3(cx, cy, cz, seed + 3), idv)
                f1 = np.where(closer, d, f1)
    return f1, idv


# ============================================================== camera
class Cam:
    """Pinhole camera. f = focal length in picture heights; the look point lands on screen (xc, yc)."""

    def __init__(self, pos, look, f=1.3, yc=0.5, xc=0.5, up=(0, 0, 1)):
        self.pos = np.asarray(pos, F)
        self.fw = nrm(np.asarray(look, F) - self.pos)
        self.r = nrm(np.cross(self.fw, up))
        self.u = np.cross(self.r, self.fw)
        self.f, self.yc, self.xc = f, yc, xc

    def rays(self):
        sx = (XN.astype(F) - self.xc) / self.f
        sy = -(YN.astype(F) - self.yc) / self.f
        d = self.fw[None, None, :] + sx[..., None] * self.r + sy[..., None] * self.u
        return d / np.linalg.norm(d, axis=-1, keepdims=True)

    def project(self, P):
        """world points (...,3) -> screen x, y, depth."""
        v = np.asarray(P, F) - self.pos
        z = v @ self.fw
        return self.xc + self.f * (v @ self.r) / z, self.yc - self.f * (v @ self.u) / z, z

    def dir_screen(self, d):
        """screen position of a direction at infinity (sun, sky body)."""
        d = nrm(d)
        z = d @ self.fw
        return self.xc + self.f * (d @ self.r) / z, self.yc - self.f * (d @ self.u) / z


# ============================================================== height maps
class HMap:
    """Height grid over a u/v domain (km), sampled bilinearly; wrap=True tiles it."""

    def __init__(self, fn, u0, u1, v0, v1, n=1024, wrap=False):
        self.wrap = wrap
        nu, nv = (n, n) if np.isscalar(n) else n
        if wrap:
            us = np.linspace(u0, u1, nu, endpoint=False); vs = np.linspace(v0, v1, nv, endpoint=False)
            self.du, self.dv = (u1 - u0) / nu, (v1 - v0) / nv
        else:
            us = np.linspace(u0, u1, nu); vs = np.linspace(v0, v1, nv)
            self.du, self.dv = (u1 - u0) / (nu - 1), (v1 - v0) / (nv - 1)
        self.u0, self.v0 = u0, v0
        uu, vv = np.meshgrid(us, vs)
        self.g = np.asarray(fn(uu, vv), F)
        gv, gu = np.gradient(self.g, self.dv, self.du)
        self.gu, self.gv = gu, gv
        self.mode = 'grid-wrap' if wrap else 'nearest'

    def _c(self, u, v):
        return np.stack([(v - self.v0) / self.dv, (u - self.u0) / self.du])

    def h(self, u, v):
        return ndi.map_coordinates(self.g, self._c(u, v), order=1, mode=self.mode)

    def grad(self, u, v):
        c = self._c(u, v)
        return (ndi.map_coordinates(self.gu, c, order=1, mode=self.mode),
                ndi.map_coordinates(self.gv, c, order=1, mode=self.mode))


class Terrain:
    """A sphere of radius R (km) whose top point is the origin (centre at (0, 0, -R)), plus the sum of height maps,
    addressed by Lambert azimuthal equal-area coordinates u (east, +x) and v (north, +y) around the origin
    (true km near the origin, about 5 % stretched 35 degrees away)."""

    def __init__(self, R, maps, hlo, hhi):
        self.R, self.maps, self.hlo, self.hhi = float(R), maps, hlo, hhi
        self.c = np.array([0.0, 0.0, -float(R)])

    def geo(self, P):
        qx, qy, qz = P[..., 0], P[..., 1], P[..., 2] + self.R
        rr = np.sqrt(qx * qx + qy * qy + qz * qz)
        inv = 1.0 / rr
        nz = qz * inv
        k = self.R * np.sqrt(2.0 / np.maximum(1.0 + nz, 1e-9)) * inv
        return rr - self.R, k * qx, k * qy, None

    def normal(self, P):
        q = P - self.c
        return q / np.sqrt((q * q).sum(-1))[..., None]

    def h(self, u, v):
        out = 0.0
        for m in self.maps:
            out = out + m.h(u, v)
        return out

    def grad(self, u, v):
        gu, gv = 0.0, 0.0
        for m in self.maps:
            a, b = m.grad(u, v)
            gu = gu + a; gv = gv + b
        return gu, gv


def _interval(O, D, c, Rs):
    oc = O - c
    b = D @ oc
    q = oc @ oc - Rs * Rs
    disc = b * b - q
    ok = disc >= 0
    sq = np.sqrt(np.maximum(disc, 0))
    return -b - sq, -b + sq, ok


def trace(cam, T, n=120, power=1.0, refine=6, rays=None):
    """March every pixel ray against the terrain. Returns a dict of full-canvas arrays."""
    Dg = cam.rays() if rays is None else rays
    Hh, Ww = Dg.shape[:2]
    D = Dg.reshape(-1, 3)
    O = cam.pos
    N = D.shape[0]
    t0, t1, ok_o = _interval(O, D, T.c, T.R + T.hhi)
    i0, i1, ok_i = _interval(O, D, T.c, T.R + T.hlo)
    ts = np.maximum(t0, 0.0)
    te = np.where(ok_i & (i0 > 0), i0, t1)
    act = np.where(ok_o & (t1 > 0))[0]
    thit = np.full(N, np.inf)
    tprev = ts[act].copy()
    for k in range(1, n + 1):
        if not len(act):
            break
        s = (k / float(n)) ** power
        t = ts[act] + (te[act] - ts[act]) * s
        P = O + t[:, None] * D[act]
        alt, u, v, _ = T.geo(P)
        hit = alt <= T.h(u, v)
        if hit.any():
            idx = act[hit]
            a, b = tprev[hit], t[hit]
            Di = D[idx]
            for _ in range(refine):
                m = 0.5 * (a + b)
                altm, um, vm, _ = T.geo(O + m[:, None] * Di)
                ins = altm <= T.h(um, vm)
                b = np.where(ins, m, b)
                a = np.where(ins, a, m)
            thit[idx] = b
            act = act[~hit]
            tprev = t[~hit]
        else:
            tprev = t
    hitm = np.isfinite(thit)
    tt = np.where(hitm, thit, 0.0)
    P = O + tt[:, None] * D
    alt, u, v, _ = T.geo(P)
    Ns = T.normal(P)
    gu, gv = T.grad(u, v)
    ex = np.array([1.0, 0, 0]); ey = np.array([0, 1.0, 0])
    eu = ex - (Ns @ ex)[:, None] * Ns
    eu /= np.maximum(np.linalg.norm(eu, axis=1, keepdims=True), 1e-9)
    ev = ey - (Ns @ ey)[:, None] * Ns
    ev /= np.maximum(np.linalg.norm(ev, axis=1, keepdims=True), 1e-9)
    nn = Ns - gu[:, None] * eu - gv[:, None] * ev
    nn /= np.linalg.norm(nn, axis=1, keepdims=True)
    G = dict(hit=hitm.reshape(Hh, Ww), t=np.where(hitm, thit, np.inf).reshape(Hh, Ww),
             P=P.reshape(Hh, Ww, 3), alt=alt.reshape(Hh, Ww), u=u.reshape(Hh, Ww), v=v.reshape(Hh, Ww),
             Ns=Ns.reshape(Hh, Ww, 3), n=nn.reshape(Hh, Ww, 3), D=Dg, T=T, cam=cam,
             gu=gu.reshape(Hh, Ww), gv=gv.reshape(Hh, Ww))
    return G


def shadows(G, L, n=32, maxd=None, eps=None):
    """1 = sunlit, 0 = in the shadow of the terrain (hard shadows), for every hit pixel."""
    T = G['T']
    hit = G['hit']
    idx = np.where(hit.ravel())[0]
    P = G['P'].reshape(-1, 3)[idx]
    L = nrm(L)
    # distance to leave the R + hhi shell along L from each point
    q = P - T.c
    b = q @ L
    cq = (q * q).sum(1) - (T.R + T.hhi) ** 2
    dexit = -b + np.sqrt(np.maximum(b * b - cq, 0))
    if maxd is not None:
        dexit = np.minimum(dexit, maxd)
    if eps is None:
        eps = 0.004 * (T.hhi - T.hlo)
    lit = np.ones(len(idx))
    alive = np.arange(len(idx))
    for k in range(1, n + 1):
        if not len(alive):
            break
        s = dexit[alive] * (k / float(n)) ** 1.8 + 1e-3
        Q = P[alive] + s[:, None] * L
        alt, u, v, _ = T.geo(Q)
        occ = alt < T.h(u, v) - eps
        lit[alive[occ]] = 0.0
        alive = alive[~occ]
    out = np.ones(hit.size)
    out[idx] = lit
    return out.reshape(hit.shape)


def lambert(G, L):
    return np.clip((G['n'] * nrm(L)).sum(-1), 0, 1)


def optical(G, R, top, Hs, n=40, c=None, base=0.0):
    """Integrated density along every pixel ray inside the shell R + top (km), up to the hit: exp(-(alt - base) / Hs)
    for Hs > 0, a gaussian layer centred on base with half-width -Hs for Hs < 0."""
    cam = G['cam']
    D = G['D'].reshape(-1, 3)
    O = cam.pos
    c = np.array([0.0, 0.0, -float(R)]) if c is None else c
    t0, t1, ok = _interval(O, D, c, R + top)
    ts = np.maximum(t0, 0)
    te = np.minimum(t1, G['t'].ravel())
    te = np.where(ok, te, ts)
    L = np.maximum(te - ts, 0)
    tau = np.zeros(len(D))
    for k in range(n):
        t = ts + L * (k + 0.5) / n
        P = O + t[:, None] * D
        alt = np.sqrt(((P - c) ** 2).sum(1)) - R
        if Hs > 0:
            tau += np.exp(-(np.maximum(alt, 0) - base) / Hs) * L / n
        else:
            tau += np.exp(-((alt - base) / Hs) ** 2) * L / n
    return tau.reshape(G['hit'].shape)


def horizon_y(G):
    """per screen column: the first row (normalised y) that hits the ground (1.0 if none)."""
    hit = G['hit']
    has = hit.any(0)
    first = np.argmax(hit, 0)
    y = np.where(has, first / float(U - 1), 1.0)
    return y


def put(cv, G, rgb):
    """composite ground colour over the canvas where rays hit."""
    m = G['hit'][..., None]
    cv.img = np.where(m, np.clip(rgb, 0, 1), cv.img).astype(np.float32)


class _Flat:
    def h(self, u, v):
        return np.zeros(np.shape(u))

    def grad(self, u, v):
        z = np.zeros(np.shape(u))
        return z, z


def sphere_hit(cam, R):
    """A smooth sphere of radius R (top point at the origin): same dict as trace(), no marching."""
    T = Terrain(R, [_Flat()], 0.0, 0.0)
    Dg = cam.rays()
    D = Dg.reshape(-1, 3)
    t0, t1, ok = _interval(cam.pos, D, T.c, R)
    hitm = ok & (t0 > 0)
    tt = np.where(hitm, t0, 0.0)
    P = cam.pos + tt[:, None] * D
    alt, u, v, _ = T.geo(P)
    Ns = T.normal(P)
    sh = Dg.shape[:2]
    return dict(hit=hitm.reshape(sh), t=np.where(hitm, t0, np.inf).reshape(sh), P=P.reshape(sh + (3,)),
                alt=np.zeros(sh), u=u.reshape(sh), v=v.reshape(sh), Ns=Ns.reshape(sh + (3,)), n=Ns.reshape(sh + (3,)),
                D=Dg, T=T, cam=cam, gu=np.zeros(sh), gv=np.zeros(sh))


def airlight(cv, G, R, layers, sun_screen=None):
    """Scattering atmosphere over everything already on the canvas.
    layers: [(top_km, scale_height_km, base_km, density, colour), ...] -> transmittance + in-scatter per pixel."""
    img = cv.img.astype(F)
    for (top, Hs, base, k, col) in layers:
        tau = optical(G, R, top, Hs, base=base) * k
        tr = np.exp(-tau)[..., None]
        colr = cc(col) if not callable(col) else col(G)
        img = img * tr + colr * (1 - tr)
    cv.img = np.clip(img, 0, 1).astype(np.float32)


def view_light(cam, L):
    """world light direction -> view space (x right, y up, z towards the viewer) for orb()."""
    L = nrm(L)
    return (L @ cam.r, L @ cam.u, -(L @ cam.fw))


# ============================================================== sky
def starfield(cv, n=260, seed=1, bright=1.0, region=None, big=0.04):
    rng = np.random.default_rng(seed)
    k = int(n * (XMAX - XMIN))
    xs = rng.random(k) * (W - 1); ys = rng.random(k) * (H - 1)
    b = (0.25 + 0.75 * rng.random(k) ** 2.5) * bright
    tints = np.array([(1.0, 0.97, 0.92), (0.85, 0.92, 1.0), (1.0, 0.88, 0.76)])
    ti = tints[rng.integers(0, 3, k)]
    s = max(0.55, 0.9 * U / 960.0)
    acc = np.zeros((H, W, 3))
    np.add.at(acc, (ys.astype(int), xs.astype(int)), ti * b[:, None])
    acc = np.stack([ndi.gaussian_filter(acc[..., i], s) for i in range(3)], -1) * (2 * math.pi * s * s)
    sel = rng.random(k) < big
    if sel.any():
        acc2 = np.zeros((H, W, 3))
        np.add.at(acc2, (ys[sel].astype(int), xs[sel].astype(int)), ti[sel] * b[sel, None])
        s2 = s * 2.2
        acc += np.stack([ndi.gaussian_filter(acc2[..., i], s2) for i in range(3)], -1) * (2 * math.pi * s2 * s2) * 0.8
    if region is not None:
        acc *= region[..., None]
    cv.img = (1 - (1 - cv.img) * (1 - np.clip(acc, 0, 1))).astype(np.float32)


def sunburst(cv, x, y, r, col='#fffaf0', glare='#ffe2a8', halo=6.0, strength=1.0, spikes=0.0, nsp=4):
    d = np.sqrt((XN - x) ** 2 + (YN - y) ** 2)
    cv.add(glare, np.clip(1 - d / (r * halo * 2.5), 0, 1) ** 2.6 * 0.55 * strength)
    cv.add(col, np.clip(1 - d / (r * halo), 0, 1) ** 2.2 * strength)
    if spikes:
        ang = np.arctan2(YN - y, XN - x)
        sp = np.clip(np.cos(ang * nsp) , 0, 1) ** 60 * np.clip(1 - d / (r * halo * 4), 0, 1) ** 2
        cv.add(col, sp * spikes)
    cv.over(col, ell(x, y, r, soft=1.5))


def orb(cv, cx, cy, r, L, tex, pole=(0, 1, 0), amb=0.0, limb=0.35, atmo=None, atmo_w=0.04, atmo_s=0.8,
        spin=0.0, night=None, disc_soft=1.2, ret=False):
    """A sphere in screen space. L = light direction in view space (x right, y up, z towards the viewer).
    tex(lat, lon, nb) -> rgb (H, W, 3) where nb = (x, y, z) body-frame unit normal (z = pole)."""
    disc = ell(cx, cy, r, soft=disc_soft)
    nx = (XN.astype(F) - cx) / r
    ny = -(YN.astype(F) - cy) / r
    nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
    p = nrm(pole)
    e1 = np.cross(p, (0, 0, 1.0))
    if np.linalg.norm(e1) < 1e-6:
        e1 = np.array([1.0, 0, 0])
    e1 = nrm(e1)
    e2 = np.cross(p, e1)
    bx = nx * e1[0] + ny * e1[1] + nz * e1[2]
    by = nx * e2[0] + ny * e2[1] + nz * e2[2]
    bz = nx * p[0] + ny * p[1] + nz * p[2]
    ca, sa = math.cos(spin), math.sin(spin)
    bx, by = bx * ca - by * sa, bx * sa + by * ca
    lat = np.arcsin(np.clip(bz, -1, 1))
    lon = np.arctan2(by, bx)
    rgb = tex(lat, lon, (bx, by, bz)) if callable(tex) else np.broadcast_to(cc(tex), (H, W, 3))
    L = nrm(L)
    lam = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    shade = lam * (1 - limb + limb * nz) + amb
    img = rgb * shade[..., None]
    if night is not None:
        img = img + cc(night) * (1 - sstep(0.0, 0.08, lam))[..., None] * nz[..., None] * 0.0
    if atmo is not None:
        rim = np.clip(blur(disc, atmo_w * 0.35) - ell(cx, cy, r * (1 - atmo_w * 0.3), soft=8.0), 0, 1)
        out = np.clip(blur(disc, atmo_w * 0.5) * 1.6, 0, 1) - disc
        lit_side = np.clip((nx * L[0] + ny * L[1]) / np.maximum(np.hypot(nx, ny), 1e-6) * 0.8 + 0.4, 0, 1)
        cv.add(atmo, np.clip(out, 0, 1) * lit_side * atmo_s * 0.6)
        img = img + cc(atmo) * (rim * lit_side * atmo_s)[..., None] * 0.6
    cv.over(np.clip(img, 0, 1), disc)
    if ret:
        return disc, (nx, ny, nz), lam, (lat, lon)
    return disc


def bands_tex(stops, warp=0.0, seed=0, scale=6.0, streak=0.0):
    """latitude bands texture: stops = [(lat_deg, colour), ...] ascending."""
    las = np.array([s[0] for s in stops], F)
    cols = np.array([cc(s[1]) for s in stops], F)

    def tex(lat, lon, nb):
        la = np.degrees(lat)
        if warp:
            la = la + (fbm3(nb[0] * scale, nb[1] * scale, nb[2] * scale * 3, 3, seed) - 0.5) * warp
        out = np.zeros(lat.shape + (3,))
        for i in range(3):
            out[..., i] = np.interp(la, las, cols[:, i])
        if streak:
            s = fbm3(nb[0] * 3, nb[1] * 3, nb[2] * 40, 3, seed + 5)
            out = out * (1 + (s - 0.5)[..., None] * streak)
        return out
    return tex


# ============================================================== reusable bodies
def jupiter_tex(seed=3, grs=True, pale=0.0):
    stops = [(-90, '#9a8670'), (-60, '#b8a07e'), (-42, '#d8c4a0'), (-34, '#a8805a'), (-27, '#efe2c8'),
             (-18, '#c98e5e'), (-8, '#b4703f'), (-3, '#f3e6cc'), (6, '#eadbbd'), (10, '#a8683c'),
             (18, '#c08050'), (23, '#f0e2c6'), (30, '#b98a5e'), (38, '#e6d6b8'), (55, '#bca486'), (90, '#9a8670')]
    base = bands_tex(stops, warp=5.0, seed=seed, scale=5.0, streak=0.25)

    def tex(lat, lon, nb):
        out = base(lat, lon, nb)
        if grs:
            la, lo = np.degrees(lat), np.degrees(lon)
            e = ((lo - 20) / 13.0) ** 2 + ((la + 22) / 6.5) ** 2
            out = cmix(out, '#f2e4cc', np.exp(-((np.sqrt(e) - 1.15) / 0.18) ** 2) * 0.7)
            out = cmix(out, '#c4593a', sstep(1.0, 0.55, np.sqrt(e)))
        if pale:
            out = cmix(out, '#f4ead8', np.full(lat.shape, pale))
        return out
    return tex


def earth_tex(seed=7):
    def tex(lat, lon, nb):
        x, y, z = nb
        land = fbm3(x * 1.7, y * 1.7, z * 1.7, 5, seed)
        lm = sstep(0.53, 0.58, land) * (np.abs(np.degrees(lat)) < 72)
        out = cmix('#1d56a8', cmix('#5e8a46', '#b89a62', sstep(0.6, 0.7, land)), lm)
        cl = fbm3(x * 3.5 + 7, y * 6, z * 3.5, 5, seed + 9)
        cm = sstep(0.5, 0.66, cl)
        ice = sstep(68, 75, np.abs(np.degrees(lat)))
        out = cmix(out, '#f4f8fc', np.maximum(cm * 0.9, ice))
        return out
    return tex


# ============================================================== crater helpers (grids)
def crater_h(r, R, depth, rim, floor=0.3, peak=0.0, terr=0, fresh=1.0):
    """radial crater profile in km. r distance, R radius."""
    x = r / R
    bowl = -depth + (depth + rim) * sstep(floor, 1.0, x) ** (1.6 if fresh else 1.0)
    if terr:
        s = sstep(floor, 1.0, x)
        st = s + 0.035 * np.sin(2 * math.pi * terr * s) * (x < 1)
        bowl = -depth + (depth + rim) * np.clip(st, 0, 1) ** 1.4
    out = np.where(x < 1, bowl, rim * np.exp(-(x - 1) * 2.6 / max(fresh, 0.3)) * (1 + 0.0 * x))
    if peak:
        out = out + peak * np.exp(-(x / 0.12) ** 2)
    return out


def crater_field(uu, vv, rng, n, rmin, rmax, period=None, depth_k=0.2, rim_k=0.05, fresh=(0.3, 1.0), avoid=None):
    """Stamp n random craters (power-law radii) into a regular meshgrid; each crater only touches its own window."""
    out = np.zeros_like(uu)
    us, vs = uu[0], vv[:, 0]
    u0, u1 = us[0], us[-1]; v0, v1 = vs[0], vs[-1]
    offs = [-period, 0.0, period] if period else [0.0]
    for _ in range(n):
        R = rmin * (rmax / rmin) ** (rng.random() ** 2.2)
        x, y = u0 + (u1 - u0) * rng.random(), v0 + (v1 - v0) * rng.random()
        f = fresh[0] + (fresh[1] - fresh[0]) * rng.random()
        if avoid is not None and avoid(x, y, R):
            continue
        reach = R * 3.5
        for ox in offs:
            for oy in offs:
                cx, cy = x + ox, y + oy
                i0, i1 = np.searchsorted(us, cx - reach), np.searchsorted(us, cx + reach)
                j0, j1 = np.searchsorted(vs, cy - reach), np.searchsorted(vs, cy + reach)
                if i1 <= i0 or j1 <= j0:
                    continue
                r = np.hypot(uu[j0:j1, i0:i1] - cx, vv[j0:j1, i0:i1] - cy)
                out[j0:j1, i0:i1] += crater_h(r, R, R * depth_k * f, R * rim_k * f, floor=0.25, fresh=f)
    return out


# ============================================================== 1. Tycho
def hz_nw_tycho():
    if MODE == 'icon':
        return icon_tycho()
    cv = Canvas(60101)
    R = 1737.0
    Rc = 42.5
    EX = 1.6
    rng = np.random.default_rng(11)

    def feature(uu, vv):
        r = np.hypot(uu, vv)
        ph = np.arctan2(vv, uu)
        Rv = Rc * (1 + 0.035 * np.cos(6 * ph + 0.7) + 0.03 * (fbm2(np.cos(ph) * 3, np.sin(ph) * 3, 3, 4) - 0.5))
        x = r / Rv
        depth, rim = 4.6 * EX, 1.5 * EX
        s = sstep(0.42, 1.0, x)
        sw = s + 0.06 * (fbm2(uu / 9.0, vv / 9.0, 2, 24) - 0.5)
        st = np.clip(s + 0.032 * np.sin(2 * math.pi * 2.6 * sw), 0, 1)
        wall = -depth + (depth + rim) * st ** 1.5
        h = np.where(x < 1, wall, rim * np.exp(-(x - 1) * 3.2))
        # slumped, gullied walls
        h += (fbm2(uu / 2.5, vv / 2.5, 3, 25) - 0.5) * 1.4 * sstep(0.45, 0.6, x) * (x < 1.02)
        # floor hummocks
        h += (fbm2(uu / 4.0, vv / 4.0, 3, 21) - 0.5) * 0.9 * (x < 0.5)
        # central peaks
        for (px, py, ph_, pw) in ((-2.0, 1.0, 2.6, 4.5), (3.0, -1.5, 2.0, 3.5), (0.5, -3.5, 1.6, 3.0)):
            h += ph_ * EX * np.exp(-(((uu - px) ** 2 + (vv - py) ** 2) / pw ** 2))
        # hummocky ejecta
        h += (fbm2(uu / 5.0, vv / 5.0, 3, 23) - 0.5) * 0.6 * np.exp(-np.maximum(x - 1, 0) * 1.5) * (x > 0.95)
        return h

    def highland(uu, vv):
        h = (fbm2(uu / 60.0, vv / 60.0, 5, 31) - 0.5) * 3.0
        h += crater_field(uu, vv, rng, 320, 1.2, 30.0, period=700.0, depth_k=0.22, rim_k=0.05, fresh=(0.2, 0.9),
                          avoid=lambda x, y, r: math.hypot(x, y) < 70 + r)
        return h
    def detail(uu, vv):
        h = (fbm2(uu / 1.5, vv / 1.5, 3, 37) - 0.5) * 0.18
        h += crater_field(uu, vv, np.random.default_rng(38), 260, 0.25, 2.5, period=60.0, depth_k=0.2, rim_k=0.05,
                          fresh=(0.3, 1.0))
        return h
    mf = HMap(feature, -110, 110, -110, 110, n=1024)
    mb = HMap(highland, -350, 350, -350, 350, n=1024, wrap=True)
    md = HMap(detail, -30, 30, -30, 30, n=1024, wrap=True)
    T = Terrain(R, [mf, mb, md], -9.6, 7.6)
    cam = Cam((-12, -128, 66), (0, 4, -5), f=1.3, yc=0.64)
    G = trace(cam, T)
    L = dirv(75, 17)
    sh = shadows(G, L)
    lam = lambert(G, L)
    u, v = G['u'], G['v']
    r = np.hypot(u, v)
    ph = np.arctan2(v, u)
    x = r / Rc
    # albedo
    hl = fbm2(u / 30.0, v / 30.0, 4, 41)
    alb = cmix('#8c8a85', '#a19f99', hl)
    # rays: bright straight streaks from the rim
    rays = np.zeros_like(u)
    rr = np.random.default_rng(5)
    for i in range(18):
        a0 = rr.random() * 2 * math.pi
        Lr = 250 + 650 * rr.random() ** 1.5
        wkm = 3.0 + 4.0 * rr.random()
        dang = np.angle(np.exp(1j * (ph - a0)))
        dperp = np.abs(dang) * r
        w = wkm + r * 0.018
        m = np.exp(-(dperp / w) ** 2) * (np.abs(dang) < 0.6) * sstep(1.05, 1.5, x) * np.clip(1 - r / Lr, 0, 1) ** 0.8
        brk = sstep(0.35, 0.6, fbm2(r / 18.0 + i * 13, dang * 30, 3, 50 + i))
        rays = np.maximum(rays, m * (0.55 + 0.45 * brk) * (0.6 + 0.4 * rr.random()))
    blanket = sstep(2.6, 1.3, x) * (x > 1.0) * (0.5 + 0.5 * fbm2(u / 8, v / 8, 3, 61))
    collar = np.exp(-((x - 1.15) / 0.11) ** 2) * (0.6 + 0.4 * fbm2(u / 5, v / 5, 3, 62))
    alb = cmix(alb, '#5c5a56', collar * 0.7)
    alb = cmix(alb, '#ecece6', np.clip(rays * 1.6 + blanket * 0.45, 0, 1))
    # crater: bright walls, grey floor, dark melt
    walls = sstep(0.42, 0.55, x) * (x < 1.03)
    flo = (x < 0.5)
    wtex = fbm2(u / 3, v / 3, 3, 72)
    alb = np.where((x < 1.03)[..., None], cmix(cmix('#73726f', '#83827f', fbm2(u / 6, v / 6, 3, 71)),
                                               cmix('#9c9b96', '#c4c4be', wtex), walls), alb)
    melt = sstep(0.52, 0.6, fbm2(u / 7.0, v / 7.0, 4, 73)) * flo * (r > 7)
    alb = cmix(alb, '#4b4946', melt * 0.85)
    peaks = sstep(0.6, 1.5, G['alt'] + 4.6 * EX) * (x < 0.3)
    alb = cmix(alb, '#cfcfca', np.clip(peaks, 0, 1) * 0.6)
    flat = L[2]
    light = np.clip(lam * sh / flat, 0, 4.0)
    light = np.where(light > 1, 1 + (light - 1) * 0.22, light)
    rgb = alb * (light[..., None] * 1.05 + 0.015)
    # sky
    cv.fill('#000000')
    starfield(cv, 220, seed=3, bright=0.8)
    # Earth: half-lit from the east (right), high in the north sky
    ex, ey = (0.74, 0.13) if WIDE else (0.76, 0.14)
    orb(cv, ex, ey, 0.06, (1.0, 0.08, -0.08), earth_tex(9), pole=(0.2, 1, 0.2), atmo='#7ab8ff', atmo_w=0.08, limb=0.2)
    put(cv, G, rgb)
    return fin(cv)


def icon_tycho():
    cv = Canvas(60102)
    cv.fill(rgrad(0.5, 0.5, 0.75, '#8e8c88', '#5a5956'))
    n = noise(cv.rng, 14, 3)
    cv.img = np.clip(cv.img * (0.88 + 0.24 * n[..., None]), 0, 1)
    cx, cy = 0.5, 0.52
    ang = np.arctan2(YN - cy, XN - cx)
    d = np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2)
    m = Z()
    rr = np.random.default_rng(3)
    for i in range(12):
        a0 = i * 2 * math.pi / 12 + rr.random() * 0.3
        da = np.angle(np.exp(1j * (ang - a0)))
        w = 0.012 + 0.004 * rr.random() + d * 0.02
        Ln = 0.32 + 0.14 * rr.random()
        m = np.maximum(m, np.exp(-((da * d) / w) ** 2) * (np.abs(da) < 0.5) * np.clip(1 - d / Ln, 0, 1) ** 0.7)
    m *= sstep(0.24, 0.29, d)
    cv.add('#f4f4ee', m * 0.95)
    cv.add('#e8e8e2', sstep(0.4, 0.27, d) * 0.25)
    # crater bowl: rim ring + shadowed interior
    rim = ell(cx, cy, 0.27, 0.255)
    cv.shape(rim, '#d6d6d0', bevel=0.06, gloss=0.3, shadow=0.4, outline=0.5)
    bowl = ell(cx, cy + 0.01, 0.21, 0.195)
    cv.shape(bowl, '#7a7976', bevel=0.08, depth=-1.4, gloss=0.0, shadow=0, outline=0.4)
    shd = sub(bowl, ell(cx + 0.07, cy + 0.04, 0.2, 0.19, soft=2))
    cv.mul(shd, 0.78)
    pk = poly([(cx - 0.05, cy + 0.035), (cx - 0.012, cy - 0.025), (cx + 0.008, cy - 0.006), (cx + 0.024, cy - 0.022),
               (cx + 0.055, cy + 0.035)])
    cv.shape(pk, '#b8b8b2', bevel=0.015, gloss=0.3, shadow=0.5, outline=0.5, ow=0.007)
    return fin(cv, 'jade')


def sunlight(G, L, sh=None, flat=None, knee=0.25, amb=0.0):
    """Lambert light normalised so that level ground at the reference sun height reads at its albedo (1.0)."""
    lam = lambert(G, L)
    if sh is not None:
        lam = lam * sh
    flat = max(L[2], 0.12) if flat is None else flat
    l = lam / flat
    l = np.where(l > 1, 1 + (l - 1) * knee, l)
    return l + amb


def strata(alt, period, seed, a='#6e4632', b='#be966e'):
    """horizontal layer colours by altitude (for canyon walls and scarps)."""
    s = 0.5 + 0.5 * np.sin(alt / period * 2 * math.pi + 3 * (vn2(alt / period * 0.7, 0.5, seed) - 0.5))
    s = sstep(0.35, 0.65, s)
    return cmix(a, b, s)


# ============================================================== 5. Olympus Mons
def hz_nw_olympus_mons():
    if MODE == 'icon':
        return icon_olympus()
    cv = Canvas(60113)
    R = 3390.0
    EX = 6.0
    pits = [(0, 0, 33, 3.2), (22, 13, 20, 2.4), (-20, 15, 17, 2.9), (-10, -21, 18, 2.1), (25, -15, 14, 2.7),
            (4, 29, 13, 2.3)]

    def volc(uu, vv):
        r = np.hypot(uu, vv)
        ph = np.arctan2(vv, uu)
        Rs = 285 * (1 + 0.035 * np.cos(3 * ph + 1.0) + 0.12 * (fbm2(np.cos(ph) * 2.2, np.sin(ph) * 2.2, 3, 5) - 0.5))
        x = r / Rs
        Hs, Ht = 6.5, 22.0
        dome = Hs + (Ht - Hs) * np.clip(1 - x ** 1.8, 0, 1) ** 1.1
        h = np.where(x < 1, dome, Hs * sstep(1.05, 1.0, x))
        h += (fbm2(uu / 14, vv / 14, 3, 7) - 0.5) * 1.6 * np.exp(-((x - 1.02) / 0.04) ** 2)
        rid = fbm2(np.cos(ph) * 90 + r / 300.0, np.sin(ph) * 90 + r / 45.0, 3, 9)
        h += (rid - 0.5) * 0.015 * (x < 1) * sstep(0.12, 0.35, x)
        pit = np.zeros_like(uu)
        for (cx, cy, rp, d) in pits:
            pit = np.maximum(pit, d * sstep(rp + 2.0, rp - 1.2, np.hypot(uu - cx, vv - cy)))
        h -= pit
        # aureole: lobed, grooved apron beyond the scarp to the north-west
        a = np.angle(np.exp(1j * (ph - 2.2)))
        reach = 1.9 + 0.35 * np.cos(4 * a) + 0.2 * (fbm2(ph * 3, 1.0, 2, 33) - 0.5)
        lobe = sstep(1.0, 1.1, x) * sstep(reach, reach - 0.15, x) * sstep(1.1, 0.6, np.abs(a))
        grooves = np.abs(np.sin(r / 7.0 + 4 * fbm2(uu / 60, vv / 60, 3, 35)))
        h += lobe * (0.6 + 0.9 * grooves) * 0.9
        return h * EX

    def plains(uu, vv):
        h = (fbm2(uu / 90.0, vv / 90.0, 4, 41) - 0.5) * 2.5
        h += crater_field(uu, vv, np.random.default_rng(42), 120, 3.0, 25.0, period=1600.0, depth_k=0.2,
                          rim_k=0.05, fresh=(0.3, 0.9), avoid=lambda x, y, r: math.hypot(x, y) < 700) * 1.5
        return h
    mv = HMap(volc, -700, 700, -700, 700, n=1280)
    mp = HMap(plains, -800, 800, -800, 800, n=1024, wrap=True)
    T = Terrain(R, [mv, mp], -25.0, 22 * EX + 4)
    cam = Cam((30, -760, 235), (0, 0, 60), f=0.92, yc=0.5)
    G = trace(cam, T, n=130)
    L = dirv(105, 15)
    sh = shadows(G, L)
    u, v, alt = G['u'], G['v'], G['alt']
    r = np.hypot(u, v)
    ph = np.arctan2(v, u)
    Rs = 285 * (1 + 0.035 * np.cos(3 * ph + 1.0) + 0.12 * (fbm2(np.cos(ph) * 2.2, np.sin(ph) * 2.2, 3, 5) - 0.5))
    x = r / Rs
    plain = cmix('#ad6238', '#be7444', fbm2(u / 50, v / 50, 4, 51))
    plain = cmix(plain, '#8f5236', sstep(0.55, 0.7, fbm2(u / 140, v / 140, 3, 52)) * 0.6)
    dome = cmix('#b96e46', '#c47a4c', fbm2(u / 30, v / 30, 3, 53))
    streak = sstep(0.5, 0.75, fbm2(np.cos(ph) * 14 + r / 300.0, np.sin(ph) * 14 + r / 60.0, 3, 54))
    dome = cmix(dome, '#9a6242', streak * 0.25 * sstep(0.2, 0.5, x))
    alb = np.where((x < 1.0)[..., None], dome, plain)
    slope = 1 - G['n'][..., 2]
    cliff = sstep(0.12, 0.3, slope) * sstep(0.85, 0.95, x) * sstep(1.12, 1.04, x)
    alb = cmix(alb, '#8c5537', cliff)
    pitm = np.zeros_like(u)
    for (cx, cy, rp, d) in pits:
        pitm = np.maximum(pitm, sstep(rp + 1.0, rp - 1.5, np.hypot(u - cx, v - cy)))
    alb = cmix(alb, '#5f4132', pitm)
    light = sunlight(G, L, sh, knee=0.3)
    rgb = alb * (light[..., None] * 1.0 + cc('#2a1610') * 0.25)
    cv.fill('#000000')
    starfield(cv, 160, seed=13, bright=0.7)
    put(cv, G, rgb)
    airlight(cv, G, R, [(140, 14.0, 0.0, 0.0060, '#e2a27c'), (170, -16.0, 100.0, 0.0016, '#c7dcf6')])
    return fin(cv)


# ============================================================== 6. Valles Marineris
def hz_nw_valles_marineris():
    if MODE == 'icon':
        return icon_valles()
    cv = Canvas(60114)
    R = 3390.0
    EX = 4.2

    def trench(uu, vv, vc, half, depth, u0, u1, seed, wig=10.0):
        edge = half * (1 + 0.36 * (fbm2(uu / 60.0, 3.3 + seed, 3, seed) - 0.5)) + 7 * (fbm2(uu / 7.0, vv / 7.0 + seed, 3, seed + 1) - 0.5)
        d = np.abs(vv - vc - wig * np.sin(uu / 170.0 + seed))
        prof = sstep(edge + 16, edge - 3, d)
        along = sstep(u0 - 50, u0 + 40, uu) * sstep(u1 + 50, u1 - 40, uu)
        return depth * prof * along

    def canyon(uu, vv):
        D = trench(uu, vv, 0, 64, 7.0, -980, 2600, 1)
        D = np.maximum(D, trench(uu, vv, 140, 40, 5.5, -420, 700, 3))
        D = np.maximum(D, trench(uu, vv, -100, 18, 4.0, -700, 200, 5, wig=6))
        f1, f2, _ = worley2(uu / 48.0, vv / 48.0, 9)
        maze = sstep(0.13, 0.05, f2 - f1) * sstep(-1250, -1150, uu) * sstep(-860, -960, uu) * sstep(260, 200, np.abs(vv))
        D = np.maximum(D, 4.2 * maze)
        h = -D
        # flat-topped layered mesa on the floor of the main trench
        mq = np.sqrt(((uu + 520) / 90.0) ** 2 + ((vv - 6 - 10 * np.sin(uu / 170.0 + 1)) / 17.0) ** 2)
        mm = sstep(1.0, 0.8, mq + (fbm2(uu / 12, vv / 12, 3, 13) - 0.5) * 0.3)
        h = np.maximum(h, -2.4 * mm - 7.0 * (1 - mm))
        # landslide fans spilling from the walls
        for (fu, side) in ((-700, 1), (-300, -1), (-120, 1), (-860, -1), (120, 1), (380, -1)):
            vc = 10 * np.sin(uu / 170.0 + 1)
            dv = (side * (vv - vc)) - 50
            fan = np.exp(-((uu - fu) / 34.0) ** 2) * sstep(-40, -5, dv) * sstep(14, 4, dv)
            h += 2.8 * fan * sstep(-0.5, -3.0, h)
        h += (fbm2(uu / 80.0, vv / 80.0, 4, 11) - 0.5) * 1.2
        h += (fbm2(uu / 9.0, vv / 9.0, 3, 12) - 0.5) * 0.5 * (h < -4)
        return h * EX

    def plateau(uu, vv):
        h = (fbm2(uu / 120.0, vv / 120.0, 4, 61) - 0.5) * 2.0
        h += crater_field(uu, vv, np.random.default_rng(62), 160, 2.5, 28.0, period=1800.0, depth_k=0.2, rim_k=0.05,
                          fresh=(0.3, 0.9)) * 1.2
        return h
    mc = HMap(canyon, -1500, 900, -600, 600, n=(2048, 1024))
    mp = HMap(plateau, -900, 900, -900, 900, n=1024, wrap=True)
    T = Terrain(R, [mc, mp], -8.0 * EX - 3, 6.0)
    cam = Cam((-1080, -360, 225), (-790, -50, -15), f=1.3, yc=0.6, up=(0, 0, 1))
    G = trace(cam, T, n=140, power=1.3)
    L = dirv(122, 9)
    sh = shadows(G, L, n=36)
    u, v, alt = G['u'], G['v'], G['alt']
    plat = cmix('#b4693f', '#c27848', fbm2(u / 60, v / 60, 4, 71))
    plat = cmix(plat, '#9c5a3a', sstep(0.55, 0.7, fbm2(u / 200, v / 200, 3, 72)) * 0.5)
    slope = 1 - G['n'][..., 2]
    wall = strata(alt / EX + 0.25 * (fbm2(u / 40, v / 40, 2, 73) - 0.5), 0.9, 74, '#6c4532', '#c09670')
    floor = cmix('#6e4b3c', '#8a5c44', fbm2(u / 20, v / 20, 3, 75))
    dunes = sstep(0.56, 0.62, fbm2(u / 12, v / 4, 3, 76))
    floor = cmix(floor, '#4f3a33', dunes * 0.8)
    depth = -alt / EX
    alb = plat
    alb = cmix(alb, wall, sstep(0.08, 0.2, slope) * sstep(0.6, 1.5, depth))
    alb = cmix(alb, floor, sstep(5.0, 6.2, depth) * sstep(0.2, 0.08, slope))
    mq = np.sqrt(((u + 520) / 90.0) ** 2 + ((v - 6 - 10 * np.sin(u / 170.0 + 1)) / 17.0) ** 2)
    mm = sstep(1.05, 0.9, mq) * sstep(6.5, 5.0, depth)
    alb = cmix(alb, strata(alt / EX, 0.3, 77, '#b08c68', '#dcc29a'), mm)
    light = sunlight(G, L, sh, flat=0.17, knee=0.3)
    sky_amb = cc('#5a3a40') * 0.22
    rgb = alb * (light[..., None] * cc('#ffe2c4') + sky_amb)
    # pale morning mist lying in the depths, in drifting patches
    mist = sstep(5.6, 7.2, depth) * sstep(0.35, 0.7, fbm2(u / 45, v / 25, 4, 78))
    rgb = cmix(rgb, '#efdcd6', mist * 0.5)
    cv.fill('#000000')
    starfield(cv, 150, seed=14, bright=0.65)
    put(cv, G, rgb)
    airlight(cv, G, R, [(130, 13.0, 0.0, 0.0035, '#e6a688'), (170, -14.0, 75.0, 0.0018, '#cfe0f8')])
    # dawn glow where the Sun rises beyond the limb on the right
    hy = horizon_y(G)
    sx, _ = cam.dir_screen(L)
    gl = np.exp(-((XN - sx) / 0.55) ** 2) * np.exp(-((YN - hy[None, :]) / 0.05) ** 2)
    cv.add('#ffd0a0', np.clip(gl, 0, 1) * 0.55)
    return fin(cv)


# ============================================================== 3. Caloris Basin
def hz_nw_caloris():
    if MODE == 'icon':
        return icon_caloris()
    cv = Canvas(60103)
    R = 2440.0
    EX = 5.0
    rr = np.random.default_rng(31)
    troughs = [(i * 2 * math.pi / 32 + rr.normal(0, 0.07), 150 + 280 * rr.random() ** 0.8, 3.0 + 3.0 * rr.random())
               for i in range(32)]

    def basin(uu, vv):
        r = np.hypot(uu, vv)
        ph = np.arctan2(vv, uu)
        Rr = 775 * (1 + 0.08 * (fbm2(np.cos(ph) * 2, np.sin(ph) * 2, 3, 3) - 0.5))
        x = r / Rr
        rn = 1 - np.abs(2 * fbm2(uu / 45.0, vv / 45.0, 5, 16) - 1)
        env = np.exp(-((x - 1) / 0.1) ** 2) * (0.5 + 0.9 * fbm2(uu / 110, vv / 110, 3, 14))
        h = 3.0 * env * sstep(0.45, 0.95, rn) ** 1.2
        h += 0.35 * np.exp(-((x - 0.82) / 0.03) ** 2) * (0.3 + fbm2(uu / 30, vv / 30, 3, 15))
        h -= 0.5 * sstep(1.06, 0.9, x)
        n1 = fbm2(uu / 230.0, vv / 230.0, 3, 17)
        n2 = fbm2(uu / 160.0 + 50, vv / 160.0, 3, 19)
        h += 0.16 * np.exp(-((n1 - 0.5) / 0.035) ** 2) * (x < 0.9) * sstep(0.45, 0.6, fbm2(uu / 300, vv / 300, 2, 18))
        for (a, Ln, wd) in troughs:
            al = r * np.cos(ph - a)
            dp = np.abs(r * np.sin(ph - a + 0.04 * np.sin(r / 60.0 + a * 5)))
            h -= 0.5 * np.exp(-(dp / wd) ** 2) * sstep(26, 45, al) * sstep(Ln, Ln - 90, al)
        h += crater_h(r, 21.0, 1.3, 0.35, floor=0.3)
        return h * EX

    def crust(uu, vv):
        h = (fbm2(uu / 110.0, vv / 110.0, 4, 21) - 0.5) * 3.0
        h += crater_field(uu, vv, np.random.default_rng(22), 260, 4.0, 70.0, period=2400.0, depth_k=0.18, rim_k=0.05,
                          fresh=(0.25, 1.0), avoid=lambda x, y, r: math.hypot(x, y) < 700 - r)
        return h
    mb = HMap(basin, -1150, 1150, -1150, 1150, n=1536)
    mc = HMap(crust, -1200, 1200, -1200, 1200, n=1280, wrap=True)
    T = Terrain(R, [mb, mc], -14.0, 30.0)
    cam = Cam((0, -640, 2150), (0, 70, 0), f=1.5, yc=0.6)
    G = trace(cam, T, n=110)
    L = dirv(-48, 22)
    sh = shadows(G, L, n=30)
    u, v = G['u'], G['v']
    r = np.hypot(u, v)
    ph = np.arctan2(v, u)
    Rr = 775 * (1 + 0.08 * (fbm2(np.cos(ph) * 2, np.sin(ph) * 2, 3, 3) - 0.5))
    x = r / Rr
    outside = cmix('#7a7068', '#8a8178', fbm2(u / 80, v / 80, 4, 81))
    outside = cmix(outside, '#62656e', sstep(0.6, 0.75, fbm2(u / 160, v / 160, 3, 82)) * 0.4)
    plain = cmix('#a8957c', '#b8a586', fbm2(u / 90, v / 90, 4, 83))
    rimc = cmix('#776e64', '#585a62', sstep(0.5, 0.65, fbm2(u / 40, v / 40, 3, 84)))
    alb = cmix(outside, plain, sstep(1.0, 0.94, x))
    alb = cmix(alb, rimc, np.exp(-((x - 1) / 0.09) ** 2) * 0.75)
    tr = np.zeros_like(u)
    for (a, Ln, wd) in troughs:
        al = r * np.cos(ph - a)
        dp = np.abs(r * np.sin(ph - a + 0.04 * np.sin(r / 60.0 + a * 5)))
        tr = np.maximum(tr, np.exp(-(dp / wd) ** 2) * sstep(26, 45, al) * sstep(Ln, Ln - 90, al))
    alb = cmix(alb, '#4a4440', tr * 0.8)
    alb = cmix(alb, '#d8ccb6', np.exp(-((r - 25) / 6.0) ** 2) * 0.7)
    light = sunlight(G, L, sh, flat=0.5, knee=0.3)
    rgb = alb * light[..., None] * cc('#fff6e8') * 1.05
    cv.fill('#000000')
    starfield(cv, 120, seed=31, bright=0.6)
    put(cv, G, rgb)
    # the huge, blinding Sun just beyond the top-left of the square
    sunburst(cv, -0.08 if WIDE else 0.06, 0.04, 0.055, halo=7.0, strength=1.0, spikes=0.5, nsp=3)
    cv.add('#fff4dc', np.clip(1 - np.hypot(XN + 0.1, YN) / 1.3, 0, 1) ** 2 * 0.22)
    return fin(cv)


def loki_sd(uu, vv):
    """signed distance (km, > 0 inside the lava) of the horseshoe lake."""
    r = np.hypot(uu, vv)
    ph = np.arctan2(vv, uu)
    Ro = 100 * (1 + 0.04 * np.cos(ph - 0.4) + 0.08 * (fbm2(np.cos(ph) * 3, np.sin(ph) * 3, 3, 3) - 0.5))
    dflat = 78 - (uu * math.cos(0.85) + vv * math.sin(0.85))      # the straight side of the D, to the north-east
    ix, iy = uu + 6, vv - 2
    ri = np.hypot(ix, iy)
    iph = np.arctan2(iy, ix)
    Ri = 37 * (1 + 0.16 * (fbm2(np.cos(iph) * 2 + 5, np.sin(iph) * 2, 3, 4) - 0.5))
    dflat = dflat + 10 * (fbm2(uu / 25, vv / 25, 3, 6) - 0.5)
    d = np.minimum(np.minimum(Ro - r, dflat), ri - Ri)
    # the open side of the horseshoe: a wedge to the north-east where the island meets the shore
    a = np.abs(np.angle(np.exp(1j * (iph - 0.85 + 0.25 * (fbm2(uu / 30, vv / 30, 3, 7) - 0.5)))))
    d = np.minimum(d, (a - 0.36) * np.maximum(ri, 20))
    return d + 4 * (fbm2(uu / 6, vv / 6, 3, 8) - 0.5)


# ============================================================== 8. Loki Patera (Io)
def hz_nw_loki_patera():
    if MODE == 'icon':
        return icon_loki()
    cv = Canvas(60108)
    R = 1821.0
    EX = 3.0

    lake_sd = loki_sd

    PATERAE = ((-175, 120, 9), (215, -40, 7), (-90, -215, 11), (260, 190, 13), (-300, -60, 6))

    def io(uu, vv):
        sd = lake_sd(uu, vv)
        h = (fbm2(uu / 80.0, vv / 80.0, 4, 5) - 0.5) * 0.8
        lake = sstep(-1.0, 1.0, sd)
        h = h * (1 - lake) - 0.45 * lake
        h += 0.25 * np.exp(-((sd + 3) / 3.0) ** 2)
        for (px, py, pr) in PATERAE:
            h -= 0.4 * sstep(pr + 2, pr - 2, np.hypot(uu - px, vv - py))
        return h * EX
    mi = HMap(io, -600, 600, -600, 600, n=1280, wrap=True)
    T = Terrain(R, [mi], -2.5 * EX, 1.0 * EX)
    cam = Cam((-10, -235, 175), (0, 0, 0), f=1.3, yc=0.59)
    G = trace(cam, T, n=60)
    L = dirv(-72, 30)
    u, v = G['u'], G['v']
    sd = lake_sd(u, v)
    lake = sstep(-0.3, 0.3, sd)
    n1 = fbm2(u / 70, v / 70, 5, 11)
    n2 = fbm2(u / 35, v / 35, 4, 12)
    n3 = fbm2(u / 120, v / 40, 4, 13)
    alb = cmix('#d4bc58', '#e2cf6e', n1)
    alb = cmix(alb, '#ece9d8', sstep(0.6, 0.72, n2) * 0.85)
    alb = cmix(alb, '#c46a30', sstep(0.6, 0.75, n3) * 0.8)
    alb = cmix(alb, '#a9541f', sstep(0.62, 0.8, fbm2(u / 25, v / 25, 3, 14)) * 0.55)
    for (px, py, pr) in PATERAE:
        dd = np.hypot(u - px, v - py) * (1 + 0.35 * (fbm2(u / 8, v / 8, 3, 16) - 0.5))
        alb = cmix(alb, '#b4501e', sstep(pr * 3.2, pr * 1.2, dd) * 0.55)
        alb = cmix(alb, '#2c2420', sstep(pr + 1, pr - 2, dd))
    # island and lake
    isl = sstep(-2, 2, -sd) * sstep(60, 34, np.hypot(u + 6, v - 2))
    alb = cmix(alb, cmix('#c3b98c', '#d2c79a', n2), isl)
    alb = cmix(alb, '#1c1816', lake)
    light = sunlight(G, L, None, flat=0.6, knee=0.3)
    rgb = alb * light[..., None]
    # specular streak on the glassy lava
    n = G['n']; D = G['D']
    rf = D - 2 * (D * n).sum(-1)[..., None] * n
    spec = np.clip((rf * L).sum(-1), 0, 1)
    ripple = 0.6 + 0.4 * fbm2(u / 6.0, v / 1.5, 3, 15)
    sheen = np.clip(1 - np.hypot((u + 55) / 60.0, (v - 20) / 25.0), 0, 1) ** 1.5
    rgb = rgb + cc('#fff4dc') * (lake * (spec ** 8 * 0.25 + sheen * 0.32) * ripple)[..., None]
    # molten lines along the shores
    glow = lake * np.exp(-((sd - 1.2) / 1.1) ** 2)
    cv.fill('#000000')
    starfield(cv, 200, seed=8, bright=0.75)
    # Jupiter huge and pale above the curved horizon
    jl = view_light(cam, L)
    jx = 0.66
    orb(cv, jx, 0.19, 0.24, jl, jupiter_tex(5, grs=True, pale=0.32), pole=(-0.12, 1, 0.25), limb=0.4, spin=2.2, amb=0.02)
    put(cv, G, rgb)
    gm = np.zeros_like(u)
    gm = np.where(G['hit'], glow, 0.0)
    cv.add('#ff7a1e', np.clip(gm * 1.2, 0, 1))
    cv.add('#ff5a14', np.clip(ndi.gaussian_filter(gm, 3.5 * U / 960.0) * 1.6, 0, 1) * 0.8)
    cv.add('#ffd27a', np.clip(gm - 0.6, 0, 1) * 1.5)
    # a faint blue-white umbrella plume on the far limb, left
    hy = horizon_y(G)
    px = 0.12
    hyp = float(np.interp(px, XN[0], hy))
    dome = ell(px, hyp, 0.085, 0.06, soft=2.0) * (YN < hyp)
    shell = np.clip(dome - ell(px, hyp + 0.004, 0.072, 0.05, soft=4.0), 0, 1)
    pl = shell * 0.9 + dome * 0.25 * np.clip((hyp - YN) / 0.06, 0, 1)
    pl += blur(line([(px, hyp), (px, hyp - 0.05)], 0.008), 0.006) * 0.6
    cv.add('#bcd4ff', np.clip(blur(pl, 0.003) * 0.5, 0, 1))
    return fin(cv)


# ============================================================== 9. Conamara Chaos (Europa)
def hz_nw_conamara_chaos():
    if MODE == 'icon':
        return icon_conamara()
    cv = Canvas(60109)
    R = 1561.0
    EX = 2.2
    TH = math.radians(28)
    ridges = [(-120, 0.35), (-40, 0.42), (60, 0.30), (150, 0.48), (-200, 0.25), (230, -0.3), (20, -0.6), (-300, -0.5)]

    def chaos_mask(uu, vv):
        rr = np.hypot(uu / 1.15, vv)
        edge = 46 * (1 + 0.35 * (fbm2(uu / 30, vv / 30, 3, 7) - 0.5))
        return sstep(edge + 4, edge - 4, rr)

    def rafts(uu, vv):
        f1, f2, idv, fx, fy = worley2(uu / 11.0, vv / 11.0, 21, centres=True)
        border = (f2 - f1) * 11.0 * 0.5
        gap = 0.5 + 2.2 * _h2(np.floor(idv * 1e6).astype(np.int64), 7, 3)
        keep = (idv > 0.12)
        raft = sstep(gap, gap + 0.5, border) * keep
        return raft, idv, fx * 11.0, fy * 11.0

    def ridge_h(uu, vv):
        h = 0
        for (off, ang) in ridges:
            d = (uu * math.sin(ang) - vv * math.cos(ang)) - off
            h = h + 0.09 * (np.exp(-((d - 1.8) / 1.3) ** 2) + np.exp(-((d + 1.8) / 1.3) ** 2))
        return h

    def europa(uu, vv):
        cm = chaos_mask(uu, vv)
        raft, idv, cx, cy = rafts(uu, vv)
        groove = np.sin((uu * math.cos(TH) + vv * math.sin(TH)) / 0.9 * 2 * math.pi + idv * 9) * 0.03
        tilt = ((uu - cx) * (idv - 0.5) * 0.02 + (vv - cy) * (_h2(np.floor(idv * 1e6).astype(np.int64), 3, 5) - 0.5) * 0.02)
        rh = 0.36 + 0.16 * idv + tilt + groove
        matrix = -0.05 + (fbm2(uu / 2.2, vv / 2.2, 3, 23) - 0.5) * 0.32
        hc = matrix * (1 - raft) + rh * raft
        bg = ridge_h(uu, vv) * (1 - cm) + (fbm2(uu / 50, vv / 50, 3, 25) - 0.5) * 0.25
        # one twin-peaked block standing higher
        tb = np.exp(-(((uu - 8) / 2.2) ** 2 + ((vv + 6) / 2.2) ** 2)) + np.exp(-(((uu - 11) / 2.0) ** 2 + ((vv + 4) / 2.0) ** 2))
        return (hc * cm + bg * (1 - cm) + 0.55 * tb * cm) * EX
    me = HMap(europa, -170, 170, -170, 170, n=1600)
    mb = HMap(lambda uu, vv: (ridge_h(uu, vv) + (fbm2(uu / 50, vv / 50, 3, 25) - 0.5) * 0.25) * EX, -700, 700, -700, 700,
              n=1600, wrap=True)

    class _Sel:
        """the detailed map inside its domain, the tiled background outside."""
        def h(self, u, v):
            ins = (np.abs(u) < 168) & (np.abs(v) < 168)
            return np.where(ins, me.h(u, v), mb.h(u, v))

        def grad(self, u, v):
            ins = (np.abs(u) < 168) & (np.abs(v) < 168)
            a, b = me.grad(u, v)
            c, d = mb.grad(u, v)
            return np.where(ins, a, c), np.where(ins, b, d)
    T = Terrain(R, [_Sel()], -0.4 * EX, 0.9 * EX)
    cam = Cam((10, -84, 44), (0, 2, 0), f=1.3, yc=0.64)
    G = trace(cam, T, n=90)
    L = dirv(-40, 16)
    sh = shadows(G, L, n=30, maxd=40)
    u, v = G['u'], G['v']
    cm = chaos_mask(u, v)
    raft, idv, cx, cy = rafts(u, v)
    ice = cmix('#e4ddcd', '#efe9dc', fbm2(u / 20, v / 20, 4, 31))
    lin = 0.5 + 0.5 * np.sin((u * math.cos(TH) + v * math.sin(TH)) / 4.0 * 2 * math.pi)
    ice = cmix(ice, '#d2c4ae', lin * 0.3 * sstep(70, 25, G['t']))
    rd = np.zeros_like(u)
    for (off, ang) in ridges:
        d = (u * math.sin(ang) - v * math.cos(ang)) - off
        rd = np.maximum(rd, np.exp(-(d / 4.5) ** 2))
    ice = cmix(ice, '#b48466', rd * 0.65 * (1 - cm))
    matrix = cmix('#8f5c3e', '#a36a46', fbm2(u / 3, v / 3, 3, 33))
    matrix = cmix(matrix, '#6c4530', sstep(0.6, 0.75, fbm2(u / 2, v / 2, 3, 34)) * 0.6)
    plate = cmix('#dfe2e6', '#eef0f3', fbm2(u / 5, v / 5, 3, 35))
    gl = 0.5 + 0.5 * np.sin((u * math.cos(TH) + v * math.sin(TH)) / 0.9 * 2 * math.pi + idv * 9)
    plate = cmix(plate, '#b9a596', gl * 0.35)
    chaos = cmix(matrix, plate, raft)
    alb = cmix(ice, chaos, cm)
    light = sunlight(G, L, sh, flat=0.25, knee=0.25)
    rgb = alb * (light[..., None] * cc('#fffaf2') + cc('#1a2030') * 0.08)
    cv.fill('#000000')
    starfield(cv, 220, seed=9, bright=0.75)
    # Jupiter: a huge striped crescent, lit from behind on the left, Great Red Spot on the lit edge
    orb(cv, 0.8 if WIDE else 0.74, 0.15, 0.19, (-0.8, 0.3, -0.3), jupiter_tex(4, grs=True), pole=(0.15, 1, 0.1),
        limb=0.1, spin=2.2, amb=0.01, atmo='#f0d8b0', atmo_w=0.03, atmo_s=0.6)
    put(cv, G, rgb)
    return fin(cv)


# ============================================================== 14. Great Red Spot
def grs_clouds(u, v):
    """Jupiter's cloud tops around the Great Red Spot, u east / v north in km -> rgb."""
    a, b = 8200.0, 5600.0
    eu, ev = u / a, v / b
    e = np.sqrt(eu * eu + ev * ev)
    # anticlockwise winding of the storm (seen from above, north up)
    th = 3.2 * np.clip(1.25 - e, 0, None) ** 1.3 + 0.9 * (fbm2(u / 2500.0, v / 2500.0, 3, 2) - 0.5) * sstep(1.3, 0.8, e)
    ca, sa = np.cos(th), np.sin(th)
    wu, wv = eu * ca - ev * sa, eu * sa + ev * ca
    # outside: streamlines bend around the oval
    psi = v * np.clip(1 - 1.0 / np.maximum(e, 1.0) ** 2, 0, 1) ** 0.7
    psi = np.where(e < 1.0, v * 0.0, psi)
    # turbulent wake to the west (left)
    wake = sstep(-0.8, -1.6, eu) * sstep(2.8, 1.0, np.abs(ev - 0.5)) * sstep(-9.0, -3.0, eu)
    w1 = fbm2(u / 3500.0, v / 2200.0, 4, 3) - 0.5
    w2 = fbm2(u / 3500.0 + 7, v / 2200.0, 4, 4) - 0.5
    amp = 1500 + 5200 * wake
    uu = u + w1 * amp * 2.0
    vv = psi + w2 * amp
    lat = vv
    stops = [(-60000, '#c9b494'), (-34000, '#e2d2b4'), (-27000, '#b88c64'), (-21500, '#f0e6d4'), (-14500, '#a87250'),
             (-10500, '#efe4cf'), (-6000, '#f4ebd9'), (5600, '#ede0c8'), (7800, '#c89060'), (12000, '#a8603a'),
             (17000, '#c27c4c'), (21000, '#b06a40'), (24500, '#e9dcc2'), (30000, '#f3e8d2'), (40000, '#e0caa4'),
             (60000, '#cdb08a')]
    ls = np.array([s[0] for s in stops], F)
    cs = np.array([cc(s[1]) for s in stops], F)
    out = np.stack([np.interp(lat, ls, cs[:, i]) for i in range(3)], -1)
    streak = fbm2(uu / 9000.0, vv / 500.0, 4, 6)
    out = out * (0.88 + 0.24 * streak)[..., None]
    # white cumulus and festoons in the belt west of the spot
    tw = fbm2(uu / 1400.0, vv / 1000.0, 4, 7)
    out = cmix(out, '#fbf6ec', sstep(0.6, 0.75, tw) * (0.35 + 0.65 * wake) * sstep(5000, 9000, vv) * sstep(26000, 20000, vv))
    out = cmix(out, '#fbf6ec', sstep(0.62, 0.75, tw) * wake * 0.8)
    # string of white ovals to the south
    for (ox, oy, rx, ry) in ((-12000, -24500, 2300, 1600), (1500, -24800, 2000, 1450), (14500, -24300, 2400, 1700),
                             (27000, -24700, 2000, 1400), (-25000, -24600, 2100, 1500), (21000, -11700, 1300, 900)):
        q = np.sqrt(((u - ox) / rx) ** 2 + ((v - oy) / ry) ** 2)
        out = cmix(out, '#fbf8f0', sstep(1.0, 0.7, q) * 0.95)
        out = cmix(out, '#b07a54', np.exp(-((q - 1.1) / 0.12) ** 2) * 0.5)
    # blue-grey festoons along the equator
    fe = sstep(0.62, 0.74, fbm2(uu / 2500.0, vv / 900.0, 3, 9)) * np.exp(-((vv - 25500) / 1400.0) ** 2)
    out = cmix(out, '#4a5a78', fe * 0.75)
    # the spot itself
    sp = fbm2(wu * 3.5, wv * 3.5, 4, 10)
    body = cmix('#c8704a', '#d68a5e', sp)
    body = cmix(body, '#e6b48e', sstep(0.62, 0.78, fbm2(wu * 7, wv * 7, 3, 11)) * 0.6)
    body = cmix(body, '#b6503a', sstep(0.62, 0.25, e) * 0.85)
    core = sstep(0.32, 0.1, e)
    body = cmix(body, cmix('#c66a50', '#d08066', fbm2(u / 900, v / 900, 3, 12)), core)
    collar = np.exp(-((e - 1.04) / 0.1) ** 2) * (0.75 + 0.25 * fbm2(wu * 6, wv * 6, 3, 13))
    inside = sstep(1.0, 0.94, e)
    out = cmix(out, body, inside)
    out = cmix(out, '#f2e2c6', collar * 0.9)
    return np.clip(out, 0, 1)


def hz_nw_great_red_spot():
    if MODE == 'icon':
        return icon_grs()
    cv = Canvas(60114)
    R = 71492.0
    cam = Cam((-1500, -15500, 30000), (0, 1500, 0), f=1.3, yc=0.58)
    G = sphere_hit(cam, R)
    u, v = G['u'], G['v']
    alb = grs_clouds(u, v)
    lum = alb.mean(-1)
    # subtle relief from cloud brightness (bright = higher)
    gy, gx = np.gradient(ndi.gaussian_filter(lum, 1.2 * U / 960.0))
    relief = 1 + (-gx * 0.6 - gy * 0.8) * (U / 960.0) * 25
    L = dirv(-55, 42)
    lam = lambert(G, L)
    mu = np.clip(-(G['D'] * G['Ns']).sum(-1), 0, 1)
    shade = (0.25 + 0.95 * lam) * (0.7 + 0.3 * mu ** 0.5) * np.clip(relief, 0.7, 1.3)
    rgb = alb * shade[..., None]
    # sat boost (rich colours)
    m = rgb.mean(-1, keepdims=True)
    rgb = np.clip(m + (rgb - m) * 1.25, 0, 1)
    # limb haze
    rgb = cmix(rgb, '#c9d6ec', (1 - mu) ** 6 * 0.6)
    cv.fill('#000000')
    starfield(cv, 120, seed=15, bright=0.6)
    put(cv, G, rgb)
    # thin glow above the limb
    hy = horizon_y(G)
    cv.add('#a8c0e8', np.clip(np.exp(-((hy[None, :] - YN) / 0.012) ** 2) * (YN < hy[None, :] + 0.002), 0, 1) * 0.5)
    return fin(cv)


# ============================================================== 2. Shackleton (lunar south pole)
def hz_nw_shackleton():
    if MODE == 'icon':
        return icon_shackleton()
    cv = Canvas(60102)
    R = 1737.0
    Rc = 10.5
    rng = np.random.default_rng(21)
    # distant massifs to the west and north-west (left): their east faces catch the grazing sun
    peaks = [(-40, 62, 5.5, 13), (-75, 48, 4.2, 12), (-15, 95, 6.5, 18), (-110, 85, 5.0, 16), (25, 120, 4.0, 18),
             (-60, 130, 6.0, 20), (70, 140, 3.5, 20)]

    def rimh(ph):
        # the east rim (towards the Sun) a little lower than the west rim
        return 0.75 + 0.35 * np.cos(ph - math.pi) + 0.12 * (fbm2(np.cos(ph) * 3, np.sin(ph) * 3, 3, 2) - 0.5)

    def crater(uu, vv):
        r = np.hypot(uu, vv)
        ph = np.arctan2(vv, uu)
        x = r / Rc
        rh = rimh(ph)
        h = np.where(x < 1, -4.2 + (4.2 + rh) * np.minimum(x, 1) ** 2, rh * np.exp(-(x - 1) * 2.2))
        h += (fbm2(uu / 1.2, vv / 1.2, 4, 3) - 0.5) * 0.18 * sstep(0.3, 0.9, x)
        h += (fbm2(uu / 16.0, vv / 16.0, 4, 4) - 0.5) * 0.7 * sstep(1.1, 2.0, x)
        h += crater_field(uu, vv, rng, 140, 0.4, 6.0, depth_k=0.2, rim_k=0.05, fresh=(0.3, 1.0),
                          avoid=lambda a, b, rr: math.hypot(a, b) < 12.5 + rr)
        for (px, py, ph_, pw) in peaks:
            h += ph_ * np.exp(-(((uu - px) / pw) ** 2 + ((vv - py) / (pw * 0.75)) ** 2) ** 0.75)
        return h

    def near(uu, vv):
        f1, f2, idv = worley2(uu / 0.06, vv / 0.06, 5)
        b = np.clip(1 - f1 * 2.4, 0, 1) ** 0.7 * (idv > 0.9) * 0.004 * (0.5 + idv)
        return b + (fbm2(uu / 0.15, vv / 0.15, 3, 6) - 0.5) * 0.006
    mc = HMap(crater, -170, 170, -170, 170, n=1600)
    mr = HMap(near, -1.5, 1.5, -1.5, 1.5, n=1024, wrap=True)
    cam_p = np.array([-3.5, -20.0, 0.0])

    class _Near:
        def h(self, u, v):
            return mr.h(u, v) * sstep(2.0, 1.0, np.hypot(u - cam_p[0], v - cam_p[1]))

        def grad(self, u, v):
            w = sstep(2.0, 1.0, np.hypot(u - cam_p[0], v - cam_p[1]))
            a, b = mr.grad(u, v)
            return a * w, b * w
    T = Terrain(R, [mc, _Near()], -4.5, 8.0)
    z0 = float(mc.h(np.array([cam_p[0]]), np.array([cam_p[1]]))[0])
    cam = Cam((cam_p[0], cam_p[1], z0 + 5.0), (0.0, 0.5, -2.0), f=0.85, yc=0.6)
    G = trace(cam, T, n=200, power=2.3)
    L = dirv(76, 3.0)
    sh = shadows(G, L, n=150, maxd=90.0)
    u, v, alt = G['u'], G['v'], G['alt']
    r = np.hypot(u, v)
    alb = cmix('#8c8a85', '#a3a19b', fbm2(u / 3, v / 3, 4, 31))
    alb = cmix(alb, '#b8b6b0', sstep(0.6, 0.75, fbm2(u / 0.5, v / 0.5, 3, 32)) * 0.35)
    light = sunlight(G, L, sh, flat=0.12, knee=0.07)
    sunc = cc('#fff2dc')
    rgb = alb * light[..., None] * sunc
    # gold on the distant lit massifs
    far = sstep(25, 60, G['t'])
    rgb = rgb * cmix('#ffffff', '#ffc870', far * sstep(0.3, 1.0, light))
    inside = sstep(1.0, 0.94, r / Rc)
    dark = 1 - sh * (lambert(G, L) > 0.01)
    frost = cmix('#07080b', '#1e2634', sstep(-3.2, -4.15, alt) * (0.6 + 0.4 * fbm2(u / 1.5, v / 1.5, 3, 33)))
    rgb = rgb + frost * (inside * dark)[..., None]
    cv.fill('#000000')
    starfield(cv, 160, seed=22, bright=0.7)
    hy = horizon_y(G)
    # Earth low on the horizon at the left, half lit from the right
    ex = 0.0 if WIDE else 0.13
    ey = float(np.interp(ex, XN[0], hy)) - 0.05
    orb(cv, ex, ey, 0.045, (1.0, 0.05, -0.05), earth_tex(12), pole=(0.3, 1, 0.1), atmo='#7ab8ff', atmo_w=0.08, limb=0.2)
    # the Sun on the horizon at the right
    sx, sy = cam.dir_screen(L)
    sx = min(sx, XMAX - 0.03)
    sy = float(np.interp(sx, XN[0], hy)) - 0.004
    sunburst(cv, sx, sy, 0.018, halo=9.0, strength=1.0, spikes=0.0, nsp=4)
    put(cv, G, rgb)
    cv.add('#fff0d0', np.clip(1 - np.hypot(XN - sx, (YN - sy) * 3.0) / 0.45, 0, 1) ** 2 * 0.45)
    return fin(cv)


# ============================================================== 4. Maxwell Montes (Venus)
def hz_nw_maxwell_montes():
    if MODE == 'icon':
        return icon_maxwell()
    cv = Canvas(60104)
    cam, G, z0 = maxwell_scene(cv, (0.0, -1.5, 0.16), (-0.8, 20.0, 4.3), 1.02, 0.60)
    # a veil of cloud across the shoulders of the range
    hit = G['hit']
    veil = np.exp(-((np.where(hit, G['alt'], 0) - 3.3 - 1.2 * (fbm2(XN * 2.2, YN * 5.0, 3, 71) - 0.5)) / 0.55) ** 2) * sstep(0.44, 0.66, fbm2(XN * 3.0 + 3, YN * 11.0, 4, 72)) * hit * sstep(9, 16, np.where(hit, G['t'], 0))
    cv.over('#ffdf9c', np.clip(blur(veil, 0.006) * 0.75, 0, 1))
    maxwell_lander(cv, 0.905, 0.900, 0.235)
    # the air near the ground trembles in the heat
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    k = np.exp(-((YN - 0.63) / 0.035) ** 2)
    xs = xx + np.sin(YN * 300.0 + 5 * noise(cv.rng, 8, 2)) * 0.0010 * k * U
    cv.img = np.stack([ndi.map_coordinates(cv.img[..., i], [yy, xs], order=1, mode='nearest') for i in range(3)], -1).astype(np.float32)
    return fin(cv)


def maxwell_lander(cv, x, base, s):
    """A small lander on the lava plain: landing ring with its toothed edge, struts, round hull, brake disc, coiled antenna; it looks at the range."""
    P = lambda a, b: (x + a * s, base - b * s)
    cv.over('#2a160c', blur(ell(x + 0.16 * s, base + 0.015 * s, 0.46 * s, 0.075 * s), 0.008) * 0.75)
    met, dark = vgrad('#e2d6bc', '#8d7a5c', base - s, base), '#5a4630'
    for a in (-0.24, -0.08, 0.10, 0.25):
        cv.shape(line([P(a * 1.12, 0.06), P(a * 0.72, 0.42)], 0.022 * s), dark, bevel=0.003, gloss=0.3, shadow=0.15, outline=0.6)
    ring_ = union(ell(x, base - 0.045 * s, 0.36 * s, 0.075 * s), rect(x - 0.36 * s, base - 0.085 * s, x + 0.36 * s, base - 0.045 * s))
    cv.shape(ring_, met, bevel=0.010, gloss=0.6, shadow=0.3, outline=0.7)
    for i in range(13):
        a = -0.345 + 0.0575 * i
        cv.shape(poly([P(a - 0.016, 0.055), P(a + 0.016, 0.055), P(a, -0.020 - 0.035 * math.sqrt(max(0.0, 1 - (a / 0.37) ** 2)))]), '#b8a684', bevel=0.002, gloss=0.4, shadow=0.0, outline=0.5)
    cv.shape(ell(x, base - 0.52 * s, 0.205 * s, 0.205 * s), met, bevel=0.030, gloss=0.8, shadow=0.25, outline=0.7)
    cv.shape(rrect(x - 0.215 * s, base - 0.555 * s, x + 0.215 * s, base - 0.505 * s, 0.010 * s), '#b99a5c', bevel=0.005, gloss=0.6, shadow=0.15, outline=0.6)
    cv.shape(ell(x - 0.09 * s, base - 0.45 * s, 0.040 * s, 0.045 * s), '#1c2430', bevel=0.006, gloss=1.0, shadow=0.0, outline=0.7)
    cv.over('#dff0ff', ell(x - 0.103 * s, base - 0.467 * s, 0.012 * s, 0.012 * s) * 0.9)
    cv.shape(poly([P(-0.045, 0.70), P(0.045, 0.70), P(0.045, 0.79), P(-0.045, 0.79)]), dark, bevel=0.004, gloss=0.4, shadow=0.1, outline=0.6)
    cv.shape(union(ell(x, base - 0.80 * s, 0.31 * s, 0.052 * s), rect(x - 0.31 * s, base - 0.83 * s, x + 0.31 * s, base - 0.80 * s)), met, bevel=0.010, gloss=0.7, shadow=0.3, outline=0.7)
    for i in range(9):
        y = base - (0.865 + 0.022 * i) * s
        cv.shape(rrect(x - 0.062 * s, y - 0.007 * s, x + 0.062 * s, y + 0.007 * s, 0.006 * s), '#d4c4a0' if i % 2 else '#7d6a4c', bevel=0.002, gloss=0.6, shadow=0.05, outline=0.4)
    cv.shape(line([P(-0.30, 0.10), P(-0.47, 0.25), P(-0.56, 0.030)], 0.015 * s), '#c9b890', bevel=0.002, gloss=0.4, shadow=0.15, outline=0.6)      # the arm that tests the ground
    cv.shape(poly([P(-0.60, 0.030), P(-0.52, 0.030), P(-0.53, -0.010), P(-0.59, -0.010)]), dark, bevel=0.003, gloss=0.3, shadow=0.1, outline=0.6)


# ============================================================== 12. Shangri-La dunes (Titan)
def hz_nw_shangri_la():
    if MODE == 'icon':
        return icon_shangri()
    cv = Canvas(60112)
    R = 2575.0
    LAM = 1.05
    KX, KY, KA = 0.9, 6.5, 1.0

    def dunes(uu, vv):
        r = np.hypot(uu - KX, vv - KY)
        ka = KA
        psi = (uu - KX) * np.clip(1 - ka * ka / np.maximum(r, ka) ** 2, 0, 1) + KX
        # sand-free teardrop behind the knoll
        wake = sstep(ka * 4.5, ka * 1.0, (vv - KY)) * (vv > KY) * sstep(ka * 1.1, ka * 0.4, np.abs(uu - KX))
        s = psi / LAM + (fbm2(uu / 30.0, vv / 60.0, 3, 3) - 0.5) * 0.6
        prof = (0.5 + 0.5 * np.cos(2 * math.pi * s)) ** 1.6
        h = 0.13 * prof * (1 - wake) * sstep(ka * 0.9, ka * 1.3, r)
        h += (fbm2(uu / 0.6, vv / 0.6, 3, 5) - 0.5) * 0.008
        h += 0.3 * np.exp(-(r / (ka * 0.85)) ** 2.4)
        return h
    md = HMap(dunes, -40, 40, -10, 110, n=(1400, 2048))
    T = Terrain(R, [md], -0.02, 0.3)
    us = np.linspace(-0.6, 0.6, 400)
    hs = md.h(us, np.zeros_like(us))
    cx_ = float(us[np.argmax(hs)])
    z0 = float(hs.max())
    cam = Cam((cx_ + 0.5, 0.0, 0.32), (cx_ + 0.6, 12.0, 0.0), f=1.2, yc=0.5)
    G = trace(cam, T, n=200, power=2.4)
    u, v, alt = G['u'], G['v'], G['alt']
    n = G['n']
    r = np.hypot(u - KX, v - KY)
    diff = np.clip((n * nrm((-0.75, 0.3, 0.75))).sum(-1), 0, 1)
    sand = cmix('#3a2c20', '#4a3828', fbm2(u / 0.5, v / 0.5, 3, 11))
    inter = cmix('#6e5a40', '#7e684a', fbm2(u / 1.5, v / 1.5, 3, 12))
    crest = sstep(0.03, 0.08, alt)
    alb = cmix(inter, sand, crest)
    rip = 0.5 + 0.5 * np.sin(u / 0.025 + 3 * fbm2(u / 0.3, v / 0.3, 2, 13))
    alb = alb * (0.92 + 0.08 * rip * sstep(0.6, 0.2, G['t']))[..., None]
    knoll = sstep(KA * 1.25, KA * 0.85, r)
    alb = cmix(alb, cmix('#a8926a', '#bca77e', fbm2(u / 0.4, v / 0.4, 3, 14)), knoll)
    light = 0.22 + 0.95 * diff ** 1.3
    rgb = alb * light[..., None] * cc('#ffbe78') * 1.25
    D = G['D']
    el = D[..., 2]
    sky = cmix('#d88a38', '#7a4a20', sstep(-0.02, 0.5, el))
    sky = cmix(sky, '#f2b058', np.exp(-(np.maximum(el, 0) / 0.05)) * 0.7)
    cv.img = np.clip(sky, 0, 1).astype(np.float32)
    put(cv, G, rgb)
    t = np.where(G['hit'], G['t'], 200.0)
    fa = (1 - np.exp(-t / 16.0)) * G['hit']
    fogc = cc('#d18a3e')
    cv.img = np.clip(cv.img * (1 - fa[..., None]) + fogc * fa[..., None], 0, 1).astype(np.float32)
    return fin(cv)


# ============================================================== 16. Geysers of Triton
def hz_nw_triton_geysers():
    if MODE == 'icon':
        return icon_triton()
    cv = Canvas(60116)
    R = 1353.0
    rng = np.random.default_rng(16)
    FA = math.radians(45)            # the ground fans point north-east ...
    WA = math.radians(178)           # ... while the high plume tails blow west (low and high winds differ)
    fans = [(rng.uniform(-1, 1) * (3 + fy * 0.9), fy, rng.uniform(1.5, 4.0) * (1 + fy / 10.0), rng.uniform(0.12, 0.3))
            for fy in 1.0 + rng.uniform(0.0, 1.0, 90) ** 1.6 * 55]

    def ice(uu, vv):
        h = (fbm2(uu / 6.0, vv / 6.0, 4, 3) - 0.5) * 0.08 + (fbm2(uu / 30.0, vv / 30.0, 3, 4) - 0.5) * 0.25
        h += (fbm2(uu / 0.4, vv / 0.4, 3, 5) - 0.5) * 0.01
        # the melon skin of Triton: shallow dimples with a raised seam between them
        wu, wv = uu + 1.1 * (fbm2(uu / 2.4, vv / 2.4, 3, 6) - 0.5), vv + 1.1 * (fbm2(uu / 2.4 + 5.0, vv / 2.4, 3, 7) - 0.5)
        f1, f2, _ = worley2(wu / 1.9, wv / 1.9, 8)
        near = sstep(60.0, 16.0, vv)
        h += near * (0.030 * np.exp(-((f2 - f1) / 0.24) ** 2) - 0.036 * sstep(0.62, 0.0, f1))
        return h
    mi = HMap(ice, -80, 80, -20, 140, n=2200)
    T = Terrain(R, [mi], -0.25, 0.25)
    z0 = float(mi.h(np.array([0.0]), np.array([0.0]))[0])
    cam = Cam((0.0, 0.0, z0 + 0.55), (0.0, 12.0, -0.25), f=1.2, yc=0.44)
    G = trace(cam, T, n=150, power=2.2)
    L = dirv(26, 14)
    sh = shadows(G, L, n=30, maxd=8.0)
    u, v = G['u'], G['v']
    alb = cmix('#d8bab0', '#e6cec4', fbm2(u / 3, v / 3, 4, 31))
    alb = cmix(alb, '#e6e8ee', sstep(0.58, 0.72, fbm2(u / 5, v / 5, 4, 32)) * 0.8)
    cfa, sfa = math.cos(FA), math.sin(FA)
    fm = np.zeros_like(u)
    for (fx, fy, Ln, wk) in fans:
        a = (u - fx) * cfa + (v - fy) * sfa
        b = -(u - fx) * sfa + (v - fy) * cfa
        w = 0.05 + a * wk
        m = np.exp(-(b / np.maximum(w, 0.04)) ** 2) * sstep(-0.1, 0.1, a) * sstep(Ln, Ln * 0.3, a)
        fm = np.maximum(fm, m)
    alb = cmix(alb, '#6e5a54', fm * 0.8)
    light = sunlight(G, L, sh, knee=0.3)
    rgb = alb * (light[..., None] * cc('#fff4ea') * 0.92 + cc('#5e5c80') * 0.32)
    cv.fill('#000000')
    starfield(cv, 260, seed=17, bright=0.85)
    hy = horizon_y(G)
    # Neptune large and half lit, the Sun a dazzling star
    sx, sy = cam.dir_screen(L)
    nl = view_light(cam, L)
    orb(cv, 0.175, 0.255, 0.112, (0.90, 0.30, 0.32), bands_tex([(-90, '#3550c8'), (-30, '#4f72e0'), (-10, '#3a5ad8'),
                                                                (20, '#5a80ea'), (90, '#3550c8')], warp=6, seed=2),
        pole=(0.25, 1, -0.2), atmo='#7fa8ff', atmo_w=0.05, atmo_s=0.6, limb=0.45)
    sunburst(cv, sx, sy, 0.007, halo=6.0, strength=0.9, spikes=0.9, nsp=4)
    put(cv, G, rgb)
    # the plumes: dark smoke that rises straight, bends at eight kilometres and streams away for a hundred
    hr = float(np.median(hy))
    for (px, top, k, sd, foot) in ((0.985, 0.215, 0.30, 21, hr + 0.004), (-0.055, 0.268, 0.24, 22, hr + 0.005), (0.600, 0.092, 1.0, 23, hr + 0.062)):
        if k == 1.0:                                                # the near vent: dark fall-out round its foot, the shadow of the plume on the ice
            cv.over('#4e3a35', ell(px, foot, 0.070, 0.011, soft=5.0) * 0.8)
            cv.over('#5a443e', blur(poly([(px, foot - 0.003), (px - 0.75, foot + 0.050), (px - 0.75, foot + 0.100), (px, foot + 0.007)]), 0.010) * 0.42)
        ht = foot - top
        path = [(px, foot), (px + 0.002, foot - 0.35 * ht), (px, foot - 0.66 * ht), (px - 0.018 * k, foot - 0.88 * ht), (px - 0.075 * k, top),
                (px - 0.20 * k, top - 0.010 * k), (px - 0.42 * k, top - 0.010 * k), (px - 0.75 * k, top - 0.002 * k), (px - 1.15 * k, top + 0.010 * k)]
        wid = [q_ * k for q_ in (0.016, 0.025, 0.035, 0.046, 0.057, 0.064, 0.066, 0.068, 0.070)]
        smoke(cv, path, wid, (0.42, 0.68, 0.45), mix(C('#d8ae9a'), C('#8c8a9c'), 0.45 * (k < 1)), seed=sd, n=1500 if k == 1.0 else 420, fade=0.62, wisp=0.8, alpha=0.60 if k == 1.0 else 0.42)
    return fin(cv)
    # (first version) two dark plumes: straight columns that bend sideways into long streamers at the same height
    turb = noise(cv.rng, 40, 3)
    for (px, py, k) in ((6.0, 33.0, 1.0), (13.0, 47.0, 0.85)):
        P = [(px, py, 0.0), (px, py, 2.5), (px, py, 5.5), (px - 0.1, py, 7.6)]
        for i in range(1, 26):
            s_ = i / 25.0
            P.append((px - 0.4 + 11 * s_ * math.cos(WA), py + 11 * s_ * math.sin(WA), 7.9 - 0.4 * s_))
        P = np.array(P)
        xs, ys, zs = cam.project(P)
        hyp = np.interp(xs[0], XN[0], hy)
        m = Z()
        n_ = len(P) - 1
        for i in range(n_):
            f_ = i / n_
            w0 = (0.011 + 0.035 * f_ ** 1.2) * k
            seg = line([(xs[i], ys[i]), (xs[i + 1], ys[i + 1])], w0, soft=6.0)
            m = np.maximum(m, seg * (1.0 - 0.85 * f_ ** 0.8))
        m = np.maximum(m, ell(xs[3], ys[3], 0.022 * k, 0.016 * k, soft=6.0) * 0.9)
        m = blur(m, 0.007) * (0.45 + 0.9 * turb) * (YN < hyp + 0.002)
        m = np.clip(m * 1.3, 0, 1)
        lit = np.clip(m - shift(m, 0.006, 0.004), 0, 1)
        cv.over('#4a3a30', m * 0.75)
        cv.add('#d8b49a', np.clip(m * 0.45 + lit * 1.2, 0, 1))
    return fin(cv)


# ============================================================== 10. Valhalla (Callisto)
def hz_nw_valhalla():
    if MODE == 'icon':
        return icon_valhalla()
    cv = Canvas(60110)
    cv.fill('#000000')
    starfield(cv, 220, seed=10, bright=0.75)
    cx, cy, r = 0.5, 0.86, 0.66
    vy = 0.5
    ny = (cy - vy) / r
    pole = (0.0, ny, math.sqrt(1 - ny * ny))
    L = (-0.55, 0.45, 0.70)
    # Jupiter small and banded, far behind
    orb(cv, 0.84 if WIDE else 0.82, 0.11, 0.055, L, jupiter_tex(6, grs=False), pole=(0.1, 1, 0.1), limb=0.3)

    def tex(lat, lon, nb):
        th = np.degrees(math.pi / 2 - lat)          # angular distance from Valhalla's centre
        x, y, z = nb
        base = cmix('#5a5248', '#6e665a', fbm3(x * 4, y * 4, z * 4, 4, 3))
        base = cmix(base, '#463f37', sstep(0.6, 0.75, fbm3(x * 2, y * 2, z * 2, 3, 4)) * 0.5)
        thw = th + (fbm3(x * 5, y * 5, z * 5, 3, 5) - 0.5) * 2.0
        ringm = np.zeros(lat.shape)
        for k, rd in enumerate((11, 14, 17, 20.5, 24, 27.5, 31.5, 35.5, 40, 44.5)):
            seg = sstep(0.42, 0.6, fbm3(x * 7 + k, y * 7, z * 7, 3, 20 + k))
            ringm = np.maximum(ringm, (np.exp(-((thw - rd) / 0.4) ** 2) - 0.6 * np.exp(-((thw - rd - 0.9) / 0.4) ** 2))
                               * seg * (1 - 0.012 * rd))
        centre = sstep(10.0, 3.0, th + (fbm3(x * 6, y * 6, z * 6, 3, 7) - 0.5) * 3)
        halo = sstep(24.0, 6.0, th) * 0.35
        out = cmix(base, '#8a8072', halo)
        out = cmix(out, '#cbc5b8', centre)
        out = cmix(out, '#b6ad9d', np.clip(ringm, 0, 1) * 0.7)
        out = cmix(out, '#3a342e', np.clip(-ringm, 0, 1) * 0.6)
        f1, idv = worley3(x * 48, y * 48, z * 48, 41)
        spot = sstep(0.24, 0.1, f1) * (idv > 0.3)
        out = cmix(out, '#ece8de', spot * (0.55 + 0.45 * idv))
        f1b, idb = worley3(x * 11, y * 11, z * 11, 43)
        big = sstep(0.22, 0.1, f1b) * (idb > 0.7)
        out = cmix(out, '#f2eee6', big)
        out = cmix(out, '#a29a8c', sstep(0.42, 0.2, f1b) * (idb > 0.7) * 0.5)
        return out
    orb(cv, cx, cy, r, L, tex, pole=pole, limb=0.2, amb=0.03)
    cv.img = np.clip(cv.img * 1.12, 0, 1)
    return fin(cv)


# ============================================================== 15. Wunda (Umbriel)
def hz_nw_wunda():
    if MODE == 'icon':
        return icon_wunda()
    cv = Canvas(60115)
    cv.fill('#000000')
    starfield(cv, 240, seed=11, bright=0.75)
    L = (-0.62, 0.52, 0.58)
    sunburst(cv, -0.14 if WIDE else 0.07, 0.1, 0.006, halo=5.0, strength=0.9, spikes=0.8, nsp=4)
    # Uranus: pale, featureless, behind
    ux, uy, ur = 0.98, 0.34, 0.46
    utex = bands_tex([(-90, '#a6dcd8'), (-40, '#b4e6e2'), (0, '#bdeae6'), (40, '#b0e2de'), (90, '#9ed4d0')], warp=2, seed=3)
    disc, (nx, ny, nz), lam, _ = orb(cv, ux, uy, ur, L, utex, pole=(-0.97, 0.2, 0.1), limb=0.55, atmo='#9ef0ec',
                                     atmo_w=0.04, atmo_s=0.5, ret=True)
    # its thin dark rings, nearly edge-on
    for k, (a, b, wd, al) in enumerate(((1.75, 0.30, 0.0035, 0.75), (1.62, 0.28, 0.0022, 0.5), (1.54, 0.265, 0.0018, 0.45))):
        rg = rot(ring(ux, uy, ur * a, ur * b, wd), -76, ux, uy)
        front = rg * rot(rect(-2, uy, 3, 3), -76, ux, uy)
        back = rg - front
        cv.over('#1c2426', np.clip(back * disc * 0.0 + front * disc, 0, 1) * al)
        cv.add('#5a6668', np.clip(rg * (1 - disc), 0, 1) * al * 0.35)
        cv.mul(np.clip(back * disc, 0, 1), 0.0)
    # Umbriel in front
    cx, cy, r = 0.4, 0.56, 0.3
    wpos = nrm((-0.16, 0.72, 0.68))

    def tex(lat, lon, nb):
        x, y, z = nb
        base = cmix('#3e3c3a', '#4c4946', fbm3(x * 5, y * 5, z * 5, 4, 3))
        f1, idv = worley3(x * 7, y * 7, z * 7, 5)
        base = cmix(base, '#363432', sstep(0.32, 0.12, f1) * (idv > 0.55) * 0.45)
        base = cmix(base, '#55524e', np.exp(-((f1 - 0.36) / 0.06) ** 2) * (idv > 0.55) * 0.3)
        return base

    disc2, (nx2, ny2, nz2), lam2, _ = orb(cv, cx, cy, r, L, tex, pole=(0.0, 0.0, 1.0), limb=0.2, amb=0.008, ret=True)
    # Wunda: a bright ring on the crater floor near the top of the lit face (drawn larger than life)
    ca = np.clip(nx2 * wpos[0] + ny2 * wpos[1] + nz2 * wpos[2], -1, 1)
    ang = np.degrees(np.arccos(ca))
    crater = sstep(13.5, 11.0, ang)
    lamc = np.clip(lam2, 0, 1)
    shade = np.clip(lamc * 0.9 + 0.05, 0, 1)
    rim_l = np.exp(-((ang - 12.5) / 1.4) ** 2)
    cv.over(np.broadcast_to(cc('#2a2826'), (H, W, 3)) * shade[..., None], crater * disc2 * 0.6)
    cv.add('#6a6662', rim_l * disc2 * shade * 0.5)
    ringb = np.exp(-((ang - 6.6) / 1.35) ** 2)
    cv.over(np.clip(cc('#efe9dc') * (0.35 + 0.9 * shade)[..., None], 0, 1), np.clip(ringb * disc2 * 1.1, 0, 1))
    cv.add('#fff6e4', blur(ringb * disc2, 0.004) * 0.25)
    return fin(cv)


# ============================================================== 17. Great Dark Spot (Neptune)
def hz_nw_great_dark_spot():
    if MODE == 'icon':
        return icon_gds()
    cv = Canvas(60117)
    cv.fill('#000000')
    starfield(cv, 200, seed=12, bright=0.6)
    L = (-0.55, 0.25, 0.80)

    def tex(lat, lon, nb):
        la, lo = np.degrees(lat), (360.0 - np.degrees(lon)) % 360.0 - 180.0     # mirrored: the spot on the left
        x, y, z = nb
        base = bands_tex([(-90, '#2a4aa8'), (-62, '#3c62c4'), (-48, '#4b74d2'), (-30, '#3c64c8'), (-12, '#4a76d6'),
                          (8, '#5a86e0'), (30, '#4670d2'), (60, '#3a5ec4'), (90, '#2f50b0')],
                         warp=3, seed=5, scale=4, streak=0.18)(lat, lon, nb)
        # the Great Dark Spot, near the left limb at 20 S
        ex, ey = (lo + 70) / 16.0, (la + 20) / 7.5
        e = np.sqrt(ex * ex + ey * ey)
        out = cmix(base, '#1e2d6e', sstep(1.05, 0.75, e))
        out = cmix(out, '#141e52', sstep(0.6, 0.2, e) * 0.8)
        # bright companion clouds along its southern edge and trailing east
        ws = fbm3(x * 10, y * 10, z * 30, 3, 7)
        comp = np.exp(-((la + 27.5) / 1.6) ** 2) * sstep(-90, -76, lo) * sstep(-30, -48, lo)
        comp += np.exp(-((la + 13.5) / 1.2) ** 2) * sstep(-76, -66, lo) * sstep(-40, -54, lo) * 0.8
        out = cmix(out, '#f6f6fa', np.clip(comp * (0.5 + 0.8 * ws), 0, 1))
        # Scooter (white patch further south) and the small dark spot DS2 with a bright core
        s1 = np.sqrt(((lo + 42) / 6.0) ** 2 + ((la + 42) / 2.6) ** 2)
        out = cmix(out, '#eef0f8', sstep(1.0, 0.4, s1) * (0.6 + 0.4 * ws))
        s2 = np.sqrt(((lo + 18) / 6.5) ** 2 + ((la + 55) / 3.2) ** 2)
        out = cmix(out, '#223378', sstep(1.0, 0.6, s2))
        out = cmix(out, '#e8ecf8', sstep(0.35, 0.1, s2))
        # faint high streaks in the north
        st = np.exp(-((la - 27) / 1.0) ** 2) * sstep(0.5, 0.7, fbm3(x * 4, y * 4, z * 4, 3, 9))
        out = cmix(out, '#e6ecfa', st * 0.7)
        return out
    orb(cv, 0.5, 0.5, 0.41, L, tex, pole=(0.08, 0.9, -0.42), limb=0.5, atmo='#6f9cff', atmo_w=0.05, atmo_s=0.7, amb=0.01)
    cv.img = np.clip(cv.img * 0.95, 0, 1)
    return fin(cv)


# ============================================================== 11. Saturn's hexagon
def hex_r(phi, rv):
    """radius of a regular hexagon (circumradius rv) in direction phi."""
    a = (phi % (math.pi / 3)) - math.pi / 6
    return rv * math.cos(math.pi / 6) / np.cos(a)


def hz_nw_saturn_hexagon():
    if MODE == 'icon':
        return icon_hexagon()
    cv = Canvas(60111)
    R = 58232.0
    RV = 15200.0
    ROT = 0.35
    cam = Cam((2500, -14000, 62000), (0, 600, 0), f=1.25, yc=0.5)
    G = sphere_hit(cam, R)
    u, v = G['u'], G['v']
    rr = np.hypot(u, v)
    ph = np.arctan2(v, u)
    hr = hex_r(ph - ROT, RV)
    q = rr / hr                                     # 1 on the hexagon
    lat_band = rr / 1000.0
    out_c = bands_tex([(-90, '#e1cb9a')], 0)
    outside = np.stack([np.interp(rr, [0, 18000, 22000, 26000, 30000, 36000, 42000, 52000, 70000, 90000],
                                  [c[i] for c in [cc(h) for h in ('#d9bf86', '#e6d4a6', '#cdb17a', '#e9d8ae', '#d5b981',
                                                                  '#e4d0a2', '#cfb07a', '#e2cc9c', '#d8bd88', '#ccae7a')]])
                        for i in range(3)], -1)
    swirl = fbm2(rr / 500.0, ph * 9 * rr / 20000.0, 4, 3)
    outside = outside * (0.93 + 0.14 * swirl)[..., None]
    inner = cmix('#c49a5a', '#d8b878', sstep(0.15, 0.95, q))
    inner = inner * (0.9 + 0.2 * fbm2(u / 1500, v / 1500, 4, 5))[..., None]
    # central vortex with bright spiral arms
    vr = rr / 4400.0
    arm = 0.5 + 0.5 * np.cos(2 * ph + 3.2 * np.log(np.maximum(vr, 0.05)))
    vort = sstep(1.0, 0.25, vr)
    inner = cmix(inner, '#4e4236', sstep(0.75, 0.2, vr))
    inner = cmix(inner, '#e8d8a8', sstep(0.7, 0.92, arm) * vort * sstep(0.12, 0.3, vr) * 0.85)
    alb = np.where((q < 1)[..., None], inner, outside)
    # the band itself: a cream jet with crisp straight edges and fine streaks
    bw = 0.085
    band = sstep(1 - bw, 1 - bw + 0.02, q) * sstep(1 + bw, 1 + bw - 0.02, q)
    along = ph * hr / 1000.0
    fine = fbm2(along / 6.0, q * 60, 3, 7)
    bandc = cmix('#e2cc98', '#f4e8c4', sstep(0.3, 0.7, fine))
    alb = cmix(alb, bandc, band)
    edge = np.exp(-((q - (1 - bw)) / 0.01) ** 2) + np.exp(-((q - (1 + bw)) / 0.01) ** 2)
    alb = cmix(alb, '#a58e64', np.clip(edge, 0, 1) * 0.35)
    L = dirv(-35, 30)
    lam = lambert(G, L)
    mu = np.clip(-(G['D'] * G['Ns']).sum(-1), 0, 1)
    shade = (0.18 + 1.0 * lam) * (0.75 + 0.25 * mu ** 0.5)
    rgb = alb * shade[..., None]
    rgb = cmix(rgb, '#e8dcc0', (1 - mu) ** 5 * 0.45)
    cv.fill('#000000')
    starfield(cv, 140, seed=18, bright=0.6)
    # the rings beyond the limb: intersect each ray with the equatorial plane
    D = G['D']
    O = cam.pos
    zc = -R
    tpl = (zc - O[2]) / np.where(np.abs(D[..., 2]) > 1e-9, D[..., 2], -1e-9)
    Px, Py = O[0] + D[..., 0] * tpl, O[1] + D[..., 1] * tpl
    rho = np.hypot(Px, Py) / R
    ringp = (tpl > 0) & (rho > 1.11) & (rho < 2.27) & (~G['hit'])
    prof = np.interp(rho, [1.11, 1.24, 1.25, 1.52, 1.53, 1.6, 1.85, 1.95, 2.02, 2.06, 2.2, 2.27],
                     [0.15, 0.25, 0.45, 0.6, 0.85, 1.0, 0.9, 0.15, 0.12, 0.75, 0.7, 0.3])
    prof = prof * (0.85 + 0.15 * np.sin(rho * 400))
    rc = cmix('#c8b48c', '#efe3c4', np.clip(prof, 0, 1))
    # the planet's shadow on the rings
    Pr = np.stack([Px, Py, np.full(Px.shape, zc)], -1) - np.array([0.0, 0.0, zc])
    b_ = (Pr * L).sum(-1)
    c_ = (Pr * Pr).sum(-1) - R * R
    inshadow = (b_ < 0) & (b_ * b_ - c_ > 0)
    rlit = np.where(inshadow, 0.12, 1.0)
    cv.img = np.where(ringp[..., None], np.clip(rc * (prof * rlit)[..., None] * 0.95, 0, 1), cv.img).astype(np.float32)
    put(cv, G, rgb)
    return fin(cv)


# ============================================================== 13. Tiger Stripes (Enceladus)
def hz_nw_tiger_stripes():
    if MODE == 'icon':
        return icon_tiger()
    cv = Canvas(60113)
    cv.fill('#000000')
    starfield(cv, 200, seed=19, bright=0.6)
    L = nrm((-0.55, 0.5, -0.67))
    # Saturn: a pale banded crescent arc at the right edge, lit from behind on its left limb
    sx, sy, sr = (1.6, 0.4, 0.66) if WIDE else (1.36, 0.4, 0.5)
    orb(cv, sx, sy, sr, L, bands_tex([(-90, '#e4d4b0'), (-20, '#f0e4c4'), (0, '#faf0d6'), (25, '#e8d8b6'), (90, '#d8c8a4')],
                                   warp=3, seed=4), pole=(0.05, 1, 0.1), limb=0.0, amb=0.012, atmo='#fff0d0', atmo_w=0.03,
        atmo_s=1.0)
    # the rings: edge-on, a thin bright line across the background
    ry = sy
    rl = line([(XMIN - 0.1, ry + 0.035), (sx - sr * 0.99, ry)], 0.0028, soft=1.2)
    cv.add('#fff6e0', rl * hgrad('#5a5040', '#fff4dc', XMIN, sx - sr)[..., 0] * 0.9)
    cv.add('#fff0d0', blur(rl, 0.004) * 0.35)
    # Enceladus: a thin bright crescent
    cx, cy, r = 0.5, 0.36, 0.22
    tex = lambda lat, lon, nb: cmix('#e6eef4', '#f6fbff', fbm3(nb[0] * 6, nb[1] * 6, nb[2] * 6, 3, 2))
    disc = orb(cv, cx, cy, r, tuple(L), tex, pole=(0.1, 1, 0.25), limb=0.0, amb=0.025)
    cv.add('#d8e8ff', np.clip(blur(disc, 0.01) - disc, 0, 1) * 0.15)
    # the jets of the south polar region, backlit into a fan of light
    rng = np.random.default_rng(23)
    jets = Z()
    for i in range(44):
        pa = math.radians(90 + (i / 43.0 - 0.5) * 70 + rng.normal(0, 2.5))
        bx, by = cx + r * 0.985 * math.cos(pa), cy + r * 0.985 * math.sin(pa)
        a0 = pa + rng.normal(0, 0.05)
        ln = 0.16 + 0.3 * rng.random() ** 0.7
        ex, ey = bx + ln * math.cos(a0), by + ln * math.sin(a0)
        jl = line([(bx, by), (ex, ey)], 0.0018 + 0.0022 * rng.random(), soft=2.0)
        t = np.clip(np.hypot(XN - bx, YN - by) / ln, 0, 1)
        jets = np.maximum(jets, jl * (1 - t) ** 1.5 * (0.45 + 0.55 * rng.random()))
    jets = jets * (1 - disc)
    cv.add('#eaf2ff', np.clip(jets * 1.1, 0, 1))
    fan = np.clip(1 - np.hypot((XN - cx) / 0.3, (YN - (cy + r * 0.95)) / 0.4), 0, 1) ** 1.4 * (YN > cy + r * 0.55)
    cv.add('#bcd2ff', np.clip(blur(fan, 0.02) * 0.6, 0, 1) * (1 - disc))
    cv.add('#f0f6ff', np.clip(blur(jets, 0.006) * 1.2, 0, 1))
    return fin(cv)


# ============================================================== small bodies: signed-distance tracer
def sd_ell(P, c, rad):
    q = (P - np.asarray(c, F)) / np.asarray(rad, F)
    k0 = np.sqrt((q * q).sum(-1))
    q2 = (P - np.asarray(c, F)) / (np.asarray(rad, F) ** 2)
    k1 = np.sqrt((q2 * q2).sum(-1))
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-9)


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def sdf_trace(cam, sdf, bc, br, n=110, eps=0.004):
    Dg = cam.rays()
    sh = Dg.shape[:2]
    D = Dg.reshape(-1, 3)
    O = cam.pos
    t0, t1, ok = _interval(O, D, np.asarray(bc, F), br)
    act = np.where(ok & (t1 > 0))[0]
    t = np.maximum(t0, 0)[act]
    tend = t1[act]
    th = np.full(len(D), np.inf)
    for _ in range(n):
        if not len(act):
            break
        P = O + t[:, None] * D[act]
        d = sdf(P)
        hit = d < eps * np.maximum(t, 1.0) * 0.05 + eps
        th[act[hit]] = t[hit]
        keep = (~hit) & (t < tend)
        act, t, tend = act[keep], t[keep] + d[keep] * 0.8, tend[keep]
    hitm = np.isfinite(th)
    idx = np.where(hitm)[0]
    P = O + th[idx, None] * D[idx]
    e = 0.02
    nrmv = np.zeros((len(idx), 3))
    for k in range(3):
        dv = np.zeros(3); dv[k] = e
        nrmv[:, k] = sdf(P + dv) - sdf(P - dv)
    nrmv /= np.maximum(np.linalg.norm(nrmv, axis=1, keepdims=True), 1e-9)
    Pf = np.zeros((len(D), 3)); Pf[idx] = P
    Nf = np.zeros((len(D), 3)); Nf[idx] = nrmv
    return dict(hit=hitm.reshape(sh), P=Pf.reshape(sh + (3,)), n=Nf.reshape(sh + (3,)), D=Dg, idx=idx, sdf=sdf)


def sdf_shadow(G, L, n=40, k=10.0, tmax=40.0):
    idx = G['idx']
    P = G['P'].reshape(-1, 3)[idx] + G['n'].reshape(-1, 3)[idx] * 0.05
    L = nrm(L)
    res = np.ones(len(idx))
    t = np.full(len(idx), 0.08)
    for _ in range(n):
        d = G['sdf'](P + t[:, None] * L)
        res = np.minimum(res, np.clip(k * d / t, 0, 1))
        t = t + np.clip(d, 0.05, 2.0)
        if (t > tmax).all():
            break
    out = np.ones(G['hit'].size)
    out[idx] = res
    return out.reshape(G['hit'].shape)


def _rotz(P, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return np.stack([P[..., 0] * c - P[..., 1] * s, P[..., 0] * s + P[..., 1] * c, P[..., 2]], -1)


def _roty(P, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return np.stack([P[..., 0] * c + P[..., 2] * s, P[..., 1], -P[..., 0] * s + P[..., 2] * c], -1)


# ============================================================== 18. Halley's Comet
def halley_sdf(P):
    Q = _roty(P, 24)
    d = smin(sd_ell(Q, (-3.4, 0.0, 0.2), (4.9, 3.9, 3.7)), sd_ell(Q, (3.9, 0.2, -0.2), (4.2, 3.4, 3.3)), 1.6)
    for (c, rad) in (((-6.5, -1.5, 2.0), 1.6), ((1.2, -2.8, 1.8), 1.4), ((5.5, -1.8, 2.2), 1.2), ((-1.5, -2.0, -2.6), 1.5),
                     ((7.4, 0.5, 0.4), 1.3)):
        d = smin(d, np.sqrt(((Q - np.asarray(c)) ** 2).sum(-1)) - rad, 0.9)
    for (c, rad) in (((-3.0, -3.9, 0.8), 1.3), ((3.0, -3.1, -1.2), 1.0)):
        d = smax(d, -(np.sqrt(((Q - np.asarray(c)) ** 2).sum(-1)) - rad), 0.5)
    d = d - (fbm3(Q[..., 0] * 0.35, Q[..., 1] * 0.35, Q[..., 2] * 0.35, 3, 5) - 0.5) * 1.1
    return d


def hz_nw_halley():
    if MODE == 'icon':
        return icon_halley()
    cv = Canvas(60118)
    cam = Cam((0.0, -42.0, 0.0), (0.4, 0.0, 0.3), f=1.7, yc=0.52)
    L = nrm((-0.86, 0.38, 0.34))
    # coma and the Sun's glare from the left
    cv.fill('#020306')
    starfield(cv, 120, seed=24, bright=0.45)
    sxx, syy = (-0.5, 0.36)
    d = np.hypot(XN - sxx, YN - syy)
    cv.add('#fff0d2', np.clip(1 - d / 1.7, 0, 1) ** 2.2 * 0.75)
    cx_, cy_, _ = cam.project(np.array([0.0, 0.0, 0.0]))
    dn = np.hypot((XN - (cx_ - 0.08)) / 1.0, (YN - cy_) / 0.8)
    cv.add('#cfdcf2', np.clip(1 - dn / 0.75, 0, 1) ** 1.6 * 0.45)
    # jets from the sunlit side, fanning towards the Sun
    rng = np.random.default_rng(25)
    jets = Z()
    for i in range(14):
        P0 = np.array([rng.uniform(-7.5, 4), rng.uniform(-2, 1), rng.uniform(-1.5, 3.2)])
        dirj = nrm(L + rng.normal(0, 0.3, 3))
        dirj = nrm(np.array([min(dirj[0], -0.55), dirj[1], np.clip(dirj[2], -0.5, 0.5)]))
        P1 = P0 + dirj * rng.uniform(16, 34)
        xs, ys, _ = cam.project(np.array([P0, P1]))
        w = 0.01 + 0.012 * rng.random()
        m = line([(xs[0], ys[0]), (xs[1], ys[1])], w, soft=3.0)
        t = np.clip(np.hypot(XN - xs[0], YN - ys[0]) / max(1e-3, math.hypot(xs[1] - xs[0], ys[1] - ys[0])), 0, 1)
        jets = np.maximum(jets, m * (1 - t) ** 1.1 * (0.45 + 0.55 * rng.random()))
    cv.add('#f4f4ec', np.clip(blur(jets, 0.012) * 1.25, 0, 1))
    cv.add('#ffffff', np.clip(blur(jets, 0.003) * 0.55, 0, 1))
    G = sdf_trace(cam, halley_sdf, (0, 0, 0), 12.0)
    sh = sdf_shadow(G, L)
    n = G['n']
    lam = np.clip((n * L).sum(-1), 0, 1) * sh
    P = G['P']
    alb = cmix('#1d1b19', '#2c2926', fbm3(P[..., 0] * 0.6, P[..., 1] * 0.6, P[..., 2] * 0.6, 3, 31))
    alb = cmix(alb, '#46413b', sstep(0.6, 0.72, fbm3(P[..., 0] * 0.3, P[..., 1] * 0.3, P[..., 2] * 0.3, 3, 32)) * 0.7)
    rim = (1 - np.clip(-(n * G['D']).sum(-1), 0, 1)) ** 2
    rgb = alb * (lam[..., None] * 7.0 * cc('#fff2dc') + 0.22) + cc('#2a3040') * (rim * 0.25)[..., None]
    put(cv, G, rgb)
    # bright sources where the jets leave the surface
    cv.add('#fffaf0', np.clip(blur(jets * (1 - G['hit']), 0.002) * 0.6, 0, 1))
    return fin(cv)


# ============================================================== 19. Arrokoth
def arrokoth_sdf(P):
    Q = _rotz(_roty(P, -14), 32)
    Q = np.stack([Q[..., 0], Q[..., 2], -Q[..., 1]], -1)   # flattening axis towards the viewer ...
    Q = np.stack([Q[..., 0], Q[..., 1] * 0.766 - Q[..., 2] * 0.643, Q[..., 1] * 0.643 + Q[..., 2] * 0.766], -1)  # ... tilted 40 deg
    a = sd_ell(Q, (-6.5, 0.0, 0.0), (10.5, 10.0, 6.0))
    b = sd_ell(Q, (9.9, 0.3, 0.0), (7.0, 6.7, 6.6))
    d = smin(a, b, 1.2)
    rng = np.random.default_rng(7)
    for i in range(11):
        ang = rng.uniform(0, 2 * math.pi)
        rr = rng.uniform(2.0, 7.5)
        c = (-6.5 + rr * math.cos(ang), rr * math.sin(ang) * 0.95, 4.6 * math.sqrt(max(0.05, 1 - (rr / 10.5) ** 2)))
        d = smin(d, sd_ell(Q, c, (2.6, 2.4, 1.5)), 0.8)
    d = smax(d, -(np.sqrt(((Q - np.array([17.2, 0.6, 1.2])) ** 2).sum(-1)) - 3.6), 0.6)
    d = d - (fbm3(Q[..., 0] * 0.4, Q[..., 1] * 0.4, Q[..., 2] * 0.4, 2, 9) - 0.5) * 0.5
    return d


def hz_nw_arrokoth():
    if MODE == 'icon':
        return icon_arrokoth()
    cv = Canvas(60119)
    cv.fill('#000000')
    starfield(cv, 420, seed=26, bright=0.9, big=0.06)
    cam = Cam((0.0, -66.0, 0.0), (2.0, 0.0, 0.0), f=1.45, yc=0.5)
    L = nrm((-0.78, -0.3, 0.55))
    G = sdf_trace(cam, arrokoth_sdf, (2, 0, 0), 22.0)
    sh = sdf_shadow(G, L, tmax=60.0)
    n = G['n']
    lam = np.clip((n * L).sum(-1), 0, 1) * sh
    P = G['P']
    alb = cmix('#7a3a2a', '#9a5038', fbm3(P[..., 0] * 0.25, P[..., 1] * 0.25, P[..., 2] * 0.25, 3, 41))
    alb = cmix(alb, '#6e3426', sstep(0.62, 0.75, fbm3(P[..., 0] * 0.5, P[..., 1] * 0.5, P[..., 2] * 0.5, 3, 42)) * 0.5)
    Q = _rotz(_roty(P, -14), 32)
    Q = np.stack([Q[..., 0], Q[..., 2], -Q[..., 1]], -1)
    Q = np.stack([Q[..., 0], Q[..., 1] * 0.766 - Q[..., 2] * 0.643, Q[..., 1] * 0.643 + Q[..., 2] * 0.766], -1)
    neck = np.exp(-((Q[..., 0] - 3.2) / 1.6) ** 2)
    alb = cmix(alb, '#caa088', neck * 0.75)
    rgb = alb * (lam[..., None] * 1.7 * cc('#fff1e0') + 0.07)
    put(cv, G, rgb)
    return fin(cv)


# ============================================================== buttons (64 px, fin(cv, 'jade'))
def relief(h, L=(-0.6, -0.7), elev=35.0, k=1.0, steps=40, shadow=True):
    """2.5D lighting of a screen-space height field h (units: picture heights). -> light factor (1 = level ground)."""
    px = 1.0 / U
    gy, gx = np.gradient(h, px)
    nx, ny, nz = -gx * k, -gy * k, np.ones_like(h)
    nn = np.sqrt(nx * nx + ny * ny + 1)
    lx, ly = L
    ce, se = math.cos(math.radians(elev)), math.sin(math.radians(elev))
    ln = math.hypot(lx, ly)
    Lv = (lx / ln * ce, ly / ln * ce, se)
    lam = np.clip((nx * Lv[0] + ny * Lv[1] + nz * Lv[2]) / nn, 0, 1) / se
    if shadow:
        sh = np.ones_like(h)
        tn = se / ce
        for i in range(1, steps + 1):
            d = i * 1.5
            hs = ndi.shift(h, (-Lv[1] / ce * d, -Lv[0] / ce * d), order=1, mode='nearest')
            sh = np.minimum(sh, np.clip(1 - (hs * k - h * k - d * px * tn) / (2 * px), 0, 1))
        lam = lam * sh
    return lam


def icon_shackleton():
    cv = Canvas(60202)
    cx, cy, rx, ry = 0.5, 0.55, 0.33, 0.27
    q = np.hypot((XN - cx) / rx, (YN - cy) / ry)
    h = np.where(q < 1, -0.16 * (1 - np.minimum(q, 1) ** 2) ** 0.6, 0.02 * np.exp(-(q - 1) * 3))
    h = h + (noise(cv.rng, 10, 3) - 0.5) * 0.01
    for i in range(9):
        x, y = cv.rng.uniform(0.12, 0.88), cv.rng.uniform(0.12, 0.9)
        if math.hypot((x - cx) / rx, (y - cy) / ry) < 1.25:
            continue
        rr_ = cv.rng.uniform(0.025, 0.05)
        d = np.hypot((XN - x) / rr_, (YN - y) / (rr_ * 0.8))
        h = h - 0.02 * np.clip(1 - d ** 2, 0, 1)
    lam = relief(h, L=(0.95, -0.3), elev=10.0)
    ground = cmix('#7c7a76', '#9a9893', noise(cv.rng, 6, 3))
    rgb = ground * np.clip(lam, 0, 1.6)[..., None] * 0.95
    cv.img = np.clip(rgb, 0, 1).astype(np.float32)
    pit = ell(cx, cy, rx * 0.97, ry * 0.97, soft=1.5)
    cv.over('#06070a', pit)
    cv.over('#1c2433', ell(cx + 0.02, cy + 0.05, rx * 0.45, ry * 0.3, soft=8.0) * 0.8)
    # the sunlit arc of the rim (inner wall facing the Sun, on the left)
    arcm = np.clip(ell(cx, cy, rx * 0.99, ry * 0.99, soft=1.0) - ell(cx + 0.045, cy + 0.01, rx * 0.97, ry * 0.95, soft=1.5), 0, 1)
    arcm *= sstep(cx + 0.05, cx - 0.12, XN)
    cv.over('#f4f0e2', arcm)
    cv.glow(arcm, '#fff4d0', 0.01, 0.6)
    return fin(cv, 'jade')


def icon_caloris():
    cv = Canvas(60203)
    rng = np.random.default_rng(3)
    cx, cy, R0 = 0.5, 0.52, 0.31
    r = np.hypot(XN - cx, YN - cy)
    ph = np.arctan2(YN - cy, XN - cx)
    h = np.zeros((H, W))
    for i in range(14):
        x, y = rng.uniform(0.08, 0.92), rng.uniform(0.08, 0.92)
        if math.hypot(x - cx, y - cy) < R0 + 0.08:
            continue
        rr_ = rng.uniform(0.02, 0.045)
        d = np.hypot(XN - x, YN - y) / rr_
        h = h - 0.012 * np.clip(1 - d ** 2, 0, 1) + 0.004 * np.exp(-((d - 1) / 0.2) ** 2)
    rn = 1 - np.abs(2 * noise(cv.rng, 22, 3) - 1)
    ringh = np.exp(-((r - R0) / 0.04) ** 2) * (0.35 + 0.65 * sstep(0.4, 0.9, rn))
    h = h + 0.05 * ringh
    tr = np.zeros((H, W))
    for i in range(18):
        a = i * 2 * math.pi / 18 + rng.normal(0, 0.06)
        Ln = rng.uniform(0.13, 0.21)
        al = r * np.cos(ph - a)
        dp = np.abs(r * np.sin(ph - a))
        tr = np.maximum(tr, np.exp(-(dp / 0.0065) ** 2) * sstep(0.025, 0.04, al) * sstep(Ln, Ln - 0.04, al))
    h = h - 0.006 * tr
    lam = relief(h, L=(-0.7, -0.6), elev=30.0)
    outside = cmix('#6e6760', '#827a72', noise(cv.rng, 8, 3))
    plain = cmix('#b49e80', '#c6b08e', noise(cv.rng, 6, 3))
    alb = cmix(outside, plain, sstep(R0 + 0.01, R0 - 0.02, r))
    alb = cmix(alb, '#6a645e', ringh * 0.8)
    alb = cmix(alb, '#3c3632', tr)
    rgb = alb * np.clip(lam, 0, 1.5)[..., None]
    cv.img = np.clip(rgb, 0, 1).astype(np.float32)
    cv.shape(ell(cx, cy, 0.026), '#d8ccb4', bevel=0.012, depth=-1.0, shadow=0, outline=0.5, ow=0.006)
    return fin(cv, 'jade')


def maxwell_height(uu, vv):
    """Heights in km: a lava plain, from v = 7 on the steep scarp, the range with its main summit a little left of the middle."""
    wx = uu + 3.2 * (fbm2(uu / 6.0, vv / 6.0, 3, 61) - 0.5)
    wy = vv + 3.2 * (fbm2(uu / 6.0 + 9.3, vv / 6.0 + 3.1, 3, 62) - 0.5)
    rdg = lambda s, o, sd: 1 - np.abs(2 * fbm2(wx / s, wy / (s * 1.25), o, sd) - 1)
    a, b, c_ = rdg(9.0, 2, 63), rdg(3.6, 3, 64), rdg(1.3, 3, 65)
    base = sstep(7.0, 25.0, vv + 2.2 * np.sin(uu / 4.3 + 0.6) + 4.0 * (fbm2(uu / 5.0, 0.7, 2, 66) - 0.5))
    peak = np.exp(-((uu + 2.6) / 7.5) ** 2) + 0.62 * np.exp(-((uu - 13.0) / 6.0) ** 2) + 0.55 * np.exp(-((uu + 20.0) / 7.0) ** 2)
    h = base * (2.6 + 5.4 * peak + 2.6 * (a - 0.55) + 2.0 * (b - 0.55) * (0.35 + 0.65 * base) + 0.62 * (c_ - 0.5))
    slab = np.abs(2 * fbm2(uu / 0.55, vv / 0.55, 2, 67) - 1)
    h = h + (1 - base) * (0.045 * (fbm2(uu / 1.6, vv / 1.6, 3, 68) - 0.5) + 0.016 * sstep(0.02, 0.10, slab))
    return h


def maxwell_scene(cv, cam_at, look, f, yc, xc=0.5, n=170, nmap=1500, wide=22.0):
    R = 6052.0
    mm = HMap(maxwell_height, -wide * 1.6, wide * 1.6, -3, 46, n=nmap)
    soft = HMap(lambda u_, v_: ndi.gaussian_filter(mm.g, nmap / 170.0) - mm.g, -wide * 1.6, wide * 1.6, -3, 46, n=nmap)
    T = Terrain(R, [mm], -1.2, 13.0)
    z0 = float(mm.h(np.array([cam_at[0]]), np.array([cam_at[1]]))[0])
    cam = Cam((cam_at[0], cam_at[1], z0 + cam_at[2]), look, f=f, yc=yc, xc=xc)
    G = trace(cam, T, n=n, power=1.9)
    L = nrm((-0.66, -0.36, 0.62))
    sh = shadows(G, L, n=26, maxd=16.0)
    u, v, alt, nn = G['u'], G['v'], np.where(G['hit'], G['alt'], 0), G['n']
    lam = np.clip((nn * L).sum(-1), 0, 1)
    cav = np.clip(soft.h(u, v) / 0.55, -1, 1)                                                 # > 0 in gullies, < 0 on crests
    rock = cmix('#4c2f1e', '#8f5c36', fbm2(u / 1.4, v / 1.4 + alt * 1.1, 4, 41))
    rock = cmix(rock, '#a9713f', sstep(0.55, 0.75, fbm2(u / 0.35, alt * 2.6 + v / 0.9, 3, 42)) * 0.45)
    plain = cmix('#6b3f22', '#a5683a', fbm2(u / 0.9, v / 0.9, 4, 43))
    crack = sstep(0.050, 0.012, np.abs(2 * fbm2(u / 0.55, v / 0.55, 2, 67) - 1)) * sstep(9.0, 3.0, G['t'])
    plain = plain * (1 - 0.55 * crack)[..., None]
    alb = cmix(plain, rock, sstep(0.10, 0.55, alt))
    flat = sstep(0.42, 0.74, nn[..., 2])
    line_ = 4.15 + 1.3 * (fbm2(u / 2.4, v / 2.4, 4, 44) - 0.5) * 2
    frost = sstep(line_ - 0.25, line_ + 0.75, alt) * (0.30 + 0.70 * flat) * (1 - 0.35 * np.clip(cav, 0, 1))
    alb = cmix(alb, '#f1ede2', np.clip(frost * 1.12, 0, 1))
    light = 0.40 + 0.95 * lam * (0.30 + 0.70 * sh) - 0.20 * np.clip(cav, 0, 1) + 0.12 * np.clip(-cav, 0, 1)
    rgb = alb * light[..., None] * cc('#ffdca4') * 1.12
    rgb = rgb + cc('#fffaf0') * (frost * lam ** 5 * sh * 0.30)[..., None]
    # the sky: the lit underside of the clouds
    D = G['D']
    tz = 9.0 / np.maximum(D[..., 2], 1e-3)
    cx_, cy_ = D[..., 0] * tz, D[..., 1] * tz
    el = np.clip(D[..., 2], 0, 1)
    cl = fbm2(cx_ / 11.0, cy_ / 6.5, 5, 51)
    sky = cmix('#c8702c', '#f2ae52', sstep(0.05, 0.60, el))
    sky = cmix(sky, '#ffe3a0', sstep(0.52, 0.76, cl) * 0.75 * sstep(0.10, 0.34, el))
    sky = cmix(sky, '#a9581f', sstep(0.48, 0.28, cl) * 0.60 * sstep(0.02, 0.16, el))
    sky = cmix(sky, '#ffcf80', 0.45 * np.exp(-((XN - 0.08) / 0.42) ** 2 - ((el - 0.10) / 0.10) ** 2))
    cv.img = np.clip(sky, 0, 1).astype(np.float32)
    put(cv, G, rgb)
    t = np.where(G['hit'], G['t'], 60.0)
    fog = (1 - np.exp(-(t / 46.0) ** 1.35)) * (0.55 + 0.45 * np.exp(-np.clip(alt, 0, 20) / 2.6))
    cv.img = (cv.img * (1 - (fog * G['hit'])[..., None]) + cc('#d98d44') * (fog * G['hit'])[..., None]).astype(np.float32)
    return cam, G, z0


def icon_maxwell():
    cv = Canvas(60204)
    maxwell_scene(cv, (0.0, -1.5, 0.30), (0.9, 20.0, 3.5), 1.60, 0.57, nmap=1100, n=130)
    return fin(cv, 'jade')


def icon_olympus():
    cv = Canvas(60205)
    cv.fill(vgrad('#c89870', '#ecc49a', 0.0, 0.55))
    cv.add('#fff6e8', ell(0.8, 0.16, 0.03, soft=1.5))
    cv.over(vgrad('#b86a3e', '#8e4a2c', 0.55, 1.0), band(0.55, 1.0))
    cx, by = 0.5, 0.74
    dome = inter(ell(cx, by, 0.42, 0.33), rect(-1, -1, 2, by))
    cliff = union(rect(cx - 0.42, by - 0.005, cx + 0.42, by + 0.07), ell(cx, by + 0.07, 0.42, 0.04))
    cv.shape(cliff, '#7a4430', bevel=0.012, gloss=0.1, shadow=0.45, outline=0.55)
    cv.shape(dome, rgrad(cx - 0.12, by - 0.25, 0.5, '#e09060', '#a85a34'), bevel=0.05, gloss=0.25, shadow=0.0, outline=0.55)
    rays = Z()
    for i in range(9):
        a = math.radians(200 + i * 17.5)
        rays = union(rays, line([(cx + 0.09 * math.cos(a), by - 0.27), (cx + 0.38 * math.cos(a), by - 0.02)], 0.006))
    cv.over('#8a4e30', rays * dome * 0.35)
    for (x, y, rx, ry) in ((cx, by - 0.30, 0.07, 0.022), (cx + 0.07, by - 0.295, 0.035, 0.013), (cx - 0.065, by - 0.293, 0.032, 0.012)):
        cv.shape(ell(x, y, rx, ry), '#4a2a1c', bevel=0.008, depth=-1.2, gloss=0, shadow=0, outline=0.4, ow=0.005)
    return fin(cv, 'jade')


def icon_valles():
    cv = Canvas(60206)
    # plateau seen from above at an angle; a branching canyon cut into it
    t = (XN - 0.5) * 0.8 + (YN - 0.5) * 0.6
    n_ = -(XN - 0.5) * 0.6 + (YN - 0.5) * 0.8
    wob = (noise(cv.rng, 7, 3) - 0.5) * 0.05
    main = np.clip((0.15 - np.abs(n_ + wob + 0.03 * np.sin(t * 9))) / 0.1, 0, 1)
    side = np.clip((0.06 - np.abs(n_ - 0.24 + wob + 0.03 * np.sin(t * 7 + 1))) / 0.04, 0, 1) * sstep(-0.4, -0.2, t) * sstep(0.3, 0.12, t)
    can = np.clip(np.maximum(main, side), 0, 1)
    h = -0.07 * can + (noise(cv.rng, 10, 3) - 0.5) * 0.006
    lam = relief(h, L=(-0.75, -0.55), elev=32.0)
    plat = cmix('#c27a48', '#d68c54', noise(cv.rng, 5, 3))
    depth = can
    strata = 0.5 + 0.5 * np.sin(depth * 30)
    wall = cmix('#7a4a32', '#d8b48a', sstep(0.35, 0.65, strata))
    floor = cmix('#4e362c', '#664438', noise(cv.rng, 12, 2))
    alb = cmix(plat, wall, sstep(0.02, 0.1, depth))
    alb = cmix(alb, floor, sstep(0.9, 0.99, depth))
    rgb = alb * (0.12 + 0.88 * np.clip(lam, 0, 1.4))[..., None]
    cv.img = np.clip(rgb, 0, 1).astype(np.float32)
    return fin(cv, 'jade')


def icon_grs():
    cv = Canvas(60207)
    u = (XN.astype(F) - 0.5) * 34000.0
    v = -(YN.astype(F) - 0.52) * 34000.0
    alb = grs_clouds(u, v)
    m = alb.mean(-1, keepdims=True)
    alb = np.clip(m + (alb - m) * 1.35, 0, 1)
    cv.img = np.clip(alb * (1.02 - 0.12 * (YN - 0.5)[..., None]), 0, 1).astype(np.float32)
    q = np.hypot((XN - 0.5) / 0.245, (YN - 0.52) / 0.168)
    cv.over('#f6ead2', np.exp(-((q - 1.03) / 0.07) ** 2) * 0.9)
    cv.mul(np.exp(-((q - 1.16) / 0.05) ** 2), 0.25)
    return fin(cv, 'jade')


def icon_loki():
    cv = Canvas(60208)
    s = 260.0
    u = (XN.astype(F) - 0.5) * s
    v = -(YN.astype(F) - 0.52) * s
    sd = loki_sd(u, v)
    lake = sstep(-0.6, 0.6, sd)
    n1 = fbm2(u / 60, v / 60, 4, 11)
    alb = cmix('#d6be52', '#e8d470', n1)
    alb = cmix(alb, '#f0ecd8', sstep(0.6, 0.72, fbm2(u / 30, v / 30, 3, 12)) * 0.8)
    alb = cmix(alb, '#c8682c', sstep(0.62, 0.75, fbm2(u / 90, v / 30, 3, 13)) * 0.8)
    isl = sstep(-2, 2, -sd) * sstep(55, 35, np.hypot(u + 6, v - 2))
    alb = cmix(alb, '#cfc59a', isl)
    alb = cmix(alb, '#141110', lake)
    cv.img = np.clip(alb, 0, 1).astype(np.float32)
    cv.mul(np.clip(shift(lake, 0.006, 0.008) - lake, 0, 1), 0.35)
    glow = lake * np.exp(-((sd - 2.0) / 2.2) ** 2)
    cv.add('#ff6a18', np.clip(glow * 1.4, 0, 1))
    cv.add('#ff4a10', np.clip(blur(glow, 0.008) * 1.8, 0, 1) * 0.7)
    cv.add('#ffd27a', np.clip(glow - 0.5, 0, 1) * 1.4)
    return fin(cv, 'jade')


def icon_conamara():
    cv = Canvas(60209)
    x, y = XN.astype(F) * 4.2, YN.astype(F) * 4.2
    f1, f2, idv = worley2(x + 0.3, y + 0.1, 41)
    border = (f2 - f1) * 0.5
    gap = 0.035 + 0.04 * idv
    plate = sstep(gap, gap + 0.02, border)
    h = plate * (0.012 + 0.006 * idv) + (noise(cv.rng, 30, 2) - 0.5) * 0.004 * (1 - plate)
    lam = relief(h, L=(-0.7, -0.6), elev=40.0)
    pc = cmix('#dfe8f0', '#f2f6fa', idv)
    gr = 0.5 + 0.5 * np.sin((XN * 0.8 + YN * 0.6) * 90 + idv * 9)
    pc = cmix(pc, '#c8d4de', gr * 0.35)
    mt = cmix('#8a4e30', '#a8603a', noise(cv.rng, 20, 3))
    alb = cmix(mt, pc, plate)
    cv.img = np.clip(alb * np.clip(lam, 0, 1.4)[..., None], 0, 1).astype(np.float32)
    return fin(cv, 'jade')


def icon_valhalla():
    cv = Canvas(60210)
    cx, cy = 0.5, 0.5
    r = np.hypot(XN - cx, YN - cy)
    base = cmix('#4c453d', '#615950', noise(cv.rng, 8, 3))
    cv.img = base.astype(np.float32)
    rw = r + (noise(cv.rng, 6, 2) - 0.5) * 0.02
    ringm = Z()
    for k, rd in enumerate((0.19, 0.25, 0.31, 0.37, 0.43)):
        seg = sstep(0.4, 0.55, noise(cv.rng, 5, 2))
        ringm = np.maximum(ringm, np.exp(-((rw - rd) / 0.008) ** 2) * seg)
    cv.over('#b8ae9c', ringm * 0.85)
    cv.over('#8a8072', sstep(0.3, 0.1, r) * 0.6)
    cv.over('#d8d2c4', sstep(0.13, 0.06, rw))
    rng = np.random.default_rng(10)
    dots = Z()
    for i in range(60):
        x, y = rng.uniform(0.07, 0.93), rng.uniform(0.07, 0.93)
        dots = np.maximum(dots, ell(x, y, rng.uniform(0.006, 0.012), soft=1.0))
    cv.over('#f4f0e8', dots)
    return fin(cv, 'jade')


def icon_hexagon():
    cv = Canvas(60211)
    x, y = XN - 0.5, YN - 0.5
    rr = np.hypot(x, y)
    ph = np.arctan2(y, x)
    bandsx = 0.5 + 0.5 * np.sin(rr * 55 + (noise(cv.rng, 4, 2) - 0.5) * 2)
    outside = cmix('#d6b77c', '#e8d4a4', bandsx)
    q = rr / hex_r(ph - 0.35, 0.36)
    inner = cmix('#b88a48', '#d4ac66', sstep(0.1, 0.9, q))
    alb = np.where((q < 1)[..., None], inner, outside)
    bw = 0.12
    bandm = sstep(1 - bw, 1 - bw + 0.03, q) * sstep(1 + bw, 1 + bw - 0.03, q)
    alb = cmix(alb, '#f4e8c4', bandm)
    alb = cmix(alb, '#9a845a', (np.exp(-((q - 1 + bw) / 0.015) ** 2) + np.exp(-((q - 1 - bw) / 0.015) ** 2)) * 0.6)
    vr = rr / 0.07
    arm = 0.5 + 0.5 * np.cos(2 * ph + 3.0 * np.log(np.maximum(vr, 0.05)))
    alb = cmix(alb, '#3e3228', sstep(0.8, 0.2, vr))
    alb = cmix(alb, '#efe2b8', sstep(0.65, 0.9, arm) * sstep(1.3, 0.5, vr) * sstep(0.15, 0.35, vr))
    cv.img = np.clip(alb * (1.08 - 0.25 * rr)[..., None], 0, 1).astype(np.float32)
    return fin(cv, 'jade')


def icon_shangri():
    cv = Canvas(60212)
    hz = 0.4
    cv.fill(vgrad('#8a4e20', '#f0a850', 0.0, hz))
    vx = 0.5
    cv.over(vgrad('#8a6a48', '#6a5038', hz, 1.0), band(hz, 1.0))
    for i, xb in enumerate((-0.45, -0.05, 0.3, 0.68, 1.1, 1.5)):
        crest = [(vx + (xb - vx) * t, hz + (1.0 - hz) * t) for t in np.linspace(0.0, 1.05, 12)]
        lit = [(x - 0.13 * (y - hz) / (1 - hz), y) for (x, y) in crest]
        dark = [(x + 0.13 * (y - hz) / (1 - hz), y) for (x, y) in crest]
        cv.over('#4a382a', poly(crest + dark[::-1]))
        cv.over('#2a1e16', poly(lit + crest[::-1]))
        cv.over('#7a6046', line(crest, 0.006) * sstep(hz, hz + 0.1, YN))
    cv.over('#d08a40', band(hz - 0.01, hz + 0.05) * np.clip(1 - (YN - hz) / 0.05, 0, 1) * 0.7)
    cv.add('#ffb860', np.clip(1 - np.abs(YN - hz) / 0.25, 0, 1) ** 2 * 0.25)
    return fin(cv, 'jade')


def icon_tiger():
    cv = Canvas(60213)
    hz = 0.6
    cv.fill('#020306')
    starfield(cv, 50, seed=4, bright=0.6)
    gm = band(hz, 1.0)
    cv.over(vgrad('#dfe9f0', '#ffffff', hz, 1.0), gm)
    stripes = Z()
    jets = Z()
    rng = np.random.default_rng(13)
    for i, (yb, w) in enumerate(((0.635, 0.011), (0.69, 0.015), (0.77, 0.02), (0.88, 0.026))):
        pts = [(x, yb + 0.03 * math.sin(x * 5 + i) * (yb - hz) * 3) for x in np.linspace(-0.1, 1.1, 14)]
        stripes = union(stripes, line(pts, w))
        for xj in np.linspace(0.12 + 0.05 * i, 0.88, 3):
            y0 = yb + 0.03 * math.sin(xj * 5 + i) * (yb - hz) * 3
            top = y0 - (0.38 + 0.12 * rng.random()) * (0.75 + (yb - hz))
            for dx in (-0.035, 0.0, 0.035):
                jets = np.maximum(jets, line([(xj, y0), (xj + dx, top)], 0.008, soft=2.0)
                                  * np.clip((YN - top) / (y0 - top), 0, 1) ** 0.6 * (YN < hz + 0.01))
    cv.shape(stripes * gm, '#3fa6a8', bevel=0.006, depth=-1.0, gloss=0.1, shadow=0, outline=0.35, ow=0.004)
    cv.add('#cfe8ff', np.clip(blur(jets, 0.02) * 1.2, 0, 1))
    cv.add('#ffffff', np.clip(jets * 1.1, 0, 1))
    return fin(cv, 'jade')


def icon_wunda():
    cv = Canvas(60214)
    cv.fill(rgrad(0.4, 0.35, 0.9, '#3a3836', '#141312'))
    n = noise(cv.rng, 12, 3)
    cv.img = np.clip(cv.img * (0.85 + 0.3 * n[..., None]), 0, 1)
    cx, cy = 0.5, 0.52
    bowl = ell(cx, cy, 0.37, 0.33)
    cv.shape(bowl, '#4a4744', bevel=0.06, depth=-1.0, gloss=0.05, shadow=0.0, outline=0.55)
    q = np.hypot((XN - cx) / 0.24, (YN - cy) / 0.215)
    ringm = np.exp(-((q - 1.0) / 0.17) ** 2)
    cv.over('#ece4d2', ringm * 0.95)
    cv.glow(ringm, '#fff4dc', 0.025, 0.55)
    return fin(cv, 'jade')


def icon_gds():
    cv = Canvas(60215)
    cv.fill('#02040c')
    starfield(cv, 60, seed=9, bright=0.8)

    def tex(lat, lon, nb):
        la, lo = np.degrees(lat), (360.0 - np.degrees(lon)) % 360.0 - 180.0
        x, y, z = nb
        base = bands_tex([(-90, '#2a50b8'), (-62, '#3f6cd4'), (-46, '#5484e4'), (-30, '#4070d6'), (-10, '#5c90ec'), (8, '#6ea2f4'), (30, '#4c7ce0'),
                          (60, '#3d68d0'), (90, '#3056bc')], warp=5, seed=5, scale=4, streak=0.30)(lat, lon, nb)
        ex, ey = (lo + 82) / 27.0, (la + 14) / 13.5
        e = np.sqrt(ex * ex + ey * ey)
        swirl = 0.5 + 0.5 * np.sin(e * 9 - 2.2 * np.arctan2(ey, ex))
        out = cmix(base, '#8cb8fa', sstep(1.36, 1.12, e) * sstep(0.9, 1.1, e) * 0.55)
        out = cmix(out, '#1b2c80', sstep(1.08, 0.86, e))
        out = cmix(out, '#0e1650', sstep(0.8, 0.2, e) * (0.55 + 0.35 * swirl))
        ws = fbm3(x * 8, y * 8, z * 20, 3, 7)
        c = np.exp(-((la + 30.5 + 2.5 * np.sin(np.radians(lo + 82) * 2.2)) / 3.0) ** 2) * sstep(-118, -100, lo) * sstep(-34, -62, lo)
        c += np.exp(-((la - 3.0) / 1.9) ** 2) * sstep(-92, -78, lo) * sstep(-32, -52, lo) * 0.9
        c += np.exp(-((la + 52) / 2.2) ** 2) * sstep(-84, -72, lo) * sstep(-48, -60, lo) * 0.8
        c += np.exp(-((la - 34) / 1.6) ** 2) * sstep(-125, -105, lo) * sstep(-60, -80, lo) * 0.6
        return cmix(out, '#ffffff', np.clip(c * (0.65 + 0.7 * ws), 0, 1))
    orb(cv, 0.5, 0.5, 0.425, (-0.50, 0.38, 0.80), tex, pole=(0.10, 0.96, -0.26), limb=0.42, atmo='#86b4ff', atmo_w=0.07, atmo_s=1.0, amb=0.03)
    cv.img = np.clip(cv.img * 1.12, 0, 1).astype(np.float32)
    return fin(cv, 'jade')


def smoke(cv, pts, w, L, col, dark='#2a2030', seed=1, n=900, amb=0.15, alpha=0.55, fade=0.6, wisp=0.5):
    """A plume of smoke along the path pts (screen), half widths w at these points: n soft round puffs over one another, the large ones first,
    each lit from L (x right, y up, z to us).  fade, wisp = how thin and how ragged the far end gets."""
    from scipy.interpolate import PchipInterpolator as PI
    rng = np.random.default_rng(seed)
    p = np.asarray(pts, F)
    s0 = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    s = np.linspace(0, s0[-1], 700)
    x, y, hw = PI(s0, p[:, 0])(s), PI(s0, p[:, 1])(s), PI(s0, np.asarray(w, F))(s)
    q = np.concatenate([[0], np.cumsum(np.diff(s) / (0.5 * (hw[1:] + hw[:-1])))])                    # the way in widths: as many puffs for each
    tx, ty = np.gradient(x, s), np.gradient(y, s)
    L = nrm(L)
    hi, lo = mix(C(col), C('#fff8f0'), 0.25).astype(F), mix(C(col), C(dark), 0.80).astype(F)
    img = np.array(cv.img, np.float32)
    for share, rad, spread, al in ((0.24, 0.80, 0.24, 1.0), (0.40, 0.50, 0.44, 0.95), (0.36, 0.27, 0.62, 0.75)):
        m = int(n * share)
        uq = rng.random(m) * q[-1]
        sp = np.interp(uq, q, s)
        k = np.clip((sp / s[-1] * 699).astype(int), 0, 699)
        u = k / 699.0
        off = np.clip(rng.normal(0, spread, m), -1.0, 1.0) * (1 + 0.5 * wisp * u)
        ww = hw[k]
        cx, cy = x[k] - ty[k] * off * ww, y[k] + tx[k] * off * ww
        r = ww * rad * (0.72 + 0.56 * rng.random(m))
        side = np.clip(0.5 + 0.55 * (-ty[k] * off * L[0] - tx[k] * off * L[1]), 0, 1)                 # which side of the plume it is on
        gap = fbm2(uq * 0.16, np.full(m, 3.3), 3, seed + 5)
        a_ = alpha * al * (1 - fade * u ** 0.9) * np.clip(1 - wisp * sstep(0.2, 0.8, u) * sstep(0.62, 0.40, gap), 0, 1)
        tone = 0.90 + 0.20 * rng.random(m)
        for i in range(m):
            x0, x1 = int(X0 + (cx[i] - r[i]) * U), int(X0 + (cx[i] + r[i]) * U) + 2
            y0, y1 = int((cy[i] - r[i]) * U), int((cy[i] + r[i]) * U) + 2
            x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
            if x0 >= x1 or y0 >= y1:
                continue
            nx, ny = (XN[y0:y1, x0:x1] - cx[i]) / r[i], -(YN[y0:y1, x0:x1] - cy[i]) / r[i]
            d2 = nx * nx + ny * ny
            nz = np.sqrt(np.clip(1 - d2, 0, 1))
            li = np.clip((amb + (1 - amb) * np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)) * (0.45 + 0.75 * side[i]) * tone[i], 0, 1)[..., None]
            a = (np.clip(1 - d2, 0, 1) ** 1.15 * a_[i])[..., None]
            img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - a) + (lo + (hi - lo) * li) * a
    cv.img = np.clip(img, 0, 1).astype(np.float32)


def triton_ground(cv, hz, seed, k=1.0):
    """Pale pink nitrogen ice with the dark fans of older plumes, in perspective; hz = height of the horizon."""
    z = 0.10 / np.clip(YN - hz, 0.0016, 9)
    gx, gz = (XN - 0.5) * z * 9, z * 9
    al = cmix('#c89c92', '#f2ddd4', np.clip(0.5 + 1.5 * (fbm2(gx * 0.5, gz * 0.5, 4, seed) - 0.5) + 0.7 * (fbm2(gx * 2.2, gz * 2.2, 3, seed + 1) - 0.5), 0, 1))
    al = cmix(al, '#f7f4f4', sstep(0.56, 0.70, fbm2(gx * 0.28, gz * 0.28, 3, seed + 2)) * 0.8)
    # cantaloupe skin: shallow pits with bright rims
    pit = fbm2(gx * 1.1, gz * 1.1, 2, seed + 3)
    rim = np.exp(-((pit - 0.5) / 0.022) ** 2)
    al = al * (1 - 0.16 * rim * np.clip(YN - hz, 0, 0.2) / 0.2)[..., None]
    rng = np.random.default_rng(seed)
    fan = np.zeros((H, W))
    for i in range(int(26 * k)):
        fz = 0.9 + 9 * rng.random() ** 1.3
        fx = rng.uniform(-0.75, 0.75) * fz
        a = (gx - fx) * 0.86 + (gz - fz) * 0.28
        b = -(gx - fx) * 0.28 + (gz - fz) * 0.86
        ln = rng.uniform(0.5, 1.3) * (0.6 + 0.12 * fz)
        w = 0.022 + np.clip(a, 0, 9) * rng.uniform(0.14, 0.26)
        fan = np.maximum(fan, np.exp(-(b / w) ** 2) * sstep(-0.04, 0.04, a) * np.clip(1 - a / ln, 0, 1) ** 0.7)
    al = cmix(al, '#5a433e', np.clip(fan * (0.75 + 0.5 * (fbm2(gx * 3, gz * 3, 3, seed + 5) - 0.5)), 0, 1) * 0.85)
    light = 0.80 + 0.28 * sstep(0.0, 0.5, YN - hz) + 0.10 * (fbm2(gx * 1.3 + 0.12, gz * 1.3, 3, seed + 1) - fbm2(gx * 1.3 - 0.12, gz * 1.3, 3, seed + 1)) * 4
    return np.clip(al * light[..., None], 0, 1).astype(np.float32)


def icon_triton():
    cv = Canvas(60216)
    hz = 0.655
    cv.fill('#03040c')
    starfield(cv, 60, seed=6, bright=0.8)
    orb(cv, 0.265, 0.30, 0.185, (0.72, 0.30, 0.42), bands_tex([(-90, '#3a58d0'), (-30, '#5c84ee'), (-8, '#4168e0'), (20, '#6a94f6'), (90, '#3a58d0')], warp=6, seed=2),
        pole=(0.25, 1, -0.2), limb=0.35, atmo='#86aaff', atmo_w=0.06, atmo_s=0.9, amb=0.05)
    cv.over(triton_ground(cv, hz, 3, 0.55), band(hz, 2.0))
    cv.add('#ffe8dc', np.clip(1 - np.abs(YN - hz) / 0.012, 0, 1) * 0.5)
    cv.over('#4a3632', ell(0.60, hz + 0.040, 0.085, 0.020, soft=3.0) * 0.85)
    smoke(cv, [(0.60, hz + 0.040), (0.60, 0.50), (0.603, 0.36), (0.635, 0.245), (0.73, 0.190), (0.88, 0.175), (1.15, 0.175)],
          [0.034, 0.050, 0.066, 0.088, 0.104, 0.112, 0.118], (0.35, 0.72, 0.45), '#e0b8a4', seed=4, n=420, fade=0.10, wisp=0.1, alpha=0.62)
    return fin(cv, 'jade')


def icon_halley():
    cv = Canvas(60217)
    cam = Cam((0.0, -42.0, 0.0), (0.0, 0.0, 0.1), f=2.02, yc=0.53, xc=0.555)
    L = nrm((-0.80, -0.42, 0.46))
    cv.fill('#050a18')
    starfield(cv, 60, seed=7, bright=0.8)
    cv.add('#3f6fc0', np.clip(1 - np.hypot(XN - 0.40, (YN - 0.46) * 1.1) / 0.72, 0, 1) ** 1.5 * 0.75)
    cv.add('#cfe2ff', np.clip(1 - np.hypot(XN - 0.24, YN - 0.42) / 0.50, 0, 1) ** 2 * 0.55)
    jets = Z()
    for (x0, y0, a, ln, w, k) in ((0.30, 0.42, 212, 0.42, 0.030, 1.0), (0.36, 0.36, 238, 0.40, 0.022, 0.85), (0.24, 0.52, 184, 0.34, 0.026, 0.9),
                                  (0.27, 0.62, 158, 0.32, 0.020, 0.7), (0.50, 0.32, 256, 0.30, 0.016, 0.6)):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        s = (XN - x0) * ca + (YN - y0) * sa
        d = np.abs(-(XN - x0) * sa + (YN - y0) * ca)
        ww = w * (0.55 + 2.6 * np.clip(s, 0, 1))
        jets = np.maximum(jets, np.exp(-(d / ww) ** 2) * (s > -0.10) * np.clip(1 - s / ln, 0, 1) ** 0.8 * k)
    cv.add('#e8f2ff', np.clip(jets * 1.15, 0, 1))
    G = sdf_trace(cam, halley_sdf, (0, 0, 0), 12.0)
    sh = 0.25 + 0.75 * sdf_shadow(G, L)
    n, P = G['n'], G['P']
    lam = np.clip((n * L).sum(-1), 0, 1) * sh
    alb = cmix('#5a4c40', '#8f7c68', fbm3(P[..., 0] * 0.6, P[..., 1] * 0.6, P[..., 2] * 0.6, 3, 31))
    alb = cmix(alb, '#b5a48e', sstep(0.56, 0.70, fbm3(P[..., 0] * 0.35, P[..., 1] * 0.35, P[..., 2] * 0.35, 3, 32)) * 0.7)
    rim = (1 - np.clip(-(n * G['D']).sum(-1), 0, 1)) ** 2.5
    rgb = alb * (lam[..., None] * 1.75 * cc('#fff0d8') + 0.16 * cc('#a8c0f0')) + cc('#6f94d8') * (rim * 0.40)[..., None]
    put(cv, G, rgb)
    src = np.clip(blur(jets, 0.01) - 0.55, 0, 1) * G['hit']
    cv.add('#ffffff', np.clip(blur(src, 0.008) * 1.6, 0, 1))
    return fin(cv, 'jade')


def icon_arrokoth():
    cv = Canvas(60218)
    cv.fill('#020308')
    starfield(cv, 70, seed=8, bright=0.8)
    a = rot(ell(0.38, 0.47, 0.25, 0.2), 28, 0.5, 0.5)
    b = rot(ell(0.75, 0.53, 0.155, 0.15), 28, 0.5, 0.5)
    neck = rot(ell(0.585, 0.5, 0.05, 0.07), 28, 0.5, 0.5)
    cv.shape(a, rgrad(0.28, 0.4, 0.35, '#c06848', '#7a3828'), bevel=0.08, gloss=0.15, shadow=0, outline=0.55)
    cv.shape(b, rgrad(0.68, 0.48, 0.25, '#c06848', '#7a3828'), bevel=0.07, gloss=0.15, shadow=0, outline=0.55)
    cv.over('#d8a890', blur(neck, 0.008) * 0.8)
    crater = rot(ell(0.82, 0.55, 0.05, 0.045), 28, 0.5, 0.5)
    cv.shape(crater, '#5a2a1e', bevel=0.015, depth=-1.2, gloss=0, shadow=0, outline=0.3, ow=0.004)
    return fin(cv, 'jade')


ICONS = {
    'hz_nw_tycho': hz_nw_tycho,
    'hz_nw_shackleton': hz_nw_shackleton,
    'hz_nw_maxwell_montes': hz_nw_maxwell_montes,
    'hz_nw_shangri_la': hz_nw_shangri_la,
    'hz_nw_triton_geysers': hz_nw_triton_geysers,
    'hz_nw_valhalla': hz_nw_valhalla,
    'hz_nw_wunda': hz_nw_wunda,
    'hz_nw_great_dark_spot': hz_nw_great_dark_spot,
    'hz_nw_saturn_hexagon': hz_nw_saturn_hexagon,
    'hz_nw_tiger_stripes': hz_nw_tiger_stripes,
    'hz_nw_halley': hz_nw_halley,
    'hz_nw_arrokoth': hz_nw_arrokoth,
    'hz_nw_olympus_mons': hz_nw_olympus_mons,
    'hz_nw_valles_marineris': hz_nw_valles_marineris,
    'hz_nw_caloris': hz_nw_caloris,
    'hz_nw_loki_patera': hz_nw_loki_patera,
    'hz_nw_conamara_chaos': hz_nw_conamara_chaos,
    'hz_nw_great_red_spot': hz_nw_great_red_spot,
}
