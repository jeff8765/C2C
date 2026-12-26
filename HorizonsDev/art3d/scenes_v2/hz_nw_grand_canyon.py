# -*- coding: utf-8 -*-
"""Grand Canyon: a river gorge below a staircase of banded cliffs and benches - the north rim faces the camera."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403

NAME = 'hz_nw_grand_canyon'
TERRAINS = ['desert', 'rocky', 'badland', 'scrub']
# distance from the stream -> height in the bed column (cliffs are the short steps)
STEPS = [(0, 1.0), (1.1, 1.3), (3.6, 7.0), (8.6, 9.0), (9.6, 13.6), (13.2, 16.2), (14.0, 19.2), (17.6, 21.6), (18.6, 26.2), (21.2, 28.0), (22.0, 31.2), (27, 32.4), (60, 33.5)]
BEDS = [(-2, '#3d3638'), (5.6, '#54423f'), (6.6, '#8d5f42'), (7.6, '#a08a60'), (9.0, '#a89d74'), (9.4, '#a4482f'), (13.4, '#bd5b3b'), (13.9, '#c9784c'),
        (16.0, '#ad5133'), (16.4, '#b14a30'), (19.0, '#c4603c'), (19.5, '#96402b'), (21.4, '#a54a31'), (21.9, '#ead8ab'), (26.0, '#e0c997'),
        (26.5, '#bfa074'), (28.0, '#c9ad7e'), (28.4, '#dcc696'), (31.0, '#d3ba88'), (31.8, '#bb9c68'), (40, '#bb9c68')]


def build(n=768):
    L = Land(n, 180, 55)
    X, Y = L.X, L.Y
    wx, wy = warp(X, Y, 5.0, 1 / 24.0, 5, 5)
    yc = -20 + 8 * np.sin(wx / 17.0 + 0.4) + 4 * np.sin(wx / 8.0 + 1.9)
    s = wy - yc
    trib = ridge(wx, wy * 0.8, 1 / 47.0, 5, 23)                                                         # side canyons between promontories
    cut = np.clip(trib - 0.26, 0, 1)
    e = np.where(s > 0, s * 0.50, -s * 1.15) - 24 * cut * sstep(0, 12, np.abs(s)) + 1.5 * L.noise(10, 5, 2) * sstep(2, 10, np.abs(s))
    e = np.maximum(e, 1.7 * sstep(0.5, 3.0, np.abs(s)) + 3.4 * sstep(4, 9, np.abs(s)) * (1 + 0.35 * L.noise(8, 3, 21)))       # only the river itself is wet
    ins = L.outline(86, 0.17, 1 / 34.0)
    e = np.minimum(np.maximum(e, 0), np.maximum((ins - 7) * 0.62, 0) + 3.0 * (ins > 7))                   # the plateau's own outer cliffs
    z0 = np.interp(e, [q[0] for q in STEPS], [q[1] for q in STEPS])
    tilt = 0.50 + 0.62 * sstep(-34, 34, Y)
    H = z0 * (tilt * sstep(2, 9, e) + (1 - sstep(2, 9, e))) + sstep(20, 28, e) * (0.8 * L.noise(11, 4, 3) + 0.3 * L.noise(3, 3, 4))
    H = H + sstep(1.5, 5, e) * sstep(26, 18, e) * 1.3 * (L.ridges(6.5, 4, 5) - 0.45)                       # buttresses
    H, L.flow = erode(H, L.dx, 40000, 4, ero=0.20, dep=0.35, wet=sstep(2, 8, e) * 0.8 + 0.1)
    L.H = H
    L.foot(ins, 20, top=5, low=-13, rise=2.6, round_=1)
    # ---- colours
    N = normals(L.H, L.dx, 0.7)
    zr = z0 + 0.45 * L.noise(20, 4, 6) + 0.25 * (H - z0 * tilt) * sstep(2, 9, e)
    col = tint(ramp(zr, BEDS), 1 + 0.17 * L.photo('crag', 34) + 0.12 * L.photo('cliff', 26, 2) + 0.05 * np.sin(zr * 7.0))
    tal = sstep(0.62, 0.86, N[..., 2]) * sstep(24, 18, e) * sstep(0.35, 0.8, 0.5 + L.noise(9, 4, 7))         # debris on the benches
    col = lerp(col, tint(lerp('#b1714a', '#9d8c62', 0.5 + L.noise(14, 4, 7)), 1 + 0.18 * L.photo('pebble', 26)), 0.5 * tal)
    topm = sstep(21.6, 23.5, e)
    top = tint(lerp('#c7a877', '#ad8650', 0.5 + L.noise(26, 4, 9)), 1 + 0.17 * L.photo('scrub', 36) + 0.08 * L.photo('sand', 30))
    col = lerp(col, top, topm)
    wood = topm * (0.15 + 0.55 * sstep(0, 60, Y) + 0.55 * L.noise(17, 4, 10)) * sstep(23, 27, e)
    tc, cov = L.trees(wood, 2.4, 1.05, 1.5, dark='#3a4529', light='#6c6e40')
    col = lerp(col, tc, 0.92 * cov)
    col = lerp(col, tint('#b98650', 1 + 0.18 * L.photo('pebble', 28) + 0.1 * L.photo('relief', 44)), 0.65 * sstep(15, 5, ins))
    water = sstep(1.35, 0.8, e) * sstep(8, 20, ins)
    col = lerp(col, tint('#5a8578', 1 + 0.10 * L.photo('ice', 20)), water)
    return L.finish(NAME, col, nvert=2800, uvwarp=0.3, ambient=0.44, ao_strength=0.85, ao_radius=18)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
