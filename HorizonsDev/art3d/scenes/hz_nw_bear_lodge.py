# -*- coding: utf-8 -*-
"""Bear Lodge (Devils Tower, Mato Tipila): a fluted columnar stump of phonolite on a low wooded hill
(brief: staging/AN/art_AN.tsv).

Part 'tower' (opaque, one 512 atlas): the tower is one fluted ring (30 columns = 60 vertices around, ridges and
grooves, flat-shaded so every column catches the sun differently) flaring out at its foot into the boulder apron and
narrowing a little to a flat, gently domed grassy top whose edge is broken (columns of uneven height); the hill is a
lofted cone whose foot sinks below the terrain; ponderosa pines are low-poly cones on the hill's flanks; a few fallen
column blocks lie in the apron. Exaggerated: height (about 1.7 x the base width; real about 1:1) and the grooves.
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

NAME = 'hz_nw_bear_lodge'
TERRAINS = ['plains', 'grassland']
NCOL = 30
TOP = 98.0
R = 24.0            # radius of the tower above the flare
HILL = 20.0         # hill top (where the apron meets the tower)


def tower():
    rng = np.random.default_rng(5)
    k = np.arange(2 * NCOL)
    th = np.pi * k / NCOL + rng.uniform(-0.04, 0.04, 2 * NCOL)
    col_r = np.repeat(rng.uniform(0.97, 1.04, NCOL), 2)               # some columns stand proud
    rad = np.where(k % 2 == 0, 1.0, 0.915) * col_r
    ol = np.stack([np.cos(th) * rad, np.sin(th) * rad * 0.94], 1) * R
    levels = [(HILL - 8, 1.6), (HILL - 3, 1.4), (HILL + 1, 1.2), (HILL + 6, 1.08), (HILL + 13, 1.02),
              (52, 0.99), (64, 0.96), (78, 0.92), (90, 0.88), (TOP - 1.5, 0.86), (TOP, 0.855)]
    dz = np.repeat(-rng.choice([0, 0, 0, 0.8, 1.6, 2.6], NCOL), 2) + 0.0
    m = cm.stack(ol, levels, 0, 6, top='dome', top_h=2.5, top_r=0.55, top_dz=dz,
                 shift=lambda z: (0.06 * (z - HILL), 0.0))
    return m


def hill():
    ol = cm.blob(156, 146, n=44, power=2.0, noise=0.12, seed=3, freq=4.0)
    prof = [(-4.5, 0.0, 2.0), (-1, -5, 3.0), (3, -12, 4.0), (8, -21, 4.0), (13, -31, 3.5), (18, -40, 2.5),
            (HILL + 1, -48, 1.0)]
    return cm.loft(ol, prof, 0, 2, seed=4, rfreq=1 / 10.0, top='dome', top_h=0.5, top_r=0.4)


def pines(probe):
    """Ponderosa pines on the hill flanks: a dense dark ring, thinning outward; none on the apron."""
    rng = np.random.default_rng(8)

    def ring_ok(x, y):
        r = np.hypot(x, (y - 2) / 0.95)
        return 33 < r < 64 and rng.random() < np.clip((70 - r) / 22, 0.15, 1)
    pts = mk.scatter(110, radius=68, min_dist=5.2, seed=7, inside=ring_ok)
    sc = rng.uniform(0.8, 1.3, len(pts))
    trees = mk.instance(cm.pine(11.0, 3.2, seg=5, tiers=2), cm.place_on(probe, pts, -0.5), scales=sc,
                        angles=rng.uniform(0, 360, len(pts)))
    return trees.crease_normals(70.0)


def build_mesh():
    t = cm.tag(tower(), 1, 0, 0).crease_normals(30.0)       # flat-ish facets: the columns read
    h = cm.tag(hill(), 0, 1, 0).crease_normals(60.0)
    probe = tk.HeightProbe(h, res=200)
    rng = np.random.default_rng(9)
    # fallen column blocks in the apron
    blocks = []
    for i in range(14):
        a = rng.uniform(0, 2 * np.pi)
        r = rng.uniform(R * 1.45, R * 1.9)
        x, y = r * np.cos(a) + 2, r * np.sin(a) + 6
        b = mk.cylinder(1.7, rng.uniform(3, 6), seg=5, smooth=False).rotate_y(rng.uniform(60, 90)).rotate_z(np.degrees(a) + rng.uniform(-40, 40))
        z = probe.height(np.array([x]), np.array([y]))[0]
        blocks.append(b.translate(x, y, z - 0.6))
    blocks = cm.tag(mk.merge(blocks), 1, 0, 0)
    return mk.merge([t, h, blocks]), pines(probe)


def shader(S):
    P, N, C = S['P'], S['N'], S['C']
    z = P[:, 2]
    rock_w, hill_w = C[:, 0], C[:, 1]
    # --- tower: grey-buff columns, dark joints at the grooves, rust and lichen streaks
    ang = np.arctan2(P[:, 1] - 6, P[:, 0] - 0.06 * (z - HILL))
    groove = np.abs(np.cos(ang * NCOL))                     # 1 on ridges and grooves... use the facet normal instead
    radial = (N[:, 0] * np.cos(ang) + N[:, 1] * np.sin(ang))
    joint = tk.smoothstep(0.82, 0.55, radial) * (N[:, 2] < 0.5)
    streak = tk.fbm(P * np.array([1.0, 1.0, 0.07]), 1 / 2.0, 3, 9)
    rock = tk.mix(np.tile(tk.C('#bcae90'), (len(P), 1)), tk.C('#d2c3a2'), tk.smoothstep(0.3, 0.7, tk.fbm(P, 1 / 8.0, 2, 3)))
    rock = tk.mix(rock, tk.C('#96704a'), tk.smoothstep(0.55, 0.78, streak) * 0.65)                  # rust
    rock = tk.mix(rock, tk.C('#7c8462'), tk.smoothstep(0.6, 0.8, tk.fbm(P * [1, 1, 0.2], 1 / 3.0, 2, 19)) * 0.55)  # lichen
    rock = tk.mix(rock, tk.C('#5a5448'), joint * 0.75)
    rock = rock * (0.9 + 0.15 * np.sin(z * 0.9 + 2 * groove))[:, None] ** 0.3
    top = (N[:, 2] > 0.55) & (z > TOP - 6)
    rock[top] = tk.mix(rock[top], tk.C('#767a46'), 0.8)                                          # grassy top
    apron = (z < HILL + 6) & (N[:, 2] > 0.3)
    rock[apron] = tk.mix(rock[apron], tk.C('#8f887a'), 0.5)
    # --- hill: boulder apron (grey) -> red-brown slope under pines -> prairie gold -> neutral olive at the foot
    r = np.hypot(P[:, 0], P[:, 1] - 2)
    rub = tk.fbm(P, 1 / 2.0, 3, 41)
    # foot: olive between plains (125 105 39) and grassland (100 109 20), then prairie gold, the red Spearfish slope
    hl = tk.ramp(z, [(-3, '#6c6824'), (1.5, '#76702e'), (5, '#8a7840'), (8, '#94583a'), (16, '#8f5636'),
                     (20, '#8a7e6c'), (HILL + 2, '#9a9282')])
    hl = hl * (0.8 + 0.35 * rub)[:, None]
    under = tk.smoothstep(5, 8, z) * tk.smoothstep(21, 17, z)
    hl = tk.mix(hl, tk.C('#33482c'), under * tk.smoothstep(0.42, 0.58, tk.fbm(P, 1 / 4.0, 2, 13)) * 0.75)
    col = rock * rock_w[:, None] + hl * hill_w[:, None]
    ao = PROBE.ao(P, N, radius=22, dirs=10, steps=8, strength=0.85)
    return np.clip(col * (0.55 + 0.45 * ao)[:, None], 0, 1)


def build():
    global PROBE
    m, trees = build_mesh()
    m = cm.reserve_strip(mk.box_unwrap(m, texels=512, pad_px=3))
    stats = (m.charts, m.texel_density)
    PROBE = tk.HeightProbe(mk.merge([m, trees]), res=256)
    img = tk.bake(m, 512, shader, ss=2)
    img = cm.paint_strip(img, [(0.02, 0.5, '#1f3420', '#4a6a40')])
    m.c = None
    # rim fix 2026-11-13 (M3, r6-3d's recipe): the base's edge showed in game - its outer part now slopes to -34
    m = mk.slope_rim(m, 70.0, float(np.hypot(m.v[:, 0], m.v[:, 1]).max()))
    m = mk.merge([m, cm.strip_uv(trees, 0.02, 0.5)])
    print(mk.budget(m), '| charts %d, %.2f texels per unit' % stats)
    parts = [nifkit.Part('tower', m, NAME + '.dds', kind='opaque')]
    return landmark.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1')}, terrain=TERRAINS, refs=['everest', 'basalt'])


if __name__ == '__main__':
    build()
