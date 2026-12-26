# -*- coding: utf-8 -*-
"""k_reef - small things of the sea (map resources): branches, shells, fish and poles as light meshes whose light is baked into
their vertex colours, their shadows and mirror images on painted water, and the water itself.

    L = plain(n, size, seed)            a sculpt.Land that lies flat at Z, just above the game's sea (z = 0)
    B = Bodies()
    B.tube(P, R, colours)               a branch or pole; B.grid(P, colours, uv) any bent sheet of points (rows, columns, 3)
    B.light()                           sun with the bodies' shadows on each other, sky light with their hollows
    B.shadow(L), B.contact(L), B.mirror(L)       what the water shows of them
    part = B.part('coral', NAME + '_b.dds')
Vertex colour = colour x light x FULL (vertex colours end at 1, sunny sides need room), times the texture, which should be pale.
The camera never turns: tubes are half pipes, open at the back; the parts are two-sided, so that the pedia may turn them."""
import math

import numpy as np
from scipy import ndimage as ndi

import extras as ex
import k_water as kw
import meshkit as mk
import nifkit
import sculpt as sc
from sculpt import C, SUN, cells, lerp, sstep, tint      # noqa: F401

Z = 1.4                                   # height of the painted water above the game's
UP, VIEW, FULL = np.array([0.0, 0.0, 1.0]), ex.VIEW, 0.80


def unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)


def plain(n, size, seed):
    L = sc.Land(n, size, seed)
    L.H = np.full(L.X.shape, Z)
    return L


def light(N, A=1.0, S=1.0, ambient=0.52, sky=(0.92, 0.99, 1.10), sun=(1.05, 1.0, 0.90), sea=(0.34, 0.66, 0.68), wrap=0.0):
    """Colour factor of faces with the normals N, FULL on open flat ground; A, S = sky and sun that reach them."""
    A, S = np.broadcast_to(A, N.shape[:-1]), np.broadcast_to(S, N.shape[:-1])
    nl = np.clip((N @ SUN + wrap) / (1 + wrap), 0, None)
    q = (ambient * A * (0.62 + 0.38 * N[..., 2]))[..., None] * np.asarray(sky)
    q = q + (sc.DIF * nl * S * (0.5 + 0.5 * A))[..., None] * np.asarray(sun)
    q = q + (0.30 * np.clip(0.25 - N[..., 2], 0, 1) * (0.4 + 0.6 * A))[..., None] * np.asarray(sea)
    flat = ambient * np.asarray(sky) + sc.DIF * SUN[2] * np.asarray(sun)
    return q / flat.mean() * FULL


class Bodies(object):
    def __init__(self):
        self.V, self.F, self.UV, self.N, self.C, self.Q, self.k = [], [], [], [], [], [], 0

    def add(self, V, F, UV, N, col, balls=None):
        """balls (m, 4) = x, y, z, radius of spheres that stand for the body when shadows are worked out."""
        V = np.asarray(V, float).reshape(-1, 3)
        self.V.append(V)
        self.F.append(np.asarray(F, int).reshape(-1, 3) + self.k)
        self.UV.append(np.asarray(UV, float).reshape(-1, 2))
        self.N.append(unit(np.asarray(N, float).reshape(-1, 3)))
        self.C.append(np.broadcast_to(np.asarray(col, float), V.shape if np.ndim(col) < 2 else np.shape(col)).reshape(-1, 3))
        if balls is not None and len(balls):
            self.Q.append(np.asarray(balls, float))
        self.k += len(V)

    def tube(self, P, R, col, across=3, cap=True, scale=1 / 40.0, u0=0.0, half=95.0, blunt=0.80, squash=1.0):
        """Half pipe along the points P with radii R, seen from the camera; col = one colour or one per point."""
        P, R = np.asarray(P, float), np.asarray(R, float)
        c = np.broadcast_to(np.asarray(col, float), (len(P), 3)).copy()
        T = unit(np.gradient(P, axis=0))
        top = P[-1] + T[-1] * R[-1] * 1.0
        if cap:
            P, R, c, T = np.r_[P, [P[-1] + T[-1] * R[-1] * 0.60]], np.r_[R, R[-1] * blunt], np.r_[c, c[-1:]], np.r_[T, T[-1:]]
        S = np.cross(T, VIEW)
        S = unit(np.where(np.linalg.norm(S, axis=1, keepdims=True) < 0.08, np.array([1.0, 0, 0]), S))
        W = unit(np.cross(S, T))
        phi = np.radians(np.linspace(-half, half, across))
        ring = np.sin(phi)[None, :, None] * S[:, None] + np.cos(phi)[None, :, None] * W[:, None]
        V, N = P[:, None] + R[:, None, None] * ring * np.array([1.0, 1.0, squash]), ring.copy()
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        uv = np.stack([u0 + np.sin(phi)[None] * R[:, None] * scale * 1.3, np.repeat(s[:, None], across, 1) * scale + 3.7 * u0], -1)
        if cap:
            N[-1] = unit(N[-1] * 0.62 + T[-1] * 0.78)
        K, f = len(P), []
        for i in range(K - 1):
            for j in range(across - 1):
                a, b = i * across + j, (i + 1) * across + j
                f += [(a, a + 1, b + 1), (a, b + 1, b)] if (i + j) % 2 else [(a, a + 1, b), (a + 1, b + 1, b)]
        V, N, uv, c = V.reshape(-1, 3), N.reshape(-1, 3), uv.reshape(-1, 2), np.repeat(c, across, 0)
        if cap:
            f += [((K - 1) * across + j, (K - 1) * across + j + 1, len(V)) for j in range(across - 1)]
            V, N, uv, c = np.r_[V, [top]], np.r_[N, [T[-1]]], np.r_[uv, [uv[-across:].mean(0)]], np.r_[c, c[-1:]]
        t = np.arange(0, s[-1] + 1e-6, max(0.8 * R.min(), 0.4))
        balls = np.stack([np.interp(t, s, P[:, k]) for k in range(3)] + [np.interp(t, s, R)], 1)
        self.add(V, f, uv, N, c, balls)

    def grid(self, P, col, uv, N=None, balls=0.0, flip=False, wrap=False):
        """A sheet of points P (rows, columns, 3). Its front is where rows go down and columns to the right."""
        P = np.asarray(P, float)
        h, w = P.shape[:2]
        if N is None:
            N = np.cross(np.gradient(P, axis=1), -np.gradient(P, axis=0))
            N = unit(N) * (-1.0 if flip else 1.0)
        f = []
        for i in range(h - 1):
            for j in range(w - 1):
                a, b = i * w + j, (i + 1) * w + j
                q = [(b, b + 1, a + 1), (b, a + 1, a)] if (i + j) % 2 else [(b, b + 1, a), (b + 1, a + 1, a)]
                f += [(x, z, y) for x, y, z in q] if flip else q
        f = np.array(f)
        V = P.reshape(-1, 3)
        area = np.linalg.norm(np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]]), axis=1)
        self.add(V, f[area > 1e-7], uv, N, np.asarray(col, float) if np.ndim(col) < 2 else np.asarray(col, float).reshape(-1, 3),
                 np.c_[V, np.full(len(V), balls)] if balls else None)

    # -- light
    def join(self):
        self.v, self.f, self.uv, self.n, self.c = np.concatenate(self.V), np.concatenate(self.F), np.concatenate(self.UV), np.concatenate(self.N), np.concatenate(self.C)
        self.q = np.concatenate(self.Q) if self.Q else np.zeros((0, 4))
        return self

    def light(self, reach=26.0, deep=1.0, lift=0.7, **kw_):
        """Fills .lit (n, 3), .ao and .sun; vertices under the painted water count as open."""
        self.join()
        o = self.v + self.n * lift
        A, S = np.ones(len(o)), np.ones(len(o))
        q = self.q[self.q[:, 2] > Z - 1.0]
        for k in range(0, len(o), 256):
            d = q[None, :, :3] - o[k:k + 256, None]
            r = q[None, :, 3]
            t = d @ SUN
            d2 = (d * d).sum(-1)
            h = np.sqrt(np.maximum(d2 - t * t, 0))
            S[k:k + 256] = 1 - (sstep(1.10, 0.70, h / r) * (t > 1.1 * r)).max(1, initial=0.0)
            u = np.sqrt(np.maximum(d2, 1e-6))
            c = np.clip((d * self.n[k:k + 256, None]).sum(-1) / u, 0, 1)
            A[k:k + 256] = np.exp(-deep * 0.16 * (c * np.minimum(r * r / np.maximum(d2, r * r), 1) * sstep(reach, 0.4 * reach, u)).sum(1))
        self.ao, self.sun = A, S
        self.lit = light(self.n, A, S, **kw_)
        return self

    # -- what the water shows
    def _fill(self, L, P, z, near, col=None, blur=0.5, q=2):
        """Triangles (world x, y) filled into a picture of L; near = drawing order (small first)."""
        import cv2
        m = L.n * q
        px = np.stack([(P[..., 0] + L.size / 2) / L.size * m, (L.size / 2 - P[..., 1]) / L.size * m], -1)
        out = np.zeros((m, m, 4), np.float32)
        for i in np.argsort(near):
            c = (1.0, 1.0, 1.0, 1.0) if col is None else tuple(float(v) for v in col[i]) + (1.0,)
            cv2.fillConvexPoly(out, np.round(px[i] * 16).astype(np.int32), c, cv2.LINE_8, 4)
        out = cv2.resize(out, (L.n, L.n), interpolation=cv2.INTER_AREA)
        return ndi.gaussian_filter(out, (blur / L.dx, blur / L.dx, 0)) if blur else out

    def shadow(self, L, blur=0.55):
        """0..1: where the bodies keep the sun off the water."""
        t = self.v[self.f]
        t = t[t[..., 2].max(1) > Z + 0.1]
        h = np.maximum(t[..., 2] - Z, 0)
        return self._fill(L, t[..., :2] - SUN[:2] * (h / SUN[2])[..., None], None, np.zeros(len(t)), None, blur)[..., 3]

    def contact(self, L, blur=2.4, high=7.0):
        t = self.v[self.f]
        t = t[t[..., 2].min(1) < Z + high]
        return np.clip(1.6 * self._fill(L, t[..., :2], None, np.zeros(len(t)), None, blur)[..., 3], 0, 1)

    def mirror(self, L, blur=0.9, high=60.0):
        """(colour, cover): the bodies upside down in the water, as the camera sees them."""
        t = self.v[self.f]
        ok = t[..., 2].max(1) > Z + 0.1
        h = np.maximum(t[..., 2] - Z, 0)
        c = np.clip((self.c * self.lit)[self.f].mean(1), 0, 1)
        P = t[..., :2] + VIEW[None, None, :2] * (h / VIEW[2])[..., None]
        near = (t[..., :2] @ VIEW[:2] - h * VIEW[2]).mean(1)                    # upside down: far ones are drawn first
        o = self._fill(L, P[ok], None, near[ok], c[ok], blur)
        return o[..., :3] / np.maximum(o[..., 3], 1e-3)[..., None], o[..., 3]

    # -- output
    def part(self, name, tex, kind='opaque', two=True, emissive=(0.0, 0.0, 0.0)):
        col = np.clip(self.c * self.lit, 0, 1)
        m = mk.Mesh(self.v, self.f, self.uv, np.tile(UP, (len(self.v), 1)), np.c_[col, np.ones(len(col))])
        return nifkit.Part(name, m, tex, kind=kind, double_sided=two, emissive=emissive)


# ================================================================================================ water
def net(L, period=5.0, seed=0, width=0.17):
    """Caustics: the bright net that ripples throw on the bottom. 0..1"""
    f1, f2, _ = cells(L.X + 1.6 * L.noise(7, 3, 801 + seed), 1.35 * L.Y + 1.6 * L.noise(7, 3, 802 + seed), 1.0 / period, 803 + seed, 1.0)
    g1, g2, _ = cells(L.X + 1.2 * L.noise(5, 3, 804 + seed), 1.35 * L.Y, 1.7 / period, 805 + seed, 1.0)
    return np.clip(sstep(width, 0.0, f2 - f1) + 0.45 * sstep(width, 0.0, g2 - g1), 0, 1) * sstep(-0.35, 0.15, L.noise(14, 3, 806 + seed))


def shallows(L, depth, bottom, near='#5cc7b6', far='#1c6a90', caustic=0.30, glint=0.055, see=0.75, seed=0):
    """Clear water over a painted bottom: depth 0 = nothing above it, 1 = the bottom is lost."""
    d = np.clip(depth, 0, 1)
    s = see * (1 - d) ** 1.5
    w = lerp(np.broadcast_to(C(near), L.X.shape + (3,)), far, sstep(0.05, 1.0, d))
    c = lerp(w, np.asarray(bottom) * np.array([0.70, 0.99, 0.96]), s)
    c = c + (caustic * net(L, seed=seed) * s * sstep(0.0, 0.18, d))[..., None] * np.array([0.75, 1.0, 0.92])
    return np.clip(c + (glint * kw.ripples(L.X, L.Y))[..., None] * np.array([0.8, 1.0, 1.0]), 0, 1)


def foam(L, dry, wide=1.0, seed=0, rows=2, thin=0.0):
    """0..1 broken foam along the edge of the dry mask."""
    d = ndi.distance_transform_edt(~dry) * L.dx + 0.55 * L.noise(4, 4, 820 + seed)
    br = L.noise(2.6, 4, 821 + seed)
    a = sstep(1.25 * wide, 0.2 * wide, d + 0.5 * br)
    for k in range(rows):
        at = (2.5 + 2.6 * k) * wide + 1.6 * L.noise(9, 3, 822 + seed + k)
        a = np.maximum(a, (0.80 - 0.25 * k) * np.exp(-((d - at - 0.5 * br) / (0.42 * wide)) ** 2) * sstep(-0.20 + thin, 0.15 + thin, L.noise(8, 3, 830 + seed + k)))
    return np.clip(a, 0, 1) * (~dry)


def paint(L, polys, q=4, blur=0.0):
    """0..1 mask of polygons given in world units."""
    import cv2
    m = L.n * q
    out = np.zeros((m, m), np.float32)
    for p in polys:
        p = np.asarray(p, float)
        px = np.stack([(p[:, 0] + L.size / 2) / L.size * m, (L.size / 2 - p[:, 1]) / L.size * m], -1)
        cv2.fillPoly(out, [np.round(px * 16).astype(np.int32)], 1.0, cv2.LINE_8, 4)
    out = cv2.resize(out, (L.n, L.n), interpolation=cv2.INTER_AREA)
    return ndi.gaussian_filter(out, blur / L.dx) if blur else out
