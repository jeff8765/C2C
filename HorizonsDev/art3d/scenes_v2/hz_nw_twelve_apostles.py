# -*- coding: utf-8 -*-
"""Twelve Apostles: tall stacks of honey-yellow layered limestone with sheer walls, flat tops and wave-cut feet, standing in
white surf; one has collapsed to a heap.

Water plot: the game's sea surface lies at z = -5.8 and hides everything below it. The rocks are one height map (sea floor
-14) with a mesh of their own (k_rock.rock_mesh) and a texture seen along the line of sight (k_rock.Front); surf, shallows
and shadows are one blended decal at z +1.4 (k_rock.Decal). Draft builds are drawn over a true copy of the game's sea."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import importlib          # noqa: E402
import k_rock             # noqa: E402
kr = importlib.reload(k_rock)       # an older pool keeps helper modules in memory

NAME = 'hz_nw_twelve_apostles'
TERRAINS = ['coast', 'sea']
FLOOR = -14.0
# x, y, half axes, turn (degrees), top, shoulder: (dx, dy, size, height) of a lower part that leans on it
STACKS = [(-57, 45, 14.5, 9.0, 18, 53, (9, -5, 0.55, 25)), (-24, 40, 10.5, 9.0, -12, 68, (-3, -5, 0.85, 21)), (9, 55, 9.5, 7.5, 30, 50, None),
          (47, 44, 13.5, 9.0, -14, 59, (-9, -3, 0.55, 24)), (-55, -4, 9.5, 8.0, 12, 34, (4, -3, 0.8, 13)), (4, 11, 11.0, 9.0, -22, 60, (-6, -3, 0.7, 28)),
          (58, -2, 10.0, 8.0, 24, 37, (4, -4, 0.75, 14)), (-20, -31, 9.5, 7.5, 0, 42, (4, -2, 0.75, 15)), (31, -37, 11.5, 8.5, -16, 36, (-6, -3, 0.65, 13))]
HEAP = [(-51, -40, 6.0, 5.0, 20, 13.0), (-43, -44, 6.0, 4.4, 60, 6.0), (-58, -45, 4.4, 3.4, -10, 4.6), (-48, -31, 4.4, 3.4, 0, 5.0), (-39, -37, 3.4, 2.6, 30, 4.0), (-53, -51, 3.2, 2.6, 70, 3.2),
        (-36, -48, 2.6, 2.2, 0, 3.0), (3, -61, 4.0, 3.2, 25, 4.6), (9, -64, 2.4, 2.0, 0, 3.0), (61, -26, 3.4, 2.8, 10, 4.0)]


def body(L, i, x, y, a, b, turn, top, steep=(11.0, 26.0), tilt=0.10):
    """one block of layered rock: 6 to 8 sheer faces in the plan of an ellipse, a flat top that dips a little"""
    rng = np.random.default_rng(900 + i)
    m = int(rng.integers(6, 9))
    ang = np.radians(turn) + (np.arange(m) + 0.55 * (rng.random(m) - 0.5)) * 2 * np.pi / m
    d = 1.0 / np.sqrt((np.cos(ang - np.radians(turn)) / a) ** 2 + (np.sin(ang - np.radians(turn)) / b) ** 2) * rng.uniform(0.84, 1.08, m)
    lean = rng.uniform(*steep, size=m)
    lean[rng.integers(0, m)] *= 0.45                                               # one side is not so sheer
    faces = [(math.degrees(q), dd, s) for q, dd, s in zip(ang, d, lean)]
    q = rng.uniform(0, 360)
    summit = [(q, top, tilt * rng.uniform(0.3, 1.2)), (q + 140, top + 0.6, 0.22), (q + 230, top + 0.9, 0.30)]
    wx = L.X + 1.3 * L.noise(8.0, 3, 40 + i) + 0.55 * L.noise(2.8, 3, 60 + i)
    wy = L.Y + 1.3 * L.noise(8.0, 3, 80 + i) + 0.55 * L.noise(2.8, 3, 100 + i)
    return kr.tower(wx, wy, (x, y), 0.45 * top, faces, summit)


def build(n=768):
    L = Land(n, 180, 271)
    X, Y = L.X, L.Y
    H = np.full(X.shape, FLOOR)
    flat = np.zeros(X.shape)
    for i, (x, y, a, b, turn, top, extra) in enumerate(STACKS):
        T = body(L, i, x, y, a, b, turn, top)
        cleft = sstep(0.72, 0.92, ridge(X + 31 * i, Y, 1 / 11.0, 2, 120 + i))                                       # a cleft or two from top to foot
        crown = T > top - 2.6
        bite = sstep(3.4, 0.6, ndi.distance_transform_edt(crown) * L.dx)                                           # it only nicks the edge of the top
        T = np.where(T > FLOOR, T - 0.045 * (T - FLOOR) * L.blur(cleft, 0.8) * bite, T)
        flat = np.maximum(flat, T > top - 2.6)
        H = np.maximum(H, T)
        if extra:
            dx_, dy_, k, h = extra
            H = np.maximum(H, body(L, 30 + i, x + dx_, y + dy_, a * k, b * k, turn + 25, h, (4.0, 9.0), 0.35))
        # fallen blocks round the foot, most of them washed over
        H = np.maximum(H, body(L, 60 + i, x, y, a + 1.6, b + 1.6, turn, -0.8 + 1.4 * kr.dice(20, 3)[i], (2.5, 5.0), 0.2) + 1.8 * L.noise(3.0, 3, 8))
    for i, (x, y, a, b, turn, top) in enumerate(HEAP):                             # the fallen one
        H = np.maximum(H, body(L, 80 + i, x, y, a, b, turn, top, (4.0, 12.0), 0.55) + 0.5 * L.noise(3.0, 3, 9))
    H = np.maximum(H, FLOOR)
    L.H = H = H + sstep(20, 30, H) * flat * 0.7 * L.noise(4.5, 4, 10)
    L.D = np.maximum(kr.SEA - H, 0)                                                # light and shade as over the real water
    # ---- the limestone, painted as the camera sees it
    light = dict(ambient=0.52, ao_strength=0.62, ao_radius=16, sun=(1.10, 1.0, 0.86), sky=(0.90, 0.98, 1.10))
    f = kr.Front(L, H > FLOOR + 0.3, light, wall=0.55, crop=H > -7.0, cap=1.16)
    z, nz = f.P[..., 2], f.N[..., 2]
    zz = z + 60 + 0.8 * f.noise3(26, 2, 1) + 0.025 * f.P[..., 0]                   # the beds lie as good as level and run through all stacks
    v, k, t = kr.beds(zz, 5.6, 31, 0.95)
    v2, k2, _ = kr.beds(zz + 0.35 * f.noise3(5, 2, 2), 1.75, 33, 0.95, 128)
    tone, fine = kr.dice(64, 35)[k], kr.dice(128, 34)[k2]
    c = ramp(tone, [(0, '#fcdf98'), (0.25, '#f6c974'), (0.45, '#ffeab4'), (0.62, '#efb862'), (0.80, '#fbd88a'), (0.92, '#dea150'), (1, '#fee4a4')])
    c = lerp(c, '#fff3cc', 0.50 * sstep(20, 52, z + 9 * f.noise3(12, 3, 3)))                                          # pale and fresh towards the top
    c = lerp(c, '#cf9450', 0.42 * sstep(24, 7, z + 8 * f.noise3(10, 3, 4)))                                           # older and browner below
    fresh = sstep(18, 9, f.see(ndi.maximum_filter(H, int(8 / L.dx))))                                                  # the heap: fresh breaks, pale
    c = lerp(c, '#eedcae', 0.65 * fresh)
    c = tint(c, 0.90 + 0.20 * fine)
    patchy = sstep(-0.45, 0.20, f.noise3(7, 3, 5))
    seam = np.maximum(sstep(0.74, 1.0, np.abs(v)), 0.60 * sstep(0.58, 1.0, np.abs(v2)) * (fine > 0.42)) * patchy
    wall_ = sstep(0.62, 0.35, nz)
    c = lerp(c, '#93642f', 0.62 * seam * wall_)
    c = lerp(c, '#fff3d2', 0.40 * sstep(0.35, 0.75, v) * sstep(0.95, 0.75, v) * wall_ * patchy)                       # the lit lip above every seam
    c = lerp(c, '#a87c4a', 0.34 * sstep(0.10, 0.50, f.noise3(4.5, 4, 6, 0, 0.12)) * wall_)                            # rain streaks
    c = lerp(c, '#8a6034', 0.55 * sstep(0.70, 0.92, f.noise3(9, 3, 7, 1, 0.10)) * wall_)                              # joints
    c = lerp(c, '#e3a56c', 0.40 * sstep(0.15, 0.5, f.noise3(9, 3, 8)))                                                # iron
    c = tint(c, 1 + 0.16 * f.photo('cliff', 22) + 0.12 * f.photo('crag', 20))
    scrub = tint(lerp('#c9b27c', '#8f9552', sstep(-0.10, 0.30, f.noise3(6, 4, 9))), 1 + 0.22 * f.photo('scrub', 26))
    c = lerp(c, scrub, sstep(0.72, 0.90, nz) * sstep(16, 24, z))
    c = tint(c, 1 - 0.30 * sstep(0.30, 0.55, nz) * sstep(0.97, 0.80, nz) * sstep(4, 9, z))                          # the edge of the top turns to the sun: no white line
    wet = sstep(3.8 + 1.8 * f.noise3(5, 3, 10), 2.0, z)
    c = lerp(c, lerp('#6f5432', '#46422a', sstep(3.2, 0.5, z)), 0.85 * wet * (1 - 0.45 * fresh))
    c = lerp(c, '#3f7f8c', 0.85 * sstep(1.3, -1.0, z))                                                                # below the painted water: drowned rock
    f.paint(c, sharpen=0.55, floor=-7.0)
    # ---- the sea: green shallows, shadows on the water, surf round every foot, two long breakers
    shade = 1 - shadow(np.maximum(H, 1.4), L.dx)
    foot = H > 1.0
    d = ndi.distance_transform_edt(~foot) * L.dx
    low = np.zeros(X.shape)
    for x, y, a, b, turn, top in HEAP:
        low = np.maximum(low, np.exp(-(np.hypot(X - x, Y - y) / 11.0) ** 2))
    rim = np.maximum(sstep(89, 68, L.R + 7 * L.noise(26, 4, 20)), sstep(11, 5, d + 2 * L.noise(6, 3, 28)))              # no foot without foam
    sea = kr.Decal(L)
    shoal = sstep(27, 3, d + 9 * L.noise(15, 4, 21)) * rim
    sea.over(lerp('#2f7f96', '#7cc0b8', sstep(11, 1, d + 4 * L.noise(7, 4, 22))), 0.52 * shoal)
    sea.over('#0c2238', 0.42 * shade * rim)
    gy, gx = np.gradient(ndi.gaussian_filter(d, 5))                                 # d grows away from the rock: south and south-west sides take the swell
    face = np.clip(0.5 + 0.5 * (gy * 0.94 - gx * 0.35) / np.maximum(np.hypot(gx, gy), 1e-6), 0, 1)
    white = kr.surf(L, d, 9.5, 0, face)
    white = np.maximum(white, 0.9 * kr.surf(L, d / (0.6 + 0.8 * low), 10.0, 5) * low)
    for y0, k_, amp in ((-69, 0.0, 0.9), (-14, 1.3, 0.7)):                          # breakers roll in from the south-west
        yy = Y - (y0 + 0.20 * X + 5.0 * np.sin(X / 23.0 + k_) + 2.4 * L.noise(14, 3, 23))
        run = sstep(0.05, 0.45, L.noise(40, 2, 24 + int(10 * k_)) + 0.20) * sstep(3, 9, d)
        front = np.exp(-((yy + 0.5) / 0.9) ** 2) * (0.8 + 0.7 * L.noise(3, 3, 25))
        back = sstep(8, 0.0, yy) * sstep(-0.8, 0.4, yy) * sstep(0.10, 0.55, L.noise(3.4, 5, 26) + 0.35 - 0.06 * yy)
        white = np.maximum(white, amp * run * np.maximum(front, 0.75 * back) * rim)
    foam = tint('#f3f7f7', (1 - 0.30 * shade) * (1 + 0.05 * L.noise(2, 3, 27)))
    sea.over(foam, 0.95 * white * rim)
    tex = {}
    parts = kr.rock_mesh(L, nvert=1700 if n < 700 else 2100, rims=[flat], step=5.0)
    f.finish(parts, tex, NAME, cut=True)
    parts.append(sea.part(tex, NAME + '.dds', z=1.4))
    return kr.fake_sea(parts, tex) if n < 700 else (parts, tex)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
