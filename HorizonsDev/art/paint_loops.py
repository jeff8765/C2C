"""The compiled loops of the scene painter (numba; the machine code is cached in __pycache__ next to this file).
paint_light.py and kit_scenery.py use them; they live here so that a change of the look does not rebuild them."""
import math
import numpy as np
from numba import njit


@njit(cache=True, fastmath=True)
def over(img, col, a):
    """img = img (1 - a) + col a, in place; col is H x W x 3 or 1 x 1 x 3"""
    one = col.shape[0] == 1 and col.shape[1] == 1
    c0, c1, c2 = col[0, 0, 0], col[0, 0, 1], col[0, 0, 2]
    for y in range(img.shape[0]):
        for x in range(img.shape[1]):
            t = a[y, x]
            if t <= 0:
                continue
            if t > 1:
                t = np.float32(1.0)
            if not one:
                c0, c1, c2 = col[y, x, 0], col[y, x, 1], col[y, x, 2]
            img[y, x, 0] += (c0 - img[y, x, 0]) * t
            img[y, x, 1] += (c1 - img[y, x, 1]) * t
            img[y, x, 2] += (c2 - img[y, x, 2]) * t


@njit(cache=True, fastmath=True)
def add(img, col, a):
    """screen: img = 1 - (1 - img) (1 - col a), in place"""
    one = col.shape[0] == 1 and col.shape[1] == 1
    c0, c1, c2 = col[0, 0, 0], col[0, 0, 1], col[0, 0, 2]
    for y in range(img.shape[0]):
        for x in range(img.shape[1]):
            t = a[y, x]
            if t <= 0:
                continue
            if t > 1:
                t = np.float32(1.0)
            if not one:
                c0, c1, c2 = col[y, x, 0], col[y, x, 1], col[y, x, 2]
            img[y, x, 0] += (1 - img[y, x, 0]) * c0 * t
            img[y, x, 1] += (1 - img[y, x, 1]) * c1 * t
            img[y, x, 2] += (1 - img[y, x, 2]) * c2 * t


@njit(cache=True, fastmath=True)
def mul(img, a, k):
    for y in range(img.shape[0]):
        for x in range(img.shape[1]):
            t = a[y, x]
            if t <= 0:
                continue
            f = 1 - (t if t < 1 else 1.0) * k
            img[y, x, 0] *= f
            img[y, x, 1] *= f
            img[y, x, 2] *= f


@njit(cache=True, fastmath=True)
def _window(m, lim):
    H, W = m.shape
    y0, y1, x0, x1 = H, -1, W, -1
    mx = np.float32(0)
    for y in range(H):
        for x in range(W):
            v = m[y, x]
            if v > lim:
                if y < y0:
                    y0 = y
                y1 = y
                if x < x0:
                    x0 = x
                if x > x1:
                    x1 = x
                if v > mx:
                    mx = v
    return y0, y1, x0, x1, mx


@njit(cache=True, fastmath=True)
def _under(v, sm, om, shadow, outline, o0, o1, o2):
    """cast shadow (cool, not grey) and contour below the piece"""
    for y in range(v.shape[0]):
        for x in range(v.shape[1]):
            if shadow > 0:
                s = sm[y, x]
                if s > 0.002:
                    s = (s if s < 1 else 1.0) * shadow
                    v[y, x, 0] *= max(0.0, 1 - 1.04 * s)
                    v[y, x, 1] *= 1 - s
                    v[y, x, 2] *= 1 - 0.86 * s
            if outline > 0:
                a = om[y, x] * 2.6
                if a > 0.002:
                    a = (a if a < 1 else 1.0) * outline
                    v[y, x, 0] += (o0 - v[y, x, 0]) * a
                    v[y, x, 1] += (o1 - v[y, x, 1]) * a
                    v[y, x, 2] += (o2 - v[y, x, 2]) * a


@njit(cache=True, fastmath=True)
def _flat(v, m, base, one, g0, g1, top, bot):
    h, w = m.shape
    b0, b1, b2 = base[0, 0, 0], base[0, 0, 1], base[0, 0, 2]
    for y in range(h):
        k = g0 + (g1 - g0) * min(1.0, max(0.0, (y - top) / max(1.0, bot - top)))
        for x in range(w):
            a = m[y, x]
            if a <= 0:
                continue
            a = min(a, np.float32(1))
            if not one:
                b0, b1, b2 = base[y, x, 0], base[y, x, 1], base[y, x, 2]
            v[y, x, 0] += (min(1.0, b0 * k) - v[y, x, 0]) * a
            v[y, x, 1] += (min(1.0, b1 * k) - v[y, x, 1]) * a
            v[y, x, 2] += (min(1.0, b2 * k) - v[y, x, 2]) * a


@njit(cache=True, fastmath=True)
def _lit(v, m, base, one, g0, g1, top, bot, gx, gy, lx, ly, lz, ambient, gloss):
    """the piece itself: key light, sky and bounce light, highlight"""
    h, w = m.shape
    b0, b1, b2 = base[0, 0, 0], base[0, 0, 1], base[0, 0, 2]
    S = (0.86, 0.98, 1.20)                           # light of the sky
    G = (1.02, 0.90, 0.76)                           # light thrown back by the ground
    K = (1.07, 1.00, 0.88)                           # the key light
    F = [1.0 / (ambient * 0.5 * (S[i] + G[i]) + (1 - ambient) * K[i]) for i in range(3)]      # a flat face keeps its colour
    hz = math.sqrt((1 + lz) / 2)
    hx, hy = lx / (2 * hz), ly / (2 * hz)
    p = 14 + 46 * min(1.0, gloss)
    hp = hz ** p
    for y in range(h):
        k = g0 + (g1 - g0) * min(1.0, max(0.0, (y - top) / max(1.0, bot - top)))
        for x in range(w):
            a = m[y, x]
            if a <= 0:
                continue
            a = min(a, np.float32(1))
            if not one:
                b0, b1, b2 = base[y, x, 0], base[y, x, 1], base[y, x, 2]
            dx, dy = gx[y, x], gy[y, x]
            nz = 1.0 / math.sqrt(dx * dx + dy * dy + 1)
            nx, ny = -dx * nz, -dy * nz
            f = (nx * lx + ny * ly + nz * lz) / lz
            d = min(2.0, max(0.0, f)) * (1 - ambient)
            up = 0.5 - 0.5 * ny
            c0 = b0 * k * (ambient * (G[0] + (S[0] - G[0]) * up) + K[0] * d) * F[0]
            c1 = b1 * k * (ambient * (G[1] + (S[1] - G[1]) * up) + K[1] * d) * F[1]
            c2 = b2 * k * (ambient * (G[2] + (S[2] - G[2]) * up) + K[2] * d) * F[2]
            if gloss > 0:
                nh = min(1.0, max(0.0, nx * hx + ny * hy + nz * hz))
                sp = max(0.0, nh ** p - hp) / (1 - hp)
                hl = min(1.0, max(0.0, f - 1)) ** 1.3
                q = gloss * (0.45 * hl + 0.75 * sp)
                c0 += q
                c1 += q * 0.98
                c2 += q * 0.92
                if gloss >= 0.45:                    # polished things mirror a little sky at the rim
                    q = 0.30 * gloss * (1 - nz) ** 2 * (1 - 0.5 * min(1.0, max(0.0, f)))
                    c0 += q * 0.55
                    c1 += q * 0.75
                    c2 += q
            v[y, x, 0] += (min(1.0, c0) - v[y, x, 0]) * a
            v[y, x, 1] += (min(1.0, c1) - v[y, x, 1]) * a
            v[y, x, 2] += (min(1.0, c2) - v[y, x, 2]) * a


@njit(cache=True, fastmath=True)
def _along(src, tx, ty, L, sig):
    """Smooths along the flow, but stops at colour edges (a bilateral line integral)."""
    H, W, C = src.shape
    out = np.zeros_like(src)
    k2 = 1.0 / (2 * sig * sig)
    for y in range(H):
        for x in range(W):
            c0, c1, c2 = src[y, x, 0], src[y, x, 1], src[y, x, 2]
            a0, a1, a2, n = c0, c1, c2, 1.0
            for s in (-1.0, 1.0):
                px, py = float(x), float(y)
                dx, dy = tx[y, x] * s, ty[y, x] * s
                for k in range(L):
                    px += dx
                    py += dy
                    if px < 0 or py < 0 or px > W - 1.001 or py > H - 1.001:
                        break
                    ix, iy = int(px), int(py)
                    fx, fy = px - ix, py - iy
                    a, b, cc, d = (1 - fx) * (1 - fy), fx * (1 - fy), (1 - fx) * fy, fx * fy
                    s0 = a * src[iy, ix, 0] + b * src[iy, ix + 1, 0] + cc * src[iy + 1, ix, 0] + d * src[iy + 1, ix + 1, 0]
                    s1 = a * src[iy, ix, 1] + b * src[iy, ix + 1, 1] + cc * src[iy + 1, ix, 1] + d * src[iy + 1, ix + 1, 1]
                    s2 = a * src[iy, ix, 2] + b * src[iy, ix + 1, 2] + cc * src[iy + 1, ix, 2] + d * src[iy + 1, ix + 1, 2]
                    e = (s0 - c0) ** 2 + (s1 - c1) ** 2 + (s2 - c2) ** 2
                    g = 1.0 / (1.0 + e * k2 + (e * k2) ** 2) * (1.0 - 0.6 * (k + 1) / L)
                    a0 += g * s0
                    a1 += g * s1
                    a2 += g * s2
                    n += g
                    ux, uy = tx[iy, ix], ty[iy, ix]
                    if ux * dx + uy * dy < 0:
                        ux, uy = -ux, -uy
                    dx, dy = ux, uy
            out[y, x, 0], out[y, x, 1], out[y, x, 2] = a0 / n, a1 / n, a2 / n
    return out


@njit(cache=True, fastmath=True)
def _strokes(out, hgt, ref, X, Y, th, HL, HW, col, off, tex, op, sig, bend):
    H, W, _ = out.shape
    R, C = tex.shape
    k2 = 1.0 / (2 * sig * sig)
    for i in range(X.shape[0]):
        ca, sa = math.cos(th[i]), math.sin(th[i])
        hl, hw = HL[i], HW[i]
        ex = abs(ca) * hl + abs(sa) * hw + 1 + abs(bend[i]) * hw
        ey = abs(sa) * hl + abs(ca) * hw + 1 + abs(bend[i]) * hw
        x0, x1 = max(0, int(X[i] - ex)), min(W, int(X[i] + ex) + 2)
        y0, y1 = max(0, int(Y[i] - ey)), min(H, int(Y[i] + ey) + 2)
        r0, c0 = off[i] // C, off[i] % C
        a0, a1, a2 = col[i, 0], col[i, 1], col[i, 2]
        for y in range(y0, y1):
            dy = y - Y[i]
            for x in range(x0, x1):
                dx = x - X[i]
                u = (dx * ca + dy * sa) / hl
                v = (-dx * sa + dy * ca) / hw + bend[i] * u * u
                au, av = abs(u), abs(v)
                if au >= 1 or av >= 1:
                    continue
                d0, d1, d2 = ref[y, x, 0] - a0, ref[y, x, 1] - a1, ref[y, x, 2] - a2
                q = (d0 * d0 + d1 * d1 + d2 * d2) * k2
                if q > 4.5:
                    continue
                t = tex[(r0 + int((v + 1) * hw * 1.6)) % R, (c0 + int((u + 1) * hl)) % C]
                e = (1 - au) * 3.2 - (1 - t) * 1.1                                    # ragged ends: some hairs lift off sooner
                if e <= 0:
                    continue
                a = min(1.0, e) * min(1.0, (1 - av) * 2.6) * op * math.exp(-q)
                s = 1 + 0.085 * (t - 0.5)
                out[y, x, 0] += (a0 * s - out[y, x, 0]) * a
                out[y, x, 1] += (a1 * s - out[y, x, 1]) * a
                out[y, x, 2] += (a2 * s - out[y, x, 2]) * a
                hgt[y, x] += (t * min(1.0, (1 - av) * 2.0) - hgt[y, x]) * a


@njit(cache=True, fastmath=True)
def _dabs(img, X, Y, L, B, ca, sa, col, op):
    """soft little ellipses (leaves, tufts, pebbles), painted in the given order"""
    H, W, _ = img.shape
    for i in range(X.shape[0]):
        r = max(L[i], B[i]) + 1.0
        x0, x1, y0, y1 = max(0, int(X[i] - r)), min(W - 1, int(X[i] + r) + 1), max(0, int(Y[i] - r)), min(H - 1, int(Y[i] + r) + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx, dy = x - X[i], y - Y[i]
                u, v = (dx * ca[i] + dy * sa[i]) / L[i], (-dx * sa[i] + dy * ca[i]) / B[i]
                q = u * u + v * v
                if q >= 1:
                    continue
                a = min(1.0, (1 - q) * 1.8) * op[i]
                for c in range(3):
                    img[y, x, c] += (col[i, c] - img[y, x, c]) * a


@njit(cache=True, fastmath=True)
def _rim(m, e):
    """e = distance (in pixels, 0 to about 1) of the centres of the outermost inside pixels from the true edge of the mask; -1 everywhere else."""
    H, W = m.shape
    n = 0
    for y in range(H):
        for x in range(W):
            e[y, x] = -1.0
            c = m[y, x]
            if c <= 0.5:
                continue
            l = m[y, x - 1] if x > 0 else c
            r = m[y, x + 1] if x < W - 1 else c
            u = m[y - 1, x] if y > 0 else c
            d = m[y + 1, x] if y < H - 1 else c
            if l > 0.5 and r > 0.5 and u > 0.5 and d > 0.5:
                continue
            y0, y1, x0, x1 = max(y - 1, 0), min(y + 1, H - 1), max(x - 1, 0), min(x + 1, W - 1)
            q0, q1, q2, q3 = m[y0, x0], m[y0, x1], m[y1, x0], m[y1, x1]
            gx = 2 * (r - l) + (q1 - q0) + (q3 - q2)
            gy = 2 * (d - u) + (q2 - q0) + (q3 - q1)
            g = math.sqrt(gx * gx + gy * gy)
            tx, ty = 9.0, 9.0
            if l <= 0.5:
                tx = (c - 0.5) / (c - l)
            if r <= 0.5:
                tx = min(tx, (c - 0.5) / (c - r))
            if u <= 0.5:
                ty = (c - 0.5) / (c - u)
            if d <= 0.5:
                ty = min(ty, (c - 0.5) / (c - d))
            if g > 1e-6:
                a = min(tx * abs(gx), ty * abs(gy)) / g if tx < 9.0 and ty < 9.0 else (tx * abs(gx) / g if tx < 9.0 else ty * abs(gy) / g)
            else:
                a = min(tx, ty)
            e[y, x] = a
            n += 1
    return n


@njit(cache=True, fastmath=True)
def _dist(m, lab, ys, xs, d0, out):
    """Distance of every inside pixel from the edge: over all outermost pixels k the least |pixel - k| + d0[k], in two passes over the picture.
    lab: the number of the outermost pixels at their places, -1 elsewhere."""
    H, W = m.shape
    big = np.float32(1e9)
    for y in range(H):
        for x in range(W):
            k = lab[y, x]
            out[y, x] = d0[k] if k >= 0 else (big if m[y, x] > 0.5 else 0.0)
    for go in range(2):
        s = 1 if go == 0 else -1
        for yy in range(H):
            y = yy if go == 0 else H - 1 - yy
            for part in range(2):
                q = s if part == 0 else -s
                for xx in range(W):
                    x = xx if q > 0 else W - 1 - xx
                    if m[y, x] <= 0.5:
                        continue
                    v, b = out[y, x], lab[y, x]
                    u = x - q
                    if 0 <= u < W:
                        k = lab[y, u]
                        if k >= 0 and k != b:
                            t = math.sqrt(float((y - ys[k]) ** 2 + (x - xs[k]) ** 2)) + d0[k]
                            if t < v:
                                v, b = t, k
                    if part == 0:
                        r = y - s
                        if 0 <= r < H:
                            for u in range(max(0, x - 1), min(W, x + 2)):
                                k = lab[r, u]
                                if k >= 0 and k != b:
                                    t = math.sqrt(float((y - ys[k]) ** 2 + (x - xs[k]) ** 2)) + d0[k]
                                    if t < v:
                                        v, b = t, k
                    out[y, x] = v
                    lab[y, x] = b
    top = np.float32(0.0)
    for y in range(H):
        for x in range(W):
            if out[y, x] >= big:
                out[y, x] = 0.0
            if out[y, x] > top:
                top = out[y, x]
    return top


@njit(cache=True, fastmath=True)
def _samp(t, u, v):
    """bilinear samples of the repeating texture t (size n x n) at (u, v), one tile = 1.0"""
    n = t.shape[0]
    H, W = u.shape
    out = np.empty((H, W), np.float32)
    for y in range(H):
        for x in range(W):
            a, b = u[y, x], v[y, x]
            a = (a - math.floor(a)) * n
            b = (b - math.floor(b)) * n
            i, j = int(a), int(b)
            fx, fy = a - i, b - j
            i, j = i % n, j % n
            i1, j1 = (i + 1) % n, (j + 1) % n
            out[y, x] = (t[j, i] * (1 - fx) + t[j, i1] * fx) * (1 - fy) + (t[j1, i] * (1 - fx) + t[j1, i1] * fx) * fy
    return out
