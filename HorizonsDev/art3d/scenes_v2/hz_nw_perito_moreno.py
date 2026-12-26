# -*- coding: utf-8 -*-
"""Perito Moreno: a glacier flows out of a ring of snowy mountains and ends in a high, cracked, blue-white wall of ice in a
milky turquoise lake with small icebergs; dark beech forest on both shores.

The ice front is a standing curtain with a picture of its own (kw.Wall); the lake shows its reflection."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import k_water as kw      # noqa: E402
import trees_v2 as tv     # noqa: E402

NAME = 'hz_nw_perito_moreno'
TERRAINS = ['tundra', 'permafrost', 'ice', 'taiga']
FRONT = [(-52, 27), (-48, 14), (-39, 1), (-24, -8), (-7, -13), (10, -14), (26, -9), (40, 0), (49, 13), (53, 27)]
CREST = [(-72, -24), (-65, -5), (-57, 12), (-47, 26), (-32, 40), (-6, 48), (19, 45), (37, 37), (50, 25), (60, 10), (67, -6), (73, -25)]
CREST_Z = [5, 14, 27, 36, 63, 43, 69, 46, 49, 25, 14, 5]
SHORE = [(-48, 28), (-45, 8), (-46, -14), (-43, -35), (-32, -55), (-12, -68), (10, -64), (26, -54), (37, -37), (45, -16), (48, 6), (50, 28)]
WIDE = ([-30, 0, 18, 32, 46, 60], [52, 49, 38, 25, 15, 11])                 # y -> half width of the ice stream
LAKE = 2.0
BERGS = [(-23, -33, 5.2, 4.6), (13, -38, 6.2, 5.6), (-8, -51, 3.8, 2.8), (28, -29, 3.8, 3.4), (-36, -24, 3.6, 3.0), (17, -53, 3.0, 2.2), (-23, -52, 2.8, 2.0), (-2, -30, 3.0, 2.8), (36, -19, 2.8, 2.4),
         (-16, -38, 2.2, 1.6), (21, -43, 2.4, 1.8), (5, -46, 2.0, 1.4), (-32, -38, 2.0, 1.4)]


def lerp1(a, b, k):
    return a + (b - a) * k


def block(dx, dy, r, h, rng):
    """An iceberg = a piece cut out by planes: two tilted roofs, steep sides. > 0 inside."""
    a = rng.uniform(0, 6.28)
    t = np.minimum(h + rng.uniform(-0.18, 0.18) * dx + rng.uniform(-0.18, 0.18) * dy, 1.05 * h + 0.55 * (dx * math.cos(a) + dy * math.sin(a)))
    for i in range(7):
        a = 2 * math.pi * (i + rng.uniform(-0.32, 0.32)) / 7
        t = np.minimum(t, (r * rng.uniform(0.66, 1.08) - dx * math.cos(a) - dy * math.sin(a)) * rng.uniform(1.4, 3.6))
    return t


def ice_wall(L, front, zs, zg, s0, s2):
    """The front of the glacier: towers of ice split by upright cracks, blue where it broke not long ago. It runs from s0
    to s2 along the line and slopes down to the ground at both ends."""
    w, h = 1024, 256
    W = kw.Wall(front.P, 0.0, 1.0, w, h)
    s = W.S
    zs, zg = [np.interp(np.linspace(0, 1, w), np.linspace(0, 1, len(z)), z)[None] for z in (zs, zg)]
    s1 = s[:1]
    calm = np.minimum(s1 - s0, s2 - s1)
    ends = sstep(0, 14, calm)
    top_id = cells(s1, 0 * s1 + 3.0, 1 / 4.4, 9, 1.0)[2]                                # every column of ice has its own height
    tower = 5.0 * (top_id - 0.42) + 2.6 * (ridge(s1, 0 * s1, 1 / 5.0, 3, 5) - 0.40) + 2.4 * fbm(s1, 0 * s1, 1 / 17.0, 3, 6)
    z1 = lerp1(zg - 0.6, np.maximum(zs + tower * ends, zg + 0.3), sstep(-1, 9, calm) ** 0.7)
    lip = 0.86
    u, v = np.clip((W.t - lip) / (1 - lip), 0, 1), np.clip(W.t / lip, 0, 1)
    hh = np.maximum(z1 - zg, 0.2)
    z = v * hh
    # columns: upright slabs that stand a little before or behind each other, with deep cracks between
    lean = 0.12 * z * fbm(s, 0 * s, 1 / 21.0, 2, 7)
    f1, f2, cid = cells(s + lean + 1.1 * fbm(s, z * 0.6, 1 / 8.0, 3, 8), 3.0 + (hh - z) * 0.09, 1 / 4.4, 9, 1.0)
    crack = sstep(0.17, 0.02, f2 - f1)
    flute = ridge(s + lean + 0.5 * fbm(s, z, 1 / 4.0, 3, 18), z * 0.10, 1 / 2.6, 4, 10)
    small = sstep(0.45, 0.10, flute)
    slab = 2.6 * (cid - 0.5) + 1.5 * (flute - 0.5) + 0.9 * fbm(s, z, 1 / 4.0, 4, 11)
    cave = np.zeros_like(s)
    for c, a, b in ((0.27, 4.6, 7.5), (0.47, 6.0, 11.0), (0.70, 4.0, 6.5)):              # caves at the water line
        cave = np.maximum(cave, sstep(1.05, 0.80, np.hypot((s - c * front.s[-1]) / a, z / b) + 0.10 * fbm(s, z, 1 / 3.0, 3, 12)))
    W.z = np.where(W.t > lip, lerp1(z1, zs + 0.3, u), zg + hh * v)
    W.out = np.where(W.t > lip, 1.2 - 5.6 * u, 1.2 + ends * (slab * (0.35 + 0.65 * v) - 1.2 * crack * (0.3 + 0.7 * v) - 0.4 * small - 2.0 * cave))
    W.build()
    lit = W.light(L.H, L.dx, L.size, ambient=0.80, ao=0.50, sky=(0.90, 0.98, 1.12))
    ice = lerp(np.broadcast_to(C('#dfeef6'), (h, w, 3)), '#ffffff', np.clip(0.55 + 0.9 * fbm(s, z, 1 / 3.0, 5, 13) + 0.35 * (v - 0.5), 0, 1))
    fresh = sstep(0.04, 0.34, fbm(s, z * 0.35, 1 / 13.0, 3, 14) + 0.16 * (0.5 - v) + 0.30 * (cid - 0.5))
    ice = lerp(ice, '#93cbee', 0.75 * fresh)
    ice = lerp(ice, '#4a9ad4', 0.75 * crack * (0.50 + 0.50 * fresh))
    ice = lerp(ice, '#8cc4e8', 0.45 * small)
    band = fbm(s * 0.05, z + 1.8 * fbm(s, z, 1 / 14.0, 2, 15), 1 / 2.0, 3, 16)
    ice = lerp(ice, '#b9bfbc', 0.32 * sstep(0.10, 0.32, band))                             # thin layers of dust
    ice = lerp(ice, '#1f6fb0', 0.88 * cave)
    ice = lerp(ice, '#3a86ac', 0.65 * sstep(2.6, 0.8, z + 0.5 * fbm(s, z, 1 / 2.0, 3, 17)))              # melted notch at the water
    img = ice * np.clip(1.42 * lit, 0, 1.45)
    W.high = hh[0]
    inland = 3.7 + 3.2 * u
    gx, gy = W.x[None] - W.nx[None] * inland, W.y[None] - W.ny[None] * inland
    at = [np.clip((90 - gy) / L.dx - 0.5, 0, L.n - 1), np.clip((gx + 90) / L.dx - 0.5, 0, L.n - 1)]
    flat = np.stack([ndi.map_coordinates(L.baked[..., c], at, order=1) for c in range(3)], -1)
    img = np.where((W.t > lip)[..., None], lerp(flat, np.clip(img, 0, 1), 0.6 * (1 - u)), img)
    img = img + 0.35 * (img - ndi.gaussian_filter(img, (1.0, 1.0, 0)))
    return W, shoulder(np.clip(img, 0, None))


def build(n=768):
    L = Land(n, 180, 83)
    X, Y = L.X, L.Y
    ins = np.minimum(L.outline(87, 0.09, 1 / 42.0) + 4 * L.noise(15, 4, 50), 88.5 - L.R)
    front, crest, rand = kw.Line(FRONT), kw.Line(CREST), kw.Line(SHORE)
    calm = np.minimum(front.s, front.s[-1] - front.s)
    front = front.shifted(sstep(4, 22, calm) * (7.0 * fbm(front.s, 0 * front.s, 1 / 21.0, 3, 62) + 2.0 * fbm(front.s, 0 * front.s, 1 / 7.0, 2, 63)))       # bays and headlands
    df = front.at(X, Y)[0]                                                     # + = behind the front
    dc, jc = crest.at(*warp(X, Y, 7.0, 1 / 24.0, 3, 4))
    out = -rand.at(*warp(X, Y, 9.0, 1 / 21.0, 4, 4))[0]                         # distance from the lake, + on land
    # ---- mountains: a ring with spurs that runs down into the shores
    cz = np.interp(crest.s, np.interp(np.arange(len(CREST)), np.linspace(0, len(CREST) - 1, len(crest.s)), crest.s), CREST_Z)
    cz = cz + 7.0 * fbm(crest.s, 0 * crest.s, 1 / 19.0, 4, 4) * np.clip(cz / 40, 0, 1)
    k = sstep(4, 34, cz[jc])
    M = cz[jc] - 1.15 * np.abs(dc) + k * (21.0 * (L.ridges(32, 5, 1) - 0.42) * sstep(0, 11, np.abs(dc)) + 4.0 * (L.ridges(13, 4, 2) - 0.45))
    # ---- the ice stream: narrow above, spreading below, thinner at its sides
    qx = X / np.interp(Y, *WIDE)
    up = np.clip(df, 0, 130)
    G = 27.5 + 0.16 * up - 11.0 * sstep(0.60, 1.08, np.abs(qx)) * sstep(40, 10, up) + 1.8 * L.noise(30, 3, 5)
    # ---- shores
    steep = sstep(22, 42, np.abs(X))
    S = LAKE + np.where(out > 0, (0.10 + 0.22 * steep) * out + 0.020 * steep * out * out, 0.7 * out) + 2.2 * L.noise(13, 4, 7) * sstep(0, 8, out)
    land = smax(smin(S, LAKE + 15.0, 5.0), M, 3.0)
    H = lerp1(land, smax(land, G, 2.5), sstep(-0.8, 0.8, df - 3.0))
    ondry = df > 3.0
    rock = np.where(ondry, sstep(-0.5, 2.0, land - G), 1.0)
    water = (~ondry) & (land < LAKE)
    H = np.where(water, LAKE, H)
    # ---- icebergs
    rng = np.random.default_rng(21)
    berg, halo = np.full(X.shape, -9.0), np.zeros(X.shape)
    for x, y, r, h in BERGS:
        berg = np.maximum(berg, block(X - x + 0.5 * L.noise(5, 3, 53), Y - y + 0.5 * L.noise(5, 3, 54), r, h, rng))
        halo = np.maximum(halo, sstep(1.9, 0.9, np.hypot(X - x, Y - y) / r) * water)
    ice = sstep(0.0, 0.4, berg) * water
    H = np.where(water, LAKE + np.clip(berg, 0, None), H)
    H, L.flow = erode(H, L.dx, 9000, 4, ero=0.26, dep=0.25, wet=rock * ondry * sstep(28, 36, H))
    L.H = H
    H0 = H.copy()
    south, north = sstep(0.20, -0.35, np.sin(L.A)), sstep(0.35, 0.75, np.sin(L.A))
    spur = ins + (1 - south) * (1 - north) * 9.0 * (L.ridges(24, 5, 64) - 0.45) * sstep(6, 16, ins)            # the outer flanks have spurs too
    L.foot(spur, 16 + 8 * south - 3 * north, top=lerp1(5.0, 2.4, south), low=lerp1(-9.0, 0.2, south), rise=1.45 - 0.55 * south + 1.5 * north, round_=3.0, curve=0.035 + 0.06 * north)
    L.alpha = L.alpha * sstep(-1.0, 7.0, ins)
    L.D = np.clip(H0 - L.H, 0, 30) * south * 0.8
    glac = (1 - rock) * ondry
    # ---- broken ice: rows of blocks across the flow, a forest of spires behind the front, long splits
    p = df + 3.0 * L.noise(19, 3, 55)
    near = sstep(34, 8, p + 12 * L.noise(21, 3, 14))
    r1 = ridge(X * 0.30 + 1.5 * L.noise(12, 3, 56), p, 1 / 3.0, 4, 57)
    r2 = ridge(qx * 26, Y * 0.12, 1 / 4.0, 3, 58)
    spire, sc_, sid = L.bumps(glac * sstep(-0.1, 0.5, near), 2.9, 1.9, 2.0, 59, 1.0, 'cone', 0.35)
    split = np.clip(0.75 * sstep(0.62, 0.25, r1) * (0.35 + 0.65 * near) + 0.45 * sstep(0.50, 0.20, r2) * sstep(70, 20, df) + 0.30 * near * (1 - sc_), 0, 1) * glac
    slit = L.arcs(2, 66, 3.3, 11, 0.11, 1, 22, 0.02) * glac * sstep(3, 7, df)                                 # open crevasses run along the front
    q1, q2, qid = cells(X + 1.4 * L.noise(7, 3, 66), 1.3 * Y + 1.4 * L.noise(7, 3, 67), 1 / 3.4, 68, 1.0)
    net = sstep(0.16, 0.02, q2 - q1) * glac * sstep(26, 6, p)
    L.D = L.D + glac * ((0.35 + 1.05 * near) * 0.9 * (r1 - 0.5) + 0.6 * (r2 - 0.5) + 0.6 * spire + 0.4 * L.noise(4, 4, 15) - 0.6 * slit - 0.35 * net + 0.9 * (qid - 0.5) * sstep(24, 6, p))
    # ---- colours of the ice
    snow_ = tint(np.array([0.95, 0.97, 0.99]), 1 + 0.03 * L.photo('ice', 40))
    gl = lerp('#e2eff7', '#fdfefe', np.clip(0.60 + 0.8 * L.noise(14, 4, 16), 0, 1))
    gl = tint(gl, 1 + 0.05 * L.photo('ice', 30))
    gl = lerp(gl, '#9fd2f0', 0.80 * split)
    gl = lerp(gl, '#c4e0f0', 0.45 * near * sstep(-0.1, 0.3, L.noise(9, 4, 17)))
    gl = lerp(gl, '#5fb0e2', np.maximum(0.80 * slit, 0.55 * net))
    for q0, wd, st in ((-0.50, 0.026, 0.80), (0.27, 0.018, 0.65), (0.68, 0.030, 0.8)):          # medial moraines
        gl = lerp(gl, tint('#6d675f', 1 + 0.3 * L.photo('pebble', 22)), st * np.exp(-((qx - q0 + 0.06 * L.noise(30, 3, 18)) / wd) ** 2) * sstep(0.0, 0.3, 0.35 + L.noise(5, 4, 19)))
    # ---- mountains
    rk = lerp('#5a5048', '#8a7c6d', np.clip(0.5 + 0.9 * L.noise(14, 5, 20) + 0.5 * np.clip(L.cavity(2.0), -1, 1), 0, 1))
    rk = tint(rk, 1 + 0.38 * L.photo('crag', 30) + 0.22 * L.photo('cliff', 24, 2))
    sn = L.snow(29, 7, (0.34, 0.56), 12, hollow=0.8)
    sn = sstep(0.30, 0.62, sn + 0.45 * L.noise(4.5, 4, 65))                       # crisp edges
    rk = lerp(rk, snow_, sn)
    col = lerp(rk, gl, glac)
    # ---- shores
    over = L.H - LAKE
    ground = tint(lerp('#6f6a48', '#8c7c55', np.clip(0.5 + 0.9 * L.noise(12, 5, 21), 0, 1)), 1 + 0.2 * L.photo('grass', 28))
    ground = lerp(ground, tint('#9c9486', 1 + 0.25 * L.photo('pebble', 22)), sstep(3.2, 0.6, out + 2.5 * L.noise(6, 3, 22)) * (~ondry))
    low_ = (1 - glac) * (~water) * sstep(25, 15, L.H + 7 * L.noise(14, 4, 23)) * (1 - sn)
    col = lerp(col, ground, low_)
    wood = low_ * sstep(1.5, 5.0, out + 4 * L.noise(9, 4, 24)) * sstep(3, 17, ins) * lerp1(sstep(0.0, 0.25, L.noise(18, 4, 25)), 1.0, steep)
    tc, cov = L.trees(wood, 2.3, 1.6, 1.7, dark='#243a20', light='#4d6a34')
    tc = lerp(tc, '#8a4a28', 0.50 * sstep(0.14, 0.38, L.noise(9, 4, 26)) * sstep(6, 13, L.H))              # beeches turning red higher up
    col = lerp(col, tint(tc, 1.05 + 0.5 * L.noise(15, 4, 60)), 0.96 * cov)
    # ---- the lake
    dl = np.clip(-df, 0, 200)
    milk = lerp(np.broadcast_to(C('#92b8b2'), col.shape), '#64929a', sstep(0, 55, dl + 18 * L.noise(26, 3, 27)))
    milk = lerp('#a9c2b4', milk, sstep(0.0, 5.0, -out + 1.5 * L.noise(7, 3, 61)))
    rip = fbm(X * 0.55, Y * 1.9, 1 / 3.2, 4, 28)
    milk = tint(milk, 1 + 0.10 * rip + 0.08 * L.noise(20, 3, 29))
    yf = np.interp(X[0], front.P[:, 0], front.P[:, 1])[None]                       # the front at this x, its height mirrored towards the camera
    hr = (yf - Y) * 1.19 + 1.6 * rip * np.clip((yf - Y) / 12.0, 0, 1.5)
    refl = sstep(30.0, 14.0, hr + 9 * L.noise(6, 3, 30)) * sstep(-1.0, 1.5, hr) * sstep(52, 42, np.abs(X))
    streak = fbm(X + 1.6 * rip, Y * 0.16, 1 / 3.4, 4, 31)
    milk = lerp(milk, lerp('#a6cddb', '#dcebf0', np.clip(0.5 + 1.2 * streak, 0, 1)), 0.50 * refl)
    c1, c2, c3 = cells(X + 1.2 * L.noise(5, 3, 32), Y * 1.15, 1 / 1.9, 33, 1.0)
    dens = sstep(0.02, 0.42, 0.66 * np.exp(-dl / 6.0) + 0.85 * fbm(X * 0.35, df, 1 / 9.0, 4, 34) - 0.10)
    brash = sstep(0.46, 0.26, c1 / (0.35 + 0.9 * c3)) * (c3 < 1.15 * dens) * water
    milk = lerp(milk, '#8fd8de', 0.55 * halo * (1 - ice))
    col = lerp(col, milk, water * 1.0)
    col = lerp(col, '#f3f9fb', 0.92 * brash * (1 - ice))
    col = lerp(col, lerp('#8ccbee', '#ffffff', np.clip((L.H - LAKE) / 2.6 + 0.6 * L.noise(4, 4, 35), 0, 1)), ice)
    # ---- single trees on the shores
    pal = {0: ('#1f3518', '#58743a', '#4a3a28'), 1: ('#6a2f16', '#c2713a', '#40301f'), 2: ('#2a4420', '#74904a', '#4a3a28')}
    fo = tv.Foliage(NAME, ['leafy', 'autumn', 'leafy'], 7, '#6a5f54', pal)
    Hs = ndi.gaussian_filter(L.H, 0.8 / L.dx)
    put = []
    for _ in range(6000):
        x, y = rng.uniform(-80, 80), rng.uniform(-78, 24)
        r, c = int((90 - y) / L.dx), int((x + 90) / L.dx)
        if wood[r, c] < 0.6 or ins[r, c] < 15 or (out[r, c] > 9 and rng.random() < 0.6) or not all((x - a) ** 2 + (y - b) ** 2 > 4.6 ** 2 for a, b in put):
            continue
        put.append((x, y))
        q = rng.random()
        which = 0 if q < 0.45 else 2 if q < 0.80 else 1
        if q % 0.2 < 0.12:
            fo.bush(x, y, Hs[r, c] - 0.6, rng.uniform(2.0, 3.0), which, 1.0)
        else:
            fo.leafy(x, y, Hs[r, c] - 0.5, rng.uniform(4.5, 6.5), rng.uniform(1.9, 2.5), 3, which)
        if len(put) >= 48:
            break
    col = fo.shade(L, col, 0.40)
    glow = glac[..., None] * np.array([0.10, 0.13, 0.17]) + ice[..., None] * np.array([0.10, 0.15, 0.20]) + (sn * (1 - glac) * (1 - low_))[..., None] * np.array([0.09, 0.11, 0.14])
    vw = 1 + 1.6 * ice + 0.8 * (np.abs(df - 3) < 4)
    parts, tex = L.finish(NAME, col, nvert=2100, vweight=vw, emissive=glow, ambient=0.56, ao_strength=0.65, sharpen=0.40)

    def sample(off):
        q = front.P - front.R * off
        r, c = np.clip((90 - q[:, 1]) / L.dx, 0, n - 1), np.clip((q[:, 0] + 90) / L.dx, 0, n - 1)
        return ndi.gaussian_filter1d(ndi.map_coordinates(Hs, [r, c], order=1), 5)
    q = front.P - 5.0 * front.R
    stop = ndi.map_coordinates(ndi.gaussian_filter(rock, 2), [(90 - q[:, 1]) / L.dx, (q[:, 0] + 90) / L.dx], order=1) > 0.45      # the mountain takes over
    stop = np.nonzero(stop | (np.abs(front.P[:, 0]) > 54))[0]
    q0, q2 = (stop[stop < 512].max(initial=0) + 1) / 1024.0, stop[stop >= 512].min(initial=1023) / 1024.0
    W, img = ice_wall(L, front, sample(6.0), np.minimum(sample(-3.0), sample(-5.0)) - 1.2, q0 * front.s[-1], q2 * front.s[-1])
    atlas, ms, e = np.zeros((512, 512, 3)), [], 0.5 / 512
    import cv2
    for k, (a, b) in enumerate(((q0, 0.5 * (q0 + q2)), (0.5 * (q0 + q2), q2))):
        i, j = int(a * 1024), int(b * 1024)
        atlas[256 * k:256 * (k + 1)] = cv2.resize(img[:, i:j].astype(np.float32), (512, 256), interpolation=cv2.INTER_LINEAR)
        ms.append(W.mesh(60, 0, (e, 0.5 * k + e, 1 - e, 0.5 * k + 0.5 - e), a, b, rows=[0, 18, 36, 70, 130, 190, 255]))
    parts.append(nifkit.Part('front', mk.merge(ms), NAME + '_b.dds'))
    tex[NAME + '_b.dds'] = (atlas, 'dxt1')
    fo.finish(parts, tex)
    return parts, tex


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
