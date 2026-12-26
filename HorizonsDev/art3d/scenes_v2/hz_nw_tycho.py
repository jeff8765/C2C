# -*- coding: utf-8 -*-
"""Tycho, Moon: a young sharp crater - slumped terraces, central peak pair, dark halo - and bright rays far over grey ground."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import importlib          # noqa: E402
import k_space            # noqa: E402
ks = importlib.reload(k_space)        # the pool may still hold an older one in memory

NAME = 'hz_nw_tycho'
TERRAINS = ['lunar_highland']
R = 27.0
# slump scarps of the wall: mean radius, wander, share of the drop, width of the face, bays around
SCARPS = [(23.0, 2.3, 1.0, 1.7, 7), (19.4, 2.5, 1.1, 1.7, 6), (16.0, 2.0, 0.7, 1.6, 8)]
# main rays: angle, start, length, half width at start and end, distance beside the centre (real rays are not all radial)
RAYS = [(-86, 39, 56, 1.8, 3.6, -3), (-69, 40, 40, 1.2, 2.4, 6), (-50, 38, 60, 2.4, 4.8, -4), (-33, 41, 38, 1.0, 2.0, 8), (-24, 40, 46, 1.4, 3.0, 2),
        (-6, 38, 58, 2.5, 5.0, 0), (14, 42, 40, 1.2, 2.4, -6), (31, 39, 58, 1.8, 3.8, 4), (56, 39, 52, 2.4, 4.6, -2), (79, 41, 42, 1.2, 2.6, 5), (101, 40, 48, 1.9, 3.8, -4),
        (126, 43, 32, 1.0, 2.2, 3), (171, 45, 34, 1.0, 2.2, -5), (199, 40, 52, 1.8, 3.8, 3), (216, 41, 38, 1.1, 2.4, -7), (236, 38, 60, 2.5, 5.0, 1),
        (254, 40, 48, 1.3, 2.8, 6)]



def build(n=768):
    L = Land(n, 180, 211)
    X, Y = L.X, L.Y
    cx, cy = 0.0, 3.0
    x, y = X - cx, Y - cy
    a, rr = np.arctan2(y, x), np.hypot(x, y)
    rim = R * (1 + 0.030 * np.cos(6 * a + 0.4) + 0.022 * np.cos(5 * a + 2.0)) + 1.3 * ks.scallop(L, a, 15, 2, 1) - 0.5
    r = rr * R / rim                                                                                # the crest is at r = R
    q = r / R
    Q = np.maximum(q, 1)
    # ---- the relief the light sees, 0 = the plain
    crestz = 3.8 + 1.3 * ks.around(L, a, 9, 4, 2)
    hum = 0.8 * (ks.polar(L, a, r, 30, 11, 5, 3, 1) - 0.42) + 0.9 * (L.ridges(9, 5, 4) - 0.42) + 0.5 * L.noise(5, 4, 5)
    G = crestz * Q ** -3.4 + 2.6 * hum * sstep(1.0, 1.12, q) * Q ** -2.8 + 0.6 * L.noise(24, 5, 6) * sstep(1.2, 1.8, q)
    # the wall: a scarp under the crest, then slumped blocks that run into each other and lean back
    DROP = 13.6
    share = [1.15 + 0.5 * ks.around(L, a, 6, 2, 10)] + [p[2] * np.clip(1 + 1.5 * ks.around(L, a, 6, 2, 11 + i), 0.15, 2) for i, p in enumerate(SCARPS)]
    tot = sum(share)
    wall, scarp = crestz.copy(), np.zeros(X.shape)
    for i, (s, wan, _, w, k) in enumerate([(R, 0, 1, 3.0, 1)] + SCARPS):
        si = s + (wan * (1.3 * ks.scallop(L, a, k, 2, 20 + i) - 0.15) + 0.35 * L.noise(4, 3, 30 + i) if i else 0)
        e = (si - r) / w
        d = DROP * share[i] / tot
        wall = wall - d * sstep(0, 1, e) + 0.20 * d * np.clip((e - 1) / 2.4, 0, 1) * (i < 3)
        scarp = np.maximum(scarp, sstep(0, 0.3, e) * sstep(1.25, 0.8, e))
    wall = wall + (0.8 * (L.ridges(5.5, 5, 7) - 0.45) + 0.22 * L.noise(2.6, 3, 8)) * sstep(R, R - 2, r)
    fl = 3.8 - DROP
    rough = sstep(-0.12, 0.25, L.noise(20, 3, 9))                                                  # one half hummocks, one half ponds of melt
    floor = fl + 0.8 + rough * (0.9 * L.noise(5, 5, 12) + 1.5 * (L.ridges(4.5, 4, 13) - 0.45)) + 0.12 * L.noise(4, 3, 14)
    inside = smax(wall, floor, 0.9)
    # central peak: a ragged massif and a lower partner north-east of it
    px, py = (x + 1.2) * 1.12, (y - 0.2) * 1.12
    pk = np.maximum(12.0 - 1.55 * np.hypot(px * 0.85 + py * 0.30, py * 1.25 - px * 0.25), 7.8 - 1.5 * np.hypot(px - 6.0, (py - 4.4) * 1.1))
    pk = np.maximum(pk, 4.8 - 1.2 * np.hypot((px + 4.8) * 0.9, py + 3.6)) + 3.8 * (L.ridges(5, 5, 15) - 0.45)
    inside = smax(inside, fl + 0.5 + pk, 0.8)
    G = np.where(r < R, inside, G)
    G, _ = ks.pocks(L, G, 260, 0.5, 1.6, 1, 2.3, chance=lambda u, v: 0.95 if np.hypot(u - cx, v - cy) > R * 1.5 else 0.03, depth=0.45, rim=0.16)
    geo = L.outline(90, 0.05, 1 / 34.0, 1)
    ks.seat(L, G, geo, 40, hi=10.8, top=3.6, low=-9, rise=0.24, curve=0.012, k=0.62)
    # ---- the rays lie on the plain and reach on where the plain itself has faded out
    rays = np.zeros(X.shape)
    for i, (ang, s, ln, w0, w1, off) in enumerate(RAYS):
        rays = 1 - (1 - rays) * (1 - ks.ray(L, cx, cy, ang, s, ln, w0, w1, off, i, 0.5))
    lop = 0.75 + 0.35 * np.cos(a + 0.5)                                                             # the splash is weak towards the west
    med = np.clip(2.6 * (ks.polar(L, a, r, 60, 46, 4, 40, 0) + 0.02), 0, 1) * sstep(1.42, 1.65, q) * sstep(3.1, 1.6, q)
    fine = np.clip(2.4 * (ks.polar(L, a, r, 130, 70, 3, 41, 0) + 0.05), 0, 1) * sstep(1.40, 1.62, q) * sstep(2.6, 1.5, q)
    rays = np.clip(1 - (1 - rays) * (1 - 0.70 * med * lop) * (1 - 0.45 * fine * lop), 0, 1)
    base = L.outline(70, 0.24, 1 / 24.0)
    L.alpha = np.maximum(L.fade(base, 34, 0.7, 3), sstep(0.04, 0.40, rays)) * L.fade(geo, 18, 0.35, 5)
    L.alpha = np.maximum(L.alpha, 0.005 * (geo > 1))
    # ---- colours
    plain = lerp('#74736f', '#868481', 0.5 + 0.9 * L.noise(24, 5, 16))
    halo = sstep(1.62, 1.22, q + 0.16 * L.noise(9, 4, 17) + 0.12 * ks.around(L, a, 16, 4, 18))
    col = lerp(plain, '#53514f', 0.80 * halo)
    col = lerp(col, '#c4c1ba', 0.85 * sstep(1.13, 1.0, q + 0.06 * L.noise(5, 4, 19)))                      # bright broken crest
    col = lerp(col, '#f3f0e8', 0.96 * rays)
    ic = lerp('#bdbab4', '#efebe2', np.clip(0.9 * scarp + 0.35 * L.noise(7, 4, 20), 0, 1))
    low = sstep(fl + 3.0, fl + 1.2, G)
    ic = lerp(ic, '#b0ada7', 0.9 * low)
    ic = lerp(ic, '#85837f', 0.8 * low * (1 - rough))                                               # smooth dark ponds of impact melt
    ic = lerp(ic, '#f0ece3', 0.9 * sstep(fl + 3.5, fl + 7, G) * sstep(13, 9, rr))                         # the peaks are the brightest rock
    col = np.where((r < R)[..., None], ic, col)
    col = tint(col, 1 + 0.15 * L.photo('crag', 40) + 0.08 * L.photo('fold', 60) + 0.05 * L.photo('pebble', 22))
    col = tint(col, 1 + 0.12 * np.clip(L.cavity(1.0) / 0.5, -1.4, 1))
    return L.finish(NAME, col, nvert=2800, vweight=1 + 1.2 * (r < R * 1.1), ambient=0.36, ao_strength=0.65, ao_radius=16, elevation=31,
                    sky=(1.0, 1.0, 1.02), sun=(1.02, 1.0, 0.97), sun_soft=0.05)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
