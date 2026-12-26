# -*- coding: utf-8 -*-
"""Colossus of Djehutihotep (city wonder, lot 36 x 36): the seated white giant on its sledge, four files of haulers on the
ropes and a man who pours water before the runners (tomb painting at Deir el-Bersha). A narrow slipway of packed sand
carries them; on a hill its sides show as an embankment."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import math               # noqa: E402
import numpy as np        # noqa: E402
import meshkit as mk      # noqa: E402
import nifkit             # noqa: E402
import statue as st       # noqa: E402

NAME = 'hz_wm_colossus_of_djehutihotep'
STONE, DARK, WOOD, ROPE = '#fff3d2', '#4f4338', '#94603a', '#d8bf90'


def tube(pts, r, col, seg=4):
    import trees_v2
    V, F, UV = trees_v2.tube(pts, [r] * len(pts), seg)
    m = trees_v2.outward(V, F, UV)
    m.n = nifkit.vertex_normals(m.v, m.f)
    return st.tinted(m, col)


def block(c, h, col, base=None):
    """A sharp box with flat normals (sledge beams); base = the box runs on down to this height."""
    x, y, z = c
    m = mk.box(2 * h[0], 2 * h[1], 2 * h[2], z0=-h[2])
    m.translate(x, y, z)
    if base is not None:
        m.v[:, 2] = np.where(m.v[:, 2] < z, base, m.v[:, 2])
    m.uv = np.stack([(m.v[:, 0] + m.v[:, 1]) * 0.07, m.v[:, 2] * 0.07], 1)
    return st.tinted(m, col, np.where(m.v[:, 2] > z, 1.0, 0.72))


def build():
    ms, spots = [], []
    y0, z0 = 7.2, 3.0                                              # the sledge stands behind the middle, the haulers before it
    # ---- the statue: one skin
    S = st.Solid()
    q = lambda x, y, z: (x, y + y0, z + z0)
    S.block(q(0, -0.6, 1.0), (3.6, 5.8, 0.9), STONE, r=0.3)
    S.block(q(0, 1.9, 5.0), (3.4, 3.2, 3.5), STONE, r=0.35)
    S.block(q(0, 4.3, 8.4), (2.5, 0.80, 6.2), STONE, r=0.3)
    S.ball(q(0, 1.4, 9.4), (2.45, 1.75, 2.6), STONE)
    S.ball(q(0, 1.3, 12.4), (3.15, 1.75, 1.75), STONE)
    S.limb(q(-2.7, 1.2, 13.0), q(2.7, 1.2, 13.0), 1.2, 1.2, STONE)
    S.limb(q(0, 1.2, 13.5), q(0, 1.0, 15.2), 1.0, 0.95, STONE)
    for s in (-1, 1):
        S.path([q(s * 3.4, 1.2, 12.8), q(s * 3.6, 0.9, 9.9), q(s * 2.0, -2.9, 9.2)], [1.05, 0.85, 0.65], STONE)
        S.ball(q(s * 1.75, -3.5, 9.1), (0.75, 1.15, 0.45), STONE)
        S.limb(q(s * 1.6, 1.0, 7.9), q(s * 1.6, -3.9, 7.8), 1.55, 1.30, STONE)
        S.path([q(s * 1.6, -4.2, 7.7), q(s * 1.55, -4.0, 4.8), q(s * 1.5, -3.9, 2.4)], [1.25, 1.05, 0.80], STONE)
        S.block(q(s * 1.5, -5.0, 2.25), (0.75, 1.55, 0.45), STONE, r=0.35)
    S.ball(q(0, 0.10, 16.3), (1.75, 1.85, 2.05), STONE)                # head, then the dark wig with its lappets and the beard
    S.ball(q(0, -1.35, 15.35), (0.95, 0.60, 0.60), STONE)
    S.ball(q(0, 1.75, 17.0), (2.35, 1.80, 1.75), DARK)
    S.ball(q(0, 0.95, 18.0), (1.95, 1.75, 0.95), DARK)
    for s in (-1, 1):
        S.path([q(s * 2.05, 1.3, 16.9), q(s * 2.30, 0.7, 14.7), q(s * 1.75, -0.45, 12.7)], [0.80, 0.85, 0.55], DARK)
        S.ball(q(s * 0.68, -1.55, 16.75), (0.40, 0.28, 0.26), DARK)
    S.limb(q(0, -1.60, 14.6), q(0, -1.55, 12.7), 0.50, 0.40, DARK)
    S.limb(q(-1.7, -0.75, 17.9), q(1.7, -0.75, 17.9), 0.26, 0.26, '#d9b45a')     # a gilded band on the brow
    S.limb(q(-0.9, -0.85, 9.9), q(0.9, -0.85, 9.9), 0.30, 0.30, '#d9b45a')     # a gilded belt
    ms.append(S.mesh(0.66, blend=0.42, texel=0.10, reach=3.0, soft=0.16, floor=z0 + 0.15, ao=0.72))
    # ---- the sledge: runners with a raised nose, cross beams, lashings
    for s in (-1, 1):
        ms.append(block((s * 3.0, y0 - 0.2, 1.6), (0.80, 7.8, 1.3), WOOD))
        ms.append(tube([(s * 3.0, y0 - 7.4, 1.7), (s * 3.0, y0 - 9.2, 2.1), (s * 3.0, y0 - 10.6, 3.9)], 0.95, WOOD, 5))
    for y in (-6.4, -2.2, 2.2, 6.4):
        ms.append(block((0, y0 + y, 2.95), (4.6, 0.60, 0.45), '#7e502e'))
    spots.append((0, y0, 5.5, 9.5))
    k = [(4.3, 3.3), (3.75, 10.6), (2.6, 12.55), (1.4, 12.75), (0, 12.2)]       # lashings: over the knees, round the shins
    for pts in ([(x, y0 - 3.0, z) for x, z in k], [(4.3, y0 - 4.4, 3.3), (3.05, y0 - 5.0, 7.0), (1.6, y0 - 5.65, 7.6), (0, y0 - 5.3, 7.6)]):
        ms.append(tube(pts + [(-x, y, z) for x, y, z in pts[-2::-1]], 0.25, ROPE, 4))
    # ---- people
    A = st.Solid()
    st.person(A, (0.0, y0 - 9.0, 3.0), 0, 4.6, arms='pour', skin='#8f5836', kilt='#e6b45c', fat=1.35)
    A.ball((0.0, y0 - 11.0, 5.6), (0.62, 0.62, 0.75), '#c2562e')
    ms.append(A.mesh(0.42, blend=0.16, texel=0.10, reach=1.2, soft=0.08))
    rng = np.random.default_rng(5)
    for f, x in enumerate((-8.4, -2.9, 2.9, 8.4)):
        a = np.array([(-2.8, -0.9, 0.9, 2.8)[f], y0 - 9.8, 3.0])
        b = np.array([x, -17.6, 2.9])
        ms.append(tube([a, (a + b) / 2 - np.array([0, 0, 0.2]), b], 0.20, ROPE, 3))
        F = st.Solid()
        for k in range(4):
            t = 0.34 + 0.205 * k
            c = a + (b - a) * t
            c = np.array([c[0] + (0.85 if k % 2 else -0.85), c[1], 0.35])
            spots.append((c[0], c[1], 1.5, 1.9))
            st.person(F, c, math.degrees(math.atan2(b[0] - a[0], a[1] - b[1])), 5.2 * (0.95 + 0.1 * rng.random()), kilt='#fbf5e6', fat=1.5,
                      skin=('#9a5f3a', '#87502f', '#a96c44')[int(rng.integers(3))], hair='#f3ead4' if rng.random() < 0.45 else '#241a14', lean=26, arms='pull', stride=0.17)
        ms.append(F.mesh(0.60, blend=0.16, texel=0.10, reach=1.4, soft=0.08, floor=0.2, ao=0.7))

    def paint(X, Y, C):
        wet = np.clip(1.25 - np.abs(np.abs(X) - 3.0) / 1.6, 0, 1) * (Y < y0 + 8) + np.clip(1.2 - np.hypot(X / 5.0, (Y - (y0 - 11.5)) / 3.5), 0, 1)
        C = C * (1 - 0.42 * np.clip(wet, 0, 1))[..., None]
        return st.occlude(C, X, Y, spots, 0.40)
    ms.append(st.road([(0, 17.4), (0, 16.2), (0, 14.5), (0, 4), (0, -4), (0, -13.5), (0, -16.8), (0, -18.4)], [3.6, 5.4, 6.3, 6.6, 8.4, 11.2, 10.4, 7.6], z=0.35, col='#dcc391', paint=paint, seed=4, step=1.2, rough=0.55))
    m = mk.merge(ms)
    return [nifkit.Part('solid', m, NAME + '.dds', kind='opaque', emissive=st.GLOW)], {NAME + '.dds': (st.stone_tile(128, 5, 0.10), 'dxt1')}


if __name__ == '__main__':
    import cityview
    cityview.main(NAME, build, lot=36.0)
