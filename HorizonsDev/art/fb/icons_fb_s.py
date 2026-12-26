"""FutureBuildings icons, sample set: six very different subjects that show how the painters' icons should look."""
import math
import numpy as np
from paint import *
import paint as _P
import kit as K
import kit_extra as X
import kit_people as KP
from icons_r9_port import ghost, win_space

ICONS = {}


def reg(f):
    ICONS[f.__name__] = f
    return f


# ------------------------------------------------------------------------------------------------- object on paper
@reg
def biomimetic_design_studio():
    """a kingfisher's head and the nose of a fast train with the same outline"""
    cv = Canvas(7125)
    K.parchment(cv, '#efe4c6')
    pen = '#3d67b0'
    for x in (0.47, 0.90):                                                   # pencil lines from the bird down to the train
        for y in np.arange(0.12, 0.90, 0.055):
            cv.over(pen, line([(x, y), (x, y + 0.03)], 0.009) * 0.65)
    cv.over(pen, arc(0.47, 0.335, 0.36, 0.36, -38, 24, 0.008) * 0.45)
    # --- the bird: neck and throat first, then crown, cheek, beak
    head = KP.curve_m([(0.47, 0.235), (0.39, 0.145), (0.27, 0.115), (0.155, 0.17), (0.10, 0.29), (0.105, 0.42), (0.13, 0.50),
                       (0.27, 0.525), (0.40, 0.485), (0.475, 0.40), (0.485, 0.31)])
    cv.shape(head, '#f6f2e6', bevel=0.035, gloss=0.2)
    crown = KP.curve_m([(0.475, 0.225), (0.39, 0.135), (0.27, 0.105), (0.15, 0.165), (0.09, 0.29), (0.09, 0.43), (0.125, 0.51), (0.185, 0.515),
                        (0.165, 0.40), (0.205, 0.31), (0.32, 0.285), (0.42, 0.295), (0.48, 0.29)])
    cv.shape(crown, agrad('#38b4ec', '#0f56a8', 60), bevel=0.03, gloss=0.55, shadow=0, outline=0.45)
    cheek = KP.curve_m([(0.475, 0.30), (0.40, 0.305), (0.31, 0.30), (0.215, 0.335), (0.19, 0.40), (0.26, 0.425), (0.36, 0.40), (0.47, 0.37)])
    cv.shape(cheek, '#ee7d26', bevel=0.02, gloss=0.25, shadow=0, outline=0.3)
    for x, y in ((0.20, 0.20), (0.27, 0.165), (0.34, 0.185), (0.25, 0.235), (0.155, 0.27), (0.33, 0.235), (0.135, 0.35)):
        cv.over('#bff0ff', ell(x, y, 0.013, 0.009) * 0.9)
    beak = poly([(0.455, 0.225), (0.60, 0.265), (0.90, 0.345), (0.60, 0.352), (0.465, 0.372)])
    cv.shape(beak, vgrad('#55616e', '#12161c', 0.23, 0.37), bevel=0.02, gloss=0.8, outline=0.6)
    cv.over('#e06a20', poly([(0.47, 0.335), (0.62, 0.338), (0.80, 0.343), (0.60, 0.352), (0.47, 0.368)]) * 0.85)
    cv.shape(ell(0.405, 0.262, 0.034), '#0c0e12', bevel=0.014, gloss=0.9, shadow=0, outline=0.5)
    cv.over('#ffffff', ell(0.394, 0.250, 0.011))
    # --- the train: the same long nose
    body = KP.curve_m([(-0.10, 0.585), (0.20, 0.583), (0.38, 0.592), (0.52, 0.633), (0.72, 0.700), (0.895, 0.768), (0.80, 0.812), (0.55, 0.835),
                       (0.20, 0.838), (-0.10, 0.838)])
    cv.shape(body, vgrad('#ffffff', '#9fb0c4', 0.58, 0.84), bevel=0.045, gloss=0.9)
    cv.over('#1f5fc0', body * (YN > 0.735 + (XN - 0.4) * 0.03) * (YN < 0.785 + (XN - 0.4) * 0.02) * 0.95)
    cv.shape(poly([(0.375, 0.612), (0.47, 0.628), (0.60, 0.683), (0.50, 0.692), (0.385, 0.672)]), '#172436', bevel=0.012, gloss=0.9, shadow=0, outline=0.4)
    for x in (0.085, 0.185, 0.285):
        cv.shape(rrect(x, 0.632, x + 0.062, 0.692, 0.014), '#22344c', bevel=0.008, gloss=0.8, shadow=0, outline=0.4)
    cv.shape(rect(-0.3, 0.862, 1.3, 0.884), '#6b5a48', bevel=0.006, shadow=0.2)
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- planet, section
@reg
def planetary_core_tap():
    """the Earth with a quarter taken out: its shells, and a bright shaft down to the core"""
    cv = Canvas(7147)
    K.space(cv, '#0a1026', neb='#2a2050', nstars=60)
    cx, cy, r = 0.50, 0.55, 0.375
    K.planet(cv, cx, cy, r, 'earth')
    rr = np.hypot(XN - cx, YN - cy) / r
    cut = ell(cx, cy, r) * pie(cx, cy, 0.8, 270, 360)
    c = np.zeros(rr.shape + (3,), np.float32)
    n = noise(cv.rng, 9, 3)
    for a, col in ((1.10, '#6d4a33'), (0.955, '#8c2f16'), (0.80, '#c4401a'), (0.62, '#ee7a22'), (0.44, '#ffc046'), (0.22, '#fff6cf')):
        w = np.clip((a - rr + (n - 0.5) * 0.05) / 0.035, 0, 1)[..., None]    # shells with soft, slightly wavy borders
        c = c * (1 - w) + C(col) * w
    left = np.clip(((cy - YN) - (XN - cx)) / 0.02 + 0.5, 0, 1)[..., None]    # the two cut faces meet on the diagonal
    c = c * (1 - 0.30 * left)
    cv.over(np.clip(c, 0, 1).astype(np.float32), cut)
    cv.over('#2c1408', line([(cx, cy), (cx + r * 0.70, cy - r * 0.70)], 0.008) * cut * 0.45)
    cv.mul(blur(line([(cx, cy - r), (cx, cy), (cx + r, cy)], 0.02), 0.008) * 0.6, 0.6)
    cv.glow(ell(cx, cy, 0.09) * cut, '#ffe28a', 0.06, 0.9)
    # --- the tap: station on the surface, a line of light down to the core
    x = cx + 0.105
    top = cy - math.sqrt(r * r - 0.105 ** 2)
    shaft = rect(x - 0.011, top, x + 0.011, cy - 0.085)
    cv.over('#eafcff', shaft)
    cv.glow(shaft, '#58e4ff', 0.035, 1.3)
    cv.add('#a8f4ff', blur(ell(x, cy - 0.08, 0.05, 0.03), 0.02) * 0.9)
    cv.shape(poly([(x - 0.075, top + 0.022), (x - 0.045, top - 0.055), (x + 0.045, top - 0.055), (x + 0.075, top + 0.030)]), '#e6ecf2', bevel=0.02, gloss=0.6)
    cv.shape(rect(x - 0.016, top - 0.135, x + 0.016, top - 0.05), '#b4c0cc', bevel=0.008, gloss=0.6)
    cv.over('#58e4ff', rect(x - 0.034, top - 0.034, x + 0.034, top - 0.014))
    cv.glow(ell(x, top - 0.14, 0.018), '#8ff0ff', 0.04, 1.2)
    cv.over('#ffffff', ell(x, top - 0.14, 0.014))
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- creatures, interior
@reg
def fb12_uplift_crew_guildhall():
    """an octopus and a raven at one guild table"""
    cv = Canvas(7308)
    K.interior(cv, '#3a2416', '#b8804a', 0.5, 0.40)
    for x in np.arange(-0.3, 1.35, 0.118):                                   # oak panels
        cv.mul(rect(x, 0, x + 0.010, 0.75), 0.45)
        cv.add('#ffd9a0', rect(x + 0.010, 0, x + 0.016, 0.75) * 0.10)
    cv.shape(poly([(0.375, 0.0), (0.645, 0.0), (0.645, 0.335), (0.51, 0.265), (0.375, 0.335)]), '#a3242c', bevel=0.012, gloss=0.2)
    cv.shape(K.gear(0.51, 0.150, 0.082, 9, hole=0.38), '#f0c04a', bevel=0.010, gloss=0.6, shadow=0.2)
    cv.shape(rect(-0.3, 0.735, 1.3, 1.02), vgrad('#a56a36', '#5a3418', 0.735, 1.0), bevel=0.012, gloss=0.3)
    cv.over('#e8b070', rect(-0.3, 0.737, 1.3, 0.752) * 0.6)
    # --- octopus
    sk, dk = '#e4603a', '#a83424'
    for pts, w in (([(0.20, 0.60), (0.10, 0.68), (0.085, 0.80), (0.15, 0.86), (0.205, 0.83)], (0.085, 0.07, 0.055, 0.035, 0.018)),
                   ([(0.34, 0.60), (0.395, 0.70), (0.375, 0.83), (0.30, 0.885), (0.235, 0.865)], (0.085, 0.07, 0.055, 0.035, 0.018))):
        cv.shape(KP.tube(pts, w), dk, bevel=0.02, gloss=0.4)
    cv.shape(KP.curve_m([(0.18, 0.60), (0.115, 0.47), (0.095, 0.33), (0.155, 0.215), (0.265, 0.180), (0.375, 0.225), (0.425, 0.34), (0.395, 0.48), (0.345, 0.61), (0.26, 0.64)]),
             agrad('#ff8a58', '#c23a26', 65), bevel=0.06, gloss=0.6)
    for x, y, q in ((0.20, 0.27, 0.020), (0.27, 0.235, 0.014), (0.165, 0.35, 0.013), (0.33, 0.275, 0.012)):
        cv.over('#ffc39a', ell(x, y, q, q * 0.8) * 0.55)
    for x in (0.205, 0.325):
        cv.shape(ell(x, 0.475, 0.046, 0.042), '#fff2c8', bevel=0.014, gloss=0.6, shadow=0.15, outline=0.6)
        cv.over('#20100c', rrect(x - 0.034, 0.465, x + 0.034, 0.487, 0.010))
        cv.over('#ffffff', ell(x - 0.014, 0.458, 0.009))
    arm = KP.tube([(0.26, 0.61), (0.30, 0.735), (0.40, 0.775), (0.485, 0.735), (0.512, 0.665)], (0.095, 0.08, 0.062, 0.045, 0.026))
    cv.shape(arm, sk, bevel=0.024, gloss=0.5)
    for x, y in ((0.335, 0.775), (0.385, 0.795), (0.435, 0.782)):
        cv.over('#ffd2b8', ell(x, y, 0.013, 0.010) * 0.8)
    # --- tankard
    cv.shape(ring(0.625, 0.70, 0.045, 0.055, 0.020), '#8d99a6', bevel=0.008, gloss=0.7)
    cv.shape(rrect(0.495, 0.625, 0.615, 0.795, 0.015), hgrad('#eaf0f5', '#66727e', 0.49, 0.62), bevel=0.02, gloss=0.8)
    cv.shape(union(ell(0.52, 0.620, 0.036, 0.028), ell(0.56, 0.608, 0.042, 0.032), ell(0.60, 0.622, 0.032, 0.026)), '#fff8e6', bevel=0.016, gloss=0.3, shadow=0.1)
    # --- raven
    bird = KP.curve_m([(0.655, 0.335), (0.70, 0.255), (0.79, 0.225), (0.875, 0.27), (0.905, 0.38), (0.955, 0.52), (0.985, 0.72), (0.93, 0.80), (0.76, 0.80), (0.69, 0.68), (0.695, 0.52), (0.705, 0.42)])
    cv.shape(bird, agrad('#4b5f86', '#0b0d14', 60), bevel=0.05, gloss=0.8)
    cv.shape(KP.curve_m([(0.83, 0.47), (0.92, 0.50), (0.985, 0.70), (0.98, 0.86), (0.90, 0.80), (0.83, 0.66)]), agrad('#3c4c74', '#07080d', 60), bevel=0.02, gloss=0.8, shadow=0.25)
    for q in (0.0, 0.05, 0.10):
        cv.add('#7f9ad8', line([(0.86 + q * 0.4, 0.55 + q), (0.965, 0.72 + q)], 0.007) * 0.35)
    cv.shape(poly([(0.695, 0.292), (0.60, 0.325), (0.525, 0.385), (0.62, 0.392), (0.705, 0.385)]), vgrad('#59616c', '#14161a', 0.29, 0.40), bevel=0.016, gloss=0.8)
    cv.shape(ell(0.752, 0.318, 0.023), '#ffce54', bevel=0.008, gloss=0.6, shadow=0, outline=0.6)
    cv.over('#08080a', ell(0.750, 0.318, 0.012))
    cv.shape(KP.curve_m([(0.695, 0.45), (0.80, 0.475), (0.915, 0.43), (0.925, 0.48), (0.81, 0.535), (0.70, 0.505)]), '#2f9a8c', bevel=0.014, gloss=0.3, shadow=0.2)
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- effect of light
@reg
def phase_vault():
    """gold that is a few degrees out of this world: doubled in cyan and magenta, a hand goes through it"""
    cv = Canvas(7168)
    K.interior(cv, '#130b2c', '#4c2f8e', 0.5, 0.52)
    for q in (0.40, 0.325, 0.25):
        cv.add('#8a5cff', ring(0.5, 0.52, q, q, 0.008) * 0.30)

    def bar(x, y, w=0.30, h=0.125, s=0.055):
        front = poly([(x + s * 0.55, y), (x + w - s * 0.55, y), (x + w, y + h), (x, y + h)])
        top = poly([(x + s * 0.55, y), (x + s * 1.35, y - 0.05), (x + w - s * 0.1, y - 0.05), (x + w - s * 0.55, y)])
        side = poly([(x + w - s * 0.55, y), (x + w - s * 0.1, y - 0.05), (x + w + s * 0.55, y + h - 0.045), (x + w, y + h)])
        return front, top, side
    bars = [bar(0.145, 0.62), bar(0.475, 0.62), bar(0.31, 0.445)]
    allm = union(*[union(*b) for b in bars])
    rim = np.clip(allm - blur(allm, 0.03) * 0.75, 0, 1)
    for dx, col in ((-0.055, '#10e0ff'), (0.055, '#ff28c8')):                # the two ghosts
        cv.add(col, shift(allm, dx, -0.012) * 0.30 + shift(rim, dx, -0.012) * 0.75)

    def gold(c):
        for front, top, side in bars:
            c.shape(front, vgrad('#ffd968', '#c07a12', 0.44, 0.75), bevel=0.022, gloss=0.7, shadow=0.2)
            c.shape(top, '#fff0a8', bevel=0.010, gloss=0.6, shadow=0, outline=0.4)
            c.shape(side, '#9a5c0c', bevel=0.010, gloss=0.4, shadow=0, outline=0.4)
    ghost(cv, lambda: gold(cv), 0.80)

    def hand(c):
        skin = '#e2a67c'
        c.shape(KP.tube([(1.10, 0.90), (0.93, 0.775), (0.79, 0.665)], (0.20, 0.17, 0.135)), '#2f7f96', bevel=0.03, gloss=0.3)
        c.shape(KP.tube([(0.80, 0.675), (0.70, 0.590)], (0.115, 0.125)), skin, bevel=0.024, gloss=0.25)
        for a, b, w in (((0.715, 0.545), (0.555, 0.455), 0.040), ((0.695, 0.575), (0.515, 0.505), 0.042), ((0.685, 0.610), (0.520, 0.560), 0.040), ((0.695, 0.640), (0.555, 0.612), 0.036)):
            c.shape(KP.tube([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 0.012), b], (w * 1.1, w, w * 0.8)), skin, bevel=0.014, gloss=0.25, shadow=0.15)
        c.shape(KP.tube([(0.745, 0.560), (0.720, 0.470), (0.665, 0.415)], (0.050, 0.046, 0.034)), skin, bevel=0.014, gloss=0.25, shadow=0.15)
    before = cv.img.copy()
    hand(cv)
    a = (blur(allm, 0.012) * 0.62)[..., None]                                # inside the gold the hand turns to glass
    cv.img = (cv.img * (1 - a) + before * a).astype(np.float32)
    cv.add('#c9a0ff', np.clip(blur(allm, 0.012) - blur(allm, 0.035), 0, 1) * 0.6)
    return fin(cv, 'steel')


# ------------------------------------------------------------------------------------------------- landscape with people
@reg
def fb5_titan_shoreline_promenade():
    """a couple at the glass of a gallery; the sea without waves mirrors Saturn"""
    cv = Canvas(7205)
    hz = 0.500
    cv.fill(vgrad('#8a5c30', '#f2cf8e', 0.0, hz))
    n = noise(cv.rng, 4, 4)
    cv.over('#fbe3b0', np.clip((n - 0.5) * 2.2, 0, 1) * np.clip(1 - abs(YN - 0.36) / 0.25, 0, 1) * 0.35)
    K.planet(cv, 0.640, 0.305, 0.118, 'saturn')
    cv.over('#eec488', band(0, hz) * 0.30)                                   # haze in front of the planet
    cv.shape(poly([(-0.3, hz + 0.01), (-0.3, hz - 0.035), (0.05, hz - 0.055), (0.20, hz - 0.020), (0.33, hz - 0.012), (0.42, hz + 0.01)]), '#a9743f', bevel=0.004, gloss=0, shadow=0, outline=0)
    H = cv.img.shape[0]                                                      # the sea: a true mirror, a little darker
    h = int(round(hz * H))
    m = min(h, H - h)
    im = cv.img.copy()
    im[h:h + m] = im[h - m:h][::-1] * np.array([0.74, 0.68, 0.66], np.float32)
    cv.img = im
    cv.over('#ffe9bd', rect(-0.3, hz - 0.004, 1.3, hz + 0.005) * 0.7)
    # --- the gallery: ribs of the glass wall, floor, rail
    rib = vgrad('#5b6673', '#232a33', 0, 1)
    for x in (0.055, 0.945):
        cv.shape(rect(x - 0.035, -0.02, x + 0.035, 1.02), rib, bevel=0.016, gloss=0.6)
    cv.shape(sub(rect(-0.3, -0.02, 1.3, 0.20), ell(0.5, 0.42, 0.56, 0.335)), rib, bevel=0.016, gloss=0.5)
    cv.add('#fff4d8', poly([(0.13, 0.12), (0.22, 0.10), (0.36, 0.80), (0.24, 0.80)]) * 0.10)
    cv.shape(rect(-0.3, 0.865, 1.3, 1.02), vgrad('#6a5038', '#33261b', 0.865, 1.0), bevel=0.01, gloss=0.3, shadow=0)
    KP.street(cv, 0.265, 0.93, 0.46, '#2f6f7c', hat='hair', hairc='#2a1a12', skin='#d8a078')
    KP.street(cv, 0.430, 0.93, 0.42, '#b03a3a', hat='hair', hairc='#c9823a', skin='#ecc0a0')
    cv.shape(union(rect(-0.3, 0.735, 1.3, 0.757), *[rect(x, 0.745, x + 0.014, 0.87) for x in (0.11, 0.345, 0.56, 0.72, 0.87)]), '#d8b070', bevel=0.007, gloss=0.8, shadow=0.25)
    return fin(cv, 'copper')


# ------------------------------------------------------------------------------------------------- animal in motion
@reg
def fb12_low_g_menagerie():
    """a winged horse that really flies, inside a turning green habitat"""
    cv = Canvas(7312)
    cv.fill(vgrad('#9fd4f2', '#f4f8e4', 0.0, 0.75))
    dy = YN - (0.80 - 0.62 * (XN - 0.5) ** 2 * 1.9)                          # the ground climbs on both sides
    g = noise(cv.rng, 14, 3)
    vm = np.clip(dy / 0.012 + 0.5, 0, 1).astype(np.float32)
    land_ = np.clip((mix('#cfe79a', '#3f8a3c', 0.35) + (C('#2f7a36') - mix('#cfe79a', '#3f8a3c', 0.35)) * np.clip(dy * 3.2, 0, 1)[..., None]) * (0.86 + 0.28 * g[..., None]), 0, 1)
    cv.over(land_.astype(np.float32), vm)
    up = np.clip((0.085 - YN + (XN - 0.5) ** 2 * 0.55) / 0.03, 0, 1).astype(np.float32)      # the far side overhead
    cv.over('#a9cf9a', up * 0.75)
    for x, s in ((0.10, 0.085), (0.19, 0.06), (0.88, 0.09), (0.80, 0.06)):
        K.tree(cv, x, 0.80 - 0.62 * (x - 0.5) ** 2 * 1.9 + 0.035, s)
    wh, sh = '#fdfcf8', '#c2cbd8'

    def wing(cv, root, d, n, L, col, w=0.052):
        for i in range(n):                                                   # feathers, longest first
            t = i / (n - 1.0)
            ang = math.radians(118 - 62 * t) if d > 0 else math.radians(128 - 52 * t)
            l = L * (1.0 - 0.45 * t)
            x0, y0 = root[0] - 0.05 * t, root[1] + 0.012 * t
            x1, y1 = x0 + math.cos(ang) * l, y0 - math.sin(ang) * l
            xm, ym = (x0 + x1) / 2 + 0.035, (y0 + y1) / 2 - 0.02
            cv.shape(KP.tube([(x0, y0), (xm, ym), (x1, y1)], (w, w * 1.05, w * 0.35)), col, bevel=0.014, gloss=0.25, shadow=0.12, outline=0.5)
    wing(cv, (0.565, 0.475), -1, 6, 0.36, sh)
    for pts, w in (([(0.62, 0.56), (0.725, 0.615), (0.700, 0.705)], (0.075, 0.045, 0.026)), ([(0.36, 0.565), (0.275, 0.655), (0.175, 0.665)], (0.095, 0.045, 0.026))):
        cv.shape(KP.tube(pts, w), sh, bevel=0.018, gloss=0.2, shadow=0.15)
    cv.shape(KP.tube([(0.315, 0.485), (0.215, 0.455), (0.13, 0.51), (0.105, 0.60)], (0.045, 0.075, 0.065, 0.015)), '#e6d8b0', bevel=0.016, gloss=0.3)
    body = KP.curve_m([(0.315, 0.455), (0.42, 0.445), (0.53, 0.435), (0.625, 0.385), (0.685, 0.290), (0.735, 0.215), (0.775, 0.205), (0.835, 0.250), (0.885, 0.315), (0.878, 0.350),
                       (0.840, 0.352), (0.785, 0.325), (0.760, 0.355), (0.735, 0.440), (0.690, 0.545), (0.610, 0.600), (0.48, 0.590), (0.38, 0.605), (0.305, 0.575), (0.283, 0.51)])
    cv.shape(body, vgrad(wh, '#dfe5ee', 0.2, 0.62), bevel=0.05, gloss=0.35)
    cv.shape(poly([(0.752, 0.222), (0.762, 0.155), (0.790, 0.212)]), wh, bevel=0.008, shadow=0, outline=0.5)
    cv.shape(KP.tube([(0.765, 0.200), (0.690, 0.245), (0.625, 0.335), (0.570, 0.425)], (0.030, 0.060, 0.070, 0.030)), '#efe0b4', bevel=0.016, gloss=0.3, shadow=0.1)
    for pts, w in (([(0.655, 0.545), (0.775, 0.560), (0.800, 0.655)], (0.085, 0.048, 0.028)), ([(0.345, 0.550), (0.300, 0.665), (0.215, 0.735)], (0.115, 0.052, 0.028))):
        cv.shape(KP.tube(pts, w), wh, bevel=0.02, gloss=0.25, shadow=0.2)
    for x, y in ((0.801, 0.662), (0.208, 0.740), (0.700, 0.712), (0.168, 0.668)):
        cv.shape(ell(x, y, 0.019, 0.015), '#c8963c', bevel=0.006, gloss=0.5, shadow=0, outline=0.5)
    cv.over('#1a1c22', ell(0.803, 0.262, 0.012))
    cv.over('#8d8f98', ell(0.868, 0.325, 0.007))
    wing(cv, (0.545, 0.500), 1, 7, 0.44, wh, 0.058)
    return fin(cv, 'steel')
