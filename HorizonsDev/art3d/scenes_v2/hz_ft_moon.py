# -*- coding: utf-8 -*-
"""The Moon under terraforming (round 12, folder hz_ft_moon): two kinds of ground cover, three varieties each, the heath three more without craters.

vales    Roofed Vales   winding valleys under long glass roofs, green fields behind the panes, domes where they meet
heath    Lunar Heath    under the first open sky: heather in bloom, moss and sedge between small craters with dark ponds

`save` writes to out_v2/_hz_ft_moon; hz_ft_soft_roads.py makes the folder that is installed (these covers, and all versions with a road) out of it.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from patch import *       # noqa: E402,F401,F403
import k_ground as kg     # noqa: E402

BAY = 7.5                 # units between two ribs of a roof


# ------------------------------------------------------------------------------------------------------------------ glass roofs
def glass(seed=3, h=192, w=512, bays=8):
    """A roof from its south foot (top row) over the crown to its north foot: fields behind panes, ribs, the sky in the crown."""
    y, x = np.mgrid[0:h, 0:w].astype(float)
    y, x = (y + 0.5) / h, (x + 0.5) / w
    rng = np.random.default_rng(seed)
    crops = ['#4d8230', '#6f9c3a', '#336a2d', '#8ea43e', '#558a3c', '#b39c3c', '#3f7a3a', '#789f48']
    b = np.minimum((x * bays).astype(int), bays - 1)
    side = (y > 0.5).astype(int)
    k = rng.permutation(np.arange(2 * bays) % len(crops)).reshape(2, bays)
    col = np.array([C(c) for c in crops])[k[side, b]]
    row = 0.5 + 0.5 * np.cos(2 * np.pi * (y * 26 + 0.35 * sc.fbm(x * 9, y * 9, 1.0, 3, 5)))
    col = tint(col, (0.80 + 0.34 * row) * (1 + 0.24 * sc.fbm(x * 60, y * 22, 1.0, 4, 6)))
    way = np.exp(-((y - 0.5) / 0.022) ** 2)
    col = lerp(col, '#d9cba6', 0.85 * way)                                              # the path along the valley floor
    pond = sstep(1.0, 0.75, np.hypot((x - 0.44) / 0.050, (y - 0.32) / 0.085))
    col = lerp(col, '#3f8fb4', pond)
    edge = np.minimum(y, 1 - y)
    col = tint(col, 0.62 + 0.42 * sstep(0.02, 0.22, edge))
    sky = 0.13 + 0.62 * np.exp(-((y - 0.45) / 0.060) ** 2) + 0.30 * np.exp(-((y - 0.24) / 0.022) ** 2) + 0.20 * sstep(0.62, 0.95, y)
    fx = x * bays - b
    sky = sky + 0.34 * sstep(0.13, 0.0, np.abs(fx - 0.30 - 0.5 * (y - 0.2))) * (rng.random(bays)[b] < 0.7) * sstep(0.02, 0.10, y) * sstep(0.44, 0.34, y)
    col = lerp(col, '#cfe4f2', np.clip(sky, 0, 0.86))
    rib = sstep(0.085, 0.045, np.minimum(fx, 1 - fx))
    thick = 1 - np.minimum(np.abs(fx - 0.5) * 2, 1)
    bar = np.zeros(x.shape)
    for q in (0.17, 0.34, 0.66, 0.83):
        bar = np.maximum(bar, sstep(0.013, 0.006, np.abs(y - q)))
    col = lerp(col, '#e9efef', 0.62 * bar)
    col = lerp(col, tint('#f7f8f6', 0.88 + 0.16 * sstep(0, 0.12, 1 - thick)), rib)
    col = lerp(col, '#c9c8c2', sstep(0.045, 0.030, edge))                                # the sill
    return np.concatenate([np.clip(col, 0, 1), np.ones((h, w, 1))], -1)


def panels(h=64, w=96):
    y, x = np.mgrid[0:h, 0:w].astype(float)
    y, x = (y + 0.5) / h, (x + 0.5) / w
    c = tint(lerp('#17305e', '#2d5596', 0.5 + 0.5 * np.cos(9 * (x + y))), 1.0)
    g = np.maximum(sstep(0.10, 0.04, np.abs(x * 6 % 1 - 0.5) * -1 + 0.5), sstep(0.10, 0.04, np.abs(y * 4 % 1 - 0.5) * -1 + 0.5))
    c = lerp(c, '#a9bdd6', 0.55 * g)
    return np.concatenate([np.clip(c, 0, 1), np.ones((h, w, 1))], -1)


def vault(B, path, w, h, arc=6, ends=(True, True), key='glass'):
    """A long roof over the line `path`; its pieces are two bays long."""
    P = sc.smooth_line(path, 200)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    n = max(2, int(round(s[-1] / (2 * BAY))))
    at = np.linspace(0, s[-1], n + 1)
    P = np.stack([np.interp(at, s, P[:, 0]), np.interp(at, s, P[:, 1])], 1)
    t = np.gradient(P, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    N = np.stack([-t[:, 1], t[:, 0]], 1)
    ang = np.pi * np.arange(arc + 1) / arc

    def ring(p, nn, k):
        return [(p[0] - nn[0] * k * w / 2 * math.cos(a), p[1] - nn[1] * k * w / 2 * math.cos(a), B.z - 0.3 + h * k * math.sin(a)) for a in ang]
    R = [ring(P[i], N[i], 1.0) for i in range(n + 1)]

    def strip(r0, r1, u0, u1):
        for j in range(arc):
            a, b, c, d = r0[j], r1[j], r1[j + 1], r0[j + 1]
            m = np.cross(np.subtract(b, a), np.subtract(d, a))
            m = m / max(np.linalg.norm(m), 1e-9) * 0.86 + np.array([0, 0, 0.14])
            v0, v1 = j / float(arc), (j + 1) / float(arc)
            B.poly([a, b, c, d], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], key, 1.10, light=m)
    for i in range(n):
        strip(R[i], R[i + 1], (i % 4) / 4.0, (i % 4 + 1) / 4.0)
    for on, i, sg in ((ends[0], 0, -1), (ends[1], n, 1)):                                # rounded ends
        if on:
            q = ring(P[i] + sg * t[i] * 0.27 * w, N[i], 0.70)
            tip = tuple(P[i] + sg * t[i] * 0.42 * w) + (B.z - 0.3,)
            if sg > 0:
                strip(R[i], q, 0.0, 0.125)
            else:
                strip(q, R[i], 0.0, 0.125)
            for j in range(arc):
                a, b = (q[j], q[j + 1]) if sg > 0 else (q[j + 1], q[j])
                m = np.cross(np.subtract(tip, a), np.subtract(b, a))
                m = m / max(np.linalg.norm(m), 1e-9) * 0.62 + np.array([0, 0, 0.38])
                B.poly([a, tip, b], [(0.02, j / float(arc)), (0.10, 0.5), (0.02, (j + 1) / float(arc))], key, 1.10, light=m)
    d, _ = B.T.line(B.T.X, B.T.Y, [tuple(p) for p in P])
    B.T.B = np.maximum(B.T.B, h * np.sqrt(np.clip(1 - (2 * d / w) ** 2, 0, 1)))
    return d


def dome(B, x, y, r, h, seg=10, key='dome', tone=1.06):
    el = [0.0, 0.55, 1.05, math.pi / 2]
    for k in range(seg):
        a0, a1 = 2 * math.pi * k / seg, 2 * math.pi * (k + 1) / seg
        for i in range(3):
            q = []
            for a, e in ((a0, el[i]), (a1, el[i]), (a1, el[i + 1]), (a0, el[i + 1])):
                q.append((x + r * math.cos(e) * math.cos(a), y + r * math.cos(e) * math.sin(a), B.z - 0.3 + h * math.sin(e)))
            uv = [(k / seg, 1 - i / 3.0), ((k + 1) / seg, 1 - i / 3.0), ((k + 1) / seg, 1 - (i + 1) / 3.0), (k / seg, 1 - (i + 1) / 3.0)]
            m = np.array([math.cos((a0 + a1) / 2) * math.cos(el[i] + 0.25), math.sin((a0 + a1) / 2) * math.cos(el[i] + 0.25), math.sin(el[i] + 0.25) + 0.35])
            if i == 2:
                q, uv = q[:3], uv[:3]
            B.poly(q, uv, key, tone, light=m)
    B.T.B = np.maximum(B.T.B, h * np.sqrt(np.clip(1 - (np.hypot(B.T.X - x, B.T.Y - y) / r) ** 2, 0, 1)))


# Every hall ends at least 5 units inside its plot (the rounded end reaches 10.5 beyond the last point): over the edge halls of two plots ran into each
# other, and they stood on the path of the plot beside (hz_ft_soft_roads.next_door)
VALES = {0: dict(roofs=[([(-74, -43), (-50, -39), (-24, -14), (-6, -4)], (True, False)), ([(12, 6), (34, 14), (52, 40), (74, 45)], (False, True))],
                 domes=[(3, 1, 14, 10)], small=[(-30, -52, 7, 5)], suns=[(40, -34, 12), (-52, 34, -8)]),
         1: dict(roofs=[([(-74, 40), (-66, 2), (-34, -28), (-12, -36)], (True, False)), ([(12, -36), (42, -26), (66, 4), (72, 44)], (False, True))],
                 domes=[(0, -37, 14, 10)], small=[(-6, 34, 8, 6)], suns=[(-2, 60, 6), (16, 20, 20)]),
         2: dict(roofs=[([(-69, 32), (-42, 40), (-10, 32), (26, 44), (58, 40)], (True, True)), ([(-58, -40), (-24, -34), (6, -46), (40, -36)], (True, True))],
                 domes=[(66, -8, 11, 8)], small=[(-76, -14, 7, 5)], suns=[(4, -2, 10), (72, -48, -14)])}


def cells(B):
    """The picture that all roofs share: the same cells in the same order every time"""
    P = Paint(4)
    B.cell('glass', glass(), 256, 128)
    B.cell('dome', glass(9)[::-1][:96], 128, 60)
    B.cell('white', P.metal('#e8eae8', 48, 96, 10), 64, 40)
    B.cell('sun', panels(), 60, 44)
    B.cell('grey', P.plaster('#a7a5a0', 32, 32, foot=None), 28, 28)


def rows(B, x, y, rot):
    """Two rows of panels that look south, 25 x 14 units"""
    W = B.frame(x, y, rot)
    for i in range(3):
        for j in range(2):
            u0, v0 = -13 + 9 * i, -5 + 9 * j
            q = [W(u0, v0, B.z + 0.6), W(u0 + 7.6, v0, B.z + 0.6), W(u0 + 7.6, v0 + 5.0, B.z + 3.4), W(u0, v0 + 5.0, B.z + 3.4)]
            B.poly(q, [(0, 1), (1, 1), (1, 0), (0, 0)], 'sun', 1.10, light=(0, -0.3, 0.95))


def vales(name, v):
    T = kg.Field(name, 511 + 23 * v)
    B = kg.Build(T, z=kg.Z)
    cells(B)
    S = VALES[v]
    near = np.full(T.X.shape, 1e9)
    for path, ends in S['roofs']:
        near = np.minimum(near, vault(B, path, 25.0, 9.0, ends=ends) - 12.5)
    for x, y, r, h in S['domes'] + S['small']:
        dome(B, x, y, r, h)
        near = np.minimum(near, np.hypot(T.X - x, T.Y - y) - r)
    roads = np.full(T.X.shape, 1e9)
    for x, y, rot in S['suns']:
        rows(B, x, y, rot)
        u, z = (T.X - x), (T.Y - y)
        c, q = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        a_, b_ = u * c + z * q, -u * q + z * c
        T.B = np.maximum(T.B, 2.4 * ((np.abs(a_ + 0.5) < 13) & (np.abs(np.mod(b_ + 5, 9) - 2.5) < 2.5) & (np.abs(b_ + 0.4) < 7.5)))
        cx, cy = S['domes'][0][:2]
        d, _ = T.line(T.X, T.Y, [(x, y), (0.55 * x + 0.45 * cx + 6, 0.5 * y + 0.5 * cy - 4), (cx, cy)])
        roads = np.minimum(roads, d)
    # the valley: banks of moon dust on both sides, trodden ground, wheel tracks
    a = T.cover(gaps=0.12, r=94) * sstep(46, 14, near + 9 * T.noise(24, 4, 1))
    a = np.maximum(a, sstep(5.5, 2.0, roads) * 0.75 * T.cover(r=96))
    grey = lerp('#8c8a88', '#b7b4b0', 0.5 + 0.9 * T.noise(26, 5, 2))
    col = tint(grey, 1 + 0.20 * T.photo('sand', 36) + 0.14 * T.photo('pebble', 30))
    bank = np.exp(-((near - 5.5 - 2.0 * T.noise(16, 3, 3)) / 3.4) ** 2)
    ditch = np.exp(-((near - 0.6) / 1.2) ** 2)
    T.H = 3.2 * bank * (0.8 + 0.4 * T.noise(12, 3, 4)) - 1.2 * ditch + 0.5 * T.noise(5, 4, 5)
    c1, c2, cid = T.cells(17, 6, 1.0)                                                    # little craters
    rad = 0.12 + 0.13 * np.mod(cid * 37, 1)
    pit = (cid < 0.40) * sstep(4, 9, near) * sstep(4, 7, roads)
    q = c1 / rad
    T.H = T.H + pit * 1.7 * (np.exp(-((q - 1.0) / 0.22) ** 2) - 0.9 * sstep(1.0, 0.3, q))
    col = lerp(col, '#6d6b6a', 0.35 * pit * sstep(1.0, 0.5, q))
    col = lerp(col, '#cfccc6', 0.55 * sstep(4.4, 2.6, roads) * (1 - 0.6 * np.exp(-((roads - 1.6) / 0.5) ** 2)))
    green = np.exp(-(np.clip(near, 0, 99) / 2.2) ** 2)
    col = lerp(col, '#6f7a58', 0.45 * green)
    return T.done(col, a, None, B, ao_radius=10, ao_strength=0.85)


def floor(name, v):
    """The ground of the vales without halls and trenches: moon dust with little craters. For plots with a path (hz_ft_soft_roads.py puts the halls there)"""
    T = kg.Field(name, 511 + 23 * v)
    a = T.cover(gaps=0.22, r=97)
    grey = lerp('#8c8a88', '#b7b4b0', 0.5 + 0.9 * T.noise(26, 5, 2))
    col = tint(grey, 1 + 0.20 * T.photo('sand', 36) + 0.14 * T.photo('pebble', 30))
    T.H = 0.9 * T.noise(14, 4, 3) + 0.5 * T.noise(5, 4, 5)
    c1, c2, cid = T.cells(17, 6, 1.0)
    rad = 0.12 + 0.13 * np.mod(cid * 37, 1)
    pit = (cid < 0.40) * 1.0
    q = c1 / rad
    T.H = T.H + pit * 1.7 * (np.exp(-((q - 1.0) / 0.22) ** 2) - 0.9 * sstep(1.0, 0.3, q))
    col = lerp(col, '#6d6b6a', 0.35 * pit * sstep(1.0, 0.5, q))
    return T.done(col, a, None, None, ao_radius=10, ao_strength=0.85)


# ------------------------------------------------------------------------------------------------------------------ heath
CRATERS = {0: [(-34, 18, 21), (42, -30, 15), (30, 52, 10)], 1: [(24, 14, 23), (-50, -40, 14), (-44, 48, 11)], 2: [(-14, -34, 18), (48, 36, 17), (-58, 34, 12)]}


def growth(T):
    """low shrubs side by side: heather in wide drifts, moss and sedge between them -> (colour of the dust, of the shrubs, tufts, number of the tuft)"""
    dust = tint(lerp('#85837f', '#a8a49e', 0.5 + 0.9 * T.noise(24, 5, 1)), 1 + 0.20 * T.photo('sand', 36) + 0.14 * T.photo('pebble', 28))
    f1, f2, idd = T.cells(2.9, 2, 1.0, bend=1.0)
    tuft = np.sqrt(np.clip(1 - (f1 / 0.70) ** 2, 0, 1))
    k = np.clip(0.55 * tuft + 0.45 * idd + 0.35 * T.photo('moss', 26) + 0.25 * T.noise(5, 4, 5), 0, 1)
    heather = ramp(k, [(0, '#3f2a38'), (0.45, '#7d4f76'), (0.8, '#a877a0'), (1, '#c9a3bf')])
    moss = ramp(k, [(0, '#283618'), (0.45, '#4c6129'), (0.8, '#74873f'), (1, '#98a45c')])
    sedge = ramp(k, [(0, '#4a3a1e'), (0.45, '#83683a'), (0.8, '#ab9054'), (1, '#c9b57c')])
    grow = lerp(moss, heather, sstep(-0.10, 0.10, T.noise(46, 5, 3) + 0.10 * (idd - 0.5)))
    grow = lerp(grow, sedge, 0.9 * sstep(0.16, 0.30, T.noise(30, 5, 4) + 0.12 * (idd - 0.5)))
    return dust, grow, tuft, idd


def heath(name, v):
    T = kg.Field(name, 611 + 29 * v)
    X, Y = T.X, T.Y
    a = T.cover(gaps=0.26)
    dust, grow, tuft, idd = growth(T)
    cov = sstep(-0.42, 0.02, T.noise(44, 6, 6) + 0.42 * T.noise(9, 4, 7) + 0.14 * (tuft - 0.5))
    H = 0.5 * T.noise(9, 4, 8)
    pond, rim, depth = np.zeros(X.shape), np.zeros(X.shape), np.zeros(X.shape)
    for cx, cy, r in CRATERS.get(v, ()):                                                 # none from the fourth look on
        d = np.hypot(X - cx, (Y - cy) * 1.05) / r + 0.20 * T.noise(20, 5, 9)
        H = H + 0.16 * r * (np.exp(-((d - 1.0) / 0.17) ** 2) - 0.75 * sstep(1.0, 0.45, d))
        pond, depth = np.maximum(pond, sstep(0.74, 0.69, d)), np.maximum(depth, np.clip((0.74 - d) / 0.6, 0, 1))
        rim = np.maximum(rim, np.exp(-((d - 1.02) / 0.12) ** 2) * sstep(-0.30, 0.10, T.noise(14, 4, 10)))
    cov = cov * (1 - 0.70 * rim) * (1 - pond)
    col = lerp(dust, grow, cov)
    col = lerp(col, tint('#b3afa8', 1 + 0.22 * T.photo('pebble', 26)), 0.45 * rim)
    reed = np.clip(T.L.blur(pond, 2.0) * 2.0, 0, 1) * (1 - pond)
    col = lerp(col, tint('#5f8a3a', 1 + 0.3 * T.photo('moss', 24)), 0.75 * reed)
    water = ramp(depth, [(0, '#5f7c78'), (0.16, '#38606c'), (0.6, '#21424f'), (1, '#172f3c')])
    water = lerp(water, '#a9c6d6', 0.55 * sstep(-0.10, 0.45, sc.fbm(X / 34.0, Y / 9.0, 1.0, 4, 60 + v)))
    col = lerp(col, water, pond)
    T.H = H * (1 - 0.9 * pond) + cov * (0.4 + 0.95 * tuft * (0.6 + 0.6 * idd))
    a = np.clip(a * (0.42 + 0.58 * np.maximum(cov, np.maximum(rim * 0.9, reed))), 0, 1)
    disk = np.max([sstep(1.25, 1.02, np.hypot(X - cx, (Y - cy) * 1.05) / r) for cx, cy, r in CRATERS.get(v, ((0, 999, 1),))], 0)
    a = np.maximum(a, 0.95 * disk * sstep(T.half - 2, T.half - 12, np.maximum(np.abs(X), np.abs(Y - kg.NORTH))))
    B = kg.Build(T, n=128, z=kg.Z)
    B.cell('rock', Paint(6).stone('#9a9894', 96, 96, 7, 0.75, 0.16), 60, 60)
    rng = np.random.default_rng(70 + v)
    for x, y in T.scatter(5, 34, 8, np.clip(a * (1 - pond), 0, 1), half=84):
        r = 1.7 + 1.9 * rng.random() ** 1.5
        B.rock(x, y, r, r * (0.62 + 0.3 * rng.random()), 'rock', seed=int(x * 7 + y * 3) % 97, seg=6)
    F = kg.plants(name, ['hedge', 'hedge'], 12, v, palettes={0: ('#4a2f42', '#b98bb0', '#4a3a2a'), 1: ('#2c3d1a', '#86984e', '#4a3a2a')})
    for i, (x, y) in enumerate(T.scatter(9, 24, 9, np.clip(cov * a - 0.3, 0, 1), half=86)):
        F.bush(x, y, kg.Z, 2.2 + 1.5 * rng.random(), i % 2, tone=0.80)
    return T.done(col, a, F, B, ao_radius=7, ao_strength=0.70)


def crater(k, r=17.0, side=50.0):
    """One crater with its pond by itself (RGBA), as in heath(): where there is room for it beside a path, hz_ft_soft_roads.py decides"""
    T = kg.Field('crater%d' % k, 1700 + 7 * k, n=512, half=side / 2, z=0.0, north=0.0)
    X, Y = T.X, T.Y
    dust, grow, tuft, idd = growth(T)
    q = np.hypot(X, Y * 1.05) / r
    d = q + 0.20 * T.noise(20, 5, 9)
    H = 0.5 * T.noise(9, 4, 8) + 0.16 * r * (np.exp(-((d - 1.0) / 0.17) ** 2) - 0.75 * sstep(1.0, 0.45, d))
    pond, depth = sstep(0.74, 0.69, d), np.clip((0.74 - d) / 0.6, 0, 1)
    rim = np.exp(-((d - 1.02) / 0.12) ** 2) * sstep(-0.30, 0.10, T.noise(14, 4, 10))
    cov = sstep(-0.42, 0.02, 0.2 + 0.42 * T.noise(9, 4, 7) + 0.14 * (tuft - 0.5)) * (1 - 0.70 * rim) * (1 - pond)
    col = lerp(dust, grow, cov)
    col = lerp(col, tint('#b3afa8', 1 + 0.22 * T.photo('pebble', 26)), 0.45 * rim)
    reed = np.clip(T.L.blur(pond, 2.0) * 2.0, 0, 1) * (1 - pond)
    col = lerp(col, tint('#5f8a3a', 1 + 0.3 * T.photo('moss', 24)), 0.75 * reed)
    water = ramp(depth, [(0, '#5f7c78'), (0.16, '#38606c'), (0.6, '#21424f'), (1, '#172f3c')])
    water = lerp(water, '#a9c6d6', 0.55 * sstep(-0.10, 0.45, sc.fbm(X / 34.0, Y / 9.0, 1.0, 4, 60 + k)))
    col = lerp(col, water, pond)
    T.H = H * (1 - 0.9 * pond) + cov * (0.4 + 0.95 * tuft * (0.6 + 0.6 * idd))
    a = sstep(1.25, 1.02, q + 0.10 * T.noise(7, 3, 11)) * sstep(side / 2 - 0.5, side / 2 - 3, np.maximum(np.abs(X), np.abs(Y)))
    return T.finish(col, a, z=0.0, tex=256, ao_radius=7, ao_strength=0.70)[1][T.name + '.dds'][0]


FEATURES = {'vales': ('hz_ft_roofed_vales', 'LUNAR_REGOLITH', vales, 3), 'heath': ('hz_ft_lunar_heath', 'LUNAR_REGOLITH', heath, 6)}

if __name__ == '__main__':
    kg.main('_hz_ft_moon', FEATURES)
