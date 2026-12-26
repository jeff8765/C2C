"""FutureBuildings icons, list c: buildings on the Moon, Mars, Venus and Titan (37 scenes).

The machines of these scenes are small solid models: class Cam is a pin-hole camera, class R3 draws convex faces, cylinders and balls
with a depth buffer, one sun and real cast shadows, and paints the result into the canvas.  Clouds, plants, hands, people, fire and light are
painted with the ordinary painter on top.  World axes: x to the right, y away from the viewer, z up.
"""
import contextlib
import math
import numpy as np
import cv2
from paint import *
import paint as _P
import paint_light as L2
import kit as K
import kit_extra as X
import kit_people as KP
from kit_scenery import tile, samp, step, lerp3
from icons_r9_port import ghost

ICONS = {}


def ring(cx, cy, rx, ry, w, soft=0.6):
    """as in paint, but a ring that is narrower than its own line is simply full"""
    o = ell(cx, cy, rx + w / 2, ry + w / 2, soft)
    if min(rx, ry) - w / 2 <= 0.002:
        return o
    return np.clip(o - ell(cx, cy, rx - w / 2, ry - w / 2, soft), 0, 1)


def reg(f):
    ICONS[f.__name__] = f
    return f


# ======================================================================================================================= camera
def _n(v):
    v = np.asarray(v, np.float64)
    return v / (np.linalg.norm(v) + 1e-12)


class Cam:
    """eye (x, y, z); yaw: degrees to the right, pitch: degrees up; f = focal length in picture heights; c = where the axis meets the picture"""

    def __init__(s, eye, yaw=0.0, pitch=0.0, f=1.0, c=(0.5, 0.5), roll=0.0):
        s.e, s.f, s.c = np.array(eye, np.float64), float(f), c
        a, b = math.radians(yaw), math.radians(pitch)
        fw = np.array([math.sin(a) * math.cos(b), math.cos(a) * math.cos(b), math.sin(b)])
        rt = np.array([math.cos(a), -math.sin(a), 0.0])
        up = np.cross(rt, fw)
        r = math.radians(roll)
        s.M = np.array([rt * math.cos(r) + up * math.sin(r), up * math.cos(r) - rt * math.sin(r), fw])

    def __call__(s, x, y, z=0.0):
        q = s.M @ (np.array([x, y, z], np.float64) - s.e)
        w = max(q[2], 1e-3)
        return s.c[0] + s.f * q[0] / w, s.c[1] - s.f * q[1] / w

    def size(s, x, y, z=0.0):
        """how large one unit is at this place"""
        return s.f / max(1e-3, float(s.M[2] @ (np.array([x, y, z], np.float64) - s.e)))

    def pts(s, P):
        return [s(*p) for p in P]

    def plane(s, z=0.0):
        """world X, Y of every pixel on the level plane z; distance; mask of the pixels that see it"""
        dx, dy = (XN - s.c[0]) / s.f, -(YN - s.c[1]) / s.f
        D = s.M[2][None, None] + s.M[0] * dx[..., None] + s.M[1] * dy[..., None]
        dz = D[..., 2]
        t = np.where(np.abs(dz) > 1e-5, (z - s.e[2]) / np.where(np.abs(dz) > 1e-5, dz, 1.0), -1.0)
        ok = t > 0
        t = np.where(ok, np.minimum(t, 1e4), 0.0)
        return (s.e[0] + t * D[..., 0]).astype(np.float32), (s.e[1] + t * D[..., 1]).astype(np.float32), t.astype(np.float32), ok


# ======================================================================================================================= renderer
NEAR = 0.08


def _clip(Q):
    out = []
    n = len(Q)
    for i in range(n):
        a, b = Q[i], Q[(i + 1) % n]
        if a[2] >= NEAR:
            out.append(a)
        if (a[2] >= NEAR) != (b[2] >= NEAR):
            t = (NEAR - a[2]) / (b[2] - a[2])
            out.append(a + t * (b - a))
    return np.array(out) if len(out) > 2 else None


def _ras(X_, Y_, hh, ww):
    """window and mask of a convex outline (pixels)"""
    x0, x1 = max(0, int(math.floor(X_.min()))), min(ww, int(math.ceil(X_.max())) + 1)
    y0, y1 = max(0, int(math.floor(Y_.min()))), min(hh, int(math.ceil(Y_.max())) + 1)
    if x1 <= x0 or y1 <= y0:
        return None
    m = np.zeros((y1 - y0, x1 - x0), np.uint8)
    q = np.stack([X_ - x0 - 0.5, Y_ - y0 - 0.5], 1) * 16.0
    cv2.fillConvexPoly(m, np.int32(np.round(np.clip(q, -2e8, 2e8))), 1, cv2.LINE_8, 4)
    return x0, x1, y0, y1, m


class R3:
    """Solid pieces in world coordinates; draw() paints them.  Transforms: with r.at(x, y, z, yaw=..): ... places what is built inside."""

    def __init__(s, cam, sun=(-0.55, -0.45, 0.70), amb=0.40, dif=0.92, sunc=(1.06, 1.0, 0.90), skyc=(0.84, 0.97, 1.20), gndc=(1.02, 0.92, 0.80), ss=2):
        s.cam, s.L, s.amb, s.dif, s.ss = cam, _n(sun), amb, dif, ss
        s.sunc, s.skyc, s.gndc = C(sunc) if isinstance(sunc, str) else np.float32(sunc), np.float32(skyc), np.float32(gndc)
        s.F, s.B = [], []
        s.R, s.t = np.eye(3), np.zeros(3)
        s.map = None
        s.lamps = []                                 # (place, colour, strength, distance at which it has half its strength)
        s.reach = 1e9                                # only what is nearer than this to the eye is sure to be inside the shadow map

    # -- placing
    @contextlib.contextmanager
    def at(s, x=0.0, y=0.0, z=0.0, yaw=0.0, pitch=0.0, roll=0.0, k=1.0):
        a, b, c = math.radians(yaw), math.radians(pitch), math.radians(roll)
        Rz = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        Rx = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
        Ry = np.array([[math.cos(c), 0, math.sin(c)], [0, 1, 0], [-math.sin(c), 0, math.cos(c)]])
        old = s.R, s.t
        s.R, s.t = old[0] @ (Rz @ Rx @ Ry * k), old[0] @ np.array([x, y, z], np.float64) + old[1]
        try:
            yield s
        finally:
            s.R, s.t = old

    def w(s, p):
        return s.R @ np.asarray(p, np.float64) + s.t

    # -- pieces
    def face(s, P, col, n=None, two=False, emit=0.0, spec=0.25, sm=None, cast=True):
        P = np.asarray(P, np.float64) @ s.R.T + s.t
        if n is None:
            q = np.roll(P, -1, 0)
            n = np.cross(P, q).sum(0)
        else:
            n = s.R @ np.asarray(n, np.float64)
        if np.linalg.norm(n) < 1e-14:
            return
        s.F.append((P, _n(n), col if callable(col) else C(col), emit, spec, sm, cast, two, (s.R, s.t)))

    def box(s, x0, x1, y0, y1, z0, z1, col, skip='', **k):
        """axis-parallel box; skip: letters of the faces to leave out (l r f b t d)"""
        for key, P, n in (('l', [(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], (-1, 0, 0)), ('r', [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], (1, 0, 0)),
                          ('f', [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], (0, -1, 0)), ('b', [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], (0, 1, 0)),
                          ('t', [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1)), ('d', [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], (0, 0, -1))):
            if key not in skip:
                s.face(P, col, n, **k)

    def beam(s, a, b, w, col, h=None, **k):
        """a square beam from a to b"""
        a, b = np.asarray(a, np.float64), np.asarray(b, np.float64)
        d = _n(b - a)
        u = _n(np.cross(d, (0, 0, 1) if abs(d[2]) < 0.95 else (0, 1, 0)))
        v = np.cross(u, d)
        h = w if h is None else h
        q = [a + u * w / 2 * i + v * h / 2 * j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        L = b - a
        for i, n in enumerate((-v, u, v, -u)):
            p0, p1 = q[i], q[(i + 1) % 4]
            s.face([p0, p1, p1 + L, p0 + L], col, n, **k)
        s.face(q, col, -d, **k)
        s.face([p + L for p in q], col, d, **k)

    def prism(s, pts, z0, z1, col, side=None, top=True, bottom=True, **k):
        """a level convex outline [(x, y)] drawn up from z0 to z1 (outline counter-clockwise from above)"""
        P = np.asarray(pts, np.float64)
        a = 0.5 * float((P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]).sum())
        if a < 0:
            P = P[::-1]
        for i in range(len(P)):
            p, q = P[i], P[(i + 1) % len(P)]
            s.face([(p[0], p[1], z0), (q[0], q[1], z0), (q[0], q[1], z1), (p[0], p[1], z1)], side if side is not None else col, (q[1] - p[1], p[0] - q[0], 0), **k)
        if top:
            s.face([(p[0], p[1], z1) for p in P], col, (0, 0, 1), **k)
        if bottom:
            s.face([(p[0], p[1], z0) for p in P], col, (0, 0, -1), **k)

    @staticmethod
    def _basis(d):
        d = _n(d)
        u = _n(np.cross(d, (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0)))
        return d, u, np.cross(d, u)

    def cyl(s, a, b, r0, r1=None, col='#c0c8d0', n=26, caps='ab', cap=None, inside=False, a0=0.0, a1=360.0, **k):
        """a round bar or cone from a to b; caps: which ends are closed; inside: also show the inner side"""
        a, b = np.asarray(a, np.float64), np.asarray(b, np.float64)
        r1 = r0 if r1 is None else r1
        d, u, v = s._basis(b - a)
        L = np.linalg.norm(b - a)
        sl = (r0 - r1) / max(L, 1e-9)
        ps, ds = s.w(a), _n(s.R @ d)
        th = np.radians(np.linspace(a0, a1, n + 1))
        cs = [math.cos(t) * u + math.sin(t) * v for t in th]
        for i in range(n):
            c0, c1 = cs[i], cs[i + 1]
            P = [a + c0 * r0, a + c1 * r0, b + c1 * r1, b + c0 * r1]
            m = _n(c0 + c1) + d * sl
            s.face(P, col, m, sm=('c', ps, ds, sl, 1.0), **k)
            if inside:
                s.face(P, inside if isinstance(inside, str) or callable(inside) else col, -m, sm=('c', ps, ds, sl, -1.0), **k)
        if a1 - a0 >= 360:
            cc = cap if cap is not None else col
            if 'a' in caps and r0 > 0:
                s.face([a + c * r0 for c in cs[:-1]], cc, -d, **k)
            if 'b' in caps and r1 > 0:
                s.face([b + c * r1 for c in cs[:-1]], cc, d, **k)

    def hoop(s, c, d, ro, ri, t, col, inner=None, n=36, **k):
        """a flat ring: centre c, axis d, outer and inner radius, thickness t along the axis"""
        c = np.asarray(c, np.float64)
        d, u, v = s._basis(d)
        th = np.linspace(0, 2 * math.pi, n + 1)
        cs = [math.cos(q) * u + math.sin(q) * v for q in th]
        inner = col if inner is None else inner
        a, b = c - d * t / 2, c + d * t / 2
        ps, ds = s.w(c), _n(s.R @ d)
        for i in range(n):
            e0, e1 = cs[i], cs[i + 1]
            m = _n(e0 + e1)
            s.face([a + e0 * ri, a + e1 * ri, a + e1 * ro, a + e0 * ro], col, -d, **k)
            s.face([b + e0 * ri, b + e1 * ri, b + e1 * ro, b + e0 * ro], col, d, **k)
            s.face([a + e0 * ro, a + e1 * ro, b + e1 * ro, b + e0 * ro], col, m, sm=('c', ps, ds, 0.0, 1.0), **k)
            s.face([a + e0 * ri, a + e1 * ri, b + e1 * ri, b + e0 * ri], inner, -m, sm=('c', ps, ds, 0.0, -1.0), **k)

    def torus(s, c, d, R, r, col, n=40, m=10, a0=0.0, a1=360.0, **k):
        c = np.asarray(c, np.float64)
        d, u, v = s._basis(d)
        T = np.radians(np.linspace(a0, a1, n + 1))
        S = np.linspace(0, 2 * math.pi, m + 1)
        cw, dw = s.w(c), _n(s.R @ d)
        kk = np.linalg.norm(s.R[:, 0])
        for i in range(n):
            e0, e1 = math.cos(T[i]) * u + math.sin(T[i]) * v, math.cos(T[i + 1]) * u + math.sin(T[i + 1]) * v
            em = _n(e0 + e1)
            for j in range(m):
                q = lambda e, t: c + e * (R + r * math.cos(t)) + d * r * math.sin(t)
                tm = (S[j] + S[j + 1]) / 2
                s.face([q(e0, S[j]), q(e1, S[j]), q(e1, S[j + 1]), q(e0, S[j + 1])], col, em * math.cos(tm) + d * math.sin(tm), sm=('t', cw, dw, R * kk, 1.0), **k)

    def ball(s, c, r, col, emit=0.0, spec=0.35, cast=True, clip=None):
        """a ball; clip = (normal, d): only the part with normal . p > d (world axes) is there"""
        s.B.append((s.w(c), r * np.linalg.norm(s.R[:, 0]), col if callable(col) else C(col), emit, spec, cast, clip, (s.R, s.t)))

    def pipe(s, pts, r, col, n=14, **k):
        """a bent pipe through the points, round joints"""
        for i in range(len(pts) - 1):
            s.cyl(pts[i], pts[i + 1], r, None, col, n=n, caps='', **k)
        kb = {q: k[q] for q in ('emit', 'spec', 'cast') if q in k}
        for i, p in enumerate(pts):
            if 0 < i < len(pts) - 1:
                s.ball(p, r, col, **kb)
            else:
                d = np.asarray(pts[1], float) - np.asarray(pts[0], float) if i == 0 else np.asarray(pts[-1], float) - np.asarray(pts[-2], float)
                s.ball(p, r, col, **kb)

    def surf(s, f, us, vs, col=None, two=True, pcol=None, **k):
        """a curved sheet p = f(u, v) from a grid of triangles; col may be a function of (u, v), pcol one of the local points"""
        G = [[np.asarray(f(u, v), np.float64) for v in vs] for u in us]
        for i in range(len(us) - 1):
            for j in range(len(vs) - 1):
                a, b, c, d = G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]
                cc = pcol if pcol is not None else col((us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2) if callable(col) else col
                nn = np.cross(c - a, d - b)
                for t in ((a, b, c), (a, c, d)):
                    m = np.cross(t[1] - t[0], t[2] - t[0])
                    if np.linalg.norm(m) > 1e-14:
                        s.face(t, cc, m if m @ nn >= 0 else -m, two=two, **k)

    # -- the shadow map: how near to the sun is the first thing along each ray
    def _sunmap(s, res=760):
        L = s.L
        a = _n(np.cross(L, (0.0, 0.0, 1.0)))
        b = np.cross(a, L)
        Q = [P for P, *q in s.F if q[5]]
        V = [np.concatenate(Q)] if Q else []
        for c, r, col, em, sp, cast, clip, _ in s.B:
            if cast:
                V.append(np.array([c - a * r - b * r, c + a * r + b * r]))
        if not V:
            return
        V = np.concatenate(V)
        if s.reach < 1e8:
            q = np.linalg.norm(V - s.cam.e, axis=1) < s.reach
            V = V[q] if q.any() else V
        u, v = V @ a, V @ b
        lo = np.array([u.min(), v.min()]) - 1e-3
        k = res / max(u.max() - lo[0], v.max() - lo[1], 1e-6)
        nu, nv = int((u.max() - lo[0]) * k) + 3, int((v.max() - lo[1]) * k) + 3
        T = np.full((nv, nu), -1e9, np.float32)
        for P, n, col, em, sp, sm, cast, two, _ in s.F:
            dn = n @ L
            if not cast or abs(dn) < 1e-3:
                continue
            w = _ras((P @ a - lo[0]) * k, (P @ b - lo[1]) * k, nv, nu)
            if w is None:
                continue
            x0, x1, y0, y1, m = w
            uu, vv = (np.arange(x0, x1) + 0.5) / k + lo[0], (np.arange(y0, y1) + 0.5) / k + lo[1]
            t = (n @ P[0] - uu[None] * (n @ a) - vv[:, None] * (n @ b)) / dn
            g = T[y0:y1, x0:x1]
            q = m > 0
            g[q] = np.maximum(g[q], t[q])
        for c, r, col, em, sp, cast, clip, _ in s.B:
            if not cast:
                continue
            cu, cv_ = c @ a, c @ b
            x0, x1 = max(0, int((cu - r - lo[0]) * k)), min(nu, int((cu + r - lo[0]) * k) + 2)
            y0, y1 = max(0, int((cv_ - r - lo[1]) * k)), min(nv, int((cv_ + r - lo[1]) * k) + 2)
            uu, vv = (np.arange(x0, x1) + 0.5) / k + lo[0] - cu, (np.arange(y0, y1) + 0.5) / k + lo[1] - cv_
            h = r * r - uu[None] ** 2 - vv[:, None] ** 2
            g = T[y0:y1, x0:x1]
            q = h > 0
            g[q] = np.maximum(g[q], (c @ L + np.sqrt(np.maximum(h, 0)))[q])
        s.map = (a, b, lo, k, T)

    def shade_at(s, p, bias=1.2, soft=1.3, n=None):
        """0 = in the sun .. 1 = in the shadow of something, for points p (.. x 3); bias in cells of the map"""
        if s.map is None:
            return np.zeros(p.shape[:-1], np.float32)
        a, b, lo, k, T = s.map
        if n is not None:
            p = p + n * (1.9 / k)
        bias = bias / k
        f4 = np.float32
        p = np.asarray(p, f4)
        u, v, t = (p @ a.astype(f4) - f4(lo[0])) * f4(k), (p @ b.astype(f4) - f4(lo[1])) * f4(k), p @ s.L.astype(f4) + f4(bias)
        np.clip(u, -9, 1e6, out=u)
        np.clip(v, -9, 1e6, out=v)
        out = np.zeros(p.shape[:-1], np.float32)
        O = ((0, 0), (soft, 0.4 * soft), (-soft, -0.4 * soft), (-0.4 * soft, soft), (0.4 * soft, -soft))
        for du, dv in O:
            i, j = (v + dv).astype(np.int32), (u + du).astype(np.int32)
            ok = (i >= 0) & (j >= 0) & (i < T.shape[0]) & (j < T.shape[1])
            out += ok & (T[np.clip(i, 0, T.shape[0] - 1), np.clip(j, 0, T.shape[1] - 1)] > t)
        return out / len(O)

    # -- all together
    def draw(s, cv, ol=0.62, ow=0.010, halo=0.55, hw=0.007, bevel=0.0032, ground=None, gsh=0.60, haze=None, shadow=0.92, m=None):
        """Paint the model.  ol: dark contour outside, halo: dark seam behind nearer parts, ground: level z of the ground that takes the shadows
        (gsh = how dark), haze = (colour, near distance, far distance, strength).  Returns the mask of the model."""
        cam, ss = s.cam, s.ss
        hh, ww = H * ss, W * ss
        e, M = cam.e, cam.M
        s._sunmap()
        iz, nb, cb = np.zeros((hh, ww), np.float32), np.zeros((hh, ww, 3), np.float32), np.zeros((hh, ww, 3), np.float32)
        eb, sb = np.zeros((hh, ww), np.float32), np.zeros((hh, ww), np.float32)
        gx = ((((np.arange(ww) + 0.5) / ss) - X0) / U - cam.c[0]) / cam.f
        gy = -((((np.arange(hh) + 0.5) / ss) / U) - cam.c[1]) / cam.f

        def put(x0, x1, y0, y1, v, q, n, col, emit, spec, sm, T_, nn=None):
            iz[y0:y1, x0:x1][v] = q[v]
            yy, xx = np.nonzero(v)
            p = None
            if callable(col) or sm is not None:
                w = 1.0 / q[v]
                p = e + w[:, None] * (M[2] + gx[x0:x1][xx][:, None] * M[0] + gy[y0:y1][yy][:, None] * M[1])
            if sm is not None and nn is None:
                if sm[0] == 'c':
                    r = p - sm[1]
                    r = r - (r @ sm[2])[:, None] * sm[2]
                    nn = r / (np.linalg.norm(r, axis=1)[:, None] + 1e-9) + sm[2] * sm[3]
                    nn = nn / np.linalg.norm(nn, axis=1)[:, None] * sm[4]
                else:
                    r = p - sm[1]
                    ax = (r @ sm[2])[:, None] * sm[2]
                    c = r - ax
                    c = sm[1] + c / (np.linalg.norm(c, axis=1)[:, None] + 1e-9) * sm[3]
                    nn = p - c
                    nn = nn / (np.linalg.norm(nn, axis=1)[:, None] + 1e-9)
            nb[y0:y1, x0:x1][v] = n if nn is None else nn
            if callable(col):
                R_, t_ = T_
                k = float((R_[:, 0] ** 2).sum())
                cb[y0:y1, x0:x1][v] = np.clip(col((p - t_) @ R_ / k), 0, 1.5)
            else:
                cb[y0:y1, x0:x1][v] = col
            eb[y0:y1, x0:x1][v] = emit
            sb[y0:y1, x0:x1][v] = spec

        for P, n, col, emit, spec, sm, cast, two, T_ in s.F:
            d = n @ (e - P[0])
            if d <= 0:
                if not two:
                    continue
                n, d = -n, -d
            Q = (P - e) @ M.T
            if (Q[:, 2] < NEAR).any():
                Q = _clip(Q)
                if Q is None:
                    continue
            w = _ras((X0 + U * (cam.c[0] + cam.f * Q[:, 0] / Q[:, 2])) * ss, U * (cam.c[1] - cam.f * Q[:, 1] / Q[:, 2]) * ss, hh, ww)
            if w is None:
                continue
            x0, x1, y0, y1, mm = w
            nc = M @ n
            D = nc @ Q[0]
            if abs(D) < 1e-9:
                continue
            q = ((nc[0] * gx[x0:x1][None] + nc[1] * gy[y0:y1][:, None] + nc[2]) / D).astype(np.float32)
            v = (mm > 0) & (q > iz[y0:y1, x0:x1])
            if v.any():
                put(x0, x1, y0, y1, v, q, n, col, emit, spec, sm, T_)
        for c, r, col, emit, spec, cast, clip, T_ in s.B:
            q0 = M @ (c - e)
            if q0[2] < NEAR + r * 0.2:
                continue
            u_, v_, R_ = cam.c[0] + cam.f * q0[0] / q0[2], cam.c[1] - cam.f * q0[1] / q0[2], 1.25 * cam.f * r / max(q0[2] - r * 0.5, NEAR)
            x0, x1 = max(0, int((X0 + (u_ - R_) * U) * ss) - 2), min(ww, int((X0 + (u_ + R_) * U) * ss) + 3)
            y0, y1 = max(0, int((v_ - R_) * U * ss) - 2), min(hh, int((v_ + R_) * U * ss) + 3)
            if x1 <= x0 or y1 <= y0:
                continue
            A, B_ = gx[x0:x1][None], gy[y0:y1][:, None]
            dd = 1 + A * A + B_ * B_
            pr = (q0[0] * A + q0[1] * B_ + q0[2])
            disc = pr * pr - dd * (q0 @ q0 - r * r)
            hit = disc > 0
            if not hit.any():
                continue
            w = (pr - np.sqrt(np.maximum(disc, 0))) / dd
            if clip is not None:                     # the near side is cut away: look at the far side from inside
                pp = lambda w: e + w[..., None] * (M[2] + A[..., None] * M[0] + B_[..., None] * M[1])
                cn, cd = np.asarray(clip[0], np.float64), clip[1]
                w2 = (pr + np.sqrt(np.maximum(disc, 0))) / dd
                k1, k2 = pp(w) @ cn > cd, pp(w2) @ cn > cd
                hit &= k1 | k2
                w = np.where(k1, w, w2)
            q = np.where(hit & (w > NEAR), 1.0 / np.maximum(w, 1e-6), 0).astype(np.float32)
            v = hit & (q > iz[y0:y1, x0:x1])
            if not v.any():
                continue
            yy, xx = np.nonzero(v)
            p = e + (1.0 / q[v])[:, None] * (M[2] + gx[x0:x1][xx][:, None] * M[0] + gy[y0:y1][yy][:, None] * M[1])
            nn = (p - c) / r
            back = ((e - p) * nn).sum(1) < 0
            nn[back] = -nn[back]
            put(x0, x1, y0, y1, v, q, None, col, emit, spec, None, T_, nn)

        vis = iz > 0
        al = vis.astype(np.float32)
        a_ = np.zeros((H, W), np.float32)
        if vis.any():
            raw = nb
            if bevel:                                # rounded edges: the normals flow into each other
                sg = bevel * U * ss
                wt = L2.gauss(al, sg) + 1e-6
                nn = L2.gauss(nb, sg) / wt[..., None]
                nn = nn / (np.linalg.norm(nn, axis=2)[..., None] + 1e-6)
            else:
                nn = nb
            ys, xs = np.nonzero(vis)
            w = 1.0 / iz[vis]
            f4 = np.float32
            M4, e4, Ls = M.astype(f4), e.astype(f4), s.L.astype(f4)
            p = e4 + w[:, None] * (M4[2] + gx[xs].astype(f4)[:, None] * M4[0] + gy[ys].astype(f4)[:, None] * M4[1])
            nv, rv = nn[vis], raw[vis]
            sh = s.shade_at(p, 1.6, 1.3, rv) * shadow
            lam = np.clip(nv @ Ls, 0, 1) * (1 - sh)
            up = (0.5 + 0.5 * nv[:, 2])[:, None]
            col, em, sp = cb[vis], eb[vis][:, None], sb[vis][:, None]
            view = e4 - p
            view = view / np.linalg.norm(view, axis=1)[:, None]
            hv = view + Ls
            hv = hv / np.linalg.norm(hv, axis=1)[:, None]
            nh = np.clip((nv * hv).sum(1), 0, 1)[:, None]
            c = s.amb * (s.gndc * (1 - up) + s.skyc * up) + s.dif * lam[:, None] * s.sunc
            for pos, lc, st, rd in s.lamps:
                r = np.asarray(pos, np.float32) - p
                d2 = (r * r).sum(1)
                q = np.clip((nv * r).sum(1) / np.sqrt(d2 + 1e-9) * 0.85 + 0.15, 0, 1) * st / (1 + d2 / (rd * rd))
                c = c + q[:, None] * C(lc)
            c = col * c
            c = c + sp * (0.55 * nh ** 40 + 0.22 * nh ** 9) * ((1 - sh) * (lam > 0))[:, None] * s.sunc
            fr = (1 - np.clip((nv * view).sum(1), 0, 1))[:, None] ** 3                   # polished things mirror the sky at the rim
            c = c + sp * fr * 0.35 * s.skyc
            c = c * (1 - em) + col * em
            if haze is not None:
                hz = np.clip((w - haze[1]) / (haze[2] - haze[1]), 0, 1)[:, None] * haze[3]
                c = c * (1 - hz) + C(haze[0]) * hz
            L_ = np.zeros((hh, ww, 3), np.float32)
            L_[vis] = np.clip(c, 0, 1)
            if halo:                                 # a dark seam on whatever lies behind the edge of a nearer part
                k = max(3, int(hw * U * ss) | 1)
                near = cv2.dilate(iz, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1, 2 * k + 1)))
                g = np.clip((near / np.maximum(iz, 1e-6) - 1.045) / 0.10, 0, 1) * al * (1 - eb)
                L_ *= (1 - halo * L2.gauss(g.astype(np.float32), 0.35 * k))[..., None]
            a_ = cv2.resize(al, (W, H), interpolation=cv2.INTER_AREA)
            L_ = cv2.resize(L_, (W, H), interpolation=cv2.INTER_AREA) / np.maximum(a_, 1e-4)[..., None]
        s.a = a_
        s.iz = cv2.resize(iz, (W, H), interpolation=cv2.INTER_AREA)
        if ground is not None:
            gX, gY, t, ok = cam.plane(ground)
            q = np.stack([gX, gY, np.full_like(gX, ground)], -1)
            g = s.shade_at(q, 0.6, 1.6) * ok
            s.gs = blur(g.astype(np.float32), 0.0022)
            cv.mul(s.gs, gsh)
            for pos, lc, st, rd in s.lamps:          # the lamps light the ground too
                d2 = (gX - pos[0]) ** 2 + (gY - pos[1]) ** 2 + (pos[2] - ground) ** 2
                cs = np.clip((pos[2] - ground) / np.sqrt(d2 + 1e-6), 0, 1) * 0.8 + 0.2
                cv.add(lc, np.clip(st * 0.42 * cs / (1 + d2 / (rd * rd)), 0, 1).astype(np.float32) * ok)
        if vis.any():
            if m is not None:
                a_ = a_ * m
            if ol:
                om = L2.gauss(a_, ow * 0.6 * U)
                cv.over((0.035, 0.030, 0.05), np.clip(om * 2.6, 0, 1) * ol)
            cv.over(np.clip(L_, 0, 1).astype(np.float32), a_)
        return a_


# ======================================================================================================================= painted things
def ground(cv, cam, col, dark=None, z=0.0, rough=0.10, seed=5, scale=0.35, far=None, fard=(4.0, 30.0), m=None):
    """a level ground in true perspective: patches and grains that shrink with the distance.  Returns X, Y, distance, mask."""
    gx, gy, t, ok = cam.plane(z)
    n1 = samp(tile(1.6, 200 + seed), gx * scale * 0.5, gy * scale * 0.5)
    n2 = samp(tile(0.9, 201 + seed), gx * scale * 1.6 + 0.3, gy * scale * 1.6 + 0.7)
    fade = np.clip(1.5 - t / 14.0, 0.15, 1)
    k = 1 + rough * (0.75 * n1 + 0.55 * n2 * fade)
    c = C(col) * np.clip(k, 0.55, 1.5)[..., None]
    if dark is not None:                             # darker towards the viewer
        q = np.clip((YN - 0.55) / 0.5, 0, 1)[..., None]
        c = c * (1 - q) + C(dark) * np.clip(k, 0.55, 1.5)[..., None] * q
    if far is not None:
        q = (np.clip((t - fard[0]) / (fard[1] - fard[0]), 0, 1) ** 0.6)[..., None]
        c = c * (1 - q) + C(far) * q
    hz = np.clip(ok.astype(np.float32), 0, 1)
    hz = blur(hz, 0.0015)
    cv.over(np.clip(c, 0, 1).astype(np.float32), hz if m is None else hz * m)
    return gx, gy, t, hz


def pits(cv, cam, items, a=1.0, z=0.0, m=None):
    """craters on the level ground: items (x, y, r) in world units"""
    gx, gy, t, ok = cam.plane(z)
    M_ = np.ones_like(gx) if m is None else m
    for x, y, r in items:
        u, v = (gx - x) / r, (gy - y) / r
        d = np.sqrt(u * u + v * v)
        if not (ok & (d < 1.6)).any():
            continue
        s_ = (0.75 * u - 0.45 * v) / np.maximum(d, 1e-3)                  # -1 on the side of the sun
        ins = np.clip((1 - d) / 0.12 + 0.5, 0, 1) * ok * M_
        wall = np.clip((d - 0.30) / 0.60, 0, 1) * ins
        rim = np.exp(-((d - 1.08) / 0.12) ** 2) * ok * M_
        cv.mul(ins, 0.22 * a)
        cv.mul(np.clip(0.25 - s_, 0, 1) * wall, 0.62 * a)
        cv.add('#ffffff', np.clip(s_, 0, 1) * wall * 0.22 * a)
        cv.add('#ffffff', np.clip(0.30 - s_, 0, 1) * rim * 0.20 * a)
        cv.mul(np.clip(s_, 0, 1) * rim, 0.25 * a)


def heap(cv, B, light, shade, rough=0.30, edge=0.010, seed=1, sun=(-0.62, -0.72), a=1.0, k=1.0, deep=None, soft=0.0):
    """a heaped cloud from balls B = [(x, y, r), ...], lit from the upper left; returns its mask"""
    n1 = samp(tile(1.5, 300 + seed), XN * 0.75, YN * 0.75)
    n2 = samp(tile(1.5, 301 + seed), XN * 0.75 + 0.5, YN * 0.75 + 0.2)
    n3 = samp(tile(1.15, 302 + seed), XN * 1.4, YN * 1.4)
    h = np.zeros_like(XN)
    for x, y, r in B:
        w = rough * r * 0.35
        dx, dy = XN + n1 * w - x, YN + n2 * w - y
        h = np.maximum(h, r * np.sqrt(np.clip(1 - (dx * dx + dy * dy) / (r * r), 0, 1)))
    h = h.astype(np.float32)
    m = np.clip(h / edge, 0, 1)
    m = m * m * (3 - 2 * m)
    if soft:
        m = blur(m, soft)
    q = blur(h + 0.010 * rough * 3 * n3 * (h > 0), 0.0045)
    gx, gy = np.gradient(q, axis=1) * U, np.gradient(q, axis=0) * U
    nz = 1.0 / np.sqrt(gx * gx + gy * gy + 1)
    l = -(gx * sun[0] + gy * sun[1]) * nz            # towards the sun: positive
    l = np.clip(0.46 + 0.62 * k * l, 0, 1)
    c = lerp3(shade, light, l)
    if deep is not None:                             # dark folds between the balls
        fold = np.clip((blur(h, 0.03) - h) / 0.03, 0, 1)
        c = lerp3(c, deep, fold * 0.55 * (h > 0))
    cv.over(np.clip(c, 0, 1).astype(np.float32), m * a)
    return m


def cumulus(cv, B, light, shade, sun=(-0.60, -0.70), seed=1, a=1.0, soft=0.008, wob=0.10, m=None, melt=0.9, low=None, y0=0.0, y1=1.0, amb=0.16):
    """clouds as a painter does them: round puffs B = [(x, y, r[, contrast]), ...] from the back to the front, each light towards the sun and
    melting into the mass on the other side.  low = colour that replaces light further down (heights y0 .. y1); returns the mask"""
    n1, n2 = blur(samp(tile(1.6, 860 + seed), XN * 1.1, YN * 1.1), 0.018), blur(samp(tile(1.6, 861 + seed), XN * 1.1, YN * 1.1), 0.018)
    L, S, Lo = C(light), C(shade), C(low if low is not None else light)
    s = np.array([sun[0], sun[1], 0.62])
    s = s / np.linalg.norm(s)
    A = np.zeros(XN.shape, np.float32)
    for b in B:
        x, y, r = b[:3]
        con = b[3] if len(b) > 3 else 1.0
        i0, i1 = max(0, int((y - 1.3 * r) * U)), min(H, int((y + 1.3 * r) * U) + 1)
        j0, j1 = max(0, int((x - 1.3 * r) * U)), min(W, int((x + 1.3 * r) * U) + 1)
        if i1 <= i0 or j1 <= j0:
            continue
        w = (slice(i0, i1), slice(j0, j1))
        dx, dy = (XN[w] + n1[w] * wob * r - x) / r, (YN[w] + n2[w] * wob * r - y) / r
        d2 = dx * dx + dy * dy
        dz = np.sqrt(np.clip(1 - d2, 0, 1))
        l = np.clip(dx * s[0] + dy * s[1] + dz * s[2], 0, 1)
        l = amb + (1 - amb) * np.clip(l / 0.86, 0, 1) ** 1.15
        l = 0.60 + (l - 0.60) * con
        t = (dx * sun[0] + dy * sun[1]) / math.hypot(*sun)
        al = np.clip((1 - np.sqrt(d2)) * r / soft, 0, 1)
        al = al * al * (3 - 2 * al) * (1 - melt * np.clip((0.10 - t) / 1.0, 0, 1) ** 0.8) * a
        if m is not None:
            al = al * m[w]
        q = float(np.clip((y - y0) / max(y1 - y0, 1e-3), 0, 1))
        c = S + (L * (1 - q) + Lo * q - S) * l[..., None]
        al = al[..., None].astype(np.float32)
        cv.img[w] = np.clip(cv.img[w] * (1 - al) + c * al, 0, 1).astype(np.float32)
        A[w] = A[w] + (1 - A[w]) * al[..., 0]
    return A


def bank(cv, top, y1, light, shade, r0=0.07, r1=0.12, seed=1, low=None, x0=-0.08, x1=1.08, inner=0.55, small=3, a=1.0, m=None, **k):
    """a bank of heaped clouds: top = f(x) its upper edge, reaching down to y1; r0, r1 = smallest and largest puffs"""
    rng = np.random.default_rng(1300 + seed)
    gx = np.linspace(-0.3, 1.3, 161)
    tops = np.array([top(float(x)) for x in gx])
    T = np.interp(XN, gx, tops)
    rm = (r0 + r1) / 2
    lo = low if low is not None else light
    md = lerp3(light, lo, np.clip((YN - tops.min()) / max(y1 - tops.min(), 1e-3), 0, 1))
    bm = blur((np.clip((YN - T - 1.0 * r1) * U * 0.3, 0, 1) * (YN < y1 + 0.4 * r1) * (XN > x0) * (XN < x1)).astype(np.float32), 0.010) * a
    cv.over(np.clip(md * 0.66 + C(shade) * 0.34, 0, 1).astype(np.float32), bm if m is None else bm * m)        # what lies behind the puffs
    B = []
    y, j = 0.0, 0
    while j < 30:
        n = max(2, int(round((x1 - x0) / (rm * 1.30))))
        some = False
        for i in range(n):
            x = x0 + (x1 - x0) * (i + 0.5 * (j % 2) + 0.5 * rng.random()) / n
            r = rng.uniform(r0, r1)
            yy = float(np.interp(x, gx, tops)) + y + r * 0.9 + rng.uniform(-0.25, 0.25) * r
            if yy - 0.6 * r > y1:
                continue
            some = True
            con = 1.0 if j == 0 else inner
            B.append((yy + 0.35 * r, x, yy, r, con))
            for _ in range(small if j == 0 else 1):                       # small puffs on its shoulders
                an = math.radians(rng.uniform(200, 340))
                q = r * rng.uniform(0.36, 0.60)
                B.append((yy + 0.35 * r - 0.001, x + math.cos(an) * r * 0.86, yy + math.sin(an) * r * 0.80, q, con))
        y += rm * 1.10
        j += 1
        if not some:
            break
    B.sort(key=lambda b: b[0])
    return cumulus(cv, [b[1:] for b in B], light, shade, seed=seed, low=low, y0=float(tops.min()), y1=y1, a=a, m=m, **k)


def puffs(cv, B, light, shade, seed, a=0.9, soft=0.014, **k):
    """steam or mist from balls B = [(x, y, r), ...]"""
    return cumulus(cv, B, light, shade, seed=seed, a=a, soft=soft, **k)


def orb(cv, x, y, r, col, amb=0.22, spec=0.7, rim=0.25, light=(-0.55, -0.62, 0.56), sh=0.0, ol=0.5, sp=30, rimc='#a8c8ff', a=1.0, under=None):
    """a smooth lit ball: form, sharp highlight, cool light from behind; under = colour of the light from below"""
    dx, dy = (XN - x) / r, (YN - y) / r
    d2 = dx * dx + dy * dy
    dz = np.sqrt(np.clip(1 - d2, 0, 1))
    l = _n(light)
    lam = np.clip(dx * l[0] + dy * l[1] + dz * l[2], 0, 1)
    h = _n(l + np.array([0, 0, 1.0]))
    s_ = np.clip(dx * h[0] + dy * h[1] + dz * h[2], 0, 1)
    base = col if isinstance(col, np.ndarray) and col.ndim == 3 else np.broadcast_to(C(col), (H, W, 3))
    c = base * (amb + (1.12 - amb) * lam)[..., None]
    c = c + (spec * s_ ** sp)[..., None] * np.float32([1.0, 0.98, 0.94])
    c = c + C(rimc) * (rim * (1 - dz) ** 2.5 * np.clip(dx * 0.6 + dy * 0.5 + 0.3, 0, 1))[..., None]
    if under is not None:
        c = c + C(under) * (0.75 * np.clip(dy - 0.15, 0, 1) ** 1.3 * (1 - 0.4 * dz))[..., None]
    m = ell(x, y, r)
    if sh:
        cv.mul(blur(shift(m, 0.10 * r, 0.16 * r), 0.10 * r), sh)
    if ol:
        cv.over(darken(base[int(min(H - 1, max(0, y * U))), int(min(W - 1, max(0, X0 + x * U)))], 0.82), np.clip(blur(m, 0.006) * 2.6, 0, 1) * ol)
    cv.over(np.clip(c, 0, 1).astype(np.float32), m * a)
    return m


def hot(cv, m, glow_='#ff7a1c', core='#fff2c0', mid='#ffb03a', size=0.035, k=1.0):
    """a piece of glowing metal: white-hot in the middle, orange at the edge, light round it"""
    cv.glow(m, glow_, size, 0.95 * k)
    cv.glow(m, glow_, size * 0.4, 0.6 * k)
    d, top = L2.distance(np.ascontiguousarray(m, np.float32))
    t = np.clip(d / max(1.0, 0.75 * top), 0, 1)
    c = lerp3(lerp3(glow_, mid, np.clip(t * 2, 0, 1)), core, np.clip(t * 2 - 0.7, 0, 1))
    cv.over(np.clip(c, 0, 1).astype(np.float32), m)


def sky2(cv, top, mid, bottom, h0=0.35, h1=0.75):
    """a sky from three colours"""
    a = vgrad(top, mid, 0.0, h0)
    b = vgrad(mid, bottom, h0, h1)
    t = (YN[..., None] > h0).astype(np.float32)
    cv.fill((a * (1 - t) + b * t).astype(np.float32))


def lattice(r, h, B, T, levels, w, col, col2=None, p=0.8, w2=None, tie=True, **k):
    """a square lattice tower at the origin: height h, half width B at the foot and T at the top, levels = fractions of the height"""
    col2 = col if col2 is None else col2
    w2 = w * 0.42 if w2 is None else w2
    c = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    at = lambda i, f: (c[i % 4][0] * (B + (T - B) * f ** p), c[i % 4][1] * (B + (T - B) * f ** p), h * f)
    for i in range(4):
        for a, b in zip(levels[:-1], levels[1:]):
            r.beam(at(i, a), at(i, b), w, col, **k)
            r.beam(at(i, a), at(i + 1, b), w2, col2, **k)
            r.beam(at(i + 1, a), at(i, b), w2, col2, **k)
        for f in levels[1:]:
            if tie:
                r.beam(at(i, f), at(i + 1, f), w * 0.62, col, **k)
    return at


def stops(t, S):
    """a colour from a scale: t = array, S = [(value, colour), ...]"""
    xs = [q[0] for q in S]
    cs = np.stack([C(q[1]) for q in S])
    return np.stack([np.interp(t, xs, cs[:, i]) for i in range(3)], -1).astype(np.float32)


def drop_m(x, y, w, lean=0.0):
    """a falling drop: tip above, round below; (x, y) = middle of the round part"""
    q = lambda u, v: (x + (u + lean * max(0.0, -v)) * w, y + v * w)
    return KP.curve_m([q(0, -1.95), q(0.42, -0.95), q(0.86, -0.05), q(0.70, 0.66), q(0, 0.96), q(-0.70, 0.66), q(-0.86, -0.05), q(-0.42, -0.95)])

# --------------------------------------------------------------------------------------------------------------- 1 the Moon


def astro(cv, x, base, s, d=1, suit='#f1f3f5', trim='#e0762a', arm=(55, 85), arm2=(25, 60), stride=0.06, warm=None, visor=('#ffe08a', '#7a3c12')):
    """an astronaut half from the side, facing d; arms = angles of upper arm and forearm (0 hangs down, 90 forward); warm = light from the front"""
    q = lambda u, v: (x + d * u * s, base - v * s)
    dk = darken(suit, 0.22)
    cv.mul(blur(ell(x + 0.05 * s, base, 0.24 * s, 0.035 * s), 0.010), 0.55)

    def limb(p, a, L, w, c):
        P = [p]
        for t in a:
            t = math.radians(t)
            P.append((P[-1][0] + d * math.sin(t) * L * s, P[-1][1] + math.cos(t) * L * s))
        cv.shape(ell(P[-1][0], P[-1][1], 0.052 * s), '#59626d', bevel=0.02 * s, gloss=0.2, shadow=0.1, outline=0.5, ow=0.006)
        cv.shape(KP.tube(P, [w * s, w * 0.95 * s, w * 0.78 * s]), c, bevel=0.4 * w * s, gloss=0.2, shadow=0.15, outline=0.5, ow=0.006)
        return P[-1]
    limb(q(0.02, 0.70), arm2, 0.165, 0.115, dk)
    for sg, c in ((1, dk), (-1, suit)):
        f = sg * stride
        cv.shape(KP.curve_m([q(f - 0.075, 0.10), q(f + 0.05, 0.10), q(f + 0.075, 0.05), q(f + 0.145, 0.035), q(f + 0.145, 0.0), q(f - 0.08, 0.0)]), '#59626d', bevel=0.02 * s, gloss=0.2, shadow=0.15, outline=0.5, ow=0.006)
        cv.shape(KP.tube([q(sg * 0.03, 0.43), q(f * 0.75 + 0.03, 0.25), q(f, 0.08)], [0.165 * s, 0.140 * s, 0.125 * s]), c, bevel=0.055 * s, gloss=0.2, shadow=0.15, outline=0.5, ow=0.006)
    a, b = q(-0.235, 0.80), q(-0.03, 0.44)
    cv.shape(rrect(min(a[0], b[0]), a[1], max(a[0], b[0]), b[1], 0.04 * s), '#c3ccd6', bevel=0.03 * s, gloss=0.3, shadow=0.15, outline=0.5, ow=0.006)
    cv.shape(KP.tube([q(0.0, 0.72), q(0.0, 0.58), q(0.0, 0.42)], [0.27 * s, 0.29 * s, 0.25 * s]), suit, bevel=0.10 * s, gloss=0.25, shadow=0.15, outline=0.5, ow=0.006)
    cv.over(trim, KP.tube([q(-0.12, 0.47), q(0.12, 0.47)], [0.035 * s, 0.035 * s]) * 0.9)
    cv.shape(ell(*q(0.015, 0.875), 0.125 * s, 0.125 * s), suit, bevel=0.05 * s, gloss=0.5, shadow=0.15, outline=0.5, ow=0.006)
    v = ell(*q(0.050, 0.872), 0.088 * s, 0.080 * s)
    cv.shape(v, vgrad(visor[0], visor[1], base - 0.96 * s, base - 0.79 * s), bevel=0.02 * s, gloss=0.9, shadow=0, outline=0.5, ow=0.005)
    cv.over('#ffffff', ell(*q(0.018 if d > 0 else 0.075, 0.905), 0.022 * s, 0.013 * s) * 0.9)
    h = limb(q(-0.02, 0.70), arm, 0.165, 0.120, suit)
    if warm is not None:                             # light of the fire on the side that faces it
        m = union(KP.tube([q(0.0, 0.72), q(0.0, 0.42)], [0.27 * s, 0.25 * s]), KP.tube([q(0.05, 0.43), q(0.03, 0.08)], [0.16 * s, 0.12 * s]))
        cv.add(warm, m * np.clip((d * (XN - x) / s) / 0.12, 0, 1) * 0.55)
    return h


@reg
def fb4_regolith_sinter_works():
    """seen from the finished road: the paving machine with its glowing bar, hot slabs behind it, cool ones near us"""
    cv = Canvas(7171)
    K.space(cv, '#070a18', nstars=46)
    cam = Cam((-1.55, -3.95, 1.62), yaw=17.5, pitch=-8.6, f=1.20, c=(0.5, 0.47))
    K.planet(cv, 0.805, 0.150, 0.068, 'earth')
    K.hills(cv, 0.275, '#8f8c86', 0.035, 4)
    gx, gy, t, gm = ground(cv, cam, '#8b8883', '#5c5a58', rough=0.16, seed=1, scale=0.8, far='#a6a39c')
    pits(cv, cam, [(-2.6, 3.0, 0.55), (2.2, 2.2, 0.42), (3.4, 6.0, 1.0), (-3.2, 7.5, 1.1), (1.75, -0.9, 0.30), (-1.65, -0.9, 0.26), (0.6, 7.5, 0.8), (-1.6, 1.4, 0.22), (2.9, 0.4, 0.3)])
    q = 0.62                                         # the road: slabs with joints, hot near the bar
    u, v = (gx + 0.93) / q, (gy - 0.06) / q
    road = np.clip((0.93 - np.abs(gx)) / 0.02 + 0.5, 0, 1) * np.clip((0.06 - gy) / 0.02 + 0.5, 0, 1) * gm
    fu, fv = u - np.floor(u), v - np.floor(v)
    cell = np.floor(u) * 7 + np.floor(v) * 13
    tone = 0.92 + 0.13 * (np.sin(cell * 12.9898) * 43758.5453 % 1.0)
    e = np.minimum(np.minimum(fu, 1 - fu), np.minimum(fv, 1 - fv))
    slab = C('#c9ccd0') * tone[..., None] * (0.90 + 0.13 * np.clip(1 - fu, 0, 1) + 0.05 * fv)[..., None]
    joint = np.clip(1 - (e - 0.030) / 0.022, 0, 1)
    slab = slab * (1 - 0.66 * joint)[..., None]
    hotk = np.exp(np.minimum(gy - 0.06, 0) / 0.55)
    slab = lerp3(slab, '#ff7412', np.clip(hotk * 1.15, 0, 1) * (1 - 0.55 * joint))
    slab = lerp3(slab, '#ffc860', np.clip(hotk * 2.0 - 1.25, 0, 1))
    side = np.clip((gx - 0.93) / 0.03 + 0.5, 0, 1) * np.clip((1.05 - gx) / 0.03 + 0.5, 0, 1) * np.clip((0.06 - gy) / 0.02 + 0.5, 0, 1) * gm
    cv.mul(blur(road, 0.010), 0.30)
    cv.over(np.clip(slab, 0, 1).astype(np.float32), road)
    cv.over('#3c3a3a', side * 0.85)
    r = R3(cam)
    for x in (-0.86, 0.86):
        for y in (0.42, 1.02, 1.62):
            r.cyl((x - 0.12, y, 0.28), (x + 0.12, y, 0.28), 0.28, None, '#4a4e57', cap='#8d949e', spec=0.1)
            r.cyl((x - 0.14, y, 0.28), (x + 0.14, y, 0.28), 0.12, None, '#e2e6ea', spec=0.4)
    r.box(-0.72, 0.72, 0.18, 1.85, 0.30, 0.68, '#f4b01c')
    r.box(-0.62, 0.62, 0.62, 1.75, 0.68, 0.84, '#eef1f3')
    r.box(-0.60, 0.60, 0.78, 1.70, 0.90, 0.94, '#2c56b0', spec=0.7)
    r.box(-0.95, 0.95, -0.13, 0.17, 0.22, 0.44, '#c9ced4')
    for x in (-0.66, -0.22, 0.22, 0.66):                                       # the microwave horns above the bar
        r.cyl((x, 0.02, 0.44), (x, 0.02, 0.62), 0.11, 0.06, '#e8ecef')
        r.pipe([(x, 0.02, 0.62), (x, 0.02, 0.74), (x, 0.30, 0.74)], 0.035, '#4a525c')
    r.cyl((0.0, 0.42, 0.66), (0.0, 0.42, 1.20), 0.045, None, '#d8dde2')
    r.box(-0.22, 0.22, 0.30, 0.52, 1.18, 1.44, '#eef1f3')
    for x in (-0.11, 0.11):
        r.cyl((x, 0.29, 1.31), (x, 0.305, 1.31), 0.080, None, '#18202c', cap='#2a4a78', spec=0.8)
    r.lamps.append(((0.0, -0.6, 0.12), '#ff8a30', 0.9, 0.5))
    r.draw(cv, ground=0.0, gsh=0.72)
    bar = poly(cam.pts([(-0.93, -0.13, 0.02), (0.93, -0.13, 0.02), (0.93, -0.13, 0.225), (-0.93, -0.13, 0.225)]))
    hot(cv, bar, '#ff6a0c', '#fff6cc', '#ffbe44', 0.045, 1.0)
    cv.add('#ff8a2a', blur(bar, 0.05) * 0.45)
    return fin(cv, 'steel')


@reg
def fb4_lunar_mass_driver_range():
    """coil rings in a dead straight row to the horizon; the canister comes out on its blue streak"""
    cv = Canvas(7172)
    K.space(cv, '#05070f', nstars=60)
    cam = Cam((3.1, -6.3, 2.55), yaw=-18, pitch=-3.5, f=1.30, c=(0.49, 0.42))
    K.hills(cv, 0.352, '#8f8c86', 0.030, 4)
    ground(cv, cam, '#8f8d88', '#646260', rough=0.15, seed=4, scale=0.5, far='#aeaba3')
    pits(cv, cam, [(3.4, 2.6, 0.55), (-3.4, 3.2, 0.7), (4.4, 6.5, 0.9), (2.1, -1.4, 0.34), (-4.6, 9.0, 1.2), (6.5, 13.0, 1.8), (2.9, 5.6, 0.35), (3.0, -2.6, 0.25), (-4.5, 16.0, 1.5)])
    Z0, R = 1.50, 1.28
    sun = (-0.42, -0.52, 0.74)
    r = R3(cam, sun=sun, amb=0.36)
    r.reach = 24
    r.box(-0.60, 0.60, -3.4, 70.0, 0.0, 0.14, '#b9b7b0')
    r.box(-0.60, -0.44, -3.4, 70.0, 0.14, 0.22, '#eceae4', cast=False)
    r.box(0.44, 0.60, -3.4, 70.0, 0.14, 0.22, '#eceae4', cast=False)
    ys = [0.55 + 3.15 * i for i in range(17)]
    r.cyl((0, 80, Z0), (0, -0.2, Z0), 0.17, None, '#dff6ff', n=14, caps='', emit=1.0, cast=False)
    for y in ys:
        far = y > 16
        r.hoop((0, y, Z0), (0, 1, 0), R, 0.90, 0.62, '#77849a' if not far else '#8d99ac', '#58a4ff', n=20 if far else 44, spec=0.55, cast=not far)
        if not far:
            for q in (-0.35, 0.35):
                r.hoop((0, y + q, Z0), (0, 1, 0), R + 0.045, R - 0.13, 0.10, '#f2f5f8', n=44, spec=0.5, cast=False)
            r.hoop((0, y, Z0), (0, 1, 0), R + 0.05, R, 0.20, '#f59a1a', n=44, spec=0.4, cast=False)
        r.box(-0.46, 0.46, y - 0.30, y + 0.30, 0.10, 0.44, '#59626f', cast=not far)
        if y < 12:
            r.lamps.append(((0.0, y - 0.9, Z0), '#3f90ff', 0.75, 0.9))
    r.draw(cv, ground=0.0, gsh=0.68)
    a, b = cam(0, 0.0, Z0), cam(0, 80, Z0)
    st = poly([(a[0], a[1] - 0.075), (a[0], a[1] + 0.075), (b[0], b[1] + 0.005), (b[0], b[1] - 0.005)])
    cv.add('#1a78ff', blur(st, 0.022) * 0.62)
    core = poly([(a[0], a[1] - 0.022), (a[0], a[1] + 0.022), (b[0], b[1] + 0.002), (b[0], b[1] - 0.002)])
    cv.add('#8fd0ff', blur(core, 0.006) * 0.55)
    r2 = R3(cam, sun=sun)
    r2.cyl((0, 0.20, Z0), (0, -1.05, Z0), 0.56, None, '#f6f8fa', spec=0.5, n=40)
    r2.cyl((0, -1.05, Z0), (0, -1.75, Z0), 0.56, 0.20, '#f08a1c', spec=0.5, n=40)
    r2.cyl((0, -0.30, Z0), (0, -0.55, Z0), 0.575, None, '#f08a1c', caps='', spec=0.5, n=40)
    r2.lamps.append(((0.6, 1.0, Z0 + 0.4), '#4aa0ff', 1.3, 0.7))
    r2.draw(cv)
    p = cam(0, 0.35, Z0)
    cv.add('#58b4ff', blur(ell(p[0] + 0.02, p[1] - 0.005, 0.045, 0.085), 0.028) * 0.85)
    return fin(cv, 'steel')


@reg
def fb4_lunar_oxygen_works():
    """a bucket wheel feeds the furnace; three great spheres hold the oxygen"""
    cv = Canvas(7173)
    K.space(cv, '#05070f', nstars=44)
    cam = Cam((0.0, -8.0, 2.05), yaw=0, pitch=-2.6, f=1.30, c=(0.5, 0.52))
    K.hills(cv, 0.452, '#a8a59e', 0.030, 4)
    ground(cv, cam, '#aeaba4', '#83807c', rough=0.13, seed=7, scale=0.45, far='#c3c0b8')
    pits(cv, cam, [(-4.0, 6.0, 0.9), (2.4, -3.4, 0.42), (-3.0, 2.2, 0.4), (4.4, 3.4, 0.8), (-0.9, -4.7, 0.3)])
    r = R3(cam)
    for x, y in ((0.02, 4.3), (-2.12, 2.6), (2.16, 2.6)):                       # the spheres
        L = [(x + 1.04 * math.cos(math.radians(a)), y + 1.04 * math.sin(math.radians(a))) for a in (50, 130, 230, 310)]
        for i, (u, v) in enumerate(L):
            r.beam((u, v, 0), (x + (u - x) * 0.84, y + (v - y) * 0.84, 2.75), 0.16, '#aab4c2')
            r.beam((u, v, 1.05), (*L[(i + 1) % 4], 1.05), 0.09, '#8a94a2')
        r.ball((x, y, 3.38), 1.27, '#a4d8fa', spec=0.80)
        r.torus((x, y, 3.38), (0, 0, 1), 1.28, 0.062, '#f4fafd', n=40, m=6)
        r.cyl((x, y, 4.60), (x, y, 4.80), 0.24, None, '#e8eef4')
    r.pipe([(0.55, -1.55, 1.35), (1.62, -1.35, 1.35), (1.62, -1.35, 0.55), (2.16, 0.2, 0.55), (2.16, 2.6, 0.55), (2.16, 2.6, 2.2)], 0.10, '#a4d8fa', n=14)
    fx, fy = 0.02, -1.85                             # the furnace
    r.cyl((fx, fy, 0), (fx, fy, 1.05), 0.80, 0.72, '#7a4a3a', n=30)
    r.cyl((fx, fy, 1.05), (fx, fy, 1.62), 0.72, 0.42, '#8c5844', n=30)
    r.cyl((fx, fy, 1.62), (fx, fy, 1.96), 0.36, 0.66, '#aab4c0', n=30, inside='#8e8b86')
    for z, q in ((0.10, 0.85), (1.05, 0.77)):
        r.hoop((fx, fy, z), (0, 0, 1), q, q - 0.10, 0.13, '#d3dae2', n=30)
    wx, wy, wz = -1.62, -1.45, 1.06                  # the bucket wheel and its belt
    r.hoop((wx, wy, wz), (0, 1, 0), 0.66, 0.50, 0.24, '#f7b21a', n=36)
    for i in range(8):
        a = math.radians(45 * i + 12)
        r.beam((wx, wy, wz), (wx + 0.56 * math.cos(a), wy, wz + 0.56 * math.sin(a)), 0.085, '#f7b21a')
        with r.at(wx, wy, wz, roll=45 * i + 12):
            r.box(-0.17, 0.13, -0.20, 0.20, 0.63, 0.92, '#5a6472')
            r.box(-0.22, -0.13, -0.22, 0.22, 0.62, 1.00, '#dfe5ea')
            r.box(-0.15, 0.12, -0.17, 0.17, 0.90, 0.965, '#a29f99', spec=0.05)
    r.cyl((wx, wy - 0.24, wz), (wx, wy + 0.24, wz), 0.17, None, '#e6ebef')
    r.beam((wx, wy + 0.42, 0.0), (wx, wy + 0.42, 1.2), 0.16, '#7d8794')
    r.beam((wx - 0.25, wy + 0.50, 1.90), (fx - 0.30, fy + 0.35, 2.32), 0.40, '#39414c', h=0.10)
    r.beam((-0.80, fy + 0.60, 0.0), (-0.80, fy + 0.60, 2.05), 0.10, '#7d8794')
    for k in range(6):                               # dust on the belt
        f = k / 5.0
        r.ball((wx - 0.20 + (fx - 0.34 - wx + 0.20) * f, wy + 0.46 + (fy + 0.33 - wy - 0.46) * f, 2.00 + 0.40 * f), 0.15, '#a5a29b', spec=0.05)
    for x, y, q in ((fx - 0.12, fy - 0.10, 0.30), (fx + 0.20, fy - 0.05, 0.30)):
        r.ball((x, y, 1.90), q, '#9b9892', spec=0.05)
    r.lamps.append(((fx + 0.25, fy - 1.25, 0.45), '#ff8a2c', 1.2, 0.6))
    r.beam((fx + 0.14, fy - 0.80, 0.10), (1.70, -3.5, 0.10), 0.42, '#7a7f88', h=0.20)   # channel for the molten slag
    r.draw(cv, ground=0.0, gsh=0.62)
    P = cam.pts([(fx - 0.33, fy - 0.78, 0.18), (fx + 0.33, fy - 0.78, 0.18)])
    w = abs(P[1][0] - P[0][0]) / 2
    mx, my = (P[0][0] + P[1][0]) / 2 - 0.004, P[0][1]
    mouth = union(rect(mx - w, my - 0.085, mx + w, my), ell(mx, my - 0.085, w))
    cv.shape(union(rect(mx - w - 0.018, my - 0.085, mx + w + 0.018, my), ell(mx, my - 0.085, w + 0.018)), '#3a2a26', bevel=0.010, gloss=0.2, shadow=0, outline=0.4)
    hot(cv, mouth, '#ff6a10', '#fff4c8', '#ffb43a', 0.040, 1.0)
    ch = poly(cam.pts([(fx + 0.04, fy - 0.84, 0.21), (fx + 0.26, fy - 0.80, 0.21), (1.79, -3.42, 0.21), (1.57, -3.52, 0.21)]))
    hot(cv, ch, '#ff6a10', '#ffeaa8', '#ffb43a', 0.022, 0.8)
    return fin(cv, 'steel')


@reg
def fb4_farside_quantum_observatory():
    """the golden chandelier of a refrigerator hangs in its frame on the black floor of a crater"""
    cv = Canvas(7174)
    K.space(cv, '#060914', nstars=110)
    n = noise(cv.rng, 5, 3)
    rim = 0.300 - 0.135 * (abs(XN - 0.5) * 2) ** 1.3 + 0.060 * (n[int(0.3 * H)][None, :] - 0.5)      # far wall of the crater
    wall = np.clip((YN - rim) / 0.004 + 0.5, 0, 1).astype(np.float32)
    n2 = noise(cv.rng, 11, 4)
    cv.over(np.clip(vgrad('#1f2636', '#080b14', 0.16, 0.62) * (0.70 + 0.6 * n2[..., None]), 0, 1).astype(np.float32), wall)
    lit = np.clip(1 - (YN - rim) / (0.012 + 0.030 * n2), 0, 1) * wall          # sunlight touches only the crest: down here it is always night
    cv.over('#fff2d8', (lit ** 0.8 * np.clip(0.45 + 0.8 * n, 0, 1)).astype(np.float32))
    cam = Cam((0.25, -6.6, 2.35), yaw=-2.2, pitch=-4.5, f=1.42, c=(0.5, 0.52))
    gx, gy, t, gm = ground(cv, cam, '#1d2230', '#12151f', rough=0.25, seed=9, scale=0.7)
    d = np.hypot(gx, gy)
    cv.add('#16c4f6', np.exp(-(d / 1.15) ** 2) * gm * 0.60)
    cv.add('#0a4a7a', np.exp(-(d / 2.6) ** 2) * gm * 0.6)
    r = R3(cam, sun=(-0.55, -0.62, 0.56), amb=0.34, dif=0.95)
    st = '#93a0b0'
    for sx in (-1, 1):                               # the frame: two A-shaped legs, a beam across
        for sy in (-0.75, 0.75):
            r.beam((sx * 1.95, sy, 0), (sx * 1.42, 0, 3.95), 0.14, st)
        r.beam((sx * 1.80, -0.52, 1.25), (sx * 1.80, 0.52, 1.25), 0.10, st)
    r.box(-1.75, 1.75, -0.16, 0.16, 3.85, 4.12, '#aeb9c6')

    def gold(p):                                     # turned metal: two bright fans from the middle
        a = np.arctan2(p[:, 1], p[:, 0])
        k = 0.80 + 0.42 * np.clip(np.cos(2 * (a - 0.9)), -0.6, 1) ** 1 + 0.05 * np.cos(np.hypot(p[:, 0], p[:, 1]) * 60)
        return C('#f3b428') * k[:, None] + C('#ffe7a0') * (np.clip(np.cos(2 * (a - 0.9)) - 0.72, 0, 1) * 1.6)[:, None]
    g2, cu = '#ffcf4a', '#e07a2a'
    Zs = [(3.42, 1.20), (2.86, 1.08), (2.32, 0.92), (1.84, 0.74), (1.42, 0.55), (1.08, 0.36)]
    r.cyl((0, 0, 3.42), (0, 0, 3.9), 0.30, None, '#dfe5ec')
    for i, (z, R) in enumerate(Zs):
        r.cyl((0, 0, z - 0.055), (0, 0, z + 0.055), R, None, '#ffc638', n=44, spec=0.9, cap=gold)
        z1 = Zs[i + 1][0] if i + 1 < len(Zs) else 0.80
        R1 = Zs[i + 1][1] if i + 1 < len(Zs) else 0.26
        for k in range(6):
            a = math.radians(60 * k + 18 + 17 * i)
            q = min(R, R1) * 0.86
            r.cyl((q * math.cos(a), q * math.sin(a), z1), (q * math.cos(a), q * math.sin(a), z), 0.036, None, cu if k % 2 else g2, n=8, caps='', spec=0.7)
        r.cyl((0, 0, z1), (0, 0, z), R1 * 0.34, None, '#eef1f5' if i % 2 else '#d98a34', n=20, caps='', spec=0.7)
        if 0 < i < 5:                                # coaxial cables in loops
            for k in range(5):
                a = -90 + (k - 2) * 26
                c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
                q = R1 * 0.92
                r.pipe([(q * c, q * s_, z - 0.05), (q * 1.12 * c, q * 1.12 * s_, (z + z1) / 2 + 0.05), (q * c, q * s_, z1 + 0.05)], 0.022, '#f3e3b0', n=6)
    r.cyl((0, 0, 0.66), (0, 0, 0.84), 0.25, None, '#eef2f6', n=24, spec=0.8)
    for k in range(4):                               # the sample in its cage
        a = math.radians(90 * k + 40)
        r.cyl((0.19 * math.cos(a), 0.19 * math.sin(a), 0.28), (0.19 * math.cos(a), 0.19 * math.sin(a), 0.68), 0.026, None, '#ffcf4a', n=8, caps='', spec=0.7)
    r.cyl((0, 0, 0.24), (0, 0, 0.30), 0.23, None, '#ffcf4a', n=24, spec=0.8)
    with r.at(0, 0, 0.47, yaw=35):
        r.box(-0.105, 0.105, -0.105, 0.105, -0.105, 0.105, '#dffcff', emit=1.0, cast=False)
    r.lamps.append(((0, -0.3, 0.42), '#20c8ff', 1.8, 0.75))
    r.draw(cv, ground=0.0, gsh=0.25, ol=0.75)
    u_, v_ = cam(0, 0, 0.47)
    q = ell(u_, v_, 0.026)
    cv.glow(q, '#18d8ff', 0.075, 2.6)
    cv.glow(q, '#18d8ff', 0.030, 1.8)
    cv.glow(q, '#c8faff', 0.010, 0.9)
    for a in (0, 90):                                # a cold star
        cv.add('#a8f2ff', blur(rot(ell(u_, v_, 0.135, 0.0045), a, u_, v_), 0.0022) * 0.9)
    return fin(cv, 'steel', vig=0.2)


@reg
def fb4_selenian_vacuum_foundry():
    """a ladle pours white-hot metal into a long mould under the black sky"""
    cv = Canvas(7175)
    K.space(cv, '#05060d', nstars=60)
    cam = Cam((0.35, -6.4, 2.35), yaw=0, pitch=-6.0, f=1.30, c=(0.5, 0.50))
    ground(cv, cam, '#96938e', '#5e5c5a', rough=0.15, seed=12, scale=0.55, far='#a9a69e')
    pits(cv, cam, [(-3.4, 5.5, 0.9), (3.6, 4.2, 0.8), (1.0, 6.5, 0.9), (-2.7, 1.4, 0.35), (2.9, 1.2, 0.3)])
    r = R3(cam, amb=0.36)
    # mould: a long box, its channel full of light
    my = -30
    with r.at(0.60, -0.55, 0, yaw=my):
        r.box(-0.75, 2.60, -0.52, 0.52, 0.0, 0.52, '#4b5059')
        for x in (-0.60, 0.35, 1.30, 2.25):
            r.box(x - 0.09, x + 0.09, -0.60, 0.60, 0.0, 0.56, '#79818c')
    tilt = 50.0
    pv = np.array([-0.95, 0.15, 2.95])
    Rb, Rt, zb, zt = 0.78, 1.05, -1.08, 0.86
    with r.at(*pv, yaw=-24):                         # yoke and hook
        for sy in (-1.18, 1.18):
            r.beam((0, sy, -0.12), (0, sy, 1.62), 0.20, '#f0ae20')
            r.cyl((0, sy - 0.10, 0), (0, sy + 0.10, 0), 0.24, None, '#dfe4ea')
        r.beam((0, -1.28, 1.62), (0, 1.28, 1.62), 0.26, '#f0ae20')
        r.cyl((0, 0, 1.6), (0, 0, 5.0), 0.09, None, '#9aa4b0')
    with r.at(*pv, yaw=-24, roll=tilt):
        r.cyl((0, 0, zb), (0, 0, zt), Rb, Rt, '#7e8792', n=40, caps='a', inside=lambda p: lerp3('#d83a0a', '#ffc24a', np.clip((p[:, 0] + 0.5) * 0.9, 0, 1)), spec=0.35)
        for z in (-0.55, 0.05):
            q = Rb + (Rt - Rb) * (z - zb) / (zt - zb)
            r.hoop((0, 0, z), (0, 0, 1), q + 0.075, q - 0.02, 0.17, '#aab4bf', n=40)
        r.hoop((0, 0, zt), (0, 0, 1), Rt + 0.09, Rt - 0.11, 0.13, '#c79a6a', n=40)
        r.box(Rt - 0.12, Rt + 0.30, -0.24, 0.24, zt - 0.07, zt + 0.02, '#c79a6a')
        lip = r.w((Rt + 0.28, 0, zt + 0.05))
    r.lamps.append(((lip[0] + 0.35, -0.9, 1.0), '#ff8a2c', 1.5, 1.0))
    r.draw(cv, ground=0.0, gsh=0.66)
    # glowing metal inside the ladle, seen through its mouth
    # the melt itself: level surface at the lip
    ph = math.radians(tilt)
    pts = []
    yaw = math.radians(-24)
    for a in np.linspace(0, 2 * math.pi, 40):
        xl, yl = (Rt - 0.12) * math.cos(a), (Rt - 0.12) * math.sin(a)
        zl = ((lip[2] - pv[2] - 0.02) + xl * math.sin(ph)) / math.cos(ph)
        zl = max(zb + 0.3, min(zt - 0.02, zl))
        wx, wz = xl * math.cos(ph) + zl * math.sin(ph), -xl * math.sin(ph) + zl * math.cos(ph)
        pts.append((pv[0] + wx * math.cos(yaw) - yl * math.sin(yaw), pv[1] + wx * math.sin(yaw) + yl * math.cos(yaw), pv[2] + wz))
    melt = poly(cam.pts(pts))
    inner = poly(cam.pts([tuple(q) for q in [(pv[0] + ((Rt - 0.12) * math.cos(a) * math.cos(ph) + zt * math.sin(ph)) * math.cos(yaw) - (Rt - 0.12) * math.sin(a) * math.sin(yaw),
                                             pv[1] + ((Rt - 0.12) * math.cos(a) * math.cos(ph) + zt * math.sin(ph)) * math.sin(yaw) + (Rt - 0.12) * math.sin(a) * math.cos(yaw),
                                             pv[2] - (Rt - 0.12) * math.cos(a) * math.sin(ph) + zt * math.cos(ph)) for a in np.linspace(0, 2 * math.pi, 40)]]))
    cv.over(vgrad('#e8480c', '#ffb23a', 0.15, 0.36), inner * 0.95)
    cv.over('#fff0b0', melt * inner)
    cv.glow(inner, '#ff8a24', 0.03, 0.8)
    # the stream
    a = cam(*lip)
    tx, ty, tz = 0.60 + 0.30 * math.cos(math.radians(my)), -0.55 + 0.30 * math.sin(math.radians(my)), 0.52
    b = cam(tx, ty, tz)
    S = [(a[0] - 0.030, a[1] - 0.012), (a[0] + 0.012, a[1] + 0.012), (a[0] + (b[0] - a[0]) * 0.62, a[1] + (b[1] - a[1]) * 0.30), (a[0] + (b[0] - a[0]) * 0.90, a[1] + (b[1] - a[1]) * 0.65), b]
    stream = KP.tube(S, [0.060, 0.062, 0.050, 0.042, 0.046])
    with_ = lambda x, y: (0.60 + x * math.cos(math.radians(my)) - y * math.sin(math.radians(my)), -0.55 + x * math.sin(math.radians(my)) + y * math.cos(math.radians(my)))
    slot = poly(cam.pts([(*with_(x, y), 0.525) for x, y in ((-0.55, -0.27), (2.45, -0.27), (2.45, 0.27), (-0.55, 0.27))]))
    hot(cv, slot, '#ff5f0a', '#fff0b8', '#ffb43a', 0.040, 1.0)
    cv.mul(union(*[poly(cam.pts([(*with_(x - 0.09, -0.3), 0.565), (*with_(x + 0.09, -0.3), 0.565), (*with_(x + 0.09, 0.3), 0.565), (*with_(x - 0.09, 0.3), 0.565)])) for x in (1.30, 2.25)]), 0.50)
    hot(cv, stream, '#ff7a14', '#fffbe6', '#ffd870', 0.045, 1.2)
    cv.add('#ffe9a8', blur(ell(b[0], b[1], 0.05, 0.022), 0.012))
    for i in range(14):                              # a few sparks: they fly far here
        q = cv.rng.random(3)
        x, y = b[0] + (q[0] - 0.45) * 0.36, b[1] - 0.02 - q[1] * 0.17
        cv.glow(ell(x, y, 0.006), '#ffb040', 0.010, 1.0)
        cv.over('#fff0c0', ell(x, y, 0.0055))
    astro(cv, 0.155, 0.925, 0.40, d=1, arm=(50, 95), arm2=(35, 80), warm='#ff9a3c')
    return fin(cv, 'steel')


@reg
def fb4_lunar_anchor_tether():
    """the anchor tower on the Moon, the ribbon that rises to the Earth, a climber on it"""
    cv = Canvas(7176)
    K.space(cv, '#0c1a44', neb='#1d3a86', nstars=80)
    ex, ey, er = 0.745, 0.205, 0.135
    K.planet(cv, ex, ey, er, 'earth')
    cam = Cam((0.0, -9.5, 1.45), yaw=0, pitch=10.5, f=1.28, c=(0.5, 0.52))
    R = 2.6                                          # the ground of the Moon: a gently curved horizon
    hy = 0.775
    dy = YN - (hy + R - np.sqrt(np.maximum(R * R - (XN - 0.42) ** 2, 0)))
    m = np.clip(dy / 0.004 + 0.5, 0, 1).astype(np.float32)
    n = noise(cv.rng, 16, 4)
    g = vgrad('#b7bed0', '#5d6480', hy, 1.0) * (0.84 + 0.32 * n[..., None])
    cv.over(np.clip(g, 0, 1).astype(np.float32), m)
    from kit_props import craters
    craters(cv, [(0.92, 0.845, 0.075, 0.018), (0.07, 0.860, 0.05, 0.013), (0.56, 0.955, 0.07, 0.024), (0.52, 0.805, 0.03, 0.006)])
    r = R3(cam, amb=0.42, skyc=(0.80, 0.95, 1.30))
    tx, h, st = -1.85, 2.15, '#d3dbe6'
    B, Tt = 0.92, 0.28
    c = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    lv = [0.0, 0.38, 0.70, 1.0]
    lean = 0.22                                      # it leans the way the ribbon pulls
    at = lambda i, f: (tx + lean * h * f * f + c[i % 4][0] * (B + (Tt - B) * f ** 0.8), c[i % 4][1] * (B + (Tt - B) * f ** 0.8), h * f)
    for i in range(4):
        for a, b in zip(lv[:-1], lv[1:]):
            r.beam(at(i, a), at(i, b), 0.17, st)
            r.beam(at(i, a), at(i + 1, b), 0.065, '#9aa6b8')
            r.beam(at(i + 1, a), at(i, b), 0.065, '#9aa6b8')
        for f in lv[1:]:
            r.beam(at(i, f), at(i + 1, f), 0.09, st)
        x, y, _ = at(i, 0)
        r.box(x - 0.28, x + 0.28, y - 0.28, y + 0.28, 0, 0.22, '#8c94a6')
    hx = tx + lean * h
    r.box(hx - 0.50, hx + 0.50, -0.50, 0.50, h, h + 0.26, '#f0a72a')
    r.cyl((hx, 0, h + 0.26), (hx + 0.20, 0, h + 0.62), 0.32, 0.12, '#e8edf4')
    # a small lit base beside it
    r.ball((1.35, 0.4, 0.0), 0.70, '#dfe8f4', spec=0.6)
    r.cyl((2.35, 0.3, 0.0), (2.35, 0.3, 0.55), 0.38, None, '#c3ccdc', n=24)
    r.beam((1.3, 0.2, 0.18), (2.35, 0.2, 0.18), 0.30, '#aab4c6')
    r.draw(cv, ground=0.0, gsh=0.45)
    for x, z in ((1.05, 0.25), (1.35, 0.29), (1.65, 0.25), (2.35, 0.34)):
        u_, v_ = cam(x, -0.32, z)
        cv.glow(ell(u_, v_, 0.009), '#ffc04a', 0.010, 1.0)
        cv.over('#ffe6a0', ell(u_, v_, 0.0095))
    a = cam(hx + 0.17, 0, h + 0.55)
    b = (ex - 0.062, ey + 0.072)
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
    rb = poly([(a[0] - nx * 0.013, a[1] - ny * 0.013), (a[0] + nx * 0.013, a[1] + ny * 0.013), (b[0] + nx * 0.004, b[1] + ny * 0.004), (b[0] - nx * 0.004, b[1] - ny * 0.004)])
    cv.glow(rb, '#6fc4ff', 0.026, 1.2)
    cv.glow(rb, '#9fdcff', 0.010, 0.9)
    cv.over('#f6fcff', rb)
    f = 0.43                                         # the climber
    x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
    an = math.degrees(math.atan2(b[0] - a[0], a[1] - b[1]))
    M_ = lambda m: rot(m, -an, x, y)
    cv.glow(ell(x, y, 0.05, 0.07), '#4ab4ff', 0.05, 0.6)
    cv.shape(M_(rrect(x - 0.074, y - 0.022, x + 0.074, y + 0.082, 0.014)), '#e9893a', bevel=0.014, gloss=0.4, shadow=0)
    cv.mul(M_(union(rect(x - 0.028, y - 0.02, x - 0.020, y + 0.082), rect(x + 0.020, y - 0.02, x + 0.028, y + 0.082))), 0.4)
    cv.shape(M_(rrect(x - 0.058, y - 0.092, x + 0.058, y - 0.012, 0.026)), '#f3f6fa', bevel=0.020, gloss=0.6, shadow=0)
    w = M_(union(*[ell(x + k, y - 0.052, 0.013) for k in (-0.032, 0.0, 0.032)]))
    cv.glow(w, '#ffd060', 0.012, 0.9)
    cv.over('#ffe9a0', w)
    cv.over('#eaf8ff', M_(rect(x - 0.008, y - 0.122, x + 0.008, y - 0.092)))
    return fin(cv, 'steel')


@reg
def fb4_lava_tube_warren():
    """a town in a lava tube: terraces of small lit houses on both walls, sunlight falls through the skylight"""
    cv = Canvas(7177)
    cv.fill('#15171f')
    cam = Cam((0.0, -2.7, 2.05), yaw=0, pitch=3.0, f=0.84, c=(0.5, 0.575))
    r = R3(cam, sun=(-0.25, -0.70, 0.66), amb=0.36, dif=0.34, sunc=(1.0, 0.98, 1.0), skyc=(0.80, 0.94, 1.20))
    rng = np.random.default_rng(77)
    A, Bz, z0 = 4.55, 5.0, 0.55
    bump = tile(1.5, 260)
    us, vs = np.linspace(-6, 186, 46), np.r_[np.linspace(-1.2, 12, 30), np.linspace(13.2, 40, 14)]
    kk = 1 + 0.085 * samp(bump, us[:, None] * 0.011 * np.ones((1, len(vs))), vs[None] * 0.075 * np.ones((len(us), 1)))
    iu, iv = {float(u): i for i, u in enumerate(us)}, {float(v): i for i, v in enumerate(vs)}

    def tube_(u, v):
        a, k = math.radians(u), float(kk[iu[float(u)], iv[float(v)]])
        return A * k * math.cos(a), v, z0 + Bz * k * math.sin(a)
    r.surf(tube_, us, vs, '#747886', cast=False, spec=0.10)
    r.box(-1.75, 1.75, -1.5, 40, -0.2, 0.0, '#5a8a3c', skip='bdlr', cast=False, spec=0)       # gardens on the floor, a path
    pal = [C(c) for c in ('#4f8f3a', '#79ac3e', '#3a7a3c', '#a59a40')]
    for k in range(16):
        y0, y1 = -1.2 + k * 1.6, -1.2 + (k + 1) * 1.6
        for x0, x1, j in ((-1.72, -0.34, 0), (0.34, 1.72, 2)):
            r.face([(x0, y0 + 0.06, 0.01), (x1, y0 + 0.06, 0.01), (x1, y1 - 0.06, 0.01), (x0, y1 - 0.06, 0.01)], pal[(k + j) % 4], (0, 0, 1), cast=False, spec=0)
    r.box(-0.32, 0.32, -1.5, 40, 0.0, 0.02, '#d8c49a', skip='bdlr', cast=False, spec=0)
    walls = ['#f2e4c8', '#e9cfa6', '#f4efe2', '#e4b994', '#d6dfe2']
    roofs = ['#c4562f', '#a8432a', '#d27a34', '#8c4a3a']
    glow = []

    def house(sd, x0, y, z, w, d, h, rh):
        xa, xb = sorted((sd * x0, sd * (x0 + w)))
        xm = (xa + xb) / 2
        wc, rc = walls[int(rng.integers(5))], roofs[int(rng.integers(4))]
        r.face([(xa, y, z), (xb, y, z), (xb, y, z + h), (xm, y, z + h + rh), (xa, y, z + h)], wc, (0, -1, 0), cast=False, spec=0.05)
        xs = xa if sd > 0 else xb                    # the side that looks to the street
        r.face([(xs, y, z), (xs, y + d, z), (xs, y + d, z + h), (xs, y, z + h)], wc, (-sd, 0, 0), cast=False, spec=0.05)
        o = 0.07
        for s_ in (-1, 1):
            xe = xa - o if s_ < 0 else xb + o
            ze = z + h - o * rh / (w / 2)
            r.face([(xe, y - o, ze), (xm, y - o, z + h + rh + 0.02), (xm, y + d, z + h + rh + 0.02), (xe, y + d, ze)], rc, (s_ * rh, 0, w / 2), two=True, cast=False, spec=0.05)
        lit = []
        for a, b, c, e in ((0.16, 0.42, 0.30, 0.78), (0.58, 0.84, 0.30, 0.78)):
            lit.append([(xa + (xb - xa) * a, y - 0.01, z + h * c), (xa + (xb - xa) * b, y - 0.01, z + h * c), (xa + (xb - xa) * b, y - 0.01, z + h * e), (xa + (xb - xa) * a, y - 0.01, z + h * e)])
            r.face(lit[-1], '#ffd257', (0, -1, 0), emit=1, cast=False)
        r.face([(xs - sd * 0.01, y + d * 0.2, z + h * 0.30), (xs - sd * 0.01, y + d * 0.8, z + h * 0.30), (xs - sd * 0.01, y + d * 0.8, z + h * 0.78), (xs - sd * 0.01, y + d * 0.2, z + h * 0.78)], '#ffc23c', (-sd, 0, 0), emit=1, cast=False)
        if y < 9:
            glow.extend(lit)
    for sd in (-1, 1):
        for k, (x0, z) in enumerate(((1.75, 0.34), (2.62, 1.55), (3.35, 2.78))):
            xa, xb = sorted((sd * x0, sd * 5.2))
            r.box(xa, xb, -1.5, 40, -0.2 if k == 0 else z - 1.35, z, '#5d606c', skip='bd', cast=False, spec=0.05)
            y = (0.95, 1.55, 2.6)[k] + (0.45 if sd > 0 else 0.0)
            while y < 22:
                w, h = 0.80 + 0.12 * rng.random(), 0.56 + 0.10 * rng.random()
                house(sd, x0 + 0.10, y, z, w, 0.85, h, 0.36)
                y += 1.75 + 0.35 * rng.random()
    r.lamps += [((0, 6.0, 1.6), '#fff2d0', 1.25, 2.3), ((0, 0.8, 2.6), '#ff9a4a', 0.34, 3.0)]
    r.draw(cv, ol=0, halo=0.60, haze=('#565e74', 6, 30, 0.80))
    gm = Z()
    for P in glow:
        q = cam.pts(P)
        if any(-0.02 < u_ < 1.02 for u_, _ in q):
            gm = np.maximum(gm, poly(q))
    cv.glow(gm, '#ff9428', 0.020, 0.95)
    # the skylight and its shaft of light
    hy, hz = 6.2, z0 + Bz - 0.15
    hole = KP.curve_m(cam.pts([((1.05 + 0.13 * math.sin(3 * a + 1)) * math.cos(a), hy + 1.6 * math.sin(a), hz) for a in np.linspace(0, 2 * math.pi, 15)[:-1]]))
    P0, P1 = cam(-0.98, hy, hz), cam(0.98, hy, hz)
    Q0, Q1 = cam(-1.30, 5.6, 0.0), cam(1.10, 5.6, 0.0)
    sh = poly([P0, P1, Q1, Q0])
    g = np.clip(1.10 - 0.50 * (YN - P0[1]) / (Q0[1] - P0[1]), 0.25, 1)
    cv.add('#fff0c8', blur(sh, 0.010) * g * 0.58)
    lerp = lambda a, b, f: (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
    cv.add('#fffaf0', blur(poly([lerp(P0, P1, 0.30), lerp(P0, P1, 0.62), lerp(Q0, Q1, 0.62), lerp(Q0, Q1, 0.30)]), 0.012) * g * 0.34)
    c = cam(-0.10, 5.6, 0.0)
    cv.add('#fff4c8', blur(ell(c[0], c[1], 0.125, 0.036), 0.010) * 0.75)
    K.tree(cv, c[0] - 0.035, c[1] + 0.010, 0.115, 'round', '#5fae3c')
    K.tree(cv, c[0] + 0.050, c[1] + 0.004, 0.085, 'round', '#7cc04a')
    cv.add('#fff4d0', blur(sh, 0.008) * band(c[1] - 0.14, c[1] + 0.01) * 0.22)
    cv.glow(hole, '#fff4d8', 0.034, 1.0)
    cv.over('#fffdf4', hole)
    return fin(cv, 'steel', vig=0.25)


@reg
def fb4_mare_picoforge():
    """a wide disc sunk in the plain, thin rings of light on it; an atom takes shape above its centre"""
    cv = Canvas(7178)
    K.space(cv, '#0a0820', neb='#2c1a5e', nstars=60)
    cam = Cam((0.0, -6.0, 3.0), yaw=0, pitch=-13.0, f=1.15, c=(0.5, 0.56))
    gx, gy, t, gm = ground(cv, cam, '#8d8a96', '#5a5768', rough=0.14, seed=21, scale=0.4, far='#a5a2ae')
    pits(cv, cam, [(-4.4, 5.6, 0.8), (4.0, 6.4, 0.9), (0.6, 8.6, 1.0), (-3.3, -2.0, 0.3), (3.3, -2.4, 0.35)])
    cy, R, dp = 1.35, 3.05, 0.42
    inr = np.clip((R - np.hypot(gx, gy - cy)) / 0.02 + 0.5, 0, 1) * gm
    lip = np.exp(-((np.hypot(gx, gy - cy) - R - 0.09) / 0.09) ** 2) * gm
    cv.over('#d9dae6', lip.astype(np.float32) * 0.9)
    hx, hy_, t2, ok2 = cam.plane(-dp)
    d = np.hypot(hx, hy_ - cy)
    fl = np.clip((R - d) / 0.02 + 0.5, 0, 1) * inr
    cv.over(vgrad('#6a62a0', '#332c5a', 0.35, 0.60), inr)                      # the wall of the pit
    cv.over(lerp3('#3a2478', '#0e0a26', np.clip(d / R, 0, 1) ** 0.7), fl)
    w = 0.020 + 0.006 * t2 / 6.0
    ringm = np.zeros_like(d)
    for q in (0.55, 1.00, 1.45, 1.90, 2.35, 2.78):
        ringm = np.maximum(ringm, np.exp(-((d - q) / w) ** 2) * (1.05 - 0.12 * q))
        cv.add('#7a3cff', (np.exp(-((d - q) / (w * 5.0)) ** 2) * 0.42).astype(np.float32) * fl)
    cv.add('#e6d4ff', ringm.astype(np.float32) * fl)
    cv.add('#a070ff', (np.exp(-(d / 0.75) ** 2)).astype(np.float32) * fl * 0.95)
    an = np.arctan2(hy_ - cy, hx)
    cv.add('#c0a0ff', (np.clip(np.cos(an * 12) * 6 - 5.2, 0, 1) * 0.35 * (d > 0.5)).astype(np.float32) * fl)
    # the light that rises from it
    c0 = cam(0, cy, -dp)
    ax, ay, s = 0.5, 0.335, 0.265
    cone = poly([(c0[0] - 0.105, c0[1]), (c0[0] + 0.105, c0[1]), (ax + 0.035, ay), (ax - 0.035, ay)])
    cv.add('#a878ff', blur(cone, 0.014) * np.clip((YN - ay) / (c0[1] - ay), 0, 1) * 0.75)
    for i in range(26):
        q = cv.rng.random(2)
        y = ay + (c0[1] - ay) * q[0]
        x = 0.5 + (q[1] - 0.5) * 0.18 * (0.35 + q[0])
        cv.glow(ell(x, y, 0.005), '#c8a0ff', 0.008, 0.8)
        cv.over('#ffffff', ell(x, y, 0.0048 + 0.003 * q[1]))
    cv.add('#6a34d8', np.clip(1 - np.hypot(XN - ax, YN - ay) / 0.36, 0, 1) ** 1.6 * 0.75)
    for a in (0, 60, 120):                           # its shells
        o = rot(ring(ax, ay, s, s * 0.36, 0.015), a, ax, ay)
        cv.glow(o, '#9a5cff', 0.018, 0.9)
        cv.over('#f0e6ff', o)
    for a, t_ in ((0, 28), (60, 205), (120, 118)):
        a, t_ = math.radians(a), math.radians(t_)
        x0, y0 = s * math.cos(t_), s * 0.36 * math.sin(t_)
        x, y = ax + x0 * math.cos(a) + y0 * math.sin(a), ay - x0 * math.sin(a) + y0 * math.cos(a)
        cv.glow(ell(x, y, 0.024), '#c0f0ff', 0.03, 1.0)
        orb(cv, x, y, 0.024, '#d8f6ff', spec=0.9, ol=0.2)
    cv.glow(ell(ax, ay, 0.075), '#ffffff', 0.045, 1.0)
    for x, y, c in ((-0.034, -0.020, '#ff8ad0'), (0.032, -0.030, '#f4f0ff'), (0.002, 0.036, '#ff8ad0'), (-0.036, 0.022, '#f4f0ff'), (0.040, 0.016, '#ff8ad0'), (0.0, -0.004, '#f4f0ff')):
        orb(cv, ax + x, ay + y, 0.036, c, amb=0.45, spec=0.7, ol=0.45)
    return fin(cv, 'steel', vig=0.2)


@reg
def fb7_lunar_crater_megafoundry():
    """five giant steps in a crater wall, a furnace mouth on each, sun on the rim, night on the floor"""
    cv = Canvas(7179)
    K.space(cv, '#05070f', nstars=70)
    cam = Cam((0.5, -3.0, 4.55), yaw=-2.5, pitch=-14.0, f=0.98, c=(0.5, 0.47))
    r = R3(cam, sun=(-0.62, -0.42, 0.62), amb=0.36, dif=0.95, gndc=(0.92, 0.95, 1.05), sunc=(1.02, 1.0, 0.96))
    R0, dR, dz = 3.1, 1.02, 0.98
    tint = lambda k: lerp3('#11131f', '#dcd8d0', np.array([(k / 4.4) ** 1.55]))[0]
    A = np.radians(np.linspace(-8, 188, 50))
    r.face([(9 * math.cos(a), 9 * math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, 24)[:-1]], '#0b0d16', (0, 0, 1), cast=False, spec=0)
    grain = tile(1.3, 262)
    for k in range(6):
        Ra, Rb, za, zb = R0 + dR * k, R0 + dR * (k + 1) + (6.0 if k == 5 else 0), dz * k, dz * (k + 1)
        if k == 5:
            zb = za + 0.60
        c1 = np.clip(tint(k), 0, 1) if k < 5 else C('#fffaf0')
        c2 = lighten(c1, 0.14) if k < 5 else C('#ffffff')
        rough = lambda c: (lambda p: c * (1 + 0.12 * samp(grain, (np.arctan2(p[:, 1], p[:, 0]) * 1.4)[None], (np.hypot(p[:, 0], p[:, 1]) * 0.35 + p[:, 2] * 0.5)[None])[0])[:, None])
        for i in range(len(A) - 1):
            a, b = A[i], A[i + 1]
            ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
            n_ = (-math.cos((a + b) / 2), -math.sin((a + b) / 2), 0.12)
            r.face([(Ra * ca, Ra * sa, za), (Ra * cb, Ra * sb, za), ((Ra + 0.12) * cb, (Ra + 0.12) * sb, zb), ((Ra + 0.12) * ca, (Ra + 0.12) * sa, zb)], rough(darken(c1, 0.10)), n_, spec=0.05, cast=False)
            r.face([((Ra + 0.12) * ca, (Ra + 0.12) * sa, zb), ((Ra + 0.12) * cb, (Ra + 0.12) * sb, zb), (Rb * cb, Rb * sb, zb), (Rb * ca, Rb * sa, zb)], rough(c2), (0, 0, 1), spec=0.05, cast=False)
    glows = []
    arch = lambda w, h: [(-w, 0.0), (w, 0.0), (w, h * 0.50)] + [(w * math.cos(a), h * 0.50 + h * 0.50 * math.sin(a)) for a in np.linspace(0, math.pi, 13)[1:-1]] + [(-w, h * 0.50)]
    for k, th in ((0, 106), (1, 73), (2, 108), (3, 77), (4, 103)):
        a = math.radians(th)
        Ra = R0 + dR * k
        s = 1.20 + 0.06 * k
        steel = lerp3('#5a6680', '#c4ccd8', np.array([k / 4.0]))[0]
        with r.at(Ra * math.cos(a), Ra * math.sin(a), dz * k, yaw=th - 90, k=s):
            O, I = arch(0.66, 0.92), arch(0.46, 0.74)
            for i in range(2, len(O) - 1):           # a heavy steel arch round the mouth
                j = i + 1
                r.face([(I[i][0], -0.30, I[i][1]), (O[i][0], -0.30, O[i][1]), (O[j][0], -0.30, O[j][1]), (I[j][0], -0.30, I[j][1])], steel, (0, -1, 0))
                mx, mz = (O[i][0] + O[j][0]) / 2, (O[i][1] + O[j][1]) / 2 - 0.46
                r.face([(O[i][0], -0.30, O[i][1]), (O[i][0], 0.3, O[i][1]), (O[j][0], 0.3, O[j][1]), (O[j][0], -0.30, O[j][1])], steel, (mx, 0, mz))
            for sx in (-1, 1):
                r.box(min(sx * 0.46, sx * 0.72), max(sx * 0.46, sx * 0.72), -0.36, 0.30, 0, 0.50, steel)
            r.face([(x, -0.20, z) for x, z in I], '#ffb040', (0, -1, 0), emit=1.0, cast=False)
            glows.append([r.w((x, -0.22, z)) for x, z in I])
            f = r.w((0, -0.95, 0.45))
            r.lamps.append(((f[0], f[1], f[2]), '#ff8a2a', 1.60, 0.62))
            r.face([(-0.30, -0.30, 0.012), (0.30, -0.30, 0.012), (0.34, -0.88, 0.012), (-0.34, -0.88, 0.012)], '#ff9a34', (0, 0, 1), emit=1.0, cast=False)
    r.draw(cv, ol=0.4, halo=0.45)
    for g in glows:
        P = cam.pts(g)
        m = poly(P)
        u, v = sum(p[0] for p in P) / len(P), max(p[1] for p in P)
        w = max(p[0] for p in P) - min(p[0] for p in P)
        cv.add('#ff7a20', blur(ell(u, v + 0.12 * w, 1.05 * w, 0.24 * w), 0.016) * 0.55)          # its light on the step
        hot(cv, m, '#ff5a08', '#fff0b4', '#ffb038', 0.034, 1.0)
    return fin(cv, 'steel', vig=0.35)


@reg
def fb7_lunar_casting_halls():
    """a wobbling ball of melt hangs between two field emitters above its mould"""
    cv = Canvas(7180)
    cv.fill(vgrad('#0c1c40', '#1a3a78', 0.0, 0.8))
    cam = Cam((0.0, -6.0, 1.9), yaw=0, pitch=-2.5, f=1.10, c=(0.5, 0.50))
    r = R3(cam, sun=(-0.40, -0.55, 0.75), amb=0.46, dif=0.62, sunc=(0.80, 0.92, 1.12), skyc=(0.75, 0.95, 1.3))
    r.box(-3.6, 3.6, -2.0, 9.0, -0.2, 0.0, lambda p: np.where((((np.floor(p[:, 0] / 0.9) + np.floor(p[:, 1] / 0.9)) % 2) > 0)[:, None], C('#355a9c'), C('#2c4e8a')), skip='lrbd', cast=False, spec=0.4)
    r.face([(-3.6, 9, 0), (3.6, 9, 0), (3.6, 9, 5), (-3.6, 9, 5)], '#17346f', (0, -1, 0), cast=False)
    for sx in (-1, 1):
        r.face([(sx * 3.6, -2, 0), (sx * 3.6, 9, 0), (sx * 3.6, 9, 5), (sx * 3.6, -2, 5)], '#234588', (-sx, 0, 0), cast=False)
        for y in (0.4, 3.0, 5.6, 8.2):
            r.beam((sx * 3.45, y, 0), (sx * 2.7, y, 4.3), 0.30, '#4a72b8')
    for y in (0.4, 3.0, 5.6, 8.2):
        r.beam((-2.75, y, 4.25), (2.75, y, 4.25), 0.30, '#4a72b8')
    zc = 2.42                                        # the emitters: two dishes that look at each other
    for sx in (-1, 1):
        x = sx * 1.92
        r.cyl((x + sx * 0.62, 0, zc), (x + sx * 0.05, 0, zc), 0.42, 1.00, '#c6cfda', n=44, spec=0.6)
        r.hoop((x, 0, zc), (1, 0, 0), 1.08, 0.90, 0.22, '#f2f5f8', n=44, spec=0.6)
        r.cyl((x + sx * 0.32, 0, zc), (x, 0, zc), 0.30, 0.92, '#1c3f94', n=44, caps='', inside='#2450b8', spec=0.6)
        r.ball((x + sx * 0.05, 0, zc), 0.24, '#d8f8ff', emit=1.0, cast=False)
        r.hoop((x + sx * 0.02, 0, zc), (1, 0, 0), 0.66, 0.56, 0.06, '#7fe4ff', n=40, emit=1.0, cast=False)
        r.beam((x + sx * 0.34, 0, 0), (x + sx * 0.34, 0, zc - 0.5), 0.42, '#7f8b9c')
        r.box(x + sx * 0.34 - 0.5, x + sx * 0.34 + 0.5, -0.5, 0.5, 0, 0.18, '#5f6a7c')
    r.box(-0.98, 0.98, -0.95, 0.75, 0.0, 0.60, '#8b93a0')                       # the mould: a block with a gear-shaped hollow
    r.box(-1.10, 1.10, -1.07, 0.87, 0.0, 0.16, '#5f6a7c')
    r.lamps.append(((0, -0.6, zc - 0.3), '#ffae3c', 1.6, 1.25))
    r.draw(cv, ground=0.0, gsh=0.45)
    G = []
    for i in range(72):
        a = 2 * math.pi * i / 72
        q = 0.62 if (i // 3) % 2 == 0 else 0.49
        G.append((q * 1.10 * math.cos(a), -0.10 + q * 0.92 * math.sin(a), 0.605))
    cav = poly(cam.pts(G))
    cv.over('#2a1c1a', cav)
    cv.over('#a8481a', cav * np.clip((YN - cam(0, -0.1, 0.6)[1]) / 0.03 + 0.4, 0, 1))
    c = cam(0, 0, zc)
    k = cam.size(0, 0, zc)
    for sx in (-1, 1):
        u_, v_ = cam(sx * 1.92, 0, zc)
        cv.glow(ell(u_, v_, 0.030, 0.10), '#38b8ff', 0.035, 0.8)
    for q in (-0.70, -0.36, 0.36, 0.70):             # field lines that hold it
        e = [(c[0] - 1.80 * k, c[1] + q * k * 0.8), (c[0] - 0.9 * k, c[1] + q * k * 1.45), (c[0], c[1] + q * k * 1.70), (c[0] + 0.9 * k, c[1] + q * k * 1.45), (c[0] + 1.80 * k, c[1] + q * k * 0.8)]
        fl = KP.tube(e, [0.010] * 5)
        cv.glow(fl, '#4fc4ff', 0.014, 0.9)
        cv.over('#c8f2ff', fl * 0.8)
    # the melt: a ball that wobbles like a soap bubble; a mirror of liquid gold that glows by itself
    dx, dy = (XN - c[0]) / (1.0 * k), (YN - c[1]) / (1.0 * k)
    an, d = np.arctan2(dy, dx), np.hypot(dx, dy)
    shape_ = 0.98 + 0.085 * np.cos(2 * an - 0.5) + 0.072 * np.cos(3 * an + 0.9) + 0.030 * np.cos(5 * an + 0.4)
    q = d / shape_
    m = np.clip((1 - q) * k * U / 1.4 + 0.5, 0, 1).astype(np.float32)
    h = np.sqrt(np.clip(1 - q * q, 0.0004, 1)) + 0.050 * np.sin(dx * 3.0 + dy * 5.2 + 0.8) * np.clip(1.1 - q, 0, 1) + 0.040 * np.sin(dx * 5.6 - dy * 2.6 + 2.0) * np.clip(1.1 - q, 0, 1)
    gy, gx = np.gradient(blur(h.astype(np.float32), 0.004) * k * U)
    nz = 1 / np.sqrt(gx * gx + gy * gy + 1)
    ny, nx = gy * nz, gx * nz                        # +: the surface looks up / to the left
    t = 0.86 * ny + 0.42 * nx
    col = stops(t, [(-1.0, '#a83a04'), (-0.74, '#ff9a1c'), (-0.52, '#ffc850'), (-0.30, '#ffa21c'), (-0.08, '#f4800c'), (0.08, '#ff9414'), (0.28, '#ffbc34'), (0.46, '#ffeaa4'), (0.62, '#ffffff'), (0.80, '#ffd654'), (1.0, '#ee8410')])
    cv.glow(m, '#ff9a24', 0.080, 1.1)
    cv.glow(m, '#ffb84a', 0.030, 0.8)
    cv.over(np.clip(col * (0.86 + 0.20 * nz[..., None]), 0, 1).astype(np.float32), m)
    cv.add('#6fd0ff', (np.clip((q - 0.82) * 6, 0, 1) * np.clip(np.abs(dx) - 0.45, 0, 1) * 1.3 * m).astype(np.float32))
    cv.over('#ffffff', blur(rot(ell(c[0] - 0.44 * k, c[1] - 0.46 * k, 0.26 * k, 0.115 * k), 38, c[0] - 0.44 * k, c[1] - 0.46 * k), 0.003) * 0.95)
    for x, y, w in ((1.02, -0.92, 0.120), (-0.98, 0.98, 0.080)):               # and two float beside it
        b_ = ell(c[0] + x * k, c[1] + y * k, w * k)
        cv.glow(b_, '#ffa030', 0.018, 1.0)
        cv.over(rgrad(c[0] + (x - 0.3 * w) * k, c[1] + (y - 0.4 * w) * k, 1.4 * w * k, '#fff6c8', '#ff8c10', 1.0), b_)
    for x, y, w in ((0.08, 1.30, 0.100), (-0.10, 1.58, 0.060)):                # two drops go down
        dr = drop_m(c[0] + x * k, c[1] + y * k, w * k)
        cv.glow(dr, '#ffa030', 0.016, 1.0)
        cv.over('#fff0b4', dr)
    return fin(cv, 'steel')

# --------------------------------------------------------------------------------------------------------------- 2 Mars


def sprout(cv, x, y, s, leaf='#5fc23a', k=2, lean=0.0, stem='#8fd05a'):
    """a young plant with two or four leaves, s = its height"""
    q = lambda u, v: (x + (u + lean * v) * s, y - v * s)
    cv.shape(KP.tube([q(0, -0.05), q(0.03, 0.30), q(0.0, 0.62)], [0.10 * s, 0.085 * s, 0.07 * s]), stem, bevel=0.02 * s, gloss=0.2, shadow=0.2, outline=0.4, ow=0.006)
    L = [(-1, 0.60, 0.62, 0.95), (1, 0.62, 0.66, 1.00)] + ([(-1, 0.34, 0.40, 0.45), (1, 0.30, 0.42, 0.42)] if k > 2 else [])
    for d, y0, w, y1 in L:
        m = KP.curve_m([q(0, y0), q(d * 0.20 * w, y0 + 0.24 * w), q(d * 0.62 * w, y1 + 0.06 * w), q(d * 1.02 * w, y1 - 0.02), q(d * 0.72 * w, y0 + 0.10 * w), q(d * 0.30 * w, y0 - 0.02 * w)])
        cv.shape(m, vgrad(lighten(leaf, 0.30), darken(leaf, 0.18), y - (y1 + 0.1) * s, y - y0 * s), bevel=0.06 * s, gloss=0.45, shadow=0.2, outline=0.5, ow=0.007)
        cv.over(lighten(leaf, 0.62), line([q(d * 0.10 * w, y0 + 0.08 * w), q(d * 0.80 * w, (y0 + y1) / 2 + 0.12 * w)], 0.035 * s) * 0.55)


def lettuce(cv, x, y, s, leaf='#4fae34', seed=0, glow_='#ff6ae0'):
    """a head of lettuce that stands on the line y; s = its height"""
    rng = np.random.default_rng(900 + seed)
    rows = ((0.0, 5, 84, 0.84, 0.66, darken(leaf, 0.40)), (0.02, 4, 60, 0.92, 0.70, darken(leaf, 0.12)), (0.02, 3, 40, 0.86, 0.72, lighten(leaf, 0.16)), (0.0, 2, 17, 0.70, 0.70, lighten(sat(leaf, 1.1), 0.42)))
    for z, n, spread, L, w, c in rows:
        for i, a in enumerate(np.linspace(-spread, spread, n) if n > 1 else [0.0]):
            a = math.radians(a + rng.uniform(-6, 6))
            l = L * s * rng.uniform(0.94, 1.06)
            ux, uy = math.sin(a), -math.cos(a)
            vx, vy = -uy, ux
            B = (x + 0.05 * s * math.sin(a), y - z * s)
            P = []
            for j, t in enumerate(np.linspace(-1, 1, 15)):                       # a frilled edge
                b = t * 1.15
                q = (0.70 + 0.30 * math.cos(b * 1.25)) * (1.0 + (0.055 if j % 2 else -0.055))
                k = math.sin(b * 1.25) * w * s * 0.62 * (1.0 + (0.05 if j % 2 else -0.05))
                P.append((B[0] + ux * l * q + vx * k, B[1] + uy * l * q + vy * k))
            for f, d in ((0.25, 0.22), (0.0, 0.08), (0.0, -0.08), (0.25, -0.22)):
                P.append((B[0] + ux * l * f + vx * w * s * d, B[1] + uy * l * f + vy * w * s * d))
            cv.shape(KP.curve_m(P, 4), c, bevel=0.06 * s, gloss=0.30, shadow=0.32, outline=0.60, ow=0.007)
            cv.over(lighten(c, 0.60), KP.tube([B, (B[0] + ux * l * 0.78, B[1] + uy * l * 0.78)], [0.070 * s, 0.018 * s]) * 0.65)
    m = ell(x, y - 0.55 * s, 0.80 * s, 0.62 * s)
    cv.add(glow_, m * np.clip((y - 0.62 * s - YN) / (0.4 * s), 0, 1) * 0.22)


def geod(freq=2):
    """points and edges of a ball of triangles (icosahedron, each side cut into freq pieces), a point at the top"""
    a = math.atan(0.5)
    V = [(0, 0, 1.0)] + [(math.cos(a) * math.cos(math.radians(72 * i)), math.cos(a) * math.sin(math.radians(72 * i)), math.sin(a)) for i in range(5)]
    V += [(math.cos(a) * math.cos(math.radians(72 * i + 36)), math.cos(a) * math.sin(math.radians(72 * i + 36)), -math.sin(a)) for i in range(5)] + [(0, 0, -1.0)]
    F = [(0, 1 + i, 1 + (i + 1) % 5) for i in range(5)] + [(1 + i, 6 + i, 1 + (i + 1) % 5) for i in range(5)] + [(6 + i, 6 + (i + 1) % 5, 1 + (i + 1) % 5) for i in range(5)] + [(11, 6 + (i + 1) % 5, 6 + i) for i in range(5)]
    P, E = [], set()

    def idx(p):
        p = _n(p)
        for i, q in enumerate(P):
            if np.linalg.norm(p - q) < 1e-4:
                return i
        P.append(p)
        return len(P) - 1
    for f in F:
        A, B, C_ = (np.array(V[i]) for i in f)
        g = {(i, j): idx(A + (B - A) * i / freq + (C_ - A) * j / freq) for i in range(freq + 1) for j in range(freq + 1 - i)}
        for (i, j), n in g.items():
            for o in ((i + 1, j), (i, j + 1), (i - 1, j + 1)):
                if o in g:
                    E.add((min(n, g[o]), max(n, g[o])))
    return P, sorted(E)


@reg
def fb4_chryse_aquifer_bore():
    """the plain is cut open: from the derrick a drill string reaches down to a blue pocket of brine"""
    cv = Canvas(7181)
    K.sky(cv, 'mars', horizon=0.36, clouds=0.30, sun=(0.800, 0.140, 0.030, '#ffe9c0'))
    cam = Cam((0.0, -9.0, 0.95), yaw=0, pitch=0, f=1.30, c=(0.45, 0.345))
    K.mountains(cv, 0.352, '#a85a34', 3, 0.085, snow=False)
    ground(cv, cam, '#c8703a', '#b45a2c', rough=0.18, seed=31, scale=0.5, far='#d89058')
    # --- the cut through the ground
    t1, t2 = tile(1.7, 410), tile(1.1, 411)
    prof = lambda y0, a, k, o: y0 + a * samp(t1, XN[:1] * k + o, np.full_like(XN[:1], o * 1.7))[0]
    e = prof(0.482, 0.006, 0.9, 0.1)
    below = lambda y: np.clip((YN - y[None]) * U / 1.3 + 0.5, 0, 1).astype(np.float32)
    grain = 1 + 0.10 * samp(t2, XN * 0.9, YN * 1.6)[..., None] + 0.07 * samp(t1, XN * 0.6 + 0.4, YN * 3.0)[..., None]
    L = [(e, '#a8482a'), (prof(0.560, 0.012, 0.7, 0.3), '#8a4c40'), (prof(0.690, 0.014, 0.8, 0.5), '#6b2c20'), (prof(0.760, 0.012, 0.7, 0.7), '#43211f')]
    for i, (y, c) in enumerate(L):
        m = below(y)
        cv.over(np.clip(C(c) * grain, 0, 1).astype(np.float32), m)
        cv.mul(m * np.clip(1 - (YN - y[None]) / 0.030, 0, 1), 0.42)                 # each layer lies in the shadow of the one above
        cv.over(lighten(c, 0.30), m * np.clip(1 - np.abs(YN - y[None] - 0.004) / 0.006, 0, 1) * (0.9 if i == 0 else 0.45))
    rng = np.random.default_rng(81)
    ice = Z()
    for i in range(34):                              # lenses of ice in the permafrost
        x, y = rng.uniform(-0.05, 1.05), rng.uniform(0.582, 0.672)
        ice = np.maximum(ice, rot(ell(x, y, rng.uniform(0.012, 0.034), rng.uniform(0.0055, 0.010)), rng.uniform(-16, 16), x, y))
    cv.shape(ice, '#cfe6f2', bevel=0.006, gloss=0.6, shadow=0.3, outline=0.35, ow=0.005)
    for x, y, w in ((0.13, 0.730, 0.030), (0.72, 0.722, 0.036), (0.90, 0.738, 0.026), (0.27, 0.518, 0.018), (0.64, 0.525, 0.022), (0.86, 0.520, 0.016)):
        cv.shape(KP.curve_m([(x - w, y + 0.2 * w), (x - 0.5 * w, y - 0.6 * w), (x + 0.4 * w, y - 0.7 * w), (x + w, y), (x + 0.5 * w, y + 0.6 * w), (x - 0.5 * w, y + 0.6 * w)]), '#9a5238' if y < 0.6 else '#85422f', bevel=0.012, gloss=0.1, shadow=0.35)
    # --- the brine
    bx, by = 0.50, 0.868
    pk = KP.curve_m([(bx - 0.385, by - 0.010), (bx - 0.30, by - 0.062), (bx - 0.14, by - 0.085), (bx + 0.03, by - 0.076), (bx + 0.19, by - 0.090), (bx + 0.33, by - 0.050), (bx + 0.395, by + 0.004),
                     (bx + 0.29, by + 0.062), (bx + 0.10, by + 0.078), (bx - 0.10, by + 0.070), (bx - 0.29, by + 0.056)])
    cv.glow(pk, '#1fa0ff', 0.055, 1.1)
    cv.mul(np.clip(blur(pk, 0.010) - pk, 0, 1), 0.6)
    surf_ = by - 0.022
    cv.over(vgrad('#0b2c50', '#123f74', by - 0.09, surf_), pk)                 # the hollow above the water
    wat = pk * np.clip((YN - surf_ - 0.0035 * np.sin(XN * 60)) * U / 1.3 + 0.5, 0, 1)
    cv.over(vgrad('#8af4ff', '#0f52c8', surf_, by + 0.075), wat)
    cv.add('#7fe8ff', wat * np.clip(samp(t2, XN * 0.8, YN * 3.2) - 0.35, 0, 1) * 0.55)
    cv.over('#f2ffff', pk * np.clip(1 - np.abs(YN - surf_ - 0.0035 * np.sin(XN * 60) - 0.004) / 0.0055, 0, 1) * 0.95)
    # --- the bore: a cased hole, brine rises beside the pipe
    x0 = 0.45
    y1 = by + 0.012
    hole = rect(x0 - 0.034, 0.470, x0 + 0.034, by - 0.060)
    cv.over('#1c0f10', hole)
    for d in (-0.0255, 0.0255):
        st = rect(x0 + d - 0.0065, 0.470, x0 + d + 0.0065, by - 0.040)
        cv.glow(st, '#2ab4ff', 0.016, 1.0)
        cv.over('#7fe6ff', st)
    for d in (-0.040, 0.040):
        cv.shape(rect(x0 + d - 0.008, 0.468, x0 + d + 0.008, 0.755), '#b8c2cc', bevel=0.006, gloss=0.6, shadow=0.2, outline=0.4)
    cv.shape(rect(x0 - 0.0165, 0.30, x0 + 0.0165, y1 - 0.045), hgrad('#ffffff', '#7a8794', x0 - 0.017, x0 + 0.017), bevel=0.010, gloss=0.8, shadow=0.2, outline=0.5)
    for y in np.arange(0.525, by - 0.09, 0.074):
        cv.shape(rrect(x0 - 0.023, y - 0.012, x0 + 0.023, y + 0.012, 0.006), '#f0a02c', bevel=0.008, gloss=0.6, shadow=0.2, outline=0.5)
    cv.shape(poly([(x0 - 0.036, y1 - 0.052), (x0 + 0.036, y1 - 0.052), (x0 + 0.044, y1 - 0.022), (x0 + 0.020, y1 + 0.006), (x0, y1 - 0.008), (x0 - 0.020, y1 + 0.006), (x0 - 0.044, y1 - 0.022)]), '#ffc24a', bevel=0.012, gloss=0.8, shadow=0.25)
    for q in (0.075, 0.115):                         # the blows of the hammer run through the water
        cv.over('#e8ffff', arc(x0, y1 - 0.004, q, q * 0.52, 20, 160, 0.0085) * pk * 0.85)
    # --- the derrick and its huts
    r = R3(cam, amb=0.42, skyc=(0.95, 0.95, 1.05), gndc=(1.10, 0.84, 0.66))
    with r.at(0, 0, 0, yaw=24):
        lattice(r, 2.25, 0.60, 0.16, [0, 0.34, 0.63, 0.86, 1.0], 0.115, '#f4f6f8', '#c9d2da', p=0.92, w2=0.055)
        r.box(-0.30, 0.30, -0.30, 0.30, 2.22, 2.36, '#e2452c')
        r.box(-0.78, 0.78, -0.78, 0.78, 0.0, 0.16, '#7d8894')
    r.box(1.25, 2.45, -0.5, 0.5, 0.0, 0.62, '#f2f0ea')
    r.box(1.18, 2.52, -0.57, 0.57, 0.62, 0.74, '#e2452c')
    r.cyl((-2.55, 0.0, 0.40), (-1.20, 0.0, 0.40), 0.36, None, '#e8edf1', n=26, spec=0.5)
    for x in (-2.2, -1.55):
        r.cyl((x - 0.07, 0, 0.40), (x + 0.07, 0, 0.40), 0.375, None, '#4a9ade', n=26, caps='')
        r.box(x - 0.08, x + 0.08, -0.3, 0.3, 0.0, 0.2, '#59626d')
    r.pipe([(-1.22, -0.1, 0.40), (-0.95, -0.1, 0.40), (-0.95, -0.1, 0.16), (-0.6, -0.1, 0.16)], 0.06, '#4a9ade', n=10)
    r.draw(cv, ground=0.0, gsh=0.5, m=1 - below(e + 0.004))
    w = union(rect(*cam(1.42, -0.5, 0.45), *cam(1.70, -0.5, 0.20)), rect(*cam(1.98, -0.5, 0.45), *cam(2.26, -0.5, 0.20)))
    cv.over('#ffd870', w)
    return fin(cv, 'copper')


@reg
def fb4_martian_aeroponic_terrace():
    """three shelves of lettuce, white roots in the bare air below, a red dune in the window at the end"""
    cv = Canvas(7182)
    cv.fill(vgrad('#3a1650', '#1e0a30', 0.0, 1.0))
    vx, vy = 1.42, 0.480                             # everything runs towards this point
    k_ = lambda x: (vx - x) / (vx - 0.10)            # scale at the place x of the picture
    pt = lambda x, y: (x, vy + (y - vy) * k_(x))     # y: height at the left end
    x0, x1 = -0.05, 0.660
    back = poly([pt(x0, -0.10), pt(x1, -0.10), pt(x1, 1.10), pt(x0, 1.10)])
    yl = vy + (YN - vy) / np.maximum((vx - XN) / (vx - 0.10), 0.05)
    Ys = (0.235, 0.545, 0.855)
    band_ = np.zeros_like(XN)
    for y in Ys:
        band_ = np.maximum(band_, np.exp(-((yl - (y - 0.175)) / 0.062) ** 2))
    cv.over(lerp3('#7a2094', '#ff7ae6', np.clip(band_, 0, 1)), back)
    # the end wall with the window
    cv.over(vgrad('#5a2a74', '#38184e', 0.1, 0.9), poly([(x1, -0.1), (1.2, -0.1), (1.2, 1.1), (x1, 1.1)]))
    cv.over(vgrad('#6a3488', '#2c1240', 0.80, 1.0), poly([(x1, 0.815), (1.3, 0.815), (1.3, 1.1), (x1 - 0.10, 1.1)]))
    wx0, wy0, wx1, wy1 = 0.715, 0.175, 0.985, 0.650
    cv.shape(rrect(wx0 - 0.022, wy0 - 0.022, wx1 + 0.05, wy1 + 0.022, 0.020), '#f2e2f4', bevel=0.014, gloss=0.5, shadow=0.35)
    win = rrect(wx0, wy0, wx1 + 0.04, wy1, 0.010)
    cv.over(vgrad('#d88a4c', '#ffe2ac', wy0, wy0 + 0.30), win)
    cv.over('#fff8e0', ell(0.905, 0.265, 0.024) * win)
    cv.over('#c8602e', KP.curve_m([(0.60, 0.50), (0.74, 0.455), (0.85, 0.478), (1.1, 0.44), (1.1, 0.8), (0.6, 0.8)]) * win)
    cv.over(vgrad('#f0682e', '#b03c18', 0.40, 0.66), poly([(0.60, 0.70), (0.68, 0.585), (0.765, 0.480), (0.815, 0.400), (0.832, 0.480), (0.800, 0.560), (0.845, 0.70)]) * win)
    cv.over('#7e2410', poly([(0.815, 0.400), (0.875, 0.480), (0.950, 0.560), (1.10, 0.620), (1.10, 0.70), (0.845, 0.70), (0.800, 0.560), (0.832, 0.480)]) * win)
    cv.glow(win, '#ffa860', 0.030, 0.35)
    # posts
    for x in (0.045, x1):
        a, b = pt(x, -0.1), pt(x, 1.1)
        cv.shape(rect(x - 0.012, a[1], x + 0.012, b[1]), '#e6d4ec', bevel=0.008, gloss=0.5, shadow=0.3)
    rng = np.random.default_rng(82)
    n = 0
    for y in Ys:
        a, b = pt(x0, y), pt(x1, y)
        th0, th1 = 0.030 * k_(x0), 0.030 * k_(x1)
        L0, L1 = pt(x0, y - 0.190), pt(x1, y - 0.190)                            # the lamp above
        lamp = poly([(L0[0], L0[1] - 0.010), (L1[0], L1[1] - 0.006), (L1[0], L1[1] + 0.006), (L0[0], L0[1] + 0.010)])
        cv.glow(lamp, '#ff50d8', 0.030, 1.0)
        cv.over('#fff0fc', lamp)
        xs = [0.115, 0.312, 0.475, 0.605]
        for x in xs:                                 # the roots hang free
            u, v = pt(x, y)
            s = k_(x)
            for i in range(5):
                w0 = u + (i - 2) * 0.030 * s
                l = rng.uniform(0.080, 0.112) * s
                o = [rng.uniform(-0.012, 0.012) * s for _ in range(3)]
                P = [(w0, v + 0.01 * s), (w0 + o[0], v + 0.02 * s + l * 0.35), (w0 + o[1], v + 0.02 * s + l * 0.70), (w0 + o[2] * 1.4, v + 0.02 * s + l)]
                m = KP.tube(P, [0.019 * s, 0.016 * s, 0.012 * s, 0.006 * s])
                cv.mul(np.clip(blur(shift(m, 0.006, 0.004), 0.004) * 1.4, 0, 1), 0.50)
                cv.over(vgrad('#ffffff', '#ffd8f4', v, v + 0.12 * s), m)
        shelf = poly([(a[0], a[1] - th0 * 0.5), (b[0], b[1] - th1 * 0.5), (b[0], b[1] + th1 * 0.5), (a[0], a[1] + th0 * 0.5)])
        for x in xs[::-1]:
            u, v = pt(x, y)
            s = k_(x)
            n += 1
            lettuce(cv, u, v + 0.006 * s, 0.150 * s, ('#4fb22e', '#66bf34', '#3fa038')[n % 3], seed=n)
        cv.shape(shelf, '#fbf4fc', bevel=0.010, gloss=0.5, shadow=0.45, outline=0.6)
    return fin(cv, 'copper', vig=0.2)


@reg
def fb4_perchlorate_remediation_works():
    """a wide gantry crawls away over the long rows: rust-red before it, black earth behind it, and there it is already green"""
    cv = Canvas(7183)
    K.sky(cv, 'mars', horizon=0.165, clouds=0.25, sun=(0.165, 0.092, 0.024, '#ffe6b8'))
    cam = Cam((0.35, -7.6, 4.3), yaw=-1.5, pitch=-16.0, f=1.22, c=(0.50, 0.50))
    K.hills(cv, 0.146, '#a8583a', 0.026, 4)
    y0 = 2.5
    gx, gy, t, gm = ground(cv, cam, '#b04e22', '#93401e', rough=0.16, seed=41, scale=0.5, far='#e09468', fard=(14, 60))
    cv.over('#26140c', np.clip((y0 - gy) / 0.25 + 0.5, 0, 1) * gm * 0.92)
    r = R3(cam, sun=(-0.52, -0.58, 0.64), amb=0.42, dif=1.00)
    t0 = tile(1.4, 420)

    def row(x0, ya, yb, w, h, c, n):
        """a long heap that runs away from us"""
        def soil(p):
            g = 1 + 0.20 * samp(t0, (p[:, 0] * 0.45 + p[:, 2] * 0.3)[None], (p[:, 1] * 0.33)[None])[0][:, None]
            return np.broadcast_to(C(c), (len(p), 3)) * g
        ys, vs = np.geomspace(ya + 6.5, yb + 6.5, n) - 6.5, np.linspace(0, math.pi, 8)
        b = {float(y): 1 + 0.09 * math.sin(y * 2.6 + x0) + 0.07 * math.sin(y * 5.9 + 2 * x0) for y in ys}
        r.surf(lambda y, a: (x0 - w * math.cos(a), y, h * math.sin(a) ** 0.9 * b[float(y)]), ys, vs, pcol=soil, two=True, spec=0.03)
    for x in (-8.8, -6.6, -4.4, -2.2, 0.0, 2.2, 4.4, 6.6, 8.8):
        row(x, y0 + 0.75, 46.0, 0.90, 0.86, '#e0682e', 34)                      # before the machine: red
    for x in (-4.4, -2.2, 0.0, 2.2, 4.4):
        row(x, -4.6, y0 - 0.35, 0.86, 0.50, '#4e2e1e', 24)                      # behind it: black
    # the gantry
    wh, ye, dk = '#f4f2ea', '#f2a81e', '#3a4048'
    for sx in (-1, 1):
        x = sx * 3.30
        r.box(x - 0.36, x + 0.36, y0 - 1.05, y0 + 1.05, 0.08, 0.86, dk, spec=0.1)
        for y in (-1.05, 1.05):
            r.cyl((x - 0.36, y0 + y, 0.47), (x + 0.36, y0 + y, 0.47), 0.39, None, dk, n=22, cap='#5c6570', spec=0.1)
        for k in range(5):                           # treads
            a = math.radians(200 + 32 * k)
            r.beam((x - 0.38, y0 - 1.05 + 0.40 * math.cos(a), 0.47 + 0.40 * math.sin(a)), (x + 0.38, y0 - 1.05 + 0.40 * math.cos(a), 0.47 + 0.40 * math.sin(a)), 0.09, '#69737f')
        r.box(x - 0.24, x + 0.24, y0 - 0.50, y0 + 0.50, 0.80, 1.90, ye)
    r.box(-3.70, 3.70, y0 - 0.55, y0 + 0.55, 1.90, 2.46, wh)
    r.box(-3.76, 3.76, y0 - 0.61, y0 + 0.61, 1.78, 1.94, ye)
    r.box(-3.10, 0.95, y0 - 0.46, y0 + 0.46, 2.46, 2.58, '#2c56b0', spec=0.8)                 # sun cells
    r.box(1.55, 2.95, y0 - 0.74, y0 + 0.45, 2.46, 3.44, ye)                                  # the cab
    r.box(1.46, 3.04, y0 - 0.84, y0 + 0.54, 3.44, 3.58, wh)
    r.face([(1.68, y0 - 0.745, 2.62), (2.82, y0 - 0.745, 2.62), (2.82, y0 - 0.745, 3.32), (1.68, y0 - 0.745, 3.32)], '#8fe0f8', (0, -1, 0), emit=0.50, cast=False, spec=0.9)
    zc = 1.02                                        # the drum with its red paddles
    r.cyl((-3.0, y0, zc), (3.0, y0, zc), 0.40, None, '#c4ccd4', n=24, spec=0.6)
    for i in range(31):
        x = -2.85 + 0.19 * i
        with r.at(x, y0, zc, pitch=i * 47.0):
            r.box(-0.095, 0.095, -0.13, 0.13, 0.36, 0.84, '#f04a2c')
    r.draw(cv, ground=0.0, gsh=0.60)
    for sx in (-1, 1):                               # two rear lamps
        u, v = cam(sx * 3.45, y0 - 0.62, 2.20)
        cv.glow(ell(u, v, 0.011), '#ff5a30', 0.020, 0.9)
        cv.over('#ffc8a0', ell(u, v, 0.011))
    # earth flies out behind the drum
    rng = np.random.default_rng(83)
    for i in range(46):
        x, z = rng.uniform(-2.9, 2.9), rng.uniform(0.35, 1.45)
        u, v = cam(x, y0 - 0.75, z)
        w = rng.uniform(0.005, 0.011)
        cv.shape(ell(u, v, w, w * 0.85), '#e0682e' if z > 1.0 else '#5a3422', bevel=0.005, gloss=0.1, shadow=0.2, outline=0.45, ow=0.004)
    # what grows in the rows that are done
    for y in (1.15, 0.20, -0.85, -1.85):
        for x in (-2.2, 0.0, 2.2, -4.4, 4.4):
            q = x + rng.uniform(-0.08, 0.08)
            u, v = cam(q, y, 0.48)
            if -0.06 < u < 1.06:
                s = cam.size(q, y, 0.48)
                sprout(cv, u, v + 0.006, 0.60 * s, ('#5cbf38', '#74d046')[int(x * 5 + y * 3) % 2], lean=rng.uniform(-0.12, 0.12))
    return fin(cv, 'copper')


@reg
def fb4_martian_tensegrity_domes():
    """two glass domes under a net of cables; the golden struts in it never touch each other; a blue sunrise"""
    cv = Canvas(7184)
    hz = 0.440
    cv.fill(vgrad('#5a3c40', '#eab07c', 0.0, hz))
    sx, sy = 0.150, 0.360
    d = np.hypot(XN - sx, (YN - sy) * 1.05)
    cv.over('#5f9fd8', np.clip(1.25 * np.exp(-d / 0.17), 0, 1) * 0.92)
    cv.over('#d8efff', np.clip(np.exp(-(d / 0.080) ** 2), 0, 1) * 0.95)
    n = noise(cv.rng, 4, 4)
    cv.over('#9cc4e4', np.clip((n - 0.50) * 3, 0, 1) * np.exp(-((YN - 0.28) / 0.12) ** 2) * np.exp(-d / 0.30) * 0.7)
    cv.over('#ffffff', ell(sx, sy, 0.036, soft=1.2))
    K.hills(cv, hz - 0.014, '#7a4434', 0.030, 4)
    cam = Cam((0.0, -9.5, 2.75), yaw=0, pitch=0, f=1.28, c=(0.5, hz))
    gx, gy, t, gm = ground(cv, cam, '#94492f', '#5a2a20', rough=0.20, seed=51, scale=0.45, far='#b06e50')
    cv.add('#7ab8e8', (np.exp(-((XN - sx) / 0.13) ** 2) * np.clip((YN - hz) / 0.02, 0, 1) * np.exp(-(np.maximum(YN - hz, 0)) / 0.14)).astype(np.float32) * 0.45)
    P, E = geod(3)
    rng = np.random.default_rng(84)
    sun = (-0.72, 0.10, 0.52)
    cut = -0.42                                      # five eighths of a ball: it wants to fly
    for X0_, Y0_, R, tw in ((-2.25, 4.4, 2.35, 10), (0.60, 0.0, 2.52, 4)):
        c_, s_ = math.cos(math.radians(tw)), math.sin(math.radians(tw))
        Q = [np.array([p[0] * c_ - p[1] * s_, p[0] * s_ + p[1] * c_, p[2]]) for p in P]
        zc = -cut * R
        C0 = np.array([X0_, Y0_, zc])
        V3 = [C0 + q * R for q in Q]
        eye = cam.e
        ed = [(a, b) for a, b in E if Q[a][2] > cut - 0.04 and Q[b][2] > cut - 0.04]
        fr = lambda a, b: ((Q[a] + Q[b]) / 2) @ _n(eye - (V3[a] + V3[b]) / 2) > 0.02
        used, strut = set(), set()                   # the struts: no two of them share a point
        for i in rng.permutation(len(ed)):
            a, b = ed[i]
            if a not in used and b not in used and max(Q[a][2], Q[b][2]) > cut + 0.15:
                used |= {a, b}
                strut.add((a, b))
        u0, v0 = cam(X0_, Y0_, 0)
        uc, vc = cam(*C0)
        s = cam.size(*C0)
        rb_ = R * math.sqrt(1 - cut * cut)           # radius of the foot
        foot = ell(u0, v0, rb_ * s, rb_ * s * cam.e[2] / 9.5 * 1.1)
        dome = union(ell(uc, vc, R * s) * band(-0.1, v0), foot)
        cv.mul(blur(ell(u0 + 0.06, v0 + 0.014, rb_ * s * 1.20, R * s * 0.36), 0.012), 0.5)
        cv.glow(dome, '#ffb860', 0.06, 0.55)
        cv.over(vgrad('#2f7ca4', '#ffe0a0', vc - R * s, v0 - 0.02), dome * 0.96)                    # light inside
        rb = R3(cam, sun=sun, amb=0.62)
        for a, b in ed:
            if not fr(a, b):
                rb.beam(V3[a], V3[b], 0.045, '#fff4dc', cast=False)
        rb.draw(cv, ol=0.15, halo=0.0, m=np.full((H, W), 0.55, np.float32))
        k = R / 2.34
        ri = R3(cam, sun=sun, amb=0.70, dif=0.5)
        ri.cyl((X0_, Y0_, -0.02), (X0_, Y0_, 0.05), rb_ * 0.98, None, '#6aa840', n=40, cap='#7cbc48')
        for (x, y, w, h, c) in ((-0.98, 0.5, 0.66, 0.95, '#fbf0d8'), (0.02, 0.9, 0.72, 1.75, '#fff6e2'), (0.98, 0.4, 0.70, 1.25, '#f6e4c0')):
            x, y, w, h = X0_ + x * k, Y0_ + y, w * k, h * k
            ri.box(x - w / 2, x + w / 2, y - w / 2, y + w / 2, 0.05, h, c)
            ri.box(x - w / 2 - 0.05, x + w / 2 + 0.05, y - w / 2 - 0.05, y + w / 2 + 0.05, h, h + 0.10, '#d2582e')
            for j in range(2):
                for q in range(int(h / 0.42)):
                    x1, z1 = x - w * 0.34 + j * w * 0.40, 0.16 + q * 0.40
                    ri.face([(x1, y - w / 2 - 0.01, z1), (x1 + w * 0.28, y - w / 2 - 0.01, z1), (x1 + w * 0.28, y - w / 2 - 0.01, z1 + 0.25), (x1, y - w / 2 - 0.01, z1 + 0.25)], '#ff8c1e', (0, -1, 0), emit=1, cast=False)
        ri.draw(cv, ol=0.4, halo=0.4)
        for x, y, h in ((-0.46, -0.9, 0.95), (0.56, -1.0, 1.10), (1.40, -0.4, 0.80), (-1.42, -0.3, 0.80)):
            u, v = cam(X0_ + x * k, Y0_ + y, 0.05)
            K.tree(cv, u, v, h * s * k, 'round', '#4f9a38')
        # the glass itself
        dx, dy = (XN - uc) / (R * s), (YN - vc) / (R * s)
        q = np.sqrt(dx * dx + dy * dy)
        cv.add('#a8dcff', dome * np.clip(q, 0, 1) ** 5 * 0.60)
        cv.add('#f0faff', dome * blur(np.clip(1 - np.abs(np.hypot(dx + 0.10, dy + 0.08) - 0.78) / 0.060, 0, 1) * np.clip((-dx - 0.15) * 3, 0, 1) * np.clip((-dy - 0.12) * 4, 0, 1), 0.004) * 0.65)
        rf = R3(cam, sun=sun, amb=0.70, dif=0.75)
        for a, b in ed:
            if fr(a, b) and (a, b) not in strut:
                rf.beam(V3[a], V3[b], 0.036, '#f4faff', cast=False)
        rf.draw(cv, ol=0.45, ow=0.006, halo=0.0)
        rg = R3(cam, sun=sun, amb=0.70, dif=0.75)
        for a, b in strut:
            if fr(a, b):
                pa, pb = V3[a] + Q[a] * 0.05, V3[b] + Q[b] * 0.05
                rg.cyl(pa, pb, 0.056, None, '#ffb42a', n=10, spec=0.7, cast=False)
                rg.ball(pa, 0.088, '#ffe08a', cast=False)
                rg.ball(pb, 0.088, '#ffe08a', cast=False)
        rg.hoop((X0_, Y0_, 0.02), (0, 0, 1), rb_ * 1.07, rb_ * 0.98, 0.18, '#d8dfe6', n=56, cast=False)
        rg.draw(cv, ol=0.6, ow=0.008, halo=0.4)
    # a rover comes home: its tracks, its lamps
    for d in (0.0, 0.050):
        cv.mul(KP.tube([(0.30 + d * 0.8, 0.990), (0.44 + d, 0.940), (0.62 + d * 0.6, 0.922)], [0.012, 0.010, 0.007]), 0.42)
    x, y, k = 0.700, 0.918, 0.062
    cv.mul(blur(ell(x + 0.014, y + 0.012, 1.6 * k, 0.26 * k), 0.006), 0.55)
    cv.shape(rrect(x - 1.35 * k, y - 0.72 * k, x + 1.35 * k, y - 0.22 * k, 0.010), '#e8702a', bevel=0.012, gloss=0.4, shadow=0.3)
    cv.shape(KP.curve_m([(x - 0.75 * k, y - 0.66 * k), (x - 0.60 * k, y - 1.36 * k), (x + 0.45 * k, y - 1.42 * k), (x + 1.10 * k, y - 0.66 * k)]) * band(0, y - 0.60 * k), '#f4f7fa', bevel=0.016, gloss=0.6, shadow=0.3)
    cv.over('#2a4a66', poly([(x + 0.18 * k, y - 1.20 * k), (x + 0.44 * k, y - 1.20 * k), (x + 0.86 * k, y - 0.74 * k), (x + 0.18 * k, y - 0.74 * k)]))
    for q in (-0.95, 0.0, 0.95):
        cv.shape(ell(x + q * k, y - 0.06 * k, 0.34 * k), '#33302f', bevel=0.008, gloss=0.3, shadow=0.3)
        cv.over('#c8d0d8', ell(x + q * k, y - 0.06 * k, 0.13 * k))
    cv.glow(ell(x + 1.38 * k, y - 0.44 * k, 0.010), '#ffe0a0', 0.024, 1.0)
    cv.over('#fff8d8', ell(x + 1.38 * k, y - 0.44 * k, 0.011))
    return fin(cv, 'copper')


@reg
def fb4_martian_microbiome_vats():
    """a handful of living soil; behind it the glass vats in which it was brewed"""
    cv = Canvas(7185)
    cv.fill(vgrad('#8c3a22', '#4c1a12', 0.0, 1.0))
    n1 = samp(tile(1.4, 430), XN * 0.7, YN * 0.7)
    cv.img = np.clip(cv.img * (1 + 0.12 * n1[..., None]), 0, 1).astype(np.float32)
    for x in (-0.06, 0.315, 0.685, 1.06):            # plates of the wall
        cv.mul(rect(x - 0.005, 0, x + 0.005, 1), 0.45)
        cv.add('#ffb890', rect(x + 0.005, 0, x + 0.010, 1) * 0.18)
    cv.add('#ffb070', np.clip(1 - np.hypot(XN - 0.25, YN - 0.05) / 0.8, 0, 1) ** 2 * 0.28)
    for x, c1, c2, c3, sd in ((0.190, '#8ff04a', '#1f7a24', '#d8ff9a', 1), (0.500, '#ffc63a', '#b8560c', '#ffeaa0', 2), (0.810, '#c8794a', '#4a2010', '#f0b890', 3)):
        w, y0, y1 = 0.118, 0.085, 0.585
        body = rrect(x - w, y0, x + w, y1, 0.045)
        cv.mul(blur(shift(body, 0.022, 0.020), 0.018), 0.55)
        cv.shape(body, vgrad('#d8eef0', '#8fb0b8', y0, y1), bevel=0.012, gloss=0.4, shadow=0.0, outline=0.7)
        lq = rrect(x - w + 0.013, y0 + 0.012, x + w - 0.013, y1 - 0.012, 0.036)
        lv = y0 + 0.085
        cv.over('#4a3a34', lq * 0.55)
        liq = lq * np.clip((YN - lv) * U, 0, 1)
        t = np.clip(((XN - x) / w + 1) / 2, 0, 1)
        body_c = lerp3(lerp3(c1, c2, np.clip((YN - lv) / (y1 - lv), 0, 1) * 0.65 + 0.35 * np.clip(t * 1.5 - 0.35, 0, 1)), c3, np.exp(-((t - 0.26) / 0.13) ** 2) * 0.45)
        cv.over(np.clip(body_c, 0, 1).astype(np.float32), liq)
        cv.over(c3, ell(x, lv, w - 0.016, 0.017) * lq)
        rng = np.random.default_rng(850 + sd)
        for i in range(13):                          # bubbles
            bx, by, br = x + rng.uniform(-0.8, 0.8) * w * 0.86, rng.uniform(lv + 0.03, y1 - 0.05), rng.uniform(0.007, 0.016)
            cv.over(c3, ring(bx, by, br, br, 0.0055) * liq * 0.85)
            cv.over('#ffffff', ell(bx - br * 0.35, by - br * 0.35, br * 0.30) * liq * 0.9)
        cv.add('#ffffff', rrect(x - w + 0.026, y0 + 0.035, x - w + 0.046, y1 - 0.05, 0.010) * 0.55)
        cv.add('#ffffff', rrect(x + w - 0.034, y0 + 0.06, x + w - 0.026, y1 - 0.09, 0.004) * 0.30)
        for yy in (y0 - 0.018, y1 - 0.020):
            cv.shape(rrect(x - w - 0.014, yy, x + w + 0.014, yy + 0.046, 0.012), '#c9d0d6', bevel=0.014, gloss=0.6, shadow=0.25)
        cv.glow(liq, c1, 0.05, 0.22)
    for x in (0.19, 0.50, 0.81):
        cv.shape(rect(x - 0.018, -0.02, x + 0.018, 0.072), '#d08a4a', bevel=0.012, gloss=0.7, shadow=0.25)
    cv.mul(np.clip((YN - 0.50) / 0.30, 0, 1), 0.45)
    # --- the hands
    skin, dk = '#c98a5e', '#a86a44'
    cv.mul(blur(ell(0.5, 0.80, 0.44, 0.20), 0.05), 0.45)

    def hand(d, front):
        q = lambda u, v: (0.5 + d * u, v)
        slv = KP.tube([q(-0.62, 1.10), q(-0.50, 1.00), q(-0.385, 0.885)], [0.25, 0.23, 0.205])
        cv.shape(slv, '#e9e4da' if front else '#d9d3c8', bevel=0.040, gloss=0.2, shadow=0.35)
        cv.shape(KP.tube([q(-0.455, 0.955), q(-0.385, 0.885)], [0.205, 0.198]), '#e07a2a', bevel=0.030, gloss=0.3, shadow=0.2)
        palm = KP.curve_m([q(-0.400, 0.770), q(-0.385, 0.690), q(-0.320, 0.640), q(-0.20, 0.665), q(-0.04, 0.720), q(0.00, 0.80), q(-0.06, 0.905), q(-0.20, 0.955), q(-0.315, 0.945)])
        cv.shape(palm, skin if front else dk, bevel=0.050, gloss=0.25, shadow=0.30)
        F = [((-0.21, 0.770), (-0.06, 0.785), (0.115, 0.742), 0.068), ((-0.21, 0.822), (-0.04, 0.845), (0.150, 0.806), 0.070), ((-0.22, 0.876), (-0.05, 0.902), (0.130, 0.866), 0.068), ((-0.24, 0.925), (-0.09, 0.950), (0.075, 0.920), 0.060)]
        if not front:
            F = [(a, b, (c[0] - 0.06, c[1] - 0.004), w) for a, b, c, w in F]
        for a, b, c, w in F:
            cv.shape(KP.tube([q(*a), q(*b), q(*c)], [w * 1.05, w, w * 0.80]), skin if front else dk, bevel=0.026, gloss=0.28, shadow=0.32, outline=0.6)
            if front:                                # the nail at the tip
                x, y = q(c[0] + 0.004, c[1] - 0.004)
                cv.over('#f0c4a4', rot(ell(x, y, 0.017, 0.012), d * 12, x, y) * 0.9)
    hand(-1, False)
    # soil heaped in the hollow of the hands
    soil = KP.curve_m([(0.235, 0.745), (0.245, 0.655), (0.330, 0.585), (0.430, 0.548), (0.515, 0.535), (0.610, 0.555), (0.700, 0.600), (0.765, 0.665), (0.765, 0.745), (0.62, 0.79), (0.38, 0.79)])
    hand(1, True)
    lo = inter(soil, 1 - np.clip((YN - (0.728 + 0.020 * np.cos((XN - 0.5) * 9))) * U / 2 + 0.5, 0, 1))
    g = 1 + 0.55 * samp(tile(0.9, 431), XN * 1.7, YN * 1.7)
    cv.shape(lo, np.clip(C('#3a2114') * g[..., None], 0, 1).astype(np.float32), bevel=0.060, gloss=0.06, shadow=0.40, outline=0.6)
    rng = np.random.default_rng(85)
    for i in range(22):                              # crumbs
        a, b = rng.uniform(0.27, 0.73), rng.uniform(0.0, 1.0)
        y = 0.575 + 0.38 * abs(a - 0.5) ** 1.5 + b * 0.12
        w = rng.uniform(0.010, 0.022)
        cv.shape(KP.curve_m([(a - w, y), (a - 0.3 * w, y - 0.8 * w), (a + 0.8 * w, y - 0.5 * w), (a + w, y + 0.3 * w), (a, y + 0.8 * w)]) * np.clip(lo * 3, 0, 1), ('#6a4028', '#54301c', '#7d5030')[i % 3], bevel=0.008, gloss=0.1, shadow=0.3, outline=0.4)
    cv.over('#f6f0e4', union(*[ell(rng.uniform(0.30, 0.70), rng.uniform(0.60, 0.70), 0.005) for _ in range(9)]) * lo * 0.8)
    for d in (-1, 1):                                # the thumbs lie over the edge of the soil
        q = lambda u, v: (0.5 + d * u, v)
        c = skin if d > 0 else mix(skin, dk, 0.35)
        cv.shape(KP.tube([q(-0.350, 0.760), q(-0.325, 0.672), q(-0.232, 0.632)], [0.110, 0.088, 0.058]), c, bevel=0.030, gloss=0.28, shadow=0.35, outline=0.6)
        x, y = q(-0.232, 0.626)
        cv.over('#f0c4a4', rot(ell(x, y, 0.018, 0.012), -d * 24, x, y) * 0.85)
    sprout(cv, 0.495, 0.562, 0.330, '#58c232', k=4, lean=0.05)
    cv.glow(ell(0.51, 0.34, 0.10), '#d8ff90', 0.08, 0.16)
    return fin(cv, 'copper')


@reg
def fb4_areosynoptic_bureau():
    """a weather balloon goes up; behind it a wall of dust that fills half the sky"""
    cv = Canvas(7186)
    sky2(cv, '#b9824e', '#eabf80', '#f6d9a4', 0.40, 0.90)
    rng = np.random.default_rng(86)
    fr = lambda x: 0.86 - 0.92 * float(np.clip((x - 0.02) / 0.62, 0, 1)) ** 0.62
    bank(cv, lambda x: fr(x - 0.12) - 0.06, 1.1, '#f6d2a0', '#cc9864', r0=0.060, r1=0.100, seed=2, low='#e2b47c', soft=0.026)
    bank(cv, fr, 1.1, '#ffc07a', '#8a3a18', r0=0.095, r1=0.170, seed=3, low='#b85a28', inner=0.62, soft=0.030, amb=0.10)
    st = blur(samp(tile(1.8, 470), (XN * 0.80 - YN * 0.60) * 0.50, (XN * 0.60 + YN * 0.80) * 2.2), 0.003)          # grain drawn out along the wind
    front_ = np.interp(XN, np.linspace(-0.3, 1.3, 161), [fr(float(x)) for x in np.linspace(-0.3, 1.3, 161)])
    ins = np.clip((YN - front_ - 0.02) / 0.10, 0, 1)
    cv.over('#ffc890', ins * np.clip(st * 0.75 - 0.15, 0, 1) * 0.34)
    cv.over('#5a200c', ins * np.clip(-st * 0.75 - 0.20, 0, 1) * 0.34)
    for x, y, l, a in ((0.300, 0.330, 0.20, 0.75), (0.115, 0.560, 0.17, 0.70), (0.545, 0.085, 0.16, 0.65), (0.055, 0.700, 0.12, 0.60)):      # torn off the crest
        cv.over('#ffd8a4', blur(KP.tube([(x + 0.10, y + 0.02), (x, y - 0.012), (x - 0.55 * l, y - 0.004), (x - l, y + 0.030)], [0.050, 0.030, 0.014, 0.002]), 0.007) * a)
    cv.mul(np.clip((YN - 0.55) / 0.45, 0, 1) * np.clip((XN - 0.15) / 0.3, 0, 1), 0.25)
    gl = noise(cv.rng, 3, 3)                         # dust that runs ahead of the wall
    cv.over('#e2a468', np.clip((gl - 0.35) * 1.6, 0, 1) * np.exp(-((YN - 0.875) / 0.05) ** 2) * 0.75)
    cam = Cam((0, -8, 1.6), f=1.3, c=(0.5, 0.80))
    ground(cv, cam, '#c06c36', '#9a4e26', rough=0.20, seed=61, scale=0.5, far='#cf8a52')
    rs = np.random.default_rng(87)                   # the skirt of the storm runs ahead over the ground
    puffs(cv, [(x, 0.800 + 0.016 * math.sin(x * 19), rs.uniform(0.030, 0.056), 0.55) for x in np.linspace(1.06, 0.02, 30)], '#f6c48c', '#b06a3a', 88, a=0.80, soft=0.024)
    # --- the station
    K.mast(cv, 0.860, 0.905, 0.20, '#e4e8ec', '#ff5a4a')
    cv.shape(union(ell(0.700, 0.900, 0.098, 0.088) * band(0, 0.900)), vgrad('#ffffff', '#c2c8d0', 0.81, 0.90), bevel=0.040, gloss=0.5, shadow=0.35)
    cv.shape(rrect(0.590, 0.886, 0.945, 0.920, 0.010), '#e07a2a', bevel=0.012, gloss=0.3, shadow=0.35)
    cv.over('#ffd870', union(*[rrect(x, 0.856, x + 0.026, 0.878, 0.005) for x in (0.645, 0.688, 0.731)]))
    # --- the balloon
    bx, by, R = 0.365, 0.265, 0.178
    dxn, dyn = (XN - bx) / R, (YN - by) / R
    m = KP.curve_m([(bx, by - R), (bx + 0.72 * R, by - 0.70 * R), (bx + R, by - 0.02 * R), (bx + 0.80 * R, by + 0.62 * R), (bx + 0.34 * R, by + 1.08 * R), (bx, by + 1.20 * R),
                    (bx - 0.34 * R, by + 1.08 * R), (bx - 0.80 * R, by + 0.62 * R), (bx - R, by - 0.02 * R), (bx - 0.72 * R, by - 0.70 * R)])
    cv.mul(np.clip(blur(m, 0.020) - m * 0.2, 0, 1), 0.45)
    q = np.sqrt(np.clip(dxn ** 2 + (dyn * 0.93) ** 2, 0, 1))
    dz = np.sqrt(1 - q * q)
    l = np.clip(-0.56 * dxn - 0.52 * dyn + 0.64 * dz, 0, 1)
    col = lerp3(lerp3('#b98a6a', '#efe6dc', np.clip(l * 1.8, 0, 1)), '#ffffff', np.clip(l * 2.2 - 1.0, 0, 1))
    gores = np.abs(np.sin(np.arcsin(np.clip(dxn / np.maximum(np.sqrt(np.clip(1 - (dyn * 0.88) ** 2, 0.02, 1)), 0.05), -1, 1)) * 3.0))
    col = col * (1 - 0.16 * np.clip(1 - gores / 0.12, 0, 1) * (l > 0))[..., None]
    cv.over(np.clip(col, 0, 1).astype(np.float32), m)
    cv.over('#5a2414', np.clip(blur(m, 0.0035) - m, 0, 1) * 1.2)
    cv.add('#ffffff', blur(rot(ell(bx - 0.40 * R, by - 0.46 * R, 0.24 * R, 0.13 * R), 38, bx - 0.40 * R, by - 0.46 * R), 0.010) * 0.7)
    cv.shape(poly([(bx - 0.018, by + 1.17 * R), (bx + 0.018, by + 1.17 * R), (bx + 0.026, by + 1.32 * R), (bx - 0.026, by + 1.32 * R)]), '#e07a2a', bevel=0.010, gloss=0.4, shadow=0.15)
    ix, iy = 0.405, 0.690                            # the instrument box on its line, a little behind in the wind
    cv.over('#fff4e0', KP.tube([(bx, by + 1.30 * R), (0.372, 0.570), (ix, iy - 0.056)], [0.0085, 0.0085, 0.0085]))
    cv.over('#fff4e0', union(line([(ix, iy - 0.070), (ix - 0.046, iy - 0.022)], 0.008), line([(ix, iy - 0.070), (ix + 0.046, iy - 0.022)], 0.008)))
    cv.shape(poly([(ix - 0.056, iy - 0.026), (ix + 0.040, iy - 0.026), (ix + 0.060, iy - 0.046), (ix - 0.036, iy - 0.046)]), '#ffffff', bevel=0.006, gloss=0.4, shadow=0.1)
    cv.shape(rrect(ix - 0.056, iy - 0.026, ix + 0.040, iy + 0.056, 0.006), '#f4f1ea', bevel=0.012, gloss=0.4, shadow=0.35)
    cv.shape(poly([(ix + 0.040, iy - 0.026), (ix + 0.060, iy - 0.046), (ix + 0.060, iy + 0.034), (ix + 0.040, iy + 0.056)]), '#b8a898', bevel=0.006, gloss=0.2, shadow=0.1)
    cv.over('#e0702a', rect(ix - 0.056, iy + 0.006, ix + 0.040, iy + 0.026))
    cv.over('#2a4a78', ell(ix - 0.026, iy - 0.010, 0.0105))
    cv.shape(union(line([(ix + 0.016, iy + 0.056), (ix + 0.016, iy + 0.110)], 0.009), ell(ix + 0.016, iy + 0.112, 0.012)), '#5a636e', bevel=0.005, gloss=0.5, shadow=0.1)
    astro(cv, 0.175, 0.955, 0.250, d=1, arm=(128, 150), arm2=(110, 135), stride=0.09)
    return fin(cv, 'copper')


@reg
def fb7_martian_electrowinning():
    """a cell cut open: two thick electrodes in red melt, silver drops sink to the pool, bubbles rise"""
    cv = Canvas(7187)
    cv.fill(vgrad('#3a0f10', '#16070a', 0.0, 1.0))
    cv.add('#ff5a1c', np.clip(1 - np.hypot(XN - 0.5, (YN - 0.36) * 1.3) / 0.62, 0, 1) ** 1.8 * 0.55)
    # the walls of the cell: bricks round a trough
    out = rrect(0.075, 0.375, 0.925, 0.965, 0.050)
    inn = union(rrect(0.185, 0.30, 0.815, 0.840, 0.060), rect(0.185, 0.30, 0.815, 0.60))
    wall = sub(out, inn)
    brick = np.zeros_like(XN)
    h_, w_ = 0.052, 0.110
    row = np.floor((YN - 0.375) / h_)
    fx = ((XN + 0.5 * w_ * (row % 2)) / w_) % 1.0
    fy = ((YN - 0.375) / h_) % 1.0
    brick = np.clip(1 - np.minimum(np.minimum(fx, 1 - fx) * w_, np.minimum(fy, 1 - fy) * h_) / 0.0055, 0, 1)
    tone = 0.88 + 0.26 * (np.sin((np.floor((XN + 0.5 * w_ * (row % 2)) / w_) * 12.9 + row * 78.2)) * 43758.5 % 1.0)
    bc = C('#a86a58') * tone[..., None] * (1 - 0.62 * brick)[..., None]
    cv.shape(wall, np.clip(bc, 0, 1).astype(np.float32), bevel=0.030, gloss=0.10, shadow=0.5)
    cv.add('#ff6a1c', np.clip(blur(inn, 0.035) - inn, 0, 1) * wall * 0.85)
    # the melt
    top, pool = 0.405, 0.735
    t1, t2 = tile(1.6, 440), tile(1.2, 441)
    q = 0.045 * samp(t1, XN * 0.8, YN * 0.8)
    sw = samp(t2, XN * 0.9 + q, YN * 0.9 + q * 2)
    f = np.clip((YN - top) / (pool - top), 0, 1)
    c = stops(np.clip(f + 0.10 * sw, 0, 1), [(0, '#ffdc6a'), (0.10, '#ff9a22'), (0.42, '#f2480e'), (0.80, '#c4200a'), (1.0, '#8c1008')])
    ml = inn * np.clip((YN - top) * U, 0, 1)
    cv.over(np.clip(c, 0, 1).astype(np.float32), ml)
    cv.add('#ffb040', ml * np.clip(1 - np.abs(sw - 0.25) / 0.10, 0, 1) * (1 - f) * 0.45)
    # the silver pool
    pm = inn * np.clip((YN - pool - 0.007 * np.sin(XN * 26 + 1)) * U, 0, 1)
    g = np.clip((YN - pool) / 0.105, 0, 1)
    cs = stops(np.clip(g + 0.05 * np.sin(XN * 21) + 0.03 * np.sin(XN * 47 + 1), 0, 1), [(0, '#ffffff'), (0.14, '#dfe6ee'), (0.34, '#7a8494'), (0.50, '#c9d2dc'), (0.66, '#f4f8fc'), (0.84, '#8a94a4'), (1.0, '#5a6474')])
    cv.over(np.clip(cs, 0, 1).astype(np.float32), pm)
    cv.over('#ffb48a', pm * np.clip(1 - np.abs(YN - pool - 0.007 * np.sin(XN * 26 + 1) - 0.005) / 0.006, 0, 1) * 0.9)
    cv.mul(np.clip(inn - blur(inn, 0.014), 0, 1) * (YN > top), 0.8)
    # the electrodes
    rng = np.random.default_rng(87)
    y1 = 0.600
    for x, cc in ((0.345, '#c8762e'), (0.655, '#c8762e')):
        w = 0.086
        t = np.clip(((XN - x) / w + 1) / 2, 0, 1)
        shade_ = stops(t, [(0, '#3c4048'), (0.20, '#a4aab4'), (0.34, '#8a909a'), (0.70, '#4a4e58'), (0.90, '#24262c'), (1.0, '#3a3034')])
        bar = union(rect(x - w, -0.02, x + w, y1 - 0.026), rrect(x - w, y1 - 0.10, x + w, y1, 0.034))
        cv.mul(np.clip(blur(bar, 0.016) - bar, 0, 1) * (YN < top), 0.8)
        cv.over('#120a0c', np.clip(blur(bar, 0.005) * 2.2, 0, 1) * 0.7)
        cv.over(np.clip(shade_, 0, 1).astype(np.float32), bar)
        hotk = np.clip((YN - (top - 0.05)) / (y1 - top + 0.05), 0, 1)
        cv.over(stops(hotk, [(0, '#5a1c10'), (0.35, '#d83c0c'), (0.7, '#ff8a20'), (1.0, '#ffe08a')]), bar * np.clip(hotk * 1.7, 0, 1) * 0.86)
        for y in (0.115, 0.215):
            cv.shape(rrect(x - w - 0.026, y, x + w + 0.026, y + 0.052, 0.012), hgrad('#ffc890', '#8a4418', x - w, x + w), bevel=0.016, gloss=0.8, shadow=0.35)
            for d in (-1, 1):
                cv.shape(ell(x + d * (w + 0.004), y + 0.026, 0.012), '#ffe6c0', bevel=0.007, gloss=0.8, shadow=0.2)
        cv.glow(bar * (YN > top), '#ffb030', 0.030, 0.55)
    # the surface of the melt with its glare
    sf = inn * np.clip(1 - np.abs(YN - top - 0.004) / 0.012, 0, 1)
    cv.glow(sf, '#ff8a24', 0.040, 0.9)
    cv.over('#fff0b0', sf * (1 - union(rect(0.345 - 0.080, 0, 0.345 + 0.080, 1), rect(0.655 - 0.080, 0, 0.655 + 0.080, 1)) * 0.75))
    # metal sinks on the left ...
    for x, y, w in ((0.300, 0.645, 0.017), (0.392, 0.668, 0.021), (0.345, 0.705, 0.024), (0.262, 0.700, 0.014), (0.435, 0.712, 0.013)):
        dr = drop_m(x, y, w)
        cv.over('#3c0804', np.clip(blur(dr, 0.005) * 2, 0, 1) * 0.7)
        cv.over(stops(np.clip((XN - x) / w * 0.5 + 0.5 + (YN - y) / w * 0.18, 0, 1), [(0, '#ffffff'), (0.35, '#eef3f8'), (0.62, '#98a2b0'), (1, '#dfe5ec')]), dr)
    # ... oxygen rises on the right
    for i in range(30):
        y = rng.uniform(0.425, 0.690)
        x = 0.655 + rng.choice([-1, 1]) * rng.uniform(0.086, 0.140) if y < y1 else 0.655 + rng.uniform(-0.11, 0.11)
        b = rng.uniform(0.008, 0.021) * (1.25 - 0.8 * (y - 0.42) / 0.27)
        cv.over('#ffd890', ell(x, y, b) * 0.32)
        cv.over('#fff6dc', ring(x, y, b, b, 0.0062) * 0.95)
        cv.over('#ffffff', ell(x - b * 0.35, y - b * 0.38, b * 0.30))
    for x, y, b in ((0.755, 0.345, 0.022), (0.560, 0.330, 0.017), (0.785, 0.255, 0.028), (0.545, 0.235, 0.022), (0.800, 0.150, 0.034)):
        cv.over('#ffd0a0', ell(x, y, b) * 0.16)
        cv.over('#ffe4c4', ring(x, y, b, b, 0.0072) * 0.80)
        cv.over('#ffffff', ell(x - b * 0.35, y - b * 0.38, b * 0.26) * 0.9)
    return fin(cv, 'copper')


@reg
def fb7_martian_fabrication_complex():
    """four chutes, four ores: grain by grain a new gearwheel grows"""
    cv = Canvas(7188)
    cv.fill(vgrad('#4a1c12', '#8a3c22', 0.0, 0.55))
    cam = Cam((0.0, -6.6, 4.9), yaw=0, pitch=-33.0, f=1.38, c=(0.5, 0.60))
    r = R3(cam, sun=(-0.50, -0.42, 0.76), amb=0.42, dif=0.86, skyc=(1.02, 0.94, 0.98), gndc=(1.10, 0.78, 0.62))
    r.box(-4.5, 4.5, -4, 5.0, -0.2, 0.0, lambda p: np.where(((np.abs((p[:, 0] / 1.25) % 1 - 0.5) > 0.47) | (np.abs((p[:, 1] / 1.25) % 1 - 0.5) > 0.47))[:, None], C('#5a2a1c'), C('#96482c')), skip='lrbd', cast=False, spec=0.15)
    r.face([(-4.5, 5.0, 0), (4.5, 5.0, 0), (4.5, 5.0, 6), (-4.5, 5.0, 6)], '#7a3420', (0, -1, 0), cast=False, spec=0.05)
    for x in (-3.0, -1.0, 1.0, 3.0):
        r.box(x - 0.16, x + 0.16, 4.6, 5.0, 0, 6, '#a4583a', cast=False)
    r.cyl((0, 0, 0), (0, 0, 0.42), 2.12, None, '#59626d', n=48, cap='#6d7783')                 # the table
    r.cyl((0, 0, 0.42), (0, 0, 0.50), 2.02, None, '#39414b', n=48)
    z0, z1, col, sd = 0.50, 1.02, '#e3e8ee', '#aab4c0'                       # the gear
    n, Ro, Rt = 12, 1.34, 1.74
    r.hoop((0, 0, (z0 + z1) / 2), (0, 0, 1), Ro, 0.98, z1 - z0, col, n=60, spec=0.6)
    r.hoop((0, 0, (z0 + z1) / 2 + 0.04), (0, 0, 1), 0.52, 0.27, z1 - z0 + 0.10, '#f0b440', n=36, spec=0.7)
    for i in range(n):
        a = 2 * math.pi * i / n + 0.13
        w0, w1 = 0.185, 0.115
        P = [(Ro * 0.985 * math.cos(a - w0), Ro * 0.985 * math.sin(a - w0)), (Rt * math.cos(a - w1), Rt * math.sin(a - w1)), (Rt * math.cos(a + w1), Rt * math.sin(a + w1)), (Ro * 0.985 * math.cos(a + w0), Ro * 0.985 * math.sin(a + w0))]
        r.prism(P, z0, z1, col, side=sd, bottom=False, spec=0.6)
    for i in range(6):
        a = 60 * i + 14
        with r.at(0, 0, 0, yaw=a):
            r.box(0.46, 1.02, -0.13, 0.13, z0 + 0.10, z1 - 0.08, '#cdd5de', spec=0.5)
    S = [(-1.86, '#8f8a86', '#c9c4be', '#4c4845'), (-0.64, '#dfe9f2', '#ffffff', '#8a99aa'), (0.64, '#ffb81e', '#ffe888', '#a85c08'), (1.86, '#26242c', '#6a6876', '#08080c')]
    ends = []
    for i, (x, c, hi, lo) in enumerate(S):           # the chutes come down from the wall
        with r.at(x, 1.30, 3.25, pitch=33):
            r.box(-0.40, 0.40, 0.0, 4.2, -0.08, 0.02, '#e07a2a')
            for s_ in (-1, 1):
                r.box(min(s_ * 0.40, s_ * 0.50), max(s_ * 0.40, s_ * 0.50), 0.0, 4.2, -0.08, 0.38, '#f0a03c')
            r.box(-0.36, 0.36, 0.0, 4.2, 0.02, 0.20, c, spec=0.3)
            ends.append(r.w((0, 0.0, 0.12)))
    r.draw(cv, ground=0.0, gsh=0.4)
    rng = np.random.default_rng(88)
    land = [(-1.12, 0.62), (-0.44, 1.05), (0.44, 1.05), (1.12, 0.62)]
    for (x, c, hi, lo), e, (lx, ly) in zip(S, ends, land):                       # the streams
        a, b = cam(*e), cam(lx, ly, z1)
        wa, wb = 0.66 * cam.size(*e), 0.40 * cam.size(lx, ly, z1)
        md = (a[0] + (b[0] - a[0]) * 0.62, a[1] + (b[1] - a[1]) * 0.36)
        g = samp(tile(0.8, 450), XN * 2.6, YN * 0.9)
        tex = np.clip(lerp3(c, hi, np.clip(0.30 + 0.45 * g, 0, 1)), 0, 1).astype(np.float32)
        P = [(a[0], a[1] - 0.012), md, (b[0], b[1] - 0.012)]
        # the mound where it lands: a cone with a broad foot
        w = wb * 1.45
        hp = KP.curve_m([(b[0] - w, b[1] + 0.40 * w), (b[0] - 0.62 * w, b[1] + 0.02 * w), (b[0] - 0.24 * w, b[1] - 0.34 * w), (b[0] + 0.24 * w, b[1] - 0.34 * w), (b[0] + 0.62 * w, b[1] + 0.02 * w), (b[0] + w, b[1] + 0.40 * w), (b[0] + 0.5 * w, b[1] + 0.58 * w), (b[0] - 0.5 * w, b[1] + 0.58 * w)])
        cv.shape(hp, tex, bevel=0.030, gloss=0.2, shadow=0.40, outline=0.6)
        t = np.clip((XN - b[0]) / w * 0.5 + 0.5, 0, 1)
        cv.over(lo, hp * np.clip(t * 1.6 - 0.75, 0, 1) * 0.70)
        cv.over(hi, hp * np.clip(1 - np.abs(t - 0.30) / 0.16, 0, 1) * 0.45)
        m = KP.tube(P, [wa, (wa + wb) / 2, wb])
        cv.mul(np.clip(blur(shift(m, 0.012, 0.010), 0.010) - m, 0, 1), 0.4)
        cv.over(darken(lo, 0.4), np.clip(blur(m, 0.0045) * 2, 0, 1) * np.clip((b[1] - 0.02 - YN) / 0.03, 0, 1) * 0.65)
        cv.over(tex, m)
        cv.over(hi, KP.tube([(px - wa * 0.20, py) for px, py in P], [wa * 0.20, wa * 0.16, wb * 0.2]) * 0.55)
        cv.over(lo, KP.tube([(px + wa * 0.26, py) for px, py in P], [wa * 0.22, wa * 0.16, wb * 0.2]) * 0.50)
        sp = Z()
        for i in range(12):
            an, d = rng.uniform(0, 6.28), rng.uniform(1.5, 2.5)
            sp = np.maximum(sp, ell(b[0] + math.cos(an) * wb * d, b[1] - 0.010 + math.sin(an) * wb * d * 0.55, rng.uniform(0.004, 0.0075)))
        cv.over(hi if c != '#26242c' else '#15141a', sp)
    return fin(cv, 'copper')


@reg
def fb7_martian_crustal_megaworks():
    """the greatest pit-head ever built on the flank of a volcano; the shaft glows"""
    cv = Canvas(7189)
    hz = 0.770
    sky2(cv, '#4a0f1a', '#c43c1e', '#ffb860', 0.36, hz)
    n = noise(cv.rng, 4, 4)
    cv.add('#ff9a4a', np.clip((n - 0.50) * 3, 0, 1) * np.exp(-((YN - 0.40) / 0.16) ** 2) * 0.40)
    sx, sy = 0.135, 0.590
    cv.glow(ell(sx, sy, 0.050), '#ffd080', 0.12, 1.1)
    cv.over('#fff6d8', ell(sx, sy, 0.046, soft=1.2))
    # the volcano: a huge flat shield, its summit crater
    vol = poly([(-0.3, 0.86), (0.02, 0.745), (0.30, 0.640), (0.52, 0.555), (0.66, 0.512), (0.74, 0.500), (0.80, 0.514), (0.88, 0.500), (0.97, 0.520), (1.30, 0.60), (1.3, 1.1), (-0.3, 1.1)])
    cv.shape(vol, vgrad('#8a2c1c', '#4a1410', 0.50, 0.86), bevel=0.020, gloss=0.0, shadow=0, outline=0.25)
    cv.add('#ffa050', np.clip(vol - blur(shift(vol, 0.010, 0.012), 0.004), 0, 1) * np.clip(1.1 - XN, 0, 1) * 0.60)
    for x, y, l in ((0.44, 0.67, 0.14), (0.28, 0.72, 0.10), (0.90, 0.58, 0.20)):
        cv.mul(KP.tube([(x, y), (x - 0.05, y + l * 0.5), (x - 0.13, y + l)], [0.004, 0.016, 0.028]), 0.30)
    cam = Cam((1.10, -12.0, 1.25), yaw=0, pitch=0, f=1.22, c=(0.5, 0.775))
    ground(cv, cam, '#7a2c1c', '#3a120e', rough=0.22, seed=61, scale=0.5, far='#8a3420', m=np.clip((YN - 0.80) / 0.02, 0, 1).astype(np.float32))
    r = R3(cam, sun=(-0.66, -0.58, 0.46), amb=0.42, dif=0.98, sunc=(1.16, 0.98, 0.80), skyc=(1.00, 0.72, 0.74), gndc=(1.15, 0.66, 0.42))
    st, s2 = '#f0e2d0', '#d2a890'
    H0, Rw, tw = 4.55, 1.42, -20
    z = H0 + 0.30 + Rw + 0.08
    c = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    at = lambda i, f: (c[i % 4][0] * (1.42 - 0.50 * f), c[i % 4][1] * (1.15 - 0.42 * f), H0 * f)
    lv = [0, 0.36, 0.70, 1.0]
    wh = ((-1.22, -0.45), (1.22, 0.45))
    with r.at(0, 0, 0, yaw=tw):
        for i in range(4):
            for a, b in zip(lv[:-1], lv[1:]):
                r.beam(at(i, a), at(i, b), 0.36, st)
                if i % 2 == 0:
                    r.beam(at(i, a), at(i + 1, b), 0.17, s2)
                    r.beam(at(i + 1, a), at(i, b), 0.17, s2)
            for f in lv[1:]:
                r.beam(at(i, f), at(i + 1, f), 0.24, st)
        for y in (-0.75, 0.75):                      # the long struts that hold it against the pull of the winder
            r.beam((0.85, y, H0), (4.55, y * 1.3, 0.0), 0.36, st)
            r.beam((1.05, y * 0.98, H0 * 0.42), (2.75, y * 1.15, H0 * 0.44), 0.18, s2)
        r.box(-2.35, 2.35, -0.95, 0.95, H0, H0 + 0.28, '#c86038')
        for x, y in wh:                              # the two great wheels
            r.torus((x, y, z), (0, 1, 0), Rw, 0.150, '#ffb02a', n=44, m=8, spec=0.6)
            r.cyl((x, y - 0.24, z), (x, y + 0.24, z), 0.28, None, '#fff0c0', n=20)
            for i in range(6):
                a = math.radians(60 * i + 12)
                r.beam((x, y, z), (x + (Rw - 0.05) * math.cos(a), y, z + (Rw - 0.05) * math.sin(a)), 0.125, '#ffd070')
            r.beam((x - 0.80, y - 0.36, H0 + 0.28), (x, y - 0.36, z), 0.17, st)
            r.beam((x + 0.80, y - 0.36, H0 + 0.28), (x, y - 0.36, z), 0.17, st)
        r.box(4.0, 6.4, -1.3, 1.3, 0, 1.45, '#a04a30')                          # the winder house
        r.box(3.88, 6.52, -1.42, 1.42, 1.45, 1.68, '#f0c8a0')
    r.lamps += [((0, 0, 0.6), '#ff8a24', 2.2, 1.5), ((0, -1.8, 0.5), '#ff8a24', 1.2, 1.2)]
    r.draw(cv, ol=0.85, ow=0.008, halo=0.6)
    # ropes
    cw, sw = math.cos(math.radians(tw)), math.sin(math.radians(tw))
    tr = lambda p: (p[0] * cw - p[1] * sw, p[0] * sw + p[1] * cw, p[2])
    ro = lambda a, b, w: line([cam(*tr(a)), cam(*tr(b))], w)
    cv.over('#2a0c0a', union(ro((-1.22 + Rw, -0.45, z), (-0.10, -0.45, 0.3), 0.011), ro((1.22 - Rw, 0.45, z), (0.12, 0.45, 0.3), 0.011), ro((1.22 + Rw * 0.70, 0.45, z + Rw * 0.74), (4.75, 0.45, 1.7), 0.0100)) * 0.9)
    # the mouth of the shaft
    u, v = cam(0, 0, 0.0)
    s = cam.size(0, 0, 0)
    cv.shape(ell(u, v + 0.012, 2.05 * s, 0.44 * s), '#a8603a', bevel=0.014, gloss=0.2, shadow=0.4)
    hot(cv, ell(u, v + 0.008, 1.72 * s, 0.31 * s), '#ff6a10', '#fff2c0', '#ffb038', 0.055, 1.0)
    cv.add('#ff8a30', blur(poly([(u - 1.40 * s, v), (u + 1.40 * s, v), (u + 0.85 * s, v - 0.36), (u - 0.85 * s, v - 0.36)]), 0.016) * np.clip(1 - (v - YN) / 0.36, 0, 1) * 0.60)
    # lit windows and a truck: that is how big it is
    for x in (4.35, 5.05, 5.75):
        a, b = cam(*tr((x, -1.31, 1.08))), cam(*tr((x + 0.36, -1.31, 0.52)))
        w = rect(a[0], a[1], b[0], b[1])
        cv.glow(w, '#ffb030', 0.012, 0.8)
        cv.over('#ffe08a', w)
    x, y, k = 0.175, 0.905, 0.075
    cv.mul(blur(ell(x + 0.01, y + 0.012, 1.15 * k, 0.16 * k), 0.006), 0.5)
    cv.shape(poly([(x - 1.10 * k, y - 0.86 * k), (x + 0.48 * k, y - 0.86 * k), (x + 0.36 * k, y - 0.16 * k), (x - 0.86 * k, y - 0.16 * k)]), '#f0a828', bevel=0.012, gloss=0.4, shadow=0.4)
    cv.shape(rrect(x + 0.50 * k, y - 0.98 * k, x + 1.12 * k, y - 0.10 * k, 0.008), '#fff0d8', bevel=0.010, gloss=0.4, shadow=0.4)
    cv.over('#4a2a3a', rrect(x + 0.76 * k, y - 0.80 * k, x + 1.06 * k, y - 0.46 * k, 0.004))
    for q in (-0.62, -0.05, 0.78):
        cv.shape(ell(x + q * k, y - 0.02 * k, 0.25 * k), '#1c1210', bevel=0.006, gloss=0.2, shadow=0.2)
        cv.over('#e8c8a0', ell(x + q * k, y - 0.02 * k, 0.095 * k))
    return fin(cv, 'copper', vig=0.30)

# --------------------------------------------------------------------------------------------------------------- 3 Venus


def clouds(cv, y0, y1, light, shade, low, seed, r0=0.05, r1=0.10, amp=0.03, **k):
    """a bank of heaped clouds whose tops lie near y0 and that reaches down to y1"""
    ph = np.random.default_rng(1200 + seed).uniform(0, 6.28, 2)
    return bank(cv, lambda x: y0 + amp * (0.6 * math.sin(7 * x + ph[0]) + 0.4 * math.sin(16 * x + ph[1])), y1, light, shade, r0=r0, r1=r1, seed=seed, low=low, **k)


@reg
def fb4_venus_aerosol_separator():
    """acid droplets hang in still rows: a standing wave between two emitters holds them in the glass duct"""
    cv = Canvas(7190)
    cv.fill(vgrad('#3a2410', '#5a3a14', 0.0, 1.0))
    n1 = samp(tile(1.6, 510), XN * 0.55, YN * 0.55)
    cv.add('#a8701c', np.clip(1 - np.hypot((XN - 0.5) * 1.0, (YN - 0.5) * 1.1) / 0.72, 0, 1) ** 1.2 * (0.75 + 0.25 * n1) * 0.62)
    # the duct: raw yellow mist comes from the left, clear air leaves on the right
    yt, yb = 0.115, 0.885
    duct = rect(-0.3, yt, 1.3, yb)
    mist = np.clip((0.46 - XN + 0.10 * n1) / 0.40, 0, 1)
    cv.over('#f0c030', duct * mist * np.clip(0.55 + 0.45 * samp(tile(1.5, 511), XN * 0.8, YN * 1.1), 0, 1) * 0.80)
    cv.add('#6fc8d8', duct * np.clip((XN - 0.60) / 0.35, 0, 1) * 0.26)
    rngd = np.random.default_rng(90)
    for i in range(70):                              # the fog itself is droplets
        x, y = rngd.uniform(-0.02, 0.27) ** 1.0, rngd.uniform(yt + 0.04, yb - 0.04)
        w = rngd.uniform(0.004, 0.009)
        cv.over('#fff0a0', ell(x, y, w) * 0.75)
    for y, d in ((yt, 1), (yb, -1)):                 # glass wall above and below
        cv.over('#d8f0ee', rect(-0.3, y - 0.008, 1.3, y + 0.008) * 0.80)
        cv.add('#ffffff', rect(-0.3, y + d * 0.030 - 0.005, 1.3, y + d * 0.030 + 0.005) * 0.35)
    for x in (0.025, 0.975):                         # steel flanges
        cv.shape(rrect(x - 0.040, yt - 0.055, x + 0.040, yb + 0.055, 0.016), hgrad('#c9a878', '#6a4a28', x - 0.04, x + 0.04), bevel=0.018, gloss=0.6, shadow=0.45)
        for y in np.linspace(yt, yb, 6):
            cv.shape(ell(x, y, 0.013), '#f2dcb4', bevel=0.008, gloss=0.7, shadow=0.3)
    cam = Cam((0, -6.0, 0.0), f=1.20, c=(0.5, 0.5))
    r = R3(cam, sun=(-0.55, -0.62, 0.56), amb=0.46, skyc=(1.0, 0.96, 0.98))
    zc = 1.36
    for d in (-1, 1):                                # the emitters: one looks down, one looks up
        r.cyl((0, 0, d * zc), (0, 0, d * (zc + 0.40)), 1.32, 1.32, '#d8dfe6', n=52, spec=0.6)
        r.hoop((0, 0, d * (zc + 0.06)), (0, 0, 1), 1.40, 1.30, 0.16, '#e8922c', n=52, spec=0.6)
        r.cyl((0, 0, d * (zc + 0.40)), (0, 0, d * (zc + 1.6)), 0.70, 0.55, '#9aa6b4', n=36, spec=0.6)
        for q, c in ((1.16, '#38a8d8'), (0.90, '#7fe0ff'), (0.62, '#38a8d8'), (0.36, '#d8fbff')):
            r.cyl((0, 0, d * (zc - 0.004 * (1.3 - q))), (0, 0, d * (zc + 0.01)), q, None, c, n=44, caps='a', emit=0.92, cast=False)
    r.draw(cv)
    for d in (-1, 1):
        u, v = cam(0, 0, d * zc)
        cv.glow(ell(u, v, 0.225, 0.030), '#38b8ff', 0.035, 0.8)
    # the wave: bellies of light between the rows
    Zr = [0.96, 0.32, -0.32, -0.96]
    for z in (1.28, 0.64, 0.0, -0.64, -1.28):
        u, v = cam(0, 0, z)
        cv.add('#6fd0ff', blur(ell(u, v, 0.255, 0.030), 0.012) * 0.42)
        cv.add('#d8f6ff', blur(ell(u, v, 0.235, 0.0075), 0.004) * 0.34)
    D = []
    rng = np.random.default_rng(91)
    for i, z in enumerate(Zr):                       # droplets, each row in the still place between two bellies
        for y, xs in ((0.62, (-0.62, 0.0, 0.62)), (0.0, (-0.98, -0.34, 0.34, 0.98)), (-0.62, (-0.66, 0.0, 0.66))):
            for x in xs:
                D.append((y, x, z + rng.uniform(-0.02, 0.02), (0.205, 0.225, 0.190, 0.215)[i] * rng.uniform(0.93, 1.07)))
    D.sort(key=lambda q: -q[0])
    for y, x, z, q in D:
        u, v = cam(x, y, z)
        s = cam.size(x, y, z)
        far = np.clip((y + 0.62) / 1.24, 0, 1)
        orb(cv, u, v, q * s, mix('#ffd21c', '#c88a10', far * 0.55), amb=0.40, spec=0.95, rim=0.5, ol=0.65, rimc='#fff0a0', under='#ffe98a')
        cv.over('#ffffff', ell(u - 0.36 * q * s, v - 0.40 * q * s, 0.20 * q * s, 0.15 * q * s) * 0.9)
    return fin(cv, 'copper')


def sewer(cv, x, y, s, ang, col='#c8322a', d=1, step_=0.0):
    """a small sewing machine on legs; (x, y) = under its needle plate, s = width, ang = turned clockwise, d = 1: the needle is at the left"""
    M_ = lambda m: rot(m, -ang, x, y)
    q = lambda u, v: (x + d * u * s, y + v * s)
    P = lambda pts, w: M_(KP.tube([q(*p) for p in pts], [k * s for k in w]))
    R_ = lambda a, b, c, e, r_: M_(rrect(min(q(a, 0)[0], q(c, 0)[0]), y + b * s, max(q(a, 0)[0], q(c, 0)[0]), y + e * s, r_ * s))
    for i, u in enumerate((-0.34, 0.06, 0.42)):      # the legs behind, then those in front
        for k, c in ((1, '#3a3f48'), (0, '#8a94a0')):
            o = 0.10 * math.sin(i * 2.2 + step_ + k * 2.4)
            dx = (u * 0.30 + o + 0.07 * k)
            cv.shape(P([(u, -0.06), (u + dx, 0.05 - 0.05 * k), (u + dx * 1.5, 0.26 - 0.05 * k)], [0.070, 0.060, 0.045]), c, bevel=0.02 * s, gloss=0.4, shadow=0.3, outline=0.5, ow=0.006)
    cv.shape(R_(-0.52, -0.18, 0.56, -0.04, 0.04), '#e8c06a', bevel=0.035 * s, gloss=0.6, shadow=0.35, outline=0.6, ow=0.007)
    body = M_(union(rrect(min(q(0.20, 0)[0], q(0.48, 0)[0]), y - 0.70 * s, max(q(0.20, 0)[0], q(0.48, 0)[0]), y - 0.14 * s, 0.07 * s),
                    KP.tube([q(-0.36, -0.60), q(0.10, -0.62), q(0.38, -0.60)], [0.20 * s, 0.18 * s, 0.24 * s]),
                    rrect(min(q(-0.48, 0)[0], q(-0.24, 0)[0]), y - 0.72 * s, max(q(-0.48, 0)[0], q(-0.24, 0)[0]), y - 0.36 * s, 0.05 * s)))
    cv.shape(body, vgrad(lighten(col, 0.18), darken(col, 0.18), y - 0.8 * s, y), bevel=0.06 * s, gloss=0.75, shadow=0.35, outline=0.65, ow=0.007)
    cv.shape(R_(-0.395, -0.37, -0.325, -0.06, 0.01), '#f4f8fc', bevel=0.02 * s, gloss=0.8, shadow=0.1, outline=0.5, ow=0.005)    # the needle
    w = q(0.545, -0.54)
    cv.shape(M_(ell(w[0], w[1], 0.095 * s, 0.150 * s)), '#d8dfe6', bevel=0.03 * s, gloss=0.8, shadow=0.25, outline=0.6, ow=0.006)
    cv.shape(R_(0.02, -0.92, 0.18, -0.70, 0.03), '#ffc83a', bevel=0.03 * s, gloss=0.6, shadow=0.2, outline=0.6, ow=0.006)        # its reel of gold thread
    cv.shape(R_(-0.01, -0.945, 0.21, -0.90, 0.01), '#f6ecd0', bevel=0.015 * s, gloss=0.4, shadow=0.1, outline=0.4, ow=0.005)
    cv.over('#fff0b0', P([(0.10, -0.90), (-0.12, -0.80), (-0.36, -0.735)], [0.026, 0.026, 0.026]))
    e = q(-0.36, -0.565)                             # a lamp like an eye that looks at the seam
    cv.shape(M_(ell(e[0], e[1], 0.075 * s)), '#ffffff', bevel=0.02 * s, gloss=0.6, shadow=0.1, outline=0.5, ow=0.005)
    p = q(-0.375, -0.545)
    cv.over('#1c2430', M_(ell(p[0], p[1], 0.038 * s)))


@reg
def fb4_aerostat_envelope_works():
    """half filled, half still in folds: two sewing machines walk along a seam of the great envelope"""
    cv = Canvas(7191)
    sky2(cv, '#e8b040', '#ffe08a', '#fff4cc', 0.35, 0.85)
    cv.add('#ffffff', np.clip(1 - np.hypot(XN - 0.10, YN - 0.02) / 0.75, 0, 1) ** 2 * 0.60)
    clouds(cv, 0.44, 0.80, '#fffdf4', '#eec274', '#fbe4ae', 21, r0=0.060, r1=0.100, amp=0.05)
    clouds(cv, 0.70, 1.10, '#ffffff', '#e6ac54', '#f8d894', 22, r0=0.085, r1=0.140, amp=0.04)
    # outline of the envelope: taut above, limp below
    cx = 0.50
    Yk = np.array([0.065, 0.085, 0.13, 0.20, 0.30, 0.42, 0.52, 0.60, 0.68, 0.76, 0.83, 0.88, 0.905])
    Wk = np.array([0.000, 0.115, 0.225, 0.315, 0.385, 0.410, 0.395, 0.350, 0.265, 0.170, 0.105, 0.080, 0.078])
    yy = np.linspace(0.0, 1.0, 400)
    ww = np.interp(yy, Yk, Wk)
    ww = np.convolve(np.pad(ww, 8, 'edge'), np.ones(17) / 17, 'valid')
    ww = np.where(yy < 0.10, np.interp(yy, Yk, Wk), ww)
    w = np.interp(YN, yy, ww)
    limp = np.clip((YN - 0.42) / 0.30, 0, 1)
    side = np.sign(XN - cx)
    w = w * (1 + limp * (0.050 * np.sin(YN * 52 + side * 0.8) + 0.030 * np.sin(YN * 95 + side * 2)))
    m = (np.clip((w - np.abs(XN - cx)) * U / 1.3 + 0.5, 0, 1) * (YN > 0.066) * np.clip((0.905 - YN) * U, 0, 1)).astype(np.float32)
    q = np.clip((XN - cx) / np.maximum(w, 1e-3), -0.999, 0.999)
    ph = np.arcsin(q) + 0.10 + limp * 0.10 * np.sin(YN * 24 + 1.0)
    ng = 9.0                                         # gores round half the balloon
    g = ph * ng / math.pi
    idx = np.floor(g)
    f = (g - idx) * 2 - 1                            # -1 .. 1 across one gore
    slope = np.interp(YN, yy, np.gradient(ww, yy))
    slope = np.clip(slope, -2.2, 2.2)
    a = ph + 0.42 * f * (1 + 0.6 * limp)                  # every gore bulges
    nx, ny0, nz = np.sin(a), slope, np.cos(a)
    ln = np.sqrt(1 + ny0 ** 2)
    l = (-0.55 * nx + 0.52 * ny0 + 0.62 * nz) / ln
    fold = 0.22 * limp * np.sin(ph * 26 + 3.0 * np.sin(YN * 9)) + 0.12 * limp * np.sin(ph * 49 + 5 * np.sin(YN * 6 + 1))
    l = np.clip(0.34 + 0.72 * np.clip(l, 0, 1) + fold, 0, 1.12)
    white = (idx % 2) == 0
    c = np.where(white[..., None], C('#ffffff'), C('#ffb21a'))
    sh = np.where(white[..., None], C('#8a7c94'), C('#9a4a08'))
    col = sh + (c - sh) * np.clip(l, 0, 1)[..., None]
    col = col * (1 - 0.40 * np.clip(1 - (1 - np.abs(f)) / 0.10, 0, 1) * np.clip(np.cos(ph) * 1.5, 0.2, 1))[..., None]          # the seams
    cv.mul(np.clip(blur(shift(m, 0.014, 0.020), 0.022) - m, 0, 1), 0.40)
    cv.over('#4a2808', np.clip(blur(m, 0.005) * 2.4, 0, 1) * 0.75)
    cv.over(np.clip(col, 0, 1).astype(np.float32), m)
    cv.add('#ffffff', blur(rot(ell(0.330, 0.185, 0.085, 0.030), 34, 0.330, 0.185), 0.014) * m * 0.7)
    # the filling neck
    cv.shape(rrect(cx - 0.100, 0.885, cx + 0.100, 0.945, 0.014), '#d8dfe6', bevel=0.018, gloss=0.6, shadow=0.35)
    cv.shape(rrect(cx - 0.050, 0.935, cx + 0.050, 1.05, 0.006), '#e8922c', bevel=0.014, gloss=0.5, shadow=0.35)

    # the seam they work on: from the top down over the left side; gold stitches where they were
    def on(y, k):
        """a point of the seam number k at height y"""
        p = k * math.pi / ng - 0.10
        return cx + float(np.interp(y, yy, ww)) * math.sin(p), y
    for k, ya, yb in ((-2, 0.105, 0.270), (2, 0.105, 0.245)):
        S = [on(y, k) for y in np.linspace(ya, yb, 24)]
        for i in range(0, 23, 2):
            cv.over('#7c1a14', line([S[i], S[i + 1]], 0.013))
    a1 = on(0.325, -2)
    sewer(cv, a1[0] + 0.006, a1[1] - 0.022, 0.275, -50, '#d23a2c', d=-1, step_=0.4)
    a2 = on(0.275, 2)
    sewer(cv, a2[0] + 0.004, a2[1] - 0.022, 0.250, 46, '#1f86a8', d=1, step_=1.9)
    return fin(cv, 'copper')


@reg
def fb4_cloudport_ferry_terminus():
    """a ferry from orbit hangs in the cradle of the mooring mast; clouds of gold below"""
    cv = Canvas(7192)
    sky2(cv, '#d8902c', '#ffd878', '#fff0bc', 0.40, 0.90)
    cv.add('#fff6d8', np.clip(1 - np.hypot(XN - 0.12, (YN - 0.44) * 1.3) / 0.60, 0, 1) ** 2 * 0.65)
    clouds(cv, 0.690, 0.90, '#fffbe4', '#eab04c', '#f8d888', 31, r0=0.045, r1=0.075, amp=0.020)
    clouds(cv, 0.800, 1.10, '#ffefb4', '#c0701c', '#e8a848', 33, r0=0.070, r1=0.120, amp=0.025)
    # the belly of the envelope
    ex, ey, rx, ry = 0.560, -0.090, 0.640, 0.325
    dx, dy = (XN - ex) / rx, (YN - ey) / ry
    d2 = dx * dx + dy * dy
    m = np.clip((1 - np.sqrt(d2)) * ry * U / 1.3 + 0.5, 0, 1).astype(np.float32)
    dz = np.sqrt(np.clip(1 - d2, 0, 1))
    ph = np.arctan2(dx, np.maximum(dz, 1e-3))
    g = ph * 7 / math.pi + 0.5
    f = (g - np.floor(g)) * 2 - 1
    l = np.clip(-0.50 * np.sin(ph + 0.35 * f) + 0.62 * dz - 0.10 * dy + 0.22, 0, 1)
    white = (np.floor(g) % 2) == 0
    col = np.where(white[..., None], C('#fff8ec'), C('#e85a2a')) * (0.36 + 0.70 * l)[..., None] + C('#ffb040') * (np.clip(dy - 0.45, 0, 1) * 0.45)[..., None]
    col = col * (1 - 0.35 * np.clip(1 - (1 - np.abs(f)) / 0.07, 0, 1))[..., None]
    cv.over('#3a1c08', np.clip(blur(m, 0.005) * 2.2, 0, 1) * 0.65)
    cv.over(np.clip(col, 0, 1).astype(np.float32), m)
    cam = Cam((-1.9, -8.6, 1.55), yaw=11.0, pitch=-4.5, f=1.23, c=(0.455, 0.53))
    r = R3(cam, sun=(-0.60, -0.48, 0.64), amb=0.44, dif=0.92, skyc=(1.0, 0.92, 0.78), gndc=(1.20, 0.92, 0.52))
    # mast and cradle
    st, dk = '#f4f7f9', '#b4bec8'
    c = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    z1, z0 = 4.0, 1.42
    B = lambda z: 0.36 + 0.20 * (z - z0) / (z1 - z0)
    for i in range(4):
        a, b = c[i], c[(i + 1) % 4]
        zs = np.linspace(z0, z1, 4)
        for p, q in zip(zs[:-1], zs[1:]):
            r.beam((a[0] * B(p), a[1] * B(p), p), (a[0] * B(q), a[1] * B(q), q), 0.15, st)
            if i % 2 == 0:
                r.beam((a[0] * B(p), a[1] * B(p), p), (b[0] * B(q), b[1] * B(q), q), 0.085, dk)
                r.beam((b[0] * B(p), b[1] * B(p), p), (a[0] * B(q), a[1] * B(q), q), 0.085, dk)
            r.beam((a[0] * B(q), a[1] * B(q), q), (b[0] * B(q), b[1] * B(q), q), 0.10, st)
    r.box(-0.62, 0.62, -0.42, 0.42, z0 - 0.10, z0 + 0.12, '#e8922c')
    r.box(-1.15, 1.15, -0.16, 0.16, z0 - 0.24, z0 - 0.08, st)
    for x in (-1.0, 1.0):                            # the two claws
        for y in (-0.30, 0.30):
            r.beam((x, 0, z0 - 0.16), (x, y, z0 - 0.42), 0.12, st)
            r.beam((x, y, z0 - 0.42), (x, y * 0.35, z0 - 0.76), 0.12, st)
    # the ferry: a lifting body
    us = np.array([0, 0.03, 0.08, 0.16, 0.26, 0.38, 0.52, 0.66, 0.80, 0.92, 1.0])
    half = np.array([0.03, 0.20, 0.36, 0.54, 0.70, 0.84, 0.97, 1.08, 1.16, 1.18, 1.14])
    top = np.array([0.02, 0.13, 0.24, 0.38, 0.52, 0.60, 0.62, 0.60, 0.55, 0.48, 0.42])
    bot = np.array([0.02, 0.09, 0.14, 0.19, 0.22, 0.24, 0.24, 0.23, 0.20, 0.15, 0.10])
    L = 4.7
    vs = np.radians(np.linspace(360, 0, 29))

    def hull(u, v):
        a, b, e = np.interp(u, us, half), np.interp(u, us, top), np.interp(u, us, bot)
        cs, sn = math.cos(v), math.sin(v)
        y = a * math.copysign(abs(cs) ** 0.80, cs)
        z = b * abs(sn) ** 1.10 if sn >= 0 else -e * abs(sn) ** 0.65
        return (u - 0.5) * L, y, z

    def paint_(p):
        k = np.clip((p[:, 2] - 0.02) / 0.02 + 0.5, 0, 1)
        c_ = lerp3('#2b2d36', '#fbfaf6', k)
        st_ = np.clip(1 - np.abs(p[:, 2] - 0.085) / 0.045, 0, 1)
        c_ = lerp3(c_, '#e2582a', np.clip(st_ * 2, 0, 1))
        nose = np.clip((-L * 0.5 + 0.34 - p[:, 0]) / 0.03 + 0.5, 0, 1)
        return lerp3(c_, '#33343c', nose)
    with r.at(0, 0, 0.12, yaw=0, roll=0):
        r.surf(hull, np.r_[us[:3], np.linspace(0.12, 1.0, 13)], vs, pcol=paint_, two=False, spec=0.45)
        r.face([hull(1.0, v) for v in vs[:-1]], '#4a4e58', (1, 0, 0))
        for sy in (-1, 1):                           # the wings, flat, with an orange edge
            r.face([(0.10, sy * 1.00, 0.10), (1.62, sy * 1.90, 0.06), (2.08, sy * 1.90, 0.06), (2.28, sy * 1.05, 0.10)], '#fbfaf6', (0, 0, 1), two=True, spec=0.3)
            r.face([(1.62, sy * 1.90, 0.065), (2.08, sy * 1.90, 0.065), (2.14, sy * 1.66, 0.075), (1.21, sy * 1.66, 0.075)], '#e2582a', (0, 0, 1), two=True, spec=0.3)
        for y in (-0.06, 0.06):                      # one tall fin
            r.face([(1.30, y, 0.50), (2.36, y, 0.42), (2.74, y, 1.62), (2.22, y, 1.62)], '#fbfaf6', (0, -1, 0), two=True, spec=0.3, cast=False)
            r.face([(2.02, y * 1.05, 1.32), (2.645, y * 1.05, 1.32), (2.74, y * 1.05, 1.625), (2.22, y * 1.05, 1.625)], '#e2582a', (0, -1, 0), two=True, spec=0.3, cast=False)
        for y in (-0.55, 0.0, 0.55):                 # engines
            r.cyl((2.28, y, 0.12), (2.62, y, 0.12), 0.16, 0.24, '#6a7280', n=18, inside='#ff9a3c')
        P1 = [r.w(hull(u, math.radians(v))) for u, v in ((0.175, 128), (0.268, 118), (0.300, 158), (0.215, 162))]
        P0 = [r.w(hull(u, math.radians(v))) for u, v in ((0.165, 88), (0.262, 88), (0.268, 114), (0.175, 124))]
        P3 = [[r.w(hull(u, math.radians(v))) for u, v in ((u0, 143), (u0 + 0.045, 143), (u0 + 0.045, 160), (u0, 160))] for u0 in (0.42, 0.52, 0.62)]
    r.draw(cv, ol=0.75)
    # the windows are on the side that looks at us
    for P in (P0, P1):
        w = poly(cam.pts(P))
        cv.shape(w, vgrad('#7fe0ff', '#123a5c', cam(*P[1])[1] - 0.01, cam(*P[3])[1] + 0.01), bevel=0.008, gloss=0.9, shadow=0, outline=0.6)
    for P in P3:
        cv.shape(poly(cam.pts(P)), '#ffd870', bevel=0.005, gloss=0.5, shadow=0, outline=0.5)
    for x in (-1.0, 1.0):                            # the coils that hold it glow
        u, v = cam(x, -0.12, z0 - 0.74)
        cv.glow(ell(u, v, 0.022, 0.011), '#3ac0ff', 0.022, 1.3)
        cv.over('#dcfaff', ell(u, v, 0.022, 0.010))
    return fin(cv, 'copper')


def chain(cv, a, b, n, w, col='#8a7a5c', hi='#fff0c0'):
    """a chain of n links from a to b"""
    an = math.degrees(math.atan2(b[0] - a[0], b[1] - a[1]))
    L = math.hypot(b[0] - a[0], b[1] - a[1]) / n
    for i in range(n):
        f = (i + 0.5) / n
        x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
        m = ring(x, y, w, L * 0.60, w * 0.75) if i % 2 == 0 else rrect(x - w * 0.42, y - L * 0.66, x + w * 0.42, y + L * 0.66, w * 0.4)
        cv.shape(rot(m, an, x, y), hi if i % 2 == 0 else col, bevel=0.45 * w, gloss=0.6, shadow=0.3, outline=0.6, ow=0.005)


@reg
def fb4_cytherean_aerobiology_vats():
    """glass bowls full of violet-black life hang on chains in the open clouds"""
    cv = Canvas(7193)
    sky2(cv, '#d89a24', '#ffd45a', '#fff0b0', 0.45, 0.95)
    cv.add('#fffbe0', np.clip(1 - np.hypot(XN - 0.15, YN - 0.15) / 0.70, 0, 1) ** 2 * 0.55)
    clouds(cv, 0.50, 0.75, '#fff8d8', '#ecb850', '#f8dc90', 41, r0=0.050, r1=0.085, amp=0.04)
    clouds(cv, 0.68, 1.10, '#fff0b4', '#cc8422', '#eab650', 42, r0=0.080, r1=0.135, amp=0.03)

    def bowl(x, y, r, seed, lvl=0.05, ch=0.5):
        rng = np.random.default_rng(930 + seed)
        ry = r * 0.95
        top = y - ry * 0.80                          # height of the mouth
        mw = r * 0.62
        hk = (x, ch)
        for d in (-1, 1):                            # chains to a hook
            chain(cv, (hk[0] + d * 0.012, hk[1]), (x + d * mw * 1.02, top), max(4, int((top - hk[1]) / (r * 0.24))), r * 0.070)
        chain(cv, (x, -0.06), hk, max(2, int((hk[1] + 0.06) / (r * 0.26)) | 1), r * 0.080)
        cv.shape(ring(hk[0], hk[1], r * 0.13, r * 0.13, r * 0.075), '#e8c878', bevel=0.02 * r / 0.2, gloss=0.7, shadow=0.3, outline=0.6)
        ball = ell(x, y, r, ry) * np.clip((YN - top) * U, 0, 1)
        cv.mul(np.clip(blur(shift(ball, 0.10 * r, 0.12 * r), 0.09 * r) - ball, 0, 1), 0.35)
        cv.over('#4a2a08', np.clip(blur(ball, 0.005) * 2.2, 0, 1) * 0.60)
        cv.over('#fff2c0', ball * 0.35)
        dx, dy = (XN - x) / r, (YN - y) / ry
        q = np.clip(np.sqrt(dx * dx + dy * dy), 0, 1)
        inn = ell(x, y, r * 0.93, ry * 0.93)
        ly = y - lvl * r
        liq = inn * np.clip((YN - ly) * U, 0, 1)
        cv.over(rgrad(x - 0.25 * r, y + 0.1 * r, 1.25 * r, '#c070ff', '#3a0e78', 0.9), liq * 0.94)
        # the culture: lobes that grow upwards, nearly black, with a violet rim
        for i in range(12):
            a = rng.uniform(-0.80, 0.80)
            bx = x + a * r * 0.80
            by = y + math.sqrt(max(0.05, 0.80 - a * a * 0.62)) * ry * 0.92
            hh = rng.uniform(0.55, 1.02) * r * (1 - 0.35 * abs(a))
            ln = rng.uniform(-0.18, 0.18) * r
            P = [(bx, by), (bx + 0.5 * ln, by - 0.45 * hh), (bx + ln, by - hh)]
            t = KP.tube(P, [0.30 * r, 0.26 * r, 0.17 * r]) * np.clip(liq * 2, 0, 1)
            cv.over('#d090ff', np.clip(t - shift(t, 0.022 * r / 0.2, 0.018 * r / 0.2), 0, 1) * 0.9)
            cv.over('#1c0830', shift(t, 0.012 * r / 0.2, 0.008 * r / 0.2) * t)
            for k in range(3):
                f = rng.uniform(0.25, 0.95)
                cv.over('#b070f0', ell(bx + ln * f + rng.uniform(-0.05, 0.05) * r, by - hh * f, 0.030 * r) * t)
        cv.over('#e4b8ff', ell(x, ly, r * 0.93 * math.sqrt(max(0, 1 - lvl * lvl)), r * 0.085) * inn * 0.95)
        cv.over('#9a50e0', ell(x, ly + 0.012 * r, r * 0.80, r * 0.052) * inn * 0.8)
        for i in range(8):
            u, v, w = x + rng.uniform(-0.7, 0.7) * r, rng.uniform(ly + 0.10 * r, y + 0.55 * r), rng.uniform(0.022, 0.05) * r
            cv.over('#f0d8ff', ring(u, v, w, w, max(0.0045, 0.018 * r)) * liq)
        # glass: rim light, window, mouth
        cv.add('#ffffff', ball * np.clip((q - 0.86) / 0.14, 0, 1) ** 1.5 * 0.55)
        hl = KP.tube([(x - 0.72 * r, y + 0.10 * r), (x - 0.70 * r, y - 0.28 * r), (x - 0.46 * r, y - 0.58 * r)], [0.05 * r, 0.13 * r, 0.05 * r])
        cv.add('#ffffff', blur(hl, 0.003) * 0.85)
        cv.add('#ffffff', blur(ell(x + 0.52 * r, y + 0.52 * r, 0.12 * r, 0.05 * r), 0.004) * 0.5)
        cv.shape(ring(x, top, mw * 1.03, r * 0.115, r * 0.085), '#e8c878', bevel=0.012, gloss=0.8, shadow=0.25, outline=0.6)
    bowl(0.185, 0.400, 0.112, 1, ch=0.170)
    bowl(0.815, 0.330, 0.092, 2, ch=0.140)
    bowl(0.560, 0.655, 0.240, 3, ch=0.215)
    clouds(cv, 0.905, 1.10, '#fff0b8', '#cc8422', '#eab650', 44, r0=0.05, r1=0.08, amp=0.02, x1=0.42)
    return fin(cv, 'copper')


@reg
def fb4_superrotation_wind_farm():
    """turbines hang from a cable like washing in the endless wind"""
    cv = Canvas(7194)
    sky2(cv, '#a8420e', '#f08a24', '#ffd478', 0.50, 1.0)
    cv.add('#fff0b0', np.clip(1 - np.hypot(XN - 0.86, (YN - 0.80) * 1.2) / 0.62, 0, 1) ** 2 * 0.60)
    n = samp(tile(1.8, 520), XN * 0.22 + 0.2, YN * 1.5)                          # bands of cloud drawn out by the wind
    cv.over('#ffc060', np.clip(n * 0.75, 0, 1) * 0.55)
    cv.over('#8a2e08', np.clip(-n * 0.70 - 0.05, 0, 1) * 0.50)
    clouds(cv, 0.880, 1.10, '#ffe8b0', '#c8641a', '#eca04a', 51, r0=0.050, r1=0.085, amp=0.015)
    rng = np.random.default_rng(94)

    def wind(k, y0, y1, a, col='#fff0cc'):
        for _ in range(k):
            y = rng.uniform(y0, y1)
            x = rng.uniform(-0.25, 0.75)
            l = rng.uniform(0.30, 0.62)
            b = rng.uniform(-0.022, 0.022)
            w = rng.uniform(0.007, 0.013)
            cv.over(col, KP.tube([(x, y), (x + 0.33 * l, y + b), (x + 0.66 * l, y + 0.4 * b), (x + l, y - 0.6 * b)], [0.002, w, w * 0.9, 0.002]) * a)
    wind(9, 0.10, 0.90, 0.55)
    cam = Cam((0.0, -8.6, -0.55), yaw=8.0, pitch=6.0, f=1.30, c=(0.5, 0.52))
    T = [(0.02, 0.0), (3.30, 4.2), (6.75, 9.0), (10.9, 15.0)]
    zc = 2.15
    for i in (3, 2, 1, 0):
        x, y = T[i]
        r = R3(cam, sun=(-0.60, -0.62, 0.50), amb=0.48, dif=0.86, skyc=(1.08, 0.92, 0.80), gndc=(1.20, 0.80, 0.50))
        if i == 3:                                   # the cable, sagging a little between the machines
            P = []
            ks = [(-2.7, -3.5), *T, (17.0, 24.0)]
            for (xa, ya), (xb, yb) in zip(ks[:-1], ks[1:]):
                for f in np.linspace(0, 1, 7)[:-1]:
                    P.append((xa + (xb - xa) * f, ya + (yb - ya) * f, zc - 0.32 * 4 * f * (1 - f)))
            for a, b in zip(P[:-1], P[1:]):
                r.cyl(a, b, 0.055, None, '#3a2418', n=8, caps='', cast=False)
        r.box(x - 0.22, x + 0.22, y - 0.16, y + 0.16, zc - 0.16, zc + 0.16, '#4a5058')
        r.cyl((x, y, zc), (x, y, 0.20), 0.105, 0.125, '#f4f2ee', n=16)
        with r.at(x, y, 0, yaw=-20):
            r.cyl((0, 0.95, 0), (0, -0.42, 0), 0.22, 0.27, '#fbfaf6', n=24)
            r.ball((0, 0.95, 0), 0.22, '#fbfaf6')
            r.ball((0, -0.42, 0), 0.27, '#e8562a')
            a0 = (62, 26, 88, 45)[i]
            for k in range(3):
                with r.at(0, -0.50, 0, roll=a0 + 120 * k):
                    Lb = 1.88
                    prof = [(0.12, 0.13), (0.40, 0.320), (0.90, 0.250), (1.45, 0.160), (Lb, 0.060)]
                    for (za, wa), (zb, wb) in zip(prof[:-1], prof[1:]):
                        c = '#ffffff'
                        r.face([(-wa * 0.35, 0.03, za), (wa * 0.05, -0.05, za), (wb * 0.05, -0.05, zb), (-wb * 0.35, 0.03, zb)], c, (-0.55, -0.83, 0), two=True, spec=0.4)
                        r.face([(wa * 0.05, -0.05, za), (wa, 0.05, za), (wb, 0.05, zb), (wb * 0.05, -0.05, zb)], c, (0.28, -0.96, 0), two=True, spec=0.4)
                    r.face([(-0.050, 0.02, 1.50), (0.155, 0.03, 1.50), (0.060, 0.03, Lb), (-0.021, 0.02, Lb)], '#e8562a', (0, -1, 0), two=True, spec=0.3)
        hz = ('#f0a040', 9 + 0.0, 26.0, 0.62)
        r.draw(cv, ol=0.70, haze=hz)
        u, v = cam(x, y, 0)
        s = cam.size(x, y, 0)
        if i < 3:                                    # it turns: thin arcs behind the tips
            for k in range(3):
                a = -(a0 + 120 * k) + 90
                m = arc(u, v, 1.86 * s * 0.96, 1.86 * s, -a + 4, -a + 34, 0.0075)
                cv.over('#fff4d8', blur(m, 0.002) * (0.60 if i == 0 else 0.45))
    wind(5, 0.30, 0.92, 0.75, '#fff8e4')
    return fin(cv, 'copper')


@reg
def fb4_venus_carbon_disassembly():
    """carbon dioxide comes apart: the black atom falls into the honeycomb, and the sheet ends in a diamond"""
    cv = Canvas(7195)
    cv.fill(rgrad(0.42, 0.40, 0.85, '#ffc250', '#8a3c08', 0.85))
    n1 = samp(tile(1.6, 530), XN * 0.6, YN * 0.6)
    cv.img = np.clip(cv.img * (1 + 0.07 * n1[..., None]), 0, 1).astype(np.float32)
    cam = Cam((0.14, -7.4, 4.1), yaw=0, pitch=-26.0, f=1.42, c=(0.50, 0.535))
    r = R3(cam, sun=(-0.52, -0.50, 0.70), amb=0.44, dif=0.95, skyc=(1.05, 0.95, 0.85), gndc=(1.20, 0.80, 0.45))
    b = 0.46
    A = set()
    for i in range(-6, 5):                           # corners of the honeycomb
        for j in range(-4, 4):
            ox, oy = b * 1.5 * i, b * math.sqrt(3) * (j + 0.5 * (i % 2))
            for k in range(6):
                a = math.radians(60 * k)
                A.add((round(ox + b * math.cos(a), 3), round(oy + b * math.sin(a), 3)))
    A = [p for p in A if -2.10 < p[0] < 1.10 and -1.45 < p[1] + 0.10 * p[0] < 1.45]
    hole = min(A, key=lambda p: math.hypot(p[0] + 0.98, p[1] + 0.42))
    A = [p for p in A if p != hole]
    pts = [np.array([x, y, 0.0]) for x, y in A]
    for i, p in enumerate(pts):
        r.ball(p, 0.165, '#3c3b46', spec=0.9)
        for q in pts[:i]:
            if np.linalg.norm(p - q) < b * 1.08:
                r.cyl(p, q, 0.058, None, '#77727c', n=10, caps='', spec=0.6)
    for p in pts:                                    # waiting bonds round the empty place
        q = np.array([hole[0], hole[1], 0.0])
        if np.linalg.norm(p - q) < b * 1.08:
            r.cyl(p, p + (q - p) * 0.58, 0.060, None, '#ffe28a', n=10, caps='b', emit=0.8)
    # the diamond at the end of the sheet: a brilliant that stands on its point
    dx_, dy_, dz_, R = 1.56, -0.12, 0.02, 0.88
    n8 = 8
    ang = [2 * math.pi * k / n8 + 0.2 for k in range(n8)]
    g0 = [(R * math.cos(a), R * math.sin(a), 0.98) for a in ang]
    tb = [(0.56 * R * math.cos(a + math.pi / n8), 0.56 * R * math.sin(a + math.pi / n8), 1.36) for a in ang]
    tint = ['#f8ffff', '#9fe4f8', '#dff8ff', '#6fc4ea', '#ffffff', '#b8ecfa', '#e8fbff', '#84d0f0']
    with r.at(dx_, dy_, dz_, roll=8):
        r.face(tb, '#f4fdff', (0, 0, 1), emit=0.35, spec=0.9)
        for k in range(n8):
            k1 = (k + 1) % n8
            am = (ang[k] + ang[k] + 2 * math.pi / n8) / 2
            r.face([g0[k], g0[k1], tb[k]], tint[k], (math.cos(am), math.sin(am), 1.1), emit=0.45, spec=0.9)
            r.face([tb[k], tb[k1], g0[k1]], tint[(k + 3) % 8], (math.cos(am + 0.4), math.sin(am + 0.4), 1.5), emit=0.45, spec=0.9)
            mid = [(g0[k][q] + g0[k1][q]) / 2 for q in range(3)]
            r.face([g0[k], mid, (0, 0, 0)], tint[(2 * k + 1) % 8], (math.cos(am - 0.2), math.sin(am - 0.2), -0.75), emit=0.42, spec=0.9)
            r.face([mid, g0[k1], (0, 0, 0)], tint[(2 * k + 4) % 8], (math.cos(am + 0.2), math.sin(am + 0.2), -0.75), emit=0.42, spec=0.9)
    # soft shadow of the sheet on the table of light
    gx, gy, t, ok = cam.plane(-0.62)
    cv.mul(blur((np.clip((1.45 - np.abs(gy)) / 0.4, 0, 1) * np.clip((gx + 2.5) / 0.4, 0, 1) * np.clip((2.9 - gx) / 0.4, 0, 1) * ok).astype(np.float32), 0.014), 0.34)
    r.draw(cv, ol=0.70)
    # the molecule
    c0 = cam(hole[0], hole[1], 0.0)
    X1, Y1 = 0.310, 0.385
    cv.over('#fff6d0', union(*[ell(X1 + (c0[0] - X1) * f, Y1 + (c0[1] - Y1) * f, 0.0085) for f in np.linspace(0.38, 0.90, 5)]))
    tr = poly([(X1 - 0.050, Y1 - 0.01), (X1 + 0.050, Y1 - 0.01), (X1 + 0.030, Y1 - 0.20), (X1 - 0.030, Y1 - 0.20)])
    cv.add('#fff0c0', blur(tr, 0.012) * np.clip((YN - Y1 + 0.20) / 0.20, 0, 1) * 0.45)
    for d, x, y in ((-1, 0.150, 0.235), (1, 0.500, 0.215)):                    # the two red ones fly off
        for k in (-0.030, 0.0, 0.030):
            cv.over('#fff0c8', KP.tube([(x - d * 0.060, y + 0.045 + k * 0.9), (x - d * 0.150, y + 0.085 + k * 0.5)], [0.013, 0.003]) * 0.8)
        orb(cv, x, y, 0.088, '#ee2c1c', amb=0.34, spec=0.9, rim=0.4, ol=0.6, rimc='#ffc890', under='#ff9a50')
    orb(cv, X1, Y1, 0.106, '#34323c', amb=0.42, spec=1.0, rim=0.6, ol=0.6, rimc='#ffd8a0', under='#c88a50')
    for d, x, y in ((-1, 0.224, 0.308), (1, 0.410, 0.302)):                    # the bonds snap
        st = star(x, y, 0.042, 6, 0.36, 0.3)
        cv.glow(st, '#fff0a0', 0.025, 1.0)
        cv.over('#ffffff', st)
    cv.glow(ell(c0[0], c0[1], 0.022, 0.014), '#ffe070', 0.026, 1.1)
    for x, y, q in ((0.775, 0.505, 0.075), (0.905, 0.560, 0.045), (0.700, 0.585, 0.040)):
        for a in (0, 90):
            cv.add('#ffffff', blur(rot(ell(x, y, q, 0.0055), a, x, y), 0.0018))
    return fin(cv, 'copper')


@reg
def fb7_venus_solar_cracking():
    """a ring of mirrors above the clouds; all their light meets on the head of one tower"""
    cv = Canvas(7196)
    sky2(cv, '#c8780e', '#ffc848', '#fff2b8', 0.42, 0.85)
    sx, sy = 0.150, 0.120
    d = np.hypot(XN - sx, YN - sy)
    cv.add('#fff8d8', np.clip(np.exp(-d / 0.20) * 1.1, 0, 1))
    cv.over('#ffffff', ell(sx, sy, 0.062, soft=2.0))
    for a in range(0, 180, 30):
        cv.add('#fffbe6', blur(rot(ell(sx, sy, 0.26, 0.0055), a + 8, sx, sy), 0.003) * 0.65)
    clouds(cv, 0.500, 0.78, '#fffbe4', '#ecb44c', '#f8d888', 61, r0=0.045, r1=0.075, amp=0.020)
    clouds(cv, 0.700, 1.10, '#fff0b8', '#c87a1c', '#eab04c', 62, r0=0.075, r1=0.125, amp=0.025)
    cam = Cam((0.0, -9.2, 4.6), yaw=0, pitch=-20.5, f=1.42, c=(0.52, 0.47))
    r = R3(cam, sun=(-0.50, -0.16, 0.86), amb=0.46, dif=0.92, skyc=(1.05, 0.98, 0.82), gndc=(1.20, 0.90, 0.48))
    r.cyl((0, 0, -0.42), (0, 0, 0.0), 2.35, 2.75, '#a8622a', n=60, cap='#d8a058')
    r.hoop((0, 0, 0.02), (0, 0, 1), 2.86, 2.62, 0.16, '#fff4dc', n=64)
    r.cyl((0, 0, 0.0), (0, 0, 0.10), 1.16, None, '#8a5228', n=44, cap='#e8bc78')
    zr = 2.80
    foc = np.array([0.0, 0.0, zr])
    Ls = r.L
    M = []
    for i in range(14):                              # each mirror looks half way between the sun and the tower
        a = 2 * math.pi * i / 14 + 0.12
        p = np.array([2.10 * math.cos(a), 2.10 * math.sin(a), 0.62])
        nm = _n(_n(foc - p) + Ls * 0.9)
        u = _n(np.cross((0, 0, 1.0), nm))
        v = np.cross(nm, u)
        w, h = 0.42, 0.37
        r.beam((p[0], p[1], 0.0), tuple(p - nm * 0.05), 0.10, '#6a4a34')
        Q = [p + u * w * i1 + v * h * j1 for i1, j1 in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        r.face(Q, '#fff6d8', nm, emit=0.75, spec=0.9)
        r.face([q - nm * 0.06 for q in Q], '#5a4438', -nm, spec=0.3)
        for a1, b1 in zip(Q, Q[1:] + Q[:1]):
            r.beam(a1, b1, 0.055, '#c87a28')
        M.append((p, Q, nm))
    r.cyl((0, 0, 0.1), (0, 0, zr - 0.42), 0.34, 0.22, '#fdf8ee', n=28)                       # the tower
    for z in (0.75, 1.45, 2.10):
        q = 0.34 - 0.12 * z / 2.4
        r.hoop((0, 0, z), (0, 0, 1), q + 0.07, q, 0.12, '#e2582a', n=28)
    r.cyl((0, 0, zr - 0.44), (0, 0, zr - 0.34), 0.40, None, '#8a5228', n=28)
    r.cyl((0, 0, zr - 0.34), (0, 0, zr + 0.34), 0.30, None, '#fffdf0', n=28, emit=1.0, cast=False)
    r.cyl((0, 0, zr + 0.34), (0, 0, zr + 0.52), 0.42, 0.20, '#8a5228', n=28)
    r.lamps.append(((0, -0.9, zr), '#fff0b0', 0.9, 1.4))
    r.draw(cv, ol=0.62)
    co = lambda q, z, a0, a1: cam.pts([(q * math.cos(a), q * math.sin(a), z) for a in np.linspace(math.radians(a0), math.radians(a1), 40)])
    tp = poly(co(2.855, 0.10, 178, 362) + co(2.625, 0.10, 362, 178))
    cv.over(hgrad('#fff6e0', '#e8cc9c', 0.1, 1.0), tp * 0.92)
    f0 = cam(*foc)
    for p, Q, nm in sorted(M, key=lambda q: -q[0][1]):                         # the beams
        P = cam.pts([tuple(q) for q in Q])
        cen = cam(*p)
        dx, dy = f0[0] - cen[0], f0[1] - cen[1]
        L = math.hypot(dx, dy)
        nx, ny = -dy / L, dx / L
        ex = [q[0] * nx + q[1] * ny for q in P]
        a, b = P[int(np.argmin(ex))], P[int(np.argmax(ex))]
        bm = poly([a, b, (f0[0] + nx * 0.018, f0[1] + ny * 0.018), (f0[0] - nx * 0.018, f0[1] - ny * 0.018)])
        t = np.clip(((XN - cen[0]) * dx + (YN - cen[1]) * dy) / (L * L), 0, 1)
        cv.add('#fff0a8', blur(bm, 0.003) * (0.10 + 0.34 * t ** 1.2))
        cv.over('#ffffff', poly(P) * (0.55 if nm @ _n(cam.e - p) > 0 else 0))
    g = rrect(f0[0] - 0.040, f0[1] - 0.046, f0[0] + 0.040, f0[1] + 0.046, 0.016)
    cv.glow(g, '#ffe27a', 0.10, 1.4)
    cv.glow(g, '#fff6d0', 0.040, 1.3)
    cv.over('#ffffff', g)
    for a, q in ((0, 0.20), (90, 0.17), (45, 0.10), (135, 0.10)):
        cv.add('#ffffff', blur(rot(ell(f0[0], f0[1], q, 0.0065), a, f0[0], f0[1]), 0.0028))
    return fin(cv, 'copper', vig=0.15)


@reg
def fb7_venus_acid_reactor_halls():
    """a white vessel in green acid: where it cracks, gold closes the wound"""
    cv = Canvas(7197)
    cv.fill(vgrad('#04150e', '#0c3018', 0.0, 0.8))
    cv.add('#2aa83c', np.clip(1 - np.hypot((XN - 0.5) * 0.9, (YN - 0.80) * 1.2) / 0.60, 0, 1) ** 1.6 * 0.50)
    for x in (0.02, 0.20, 0.80, 0.98):               # pillars of the hall
        cv.shape(rect(x - 0.040, -0.05, x + 0.040, 0.70), hgrad('#1f4a34', '#0a1c14', x - 0.04, x + 0.04), bevel=0.014, gloss=0.2, shadow=0.3, outline=0.3)
    cv.shape(rect(-0.3, -0.05, 1.3, 0.050), '#16382a', bevel=0.012, gloss=0.2, shadow=0.4)
    cam = Cam((0, -8.2, 2.35), yaw=0, pitch=-5.5, f=1.42, c=(0.5, 0.50))
    zl = 0.42                                        # level of the acid
    gx, gy, t, ok = cam.plane(zl)
    w1 = blur(samp(tile(1.9, 540), gx * 0.20, gy * 0.42), 0.006)
    w2 = blur(samp(tile(1.6, 541), gx * 0.30 + 0.2, gy * 0.9), 0.003)
    pool = (np.clip((6.0 - gy) / 0.5, 0, 1) * ok).astype(np.float32)
    ds = np.hypot(gx, gy)
    rip = np.sin(ds * 10.5 + 0.8 * w1) * np.exp(-np.clip(ds - 1.5, 0, 9) / 1.5) * np.clip(1.4 - t / 14, 0.2, 1)
    ac = stops(np.clip(0.30 + 0.15 * w1 + 0.07 * w2 + 0.20 * rip + 0.34 * np.exp(-((ds - 1.6) / 0.9) ** 2), 0, 1), [(0, '#06401a'), (0.30, '#128428'), (0.55, '#3fc42c'), (0.80, '#a8f040'), (1, '#f6ffb0')])
    cv.over(np.clip(ac, 0, 1).astype(np.float32), pool)
    r = R3(cam, sun=(-0.56, -0.60, 0.57), amb=0.50, dif=0.86, sunc=(1.05, 1.03, 0.98), skyc=(0.86, 1.02, 1.0), gndc=(0.62, 1.22, 0.55))
    prof = [(0.0, 0.92), (0.30, 1.20), (0.62, 1.42), (0.98, 1.56), (1.36, 1.62), (1.74, 1.58), (2.10, 1.46), (2.42, 1.27), (2.68, 1.04), (2.86, 0.82), (2.98, 0.70)]
    Rz = lambda z: float(np.interp(z, [p[0] for p in prof], [p[1] for p in prof]))
    zz = np.linspace(0, 2.98, 22)
    zz_r = np.convolve(np.pad([Rz(z) for z in zz], 1, 'edge'), [0.25, 0.5, 0.25], 'valid')
    for (za, zb), (ra, rb) in zip(zip(zz[:-1], zz[1:]), zip(zz_r[:-1], zz_r[1:])):
        r.cyl((0, 0, za), (0, 0, zb), float(ra), float(rb), '#f2f0ea', n=56, caps='', spec=0.5)
    r.hoop((0, 0, 3.02), (0, 0, 1), 0.88, 0.40, 0.17, '#dfe4e4', n=44, spec=0.5)
    r.cyl((0, 0, 3.08), (0, 0, 3.24), 0.78, 0.66, '#f7f6f2', n=44, spec=0.5)
    for i in range(10):
        a = 2 * math.pi * i / 10
        r.cyl((0.80 * math.cos(a), 0.80 * math.sin(a), 3.08), (0.80 * math.cos(a), 0.80 * math.sin(a), 3.17), 0.055, None, '#d89a34', n=10)
    r.pipe([(0, 0, 3.2), (0, 0, 3.72), (-2.2, 0.3, 3.72), (-2.9, 0.4, 3.72)], 0.20, '#e8e6e0', n=20)
    r.pipe([(1.30, 0, 1.9), (2.10, 0.1, 2.25), (2.10, 0.1, 5.0)], 0.17, '#e8e6e0', n=20)
    for p, q in (((-1.25, 0.17, 3.72), (-1.10, 0.15, 3.72)), ((2.10, 0.1, 3.0), (2.10, 0.1, 3.16))):
        r.cyl(p, q, 0.29 if p[2] > 3.5 else 0.26, None, '#d89a34', n=20)
    r.lamps += [((-1.6, -2.4, 0.3), '#5cff3a', 0.55, 1.5), ((1.8, -2.0, 0.3), '#5cff3a', 0.45, 1.5)]
    foot = 1 - np.clip((YN - (cam(0, -Rz(zl), zl)[1] - (1 - np.sqrt(np.clip(1 - ((XN - 0.5) / (Rz(zl) * cam.size(0, 0, zl))) ** 2, 0, 1))) * Rz(zl) * cam.size(0, 0, zl) * 0.26)) * U / 1.5 + 0.5, 0, 1)
    r.draw(cv, m=foot.astype(np.float32), ol=0.7)
    # the mended cracks: gold, raised, still glowing at their ends
    zr_ = lambda z: float(np.interp(z, zz, zz_r))
    P3 = lambda th, z: (zr_(z) * 1.006 * math.sin(math.radians(th)), -zr_(z) * 1.006 * math.cos(math.radians(th)), z)
    N = {'a': (-6, 1.62), 'b': (-20, 1.98), 'c': (-13, 2.36), 'd': (-30, 2.72), 'e': (-44, 1.74), 'f': (-60, 1.98), 'g': (-24, 1.30), 'h': (-40, 0.98), 'i': (-34, 0.66), 'j': (14, 1.36), 'k': (8, 0.98), 'l': (20, 0.62),
         'm': (32, 1.58), 'n': (48, 1.34), 'o': (62, 1.50), 'p': (28, 2.00), 'q': (42, 2.36), 'r': (30, 2.70), 's': (10, 2.10), 't': (2, 2.76)}
    E = [('a', 'b', 24), ('b', 'c', 20), ('c', 'd', 15), ('b', 'e', 17), ('e', 'f', 12), ('a', 'g', 22), ('g', 'h', 18), ('h', 'i', 13), ('a', 'j', 24), ('j', 'k', 18), ('k', 'l', 13), ('j', 'm', 20), ('m', 'n', 16), ('n', 'o', 12),
         ('m', 'p', 17), ('p', 'q', 15), ('q', 'r', 11), ('a', 's', 16), ('s', 't', 11)]
    rng = np.random.default_rng(97)
    seam, crack = Z(), Z()
    for a, b, w in E:
        A_, B_ = N[a], N[b]
        pts = []
        for f in np.linspace(0, 1, 5):
            j = 0 if f in (0, 1) else 1
            pts.append(cam(*P3(A_[0] + (B_[0] - A_[0]) * f + j * rng.uniform(-2.6, 2.6), A_[1] + (B_[1] - A_[1]) * f + j * rng.uniform(-0.06, 0.06))))
        w0 = w * 0.0010
        w1_ = max(0.0065, w0 * (0.75 if b not in 'dfilort' else 0.35))
        seam = np.maximum(seam, KP.tube(pts, list(np.linspace(w0, w1_, 5))))
    cv.over('#5a3208', np.clip(blur(seam, 0.0055) * 2.0, 0, 1) * 0.65)
    cv.glow(seam, '#ffb020', 0.020, 0.55)
    gdx, gdy = np.gradient(blur(seam, 0.004), axis=1), np.gradient(blur(seam, 0.004), axis=0)
    l = np.clip(0.62 + (-(gdx * -0.6 + gdy * -0.7)) * 9, 0, 1)
    cv.over(stops(l, [(0, '#8a4a04'), (0.4, '#e89a10'), (0.70, '#ffcf3a'), (1, '#fff6c0')]), seam)
    for k in 'dfilort':                              # here it is closing just now
        u, v = cam(*P3(*N[k]))
        cv.glow(ell(u, v, 0.008), '#ffd040', 0.026, 1.6)
        cv.over('#fffbe0', ell(u, v, 0.0085))
    # acid laps at the vessel: bright rim, bubbles, fumes
    u, v = cam(0, 0, zl)
    s = cam.size(0, 0, zl)
    q = Rz(zl) * s
    rim = np.clip(ring(u, v, q * 1.03, q * 0.285, 0.014) * (YN > v - 0.002), 0, 1)
    cv.glow(rim, '#a8ff50', 0.020, 1.0)
    cv.over('#f4ffc0', rim * 0.95)
    cv.over('#d8ff7a', ring(u, v, q * 1.24, q * 0.36, 0.0085) * (YN > v) * 0.75)
    for i in range(26):
        x, y = rng.uniform(0.03, 0.97), rng.uniform(v + 0.012, 0.95)
        if abs(x - 0.5) < q * 1.05 and y < v + q * 0.34:
            continue
        b = rng.uniform(0.006, 0.016) * (0.7 + (y - v) * 3)
        cv.over('#e4ff90', ell(x, y, b, b * 0.80) * 0.55)
        cv.over('#fbffe0', ring(x, y, b, b * 0.80, 0.005) * 0.95)
        cv.over('#ffffff', ell(x - b * 0.3, y - b * 0.35, b * 0.25))
    for x, h in ((0.115, 0.22), (0.885, 0.26), (0.30, 0.10)):
        cv.add('#7aff6a', blur(KP.tube([(x, 0.80), (x + 0.025, 0.80 - h * 0.45), (x - 0.010, 0.80 - h)], [0.05, 0.07, 0.03]), 0.022) * 0.22)
    return fin(cv, 'copper')


@reg
def fb7_venus_deep_atmosphere_refinery():
    """the platform in the sun, its intake pipe far down in the red dark"""
    cv = Canvas(7198)
    f = YN + 0.018 * samp(tile(1.6, 550), XN * 0.5, YN * 0.5)
    cv.fill(stops(f, [(0.0, '#ffe9a0'), (0.16, '#ffd25a'), (0.34, '#f09a28'), (0.52, '#b8500e'), (0.70, '#6a1c08'), (0.86, '#3c0a08'), (1.0, '#8a1c08')]))
    cv.add('#fffbe0', np.clip(1 - np.hypot(XN - 0.10, YN - 0.02) / 0.55, 0, 1) ** 2 * 0.7)
    cv.add('#ff5a14', np.clip((YN - 0.86) / 0.16, 0, 1) ** 1.6 * np.clip(0.70 + 0.5 * samp(tile(1.5, 551), XN * 1.4, YN * 2.5), 0, 1) * 0.95)
    for y0, y1, li, sh, lw, sd, r0, r1, a in ((0.300, 0.40, '#fff6cc', '#eaa63c', '#f8d078', 71, 0.040, 0.070, 0.020), (0.450, 0.56, '#ffd078', '#c0641a', '#e8983c', 72, 0.050, 0.080, 0.020),
                                              (0.605, 0.71, '#e07a34', '#7a280e', '#b04c1c', 73, 0.050, 0.085, 0.020), (0.750, 0.86, '#a03a1e', '#420e0a', '#6a1c10', 74, 0.055, 0.085, 0.018)):
        clouds(cv, y0, y1, li, sh, lw, sd, r0=r0, r1=r1, amp=a)
        lo = np.clip((YN - (y1 - 0.02)) / 0.10, 0, 1)
        cv.over(stops(f, [(0.0, '#ffe9a0'), (0.34, '#f09a28'), (0.52, '#b8500e'), (0.70, '#6a1c08'), (0.86, '#3c0a08'), (1.0, '#8a1c08')]), lo * (YN < y1 + 0.16) * 0.85)
    # lightning
    rng = np.random.default_rng(98)

    def bolt(x, y, x1, y1, n, amp):
        P = [(x, y)]
        for i in range(1, n + 1):
            f_ = i / n
            P.append((x + (x1 - x) * f_ + rng.uniform(-amp, amp) * (i < n), y + (y1 - y) * f_ + rng.uniform(-amp, amp) * 0.4 * (i < n)))
        return P
    A = [(0.800, 0.440), (0.755, 0.515), (0.835, 0.560), (0.775, 0.650), (0.845, 0.700), (0.790, 0.800), (0.830, 0.905)]
    B1 = [(0.835, 0.560), (0.905, 0.610), (0.890, 0.670), (0.945, 0.730)]
    B2 = [(0.775, 0.650), (0.700, 0.700), (0.715, 0.760), (0.665, 0.820)]
    lt = Z()
    for P, w in ((A, 0.021), (B1, 0.013), (B2, 0.013)):
        for i in range(len(P) - 1):
            lt = np.maximum(lt, KP.tube([P[i], P[i + 1]], [w * (1 - 0.65 * i / len(P)), w * (1 - 0.65 * (i + 1) / len(P))]))
    cv.add('#c8a0ff', np.clip(1 - np.hypot((XN - 0.80) * 1.6, YN - 0.66) / 0.34, 0, 1) ** 1.6 * 0.50)
    cv.glow(lt, '#b890ff', 0.030, 1.5)
    cv.glow(lt, '#e8dcff', 0.010, 1.0)
    cv.over('#ffffff', lt)
    # the pipe: wide above, a thread far below
    x0 = 0.430
    w = lambda y: 0.052 * (1 - 0.78 * np.clip((y - 0.24) / 0.76, 0, 1) ** 0.75)
    ys = np.linspace(0.235, 1.03, 40)
    xl = lambda y: x0 + 0.030 * np.clip((y - 0.24) / 0.76, 0, 1) ** 1.3
    m = poly([(xl(y) - w(y), y) for y in ys] + [(xl(y) + w(y), y) for y in ys[::-1]])
    u = np.clip((XN - xl(YN)) / np.maximum(w(YN), 1e-3) * 0.5 + 0.5, 0, 1)
    c = stops(u, [(0, '#8a8e98'), (0.22, '#ffffff'), (0.40, '#e8ecf0'), (0.72, '#8c929c'), (1.0, '#4a4e58')])
    dk = np.clip((YN - 0.30) / 0.60, 0, 1)[..., None]
    c = c * (1 - 0.55 * dk) + c * C('#ff7a3c') * 0.42 * dk
    c = c + C('#ff4a10') * (np.clip((YN - 0.80) / 0.22, 0, 1) ** 1.4 * 0.75)[..., None]
    cv.over('#1c0806', np.clip(blur(m, 0.006) * 2.0, 0, 1) * 0.60)
    cv.over(np.clip(c, 0, 1).astype(np.float32), m)
    cv.add('#d8b8ff', m * np.clip((u - 0.72) / 0.2, 0, 1) * np.exp(-((YN - 0.64) / 0.16) ** 2) * 0.8)
    y, k = 0.315, 0.074
    while y < 0.97:                                  # collars, closer and closer
        W_ = w(y) * 1.42
        cv.shape(rrect(xl(y) - W_, y - 0.17 * k, xl(y) + W_, y + 0.17 * k, 0.10 * k), mix('#ffb02c', '#7a2408', float(np.clip((y - 0.30) / 0.55, 0, 1))), bevel=0.11 * k, gloss=0.6, shadow=0.35, outline=0.55, ow=0.006)
        y += k
        k *= 0.905
    for yy, a in ((0.455, 0.55), (0.610, 0.50), (0.760, 0.40)):                # wisps drift in front of it
        cv.over(('#ffd890', '#e08840', '#a8401c')[int((yy - 0.45) / 0.15)], blur(KP.tube([(0.30, yy + 0.01), (0.42, yy - 0.006), (0.56, yy + 0.012)], [0.004, 0.026, 0.004]), 0.005) * a)
    # the platform and its envelopes
    cam = Cam((0.42, -9.0, 0.9), yaw=0, pitch=0, f=1.30, c=(0.5, 0.165))
    r = R3(cam, sun=(-0.60, -0.45, 0.66), amb=0.46, dif=0.92, skyc=(1.02, 0.96, 0.84), gndc=(1.20, 0.90, 0.48))
    r.cyl((0, 0, -0.12), (0, 0, 0.16), 1.95, 2.25, '#d8dee4', n=56, cap='#b87a3c')
    r.hoop((0, 0, 0.16), (0, 0, 1), 2.30, 2.12, 0.14, '#e8762a', n=56)
    r.cyl((0, 0, -0.62), (0, 0, -0.12), 0.46, 0.95, '#8a94a0', n=36)
    r.box(-0.62, 0.62, -0.7, 0.5, 0.16, 0.62, '#fbf6ea')
    r.box(-0.70, 0.70, -0.78, 0.58, 0.62, 0.72, '#e8762a')
    for x in (-1.36, 1.36):
        r.ball((x, -0.2, 0.42), 0.52, '#fff4dc', spec=0.5)
        r.torus((x, -0.2, 0.42), (0, 0, 1), 0.53, 0.05, '#e8a02c', n=30, m=6)
    r.cyl((-0.28, 0.1, 0.72), (-0.28, 0.1, 1.28), 0.13, 0.10, '#8a94a0', n=16)
    r.cyl((0.22, 0.1, 0.72), (0.22, 0.1, 1.45), 0.13, 0.10, '#8a94a0', n=16)
    r.draw(cv, ol=0.70)
    for x in (-0.40, 0.0, 0.40):
        a, b = cam(x - 0.10, -0.71, 0.50), cam(x + 0.10, -0.71, 0.30)
        cv.over('#4ab8d8', rect(a[0], a[1], b[0], b[1]))
    return fin(cv, 'copper')

# --------------------------------------------------------------------------------------------------------------- 4 Titan


@contextlib.contextmanager
def flipped(r, z=0.0):
    """what is built inside stands upside down below the level z: the picture in a still lake"""
    D = np.diag([1.0, 1.0, -1.0])
    old = r.R, r.t
    r.R, r.t = D @ old[0], D @ old[1] + np.array([0, 0, 2 * z])
    try:
        yield r
    finally:
        r.R, r.t = old


def mirror_r3(cam, sun, **k):
    """a renderer whose light comes from below, for the upside-down picture"""
    a, b = k.pop('skyc', (0.84, 0.97, 1.20)), k.pop('gndc', (1.02, 0.92, 0.80))
    return R3(cam, sun=(sun[0], sun[1], -sun[2]), skyc=b, gndc=a, **k)


@reg
def fb5_cryogenic_chemistry_institute():
    """tongs hold a frosted flask of orange tholin; its cold breath sinks; Saturn looks in"""
    cv = Canvas(7199)
    cv.fill(vgrad('#2c5670', '#16303f', 0.0, 0.8))
    n1 = samp(tile(1.5, 610), XN * 0.7, YN * 0.7)
    cv.img = np.clip(cv.img * (1 + 0.08 * n1[..., None]), 0, 1).astype(np.float32)
    for x in (-0.02, 0.30, 0.62, 0.94):              # wall plates
        cv.mul(rect(x - 0.004, 0, x + 0.004, 0.76), 0.40)
        cv.add('#9fd0e8', rect(x + 0.004, 0, x + 0.009, 0.76) * 0.14)
    # the window
    wx, wy, wr = 0.735, 0.275, 0.200
    win = ell(wx, wy, wr)
    cv.shape(ell(wx, wy, wr + 0.042), '#b8c8d2', bevel=0.022, gloss=0.6, shadow=0.45)
    for i in range(12):
        a = 2 * math.pi * i / 12 + 0.2
        cv.shape(ell(wx + (wr + 0.021) * math.cos(a), wy + (wr + 0.021) * math.sin(a), 0.0095), '#e8f2f8', bevel=0.006, gloss=0.7, shadow=0.3, outline=0.4)
    cv.over(vgrad('#6a3a10', '#f0a83c', wy - wr, wy + wr * 0.7), win)
    keep = cv.img.copy()
    K.planet(cv, wx + 0.015, wy - 0.015, 0.088, 'saturn')
    cv.img = (keep * (1 - win[..., None]) + cv.img * win[..., None]).astype(np.float32)
    cv.over('#f0a848', win * 0.20)
    cv.over(vgrad('#a8641c', '#5a300c', wy + 0.10, wy + 0.2), KP.curve_m([(wx - 0.3, wy + 0.135), (wx - 0.10, wy + 0.105), (wx + 0.05, wy + 0.130), (wx + 0.3, wy + 0.095), (wx + 0.3, wy + 0.4), (wx - 0.3, wy + 0.4)]) * win)
    cv.mul(np.clip(win - blur(shift(win, 0.010, 0.012), 0.010), 0, 1), 0.55)
    cv.add('#ffffff', blur(poly([(wx - 0.15, wy - 0.05), (wx - 0.09, wy - 0.13), (wx - 0.02, wy - 0.17), (wx - 0.12, wy + 0.02)]), 0.004) * win * 0.30)
    # the bench
    cv.shape(rect(-0.3, 0.775, 1.3, 1.05), vgrad('#d4e6ee', '#6e8c9c', 0.775, 0.95), bevel=0.012, gloss=0.5, shadow=0.0, outline=0.4)
    cv.over('#ffffff', rect(-0.3, 0.775, 1.3, 0.787) * 0.8)
    # --- the flask
    cx = 0.395
    neck, base, yb, yn, yt = 0.058, 0.262, 0.850, 0.395, 0.190
    R_ = [(cx + neck, yt), (cx + neck, yn - 0.03), (cx + neck + 0.012, yn + 0.01), (cx + base - 0.022, yb - 0.075), (cx + base, yb - 0.030), (cx + base - 0.012, yb - 0.006), (cx + base - 0.045, yb)]
    out = R_ + [(2 * cx - x, y) for x, y in R_[::-1]]
    fl = poly(out)
    fl = np.clip((blur(fl, 0.006) - 0.5) * 6 + 0.5, 0, 1)
    cv.mul(blur(ell(cx + 0.05, yb + 0.004, 0.30, 0.035), 0.012), 0.45)
    inn = np.clip((blur(fl, 0.010) - 0.80) * 8, 0, 1)
    cv.over('#0c2430', np.clip(blur(fl, 0.005) * 2.0, 0, 1) * 0.60)
    cv.over(hgrad('#c8eaf6', '#7fb4c8', cx - base, cx + base), fl * 0.62)
    ly = 0.575
    liq = inn * np.clip((YN - ly) * U, 0, 1)
    t = np.clip((XN - cx + base) / (2 * base), 0, 1)
    c = lerp3(lerp3('#ffb42a', '#d84a08', np.clip((YN - ly) / (yb - ly), 0, 1)), '#ffe08a', np.exp(-((t - 0.30 - 0.12 * (1 - (YN - ly) / (yb - ly))) / 0.10) ** 2) * 0.6)
    cv.glow(liq, '#ff8a20', 0.050, 0.65)
    cv.over(np.clip(c, 0, 1).astype(np.float32), liq)
    hw = neck + (base - neck) * (ly - yn) / (yb - yn) - 0.018
    cv.over('#ffdc80', ell(cx, ly, hw, 0.024) * inn)
    cv.over('#ffb030', ell(cx, ly + 0.004, hw * 0.80, 0.013) * inn)
    rng = np.random.default_rng(99)
    for i in range(16):                              # dark flakes and bubbles
        x, y = cx + rng.uniform(-0.8, 0.8) * base * 0.75, rng.uniform(ly + 0.05, yb - 0.03)
        b = rng.uniform(0.006, 0.014)
        cv.over('#fff0b8', ring(x, y, b, b, 0.005) * liq * 0.85)
    # frost: ferns that grow from the foot and the shoulders
    n2 = samp(tile(1.0, 611), XN * 1.6, YN * 1.6)
    d = np.clip(1 - (blur(fl, 0.030) - 0.45) / 0.50, 0, 1)
    fr = fl * np.clip(d * 1.5 + 0.55 * n2 - 0.55 + 0.55 * np.clip((YN - 0.76) / 0.09, 0, 1), 0, 1)
    cv.over('#f6fdff', fr * 0.90)
    for i in range(20):
        side = rng.choice([-1, 1])
        y = rng.uniform(0.47, 0.83)
        e = neck + (base - neck) * (y - yn) / (yb - yn)
        x = cx + side * (e - 0.012)
        a = math.radians(rng.uniform(150, 215)) if side > 0 else math.radians(rng.uniform(-35, 30))
        L = rng.uniform(0.035, 0.075)
        x1, y1 = x + L * math.cos(a), y - L * math.sin(a) * 0.8
        cv.over('#ffffff', KP.tube([(x, y), (x1, y1)], [0.011, 0.003]) * fl * 0.9)
        for f in (0.45, 0.70):
            for s_ in (-1, 1):
                b = a + s_ * 1.0
                xx, yy = x + (x1 - x) * f, y + (y1 - y) * f
                cv.over('#ffffff', KP.tube([(xx, yy), (xx + 0.35 * L * math.cos(b), yy - 0.35 * L * math.sin(b))], [0.007, 0.003]) * fl * 0.85)
    cv.add('#ffffff', KP.tube([(cx - neck + 0.022, yt + 0.03), (cx - neck + 0.020, yn - 0.02), (cx - base * 0.62, 0.66), (cx - base * 0.80, 0.78)], [0.010, 0.014, 0.024, 0.010]) * 0.75)
    cv.shape(rrect(cx - neck - 0.018, yt - 0.018, cx + neck + 0.018, yt + 0.014, 0.012), '#e4f6fc', bevel=0.010, gloss=0.7, shadow=0.2)
    # --- the breath: heavier than the warm air of the room, it flows over the lip and down
    vp = Z()
    for q, a in ((0.0, 1.0), (0.030, 0.75), (-0.022, 0.65)):
        for P in ([(cx - 0.02, yt - 0.020), (cx - 0.085 - q, yt - 0.022), (cx - 0.112 - q, yt + 0.09), (cx - 0.128 - q * 1.6, yt + 0.22), (cx - 0.205 - q * 1.2, yt + 0.40), (cx - 0.300 - q, yt + 0.62)],
                  [(cx + 0.02, yt - 0.020), (cx + 0.085 + q, yt - 0.018), (cx + 0.108 + q, yt + 0.11), (cx + 0.140 + q * 1.6, yt + 0.27), (cx + 0.230 + q * 1.2, yt + 0.45), (cx + 0.320 + q, yt + 0.63)]):
            vp = np.maximum(vp, blur(KP.tube(P, [0.022, 0.034, 0.030, 0.036, 0.046, 0.060]), 0.006) * a)
    cv.over('#dff0f8', np.clip(blur(vp, 0.012) * (0.55 + 0.45 * np.clip((YN - yt) / 0.25, 0, 1)), 0, 1) * 0.42)
    rf = np.random.default_rng(74)
    for sd in (-1, 1):
        P = [(0.050, yt - 0.018), (0.082, yt + 0.030), (0.086, yt + 0.120), (0.104, yn + 0.015), (0.158, yn + 0.130), (0.222, yn + 0.270), (0.292, yn + 0.420)]
        B = []
        for k in range(24):
            f = k / 23
            x, y = float(np.interp(f * 6, range(7), [q[0] for q in P])), float(np.interp(f * 6, range(7), [q[1] for q in P]))
            q = (0.017 + 0.034 * f) * rf.uniform(0.65, 1.45)
            B.append((cx + sd * (x + 0.35 * q + rf.uniform(-0.010, 0.012)), y, q, 0.62))
        puffs(cv, B, '#ffffff', '#9cc2d6', 63 + sd, a=0.80, soft=0.016, m=(1 - 0.80 * np.clip(blur(fl, 0.004), 0, 1)).astype(np.float32))
    B = [(x, 0.880 + 0.020 * math.sin(x * 23), 0.040 + 0.016 * math.sin(x * 37 + 1)) for x in np.linspace(-0.04, 0.98, 21) if abs(x - cx) > 0.10]
    puffs(cv, B, '#ffffff', '#a4c6d6', 61, a=0.92, soft=0.018)
    # --- the tongs in a padded glove
    st = vgrad('#ffffff', '#7a8894', 0.24, 0.62)
    cv.shape(KP.tube([(0.900, 0.640), (0.760, 0.520), (0.600, 0.375), (cx + neck + 0.028, 0.312)], [0.036, 0.034, 0.030, 0.028]), st, bevel=0.012, gloss=0.8, shadow=0.40)
    cv.shape(KP.tube([(0.920, 0.590), (0.790, 0.485), (0.640, 0.330), (cx + neck + 0.028, 0.264)], [0.036, 0.034, 0.030, 0.028]), st, bevel=0.012, gloss=0.8, shadow=0.35)
    for y in (0.262, 0.305):
        cv.shape(KP.tube([(cx + neck + 0.045, y + 0.004), (cx, y + 0.012), (cx - neck - 0.022, y - 0.002)], [0.030, 0.032, 0.026]), '#e0502a', bevel=0.012, gloss=0.5, shadow=0.35)
    cv.shape(ell(0.652, 0.384, 0.023), '#f0a83c', bevel=0.012, gloss=0.8, shadow=0.3)
    gl = '#f4a81e'
    cv.shape(KP.tube([(1.14, 0.830), (0.965, 0.690)], [0.205, 0.175]), '#2f7fa8', bevel=0.040, gloss=0.2, shadow=0.35)
    cv.shape(KP.tube([(0.985, 0.735), (0.935, 0.690)], [0.185, 0.180]), '#f2f7fa', bevel=0.026, gloss=0.2, shadow=0.35)
    cv.shape(KP.curve_m([(0.795, 0.470), (0.850, 0.440), (0.930, 0.490), (0.985, 0.590), (0.975, 0.680), (0.900, 0.730), (0.825, 0.685), (0.775, 0.590)]), gl, bevel=0.045, gloss=0.25, shadow=0.40)
    for a, b in (((0.888, 0.478), (0.772, 0.522)), ((0.912, 0.540), (0.762, 0.578)), ((0.916, 0.600), (0.778, 0.632)), ((0.905, 0.655), (0.812, 0.680))):
        cv.shape(KP.tube([a, ((a[0] + b[0]) / 2 - 0.01, (a[1] + b[1]) / 2 - 0.012), b], [0.060, 0.064, 0.056]), gl, bevel=0.024, gloss=0.25, shadow=0.40)
    cv.shape(KP.tube([(0.920, 0.500), (0.860, 0.455), (0.800, 0.452)], [0.070, 0.062, 0.052]), '#ffbe3c', bevel=0.024, gloss=0.3, shadow=0.40)       # the thumb
    return fin(cv, 'copper')


def _kraken(r, water):
    """ship, pier and crane; the water line is z = 0"""
    us = np.array([0, 0.05, 0.12, 0.22, 0.35, 0.55, 0.75, 0.90, 1.0])
    half = np.array([0.03, 0.24, 0.52, 0.84, 1.06, 1.12, 1.12, 1.04, 0.90])
    L = 6.2

    def hull(u, v):
        a = np.interp(u, us, half)
        sh = 0.16 * max(0, 0.35 - u) ** 1.2 * 3
        return (u - 0.5) * L - 0.28 * v * max(0, 1 - u * 5), a * (0.78 + 0.22 * v), v * (0.98 + sh) - 0.02
    g = np.r_[np.linspace(0, 0.35, 10), np.linspace(0.45, 1.0, 7)]
    vs = np.linspace(0, 1, 6)
    col = lambda p: np.where((p[:, 2] < 0.20)[:, None], C('#c8481e'), np.where((np.abs(p[:, 2] - 0.80) < 0.055)[:, None], C('#e8862a'), C('#fbf6ec')))
    r.surf(lambda u, v: hull(u, v), g, vs, pcol=col, two=True, spec=0.4)
    r.surf(lambda u, v: (hull(u, v)[0], -hull(u, v)[1], hull(u, v)[2]), g, vs, pcol=col, two=True, spec=0.4)
    top = [hull(u, 1.0) for u in g]
    for a, b in zip(top[:-1], top[1:]):
        r.face([(a[0], a[1], a[2] - 0.10), (b[0], b[1], b[2] - 0.10), (b[0], -b[1], b[2] - 0.10), (a[0], -a[1], a[2] - 0.10)], '#b86a3a', (0, 0, 1), two=True)
    e = [hull(1.0, v) for v in vs]
    r.face([(e[0][0], -e[0][1], e[0][2]), (e[0][0], e[0][1], e[0][2]), (e[-1][0], e[-1][1], e[-1][2]), (e[-1][0], -e[-1][1], e[-1][2])], '#efe6d6', (1, 0, 0), two=True)
    for x in (-1.55, -0.20, 1.15):                   # the tanks
        r.ball((x, 0, 1.02), 0.72, '#fff4dc', spec=0.6)
        r.torus((x, 0, 1.05), (0, 0, 1), 0.73, 0.045, '#e8862a', n=30, m=6)
        r.cyl((x, 0, 1.70), (x, 0, 1.82), 0.12, None, '#8a6a4c', n=12)
    r.box(2.05, 2.95, -0.80, 0.80, 0.86, 2.05, '#fbf6ec')                      # the bridge
    r.box(1.95, 3.02, -0.98, 0.98, 2.05, 2.42, '#fffaf0')
    r.cyl((2.72, 0.0, 2.40), (2.78, 0, 2.95), 0.18, 0.15, '#e8862a', n=16)


@reg
def fb5_kraken_mare_port():
    """a broad tanker beside its pier; the methane sea is black and without a wave"""
    cv = Canvas(7200)
    hz = 0.470
    cv.fill(vgrad('#9a5216', '#ffc060', 0.0, hz))
    n = samp(tile(1.8, 620), XN * 0.35, YN * 1.3)
    cv.over('#ffcf7a', np.clip(n * 0.6, 0, 1) * 0.45)
    cv.over('#7a3a0c', np.clip(-n * 0.6 - 0.1, 0, 1) * 0.35)
    keep = cv.img.copy()
    K.planet(cv, 0.765, 0.170, 0.118, 'saturn')
    cv.img = (cv.img * 0.52 + keep * 0.48).astype(np.float32)
    cv.over('#a8621c', KP.curve_m([(-0.2, hz - 0.018), (0.05, hz - 0.050), (0.20, hz - 0.030), (0.36, hz - 0.012), (0.36, hz + 0.05), (-0.2, hz + 0.05)]) * band(0, hz) * 0.75)
    # the sea: a mirror of black glass
    h = int(round(hz * H))
    im = cv.img.copy()
    m = min(h, H - h)
    im[h:h + m] = im[h - m:h][::-1]
    if h + m < H:
        im[h + m:] = im[h + m - 1:h + m]
    f = np.clip((YN - hz) / (1 - hz), 0, 1)[..., None]
    im = np.where((YN >= hz)[..., None], im * (0.40 * (1 - f) ** 2.2 + 0.05) + C('#070a12') * (0.35 + 0.5 * f), im)
    cv.img = im.astype(np.float32)
    cv.over('#ffdc94', rect(-0.3, hz - 0.004, 1.3, hz + 0.004) * 0.75)
    sun = (-0.62, -0.50, 0.60)
    cam = Cam((-4.6, -9.6, 2.35), yaw=24.5, pitch=0.0, f=1.30, c=(0.5, hz - 0.045))
    kw = dict(amb=0.50, dif=0.88, sunc=(1.12, 0.96, 0.74), skyc=(1.10, 0.92, 0.72), gndc=(0.80, 0.56, 0.40))

    def crane(r):
        for x, y in ((-1.7, 1.75), (-0.4, 1.75), (-1.7, 2.85), (-0.4, 2.85)):
            r.beam((x, y, 0.55), (x * 0.75 - 0.28, y, 3.3), 0.17, '#e8682a')
        r.box(-1.75, -0.35, 1.65, 2.95, 3.25, 3.52, '#e8682a')
        r.box(-1.45, -0.65, 1.55, 2.6, 3.52, 4.10, '#fbf6ec')
        r.beam((-1.05, 3.6, 3.85), (-1.05, -1.0, 4.75), 0.20, '#e8682a')
        r.beam((-1.05, 2.3, 4.1), (-1.05, 2.3, 5.25), 0.14, '#e8682a')
        r.beam((-1.05, 2.3, 5.20), (-1.05, -0.8, 4.78), 0.06, '#7a4a34')
        r.beam((-1.05, 2.3, 5.20), (-1.05, 3.6, 3.95), 0.06, '#7a4a34')
        r.cyl((-1.05, -0.75, 4.65), (-1.05, -0.75, 2.75), 0.035, None, '#3a2a24', n=8, caps='')
        r.box(-1.20, -0.90, -0.92, -0.58, 2.45, 2.78, '#f0b03c')

    def pier(r):
        r.box(-7.0, 7.5, 1.40, 3.2, 0.32, 0.56, '#9a8474')
        for x in np.arange(-6.6, 7.4, 1.35):
            r.cyl((x, 1.55, 0.0), (x, 1.55, 0.34), 0.13, None, '#6a5648', n=10, caps='')
    rm = mirror_r3(cam, sun, **kw)
    with flipped(rm):
        _kraken(rm, True)
        crane(rm)
        pier(rm)
    rm.draw(cv, ol=0.0, halo=0.35, m=(np.clip((YN - hz) * U, 0, 1) * (0.86 - 0.36 * np.clip((YN - hz) / 0.5, 0, 1))).astype(np.float32))
    r = R3(cam, sun=sun, **kw)
    _kraken(r, False)
    crane(r)
    pier(r)
    r.draw(cv, ol=0.62)
    for x in (2.10, 2.35, 2.60, 2.85):               # lights of the bridge and their doubles
        u, v = cam(x - 0.05, -0.99, 2.24)
        cv.over('#ffd45a', rect(u - 0.0085, v - 0.010, u + 0.0085, v + 0.010))
    for x in np.arange(-6.6, 7.4, 2.7):
        for z, a in ((0.86, 1.0), (-0.86, 0.6)):
            u, v = cam(x, 1.40, z)
            if 0.02 < u < 0.98 and r.a[int(np.clip(v, 0, 0.99) * U), int(np.clip(u, 0, 0.99) * U)] < 0.4:
                cv.glow(ell(u, v, 0.008), '#ffc850', 0.016, 1.0 * a)
                cv.over('#fff0b0', ell(u, v, 0.0075) * a)
    return fin(cv, 'copper')


@reg
def fb5_titan_methane_cycle_works():
    """round and round: slow drops from the orange cloud, river, dark sea, and a horn that breathes the mist back up"""
    cv = Canvas(7201)
    cv.fill(vgrad('#1c2f58', '#4a5a86', 0.0, 0.66))
    cv.add('#ff9a3c', np.clip(1 - np.hypot((XN - 0.42) * 0.9, (YN - 0.20) * 1.3) / 0.62, 0, 1) ** 1.7 * 0.38)
    # hills of ice with the river, then the sea
    cv.shape(KP.curve_m([(-0.2, 0.70), (-0.05, 0.515), (0.08, 0.440), (0.19, 0.470), (0.30, 0.560), (0.44, 0.640), (0.60, 0.690), (0.60, 1.2), (-0.2, 1.2)]), vgrad('#c4a48a', '#6a5464', 0.44, 0.85), bevel=0.050, gloss=0.1, shadow=0.2, outline=0.5)
    cv.shape(KP.curve_m([(-0.2, 0.80), (0.0, 0.690), (0.12, 0.690), (0.24, 0.760), (0.36, 0.835), (0.30, 1.2), (-0.2, 1.2)]), vgrad('#a8887c', '#4a3c54', 0.69, 0.98), bevel=0.040, gloss=0.1, shadow=0.35, outline=0.5)
    sea = np.clip((blur(poly([(1.4, 0.668), (0.590, 0.668), (0.520, 0.690), (0.440, 0.735), (0.395, 0.790), (0.398, 0.870), (0.350, 0.960), (0.30, 1.3), (1.4, 1.3)]), 0.008) - 0.5) * 6 + 0.5, 0, 1) * np.clip((YN - 0.668) * U, 0, 1)
    cv.shape(sea, vgrad('#4a7ac0', '#0a1840', 0.665, 0.95), bevel=0.010, gloss=0.2, shadow=0, outline=0.5)
    w = blur(samp(tile(1.9, 630), XN * 0.45, YN * 3.2), 0.004)
    cv.add('#a8d0ff', sea * np.clip(w * 0.8 - 0.35, 0, 1) * np.clip(1.2 - (YN - 0.66) * 2.5, 0, 1) * 0.45)
    cv.over('#ff9a3c', sea * np.clip(1 - np.abs(XN - 0.55 - 0.02 * w) / 0.14, 0, 1) * np.clip(w * 0.7 + 0.1, 0, 1) * np.clip(1 - (YN - 0.67) / 0.16, 0, 1) * 0.65)
    riv = KP.tube([(0.095, 0.520), (0.155, 0.560), (0.120, 0.620), (0.215, 0.665), (0.255, 0.725), (0.345, 0.755), (0.430, 0.800)], [0.018, 0.026, 0.032, 0.042, 0.055, 0.075, 0.110])
    cv.over('#2a2034', np.clip(blur(riv, 0.005) * 2, 0, 1) * 0.5)
    cv.over(vgrad('#cfe8ff', '#3a68b4', 0.52, 0.80), riv)
    cv.add('#ffffff', KP.tube([(0.100, 0.522), (0.150, 0.560), (0.118, 0.618), (0.210, 0.660), (0.252, 0.715)], [0.004, 0.007, 0.007, 0.009, 0.006]) * 0.7)
    # the horn: a machine that stands in the sea
    r = R3(Cam((0.3, -8.0, 3.6), yaw=0, pitch=0, f=1.3, c=(0.5, 0.275)), sun=(-0.55, -0.60, 0.58), amb=0.44, dif=0.92, gndc=(0.70, 0.80, 1.15))
    r.cyl((2.05, 0, -0.35), (2.05, 0, 0.10), 0.86, 0.86, '#59626f', n=40, cap='#9aa6b4')
    r.hoop((2.05, 0, 0.06), (0, 0, 1), 0.92, 0.80, 0.14, '#f0a82c', n=40)
    P = [np.array(p) for p in ((2.05, 0, 0.1), (2.05, 0, 0.95), (1.98, -0.10, 1.45), (1.78, -0.38, 1.90))]
    r.cyl(P[0], P[1], 0.42, 0.34, '#f4f7fa', n=36, spec=0.6)
    r.cyl(P[1], P[2], 0.34, 0.42, '#f4f7fa', n=36, caps='', spec=0.6)
    r.cyl(P[2], P[3], 0.42, 0.80, '#f4f7fa', n=36, caps='', inside='#8a5a3a', spec=0.6)
    r.hoop(P[3], _n(P[3] - P[2]), 0.90, 0.76, 0.12, '#f0a82c', n=40)
    r.hoop(P[1], (0, 0, 1), 0.44, 0.30, 0.16, '#f0a82c', n=36)
    r.pipe([(1.35, -0.45, -0.3), (1.35, -0.45, 0.42), (1.75, -0.2, 0.42)], 0.12, '#8a94a0', n=14)
    r.draw(cv, ol=0.70)
    # mist curls up and back into the cloud
    u, v = r.cam(1.70, -0.45, 1.98)
    for k, (dx, w0, a) in enumerate(((0.0, 1.0, 0.80), (0.035, 0.8, 0.55), (-0.030, 0.7, 0.55))):
        T = KP.tube([(u + dx * 0.6, v + 0.01), (u - 0.020 + dx, v - 0.095), (u - 0.030 + dx, v - 0.185), (u - 0.085 + dx, v - 0.265)], [0.105 * w0, 0.120 * w0, 0.105 * w0, 0.060 * w0])
        t = samp(tile(1.4, 631 + k), XN * 1.2, YN * 0.9)
        cv.over(vgrad('#ffd8a0', '#e8f2ff', v - 0.27, v), np.clip(blur(T, 0.014) * (0.85 + 0.45 * t), 0, 1) * a)
    # the cloud
    rng = np.random.default_rng(101)
    B = [(0.24, 0.180, 0.085), (0.38, 0.130, 0.105), (0.55, 0.125, 0.110), (0.70, 0.175, 0.090), (0.16, 0.245, 0.070), (0.80, 0.245, 0.066), (0.30, 0.235, 0.095), (0.47, 0.215, 0.115), (0.63, 0.235, 0.095)]
    B += [(x, 0.275 + 0.010 * math.sin(x * 31), 0.052 + 0.010 * math.cos(x * 47)) for x in np.linspace(0.15, 0.80, 9)]
    cumulus(cv, B, '#ffd27a', '#b04a10', seed=6)
    # the drops: heavy, slow, as big as a hand
    for x, y, w in ((0.205, 0.385, 0.036), (0.355, 0.430, 0.045), (0.505, 0.390, 0.034), (0.275, 0.565, 0.030), (0.445, 0.585, 0.036), (0.565, 0.545, 0.026)):
        m = drop_m(x, y, w)
        cv.over('#0c1836', np.clip(blur(m, 0.006) * 2, 0, 1) * 0.65)
        t = np.clip(((XN - x) + (YN - y) * 0.8) / w * 0.5 + 0.5, 0, 1)
        cv.over(stops(t, [(0, '#f4fcff'), (0.35, '#8fd0ff'), (0.70, '#2f7ad8'), (0.90, '#1c50a8'), (1, '#8fc8ff')]), m)
        cv.over('#ffffff', ell(x - 0.34 * w, y - 0.10 * w, 0.16 * w, 0.30 * w) * 0.95)
        cv.over('#ffb060', blur(ell(x + 0.10 * w, y + 0.66 * w, 0.42 * w, 0.16 * w), 0.003) * m * 0.75)
    for x, y in ((0.520, 0.750), (0.490, 0.880)):                               # rings where they fell
        for q in (0.040, 0.075):
            cv.over('#cfe8ff', ring(x, y, q, q * 0.28, 0.0075) * 0.75)
    return fin(cv, 'copper')


@reg
def fb5_dense_air_flight_hub():
    """in this thick air a human being can fly: strapped-on wings, below them the lights of the hub"""
    cv = Canvas(7202)
    sky2(cv, '#a85412', '#f09a30', '#ffd888', 0.45, 0.88)
    n = samp(tile(1.8, 640), XN * 0.40, YN * 1.1)
    cv.over('#ffc868', np.clip(n * 0.65, 0, 1) * 0.50)
    cv.over('#8a400c', np.clip(-n * 0.6 - 0.05, 0, 1) * 0.40)
    keep = cv.img.copy()
    K.planet(cv, 0.840, 0.165, 0.072, 'saturn')
    cv.img = (cv.img * 0.45 + keep * 0.55).astype(np.float32)
    # the hub far below
    cv.shape(KP.curve_m([(-0.2, 0.90), (0.10, 0.868), (0.40, 0.880), (0.75, 0.862), (1.2, 0.885), (1.2, 1.2), (-0.2, 1.2)]), vgrad('#8a4c1c', '#4a240c', 0.86, 1.0), bevel=0.012, gloss=0.0, shadow=0, outline=0.4)
    for x, q in ((0.150, 0.062), (0.300, 0.040), (0.665, 0.050)):
        m = ell(x, 0.905, q) * band(-0.1, 0.905)
        cv.glow(m, '#ffd070', 0.024, 0.8)
        cv.shape(m, vgrad('#fff2c8', '#f0a83c', 0.905 - q, 0.905), bevel=0.020, gloss=0.6, shadow=0, outline=0.6)
        cv.over('#7a4414', union(*[ring(x, 0.905, q * f, q, 0.006) for f in (0.35, 0.80)]) * m * 0.55)
        cv.shape(rrect(x - q - 0.008, 0.899, x + q + 0.008, 0.915, 0.005), '#6a4a34', bevel=0.006, gloss=0.3, shadow=0.2, outline=0.5)
    K.mast(cv, 0.420, 0.905, 0.125, '#6a4a34', '#ff5a3a')
    cv.shape(rrect(0.700, 0.858, 0.870, 0.910, 0.006), '#6a4a34', bevel=0.010, gloss=0.2, shadow=0.2)
    w = union(*[rrect(x, 0.872, x + 0.020, 0.892, 0.003) for x in (0.716, 0.750, 0.784, 0.818, 0.846)])
    cv.glow(w, '#ffc040', 0.012, 0.8)
    cv.over('#ffe9a0', w)
    for x in (0.05, 0.22, 0.50, 0.56, 0.93):
        cv.glow(ell(x, 0.935, 0.006), '#ffd060', 0.010, 1.0)
        cv.over('#fff0b0', ell(x, 0.935, 0.006))
    # --- the flyer, seen from below and before: head to the upper right
    hd, sh, hp, ft = (0.622, 0.318), (0.555, 0.392), (0.435, 0.520), (0.265, 0.690)

    def wing(S, tip, tr, c1, c2, far):
        """S: root at the shoulder, tip, tr = points of the trailing edge between ribs, from the tip to the hip"""
        lead = [S, ((S[0] * 0.55 + tip[0] * 0.45) + (0.030 if far else 0.030), (S[1] * 0.55 + tip[1] * 0.45) - 0.040), tip]
        edge = [lead[0], (lead[1][0], lead[1][1]), tip]
        pts = [edge[0]]
        for t in (0.25, 0.5, 0.75):
            a = (1 - t) ** 2
            b, c = 2 * t * (1 - t), t * t
            pts.append((a * edge[0][0] + b * edge[1][0] + c * edge[2][0], a * edge[0][1] + b * edge[1][1] + c * edge[2][1]))
        pts.append(tip)
        body = list(pts)
        for i in range(len(tr) - 1):                 # scallops
            p, q = tr[i], tr[i + 1]
            for t in (0.0, 0.25, 0.5, 0.75):
                mx, my = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
                k = 0.30 * math.sin(math.pi * t)
                body.append((mx + (S[0] - mx) * k * 0.55, my + (S[1] - my) * k * 0.55))
        body.append(tr[-1])
        m = poly(body)
        cv.shape(m, c1, bevel=0.020, gloss=0.25, shadow=0.0, outline=0.75, ow=0.012)
        for i in range(len(tr) - 1):                 # the panels between the ribs: light and dark in turn
            p = poly([S, tr[i], tr[i + 1]]) * m
            if i % 2 == 0:
                cv.over(c2, p * 0.92)
            q0, q1 = tr[i], tr[i + 1]
            nx, ny = q1[0] - q0[0], q1[1] - q0[1]
            ln = math.hypot(nx, ny) + 1e-6
            t = np.clip(((XN - q0[0]) * nx + (YN - q0[1]) * ny) / (ln * ln), 0, 1)
            cv.mul(p * t, 0.20)
            cv.add('#ffffff', p * np.clip(1 - t * 2.5, 0, 1) * 0.16)
        for q in tr[:-1]:                            # ribs
            cv.shape(KP.tube([S, ((S[0] + q[0]) / 2 + 0.004, (S[1] + q[1]) / 2 - 0.006), q], [0.015, 0.012, 0.007]), '#f6e6c4', bevel=0.005, gloss=0.5, shadow=0.35, outline=0.5, ow=0.005)
        cv.shape(KP.tube(pts, [0.034, 0.030, 0.026, 0.020, 0.012]), '#f8f2e4', bevel=0.012, gloss=0.5, shadow=0.30, outline=0.6, ow=0.006)
        return pts
    teal, white = '#22a0ac', '#ffffff'
    # the far wing goes up to the left, the near one down to the right
    p1 = wing((0.525, 0.385), (0.095, 0.130), [(0.095, 0.130), (0.105, 0.300), (0.190, 0.400), (0.290, 0.455), (0.415, 0.490)], teal, white, True)
    p2 = wing((0.590, 0.425), (0.925, 0.655), [(0.925, 0.655), (0.800, 0.735), (0.690, 0.735), (0.590, 0.690), (0.490, 0.560)], teal, white, False)
    suit, trim = '#f2efe8', '#e2542a'
    # tail fin between the feet, legs, trunk, arms on the leading edges
    cv.shape(poly([(0.300, 0.655), (0.150, 0.715), (0.185, 0.800), (0.330, 0.700)]), teal, bevel=0.012, gloss=0.3, shadow=0.25, outline=0.7)
    cv.over(white, poly([(0.296, 0.668), (0.176, 0.735), (0.190, 0.768), (0.318, 0.690)]) * 0.9)
    for d in (0.020, -0.018):
        cv.shape(KP.tube([(hp[0] + d * 0.6, hp[1] + d * 0.9), (0.355 + d, 0.605 + d), (ft[0] + d, ft[1] + d)], [0.078, 0.064, 0.050]), suit, bevel=0.024, gloss=0.25, shadow=0.30, outline=0.65)
        cv.shape(KP.tube([(ft[0] + d + 0.010, ft[1] + d - 0.010), (ft[0] + d - 0.034, ft[1] + d + 0.030)], [0.050, 0.036]), trim, bevel=0.016, gloss=0.35, shadow=0.25, outline=0.6)
    cv.shape(KP.tube([sh, ((sh[0] + hp[0]) / 2, (sh[1] + hp[1]) / 2 + 0.006), hp], [0.122, 0.124, 0.098]), suit, bevel=0.045, gloss=0.25, shadow=0.35, outline=0.7)
    for f in (0.30, 0.72):                           # straps
        x, y = sh[0] + (hp[0] - sh[0]) * f, sh[1] + (hp[1] - sh[1]) * f + 0.004
        cv.shape(KP.tube([(x - 0.044, y - 0.040), (x + 0.004, y + 0.006), (x + 0.044, y + 0.042)], [0.024, 0.026, 0.024]), trim, bevel=0.009, gloss=0.4, shadow=0.25, outline=0.5)
    for P in ([(0.522, 0.375), (0.430, 0.292), (0.335, 0.228)], [(0.595, 0.418), (0.682, 0.462), (0.762, 0.528)]):
        cv.shape(KP.tube(P, [0.062, 0.050, 0.042]), suit, bevel=0.020, gloss=0.25, shadow=0.35, outline=0.65)
        cv.shape(ell(P[2][0], P[2][1], 0.027), trim, bevel=0.014, gloss=0.35, shadow=0.25, outline=0.6)
        x, y = P[1]
        cv.shape(rot(rrect(x - 0.011, y - 0.034, x + 0.011, y + 0.034, 0.005), 40 if P[1][0] < 0.5 else -28, x, y), '#3a4048', bevel=0.006, gloss=0.4, shadow=0.2, outline=0.4)
    # head in its bubble: a grin
    hx, hy, hr = hd[0], hd[1], 0.078
    cv.shape(ell(hx, hy, hr + 0.010), '#dfeef2', bevel=0.022, gloss=0.5, shadow=0.35, outline=0.75)
    face_ = ell(hx + 0.003, hy + 0.004, 0.056, 0.062)
    cv.shape(face_, '#d89a70', bevel=0.030, gloss=0.2, shadow=0.1, outline=0.35)
    cv.over('#3a2014', union(ell(hx - 0.002, hy - 0.044, 0.056, 0.030), ell(hx - 0.050, hy - 0.022, 0.018, 0.030), ell(hx + 0.052, hy - 0.022, 0.016, 0.028)) * ell(hx + 0.003, hy, 0.062, 0.068))
    for d in (-0.021, 0.027):
        cv.over('#ffffff', ell(hx + d, hy + 0.000, 0.0115, 0.0125))
        cv.over('#1c1410', ell(hx + d + 0.003, hy - 0.001, 0.0065, 0.0080))
    cv.over('#5a1c14', KP.curve_m([(hx - 0.024, hy + 0.024), (hx + 0.003, hy + 0.031), (hx + 0.031, hy + 0.023), (hx + 0.020, hy + 0.046), (hx + 0.003, hy + 0.051), (hx - 0.014, hy + 0.046)]))
    cv.over('#ffffff', KP.curve_m([(hx - 0.018, hy + 0.027), (hx + 0.003, hy + 0.032), (hx + 0.025, hy + 0.026), (hx + 0.003, hy + 0.038)]))
    cv.add('#e8f8ff', np.clip(ell(hx, hy, hr + 0.004) - ell(hx + 0.012, hy + 0.014, hr), 0, 1) * 0.55)
    cv.over('#ffffff', rot(ell(hx - 0.036, hy - 0.044, 0.020, 0.010), 40, hx - 0.036, hy - 0.044) * 0.9)
    for y0, x0, l in ((0.250, 0.700, 0.20), (0.800, 0.360, 0.24), (0.560, 0.060, 0.16)):                    # air that streams past
        cv.over('#fff4d8', KP.tube([(x0, y0), (x0 + l * 0.5, y0 - 0.020), (x0 + l, y0 - 0.052)], [0.002, 0.009, 0.002]) * 0.55)
    return fin(cv, 'copper')


@reg
def fb5_tholin_polymer_mill():
    """rusty snow piles up on two great rollers; from between them comes a wide sheet of clear amber"""
    cv = Canvas(7203)
    sky2(cv, '#6a3414', '#b46a2a', '#e8b068', 0.38, 0.74)
    n = blur(samp(tile(1.8, 650), XN * 0.4, YN * 0.9), 0.006)
    cv.over('#e8b068', np.clip(n * 0.5, 0, 1) * 0.40)
    cam = Cam((-2.9, -8.6, 4.35), yaw=19.0, pitch=-15.5, f=1.33, c=(0.505, 0.505))
    ground(cv, cam, '#7a4828', '#3c1e0e', rough=0.18, seed=71, scale=0.5, far='#c08850')
    r = R3(cam, sun=(-0.58, -0.50, 0.66), amb=0.44, dif=0.95, skyc=(1.05, 0.92, 0.78), gndc=(1.20, 0.82, 0.48))
    Rr, LL, z1, z2 = 0.92, 2.20, 1.42, 3.34

    def snowy(p):
        """bright steel, and rust-red snow that lies on its upper side"""
        e = z2 + Rr * (0.66 + 0.10 * np.sin(p[:, 0] * 4.3) + 0.07 * np.sin(p[:, 0] * 11 + 1))
        k = np.clip((p[:, 2] - e) / 0.03 + 0.5, 0, 1)
        return lerp3('#d3dae1', '#d8702e', k)
    r.cyl((-LL, 0, z1), (LL, 0, z1), Rr, None, '#d3dae1', n=60, spec=0.9, cap='#8a94a0')
    r.cyl((-LL, 0, z2), (LL, 0, z2), Rr, None, snowy, n=60, spec=0.8, cap='#8a94a0')
    for x in (-LL - 0.42, LL + 0.42):                # the housings
        r.box(x - 0.18, x + 0.18, -0.80, 0.80, 0.0, z2 + 0.66, '#b0441c')
        r.box(x - 0.24, x + 0.24, -0.88, 0.88, z2 + 0.66, z2 + 0.88, '#e8a030')
        r.box(x - 0.34, x + 0.34, -1.10, 1.10, 0.0, 0.26, '#7a2c12')
        r.cyl((x, 0, z2 + 0.88), (x, 0, z2 + 1.42), 0.16, None, '#c8d0d8', n=16, spec=0.7)
        r.cyl((x, 0, z2 + 1.42), (x, 0, z2 + 1.56), 0.34, None, '#e8a030', n=20)
        for z in (z1, z2):
            r.cyl((x - 0.40, 0, z), (x + 0.18, 0, z), 0.40, None, '#f0b43c', n=28, spec=0.6)
            r.cyl((x - 0.52, 0, z), (x - 0.40, 0, z), 0.20, None, '#eef2f5', n=20, spec=0.6)
    # the sheet
    S = np.array([(0.30, 2.38), (-0.10, 2.38), (-0.60, 2.40), (-1.05, 2.34), (-1.50, 2.12), (-1.92, 1.74), (-2.32, 1.28), (-2.78, 0.84), (-3.35, 0.50), (-4.10, 0.28), (-5.20, 0.16), (-6.60, 0.12)])
    q = np.linspace(0, len(S) - 1, 60)
    ys, zs = np.interp(q, range(len(S)), S[:, 0]), np.interp(q, range(len(S)), S[:, 1])
    k3 = np.array([0.25, 0.5, 0.25])
    for _ in range(3):
        ys[1:-1], zs[1:-1] = np.convolve(ys, k3, 'valid'), np.convolve(zs, k3, 'valid')
    tt = np.linspace(0, 1, 60)
    at = lambda t, x: (x, float(np.interp(t, tt, ys)), float(np.interp(t, tt, zs)))
    hw = 1.55
    amb_ = lambda p: lerp3('#ffa21a', '#d65c06', np.clip(0.45 + 0.35 * np.sin(p[:, 0] * 1.6 + p[:, 1] * 0.9) + 0.18 * np.sin(p[:, 1] * 2.6), 0, 1))
    r.surf(lambda t, x: at(t, x), tt[::2], np.linspace(-hw, hw, 9), pcol=amb_, two=True, spec=1.0, emit=0.42)
    r.draw(cv, ol=0.70, ground=0.0, gsh=0.60)
    # its gloss: long lights that follow the fall of the sheet, a bright cut edge on the left
    T1 = np.linspace(0.13, 0.97, 22)
    for x, w0, a in ((-0.98, 0.130, 0.56), (-0.62, 0.050, 0.42), (0.95, 0.080, 0.24)):
        L = [cam(*at(t, x - w0)) for t in T1]
        R_ = [cam(*at(t, x + w0)) for t in T1]
        cv.add('#fff0b8', blur(poly([(p[0], p[1] - 0.002) for p in L] + [(p[0], p[1] - 0.002) for p in R_[::-1]]), 0.006) * a)
    m = poly([cam(*at(t, -hw)) for t in T1] + [cam(*at(t, hw)) for t in T1[::-1]])
    v0 = cam(*at(0.33, 0))[1]
    cv.add('#fff4c8', m * np.exp(-((YN - v0 - 0.010 * np.sin(XN * 14)) / 0.022) ** 2) * 0.62)                 # where it bends over
    E = [cam(*at(t, -hw)) for t in T1]
    cv.over('#fff4c4', KP.tube(E, list(np.linspace(0.009, 0.020, len(E)))) * 0.95)
    E = [cam(*at(t, hw)) for t in T1]
    cv.over('#a84c04', KP.tube(E, list(np.linspace(0.006, 0.012, len(E)))) * 0.80)
    # the snow: a ridge on the upper roller, big flakes in the still air
    rng = np.random.default_rng(103)
    B = []
    for i, x in enumerate(np.linspace(-LL + 0.10, LL - 0.10, 17)):
        u, v = cam(x, 0.10, z2 + Rr * 0.97)
        q_ = 0.024 + 0.022 * math.sin(math.pi * i / 16) + rng.uniform(-0.004, 0.006)
        B += [(u, v - 0.30 * q_, q_), (u + rng.uniform(-0.012, 0.012), v - 0.95 * q_, 0.66 * q_)]
    heap(cv, B, '#f0985a', '#8a3414', rough=0.35, seed=66, deep='#5a1c0a', k=1.15)
    for i in range(64):
        x, y = rng.uniform(0.02, 0.98), rng.uniform(0.02, 0.62)
        if y > 0.24 and 0.14 < x < 0.88:
            continue
        s = rng.uniform(0.0085, 0.0175)
        a = rng.uniform(0, 60)
        m = union(*[rot(rect(x - s, y - 0.24 * s, x + s, y + 0.24 * s), a + 60 * k, x, y) for k in range(3)])
        cv.over('#3c1608', np.clip(blur(shift(m, 0.002, 0.003), 0.003) * 1.6, 0, 1) * 0.45)
        cv.over(('#ff9c58', '#e87432', '#ffbe88')[i % 3], m)
    return fin(cv, 'copper')


@reg
def fb5_titan_cryovolcanic_tap():
    """an ice volcano with its slow white lava; a pipe wound with red coils draws the warmth out of it"""
    cv = Canvas(7204)
    sky2(cv, '#4a3c44', '#a87050', '#e8a868', 0.38, 0.74)
    n = samp(tile(1.8, 660), XN * 0.45, YN * 1.2)
    cv.over('#d8a078', np.clip(n * 0.6, 0, 1) * 0.40)
    cv.over('#4a3038', np.clip(-n * 0.6 - 0.05, 0, 1) * 0.40)
    K.mountains(cv, 0.700, '#8a6a62', 5, 0.10, snow=False)
    # steam from the crater
    for i, (x, y, q) in enumerate(((0.400, 0.185, 0.050), (0.425, 0.130, 0.062), (0.470, 0.080, 0.075), (0.545, 0.045, 0.080), (0.640, 0.020, 0.085))):
        puffs(cv, [(x, y, q), (x - 0.6 * q, y + 0.3 * q, 0.7 * q), (x + 0.6 * q, y + 0.2 * q, 0.75 * q)], '#fff4e8', '#b89088', 680 + i, a=0.90 - 0.10 * i, soft=0.018)
    # the cone
    cone = KP.curve_m([(-0.12, 0.90), (0.02, 0.720), (0.14, 0.530), (0.245, 0.340), (0.305, 0.232), (0.345, 0.212), (0.400, 0.222), (0.455, 0.210), (0.500, 0.236), (0.570, 0.360), (0.670, 0.545), (0.800, 0.730), (0.96, 0.90), (0.9, 1.1), (-0.1, 1.1)], 8)
    t = samp(tile(1.3, 661), XN * 0.9, YN * 1.1)
    ax = 0.400
    s_ = np.clip((XN - ax) / (0.10 + 0.55 * np.clip(YN - 0.21, 0, 1)), -1, 1)
    rid = 0.10 * np.sin(s_ * 13 + 1.6 * t) + 0.06 * np.sin(s_ * 29 + 2.2 * t)
    l = np.clip(0.62 - 0.50 * s_ + rid + 0.10 * t, 0, 1)
    cv.mul(np.clip(blur(cone, 0.020) - cone, 0, 1), 0.35)
    cv.over('#2a2838', np.clip(blur(cone, 0.005) * 2.2, 0, 1) * 0.55)
    cv.over(np.clip(lerp3('#35446c', '#aebfda', l), 0, 1).astype(np.float32), cone)
    cv.over('#e0986a', cone * np.clip(s_ * 1.2 - 0.35, 0, 1) * 0.28)
    # the flow: thick lobes, white as milk
    F = [([(0.392, 0.225), (0.352, 0.350), (0.362, 0.460), (0.300, 0.590), (0.262, 0.700), (0.215, 0.830)], [0.066, 0.052, 0.060, 0.074, 0.100, 0.190]),
         ([(0.420, 0.228), (0.452, 0.350), (0.436, 0.470), (0.482, 0.590), (0.474, 0.676)], [0.054, 0.042, 0.050, 0.054, 0.074]),
         ([(0.366, 0.228), (0.300, 0.350), (0.272, 0.450), (0.212, 0.560), (0.196, 0.620)], [0.050, 0.038, 0.044, 0.052, 0.066]),
         ([(0.440, 0.230), (0.512, 0.340), (0.532, 0.425)], [0.046, 0.034, 0.052]),
         ([(0.348, 0.500), (0.388, 0.600), (0.374, 0.700), (0.412, 0.830)], [0.042, 0.042, 0.054, 0.110])]
    fl = Z()
    for P, w in F:
        fl = np.maximum(fl, KP.tube(P, w))
    cv.over('#3c5078', np.clip(blur(shift(fl, 0.008, 0.008), 0.007) * 1.6, 0, 1) * cone * 0.75)
    h = blur(fl, 0.016)
    gx, gy = np.gradient(h, axis=1) * U, np.gradient(h, axis=0) * U
    lob = 0.5 + 0.5 * np.sin(YN * 62 + 9 * np.abs(XN - 0.32) + 2.0 * t)
    q = np.clip(0.74 + 0.045 * (gx * 0.7 + gy * 0.6) + 0.22 * (lob - 0.5), 0, 1)
    cv.over(np.clip(lerp3('#8fb0d4', '#ffffff', q), 0, 1).astype(np.float32), fl)
    cv.over('#16203a', ell(0.400, 0.226, 0.070, 0.017))
    cv.over('#d8f4ff', ell(0.400, 0.233, 0.054, 0.010))
    cv.glow(ell(0.400, 0.228, 0.050, 0.010), '#a8e4ff', 0.024, 0.8)
    # ice plain
    gm = KP.curve_m([(-0.3, 0.850), (0.10, 0.845), (0.35, 0.868), (0.65, 0.838), (1.3, 0.850), (1.3, 1.3), (-0.3, 1.3)])
    cv.shape(gm, np.clip(vgrad('#c8cfd8', '#5c5a70', 0.84, 1.0) * (1 + 0.16 * samp(tile(1.2, 662), XN * 1.0, YN * 3.0)[..., None]), 0, 1).astype(np.float32), bevel=0.012, gloss=0.2, shadow=0.0, outline=0.35)
    # --- the tap: a big pipe that comes out of the flank, red coils round it
    A, B = np.array([0.560, 0.560]), np.array([0.835, 0.800])
    d = (B - A) / np.linalg.norm(B - A)
    cv.shape(rot(ell(A[0] - 0.008, A[1] - 0.007, 0.040, 0.098), -41, A[0] - 0.008, A[1] - 0.007), '#c4ccd8', bevel=0.022, gloss=0.6, shadow=0.45)
    cv.shape(rot(ell(A[0] + 0.004, A[1] + 0.004, 0.026, 0.068), -41, A[0] + 0.004, A[1] + 0.004), '#2a3040', bevel=0.008, gloss=0.2, shadow=0.0)
    pipe = np.clip(KP.tube([tuple(A), tuple(B)], [0.094, 0.104]) * np.clip(((XN - A[0]) * d[0] + (YN - A[1]) * d[1] + 0.012) * U, 0, 1), 0, 1)
    k = ((XN - A[0]) * -d[1] + (YN - A[1]) * d[0]) / 0.050                      # across the pipe: -1 (above) .. 1
    cv.mul(np.clip(blur(shift(pipe, 0.010, 0.026), 0.014) - pipe, 0, 1), 0.45)
    cv.over('#14161e', np.clip(blur(pipe, 0.005) * 2.2, 0, 1) * 0.7)
    cv.over(stops(k, [(-1, '#d8e0e8'), (-0.45, '#ffffff'), (0.15, '#aab4c0'), (0.75, '#5a6474'), (1, '#4a3a44')]), pipe)
    L = float(np.linalg.norm(B - A))
    for i in range(6):                               # coils: each a bent bar over the pipe
        f = 0.13 + i * 0.140
        c = A + d * L * f
        nrm = np.array([d[1], -d[0]])
        P = [tuple(c + nrm * 0.062 - d * 0.018), tuple(c + nrm * 0.030 + d * 0.004), tuple(c - nrm * 0.030 + d * 0.014), tuple(c - nrm * 0.064 + d * 0.006)]
        m = KP.tube(P, [0.026, 0.028, 0.028, 0.026])
        cv.glow(m, '#ff3a14', 0.030, 0.95)
        cv.over('#4a0c08', np.clip(blur(m, 0.004) * 2, 0, 1) * 0.6)
        cv.over(stops(k, [(-1.3, '#ff7a3a'), (-0.5, '#ffd0a0'), (0.1, '#ff5a24'), (1.2, '#c01c0c')]), m)
    # the station that lives on the warmth
    cv.shape(rrect(0.735, 0.760, 0.975, 0.905, 0.014), vgrad('#e8dcd0', '#a08c88', 0.76, 0.90), bevel=0.022, gloss=0.3, shadow=0.45)
    cv.shape(poly([(0.715, 0.768), (0.755, 0.715), (1.0, 0.715), (1.0, 0.768)]), '#c84a24', bevel=0.014, gloss=0.35, shadow=0.35)
    w = union(rrect(0.775, 0.800, 0.822, 0.848, 0.006), rrect(0.850, 0.800, 0.897, 0.848, 0.006))
    cv.glow(w, '#ffb030', 0.022, 1.0)
    cv.over('#ffe08a', w)
    cv.over('#8a5a3a', union(rect(0.796, 0.800, 0.801, 0.848), rect(0.871, 0.800, 0.876, 0.848)))
    cv.shape(rrect(0.905, 0.640, 0.945, 0.722, 0.006), '#8a7470', bevel=0.012, gloss=0.3, shadow=0.3)
    puffs(cv, [(0.930, 0.610, 0.030), (0.952, 0.570, 0.036), (0.985, 0.525, 0.040)], '#fff0e0', '#b8948c', 691, a=0.88, soft=0.014)
    return fin(cv, 'copper')


def _refinery(r, lamps):
    """four columns on a quay; the lake begins at y = -1.0; lamps collects the places of the lights"""
    r.box(-6, 6, -1.0, 4.0, -0.4, 0.22, '#5a7078')
    r.box(-6, 6, -1.06, -0.94, 0.10, 0.30, '#d8a040')
    C4 = [(-2.05, 0.6, 3.9, 0.46), (-0.62, 1.3, 5.35, 0.52), (0.82, 0.5, 4.6, 0.48), (2.12, 1.2, 3.35, 0.44)]
    for i, (x, y, h, q) in enumerate(C4):
        r.cyl((x, y, 0.2), (x, y, h), q, None, ('#d4e4e8', '#e8f0f0', '#c4d8dc', '#dce8ea')[i], n=36, spec=0.6)
        r.cyl((x, y, h), (x, y, h + 0.32), q, q * 0.35, '#e8923c', n=36, spec=0.5)
        r.cyl((x, y, h + 0.30), (x, y, h + 0.75), 0.10, None, '#8aa0a8', n=12)
        r.cyl((x, y, 0.2), (x, y, 0.62), q + 0.10, None, '#48626c', n=36)
        n = int(h / 1.15)
        for k in range(1, n + 1):
            z = 0.35 + (h - 0.75) * k / n
            r.hoop((x, y, z), (0, 0, 1), q + 0.24, q - 0.02, 0.09, '#4a646e', n=36)
            for t in range(9):                       # railing
                a = math.radians(200 + 20 * t)
                r.beam((x + (q + 0.22) * math.cos(a), y + (q + 0.22) * math.sin(a), z), (x + (q + 0.22) * math.cos(a), y + (q + 0.22) * math.sin(a), z + 0.26), 0.035, '#e8c070', cast=False)
            r.torus((x, y, z + 0.27), (0, 0, 1), q + 0.22, 0.025, '#e8c070', n=30, m=5, cast=False)
            for a in (232, 304):
                a = math.radians(a)
                lamps.append((x + (q + 0.30) * math.cos(a), y + (q + 0.30) * math.sin(a), z - 0.10))
        a = math.radians(292)                        # the ladder
        ux, uy = math.cos(a), math.sin(a)
        for d in (-0.10, 0.10):
            r.beam((x + (q + 0.07) * ux - uy * d, y + (q + 0.07) * uy + ux * d, 0.5), (x + (q + 0.07) * ux - uy * d, y + (q + 0.07) * uy + ux * d, h), 0.045, '#2c4048', cast=False)
        for z in np.arange(0.6, h, 0.19):
            r.beam((x + (q + 0.07) * ux - uy * 0.10, y + (q + 0.07) * uy + ux * 0.10, z), (x + (q + 0.07) * ux + uy * 0.10, y + (q + 0.07) * uy - ux * 0.10, z), 0.035, '#2c4048', cast=False)
        lamps.append((x, y, h + 0.82))
    p = '#8ab0b4'
    r.pipe([(-2.05, 0.2, 3.3), (-1.35, 0.0, 3.3), (-1.35, 0.0, 0.75), (-6, 0.0, 0.75)], 0.11, p, n=12)
    r.pipe([(-0.62, 0.8, 4.7), (0.12, 0.2, 4.7), (0.12, 0.2, 2.6), (0.82, 0.2, 2.6)], 0.11, '#e8923c', n=12)
    r.pipe([(0.82, 0.1, 3.9), (1.50, -0.1, 3.9), (1.50, -0.1, 1.9), (2.12, 0.6, 1.9)], 0.11, p, n=12)
    r.pipe([(-6, -0.55, 0.52), (6, -0.55, 0.52)], 0.10, '#e8923c', n=12)
    r.pipe([(-6, -0.30, 0.80), (6, -0.30, 0.80)], 0.10, p, n=12)
    for x in np.arange(-2.9, 3.0, 1.15):
        r.beam((x, -0.42, 0.2), (x, -0.42, 0.95), 0.10, '#48626c')
        lamps.append((x + 0.3, -1.0, 0.44))


@reg
def fb7_titan_feedstock_refinery():
    """four columns at the edge of a methane lake; every lamp burns twice"""
    cv = Canvas(7206)
    cam = Cam((0.22, -10.6, 1.05), yaw=-1.0, pitch=0.0, f=1.22, c=(0.5, 0.590))
    hz = 0.590
    cv.fill(vgrad('#04161e', '#1c6470', 0.0, hz))
    n = samp(tile(1.8, 670), XN * 0.45, YN * 1.2)
    cv.over('#2f8a8c', np.clip(n * 0.6, 0, 1) * np.clip((YN - 0.1) / 0.5, 0, 1) * 0.50)
    cv.add('#e88a2c', np.exp(-((YN - hz) / 0.10) ** 2) * np.clip(1 - np.abs(XN - 0.5) / 0.75, 0, 1) * 0.32)
    keep = cv.img.copy()
    K.planet(cv, 0.830, 0.165, 0.070, 'saturn')
    cv.img = (cv.img * 0.42 + keep * 0.58).astype(np.float32)
    K.hills(cv, hz - 0.012, '#0e3a42', 0.012, 4)
    lake = vgrad('#0e4650', '#020c12', hz, 1.0)
    cv.over(lake, band(hz, 1.1))
    sun = (-0.66, -0.46, 0.50)
    kw = dict(amb=0.36, dif=0.62, sunc=(0.72, 0.98, 1.08), skyc=(0.62, 0.98, 1.10), gndc=(1.05, 0.78, 0.50))
    L1, L2_ = [], []
    vq = cam(0, -1.0, 0)[1]                          # the water line at the quay
    rm = mirror_r3(cam, sun, **kw)
    with flipped(rm):
        _refinery(rm, L2_)
    rm.lamps += [((x, y - 0.8, -z), '#ffa040', 0.5, 0.6) for x, y, z in L2_[::3]]
    rm.draw(cv, ol=0.0, halo=0.4, m=(np.clip((YN - vq) * U, 0, 1) * (0.74 - 0.34 * np.clip((YN - vq) / 0.33, 0, 1))).astype(np.float32))
    r = R3(cam, sun=sun, **kw)
    _refinery(r, L1)
    r.lamps += [((x, y - 0.8, z), '#ffa040', 0.62, 0.62) for x, y, z in L1[::2]]
    r.draw(cv, ol=0.70, m=np.clip((vq + 0.002 - YN) * U, 0, 1).astype(np.float32))
    cv.over('#8fe0e0', rect(-0.3, vq - 0.003, 1.3, vq + 0.004) * 0.55)
    for x, y, z in L1:
        for s_, a in ((1, 1.0), (-1, 0.72)):
            u, v = cam(x, y, z * s_)
            if s_ < 0 and v < vq + 0.006 or not (0.0 < u < 1.0):
                continue
            q = 0.0105 if s_ > 0 else 0.0095
            m = ell(u, v, q) if s_ > 0 else ell(u, v, q * 0.85, q * 1.7)
            cv.glow(m, '#ff9a24', 0.022, 1.15 * a)
            cv.over('#ffe08a', m * a)
            cv.over('#fffbe0', ell(u, v, q * 0.5) * a)
    w = samp(tile(1.3, 671), XN * 0.6, YN * 5.0)     # one breath of wind on the water, nothing more
    cv.mul(band(vq + 0.01, 1.1) * np.clip(np.abs(w) - 0.75, 0, 1), 0.35)
    return fin(cv, 'copper')


@reg
def fb7_titan_polymer_combine():
    """a ribbon runs off its spool, creases itself like paper and closes into a girder"""
    cv = Canvas(7207)
    cv.fill('#2c4c94')
    cam = Cam((0.9, -8.4, 4.4), yaw=-2.5, pitch=-17.0, f=1.24, c=(0.535, 0.475))
    gx, gy, t, gm = ground(cv, cam, '#22386a', '#0d1a3c', rough=0.10, seed=81, scale=0.5, far='#2c4c94', fard=(4.0, 20.0))
    g = np.maximum(np.clip(1 - np.abs((gx / 1.1) % 1 - 0.5) / 0.018, 0, 1), np.clip(1 - np.abs((gy / 1.1) % 1 - 0.5) / 0.024, 0, 1))
    cv.add('#5a8ae0', g * gm * np.clip(1.2 - t / 16, 0, 1) * 0.30)
    r = R3(cam, sun=(-0.42, -0.60, 0.68), amb=0.42, dif=1.00, skyc=(0.90, 0.98, 1.20), gndc=(0.85, 0.85, 1.10))
    p = 0.56
    P = np.array([(-1.75, 2.7, 3.47), (-1.36, 2.25, 3.42), (-0.95, 1.78, 3.06), (-0.55, 1.32, 2.50), (-0.18, 0.88, 1.98), (0.18, 0.44, 1.60), (0.54, 0.0, 1.36), (0.90, -0.46, 1.24), (1.26, -0.92, 1.18), (1.62, -1.38, 1.16), (1.98, -1.84, 1.15), (2.36, -2.32, 1.15)])
    n = len(P) - 1
    TT = np.r_[np.linspace(0, 3, 13), np.linspace(3, n, 17)[1:]]
    pos = lambda q: np.array([np.interp(q, range(n + 1), P[:, i]) for i in range(3)])

    def frame(q):
        d = _n(pos(min(q + 0.7, n)) - pos(max(q - 0.7, 0)))
        side = _n(np.cross(d, (0, 0, 1)))
        return d, side, np.cross(side, d)

    def section(q):
        """the six edges of the five panels: flat at first, then a closed box"""
        f = float(np.clip((q - 2.8) / 4.6, 0, 1))
        th = math.radians(90 * (f * f * (3 - 2 * f)))
        d, s_, up = frame(q)
        c = pos(q)
        a1, b1 = c + s_ * p / 2, c - s_ * p / 2
        a2 = a1 + (s_ * math.cos(th) + up * math.sin(th)) * p
        a3 = a2 + (s_ * math.cos(2 * th) + up * math.sin(2 * th)) * p * 0.47
        b2 = b1 + (-s_ * math.cos(th) + up * math.sin(th)) * p
        b3 = b2 + (-s_ * math.cos(2 * th) + up * math.sin(2 * th)) * p * 0.47
        return [b3, b2, b1, a1, a2, a3]
    Sx = [section(q) for q in TT]
    for i in range(len(TT) - 1):
        fold = float(np.clip((TT[i] - 2.4) / 1.6, 0, 1))
        for k in range(5):
            a, b, c, d = Sx[i][k], Sx[i][k + 1], Sx[i + 1][k + 1], Sx[i + 1][k]
            c1, c2 = mix('#ff9418', '#ffc256', fold), mix('#ff9418', '#e86a08', fold)      # paper that has been folded: light and dark facets
            tri = ((a, b, c), (a, c, d)) if (i + k) % 2 else ((a, b, d), (b, c, d))
            for j, T_ in enumerate(tri):
                r.face(T_, c1 if (j + (i + k) % 2) % 2 else c2, two=True, spec=0.5, emit=0.12)
    # the spool: two flanges, the ribbon wound round it
    d0, s0, u0 = _n([0.62, -0.78, 0.0]), _n(np.cross(_n([0.62, -0.78, 0.0]), (0, 0, 1))), np.array([0, 0, 1.0])
    cc = pos(0) - u0 * 0.985
    w = 2 * p + 0.12
    r.cyl(tuple(cc - s0 * (w - 0.10)), tuple(cc + s0 * (w - 0.10)), 0.965, None, '#ff9418', n=60, caps='', spec=0.5, emit=0.10)
    for q in (-1, 1):
        r.hoop(tuple(cc + s0 * q * w), tuple(s0), 1.36, 0.86, 0.13, '#f4f7fb', n=64, spec=0.6)
        r.cyl(tuple(cc + s0 * q * (w - 0.05)), tuple(cc + s0 * q * (w + 0.03)), 0.88, None, '#5f7cb4', n=48)
        for i in range(5):
            a = math.radians(72 * i + 20)
            e = d0 * math.cos(a) + u0 * math.sin(a)
            o = cc + s0 * q * (w + 0.07)
            r.beam(tuple(o + e * 0.22), tuple(o + e * 0.90), 0.17, '#f4f8fc', h=0.08)
        r.cyl(tuple(cc + s0 * q * (w - 0.05)), tuple(cc + s0 * q * (w + 0.24)), 0.26, None, '#ff7a2a', n=28, spec=0.6)
        o = cc + s0 * q * (w + 0.30)
        for e in (-0.62, 0.62):
            r.beam(tuple(o), tuple(np.array([o[0], o[1], 0.0]) + d0 * e), 0.20, '#6f8cc8')
    for q in (6.6, 10.2):                            # trestles
        d, s_, up = frame(q)
        c = pos(q) - up * 0.10
        r.beam(tuple(c - s_ * 0.52), tuple(c + s_ * 0.52), 0.15, '#dfe6f0')
        for e in (-1, 1):
            o = c + s_ * e * 0.44
            r.beam(tuple(o), (o[0] + s_[0] * e * 0.22, o[1] + s_[1] * e * 0.22, 0.0), 0.13, '#6f8cc8')
    r.draw(cv, ground=0.0, gsh=0.62, ol=0.80)
    # the creases: lines of light where the surface can be seen
    for k in (1, 2, 3, 4):
        m = Z()
        last = None
        for i in range(10, len(TT)):
            v3 = Sx[i][k]
            z = float(cam.M[2] @ (v3 - cam.e))
            u, v = cam(*v3)
            iy, ix = int(np.clip(v * U, 0, H - 1)), int(np.clip(u * U, 0, W - 1))
            ok = float(r.iz[iy, ix]) * z < 1.03
            if last is not None and ok and last[1]:
                m = np.maximum(m, line([last[0], (u, v)], 0.0080))
            last = ((u, v), ok)
        cv.over('#fff4cc', m * 0.85)
    E = [cam(*q) for q in Sx[-1]]                    # the finished end: a square of light
    cv.over('#fff4cc', line(E, 0.0105) * 0.95)
    for x, y, q in ((E[4][0], E[4][1], 0.055), (*cam(*Sx[12][1]), 0.040)):
        for a in (0, 90):
            cv.add('#fff4d0', blur(rot(ell(x, y, q, 0.0045), a, x, y), 0.0018) * 0.95)
    return fin(cv, 'copper')


@reg
def fb7_titan_carbon_megaworks():
    """six works, one ring: the black balls of carbon run round and none is lost"""
    cv = Canvas(7208)
    cam = Cam((0.0, -5.6, 7.3), yaw=0, pitch=-52.0, f=1.42, c=(0.50, 0.50))
    cv.fill('#c89a62')
    gx, gy, t, gm = ground(cv, cam, '#e2b67c', '#c48e54', rough=0.07, seed=91, scale=0.30)
    d = np.hypot(gx, gy)
    cv.over('#8a5a30', np.clip(1 - np.abs(d - 1.05) / 0.05, 0, 1) * 0.35)
    e_ = 0.80 + 0.07 * np.sin(np.arctan2(gy, gx) * 3 + 1) + 0.04 * np.sin(np.arctan2(gy, gx) * 2 + 2)
    lk = np.clip((e_ - d) / 0.03 + 0.5, 0, 1)
    cv.over(vgrad('#3a7088', '#10242e', 0.40, 0.60), lk)                       # a small lake of methane
    cv.over('#ffd89a', lk * blur(np.clip(1 - np.hypot((XN - 0.455) / 0.060, (YN - 0.455) / 0.012), 0, 1), 0.003) * 0.9)
    cv.over('#ffe4b0', np.clip(1 - np.abs(e_ - d) / 0.045, 0, 1) * 0.75)
    r = R3(cam, sun=(-0.60, -0.10, 0.62), amb=0.44, dif=0.95, skyc=(1.05, 0.96, 0.84), gndc=(1.10, 0.86, 0.60))
    R = 2.36
    cn = [(R * math.cos(math.radians(60 * i + 30)), R * math.sin(math.radians(60 * i + 30))) for i in range(6)]
    zp = 0.50
    for i in range(6):                               # stands under the ring
        a, b = np.array(cn[i]), np.array(cn[(i + 1) % 6])
        for f in (0.36, 0.64):
            q = a + (b - a) * f
            r.beam((q[0], q[1], 0), (q[0], q[1], zp - 0.18), 0.12, '#6a5a50')
    kinds = 'dtsctk'
    for i, (x, y) in enumerate(cn):                  # the works: each a different one
        with r.at(x, y, 0, yaw=0, k=0.92):
            r.cyl((0, 0, 0), (0, 0, 0.14), 0.62, None, '#8a7462', n=30, cap='#b89c80')
            k = kinds[i]
            r.cyl((0, 0, 0.16), (0, 0, 0.72), 0.42, None, '#f4efe4', n=28)
            if k == 'd':
                r.ball((0, 0, 0.72), 0.42, '#3fa0a8', spec=0.7)
            elif k == 't':
                r.cyl((0, 0, 0.72), (0, 0, 1.35), 0.32, 0.24, '#e2602c', n=26)
                r.cyl((0, 0, 1.35), (0, 0, 1.42), 0.29, None, '#f4efe4', n=26, cap='#2c2420')
            elif k == 's':
                r.box(-0.34, 0.34, -0.34, 0.34, 0.72, 1.02, '#e8a42c')
                r.box(-0.20, 0.20, -0.20, 0.20, 1.02, 1.28, '#f4efe4')
            elif k == 'c':
                for q in (-0.20, 0.20):
                    r.cyl((q, 0, 0.72), (q, 0, 1.50), 0.15, 0.12, '#e2602c', n=20)
                    r.cyl((q, 0, 1.50), (q, 0, 1.56), 0.15, None, '#f4efe4', n=20, cap='#2c2420')
            else:
                r.cyl((0, 0, 0.72), (0, 0, 0.92), 0.46, 0.10, '#3f8a5a', n=26)
                r.cyl((0, 0, 0.92), (0, 0, 1.12), 0.08, None, '#f4efe4', n=12)
    for i in range(6):                               # collars where the pipe enters
        a, b = np.array(cn[i]), np.array(cn[(i + 1) % 6])
        u = (b - a) / np.linalg.norm(b - a)
        for q in (a + u * 0.52, b - u * 0.52):
            r.cyl((q[0] - u[0] * 0.07, q[1] - u[1] * 0.07, zp), (q[0] + u[0] * 0.07, q[1] + u[1] * 0.07, zp), 0.385, None, '#f0a82a', n=24)
    r.draw(cv, ground=0.0, gsh=0.46)
    # the glass pipes with the balls in them, far sides first
    S = sorted(range(6), key=lambda i: -(cn[i][1] + cn[(i + 1) % 6][1]))
    for i in S:
        a, b = np.array(cn[i]), np.array(cn[(i + 1) % 6])
        u = (b - a) / np.linalg.norm(b - a)
        A, B = a + u * 0.58, b - u * 0.58
        pa, pb = np.array(cam(A[0], A[1], zp)), np.array(cam(B[0], B[1], zp))
        wa, wb = 0.325 * cam.size(A[0], A[1], zp), 0.325 * cam.size(B[0], B[1], zp)
        e = (pb - pa) / np.linalg.norm(pb - pa)
        nn = np.array([-e[1], e[0]])
        if nn[1] > 0:
            nn = -nn                                 # nn: up in the picture
        Q = [tuple(pa + nn * wa), tuple(pb + nn * wb), tuple(pb - nn * wb), tuple(pa - nn * wa)]
        m = poly(Q)
        sh = poly([tuple(np.array(cam(A[0] + 0.30, A[1] + 0.05, 0)) + nn * wa), tuple(np.array(cam(B[0] + 0.30, B[1] + 0.05, 0)) + nn * wb), tuple(np.array(cam(B[0] + 0.30, B[1] + 0.05, 0)) - nn * wb), tuple(np.array(cam(A[0] + 0.30, A[1] + 0.05, 0)) - nn * wa)])
        cv.mul(blur(sh, 0.006) * (1 - np.clip(r.a, 0, 1)), 0.34)
        cv.over('#4a2c14', np.clip(blur(m, 0.005) * 2.0, 0, 1) * 0.60)
        cv.over('#e4f0ee', m * 0.72)
        nb = 3
        for k in range(nb):                          # the balls: all go the same way round
            f = (k + 0.5) / nb
            x, y = A + (B - A) * f
            uu, vv = cam(x, y, zp)
            s = cam.size(x, y, zp)
            tr = KP.tube([(uu - e[0] * 0.26 * s, vv - e[1] * 0.26 * s), (uu, vv)], [0.14 * s, 0.42 * s])
            cv.over('#6a5a50', tr * m * 0.45)
            orb(cv, uu, vv, 0.255 * s, '#1a1920', amb=0.45, spec=1.0, rim=0.7, ol=0.4, rimc='#ffe0b0')
        cv.over('#ffffff', poly([tuple(pa + nn * wa * 0.70), tuple(pb + nn * wb * 0.70), tuple(pb + nn * wb * 0.40), tuple(pa + nn * wa * 0.40)]) * 0.60)
        for q in (1.0, -1.0):
            cv.over('#fbffff', line([tuple(pa + nn * wa * q), tuple(pb + nn * wb * q)], 0.0065) * 0.90)
    # steam from two of the works
    for i in (1, 3):
        u, v = cam(cn[i][0], cn[i][1], 1.62)
        for k, (q, a) in enumerate(((0.020, 0.80), (0.026, 0.65), (0.034, 0.45))):
            puffs(cv, [(u + 0.018 * k, v - 0.026 * k, q)], '#fff6e4', '#c8a888', 700 + i * 5 + k, a=a, soft=0.014)
    cv.over('#e0b078', np.clip(samp(tile(1.8, 690), XN * 0.5, YN * 0.6) * 0.5, 0, 1) * 0.35)
    return fin(cv, 'copper')
