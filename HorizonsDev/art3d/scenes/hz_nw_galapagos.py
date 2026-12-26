# -*- coding: utf-8 -*-
"""Galapagos: three small volcanic islands - a broad shield volcano with a summit crater, a steep ochre tuff cone
breached by the sea, a flat islet of black lava - with turquoise shallows, a white beach and surf.

Water plot (COAST_TROPICAL, SEA_TROPICAL): the origin is the water surface; the game draws the water (alpha 0.5).
* Part 'islands' (opaque, 512 DXT1): one heightfield over the whole plot. Above z = 0 the islands; below it the sea
  floor itself: shallow shelves of bright aqua sand round every shore (they read turquoise through the game's water),
  sloping down to -22 at the plot's rim where the colour fades to the sea floor's own. No water sheet of our own.
  The shield is 90 across and 28 high (a third of a game mountain), the tuff cone 26 high with its crater wall
  broken open to the south-east so the sea runs in. Black lava, rust-red cinder streaks, ochre tuff, grey-green
  scrub and cactus specks on the lower slopes, a white sand beach on the shield's south shore. Three giant
  tortoises (dark domes, exaggerated to 7 units) graze on the shield's southern slope.
* Part 'surf' (blended, 256 DXT5, z 1.0, no depth write): rings of white surf hugging each coastline, its alpha
  painted from the same height function so it follows the shore exactly.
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

NAME = 'hz_nw_galapagos'
SIZE = 176.0
SHIELD = (-24.0, 6.0, 44.0, 30.0)      # x, y, radius at sea level, height
CONE = (48.0, 46.0, 25.0, 26.0)
FLAT = (44.0, -42.0, 19.0, 4.5)
BREACH = math.radians(-40.0)           # the tuff cone opens to the south-east
TORTOISES = [(-30, -22), (-14, -26), (-40, -14)]


def _n(X, Y, s, seed, o=3):
    return tk.fbm(tk.p3(X, Y), s, o, seed).reshape(np.shape(X))


def heights(X, Y):
    X, Y = np.asarray(X, float), np.asarray(Y, float)
    # shield volcano: gently convex, a small crater at the top
    x0, y0, R, h = SHIELD
    a0 = np.arctan2(Y - y0, X - x0)
    lobes = 1 + 0.13 * np.sin(3 * a0 + 1.0) + 0.08 * np.sin(5 * a0 + 2.3) + 0.05 * np.sin(8 * a0)
    r = np.hypot((X - x0) / 1.0, (Y - y0) / 0.86) / lobes * (1 + 0.3 * (_n(X, Y, 1 / 22.0, 3) - 0.5))
    shield = h * (1 - (r / R) ** 1.25)
    shield -= 8.0 * tk.smoothstep(10.5, 5.0, r)                                  # summit crater
    shield += 1.5 * tk.smoothstep(13, 10.5, r) * tk.smoothstep(5, 10.5, r)        # its rim
    # tuff cone: steep, a wide crater, the rim broken down below the sea on the south-east side
    x1, y1, R1, h1 = CONE
    r1 = np.hypot(X - x1, Y - y1)
    a1 = np.arctan2(Y - y1, X - x1)
    cone = h1 * (1 - (r1 / R1) ** 1.15)
    rim = 13.5
    cone = np.where(r1 < rim, h1 * (1 - (rim / R1) ** 1.15) - (rim - r1) * 1.7, cone)
    gap = np.exp(-((np.angle(np.exp(1j * (a1 - BREACH)))) / 0.75) ** 2)
    cone = cone - gap * tk.smoothstep(R1 * 1.1, R1 * 0.75, r1) * 24.0
    # flat lava islet: an irregular low pancake
    x2, y2, R2, h2 = FLAT
    r2 = np.hypot((X - x2) / 1.3, (Y - y2) / 0.8) * (1 + 0.25 * (_n(X, Y, 1 / 12.0, 7) - 0.5))
    flat = h2 * tk.smoothstep(R2, R2 * 0.7, r2) + (-14) * tk.smoothstep(R2, R2 * 1.8, r2) - 2.0 * tk.smoothstep(R2 * 0.7, R2, r2)
    H = np.maximum(np.maximum(shield, cone), flat)
    # shallow shelves: bright sand a few units down round every shore, then the drop to the sea floor
    d = np.minimum(np.minimum(r - R, r1 - R1), (r2 - R2) * 1.0)
    shelf = -3.0 - 0.35 * np.clip(d, 0, None) - 0.012 * np.clip(d, 0, None) ** 2
    H = np.maximum(H, shelf)
    H += 0.8 * (_n(X, Y, 1 / 7.0, 11) - 0.5)
    # beyond a ragged round rim everything drops below the terrain's sea floor (about -24): no square shows
    edge = np.maximum(np.hypot(X, Y) * (1 + 0.16 * (_n(X, Y, 1 / 25.0, 13) - 0.5)), np.maximum(np.abs(X), np.abs(Y)) + 4)
    H = H * (1 - tk.smoothstep(62, 84, edge)) + (-30.0) * tk.smoothstep(62, 84, edge)
    return np.clip(H, -30.0, None)


def ground():
    X, Y = mk.field(50, 50, SIZE)
    H = heights(X, Y)
    return mk.heightfield(H, SIZE, skirt=2.0, uv=False).crease_normals(55).colors((0.0, 0, 0, 1))


def tortoises():
    out = []
    for i, (x, y) in enumerate(TORTOISES):
        z = float(heights(np.array([x]), np.array([y]))[0])
        shell = mk.dome(3.6, 2.9, 2.6, seg=8, rings=3, z0=z - 0.2)
        head = mk.ellipsoid(1.0, 0.8, 0.8, seg=6, rings=3)
        head.translate(3.6, 0, z + 0.9)
        t = mk.merge([shell, head])
        t.v[:, :2] -= [0, 0]
        t.rotate_z(60 * i + 20)
        t.translate(x, y, 0)
        out.append(t.colors((1.0, 0, 0, 1)))
    return mk.merge(out)


def surf():
    rings = []
    for (x, y, R, h), sx, sy in ((SHIELD, 1.0, 0.86), (CONE, 1.0, 1.0), (FLAT, 1.3, 0.8)):
        rg = mk.ring(R * 0.72, R * 1.32, seg=36, z=1.0)
        rg.v[:, 0] = rg.v[:, 0] * sx + x
        rg.v[:, 1] = rg.v[:, 1] * sy + y
        rings.append(rg)
    m = mk.merge(rings)
    m.uv = np.stack([(m.v[:, 0] + 88) / 176.0, (88 - m.v[:, 1]) / 176.0], 1)
    m.n = np.tile([0.0, 0.0, 1.0], (m.nvert, 1))
    return m


def surf_texture(size=256):
    yy, xx = (np.mgrid[0:size, 0:size] + 0.5) / size
    X, Y = xx * 176 - 88, 88 - yy * 176
    H = heights(X, Y)
    n = _n(X * 3, Y * 3, 1 / 6.0, 21)
    # white water just off the shore (water side), fading out over the shelf, broken by noise
    a = tk.smoothstep(-4.5, -1.2, H) * tk.smoothstep(1.2, 0.0, H)
    a = a * (0.55 + 0.45 * tk.smoothstep(0.35, 0.65, n)) * 0.95
    img = np.zeros((size, size, 4))
    img[..., :3] = tk.C('#eef6f6') * (0.92 + 0.08 * n)[..., None]
    img[..., 3] = np.clip(a, 0, 1)
    return img


def shader(S):
    P, N, C = S['P'], S['N'], S['C']
    kind = C[:, 0]
    K = len(P)
    z = P[:, 2]
    X, Y = P[:, 0], P[:, 1]
    r_s = np.hypot((X - SHIELD[0]), (Y - SHIELD[1]) / 0.86)
    r_c = np.hypot(X - CONE[0], Y - CONE[1])
    on_cone = tk.smoothstep(CONE[2] * 1.15, CONE[2] * 0.9, r_c)
    # lava: black and very dark brown, rust-red cinder streaks running down the shield
    lava = tk.mix(np.tile(tk.C('#25201e'), (K, 1)), tk.C('#3a2c26'), tk.fbm(P, 1 / 5.0, 3, 3))
    ang = np.arctan2(Y - SHIELD[1], X - SHIELD[0])
    cinder = tk.smoothstep(0.56, 0.7, tk.fbm(tk.p3(np.cos(ang) * 3 + X / 25.0, np.sin(ang) * 3 + Y / 25.0, r_s / 18.0), 1.0, 4, 5))
    lava = tk.mix(lava, tk.C('#8a4329'), cinder * tk.smoothstep(8, 16, z) * 0.75)
    lava = tk.mix(lava, tk.C('#1a1615'), tk.smoothstep(22, 26, z + 0 * r_s) * tk.smoothstep(10, 6, r_s))  # crater
    # tuff cone: layered ochre-brown
    tuff = tk.bands(z + 2 * tk.fbm(P, 1 / 9.0, 2, 8), [5, 9, 14, 19], ['#8a6640', '#a07c50', '#8e6a44', '#a88658', '#977248'], soft=2)
    land = tk.mix(lava, tuff, on_cone * tk.smoothstep(0.5, 2.5, z))
    r_f = np.hypot((X - FLAT[0]) / 1.3, (Y - FLAT[1]) / 0.8)
    pahoe = tk.smoothstep(0.45, 0.7, tk.ridged(P, 1 / 4.0, 3, 61)) * tk.smoothstep(FLAT[2] * 1.2, FLAT[2] * 0.8, r_f)
    land = tk.mix(land, tk.C('#5a5048'), pahoe * 0.7)                                     # ropy lava sheen
    # scrub and cactus specks on the shield's lower slopes
    on_shield = tk.smoothstep(SHIELD[2] * 1.35, SHIELD[2] * 1.1, r_s)
    scrub = tk.smoothstep(0.58, 0.68, tk.fbm(P, 1 / 2.5, 3, 31)) * tk.smoothstep(1.5, 4, z) * tk.smoothstep(16, 9, z) * on_shield
    land = tk.mix(land, tk.C('#76825e'), scrub * 0.7)
    land = tk.mix(land, tk.C('#8fa070'), (tk.noise3(P, 1 / 1.3, 33) > 0.86) * tk.smoothstep(2, 5, z) * tk.smoothstep(14, 10, z) * on_shield * 0.8)
    # white beach on the shield's south shore
    beach = tk.smoothstep(-0.3, 0.4, -np.sin(ang)) * tk.smoothstep(4.0, 1.5, z) * tk.smoothstep(-3, -0.5, z) * (1 - on_cone)
    beach *= tk.smoothstep(40, 20, np.abs(X - SHIELD[0] + 4))
    # underwater: bright aqua sand on the shelves, deeper = darker blue-green, the plot's rim = the sea floor's colour
    sea = tk.ramp(np.clip(-z, 0, 22) / 22.0, [(0.0, '#9af6e6'), (0.18, '#6ee6dc'), (0.45, '#2c8c98'), (1.0, '#18505c')])
    sea = tk.mix(sea, tk.C('#e8e4d0'), tk.smoothstep(-1.5, 0.2, z) * 0.6)
    col = tk.mix(sea, land, tk.smoothstep(-0.4, 0.8, z))
    col = tk.mix(col, tk.C('#ebe6d4'), beach)
    col = tk.mix(col, np.tile(tk.C('#2e2a22'), (K, 1)), tk.smoothstep(0.8, 0.95, kind))   # tortoises
    ao = PROBE.ao(P, N, radius=20, dirs=10, steps=8, strength=0.5)
    col = col * (0.65 + 0.35 * ao)[:, None]
    return np.clip(col, 0, 1)


def build():
    global PROBE
    m = mk.merge([ground(), tortoises()])
    m = mk.box_unwrap(m, texels=512, pad_px=3)
    PROBE = tk.HeightProbe(m, res=320, ground=-30.0)
    img = tk.bake(m, 512, shader, ss=2)
    m.c = None
    s = surf()
    print(mk.budget([m, s]), '| charts %d, %.2f texels per unit' % (m.charts, m.texel_density))
    parts = [nifkit.Part('islands', m, NAME + '.dds', kind='opaque'),
             nifkit.Part('surf', s, NAME + '_surf.dds', kind='blend', emissive=(0.12, 0.12, 0.12))]
    return landmark.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1'), NAME + '_surf.dds': (surf_texture(), 'dxt5')},
                           terrain=['coast_tropical', 'sea_tropical'], refs=['krakatoa', 'nukuoro'])


if __name__ == '__main__':
    build()
