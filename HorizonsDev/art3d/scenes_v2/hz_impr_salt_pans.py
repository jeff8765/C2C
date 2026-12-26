# -*- coding: utf-8 -*-
"""Salt Pans (coast): evaporation basins between clay dikes, from sea-green through rose to white crust; salt heaps along the
middle dam, a hut and a small wind pump. A flat picture just above the sea; only heaps and buildings are solid."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from patch import *       # noqa: E402,F401,F403
import k_sea as ks        # noqa: E402

NAME = 'hz_impr_salt_pans'
TERRAINS = ['coast', 'coast_tropical']

KIND = {'sea': ('#3f8a92', '#5fa7a4'), 'green': ('#6fa58c', '#97bfa0'), 'rose': ('#c4949a', '#dfb9b5'), 'red': ('#b0706a', '#cf9886'),
        'pale': ('#d8bfb8', '#ecdcd4'), 'white': ('#e9ebe8', '#fbfbf7')}


def build(n=768):
    T = Tile(NAME, 129)
    ca, sa = math.cos(math.radians(7)), math.sin(math.radians(7))
    X, Y = T.X + 1.0 * T.noise(36, 3, 1), T.Y + 1.0 * T.noise(36, 3, 2)
    u, v = X * ca + Y * sa, -X * sa + Y * ca
    sd = np.minimum(76 - np.abs(u), 66 - np.abs(v))
    sd = sd + 1.8 * T.noise(12, 4, 3) - 3.0 * sstep(18, 0, np.minimum(76 - np.abs(u), 66 - np.abs(v))) * sstep(0.1, 0.5, T.noise(30, 3, 4))
    clay = tint(lerp('#8f7354', '#b0936c', 0.5 + 0.9 * T.noise(14, 4, 5)), 1 + 0.16 * T.photo('earth', 30) + 0.10 * T.photo('sand', 30))
    col, H = clay, 1.7 * sstep(0, 5, sd) + 0.25 * T.noise(4, 4, 6)
    rows = [(-61, -40, [(-71, -34, 'white'), (-31, 4, 'pale'), (7, 38, 'white'), (41, 71, 'rose')]),
            (-37, -14, [(-71, -40, 'pale'), (-37, -2, 'white'), (1, 34, 'rose'), (37, 71, 'red')]),
            (-4, 24, [(-71, -30, 'rose'), (-27, 20, 'red'), (23, 71, 'green')]),
            (27, 61, [(-71, -14, 'green'), (-11, 71, 'sea')])]
    k = 0
    for v0, v1, cells_ in rows:
        for u0, u1, kind in cells_:
            k += 1
            qx, qy = np.abs(u - (u0 + u1) / 2.0) - (u1 - u0) / 2.0 + 2.0, np.abs(v - (v0 + v1) / 2.0) - (v1 - v0) / 2.0 + 2.0
            d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - 2.0 + 0.45 * T.noise(5, 3, 10 + k)
            m = sstep(0.45, -0.45, d)
            c0, c1 = KIND[kind]
            tone = 0.5 + 0.9 * T.noise(26, 4, 30 + k)
            c = lerp(c0, c1, tone)
            edge = np.exp(-((d + 1.4) / 1.3) ** 2)
            if kind in ('white', 'pale'):                                              # crystals, raked into low ridges
                f1, f2, i = T.cells(6.0, 50 + k, 1.0)
                c = tint(c, 0.95 + 0.07 * sstep(0.02, 0.10, f2 - f1) + 0.05 * i)
                rake = np.sin((u if k % 2 else v) * 2 * math.pi / 2.4 + 1.0 * T.noise(12, 3, 60 + k))
                H = H * (1 - m) + m * (0.4 + 0.07 * rake * (kind == 'white'))
                c = lerp(c, '#d9a8a4', 0.45 * sstep(0.10, 0.45, T.noise(18, 4, 70 + k)) * (kind == 'pale'))
            else:
                H = H * (1 - m) + m * 0.10
                c = lerp(c, '#f2f0ea', (0.60 if kind != 'sea' else 0.15) * edge)             # white rim of dried salt
                c = lerp(c, '#d9ecec', 0.25 * sstep(0.15, 0.5, T.noise(22, 3, 80 + k)))                     # sky on still water
            col = lerp(col, c, m)
    col = lerp(col, '#d8c6a4', 0.45 * np.exp(-((v - (-11.0 + 0.0)) / 1.2) ** 2) * sstep(74, 70, np.abs(u)))               # path on the middle dam
    T.H = H
    col, a = ks.shore(T, col, sd)
    P, B = Paint(3), Build(T, z=ks.Z + 0.4, base=-14.0)
    sp = P.plaster('#f4f4f0', 48, 64, foot=None)
    B.cell('salt', sp, 40, 32)
    B.cell('wall', P.openings(P.planks('#8d6b48', 64, 128, 10, upright=True), doors=[(0.30, 0.22, 0.18, 0.78)], windows=[(0.70, 0.34, 0.18, 0.30)]), 60, 32)
    B.cell('end', P.planks('#8d6b48', 64, 64, 8, upright=True), 40, 40)
    B.cell('roof', P.shingles('#a5563a', 64, 96, 8), 48, 32)
    B.cell('stone', P.plaster('#ddd3bf', 64, 96), 48, 40)
    B.cell('cap', P.shingles('#6d4a34', 32, 64, 5), 32, 20)
    y, x = (np.mgrid[0:64, 0:64] + 0.5) / 32.0 - 1
    r, th = np.hypot(x, y), np.arctan2(y, x) + 0.45
    s = np.mod(th, math.pi / 2)                                                              # four sails of canvas on spars
    sail = (r > 0.20) & (r < 0.95) & (s * r < 0.30) & (s * r > 0.02)
    spar = (np.minimum(s, math.pi / 2 - s) * r < 0.035) & (r < 0.97)
    img = np.where(spar[..., None], C('#5b4632'), C('#efe6d0') * (0.92 + 0.10 * np.sin(r * 34))[..., None])
    B.cell('sails', np.concatenate([img, (sail | spar)[..., None].astype(float)], -1), 64, 64)

    def at(p, q):
        return p * ca - q * sa, p * sa + q * ca
    rng = np.random.default_rng(2)
    for i, p in enumerate((-60, -48, -37, -26, -14, 12, 24, 36, 48)):                          # heaps of salt along the dam
        x, y = at(p + rng.normal(0, 0.8), -11 + rng.normal(0, 0.5))
        q = 3.5 + 1.0 * rng.random()
        B.post(x, y, q * 1.05, q, 'salt', seg=9, r1=0.0, base=False, tone=1.30, stamp=False)
        T.B = np.maximum(T.B, q * 1.05 * np.clip(1 - np.hypot(T.X - x, T.Y - y) / q, 0, 1))
    for p, q0 in ((-52, -50), (-46, -46), (-57, -44), (22, -52), (27, -48)):                             # small raked heaps in the white pans
        x, y = at(p, q0)
        B.post(x, y, 2.3, 2.3, 'salt', seg=7, r1=0.0, base=False, tone=1.30, stamp=False)
        T.B = np.maximum(T.B, 2.3 * np.clip(1 - np.hypot(T.X - x, T.Y - y) / 2.3, 0, 1))
    x, y = at(63, -10)
    B.house(x, y, 7, 15, 10, 5.5, 9.5)
    x, y = at(-68, 25.5)                                                                          # wind pump
    B.post(x, y, 13.0, 4.2, 'stone', seg=8, r1=2.9)
    B.post(x, y, 4.0, 3.5, 'cap', seg=8, r1=0.0, z=B.z + 13.0, base=False, stamp=False)
    B.poly([(x - 9.5, y - 4.8, B.z + 4.0), (x + 9.5, y - 4.8, B.z + 4.0), (x + 9.5, y - 3.4, B.z + 23.0), (x - 9.5, y - 3.4, B.z + 23.0)],
           [(0, 1), (1, 1), (1, 0), (0, 0)], 'sails', 1.05, light=(0.35, -0.3, 0.75), cut=True)
    parts, tex = T.finish(col, a, None, B, z=ks.Z, tex=512, ao_radius=7, ao_strength=0.6)
    return ks.lift(parts, tex, n, TERRAINS[0])


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
