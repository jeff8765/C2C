# -*- coding: ascii -*-
"""Round 12 "Worldwright", Act II wave 1 (batch VK) - Tower of Jericho (BUILDING_HZ_TOWER_OF_JERICHO), LSYSTEM_2x2.

The Pre-Pottery Neolithic A tower of Tell es-Sultan (Wikipedia "Tower of Jericho": "an 8.5-metre-tall stone
structure built ... around 8000 BC"; "Conical in shape, the tower is almost 9 metres in diameter at the base,
decreasing to 7 metres at the top with walls approximately 1.5 metres thick"; Kenyon found it "built against the wall
inside the town"; an inner stair of 22 steps rises from a door at its foot). At 2.2 units per metre: a rough-stone
drum 19.8 across at the foot, 15.4 at the top, 18.7 high, a low doorway at the foot (east) and the dark mouth of the
stair on the flat top; a 26-unit stub of the town wall behind it (west) and two date palms, as the pack's splash
shows. The drum and wall run on down in the same rough stone (hill rule).

    python scenes\\hz_wm_tower_of_jericho.py [quick|full]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r12_skyline_common as S  # noqa: E402
from _r12_skyline_common import G, E, tk  # noqa: E402
from _r8_gfx_improvements_common import C, lay, fill, noise_img, box_mask, h1  # noqa: E402

NAME = 'hz_wm_tower_of_jericho'
LSYS = 'LSYSTEM_2x2'
STONE = '#b59f7e'
K = 2.2

A = G.Atlas(256)
A.add('decal', 0, 0, 128, 128, pad=4)
A.add('drum', 128, 0, 128, 64, pad=2)
A.grid(['top', 'hole', 'wall', 'wall_top', 'door', 'trunk', 'frond', 'spare'], 128, 64, 4, 32)


def p_rubble(base, seed, courses=10, stones=14):
    """Rough, unshaped field stones in irregular courses with dark mud mortar (v 0 = top)."""
    def f(U, V, iw, ih):
        row = np.floor(V * courses)
        off = h1(row, seed) * 0.7
        cell = np.floor(U * stones + off)
        col = fill(U, base) * (0.82 + 0.3 * h1(row * 31 + cell, seed + 1)[..., None])
        col *= (0.9 + 0.15 * noise_img(U, V, iw, ih, 0.4, seed))[..., None]
        fr = V * courses - row
        cj = np.modf(U * stones + off)[0]
        mortar = (fr > 0.82) | (cj < 0.08) | (noise_img(U, V, iw, ih, 0.9, seed + 2) > 0.75)
        return lay(col, '#6e5d47', mortar * 0.75)
    return f


def p_door(U, V, iw, ih):
    col = p_rubble(STONE, 5, 8, 10)(U, V, iw, ih)
    col = lay(col, '#c9b591', box_mask(U, V, 0.36, 0.64, 0.50, 0.56))       # the lintel slab
    return lay(col, '#231c15', box_mask(U, V, 0.39, 0.61, 0.56, 1.0))


A.paint('drum', p_rubble(STONE, 1, 12, 28))
A.paint('top', p_rubble('#a99272', 2, 6, 6))
A.paint('hole', G.p_flat('#1d1712', 0.05, 3))
A.paint('wall', p_rubble('#ad9675', 4, 7, 10))
A.paint('wall_top', G.p_flat('#9d8767', 0.08, 6))
A.paint('door', p_door)
A.paint('trunk', lambda U, V, iw, ih: fill(U, '#6b5237') * (1 - 0.25 * (np.modf(V * 14)[0] < 0.3))[..., None])
A.paint('frond', S.p_frond)
A.paint('spare', G.p_flat('#808080', 0.0, 9))

B = G.Builder()
P = 'solid'
F = 'fronds'
TX, TY = 2.0, 1.0
R0, R1, H = 4.5 * K, 3.5 * K, 8.5 * K
SEG = 16
# the drum: below ground at the same batter, above it the rubble courses
S.ring_band(B, A, P, TX, TY, R0 + (R0 - R1) * 20.0 / H, R0, G.BASE, 0.0, 'drum', seg=SEG, u_rep=2.0)
S.ring_band(B, A, P, TX, TY, R0, R1, 0.0, H, 'drum', seg=SEG, u_rep=2.0)
# the flat top with the stair's mouth
S.annulus(B, A, P, TX, TY, 0.0, R1, H, 'top', seg=SEG)
hx, hy = TX + 1.2, TY - 1.0
pts = np.array([[hx - 1.6, hy - 1.6, H + 0.06], [hx + 1.6, hy - 1.6, H + 0.06], [hx + 1.6, hy + 1.6, H + 0.06], [hx - 1.6, hy + 1.6, H + 0.06]])
B.poly(P, pts, G.quad_uv(A.uv('hole')), out=(0, 0, 1), local=False)
# the doorway at the foot (east): a flat panel just proud of the drum
a0 = math.radians(-12.0)
dx, dy = math.cos(a0), math.sin(a0)
c = np.array([TX + (R0 - 0.25) * dx + 0.2 * dx, TY + (R0 - 0.25) * dy + 0.2 * dy])
t = np.array([-dy, dx]) * 2.4
pts = np.array([np.r_[c - t, -0.5], np.r_[c + t, -0.5], np.r_[c + t + np.array([-dx, -dy]) * 0.9, 6.0], np.r_[c - t + np.array([-dx, -dy]) * 0.9, 6.0]])
B.poly(P, pts, G.quad_uv(A.uv('door')), out=(dx, dy, 0.1), local=False)

# the stub of the town wall behind the tower (west), touching it
E.ybox(B, A, P, TX - R0 - 0.5, TY, 0, 4.0, 26.0, G.ZB, 3.6 * K, 'wall', 'wall_top', base=G.BASE)

# two date palms
S.palm(B, A, TX + 9.5, TY + 10.0, 14.0, seed=1, trunk_part=P, frond_part=F)
S.palm(B, A, TX - 12.0, TY - 12.0, 12.5, seed=2, trunk_part=P, frond_part=F)


def outline(X, Y):
    P3 = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
    wob = (tk.fbm(P3, 1 / 4.0, 2, 41).reshape(X.shape) - 0.5) * 3.0
    tower = tk.smoothstep(R0 + 4.0, R0 + 0.5, np.hypot(X - TX, Y - TY) + wob)
    wall = tk.smoothstep(3.5, 0.5, S.rect_outside(X - (TX - R0 - 0.5), Y - TY, 2.0, 13.0) + wob)
    return np.maximum(tower, wall)


S.decal(B, A, 'decal', 18.0, solids=(P,), ground=None, mask=outline, shade=0.5, ao_k=0.35, z=2.5, n=6)

SPEC = [(P, 'opaque', {}), (F, 'cutout', {'double_sided': True}), ('decal', 'blend', {})]
META = {
    'type': 'BUILDING_HZ_TOWER_OF_JERICHO',
    'art_define': 'ART_DEF_BUILDING_HZ_TOWER_OF_JERICHO',
    'LSystem': LSYS,
    'nif': 'Art/Terrain/Horizons/%s/%s.nif' % (NAME, NAME),
    'fInterfaceScale': 1.4,
    'facing': ('round: reads from every side; the doorway faces east (+x), the town wall stub stands behind it on the '
               'west (-x).'),
}
NOTES = ('Tower of Jericho: rubble-stone drum %.1f -> %.1f across, %.1f high (2.2 u/m), doorway at the foot (east), stair '
         'mouth on the top; town wall stub 26 x 4 x 7.9 to the west; two date palms.' % (2 * R0, 2 * R1, H))

if __name__ == '__main__':
    S.main(NAME, B, A, SPEC, META, NOTES, neighbours=('eiffel_tower', 'kremlin', 'angkor_wat'))
