# -*- coding: utf-8 -*-
"""Open-Air Township (green Mars / Moon): ten steep-roofed houses with glazed porches round a green, a meeting hall with a small
belfry, a water tower, kitchen gardens behind the houses, lanes, trees - and no dome."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from patch import *       # noqa: E402,F401,F403
import trees_v2           # noqa: E402
import k_farm as kf       # noqa: E402

NAME = 'hz_impr_open_air_township'
TERRAINS = ['green_mars', 'grassland', 'green_moon']

# x, y, turn (ridge direction), length, depth, eave, ridge, wall, roof;  the front faces the green
HOUSES = [(-44, 39, 8, 21, 14, 7.5, 16.5, 'timber', 'red'), (-14, 47, 2, 19, 13, 7.0, 15.5, 'white', 'slate'),
          (44, 37, -12, 21, 14, 7.5, 16.5, 'stone', 'red'), (63, 10, 86, 20, 13, 7.0, 15.5, 'white', 'green'),
          (56, -22, 74, 20, 14, 7.5, 16.0, 'timber', 'slate'), (32, -47, 12, 21, 13, 7.0, 15.5, 'white', 'red'),
          (2, -54, -3, 19, 13, 7.0, 15.0, 'stone', 'green'), (-29, -47, -10, 20, 13, 7.0, 15.5, 'timber', 'red'),
          (-58, -24, -78, 20, 13, 7.0, 15.5, 'white', 'slate'), (-64, 9, 92, 19, 13, 7.0, 15.0, 'stone', 'red')]


def build(n=768):
    T = Tile(NAME, 152)
    f = kf.Fields(T)
    f.wob = (0.8 * T.noise(26, 3, 201), 0.8 * T.noise(26, 3, 202))
    for x, y, w, d, rot, kind in ((-52, 66, 26, 15, 6, 'cabbage'), (-14, 71, 26, 14, 2, 'potatoes'), (46, 63, 28, 15, -10, 'cabbage'), (82, 14, 12, 24, 0, 'potatoes'),
                                  (78, -30, 14, 24, -8, 'grain'), (38, -73, 28, 14, 10, 'potatoes'), (0, -78, 24, 13, -2, 'cabbage'), (-36, -73, 26, 14, -9, 'grain'),
                                  (-80, -30, 13, 24, 10, 'potatoes'), (-84, 14, 11, 24, 0, 'cabbage')):
        f.parcel(x, y, w, d, rot, kind, corner=1.5)
    ring = [(-34, 16), (-8, 26), (24, 20), (39, 0), (28, -24), (0, -32), (-28, -24), (-38, -4), (-34, 16)]
    f.track(ring, 2.9, '#b79a76')
    for x, y, rot, w, d, *_ in HOUSES:                                                            # a path from each door to the lane
        q = min(ring, key=lambda p: math.hypot(p[0] - x, p[1] - y))
        f.track([(x, y), ((x + q[0]) / 2 + 1, (y + q[1]) / 2 - 1), q], 1.7, '#b79a76')
    f.track([(20, 21), (22, 50), (20, 92)], 2.9, '#b79a76')
    f.track([(-3, -32), (-14, -62), (-16, -92)], 2.9, '#b79a76')
    f.yard(1, -4, 15, 12, '#c2ab88', 4.0)
    col, a = f.done(reach=5.0)
    P, B = Paint(11), Build(T)
    win = [(0.14, 0.30, 0.13, 0.34), (0.80, 0.30, 0.13, 0.34)]
    door = [(0.46, 0.24, 0.13, 0.76)]
    B.cell('timber', P.openings(P.planks('#9a6b42', 96, 192, 9), win, door), 58, 30)
    B.cell('timber_e', P.openings(P.planks('#9a6b42', 96, 96, 11), [(0.5, 0.32, 0.18, 0.16), (0.5, 0.62, 0.26, 0.20)]), 36, 40)
    B.cell('white', P.openings(P.plaster('#ece3d0', 96, 192), win, door, door='#3f6a7a'), 58, 30)
    B.cell('white_e', P.openings(P.plaster('#ece3d0', 96, 96), [(0.5, 0.32, 0.18, 0.16), (0.5, 0.62, 0.26, 0.20)]), 36, 40)
    B.cell('stone', P.openings(P.stone('#b5a78f', 96, 192, 8, 0.7, 0.16), win, door), 58, 30)
    B.cell('stone_e', P.openings(P.stone('#b5a78f', 96, 96, 8, 0.7, 0.16), [(0.5, 0.32, 0.18, 0.16), (0.5, 0.62, 0.26, 0.20)]), 36, 40)
    B.cell('red', P.shingles('#a8492f', 64, 128, 9), 52, 34)
    B.cell('slate', P.shingles('#5d6873', 64, 128, 9), 52, 34)
    B.cell('green', P.shingles('#587a4a', 64, 128, 9), 52, 34)
    gl = P.plaster('#b3d3d8', 48, 64, foot=None)
    yy, xx = np.mgrid[0:48, 0:64]
    gl[..., :3] = np.where(((np.mod(xx, 16) < 3) | (np.mod(yy, 23) < 3))[..., None], 0.95, gl[..., :3])
    B.cell('glass', gl, 30, 24)
    B.cell('hall', P.openings(P.plaster('#e6d7b6', 96, 224), [(0.12, 0.26, 0.08, 0.42), (0.28, 0.26, 0.08, 0.42), (0.72, 0.26, 0.08, 0.42), (0.88, 0.26, 0.08, 0.42)],
                              [(0.5, 0.20, 0.13, 0.80)], door='#7a3b26'), 74, 32)
    B.cell('tank', P.planks('#a97b4e', 48, 96, 14, upright=True), 40, 22)
    B.cell('fence', P.fence('#b49a74', 32, 128, 8, 2), 70, 14)
    B.cell('chim', P.stone('#a08a78', 32, 32, 6), 14, 14)
    for i, (x, y, rot, w, d, eave, ridge, wall, roof) in enumerate(HOUSES):
        toward = -x * -math.sin(math.radians(rot)) + -y * math.cos(math.radians(rot))               # does the back face the green? then turn round
        r = rot if toward < 0 else rot + 180
        B.house(x, y, r, w, d, eave, ridge, wall, wall + '_e', roof, over=1.1)
        g = B.frame(x, y, r)
        px, py, _ = g(-0.02 * w, -d / 2.0 - 2.3, 0)
        B.box3(px, py, r, 6.0, 4.4, 5.2, 'glass', 'glass', base=False, tone=1.05)                      # glazed porch: the air is still thin
        cx, cy, _ = g(0.30 * w, 1.6, 0)
        B.box3(cx, cy, r, 1.9, 1.9, 5.0, 'chim', 'chim', z=B.z + ridge - 3.0, base=False, stamp=False)
        if i % 2 == 0:
            p, q = np.array(g(-w / 2 - 3, d / 2 + 4, 0)[:2]), np.array(g(w / 2 + 3, d / 2 + 4, 0)[:2])
            B.card(p, q, B.z - 0.4, B.z + 2.6, 'fence')
    B.house(3, 3, 4, 27, 14, 8.5, 17.0, 'hall', 'white_e', 'slate', over=1.2)                              # meeting hall on the green
    B.box3(12.5, 3.7, 4, 4.4, 4.4, 8.0, 'white_e', 'slate', z=B.z + 13.0, base=False, stamp=False)
    B.post(12.5, 3.7, 6.5, 3.4, 'red', seg=4, r1=0.0, z=B.z + 21.0, base=False, stamp=False)
    x, y = -36.0, 70.0                                                                                      # water tower
    for u, v in ((-2.6, -2.6), (2.6, -2.6), (2.6, 2.6), (-2.6, 2.6)):
        B.post(x + u, y + v, 13.0, 0.55, 'tank', seg=3, stamp=False)
    B.post(x, y, 8.0, 5.0, 'tank', seg=9, z=B.z + 12.0, base=False, stamp=False)
    B.post(x, y, 3.6, 5.6, 'slate', seg=9, r1=0.0, z=B.z + 20.0, base=False, stamp=False)
    T.B = np.where(np.hypot(T.X - x, T.Y - y) < 4.5, 20.0, T.B)
    F = trees_v2.Foliage(NAME, ['leafy', 'birch', 'larch', 'hedge'], seed=5, bark='#6b5442')
    rng = np.random.default_rng(8)
    for x, y, k in ((-20, 13, 0), (24, 5, 1), (-14, -17, 0), (18, -20, 0), (-31, 58, 1), (18, 36, 2), (74, 34, 2), (70, 52, 0), (80, -8, 1), (56, -46, 0),
                    (17, -66, 1), (-18, -66, 2), (-58, -52, 0), (-78, -8, 2), (-72, 32, 0), (30, 58, 1), (-84, 50, 2), (-82, -62, 1)):
        h = 15 + 6 * rng.random()
        if k == 2:
            F.conifer(x, y, 2.5, h + 5, 5.6, layers=5, which=2, start=0.2)
        else:
            F.leafy(x, y, 2.5, h, 5.8 + rng.random(), layers=4, which=k, tone=1.05)
    kf.hedge(F, T, [(-88, 82), (-50, 84), (-8, 83)], 3.0, 3, 5.0, 2, 0.15)
    return T.finish(col, a, F, B, tex=512, tree_shade=0.45, ao_radius=9)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
