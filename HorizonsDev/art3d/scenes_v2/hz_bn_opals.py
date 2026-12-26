# -*- coding: utf-8 -*-
"""Opals: a low mound of pale spoil round a square shaft with a wooden windlass and bucket on red earth; split ironstone and
lumps of milky stone flash green, blue and fire."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from patch import *       # noqa: E402,F401,F403
import k_mineral as km    # noqa: E402
import k_plant as kp      # noqa: E402

NAME = 'hz_bn_opals'
TERRAINS = ['desert', 'scrub', 'plains']
ZOOM = 1.45


def build(n=768):
    O = km.Ore(NAME, 377, n)
    L, X, Y = O.L, O.X, O.Y
    d0 = np.hypot(X, (Y - 8) * 1.05)
    mound = 10.0 * np.clip(1 - np.clip(d0 - 13, 0, 99) / 27, 0, 1) ** 1.25 * (1 + 0.16 * L.noise(14, 4, 11))
    a = math.radians(9)
    U, V = X * math.cos(a) + (Y - 8) * math.sin(a), -X * math.sin(a) + (Y - 8) * math.cos(a)
    pit = np.maximum(np.abs(U), np.abs(V)) < 7.2                                                                   # the shaft
    O.G = np.where(pit, 1.0, O.G + mound)
    spoil = sstep(1.0, 4.0, mound)
    for x, y, r, h in ((-30, -9, 9, 10), (-37, 6, 6, 6)):                                                             # ironstone boulders
        O.block(x, y, r, h, tilt=0.2)
    for x, y, r, h in ((-21, -19, 9.0, 8), (27, -17, 9.5, 8.5), (5, -27, 7.5, 6.5), (37, -3, 6.0, 5.5)):                 # opal lumps
        O.block(x, y, r, h, tag=1, tilt=0.45, k=5, steep=(1.4, 3.0))
    O.rubble(12, 1.4, 2.8, 22, 44, tag=1, where=lambda x, y: y < 6)
    O.rubble(22, 1.0, 3.0, 24, 46)
    H = O.land(crack=0.5, grain=0.3)
    red = O.ground('#a04a22', '#c96f3a', 'earth')
    pale = tint(lerp('#dcc39c', '#f7ead0', np.clip(0.5 + 0.9 * L.noise(7, 4, 61), 0, 1)), 1 + 0.18 * L.photo('pebble', 24))
    pale = lerp(pale, '#d9925a', 0.40 * sstep(0.1, 0.5, L.noise(10, 4, 62)))
    g = lerp(red, pale, np.clip(spoil + 0.4 * L.noise(5, 3, 63) * sstep(0, 0.5, spoil), 0, 1))
    iron = O.rock('#5c2f1c', '#9a5a38', 'crag', 22)
    y, x = np.mod(-Y / 40.0, 1.0), np.mod(X / 40.0, 1.0)
    im = km.opal(320, 3, scale=21.0)
    op = im[(y * 319).astype(int), (x * 319).astype(int)]
    op = tint(op, 1.05 + 0.25 * (O.N[..., 2] - 0.7))
    seam = sstep(0.9, 0.4, np.abs(H - 4.6 - 0.12 * X - 3.6 + 1.0 * L.noise(9, 3, 64)))                                    # a flashing seam in the ironstone
    iron = lerp(iron, op, 0.95 * seam)
    ore = (O.tag == 1).astype(float)
    skin = sstep(0.05, 0.35, L.noise(4.5, 3, 65) - 0.25)                                                                  # scraps of brown crust on the opal
    col = O.mix(g, lerp(iron, lerp(op, '#a86c44', 0.8 * skin), ore), 0.15)
    col = np.where(pit[..., None], C('#1c120c'), col)
    B = O.build(z=9.0)
    P = Paint(3)
    B.cell('wood', P.logs('#a98455', 24, 96, 1), 60, 18)
    B.cell('board', P.planks('#9c7a50', 24, 64, 2), 48, 20)
    B.cell('rope', P.logs('#d2bd8c', 16, 64, 3), 24, 12)
    B.cell('pail', P.planks('#7d6547', 32, 64, 9, upright=True), 40, 18)
    B.cell('dark', km.solid(np.ones((8, 8, 3)) * C('#1d140e')), 12, 12)
    W = B.frame(0, 8, 9)
    for s in (1, -1):                                                                                                    # collar of boards round the shaft
        km.beam(B, W(-8.6, s * 7.8, 10.2), W(8.6, s * 7.8, 10.2), 1.4, 'board', 1.0, h=2.6)
        km.beam(B, W(s * 7.8, -8.6, 10.2), W(s * 7.8, 8.6, 10.2), 1.4, 'board', 1.0, h=2.6)
        km.beam(B, W(s * 9.6, -6.5, 9.0), W(s * 9.6, 0.4, 25.0), 1.3, 'wood', 1.05)                                          # A-frames
        km.beam(B, W(s * 9.6, 6.5, 9.0), W(s * 9.6, -0.4, 25.0), 1.3, 'wood', 1.05)
    km.beam(B, W(-12.5, 0, 24.0), W(11.5, 0, 24.0), 2.6, 'wood', 1.10)                                                      # roller and crank
    km.beam(B, W(11.5, 0, 24.0), W(12.2, -4.2, 21.6), 0.9, 'wood', 1.0)
    km.beam(B, W(12.2, -4.2, 21.6), W(15.8, -4.2, 21.6), 0.9, 'wood', 1.0)
    km.beam(B, W(-2.2, 0, 24.0), W(2.2, 0, 24.0), 3.5, 'rope', 1.05)
    km.beam(B, W(0, -1.4, 23.4), W(0, -1.4, 15.5), 0.45, 'rope', 1.05, ends=False)
    bx, by, _ = W(0, -1.4, 0)
    kp.turned(B, bx, by, [(1.9, 0.0), (2.4, 4.2)], 'pail', seg=8, z=11.4, top='dark', stamp=False, sunk=False)
    T = O.T
    T.B = np.where((np.abs(U) < 11) & (np.abs(V) < 1.4), 14.0, T.B)
    return O.finish(col, B, nvert=800, ao_radius=10.0)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
