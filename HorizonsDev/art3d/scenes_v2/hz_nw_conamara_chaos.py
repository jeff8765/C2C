# -*- coding: utf-8 -*-
"""Conamara Chaos, Europa: a shattered crust - pale rafts drifted and turned in red-brown rubble, their ridges no longer in line."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import importlib          # noqa: E402
import k_space            # noqa: E402
ks = importlib.reload(k_space)        # the pool may still hold an older one in memory

NAME = 'hz_nw_conamara_chaos'
TERRAINS = ['europa']
# the old double ridges: direction (degrees), distance from the origin, half distance of the two crests, height
BIG = [(152, -60, 1.7, 1.7), (157, -13, 2.0, 1.9), (149, 31, 1.7, 1.6), (47, -52, 1.2, 1.0), (64, -8, 1.7, 1.5), (54, 40, 1.3, 1.1), (104, -40, 1.0, 0.9), (20, 48, 1.0, 0.9)]


def old_crust(L, x, y):
    """Relief and red stain of the unbroken ridged plain at (x, y): a few long double ridges over bundles of small ones."""
    h, st = np.zeros(x.shape), np.zeros(x.shape)
    small = [(152 + 5 * math.sin(k * 2.3), -78 + 7.6 * k + 2.4 * math.sin(k * 5.1), 0.62 + 0.18 * math.sin(k * 1.7), 0.75 + 0.25 * math.sin(k * 3.3)) for k in range(21)]
    small += [(60 + 6 * math.sin(k * 1.9), -70 + 21 * k + 5 * math.sin(k * 4.1), 0.62, 0.6) for k in range(7)]
    for i, (deg, off, w, ht) in enumerate(small + BIG):
        q = math.radians(deg)
        d = np.abs(-x * math.sin(q) + y * math.cos(q) - off + 1.5 * fbm(x, y, 1 / 38.0, 2, 500 + i))
        band = np.exp(-(d / (2.6 * w)) ** 2)
        h = h * (1 - 0.8 * band) + ht * (np.exp(-((d - w) / (0.60 * w)) ** 2) + 0.35 * band)              # the younger ridge runs over the older one
        st = np.maximum(st, np.exp(-(d / (2.3 * w)) ** 2) * min(1.0, 0.50 + 0.30 * ht))
    return h, st


def build(n=768):
    L = Land(n, 180, 261)
    X, Y = L.X, L.Y
    rng = np.random.default_rng(69)
    # ---- the crust breaks along straight lines into large and small pieces
    P = ks.sites(95, 96, lambda x, y: 11.0 + 19.0 * max(0.0, math.sin(x / 19.0 + 46.6) * math.cos(y / 21.0 + 31.8)) + (4 if math.hypot(x, y) > 66 else 0), 46)
    own, edge = ks.voronoi(X + 0.7 * L.noise(7, 3, 1), Y + 0.7 * L.noise(7, 3, 2), P)
    k = len(P)
    ang = np.arctan2(P[:, 1], P[:, 0])
    far = np.hypot(P[:, 0], P[:, 1] * 1.05) > 52 + 8 * np.sin(2 * ang + 1.0) + 5 * np.sin(5 * ang)
    raft = ~far & (rng.random(k) < 0.74)
    turn = np.radians(rng.normal(0, 19, k)) * raft
    sh = rng.normal(0, 4.5, (k, 2)) * raft[:, None]
    tilt = rng.normal(0, 0.055, (k, 2)) * raft[:, None]
    lift = np.where(far, -0.5, rng.uniform(-0.6, 2.4, k))
    gap = np.where(far, -9.0, rng.uniform(1.2, 3.2, k))
    x0, y0 = X - P[own, 0], Y - P[own, 1]
    c, s = np.cos(turn[own]), np.sin(turn[own])
    hx, stain = old_crust(L, P[own, 0] + c * x0 + s * y0 + sh[own, 0], P[own, 1] - s * x0 + c * y0 + sh[own, 1])
    # the border between the unbroken plain and the chaos: distance of plain cells from the nearest broken one
    isfar = far[own]
    dplain = ndi.distance_transform_edt(isfar) * L.dx
    solid = np.where(isfar, sstep(0.0, 1.7, dplain - 0.6 * L.noise(6, 3, 3)), sstep(0.0, 1.7, edge - gap[own] - 0.7 * L.noise(6, 3, 4)) * raft[own])
    top = 0.9 + 1.05 * lift[own] + tilt[own, 0] * x0 + tilt[own, 1] * y0 + hx
    # ---- the matrix: refrozen slush full of blocks
    f1, f2, cid = cells(X, Y, 1 / 4.6, 5, 1.0)
    g1, g2, cid2 = cells(X, Y, 1 / 2.3, 6, 1.0)
    chunk = sstep(0.05, 0.28, f2 - f1) * sstep(0.74, 0.80, cid)
    crumb = sstep(0.05, 0.40, g2 - g1) * sstep(0.50, 0.65, cid2)
    mud = -3.4 + 1.0 * L.noise(12, 4, 7) + 1.5 * chunk * (0.5 + cid) + 0.45 * crumb + 1.1 * (L.ridges(5, 5, 14) - 0.45) + 0.35 * L.noise(3, 4, 8)
    G = mud + (np.maximum(top, mud) - mud) * solid
    ins = L.outline(89, 0.13, 1 / 30.0)
    ks.seat(L, G, ins, 27, hi=9.0, top=3.0, low=-12, rise=0.20, curve=0.010, k=0.72)
    # ---- colours
    blue = lerp('#a3bbdd', '#cfdcee', 0.5 + 0.9 * L.noise(20, 5, 9))
    cream = lerp('#dbe4ec', '#f6f1e4', 0.5 + 0.9 * L.noise(26, 4, 10))
    tone = (np.sin(np.arange(k) * 12.9) * 0.5 + 0.5)[own]
    crust = lerp(blue, cream, np.where(isfar, 0.30 * sstep(50, 24, ins), 0.45 + 0.5 * tone))
    crust = lerp(crust, ks.ground(L, 'europa'), 0.9 * sstep(38, 10, ins))
    crust = tint(crust, 1 + 0.08 * L.photo('ice', 44) + 0.05 * L.photo('frost', 30))
    crust = lerp(crust, '#a86f52', 0.80 * stain * np.clip(0.70 + 0.7 * L.noise(9, 4, 11), 0, 1) * sstep(6, 26, ins))
    mat = lerp('#93604c', '#cfa286', 0.5 + 0.9 * L.noise(10, 5, 12))
    mat = tint(mat, 1 + 0.20 * L.photo('crag', 28) + 0.10 * L.photo('pebble', 20))
    mat = lerp(mat, '#e2d6c8', 0.80 * chunk)
    mat = lerp(mat, '#d3b49c', 0.40 * crumb * (1 - chunk))
    wall = tint(lerp('#c4d0de', '#eef1f2', 0.5 + 0.9 * L.noise(4, 4, 15)), 1 + 0.12 * L.photo('crag', 22))      # the broken edges are clean ice
    col = lerp(mat, wall, sstep(0.03, 0.14, solid))
    col = lerp(col, crust, sstep(0.70, 0.97, solid))
    col = tint(col, 1 + 0.12 * np.clip(L.cavity(1.0) / 0.5, -1.4, 1))
    return L.finish(NAME, col, nvert=3000, vweight=1 + 0.6 * (np.hypot(X, Y) < 70), ambient=0.52, ao_strength=0.32, ao_radius=5, elevation=37,
                    sky=(0.94, 0.99, 1.10), sun=(1.04, 1.0, 0.93), sun_soft=0.05)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
