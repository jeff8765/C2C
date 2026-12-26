# -*- coding: utf-8 -*-
"""Nitre: a low crust of snow-white saltpetre that bristles with needle crystals, two wooden leaching tubs, a rake and a heap
of scraped white earth."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from patch import *       # noqa: E402,F401,F403
import k_mineral as km    # noqa: E402
import k_plant as kp      # noqa: E402

NAME = 'hz_bn_nitre'
TERRAINS = ['desert', 'plains', 'salt_flats']
ZOOM = 1.45


def build(n=768):
    O = km.Ore(NAME, 366, n)
    L, X, Y = O.L, O.X, O.Y
    d0 = np.hypot((X + 3) / 1.12, Y - 6) + 7 * L.noise(19, 4, 11)
    cr = sstep(44, 20, d0)                                                                                             # how thick the crust lies
    f1, f2, idd = sc.cells(X + 1.2 * L.noise(7, 3, 12), Y + 1.2 * L.noise(7, 3, 13), 1 / 7.5, 9, 0.9)
    rim = sstep(0.22, 0.0, f2 - f1)                                                                                    # plates with raised, broken edges
    O.G = O.G + 3.2 * cr * (0.8 + 0.2 * L.noise(12, 3, 14)) + 1.0 * rim * cr * (0.4 + 0.8 * idd)
    for x, y, r, h in ((-16, 22, 9, 11), (3, 27, 10, 14), (20, 21, 9, 10)):
        O.block(x, y, r, h, tag=1, tilt=0.3)
    O.rubble(14, 1.2, 3.0, 20, 44, tag=1)
    H = O.land(crack=0.4, grain=0.35)
    earth = O.ground('#9c8560', '#c3ab83', 'sand')
    white = tint(lerp('#f0f1ec', '#ffffff', np.clip(0.55 + 0.8 * L.noise(5, 4, 61), 0, 1)), 1.10 + 0.08 * L.noise(1.8, 3, 62))
    white = lerp(white, '#cdbfa0', 0.40 * sstep(0.1, 0.5, L.noise(9, 4, 63)))
    k = np.clip(sstep(0.18, 0.55, cr + 0.35 * L.noise(6, 4, 64)) + 0.5 * rim * sstep(0.05, 0.3, cr), 0, 1)
    col = lerp(earth, white, k)
    rock = lerp(O.rock('#8d7a60', '#b8a687', 'crag', 24), white, 0.80 * sstep(0.55, 0.85, O.N[..., 2] + 0.2 * L.noise(4, 3, 65)))
    col = lerp(col, rock, O.on)
    B = O.build(z=3.2)
    P = Paint(3)
    y, x = km.grid(64, 48)
    B.cell('salt', km.solid(tint(lerp('#cfe0ea', '#ffffff', 1 - 0.8 * y), 0.94 + 0.10 * np.sin(x * 40))), 36, 48)
    B.cell('stave', P.planks('#8f8069', 32, 96, 14, upright=True), 72, 26)
    B.cell('brine', km.solid(lerp('#5f7f86', '#c9dde0', sstep(0.75, 1.0, np.hypot(x - 0.5, y - 0.5) * 2 + 0.1 * np.sin(9 * x)))), 28, 28)
    B.cell('heap', km.solid(tint('#f4f1e8', 0.92 + 0.12 * sc.fbm(x * 5, y * 5, 1.0, 3, 4))), 28, 28)
    B.cell('wood', P.logs('#9a7a50', 16, 64, 1), 40, 14)
    rng = np.random.default_rng(4)
    for x0, y0, m, s in ((-20, 9, 9, 1.0), (-2, 13, 11, 1.25), (15, 8, 9, 1.05), (-11, -4, 6, 0.75), (27, 14, 5, 0.8), (-33, 16, 5, 0.8)):      # sheaves of needles
        z = O.at(x0, y0) - 1.0
        for i in range(m):
            a, l = 2.4 * i + rng.random(), 0.30 + 0.55 * rng.random()
            h = (9.5 + 6.0 * rng.random()) * s * (1.15 - 0.5 * l)
            ex, ey = 1.6 * s * math.sqrt(i) * math.cos(a), 1.4 * s * math.sqrt(i) * math.sin(a)
            km.crystal(B, x0 + ex, y0 + ey, z, h, 1.05 * s * (0.8 + 0.4 * rng.random()), 'salt', (ex * l * 1.5, ey * l * 1.5 - 0.6), seg=4, tip=0.55, turn=rng.random() * 3, tone=1.10)
        O.T.B = np.where(np.hypot(X - x0, Y - y0) < 3.6 * s, np.maximum(O.T.B, 6.0 * s), O.T.B)
    for x, y, s in ((21, -17, 1.0), (4, -25, 0.88)):                                                                   # tubs
        kp.turned(B, x, y, [(7.6 * s, 0.0), (8.2 * s, 6.4 * s)], 'stave', seg=12, z=2.0, top='brine')
    kp.heap(B, -20, -21, 8.5, 6.4, 'heap', z=2.2, tone=1.06)
    km.beam(B, (-31, -30, 2.4), (-17.5, -17.5, 11.0), 0.9, 'wood', 1.1)                                                   # rake
    km.beam(B, (-34.0, -28.0, 2.5), (-28.4, -32.4, 2.5), 1.2, 'wood', 1.0)
    return O.finish(col, B, nvert=620, ambient=0.60, ao_strength=0.6)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
