# -*- coding: utf-8 -*-
"""Venus under terraforming (round 12, folder hz_ft_venus): three kinds of ground cover, three varieties each.

crust    Cooling Crust       in the shade of the great sunshield the plains set: rafts of black basalt, embers in the seams
snow     Carbon Snowfields   the air itself falls as snow: drifts of dry ice combed by the wind, dark rock looking out
basin    Temperate Basins    the last stage: a lake with beaches, meadows, small fields and groves

On TERRAIN_VENUS the engine paints the ground over everything that is blended, so all three have a hard, gritty edge (cut=True) and lie
at kg.CUT_Z, below the improvements (they once buried solar arrays). Every plate is a piece of a jigsaw puzzle (T.piece), so that neighbours
close up: with edges inside the plot the snowfields looked like floor tiles in the game.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from patch import *       # noqa: E402,F401,F403
import k_ground as kg     # noqa: E402


DUST = '#8a7430'          # between the yellow of VENUS and the browns of VENUS_LOWLANDS and VENUS_HIGHLANDS (python terrains.py table)


def stones(T, where, n, seed, col, big=4.0, dist=32, cap=None):
    B = kg.Build(T, n=128, z=T.z)
    img = Paint(7).stone(col, 96, 96, 7, 0.75, 0.16)
    B.cell('rock', img, 60, 60)
    rng = np.random.default_rng(seed)
    for x, y in T.scatter(n, dist, seed, np.clip(where, 0, 1), half=80):
        r = 2.0 + (big - 2.0) * rng.random() ** 1.4
        B.rock(x, y, r, r * (0.70 + 0.4 * rng.random()), 'rock', seed=int(x * 7 + y * 3) % 97, seg=6)
    return B


# ------------------------------------------------------------------------------------------------------------------ crust
def crust(name, v):
    T = kg.Field(name, 711 + 31 * v, z=kg.CUT_Z[v], north=0.0)
    X, Y = T.X, T.Y
    a = T.piece(soft=12, grit=9)                                                         # closed: gaps shone in the yellow of the ground
    f1, f2, idd = T.cells(25.0, 1, 1.0, bend=13)
    e = f2 - f1 + 0.040 * T.noise(6, 4, 2)                                               # 0 in the seams
    g1, g2, idg = T.cells(9.0, 2, 1.0, bend=5)                                           # finer cracks inside the rafts
    fine = g2 - g1 + 0.03 * T.noise(4, 3, 3)
    hot = np.clip(0.42 + 1.25 * T.noise(56, 4, 4), 0, 1)
    ang = idd * 6.283
    s = X * np.cos(ang) + Y * np.sin(ang) + 4.5 * T.noise(15, 4, 5)
    rope = (0.5 + 0.5 * np.sin(s * 2 * np.pi / 3.4)) * sstep(0.06, 0.30, e) * sstep(-0.25, 0.20, T.noise(26, 4, 6))
    tone = np.clip(0.5 + 0.6 * T.noise(30, 5, 7) + 0.5 * (idd - 0.5), 0, 1)
    rock = ramp(tone, [(0, '#2b2526'), (0.4, '#443a39'), (0.75, '#63544e'), (1, '#857064')])
    rock = tint(rock, 1 + 0.26 * T.photo('basalt', 36) + 0.14 * T.photo('pebble', 26) + 0.22 * (rope - 0.4))
    rust = sstep(0.16, 0.40, T.noise(24, 5, 8))
    rock = lerp(rock, tint('#8c4e2c', 1 + 0.2 * T.photo('basalt', 36)), 0.50 * rust)
    ash = sstep(0.10, 0.45, T.noise(40, 5, 9)) * sstep(0.10, 0.35, e)
    rock = lerp(rock, '#a8937e', 0.42 * ash)
    # seams: the wide ones still glow, the fine ones only near a hot place
    wide = 0.035 + 0.085 * hot
    seam = np.exp(-(np.clip(e, 0, 9) / wide) ** 2)
    thin = np.exp(-(np.clip(fine, 0, 9) / 0.045) ** 2) * sstep(0.62, 0.95, hot)
    knot = sstep(0.60, 0.78, f1) * sstep(0.66, 0.90, hot)                                # small pools where three rafts part
    glow = np.clip(np.maximum(np.maximum(seam, 0.75 * thin), knot) * sstep(0.12, 0.60, hot), 0, 1)
    skin = 0.5 + 0.5 * T.noise(5, 4, 10)
    fire = ramp(np.clip(glow * (0.78 + 0.35 * skin), 0, 1), [(0, '#000000'), (0.18, '#3c0a04'), (0.45, '#b8300a'), (0.72, '#ff7a1c'), (1, '#ffdf86')])
    dark = np.maximum(seam, 0.6 * np.exp(-(np.clip(fine, 0, 9) / 0.05) ** 2))
    col = tint(rock, 1 - 0.80 * dark)
    halo = np.clip(T.L.blur(glow, 3.0), 0, 1)
    T.H = 1.9 * sstep(0.01, 0.20, e) + 0.55 * rope + 0.45 * sstep(0.0, 0.14, fine) + 0.7 * T.noise(12, 4, 11) + 0.9 * (idd - 0.5)
    B = stones(T, a * sstep(0.12, 0.3, e), 4, 20 + v, '#51433f', 4.4)
    em = fire * glow[..., None] + 0.40 * halo[..., None] * C('#ff5a18') * (1 - glow[..., None])
    return T.done(col, a, None, B, cut=True, dust=DUST, dusty=0.55, emissive=em, ao_radius=8, ao_strength=0.75)


# ------------------------------------------------------------------------------------------------------------------ snow
def snow(name, v):
    T = kg.Field(name, 811 + 37 * v, z=kg.CUT_Z[v], north=0.0)
    X, Y = T.X, T.Y
    w = math.radians(-24 + 14 * v)                                                       # the wind
    s, t = X * math.cos(w) + Y * math.sin(w), -X * math.sin(w) + Y * math.cos(w)
    big = sc.fbm(s / 58.0, t / 34.0, 1.0, 5, 90 + v, 0.42)
    tail = sc.fbm(s / 40.0, t / 11.0, 1.0, 3, 95 + v)
    deep = np.clip(0.62 + 1.10 * big + 0.16 * tail, 0, 1.4)
    rim = T.corners(T.outline(bulge=14.0) + 9 * tail + 6 * T.noise(12, 4, 9))            # units inside; ends in tongues, down the wind
    e = np.maximum(np.abs(X), np.abs(Y))
    a = sstep(-5, 5, rim) * sstep(107.5, 104, e)
    wave = s / 6.4 + 2.1 * T.noise(38, 3, 2) + 0.40 * T.noise(11, 3, 3)
    q = wave - np.floor(wave)
    ripple = np.where(q < 0.72, q / 0.72, (1 - q) / 0.28) * sstep(0.42, 0.70, deep) * sstep(-0.45, 0.10, T.noise(40, 4, 4))
    body = ramp(np.clip(deep, 0, 1), [(0, '#c3c9d6'), (0.35, '#dfe5ee'), (0.7, '#f3f6fa'), (1, '#ffffff')])
    body = tint(body, 1 + 0.07 * T.photo('ice', 36) + 0.05 * tail)
    blue = sstep(0.05, 0.45, T.noise(28, 5, 5)) * (1 - 0.5 * sstep(0.6, 1.0, deep))
    body = lerp(body, '#b4cbe6', 0.42 * blue)
    # the ground looks through where the snow is thin: dark frosted rock
    thin = sstep(0.42, 0.24, deep + 0.16 * T.noise(6, 4, 6))
    rock = tint(lerp('#6d5446', '#94796a', 0.5 + 0.8 * T.noise(14, 4, 7)), 1 + 0.26 * T.photo('rock', 36))
    col = lerp(body, rock, 0.72 * thin + 0.22 * sstep(0.26, 0.10, deep + 0.10 * T.noise(8, 4, 1)))
    glint = sstep(0.86, 0.97, 0.5 + 0.5 * T.noise(2.4, 2, 8)) * (1 - thin)
    T.H = 7.5 * np.clip(deep, 0, 1.25) + 0.42 * ripple - 0.5 * thin
    B = stones(T, a * sstep(0.62, 0.42, deep), 8, 40 + v, '#5f4a41', 5.0, 24)
    return T.done(col, a, None, B, cut=True, emissive=0.10 * glint[..., None] * np.ones(3), ao_radius=12, ao_strength=0.65)


# ------------------------------------------------------------------------------------------------------------------ basin
LAKES = {0: [(-14, -6, 47, 27, 22), (40, 26, 18, 13, 30)], 1: [(16, 10, 40, 30, -28), (-36, -28, 20, 12, 12)], 2: [(-6, 16, 52, 22, -10), (22, -30, 20, 15, 40)]}
FIELDS = {0: [(46, -44, 34, 26, 14), (-56, 50, 30, 24, -20)], 1: [(-54, 42, 32, 30, 12), (52, -50, 30, 24, -16)], 2: [(-50, -42, 34, 28, -12), (56, 58, 28, 22, 18)]}


def basin(name, v, lakes=None, fields=None, trees=(7, 9)):
    """lakes=[]: meadows only, the ground of the versions with a path (hz_ft_venus_roads.py lays ponds beside the path)"""
    lakes, fields = LAKES[v] if lakes is None else lakes, FIELDS[v] if fields is None else fields
    T = kg.Field(name, 911 + 41 * v, z=kg.CUT_Z[v % 3], north=0.0)
    X, Y = T.X, T.Y
    a = T.piece(soft=10, grit=9)
    pond, depth, d0 = np.zeros(X.shape), np.zeros(X.shape), np.full(X.shape, -9.0 if lakes else -60.0)
    for cx, cy, rx, ry, rot in lakes:
        c, z = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        p, q = (X - cx) * c + (Y - cy) * z, -(X - cx) * z + (Y - cy) * c
        d0 = np.maximum(d0, (1 - np.hypot(p / rx, q / ry)) * min(rx, ry))
    d = d0 + 9.5 * T.noise(38, 5, 1) + 2.0 * T.noise(8, 3, 2)                              # > 0 in the water, in units
    pond, depth = sstep(-0.6, 0.6, d), np.clip(d / 22.0, 0, 1)
    beach = sstep(-6.5, -3.0, d + 2.2 * T.noise(14, 3, 3)) * (1 - pond)
    wet = np.exp(-((d + 1.0) / 1.2) ** 2) * (1 - pond)
    # meadows: grass that turns to flowers and to dry gold on the rises
    n1 = T.noise(34, 5, 4)
    grass = ramp(np.clip(0.5 + 0.9 * n1, 0, 1), [(0, '#3f6a2a'), (0.4, '#5f8a35'), (0.7, '#86a645'), (1, '#b4b45c')])
    grass = tint(grass, 1 + 0.26 * T.photo('grass', 36) + 0.14 * T.photo('moss', 26))
    lush = sstep(-16, -6, d + 4 * T.noise(16, 3, 5))
    grass = lerp(grass, tint('#4c8436', 1 + 0.26 * T.photo('grass', 36)), 0.6 * lush)
    b1, _, bid = T.cells(3.0, 6, 1.0)
    bloom = sstep(0.42, 0.25, b1) * (bid < 0.55) * sstep(0.12, 0.34, T.noise(22, 4, 7))
    hue = T.noise(30, 3, 8)
    grass = lerp(grass, np.where((hue > 0)[..., None], C('#e6c545'), C('#e8e2ee')), 0.72 * bloom)
    land = 1.6 * T.noise(30, 4, 9) * sstep(-2, -15, d)                          # the land runs down to the water and through under the fields:
    H = land + 0.35 * T.noise(5, 3, 10) * sstep(-1, -6, d)                      # a step there would be shaded as a hard black outline
    col = grass
    # small fields with hedges
    hedge = np.zeros(X.shape)
    crops = [('#c9b24a', '#a58c34'), ('#6f9a3a', '#4c7a2c'), ('#8a6540', '#6b4c30'), ('#b7bf5c', '#8f9d44')]
    for i, (cx, cy, w, h, rot) in enumerate(fields):
        c, z = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        p, q = (X - cx) * c + (Y - cy) * z + 1.2 * T.noise(16, 3, 11), -(X - cx) * z + (Y - cy) * c + 1.2 * T.noise(16, 3, 12)
        on = (np.abs(p) < w / 2) & (np.abs(q) < h / 2) & (d < -7)
        half = (p > 0).astype(int)
        for k in (0, 1):
            m = on & (half == k) & (np.abs(p) > 0.7)
            c1, c2 = crops[(i * 2 + k + v) % 4]
            u = q if (i + k) % 2 else p
            row = 0.5 + 0.5 * np.cos(u * 2 * np.pi / 1.75 + 0.9 * T.noise(12, 3, 18))
            col = np.where(m[..., None], tint(lerp(lerp(c2, c1, 0.5), lerp(c2, c1, row), 0.52), 1 + 0.26 * T.photo('earth', 26) + 0.12 * T.noise(11, 4, 19)), col)
            H = np.where(m, land + 0.14 * row, H)
        rim = np.maximum(np.abs(p) - w / 2, np.abs(q) - h / 2)
        hedge = np.maximum(hedge, np.exp(-((rim - 0.9) / 0.9) ** 2) * (d < -6) * sstep(-0.5, -0.1, T.noise(9, 3, 13)))
    col = lerp(col, tint('#44702e', 1 + 0.3 * T.photo('moss', 22)), 0.8 * hedge)
    H = H + 0.5 * hedge
    sand = tint(lerp('#e8d3a0', '#cfae78', 0.5 + 0.8 * T.noise(12, 3, 14)), 1 + 0.12 * T.photo('sand', 36))
    col = lerp(col, sand, beach)
    col = lerp(col, '#a98a5c', 0.6 * wet)
    water = ramp(depth, [(0.0, '#8fd0c0'), (0.10, '#4fb3b4'), (0.35, '#2a86a0'), (0.75, '#1c5f86'), (1.0, '#174c74')])
    water = lerp(water, '#d8eef4', 0.34 * sstep(0.10, 0.60, sc.fbm(X / 56.0, Y / 14.0, 1.0, 4, 60 + v)))
    water = lerp(water, '#f2fbfa', 0.65 * np.exp(-((d - 1.1) / 0.55) ** 2) * sstep(-0.2, 0.3, T.noise(10, 3, 15)))
    col = lerp(col, water, pond)
    T.H = H * (1 - pond) - 0.20 * pond + 0.10 * beach
    land = np.clip(a * (d < -9) * (1 - np.clip(hedge * 2, 0, 1)), 0, 1)
    for cx, cy, w, h, rot in fields:
        land = land * (np.hypot(X - cx, Y - cy) > 0.62 * max(w, h))
    F = kg.plants('hz_ft_temperate_basins', ['leafy', 'hedge', 'leafy'], 15, v, palettes={0: ('#35591f', '#a2cb5c', '#5a4632'), 1: ('#355a22', '#8fbc50', '#4a3a28'), 2: ('#4d6a22', '#c6d468', '#5a4632')})
    rng = np.random.default_rng(80 + v)
    for i, (x, y) in enumerate(T.scatter(trees[0], 17, 16, land * sstep(-0.2, 0.2, T.noise(44, 3, 17)), half=84)):
        k = 0.85 + 0.35 * rng.random()
        F.leafy(x, y, T.z, 14.0 * k, 8.4 * k, 5, (0, 2)[i % 2], tone=1.22)
    for x, y in T.scatter(trees[1], 9, 18, land, half=88):
        F.bush(x, y, T.z, 2.7 + 1.4 * rng.random(), 1, tone=1.15)
    return T.done(col, a, F, None, cut=True, dust=DUST, dusty=0.40, tree_shade=0.40, ao_radius=8, ao_strength=0.65)


FEATURES = {'crust': ('hz_ft_cooling_crust', 'VENUS', crust), 'snow': ('hz_ft_carbon_snowfields', 'VENUS', snow),
            'basin': ('hz_ft_temperate_basins', 'VENUS', basin)}

if __name__ == '__main__':
    kg.main('_hz_ft_venus', FEATURES)          # sources: hz_ft_venus_roads.py makes the models of the game from them, out_v2/hz_ft_venus
