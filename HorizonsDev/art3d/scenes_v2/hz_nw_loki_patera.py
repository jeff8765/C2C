# -*- coding: utf-8 -*-
"""Loki Patera, Io: a horseshoe of black lava crust round a frosted island, glowing where the crust founders at the shore."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403

NAME = 'hz_nw_loki_patera'
TERRAINS = ['io']


def build(n=768):
    L = Land(n, 180, 131)
    X, Y = L.X, L.Y
    wx, wy = warp(X, Y, 4.2, 1 / 22.0, 5, 5)
    lake = np.hypot(wx / 51.0, (wy + 2) / 45.0)
    isle = np.hypot((wx + 1) / 27.0, (wy + 9) / 21.0)
    neck = np.maximum(np.abs(wx - 1 + 0.2 * (wy + 26)) / (22.0 + 0.30 * np.maximum(-wy - 22, 0)), (wy + 9) / 12.0)              # broad land to the southern shore: the lake is a horseshoe
    land = smin(isle, neck, 0.25)
    d_out = (lake - 1) * 46.0                                                                # > 0 outside the lake
    d_in = np.where(lake < 1.02, (1 - land) * 20.0, -9.0)                                                                 # > 0 on the island
    d = np.maximum(d_out, d_in)                                                              # distance from the shore, > 0 on land
    shore = sstep(0.0, 3.2, d + 0.9 * L.noise(6, 4, 1))
    fiss = np.abs(wy + 6 - 0.62 * wx + 2.2 * L.noise(14, 4, 15)) + 9 * sstep(-34, -44, wy)                     # the crack that splits the island
    shore = np.where(d_in > d_out, shore * sstep(0.5, 2.4, fiss), shore)
    LAVA = 3.0
    ground = 9.0 + 4.0 * np.exp(-np.maximum(d_out, 0) / 9.0) + 2.0 * L.ridges(20, 5, 2) + 0.7 * L.noise(6, 4, 3)
    ground = np.where(d_in > d_out, 8.0 + 3.4 * sstep(0, 14, d_in) * (0.5 + L.ridges(9, 4, 4)), ground)
    H = LAVA + (ground - LAVA) * shore
    # two older vents beyond the lake
    for px, py, pr in ((-58, 40, 8.0), (60, 34, 6.0)):
        c = np.hypot(wx - px, wy - py) / pr
        H = np.where(c < 1.7, H + 2.2 * np.exp(-((c - 1) / 0.35) ** 2) - 3.5 * sstep(1.0, 0.72, c), H)
    H, L.flow = erode(H, L.dx, 26000, 4, ero=0.22, dep=0.35, wet=shore * 0.9)
    H = np.where(shore < 0.02, LAVA, H)
    # crust plates of the lake: overturning front sweeps round the horseshoe
    f1, f2, cid = cells(wx + 1.2 * L.noise(5, 3, 5), wy, 1 / 7.5, 6, 0.95)
    lm = 1 - shore
    L.H = H
    L.D = 0.25 * L.noise(3, 4, 6) * shore + lm * (0.35 * (cid - 0.5) - 0.5 * sstep(0.10, 0.02, f2 - f1))
    ins = L.outline(87, 0.14, 1 / 34.0)
    L.foot(ins, 24, top=5, low=-12, rise=0.45)
    # ---- colours: sulphur yellow, white frost, red-brown pyroclasts, black crust
    sulf = lerp('#cfa832', '#8e6a22', 0.5 + 0.8 * L.noise(28, 5, 7))
    sulf = lerp(sulf, '#e9df9f', 0.75 * sstep(0.05, 0.45, L.noise(18, 5, 8)) * sstep(4, 14, d_out))
    sulf = lerp(sulf, '#7b3018', 0.80 * np.exp(-np.maximum(d_out - 1, 0) / 6.5) * (0.65 + 0.6 * L.noise(9, 4, 9)))
    frost = lerp('#f1ead0', '#c9b270', 0.5 + 0.9 * L.noise(7, 4, 10))
    landc = lerp(sulf, frost, 0.85 * sstep(1.5, 6, d_in) * (d_in > d_out))
    landc = tint(landc, 1 + 0.15 * L.photo('pebble', 28) + 0.14 * L.photo('crag', 34) + 0.10 * np.clip(L.cavity(1.0) / 0.5, -1.4, 1))
    edge = lerp(landc, '#3b2116', 0.75 * sstep(0.95, 0.35, shore))
    crust = tint(lerp('#1c1714', '#352a24', cid), 1 + 0.30 * L.photo('basalt', 26))
    col = lerp(edge, crust, lm)
    col = lerp(col, '#4a3626', 0.8 * sstep(26, 6, ins) * (1 - lm))                             # out into Io's own brown ground
    a = np.arctan2(wy + 2, wx)
    front = np.exp(-(np.mod(a - 2.3 + math.pi, 2 * math.pi) - math.pi) ** 2 / 0.10)            # the front where fresh lava shows
    crackg = sstep(0.10, 0.015, f2 - f1) * (0.10 + 1.1 * front) * (0.5 + 0.7 * sstep(-0.2, 0.3, L.noise(12, 3, 11)))
    rimg = np.exp(-((shore - 0.12) / 0.10) ** 2) * sstep(0.015, 0.06, shore) * (0.45 + 0.75 * sstep(-0.25, 0.25, L.noise(9, 4, 12)))
    g = np.clip(np.maximum(crackg * (lm > 0.9), rimg * (lm > 0.4)), 0, 1.2) * sstep(10, 22, ins)
    em = g[..., None] * np.array([1.10, 0.40, 0.07]) + (sstep(0.75, 1.1, g) * 0.6)[..., None] * np.array([0.3, 0.6, 0.35])
    em = em + (np.exp(-np.maximum(d, 0) / 2.6) * shore * 0.16 * sstep(10, 22, ins))[..., None] * np.array([1.0, 0.35, 0.08])
    return L.finish(NAME, col, nvert=2200, emissive=em, ambient=0.48, ao_strength=0.8)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
