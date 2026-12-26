# -*- coding: ascii -*-
# Ownership (2026-12-01 ~20:50): batch VK (r12-model-probe). r12-model-b had claimed Nabta Playa first; this file was
# written over model-b's draft by mistake at ~20:42 (wave1_VK.md INCIDENT); model-b then gave the model up to VK
# (staging\VL\_work\wave1_VL.md).
"""Round 12 "Worldwright", Act II wave 1 - Nabta Playa (BUILDING_HZ_NABTA_PLAYA), LSYSTEM_2x2.

The Neolithic site in the Nubian desert (Wikipedia "Nabta Playa": in the 5th millennium BC "alignments of stones that
may have indicated the rising of certain stars and a 'calendar circle' that indicates the approximate direction of
summer solstice sunrise"; "Near the Calendar Circle, which is made of smaller stones, there are alignments of large
megalithic stones"; the "gates" are pairs of stones in the ring). The real circle is only about 4 m across with
knee-high stones: on a city lot it would vanish, so the model is SYMBOLIC IN SCALE (about 4 x): a ring of 24 upright
sandstone slabs 18 units across with two gates of paired taller stones (north-south and toward the solstice sunrise
in the north-east), six stones inside, and an alignment of five large megaliths leading away to the south-east, as
the pack's splash paints it. Every stone runs on down in the same stone (hill rule); a soft sand sheet round the ring.

    python scenes\\hz_wm_nabta_playa.py [quick|full]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r12_skyline_common as S  # noqa: E402
from _r12_skyline_common import G, tk  # noqa: E402
from _r8_gfx_improvements_common import C, lay, fill, noise_img  # noqa: E402

NAME = 'hz_wm_nabta_playa'
LSYS = 'LSYSTEM_2x2'

A = G.Atlas(256)
A.add('decal', 0, 0, 128, 128, pad=4)
A.grid(['stone1', 'stone2', 'stone3', 'top1', 'top2', 'mega', 'mega_top', 'spare'], 128, 0, 4, 32)


def p_stone(base, seed):
    def f(U, V, iw, ih):
        col = fill(U, base) * (0.82 + 0.3 * noise_img(U, V, iw, ih, 0.25, seed))[..., None]
        col = lay(col, C(base) * 0.7, (noise_img(U, V, iw, ih, 0.6, seed + 1) > 0.68) * 0.6)
        return col * (1.0 - 0.10 * V)[..., None]             # a little darker toward the foot
    return f


A.paint('stone1', p_stone('#ddcfae', 1))           # v2: light sandstone - contrast against dark city ground and scrub
A.paint('stone2', p_stone('#cfbf9b', 2))
A.paint('stone3', p_stone('#e6dbc0', 3))
A.paint('top1', G.p_flat('#ece3cc', 0.08, 4))
A.paint('top2', G.p_flat('#e2d6ba', 0.08, 5))
A.paint('mega', p_stone('#d2c29e', 6))
A.paint('mega_top', G.p_flat('#e8dec6', 0.08, 7))
A.paint('spare', G.p_flat('#808080', 0.0, 8))

B = G.Builder()
P = 'solid'
rng = np.random.default_rng(12)
CX, CY = -3.0, 3.0
R = 10.0


def slab(x, y, w, d, h, rot, cell, top, lean=0.0):
    """An upright slab w x d x h, turned `rot` degrees, a little narrower at the top, its foot running on down in the
    same stone (a hill shows more stone, never a skirt)."""
    B.set_frame(x, y, rot)
    S.frustum(B, A, P, 0.0, 0.0, (w, d), (w * 0.8, d * 0.8), 0.0, h, cell, top, under=cell, base=-8.0)
    B.set_frame()


# the ring: 24 slabs, tangential, with two gates (pairs of taller stones) at north-south and the solstice bearing
GATES = (90.0, 270.0, 62.0)          # compass-free angles in the model (0 = +x): north, south, north-east sunrise
NR = 16                              # v2: fewer, much taller stones (they must stand above city scrub of 6-8 units)
for k in range(NR):
    a = 360.0 * k / NR + rng.uniform(-3, 3)
    gate = min(abs((a - g + 180) % 360 - 180) for g in GATES) < 12
    h = (16.0 if gate else 9.5) + rng.uniform(-0.8, 1.2)
    x, y = CX + R * math.cos(math.radians(a)), CY + R * math.sin(math.radians(a))
    slab(x, y, (3.0 if gate else 2.5) + rng.uniform(-0.2, 0.3), 1.3, h, a + 90.0 + rng.uniform(-8, 8), ('stone1', 'stone2', 'stone3')[k % 3], ('top1', 'top2')[k % 2])
# six stones inside (the "Orion" group of the later claims - shown only as a cluster)
for (dx, dy, h) in ((-2.6, -2.0, 8.0), (1.8, -3.0, 7.0), (0.6, 2.6, 9.0)):
    slab(CX + dx, CY + dy, 2.2, 1.3, h, rng.uniform(0, 180), 'stone3', 'top1')
# the megalith alignment leading away to the south-east, larger slabs
for j in range(4):
    t = j / 3.0
    x, y = CX + 11.0 + 5.5 * t, CY - 9.5 - 5.5 * t
    slab(x, y, 3.4, 1.8, 14.0 - 3.0 * t + rng.uniform(-0.6, 0.6), -40.0 + rng.uniform(-10, 10), 'mega', 'mega_top')


def ground(X, Y):
    P3 = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
    nz = tk.fbm(P3, 1 / 2.5, 3, 21).reshape(X.shape)
    big = tk.fbm(P3, 1 / 7.0, 2, 22).reshape(X.shape)
    rgb = G.mix_rgb(C('#c9a777'), C('#b48f5f'), np.clip(big * 1.4 - 0.2, 0, 1)) * (0.88 + 0.2 * nz)[..., None]
    d = np.hypot(X - CX, Y - CY) / (R + 3.5) + 0.25 * (big - 0.5)
    a = 0.35 * tk.smoothstep(1.0, 0.75, d)
    return rgb, a


def outline(X, Y):
    P3 = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
    wob = (tk.fbm(P3, 1 / 4.0, 2, 23).reshape(X.shape) - 0.5) * 3.0
    ring = tk.smoothstep(R + 5.5, R + 2.0, np.hypot(X - CX, Y - CY) + wob)
    line = tk.smoothstep(4.0, 1.0, G.seg_dist(X, Y, [(CX + 11.0, CY - 9.5), (CX + 16.5, CY - 15.0)]) + wob)
    return np.maximum(ring, line)


S.decal(B, A, 'decal', 18.0, solids=(P,), ground=None, mask=outline, shade=0.55, ao_k=0.35, z=2.5, n=6)   # v2: shadow only, no sand

SPEC = [(P, 'opaque', {}), ('decal', 'blend', {})]
META = {
    'type': 'BUILDING_HZ_NABTA_PLAYA',
    'art_define': 'ART_DEF_BUILDING_HZ_NABTA_PLAYA',
    'LSystem': LSYS,
    'nif': 'Art/Terrain/Horizons/%s/%s.nif' % (NAME, NAME),
    'fInterfaceScale': 1.6,
    'facing': ('round: reads the same from every side; the megalith alignment runs to the south-east (+x, -y).'),
}
NOTES = ('Nabta Playa v2 (larger than life): ring of 16 light sandstone slabs 20 across (9-11 high) with three gates of '
         'tall pairs (15-17), three stones inside (7-9), an alignment of four megaliths (11-14) to the south-east; '
         'contact shadow only (no sand sheet); every stone runs down to -8 in the same stone.')

if __name__ == '__main__':
    S.main(NAME, B, A, SPEC, META, NOTES, neighbours=('eiffel_tower', 'stonehenge', 'angkor_wat'))
