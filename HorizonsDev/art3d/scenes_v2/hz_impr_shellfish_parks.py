# -*- coding: utf-8 -*-
"""Shellfish Parks (coast): oyster tables in long rows on a greenish tidal flat, dark mesh bags on iron trestles, withies that
mark the parcels, lines of buoys in the deep part and a work boat with a load of bags."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from patch import *       # noqa: E402,F401,F403
import k_sea as ks        # noqa: E402

NAME = 'hz_impr_shellfish_parks'
TERRAINS = ['coast', 'coast_tropical']


def build(n=768):
    T = Tile(NAME, 141)
    ca, sa = math.cos(math.radians(-9)), math.sin(math.radians(-9))
    u, v = T.X * ca + T.Y * sa, -T.X * sa + T.Y * ca
    sd = ks.blob(T, 74, 3.0, 0.14, 2, 1.04, 0.90) - 1.0
    col, H, pools = ks.flats(T, 0.62, ('#a9a07c', '#c3b993'), ('#6f7458', '#8a8c6a'), ('#5f8f8c', '#93bab4'))
    weed = sstep(0.12, 0.5, T.noise(17, 5, 3))
    col = lerp(col, tint('#5f7238', 1 + 0.3 * T.photo('moss', 30)), 0.55 * weed)                          # sea lettuce
    P, B = Paint(9), Build(T, z=ks.Z, base=-14.0)
    rows = []
    for j in range(9):                                                                                     # nine rows of tables, a lane after every third
        vv = 48 - 8.6 * j - 7.0 * (j // 3)
        for u0, u1 in ((-64, -4), (4, 62)):
            u0, u1 = u0 + 4 * math.sin(j * 1.3), u1 - 4 * math.cos(j * 1.9)
            rows.append((u0, u1, vv))
    bag = np.zeros(T.X.shape)
    for k, (u0, u1, vv) in enumerate(rows):
        if k in (5, 12):
            u1 = 0.5 * (u0 + u1)
        s = np.mod(u - u0, 3.1) - 1.55                                                                      # each bag is 3 units long and lies across the table
        idd = np.mod(np.sin((np.floor((u - u0) / 3.1) + 17 * k) * 12.9898) * 43758.5, 1.0)
        on = (u > u0) & (u < u1) & (idd > 0.05)
        q = np.maximum(np.abs(s) / 1.38, np.abs(v - vv + 0.25 * (idd - 0.5)) / 2.0)
        m = on * sstep(1.04, 0.88, q)
        net = 0.5 + 0.5 * np.sin(u * 5.2 + v * 5.2) * np.sin(u * 5.2 - v * 5.2)
        c = tint(lerp('#3a3b38', '#6d6c60', 0.35 * net + 0.65 * idd), 1 + 0.2 * T.photo('pebble', 30))
        c = lerp(c, '#6f8040', 0.40 * (idd > 0.7))                                                            # green film on old bags
        col = lerp(col, c, m)
        bag = np.maximum(bag, m * (1.9 + 0.7 * np.clip(1 - q, 0, 1) + 0.3 * idd))
        leg = (u > u0 - 0.6) & (u < u1 + 0.6) & (np.abs(np.abs(v - vv) - 1.25) < 0.33)                              # iron rails that show between the bags
        col = np.where((leg & (m < 0.5))[..., None], C('#7a5136'), col)
        bag = np.where(leg & (bag < 1.4), 1.4, bag)
    T.H = H * (bag <= 0)
    T.B = np.maximum(T.B, bag)
    B.cell('hull', P.planks('#e2e6e2', 32, 96, 4), 60, 20)
    B.cell('deck', P.planks('#4f86a0', 48, 96, 7), 60, 28)
    B.cell('cabin', P.openings(P.plaster('#efe9da', 48, 48, foot=None), windows=[(0.5, 0.22, 0.64, 0.36)]), 30, 30)
    B.cell('bags', P.stone('#4a4a44', 48, 48, 5, 0.6, 0.3), 30, 30)
    B.cell('buoy', P.planks('#e4682a', 32, 32, 3, grain=0.05), 20, 20)
    B.cell('withy', P.planks('#6b5a44', 32, 16, 3, upright=True), 12, 24)

    def at(p, q):
        return p * ca - q * sa, p * sa + q * ca
    for p, q in ((-70, 54), (-1, 55), (66, 54), (-70, 24), (66, 24), (-70, -9), (66, -9), (-1, -44), (-66, -44), (62, -44)):
        x, y = at(p, q)
        B.post(x, y, 8.5, 0.45, 'withy', seg=3, r1=0.25, stamp=False)
        ks.poles(T, [x], y, 8.0, 0.6)
    x, y = at(22, -58)
    ks.boat(B, x, y, 14, 18, 7.0, 2.6, 'hull', 'deck', 'cabin', z=ks.Z - 0.6)
    f = B.frame(x, y, 14)
    for p, q in ((2.0, 0.0), (4.6, 0.6), (0.6, 1.6)):
        cx, cy, _ = f(p, q, 0)
        B.box3(cx, cy, 14 + 9 * q, 2.6, 2.4, 1.5, 'bags', 'bags', z=ks.Z + 1.6, base=False, stamp=False)
    ks.buoys(B, [at(-62 + 9.5 * k, -61 - 1.5 * math.sin(k)) for k in range(7)] + [at(-56 + 9.5 * k, -72 - 1.5 * math.cos(k)) for k in range(7)], 'buoy')
    col, a = ks.shore(T, col, sd, shallow=('#5a9a8c', '#2f7480'))
    parts, tex = T.finish(col, a, None, B, z=ks.Z, tex=512, ao_radius=5, ao_strength=0.5)
    return ks.lift(parts, tex, n, TERRAINS[0])


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
