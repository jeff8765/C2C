# -*- coding: utf-8 -*-
"""Trojan swarm: the crowd that shares Jupiter's orbit, as the Lucy mission meets it: ten bodies, no two of one shape: dark
red ones and grey ones, a long one, a flat one, a broken one, and a pair that circles itself (Patroclus and Menoetius)."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import k_space as ks      # noqa: E402

NAME = 'hz_bn_trojan_swarm'
TERRAINS = ['outer_solar_system']
AT = (0.0, 0.0, 45.0)
RED, RUST, BROWN, GREY, SLATE = ('#4b2b25', '#86564a'), ('#5d4032', '#9c7862'), ('#4a3e38', '#87746a'), ('#59595b', '#9b9792'), ('#44474c', '#787c82')
#         centre (right, up, near)  half axes            power chips turn             tones  dents  place in the texture  points
BODIES = [((-9.0, -3.5, 0.0), (13.8, 11.0, 11.0), 2.1, 0, (10, 20, 18), RED, 6, (0, 0, 208), 17),
          ((19.5, 8.5, -7.0), (10.2, 7.6, 7.8), 2.0, 13, (30, 10, -24), GREY, 5, (212, 0, 156), 16),
          ((-31.0, 11.5, 3.0), (7.6, 7.0, 7.0), 2.0, 0, (0, 40, 10), BROWN, 3, (372, 0, 140), 14),          # the pair
          ((-18.0, 18.5, 5.0), (5.8, 5.4, 5.2), 2.0, 0, (0, 10, 60), BROWN, 2, (372, 144, 108), 12),
          ((13.0, -14.0, 9.0), (10.8, 4.6, 4.6), 2.2, 0, (0, 16, 27), RUST, 3, (212, 160, 156), 14),          # the long one
          ((-31.5, -13.0, 8.0), (6.0, 4.4, 4.8), 2.0, 12, (50, 20, 5), SLATE, 3, (0, 212, 116), 12),
          ((2.5, 17.5, -4.0), (5.0, 3.8, 4.0), 1.5, 0, (20, 0, -20), RUST, 2, (120, 212, 88), 9),
          ((36.0, -2.0, 4.0), (4.4, 3.4, 3.2), 2.0, 11, (10, 60, 40), RED, 2, (120, 304, 76), 9),
          ((-17.0, -21.0, 6.0), (3.2, 2.4, 2.4), 2.0, 10, (40, 40, 40), GREY, 2, (200, 320, 60), 8),
          ((34.5, 18.5, -8.0), (2.4, 1.9, 1.8), 2.0, 9, (10, 70, 20), BROWN, 1, (264, 320, 44), 7)]


def build(n=768):
    f = 2 if n >= 700 else 1
    S = []
    for i, (c, ax, pw, chips, turn, tones, dents, box, seg) in enumerate(BODIES):
        shape = ks.chipped([1.06 * v for v in ax], chips, 5 + i, 14.0, 0.30) if chips else ks.ellipsoid(*ax, power=pw)
        s = ks.Stone(shape, c, ks.spin(*turn), int(box[2] * 1.6 * f) // 2 * 2)
        a = ax[0]
        s.r = s.r * (1 + (0.05 if chips else 0.10) * fbm3(s.q, 1.4, 3, 50 + i) + 0.03 * fbm3(s.q, 3.4, 3, 70 + i))
        s.pale = np.zeros(s.r.shape)
        rng = np.random.default_rng((300, 301, 302, 303, 304, 317, 306, 307, 308, 309)[i])
        for j in range(dents * 4):
            u, z = rng.random() * 2 * math.pi, 1 - 1.15 * rng.random()
            R = a * (0.42 * rng.random() + 0.10 if j < 2 else 0.05 + 0.16 * rng.random() ** 2)
            s.dent((math.sqrt(1 - z * z) * math.cos(u), math.sqrt(1 - z * z) * math.sin(u), z), R, 0.30, 0.08, 0.2, 0.12, 10 * i + j, s.pale if j % 4 == 3 else None)
        s.r = s.r + 0.030 * a * (s.noise(0.45 * a, 5, 90 + i, 1) - 0.45) + 0.012 * a * s.noise(0.13 * a, 4, 91 + i)
        if i == 0:                                                           # the big one: two old basins, a broken shoulder, boulders
            s.dent((-0.42, 0.30, 0.86), 6.2, 0.30, 0.07, 0.25, 0.12, 901)
            s.dent((0.30, -0.52, 0.80), 4.4, 0.34, 0.09, 0.20, 0.12, 902)
            for j in range(26):
                u, z = rng.random() * 2 * math.pi, 1 - 1.1 * rng.random()
                s.dent((math.sqrt(1 - z * z) * math.cos(u), math.sqrt(1 - z * z) * math.sin(u), z), 0.7 + 2.0 * rng.random() ** 2.5, 0.36, 0.10, 0.15, 0.10, 910 + j)
            s.r = s.r + 0.16 * s.facets(5.5, 903, 1.0) + 0.45 * s.noise(6.0, 4, 904) + 0.14 * s.noise(1.6, 4, 906)
            s.rocks(90, 0.4, 1.3, 905, 2.2)
        S.append(s)
    ks.light_stones(S, reach=6.0, soft=0.05)
    k = 512 * f
    tex = np.zeros((k, k, 3)) + 0.2
    meshes = []
    for i, (s, (c, ax, pw, chips, turn, tones, dents, box, seg)) in enumerate(zip(S, BODIES)):
        a = ax[0]
        col = lerp(tones[0], tones[1], 0.5 + 0.8 * s.noise(0.9 * a, 4, 121 + i) + 0.35 * s.noise(0.22 * a, 4, 141 + i))
        col = lerp(col, '#d8cabd', 0.50 * s.pale)
        hollow = s.cavity(0.06 * a) / (0.03 * a)
        col = lerp(col, lerp(tones[1], '#efe4d8', 0.35), 0.45 * np.clip(-hollow, 0, 1))
        col = tint(col, 1 - 0.30 * np.clip(hollow, -0.5, 1.0))
        ks.paste(tex, s.patch(s.shade(col, ambient=0.35, key=1.18, rim=0.50), box[2] * f), box)
        uv = tuple(v / 512 for v in (box[0] + 0.75, box[1] + 0.75, box[0] + box[2] - 0.75, box[1] + box[2] - 0.75))
        big = seg >= 14
        meshes.append(s.mesh(AT, uv, seg=seg, limb=2, inner=(20, 42, 62) if big else (30, 58), edge=(76, 90) if big else (80, 95), outer=(112,) if big else (122,), detail=0.25))
    return [nifkit.Part('body', mk.merge(meshes), NAME + '.dds', emissive=(0.05, 0.05, 0.05))], {NAME + '.dds': (resize(tex, 512) if f > 1 else tex, 'dxt1')}


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
