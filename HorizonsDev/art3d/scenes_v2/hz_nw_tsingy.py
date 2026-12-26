# -*- coding: utf-8 -*-
"""Tsingy de Bemaraha: a plateau of razor-sharp grey limestone blades, cut by deep straight joints in two directions, with
green forest in the slots and all round it."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import trees_v2           # noqa: E402
import importlib          # noqa: E402
import k_rock             # noqa: E402
kr = importlib.reload(k_rock)       # an older pool keeps helper modules in memory

NAME = 'hz_nw_tsingy'
TERRAINS = ['scrub', 'plains', 'lush']


def slots(t, spacing, seed, width):
    """distance (units) to the nearest of a set of parallel joints with unequal spacing, and the number of the strip"""
    n = 40
    b = np.sort((np.arange(n) - n / 2 + 0.75 * (kr.dice(n, seed) - 0.5)) * spacing)
    w = width * (0.45 + 1.1 * kr.dice(n, seed + 1)) - 9.0 * (kr.dice(n, seed + 2) < 0.22)      # some joints never opened
    k = np.clip(np.searchsorted(b, t), 1, n - 1)
    lo, hi = np.abs(t - b[k - 1]) - w[k - 1], np.abs(b[k] - t) - w[k]
    return np.minimum(lo, hi), k


def build(n=768):
    L = Land(n, 180, 231)
    X, Y = L.X, L.Y
    wx, wy = warp(X, Y, 3.0, 1 / 34.0, 3, 3)
    c, s = math.cos(0.20), math.sin(0.20)
    u, v = wx * c + wy * s, -wx * s + wy * c                                         # v runs a little west of north
    da, ka = slots(u, 25.0, 5, 2.3)
    db, kb = slots(v + 0.16 * u, 25.0, 9, 2.5)
    ma, _ = slots(u - 0.05 * v + 5, 9.5, 15, 0.5)                                    # the small joints: shallow, close together
    mb, _ = slots(v + 0.10 * u + 3, 12.0, 19, 0.45)
    # ---- outline of the plateau: ragged, broken along the joints, some blocks missing
    e = 1 - np.hypot((X + 2) / 71.0, (Y - 7) / 57.0) + 0.17 * L.noise(38, 4, 1) + 0.05 * L.noise(9, 3, 2)
    blk = kr.dice(1600, 77)[(ka * 40 + kb) % 1600]
    e = e - 0.16 * (blk > 0.72)
    inside = np.minimum(np.minimum(da, db), e * 58)                                  # units inside a block, < 0 in the slots
    top = (31 + 9 * sstep(-50, 40, Y) + 8 * (blk - 0.5) + 4 * L.noise(26, 3, 3))
    # ---- blades: knife edges that follow the joints, cut into needles
    bu, bv = u + 1.6 * L.noise(9, 3, 4), v + 2.4 * L.noise(12, 3, 5)
    r1 = ridge(bu / 7.5, bv / 17.0, 1.0, 3, 41, gain=0.45)
    f1, f2, cid = cells(bu / 3.7, bv / 5.2, 1.0, 43, 1.0)
    h1, h2, hid = cells(bu / 7.4, bv / 10.5, 1.0, 44, 1.0)
    needle = np.clip(1 - f1 / 0.82, 0, 1) ** 0.85 * (0.45 + 0.75 * cid)
    spire = np.clip(1 - h1 / 0.62, 0, 1) ** 0.75 * (0.35 + 0.95 * hid)
    blade = 0.24 * r1 ** 1.3 + 0.44 * needle + 0.46 * spire
    blade = blade * (1 - 0.45 * sstep(1.2, 0.0, np.minimum(ma, mb)))
    wall = sstep(0.0, 1.0, inside) * 0.55 + 0.45 * sstep(0.5, 5.0, inside)
    L.H = 4.5 + 1.6 * L.noise(24, 4, 6) + 0.5 * L.noise(6, 3, 7)
    ins = L.outline(86, 0.16, 1 / 34.0)
    L.foot(ins, 25, top=4.5, low=-12, rise=1.5)                                       # the ground sinks away first: blades at the edge keep their shape
    ground = L.H
    H = ground + np.maximum(top * wall * (0.46 + 0.72 * blade) - ground * 0.7, 0) * (inside > 0)
    # needles that stand alone before the front
    g1, _, gid = cells(X / 8.0, Y / 9.0, 1.0, 47, 0.9)
    lone = np.clip(1 - g1 / 0.30, 0, 1) ** 0.8 * (gid > 0.62) * sstep(-0.42, -0.10, e) * (inside < 0) * (np.minimum(da, db) > 0.2) * sstep(15, 20, ins)
    H = np.maximum(H, ground + lone * (9 + 15 * ((gid * 9.7) % 1.0)))
    rock = sstep(0.8, 2.4, H - ground)
    H = H - rock * 1.2 * np.clip(ridge(X, Y, 1 / 2.6, 3, 49) - 0.35, 0, 1)            # rain flutes
    L.H = H
    L.alpha = np.maximum(L.alpha, sstep(8.5, 4.5, ndi.distance_transform_edt(rock < 0.5) * L.dx))              # and no rock stands in the fading rim
    # ---- ground: forest in the slots and round the foot
    soil = tint(lerp('#8f7b4e', '#7c7a42', 0.5 + 0.8 * L.noise(14, 4, 8)), 1 + 0.18 * L.photo('scrub', 32) + 0.12 * L.photo('pebble', 26))
    near = sstep(-24, -3, inside + 9 * L.noise(16, 4, 9))
    wood = (1 - rock) * np.clip(0.25 + 0.85 * near + 0.45 * L.noise(12, 4, 10), 0, 1) * sstep(4, 16, ins)
    tc, cov = L.trees(0.95 * wood, 2.4, 1.65, 1.8, dark='#2b4a1e', light='#7a9c46')
    tc = tint(tc, 1 + 0.28 * L.noise(1.1, 3, 22) + 0.18 * L.noise(9, 3, 23))
    gc = lerp(soil, tc, 0.95 * cov)
    # ---- leafy trees where there is room
    F = trees_v2.Foliage(NAME, ['leafy', 'jungle', 'baobab'], seed=41, bark='#a08c78', palettes={0: ('#2c4a1e', '#8bab4c', '#5a4a36')})
    rng = np.random.default_rng(15)
    spots, tries = [], 0
    while len(spots) < 34 and tries < 40000:
        tries += 1
        px, py = rng.uniform(-76, 76), rng.uniform(-74, 66)
        i, j = int((90 - py) / L.dx), int((px + 90) / L.dx)
        w = int(1.6 / L.dx)
        if rock[i - w:i + w + 1, j - w:j + w + 1].max() > 0.2 or ins[i, j] < 13 or rng.random() > wood[i, j] or any(math.hypot(px - q[0], py - q[1]) < 5.5 for q in spots):
            continue
        spots.append((px, py))
        F.leafy(px, py, kr.at(L, px, py), rng.uniform(6.5, 10.0), rng.uniform(2.8, 4.0), layers=3, which=int(rng.integers(0, 2)), start=0.45, tone=rng.uniform(1.0, 1.25))
    gc = F.shade(L, gc, 0.45)
    # ---- the limestone, painted as the camera sees it
    light = dict(ambient=0.60, ao_strength=0.60, ao_radius=12, sun=(1.08, 1.0, 0.90), sky=(0.92, 0.98, 1.08))
    f = kr.Front(L, L.alpha > 0.994, light, wall=0.55, cap=1.30)
    rel = np.clip((H - ground) / np.maximum(top, 1), 0, 1.2)

    def stone(t, z, n1, n2, flute, ph):
        a = ramp(t + 0.10 * n2, [(0.0, '#8a8778'), (0.30, '#aeac9f'), (0.65, '#cbc9bd'), (1.0, '#e9e6da')])          # weathered light on the tips
        a = lerp(a, '#6f7067', 0.50 * sstep(0.05, 0.55, flute))
        a = lerp(a, '#cfae84', 0.45 * sstep(0.15, 0.55, n1) * sstep(0.75, 0.2, t))                                # rust and clay in the lower walls
        return tint(a, 1 + ph)
    low = lerp(gc, stone(rel, L.H, L.noise(13, 4, 11), L.noise(5, 4, 12), L.noise(2.2, 3, 13), 0.14 * L.photo('crag', 26)), rock)
    pic = stone(f.see(rel), f.P[..., 2], f.noise3(13, 4, 11), f.noise3(6, 4, 12), f.noise3(3.0, 4, 13, 0, 0.16), 0.15 * f.photo('cliff', 20) + 0.13 * f.photo('crag', 22) + 0.11 * f.noise3(1.8, 2, 14, 0, 0.6))
    z = f.P[..., 2]
    v, k, t = kr.beds(z + 40 + 1.0 * f.noise3(11, 3, 15), 5.2, 61, 0.95)                                             # bedding: ledges and dark seams across the walls
    pic = tint(pic, 0.93 + 0.14 * kr.dice(64, 62)[k])
    pic = lerp(pic, '#5f6058', 0.45 * sstep(0.72, 1.0, np.abs(v)) * sstep(-0.35, 0.25, f.noise3(7, 3, 16)) * sstep(0.6, 0.35, f.N[..., 2]))
    f.paint(lerp(f.see(gc), pic, sstep(0.3, 1.8, z - f.see(ground) + 0.9 * f.noise3(3.5, 3, 17))), sharpen=0.38)
    parts, tex = L.finish(NAME, low, nvert=3000, fit_sigma=0.4)
    f.finish(parts, tex, NAME)
    F.finish(parts, tex)
    return parts, tex


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
