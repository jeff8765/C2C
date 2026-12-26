# -*- coding: utf-8 -*-
"""Chocolate Hills (Bohol): dozens of nearly identical smooth conical hills, brown in the dry season, on a green plain with
rice fields, palms and groves; a low sun gives every hill a bright and a dark side."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import trees_v2           # noqa: E402
import importlib          # noqa: E402
import k_rock             # noqa: E402
kr = importlib.reload(k_rock)       # an older pool keeps helper modules in memory

NAME = 'hz_nw_chocolate_hills'
TERRAINS = ['grassland', 'lush']


def hills(room):
    """x, y, radius, height, tint: close together, with two open places; room(x, y) = distance from the edge"""
    rng = np.random.default_rng(61)
    out = []
    for r0, r1, m, gap in ((11.0, 12.5, 20, 0.87), (9.0, 11.0, 26, 0.87), (6.5, 8.5, 18, 0.91)):
        k = 0
        for _ in range(9000):
            if k >= m:
                break
            r = rng.uniform(r0, r1)
            x, y = rng.uniform(-72, 72), rng.uniform(-66, 64)
            if room(x, y) < 17.5 + 0.95 * r:
                continue
            if math.hypot((x - 14) / 15.0, (y + 47) / 8.0) < 1 + r / 17.0 or math.hypot((x + 30) / 8.0, (y + 20) / 5.0) < 1 + r / 14.0:
                continue                                                           # two open places with rice fields
            if out and min(math.hypot(x - a, y - b) / (r + c) for a, b, c, _, _ in out) < gap:
                continue
            out.append((x, y, r, r * rng.uniform(1.22, 1.45), rng.random()))
            k += 1
    return out


def build(n=768):
    L = Land(n, 180, 261)
    X, Y = L.X, L.Y
    wx, wy = warp(X, Y, 1.3, 1 / 14.0, 3, 3)
    plain = 3.2 + 1.0 * L.noise(34, 4, 1) + 0.25 * L.noise(7, 3, 2)
    H, rel, tone = plain.copy(), np.zeros(X.shape), np.zeros(X.shape)
    ins = L.outline(89, 0.15, 1 / 34.0)
    HL = hills(lambda x, y: ins[int((90 - y) / L.dx), int((x + 90) / L.dx)])
    print('hills', len(HL))
    for x, y, r, h, k in HL:
        t = np.hypot(wx - x, wy - y) / r
        q = np.clip(1 - (t / 1.08) ** 2.1, 0, 1) ** 1.22                                                 # round top, straight flanks, soft foot
        z = h * q
        tone = np.where(z > rel, k, tone)
        rel = np.maximum(rel, z)
    H = plain + rel
    H = H + sstep(1.5, 6, rel) * (0.25 * L.noise(7, 3, 3))
    L.H = H
    L.foot(ins, 20, top=4.2, low=-12, rise=3.0, curve=0.16)
    # ---- hills: dry brown grass, greener in the hollows and at the foot
    hh = np.clip(rel / 20.0, 0, 1)
    choc = lerp('#a78d5a', '#816a41', 0.5 + 0.8 * L.noise(10, 4, 4) + 0.55 * (tone - 0.5))
    choc = lerp(choc, '#bca36c', 0.45 * sstep(0.60, 1.0, hh))
    choc = lerp(choc, '#6d5836', 0.28 * sstep(0.10, 0.45, L.noise(5, 4, 26)))
    choc = tint(choc, 1 + 0.035 * np.sin(L.H * 2.6 + 2.0 * L.noise(9, 3, 27)) * sstep(3, 6, rel))                    # faint cattle steps round the flanks
    choc = lerp(choc, '#8f9147', 0.60 * (tone > 0.84) + 0.50 * sstep(0.34, 0.10, hh + 0.10 * L.noise(6, 3, 24)))       # a few still green
    choc = tint(choc, 1 + 0.12 * L.photo('grass', 22) + 0.07 * L.photo('scrub', 24) + 0.05 * L.noise(3, 3, 25))
    # ---- the plain: rice fields as a patchwork of long plots, groves of trees along the foot of the hills
    c, s = math.cos(0.42), math.sin(0.42)
    fu, fv = (X * c + Y * s) + 1.2 * L.noise(24, 3, 5), (-X * s + Y * c) + 1.2 * L.noise(24, 3, 6)
    f1, f2, fid = cells(fu / 9.5, fv / 5.2, 1.0, 81, 0.55)
    dyke = sstep(0.10, 0.03, f2 - f1)
    rice = ramp(fid, [(0.0, '#9dbd45'), (0.25, '#b9cf5b'), (0.45, '#8fb042'), (0.60, '#d3c86c'), (0.78, '#a5c653'), (0.93, '#bccb62'), (0.96, '#aac4b0'), (1.0, '#aac4b0')])
    rice = tint(rice, 1 + 0.10 * L.photo('grass', 24) + 0.05 * np.sin(fu * 5.5))
    rice = lerp(rice, '#7d8a3c', 0.65 * dyke)
    meadow = tint(lerp('#8bab42', '#a4b352', 0.5 + 0.9 * L.noise(15, 4, 7)), 1 + 0.20 * L.photo('grass', 30) + 0.10 * L.photo('lush', 30))
    field = sstep(0.05, 0.30, L.noise(30, 3, 8) + 0.55 * np.exp(-(np.hypot((X - 14) / 22.0, (Y + 47) / 12.0)) ** 2) + 0.45 * np.exp(-(np.hypot((X + 30) / 14.0, (Y + 20) / 9.0)) ** 2) - 0.12) * sstep(1.2, 0.3, rel)
    ground = lerp(meadow, rice, field * sstep(6, 18, ins))
    col = lerp(ground, choc, sstep(1.4, 4.0, rel + 0.8 * L.noise(4, 3, 9)))
    grove = sstep(4.5, 1.0, np.abs(rel - 0.8)) * sstep(-0.12, 0.22, L.noise(14, 4, 10)) * (1 - 0.92 * field) + 0.8 * sstep(0.18, 0.4, L.noise(17, 4, 11)) * sstep(3.5, 1.0, rel) * (1 - field)
    grove = np.clip(grove, 0, 1) * sstep(4, 16, ins)
    tc, cov = L.trees(0.92 * grove, 2.6, 1.7, 1.8, dark='#335a25', light='#82b04a')
    col = lerp(col, tc, 0.96 * cov)
    # ---- palms and trees that really stand
    F = trees_v2.Foliage(NAME, ['palm', 'jungle', 'leafy'], seed=71, bark='#8d7a5c')
    rng = np.random.default_rng(29)
    spots, tries = [], 0
    while len(spots) < 62 and tries < 60000:
        tries += 1
        px, py = rng.uniform(-78, 78), rng.uniform(-78, 72)
        i, j = int((90 - py) / L.dx), int((px + 90) / L.dx)
        if ins[i, j] < 11 or rel[i, j] > 2.2 or rng.random() > 0.10 + 0.9 * grove[i, j] or any(math.hypot(px - q[0], py - q[1]) < 4.6 for q in spots):
            continue
        spots.append((px, py))
        z = kr.at(L, px, py)
        if rng.random() < 0.48:
            F.palm(px, py, z, rng.uniform(6.5, 9.0), 3.1, which=0, tone=1.1)
        else:
            F.leafy(px, py, z, rng.uniform(4.5, 6.5), rng.uniform(2.1, 3.0), layers=3, which=int(rng.integers(1, 3)), start=0.35, tone=1.1)
    col = F.shade(L, col, 0.45)
    parts, tex = L.finish(NAME, col, nvert=2100, uvwarp=0.25, ambient=0.52, ao_strength=0.55, shadow_strength=0.8, elevation=35, sun=(1.10, 1.0, 0.84), sky=(0.86, 0.97, 1.12))
    F.finish(parts, tex)
    return parts, tex


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
