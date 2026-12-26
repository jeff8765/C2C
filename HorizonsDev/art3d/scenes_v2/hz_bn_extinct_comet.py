# -*- coding: utf-8 -*-
"""Extinct comet: a long, almost black nucleus that has boiled itself out. Its crust of dark dust has dried and split into
plates like old mud, half buried again by dust; where a few plates have broken away, dull dirty ice shows. No tail."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import k_space as ks      # noqa: E402

NAME = 'hz_bn_extinct_comet'
TERRAINS = ['inner_solar_system']
AT = (0.0, 0.0, 45.0)
TURN = ks.spin(-10, 12, 27)
PIN = ks.tube(41.0, [(-1, 9.0), (-0.62, 12.0), (-0.14, 8.8), (0.42, 14.6), (1, 10.5)], 6.0, 2.15, 1.05)
#      where the crust has broken away (right, up, near)
OPEN = [(0.80, 0.42, 0.42), (0.52, 0.02, 0.85), (-0.10, -0.02, 1.0), (-0.72, -0.45, 0.52), (0.55, 0.62, 0.55)]


def build(n=768):
    m = 1024 if n >= 700 else 512
    S = ks.Stone(lambda q: PIN(q) * (1 + 0.10 * fbm3(q, 1.7, 3, 5)), turn=TURN, n=m)
    S.r = S.r + 1.3 * S.noise(13, 3, 6)
    for d, R in [((0.42, 0.52, 0.75), 5.0), ((-0.80, -0.28, 0.52), 4.4), ((0.72, 0.10, 0.66), 4.6), ((-0.42, -0.30, 0.86), 3.0), ((0.20, 0.36, 0.91), 2.4), ((-0.62, -0.52, 0.58), 2.0)]:
        S.dent(d, R, 0.42, 0.02, 0.45, 0.18, int(R * 10))
    e, i = S.cracks(6.4, 3, 2.0)
    e2, i2 = S.cracks(2.5, 4, 0.9)
    # ---- the crust is bare in some places and lies under dust in others
    bare = sstep(-0.18, 0.12, S.noise(17, 4, 51) + 0.04)
    ice = np.zeros((m, m))
    for d in OPEN:
        a, b = (int(np.clip(v, 0, m - 1)) for v in S.pix(np.array(d) / np.linalg.norm(d)))
        ice = np.maximum(ice, i == i[a, b])
    ice = ice * sstep(0.30, 0.75, e + 0.9 * S.noise(1.8, 4, 53))
    fine = sstep(-0.05, 0.25, S.noise(11, 4, 52)) * bare * (1 - ice)
    wide = np.clip(0.62 + 1.1 * S.noise(10, 3, 54), 0.12, 1.25)                   # some cracks gape, others are hairlines
    deep = np.exp(-(e / (0.07 + 0.24 * wide)) ** 1.5) * bare * np.clip(0.30 + 0.75 * wide, 0, 1)
    S.r = S.r + bare * 0.70 * (np.mod(i * 37.0, 1.0) - 0.5) - 0.75 * deep - 0.20 * np.exp(-(e2 / 0.16) ** 1.5) * fine - 1.1 * ice
    S.r = S.r + 0.75 * S.noise(7, 4, 33) + 0.70 * (S.noise(6.0, 6, 7, 1) - 0.45) + 0.20 * S.noise(1.5, 4, 8) + 0.45 * S.facets(4.4, 9, 0.7)
    S.rocks(240, 0.4, 1.8, 11, 2.2, where=0.9 - 0.6 * bare - ice)
    ks.light_stones([S], ks.sunlight(0.50), reach=8.0, soft=0.05)
    col = lerp('#29241f', '#4a4038', 0.5 + 0.7 * S.noise(18, 4, 21) + 0.35 * bare * (np.mod(i * 13.0, 1.0) - 0.5) + 0.3 * S.noise(3, 4, 22))
    col = lerp(col, '#57493f', 0.35 * (1 - bare))
    col = lerp(col, '#75655a', 0.48 * sstep(0.02, 0.4, -S.cavity(0.9)))
    col = tint(col, (1 - 0.35 * deep) * (1 - 0.28 * np.clip(S.cavity(0.9) / 0.5, 0, 1.0)))
    dirty = lerp('#5c6d76', '#8f9fa5', 0.5 + 0.9 * S.noise(2.4, 4, 25))
    dirty = lerp(dirty, '#3d3631', 0.75 * sstep(0.0, 0.40, S.noise(2.0, 5, 26)))
    col = lerp(col, dirty, ice)
    img = S.shade(col, ambient=0.50, key=1.34, rim=1.0, floor=0.10)
    return [ks.stone_part('body', NAME + '.dds', S, AT, (0, 0, 512), seg=48, inner=(13, 27, 41, 54, 65), edge=(74, 82, 89, 96), detail=0.2)], \
        {NAME + '.dds': (S.patch(img, 512), 'dxt1')}


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
