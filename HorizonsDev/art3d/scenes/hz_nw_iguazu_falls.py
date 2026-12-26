# -*- coding: utf-8 -*-
"""Iguazu Falls: a wide horseshoe of many falls - a broad brown river spreads over a jungle plateau, pours over a
U-shaped basalt lip in separate white curtains divided by forested buttresses (two tiers on the west arm), into a
gorge that narrows to the south; the Devil's Throat at the closed end of the U is hidden in a dome of spray.

Parts:
  * 'land' (opaque, 512 DXT1): a 50 x 50 skirted grid whose vertices near the lip and the cliff foot are SNAPPED onto
    those contours (_m2_common.snap), so the horseshoe is a clean curve, not a staircase. The U opens to the south
    (towards the camera): every fall faces the player. Plateau 30 high (a third of a game mountain), river at 28.5
    with forested islets, gorge floor water at z = 3; the plateau's east, west and south shoulders fall to a ragged
    edge at z = -4.5.
  * 'spray' (blend, no depth write, 256 DXT5): a half dome of mist (32 x 22 x 20) against the Devil's Throat with a
    faint rainbow arc in its texture.
Brief: HorizonsDev/staging/AN/art_AN.tsv (hz_nw_iguazu_falls): exaggerate the U-shape and the white of the falls.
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

NAME = 'hz_nw_iguazu_falls'
TERRAINS = ['lush', 'grassland', 'muddy']
YC = 8.0           # centre of the horseshoe's round end
RU = 46.0          # lip radius
GORGE_W = 13.0     # half width of the gorge where it leaves the plot (south)
TOPZ = 30.0
RIVER_Z = 28.5
FLOOR_Z = 3.0
FOOT = 6.5         # cliff foot lies FOOT inside the lip (about 76 degrees: the camera sees the curtains)


def lip_d(X, Y):
    """Distance-like coordinate: = RU on the lip, smaller inside the gorge, larger on the plateau."""
    X, Y = np.asarray(X, np.float64), np.asarray(Y, np.float64)
    R = RU - (RU - GORGE_W) * tk.smoothstep(YC, -80.0, Y)
    q_round = np.hypot(X, Y - YC) / RU
    q_arm = np.abs(X) / R
    q = np.where(Y >= YC, q_round, q_arm)
    return q * RU


def lip_point(X, Y):
    """The lip point 'above' (X, Y): projection onto the d = RU contour (for curtains and islets)."""
    d = np.maximum(lip_d(X, Y), 1e-3)
    return X * RU / d, np.where(Y >= YC, YC + (Y - YC) * RU / d, Y)


def islet(X, Y):
    """1 on forested islets / buttresses in the river band, 0 on water. Elongated along the flow."""
    lx, ly = lip_point(X, Y)
    out = lip_d(X, Y) - RU
    n = tk.fbm(tk.p3(lx / 7.0, ly / 7.0, out / 16.0), 1.0, 3, 77).reshape(np.shape(X))
    return tk.smoothstep(0.57, 0.62, n)


def tier(X, Y):
    """1 on the west arm, where the falls drop in two steps."""
    return tk.smoothstep(-8, -20, X) * tk.smoothstep(YC + 18, YC + 2, Y)


def water_mask(X, Y):
    """1 on the upper river (a band along the lip and the inflow channel from the north), 0 on jungle and islets."""
    d = lip_d(X, Y)
    band = tk.smoothstep(RU + 30, RU + 22, d + 6 * (c2.fbm2(X, Y, 1 / 20.0, 2, 6) - 0.5))
    chan = tk.smoothstep(38, 28, np.abs(X - 6 - 0.15 * (Y - 60))) * tk.smoothstep(YC + RU - 10, YC + RU + 5, Y)
    return np.clip(band + chan, 0, 1) * (1 - islet(X, Y)) * (d >= RU - 0.01)


def heights(X, Y):
    d = lip_d(X, Y)
    r = np.hypot(X, Y)
    edge = c2.ragged_radius(X, Y, 72, 5, seed=3, lobes=2.2)       # in-game fix 2026-11-13: was 84 (room for the toe)
    # plateau shoulders fall to the edge on the east, west and south; to the north it runs on (the river comes in)
    edge_eff = edge + 14 * tk.smoothstep(20, 70, Y)          # in-game fix 2026-11-13: was + 36 (plateau reached the east and west plot edges)
    shoulder = tk.smoothstep(edge_eff, edge_eff - 24, r) * tk.smoothstep(80, 66, Y)
    jungle = TOPZ + 2.0 + 2.5 * c2.fbm2(X, Y, 1 / 6.0, 3, 5)
    isl = islet(X, Y)
    water = water_mask(X, Y)
    plateau = jungle + (RIVER_Z - jungle) * water
    plateau = plateau * shoulder
    # the gorge: cliff from the lip to the foot, two tiers on the west arm
    t2 = tier(X, Y)
    inner = np.interp(d, [0, RU - FOOT - 0.01, RU - FOOT, RU], [FLOOR_Z, FLOOR_Z, FLOOR_Z, TOPZ])
    step = np.interp(d, [0, RU - 10.5, RU - 9.5, RU - 3.0, RU - 2.2, RU], [FLOOR_Z, FLOOR_Z, 15.0, 15.0, TOPZ - 1, TOPZ])
    inner = inner * (1 - t2) + step * t2
    lipz = np.where(isl > 0.5, TOPZ + 1.0, RIVER_Z)
    inner = np.where(d >= RU - 0.01, lipz, inner)
    H = np.where(d < RU, inner * shoulder, plateau)              # the gorge leaves the plot under the ground
    return np.where(H < 0.8, -4.5, H)


def warp(X, Y):
    return c2.snap(X, Y, lip_d, [RU, RU - FOOT, RU - 9.5, RU - 3.0], reach=1.6)


def shader(S):
    P, N = S['P'], S['N']
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    nz = N[:, 2]
    d = lip_d(x, y)
    isl = islet(x, y)
    # canopy: mottled greens of crowns
    crowns = tk.fbm(P, 1 / 2.2, 3, 41)
    canopy = tk.ramp(crowns, [(0.2, '#28562c'), (0.5, '#3c7a38'), (0.8, '#5c9a44')])
    canopy = canopy * (0.85 + 0.25 * tk.fbm(P, 1 / 9.0, 2, 42))[:, None]
    # river: broad and brown, rapids near the lip
    riv = tk.mix(np.tile(tk.C('#9a6c40'), (len(P), 1)), tk.C('#b08454'), tk.fbm(P, 1 / 8.0, 2, 3))
    riv = tk.mix(riv, tk.C('#c8a880'), tk.smoothstep(0.6, 0.75, tk.fbm(P * np.array([0.4, 0.4, 1.0]), 1 / 2.0, 2, 2)) * 0.5)
    rap = tk.smoothstep(RU + 5, RU + 0.5, d) * tk.smoothstep(0.4, 0.6, tk.fbm(P, 1 / 1.5, 2, 4) + 0.15)
    riv = tk.mix(riv, tk.C('#efece4'), rap * 0.85)
    wm = water_mask(x, y) * (z < RIVER_Z + 2.0) * (z > RIVER_Z - 3.0)
    col = tk.mix(canopy, riv, tk.smoothstep(0.35, 0.65, wm))
    # cliffs: dark basalt with clinging green; white curtains wherever water stands above the lip
    cliff = (nz < 0.6) & (d < RU + 0.5)
    basalt = tk.mix(np.tile(tk.C('#4b413c'), (len(P), 1)), tk.C('#5c5048'), tk.fbm(P, 1 / 3.0, 2, 9))
    basalt = tk.mix(basalt, tk.C('#2f5a2c'), tk.smoothstep(0.5, 0.7, tk.fbm(P, 1 / 2.5, 2, 10)) * 0.7)
    streak = tk.fbm(P * np.array([1.0, 1.0, 0.1]), 1 / 1.6, 3, 12)
    curtain = tk.mix(np.tile(tk.C('#f8f8f4'), (len(P), 1)), tk.C('#d2dad6'), tk.smoothstep(0.5, 0.8, streak) * 0.5)
    wet = (1 - isl) * tk.smoothstep(0.25, 0.4, streak + 0.25)
    cl = tk.mix(basalt, curtain, wet)
    col = np.where(cliff[:, None], cl, col)
    # the west arm's middle ledge: falls continue over it (white water) where the curtain is
    ledge = (np.abs(z - 15.0) < 0.6) & (nz > 0.8) & (tier(x, y) > 0.5)
    col = np.where(ledge[:, None], tk.mix(canopy, curtain, wet), col)
    # gorge floor: dark brown-green water, white foam at the foot of the falls
    floor = (z < FLOOR_Z + 0.4) & (d < RU)
    gw = tk.mix(np.tile(tk.C('#55583c'), (len(P), 1)), tk.C('#6c6a48'), tk.fbm(P, 1 / 6.0, 2, 14))
    foam = tk.smoothstep(RU - FOOT - 16, RU - FOOT - 1.0, d) * tk.smoothstep(0.3, 0.5, tk.fbm(P, 1 / 2.2, 2, 15) + 0.1)
    gw = tk.mix(gw, tk.C('#eef0ea'), foam * 0.9)
    col = np.where(floor[:, None], gw, col)
    col = tk.mix(col, tk.C('#3e4a30'), tk.smoothstep(3.0, 0.5, z) * (d > RU) * 0.6)   # dark foot at the edge
    ao = PROBE.ao(P, N, radius=22, dirs=10, steps=8, strength=0.7)
    col = col * (0.62 + 0.38 * ao)[:, None]
    return np.clip(col, 0, 1)


def spray_texture(size=256):
    """Mapped as seen from the south: u = east-west across the dome, v = height (0 at the top, 1 at the water)."""
    yy, xx = (np.mgrid[0:size, 0:size] + 0.5) / size
    qx, qy = (xx - 0.5) * 2, (1 - yy)                          # qy = 0 at the water, 1 at the top of the dome
    P = np.stack([xx.ravel() * 6, yy.ravel() * 4, np.zeros(xx.size)], 1)
    n = tk.fbm(P, 1.0, 5, 31).reshape(size, size)
    a = tk.smoothstep(1.0, 0.55, np.abs(qx)) * tk.smoothstep(1.0, 0.45, qy) * (0.55 + 0.5 * tk.smoothstep(0.3, 0.7, n))
    rgb = np.ones((size, size, 3)) * tk.C('#f3f6f6')
    # faint rainbow arc across the spray
    ra = np.hypot(qx, qy + 0.35)
    arc = np.exp(-((ra - 0.8) / 0.06) ** 2)
    hue = np.clip((ra - 0.7) / 0.2, 0, 1)
    rain = tk.ramp(hue.ravel(), [(0.0, '#8a6cd8'), (0.25, '#5aa0e8'), (0.5, '#6cd070'), (0.75, '#f0d860'), (1.0, '#f08050')]).reshape(size, size, 3)
    rgb = rgb * (1 - 0.45 * arc[..., None]) + rain * 0.45 * arc[..., None]
    return np.concatenate([np.clip(rgb, 0, 1), np.clip(a * 0.9, 0, 1)[..., None]], -1)


def spray():
    m = mk.dome(28.0, 18.0, 30.0, seg=20, rings=6, z0=FLOOR_Z)
    m.translate(0, YC + RU - 18.0, 0)
    m.uv = np.stack([(m.v[:, 0] + 28.0) / 56.0, 1.0 - (m.v[:, 2] - FLOOR_Z) / 30.0], 1)
    m.n = np.tile([0.0, 0.0, 1.0], (m.nvert, 1))
    return m


def build():
    global PROBE
    xs = np.linspace(-88, 88, 50)
    # in-game fix 2026-11-13: off the landmark the ground slopes on down below the game's ground (no square block)
    g = c2.grid_mesh(xs, xs, lambda X, Y: c2.toe(X, Y, heights(X, Y)), skirt=4.5, warp=warp)
    g.crease_normals(50)
    g = mk.box_unwrap(g, texels=512, pad_px=3)
    PROBE = tk.HeightProbe(g, res=256)
    img = tk.bake(g, 512, shader, ss=2)
    sp = spray()
    print(mk.budget([g, sp]), '| charts %d, %.2f texels per unit' % (g.charts, g.texel_density))
    parts = [nifkit.Part('land', g, NAME + '.dds'),
             nifkit.Part('spray', sp, NAME + '_spray.dds', kind='blend', emissive=(0.3, 0.3, 0.3))]
    notes = [
        'Exaggerated: the horseshoe (92 units across, its round end against the north of the plot and its open end towards the camera, so every curtain faces the player), the whiteness and number of the curtains, the 27-unit drop.',
        'Compromised: the real falls are a 2.7 km chain on two countries\' sides in an irregular hook, not a neat U; the two tiers are shown only on the west arm; the spray is one static half dome; the upper river is cut where the plateau dips at the north edge of the plot.',
        'Only the game can tell: whether the blended spray dome sorts well against the white curtains and units in the gorge, and how a plateau 30 units high sits among flat lush and muddy plots.',
    ]
    return c2.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1'), NAME + '_spray.dds': (spray_texture(), 'dxt5')},
                     TERRAINS, refs=('everest', 'pamukkale'), notes=notes,
                     btn=dict(terrain='lush', pitch=42, zoom=1.2, target_z=0.4))


if __name__ == '__main__':
    build()
