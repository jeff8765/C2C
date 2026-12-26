# -*- coding: utf-8 -*-
"""Bungle Bungle Range (Purnululu): a tight cluster of beehive domes banded orange and charcoal
(brief: staging/AN/art_AN.tsv).

Part 'domes' (opaque, 512 atlas): 13 beehive domes (stacked rings: steep sides, rounded tops, roughly as tall as wide)
packed so their feet touch and leave narrow dark crevices, plus a few Livistona fan palms and white-trunked gums in
the gorges (small meshes in the atlas's swatch strip). The bands are horizontal strata, continuous from dome to dome,
wavy, each about a tenth of the tallest dome's height: orange (iron oxide) on charcoal (cyanobacteria).
Part 'sand' (blended decal, 256 DXT5): red-orange sand with spinifex tussocks around the cluster, fading out ragged
into scrub, plains or barren ground.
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

NAME = 'hz_nw_bungle_bungle'
TERRAINS = ['scrub', 'plains', 'barren']
BAND = 4.4


def layout():
    pts = mk.scatter(14, radius=60, min_dist=21.0, seed=12)
    rng = np.random.default_rng(13)
    d = np.linalg.norm(pts[:, None, :] - pts[None, :, :], axis=2) + np.eye(len(pts)) * 1e9
    nn = d.min(1)
    R = np.clip(nn * 0.64, 10.0, 22.0)                       # feet touch: narrow crevices between the domes
    r = np.hypot(pts[:, 0], pts[:, 1])
    H = 2 * R * rng.uniform(0.9, 1.15, len(pts)) * (1.2 - 0.3 * r / 70)
    H = np.minimum(H, 46.0)
    return pts, R, H


def dome(i, x, y, R, H):
    rng = np.random.default_rng(40 + i)
    n = 14
    a = 2 * np.pi * (np.arange(n) + rng.uniform(-0.15, 0.15, n)) / n
    rr = 1 + 0.07 * rng.uniform(-1, 1, n)
    ol = np.stack([np.cos(a) * rr, np.sin(a) * rr * rng.uniform(0.85, 1.0)], 1)
    prof = [(-0.12, 1.06), (0.0, 1.0), (0.22, 0.99), (0.45, 0.93), (0.64, 0.82), (0.8, 0.64), (0.91, 0.42), (0.97, 0.22)]
    levels = [(z * H, s * R) for z, s in prof]
    levels[0] = (-4.0, 1.06 * R)
    return cm.stack(ol, levels, x, y, top='dome', top_h=0.03 * H + 0.6, top_r=0.5)


def palms(pts, R):
    """Fan palms and white gums in the gaps between domes (tufts on short trunks)."""
    rng = np.random.default_rng(5)
    cand = mk.scatter(60, radius=78, min_dist=6.0, seed=21)
    keep = []
    for p in cand:
        gap = np.hypot(*(pts - p).T) - R
        if 1.0 < gap.min() < 6.0 and len(keep) < 12:
            keep.append(p)
    keep = np.array(keep).reshape(-1, 2)
    tufts = []
    for k, (x, y) in enumerate(keep):
        h = rng.uniform(4.5, 7.0)
        trunk = mk.cylinder(0.45, h, seg=4, caps=False).translate(x, y, -0.5)
        crown = mk.ellipsoid(2.2, 2.2, 1.6, seg=6, rings=3, z0=h).translate(x, y, -0.5)
        tufts += [trunk, crown]
    return mk.merge(tufts).smooth_normals()


def shader(S):
    P, N = S['P'], S['N']
    z = P[:, 2]
    wav = z + 1.1 * np.sin(P[:, 0] / 7.0 + P[:, 1] / 11.0) + 1.6 * (tk.fbm(P, 1 / 16.0, 2, 3) - 0.5) * 2
    ph = (wav / BAND) % 1.0
    dark = tk.smoothstep(0.52, 0.6, ph) * tk.smoothstep(1.0, 0.92, ph)            # charcoal bands, slightly thinner
    orange = tk.mix(np.tile(tk.C('#d7702f'), (len(P), 1)), tk.C('#e08a3c'), tk.fbm(P, 1 / 6.0, 2, 4))
    charcoal = tk.mix(np.tile(tk.C('#3c3836'), (len(P), 1)), tk.C('#55504a'), tk.fbm(P, 1 / 4.0, 2, 5))
    col = tk.mix(orange, charcoal, dark)
    col = col * (0.88 + 0.2 * tk.fbm(P * np.array([1, 1, 0.3]), 1 / 2.0, 2, 9))[:, None]
    # rounded tops weather to plain orange; the very foot is dusted with sand
    top = tk.smoothstep(0.75, 0.95, N[:, 2])
    col = tk.mix(col, tk.C('#cf7a40'), top * 0.6)
    col = tk.mix(col, tk.C('#b3643a'), tk.smoothstep(3.0, -1.0, z) * 0.8)
    ao = PROBE.ao(P, N, radius=18, dirs=10, steps=8, strength=1.0)
    return np.clip(col * (0.45 + 0.55 * ao)[:, None], 0, 1)


def sand_texture(pts, R, res=256, size=176.0):
    P = cm.decal_points(res, size)
    n = tk.fbm(P, 1 / 18.0, 4, 3)
    col = tk.mix(np.tile(tk.C('#b4602f'), (len(P), 1)), tk.C('#c8783e'), tk.smoothstep(0.3, 0.75, n))
    spin = tk.noise3(P, 1 / 1.6, 61) * (0.6 + 0.6 * tk.fbm(P, 1 / 20.0, 2, 62))
    col = tk.mix(col, tk.C('#aaa066'), tk.smoothstep(0.6, 0.7, spin) * 0.8)                     # spinifex
    # a white sandy creek bed winding along the south of the cluster
    cw = np.abs(P[:, 1] + 62 - 9 * np.sin(P[:, 0] / 17.0) - 4 * (tk.fbm(P, 1 / 12.0, 2, 9) - 0.5))
    creek = tk.smoothstep(3.2, 1.2, cw + 2.0 * (tk.fbm(P, 1 / 4.0, 2, 8) - 0.5))
    col = tk.mix(col, tk.C('#d6c29c'), creek * 0.65)
    # alpha: around the cluster, ragged, fading to a brown between scrub, plains and barren
    d = np.min(np.hypot(P[:, None, 0] - pts[None, :, 0], P[:, None, 1] - pts[None, :, 1]) - R[None, :], axis=1)
    d = d + (tk.fbm(P, 1 / 10.0, 3, 77) - 0.5) * 16
    a = tk.smoothstep(26, 4, d) * 0.92
    a = a * np.clip((88 - np.abs(P[:, 0])) / 10, 0, 1) * np.clip((88 - np.abs(P[:, 1])) / 10, 0, 1)
    col = tk.mix(col, tk.C('#6e5638'), (1 - tk.smoothstep(0.2, 0.85, a)) * 0.6)
    return np.concatenate([col, a[:, None]], 1).reshape(res, res, 4)


def build():
    global PROBE
    pts, R, H = layout()
    m = mk.merge([dome(i, x, y, r, h) for i, ((x, y), r, h) in enumerate(zip(pts, R, H))]).crease_normals(55.0)
    trees = palms(pts, R)
    m = cm.reserve_strip(mk.box_unwrap(m, texels=512, pad_px=3))
    stats = (m.charts, m.texel_density)
    PROBE = tk.HeightProbe(m, res=256)
    img = tk.bake(m, 512, shader, ss=2)
    img = cm.paint_strip(img, [(0.02, 0.4, '#d8d2c0', '#4f7a34')])          # pale trunks -> green crowns
    m = mk.merge([m, cm.strip_uv(trees, 0.02, 0.4, along='normal')])
    deck = cm.ground_decal(176.0, n=12, z=2.5)
    print(mk.budget([m, deck]), '| charts %d, %.2f texels per unit' % stats, '| domes %d, tallest %.0f' % (len(H), H.max()))
    parts = [nifkit.Part('domes', m, NAME + '.dds', kind='opaque'),
             nifkit.Part('sand', deck, NAME + '_sand.dds', kind='blend')]
    tex = {NAME + '.dds': (img, 'dxt1'), NAME + '_sand.dds': (sand_texture(pts, R), 'dxt5')}
    return landmark.finish(NAME, parts, tex, terrain=TERRAINS, refs=['everest', 'uluru'])


if __name__ == '__main__':
    build()
