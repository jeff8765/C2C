# -*- coding: utf-8 -*-
"""Giant Sequoias: a grove of six colossal cinnamon-red trunks with small, high, blue-green crowns.

One opaque part, one 512 DXT1 texture.
* Trunks: bent tubes (10 sides), 62-86 units tall (a game mountain is about 85; the game's forest trees about 25), the
  widest 26 units across at the ground (a seventh of the plot) with a flared, buttressed foot; no branches on the
  lower two thirds. Bark baked with deep vertical furrows; one trunk carries a black fire scar on its south side.
* Crowns: solid clumps (displaced low-poly ellipsoids) on the upper third only, narrow and irregular, so the red
  columns stay visible from the game camera. Solid rather than cutout: at game zoom a cutout card is a few pixels of
  noise, a solid clump is a readable blob with a lit and a shaded side.
* Scale: five small dark firs (16-24 units, about a game forest tree) stand between the giants.
* No ground of its own: a needle-litter mound read as a brown disc pedestal on grassland, so the terrain shows.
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

NAME = 'hz_nw_giant_sequoias'
# x, y, height, base radius
GIANTS = [(-14, 42, 86, 14.5), (32, 28, 76, 12.5), (-48, 8, 70, 11.5), (12, -6, 66, 13.0), (54, -28, 62, 10.5),
          (-24, -36, 64, 11.0)]
SCAR = 3
FIRS = [(-58, -50, 22), (36, -62, 19), (-4, -66, 24), (66, 34, 21), (-64, 44, 25), (-40, -66, 18), (60, -62, 20), (34, -30, 18)]


def giant(i, x, y, h, r, rng):
    lean = rng.uniform(0, 2 * np.pi)
    zs = np.array([-3, 0.5, 3, 7, 14, 24, 36, 48, 60, 70, 80]) / 86.0 * h
    zs[0], zs[1] = -3.0, 0.5
    t = np.clip(zs / h, 0, 1)
    rad = r * (1 - 0.5 * t ** 0.8)
    rad = rad * (1 + 0.35 * np.exp(-np.maximum(zs, 0) / 3.5))          # buttressed, flaring foot
    bend = 0.02 * h * t ** 2
    pts = np.stack([x + bend * math.cos(lean), y + bend * math.sin(lean), zs], 1)
    tr = m3.tube(pts, rad, seg=10)
    tr.colors((0.33, i / 10.0, 0, 1))
    crowns = []
    top = pts[-1]
    nc = 6
    a0 = rng.uniform(0, 2 * np.pi)
    for k in range(nc):
        q = k / (nc - 1)
        zc = h * (0.6 + 0.37 * q) + rng.uniform(-1.5, 1.5)
        a = a0 + 2.4 * k
        off = (6.5 - 4.5 * q) * rng.uniform(0.8, 1.2)
        rx = (8.5 + 3.0 * math.sin(math.pi * (0.25 + 0.6 * q))) * rng.uniform(0.85, 1.05) * (1 - 0.3 * q)
        e = mk.ellipsoid(rx, rx * rng.uniform(0.8, 1.0), rng.uniform(6.5, 8.5) * (1 + 0.25 * q), seg=8, rings=5)
        e = mk.displace(e, 1.4, 1 / 5.0, 2, seed=100 + 10 * i + k)
        tt = np.interp(zc, zs, np.arange(len(zs)))
        cx = np.interp(tt, np.arange(len(zs)), pts[:, 0])
        cy = np.interp(tt, np.arange(len(zs)), pts[:, 1])
        e.translate(cx + off * math.cos(a), cy + off * math.sin(a), zc)
        crowns.append(e.colors((0.66, i / 10.0, 0, 1)))
    return [tr] + crowns


def fir(x, y, h):
    a = mk.cone(h * 0.24, h * 0.62, seg=7, z0=h * 0.12)
    b = mk.cone(h * 0.17, h * 0.55, seg=7, z0=h * 0.45)
    s = mk.cylinder(h * 0.05, h * 0.2, seg=5, z0=-2, caps=False)
    m = mk.merge([a, b, s])
    m.translate(x, y, 0)
    return m.colors((1.0, 0, 0, 1))


def ground():
    X, Y = mk.field(26, 26, 176)
    r = np.hypot(X, Y)
    a = np.arctan2(Y, X)
    edge = 76 + 9 * (tk.fbm(tk.p3(np.cos(a) * 2, np.sin(a) * 2), 1.0, 2, 3).reshape(X.shape) - 0.5)
    H = (1.2 + 1.4 * tk.fbm(tk.p3(X, Y), 1 / 30.0, 2, 4).reshape(X.shape)) * np.clip((edge - r) / 10, 0, 1)
    H = np.where(H < 0.4, -4.0, H)
    return mk.heightfield(H, 176, skirt=3.0, uv=False).colors((0.0, 0, 0, 1))


def build_mesh():
    rng = np.random.default_rng(7)
    parts = []
    for i, (x, y, h, r) in enumerate(GIANTS):
        parts += giant(i, x * 1.12, y * 1.12, h, r, rng)          # spread to a 150+ footprint
    parts += [fir(x * 1.12, y * 1.12, h) for x, y, h in FIRS]
    return mk.merge(parts)


def shader(S):
    P, N, C = S['P'], S['N'], S['C']
    kind, idx = C[:, 0], C[:, 1]
    K = len(P)
    z = P[:, 2]
    # bark: cinnamon red, deep vertical furrows, paler fibrous ridges, darker towards the ground
    fur = tk.fbm(P * np.array([1.0, 1.0, 0.05]), 1 / 1.6, 3, 11)
    bark = tk.mix(np.tile(tk.C('#a8482a'), (K, 1)), tk.C('#c7653a'), tk.smoothstep(0.45, 0.7, fur))
    bark = tk.mix(bark, tk.C('#5a2414'), tk.smoothstep(0.42, 0.3, fur) * 0.8)
    bark = bark * (0.8 + 0.2 * tk.smoothstep(0, 20, z))[:, None]
    scar = (np.abs(idx - SCAR / 10.0) < 0.02) * tk.smoothstep(-0.1, 0.35, -N[:, 1]) * tk.smoothstep(16, 9, z + 4 * tk.fbm(P, 1 / 6.0, 2, 3)) * tk.smoothstep(-0.2, 0.3, N[:, 0])
    bark = tk.mix(bark, tk.C('#141010'), scar)
    # crowns: clumpy blue-green with darker gaps
    cl = tk.fbm(P, 1 / 3.5, 3, 21)
    crown = tk.mix(np.tile(tk.C('#4f7a5a'), (K, 1)), tk.C('#2c4a36'), tk.smoothstep(0.4, 0.62, cl))
    crown = tk.mix(crown, tk.C('#6e9470'), tk.smoothstep(0.25, 0.8, N[:, 2]) * 0.35)
    # firs
    firc = np.tile(tk.C('#24402a'), (K, 1)) * (0.85 + 0.3 * tk.fbm(P, 1 / 2.0, 2, 41))[:, None]
    # ground: brown needle litter with green fern patches
    gn = tk.fbm(P, 1 / 6.0, 3, 51)
    gr = tk.mix(np.tile(tk.C('#7a5a3a'), (K, 1)), tk.C('#5d4630'), tk.smoothstep(0.4, 0.7, gn))
    gr = tk.mix(gr, tk.C('#4c6a2c'), tk.smoothstep(0.62, 0.72, tk.fbm(P, 1 / 9.0, 3, 52)) * 0.8)
    col = gr
    col = tk.mix(col, bark, tk.smoothstep(0.2, 0.3, kind) * tk.smoothstep(0.5, 0.4, kind))
    col = tk.mix(col, crown, tk.smoothstep(0.55, 0.62, kind) * tk.smoothstep(0.8, 0.7, kind))
    col = tk.mix(col, firc, tk.smoothstep(0.85, 0.95, kind))
    ao = PROBE.ao(P, N, radius=28, dirs=10, steps=8, strength=0.75)
    col = col * (0.55 + 0.45 * ao)[:, None]
    return np.clip(col, 0, 1)


def build():
    global PROBE
    m = build_mesh()
    m = mk.box_unwrap(m, texels=512, pad_px=3)
    PROBE = tk.HeightProbe(m, res=320)
    img = tk.bake(m, 512, shader, ss=2)
    m.c = None
    print(mk.budget(m), '| charts %d, %.2f texels per unit' % (m.charts, m.texel_density))
    parts = [nifkit.Part('grove', m, NAME + '.dds', kind='opaque')]
    d = landmark.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1')}, terrain=['grassland', 'taiga', 'lush'], refs=['everest', 'kilimanjaro'])
    return d


if __name__ == '__main__':
    build()
