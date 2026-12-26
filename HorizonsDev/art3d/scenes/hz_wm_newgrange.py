# -*- coding: ascii -*-
"""Round 12 "Worldwright", Act II wave 1 (batch VK) - Newgrange (BUILDING_HZ_NEWGRANGE), LSYSTEM_3x3.

The passage tomb in the Boyne valley (Wikipedia "Newgrange": "a large mound, built of alternating layers of earth and
stones, with grass growing on top and a reconstructed facade of flattish white quartz stones studded at intervals with
large rounded cobbles covering part of the circumference"; "85 metres wide at its widest point and 12 metres high";
"ringed by engraved kerbstones" averaging 1.5 m; the passage 19 m long; the entrance stone about 3 m long and 1.2 m
high; the roof-box over the entrance lets in the midwinter sunrise). At 0.52 units per metre the mound is 44 across;
its height is drawn about 2 x (12 instead of 6.2) so that it reads as a mound at game zoom. The white quartz revetment
with dark cobbles runs round the front (south-east, toward the camera's usual corner) with the dark entrance and the
roof-box, the grey entrance stone before it; grey kerbstones ring the back. Below the ground the mound continues as a
grassy earth bank (a hill shows more mound, never a skirt).

Version 2 (after the game pictures of 2026-12-01, where only a green mound showed): the white quartz wraps 330 degrees
of the drum (8 high, brighter, fewer dark cobbles) over a grey band of kerbstones all round, a bigger entrance with
the roof-box, and the great circle of 13 standing stones (6-8.5 high) round the mound, so that every corner view shows
white and grey stone, not only grass. Mound 36 across, 13 high.

    python scenes\\hz_wm_newgrange.py [quick|full]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r12_skyline_common as S  # noqa: E402
from _r12_skyline_common import G, E, tk  # noqa: E402
from _r8_gfx_improvements_common import C, lay, fill, noise_img, box_mask, h1  # noqa: E402

NAME = 'hz_wm_newgrange'
LSYS = 'LSYSTEM_3x3'

A = G.Atlas(256)
A.add('decal', 0, 0, 128, 128, pad=4)
A.add('quartz', 128, 0, 128, 32, pad=2)
A.add('grass', 128, 32, 64, 64, pad=2)
A.grid(['kerb', 'kerb_top', 'earth', 'entrance', 'estone', 'estone_top', 'stand', 'spare2'], 192, 32, 2, 32)
A.grid(['spare3', 'spare4'], 128, 96, 2, 32)


def p_quartz(U, V, iw, ih):
    """The revetment (v 0 = top): white quartz with scattered dark granite cobbles, a grass lip at the top."""
    col = fill(U, '#f7f7f3') * (0.94 + 0.08 * noise_img(U, V, iw, ih, 0.6, 1))[..., None]
    cx = np.floor(U * 64)
    cy = np.floor(V * 8)
    ox, oy = h1(cx * 3 + cy, 2), h1(cx + cy * 7, 3)
    dot = (np.hypot(np.modf(U * 64)[0] - ox * 0.6 - 0.2, (np.modf(V * 8)[0] - oy * 0.6 - 0.2) * 0.8) < 0.22) & (h1(cx * 11 + cy * 5, 4) < 0.22)
    col = lay(col, '#4d4a46', dot.astype(float))
    return lay(col, '#5f8f3c', V < 0.08)


def p_grass(U, V, iw, ih):
    col = fill(U, '#86ad4c') * (0.88 + 0.2 * noise_img(U, V, iw, ih, 0.3, 5))[..., None]
    return lay(col, '#7fae55', (noise_img(U, V, iw, ih, 0.1, 6) > 0.6) * 0.5)


def p_kerb(U, V, iw, ih):
    """Kerbstones (v 0 = top): grey slabs side by side, a few with incised spirals."""
    col = fill(U, '#8e8b84') * (0.85 + 0.25 * noise_img(U, V, iw, ih, 0.4, 7))[..., None]
    ph = np.modf(U * 16)[0]
    col = lay(col, '#4a4741', (ph < 0.06) * 0.8)
    col = lay(col, '#5f8f3c', V < 0.10)
    return col


def p_entrance(U, V, iw, ih):
    """The entrance front (v 0 = top): the roof-box slot over the dark passage mouth, flanked by quartz."""
    col = p_quartz(U, V, iw, ih)
    col = lay(col, '#8e8b84', box_mask(U, V, 0.34, 0.66, 0.08, 0.40))
    col = lay(col, '#1c1a17', box_mask(U, V, 0.42, 0.58, 0.14, 0.26))        # the roof-box
    col = lay(col, '#8e8b84', box_mask(U, V, 0.36, 0.64, 0.40, 1.0))
    return lay(col, '#14120f', box_mask(U, V, 0.42, 0.58, 0.46, 1.0))        # the passage mouth


def p_estone(U, V, iw, ih):
    """The entrance stone: grey with the triple spiral and lozenges incised (dark lines)."""
    col = fill(U, '#97938a') * (0.88 + 0.2 * noise_img(U, V, iw, ih, 0.4, 8))[..., None]
    for ux in (0.25, 0.5, 0.75):
        r = np.hypot((U - ux) * 3.0, V - 0.5)
        th = np.arctan2(V - 0.5, (U - ux) * 3.0)
        spiral = np.abs(np.modf((r * 9 - th / (2 * np.pi)) + 10)[0] - 0.5) < 0.12
        col = lay(col, '#55524c', (spiral & (r < 0.4)) * 0.85)
    return col


A.paint('quartz', p_quartz)
A.paint('grass', p_grass)
A.paint('kerb', p_kerb)
A.paint('kerb_top', G.p_flat('#9a968e', 0.08, 9))
A.paint('earth', lambda U, V, iw, ih: G.mix_rgb(G.C('#5f8f3c'), G.C('#6b5a40'), np.clip(V * 1.4, 0, 1)) * (0.85 + 0.25 * noise_img(U, V, iw, ih, 0.3, 10))[..., None])
A.paint('entrance', p_entrance)
A.paint('estone', p_estone)
A.paint('estone_top', G.p_flat('#a19d94', 0.06, 11))
A.paint('stand', lambda U, V, iw, ih: fill(U, '#9b978e') * (0.82 + 0.3 * noise_img(U, V, iw, ih, 0.3, 13))[..., None])
for k in (2, 3, 4):
    A.paint('spare%d' % k, G.p_flat('#808080', 0.0, 20 + k))

B = G.Builder()
P = 'solid'
MX, MY = 0.0, 2.0
R = 18.0                                   # v2: a little smaller, so that the ring of standing stones fits the lot
ZR = 8.0                                   # v2: revetment height (exaggerated: the white front must read from every corner)
ZT = 13.0                                  # crown
FRONT = (-225.0, 105.0)                    # v2: the quartz wraps 330 degrees (the reconstruction's style), centred on the entrance at -60 deg
SEG = 24

# buried bank all round (grassy earth) - a hill shows more mound
S.ring_band(B, A, P, MX, MY, R + 6.0, R, G.BASE, 0.0, 'earth', seg=SEG)
# the revetment: quartz on the front arc, kerbstones on the rest
# the quartz facade is its own part with a little EMISSIVE light: on the sides away from the sun (two of the four corner
# views) plain lighting turns white quartz into dark grey (ambient 0.3) - the game pictures showed only the green mound
Q = 'quartz'
S.ring_arc(B, A, Q, MX, MY, R, R, 1.4, ZR, 'quartz', FRONT[0], FRONT[1], seg=22, u_rep=11.0)
# the engraved kerbstones at the foot of the facade, all round (grey band under the white)
S.ring_arc(B, A, P, MX, MY, R + 0.5, R + 0.4, 0.0, 1.6, 'kerb', 0.0, 360.0, seg=SEG, u_rep=8.0)
S.annulus(B, A, P, MX, MY, R, R + 0.4, 1.6, 'kerb_top', seg=SEG)
S.ring_arc(B, A, P, MX, MY, R, R - 0.2, 1.4, ZR, 'grass', FRONT[1], FRONT[0] + 360.0, seg=4)
# the grassy dome on top of the revetment
S.cap_dome(B, A, P, MX, MY, R - 0.2, ZR, ZT, 0.8, 'grass', seg=SEG, rings=5)
S.disc_poly(B, A, P, MX, MY, 0.9, ZT - 0.01, 'grass', seg=8)

# the entrance on the front arc's middle: a stone frame proud of the quartz, and the entrance stone before it
ae = math.radians((FRONT[0] + FRONT[1]) / 2.0)
dx, dy = math.cos(ae), math.sin(ae)
B.set_frame(MX + (R + 0.3) * dx, MY + (R + 0.3) * dy, math.degrees(ae) - 90.0 + 180.0)
G.box(B, A, Q, 0, 0, 6.4, 1.2, G.ZB, ZR + 1.6, 'entrance', 'kerb_top', under='kerb', base=G.BASE, faces='sewnt')
B.set_frame(MX + (R + 2.6) * dx, MY + (R + 2.6) * dy, math.degrees(ae) - 90.0 + 180.0)
G.box(B, A, P, 0, 0, 5.0, 1.2, G.ZB, 2.2, 'estone', 'estone_top', under='kerb', base=G.BASE, faces='sewnt')
B.set_frame()

# the great circle of standing stones round the mound (12 of the ring's stones survive), a gap before the entrance
rng = np.random.default_rng(5)
for k in range(13):
    a = math.degrees(ae) + 25.0 + k * (310.0 / 12) + rng.uniform(-4, 4)
    rr = R + 6.0 + rng.uniform(-0.6, 0.6)
    x, y = MX + rr * math.cos(math.radians(a)), MY + rr * math.sin(math.radians(a))
    B.set_frame(x, y, a + 90.0 + rng.uniform(-10, 10))
    S.frustum(B, A, P, 0.0, 0.0, (2.6, 1.3), (2.0, 1.0), 0.0, 6.0 + rng.uniform(0.0, 2.5), 'stand', 'estone_top', under='stand', base=-8.0)
    B.set_frame()


def ground(X, Y):
    """A trodden gravel apron before the entrance."""
    P3 = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
    nz = tk.fbm(P3, 1 / 2.0, 3, 21).reshape(X.shape)
    rgb = G.C('#b9b2a2') * (0.85 + 0.25 * nz)[..., None]
    ex, ey = MX + (R + 3.0) * dx, MY + (R + 3.0) * dy
    a = 0.6 * tk.smoothstep(5.0, 2.0, np.hypot(X - ex, Y - ey))
    return rgb, a


def outline(X, Y):
    P3 = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
    wob = (tk.fbm(P3, 1 / 5.0, 2, 23).reshape(X.shape) - 0.5) * 3.0
    return tk.smoothstep(R + 8.5, R + 6.0, np.hypot(X - MX, Y - MY) + wob)


S.decal(B, A, 'decal', 27.0, solids=(P, Q), ground=ground, mask=outline, shade=0.5, ao_k=0.35, z=2.5, n=8)

SPEC = [(P, 'opaque', {}), (Q, 'opaque', {'emissive': (0.35, 0.35, 0.35), 'diffuse': (0.75, 0.75, 0.75)}), ('decal', 'blend', {})]
META = {
    'type': 'BUILDING_HZ_NEWGRANGE',
    'art_define': 'ART_DEF_BUILDING_HZ_NEWGRANGE',
    'LSystem': LSYS,
    'nif': 'Art/Terrain/Horizons/%s/%s.nif' % (NAME, NAME),
    'fInterfaceScale': 1.0,
    'facing': ('round mound: the white quartz front with the entrance faces south-east (-60 deg from +x, i.e. +x / -y); '
               'kerbstones round the back. In a city the front shows on two of the four corner views.'),
}
NOTES = ('Newgrange v2: 13 standing stones round it; grassy mound %.0f across, %.1f high (height x 2), white quartz revetment (330 degrees, 8 high) over '
         'grey kerbstones, entrance with roof-box and the spiral entrance stone, kerbstones round the back; buried grassy '
         'bank; gravel apron sheet.' % (2 * R, ZT))

if __name__ == '__main__':
    S.main(NAME, B, A, SPEC, META, NOTES, neighbours=('stonehenge', 'taj_mahal', 'kremlin'))
