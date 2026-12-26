# -*- coding: ascii -*-
"""Round 12 "Worldwright", Act II wave 1 (batch VL, r12-model-b) - Pillars of Ashoka (BUILDING_HZ_PILLARS_OF_ASHOKA),
lot LSYSTEM_2x2 (36 x 36 world units). Version 2 (after the game pictures of 2026-12-01, BENCH_PROBES_R12.md
section 7: v1's three columns were too thin - dark posts at close zoom, lost at default zoom).

The Mauryan edict pillars (en.wikipedia.org "Pillars of Ashoka", staging\\VL\\_work\\refs\\wp_Pillars_of_Ashoka.txt:
"monolithic columns ... most of them exhibiting the characteristic Mauryan polish"; "buff-colored fine grained hard
sandstone" of Chunar; "the shafts are always plain and smooth, circular in cross-section, slightly tapering upwards";
the capital in one piece: a gently arched bell of lotus petals, the abacus with bands of motifs, the crowning animal;
"Lion Capital of Ashoka" for Sarnath's four lions back to back). Heights of 12-15 m are commonly given (not in the
fetched page).

v2 is a sign, deliberately exaggerated (the coordinator's ruling): TWO pillars instead of three, each about three
times its true thickness, the capitals oversized -
* the Sarnath-type pillar: shaft 4.6 units thick to 27, a big lotus bell, the wheel abacus and four seated lions
  back to back, crown at about 40;
* a Vaishali-type pillar with a single big lion, crown at about 29;
each on a small two-step plinth (8.6 and 7.2 units square - the real pillars have no base; the plinths ground the
columns and give them a light foot at game zoom), no railing, no lot-sized plate. Polished buff sandstone with a
sheen stripe and the edict band near the foot; a contact-shadow sheet only round the plinths. Everything runs on
down to z = -20 in the plinth's own stone.

    python scenes\\hz_wm_pillars_of_ashoka.py [quick|full]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r12_skyline_common as S  # noqa: E402
import _r12_skyline_b as SB  # noqa: E402
from _r12_skyline_common import G, tk  # noqa: E402
from _r8_gfx_improvements_common import C, lay, fill, noise_img, box_mask  # noqa: E402

NAME = 'hz_wm_pillars_of_ashoka'
LSYS = 'LSYSTEM_2x2'
BUFF = '#e2d1ab'

A = G.Atlas(256)
A.add('decal', 0, 0, 128, 128, pad=4)
A.add('shaft', 128, 0, 64, 128, pad=2)
A.grid(['bell', 'abacus', 'lion', 'mane', 'plinth', 'plinth_top', 'top', 'spare'], 192, 0, 2, 32)


def sand(U, V, iw, ih, base=BUFF, seed=0, amp=0.05):
    col = fill(U, base) * (1 - amp + 2 * amp * noise_img(U, V, iw, ih, 0.3, seed))[..., None]
    spots = noise_img(U, V, iw, ih, 0.05, seed + 1) > 0.82                    # the small dark spots of Chunar stone
    return lay(col, C(base) * 0.82, spots * 0.5)


def p_shaft(U, V, iw, ih):
    """The polished shaft (u round, v 0 = top, 1 = the foot): a vertical sheen stripe, the edict band low down."""
    col = sand(U, V, iw, ih, seed=1)
    sheen = np.exp(-((U - 0.38) / 0.08) ** 2)
    col = col * (0.94 + 0.2 * sheen)[..., None]
    band = (V > 0.76) & (V < 0.88)
    lines = band & (np.modf(V * 120)[0] < 0.4) & (noise_img(U, V, iw, ih, 0.04, 3) > 0.35)
    col = lay(col, '#8d7d60', band * 0.25)
    return lay(col, '#6e5f45', lines * 0.7)


def p_bell(U, V, iw, ih):
    """The inverted lotus bell (u round, v 0 = top): broad ribbed petals with dark grooves, a light lip."""
    col = sand(U, V, iw, ih, base='#dcc8a0', seed=4)
    rib = np.abs(np.modf(U * 16)[0] - 0.5) > 0.38
    col = lay(col, '#9c8a6a', rib * 0.9)
    return lay(col, '#f2e6c8', (V > 0.86) * 1.0)


def p_abacus(U, V, iw, ih):
    """The abacus drum: dark wheels (dharma chakra) between animals in a frieze, light mouldings."""
    col = sand(U, V, iw, ih, base='#ddcba4', seed=5)
    ph = np.modf(U * 6)[0]
    r = np.hypot((ph - 0.5) * 1.6, (V - 0.5) * 1.0)
    col = lay(col, '#6d5c42', ((r < 0.30) & (r > 0.14)) * 1.0)
    col = lay(col, '#6d5c42', ((r < 0.30) & (np.abs(np.modf(np.arctan2(V - 0.5, ph - 0.5) / np.pi * 4)[0]) < 0.25)) * 0.8)
    return lay(col, '#f0e4c6', ((V < 0.12) | (V > 0.88)) * 1.0)


def p_plinth(U, V, iw, ih):
    """A plinth step's side (v 0 = top): dressed buff blocks, a light top arris, a darker foot."""
    col = G.p_stone('#cdb991', '#8f7e60', rows=2, cols=4, seed=10)(U, V, iw, ih)
    col = lay(col, '#efe1c0', (V < 0.1) * 1.0)
    return col


A.paint('shaft', p_shaft)
A.paint('bell', p_bell)
A.paint('abacus', p_abacus)
A.paint('lion', lambda U, V, iw, ih: sand(U, V, iw, ih, base='#ecdcb8', seed=6, amp=0.08))
A.paint('mane', lambda U, V, iw, ih: lay(sand(U, V, iw, ih, base='#d6c098', seed=7, amp=0.12), '#a08c68',
                                          (noise_img(U, V, iw, ih, 0.08, 8) > 0.6) * 0.6))
A.paint('plinth', p_plinth)
A.paint('plinth_top', lambda U, V, iw, ih: G.p_stone('#d8c6a0', '#a8956f', rows=3, cols=3, seed=11)(U, V, iw, ih))
A.paint('top', lambda U, V, iw, ih: sand(U, V, iw, ih, base='#e8d8b4', seed=12))
A.paint('spare', G.p_flat('#808080', 0.0, 13))

B = G.Builder()
P = 'solid'


def plinth(x, y, b, h=0.9):
    """Two small steps (b and 0.8 b square), the lower one running on down to z = -20 in its own stone."""
    S.frustum(B, A, P, x, y, (b, b), (b - 0.3, b - 0.3), 0.0, h, 'plinth', 'plinth_top', under='plinth', base=G.BASE)
    S.frustum(B, A, P, x, y, (b * 0.78, b * 0.78), (b * 0.78 - 0.3, b * 0.78 - 0.3), h, 2 * h, 'plinth', 'plinth_top', faces='nsewt')
    return 2 * h


def pillar(x, y, z0, H, r0, r1, cap=1.0, seg=12):
    """Shaft from z0 to H (slight taper), the oversized lotus bell and the abacus; returns the abacus top."""
    SB.tapered(B, A, P, x, y, r0, r1, z0, H, 'shaft', seg=seg)
    R = r1 * cap
    hb = R * 2.0
    S.ring_band(B, A, P, x, y, r1 * 0.95, R * 1.8, H + hb * 0.12, H, 'bell', seg=seg)          # the turned-down lip
    S.ring_band(B, A, P, x, y, R * 1.8, R * 1.25, H + hb * 0.12, H + hb, 'bell', seg=seg)
    za = H + hb
    S.ring_band(B, A, P, x, y, R * 1.5, R * 1.5, za, za + R * 1.0, 'abacus', seg=seg)
    S.disc_poly(B, A, P, x, y, R * 1.5, za + R * 1.0, 'top', seg=seg)
    return za + R * 1.0


def seated_lion(x, y, z, ang, s):
    """A seated lion facing `ang` degrees, s = size (about its height): haunch, upright maned chest, head, and the
    forelegs as a front block."""
    B.set_frame(x, y, ang, z)
    S.frustum(B, A, P, -0.12 * s, 0.0, (0.62 * s, 0.5 * s), (0.5 * s, 0.42 * s), 0.0, 0.42 * s, 'lion', 'lion', faces='nsewt')
    S.frustum(B, A, P, 0.20 * s, 0.0, (0.44 * s, 0.62 * s), (0.36 * s, 0.52 * s), 0.0, 0.82 * s, 'mane', 'mane', faces='nsewt')
    S.frustum(B, A, P, 0.36 * s, 0.0, (0.3 * s, 0.34 * s), (0.26 * s, 0.3 * s), 0.74 * s, 1.0 * s, 'lion', 'lion', faces='nsewt')
    S.frustum(B, A, P, 0.44 * s, 0.0, (0.2 * s, 0.36 * s), (0.18 * s, 0.32 * s), 0.0, 0.5 * s, 'lion', 'lion', faces='nsewt')
    B.set_frame()


# ---- the Sarnath-type pillar: four lions back to back
MX, MY = -6.5, 1.0
z = plinth(MX, MY, 10.0)
zt = pillar(MX, MY, z - 0.5, 27.0, 3.0, 2.5, cap=1.0)
for k in range(4):
    a = 45 + 90 * k
    seated_lion(MX + 1.3 * math.cos(math.radians(a)), MY + 1.3 * math.sin(math.radians(a)), zt, a, 7.0)
# ---- the Vaishali-type pillar: one big lion
VX, VY = 9.0, -1.0
z = plinth(VX, VY, 8.6)
zt2 = pillar(VX, VY, z - 0.5, 20.0, 2.6, 2.2, cap=1.0)
seated_lion(VX - 0.7, VY + 0.3, zt2, -35.0, 6.6)


# ------------------------------------------------------------------------------------------------ contact sheet
def ground(X, Y):
    P3 = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
    nz = tk.fbm(P3, 1 / 2.0, 3, 101).reshape(X.shape)
    big = tk.fbm(P3, 1 / 6.0, 2, 102).reshape(X.shape)
    rgb = G.mix_rgb(C('#9a8360'), C('#b29a74'), np.clip(big * 1.4 - 0.2, 0, 1)) * (0.86 + 0.24 * nz)[..., None]
    d = np.minimum(S.rect_outside(X - MX, Y - MY, 5.0, 5.0), S.rect_outside(X - VX, Y - VY, 4.3, 4.3))
    a = 0.6 * tk.smoothstep(3.0, 0.0, d + 1.5 * (big - 0.5)) * tk.smoothstep(-0.3, 0.3, d)
    return rgb, a


S.decal(B, A, 'decal', 18.0, solids=(P,), ground=ground,
        mask=lambda X, Y: tk.smoothstep(4.0, 1.0, np.minimum(S.rect_outside(X - MX, Y - MY, 5.0, 5.0), S.rect_outside(X - VX, Y - VY, 4.3, 4.3))),
        shade=0.35, ao_k=0.35, z=2.5, n=8)

SPEC = [(P, 'opaque', {}), ('decal', 'blend', {})]
META = {
    'type': 'BUILDING_HZ_PILLARS_OF_ASHOKA',
    'art_define': 'ART_DEF_BUILDING_HZ_PILLARS_OF_ASHOKA',
    'LSystem': LSYS,
    'nif': 'Art/Terrain/Horizons/%s/%s.nif' % (NAME, NAME),
    'fInterfaceScale': 1.1,
    'facing': 'two round pillars: the same from every side (the four lions face the four quarters).',
}
NOTES = ('Pillars of Ashoka v2: Sarnath-type pillar on a two-step plinth 8.6 square, shaft 4.6 thick to 27, oversized '
         'bell and wheel abacus, four lions (s 6.2) to about 40; Vaishali-type pillar on a 7.2 plinth, shaft 4.0 to 19, '
         'one lion (s 5.8); contact sheet round the plinths only.')

if __name__ == '__main__':
    S.main(NAME, B, A, SPEC, META, NOTES, neighbours=('eiffel_tower', 'kremlin', 'angkor_wat'))
