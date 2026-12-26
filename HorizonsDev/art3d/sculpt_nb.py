# -*- coding: utf-8 -*-
"""sculpt_nb - the compiled kernels of sculpt.py (noise, erosion, light, mesh fitting). numba throws its cache away
whenever this file changes, which costs about a minute per process - so everything that changes often lives in sculpt.py."""
import math
import os

import numpy as np
from numba import njit, prange, set_num_threads

set_num_threads(int(os.environ.get('HZ_THREADS', min(4, os.cpu_count() or 1))))      # the PC is shared with other jobs

_rng = np.random.default_rng(12345)
_ang = _rng.random(4096) * 2 * np.pi
GX, GY = np.cos(_ang).astype(np.float64), np.sin(_ang).astype(np.float64)
_v = _rng.normal(size=(4096, 3))
_v /= np.linalg.norm(_v, axis=1, keepdims=True)
G3 = _v.astype(np.float64)


@njit(cache=True, inline='always')
def _hash(ix, iy, iz, seed):
    h = (ix * 374761393 + iy * 668265263 + iz * 1440662683 + seed * 974711) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return (h ^ (h >> 16)) & 0xFFFFFFFF


@njit(cache=True, fastmath=True)
def _n2(x, y, seed):
    x0, y0 = math.floor(x), math.floor(y)
    fx, fy = x - x0, y - y0
    ix, iy = int(x0), int(y0)
    u = fx * fx * fx * (fx * (fx * 6 - 15) + 10)
    v = fy * fy * fy * (fy * (fy * 6 - 15) + 10)
    a = _hash(ix, iy, 0, seed) & 4095
    b = _hash(ix + 1, iy, 0, seed) & 4095
    c = _hash(ix, iy + 1, 0, seed) & 4095
    d = _hash(ix + 1, iy + 1, 0, seed) & 4095
    na = GX[a] * fx + GY[a] * fy
    nb = GX[b] * (fx - 1) + GY[b] * fy
    nc = GX[c] * fx + GY[c] * (fy - 1)
    nd = GX[d] * (fx - 1) + GY[d] * (fy - 1)
    return 1.5 * ((na * (1 - u) + nb * u) * (1 - v) + (nc * (1 - u) + nd * u) * v)


@njit(cache=True, fastmath=True)
def _n3(x, y, z, seed):
    x0, y0, z0 = math.floor(x), math.floor(y), math.floor(z)
    fx, fy, fz = x - x0, y - y0, z - z0
    ix, iy, iz = int(x0), int(y0), int(z0)
    u = fx * fx * fx * (fx * (fx * 6 - 15) + 10)
    v = fy * fy * fy * (fy * (fy * 6 - 15) + 10)
    w = fz * fz * fz * (fz * (fz * 6 - 15) + 10)
    out = 0.0
    for k in range(8):
        dx, dy, dz = k & 1, (k >> 1) & 1, (k >> 2) & 1
        g = _hash(ix + dx, iy + dy, iz + dz, seed) & 4095
        q = G3[g, 0] * (fx - dx) + G3[g, 1] * (fy - dy) + G3[g, 2] * (fz - dz)
        out += q * (u if dx else 1 - u) * (v if dy else 1 - v) * (w if dz else 1 - w)
    return 1.6 * out


@njit(cache=True, fastmath=True, parallel=True)
def _frac2(X, Y, octaves, seed, gain, lac, mode):
    out = np.empty(X.shape[0], np.float64)
    for i in prange(X.shape[0]):
        x, y, amp, tot, s, w = X[i], Y[i], 1.0, 0.0, 0.0, 1.0
        for o in range(octaves):
            n = _n2(x, y, seed + 31 * o)
            if mode == 1:                       # ridged multifractal: sharp crests, detail gathers on the crests
                n = 1.0 - abs(n)
                n = n * n * w
                w = min(1.0, max(0.0, n * 1.8))
            elif mode == 2:                     # billow: rounded lumps, sharp creases
                n = abs(n) * 2 - 0.6
            s += amp * n
            tot += amp
            amp *= gain
            x = x * lac + 17.3
            y = y * lac - 9.1
        out[i] = s / tot
    return out


@njit(cache=True, fastmath=True, parallel=True)
def _frac3(P, octaves, seed, gain, lac, mode):
    out = np.empty(P.shape[0], np.float64)
    for i in prange(P.shape[0]):
        x, y, z, amp, tot, s, w = P[i, 0], P[i, 1], P[i, 2], 1.0, 0.0, 0.0, 1.0
        for o in range(octaves):
            n = _n3(x, y, z, seed + 31 * o)
            if mode == 1:
                n = 1.0 - abs(n)
                n = n * n * w
                w = min(1.0, max(0.0, n * 1.8))
            elif mode == 2:
                n = abs(n) * 2 - 0.6
            s += amp * n
            tot += amp
            amp *= gain
            x, y, z = x * lac + 17.3, y * lac - 9.1, z * lac + 4.7
        out[i] = s / tot
    return out


@njit(cache=True, fastmath=True, parallel=True)
def _worley(X, Y, seed, jit):
    n = X.shape[0]
    f1, f2, idd = np.empty(n), np.empty(n), np.empty(n)
    for i in prange(n):
        ix, iy = int(math.floor(X[i])), int(math.floor(Y[i]))
        a, b, best = 9e9, 9e9, 0
        for dy in range(-1, 2):
            for dx in range(-1, 2):
                h = _hash(ix + dx, iy + dy, 7, seed)
                px = ix + dx + 0.5 + jit * ((h & 1023) / 1023.0 - 0.5)
                py = iy + dy + 0.5 + jit * (((h >> 10) & 1023) / 1023.0 - 0.5)
                q = math.sqrt((px - X[i]) ** 2 + (py - Y[i]) ** 2)
                if q < a:
                    a, b, best = q, a, h
                elif q < b:
                    b = q
        f1[i], f2[i], idd[i] = a, b, (best >> 8 & 0xFFFF) / 65535.0
    return f1, f2, idd


@njit(cache=True, fastmath=True)
def _drops(H, n, seed, inertia, cap, minslope, ero, dep, evap, life, hard, flow, wet):
    h, w = H.shape
    np.random.seed(seed)
    for _ in range(n):
        x, y = np.random.random() * (w - 3) + 1, np.random.random() * (h - 3) + 1
        if wet[int(y), int(x)] < np.random.random():
            continue
        dx, dy, sp, wat, sed = 0.0, 0.0, 1.0, 1.0, 0.0
        for _s in range(life):
            ix, iy = int(x), int(y)
            u, v = x - ix, y - iy
            a, b, c, d = H[iy, ix], H[iy, ix + 1], H[iy + 1, ix], H[iy + 1, ix + 1]
            gx = (b - a) * (1 - v) + (d - c) * v
            gy = (c - a) * (1 - u) + (d - b) * u
            z = a * (1 - u) * (1 - v) + b * u * (1 - v) + c * (1 - u) * v + d * u * v
            dx, dy = dx * inertia - gx * (1 - inertia), dy * inertia - gy * (1 - inertia)
            q = math.sqrt(dx * dx + dy * dy)
            if q < 1e-9:
                break
            dx, dy = dx / q, dy / q
            nx, ny = x + dx, y + dy
            if nx < 1 or ny < 1 or nx >= w - 2 or ny >= h - 2:
                break
            jx, jy = int(nx), int(ny)
            p, r = nx - jx, ny - jy
            z2 = (H[jy, jx] * (1 - p) + H[jy, jx + 1] * p) * (1 - r) + (H[jy + 1, jx] * (1 - p) + H[jy + 1, jx + 1] * p) * r
            dz = z2 - z
            flow[iy, ix] += wat
            c_ = max(-dz, minslope) * sp * wat * cap
            if sed > c_ or dz > 0:
                am = min(dz, sed) if dz > 0 else (sed - c_) * dep
                sed -= am
                H[iy, ix] += am * (1 - u) * (1 - v)
                H[iy, ix + 1] += am * u * (1 - v)
                H[iy + 1, ix] += am * (1 - u) * v
                H[iy + 1, ix + 1] += am * u * v
            else:
                am = min((c_ - sed) * ero * hard[iy, ix], -dz)
                sed += am
                # spread the cut over a 3 x 3 brush, so that gullies do not become one-cell slots
                for ky in range(-1, 2):
                    for kx in range(-1, 2):
                        H[iy + ky, ix + kx] -= am * (0.25 if kx == 0 and ky == 0 else (0.125 if kx == 0 or ky == 0 else 0.0625))
            sp = min(math.sqrt(max(sp * sp - dz * 4.0, 0.0)) + 0.01, 6.0)
            wat *= 1 - evap
            x, y = nx, ny


@njit(cache=True, fastmath=True)
def _thermal(H, talus, k, iters):
    h, w = H.shape
    for _ in range(iters):
        D = np.zeros((h, w))
        for i in range(1, h - 1):
            for j in range(1, w - 1):
                z, tot, mx = H[i, j], 0.0, 0.0
                for q in range(4):
                    ii, jj = i + (q == 0) - (q == 1), j + (q == 2) - (q == 3)
                    d = z - H[ii, jj] - talus[i, j]
                    if d > 0:
                        tot += d
                        mx = max(mx, d)
                if tot > 0:
                    mv = k * mx
                    for q in range(4):
                        ii, jj = i + (q == 0) - (q == 1), j + (q == 2) - (q == 3)
                        d = z - H[ii, jj] - talus[i, j]
                        if d > 0:
                            D[ii, jj] += mv * d / tot
                    D[i, j] -= mv
        H += D
    return H


@njit(cache=True, fastmath=True, parallel=True)
def _crest(X, Y, P, h, sl, sr, curve):
    H, W = X.shape
    out = np.full((H, W), -1e9)
    for i in prange(H):
        for j in range(W):
            x, y, best = X[i, j], Y[i, j], -1e9
            for k in range(P.shape[0] - 1):
                ax, ay = P[k, 0], P[k, 1]
                dx, dy = P[k + 1, 0] - ax, P[k + 1, 1] - ay
                t = ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy + 1e-9)
                t = min(1.0, max(0.0, t))
                qx, qy = x - ax - t * dx, y - ay - t * dy
                d = math.sqrt(qx * qx + qy * qy)
                s = sl if dx * qy - dy * qx > 0 else sr
                z = h[k] * (1 - t) + h[k + 1] * t - s * d + curve * d * d
                if curve > 0 and d > s / (2 * curve):
                    z = h[k] * (1 - t) + h[k + 1] * t - s * s / (4 * curve)
                if z > best:
                    best = z
            out[i, j] = best
    return out


@njit(cache=True, fastmath=True, parallel=True)
def _ao(H, dx, radius, nd, ns):
    h, w = H.shape
    out = np.empty((h, w))
    for i in prange(h):
        for j in range(w):
            occ = 0.0
            for k in range(nd):
                a = 2 * math.pi * (k + 0.5) / nd
                ca, sa, best = math.cos(a), math.sin(a), 0.0
                for s in range(1, ns + 1):
                    r = radius * (s / ns) ** 1.7 + dx
                    ii, jj = int(i + sa * r / dx + 0.5), int(j + ca * r / dx + 0.5)
                    if 0 <= ii < h and 0 <= jj < w:
                        t = (H[ii, jj] - H[i, j]) / r
                        if t > best:
                            best = t
                occ += best / math.sqrt(1 + best * best)
            out[i, j] = 1 - occ / nd
    return out


@njit(cache=True, fastmath=True, parallel=True)
def _shadow(H, dx, sx, sy, sz, soft, length):
    h, w = H.shape
    hl = math.sqrt(sx * sx + sy * sy)
    ux, uy, rise = sx / hl, -sy / hl, sz / hl                 # north is up the rows
    out = np.empty((h, w))
    for i in prange(h):
        for j in range(w):
            z0, vis, r = H[i, j] + 0.15, 1.0, dx * 1.5
            while r < length:
                ii, jj = int(i + uy * r / dx + 0.5), int(j + ux * r / dx + 0.5)
                if ii < 0 or jj < 0 or ii >= h or jj >= w:
                    break
                g = (z0 + rise * r - H[ii, jj]) / (soft * r + 0.4) + 0.5
                if g < vis:
                    vis = g
                    if vis <= 0:
                        vis = 0.0
                        break
                r += dx * (1 + r * 0.02)
            out[i, j] = vis
    return out


@njit(cache=True, fastmath=True)
def _fit_err(px, py, pz, T, H, W, used):
    m = T.shape[0]
    e, ei, ej = np.zeros(m), np.zeros(m, np.int64), np.zeros(m, np.int64)
    h, w = H.shape
    for t in range(m):
        a, b, c = T[t, 0], T[t, 1], T[t, 2]
        x0, x1 = int(max(min(px[a], px[b], px[c]), 0)), int(min(max(px[a], px[b], px[c]) + 1, w - 1))
        y0, y1 = int(max(min(py[a], py[b], py[c]), 0)), int(min(max(py[a], py[b], py[c]) + 1, h - 1))
        den = (py[b] - py[c]) * (px[a] - px[c]) + (px[c] - px[b]) * (py[a] - py[c])
        if abs(den) < 1e-9:
            continue
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                l0 = ((py[b] - py[c]) * (x - px[c]) + (px[c] - px[b]) * (y - py[c])) / den
                l1 = ((py[c] - py[a]) * (x - px[c]) + (px[a] - px[c]) * (y - py[c])) / den
                l2 = 1 - l0 - l1
                if l0 < 0 or l1 < 0 or l2 < 0 or used[y, x]:
                    continue
                d = abs(l0 * pz[a] + l1 * pz[b] + l2 * pz[c] - H[y, x]) * W[y, x]
                if d > e[t]:
                    e[t], ei[t], ej[t] = d, y, x
    return e, ei, ej


@njit(cache=True)
def _touch(px, py, T, soft):
    out = np.zeros(T.shape[0], np.bool_)
    h, w = soft.shape
    for t in range(T.shape[0]):
        a, b, c = T[t, 0], T[t, 1], T[t, 2]
        x0, x1 = int(max(min(px[a], px[b], px[c]), 0)), int(min(max(px[a], px[b], px[c]) + 1, w - 1))
        y0, y1 = int(max(min(py[a], py[b], py[c]), 0)), int(min(max(py[a], py[b], py[c]) + 1, h - 1))
        den = (py[b] - py[c]) * (px[a] - px[c]) + (px[c] - px[b]) * (py[a] - py[c])
        if abs(den) < 1e-9:
            continue
        for y in range(y0, y1 + 1):
            if out[t]:
                break
            for x in range(x0, x1 + 1):
                if not soft[y, x]:
                    continue
                l0 = ((py[b] - py[c]) * (x - px[c]) + (px[c] - px[b]) * (y - py[c])) / den
                l1 = ((py[c] - py[a]) * (x - px[c]) + (px[a] - px[c]) * (y - py[c])) / den
                if l0 >= 0 and l1 >= 0 and 1 - l0 - l1 >= 0:
                    out[t] = True
                    break
    return out
