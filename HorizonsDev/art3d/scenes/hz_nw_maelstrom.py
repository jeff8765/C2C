# -*- coding: utf-8 -*-
"""Maelstrom (Moskstraumen): a great tidal whirlpool between rocky islets.

Water plot (COAST_POLAR, SEA_POLAR, COAST, SEA): the origin is the water surface; the game draws its water (alpha
0.5, depth write) over everything below z = 0.
* Part 'rock' (opaque, 512 DXT1): the funnel's throat - a real cone 72 across dipping to -9 at the centre (a tenth of a
  game mountain), painted near-black at the bottom with spiral streaks, seen through the game's water; a low jagged
  black islet on the west edge with a red-ochre fishing hut and two cod-drying racks; a steep dark rock with a green
  cap on the north-east edge.
* Part 'foam' (blended, 512 DXT5, no depth write, z +0.5 .. +1.2): the spiral itself on top of the water - long arms
  of white foam and streaks of dark blue-green water winding inward (anticlockwise) to a near-black eye; two smaller eddies; surf round both rocks. Alpha fades to nothing at every rim.
Static (the kit writes no controllers): the spiral cannot turn.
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

NAME = 'hz_nw_maelstrom'
WC, WR = np.array([-4.0, 2.0]), 56.0                     # whirlpool centre, radius of its foam
EDDIES = [((42.0, -54.0), 14.0, 1.0), ((-46.0, 50.0), 11.0, -1.0)]
ISLET = (-68.0, -32.0)
STEEP = (64.0, 60.0)
DOME = [(0.0, 1.0), (0.3, 0.92), (0.6, 0.8), (1.0, 0.55)]
TOWER = [(0.0, 1.0), (0.15, 0.85), (0.3, 0.95), (0.6, 0.85), (0.85, 0.7), (1.0, 0.55)]


def _n(X, Y, s, seed, o=3):
    return tk.fbm(tk.p3(X, Y), s, o, seed).reshape(np.shape(X))


def spiral(X, Y, c, R, turn=1.0, arms=4, seed=0):
    """Whirlpool pattern around c: returns (foam 0..1, dark streak 0..1, r/R)."""
    dx, dy = X - c[0], Y - c[1]
    r = np.hypot(dx, dy) / R
    th = np.arctan2(dy, dx)
    s = turn * th * arms + 7.0 * np.log(np.maximum(r, 0.03))            # log spiral: arms wind inward
    wob = 1.6 * (_n(X, Y, 1 / 14.0, seed) - 0.5)
    w = 0.5 + 0.5 * np.sin(s + wob)
    w2 = 0.5 + 0.5 * np.sin(2.3 * s + 1.7 * wob + 1.0)
    foam = tk.smoothstep(0.72, 0.92, w) * (0.6 + 0.4 * tk.smoothstep(0.3, 0.7, _n(X * 1.0, Y * 1.0, 1 / 4.0, seed + 1)))
    foam = np.maximum(foam, tk.smoothstep(0.85, 0.97, w2) * 0.6)
    dark = tk.smoothstep(0.45, 0.15, w) * 0.9
    return foam, dark, r


def throat():
    seg, radii = 48, np.array([0, 4, 9, 15, 22, 29, 36, 42])
    zf = np.array([-9.0, -8.2, -6.4, -4.6, -3.2, -2.4, -4.0, -26.0])
    v = [np.array([WC[0], WC[1], zf[0]])]
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    for rad, z in zip(radii[1:], zf[1:]):
        v.append(np.stack([WC[0] + rad * np.cos(a), WC[1] + rad * np.sin(a), np.full(seg, z)], 1))
    v = np.vstack(v)
    f = [(0, 1 + j, 1 + (j + 1) % seg) for j in range(seg)]
    for k in range(1, len(radii) - 1):
        b0, b1 = 1 + (k - 1) * seg, 1 + k * seg
        for j in range(seg):
            jn = (j + 1) % seg
            f += [(b0 + j, b1 + j, b1 + jn), (b0 + j, b1 + jn, b0 + jn)]
    return mk.Mesh(v, f).smooth_normals().colors((0.0, 0, 0, 1))


def hut_and_racks(x, y, z):
    hut = mk.box(6.5, 4.5, 4.0, z0=z)
    roof = mk.extrude([(-2.8, -0.2), (2.8, -0.2), (0.0, 2.6)], -3.6, 3.6)     # prism along y, then turned
    roof.rotate_x(90)
    roof.rotate_z(90)
    roof.translate(0, 0, z + 4.0)
    house = mk.merge([hut, roof])
    house.rotate_z(20)
    house.translate(x, y, 0)
    house.colors((0.5, 0, 0, 1))
    racks = []
    for k, (dx, dy) in enumerate(((7.5, -5.0), (6.0, 4.0))):
        posts = [mk.box(0.7, 0.7, 5.0, z0=z - 1.0).translate(-3.5, 0, 0), mk.box(0.7, 0.7, 5.0, z0=z - 1.0).translate(3.5, 0, 0)]
        bar = mk.box(8.0, 0.6, 0.6, z0=z + 3.6)
        fish = mk.box(6.8, 1.2, 2.2, z0=z + 1.4)
        r = mk.merge(posts + [bar, fish])
        r.rotate_z(20 + 15 * k)
        r.translate(x + dx, y + dy, 0)
        racks.append(r.colors((0.6, 0, 0, 1)))
    return mk.merge([house] + racks)


def rocks():
    isl = m3.stack(13.0, 3.0, DOME, seg=12, cap='dome', cap_h=0.42, seed=5, sx=1.25, sy=0.85, rot=15, noise=2.6,
                   noise_scale=1 / 5.0, jitter=0.25)
    isl.translate(ISLET[0], ISLET[1], 0)
    near = np.hypot(isl.v[:, 0] - ISLET[0] - 2, isl.v[:, 1] - ISLET[1]) < 6
    top = float(np.median(isl.v[near, 2])) if near.any() else 6.0
    st = m3.stack(15.0, 24.0, TOWER, seg=12, cap='dome', cap_h=0.45, seed=8, sx=1.3, sy=0.9, rot=-30, noise=3.2,
                  noise_scale=1 / 6.0, jitter=0.2)
    st.translate(STEEP[0], STEEP[1], 0)
    return mk.merge([isl.colors((0.3, 0, 0, 1)), st.colors((0.3, 0, 0, 1)), hut_and_racks(ISLET[0] + 2, ISLET[1], top - 1.2)])


def foam_mesh():
    parts = []
    # main whirlpool: an annulus r 0.04R..R, sloping from +0.5 inside to +1.2 at the rim
    seg, rings = 64, 8
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    v = []
    for k in range(rings + 1):
        t = 0.04 + 0.96 * k / rings
        v.append(np.stack([WC[0] + WR * t * np.cos(a), WC[1] + WR * t * np.sin(a), np.full(seg, 0.5 + 0.7 * t)], 1))
    v = np.vstack(v)
    f = []
    for k in range(rings):
        for j in range(seg):
            jn = (j + 1) % seg
            b0, b1 = k * seg, (k + 1) * seg
            f += [(b0 + j, b1 + j, b1 + jn), (b0 + j, b1 + jn, b0 + jn)]
    parts.append(mk.Mesh(v, f))
    for (c, R, turn) in EDDIES:
        d = mk.disc(R * 1.05, seg=20, z=1.0)
        d.translate(c[0], c[1], 0)
        parts.append(d)
    for (c, R) in ((ISLET, 26.0), (STEEP, 28.0)):
        rg = mk.ring(8.0, R, seg=24, z=1.2)
        rg.translate(c[0], c[1], 0)
        parts.append(rg)
    m = mk.merge(parts)
    m.v[:, :2] = np.clip(m.v[:, :2], -88, 88)
    m.uv = np.stack([(m.v[:, 0] + 88) / 176.0, (88 - m.v[:, 1]) / 176.0], 1)
    m.n = np.tile([0.0, 0.0, 1.0], (m.nvert, 1))
    return m


def foam_texture(size=512):
    yy, xx = (np.mgrid[0:size, 0:size] + 0.5) / size
    X, Y = xx * 176 - 88, 88 - yy * 176
    foam, dark, r = spiral(X, Y, WC, WR, 1.0, 4, 3)
    rim = tk.smoothstep(1.0, 0.8, r)
    inner = tk.smoothstep(0.24, 0.42, r)
    base_a = 0.28 * rim * inner
    a = np.maximum(base_a, np.maximum(foam * 0.95, dark * 0.62) * rim * inner)
    eye = tk.smoothstep(0.36, 0.08, r)                          # the dark eye: the throat seen as a hollow
    a = np.maximum(a, 0.82 * eye)
    col = np.ones((size, size, 3)) * tk.C('#1f4a52')
    col = tk.mix(col.reshape(-1, 3), tk.C('#0f3238'), dark.ravel()).reshape(size, size, 3)
    col = tk.mix(col.reshape(-1, 3), tk.C('#eef4f4'), foam.ravel()).reshape(size, size, 3)
    col = tk.mix(col.reshape(-1, 3), tk.C('#030c10'), (eye * (1 - 0.6 * foam * inner)).ravel()).reshape(size, size, 3)
    for (c, R, turn) in EDDIES:
        f2, d2, r2 = spiral(X, Y, c, R, turn, 3, 11)
        e_rim = tk.smoothstep(1.0, 0.7, r2)
        e_a = np.maximum(f2 * 0.85, d2 * 0.5) * e_rim * tk.smoothstep(0.05, 0.25, r2)
        e_a = np.maximum(e_a, 0.6 * tk.smoothstep(0.3, 0.0, r2) * e_rim)          # small dark eye
        e_col = tk.mix(np.tile(tk.C('#123a40'), (size * size, 1)), tk.C('#eef4f4'), f2.ravel()).reshape(size, size, 3)
        sel = e_a > a
        col[sel] = e_col[sel]
        a = np.maximum(a, e_a)
    # surf round the rocks: white, broken, densest at the rock
    for (c, R, h, rx, ry, rot) in ((ISLET, 15.0, 3.0, 1.25, 0.85, 15), (STEEP, 18.0, 24.0, 1.3, 0.9, -30)):
        q = np.hypot(X - c[0], Y - c[1])
        n = _n(X, Y, 1 / 3.0, 21)
        s = tk.smoothstep(R * 1.9, R * 1.05, q) * (0.45 + 0.55 * tk.smoothstep(0.35, 0.65, n))
        col[s > a] = tk.C('#f0f6f6')
        a = np.maximum(a, s * 0.9)
    img = np.zeros((size, size, 4))
    img[..., :3] = np.clip(col, 0, 1)
    img[..., 3] = np.clip(a, 0, 1)
    return img


def shader(S):
    P, N, C = S['P'], S['N'], S['C']
    kind = C[:, 0]
    K = len(P)
    z = P[:, 2]
    X, Y = P[:, 0], P[:, 1]
    # throat: spiral streaks, darkening to near black at the bottom
    foam, dark, r = spiral(X, Y, WC, WR, 1.0, 4, 3)
    thr = tk.mix(np.tile(tk.C('#2a6870'), (K, 1)), tk.C('#0c2a30'), dark)
    thr = tk.mix(thr, tk.C('#b8d8d8'), foam * 0.7)
    thr = tk.mix(thr, tk.C('#02080a'), tk.smoothstep(-4.0, -8.5, z))
    thr = tk.mix(thr, tk.C('#18404a'), tk.smoothstep(-3.0, -12.0, z) * tk.smoothstep(28, 40, np.hypot(X - WC[0], Y - WC[1])))
    # rock: black-grey, wet and darker low down; green cap on the steep rock; guano-white streaks
    rock = tk.mix(np.tile(tk.C('#4a4a4e'), (K, 1)), tk.C('#2c2c30'), tk.fbm(P, 1 / 3.0, 3, 5))
    rock = tk.mix(rock, tk.C('#1a1a1c'), tk.smoothstep(2.5, -0.5, z))
    cap = tk.smoothstep(0.3, 0.6, N[:, 2]) * tk.smoothstep(12, 18, z)
    rock = tk.mix(rock, tk.mix(np.tile(tk.C('#4a6a3c'), (K, 1)), tk.C('#5f7a44'), tk.fbm(P, 1 / 4.0, 2, 9)), cap)
    rock = tk.mix(rock, tk.C('#6a7a50'), tk.smoothstep(0.6, 0.8, N[:, 2]) * tk.smoothstep(2, 4, z) * tk.smoothstep(14, 10, z) * 0.6)
    # hut: red-ochre walls, dark roof; racks: weathered wood with pale dried fish
    hut = np.where((N[:, 2] > 0.3)[:, None], np.tile(tk.C('#3a3230'), (K, 1)), np.tile(tk.C('#9a3a22'), (K, 1)))
    rack = tk.mix(np.tile(tk.C('#6a5a48'), (K, 1)), tk.C('#c8bca0'), tk.smoothstep(1.2, 2.0, z - P[:, 2].min()) * 0)
    col = thr
    col = tk.mix(col, rock, tk.smoothstep(0.2, 0.28, kind) * tk.smoothstep(0.42, 0.38, kind))
    col = tk.mix(col, hut, tk.smoothstep(0.45, 0.5, kind) * tk.smoothstep(0.56, 0.54, kind))
    col = tk.mix(col, rack, tk.smoothstep(0.56, 0.58, kind))
    return np.clip(col, 0, 1)


def build():
    m = mk.merge([throat(), rocks()])
    m = mk.box_unwrap(m, texels=512, pad_px=3)
    img = tk.bake(m, 512, shader, ss=2)
    m.c = None
    fm = foam_mesh()
    print(mk.budget([m, fm]), '| charts %d, %.2f texels per unit' % (m.charts, m.texel_density))
    parts = [nifkit.Part('rock', m, NAME + '.dds', kind='opaque'),
             nifkit.Part('foam', fm, NAME + '_foam.dds', kind='blend', emissive=(0.1, 0.1, 0.1))]
    return landmark.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1'), NAME + '_foam.dds': (foam_texture(), 'dxt5')},
                           terrain=['coast_polar', 'sea_polar', 'coast', 'sea'], refs=['sugarloaf', 'krakatoa'])


if __name__ == '__main__':
    build()
