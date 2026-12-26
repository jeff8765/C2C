# -*- coding: utf-8 -*-
"""k_space_nb - compiled kernels of k_space.py (keep this file still: numba recompiles whenever it changes).

Everything here works in the camera's own axes: x to the right on the screen, y up on the screen, z towards the camera.
The radius map R of a star-shaped body lies on a square; its middle looks at the camera, distance from the middle = angle
(edge = `cover` radians, corners = the point that is turned away)."""
import math

import numpy as np
from numba import njit, prange


@njit(cache=True, fastmath=True, inline='always')
def _radius(R, cover, x, y, z):
    n = R.shape[0]
    h = math.sqrt(x * x + y * y)
    rho = math.atan2(h, z) / cover / (h + 1e-12)
    c = (rho * x * 0.5 + 0.5) * n - 0.5
    r = (0.5 - rho * y * 0.5) * n - 0.5
    c = min(max(c, 0.0), n - 1.001)
    r = min(max(r, 0.0), n - 1.001)
    i, j = int(r), int(c)
    a, b = r - i, c - j
    return (R[i, j] * (1 - b) + R[i, j + 1] * b) * (1 - a) + (R[i + 1, j] * (1 - b) + R[i + 1, j + 1] * b) * a


@njit(cache=True, fastmath=True, parallel=True)
def _body_light(P, N, on, C, R, cover, sun, dirs, reach, soft, lift):
    """(open sky 0..1, sun visibility 0..1) of points P with normals N against all bodies: centres C[b], radius maps R[b]."""
    n, nb, nd = P.shape[0], C.shape[0], dirs.shape[0]
    A, S = np.ones(n), np.ones(n)
    big = np.zeros(nb)
    for b in range(nb):
        big[b] = R[b].max()
    for i in prange(n):
        if not on[i]:
            continue
        qx, qy, qz = P[i, 0] + N[i, 0] * lift, P[i, 1] + N[i, 1] * lift, P[i, 2] + N[i, 2] * lift
        vis, t = 1.0, 0.45
        while t < 110.0 and vis > 0:
            x, y, z = qx + sun[0] * t, qy + sun[1] * t, qz + sun[2] * t
            for b in range(nb):
                dx, dy, dz = x - C[b, 0], y - C[b, 1], z - C[b, 2]
                d = math.sqrt(dx * dx + dy * dy + dz * dz)
                if d > big[b] + 0.7 * soft * t + 0.3:
                    continue
                g = d - _radius(R[b], cover, dx, dy, dz)
                vis = min(vis, max(g / (soft * t + 0.12) + 0.5, 0.0))
            t = t * 1.12 + 0.22
        S[i] = max(vis, 0.0)
        occ, tot = 0.0, 0.0
        for k in range(nd):
            c = dirs[k, 0] * N[i, 0] + dirs[k, 1] * N[i, 1] + dirs[k, 2] * N[i, 2]
            if c <= 0.05:
                continue
            tot += c
            for s in range(6):
                t = reach * (0.04 + 0.96 * (s / 5.0) ** 1.8)
                x, y, z = qx + dirs[k, 0] * t, qy + dirs[k, 1] * t, qz + dirs[k, 2] * t
                hit = False
                for b in range(nb):
                    dx, dy, dz = x - C[b, 0], y - C[b, 1], z - C[b, 2]
                    d = math.sqrt(dx * dx + dy * dy + dz * dz)
                    if d < big[b] and d < _radius(R[b], cover, dx, dy, dz):
                        hit = True
                if hit:
                    occ += c * (1.0 - 0.6 * s / 5.0)
                    break
        A[i] = 1 - occ / max(tot, 1e-6)
    return A, S
