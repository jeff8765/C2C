# -*- coding: utf-8 -*-
"""Red coral: big deep-red fans with thick blunt branches and light tips grow out of a pale reef that just breaks the surface;
turquoise water round it, more coral and a few bright fish seen in the water."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import k_reef as kr       # noqa: E402
import k_sea as ks        # noqa: E402
import nifkit             # noqa: E402,F401

NAME = 'hz_bn_red_coral'
TERRAINS = ['coast_tropical', 'coast', 'coast_polar']
Z = kr.Z
# x, y, size, thickness at the foot, forks, turn, lean back, colour, seed
FANS = [(-10, 5, 53, 3.7, 4, -6, 24, 0, 3), (30, 15, 41, 3.1, 4, 14, 24, 1, 6), (-34, -19, 25, 2.1, 3, 10, 16, 2, 7), (16, -14, 24, 2.0, 3, -12, 16, 0, 9),
        (43, -9, 20, 1.8, 3, 8, 16, 2, 1), (-46, 13, 22, 1.9, 3, 14, 18, 1, 3), (-8, -26, 14, 1.6, 2, 0, 12, 1, 4), (30, -25, 12, 1.5, 2, 10, 12, 1, 7)]
HUE = [(1.0, 1.0, 1.0), (0.90, 0.75, 1.20), (1.03, 1.60, 0.90)]
SHARE = [0.17, 0.25, 0.22, 0.20, 0.16]


def grow(seed, size, r0, forks, spread=34.0):
    """A coral in its own plane (sideways, up): list of (5 points, radius at both ends, length so far, is it a tip). A new branch is
    the one of many tries that keeps farthest from all others, so the gaps stay open."""
    rng = np.random.default_rng(seed)
    gap, thin = max(0.032 * size, 0.6), 0.0145 * size + 0.70
    out, todo, placed = [], [(np.zeros(2), 90.0 + rng.normal(0, 5), r0, 0, -1, 0.0, 1.0)], np.zeros((0, 4))
    while todo:
        p, ang, r, lev, par, s0, short = todo.pop(0)
        ln = size * SHARE[lev] * rng.uniform(0.82, 1.20) * short
        best, path = -1e9, None
        for _ in range(24):
            a0 = ang + rng.normal(0, 8)
            a1 = a0 + rng.normal(0, 20)
            a1 += np.clip(90 - a1, -60, 60) * 0.15
            th = np.radians(np.linspace(a0, a1, 4))
            q = np.r_[[p], p + np.cumsum(np.c_[np.cos(th), np.sin(th)] * ln / 4.0, 0)]
            far = placed[(placed[:, 2] != par) & (np.hypot(placed[:, 0] - p[0], placed[:, 1] - p[1]) > 0.62 * ln)]
            d = (np.hypot(*(q[2:, None] - far[None, :, :2]).transpose(2, 0, 1)) - far[None, :, 3]).min() if len(far) else 99.0
            score = min(d, 3.0 * gap + 2 * r) - 3.0 * max(0.0, 0.20 * size - q[-1, 1]) * min(lev, 1) + 0.7 * rng.random()
            if score > best:
                best, path, clear = score, q, d
        if lev and clear < gap + 0.9 * r:
            continue
        r1 = max(0.86 * r, thin)
        k = len(out)
        out.append([path, r, r1, s0, True])
        if par >= 0:
            out[par][4] = False
        placed = np.r_[placed, np.c_[path[1:], np.full(4, k), np.full(4, r1)]]
        if lev < forks and short > 0.9:
            e = math.degrees(math.atan2(*(path[-1] - path[-2])[::-1]))
            w = spread * rng.uniform(0.78, 1.22)
            todo += [(path[-1], e - w, r1, lev + 1, k, s0 + ln, 1.0), (path[-1], e + spread * rng.uniform(0.78, 1.22), r1, lev + 1, k, s0 + ln, 1.0)]
            if lev and rng.random() < 0.45:                                    # a blunt knob on the side
                todo.append((path[2], e + rng.choice([-1, 1]) * rng.uniform(55, 75), 0.88 * r1, lev + 1, k, s0 + 0.5 * ln, 0.55))
    return out


def fan(B, x, y, size, r0, forks, turn, lean, hue, seed):
    t, e = math.radians(turn), math.radians(lean)
    E, back = np.array([math.cos(t), math.sin(t), 0]), np.array([-math.sin(t), math.cos(t), 0])
    U = np.array([0, 0, math.cos(e)]) + back * math.sin(e)
    W = np.cross(E, U)
    for path, r, r1, s0, tip in grow(seed, size, r0, forks):
        q = path[[0, 4]] if tip and size < 30 else path[[0, 2, 4]]
        a, b = q[:, 0], q[:, 1]
        c = 0.42 * a * a / size + 0.05 * size * fbm(a / size * 2.2, b / size * 2.2, 1.0, 2, seed)            # a shallow bowl, open towards the camera
        P = np.array([x, y, Z - 1.0]) + a[:, None] * E + b[:, None] * U + c[:, None] * W
        s = (s0 + np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]) / size
        col = ramp(s, [(0.0, '#8c0a18'), (0.35, '#c61422'), (0.75, '#e82f31'), (1.0, '#fa584c')]) * np.array(HUE[hue])
        if tip:
            col[-1] = lerp(col[-1], '#ffcdbd', 0.85)
        P[0] -= (P[1] - P[0]) / np.linalg.norm(P[1] - P[0]) * 0.5 * r
        B.tube(P, np.linspace(r, r1, len(q)), np.clip(col, 0, 1) * 1.2, cap=tip, u0=0.13 * (len(B.V) % 7), blunt=0.80,
               across=5 if size > 40 and s0 < 0.5 * size and not tip else 3)


def skin(n=256):
    y, x = np.mgrid[0:n, 0:n].astype(float) * 40.0 / n
    f1, f2, k = cells(x, y, 1 / 1.25, 5, 0.9)
    a = 0.93 + 0.08 * fbm(x, y, 1 / 6.0, 4, 3) - 0.13 * sstep(0.10, 0.0, f2 - f1) + 0.12 * sstep(0.34, 0.12, f1)
    return tint(np.ones((n, n, 3)), np.clip(a, 0, 1))


def fish(x, y, ang, s):
    a = np.linspace(0, math.pi, 9)
    body = np.r_[np.c_[-np.cos(a), 0.40 * np.sin(a) ** 0.8], np.c_[np.cos(a), -0.40 * np.sin(a) ** 0.8]]
    tail = np.array([(-0.80, 0.0), (-1.55, 0.50), (-1.35, 0.0), (-1.55, -0.50)])
    c, d = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    M = np.array([[c, d], [-d, c]]) * s
    return [body @ M + (x, y), tail @ M + (x, y)], [np.array([(0.05, -0.4), (0.30, -0.36), (0.30, 0.36), (0.05, 0.4)]) @ M + (x, y)]


def build(n=768):
    L = kr.plain(n, 134, 27)
    X, Y, dx = L.X, L.Y, L.dx
    a = np.arctan2(Y + 1, X)
    ins = (1 + 0.16 * fbm(np.cos(a) * 1.5, np.sin(a) * 1.5, 1.0, 4, 2) - np.hypot(X / 67.0, (Y + 1) / 52.0)) * 52 + 3.0 * L.noise(9, 4, 1)
    # ---- the reef: knobs of dead coral rock that just break the surface
    M = 1 + 0.30 * L.noise(24, 4, 2) - np.hypot((X + 1) / 51.0, (Y - 1) / 25.0)
    f1, f2, k = cells(X + 1.5 * L.noise(8, 3, 3), Y + 1.5 * L.noise(8, 3, 4), 1 / 9.5, 5, 0.9)
    g1, g2, _ = cells(X, Y, 1 / 3.4, 6, 0.9)
    knob = np.sqrt(np.clip(1 - (f1 / 0.80) ** 2, 0, 1)) * (0.45 + 0.55 * k)
    rise = sstep(-0.05, 0.40, M) * (2.5 + 3.4 * knob) + 0.9 * (1 - g1) * knob + 1.3 * L.noise(5, 4, 7) + 2.4 * L.noise(15, 3, 19) - 3.0
    L.H = np.maximum(Z, Z + rise)
    dry = ndi.gaussian_filter((rise > 0.15).astype(float), 0.8 / dx) > 0.5
    L.H = np.where(dry, L.H, Z)
    B = kr.Bodies()
    for f in FANS:
        fan(B, *f)
    B.light(deep=1.15)
    # ---- the bottom under the water
    off = ndi.distance_transform_edt(~dry) * dx
    depth = np.clip((off - 1.0) / 34.0, 0, 1) ** 0.85 + 0.10 * L.noise(12, 4, 8)
    sand = tint(lerp('#d8d2b0', '#f1ead0', np.clip(0.5 + L.noise(10, 4, 9), 0, 1)), 1 + 0.10 * L.photo('sand', 24))
    c1, c2, cid = cells(X + 1.2 * L.noise(6, 3, 10), Y + 1.2 * L.noise(6, 3, 11), 1 / 6.2, 12, 0.95)
    heads = ramp(cid, [(0.0, '#8d8f58'), (0.35, '#c9a47c'), (0.6, '#c08a84'), (0.8, '#7f9670'), (1.0, '#d9c896')])
    bottom = lerp(sand, tint(heads, 0.85 + 0.3 * L.photo('pebble', 22)), 0.85 * sstep(0.62, 0.45, c1) * sstep(0.35, 0.62, np.mod(cid * 7.7, 1)))
    red, dark = [], []
    for i, (x, y, s, t, seed) in enumerate([(-50, -12, 19, 20, 31), (-31, -28, 17, -15, 32), (14, -37, 16, 10, 33), (47, -20, 18, -20, 34), (55, 7, 15, 5, 35), (-27, 30, 15, 10, 36), (6, 35, 14, -10, 37), (-55, 8, 13, 0, 38)]):
        u, v = np.array([math.cos(math.radians(t)), math.sin(math.radians(t))]), np.array([-math.sin(math.radians(t)), math.cos(math.radians(t))])
        for path, r, r1, s0, tip in grow(seed, 1.15 * s, 1.35, 3):
            q = np.array([x, y]) + path[:, :1] * u + path[:, 1:] * v * 0.80
            d = np.gradient(q, axis=0)
            d = np.c_[-d[:, 1], d[:, 0]] / np.linalg.norm(d, axis=1, keepdims=True) * 0.95 * np.linspace(r, r1, len(q))[:, None]
            red.append(np.r_[q + d, (q - d)[::-1]])
            dark.append(red[-1] + (-1.8, 1.4))
    under, gloom = kr.paint(L, red, 3, 0.18), kr.paint(L, dark, 3, 0.6)
    bottom = lerp(bottom, bottom * np.array([0.45, 0.55, 0.6]), gloom)
    sea = kr.shallows(L, depth, bottom, seed=3)
    sea = lerp(sea, tint(np.broadcast_to(C('#b4394a'), sea.shape), 1 + 0.5 * (L.blur(under, 0.7) - 0.6) + 0.3 * L.noise(3, 3, 13)), 0.78 * under * sstep(1.25, 0.6, depth))
    # ---- fish
    body, belt, shade = [], [], []
    for x, y, t, s in [(-23, -33, 14, 2.7), (-16, -36.5, -4, 2.3), (-29, -38, 24, 2.2), (12, -36, 168, 2.6), (19, -38.5, 186, 2.2), (7, -40.5, 158, 2.2), (51, -21, 200, 2.3), (56, -17, 205, 2.0)]:
        b, s2 = fish(x, y, t, s)
        body += b
        belt += s2
        shade += [p + (-1.8, 1.2) for p in b]
    sea = lerp(sea, sea * np.array([0.45, 0.6, 0.7]), 0.7 * kr.paint(L, shade, 3, 0.5))
    fishy = kr.paint(L, body, 4, 0.22)
    sea = lerp(sea, lerp('#e07a1c', '#ffd34a', np.clip(0.45 + 2.6 * (L.blur(fishy, 0.8) - 0.55), 0, 1)), 0.90 * fishy)
    sea = lerp(sea, '#fff4d8', 0.55 * kr.paint(L, belt, 4, 0.25))
    # ---- what stands above shows in the water
    mc, ma = B.mirror(L)
    sea = lerp(sea, sea * 0.45 + mc * 0.45, 0.42 * L.blur(ma, 0.5) * np.clip(1 + 0.5 * fbm(X * 0.6, Y * 2.0, 1 / 2.6, 3, 14), 0, 1.4))
    sh = B.shadow(L)
    sea = sea * (1 - 0.42 * sh)[..., None]
    fo = kr.foam(L, dry, 0.9, 1)
    sea = lerp(sea, '#f6fffc', 0.92 * fo)
    # ---- the rock itself
    polyp = sstep(0.42, 0.10, cells(X, Y, 1 / 1.5, 21, 0.8)[0])
    rock = tint(lerp('#eddcb4', '#fffaea', np.clip(0.5 + 0.9 * L.noise(6, 5, 15) + 0.5 * (k - 0.5), 0, 1)), 0.93 + 0.12 * L.photo('crackle', 18) + 0.16 * polyp)
    rock = lerp(rock, tint('#d9908a', 0.92 + 0.2 * polyp), 0.55 * sstep(0.05, 0.30, L.noise(9, 4, 17)))                           # pink crust
    rock = lerp(rock, '#93a052', 0.40 * sstep(0.10, 0.35, L.noise(7, 4, 18)))
    rock = lerp(rock, rock * np.array([0.60, 0.66, 0.60]), sstep(1.3, 0.3, rise))                                                   # wet
    rock = rock * (1 - 0.50 * sh)[..., None] * (1 - 0.35 * B.contact(L))[..., None]
    col = np.where(dry[..., None], rock, sea)
    L.alpha = np.maximum(np.maximum(sstep(0, 17, ins), dry * 1.0), 0.9 * fishy)
    parts, tex = L.finish(NAME, col, nvert=230, vweight=1 + 1.5 * dry, ambient=0.70, ao_strength=0.4, ao_radius=9, sharpen=0.45, fit_sigma=0.5)
    parts.append(B.part('coral', NAME + '_b.dds', emissive=(0.09, 0.015, 0.02)))
    tex[NAME + '_b.dds'] = (skin(), 'dxt1')
    return ks.lift(parts, tex, n, TERRAINS[0])


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
