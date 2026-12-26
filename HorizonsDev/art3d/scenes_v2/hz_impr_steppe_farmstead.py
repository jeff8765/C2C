# -*- coding: utf-8 -*-
"""Steppe Farmstead (green Mars / Moon): a long red barn, an open hay barn, a white farmhouse and a silo round an earth yard,
a fenced paddock with shaggy cattle, a few small fields and a windbreak."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from patch import *       # noqa: E402,F401,F403
import trees_v2           # noqa: E402
import k_farm as kf       # noqa: E402

NAME = 'hz_impr_steppe_farmstead'
TERRAINS = ['green_mars', 'grassland', 'plains']


def build(n=768):
    T = Tile(NAME, 85)
    f = kf.Fields(T)
    f.parcel(-56, -64, 58, 38, 3, 'grain', curve=1.5)
    f.parcel(10, -68, 64, 34, 3, 'potatoes', curve=1.5)
    f.parcel(64, -62, 36, 42, 3, 'cabbage', along='v')
    f.parcel(-57, 62, 56, 42, 3, 'stubble', curve=1.0)
    f.parcel(56, 64, 58, 36, 3, 'grain', curve=1.5)
    f.parcel(56, 2, 60, 58, 2, 'pasture')
    f.yard(-26, 6, 50, 33)
    f.track([(-92, -40), (-40, -41), (20, -44), (92, -39)], 3.0)
    f.track([(-12, -42), (-10, -28), (-14, -10)], 3.0)
    f.track([(4, 20), (10, 40), (12, 92)], 2.6)
    col, a = f.done(reach=4.0)
    P, B = Paint(7), Build(T)
    red = P.planks('#a8452f', 128, 256, 22, upright=True)
    B.cell('barn', P.openings(red, doors=[(0.5, 0.18, 0.15, 0.82)], windows=[(0.16, 0.36, 0.07, 0.26), (0.32, 0.36, 0.07, 0.26), (0.68, 0.36, 0.07, 0.26), (0.84, 0.36, 0.07, 0.26)],
                              door='#d9cfbb', frame='#efe8d8'), 116, 40)
    B.cell('barn_e', P.openings(P.planks('#a8452f', 128, 128, 14, upright=True), doors=[(0.5, 0.52, 0.42, 0.48)], windows=[(0.5, 0.24, 0.14, 0.16)], door='#8d3826', frame='#efe8d8'), 60, 60)
    B.cell('tin', P.metal('#a7b0b3', 64, 128, 22), 72, 40)
    B.cell('white', P.openings(P.plaster('#ece4d2', 128, 256), windows=[(0.16, 0.30, 0.10, 0.36), (0.36, 0.30, 0.10, 0.36), (0.82, 0.30, 0.10, 0.36)], doors=[(0.59, 0.26, 0.10, 0.74)]), 88, 36)
    B.cell('white_e', P.openings(P.plaster('#ece4d2', 128, 128), windows=[(0.5, 0.30, 0.16, 0.18), (0.28, 0.62, 0.15, 0.22), (0.72, 0.62, 0.15, 0.22)]), 48, 48)
    B.cell('slate', P.shingles('#5d5f66', 64, 128, 9), 64, 40)
    B.cell('hay', P.thatch('#d6b566', 64, 64), 40, 40)
    B.cell('wood', P.planks('#8a6a48', 64, 128, 10, upright=True), 48, 32)
    B.cell('silo', P.metal('#c4c9c8', 64, 64, 9), 40, 40)
    B.cell('coat', P.stone('#6b3f26', 32, 32, 5, 0.9, 0.3), 24, 24)
    B.cell('coat2', P.stone('#d8cdb8', 32, 32, 3, 0.7, 0.45), 24, 24)
    B.cell('fence', P.fence('#9a8260', 32, 128, 6, 2), 96, 24)
    B.house(-38, 22, 3, 46, 17, 9.5, 18.5, 'barn', 'barn_e', 'tin', over=1.6)
    B.house(-58, -10, 96, 24, 14, 8.0, 14.5, 'wood', 'hay', 'tin', over=1.8)
    B.house(4, 6, 88, 20, 13, 7.5, 14.0, 'white', 'white_e', 'slate', over=1.2)
    B.box3(3, 11, 88, 2.0, 2.0, 16.5, 'white_e', 'slate', base=False, stamp=False)
    B.post(-68, 24, 21, 4.6, 'silo', seg=9, r1=4.6)
    for x, y, r in ((-30, -16, 20), (-26, -21, 70), (-33, -22, -15)):
        kf.bale(B, x, y, r)
    corners = [(27, -26), (85, -24), (84, 30), (26, 29)]                                   # paddock fence
    for k in range(4):
        p, q = np.array(corners[k], float), np.array(corners[(k + 1) % 4], float)
        m = 3
        for i in range(m):
            B.card(p + (q - p) * i / m, p + (q - p) * (i + 1) / m, B.z - 0.5, B.z + 4.0, 'fence')
    rng = np.random.default_rng(6)
    for i, (x, y) in enumerate(((40, 12), (52, 2), (47, -12), (64, 16), (70, -4), (60, -15), (75, 12))):
        kf.cow(B, x, y, rng.uniform(0, 360), 1.55 + 0.3 * rng.random(), 'coat' if i % 3 else 'coat2', graze=rng.random() < 0.6)
    F = trees_v2.Foliage(NAME, ['leafy', 'birch', 'hedge', 'hedge'], seed=5, bark='#6b5442')
    kf.hedge(F, T, [(-86, 38), (-50, 39), (-8, 39)], 3.8, 2, 5.0, 2, 0.08, trees=0.20)
    kf.hedge(F, T, [(88, 42), (56, 43), (22, 41)], 3.6, 3, 5.0, 3, 0.10, trees=0.10, tree_kind=1)
    for x, y, h in ((18, 16, 19), (19, -14, 17), (-76, 2, 18)):
        F.leafy(x, y, 2.5, h, 6.5, layers=4, which=0, tone=1.05)
    return T.finish(col, a, F, B, tex=512, tree_shade=0.45, ao_radius=9)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
