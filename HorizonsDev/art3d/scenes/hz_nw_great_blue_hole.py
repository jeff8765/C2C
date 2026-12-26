# -*- coding: utf-8 -*-
"""Great Blue Hole: a perfectly round, dark-navy sinkhole inside a ring of bright turquoise shallows and a coral reef.

Water plot (COAST_TROPICAL, SEA_TROPICAL): the origin is the water surface; the game draws its water (alpha 0.5)
over everything below z = 0, so the identity is made from the sea floor itself, as in nature:
* Part 'reef' (opaque, 512 DXT1): a polar mesh (64 spokes). A real hollow: the hole is 100 across (0.55 plot) with
  near-vertical walls from -2.5 down to -30 (below the terrain's sea floor at about -24), its floor painted very dark
  navy; the walls carry the thin ring of medium blue just inside the edge. Around it a broad shelf of white-cyan sand
  at -2.5 (it reads bright turquoise through the water), then a ring of brown-ochre coral heads whose tops break the
  surface in patches (-1 .. +0.8), then the reef front drops below -24 at a ragged rim - no square, no disc edge.
  A small white sand cay with three coconut palms (exaggerated to 10-12 units) sits on the reef to the north-east.
* Part 'surf' (blended, 256 DXT5, z 1.0, no depth write): broken white lines of surf on the outer edge of the reef,
  painted from the same reef function.
The contrast between the dark circle and the bright ring is pushed well past nature: it is the whole identity.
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

NAME = 'hz_nw_great_blue_hole'
R_HOLE = 50.0
CAY = (math.radians(52.0), 67.0)        # angle, radius of the cay's centre


def _n(X, Y, s, seed, o=3):
    return tk.fbm(tk.p3(X, Y), s, o, seed).reshape(np.shape(X))


def reef_band(X, Y):
    """0..1: how much coral there is (the reef ring 70-82 from the centre, broken into patches)."""
    r = np.hypot(X, Y)
    rr = r + 6 * (_n(X, Y, 1 / 30.0, 5) - 0.5)
    band = tk.smoothstep(59, 64, rr) * tk.smoothstep(76, 71, rr)
    patch = tk.smoothstep(0.38, 0.55, _n(X, Y, 1 / 9.0, 7))
    return band * (0.35 + 0.65 * patch), rr


def z_of(X, Y):
    X, Y = np.asarray(X, float), np.asarray(Y, float)
    r = np.hypot(X, Y)
    z = np.interp(r, [0, 34, 44, 47.5, 49.2, R_HOLE, 52, 66], [-19, -19, -18.5, -14, -6, -3.0, -2.6, -2.4])
    coral, rr = reef_band(X, Y)
    z = np.where(r > 52, -2.4 + coral * 2.6 - 0.6 * (1 - coral), z)
    z = np.where(rr > 74, -2.4 - (rr - 74) * 1.7, z)                     # the reef front drops away
    # the cay
    ca, cr = CAY
    cx, cy = cr * math.cos(ca), cr * math.sin(ca)
    dc = np.hypot((X - cx) / 1.35, Y - cy)
    z = np.where(dc < 9.0, np.maximum(z, 2.2 * tk.smoothstep(8.5, 3.0, dc) + (-2.5) * tk.smoothstep(3.0, 9.0, dc)), z)
    return np.clip(z, -30.0, None)


def floor_mesh(seg=64):
    radii = np.array([0, 20, 38, 44, 47.5, 49.2, 50.0, 51.2, 54, 60, 66, 69, 72, 75, 78, 81, 84, 87, 90])
    v = [np.array([0.0, 0.0, -19.0])]
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    for rad in radii[1:]:
        X, Y = rad * np.cos(a), rad * np.sin(a)
        if rad > 52:                                                        # irregular outside the hole
            w = 1 + 0.05 * (_n(X, Y, 1 / 25.0, 9) - 0.5)
            X, Y = X * w, Y * w
        v.append(np.stack([X, Y, z_of(X, Y)], 1))
    v = np.vstack(v)
    f = [(0, 1 + j, 1 + (j + 1) % seg) for j in range(seg)]
    for k in range(1, len(radii) - 1):
        b0, b1 = 1 + (k - 1) * seg, 1 + k * seg
        for j in range(seg):
            jn = (j + 1) % seg
            f += [(b0 + j, b1 + j, b1 + jn), (b0 + j, b1 + jn, b0 + jn)]
    m = mk.Mesh(v, f)
    m.v[:, :2] = np.clip(m.v[:, :2], -88, 88)
    return m.crease_normals(50).colors((0.0, 0, 0, 1))


def palms():
    ca, cr = CAY
    cx, cy = cr * math.cos(ca), cr * math.sin(ca)
    rng = np.random.default_rng(4)
    out = []
    for i, (dx, dy, h) in enumerate(((-2.5, -1.0, 11.0), (2.0, 1.5, 12.5), (0.5, -3.0, 9.5))):
        lean = rng.uniform(0, 2 * np.pi)
        lv = np.array([math.cos(lean), math.sin(lean), 0])
        x0, y0 = cx + dx, cy + dy
        pts = [np.array([x0, y0, 0.5]), np.array([x0, y0, 0.5]) + lv * 1.2 + [0, 0, h * 0.5], np.array([x0, y0, 0.5]) + lv * 3.0 + [0, 0, h]]
        out.append(m3.tube(pts, [0.55, 0.45, 0.35], seg=4).colors((0.6, 0, 0, 1)))
        top = pts[-1]
        for k in range(6):
            fa = 2 * np.pi * k / 6 + rng.uniform(-0.2, 0.2)
            d = np.array([math.cos(fa), math.sin(fa), 0])
            mid = top + d * 2.8 + [0, 0, 0.9]
            end = top + d * 5.2 + [0, 0, -1.4]
            out.append(m3.tube([top, mid, end], [0.5, 0.75, 0.08], seg=3).colors((0.8, 0, 0, 1)))
    return mk.merge(out)


def surf_mesh():
    rg = mk.ring(64, 80, seg=64, z=1.0)
    rg.v[:, :2] = np.clip(rg.v[:, :2], -88, 88)
    rg.uv = np.stack([(rg.v[:, 0] + 88) / 176.0, (88 - rg.v[:, 1]) / 176.0], 1)
    rg.n = np.tile([0.0, 0.0, 1.0], (rg.nvert, 1))
    return rg


def surf_texture(size=256):
    yy, xx = (np.mgrid[0:size, 0:size] + 0.5) / size
    X, Y = xx * 176 - 88, 88 - yy * 176
    coral, rr = reef_band(X, Y)
    n = _n(X * 2, Y * 2, 1 / 5.0, 21)
    line = np.exp(-((rr - 74.5) / 1.8) ** 2) * tk.smoothstep(0.25, 0.6, n) + 0.35 * np.exp(-((rr - 70.5) / 1.2) ** 2) * tk.smoothstep(0.5, 0.75, n)
    a = np.clip(line * 0.85, 0, 0.85)
    ca, cr = CAY
    dc = np.hypot((X - cr * math.cos(ca)) / 1.35, Y - cr * math.sin(ca))
    a = np.maximum(a, 0.8 * np.exp(-((dc - 7.5) / 1.3) ** 2))              # surf round the cay
    img = np.zeros((size, size, 4))
    img[..., :3] = tk.C('#f2f8f8')
    img[..., 3] = a
    return img


def shader(S):
    P, N, C = S['P'], S['N'], S['C']
    kind = C[:, 0]
    K = len(P)
    z = P[:, 2]
    X, Y = P[:, 0], P[:, 1]
    r = np.hypot(X, Y)
    # the hole: very dark navy floor, walls lightening to a medium blue ring at the top
    hole = tk.ramp(np.clip((z + 19) / 16.0, 0, 1), [(0.0, '#000418'), (0.45, '#020c40'), (0.8, '#0a3496'), (1.0, '#2a7ae0')])
    # shelf sand: white with a cyan cast (bright turquoise through the water), faint ripples and grass patches
    sand = tk.mix(np.tile(tk.C('#a8fff2'), (K, 1)), tk.C('#8ef6ea'), tk.fbm(P, 1 / 9.0, 3, 3))
    sand = tk.mix(sand, tk.C('#8fe0d0'), tk.smoothstep(0.62, 0.75, tk.fbm(P, 1 / 14.0, 3, 4)) * 0.5)
    coral, rr = reef_band(X, Y)
    reef = tk.mix(np.tile(tk.C('#9a7a4e'), (K, 1)), tk.C('#6e5636'), tk.fbm(P, 1 / 3.0, 3, 11))
    col = tk.mix(sand, reef, tk.smoothstep(0.35, 0.6, coral))
    deep = tk.ramp(np.clip(-z - 2.5, 0, 20) / 20.0, [(0.0, '#7ad8d0'), (0.3, '#2a7a8a'), (0.7, '#184c5c'), (1.0, '#164a5a')])
    col = tk.mix(col, deep, tk.smoothstep(73, 78, rr))
    col = tk.mix(col, hole, tk.smoothstep(R_HOLE + 0.8, R_HOLE - 0.4, r))
    # cay: white sand above the water
    col = tk.mix(col, tk.C('#f4efe0'), tk.smoothstep(0.0, 0.8, z) * (kind < 0.3))
    trunk = np.tile(tk.C('#7a6248'), (K, 1))
    frond = np.tile(tk.C('#3e7a32'), (K, 1))
    col = tk.mix(col, trunk, tk.smoothstep(0.5, 0.55, kind) * tk.smoothstep(0.7, 0.65, kind))
    col = tk.mix(col, frond, tk.smoothstep(0.75, 0.8, kind))
    return np.clip(col, 0, 1)


def build():
    m = mk.merge([floor_mesh(), palms()])
    m = mk.box_unwrap(m, texels=512, pad_px=3)
    img = tk.bake(m, 512, shader, ss=2)
    m.c = None
    s = surf_mesh()
    print(mk.budget([m, s]), '| charts %d, %.2f texels per unit' % (m.charts, m.texel_density))
    parts = [nifkit.Part('reef', m, NAME + '.dds', kind='opaque'),
             nifkit.Part('surf', s, NAME + '_surf.dds', kind='blend', emissive=(0.12, 0.12, 0.12))]
    return landmark.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1'), NAME + '_surf.dds': (surf_texture(), 'dxt5')},
                           terrain=['coast_tropical', 'sea_tropical'], refs=['nukuoro', 'coral_reef'])


if __name__ == '__main__':
    build()
