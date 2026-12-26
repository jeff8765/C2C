# -*- coding: ascii -*-
"""Round 12 "Worldwright", Act II wave 1 (batch VK) - Botanical Garden of Thutmose (BUILDING_HZ_GARDEN_OF_THUTMOSE),
LSYSTEM_3x3. Version 2.

The "Botanical Garden" is a room of reliefs of foreign plants and animals in Thutmose III's Festival Hall (Akh-menu)
at Karnak (Wikipedia "Festival Hall of Thutmose III": the hall "is seemingly decorated to echo a huge tent shrine,
complete with awnings and tent poles"; "The walls contain the Botanical garden of Thutmose III"). Version 1 modelled
the hall with a pool and four palms; the game pictures (BENCH_PROBES_R12 section 7) read it as "a low building with a
pool". Version 2 lets the GARDEN dominate, as the pack's splash does: rows of distinct trees of different shapes and
greens - date palms round the pool, dark round sycomore figs along the west, forked doum palms along the east -
planted beds in two rows to the south with pomegranate shrubs between them, papyrus clumps and lotus in the kerbed
pool; the hall shrinks to a small columned kiosk on the north side, its walls carved with plant reliefs (the
accent). Every trunk, bed and wall runs on down below the ground (hill rule); a contact shadow only.

    python scenes\\hz_wm_garden_of_thutmose.py [quick|full]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r12_skyline_common as S  # noqa: E402
from _r12_skyline_common import G, E, tk  # noqa: E402
from _r8_gfx_improvements_common import C, lay, fill, noise_img, box_mask, h1  # noqa: E402

NAME = 'hz_wm_garden_of_thutmose'
LSYS = 'LSYSTEM_3x3'
SAND = '#d4b88e'

A = G.Atlas(256)
A.add('decal', 0, 0, 128, 128, pad=4)
A.grid(['relief', 'wall', 'cornice', 'roof', 'column', 'kerb', 'kerb_top', 'water',
        'trunk', 'frond', 'frond_doum', 'syc', 'shrub', 'bed_side', 'bed_top', 'bed_top2'], 128, 0, 4, 32)
A.grid(['papyrus', 'papyrus_top', 'cone', 'spare1'], 0, 128, 4, 32)


def sand(base=SAND, seed=0, amp=0.07):
    def f(U, V, iw, ih):
        col = fill(U, base) * (1 - amp + 2 * amp * noise_img(U, V, iw, ih, 0.3, seed))[..., None]
        return lay(col, C(base) * 0.88, (np.modf(V * 9)[0] > 0.9) * 0.6)
    return f


def p_relief(U, V, iw, ih):
    """The kiosk's walls (v 0 = top): a register of green plant reliefs between frieze lines (the Botanical Garden)."""
    col = sand(SAND, 1)(U, V, iw, ih)
    x = np.modf(U * 5)[0] - 0.5
    stem = (np.abs(x) < 0.05) & (V > 0.35) & (V < 0.85)
    head = (np.hypot(x, (V - 0.32) * 1.2) < 0.28) & (V < 0.36) & (V > 0.12)
    col = lay(col, '#4f7d3c', (stem | head) * 0.95)
    col = lay(col, '#9a7d55', (np.abs(V - 0.1) < 0.02) | (np.abs(V - 0.88) < 0.02))
    return col


def p_column(U, V, iw, ih):
    """A papyrus-bundle column (v 0 = top): an open umbel capital painted green and blue, a ribbed shaft."""
    col = sand('#ddc39a', 2)(U, V, iw, ih)
    col = lay(col, C('#ddc39a') * 0.8, (np.modf(U * 8)[0] < 0.25) * 0.6)
    col = lay(col, '#5f8a5a', V < 0.14)
    return lay(col, '#4c6f9a', (V > 0.14) & (V < 0.18))


def p_water(U, V, iw, ih):
    col = fill(U, '#3f7f8c') * (0.9 + 0.15 * noise_img(U, V, iw, ih, 0.3, 5))[..., None]
    for (ux, vy, r) in ((0.2, 0.3, 0.1), (0.45, 0.65, 0.12), (0.7, 0.35, 0.1), (0.85, 0.7, 0.08), (0.32, 0.75, 0.07)):
        col = lay(col, '#4f8e3c', (np.hypot((U - ux) * 2.0, V - vy) < r).astype(float))
    for (ux, vy) in ((0.47, 0.6), (0.72, 0.3), (0.22, 0.32)):
        col = lay(col, '#f2b3c6', (np.hypot((U - ux) * 2.0, V - vy) < 0.04).astype(float))
    return col


def p_frond_tint(base, mid):
    def f(U, V, iw, ih):
        w = 0.45 * (1 - U) ** 0.6 + 0.04
        leaf = np.abs(V - 0.5) < w * 0.5 * (0.75 + 0.25 * np.cos(U * 60))
        col = fill(U, base) * (0.8 + 0.3 * noise_img(U, V, iw, ih, 0.5, 7))[..., None]
        col = lay(col, mid, (np.abs(V - 0.5) < 0.03).astype(float))
        return np.concatenate([col, leaf[..., None].astype(float)], -1)
    return f


def p_bed(base, flower, seed):
    """A planted bed seen from above: rows of herbs, flowers dotted along them, dark soil between."""
    def f(U, V, iw, ih):
        col = fill(U, '#4a3826') * (0.9 + 0.2 * noise_img(U, V, iw, ih, 0.4, seed))[..., None]
        row = np.abs(np.modf(V * 4)[0] - 0.5) < 0.32
        col = lay(col, C(base) * (0.8 + 0.35 * noise_img(U, V, iw, ih, 0.5, seed + 1))[..., None], row.astype(float))
        dots = row & (noise_img(U, V, iw, ih, 0.9, seed + 2) > 0.66)
        return lay(col, flower, dots.astype(float))
    return f


A.paint('relief', p_relief)
A.paint('wall', sand(SAND, 7))
A.paint('cornice', lambda U, V, iw, ih: lay(sand('#dcc39b', 3)(U, V, iw, ih), '#b38d5c', (np.modf(U * 16)[0] < 0.35) * 0.6))
A.paint('roof', G.p_flat('#c9ad82', 0.06, 9))
A.paint('column', p_column)
A.paint('kerb', G.p_stone('#c8ad84', '#9b8360', rows=2, cols=6, seed=10))
A.paint('kerb_top', G.p_flat('#d8c09a', 0.05, 11))
A.paint('water', p_water)
A.paint('trunk', lambda U, V, iw, ih: fill(U, '#6b5237') * (1 - 0.25 * (np.modf(V * 14)[0] < 0.3))[..., None])
A.paint('frond', p_frond_tint('#4a7a2e', '#2f5a1e'))                  # date palm: mid green
A.paint('frond_doum', p_frond_tint('#8aa34a', '#5f7a2a'))             # doum palm: yellow-green fans
A.paint('syc', G.p_foliage('#2f5a24', 12, light=0.3))                 # sycomore fig: dark green, dense
A.paint('shrub', G.p_foliage('#4f7f34', 13, light=0.3, fruit='#c23a2a', fruit_density=0.35, fruit_size=0.16))   # pomegranate
A.paint('bed_side', G.p_stone('#8a6a4a', '#5f4a34', rows=2, cols=4, seed=14))
A.paint('bed_top', p_bed('#6fa040', '#e8d24a', 15))                   # herbs with yellow flowers
A.paint('bed_top2', p_bed('#5c8f3a', '#d65a8a', 16))                  # with pink flowers
A.paint('papyrus', G.p_flat('#6f9a3a', 0.08, 17))
A.paint('papyrus_top', G.p_foliage('#8db04c', 18, light=0.3))
A.paint('cone', G.p_foliage('#5d8a3a', 19, light=0.25))               # the exotic spiky plants of the reliefs
A.paint('spare1', G.p_flat('#808080', 0.0, 20))

B = G.Builder()
P = 'solid'
F = 'fronds'
rng = np.random.default_rng(7)

# ------------------------------------------------------------------------------------------------ the kiosk (accent)
KX, KY = 0.0, 15.0
S.frustum(B, A, P, KX, KY + 1.0, (11.0, 5.0), (10.6, 4.6), 0.0, 5.5, {'s': 'relief', 'n': 'wall', 'e': 'relief', 'w': 'relief'}, 'roof',
          under='wall', base=G.BASE)
S.frustum(B, A, P, KX, KY + 1.0, (10.6, 4.6), (11.8, 5.8), 5.5, 6.3, 'cornice', 'roof')
for x in (-4.2, -1.4, 1.4, 4.2):                                     # four papyrus columns before it, under a roof slab
    S.prism(B, A, P, KX + x, KY - 2.8, 0.55, -3.0, 5.5, 'column', seg=6)
S.frustum(B, A, P, KX, KY - 2.0, (11.0, 2.6), (11.0, 2.6), 5.5, 6.1, 'cornice', 'roof')

# ------------------------------------------------------------------------------------------------ the pool
PX, PY = 0.0, 1.0
S.frustum(B, A, P, PX, PY, (12.0, 7.0), (11.6, 6.6), 0.0, 0.9, 'kerb', 'kerb_top', under='kerb', base=G.BASE, faces='nsew')
for (x0, y0, x1, y1) in ((-5.8, -3.3, 5.8, -2.6), (-5.8, 2.6, 5.8, 3.3), (-5.8, -2.6, -5.1, 2.6), (5.1, -2.6, 5.8, 2.6)):
    pts = np.array([[PX + x0, PY + y0, 0.9], [PX + x1, PY + y0, 0.9], [PX + x1, PY + y1, 0.9], [PX + x0, PY + y1, 0.9]])
    B.poly(P, pts, G.quad_uv(A.uv('kerb_top')), out=(0, 0, 1), local=False)
pts = np.array([[PX - 5.1, PY - 2.6, 0.6], [PX + 5.1, PY - 2.6, 0.6], [PX + 5.1, PY + 2.6, 0.6], [PX - 5.1, PY + 2.6, 0.6]])
B.poly(P, pts, G.quad_uv(A.uv('water')), out=(0, 0, 1), local=False)


def papyrus(x, y, n=4, h=5.5, seed=0):
    """A clump of papyrus: thin stems leaning out, each with its umbel (a flat star of a small disc)."""
    r = np.random.default_rng(seed)
    for k in range(n):
        a = 2 * math.pi * k / n + r.uniform(-0.4, 0.4)
        top = np.array([x + 1.0 * math.cos(a), y + 1.0 * math.sin(a), h + r.uniform(-0.8, 0.8)])
        E.bar(B, A, P, (x, y, -2.0), tuple(top), 0.12, 'papyrus', seg=3)
        S.disc_poly(B, A, P, top[0], top[1], 1.0, top[2], 'papyrus_top', seg=6)


for (x, y) in ((-4.0, -2.9), (4.2, -3.0), (-5.2, 4.4)):
    papyrus(x, y, seed=int(10 + x))

# ------------------------------------------------------------------------------------------------ trees
for i, (x, y, h) in enumerate(((-8.0, -4.5, 12.5), (8.0, -4.5, 13.0), (-8.0, 6.0, 12.0), (8.0, 6.0, 12.5))):
    S.palm(B, A, x, y, h, seed=i, trunk_part=P, frond_part=F, frond='frond', n=9, L=5.2, width=1.5)
# sycomore figs along the west: big dark round crowns
for i, y in enumerate((-15.0, -4.0, 7.0)):
    G.round_tree(B, A, -18.0, y, 11.0, 4.6, 'syc', 'trunk', part=P, seed=20 + i, seg=8, rings=4, squash=0.8, trunk_r=0.7)
# doum palms along the east: the trunk forks into two, each branch with its crown of yellow-green fans
for i, y in enumerate((-15.0, -4.0, 7.0)):
    x = 18.0
    S.prism(B, A, P, x, y, 0.45, -8.0, 5.0, 'trunk', seg=5)
    for s in (-1, 1):
        E.bar(B, A, P, (x, y, 4.8), (x + s * 1.6, y + 0.4 * s, 7.0), 0.32, 'trunk', seg=4)
        S.palm(B, A, x + s * 1.6, y + 0.4 * s, 10.0 + 0.8 * s, seed=30 + i * 2 + s, trunk_part=P, frond_part=F,
               frond='frond_doum', n=7, L=3.8, base=7.0, width=1.4)

# ------------------------------------------------------------------------------------------------ beds and shrubs (south)
for j, y in enumerate((-12.5, -19.0)):
    for i, x in enumerate((-8.5, 0.0, 8.5)):
        S.frustum(B, A, P, x, y, (6.0, 3.6), (5.8, 3.4), 0.0, 1.0, 'bed_side', ('bed_top', 'bed_top2')[(i + j) % 2], under='bed_side', base=-6.0)
for (x, y) in ((-4.2, -12.5), (4.2, -12.5), (-4.2, -19.0), (4.2, -19.0), (-12.8, -22.0), (12.8, -22.0)):
    G.round_tree(B, A, x, y, 3.6, 1.7, 'shrub', 'trunk', part=P, seed=int(40 + x + y), seg=6, rings=3, squash=0.85, trunk_r=0.3)
# the exotic spiky plants of the reliefs, flanking the kiosk
for (x, y) in ((-8.5, 14.0), (8.5, 14.0)):
    G.cone_tree(B, A, x, y, 7.5, 2.0, 'cone', 'trunk', part=P, seed=int(50 + x), tiers=3, seg=6)


def outline(X, Y):
    P3 = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
    wob = (tk.fbm(P3, 1 / 5.0, 2, 41).reshape(X.shape) - 0.5) * 3.0
    kiosk = tk.smoothstep(4.0, 0.5, S.rect_outside(X - KX, Y - KY, 6.0, 4.0) + wob)
    trees = tk.smoothstep(4.0, 0.5, S.rect_outside(X, Y + 2.0, 21.0, 21.0) + wob) * 0.8
    off = tk.smoothstep(-0.3, 0.5, S.rect_outside(X - PX, Y - PY, 6.0, 3.5))      # nothing over the pool / bed tops
    for y in (-12.5, -19.0):
        for x in (-8.5, 0.0, 8.5):
            off = off * tk.smoothstep(-0.3, 0.4, S.rect_outside(X - x, Y - y, 3.0, 1.8))
    return np.maximum(kiosk, trees) * off


S.decal(B, A, 'decal', 27.0, solids=(P,), ground=None, mask=outline, shade=0.5, ao_k=0.3, z=2.5, n=8)

SPEC = [(P, 'opaque', {}), (F, 'cutout', {'double_sided': True}), ('decal', 'blend', {})]
META = {
    'type': 'BUILDING_HZ_GARDEN_OF_THUTMOSE',
    'art_define': 'ART_DEF_BUILDING_HZ_GARDEN_OF_THUTMOSE',
    'LSystem': LSYS,
    'nif': 'Art/Terrain/Horizons/%s/%s.nif' % (NAME, NAME),
    'fInterfaceScale': 1.2,
    'facing': ('a garden square: the kiosk on the north (+y), the beds on the south (-y), sycomores west, doum palms east, '
               'the pool with date palms in the middle; every corner view shows trees.'),
}
NOTES = ('Botanical Garden of Thutmose v2: garden 42 x 42 - four date palms round the kerbed lotus pool with papyrus, three '
         'sycomore figs (W), three forked doum palms (E), six planted beds with pomegranate shrubs (S), two spiky exotic '
         'plants; a small columned relief kiosk (N) as the accent; contact shadow only.')

if __name__ == '__main__':
    S.main(NAME, B, A, SPEC, META, NOTES, neighbours=('stonehenge', 'taj_mahal', 'kremlin'))
