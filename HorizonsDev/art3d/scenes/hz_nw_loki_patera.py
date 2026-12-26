# -*- coding: utf-8 -*-
"""Loki Patera: the largest lava lake of Io (200 km), a horseshoe of black crust around a pale island.

Brief (staging/AS/art_AS.tsv): LOW RELIEF; a dark lava lake like a thick horseshoe or letter D filling about 75
percent of the plot, wrapped around a large flat island of paler rock (a third of the lake's width) and two or three
islets; a shallow depression with a low cliff rim (at most 10 percent of the game mountain); near-black glassy crust;
a thin glowing line of molten lava along the inner and outer shores (orange-red to dull red - exaggerate it, it is
what makes the wonder read); pale greyish-yellow island; around it Io's mottled sulphur crust (mustard, white SO2
frost, rusty streaks, black pits).

Part 1 'patera' (opaque, 512 DXT1, planar uvs): polar heightfield 84 x 21 - the rim a low cliff 7 units high around
r = 64-70, the lake floor at +0.5 under part 2, the island and its bridge to the rim in the north-east (the gap of
the horseshoe) flat at +4.5 with cliff edges, three islets; the sulphur apron dives on a slope to -34 beyond a ragged outline about 13 units outside the rim and its colour
fades into the near-black Io terrain.
Part 2 'lake' (opaque, emissive 0.55, 512 DXT1): a flat sheet at +1.5 over the lake only - black glassy crust with
faint sheen streaks and the glowing shore lines. Emissive so the glow stays bright on the side away from the sun (the
texture keeps the crust dark: colour = texture x (emissive + light)).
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
import _m4_common as cm  # noqa: E402

NAME = 'hz_nw_loki_patera'
TERRAIN = 'io'
SIZE = 178.0
RIMH = 7.0
LAND = 4.5
LAKEZ = 1.5
ISL = (-2.0, -4.0, 26.0)                     # island centre and radius
GAP = np.radians(42.0)                       # the horseshoe opens to the north-east
ISLETS = [(-46.0, 18.0, 4.0), (34.0, -36.0, 3.2), (-30.0, -46.0, 2.6)]


def rim_radius(a):
    # a D: rounder in the east, flatter in the west
    r = 66.0 + 3.0 * np.sin(3 * a + 0.4) + 1.5 * np.cos(7 * a)
    flat = 58.0 / np.maximum(np.cos(a - np.pi), 0.2)
    return np.minimum(r, flat)


def land_sdf(X, Y):
    """Signed distance to the land inside the patera (island + bridge + islets): < 0 on land."""
    ix, iy, ir = ISL
    a = np.arctan2(Y - iy, X - ix)
    wob = 2.5 * np.sin(4 * a + 1.0) + 1.5 * np.cos(7 * a + 0.3) + 1.2 * (cm.fbm2(X, Y, 1 / 8.0, 2, 3) - 0.5) * 2
    d = np.hypot(X - ix, Y - iy) - (ir + wob)
    # the bridge to the rim in the north-east: a band 20 units wide along the GAP direction
    ux, uy = np.cos(GAP), np.sin(GAP)
    t = (X - ix) * ux + (Y - iy) * uy
    n = np.abs(-(X - ix) * uy + (Y - iy) * ux)
    wbr = 16.0 + 4.0 * np.sin(t / 7.0) + 0.12 * np.clip(t - 20, 0, None)
    db = np.maximum(n - wbr, -t)
    d = np.minimum(d, db)
    for k, (x0, y0, r0) in enumerate(ISLETS):
        aa = np.arctan2(Y - y0, X - x0)
        d = np.minimum(d, np.hypot(X - x0, Y - y0) - r0 * (1 + 0.3 * np.sin(3 * aa + k)))
    return d


def heights(X, Y):
    r = np.hypot(X, Y)
    a = np.arctan2(Y, X)
    rr = rim_radius(a)
    # inside the rim: lake floor (under the lake sheet) or land
    dl = land_sdf(X, Y)
    inside = LAKEZ - 1.0 + (LAND - LAKEZ + 1.0) * tk.smoothstep(1.5, -1.5, dl)
    inside += 0.4 * (cm.fbm2(X, Y, 1 / 6.0, 2, 9) - 0.5) * (dl < -1)
    # the rim: a low cliff up from the lake, then the sulphur plain sloping gently down outwards
    cliff = tk.smoothstep(rr, rr + 3.0, r)
    # rim fix 2026-11-13 (M3, after in-game pictures showed a vertical disc wall): the apron no longer stops at -4 with
    # a vertical skirt - beyond a ragged outline it dives on a slope to -34 at the outermost ring (rough / dropped
    # ground must never see a wall)
    re = np.minimum(rr + 13.0, 76.0) + 3.0 * (cm.fbm2(X, Y, 1 / 14.0, 2, 77) - 0.5) * 2
    outer = RIMH * (1 - tk.smoothstep(rr + 3.0, re, r)) ** 1.2
    outer = outer - 34.0 * np.clip((r - re) / 10.0, 0, 1) ** 1.5
    h = inside * (1 - cliff) + outer * cliff
    h += 0.6 * (cm.fbm2(X, Y, 1 / 7.0, 2, 5) - 0.5) * (r > rr + 3) * (r < rr + 12)
    return h


def shore_distance(X, Y):
    """Distance from the nearest shore for points on the lake (> 0 on the lake)."""
    r = np.hypot(X, Y)
    a = np.arctan2(Y, X)
    return np.minimum(rim_radius(a) - r, land_sdf(X, Y))


def patera_shader(S):
    P, N = S['P'], S['N']
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    r = np.hypot(x, y)
    a = np.arctan2(y, x)
    rr = rim_radius(a)
    n1 = tk.fbm(P, 1 / 4.0, 3, 11)
    n2 = tk.fbm(P, 1 / 14.0, 3, 12)
    n3 = tk.fbm(P, 1 / 26.0, 2, 13)
    # sulphur crust: mustard, white SO2 frost patches, rusty-orange streaks, black pits
    sul = tk.mix(np.tile(tk.C('#c8ae4e'), (len(P), 1)), tk.C('#dcc76a'), n2)
    sul = tk.mix(sul, tk.C('#e8e6d8'), tk.smoothstep(0.6, 0.72, n3) * 0.85)
    rust = tk.smoothstep(0.58, 0.7, tk.fbm(P * np.array([1.0, 0.35, 1.0]), 1 / 9.0, 3, 21))
    sul = tk.mix(sul, tk.C('#b4622e'), rust * 0.8)
    pits = tk.smoothstep(0.74, 0.8, tk.fbm(P, 1 / 5.0, 2, 33))
    sul = tk.mix(sul, tk.C('#1c1612'), pits)
    sul = sul * (0.9 + 0.15 * n1)[:, None]
    # the rim cliff: darker orange-brown
    cliff = tk.smoothstep(0.85, 0.5, N[:, 2]) * (r > rr - 2)
    sul = tk.mix(sul, tk.C('#6a4026') * (0.85 + 0.3 * n1)[:, None], cliff * 0.85)
    # island and islets: pale greyish yellow, a few dark cracks
    isl = tk.mix(np.tile(tk.C('#b4aa80'), (len(P), 1)), tk.C('#c8be94'), n2) * (0.9 + 0.15 * n1)[:, None]
    dl = land_sdf(x, y)
    isl = tk.mix(isl, tk.C('#5a4c3a'), tk.smoothstep(0.85, 0.5, N[:, 2]) * (dl > -3))
    col = np.where(((r < rr + 0.5) & (dl < 1.0))[:, None], isl, sul)
    # lake floor under the sheet: black
    col = np.where(((r < rr) & (dl >= 1.0) & (z < LAKEZ))[:, None], np.tile(tk.C('#1a1614'), (len(P), 1)), col)
    # the outer edge melts into the near-black Io terrain
    # patchy: the dark terrain colour creeps in along the noise, so no clean ring shows
    edge = rr + 9.0 + 8.0 * (tk.fbm(P, 1 / 10.0, 3, 51) - 0.5) * 2
    col = tk.mix(col, cm.terrain_rgb(TERRAIN) * 1.1, tk.smoothstep(edge - 3.0, edge + 5.0, r))
    ao = PROBE.ao(P, N, radius=20, dirs=10, steps=8, strength=0.8)
    return np.clip(col * (0.65 + 0.35 * ao)[:, None], 0, 1)


def lake_texture(N=512):
    X, Y = cm.tex_xy(N, SIZE)
    d = shore_distance(X, Y)
    n1 = cm.fbm2(X, Y, 1 / 3.0, 3, 41)
    # glassy black crust with faint sheen streaks (a fake reflection: there is no specular in the game)
    sheen = tk.smoothstep(0.55, 0.8, cm.fbm2(X * 0.3 + Y * 0.9, Y * 0.3 - X * 0.9, 1 / 6.0, 3, 42))
    col = np.ones((N, N, 3)) * tk.C('#1c1816')
    col = col * (0.85 + 0.3 * n1)[..., None]
    col = col + (sheen * 0.10)[..., None] * tk.C('#a0a4b4')
    # crust plates: a faint network of slightly brighter cracks glowing dull red
    cracks = np.exp(-((cm.fbm2(X, Y, 1 / 9.0, 3, 43) - 0.5) / 0.015) ** 2)
    col = col + (cracks * 0.35 * tk.smoothstep(2.0, 6.0, d))[..., None] * tk.C('#802410')
    # the glowing shore: bright orange core at the shore, dull red fading over 6 units
    core = np.exp(-(np.clip(d, 0, None) / 1.6) ** 1.5)
    halo = np.exp(-(np.clip(d, 0, None) / 5.0) ** 1.2)
    glow = tk.mix(np.tile(tk.C('#961e0a'), (N * N, 1)), tk.C('#ff7a1e'), core.reshape(-1))
    glow = tk.mix(glow, tk.C('#ffd890'), (core ** 3).reshape(-1)).reshape(N, N, 3)
    w = np.clip(halo * 1.1, 0, 1)
    col = col * (1 - w[..., None]) + glow * w[..., None]
    return np.clip(col, 0, 1)


def build():
    global PROBE
    radii = cm.graded_radii([(0, 50, 9), (50, 74, 9), (74, 88, 5)])
    m = cm.polar_mesh(radii, 84, heights, skirt=0.0)                 # rim fix (M3): no vertical skirt
    m.crease_normals(55.0)
    cm.planar(m, SIZE)
    PROBE = tk.HeightProbe(m, res=320)
    img = tk.bake(m, 512, patera_shader, ss=2)
    # the lake: a flat sheet over the lake (and a margin under the shores so the glow meets the cliffs)
    lake = cm.sheet(34, SIZE, z=LAKEZ, keep=lambda x, y: shore_distance(x, y) > -2.5)
    print(mk.budget([m, lake]))
    parts = [nifkit.Part('patera', m, NAME + '.dds', kind='opaque'),
             nifkit.Part('lake', lake, NAME + '_lake.dds', kind='opaque', emissive=(0.55, 0.55, 0.55))]
    landmark.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1'), NAME + '_lake.dds': (lake_texture(), 'dxt1')},
                    terrain=TERRAIN, refs=['everest', 'uluru'])
    cm.button(NAME, TERRAIN, pitch=64, frame=0.9, target_z=2.0, contrast=1.15)
    cm.notes(NAME,
             'the glowing shore lines (about 5 units wide, the real ones are a few hundred metres on a 200 km lake), the rim cliff (7 units) and the sulphur colours around the patera',
             'the lake is a flat emissive sheet, so the crust\'s glassy shine is only painted streaks (the game has no specular); the sulphur apron is a bright patch on the near-black Io terrain and has to fade into it',
             'whether emissive 0.55 makes the glow read at night-dark Io colours without the black crust going grey, and how the yellow apron looks on the real Io texture')


if __name__ == '__main__':
    build()
