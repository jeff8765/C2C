# -*- coding: ascii -*-
"""Round 12 "Worldwright", Act II wave 1 (batch VL, r12-model-b) - Catalhoyuk (BUILDING_HZ_CATALHOYUK), lot
LSYSTEM_3x3 (54 x 54 world units).

The Neolithic town as a honeycomb of flat-roofed mud-brick houses with no streets, entered through hatches in the
roofs by timber ladders (en.wikipedia.org "Catalhoyuk", staging\\VL\\_work\\refs\\wp_atalhyk.txt: "mudbrick houses
that were crammed together in an aggregate structure. No footpaths or streets ... accessed by holes in the
ceiling ... reached by ladders"; houses rebuilt on the rubble of their predecessors, so the town rose into a mound).
At about 1.2 units per metre: houses about 5 m square (6.4-unit cells), one storey 3 m (3.6 units); the centre
of the cluster stands two and three levels up (the mound), the rim one level, so the outline steps down to the
city's ground on every side. A few ladders stand out of the hatches; one shrine house shows the red panel with the
white bull's horns (bucranium) of the pack's splash; two small domed roof ovens. Buff mud plaster, paler roofs,
dark hatches. A soft trodden-earth sheet with the contact shadow (z 2.5) round the foot. NO ground plate, no
platform: every house is its own block, run on down to z = -20.

    python scenes\\hz_wm_catalhoyuk.py [quick|full]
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

NAME = 'hz_wm_catalhoyuk'
LSYS = 'LSYSTEM_3x3'
MUD = '#b5895a'
ROOF = '#e3caa0'
DARK = '#2e241b'

A = G.Atlas(256)
A.add('decal', 0, 0, 128, 128, pad=4)
A.grid(['wall0', 'wall1', 'wall2', 'wall3', 'roof0', 'roof1', 'roof2', 'roofh',
        'shrine', 'door', 'wood', 'oven', 'under', 'roof3', 'wall4', 'spare'], 128, 0, 4, 32)


def plaster(U, V, iw, ih, base, seed, amp=0.10):
    return fill(U, base) * (1 - amp + 2 * amp * noise_img(U, V, iw, ih, 0.3, seed))[..., None]


def p_wall(base, seed, vent=False):
    """A house wall (v 0 = top): mud plaster, a pale parapet lip and a dark shadow line under it (the roof edge),
    a darker damp foot; optional small dark vent."""
    def f(U, V, iw, ih):
        col = plaster(U, V, iw, ih, base, seed)
        col *= (1 - 0.05 * (np.modf(V * 9 + 0.3 * noise_img(U, V, iw, ih, 0.4, seed + 1))[0] > 0.85))[..., None]
        col = lay(col, C(base) * 1.18, V < 0.07)
        col = lay(col, C(base) * 0.62, (V >= 0.07) & (V < 0.12))
        if vent:
            col = lay(col, DARK, box_mask(U, V, 0.62, 0.74, 0.22, 0.34))
        return lay(col, C(base) * 0.78, V > 0.9)
    return f


def p_roof(base, seed, hatch=True):
    """A flat roof seen from above: trodden mud with a darker rim and the square smoke / entry hatch."""
    def f(U, V, iw, ih):
        col = plaster(U, V, iw, ih, base, seed, amp=0.08)
        rim = (U < 0.06) | (U > 0.94) | (V < 0.06) | (V > 0.94)
        col = lay(col, C(base) * 1.08, rim * 1.0)
        if hatch:
            col = lay(col, C(base) * 0.7, box_mask(U, V, 0.36, 0.66, 0.30, 0.60))
            col = lay(col, DARK, box_mask(U, V, 0.40, 0.62, 0.34, 0.56))
        return col
    return f


def p_shrine(U, V, iw, ih):
    """The shrine wall (pack splash): a red ochre panel with white bull's horns (bucranium)."""
    col = p_wall(MUD, 21)(U, V, iw, ih)
    col = lay(col, '#a8422e', box_mask(U, V, 0.18, 0.82, 0.22, 0.86))
    x, y = (U - 0.5) * 2, (V - 0.58) * 2
    horn = (np.abs(np.hypot(x, y + 0.15) - 0.42) < 0.09) & (y < 0.05)
    head = (np.abs(x) < 0.12) & (y > -0.05) & (y < 0.45)
    return lay(col, '#efe6d6', (horn | head) * 1.0)


def p_door(U, V, iw, ih):
    col = p_wall('#bf9563', 22)(U, V, iw, ih)
    return lay(col, DARK, box_mask(U, V, 0.40, 0.60, 0.45, 0.92))


def p_wood(U, V, iw, ih):
    return fill(U, '#5b3d22') * (0.85 + 0.3 * noise_img(U, V, iw, ih, 0.2, 23))[..., None]


def p_oven(U, V, iw, ih):
    col = plaster(U, V, iw, ih, '#b8875a', 24)
    return lay(col, '#3a2a1c', box_mask(U, V, 0.0, 0.25, 0.75, 1.0))


A.paint('wall0', p_wall(MUD, 1))
A.paint('wall1', p_wall('#a97b4b', 2, vent=True))
A.paint('wall2', p_wall('#b88d5a', 3))
A.paint('wall3', p_wall('#9c7246', 4))
A.paint('wall4', p_wall('#b08455', 5, vent=True))
A.paint('roof0', p_roof(ROOF, 6))
A.paint('roof1', p_roof('#d3b585', 7))
A.paint('roof2', p_roof('#e2c9a0', 8, hatch=False))
A.paint('roof3', p_roof('#cdb07f', 9, hatch=False))
A.paint('roofh', p_roof('#d8bb8b', 10))
A.paint('shrine', p_shrine)
A.paint('door', p_door)
A.paint('wood', p_wood)
A.paint('oven', p_oven)
A.paint('under', lambda U, V, iw, ih: plaster(U, V, iw, ih, '#b48a5b', 11))          # the buried foot: plain mud plaster (hill rule)
A.paint('spare', G.p_flat('#808080', 0.0, 12))

B = G.Builder()
P = 'solid'
LV = 3.4                      # one storey (3 m)
CELL = 6.4                    # one house (about 5 m)
N = 6

# levels of the 6 x 6 honeycomb (0 = no house: a courtyard / the cut corner); the mound rises to the middle
LEVELS = [
    [0, 1, 1, 2, 1, 0],
    [1, 2, 0, 3, 2, 1],
    [1, 3, 4, 3, 2, 0],
    [2, 3, 3, 4, 3, 1],
    [1, 0, 2, 3, 1, 1],
    [0, 1, 1, 2, 1, 0],
]
rng = np.random.default_rng(7)
WALLS = ['wall0', 'wall1', 'wall2', 'wall3', 'wall4']
ROOFS = ['roof0', 'roof1', 'roof2', 'roof3', 'roofh']
houses = {}
for j in range(N):            # j = row from the north (+y) to the south
    for i in range(N):
        lv = LEVELS[j][i]
        if not lv:
            continue
        cx = (i - (N - 1) / 2.0) * CELL + rng.uniform(-0.35, 0.35)
        cy = ((N - 1) / 2.0 - j) * CELL + rng.uniform(-0.35, 0.35)
        h = lv * LV + rng.uniform(-0.6, 0.7) - (0.9 if lv == 1 else 0.0)
        w = CELL - rng.uniform(0.0, 0.5)
        d = CELL - rng.uniform(0.0, 0.5)
        houses[(i, j)] = (cx, cy, w, d, h)
        wall = WALLS[int(rng.integers(len(WALLS)))]
        side = {'n': wall, 's': wall, 'e': WALLS[int(rng.integers(len(WALLS)))], 'w': wall}
        if (i, j) == (3, 4):
            side['s'] = 'shrine'
        elif (i, j) in ((1, 5), (4, 5), (5, 2)):
            side['s' if j == 5 else 'e'] = 'door'
        S.frustum(B, A, P, cx, cy, (w, d), (w - 0.25, d - 0.25), 0.0, h, side, ROOFS[int(rng.integers(len(ROOFS)))],
                  under='under', base=G.BASE)


def ladder(x, y, z, h, rot=0.0, lean=0.35, w=1.2, r=0.17):
    """Two rails standing out of a roof hatch (rungs are below one pixel at game zoom)."""
    a = math.radians(rot)
    ux, uy = math.cos(a), math.sin(a)
    for s in (-0.5, 0.5):
        p0 = np.array([x + ux * w * s, y + uy * w * s, z - 1.0])
        p1 = p0 + np.array([-uy * lean * h, ux * lean * h, h + 1.0])
        SB.rail(B, A, P, p0, p1, r, 'wood')


# ladders out of the hatches of the higher houses, roof ovens
for (i, j), rot in (((2, 2), 0.0), ((3, 3), 90.0), ((1, 2), 0.0), ((4, 3), 0.0), ((1, 3), 90.0), ((3, 1), 180.0)):
    cx, cy, w, d, h = houses[(i, j)]
    ladder(cx - 0.3, cy + 0.2, h, 3.4, rot)
for (i, j), (dx, dy) in (((2, 3), (-1.6, 1.4)), ((1, 1), (1.5, -1.2)), ((4, 4), (1.2, 1.3))):
    cx, cy, w, d, h = houses[(i, j)]
    S.ring_band(B, A, P, cx + dx, cy + dy, 1.25, 1.25, h - 0.2, h + 0.3, 'oven', seg=8)
    S.cap_dome(B, A, P, cx + dx, cy + dy, 1.25, h + 0.3, h + 1.3, 0.0001, 'oven', seg=8, rings=2)


# ------------------------------------------------------------------------------------------------ ground sheet
HALF = N * CELL / 2.0


def ground(X, Y):
    P3 = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
    nz = tk.fbm(P3, 1 / 2.5, 3, 51).reshape(X.shape)
    big = tk.fbm(P3, 1 / 9.0, 2, 52).reshape(X.shape)
    rgb = G.mix_rgb(C('#8a7355'), C('#a08865'), np.clip(big * 1.4 - 0.2, 0, 1)) * (0.85 + 0.25 * nz)[..., None]
    d = S.rect_outside(X, Y, HALF, HALF) + 3.0 * (big - 0.5)
    a = 0.6 * tk.smoothstep(5.0, 0.5, d)
    return rgb, a


def outline(X, Y):
    P3 = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
    wob = (tk.fbm(P3, 1 / 5.0, 2, 53).reshape(X.shape) - 0.5) * 3.5
    return tk.smoothstep(HALF + 4.0, HALF + 0.5, np.maximum(np.abs(X), np.abs(Y)) * 0.75 + np.hypot(X, Y) * 0.3 + wob - 2.0)


S.decal(B, A, 'decal', 24.0, solids=(P,), ground=ground, mask=outline, shade=0.5, ao_k=0.4, z=2.5, n=8)

SPEC = [(P, 'opaque', {}), ('decal', 'blend', {})]
META = {
    'type': 'BUILDING_HZ_CATALHOYUK',
    'art_define': 'ART_DEF_BUILDING_HZ_CATALHOYUK',
    'LSystem': LSYS,
    'nif': 'Art/Terrain/Horizons/%s/%s.nif' % (NAME, NAME),
    'fInterfaceScale': 1.0,
    'facing': ('a honeycomb that reads the same from every side; the shrine wall (red panel, white horns) faces '
               'south (-y), side doors face south and east.'),
}
NOTES = ('Catalhoyuk: 30 mud-brick houses on a 6 x 6 honeycomb of 6.4-unit cells (38 x 38), one to three storeys '
         '(3.6 units each) rising to the middle, roof hatches, 6 ladders, 3 roof ovens, the shrine wall; soft earth + '
         'shadow sheet r 26 at z 2.5.')

if __name__ == '__main__':
    S.main(NAME, B, A, SPEC, META, NOTES, neighbours=('stonehenge', 'kremlin', 'angkor_wat'))
