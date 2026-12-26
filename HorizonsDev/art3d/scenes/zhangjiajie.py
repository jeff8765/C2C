# -*- coding: utf-8 -*-
"""Zhangjiajie: a forest of tall quartz-sandstone pillars with green crowns, rising out of forested hills and mist.

Part 1 'pillars' (opaque, 512 texture): 24 irregular 8-sided columns 40-108 units tall (meshkit.column, crowns of
vegetation overhanging a little) standing on a low forested mound whose rim sinks below the ground.
Part 2 'mist' (alpha-blended, 256 texture, no depth write): two patchy cloud layers between the pillars, the
mountains' best-known look.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import landmark  # noqa: E402
import meshkit as mk  # noqa: E402
import nifkit  # noqa: E402
import texkit as tk  # noqa: E402

NAME = 'hz_zhangjiajie'
SANDSTONE = '#c4b69c'


def pillar_layout(seed=4):
    pts = mk.scatter(26, radius=74, min_dist=15.5, seed=seed)
    rng = np.random.default_rng(seed + 1)
    r = np.hypot(pts[:, 0], pts[:, 1])
    heights = 42 + 52 * np.clip(1 - r / 80, 0, 1) + rng.uniform(-6, 14, len(pts))
    radii = rng.uniform(5.5, 8.5, len(pts))
    return pts, heights, radii


def build_mesh():
    pts, heights, radii = pillar_layout()
    cols = []
    for i, ((x, y), h, r) in enumerate(zip(pts, heights, radii)):
        c = mk.column(r, h, seg=8, rings=6, taper=0.82, jitter=0.16, bend=0.035, seed=100 + i, cap='dome',
                      cap_h=0.45, cap_r=1.18, z0=-3.0)
        c.translate(x, y, 0)
        cols.append(c.colors((1, 0, 0, 1)))                    # tag red = pillar
    # forested mound under the pillars; its edge sinks below the terrain
    X, Y = mk.field(32, 32, 176)
    rr = np.hypot(X, Y)
    a = np.arctan2(Y, X)
    edge = 76 + 10 * (tk.fbm(tk.p3(np.cos(a) * 2, np.sin(a) * 2), 1.0, 2, 3).reshape(X.shape) - 0.5)
    hills = 4 + 5 * tk.fbm(tk.p3(X, Y), 1 / 35.0, 3, 9).reshape(X.shape)
    H = hills * np.clip((edge - rr) / 14, 0, 1)
    H = np.where(H < 0.6, -4.0, H)          # off the mound: below the terrain, hidden
    base = mk.heightfield(H, 176, skirt=3.0, uv=False).colors((0, 1, 0, 1))   # tag green = ground
    m = mk.merge(cols + [base])
    return m, (pts, heights, radii)


def pillar_shader(S):
    P, N, tag = S['P'], S['N'], S['C'][:, 0]
    z = P[:, 2]
    # --- pillar rock: pale grey-tan sandstone, horizontal bedding, dark vertical rain streaks
    streak = tk.fbm(P * np.array([1.0, 1.0, 0.08]), 1 / 2.2, 3, 7)
    bed = 0.5 + 0.5 * np.sin(z * 1.9 + 4 * tk.fbm(P, 1 / 12.0, 2, 5))
    rock = np.tile(tk.C(SANDSTONE), (len(P), 1))
    rock = rock * (0.86 + 0.24 * streak)[:, None] * (0.94 + 0.1 * bed)[:, None]
    rock = tk.mix(rock, tk.C('#7a7262'), tk.smoothstep(0.66, 0.82, streak) * 0.5)
    # pines and shrubs clinging to the walls, more of them high up
    shrub = tk.smoothstep(0.5, 0.64, tk.fbm(P, 1 / 4.0, 3, 31)) * (0.45 + 0.55 * tk.smoothstep(15, 60, z))
    rock = tk.mix(rock, tk.C('#3e6a2c'), shrub * 0.9)
    # crowns: dense green on top and on the overhang
    crown = tk.smoothstep(0.2, 0.55, N[:, 2]) * tk.smoothstep(25, 35, z)
    under = (N[:, 2] < -0.2)
    trees = tk.fbm(P, 1 / 2.4, 2, 61)
    green = tk.mix(np.tile(tk.C('#3f7a2f'), (len(P), 1)), tk.C('#24481d'), tk.smoothstep(0.45, 0.65, trees))
    rock = tk.mix(rock, green, np.maximum(crown, under * 1.0))
    # --- ground: subtropical forest, darker in the pillars' shade
    gn = tk.fbm(P, 1 / 7.0, 3, 77)
    ground = tk.mix(np.tile(tk.C('#4a7a32'), (len(P), 1)), tk.C('#2c5223'), tk.smoothstep(0.4, 0.7, gn))
    col = tk.mix(ground, rock, tk.smoothstep(0.3, 0.7, tag))
    ao = PROBE.ao(P, N, radius=26, dirs=10, steps=8, strength=0.8)
    col = col * (0.55 + 0.45 * ao)[:, None]
    return np.clip(col, 0, 1)


def mist_texture(size=256):
    yy, xx = (np.mgrid[0:size, 0:size] + 0.5) / size
    P = np.stack([xx.ravel() * 9, yy.ravel() * 9, np.zeros(xx.size)], 1)
    n = tk.fbm(P, 1.0, 5, 13).reshape(size, size)
    m2 = tk.fbm(P * 0.35, 1.0, 3, 14).reshape(size, size)
    cloud = tk.smoothstep(0.5, 0.8, n * 0.65 + m2 * 0.45)
    r = np.hypot(xx - 0.5, yy - 0.5) * 2
    fade = tk.smoothstep(1.0, 0.55, r)
    a = np.clip(cloud * fade * 0.45, 0, 1)
    rgb = np.ones((size, size, 3)) * tk.C('#dde5ea')
    rgb = rgb * (0.92 + 0.08 * n)[..., None]
    return np.concatenate([rgb, a[..., None]], -1)


def build():
    global PROBE
    m, layout = build_mesh()
    m = mk.box_unwrap(m, texels=512, pad_px=3)
    PROBE = tk.HeightProbe(m, res=320)
    img = tk.bake(m, 512, pillar_shader, ss=2)
    m.c = None                                                  # the tags were only for baking
    print(mk.budget(m), '| charts %d, %.2f texels per unit' % (m.charts, m.texel_density))
    # mist: two slightly domed sheets (the lower one wide, the upper one smaller and turned)
    lo = mk.grid(7, 7, 176, z=0.0)
    lo.v[:, 2] = 20 + 3 * np.cos(np.hypot(lo.v[:, 0], lo.v[:, 1]) / 40)
    hi = mk.grid(5, 5, 120, z=0.0).rotate_z(35)
    hi.v[:, 2] = 38 + 2 * np.cos(np.hypot(hi.v[:, 0], hi.v[:, 1]) / 30)
    mk.planar_uv(lo)
    mk.planar_uv(hi)
    hi.uv = hi.uv * 0.9 + 0.05
    mist = mk.merge([lo.smooth_normals(), hi.smooth_normals()])
    mist.n[:] = (0, 0, 1)
    parts = [nifkit.Part('pillars', m, NAME + '.dds', kind='opaque'),
             nifkit.Part('mist', mist, NAME + '_mist.dds', kind='blend', double_sided=True, emissive=(0.1, 0.1, 0.1))]
    return landmark.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1'), NAME + '_mist.dds': (mist_texture(), 'dxt5')},
                           terrain='grass', refs=['everest', 'kilimanjaro'])


if __name__ == '__main__':
    build()
