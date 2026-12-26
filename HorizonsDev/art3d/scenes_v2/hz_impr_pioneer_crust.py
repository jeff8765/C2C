# -*- coding: utf-8 -*-
"""Pioneer Soil Crust (young green Mars / Moon): bare rust-red soil on which a dark living crust spreads in lobes from seeding
strips, sprinkled with yellow and orange lichens and moss cushions; two seeding tents and a stack of sacks."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from patch import *       # noqa: E402,F401,F403

NAME = 'hz_impr_pioneer_crust'
TERRAINS = ['green_mars', 'mars', 'green_moon']


def build(n=768):
    T = Tile(NAME, 107)
    a = T.mask(depth=32, cut=5, soft=22, grit=10) * (0.45 + 0.55 * sstep(-0.45, 0.0, T.noise(45, 4, 1)))
    soil = tint(lerp('#9a5b36', '#b9774a', 0.5 + 0.9 * T.noise(24, 4, 2)), 1 + 0.18 * T.photo('earth', 36) + 0.14 * T.photo('sand', 30))
    # the crust: a growth front from noise, denser along diagonal seeding strips
    strip = 0.5 + 0.5 * np.cos((T.X + T.Y) * 2 * math.pi / 45.0)
    g = T.noise(30, 5, 3) + 0.45 * T.noise(8, 4, 4) + 0.55 * (strip - 0.5)
    crust = sstep(-0.02, 0.16, g)
    f1, f2, idd = T.cells(3.4, 5, 1.0, bend=1.4)
    knob = sstep(0.62, 0.15, f1)
    old = sstep(0.25, 0.75, g)                                                     # black where it is young, olive where it is old
    body = lerp(lerp('#3e362c', '#5a4a34', idd), lerp('#4c5628', '#74803a', idd), old)
    body = tint(body, (1 + 0.26 * T.photo('moss', 30) + 0.16 * T.photo('basalt', 30)) * (0.80 + 0.30 * knob))
    col = lerp(soil, body, crust * 0.94)
    front = np.exp(-((g - 0.04) / 0.07) ** 2)                                       # pale edge of the growth
    col = lerp(col, '#a99a62', 0.35 * front)
    T.H = crust * (0.75 + 0.75 * knob * (0.5 + idd)) + 0.35 * T.noise(3, 3, 6)
    r1, _, rid = T.cells(7.5, 7, 1.0)                                                 # lichen rosettes: rings with a paler heart
    r1 = r1 + 0.07 * T.noise(2.2, 3, 8)
    for lo, hi, c1, c2 in ((0.00, 0.12, '#e8bd2c', '#b8871c'), (0.12, 0.20, '#e2752a', '#a8481c'), (0.20, 0.30, '#b9c7a4', '#8c9f84')):
        on = (rid >= lo) & (rid < hi)
        size = 0.17 + 0.15 * np.mod(rid * 57, 1)
        m = sstep(size, size - 0.07, r1) * on * sstep(-0.1, 0.12, g)
        ring = sstep(0.35, 0.85, r1 / size)
        col = lerp(col, tint(lerp(c2, c1, ring), 1 + 0.2 * T.photo('moss', 22.5)), 0.95 * m)
        T.H = T.H + 0.5 * m
    m1, _, mid = T.cells(12, 9, 1.0)                                                  # moss cushions
    cush = sstep(0.30, 0.17, m1 + 0.04 * T.noise(3, 3, 10)) * (mid < 0.42)
    col = lerp(col, tint(lerp('#5b8a2a', '#9cc24a', sstep(0.25, 0.0, m1)), 1 + 0.25 * T.photo('moss', 22.5, 3)), 0.95 * cush)
    T.H = T.H + 2.4 * cush * (1 - (m1 / 0.32) ** 2)
    # the seeding camp on trodden soil
    q = np.hypot((T.X - 48) / 27.0, (T.Y - 40) / 19.0) + 0.18 * T.noise(14, 4, 11)
    camp = sstep(1.05, 0.75, q)
    col = lerp(col, tint('#b98a62', 1 + 0.2 * T.photo('sand', 30, 4)), 0.9 * camp)
    T.H = T.H * (1 - camp)
    a = np.maximum(a, 0.92 * camp)
    d, _ = T.line(T.X, T.Y, [(48, 30), (34, 6), (0, -8), (-40, -4), (-66, -30)])          # wheel tracks of the seeder
    rut = np.exp(-((d - 2.2) / 0.8) ** 2) * sstep(0.4, 0.8, a)
    col = lerp(col, '#8a4f30', 0.7 * rut)
    T.H = T.H * (1 - 0.7 * rut)
    P, B = Paint(8), Build(T)
    cv = P.plaster('#e9e3d2', 96, 128, foot=None)
    B.cell('tent', cv, 48, 40)
    B.cell('tent_e', P.openings(P.plaster('#ddd5c0', 96, 96, foot=None), doors=[(0.5, 0.40, 0.26, 0.60)], door='#4a4338', frame='#c9c0a8'), 44, 44)
    B.cell('stripe', P.planks('#e08a2c', 64, 96, 2, grain=0.05), 40, 32)
    B.cell('sack', P.stone('#c9b083', 64, 64, 4, 0.55, 0.12), 40, 40)
    B.cell('frame', P.metal('#d9dcd8', 32, 64, 8), 32, 20)
    B.cell('wheel', P.plaster('#2b2826', 16, 16, foot=None), 16, 16)
    B.house(38, 46, 8, 18, 13, 3.2, 10.5, 'tent', 'tent_e', 'tent', over=0.8, tone=1.03)
    B.house(62, 40, -14, 16, 12, 3.0, 9.5, 'tent', 'tent_e', 'stripe', over=0.8, tone=1.03)
    for x, y, w, d_, h, r in ((42, 28, 9, 5, 3.2, 10), (43, 28.5, 5.5, 4, 5.4, 10), (52, 26, 6, 4, 2.4, -20)):
        B.box3(x, y, r, w, d_, h, 'sack', 'sack', base=False)
    x, y, r = -40.0, -5.0, 8.0                                                           # the seeder: a low cart with a wide boom
    W = B.frame(x, y, r)
    B.box3(x, y, r, 7.5, 4.6, 3.6, 'stripe', 'frame', z=B.z + 1.2, base=False)
    bx, by, _ = W(-6.2, 0, 0)
    B.box3(bx, by, r, 1.1, 24, 1.0, 'frame', 'frame', z=B.z + 2.0, base=False)
    for u, v in ((-2.4, -2.6), (2.4, -2.6)):
        wx, wy, _ = W(u, v, 0)
        B.box3(wx, wy, r, 2.6, 0.8, 2.6, 'wheel', 'wheel', base=False, stamp=False)
    rng = np.random.default_rng(3)
    B.cell('rock', P.stone('#9c6a4c', 64, 64, 9, 0.9, 0.16), 40, 40)
    for x, y in T.scatter(9, 26, 4, np.clip(a * (1 - camp), 0, 1)):
        r = 2.0 + 2.0 * rng.random()
        B.rock(x, y, r, r * (0.7 + 0.3 * rng.random()), 'rock', seed=int(x * 7 + y * 3) % 97)
    return T.finish(col, a, None, B, tex=512, ao_radius=9)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
