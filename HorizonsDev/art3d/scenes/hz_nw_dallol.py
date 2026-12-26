# -*- coding: utf-8 -*-
"""Dallol: a low salt dome crazy-paved with terraced acid pools and mineral crusts in sulphur yellow, acid green,
turquoise, orange and rust, with white salt rims; salt eggs and little chimneys among the pools; a cracked white salt
plain around it and a few eroded brown-red salt pinnacles on its western edge.

One part (opaque, 512 DXT1):
  * a 50 x 50 skirted heightfield: the dome (r about 58, 12 high) is cut into Voronoi cells (76 seeds, big and small
    mixed); each cell is
    a flat pool terrace at the dome's height at its seed (so the pools step down the dome), with a raised salt rim
    along the cell borders. Around it the salt plain (z 1.2, polygon cracks) ends at a ragged edge (r ~ 66) from which the
    ground slopes on down to -34 (c2.toe, in-game fix 2026-11-13: no square plate).
  * small objects: 9 salt eggs and chimneys on the dome, 4 brown-red pinnacles (8-15 high) on the west.
Colours from the brief, saturation pushed: young yellow-green cells in the middle, older orange and rust ones
outside, turquoise water in a third of the pools.
Brief: HorizonsDev/staging/AN/art_AN.tsv (hz_nw_dallol): exaggerate saturation.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import meshkit as mk  # noqa: E402
import nifkit  # noqa: E402
import texkit as tk  # noqa: E402
import _m2_common as c2  # noqa: E402

NAME = 'hz_nw_dallol'
TERRAINS = ['salt_flats', 'desert']
SIZE = 176.0
PLAIN_R = 66.0      # in-game fix 2026-11-13: was 80; the plain now ends well inside the plot so the toe fits
DOME_R = 58.0
DOME_H = 12.0
_S1 = mk.scatter(46, radius=DOME_R + 4, min_dist=12.0, seed=21)
_S2 = mk.scatter(400, radius=DOME_R - 6, min_dist=1.0, seed=22)
_S2 = np.array([p for p in _S2 if np.min(np.linalg.norm(_S1 - p, axis=1)) > 6.0])[:30]
SEEDS = np.vstack([_S1, _S2])            # big and small pools mixed
RNG = np.random.default_rng(5)
KIND = RNG.random(len(SEEDS))          # per cell: which colour family


def dome(X, Y):
    r = np.hypot(X * 1.0, Y * 1.15)
    return DOME_H * np.clip(1 - (r / DOME_R) ** 2, 0, 1) ** 0.7


def cells(X, Y):
    """Index of the nearest seed and the border measure (second nearest - nearest distance)."""
    P = np.stack([np.ravel(X), np.ravel(Y)], 1)
    k = np.empty(len(P), np.int64)
    b = np.empty(len(P))
    for s in range(0, len(P), 50000):                     # in chunks: the bake asks for a million points
        D = np.linalg.norm(P[s:s + 50000, None, :] - SEEDS[None, :, :], axis=2)
        idx = np.argpartition(D, 1, axis=1)[:, :2]
        da = np.take_along_axis(D, idx, 1)
        o = np.argsort(da, axis=1)
        k[s:s + 50000] = np.take_along_axis(idx, o, 1)[:, 0]
        da = np.sort(da, axis=1)
        b[s:s + 50000] = da[:, 1] - da[:, 0]
    return k.reshape(np.shape(X)), b.reshape(np.shape(X))


def heights(X, Y):
    k, border = cells(X, Y)
    dz = dome(SEEDS[:, 0], SEEDS[:, 1])[k]
    terr = np.where(dz > 0.3, dz, 0.0)
    rim = 0.9 * tk.smoothstep(2.0, 0.3, border) * (terr > 0.3)
    H = np.where(dome(X, Y) > 0.05, np.maximum(terr, 0.6) + rim, 0.0)
    # salt plain around the dome, ragged edge
    r = np.hypot(X, Y)
    edge = c2.ragged_radius(X, Y, PLAIN_R, 6, seed=17, lobes=2.6)
    plain = 1.2 * tk.smoothstep(edge, edge - 3, r)
    H = np.maximum(H + 1.2 * (H > 0), plain)
    return np.where(H < 0.6, -4.5, H)


def objects():
    rng = np.random.default_rng(9)
    parts = []
    pts = mk.scatter(9, radius=DOME_R - 10, min_dist=12, seed=33)
    for i, (x, y) in enumerate(pts):
        z = float(heights(np.array([x]), np.array([y]))[0])
        if i % 2:
            e = mk.ellipsoid(2.2, 2.2, 3.4, seg=8, rings=5, z0=z + 2.0)            # salt egg
        else:
            e = mk.column(1.8, 4.5, seg=6, rings=2, taper=0.45, jitter=0.2, seed=70 + i, cap='flat', z0=-1.0)
            e.translate(0, 0, z)                                                   # chimney
        e.translate(x, y, 0)
        parts.append(e.colors((0, 1, 0, 1)))
    for i, (x, y, h) in enumerate(((-66.0, 10.0, 15.0), (-60.0, -8.0, 11.0), (-70.0, -22.0, 8.0), (-56.0, 24.0, 9.0))):
        c = mk.column(4.2, h, seg=7, rings=4, taper=0.55, jitter=0.25, bend=0.05, seed=90 + i, cap='dome', cap_h=0.4, z0=-2.0)
        c.translate(x, y, 0)
        parts.append(c.colors((0, 0, 1, 1)))
    return mk.merge(parts)


def shader(S):
    P, N, C = S['P'], S['N'], S['C']
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    nz = N[:, 2]
    k, border = cells(x, y)
    kind = KIND[k]
    rr = np.hypot(SEEDS[k, 0], SEEDS[k, 1]) / DOME_R
    # families: young (sulphur yellow, acid green, turquoise water) in the middle, old (orange, rust) outside
    young = np.array([tk.C('#f0d83a'), tk.C('#a6d64a'), tk.C('#4fc8a0'), tk.C('#ece4b8'), tk.C('#e8d040')])
    old = np.array([tk.C('#e07a24'), tk.C('#a8501e'), tk.C('#d2a038'), tk.C('#e6dcc4'), tk.C('#b86a2a')])
    j = np.minimum((kind * 5).astype(int), 4)
    use_old = (kind * 0.5 + rr * 0.8) > 0.95
    cell = np.where(use_old[:, None], old[j], young[j])
    # within a cell: concentric crust rings and knobbly texture, darker water centres
    n = tk.fbm(P, 1 / 1.8, 3, 7)
    cell = cell * (0.82 + 0.3 * n)[:, None]
    cell = tk.mix(cell, cell * 0.65 + tk.C('#2a8a7a') * 0.35, tk.smoothstep(4.0, 7.0, border) * (j == 2) * 0.6)
    # white salt rims along the borders, white-grey plain with polygon cracks
    col = tk.mix(cell, tk.C('#f6f4ea'), tk.smoothstep(2.0, 0.7, border + 0.6 * (tk.fbm(P, 1 / 2.0, 2, 8) - 0.5)))
    on_dome = dome(x, y) > 0.05
    plain = tk.mix(np.tile(tk.C('#dcd6c8'), (len(P), 1)), tk.C('#ece8de'), tk.fbm(P, 1 / 9.0, 2, 3))
    q = tk.ridged(P * np.array([1.0, 1.0, 0.0]), 1 / 7.0, 1, 51)
    plain = tk.mix(plain, tk.C('#a49c8c'), tk.smoothstep(0.9, 0.97, q) * 0.7)
    # review 2026-11-13 (r6-3d): the salt plain's outer 16 units fade to a dusty tan between the four allowed grounds
    # (salt flats 199/195/188, desert 159/101/23, barren 58/47/32, badland 108/92/69) instead of ending in bright cream,
    # which read as a hard white plate on desert, barren and badland
    edge_r = c2.ragged_radius(x, y, PLAIN_R, 6, seed=17, lobes=2.6)
    plain = tk.mix(plain, tk.C('#9a8a70'), tk.smoothstep(edge_r - 16, edge_r - 2, np.hypot(x, y)) * 0.75)
    col = np.where(on_dome[:, None], col, plain)
    col = tk.mix(col, tk.C('#b8aa94'), tk.smoothstep(1.8, 0.3, z) * 0.5)                 # neutral foot
    # objects: salt eggs / chimneys (white-yellow, orange tops), pinnacles (brown-red, banded)
    obj = C[:, 1] > 0.5
    eg = tk.mix(np.tile(tk.C('#f2eedc'), (len(P), 1)), tk.C('#e8b83a'), tk.smoothstep(0.3, 0.9, nz) * 0.7)
    col = np.where(obj[:, None], eg, col)
    pin = C[:, 2] > 0.5
    pc = tk.mix(np.tile(tk.C('#98583a'), (len(P), 1)), tk.C('#c08a64'), 0.5 + 0.5 * np.sin(z * 1.6))
    col = np.where(pin[:, None], pc * (0.85 + 0.25 * tk.fbm(P, 1 / 2.0, 2, 4))[:, None], col)
    ao = PROBE.ao(P, N, radius=14, dirs=8, steps=6, strength=0.6)
    col = col * (0.72 + 0.28 * ao)[:, None]
    return np.clip(col, 0, 1)


def build():
    global PROBE
    X, Y = mk.field(50, 50, SIZE)
    # in-game fix 2026-11-13: off the landmark the ground slopes on down below the game's ground (no square plate)
    g = mk.heightfield(c2.toe(X, Y, heights(X, Y)), SIZE, skirt=4.5, uv=False).crease_normals(55)
    g.c = np.tile([0.0, 0.0, 0.0, 1.0], (g.nvert, 1))
    m = mk.merge([g, objects()])
    m = mk.box_unwrap(m, texels=512, pad_px=2)
    PROBE = tk.HeightProbe(m, res=256)
    img = tk.bake(m, 512, shader, ss=2)
    m.c = None
    print(mk.budget(m), '| charts %d, %.2f texels per unit' % (m.charts, m.texel_density))
    notes = [
        'Exaggerated: saturation (sulphur #f0d83a, acid green #a6d64a, orange #e07a24 straight from the brief, pushed) and the size of the pools (cells 6-15 units, about 4-10 px at game zoom), which makes the dome read as a mosaic.',
        'Compromised: the pools are flat Voronoi terraces with painted rims (the grid is too coarse for real micro-terraces); the salt eggs and chimneys are a few pixels at game zoom; no steam (it would be one more blended part for little gain).',
        'Only the game can tell: whether a 12-unit mound reads at all on salt flats under the terrain lightmap, and how the white plain ring sits on desert sand (in the previewer it looks like a salt crust, which is right).',
    ]
    return c2.finish(NAME, [nifkit.Part('dallol', m, NAME + '.dds')], {NAME + '.dds': (img, 'dxt1')},
                     TERRAINS, refs=('pamukkale', 'uluru'), notes=notes,
                     btn=dict(terrain='salt_flats', pitch=55, zoom=1.45, target_z=0.2))


if __name__ == '__main__':
    build()
