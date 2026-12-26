# -*- coding: utf-8 -*-
"""Olympus Mons: a vast shield of lava flows above its broken scarp, nested calderas at the top."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403

NAME = 'hz_nw_olympus_mons'
TERRAINS = ['martian_plains', 'martian_barren', 'martian_rocky']


def build(n=768):
    L = Land(n, 180, 44)
    X, Y = L.X, L.Y
    x, y = X, Y - 4.0
    r, a = np.hypot(x, y), np.arctan2(y, x)
    wob = 1 + 0.07 * np.sin(3 * a + 0.8) + 0.05 * np.sin(5 * a + 2.0) + 0.07 * fbm(np.cos(a) * 3, np.sin(a) * 3, 1.0, 4, 5)
    R = 69 * wob
    q = r / R
    H = 11 + 27 * np.clip(1 - q, 0, 1) ** 1.05
    H = H + 1.1 * sstep(0.2, 0.9, q) * np.sin(q * 26 + 1.5 * L.noise(30, 3, 1)) * sstep(1.0, 0.85, q)       # flank terraces
    flows = ridge(np.cos(a) * 6 + 1.1 * L.noise(26, 4, 2), np.sin(a) * 6 + 1.1 * L.noise(26, 4, 22), 1.0, 5, 13)                         # radial lava flows
    H = H + sstep(0.16, 0.45, q) * (1.7 * (flows - 0.45) + 0.8 * L.noise(9, 5, 3))
    # ---- the scarp: a cliff cut back in bays, flows that spilled over it, the grooved ground outside
    e = (r - R) + 6.5 * (L.ridges(17, 5, 4) - 0.5) * sstep(20, 0, np.abs(r - R))
    drape = sstep(0.25, 0.7, np.cos(a * 2 + 2.6) + 0.5 * L.noise(30, 3, 5))
    wall = np.clip(e / (5 + 13 * drape), 0, 1)
    wall = wall * wall * (3 - 2 * wall)
    out = 3.6 * sstep(19, 0, e) * (0.4 + 0.9 * L.ridges(12, 4, 6))
    H = H * (1 - wall) + out * wall
    # ---- calderas
    dep = np.zeros_like(H)
    for px, py, pr, dd in ((0, 5, 14.5, 5.0), (9, 0, 9.5, 7.5), (-8, 0.5, 9.0, 6.5), (1, -5.0, 9.0, 9.0), (-2, 13.0, 7.5, 8.0), (12, 9, 5.5, 7.0)):
        c = np.hypot(X - px, Y - 4 - py) + 0.9 * L.noise(6, 3, 7)
        dep = np.maximum(dep, dd * sstep(pr, pr - 2.0, c))
    H = np.where(dep > 0, np.minimum(H, L.blur(H, 5) - dep + 0.25 * L.noise(3, 3, 8)), H)
    for px, py, pr in ((24, 6, 3.4), (-30, -14, 2.6), (12, -34, 2.2), (-14, 34, 2.8)):                         # young impact craters
        c = np.hypot(X - px, Y - py) / pr
        H = H + np.where(c < 1, -1.7 * (1 - c ** 2) + 0.7 * c ** 4, 0.7 * np.exp(-(c - 1) * 3))
    H, L.flow = erode(H, L.dx, 26000, 4, ero=0.25, dep=0.3, wet=0.15 + 0.85 * sstep(6, 0, np.abs(e - 3)))
    L.H = H
    ins = L.outline(87, 0.10, 1 / 34.0)
    L.foot(ins, 20, top=4, low=-13, rise=4, round_=2)
    # ---- colours: dust over dark basalt
    N = normals(L.H, L.dx, 0.8)
    dust = lerp('#dc7a2e', '#eb9f52', 0.5 + 0.8 * L.noise(38, 4, 9))
    dust = lerp(dust, '#a85a2a', 0.6 * sstep(0.50, 0.75, flows) * sstep(0.2, 0.5, q))
    dust = tint(dust, 1 + 0.13 * L.photo('fold', 60) + 0.12 * L.photo('plain', 36) + 0.05 * L.photo('pebble', 26))
    rock = tint('#83492c', 1 + 0.26 * L.photo('crag', 34) + 0.14 * L.photo('cliff', 28, 2))
    col = lerp(dust, rock, sstep(0.80, 0.55, N[..., 2] + 0.10 * L.noise(6, 4, 10)))
    col = lerp(col, '#f2bd80', 0.5 * sstep(0.05, 0.5, L.noise(20, 4, 11)) * sstep(0.72, 0.92, N[..., 2]) * sstep(0.5, 0.2, q))
    col = lerp(col, tint('#a8602f', 1 + 0.12 * L.photo('crackle', 30)), 0.65 * sstep(0.3, 0.8, dep / 11.0))
    col = tint(col, 1 + 0.09 * np.clip(L.cavity(1.2) / 0.5, -1.4, 1))
    return L.finish(NAME, col, nvert=2300, vweight=1 + 0.8 * sstep(30, 44, L.H), ambient=0.48, ao_strength=0.8,
                    sky=(1.0, 0.95, 0.98), sun=(1.05, 0.98, 0.88))


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
