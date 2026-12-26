# -*- coding: utf-8 -*-
"""roads_sheet - all versions of a cover of Mars or the Moon that carry a road on one picture, read from the FINISHED files in out_v2, over the road piece that
the engine draws itself (another random path of the same shape: nothing of it may show). Order as in the game run `art_look.sh RUN worlds`, pictures A_*.

    python roads_sheet.py OUT.png COVER path|maglev TERRAIN [columns] [pixels per plot] [i/n = part of the versions]
    python roads_sheet.py C:/tmp/a.png roofed_vales path LUNAR_REGOLITH 9 205 1/2          SHEET_DIR=folder reads the models from there"""
import os
import sys
import time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, 'scenes_v2')]
import numpy as np
import glview
import hz_ft_soft_roads as S
import hz_ft_venus_roads as V
import k_inlay as ki
import k_road
import meshkit as mk
import nifkit
import texkit as tk

t0 = time.time()
a = sys.argv[1:]
if len(a) < 4:
    sys.exit(__doc__)
out, cover, kind, terr = a[:4]
cover = 'hz_ft_' + cover
cols = int(a[4]) if len(a) > 4 else 8
px = float(a[5]) if len(a) > 5 else 200
i, n = [int(x) for x in a[6].split('/')] if len(a) > 6 else (1, 1)
d = os.environ.get('SHEET_DIR') or S.out(S.world_of(cover))
R = V.roads(kind)
R.geometry(R.sets[0])
view = glview.View()
tex, shapes = {}, []


def kind_of(p):
    z = None if p['zflags'] in (None, 0xF) else p['zflags']
    for k, (al, th, zf) in nifkit.KINDS.items():
        if k not in ('crop', 'under_nt') and (al, zf) == (p['alpha_flags'], z) and (al is None or p['alpha_threshold'] == th or k in ('cutout_nb', 'under_cut')):
            return k
    raise KeyError((p['alpha_flags'], p['zflags'], p['alpha_threshold']))


def add(P, x, y):
    for p in P:
        if p.texture not in tex:
            tex[p.texture] = (np.asarray(tk.load_dds(os.path.join(d, p.texture)), np.float32) / 255, 'dxt5')
        p.v = p.v + np.array([x, y, 0.0])
    shapes.extend(view.parts(P, {p.texture: tex[p.texture] for p in P}))


todo = [v for v in V.versions() if v[0] == kind]
todo = todo[(len(todo) * (i - 1)) // n:(len(todo) * i) // n]
STEP = 236.0
rows = (len(todo) + cols - 1) // cols
rng = np.random.default_rng(3)
most = 0
for k, (_, arms, look) in enumerate(todo):                 # the engine's roads first, all of them
    if arms in R.piece:
        add(R.parts(arms, 3.0, fn=V.ROAD_TEX[kind], pick=int(rng.integers(12)), kind='under_cut'), (k % cols) * STEP, -(k // cols) * STEP)
for k, (_, arms, look) in enumerate(todo):
    P = []
    for s in nifkit.load(os.path.join(d, V.file_name(cover, kind, arms, look) + '.nif'))['shapes']:
        p = s['props']
        P.append(nifkit.Part(s['name'], mk.Mesh(s['v'] + np.array([0.0, 0.0, ki.LIFT]), s['f'], s['uv'], s['n'], s['c']), p['textures']['base'][0],
                             kind=kind_of(p), double_sided=p['draw_mode'] == 3, threshold=p['alpha_threshold'] if p['alpha_flags'] is not None else None))
    most = max(most, sum(len(p.f) for p in P))
    add(P, (k % cols) * STEP, -(k // cols) * STEP)
W, H = int(cols * STEP / 180 * px), int((rows * STEP + 40) / 180 * px * 0.86)
im = view.draw(shapes, terr, W, H, px, target=((cols - 1) * STEP / 2, -(rows - 1) * STEP / 2, 2), relief=0.3, drop=0.0).convert('RGB')
im.save(out)
print(out, im.size, len(todo), 'versions, most triangles', most, '%.0f s' % (time.time() - t0))
