# -*- coding: utf-8 -*-
"""Lapis lazuli (map resource BONUS_HZ_LAPIS_LAZULI; brief: staging/TR/art_TR.tsv row hz_bn_lapis_lazuli).

A weathered pale grey outcrop split open: the tall back block shows a broad broken face of deep royal blue (gold
pyrite flecks, white calcite veins) leaning back toward the camera (south); the low front block that broke away
shows blue on its broken top; blue chunks lie on the grey scree apron at their foot and a small pick leans on the
outcrop. Silhouette: a tall, angular, split block (the other three stones of this set are a low pale spoil cone with
a windlass, a round brown hump with green bubbles, a rounded granite tor with silver plates).
Hill resource: every flank slopes out under the ground to z = -34. One opaque part, one 256 texture (DXT1).
"""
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
import _r7_mod_c_common as cc  # noqa: E402

NAME = 'hz_bn_lapis_lazuli'
TERRAINS = ['rocky', 'jagged', 'barren', 'badland', 'scrub', 'desert']
S = cc.SINK
T_ROCK, T_FACE, T_APRON, T_CHUNK, T_WOOD, T_IRON = 0.1, 0.2, 0.3, 0.4, 0.5, 0.6


def build_mesh():
    # back block: tall, angular; its south side planed into the blue face
    # v2: taller, narrower top, fewer and sharper facets (v1 read as a squat round hat)
    back = cc.body(74, 40, [(S, 16, 0), (-12, 8, 1.0), (-2, 3, 1.5), (8, 0, 2.0), (24, -2.5, 2.0), (38, -7, 1.5)],
                   cy=10, n=9, power=1.5, noise=0.2, freq=2.5, seed=11, top='dome', top_h=3.0, top_r=0.4, rfreq=1 / 12.0)
    back, sel = cc.cut_face(back, -7.0, 0.36, depth_noise=1.2, seed=3)
    back = back.crease_normals(30.0)
    face = back.v[:, 1] <= (-7.0 + 0.36 * back.v[:, 2] + 1.6)
    back.c = np.tile([T_ROCK, 0, 0, 1.0], (back.nvert, 1))
    back.c[face, 0] = T_FACE
    # front block that broke away: low, its broken top blue
    front = cc.body(34, 18, [(S, 12, 0), (-6, 4, 1.0), (2, 1, 1.0), (9, -1.5, 1.0)], cx=-14, cy=-27, n=9, power=1.6,
                    noise=0.16, seed=5, top='dome', top_h=1.2, top_r=0.5)
    front.rotate_z(0)
    front = front.crease_normals(40.0)
    front.c = np.tile([T_ROCK, 0, 0, 1.0], (front.nvert, 1))
    front.c[(front.n[:, 2] > 0.55) & (front.v[:, 2] > 6.5), 0] = T_FACE
    # scree apron under both, sloping to -34 on every side
    # v2: a ragged scree heap, not a regular oval brim
    apron = cc.body(96, 76, [(S, 14, 0), (-10, 6, 1.5), (-1, 1, 2.5), (2, -9, 3.0)], cy=-6, n=20, power=1.6,
                    noise=0.28, freq=4.5, seed=21, top='dome', top_h=1.5, top_r=0.55)
    apron = cc.tag(apron.crease_normals(60.0), T_APRON)
    probe = tk.HeightProbe(mk.merge([apron, back, front]), res=128)
    # blue chunks on the apron in front and to the sides
    rng = np.random.default_rng(7)
    chunks = []
    for i, (x, y, r) in enumerate([(12, -30, 5.5), (24, -22, 4.2), (-34, -18, 4.6), (2, -38, 3.6), (32, -32, 3.4),
                                   (-28, -34, 3.2), (-40, -4, 3.0)]):
        c = cc.chunk(r, 100 + i, squash=0.7)
        c.rotate_x(rng.uniform(-25, 25))
        chunks.append(c.translate(x, y, cc.on(probe, x, y, 0.25 * r)))
    chunks = cc.tag(mk.merge(chunks), T_CHUNK)
    # the pick leaning on the back block's east shoulder
    foot = np.array([27.0, -18.0, 0.0])
    foot[2] = cc.on(probe, foot[0], foot[1], 6.0)
    top = np.array([21.0, 1.0, 24.0])
    handle = cc.tag(cc.limb(foot, top, 1.0, 0.85, seg=5), T_WOOD)
    ax = np.cross(top - foot, [0, 0, 1.0])
    ax = ax / np.linalg.norm(ax)
    up = (top - foot) / np.linalg.norm(top - foot)
    hc = top - up * 1.0
    head = cc.tube([hc - ax * 7.5 - up * 2.2, hc - ax * 3.5 - up * 0.3, hc, hc + ax * 3.5 - up * 0.3, hc + ax * 7.5 - up * 2.2],
                   [0.25, 1.0, 1.25, 1.0, 0.25], seg=5, cap=True)
    head = cc.tag(head, T_IRON)
    return mk.merge([back, front, apron, chunks, handle, head])


def shader(Sm):
    P, N, C = Sm['P'], Sm['N'], Sm['C']
    t = C[:, 0]
    K = len(P)
    ao = PROBE.ao(P, N, radius=26, dirs=10, steps=8, strength=0.9)
    n1 = tk.fbm(P, 1 / 10.0, 3, 1)
    # pale grey weathered rock: streaks, lichen
    rock = tk.mix(np.tile(tk.C('#a9a7a0'), (K, 1)), tk.C('#c4c1b8'), tk.smoothstep(0.35, 0.7, n1))
    rock = tk.mix(rock, tk.C('#7d7a72'), tk.smoothstep(0.55, 0.75, tk.fbm(P * [1, 1, 0.15], 1 / 4.0, 3, 9)) * 0.6)
    rock = tk.mix(rock, tk.C('#8c8f6a'), tk.smoothstep(0.62, 0.8, tk.fbm(P, 1 / 3.0, 2, 19)) * 0.5)
    # lapis: ultramarine, gold flecks, white calcite veins, a grey rind at the edge of the face
    lap = tk.mix(np.tile(tk.C('#1c3aa8'), (K, 1)), tk.C('#2f5be0'), tk.smoothstep(0.3, 0.75, tk.fbm(P, 1 / 6.0, 3, 4)))
    lap = tk.mix(lap, tk.C('#142a7a'), tk.smoothstep(0.6, 0.8, tk.fbm(P, 1 / 3.0, 2, 8)) * 0.6)
    lap = tk.mix(lap, tk.C('#d8dde6'), cc.veins(P, 1 / 14.0, 0.035, 12, (1, 1, 2.2)) * 0.85)
    lap = tk.mix(lap, tk.C('#f2cf4a'), cc.speck(P, 1 / 1.6, 0.86, 31))
    # v2: the face is found per texel (vertex tags blur across the few big triangles of the block's flanks)
    blk = C[:, 0] < 0.25
    face = blk & (P[:, 1] <= -7.0 + 0.36 * P[:, 2] + 3.0) & (N[:, 1] < -0.35)
    face |= blk & (P[:, 1] < -18) & (N[:, 2] > 0.55) & (P[:, 2] > 6.0)
    # on the big face: a ragged grey rind round the seam
    seam = tk.smoothstep(1.5, 4.5, P[:, 2] + 2 * (tk.fbm(P, 1 / 7.0, 2, 2) - 0.5) * 3) * \
        tk.smoothstep(39.0, 35.0, P[:, 2] + 3 * (tk.fbm(P, 1 / 7.0, 2, 6) - 0.5))
    seam = np.where(P[:, 1] > -18, seam, 1.0)              # the front block's broken top is all blue
    col = rock.copy()
    col[face] = tk.mix(rock[face], lap[face], seam[face])
    ch = cc.is_tag(C, T_CHUNK)
    col[ch] = tk.mix(lap[ch], tk.C('#9c9a92'), tk.smoothstep(0.62, 0.75, tk.fbm(P[ch], 1 / 2.5, 2, 44)) * 0.7)
    # scree apron: grey-brown gravel with blue crumbs near the face
    ap = cc.is_tag(C, T_APRON)
    g = tk.mix(np.tile(tk.C('#736e65'), (K, 1)), tk.C('#8e887c'), tk.noise3(P, 1 / 1.8, 5))
    g = tk.mix(g, tk.C('#6c675e'), cc.speck(P, 1 / 2.2, 0.8, 15) * 0.7)
    crumbs = cc.speck(P, 1 / 2.0, 0.82, 77) * tk.smoothstep(40, 18, np.hypot(P[:, 0] - 0, P[:, 1] + 18))
    g = tk.mix(g, tk.C('#2448c0'), crumbs)
    col[ap] = g[ap]
    col[cc.is_tag(C, T_WOOD)] = tk.mix(np.tile(tk.C('#8a6a44'), (K, 1)), tk.C('#6b4f30'), n1)[cc.is_tag(C, T_WOOD)]
    col[cc.is_tag(C, T_IRON)] = tk.C('#4a4a4e')
    blue = face | ch
    lo = np.where(blue, 0.78, 0.5)
    return np.clip(col * (lo + (1 - lo) * ao)[:, None], 0, 1)


def build():
    global PROBE
    m = build_mesh()
    m = mk.drop_sunk(m, -33.9)
    m = mk.box_unwrap(m, texels=256, pad_px=2)
    PROBE = tk.HeightProbe(m, res=200)
    img = tk.bake(m, 256, shader, ss=2)
    m.c = None
    print(mk.budget(m), '| charts %d, %.2f texels per unit' % (m.charts, m.texel_density))
    parts = [nifkit.Part('lapis', m, NAME + '.dds', kind='opaque')]
    landmark.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1')}, terrain=TERRAINS, refs=())
    if '--nocheck' not in sys.argv:
        cc.checks(NAME, 'rocky', ['jagged', 'desert'])


if __name__ == '__main__':
    build()
