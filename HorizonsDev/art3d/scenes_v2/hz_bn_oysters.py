# -*- coding: utf-8 -*-
"""Oysters: a low shoal crusted with rough grey-brown shells and a few weathered stakes; in front of it three large open
oysters with mother-of-pearl inside and a pearl each, in clear turquoise shallows."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import extras as ex       # noqa: E402
import k_reef as kr       # noqa: E402
import k_sea as ks        # noqa: E402

NAME = 'hz_bn_oysters'
TERRAINS = ['coast', 'coast_tropical', 'coast_polar', 'lake_shore']
Z, UP = kr.Z, np.array([0.0, 0.0, 1.0])
# hinge x, y, half width, turn, lean back of the upper valve, corners, seed
OPEN = [(-21, -5, 18.5, 9, 15, 25, 1.0), (18, -23, 13.5, -9, 19, 20, 2.3), (45, -9, 10.0, -20, 17, 16, 4.1)]
BC, TILT, DEEP = 0.60, math.radians(8), 0.26         # middle of a valve, tilt and hollow of the lower one (half width = 1)
PEARL = (0.04, 0.80, 0.25)                           # across, from the hinge, radius
STAKES = [(-50, 17, 22, 5, 1), (-10, 36, 25, -4, 2), (20, 32, 28, 6, 3), (43, 24, 21, 8, 4)]


def outline(t, seed):
    """Edge of a valve: across, away from the hinge (0 .. 1.6); t = direction from its middle, 0 = the straight hinge."""
    r = (1 - 0.07 * np.cos(t) ** 2) * (1 + 0.028 * np.sin(3 * t + seed) + 0.020 * np.sin(5 * t + 2.1 * seed) + 0.012 * np.sin(11 * t))
    r = np.minimum(r, BC / np.maximum(np.cos(t), 1e-3))
    return r * np.sin(t), BC - r * np.cos(t)


def frames(x, y, R, turn, lean):
    """hinge, then (across, from the hinge, inwards) of the lower and of the upper valve."""
    t, e = math.radians(turn), math.radians(lean)
    m, E = np.array([math.sin(t), -math.cos(t), 0]), np.array([math.cos(t), math.sin(t), 0])
    h = np.array([x, y, Z + 0.8 + R * 0.365])
    return h, (E, math.cos(TILT) * m - math.sin(TILT) * UP, math.cos(TILT) * UP + math.sin(TILT) * m), (E, math.cos(e) * UP - math.sin(e) * m, math.cos(e) * m + math.sin(e) * UP)


def put(box, u, v):
    return np.stack([box[0] + (box[2] - box[0]) * u, box[1] + (box[3] - box[1]) * v], -1)


def valve(B, h, R, ax, box, rough, k, seed, deep):
    t = np.linspace(0, 2 * math.pi, k + 1)
    a, b = outline(t, seed)
    q = np.array([0.0, 0.50, 0.84, 1.0])[:, None]
    pa, pb = q * a, BC + q * (b - BC)
    pc = -deep * (1 - q * q) + 0.035 * q ** 8 * np.sin(6 * t + 3 * seed) * (0.5 - 0.5 * np.cos(t))
    P = h + R * (pa[..., None] * ax[0] + pb[..., None] * ax[1] + pc[..., None] * ax[2])
    N = kr.unit(ax[2] - 2 * deep * (pa[..., None] * ax[0] + (pb - BC)[..., None] * ax[1]))
    B.grid(P, np.full(P.shape, 1.24), put(box, (pa + 1.08) / 2.16, (pb + 0.04) / 1.70), N)
    # the rough outside
    q, c, v = ([1.02, 0.62], [-0.03, -deep - 0.10], [0.0, 0.8]) if deep == DEEP else ([1.02, 0.0], [-0.03, -deep - 0.25], [0.0, 1.0])
    q = np.array(q)[:, None]
    pa, pb = q * a, BC - 0.10 * (1 - q) + q * (b - BC)
    pc = np.array(c)[:, None] + 0 * a
    P2 = h + R * (pa[..., None] * ax[0] + pb[..., None] * ax[1] + pc[..., None] * ax[2])
    N2 = kr.unit(0.9 * (pa[..., None] * ax[0] + (pb - BC)[..., None] * ax[1]) - 0.5 * ax[2])
    B.grid(P2, np.full(P2.shape, 1.1), put(rough, np.broadcast_to(t / (2 * math.pi), pa.shape), np.broadcast_to(np.array(v)[:, None], pa.shape)), N2)
    return P[-1]


def nacre(n, seed, lower):
    """Inside of a valve: silver with a play of pink, green and blue, fine growth lines, dark flaky rim."""
    a, b = np.meshgrid(np.linspace(-1.08, 1.08, n), np.linspace(-0.04, 1.66, n))
    ang = np.arctan2(a, BC - b)
    q = np.hypot(a, b - BC) / np.hypot(*(np.array(outline(ang, seed)) - np.array([0.0, BC])[:, None, None]))
    t = np.linspace(2 * math.pi - 0.75, 0.75, 721)                       # the same measured from the middle of the hinge: growth starts there
    oa, ob = outline(t, seed)
    fan = np.arctan2(a, np.maximum(b, 0) + 0.04)
    g = np.hypot(a, b + 0.04) / np.interp(fan, np.arctan2(oa, ob + 0.04), np.hypot(oa, ob + 0.04))
    w = fbm(a, b, 2.2, 4, 5 + lower)
    ph = 1.5 * g + 0.28 * w + 0.07 * np.sin(5 * fan)
    c = ramp(np.clip(q + 0.07 * w, 0, 1), [(0.0, '#f4efea'), (0.45, '#f2eae6'), (0.64, '#e9dadd'), (0.75, '#ccd8d3'), (0.82, '#a3b7c3'), (0.88, '#746d8a')])
    c = c + 0.062 * np.cos(2 * math.pi * (ph[..., None] + np.array([0.0, 0.38, 0.70])))
    c = tint(c, 1 + 0.035 * np.sin(g * 64 + 5 * w) + 0.040 * np.sin(fan * 26 + 2 * w) * sstep(0.15, 0.6, g) + 0.04 * fbm(a, b, 9, 3, 7))
    c = c + (0.13 * np.exp(-((fan + 0.42 + 0.1 * w) / 0.13) ** 2) * sstep(0.95, 0.5, g) * sstep(0.1, 0.4, g))[..., None]
    c = tint(c, 1 - 0.50 * np.exp(-(np.maximum(b, 0) / 0.26) ** 2))      # deep between the valves
    if lower:
        c = c * np.array([0.82, 0.82, 0.87])
        px, py, r = PEARL
        u, v = -0.79 * (a - px) - 0.61 * (b - py), 0.61 * (a - px) - 0.79 * (b - py)
        c = lerp(c, c * np.array([0.42, 0.40, 0.52]), 0.85 * sstep(1.12, 0.72, np.hypot((u - 0.95 * r) / (1.45 * r), v / r)))
        c = lerp(c, c * 0.45, 0.8 * sstep(1.25, 0.55, np.hypot(a - px, b - py) / r))
    c = lerp(c, '#40342e', 0.9 * sstep(0.075, 0.03, b + 0.02 * w) * sstep(0.80, 0.70, np.abs(a)))
    e = q + 0.022 * fbm(np.cos(ang) * 4, np.sin(ang) * 4, 1.0, 4, 9) - 0.2 * sstep(0.12, 0.02, b)
    c = lerp(c, tint(lerp('#463645', '#5d6a5c', np.clip(0.5 + fbm(a, b, 5, 3, 10), 0, 1)), 1 + 0.25 * np.sin(q * 160)), 0.93 * sstep(0.855, 0.895, e))
    return np.clip(lerp(c, tint(lerp('#8d7b64', '#d5c8b0', np.clip(0.5 + 0.9 * fbm(np.cos(ang) * 9, np.sin(ang) * 9, 1.0, 3, 11), 0, 1)), 1.0), sstep(0.955, 0.975, e)), 0, 1)


def pearl_picture(n=128):
    x, y = np.meshgrid(np.linspace(-1.1, 1.1, n), np.linspace(1.1, -1.1, n))
    r = np.hypot(x, y)
    k = np.minimum(1.0, 0.995 / np.maximum(r, 1e-6))
    x, y = x * k, y * k
    z = np.sqrt(np.clip(1 - x * x - y * y, 0, 1))
    N = x[..., None] * np.array([1.0, 0, 0]) + y[..., None] * np.array([0, kr.VIEW[2], -kr.VIEW[1]]) + z[..., None] * kr.VIEW
    d = np.clip((N @ SUN + 0.35) / 1.35, 0, 1)
    c = lerp('#6f6784', '#f3e9e2', d ** 1.1)
    c = c + 0.05 * np.cos(2 * math.pi * (1.1 * r[..., None] + np.array([0.0, 0.36, 0.68]))) * sstep(0.2, 0.9, r)[..., None]
    c = c + (0.26 * sstep(0.1, -0.9, N[..., 2]))[..., None] * C('#f6d5d2')
    h = kr.unit(SUN + kr.VIEW)
    return np.clip(c + (0.9 * np.clip(N @ h, 0, 1) ** 70 + 0.12 * np.clip(N @ h, 0, 1) ** 8)[..., None], 0, 1)


def pearl(B, c, r, box, k=13):
    a = np.linspace(0, 2 * math.pi, k + 1)
    e = np.radians([0, 40, 72, 98])[:, None]
    x, y, z = np.sin(e) * np.cos(a), np.sin(e) * np.sin(a), np.cos(e) * np.ones_like(a)
    N = x[..., None] * np.array([1.0, 0, 0]) + y[..., None] * np.array([0, kr.VIEW[2], -kr.VIEW[1]]) + z[..., None] * kr.VIEW
    s = np.where(e > math.pi / 2, 1.0, np.sin(e))
    B.grid(c + r * N, np.ones(N.shape), put(box, 0.5 + s * np.cos(a) / 2.2, 0.5 - s * np.sin(a) / 2.2), N)
    B.glow.append(len(B.V) - 1)


def shells(L, H, spots, seed, thick=0.085):
    """Rough oysters over each other like scales on the ground H; spots = x, y, direction of the lip, length, tilt.
    Returns height, colour, cover (0..1)."""
    rng, H = np.random.default_rng(seed), H.copy()
    out, cov, dx, m = np.zeros(H.shape + (3,)), np.zeros(H.shape), L.dx, L.n
    pal = [C(c) for c in ('#a89a84', '#8b8070', '#b9ac94', '#978e7a', '#7d7468', '#b0a592')]
    for x, y, ang, ln, tilt in spots:
        w = int(0.62 * ln / dx) + 2
        j, i = int((x + L.size / 2) / dx), int((L.size / 2 - y) / dx)
        s = (slice(max(i - w, 0), min(i + w, m)), slice(max(j - w, 0), min(j + w, m)))
        p, q = L.X[s] - x, L.Y[s] - y
        if p.shape[0] < 3 or p.shape[1] < 3:
            continue
        ca, sa = math.cos(ang), math.sin(ang)
        u, v = (ca * p + sa * q) / ln, (-sa * p + ca * q) / ln
        th, f = np.arctan2(v, u), rng.uniform(0, 6.28, 4)
        d = np.hypot(u / 0.5, v / (0.36 + 0.13 * u)) / (1 + 0.07 * np.sin(3 * th + f[0]) + 0.05 * np.sin(5 * th + f[1]) + 0.03 * np.sin(11 * th + f[2]))
        k = d < 1
        if not k.any():
            continue
        lay = np.mod(np.hypot(u + 0.45, 0.9 * v) * 5.5 + 0.10 * np.sin(4 * th + f[3]), 1.0)                    # sheets of growth
        top = np.median(H[s][k]) + ln * (thick * np.sqrt(np.clip(1 - d * d, 0, 1)) + thick * 0.5 + tilt * u) + 0.028 * ln * (1 - lay)
        k = k & (top > H[s])
        c = pal[rng.integers(0, 6)] * rng.uniform(0.84, 1.16) * np.array([(1.06, 0.98, 0.88), (0.94, 1.0, 0.93), (1.04, 0.95, 0.99), (1.0, 1.0, 1.0)][rng.integers(0, 4)])
        c = lerp(np.broadcast_to(c, p.shape + (3,)), '#f0e9da', np.clip(0.85 * sstep(0.60, 0.95, d) * sstep(-0.25, 0.2, u) + 0.22 * sstep(0.6, 1.0, lay), 0, 1))
        c = lerp(c, '#574c55', 0.38 * sstep(0.35, 0.9, np.sin(7 * th + f[1])) * sstep(0.25, 0.7, d))
        H[s] = np.where(k, top, H[s])
        out[s] = np.where(k[..., None], c, out[s])
        cov[s] = np.where(k, 1.0, cov[s])
    return H, out, cov


def loose(B, x, y, z, ang, ln, lean, box, seed):
    """One closed oyster as a small body: seven corners and a raised middle."""
    rng = np.random.default_rng(seed)
    a = np.linspace(0, 2 * math.pi, 8)
    r = np.r_[rng.uniform(0.88, 1.10, 7), 0]
    r[-1] = r[0]
    u, v = 0.5 * np.cos(a) * r, 0.36 * np.sin(a) * r * (1 + 0.3 * np.cos(a))
    E, F = np.array([math.cos(ang), math.sin(ang), 0]), np.array([-math.sin(ang), math.cos(ang), 0])
    T = math.cos(lean) * E + math.sin(lean) * UP
    K = np.cross(T, F)
    P = np.array([x, y, z]) + ln * (np.array([0.0, 1.0])[:, None, None] * (u[:, None] * T + v[:, None] * F) + np.array([0.20, 0.0])[:, None, None] * K - np.array([0.10, 0.0])[:, None, None] * T)
    N = np.stack([np.tile(K, (8, 1)), kr.unit(0.75 * (u[:, None] * T + v[:, None] * F) * 2 + 0.55 * K)])
    uv = np.stack([put(box, np.full(8, 0.40), np.full(8, 0.5)), put(box, 0.5 + u * 0.92, 0.5 - v * 0.92)])
    B.grid(P, np.full(P.shape, rng.uniform(0.95, 1.25)), uv, N, balls=0.16 * ln)


def boxed(B, box):
    uv = B.UV[-1]
    lo, hi = uv.min(0), uv.max(0)
    q = (uv - lo) / np.maximum(hi - lo, 1e-6)
    B.UV[-1] = put(box, q[:, 0], 1 - q[:, 1])


def atlas():
    A = ex.Atlas(256, 3)
    low, up = A.add(nacre(256, OPEN[0][6], 1), 128, 128, False), A.add(nacre(256, OPEN[0][6], 0), 128, 128, False)
    y, x = np.mgrid[0:96, 0:512].astype(float)
    n = np.pad(fbm(np.cos(x / 512 * 2 * math.pi) * 6, np.sin(x / 512 * 2 * math.pi) * 6 + y / 60.0, 1.0, 5, 3), 0)
    lay = np.mod(y / 96 * 5 + 0.8 * n, 1.0)
    r = tint(lerp('#5d5247', '#b5a68e', np.clip(0.35 + 0.8 * n + 0.5 * lay, 0, 1)), 1 - 0.45 * sstep(0.16, 0.0, lay))
    rough = A.add(np.clip(lerp(r, '#6d7550', 0.35 * sstep(0.1, 0.5, n)), 0, 1), 256, 40, True)
    P = kr.plain(192, 12.0, 6)
    H, c, k = shells(P, np.zeros(P.X.shape), [(0.0, 0.0, 0.0, 10.8, 0.0)], 4, 0.12)
    c = lerp(c, c.mean(-1, keepdims=True) * np.array([1.05, 1.0, 0.91]), 0.8)
    lit = np.clip(normals(ndi.gaussian_filter(H, 3.0), P.dx) @ SUN / SUN[2], 0.74, 1.22)
    i = ndi.distance_transform_edt(k < 0.5, return_distances=False, return_indices=True)
    one = A.add(np.clip(tint(c, lit)[tuple(i)], 0, 1), 88, 88, False)
    ball = A.add(pearl_picture(), 84, 84, False)
    y, x = np.mgrid[0:160, 0:96].astype(float)
    g = fbm(x / 5.0, y / 70.0, 1.0, 5, 8)
    w = tint(lerp('#574737', '#a8967c', np.clip(0.5 + 0.9 * g, 0, 1)), 1 - 0.55 * sstep(0.10, 0.0, np.abs(fbm(x / 9.0, y / 90.0, 1.0, 3, 9))))
    wood = A.add(np.clip(w, 0, 1), 60, 84, False)
    return A.image(), low, up, rough, one, ball, wood


def build(n=768):
    L = kr.plain(n, 134, 31)
    X, Y, dx = L.X, L.Y, L.dx
    rng = np.random.default_rng(5)
    a = np.arctan2(Y + 5, X)
    ins = (1 + 0.14 * fbm(np.cos(a) * 1.5, np.sin(a) * 1.5, 1.0, 4, 2) - np.hypot(X / 67.0, (Y + 5) / 55.0)) * 54 + 3.0 * L.noise(9, 4, 1)
    # ---- the shoal: a few low mounds
    M = np.full(X.shape, -1.0)
    for x, y, rx, ry, h in [(-40, 19, 22, 15, 5.6), (-7, 30, 26, 16, 7.0), (25, 25, 24, 16, 6.6), (47, 14, 13, 11, 4.4), (-57, 2, 8, 7, 3.0), (9, 5, 8, 6, 2.8)]:
        r = np.hypot((X - x) / rx, (Y - y) / ry) + 0.16 * L.noise(14, 4, 3)
        M = smax(M, h * (1 - r * r) * 0.9, 1.5)
    M = M + 1.0 * L.noise(9, 4, 4) - 0.6
    base = np.maximum(Z, Z + M)
    # ---- oysters all over it
    spots = []
    for x, y in ex.scatter(L, M > 0.2, 5.2, 7) if hasattr(ex, 'scatter') else [(x, y) for x, y in rng.uniform((-64, -4), (64, 46), (900, 2))]:
        i, j = int((L.size / 2 - y) / dx), int((x + L.size / 2) / dx)
        if M[i, j] > 0.2:
            spots.append((x, y, rng.uniform(0, 6.28), rng.uniform(6.5, 11.5), rng.uniform(-0.05, 0.14)))
    spots = [spots[i] for i in rng.permutation(len(spots))[:260]]
    H, sc_, cov = shells(L, base, spots, 8)
    dry = (M > 0.0) | ((cov > 0) & (H > Z + 0.5) & (M > -0.8))
    H = np.where(dry, np.maximum(H, Z), Z)
    soft = np.where(dry, np.maximum(ndi.gaussian_filter(H, 1.3 / dx), Z), Z)
    L.H, L.D = soft, 0.60 * (H - soft)
    # ---- bodies
    img, low, up, rough, one, ball, wood = atlas()
    B = kr.Bodies()
    B.glow, feet = [], []
    for x, y, R, turn, lean, k, seed in OPEN:
        h, lo, hi = frames(x, y, R, turn, lean)
        rim = valve(B, h, R, lo, low, rough, k, OPEN[0][6], DEEP)
        valve(B, h, R, hi, up, rough, k, OPEN[0][6], 0.20)
        c = h + R * (PEARL[0] * lo[0] + PEARL[1] * lo[1] - (DEEP - 0.02) * lo[2])
        pearl(B, c + 0.97 * R * PEARL[2] * lo[2], R * PEARL[2], ball)
        mid = h + R * BC * lo[1]
        feet.append((mid + 0.66 * (rim - mid))[:, :2])
    for x, y, tall, tip, seed in STAKES:
        i, j = int((L.size / 2 - y) / dx), int((x + L.size / 2) / dx)
        g = float(soft[i, j])
        e = math.radians(tip)
        top = np.array([math.sin(e), 0.10, math.cos(e)])
        p0 = np.array([x, y, g])
        B.tube([p0 - 2 * top, p0 + 0.5 * tall * top, p0 + tall * top], [2.0, 1.8, 1.7], (1.25, 1.2, 1.15), cap=False)
        boxed(B, wood)
        t = np.linspace(0, 2 * math.pi, 8)
        ring = p0 + tall * top + 1.75 * np.stack([np.cos(t), np.sin(t), -0.09 * np.sin(t)], 1)
        B.grid(np.stack([np.tile(p0 + tall * top, (8, 1)), ring]), np.full((2, 8, 3), 1.7), np.full((2, 8, 2), 0.0) + [(wood[0] + wood[2]) / 2, (wood[1] + wood[3]) / 2], np.tile(UP, (2, 8, 1)))
        B.tube([p0 - 2 * top, p0 + 0.14 * tall * top, p0 + 0.32 * tall * top], [3.6, 3.1, 2.1], (1.2, 1.2, 1.2), cap=True)
        boxed(B, (rough[0] + 0.2 * seed * 0.8, rough[1], rough[0] + 0.2 * seed * 0.8 + 0.18, rough[3]))
        for q in range(4):
            t = 2.4 * q + seed
            r = 3.0 - 0.35 * q
            o = p0 + (0.05 + 0.09 * q) * tall * top + np.array([r * math.sin(t), -abs(r * math.cos(t)) * 0.9, 0])
            loose(B, o[0], o[1], o[2], math.atan2(o[1] - y, o[0] - x), rng.uniform(5.5, 7.5), 0.75, one, 10 * seed + q)
    for q in range(21):
        for _ in range(60):
            x, y = rng.uniform(-60, 60), rng.uniform(0, 42)
            i, j = int((L.size / 2 - y) / dx), int((x + L.size / 2) / dx)
            if M[i, j] > 1.2:
                break
        loose(B, x, y, float(H[i, j]) + 0.4, rng.uniform(0, 6.28), rng.uniform(7, 11), rng.uniform(0.1, 0.7), one, 200 + q)
    B.light(deep=0.8)
    for i in B.glow:
        k = sum(len(v) for v in B.V[:i])
        B.lit[k:k + len(B.V[i])] = 1.0
    # ---- the bottom under the water
    feet = kr.paint(L, feet, 3) > 0.5
    off = ndi.distance_transform_edt(~(dry | feet)) * dx
    depth = np.clip((off - 1.0) / 34.0, 0, 1) ** 0.85 + 0.10 * L.noise(12, 4, 9)
    sand = tint(lerp('#cfc5a4', '#ede4c8', np.clip(0.5 + L.noise(10, 4, 10), 0, 1)), 1 + 0.12 * L.photo('sand', 24))
    lying = [(x, y, rng.uniform(0, 6.28), rng.uniform(6, 10), 0.0) for x, y in rng.uniform((-60, -50), (60, 6), (75, 2)) if L.noise(18, 3, 12)[int((67 - y) / dx), int((x + 67) / dx)] > -0.05]
    _, lc, lk = shells(L, np.zeros(X.shape), lying, 9)
    edge = np.clip(0.75 + 0.35 * ndi.gaussian_filter(lk, 1.0 / dx) + 0.6 * (lk - ndi.gaussian_filter(lk, 0.7 / dx)), 0, 1.3)
    bottom = lerp(sand, lerp(lc, '#c9bda4', 0.25), 0.9 * lk) * np.where(lk > 0, 1.0, np.clip(1.35 - 0.8 * ndi.gaussian_filter(lk, 0.9 / dx) - 0.35, 0, 1))[..., None]
    bottom = np.clip(tint(bottom, np.where(lk > 0, edge, 1.0)), 0, 1)
    bottom = lerp(bottom, '#4e6b43', 0.55 * sstep(0.08, 0.30, L.noise(11, 4, 13)) * (1 - lk))
    sea = kr.shallows(L, depth, bottom, seed=5)
    mc, ma = B.mirror(L)
    sea = lerp(sea, sea * 0.35 + mc * 0.62, 0.50 * L.blur(ma, 0.5) * np.clip(1 + 0.6 * fbm(X * 0.6, Y * 2.0, 1 / 2.6, 3, 14), 0, 1.4))
    sh = B.shadow(L)
    sea = sea * (1 - 0.45 * sh)[..., None]
    sea = lerp(sea, '#f6fffc', 0.92 * kr.foam(L, dry | feet, 0.85, 1))
    # ---- the shoal's colours
    rock = tint(lerp('#4f493f', '#7d7463', np.clip(0.5 + L.noise(5, 4, 15), 0, 1)), 1 + 0.25 * L.photo('pebble', 20))
    rock = lerp(rock, sc_, cov)
    rock = lerp(rock, '#66713f', 0.40 * sstep(0.10, 0.35, L.noise(8, 4, 16)) * sstep(5.5, 2.5, H - Z))
    rock = lerp(rock, rock * np.array([0.52, 0.55, 0.52]), sstep(1.6, 0.4, H - Z))
    rock = rock * (1 - 0.55 * sh)[..., None] * (1 - 0.30 * B.contact(L))[..., None]
    col = np.where(dry[..., None], rock, sea)
    L.alpha = np.maximum(sstep(0, 17, ins), dry * 1.0)
    parts, tex = L.finish(NAME, col, nvert=250, vweight=1 + 1.5 * dry, ambient=0.66, ao_strength=0.5, ao_radius=5, sharpen=0.45, fit_sigma=0.5)
    parts.append(B.part('shells', NAME + '_b.dds', emissive=(0.05, 0.05, 0.05)))
    tex[NAME + '_b.dds'] = (img, 'dxt1')
    return ks.lift(parts, tex, n, TERRAINS[0])


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
