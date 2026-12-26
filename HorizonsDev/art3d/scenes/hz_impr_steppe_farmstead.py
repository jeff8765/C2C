# -*- coding: utf-8 -*-
"""Steppe Farmstead (batch WT, IMPROVEMENT_HZ_STEPPE_FARMSTEAD) - tile improvement on FLAT green Mars.

Row brief (art_WT.tsv): a mixed farmstead - a long barn, a hay barn and a farmhouse, a fenced paddock with a few
shaggy horses and cattle, strips of field around them; one plot; must look clearly bigger and busier than the
Open-Sky Fields; soft blended ground, no plot-sized plate.

What stands on the plot: in the middle a farm - a timber farmhouse with a steep slate roof and a glass storm porch, a
long barn-red barn with big doors, an open hay barn on posts full of hay, three round bales, three windbreak trees -
round a worn yard; south of it a post-and-rail paddock with three shaggy brown horses and three cattle; farm tracks
out to the fields. Around the farm the SAME strip fields as the Open-Sky Fields it grows from (gold grain, potato rows,
young barley, fallow, stubble - the identical pattern, repeating every 180 units), so a farmstead between fields
plots continues their strips; the farm cuts its own irregular hole in them, and the strips end staggered at the plot
edges as on the Fields. All solids (walls, posts, legs, trunks, the bales' feet) run on down to z = -20.
Budget: about 2,200 triangles, one 512 x 512 DXT5 texture (512 as for the Fields: crop rows 1.6 units apart).

    python scenes\\hz_impr_steppe_farmstead.py [quick|full|stage]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r8_gfx_improvements_common as G  # noqa: E402
from _r8_gfx_improvements_common import C, box_mask, lay, fill, noise_img  # noqa: E402
import meshkit as mk  # noqa: E402
import texkit as tk  # noqa: E402

NAME = 'hz_impr_steppe_farmstead'
BATCH = 'WT'
HALF = 93.0
MASK_SEED = 76                 # as the Open-Sky Fields (same strips, same staggered ends)

A = G.Atlas(512)
A.add('decal', 0, 0, 384, 384, pad=4)
A.grid(['barn_wall', 'barn_end', 'barn_roof', 'house_wall', 'house_end', 'house_roof', 'glass', 'porch_roof',
        'hay', 'bale_end', 'horse', 'horse_dark', 'cow', 'cow_head', 'fence', 'timber'], 384, 0, 2, 64)
A.grid(['stone', 'stone_dark', 'fascia', 'trunk', 'crown', 'post'], 0, 384, 6, 64)


def p_barn_wall(U, V, iw, ih):
    col = fill(U, '#9b3427') * (1 + 0.10 * (G.h1(np.floor(U * 24), 3) - 0.5))[..., None]
    col *= (1 - 0.2 * (np.modf(U * 24)[0] < 0.08))[..., None]
    col *= (1 - 0.25 * (V < 0.06))[..., None]
    door = box_mask(U, V, 0.36, 0.64, 0.28, 0.92)
    col = lay(col, '#efe9dc', door)
    col = lay(col, '#7c2a20', box_mask(U, V, 0.38, 0.62, 0.31, 0.92))
    xb = (np.abs((U - 0.38) / 0.24 - (V - 0.31) / 0.61) < 0.05) | (np.abs((U - 0.38) / 0.24 - (0.92 - V) / 0.61) < 0.05)
    col = lay(col, '#efe9dc', xb & (door > 0) & (U > 0.38) & (U < 0.62) & (V > 0.31))
    for u0 in (0.10, 0.80):
        col = lay(col, '#efe9dc', box_mask(U, V, u0, u0 + 0.10, 0.30, 0.48))
        col = lay(col, '#2a2a28', box_mask(U, V, u0 + 0.015, u0 + 0.085, 0.32, 0.46))
    return lay(col, '#8b8579', V > 0.93)


def p_bale_end(U, V, iw, ih):
    r = np.hypot(U - 0.5, V - 0.5) * 2
    col = fill(U, '#c8a556') * (0.8 + 0.25 * (np.modf(r * 7)[0] > 0.5))[..., None]
    return col * (0.85 + 0.2 * noise_img(U, V, iw, ih, 0.3, 4))[..., None]


A.paint('barn_wall', p_barn_wall)
A.paint('barn_end', G.p_wall_end('#9b3427', seed=4, eave_v=0.45, window=False))
A.paint('barn_roof', G.p_roof('#4e4a46', 5, n=9))
A.paint('house_wall', G.p_wall_long('#c18a47', seed=6))
A.paint('house_end', G.p_wall_end('#c18a47', seed=6))
A.paint('house_roof', G.p_roof('#5a6876', 7))
A.paint('glass', G.p_glass)
A.paint('porch_roof', G.p_flat('#d2d6d7', 0.05, 8))
A.paint('hay', G.p_hay('#c9a85a', 9))
A.paint('bale_end', p_bale_end)
A.paint('horse', G.p_coat('#6b4a2e', 10, dark='#3a2a1c'))
A.paint('horse_dark', G.p_coat('#3c2b1d', 11))
A.paint('cow', G.p_coat('#3a2c24', 12, patch='#e9e3d6', patch_amount=0.25))
A.paint('cow_head', G.p_coat('#2f241d', 13, patch='#e9e3d6', patch_amount=0.45))
A.paint('fence', G.p_flat('#8a6e4c', 0.08, 14))
A.paint('timber', G.p_wall_long('#7e6244', n=5, seed=15, windows=(), plinth=1.0))
A.paint('stone', G.p_stone())
A.paint('stone_dark', G.p_flat('#3b3833', 0.05, 16))
A.paint('fascia', G.p_flat('#ebe6da', 0.03, 17))
A.paint('trunk', G.p_flat('#5a4634', 0.08, 18))
A.paint('crown', G.p_foliage('#3f6a2c', 19, light=0.3))
A.paint('post', G.p_flat('#6e5640', 0.08, 20))

B = G.Builder()

# ---------------------------------------------------------------- the farm
HOUSE = (-27, 31, 0, 18.0, 11.0, 7.6, 18.0)
BARN = (13, 37, 0, 34.0, 14.0, 8.6, 20.0)
HAY = (49, 12, 90, 18.0, 11.0, 8.0, 13.0)
G.house(B, A, *HOUSE[:7], ('house_wall', 'house_end'), 'house_roof', porch=0.0, chimney=0.3, stone='stone',
        glass='glass', porch_roof='porch_roof')
G.house(B, A, *BARN[:7], ('barn_wall', 'barn_end'), 'barn_roof', porch=None, chimney=None, stone='stone')
# the hay barn: a roof on six posts, gables boarded above the eaves, a stack of hay inside
hx, hy, hrot, hw, hd, he, hr = HAY
ca_, sa_ = math.cos(math.radians(hrot)), math.sin(math.radians(hrot))
for sx in (-1, 0, 1):                     # post() takes WORLD coordinates (it sets its own frame)
    for sy in (-1, 1):
        lx, ly = sx * (hw / 2 - 0.6), sy * (hd / 2 - 0.6)
        G.post(B, A, 'buildings', hx + lx * ca_ - ly * sa_, hy + lx * sa_ + ly * ca_, he, 0.45, 'timber', seg=4, rot=hrot + 45)
B.set_frame(hx, hy, hrot)
tanp = (hr - he) / (hd / 2)
for sy in (-1, 1):
    o = 1.0
    pts = np.array([[-hw / 2 - o, sy * (hd / 2 + o), he - o * tanp], [hw / 2 + o, sy * (hd / 2 + o), he - o * tanp],
                    [hw / 2 + o, 0, hr], [-hw / 2 - o, 0, hr]])
    B.poly('buildings', pts, G.quad_uv(A.uv('barn_roof')), out=(0, sy, 1))
    pts2 = pts.copy()
    pts2[:, 2] -= 0.3
    B.poly('buildings', pts2, G.quad_uv(A.uv('stone_dark')), out=(0, -sy * 0.2, -1))
for sx in (-1, 1):
    X0 = sx * hw / 2
    pts = np.array([[X0, -hd / 2, he], [X0, hd / 2, he], [X0, 0, hr]])
    B.poly('buildings', pts, G.rect_uv(A.uv('timber'), [0, 1, 0.5], [1, 1, 0]), out=(sx, 0, 0))
G.box(B, A, 'buildings', 0, 0, hw - 2.4, hd - 2.0, G.ZB, he - 0.8, 'hay', 'hay', faces='nsewt', base=G.BASE, under='hay')
B.set_frame()
# three round bales lying on their sides, each on a hidden foot
for (bx, by, brot) in ((60, -10, 20), (64, -3, -15), (55, -16, 70)):
    B.set_frame(bx, by, brot)
    G.box(B, A, 'buildings', 0, 0, 2.6, 3.0, G.BASE, 1.0, 'hay', None, faces='nsew')
    cyl = mk.cylinder(2.5, 3.4, seg=10, caps=False, z0=-1.7, smooth=True).rotate_x(90).translate(0, 0, 2.3)
    u0, v0, u1, v1 = A.uv('hay')
    ang = (np.arctan2(cyl.v[:, 2] - 2.3, cyl.v[:, 0]) / (2 * np.pi)) % 1.0
    cyl.uv = np.stack([u0 + (u1 - u0) * ang, v0 + (v1 - v0) * (cyl.v[:, 1] + 1.7) / 3.4], 1)
    B.add_mesh('buildings', cyl)
    for sy in (-1, 1):
        d = mk.disc(2.5, seg=10, z=0.0)
        d.rotate_x(-90 * sy).translate(0, sy * 1.7, 2.3)          # the face-up disc turned to face +y / -y
        d.uv = G.rect_uv(A.uv('bale_end'), 0.5 + d.v[:, 0] / 5.0, 0.5 - (d.v[:, 2] - 2.3) / 5.0)
        B.add_mesh('buildings', d)
    B.set_frame()
for k, (tx, ty) in enumerate(((-52, 47), (-43, 55), (-56, 31))):
    G.round_tree(B, A, tx, ty, 15 + 2 * k, 5.0, 'crown', 'trunk', seed=k, seg=7, rings=4, squash=0.9, amp=0.2)

# the paddock: post-and-rail fence with a gate gap toward the yard, horses and cattle
PADDOCK = [(4, -11), (27, -13), (30, -47), (-38, -53), (-44, -15), (-6, -11)]
G.fence(B, A, 'buildings', PADDOCK, 4.2, 'post', 'fence', spacing=11.0)
ANIMALS = [('horse', -30, -26, 25, False), ('horse', -17, -36, -35, True), ('horse', -33, -41, 160, False),
           ('cow', 7, -24, 205, True), ('cow', 15, -36, 65, False), ('cow', -4, -45, 15, True)]
for kind, ax, ay, arot, graze in ANIMALS:
    if kind == 'horse':
        G.quadruped(B, A, 'buildings', ax, ay, arot, 7.0, 'horse', head_cell='horse_dark', leg_cell='horse_dark', kind='horse', graze=graze)
    else:
        G.quadruped(B, A, 'buildings', ax, ay, arot, 7.4, 'cow', head_cell='cow_head', leg_cell='cow_head', kind='cow', graze=graze)

# ---------------------------------------------------------------- the ground sheet: the Fields' strips round the farm
STRIPS = [(-90, 'grain', ('#c9a63e', '#b8933a')), (-75, 'rows', ('#3f7a2e', '#4e8a34')), (-62, 'fallow', ('#6a4d32', None)),
          (-50, 'young', ('#93ad48', '#86a33f')), (-36, 'grain', ('#d1ae44', '#c09c3c')), (-20, 'rows', ('#447f30', '#3a7029')),
          (-8, 'stubble', ('#cdbf86', '#b9a970')), (4, 'grain', ('#c9a63e', '#b8933a')), (18, 'fallow', ('#5f452d', None)),
          (30, 'rows', ('#3f7a2e', '#4e8a34')), (44, 'young', ('#93ad48', '#86a33f')), (57, 'grain', ('#d1ae44', '#c09c3c')),
          (72, 'rows', ('#447f30', '#3a7029'))]
X, Y = G.decal_points(A, 'decal', HALF)
P = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
wav = 1.6 * np.sin(2 * np.pi * X / 180.0 + 0.7) + 0.8 * np.sin(4 * np.pi * X / 180.0 + 2.1)
Yp = (Y + wav + 90.0) % 180.0 - 90.0
edges = [s[0] for s in STRIPS] + [90.0]
fine = tk.fbm(P, 1 / 1.3, 2, 31).reshape(X.shape)
mid = G.tile_noise(X, Y, 1 / 9.0, 2, 32)
rgb = np.zeros(X.shape + (3,))
a = np.zeros(X.shape)
sidx = np.zeros(X.shape, np.int64)
for i, (y0, kind, (c1, c2)) in enumerate(STRIPS):
    y1 = edges[i + 1]
    inside = (Yp >= y0) & (Yp < y1)
    sidx = np.where(Yp >= y0, i, sidx)
    t = (Yp - y0) / (y1 - y0)
    margin = tk.smoothstep(0.0, 0.10, t) * tk.smoothstep(1.0, 0.90, t)
    if kind == 'grain':
        col = C(c1) * (0.82 + 0.3 * fine)[..., None]
        col = lay(col, c2, (np.modf(Yp * 1.1 + 0.4 * mid)[0] < 0.3) * 0.5)
    elif kind == 'stubble':
        col = C(c1) * (0.85 + 0.25 * fine)[..., None]
        col = lay(col, c2, (np.modf(Yp * 0.7)[0] < 0.25) * 0.6)
    elif kind == 'fallow':
        col = C(c1) * (0.8 + 0.3 * fine)[..., None]
        col = col * (1 - 0.22 * (np.modf(Yp * 0.75)[0] < 0.4))[..., None]
    else:
        soil = C('#4b3926') * (0.85 + 0.3 * fine)[..., None]
        on = np.abs(np.modf(Yp / 1.6)[0] - 0.5) < (0.26 if kind == 'rows' else 0.34) + 0.08 * (mid - 0.5)
        plant = np.where((np.floor(X / 2.0) % 2 == 0)[..., None], C(c1), C(c2))
        col = np.where(on[..., None], plant * (0.82 + 0.3 * fine)[..., None], soil)
    rgb = np.where(inside[..., None], col, rgb)
    a = np.where(inside, 0.86 * margin, a)
off = np.array([0.9, -0.6, 0.3, 1.0, -1.0, 0.6, -0.2, 1.0, -0.8, 0.4, 0.95, -0.5, 0.15])[sidx]
rag = 3.0 * (tk.fbm(P, 1 / 3.0, 2, 33).reshape(X.shape) - 0.5)
mx = tk.smoothstep(0, 8.0, (90.0 - np.abs(X)) + 26.0 * off - 6.0 + rag)
my = tk.smoothstep(0, 10.0, (90.0 - np.abs(Y)) + 22.0 * G.edge_profile(X, MASK_SEED + 1) - 5.0 + rag)
a = a * np.minimum(mx, my)
# the farm's hole in the fields (an irregular blob round yard and paddock), the yard, the tracks, the paddock turf
wob = tk.fbm(P, 1 / 9.0, 3, 34).reshape(X.shape) - 0.5
core = np.hypot((X + 6) / 1.05, (Y + 4) / 1.0) - 62.0 + 10.0 * wob
a = a * tk.smoothstep(-2.0, 6.0, core)
yard_d = np.minimum.reduce([np.hypot((X + 8) / 1.6, (Y - 22) / 1.0), np.hypot((X - 45) / 0.8, (Y - 12) / 1.3)])
yard_a = tk.smoothstep(26.0, 16.0, yard_d + 6 * wob) * 0.78
track = np.minimum(G.seg_dist(X, Y, [(-2, 14), (-2, -6), (10, -9), (40, -12), (70, -20), (92, -24)]),
                   G.seg_dist(X, Y, [(-8, 18), (-60, 6), (-92, 0)]))
track_a = tk.smoothstep(2.6, 1.2, track + 0.8 * wob) * 0.82 * tk.smoothstep(0.0, 4.0, core + 30)
gravel = C('#8f8160') * (0.85 + 0.3 * fine)[..., None]
def inside_poly(X, Y, poly):
    poly = np.asarray(poly, np.float64)
    res = np.zeros(X.shape, bool)
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        cross = ((yi > Y) != (yj > Y)) & (X < (xj - xi) * (Y - yi) / (yj - yi + 1e-12) + xi)
        res ^= cross
        j = i
    return res


pad_in = inside_poly(X, Y, PADDOCK).astype(np.float64)
turf = G.mix_rgb(C('#5f6c2c'), C('#5a4630'), tk.smoothstep(0.55, 0.7, tk.fbm(P, 1 / 6.0, 2, 35).reshape(X.shape)))
turf_a = pad_in * 0.55
rgb, a = G.over(turf * (0.85 + 0.3 * fine)[..., None], turf_a, rgb, a)
rgb, a = G.over(gravel, np.maximum(yard_a, track_a), rgb, a)
vis, ao, inside = G.sun_shadow([B.mesh(p) for p in ('buildings', 'glass') if p in B.P], X, Y, 2.5)
shade_a = np.clip(0.50 * (1 - vis) + 0.35 * (1 - ao), 0, 0.6)
rgb, a = G.over(np.broadcast_to(C('#1a200f'), rgb.shape), shade_a, rgb, a)
a = a * tk.smoothstep(HALF, HALF - 5.0, np.maximum(np.abs(X), np.abs(Y)))
A.put('decal', np.concatenate([rgb, a[..., None]], -1))
B.add_mesh('ground', G.square_decal_mesh(HALF, 2.5, A, 'decal', n=16), local=False)

PARTS = [('buildings', 'opaque', {}), ('glass', 'opaque', {'emissive': (0.10, 0.12, 0.13)}), ('ground', 'blend', {})]
NOTES = ('Steppe Farmstead: farmhouse (glass porch), long red barn, open hay barn with hay, 3 round bales, 3 trees, '
         'post-and-rail paddock with 3 horses + 3 cattle, worn yard and tracks; the Open-Sky Fields\' strips (same '
         'pattern, repeating every 180) round the farm with staggered ends. Solids run down to z = -20.')

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'quick'
    if mode == 'stage':
        G.stage(NAME, BATCH)
    elif mode == 'full':
        G.finish(NAME, B, A, PARTS, terrains=('green_mars',), notes=NOTES)
        G.review(NAME, 'green_mars')
    else:
        G.quick(NAME, B, A, PARTS, dist=300)
