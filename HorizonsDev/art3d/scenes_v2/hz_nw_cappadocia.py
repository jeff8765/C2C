# -*- coding: utf-8 -*-
"""Cappadocia: fairy chimneys of pale tuff, many under a hat of dark basalt, some with carved doors and windows, one
honeycombed rock castle (Uchisar) and soft pink, cream and ochre folds behind them.

Cones, castle and folds are one height map with a texture seen along the line of sight (k_rock.Front), so nothing stands on
a plate; the hats overhang their necks, so they are small bodies of their own, drawn with the bark strip of the trees."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import trees_v2           # noqa: E402
import importlib          # noqa: E402
import k_rock             # noqa: E402
kr = importlib.reload(k_rock)       # an older pool keeps helper modules in memory

NAME = 'hz_nw_cappadocia'
TERRAINS = ['rocky', 'plains', 'barren']
CASTLE = (-35, 31)
# x, y, foot radius, height, kind (h = slender with a hat, s = needle with a small hat, t = tent), windows
CHIMNEYS = [
    (9, 13, 8.6, 47, 'h', 0), (0, 6, 7.4, 39, 'h', 3), (19, 6, 7.6, 42, 'h', 0), (11, -1, 6.0, 28, 's', 0),
    (45, 16, 9.0, 37, 't', 6), (55, 6, 6.8, 31, 'h', 0), (42, 2, 6.8, 27, 't', 4), (60, 20, 6.0, 26, 's', 0), (34, 24, 6.4, 33, 'h', 0),
    (-15, -12, 8.4, 36, 'h', 5), (-27, -16, 6.8, 30, 'h', 0), (-7, -20, 6.4, 26, 's', 0), (-21, -26, 6.0, 20, 't', 2),
    (31, -20, 9.4, 34, 't', 8), (42, -26, 7.0, 28, 'h', 0), (22, -30, 6.2, 23, 'h', 0),
    (-54, 0, 8.4, 32, 't', 5), (-60, -11, 5.8, 25, 'h', 0), (-46, -11, 5.6, 21, 's', 0),
    (4, -45, 5.8, 20, 'h', 0), (-40, -38, 6.0, 18, 't', 2), (54, -10, 4.8, 17, 's', 0), (-2, -34, 4.2, 13, 't', 0)]
NECK = {'h': (0.40, 0.80), 's': (0.27, 0.86), 't': (0.05, 1.0)}                         # radius (of the foot) and height (of the whole) under the hat


def hat(F, x, y, z, r, h, seed, light=1.0):
    """a weathered cap stone: lumpy, wider than the neck, highest a little off its middle"""
    rng = np.random.default_rng(seed)
    u0, v0, u1, v1 = F.bark
    m = 10
    a = np.arange(m) * 2 * np.pi / m + rng.uniform(0, 0.6)
    lump = 1 + 0.16 * np.sin(2 * a + rng.uniform(0, 6)) + 0.10 * np.sin(3 * a + rng.uniform(0, 6)) + rng.uniform(-0.07, 0.07, m)
    tx, ty = rng.uniform(-0.20, 0.20, 2)
    V, UV, T = [], [], []
    for q, (k, t) in enumerate(((0.80, -0.12), (1.00, 0.08), (0.93, 0.46), (0.58, 0.84))):
        for j in range(m):
            k_ = k * lump[j] * (1 + rng.uniform(-0.11, 0.11)) * r
            px, py = k_ * math.cos(a[j]), k_ * math.sin(a[j])
            V.append((x + px, y + py, z + h * (t + rng.uniform(-0.09, 0.09)) + tx * px + ty * py))
            UV.append((u0 + (u1 - u0) * (0.5 + 0.45 * math.cos(a[j])), v0 + (v1 - v0) * (0.15 + 0.22 * q + 0.02 * seed % 0.2)))
    V.append((x + 0.12 * r, y + 0.05 * r, z + h))
    UV.append((u0 + 0.5 * (u1 - u0), v0 + 0.95 * (v1 - v0)))
    for q in range(3):
        for j in range(m):
            b, c = q * m + j, q * m + (j + 1) % m
            T += [(b, c, c + m), (b, c + m, b + m)]
    T += [(3 * m + j, 3 * m + (j + 1) % m, 4 * m) for j in range(m)]
    V, T = np.array(V), np.array(T)
    n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    N = np.zeros(V.shape)
    for k in range(3):
        np.add.at(N, T[:, k], n)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    low_ = T.ravel() < m                                                              # the underside
    V, UV, N = V[T.ravel()], np.array(UV)[T.ravel()], 0.35 * N[T.ravel()] + 0.65 * np.repeat(n, 3, 0)      # every face keeps an edge: stone, not dough
    s = 0.46 * (0.62 + 0.38 * N[:, 2]) + 1.00 * np.clip(N @ SUN, 0, None) * np.repeat(rng.uniform(0.88, 1.08, len(T)), 3)
    s = np.where(low_, 0.45 * s, s)
    c = np.clip(s[:, None] * np.array([1.04, 1.0, 0.95]) * light * 0.84, 0, 1)
    F.ms.append(mk.Mesh(V, np.arange(len(V)).reshape(-1, 3), UV, np.tile([0.0, 0.0, 1.0], (len(V), 1)), np.concatenate([c, np.ones((len(V), 1))], 1)))


def build(n=768):
    L = Land(n, 180, 251)
    X, Y = L.X, L.Y
    wx, wy = warp(X, Y, 5.0, 1 / 30.0, 3, 3)
    low = 3.2 + 1.4 * L.noise(26, 4, 3) + 0.4 * L.noise(6, 3, 4)
    # ---- the valley side behind: rounded folds with sharp creases that run towards the player
    back = sstep(4, 46, wy + 0.10 * wx + 8 * L.noise(34, 3, 1)) * sstep(84, 60, np.abs(wx) + 0.35 * np.abs(wy - 30))
    fold = np.abs(fbm(wx / 11.0 + 0.8 * L.noise(26, 2, 2), wy / 60.0, 1.0, 3, 21, gain=0.40)) ** 0.60
    fold2 = np.abs(fbm(wx / 4.6, wy / 26.0, 1.0, 2, 23)) ** 0.7
    H = low + 34 * back * (0.34 + 0.95 * fold) * (0.88 + 0.18 * fold2)
    hump = 8.0 * np.exp(-(np.hypot(wx - 36, (wy + 41) * 1.3) / 15.0) ** 2) + 7.0 * np.exp(-(np.hypot(wx + 60, (wy + 27)) / 13.0) ** 2) + 5.0 * np.exp(-(np.hypot(wx + 14, (wy + 52) * 1.4) / 12.0) ** 2)
    H = H + hump * (0.40 + 0.95 * fold)
    H, L.flow = erode(H, L.dx, 30000, 4, ero=0.16, dep=0.4)
    # ---- the castle: a crag of several towers with cones round its foot
    cx, cy = CASTLE
    vx = X + 1.7 * L.noise(9.0, 4, 41) + 0.6 * L.noise(3.0, 3, 42)
    vy = Y + 1.7 * L.noise(9.0, 4, 43) + 0.6 * L.noise(3.0, 3, 44)
    C_ = np.full(X.shape, -50.0)
    for j, (dx_, dy_, a, b, t, top) in enumerate(((0, 1, 12.0, 9.0, 10, 58), (-5, 3, 6.5, 6.0, 25, 66), (9, -3, 8.5, 7.0, 40, 49), (-11, -2, 8.0, 7.0, -20, 46), (2, -9, 9.5, 6.0, 0, 36), (17, 0, 6.5, 6.0, 0, 34), (-18, -1, 6.0, 5.5, 0, 28))):
        kr.block(L, C_, cx + dx_, cy + dy_, a, b, t, top, 700 + j, base=0.0, steep=(5.0, 13.0), tilt=0.32, zref=0.5, wx=vx, wy=vy)
    C_ = C_ - 3.2 * sstep(0.55, 0.90, L.ridges(8.5, 3, 45)) * sstep(8, 20, C_) + 1.2 * L.noise(4.0, 3, 46)
    castle = C_ > H + 0.5
    H = smax(H, C_, 3.0)
    ins = L.outline(86, 0.16, 1 / 34.0)
    L.H = H
    L.foot(ins, 23, top=4.5, low=-12, rise=1.6, curve=0.10)
    H = L.H
    # ---- the chimneys: slender above, flared below, with rills that run down
    kind, necks, tops, base, cap = np.zeros(X.shape), np.zeros(X.shape, bool), np.full(X.shape, 99.0), H.copy(), H.copy()
    hats = []
    for i, (x, y, r, h, k, win) in enumerate(CHIMNEYS):
        rn, hn = NECK[k]
        R = 1.7 * r
        w = (slice(int((90 - y - R) / L.dx), int((90 - y + R) / L.dx)), slice(int((x - R + 90) / L.dx), int((x + R + 90) / L.dx)))
        lean = (0.05 * h * math.sin(3.1 * i), 0.03 * h * math.cos(2.3 * i))
        z0 = kr.at(L, x, y) - 1.0
        zn = hn * h
        u, v = X[w] + 0.10 * r * L.noise(5.0, 3, 50)[w] * 2 - x, Y[w] + 0.10 * r * L.noise(5.0, 3, 51)[w] * 2 - y
        th = np.arctan2(v, u)
        rill = ridge(np.cos(th) * 1.5 + 9 * i, np.sin(th) * 1.5, 1.0, 3, 31 + i)
        d = np.hypot(u, v) / r * (1 + 0.16 * (rill - 0.45))
        f_ = np.clip((d - rn) / (1.42 - rn), 0, 1)
        z = zn * (1 - f_ ** (0.62 if k != 't' else 0.80))
        for _ in range(2):                                                                  # the axis leans: look the foot point up again
            g = np.clip(z / max(zn, 1), 0, 1) ** 1.4
            d = np.hypot(u - lean[0] * g, v - lean[1] * g) / r * (1 + 0.16 * (rill - 0.45))
            z = zn * (1 - np.clip((d - rn) / (1.42 - rn), 0, 1) ** (0.62 if k != 't' else 0.80))
        z = np.where(d < 1.42, z0 + z + (0.8 * L.noise(3.0, 3, 52)[w] if k == 't' else 0), -50)
        on = z > H[w] + 0.2
        kind[w] = np.where(on, {'h': 1, 's': 1, 't': 2}[k], kind[w])
        tops[w] = np.where(on, z0 + zn, tops[w])
        necks[w] |= on & (z > z0 + zn - 1.0)
        H[w] = smax(H[w], z, 1.6)
        if k != 't':
            rh = max(rn * r * (1.55 if k == 'h' else 1.50), 1.7)
            hats.append((x + lean[0], y + lean[1], z0 + zn - 0.3, rh, (0.20 if k == 'h' else 0.15) * h * 0.9, 80 + i))
            e = np.hypot(X[w] - x - lean[0], Y[w] - y - lean[1]) / rh
            cap[w] = np.maximum(cap[w], np.where(e < 1, z0 + zn + 0.16 * h * (1 - e ** 2.5), -50))
    cone = kind > 0.5
    L.H = H = H + 0.25 * L.noise(2.4, 3, 53) * (H - low > 3)
    L.D = np.maximum(cap - H, 0)                                                       # the hats throw shadows
    hollow = sstep(0.25, 1.5, L.blur(H, 1.7) - H)
    # ---- ground of the valley: pale soil, dry grass, vines and bushes
    N = normals(H, L.dx, 0.8)
    floor = tint(lerp('#dec199', '#bba874', 0.5 + 0.9 * L.noise(18, 4, 6)), 1 + 0.14 * L.photo('scrub', 32) + 0.12 * L.photo('pebble', 26))
    floor = lerp(floor, '#93805a', 0.60 * sstep(24, 7, ins))                                # towards the colours of the terrain
    green = sstep(0.0, 0.35, L.noise(15, 4, 8)) * sstep(6.5, 3.5, H - low) * sstep(4, 18, ins)
    tc, cov = L.trees(0.62 * green, 2.4, 0.95, 1.0, dark='#59652f', light='#9aa352')
    floor = lerp(floor, tc, 0.85 * cov)
    # ---- the tuff as the camera sees it
    light = dict(ambient=0.58, ao_strength=0.56, ao_radius=16, sun=(1.13, 1.0, 0.85), sky=(0.95, 0.98, 1.05))
    f = kr.Front(L, L.alpha > 0.994, light, wall=0.62, cap=1.32)

    def rock(P, nz, noise, isc, isk, hol, ph):
        z = P[..., 2]
        zb = z + 1.6 * noise(30, 1) + 0.05 * P[..., 0]
        c = ramp(np.clip(zb / 38.0, 0, 1), [(0.00, '#e2cda6'), (0.13, '#eedcbc'), (0.21, '#e2a184'), (0.29, '#f0cdb0'), (0.37, '#e6a88a'), (0.46, '#f6e7cb'), (0.55, '#e4b173'), (0.64, '#f4dfb8'), (0.74, '#e6ac8c'), (0.84, '#f7ecd4'), (1.0, '#eed3a6')])
        c = tint(c, 1 + 0.05 * np.sin(zb * 2.3 + 1.5 * noise(8, 2)))                                      # thin layers
        t = lerp('#fcf1d8', '#efd6aa', 0.5 + 0.9 * noise(9, 3))                                             # the cones are paler
        t = lerp(t, '#eab292', 0.60 * sstep(15, 6, z + 5 * noise(12, 4)))
        c = lerp(c, t, 0.85 * isc)
        k = lerp('#f7e5c0', '#e2c08c', 0.5 + 0.9 * noise(8, 5))
        k = lerp(k, '#fbf1da', 0.45 * sstep(0.05, 0.4, noise(6, 6)))
        c = lerp(c, k, 0.9 * isk)
        c = lerp(c, '#b08a62', 0.50 * hol)
        c = lerp(c, '#a08c74', 0.30 * sstep(0.10, 0.50, noise(3.6, 7, 0.12)) * np.maximum(isc, isk) * sstep(0.7, 0.4, nz))         # grey streaks that run down
        return tint(c, 1 + ph)
    isc, isk = L.blur(cone.astype(float), 0.4), L.blur((castle & ~cone).astype(float), 0.8)
    plan = lambda p, s, fl=1.0: fbm(X, Y, 1.0 / p, 4, 900 + s)
    onrock = sstep(1.2, 4.0, H - low + 1.0 * L.noise(8, 4, 7))
    plain = lerp(floor, rock(np.stack([X, Y, H], -1), N[..., 2], plan, isc, isk, hollow, 0.10 * L.photo('sand', 30) + 0.08 * L.photo('earth', 34)), onrock)
    noise = lambda p, s, fl=1.0: f.noise3(p, 4, 900 + s, 0, fl)
    z, nz = f.P[..., 2], f.N[..., 2]
    sc_, sk_ = f.see(isc), f.see(isk)
    pic = rock(f.P, nz, noise, sc_, sk_, f.see(hollow), 0.09 * f.photo('sand', 24) + 0.09 * f.photo('crag', 24))
    tz = f.see(tops)
    pic = lerp(pic, '#6b5644', 0.70 * sc_ * sstep(3.4, 0.4, tz - z) * (tz < 90) * (f.see((kind == 1).astype(float)) > 0.5))        # shade under the hats
    pic = lerp(f.see(floor), pic, f.see(onrock))
    # ---- windows and doors: dark arches with a lit sill, on faces that look at the player
    rng = np.random.default_rng(77)
    px, py = (f.x1 - f.x0) / f.tex, (f.s1 - f.s0) / f.tex
    ix = lambda x: int((x - f.x0) / px)
    ok = (f.N[..., 1] < -0.45) & (nz < 0.62)
    hole = np.zeros(z.shape)

    def windows(sel, m, wide, tall, gap):
        cand = np.argwhere(sel & ok)
        put = []
        for q in rng.permutation(len(cand))[:6000]:
            if len(put) >= m or not len(cand):
                break
            r_, c_ = cand[q]
            if any(abs(r_ - a) * py < gap[1] and abs(c_ - b) * px < gap[0] for a, b in put):
                continue
            put.append((r_, c_))
            w_, h_ = wide * rng.uniform(0.75, 1.3) / px / 2, tall * rng.uniform(0.75, 1.3) * f.co / py / 2
            i0, j0 = np.mgrid[0:f.tex, 0:f.tex][:, max(r_ - 9, 0):r_ + 10, max(c_ - 9, 0):c_ + 10]
            u_, v_ = np.abs(j0 - c_) / w_, (i0 - r_) / h_
            arch = -1 + 0.65 * np.clip(u_, 0, 1) ** 2.2
            win_ = sstep(1.25, 0.85, u_) * sstep(1.2, 0.85, v_) * sstep(arch - 0.25, arch + 0.15, v_)
            s_ = hole[max(r_ - 9, 0):r_ + 10, max(c_ - 9, 0):c_ + 10]
            np.maximum(s_, win_, out=s_)
    h_ = z - f.see(low)
    windows((sk_ > 0.85) & (h_ > 7) & (z < 57) & (f.noise3(10, 3, 60) > -0.16), 58, 1.7, 2.6, (2.5, 2.4))
    windows((sk_ > 0.85) & (h_ > 5) & (z < 26), 8, 2.6, 3.6, (4.5, 4.0))
    for i, (x, y, r, h, k, win) in enumerate(CHIMNEYS):
        if win:
            near = (np.hypot(f.P[..., 0] - x, f.P[..., 1] - y) < 1.05 * r) & (sc_ > 0.8)
            windows(near & (z > kr.at(L, x, y - 1.2 * r) + 4) & (z < 0.62 * h), win, 1.5, 2.3, (2.6, 2.6))
    pic = lerp(pic, '#fff3d8', 0.55 * np.clip(np.roll(hole, 1, 0) - hole, 0, 1))
    pic = lerp(pic, '#2f231b', 0.92 * hole)
    f.paint(pic, sharpen=0.45)
    # ---- hats, poplars and bushes
    F = trees_v2.Foliage(NAME, ['leafy', 'acacia'], seed=61, bark='#8d7a64', palettes={0: ('#35491f', '#93a654', '#5a4a36')})
    strip = F.img[:, 224:, :3]
    q = np.mgrid[0:strip.shape[0], 0:strip.shape[1]] / 32.0
    b_ = 0.5 + 0.55 * fbm(q[1], q[0], 1.6, 5, 71) + 0.25 * fbm(q[1], q[0], 5.0, 3, 72)
    strip[:] = lerp('#54473c', '#b5a28e', np.clip(b_, 0, 1))
    for x, y, z_, r, h, s in hats:
        hat(F, x, y, z_, r, h, s)
    spots, tries = [], 0
    while len(spots) < 22 and tries < 30000:
        tries += 1
        x, y = rng.uniform(-74, 74), rng.uniform(-72, 8)
        i, j = int((90 - y) / L.dx), int((x + 90) / L.dx)
        if ins[i, j] < 13 or H[i, j] - low[i, j] > 2.5 or rng.random() > 0.15 + green[i, j] or any(math.hypot(x - o[0], y - o[1]) < 6 for o in spots):
            continue
        spots.append((x, y))
        F.leafy(x, y, kr.at(L, x, y), rng.uniform(5.0, 8.0), rng.uniform(1.7, 2.6), layers=3, which=int(rng.integers(0, 2)), start=0.35, tone=1.15)
    with kr.rims(L, [necks, cone & (H - low > 3)], step=3.2):
        parts, tex = L.finish(NAME, plain, nvert=2350, fit_sigma=0.35, vweight=1 + 0.7 * cone + 0.5 * castle)
    f.finish(parts, tex, NAME)
    F.finish(parts, tex)
    return parts, tex


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
