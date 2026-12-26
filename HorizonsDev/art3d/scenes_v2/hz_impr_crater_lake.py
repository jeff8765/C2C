# -*- coding: utf-8 -*-
"""Crater Lake (green Mars / Moon): an old impact crater filled with water. The low rust-red rim is a sculpted ring, grown over
with grass outside; reeds, a jetty with a boat, a pump house with its pipe on the southern shore."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from patch import *       # noqa: E402,F401,F403
import sculpt as sc       # noqa: E402
import trees_v2           # noqa: E402

NAME = 'hz_impr_crater_lake'
TERRAINS = ['green_mars', 'grassland', 'green_moon']
WATER = 1.6


def build(n=640):
    L = sc.Land(min(n, 640), 186.0, 118)
    X, Y = L.X, L.Y
    a = np.arctan2(Y + 1, X)
    r = np.hypot(X, Y + 1) * (1 + 0.05 * np.sin(2 * a + 0.6) + 0.04 * np.sin(5 * a + 2) + 0.05 * L.noise(26, 4, 1))
    top = 9.5 + 3.4 * np.cos(a - 1.4) + 1.8 * L.noise(24, 4, 2)                              # the rim is higher in the north
    gap = np.exp(-((np.abs(a + 1.95)) / 0.30) ** 2)                                         # lowered where the jetty stands
    top = top * (1 - 0.62 * gap)
    inside = -4.5 + (top + 4.5) * sstep(41, 63, r) ** 1.15
    outside = top * np.clip(1 - sstep(62, 88, r), 0, 1) ** 1.35
    H = np.where(r < 62.5, inside, outside)
    H = L.blur(H, 1.1) + 0.5 * L.noise(5, 4, 3) * sstep(38, 56, r) + 0.8 * (L.ridges(14, 4, 4) - 0.5) * sstep(46, 60, r) * sstep(86, 70, r)
    wet = sstep(WATER + 0.5, WATER - 0.1, H) * sstep(66, 60, r)
    bed = H
    L.H = np.maximum(H, np.where(r < 60, WATER, -99))
    ins = L.outline(87, 0.07, 1 / 40.0)
    L.foot(ins, 12, top=2, low=-8, rise=0.6)
    P_, N = L.pts()
    rock = tint(lerp('#96553a', '#b87450', 0.5 + 0.9 * L.noise(11, 4, 5)), 1 + 0.22 * L.photo('crag', 34) + 0.12 * L.photo('pebble', 26))
    grass = tint(lerp('#6d7d22', '#8f9a36', 0.5 + 0.9 * L.noise(13, 4, 6)), 1 + 0.22 * L.photo('grass', 32) + 0.12 * L.photo('scrub', 40))
    steep = sstep(0.93, 0.80, N[..., 2] + 0.07 * L.noise(7, 4, 7))
    col = lerp(grass, rock, np.clip(0.95 * steep + 0.50 * sstep(0.1, 0.5, L.noise(15, 5, 8)) * sstep(3, 7, L.H), 0, 1))
    shore = sstep(WATER + 2.6, WATER + 0.6, H) * sstep(66, 60, r)
    col = lerp(col, tint('#7a6a3c', 1 + 0.2 * L.photo('earth', 26)), 0.85 * shore)                 # damp bank
    depth = np.clip((WATER - bed) / 5.5, 0, 1)
    water = ramp(depth, [(0, '#6b9488'), (0.22, '#48808a'), (0.6, '#356a7c'), (1, '#2c5a6e')])
    water = tint(water, 1 + 0.05 * L.noise(9, 3, 9))
    wind = sstep(0.18, 0.55, L.noise(16, 4, 10) + 0.12 * np.sin(Y * 1.1 + 2.0 * L.noise(12, 3, 11)))
    water = lerp(water, '#7ca4ae', 0.30 * wind)
    col = lerp(col, water, wet)
    T = Tile(NAME, 118, n=L.n)
    T.L, T.H = L, L.H                                                                             # buildings and trees shade the same land
    P, B = Paint(4), Build(T)
    B.cell('deck', P.planks('#a88a62', 64, 128, 12, upright=True), 48, 32)
    B.cell('wood', P.planks('#7b5d40', 64, 64, 6), 32, 32)
    B.cell('wall', P.openings(P.plaster('#d9cfb8', 96, 128), windows=[(0.26, 0.30, 0.16, 0.30)], doors=[(0.68, 0.24, 0.20, 0.76)]), 56, 36)
    B.cell('end', P.plaster('#d9cfb8', 96, 96), 40, 40)
    B.cell('roof', P.shingles('#5c7f86', 64, 96, 8), 48, 32)
    B.cell('pipe', P.metal('#b8bfc0', 32, 32, 4), 20, 20)
    B.cell('reed', P.blades('#55702a', '#b3b85a', 64, 64, 46, 0.25, '#6b4526', 14), 60, 60)
    B.cell('boat', P.planks('#b34a32', 32, 64, 4), 32, 20)

    def ground(x, y):
        return T.at(bed, x, y)
    z0 = WATER + 1.4
    for k in range(4):                                                                               # jetty running north into the lake
        x, y = -21 + 0.6 * k, -44 + 7.6 * k
        B.box3(x, y, 85, 7.8, 4.2, 0.6, 'wood', 'deck', z=z0, base=False, stamp=False)
        for s in (-1.8, 1.8):
            B.post(x + s, y, z0 + 0.9 - B.z, 0.45, 'wood', seg=3, base=True, stamp=False)
    B.box3(-14.5, -26, 80, 9.0, 3.2, 1.6, 'boat', 'wood', z=WATER - 0.2, base=False, stamp=False)
    hx, hy = 30.0, -63.0
    zb = float(ground(hx, hy))
    keep, B.z = B.z, max(zb - 0.6, 1.0)
    B.house(hx, hy, 12, 17, 12, 7.0, 12.0)
    B.z = keep
    for k in range(3):                                                                               # pipe from the pump house into the water
        t0, t1 = k / 5.0, (k + 1) / 5.0
        p, q = (24 - 6 * t0, -56 + 22 * t0), (24 - 6 * t1, -56 + 22 * t1)
        zp = max(float(ground(*p)), WATER) + 0.7
        B.box3((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])), 5.0, 1.3, 1.1, 'pipe', 'pipe', z=zp - 0.4, base=False, stamp=False)
    rng = np.random.default_rng(5)
    F = trees_v2.Foliage(NAME, ['birch', 'larch', 'hedge'], seed=6, bark='#8a8078')
    n_reed = 0
    for x, y in T.scatter(400, 5.0, 3, sstep(WATER - 2.6, WATER - 0.8, bed) * sstep(WATER + 1.4, WATER + 0.3, bed) * sstep(-0.1, 0.35, L.noise(30, 3, 12)) * sstep(66, 60, r)):
        if n_reed < 34 and not (-30 < x < -8 and y < -10):
            keep, B.z = B.z, WATER
            B.cross(x, y, 7 + 2 * rng.random(), 5.5 + 2 * rng.random(), 'reed', turn=rng.random() * 3)
            B.z = keep
            n_reed += 1
    for x, y in T.scatter(13, 17, 5, sstep(64, 70, r) * sstep(84, 78, r) * sstep(-0.3, 0.2, L.noise(40, 3, 13))):
        z = T.at(L.H, x, y)
        if abs(x - hx) < 17 and abs(y - hy) < 14:
            continue
        if rng.random() < 0.5:
            F.leafy(x, y, z - 0.3, 17 + 5 * rng.random(), 5.4, layers=4, which=0, start=0.32, trunk=0.5, tone=1.05)
        else:
            F.conifer(x, y, z - 0.3, 21 + 6 * rng.random(), 5.2, layers=5, which=1, start=0.24)
    col = F.shade(L, col, 0.40)
    L.D = T.B                                                                                       # the light also sees the buildings
    parts, tex = L.finish(NAME, col, nvert=620, vweight=1 + 1.5 * sstep(3, 9, L.H), uvwarp=0.0, ambient=0.52, ao_strength=0.7)
    B.finish(parts, tex)
    F.finish(parts, tex)
    return parts, tex


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
