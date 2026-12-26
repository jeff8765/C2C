# -*- coding: utf-8 -*-
"""Alabaster: a small open quarry, a white wall cut in neat steps with honey-coloured bands and soft veins; squared blocks
and a wooden sledge in front."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from patch import *       # noqa: E402,F401,F403
import k_mineral as km    # noqa: E402
import k_plant as kp      # noqa: E402

NAME = 'hz_bn_alabaster'
TERRAINS = ['plains', 'desert', 'grassland']
ZOOM = 1.45


def build(n=768):
    O = km.Ore(NAME, 333, n, size=172, r=69, wobble=0.16)
    L, X, Y = O.L, O.X, O.Y
    a = math.radians(-7)
    U, V = X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a)                    # the quarry's own directions
    # natural hill behind, cut open towards the south in benches
    hill = 35 * np.clip(1 - (np.abs(U + 1) / 54) ** 2.6 - (np.abs(V - 18) / 38) ** 2.6, 0, 1) ** 0.62 + 2.4 * L.noise(16, 4, 11) + 2.4 * (L.ridges(12, 4, 12) - 0.5)
    bench = np.where(V < 3, 1.0, np.where(V < 13 - 4 * (U > 9), 8.0 - 7.0 * (U > 24), np.where(V < 22 + 3 * (U < -12), 15.5, np.where(V < 30, 23.0, 99.0))))
    cutz = np.where((U > -30 + 5 * (V > 13)) & (U < 28 - 6 * (V > 13) - 5 * (V > 22)) & (V < 34), bench, 99.0)
    H0 = np.minimum(hill, cutz)
    for u, v, w, d, h in ((-27, 5, 7, 5, 4.5), (6, 16, 8, 5, 5), (-14, 24, 9, 4, 4)):                        # half-cut blocks left standing on the benches
        m = (np.abs(U - u) < w / 2) & (np.abs(V - v) < d / 2)
        H0 = np.where(m, H0 + h, H0)
    H0 = L.blur(H0, 0.75)
    O.R = np.where(hill > 1.2, H0, -50)
    O.id = 0.5 + 0.5 * np.sin(17 * np.floor(U / 9) + 31 * np.floor(H0 / 7.2))
    O.rubble(20, 1.0, 3.0, 24, 46, where=lambda x, y: y < 0)
    H = O.land(crack=0.0, grain=0.12)
    O.crk = O.crk * 0
    cut = sstep(2.2, 0.8, hill - H)                                                          # 0 where the hill's natural skin is gone
    skin = lerp(O.rock('#7d6a4a', '#b09a72', 'crag', 28), tint('#8a8a3e', 1 + 0.2 * L.photo('grass', 30)), sstep(0.62, 0.85, O.N[..., 2] + 0.25 * L.noise(8, 4, 18)))
    stone = tint(O.rock('#ece2cd', '#fffdf6', 'sand', 22, vary=0.10), 1 + 0.06 * L.noise(4, 3, 19))
    z = H + 0.9 * L.noise(13, 3, 14) + 0.10 * U
    stone = lerp(stone, '#e2b670', 0.55 * sstep(0.35, 0.0, np.abs(np.mod(z / 7.2, 1.0) - 0.42)) * sstep(-0.3, 0.3, L.noise(18, 3, 15)))            # honey bands
    vein = sstep(0.06, 0.0, np.abs(L.noise(12, 4, 16) + 0.12 * L.noise(3, 3, 17)))
    stone = lerp(stone, '#a8a4a0', 0.45 * vein)
    rock = lerp(stone, skin, sstep(0.35, 0.65, cut))
    dust = O.ground('#a8956c', '#cdbd98', 'sand')
    dust = lerp(dust, '#efe7d6', 0.75 * kp.spot(O.T, 26, 14, 8, cx=0, cy=-12, sy=0.55))          # white dust on the quarry floor
    col = O.mix(dust, rock, 0.2)
    B = O.build(z=1.6)
    P = Paint(4)
    y, x = km.grid(48, 48)
    al = tint(lerp('#f1e9da', '#fffdf6', 0.5 + 0.8 * sc.fbm(x * 3, y * 3, 1.0, 4, 3)), 1.0)
    al = lerp(al, '#e3bd7c', 0.6 * sstep(0.10, 0.0, np.abs(y - 0.40 - 0.08 * np.sin(5 * x))))
    al = lerp(al, '#b7b1a8', 0.5 * sstep(0.05, 0.0, np.abs(sc.fbm(x * 2, y * 2, 1.0, 4, 9))))
    B.cell('stone', km.solid(al), 48, 40)
    B.cell('wood', P.planks('#9c7448', 32, 64, 3), 48, 24)
    B.box3(-25, -21, 12, 13, 9, 8.0, 'stone', 'stone', base=False, tone=1.06)
    B.box3(-9, -28, -8, 11, 8, 7.0, 'stone', 'stone', base=False, tone=1.06)
    B.box3(-24, -20.5, 25, 9, 7, 6.0, 'stone', 'stone', z=B.z + 8.0, base=False, tone=1.06, stamp=False)
    W = B.frame(20, -24, 14)                                                                  # sledge with one block on it
    for v in (-4.2, 4.2):
        km.beam(B, W(-11, v, B.z + 0.7), W(10, v, B.z + 0.7), 1.3, 'wood', 1.0)
        km.beam(B, W(10, v, B.z + 0.7), W(13.5, v, B.z + 3.6), 1.2, 'wood', 1.0)
    for u in (-8, -1, 6):
        km.beam(B, W(u, -5, B.z + 1.9), W(u, 5, B.z + 1.9), 1.2, 'wood', 1.0)
    B.box3(W(-1, 0, 0)[0], W(-1, 0, 0)[1], 16, 12, 7.5, 6.5, 'stone', 'stone', z=B.z + 2.5, base=False, tone=1.06, stamp=False)
    B.stamp(20, -24, 14, 14, 9, 8.5)
    return O.finish(col, B, nvert=900, ao_radius=9.0, uvwarp=0.5, ambient=0.72, ao_strength=0.45, shadow_strength=0.62)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
