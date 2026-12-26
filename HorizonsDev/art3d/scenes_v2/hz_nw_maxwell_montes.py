# -*- coding: utf-8 -*-
"""Maxwell Montes, Venus: tight parallel ridges behind a steep western scarp, dark rock below, metal frost above a sharp line.

SPECIAL: the game draws the terrain of Venus' highlands over blended parts (r12-bench3), so nothing here is blended: the edge is an
alpha-tested cut-out ('cutout_nb') that lies well below the ground by the time it ends."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import importlib          # noqa: E402
import k_space            # noqa: E402
ks = importlib.reload(k_space)        # the pool may still hold an older one in memory

NAME = 'hz_nw_maxwell_montes'
TERRAINS = ['venus_highlands']
TREND = 112.0                                   # the ridges run north-north-west
TOP = 84.0
FROST = 34.0
FORKS = [(-12, -30, 1), (6, 8, -1), (24, -18, 1), (36, 16, -1), (14, -48, -1), (-4, 30, 1), (46, -6, 1)]      # in (across, along)
SKY, SUNC = (1.06, 0.94, 0.77), (1.12, 0.97, 0.76)                                      # light that has come through 60 km of cloud


def build(n=768):
    L = Land(n, 180, 281)
    X, Y = L.X, L.Y
    q = math.radians(TREND)
    wx, wy = warp(X + 2, Y - 2, 6.0, 1 / 38.0, 5, 4)
    u, v = wx * math.cos(q) + wy * math.sin(q), wx * math.sin(q) - wy * math.cos(q)              # u along the ridges, v across, east positive
    # ---- the block: a wall in the west, a long back in the east
    west = -58 + 7.0 * fbm(u, u * 0, 1 / 22.0, 3, 61)
    cr = -22 + 5.0 * fbm(u, u * 0, 1 / 30.0, 3, 62)
    f = np.where(v < cr, sstep(west, cr + 4, v) ** 0.95, np.clip(1 - (v - cr) / 100.0, 0, 1) ** 1.25)
    g = sstep(-88, -14, u + 8 * L.noise(24, 4, 1)) ** 0.85 * sstep(90, 36, u + 6 * L.noise(24, 4, 2))
    base = TOP * f * g
    # ---- folds: ridges about ten units apart that fork, pinch out and lean to the west
    ph = v / 10.8 + 0.18 * np.sin(u / 21.0 + 0.8)
    for a_, b_, s in FORKS:
        ph = ph + s * np.arctan2(u - b_, v - a_) / (2 * math.pi)
    ph = ph + 0.13 * L.noise(17, 4, 3)
    t = ph - np.floor(ph)
    rib = np.where(t < 0.42, t / 0.42, (1 - t) / 0.58) ** 1.1
    amp = (3.4 + 0.105 * base) * (0.60 + 0.75 * sstep(-0.35, 0.45, L.noise(23, 3, 4)))
    amp = amp * (1 + 0.55 * L.noise(13, 3, 22))                                                     # summits and saddles along every ridge
    H = base + amp * (rib - 0.42) * sstep(1, 12, base) + 0.09 * base * L.noise(19, 4, 23)
    spur = L.ridges(16, 6, 5)
    face = sstep(cr + 4, west + 6, v)
    H = H + sstep(4, 24, base) * ((5.0 + 3.0 * face) * (spur - 0.45) + 1.3 * L.noise(6, 5, 6))
    # ---- Cleopatra: a double ring on the eastern back
    vx, vy = X - 34.0, Y - 14.0
    c = np.hypot(vx, vy) / 9.5 * (1 + 0.05 * L.noise(6, 3, 7))
    lev = L.blur(H, 7)
    H = np.where(c < 1.35, H + (lev - H) * sstep(1.35, 0.95, c), H)
    H = H + np.where(c < 1, -6.5 * (1 - c ** 2.6) - 3.0 * sstep(0.52, 0.40, c) + 2.4 * c ** 6, 2.4 * np.exp(-(np.maximum(c, 1) - 1) * 3.2))
    H, L.flow = erode(H, L.dx, 38000, 4, ero=0.26, dep=0.15, wet=sstep(4, 14, H))
    # ---- broken ground at the foot: the same rock as all around, sinking under it in tongues
    away = ndi.distance_transform_edt(base < 9) * L.dx                                            # units from the block
    foot = 9.0 - 0.60 * away + 11.0 * (L.ridges(25, 5, 8) - 0.45) + 4.0 * (L.ridges(9, 5, 9) - 0.45)
    H = H - 15.0 * sstep(14, 0, base)                                                               # the plain round the block lies under the game's ground
    H = smin(H, 80.0 + 9.0 * L.ridges(14, 5, 25), 9.0)                                              # no needles: broad, broken summits
    L.H = smax(H, foot, 6.0)
    ins = L.outline(89, 0.10, 1 / 26.0)
    L.alpha = L.fade(ins, 12, 0.55)
    whole = ndi.binary_opening(ndi.binary_fill_holes(L.alpha > 0.45), iterations=int(round(2.0 / L.dx)))
    L.alpha = np.clip(ndi.gaussian_filter(whole.astype(float), 0.8 / L.dx), 0, 1)
    inside = ndi.distance_transform_edt(whole) * L.dx
    L.H = np.minimum(L.H, -15 + 1.0 * inside + 0.12 * inside ** 2)                                  # the cut edge lies 14 deep, under the lowest ground
    L.D = sstep(2, 16, L.H) * (1.5 * (L.ridges(5.0, 5, 20) - 0.45) + 0.5 * L.noise(2.4, 3, 21))        # splintered rock, for the light only
    # ---- colours: dark basalt, and the frost of lead and bismuth that settles only where it is cool enough
    N = normals(L.H, L.dx, 0.8)
    flat = 0.60 * np.array(SKY) + 0.95 * 0.70 * np.array(SUNC)
    ground = ks.ground(L, 'venus_highlands') * flat.mean() / flat                                 # the terrain itself, once the orange light has fallen on it
    rock = lerp('#554a3e', '#827058', 0.5 + 0.9 * L.noise(15, 5, 9))
    rock = tint(rock, 1 + 0.26 * L.photo('crag', 34) + 0.16 * L.photo('bark', 46) + 0.12 * L.photo('cliff', 28, 2))
    rock = lerp(rock, '#a08465', 0.45 * sstep(0.72, 0.95, rib) * sstep(8, 20, L.H))
    rock = lerp(ground, rock, sstep(6, 19, L.H + 5 * L.noise(9, 4, 15)))
    line = L.H + 6.0 * L.noise(17, 5, 10) + 2.2 * L.noise(4, 4, 11) + 3.0 * (rib - 0.5)
    frost = sstep(FROST - 1.8, FROST + 1.8, line) * (1 - 0.55 * sstep(0.50, 0.32, N[..., 2] + 0.10 * L.noise(5, 4, 12)))
    metal = lerp('#dcdcd6', '#ffffff', 0.55 + 0.8 * L.noise(9, 4, 13)) * 1.24 * (flat.mean() / flat) ** 0.65            # silvery even in this light
    metal = tint(metal, 1 + 0.11 * L.photo('crag', 30) + 0.05 * L.photo('frost', 26))
    col = lerp(rock, metal, 0.96 * frost)
    col = tint(col, 1 + 0.12 * np.clip(L.cavity(1.3) / 0.6, -1.4, 1))
    light0, low = L.light, (0.80 * sstep(17, 3, L.H + 3 * L.noise(11, 4, 24)))[..., None]
    L.light = lambda HD, **k: light0(HD, **k) * (1 - low) + low * flat / flat.mean()                # the broken ground at the foot is lit like the terrain round it
    parts, tex = L.finish(NAME, col, nvert=2900, vweight=1 + 0.5 * sstep(20, 45, L.H), uvwarp=0.60, ambient=0.60, ao_strength=0.75, ao_radius=18,
                          shadow_strength=0.75, sun_soft=0.14, flat_rim=0.0, sky=SKY, sun=SUNC)
    for p in parts:                                                                               # no blending on this terrain
        if p.kind == 'blend_zw':
            p.kind, p.threshold = 'cutout_nb', 110
    return parts, tex


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
