# -*- coding: utf-8 -*-
"""Bear Lodge (Mato Tipila, Devils Tower): one huge monolith of grey-green columns that taper upwards and flare out into a
massive foot, a flat top with grass and sage, an apron of broken columns, ponderosa woods and a scarp of red beds above the
prairie.

The tower is part of the height map; it is painted column by column in a texture seen along the line of sight
(k_rock.Front), which covers the tower and its talus only, so a column gets about ten texels."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import trees_v2           # noqa: E402
import importlib          # noqa: E402
import k_rock             # noqa: E402
kr = importlib.reload(k_rock)       # an older pool keeps helper modules in memory

NAME = 'hz_nw_bear_lodge'
TERRAINS = ['plains', 'grassland']
CX, CY, Z0 = -1.0, 20.0, 20.0                    # axis of the tower, foot of its wall
NC, FLAT = 54, 0.84                              # columns round it; its plan is an oval, wider from east to west
R_ = np.array([0, 8, 12.0, 13.9, 15.0, 16.0, 17.3, 19.0, 21.2, 23.6, 26.0, 28.9, 32.3, 37.0, 45.0])
Z_ = np.array([84.5, 84.0, 83.0, 81.0, 76, 68, 57, 44, 31, 20, 11.5, 5.5, 1.5, -5.0, -60.0])


def ring(a, k, seed, octaves=3):
    """noise round the axis, k waves or so"""
    return fbm(np.cos(a) * k * 0.32 + 5, np.sin(a) * k * 0.32 + 5, 1.0, octaves, seed)


def columns(X, Y):
    """for any points: angle, oval radius, place -1..1 across their column, six dice of the column, bundle of columns"""
    x, y = X - CX, Y - CY
    a = np.arctan2(y / FLAT, x)
    e = np.hypot(x, y / FLAT) / (1 + 0.045 * np.cos(2 * a + 0.7) + 0.045 * np.cos(3 * a - 1.2) + 0.05 * ring(a, 5, 5))
    th = a + 0.030 * ring(a, 10, 6, 2) + 0.022 * fbm(x, y, 1 / 16.0, 2, 7)
    u, k, w = kr.joints(th, NC, 4, 1.2)
    return a, e, u, [kr.dice(NC, 20 + i)[k] for i in range(6)], ring(th, 14, 3, 2)


def monolith(e, u, d, big):
    """height above the foot of the wall"""
    col = sstep(28.0, 24.5, e) * sstep(12.0, 14.0, e)
    push = 0.050 * big + 0.060 * (d[3] - 0.5) + 0.055 * (0.5 - np.abs(u) ** 2.4)
    r = e / (1 + push * col)
    z = np.interp(r, R_, Z_)
    top = np.where(d[0] < 0.36, 75 - 42 * d[1] ** 1.7, 99)                                  # columns that lost their upper end
    z = np.where(z > top, np.maximum(np.minimum(z, top), np.interp(r * 1.085, R_, Z_)), z)
    return z


def build(n=768):
    L = Land(n, 180, 201)
    X, Y = L.X, L.Y
    a, e, u, d, big = columns(X, Y)
    wx, wy = warp(X - CX, Y - CY, 5.0, 1 / 26.0, 3, 4)
    r = np.hypot(wx, wy / 0.94)
    # ---- ground: prairie, a low tableland under the woods that breaks off in red cliffs, the apron of the tower
    H = 3.2 + 1.5 * L.noise(38, 4, 1) + 0.5 * L.noise(9, 4, 2)
    line = L.blur(np.interp(X, [-74, -56, -40, -22, -6, 10, 30, 48, 70], [-4, -24, -40, -36, -47, -52, -34, -20, 2]), 4.0)
    sd = 0.8 * (Y - line) + 7 * L.noise(26, 3, 21) + 2.6 * L.noise(8, 4, 22)                                  # units north of the cliffs' edge
    south = np.interp(X, [-68, -56, -44, -20, -4, 8, 18, 36, 46, 58, 70], [0, 0.6, 1, 1, 0.85, 0.35, 0.02, 0.05, 0.75, 0.75, 0])      # a long cliff and a short one further back, woods between them
    H = H + 7.5 * south * np.interp(sd, [-9, -3, -0.4, 0.9, 30], [0, 0.26, 0.55, 1.0, 0.75])
    rib = ridge(np.cos(a) * 1.9 + 3, np.sin(a) * 1.9, 1.0, 3, 31) - 0.45
    apron = np.clip(1 - (r - 27) / 40.0, 0, 1) ** 1.7
    H = H + 15.0 * apron * (1 + 0.34 * rib * sstep(28, 42, r))
    H, L.flow = erode(H, L.dx, 50000, 4, ero=0.22, dep=0.35, wet=sstep(40, 54, r) * 0.9 + 0.1)
    L.H = H
    ins = L.outline(86, 0.15, 1 / 36.0)
    L.foot(ins, 24, top=4.5, low=-12, rise=0.6)
    low = L.H
    # ---- the tower
    z = monolith(e, u, d, big)
    edge = 11.6 + 5.0 * L.noise(9, 3, 24)                                                  # beyond it the summit is bare: column ends of unequal height
    z = np.where(e > edge, np.minimum(z, 82.6 - 7.5 * d[2] ** 2.2), z)
    z = z + sstep(80, 82, z) * (1.1 * L.noise(8, 4, 25) - 0.3)
    foot = sstep(16, 7, z) * sstep(-3, 2, z)
    z = z + foot * (3.4 * (L.ridges(9, 4, 26) - 0.5) + 1.2 * L.noise(3.5, 3, 27))          # the massive foot: no columns, blocky
    L.H = H = smax(low, Z0 + z, 2.0)
    tower_ = Z0 + z > low + 0.5
    L.alpha = np.maximum(L.alpha, sstep(4.0, 1.5, ndi.distance_transform_edt(~tower_) * L.dx))
    # ---- talus: broken columns, the bigger the nearer to the wall, in tongues
    tal = sstep(46, 36, r + 9 * L.noise(13, 4, 14) - 5 * rib) * (~tower_)
    wa, wb = X + 0.5 * L.noise(2.5, 3, 47), Y + 0.5 * L.noise(2.5, 3, 48)
    f1, f2, cid = cells(wa, wb, 1 / 3.1, 45)
    g1, g2, gid = cells(wa, wb, 1 / 1.6, 46)
    c1, g_ = (cid * 7.7) % 1.0, (gid * 5.3) % 1.0
    heap = sstep(-0.34, 0.06, L.noise(11, 4, 49) + 0.10 * L.noise(4, 3, 50))
    block = sstep(0.03, 0.16, f2 - f1) * (cid > 0.50) * heap
    small = sstep(0.03, 0.18, g2 - g1) * (gid > 0.25) * (1 - block) * heap
    strew = block * (cid > 0.88) * sstep(56, 42, r)
    N = normals(H, L.dx, 0.8)
    grass = lerp('#8a9043', '#b3a050', 0.5 + 0.9 * L.noise(24, 4, 6))
    grass = lerp(grass, '#8d8238', 0.7 * sstep(26, 8, ins))                             # towards the colour of the terrain
    grass = tint(grass, 1 + 0.18 * L.photo('grass', 34) + 0.12 * L.photo('plain', 30))
    needles = tint(lerp('#8d7a4c', '#7f7f42', 0.5 + L.noise(12, 4, 11)), 1 + 0.18 * L.photo('moss', 28))
    wood = sstep(39, 46, r + 5 * L.noise(10, 4, 12)) * sstep(68, 57, r + 12 * L.noise(26, 3, 13)) * sstep(-0.16, 0.06, L.noise(15, 4, 28)) * np.where(south > 0.25, np.maximum(sstep(0.5, 4.0, sd), 0.8 * sstep(-10, -14, sd)), 1) * sstep(3, 14, ins)
    col = lerp(grass, needles, 0.8 * L.blur(wood, 2.0))
    # ---- red beds: a hard bed on top, a band of white gypsum, red shale below
    zb = H + 0.8 * L.noise(14, 3, 29)
    red = ramp(np.clip((zb - 2.0) / 11.0, 0, 1), [(0, '#b98058'), (0.25, '#a8623f'), (0.42, '#c08058'), (0.55, '#99553a'), (0.66, '#cb9468'), (0.78, '#a9633f'), (0.90, '#c4875c'), (1, '#a8704a')])
    red = lerp(red, '#e4d3ba', 0.75 * sstep(0.6, 0.2, np.abs(zb - 8.6 - 0.02 * X)) * sstep(-0.1, 0.25, L.noise(16, 3, 32)))          # a broken band of gypsum
    red = tint(red, 1 + 0.18 * L.photo('earth', 30) + 0.16 * L.photo('crag', 30))
    cliff = np.clip(sstep(0.90, 0.74, N[..., 2]) * sstep(4.5, 1.5, sd) * sstep(-11, -5, sd) + 0.60 * sstep(-11, -4, sd + 7 * L.noise(7, 4, 30)) * sstep(1.0, -1.0, sd), 0, 1) * sstep(0.20, 0.6, south + 0.5 * L.noise(12, 3, 33))
    col = lerp(col, red, cliff)
    # ---- stones
    stone = tint(lerp('#aaa790', '#8b8973', 0.5 + 0.8 * L.noise(9, 4, 15)), 1 + 0.24 * L.photo('pebble', 24) + 0.16 * L.photo('crag', 26))
    stone = lerp(stone, tint('#bdb9a0', 0.76 + 0.40 * c1), 0.75 * block)
    stone = lerp(stone, tint('#aeab93', 0.72 + 0.48 * g_), 0.65 * small)
    col = lerp(col, stone, tal * (0.25 + 0.75 * heap))
    col = lerp(col, tint('#b3af97', 0.85 + 0.3 * g_), 0.9 * strew * (1 - tal))
    L.D = tal * (1.9 * block * c1 + 0.7 * small * g_) + 0.9 * strew * (1 - tal)
    tc, cov = L.trees(0.90 * wood, 2.8, 1.6, 1.4, dark='#3a4f28', light='#8b9b50')            # ponderosa woods from above
    col = lerp(col, tc, 0.95 * cov)
    # ---- ponderosa pines
    F = trees_v2.Foliage(NAME, ['conifer', 'conifer', 'sequoia', 'leafy'], seed=11, bark='#a8744e', palettes={0: ('#24381c', '#86a054', '#5a4632'), 1: ('#2a3d1c', '#93a656', '#5a4632')})
    rng = np.random.default_rng(17)
    spots, tries = [], 0
    dens = np.maximum(wood, 0.10 * sstep(36, 44, r) * sstep(74, 60, r)) * sstep(6, 20, ins) * (1 - cliff)
    while len(spots) < 84 and tries < 40000:
        tries += 1
        px, py = rng.uniform(-78, 78), rng.uniform(-76, 78)
        i, j = int((90 - py) / L.dx), int((px + 90) / L.dx)
        if rng.random() > dens[i, j] or any((px - s[0]) ** 2 + (py - s[1]) ** 2 < 18 for s in spots):
            continue
        spots.append((px, py))
        h = rng.uniform(7.2, 11.5)
        F.conifer(px, py, kr.at(L, px, py) - 0.4, h, 0.25 * h, layers=4, which=int(rng.integers(0, 2)), start=0.24, tone=rng.uniform(1.0, 1.3))
    col = F.shade(L, col, 0.4)

    # ---- the rock, for points anywhere on it
    def rock(P, nz, noise, ph1, ph2):
        a, e, u, d, big = columns(P[..., 0], P[..., 1])
        z = P[..., 2] - Z0
        c = lerp('#d4d1b9', '#b0b09b', 0.5 + 0.8 * noise(15, 1))                                    # grey with a green tinge
        c = lerp(c, '#d2c98f', 0.45 * sstep(0.0, 0.5, noise(11, 2, 0.35)))                           # lichen
        c = lerp(c, '#cfa988', 0.48 * sstep(0.02, 0.5, noise(10, 3, 0.2)) * sstep(62, 14, z))        # warm stains lower down
        stand = sstep(6, 13, z + 9 * noise(7, 5)) * sstep(82.5, 78.5, z)                             # where there are columns
        wide = sstep(0.18, 0.62, np.abs(np.sin(a)))                                                  # at the sides they are too thin to be drawn
        c = tint(c, 1 + stand * (0.42 * (d[3] - 0.5) + 0.16 * big))
        c = lerp(c, '#7f8072', 0.50 * sstep(0.08, 0.5, noise(4.5, 4, 0.07)) * stand)                 # water streaks
        crack = np.abs(np.mod(z * 0.085 + 7 * d[4] + 0.05 * u, 1.0) - 0.5)                           # cross joints, every column its own
        crack = sstep(0.030, 0.010, crack) * sstep(0.35, 0.7, d[5] + 0.5 * noise(9, 6) + 0.35 * sstep(35, 75, z))
        c = lerp(c, '#5d5e52', 0.60 * crack * stand * wide)
        c = lerp(c, '#45473d', 0.82 * sstep(0.55, 0.95, np.abs(u)) * stand * (0.25 + 0.75 * wide))
        c = lerp(c, '#e2dcc4', 0.40 * sstep(0.50, 0.75, nz) * stand)                                 # ledges where columns broke
        low_ = sstep(13, 5, z + 5 * noise(7, 8))                                                     # the massive foot: blocky, with cracks
        c = lerp(c, tint('#bcb8a1', 1 + 0.45 * noise(3, 7)), 0.75 * low_)
        c = lerp(c, '#6c6c5f', 0.75 * low_ * sstep(0.70, 0.92, noise(6.5, 15, 1.0, 1)))
        c = tint(c, 1 + (0.12 + 0.14 * low_) * ph1 + 0.10 * ph2)
        # the summit: grass, sage and bare column ends, no even rim
        t = sstep(77, 80.5, z) * sstep(0.45, 0.70, nz)
        g = tint(lerp('#8d9150', '#b9a968', 0.5 + 0.9 * noise(7, 9)), 1 + 0.5 * noise(1.6, 10))
        g = lerp(g, '#5d6a38', 0.80 * sstep(0.22, 0.36, noise(2.4, 11)))
        bare = np.clip(sstep(-0.10, 0.16, (e - 11.8) / 9.0 + 0.62 * noise(8, 12)) + 0.9 * sstep(0.24, 0.40, noise(5, 13)), 0, 1)
        s = tint('#c3bfa9', 0.80 + 0.36 * d[3] + 0.35 * noise(1.5, 14))
        s = lerp(s, '#67685a', 0.55 * sstep(0.70, 0.98, np.abs(u)) * sstep(9.5, 12.5, e))
        return lerp(c, lerp(g, s, bare), t)
    light = dict(ambient=0.52, ao_strength=0.72, ao_radius=18, sky=(0.90, 0.97, 1.08))
    f = kr.Front(L, (e < 47) & (L.alpha > 0.994), light, wall=0.62, cap=1.30)
    onrock = L.blur(tower_.astype(float), 0.35)
    plain = lerp(col, rock(np.stack([X, Y, H], -1), N[..., 2], lambda p, s_, fl=1.0, mode=0: fbm(X, Y, 1.0 / p, 4, 900 + s_) if mode == 0 else ridge(X, Y, 1.0 / p, 4, 900 + s_), L.photo('crag', 30), L.photo('cliff', 24)), onrock)
    pic = rock(f.P, f.N[..., 2], lambda p, s_, fl=1.0, mode=0: f.noise3(p, 4, 900 + s_, mode, fl), f.photo('crag', 26), f.photo('cliff', 20))
    f.paint(lerp(f.see(col), pic, f.see(onrock)), sharpen=0.45)
    zt = np.where(tower_, z, -9)
    with kr.rims(L, [zt > 77, zt > 52, zt > 27, zt > 9], step=3.0):
        parts, tex = L.finish(NAME, plain, nvert=2250, vweight=1 + 0.8 * tower_, fit_sigma=0.35)
    f.finish(parts, tex, NAME)
    F.finish(parts, tex)
    return parts, tex


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
