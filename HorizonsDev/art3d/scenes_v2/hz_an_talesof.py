# -*- coding: utf-8 -*-
"""The two story cards "Tales of the sperm whale" and "Tales of the octopus": a parchment scroll with a sailor's drawing, 256 px
with mip levels (the first ones had 64 px, where whale and octopus were a handful of squares).  Painted with the 2D kit in
HorizonsDev/art; the model (a billboard) stays the same file.

    python scenes_v2/hz_an_talesof.py [pic=OUT.png]      -> out_v2/hz_an_talesof_sperm_whale/, out_v2/hz_an_talesof_common_octopus/
    HZ_ART = folder of the painter, when it is not HorizonsDev/art
"""
import math
import os
import shutil
import sys

import numpy as np

os.environ['PAINT_MODE'] = 'icon'
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import animal_v2 as an               # noqa: E402
sys.path.insert(0, os.environ.get('HZ_ART') or os.path.join(an.DEV, 'art'))
from paint import *                  # noqa: E402,F401,F403
import icons_r8_world as W           # noqa: E402

INK, PAPER = '#4a2c16', '#e9d7a6'


def wavy(x0, y0, x1, y1, n, amp, seed):
    r = np.random.default_rng(seed)
    t = np.linspace(0, 1, n)
    d = r.normal(size=n) * amp
    d[[0, -1]] = 0
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    return [(x0 + dx * a - dy / L * b, y0 + dy * a + dx / L * b) for a, b in zip(t, d)]


def paper(seed):
    """-> canvas with the empty scroll sheet, mask of the sheet"""
    cv = Canvas(seed)
    out = wavy(0.115, 0.10, 0.885, 0.10, 8, 0.002, seed) + wavy(0.885, 0.10, 0.880, 0.90, 26, 0.0065, seed + 1)
    out += wavy(0.880, 0.90, 0.120, 0.90, 8, 0.002, seed + 2) + wavy(0.120, 0.90, 0.115, 0.10, 26, 0.0065, seed + 3)
    sheet = poly(out)
    cv.fill('#8a6a3a')
    cv.over(PAPER, sheet)
    n = np.clip(noise(cv.rng, 5, 4), 0, 1)
    cv.over('#f6ebc6', sheet * np.clip((n - 0.45) * 2.6, 0, 1) * 0.6)
    cv.over('#c9a45e', sheet * np.clip((0.50 - n) * 2.6, 0, 1) * 0.55)
    cv.over('#a87a3a', sheet * np.clip(1.0 - blur(sheet, 0.045) * 1.02, 0, 1) * 1.25)                      # browned edges
    cv.mul(sheet * np.clip((noise(cv.rng, 60, 2) - 0.58) * 4, 0, 1), 0.10)
    return cv, sheet


def rolls(cv, sheet):
    """the two rolled ends with wooden knobs; -> mask of the whole scroll"""
    whole = sheet
    for y, s in ((0.105, 1), (0.895, -1)):
        cv.mul(blur(band(y + s * 0.045 - 0.022, y + s * 0.045 + 0.022), 0.012) * sheet, 0.42)               # the roll's shadow on the sheet
        for x in (0.066, 0.934):
            k = union(ell(x, y, 0.030, 0.040), rect(min(x, x + (0.05 if x < 0.5 else -0.05)), y - 0.020, max(x, x + (0.05 if x < 0.5 else -0.05)), y + 0.020))
            cv.shape(k, '#9a5f2e', bevel=0.02, gloss=0.5, shadow=0.0, outline=0.7)
            whole = union(whole, k)
        r = rrect(0.095, y - 0.050, 0.905, y + 0.050, 0.020)
        cv.shape(r, '#ecd9a6', bevel=0.045, gloss=0.25, shadow=0.0, outline=0.65)
        cv.mul(r * np.clip((noise(cv.rng, 9, 3) - 0.5) * 2, 0, 1), 0.18)
        cv.over(INK, line([(0.11, y + s * 0.030), (0.89, y + s * 0.030)], 0.004) * 0.45)
        whole = union(whole, r)
    return whole


def finish(cv, mask, size=256):
    from PIL import Image
    a = np.asarray(cv.render_big(size * 2).resize((size, size), Image.LANCZOS), np.float64) / 255
    m = np.clip(np.asarray(mask, np.float64), 0, 1)
    if m.ndim == 3:
        m = m[..., 0]
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((size, size), Image.LANCZOS), np.float64) / 255
    return np.clip(np.concatenate([a, m[..., None]], 2), 0, 1)


def sperm_whale():
    cv, sheet = paper(5101)
    ink = lambda m, k=0.9: cv.over(INK, m * sheet * k)
    # sky wash and gulls
    cv.over('#b8cbc4', blur(rect(0.10, 0.17, 0.90, 0.50), 0.05) * sheet * 0.55)
    for x, y, s in ((0.70, 0.235, 0.045), (0.80, 0.285, 0.034)):
        ink(line([(x - s, y - s * 0.35), (x - s * 0.4, y - s * 0.55), (x, y), (x + s * 0.4, y - s * 0.55), (x + s, y - s * 0.35)], 0.008))
    # the sea
    top = [(x, 0.565 + 0.010 * math.sin(x * 38)) for x in np.linspace(0.10, 0.90, 40)]
    sea = poly(top + [(0.90, 0.85), (0.10, 0.85)]) * sheet
    cv.over('#4f7f97', sea * 0.92)
    cv.over('#2f5a76', sea * np.clip((np.linspace(0, 1, sea.shape[0])[:, None] - 0.62) * 3.2, 0, 1) * 0.75)
    # the whale, high out of the water, jaw open
    sk = '#54555c'
    jaw = W.limb([(0.505, 0.600), (0.395, 0.655), (0.285, 0.700)], [0.050, 0.036, 0.022])
    cv.shape(jaw * sheet, '#44454c', bevel=0.012, gloss=0.3, shadow=0.25, outline=0.8)
    cv.over('#d9857a', poly([(0.490, 0.565), (0.260, 0.585), (0.290, 0.690), (0.400, 0.640)]) * sheet * 0.92)
    cv.over('#f4ecd6', union(*[poly([(0.300 + 0.034 * i, 0.692 - 0.0165 * i), (0.318 + 0.034 * i, 0.684 - 0.0165 * i), (0.303 + 0.034 * i, 0.655 - 0.0165 * i)]) for i in range(5)]) * sheet)
    body = W.blob([(0.232, 0.560), (0.222, 0.440), (0.232, 0.365), (0.275, 0.325), (0.360, 0.312), (0.480, 0.322), (0.590, 0.362), (0.655, 0.395),
                   (0.690, 0.390), (0.735, 0.450), (0.780, 0.530), (0.800, 0.610), (0.600, 0.640), (0.520, 0.600), (0.400, 0.578), (0.300, 0.588)])
    cv.shape(body * sheet, vgrad('#777a82', '#3a3b42', 0.30, 0.62), bevel=0.055, gloss=0.45, shadow=0.3, outline=0.85, grad=0)
    for i in range(6):                                                                                    # the wrinkled back
        x = 0.545 + 0.036 * i
        cv.mul(line([(x, 0.365 + 0.020 * i), (x + 0.018, 0.440 + 0.016 * i), (x + 0.010, 0.520 + 0.014 * i)], 0.008) * body, 0.42)
    cv.over('#c9ccd2', W.lines([[(0.262, 0.47), (0.300, 0.38)], [(0.292, 0.50), (0.322, 0.43)], [(0.250, 0.40), (0.290, 0.355)]], 0.005) * body * 0.75)
    cv.over('#f0ead8', ell(0.468, 0.528, 0.019, 0.015) * sheet)
    cv.over('#120e0c', ell(0.466, 0.529, 0.011, 0.011) * sheet)
    ink(arc(0.468, 0.522, 0.028, 0.022, 190, 330, 0.007))
    # the spout, forward and to the left
    r = np.random.default_rng(4)
    puffs = [(0.250 - 0.085 * t + r.normal() * 0.012, 0.318 - 0.120 * t + r.normal() * 0.008, 0.010 + 0.026 * t) for t in np.linspace(0, 1, 16)]
    sp = W.ells([(x, y, q, q * 0.85) for x, y, q in puffs]) * sheet
    cv.over('#7f9aa6', shift(sp, 0.004, 0.008) * sheet * 0.8)
    cv.over('#f8fbfa', sp * 0.95)
    # foam round the body
    foam = W.ells([(0.235 + 0.047 * i, 0.612 + 0.012 * math.sin(i * 2.1), 0.036, 0.016) for i in range(13)]) * sheet
    cv.over('#eef4f2', foam * np.clip((noise(cv.rng, 26, 2) - 0.25) * 3, 0, 1) * 0.95)
    # the whaleboat: rowers, harpooner, line to the whale
    hull = poly([(0.545, 0.690), (0.880, 0.672), (0.850, 0.735), (0.790, 0.752), (0.640, 0.757), (0.585, 0.742)])
    ink(line([(0.592, 0.560), (0.520, 0.500)], 0.007))
    ink(line([(0.545, 0.690), (0.560, 0.620), (0.592, 0.560)], 0.004), 0.7)
    for i in range(4):
        x = 0.668 + 0.050 * i
        cv.shape(union(ell(x, 0.655, 0.019, 0.034), ell(x - 0.004, 0.612, 0.0135, 0.0145)) * sheet, ('#7a3a2a', '#3a5a72', '#7a6a3a', '#5a3a2a')[i], bevel=0.006, gloss=0.1, shadow=0.1, outline=0.8)
        ink(line([(x + 0.006, 0.655), (x - 0.050, 0.790)], 0.008))
    cv.shape(union(W.limb([(0.596, 0.690), (0.600, 0.610)], [0.036, 0.030]), ell(0.598, 0.575, 0.0145, 0.0155), W.limb([(0.600, 0.622), (0.570, 0.590), (0.560, 0.545)], [0.014, 0.012, 0.010])) * sheet,
             '#8a3022', bevel=0.007, gloss=0.1, shadow=0.1, outline=0.85)
    cv.shape(hull * sheet, '#8a5a30', bevel=0.012, gloss=0.2, shadow=0.3, outline=0.85)
    ink(line([(0.560, 0.708), (0.866, 0.690)], 0.005), 0.6)
    # wave strokes in two tones
    for j in range(5):
        y = 0.700 + 0.030 * j
        w = [[(x + k * 0.012, y + 0.010 * abs(math.sin(k * math.pi / 5)) * -1) for k in range(6)] for x in np.arange(0.13 + 0.03 * (j % 2), 0.86, 0.074)]
        m = W.lines(w, 0.006) * sea * (1 - np.clip(hull + body, 0, 1))
        cv.over('#dcebea', m * 0.75)
        cv.over('#1f3f56', shift(m, 0, 0.010) * sea * 0.5)
    return finish(cv, rolls(cv, sheet))


def common_octopus():
    cv, sheet = paper(5202)
    ink = lambda m, k=0.9: cv.over(INK, m * sheet * k)
    top = [(x, 0.640 + 0.010 * math.sin(x * 34)) for x in np.linspace(0.10, 0.90, 40)]
    sea = poly(top + [(0.90, 0.85), (0.10, 0.85)]) * sheet
    cv.over('#5f8f98', sea * 0.88)
    cv.over('#2f5f70', sea * np.clip((np.linspace(0, 1, sea.shape[0])[:, None] - 0.66) * 3.2, 0, 1) * 0.7)
    cv.over('#b8cbc4', blur(rect(0.10, 0.17, 0.90, 0.55), 0.06) * sheet * 0.35)
    col, dark = '#b4502c', '#7a2c18'

    def arm(pts, w0, w1, c=col, k=0.75):
        q = np.array(pts, float)
        t = np.linspace(0, 1, len(q))
        u = np.linspace(0, 1, 30)
        from scipy.interpolate import CubicSpline
        s = np.stack([CubicSpline(t, q[:, 0])(u), CubicSpline(t, q[:, 1])(u)], 1)
        ws = w0 + (w1 - w0) * u ** 0.85
        m = W.limbs([([tuple(p) for p in s], list(ws))]) * sheet
        cv.shape(m, c, bevel=0.012, gloss=0.35, shadow=0.28, outline=0.85)
        d = np.gradient(s, axis=0)
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        e = [(s[i, 0] - d[i, 1] * ws[i] * 0.26 * k / 0.75, s[i, 1] + d[i, 0] * ws[i] * 0.26 * k / 0.75, ws[i] * 0.17, ws[i] * 0.17) for i in range(3, 28, 2)]
        cv.over('#f4d8bc', W.ells(e) * m * 0.95)
    # arms behind the ship
    arm([(0.36, 0.60), (0.52, 0.66), (0.70, 0.55), (0.80, 0.36), (0.74, 0.235), (0.665, 0.270), (0.690, 0.320)], 0.066, 0.014, dark)
    arm([(0.26, 0.62), (0.17, 0.52), (0.165, 0.36), (0.235, 0.260), (0.285, 0.305), (0.250, 0.345)], 0.058, 0.013, dark, -0.75)
    # the ship, heeling over in its grip
    import icons_r11_ro as RO
    keep, cv.rng = cv.rng, np.random.default_rng(9)
    before = cv.img.copy()
    RO.sail_ship(cv, 0.655, 0.640, 0.30, 1, hull_c='#6a4426', sail='#fbf3dc')
    cv.rng = keep
    cv.img = np.where(sheet[..., None] > 0.02, cv.img, before) if sheet.ndim == 2 else cv.img
    # the body: a great leaning mantle with two staring eyes
    man = W.blob([(0.265, 0.560), (0.245, 0.450), (0.270, 0.320), (0.340, 0.235), (0.430, 0.225), (0.490, 0.295), (0.500, 0.410), (0.470, 0.530), (0.420, 0.610), (0.320, 0.620)])
    cv.shape(man * sheet, vgrad('#cf6a3c', '#8e3a20', 0.22, 0.62), bevel=0.060, gloss=0.5, shadow=0.35, outline=0.9, grad=0)
    cv.over('#eab088', man * np.clip((noise(cv.rng, 22, 2) - 0.58) * 4, 0, 1) * sheet * 0.55)
    cv.over(dark, man * np.clip((noise(cv.rng, 18, 2) - 0.62) * 4, 0, 1) * sheet * 0.45)
    for x in (0.318, 0.432):
        cv.shape(ell(x, 0.500, 0.042, 0.038) * sheet, col, bevel=0.016, gloss=0.4, shadow=0.15, outline=0.8)
        cv.over('#f6e2a4', ell(x, 0.500, 0.026, 0.022) * sheet)
        cv.over('#140a06', rrect(x - 0.021, 0.493, x + 0.021, 0.508, 0.005) * sheet)
    # arms in front: over the deck, round the mast, into the sea
    arm([(0.43, 0.590), (0.55, 0.600), (0.640, 0.530), (0.700, 0.560), (0.690, 0.640), (0.610, 0.665)], 0.066, 0.015)
    arm([(0.38, 0.610), (0.46, 0.710), (0.60, 0.760), (0.745, 0.745), (0.825, 0.680), (0.800, 0.625), (0.755, 0.650)], 0.066, 0.014)
    arm([(0.31, 0.605), (0.27, 0.700), (0.33, 0.785), (0.43, 0.790), (0.455, 0.740), (0.410, 0.735)], 0.062, 0.014, k=-0.75)
    arm([(0.27, 0.585), (0.180, 0.640), (0.150, 0.735), (0.205, 0.795), (0.250, 0.760), (0.215, 0.735)], 0.056, 0.013)
    # waves and foam
    for j in range(5):
        y = 0.690 + 0.032 * j
        w = [[(x + k * 0.012, y - 0.010 * abs(math.sin(k * math.pi / 5))) for k in range(6)] for x in np.arange(0.13 + 0.03 * (j % 2), 0.86, 0.074)]
        m = W.lines(w, 0.006) * sea * 0.8
        cv.over('#dcebea', m * 0.55)
    ink(line([(0.13, 0.205), (0.22, 0.205)], 0.004), 0.0)
    return finish(cv, rolls(cv, sheet))


if __name__ == '__main__':
    from PIL import Image
    ims = []
    for key, fn in (('talesof_sperm_whale', sperm_whale), ('talesof_common_octopus', common_octopus)):
        img = fn()
        d = os.path.join(an.OUT, 'hz_an_' + key)
        print(an.save_textures(key, {'hz_%s.dds' % key: (img, 'dxt5')}))
        shutil.copyfile(an.first(key, 'hz_%s.nif' % key), os.path.join(d, 'hz_%s.nif' % key))
        print(an.check(d))
        bg = np.array([0.30, 0.42, 0.20])
        for n in (256, 96, 40):
            a = np.asarray(Image.fromarray((img * 255).astype(np.uint8), 'RGBA').resize((n, n), Image.LANCZOS), float) / 255
            c = np.tile(bg, (384, 384 if n == 256 else 110, 1)).astype(float)
            k = 1 if n != 256 else 1
            y0, x0 = (384 - n) // 2, (c.shape[1] - n) // 2
            c[y0:y0 + n, x0:x0 + n] = a[..., :3] * a[..., 3:] + c[y0:y0 + n, x0:x0 + n] * (1 - a[..., 3:])
            ims.append((c * 255).astype(np.uint8))
    pic = [a[4:] for a in sys.argv[1:] if a.startswith('pic=')]
    if pic:
        Image.fromarray(np.hstack(ims)).save(pic[0])
        print(pic[0])
