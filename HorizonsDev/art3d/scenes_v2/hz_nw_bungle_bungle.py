# -*- coding: utf-8 -*-
"""Bungle Bungle (Purnululu): beehive domes of every size, shoulder to shoulder, banded orange and grey-green, with
narrow gorges between them and spinifex, gums and palms at the foot."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import trees_v2           # noqa: E402
import importlib          # noqa: E402
import k_rock             # noqa: E402
kr = importlib.reload(k_rock)       # an older pool keeps helper modules in memory

NAME = 'hz_nw_bungle_bungle'
TERRAINS = ['scrub', 'plains', 'barren']
# x, y, radius, height, stretch, turn: the great domes by hand (a massif behind that breaks up into single hives)
BIG = [(-41, 37, 18, 37, 1.15, 0.3), (-13, 45, 19, 43, 1.12, 1.2), (18, 41, 18, 41, 1.0, 0.0), (46, 34, 17, 34, 1.12, 0.6),
       (-57, 11, 13, 25, 0.95, 0.4), (-29, 13, 17, 35, 1.08, 0.9), (3, 17, 14, 31, 1.0, 0.0), (31, 11, 16, 33, 1.10, 2.4), (57, 7, 12, 22, 1.0, 0.0),
       (-44, -14, 14, 27, 1.08, 0.2), (-18, -13, 11.5, 23, 1.0, 0.0), (14, -14, 14, 28, 0.95, 0.5), (42, -15, 12.5, 22, 1.1, 1.0),
       (-28, -37, 10.5, 18, 1.0, 0.0), (28, -38, 11.5, 20, 1.08, 0.7), (3, -39, 7.5, 13, 1.0, 0.0)]


def gorge(X, Y):
    return X + 4 - 8 * np.sin((Y + 6) / 13.0)


def domes():
    """the great ones and, thrown between and before them, many small ones"""
    rng = np.random.default_rng(37)
    out = list(BIG)
    for r0, r1, m in ((6.5, 9, 13), (4, 6, 18), (2.6, 3.6, 16)):
        k = 0
        for _ in range(8000):
            if k >= m:
                break
            r = rng.uniform(r0, r1)
            x, y = rng.uniform(-68, 68), rng.uniform(-60, 58)
            if math.hypot(x / 68.0, (y - 2) / 58.0) > 1 - 0.5 * r / 60 or (abs(gorge(x, y)) < 0.8 * r + 1.5 and y < 5):
                continue
            q = [math.hypot(x - a, y - b) / (r + c) for a, b, c, _, _, _ in out]
            if min(q) < (0.80 if r > 6 else 0.86) or (min(q) > 1.05 and rng.random() < 0.93):
                continue
            out.append((x, y, r, r * rng.uniform(1.8, 2.3), rng.uniform(0.9, 1.15), rng.uniform(0, 3.1)))
            k += 1
    return out


def build(n=768):
    L = Land(n, 180, 211)
    X, Y = L.X, L.Y
    wx, wy = warp(X, Y, 2.2, 1 / 16.0, 3, 3)
    L.H = 3.0 + 1.2 * L.noise(32, 4, 1) + 0.4 * L.noise(7, 4, 2)
    ins = L.outline(86, 0.16, 1 / 34.0)
    L.foot(ins, 25, top=4.5, low=-12, rise=1.4)                                       # the ground sinks away first: domes at the edge keep their shape
    flat_ = L.H
    H = flat_.copy()
    for i, (x, y, r, h, s, t) in enumerate(domes()):
        c, d = math.cos(t), math.sin(t)
        u, v = ((wx - x) * c + (wy - y) * d) / s, (-(wx - x) * d + (wy - y) * c) * s
        q = np.hypot(u, v) / r
        z = 2.0 + h * np.where(q < 1, (1 - np.clip(q, 0, 1) ** 2.7) ** 0.62, 0)                    # a hive: steep at the foot, round on top
        z = np.where(q < 1, z, 2.0 - 3 * (q - 1) * r)
        H = np.maximum(H, z)
    up = sstep(0.8, 4.0, H - flat_)
    H = H + up * (0.9 * L.noise(13, 3, 4) + 0.30 * L.noise(3.5, 3, 5)) - up * 1.6 * sstep(0.80, 0.98, L.ridges(21, 3, 12))
    H, L.flow = erode(H, L.dx, 12000, 4, ero=0.08, dep=0.5, wet=0.35 + 0.65 * up)
    # ---- one stack of gently tilted beds runs through all domes; the dark ones stand out as ribs
    tilt = 0.045 * X + 0.05 * Y

    def bands(z, a):
        v, k, t = kr.beds(z + a + 40, 3.9, 7, 0.95)
        dk = kr.dice(64, 5)[k]
        return ((k % 2) == 0) * (0.70 + 0.30 * dk) * sstep(1.0, 0.72, np.abs(v)) + ((k % 2) == 1) * 0.22 * (dk > 0.55) * sstep(0.45, 0.2, np.abs(v)), dk
    wob = 0.9 * L.noise(24, 3, 6) + 0.35 * L.noise(6, 3, 7)
    H = H + up * 0.65 * (bands(H, tilt + wob)[0] - 0.4)
    L.H = H
    L.alpha = np.maximum(L.alpha, sstep(4.0, 1.5, ndi.distance_transform_edt(H - flat_ < 1.5) * L.dx))         # and no rock stands in the fading rim
    N = normals(L.H, L.dx, 0.7)
    # ---- ground: orange sand, spinifex, the pale stream bed that comes out of the gorge
    sand = tint(lerp('#cf9160', '#bb7848', 0.5 + 0.8 * L.noise(18, 4, 12)), 1 + 0.10 * L.photo('sand', 30) + 0.10 * L.photo('pebble', 26))
    spin = tint(lerp('#aaa05c', '#858a4a', 0.5 + L.noise(10, 4, 13)), 1 + 0.22 * L.photo('scrub', 32))
    ground = lerp(sand, spin, sstep(-0.18, 0.22, L.noise(12, 5, 14) + 0.012 * (L.R - 46)))
    wash = sstep(3.6, 1.9, np.abs(gorge(X, Y)) + 1.2 * L.noise(7, 4, 15)) * sstep(12, 2, Y) * sstep(0, 14, ins)
    ground = lerp(ground, tint('#e8c698', 1 + 0.08 * L.photo('sand', 22)), 0.85 * wash)
    tuft = (1 - sstep(0.5, 2.0, H - flat_)) * sstep(-0.15, 0.3, L.noise(9, 4, 16)) * (1 - wash) * sstep(4, 18, ins)
    tc, cov = L.trees(0.70 * tuft, 2.3, 0.85, 0.9, dark='#6d7039', light='#b5ac66')
    ground = lerp(ground, tc, 0.85 * cov)
    # ---- a few palms in the gorge, snappy gums outside
    F = trees_v2.Foliage(NAME, ['acacia', 'palm', 'leafy'], seed=21, bark='#c9b8a0', palettes={2: ('#3a4c26', '#93a160', '#b8a78c')})
    rng = np.random.default_rng(5)
    free = (1 - sstep(0.3, 1.2, H - flat_)) * sstep(7, 16, ins)
    spots, tries = [], 0
    k9 = lambda a, w: a[max(i - w, 0):i + w + 1, max(j - w, 0):j + w + 1]
    while len(spots) < 30 and tries < 30000:
        tries += 1
        px, py = rng.uniform(-78, 78), rng.uniform(-78, 60)
        i, j = int((90 - py) / L.dx), int((px + 90) / L.dx)
        if k9(free, int(1.4 / L.dx)).min() < 0.5 or any(math.hypot(px - s[0], py - s[1]) < 7 for s in spots):
            continue
        spots.append((px, py))
        z = kr.at(L, px, py)
        if k9(wash, int(4 / L.dx)).max() > 0.5 and rng.random() < 0.8:
            F.palm(px, py, z, rng.uniform(7, 9.5), 3.4, which=1, tone=1.1)
        else:
            F.leafy(px, py, z, rng.uniform(6.0, 8.5), rng.uniform(2.6, 3.5), layers=3, which=2 if rng.random() < 0.6 else 0, tone=1.15)
    ground = F.shade(L, ground, 0.5)
    ground = lerp(ground, '#75673f', 0.60 * sstep(20, 3, ins))                                       # towards the colour of the dry country round it
    # ---- the rock, painted as the camera sees it
    light = dict(ambient=0.53, ao_strength=0.62, ao_radius=14, sun=(1.07, 1.0, 0.88))
    f = kr.Front(L, L.alpha > 0.994, light, wall=0.40, cap=1.32)

    def rock(z, a, nz, ph, n1, n2, n3):
        dark, dk = bands(z, a)
        o = lerp('#fbb676', '#ee9558', 0.5 + 0.9 * n1)
        o = lerp(o, '#fdd0a0', 0.50 * sstep(0.1, 0.5, n2))
        g = lerp('#69665a', '#8b8674', 0.5 + 0.9 * n2)
        c = lerp(o, g, 0.90 * np.clip(dark * (0.86 + 0.5 * n3), 0, 1))
        c = lerp(c, lerp('#a39a83', '#cba27a', 0.5 + n3), 0.55 * sstep(0.80, 0.97, nz) * sstep(10, 22, z))        # flat tops weather to a grey crust
        return tint(c, 1 + ph)
    low = lerp(ground, rock(L.H, tilt + wob, N[..., 2], 0.14 * L.photo('crag', 30), L.noise(14, 4, 8), L.noise(6, 4, 9), L.noise(3, 3, 10)), sstep(1.0, 3.2, H - flat_))
    pic = rock(f.P[..., 2], f.see(tilt + wob), f.N[..., 2], 0.13 * f.photo('crag', 26) + 0.10 * f.photo('pebble', 18) + 0.10 * f.noise3(3.0, 3, 21, 0, 1.6),
               f.noise3(15, 4, 8), f.noise3(6, 4, 9), f.noise3(3, 3, 10, 0, 0.35))
    f.paint(lerp(f.see(ground), pic, sstep(0.6, 2.4, f.P[..., 2] - f.see(flat_) + 0.8 * f.noise3(4, 3, 22))), sharpen=0.45)
    parts, tex = L.finish(NAME, low, nvert=2700)
    f.finish(parts, tex, NAME)
    F.finish(parts, tex)
    return parts, tex


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
