"""FutureBuildings icons, list f: buildings of the orbital cities, first part (36 icons).

Machines and structures are built in three dimensions: S3 is a small z-buffer for round bars, balls and curved sheets, drawn finer
than the picture and lit per pixel.  People, plants, hands and faces are painted flat with the usual kit.
"""
import math
import os
import numpy as np
import cv2
from numba import njit
from paint import *
import paint as _P
import kit as K
import kit_extra as X
import kit_people as KP
from kit_scenery import crown
from icons_r9_guard import T, lell, lpoly, rpt, dots, lines, lumpy, sph, ball, glint, flare, clip_draw
from icons_r9_port import ghost

ICONS = {}
CACHE = 'NUMBA_CACHE_DIR' in os.environ              # keep the compiled loops only where a folder for them is named


def reg(f):
    ICONS[f.__name__] = f
    return f


# ================================================================================================ light
def _unit(v):
    v = np.asarray(v, np.float64)
    return v / math.sqrt(float((v * v).sum()))


LV = _unit((-0.50, -0.66, 0.60))                     # towards the light: upper left, in front


def lit(nx, ny, nz, col, amb=0.24, dif=0.92, spec=0.35, sp=22, light=LV):
    """colour field of a surface with the normals nx, ny, nz (z towards the viewer)"""
    lam = np.clip(nx * light[0] + ny * light[1] + nz * light[2], 0, 1)
    h = _unit((light[0], light[1], light[2] + 1.0))
    s = np.clip(nx * h[0] + ny * h[1] + nz * h[2], 0, 1) ** sp
    base = col if isinstance(col, np.ndarray) and col.ndim == 3 else C(col)
    return np.clip(base * (amb + dif * lam)[..., None] + spec * s[..., None], 0, 1).astype(np.float32)


def put(cv, m, c, sh=0.0, ol=0.5, ow=0.008):
    """a piece that is already lit: contour and cast shadow only"""
    cv.shape(m, c, bevel=0, gloss=0, shadow=sh, outline=ol, ow=ow, grad=0)


def cyl(cv, a, b, wa, wb=None, col='#d0d6de', amb=0.24, dif=0.92, spec=0.45, sp=22, sh=0.2, ol=0.5, ow=0.008, m=None, light=LV):
    """a round bar or cone seen from the side, from a (width wa) to b (width wb); returns (mask, t along it, v across it)"""
    wb = wa if wb is None else wb
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    px, py = -uy, ux
    t = ((XN - a[0]) * ux + (YN - a[1]) * uy) / L
    w = 0.5 * (wa + (wb - wa) * np.clip(t, 0, 1))
    v = np.clip(((XN - a[0]) * px + (YN - a[1]) * py) / np.maximum(w, 1e-5), -1, 1)
    if m is None:
        m = poly([(a[0] + px * wa / 2, a[1] + py * wa / 2), (b[0] + px * wb / 2, b[1] + py * wb / 2), (b[0] - px * wb / 2, b[1] - py * wb / 2), (a[0] - px * wa / 2, a[1] - py * wa / 2)])
    c = col(t, v) if callable(col) else col
    put(cv, m, lit(px * v, py * v, np.sqrt(1 - v * v), c, amb, dif, spec, sp, light), sh, ol, ow)
    return m, t, v


def ss(a, b, x):
    """smooth step"""
    t = np.clip((x - a) / (b - a), 0, 1)
    return (t * t * (3 - 2 * t)).astype(np.float32) if isinstance(t, np.ndarray) else t * t * (3 - 2 * t)


def f32(a):
    return np.clip(a, 0, 1).astype(np.float32)


def ramp(t, stops):
    """colour field from a scalar field and colour stops [(t, colour), ...]"""
    ts = [q[0] for q in stops]
    cs = np.array([C(q[1]) for q in stops])
    return np.stack([np.interp(t, ts, cs[:, k]) for k in range(3)], -1).astype(np.float32)


def soft_line(cv, pts, w, col, glow=0.02, g=0.9, core='#ffffff', k=1.0):
    """a line of light"""
    m = line(pts, w)
    cv.glow(m, col, glow, g)
    cv.over(col, m * k)
    if core:
        cv.over(core, line(pts, w * 0.45) * k * 0.9)
    return m


def bz(p0, p1, p2, p3, n=30):
    out = []
    for i in range(n + 1):
        t = i / n
        q = 1 - t
        out.append((q ** 3 * p0[0] + 3 * q * q * t * p1[0] + 3 * q * t * t * p2[0] + t ** 3 * p3[0], q ** 3 * p0[1] + 3 * q * q * t * p1[1] + 3 * q * t * t * p2[1] + t ** 3 * p3[1]))
    return out


def spline(pts, n=12):
    """a smooth open curve through points of any dimension"""
    P = np.array(pts, np.float64)
    P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.arange(n) / float(n):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-2])
    return [tuple(float(v) for v in q) for q in out]


# ================================================================================================ three dimensions
@njit(fastmath=True, cache=CACHE)
def _sweep(B, S, col, em, gl):
    """balls S (x, y, z, r in buffer pixels) with the colours col into the buffer B: z, nx, ny, nz, r, g, b, own light, gloss"""
    H, W = B.shape[1], B.shape[2]
    for i in range(S.shape[0]):
        x, y, z, r = S[i, 0], S[i, 1], S[i, 2], S[i, 3]
        r2 = r * r
        for yy in range(max(0, int(y - r)), min(H, int(y + r) + 2)):
            for xx in range(max(0, int(x - r)), min(W, int(x + r) + 2)):
                dx, dy = xx - x, yy - y
                q = dx * dx + dy * dy
                if q < r2:
                    h = math.sqrt(r2 - q)
                    if z + h > B[0, yy, xx]:
                        B[0, yy, xx] = z + h
                        B[1, yy, xx], B[2, yy, xx], B[3, yy, xx] = dx / r, dy / r, h / r
                        B[4, yy, xx], B[5, yy, xx], B[6, yy, xx] = col[i, 0], col[i, 1], col[i, 2]
                        B[7, yy, xx], B[8, yy, xx] = em, gl


@njit(fastmath=True, cache=CACHE)
def _tris(B, P, N, col, I, em, gl):
    """triangles I (index triples) over points P (x, y, z), normals N and colours col"""
    H, W = B.shape[1], B.shape[2]
    for k in range(I.shape[0]):
        a, b, c = I[k, 0], I[k, 1], I[k, 2]
        xa, ya, xb, yb, xc, yc = P[a, 0], P[a, 1], P[b, 0], P[b, 1], P[c, 0], P[c, 1]
        det = (yb - yc) * (xa - xc) + (xc - xb) * (ya - yc)
        if abs(det) < 1e-9:
            continue
        for yy in range(max(0, int(min(ya, yb, yc))), min(H, int(max(ya, yb, yc)) + 2)):
            for xx in range(max(0, int(min(xa, xb, xc))), min(W, int(max(xa, xb, xc)) + 2)):
                u = ((yb - yc) * (xx - xc) + (xc - xb) * (yy - yc)) / det
                v = ((yc - ya) * (xx - xc) + (xa - xc) * (yy - yc)) / det
                w = 1 - u - v
                if u < -1e-4 or v < -1e-4 or w < -1e-4:
                    continue
                z = u * P[a, 2] + v * P[b, 2] + w * P[c, 2]
                if z > B[0, yy, xx]:
                    B[0, yy, xx] = z
                    nx, ny, nz = u * N[a, 0] + v * N[b, 0] + w * N[c, 0], u * N[a, 1] + v * N[b, 1] + w * N[c, 1], u * N[a, 2] + v * N[b, 2] + w * N[c, 2]
                    if nz < 0:
                        nx, ny, nz = -nx, -ny, -nz
                    q = math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-9
                    B[1, yy, xx], B[2, yy, xx], B[3, yy, xx] = nx / q, ny / q, nz / q
                    for j in range(3):
                        B[4 + j, yy, xx] = u * col[a, j] + v * col[b, j] + w * col[c, j]
                    B[7, yy, xx], B[8, yy, xx] = em, gl


class S3:
    """A small z-buffer.  World axes as on the picture (x right, y down, z towards the viewer), then turned by yaw (about the
    upright axis), pitch (about the level axis, positive = we look from above) and roll (on the picture, counter-clockwise)."""

    def __init__(self, cx=0.5, cy=0.5, s=1.0, yaw=0.0, pitch=0.0, roll=0.0, dist=None, n=2):
        self.cx, self.cy, self.s, self.dist, self.q = cx, cy, s, dist, n
        a, b, c = [math.radians(v) for v in (yaw, pitch, roll)]
        Ry = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
        Rx = np.array([[1, 0, 0], [0, math.cos(b), math.sin(b)], [0, -math.sin(b), math.cos(b)]])
        Rz = np.array([[math.cos(c), math.sin(c), 0], [-math.sin(c), math.cos(c), 0], [0, 0, 1]])
        self.R = Rz @ Rx @ Ry
        self.clear()

    def clear(self):
        self.B = np.zeros((9, H * self.q, W * self.q), np.float32)
        self.B[0] = -1e9

    def pr(self, p):
        """points -> (x, y, z, size factor) in picture units"""
        p = np.atleast_2d(np.asarray(p, np.float64)) @ self.R.T
        k = np.ones(len(p)) if self.dist is None else self.dist / np.maximum(self.dist - p[:, 2], 0.05)
        return np.stack([self.cx + p[:, 0] * self.s * k, self.cy + p[:, 1] * self.s * k, p[:, 2] * self.s, k], 1)

    def xy(self, p):
        q = self.pr(p)[0]
        return float(q[0]), float(q[1])

    def _buf(self, q):
        u = U * self.q
        return np.stack([X0 * self.q + q[:, 0] * u, q[:, 1] * u, q[:, 2] * u], 1)

    def bar(self, pts, r, col, em=0.0, gl=0.4, closed=False):
        """a round bar through the points; r = radius or a list of radii, col = colour, or function of t (0..1) -> colour"""
        P = np.asarray(list(pts) + ([pts[0]] if closed else []), np.float64)
        rr = np.full(len(P), float(r)) if np.isscalar(r) else np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(r)), r)
        q = self.pr(P)
        b = np.concatenate([self._buf(q), (rr * self.s * q[:, 3] * U * self.q)[:, None]], 1)
        d = np.sqrt((np.diff(b[:, :3], axis=0) ** 2).sum(1))
        cum = np.concatenate([[0], np.cumsum(d)])
        n = int(max(2, cum[-1] / max(0.8, 0.10 * float(b[:, 3].min())) + 2))
        t = np.linspace(0, cum[-1], n)
        S = np.stack([np.interp(t, cum, b[:, k]) for k in range(4)], 1)
        c = np.array([C(col(v)) for v in t / max(cum[-1], 1e-9)]) if callable(col) else np.broadcast_to(C(col), (n, 3))
        _sweep(self.B, S.astype(np.float32), np.ascontiguousarray(c, np.float32), float(em), float(gl))

    def ball(self, p, r, col, em=0.0, gl=0.4):
        q = self.pr(p)
        S = np.concatenate([self._buf(q), (r * self.s * q[:, 3] * U * self.q)[:, None]], 1)
        c = np.broadcast_to(C(col), (len(S), 3)) if not (isinstance(col, np.ndarray) and col.ndim == 2) else col
        _sweep(self.B, S.astype(np.float32), np.ascontiguousarray(c, np.float32), float(em), float(gl))

    def mesh(self, P, col, em=0.0, gl=0.3, flat=False):
        """a curved sheet: P = nu x nv x 3 points, col = colour or nu x nv x 3"""
        P = np.asarray(P, np.float64)
        nu, nv = P.shape[:2]
        q = self._buf(self.pr(P.reshape(-1, 3)))
        c = np.array(np.broadcast_to(C(col), (nu * nv, 3)), np.float32) if not (isinstance(col, np.ndarray) and col.ndim == 3) else np.ascontiguousarray(col.reshape(-1, 3), np.float32)
        G = q.reshape(nu, nv, 3)
        n = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)).reshape(-1, 3)
        n = n / np.maximum(np.sqrt((n * n).sum(1)), 1e-9)[:, None]
        i = np.arange(nu * nv).reshape(nu, nv)
        a, b, d, e = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel()
        I = np.concatenate([np.stack([a, b, d], 1), np.stack([a, d, e], 1)])
        _tris(self.B, q.astype(np.float32), n.astype(np.float32), c, I.astype(np.int64), float(em), float(gl))

    def quad(self, p, col, em=0.0, gl=0.2):
        """a flat face with 4 corners"""
        a, b, c, d = [np.asarray(v, np.float64) for v in p]
        self.mesh(np.array([[a, d], [b, c]]), col, em, gl)

    def box(self, c, size, col, em=0.0, gl=0.25, rot_=None, faces=None):
        """a box with the centre c and the edges size; rot_ = 3 x 3 matrix; faces = {name: colour} for x- x+ y- y+ z- z+"""
        h = np.asarray(size, np.float64) / 2
        c = np.asarray(c, np.float64)
        M = np.eye(3) if rot_ is None else rot_
        V = lambda x, y, z: c + M @ (np.array([x, y, z]) * h)
        F = {'x-': [(-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1)], 'x+': [(1, -1, -1), (1, -1, 1), (1, 1, 1), (1, 1, -1)],
             'y-': [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)], 'y+': [(-1, 1, -1), (1, 1, -1), (1, 1, 1), (-1, 1, 1)],
             'z-': [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1)], 'z+': [(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]}
        for k, f in F.items():
            self.quad([V(*v) for v in f], (faces or {}).get(k, col), em, gl)
        return V

    def lathe(self, a, b, prof, col, n=72, a0=0.0, a1=360.0, em=0.0, gl=0.4, up=(0.0, 1.0, 0.0)):
        """a turned piece: axis from a to b, prof = [(t along it, radius), ...], col = colour, list of colours per profile point, or function (t, angle) -> n x 3"""
        a, b = np.asarray(a, np.float64), np.asarray(b, np.float64)
        w = b - a
        e = _unit(np.cross(w, up if abs(np.dot(_unit(w), _unit(up))) < 0.98 else (1.0, 0.0, 0.0)))
        f = _unit(np.cross(w, e))
        th = np.radians(np.linspace(a0, a1, n))
        P = np.array([[a + w * t + r * (e * math.cos(q) + f * math.sin(q)) for q in th] for t, r in prof])
        if callable(col):
            c = np.array([[C(col(t, math.degrees(q))) for q in th] for t, r in prof], np.float32)
        elif isinstance(col, (list, tuple)) and not isinstance(col[0], (int, float)):
            c = np.array([[C(q)] * n for q in col], np.float32)
        else:
            c = col
        self.mesh(P, c, em, gl)

    def hoop(self, c, R, r, col, axis=(0, 0, 1), a0=0.0, a1=360.0, em=0.0, gl=0.4, n=96, k=1.0):
        """a ring of round bar about an axis; k = flattening of its second half axis"""
        w = _unit(axis)
        e = _unit(np.cross(w, (0.0, 1.0, 0.0) if abs(w[1]) < 0.98 else (1.0, 0.0, 0.0)))
        f = np.cross(w, e)
        c = np.asarray(c, np.float64)
        th = np.radians(np.linspace(a0, a1, n))
        self.bar([c + R * (e * math.cos(q) + k * f * math.sin(q)) for q in th], r, col, em, gl)

    def paint(self, cv, amb=0.24, dif=0.92, light=LV, spec=1.0, sp=26, ol=0.5, ow=0.008, sh=0.0, sep=0.6, pts=(), fog=None, a=1.0, clear=True, keep=None, tint=None):
        """lights what is in the buffer and puts it on the picture; pts = [((x, y, z), colour, strength, reach)] lamps, fog = (colour, z near, z far, most);
        returns its mask"""
        z, nx, ny, nz = self.B[0], self.B[1], self.B[2], self.B[3]
        hit = (z > -1e8).astype(np.float32)
        if keep is not None:
            hit = hit * cv2.resize(keep, (hit.shape[1], hit.shape[0]), interpolation=cv2.INTER_LINEAR)
        base = np.moveaxis(self.B[4:7], 0, -1)
        lam = np.clip(nx * light[0] + ny * light[1] + nz * light[2], 0, 1)
        h = _unit((light[0], light[1], light[2] + 1.0))
        s = np.clip(nx * h[0] + ny * h[1] + nz * h[2], 0, 1) ** sp
        t = (C(tint) if tint is not None else np.ones(3, np.float32))
        c = base * (amb + dif * lam)[..., None] * t + (self.B[8] * spec * s)[..., None]
        if len(pts):
            u = U * self.q
            yy, xx = np.mgrid[0:z.shape[0], 0:z.shape[1]].astype(np.float32)
            for p, col, k, reach in pts:
                q = self.pr(p)[0]
                dx, dy, dz = X0 * self.q + q[0] * u - xx, q[1] * u - yy, q[2] * u - np.maximum(z, -1e6)
                d = np.sqrt(dx * dx + dy * dy + dz * dz) + 1e-3
                w = np.clip((nx * dx + ny * dy + nz * dz) / d * 0.85 + 0.15, 0, 1) * np.exp(-(d / (reach * self.s * u)) ** 1.5) * k
                c = c + (0.35 + 0.65 * base) * (C(col) * w[..., None])
        e = self.B[7][..., None]
        c = c * (1 - e) + base * e
        if fog is not None:
            f = np.clip((fog[1] * self.s * U * self.q - z) / ((fog[1] - fog[2]) * self.s * U * self.q), 0, 1) * fog[3]
            c = c * (1 - f[..., None]) + C(fog[0]) * f[..., None]
        if sep:                                      # what lies behind an edge gets a dark contour
            zz = np.where(hit > 0.01, z, -1e6).astype(np.float32)
            r_ = max(1, int(round(0.005 * U * self.q)))
            k_ = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r_ + 1, 2 * r_ + 1))
            dd = np.clip((cv2.dilate(zz, k_) - zz) / (0.030 * U * self.q) - 0.35, 0, 1)
            c = c * (1 - sep * L_gauss(dd.astype(np.float32), 0.0022 * U * self.q))[..., None]
        pm = np.concatenate([np.clip(c, 0, 1) * hit[..., None], hit[..., None]], -1).astype(np.float32)
        pm = cv2.resize(pm, (W, H), interpolation=cv2.INTER_AREA)
        al = pm[..., 3]
        rgb = (pm[..., :3] / np.maximum(al, 1e-4)[..., None]).astype(np.float32)
        if al.max() > 0:
            rgb = np.where(al[..., None] > 0.02, rgb, 0).astype(np.float32)
            put(cv, np.ascontiguousarray(al * a, np.float32), rgb, sh, ol, ow)
        if clear:
            self.clear()
        return np.ascontiguousarray(al, np.float32)


def L_gauss(a, s):
    return cv2.GaussianBlur(a, (0, 0), max(0.3, s))


def rot3(axis, deg):
    w = _unit(axis)
    a = math.radians(deg)
    K_ = np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]])
    return np.eye(3) + math.sin(a) * K_ + (1 - math.cos(a)) * K_ @ K_


# ================================================================================================ small helpers of the scenes
def crisp(prof):
    """a lathe profile with sharp corners: every inner point twice"""
    out = [prof[0]]
    for q in prof[1:-1]:
        out += [q, q]
    return out + [prof[-1]]


def man(cv, x, base, s, d=1, coat='#f2f5f7', skin='#d8a078', hairc='#3a2418', a1=0, a2=0, legs='#2c3a4c', robe=None, robec=None, stride=0.02, lean=0.0, sh=0.25):
    """a clothed person with face and hair; returns (front hand, back hand, head centre)"""
    h1, h2, m = KP.ev_person(cv, x, base, s, coat, skin, d, a1, a2, stride, lean, legs=legs, robe=robe, robec=robec, sh=sh)
    hx, hy = x + d * lean * s * 0.2, base - 0.9 * s
    KP.head(cv, hx, hy, s, d, skin, k=1.02)
    if hairc is not None:
        KP.hair(cv, hx, hy, s * 1.02, d, hairc)
    return h1, h2, (hx, hy)


def flyer(cv, x, y, s, ang, top, legc, skin, hairc, d=1, armc=None, feet='#2a2430'):
    """a passenger stretched out in free fall, head first along ang (degrees, counter-clockwise from +x; d = -1: towards the left)"""
    a = math.radians(ang)
    ux, uy = d * math.cos(a), -math.sin(a)
    bx, by = d * math.sin(a), math.cos(a)            # towards the belly
    Q = lambda u, v: (x + s * (ux * u + bx * v), y + s * (uy * u + by * v))
    P = {'h': Q(0.375, -0.050), 'n': Q(0.255, 0.0), 'p': Q(-0.07, 0.015), 'a1': [Q(0.44, 0.070), Q(0.625, 0.035)], 'a2': [Q(0.45, 0.015), Q(0.640, -0.030)],
         'l1': [Q(-0.29, 0.045), Q(-0.50, 0.030)], 'l2': [Q(-0.285, -0.020), Q(-0.475, -0.060)], 'dir': d}
    for k in ('l1', 'l2'):                           # pointed feet
        fx, fy = P[k][1]
        cv.shape(KP.tube([(fx, fy), (fx - ux * 0.075 * s, fy - uy * 0.075 * s)], [0.062 * s, 0.036 * s]), feet, bevel=0.02 * s, gloss=0.3, shadow=0.1)
    KP.fig(cv, P, s, top, legc, armc, skin, feet=None)
    KP.hair(cv, P['h'][0], P['h'][1], s, d, hairc)
    return Q


def leaf_m(x0, y0, x1, y1, w):
    """a pointed leaf from its foot to its tip"""
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1e-6
    nx, ny = -dy / L, dx / L
    pr = [(0.0, 0.10), (0.18, 0.72), (0.40, 1.0), (0.66, 0.74), (0.88, 0.28), (1.0, 0.0)]
    return poly([(x0 + dx * t + nx * w * 0.5 * q, y0 + dy * t + ny * w * 0.5 * q) for t, q in pr] + [(x0 + dx * t - nx * w * 0.5 * q, y0 + dy * t - ny * w * 0.5 * q) for t, q in reversed(pr[:-1])])


def fern(cv, x, y, L, ang, col, bend=0.5, n=9, w=0.30, sh=0.15):
    """a fern frond from (x, y): a bent stem with leaflets on both sides that shorten towards the tip"""
    pts = []
    px, py, a = x, y, math.radians(ang)
    for i in range(n + 1):
        pts.append((px, py, a))
        px, py = px + math.cos(a) * L / n, py - math.sin(a) * L / n
        a += bend / n * (1 if math.cos(math.radians(ang)) < 0 else -1)
    lo, hi = Z(), Z()
    for i in range(1, n + 1):
        qx, qy, a = pts[i]
        t = i / n
        l = L * w * (math.sin(math.pi * min(1.0, 0.28 + 0.72 * t)) ** 0.8) * (1.12 - 0.35 * t)
        for sg in (-1, 1):
            b = a + sg * 1.05
            m = leaf_m(qx, qy, qx + math.cos(b) * l, qy - math.sin(b) * l, L / n * 0.92)
            if sg > 0:
                hi = np.maximum(hi, m)
            else:
                lo = np.maximum(lo, m)
    cv.shape(lo, darken(col, 0.16), bevel=0.010, gloss=0.15, shadow=sh, outline=0.5, ow=0.006)
    cv.shape(hi, lighten(col, 0.10), bevel=0.010, gloss=0.2, shadow=sh, outline=0.5, ow=0.006)
    cv.shape(line([(p[0], p[1]) for p in pts], max(0.008, L * 0.030)), lighten(col, 0.30), bevel=0.004, shadow=0, outline=0.2, ow=0.004)


def blossom(cv, x, y, r, col, eye='#ffd84a', n=5, a0=0.3, sh=0.2):
    """an open flower with n petals"""
    m = Z()
    for i in range(n):
        a = a0 + 2 * math.pi * i / n
        m = np.maximum(m, ell(x + math.cos(a) * r * 0.58, y + math.sin(a) * r * 0.58, r * 0.46))
    cv.shape(m, col, bevel=r * 0.30, gloss=0.35, shadow=sh, outline=0.5, ow=0.006)
    cv.shape(ell(x, y, r * 0.30), eye, bevel=r * 0.14, gloss=0.4, shadow=0, outline=0.35, ow=0.004)


def moss(cv, m, scale, dark, mid, light, relief=1.0):
    """a cushion of moss inside the mask m: a height field lit from the upper left"""
    n1, n2 = noise(cv.rng, scale, 3), noise(cv.rng, scale * 2.6, 2)
    h = 0.7 * n1 + 0.3 * n2
    g = (np.roll(h, (2, 2), (0, 1)) - np.roll(h, (-2, -2), (0, 1))) * -4.5 * relief
    t = np.clip(0.42 + 0.9 * (n1 - 0.5) + g, 0, 1)
    cv.over(ramp(t, [(0.0, dark), (0.5, mid), (1.0, light)]), m)
    return h


def city_lights(rng, inside_, n=26, spread=0.05):
    """masks of the night lights of towns: (dots, roads); inside_(x, y) says where the land is"""
    C_ = []
    for _ in range(n * 30):
        x, y = rng.uniform(-0.05, 1.05), rng.uniform(-0.05, 1.05)
        if inside_(x, y) and all(math.hypot(x - a, y - b) > 0.055 for a, b in C_):
            C_.append((x, y))
        if len(C_) >= n:
            break
    ds, rs = [], []
    for x, y in C_:
        ds.append((x, y, 0.010 + 0.006 * rng.random()))
        for _ in range(9):
            a, d = rng.uniform(0, 6.283), abs(rng.normal(0, spread * 0.5))
            ds.append((x + math.cos(a) * d, y + math.sin(a) * d * 0.7, 0.0035 + 0.004 * rng.random()))
    for i, (x, y) in enumerate(C_):
        near = sorted(C_, key=lambda q: math.hypot(q[0] - x, q[1] - y))[1:3]
        rs += [((x, y), q) for q in near if math.hypot(q[0] - x, q[1] - y) < 0.17]
    return dots(ds), lines(rs, 0.005) if rs else Z(), C_


# ================================================================================================ scenes
@reg
def fb8_photosynthetic_bays():
    """a curved wall of glass tanks full of bubbling green, the sun behind on the left, the gardener with a checklist"""
    cv = Canvas(7287)
    cv.fill(vgrad('#2c4a50', '#16282c', 0.0, 1.0))
    cv.over('#fff0b8', np.clip(1.15 - 1.5 * np.hypot((XN + 0.05) * 0.9, (YN - 0.12) * 1.1), 0, 1) ** 1.2)              # the sun outside
    S = S3(0.47, 0.475, 0.62, dist=1.95)
    rng = cv.rng
    W3 = lambda p, y, R=1.0: (R * math.sin(math.radians(p)), y, -R * math.cos(math.radians(p)))
    for y in (-1.02, -0.80, 0.64):                   # hoops of the curved bay
        S.bar([W3(p, y, 1.02) for p in np.linspace(-110, 95, 60)], 0.032, '#dfe6e8', gl=0.6)
    for p in np.arange(-100, 96, 32.0):
        S.bar([W3(p, y, 1.02) for y in (-1.3, -0.62)], 0.022, '#c4ced2', gl=0.5)
    nu, nv = 56, 130
    for i in range(6):
        p0 = -101 + i * 32.0
        A, B_ = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij')
        P = np.array([[W3(p0 + 26 * a, -0.60 + 1.14 * b) for b in np.linspace(0, 1, nv)] for a in np.linspace(0, 1, nu)])
        lev = 0.135 + 0.012 * np.sin(A * 8 + i * 2.0)
        c = ramp((B_ - lev) / (1 - lev), [(0.0, '#d2ff4a'), (0.30, '#74e02c'), (0.70, '#27a838'), (1.0, '#0d6a34')])
        c = c * (0.62 + 0.50 * np.sin(np.pi * A) ** 0.6)[..., None]
        w = np.clip(1 - np.abs(B_ - lev) / 0.020, 0, 1)[..., None]           # foam, air above it
        c = np.where((B_ < lev)[..., None], C('#28483e') * (0.8 + 0.5 * A[..., None]), c) * (1 - w) + C('#fbffe0') * w
        for q in range(9):
            col_ = (0.27, 0.70)[q % 2]
            b0 = 0.20 + 0.088 * q + rng.uniform(-0.02, 0.02)
            a0 = col_ + rng.uniform(-0.10, 0.10)
            r = 0.082 - 0.052 * b0 + rng.uniform(-0.010, 0.010)
            d = np.hypot((A - a0) * 0.455, (B_ - b0) * 1.14) / r
            w = np.clip((1 - d) / 0.12, 0, 1)[..., None]
            c = c * (1 - 0.92 * w) + (C('#e4ff9a') * (0.72 + 0.40 * np.clip(d, 0, 1) ** 2)[..., None]) * 0.92 * w
            w = np.clip(1.4 - 2.4 * np.hypot((A - a0) * 0.455 + r * 0.32, (B_ - b0) * 1.14 + r * 0.32) / r, 0, 1)[..., None]
            c = c * (1 - w) + w
        S.mesh(P, f32(c), em=0.72, gl=0.5)
        for q in (0, 26):
            S.bar([W3(p0 + q, y, 0.985) for y in (-0.62, 0.56)], 0.026, '#eef3f4', gl=0.8)
        for y in (-0.61, 0.55):
            S.bar([W3(p0 + 26 * a, y, 0.985) for a in np.linspace(0, 1, 9)], 0.040, '#eef3f4', gl=0.8)
    fl = np.clip((YN - (0.805 + 0.10 * np.clip(0.47 - XN, 0, 1) ** 1.3 * 1.4 + 0.05 * np.clip(XN - 0.47, 0, 1))) / 0.006, 0, 1).astype(np.float32)
    cv.over(vgrad('#4f7c5a', '#182a26', 0.80, 1.0), fl)
    S.paint(cv, amb=0.30, sep=0.55)
    cv.add('#fff3b0', f32(np.clip(1 - np.abs((YN - 0.02) - 0.62 * (XN + 0.05)) / (0.05 + 0.16 * XN), 0, 1) * np.clip(1.05 - XN * 1.25, 0, 1)) * 0.34)      # a shaft of sunlight
    cv.add('#fff3b0', f32(np.clip(1 - np.abs((YN + 0.10) - 0.30 * (XN + 0.05)) / (0.03 + 0.10 * XN), 0, 1) * np.clip(1.05 - XN * 1.25, 0, 1)) * 0.26)
    # the gardener
    x, base, s = 0.755, 0.985, 0.80
    h1, h2, hd = man(cv, x, base, s, -1, '#fbfcfd', '#c98d64', '#3b2217', a1=(34, 108), a2=(16, 118), legs='#35506a', robe=0.24)
    hx, hy = h1
    bd = [(hx - 0.115, hy - 0.115), (hx + 0.030, hy - 0.150), (hx + 0.062, hy + 0.045), (hx - 0.085, hy + 0.085)]
    cv.shape(poly(bd), '#b5702c', bevel=0.008, gloss=0.3, shadow=0.3)
    I = lambda u, v: tuple(sum(w * bd[k][j] for k, w in enumerate(((1 - u) * (1 - v), u * (1 - v), u * v, (1 - u) * v))) for j in (0, 1))
    cv.shape(poly([I(0.10, 0.13), I(0.90, 0.13), I(0.90, 0.93), I(0.10, 0.93)]), '#fffdf2', bevel=0.003, shadow=0, outline=0.3, ow=0.004)
    cv.shape(poly([I(0.33, -0.02), I(0.67, -0.02), I(0.67, 0.13), I(0.33, 0.13)]), '#9aa6b0', bevel=0.006, gloss=0.6, shadow=0.1)
    for k in range(3):
        v = 0.30 + 0.24 * k
        cv.over('#58707e', line([I(0.44, v), I(0.82, v)], 0.013) * 0.9)
        cv.over('#1f9a3a', line([I(0.17, v - 0.02), I(0.24, v + 0.06), I(0.36, v - 0.10)], 0.015))
    KP_hand = KP.tube([(hx + 0.052, hy + 0.028), (hx + 0.010, hy + 0.018)], [0.050, 0.034])
    cv.shape(KP_hand, '#c98d64', bevel=0.012, gloss=0.15, shadow=0.15)
    return fin(cv, 'steel')


@reg
def fb8_low_gravity_ward():
    """one patient, three stages: bent over a stick, walking, floating"""
    cv = Canvas(7288)
    cv.fill(vgrad('#eaf7fd', '#9fcbe2', 0.0, 0.85))
    for i, x in enumerate(np.arange(-0.16, 1.2, 0.205)):                     # ribs of the corridor
        cv.shape(poly([(x, -0.05), (x + 0.035, -0.05), (x + 0.035, 1.05), (x, 1.05)]), '#c6e2ef', bevel=0.012, gloss=0.4, shadow=0.15, outline=0.2)
    cv.over('#ffffff', band(-0.1, 0.075) * 0.9)
    cv.glow(band(-0.1, 0.07), '#ffffff', 0.05, 0.6)
    # a window: outside is night
    wx, wy, wr = 0.235, 0.255, 0.128
    cv.shape(ell(wx, wy, wr + 0.030), '#f7fbfd', bevel=0.016, gloss=0.6, shadow=0.25)
    wm = ell(wx, wy, wr)
    cv.over(vgrad('#071330', '#16376e', 0.12, 0.42), wm)
    clip_draw(cv, wm, lambda: K.planet(cv, wx + 0.035, wy + 0.115, 0.115, 'earth'))
    for x, y, r in ((wx - 0.07, wy - 0.05, 0.007), (wx - 0.015, wy - 0.085, 0.006), (wx + 0.06, wy - 0.06, 0.008), (wx - 0.09, wy + 0.02, 0.005)):
        cv.over('#ffffff', ell(x, y, r))
    cv.mul(sub(wm, ell(wx + 0.012, wy + 0.016, wr - 0.006, soft=3)), 0.5)
    # the ramp, dark and heavy below, light above
    top = lambda x: 0.905 - 0.285 * ss(0.02, 1.0, x)
    xs = np.linspace(-0.05, 1.05, 30)
    rm = poly([(x, top(x)) for x in xs] + [(1.05, 1.1), (-0.05, 1.1)])
    cv.shape(rm, hgrad('#1f5f94', '#a9dcf2', 0.05, 0.95), bevel=0.012, gloss=0.3, shadow=0.2)
    cv.shape(poly([(x, top(x) - 0.004) for x in xs] + [(x, top(x) + 0.032) for x in xs[::-1]]), '#f6fbfe', bevel=0.008, gloss=0.5, shadow=0.15)
    for k in range(2):                               # chevrons that fade: less and less weight
        x = 0.555 + 0.225 * k
        y = top(x) + 0.100
        cv.over('#eaf7ff', line([(x - 0.030, y + 0.028), (x + 0.022, y - 0.004), (x - 0.018, y - 0.048)], 0.020) * 0.85)
    suit, dk, skin, hair = '#f07a26', '#d9611a', '#d79c74', '#4a2c1c'
    # 1 bent, on a stick
    s = 0.545
    b = top(0.20)
    stick = [(0.392, b - 0.225), (0.366, b - 0.262), (0.337, b - 0.245), (0.350, b - 0.20), (0.372, b - 0.005)]
    P = {'h': (0.306, b - 0.437), 'n': (0.262, b - 0.370), 'p': (0.150, b - 0.230), 'a1': [(0.285, b - 0.262), (0.352, b - 0.235)], 'a2': [(0.215, b - 0.270), (0.160, b - 0.275)],
         'l1': [(0.222, b - 0.130), (0.200, b - 0.022)], 'l2': [(0.160, b - 0.118), (0.118, b - 0.010)], 'dir': 1}
    KP.fig(cv, P, s, suit, dk, suit, skin, '#5a3a28', mid=lambda: cv.shape(line(stick, 0.022), '#7a4a22', bevel=0.008, gloss=0.4, shadow=0.2))
    KP.hair(cv, P['h'][0], P['h'][1], s, 1, hair)
    # 2 upright
    b = top(0.50)
    P = {'h': (0.520, b - 0.492), 'n': (0.510, b - 0.412), 'p': (0.500, b - 0.232), 'a1': [(0.462, b - 0.315), (0.448, b - 0.228)], 'a2': [(0.562, b - 0.318), (0.590, b - 0.240)],
         'l1': [(0.545, b - 0.130), (0.572, b - 0.020)], 'l2': [(0.492, b - 0.120), (0.440, b - 0.002)], 'dir': 1}
    KP.fig(cv, P, s, suit, dk, suit, skin, '#5a3a28')
    KP.hair(cv, P['h'][0], P['h'][1], s, 1, hair)
    # 3 floats
    cv.mul(blur(ell(0.80, top(0.80) + 0.012, 0.10, 0.016), 0.014), 0.45)
    P = {'h': (0.822, 0.165), 'n': (0.806, 0.243), 'p': (0.770, 0.410), 'a1': [(0.722, 0.205), (0.668, 0.120)], 'a2': [(0.880, 0.225), (0.922, 0.140)],
         'l1': [(0.815, 0.505), (0.768, 0.590)], 'l2': [(0.738, 0.515), (0.655, 0.555)], 'dir': 1}
    KP.fig(cv, P, s, suit, dk, suit, skin, '#5a3a28')
    KP.hair(cv, P['h'][0], P['h'][1], s, 1, hair)
    return fin(cv, 'steel')


@reg
def fb8_freefall_transit():
    """people shoot through a huge round hall along lines of light, into catching hoops marked with one, two and three lamps"""
    cv = Canvas(7289)
    cx, cy = 0.60, 0.41
    dx, dy = XN - cx, YN - cy
    rho = np.sqrt(dx * dx + dy * dy) + 1e-4
    lr = np.log(rho / 0.98) / math.log(0.72)
    k = np.floor(lr)
    f = lr - k
    sc = np.arctan2(dy, dx) / (2 * math.pi) * 14 + 0.5 * (k % 2)
    j = np.floor(sc)
    q = sc - j
    c = ramp(lr / 7.0, [(0.0, '#0a3843'), (0.35, '#0f5c66'), (0.65, '#2b9a98'), (0.85, '#8fe6d6'), (1.0, '#f2fff6')])
    side = 0.80 + 0.34 * (dx * 0.55 + dy * 0.66) / rho                       # the wall opposite the lamp is the lit one
    c = c * (side * (0.94 + 0.12 * ((k * 5 + j * 3) % 4) / 3))[..., None]
    joint = np.clip(1 - np.abs(q - 0.5) * 2, 0, 1)
    c = c * (1 - 0.42 * np.clip(1 - joint / 0.07, 0, 1))[..., None]
    rib = np.clip((0.17 - f) / 0.03, 0, 1) * np.clip(lr + 1.0, 0, 1)
    c = c * (1 - rib[..., None]) + ramp(lr / 7.0, [(0.0, '#1f646c'), (0.6, '#55b4ac'), (1.0, '#ffffff')]) * (rib * (0.70 + 0.40 * side))[..., None]
    c = c * (1 - 0.45 * np.clip((f - 0.17) / 0.02, 0, 1) * np.clip((0.27 - f) / 0.10, 0, 1))[..., None]
    lamp = (k % 2 == 1) * np.clip((0.115 - np.abs(q - 0.5)) / 0.02, 0, 1) * np.clip((0.10 - np.abs(f - 0.60)) / 0.03, 0, 1)
    cv.fill(f32(c))
    cv.over('#ffe27a', f32(lamp))
    cv.glow(f32(lamp), '#ffc83c', 0.02, 0.6)
    cv.glow(ell(cx, cy, 0.07), '#eafff4', 0.06, 0.8)
    hoops = [(0.545, 0.285, 0.168, '#ffc51e', 1), (0.815, 0.440, 0.112, '#ff5a2a', 2), (0.235, 0.205, 0.088, '#b45aff', 3)]
    for x, y, r, col, n in hoops:
        cv.glow(ring(x, y, r, r, 0.03), col, 0.03, 0.55)
        m = ring(x, y, r, r * 1.04, 0.040 if r > 0.12 else 0.029)
        cv.shape(m, col, bevel=0.014, gloss=0.8, shadow=0.35)
        for i in range(n):                           # its number, as lamps
            a = math.radians(-90 + (i - (n - 1) / 2) * 34)
            cv.shape(ell(x + math.cos(a) * r, y + math.sin(a) * r * 1.04, 0.025 if r > 0.12 else 0.019), '#ffffff', bevel=0.008, gloss=0.6, shadow=0, outline=0.6)
    # one farther away
    soft_line(cv, [(0.470, 1.02), (0.815, 0.440)], 0.012, '#ffab7a', 0.018, 0.8)
    flyer(cv, 0.700, 0.633, 0.380, 59.2, '#ffd23a', '#3a4a9a', '#8a5a3c', '#1c120e')
    # the near one
    soft_line(cv, [(-0.06, 1.01), (0.545, 0.285)], 0.016, '#ffe04a', 0.03, 1.0)
    flyer(cv, 0.258, 0.627, 0.760, 50.2, '#f2f5f7', '#c23a3a', '#d8a27a', '#3a2016', armc='#f2f5f7')
    return fin(cv, 'steel')


@reg
def fb8_tensegrity_frame():
    """six white struts that touch only cables, a lit little world floats in the middle"""
    cv = Canvas(7290)
    K.space(cv, '#1c4c9c', neb='#3f8fe0', nstars=60, neb2='#1c3f9a')
    cv.add('#7fc4ff', rgrad(0.5, 0.5, 0.50, (1.0, 1.0, 1.0), (0.0, 0.0, 0.0), 0.8)[..., 0] * 0.40)
    S = S3(0.5, 0.500, 0.345, yaw=24, pitch=37, roll=3, dist=5.0)
    a, h = 1.0, 0.50
    V = []
    for i in range(3):                               # struts along x, y and z, two of each
        for q in (-1, 1):
            p = [0.0, 0.0, 0.0]
            p[i], p[(i + 2) % 3] = a, q * h
            r = list(p)
            r[i] = -a
            V += [tuple(p), tuple(r)]
    V = [np.array(v) for v in V]
    for i in range(12):                              # cables: every end to its four nearest neighbours
        for j in range(i + 1, 12):
            d = float(np.linalg.norm(V[i] - V[j]))
            if d < 1.3 and i // 2 != j // 2:
                S.bar([V[i], V[j]], 0.021, '#ffe9a8', em=0.35, gl=0.2)
    for i in range(0, 12, 2):
        S.bar([V[i], V[i + 1]], 0.075, '#ffffff', gl=0.8)
        for p in (V[i], V[i + 1]):
            S.ball(p, 0.108, '#ff8a2c', gl=0.8)
    S.ball((0, 0, 0), 0.30, '#ffd98a', em=0.55, gl=0.5)                      # the habitat: a warm ball with a ring
    S.hoop((0, 0, 0), 0.44, 0.052, '#eaf6ff', axis=(0.25, 1.0, 0.35), gl=0.7)
    cv.glow(ell(0.5, 0.505, 0.12), '#ffd47a', 0.07, 0.9)
    S.paint(cv, amb=0.34, sep=0.7, pts=[((0, 0, 0), '#ffcf70', 0.9, 0.9)])
    return fin(cv, 'steel')


@reg
def fb8_photonic_downlink():
    """a needle of red light from the telescope in orbit into the dish among the night lights"""
    cv = Canvas(7291)
    K.space(cv, '#0a1a44', neb='#1f3f8a', nstars=60)
    cx, cy, r = 0.56, 1.255, 0.800
    rr = np.hypot(XN - cx, YN - cy)
    for w, k in ((0.10, 0.35), (0.035, 0.8)):                                # air
        cv.add('#3d9cff', f32(np.exp(-np.clip(rr - r, 0, 9) / w) * (rr > r) * k * (0.45 + 0.8 * XN)))
    g = ell(cx, cy, r)
    n = noise(cv.rng, 5, 4)
    land = ss(0.47, 0.53, n)
    cv.over(f32(C('#06122c') * (1 - land[..., None]) + C('#12283a') * land[..., None]), g)
    cv.add('#58b0ff', f32(g * np.exp(-np.clip(r - rr, 0, 9) / 0.025) * 0.75))
    H_, W_ = land.shape
    ok = lambda x, y: 0 <= x < 1 and 0 <= y < 1 and rr[int(y * H_), int(x * W_)] < r - 0.035 and land[int(y * H_), int(x * W_)] > 0.3
    d, rd, _ = city_lights(cv.rng, ok, 34, 0.060)
    cv.over('#ffb040', rd * g * 0.65)
    cv.glow(d * g, '#ff9a2c', 0.014, 1.0)
    cv.over('#ffe08a', d * g)
    # the dish, seen from the side, open towards the satellite
    tx, ty = 0.300, 0.265
    px, py = 0.700, 0.620
    vx, vy = tx - px, ty - py
    L = math.hypot(vx, vy)
    ax = _unit((vx / L, vy / L, 0.42))
    S = S3(0, 0, 1.0)
    S.lathe((px, py + 0.030, -0.06), (px, py + 0.245, -0.06), crisp([(0, 0.035), (0.72, 0.050), (0.74, 0.110), (1.0, 0.125)]), '#c9d3de', gl=0.4)
    P0 = np.array([px, py, 0.0])
    prof = [(t, 0.232 * math.sqrt(t)) for t in np.linspace(0.0, 1.0, 14)]
    S.lathe(P0 - ax * 0.012, P0 + ax * 0.102, prof, '#93a3b6', gl=0.3)
    S.lathe(P0, P0 + ax * 0.114, prof, '#f7fafc', gl=0.5)
    S.lathe(P0 + ax * 0.100, P0 + ax * 0.116, crisp([(0, 0.222), (0, 0.236), (1, 0.236), (1, 0.222)]), '#ffffff', gl=0.6)
    e = _unit(np.cross(ax, (0.0, 1.0, 0.3)))
    f = np.cross(ax, e)
    F = P0 + ax * 0.205
    for q in (30, 150, 270):
        S.bar([P0 + ax * 0.105 + 0.222 * (e * math.cos(math.radians(q)) + f * math.sin(math.radians(q))), F], 0.0075, '#dfe6ec')
    S.ball(F, 0.026, '#ffd8c0', em=0.6)
    S.paint(cv, amb=0.30, ol=0.6, pts=[(tuple(P0 + ax * 0.13), '#ff3a28', 1.1, 0.17)])
    # the satellite: a telescope with two wings
    S = S3(0.255, 0.225, 1.0, yaw=0, pitch=0)
    u = _unit((px - tx, py - ty, 0.30))
    w = _unit(np.cross(u, (0, 0, 1)))
    v = np.cross(u, w)
    for sg in (-1, 1):                               # wings across the line of sight
        a_, b_ = 0.085 * sg, 0.235 * sg
        g0 = np.array([[w * (a_ + (b_ - a_) * i / 24) + (u * 0.75 - v * 0.65) * (-0.062 + 0.124 * jj / 12) - u * 0.03 for jj in range(13)] for i in range(25)])
        cc = np.array([[C('#2f66e0') * (0.62 if i % 6 == 0 or jj % 6 == 0 else 1.0) + (0.25 if i % 6 == 0 or jj % 6 == 0 else 0.0) for jj in range(13)] for i in range(25)], np.float32)
        S.mesh(g0, f32(cc), gl=0.6)
        S.bar([w * 0.05 * sg - u * 0.03, w * a_ - u * 0.03], 0.012, '#cfd6de')
    S.lathe(-u * 0.115, -u * 0.015, crisp([(0, 0.0), (0, 0.070), (1, 0.070), (1, 0.0)]), '#f0b63a', gl=0.8)
    S.lathe(-u * 0.02, u * 0.125, crisp([(0, 0.052), (0.94, 0.052), (0.94, 0.060), (1.0, 0.060), (1.0, 0.045)]), '#f4f7fa', gl=0.7)
    S.lathe(u * 0.119, u * 0.12, [(0, 0.0), (1, 0.047)], '#ff4a30', em=0.8)
    x0, y0 = S.xy(u * 0.125)
    S.paint(cv, amb=0.30, ol=0.6)
    fx, fy = float(F[0]), float(F[1])
    soft_line(cv, [(x0, y0), (fx, fy)], 0.013, '#ff2a1a', 0.022, 1.3, '#ffd0c4')
    cv.glow(ell(fx, fy, 0.018), '#ff5a3a', 0.04, 1.2)
    glint(cv, fx, fy, 0.045, '#ffd0c0')
    return fin(cv, 'steel')


@reg
def fb8_vivified_hull():
    """the inside of the hull as a hanging garden, its gardener on a rope, a porthole full of stars"""
    cv = Canvas(7292)
    full = np.ones_like(XN)
    moss(cv, full, 9, '#0f3a1c', '#2f7f2c', '#8fce4a')
    cv.mul(f32(np.clip((np.abs(XN - 0.5) - 0.24) / 0.30, 0, 1) ** 1.6), 0.62)                                          # the hull curves away
    for x, b in ((0.055, -0.06), (0.945, 0.06)):     # its ribs show at the sides
        pts = [(x + b * (1 - ((y - 0.5) / 0.6) ** 2), y) for y in np.linspace(-0.05, 1.05, 16)]
        cv.shape(line(pts, 0.050), '#a9b6bd', bevel=0.018, gloss=0.6, shadow=0.35)
    # porthole
    wx, wy, wr = 0.680, 0.290, 0.170
    cv.shape(ell(wx, wy, wr + 0.045), '#d3dce2', bevel=0.022, gloss=0.8, shadow=0.4)
    for i in range(10):
        a = 2 * math.pi * (i + 0.5) / 10
        cv.shape(ell(wx + math.cos(a) * (wr + 0.023), wy + math.sin(a) * (wr + 0.023), 0.011), '#8996a0', bevel=0.005, shadow=0, outline=0.4, ow=0.004)
    wm = ell(wx, wy, wr)
    cv.over(vgrad('#050a24', '#1a2f74', 0.12, 0.46), wm)
    for _ in range(26):
        a, d = cv.rng.uniform(0, 6.283), math.sqrt(cv.rng.random()) * wr * 0.94
        cv.over('#ffffff', ell(wx + math.cos(a) * d, wy + math.sin(a) * d, 0.004 + 0.006 * cv.rng.random() ** 2) * wm)
    clip_draw(cv, wm, lambda: K.planet(cv, wx + 0.075, wy + 0.075, 0.055, 'moon'))
    cv.mul(sub(wm, ell(wx + 0.014, wy + 0.018, wr - 0.008, soft=4)), 0.65)
    # cushions of leaves round the window and at the sides
    r = cv.rng
    for q, col, sd in (([(0.47, 0.42, 0.07), (0.53, 0.485, 0.075), (0.61, 0.515, 0.07), (0.70, 0.525, 0.065)], '#3f9a36', 1), ([(0.86, 0.13, 0.07), (0.90, 0.22, 0.075), (0.90, 0.34, 0.07), (0.86, 0.44, 0.075)], '#5fb03a', 2),
                       ([(0.10, 0.10, 0.09), (0.20, 0.07, 0.08), (0.12, 0.22, 0.07)], '#4aa23c', 3), ([(0.08, 0.60, 0.08), (0.12, 0.72, 0.09), (0.10, 0.86, 0.09)], '#2f8a3a', 4)):
        crown(cv, [(x, y, rr, 0.3 * r.random()) for x, y, rr in q], col, sd)
    for x, y, L, a, c, b in ((0.60, 1.02, 0.42, 118, '#2f8f36', 0.7), (0.92, 1.00, 0.44, 112, '#4caa38', 0.8), (0.79, 1.03, 0.40, 86, '#7cc23e', -0.5), (0.16, 1.03, 0.36, 62, '#46a23a', 0.8), (0.36, 1.06, 0.30, 100, '#6db83c', 0.4)):
        fern(cv, x, y, L, a, c, b)
    # rope, then the gardener
    cv.shape(line([(0.345, -0.05), (0.338, 0.50)], 0.016), '#f0dcae', bevel=0.005, gloss=0.2, shadow=0.35)
    s = 0.60
    P = {'h': (0.330, 0.300), 'n': (0.306, 0.383), 'p': (0.300, 0.578), 'a1': [(0.402, 0.468), (0.495, 0.440)], 'a2': [(0.388, 0.352), (0.345, 0.245)],
         'l1': [(0.432, 0.592), (0.442, 0.715)], 'l2': [(0.398, 0.630), (0.372, 0.742)], 'dir': 1}
    KP.fig(cv, P, s, '#e2452c', '#2f62b8', '#e2452c', '#e0aa80', '#6a3c1e')
    m = KP.tube([(0.300, 0.455), (0.300, 0.590)], [0.112, 0.112])
    cv.shape(m, '#2f62b8', bevel=0.022, gloss=0.2, shadow=0, outline=0.45)
    cv.shape(line([(0.262, 0.400), (0.282, 0.470)], 0.022), '#2f62b8', bevel=0.006, shadow=0, outline=0.4)
    cv.shape(line([(0.338, 0.500), (0.345, 0.560), (0.262, 0.565)], 0.017), '#f0dcae', bevel=0.005, shadow=0.2)
    KP.hair(cv, 0.330, 0.300, s, 1, '#8a4a20')
    cv.shape(union(ell(0.332, 0.262, 0.098, 0.022), curve_hat(0.326, 0.262, 0.052)), '#f6cf5a', bevel=0.014, gloss=0.3, shadow=0.25)
    cv.over('#c23a2a', rect(0.276, 0.244, 0.378, 0.256) * 0.9)
    # watering can and its floating drops
    can = KP.curve_m([(0.478, 0.415), (0.560, 0.405), (0.570, 0.500), (0.488, 0.508)])
    cv.shape(ring(0.505, 0.405, 0.040, 0.034, 0.016), '#d8a02c', bevel=0.005, gloss=0.5, shadow=0.1)
    cv.shape(KP.tube([(0.556, 0.482), (0.628, 0.420)], [0.030, 0.018]), '#f2b838', bevel=0.007, gloss=0.6, shadow=0.2)
    cv.shape(can, '#f2b838', bevel=0.020, gloss=0.8, shadow=0.3)
    cv.shape(ell(0.636, 0.413, 0.026, 0.018), '#ffd668', bevel=0.007, gloss=0.6, shadow=0.1)
    for x, y, q in ((0.690, 0.420, 0.016), (0.725, 0.470, 0.021), (0.668, 0.475, 0.013), (0.775, 0.445, 0.014), (0.745, 0.540, 0.017), (0.690, 0.545, 0.012)):
        ball(cv, x, y, q, '#7fd8ff', amb=0.45)
    for x, y, q, c in ((0.560, 0.620, 0.052, '#ff6fa8'), (0.650, 0.668, 0.046, '#ffffff'), (0.735, 0.632, 0.050, '#ff5a4a'), (0.845, 0.585, 0.044, '#ffd84a'), (0.205, 0.745, 0.044, '#ffd84a'), (0.145, 0.500, 0.040, '#ff8fc0'),
                       (0.500, 0.790, 0.046, '#ffd84a'), (0.880, 0.735, 0.044, '#ff8fc0'), (0.290, 0.880, 0.042, '#ff6fa8')):
        blossom(cv, x, y, q, c, eye='#ffb020' if c != '#ffd84a' else '#b0541c', a0=x * 7)
    return fin(cv, 'steel')


def curve_hat(x, y, r):
    """the crown of a straw hat above y"""
    return KP.curve_m([(x - r, y + 0.004), (x - r * 0.92, y - r * 0.72), (x - r * 0.45, y - r * 1.10), (x + r * 0.45, y - r * 1.10), (x + r * 0.92, y - r * 0.72), (x + r, y + 0.004)])


@reg
def fb8_synthetic_crew_hall():
    """half finished: one side of the white face is closed, the other still shows the works; it rises from pale fluid"""
    cv = Canvas(7293)
    K.interior(cv, '#1c1036', '#8d6ad8', 0.5, 0.36)
    cv.glow(ell(0.5, 0.33, 0.25), '#cdb2ff', 0.09, 0.55)
    for x in (0.045, 0.955):                         # the tank
        cv.shape(rect(x - 0.045, -0.1, x + 0.045, 1.1), '#3a2c5c', bevel=0.02, gloss=0.6)
    gl = rect(0.115, -0.1, 0.885, 1.1)
    cv.over(hgrad('#d9c8ff', '#8f74d8', 0.1, 0.9), gl * 0.16)
    white, inner = '#fbfaff', '#3b2f63'
    X_ = lambda pts: [(1.0 - x, y) for x, y in pts]
    # shoulders
    sh_l = [(0.425, 0.600), (0.345, 0.655), (0.235, 0.690), (0.172, 0.760), (0.150, 0.90), (0.150, 1.10)]
    body = KP.curve_m(sh_l + X_(sh_l)[::-1])
    cv.shape(body, inner, bevel=0.05, gloss=0.4)
    for k in range(4):                               # ribs of the open side
        cv.shape(line(bz((0.53, 0.665 + 0.050 * k), (0.62, 0.660 + 0.050 * k), (0.72, 0.700 + 0.055 * k), (0.80, 0.780 + 0.060 * k), 14), 0.016), '#a79ac8', bevel=0.005, gloss=0.7, shadow=0.2, outline=0.4)
    neck = KP.tube([(0.5, 0.50), (0.5, 0.60), (0.5, 0.68)], [0.150, 0.140, 0.175])
    cv.shape(neck, '#57497f', bevel=0.03, gloss=0.6)
    for k in range(4):
        cv.mul(line([(0.40, 0.560 + 0.030 * k), (0.5, 0.572 + 0.030 * k), (0.60, 0.560 + 0.030 * k)], 0.010) * neck, 0.55)
    split = [(0.565, 0.06), (0.550, 0.180), (0.515, 0.270), (0.522, 0.345), (0.488, 0.405), (0.500, 0.480), (0.478, 0.600), (0.520, 0.680), (0.500, 0.780), (0.510, 1.10)]
    left = poly([(-0.2, 0.06)] + split + [(-0.2, 1.10)])
    cv.shape(KP.curve_m(sh_l + [(0.60, 1.10), (0.58, 0.60)]) * left, white, bevel=0.05, gloss=0.6, shadow=0.35)
    cv.shape(neck * left * f32(np.clip((0.668 - 0.10 * (XN - 0.42) - YN) / 0.004, 0, 1)), white, bevel=0.03, gloss=0.6, shadow=0.2)
    # head
    hl = [(0.5, 0.098), (0.410, 0.114), (0.345, 0.180), (0.325, 0.285), (0.336, 0.390), (0.372, 0.475), (0.430, 0.545), (0.5, 0.566)]
    head = KP.curve_m(hl + X_(hl[1:-1])[::-1])
    cv.shape(head, inner, bevel=0.07, gloss=0.5, shadow=0.4)
    for q in (0.045, 0.090):                         # frame of the open half
        cv.shape(sub(KP.curve_m([(0.5 + (x - 0.5) * (1 - q * 2.2), 0.335 + (y - 0.335) * (1 - q * 2.0)) for x, y in hl + X_(hl[1:-1])[::-1]]),
                     KP.curve_m([(0.5 + (x - 0.5) * (1 - q * 2.2 - 0.075), 0.335 + (y - 0.335) * (1 - q * 2.0 - 0.06)) for x, y in hl + X_(hl[1:-1])[::-1]])) * (1 - left), '#8f80b8', bevel=0.005, gloss=0.6, shadow=0.15, outline=0.3)
    cv.shape(line([(0.560, 0.485), (0.632, 0.430)], 0.022), '#c9bfe6', bevel=0.007, gloss=0.8, shadow=0.2)
    cv.shape(ell(0.640, 0.425, 0.032), '#b4a7da', bevel=0.010, gloss=0.8, shadow=0.2)
    cv.shape(ell(0.640, 0.425, 0.013), '#2a1f4a', bevel=0.004, shadow=0)
    cv.shape(ell(0.602, 0.312, 0.058), '#c9bfe6', bevel=0.012, gloss=0.9, shadow=0.25)
    cv.shape(ell(0.602, 0.312, 0.041), '#150c2c', bevel=0.008, depth=-1, shadow=0)
    cv.glow(ell(0.602, 0.312, 0.022), '#c86aff', 0.030, 1.3)
    cv.over('#e8b8ff', ell(0.602, 0.312, 0.021))
    cv.over('#ffffff', ell(0.594, 0.303, 0.009))
    for a, b in (((0.575, 0.165), (0.640, 0.205)), ((0.585, 0.215), (0.655, 0.260)), ((0.545, 0.420), (0.590, 0.400))):
        soft_line(cv, [a, b], 0.010, '#c27aff', 0.014, 0.9)
    # the finished half
    face = head * left
    cv.shape(face, white, bevel=0.07, gloss=0.55, shadow=0.45)
    e = np.clip(left - shift(left, -0.014, 0), 0, 1) * head                  # thickness of the shell along the cut
    cv.over('#b9a9e2', e)
    cv.over('#7a68a8', blur(line([(0.350, 0.262), (0.405, 0.243), (0.462, 0.262)], 0.012), 0.004) * 0.40)               # brow
    cv.over('#8f7fc0', blur(ell(0.412, 0.312, 0.058, 0.036), 0.012) * 0.42)
    lid = KP.curve_m([(0.360, 0.318), (0.386, 0.294), (0.418, 0.288), (0.450, 0.300), (0.466, 0.320), (0.440, 0.336), (0.405, 0.340), (0.376, 0.332)])
    cv.over('#ffffff', lid)
    cv.over('#7d3fe0', ell(0.416, 0.315, 0.024) * lid)
    cv.over('#1a0c38', ell(0.416, 0.315, 0.011))
    cv.over('#ffffff', ell(0.408, 0.306, 0.007))
    cv.over('#4a3a7a', line(spline([(0.356, 0.320), (0.386, 0.293), (0.418, 0.286), (0.450, 0.299), (0.470, 0.321)], 6), 0.010) * 0.9)
    cv.over('#8f7fc0', blur(line([(0.490, 0.300), (0.476, 0.370), (0.462, 0.402), (0.484, 0.414)], 0.012), 0.004) * left * 0.5)
    cv.over('#b58fd8', KP.curve_m([(0.424, 0.466), (0.455, 0.456), (0.500, 0.460), (0.500, 0.486), (0.462, 0.484)]) * left * 0.75)
    cv.over('#5a4690', line(spline([(0.418, 0.462), (0.450, 0.470), (0.505, 0.472)], 6), 0.008) * left * 0.85)
    cv.over('#8f7fc0', line([(0.345, 0.40), (0.372, 0.415), (0.395, 0.50)], 0.006) * face * 0.5)
    # its open panels, on little arms
    for q, a in (([(0.725, 0.120), (0.795, 0.165), (0.815, 0.265), (0.765, 0.275), (0.735, 0.205)], (0.668, 0.215)), ([(0.775, 0.325), (0.835, 0.330), (0.830, 0.420), (0.790, 0.470), (0.752, 0.440), (0.768, 0.385)], (0.672, 0.360)),
                 ([(0.735, 0.520), (0.790, 0.530), (0.785, 0.585), (0.715, 0.615), (0.690, 0.580)], (0.622, 0.500))):
        mx, my = sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q)
        cv.shape(line([a, (mx, my)], 0.014), '#a79ac8', bevel=0.005, gloss=0.6, shadow=0.15)
        cv.shape(KP.curve_m(q, 5), white, bevel=0.022, gloss=0.6, shadow=0.4)
    # the pale fluid
    y0 = 0.795
    lev = ell(0.5, y0, 0.392, 0.055)
    fl = union(lev, rect(0.108, y0, 0.892, 1.1))
    cv.over(vgrad('#f3edff', '#b7a2ee', y0, 1.0), fl * 0.86)
    cv.shape(lev * (1 - body * (YN < y0 + 0.02)), '#ffffff', bevel=0.010, gloss=0.4, shadow=0, outline=0.15)
    for q in (0.72, 0.50):
        cv.over('#b9a2ee', ring(0.5, y0 + 0.004, 0.392 * q, 0.050 * q, 0.007) * 0.8 * (1 - body * (YN < y0 - 0.01)))
    for x, y, q in ((0.232, 0.880, 0.022), (0.300, 0.940, 0.014), (0.760, 0.895, 0.018), (0.690, 0.950, 0.024), (0.470, 0.930, 0.015), (0.560, 0.890, 0.012)):
        ball(cv, x, y, q, '#f6f0ff', amb=0.7, ol=0.35)
    for x, y, L in ((0.300, 0.775, 0.030),):
        cv.shape(KP.tube([(x, y), (x, y + L)], [0.010, 0.024]), '#f3ecff', bevel=0.007, gloss=0.8, shadow=0.1, outline=0.35)
    cv.add('#ffffff', (rect(0.140, -0.1, 0.165, 1.1) * 0.40 + rect(0.180, -0.1, 0.188, 1.1) * 0.25))                   # the glass
    return fin(cv, 'steel')


@reg
def fb8_microgravity_clinic():
    """an eye whose iris is a golden circuit; the finest tool of the clinic puts in the last trace"""
    cv = Canvas(7294)
    skin = ramp(YN + 0.10 * XN, [(0.0, '#f0b890'), (0.5, '#dc9a72'), (1.0, '#b87050')])
    cv.fill(skin)
    n = noise(cv.rng, 26, 2)
    cv.img = f32(cv.img * (0.97 + 0.06 * n[..., None]))
    up = spline([(0.030, 0.640), (0.120, 0.470), (0.270, 0.330), (0.460, 0.265), (0.660, 0.300), (0.840, 0.420), (0.975, 0.570)], 8)
    lo = spline([(0.975, 0.570), (0.850, 0.690), (0.680, 0.775), (0.480, 0.800), (0.280, 0.770), (0.120, 0.700), (0.030, 0.640)], 8)
    eye = poly(up + lo)
    cv.mul(blur(eye, 0.055) * (1 - eye), 0.42)       # the socket
    cr = spline([(0.035, 0.500), (0.130, 0.330), (0.290, 0.190), (0.470, 0.130), (0.680, 0.165), (0.870, 0.300), (1.02, 0.470)], 8)
    cv.mul(blur(line(cr, 0.030), 0.012), 0.55)       # crease of the lid
    cv.add('#ffe6cc', blur(line([(x + 0.01, y + 0.055) for x, y in cr], 0.040), 0.018) * 0.35)
    cv.add('#ffe6cc', blur(line([(x, y + 0.075) for x, y in lo], 0.035), 0.016) * 0.28)
    for k in range(11):                              # eyebrow
        x = 0.06 + 0.092 * k
        y = 0.075 - 0.075 * math.sin(math.pi * k / 11.0)
        cv.over('#4a2a1a', KP.tube([(x - 0.04, y + 0.060), (x + 0.045, y + 0.012), (x + 0.125, y - 0.004)], [0.034, 0.032, 0.010]) * 0.85)
    white = f32(C('#fdfbf8') * (1 - 0.42 * np.clip(np.hypot((XN - 0.5) / 0.62, (YN - 0.56) / 0.40), 0, 1.3) ** 3)[..., None])
    cv.over(white, eye)
    cv.over('#e08a80', eye * f32(np.clip(1 - np.hypot(XN - 0.045, (YN - 0.635) * 0.9) / 0.10, 0, 1)) * 0.8)
    # iris
    ix, iy, R = 0.480, 0.530, 0.235
    im = ell(ix, iy, R) * eye
    dx, dy = XN - ix, YN - iy
    rr = np.hypot(dx, dy) / R
    an = np.arctan2(dy, dx)
    fib = 0.5 + 0.5 * np.sin(an * 46 + 2.2 * np.sin(an * 7)) * np.sin(an * 17 + 1.0)
    c = ramp(rr, [(0.30, '#0f2f7a'), (0.55, '#2a78d8'), (0.80, '#1f56b4'), (0.97, '#0a1c4a'), (1.0, '#071230')])
    c = c * (0.80 + 0.34 * fib)[..., None] * (1 + 0.35 * (dx * 0.5 + dy * 0.8) / R)[..., None]                         # lit through from the far side
    cv.over(f32(c), im)
    segs, pads = [], []
    PQ = lambda r, a: (ix + math.cos(a) * r * R, iy + math.sin(a) * r * R)
    N = 16
    for k in range(N):                               # traces that jog sideways, as on a circuit board
        a = 2 * math.pi * (k + 0.5) / N
        st = 0.5 * 2 * math.pi / N * (1 if k % 2 else -1) * 0.62
        r1, r2 = (0.52, 0.66) if k % 2 else (0.58, 0.72)
        arc_ = [PQ(r2, a + st * t) for t in np.linspace(0, 1, 5)]
        segs.append([PQ(0.42, a), PQ(r1, a), PQ(r1 + 0.02, a)] + [PQ(r2 - 0.02, a + st)] + [PQ(0.86, a + st)])
        pads.append(PQ(0.86, a + st))
        if k % 2:
            segs.append([PQ(0.56, a), PQ(0.56, a - st * 0.9)])
            pads.append(PQ(0.56, a - st * 0.9))
    tr = Z()
    for q in segs:
        tr = np.maximum(tr, line(q, 0.0135))
    tr = union(tr, ring(ix, iy, 0.415 * R, 0.415 * R, 0.016), dots([(x, y, 0.0135) for x, y in pads]))
    cv.glow(tr * im, '#ffb02a', 0.012, 0.8)
    cv.shape(tr * im, agrad('#fff0a0', '#e8941a', 60), bevel=0.005, gloss=0.8, shadow=0.25, outline=0.35, ow=0.005)
    cv.over('#050608', ell(ix, iy, 0.355 * R))
    cv.over('#ffc84a', ring(ix, iy, 0.20 * R, 0.20 * R, 0.007) * 0.55)
    cv.mul(eye * blur(1 - eye, 0.045), 0.95)         # the shade of the lid
    cv.over('#ffffff', KP.curve_m([(ix - 0.115, iy - 0.130), (ix - 0.045, iy - 0.150), (ix - 0.035, iy - 0.085), (ix - 0.100, iy - 0.065)]) * 0.92)
    cv.over('#ffffff', ell(ix + 0.075, iy + 0.085, 0.017) * 0.6)
    # lids and lashes
    cv.shape(line(up, 0.040), '#c27c58', bevel=0.012, gloss=0.3, shadow=0.25, outline=0.3)
    cv.shape(line(lo, 0.026), '#e2a684', bevel=0.010, gloss=0.5, shadow=0, outline=0.25)
    for k in range(13):
        t = 0.06 + 0.88 * k / 12
        i = int(t * (len(up) - 1))
        x, y = up[i]
        a = math.radians(118 - 92 * t)
        L = 0.085 + 0.045 * math.sin(math.pi * t)
        cv.over('#1c100c', KP.tube([(x, y + 0.004), (x + math.cos(a) * L * 0.55, y - math.sin(a) * L * 0.40), (x + math.cos(a) * L * 1.15, y - math.sin(a) * L)], [0.024, 0.017, 0.004]))
    cv.over('#1c100c', line(up, 0.016))
    for k in range(8):
        i = int((0.14 + 0.72 * k / 7) * (len(lo) - 1))
        x, y = lo[i]
        cv.over('#4a2a1c', KP.tube([(x, y), (x + (x - 0.5) * 0.10, y + 0.042)], [0.012, 0.004]) * 0.8)
    # the instrument arm
    tx, ty = PQ(0.86, -0.62)
    S = S3(0, 0, 1.0)
    J = np.array([0.845, 0.225, 0.10])
    S.bar([(1.06, 0.340, 0.12), J], 0.042, '#eef2f6', gl=0.9)
    S.bar([(1.02, 0.320, 0.12), (0.97, 0.294, 0.12)], 0.047, '#2f8fe8', gl=0.8)
    S.ball(J, 0.054, '#c3ccd6', gl=0.9)
    S.ball(J + (0, 0, 0.03), 0.036, '#2f8fe8', gl=0.9)
    T_ = np.array([tx, ty, 0.10])
    S.bar([J, J + (T_ - J) * 0.60], [0.032, 0.022], '#dfe5ec', gl=0.9)
    S.bar([J + (T_ - J) * 0.60, T_], [0.013, 0.005], '#f4f7fa', gl=0.9)
    S.paint(cv, amb=0.30, sh=0.45, ol=0.6)
    cv.glow(ell(tx, ty, 0.016), '#8fe0ff', 0.035, 1.4)
    glint(cv, tx, ty, 0.055, '#eafaff')
    cv.over('#ffffff', ell(tx, ty, 0.012))
    return fin(cv, 'steel')


@reg
def fb8_docking_cradle():
    """the gold collar turns inside the blue ring and touches nothing; the ship's nose comes in from behind"""
    cv = Canvas(7295)
    cv.fill(rgrad(0.40, 0.50, 0.85, '#4b7096', '#0b1424', 0.9))
    for k in range(7):                               # the bay behind: ribs
        x = 0.05 + 0.155 * k
        cv.mul(rect(x, -0.1, x + 0.018, 1.1), 0.35)
        cv.add('#bfe0ff', rect(x + 0.018, -0.1, x + 0.025, 1.1) * 0.10)
    S = S3(0.440, 0.500, 0.322, yaw=-40, pitch=7, dist=6.0)
    white = '#f3f6f9'
    S.lathe((0, 0, -3.2), (0, 0, 0.10), crisp([(0.0, 0.70), (0.40, 0.70), (0.40, 0.735), (0.44, 0.735), (0.44, 0.70), (0.66, 0.70)]), white, gl=0.6)
    S.lathe((0, 0, -3.2), (0, 0, 0.10), [(0.66, 0.70), (0.74, 0.665), (0.82, 0.585), (0.89, 0.47), (0.945, 0.33), (0.965, 0.25)], white, gl=0.7)
    S.lathe((0, 0, -3.2), (0, 0, 0.10), crisp([(0.955, 0.27), (0.955, 0.235), (1.0, 0.235), (1.0, 0.175), (0.985, 0.0)]), '#4a5664', gl=0.6)
    S.lathe((0, 0, -3.2), (0, 0, 0.10), [(0.545, 0.703), (0.590, 0.703)], '#e8542c', gl=0.6)
    for q in (-64, -40, -16):                        # portholes along the hull
        a = math.radians(q)
        for z in (-2.35, -1.65):
            S.ball((0.655 * math.cos(a), 0.655 * math.sin(a), z), 0.085, '#1c3c66', gl=0.8)
    S.paint(cv, sep=0.4, ol=0.6)
    B0 = [(0, 1.030), (0, 1.31), (1, 1.31), (1, 1.030), (0, 1.030)]
    S.lathe((0, 0, -0.26), (0, 0, 0.26), crisp(B0), '#2a74dc', gl=0.7, n=120)
    for q in range(0, 360, 30):                      # coils on the ring
        a = math.radians(q + 6)
        S.box((1.170 * math.cos(a), 1.170 * math.sin(a), 0.27), (0.18, 0.11, 0.05), '#a9d4ff', gl=0.8, rot_=rot3((0, 0, 1), q + 6))
    S.lathe((0, 0, -0.18), (0, 0, 0.28), crisp([(0, 0.48), (0, 0.735), (1, 0.735), (1, 0.48), (0, 0.48)]), '#ffbe32', gl=1.0, n=120)
    for q in range(0, 360, 40):                      # latches: they show that it turns
        a = math.radians(q + 12)
        S.box((0.608 * math.cos(a), 0.608 * math.sin(a), 0.29), (0.130, 0.125, 0.06), '#a8651a', gl=0.6, rot_=rot3((0, 0, 1), q + 12))
    gap = S3(0.440, 0.500, 0.322, yaw=-40, pitch=7, dist=6.0)                                                          # the film of light in the gap
    gap.lathe((0, 0, 0.0), (0, 0, 0.01), [(0, 0.70), (1, 1.04)], '#a4f2ff', em=1.0, n=120)
    m = gap.paint(cv, ol=0, sep=0)
    cv.glow(m, '#3ad8ff', 0.050, 1.8)
    S.paint(cv, sep=0.7, ol=0.6, pts=[((0.9 * math.cos(q), 0.9 * math.sin(q), 0.16), '#5fe6ff', 0.55, 0.42) for q in np.linspace(0, 6.283, 9)[:-1]])
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------ second batch
def sat_wing(S, o, along, across, L, W3_, col='#2f66e0', nu=5, nv=2, gl=0.6):
    """a solar wing: from o along `along` (length L), width W3_ in the direction `across`, with cell lines"""
    o, along, across = np.asarray(o, np.float64), _unit(along), _unit(across)
    m, k = nu * 8 + 1, nv * 8 + 1
    P = np.array([[o + along * L * i / (m - 1) + across * W3_ * (j / (k - 1) - 0.5) for j in range(k)] for i in range(m)])
    c = np.array([[np.clip(C(col) * 1.0, 0, 1) if (i % 8 and j % 8) else lighten(col, 0.55) for j in range(k)] for i in range(m)], np.float32)
    S.mesh(P, c, gl=gl)


def tub(pts, ws):
    """KP.tube with the widths spread over all points"""
    return KP.tube(pts, [float(v) for v in np.interp(np.linspace(0, 1, len(pts)), np.linspace(0, 1, len(ws)), ws)])


def horizon_earth(cv, y, r, cx=0.5, light=(-0.45, -0.62, 0.64)):
    """the edge of the Earth across the bottom: sea, land, streets of cloud, a thin blue air"""
    dx, dy = (XN - cx) / r, (YN - y - r) / r
    d = np.sqrt(dx * dx + dy * dy)
    n, n2 = noise(cv.rng, 7, 4), noise(cv.rng, 10, 4)
    v = np.sqrt(np.clip(1 - d, 0, 1))
    iy, ix = np.clip(v * 900, 0, W - 1).astype(int), np.clip(W / 2 + np.arctan2(dx, -dy) * r * W * 0.95, 0, W - 1).astype(int)
    a, b = n[iy, ix], n2[iy, ix]
    c = ramp(v, [(0.0, '#5fb4ff'), (0.10, '#2f86e8'), (0.35, '#1556b8')])
    m = np.clip((a - 0.54) * 9, 0, 1)[..., None]
    c = c * (1 - m) + C('#5a9a46') * m
    m = np.clip((b - 0.52) * 5, 0, 1)[..., None] * 0.92
    c = c * (1 - m) + m
    lam = np.clip(dx * light[0] + dy * light[1] + np.sqrt(np.clip(1 - d * d, 0, 1)) * light[2], 0, 1)
    disc = ell(cx, y + r, r)
    cv.add('#5fb0ff', f32(np.exp(-np.clip(d - 1, 0, 9) * r / 0.022) * (d > 1) * 0.9))
    cv.over(f32(c * (0.30 + 0.95 * lam)[..., None]), disc)
    cv.add('#a8dcff', f32(np.clip(1 - np.abs(d - 0.994) * r / 0.010, 0, 1)) * 0.6)
    return disc


@reg
def fb8_compute_annex():
    """black racks with rows of blue lights hang in the shade of a gold sunscreen"""
    cv = Canvas(7296)
    K.space(cv, '#12336e', neb='#2f74d8', nstars=60, neb2='#1b4aa8')
    cv.add('#69b4ff', rgrad(0.52, 0.66, 0.55, (1.0, 1.0, 1.0), (0.0, 0.0, 0.0), 0.9)[..., 0] * 0.45)
    cv.add('#fff0c0', rgrad(0.10, 0.02, 0.55, (1.0, 1.0, 1.0), (0.0, 0.0, 0.0), 0.6)[..., 0] * 0.85)
    S = S3(0.498, 0.520, 0.308, yaw=-26, pitch=19, dist=4.6)
    rng = cv.rng
    top = -0.62
    for i in range(5):
        x = -0.86 + 0.43 * i
        h = (1.18, 1.40, 1.28, 1.46, 1.22)[i]
        y0 = top + 0.20
        for zz in (-0.22, 0.22):
            S.bar([(x, top - 0.10 + 0.30 * zz, zz), (x, y0 + 0.02, zz)], 0.016, '#e6c06a')
        S.box((x, y0 + h / 2, 0.0), (0.285, h, 0.86), '#10141d', gl=0.5, faces={'x-': '#1d2636', 'y-': '#2c3850', 'z+': '#151b28'})
        S.box((x, y0 + 0.035, 0.0), (0.300, 0.07, 0.875), '#8b98aa', gl=0.6)
        n = int(h / 0.125)
        for k in range(1, n):
            y = y0 + 0.055 + 0.125 * k
            w = (0.20, 0.13, 0.20, 0.09, 0.17)[int(rng.integers(5))]
            S.box((x - 0.10 + w / 2, y, 0.436), (w, 0.058, 0.02), '#39b4ff' if rng.random() < 0.86 else '#d8f6ff', em=1.0)
            for q in range(6):                       # the long side
                if rng.random() < 0.8:
                    S.box((x - 0.150, y, -0.34 + 0.136 * q), (0.02, 0.050, 0.075), '#2f9cf6' if rng.random() < 0.85 else '#c8f0ff', em=1.0)
    # the sunscreen: a crumpled gold film on a frame
    n1 = noise(cv.rng, 7, 2)
    g = np.linspace(0, 1, 46)
    P = np.zeros((46, 46, 3))
    for a in range(46):
        for b in range(46):
            u, v = -1.16 + 2.32 * g[a], -0.92 + 1.84 * g[b]
            P[a, b] = (u, top - 0.120 + 0.30 * v - 0.085 * (1 - (u / 1.16) ** 2) + 0.150 * (n1[int(30 + g[a] * 300), int(30 + g[b] * 300)] - 0.5), v)
    S.mesh(P, '#ffb726', gl=1.0)
    Q = [P[0, 0], P[45, 0], P[45, 45], P[0, 45]]
    for a in range(4):
        e = [P[k, 0] if a == 0 else P[45, k] if a == 1 else P[45 - k, 45] if a == 2 else P[0, 45 - k] for k in range(46)]
        S.bar(e, 0.026, '#fff0b4', gl=0.9)
    S.paint(cv, amb=0.26, sep=0.65, ol=0.6, sp=14)
    return fin(cv, 'steel')


# the open hand, seen from the back: wrist at (0, 0), fingers up, thumb to the left (right hand); units: 1 = from the wrist to the finger tips
HAND = {'fingers': [[(-0.135, -0.40), (-0.185, -0.61), (-0.215, -0.78)], [(-0.045, -0.43), (-0.055, -0.68), (-0.060, -0.88)], [(0.047, -0.42), (0.080, -0.65), (0.100, -0.84)],
                    [(0.130, -0.37), (0.198, -0.54), (0.240, -0.68)]],
        'thumb': [(-0.120, -0.12), (-0.270, -0.27), (-0.350, -0.43)],
        'palm': [(-0.105, 0.02), (-0.160, -0.10), (-0.190, -0.26), (-0.185, -0.41), (-0.060, -0.46), (0.070, -0.45), (0.180, -0.37), (0.170, -0.20), (0.115, 0.02)]}


def hand_map(x, y, s, ang, d):
    """-> function local point -> picture; d = 1 right hand, -1 left hand; ang in degrees clockwise"""
    a = math.radians(ang)
    return lambda p: (x + s * (d * p[0] * math.cos(a) - p[1] * math.sin(a)), y + s * (d * p[0] * math.sin(a) + p[1] * math.cos(a)))


@reg
def fb8_teleoperation_loft():
    """the operator's wired gloves; on the Moon, behind the glass, two robot hands do the same with a rock"""
    cv = Canvas(7297)
    K.surface(cv, 'moon', 0.435)
    cv.img = f32(cv.img * 1.12)
    K.planet(cv, 0.760, 0.205, 0.072, 'earth')
    cv.shape(KP.curve_m([(-0.1, 0.445), (0.02, 0.395), (0.13, 0.36), (0.22, 0.385), (0.30, 0.43), (0.2, 0.46), (0.0, 0.47)]), '#8c8c8a', bevel=0.03, gloss=0, shadow=0, outline=0.2)
    # robot hands with the rock
    rk = lumpy(0.500, 0.300, 0.108, 11, 0.16)
    cv.shape(rk, sph('#d8b48c', 0.500, 0.300, 0.125, amb=0.34, spec=0.1, sp=6), bevel=0, shadow=0, outline=0.6, grad=0)
    for x, y, q in ((0.470, 0.265, 0.019), (0.535, 0.315, 0.024), (0.495, 0.360, 0.014)):
        cv.mul(ell(x, y, q, q * 0.8), 0.30)
    for d in (-1, 1):
        M = hand_map(0.5 + d * 0.225, 0.505, 0.405, -d * 13, d)
        cv.shape(KP.tube([M((0.02, 0.45)), M((0.0, 0.02))], [0.085, 0.066]), '#c8d2dc', bevel=0.022, gloss=0.8, shadow=0.3)
        cv.shape(KP.tube([M((0.0, 0.09)), M((0.0, 0.03))], [0.090, 0.090]), '#f08a2c', bevel=0.018, gloss=0.6, shadow=0.1)
        pal = [M(p) for p in HAND['palm']]
        for f in HAND['fingers'] + [HAND['thumb']]:
            th = f is HAND['thumb']
            for a, b, w0, w1 in ((f[0], f[1], 0.046, 0.040), (f[1], f[2], 0.040, 0.030)):
                m0 = (a[0] + (b[0] - a[0]) * 0.10, a[1] + (b[1] - a[1]) * 0.10)
                cv.shape(KP.tube([M(m0), M(b)], [w0, w1]), '#eef3f7', bevel=0.012, gloss=0.8, shadow=0.25, outline=0.6)
            for p, q in ((f[1], 0.0215), (f[0], 0.021)):
                cv.shape(ell(*M(p), q), '#f08a2c' if not th or p is f[1] else '#c8d2dc', bevel=0.008, gloss=0.6, shadow=0.1, outline=0.55)
        cv.shape(poly(pal), '#dfe6ed', bevel=0.020, gloss=0.7, shadow=0.25, outline=0.6)
        cv.shape(ell(*M((-0.005, -0.21)), 0.026), '#6f7d8c', bevel=0.009, gloss=0.7, shadow=0)
    # the dark room round the window
    win = rrect(0.075, 0.075, 0.925, 0.600, 0.055)
    room = np.clip(1 - win, 0, 1)
    cv.over(vgrad('#1a2130', '#0b0e16', 0.0, 1.0), room)
    cv.shape(sub(rrect(0.045, 0.045, 0.955, 0.630, 0.075), win), '#5d6e88', bevel=0.014, gloss=0.6, shadow=0.35)
    cv.add('#cfe6ff', poly([(0.12, 0.08), (0.24, 0.08), (0.12, 0.42), (0.08, 0.42)]) * 0.10)
    cv.shape(poly([(-0.05, 0.700), (1.05, 0.700), (1.05, 1.05), (-0.05, 1.05)]), vgrad('#2c3648', '#0e131d', 0.70, 1.0), bevel=0.02, gloss=0.4, shadow=0.3)
    for x, c in ((0.44, '#39c6ff'), (0.50, '#ffb02a'), (0.56, '#39c6ff')):
        cv.over(c, ell(x, 0.885, 0.017))
        cv.glow(ell(x, 0.885, 0.017), c, 0.018, 0.7)
    # the operator's hands, large
    for d in (-1, 1):
        M = hand_map(0.5 + d * 0.262, 0.938, 0.490, -d * 13, d)
        cv.shape(KP.tube([M((0.06, 0.50)), M((0.01, 0.06))], [0.190, 0.135]), '#c24a2a', bevel=0.036, gloss=0.2, shadow=0.35)
        gl = '#6b7c9c'
        for f, w in list(zip(HAND['fingers'], ((0.060, 0.056, 0.044),) * 3 + ((0.053, 0.048, 0.038),))) + [(HAND['thumb'], (0.074, 0.062, 0.046))]:
            cv.shape(KP.tube([M(p) for p in f], w), gl, bevel=0.017, gloss=0.5, shadow=0.35, outline=0.65)
        cv.shape(KP.curve_m([M(p) for p in HAND['palm']], 5), gl, bevel=0.030, gloss=0.45, shadow=0.25, outline=0.5)
        cv.shape(KP.tube([M((-0.115, 0.015)), M((0.125, 0.015))], [0.050, 0.050]), '#ffb52e', bevel=0.015, gloss=0.5, shadow=0.2)
        hub = M((-0.005, -0.175))
        for f in HAND['fingers'] + [HAND['thumb']]:
            pts = spline([hub] + [M(p) for p in f], 6)
            cv.mul(line(pts, 0.024), 0.45)
            cv.glow(line(pts, 0.010), '#24c8ff', 0.012, 0.8)
            cv.over('#7deaff', line(pts, 0.0135))
            tip = M(f[2])
            cv.over('#eafcff', ell(tip[0], tip[1], 0.0145))
        cv.shape(ell(hub[0], hub[1], 0.036), '#9feaff', bevel=0.012, gloss=0.8, shadow=0.2)
        cv.over('#ffffff', ell(hub[0], hub[1], 0.014))
    return fin(cv, 'steel')


@reg
def fb8_climate_telemetry():
    """half the globe in the false colours of temperature, a cyclone in the middle, two satellites sweep over it"""
    cv = Canvas(7298)
    K.space(cv, '#0c1436', neb='#2a2f7a', nstars=60)
    cx, cy, R = 0.50, 1.02, 0.665
    dx, dy = (XN - cx) / R, (YN - cy) / R
    r2 = dx * dx + dy * dy
    dz = np.sqrt(np.clip(1 - r2, 0, 1))
    disc = ell(cx, cy, R)
    n = noise(cv.rng, 4, 4)
    n2 = noise(cv.rng, 7, 3)
    lat = -dy * 0.94 + dz * 0.10                     # 1 at the pole on top
    t = np.clip((1.02 - lat) / 0.86 + (n - 0.5) * 0.34 + 0.04 * np.sin(XN * 11), 0, 1)
    hot = ramp(t, [(0.0, '#2424b8'), (0.16, '#1f62f0'), (0.32, '#1fc4f0'), (0.46, '#2fd87a'), (0.60, '#f4ea3a'), (0.76, '#ff9420'), (0.92, '#f0301c'), (1.0, '#b01038')])
    iso = np.clip(1 - np.abs(((t * 9) % 1.0) - 0.5) / 0.10, 0, 1)            # lines of equal temperature
    hot = hot * (1 - 0.20 * iso[..., None])
    sea = f32(np.where((n2 > 0.56)[..., None], C('#3f9450'), C('#1c5cb4')) * (0.75 + 0.4 * n2[..., None]))
    foot = f32(np.clip((0.405 - np.abs(XN - 0.5) - 0.10 * (YN - 0.6)) / 0.012, 0, 1))                                  # what the two of them have swept so far
    c = sea * (1 - foot[..., None]) + hot * foot[..., None]
    shade_ = np.clip(0.50 + 0.62 * dz - 0.16 * dx, 0, 1.12)
    for w, k in ((0.055, 0.6), (0.016, 0.8)):
        d = np.sqrt(r2) - 1
        cv.add('#6fb8ff', f32(np.exp(-np.clip(d, 0, 9) / w) * (d > 0) * k))
    cv.over(f32(c * shade_[..., None]), disc)
    coast = np.clip(1 - np.abs(n2 - 0.56) / 0.012, 0, 1) * (n2 > 0)
    cv.mul(f32(coast) * disc, 0.55)
    cv.add('#bfe4ff', disc * f32(np.clip(1 - dz, 0, 1) ** 4) * 0.5)
    # the cyclone
    sx, sy, sr = 0.485, 0.690, 0.225
    u, v = (XN - sx) / sr, (YN - sy) / (sr * 0.80)
    rr = np.sqrt(u * u + v * v) + 1e-4
    a = np.arctan2(v, u)
    arms = 0.5 + 0.5 * np.cos(2 * a - 5.2 * np.log(rr + 0.10) + 0.9)
    nn = noise(cv.rng, 22, 3)
    m = np.clip((arms - 0.40 + (nn - 0.5) * 0.7) * 3.2, 0, 1) * np.clip((1.04 - rr) / 0.35, 0, 1)
    m = np.maximum(m, np.clip((0.40 - rr) / 0.10, 0, 1)) * np.clip((rr - 0.075) / 0.05, 0, 1)
    m = f32(blur(f32(m), 0.004))
    cv.mul(shift(m, 0.012, 0.016) * disc, 0.45)
    li = np.clip(0.88 - 0.30 * (shift(m, 0.010, 0.012) - shift(m, -0.010, -0.012)) + 0.12 * nn, 0, 1)
    cv.over(f32(li[..., None] * C('#ffffff')), m * disc)
    cv.over('#143a8c', ell(sx, sy, sr * 0.085, sr * 0.070) * 0.9)
    # the satellites with their fans of view
    for sg in (-1, 1):
        x, y = 0.5 + sg * 0.285, 0.165
        e0, e1 = 0.5 + sg * 0.415, 0.5 + sg * 0.035
        ys = lambda q: cy - math.sqrt(max(0.0, R * R - (q - cx) ** 2)) + 0.055
        edge_ = [(e0 + (e1 - e0) * i / 14, ys(e0 + (e1 - e0) * i / 14)) for i in range(15)]
        fan = poly([(x, y + 0.030)] + edge_)
        cv.add('#bff2ff', fan * f32(np.clip(0.75 - (YN - 0.18) * 1.1, 0.18, 1)) * 0.42)
        cv.glow(line(edge_, 0.012), '#dffaff', 0.014, 0.9)
        cv.over('#ffffff', line(edge_, 0.013))
        S = S3(x, y, 0.255, yaw=sg * 24, pitch=18, roll=-sg * 12)
        for q in (-1, 1):
            sat_wing(S, (q * 0.18, 0, 0), (q, 0, 0), (0, 0.35, 1), 0.36, 0.30, '#3f7cf0', 4, 2)
            S.bar([(q * 0.1, 0, 0), (q * 0.2, 0, 0)], 0.022, '#dfe6ec')
        S.box((0, 0, 0), (0.25, 0.27, 0.25), '#ffc648', gl=0.9)
        S.lathe((0, 0.13, 0), (0, 0.24, 0), [(0, 0.05), (1, 0.12)], '#f4f8fb', gl=0.7)
        S.paint(cv, amb=0.32, ol=0.6)
    return fin(cv, 'steel')


def vapour(cv, pts, w0, w1, col, rng, k=1.0):
    """a streaming ribbon of coloured vapour with curling threads"""
    P = spline(pts, 10)
    n = len(P)
    m = KP.tube(P, list(np.linspace(w0, w1, n)))
    cv.add(col, blur(m, 0.022) * 0.55 * k)
    cv.over(col, blur(m, 0.008) * 0.55 * k)
    for j in range(4):
        ph, amp = rng.uniform(0, 6.28), rng.uniform(0.18, 0.42)
        q = []
        for i, (x, y) in enumerate(P):
            a, b = P[max(0, i - 1)], P[min(n - 1, i + 1)]
            L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1e-6
            nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
            w = (w0 + (w1 - w0) * i / n) * amp * math.sin(ph + 6.0 * i / n * (1 + 0.25 * j))
            q.append((x + nx * w, y + ny * w))
        cv.add(lighten(col, 0.55), blur(line(q, 0.012), 0.003) * 0.60 * k)
    return m


@reg
def fb8_salvage_bay():
    """an old satellite comes apart into three vapours, one for each jar"""
    cv = Canvas(7299)
    K.interior(cv, '#0b0f1a', '#34486a', 0.42, 0.36)
    for x in (0.12, 0.40, 0.68, 0.96):               # panels of the bay
        cv.mul(rect(x, -0.1, x + 0.010, 0.86), 0.35)
    cv.shape(rect(-0.2, 0.885, 1.2, 1.1), vgrad('#4b5870', '#1c2434', 0.88, 1.0), bevel=0.012, gloss=0.4, shadow=0)
    rng = cv.rng
    cols = ['#ff8f3a', '#48dcff', '#d070ff']
    jars = [(0.365, 0.905), (0.590, 0.905), (0.815, 0.905)]
    starts = [[(0.430, 0.440), (0.480, 0.530), (0.400, 0.600), (0.365, 0.700)], [(0.460, 0.350), (0.580, 0.370), (0.612, 0.520), (0.590, 0.700)], [(0.440, 0.245), (0.640, 0.195), (0.805, 0.330), (0.815, 0.700)]]
    # jars from behind: glass, then vapour inside
    for (x, b), c, st in zip(jars, cols, starts):
        body = KP.curve_m([(x - 0.044, 0.690), (x - 0.050, 0.725), (x - 0.095, 0.760), (x - 0.100, 0.860), (x - 0.080, b), (x + 0.080, b), (x + 0.100, 0.860), (x + 0.095, 0.760), (x + 0.050, 0.725), (x + 0.044, 0.690)], 5)
        cv.mul(blur(ell(x + 0.02, b + 0.004, 0.100, 0.016), 0.010), 0.5)
        cv.over('#9fc4dc', body * 0.22)
        inn = blur(body * (YN > 0.755), 0.010) * body
        cv.over(darken(c, 0.25), inn * 0.75)
        nz = noise(cv.rng, 11, 2)
        cv.over(lighten(c, 0.45), inn * f32(np.clip((nz - 0.46) * 5, 0, 1)) * 0.85)
        cv.glow(inn, c, 0.030, 0.45)
    for c, st in zip(cols, starts):
        vapour(cv, st, 0.105, 0.050, c, rng)
    for (x, b), c in zip(jars, cols):
        body = KP.curve_m([(x - 0.044, 0.690), (x - 0.050, 0.725), (x - 0.095, 0.760), (x - 0.100, 0.860), (x - 0.080, b), (x + 0.080, b), (x + 0.100, 0.860), (x + 0.095, 0.760), (x + 0.050, 0.725), (x + 0.044, 0.690)], 5)
        rim = np.clip(body - blur(body, 0.010) * 0.85, 0, 1)
        cv.over('#e6f6ff', f32(np.clip(rim * 1.9, 0, 1)) * 0.85)
        cv.over('#ffffff', KP.tube([(x - 0.070, 0.785), (x - 0.074, 0.860)], [0.016, 0.010]) * 0.85)
        cv.shape(rrect(x - 0.058, 0.672, x + 0.058, 0.706, 0.012), '#dfe8ee', bevel=0.010, gloss=0.9, shadow=0.2)
        cv.over(c, ell(x, 0.676, 0.036, 0.010) * 0.8)
    # the satellite: a gold drum with one wing and a dish, gone to dust on the right
    S = S3(0.292, 0.330, 0.375, yaw=-20, pitch=14, roll=7, dist=5.0)
    S.lathe((-0.36, 0, 0), (0.52, 0, 0), crisp([(0, 0), (0, 0.33), (0.10, 0.33), (0.10, 0.36), (0.16, 0.36), (0.16, 0.33), (1, 0.33), (1, 0)]), '#e2a63c', gl=0.8)
    for x in (-0.05, 0.18):
        S.lathe((x, 0, 0), (x + 0.03, 0, 0), crisp([(0, 0.345), (1, 0.345)]), '#8a5a1c', gl=0.5)
    sat_wing(S, (-0.05, -0.36, 0.0), (-0.10, -1, 0), (1, 0, 0.1), 0.50, 0.44, '#3560c4', 3, 2)
    sat_wing(S, (-0.05, 0.36, 0.0), (0.02, 1, 0), (1, 0, 0.1), 0.62, 0.44, '#3560c4', 4, 2)
    S.lathe((-0.36, 0, 0), (-0.52, 0, 0), [(0, 0.06), (0.35, 0.07), (0.60, 0.18), (0.85, 0.25), (1.0, 0.285)], '#eef2f6', gl=0.7)
    nz = noise(cv.rng, 30, 2)
    nz = f32((nz - nz.min()) / (nz.max() - nz.min()))
    keep = f32(np.clip(((0.462 - XN) / 0.115 + (nz - 0.5) * 1.7) * 5, 0, 1))
    hot = f32(np.clip(1 - np.abs(((0.462 - XN) / 0.115 + (nz - 0.5) * 1.7)) / 0.55, 0, 1))
    m = S.paint(cv, amb=0.28, ol=0.55, keep=keep)
    cv.add('#fff0c8', hot * m * 0.85)
    for _ in range(80):                              # flakes that have come off
        x = 0.402 + 0.16 * rng.random() ** 1.3
        y = 0.215 + 0.27 * rng.random()
        q = 0.0055 + 0.0075 * rng.random() * (1 - (x - 0.402) / 0.2)
        c = '#f4c058' if rng.random() < 0.5 else cols[min(2, int((0.485 - y) / 0.09))]
        cv.over(c, rot(rect(x - q, y - q, x + q, y + q), rng.uniform(0, 90), x, y))
    return fin(cv, 'steel')


@reg
def fb8_assembly_slip():
    """a free cage of girders holds one giant arc of a ring; from the Moon a line of slugs comes in"""
    cv = Canvas(7300)
    K.space(cv, '#101b40', neb='#2a3f86', nstars=60)
    K.planet(cv, 0.690, 0.300, 0.265, 'moon', light=(-0.65, -0.45))
    S = S3(0.425, 0.605, 0.262, yaw=-34, pitch=20, roll=5, dist=4.6)
    a, b, d = 1.02, 0.76, 0.66
    col = '#ffc53a'
    E = []
    for y in (-b, b):
        for z in (-d, d):
            E.append(((-a, y, z), (a, y, z)))
        for x in (-a, a):
            E.append(((x, y, -d), (x, y, d)))
    for x in (-a, a):
        for z in (-d, d):
            E.append(((x, -b, z), (x, b, z)))
    for p, q in E:
        S.bar([p, q], 0.056, col, gl=0.7)
    for sx in (-1, 1):                               # bracing, only at the back and on the ends
        S.bar([(0, -b, -d), (sx * a, b, -d)], 0.030, '#e09a24')
        S.bar([(sx * a, -b, -d), (sx * a, b, d)], 0.030, '#e09a24')
    for y in (-b, b):
        for z in (-d, d):
            for x in (-a, a):
                S.ball((x, y, z), 0.105, '#fff0c0', gl=0.8)

    def arc_col(t, q):
        return '#3f8cf0' if 0.34 < t < 0.66 else '#f6f9fc'
    c0 = np.array([0.0, 1.46, 0.0])
    th = 32
    S.lathe(c0 + (0, 0, -0.40), c0 + (0, 0, 0.40), [(t, 1.90 + 0.045 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 30)], arc_col, a0=180 - th, a1=180 + th, gl=0.7, up=(1, 0, 0), n=90)
    S.lathe(c0 + (0, 0, 0.40), c0 + (0, 0, 0.405), crisp([(0, 1.36), (1, 1.90)]), '#dfe6ee', a0=180 - th, a1=180 + th, gl=0.4, up=(1, 0, 0), n=90)
    S.lathe(c0 + (0, 0, -0.40), c0 + (0, 0, 0.40), [(0, 1.36), (1, 1.36)], '#7c8ba0', a0=180 - th, a1=180 + th, gl=0.3, up=(1, 0, 0), n=90)
    for k in range(5):                               # its rooms, still open at the front
        q0 = 180 - th + 4.0 + k * 12.0
        S.lathe(c0 + (0, 0, 0.408), c0 + (0, 0, 0.412), crisp([(0, 1.46), (1, 1.80)]), '#24486e' if k % 2 else '#2c5a86', a0=q0, a1=q0 + 8.6, gl=0.3, up=(1, 0, 0), n=14)
    S.paint(cv, amb=0.27, sep=0.7, ol=0.6)
    P = spline([(0.760, 0.215), (0.900, 0.330), (0.915, 0.520), (0.835, 0.690), (0.655, 0.725)], 14)                    # the slugs come round in front
    cv.glow(line(P, 0.012), '#8fd0ff', 0.016, 0.7)
    cv.over('#cfeaff', line(P, 0.008) * 0.55)
    for t in (0.0, 0.13, 0.27, 0.42, 0.59, 0.78, 0.99):
        x, y = P[int(t * (len(P) - 1))]
        ball(cv, x, y, 0.0165 + 0.0235 * t, '#c3c8cf', amb=0.28, sh=0.1, ol=0.75)
    return fin(cv, 'steel')


@reg
def fb8_biosphere_torus():
    """a ring world with its roof taken off: woods, lakes and small clouds all the way round"""
    cv = Canvas(7301)
    K.space(cv, '#1a1c4e', neb='#5a3fa8', nstars=60, neb2='#2a4f9c')
    S = S3(0.500, 0.490, 0.292, pitch=44, roll=8, dist=5.2)
    R, r = 1.00, 0.430
    rng = cv.rng
    n1 = noise(cv.rng, 9, 3)
    th = np.radians(np.linspace(0, 360, 241))
    rad = np.linspace(-1, 1, 41)
    lakes = [(18, 32, 0.05, 0.66), (108, 34, 0.0, 0.62), (200, 36, -0.05, 0.66), (285, 30, 0.05, 0.62)]                 # (angle, half length, side, half width)
    G, col = np.zeros((241, 41, 3)), np.zeros((241, 41, 3), np.float32)
    lakem = np.zeros((241, 41))
    for i, a in enumerate(th):
        for j, q in enumerate(rad):
            nn = n1[int(192 + 140 * (1 + 0.3 * q) * math.sin(a)), int(192 + 140 * (1 + 0.3 * q) * math.cos(a))]
            w = -9.0
            for la, lh, ls, lw in lakes:
                da = (math.degrees(a) - la + 180) % 360 - 180
                w = max(w, 1 - math.hypot(da / lh, (q - ls) / lw) + (nn - 0.5) * 0.35)
            y = 0.150 - 0.17 * abs(q) ** 2.5 - 0.10 * (nn - 0.5)
            if w > 0:
                y = 0.165
            lakem[i, j] = w
            G[i, j] = ((R + r * 0.955 * q) * math.cos(a), y, (R + r * 0.955 * q) * math.sin(a))
            if w > 0.07:
                c = mix('#5fdcf6', '#1f74d8', min(1, w * 1.7))
            elif w > -0.09:
                c = C('#f4e2a4')
            else:
                c = mix('#3f9a3a', '#a6d852', float(np.clip(0.5 + (nn - 0.5) * 3, 0, 1)))
            col[i, j] = c
    S.mesh(G, col, gl=0.15)
    # the hull: a white trough whose walls stand above the land
    for rr, c, q0, q1 in ((r + 0.035, '#f3f7fb', -24, 204), (r, '#a9def6', -24, 204)):
        a_ = np.radians(np.linspace(q0, q1, 34))
        P = np.array([[((R + rr * math.cos(b)) * math.cos(a), rr * math.sin(b), (R + rr * math.cos(b)) * math.sin(a)) for b in a_] for a in th])
        S.mesh(P, c, gl=0.6)
    e = math.radians(24)
    for q in (R + (r + 0.018) * math.cos(e), R - (r + 0.018) * math.cos(e)):                                            # the cut edges
        S.hoop((0, -(r + 0.018) * math.sin(e), 0), q, 0.038, '#ffffff', axis=(0, 1, 0), gl=0.8, n=140)
    for k in range(10):                              # ribs of the roof
        a = math.radians(18 + 36 * k)
        S.bar([((R + r * math.cos(b)) * math.cos(a), -r * math.sin(b), (R + r * math.cos(b)) * math.sin(a)) for b in np.radians(np.linspace(22, 158, 20))], 0.023, '#ffffff', gl=0.8)
    for k in range(4):                               # spokes and hub
        a = math.radians(45 + 90 * k)
        S.bar([(0, 0.0, 0), ((R - r) * math.cos(a), 0.0, (R - r) * math.sin(a))], 0.050, '#dfe7ef', gl=0.7)
    S.ball((0, -0.02, 0), 0.200, '#ffffff', gl=0.8)
    S.hoop((0, -0.02, 0), 0.200, 0.032, '#ffc24a', axis=(0, 1, 0), gl=0.8)
    for _ in range(330):                             # woods
        a, q = rng.uniform(0, 6.283), rng.uniform(-0.84, 0.84)
        i, j = int(a / 6.2832 * 240), int((q + 1) * 20)
        if lakem[i, j] > -0.13:
            continue
        w = 0.042 + 0.030 * rng.random()
        x, z = (R + r * q) * math.cos(a), (R + r * q) * math.sin(a)
        y = G[i, j][1]
        S.ball((x, y - w * 0.9, z), w, mix('#1f6a2c', '#5cb43c', rng.random()), gl=0.15)
    for a, q, w in ((0.62, 0.0, 0.9), (2.60, -0.1, 1.0), (4.10, 0.1, 0.8), (5.60, 0.0, 0.9), (1.45, 0.1, 1.0)):           # clouds
        for k in range(5):
            b = a + (k - 2.0) * 0.080 * w
            S.ball(((R + r * q + 0.03 * math.sin(k * 2.1)) * math.cos(b), -0.22 - 0.025 * math.sin(k * 1.9), (R + r * q) * math.sin(b)), (0.055 + 0.030 * math.sin(math.pi * (k + 0.5) / 5)) * w, '#ffffff', em=0.35, gl=0.1)
    S.paint(cv, amb=0.34, sep=0.55, ol=0.6, light=_unit((-0.45, -0.70, 0.62)))
    return fin(cv, 'steel')


@reg
def fb8_survey_relay_cluster():
    """a field of six-sided antenna tiles listens to a hundred faint coloured carriers at once"""
    cv = Canvas(7302)
    K.space(cv, '#0c0a22', neb='#2a1a5a', nstars=70)
    import colorsys
    S = S3(0.500, 0.640, 0.092, pitch=41, roll=-6, dist=14.0)
    tiles = []
    n = 4
    for q in range(-n, n + 1):
        for r_ in range(-n, n + 1):
            if abs(q + r_) <= n:
                x, z = 1.0 * 1.90 * (q + r_ / 2.0), 1.90 * 0.866 * r_
                tiles.append((x, 0.055 * (x * x + z * z) ** 0.5 * -0.9, z))
    rays = []
    m = 17
    for k in range(m):                               # where the signals come from, and which tile takes them
        a = math.radians(203 + 134 * k / (m - 1))
        L = 0.92 + 0.10 * ((k * 7) % 3)
        src = (0.5 + math.cos(a) * L * 1.02, 0.585 + math.sin(a) * L)
        t = tiles[(k * 23 + 7) % len(tiles)]
        t = min(tiles, key=lambda T_: abs(math.atan2(T_[2] * -1, T_[0] + 1e-6) - math.radians(-(188 + 164 * k / (m - 1)) + 360)) + 0.35 * abs(math.hypot(T_[0], T_[2]) - (2.2 + 3.4 * ((k * 5) % 4) / 3.0)))
        rays.append((src, t, colorsys.hsv_to_rgb(k / float(m) * 0.88, 0.72, 1.0)))
    hit = {t: c for _, t, c in rays}
    for t in tiles:
        c = hit.get(t)
        base = '#5d6f92' if c is None else tuple(np.clip(0.30 + 0.70 * np.array(c), 0, 1))
        pts = [(t[0] + 0.985 * math.sin(math.radians(60 * i)), t[2] + 0.985 * math.cos(math.radians(60 * i))) for i in range(6)]
        for i in range(6):                           # side walls
            p, q = pts[i], pts[(i + 1) % 6]
            S.quad([(p[0], t[1], p[1]), (q[0], t[1], q[1]), (q[0], t[1] + 0.42, q[1]), (p[0], t[1] + 0.42, p[1])], '#3a4766')
        P = np.array([[(t[0] + (p[0] - t[0]) * k, t[1] + (0.16 * (1 - k ** 2)), t[2] + (p[1] - t[2]) * k) for k in (0.02, 0.45, 0.86)] for p in pts + [pts[0]]])
        S.mesh(P, C(base), em=0.0 if c is None else 0.55, gl=0.5)
        P = np.array([[(t[0] + (p[0] - t[0]) * k, t[1], t[2] + (p[1] - t[2]) * k) for k in (0.86, 1.0)] for p in pts + [pts[0]]])
        S.mesh(P, '#d3deee', gl=0.6)
        S.ball((t[0], t[1] - 0.10, t[2]), 0.13, '#ffffff' if c is not None else '#aab8d0', em=0.0 if c is None else 0.8)
    pos = {t: S.xy((t[0], t[1] - 0.10, t[2])) for t in tiles}
    S.paint(cv, amb=0.30, sep=0.5, ol=0.6)
    for src, t, c in rays:
        p = pos[t]
        cv.glow(line([src, p], 0.008), c, 0.013, 0.65)
        cv.over(c, line([src, p], 0.0115) * 0.9)
        cv.glow(ell(p[0], p[1], 0.012), c, 0.020, 1.1)
        cv.over('#ffffff', ell(p[0], p[1], 0.0085))
        for f in (0.30, 0.58):                       # pulses on the way
            x, y = src[0] + (p[0] - src[0]) * f, src[1] + (p[1] - src[1]) * f
            cv.over(lighten(c, 0.6), ell(x, y, 0.0105))
    return fin(cv, 'steel')


@reg
def fb8_antimatter_bunkerage():
    """four shells cut open like an onion; the thing they keep is one magenta snowflake"""
    cv = Canvas(7303)
    K.interior(cv, '#120a20', '#4a2a66', 0.55, 0.5)
    S = S3(0.500, 0.500, 0.405, yaw=33, pitch=20, roll=6, dist=5.5)
    cols = [('#9db4d2', '#e6eef8'), ('#d8a03e', '#ffe09a'), ('#8fa6c6', '#dce8f6'), ('#c4d2e4', '#ffffff')]
    th = np.linspace(0.0, 1.0, 44)
    pr = lambda q: [(0.5 - 0.5 * math.cos(math.pi * t), q * math.sin(math.pi * t)) for t in th]
    for (R, w), (co, ce), op in zip(((1.0, 0.085), (0.765, 0.075), (0.550, 0.065), (0.365, 0.052)), cols, (152, 146, 140, 134)):
        lo, hi = 270 + op / 2.0, 630 - op / 2.0      # the opening looks at us (measured from the axis x)

        def plate(t, q, co=co, R=R):
            return darken(co, 0.45) if R > 0.9 and (min(abs(t - 0.5), abs(t - 0.145), abs(t - 0.855)) < 0.012) else co
        S.lathe((0, -R, 0), (0, R, 0), pr(R), plate if R > 0.9 else co, a0=lo, a1=hi, n=120, gl=0.85, up=(0, 0, 1))
        S.lathe((0, -(R - w), 0), (0, R - w, 0), pr(R - w), '#7c6f94', a0=lo, a1=hi, n=120, gl=0.5, up=(0, 0, 1))
        for q in (lo, hi):                           # the cut faces
            v = np.array([math.cos(math.radians(q)), 0.0, -math.sin(math.radians(q))])
            P = np.array([[np.array([0, -math.cos(math.pi * t), 0]) * rr + v * rr * math.sin(math.pi * t) for rr in (R - w, R)] for t in th])
            S.mesh(P, ce, em=0.42, gl=0.6)
    cx, cy = S.xy((0, 0, 0))
    S.paint(cv, amb=0.25, sep=0.75, ol=0.6, pts=[((0, 0, 0.05), '#ff2ac8', 1.35, 0.75)])
    cv.glow(ell(cx, cy, 0.050), '#ff2ad0', 0.050, 1.3)
    r = 0.098
    fl = Z()
    for k in range(6):
        a = math.radians(60 * k + 12)
        tip = (cx + r * math.cos(a), cy + r * math.sin(a))
        fl = np.maximum(fl, line([(cx, cy), tip], 0.0180))
        for q, l in ((0.50, 0.036), (0.78, 0.023)):
            p = (cx + r * q * math.cos(a), cy + r * q * math.sin(a))
            for sg in (-1, 1):
                b = a + sg * 1.05
                fl = np.maximum(fl, line([p, (p[0] + l * math.cos(b), p[1] + l * math.sin(b))], 0.0135))
    cv.mul(blur(fl, 0.010), 0.55)
    cv.glow(fl, '#ff5ae0', 0.012, 1.0)
    cv.over('#ffe2f9', fl)
    cv.over('#ffffff', ell(cx, cy, 0.019))
    return fin(cv, 'steel')


@reg
def fb9_elder_crew_habitat():
    """two old people swing round each other, the walking stick floats off; garden and water in soft gold"""
    cv = Canvas(7304)
    cv.fill(vgrad('#ffe9a8', '#fff8dc', 0.0, 0.55))
    n = noise(cv.rng, 5, 3)
    cv.over('#ffffff', f32(np.clip((n - 0.50) * 3, 0, 1) * np.clip(1 - YN / 0.5, 0, 1)) * 0.5)
    # the land climbs on both sides, the far side of the habitat shows overhead
    up = f32(np.clip((0.115 - YN + 0.55 * (XN - 0.5) ** 2) / 0.02, 0, 1))
    cv.over('#dccb7c', up * 0.75)
    cv.over('#c2bb6a', up * f32(np.clip((noise(cv.rng, 12, 2) - 0.5) * 4, 0, 1)) * 0.5)
    y1 = 0.545 - 0.62 * (XN - 0.5) ** 2
    far = f32(np.clip((YN - y1) / 0.006, 0, 1))
    cv.over(vgrad('#cfcf74', '#9db24e', 0.42, 0.72), far)
    for x, s in ((0.055, 0.30), (0.150, 0.20), (0.945, 0.32), (0.845, 0.21), (0.500, 0.105), (0.415, 0.09), (0.590, 0.095)):
        K.tree(cv, x, 0.560 - 0.62 * (x - 0.5) ** 2 + 0.030, s, leaf='#86a03a')
    w0 = 0.625 - 0.25 * (XN - 0.5) ** 2              # the water
    wat = f32(np.clip((YN - w0) / 0.005, 0, 1) * np.clip((0.790 + 0.10 * (XN - 0.5) ** 2 - YN) / 0.005, 0, 1))
    cv.over(vgrad('#ffe7a4', '#6fb9b4', 0.60, 0.79), wat)
    gl_ = f32(np.clip((noise(cv.rng, 60, 1) - 0.62) * 7, 0, 1) * np.clip(1 - np.abs(XN - 0.5) / 0.42, 0, 1))
    cv.over('#fffbe6', blur(gl_, 0.002) * wat * 0.8)
    gr = f32(np.clip((YN - (0.795 + 0.10 * (XN - 0.5) ** 2 + 0.006 * np.sin(XN * 40))) / 0.006, 0, 1))
    g = noise(cv.rng, 16, 3)
    cv.over(f32(vgrad('#a9bf4c', '#5b7f2c', 0.79, 1.0) * (0.85 + 0.30 * g[..., None])), gr)
    for i, (x, y) in enumerate(((0.10, 0.905), (0.165, 0.860), (0.90, 0.90), (0.845, 0.862), (0.965, 0.850), (0.045, 0.850))):
        blossom(cv, x, y, 0.030, ('#ff8f7a', '#ffffff', '#ffd84a')[i % 3], eye='#e0901c', a0=x * 9)
    cv.mul(blur(union(ell(0.375, 0.920, 0.115, 0.014), ell(0.640, 0.925, 0.115, 0.014)), 0.010), 0.42)
    # he
    s = 0.70
    sk = '#dfa984'
    P = {'h': (0.250, 0.262), 'n': (0.276, 0.350), 'p': (0.338, 0.572), 'a1': [(0.386, 0.452), (0.492, 0.468)], 'a2': [(0.395, 0.392), (0.498, 0.428)],
         'l1': [(0.430, 0.690), (0.408, 0.838)], 'l2': [(0.318, 0.722), (0.215, 0.800)], 'dir': 1}
    KP.fig(cv, P, s, '#1f6f86', '#e9dcc0', '#fbf6ea', sk, '#6a3f22', hands=True)
    KP.hair(cv, P['h'][0], P['h'][1], s, 1, '#f4f4f2')
    hx, hy = P['h']
    cv.shape(KP.curve_m([(hx + 0.028, hy + 0.027), (hx + 0.054, hy + 0.030), (hx + 0.052, hy + 0.046), (hx + 0.040, hy + 0.070), (hx + 0.010, hy + 0.062), (hx - 0.020, hy + 0.030), (hx - 0.012, hy + 0.012), (hx + 0.008, hy + 0.036)]), '#fbfbf8',
             bevel=0.012, gloss=0.1, shadow=0, outline=0.4)
    # she
    P = {'h': (0.752, 0.290), 'n': (0.727, 0.374), 'p': (0.665, 0.582), 'a1': [(0.612, 0.470), (0.508, 0.470)], 'a2': [(0.606, 0.410), (0.502, 0.430)],
         'l1': [(0.592, 0.700), (0.600, 0.850)], 'l2': [(0.690, 0.735), (0.790, 0.822)], 'dir': -1}
    sk2 = '#eebc98'

    def skirt():
        pts = [(0.622, 0.535), (0.712, 0.560), (0.800, 0.690), (0.868, 0.745), (0.795, 0.790), (0.700, 0.800), (0.610, 0.788), (0.548, 0.742), (0.590, 0.650)]
        m = KP.curve_m(pts)
        cv.shape(m, '#d83a4a', bevel=0.036, gloss=0.25, shadow=0.25)
        KP.folds(cv, m, [[(0.660, 0.575), (0.640, 0.680), (0.600, 0.775)], [(0.675, 0.580), (0.690, 0.690), (0.690, 0.785)], [(0.690, 0.580), (0.745, 0.680), (0.790, 0.770)]], 0.016, 0.34)
    KP.fig(cv, P, s * 0.96, '#d83a4a', sk2, '#d83a4a', sk2, '#7a2030', before=skirt)
    skirt()
    KP.fig(cv, {k: v for k, v in P.items() if k not in ('l1', 'l2', 'a2')}, s * 0.96, '#d83a4a', sk2, '#d83a4a', sk2, '#7a2030')
    cv.shape(ell(0.810, 0.262, 0.036), '#f7f6f4', bevel=0.016, gloss=0.3, shadow=0.15)
    KP.hair(cv, P['h'][0], P['h'][1], s * 0.96, -1, '#f7f6f4')
    # the stick sails off
    st = [(0.432, 0.292), (0.560, 0.150), (0.585, 0.110), (0.560, 0.080), (0.526, 0.092)]
    cv.shape(line(spline(st, 6), 0.026), '#8a4a1c', bevel=0.009, gloss=0.6, shadow=0.15, outline=0.6)
    cv.shape(line([(0.428, 0.296), (0.442, 0.281)], 0.030), '#3a3a40', bevel=0.007, gloss=0.4, shadow=0)
    for q in (0.0, 0.05):
        cv.over('#ffffff', arc(0.500, 0.190, 0.135 + q, 0.135 + q, 200, 226, 0.010) * 0.85)
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------ third batch
def feather(cv, x0, y0, x1, y1, w, col='#ffffff', bend=0.10, sh=0.25):
    """a quill from its point (x0, y0) to its tip (x1, y1)"""
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    Q = lambda t, v: (x0 + dx * t + nx * (bend * L * 4 * t * (1 - t) + v), y0 + dy * t + ny * (bend * L * 4 * t * (1 - t) + v))
    pr = [(0.20, 0.10), (0.27, 0.62), (0.40, 0.95), (0.56, 1.0), (0.72, 0.86), (0.86, 0.60), (0.96, 0.24), (1.01, 0.0)]
    for sg, c in ((1, darken(col, 0.14)), (-1, col)):
        pts = [Q(t, sg * w * 0.5 * q * (1.0 if sg > 0 else 0.86)) for t, q in pr] + [Q(t, 0) for t in (1.0, 0.8, 0.6, 0.4, 0.2)]
        m = poly(pts)
        for t, d in ((0.46, 0.55), (0.70, 0.60)) if sg < 0 else ((0.58, 0.55), (0.36, 0.60)):                         # gaps where the barbs part
            m = sub(m, poly([Q(t, sg * w * 0.62), Q(t + 0.012, sg * w * 0.62), Q(t - 0.055, sg * w * 0.5 * d * 0.35), Q(t - 0.030, sg * w * 0.62)]))
        cv.shape(m, c, bevel=w * 0.16, gloss=0.15, shadow=sh, outline=0.5)
        for t in np.arange(0.30, 0.95, 0.075):
            cv.mul(line([Q(t, 0), Q(t + 0.075, sg * w * 0.40)], 0.004) * m, 0.22)
    cv.shape(KP.tube([Q(t, 0) for t in (0.0, 0.2, 0.4, 0.6, 0.8, 0.97)], [0.016, 0.019, 0.016, 0.013, 0.009, 0.004]), '#f0e2b8', bevel=0.005, gloss=0.4, shadow=0, outline=0.45, ow=0.005)


@reg
def fb9_managed_gravity_core():
    """a brass balance: the feather weighs as much as the anvil, for the blue core between them says so"""
    cv = Canvas(7305)
    cv.fill(rgrad(0.5, 0.40, 0.80, '#2a55a8', '#070d24', 0.75))
    cv.over(vgrad('#101a3c', '#050814', 0.84, 1.0), band(0.85, 1.1))
    for q, k in ((0.170, 0.55), (0.255, 0.38), (0.345, 0.26), (0.440, 0.16)):                                          # the field, set by hand
        cv.add('#5fc0ff', ring(0.5, 0.365, q, q, 0.010) * k)
    S = S3(0.5, 0.5, 0.40, pitch=13, dist=6.0)
    br, dk = '#e6ae42', '#b67a22'
    S.lathe((0, 0.98, 0), (0, 0.76, 0), crisp([(0, 0), (0, 0.60), (0.35, 0.60), (0.36, 0.50), (0.62, 0.46), (0.66, 0.15), (1, 0.12)]), br, gl=0.9)
    S.lathe((0, 0.80, 0), (0, 0.16, 0), crisp([(0, 0.105), (0.30, 0.070), (0.80, 0.070), (0.82, 0.115), (0.94, 0.115), (0.96, 0.060), (1, 0.0)]), br, gl=0.9)
    for y in (0.42, 0.64):                           # two beams that stay level
        S.bar([(-0.64, y, 0), (0.64, y, 0)], 0.047 if y < 0.5 else 0.034, br if y < 0.5 else dk, gl=0.9)
        for x in (-0.64, 0, 0.64):
            S.lathe((x, y, -0.09), (x, y, 0.09), crisp([(0, 0), (0, 0.075), (1, 0.075), (1, 0)]), '#fff0b0', gl=0.8)
    for x in (-0.64, 0.64):
        S.bar([(x, 0.70, 0), (x, 0.16, 0)], 0.040, br, gl=0.9)
        S.lathe((x, 0.17, 0), (x, 0.055, 0), [(0, 0.05), (0.30, 0.19), (0.62, 0.33), (0.85, 0.380), (1.0, 0.390)], br, gl=0.9)
        S.lathe((x, 0.060, 0), (x, 0.058, 0), [(0, 0.385), (1, 0.0)], '#c08a2c', gl=0.5)
        S.hoop((x, 0.055, 0), 0.390, 0.024, '#ffe08a', axis=(0, 1, 0), gl=0.9)
    # the anvil
    ir = '#4a5262'
    X0_ = 0.63
    for c, s in (((X0_, 0.005, 0), (0.44, 0.10, 0.34)), ((X0_, -0.095, 0), (0.24, 0.13, 0.22)), ((X0_ - 0.02, -0.235, 0), (0.50, 0.17, 0.30))):
        S.box(c, s, ir, gl=0.7, faces={'y-': '#8b96a8'})
    S.lathe((X0_ + 0.22, -0.245, 0), (X0_ + 0.46, -0.280, 0), [(0, 0.080), (0.35, 0.072), (0.75, 0.040), (1.0, 0.006)], ir, gl=0.8)
    S.box((X0_ - 0.31, -0.270, 0), (0.12, 0.10, 0.20), ir, gl=0.7, faces={'y-': '#8b96a8'})
    S.paint(cv, amb=0.30, sep=0.6, ol=0.6, sh=0.25, pts=[((0, -0.33, 0.15), '#4fc0ff', 0.75, 0.75)])
    px, py = S.xy((-0.64, 0.05, 0.05))
    feather(cv, px + 0.018, py + 0.004, px - 0.048, 0.110, 0.150, '#ffffff', bend=-0.09)
    # the core
    cv.glow(ell(0.5, 0.365, 0.090), '#2f9cff', 0.085, 1.4)
    c = rgrad(0.478, 0.340, 0.125, '#f4fdff', '#1f7cf0', 1.1)
    cv.shape(ell(0.5, 0.365, 0.098), c, bevel=0.02, gloss=0.9, shadow=0, outline=0.4)

    glint(cv, 0.466, 0.328, 0.035)
    return fin(cv, 'steel')


@reg
def fb9_shellworld_habitat():
    """a world cut in half: three landscapes one inside the other, each under its own sky"""
    cv = Canvas(7306)
    K.space(cv, '#0c1030', neb='#2b2a72', nstars=70)
    cx, cy, R = 0.490, 0.505, 0.420
    ca = 0.86                                        # the cut face is turned a little to the right
    globe = ell(cx, cy, R)
    left = union(globe * f32(np.clip((cx - XN) / 0.003 + 0.5, 0, 1)), ell(cx, cy, R * ca, R))
    n = noise(cv.rng, 10, 3)
    skin = ramp(n, [(0.30, '#8a6444'), (0.46, '#b98c5e'), (0.52, '#6fa844'), (0.72, '#9ccc56')])
    dx, dy = (XN - cx) / R, (YN - cy) / R
    dz = np.sqrt(np.clip(1 - dx * dx - dy * dy, 0, 1))
    put(cv, left, lit(dx, dy, dz, skin, 0.42, 1.10, 0.15, 12), 0.0, 0.6)
    face = ell(cx, cy, R * ca, R)
    u, v = (XN - cx) / (R * ca), (YN - cy) / R
    rh = np.sqrt(u * u + v * v)
    th = np.arctan2(v, u)
    wob = lambda f, p, a: a * (np.sin(f * th + p) + 0.6 * np.sin((2 * f + 1) * th + 2 * p))
    c = np.zeros(XN.shape + (3,), np.float32)

    def lay(m, col):
        m = f32(m)[..., None]
        c[...] = c * (1 - m) + (col if isinstance(col, np.ndarray) and col.ndim == 3 else C(col)) * m
    e = 0.012
    ins = lambda r0: np.clip((r0 - rh) / e + 0.5, 0, 1)
    rock = f32(C('#7a5a42')[None, None] * (0.72 + 0.6 * n[..., None]))
    lay(np.ones_like(rh), rock)
    # skies, from outside in: day, evening, night with lamps
    B = [(0.925, 0.690, [(0.0, '#d6f2ff'), (0.45, '#7fd0ff'), (1.0, '#2f8ef0')], '#4fae3c', 5, 0.4, 0.010),
         (0.605, 0.410, [(0.0, '#fff0b0'), (0.45, '#ffb05a'), (1.0, '#f0602f')], '#2f8fd0', 3, 1.7, 0.004),
         (0.330, 0.165, [(0.0, '#ff9ad8'), (0.45, '#a05ae0'), (1.0, '#3c2a9a')], '#d08a34', 4, 2.9, 0.008)]
    for r1, r0, sky, gr, f, p, a in B:
        q = np.clip((rh - r0) / (r1 - r0), 0, 1)
        lay(ins(r1), darken('#3a2a24', 0.2))
        lay(ins(r1 - 0.018), ramp(q, sky))
        top = r0 + wob(f, p, a)
        lay(np.clip((top + 0.012 - rh) / e + 0.5, 0, 1), lighten(gr, 0.35))
        lay(np.clip((top - rh) / e + 0.5, 0, 1), f32(C(gr)[None, None] * (0.80 + 0.45 * n[..., None])))
        lay(ins(r0 - 0.050), rock)
    lay(ins(0.075), '#ffd98a')
    sh = 1.06 - 0.20 * np.clip(u * 0.6 + v * 0.7 + 0.2, 0, 1)
    put(cv, face, f32(c * sh[..., None]), 0.0, 0.35)
    cv.glow(ell(cx, cy, 0.030), '#ffd070', 0.030, 1.0)
    cv.over('#fff6d8', np.clip(1 - np.abs(rh - 0.985) / 0.014, 0, 1).astype(np.float32) * 0.8)
    P = lambda r, a: (cx + R * ca * r * math.cos(a), cy + R * r * math.sin(a))

    def tree_(a, r0, h, col, w=1.0):                 # stands on its ring, away from the centre
        (x0, y0), (x1, y1) = P(r0 - 0.01, a), P(r0 + h * 0.55, a)
        cv.shape(line([(x0, y0), (x1, y1)], 0.010 * w), '#6a4024', bevel=0.002, shadow=0, outline=0.3, ow=0.004)
        x, y = P(r0 + h * 0.80, a)
        cv.shape(ell(x, y, R * h * 0.36 * w, R * h * 0.38 * w), col, bevel=0.010, gloss=0.2, shadow=0.15, outline=0.5, ow=0.006)

    def house(a, r0, h, wall, roof):
        t = (-math.sin(a), math.cos(a))
        (x0, y0), (x1, y1), (x2, y2) = P(r0 - 0.012, a), P(r0 + h * 0.58, a), P(r0 + h, a)
        w = R * h * 0.42
        cv.shape(poly([(x0 - t[0] * w, y0 - t[1] * w), (x1 - t[0] * w, y1 - t[1] * w), (x1 + t[0] * w, y1 + t[1] * w), (x0 + t[0] * w, y0 + t[1] * w)]), wall, bevel=0.004, shadow=0.1, outline=0.5, ow=0.005)
        w *= 1.35
        cv.shape(poly([(x1 - t[0] * w, y1 - t[1] * w), (x2, y2), (x1 + t[0] * w, y1 + t[1] * w)]), roof, bevel=0.004, shadow=0, outline=0.5, ow=0.005)
    for a, k in ((-1.62, 0), (-1.30, 1), (-0.98, 0), (-0.62, 2), (-0.25, 0), (0.12, 1), (0.50, 0), (0.88, 0), (1.25, 2), (1.62, 0), (2.02, 1), (2.42, 0), (2.85, 0), (3.28, 2), (3.70, 0), (4.05, 1), (4.36, 0)):
        if k == 0:
            tree_(a, 0.695, 0.175, '#2f8a34')
        elif k == 1:
            house(a, 0.698, 0.140, '#ffffff', '#e2452c')
        else:
            tree_(a, 0.695, 0.135, '#6fc040', 1.2)
    for a in (-1.35, -0.45, 0.55, 1.50, 2.60, 3.75):  # sails on the inner sea
        t = (-math.sin(a), math.cos(a))
        (x0, y0), (x1, y1) = P(0.420, a), P(0.565, a)
        w = 0.030
        cv.shape(poly([(x0 + t[0] * 0.004, y0 + t[1] * 0.004), (x1, y1), (x0 + t[0] * w, y0 + t[1] * w)]), '#ffffff', bevel=0.004, shadow=0.1, outline=0.5, ow=0.005)
        cv.shape(line([(x0 - t[0] * w * 0.7, y0 - t[1] * w * 0.7), (x0 + t[0] * w, y0 + t[1] * w)], 0.013), '#7a3a1c', bevel=0.003, shadow=0, outline=0.4, ow=0.004)
    for a in np.arange(0.2, 6.3, 1.05):
        tree_(a, 0.175, 0.105, '#ff8a2c', 1.1)
    for r0, a, s in ((0.875, -0.80, 1.0), (0.880, 0.32, 0.9), (0.875, 1.95, 1.0), (0.870, 3.05, 0.9), (0.880, -1.98, 0.9)):                                  # clouds
        t = (-math.sin(a), math.cos(a))
        x, y = P(r0, a)
        cv.over('#ffffff', dots([(x + t[0] * k * 0.016 * s, y + t[1] * k * 0.016 * s, 0.0125 * s * (1.25 - 0.3 * abs(k))) for k in (-1.4, -0.5, 0.5, 1.4)]) * 0.95)
    return fin(cv, 'steel')


@reg
def fb12_freefall_neurology_clinic():
    """the snail and the three loops of the inner ear shine gold in a head of teal glass; it looks at a little gyroscope"""
    cv = Canvas(7307)
    cv.fill(rgrad(0.40, 0.42, 0.85, '#2fa5a6', '#04252e', 0.85))
    for k in range(5):                               # waves of balance
        cv.add('#8ff4ea', ring(0.330, 0.420, 0.20 + 0.105 * k, 0.20 + 0.105 * k, 0.008) * (0.22 - 0.035 * k))
    hp = [(0.330, 0.078), (0.450, 0.096), (0.545, 0.162), (0.590, 0.250), (0.603, 0.318), (0.598, 0.362), (0.632, 0.430), (0.662, 0.478), (0.640, 0.505), (0.610, 0.512), (0.628, 0.545), (0.612, 0.566), (0.622, 0.592), (0.600, 0.622),
          (0.606, 0.668), (0.578, 0.712), (0.505, 0.722), (0.440, 0.735), (0.418, 0.790), (0.432, 0.870), (0.500, 0.950), (0.560, 1.10), (-0.08, 1.10), (0.030, 0.960), (0.140, 0.880), (0.175, 0.790), (0.160, 0.690), (0.105, 0.580),
          (0.068, 0.440), (0.080, 0.290), (0.145, 0.165), (0.235, 0.098)]
    head = KP.curve_m(hp, 6)
    cv.glow(head, '#4fe6dc', 0.04, 0.35)
    g = rgrad(0.31, 0.40, 0.62, '#2f9ba0', '#0a3f4c', 0.9)
    cv.shape(head, g, bevel=0.075, gloss=0.55, shadow=0.45)
    rim = np.clip(head - blur(head, 0.016) * 0.96, 0, 1)
    cv.add('#a8fff4', f32(rim * 1.5) * head)
    cv.over('#0a3440', line(spline([(0.520, 0.372), (0.548, 0.386), (0.582, 0.374)], 6), 0.013) * 0.9)                 # closed eye, brow, mouth, nostril
    cv.over('#0a3440', KP.tube([(0.500, 0.305), (0.548, 0.288), (0.592, 0.306)], [0.008, 0.017, 0.010]) * 0.75)
    cv.over('#0a3440', line([(0.560, 0.574), (0.612, 0.566)], 0.011) * 0.8)
    cv.over('#0a3440', ell(0.630, 0.494, 0.011, 0.006) * 0.7)
    # the inner ear
    ox, oy = 0.318, 0.415
    cv.glow(ell(ox, oy, 0.115), '#ffb52a', 0.070, 0.95)
    cv.over('#ffca4a', blur(ell(ox, oy, 0.150), 0.030) * 0.25)
    S = S3(ox, oy, 1.0, yaw=0, pitch=0)
    gold = '#ffc43a'
    c0 = np.array([0.052, 0.050, 0.02])
    sp = []
    for i in range(120):                             # the snail: two and a half turns, thinner and higher towards the middle
        t = i / 119.0
        a = math.radians(-150 + 930 * t)
        r = 0.098 * (1 - t) ** 0.80 + 0.006
        sp.append(c0 + (r * math.cos(a), r * math.sin(a) * 0.94, 0.050 * t))
    S.bar(sp, [0.033, 0.029, 0.024, 0.019, 0.014], gold, em=0.12, gl=1.0)
    v = np.array([-0.045, -0.028, 0.0])
    S.bar([sp[0], (sp[0] + v) / 2 + (0, 0.004, 0), v], [0.033, 0.034, 0.036], gold, em=0.12, gl=1.0)
    S.ball(v, 0.042, gold, em=0.12, gl=1.0)
    for ax, q, k in (((0.18, 0.25, 1.0), (-0.055, -0.080, -0.010), 1.0), ((1.0, 0.45, 0.50), (0.022, -0.078, 0.020), 0.95), ((0.10, 1.0, 0.42), (-0.095, -0.014, 0.025), 0.95)):
        S.hoop(v + np.array(q), 0.070 * k, 0.0170, '#ffd560', axis=ax, em=0.15, gl=1.0)
    S.paint(cv, amb=0.38, sep=0.75, ol=0.65, sh=0.30, sp=16)
    glint(cv, ox + 0.022, oy - 0.028, 0.030, '#fff6d0')
    # the gyroscope
    gx, gy = 0.800, 0.395
    cv.glow(ell(gx, gy, 0.10), '#baf6ff', 0.06, 0.35)
    S = S3(gx, gy, 0.150, yaw=-24, pitch=18, roll=-17)
    S.hoop((0, 0, 0), 0.98, 0.075, '#eef4f8', axis=(0, 0, 1), gl=1.0)
    S.hoop((0, 0, 0), 0.80, 0.060, '#cfdbe4', axis=(1, 0, 0), gl=1.0)
    S.bar([(0, -1.32, 0), (0, 1.32, 0)], 0.050, '#ffffff', gl=1.0)
    S.ball((0, -1.30, 0), 0.095, '#ffc43a', gl=0.9)
    S.ball((0, 1.30, 0), 0.095, '#ffc43a', gl=0.9)
    S.lathe((0, -0.10, 0), (0, 0.10, 0), crisp([(0, 0.0), (0, 0.30), (0, 0.60), (1, 0.60), (1, 0.30), (1, 0)]), '#ff7a3a', gl=0.9)
    S.lathe((0, -0.16, 0), (0, 0.16, 0), crisp([(0, 0.0), (0, 0.16), (1, 0.16), (1, 0)]), '#ffd0a0', gl=0.9)
    S.paint(cv, amb=0.30, sep=0.75, ol=0.65, sh=0.35)
    return fin(cv, 'steel')


@reg
def fb12_synthetic_arts_collective():
    """a robot paints a big floating knot of coloured glass in a round white hall; a visitor points at it"""
    cv = Canvas(7309)
    cv.fill(vgrad('#ffffff', '#dbe3ea', 0.0, 0.80))
    for k in range(9):                               # the round wall: panels, narrower towards the sides
        a = -80 + 20 * k
        x = 0.5 + 0.56 * math.sin(math.radians(a))
        cv.mul(rect(x - 0.003, 0.14, x + 0.003, 0.80), 0.13)
    cv.mul(f32(np.clip((np.abs(XN - 0.5) - 0.22) / 0.34, 0, 1) ** 1.8), 0.22)
    cv.shape(ell(0.5, 0.055, 0.42, 0.085), '#c3cfd9', bevel=0.010, gloss=0.4, shadow=0.10, outline=0.25)
    cv.over('#ffffff', ell(0.5, 0.050, 0.385, 0.068))
    cv.glow(ell(0.5, 0.05, 0.36, 0.06), '#ffffff', 0.05, 0.8)
    fl = f32(np.clip((YN - (0.800 + 0.20 * (XN - 0.5) ** 2)) / 0.004, 0, 1))
    cv.over(vgrad('#c9d3dc', '#eef2f5', 0.80, 1.0), fl)
    cv.mul(blur(ell(0.590, 0.905, 0.240, 0.034), 0.020), 0.42)
    # the sculpture: one broad slab of glass, knotted, that runs through all the colours
    S = S3(0.578, 0.440, 0.240, yaw=-30, pitch=20, roll=14, dist=5.0)
    n = 421
    q = np.linspace(0, 2 * math.pi, n)
    R, r = 0.78, 0.40
    W_ = np.stack([(R + r * np.cos(3 * q)) * np.cos(2 * q), (R + r * np.cos(3 * q)) * np.sin(2 * q), 0.62 * np.sin(3 * q)], 1)
    T_ = np.gradient(W_, axis=0)
    T_[0] = T_[-1] = W_[1] - W_[-2]
    T_ /= np.linalg.norm(T_, axis=1)[:, None]
    pal = [(0.0, '#ff2440'), (0.17, '#ff8a14'), (0.33, '#ffd21f'), (0.50, '#1fc25c'), (0.67, '#1f8cff'), (0.84, '#a63cf4'), (1.0, '#ff2440')]
    V, Nn = np.zeros((n, 3)), np.zeros((n, 3))
    for i in range(n):
        o = np.array([math.cos(2 * q[i]), math.sin(2 * q[i]), 0.0])
        a = 0.55 * math.sin(3 * q[i] + 0.6)
        w = o * math.cos(a) + np.array([0, 0, 1.0]) * math.sin(a)
        w = w - T_[i] * np.dot(T_[i], w)
        V[i] = w / np.linalg.norm(w)
        Nn[i] = np.cross(T_[i], V[i])
    c = ramp(q / (2 * math.pi), pal)
    hw, ht = 0.200, 0.075
    co = [W_ + V * hw + Nn * ht, W_ - V * hw + Nn * ht, W_ - V * hw - Nn * ht, W_ + V * hw - Nn * ht]
    for k in range(4):
        a, b = co[k], co[(k + 1) % 4]
        P = np.stack([a + (b - a) * t for t in np.linspace(0, 1, 4)], 1)
        cc = c if k in (0, 2) else np.clip(c * 0.45 + 0.55, 0, 1)
        S.mesh(P, f32(np.repeat(cc[:, None, :], 4, 1)), em=0.16 if k in (0, 2) else 0.30, gl=0.7)
    S.paint(cv, amb=0.42, dif=0.80, sep=0.65, ol=0.65, ow=0.007, sp=30, sh=0.15)
    # the arm
    dk, jo = '#3c4654', '#ff8a24'
    S = S3(0, 0, 1.0)
    A, B, D = np.array([0.115, 0.905, 0.1]), np.array([0.135, 0.500, 0.1]), np.array([0.235, 0.280, 0.1])
    S.lathe((0.115, 1.02, 0.1), (0.115, 0.880, 0.1), crisp([(0, 0.125), (0.5, 0.125), (0.55, 0.085), (1, 0.075)]), dk, gl=0.7)
    S.bar([A, B], [0.058, 0.046], '#6a788a', gl=0.8)
    S.bar([B, D], [0.045, 0.033], '#6a788a', gl=0.8)
    for p, r in ((A, 0.070), (B, 0.066), (D, 0.050)):
        S.ball(p, r, jo, gl=0.9)
        S.ball(p + (0, 0, 0.030), r * 0.72, dk, gl=0.8)
    tip = np.array([0.400, 0.352, 0.1])
    w = _unit(tip - D)
    S.bar([D, D + w * 0.075], [0.026, 0.022], dk, gl=0.8)
    S.bar([D + w * 0.060, D + w * 0.120], 0.014, '#c98a3c', gl=0.7)
    S.bar([D + w * 0.112, D + w * 0.142], 0.0195, '#dfe6ec', gl=1.0)
    S.bar([D + w * 0.140, D + w * 0.162, tip], [0.021, 0.024, 0.004], '#ff2f7a', gl=0.5)
    S.paint(cv, amb=0.30, sep=0.6, ol=0.65, sh=0.35)
    # a visitor
    cv.mul(blur(ell(0.852, 0.938, 0.055, 0.011), 0.008), 0.4)
    man(cv, 0.855, 0.940, 0.225, -1, '#2f6fc0', a1=128, a2=8, legs='#38465c', hairc='#5a2f18', sh=0.2)
    return fin(cv, 'steel')


@reg
def fb12_orbital_gene_vault():
    """a drawer of frozen vials slides out of the night side of a satellite, one of them wakes"""
    cv = Canvas(7310)
    K.space(cv, '#0a1230', neb='#1c2f66', nstars=90)
    S = S3(0.500, 0.375, 0.430, yaw=-23, pitch=31, roll=0, dist=4.6)
    S.box((0, 0.11, -0.45), (2.24, 1.42, 0.90), '#26334a', gl=0.35, faces={'y-': '#ffc23a', 'x+': '#18202f'})
    for i in range(3):                               # the closed drawers
        for j in range(2):
            x, y = -0.73 + 0.73 * i, -0.24 + 0.66 * j
            if (i, j) == (1, 0):
                S.box((x, y, 0.0), (0.64, 0.54, 0.02), '#04060c')
                continue
            S.box((x, y, 0.020), (0.64, 0.56, 0.08), '#4a5d7c', gl=0.7)
            S.bar([(x - 0.16, y + 0.12, 0.085), (x + 0.16, y + 0.12, 0.085)], 0.032, '#c4d0de', gl=0.9)
            S.ball((x + 0.21, y - 0.15, 0.06), 0.040, '#4fc8ff', em=1.0)
    # the open one
    x, y, d, w, h = 0.0, -0.22, 1.16, 0.64, 0.46
    S.box((x, y + h / 2 - 0.02, d / 2), (w, 0.04, d), '#1b2434')
    S.box((x - w / 2 + 0.02, y, d / 2), (0.045, h, d), '#8fa6c6', gl=0.6)
    S.box((x + w / 2 - 0.02, y, d / 2), (0.045, h, d), '#7089ad', gl=0.6)
    S.box((x, y + 0.005, d + 0.02), (w + 0.06, h + 0.06, 0.08), '#9db4d4', gl=0.8)
    S.bar([(x - 0.16, y + 0.05, d + 0.095), (x + 0.16, y + 0.05, d + 0.095)], 0.036, '#ffffff', gl=1.0)
    S.box((x, y + 0.02, d / 2), (w - 0.07, 0.03, d - 0.06), '#c4d8ee', gl=0.5)
    hot_ = None
    for k in range(3):
        for q in (-1, 1):
            vx, vz = x + q * 0.145, 0.245 + 0.330 * k
            hot = (k == 2 and q == 1)
            S.lathe((vx, y + 0.12, vz), (vx, y - 0.37, vz), crisp([(0, 0.0), (0, 0.118), (0.84, 0.118), (0.90, 0.088), (1.0, 0.088)]), '#ffd23a' if hot else '#dff3fc', em=0.80 if hot else 0.16, gl=1.0, n=36)
            S.lathe((vx, y - 0.355, vz), (vx, y - 0.480, vz), crisp([(0, 0.0), (0, 0.105), (1, 0.105), (1, 0)]), '#ff7a1f' if hot else '#2f7ce0', gl=0.8, n=36)
            if hot:
                hot_ = S.xy((vx, y - 0.14, vz))
    S.paint(cv, amb=0.28, sep=0.65, ol=0.65, pts=[((x + 0.145, y - 0.20, 1.10), '#ffc04a', 0.9, 0.45)])
    cv.glow(ell(hot_[0], hot_[1], 0.040, 0.075), '#ffb82a', 0.060, 1.1)
    glint(cv, hot_[0] - 0.022, hot_[1] - 0.045, 0.036)
    # frost smoke: it wells over the edges and sinks away
    (lx, ly), (rx_, ry_) = S.xy((x - 0.35, y + 0.26, d)), S.xy((x + 0.36, y + 0.26, d))
    rng = cv.rng
    fall = [spline([(lx + 0.02, ly - 0.16), (lx - 0.045, ly - 0.06), (lx - 0.030, ly + 0.09), (lx + 0.10, ly + 0.155)], 10), spline([(rx_ + 0.005, ry_ - 0.13), (rx_ + 0.070, ry_ - 0.02), (rx_ + 0.060, ry_ + 0.11), (rx_ + 0.22, ry_ + 0.175)], 10),
            spline([(lx - 0.05, ly + 0.165), ((lx + rx_) / 2, ly + 0.140), (rx_ + 0.10, ry_ + 0.170), (0.90, 0.900)], 10)]
    for pth, w, nn in zip(fall, (0.085, 0.085, 0.110), (30, 30, 50)):
        for i in range(nn):
            t = i / (nn - 1.0)
            px, py = pth[int(t * (len(pth) - 1))]
            q = w * (0.55 + 0.65 * t) * rng.uniform(0.7, 1.15)
            px, py = px + rng.normal(0, 0.022), py + rng.normal(0, 0.016)
            g = np.clip(1 - np.hypot(XN - px, YN - py) / q, 0, 1)
            m = f32(ss(0.0, 0.80, g)) * (0.34 if t < 0.9 else 0.22)
            l_ = np.clip(0.93 - 0.45 * ((XN - px) * 0.5 + (YN - py)) / q, 0.66, 1)
            cv.over(f32(C('#f2f8ff') * l_[..., None]), m)
    return fin(cv, 'steel')


@reg
def fb12_nanoswarm_salvage_yard():
    """a dead rocket stage is eaten from one end by a silver swarm that stacks clean billets"""
    cv = Canvas(7311)
    K.space(cv, '#0a1438', neb='#22408c', nstars=60)
    horizon_earth(cv, 0.810, 1.25, 0.42)
    S = S3(0.345, 0.555, 0.52, yaw=-24, pitch=8, roll=27, dist=5.0)
    rng = cv.rng
    n = noise(cv.rng, 12, 3)

    def paintwork(t, q):
        if 0.30 < t < 0.36 or 0.60 < t < 0.63:
            return '#2c3442'
        if 0.36 <= t <= 0.44:
            return '#e04a2a'
        k = n[int(abs(t * 330) % 383), int(abs(q * 1.05) % 383)]
        return mix('#f1efe8', '#b0703c', float(np.clip((k - 0.60) * 5, 0, 0.8)))
    S.lathe((-0.62, 0, 0), (0.78, 0, 0), [(t, 0.255) for t in np.linspace(0, 1, 60)], paintwork, gl=0.6, n=90)
    S.lathe((-0.62, 0, 0), (-0.61, 0, 0), [(0, 0.0), (1, 0.255)], '#59636f', gl=0.4)
    S.lathe((-0.60, 0, 0), (-0.98, 0, 0), [(0, 0.055), (0.12, 0.060), (0.30, 0.105), (0.60, 0.165), (1.0, 0.205)], '#8c7a6a', gl=0.8)
    S.lathe((-0.62, 0, 0), (-0.96, 0, 0), [(0.2, 0.05), (0.6, 0.145), (1.0, 0.190)], '#2a2420', gl=0.2)
    for q in (25, 205):
        a = math.radians(q)
        S.bar([(-0.55, 0.275 * math.cos(a), 0.275 * math.sin(a)), (0.60, 0.275 * math.cos(a), 0.275 * math.sin(a))], 0.022, '#c9ced6', gl=0.7)
    ex, ey = S.xy((0.42, 0, 0.12))
    ux, uy = math.cos(math.radians(27)), -math.sin(math.radians(27))
    t = (XN - ex) * ux + (YN - ey) * uy
    nz = noise(cv.rng, 26, 2)
    nz = (nz - nz.min()) / (nz.max() - nz.min())
    f = -t / 0.105 + (nz - 0.5) * 1.9
    keep = f32(np.clip(f * 5 + 0.5, 0, 1))
    m = S.paint(cv, amb=0.26, ol=0.6, keep=keep)
    cv.add('#eaf6ff', f32(np.clip(1 - np.abs(f) / 0.55, 0, 1)) * m)
    # the billets
    B = S3(0.775, 0.245, 0.150, yaw=-32, pitch=24, dist=6.0)
    for j, nn in enumerate((3, 2, 1)):
        for i in range(nn):
            x, y = (i - (nn - 1) / 2.0) * 0.60, 0.42 - 0.40 * j
            P = [(-0.27, 0.18), (0.27, 0.18), (0.21, -0.18), (-0.21, -0.18)]
            for k in range(4):
                a, b = P[k], P[(k + 1) % 4]
                B.quad([(x + a[0], y + a[1], -0.62), (x + b[0], y + b[1], -0.62), (x + b[0], y + b[1], 0.62), (x + a[0], y + a[1], 0.62)], '#e6eef6', gl=0.9)
            B.quad([(x + p[0], y + p[1], 0.62) for p in P], '#c2cfdd', gl=0.6)
    # the swarm: a glittering stream from the eaten end up to the stack
    path = spline([(ex - 0.055, ey + 0.040), (ex + 0.045, ey - 0.045), (0.660, 0.420), (0.760, 0.360)], 12)
    cv.glow(line(path, 0.050), '#9fd8ff', 0.050, 0.55)
    ds = [[], [], []]
    for _ in range(330):
        u = rng.random() ** 1.5
        x, y = path[int(u * (len(path) - 1))]
        s = 0.090 * (1 - u) + 0.030
        x, y = x + rng.normal(0, s * 0.62), y + rng.normal(0, s * 0.62)
        ds[int(rng.integers(3))].append((x, y, 0.0035 + 0.0060 * rng.random()))
    for q, c in zip(ds, ('#ffffff', '#bcd6ee', '#6f8fb4')):
        cv.over(c, dots(q))
    B.paint(cv, amb=0.34, ol=0.6, sep=0.7)
    for x, y, r in ((ex - 0.030, ey - 0.055, 0.050), (ex + 0.070, ey + 0.020, 0.040), (0.640, 0.455, 0.045), (ex + 0.010, ey + 0.085, 0.036), (0.735, 0.395, 0.034)):
        glint(cv, x, y, r)
    return fin(cv, 'steel')


AFRICA = [(-0.42, -0.20), (-0.41, -0.34), (-0.31, -0.49), (-0.13, -0.545), (0.02, -0.49), (0.19, -0.475), (0.27, -0.43), (0.36, -0.25), (0.52, -0.17), (0.42, 0.04), (0.345, 0.16), (0.345, 0.33), (0.23, 0.49), (0.07, 0.585), (-0.015, 0.55),
          (-0.065, 0.34), (-0.09, 0.15), (-0.11, 0.03), (-0.20, -0.055), (-0.34, -0.065)]
ARABIA = [(0.29, -0.47), (0.41, -0.47), (0.55, -0.38), (0.60, -0.29), (0.47, -0.19), (0.39, -0.26)]
EUROPE = [(-0.31, -0.585), (-0.31, -0.69), (-0.19, -0.70), (-0.20, -0.77), (-0.06, -0.83), (0.00, -0.92), (0.14, -0.955), (0.30, -0.905), (0.46, -0.84), (0.60, -0.72), (0.55, -0.60), (0.43, -0.61), (0.44, -0.53), (0.26, -0.535),
          (0.17, -0.60), (0.12, -0.555), (0.05, -0.61), (-0.02, -0.66), (-0.12, -0.645), (-0.20, -0.585)]


@reg
def fb12_sensorium_uplink():
    """the night side of the Earth grows nerves of gold; one thread of light goes up to a satellite"""
    cv = Canvas(7313)
    K.space(cv, '#0a1236', neb='#1f3a86', nstars=80)
    cx, cy, R = 0.460, 0.550, 0.385
    dx, dy = (XN - cx) / R, (YN - cy) / R
    rr = np.sqrt(dx * dx + dy * dy)
    disc = ell(cx, cy, R)
    for w, k in ((0.13, 0.40), (0.035, 0.75)):
        cv.add('#3f9cff', f32(np.exp(-np.clip(rr - 1, 0, 9) / w) * (rr > 1) * k * np.clip(0.75 - 0.35 * dx - 0.30 * dy, 0.2, 1)))
    dz = np.sqrt(np.clip(1 - rr * rr, 0, 1))
    n = noise(cv.rng, 9, 3)
    lit_ = np.clip(-0.62 * dx - 0.55 * dy - 0.25, 0, 1)[..., None]          # the last of the day at the edge
    sea = f32(ramp(dz, [(0.0, '#2f7fd8'), (0.35, '#123f8c'), (1.0, '#0a2560')]) * (0.80 + 0.4 * n[..., None]) + C('#3fa0ff') * lit_ * 0.75)
    cv.shape(disc, sea, bevel=0, shadow=0, outline=0.4, grad=0)
    tp = lambda pts: [(cx + x * R, cy + y * R) for x, y in pts]
    land = union(*[KP.curve_m(tp(q), 5) for q in (AFRICA, ARABIA, EUROPE)] + [KP.tube(tp([(0.475, 0.20), (0.455, 0.34)]), [0.030, 0.022])]) * disc
    cv.glow(land, '#ffb02a', 0.018, 0.45)
    cv.shape(land, f32(ramp(n, [(0.3, '#14321f'), (0.6, '#24502c'), (0.8, '#3a5a2c')])), bevel=0.012, gloss=0.2, shadow=0.35, outline=0.5)
    cv.over('#ffc85a', np.clip(land - blur(land, 0.004) * 0.98, 0, 1) * 0.6)
    # nerve cells on the land
    r = cv.rng
    N = [(-0.27, -0.30), (-0.02, -0.33), (0.20, -0.30), (0.02, -0.08), (0.25, -0.05), (0.13, 0.18), (0.12, 0.40), (-0.12, -0.72), (0.12, -0.76), (0.34, -0.72), (0.46, -0.34), (-0.10, -0.47)]
    E = [(0, 1), (1, 2), (1, 3), (2, 4), (3, 4), (3, 5), (4, 5), (5, 6), (7, 8), (8, 9), (2, 10), (9, 10), (0, 11), (11, 1), (11, 7), (0, 3)]
    Q = tp(N)
    thr, fine = Z(), Z()
    for i, j in E:
        (x0, y0), (x1, y1) = Q[i], Q[j]
        L = math.hypot(x1 - x0, y1 - y0)
        nx_, ny_ = -(y1 - y0) / L, (x1 - x0) / L
        b1, b2 = r.uniform(-0.16, 0.16) * L, r.uniform(-0.16, 0.16) * L
        p = spline([(x0, y0), (x0 + (x1 - x0) * 0.35 + nx_ * b1, y0 + (y1 - y0) * 0.35 + ny_ * b1), (x0 + (x1 - x0) * 0.68 + nx_ * b2, y0 + (y1 - y0) * 0.68 + ny_ * b2), (x1, y1)], 8)
        thr = np.maximum(thr, tub(p, [0.021, 0.015, 0.013, 0.015, 0.021]))
    for i, (x, y) in enumerate(Q):                   # dendrites
        for k in range(4):
            a = 1.57 * k + r.uniform(0, 1.0)
            L = R * r.uniform(0.09, 0.14)
            q = (x + math.cos(a) * L * 0.55, y + math.sin(a) * L * 0.55)
            fine = np.maximum(fine, KP.tube([(x, y), q], [0.014, 0.008]))
            for sg in (-1, 1):
                b = a + sg * 0.60
                fine = np.maximum(fine, KP.tube([q, (q[0] + math.cos(b) * L * 0.5, q[1] + math.sin(b) * L * 0.5)], [0.008, 0.004]))
    fine = fine * blur(land, 0.006)
    allm = union(thr, fine)
    cv.glow(allm, '#ff9a1a', 0.020, 1.15)
    cv.over('#ffc23a', allm)
    cv.over('#fff2b8', KP_thin(thr))
    for i, (x, y) in enumerate(Q):
        cv.glow(ell(x, y, 0.014), '#ffc84a', 0.020, 1.0)
        cv.over('#fffbe2', ell(x, y, 0.0135))
    # the thread and the satellite
    sx, sy = 0.830, 0.185
    ax, ay = Q[2]
    p = bz((ax, ay), (ax + 0.05, ay - 0.16), (sx - 0.20, sy + 0.14), (sx - 0.035, sy + 0.045), 40)
    soft_line(cv, p, 0.013, '#ffcf4a', 0.022, 1.2)
    for t in (0.35, 0.62, 0.85):
        x, y = p[int(t * 40)]
        cv.over('#ffffff', ell(x, y, 0.013))
        cv.glow(ell(x, y, 0.012), '#ffe08a', 0.022, 1.0)
    S = S3(sx, sy, 0.265, yaw=-26, pitch=16, roll=38)
    for q in (-1, 1):
        sat_wing(S, (q * 0.17, 0, 0), (q, 0, 0), (0, 0.4, 1), 0.36, 0.30, '#3f7cf0', 4, 2)
        S.bar([(q * 0.1, 0, 0), (q * 0.2, 0, 0)], 0.022, '#dfe6ec')
    S.box((0, 0, 0), (0.24, 0.28, 0.24), '#ffc648', gl=0.9)
    S.lathe((0, 0.13, 0), (0, 0.25, 0), [(0, 0.05), (1, 0.14)], '#f4f8fb', gl=0.7)
    S.paint(cv, amb=0.32, ol=0.6)
    return fin(cv, 'steel')


def KP_thin(m):
    """the bright core of a drawn thread"""
    return f32(np.clip(blur(m, 0.0025) * 2.4 - 1.35, 0, 1))


@reg
def fb12_shepherded_asteroid_warrens():
    """an asteroid sliced open: galleries and round rooms like an ants' nest, all of them lit"""
    cv = Canvas(7314)
    K.space(cv, '#1a1430', neb='#4a2f5c', nstars=70)
    n1, n2, n3 = noise(cv.rng, 5, 4), noise(cv.rng, 18, 3), noise(cv.rng, 40, 2)
    out = KP.curve_m([(0.070, 0.520), (0.085, 0.330), (0.200, 0.180), (0.330, 0.105), (0.520, 0.085), (0.700, 0.130), (0.850, 0.240), (0.925, 0.420), (0.915, 0.610), (0.840, 0.770), (0.690, 0.880), (0.500, 0.915), (0.300, 0.880), (0.150, 0.740)], 8)
    dx, dy = (XN - 0.5) / 0.44, (YN - 0.5) / 0.43
    dz = np.sqrt(np.clip(1.06 - dx * dx - dy * dy, 0.02, 1))
    gx, gy = (np.roll(n2, 3, 1) - np.roll(n2, -3, 1)) * 3.2, (np.roll(n2, 3, 0) - np.roll(n2, -3, 0)) * 3.2
    put(cv, out, lit(dx * 0.8 + gx, dy * 0.8 + gy, dz, f32(C('#8a6a50') * (0.72 + 0.6 * n1[..., None])), 0.16, 0.95, 0.10, 8), 0.0, 0.65)
    # the cut face
    cut = KP.curve_m([(0.150, 0.530), (0.165, 0.370), (0.265, 0.245), (0.400, 0.185), (0.560, 0.170), (0.720, 0.220), (0.830, 0.330), (0.875, 0.480), (0.850, 0.640), (0.760, 0.765), (0.620, 0.840), (0.460, 0.850), (0.300, 0.800), (0.190, 0.690)], 8)
    layer = 0.5 + 0.5 * np.sin((YN * 26 + XN * 9) + (n1 - 0.5) * 16)
    face = f32(ramp(0.55 * n1 + 0.45 * layer, [(0.15, '#7a4c2a'), (0.5, '#a87042'), (0.85, '#c98f58')]) * (0.90 + 0.2 * n3[..., None]))
    cv.shape(cut, face, bevel=0.012, gloss=0.05, shadow=0.15, outline=0.6)
    cv.over('#f4c890', np.clip(cut - shift(cut, 0.006, 0.008), 0, 1) * 0.65)
    # rooms (x, y, half width, half height) and the galleries between them
    R_ = [(0.300, 0.350, 0.088, 0.062), (0.540, 0.290, 0.100, 0.062), (0.745, 0.400, 0.078, 0.060), (0.430, 0.520, 0.110, 0.078), (0.690, 0.590, 0.098, 0.068), (0.270, 0.640, 0.070, 0.056), (0.500, 0.745, 0.100, 0.060)]
    G_ = [((0, 1), 0.10), ((1, 2), -0.12), ((0, 3), 0.16), ((1, 3), -0.10), ((3, 4), 0.16), ((2, 4), 0.14), ((3, 5), -0.12), ((5, 6), 0.10), ((4, 6), -0.14), ((3, 6), 0.10)]
    tun = Z()
    for (i, j), b in G_:
        (x0, y0), (x1, y1) = R_[i][:2], R_[j][:2]
        q = [(x0, y0), ((x0 + x1) / 2 - (y1 - y0) * b * 1.4, (y0 + y1) / 2 + (x1 - x0) * b * 1.4), (x1, y1)]
        tun = np.maximum(tun, line(spline(q, 10), 0.040))
    for q in ([(0.540, 0.290), (0.560, 0.200), (0.585, 0.060)], [(0.300, 0.350), (0.220, 0.300), (0.150, 0.230)], [(0.690, 0.590), (0.800, 0.640), (0.920, 0.690)], [(0.745, 0.400), (0.800, 0.330), (0.850, 0.280)]):
        tun = np.maximum(tun, line(spline(q, 10), 0.036) * cut)
    rooms = union(*[ell(*q) for q in R_])
    hole = union(tun, rooms)
    lamp = np.zeros_like(XN)
    for x, y, a, b in R_:
        lamp = np.maximum(lamp, np.clip(1.10 - np.hypot((XN - x) / (a * 1.9), (YN - y + b * 0.35) / (b * 1.9)), 0, 1))
    c = ramp(lamp, [(0.0, '#8a3a10'), (0.35, '#e8862a'), (0.70, '#ffc65a'), (1.0, '#fff2c0')])
    cv.mul(np.clip(blur(hole, 0.010) * 1.6, 0, 1) * (1 - hole), 0.50)
    cv.glow(hole, '#ff9a2c', 0.030, 0.40)
    cv.over(c, hole)
    cv.mul(np.clip(hole - shift(hole, 0.007, 0.010), 0, 1), 0.55)            # thickness of the rock above
    cv.over('#fff0b8', np.clip(hole - shift(hole, -0.005, -0.007), 0, 1) * 0.6)
    fl = lambda x, y, a, b, k: (KP_floor(x, y, a, b, k))
    # floors and what goes on in the rooms
    for x, y, a, b in R_:
        cv.over('#7a4420', ell(x, y, a, b) * f32(np.clip((YN - (y + b * 0.48)) / 0.003, 0, 1)))
    f = lambda i: R_[i][1] + R_[i][3] * 0.50
    tree = lambda x, y, s: K.tree(cv, x, y, s, leaf='#4fae34')
    tree(0.430 - 0.045, f(3), 0.112)
    tree(0.430 + 0.050, f(3), 0.088)
    man(cv, 0.434, f(3) + 0.004, 0.086, 1, '#2f6fc0', a1=20, a2=-15, sh=0.1)
    for x, d, c_ in ((0.500, 1, '#c23a3a'), (0.585, -1, '#2f8f5a')):
        man(cv, x, f(1) + 0.002, 0.090, d, c_, a1=70, a2=-10, sh=0.1)
    cv.shape(rect(0.527, f(1) - 0.034, 0.560, f(1) - 0.024), '#5a2f14', bevel=0.003, shadow=0.1)
    cv.shape(rect(0.539, f(1) - 0.026, 0.548, f(1)), '#5a2f14', bevel=0.002, shadow=0)
    for k in range(3):                               # shelves of green, beds, a pool
        cv.shape(rect(0.250, f(0) - 0.022 - 0.026 * k, 0.350, f(0) - 0.014 - 0.026 * k), '#6a3a1c', bevel=0.002, shadow=0, outline=0.3)
        cv.over('#4fae34', union(*[ell(0.262 + 0.019 * i, f(0) - 0.025 - 0.026 * k, 0.010, 0.0085) for i in range(5)]))
    cv.over('#2f9ce0', ell(0.690, f(4) + 0.006, 0.078, 0.022))
    cv.over('#c8f0ff', ell(0.670, f(4) + 0.001, 0.040, 0.006) * 0.9)
    man(cv, 0.742, f(4), 0.088, -1, '#ffd84a', a1=110, a2=95, sh=0.1)
    for x in (0.470, 0.535):
        cv.shape(rrect(x - 0.027, f(6) - 0.022, x + 0.027, f(6) - 0.004, 0.006), '#f4f6f8', bevel=0.004, shadow=0.1, outline=0.45, ow=0.005)
        cv.shape(rrect(x - 0.010, f(6) - 0.024, x + 0.027, f(6) - 0.006, 0.006), '#3f7fd0', bevel=0.004, shadow=0, outline=0.35, ow=0.005)
    man(cv, 0.262, f(5), 0.084, 1, '#e8862a', a1=100, a2=20, sh=0.1)
    cv.shape(rect(0.292, f(5) - 0.040, 0.318, f(5)), '#8a94a0', bevel=0.004, gloss=0.6, shadow=0.1)
    man(cv, 0.745, f(2), 0.084, -1, '#8a4ad0', a1=30, a2=-20, stride=0.10, sh=0.1)
    # craters on the crust
    for x, y, r in ((0.112, 0.600, 0.026), (0.250, 0.160, 0.030), (0.885, 0.560, 0.024), (0.760, 0.840, 0.028), (0.700, 0.160, 0.022), (0.350, 0.885, 0.020)):
        cv.mul(ell(x, y, r, r * 0.8) * out, 0.38)
        cv.add('#f0d0b0', np.clip(shift(ell(x, y, r, r * 0.8), 0.005, 0.007) - ell(x, y, r, r * 0.8), 0, 1) * out * 0.35)
    return fin(cv, 'steel')


def KP_floor(x, y, a, b, k):
    return y + b * k


@reg
def fb12_gravitic_interdiction_grid():
    """space itself is bent round the station: the missile follows its line and misses"""
    cv = Canvas(7315)
    cv.fill(rgrad(0.5, 0.56, 0.85, '#0e5a40', '#03140f', 0.85))
    sx, sy = 0.520, 0.590
    A = 0.235

    def bend(x, y):                                  # the line is pushed off the station, most of all close by
        dx, dy = x - sx, y - sy
        d = math.hypot(dx, dy) + 1e-6
        q = (d ** 3 + A ** 3) ** (1 / 3.0)
        return sx + dx / d * q, sy + dy / d * q
    G, near = [], []
    for k in np.arange(-0.98, 1.0, 0.098):
        for h in (0, 1):
            pts = [bend(sx + (t if h else k + 0.049), sy + (k + 0.049 if h else t)) for t in np.linspace(-0.95, 0.95, 110)]
            G.append(pts)
    gm = lines(G, 0.0095)
    d = np.hypot(XN - sx, YN - sy)
    cv.glow(gm, '#2fe08a', 0.010, 0.55)
    cv.over(ramp(d, [(0.20, '#d8ffe4'), (0.34, '#5ff2a4'), (0.60, '#25a86c'), (0.85, '#187a52')]), gm)
    cv.glow(ring(sx, sy, A, A, 0.02), '#7dffc0', 0.035, 0.75)
    cv.over('#eafff2', ring(sx, sy, A * 0.985, A * 0.985, 0.010) * 0.8)
    # the station
    S = S3(sx, sy, 0.170, yaw=0, pitch=57, roll=12, dist=6)
    S.hoop((0, 0, 0), 0.92, 0.155, '#f4f8fa', axis=(0, 1, 0), gl=0.8)
    for k in range(4):
        a = math.radians(90 * k + 28)
        S.bar([(0, 0, 0), (0.85 * math.cos(a), 0, 0.85 * math.sin(a))], 0.062, '#cfd9e0', gl=0.7)
    S.ball((0, 0, 0), 0.27, '#ffffff', gl=0.9)
    S.bar([(0, -0.62, 0), (0, 0.2, 0)], 0.07, '#dfe8ee', gl=0.8)
    S.ball((0, -0.64, 0), 0.12, '#5fffb0', em=0.8)
    for k in range(14):
        a = math.radians(360 * k / 14)
        S.ball((0.94 * math.cos(a), -0.115, 0.94 * math.sin(a)), 0.052, '#ffd86a', em=1.0)
    S.paint(cv, amb=0.32, sep=0.65, ol=0.65, sh=0.25)
    # the missile and its path
    y0 = -0.108
    P = [bend(sx + t, sy + y0) for t in np.linspace(-0.95, 0.95, 160)]
    i0 = 101
    trail = P[:i0]
    cv.glow(line(trail, 0.020), '#ff7a1a', 0.022, 1.0)
    cv.over(hgrad('#c23a08', '#ffc45a', 0.0, 0.62), line(trail, 0.022))
    cv.over('#ffe8b8', line(P[:i0][30:], 0.008) * 0.9)
    for k in range(i0 + 30, 158, 8):                 # where it will go
        cv.over('#ffb060', line([P[k], P[min(159, k + 4)]], 0.013) * 0.95)
    (xa, ya), (xb, yb) = P[i0 - 6], P[i0 + 16]
    ang = math.degrees(math.atan2(-(yb - ya), xb - xa))
    x, y = P[i0 + 3]
    S = S3(x, y, 0.150, yaw=-14, pitch=6, roll=ang)
    S.lathe((-0.95, 0, 0), (0.98, 0, 0), [(0.0, 0.17), (0.04, 0.21), (0.62, 0.21), (0.74, 0.195), (0.86, 0.140), (0.95, 0.065), (1.0, 0.0)], lambda t, q: '#fff4e8' if 0.10 < t < 0.20 else '#ff7a1e' if t < 0.70 else '#e2401a', gl=0.9)
    for q in (0, 90, 180, 270):
        a = math.radians(q + 45)
        c, s_ = math.cos(a), math.sin(a)
        S.quad([(-0.92, 0.18 * c, 0.18 * s_), (-0.42, 0.18 * c, 0.18 * s_), (-0.74, 0.50 * c, 0.50 * s_), (-1.06, 0.50 * c, 0.50 * s_)], '#b8300e', gl=0.6)
    a = math.radians(ang)
    fx, fy = x - math.cos(a) * 0.145, y + math.sin(a) * 0.145
    flare(cv, fx + math.cos(a) * 0.02, fy - math.sin(a) * 0.02, 180 - ang, 0.17, 0.036, '#ffb02a')
    S.paint(cv, amb=0.32, sep=0.6, ol=0.7, sh=0.2)
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------ fourth batch
def tug(cv, x, y, s, ang, col, sh=0.3, flame=1.0):
    """a small tug seen from the side and a little from above, heading for `ang` (counter-clockwise from +x)"""
    a = math.radians(ang)
    if flame:
        flare(cv, x - math.cos(a) * s * 0.60, y + math.sin(a) * s * 0.60, 180 - ang, s * 1.05 * flame, s * 0.20, '#6fd0ff')
    S = S3(x, y, s, yaw=-20, pitch=24, roll=ang)
    S.lathe((-0.62, 0, 0), (0.70, 0, 0), crisp([(0, 0.0), (0, 0.26), (0.10, 0.30), (0.62, 0.30), (0.80, 0.24), (0.93, 0.12), (1.0, 0.0)]), lambda t, q: '#ffffff' if 0.52 < t < 0.64 else col, gl=0.9)
    S.lathe((-0.60, 0, 0), (-0.80, 0, 0), [(0, 0.12), (1, 0.21)], '#59636f', gl=0.6)
    S.box((0.12, -0.33, 0), (0.42, 0.22, 0.34), '#ffffff', gl=0.8)
    S.box((0.20, -0.34, 0.01), (0.30, 0.13, 0.36), '#1c3c66', gl=1.0)
    for q in (-1, 1):
        S.bar([(-0.52, 0.02, q * 0.40), (0.22, 0.02, q * 0.40)], 0.105, '#dfe6ec', gl=0.8)
    S.paint(cv, amb=0.34, sep=0.6, ol=0.75, ow=0.007, sh=sh)


@reg
def fb4_cislunar_traffic_authority():
    """a motorway from the Earth to the Moon: lanes, dashes, a sign bridge, and tugs that keep their lane"""
    cv = Canvas(7316)
    K.space(cv, '#0b1030', neb='#1d3c8c', nstars=80)
    K.planet(cv, 0.165, 0.545, 0.215, 'earth')
    K.planet(cv, 0.800, 0.190, 0.105, 'moon')
    N = 120
    C_ = bz((-0.130, 0.865), (1.010, 1.015), (0.310, 0.560), (0.770, 0.250), N)
    wd = [0.165 * (1 - i / N) ** 1.15 + 0.018 for i in range(N + 1)]

    def pos(i, u):
        i = min(max(i, 0.0), N - 1e-6)
        k = int(i)
        f = i - k
        a, b = C_[max(0, k - 1)], C_[min(N, k + 2)]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
        w = wd[k] * (1 - f) + wd[k + 1] * f
        return C_[k][0] * (1 - f) + C_[k + 1][0] * f + nx * w * u, C_[k][1] * (1 - f) + C_[k + 1][1] * f + ny * w * u

    def strip(u0, u1, i0=0.0, i1=float(N), n=90):
        q = np.linspace(i0, i1, n)
        return poly([pos(i, u0) for i in q] + [pos(i, u1) for i in q[::-1]])

    def tug_at(i, u, s, col, **kw):                  # on its lane, along its lane
        a, b = C_[i - 3], C_[i + 3]
        tug(cv, *pos(i, u), s, math.degrees(math.atan2(a[1] - b[1], b[0] - a[0])), col, **kw)
    road = strip(-1, 1)
    cv.glow(road, '#2f7cff', 0.040, 0.85)
    for k, c in enumerate(('#1746b8', '#2470ea', '#1746b8')):
        m = strip(-1 + 2 * k / 3.0, -1 + 2 * (k + 1) / 3.0)
        cv.over(vgrad(lighten(c, 0.12), c, 0.25, 0.95), m)
    cv.add('#8fd0ff', np.clip(road - blur(road, 0.012), 0, 1) * 0.35)
    for u in (-1, 1):
        cv.over('#ffd21f', strip(u - 0.075, u + 0.075))
    for u in (-1 / 3.0, 1 / 3.0):                    # dashes, all of one length on the road
        i = 1.0
        while i < N - 3:
            L = 30.0 * wd[int(i)] / 0.165 * 0.62 + 0.9
            cv.over('#ffffff', strip(u - 0.055, u + 0.055, i, min(N, i + L * 0.55), 8))
            i += L
    # the sign bridge
    i = 69.0
    (xl, yl), (xr, yr) = pos(i, 1.28), pos(i, -1.28)
    if xl > xr:
        xl, yl, xr, yr = xr, yr, xl, yl
    h = 0.205
    for x, y in ((xl, yl), (xr, yr)):
        cv.shape(line([(x, y), (x, y - h)], 0.021), '#cfd8e2', bevel=0.007, gloss=0.7, shadow=0.35, outline=0.65)
    tug_at(50, 0.62, 0.112, '#ff7a1f')
    tug_at(88, 0.66, 0.056, '#ff4a3a', sh=0.2)
    ym = (yl + yr) / 2 - h
    cv.shape(poly([(xl - 0.022, yl - h - 0.020), (xr + 0.022, yr - h - 0.020), (xr + 0.022, yr - h + 0.052), (xl - 0.022, yl - h + 0.052)]), '#27354c', bevel=0.010, gloss=0.5, shadow=0.45, outline=0.6)
    for k in range(3):
        x = xl + (xr - xl) * (k + 0.5) / 3.0
        y = yl + (yr - yl) * (k + 0.5) / 3.0 - h + 0.016
        c = ('#3dff7a', '#3dff7a', '#ff4438')[k]
        if k < 2:                                    # an arrow for a free lane, a cross for a closed one
            m = union(line([(x, y + 0.021), (x, y - 0.010)], 0.0125), poly([(x - 0.022, y - 0.002), (x, y - 0.027), (x + 0.022, y - 0.002)]))
        else:
            m = union(line([(x - 0.017, y - 0.017), (x + 0.017, y + 0.017)], 0.0125), line([(x - 0.017, y + 0.017), (x + 0.017, y - 0.017)], 0.0125))
        cv.glow(m, c, 0.012, 0.9)
        cv.over(c, m)
    tug_at(19, -0.05, 0.150, '#ffe03a')
    return fin(cv, 'steel')


@reg
def fb4_cislunar_magsail_tugs():
    """a hoop as big as a town, a skin of field lines in it, and one small box on long tethers"""
    cv = Canvas(7317)
    K.space(cv, '#060a22', neb='#17358c', nstars=80)
    S = S3(0.5, 0.5, 0.400, dist=7.0)
    n_ = _unit((0.60, -0.60, 0.53))                  # the way it pulls
    e_ = _unit(np.cross(n_, (0.0, 0.0, 1.0)))
    f_ = np.cross(n_, e_)
    H0 = np.array([0.190, -0.190, 0.0])
    R = 0.860
    box = np.array([-0.700, 0.700, -0.45])
    M = np.stack([n_, e_, f_], 1)
    rim = [H0 + R * (e_ * math.cos(a) + f_ * math.sin(a)) for a in np.radians(np.arange(0, 360, 60) + 15)]
    for p in rim:                                    # tethers
        S.bar([p, box + n_ * 0.24], 0.0145, '#dfe9f6', em=0.35)
    S.box(box, (0.50, 0.30, 0.30), '#ff7d1f', gl=0.6, rot_=M)
    for k in np.linspace(-0.20, 0.20, 5):
        S.box(box + n_ * k, (0.030, 0.325, 0.325), '#ffa85a', gl=0.6, rot_=M)
    for k in (-0.25, 0.25):
        S.box(box + n_ * k, (0.030, 0.340, 0.340), '#fff0dc', gl=0.6, rot_=M)
    S.paint(cv, amb=0.32, sep=0.6, ol=0.7)
    # the film
    nr, na = 40, 121
    P, c = np.zeros((nr, na, 3)), np.zeros((nr, na, 3), np.float32)
    nz = noise(cv.rng, 4, 2)
    pal = [(0.0, '#1238d8'), (0.22, '#1f9cff'), (0.40, '#4ff0ff'), (0.55, '#3f6cff'), (0.70, '#9a4cff'), (0.84, '#ff6ad8'), (0.93, '#5a5cff'), (1.0, '#1238d8')]
    tt = np.zeros((nr, na))
    for i in range(nr):
        rho = i / (nr - 1.0)
        for j in range(na):
            a = 2 * math.pi * j / (na - 1)
            P[i, j] = H0 + R * rho * (e_ * math.cos(a) + f_ * math.sin(a)) + n_ * 0.46 * math.sqrt(max(0.0, 1 - rho * rho))
            tt[i, j] = (rho * 1.25 + 0.55 * nz[int(192 + 150 * rho * math.sin(a)), int(192 + 150 * rho * math.cos(a))] + 0.10 * math.sin(3 * a)) % 1.0
    c[...] = ramp(tt, pal)
    S.mesh(P, c, em=0.55, gl=1.0)
    m = S.paint(cv, amb=0.40, a=0.62, sep=0, ol=0.0, sp=40)
    cv.add('#9fe0ff', np.clip(m - blur(m, 0.030), 0, 1) * 0.55)
    # field lines over it
    for k in range(12):
        a = 2 * math.pi * k / 12
        S.bar([H0 + R * rho * (e_ * math.cos(a) + f_ * math.sin(a)) + n_ * (0.46 * math.sqrt(max(0.0, 1 - rho * rho)) + 0.01) for rho in np.sin(np.linspace(0.10, math.pi / 2, 26))], 0.0125, '#8fe6ff', em=1.0)
    for rho in (0.42, 0.78):
        S.bar([H0 + R * rho * (e_ * math.cos(a) + f_ * math.sin(a)) + n_ * (0.46 * math.sqrt(1 - rho * rho) + 0.01) for a in np.linspace(0, 2 * math.pi, 90)], 0.0110, '#6fd2ff', em=1.0)
    m = S.paint(cv, sep=0, ol=0.0)
    cv.glow(m, '#2f9cff', 0.012, 0.75)
    S.bar([H0 + R * (e_ * math.cos(a) + f_ * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 140)], 0.034, '#f6fbff', gl=1.0)
    for a in np.radians(np.arange(0, 360, 60) + 15):
        S.ball(H0 + R * (e_ * math.cos(a) + f_ * math.sin(a)), 0.062, '#ffc83a', gl=0.9)
    m = S.paint(cv, amb=0.42, sep=0.3, ol=0.6)
    cv.glow(m, '#5fb8ff', 0.022, 0.55)
    x, y = S.xy(H0 + n_ * 0.42 - 0.30 * e_ + 0.25 * f_)
    glint(cv, 0.560, 0.255, 0.050)
    return fin(cv, 'steel')


@reg
def fb4_cislunar_orbital_drydock():
    """a ship half skin, half ribs in its open cage; two arms bring the next plates under the floodlights"""
    cv = Canvas(7318)
    K.space(cv, '#0a1232', neb='#25407f', nstars=70)
    horizon_earth(cv, 0.835, 1.35, 0.6)
    S = S3(0.515, 0.480, 0.352, yaw=-27, pitch=15, roll=4, dist=5.0)
    st = '#a9bdd6'
    a, b, d = 1.04, 0.68, 0.58
    for y in (-b, b):                                # the cage: four long lattice beams, three frames
        for z in (-d, d):
            for k in (-0.045, 0.045):
                S.bar([(-a, y + k, z), (a, y + k, z)], 0.020, st, gl=0.7)
            x = np.linspace(-a, a, 17)
            S.bar([(x[i], y + (0.045 if i % 2 else -0.045), z) for i in range(17)], 0.012, '#7f96b4')
    for x in (-a, a):
        S.bar([(x, -b, -d), (x, b, -d), (x, b, d), (x, -b, d), (x, -b, -d)], 0.036, st, gl=0.7)
    prof = [(-1.00, 0.24), (-0.95, 0.30), (-0.60, 0.375), (-0.10, 0.395), (0.35, 0.375), (0.66, 0.290), (0.88, 0.165), (0.99, 0.060), (1.02, 0.0)]
    rad_ = lambda x: float(np.interp(x, [p[0] for p in prof], [p[1] for p in prof]))
    x0, x1 = 0.02, 1.02

    def skin(t, q):
        x = x0 + (x1 - x0) * t
        q = q % 360
        if 0.60 < x < 0.68:
            return '#2f7cf0'
        if abs((x * 5.0) % 1.0) < 0.07 or abs((q / 30.0) % 1.0) < 0.05:
            return '#c3ccd6'
        return '#ffffff'
    S.lathe((x0, 0, 0), (x1, 0, 0), [(t, rad_(x0 + (x1 - x0) * t)) for t in np.linspace(0, 1, 70)], skin, gl=0.8, n=110)
    for x in (0.12, 0.28, 0.44):                     # windows
        S.ball((x, -0.10, rad_(x) * 0.965), 0.040, '#ffd86a', em=0.9)
    for x in np.linspace(-0.98, -0.06, 7):           # ribs
        S.hoop((x, 0, 0), rad_(x), 0.024, '#ffb43a', axis=(1, 0, 0), gl=0.8, n=70)
    for k in range(8):
        q = math.radians(45 * k + 12)
        S.bar([(x, rad_(x) * math.cos(q), rad_(x) * math.sin(q)) for x in np.linspace(-0.98, 0.04, 12)], 0.018, '#ffb43a', gl=0.8)
    S.lathe((-0.92, 0, 0), (0.0, 0, 0), [(0, 0.0), (0.0, 0.13), (0.08, 0.17), (0.92, 0.17), (1, 0.13)], '#d8452c', gl=0.9)
    S.lathe((-0.92, 0, 0), (-1.16, 0, 0), [(0, 0.07), (0.3, 0.10), (1, 0.21)], '#6c7684', gl=0.8)
    # arms with plates
    for p0, p1, p2, p3 in (((-0.86, -b, d), (-0.80, -1.02, 0.56), (-0.42, -0.86, 0.62), (-0.30, -0.44, 0.44)), ((0.52, b, d), (0.36, 0.98, 0.70), (-0.22, 0.86, 0.80), (-0.52, 0.30, 0.56))):
        S.bar([p0, p1], 0.058, '#ff7a1f', gl=0.8)
        S.bar([p1, p2], 0.050, '#ff7a1f', gl=0.8)
        S.bar([p2, p3], 0.036, '#ffb060', gl=0.8)
        for p, r in ((p0, 0.075), (p1, 0.075), (p2, 0.058)):
            S.ball(p, r, '#ffe9c8', gl=0.8)
        u = _unit((0.0, p3[1], p3[2]))
        S.box(np.array(p3) - u * 0.02, (0.36, 0.30, 0.040), '#ffffff', gl=0.9, rot_=np.stack([np.array([1.0, 0, 0]), np.cross(u, (1.0, 0, 0)), u], 1))
    lamps = [S.xy((-a, -b - 0.06, d)), S.xy((a, -b - 0.06, d))]
    aim = [S.xy((-0.35, 0.10, 0.2)), S.xy((0.35, 0.10, 0.2))]
    for x in (-a, a):
        S.box((x, -b - 0.07, d), (0.17, 0.11, 0.12), '#fff6d0', em=0.9)
    S.paint(cv, amb=0.27, sep=0.65, ol=0.65, pts=[((-a, -b, d + 0.3), '#fff0c0', 0.5, 1.3)])
    for (x, y), (u, v) in zip(lamps, aim):
        L = math.hypot(u - x, v - y)
        nx, ny = -(v - y) / L, (u - x) / L
        w = 0.115
        cv.add('#fff2c0', blur(poly([(x, y), (u + nx * w, v + ny * w), (u - nx * w, v - ny * w)]), 0.008) * f32(np.clip(1 - np.hypot(XN - x, YN - y) / (L * 1.05), 0, 1)) * 0.55)
        cv.glow(ell(x, y, 0.018), '#fff2b8', 0.030, 1.1)
    x, y = S.xy((0.02, -0.18, 0.34))
    for q in range(9):                               # sparks where the skin ends
        t = 0.7 * q
        cv.over('#ffe27a', line([(x, y), (x + math.cos(t) * 0.045 * (0.6 + 0.4 * (q % 2)), y + math.sin(t) * 0.045)], 0.006))
    glint(cv, x, y, 0.045)
    return fin(cv, 'steel')


def coin_pile(S, c, stacks, r=0.105, h=0.036):
    """stacks of gold coins: [(dx, dz, count), ...] on the plane y = c[1]"""
    for i, (dx, dz, n) in enumerate(stacks):
        for k in range(n):
            y = c[1] - h * (k + 0.5)
            o = 0.012 * math.sin(k * 2.3 + i)
            S.lathe((c[0] + dx + o, y + h * 0.46, c[2] + dz), (c[0] + dx + o, y - h * 0.46, c[2] + dz), crisp([(0, 0), (0, r), (1, r), (1, 0)]), '#ffb81f' if k % 2 else '#ffe06a', em=0.30, gl=1.0, n=26)


@reg
def fb4_cislunar_clearing_house():
    """on these scales a ball of water weighs more than a heap of gold; Earth and Moon look on"""
    cv = Canvas(7319)
    cv.fill(vgrad('#24407c', '#101d42', 0.0, 0.9))
    for x in (0.10, 0.26, 0.74, 0.90):               # panelled wall
        cv.mul(rect(x - 0.004, -0.1, x + 0.004, 0.82), 0.35)
        cv.add('#6f94d8', rect(x + 0.004, -0.1, x + 0.008, 0.82) * 0.25)
    # the round window
    wx, wy, wr = 0.5, 0.400, 0.300
    win = ell(wx, wy, wr)
    keep = cv.img.copy()
    K.space(cv, '#070c26', neb='#1f3f96', nstars=70)
    K.planet(cv, 0.390, 0.405, 0.098, 'earth')
    K.planet(cv, 0.605, 0.480, 0.052, 'moon')
    cv.img = f32(keep * (1 - win[..., None]) + cv.img * win[..., None])
    cv.shape(ring(wx, wy, wr + 0.014, wr + 0.014, 0.036), '#d9a43c', bevel=0.012, gloss=0.8, shadow=0.35)
    for k in range(12):
        a = math.radians(30 * k + 15)
        cv.shape(ell(wx + (wr + 0.014) * math.cos(a), wy + (wr + 0.014) * math.sin(a), 0.0085), '#fff0b8', bevel=0.004, shadow=0, outline=0.4, ow=0.004)
    cv.shape(poly([(-0.1, 0.845), (1.1, 0.845), (1.1, 1.1), (-0.1, 1.1)]), vgrad('#7a4a26', '#3a2012', 0.84, 1.0), bevel=0.014, gloss=0.4, shadow=0.35)
    S = S3(0.5, 0.5, 0.42, pitch=15, dist=6.5)
    br = '#f0b63e'
    S.lathe((0, 0.90, 0), (0, 0.74, 0), crisp([(0, 0), (0, 0.38), (0.4, 0.38), (0.45, 0.28), (0.8, 0.22), (1, 0.08)]), br, gl=0.9)
    S.lathe((0, 0.78, 0), (0, -0.72, 0), crisp([(0, 0.075), (0.10, 0.050), (0.50, 0.045), (0.52, 0.080), (0.56, 0.080), (0.58, 0.045), (0.93, 0.040), (0.95, 0.075), (1, 0.0)]), br, gl=0.9)
    tilt = math.radians(13)
    L = 0.655
    y0 = -0.66
    ends = [(-L * math.cos(tilt), y0 + L * math.sin(tilt), 0.03), (L * math.cos(tilt), y0 - L * math.sin(tilt), 0.03)]
    pts = [(ends[0][0], ends[0][1], 0.03), (-0.30, y0 + 0.02, 0.03), (0, y0 - 0.02, 0.03), (0.30, y0 - 0.12, 0.03), (ends[1][0], ends[1][1], 0.03)]
    S.bar(spline(pts, 8), [0.030, 0.045, 0.060, 0.045, 0.030], br, gl=1.0)
    S.ball((0, y0, 0.05), 0.090, '#fff0b8', gl=0.9)
    S.ball((0, y0 - 0.13, 0.03), 0.055, br, gl=0.9)
    pans = []
    for e in ends:
        S.ball(e, 0.050, '#fff0b8', gl=0.9)
        c = (e[0], e[1] + 0.860, 0.0)
        pans.append(c)
        S.lathe((c[0], c[1] + 0.115, 0), (c[0], c[1], 0), [(0, 0.0), (0.05, 0.10), (0.30, 0.22), (0.65, 0.305), (1.0, 0.345)], br, gl=0.9)
        S.lathe((c[0], c[1] + 0.045, 0), (c[0], c[1] + 0.044, 0), [(0, 0.30), (1, 0.0)], '#b87c20', gl=0.5)
        S.hoop((c[0], c[1], 0), 0.345, 0.024, '#ffe08a', axis=(0, 1, 0), gl=0.9)
        for a in (0, 180, 270):
            a = math.radians(a)
            S.bar([e, (c[0] + 0.345 * math.cos(a), c[1], 0.345 * math.sin(a))], 0.0145, '#ffe9b0', gl=0.6)
    c = pans[1]
    st = [(-0.155, -0.10, 5), (0.015, -0.13, 7), (0.175, -0.08, 4), (-0.075, 0.06, 6), (0.100, 0.075, 5), (-0.190, 0.085, 2), (0.215, 0.080, 2)]
    coin_pile(S, (c[0], c[1] + 0.045, 0.0), st, r=0.098, h=0.040)
    S.lathe((c[0] + 0.02, c[1] - 0.10, 0.235), (c[0] + 0.02, c[1] - 0.085, 0.275), crisp([(0, 0), (0, 0.098), (1, 0.098), (1, 0)]), '#ffe06a', gl=1.0, n=30)
    bx, by = S.xy((pans[0][0], pans[0][1] - 0.150, 0.05))
    S.paint(cv, amb=0.30, sep=0.6, ol=0.65, sh=0.35, spec=0.9)
    # the ball of water
    R = 0.118
    m = lumpy(bx, by, R, 5, 0.035)
    dx, dy = (XN - bx) / R, (YN - by) / R
    r2 = np.sqrt(dx * dx + dy * dy)
    c = ramp(np.clip(0.5 + 0.55 * (0.55 * dx + 0.85 * dy) * 0.9 + 0.12 * r2, 0, 1), [(0.0, '#0f5fd0'), (0.45, '#2f9cf4'), (0.75, '#7fdcff'), (1.0, '#e8fdff')])
    cv.mul(blur(ell(bx, by + R * 0.98, R * 0.8, 0.014), 0.008), 0.4)
    cv.shape(m, c, bevel=0.012, gloss=0.8, shadow=0.15, outline=0.55, grad=0)
    cv.over('#ffffff', rot(ell(bx - 0.042, by - 0.052, 0.034, 0.018), 38, bx - 0.042, by - 0.052) * 0.95)
    cv.over('#dffaff', arc(bx, by, R * 0.84, R * 0.84, 20, 88, 0.011) * 0.9)
    return fin(cv, 'steel')


@reg
def fb4_cislunar_truss_yards():
    """a coil of bright ribbon goes in on the left, a finished truss comes out on the right"""
    cv = Canvas(7320)
    K.space(cv, '#0a0f22', neb='#26365e', nstars=80)
    K.planet(cv, 0.790, 0.215, 0.115, 'moon')
    K.planet(cv, 0.180, 0.850, 0.185, 'earth')
    S = S3(0.465, 0.485, 0.335, yaw=-33, pitch=21, roll=-20, dist=3.6)
    al = '#eef4fa'
    cx_, cy_, w = -0.98, 0.06, 0.29
    R = 0.55
    S.lathe((cx_, cy_, -w), (cx_, cy_, w), [(0, R), (1, R)], '#cfdae6', gl=1.0, n=110)
    n = 13
    for k in range(n):                               # the turns of the coil
        r0, r1 = 0.15 + (R - 0.15) * k / n, 0.15 + (R - 0.15) * (k + 1) / n
        S.lathe((cx_, cy_, w), (cx_, cy_, w + 0.002), crisp([(0, r0), (1, r1)]), '#f6fafd' if k % 2 else '#8597ac', gl=0.9, n=90)
    S.lathe((cx_, cy_, w - 0.10), (cx_, cy_, w + 0.10), crisp([(0, 0.15), (1, 0.15), (1, 0.05), (0, 0.05)]), '#ff8a24', gl=0.9, n=50)
    for sg in (-1, 1):                               # its stand
        S.bar([(cx_, cy_, sg * (w + 0.09)), (cx_ + 0.30, 0.62, sg * (w + 0.09)), (-0.27, 0.62, sg * (w + 0.12))], 0.046, '#7d90aa', gl=0.6)
    S.bar([(cx_, cy_, -w - 0.09), (cx_, cy_, w + 0.09)], 0.050, '#ff8a24', gl=0.8)
    # the ribbon into the rollers
    pth = spline([(cx_ + 0.05, cy_ - R, 0), (cx_ + 0.34, cy_ - R + 0.045, 0), (-0.42, -0.24, 0), (-0.16, -0.06, 0), (0.06, -0.03, 0)], 10)
    P = np.array([[(x, y, z) for z in np.linspace(-w, w, 7)] for x, y, _ in pth])
    S.mesh(P, al, gl=1.0)
    for x, y in ((-0.13, -0.205), (-0.13, 0.095), (0.12, -0.190), (0.12, 0.120)):                                      # rollers
        S.lathe((x, y, -w - 0.03), (x, y, w + 0.03), crisp([(0, 0), (0, 0.115), (1, 0.115), (1, 0.05), (1, 0)]), '#ff8a24', gl=0.9, n=60)
        S.lathe((x, y, w + 0.03), (x, y, w + 0.10), crisp([(0, 0.045), (1, 0.045), (1, 0)]), '#dfe6ec', gl=0.9, n=30)
    for z in (-w - 0.12, w + 0.12):                  # side frames of the mill
        for x in (-0.27, 0.27):
            S.bar([(x, -0.40, z), (x, 0.40 if x > 0 else 0.62, z)], 0.046, '#7d90aa', gl=0.7)
        for y in (-0.40, 0.33):
            S.bar([(-0.30, y, z), (0.30, y, z)], 0.046, '#7d90aa', gl=0.7)
    # the truss
    x0, x1, nb = 0.24, 1.38, 5
    A, B, D = (-0.30, 0.0), (0.185, -0.26), (0.185, 0.26)
    xs = np.linspace(x0, x1, nb + 1)
    for y, z in (A, B, D):
        S.bar([(x0, y, z), (x1, y, z)], 0.040, al, gl=1.0)
    for i, x in enumerate(xs):
        if i:
            S.bar([(x, *A), (x, *B), (x, *D), (x, *A)], 0.026, al, gl=1.0)
        if i < nb:
            q, r_ = xs[i], xs[i + 1]
            for u, v in ((A, D), (B, A), (D, B)):
                if i % 2:
                    u, v = v, u
                S.bar([(q, *u), (r_, *v)], 0.022, '#c3d2e2', gl=1.0)
    S.paint(cv, amb=0.27, sep=0.65, ol=0.65, spec=1.1, sp=18)
    x, y = S.xy((cx_ - 0.18, cy_ - R * 0.94, 0.12))
    glint(cv, x, y, 0.050)
    x, y = S.xy((x1 - 0.30, A[0], 0.0))
    glint(cv, x, y, 0.045)
    return fin(cv, 'steel')


@reg
def fb4_cislunar_freight_gate():
    """a crate goes to crumbs on one pad and comes together on the other; one endless thread of light holds both"""
    cv = Canvas(7321)
    cv.fill(rgrad(0.5, 0.44, 0.85, '#6a35b4', '#120828', 0.8))
    rng = cv.rng
    cv.over(vgrad('#2f1a5c', '#0c0520', 0.80, 1.0), band(0.815, 1.1))
    for x in np.linspace(-0.5, 1.5, 13):
        cv.add('#8a5ae0', line([(0.5 + (x - 0.5) * 0.55, 0.815), (0.5 + (x - 0.5) * 1.6, 1.02)], 0.005) * 0.35)
    xs = (0.272, 0.728)
    for x, c in zip(xs, ('#ff9a3a', '#4fe0ff')):     # the pads
        cv.shape(ell(x, 0.845, 0.190, 0.060), '#7d8dab', bevel=0.012, gloss=0.6, shadow=0.45)
        cv.shape(ell(x, 0.833, 0.168, 0.048), '#2a2348', bevel=0.006, gloss=0.4, shadow=0)
        cv.over(c, ring(x, 0.833, 0.136, 0.037, 0.013))
        cv.glow(ring(x, 0.833, 0.136, 0.037, 0.013), c, 0.018, 0.9)
        beam = poly([(x - 0.140, 0.833), (x + 0.140, 0.833), (x + 0.165, 0.15), (x - 0.165, 0.15)])
        cv.add(c, blur(beam, 0.012) * f32(np.clip((YN - 0.18) / 0.62, 0, 1)) * 0.45)
    # the thread, a lying eight round both crates
    a, b = 0.408, 0.860
    lem = [(0.5 + a * math.cos(t) / (1 + math.sin(t) ** 2), 0.462 + b * math.sin(t) * math.cos(t) / (1 + math.sin(t) ** 2)) for t in np.linspace(0, 2 * math.pi, 241)]
    for q in ([lem[i] for i in range(0, 61)], [lem[i] for i in range(120, 181)]):
        cv.glow(line(q, 0.018), '#c86aff', 0.028, 1.1)
        cv.over('#e6b0ff', line(q, 0.021))
        cv.over('#ffffff', line(q, 0.008))
    cell = 0.030                                     # the crumbs: a grid of little blocks
    gx, gy = np.floor(XN / cell).astype(int), np.floor(YN / cell).astype(int)
    tab = rng.random((64, 64))
    nz = tab[np.clip(gy + 8, 0, 63), np.clip(gx + 8, 0, 63)]
    for k, x in enumerate(xs):
        S = S3(x, 0.575, 0.345, yaw=-28 if k == 0 else 28, pitch=24, dist=5.0)
        S.box((0, 0, 0), (0.72, 0.72, 0.72), '#f08a24', em=0.42, gl=0.3, faces={'y-': '#ffb24a', 'x-': '#c86c1a', 'x+': '#c86c1a'})
        e = 0.36
        for u in (-e, e):
            for v in (-e, e):
                for A, B in (((-e, u, v), (e, u, v)), ((u, -e, v), (u, e, v)), ((u, v, -e), (u, v, e))):
                    S.bar([A, B], 0.056, '#ffe0a4', gl=0.5)
        S.bar([(-e, e, e + 0.01), (e, -e, e + 0.01)], 0.042, '#ffd08a')
        S.bar([(-e - 0.01, e, -e), (-e - 0.01, -e, e)], 0.042, '#ffd08a')
        S.bar([(e + 0.01, e, e), (e + 0.01, -e, -e)], 0.042, '#ffd08a')
        lev = 0.500
        f = ((gy + 0.5) * cell - lev) / 0.115 + (nz - 0.5) * 1.5
        kp = f32((f > 0) * 1.0)
        m = S.paint(cv, amb=0.34, sep=0.55, ol=0.6, keep=kp, sh=0.1)
        cv.add('#fff0c8', f32(np.clip(1 - f / 0.45, 0, 1) * (f > 0)) * m * 0.55)
        for _ in range(64):                          # and what is on its way
            t = rng.random() ** 0.8
            w = 0.128 * (1 - 0.35 * t)
            px, py = x + rng.uniform(-w, w), lev + 0.02 - 0.270 * t
            q = 0.0125 * (1 - 0.50 * t) * rng.uniform(0.75, 1.15)
            c = ('#ffb24a', '#ff8a1f', '#ffe9b8')[int(rng.integers(3))]
            r_ = rng.uniform(-25, 25) * t
            cv.over(darken(c, 0.45), rot(rect(px - q + 0.004, py - q + 0.004, px + q + 0.004, py + q + 0.004), r_, px, py) * 0.8)
            cv.over(c, rot(rect(px - q, py - q, px + q, py + q), r_, px, py))
    for q in ([lem[i] for i in range(60, 121)], [lem[i] for i in range(180, 241)]):
        cv.glow(line(q, 0.018), '#c86aff', 0.028, 1.1)
        cv.over('#f0c8ff', line(q, 0.023))
        cv.over('#ffffff', line(q, 0.010))
    glint(cv, 0.5, 0.462, 0.075)
    return fin(cv, 'steel')


@reg
def fb7_cislunar_melt_foundry():
    """a ball of melt, perfectly round, hangs in a cage of copper coils and touches nothing"""
    cv = Canvas(7322)
    K.interior(cv, '#0c0a10', '#5a2410', 0.5, 0.5)
    S = S3(0.500, 0.500, 0.400, yaw=-10, pitch=17, roll=0, dist=5.0)
    cu = '#e8803a'
    RR = 1.00
    for sg in (-1, 1):                               # two coils that widen towards the middle
        pts = []
        for i in range(331):
            t = i / 330.0
            q = 2 * math.pi * 3.35 * t
            y = -0.98 + 0.60 * t
            r = 0.36 + 0.60 * math.sin(math.pi / 2 * t) ** 0.9
            pts.append((r * math.cos(q + 0.8), sg * y, r * math.sin(q + 0.8)))
        S.bar(pts, 0.072, cu, gl=1.0)
        a = pts[-1]                                  # the feeds
        S.bar([a, (a[0] * 1.10, a[1] * 1.0, a[2] * 1.10), (a[0] * 1.32, a[1] * 1.55, a[2] * 1.25)], 0.060, cu, gl=1.0)
    for k in range(3):                               # three struts of white ceramic keep the coils apart
        q = math.radians(120 * k + 26)
        x, z = 1.05 * math.cos(q), 1.05 * math.sin(q)
        S.bar([(x, -0.50, z), (x, 0.50, z)], 0.040, '#f0ece4', gl=0.6)
        for y in (-0.42, 0.42):
            S.lathe((x, y - 0.07, z), (x, y + 0.07, z), crisp([(0, 0.0), (0, 0.080), (1, 0.080), (1, 0)]), '#c9d2dc', gl=0.8, n=26)
    bx, by = S.xy((0, 0, 0))
    S.paint(cv, amb=0.17, dif=0.62, sep=0.7, ol=0.6, pts=[((0, 0, 0), '#ff9a2a', 1.7, 1.15)])
    # the melt
    R = 0.158
    cv.glow(ell(bx, by, R), '#ff7a14', 0.090, 1.25)
    cv.glow(ell(bx, by, R), '#ffb03a', 0.030, 0.9)
    dx, dy = (XN - bx) / R, (YN - by) / R
    rr = np.sqrt(dx * dx + dy * dy)
    dz = np.sqrt(np.clip(1 - rr * rr, 0, 1))
    n1 = noise(cv.rng, 7, 3)
    t = np.clip(dz * 0.95 + (n1 - 0.5) * 0.55, 0, 1)
    c = ramp(t, [(0.0, '#f0440a'), (0.30, '#ff7a12'), (0.60, '#ffb52a'), (0.85, '#ffe67a'), (1.0, '#fffbe0')])
    cv.shape(ell(bx, by, R), c, bevel=0, shadow=0, outline=0.0, grad=0)
    cv.over('#ffffff', rot(ell(bx - 0.062, by - 0.066, 0.036, 0.021), 40, bx - 0.062, by - 0.066) * 0.85)
    for q in (0.215, 0.245):                         # the field that carries it
        cv.over('#ffd89a', arc(bx, by, q, q * 0.30, 200, 340, 0.006) * 0.0)
    return fin(cv, 'steel')


@reg
def fb7_cislunar_hull_yards():
    """two white shells the size of a street come together, a violet beam draws the seam"""
    cv = Canvas(7323)
    K.space(cv, '#150d30', neb='#5a35a8', nstars=60)
    S = S3(0.468, 0.560, 0.352, yaw=-24, pitch=20, roll=8, dist=4.4)
    L, R = 1.10, 0.780

    def prof(sg):                                    # a long dome, its mouth at x = 0
        out = []
        for t in np.linspace(0, 1, 60):
            x = t
            r = R * (1.0 if t < 0.42 else math.sqrt(max(0.0, 1 - ((t - 0.42) / 0.58) ** 2)))
            out.append((x, r))
        return out

    def skin(t, q):
        q = q % 360
        if 0.075 < t < 0.115:
            return '#8a5ae8'
        if abs((t * 6.0) % 1.0) < 0.075 or abs((q / 30.0) % 1.0) < 0.045:
            return '#8894b0'
        return ('#f4f6fb', '#dde3ef')[(int(t * 6.0) + int(q / 30.0)) % 2]
    g = 0.055
    for sg in (-1, 1):
        S.lathe((sg * g, 0, 0), (sg * (g + L), 0, 0), prof(sg), skin, gl=0.9, n=140, up=(0, 1, 0))
        S.hoop((sg * (g + 0.008), 0, 0), R - 0.010, 0.030, '#d8deea', axis=(1, 0, 0), gl=0.9, n=140)
        for k in range(5):                           # ports
            q = math.radians(8 + 24 * (k - 1))
            S.ball((sg * 0.34, -R * 0.985 * math.sin(q), R * 0.985 * math.cos(q)), 0.050, '#2a2f6a', gl=1.0)
    S.lathe((-0.07, 0, 0), (0.07, 0, 0), [(0, R - 0.075), (1, R - 0.075)], '#6a2ad0', em=0.8, n=120)
    q1 = 38.0                                        # where the beam is now
    S.hoop((0, 0, 0), R - 0.004, 0.062, '#e2a8ff', axis=(1, 0, 0), a0=-95, a1=q1, em=0.85, gl=0.6, n=90)
    hit = np.array([0.0, -(R + 0.02) * math.sin(math.radians(q1)), (R + 0.02) * math.cos(math.radians(q1))])
    S.paint(cv, amb=0.28, dif=0.80, spec=0.7, sep=0.6, ol=0.65, pts=[(tuple(hit * 1.18), '#b04aff', 1.5, 0.70)])
    seam = [S.xy((0, -(R + 0.03) * math.sin(math.radians(q)), (R + 0.03) * math.cos(math.radians(q)))) for q in np.linspace(-60, q1, 40)]
    cv.glow(line(seam, 0.014), '#a23cff', 0.036, 1.4)
    cv.over('#ffffff', line(seam[14:], 0.010) * 0.95)
    # the gun and its beam
    hx, hy = S.xy(hit)
    gx, gy = 0.785, 0.165
    a = math.atan2(hy - gy, hx - gx)
    mx, my = gx + math.cos(a) * 0.105, gy + math.sin(a) * 0.105
    beam = line([(mx, my), (hx, hy)], 0.017)
    cv.glow(beam, '#a03cff', 0.030, 1.3)
    cv.over('#c86aff', line([(mx, my), (hx, hy)], 0.022))
    cv.over('#ffffff', line([(mx, my), (hx, hy)], 0.009))
    G = S3(gx, gy, 0.150, yaw=0, pitch=0, roll=-math.degrees(a))
    G.lathe((-0.62, 0, 0), (0.70, 0, 0), crisp([(0, 0), (0, 0.33), (0.42, 0.33), (0.46, 0.22), (0.70, 0.20), (0.72, 0.26), (0.80, 0.26), (0.82, 0.13), (1, 0.09), (1, 0)]), lambda t, q: '#ffb02a' if 0.10 < t < 0.20 else '#e8edf4' if t < 0.45 else '#7a86a0', gl=0.9)
    G.bar([(-0.55, 0, 0), (-1.8, 0.10, 0)], 0.15, '#7a86a0', gl=0.8)
    G.paint(cv, amb=0.32, sep=0.6, ol=0.7, sh=0.3)
    cv.glow(ell(hx, hy, 0.030), '#d07aff', 0.050, 1.4)
    rng = cv.rng
    for _ in range(16):
        t = rng.uniform(0, 6.28)
        L_ = rng.uniform(0.05, 0.11)
        cv.over('#ffe0a0' if rng.random() < 0.4 else '#e8b8ff', line([(hx + math.cos(t) * 0.028, hy + math.sin(t) * 0.028), (hx + math.cos(t) * L_, hy + math.sin(t) * L_)], 0.0065))
    glint(cv, hx, hy, 0.075)
    tug(cv, 0.880, 0.735, 0.088, 171, '#ffb52e')     # and a tug that pushes
    return fin(cv, 'steel')


@reg
def fb7_cislunar_alloy_megaworks():
    """out of the melt a ribbon of tempered steel winds away, kilometre after kilometre, as far as the Moon"""
    cv = Canvas(7324)
    K.space(cv, '#080a1c', neb='#2b2f6a', nstars=90, neb2='#5a2a3c')
    K.planet(cv, 0.225, 0.190, 0.100, 'moon', light=(-0.6, -0.5))
    # the crucible
    px, py = 0.755, 0.800
    M = S3(px, py, 0.200, pitch=34, dist=6.0)
    M.lathe((0, 0.62, 0), (0, 0.0, 0), [(0, 0.0), (0.02, 0.45), (0.35, 0.74), (0.8, 0.90), (1.0, 0.94)], '#56627a', gl=0.7)
    M.hoop((0, 0.0, 0), 0.92, 0.100, '#a3b0c8', axis=(0, 1, 0), gl=0.8)
    for y in (0.17, 0.34):
        M.hoop((0, y, 0), 0.96 - 0.62 * y * y * 2, 0.060, '#ff7a24', axis=(0, 1, 0), gl=0.8)
    M.paint(cv, amb=0.30, sep=0.6, ol=0.7, pts=[((0, -0.25, 0), '#ff9a2a', 0.9, 0.9)])
    cx, cy = M.xy((0, 0.02, 0))
    pool = ell(cx, cy, 0.166, 0.166 * math.sin(math.radians(34)))
    cv.over(rgrad(cx, cy, 0.17, '#fffbe0', '#ff8a14', 1.0), pool)
    cv.glow(pool, '#ff8a1a', 0.060, 1.15)
    # the ribbon: sweeps to and fro, each one farther away and smaller
    ex = [(0.770, 0.715), (0.180, 0.590), (0.850, 0.445), (0.290, 0.345), (0.640, 0.262), (0.300, 0.215)]
    wd = [0.150, 0.150, 0.118, 0.078, 0.046, 0.012]
    S = S3(0, 0, 1.0)
    C3, wi, uu = [], [], []
    m_ = 64
    for s in range(5):
        for j in range(m_ + (1 if s == 4 else 0)):
            t = j / float(m_)
            c = 0.5 - 0.5 * math.cos(math.pi * t)
            sag = math.sin(math.pi * t) * 0.050 * (1 - s / 6.0)              # the free sweeps hang through a little
            C3.append((ex[s][0] + (ex[s + 1][0] - ex[s][0]) * c, ex[s][1] + (ex[s + 1][1] - ex[s][1]) * t + sag, 0.30 - 0.34 * (s + t)))
            wi.append(wd[s] + (wd[s + 1] - wd[s]) * t)
            uu.append((s + t) / 5.0)
    C3, wi, uu = np.array(C3), np.array(wi), np.array(uu)
    n, k = len(C3), 9
    P = np.zeros((n, k, 3))
    lean = np.gradient(C3[:, 0])
    lean = lean / (np.abs(lean).max() + 1e-9)
    for j in range(k):
        v = j / (k - 1.0) - 0.5
        P[:, j] = C3 + np.stack([lean * v * -0.35 * wi, v * wi, 0.9 * v * wi], 1)
    pal = [(0.0, '#ffd23a'), (0.14, '#ff9a1f'), (0.28, '#e8305a'), (0.42, '#a42ad8'), (0.56, '#3f46f4'), (0.70, '#1f98f8'), (0.84, '#2fe0b8'), (1.0, '#ffd23a')]
    jj = np.linspace(0, 1, k)[None, :]
    t = (0.20 + uu[:, None] * 3.6 + 0.22 * jj + 0.03 * np.sin(uu[:, None] * 60)) % 1.0
    c = ramp(t, pal)
    hot = np.clip(1 - uu / 0.19, 0, 1)[:, None, None] ** 0.7
    c = c * (1 - hot) + (C('#ffd84a') * hot + C('#ff4a08') * (1 - hot)) * hot
    S.mesh(P, f32(c), em=0.32, gl=0.30)
    for j in (0, k - 1):
        S.bar(P[:, j], [0.0075, 0.0072, 0.0060, 0.0042, 0.0028, 0.0012], '#ffffff', em=0.45, gl=0.8)
    m = S.paint(cv, amb=0.32, dif=0.52, sep=0.75, ol=0.65, sp=24)
    cv.glow(m, '#8fa6ff', 0.018, 0.25)
    foot = f32(np.clip((YN - 0.745) / 0.05, 0, 1)) * ell(px, 0.785, 0.10, 0.060)
    cv.add('#ffd86a', blur(foot, 0.012) * 0.8)       # where it leaves the melt
    cv.glow(ell(px, 0.785, 0.07, 0.020), '#ffb03a', 0.045, 0.9)
    rng = cv.rng
    for _ in range(16):                              # sparks
        a, q = rng.uniform(-2.7, -0.4), rng.uniform(0.05, 0.15)
        x, y = px + 0.05 + math.cos(a) * q, 0.770 + math.sin(a) * q * 0.9
        cv.over('#ffe08a', ell(x, y, 0.0055))
    return fin(cv, 'steel')
