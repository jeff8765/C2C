# -*- coding: utf-8 -*-
"""Carbonaceous asteroid, after Bennu and Ryugu: a spinning top of coal-dark rubble with a ridge round its waist, strewn with
boulders of every size, a very few of them pale. The spin axis stands across the camera's view, so the diamond shows."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import k_space as ks      # noqa: E402

NAME = 'hz_bn_carbonaceous_asteroid'
TERRAINS = ['inner_solar_system']
AT = (0.0, 0.0, 45.0)
TURN = ks.spin(16, 0, -14)                                                   # y = the spin axis


def top(q, a=31.5, c=27.5, p=1.20):
    """spinning top: round seen from the pole, a rounded diamond seen from the side"""
    lon = np.arctan2(q[..., 2], q[..., 0])
    a = a * (1 + 0.022 * np.cos(4 * lon + 0.6) + 0.018 * np.cos(3 * lon + 2.0))
    return ((np.hypot(q[..., 0], q[..., 2]) / a) ** p + (np.abs(q[..., 1]) / c) ** p) ** (-1 / p)


def build(n=768):
    m = 1024 if n >= 700 else 512
    S = ks.Stone(top, turn=TURN, n=m)
    lat = np.degrees(np.arcsin(np.clip(S.q[..., 1], -1, 1)))
    S.r = S.r + 1.0 * S.noise(19, 3, 1) + 1.1 * np.exp(-((lat + 1.5 * S.noise(12, 2, 2)) / 6.5) ** 2) * (0.7 + 0.8 * S.noise(9, 3, 3))
    for d, R in [((-0.55, 0.42, 0.75), 6.5), ((0.50, -0.45, 0.80), 5.0), ((0.05, 0.62, 0.78), 3.6), ((-0.25, -0.60, 0.70), 4.2)]:
        S.dent(d, R, 0.30, 0.07, 0.3, 0.16, int(R * 10))
    base = S.r.copy()
    low = 1 - 0.55 * sstep(66, 86, np.degrees(S.th))                         # calmer boulders on the outline: no spikes
    S.rocks(130, 1.7, 5.4, 11, 2.2, (0.34, 0.62), (1.3, 3.0), 1.5)
    S.rocks(2000, 0.5, 2.4, 12, 2.3, (0.40, 0.80), (1.2, 3.0), 1.6)
    S.r = base + (S.r - base) * low
    S.r = S.r + 0.16 * S.noise(1.6, 4, 5) + 0.10 * S.noise(0.8, 3, 6)
    ks.light_stones([S], reach=8.0, soft=0.05)
    # ---- colour: blue-black dust, boulders a little darker or lighter, one in thirty a pale stranger
    big = S.noise(24, 4, 21)
    col = lerp('#2d2e31', '#434549', 0.5 + 0.8 * big + 0.35 * S.noise(4, 4, 22))
    stone = sstep(0.05, 0.35, (S.r - base) / low)
    t = S.tone
    rock = lerp('#2b2c2f', '#56585c', 0.5 + 0.5 * t + 0.3 * S.noise(2.0, 3, 23))
    col = lerp(col, rock, stone * (t != 0))
    col = lerp(col, '#aaa598', 0.80 * stone * (np.mod(np.abs(t) * 97.0, 1.0) > 0.988))
    col = tint(col, 1 - 0.30 * np.clip(S.cavity(0.8) / 0.5, -0.6, 1.0))
    img = S.shade(col, ambient=0.48, key=1.30, rim=0.9, floor=0.09)
    tex = S.patch(img, 512)
    return [ks.stone_part('body', NAME + '.dds', S, AT, (0, 0, 512), detail=0.55)], {NAME + '.dds': (tex, 'dxt1')}


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
