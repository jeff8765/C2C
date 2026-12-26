# -*- coding: utf-8 -*-
"""Open-Sky Fields (green Mars / Moon): long parcels of golden barley, green potato ridges, dark fallow and blue flax between
grass verges, a cart track, hedges as windbreak, straw bales on the stubble and a red harvester at work."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from patch import *       # noqa: E402,F401,F403
import trees_v2           # noqa: E402
import k_farm as kf       # noqa: E402

NAME = 'hz_impr_open_sky_fields'
TERRAINS = ['green_mars', 'grassland', 'plains']


def build(n=768):
    T = Tile(NAME, 74)
    f = kf.Fields(T)
    f.parcel(-41, 57, 84, 46, 3, 'grain', curve=2.0)
    f.parcel(48, 63, 76, 34, 2, 'potatoes', curve=1.5)
    f.parcel(-52, 12, 62, 34, 4, 'fallow', curve=1.5)
    f.parcel(32, 22, 100, 36, 3, 'grain', curve=2.5)
    f.parcel(-30, -27, 106, 32, 2, 'potatoes', curve=2.0)
    f.parcel(60, -25, 50, 44, 2, 'flax', along='v')
    f.parcel(-48, -68, 72, 36, 3, 'stubble', curve=1.0)
    f.parcel(38, -70, 88, 32, 2, 'grain', curve=2.0)
    f.track([(-92, -46), (-40, -48), (10, -48), (32, -50), (92, -52)], 3.0)
    f.track([(29, -50), (27, -25), (26, -2), (-16, 5), (-15, 30), (2, 40), (4, 92)], 2.6)
    col, a = f.done(reach=4.0)
    F = trees_v2.Foliage(NAME, ['leafy', 'birch', 'hedge', 'hedge'], seed=5, bark='#6b5442')
    kf.hedge(F, T, [(8, 86), (8, 46)], 3.6, 2, 5.0, 1, 0.10, trees=0.16)
    kf.hedge(F, T, [(-88, 32), (-50, 32), (-20, 33)], 3.8, 3, 5.0, 2, 0.08, trees=0.12, tree_kind=1)
    kf.hedge(F, T, [(-88, -8), (-40, -8), (10, -8)], 3.4, 2, 5.0, 3, 0.12, trees=0.08)
    P, B = Paint(3), Build(T)
    B.cell('hay', P.thatch('#d2b060', 32, 32), 32, 32)
    B.cell('red', P.metal('#b3392a', 32, 64, 5), 32, 24)
    B.cell('yellow', P.metal('#d9a92c', 32, 64, 12), 32, 24)
    B.cell('glass', P.plaster('#3d5a6b', 16, 16, foot=None), 16, 16)
    B.cell('dark', P.plaster('#2a2623', 16, 16, foot=None), 16, 16)
    for x, y, r in ((-70, -62, 10), (-58, -75, 80), (-44, -64, 30), (-30, -74, -20), (-24, -61, 60)):
        kf.bale(B, x, y, r)
    x, y = 30.0, 26.0                                                              # the harvester
    B.box3(x, y, 3, 8.5, 4.4, 4.6, 'red', 'red', base=False)
    W = B.frame(x, y, 3)
    hx, hy, _ = W(6.6, 0, 0)
    B.box3(hx, hy, 3, 2.2, 9.5, 1.8, 'yellow', 'yellow', base=False)
    hx, hy, _ = W(2.8, 0, 0)
    B.box3(hx, hy, 3, 2.4, 3.4, 2.0, 'glass', 'red', z=B.z + 4.6, base=False)
    return T.finish(col, a, F, B, tex=512, tree_shade=0.45, ao_radius=9)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
