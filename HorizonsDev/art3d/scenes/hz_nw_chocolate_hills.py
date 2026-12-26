# -*- coding: utf-8 -*-
"""Chocolate Hills: a field of near-identical rounded haystack hills, brown-topped, on green paddies
(brief: staging/AN/art_AN.tsv).

Part 'hills' (opaque, 512 atlas): 18-20 haystack hills (stacked rings, smooth), about 22 units across and 18-25 high,
spread evenly (Poisson disc) over the plot; a few coconut palms between them (atlas swatch strip).
Part 'fields' (blended decal, 256 DXT5): a patchwork of bright rice paddies and dark forest patches between the
hills, half transparent and fading out ragged, so it sits on grassland and lush alike.
Exaggerated: the evenness of spacing and the brown-on-green contrast (dry-season colours).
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
import _m1_common as cm  # noqa: E402

NAME = 'hz_nw_chocolate_hills'
TERRAINS = ['grassland', 'lush']


def layout():
    pts = mk.scatter(22, rect=(-72, 72, -72, 72), min_dist=29.0, seed=6,
                     inside=lambda x, y: (abs(x) ** 3 + abs(y) ** 3) ** (1 / 3.0) < 74)
    rng = np.random.default_rng(7)
    R = rng.uniform(10.0, 12.5, len(pts))
    H = R * rng.uniform(1.75, 2.15, len(pts))
    return pts, R, H


def hill(i, x, y, R, H):
    rng = np.random.default_rng(60 + i)
    n = 12
    a = 2 * np.pi * (np.arange(n) + rng.uniform(-0.1, 0.1, n)) / n
    rr = 1 + 0.05 * rng.uniform(-1, 1, n)
    ol = np.stack([np.cos(a) * rr, np.sin(a) * rr], 1)
    prof = [(-0.18, 1.18), (0.0, 1.0), (0.2, 0.92), (0.42, 0.8), (0.62, 0.65), (0.8, 0.47), (0.92, 0.28)]
    levels = [(z * H, s * R) for z, s in prof]
    levels[0] = (-4.0, 1.18 * R)
    return cm.stack(ol, levels, x, y, top='dome', top_h=0.08 * H, top_r=0.6)


def palms(pts, R):
    rng = np.random.default_rng(15)
    cand = mk.scatter(80, rect=(-80, 80, -80, 80), min_dist=7.0, seed=16)
    keep = []
    for p in cand:
        gap = np.hypot(*(pts - p).T) - R
        if gap.min() > 4.0 and len(keep) < 14:
            keep.append(p)
    out = []
    for x, y in keep:
        h = rng.uniform(7, 10)
        lean = rng.uniform(-8, 8)
        trunk = mk.cylinder(0.4, h, seg=4, caps=False).rotate_x(lean).translate(x, y, -0.5)
        crown = mk.ellipsoid(2.8, 2.8, 1.0, seg=6, rings=2, z0=h - 0.8).rotate_x(lean).translate(x, y, -0.5)
        out += [trunk, crown]
    return mk.merge(out).smooth_normals()


def shader(S):
    P, N = S['P'], S['N']
    z = P[:, 2]
    rel = np.clip(z / 22.0, 0, 1)
    # dry-season grass: olive-green at the foot, chocolate brown over the shoulders, tan on the crowns
    col = tk.ramp(rel + 0.12 * (tk.fbm(P, 1 / 8.0, 2, 3) - 0.5), [(0.0, '#6c7a36'), (0.22, '#7a6a36'),
                                                                     (0.42, '#77502c'), (0.75, '#7e5430'),
                                                                     (1.0, '#a07446')])
    col = col * (0.88 + 0.22 * tk.fbm(P, 1 / 2.5, 2, 9))[:, None]
    col = tk.mix(col, tk.C('#5a6a2c'), tk.smoothstep(2.5, -1.0, z) * 0.8)
    ao = PROBE.ao(P, N, radius=16, dirs=10, steps=8, strength=0.8)
    return np.clip(col * (0.6 + 0.4 * ao)[:, None], 0, 1)


def fields_texture(pts, R, res=256, size=176.0):
    P = cm.decal_points(res, size)
    # paddies: a warped grid of plots, each its own shade of bright green (some flooded, some ripening)
    wx = P[:, 0] + 6 * (tk.fbm(P, 1 / 30.0, 2, 4) - 0.5)
    wy = P[:, 1] + 6 * (tk.fbm(P, 1 / 30.0, 2, 5) - 0.5)
    cell = np.floor(wx / 13.0) * 31 + np.floor(wy / 9.0) * 17
    shade = (np.sin(cell * 12.9898) * 43758.5453) % 1.0
    col = tk.ramp(shade, [(0.0, '#5a8a2a'), (0.4, '#72a034'), (0.7, '#649a3c'), (0.85, '#86a03a'), (1.0, '#6a9446')])
    bund = (np.abs((wx / 13.0) % 1.0 - 0.5) > 0.46) | (np.abs((wy / 9.0) % 1.0 - 0.5) > 0.45)
    col[bund] = col[bund] * 0.86
    # dark forest patches
    forest = tk.smoothstep(0.58, 0.66, tk.fbm(P, 1 / 22.0, 3, 8))
    col = tk.mix(col, tk.C('#2c5224'), forest)
    # hollows at the hill feet: shadowy olive
    d = np.min(np.hypot(P[:, None, 0] - pts[None, :, 0], P[:, None, 1] - pts[None, :, 1]) - R[None, :], axis=1)
    col = tk.mix(col, tk.C('#56682c'), tk.smoothstep(6, 0, d) * 0.6)
    a = cm.ragged_alpha(P, 48, 84, seed=3, wobble=0.28) * 0.65
    a = a * np.clip((88 - np.abs(P[:, 0])) / 8, 0, 1) * np.clip((88 - np.abs(P[:, 1])) / 8, 0, 1)
    return np.concatenate([col, a[:, None]], 1).reshape(res, res, 4)


def build():
    global PROBE
    pts, R, H = layout()
    m = mk.merge([hill(i, x, y, r, h) for i, ((x, y), r, h) in enumerate(zip(pts, R, H))])
    trees = palms(pts, R)
    m = cm.reserve_strip(mk.box_unwrap(m, texels=512, pad_px=3))
    stats = (m.charts, m.texel_density)
    PROBE = tk.HeightProbe(m, res=256)
    img = tk.bake(m, 512, shader, ss=2)
    img = cm.paint_strip(img, [(0.02, 0.4, '#7a6a50', '#3f7a2c')])
    m = mk.merge([m, cm.strip_uv(trees, 0.02, 0.4, along='normal')])
    deck = cm.ground_decal(176.0, n=12, z=2.0)
    print(mk.budget([m, deck]), '| charts %d, %.2f texels per unit' % stats, '| hills %d' % len(pts))
    parts = [nifkit.Part('hills', m, NAME + '.dds', kind='opaque'),
             nifkit.Part('fields', deck, NAME + '_fields.dds', kind='blend')]
    tex = {NAME + '.dds': (img, 'dxt1'), NAME + '_fields.dds': (fields_texture(pts, R), 'dxt5')}
    return landmark.finish(NAME, parts, tex, terrain=TERRAINS, refs=['everest', 'uluru'])


if __name__ == '__main__':
    build()
