# -*- coding: utf-8 -*-
"""Ha Long Bay: a cluster of steep limestone karst towers with jungle tops rising from jade water.

Water plot (COAST_TROPICAL, COAST): the origin is the water surface; the game draws the water (alpha 0.5) over
everything below z = 0. One opaque part, one 512 DXT1 texture.
* Two big humped massifs (62 and 54 high) and nine small towers (16-34) at uneven spacing - some in tight groups,
  a few leaning hard - rise from z = -6, each with an undercut notch at the waterline and near-vertical sides; one is a sea arch open to
  the camera (south), one has a dark cave mouth on its south face.
* Rock: pale grey-white limestone with black rain streaks; dense dark-green jungle on the tops and ledges.
* No water sheet of our own (see README, water landmarks): the jade colour comes from an opaque sea-floor shelf
  of pale green sand at -5 .. -20 under the islets, seen through the game's water; its rim fades to the colour of
  the coast's own sea floor so no edge shows.
* A small junk with ochre-red batten sails between the islets for scale.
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

NAME = 'hz_nw_ha_long_bay'
TOWER = [(0.0, 0.95), (0.10, 0.78), (0.16, 0.9), (0.3, 1.0), (0.55, 0.95), (0.8, 0.86), (1.0, 0.7)]
DOME = [(0.0, 1.0), (0.14, 0.86), (0.22, 1.0), (0.45, 0.97), (0.7, 0.85), (0.9, 0.66), (1.0, 0.5)]
# x, y, radius, height, profile, (sx, sy), rotation, lean (top offset as a fraction of the height)
# two big massifs, a scatter of small towers - some in tight groups, a few leaning hard - at uneven spacing
ISLETS = [(-40, 42, 19.0, 62, TOWER, (1.0, 0.8), 10, 0.04), (44, 20, 17.0, 54, TOWER, (0.85, 1.0), 40, 0.05),
          (6, 54, 6.0, 30, TOWER, (1.0, 1.0), 0, 0.18), (17, 42, 4.5, 22, TOWER, (1.0, 1.0), 0, 0.12),
          (-72, -6, 5.5, 26, TOWER, (1.0, 0.9), 0, 0.2), (-48, -40, 7.5, 34, DOME, (1.0, 0.9), 20, 0.06),
          (-34, -56, 4.5, 18, DOME, (1.0, 1.0), 0, 0.1), (64, -40, 6.0, 28, TOWER, (1.0, 1.0), 0, 0.22),
          (36, -32, 4.0, 16, TOWER, (1.0, 1.0), 0, 0.1), (72, 66, 5.0, 22, DOME, (1.0, 1.0), 0, 0.08),
          (-14, 8, 5.0, 24, TOWER, (1.0, 1.0), 0, 0.15)]
HUMPS = {0: 2, 1: 2, 5: 1}
CAVE = 1
ARCH = (-4.0, -36.0)
JUNK = (16.0, -64.0)


def arch(x, y):
    legs = []
    for dx, sd in ((-9.5, 3), (9.5, 4)):
        s = m3.stack(5.2, 30, TOWER, seg=8, cap=None, seed=200 + sd, jitter=0.1)
        s.translate(x + dx, y, 0)
        legs.append(s)
    top = mk.ellipsoid(15.5, 7.0, 9.0, seg=12, rings=6)
    top = mk.displace(top, 1.2, 1 / 6.0, 2, seed=5)
    top.translate(x, y, 27)
    cap = mk.dome(11.0, 5.5, 7.5, seg=10, rings=3)
    cap.translate(x, y, 31)
    return mk.merge(legs + [top, cap])


def build_mesh():
    parts = []
    for i, (x, y, r, h, prof, (sx, sy), rot, lean_f) in enumerate(ISLETS):
        s = m3.stack(r, h, prof, seg=11, cap='dome', cap_h=0.62 if prof is TOWER else 0.75, seed=10 + i, sx=sx,
                     sy=sy, rot=rot, noise=2.4 if r > 8 else 1.4, noise_scale=1 / 6.0, jitter=0.18)
        lean = math.radians(57 * i + 20)
        tz = np.clip(s.v[:, 2] / h, 0, 1.3) ** 2
        s.v[:, 0] += lean_f * h * tz * math.cos(lean)              # towers lean (a few hard)
        s.v[:, 1] += lean_f * h * tz * math.sin(lean)
        s.smooth_normals()
        s.translate(x, y, 0)
        parts.append(s.colors((0.3, i / 20.0, 0, 1)))
        for k in range(HUMPS.get(i, 0)):                 # big massifs: lower humps, lumpy, not tin cans
            a = math.radians(40 + 97 * i + 150 * k)
            hx, hy = x + 0.9 * r * math.cos(a), y + 0.9 * r * math.sin(a)
            hs = m3.stack(r * (0.6 - 0.1 * k), h * (0.7 - 0.15 * k), DOME, seg=10, cap='dome', cap_h=0.7,
                          seed=60 + i + 7 * k, noise=2.0, noise_scale=1 / 6.0, jitter=0.18)
            hs.translate(hx, hy, 0)
            parts.append(hs.colors((0.3, (i + 0.5) / 20.0, 0, 1)))
    parts.append(arch(*ARCH).colors((0.3, 0.9, 0, 1)))
    fl = m3.shelf(86, z_in=-5.5, z_out=-30, seg=40, rings=7, wob=0.1, seed=3)
    parts.append(fl.colors((0.0, 0, 0, 1)))
    j = m3.junk(1.35)
    j.rotate_z(15)
    j.translate(JUNK[0], JUNK[1], 0)
    parts.append(j)
    m = mk.merge(parts)
    m.v[:, :2] = np.clip(m.v[:, :2], -88, 88)
    return m


def shader(S):
    P, N, C = S['P'], S['N'], S['C']
    kind, idx = C[:, 0], C[:, 1]
    K = len(P)
    z = P[:, 2]
    # limestone: pale grey, black rain streaks running down from the jungle, a dark wet band and notch at the waterline
    streak = tk.fbm(P * np.array([1.0, 1.0, 0.07]), 1 / 2.0, 3, 7)
    rock = np.tile(tk.C('#a8a397'), (K, 1)) * (0.88 + 0.2 * tk.fbm(P, 1 / 5.0, 3, 8))[:, None]
    rock = tk.mix(rock, tk.C('#4a4844'), tk.smoothstep(0.58, 0.75, streak) * 0.8)
    rock = tk.mix(rock, tk.C('#5c5a50'), tk.smoothstep(3.0, 0.5, z) * 0.75)
    # jungle: tops and ledges, plus clinging patches on the walls (more of them higher up)
    top = np.maximum(tk.smoothstep(0.12, 0.4, N[:, 2]), tk.smoothstep(0.55, 0.62, tk.fbm(P, 1 / 3.0, 2, 35)) * tk.smoothstep(20, 34, z))
    cling = tk.smoothstep(0.48, 0.62, tk.fbm(P, 1 / 4.0, 3, 31)) * tk.smoothstep(3, 18, z)
    jung = tk.mix(np.tile(tk.C('#2f5e2a'), (K, 1)), tk.C('#1d3f1c'), tk.smoothstep(0.4, 0.65, tk.fbm(P, 1 / 2.2, 2, 33)))
    rock = tk.mix(rock, jung, np.maximum(top * tk.smoothstep(2, 6, z), cling * 0.9))
    # the cave mouth on the south face of one islet
    cx, cy = ISLETS[CAVE][0], ISLETS[CAVE][1]
    cave = (np.abs(idx - CAVE / 20.0) < 0.01) * tk.smoothstep(-0.2, -0.6, N[:, 1]) * \
        tk.smoothstep(5.0, 3.5, np.abs(P[:, 0] - cx)) * tk.smoothstep(10.0, 7.0, z) * (z > -2)
    rock = tk.mix(rock, tk.C('#0e0e0c'), cave)
    # sea floor shelf: pale jade sand (seen through the water), fading to the sea floor's own colour at the rim
    rr = np.hypot(P[:, 0], P[:, 1])
    sand = tk.mix(np.tile(tk.C('#5fb878'), (K, 1)), tk.C('#4aa070'), tk.fbm(P, 1 / 10.0, 3, 41))
    sand = tk.mix(sand, tk.C('#18505c'), tk.smoothstep(38, 74, rr + 24 * (tk.fbm(P, 1 / 18.0, 2, 42) - 0.5)))
    # junk: dark wood hull, ochre-red sails with dark battens
    hull = np.tile(tk.C('#3a2618'), (K, 1))
    sail = np.tile(tk.C('#c0582f'), (K, 1)) * (0.8 + 0.2 * (np.sin(P[:, 2] * 3.2) > -0.6))[:, None]
    col = sand
    col = tk.mix(col, rock, tk.smoothstep(0.2, 0.28, kind) * tk.smoothstep(0.5, 0.4, kind))
    col = tk.mix(col, hull, tk.smoothstep(0.85, 0.88, kind) * tk.smoothstep(0.93, 0.91, kind))
    col = tk.mix(col, sail, tk.smoothstep(0.92, 0.94, kind))
    ao = PROBE.ao(P, N, radius=24, dirs=10, steps=8, strength=0.6)
    col = col * (0.6 + 0.4 * ao)[:, None]
    return np.clip(col, 0, 1)


def build():
    global PROBE
    m = build_mesh()
    m = mk.box_unwrap(m, texels=512, pad_px=3)
    PROBE = tk.HeightProbe(m, res=320, ground=-30.0)
    img = tk.bake(m, 512, shader, ss=2)
    m.c = None
    print(mk.budget(m), '| charts %d, %.2f texels per unit' % (m.charts, m.texel_density))
    parts = [nifkit.Part('karst', m, NAME + '.dds', kind='opaque')]
    return landmark.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1')}, terrain=['coast_tropical', 'coast'],
                           refs=['krakatoa', 'sugarloaf'])


if __name__ == '__main__':
    build()
