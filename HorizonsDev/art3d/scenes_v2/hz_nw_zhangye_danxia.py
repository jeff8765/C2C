# -*- coding: utf-8 -*-
"""Zhangye Danxia: gullied ridges striped red, ochre, cream and slate where tilted beds meet the slopes."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403

NAME = 'hz_nw_zhangye_danxia'
TERRAINS = ['badland', 'rocky', 'barren']
STRIPES = [(0.00, '#9e3b26'), (0.10, '#b5492c'), (0.13, '#d98b4a'), (0.21, '#e0a35c'), (0.24, '#efdcae'), (0.29, '#ead09b'), (0.32, '#c8602f'),
           (0.42, '#a63f28'), (0.45, '#8f978c'), (0.51, '#a8ae9f'), (0.54, '#f0dfb6'), (0.59, '#e2b45f'), (0.68, '#d68b3c'), (0.71, '#b24a2e'),
           (0.80, '#8f3324'), (0.83, '#e9cf9c'), (0.88, '#808c86'), (0.93, '#99a298'), (0.96, '#c96a38'), (1.00, '#9e3b26')]


def build(n=768):
    L = Land(n, 180, 66)
    X, Y = L.X, L.Y
    th = math.radians(24)
    u, v = X * math.cos(th) + Y * math.sin(th), -X * math.sin(th) + Y * math.cos(th)
    H = np.full(X.shape, 2.0)
    rng = np.random.default_rng(3)
    for vc, hh, u0, u1, k in ((-39, 25, -52, 46, 0.80), (0, 38, -66, 66, 0.86), (39, 31, -54, 50, 0.84)):
        s = np.linspace(u0, u1, 34)
        w = vc + 6 * np.sin(s / 21.0 + rng.random() * 6) + 2.5 * np.sin(s / 7.0 + rng.random() * 6)
        env = np.clip(np.sin(np.linspace(0.12, math.pi - 0.12, 34)), 0, 1) ** 0.7
        hs = hh * env * (0.80 + 0.22 * np.sin(s / 11.0 + rng.random() * 6) + 0.07 * np.sin(s / 4.3))
        px, py = s * math.cos(th) - w * math.sin(th), s * math.sin(th) + w * math.cos(th)
        H = smax(H, crest(X, Y, np.stack([px, py], 1), hs, k * 1.35, k * 1.15, 0.006), 3.0)
    # spurs and gullies that run down the flanks, square to the ridges
    g = ridge(u + 4 * L.noise(22, 3, 1), v * 0.30, 1 / 11.0, 4, 17)
    H = H + sstep(5, 15, H) * (4.6 * (g - 0.45) + 0.3 * L.noise(4, 4, 2))
    H, L.flow = erode(H, L.dx, 90000, 4, ero=0.30, dep=0.25, wet=sstep(4, 14, H))
    L.H = np.maximum(H, 1.0 + 0.8 * L.noise(16, 4, 3))
    ins = L.outline(86, 0.16, 1 / 36.0)
    L.foot(ins, 24, top=5, low=-13, rise=0.9)
    # ---- beds dip to the north-east; their outcrops bend with every spur
    N = normals(L.H, L.dx, 0.7)
    bed = 0.95 * L.H + 0.36 * u + 0.10 * v + 2.6 * L.noise(44, 3, 4) + 0.35 * L.noise(7, 4, 5)
    col = ramp(np.mod(bed / 33.0 + 0.1, 1.0), STRIPES)
    fine = np.sin(bed * 4.1) * 0.06 + np.sin(bed * 9.7 + 1) * 0.035
    col = tint(col, 1 + fine + 0.13 * L.photo('pebble', 26) + 0.10 * L.photo('relief', 40) + 0.07 * L.photo('crag', 30))
    wash = np.clip(sstep(0.45, 0.95, L.flow) * 0.5 + 1.2 * sstep(11, 4, L.H), 0, 1)                               # mixed mud in the gullies and flats
    mud = tint(lerp('#a9694a', '#b98a62', 0.5 + L.noise(18, 4, 6)), 1 + 0.15 * L.photo('crackle', 32) + 0.10 * L.photo('pebble', 24))
    col = lerp(col, mud, 0.9 * wash * sstep(0.50, 0.80, N[..., 2] + 0.25 * sstep(0.4, 0.9, L.flow)))
    col = lerp(col, tint('#8a7357', 1 + 0.18 * L.photo('crackle', 36)), 0.6 * sstep(20, 4, ins))
    col = tint(col, 1 + 0.10 * np.clip(L.cavity(1.3) / 0.6, -1.4, 1))
    return L.finish(NAME, col, nvert=2500, uvwarp=0.3, ambient=0.54, ao_strength=0.75)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
