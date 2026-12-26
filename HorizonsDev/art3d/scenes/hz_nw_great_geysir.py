# -*- coding: utf-8 -*-
"""Great Geysir: a low dome of grey-white silica sinter with a round turquoise pool on top, from which a tall white
column of water and steam erupts; rust-orange mineral crusts, a second smaller steaming pool, moss and low grass on
dark volcanic soil, a low bare hill behind.

Parts:
  * 'ground' (opaque, 512 DXT1): a 44 x 44 skirted heightfield - the sinter dome (r about 44, 9 high) with the main
    pool (flat water at z = 8.6 inside a raised lip), a second pool south-east (Strokkur's place in the real field),
    a few vent cones, the bare hill north-west (18 high), ragged edge from which the ground slopes on
    down to -34 (c2.toe, in-game fix 2026-11-13: no square plate).
  * 'steam' (blend, no depth write, 256 DXT5): the eruption - three crossed single-sided ribbons rising 86 units from
    the pool, narrow and dense at the base (water), widening and fading (steam) at the top, drifting a little east;
    plus two short wisps over the second pool and a vent. Small and few as the README asks.
Brief: HorizonsDev/staging/AN/art_AN.tsv (hz_nw_great_geysir): exaggerate the height of the column and the blue of
the pool; the column is what makes it readable.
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

NAME = 'hz_nw_great_geysir'
TERRAINS = ['tundra', 'taiga', 'permafrost', 'rocky']
SIZE = 176.0
POOL = (0.0, 2.0, 13.0, 8.6)        # x, y, radius, water level
POOL2 = (34.0, -26.0, 6.5, 4.0)
VENTS = [(-26.0, -18.0), (22.0, 20.0), (-12.0, 30.0), (40.0, 4.0)]


def heights(X, Y):
    r = np.hypot(X, Y - 2)
    dome = 9.2 * np.clip(1 - (r / 46.0) ** 2, 0, 1) ** 0.8
    # bare hill north-west
    hill = 18.0 * np.exp(-(((X + 34) / 22.0) ** 2 + ((Y - 40) / 17.0) ** 2))   # in-game fix 2026-11-13: narrower, stays inside
    # soil apron: gentle rolls, ragged edge
    rr = np.hypot(X, Y)
    edge = c2.ragged_radius(X, Y, 62, 7, seed=14, lobes=2.4)      # in-game fix 2026-11-13: was 68 +- 9 (room for the toe)
    apron = (2.5 + 2.0 * c2.fbm2(X, Y, 1 / 18.0, 3, 6)) * tk.smoothstep(edge, edge - 10, rr)
    H = np.maximum(np.maximum(dome, hill), apron)
    H += 0.6 * (c2.fbm2(X, Y, 1 / 5.0, 2, 3) - 0.5) * tk.smoothstep(0.5, 3, H)
    # pools: lip and flat water
    for (px, py, pr, pz) in (POOL, POOL2):
        d = np.hypot(X - px, Y - py)
        lip = (pz + 0.8) * np.exp(-((d - pr - 1.5) / 2.0) ** 2)
        H = np.maximum(H, lip * (d > pr))
        H = np.where(d <= pr, pz, H)
    # little vent cones
    for (vx, vy) in VENTS:
        d = np.hypot(X - vx, Y - vy)
        H = H + 2.2 * np.exp(-(d / 2.6) ** 2)
    return np.where(H < 0.5, -4.5, H)


def shader(S):
    P, N = S['P'], S['N']
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    nz = N[:, 2]
    r = np.hypot(x, y - 2)
    # volcanic soil with moss and low grass
    soil = tk.mix(np.tile(tk.C('#6a6050'), (len(P), 1)), tk.C('#86865a'), tk.smoothstep(0.4, 0.65, tk.fbm(P, 1 / 6.0, 3, 5)))
    soil = tk.mix(soil, tk.C('#9a9468'), tk.smoothstep(0.55, 0.75, tk.fbm(P, 1 / 2.5, 2, 6)) * 0.5)
    hill = tk.mix(np.tile(tk.C('#6a5f55'), (len(P), 1)), tk.C('#857a6c'), tk.fbm(P, 1 / 5.0, 2, 7))
    col = tk.mix(soil, hill, tk.smoothstep(6, 12, z) * (y > 15))
    # sinter: grey-white, with rust-orange and ochre crusts in rings and runnels
    sinter = tk.mix(np.tile(tk.C('#d8d3c4'), (len(P), 1)), tk.C('#bdb7a8'), tk.fbm(P, 1 / 4.0, 3, 9) * 0.8)
    crust = tk.smoothstep(0.52, 0.68, tk.fbm(P * np.array([1.0, 1.0, 0.0]), 1 / 7.0, 3, 11)) * tk.smoothstep(14, 30, r)
    sinter = tk.mix(sinter, tk.C('#bf7a3e'), crust * 0.85)
    sinter = tk.mix(sinter, tk.C('#c9a050'), tk.smoothstep(0.6, 0.75, tk.fbm(P, 1 / 3.0, 2, 12)) * tk.smoothstep(8, 20, r) * 0.6)
    col = tk.mix(col, sinter, tk.smoothstep(52, 42, r + 8 * (tk.fbm(P, 1 / 10.0, 2, 13) - 0.5)))
    # orange-rimmed vents
    for (vx, vy) in VENTS:
        d = np.hypot(x - vx, y - vy)
        col = tk.mix(col, tk.C('#b0602c'), tk.smoothstep(4.5, 2.0, d) * 0.8)
        col = tk.mix(col, tk.C('#3a3330'), tk.smoothstep(1.2, 0.5, d))
    # pools: clear turquoise, deep blue throat, white sinter lip
    for (px, py, pr, pz) in (POOL, POOL2):
        d = np.hypot(x - px, y - py)
        water = tk.ramp(np.clip(d / pr, 0, 1), [(0.0, '#123c8a'), (0.35, '#1e5aa0'), (0.75, '#3caac0'), (1.0, '#6cc8d0')])
        inside = (d <= pr + 0.1) & (z <= pz + 0.05)
        col = np.where(inside[:, None], water, col)
        col = tk.mix(col, tk.C('#ebe8de'), tk.smoothstep(pr + 3.5, pr + 1.0, d) * (~inside) * 0.8)
    col = tk.mix(col, tk.C('#5a5248'), tk.smoothstep(2.2, 0.3, z) * 0.5)                # neutral foot
    ao = PROBE.ao(P, N, radius=18, dirs=10, steps=8, strength=0.6)
    col = col * (0.7 + 0.3 * ao)[:, None]
    return np.clip(col, 0, 1)


def steam_texture(size=256):
    """u across the ribbon, v along it (0 = vent). Dense white water at the base, puffy fading steam above."""
    yy, xx = (np.mgrid[0:size, 0:size] + 0.5) / size
    P = np.stack([xx.ravel() * 4.0, yy.ravel() * 10.0, np.zeros(xx.size)], 1)
    puff = tk.fbm(P, 1.0, 5, 23).reshape(size, size)
    width = 0.17 + 0.22 * yy ** 0.8
    side = np.exp(-((xx - 0.5) / width) ** 2)
    core = tk.smoothstep(0.7, 0.0, yy) * np.exp(-((xx - 0.5) / (0.1 + 0.08 * yy)) ** 2)
    along = tk.smoothstep(0.0, 0.03, yy) * tk.smoothstep(1.0, 0.75, yy)
    a = side * along * (0.45 + 0.7 * tk.smoothstep(0.3, 0.7, puff)) + core * 0.6
    a = np.clip(a, 0, 0.96)
    rgb = np.ones((size, size, 3)) * tk.C('#f2f5f8')
    rgb = rgb * (0.88 + 0.12 * puff)[..., None]
    return np.concatenate([np.clip(rgb, 0, 1), a[..., None]], -1)


def steam():
    parts = []
    t = np.linspace(0, 1, 10)
    px, py, pr, pz = POOL
    path = np.stack([px + 10 * t ** 2, py + 2 * t, pz + 0.3 + 86 * t ** 0.9], 1)
    w = 15 + 46 * t ** 1.1
    for ang in (0, 60, 120):
        parts.append(c2.ribbon(path, w, (np.cos(np.radians(ang)), np.sin(np.radians(ang)))))
    # wisps: second pool and one vent (only the soft upper part of the texture)
    for (wx, wy, wz, h) in ((POOL2[0], POOL2[1], POOL2[3], 22.0), (VENTS[0][0], VENTS[0][1], 3.5, 14.0)):
        t2 = np.linspace(0, 1, 4)
        p2 = np.stack([wx + 5 * t2, wy + 1 * t2, wz + 1 + h * t2], 1)
        for ang in (0, 90):
            parts.append(c2.ribbon(p2, 6 + 10 * t2, (np.cos(np.radians(ang + 30)), np.sin(np.radians(ang + 30))), v0=0.45, v1=1.0))
    return mk.merge(parts)


def build():
    global PROBE
    X, Y = mk.field(44, 44, SIZE)
    # in-game fix 2026-11-13: off the landmark the ground slopes on down below the game's ground (no square plate)
    g = mk.heightfield(c2.toe(X, Y, heights(X, Y)), SIZE, skirt=4.5, uv=False).crease_normals(55)
    g = mk.box_unwrap(g, texels=512, pad_px=3)
    PROBE = tk.HeightProbe(g, res=256)
    img = tk.bake(g, 512, shader, ss=2)
    st = steam()
    print(mk.budget([g, st]), '| charts %d, %.2f texels per unit' % (g.charts, g.texel_density))
    parts = [nifkit.Part('ground', g, NAME + '.dds'),
             nifkit.Part('steam', st, NAME + '_steam.dds', kind='blend', emissive=(0.3, 0.3, 0.3))]
    notes = [
        'Exaggerated: the eruption (86 units, as tall as a game mountain; the real Geysir reached 70 m and today mostly sleeps - its neighbour Strokkur erupts every few minutes to 20-30 m) and the blue of the pool (#123c8a throat to #6cc8d0 rim).',
        'Compromised: the column is static - three crossed ribbons facing the camera (they vanish from the north) with a dense core painted into the alpha; no animation, no splash; vents and the second pool are only hinted with two small wisps.',
        'Only the game can tell: whether the blended column sorts cleanly against units and other blended features and stays readable over permafrost and snow, where white steam meets white ground.',
    ]
    return c2.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1'), NAME + '_steam.dds': (steam_texture(), 'dxt5')},
                     TERRAINS, refs=('everest', 'pamukkale'), notes=notes,
                     btn=dict(terrain='tundra', pitch=22, zoom=0.95, target_z=0.45))


if __name__ == '__main__':
    build()
