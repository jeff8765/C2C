# -*- coding: utf-8 -*-
"""k_water_nb - compiled kernels of k_water.py (keep this file still: numba recompiles whenever it changes)."""
import math

import numpy as np
from numba import njit, prange


@njit(cache=True, fastmath=True, inline='always')
def _bil(A, r, c):
    h, w = A.shape
    r = min(max(r, 0.0), h - 1.001)
    c = min(max(c, 0.0), w - 1.001)
    i, j = int(r), int(c)
    fr, fc = r - i, c - j
    return (A[i, j] * (1 - fc) + A[i, j + 1] * fc) * (1 - fr) + (A[i + 1, j] * (1 - fc) + A[i + 1, j + 1] * fc) * fr


@njit(cache=True, fastmath=True, parallel=True)
def _trace(x, y, U, V, west, north, dx, steps, dt):
    """Follow points BACK through the velocity grids U, V (stage, row, col; row 0 = north): where did the paint that is
    now here come from? Several stages = the flow changes in time, which folds the streaks."""
    ns = U.shape[0]
    ox, oy = np.empty(x.shape[0]), np.empty(x.shape[0])
    for i in prange(x.shape[0]):
        px, py = x[i], y[i]
        for s in range(ns - 1, -1, -1):
            for _ in range(steps):
                r, c = (north - py) / dx - 0.5, (px - west) / dx - 0.5
                u, v = _bil(U[s], r, c), _bil(V[s], r, c)
                mx, my = px - 0.5 * dt * u, py - 0.5 * dt * v
                r, c = (north - my) / dx - 0.5, (mx - west) / dx - 0.5
                px -= dt * _bil(U[s], r, c)
                py -= dt * _bil(V[s], r, c)
        ox[i], oy[i] = px, py
    return ox, oy


@njit(cache=True, fastmath=True, parallel=True)
def _mirror(H, on, z0, dx, rise, length):
    """For every water pixel: the row (float) where the mirrored view ray, going north and up, meets the height map;
    -1 = it reaches the sky. The game's camera always looks north, so the reflection can be painted."""
    h, w = H.shape
    out = np.full((h, w), -1.0)
    n = int(length / dx)
    for j in prange(w):
        for i in range(h):
            if on[i, j] <= 0:
                continue
            for k in range(1, n):
                ii = i - k
                if ii < 0:
                    break
                if H[ii, j] > z0 + rise * k * dx:
                    out[i, j] = ii
                    break
    return out


@njit(cache=True, fastmath=True, inline='always')
def _star(R, dx, dy, dz):
    """Radius of a star-shaped body in direction d (polar axis x, rows from +x to -x, columns round it)."""
    h, w = R.shape
    q = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9
    r = math.acos(min(max(dx / q, -1.0), 1.0)) / math.pi * h - 0.5
    c = (math.atan2(dz, dy) / (2 * math.pi)) % 1.0 * w - 0.5
    r = min(max(r, 0.0), h - 1.001)
    i = int(r)
    fr = r - i
    j = int(math.floor(c))
    fc = c - j
    a, b = j % w, (j + 1) % w
    return (R[i, a] * (1 - fc) + R[i, b] * fc) * (1 - fr) + (R[i + 1, a] * (1 - fc) + R[i + 1, b] * fc) * fr


@njit(cache=True, fastmath=True, parallel=True)
def _star_light(P, N, C, M, R, sun, dirs, reach, soft):
    """(AO, sun visibility) of points P with normals N against bodies b: centre C[b], axes M[b] (rows), radius map R[b]."""
    n, nb, nd = P.shape[0], C.shape[0], dirs.shape[0]
    A, S = np.empty(n), np.empty(n)
    for i in prange(n):
        qx, qy, qz = P[i, 0] + N[i, 0] * 0.35, P[i, 1] + N[i, 1] * 0.35, P[i, 2] + N[i, 2] * 0.35
        vis, t = 1.0, 0.8
        while t < 120.0 and vis > 0:
            x, y, z = qx + sun[0] * t, qy + sun[1] * t, qz + sun[2] * t
            for b in range(nb):
                dx, dy, dz = x - C[b, 0], y - C[b, 1], z - C[b, 2]
                a0 = M[b, 0, 0] * dx + M[b, 0, 1] * dy + M[b, 0, 2] * dz
                a1 = M[b, 1, 0] * dx + M[b, 1, 1] * dy + M[b, 1, 2] * dz
                a2 = M[b, 2, 0] * dx + M[b, 2, 1] * dy + M[b, 2, 2] * dz
                g = math.sqrt(a0 * a0 + a1 * a1 + a2 * a2) - _star(R[b], a0, a1, a2)
                vis = min(vis, max(g / (soft * t + 0.25) + 0.5, 0.0))
            t *= 1.16
            t += 0.25
        S[i] = max(vis, 0.0)
        occ, tot = 0.0, 0.0
        for k in range(nd):
            c = dirs[k, 0] * N[i, 0] + dirs[k, 1] * N[i, 1] + dirs[k, 2] * N[i, 2]
            if c <= 0.05:
                continue
            tot += c
            for s in range(5):
                t = reach * (0.06 + 0.94 * (s / 4.0) ** 1.6)
                x, y, z = qx + dirs[k, 0] * t, qy + dirs[k, 1] * t, qz + dirs[k, 2] * t
                hit = False
                for b in range(nb):
                    dx, dy, dz = x - C[b, 0], y - C[b, 1], z - C[b, 2]
                    a0 = M[b, 0, 0] * dx + M[b, 0, 1] * dy + M[b, 0, 2] * dz
                    a1 = M[b, 1, 0] * dx + M[b, 1, 1] * dy + M[b, 1, 2] * dz
                    a2 = M[b, 2, 0] * dx + M[b, 2, 1] * dy + M[b, 2, 2] * dz
                    if math.sqrt(a0 * a0 + a1 * a1 + a2 * a2) < _star(R[b], a0, a1, a2):
                        hit = True
                if hit:
                    occ += c
                    break
        A[i] = 1 - occ / max(tot, 1e-6)
    return A, S
