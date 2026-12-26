# -*- coding: utf-8 -*-
"""Perito Moreno Glacier: a broad tongue of jagged ice coming in from the north-west corner and ending in a sheer
blue-white ice wall across the middle of the plot, calving into milky grey-green lake water; dark southern-beech
forest and grey rock on the flanks.

One part (opaque, 512 DXT1): a heightfield on a NON-uniform grid (_m2_common.grid_mesh): 60 columns, rows dense at
the ice front (lake level and wall top 1.2 units apart, so the wall is a crisp near-vertical cliff), the front rows
warped sideways into vertical flutes. The glacier surface rises gently northwards with transverse serac ridges, then
dips below the ground at the plot's north edge (no cut-off ice block at the back); the lake is a flat sheet 1.5 above
the ground with a ragged shore; eight ice chunks float in front of the wall. The wall faces south-south-east: the
game's sun lights it, the camera looks straight at it.
Brief: HorizonsDev/staging/AN/art_AN.tsv (hz_nw_perito_moreno): exaggerate the blue of the cliff and the jaggedness.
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

NAME = 'hz_nw_perito_moreno'
TERRAINS = ['tundra', 'permafrost', 'ice', 'taiga']
FRONT_Y = -14.0
WALL = 30.0
LAKE_Z = 1.5


def front_offset(X):
    """Sideways shift of the ice front: a slight diagonal plus vertical flutes."""
    fl = c2.fbm2(X, np.zeros_like(X), 1 / 5.0, 2, 17) - 0.5
    return 0.05 * X + 2.4 * fl


def warp(X, Y):
    w = np.exp(-((Y - FRONT_Y) / 10.0) ** 2)
    return X, Y + front_offset(X) * w


def valley(Y):
    """Centre line and half width of the ice tongue: it comes in from the north-west corner and widens to the front."""
    t = np.clip((Y - FRONT_Y) / (88.0 - FRONT_Y), 0, 1)
    return 4.0 - 50.0 * t ** 1.2, 50.0 - 26.0 * t


def glacier_bounds(Y):
    xc, hw = valley(Y)
    return xc - hw, xc + hw


def heights(X, Y):
    s = Y - (FRONT_Y + front_offset(X))
    xc, hw = valley(Y)
    q = (X - xc) / hw                                                   # -1..1 across the ice
    aq = np.abs(q)
    r = np.hypot(X, Y)
    edge = c2.ragged_radius(X, Y, 74, 5, seed=8, lobes=2.2)       # in-game fix 2026-11-13: was 85 (room for the toe)
    out = tk.smoothstep(edge, edge - 12, r)
    # glacier: rises north, slightly convex across, transverse seracs; dips under the ground at the north edge
    back = tk.smoothstep(80, 62, Y + 8 * (c2.fbm2(X, Y, 1 / 25.0, 2, 3) - 0.5)) * tk.smoothstep(edge + 4, edge - 10, r)
    ser = c2.fbm2(X * 0.6, Y, 1 / 9.0, 3, 9)
    blocks = c2.ridged2(X * 0.5, Y, 1 / 6.0, 2, 19)
    zg = WALL + 0.15 * np.clip(s, 0, None) + 2.5 * (1 - q * q) - 3.0 * aq ** 4
    zg = zg + (5.0 * (ser - 0.5) + 5.0 * (blocks - 0.5)) * tk.smoothstep(0, 5, s)
    zg = np.where((s > 0) & (aq < 1.05), zg * back, -10.0)
    # flanking mountains: a ridge on each side, rising from the ice edge and falling gently to the plot edge
    dist = (aq - 1.0) * hw                                              # units outside the ice
    ridge = tk.smoothstep(-6, 16, dist) * (1 - 0.6 * tk.smoothstep(24, 48, dist))
    mtn = (WALL + 8 + 22 * c2.fbm2(X, Y, 1 / 22.0, 3, 21) + 0.12 * np.clip(s, 0, None)) * ridge
    mtn = mtn * tk.smoothstep(-40, 10, s) * tk.smoothstep(edge + 4, edge - 34, r)
    mtn += 3.0 * (c2.ridged2(X, Y, 1 / 9.0, 3, 22) - 0.5) * tk.smoothstep(6, 16, mtn)
    # lake: flat water south of the front, ragged shore
    shore = c2.ragged_radius(X, Y, 68, 6, seed=19, lobes=3.0)     # in-game fix 2026-11-13: was 80
    lake = np.where((s < 0) & (r < shore), LAKE_Z, -4.5)
    H = np.maximum(np.maximum(zg, mtn), lake)
    return np.where(H < 0.5, -4.5, H)


def ice_chunks():
    rng = np.random.default_rng(3)
    pts = mk.scatter(14, rect=(-50, 50, -44, -19), min_dist=7, seed=4)
    out = []
    for i, (x, y) in enumerate(pts):
        c = mk.column(rng.uniform(1.8, 3.2), rng.uniform(1.5, 3.5), seg=5, rings=1, taper=0.8, jitter=0.3, seed=60 + i,
                      cap='flat', z0=0.0)
        c.translate(x, y, LAKE_Z - 0.5)
        out.append(c)
    return mk.merge(out).colors((0, 1, 0, 1))


def shader(S):
    P, N, C = S['P'], S['N'], S['C']
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    nz = N[:, 2]
    s = y - (FRONT_Y + front_offset(x))
    xl, xr = glacier_bounds(y)
    lat = np.minimum(x - xl, xr - x)
    on_ice = (lat > -1.5) & (s > -1.5) & (z > 3)
    # glacier surface: white seracs, blue-grey crevasse shadows, grey moraine stripes along the flow
    ser = tk.ridged(tk.p3(x * 0.3, y, 0), 1 / 3.2, 3, 9)
    ice = tk.mix(np.tile(tk.C('#eef3f8'), (len(P), 1)), tk.C('#5f8fbf'), tk.smoothstep(0.55, 0.2, ser) * 0.85)
    ice = tk.mix(ice, tk.C('#c4d8ea'), tk.smoothstep(0.45, 0.65, tk.fbm(P, 1 / 12.0, 2, 11)) * 0.4)
    ice = ice * (0.9 + 0.12 * tk.fbm(P, 1 / 2.0, 2, 10))[:, None]
    flow_u = (x - xl) / np.maximum(xr - xl, 1)
    fu = flow_u + 0.03 * (tk.fbm(P, 1 / 14.0, 2, 5) - 0.5)
    mor = np.exp(-((fu - 0.34) / 0.03) ** 2) + 0.9 * np.exp(-((fu - 0.68) / 0.025) ** 2)
    mor = mor * tk.smoothstep(0.4, 0.6, tk.fbm(P, 1 / 3.0, 2, 4) + 0.1) * (s > 0.5)
    ice = tk.mix(ice, tk.C('#7c766f'), np.clip(mor, 0, 1) * 0.7)
    ice = tk.mix(ice, tk.C('#8a847c'), tk.smoothstep(4, -1, lat) * 0.8)                # lateral moraine
    # the wall: white at the top, intense blue below, deep-blue vertical cracks
    wall = (np.abs(nz) < 0.55) & (np.abs(s) < 3.5)
    t = tk.smoothstep(WALL - 2, 10, z)
    cracks = tk.smoothstep(0.62, 0.85, tk.ridged(tk.p3(x, 0 * x, z * 0.08), 1 / 2.2, 2, 27))
    wc = tk.ramp(t, [(0.0, '#e8f1f8'), (0.3, '#9cc8ea'), (0.7, '#4f9bd6'), (1.0, '#2f78bf')])
    wc = tk.mix(wc, tk.C('#1f5ea8'), cracks * 0.7)
    col = np.where(wall[:, None], wc, ice)
    # forest flanks and rock
    forest = tk.mix(np.tile(tk.C('#34512f'), (len(P), 1)), tk.C('#24391f'), tk.fbm(P, 1 / 3.0, 3, 41))
    rock = tk.mix(np.tile(tk.C('#7b7670'), (len(P), 1)), tk.C('#97918a'), tk.fbm(P, 1 / 5.0, 2, 43))
    tree_line = 26 + 8 * (tk.fbm(P, 1 / 12.0, 2, 45) - 0.5)
    flank = tk.mix(forest, rock, np.clip(tk.smoothstep(tree_line - 3, tree_line + 3, z) + tk.smoothstep(0.45, 0.25, nz), 0, 1))
    flank = tk.mix(flank, tk.C('#eef2f6'), tk.smoothstep(48, 56, z + 6 * (tk.fbm(P, 1 / 6.0, 2, 46) - 0.5)) * tk.smoothstep(0.35, 0.6, nz))
    flank = tk.mix(flank, tk.C('#6d6a5b'), tk.smoothstep(4, 0.5, z) * 0.6)            # neutral at the rim
    col = np.where(on_ice[:, None], col, flank)
    # lake: milky grey-green, brash ice near the wall
    lake = (z < LAKE_Z + 0.3) & (nz > 0.9)
    lc = tk.mix(np.tile(tk.C('#55807c'), (len(P), 1)), tk.C('#6a958e'), tk.fbm(P, 1 / 14.0, 2, 6))
    brash = tk.smoothstep(-12, -2, s) * tk.smoothstep(0.55, 0.7, tk.fbm(P, 1 / 1.6, 2, 8))
    lc = tk.mix(lc, tk.C('#e4eef3'), brash)
    col = np.where(lake[:, None], lc, col)
    ao = PROBE.ao(P, N, radius=20, dirs=10, steps=8, strength=0.6)
    col = col * (0.68 + 0.32 * ao)[:, None]
    ch = C[:, 1] > 0.5
    col[ch] = tk.mix(np.tile(tk.C('#f2f7fb'), (int(ch.sum()), 1)), tk.C('#7fb3dc'), tk.smoothstep(0.7, 0.2, nz[ch]))
    return np.clip(col, 0, 1)


def build():
    global PROBE
    xs = np.linspace(-88, 88, 54)
    ys = np.r_[np.linspace(-88, -24, 17), -20.0, -17.0, FRONT_Y - 0.6, FRONT_Y + 0.6, FRONT_Y + 3.0,
               np.linspace(FRONT_Y + 6.5, 88, 25)]
    # in-game fix 2026-11-13: off the landmark the ground slopes on down below the game's ground (no square plate)
    g = c2.grid_mesh(xs, ys, lambda X, Y: c2.toe(X, Y, heights(X, Y)), skirt=4.5, warp=warp)
    g.crease_normals(48)
    g.c = np.tile([0.0, 0.0, 0.0, 1.0], (g.nvert, 1))
    m = mk.merge([g, ice_chunks()])
    m = mk.box_unwrap(m, texels=512, pad_px=3)
    PROBE = tk.HeightProbe(mk.Mesh(g.v, g.f), res=256)
    img = tk.bake(m, 512, shader, ss=2)
    m.c = None
    print(mk.budget(m), '| charts %d, %.2f texels per unit' % (m.charts, m.texel_density))
    notes = [
        'Exaggerated: the blue of the wall (white top grading to #2f78bf with deep-blue vertical cracks) and its height (30 units, a third of a game mountain), the serac field (5-unit transverse ridges) and the moraine stripes.',
        'Compromised: the glacier is cut by the plot - its surface dips below the ground at the north edge instead of running on into the ice field; the lake is a flat opaque sheet 1.5 above the ground (no water shader, no reflections) and calving is not shown.',
        'Only the game can tell: how the flat lake sheet meets the real terrain bumps (it may be clipped by terrain higher than 1.5) and whether the white glacier top reads as ice or as a snowfield on the ICE terrain where everything around is white.',
    ]
    return c2.finish(NAME, [nifkit.Part('glacier', m, NAME + '.dds')], {NAME + '.dds': (img, 'dxt1')},
                     TERRAINS, refs=('everest', 'kilimanjaro'), notes=notes,
                     btn=dict(terrain='tundra', pitch=24, zoom=1.35, target_z=0.35))


if __name__ == '__main__':
    build()
