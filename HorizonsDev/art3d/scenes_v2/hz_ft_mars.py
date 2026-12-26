# -*- coding: utf-8 -*-
"""Mars under terraforming (round 12, folder hz_ft_mars): two kinds of ground cover, three varieties each, the thaw fields three more without lakes.

thaw     Thaw Fields    the permafrost lets go: dark wet soil with cracks, ice glinting in them, meltwater in the hollows
lichen   Lichen Fields  the first life: carpets of green and ochre lichen with cushions of moss on the red soil

`save` writes to out_v2/_hz_ft_mars; hz_ft_soft_roads.py makes the folder that is installed (these covers, and all versions with a road) out of it.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from patch import *       # noqa: E402,F401,F403
import k_ground as kg     # noqa: E402


def rocks(T, a, n, seed, col='#8a5a40', big=3.4):
    B = kg.Build(T, n=128, z=kg.Z)
    B.cell('rock', Paint(5).stone(col, 96, 96, 7, 0.75, 0.16), 60, 60)
    rng = np.random.default_rng(seed)
    for x, y in T.scatter(n, 34, seed, np.clip(a, 0, 1), half=84):
        r = 1.7 + (big - 1.7) * rng.random() ** 1.6
        B.rock(x, y, r, r * (0.62 + 0.3 * rng.random()), 'rock', seed=int(x * 7 + y * 3) % 97, seg=6)
    return B


# ------------------------------------------------------------------------------------------------------------------ stage 1
LAKES = {0: [(-24, -16, 30, 15, 24), (44, 34, 16, 10, -10)], 1: [(20, 22, 25, 16, -30), (-52, 34, 13, 9, 10), (-10, -50, 20, 11, 8)],
         2: [(34, -24, 21, 17, 40), (-40, 10, 25, 13, -24)]}


def thaw(name, v):
    T = kg.Field(name, 311 + 17 * v)
    X, Y = T.X, T.Y
    a = T.cover(gaps=0.30)
    f1, f2, idd = T.cells(16.0, 1, 0.95, bend=8)
    e = f2 - f1 + 0.05 * T.noise(5, 3, 2)
    open_ = sstep(-0.30, 0.25, T.noise(46, 4, 20))                                       # where the ground is torn open
    crack = sstep(0.15, 0.03, e) * (0.25 + 0.75 * open_)
    wet = np.clip(0.55 + 0.9 * T.noise(38, 4, 3), 0, 1)
    soil = lerp('#a8643c', '#5e3322', wet)
    soil = tint(soil, 1 + 0.22 * T.photo('earth', 36) + 0.14 * T.photo('pebble', 30) + 0.14 * (idd - 0.5))
    w = math.radians(28 + 12 * v)                                                        # streaks where water ran off, all down one slope
    s, t = X * math.cos(w) + Y * math.sin(w), -X * math.sin(w) + Y * math.cos(w)
    st = sstep(0.10, 0.45, sc.fbm(s / 58.0, t / 7.0, 1.0, 4, 40 + v))
    col = lerp(soil, '#46251a', 0.55 * st)
    H = 1.0 * np.exp(-((e - 0.20) / 0.09) ** 2) * open_ - 1.0 * crack + 0.6 * T.noise(8, 4, 5)
    # ice: glints in the cracks, a few last sheets in the shade
    sheet = sstep(0.34, 0.44, T.noise(30, 5, 7) + 0.10 * T.noise(6, 3, 8))
    ice = np.clip(0.85 * crack * sstep(-0.1, 0.4, T.noise(26, 4, 6)) + 0.95 * sheet, 0, 1)
    icec = tint(lerp('#bfd3dc', '#fbfcfa', 0.55 + 0.7 * T.noise(10, 4, 9)), 1 + 0.12 * T.photo('ice', 30))
    col = lerp(col, icec, ice)
    H = H + 1.3 * sheet
    # meltwater: small ponds where the ground sank, one to three lakes
    q = T.noise(21, 4, 14) + 0.10 * T.noise(5, 3, 15)
    pond = sstep(0.40, 0.45, q) * (1 - sheet)
    depth = np.clip((q - 0.40) / 0.45, 0, 1)
    for cx, cy, rx, ry, rot in LAKES.get(v, ()):                                          # none from the fourth look on
        c, z = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        u, y = (X - cx) * c + (Y - cy) * z, -(X - cx) * z + (Y - cy) * c
        d = 1 - np.hypot(u / rx, y / ry) + 0.42 * T.noise(24, 5, 10)
        pond, depth = np.maximum(pond, sstep(0.0, 0.06, d)), np.maximum(depth, np.clip(d * 1.1, 0, 1))
    shore = np.clip(T.L.blur(pond, 2.2) * 2.0, 0, 1) * (1 - pond)
    col = lerp(col, lerp('#e4d0ae', '#b98a62', 0.5 + 0.8 * T.noise(12, 3, 16)), 0.62 * shore)            # salt and pale mud round the water
    water = ramp(depth, [(0.0, '#93b3ae'), (0.12, '#5b8f9e'), (0.4, '#356b86'), (1.0, '#1f4761')])
    water = lerp(water, '#dceff5', 0.45 * sstep(0.10, 0.60, sc.fbm(X / 60.0, Y / 15.0, 1.0, 4, 60 + v)))  # the sky in it
    col = lerp(col, water, pond)
    T.H = H * (1 - pond) - 1.5 * pond
    a = np.clip(a * (0.50 + 0.38 * sstep(0.30, 0.75, wet) + 0.4 * st + 0.45 * np.maximum(crack * ice, sheet)), 0, 1)
    a = np.maximum(a, 0.97 * np.maximum(pond, 0.75 * shore) * sstep(0.02, 0.25, a))
    return T.done(col, a, None, rocks(T, a * (1 - pond), 5, 5 + v), ao_radius=7, ao_strength=0.7)


def lake(k, rx=24.0, ry=15.0, side=64.0):
    """One lake by itself (RGBA), as in thaw(): where there is room for it beside a path, hz_ft_soft_roads.py decides"""
    T = kg.Field('lake%d' % k, 1900 + 7 * k, n=512, half=side / 2, z=0.0, north=0.0)
    X, Y = T.X, T.Y
    d = 1 - np.hypot(X / rx, Y / ry) + 0.42 * T.noise(24, 5, 10)
    d = np.minimum(d, (side / 2 - 6.0 - np.hypot(X, Y) + 2.0 * T.noise(12, 3, 4)) / rx)
    pond, depth = sstep(0.0, 0.06, d), np.clip(d * 1.1, 0, 1)
    shore = np.clip(T.L.blur(pond, 2.2) * 2.0, 0, 1) * (1 - pond)
    col = tint(lerp('#a8643c', '#5e3322', np.clip(0.55 + 0.9 * T.noise(38, 4, 3), 0, 1)), 1 + 0.22 * T.photo('earth', 36))
    col = lerp(col, lerp('#e4d0ae', '#b98a62', 0.5 + 0.8 * T.noise(12, 3, 16)), 0.62 * shore)
    water = ramp(depth, [(0.0, '#93b3ae'), (0.12, '#5b8f9e'), (0.4, '#356b86'), (1.0, '#1f4761')])
    water = lerp(water, '#dceff5', 0.45 * sstep(0.10, 0.60, sc.fbm(X / 60.0, Y / 15.0, 1.0, 4, 60 + k)))
    col = lerp(col, water, pond)
    T.H = 0.6 * T.noise(8, 4, 5) * (1 - pond) - 1.5 * pond
    a = np.maximum(pond, np.clip(1.25 * shore, 0, 1)) * sstep(side / 2 - 0.5, side / 2 - 3, np.maximum(np.abs(X), np.abs(Y)))
    return T.finish(col, a, z=0.0, tex=256, ao_radius=7, ao_strength=0.7)[1][T.name + '.dds'][0]


# ------------------------------------------------------------------------------------------------------------------ stage 2
def lichen(name, v):
    T = kg.Field(name, 401 + 19 * v)
    a = T.cover(gaps=0.24)
    g = T.noise(34, 5, 1)
    f1, f2, idd = T.cells(3.6, 3, 1.0, bend=1.6)
    knob = sstep(0.62, 0.12, f1)
    old = np.clip(0.5 + 0.9 * T.noise(24, 4, 2) + 0.30 * (idd - 0.5), 0, 1)
    body = ramp(old, [(0, '#46572a'), (0.35, '#6c8440'), (0.65, '#97ad62'), (1, '#c2cc90')])
    body = tint(body, (1 + 0.30 * T.photo('moss', 30) + 0.16 * T.photo('pebble', 26)) * (0.88 + 0.18 * knob))
    cov = sstep(-0.30, 0.02, g + 0.34 * T.noise(8, 4, 4))
    soil = tint(lerp('#8d5232', '#6d3e28', 0.5 + 0.8 * T.noise(22, 4, 12)), 1 + 0.18 * T.photo('earth', 36))
    col = lerp(soil, body, cov)
    H = cov * (0.5 + 0.45 * knob * (0.5 + idd)) + 0.3 * T.noise(3, 3, 5)
    # whole colonies in ochre, orange and mint, with paler edges where they grow
    for seed, c1, c2, lim in ((21, '#d9ab34', '#9a7426', 0.36), (22, '#cf6a30', '#8f4426', 0.44), (23, '#dbe4c6', '#a3b492', 0.32)):
        q = T.noise(15, 4, seed) + 0.12 * T.noise(4, 3, seed + 10)
        m = sstep(lim, lim + 0.05, q) * cov
        ed = np.exp(-((q - lim - 0.05) / 0.05) ** 2)
        col = lerp(col, tint(lerp(c2, c1, np.clip(0.35 + 0.65 * ed + 0.25 * (idd - 0.5), 0, 1)), 1 + 0.26 * T.photo('moss', 22.5, 2)), 0.90 * m)
        H = H + 0.8 * m
    # rosettes: rings that grow outwards and die in the middle
    r1, _, rid = T.cells(11.0, 6, 1.0)
    r1 = r1 + 0.06 * T.noise(3.2, 3, 26)
    size = 0.20 + 0.16 * np.mod(rid * 53, 1)
    m = sstep(size, size - 0.06, r1) * (rid < 0.40) * sstep(-0.3, 0.0, g)
    ring = sstep(0.30, 0.80, r1 / size)
    c1 = np.where((np.mod(rid * 91.7, 1) < 0.5)[..., None], C('#e0b63c'), C('#dfe8cf'))
    col = lerp(col, tint(lerp('#8d9a62', c1, ring), 1 + 0.2 * T.photo('moss', 22.5, 4)), 0.90 * m)
    H = H + 0.6 * m * ring
    # cushions of moss
    m1, _, mid = T.cells(14, 9, 1.0)
    m1 = m1 + 0.05 * T.noise(3.5, 3, 10)
    cush = sstep(0.36, 0.20, m1) * (mid < 0.34) * sstep(-0.25, 0.05, g)
    col = lerp(col, tint(lerp('#4a7a28', '#9cc74e', sstep(0.32, 0.0, m1)), 1 + 0.28 * T.photo('moss', 22.5, 3)), 0.95 * cush)
    T.H = H + 2.4 * cush * np.clip(1 - (m1 / 0.37) ** 2, 0, 1)
    a = a * (0.30 + 0.70 * np.maximum(cov, cush))
    return T.done(col, a, None, rocks(T, a, 5, 31 + v, '#93674c'), ao_radius=7, ao_strength=0.65)


FEATURES = {'thaw': ('hz_ft_thaw_fields', 'MARTIAN_PLAINS', thaw, 6), 'lichen': ('hz_ft_lichen_fields', 'MARTIAN_PLAINS', lichen, 3)}

if __name__ == '__main__':
    kg.main('_hz_ft_mars', FEATURES)
