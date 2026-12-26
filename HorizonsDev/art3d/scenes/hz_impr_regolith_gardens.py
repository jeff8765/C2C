# -*- coding: utf-8 -*-
"""Regolith Gardens (batch WT, IMPROVEMENT_HZ_REGOLITH_GARDENS) - tile improvement on FLAT green Moon.

Row brief (art_WT.tsv): a patchwork of small rectangular garden beds of dark soil inside grey lunar ground, low stone
walls, a compost shed and irrigation pipes; one plot; grey surroundings must blend into the green terrain; soft
blended ground, no plot-sized plate.

What stands on the plot: four garden enclosures, each turned a little differently, with low walls of grey regolith
blocks (gaps for gates) round about forty small beds - dark compost-mixed soil with rows of bright green, dark green,
yellow-green and red-leaved vegetables, a few bare - laid out as a patchwork; a stone compost shed with a corrugated
roof and three dark compost heaps; a small water tank on legs and irrigation pipes on short posts along the beds.
The ground is one soft blended sheet of grey regolith (raked, with the walls' and the shed's shadows) whose ragged,
lobed outline fades softly into the green terrain - no square. The beds are flat blended patches above it (crisp
rows, a soft edge), as the Township's gardens (raised beds showed as crates on low ground). Every solid runs on down
to z = -20; walls stand 1.7 units above the sheet. Budget: about 1,500 triangles, one 512 x 512 DXT5 texture (the
grey sheet, 2 texels per unit, and the bed swatches).

    python scenes\\hz_impr_regolith_gardens.py [quick|full|stage]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r8_gfx_improvements_common as G  # noqa: E402
from _r8_gfx_improvements_common import C  # noqa: E402
import texkit as tk  # noqa: E402

NAME = 'hz_impr_regolith_gardens'
BATCH = 'WT'
R_DECAL = 84.0

A = G.Atlas(512)
A.add('decal', 0, 0, 384, 384, pad=4)
A.grid(['bed_green', 'bed_dark', 'bed_yellow', 'bed_red', 'bed_bare', 'bed_mixed'], 384, 0, 2, 64)
A.grid(['wall', 'wall_top', 'shed_wall', 'shed_end', 'shed_roof', 'compost', 'tank', 'pipe', 'stone', 'stone_dark',
        'fascia', 'post'], 0, 384, 6, 64)
A.grid(['tank_roof', 'steel'], 384, 384, 2, 64)
A.paint('bed_green', G.p_plot([('#5fbf3a', '#4fae32')], 1, rows_per_bed=4, row_w=0.30))
A.paint('bed_dark', G.p_plot([('#2f7a3a', '#3a8a44')], 2, rows_per_bed=3, row_w=0.32))
A.paint('bed_yellow', G.p_plot([('#a9c24a', '#98b23f')], 3, rows_per_bed=5, row_w=0.26))
A.paint('bed_red', G.p_plot([('#8e3a52', '#5f9a3a')], 4, rows_per_bed=4, row_w=0.30))
A.paint('bed_bare', G.p_plot([(None, None)], 5))
A.paint('bed_mixed', G.p_plot([('#5fbf3a', '#8e3a52')], 6, rows_per_bed=3, row_w=0.30))
A.paint('wall', G.p_stone('#9a9893', '#6e6c67', rows=3, cols=5, seed=7))
A.paint('wall_top', G.p_flat('#a8a6a1', 0.06, 8))
A.paint('shed_wall', G.p_stone('#8f8d88', '#66645f', rows=6, cols=4, seed=9))
A.paint('shed_end', G.p_stone('#8f8d88', '#66645f', rows=6, cols=4, seed=10))
A.paint('shed_roof', G.p_corrugated('#5b6266', 11, ribs=14))
A.paint('compost', G.p_flat('#3a2c1f', 0.14, 12, 0.5))
A.paint('tank', G.p_corrugated('#c9ccce', 13, ribs=20))
A.paint('pipe', G.p_flat('#9aa2a4', 0.05, 14))
A.paint('stone', G.p_stone('#8f8d88', '#66645f'))
A.paint('stone_dark', G.p_flat('#3b3833', 0.05, 15))
A.paint('fascia', G.p_flat('#d8d6d0', 0.03, 16))
A.paint('post', G.p_flat('#6e6c67', 0.06, 17))
A.paint('tank_roof', G.p_flat('#7e8588', 0.06, 18))
A.paint('steel', G.p_flat('#5b6064', 0.06, 19))

B = G.Builder()
TOP = 4.2                      # wall tops (the sheet is at 2.5: 1.7 units of wall show)

# ---------------------------------------------------------------- enclosures: (cx, cy, rot, w, d, bed cols, bed rows, gate side)
ENCL = [(-33, 26, 3, 44, 38, 3, 4, 's'), (24, 31, -4, 46, 36, 4, 3, 'w'), (-29, -24, -2, 40, 34, 3, 3, 'e'),
        (23, -22, 5, 34, 30, 2, 2, 'n')]
KINDS = ['bed_green', 'bed_dark', 'bed_yellow', 'bed_red', 'bed_mixed', 'bed_green', 'bed_bare', 'bed_dark']
beds = []
walls = []
k = 0
for (cx, cy, rot, w, d, nc, nr, gate) in ENCL:
    a = math.radians(rot)
    ca_, sa_ = math.cos(a), math.sin(a)

    def to_w(lx, ly):
        return cx + lx * ca_ - ly * sa_, cy + lx * sa_ + ly * ca_
    # beds: a grid inside the walls, 3-unit paths between them
    bw, bd = (w - 6 - 3 * (nc - 1)) / nc, (d - 6 - 3 * (nr - 1)) / nr
    for i in range(nc):
        for j in range(nr):
            lx = -w / 2 + 3 + bw / 2 + i * (bw + 3)
            ly = -d / 2 + 3 + bd / 2 + j * (bd + 3)
            x, y = to_w(lx, ly)
            beds.append((x, y, rot + (90 if (i + j) % 3 == 2 else 0), bw if (i + j) % 3 != 2 else bd,
                         bd if (i + j) % 3 != 2 else bw, KINDS[(k * 5 + i * 3 + j) % len(KINDS)]))
            k += 1
    # walls: four sides, a gate gap of 6 units in the middle of the gate side
    B.set_frame(cx, cy, rot)
    for side, (p, q, o) in {'s': ((-w / 2, -d / 2), (w / 2, -d / 2), (0, -1)), 'e': ((w / 2, -d / 2), (w / 2, d / 2), (1, 0)),
                            'n': ((w / 2, d / 2), (-w / 2, d / 2), (0, 1)), 'w': ((-w / 2, d / 2), (-w / 2, -d / 2), (-1, 0))}.items():
        p, q = np.array(p), np.array(q)
        L = np.linalg.norm(q - p)
        t = (q - p) / L
        segs = [(0.0, L)] if side != gate else [(0.0, L / 2 - 3.0), (L / 2 + 3.0, L)]
        for s0, s1 in segs:
            c = p + t * (s0 + s1) / 2
            ang = math.degrees(math.atan2(t[1], t[0]))
            B.set_frame(*to_w(c[0], c[1]), rot + ang)
            G.box(B, A, 'buildings', 0, 0, s1 - s0 + 1.0, 1.0, G.ZB, TOP, 'wall', 'wall_top', faces='nsewt', base=G.BASE, under='wall')
            B.set_frame()
            walls.append((to_w(c[0], c[1]), s1 - s0, rot + ang))
    B.set_frame()

# ---------------------------------------------------------------- compost shed and heaps, water tank, pipes
G.house(B, A, 52, -50, 8, 13.0, 8.5, 5.0, 8.6, ('shed_wall', 'shed_end'), 'shed_roof', porch=None, chimney=None,
        stone='stone')
B.set_frame()
for i, (hx, hy, hr) in enumerate(((38, -56, 3.2), (32, -52, 2.7), (40, -48, 2.4))):
    B.set_frame(hx, hy, 0)
    B.add_mesh('buildings', G.lumpy(hr * 1.3, hr, hr * 1.9, -1.4, 7, 4, A, 'compost', amp=0.18, seed=i))
    B.set_frame()
G.tank_tower(B, A, 58, -26, r=3.2, z_tank=6.5, h_tank=5.0, legs=2.2)
# pipes from the tank along the two eastern enclosures, on short posts (above the sheet)
PIPES = [[(54, -24, 7.0), (44, -10, 3.4), (2, -8, 3.4), (2, 12, 3.4)], [(44, -10, 3.4), (51, 6, 3.4), (51, 46, 3.4)]]
for run in PIPES:
    pts = [np.array(p, np.float64) for p in run]
    for p0, p1 in zip(pts[:-1], pts[1:]):
        dvec = p1 - p0
        L = np.linalg.norm(dvec)
        t = dvec / L
        nrm = np.cross(t, [0, 0, 1.0])
        nrm /= max(np.linalg.norm(nrm), 1e-9)
        up = np.cross(nrm, t)
        r_ = 0.42
        ring0 = [p0 + r_ * (math.cos(k_ * math.pi / 2) * nrm + math.sin(k_ * math.pi / 2) * up) for k_ in range(4)]
        ring1 = [p1 + r_ * (math.cos(k_ * math.pi / 2) * nrm + math.sin(k_ * math.pi / 2) * up) for k_ in range(4)]
        for k_ in range(4):
            kn = (k_ + 1) % 4
            quad = np.array([ring0[k_], ring0[kn], ring1[kn], ring1[k_]])
            B.poly('buildings', quad, G.quad_uv(A.uv('pipe')), out=quad.mean(0) - (p0 + p1) / 2, local=False)
        n = int(L // 12)
        for i in range(1, n + 1):
            q = p0 + dvec * i / (n + 1)
            G.post(B, A, 'buildings', q[0], q[1], q[2] - 0.3, 0.22, 'post', seg=4)

# ---------------------------------------------------------------- the grey regolith sheet
X, Y = G.decal_points(A, 'decal', R_DECAL)
P = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
R, TH = np.hypot(X, Y), np.arctan2(Y, X)
Pn = np.stack([np.cos(TH).ravel() * 1.5, np.sin(TH).ravel() * 1.5, np.zeros(X.size)], 1)
Rp = 70.0 + 13.0 * (2 * tk.fbm(Pn, 1.0, 3, 31).reshape(X.shape) - 1)
wob = tk.fbm(P, 1 / 6.0, 3, 32).reshape(X.shape) - 0.5
pres = tk.smoothstep(Rp, Rp - 18.0, R + 6.0 * wob)
grey = G.mix_rgb(C('#8d8c88'), C('#a3a29d'), tk.fbm(P, 1 / 4.0, 3, 33).reshape(X.shape))
grey = grey * (0.88 + 0.24 * tk.fbm(P, 1 / 0.9, 2, 34).reshape(X.shape))[..., None]
rake = np.abs(np.modf((X * 0.8 + Y * 0.6) / 2.0)[0] - 0.5) < 0.1
grey = np.where(rake[..., None], grey * 0.93, grey)
a = pres * (0.80 + 0.12 * tk.fbm(P, 1 / 10.0, 2, 35).reshape(X.shape))
rgb = grey
vis, ao, inside = G.sun_shadow([B.mesh('buildings')], X, Y, 2.5)
shade_a = np.clip(0.50 * (1 - vis) + 0.35 * (1 - ao), 0, 0.6)
rgb, a = G.over(np.broadcast_to(C('#2a2a26'), rgb.shape), shade_a, rgb, a)
a = a * tk.smoothstep(R_DECAL - 1, R_DECAL - 8, R)
A.put('decal', np.concatenate([rgb, a[..., None]], -1))
B.add_mesh('ground', G.decal_mesh(R_DECAL, 2.5, A, 'decal', rings=7, seg=48), local=False)
for (x, y, rot, w, d, sw) in beds:                       # the beds above the sheet, in the same blended part
    G.flat_patch(B, A, 'ground', x, y, rot, w, d, sw, z=2.7)

PARTS = [('buildings', 'opaque', {}), ('ground', 'blend', {})]
NOTES = ('Regolith Gardens: 4 walled enclosures (grey regolith-block walls with gates) holding ~40 flat blended beds '
         '(green, dark green, yellow-green, red-leaved, bare), stone compost shed + 3 compost heaps, water tank on legs '
         'and irrigation pipes on posts; grey raked regolith sheet with a lobed soft outline. Solids run down to -20.')

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'quick'
    if mode == 'stage':
        G.stage(NAME, BATCH)
    elif mode == 'full':
        G.finish(NAME, B, A, PARTS, terrains=('green_moon',), notes=NOTES)
        G.review(NAME, 'green_moon')
    else:
        G.quick(NAME, B, A, PARTS, terrain='green_moon', dist=300)
