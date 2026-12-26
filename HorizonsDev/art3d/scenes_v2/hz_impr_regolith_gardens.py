# -*- coding: utf-8 -*-
"""Regolith Gardens (green Moon / green Mars): raised beds of dark compost earth inside low walls of grey regolith blocks, raked
grey paths, a compost shed, a water tank with pipes, and a glazed frame for seedlings."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from patch import *       # noqa: E402,F401,F403
import trees_v2           # noqa: E402

NAME = 'hz_impr_regolith_gardens'
TERRAINS = ['green_moon', 'green_mars', 'grassland']

# beds: centre x, y, width, depth, crop
BEDS = [(-52, 50, 46, 17, 'kale'), (-52, 26, 46, 17, 'carrot'), (-52, 2, 46, 17, 'lettuce'), (-52, -22, 46, 17, 'bean'), (-52, -46, 46, 17, 'beet'),
        (3, 50, 46, 17, 'bean'), (3, 26, 46, 17, 'beet'), (3, -22, 46, 17, 'kale'), (3, -46, 46, 17, 'lettuce'),
        (54, 26, 38, 17, 'lettuce'), (54, 2, 38, 17, 'carrot'), (54, -22, 38, 17, 'flower')]
CROP = {'kale': ('#4a7a5c', '#9cc0a4', 6.0), 'carrot': ('#4f8f2c', '#93c84c', 3.2), 'lettuce': ('#7fae34', '#c9e268', 5.0),
        'bean': ('#437a2a', '#86b646', 4.2), 'beet': ('#6b3040', '#b5506a', 4.6), 'flower': ('#d9762a', '#f2c23c', 3.6)}


def box_sd(X, Y, cx, cy, w, d):
    qx, qy = np.abs(X - cx) - w / 2.0, np.abs(Y - cy) - d / 2.0
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0)


def build(n=768):
    T = Tile(NAME, 96)
    X, Y = T.X + 0.7 * T.noise(30, 3, 1), T.Y + 0.7 * T.noise(30, 3, 2)
    path = tint(lerp('#8f8f8c', '#b1afa8', 0.5 + 0.8 * T.noise(22, 4, 3)), 1 + 0.16 * T.photo('sand', 30) + 0.16 * T.photo('pebble', 36))
    rake = np.sin((Y + 1.2 * T.noise(24, 3, 4)) * 2 * math.pi / 1.7)
    path = tint(path, 1 + 0.06 * rake)
    a = T.island(82, 0.10, 16, 7, 1, 4.0)
    col, H = path, 0.10 * rake + 0.35 * T.noise(5, 4, 5)
    grass = tint(lerp('#6d7d22', '#8a9634', 0.5 + 0.9 * T.noise(12, 4, 6)), 1 + 0.2 * T.photo('grass', 30))
    weeds = sstep(0.02, 0.40, T.noise(13, 5, 7) + 0.55 * sstep(0.95, 0.55, a))                      # grass creeps in from the edge
    col = lerp(col, grass, weeds * 0.9)
    H = H + 0.4 * weeds
    allb = np.zeros(T.X.shape)
    for k, (cx, cy, w, d, crop) in enumerate(BEDS):
        sd = box_sd(X, Y, cx, cy, w, d)
        inner, wall = sstep(0.4, -0.4, sd), sstep(2.6, 2.1, sd) * sstep(-0.3, 0.3, sd)
        f1, f2, idd = T.cells(3.0, 20 + k, 0.8, 1.7)
        block = tint(lerp('#a5a29b', '#c9c5ba', idd), 1 + 0.15 * T.photo('pebble', 30, k)) * (0.62 + 0.38 * sstep(0.02, 0.14, f2 - f1))[..., None]
        soil = tint('#634a34', 1 + 0.3 * T.photo('earth', 30, k) + 0.15 * T.noise(3, 3, 30 + k))
        dark, light, pit = CROP[crop]
        row = np.abs(np.mod(Y - cy + pit / 2, pit) - pit / 2) / (pit / 2)
        g1, _, gi = T.cells(pit * 0.62, 50 + k, 0.7)
        leaf = sstep(0.80, 0.52, g1 + 0.30 * row) * (gi > 0.05)
        green = tint(lerp(dark, light, np.clip(1.25 - 1.3 * g1, 0, 1) * (0.55 + 0.45 * gi)), 1.10 + 0.30 * T.photo('lush', 22.5, k))
        if crop == 'flower':
            green = lerp(tint('#4f7a2e', 1 + 0.3 * T.photo('lush', 22.5, k)), green, sstep(0.36, 0.22, g1))
        bed = lerp(soil, green, leaf)
        col = lerp(lerp(col, bed, inner), block, wall)
        H = H * (1 - inner) * (1 - wall) + inner * (0.8 + 0.75 * leaf) + wall * 1.7
        allb = np.maximum(allb, np.maximum(inner, wall))
    a = np.maximum(a, 0.98 * allb)
    d, _ = T.line(X, Y, [(58, -52), (30, -52), (29, -34), (29, 14), (29, 60)])                       # water pipe along the beds
    pipe = sstep(1.1, 0.8, d) * (1 - allb)
    col = lerp(col, '#c9ced0', pipe)
    H = H + 1.4 * pipe
    T.H = H
    P, B = Paint(5), Build(T)
    pl = P.stone('#b3afa5', 96, 192, 7, 0.55, 0.16)
    B.cell('wall', P.openings(pl, doors=[(0.30, 0.24, 0.16, 0.76)], windows=[(0.68, 0.34, 0.20, 0.30)], door='#7a5636'), 72, 36)
    B.cell('end', P.stone('#b3afa5', 96, 96, 7, 0.55, 0.16), 44, 44)
    B.cell('roof', P.sod('#6f8234'), 64, 40)
    B.cell('tank', P.metal('#d7dbdb', 64, 128, 14), 60, 32)
    B.cell('lid', P.metal('#e4e7e6', 32, 32, 6), 24, 24)
    B.cell('dark', P.plaster('#3a3028', 32, 32, foot=None), 24, 24)
    gl = P.plaster('#a9cfd6', 64, 128, foot=None)
    y, x = np.mgrid[0:64, 0:128]
    bars = (np.mod(x, 21) < 3) | (np.mod(y, 31) < 3)
    gl[..., :3] = np.where(bars[..., None], 0.95, gl[..., :3] * (0.80 + 0.35 * sc.fbm(x / 30.0, y / 30.0, 1.0, 3, 9))[..., None])
    B.cell('glass', gl, 64, 32)
    B.house(6, 3, 0, 34, 15, 7.0, 12.0, over=1.2)                                                      # compost shed with a sod roof
    B.box3(33, 4, 0, 9, 9, 3.2, 'end', 'dark', base=False)                                              # compost bay beside it
    B.post(66, -55, 15, 7.0, 'tank', seg=10, r1=7.0, top='lid')
    B.house(52, 53, 0, 38, 15, 3.2, 8.5, 'glass', 'glass', 'glass', over=0.3, tone=1.05)               # seedling frame
    F = trees_v2.Foliage(NAME, ['apple', 'hedge'], seed=3, bark='#6b5442')
    for x, y, h in ((-82, -70, 15), (-20, -72, 16), (30, -72, 14), (84, 74, 16), (-84, 74, 15)):
        F.leafy(x, y, 2.5, h + 3, 7.5, layers=4, which=1, start=0.34, trunk=0.8, tone=1.25)
    return T.finish(col, a, F, B, tex=512, tree_shade=0.42, ao_radius=9)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
