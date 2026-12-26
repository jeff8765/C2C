# -*- coding: utf-8 -*-
"""Alabaster - map resource model, round 7 (brief: staging/TR/art_TR.tsv, hz_bn_alabaster).

A low outcrop of weathered grey-buff rock with a small open quarry cut into its south face (the side the camera sees):
three neat steps of creamy white, honey-veined stone with crisp straight edges, a squared block lying on the quarry
floor and a second block on a dark wooden sledge in front. Stands on plains, scrub, desert and rocky, flat or hills:
the grey rock frames the cream cut on the warm grounds, the cream reads on the grey rocky ground.
The heightfield runs on a grid with PAIRED lines at every cut (crisp vertical faces with straight top edges); outside
the outcrop it slopes down to -34 on every side (hills).

Part 'alabaster' (opaque, one 256 DXT1 atlas; the bottom 32 rows are a swatch strip for the blocks and the sledge).
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import landmark  # noqa: E402
import meshkit as mk  # noqa: E402
import nifkit  # noqa: E402
import texkit as tk  # noqa: E402
import _r7_mod_d_common as cm  # noqa: E402

NAME = 'hz_bn_alabaster'
TERRAINS = ['plains', 'scrub', 'desert', 'rocky']

QX0, QX1 = -28.0, 22.0                    # quarry walls (west, east)
# review 1: three shallow steps read as a drawer front - now a floor and three benches, the outcrop flatter and rougher
STEPS = [(-17.0, 1.2), (-8.5, 7.5), (0.0, 13.8), (8.5, 20.0)]   # (north edge y of the bench, bench height)


def natural(X, Y):
    th = np.arctan2(Y, X)
    e = 1.0 / np.sqrt(np.cos(th) ** 2 / 1.0 + np.sin(th) ** 2 / 0.88 ** 2)
    # review 2: still a smooth grey helmet - a lumpier outline, stronger relief and bedded ledges (terraces) of rock
    R = 46.0 * e * cm.outline_r(th, 23, 0.17)
    rn = np.hypot(X, Y) / R
    P = tk.p3(X, Y)
    bump = (tk.fbm(P, 1 / 14.0, 3, 9).reshape(np.shape(X)) - 0.5) * 14.0 + (tk.ridged(P, 1 / 16.0, 2, 4).reshape(np.shape(X)) - 0.3) * 7.0
    z = 24.0 * np.clip(1 - rn ** 3.0, 0, 1) ** 0.6 + bump * np.clip(1.15 - rn, 0, 1)
    z = np.where(z > 2.0, mk.terrace(z, 6.0, 0.55), z)
    return cm.sink(z, rn, 1.0, 80.0)                  # review 1: 55 -> 80, the rim reached only -20 (hill hang 9.9)


def level(Y):
    """Bench height for the quarry box by y (south to north); +inf north of the last cut (natural rock)."""
    out = np.full(np.shape(Y), np.inf)
    for y_edge, h in reversed(STEPS):
        out = np.where(Y < y_edge, h, out)
    return out


def in_box(X):
    return (X > QX0) & (X < QX1)


def height(X, Y):
    n = natural(X, Y)
    return np.where(in_box(X), np.minimum(n, level(Y)), n)


def blocks_and_sledge():
    props = []

    def block(sx, sy, sz, x, y, z0, rot, foot=True):
        zb = -20.0 if foot else z0
        b = mk.box(sx, sy, sz + (z0 - zb), z0=zb)
        b.rotate_z(rot)
        b.translate(x, y, 0)
        t = 0.5 + 0.5 * b.n[:, 2]
        cm.strip_uv(b, 0.02, 0.30, t)
        return b

    props.append(block(11.0, 8.0, 7.5, -18.0, -26.0, 1.2, 9.0))         # on the quarry floor (hidden foot)
    # the sledge: two runners, three cross planks, a block on top. Review 1: it stood on the open ground in front and
    # its runners' hidden feet showed as dark stilts where the ground falls away - now it rests on the quarry floor
    sx, sy, srot = 5.0, -28.0, 82.0
    sledge = []
    for dx in (-4.6, 4.6):
        r = mk.box(1.7, 22.0, 2.0, z0=0.4)                               # runner: 0.4 .. 2.4, on the floor (1.2)
        r.translate(dx, 0, 0)
        sledge.append(r)
    for dy in (-7.0, 0.0, 7.0):
        p = mk.box(12.4, 3.0, 1.1, z0=2.4)
        p.translate(0, dy, 0)
        sledge.append(p)
    tip = mk.box(11.0, 1.6, 2.6, z0=1.0)                                 # the curled front bar
    tip.translate(0, -11.5, 0)
    sledge.append(tip)
    for s in sledge:
        s.rotate_z(srot)
        s.translate(sx, sy, 0)
        cm.strip_uv(s, 0.34, 0.46, 0.5 + 0.5 * s.n[:, 2])
    props += sledge
    props.append(block(10.0, 9.0, 6.5, sx, sy + 0.5, 3.5, srot + 4.0, foot=False))
    return props


def build_mesh():
    xs = cm.axis(-84, 84, 32, cuts=[QX0, QX1])
    ys = cm.axis(-80, 80, 30, cuts=[s[0] for s in STEPS])
    m = cm.grid_mesh(xs, ys, height)
    m = mk.drop_sunk(m, z=-33.9)
    return m, blocks_and_sledge()


ROCK = '#857560'                   # review 1: warmer and darker than the grey (blended into rocky ground)
ROCK_D = '#4f4538'
CREAM = '#f0e8d6'
HONEY = '#d6b16e'


def shader(S):
    P, N = S['P'], S['N']
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    nat = natural(x, y)
    cut = (in_box(x) & (z < nat - 0.6)) | (in_box(x) & (np.abs(N[:, 2]) < 0.5) & (z < nat + 0.5) & (y < STEPS[-1][0] + 1.0))
    # weathered outcrop: grey-buff, dark lichen and cracks, darker toward the foot
    n1 = tk.fbm(P, 1 / 6.0, 3, 21)
    rock = tk.mix(np.tile(tk.C(ROCK), (len(P), 1)), tk.C('#9c8a6c'), tk.smoothstep(0.45, 0.7, tk.fbm(P, 1 / 14.0, 3, 3)) * 0.7)
    rock = tk.mix(rock, tk.C(ROCK_D), tk.smoothstep(0.52, 0.66, tk.fbm(P, 1 / 3.0, 3, 7)) * 0.85)
    rock = tk.mix(rock, tk.C('#3e362c'), tk.smoothstep(0.7, 0.3, N[:, 2]) * 0.45)       # ledge faces darker than tops
    rock = tk.mix(rock, tk.C('#4c463e'), tk.smoothstep(0.78, 0.9, tk.ridged(P, 1 / 10.0, 2, 5)) * 0.7)
    rock = tk.mix(rock, tk.C('#6b5f4e'), tk.smoothstep(3.0, -8.0, z))
    rock = rock * (0.9 + 0.2 * n1)[:, None]
    # the cut stone: cream with wavy honey veins and faint horizontal tool lines; the benches a little dustier
    vein = np.sin(z * 0.9 + 4.0 * tk.fbm(P, 1 / 14.0, 3, 11) * 2.0)
    stone = tk.mix(np.tile(tk.C(CREAM), (len(P), 1)), tk.C(HONEY), tk.smoothstep(0.55, 0.95, vein) * 0.75)
    stone = tk.mix(stone, tk.C('#fbf7ee'), tk.smoothstep(0.62, 0.8, tk.fbm(P, 1 / 5.0, 2, 13)) * 0.5)
    tool = 0.5 + 0.5 * np.sin(z * 4.2)
    stone = stone * (0.97 + 0.04 * tool)[:, None]
    # review 1: benches and faces were the same cream - the faces now honey-toned (the stone's translucent depth), the
    # benches bright, so every step shows at game zoom
    face = tk.mix(stone, tk.C('#cfa868'), 0.42)
    bench = tk.mix(stone, tk.C('#fbf8f0'), 0.45)
    stone = np.where((N[:, 2] > 0.6)[:, None], bench, face)
    col = np.where(cut[:, None], stone, rock)
    ao = PROBE.ao(P, N, radius=18, dirs=10, steps=7, strength=0.85)
    shade = 0.62 + 0.38 * ao
    return np.clip(col * shade[:, None], 0, 1)


SWATCHES = [
    (0.02, 0.30, [(0.0, '#b9a27a'), (0.5, '#e8dbbf'), (1.0, '#f7f1e3')]),      # blocks: underside .. sides .. top
    (0.34, 0.46, [(0.0, '#2c1f15'), (0.5, '#4a3424'), (1.0, '#6a4c33')]),      # sledge wood
]


def build():
    global PROBE
    m, props = build_mesh()
    m = m.crease_normals(48.0)
    m = mk.box_unwrap(m, texels=256, pad_px=2)
    cm.squeeze(m)
    PROBE = tk.HeightProbe(mk.merge([m] + props), res=192)
    img = tk.bake(m, 256, shader, ss=2, pad=4)
    cm.paint_strip(img, SWATCHES)
    out = mk.merge([m] + props)
    out.c = None
    print(mk.budget([out]), '| charts %d, %.2f texels per unit' % (m.charts, m.texel_density))
    parts = [nifkit.Part('alabaster', out, NAME + '.dds', kind='opaque')]
    d = landmark.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1')}, terrain=TERRAINS, refs=[])
    cm.check_sheet(NAME, TERRAINS)
    cm.hill_check(NAME)
    return d


if __name__ == '__main__':
    build()
