# -*- coding: utf-8 -*-
"""Grand Canyon: a broad forested plateau cut across (south-west to north-east) by a deep, wide, winding gorge with
two side canyons, stepped banded walls, free-standing temples and a thin green river far below
(brief: staging/AN/art_AN.tsv; rebuilt from the round-3 sample scenes/grand_canyon.py, which read as a striped box).

One heightfield (52 x 52, skirted). The gorge profile across the river alternates sheer cliffs and sloping ledges in
the real order (inner-gorge schist, Tonto platform, Redwall cliff, Supai ledges, Coconino cliff, Kaibab rim); the
rim-to-rim width is about a third of the plot and the rim stands 38 units above the river. The plateau OUTSIDE the
gorge carries no strata: it is a forested surface that falls away from the rim like a low dome and sinks below the
ground before the plot's edge along a ragged outline, so only the gorge shows its bands.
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

NAME = 'hz_nw_grand_canyon'
TERRAINS = ['rocky', 'badland', 'desert', 'scrub']
SIZE = 176.0
RIM = 38.0
ANG = np.radians(35.0)          # the gorge runs 35 degrees north of east (south-west -> north-east)

# gorge profile across the river: distance from the centre line -> height (cliff, ledge, cliff, ledge ...)
PROF_D = [0.0, 2.2, 4.0, 8.0, 14.0, 16.0, 19.0, 25.0, 27.0, 30.0, 34.5, 37.0]
PROF_Z = [1.6, 1.8, 4.0, 10.0, 11.5, 12.5, 23.0, 25.5, 27.0, 34.0, 36.5, RIM]


def noise(X, Y, scale, seed, octaves=3):
    return tk.fbm(tk.p3(X, Y), scale, octaves, seed).reshape(np.shape(X))


def frame(X, Y):
    return X * np.cos(ANG) + Y * np.sin(ANG), -X * np.sin(ANG) + Y * np.cos(ANG)


def centre(u):
    return 13 * np.sin(u / 30.0 + 0.4) + 5 * np.sin(u / 12.0 + 1.0)


def gorge(X, Y):
    """Height of the carved gorge system (RIM or more where nothing is carved)."""
    u, v = frame(X, Y)
    c = centre(u)
    uu = np.linspace(-140, 140, 561)
    k = np.interp(u, uu, np.gradient(centre(uu), uu))
    d = np.abs(v - c) / np.sqrt(1 + k * k)
    d = d + (noise(X, Y, 1 / 16.0, 11) - 0.5) * 4.0                   # spurs and amphitheatres
    widen = 1.0 + 0.15 * np.sin(u / 22.0 + 2.0)
    h = np.interp(d / widen, PROF_D, PROF_Z, right=RIM + 30)
    # side canyons (u at the junction, side +1 = north-west, -1 = south-east, length, bend)
    for u0, side, L, bend in [(-28.0, 1, 46.0, 9.0), (30.0, -1, 44.0, -8.0)]:
        r = side * (v - c)
        rc = np.clip(r, 0, None)
        lat = u - (u0 + bend * np.sin(rc / 16.0) + 0.2 * side * rc)
        dt = np.abs(lat) * 1.2 + (noise(X, Y, 1 / 9.0, 17 + int(u0)) - 0.5) * 3.0
        rise = np.clip((r - 14) / L, 0, 1) ** 1.2 * RIM
        ht = np.interp(dt, PROF_D, PROF_Z, right=RIM + 30) + rise
        h = np.where(r > 0, np.minimum(h, ht), h)
    # temples: flat-topped remnants inside the gorge (u, side offset from the river, top, radius)
    for ut, off, top, rad in [(-10.0, 19.0, 31.0, 9.0), (42.0, -19.0, 27.0, 8.0)]:
        cu = centre(ut) + off
        du, dv = u - ut, v - cu                                       # elongated along the gorge, stepped sides
        r = np.hypot(du / 1.6, dv) + (noise(X, Y, 1 / 6.0, 23) - 0.5) * 2.5
        temple = np.interp(r, [0, rad * 0.3, rad * 0.42, rad * 0.62, rad * 0.75, rad, rad * 1.7],
                           [top, top, top - 6, top - 7.5, top - 13, top - 15, 0])
        h = np.maximum(h, temple)
    return h, d / widen


def plateau(X, Y):
    """The plateau: a band of rim country along both sides of the gorge that falls away in an escarpment and a
    talus apron to below the ground, along a ragged outline - an elongated massif, not a plot-sized block.
    In-game pictures 2026-11-13 (nw_grand_canyon_z08): the earlier plot-filling plateau with a short flank and a
    -4 floor showed as a square slab with dark vertical sides. Unclipped: continues below -4 far outside."""
    _, d = gorge(X, Y)
    dd = d + (noise(X, Y, 1 / 22.0, 35) - 0.5) * 16.0                # ragged outer edge, spurs and bays
    hd = np.interp(dd, [40, 47, 53, 60, 67, 74, 80, 116], [RIM, RIM - 1.5, RIM - 13, RIM - 24, RIM - 32, RIM - 38,
                                                              RIM - 42, -40])
    e = 79 - (0.3 * np.maximum(np.abs(X), np.abs(Y)) + 0.7 * np.hypot(X, Y) * 0.86)    # rounded, well inside
    e = e + (noise(X, Y, 1 / 15.0, 31) - 0.5) * 22.0
    he = np.interp(e, [-30, 0, 7, 14, 21, 28, 34, 40], [-40, -4.0, 0.0, 6.0, 14.0, 25.0, 36.0, RIM])
    hb = np.interp(88 - np.maximum(np.abs(X), np.abs(Y)), [0, 6, 22], [-8.0, -3.0, RIM + 40])   # never cut by the grid edge
    h = np.minimum(np.minimum(hd, he), hb)
    return h + 1.2 * (noise(X, Y, 1 / 25.0, 33) - 0.5) * (h > 8)


def heights(X, Y):
    g, _ = gorge(X, Y)
    p = plateau(X, Y)
    return np.maximum(np.minimum(g, p), -4.0)


def warp(X, Y):
    """Pull the grid's vertices towards the river (across the gorge only): about 1.8 units between vertices on the
    walls instead of 3.4, so cliffs and ledges stay crisp within the triangle budget; the plateau gets the coarser
    spacing it can afford. Vertices pushed past the plot's edge (only at the gorge's ends, all below ground) are
    clamped back inside it."""
    u, v = frame(X, Y)
    d = v - centre(u)
    a, D = 0.5, 70.0
    t = np.clip(np.abs(d) / D, 0, 1)
    s = t * t * (3 - 2 * t)
    g = d * (a + (1 - a) * s)
    dv = (g - d) * tk.smoothstep(88, 56, np.maximum(np.abs(X), np.abs(Y)))      # no shift at the plot's edge
    Xw = X - np.sin(ANG) * dv
    Yw = Y + np.cos(ANG) * dv
    return np.clip(Xw, -88, 88), np.clip(Yw, -88, 88)


# rock column, river to rim: (top of the layer, colour) - the brief's palette, contrast pushed
COLUMN = [(4.0, '#363131'),     # Vishnu schist, the inner gorge
          (10.0, '#4a413c'),    # schist / Tapeats
          (13.0, '#98917a'),    # Tonto platform, grey-green
          (23.0, '#a5432a'),    # Redwall, brick red (thick, sheer)
          (26.0, '#b75c3a'),    # Supai red ledges
          (27.3, '#8f8a72'),    # grey-green ledge
          (34.0, '#e6d8b6'),    # Coconino sandstone, the pale band
          (36.5, '#c99f70'),    # Toroweap, buff-tan
          (99.0, '#e3d9bf')]    # Kaibab caprock


def shader(S):
    P, N = S['P'], S['N']
    X, Y, z0 = P[:, 0], P[:, 1], P[:, 2]
    z = z0 + (tk.fbm(P, 1 / 30.0, 2, 3) - 0.5) * 1.0
    tops = np.array([c[0] for c in COLUMN])
    cols = np.array([tk.C(c[1]) for c in COLUMN])
    rock = cols[np.clip(np.searchsorted(tops, z), 0, len(cols) - 1)]
    bed = 0.5 + 0.5 * np.sin(z * 2.8 + 3 * tk.fbm(P, 1 / 18.0, 2, 8))
    rock = rock * (0.92 + 0.1 * bed)[:, None] * (0.9 + 0.2 * tk.fbm(P, 1 / 5.0, 3, 21))[:, None]
    flat = N[:, 2]
    g, d = gorge(X, Y)
    p = plateau(X, Y)
    inside = tk.smoothstep(0.6, 2.0, p - g)                            # carved surfaces: walls, ledges, floor
    ledge = (flat > 0.8) & (z0 > 14) & (z0 < RIM - 2)
    rock[ledge] = tk.mix(rock[ledge], tk.C('#a8704c'), 0.3)
    river = tk.smoothstep(2.4, 1.2, d) * (z0 < 3.0)
    rock = tk.mix(rock, tk.C('#56704e'), river)
    # plateau: pinyon-juniper and ponderosa on pale limestone soil; lower down a colour between rocky (82 79 75),
    # badland (108 92 69), desert (159 101 23) and scrub (117 105 67)
    soil = tk.mix(np.tile(tk.C('#8a8064'), (len(P), 1)), tk.C('#646a48'), tk.smoothstep(0.35, 0.65, tk.fbm(P, 1 / 20.0, 3, 42)))
    trees = tk.smoothstep(0.46, 0.56, tk.fbm(P, 1 / 2.2, 2, 41)) * (0.5 + 0.5 * tk.smoothstep(0.3, 0.6, tk.fbm(P, 1 / 26.0, 2, 43)))
    trees = trees * tk.smoothstep(RIM - 12, RIM - 4, z0)
    soil = tk.mix(soil, tk.C('#2f4228'), trees * 0.9)
    # outer escarpment and apron: muted, warm strata (not dark), then a dusty brown that fades into the ground
    esc = tk.mix(rock, tk.C('#8c6e52'), 0.7)
    soil = tk.mix(soil, esc, tk.smoothstep(0.85, 0.65, flat) * tk.smoothstep(RIM - 1, RIM - 6, z0))
    soil = tk.mix(soil, tk.C('#80694a'), tk.smoothstep(14, 2, z0) * 0.85)
    col = tk.mix(soil, rock, inside)
    # a crisp pale lip at the rim
    lip = tk.smoothstep(RIM - 2.2, RIM - 0.8, z0) * tk.smoothstep(0.92, 0.6, flat) * inside
    col = tk.mix(col, tk.C('#f0e8d2'), lip * 0.7)
    ao = PROBE.ao(P, N, radius=26, dirs=10, steps=8, strength=0.95)
    return np.clip(col * (0.5 + 0.5 * ao)[:, None], 0, 1)


def build():
    global PROBE
    X, Y = mk.field(52, 52, SIZE)
    Xw, Yw = warp(X, Y)
    H = heights(Xw, Yw)
    H = cm.toe(Xw, Yw, H)                                       # slopes run on down to -34 below the outline
    m = mk.heightfield(H, SIZE, skirt=0, uv=False)
    m.v[:, 0], m.v[:, 1] = warp(m.v[:, 0], m.v[:, 1])
    # no floor and no skirt: only the -34 floor (triangles wholly below -30) is deleted
    m = cm.drop_underground(mk.Mesh(m.v, m.f), -30.0).smooth_normals()
    m.crease_normals(52.0)
    m = mk.box_unwrap(m, texels=512, pad_px=3)
    PROBE = tk.HeightProbe(m, res=256)
    img = tk.bake(m, 512, shader, ss=2)
    deck = cm.ground_decal(176.0, n=12, z=2.0)
    print(mk.budget([m, deck]), '| charts %d, %.2f texels per unit' % (m.charts, m.texel_density))
    parts = [nifkit.Part('canyon', m, NAME + '.dds', kind='opaque'),
             nifkit.Part('dust', deck, NAME + '_dust.dds', kind='blend')]
    tex = {NAME + '.dds': (img, 'dxt1'), NAME + '_dust.dds': (dust_texture(), 'dxt5')}
    return landmark.finish(NAME, parts, tex, terrain=TERRAINS, refs=['everest', 'uluru'])


def dust_texture(res=256, size=176.0):
    """Soft blended ground around the massif's foot (like Monument Valley's sand): a dusty brown between rocky,
    badland, desert and scrub, strongest at the foot and gone 20-25 units out, so the contact line never shows."""
    P = cm.decal_points(res, size)
    raw = plateau(P[:, 0], P[:, 1])
    n = tk.fbm(P, 1 / 12.0, 3, 51)
    col = tk.mix(np.tile(tk.C('#7c6448'), (len(P), 1)), tk.C('#937a58'), n)
    a = tk.smoothstep(-15, -4, raw + (n - 0.5) * 8) * 0.55
    a = a * tk.smoothstep(96, 72, np.hypot(P[:, 0], P[:, 1]))          # never reaches the plot's corners
    a = a * np.clip((88 - np.abs(P[:, 0])) / 8, 0, 1) * np.clip((88 - np.abs(P[:, 1])) / 8, 0, 1)
    return np.concatenate([col, a[:, None]], 1).reshape(res, res, 4)


if __name__ == '__main__':
    build()
