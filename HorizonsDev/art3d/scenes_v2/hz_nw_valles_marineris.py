# -*- coding: utf-8 -*-
"""Valles Marineris: parallel chasms torn through a high plain - spur-and-gully walls, landslide aprons, layered floor."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403

NAME = 'hz_nw_valles_marineris'
TERRAINS = ['martian_rocky', 'martian_barren', 'martian_desert']
TOP = 18.0
# centre line of a chasm, its half widths
CHASMS = [([(-92, -8), (-60, -12), (-28, -9), (4, -20), (38, -22), (92, -38)], [3, 5.5, 8.5, 15, 8, 5]),            # Ius - Melas - Coprates
          ([(-34, 20), (-10, 17), (16, 18), (42, 28)], [3, 7.5, 9, 3]),                                           # Candor
          ([(8, 16), (8, 2), (8, -14)], [4, 4.5, 7])]                                                           # the gap that joins them


def build(n=768):
    L = Land(n, 180, 121)
    X, Y = L.X, L.Y
    wx, wy = warp(X, Y, 4.0, 1 / 24.0, 5, 5)
    e = np.full(X.shape, 1e3)                                                               # distance to the nearest chasm floor
    q = np.linspace(0, 1, 40)
    for pts, w in CHASMS:
        w = np.interp(q, np.linspace(0, 1, len(w)), w)
        c = crest(wx, wy, smooth_line(pts, 40), w * 0.0 + 100 + w, 1.0, 1.0, 0.0)            # = 100 + half width - distance
        e = np.minimum(e, 100 - c)
    # Noctis Labyrinthus: a maze of troughs at the western head
    f1, f2, cid = cells(wx, wy, 1 / 13.0, 9, 0.9)
    maze = sstep(-44, -56, X) * sstep(30, 20, np.abs(Y - 20))
    e = np.minimum(e, np.where(maze > 0, (f2 - f1) * 13.0 - 0.5 * maze + 14 * (1 - maze), 1e3))
    spur = L.ridges(12, 5, 2)
    s = e - 5.0 * (spur - 0.35) * sstep(-2, 5, e) * sstep(26, 10, e)                        # spurs and gullies eat into the rim
    wall = sstep(0, 8.0, s) ** 0.80
    slide = sstep(0.10, 0.45, L.noise(30, 3, 3)) * sstep(9, -1, s) * sstep(-9, 0, s)          # landslide aprons on the floor
    plain = TOP + 1.2 * L.noise(24, 5, 4) + 0.6 * L.ridges(9, 4, 6)
    floor = 3.0 + 1.0 * L.noise(10, 4, 5) + 3.2 * slide
    H = floor + (plain - floor) * wall
    for px, py, pr in ((-24, -42, 5.5), (38, 26, 4.2), (52, -48, 3.4), (-56, 40, 3.8), (-2, -58, 2.6), (60, 6, 2.4), (-44, -26, 2.4)):
        c = np.hypot(X - px, Y - py) / pr * (1 + 0.08 * L.noise(5, 3, 7))
        H = H + np.where(c < 1, -0.42 * pr * (1 - c ** 2.4) + 0.16 * pr * c ** 5, 0.16 * pr * np.exp(-(c - 1) * 2.6)) * wall
    H, L.flow = erode(H, L.dx, 60000, 4, ero=0.30, dep=0.35, wet=sstep(0.02, 0.2, wall) * sstep(1.0, 0.9, wall) + 0.08)
    L.H = H
    ins = L.outline(88, 0.13, 1 / 34.0)
    L.foot(ins, 26, top=4, low=-13, rise=0.35, curve=0.012)
    # ---- colours: dusty plain, dark basalt walls with bright ledges, dark sand and pale layered hills on the floor
    N = normals(L.H, L.dx, 0.7)
    dust = lerp('#b85a24', '#cf7e40', 0.5 + 0.8 * L.noise(34, 5, 8))
    dust = tint(dust, 1 + 0.12 * L.photo('fold', 56) + 0.10 * L.photo('plain', 34) + 0.05 * L.photo('pebble', 24))
    bed = L.H + 0.5 * L.noise(16, 3, 9)
    wallc = ramp(bed, [(2, '#7d4a32'), (6, '#8f5636'), (9, '#6b3c2a'), (12, '#94583a'), (15, '#70402c'), (19, '#a5653f'), (22, '#5f3627'), (24.5, '#8b5335')])
    wallc = tint(wallc, 1 + 0.24 * L.photo('crag', 32) + 0.14 * L.photo('cliff', 24, 2))
    col = lerp(dust, wallc, sstep(0.90, 0.66, N[..., 2] + 0.08 * L.noise(6, 4, 10)))
    low = sstep(7.5, 4.5, L.H) * sstep(3, -3, s) * sstep(10, 24, ins)
    fl = lerp('#c98f62', '#5b4038', sstep(-0.15, 0.35, L.noise(12, 4, 11)))
    fl = tint(fl, 1 + 0.12 * L.photo('dune', 30) + 0.08 * np.sin(L.H * 9 + 3 * L.noise(8, 3, 12)))
    col = lerp(col, fl, 0.85 * low)
    col = lerp(col, tint('#dda97c', 1 + 0.10 * L.photo('crag', 24)), 0.6 * slide * sstep(8, 5, L.H))
    col = tint(col, 1 + 0.10 * np.clip(L.cavity(1.2) / 0.5, -1.4, 1))
    return L.finish(NAME, col, nvert=2700, vweight=1 + 0.5 * (wall > 0.02) * (wall < 0.98), ambient=0.42, ao_strength=0.9, ao_radius=16,
                    sky=(1.0, 0.95, 0.98), sun=(1.05, 0.98, 0.88))


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
