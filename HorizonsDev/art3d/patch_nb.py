# -*- coding: utf-8 -*-
"""patch_nb - compiled noise that repeats from tile to tile (used by patch.py). c = number of lattice cells per tile."""
import numba as nb
import numpy as np


@nb.njit(cache=True)
def _h(ix, iy, seed):
    h = (ix * 374761393 + iy * 668265263 + seed * 1274126177) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    h = ((h ^ (h >> 16)) * 2246822519) & 0xffffffff
    return h ^ (h >> 13)


@nb.njit(cache=True)
def _n(x, y, c, seed):
    x0, y0 = int(np.floor(x)), int(np.floor(y))
    fx, fy = x - x0, y - y0
    u, v = fx * fx * fx * (fx * (fx * 6 - 15) + 10), fy * fy * fy * (fy * (fy * 6 - 15) + 10)
    r = 0.0
    for j in range(2):
        for i in range(2):
            a = (_h((x0 + i) % c, (y0 + j) % c, seed) & 4095) / 4096.0 * 6.283185307
            g = np.cos(a) * (fx - i) + np.sin(a) * (fy - j)
            r += (u if i else 1 - u) * (v if j else 1 - v) * g
    return r * 1.45


@nb.njit(cache=True, parallel=True)
def fbm(X, Y, c, octaves, seed, gain, mode):
    """X, Y in tiles (0..1 = one tile). mode 0: -1..1; 1: ridges 0..1 (crests sharp)."""
    out = np.empty(X.shape)
    for i in nb.prange(X.shape[0]):
        for j in range(X.shape[1]):
            a, s, t, k, prev = 1.0, 0.0, 0.0, c, 1.0
            for o in range(octaves):
                v = _n(X[i, j] * k + 0.37 * o, Y[i, j] * k + 0.71 * o, k, seed + 31 * o)
                if mode == 1:
                    v = 1 - min(1.0, abs(v) * 1.6)
                    v = v * v * prev
                    prev = min(1.0, v * 1.8)
                s += a * v
                t += a
                a *= gain
                k *= 2
            out[i, j] = s / t * (1.6 if mode == 0 else 1.35)
    return out


@nb.njit(cache=True, parallel=True)
def worley(X, Y, cx, cy, seed, jitter):
    """Distances (in cells) to the nearest and second nearest point, and a random number per cell."""
    A, B, I = np.empty(X.shape), np.empty(X.shape), np.empty(X.shape)
    for i in nb.prange(X.shape[0]):
        for j in range(X.shape[1]):
            x, y = X[i, j] * cx, Y[i, j] * cy
            x0, y0 = int(np.floor(x)), int(np.floor(y))
            a, b, c = 9.0, 9.0, 0.0
            for q in range(-2, 3):
                for p in range(-2, 3):
                    ix, iy = x0 + p, y0 + q
                    h1, h2 = _h(ix % cx, iy % cy, seed), _h(ix % cx, iy % cy, seed + 7919)
                    px = ix + 0.5 + jitter * ((h1 & 0xffff) / 65536.0 - 0.5)
                    py = iy + 0.5 + jitter * ((h2 & 0xffff) / 65536.0 - 0.5)
                    d = (px - x) ** 2 + (py - y) ** 2
                    if d < a:
                        a, b, c = d, a, ((h1 >> 16) & 0xffff) / 65536.0
                    elif d < b:
                        b = d
            A[i, j], B[i, j], I[i, j] = np.sqrt(a), np.sqrt(b), c
    return A, B, I
