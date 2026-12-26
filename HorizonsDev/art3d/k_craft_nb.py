# -*- coding: utf-8 -*-
"""Number work of k_craft.py (numba): distance functions of simple solids, a ray marcher that looks along -z, solid noise."""
import numpy as np
from numba import njit


@njit(cache=True, fastmath=True)
def _sd(kind, x, y, z, a):
    if kind == 0:                                                   # box: half sizes a0 a1 a2, rounding a3
        dx, dy, dz = abs(x) - a[0] + a[3], abs(y) - a[1] + a[3], abs(z) - a[2] + a[3]
        ox, oy, oz = max(dx, 0.0), max(dy, 0.0), max(dz, 0.0)
        return (ox * ox + oy * oy + oz * oz) ** 0.5 + min(max(dx, max(dy, dz)), 0.0) - a[3]
    r = (x * x + y * y) ** 0.5
    if kind == 1:                                                   # drum or cone along z: radius a0 below, a1 above, half height a2, rounding a3
        h, r1, r2 = a[2] - a[3], max(a[0] - a[3], 0.0), max(a[1] - a[3], 0.0)
        kx, ky = r2 - r1, 2.0 * h
        ax, ay = r - min(r, r1 if z < 0 else r2), abs(z) - h
        t = ((r2 - r) * kx + (h - z) * ky) / (kx * kx + ky * ky)
        t = min(max(t, 0.0), 1.0)
        bx, by = r - r2 + kx * t, z - h + ky * t
        s = -1.0 if (bx < 0.0 and ay < 0.0) else 1.0
        return s * min(ax * ax + ay * ay, bx * bx + by * by) ** 0.5 - a[3]
    if kind == 2:                                                   # ball
        return (r * r + z * z) ** 0.5 - a[0]
    if kind == 3:                                                   # dish: shell of a ball of radius a0, bottom at the origin, open to +z, depth a1, half thickness a2
        d = abs((r * r + (z - a[0]) ** 2) ** 0.5 - a[0]) - a[2]
        return max(d, z - a[1])
    if kind == 4:                                                   # rod along z: radius a0, half length a1
        q = max(abs(z) - a[1], 0.0)
        return (r * r + q * q) ** 0.5 - a[0]
    if kind == 5:                                                   # hoop round z: radius a0, thickness a1
        return ((r - a[0]) ** 2 + z * z) ** 0.5 - a[1]
    if kind == 6:                                                   # hexagonal plate along z: a0 = middle to flat side (sides at +-x), half height a1
        u, v = abs(x), abs(y)
        d = max(u, 0.5 * u + 0.8660254 * v) - a[0]
        return max(d, abs(z) - a[1])
    # 7                                                             # kite-shaped plate: half diagonals a0 a1, half height a2
    d = (abs(x) * a[1] + abs(y) * a[0] - a[0] * a[1]) / (a[0] * a[0] + a[1] * a[1]) ** 0.5
    return max(d, abs(z) - a[2])


@njit(cache=True, fastmath=True)
def _map(px, py, pz, K, A, R, T, OP, cam):
    """OP: 0 = solid, 1 = cutter, 2 = solid that only throws its shadow (cam = the eye does not see it)"""
    best, idx = 1e9, -1
    for i in range(len(K)):
        if cam and OP[i] == 2:
            continue
        dx, dy, dz = px - T[i, 0], py - T[i, 1], pz - T[i, 2]
        x = R[i, 0, 0] * dx + R[i, 1, 0] * dy + R[i, 2, 0] * dz
        y = R[i, 0, 1] * dx + R[i, 1, 1] * dy + R[i, 2, 1] * dz
        z = R[i, 0, 2] * dx + R[i, 1, 2] * dy + R[i, 2, 2] * dz
        d = _sd(K[i], x, y, z, A[i])
        if OP[i] != 1:
            if d < best:
                best, idx = d, i
        elif -d > best:                                             # a cutter takes its shape out of everything before it
            best, idx = -d, i
    return best, idx


@njit(cache=True, fastmath=True)
def march(X, Y, zmax, K, A, R, T, OP, sun):
    """X, Y = picture plane (n x n). Returns depth, id (-1 = nothing), normal, point in the solid's own axes, its normal there, shadow, sky."""
    h, w = X.shape
    Z, ID = np.zeros((h, w)), np.full((h, w), -1)
    N, Q, NL = np.zeros((h, w, 3)), np.zeros((h, w, 3)), np.zeros((h, w, 3))
    SH, AO = np.ones((h, w)), np.ones((h, w))
    e = 0.04
    for i in range(h):
        for j in range(w):
            x, y, z, hit, k = X[i, j], Y[i, j], zmax, False, -1
            for _ in range(220):
                d, k = _map(x, y, z, K, A, R, T, OP, True)
                if d < 0.012:
                    hit = True
                    break
                z -= max(d * 0.85, 0.012)
                if z < -zmax:
                    break
            if not hit:
                continue
            nx = _map(x + e, y, z, K, A, R, T, OP, True)[0] - _map(x - e, y, z, K, A, R, T, OP, True)[0]
            ny = _map(x, y + e, z, K, A, R, T, OP, True)[0] - _map(x, y - e, z, K, A, R, T, OP, True)[0]
            nz = _map(x, y, z + e, K, A, R, T, OP, True)[0] - _map(x, y, z - e, K, A, R, T, OP, True)[0]
            m = max((nx * nx + ny * ny + nz * nz) ** 0.5, 1e-9)
            nx, ny, nz = nx / m, ny / m, nz / m
            Z[i, j], ID[i, j] = z, k
            N[i, j, 0], N[i, j, 1], N[i, j, 2] = nx, ny, nz
            dx, dy, dz = x - T[k, 0], y - T[k, 1], z - T[k, 2]
            for c in range(3):
                Q[i, j, c] = R[k, 0, c] * dx + R[k, 1, c] * dy + R[k, 2, c] * dz
                NL[i, j, c] = R[k, 0, c] * nx + R[k, 1, c] * ny + R[k, 2, c] * nz
            if nx * sun[0] + ny * sun[1] + nz * sun[2] > 0.0:       # soft shadow
                t, res = 0.25, 1.0
                for _ in range(48):
                    d = _map(x + nx * 0.12 + sun[0] * t, y + ny * 0.12 + sun[1] * t, z + nz * 0.12 + sun[2] * t, K, A, R, T, OP, False)[0]
                    res = min(res, 0.5 + 0.5 * d / (0.035 * t + 0.02))
                    if res < 0.0:
                        res = 0.0
                        break
                    t += min(max(d, 0.10), 3.0)
                    if t > 80.0:
                        break
                SH[i, j] = res * res * (3 - 2 * res)
            occ, sca = 0.0, 1.0
            for c in range(1, 7):                                   # how much sky is hidden
                g = 0.45 * c
                d = _map(x + nx * g, y + ny * g, z + nz * g, K, A, R, T, OP, False)[0]
                occ += (g - d) * sca
                sca *= 0.78
            AO[i, j] = min(max(1.0 - 0.30 * occ, 0.0), 1.0)
    return Z, ID, N, Q, NL, SH, AO


@njit(cache=True)
def _hash(i, j, k, s):
    n = (i * 73856093) ^ (j * 19349663) ^ (k * 83492791) ^ (s * 2654435761)
    n = (n ^ (n >> 13)) * 1274126177
    n = n & 0x7fffffff
    return ((n ^ (n >> 16)) & 0xffffff) / 16777215.0


@njit(cache=True)
def value(P, period, octaves, seed):
    """soft solid noise, about -0.5 .. 0.5"""
    out = np.zeros(len(P))
    for m in range(len(P)):
        amp, f, v, tot = 1.0, 1.0 / period, 0.0, 0.0
        for o in range(octaves):
            x, y, z = P[m, 0] * f + 31.7 * o, P[m, 1] * f + 17.3 * o, P[m, 2] * f + 5.9 * o
            i, j, k = int(np.floor(x)), int(np.floor(y)), int(np.floor(z))
            u, w, t = x - i, y - j, z - k
            u, w, t = u * u * (3 - 2 * u), w * w * (3 - 2 * w), t * t * (3 - 2 * t)
            a = 0.0
            for di in range(2):
                for dj in range(2):
                    for dk in range(2):
                        a += _hash(i + di, j + dj, k + dk, seed + 7 * o) * (u if di else 1 - u) * (w if dj else 1 - w) * (t if dk else 1 - t)
            v += (a - 0.5) * amp
            tot += amp
            amp *= 0.55
            f *= 2.07
        out[m] = v / tot * 1.5
    return out


@njit(cache=True)
def facets(P, period, seed):
    """broken solid: distance to the border between the two nearest cells, and three random numbers of the cell (crumpled foil)"""
    n = len(P)
    edge, rnd = np.zeros(n), np.zeros((n, 3))
    for m in range(n):
        x, y, z = P[m, 0] / period, P[m, 1] / period, P[m, 2] / period
        i, j, k = int(np.floor(x)), int(np.floor(y)), int(np.floor(z))
        d1, d2, c0, c1, c2 = 9.0, 9.0, 0, 0, 0
        for di in range(-1, 2):
            for dj in range(-1, 2):
                for dk in range(-1, 2):
                    a, b, c = i + di, j + dj, k + dk
                    qx, qy, qz = a + _hash(a, b, c, seed) - x, b + _hash(a, b, c, seed + 1) - y, c + _hash(a, b, c, seed + 2) - z
                    d = (qx * qx + qy * qy + qz * qz) ** 0.5
                    if d < d1:
                        d2 = d1
                        d1, c0, c1, c2 = d, a, b, c
                    elif d < d2:
                        d2 = d
        edge[m] = (d2 - d1) * period
        for q in range(3):
            rnd[m, q] = _hash(c0, c1, c2, seed + 11 + q)
    return edge, rnd
