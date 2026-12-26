# -*- coding: utf-8 -*-
"""Mount Erebus: ice-clad cone, dark summit crags, a crater with its lava lake, steam (sculpted, see sculpt.py)."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import extras as ex       # noqa: E402

NAME = 'hz_nw_erebus'
TERRAINS = ['ice', 'permafrost']


def build(n=768):
    L = Land(n, 180, 21)
    X, Y = L.X, L.Y
    cx, cy = -2.0, 8.0
    wx, wy = warp(X - cx, Y - cy, 6.0, 1 / 30.0, 5, 4)
    r, a = np.hypot(wx, wy), np.arctan2(wy, wx)
    t = np.clip(1 - r / 77, 0, 1)
    H = 100 * (0.56 * t ** 1.2 + 0.44 * t ** 2.7)
    rib = ridge(np.cos(a) * 2.6 + r / 90, np.sin(a) * 2.6 - r / 110, 1.0, 5, 13)
    H = H + sstep(8, 26, H) * (9 * (rib - 0.42) * sstep(0, 30, r) + 5 * (L.ridges(26, 6, 2) - 0.45) + 1.2 * L.noise(5, 4, 3))
    old = smooth_line([(-34, 38), (-41, 14), (-35, -10), (-20, -26)], 40)                             # the old crater wall
    H = np.maximum(H, crest(X, Y, old, 29 + 7 * np.sin(np.linspace(0, 3.1, 40)), 0.62, 0.80, 0.008))
    H, L.flow = erode(H, L.dx, 70000, 4, ero=0.3, dep=0.35, wet=sstep(8, 30, H))
    # ---- crater
    rc = np.hypot(X - cx, Y - cy) * (1 + 0.10 * np.sin(3 * a + 1) + 0.12 * L.noise(9, 3, 7))
    rim = 70 + 3.5 * L.noise(9, 4, 8) + 3 * np.cos(a - 1.2)
    bowl = rim - 17 * sstep(14.5, 6.0, rc) - 3 * sstep(4.6, 3.8, rc)
    H = np.where(rc < 14.5, bowl, np.minimum(H, rim + 1.5 - 0.25 * (rc - 14.5)))
    # ---- ice smooths the flanks, rock stands out where it is steep and near the top
    N = normals(H, L.dx, 1.8)
    rockm = sstep(0.62, 0.40, N[..., 2] + 0.20 * L.noise(9, 4, 9) - 0.24 * sstep(36, 66, H)) * sstep(12, 26, H)
    rockm = np.maximum(rockm, sstep(20, 14, rc))
    crev = np.maximum(L.arcs(cx, cy, 2.6, 9, 0.20, 0, cover=0.10), 0.8 * L.arcs(cx, cy, 5.5, 20, 0.12, 5, cover=0.2)) * (1 - rockm) * sstep(8, 16, H)
    L.H = H * rockm + (L.blur(H, 2.2) + 0.5 * L.noise(7, 4, 10)) * (1 - rockm)
    L.D = -0.28 * L.blur(crev, 0.5)
    ins = L.outline(84, 0.15, 1 / 38.0)
    L.foot(ins, 26, top=6, low=-13, rise=0.55)
    # ---- colours
    ice = tint(np.array([0.84, 0.91, 0.985]), 1 + 0.07 * L.photo('ice', 48))
    blue = sstep(0.05, 0.55, L.noise(15, 5, 11)) * sstep(50, 24, H)
    ice = lerp(ice, '#93bbdb', 0.55 * blue + 0.45 * L.blur(crev, 0.5))
    ice = lerp(ice, '#abbfd2', 0.8 * sstep(28, 4, ins))
    rock = tint('#4a4340', 1 + 0.30 * L.photo('crag', 34) + 0.2 * L.photo('cliff', 26, 4))
    rock = lerp(rock, '#6d5648', 0.5 * sstep(0.0, 0.5, L.noise(12, 4, 12)))
    dust = L.snow(-20, 5, (0.58, 0.80), 0, hollow=1.0)
    rock = lerp(rock, ice, 0.85 * dust * sstep(13, 19, rc))
    col = lerp(ice, rock, rockm)
    glow = sstep(4.4, 3.2, rc)
    crust = sstep(0.06, 0.02, np.abs(fbm(X, Y, 1 / 2.6, 3, 91)))
    em = (glow * (0.45 + 0.75 * crust))[..., None] * np.array([1.05, 0.42, 0.08])
    em = em + (sstep(11, 3.5, rc) * (1 - glow) * 0.34)[..., None] * np.array([1.0, 0.34, 0.08])
    parts, tex = L.finish(NAME, col, nvert=2300, vweight=1 + 0.8 * sstep(45, 75, L.H), uvwarp=0.45, emissive=em, ambient=0.50, ao_strength=0.8)
    z0 = float(L.H[rc < 3].mean())
    parts.append(ex.plume('steam', 'hz_v2_steam.dds', (cx, cy, z0 + 1), rise=58, drift=(40, 16), width=(12, 58)))
    tex['hz_v2_steam.dds'] = (ex.plume_image('steam', 256, 5, 1.7), 'dxt5')
    return parts, tex


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
