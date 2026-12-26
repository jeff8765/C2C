# -*- coding: ascii -*-
"""Round 12 "Worldwright", Act II wave 1 (batch VK) - Tower of the Winds (BUILDING_HZ_TOWER_OF_THE_WINDS),
LSYSTEM_2x2.

The horologion of Andronikos in the Roman Agora of Athens (Wikipedia "Tower of the Winds": "an octagonal Pentelic
marble tower ... named after the eight large reliefs of wind gods ... around its top"; "Raised on three steps, the
Tower of the Winds is 12 metres tall and has a diameter of about 8 metres"; the roof of "24 trapezoidal stone slabs,
kept in place by a circular keystone"; sundials on the faces below the reliefs; Vitruvius describes the bronze triton
weathervane on its top). Also from the monument as it stands: two small porticoes with two columns and a pediment on
the north-east and north-west faces, and the round cistern turret against the south face. At 2.6 units per metre: the
octagon 20.8 across the corners, 31 high to the eaves with a low roof and the vane, on three marble steps; each of
the eight faces carries its wind-god relief band and sundial lines. Everything runs on down in the same marble.

    python scenes\\hz_wm_tower_of_the_winds.py [quick|full]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r12_skyline_common as S  # noqa: E402
from _r12_skyline_common import G, E, tk  # noqa: E402
from _r8_gfx_improvements_common import C, lay, fill, noise_img, box_mask  # noqa: E402

NAME = 'hz_wm_tower_of_the_winds'
LSYS = 'LSYSTEM_2x2'
MARBLE = '#e6dfcf'
K = 2.6

A = G.Atlas(256)
A.add('decal', 0, 0, 128, 128, pad=4)
A.add('face', 128, 0, 64, 128, pad=2)
A.grid(['step', 'step_top', 'roof', 'column', 'pediment', 'turret', 'gold', 'porch_roof'], 192, 0, 2, 32)
A.grid(['door', 'marble', 'spare1', 'spare2'], 0, 128, 4, 32)


def stone(base, seed, amp=0.06):
    def f(U, V, iw, ih):
        return fill(U, base) * (1 - amp + 2 * amp * noise_img(U, V, iw, ih, 0.3, seed))[..., None]
    return f


def p_face(U, V, iw, ih):
    """One face of the octagon (v 0 = eaves): the cornice, the frieze with a flying wind god (a pale winged figure in
    low relief), the sundial lines below it, coursed marble blocks."""
    col = stone(MARBLE, 1)(U, V, iw, ih)
    col *= (1 - 0.06 * (np.modf(V * 22)[0] > 0.9))[..., None]
    col = lay(col, '#c8c0ae', V < 0.03)
    col = lay(col, '#cfc7b5', (V > 0.03) & (V < 0.16))                        # the frieze band
    fig = (np.hypot((U - 0.5) / 0.30, (V - 0.095) / 0.035) < 1) | (np.hypot((U - 0.40) / 0.12, (V - 0.08) / 0.05) < 1)
    col = lay(col, '#f4efe4', fig * 0.9)
    col = lay(col, '#a99f8b', (np.abs(V - 0.165) < 0.008) * 1.0)
    # sundial: lines fanning down from a point under the frieze
    ang = np.arctan2(V - 0.19, U - 0.5)
    r = np.hypot(U - 0.5, V - 0.19)
    lines = (np.abs(np.modf(ang / (np.pi / 10) + 10)[0] - 0.5) > 0.44) & (r < 0.18) & (V > 0.19)
    return lay(col, '#8f8676', lines * 0.7)


def p_door(U, V, iw, ih):
    col = stone(MARBLE, 2)(U, V, iw, ih)
    col = lay(col, '#d0c8b6', box_mask(U, V, 0.28, 0.72, 0.38, 1.0))
    return lay(col, '#2b2620', box_mask(U, V, 0.34, 0.66, 0.44, 1.0))


def p_roof(U, V, iw, ih):
    """Roof slabs (v 0 = apex) carved to look like tiles: radial ribs."""
    col = stone('#bdb5a3', 3, 0.1)(U, V, iw, ih)
    col = lay(col, '#aaa190', (np.modf(U * 3)[0] < 0.12) * 0.5)
    return lay(col, '#b2aa98', (np.modf(V * 6)[0] < 0.1) * 0.3)


def p_column(U, V, iw, ih):
    col = stone('#ece6d8', 4)(U, V, iw, ih)
    col = lay(col, '#f5f1e8', V < 0.12)
    return lay(col, C('#ece6d8') * 0.85, (np.modf(U * 12)[0] < 0.25) * 0.5)


A.paint('face', p_face)
A.paint('step', G.p_stone('#d8d0be', '#b2a994', rows=1, cols=4, seed=5))
A.paint('step_top', stone('#e0d9c8', 6))
A.paint('roof', p_roof)
A.paint('column', p_column)
A.paint('pediment', stone('#ebe4d5', 7))
A.paint('turret', G.p_stone('#ddd5c3', '#bdb49f', rows=10, cols=4, seed=8))
A.paint('gold', G.p_flat('#c9a23a', 0.1, 9))
A.paint('porch_roof', stone('#c5bdac', 10))
A.paint('door', p_door)
A.paint('marble', stone(MARBLE, 11))
for k in (1, 2):
    A.paint('spare%d' % k, G.p_flat('#808080', 0.0, 20 + k))

B = G.Builder()
P = 'solid'
TX, TY = 0.0, 1.5
RC = 4.0 * K                         # corner radius (8 m across)
H = 12.0 * K * 0.9                   # eaves (the roof and vane make up the rest of the 12 m)
ROT = 22.5                           # faces toward the eight winds: a face due north, east, south, west


def octagon_faces(r, z0, z1, cell, doors=()):
    for i in range(8):
        a = math.radians(ROT + 45.0 * i)
        b = math.radians(ROT + 45.0 * (i + 1))
        pts = np.array([[TX + r * math.cos(a), TY + r * math.sin(a), z0], [TX + r * math.cos(b), TY + r * math.sin(b), z0],
                        [TX + r * math.cos(b), TY + r * math.sin(b), z1], [TX + r * math.cos(a), TY + r * math.sin(a), z1]])
        m = (a + b) / 2
        c = 'door' if i in doors else cell
        B.poly(P, pts, G.quad_uv(A.uv(c)), out=(math.cos(m), math.sin(m), 0), local=False)


def octagon_cap(r, z, cell, up=True):
    a = np.radians(ROT + 45.0 * np.arange(8))
    pts = np.stack([TX + r * np.cos(a), TY + r * np.sin(a), np.full(8, z)], 1)
    B.poly(P, pts, G.rect_uv(A.uv(cell), 0.5 + 0.5 * np.cos(a), 0.5 - 0.5 * np.sin(a)), out=(0, 0, 1 if up else -1), local=False)


# three steps (the lowest runs on down in the same marble)
z = 0.0
for k, (r, h) in enumerate(((RC + 3.0, 0.9), (RC + 2.0, 0.9), (RC + 1.0, 0.9))):
    octagon_faces(r, (G.BASE if k == 0 else z), z + h, 'step')
    octagon_cap(r, z + h, 'step_top')
    z += h
Z0 = z
# the octagon: the faces with their friezes and sundials; doors in the NE and NW faces (behind the porticoes)
octagon_faces(RC, Z0, H, 'face', doors=(1, 3))
# cornice and the low roof of slabs, the keystone and the bronze triton vane
octagon_faces(RC + 0.5, H, H + 0.8, 'step')
octagon_cap(RC + 0.5, H + 0.8, 'step_top')
rt = H + 0.8 + 4.5
for i in range(8):
    a = math.radians(ROT + 45.0 * i)
    b = math.radians(ROT + 45.0 * (i + 1))
    tri = np.array([[TX + (RC + 0.3) * math.cos(a), TY + (RC + 0.3) * math.sin(a), H + 0.8],
                    [TX + (RC + 0.3) * math.cos(b), TY + (RC + 0.3) * math.sin(b), H + 0.8], [TX, TY, rt]])
    m = (a + b) / 2
    B.poly(P, tri, G.rect_uv(A.uv('roof'), [0, 1, 0.5], [1, 1, 0]), out=(math.cos(m), math.sin(m), 1.2), local=False)
S.prism(B, A, P, TX, TY, 0.18, rt - 0.2, rt + 3.0, 'gold', seg=4)
E.fbox(B, A, P, TX, TY, rt + 3.4, 30, 2.6, 0.5, 0.9, 'gold')                   # the triton, pointing the wind

# the two porticoes (NE, NW): two columns, a small pediment roof against the face
for i in (1, 3):
    m = math.radians(ROT + 45.0 * i + 22.5)
    nx, ny = math.cos(m), math.sin(m)
    tx, ty = -ny, nx
    d0 = RC * math.cos(math.radians(22.5))          # distance of the face from the centre
    for s in (-1, 1):
        cx = TX + nx * (d0 + 4.2) + tx * s * 3.2
        cy = TY + ny * (d0 + 4.2) + ty * s * 3.2
        S.prism(B, A, P, cx, cy, 0.5, Z0 - 0.9, Z0 + 9.5, 'column', seg=6)
    B.set_frame(TX + nx * (d0 + 2.4), TY + ny * (d0 + 2.4), math.degrees(m) - 90.0)
    G.box(B, A, P, 0, 0, 8.4, 5.2, Z0 + 9.5, Z0 + 10.6, 'pediment', 'porch_roof', faces='nsewt')
    # a gable over the porch, its pediment facing outward
    pts = np.array([[-4.4, 2.6, Z0 + 10.6], [4.4, 2.6, Z0 + 10.6], [0.0, 2.6, Z0 + 12.4]])
    B.poly(P, B.world(pts), G.rect_uv(A.uv('pediment'), [0, 1, 0.5], [1, 1, 0]), out=(nx, ny, 0), local=False)
    for sx in (-1, 1):
        pts = np.array([[sx * 4.6, 2.8, Z0 + 10.5], [sx * 4.6, -2.6, Z0 + 10.5], [0.0, -2.6, Z0 + 12.5], [0.0, 2.8, Z0 + 12.5]])
        w = B.world(pts)
        B.poly(P, w, G.quad_uv(A.uv('porch_roof')), out=(0, 0, 1), local=False)
    B.set_frame()

# the round cistern turret against the south face (two thirds of the height)
S.ring_band(B, A, P, TX, TY - RC * 0.92 - 2.2, 4.6, 4.6, G.BASE, H * 0.62, 'turret', seg=12)
S.annulus(B, A, P, TX, TY - RC * 0.92 - 2.2, 0.0, 4.6, H * 0.62, 'step_top', seg=12)


def outline(X, Y):
    P3 = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
    wob = (tk.fbm(P3, 1 / 4.0, 2, 41).reshape(X.shape) - 0.5) * 3.0
    return tk.smoothstep(RC + 8.5, RC + 4.0, np.hypot(X - TX, Y - TY) + wob)


S.decal(B, A, 'decal', 18.0, solids=(P,), ground=None, mask=outline, shade=0.5, ao_k=0.35, z=2.5, n=6)

SPEC = [(P, 'opaque', {}), ('decal', 'blend', {})]
META = {
    'type': 'BUILDING_HZ_TOWER_OF_THE_WINDS',
    'art_define': 'ART_DEF_BUILDING_HZ_TOWER_OF_THE_WINDS',
    'LSystem': LSYS,
    'nif': 'Art/Terrain/Horizons/%s/%s.nif' % (NAME, NAME),
    'fInterfaceScale': 1.2,
    'facing': ('octagonal: reads from every side; the two porticoes face north-east and north-west (+y side), the round '
               'turret the south (-y).'),
}
NOTES = ('Tower of the Winds: marble octagon %.1f across the corners on three steps, eaves %.1f, low slab roof to %.1f and '
         'the gilt vane to %.1f; wind-god frieze and sundials on all eight faces; two porticoes (NE, NW), the round '
         'turret (S).' % (2 * RC, H, rt, rt + 3.9))

if __name__ == '__main__':
    S.main(NAME, B, A, SPEC, META, NOTES, neighbours=('eiffel_tower', 'kremlin', 'angkor_wat'))
