# -*- coding: utf-8 -*-
"""Zhangjiajie (Wulingyuan): tall, slender, separate sandstone pillars crowned with pines, rising out of forest and a
layer of mist (brief: staging/AN/art_AN.tsv; rebuilt from the round-3 sample scenes/zhangjiajie.py).

Part 'pillars' (opaque, 512 atlas): 14 pillars (8-sided stacks with bedding ledges every few units, a slight lean),
50-100 units tall and 6-8 times as tall as wide, well apart so each reads as a column; flat-topped pine crowns on
every top and pine tufts on some ledges; a forest of rounded crowns at their feet (swatch strip). There is no
base disc: the pillars and trees stand straight in the terrain.
Part 'veil' (blended, 256 DXT5, left half forest floor / right half mist): a dark forest-floor decal fading out
ragged (so the pillar feet do not sit on bare grass, and nothing square or round shows on lush, grassland or muddy
ground) and two patchy mist sheets around the lower third of the pillars.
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
import _m1_common as cm  # noqa: E402

NAME = 'hz_nw_zhangjiajie'
TERRAINS = ['lush', 'grassland', 'muddy']


def layout():
    pts = mk.scatter(14, radius=66, min_dist=27.0, seed=4)
    rng = np.random.default_rng(5)
    r = np.hypot(pts[:, 0], pts[:, 1])
    H = 58 + 40 * np.clip(1 - r / 75, 0, 1) + rng.uniform(-8, 10, len(pts))
    H = np.clip(H, 48, 102)
    R = H / rng.uniform(13.0, 16.0, len(pts))                         # 6.5-8 x as tall as wide
    return pts, H, R


def pillar(i, x, y, h, r):
    rng = np.random.default_rng(200 + i)
    n = 8
    a = 2 * np.pi * (np.arange(n) + rng.uniform(-0.2, 0.2, n)) / n
    rr = 1 + 0.22 * rng.uniform(-1, 1, n)                             # blocky, jointed outline
    ol = np.stack([np.cos(a) * rr * rng.uniform(0.8, 1.0), np.sin(a) * rr], 1)
    zs = np.r_[-4.0, np.linspace(0, h, 11)[1:]]
    levels = []
    for k, z in enumerate(zs):
        ledge = rng.uniform(0.84, 0.92) if k % 3 == 2 else rng.uniform(0.97, 1.05)   # bedding steps
        levels.append((z, r * (1.1 - 0.15 * z / h) * ledge))
    lean = rng.uniform(0, 2 * np.pi)
    lv = np.array([np.cos(lean), np.sin(lean)]) * rng.uniform(0.0, 0.05)
    m = cm.stack(ol, levels, x, y, top='dome', top_h=0.25 * r, top_r=0.6, shift=lambda z: tuple(lv * max(z, 0)))
    tip = np.array([x, y]) + lv * h
    crown = mk.ellipsoid(r * 1.3, r * 1.25, r * 0.55, seg=8, rings=3, z0=h + r * 0.15)
    crown.v[:, 2] = np.maximum(crown.v[:, 2], h - 1.0)
    crown.translate(tip[0], tip[1], 0)
    tufts = []
    for k in range(rng.integers(1, 3)):                               # pines clinging to ledges
        zt = rng.uniform(0.35, 0.8) * h
        ang = rng.uniform(0, 2 * np.pi)
        rad = r * (1.08 - 0.12 * zt / h)
        t = mk.ellipsoid(2.2, 2.2, 1.5, seg=5, rings=2, z0=zt)
        t.translate(x + lv[0] * zt + np.cos(ang) * rad, y + lv[1] * zt + np.sin(ang) * rad, 0)
        tufts.append(t)
    return m, mk.merge([crown] + tufts)


def forest(pts, R):
    rng = np.random.default_rng(31)
    cand = mk.scatter(140, radius=80, min_dist=6.5, seed=32)
    out = []
    for x, y in cand:
        gap = np.hypot(pts[:, 0] - x, pts[:, 1] - y) - R
        if gap.min() < 2.0:
            continue
        rr = np.hypot(x, y)
        if rr > 62 and rng.random() < (rr - 62) / 22:
            continue
        s = rng.uniform(3.0, 4.6)
        out.append(mk.ellipsoid(s, s, s * 0.9, seg=5, rings=2, z0=s * 0.55).translate(x, y, -0.8))
        if len(out) >= 44:
            break
    return mk.merge(out).smooth_normals()


def rock_shader(S):
    P, N = S['P'], S['N']
    z = P[:, 2]
    streak = tk.fbm(P * np.array([1.0, 1.0, 0.07]), 1 / 2.0, 3, 7)
    bed = 0.5 + 0.5 * np.sin(z * 1.5 + 4 * tk.fbm(P, 1 / 12.0, 2, 5))
    rock = tk.mix(np.tile(tk.C('#b4ab96'), (len(P), 1)), tk.C('#9c9584'), tk.fbm(P, 1 / 9.0, 2, 3))
    rock = rock * (0.88 + 0.18 * streak)[:, None] * (0.93 + 0.1 * bed)[:, None]
    rock = tk.mix(rock, tk.C('#6e695f'), tk.smoothstep(0.62, 0.8, streak) * 0.65)             # grey rain streaks
    rock = tk.mix(rock, tk.C('#a07a5a'), tk.smoothstep(0.6, 0.75, tk.fbm(P, 1 / 5.0, 2, 13)) * 0.35)   # rust
    shrub = tk.smoothstep(0.5, 0.62, tk.fbm(P, 1 / 3.0, 3, 31)) * tk.smoothstep(10, 50, z)
    rock = tk.mix(rock, tk.C('#2f5a2a'), shrub * 0.85)                                       # pines in cracks
    ledge_green = tk.smoothstep(0.3, 0.6, N[:, 2]) * tk.smoothstep(8, 20, z)
    rock = tk.mix(rock, tk.C('#36602c'), ledge_green * 0.9)                                  # green on every ledge
    rock = tk.mix(rock, tk.C('#3c4a30'), tk.smoothstep(6, 0, z) * 0.7)                       # forest shade at the foot
    ao = PROBE.ao(P, N, radius=22, dirs=10, steps=8, strength=0.8)
    return np.clip(rock * (0.55 + 0.45 * ao)[:, None], 0, 1)


def veil_texture(pts, R, res=256, size=176.0):
    """Left half: forest-floor decal; right half: mist."""
    img = np.zeros((res, res, 4))
    h = res // 2
    # forest floor (u in [0, 0.5] covers the decal's whole extent)
    yy, xx = (np.mgrid[0:res, 0:h] + 0.5)
    X = -size / 2 + xx / h * size
    Y = size / 2 - yy / res * size
    P = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
    n = tk.fbm(P, 1 / 10.0, 3, 5)
    col = tk.mix(np.tile(tk.C('#2c4e22'), (len(P), 1)), tk.C('#3f6a2c'), n)
    a = cm.ragged_alpha(P, 46, 82, seed=6, wobble=0.25) * (0.55 + 0.35 * n)
    a = a * np.clip((88 - np.abs(P[:, 0])) / 8, 0, 1) * np.clip((88 - np.abs(P[:, 1])) / 8, 0, 1)
    img[:, :h] = np.concatenate([col, a[:, None]], 1).reshape(res, h, 4)
    # mist (u in [0.5, 1])
    M = np.stack([xx.ravel() / h * 7, yy.ravel() / res * 7, np.zeros(xx.size)], 1)
    cl = tk.fbm(M, 1.0, 5, 13) * 0.65 + tk.fbm(M * 0.4, 1.0, 3, 14) * 0.45
    cloud = tk.smoothstep(0.48, 0.78, cl)
    rr = np.hypot(xx.ravel() / h - 0.5, yy.ravel() / res - 0.5) * 2
    am = np.clip(cloud * tk.smoothstep(0.92, 0.45, rr) * 0.6, 0, 1)
    mc = np.tile(tk.C('#e4eaec'), (len(am), 1)) * (0.94 + 0.06 * cl)[:, None]
    img[:, h:] = np.concatenate([mc, am[:, None]], 1).reshape(res, h, 4)
    return img


def veil_mesh():
    floor = cm.ground_decal(176.0, n=10, z=2.0)
    floor.uv = floor.uv * np.array([0.5, 1.0]) + np.array([0.003, 0.0])
    # round sheets (no straight edge can show), slightly domed
    lo = cm.polar_mesh([18, 38, 58, 75], 16, lambda X, Y: 16 + 2.5 * np.cos(np.hypot(X, Y) / 30))
    hi = cm.polar_mesh([16, 34, 52], 14, lambda X, Y: 27 + 2 * np.cos(np.hypot(X, Y) / 25)).rotate_z(30)
    for s, flip, ext in ((lo, False, 75.0), (hi, True, 52.0)):
        mk.planar_uv(s, extent=(-ext, ext, -ext, ext))
        u, v = s.uv[:, 0], s.uv[:, 1]
        s.uv = np.c_[0.503 + 0.494 * (1 - u if flip else u), 1 - v if flip else v]
        s.n = np.tile([0.0, 0.0, 1.0], (s.nvert, 1))
    return mk.merge([floor, lo, hi])


def build():
    global PROBE
    pts, H, R = layout()
    rocks, greens = [], []
    for i, ((x, y), h, r) in enumerate(zip(pts, H, R)):
        p, g = pillar(i, x, y, h, r)
        rocks.append(p)
        greens.append(g)
    m = mk.merge(rocks).crease_normals(50.0)
    green = mk.merge(greens + [forest(pts, R)]).smooth_normals()
    m = cm.reserve_strip(mk.box_unwrap(m, texels=512, pad_px=3))
    stats = (m.charts, m.texel_density)
    PROBE = tk.HeightProbe(mk.merge([m, green]), res=320)
    img = tk.bake(m, 512, rock_shader, ss=2)
    img = cm.paint_strip(img, [(0.02, 0.45, '#1f3a1c', '#4a7a36')])
    m = mk.merge([m, cm.strip_uv(green, 0.02, 0.45, along='normal')])
    veil = veil_mesh()
    print(mk.budget([m, veil]), '| charts %d, %.2f texels per unit' % stats, '| pillars %d, tallest %.0f' % (len(H), H.max()))
    parts = [nifkit.Part('pillars', m, NAME + '.dds', kind='opaque'),
             nifkit.Part('veil', veil, NAME + '_veil.dds', kind='blend', double_sided=True, emissive=(0.08, 0.08, 0.08))]
    tex = {NAME + '.dds': (img, 'dxt1'), NAME + '_veil.dds': (veil_texture(pts, R), 'dxt5')}
    return landmark.finish(NAME, parts, tex, terrain=TERRAINS, refs=['everest', 'kilimanjaro'])


if __name__ == '__main__':
    build()
