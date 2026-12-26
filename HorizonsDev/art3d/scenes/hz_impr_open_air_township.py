# -*- coding: utf-8 -*-
"""Open-Air Township (batch WT, IMPROVEMENT_HZ_OPEN_AIR_TOWNSHIP) - tile improvement on flat green Mars / green Moon.

Row brief (art_WT.tsv): a small open-air settlement - eight to ten houses with steep roofs and glass porches, a
meeting hall, a water tower and garden plots, no dome; reads like a hamlet but with breathing-mask era details (an
airlock-style porch on each house); soft blended ground, no plot-sized plate.

What stands on the plot (about 125 units across = 0.7 plot, plot = 180): nine gabled timber houses with steep roofs
(oxide red, slate, moss green, brown, ochre) and white eaves, each with a glass storm porch (the "airlock") on its
front; a long meeting hall with a glass entrance and a cupola on the west side of the square; a steel water
tower on legs in the north-east; four garden plots; a few small spruces. One soft blended ground sheet carries the
street, the square, the drives to every porch, worn yards and the contact shadows (the sun of the game, from the
east-south-east); its alpha reaches 0 well inside its ragged rim, so no plate shows. The garden plots are flat
blended patches above it (crisp rows inside, a soft edge): raised beds were tried and showed as crates or, flared,
as pyramids wherever the ground lies low. Every ground-touching solid (walls, porches, legs, trunks) runs on down to
z = -20.
Live precedent: the hamlet (two houses about 20 units across, 23 high) - houses here are the same size, more of them.
Budget: about 1,420 triangles, one 256 x 256 DXT5 texture shared by all parts (swatch atlas + the ground sheet).

    python scenes\\hz_impr_open_air_township.py            build, previews, review sheets
    python scenes\\hz_impr_open_air_township.py stage      verify + copy to staging\\WT (then verify the copy)
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r8_gfx_improvements_common as G  # noqa: E402
from _r8_gfx_improvements_common import C, h1, box_mask, lay, fill, noise_img  # noqa: E402
import texkit as tk  # noqa: E402

NAME = 'hz_impr_open_air_township'
BATCH = 'WT'
R_DECAL = 72.0

# ================================================================================================ atlas
A = G.Atlas(256)
A.add('decal', 0, 0, 128, 128, pad=4)
A.grid(['wall_honey_L', 'wall_honey_E', 'wall_white_L', 'wall_white_E',
        'wall_grey_L', 'wall_grey_E', 'wall_red_L', 'wall_red_E',
        'hall_L', 'hall_E', 'roof_red', 'roof_slate',
        'roof_green', 'roof_brown', 'roof_ochre', 'glass'], 128, 0, 4, 32)
A.grid(['porch_roof', 'stone', 'stone_dark', 'fascia', 'tank', 'tank_roof', 'steel', 'cupola',
        None, None, None, None, 'foliage_dark', 'foliage_light', 'trunk', 'cupola_roof'],
       0, 128, 8, 32)
A.add('plot_a', 0, 160, 64, 32)
A.add('plot_b', 64, 160, 64, 32)
A.add('plot_c', 0, 192, 64, 32)


def p_wall_long(base, n=7, seed=0, windows=((0.12, 0.30), (0.70, 0.88))):
    def f(U, V, iw, ih):
        row = np.floor(V * n)
        fr = V * n - row
        col = fill(U, base) * (1 + 0.12 * (h1(row, seed) - 0.5))[..., None]
        col *= (1 - 0.22 * (fr > 0.80))[..., None]
        col *= (1 - 0.28 * (V < 0.07))[..., None]                       # shadow under the eaves
        col = lay(col, '#4a3c2e', ((U < 0.035) | (U > 0.965)) * 0.8)       # corner posts
        for u0, u1 in windows:
            col = lay(col, '#ece8dd', box_mask(U, V, u0, u1, 0.20, 0.57))
            col = lay(col, '#26303a', box_mask(U, V, u0 + 0.03, u1 - 0.03, 0.24, 0.53))
            col = lay(col, '#5b6f7c', box_mask(U, V, u0 + 0.03, u1 - 0.03, 0.24, 0.31))      # sky glint
            col = lay(col, '#ece8dd', box_mask(U, V, (u0 + u1) / 2 - 0.012, (u0 + u1) / 2 + 0.012, 0.24, 0.53))
        st = noise_img(U, V, iw, ih, 0.35, seed + 9)
        col = lay(col, C('#8b8579') * (0.85 + 0.3 * st)[..., None], (V > 0.80))   # stone plinth
        col = lay(col, '#5e594f', (np.abs(V - 0.80) < 0.012))
        return col
    return f


def p_wall_end(base, n=7, seed=0, eave_v=0.53):
    def f(U, V, iw, ih):
        col = fill(U, base)
        upper = V < eave_v
        k = np.where(upper, 1 + 0.10 * (h1(np.floor(U * 11), seed + 3) - 0.5), 1 + 0.12 * (h1(np.floor(V * n * 2), seed) - 0.5))
        col *= k[..., None]
        lines = np.where(upper, (np.modf(U * 11)[0] > 0.84), (np.modf(V * n * 2)[0] > 0.80))
        col *= (1 - 0.2 * lines)[..., None]
        col = lay(col, '#4a3c2e', ((U < 0.035) | (U > 0.965)) * 0.8)
        col = lay(col, '#ece8dd', box_mask(U, V, 0.34, 0.66, 0.60, 0.83))
        col = lay(col, '#26303a', box_mask(U, V, 0.37, 0.63, 0.63, 0.80))
        col = lay(col, '#5b6f7c', box_mask(U, V, 0.37, 0.63, 0.63, 0.68))
        col = lay(col, '#ece8dd', box_mask(U, V, 0.40, 0.60, 0.27, 0.43))
        col = lay(col, '#26303a', box_mask(U, V, 0.43, 0.57, 0.30, 0.40))
        st = noise_img(U, V, iw, ih, 0.35, seed + 9)
        col = lay(col, C('#8b8579') * (0.85 + 0.3 * st)[..., None], (V > 0.89))
        return col
    return f


def p_hall_long(U, V, iw, ih):
    col = fill(U, '#d8d1c1') * (0.94 + 0.1 * noise_img(U, V, iw, ih, 0.2, 4))[..., None]
    col *= (1 - 0.25 * (V < 0.06))[..., None]
    for k in range(5):
        u0 = 0.06 + k * 0.19
        col = lay(col, '#f1eee6', box_mask(U, V, u0, u0 + 0.12, 0.15, 0.70))
        col = lay(col, '#2a343e', box_mask(U, V, u0 + 0.02, u0 + 0.10, 0.18, 0.67))
        col = lay(col, '#62788a', box_mask(U, V, u0 + 0.02, u0 + 0.10, 0.18, 0.26))
    col = lay(col, '#8b8579', V > 0.82)
    return col


def p_hall_end(U, V, iw, ih):
    col = fill(U, '#d8d1c1') * (0.94 + 0.1 * noise_img(U, V, iw, ih, 0.2, 5))[..., None]
    col = lay(col, '#f1eee6', box_mask(U, V, 0.38, 0.62, 0.22, 0.42) * (np.abs(U - 0.5) < (0.42 - V) * 0.9 + 0.12))
    col = lay(col, '#2a343e', box_mask(U, V, 0.42, 0.58, 0.26, 0.40))
    for u0 in (0.18, 0.66):
        col = lay(col, '#f1eee6', box_mask(U, V, u0, u0 + 0.16, 0.55, 0.80))
        col = lay(col, '#2a343e', box_mask(U, V, u0 + 0.02, u0 + 0.14, 0.57, 0.78))
    col = lay(col, '#8b8579', V > 0.88)
    return col


def p_roof(base, seed=0, n=8):
    def f(U, V, iw, ih):
        row = np.floor(V * n)
        fr = V * n - row
        colj = np.floor(U * 10 + 0.5 * (row % 2))
        k = 1 + 0.16 * (h1(row * 31 + colj, seed) - 0.5) + 0.06 * (h1(row, seed + 1) - 0.5)
        col = fill(U, base) * k[..., None]
        col *= (1 - 0.25 * (fr > 0.80))[..., None]                       # the shadow line of each course
        col *= (1 - 0.12 * (np.modf(U * 10 + 0.5 * (row % 2))[0] < 0.06))[..., None]
        col = lay(col, C(base) * 0.72, V < 0.06)                          # ridge cap
        col *= (1 - 0.18 * (V > 0.95))[..., None]
        return col
    return f


def p_glass(U, V, iw, ih):
    col = tk.ramp(V.ravel(), [(0, '#c6e6ee'), (0.5, '#86bfcf'), (1, '#5f9bb0')]).reshape(U.shape + (3,))
    col = lay(col, '#e8f4f4', (np.abs(np.modf(U + V * 0.6)[0] - 0.35) < 0.05) * 0.5)      # a reflection
    frame = (U < 0.05) | (U > 0.95) | (np.abs(U - 0.5) < 0.022) | (V < 0.05) | (np.abs(V - 0.52) < 0.02)
    col = lay(col, '#eef0ec', frame)
    col = lay(col, '#6f777b', V > 0.90)                                    # kick plate
    return col


def p_flat(base, amp=0.08, seed=0, scale=0.25):
    def f(U, V, iw, ih):
        return fill(U, base) * (1 - amp + 2 * amp * noise_img(U, V, iw, ih, scale, seed))[..., None]
    return f


def p_stone(U, V, iw, ih):
    row = np.floor(V * 5)
    fr = V * 5 - row
    cj = np.modf(U * 4 + 0.5 * (row % 2))[0]
    col = fill(U, '#8e887c') * (1 + 0.16 * (h1(row * 7 + np.floor(U * 4 + 0.5 * (row % 2)), 2) - 0.5))[..., None]
    col = lay(col, '#5f5a50', (fr > 0.86) | (cj < 0.06))
    return col


def p_tank(U, V, iw, ih):
    col = fill(U, '#dadddd') * (1 - 0.12 * (np.modf(U * 28)[0] > 0.6))[..., None]
    col = lay(col, '#9d3b2a', box_mask(U, V, 0, 1, 0.10, 0.30))
    col = lay(col, '#f1f1ec', box_mask(U, V, 0, 1, 0.30, 0.34))
    col *= (1 - 0.2 * (V > 0.92))[..., None]
    return col


def p_tank_roof(U, V, iw, ih):
    a = np.arctan2(V - 0.5, U - 0.5)
    return fill(U, '#7e8588') * (1 - 0.12 * (np.modf(a / (2 * np.pi) * 24)[0] > 0.6))[..., None]


def p_plot(beds, seed):
    """A garden plot for the blended ground part: len(beds) beds across V, three crop rows each along U (the
    plot's long side), narrow earth paths between them, a soft slightly ragged outline (alpha)."""
    nb = len(beds)

    def f(U, V, iw, ih):
        k = V * nb
        b = np.clip(np.floor(k), 0, nb - 1)
        fb = k - b
        col = fill(U, '#3f2d1d') * (0.88 + 0.24 * noise_img(U, V, iw, ih, 0.5, seed))[..., None]
        tuft = noise_img(U, V, iw, ih, 0.7, seed + 3)
        for i, (c1, c2) in enumerate(beds):
            inbed = (b == i) & (fb > 0.14) & (fb < 0.86)
            rr = np.modf(np.clip((fb - 0.14) / 0.72, 0, 0.999) * 3)[0]
            row = np.abs(rr - 0.5) < 0.25 + 0.12 * (tuft - 0.5)
            plant = np.where((np.floor(U * 9 + i) % 2 == 0)[..., None], C(c1), C(c2))
            m = (inbed & row).astype(np.float64)[..., None]
            col = col * (1 - m) + plant * (0.8 + 0.4 * tuft)[..., None] * m
        path = (fb <= 0.08) | (fb >= 0.92)
        col = lay(col, '#8c7f63', path * 0.8)
        rag = 0.03 * (noise_img(U, V, iw, ih, 0.25, seed + 7) - 0.5)
        alpha = (tk.smoothstep(0.0, 0.08, U + rag) * tk.smoothstep(1.0, 0.92, U - rag) *
                 tk.smoothstep(0.0, 0.10, V + rag) * tk.smoothstep(1.0, 0.90, V - rag))
        alpha = alpha * np.where(path, 0.8, 1.0)
        return np.concatenate([col, alpha[..., None]], -1)
    return f


def p_foliage(base, seed):
    def f(U, V, iw, ih):
        nz = noise_img(U, V, iw, ih, 0.45, seed)
        col = fill(U, base) * (0.75 + 0.5 * nz)[..., None]
        return col * (0.8 + 0.25 * (1 - V))[..., None]
    return f


A.paint('wall_honey_L', p_wall_long('#c18a47', seed=1))
A.paint('wall_honey_E', p_wall_end('#c18a47', seed=1))
A.paint('wall_white_L', p_wall_long('#e1dac9', seed=2))
A.paint('wall_white_E', p_wall_end('#e1dac9', seed=2))
A.paint('wall_grey_L', p_wall_long('#a6a093', seed=3))
A.paint('wall_grey_E', p_wall_end('#a6a093', seed=3))
A.paint('wall_red_L', p_wall_long('#9e3f2d', seed=4))
A.paint('wall_red_E', p_wall_end('#9e3f2d', seed=4))
A.paint('hall_L', p_hall_long)
A.paint('hall_E', p_hall_end)
A.paint('roof_red', p_roof('#a63e2a', 11))
A.paint('roof_slate', p_roof('#5a6876', 12))
A.paint('roof_green', p_roof('#4e6f42', 13))
A.paint('roof_brown', p_roof('#6e4e37', 14))
A.paint('roof_ochre', p_roof('#b77d36', 15))
A.paint('glass', p_glass)
A.paint('porch_roof', p_flat('#d2d6d7', 0.05, 1))
A.paint('stone', p_stone)
A.paint('stone_dark', p_flat('#3b3833', 0.05, 2))
A.paint('fascia', p_flat('#ebe6da', 0.03, 3))
A.paint('tank', p_tank)
A.paint('tank_roof', p_tank_roof)
A.paint('steel', p_flat('#5b6064', 0.06, 4))
A.paint('cupola', p_wall_end('#e6e0d2', seed=6, eave_v=0.0))
A.paint('cupola_roof', p_roof('#4c5866', 16, n=5))
A.paint('plot_a', p_plot([('#3d7f2c', '#4f9334'), ('#9aae3e', '#86a137'), ('#2f6b4b', '#7bbb52')], 21))
A.paint('plot_b', p_plot([('#7bbb52', '#5c9a3a'), ('#2f6b4b', '#3d7f2c')], 22))
A.paint('plot_c', p_plot([('#86a137', '#9aae3e'), ('#4f9334', '#3d7f2c'), ('#7bbb52', '#2f6b4b')], 23))
A.paint('foliage_dark', p_foliage('#2e4d2f', 31))
A.paint('foliage_light', p_foliage('#5d8a3c', 32))
A.paint('trunk', p_flat('#5e4a38', 0.08, 5))

# ================================================================================================ the settlement
# A street village: one gently curving street runs south to north through the plot, with a small square in the
# middle; the meeting hall stands on the square's west side facing east (its glass entrance in the sun), houses line
# both sides - some with the long side to the street, some gable-on - every porch facing the street or the south
# (the game camera looks north, so no porch hides behind its house); gardens behind the rows; the water tower and an
# outlying house in the east. Nothing is symmetric, so eight neighbours do not make a pattern.
B = G.Builder()
HOUSES = [  # x, y, rot, w (ridge length), d, eave, ridge, walls, roof, porch offset, chimney
    (-27, -44, 95, 18.0, 11.5, 7.6, 18.0, 'honey', 'roof_red', 1.5, 0.25),
    (-26, -18, 4, 17.0, 11.0, 7.4, 17.4, 'white', 'roof_slate', -2.5, 0.72),
    (-28, 33, 84, 18.0, 11.5, 7.6, 18.2, 'red', 'roof_brown', -1.0, 0.30),
    (-21, 55, -8, 16.5, 11.0, 7.4, 17.2, 'grey', 'roof_red', 2.0, 0.70),
    (22, -47, -82, 18.0, 11.5, 7.6, 18.0, 'grey', 'roof_green', 0.0, 0.70),
    (25, -22, -5, 17.0, 11.0, 7.4, 17.4, 'honey', 'roof_ochre', 2.0, 0.28),
    (28, 6, -90, 18.5, 11.5, 7.8, 18.4, 'white', 'roof_red', 0.0, 0.30),
    (19, 31, 6, 16.5, 11.0, 7.4, 17.2, 'red', 'roof_slate', -1.5, 0.72),
    (53, -8, -62, 16.0, 10.5, 7.2, 16.6, 'honey', 'roof_green', 0.0, 0.30),
]
HALL = (-21, 7, 90, 28.0, 14.0, 9.0, 21.0)
TOWER = (42, 40)
PLOTS = [  # x, y, rot, w (rows along it), d, swatch
    (-47, -27, 3, 13.0, 15.0, 'plot_a'), (-49, 18, -4, 12.0, 10.0, 'plot_b'), (44, -31, 8, 12.0, 14.0, 'plot_c'),
    (11, 53, -3, 11.0, 10.0, 'plot_b'),
]
TREES = [(-50, 44, 13, 4.0, 'foliage_dark'), (-47, -2, 12, 3.6, 'foliage_dark'), (36, -56, 11, 3.4, 'foliage_light'),
         (57, 22, 12, 3.8, 'foliage_dark'), (-14, -60, 11, 3.4, 'foliage_light'), (28, 56, 12, 3.6, 'foliage_dark'),
         (-6, 58, 10, 3.2, 'foliage_dark')]
STREET = np.array([(-6, -64), (-3, -42), (1, -20), (3, 0), (1, 20), (-3, 40), (-1, 62)], np.float64)
SQUARE = np.array([3.0, 6.0])

for (x, y, rot, w, d, eave, ridge, wl, roof, porch, chim) in HOUSES:
    G.house(B, A, x, y, rot, w, d, eave, ridge, ('wall_%s_L' % wl, 'wall_%s_E' % wl), roof, porch=porch, chimney=chim)

hx, hy, hrot, hw, hd, he, hr = HALL
G.house(B, A, hx, hy, hrot, hw, hd, he, hr, ('hall_L', 'hall_E'), 'roof_slate', porch=0.0, porch_w=8.0, porch_d=4.4,
        chimney=None)
B.set_frame(hx, hy, hrot)                                            # cupola on the ridge
G.box(B, A, 'buildings', 0, 0, 3.0, 3.0, hr - 3.0, hr + 3.2, 'cupola', None, faces='nsew')
for a_, b_, o_ in (((-1.9, -1.9), (1.9, -1.9), (0, -1, 1)), ((1.9, -1.9), (1.9, 1.9), (1, 0, 1)),
                   ((1.9, 1.9), (-1.9, 1.9), (0, 1, 1)), ((-1.9, 1.9), (-1.9, -1.9), (-1, 0, 1))):
    B.poly('buildings', np.array([[a_[0], a_[1], hr + 3.2], [b_[0], b_[1], hr + 3.2], [0, 0, hr + 6.4]]),
           G.rect_uv(A.uv('cupola_roof'), [0, 1, 0.5], [1, 1, 0]), out=o_)
B.set_frame()

G.tank_tower(B, A, TOWER[0], TOWER[1], r=5.2, z_tank=23.0, h_tank=7.5, legs=3.5)
for k, (x, y, h, r, sw) in enumerate(TREES):
    G.conifer(B, A, x, y, h, r, cell=sw, seed=40 + k)


# ================================================================================================ ground sheet
def porch_point(x, y, rot, d, porch, porch_d=3.4, ahead=2.0):
    a = math.radians(rot)
    lx, ly = porch, -d / 2 - porch_d - ahead
    return np.array([x + lx * math.cos(a) - ly * math.sin(a), y + lx * math.sin(a) + ly * math.cos(a)])


def footprint_dist(X, Y, x, y, rot, w, d):
    a = math.radians(-rot)
    lx = (X - x) * math.cos(a) - (Y - y) * math.sin(a)
    ly = (X - x) * math.sin(a) + (Y - y) * math.cos(a)
    qx, qy = np.abs(lx) - w / 2, np.abs(ly) - d / 2
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0)


def nearest_on(path, q):
    best, bp = 1e9, None
    for a, b in zip(path[:-1], path[1:]):
        ab = b - a
        t = np.clip((q - a) @ ab / max(ab @ ab, 1e-9), 0, 1)
        p = a + t * ab
        if np.linalg.norm(q - p) < best:
            best, bp = np.linalg.norm(q - p), p
    return bp


X, Y = G.decal_points(A, 'decal', R_DECAL)
P = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
wob = (tk.fbm(P, 1 / 9.0, 3, 5).reshape(X.shape) - 0.5)
fine = tk.fbm(P, 1 / 2.4, 2, 8).reshape(X.shape)
# the street (fading out toward both ends) and the square
d_street = G.seg_dist(X, Y, STREET) - 2.3 + 0.9 * wob
street_a = tk.smoothstep(0.8, -0.6, d_street) * 0.80 * tk.smoothstep(64.0, 50.0, np.abs(Y) + 6 * wob)
d_sq = np.hypot((X - SQUARE[0]) / 1.15, Y - SQUARE[1]) - 10.5 + 2.0 * wob
square_a = tk.smoothstep(0.8, -0.8, d_sq) * 0.84
# drives from every porch to the street (and from the hall's entrance to the square)
d_drive = np.full(X.shape, np.inf)
for (x, y, rot, w, d, eave, ridge, wl, roof, porch, chim) in HOUSES:
    q = porch_point(x, y, rot, d, porch)
    d_drive = np.minimum(d_drive, G.seg_dist(X, Y, [q, nearest_on(STREET, q)]))
q = porch_point(hx, hy, hrot, hd, 0.0, 4.4, 0.5)
d_drive = np.minimum(d_drive, G.seg_dist(X, Y, [q, SQUARE]))
q = np.array([24.0, 40.0])
d_drive = np.minimum(d_drive, G.seg_dist(X, Y, [[TOWER[0] - 3, TOWER[1] - 5], q, nearest_on(STREET, q)]))
for gx, gy in ((-44, -27), (-44, 18), (40, -31), (11, 47)):
    q = np.array([gx, gy], np.float64)
    d_drive = np.minimum(d_drive, G.seg_dist(X, Y, [q, nearest_on(STREET, q)]) + 0.4)
drive_a = tk.smoothstep(0.7, -0.5, d_drive - 1.15 + 0.5 * wob) * 0.70
gravel = C('#aa9f83') * (0.86 + 0.26 * fine)[..., None]
paving = C('#b9ae93') * (0.86 + 0.26 * fine)[..., None]
# worn yards round every building, a worn margin round the garden plots
dy = np.full(X.shape, np.inf)
for (x, y, rot, w, d, eave, ridge, wl, roof, porch, chim) in HOUSES + [(hx, hy, hrot, hw, hd, he, hr, 0, 0, 0, 0)]:
    dy = np.minimum(dy, footprint_dist(X, Y, x, y, rot, w + 2.0, d + 9.0))
db = np.full(X.shape, np.inf)
for (x, y, rot, w, d, sw) in PLOTS:
    db = np.minimum(db, footprint_dist(X, Y, x, y, rot, w + 3.0, d + 3.0))
yard_a = tk.smoothstep(4.0, 0.0, dy + 1.8 * wob) * 0.40
yard = C('#665c36') * (0.9 + 0.2 * tk.fbm(P, 1 / 3.0, 2, 9).reshape(X.shape))[..., None]
soil_a = tk.smoothstep(1.6, -0.2, db + 0.8 * wob) * 0.45
soil = C('#4d3b27') * np.ones(X.shape + (3,))
rgb, a = G.over(soil, soil_a, yard, yard_a)
rgb, a = G.over(gravel, np.maximum(street_a, drive_a), rgb, a)
rgb, a = G.over(paving, square_a, rgb, a)
solids = [B.mesh(p) for p in ('buildings', 'glass')]
vis, ao, inside = G.sun_shadow(solids, X, Y, 2.6)
shade_a = np.clip(0.50 * (1 - vis) + 0.40 * (1 - ao), 0, 0.62)
rgb, a = G.over(np.broadcast_to(C('#1c1f12'), rgb.shape), shade_a, rgb, a)
r = np.hypot(X, Y) * (1 + 0.10 * wob)
a = a * tk.smoothstep(69.0, 60.0, r)
A.put('decal', np.concatenate([rgb, a[..., None]], -1))
B.add_mesh('ground', G.decal_mesh(R_DECAL, 2.6, A, 'decal', rings=6, seg=44, seed=3), local=False)
for (x, y, rot, w, d, sw) in PLOTS:                  # after the sheet: the same blended part draws them over it
    G.flat_patch(B, A, 'ground', x, y, rot, w, d, sw, z=2.75)

NOTES = ('Open-Air Township: street village - 9 houses (steep roofs, glass storm porches), meeting hall with '
         'cupola on the square, water tower, 4 garden plots (flat blended patches), 7 spruces; ground sheet = street + '
         'square + drives + yards + contact shadows (blend, alpha 0 beyond r 69 of 72). Solids run down to z = -20.')

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'stage':
        G.stage(NAME, BATCH)
    else:
        G.finish(NAME, B, A, [('buildings', 'opaque', {}),
                              ('glass', 'opaque', {'emissive': (0.10, 0.12, 0.13)}),
                              ('ground', 'blend', {})], notes=NOTES)
        G.review(NAME, 'green_mars')
