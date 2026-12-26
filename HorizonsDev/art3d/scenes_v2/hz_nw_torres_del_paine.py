# -*- coding: utf-8 -*-
"""Torres del Paine: three sheer towers of pale pinkish granite side by side, the dark-capped Cuernos to their left, a
glacier and moraine at their foot and a milky turquoise lake in front."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import trees_v2           # noqa: E402
import importlib          # noqa: E402
import k_rock             # noqa: E402
kr = importlib.reload(k_rock)       # an older pool keeps helper modules in memory

NAME = 'hz_nw_torres_del_paine'
TERRAINS = ['tundra', 'taiga', 'plains']
LAKE = (4.0, -40.0, 31.0, 12.0, 3.2)
# centre, reference height, faces (normal angle, distance, slope), summit planes (angle, height, slope)
SUR = ((-27, 40), 72, [(-98, 9.0, 7.5), (-38, 11.0, 8.0), (18, 10.5, 9.0), (92, 9.0, 6.0), (168, 11.0, 8.5), (222, 10.0, 7.0)],
       [(8, 111, 0.75), (185, 121, 2.6), (-85, 117, 1.6), (95, 118, 1.4)])
CENTRAL = ((0, 46), 72, [(-80, 8.0, 7.0), (-15, 9.0, 8.5), (55, 8.5, 7.0), (130, 9.0, 6.0), (190, 8.5, 9.0), (245, 8.5, 7.5)],
           [(-10, 110, 1.7), (178, 110, 2.7), (-95, 112, 1.9), (90, 112, 1.6)])
NORTE = ((25, 39), 66, [(-105, 9.0, 7.5), (-45, 10.0, 8.0), (5, 10.0, 8.5), (88, 8.0, 6.0), (175, 9.5, 9.0), (230, 10.0, 7.0)],
         [(172, 93, 0.45), (0, 100, 1.9), (-90, 97, 1.3), (90, 97, 1.2)])
HORN_A = ((-61, 14), 40, [(-85, 9.5, 2.6), (-20, 9.0, 3.6), (60, 8.0, 3.0), (135, 9.0, 2.6), (200, 9.5, 3.4)], [(-10, 66, 1.5), (180, 70, 3.4)])
HORN_B = ((-45, 4), 34, [(-90, 8.0, 2.6), (-15, 8.0, 3.4), (70, 7.5, 3.0), (170, 7.5, 3.6), (235, 8.0, 3.0)], [(15, 55, 1.6), (195, 58, 3.0)])


def build(n=768):
    L = Land(n, 180, 241)
    X, Y = L.X, L.Y
    wx, wy = warp(X, Y, 5.0, 1 / 30.0, 3, 4)
    # ---- the mountain: one slope that climbs from the lake to the foot of the towers, spurs to the left and right
    s1 = np.interp(wy + 3 * L.noise(26, 3, 1), [-60, -28, -14, 6, 20, 30, 42, 60, 80], [3, 4, 9, 20, 30, 40, 50, 44, 20])
    side = np.exp(-(np.abs(wx + 1) / 56.0) ** 3.2)
    H = 3.0 + (s1 - 3.0) * side
    left = crest(wx, wy, smooth_line([(-60, 30), (-61, 14), (-46, 3), (-42, -16)], 30), np.linspace(40, 9, 30), 0.80, 0.90, 0.0032)
    right = crest(wx, wy, smooth_line([(38, 50), (54, 32), (60, 10), (50, -14)], 30), np.interp(np.linspace(0, 1, 30), [0, 0.35, 0.7, 1], [50, 47, 30, 9]), 0.95, 0.80, 0.0032)
    H = smax(H, smax(left, right, 4.0), 6.0)
    H = H + sstep(6, 20, H) * (6.5 * (L.ridges(24, 6, 3) - 0.45) + 1.3 * L.noise(6, 4, 4))
    H, L.flow = erode(H, L.dx, 70000, 4, ero=0.30, dep=0.3, wet=sstep(8, 20, H) * 0.9 + 0.1)
    # ---- the glacier under the towers
    gx, gy = X + 2.0 * L.noise(16, 3, 5), Y + 2.5 * L.noise(14, 3, 6)
    ice = np.maximum(sstep(1.0, 0.72, np.hypot((gx + 1) / 33.0, (gy - 21) / 9.5)), sstep(1.0, 0.72, np.hypot((gx - 9) / 10.0, (gy - 8) / 13.0)))
    crev = np.maximum(0.45 * L.arcs(2, 70, 3.0, 9, 0.24, cover=0.05), 0.8 * L.arcs(2, 70, 5.4, 16, 0.13, 7, cover=0.15)) * ice
    H = H * (1 - ice) + ice * (L.blur(H, 4.5) + 1.0 + 0.6 * L.noise(9, 4, 7))
    L.H = H
    ins = L.outline(87, 0.15, 1 / 36.0)
    L.foot(ins, 24, top=4.6, low=-13, rise=1.3)
    H = L.H
    # ---- towers and horns: flat faces, sharp edges, flutes from a fine warp
    fx = X + 0.9 * L.noise(5.0, 4, 31) + 1.5 * L.noise(15, 3, 32)
    fy = Y + 0.9 * L.noise(5.0, 4, 33) + 1.5 * L.noise(15, 3, 34)
    T = np.maximum(np.maximum(kr.tower(fx, fy, *SUR), kr.tower(fx, fy, *CENTRAL)), kr.tower(fx, fy, *NORTE))
    T = T - 5.0 * sstep(0.62, 0.9, L.ridges(17, 4, 35)) * sstep(60, 80, T)                                 # chimneys that split the faces
    horns = np.maximum(kr.tower(fx, fy, *HORN_A), kr.tower(fx, fy, *HORN_B)) + 1.5 * L.noise(4.5, 4, 36)
    high = T > H + 1.0
    horn = (horns > H + 0.5) & ~high
    L.alpha = np.maximum(L.alpha, sstep(4.0, 1.5, ndi.distance_transform_edt(~(high | horn)) * L.dx))             # no sheer rock in the fading rim
    H = smax(smax(H, T, 5.0), horns, 4.0)
    # ---- lake in a shallow bowl, open to the front
    lx, ly, la, lb, lz = LAKE
    q = np.full(X.shape, 9.0)                                                         # three bays that run into each other
    for dx_, dy_, ka, kb in ((-3, 0.5, 0.80, 0.86), (19, -5.0, 0.46, 0.78), (-22, 5.0, 0.36, 0.60)):
        q = smin(q, np.hypot((X - lx - dx_) / (la * ka), (Y - ly - dy_) / (lb * kb)), 0.25)
    q = q + 0.22 * L.noise(17, 3, 8) + 0.09 * L.noise(6, 4, 10)
    near = q < 1.7
    H = np.where(near, lz + 0.35 + (np.maximum(H, lz + 0.35) - lz - 0.35) * sstep(0.98, 1.7, q), H)
    bank = np.exp(-((q - 1.14) / 0.12) ** 2)
    bank = bank * np.clip(0.10 + 1.7 * L.noise(13, 4, 9) + 0.45 * sstep(0.2, 1.0, (Y - ly) / lb), 0, 1)               # a few banks of moraine, most of them on the glacier's side
    H = H + bank * (1.6 + 1.2 * L.noise(5, 4, 29))
    water = sstep(1.03, 0.98, q)
    L.H = H * (1 - water) + lz * water
    L.D = -0.35 * crev
    N = normals(L.H, L.dx, 0.8)
    # ---- ground: gravel, turf, lenga beech, the lake
    scree = tint(lerp('#bdb0a0', '#a89d90', 0.5 + L.noise(12, 4, 14)), 1 + 0.20 * L.photo('pebble', 28) + 0.10 * L.photo('crackle', 40))
    turf = tint(lerp('#8f8450', '#a8804e', 0.5 + L.noise(14, 4, 15)), 1 + 0.20 * L.photo('moss', 34) + 0.12 * L.photo('scrub', 30))
    ground = lerp(scree, turf, sstep(18, 9, L.H + 5 * L.noise(12, 4, 16)) * sstep(1.02, 1.12, q + 0.16 * L.noise(9, 4, 17) - 0.05))
    ground = lerp(ground, tint('#cbbfaf', 1 + 0.24 * L.photo('pebble', 22)), 0.70 * np.clip(bank * 1.3, 0, 1))
    lake = lerp('#5fa9aa', '#a9d6ca', 0.45 * sstep(-0.4, 0.5, L.noise(17, 3, 19)) + 0.55 * sstep(0.62, 1.0, q))
    ground = lerp(ground, tint(lake, 1 + 0.04 * L.photo('ice', 30)), water)
    wood = sstep(22, 13, L.H + 5 * L.noise(14, 4, 20)) * sstep(1.20, 1.36, q) * sstep(-0.10, 0.25, L.noise(15, 4, 21) + 0.012 * (np.abs(X) - 34)) * sstep(3, 16, ins) * (1 - ice) * sstep(0.55, 0.75, N[..., 2])
    tc, cov = L.trees(0.92 * wood, 2.5, 1.6, 1.8, dark='#3b4b22', light='#8b9545')
    tc = lerp(tc, '#b5602f', 0.60 * sstep(0.1, 0.4, L.noise(7, 4, 22)))                          # lenga beech turning red
    ground = lerp(ground, tc, 0.95 * cov)
    F = trees_v2.Foliage(NAME, ['autumn', 'conifer', 'leafy'], seed=51, bark='#7a6a58', palettes={0: ('#5a3318', '#c9793a', '#4a3a2a'), 1: ('#23341c', '#7a8c48', '#4a3a2a'), 2: ('#3a4a20', '#99a24a', '#4a3a28')})
    rng = np.random.default_rng(19)
    spots, tries = [], 0
    while len(spots) < 34 and tries < 40000:
        tries += 1
        px, py = rng.uniform(-78, 78), rng.uniform(-76, 30)
        i, j = int((90 - py) / L.dx), int((px + 90) / L.dx)
        if rng.random() > wood[i, j] or ins[i, j] < 12 or any(math.hypot(px - p[0], py - p[1]) < 5 for p in spots):
            continue
        spots.append((px, py))
        F.leafy(px, py, kr.at(L, px, py), rng.uniform(5.0, 7.5), rng.uniform(2.0, 2.9), layers=3, which=int(rng.choice([0, 2, 2])), start=0.35, tone=1.15)
    ground = F.shade(L, ground, 0.4)
    # ---- rock, snow and ice as the camera sees them
    light = dict(ambient=0.52, ao_strength=0.70, ao_radius=20, sky=(0.88, 0.97, 1.12))
    rockm = np.maximum(sstep(12, 20, L.H + 3 * L.noise(9, 4, 23)), np.maximum(ice, high | horn))
    f = kr.Front(L, L.alpha > 0.994, light, wall=0.55, cap=1.40)
    slm = np.maximum(sstep(-34, -46, X + 4 * L.noise(12, 3, 12)), sstep(34, 46, X + 4 * L.noise(12, 3, 13))) * (1 - high)

    def paint(P, nz, hi, ho, sl, icem, cr, gr, rm, noise, ph1, ph2):
        z = P[..., 2]
        g = lerp('#fdf0e4', '#ecccb8', 0.5 + 0.9 * noise(16, 1))
        g = lerp(g, '#d9d2cb', 0.65 * sstep(0.0, 0.5, noise(11, 2)))
        g = lerp(g, '#e3ac8a', 0.38 * sstep(0.15, 0.55, noise(9, 3)))
        g = lerp(g, '#8c7f77', 0.60 * sstep(0.08, 0.50, noise(4.5, 4, 0, 0.12)))                      # water streaks
        g = lerp(g, '#6e625c', 0.60 * sstep(0.72, 0.95, noise(7, 5, 1, 0.10)))                         # joints
        d = lerp('#7d7370', '#5a5251', 0.5 + 0.9 * noise(6, 6, 0, 2.5))
        apron = lerp(g, '#b9aca0', 0.5)
        c = lerp(apron, g, hi)
        c = lerp(c, d, sl * (1 - ho))
        line = 0.5 + 0.05 * noise(9, 7)
        cap = sstep(-1.2, 1.2, z - (37 + 40 * (line - 0.5)))                                             # slate sits on the granite of the horns
        c = lerp(c, lerp(lerp(g, '#efdccb', 0.4), d * 0.82, cap), ho)
        c = tint(c, 1 + 0.17 * ph1 + 0.13 * ph2)
        sn = sstep(0.46, 0.66, nz + 0.10 * noise(4, 8)) * sstep(27, 40, z + 9 * noise(20, 9)) * (1 - 0.75 * ho) * (1 - 0.5 * sl)
        c = lerp(c, '#f3f7fb', 0.96 * sn)
        i_ = lerp('#f1f6fa', '#a3cbe0', np.clip(0.38 * sstep(-0.2, 0.6, noise(9, 10)) + 0.70 * cr, 0, 1))
        c = lerp(c, i_, icem)
        return lerp(gr, c, rm)
    plan = lambda p, s_, mode=0, fl=1.0: fbm(X, Y, 1.0 / p, 4, 900 + s_) if mode == 0 else ridge(X, Y, 1.0 / p, 4, 900 + s_)
    hi, ho = L.blur(high.astype(float), 0.8), L.blur(horn.astype(float), 0.8)
    low = paint(np.stack([X, Y, L.H], -1), N[..., 2], hi, ho, slm, ice, crev, ground, rockm, plan, L.photo('crag', 34), L.photo('cliff', 26))
    pic = paint(f.P, f.N[..., 2], f.see(hi), f.see(ho), f.see(slm), f.see(ice), f.see(crev), f.see(ground), f.see(rockm),
                lambda p, s_, mode=0, fl=1.0: f.noise3(p, 4, 900 + s_, mode, fl), f.photo('crag', 28), f.photo('cliff', 22))
    f.paint(pic, sharpen=0.45)
    parts, tex = L.finish(NAME, low, nvert=2700, vweight=1 + 1.5 * hi + 0.8 * ho, fit_sigma=0.4)
    f.finish(parts, tex, NAME)
    F.finish(parts, tex)
    return parts, tex


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
