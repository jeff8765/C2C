# -*- coding: utf-8 -*-
"""The sperm whale with its own body: the head a third of the animal, high, blunt and square in front, a narrow lower jaw set
back under it, short paddles instead of the humpback's long wings, a low hump instead of a fin.  Vertices of the humpback
moved in place (skin and swimming animation stay), new 256 px skin: wrinkled like a dried plum behind the head, smooth and
scarred on it, white round the mouth.

    python scenes_v2/hz_an_sperm_whale.py [pic=OUT.png]      -> out_v2/hz_an_sperm_whale/
"""
import os
import shutil
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import animal_v2 as an               # noqa: E402
import _r8_gfx_animals_common as C   # noqa: E402

KEY = 'sperm_whale'
# the humpback: upper line, lower line, half width along the body (y = -2.06 snout .. 2.06 flukes)
Y0 = [-2.06, -2.00, -1.90, -1.73, -1.50, -1.20, -0.85]
TOP0 = [0.17, 0.27, 0.315, 0.36, 0.42, 0.45, 0.44]
BOT0 = [0.13, 0.11, 0.075, 0.05, 0.02, -0.06, -0.16]
WID0 = [0.05, 0.07, 0.135, 0.185, 0.235, 0.335, 0.40]
# the sperm whale: where each of these stations goes, and its outline there
Y1 = [-2.14, -2.135, -2.09, -1.95, -1.68, -1.30, -0.85]
TOP1 = [0.33, 0.40, 0.455, 0.475, 0.480, 0.470, 0.44]
BOT1 = [0.02, -0.02, -0.06, -0.16, -0.22, -0.25, -0.25]
WID1 = [0.20, 0.235, 0.275, 0.305, 0.330, 0.365, 0.41]


def warp(v, f):
    x, y, z = v[:, 0].copy(), v[:, 1].copy(), v[:, 2].copy()
    fin = (np.abs(x) > 0.46) & (y > -1.05) & (y < -0.25)                                 # the flippers
    fin |= (np.abs(x) > 0.41) & (z < -0.20) & (y > -1.0) & (y < -0.25)
    head = np.clip((-0.62 - y) / 0.23, 0, 1) * ~fin                                      # 0 behind y = -0.62, 1 before -0.85
    t0, b0, w0 = (np.interp(y, Y0, q) for q in (TOP0, BOT0, WID0))
    t1, b1, w1 = (np.interp(y, Y0, q) for q in (TOP1, BOT1, WID1))
    m0, h0, m1, h1 = (t0 + b0) / 2, np.maximum((t0 - b0) / 2, 0.02), (t1 + b1) / 2, (t1 - b1) / 2
    a, b = x / np.maximum(w0, 0.03), (z - m0) / h0
    r = np.hypot(a, b)
    q = np.maximum((np.abs(a / np.maximum(r, 1e-6)) ** 4 + np.abs(b / np.maximum(r, 1e-6)) ** 4), 1e-6) ** -0.25     # round -> square
    k = np.minimum(r, 1.05) / np.maximum(r, 1e-6) * (1 + (q - 1) * 0.85)
    a, b = a * k, b * k
    jaw = np.clip((-0.30 - b) / 0.5, 0, 1) * np.clip((-1.05 - y) / 0.3, 0, 1)            # the lower jaw is a narrow rod
    X, Z = a * w1 * (1 - 0.52 * jaw), m1 + b * h1
    Y = np.interp(y, Y0, Y1) + 0.24 * jaw * np.clip((-1.55 - y) / 0.35, 0, 1)            # and ends behind the snout
    x, z = x + (X - x) * head, z + (Z - z) * head
    y = np.where(y < -0.85, Y, y)
    # short, broad paddles
    s = np.sign(x)
    root = np.stack([0.40 * s, np.full(len(x), -0.80), np.full(len(x), -0.14)], 1)
    p = np.stack([x, y, z], 1)
    g = root + (p - root) * np.array([0.50, 0.66, 0.50])
    g[:, 1] -= 0.05
    p = np.where(fin[:, None], g, p)
    # low hump instead of the fin
    c = (np.abs(p[:, 0]) < 0.12) & (p[:, 1] > -0.1) & (p[:, 1] < 0.12) & (p[:, 2] > 0.38)
    p[c, 2] = 0.38 + (p[c, 2] - 0.38) * 0.55
    # deeper, stronger tail stock
    st = np.exp(-((p[:, 1] - 0.95) / 0.35) ** 2) * (np.abs(p[:, 0]) < 0.3)
    p[:, 2] += 0.22 * st * (p[:, 2] - 0.20)
    return p


def skin(P, N, A):
    ax, y, z = P[..., 0], P[..., 1], P[..., 2]
    rgb = C.rgb
    col = np.zeros(P.shape)
    col[:] = rgb((142, 134, 128))
    col = C.lay(col, rgb((156, 136, 120)), C.smooth(0.42, 0.66, C.fbm3(P, 1 / 0.55, 3, 9)) * 0.7)             # brownish clouds
    col = C.lay(col, rgb((108, 104, 106)), C.smooth(0.25, 0.85, N[..., 2]) * 0.55)                            # darker back
    col = C.lay(col, rgb((186, 178, 170)), C.smooth(0.0, -0.7, N[..., 2]) * 0.55)                             # paler belly
    behind = C.smooth(-1.10, -0.60, y)
    wob = C.fbm3(P, 1 / 0.40, 2, 14) * 0.30                                                                   # the "prune": long soft folds that wander
    fold = np.sin((np.arctan2(z - 0.10, ax + 0.02) * 0.34 + wob) * 2 * np.pi / 0.105)
    fold = fold * (0.55 + 0.45 * C.smooth(0.35, 0.60, C.fbm3(P / np.array([0.10, 0.34, 0.10]), 1.0, 2, 4)))
    col = col * (1 + behind * np.where(fold > 0, 0.10, 0.20) * fold)[..., None]
    # the head: smooth, some long pale scratches of squid beaks
    head = (1 - behind) * C.smooth(-2.10, -1.95, y)
    q = P @ np.array([[0.8, 0.6, 0], [-0.6, 0.8, 0], [0, 0, 1.0]])
    sc = 1 - np.abs(C.fbm3(q / np.array([0.95, 0.055, 0.30]), 1.0, 2, 21) - 0.5) * 2
    col = C.lay(col, rgb((206, 198, 190)), head * C.smooth(0.93, 0.99, sc) * C.smooth(0.45, 0.62, C.fbm3(P, 1 / 0.35, 2, 8)) * C.smooth(0.10, 0.24, ax) * 0.45)
    front = C.smooth(-1.80, -2.12, y)
    col = C.lay(col, rgb((184, 176, 168)), front * C.smooth(0.30, 0.70, C.fbm3(P, 1 / 0.22, 3, 5)) * 0.65)
    # the mouth: a white rim along the jaw
    line = np.interp(y, [-2.1, -1.9, -1.5, -1.1], [-0.10, -0.115, -0.125, -0.10])
    mouth = C.smooth(-1.00, -1.12, y) * C.smooth(-2.06, -1.98, y)
    col = C.lay(col, rgb((232, 228, 220)), mouth * np.exp(-((z - line + 0.030) / 0.034) ** 2) * 0.95)
    col = C.lay(col, rgb((44, 38, 38)), mouth * np.exp(-((z - line - 0.012) / 0.013) ** 2) * 0.9)
    col = C.lay(col, rgb((176, 168, 160)), mouth * C.smooth(line - 0.04, line - 0.12, z) * 0.55)
    # a small dark eye behind the corner of the mouth
    e = np.hypot((y + 0.98) / 0.042, (z + 0.02) / 0.032)
    col = C.lay(col, rgb((132, 124, 118)), C.smooth(1.5, 1.0, e) * (ax > 0.2) * 0.7)
    col = C.lay(col, rgb((20, 18, 18)), C.smooth(0.85, 0.55, e) * (ax > 0.2))
    # paler edges of the flukes and paddles, light grain
    col = col * (0.96 + 0.08 * C.fbm3(P, 1 / 0.05, 2, 31))[..., None]
    return np.clip(col * np.array([0.72, 0.725, 0.74]), 0, 1)


def gloss(P, N, A):
    """How much of the engine's metal reflection (Environment_FX_BlueMetal) lies on the skin. The first version let 0.39 of it through:
    in the game the back was nearly white (run v2look2). Now a wet gleam in a few long streaks."""
    g = C.fbm3(P / np.array([0.09, 0.80, 0.09]), 1.0, 2, 51)
    return np.repeat((0.035 + 0.085 * C.smooth(0.56, 0.78, g))[..., None], 3, -1)


if __name__ == '__main__':
    d = os.path.join(an.OUT, 'hz_an_' + KEY)
    for f in ('hz_sperm_whale.nif', 'hz_sperm_whale_fx.nif'):
        print(an.warp_nif(an.first(KEY, f), os.path.join(d, f), warp, ['Whale']))
    waves = ('Waves', 'Editable Poly@#1', 'Editable Poly@#2', 'Editable Poly@#3')
    img = an.paint(os.path.join(d, 'hz_sperm_whale.nif'), waves, 256, skin)
    wet = an.paint(os.path.join(d, 'hz_sperm_whale.nif'), waves, 128, gloss)
    print(an.save_textures(KEY, {'hz_sperm_whale.dds': (img, 'dxt1'), 'hz_sperm_whale_gloss.dds': (wet, 'dxt1')}))
    for f in ('Waves.dds', 'Ripple.dds'):
        shutil.copyfile(an.first(KEY, f), os.path.join(d, f))
    print(an.check(d))
    pic = [a[4:] for a in sys.argv[1:] if a.startswith('pic=')]
    if pic:
        an.pictures([(os.path.join(d, 'hz_sperm_whale.nif'), 'new'), (an.first(KEY, 'hz_sperm_whale.nif'), 'before')], pic[0], 'OCEAN', 45.0,
                    lift=2.0, names=('Whale',))
