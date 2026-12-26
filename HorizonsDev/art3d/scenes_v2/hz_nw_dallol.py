# -*- coding: utf-8 -*-
"""Dallol: a low salt dome of acid-green pools behind white salt rims, sulphur yellow, iron rust, small steaming chimneys."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import extras as ex       # noqa: E402

NAME = 'hz_nw_dallol'
TERRAINS = ['salt_flats', 'desert']
VENTS = [(-20, 14, 7.5), (13, 26, 9), (30, 2, 6.5), (-6, -14, 6), (-38, -8, 5.5), (18, -26, 5)]


def build(n=768):
    L = Land(n, 180, 99)
    X, Y = L.X, L.Y
    wx, wy = warp(X, Y, 6.0, 1 / 26.0, 5, 4)
    lx, ly = warp(X, Y, 13.0, 1 / 60.0, 6, 3)
    dome = 15 * np.clip(1 - np.hypot(lx * 0.88, (ly - 6) * 1.12) / 78, 0, 1) ** 0.9 + 2 + 1.6 * L.noise(30, 4, 21)
    # terraces: rounded steps with a raised salt lip, their outline scalloped like travertine
    qx, qy = warp(X, Y, 5.0, 1 / 11.0, 8, 4)
    g1, g2, gid = cells(qx, qy, 1 / 15.0, 7, 1.0)
    e1, e2, eid = cells(qx, qy, 1 / 6.0, 17, 1.0)
    big = sstep(-0.1, 0.1, L.noise(24, 3, 22))                                               # a few broad pools among many small ones
    f1, f2, cid = np.where(big > 0.5, g1, e1), np.where(big > 0.5, g2, e2 + 0.10), np.where(big > 0.5, gid, eid)
    level = dome + 1.2 * L.noise(16, 4, 2) + 1.3 * (cid - 0.5)
    st = 1.9
    k = np.floor(level / st)
    f = level / st - k
    H = st * (k + sstep(0.72, 1.0, f))
    lip = np.exp(-((f - 0.70) / 0.09) ** 2) * sstep(3.5, 6, dome)
    rim = sstep(0.13, 0.02, f2 - f1) * sstep(4, 7, dome)                                    # rims between neighbouring pools
    pool = sstep(0.12, 0.24, f2 - f1) * sstep(0.60, 0.46, f) * sstep(0.50, 0.62, 0.62 + 0.5 * (cid - 0.32)) * sstep(5, 7.5, dome)
    H = H + 0.6 * lip + 0.45 * rim - 0.6 * pool + (1 - pool) * (0.5 * L.noise(4.5, 5, 3) + 0.22 * L.noise(1.6, 3, 4))
    for x, y, h in VENTS:                                                                    # salt chimneys on little aprons
        d = np.maximum(np.hypot(X - x, Y - y) + 0.7 * L.noise(3, 3, 5), 0)                    # never a power of a negative number
        H = smax(H, L.blur(H, 6) + h * np.exp(-(d / 3.4) ** 1.6) + 0.35 * h * np.exp(-(d / 9.0) ** 2) - 1.6 * np.exp(-(d / 0.9) ** 2), 0.8)
    L.H = H
    ins = L.outline(86, 0.16, 1 / 32.0)
    L.foot(ins, 24, top=3.5, low=-12, rise=0.5)
    # ---- colours: hot acid middle -> sulphur -> rust -> brown salt -> white flat
    age = np.clip(np.hypot(wx * 0.95, (wy - 6) * 1.1) / 74 + 0.24 * L.noise(24, 4, 6), 0, 1.2)
    crust = ramp(age, [(0.00, '#f1ea7e'), (0.22, '#ecd63c'), (0.42, '#e6b52c'), (0.56, '#cf7d24'), (0.70, '#a4512a'), (0.84, '#b98567'), (1.0, '#dccdb8')])
    crust = lerp(crust, '#fbf6d8', 0.55 * sstep(0.1, 0.5, L.noise(6, 4, 7)) * sstep(0.7, 0.3, age))
    crust = tint(crust, 1 + 0.12 * L.photo('salt', 30) + 0.20 * L.photo('pebble', 24) + 0.10 * np.clip(L.cavity(0.9) / 0.4, -1.3, 1))
    acid = ramp(cid, [(0.0, '#7fc93a'), (0.35, '#b6dc2c'), (0.6, '#4fbf86'), (0.8, '#d6e23a'), (1.0, '#8fd447')])
    acid = lerp(acid, '#3f9d63', 0.55 * sstep(0.30, 0.62, f2 - f1))                         # deeper towards the middle
    acid = lerp(acid, '#c2701f', 0.75 * sstep(0.52, 0.80, age))                             # old pools turn to iron broth
    col = lerp(crust, tint(acid, 1 + 0.05 * L.photo('ice', 24)), pool)
    col = lerp(col, '#fdf9ea', 0.62 * np.maximum(lip * 0.9, 0.8 * rim * pool.max(initial=1)) * sstep(0.95, 0.5, age) * (0.45 + 0.9 * sstep(-0.3, 0.3, L.noise(9, 4, 23))))
    for x, y, h in VENTS:
        d = np.hypot(X - x, Y - y) + 1.4 * L.noise(3, 3, 5)
        col = lerp(col, '#fffbe6', 0.75 * sstep(6.0, 2.0, d))
        col = lerp(col, '#d9a51e', 0.6 * sstep(3.2, 1.0, np.abs(d - 7.0)))
    parts, tex = L.finish(NAME, col, nvert=2500, ambient=0.52, ao_strength=0.7, uvwarp=0.2)
    for i, (x, y, h) in enumerate(VENTS[:4]):
        z = float(L.H[np.hypot(X - x, Y - y) < 2.0].max())
        parts.append(ex.plume('steam%d' % i, 'hz_v2_steam.dds', (x, y, z - 0.5), rise=15 + 1.6 * h, drift=(12, 5), width=(5, 21), alpha=0.75))
    tex['hz_v2_steam.dds'] = (ex.plume_image('steam', 256, 5, 1.7), 'dxt5')
    return parts, tex


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
