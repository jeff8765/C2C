# -*- coding: utf-8 -*-
"""Tsingy de Bemaraha: a dense bed of razor limestone needles in parallel rows, green trees in the cracks
(brief: staging/AN/art_AN.tsv).

Part 'stone' (opaque, 512 atlas): about 220 needles (five-sided, two rings and a sharp apex, 15 triangles each) set in
rows running north-north-east; inside a row their feet overlap, so each row reads as a serrated knife-edge blade with
dark cracks between the rows. Heights cluster (tall stands up to 46 in the middle, short ones fading out at the edge).
Trees (small rounded crowns) grow in the cracks and around the edge; a rope bridge spans one crack (swatch strip).
Part 'floor' (blended decal, 256 DXT5): dark grey rock floor in the middle, red-brown soil and dry forest outside,
ragged, fading out on scrub, plains and lush ground.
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

NAME = 'hz_nw_tsingy'
TERRAINS = ['scrub', 'plains', 'lush']
ROW_ANG = np.radians(74.0)       # rows run 74 degrees from east: north-north-east
ROW_GAP = 11.5
STEP = 6.2


def needle(r, h, rng, n=5):
    a = 2 * np.pi * (np.arange(n) + rng.uniform(-0.2, 0.2, n)) / n
    rr = r * (1 + 0.18 * rng.uniform(-1, 1, n))
    base = np.stack([np.cos(a) * rr * 1.15, np.sin(a) * rr * 1.15, np.full(n, -4.0)], 1)
    mid = np.stack([np.cos(a + 0.2) * rr * 0.5, np.sin(a + 0.2) * rr * 0.5, np.full(n, h * 0.42)], 1)
    lean = rng.uniform(-0.06, 0.06, 2) * h
    apex = np.array([[lean[0], lean[1], h]])
    v = np.vstack([base, mid, apex])
    f = []
    for j in range(n):
        k = (j + 1) % n
        f += [(j, k, n + k), (j, n + k, n + j), (n + j, n + k, 2 * n)]
    return mk.Mesh(v, f)


def layout():
    rng = np.random.default_rng(3)
    ca, sa = np.cos(ROW_ANG), np.sin(ROW_ANG)
    pts = []
    for k in range(-8, 9):
        off = k * ROW_GAP + rng.uniform(-1.5, 1.5)
        t = -95.0 + rng.uniform(0, STEP)
        while t < 95:
            x = t * ca - off * sa
            y = t * sa + off * ca
            x += rng.uniform(-1.2, 1.2)
            y += rng.uniform(-1.2, 1.2)
            pts.append((x, y))
            t += STEP * rng.uniform(0.75, 1.25)
    pts = np.array(pts)
    P = np.c_[pts, np.zeros(len(pts))]
    ang = np.arctan2(pts[:, 1], pts[:, 0])
    edge = 74 + 30 * (tk.fbm(np.c_[np.cos(ang) * 3, np.sin(ang) * 3, np.zeros(len(pts))], 1.0, 3, 4) - 0.5)
    edge = edge + 14 * (tk.fbm(np.c_[pts, np.zeros(len(pts))], 1 / 12.0, 2, 7) - 0.5)          # outliers, bays
    r = np.hypot(pts[:, 0], pts[:, 1] * 1.05)
    keep = (r < edge - 2) & (np.abs(pts[:, 0]) < 84) & (np.abs(pts[:, 1]) < 84)
    pts, P, r, edge = pts[keep], P[keep], r[keep], edge[keep]
    stand = tk.fbm(P, 1 / 22.0, 3, 9)                                     # clusters of tall needles
    H = (12 + 36 * tk.smoothstep(0.3, 0.75, stand)) * (0.55 + 0.45 * tk.smoothstep(edge, edge * 0.45, r))
    H = H * rng.uniform(0.75, 1.15, len(pts))
    H = np.clip(H, 8, 47)
    R = 3.4 + 0.07 * H + rng.uniform(-0.5, 0.5, len(pts))
    return pts, H, R


def trees(pts, H):
    """Rounded crowns in the cracks between rows and a ring of dry forest at the edge."""
    rng = np.random.default_rng(11)
    ca, sa = np.cos(ROW_ANG), np.sin(ROW_ANG)
    out = []
    cand = mk.scatter(160, radius=86, min_dist=5.5, seed=12)
    for x, y in cand:
        off = -x * sa + y * ca
        in_crack = abs(((off / ROW_GAP) % 1.0) - 0.5) < 0.18
        r = np.hypot(x, y)
        if (in_crack and rng.random() < 0.7 and r < 76) or (r > 70 and r < 86 and rng.random() < 0.4):
            if np.min(np.hypot(pts[:, 0] - x, pts[:, 1] - y)) < 3.5:
                continue
            s = rng.uniform(2.4, 3.8)
            c = mk.ellipsoid(s, s, s * 0.8, seg=5, rings=3, z0=s * 0.9).translate(x, y, -0.5)
            out.append(c)
        if len(out) >= 60:
            break
    return mk.merge(out).smooth_normals()


def bridge(pts, H):
    """A sagging rope bridge between two neighbouring tall needles in different rows."""
    best = None
    for i in np.argsort(-H)[:30]:
        for j in np.argsort(-H)[:30]:
            d = np.hypot(*(pts[i] - pts[j]))
            if 9 < d < 14 and min(H[i], H[j]) > 24:
                best = (i, j)
                break
        if best:
            break
    if best is None:
        return None
    i, j = best
    z = min(H[i], H[j]) * 0.62
    p0, p1 = pts[i], pts[j]
    t = np.linspace(0, 1, 7)
    c = p0[None, :] + (p1 - p0)[None, :] * t[:, None]
    sag = z - 2.2 * np.sin(np.pi * t)
    side = np.array([-(p1 - p0)[1], (p1 - p0)[0]]) / np.hypot(*(p1 - p0)) * 0.7
    v = np.vstack([np.c_[c + side, sag], np.c_[c - side, sag]])
    f = []
    for k in range(6):
        f += [(k, k + 1, 7 + k + 1), (k, 7 + k + 1, 7 + k)]
    f += [(a, c, b) for a, b, c in f]                       # both sides (it is part of the opaque mesh)
    m = mk.Mesh(v, f)
    m.n = np.tile([0.0, 0.0, 1.0], (len(v), 1))
    return m


def shader(S):
    P, N = S['P'], S['N']
    z = P[:, 2]
    flute = tk.fbm(P * np.array([1.0, 1.0, 0.1]), 1 / 1.3, 3, 4)
    rock = tk.mix(np.tile(tk.C('#8c8c8a'), (len(P), 1)), tk.C('#b8b8b2'), tk.smoothstep(0.35, 0.8, tk.fbm(P, 1 / 7.0, 2, 3)))
    rock = tk.mix(rock, tk.C('#4c4c4c'), tk.smoothstep(0.55, 0.78, flute) * 0.8)            # dark rain flutes
    rock = tk.mix(rock, tk.C('#c8c8c0'), tk.smoothstep(0.2, 0.0, flute) * 0.6)              # fresh pale faces
    rock = tk.mix(rock, tk.C('#2a2a28'), tk.smoothstep(7, 0, z) * 0.75)                      # into the cracks
    ao = PROBE.ao(P, N, radius=12, dirs=10, steps=6, strength=1.0)
    return np.clip(rock * (0.45 + 0.55 * ao)[:, None], 0, 1)


def floor_texture(pts, res=256, size=176.0):
    P = cm.decal_points(res, size)
    r = np.hypot(P[:, 0], P[:, 1])
    n = tk.fbm(P, 1 / 14.0, 3, 5)
    soil = tk.mix(np.tile(tk.C('#8a5a3a'), (len(P), 1)), tk.C('#9a6a44'), n)
    forest = tk.smoothstep(0.45, 0.6, tk.fbm(P, 1 / 5.0, 3, 6))
    soil = tk.mix(soil, tk.C('#56743a'), forest * 0.85)
    stone = tk.mix(np.tile(tk.C('#3c3c3a'), (len(P), 1)), tk.C('#5a5a56'), n)
    d = np.min(np.hypot(P[:, None, 0] - pts[None, ::3, 0], P[:, None, 1] - pts[None, ::3, 1]), axis=1)
    inner = tk.smoothstep(14, 6, d + (n - 0.5) * 8)
    col = tk.mix(soil, stone, inner)
    a = cm.ragged_alpha(P, 70, 88, seed=8, wobble=0.12) * (0.55 + 0.4 * inner)
    a = a * np.clip((88 - np.abs(P[:, 0])) / 8, 0, 1) * np.clip((88 - np.abs(P[:, 1])) / 8, 0, 1)
    return np.concatenate([col, a[:, None]], 1).reshape(res, res, 4)


def build():
    global PROBE
    pts, H, R = layout()
    rng = np.random.default_rng(21)
    needles = []
    for (x, y), h, r in zip(pts, H, R):
        needles.append(needle(r, h, rng).translate(x, y, 0))
    m = mk.merge(needles).crease_normals(40.0)
    green = trees(pts, H)
    br = bridge(pts, H)
    m = cm.reserve_strip(mk.box_unwrap(m, texels=512, pad_px=2))
    stats = (m.charts, m.texel_density)
    PROBE = tk.HeightProbe(mk.merge([m, green]), res=320)
    img = tk.bake(m, 512, shader, ss=2)
    img = cm.paint_strip(img, [(0.02, 0.4, '#2f5a22', '#5c9a3a'), (0.45, 0.6, '#6a5236', '#8a6c46')])
    extras = [cm.strip_uv(green, 0.02, 0.4, along='normal')]
    if br is not None:
        extras.append(cm.strip_uv(br, 0.45, 0.6))
    m = mk.merge([m] + extras)
    deck = cm.ground_decal(176.0, n=12, z=2.0)
    print(mk.budget([m, deck]), '| charts %d, %.2f texels per unit' % stats, '| needles %d, tallest %.0f' % (len(H), H.max()))
    parts = [nifkit.Part('stone', m, NAME + '.dds', kind='opaque'),
             nifkit.Part('floor', deck, NAME + '_floor.dds', kind='blend')]
    tex = {NAME + '.dds': (img, 'dxt1'), NAME + '_floor.dds': (floor_texture(pts), 'dxt5')}
    return landmark.finish(NAME, parts, tex, terrain=TERRAINS, refs=['everest', 'uluru'])


if __name__ == '__main__':
    build()
