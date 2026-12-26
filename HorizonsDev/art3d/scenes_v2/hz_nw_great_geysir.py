# -*- coding: utf-8 -*-
"""Great Geysir, Haukadalur: a low wide dome of pale sinter in scalloped steps with a deep blue pool, milky run-off with
orange, rust and green mats, and its neighbour Strokkur in full eruption; dark lava gravel and moss all round."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import k_water as kw      # noqa: E402
from scipy.interpolate import splprep, splev  # noqa: E402

NAME = 'hz_nw_great_geysir'
TERRAINS = ['tundra', 'taiga', 'permafrost', 'rocky']
POOL = (-19.0, -4.0, 17.0, 12.5)                                            # the Great Geysir: middle, half axes
BLESI = (8.0, -21.0, 8.5, 6.0)                                              # its milky neighbour
STROKKUR = (27.0, 20.0, 5.0, 3.9)
RUNS = [([(-25, -15), (-33, -26), (-30, -39), (-39, -52), (-40, -78)], 2.4, 8.0), ([(-21, -16), (-18, -28), (-23, -42), (-24, -56), (-30, -80)], 1.5, 6.0),
        ([(9, -27), (11, -37), (-1, -46), (-9, -57), (-16, -80)], 1.7, 6.5), ([(31, 16), (40, 9), (43, -5), (55, -12), (72, -26)], 1.4, 3.4)]     # points, half width at the start and the end
SMALL = [(-50.0, 28.0, 3.4, 2.3), (52.0, -36.0, 2.8, 2.0)]
ERUPT = (62.0, 58.0)                                                        # what the camera sees of the eruption: width, height


def run_dist(L, wx, wy):
    """Distance to the nearest run-off in widths of the stream, and how far down it runs (0..1)."""
    from scipy.spatial import cKDTree
    P, W, S = [], [], []
    for pts, w0, w1 in RUNS:
        t, _ = splprep(np.array(pts, float).T, s=0, k=3)
        s = np.linspace(0, 1, 260)
        x, y = splev(s, t)
        P.append(np.stack([x, y], 1))
        W.append(w0 + (w1 - w0) * s)
        S.append(s)
    P, W, S = np.concatenate(P), np.concatenate(W), np.concatenate(S)
    d, i = cKDTree(P).query(np.stack([wx.ravel(), wy.ravel()], 1), k=1)
    v = np.stack([wx.ravel(), wy.ravel()], 1) - P[i]
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    return (d / W[i]).reshape(wx.shape), S[i].reshape(wx.shape), (v[:, 0] * -T[i, 1] + v[:, 1] * T[i, 0]).reshape(wx.shape), i.reshape(wx.shape)


def oval(x, y, p, w=0.0):
    return np.hypot((x - p[0]) / p[2], (y - p[1]) / p[3]) * (1 + w)


def eruption(w=340, h=512):
    """Strokkur: hundreds of jets thrown up, breaking into drops, spray falling back, a cloud of steam that drifts east."""
    n = 512
    U = ERUPT[1]                                                             # units of the square picture the jets are drawn in
    rng = np.random.default_rng(4)
    x0 = -20.0
    G, K, M = 34, 26, 30                                                     # bursts, jets of one burst, points of a jet
    P, W, A = np.zeros((G * K, M, 2)), np.zeros((G * K, M)), np.zeros((G * K, M))
    for g in range(G):
        gt = 50.0 * (0.20 + 0.80 * rng.random() ** 0.75) * (1.0 if g else 1.0)
        go = rng.normal(0, 3.1) * (0.35 + 0.65 * gt / 50.0) + 0.6                # where this burst leans
        for j in range(K):
            k = g * K + j
            top = gt * (0.80 + 0.22 * rng.random())
            fan = go + rng.normal(0, 0.55 + 0.028 * gt)
            t = np.linspace(0, 1.02 + 0.55 * rng.random() ** 2, M)
            P[k, :, 0] = rng.normal(0, 0.80) + fan * t ** 1.15 + np.cumsum(rng.normal(0, 0.055, M))
            P[k, :, 1] = top * (1 - (1 - t) ** 2)
            W[k] = 0.22 + 0.62 * np.minimum(t, 1.3) * (0.35 + rng.random())
            A[k] = (0.50 - 0.26 * np.minimum(t, 1)) * (0.35 + 0.65 * rng.random()) * np.where(t > 1, 0.55 - 0.7 * (t - 1), 1) * sstep(0, 0.03, t)
            brk = rng.random(M) < 0.62 * sstep(0.50, 1.0, t)                   # breaks into drops
            A[k] = np.where(brk, 0.0, A[k])
    box = (x0, x0 + U, 0.0, U)
    jet = kw.strokes(n, box, P, W, np.clip(A, 0, 1))
    pick = rng.permutation(len(P))[:260]
    tone = kw.strokes(n, box, P[pick], W[pick] * 0.7, np.clip(A[pick] * 1.6, 0, 1))
    X, Y = kw.box_grid(n, box)
    half = 0.85 + 0.062 * Y
    core = np.clip(1 - ((X - 0.012 * Y + 0.10 * Y * fbm(X * 0.4, Y, 1 / 9.0, 3, 9)) / half) ** 2, 0, 1) * sstep(36, 6, Y + 14 * fbm(X, Y * 0.6, 1 / 5.0, 4, 5))
    al = 1 - (1 - np.clip(jet, 0, 1)) * (1 - 0.86 * core * np.clip(0.85 + 1.1 * fbm(X * 1.6, Y * 0.5, 1 / 2.4, 4, 11), 0.25, 1))
    side = np.clip((X - 0.02 * Y) / (1.6 + 0.10 * Y), -1, 1)
    lum = np.clip(0.70 + 0.22 * side + 0.42 * (tone - 0.30) + 0.22 * fbm(X * 2.6, Y * 0.45, 1 / 3.0, 4, 6), 0, 1)
    water = kw.rgba(lerp(np.broadcast_to(C('#8fa8bb'), (n, n, 3)), '#ffffff', lum), al)
    q = n / U
    steam, front = [], []
    for k in range(210):                                                     # the cloud: from the column to the upper right
        s = rng.random()
        x = 1.0 + 24.0 * s ** 1.2 + rng.normal(0, 1.8 + 2.2 * s)
        y = 10 + 36.0 * s ** 0.62 + rng.normal(0, 2.6 + 2.6 * s) - 6.0 * s ** 3
        steam.append(((x - x0) * q, (U - y) * q, (2.8 + 4.6 * s ** 0.8) * q * (0.7 + 0.6 * rng.random()), 0.42 * (1 - 0.80 * s)))
    for k in range(70):                                                      # spray at the foot
        a = rng.normal(0, 1.0)
        steam.append(((4.6 * a - x0) * q, (U - 1.5 - 2.2 * abs(rng.normal()) * math.exp(-0.4 * a * a)) * q, (1.4 + 1.5 * rng.random()) * q, 0.30 * math.exp(-0.35 * a * a)))
    for k in range(40):
        s = rng.random()
        front.append(((2.0 + 12 * s + rng.normal(0, 1.5) - x0) * q, (U - 12 - 28 * s - rng.normal(0, 3)) * q, (2.0 + 3.0 * s) * q, 0.16))
    pic = kw.over(kw.puffs(n, n, front, seed=8), kw.over(water, kw.puffs(n, n, steam, seed=7)))
    e = sstep(0, 0.06 * n, np.arange(n)) * sstep(n - 1, 0.84 * n, np.arange(n))
    pic[..., 3] *= e[None, :] * sstep(0, 0.08 * n, np.arange(n))[:, None] * sstep(n, n - 6, np.arange(n))[:, None]
    import cv2
    wide = int(n * min(ERUPT[0] / U, 1.0))
    return np.clip(cv2.resize(pic[:, :wide].astype(np.float32), (w, h), interpolation=cv2.INTER_AREA), 0, 1)


def wisps(w=168, h=168, seed=1):
    """Thin steam that rises from a hot pool and drifts east."""
    rng = np.random.default_rng(seed)
    it = []
    for k in range(75):
        s = rng.random()
        it.append((w * (0.20 + 0.18 * rng.random() + 0.44 * s ** 1.2 + 0.05 * rng.normal()), h * (0.93 - 0.72 * s ** 0.8 + 0.03 * rng.normal()), w * (0.05 + 0.115 * s), 0.36 * (1 - 0.8 * s)))
    pic = kw.puffs(h, w, it, seed=seed + 20, ragged=0.6)
    y, x = np.mgrid[0:h, 0:w]
    pic[..., 3] *= sstep(0, 0.12 * w, np.minimum(x, w - 1 - x)) * sstep(0, 0.1 * h, np.minimum(y, h - 1 - y))
    return pic


def build(n=768):
    L = Land(n, 180, 41)
    X, Y = L.X, L.Y
    ins = np.minimum(L.outline(83, 0.14, 1 / 38.0) + 5 * L.noise(15, 4, 50), 88 - L.R)
    wx, wy = warp(X, Y, 5.0, 1 / 19.0, 3, 4)
    a = np.arctan2(Y - 1, X + 8)
    dome = np.hypot((wx + 8) / 63.0, (wy - 1) / 55.0) * (1 + 0.10 * fbm(np.cos(a) * 1.6, np.sin(a) * 1.6, 1.0, 3, 4))
    B = 11.5 * np.clip(1 - np.clip(dome, 0, 1.4) ** 1.7, -0.6, 1)
    B = smax(B, 9.8 * np.exp(-(np.hypot(X - STROKKUR[0], Y - STROKKUR[1]) / 21.0) ** 2) - 0.5, 2.0)
    f1, f2, cid = cells(*warp(X, Y, 2.0, 1 / 9.0, 5, 3), 1 / 8.0, 6, 1.0)
    B = B + 0.9 * L.noise(15, 4, 1) + 0.9 * (0.45 - f1)                         # round lobes: the steps get scalloped edges
    st = 1.05
    k = B / st
    f = k - np.floor(k)
    tread = np.where(f < 0.62, 0.10 * f, 0.062 + 0.938 * sstep(0.62, 1.0, f))
    lip = np.exp(-((f - 0.02) / 0.09) ** 2) + np.exp(-((f - 1.0) / 0.05) ** 2)
    on = sstep(1.08, 0.86, dome + 0.08 * L.noise(14, 4, 7))
    on = np.maximum(on, sstep(1.0, 0.75, np.hypot(X - STROKKUR[0], Y - STROKKUR[1]) / 24.0 + 0.2 * L.noise(12, 4, 8)))
    crisp = (0.15 + 0.85 * sstep(-0.12, 0.28, L.noise(19, 4, 40))) * (1 - 0.45 * sstep(0, 45, -(X + 8)))          # steps come and go
    H = lerp1(B, (np.floor(k) + tread) * st + 0.18 * lip, 0.80 * on * crisp)
    H = np.where(on < 0.5, np.maximum(H, 0.8 + 2.2 * L.noise(24, 4, 9)), H)
    H = H + (1 - on) * (1.3 * (L.ridges(13, 5, 10) - 0.45) + 0.8 * L.noise(6, 4, 11))
    # ---- pools and streams
    w1 = 0.10 * fbm(X, Y, 1 / 13.0, 3, 12) * 2
    pools = [(POOL, 10.9), (BLESI, 8.6), (STROKKUR, 9.2)] + [(p, None) for p in SMALL]
    rp = np.full(X.shape, 9.0)
    which = np.zeros(X.shape, int)
    for i, (p, lv) in enumerate(pools):
        q = oval(X, Y, p, w1)
        near = q < 1.0
        lv = float(np.median(H[near])) if lv is None else lv
        rim = lv + 0.75 * np.exp(-((q - 1.10) / 0.10) ** 2)
        H = np.where(q < 1.0, lv, np.where(q < 1.45, lerp1(rim, H, sstep(1.10, 1.45, q)), H))
        which = np.where(q < rp, i, which)
        rp = np.minimum(rp, q)
    sx, sy = warp(X, Y, 3.4, 1 / 9.0, 13, 4)
    t, s, across, num = run_dist(L, sx, sy)
    t = t * (1 + 0.55 * L.noise(8, 4, 14) + 0.25 * L.noise(2.6, 3, 15))
    t = np.where(rp < 1.15, 9, t)
    # threads: the shallow stream splits round banks of mat, all drawn out along its course
    thread = fbm(num * 0.035, across * 0.62, 1.0, 4, 34) + 0.35 * fbm(num * 0.10, across * 1.7, 1.0, 3, 35)
    wide = sstep(1.05, 0.55, t)
    wet = wide * sstep(-0.10, 0.10, thread + 0.42 * (1 - s) - 0.12 + 0.25 * (0.5 - t))
    H = lerp1(H, B - 0.35 * wide, sstep(3.0, 1.2, t))                            # no steps under the stream
    L.H = H
    L.foot(ins, 27, top=2.6, low=0.2, rise=0.8, grit=0.95, round_=3.0)          # flat ground: it fades out above the terrain
    L.alpha = L.alpha * sstep(-1.0, 8.0, ins)
    level = np.clip(H - L.H, 0, 30) * sstep(0, 1, H)
    L.D = 0.35 * level
    # ---- ground outside: lava gravel, moss, dry grass
    gravel = tint(lerp('#38332f', '#5d554d', np.clip(0.5 + 0.9 * L.noise(9, 5, 16), 0, 1)), 1 + 0.32 * L.photo('pebble', 24) + 0.12 * L.photo('basalt', 30))
    moss = tint(lerp('#5d6a38', '#8b8f4e', np.clip(0.5 + 0.8 * L.noise(11, 4, 17), 0, 1)), 1 + 0.22 * L.photo('moss', 30))
    dry = tint(lerp('#8c7a52', '#a39264', np.clip(0.5 + L.noise(10, 4, 18), 0, 1)), 1 + 0.18 * L.photo('grass', 30))
    m = L.noise(17, 5, 19)
    out = lerp(gravel, dry, sstep(-0.18, 0.12, L.noise(13, 5, 20)) * 0.8)
    out = lerp(out, moss, sstep(-0.06, 0.20, m))
    b, bc, bid = L.bumps(0.22 * (1 - on), 3.0, 1.2, 0.8, 5, 1.0, 'dome', 0.5)
    out = lerp(out, tint('#6b645d', 0.85 + 0.4 * bid), 0.8 * bc)
    L.D = L.D + b
    # ---- sinter
    hot = L.noise(22, 4, 21)
    sin_ = lerp('#c9bfae', '#d3b48c', sstep(-0.05, 0.35, hot))
    sin_ = lerp(sin_, '#a99f92', 0.7 * sstep(0.02, 0.35, -hot))
    sin_ = tint(sin_, 1 + 0.10 * L.photo('salt', 26) + 0.12 * L.photo('crackle', 24) + 0.10 * L.noise(4, 4, 22))
    sin_ = lerp(sin_, '#f3ecdf', 0.62 * crisp * np.exp(-((f - 0.04) / 0.10) ** 2))                      # white lips
    sin_ = lerp(sin_, '#8c7a68', 0.30 * crisp * sstep(0.60, 0.72, f) * sstep(1.0, 0.86, f))              # darker risers
    col = lerp(out, sin_, on)
    # wet, stained ground round Strokkur
    rs = np.hypot(X - STROKKUR[0], (Y - STROKKUR[1]) * 1.15) * (1 + 0.35 * L.noise(9, 4, 23))
    col = lerp(col, tint(lerp('#7c7268', '#a1743f', sstep(-0.1, 0.3, L.noise(8, 4, 24))), 1 + 0.15 * L.photo('crackle', 24)), 0.72 * sstep(20, 9, rs))
    # ---- mats along the run-off, from hot to cool, then the milky water
    cool = np.clip(s + 0.20 * L.noise(10, 3, 25) + 0.35 * (t - 1), 0, 1)               # the mats change with the heat: cream, orange, rust, green
    streak = 1 + 0.30 * thread + 0.10 * L.noise(3, 4, 26)
    mat = ramp(cool, [(0.0, '#e6c48e'), (0.16, '#dd9440'), (0.38, '#c4662a'), (0.62, '#8f3f22'), (0.82, '#6f5a2c'), (1.0, '#5f6e36')])
    out_ = sstep(3.1, 1.5, t + 0.5 * L.noise(5, 4, 27) + 1.2 * thread)
    col = lerp(col, tint(mat, streak), 0.90 * out_)
    col = lerp(col, tint(mat, 0.80 * streak), 0.6 * wide)
    milk = lerp(np.broadcast_to(C('#b9dfe2'), col.shape), '#7d9fa6', sstep(0.1, 1.0, s))
    col = lerp(col, tint(milk, 1 + 0.10 * thread + 0.05 * L.noise(4, 4, 28)), 0.93 * wet)
    # ---- pools
    halo = lerp(np.broadcast_to(C('#d98a3c'), col.shape), '#a4502a', sstep(-0.1, 0.25, L.noise(5, 4, 29)))
    col = lerp(col, halo, 0.72 * sstep(1.42, 1.16, rp) * sstep(-0.25, 0.15, L.noise(8, 4, 30) + 0.12))
    col = lerp(col, '#f4eee0', 0.85 * np.exp(-((rp - 1.07) / 0.07) ** 2))
    deep = np.clip(rp + 0.05 * L.noise(6, 4, 31), 0, 1)
    blue = ramp(deep, [(0.0, '#06264f'), (0.26, '#0b4684'), (0.52, '#1f86ba'), (0.74, '#5cc0d2'), (0.90, '#a9e2df'), (1.0, '#dff3e6')])
    milky = ramp(deep, [(0.0, '#4fa9cf'), (0.5, '#7cc8df'), (0.85, '#b9e5e6'), (1.0, '#e8f5ea')])
    dark = ramp(deep, [(0.0, '#0e2f45'), (0.5, '#2f7f9c'), (0.85, '#9fd6d8'), (1.0, '#dfeee4')])
    pc = np.where((which == 0)[..., None], blue, np.where((which == 1)[..., None], milky, dark))
    pc = pc + (0.10 * sstep(0.45, 0.0, np.hypot((X - POOL[0] - 5) / 8, (Y - POOL[1] - 5) / 3.4)) * (which == 0))[..., None]        # the sky in it
    col = lerp(col, pc, sstep(1.03, 0.97, rp))
    parts, tex = L.finish(NAME, col, nvert=2300, vweight=1 + 0.5 * on, ambient=0.52, ao_strength=0.7, sharpen=0.45, elevation=40)
    # ---- steam and water in the air
    fx = np.zeros((512, 512, 4))
    fx[..., :3] = 0.9
    fx[:, :340] = eruption()
    v = (np.arange(512) + 0.5)[:, None] / 512                                 # nothing at the upper and lower border: textures repeat, and the foot must not end in a line
    fx[:, :340, 3] *= sstep(0.0, 0.03, v) * sstep(0.992, 0.955, v)
    for i in range(3):
        fx[2 + 170 * i:170 + 170 * i, 342:510] = wisps(seed=3 + i)
    fn = NAME + '_fx.dds'
    tex[fn] = (fx, 'dxt5')
    e = 0.5 / 512
    glow = dict(emissive=(0.12, 0.12, 0.12), double_sided=True)
    spots = [(POOL[0] + 1, POOL[1] + 9.0, 11.2, -15, 24, 34, 0), (POOL[0] + 10, POOL[1] - 1.5, 11.2, -9, 17, 22, 1), (BLESI[0], BLESI[1] + 2.0, 8.9, -7, 14, 20, 2), (SMALL[0][0], SMALL[0][1], 3.0, -5, 9, 12, 1)]
    ups = [kw.upright('erupt', fn, (STROKKUR[0], STROKKUR[1], 8.8), -20.0, ERUPT[1] - 20.0, ERUPT[1] / 0.643, (e, e, 340 / 512 - e, 1 - e), 1, 3, 0.0, 'blend', **glow)]
    for j, (x, y, z, a0, a1, hh, i) in enumerate(sorted(spots, key=lambda q: -q[1])):
        ups.append(kw.upright('steam%d' % j, fn, (x, y, z), a0, a1, hh, (342 / 512 + e, (2 + 170 * i) / 512 + e, 510 / 512 - e, (170 + 170 * i) / 512 - e), 1, 1, 0.0, 'blend', **glow))
    return parts + ups, tex


def lerp1(a, b, k):
    return a + (b - a) * k


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
