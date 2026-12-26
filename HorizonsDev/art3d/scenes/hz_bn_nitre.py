# -*- coding: utf-8 -*-
"""Nitre (saltpeter) - map resource model, round 7 (brief: staging/TR/art_TR.tsv, hz_bn_nitre).

A nitre bed: a low, broad mound of dark brown earth whose flat top is crusted white with saltpeter (a cracked crust)
and bristles with clusters of jagged needle crystals; in front two shallow grey-wood leaching tubs with dark brine
and a white rim of crystals, and beside them a small heap of scraped white earth with a shovel stuck in it.
Stands on salt flats, desert, and cave plots on grassland / plains / scrub / rocky / barren / badland, flat or hills:
the white reads on the darker grounds, the dark earth flank, the tubs and the shaded crystal faces outline it on the
near-white salt flat. Every grounded part runs down to -34 (hills).

Part 'nitre' (opaque, one 256 DXT1 atlas; the bottom 32 rows are a swatch strip for the crystals, tubs and shovel).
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
import _m3_common as m3  # noqa: E402
import _r7_mod_d_common as cm  # noqa: E402

NAME = 'hz_bn_nitre'
TERRAINS = ['salt_flats', 'desert', 'grassland', 'rocky', 'barren', 'badland']
TOP = 9.5                         # crust height of the bed (review 1: 7.5 -> 9.5, more dark flank shows)


# ================================================================================================ geometry
def bed_R(theta):
    """Outline radius of the bed: about 44 x 33, irregular."""
    e = 1.0 / np.sqrt(np.cos(theta) ** 2 / 1.0 + np.sin(theta) ** 2 / 0.75 ** 2)
    return 47.0 * e * cm.outline_r(theta, 3, 0.10)


def bed_h(X, Y):
    th = np.arctan2(Y, X)
    rn = np.hypot(X, Y) / bed_R(th)
    P = tk.p3(X, Y)
    bump = (tk.fbm(P, 1 / 9.0, 3, 5).reshape(np.shape(X)) - 0.5) * 2.4
    z = TOP * tk.smoothstep(1.0, 0.66, rn) + bump * tk.smoothstep(1.0, 0.6, rn) + 0.8 * (1 - rn ** 2) * (rn < 1)
    return cm.sink(z, rn, 1.0, 62.0)                 # review 2: 46 -> 62, the rim reached only -24 (hill hang 5.9)


def heap_h(cx, cy, R, H):
    def f(X, Y):
        r = np.hypot(X, Y)
        th = np.arctan2(Y, X)
        rn = r / (R * cm.outline_r(th, 9, 0.12))
        z = H * np.clip(1 - rn, 0, 1) ** 1.3 + 1.2 * (tk.fbm(tk.p3(X + cx, Y + cy), 1 / 4.0, 2, 7).reshape(np.shape(X)) - 0.5)
        return cm.sink(z, rn, 1.0, 34.0)
    return f


def crystals():
    """Clusters of splayed needles on the crust; returns a list of meshes with strip uvs (t = height on the needle)."""
    rng = np.random.default_rng(11)
    out = []
    # review 1: the needles read as frost at game zoom - fewer, much larger clusters (the telling part, exaggerated)
    clusters = [(-18, 6, 7, 19), (2, 13, 6, 16), (18, 2, 7, 21), (0, -10, 6, 15), (-30, -8, 5, 12), (30, 15, 4, 11)]
    for ci, (cx, cy, n, hmax) in enumerate(clusters):
        zc = float(bed_h(np.array([[cx]]), np.array([[cy]]))[0, 0])
        for k in range(n):
            a = 2 * math.pi * k / n + rng.uniform(-0.4, 0.4)
            d = rng.uniform(0.5, 3.0)
            px, py = cx + d * math.cos(a), cy + d * math.sin(a)
            h = hmax * rng.uniform(0.55, 1.0) * (1.15 if k == 0 else 1.0)
            spread = rng.uniform(0.25, 0.65) * h
            lean = (spread * math.cos(a), spread * math.sin(a))
            if k == 0:
                lean = (lean[0] * 0.2, lean[1] * 0.2)
            r = rng.uniform(1.5, 2.2) * (h / 12.0) ** 0.5
            m = cm.needle(h, r, seg=4, lean=lean, z0=-3.0, seed=ci * 31 + k)
            m.translate(px, py, zc)
            t = (m.v[:, 2] - zc) / (h + 0.0)
            cm.strip_uv(m, 0.01, 0.19, t)
            out.append(m)
    return out


def tub(cx, cy, r=8.5, top=5.5, liquor=3.6, seg=14):
    """A shallow staved leaching tub: wall from -20 (its hidden foot) to top, a rim, an inner wall and the brine."""
    wall_lo = mk.cylinder(r, 19.0, seg=seg, caps=False, z0=-20.0, smooth=True)
    cm.strip_uv(wall_lo, 0.22, 0.42, np.zeros(wall_lo.nvert))
    wall = mk.cylinder(r, top + 1.0, seg=seg, r_top=r * 1.04, caps=False, z0=-1.0, smooth=True)
    cm.strip_uv(wall, 0.22, 0.42, (wall.v[:, 2] + 1.0) / (top + 1.0))
    rim = mk.ring(r * 0.88, r * 1.04, seg=seg, z=top)
    cm.strip_uv(rim, 0.44, 0.50, np.full(rim.nvert, 0.5))
    inner = mk.cylinder(r * 0.88, top - liquor, seg=seg, caps=False, z0=liquor, smooth=True).flip()
    cm.strip_uv(inner, 0.44, 0.50, np.zeros(inner.nvert))
    brine = mk.disc(r * 0.88, seg, liquor)
    cm.strip_uv(brine, 0.52, 0.66, np.hypot(brine.v[:, 0], brine.v[:, 1]) / (r * 0.88))
    m = mk.merge([wall_lo, wall, rim, inner, brine])
    m.translate(cx, cy, 0)
    return m


def shovel(base, tip, r=0.6):
    h = m3.limb(base, tip, r, r * 0.85, seg=4, cap_top=True)
    cm.strip_uv(h, 0.68, 0.74, np.full(h.nvert, 0.5))
    d = np.asarray(tip, float) - np.asarray(base, float)
    d /= np.linalg.norm(d)
    blade = mk.box(4.2, 0.5, 5.0, z0=-2.5)              # the blade, half in the heap
    blade.rotate_z(math.degrees(math.atan2(d[1], d[0])) + 90)
    blade.translate(*base)
    cm.strip_uv(blade, 0.76, 0.80, np.full(blade.nvert, 0.5))
    return [h, blade]


def build_mesh():
    radii = np.r_[5, 11, 17, 23, 28, 32, 35.5, 39, 42, 45, 48, 52, 57, 64, 74, 86]
    bed = cm.polar_mesh(radii, 40, bed_h, rot=4.0)
    cm.tag(bed, 1.0, 0.0)
    hx, hy = -33.0, -30.0
    heap = cm.polar_mesh(np.r_[2.5, 5, 7.5, 10, 12.5, 16, 22], 16, heap_h(hx, hy, 12.0, 9.0))
    heap.translate(hx, hy, 0)
    cm.tag(heap, 0.0, 1.0)
    main = mk.merge([bed, heap])
    main = mk.drop_sunk(main, z=-33.9)
    props = crystals()
    props += [tub(13.0, -41.0, top=6.5), tub(34.0, -30.0, r=7.5, top=5.8)]
    props += shovel((hx + 2.0, hy - 1.0, 6.0), (hx + 7.0, hy - 5.0, 19.0))
    return main, props


# ================================================================================================ texture
CRUST = '#efeee8'
CRUST2 = '#d9d2bd'
CRACK = '#7d7262'
EARTH = '#4a3b2e'
EARTH_DEEP = '#6a5946'           # review 2: the sunk foot showed as a black skirt on low coasts


def shader(S):
    P, N, Ct = S['P'], S['N'], S['C']
    z = P[:, 2]
    is_heap = Ct[:, 1] > 0.5
    n1 = tk.fbm(P, 1 / 7.0, 3, 21)
    # flank: dark moist earth, white efflorescence creeping down it in streaks and spots
    col = tk.mix(np.tile(tk.C(EARTH), (len(P), 1)), tk.C(EARTH_DEEP), tk.smoothstep(0.0, -10.0, z))
    col = col * (0.85 + 0.3 * n1)[:, None]
    streak = tk.fbm(P * np.array([1.0, 1.0, 0.25]), 1 / 2.5, 3, 5)
    eff = tk.smoothstep(0.6, 0.7, streak) * tk.smoothstep(-6.0, 3.0, z)
    col = tk.mix(col, tk.C('#ddd8cc'), eff * 0.6)
    # crust on the bed's top: white, a little cream in patches, cracked into plates
    crust = tk.mix(np.tile(tk.C(CRUST), (len(P), 1)), tk.C(CRUST2), tk.smoothstep(0.5, 0.75, tk.fbm(P, 1 / 12.0, 3, 8)) * 0.7)
    crack = tk.ridged(P * np.array([1.0, 1.0, 0.2]), 1 / 7.0, 2, 4)
    crust = tk.mix(crust, tk.C(CRACK), tk.smoothstep(0.70, 0.86, crack) * 0.85)
    crust = tk.mix(crust, tk.C('#cdbf98'), tk.smoothstep(0.58, 0.7, tk.fbm(P, 1 / 16.0, 2, 19)) * 0.6)   # ochre stains
    sp = tk.noise3(P, 1 / 1.2, 33)
    crust = tk.mix(crust, tk.C('#ffffff'), tk.smoothstep(0.7, 0.85, sp) * 0.6)                 # sparkle
    top_t = tk.smoothstep(TOP - 3.2, TOP - 1.0, z + 1.5 * (n1 - 0.5)) * tk.smoothstep(0.35, 0.65, N[:, 2])
    col = tk.mix(col, crust, top_t)
    # heap of scraped earth: off-white with grey-brown grains, darker at its foot
    hc = tk.mix(np.tile(tk.C('#d8d1c2'), (len(P), 1)), tk.C('#8d8273'), tk.smoothstep(0.55, 0.75, tk.fbm(P, 1 / 1.8, 2, 41)) * 0.7)
    hc = tk.mix(hc, tk.C(EARTH), tk.smoothstep(2.0, -3.0, z))
    col = np.where(is_heap[:, None], hc, col)
    ao = PROBE.ao(P, N, radius=18, dirs=10, steps=7, strength=0.9)
    shade = 0.62 + 0.38 * ao
    return np.clip(col * shade[:, None], 0, 1)


SWATCHES = [
    (0.01, 0.19, [(0.0, '#5f6b7a'), (0.3, '#9aa5b3'), (0.65, '#e2e7ec'), (1.0, '#ffffff')]),         # needles
    (0.22, 0.42, [(0.0, '#2a231d'), (0.15, '#3e352c'), (0.22, '#22201e'), (0.30, '#4c4339'), (0.62, '#5d5348'),
                  (0.70, '#22201e'), (0.78, '#6a5f53'), (1.0, '#7a6f62')]),                           # tub wall, two hoops
    (0.44, 0.50, [(0.0, '#8e8476'), (1.0, '#9d9384')]),                                                 # rim, inner wall
    (0.52, 0.66, [(0.0, '#3a2c1b'), (0.6, '#56432b'), (0.82, '#a59a86'), (1.0, '#f2f0ea')]),             # brine, crust ring
    (0.68, 0.74, [(0.0, '#3b2c1e'), (1.0, '#4a3826')]),                                                 # shovel handle
    (0.76, 0.80, [(0.0, '#4c4a48'), (1.0, '#5a5856')]),                                                 # blade
]


def build():
    global PROBE
    main, props = build_mesh()
    main = main.crease_normals(60.0)
    main = mk.box_unwrap(main, texels=256, pad_px=2)
    cm.squeeze(main)
    PROBE = tk.HeightProbe(mk.merge([main] + props), res=192)
    img = tk.bake(main, 256, shader, ss=2, pad=4)
    cm.paint_strip(img, SWATCHES)
    main.c = None
    for p in props:
        p.c = None
    m = mk.merge([main] + props)
    m.c = None
    print(mk.budget([m]), '| charts %d, %.2f texels per unit' % (main.charts, main.texel_density))
    parts = [nifkit.Part('nitre', m, NAME + '.dds', kind='opaque')]
    tex = {NAME + '.dds': (img, 'dxt1')}
    d = landmark.finish(NAME, parts, tex, terrain=TERRAINS, refs=[])
    cm.check_sheet(NAME, TERRAINS)
    cm.hill_check(NAME)
    return d


if __name__ == '__main__':
    build()
