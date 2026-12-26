# -*- coding: utf-8 -*-
"""Matterhorn: the lone four-faced horn with its bent summit, on a skirt of glaciers.

One part (opaque, 512 DXT1): a polar heightfield centred on the summit (72 spokes x 28 rings, so the four ridges run
exactly along spokes and stay knife-sharp). The faces follow a concave horn profile (steep at the top, easing at the
foot); the four ridges point north, east, south and west, so the game camera (looking north) sees the south ridge
in the middle with the sunlit south-east face on its right and the shadowed south-west face on its left - the
two-tone look of the Zermatt view. The top 30 units bend west and back: the crooked tip. Glaciers fill the four
cirques at the feet of the faces, moraine grey runs out to a ragged edge that sinks to z = -4.5.
Brief: HorizonsDev/staging/AN/art_AN.tsv (hz_nw_matterhorn): 0.8 plot footprint, 1.3x a game mountain, 60-degree
faces, snow streaks, glaciers to the edges, one corner of alpine meadow.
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

NAME = 'hz_nw_matterhorn'
TERRAINS = ['tundra', 'taiga', 'permafrost', 'jagged', 'rocky']
TOP = 116.0          # summit before the bend (Everest's model 114; the brief asks 1.3x a game mountain)
D = 59.0            # face distance at which the horn profile reaches the ground
APEX = (-2.0, 4.0)   # the summit stands a little west and north of the plot centre
RMAX = 84.0
GLACIER_TOP = 30.0


def heights(X, Y):
    x, y = X - APEX[0], Y - APEX[1]
    r = np.hypot(x, y)
    a = np.arctan2(y, x)
    d = (np.abs(x) + np.abs(y)) / np.sqrt(2.0)                  # faces facing NE / NW / SW / SE, ridges along the axes
    d = d + (r - d) * 0.35 * tk.smoothstep(34, 74, r)             # round the foot so the ridge spurs stay inside the plot
    # asymmetry of the Zermatt view: the west side (left on screen) steep and concave, the east ridge long
    d = d * (1.03 - 0.16 * np.cos(a)) * (1 + 0.05 * np.sin(2 * a + 0.7))
    zp = TOP * np.clip(1 - d / D, 0, 1) ** 1.55                   # concave horn profile
    # the Hornli shoulder: a flatter step on the east ridge around z = 55
    east = tk.smoothstep(0.2, 0.8, np.cos(a))
    zp = zp + 7.0 * np.exp(-((zp - 52) / 9.0) ** 2) * east
    rough = c2.ridged2(X, Y, 1 / 9.0, 3, 7) - 0.5
    # ribs and couloirs running down the faces: noise along the angle, stretched along the fall line
    ribs = tk.ridged(tk.p3(np.cos(a) * 4, np.sin(a) * 4, r / 40.0), 1.0, 2, 13).reshape(np.shape(X)) - 0.5
    face = tk.smoothstep(4, 20, zp) * (1 - tk.smoothstep(98, 112, zp))
    zp = zp + (3.0 * rough + 4.5 * ribs) * face
    # glaciers in the four cirques at the feet of the faces (diagonals), rock spurs along the ridges; ragged edge
    edge = c2.ragged_radius(X, Y, 67, 6, seed=5, lobes=2.2)   # in-game fix 2026-11-13: was 74 +- 7
    rr = np.hypot(X, Y)
    t = np.clip((edge - rr) / 44.0, 0, 1)
    cirque = 0.55 + 0.45 * np.cos(4 * (a - np.pi / 4))
    gl = GLACIER_TOP * cirque * t ** 1.7 + 1.2 * (c2.fbm2(X, Y, 1 / 12.0, 2, 9) - 0.5) * (t > 0)
    H = np.maximum(zp, gl)
    # review 2026-11-13 (r6-3d): sink the off-landmark ground to -34 (was -4.5) - the wonder may stand on a hills
    # plot whose ground falls up to ~30 units towards the plot edge; a -4.5 apron would hang above it
    return np.where(H < 0.8, -34.0, H)


def bend(m):
    """Crook the tip: the top 34 units lean west and back (north), the very top overhangs a little."""
    z = m.v[:, 2]
    t = np.clip((z - 70) / (TOP - 70), 0, 1) ** 2.2
    m.v[:, 0] += -12.0 * t
    m.v[:, 1] += 5.0 * t
    m.v[:, 2] -= 4.0 * t                                          # the bent tip sags a little
    return m


def build_mesh():
    # in-game fix 2026-11-13: off the landmark the ground slopes on down below the game's ground (c2.toe; outermost ring stays at -34)
    m = c2.polar_mesh(lambda X, Y: c2.toe(X, Y, heights(X, Y), rim_last=72), RMAX, n_theta=72, n_r=28, r_pow=1.0, cx=APEX[0], cy=APEX[1])
    m = bend(m)
    m.smooth_normals()
    m.crease_normals(42)
    return m


def shader(S):
    P, N = S['P'], S['N']
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    rr = np.hypot(x, y)
    nz = N[:, 2]
    zn = z + 4 * (tk.fbm(P, 1 / 22.0, 2, 3) - 0.5)
    # rock: dark grey-brown gneiss with lighter grey bands
    rock = tk.bands(zn, [30, 48, 70, 88], ['#6a5e55', '#7d746c', '#5e534b', '#746a62', '#594e47'], soft=4.0)
    rock = rock * (0.8 + 0.36 * tk.fbm(P, 1 / 4.0, 3, 21))[:, None]
    # snow: irregular streaks stretched along the contours (ledges and gullies catch it), sparse on the steep faces
    patch = tk.fbm(P * np.array([0.35, 0.35, 2.2]), 1 / 8.0, 4, 31)
    gully = tk.ridged(P * np.array([1.0, 1.0, 0.25]), 1 / 7.0, 2, 77)
    snow_amt = tk.smoothstep(0.64, 0.72, patch + 0.1 * gully) * tk.smoothstep(0.25, 0.5, nz)
    snow_amt = np.maximum(snow_amt, tk.smoothstep(0.8, 0.93, nz) * 0.9)               # anything flattish holds snow
    snow_amt = np.maximum(snow_amt, tk.smoothstep(98, 106, z) * tk.smoothstep(0.1, 0.4, nz) * 0.9)  # summit snow
    col = tk.mix(rock, tk.C('#eef1f6'), np.clip(snow_amt, 0, 1))
    # glaciers: the cushion below GLACIER_TOP, white with blue-grey crevasses, grey moraine at the edge
    gl = tk.smoothstep(GLACIER_TOP + 3, GLACIER_TOP - 3, z) * tk.smoothstep(0.35, 0.6, nz)
    crev = tk.smoothstep(0.55, 0.75, tk.ridged(P * np.array([1.0, 1.0, 0.2]), 1 / 6.0, 2, 44))
    ice = tk.mix(np.tile(tk.C('#eef2f7'), (len(P), 1)), tk.C('#b4c4d4'), crev * 0.55)
    col = tk.mix(col, ice, gl)
    mor = tk.smoothstep(9, 2, z) * tk.smoothstep(0.3, 0.6, tk.fbm(P, 1 / 9.0, 3, 50) + 0.25)
    col = tk.mix(col, tk.C('#8c8780'), np.clip(mor + tk.smoothstep(3, -2, z), 0, 1))
    # one corner of alpine meadow (south-east foot)
    meadow = tk.smoothstep(34, 16, np.hypot(x - 50, y + 46)) * tk.smoothstep(10, 3, z)
    meadow = meadow * tk.smoothstep(0.35, 0.55, tk.fbm(P, 1 / 7.0, 3, 61) + 0.1)
    col = tk.mix(col, tk.C('#62784a'), meadow * 0.8)
    ao = PROBE.ao(P, N, radius=30, dirs=10, steps=8, strength=0.8)
    col = col * (0.6 + 0.4 * ao)[:, None]
    return np.clip(col, 0, 1)


def build():
    global PROBE
    m = build_mesh()
    m = mk.box_unwrap(m, texels=512, pad_px=3)
    PROBE = tk.HeightProbe(m, res=256)
    img = tk.bake(m, 512, shader, ss=2)
    print(mk.budget(m), '| charts %d, %.2f texels per unit' % (m.charts, m.texel_density))
    notes = [
        'Exaggerated: steepness (faces about 65 degrees at the top, 1.35-power concave profile), the crook of the tip (top 34 units bent 9 west / 4 north) and the two-tone of the faces (ridges aligned so the game sun lights the south-east face and leaves the south-west face dark).',
        'Compromised: the real faces point roughly to the compass points with the Hornli ridge to the north-east; here a ridge faces the camera so the Zermatt two-tone view is what the player sees; the glaciers are one cushion around the foot rather than separate cirque glaciers.',
        'Only the game can tell: whether 113 units of horn next to real terrain peaks (about 85) reads as the tallest thing on the map without towering absurdly, and how the white glacier foot meets taiga and tundra ground blending.',
    ]
    return c2.finish(NAME, [nifkit.Part('matterhorn', m, NAME + '.dds')], {NAME + '.dds': (img, 'dxt1')},
                     TERRAINS, refs=('everest', 'fuji'), notes=notes,
                     btn=dict(terrain='rocky', pitch=22, zoom=0.95, target_z=0.5))


if __name__ == '__main__':
    build()
