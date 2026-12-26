# -*- coding: utf-8 -*-
"""Giant Sequoias: a grove of cinnamon-red fluted trunks towering over ordinary firs, a fallen giant between them."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import extras as ex       # noqa: E402
import trees_v2           # noqa: E402

NAME = 'hz_nw_giant_sequoias'
TERRAINS = ['grassland', 'taiga', 'lush']
GIANTS = [(-30, 34, 112, 7.6), (4, 42, 122, 8.4), (35, 27, 106, 7.2), (-14, 4, 116, 8.6), (24, -8, 108, 7.8), (-46, -8, 96, 6.6), (54, -2, 92, 6.2)]


def build(n=768):
    L = Land(n, 180, 161)
    X, Y = L.X, L.Y
    H = 4.0 + 2.2 * L.noise(36, 5, 1) + 0.9 * L.noise(9, 4, 2)
    for x, y, h, r in GIANTS:                                                    # spreading root plates under the needles
        q, a = np.hypot(X - x, Y - y), np.arctan2(Y - y, X - x)
        H = H + 3.4 * np.exp(-(q / (1.7 * r)) ** 2) * (0.6 + 0.8 * ridge(np.cos(a) * 2, np.sin(a) * 2, 1.0, 3, int(x) + 90))
    path = np.abs(X + 6 + 0.30 * Y - 9 * np.sin(Y / 24.0)) + 1.0 * L.noise(6, 4, 3)
    way = sstep(4.2, 2.2, path) * sstep(12, -12, Y)
    H = H - 0.7 * way
    L.H = H
    ins = L.outline(86, 0.17, 1 / 32.0)
    L.foot(ins, 26, top=3.8, low=-12, rise=0.35)
    litter = tint(lerp('#6b4a2e', '#8a6238', 0.5 + 0.9 * L.noise(16, 4, 4)), 1 + 0.18 * L.photo('earth', 34) + 0.16 * L.photo('moss', 26))
    green = tint(lerp('#4c6a2c', '#6e8a3c', 0.5 + 0.9 * L.noise(14, 4, 5)), 1 + 0.24 * L.photo('grass', 30) + 0.14 * L.photo('lush', 36))
    col = lerp(litter, green, sstep(-0.12, 0.28, L.noise(20, 5, 6) + 0.012 * (L.R - 40)))
    col = lerp(col, tint('#a5835a', 1 + 0.12 * L.photo('sand', 24)), 0.85 * way)
    fern = sstep(0.05, 0.4, L.noise(11, 4, 7)) * (1 - way) * sstep(6, 20, ins)
    tc, cov = L.trees(0.75 * fern, 2.3, 1.0, 1.0, dark='#3b5a22', light='#7da044')
    col = lerp(col, tc, 0.85 * cov)
    F = trees_v2.Foliage(NAME, ['sequoia', 'sequoia', 'conifer', 'spruce'], seed=9, bark='#a5603e')
    crowd = ex.Crowd(L, NAME)
    rng = np.random.default_rng(12)
    zg = lambda x, y: float(L.H[int((90 - y) / L.dx), int((x + 90) / L.dx)])
    for i, (x, y, h, r) in enumerate(GIANTS):
        z = zg(x, y) - 3.0
        T = ex.Turned([(1.55 * r, 0), (1.18 * r, 0.035 * h), (1.0 * r, 0.10 * h), (0.86 * r, 0.32 * h), (0.70 * r, 0.60 * h), (0.45 * r, 0.84 * h), (0.0, 0.97 * h)],
                      w=224, h=192, seed=90 + i)
        flute = T.ring(15.0, 0.008, 3, 1, mode=1)
        T.rad = T.rad * (1 + 0.20 * (flute - 0.5) * sstep(1.0, 0.4, T.S) + 0.22 * sstep(0.08, 0.0, T.S) * T.ring(9, 0, 2, 3))
        T.build(centre=(x, y, z))
        bark = lerp('#6d3520', '#b8683f', sstep(0.25, 0.80, flute + 0.25 * T.ring(30, 0.03, 3, 4)))
        bark = lerp(bark, '#d08a5c', 0.35 * sstep(0.1, 0.6, T.ring(12, 0.02, 4, 5)))
        scar = sstep(0.75, 0.9, np.cos(T.TH - 4.9 - 0.7 * i)) * sstep(0.30, 0.0, T.S + 0.10 * T.ring(9, 0.1, 3, 6)) * (i % 2 == 1)
        bark = lerp(bark, '#1f1713', 0.9 * sstep(0.0, 0.6, scar))                # old fire scars
        bark = tint(bark, 1 + 0.16 * T.ring(60, 0.35, 4, 7))
        crowd.add(T, bark, tex=(128, 170), seg=14, nrow=8)
        F.spots.append((x, y, h, 11.0, 0.72))
        m = 11
        for k in range(m):                                                        # short heavy limbs high up, a rounded top
            t = 0.42 + 0.56 * (k / (m - 1.0))
            rr = (15.5 * math.sin(min(1.0, (1.04 - t) / 0.40) * math.pi / 2) ** 0.8 + 1.0) * (0.72 + 0.45 * rng.random())
            a = rng.random() * 6.28
            off = 0.30 * rr * (rng.random() + 0.2)
            F.disc((x + off * math.cos(a), y + off * math.sin(a), z + h * t), rr, which=k % 2, droop=0.30, tone=0.60 + 0.40 * ((t - 0.42) / 0.56) ** 0.8, tilt=0.18)
    k = 0
    while k < 26:                                                                 # ordinary firs, toys beside the giants
        x, y = rng.uniform(-68, 68), rng.uniform(-62, 66)
        if math.hypot(x, y) > 70 or any(math.hypot(x - g[0], y - g[1]) < 15 for g in GIANTS) or abs(x + 6 + 0.3 * y) < 9:
            continue
        h = rng.uniform(17, 31)
        F.conifer(x, y, zg(x, y), h, 0.22 * h, layers=5, which=2 + k % 2)
        k += 1
    log = [(-34, -44, zg(-34, -44) + 2.4), (-8, -39, zg(-8, -39) + 2.8), (22, -42, zg(22, -42) + 2.2)]       # the fallen giant
    F.trunk(log, [4.6, 4.0, 3.0], 9, tone=1.0)
    F.trunk([(log[0][0] - 7.5, log[0][1] - 1.5, log[0][2] + 0.5), log[0]], [7.0, 4.4], 9, tone=0.8)          # its root plate
    crowd.cast()
    col = F.shade(L, col, 0.45)
    parts, tex = L.finish(NAME, col, nvert=1000, ambient=0.46, ao_strength=0.75)
    crowd.finish(parts, tex, ambient=0.52)
    F.finish(parts, tex)
    return parts, tex


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
