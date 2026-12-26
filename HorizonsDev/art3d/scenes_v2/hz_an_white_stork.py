# -*- coding: utf-8 -*-
"""The white stork soaring, as people see it arrive in spring: broad white wings with black flight feathers, the outer ones
spread like fingers; long neck and long straight red bill in front, red legs trailing behind the short white tail.
(The first version was a white flamingo with the flamingo's bent bill.)  Static model in the node tree of the old one, same
height above the ground.

    python scenes_v2/hz_an_white_stork.py [pic=OUT.png]      -> out_v2/hz_an_white_stork/
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import animal_v2 as an               # noqa: E402
import meshkit as mk                 # noqa: E402
import statue                        # noqa: E402
import texkit as tk                  # noqa: E402
from sculpt import C as col          # noqa: E402

KEY = 'white_stork'
Z = 44.0                                                    # height of the body above the ground
WHITE, RED, DARK = '#f6f4ee', '#d8341c', '#1d1c20'
WING, FINGER, TAIL = 0.75, 0.5, 0.25                        # tags in the 4th channel of the vertex colour
HAND = 0.76                                                 # part of the half span where the fingers begin
SPAN, ROOT = 63.0, 4.2


def lead(t):
    return np.interp(t, [0, 0.12, 0.42, 0.62, 0.80, 1.0], [-7.5, -9.0, -13.2, -12.2, -9.2, -5.5])


def trail(t):
    return np.interp(t, [0, 0.10, 0.45, 0.70, 0.80], [8.5, 10.6, 9.4, 7.2, 4.5])


def rise(t):
    return 1.2 + 6.5 * np.sin(np.clip(t / 0.62, 0, 1) * math.pi / 2) + 5.0 * np.clip(t - 0.55, 0, 1) ** 1.5


def wing(s):
    """one wing: s = -1 / +1"""
    n = 33
    t = np.linspace(0, HAND, n)
    u = np.array([0, 0.07, 0.24, 0.55, 1.0])
    camber = np.array([-0.2, 0.90, 1.45, 1.05, 0.0])
    g = np.zeros((n, len(u), 3))
    c = np.zeros((n, len(u), 3))
    for i, a in enumerate(t):
        le, te = float(lead(a)), float(trail(a))
        te += 0.75 if i % 2 else -0.35                      # the tips of the flight feathers
        thick = 1.0 - 0.62 * a / HAND
        x = ROOT + (SPAN - ROOT) * a
        g[i, :, 0] = s * (x + 0.10 * (u * (te - le)) * a)
        g[i, :, 1] = le + u * (te - le)
        g[i, :, 2] = Z + float(rise(a)) + camber * thick * 1.25 - 0.10 * a * u * (te - le)
        c[i, :, 0], c[i, :, 1], c[i, :, 2] = a, u, 0.5 + 0.5 * s
    out = [an.sheet(g, c, WING)]
    # shoulder: the wing grows out of the body
    ang = np.radians([-9, 2, 13, 25, 38, 53])
    ln = np.array([17.5, 19.0, 19.0, 17.8, 15.8, 13.0])
    y0, y1 = float(lead(HAND)) + 0.6, float(trail(HAND)) - 1.0
    x0 = ROOT + (SPAN - ROOT) * HAND
    for k in range(6):
        w = k / 5.0
        b = np.array([x0 - 1.6, y0 + (y1 - y0) * w ** 1.05, Z + float(rise(HAND)) + 0.25 - 0.06 * w * (y1 - y0) + 0.10 * k])
        d = np.array([math.cos(ang[k]), math.sin(ang[k]), 0.0])
        e = np.array([-d[1], d[0], 0.0])
        q = np.array([0, 0.40, 0.78, 1.0])
        wd = np.array([1.55, 1.55, 1.15, 0.22])
        lift = 5.2 * q ** 1.9 * (1.0 - 0.10 * k)
        mid = b + q[:, None] * ln[k] * d + np.stack([0 * q, 0 * q, lift], 1)
        g = np.stack([mid - wd[:, None] * e, mid + np.array([0, 0, 0.22]), mid + wd[:, None] * e], 1)
        g[..., 0] *= s
        cc = np.zeros(g.shape)
        cc[..., 0] = q[:, None]
        cc[..., 1] = np.array([0, 0.5, 1.0])
        cc[..., 2] = k / 5.0
        out.append(an.sheet(g, cc, FINGER))
    return out


def tail():
    a = np.radians(np.linspace(-24, 24, 13))
    r = np.array([0.0, 4.5, 9.0, 11.6])
    g = np.zeros((len(a), len(r), 3))
    for i, q in enumerate(a):
        rr = r * np.array([1, 1, 1, 1.0 + (0.05 if i % 2 else -0.02)])
        g[i, :, 0], g[i, :, 1] = np.sin(q) * (rr + 4.0), 11.5 + np.cos(q) * (rr + 1.0)
        g[i, :, 2] = Z + 0.8 - 0.05 * rr
    c = np.zeros(g.shape)
    c[..., 0], c[..., 1] = np.linspace(0, 1, len(a))[:, None], r / r[-1]
    return an.sheet(g, c, TAIL)


def body():
    S = statue.Solid()
    S.ball((0, -1.5, Z), (6.4, 14.5, 5.8), WHITE)
    S.ball((0, -9.0, Z + 0.2), (5.4, 8.0, 5.3), WHITE)
    S.limb((0, 7, Z + 0.4), (0, 17.0, Z + 0.7), 4.0, 1.7, WHITE)
    for s in (-1, 1):
        S.ball((s * 4.6, -2.0, Z + 1.6), (4.0, 7.4, 2.5), WHITE)                                    # shoulders
    S.path([(0, -13.0, Z + 0.4), (0, -17.0, Z + 1.0), (0, -32.0, Z + 2.5)], [4.3, 3.1, 2.25], WHITE)
    S.ball((0, -33.4, Z + 2.7), (2.45, 3.6, 2.5), WHITE)
    return S.mesh(1.55, blend=2.2, ao=0.45, reach=5.0, soft=0.4)


def build():
    parts = [body()]
    for s in (-1, 1):
        parts += wing(s)
        parts.append(an.tube([(s * 2.2, 12.0, Z - 2.6), (s * 2.1, 22.0, Z - 2.4), (s * 2.0, 33.0, Z - 2.0)], [1.5, 0.95, 0.85], RED, 7))
        for a in (-18, 0, 18):
            q = math.radians(a)
            parts.append(an.tube([(s * 2.0, 32.6, Z - 2.0), (s * 2.0 + 4.6 * math.sin(q), 32.6 + 4.6 * math.cos(q), Z - 2.3)], [0.62, 0.30], RED, 5))
        parts.append(an.tube([(s * 2.15, -34.6, Z + 3.3), (s * 2.32, -34.9, Z + 3.3)], [0.62, 0.45], DARK, 6))        # eye
    parts.append(tail())
    parts.append(an.tube([(0, -35.6, Z + 2.5), (0, -41.0, Z + 2.2), (0, -46.0, Z + 1.8), (0, -51.5, Z + 1.2)], [1.75, 1.35, 0.92, 0.30], RED, 8, flat=0.95))
    return parts


def skin(P, N, Cc):
    tag, a, u = Cc[:, 3], Cc[:, 0], Cc[:, 1]
    white, black = np.array(col(WHITE)), np.array(col('#1b1b20'))
    out = Cc[:, :3].copy()
    fine = tk.fbm(P / np.array([1.0, 3.0, 1.0]), 1 / 0.9, 2, 3)
    b = tag > 0.9
    out[b] *= (0.965 + 0.07 * fine[b])[:, None]
    # wings: coverts in rows, black flight feathers
    w = np.abs(tag - WING) < 0.1
    aw, uw = a[w] / HAND, u[w]
    n = 16.0                                                                                       # flight feathers to the wrist
    edge = np.interp(aw, [0, 0.10, 0.45, 0.72, 0.88, 1.0], [0.62, 0.50, 0.47, 0.38, 0.18, 0.06])
    q = (aw * n) % 1.0
    scal = 0.045 * np.sin(np.pi * q)
    fl = an.C.smooth(edge - 0.012 + scal, edge + 0.018 + scal, uw)
    rows = 0.5 + 0.5 * np.cos((uw / np.maximum(edge, 0.05) * 3.0 + 0.10 * np.sin(aw * n * 2 * np.pi)) * 2 * np.pi)
    c = white * (0.93 + 0.07 * rows)[:, None] * (0.965 + 0.07 * fine[w])[:, None]
    vane = np.abs(q - 0.5) * 2                                                                     # 1 between two feathers
    k = black * (1.15 + 0.9 * an.C.smooth(0.55, 0.0, vane) * an.C.smooth(edge, 1.0, uw))[:, None]
    k = k * (1 - 0.55 * an.C.smooth(0.80, 1.0, vane))[:, None]
    c = c * (1 - fl[:, None]) + k * fl[:, None]
    c *= (1 - 0.20 * an.C.smooth(0.16, 0.0, aw))[:, None]                                          # shade where the wing leaves the body
    out[w] = c
    f = np.abs(tag - FINGER) < 0.1
    v = np.abs(u[f] - 0.5) * 2
    out[f] = black * (1.0 + 0.9 * an.C.smooth(0.30, 0.0, v) + 0.35 * v)[:, None]
    t = np.abs(tag - TAIL) < 0.1
    v = np.abs((a[t] * 6) % 1.0 - 0.5) * 2
    out[t] = white * (0.97 - 0.13 * an.C.smooth(0.75, 1.0, v) - 0.10 * an.C.smooth(0.5, 0.0, u[t]))[:, None]
    # bill and legs: lighter ridge above, darker below, dark skin round the eye
    r = b & (Cc[:, 0] > 0.55) & (Cc[:, 1] < 0.45)
    out[r] *= (0.86 + 0.22 * (N[r, 2] * 0.5 + 0.5))[:, None]
    eye = np.exp(-(((P[:, 1] + 35.0) / 1.5) ** 2 + ((P[:, 2] - Z - 3.0) / 0.8) ** 2)) * b * (np.abs(P[:, 0]) > 0.8)
    out = out * (1 - 0.85 * eye[:, None]) + black * 0.85 * eye[:, None]
    return np.clip(out, 0, 1)


if __name__ == '__main__':
    d = os.path.join(an.OUT, 'hz_an_' + KEY)
    m, img = an.finish(build(), 512, skin)
    print(an.save_textures(KEY, {'hz_white_stork.dds': (img, 'dxt1')}))
    print(an.rebuild(an.first(KEY, 'hz_white_stork.nif'), os.path.join(d, 'hz_white_stork.nif'), m, 'hz_white_stork.dds'))
    print(an.check(d))
    pic = [a[4:] for a in sys.argv[1:] if a.startswith('pic=')]
    if pic:
        an.pictures([(os.path.join(d, 'hz_white_stork.nif'), 'new'), (an.first(KEY, 'hz_white_stork.nif'), 'before')], pic[0], 'grassland', 0.7,
                    views=((0, 48), (90, 15), (30, 42), (200, 50)))
