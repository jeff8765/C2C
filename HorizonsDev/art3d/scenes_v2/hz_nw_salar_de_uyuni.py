# -*- coding: utf-8 -*-
"""Salar de Uyuni: a blinding white salt plain broken into hexagons with raised edges, a film of water that mirrors sky and
clouds, and the brown rock island Incahuasi with its tall candle cacti."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import k_water as kw      # noqa: E402

NAME = 'hz_nw_salar_de_uyuni'
TERRAINS = ['salt_flats', 'desert']
IX, IY, IA, IB, IH = -26.0, 23.0, 32.0, 24.0, 19.0                          # the island: middle, half axes, height
FLAT = 2.0
UP = np.array([0.0, 0.0, 1.0])


def honeycomb(X, Y, size, jitter, turn, seed):
    """Slightly irregular honeycomb: distance to the border of the cell (units), number of the cell."""
    from scipy.spatial import cKDTree
    rng = np.random.default_rng(seed)
    k = int(100 / size) + 3
    j, i = np.meshgrid(np.arange(-k, k + 1), np.arange(-k - 2, k + 3))
    P = np.stack([(j + 0.5 * (i % 2)).ravel() * size, i.ravel() * size * math.sqrt(3) / 2], 1).astype(float)
    P = P + jitter * size * (rng.random(P.shape) - 0.5)
    c, s = math.cos(turn), math.sin(turn)
    P = P @ np.array([[c, s], [-s, c]])
    d, q = cKDTree(P).query(np.stack([X.ravel(), Y.ravel()], 1), k=4)
    e = [(d[:, m] ** 2 - d[:, 0] ** 2) / (2 * np.linalg.norm(P[q[:, 0]] - P[q[:, m]], axis=1)) for m in (1, 2, 3)]
    return np.min(e, 0).reshape(X.shape), q[:, 0].reshape(X.shape), rng.random(len(P))


def column(path, r, seg, v0=1.0, v1=0.0):
    """Ribbed cactus stem along path; its rings always start in the east, so one lit picture fits every stem."""
    P = np.asarray(path, np.float64)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    V, UV, F = [], [], []
    ln = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    for k in range(len(P)):
        a = np.array([1.0, 0, 0]) - T[k] * T[k][0]
        a /= max(np.linalg.norm(a), 1e-6)
        b = np.cross(T[k], a)
        for j in range(seg + 1):
            t = 2 * math.pi * j / seg
            V.append(P[k] + r[k] * (math.cos(t) * a + math.sin(t) * b))
            UV.append((j / seg, v0 + (v1 - v0) * ln[k] / ln[-1]))
    for k in range(len(P) - 1):
        for j in range(seg):
            p, q = k * (seg + 1) + j, (k + 1) * (seg + 1) + j
            if r[k] > 0:
                F.append((p, p + 1, q + 1) if r[k + 1] <= 0 else (p, p + 1, q))
            if r[k + 1] > 0:
                F.append((p + 1, q + 1, q))
    return mk.Mesh(np.array(V), np.array(F), np.array(UV), np.tile(UP, (len(V), 1)))


def cactus_skin(n=256):
    """Lit skin of a stem: u round it (0 = east, anticlockwise), v = 1 at the foot."""
    v, u = (np.mgrid[0:n, 0:n] + 0.5) / n
    a = u * 2 * math.pi
    rib = np.cos(a * 13)
    az = a + 0.55 * np.sin(a * 13)                                           # ribs turn the surface to and fro
    N = np.stack([np.cos(az) * 0.97, np.sin(az) * 0.97, np.full_like(a, 0.24)], -1)
    cap = sstep(0.09, 0.0, v)[..., None]
    N = N * (1 - cap) + np.array([0, 0, 1.0]) * cap
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    lit = 0.46 * (0.65 + 0.35 * rib)[..., None] * np.array([0.84, 0.97, 1.16]) + (1.05 * np.clip(N @ SUN, 0, 1))[..., None] * np.array([1.05, 1.0, 0.9])
    tone = fbm(np.cos(a) * 1.5, v * 9.0 + 3 * np.sin(a), 1.0, 4, 3)
    col = lerp(np.broadcast_to(C('#5d6b3c'), (n, n, 3)), '#857f4b', np.clip(0.4 + 0.9 * tone, 0, 1))
    spine = sstep(0.35, 0.95, rib) * (0.55 + 0.45 * np.sin(v * 2 * math.pi * 34 + 1.5 * np.sin(a * 13)))
    col = lerp(col, '#e2cf96', 0.62 * np.clip(spine, 0, 1))
    col = lerp(col, '#7a6a48', 0.55 * sstep(0.86, 1.0, v))                      # corky foot
    return np.clip(col * lit, 0, 1)


def cacti(L, spots):
    rng = np.random.default_rng(8)
    ms = []
    z = ndi.gaussian_filter(L.H, 0.8 / L.dx)

    def ground(x, y):
        return z[min(max(int((90 - y) / L.dx), 0), L.n - 1), min(max(int((x + 90) / L.dx), 0), L.n - 1)]
    for x, y, h, arms in spots:
        g, r = ground(x, y) - 1.0, 0.70 + 0.030 * h
        b = rng.normal(0, 0.025, 2) * h
        path = [(x, y, g), (x + 0.4 * b[0], y + 0.4 * b[1], g + 0.5 * h), (x + b[0], y + b[1], g + 0.93 * h), (x + b[0], y + b[1], g + h)]
        ms.append(column(path, [0.95 * r, 1.05 * r, 0.80 * r, 0.0], 8))
        a0 = rng.random() * 2 * math.pi
        for k in range(arms):
            a, s, t = a0 + k * 2.3 + rng.normal(0, 0.3), 0.30 + 0.16 * rng.random(), 0.30 + 0.22 * rng.random()
            ex_, ey_, o = math.cos(a), math.sin(a), 2.2 * r
            p = np.array([x + 0.6 * b[0] * s, y + 0.6 * b[1] * s, g + s * h])
            path = [p, p + [0.75 * o * ex_, 0.75 * o * ey_, 0.35 * r], p + [o * ex_, o * ey_, 1.7 * r], p + [o * ex_, o * ey_, 0.9 * t * h + r], p + [o * ex_, o * ey_, t * h + 1.6 * r]]
            ms.append(column(path, [0.55 * r, 0.74 * r, 0.78 * r, 0.66 * r, 0.0], 6))
    return mk.merge(ms)


def places(L, H0, n=36):
    """Where the cacti stand: apart from each other, thick on the crown, some on the slopes, more towards the camera."""
    rng = np.random.default_rng(21)
    out = []
    for k in range(4000):
        t, q = rng.random() * 2 * math.pi, math.sqrt(rng.random()) * 0.88
        x, y = IX + IA * q * math.cos(t), IY + IB * q * math.sin(t)
        if rng.random() > 0.55 + 0.45 * (1 - q) - 0.25 * (math.sin(t) > 0.3) * q:
            continue
        if all((x - a) ** 2 + (1.5 * (y - b)) ** 2 > 4.9 ** 2 for a, b, _, _ in out):
            out.append((x, y, 6.5 + 8.5 * rng.random() ** 1.4, int(rng.choice([0, 0, 0, 1, 2, 3]))))
        if len(out) == n:
            break
    return sorted(out, key=lambda s: -s[1])


def sky(X, Y):
    """The sky in the mirror: deep blue towards the camera, paler far away, fair-weather clouds upside down."""
    y = Y / 90.0
    c = ramp(np.clip(0.5 + 0.55 * y, 0, 1), [(0.0, '#2f6cb8'), (0.5, '#4c8bd0'), (1.0, '#8fbce2')])
    wx, wy = warp(X, Y, 5.0, 1 / 22.0, 51, 4)
    d = fbm(wx + 14, wy * 1.45 + 9, 1 / 38.0, 6, 52, 0.52) + 0.22 * billow(wx, wy * 1.3, 1 / 12.0, 5, 53)
    m = sstep(0.10, 0.30, d)
    up = kw.blur(d, 6) - kw.blur(np.roll(d, -10, 0), 6)
    cl = lerp('#b9cbe0', '#ffffff', np.clip(0.62 + 5.0 * up + 0.9 * (d - 0.25), 0, 1))
    return lerp(c, cl, 0.96 * m), m


def build(n=768):
    L = Land(n, 180, 31)
    X, Y = L.X, L.Y
    ins = np.minimum(L.outline(80, 0.13, 1 / 40.0) + 6 * L.noise(17, 4, 33), 88 - L.R)
    # ---- the plain
    hx, hy = X + 0.9 * fbm(X, Y, 1 / 7.0, 4, 1) * 2, Y + 0.9 * fbm(X, Y, 1 / 7.0, 4, 2) * 2
    e, cid, rnd = honeycomb(hx, hy, 15.0, 0.34, 0.21, 5)
    e2, _, _ = honeycomb(hx + 40, hy + 7, 5.2, 0.62, 0.9, 6)
    along = 0.5 + 0.9 * L.noise(9, 4, 3)
    ridge_ = np.clip(0.30 + 1.1 * along, 0.12, 1.3) * np.exp(-(e / (0.72 + 0.30 * along)) ** 2)
    ridge_ = ridge_ * (1 + 0.30 * fbm(X, Y, 1 / 2.6, 3, 4))
    fine = 0.14 * np.exp(-(e2 / 0.35) ** 2) * sstep(-0.1, 0.3, L.noise(30, 3, 5))
    grit = 0.10 * fbm(X, Y, 1 / 1.7, 4, 6)
    relief_ = 0.80 * ridge_ + fine + grit
    # ---- the island: a hump of old coral rock in steps, knobbly
    wx, wy = warp(X, Y, 5.0, 1 / 17.0, 7, 4)
    q = np.hypot((wx - IX) / IA, (wy - IY) / IB) * (1 + 0.10 * L.noise(26, 3, 7))
    q2 = np.hypot((X - IX - 24) / 11.0, (Y - IY + 9) / 7.5) * (1 + 0.16 * L.noise(12, 3, 17))                 # a spur in the south-east
    dome = IH * np.clip(1 - np.clip(q, 0, 1) ** 1.75, 0, 1) ** 0.95 + 4.0 * L.noise(17, 5, 8) * sstep(1.0, 0.5, q)
    dome = np.maximum(dome, 7.5 * np.clip(1 - np.clip(q2, 0, 1) ** 1.7, 0, 1) ** 0.95)
    on = np.maximum(sstep(1.0, 0.95, q), sstep(1.0, 0.92, q2))
    st = dome / 3.6 + 0.35 * L.noise(14, 3, 9)
    steps = (np.floor(st) + sstep(0.30, 0.85, st - np.floor(st)) - 0.35 * L.noise(14, 3, 9)) * 3.6
    isl = lerp(dome, steps, 0.40) + 1.0 * (L.ridges(8, 4, 10) - 0.45)
    b, bc, bid = L.bumps(0.55 * on * sstep(0.4, 2.0, dome), 2.9, 1.35, 1.7, 3, 1.0, 'dome', 0.5)               # boulders
    H = FLAT + 0.5 * L.noise(40, 3, 11) + on * np.maximum(isl, 0)
    L.H = H
    L.foot(ins, 27, top=2.0, low=0.3, rise=0.4, round_=2.0, curve=0.03)          # a flat crust: it fades out above the ground, no slope at its rim
    L.alpha = L.alpha * sstep(-2.0, 9.0, ins)
    level = np.clip(H - L.H, 0, 30)                                             # the light sees the plain run on level: no bevel at the rim
    # ---- the film of water in the south-east: it creeps in between the ridges
    s = (0.66 * (X - 2) - 0.50 * (Y + 10)) / 30.0 + 0.50 * L.noise(52, 3, 12) + 0.14 * L.noise(15, 4, 13) - 0.06
    s = s - 2.2 * sstep(23, 10, ins) - 0.8 * on - 0.25 * sstep(1.45, 1.0, q)
    film = 1.75 * np.clip(s, -1, 1) - relief_ * 1.05 - 0.10 * rnd[cid]
    wet = sstep(-0.42, 0.02, film)                                              # damp, grey salt at the shore
    water = sstep(0.0, 0.10, film)
    deep = sstep(0.05, 0.75, film)
    L.D = relief_ * (1 - water) * (1 - on) * sstep(2, 20, ins) + on * b + level
    # ---- colours
    white = tint(np.broadcast_to(C('#f8f7f4'), X.shape + (3,)), 1.03 + 0.05 * L.photo('salt', 26) + 0.04 * L.photo('frost', 18, 1) + 0.035 * (rnd[cid] - 0.5) + 0.03 * L.noise(30, 4, 14))
    dirt = np.exp(-((e - 1.2) / 1.1) ** 2) * np.clip(0.55 + 0.8 * L.noise(14, 4, 15), 0, 1)
    white = lerp(white, '#c9bda9', 0.40 * dirt)
    white = lerp(white, '#ffffff', 0.7 * np.clip(ridge_ * 1.2, 0, 1))
    white = lerp(white, '#d3c5ad', 0.42 * sstep(26, 2, ins + 6 * L.noise(12, 4, 16)))
    sk, cloud = sky(X, Y)
    damp = lerp('#c9cdd0', '#aab9c8', deep)
    col = lerp(white, tint(damp, 1 + 0.03 * L.photo('salt', 26)), 0.85 * wet)
    col = lerp(col, sk, water * (0.80 + 0.18 * deep))
    rock = lerp('#cfa97b', '#9d7c5a', np.clip(0.5 + 0.9 * L.noise(11, 5, 18), 0, 1))
    rock = tint(rock, 1.04 + 0.30 * L.photo('crag', 26) + 0.20 * L.photo('pebble', 20, 2))
    N = normals(L.H, L.dx, 0.6)
    scrub = tint(lerp('#8f8f55', '#b3a566', 0.5 + L.noise(8, 4, 19)), 1 + 0.2 * L.photo('scrub', 24))
    rock = lerp(rock, scrub, 0.75 * sstep(0.60, 0.82, N[..., 2]) * sstep(-0.18, 0.15, L.noise(9, 5, 20)))
    rock = lerp(rock, tint('#b8986f', 1 + 0.3 * (bid - 0.5)), 0.7 * bc)
    rock = lerp(rock, '#ded5c4', 0.75 * sstep(1.4, 0.0, L.H - FLAT - 0.5 * L.noise(5, 3, 21)))                    # salt spray at its foot
    col = lerp(col, rock, on * sstep(0.1, 0.7, L.H - FLAT))
    spots = places(L, H)
    sh = np.zeros(X.shape)
    k = 1.0 / SUN[2]
    for x, y, h, arms in spots:
        dx, dy = X - x, Y - y
        t, w = (dx * -SUN[0] + dy * -SUN[1]) / math.hypot(SUN[0], SUN[1]), np.abs(dx * SUN[1] - dy * SUN[0]) / math.hypot(SUN[0], SUN[1])
        sh = np.maximum(sh, sstep(-0.6, 0.4, t) * sstep(h * 0.95, h * 0.6, t) * sstep((1.4 + 0.5 * arms) + 0.05 * t, 0.5, w))
    col = tint(col, 1 - 0.50 * sh)
    parts, tex = L.finish(NAME, col, nvert=1750, vweight=1 + 1.6 * on, ambient=0.50, ao_strength=0.8, sharpen=0.45, elevation=36, uvwarp=0.25)
    parts.append(nifkit.Part('cacti', cacti(L, spots), NAME + '_b.dds'))
    tex[NAME + '_b.dds'] = (cactus_skin(), 'dxt1')
    return parts, tex


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
