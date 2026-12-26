# -*- coding: utf-8 -*-
"""Minimoon (2006 RH120, 2020 CD3): one boulder of a few metres that the Earth has caught for a while: angular, bright with
sun, chips tumbling beside it, and the thin ghost of the loops that it flies before it gets away again."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import k_space as ks      # noqa: E402

NAME = 'hz_bn_minimoon'
TERRAINS = ['cislunar_space']
AT = (0.0, 0.0, 45.0)
#        centre (right, up, near)   size            planes seed  place in the texture
CHIPS = [((-27.0, 9.0, 5.0), (4.6, 3.4, 3.4), 11, 5, (384, 0, 84)), ((23.5, -13.5, 9.0), (3.6, 2.8, 2.6), 10, 8, (384, 92, 68)),
         ((25.0, 13.0, -8.0), (2.5, 2.1, 1.9), 9, 3, (384, 168, 52)), ((-20.0, -15.0, 11.0), (2.0, 1.6, 1.5), 9, 4, (444, 168, 48)),
         ((-33.0, 0.5, 8.0), (1.6, 1.3, 1.2), 8, 6, (384, 228, 40))]


def rock(S, seed, size):
    """broken stone: facets, chipped edges, grain"""
    S.r = S.r + 0.050 * size * S.facets(size * 0.55, seed + 20, 0.05 * size) + 0.022 * size * S.facets(size * 0.20, seed + 21, 0.03 * size)
    e = S.cavity(size * 0.10)
    S.r = S.r + 0.020 * size * S.noise(size * 0.75, 4, seed + 1) + 0.010 * size * S.noise(size * 0.16, 5, seed + 2, 1) - 0.30 * np.clip(-e, 0, 0.05 * size) * (1 + S.noise(size * 0.12, 3, seed + 3))


def paint(S, seed, size):
    g = S.noise(size * 0.9, 4, seed + 5) + 0.45 * S.facets(size * 0.7, seed + 8, 0.05 * size)
    col = lerp('#968571', '#d8ccb4', 0.5 + 0.8 * g + 0.30 * S.noise(size * 0.12, 4, seed + 6))
    col = lerp(col, '#75624e', 0.55 * sstep(0.08, 0.5, S.noise(size * 0.5, 5, seed + 7)))
    col = lerp(col, '#fff1d6', 0.55 * sstep(0.01, 0.045, -S.cavity(size * 0.05) / size))
    return tint(col, 1 - 0.32 * np.clip(S.cavity(size * 0.05) / (0.02 * size), -0.4, 1.0))


def build(n=768):
    f = 2 if n >= 700 else 1
    B = ks.Stone(ks.chipped((21.0, 16.0, 16.0), 15, 7, 26.0, 0.30), turn=ks.spin(18, 30, 24), n=1024 if f > 1 else 512)
    rock(B, 10, 17.0)
    e, _ = B.cracks(13.0, 6, 3.0)
    B.r = B.r - 0.35 * np.exp(-(e / 0.16) ** 1.5) * sstep(-0.1, 0.3, B.noise(12, 3, 18))
    for i, (d, R) in enumerate([((0.30, 0.25, 0.92), 1.7), ((-0.35, -0.25, 0.90), 1.2), ((0.55, -0.35, 0.75), 0.9), ((-0.1, 0.62, 0.78), 1.0)]):
        B.dent(d, R, 0.36, 0.10, 0.1, 0.10, i)
    S = [B]
    for c, ax, pl, sd, box in CHIPS:
        q = ks.Stone(ks.chipped(ax, pl, sd, 24.0, 0.32), c, ks.spin(sd * 31, sd * 47, sd * 23), 256 if f > 1 else 128)
        rock(q, sd * 7, ax[0])
        S.append(q)
    ks.light_stones(S, reach=8.0, soft=0.04, dust=0.35)
    k = 512 * f
    tex = np.zeros((k, k, 4))
    meshes = []
    for i, s in enumerate(S):
        box = (0, 0, 376) if i == 0 else CHIPS[i - 1][4]
        size = 17.0 if i == 0 else CHIPS[i - 1][1][0]
        img = s.shade(paint(s, 40 + 9 * i, size), ambient=0.30, key=1.16, rim=0.40)
        ks.paste(tex, np.dstack([s.patch(img, box[2] * f), np.ones((box[2] * f,) * 2)]), box)
        uv = tuple(v / 512 for v in (box[0] + 0.75, box[1] + 0.75, box[0] + box[2] - 0.75, box[1] + box[2] - 0.75))
        if i == 0:
            meshes.append(s.mesh(AT, uv, seg=36, detail=0.12))
        else:
            meshes.append(s.mesh(AT, uv, seg=8, limb=2, inner=(40,), edge=(74, 92), outer=(118, 150), detail=0.15))
    # ---- the path: three loops that close in from the left and open again to the right
    W, H = 512 * f, 24 * f
    t = np.linspace(0, 1, W)
    v = (np.arange(H) + 0.5) / H * 2 - 1
    fade = sstep(0.0, 0.20, t) * sstep(1.0, 0.82, t)
    dash = sstep(-0.35, 0.35, np.sin(t * 2 * math.pi * 64))
    line = np.exp(-(v / 0.34) ** 2)[:, None] * fade * (0.16 + 0.84 * dash)
    y0 = 470 * f
    tex[y0 - 10 * f:, :, :3] = C('#ffe2a8')
    tex[y0:y0 + H, :, 3] = 0.66 * line
    g = np.linspace(0, 1, 90)
    ang = 2 * math.pi * (1.42 * g + 0.04)
    rad = 26.0 + 22.0 * np.abs(2 * g - 1) ** 2.6
    o = np.stack([rad * np.cos(ang), rad * np.sin(ang), np.zeros(90)], -1)
    pts = o @ ks.spin(-58, 12, 16).T
    path = nifkit.Part('path', ks.path_mesh(pts, 1.7, AT, (0.002, 470 / 512, 0.998, 494 / 512)), NAME + '.dds', kind='blend', double_sided=True, emissive=(0.8, 0.8, 0.8))
    return [nifkit.Part('body', mk.merge(meshes), NAME + '.dds', emissive=(0.05, 0.05, 0.05)), path], {NAME + '.dds': (resize(tex, 512) if f > 1 else tex, 'dxt5')}


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
