# -*- coding: ascii -*-
"""Round 12 "Worldwright", Act II wave 1 (batch VL, r12-model-b) - Tower of London (BUILDING_HZ_TOWER_OF_LONDON),
lot LSYSTEM_2x2 (36 x 36 world units).

The castle's keep, the White Tower, alone (decision 20: no enclosure - the curtain walls would cover the lot). Sources
(en.wikipedia.org "White Tower (Tower of London)", staging\\VL\\_work\\refs\\wp_White_Tower__Tower_of_London_.txt):
built by William the Conqueror in the early 1080s; "Henry III ordered the tower whitewashed in 1240"; "At the
western corners are square towers, while to the north-east a round tower houses a spiral staircase. At the
south-east corner is a larger semi-circular projection which accommodates the apse of the chapel"; "the keep
measures 36 by 32 metres at the base ... 27 m high at the southern battlements"; Kentish ragstone with Caen and
later Portland stone dressings; windows enlarged in the 18th century. The lead cupolas on the four turrets are the
familiar silhouette (commonly given; not in the fetched page). At 0.7 units per metre:
* the keep 25.2 x 22.4, 18.9 high to the battlements, pale whitewashed stone with pilaster buttresses and two rows
  of round-headed windows per bay, a crenellated parapet (carried in the texture) round a lead roof;
* the chapel apse as a half-round projection on the east face at its south end;
* turrets: square at the north-west, south-west and south-east corners, round at the north-east, rising above the
  battlements to 23-25 with dark lead ogee cupolas and vanes (crowns at about 28);
* a small gravel / turf sheet round the foot. NO ground plate; walls run on down in their own stone.

    python scenes\\hz_wm_tower_of_london.py [quick|full]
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

NAME = 'hz_wm_tower_of_london'
LSYS = 'LSYSTEM_2x2'
WHITE = '#e4dfd2'
LEAD = '#4b5056'
DARK = '#26282b'
M = 0.7

A = G.Atlas(256)
A.add('decal', 0, 0, 128, 128, pad=4)
A.add('face', 128, 0, 128, 64, pad=2)
A.grid(['parapet', 'parapet_in', 'roof', 'pilaster', 'turret', 'turret_top', 'cupola', 'apse',
        'plinth', 'round', 'vane', 'spare'], 128, 64, 4, 32)


def stone(U, V, iw, ih, base=WHITE, seed=0, amp=0.06):
    col = fill(U, base) * (1 - amp + 2 * amp * noise_img(U, V, iw, ih, 0.3, seed))[..., None]
    return col * (1 - 0.04 * (np.modf(V * 22)[0] > 0.85))[..., None]


def arch_window(U, V, u0, u1, v0, v1):
    """A round-headed window mask inside the box (u0..u1, v0..v1), v 0 = top."""
    uc, r = (u0 + u1) / 2, (u1 - u0) / 2
    rect = (U > u0) & (U < u1) & (V > v0 + r * 0.9) & (V < v1)
    head = np.hypot((U - uc) / r, (V - (v0 + r * 0.9)) / (r * 0.9)) < 1
    return (rect | (head & (V <= v0 + r * 0.9))) * 1.0


def p_face(U, V, iw, ih):
    """A keep face (v 0 = the battlements, 1 = the foot): four bays, two rows of round-headed windows each, a darker
    ragstone plinth course, weathering streaks."""
    col = stone(U, V, iw, ih, seed=1)
    col = col * (0.95 + 0.07 * noise_img(U * 0.3, V * 3, iw, ih, 0.2, 2))[..., None]
    for b in range(4):
        u0 = b / 4.0
        for (v0, v1, w) in ((0.20, 0.42, 0.055), (0.52, 0.72, 0.045)):
            for du in (0.33, 0.67):
                uc = u0 + du / 4.0
                col = lay(col, C(WHITE) * 0.72, arch_window(U, V, uc - w * 0.65, uc + w * 0.65, v0 - 0.02, v1 + 0.02))
                col = lay(col, DARK, arch_window(U, V, uc - w * 0.45, uc + w * 0.45, v0, v1))
    col = lay(col, '#b9b2a2', (V > 0.88) * 1.0)
    return lay(col, '#8f897c', (V > 0.97) * 1.0)


def p_parapet(U, V, iw, ih):
    """The parapet band (v 0 = top): merlons and dark embrasures."""
    col = stone(U, V, iw, ih, base='#ece8dd', seed=3)
    emb = (np.modf(U * 24)[0] < 0.42) & (V < 0.48)
    col = lay(col, '#3a3c3e', emb * 1.0)
    return lay(col, '#a8a294', (V > 0.86) * 1.0)


def p_turret(U, V, iw, ih):
    col = stone(U, V, iw, ih, seed=4)
    col = lay(col, DARK, arch_window(U, V, 0.40, 0.60, 0.18, 0.36))
    col = lay(col, DARK, arch_window(U, V, 0.43, 0.57, 0.55, 0.68))
    return lay(col, '#3a3c3e', ((np.modf(U * 4)[0] < 0.45) & (V < 0.07)) * 1.0)


def p_round(U, V, iw, ih):
    col = stone(U, V, iw, ih, seed=5)
    for uc in (0.15, 0.40, 0.65, 0.90):
        col = lay(col, DARK, arch_window(U, V, uc - 0.035, uc + 0.035, 0.25, 0.38))
    return lay(col, '#3a3c3e', ((np.modf(U * 10)[0] < 0.45) & (V < 0.06)) * 1.0)


def p_cupola(U, V, iw, ih):
    col = fill(U, LEAD) * (0.9 + 0.2 * noise_img(U, V, iw, ih, 0.25, 6))[..., None]
    col = lay(col, '#6b7177', (np.modf(U * 12)[0] < 0.1) * 0.8)
    return lay(col, '#2f3236', (V > 0.85) * 0.6)


def p_apse(U, V, iw, ih):
    col = stone(U, V, iw, ih, seed=7)
    for uc in (0.25, 0.5, 0.75):
        col = lay(col, DARK, arch_window(U, V, uc - 0.045, uc + 0.045, 0.24, 0.42))
        col = lay(col, DARK, arch_window(U, V, uc - 0.035, uc + 0.035, 0.55, 0.70))
    col = lay(col, '#3a3c3e', ((np.modf(U * 10)[0] < 0.42) & (V < 0.05)) * 1.0)
    return lay(col, '#b9b2a2', (V > 0.88) * 1.0)


A.paint('face', p_face)
A.paint('parapet', p_parapet)
A.paint('parapet_in', lambda U, V, iw, ih: stone(U, V, iw, ih, base='#c9c4b8', seed=8))
A.paint('roof', lambda U, V, iw, ih: lay(fill(U, '#878c90') * (0.92 + 0.12 * noise_img(U, V, iw, ih, 0.3, 9))[..., None],
                                          '#6f7478', (np.modf(U * 10)[0] < 0.08) * 1.0))
A.paint('pilaster', lambda U, V, iw, ih: lay(stone(U, V, iw, ih, base='#f0ece2', seed=10), '#b9b2a2', (V > 0.88) * 1.0))
A.paint('turret', p_turret)
A.paint('turret_top', lambda U, V, iw, ih: stone(U, V, iw, ih, base='#cfcabe', seed=11))
A.paint('cupola', p_cupola)
A.paint('apse', p_apse)
A.paint('plinth', G.p_stone('#b3ac9d', '#7c766a', rows=3, cols=5, seed=12))
A.paint('round', p_round)
A.paint('vane', G.p_flat('#2b2b2b', 0.05, 13))
A.paint('spare', G.p_flat('#808080', 0.0, 14))

B = G.Builder()
P = 'solid'

HX, HY = 36.0 * M / 2, 32.0 * M / 2           # 12.6, 11.2
ZB = 27.0 * M                                  # 18.9 battlements
ZR = ZB - 2.2                                  # the roof behind the parapet

# ---- keep: walls (face swatch), buried part in the plinth masonry, parapet band, inner parapet, roof
S.frustum(B, A, P, 0.0, 0.0, (2 * HX + 0.4, 2 * HY + 0.4), (2 * HX, 2 * HY), G.BASE, 0.0, 'plinth', None, faces='nsew')
S.frustum(B, A, P, 0.0, 0.0, (2 * HX, 2 * HY), (2 * HX, 2 * HY), 0.0, ZB - 1.3, 'face', None, faces='nsew')
S.frustum(B, A, P, 0.0, 0.0, (2 * HX, 2 * HY), (2 * HX, 2 * HY), ZB - 1.3, ZB, 'parapet', None, faces='nsew')
for f, (p0, p1, out) in {'s': ((-1, -1), (1, -1), (0, 1, 0)), 'e': ((1, -1), (1, 1), (-1, 0, 0)),
                         'n': ((1, 1), (-1, 1), (0, -1, 0)), 'w': ((-1, 1), (-1, -1), (1, 0, 0))}.items():
    q0 = np.array([p0[0] * (HX - 0.6), p0[1] * (HY - 0.6)])
    q1 = np.array([p1[0] * (HX - 0.6), p1[1] * (HY - 0.6)])
    G.wall(B, A, P, q0, q1, ZR, ZB, 'parapet_in', out, base=ZR)
# parapet walk (top of the parapet, a thin ring as four strips)
for (x0, y0, x1, y1) in ((-HX, -HY, HX, -HY + 0.6), (-HX, HY - 0.6, HX, HY), (-HX, -HY, -HX + 0.6, HY), (HX - 0.6, -HY, HX, HY)):
    B.poly(P, np.array([[x0, y0, ZB], [x1, y0, ZB], [x1, y1, ZB], [x0, y1, ZB]]), G.quad_uv(A.uv('turret_top')), out=(0, 0, 1), local=False)
# the lead roof: two low pitches meeting on an east-west ridge
for sy in (-1, 1):
    B.poly(P, np.array([[-HX + 0.6, sy * (HY - 0.6), ZR], [HX - 0.6, sy * (HY - 0.6), ZR], [HX - 0.6, 0.0, ZR + 1.0], [-HX + 0.6, 0.0, ZR + 1.0]]),
           G.quad_uv(A.uv('roof')), out=(0, sy, 1), local=False)
for sx in (-1, 1):
    B.poly(P, np.array([[sx * (HX - 0.6), -(HY - 0.6), ZR], [sx * (HX - 0.6), HY - 0.6, ZR], [sx * (HX - 0.6), 0.0, ZR + 1.0]]),
           G.rect_uv(A.uv('roof'), [0, 1, 0.5], [1, 1, 0]), out=(-sx, 0, 0), local=False)

# ---- pilaster buttresses: 3 between bays on each face + corner clasps are the turrets
for k in (-1, 0, 1):
    for sy in (-1, 1):
        S.frustum(B, A, P, k * HX / 2, sy * (HY + 0.35), (1.6, 0.7), (1.5, 0.7), 0.0, ZB - 1.3, 'pilaster', 'turret_top', faces='nsewt')
    for sx in (-1, 1):
        if sx == 1 and k == -1:
            continue                                   # the apse stands there
        S.frustum(B, A, P, sx * (HX + 0.35), k * HY / 2, (0.7, 1.6), (0.7, 1.5), 0.0, ZB - 1.3, 'pilaster', 'turret_top', faces='nsewt')

# ---- the chapel apse: a half-round on the east face at its south end
AY, AR = -HY + 5.0, 4.6
seg = 8
ang = np.linspace(-math.pi / 2, math.pi / 2, seg + 1)
u0, v0, u1, v1 = A.uv('apse')
for i in range(seg):
    a, b = ang[i], ang[i + 1]
    for (z0, z1, cell) in ((G.BASE, 0.0, 'plinth'), (0.0, ZB - 1.3, 'apse'), (ZB - 1.3, ZB, 'parapet')):
        pts = np.array([[HX + AR * math.cos(a), AY + AR * math.sin(a), z0], [HX + AR * math.cos(b), AY + AR * math.sin(b), z0],
                        [HX + AR * math.cos(b), AY + AR * math.sin(b), z1], [HX + AR * math.cos(a), AY + AR * math.sin(a), z1]])
        cu0, cv0, cu1, cv1 = A.uv(cell)
        ua, ub = cu0 + (cu1 - cu0) * i / seg, cu0 + (cu1 - cu0) * (i + 1) / seg
        m = (a + b) / 2
        B.poly(P, pts, np.array([[ua, cv1], [ub, cv1], [ub, cv0], [ua, cv0]]), out=(math.cos(m), math.sin(m), 0), local=False)
top = np.array([[HX + AR * math.cos(a), AY + AR * math.sin(a), ZR + 0.4] for a in ang])
B.poly(P, top, G.rect_uv(A.uv('roof'), 0.5 + 0.5 * np.cos(ang), 0.5 - 0.5 * np.sin(ang)), out=(0, 0, 1), local=False)


# ---- turrets with lead ogee cupolas
def cupola(x, y, r, z):
    SB.tapered(B, A, P, x, y, r * 0.95, r * 1.15, z, z + r * 0.55, 'cupola', seg=10)
    SB.tapered(B, A, P, x, y, r * 1.15, r * 0.75, z + r * 0.55, z + r * 1.25, 'cupola', seg=10)
    SB.tapered(B, A, P, x, y, r * 0.75, r * 0.12, z + r * 1.25, z + r * 2.2, 'cupola', seg=10)
    SB.rail(B, A, P, (x, y, z + r * 2.1), (x, y, z + r * 2.1 + 1.8), 0.1, 'vane')
    B.poly(P, np.array([[x, y - 0.05, z + r * 2.1 + 1.2], [x + 0.9, y - 0.05, z + r * 2.1 + 1.2], [x + 0.9, y - 0.05, z + r * 2.1 + 1.6],
                        [x, y - 0.05, z + r * 2.1 + 1.6]]), G.quad_uv(A.uv('vane')), out=(0, -1, 0), local=False)


TW, ZT = 4.6, 23.0
for (sx, sy) in ((-1, 1), (-1, -1), (1, -1)):
    x, y = sx * (HX - TW / 2 + 0.6), sy * (HY - TW / 2 + 0.6)
    S.frustum(B, A, P, x, y, (TW, TW), (TW, TW), 0.0, ZT, 'turret', 'turret_top', under='plinth', base=G.BASE)
    cupola(x, y, 2.0, ZT)
RX, RY, RR = HX - 1.0, HY - 1.0, 2.7
SB.tapered(B, A, P, RX, RY, RR, RR, G.BASE, 0.0, 'plinth', seg=12)
SB.tapered(B, A, P, RX, RY, RR, RR, 0.0, ZT + 1.5, 'round', seg=12, cap='turret_top')
cupola(RX, RY, 2.2, ZT + 1.5)


# ------------------------------------------------------------------------------------------------ ground sheet
def ground(X, Y):
    P3 = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
    nz = tk.fbm(P3, 1 / 2.0, 3, 111).reshape(X.shape)
    big = tk.fbm(P3, 1 / 6.0, 2, 112).reshape(X.shape)
    rgb = G.mix_rgb(C('#8f887a'), C('#a69f90'), np.clip(big * 1.4 - 0.2, 0, 1)) * (0.88 + 0.2 * nz)[..., None]
    d = S.rect_outside(X - 1.5, Y, HX + 1.5, HY) + 2.5 * (big - 0.5)
    a = 0.6 * tk.smoothstep(3.5, -0.5, d)
    return rgb, a


S.decal(B, A, 'decal', 18.0, solids=(P,), ground=ground, mask=None, shade=0.45, ao_k=0.4, z=2.5, n=8)

SPEC = [(P, 'opaque', {}), ('decal', 'blend', {})]
META = {
    'type': 'BUILDING_HZ_TOWER_OF_LONDON',
    'art_define': 'ART_DEF_BUILDING_HZ_TOWER_OF_LONDON',
    'LSystem': LSYS,
    'nif': 'Art/Terrain/Horizons/%s/%s.nif' % (NAME, NAME),
    'fInterfaceScale': 1.1,
    'facing': ('the keep reads from every side; the chapel apse projects east (+x) at the south end, the round stair '
               'turret stands at the north-east corner.'),
}
NOTES = ('Tower of London (White Tower): keep 25.2 x 22.4 x 18.9, pilasters, crenellated parapet, lead roof, east apse '
         'r 4.6; square turrets NW / SW / SE and round NE turret with lead ogee cupolas and vanes to about 28; gravel '
         'sheet at z 2.5.')

if __name__ == '__main__':
    S.main(NAME, B, A, SPEC, META, NOTES, neighbours=('eiffel_tower', 'kremlin', 'angkor_wat'))
