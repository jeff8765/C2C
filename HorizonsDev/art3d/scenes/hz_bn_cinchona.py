# -*- coding: utf-8 -*-
"""Cinchona (map resource, round 7 batch TR): two young cinchona trees and a rack of drying bark quills.

* Trees (58 and 50 high): reddish-brown bark; the taller one stripped on its south (camera) side between z 4 and 26,
  showing the pale orange inner wood. Crowns: rosettes of large glossy dark-green oval leaves (single-surface blades,
  double-sided part) with red midribs, around small dark clumps that keep the crown from looking see-through, and
  pink flower clusters on top of each rosette.
* Rack (front, south-east): four posts and two rails, seven curled rust-red bark quills lying across - the signature
  colour as a bright patch facing the camera.
* Ground (RULE, HILL resource): trunks and posts run straight down to z -36; nothing else touches the ground.
Parts: 'wood' (opaque) and 'leaves' (opaque, double-sided), one 256 DXT1 atlas.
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
import _r7_mod_a_common as ca  # noqa: E402

NAME = 'hz_bn_cinchona'
SINK = -36.0
TRUNK, CLUMP, FLOWER, POST, QUILL, LEAF = 0.10, 0.25, 0.35, 0.45, 0.55, 0.75
TREES = [(-22, 10, 58, 3.0, 0, True), (18, 26, 50, 2.6, 1, False)]
RACK = (18.0, -24.0)


def tree(x, y, h, r, seed, stripped):
    rng = np.random.default_rng(seed + 21)
    lean = rng.uniform(0, 2 * np.pi)
    zs = np.array([SINK, 0.0, h * 0.3, h * 0.6, h * 0.82])
    bend = 3.0 * (np.clip(zs, 0, h) / h) ** 2
    pts = np.stack([x + bend * math.cos(lean), y + bend * math.sin(lean), zs], 1)
    rad = r * np.array([1.0, 1.0, 0.8, 0.6, 0.4])
    tr = ca.trunk(pts, rad, seg=7)
    ca.tag(tr, TRUNK, 0.5 if stripped else 0.0)
    parts = [tr]
    leaves = []
    nb = 5
    a0 = rng.uniform(0, 360)
    tips = []
    for k in range(nb):
        zb = h * (0.48 + 0.3 * k / (nb - 1))
        a = math.radians(a0 + 137.5 * k)
        L = h * rng.uniform(0.38, 0.45) * (1 - 0.3 * k / nb)
        tt = np.interp(zb, zs, np.arange(len(zs)))
        base = np.array([np.interp(tt, np.arange(len(zs)), pts[:, 0]), np.interp(tt, np.arange(len(zs)), pts[:, 1]), zb])
        end = base + [L * math.cos(a), L * math.sin(a), L * 0.35]
        parts.append(ca.tag(ca.trunk([base, (base + end) / 2 + [0, 0, 1], end], [r * 0.3, r * 0.2, r * 0.12], seg=4), TRUNK))
        tips.append(end)
    tips.append(pts[-1] + [0, 0, 2.0])
    for j, c in enumerate(tips):
        s = rng.uniform(0.9, 1.1)
        cl = ca.lumpy(8.0 * s, 8.0 * s, 5.0 * s, 1.2, seed=seed * 40 + j, seg=7, rings=4, scale=1 / 3.0)
        cl.translate(*(c + [0, 0, -1.0]))
        parts.append(ca.tag(cl, CLUMP))
        lv = ca.crown_of_leaves(c, 5.0 * s, 9, 15.0 * s, 7.6 * s, seed=seed * 40 + j, up=0.5, droop=0.22, shape='oval', seg=3)
        leaves.append(ca.set_kind(lv, LEAF))
        fl = ca.lumpy(3.6 * s, 3.6 * s, 2.8 * s, 0.7, seed=seed * 40 + j + 7, seg=6, rings=3, scale=1 / 1.2)
        fl.translate(*(c + [rng.uniform(-1.5, 1.5), rng.uniform(-1.5, 1.5), 4.2 * s]))
        parts.append(ca.tag(fl, FLOWER))
    return parts, leaves


def rack():
    cx, cy = RACK
    parts = []
    hx, hy, hz = 16.0, 8.0, 9.0
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = ca.trunk([[cx + sx * hx, cy + sy * hy, SINK], [cx + sx * hx, cy + sy * hy, 0], [cx + sx * hx, cy + sy * hy, hz + 1.0]],
                         [0.9, 0.9, 0.8], seg=4)
            parts.append(ca.tag(p, POST))
    for sy in (-1, 1):
        rail = ca.trunk([[cx - hx - 2, cy + sy * hy, hz], [cx + hx + 2, cy + sy * hy, hz]], [0.75, 0.75], seg=4)
        parts.append(ca.tag(rail, POST))
    rng = np.random.default_rng(9)
    for i in range(9):
        x = cx - hx + 2 + i * (2 * hx - 4) / 8.0 + rng.uniform(-0.6, 0.6)
        L = rng.uniform(19, 22)
        y0 = cy - L / 2 + rng.uniform(-1, 1)
        q = ca.trunk([[x, y0, hz + 2.0], [x + rng.uniform(-1, 1), y0 + L / 2, hz + 2.3], [x + rng.uniform(-1.5, 1.5), y0 + L, hz + 2.0]],
                     [2.0, 2.2, 1.9], seg=5)
        parts.append(ca.tag(q, QUILL, i / 10.0))
    return parts


def build_mesh():
    solid, leaves = [], []
    for t in TREES:
        s, l = tree(*t)
        solid += s
        leaves += l
    solid += rack()
    ca.assert_sunk([('trunk', p) for p in solid if abs(p.c[0, 0] - TRUNK) < 0.01 and p.v[:, 2].min() < -5], -34.0, NAME)
    ca.assert_sunk([('post', p) for p in solid if abs(p.c[0, 0] - POST) < 0.01 and p.v[:, 2].min() < -5], -34.0, NAME)
    return mk.merge(solid + leaves)


def shader(S):
    P, N, C = S['P'], S['N'], S['C']
    K = len(P)
    kind, idx, lat = C[:, 0], C[:, 1], C[:, 2]
    n1 = tk.fbm(P, 1 / 5.0, 3, 17)
    bark = tk.mix(np.tile(tk.C('#6e3424'), (K, 1)), tk.C('#8e4a30'), tk.smoothstep(0.4, 0.7, tk.fbm(P * [1, 1, 0.2], 1 / 1.5, 2, 18)))
    strip = (idx > 0.25) * tk.smoothstep(1, 4, P[:, 2]) * tk.smoothstep(30, 26, P[:, 2]) * tk.smoothstep(-0.2, 0.2, -N[:, 1])
    bark = tk.mix(bark, tk.C('#e8a060'), strip * (0.8 + 0.2 * n1))
    clump = tk.mix(np.tile(tk.C('#163f1e'), (K, 1)), tk.C('#24552a'), n1)
    leaf = tk.mix(np.tile(tk.C('#1f5e2c'), (K, 1)), tk.C('#2f7a3a'), n1)
    leaf = tk.mix(leaf, tk.C('#5fa868'), tk.smoothstep(0.55, 0.95, N[:, 2]) * 0.45)            # glossy sheen
    leaf = tk.mix(leaf, tk.C('#b0302a'), tk.smoothstep(0.14, 0.04, lat) * tk.smoothstep(0.02, 0.12, C[:, 1]) * 0.85)
    leaf = tk.mix(leaf, tk.C('#6a2a24'), tk.smoothstep(0.8, 1.0, lat) * 0.5)                   # red-tinged rims
    flower = tk.mix(np.tile(tk.C('#f28cb4'), (K, 1)), tk.C('#ffd0e0'), tk.smoothstep(0.55, 0.7, tk.fbm(P, 1 / 1.0, 2, 19)))
    post = tk.mix(np.tile(tk.C('#6a5a44'), (K, 1)), tk.C('#8a7a5e'), n1)
    quill = tk.mix(np.tile(tk.C('#b4502a'), (K, 1)), tk.C('#d06a38'), tk.fbm(P, 1 / 2.0, 2, 20))
    quill = tk.mix(quill, tk.C('#6a2c1a'), tk.smoothstep(0.62, 0.72, tk.fbm(P * [1, 0.3, 1], 1 / 1.0, 2, 21)) * 0.6)
    col = bark
    for k, c in ((CLUMP, clump), (FLOWER, flower), (POST, post), (QUILL, quill), (LEAF, leaf)):
        col = tk.mix(col, c, ca.is_kind(C, k, 0.04))
    ao = PROBE.ao(P, N, radius=16, dirs=8, steps=6, strength=0.8)
    lift = np.where((np.abs(kind - QUILL) < 0.04) | (np.abs(kind - FLOWER) < 0.04), 0.8, 0.55)
    col = col * (lift + (1 - lift) * ao)[:, None]
    return np.clip(col, 0, 1)


def build():
    global PROBE
    m = build_mesh()
    m = mk.box_unwrap(m, texels=256, pad_px=2)
    PROBE = tk.HeightProbe(m, res=256)
    img = tk.bake(m, 256, shader, ss=2)
    print(mk.budget(m), '| charts %d, %.2f texels per unit' % (m.charts, m.texel_density))
    wood = ca.split(m, [TRUNK, CLUMP, FLOWER, POST, QUILL])
    leaves = ca.split(m, [LEAF])
    wood.c = None
    leaves.c = None
    parts = [nifkit.Part('wood', wood, NAME + '.dds', kind='opaque'),
             nifkit.Part('leaves', leaves, NAME + '.dds', kind='opaque', double_sided=True)]
    return landmark.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1')},
                           terrain=['grassland', 'lush', 'muddy', 'plains'], refs=())


if __name__ == '__main__':
    build()
    print('END-OF-JOB')
