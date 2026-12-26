# -*- coding: utf-8 -*-
"""The elephant seal: a bull rearing up on the beach with his trunk hanging over the open mouth, folds of fat on neck and
flanks, a scarred chest shield; beside him a cow a third of his weight.  (The first version was a sea lion with a pointed
snout.)  Static model in the node tree of the old one, the length of the old one.

    python scenes_v2/hz_an_elephant_seal.py [pic=OUT.png]      -> out_v2/hz_an_elephant_seal/
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import animal_v2 as an               # noqa: E402
import statue                        # noqa: E402
import texkit as tk                  # noqa: E402
from sculpt import C as col          # noqa: E402

KEY = 'elephant_seal'
HIDE, BELLY, SHIELD, NOSE = '#9a8672', '#bba489', '#b08670', '#b08c78'
PINK, IVORY, EYE = '#c4605a', '#efe6cc', '#17120f'
BULL, COW = 1.0, 0.5


def bull():
    S = statue.Solid()
    S.ball((0, 4.2, 3.5), (4.7, 7.6, 3.7), HIDE)                                          # the great body
    S.ball((0, -0.6, 4.6), (4.3, 4.6, 4.4), HIDE)
    S.limb((0, 9.0, 2.9), (0, 14.0, 1.5), 3.1, 1.35, HIDE)                                # hind quarters
    S.limb((0, -1.8, 5.6), (0, -5.0, 9.6), 3.9, 2.75, SHIELD)                             # the raised neck
    S.ball((0, -3.9, 6.0), (3.3, 2.5, 3.3), SHIELD)                                       # chest shield
    for k in range(4):                                                                   # folds round the neck
        t = k / 3.0
        c = np.array([0, -2.9 - 2.0 * t, 6.9 + 2.5 * t])
        S.ball(c, (4.05 - 0.95 * t, 0.62, 3.8 - 0.95 * t), HIDE, tilt=-38)
    S.ball((0, -6.2, 11.3), (2.35, 2.6, 2.15), HIDE)                                      # head
    S.ball((0, -5.4, 12.5), (1.9, 1.7, 1.0), HIDE)
    # the trunk: swollen, with two deep notches, hanging over the mouth
    for c, r, t in (((0, -8.3, 12.35), (1.62, 1.15, 1.42), 10), ((0, -10.0, 12.35), (1.60, 1.05, 1.42), 35), ((0, -11.15, 11.25), (1.42, 0.95, 1.30), 75)):
        S.ball(c, r, NOSE, tilt=t)
    S.limb((0, -11.2, 10.7), (0, -11.35, 9.9), 1.02, 0.80, NOSE)
    for x in (-0.38, 0.38):
        S.ball((x, -11.95, 9.65), (0.24, 0.30, 0.34), '#4a3029')                          # nostrils
    S.ball((0, -9.3, 10.1), (1.35, 1.5, 1.05), PINK, cut=True)                            # the open mouth
    S.limb((0, -6.8, 9.5), (0, -9.1, 7.7), 1.25, 0.66, HIDE)                              # lower jaw
    S.limb((0, -7.4, 9.75), (0, -8.9, 8.45), 0.80, 0.46, PINK)
    for s in (-1, 1):
        S.limb((s * 0.42, -8.95, 8.2), (s * 0.44, -9.1, 9.1), 0.26, 0.10, IVORY)
        S.ball((s * 1.95, -7.0, 11.75), 0.46, EYE)
        S.ball((s * 1.80, -6.8, 12.22), (0.62, 0.80, 0.34), HIDE)
        # fore flippers: a stout arm, a flat hand on the sand
        S.limb((s * 3.4, -1.0, 3.4), (s * 5.9, -2.4, 1.2), 1.35, 0.95, HIDE)
        S.ball((s * 7.0, -2.0, 0.55), (2.1, 1.5, 0.55), HIDE, turn=s * 20)
        for k in range(4):
            a = math.radians(-34 + 24 * k)
            S.limb((s * 6.8, -2.0, 0.55), (s * (6.8 + 2.4 * math.cos(a)), -2.0 + 2.4 * math.sin(a), 0.28), 0.5, 0.26, HIDE)
        # hind flippers, folded like two fans
        for k in range(3):
            a = math.radians(-10 + 26 * k)
            S.limb((s * 0.7, 14.0, 1.4), (s * (0.7 + 2.9 * math.sin(a)), 14.0 + 3.1 * math.cos(a), 0.75 + 0.25 * k), 0.70, 0.34, HIDE)
        S.ball((s * 2.7, 5.0, 1.3), (2.6, 7.0, 1.6), HIDE)                                # weight spreading on the ground
    return S


def cow(cx=7.4, cy=7.2, turn=-28.0):
    S = statue.Solid()
    a = math.radians(turn)

    def q(x, y, z):
        return (cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a), z)
    tan, pale = '#b79c7e', '#d2bb9a'
    S.ball(q(0, 0, 1.75), (2.15, 4.3, 1.85), tan, turn=turn)
    S.limb(q(0, 3.0, 1.5), q(0, 6.0, 0.8), 1.45, 0.6, tan)
    S.limb(q(0, -3.0, 2.0), q(0, -5.2, 3.0), 1.55, 1.05, tan)
    S.ball(q(0, -5.9, 3.3), (1.0, 1.35, 0.95), tan, turn=turn)
    S.ball(q(0, -7.0, 3.05), (0.62, 0.6, 0.5), pale, turn=turn)
    for s in (-1, 1):
        S.ball(q(s * 0.72, -6.4, 3.65), 0.24, EYE)
        S.limb(q(s * 1.6, -2.0, 1.0), q(s * 3.2, -1.4, 0.35), 0.55, 0.30, tan)
        S.limb(q(s * 0.3, 6.0, 0.75), q(s * 1.3, 7.8, 0.45), 0.42, 0.24, tan)
    return S


def build():
    return [tagged(bull().mesh(0.80, blend=0.70, ao=0.80, reach=3.2, soft=0.16, floor=-0.15), BULL),
            tagged(cow().mesh(0.75, blend=0.7, ao=0.75, reach=2.4, soft=0.14, floor=-0.15), COW)]


def tagged(m, tag):
    m.c[:, 3] = tag
    return m


def skin(P, N, Cc):
    out = Cc[:, :3].copy()
    y, z = P[:, 1], P[:, 2]
    b = Cc[:, 3] > 0.75
    lum = out.mean(1)
    hide = (out.max(1) - out.min(1) < 0.27) & (lum < 0.78) & (lum > 0.13)                                        # not mouth, tusks
    big = tk.fbm(P, 1 / 3.2, 3, 5)
    fine = tk.fbm(P, 1 / 0.45, 3, 6)
    belly = an.C.smooth(0.15, -0.55, N[:, 2]) * 0.55 * hide
    out = out * (1 - belly[:, None]) + np.array(col(BELLY)) * (0.35 + 0.65 * np.minimum(lum / 0.50, 1.15))[:, None] * belly[:, None]
    out *= (1 + (0.30 * (big - 0.5) + 0.20 * (fine - 0.5)) * hide)[:, None]
    # wrinkles across the body and round the neck
    w = tk.fbm(P / np.array([1.8, 0.34, 1.3]), 1.0, 3, 11)
    out *= (1 - (0.17 * b + 0.05) * an.C.smooth(0.56, 0.70, w) * hide)[:, None]
    # moulting: the old coat comes off in pale patches; scars on the shield
    patch = 0.75 * an.C.smooth(0.56, 0.68, tk.fbm(P, 1 / 1.7, 4, 21)) * hide * b * an.C.smooth(-1.0, 3.0, y)
    out = out * (1 - 0.40 * patch[:, None]) + np.array(col('#cbb394')) * 0.40 * patch[:, None]
    chest = b * an.C.smooth(-1.5, -3.5, y) * an.C.smooth(10.5, 9.0, z) * an.C.smooth(2.0, 3.5, z) * hide
    q = P @ np.array([[0.7, 0.0, 0.7], [0, 1.0, 0], [-0.7, 0, 0.7]])
    scar = 1 - np.abs(tk.fbm(q / np.array([1.6, 1.6, 0.20]), 1.0, 2, 31) - 0.5) * 2
    out = out * (1 - 0.5 * (chest * an.C.smooth(0.90, 0.98, scar))[:, None]) + np.array(col('#dcae9a')) * 0.5 * (chest * an.C.smooth(0.90, 0.98, scar))[:, None]
    # sand on the lower side
    s = an.C.smooth(1.6, 0.2, z + 0.8 * (fine - 0.5)) * hide
    out = out * (1 - 0.45 * s[:, None]) + np.array(col('#c2a878')) * 0.45 * s[:, None]
    # eyes: large, dark, in a paler ring; the crease where the trunk begins
    ax = np.abs(P[:, 0])
    e = np.sqrt(((y + 7.35) / 0.62) ** 2 + ((z - 11.95) / 0.55) ** 2)
    m = b & (ax > 1.2) & (z > 11.0)
    k = (an.C.smooth(1.75, 1.15, e) * m)[:, None]
    out = out * (1 - 0.45 * k) + np.array(col('#d8bfa2')) * 0.45 * k
    k = (an.C.smooth(1.0, 0.72, e) * m)[:, None]
    out = out * (1 - k) + np.array(col(EYE)) * k
    k = (np.exp(-((np.sqrt(((y + 5.6) / 1.0) ** 2 + ((z - 10.6) / 1.0) ** 2) - 2.75) / 0.16) ** 2) * b * (z > 11.2) * (y < -6.5))[:, None]
    out = out * (1 - 0.38 * k)
    # wet back: a cool light along the top
    top = an.C.smooth(0.72, 0.98, N[:, 2]) * hide
    out = out * (1 + 0.10 * top)[:, None]
    return np.clip(out, 0, 1)


if __name__ == '__main__':
    d = os.path.join(an.OUT, 'hz_an_' + KEY)
    m, img = an.finish(build(), 512, skin)
    print(an.save_textures(KEY, {'hz_elephant_seal.dds': (img, 'dxt1')}))
    print(an.rebuild(an.first(KEY, 'hz_elephant_seal.nif'), os.path.join(d, 'hz_elephant_seal.nif'), m, 'hz_elephant_seal.dds'))
    print(an.check(d))
    pic = [a[4:] for a in sys.argv[1:] if a.startswith('pic=')]
    if pic:
        an.pictures([(os.path.join(d, 'hz_elephant_seal.nif'), 'new'), (an.first(KEY, 'hz_elephant_seal.nif'), 'before')], pic[0], 'TUNDRA', 4.2,
                    views=((0, 45), (90, 12), (30, 40), (215, 45)))
