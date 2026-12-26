# -*- coding: utf-8 -*-
"""Mica: a pale granite outcrop with thick books of glittering bronze and silver sheets standing out of it, loose shining
sheets on the ground."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from patch import *       # noqa: E402,F401,F403
import k_mineral as km    # noqa: E402
import k_plant as kp      # noqa: E402

NAME = 'hz_bn_mica'
TERRAINS = ['tundra', 'plains', 'taiga']
ZOOM = 1.45


def build(n=768):
    O = km.Ore(NAME, 355, n)
    L, X, Y = O.L, O.X, O.Y
    for x, y, r, h in ((-23, 17, 14, 21), (-6, 26, 14, 28), (14, 25, 14, 24), (31, 12, 11, 16), (-36, 2, 9, 11), (4, 8, 13, 13), (22, 2, 9, 8)):
        O.block(x, y, r, h)
    O.rubble(26, 1.2, 3.6, 24, 46)
    H = O.land(crack=0.7, period=8.5)
    rock = O.rock('#a39388', '#dccfc3', 'pebble', 22)
    f1, _, idd = sc.cells(X, Y, 1 / 1.6, 71, 1.0)
    rock = lerp(rock, '#5b5350', 0.5 * (idd < 0.18) * sstep(0.45, 0.25, f1))                                              # dark and bright grains of granite
    rock = lerp(rock, '#fff6e6', 0.6 * (idd > 0.90) * sstep(0.45, 0.25, f1))
    g1, g2, gid = sc.cells(X, Y, 1 / 1.9, 72, 1.0)
    glint = (gid < 0.09) * sstep(0.04, 0.12, g2 - g1) * sstep(50, 26, np.hypot(X, Y + 6)) * (1 - O.on)
    col = O.mix(O.ground('#7d7560', '#a09880', 'pebble'), rock)
    col = lerp(col, lerp('#c9a868', '#fff3cf', gid * 11), 0.9 * glint)
    B = O.build(z=1.6)
    B.cell('top', km.solid(km.mica_sheet(96, 1, ('#a5813f', '#fff0c4'))), 80, 80)
    B.cell('top2', km.solid(km.mica_sheet(96, 5, ('#8f949c', '#ffffff'))), 80, 80)
    B.cell('side', km.solid(km.edges(32, 64, 1, ('#5b431f', '#f0d692'))), 60, 28)
    B.cell('side2', km.solid(km.edges(32, 64, 2, ('#4f535a', '#e9edf2'))), 60, 28)

    def book(x, y, r, m, kind, tilt, az, dz=0.0, s=1, th=1.25):
        z = O.at(x, y) + dz
        km.plates(B, x, y, z, r, m, th, 'top' + kind, 'side' + kind, tilt, az, turn=0.3 * s, seed=s)
        O.T.B = np.where(np.hypot(X - x, Y - y) < 0.9 * r, np.maximum(O.T.B, m * th * 0.8 + dz), O.T.B)
    book(-14, 7, 12.5, 11, '', 0.52, -1.25, -1.0, 1)
    book(9, 6, 10.5, 9, '2', 0.60, -0.75, -3.0, 2)
    book(25, 1, 9.0, 8, '', 0.45, -1.9, -2.0, 3)
    book(-31, -3, 8.0, 7, '2', 0.42, -0.9, -2.5, 4)
    book(-1, 20, 9.0, 8, '2', 0.55, -1.5, -6.0, 5)
    for x, y, r, k, t, a in ((-19, -23, 6.4, '', 0.12, 1.0), (4, -20, 5.6, '2', 0.16, 4.0), (19, -26, 6.8, '', 0.10, 2.2), (34, -16, 4.6, '2', 0.14, 0.4), (-6, -31, 4.4, '', 0.2, 5.2)):
        km.plates(B, x, y, B.z + 0.5, r, 2, 0.7, 'top' + k, 'side' + k, t, a, seed=int(10 * r), shrink=0.8, shift=2.4)
        O.T.B = np.where(np.hypot(X - x, Y - y) < 0.9 * r, 1.4, O.T.B)
    return O.finish(col, B, nvert=640)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
