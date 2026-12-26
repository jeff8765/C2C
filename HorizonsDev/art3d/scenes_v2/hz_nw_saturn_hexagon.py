# -*- coding: utf-8 -*-
"""Saturn's Hexagon (Cassini): the six-sided jet stream round the north pole, nested gold, cream and blue-grey bands, a dark eye with spiral clouds."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import k_water as kw      # noqa: E402

NAME = 'hz_nw_saturn_hexagon'
TERRAINS = ['saturn']
BOX = (-90.0, 90.0, -90.0, 90.0)
R = 66.0                                             # corner radius of the jet's middle line
NORMAL = np.radians([30.0, 90.0, 150.0])             # corners point east and west, flat sides north and south


def hexagon(X, Y, k):
    """1 on the hexagon, corners rounded: large k = sharp corners (a p-norm over the three directions)."""
    q = np.stack([np.abs(X * math.cos(a) + Y * math.sin(a)) for a in NORMAL], 0) / (R * math.cos(math.radians(30)))
    return (q ** k).sum(0) ** (1.0 / k)


def texture(n=1024):
    X, Y = kw.box_grid(n, BOX)
    dx = (BOX[1] - BOX[0]) / n
    r, th = np.hypot(X, Y) / R, np.arctan2(Y, X)
    # the rings change from round (pole) through hexagonal (jet) to round again (outside)
    h = hexagon(X, Y, 20.0)
    big = fbm(X, Y, 1 / 46.0, 3, 1)
    hexy = sstep(0.22, 0.72, h) * sstep(1.75, 1.10, h)
    q = r * 1.045 * (1 - hexy) + h * hexy + 0.010 * big
    # streaks: noise drawn out along the rings, wound up a little (the inner rings are ahead)
    def ring(k, m, o, seed, twist=0.0, wob=0.0):
        a = th + twist * np.log(np.maximum(q, 0.03))
        z = q * m + wob * big
        return fbm3(np.stack([np.cos(a) * k, np.sin(a) * k, z], -1), 1.0, o, seed)
    s1 = ring(2.2, 15.0, 4, 3, 1.2)
    s2 = ring(5.0, 42.0, 4, 4, 1.6, 0.4)
    s3 = ring(11.0, 90.0, 3, 5, 2.2, 0.8)
    s = 0.60 * s1 + 0.45 * s2 + 0.30 * s3
    z = np.clip(0.5 + s, 0, 1)
    # ---- colours from the pole outwards
    base = ramp(np.clip(q + 0.030 * s1 + 0.012 * s2, 0, 1.6),
                [(0.00, '#3d4a52'), (0.10, '#5b6a70'), (0.17, '#8d8a72'), (0.25, '#b79a62'), (0.33, '#8f9a92'), (0.42, '#6d8791'), (0.50, '#8fa09a'), (0.57, '#c4ac74'),
                 (0.66, '#d8bf86'), (0.72, '#a9a184'), (0.80, '#7f8f8e'), (0.855, '#a08e62'), (0.90, '#8f773f'), (0.94, '#dcc68d'), (0.985, '#f8eabf'), (1.03, '#efd896'),
                 (1.075, '#c09a4a'), (1.11, '#a98238'), (1.17, '#d6b059'), (1.25, '#e9cb72'), (1.33, '#cfa74c'), (1.44, '#f0d568'), (1.6, '#f8e55e')])
    col = tint(base, 1 + 0.55 * s + 0.16 * sstep(0.88, 0.98, q) * sstep(1.12, 1.02, q) * fbm3(np.stack([np.cos(th) * 1.6, np.sin(th) * 1.6, 0 * q], -1), 1.0, 3, 12))
    col = lerp(col, '#fff3cf', 0.55 * sstep(0.22, 0.60, s2 + 0.4 * s3) * sstep(1.25, 0.9, q))                       # bright cirrus threads
    # small round storms carried along inside the jet
    rng = np.random.default_rng(8)
    for k in range(6):
        a, rr = rng.random() * 6.283, 0.55 + 0.33 * rng.random()
        c = rr * R * np.array([math.cos(a), math.sin(a)])
        w = 1.5 + 1.8 * rng.random()
        d = np.hypot((X - c[0]) * math.cos(a) + (Y - c[1]) * math.sin(a), 0.55 * (-(X - c[0]) * math.sin(a) + (Y - c[1]) * math.cos(a))) / w
        col = lerp(col, '#f8efd2', 0.80 * sstep(1.15, 0.4, d))
        col = lerp(col, '#5f6a62', 0.25 * np.exp(-((d - 1.35) / 0.35) ** 2))
    # ---- the eye: a dark well in a bright wound collar
    rv = np.hypot(X, Y) / 17.0
    a = th + 3.0 * np.log(np.maximum(rv, 0.04))
    wind = fbm3(np.stack([np.cos(a) * 1.9, np.sin(a) * 1.9, rv * 1.4], -1), 1.0, 5, 9)
    arm = 0.5 + 0.5 * np.cos(2 * a + 3.0 * wind)
    vort = ramp(np.clip(0.30 + 0.55 * arm + 0.8 * wind, 0, 1), [(0.0, '#39443f'), (0.35, '#73725a'), (0.65, '#c0a873'), (1.0, '#fdf2d4')])
    vort = lerp(vort, '#1c211f', sstep(0.46, 0.20, rv + 0.12 * wind))
    vort = lerp(vort, '#fff4d8', 0.55 * np.exp(-((rv - 0.56 - 0.1 * wind) / 0.13) ** 2))
    col = lerp(col, vort, sstep(1.45, 0.85, rv + 0.25 * wind))
    # ---- relief: the jet is a wall of cloud, the inside lies lower, light from the south-east
    lum = col @ np.array([0.35, 0.5, 0.15])
    H = 2.4 * kw.blur(lum, n / 600.0) + 1.5 * kw.blur(sstep(0.86, 0.99, q) * sstep(1.16, 1.0, q), n / 160.0) + 3.0 * sstep(0.10, 0.55, q) - 2.5 * sstep(0.5, 0.15, rv)
    col = tint(col, kw.relief(H, dx, 0.34))
    col = np.clip(col + 0.5 * (col - kw.blur(col, n / 420.0)), 0, 1)
    # ---- the golden bands outside run out into the lemon clouds
    a = sstep(1.36, 1.10, r + 0.10 * s1 + 0.05 * big) * (0.85 + 0.15 * sstep(1.2, 1.1, q))
    a = np.maximum(a, sstep(1.12, 1.08, q)) * sstep(1.355, 1.30, np.maximum(np.abs(X), np.abs(Y)) / R)
    return kw.rgba(col, a)


def build(n=768):
    img = resize(texture(n * 4 // 3), 512)
    return [kw.decal('hexagon', NAME + '.dds', img, BOX, 26, 26, 3.0, 'blend', emissive=(0.05, 0.05, 0.05))], {NAME + '.dds': (img, 'dxt5')}


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
