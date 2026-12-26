# -*- coding: utf-8 -*-
"""Richat Structure, the Eye of the Sahara: worn rings of tilted rock with sand between them and a pale broken dome."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403

NAME = 'hz_nw_richat'
TERRAINS = ['desert', 'dunes']
# ring radius, height, width of the steep inner face, width of the dip slope outside
RINGS = [(14, 3.4, 2.2, 6.0), (23, 4.8, 2.6, 5.5), (33, 5.6, 3.0, 9.0), (47, 6.8, 3.2, 8.0), (58, 5.0, 3.0, 7.0), (71, 5.2, 3.6, 12.0)]


def build(n=768):
    L = Land(n, 180, 111)
    X, Y = L.X, L.Y
    wx, wy = warp(X, Y, 7.5, 1 / 36.0, 5, 5)
    a = np.arctan2(wy, wx)
    r = np.hypot(wx * 0.98, wy * 1.04) * (1 + 0.035 * np.sin(2 * a + 0.7) + 0.022 * np.sin(5 * a + 2))
    H = np.full(X.shape, 3.0)
    rockm, ringi = np.zeros(X.shape), np.zeros(X.shape)
    for i, (R, h, wi, wo) in enumerate(RINGS):
        d = r - R + 1.3 * L.noise(9, 4, 20 + i)
        prof = np.where(d < 0, sstep(-wi, 0, d), (1 - np.clip(d / wo, 0, 1)) ** 1.5)
        gap = 0.62 + 1.25 * fbm(np.cos(a) * 1.9 + r / 40, np.sin(a) * 1.9, 1.0, 4, 30 + i)                     # the rings are broken
        z = h * prof * np.clip(gap, 0.05, 1.15)
        rockm = np.where(z > H - 3.0, np.maximum(rockm * 0.0 + sstep(0.22, 0.60, prof * np.clip(gap, 0, 1)), 0), rockm)
        ringi = np.where(z > H - 3.0, i, ringi)
        H = np.maximum(H, 3.0 + z)
    core = np.clip(1 - r / 11.0, 0, 1)
    H = np.maximum(H, 3.0 + 6.0 * core ** 0.7 * (0.55 + 0.8 * L.ridges(6, 4, 8)))
    H = H + 1.4 * (L.ridges(10, 5, 9) - 0.45) * sstep(3.5, 7, H) + 0.35 * L.noise(4, 4, 10)
    H, L.flow = erode(H, L.dx, 50000, 4, ero=0.24, dep=0.55, wet=sstep(4, 9, H) * 0.8 + 0.2)
    # drifting sand from the north-east lies in the lee and fills the moats
    sand_z = 4.0 + 0.9 * L.noise(26, 4, 11) + 0.35 * np.sin((X * 0.6 + Y * 0.8) * 0.55 + 2 * L.noise(20, 3, 12))
    sandm = sstep(-0.6, 0.8, sand_z - H)
    L.H = smax(H, sand_z, 0.8)
    ins = L.outline(87, 0.13, 1 / 34.0)
    L.foot(ins, 24, top=4, low=-12, rise=0.35)
    # ---- colours: quartzite rings grey-blue to violet brown, limestone buff, sand gold
    N = normals(L.H, L.dx, 0.7)
    tone = ringi / 5.0 + 0.14 * L.noise(14, 4, 13)
    rock = ramp(tone, [(0.0, '#cbb692'), (0.22, '#a49a90'), (0.42, '#8f9096'), (0.58, '#b09476'), (0.80, '#94908f'), (1.0, '#ad9068')])
    strat = 0.5 + 0.5 * np.sin(r * 2.7 + 1.8 * L.noise(12, 4, 14))                                          # thin tilted beds as fine rings
    rock = tint(rock, 1 + 0.20 * L.photo('crag', 32) + 0.12 * L.photo('pebble', 24) + 0.13 * (strat - 0.5))
    sand = tint(lerp('#d9a866', '#c78e4a', 0.5 + 0.8 * L.noise(24, 4, 15)), 1 + 0.07 * L.photo('dune', 40) + 0.06 * L.photo('sand', 24))
    pale = tint('#e4d0a8', 1 + 0.10 * L.photo('crackle', 28))
    col = lerp(sand, pale, 0.55 * sstep(0.1, 0.5, L.noise(15, 4, 16)) * sstep(74, 50, r))
    m = np.clip(sstep(4.6, 6.4, L.H) * (0.45 + 0.75 * sstep(0.97, 0.80, N[..., 2]) + 0.45 * rockm), 0, 1) * (1 - 0.8 * sandm)
    col = lerp(col, rock, m)
    col = lerp(col, tint('#e9dcc2', 1 + 0.16 * L.photo('crag', 24)), 0.85 * sstep(0.10, 0.30, core) * (1 - sandm))
    col = lerp(col, '#7d7048', 0.35 * sstep(0.55, 0.9, L.flow) * sstep(80, 60, r))                          # scrub along the wadis
    col = tint(col, 1 + 0.10 * np.clip(L.cavity(1.2) / 0.5, -1.4, 1))
    return L.finish(NAME, col, nvert=2300, ambient=0.52, ao_strength=0.6, ao_radius=10)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
