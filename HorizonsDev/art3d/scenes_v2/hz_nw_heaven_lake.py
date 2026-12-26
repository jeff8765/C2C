# -*- coding: utf-8 -*-
"""Heaven Lake, Mount Paektu: a deep blue crater lake inside a broken ring of pale peaks, forest on the lower slopes."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403

NAME = 'hz_nw_heaven_lake'
TERRAINS = ['taiga', 'rocky', 'tundra']
LAKE = 15.0


def build(n=768):
    L = Land(n, 180, 77)
    X, Y = L.X, L.Y
    x, y = X, Y - 6.0
    wx, wy = warp(x, y, 4.0, 1 / 20.0, 5, 4)
    a = np.arctan2(y, x)
    r = np.hypot(wx * 0.95, wy * 1.08)
    Rr = 44 * (1 + 0.06 * np.sin(2 * a + 1) + 0.05 * np.sin(5 * a))
    peaks = 15 * ridge(np.cos(a) * 1.7, np.sin(a) * 1.7, 1.0, 4, 7) - 6
    rim = 27 + peaks + 5 * np.sin(a) + 3 * np.sin(2 * a + 0.4)                                       # higher behind, lower towards the camera
    gate = np.mod(a + math.pi / 2 + 0.35 + math.pi, 2 * math.pi) - math.pi
    rim = rim - 9 * np.exp(-(gate / 0.20) ** 2)                                                      # the outlet
    inner = rim - 0.95 * (Rr - r) - 5 * sstep(0, 6, Rr - r) - 3.0 * (L.ridges(11, 5, 1) - 0.45) * sstep(0, 5, Rr - r)
    outer = rim * (1 - np.clip((r - Rr) / 44.0, 0, 1)) ** 1.5
    H = np.where(r < Rr, inner, outer)
    H = H + sstep(0, 8, r - Rr) * sstep(5, 16, H) * (4.0 * (L.ridges(24, 6, 2) - 0.45) + 0.9 * L.noise(5, 4, 3))
    H, L.flow = erode(H, L.dx, 80000, 4, ero=0.32, dep=0.3, wet=sstep(LAKE - 1, LAKE + 6, np.where(r < Rr, H, 99)) * sstep(6, 14, H))
    lake = sstep(0.35, -0.35, H - LAKE) * (r < Rr)
    depth = np.clip(LAKE - H, 0, 30) * (r < Rr)
    L.H = np.where((r < Rr) & (H < LAKE), LAKE, H)
    ins = L.outline(85, 0.15, 1 / 36.0)
    L.foot(ins, 24, top=6, low=-13, rise=2.6)
    # ---- colours: pale pumice, ochre tuff, dark crags, snow patches, larch and birch forest below
    N = normals(L.H, L.dx, 0.8)
    pum = lerp('#b9b0a0', '#93897b', 0.5 + 0.8 * L.noise(16, 4, 4))
    pum = lerp(pum, '#a4835f', 0.6 * sstep(0.0, 0.5, L.noise(12, 4, 5)))
    pum = tint(pum, 1 + 0.17 * L.photo('pebble', 30) + 0.14 * L.photo('crag', 36))
    crag = tint('#6d635a', 1 + 0.28 * L.photo('crag', 30) + 0.16 * L.photo('cliff', 26, 2))
    col = lerp(pum, crag, sstep(0.72, 0.46, N[..., 2] + 0.10 * L.noise(6, 4, 6)))
    grass = tint(lerp('#73783f', '#8a8a50', 0.5 + L.noise(20, 4, 7)), 1 + 0.18 * L.photo('moss', 38))
    line = 17 + 5 * L.noise(15, 5, 8)
    col = lerp(col, grass, sstep(9, 0, L.H - line) * sstep(0.45, 0.7, N[..., 2]) * (r > Rr))
    snow = L.snow(25, 8, (0.52, 0.74), 14, hollow=1.0) * 0.95
    col = lerp(col, tint(np.array([0.92, 0.95, 0.98]), 1 + 0.03 * L.photo('ice', 40)), snow)
    wd = sstep(0, -5, L.H - line) * (r > Rr) * sstep(5, 22, ins) * sstep(-0.5, 0.05, L.noise(17, 5, 9) + 0.12)
    tc, cov = L.trees(wd, 2.5, 1.6, 3.0, dark='#22341d', light='#56703a')
    col = lerp(col, tc, 0.95 * cov)
    wat = lerp('#4f9db4', '#1d5594', sstep(0.2, 5.0, depth))
    wat = lerp(wat, '#123c7c', 0.6 * sstep(5, 16, depth))
    wat = tint(wat, 1 + 0.07 * L.noise(10, 4, 10) + 0.05 * L.photo('ice', 36))
    col = lerp(col, wat, lake)
    return L.finish(NAME, col, nvert=2500, uvwarp=0.35, vweight=1 + 0.4 * (np.abs(r - Rr) < 6), ambient=0.48, ao_strength=0.8)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
