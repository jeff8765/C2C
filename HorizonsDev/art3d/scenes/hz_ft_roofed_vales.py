# -*- coding: ascii -*-
"""Roofed Vales (batch KS, FEATURE_HZ_ROOFED_VALES; Moon stage 1). Art define ART_DEF_FEATURE_HZ_ROOFED_VALES ->
Art/Terrain/Horizons/hz_ft_moon/hz_ft_roofed_vales[_v1|_v2].nif (shared texture hz_ft_moon.dds), fScale 1, static.

Pass 3 (after the game pictures: the low half-ellipsoid vaults read as flat glass panels dropped on the ground):
real BARREL VAULTS - three glazed half-elliptic vaults 26-30 units wide and 14-16 units high (a small city building)
with glazed end walls standing on the ground, two white arch ribs each standing proud of the glass, a strip of
lamp-lit fields and one green tree cushion inside (seen through the glass), and a soft contact shadow on the
north-west side (the game's sun stands east-south-east) that anchors the height. The three varieties differ in the
large structure: v0 three vaults end to end along a SW-NE valley, v1 three vaults on an arc round a bare middle,
v2 one long vault in the north-west and two short parallel vaults in the south-east.

    python scenes\\hz_ft_roofed_vales.py [quick|full]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _r12_ft_common as F  # noqa: E402

NAME = 'hz_ft_roofed_vales'
LAYOUTS = {   # x, y, length, half-width, crown height, rotation (the vault's long axis)
    0: [(-50.0, -35.0, 48.0, 13.0, 14.0, 35.0), (0.0, 0.0, 56.0, 15.0, 16.0, 35.0), (50.0, 35.0, 46.0, 13.0, 14.0, 35.0)],
    1: [(-54.0, 28.0, 44.0, 13.0, 14.0, 60.0), (0.0, 58.0, 50.0, 14.0, 15.0, 0.0), (54.0, 28.0, 44.0, 13.0, 14.0, -60.0)],
    2: [(-36.0, 36.0, 64.0, 15.0, 16.0, -45.0), (34.0, -26.0, 40.0, 12.0, 13.0, 45.0), (54.0, -48.0, 36.0, 12.0, 13.0, 45.0)],
}
SUN = (0.567, -0.434)


def build(B, A, v=0):
    sl = math.hypot(*SUN)
    for k, (x, y, L, W, H, rot) in enumerate(LAYOUTS[v]):
        sx, sy = -SUN[0] / sl * H * 0.7, -SUN[1] / sl * H * 0.7
        F.decal(B, A, 'ground', x + sx, y + sy, L / 2 + 6.0, W + 5.0, rot, 'shadow', z=2.5 + 0.01 * k)
        F.strip(B, A, 'cut', x, y, L * 0.92, 2 * W * 0.85, rot, 'green_strip')
        c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        F.lump(B, A, 'solid', x + c * L * 0.2, y + s * L * 0.2, 5.5, 5.0, 7.0, 0.0, 'shrub', seg=6, seed=500 + 10 * v + k)
        F.barrel(B, A, x, y, L, W, H, rot, ribs=2)


if __name__ == '__main__':
    F.run('moon', NAME, build, sys.argv[1] if len(sys.argv) > 1 else 'quick')
