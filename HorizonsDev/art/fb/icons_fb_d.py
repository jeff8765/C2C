"""FutureBuildings icons, list d: Jupiter and its moons (fb5, fb7), institutions of space habitats (fb6)."""
import math
import numpy as np
from scipy import ndimage as ndi
from paint import *
import kit as K
import kit_extra as X
import kit_people as KP
import kit_props as PR
import paint as PT
from kit_scenery import tile, samp, step, lerp3, dabs
from icons_r9_port import ghost

ICONS = {}


def reg(f):
    ICONS[f.__name__] = f
    return f


# ====================================================================================================== tools of this file
def f32(a):
    return np.asarray(a, np.float32)


def ramp(t, stops):
    """colours along t: stops = [(t, '#hex'), ...]"""
    p = [s[0] for s in stops]
    c = np.array([C(s[1]) for s in stops])
    return f32(np.stack([np.interp(t, p, c[:, i]) for i in range(3)], -1))


def row(beta, seed, freq, v=0.3):
    """a wavy profile across the picture (1 x W), mean 0, deviation 1"""
    return samp(tile(beta, seed), XN[:1] * freq, np.full_like(XN[:1], v))


def soft_step(x, w):
    return np.clip(x / w + 0.5, 0, 1)


def lit(h, light=(-0.55, -0.70, 0.55)):
    """lambert light of a height field h (in picture units)"""
    gy, gx = np.gradient(f32(h) * U)
    n = np.sqrt(gx * gx + gy * gy + 1)
    lx, ly, lz = light
    q = math.sqrt(lx * lx + ly * ly + lz * lz)
    return f32((-gx * lx - gy * ly + lz) / n / q)


def cumulus(cv, blobs, light='#fffaf0', shade='#d9b48e', seed=1, a=1.0, sun=(-0.60, -0.72, 0.42), fade=None, buds=8, k=0.012, soft=0.007, curl=1.0, edge=0.0040, deep=None):
    """heaped cloud from balls (x, y, r[, z]) that grow smaller buds on their upper side: one smooth height field, lit from the upper left; fade = (y0, y1): dissolves downwards"""
    rg = np.random.default_rng(int(seed * 101) + 7)
    B = []
    for b in blobs:
        x, y, r = b[:3]
        z = b[3] if len(b) > 3 else 0.0
        B.append((x, y, r, z))
        if buds and r > 0.028:
            p = rg.uniform(0, 1)
            for i in range(buds):
                an = math.radians(165 + (i + p) * 215.0 / buds)
                q, e = r * rg.uniform(0.26, 0.46), r * rg.uniform(0.70, 0.86)
                B.append((x + e * math.cos(an), y + e * math.sin(an), q, z + 0.30 * r))
    s1, s2 = (seed * 0.137) % 1, (seed * 0.311) % 1
    wx = XN + f32(0.006 * curl * samp(tile(1.6, 401), XN * 0.9 + s1, YN * 0.9 + s2))
    wy = YN + f32(0.006 * curl * samp(tile(1.6, 402), XN * 0.9 + s2, YN * 0.9 + s1))
    S = np.zeros((H, W), np.float64)
    g = 0.03 * curl
    for x, y, r, z in B:
        x0, x1 = max(0, int((x - r - g) * U)), min(W, int((x + r + g) * U) + 2)
        y0, y1 = max(0, int((y - r - g) * U)), min(H, int((y + r + g) * U) + 2)
        if x1 <= x0 or y1 <= y0:
            continue
        q = np.clip(1 - ((wx[y0:y1, x0:x1] - x) ** 2 + (wy[y0:y1, x0:x1] - y) ** 2) / (r * r), 0, 1)
        S[y0:y1, x0:x1] += np.exp(np.minimum((z * np.minimum(q * 4, 1) + r * np.sqrt(q)) / k, 60)) - 1
    h = f32(k * np.log1p(S))
    m = np.clip(blur(f32(h > 0.004), edge) * 1.5 - 0.25, 0, 1)
    l = lit(blur(h, soft), sun)
    ao = np.clip(blur(h, 0.030) - h, 0, 0.05) / 0.05
    t = np.clip(0.10 + 0.95 * l - 0.35 * ao, 0, 1)
    c = lerp3(shade, light, step(0.05, 0.95, t))
    if deep is not None:
        c = lerp3(f32(c), deep, step(0.45, 0.05, t) * 0.7)
    if fade:
        m = m * np.clip((fade[1] - YN) / (fade[1] - fade[0]), 0, 1)
    cv.over(f32(np.clip(c, 0, 1)), f32(m * a))
    return f32(m)


JOVE = [(0.0, '#f7e2c2'), (0.14, '#fff3df'), (0.28, '#e2ab78'), (0.42, '#a8522a'), (0.52, '#8a3d1e'), (0.62, '#c98050'), (0.76, '#f3d3a8'), (0.88, '#d99a66'), (1.0, '#f7e2c2')]
JUP = dict(base='#e6c096', bands=[(-0.82, -0.58, '#a8683c', 0.75), (-0.46, -0.22, '#fff0dc', 0.80), (-0.15, 0.10, '#ac5a2c', 0.85), (0.15, 0.38, '#fff0dc', 0.75), (0.48, 0.72, '#a8683c', 0.75)],
           spot=(0.32, 0.25, 0.24, 0.13, '#c23c24'))


def deck(cv, hz, stops=JOVE, seed=1.0, persp=0.34, bands=0.45, haze='#fdebd0', hk=0.035, swirl=1.0, relief=0.10, off=0.0, curve=0.0, dark=0.22):
    """the cloud tops of a giant planet seen from above: belts with eddies that shrink towards the horizon hz"""
    yh = hz + curve * (XN - 0.5) ** 2
    d = np.clip(YN - yh, 0, None)
    v = persp / (d + 0.050)
    u = (XN - 0.5) * v
    a, b = (seed * 0.173) % 1, (seed * 0.419) % 1
    w1 = samp(tile(1.9, 411), u * 0.085 + a, v * 0.085 + b)
    w2 = samp(tile(1.9, 413), u * 0.085 + b, v * 0.085 + a)
    uu, vv = u + 0.55 * swirl * w1, v + 0.55 * swirl * w2
    e = samp(tile(1.55, 412), uu * 0.20 + a, vv * 0.26 + b)
    t = (vv * bands + 0.075 * e + off) % 1.0
    h = 0.5 + 0.5 * np.cos(2 * math.pi * (t - 0.10)) + 0.35 * e
    gy, gx = np.gradient(h)
    sh = np.clip(-(gx * 0.6 + gy * 0.8) * 9.0 * relief, -0.5, 0.5) * np.clip(d / 0.08, 0, 1)
    c = ramp(t, stops) * (1 + 0.55 * sh)[..., None]
    c = c * (1 - dark * np.clip((d - 0.10) / 0.45, 0, 1))[..., None]
    c = lerp3(f32(np.clip(c, 0, 1)), haze, np.exp(-d / hk) * 0.92)
    cv.over(f32(np.clip(c, 0, 1)), f32(np.clip((YN - yh) * U / 1.5 + 0.5, 0, 1)))


def truss(p0, p1, w0, w1, n, lw=0.010, cross=True):
    """mask of a tapering lattice girder from p0 to p1"""
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0)
    nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    A, B = [], []
    for i in range(n + 1):
        t = i / float(n)
        w = 0.5 * (w0 + (w1 - w0) * t)
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        A.append((x + nx * w, y + ny * w))
        B.append((x - nx * w, y - ny * w))
    m = union(line(A, lw), line(B, lw))
    for i in range(n):
        m = union(m, line([A[i], B[i + 1]], lw * 0.7), line([A[i + 1], B[i + 1]], lw * 0.75))
        if cross:
            m = union(m, line([B[i], A[i + 1]], lw * 0.7))
    return m


def streak(cv, pts, col, w, glow=3.0, k=1.0, core='#ffffff'):
    """a glowing line of light"""
    m = line(pts, w, soft=0.9)
    cv.add(col, np.clip(blur(m, w * glow) * 1.5 * k, 0, 1))
    cv.add(col, np.clip(blur(m, w * 0.6) * 1.2 * k, 0, 1))
    cv.over(core, line(pts, w * 0.55, soft=0.9) * min(1.0, 0.95 * k))


def spark(cv, x, y, r, col='#ffffff', k=1.0, n=4, turn=0.0):
    """a small star of light"""
    dx, dy = (XN - x) / r, (YN - y) / r
    d = np.sqrt(dx * dx + dy * dy) + 1e-6
    an = np.arctan2(dy, dx) + turn
    sp = np.clip(1 - d / (0.18 + 0.82 * np.abs(np.cos(an * n / 2.0)) ** 14), 0, 1) ** 1.3
    cv.add(col, f32(np.clip(np.exp(-(d / 0.42) ** 2) * 0.8 * k, 0, 1)))
    cv.add('#ffffff', f32(np.clip(sp * k, 0, 1)))


def toon(cv, x, y, r, skin='#d8a47a', hair='#3a261a', style='short', mood=1, look=0.0, ol=0.5, beard=None, up=0.0):
    """a small face seen from the front that stays friendly at 64 pixels: big eyes, a smile, rosy cheeks"""
    q = lambda a, b: (x + (a + look * (1 - 0.5 * abs(a))) * r, y + (b + up) * r)
    dark = C(skin) * f32([0.42, 0.28, 0.26])
    ow = 0.007
    if style in ('long', 'bob'):
        lo = 1.55 if style == 'long' else 1.02
        cv.shape(KP.curve_m([(x + a * r, y + b * r) for a, b in ((0, -1.22), (-0.72, -1.05), (-1.14, -0.40), (-1.18, 0.4), (-1.02, lo), (-0.4, lo + 0.12), (0.4, lo + 0.12), (1.02, lo), (1.18, 0.4), (1.14, -0.40), (0.72, -1.05))]),
                 darken(hair, 0.15), bevel=0.3 * r, gloss=0.3, shadow=0.15, outline=ol, ow=ow)
    if style == 'bun':
        cv.shape(ell(x, y - 1.24 * r, 0.44 * r, 0.38 * r), hair, bevel=0.2 * r, gloss=0.4, shadow=0, outline=ol, ow=ow)
    cv.shape(union(ell(x - 0.95 * r, y + 0.10 * r, 0.17 * r, 0.25 * r), ell(x + 0.95 * r, y + 0.10 * r, 0.17 * r, 0.25 * r)), darken(skin, 0.08), bevel=0.1 * r, gloss=0.1, shadow=0, outline=ol, ow=ow)
    face = KP.curve_m([(x + a * r, y + b * r) for a, b in ((0, -1.06), (0.62, -0.90), (0.95, -0.30), (0.93, 0.30), (0.66, 0.82), (0.26, 1.06), (-0.26, 1.06), (-0.66, 0.82), (-0.93, 0.30), (-0.95, -0.30), (-0.62, -0.90))])
    cv.shape(face, skin, bevel=0.45 * r, gloss=0.2, shadow=0.15, outline=ol, ow=ow)
    cv.over('#e2604a', blur(union(ell(*q(-0.55, 0.36), 0.24 * r, 0.18 * r), ell(*q(0.55, 0.36), 0.24 * r, 0.18 * r)), 0.09 * r) * face * 0.42)
    if beard:
        b = KP.curve_m([(x + a * r, y + b_ * r) for a, b_ in ((-0.98, -0.05), (-0.70, 0.28), (-0.34, 0.34), (0, 0.26), (0.34, 0.34), (0.70, 0.28), (0.98, -0.05), (0.98, 0.62), (0.62, 1.22), (0, 1.52), (-0.62, 1.22), (-0.98, 0.62))])
        cv.shape(b, beard, bevel=0.3 * r, gloss=0.2, shadow=0.08, outline=ol * 0.8, ow=ow)
        cv.over(darken(beard, 0.35), line([q(-0.22, 0.56), q(0, 0.63), q(0.22, 0.56)], 0.11 * r) * 0.9)
    else:
        s = 0.10 if mood else 0.0
        if mood == 2:
            mth = ell(*q(0, 0.42), 0.37 * r, 0.40 * r) * f32(np.clip((YN - q(0, 0.42)[1]) * U + 0.5, 0, 1))
            cv.over('#6a1a1c', mth)
            cv.over('#ff8a7a', mth * ell(*q(0, 0.86), 0.24 * r, 0.16 * r))
            cv.over('#ffffff', mth * f32(np.clip((q(0, 0.53)[1] - YN) * U + 0.5, 0, 1)))
        else:
            cv.over(dark, line([q(-0.30, 0.56 - s), q(-0.15, 0.62), q(0, 0.64), q(0.15, 0.62), q(0.30, 0.56 - s)], 0.12 * r) * 0.9)
    cv.over(dark, blur(ell(*q(0.03, 0.27), 0.12 * r, 0.07 * r), 0.03 * r) * 0.5)
    e = 0.145 * r
    cv.over('#1c110c', union(ell(*q(-0.36, -0.02), e, 1.25 * e), ell(*q(0.36, -0.02), e, 1.25 * e)))
    cv.over('#ffffff', union(ell(*q(-0.41, -0.09), 0.4 * e), ell(*q(0.31, -0.09), 0.4 * e)))
    cv.over(mix(hair, '#1c120c', 0.35), union(line([q(-0.56, -0.31), q(-0.36, -0.38), q(-0.18, -0.31)], 0.09 * r), line([q(0.18, -0.31), q(0.36, -0.38), q(0.56, -0.31)], 0.09 * r)) * 0.85)
    if style != 'bald':
        fr = KP.curve_m([(x + a * r, y + b * r) for a, b in ((-1.04, 0.12), (-1.06, -0.50), (-0.62, -1.08), (0, -1.24), (0.62, -1.08), (1.06, -0.50), (1.04, 0.12), (0.84, -0.26), (0.52, -0.58), (-0.24, -0.66), (-0.66, -0.46), (-0.86, -0.20))])
        cv.shape(fr, hair, bevel=0.24 * r, gloss=0.4, shadow=0.06, outline=ol * 0.8, ow=ow)
    else:
        cv.shape(union(ell(x - 0.98 * r, y - 0.14 * r, 0.20 * r, 0.40 * r), ell(x + 0.98 * r, y - 0.14 * r, 0.20 * r, 0.40 * r)), hair, bevel=0.12 * r, gloss=0.2, shadow=0, outline=ol * 0.7, ow=ow)
    return face


# ====================================================================================================== Jupiter: clouds
@reg
def fb5_aerostat_anchorage():
    """a mooring mast that hangs from a balloon; the ship hooks on with its nose at the lower end"""
    cv = Canvas(7209)
    hz = 0.585
    cv.fill(vgrad('#7a3f24', '#fbe6c4', 0.0, hz))
    n = samp(tile(1.6, 420, sx=3.0), XN * 0.3, YN * 0.5)
    cv.over('#fff4de', np.clip(n - 0.4, 0, 1) * np.clip(1 - np.abs(YN - 0.42) / 0.22, 0, 1) * 0.4)
    deck(cv, hz, seed=2.3, bands=0.62)
    # --- balloon: cream and rust gores
    bx, by, rx, ry = 0.345, 0.275, 0.240, 0.205
    dx, dy = (XN - bx) / rx, (YN - by) / ry
    lon = np.arctan2(dx, np.sqrt(np.clip(1 - dx * dx - dy * dy, 0, 1)) + 1e-3)
    g = soft_step(np.sin(lon * 5.0 + 0.9), 0.35)
    # tower first (its head disappears in the net)
    tx = bx
    for a in (-0.205, -0.10, 0.10, 0.205):
        cv.over('#4a2c1c', line([(bx + a, by + ry * math.sqrt(max(0, 1 - (a / rx) ** 2)) - 0.01), (tx + a * 0.22, 0.555)], 0.009))
    mast = truss((tx, 0.560), (tx, 0.800), 0.085, 0.050, 5, 0.013)
    cv.shape(mast, '#6b4632', bevel=0.005, gloss=0.4, shadow=0.15, outline=0.5, ow=0.008)
    for y, w, h in ((0.565, 0.094, 0.040), (0.685, 0.062, 0.026)):
        cv.shape(rrect(tx - w, y - h / 2, tx + w, y + h / 2, h * 0.45), vgrad('#fff2da', '#b98a62', y - h / 2, y + h / 2), bevel=0.012, gloss=0.6)
        for k in range(-3, 4):
            if abs(k) * 0.024 < w - 0.02:
                cv.over('#5a2a14', ell(tx + k * 0.024, y + 0.002, 0.0070))
    env = ell(bx, by, rx, ry)
    cv.shape(env, lerp3('#f9ead0', '#c2572b', g), bevel=0.10, gloss=0.55, depth=1.2)
    cv.shape(ell(bx, by - ry + 0.006, 0.040, 0.014), '#8a4a2a', bevel=0.008, gloss=0.4, shadow=0)
    # --- the ship: blunt nose in the cone of the mast
    yy = 0.835
    hull = KP.curve_m([(0.400, yy), (0.455, yy - 0.052), (0.56, yy - 0.074), (0.72, yy - 0.070), (0.86, yy - 0.050), (0.895, yy), (0.86, yy + 0.042), (0.70, yy + 0.056), (0.54, yy + 0.054), (0.445, yy + 0.036)])
    cv.shape(poly([(0.735, yy - 0.055), (0.800, yy - 0.165), (0.885, yy - 0.165), (0.870, yy - 0.030)]), '#c2572b', bevel=0.014, gloss=0.4)
    cv.glow(ell(0.915, yy, 0.022, 0.030), '#7fe4ff', 0.035, 1.1)
    cv.over('#e8fbff', ell(0.905, yy, 0.020, 0.026))
    cv.shape(hull, vgrad('#ffffff', '#93a5b6', yy - 0.07, yy + 0.055), bevel=0.040, gloss=0.8)
    cv.over('#c2572b', hull * f32(np.abs(YN - (yy + 0.014)) < 0.0085) * 0.95)
    for x in (0.555, 0.610, 0.665, 0.720):
        cv.over('#1d3448', ell(x, yy - 0.026, 0.0125, 0.0135))
    cv.shape(poly([(0.448, yy - 0.040), (0.505, yy - 0.056), (0.512, yy - 0.020), (0.440, yy - 0.012)]), '#1d3448', bevel=0.008, gloss=0.9, shadow=0, outline=0.3)
    cv.shape(poly([(0.60, yy + 0.040), (0.76, yy + 0.040), (0.70, yy + 0.095), (0.63, yy + 0.095)]), '#a9b8c6', bevel=0.010, gloss=0.5)
    # docking collar of the mast
    cv.shape(union(rrect(tx - 0.036, 0.785, tx + 0.036, 0.905, 0.018), ell(tx + 0.030, yy, 0.030, 0.052)), '#8a4a2a', bevel=0.014, gloss=0.6)
    cv.glow(ell(tx + 0.0, 0.925, 0.012), '#ffd070', 0.02, 1.0)
    cv.over('#fff2c0', ell(tx, 0.922, 0.011))
    return fin(cv, 'copper')


@reg
def fb5_cloud_deck_habitat():
    """a village in a soap bubble among towers of cloud"""
    cv = Canvas(7210)
    cv.fill(vgrad('#5fa9da', '#fdf0d6', 0.0, 0.80))
    cumulus(cv, [(0.03, 0.27, 0.10), (0.13, 0.38, 0.12), (0.00, 0.46, 0.16), (0.95, 0.17, 0.09), (1.00, 0.30, 0.13), (0.88, 0.36, 0.11), (0.98, 0.50, 0.17), (0.82, 0.56, 0.13), (0.10, 0.60, 0.17), (0.30, 0.64, 0.13), (0.50, 0.70, 0.15), (0.70, 0.66, 0.14)],
            '#fffaf0', '#dfb892', seed=3)
    cx, cy, rx, ry = 0.50, 0.445, 0.360, 0.350
    ball = ell(cx, cy, rx, ry, soft=0.9)
    cv.over('#a9dcf4', ball * 0.50)
    # --- the floor: a bowl of earth with a green top
    fy = 0.585
    dy = (fy - cy) / ry
    fw = rx * math.sqrt(1 - dy * dy)
    bowl = ball * f32(YN > fy)
    cv.over(ramp((YN - fy) / (cy + ry - fy), [(0, '#9a6a42'), (0.35, '#7a4e30'), (0.8, '#59606c'), (1, '#8a96a6')]), bowl)
    top = ell(cx, fy, fw - 0.004, 0.078)
    n = samp(tile(1.4, 421), XN * 1.4, YN * 3.0)
    cv.over(f32(np.clip(ramp((YN - fy) / 0.16 + 0.5, [(0, '#a6dc6c'), (0.6, '#5cb84a'), (1, '#3c923c')]) * (1 + 0.07 * n)[..., None], 0, 1)), top)
    cv.over('#4a7a34', np.clip(top - shift(top, 0, -0.010), 0, 1) * 0.8)
    pond = ell(0.655, fy + 0.030, 0.062, 0.018)
    cv.over('#3fa8e6', pond)
    cv.over('#d8f4ff', ell(0.640, fy + 0.026, 0.030, 0.005) * 0.8)

    def house(x, b, w, h, wall, roof):
        cv.shape(rect(x - w / 2, b - h, x + w / 2, b), wall, bevel=0.008, gloss=0.1, shadow=0.25, outline=0.5, ow=0.007)
        cv.shape(poly([(x - w * 0.66, b - h + 0.004), (x, b - h - w * 0.62), (x + w * 0.66, b - h + 0.004)]), roof, bevel=0.010, gloss=0.2, shadow=0.1, outline=0.5, ow=0.007)
        cv.over('#7a4a2a', rect(x - w * 0.12, b - h * 0.62, x + w * 0.12, b))
    for x, b, s in ((0.245, 0.575, 0.110), (0.752, 0.572, 0.120), (0.60, 0.545, 0.09)):
        K.tree(cv, x, b, s)
    house(0.670, 0.565, 0.072, 0.047, '#fdf4e0', '#d8502c')
    # church tower in the middle
    cv.shape(rect(0.468, 0.395, 0.534, 0.575), '#fff8e8', bevel=0.010, gloss=0.1, shadow=0.25, outline=0.5, ow=0.007)
    cv.shape(poly([(0.454, 0.400), (0.501, 0.250), (0.548, 0.400)]), '#d8502c', bevel=0.012, gloss=0.3, shadow=0.1, outline=0.5, ow=0.007)
    cv.over('#4a6a8a', ell(0.501, 0.440, 0.016))
    house(0.375, 0.590, 0.100, 0.064, '#fdf4e0', '#e06a34')
    house(0.565, 0.602, 0.090, 0.058, '#ffe9b8', '#c8402a')
    K.tree(cv, 0.298, 0.612, 0.100)
    K.tree(cv, 0.462, 0.625, 0.074)
    for x in (0.40, 0.46, 0.52, 0.58):                                       # windows in the keel
        cv.over('#ffe9a0', rrect(x, 0.705, x + 0.030, 0.722, 0.006))
    # --- the skin: seams, rim, shine
    th = f32(np.clip(1 - np.sqrt(np.clip(((XN - cx) / rx) ** 2 + ((YN - cy) / ry) ** 2, 0, 1)), 0, 1))
    cv.add('#ffffff', ball * np.exp(-th / 0.055) * 0.62)
    for k in (0.42, 0.80):
        cv.add('#ffffff', ring(cx, cy, rx * k, ry, 0.006) * ball * f32(YN < fy - 0.02) * 0.28)
    cv.add('#ffffff', rot(ell(cx - 0.175, cy - 0.185, 0.100, 0.036, soft=3), 42, cx - 0.175, cy - 0.185) * 0.80)
    cv.add('#ffffff', ell(cx - 0.268, cy - 0.055, 0.014, 0.024, soft=2) * 0.7)
    cv.over('#3f7ba4', np.clip(ell(cx, cy, rx + 0.005, ry + 0.005) - ell(cx, cy, rx - 0.005, ry - 0.005), 0, 1) * 0.80)
    for s in (-1, 1):                                                        # drive pods
        x = cx + s * (rx + 0.010)
        cv.shape(rrect(x - 0.032, fy - 0.048, x + 0.032, fy + 0.014, 0.024), '#e8eef4', bevel=0.014, gloss=0.6)
        cv.over('#d8502c', rect(x - 0.031, fy - 0.023, x + 0.031, fy - 0.010) * 0.95)
    cumulus(cv, [(0.10, 0.93, 0.15), (0.27, 0.99, 0.13), (0.44, 1.04, 0.15), (0.90, 0.91, 0.16), (0.73, 0.99, 0.13), (0.58, 1.04, 0.13), (0.00, 0.83, 0.12), (1.02, 0.81, 0.11)], '#fffcf4', '#e2bc94', seed=8)
    return fin(cv, 'copper', vig=0.18)


@reg
def fb5_helium_three_scoop():
    """a flying mouth ploughs the cloud tops"""
    cv = Canvas(7211)
    K.space(cv, '#0a0608', neb='#3a1a10', nstars=70)
    hz = 0.440
    pal = [(0.0, '#e8812e'), (0.18, '#ffb35a'), (0.34, '#cf5a1a'), (0.50, '#8c2e0a'), (0.62, '#b8480f'), (0.80, '#f08a34'), (1.0, '#e8812e')]
    deck(cv, hz, pal, seed=5.0, bands=0.45, swirl=1.4, haze='#ffb566', hk=0.026, dark=0.25)
    cv.add('#ff9a40', np.exp(-np.abs(YN - hz) / 0.030) * f32(YN < hz) * 0.50)
    # --- the glowing furrow: from the mouth away to the right
    fur = KP.curve_m([(0.18, 0.780), (0.26, 0.700), (0.50, 0.664), (0.80, 0.620), (1.08, 0.592), (1.08, 0.642), (0.80, 0.722), (0.52, 0.830), (0.30, 0.900), (0.18, 0.870)])
    cv.add('#ff8a20', blur(fur, 0.050) * 0.65)
    cv.over('#7a2206', blur(fur, 0.008))
    inner = KP.curve_m([(0.22, 0.785), (0.30, 0.722), (0.52, 0.684), (0.80, 0.636), (1.08, 0.604), (1.08, 0.632), (0.80, 0.702), (0.53, 0.800), (0.32, 0.862), (0.22, 0.850)])
    cv.over('#ffa21e', blur(inner, 0.010))
    core = KP.curve_m([(0.25, 0.790), (0.34, 0.742), (0.54, 0.702), (0.80, 0.650), (1.08, 0.610), (1.08, 0.626), (0.80, 0.688), (0.54, 0.774), (0.36, 0.830), (0.26, 0.835)])
    cv.over('#fffce8', blur(core, 0.009))
    cv.glow(core, '#ffd070', 0.035, 0.75)
    # the wall of cloud at its near edge
    cumulus(cv, [(0.36, 0.965, 0.085), (0.475, 0.945, 0.080), (0.585, 0.912, 0.073), (0.685, 0.878, 0.066), (0.775, 0.846, 0.059), (0.855, 0.816, 0.053), (0.925, 0.790, 0.047), (0.99, 0.768, 0.044),
                 (0.56, 1.02, 0.10), (0.70, 0.985, 0.095), (0.83, 0.945, 0.088), (0.95, 0.905, 0.082)], '#ffd48a', '#b03c08', seed=9)
    # --- hull: a cone from the wide mouth to the engines
    mx, my, a, q = 0.315, 0.510, 28.0, 0.93
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    P = lambda u, v: (mx + (u * ca + v * sa) * q, my + (-u * sa + v * ca) * q)            # u backwards along the hull, v down
    cv.add('#5fd0ff', blur(poly([P(0.60, -0.055), P(0.90, 0.0), P(0.60, 0.055)]), 0.012) * 1.2)
    cv.over('#eafcff', blur(poly([P(0.60, -0.034), P(0.76, 0.0), P(0.60, 0.034)]), 0.006))
    cv.shape(poly([P(0.28, -0.10), P(0.52, -0.250), P(0.60, -0.250), P(0.58, -0.04)]), '#c9d2dc', bevel=0.014, gloss=0.6)      # fin
    body = KP.curve_m([P(0.0, -0.165), P(0.16, -0.150), P(0.36, -0.105), P(0.56, -0.075), P(0.62, -0.055), P(0.62, 0.055), P(0.56, 0.075), P(0.36, 0.105), P(0.16, 0.140), P(0.0, 0.165)], 5)
    vv = ((XN - mx) * sa + (YN - my) * ca) / q
    cv.shape(body, ramp(vv / 0.30 + 0.5, [(0, '#ffffff'), (0.45, '#dfe6ee'), (0.72, '#8c98a8'), (0.92, '#e8954a'), (1.0, '#ffb35a')]), bevel=0.05, gloss=0.8)
    s = ((XN - mx) * ca - (YN - my) * sa) / q
    for s0, w in ((0.27, 0.022), (0.33, 0.008)):
        cv.over('#2f7fd8', body * f32(np.clip(1 - np.abs(s - s0) / w + 0.5, 0, 1)) * f32(0.72 + 0.28 * (vv < 0)))
    cv.shape(KP.curve_m([P(0.40, -0.108), P(0.46, -0.150), P(0.54, -0.130), P(0.56, -0.080)]), '#17283c', bevel=0.012, gloss=0.9)      # cockpit
    cv.shape(poly([P(0.30, 0.085), P(0.50, 0.205), P(0.60, 0.195), P(0.58, 0.04)]), '#dfe6ee', bevel=0.014, gloss=0.6)          # near wing
    # --- the mouth
    lip = rot(ell(mx, my, 0.085 * q, 0.180 * q), a, mx, my)
    cv.shape(lip, '#f2f6fa', bevel=0.022, gloss=0.8)
    inn = rot(ell(mx, my, 0.062 * q, 0.150 * q), a, mx, my)
    cv.over(rgrad(mx + 0.02, my + 0.05, 0.16, '#fff2b0', '#6a1e06', 0.6), inn)
    for v in (-0.075, -0.025, 0.025, 0.075):                                 # vanes in the throat
        e = 0.062 * math.sqrt(1 - (v / 0.15) ** 2)
        cv.over('#2a0e06', line([P(-e, v), P(e, v)], 0.010) * inn * 0.85)
    cv.over('#2a0e06', np.clip(inn - shift(inn, 0.014, 0.004), 0, 1) * 0.7)
    # --- cloud that flies from the lower lip
    cumulus(cv, [(0.13, 0.775, 0.070), (0.215, 0.790, 0.080), (0.31, 0.805, 0.070), (0.385, 0.860, 0.055), (0.06, 0.835, 0.075), (0.115, 0.690, 0.036), (0.068, 0.735, 0.030), (0.175, 0.845, 0.080), (0.29, 0.885, 0.070)],
            '#fff0c4', '#d8601c', seed=5, fade=(0.90, 1.0))
    for x, y, r in ((0.085, 0.610, 0.018), (0.152, 0.630, 0.013), (0.048, 0.655, 0.012)):
        cumulus(cv, [(x, y, r)], '#fff0c4', '#f08a34', seed=6, buds=0)
    return fin(cv, 'copper')


@reg
def fb5_radiation_storm_shelter():
    """a warm round room with water in its wall, the storm outside"""
    cv = Canvas(7212)
    cv.fill(rgrad(0.5, 0.5, 0.75, '#1c3a7a', '#050a22', 0.8))
    rng = cv.rng
    cx, cy, R = 0.5, 0.515, 0.375
    ux, uy = math.cos(math.radians(33)), math.sin(math.radians(33))
    lm = Z()
    for i in range(74):                                                      # particles from the upper left
        v = -0.80 + 1.60 * (i + 0.5) / 74 + rng.uniform(-0.010, 0.010)
        s0 = rng.uniform(-0.78, 0.50)
        if abs(v) < R:                                                       # these end at the wall
            s0 = min(s0, -math.sqrt(R * R - v * v) - rng.uniform(0.10, 0.34))
        L = rng.uniform(0.13, 0.27)
        x, y = 0.5 - uy * v + ux * s0, 0.515 + ux * v + uy * s0
        lm = np.maximum(lm, line([(x, y), (x + ux * L, y + uy * L)], 0.0105) * rng.uniform(0.60, 1.0) * np.clip(((XN - x) * ux + (YN - y) * uy) / L, 0.08, 1))
    wall = ell(cx, cy, R)
    cv.add('#6fa4ff', np.clip(blur(lm, 0.010) * 1.4, 0, 1))
    cv.add('#ffffff', lm)
    # --- wall: steel, water, steel
    cv.glow(wall, '#3f7ae0', 0.03, 0.5)
    cv.shape(wall, '#8c9bb0', bevel=0.020, gloss=0.7)
    w0, w1 = ell(cx, cy, R - 0.022), ell(cx, cy, 0.278)
    water = sub(w0, w1)
    n = samp(tile(1.5, 430), XN * 1.1, YN * 1.1)
    rr = np.hypot(XN - cx, YN - cy)
    cv.over(ramp(np.clip((rr - 0.278) / 0.075 + 0.12 * n, 0, 1), [(0, '#0d4fb0'), (0.45, '#2f8fe6'), (0.75, '#7fd0ff'), (1, '#2a7fd0')]), water)
    for i in range(26):
        an, q = rng.uniform(0, 6.283), rng.uniform(0.292, 0.342)
        cv.add('#e8fbff', ell(cx + q * math.cos(an), cy + q * math.sin(an), rng.uniform(0.004, 0.0095)) * 0.75)
    for a0 in (200, 228, 252):
        cv.add('#ffffff', arc(cx, cy, 0.333, 0.333, a0, a0 + 17, 0.009) * 0.55)
    cv.shape(sub(ell(cx, cy, 0.290), ell(cx, cy, 0.262)), '#b4c0cf', bevel=0.010, gloss=0.7, shadow=0.25)
    for d_, r_ in ((-62, 0.036), (-41, 0.050), (-20, 0.040), (2, 0.056), (24, 0.042), (45, 0.052), (66, 0.036)):              # sparks where they strike
        an = math.radians(213 + d_)
        spark(cv, cx + R * math.cos(an), cy + R * math.sin(an), r_, '#bfe0ff', 1.0, turn=d_ * 0.1)

    # --- the room
    def sitter(x, y, r, coat, legs, skin, hair, style, look=0.0, beard=None, mood=1):
        b = y + 1.02 * r
        cv.shape(KP.curve_m([(x - 0.7 * r, b), (x - 1.35 * r, b + 0.45 * r), (x - 1.48 * r, b + 2.4 * r), (x, b + 2.75 * r), (x + 1.48 * r, b + 2.4 * r), (x + 1.35 * r, b + 0.45 * r), (x + 0.7 * r, b)]), coat, bevel=0.6 * r, gloss=0.2, outline=0.5, ow=0.008)
        for s in (-1, 1):
            cv.shape(KP.tube([(x + s * 0.55 * r, b + 2.35 * r), (x + s * 0.72 * r, b + 2.75 * r), (x + s * 0.70 * r, b + 4.4 * r)], (1.0 * r, 1.0 * r, 0.80 * r)), legs, bevel=0.3 * r, gloss=0.2, shadow=0.2, ow=0.008)
        toon(cv, x, y, r, skin, hair, style, mood=mood, look=look, beard=beard)

    def room():
        cv.fill(rgrad(0.5, 0.36, 0.42, '#ffe6a4', '#c4661e', 1.0))
        cv.over('#7a3a14', rect(0, 0.715, 1, 1))
        cv.shape(rect(0.1, 0.655, 0.9, 0.74), '#a4542a', bevel=0.014, gloss=0.2)
        cv.glow(ell(0.5, 0.292, 0.030, 0.020), '#fff2c0', 0.06, 1.0)
        cv.shape(ell(0.5, 0.290, 0.036, 0.016), '#fffbe6', bevel=0.008, gloss=0.2, shadow=0, outline=0.3)
        sitter(0.342, 0.470, 0.058, '#2f7f8c', '#2a3a52', '#e8b890', '#5a3018', 'bun', 0.16)
        sitter(0.660, 0.462, 0.060, '#5a7a3a', '#3a3230', '#8a5a3a', '#d8d4cc', 'bald', -0.16, beard='#e8e4dc')
        sitter(0.503, 0.436, 0.062, '#b8322a', '#2a3048', '#d89a6a', '#1c1410', 'short', 0.0)
        cx2, cy2, r2 = 0.505, 0.592, 0.048                                   # the child on the lap in the middle
        cv.shape(KP.curve_m([(cx2 - 0.7 * r2, cy2 + 0.9 * r2), (cx2 - 1.35 * r2, cy2 + 1.5 * r2), (cx2 - 1.3 * r2, cy2 + 3.0 * r2), (cx2 + 1.3 * r2, cy2 + 3.0 * r2), (cx2 + 1.35 * r2, cy2 + 1.5 * r2), (cx2 + 0.7 * r2, cy2 + 0.9 * r2)]), '#ffcf3a', bevel=0.02, gloss=0.2, ow=0.008)
        toon(cv, cx2, cy2, r2, '#e8b890', '#c87a2a', 'bob', mood=1)
        for s in (-1, 1):                                                    # arms round the child
            cv.shape(KP.tube([(0.503 + s * 0.080, 0.545), (0.503 + s * 0.092, 0.640), (0.503 + s * 0.030, 0.692)], (0.042, 0.040, 0.034)), '#b8322a', bevel=0.012, gloss=0.2, shadow=0.15, ow=0.008)
    inner = ell(cx, cy, 0.266)
    clipped(cv, inner, room)
    cv.mul(np.clip(inner - blur(ell(cx, cy, 0.250), 0.016), 0, 1), 0.55)
    return fin(cv, 'copper')


@reg
def fb5_magnetosphere_tether():
    """a cable across the field lines of Jupiter lights up along its whole length"""
    cv = Canvas(7213)
    K.space(cv, '#1c1858', neb='#4a34a8', nstars=60)
    px, py, pr = 0.04, 1.00, 0.430
    ex, ey = 0.648, -0.762                                                   # outwards along the magnetic equator = along the cable
    ax, ay = ey, -ex                                                         # the magnetic axis (up and to the left)
    lines_ = Z()
    for i, L in enumerate((0.565, 0.700, 0.845, 1.000, 1.165)):              # dipole field lines
        pts = []
        for th in np.linspace(math.radians(12), math.radians(168), 90):
            r = L * math.sin(th) ** 2
            pts.append((px + r * (math.cos(th) * ax + math.sin(th) * ex), py + r * (math.cos(th) * ay + math.sin(th) * ey)))
        k = 1.0 - 0.08 * i
        m = line(pts, 0.013, soft=1.0)
        cv.add('#3f6aff', np.clip(blur(m, 0.016) * 1.2 * k, 0, 1))
        cv.over(mix('#a8dcff', '#5a7cf4', i / 5.0), m * 0.95 * k)
    K.planet(cv, px, py, pr, 'jupiter', light=(0.30, -0.80), **dict(JUP, spot=(0.47, -0.40, 0.17, 0.10, '#c8341e')))
    K.planet(cv, 0.700, 0.800, 0.075, 'io', light=(-0.45, -0.60))
    # --- the cable
    a, b = (px + ex * 0.485, py + ey * 0.485), (px + ex * 1.130, py + ey * 1.130)
    cv.add('#ff9a30', np.clip(blur(line([a, b], 0.05), 0.045) * 0.85, 0, 1))
    streak(cv, [a, b], '#ffc048', 0.026, 1.6, 1.0, '#fffbe6')
    for i, L in enumerate((0.565, 0.700, 0.845, 1.000)):
        spark(cv, px + ex * L, py + ey * L, 0.070, '#ffe08a', 1.0, turn=0.4)
    # end bodies: a station above, a weight below
    an = math.degrees(math.atan2(a[1] - b[1], b[0] - a[0]))
    pan = union(rect(b[0] - 0.115, b[1] - 0.034, b[0] - 0.036, b[1] + 0.034), rect(b[0] + 0.036, b[1] - 0.034, b[0] + 0.115, b[1] + 0.034))
    cv.shape(rot(pan, an - 90, *b), '#3a74f0', bevel=0.008, gloss=0.8)
    cv.shape(rot(rrect(b[0] - 0.040, b[1] - 0.056, b[0] + 0.040, b[1] + 0.056, 0.016), an - 90, *b), '#eef2f8', bevel=0.014, gloss=0.7)
    cv.shape(ell(a[0], a[1], 0.040), '#e8edf4', bevel=0.022, gloss=0.9)
    cv.shape(ell(a[0], a[1], 0.016), '#ff9a30', bevel=0.005, gloss=0.5, shadow=0, outline=0.4)
    return fin(cv, 'copper')


def gas_ball(cv, x, y, r, col, seed, deep=None):
    """a glass globe with slowly turning coloured gas"""
    deep = deep if deep is not None else darken(col, 0.62)
    m = ell(x, y, r, soft=0.9)
    dx, dy = (XN - x) / r, (YN - y) / r
    d = np.sqrt(dx * dx + dy * dy)
    an = np.arctan2(dy, dx)
    tw = an + 2.6 * (1 - np.clip(d, 0, 1))
    n = samp(tile(1.7, 440 + seed), 0.5 + 0.22 * d * np.cos(tw), 0.5 + 0.22 * d * np.sin(tw))
    t = np.clip(0.52 + 0.34 * n - 0.10 * dy, 0, 1)
    c = lerp3(deep, col, step(0.15, 0.80, t))
    c = lerp3(f32(c), lighten(col, 0.72), step(0.72, 1.0, t) * 0.75)
    c = c * (1 - 0.42 * np.clip(d, 0, 1) ** 4)[..., None]
    cv.mul(blur(shift(m, 0.010, 0.018), 0.016), 0.45)
    cv.over(f32(np.clip(c, 0, 1)), m)
    cv.add(lighten(col, 0.45), f32(m * np.clip(d - 0.72, 0, 1) * np.clip(0.55 * dx + 0.75 * dy + 0.2, 0, 1)) * 2.2)     # light gathers opposite the lamp
    cv.over('#0c0806', np.clip(ell(x, y, r + 0.004) - ell(x, y, r - 0.006), 0, 1) * 0.55)
    cv.add('#ffffff', rot(ell(x - 0.38 * r, y - 0.46 * r, 0.30 * r, 0.15 * r, soft=1.6), 38, x - 0.38 * r, y - 0.46 * r) * 0.92)
    cv.add('#ffffff', ell(x - 0.64 * r, y - 0.10 * r, 0.05 * r, 0.09 * r, soft=1.2) * 0.7)


@reg
def fb5_jovian_volatiles_exchange():
    """four gases for sale"""
    cv = Canvas(7214)
    K.interior(cv, '#30120a', '#8a4024', 0.5, 0.35)
    for x in np.arange(-0.02, 1.1, 0.13):                                    # panelling
        cv.mul(rect(x, 0, x + 0.010, 0.80), 0.5)
        cv.add('#ffb080', rect(x + 0.010, 0, x + 0.016, 0.80) * 0.10)
    wx, wy, wr = 0.5, 0.305, 0.250
    cv.shape(ell(wx, wy, wr + 0.036), '#d9a640', bevel=0.020, gloss=0.8)
    win = ell(wx, wy, wr)
    keep = cv.img.copy()
    K.space(cv, '#0a0c24', nstars=60)
    K.planet(cv, wx + 0.005, wy + 0.010, 0.215, 'jupiter', light=(-0.45, -0.40), **dict(JUP, spot=(0.36, 0.16, 0.26, 0.15, '#c8341e')))
    a = win[..., None]
    cv.img = f32(keep * (1 - a) + cv.img * a)
    cv.mul(np.clip(win - ell(wx + 0.010, wy + 0.014, wr - 0.006, soft=4), 0, 1), 0.7)
    for k in range(8):
        an = math.radians(22.5 + 45 * k)
        cv.over('#7a4a10', ell(wx + (wr + 0.018) * math.cos(an), wy + (wr + 0.018) * math.sin(an), 0.0085))
    # --- the counter
    cv.shape(rect(-0.3, 0.815, 1.3, 1.02), vgrad('#7a3018', '#34100a', 0.83, 1.0), bevel=0.010, gloss=0.3)
    cv.shape(rrect(-0.3, 0.795, 1.3, 0.850, 0.012), vgrad('#c8683a', '#7a3018', 0.795, 0.85), bevel=0.014, gloss=0.8)
    for x in (0.19, 0.50, 0.81):
        cv.shape(rrect(x - 0.120, 0.885, x + 0.120, 1.10, 0.012), '#5a2212', bevel=0.012, depth=-1.0, gloss=0.3, shadow=0)
    brass = '#e2b04a'
    r = 0.106
    for i, (x, col) in enumerate(((0.170, '#f4f6fa'), (0.390, '#ff8a24'), (0.610, '#2f8cf0'), (0.830, '#a24ae8'))):
        y = 0.600
        cv.mul(blur(ell(x + 0.012, 0.812, 0.080, 0.014), 0.010), 0.55)
        cv.shape(union(poly([(x - 0.068, 0.812), (x + 0.068, 0.812), (x + 0.030, 0.780), (x - 0.030, 0.780)]), rect(x - 0.013, 0.700, x + 0.013, 0.79), ell(x, 0.745, 0.024, 0.016)), brass, bevel=0.012, gloss=0.8, ow=0.009)
        gas_ball(cv, x, y, r, col, i, deep='#8a94a4' if i == 0 else None)
        cv.shape(sub(ell(x, y + 0.040, 0.094, 0.086), ell(x, y + 0.012, 0.106, 0.092)), brass, bevel=0.010, gloss=0.8, shadow=0.15, ow=0.009)
        cv.shape(ell(x, y - r - 0.006, 0.020, 0.013), brass, bevel=0.007, gloss=0.8, shadow=0, ow=0.009)
    return fin(cv, 'copper')


@reg
def fb5_io_sulfur_works():
    """sulphur harvest under a volcano's umbrella"""
    cv = Canvas(7215)
    K.space(cv, '#080810', nstars=70)
    hz = 0.590
    vx = 0.690
    # --- the plume: a stem of hot gas that opens into an umbrella and rains down in veils
    rng = cv.rng
    yt, rx, ry = 0.120, 0.262, 0.175

    def ribs(n, share):
        f = 2 * math.pi * (rng.integers(0, 24, n) + rng.normal(0, 0.10, n) + 0.35) / 24
        return np.where(rng.random(n) < share, f, rng.uniform(0, 2 * math.pi, n))
    n = 95000                                                                # the canopy
    f, s = ribs(n, 0.55), rng.random(n) ** 0.75 * math.pi / 2
    x1 = vx + rx * np.sin(s) * np.cos(f) + rng.normal(0, 0.0035, n)
    y1 = yt + ry * (1 - np.cos(s)) + 0.030 * np.sin(s) * np.sin(f) + rng.normal(0, 0.0035, n)
    n = 62000                                                                # the veils below its rim
    f, q = ribs(n, 0.72), rng.exponential(0.42, n)
    x2 = vx + rx * np.cos(f) * (1.0 + 0.07 * q) + rng.normal(0, 0.003, n)
    y2 = yt + ry + 0.030 * np.sin(f) + 0.200 * q * (0.70 + 0.30 * np.sin(f * 5.0)) + rng.normal(0, 0.003, n)
    n = 60000                                                                # the stem
    t = rng.random(n)
    x3 = vx + rng.normal(0, 1, n) * (0.0125 + 0.024 * t ** 2.5)
    y3 = hz - (hz - yt - 0.012) * t
    X_, Y_ = np.concatenate([x1, x2, x3, x3]), np.concatenate([y1, y2, y3, y3])
    hst, _, _ = np.histogram2d(Y_ * U, X_ * U, bins=(H, W), range=((0, H), (0, W)))
    m = f32(1 - np.exp(-blur(f32(hst), 0.0042) * 0.062)) * f32(YN < hz + 0.004)
    cv.add('#4a6ae8', np.clip(blur(m, 0.022) * 0.75, 0, 1))
    cv.over(ramp(np.clip((YN - yt) / (hz - yt), 0, 1), [(0, '#f2f7ff'), (0.24, '#fff8dc'), (0.48, '#ffd45a'), (0.78, '#ff9226'), (1, '#ff4a10')]), np.clip(m * 1.12, 0, 0.98))
    # --- yellow plain with red and black patches
    w = samp(tile(1.6, 450), XN * 0.55 * 0.4 / (np.abs(YN - hz) + 0.22), 0.14 / (np.abs(YN - hz) + 0.10))
    gcol = ramp(np.clip((YN - hz) / (1 - hz), 0, 1), [(0, '#ffec92'), (0.3, '#f8d22e'), (1, '#cc921c')])
    gcol = lerp3(gcol, '#d8541c', step(0.55, 1.3, w) * 0.80)
    gcol = lerp3(gcol, '#fff6c0', step(0.5, 1.4, -w) * 0.60)
    cv.over(f32(np.clip(gcol, 0, 1)), f32(np.clip((YN - hz) * U / 1.5 + 0.5, 0, 1)))
    cv.over('#1c0c08', blur(ell(vx, hz + 0.026, 0.170, 0.024), 0.006) * 0.95)
    cv.over('#d8401c', blur(ell(vx, hz + 0.018, 0.112, 0.014), 0.004) * 0.95)
    cv.glow(ell(vx, hz + 0.008, 0.055, 0.010), '#ff7a20', 0.03, 1.2)
    cv.over('#fff0b0', ell(vx, hz + 0.010, 0.055, 0.008))
    for x_, y_, a, b in ((0.90, 0.72, 0.080, 0.018), (0.10, 0.655, 0.090, 0.014), (0.88, 0.90, 0.100, 0.024)):
        cv.over('#1a0e0a', blur(ell(x_, y_, a, b), 0.004) * 0.9)
    # --- the harvester on skids: drum, conveyor, hopper with the heap
    k, ox, oy = 0.80, 0.085, 0.920
    T = lambda x_, y_: (ox + (x_ - 0.095) * k, oy + (y_ - 0.905) * k)
    Q = lambda pts: [T(*p_) for p_ in pts]
    B = lambda x0, y0, x1, y1, r_: rrect(*T(x0, y0), *T(x1, y1), r_ * k)
    red, blk = '#b82a1c', '#2b2f38'
    cv.mul(blur(ell(*T(0.52, 0.905), 0.36 * k, 0.030), 0.016), 0.65)
    cv.shape(KP.curve_m(Q([(0.335, 0.605), (0.395, 0.490), (0.475, 0.405), (0.555, 0.375), (0.640, 0.420), (0.715, 0.510), (0.760, 0.605), (0.55, 0.625)])), '#ffe23a', bevel=0.045, gloss=0.3, shadow=0.3)
    for x_, y_, r_ in ((0.47, 0.455, 0.020), (0.55, 0.410, 0.018), (0.60, 0.490, 0.024), (0.51, 0.535, 0.022), (0.66, 0.515, 0.020), (0.42, 0.535, 0.018), (0.585, 0.560, 0.018)):
        cv.shape(regpoly(*T(x_, y_), r_, 6, x_ * 40), '#fff07a', bevel=0.008, gloss=0.4, shadow=0.25, outline=0.35, ow=0.006)
    cv.shape(poly(Q([(0.300, 0.585), (0.790, 0.585), (0.735, 0.785), (0.360, 0.785)])), vgrad(lighten(red, 0.15), darken(red, 0.25), 0.62, 0.81), bevel=0.020, gloss=0.5)
    cv.shape(B(0.285, 0.568, 0.805, 0.612, 0.012), lighten(red, 0.22), bevel=0.012, gloss=0.6, shadow=0.15)
    for x_ in (0.43, 0.545, 0.66):
        cv.mul(line(Q([(x_, 0.62), (x_ - (x_ - 0.545) * 0.12, 0.775)]), 0.013), 0.45)
    cv.shape(B(0.785, 0.590, 0.915, 0.780, 0.020), '#f0eadc', bevel=0.018, gloss=0.4)                                  # cabin at the rear
    cv.shape(B(0.808, 0.615, 0.894, 0.695, 0.012), '#ffd878', bevel=0.008, gloss=0.8, shadow=0, outline=0.6)
    cv.shape(B(0.335, 0.775, 0.885, 0.825, 0.0), blk, bevel=0.012, gloss=0.4)
    for x_ in (0.42, 0.60, 0.79):
        cv.shape(B(x_ - 0.014, 0.815, x_ + 0.014, 0.880, 0.0), '#4a505c', bevel=0.008, gloss=0.4)
    cv.shape(KP.tube(Q([(0.300, 0.840), (0.345, 0.888), (0.60, 0.892), (0.905, 0.890)]), (0.022, 0.027, 0.027, 0.025)), '#8a94a2', bevel=0.012, gloss=0.6)      # skid
    cv.shape(KP.tube(Q([(0.225, 0.760), (0.330, 0.600)]), (0.062, 0.054)), blk, bevel=0.016, gloss=0.4)                 # conveyor
    for t_ in (0.25, 0.5, 0.75):
        cv.shape(ell(*T(0.225 + 0.105 * t_, 0.760 - 0.160 * t_), 0.020, 0.015), '#ffe23a', bevel=0.008, gloss=0.3, shadow=0, outline=0.4)
    dr = T(0.200, 0.800)
    cv.shape(K.gear(dr[0], dr[1], 0.112 * k, 11, hole=0.0), '#4a505c', bevel=0.014, gloss=0.5)
    cv.shape(ell(dr[0], dr[1], 0.070 * k), red, bevel=0.018, gloss=0.5, shadow=0.15)
    cv.shape(ell(dr[0], dr[1], 0.024 * k), '#d8dee6', bevel=0.010, gloss=0.8, shadow=0.1)
    cumulus(cv, [(0.075, 0.905, 0.034), (0.118, 0.916, 0.040), (0.175, 0.922, 0.038), (0.228, 0.928, 0.028)], '#fff08a', '#d08a10', seed=7, k=0.006, soft=0.004, buds=5)
    return fin(cv, 'copper')


@reg
def fb5_europa_ocean_drill():
    """the probe breaks through the ice into the ocean"""
    cv = Canvas(7216)
    yb = 0.625                                                               # underside of the ice
    cv.fill(vgrad('#0d4a92', '#020a1c', yb - 0.05, 1.0))
    K_ = 0.140                                                               # surface
    n1 = samp(tile(1.6, 460), XN * 0.5, YN * 0.5)
    n2 = samp(tile(1.3, 461, sx=0.6), XN * 1.2, YN * 0.6)
    # --- ice: the cut face, layered white to blue
    und = yb + 0.022 * row(1.4, 462, 0.55, 0.31)
    ice = f32(np.clip((und - YN) * U / 1.6 + 0.5, 0, 1) * np.clip((YN - K_) * U / 1.6 + 0.5, 0, 1))
    t = np.clip((YN - K_) / (yb - K_) + 0.05 * n1, 0, 1)
    c = ramp(t, [(0, '#ffffff'), (0.35, '#e6f4fc'), (0.7, '#b4dcf2'), (1, '#6fb4e0')])
    c = c * (1 + 0.035 * n2)[..., None]
    sky = f32(np.clip((K_ - YN) * U / 1.6 + 0.5, 0, 1))
    cv.over(vgrad('#04081a', '#14244a', 0, K_), sky)
    cv.shape(ice, f32(np.clip(c, 0, 1)), bevel=0.018, gloss=0.3, shadow=0, outline=0.3)
    for pts in ([(0.10, 0.14), (0.145, 0.27), (0.115, 0.38), (0.165, 0.50)], [(0.90, 0.14), (0.84, 0.30), (0.875, 0.44), (0.82, 0.60)], [(0.72, 0.145), (0.745, 0.24), (0.715, 0.32)], [(0.245, 0.62), (0.270, 0.52), (0.245, 0.44)]):
        cv.over('#4f9ad0', line(pts, 0.011) * ice * 0.65)
        cv.add('#ffffff', shift(line(pts, 0.007), 0.009, 0.004) * ice * 0.5)
    for y in (0.235, 0.345, 0.47):
        cv.over('#9cc8e4', line([(x, y + 0.012 * math.sin(9 * x + y * 20)) for x in np.linspace(-0.1, 1.1, 30)], 0.007) * ice * 0.45)
    # --- the melt hole
    hx = 0.50
    hole = union(rect(hx - 0.084, K_ - 0.01, hx + 0.084, 0.60), KP.curve_m([(hx - 0.084, 0.48), (hx - 0.096, 0.58), (hx - 0.160, 0.690), (hx + 0.160, 0.690), (hx + 0.096, 0.58), (hx + 0.084, 0.48), (hx, 0.44)]))
    cv.over(ramp(np.clip((YN - K_) / 0.55, 0, 1), [(0, '#0f5aa6'), (0.6, '#0d4c96'), (1, '#0c4488')]), hole * f32(YN < 0.68))
    cv.over('#dff6ff', np.clip(hole - shift(hole, 0.014, 0), 0, 1) * f32(YN < 0.60) * 0.25)
    cv.mul(np.clip(hole - shift(hole, -0.016, 0), 0, 1) * f32(YN < 0.60), 0.5)
    # --- light from the probe in the water
    cone = poly([(hx - 0.05, 0.74), (hx + 0.05, 0.74), (hx + 0.44, 1.06), (hx - 0.44, 1.06)], soft=8)
    cv.add('#ffc45a', cone * np.clip(1.15 - (YN - 0.74) / 0.34, 0, 1) * 0.62)

    def block(x, y, s, r_):                                                  # broken ice that tumbles down: a lit top, a front, a side
        c_, q_ = math.cos(r_), math.sin(r_)
        R = lambda u, v: (x + (u * c_ - v * q_) * s, y + (u * q_ + v * c_) * s)
        out = [R(-1.0, -0.35), R(-0.25, -0.95), R(0.95, -0.55), R(1.05, 0.35), R(0.30, 1.0), R(-0.80, 0.60)]
        cv.shape(poly(out), '#8fc6ea', bevel=0.010, gloss=0.5, shadow=0.25, outline=0.6)
        cv.over('#ffffff', poly([out[0], out[1], out[2], R(0.20, -0.08)]) * 0.92)
        cv.over('#c2e4f8', poly([out[0], R(0.20, -0.08), out[4], out[5]]) * 0.92)
    for x, y, s, r_ in ((0.310, 0.735, 0.058, 0.2), (0.700, 0.725, 0.064, 0.5), (0.215, 0.855, 0.034, -0.3), (0.795, 0.845, 0.040, 0.9), (0.625, 0.865, 0.026, -0.5), (0.385, 0.875, 0.024, 0.6)):
        block(x, y, s, r_)
    # --- cable and probe
    cv.shape(rect(hx - 0.013, 0.02, hx + 0.013, 0.42), '#ffb23a', bevel=0.006, gloss=0.5, shadow=0.2, outline=0.5, ow=0.008)
    body = union(rrect(hx - 0.066, 0.375, hx + 0.066, 0.700, 0.030), ell(hx, 0.690, 0.066, 0.120))
    cv.glow(ell(hx, 0.77, 0.080, 0.060), '#ff9a30', 0.06, 1.4)
    cv.shape(body, hgrad('#f4f8fc', '#5f7084', hx - 0.066, hx + 0.066), bevel=0.034, gloss=0.8)
    for y in (0.450, 0.610):
        cv.over('#1c2c40', body * f32(np.abs(YN - y) < 0.0095))
    cv.shape(rrect(hx - 0.038, 0.490, hx + 0.038, 0.570, 0.016), '#58e0ff', bevel=0.010, gloss=0.9, shadow=0, outline=0.6)
    nose = body * f32(np.clip((YN - 0.685) * U / 1.5, 0, 1))
    cv.over(ramp(np.clip((YN - 0.685) / 0.125, 0, 1), [(0, '#ff5a14'), (0.5, '#ffa83a'), (1, '#fff6d0')]), nose)
    cv.add('#fff2c0', blur(ell(hx, 0.785, 0.038, 0.028), 0.012) * 0.9)
    for x, y, r in ((0.395, 0.655, 0.012), (0.610, 0.640, 0.014), (0.585, 0.44, 0.009), (0.425, 0.33, 0.010), (0.570, 0.27, 0.011), (0.435, 0.22, 0.008)):       # bubbles
        cv.add('#dff8ff', ring(x, y, r, r, 0.006) * 0.9)
    # --- the rig on the ice
    rig = union(line([(hx - 0.150, K_ + 0.004), (hx - 0.026, 0.02)], 0.016), line([(hx + 0.150, K_ + 0.004), (hx + 0.026, 0.02)], 0.016), line([(hx - 0.100, 0.093), (hx + 0.100, 0.093)], 0.012))
    cv.shape(rig, '#ff9a2a', bevel=0.007, gloss=0.5, shadow=0.2)
    return fin(cv, 'copper')


def worm_plume(cv, x, y, s):
    """the red feather of a tubeworm: two broad vanes with fine barbs on both sides of a pale stalk"""
    T = lambda u, v: (x + u * s, y - v * s)
    for g in (-1, 1):
        m = KP.curve_m([T(*p) for p in ((-0.004 * g, -0.004), (0.030 * g, 0.012), (0.054 * g, 0.052), (0.054 * g, 0.096), (0.034 * g, 0.132), (0.012 * g, 0.122), (0.002 * g, 0.080))])
        cv.shape(m, vgrad('#ff4a30', '#b80f14', y - 0.13 * s, y), bevel=0.022 * s, gloss=0.4, shadow=0.25, outline=0.5, ow=0.008)
        b = Z()
        for v in (0.012, 0.032, 0.052, 0.072, 0.092):
            b = union(b, line([T(0.004 * g, v), T(0.030 * g, v + 0.016), T(0.056 * g, v + 0.040)], 0.0062 * s))
        cv.over('#ff9a7a', b * m * 0.62)
    cv.shape(KP.tube([T(0, 0.0), T(0, 0.105)], (0.020 * s, 0.010 * s)), '#ffe0c8', bevel=0.006 * s, gloss=0.3, shadow=0.15, outline=0.4, ow=0.006)


@reg
def fb5_europa_hydrothermal_farm():
    """rows of tubeworms by the black smokers"""
    cv = Canvas(7217)
    cv.fill(vgrad('#1258a0', '#04183a', 0.0, 0.80))
    cv.add('#3f9ad8', np.clip(1 - np.hypot((XN - 0.68) / 0.55, (YN - 0.20) / 0.40), 0, 1) * 0.30)
    hz = 0.545
    # --- far smokers
    for x, b, s in ((0.115, 0.565, 0.75), (0.275, 0.600, 1.05)):
        smoke = []
        for i in range(8):
            t = i / 7.0
            smoke.append((x + 0.030 * s * math.sin(t * 6 + x * 9) + 0.10 * s * t * t, b - s * (0.235 + 0.42 * t), s * (0.030 + 0.080 * t)))
        cumulus(cv, smoke, '#6a7c98', '#0a0d18', seed=3 + int(x * 10), a=0.97, k=0.007, soft=0.006)
        ch = KP.curve_m([(x - 0.085 * s, b + 0.01), (x - 0.055 * s, b - 0.075 * s), (x - 0.060 * s, b - 0.130 * s), (x - 0.034 * s, b - 0.190 * s), (x - 0.030 * s, b - 0.235 * s), (x + 0.028 * s, b - 0.235 * s),
                         (x + 0.030 * s, b - 0.180 * s), (x + 0.056 * s, b - 0.140 * s), (x + 0.048 * s, b - 0.080 * s), (x + 0.095 * s, b + 0.01)])
        cv.shape(ch, '#6a5850', bevel=0.022 * s, gloss=0.3)
        cv.glow(ell(x, b - 0.234 * s, 0.028 * s, 0.009 * s), '#ff7a2a', 0.022, 1.3)
        cv.over('#ffd890', ell(x, b - 0.234 * s, 0.024 * s, 0.008 * s))
    # --- sea floor
    n = samp(tile(1.4, 470), XN * 1.0, YN * 2.2)
    gc = ramp(np.clip((YN - hz) / (1 - hz), 0, 1), [(0, '#1d4a72'), (0.4, '#2a5884'), (1, '#1a3350')]) * (1 + 0.10 * n)[..., None]
    prof = hz + 0.02 + 0.010 * row(1.8, 471, 0.4, 0.2)
    cv.over(f32(np.clip(gc, 0, 1)), f32(np.clip((YN - prof) * U / 2 + 0.5, 0, 1)))
    # --- lamp of the submersible
    sx, sy, sr = 0.690, 0.235, 0.130
    beam = poly([(sx - 0.075, sy + 0.075), (sx - 0.005, sy + 0.105), (0.74, 0.90), (0.12, 0.82)], soft=7)
    cv.add('#fff0b8', beam * np.clip(1.1 - (YN - sy) / 0.75, 0, 1) * 0.50)
    cv.add('#fff0b8', blur(ell(0.43, 0.80, 0.27, 0.080), 0.03) * 0.40)
    # --- the rows: white tubes, red feather plumes
    for y, s, x0, dx in ((0.630, 0.62, 0.435, 0.085), (0.735, 0.90, 0.130, 0.123), (0.905, 1.32, 0.115, 0.193)):
        k, x = 0, x0
        while x < 0.97:
            h = s * (0.092 + 0.012 * math.sin(k * 2.1 + y * 30))
            w = s * 0.036
            sw = 0.012 * s * math.sin(k * 1.7 + y * 20)
            cv.mul(blur(ell(x + 0.01, y + 0.004, 0.034 * s, 0.009 * s), 0.006), 0.5)
            cv.shape(KP.tube([(x, y), (x + sw * 0.4, y - h * 0.6), (x + sw, y - h)], (w * 1.05, w, w * 1.15)), '#f6eedc', bevel=0.012 * s, gloss=0.3, shadow=0.15, outline=0.5, ow=0.008)
            tx, ty = x + sw, y - h + 0.004
            worm_plume(cv, tx, ty, s)
            x += dx
            k += 1
    # --- the round submersible
    cv.shape(union(rect(sx + 0.10, sy - 0.022, sx + 0.185, sy + 0.022), rrect(sx + 0.165, sy - 0.060, sx + 0.200, sy + 0.060, 0.012)), '#c88a10', bevel=0.012, gloss=0.5)
    cv.shape(rrect(sx - 0.045, sy - 0.175, sx + 0.050, sy - 0.090, 0.020), '#e0a020', bevel=0.016, gloss=0.6)
    cv.shape(ell(sx, sy, sr, sr * 0.96), '#ffc22e', bevel=0.075, gloss=0.8)
    cv.shape(ell(sx - 0.030, sy - 0.005, 0.078), '#8a94a0', bevel=0.016, gloss=0.8, shadow=0.1)
    cv.shape(ell(sx - 0.030, sy - 0.005, 0.060), rgrad(sx - 0.04, sy - 0.03, 0.09, '#a8ecff', '#1a5a8a'), bevel=0.018, gloss=0.9, shadow=0, outline=0.5)
    toon(cv, sx - 0.034, sy + 0.010, 0.038, '#e8b890', '#4a2a18', 'short', ol=0.3)
    cv.add('#ffffff', rot(ell(sx - 0.058, sy - 0.040, 0.024, 0.009, soft=1.4), 40, sx - 0.058, sy - 0.040) * 0.75)
    cv.shape(KP.tube([(sx - 0.085, sy + 0.125), (sx + 0.080, sy + 0.125)], (0.026, 0.026)), '#6a7684', bevel=0.010, gloss=0.5)
    cv.shape(ell(sx - 0.075, sy + 0.088, 0.026), '#fffbe0', bevel=0.010, gloss=0.5, shadow=0.1)
    cv.glow(ell(sx - 0.075, sy + 0.088, 0.022), '#fff2b0', 0.030, 1.0)
    return fin(cv, 'copper')


def many(items):
    """one mask from many small ellipses (x, y, a, b)"""
    im, d = PT._new()
    for x, y, a, b in items:
        d.ellipse([PT._px(x - a), (y - b) * U, PT._px(x + a), (y + b) * U], fill=255)
    return PT._arr(im)


def clipped(cv, m, fn):
    """fn() paints, only the part inside the mask m stays"""
    keep = cv.img.copy()
    fn()
    a = np.clip(m, 0, 1)[..., None]
    cv.img = f32(keep * (1 - a) + cv.img * a)


def aurora(cv, curtains, seed=1, k=1.0):
    """folded curtains of light: every curtain = (x0, x1, fold, turns, y, wave, height, strength, colours); returns the light that was added"""
    rg = np.random.default_rng(seed)
    out = np.zeros((H, W, 3), np.float32)
    ys = YN[:, 0]
    for x0, x1, fold, turns, y, wave, hgt, a, cols in curtains:
        n = 2600
        s = np.linspace(0, 1, n)
        p = rg.uniform(0, 6.28, 3)
        x = x0 + (x1 - x0) * s + fold * np.sin(2 * math.pi * turns * s + p[0]) + 0.35 * fold * np.sin(2 * math.pi * turns * 2.3 * s + p[1])
        yb = y + wave * np.sin(2 * math.pi * turns * s + p[0] + 1.2) + 0.3 * wave * np.sin(2 * math.pi * turns * 1.7 * s + p[2])
        ray = np.interp(s, np.linspace(0, 1, 110), rg.random(110)) * 0.8 + np.interp(s, np.linspace(0, 1, 34), rg.random(34)) * 0.6
        hh = hgt * (0.75 + 0.5 * np.interp(s, np.linspace(0, 1, 26), rg.random(26)))
        t = (yb[:, None] - ys[None]) / hh[:, None]
        pr = np.where(t > 0, (1 - np.exp(-t * 55)) * np.exp(-t * 1.25) * np.clip(1.15 - t, 0, 1), 0) * (0.15 + ray ** 2)[:, None]
        c = ramp(np.clip(t, 0, 1), cols) * pr[..., None]
        col = np.round(x * (U - 1)).astype(int)
        ok = (col >= 0) & (col < W)
        q = np.zeros((W, H, 3), np.float32)
        np.add.at(q, col[ok], f32(c[ok]))
        out += q.transpose(1, 0, 2) * a * W / n
    out = np.stack([ndi.gaussian_filter1d(out[..., i], 1.6, axis=1) for i in range(3)], -1)
    soft = np.stack([blur(out[..., i], 0.022) for i in range(3)], -1)
    light = np.clip((out * 0.85 + soft * 0.55) * k, 0, 1)
    cv.img = f32(1 - (1 - cv.img) * (1 - light))
    return f32(light)


@reg
def fb5_ganymede_magnetic_haven():
    """domes in the ice, over them the aurora of a moon with a field of its own"""
    cv = Canvas(7218)
    hz = 0.655
    cv.fill(vgrad('#050a22', '#0f2f4a', 0.0, hz))
    K.stars(cv, 80)
    K.planet(cv, 0.180, 0.200, 0.085, 'jupiter', **dict(JUP, spot=None))
    green = [(0.0, '#d8ffe0'), (0.06, '#5cff9a'), (0.35, '#26e08a'), (0.58, '#5a8ae0'), (0.78, '#e04ac8'), (1.0, '#a02a9a')]
    rose = [(0.0, '#ffe0f4'), (0.10, '#ff7ad0'), (0.5, '#c83ab8'), (1.0, '#5a2a9a')]
    L = aurora(cv, [(0.25, 1.15, 0.10, 2.0, 0.455, 0.045, 0.42, 0.60, rose), (-0.15, 1.10, 0.115, 2.4, 0.580, 0.050, 0.56, 1.05, green)], seed=12, k=1.05)
    # --- the ice plain mirrors the light
    g = ramp(np.clip((YN - hz) / (1 - hz), 0, 1), [(0, '#8cc8d2'), (0.30, '#47869c'), (1, '#1a3c58')])
    n = samp(tile(1.5, 480, sx=2.6), XN * 0.7, YN * 2.6)
    cv.over(f32(np.clip(g * (1 + 0.10 * n)[..., None], 0, 1)), f32(np.clip((YN - hz) * U / 1.5 + 0.5, 0, 1)))
    h = int(hz * H)
    mir = np.zeros_like(L)
    k = H - h
    src = L[max(0, h - 2 * k):h][::-1][::2]
    mir[h:h + len(src)] = src
    mir = np.stack([blur(mir[..., i], 0.012) for i in range(3)], -1)
    cv.img = f32(1 - (1 - cv.img) * (1 - np.clip(mir * 0.75, 0, 1)))
    for pts in ([(-0.05, 0.722), (0.30, 0.700), (0.70, 0.716), (1.05, 0.694)], [(-0.05, 0.935), (0.35, 0.970), (0.72, 0.945), (1.05, 0.985)]):       # grooves
        cv.mul(line(pts, 0.010) * f32(YN > hz), 0.35)
        cv.add('#a8ffd8', shift(line(pts, 0.006), 0, 0.008) * 0.25)

    def dome(cx, base, rx, ry, lamps):
        cv.mul(blur(ell(cx + 0.02, base + 0.006, rx * 1.12, 0.022), 0.010), 0.55)
        m = ell(cx, base, rx, ry) * band(-1, base)
        cv.shape(m, vgrad('#e6f6f4', '#4f6a86', base - ry, base), bevel=ry * 0.45, gloss=0.5, shadow=0.2, outline=0.6)
        for f_ in (0.36, 0.76):
            cv.mul(arc(cx, base, rx * f_, ry * 0.99, 180, 360, 0.0075) * m, 0.32)
        cv.over('#8affc0', np.clip(m - shift(m, 0.0, 0.014), 0, 1) * 0.55)
        cv.shape(rrect(cx - rx * 1.05, base - 0.016, cx + rx * 1.05, base + 0.014, 0.012), '#9ab4c4', bevel=0.010, gloss=0.4, shadow=0.15)
        for x in np.linspace(-0.70, 0.70, lamps):
            y = base - ry * 0.42 * math.sqrt(1 - x * x * 0.7)
            cv.glow(ell(cx + x * rx, y, 0.013, 0.015), '#ffb040', 0.014, 0.9)
            cv.over('#ffe9a0', rrect(cx + x * rx - 0.016, y - 0.020, cx + x * rx + 0.016, y + 0.020, 0.008))
    dome(0.845, 0.775, 0.170, 0.130, 3)
    dome(0.130, 0.785, 0.150, 0.112, 3)
    dome(0.435, 0.890, 0.295, 0.235, 5)
    cv.shape(union(rect(0.390, 0.812, 0.480, 0.905), ell(0.435, 0.812, 0.045, 0.040)), '#c8dce4', bevel=0.010, gloss=0.4, shadow=0.2)
    cv.glow(rect(0.408, 0.822, 0.462, 0.905), '#ffb040', 0.024, 0.9)
    cv.over('#fff0b8', union(rect(0.408, 0.824, 0.462, 0.905), ell(0.435, 0.824, 0.027, 0.025)))

    def walker(x, base, s, col, arm):                                       # two who came out to look
        m, h1, h2, (hx, hy), hr = KP.mask_fig(x, base, s, 1, arm, 8, 0.02)
        cv.shape(m, col, bevel=0.010, gloss=0.3, shadow=0.3, outline=0.6, ow=0.008)
        cv.shape(ell(hx, hy, hr * 1.45), '#f2f8fa', bevel=0.010, gloss=0.6, shadow=0, outline=0.6, ow=0.008)
        cv.over(vgrad('#4a78b0', '#0c1830', hy - hr * 0.7, hy + hr * 0.6), rrect(hx - hr * 0.50, hy - hr * 0.68, hx + hr * 1.36, hy + hr * 0.50, hr * 0.45))
        cv.over('#e8fff6', line([(hx + hr * 0.05, hy - hr * 0.42), (hx + hr * 0.85, hy - hr * 0.42)], hr * 0.22) * 0.85)
    walker(0.795, 0.942, 0.225, '#ff7a2a', 150)
    walker(0.898, 0.945, 0.155, '#ffd04a', 10)
    return fin(cv, 'copper')


@reg
def fb5_callisto_staging_yard():
    """five ships on their tails, waiting"""
    cv = Canvas(7219)
    hz = 0.690
    cv.fill(vgrad('#0b111d', '#3a4a5e', 0.0, hz))
    K.stars(cv, 70, region=lambda x, y: y < 0.62)
    n = samp(tile(1.4, 490), XN * 0.9 * 0.5 / (np.abs(YN - hz) + 0.3), YN * 2.0)
    g = ramp(np.clip((YN - hz) / (1 - hz), 0, 1), [(0, '#8b97a6'), (0.35, '#5e6876'), (1, '#2c333d')]) * (1 + 0.10 * n)[..., None]
    cv.over(f32(np.clip(g, 0, 1)), f32(np.clip((YN - hz - 0.004 * row(1.6, 491, 0.6)) * U / 1.5 + 0.5, 0, 1)))
    PR.craters(cv, [(0.08, 0.745, 0.055, 0.012), (0.44, 0.730, 0.045, 0.009), (0.93, 0.760, 0.050, 0.012), (0.33, 0.925, 0.105, 0.030), (0.72, 0.905, 0.080, 0.022), (0.92, 0.945, 0.070, 0.022)])
    # --- floodlights: two masts at the sides, soft shafts across the row
    for x, y, tx in ((0.105, 0.290, 0.62), (0.900, 0.250, 0.36)):
        d = 1 if tx > x else -1
        cone = poly([(x, y - 0.012), (x, y + 0.012), (tx - d * 0.38, 0.94), (tx + d * 0.30, 0.80)], soft=9)
        cv.add('#dfeaff', cone * np.clip(1.15 - np.abs(XN - x) / 0.85, 0, 1) * 0.42)

    def ship(x, b, h, w, prof, col, trim, stripes, fins, ports, nose=None):
        """prof = [(height, half width), ...] from the tail to the nose"""
        cv.mul(blur(ell(x + 0.03 * h, b + 0.008, w * 1.5, 0.014 + 0.012 * h), 0.008), 0.65)
        pts = [(x - w * q, b - h * t) for t, q in prof] + [(x + w * q, b - h * t) for t, q in reversed(prof)]
        m = KP.curve_m(pts, 5)
        if fins:
            fw, fh = fins
            for s in (-1, 1):
                cv.shape(poly([(x + s * w * 0.75, b - h * (0.10 + fh)), (x + s * w * (1 + fw), b - h * 0.08), (x + s * w * (1 + fw * 1.05), b + 0.012), (x + s * w * 0.6, b - h * 0.05)]), darken(trim, 0.08 if s < 0 else 0.35), bevel=0.010, gloss=0.4, shadow=0.2)
        cv.shape(poly([(x - w * 0.50, b - h * 0.05), (x + w * 0.50, b - h * 0.05), (x + w * 0.66, b + 0.004), (x - w * 0.66, b + 0.004)]), '#2a2f38', bevel=0.008, gloss=0.5, shadow=0)
        cv.shape(m, hgrad(lighten(col, 0.35), darken(col, 0.45), x - w, x + w), bevel=w * 0.55, gloss=0.7, shadow=0.25)
        for t0, t1 in stripes:
            cv.over(hgrad(lighten(trim, 0.15), darken(trim, 0.40), x - w, x + w), m * f32(np.clip((b - h * t0 - YN) * U + 0.5, 0, 1) * np.clip((YN - b + h * t1) * U + 0.5, 0, 1)) * 0.95)
        for t, r in ports:
            cv.shape(ell(x, b - h * t, r), '#ffe2a0', bevel=0.005, gloss=0.6, shadow=0, outline=0.8, ow=0.009)
        if fins:
            cv.shape(poly([(x - 0.007, b - h * (0.06 + fins[1])), (x + 0.007, b - h * (0.06 + fins[1])), (x + 0.010, b + 0.014), (x - 0.010, b + 0.014)]), trim, bevel=0.005, gloss=0.4, shadow=0.1)
    # small to large, from both sides of the tall one
    ship(0.565, 0.790, 0.500, 0.068, [(0.02, 0.62), (0.10, 0.95), (0.35, 1.0), (0.62, 0.92), (0.84, 0.55), (0.97, 0.12)], '#e8e4da', '#e08a2a', ((0.18, 0.25), (0.78, 1.0)), (0.75, 0.16), ((0.62, 0.021), (0.48, 0.016)))
    ship(0.735, 0.800, 0.370, 0.090, [(0.03, 0.60), (0.12, 1.0), (0.45, 1.05), (0.70, 0.96), (0.88, 0.62), (0.98, 0.20)], '#cdd8e4', '#3f9a5a', ((0.30, 0.40),), None, ((0.68, 0.022), (0.545, 0.0)))
    for s in (-1, 1):                                                        # its landing legs
        cv.shape(KP.tube([(0.735 + s * 0.070, 0.745), (0.735 + s * 0.116, 0.806)], (0.016, 0.014)), '#8a96a4', bevel=0.006, gloss=0.5, shadow=0.2)
    ship(0.212, 0.815, 0.430, 0.062, [(0.02, 0.70), (0.10, 1.0), (0.40, 0.92), (0.66, 0.74), (0.86, 0.42), (0.98, 0.08)], '#e4e8ee', '#2f6fd0', ((0.12, 0.17), (0.72, 1.0)), (1.10, 0.24), ((0.56, 0.018),))
    ship(0.385, 0.850, 0.700, 0.078, [(0.02, 0.66), (0.08, 0.98), (0.30, 1.0), (0.55, 0.94), (0.76, 0.70), (0.90, 0.36), (0.99, 0.05)], '#f4f2ee', '#c8322a', ((0.14, 0.19), (0.42, 0.46), (0.80, 1.0)), (0.85, 0.15), ((0.66, 0.022), (0.57, 0.018)))
    ship(0.868, 0.866, 0.235, 0.047, [(0.04, 0.80), (0.20, 1.05), (0.50, 0.95), (0.80, 0.55), (0.98, 0.12)], '#ffd04a', '#5a5f6a', ((0.10, 0.20),), (0.55, 0.20), ((0.58, 0.020),))
    for x, y in ((0.105, 0.290), (0.900, 0.250)):
        d = 1 if x < 0.5 else -1
        cv.shape(rect(x - 0.008, y, x + 0.008, 0.800), '#6a7684', bevel=0.005, gloss=0.4, shadow=0.15)
        cv.shape(rot(rrect(x - 0.042, y - 0.026, x + 0.042, y + 0.026, 0.010), -28 * d, x, y), '#aab6c4', bevel=0.010, gloss=0.5)
        cv.glow(ell(x + d * 0.020, y + 0.020, 0.026, 0.018), '#eaf2ff', 0.035, 1.3)
        cv.over('#ffffff', rot(ell(x + d * 0.014, y + 0.014, 0.028, 0.013), -28 * d, x + d * 0.014, y + 0.014))
    return fin(cv, 'copper')


@reg
def fb5_jovian_aerostat_arcology():
    """a floating city of many decks above the thunder"""
    cv = Canvas(7220)
    K.space(cv, '#241050', neb='#5a2a90', nstars=80)
    K.planet(cv, 0.835, 0.165, 0.045, 'europa', light=(-0.5, -0.5))
    # --- far clouds, bolt, near clouds
    cumulus(cv, [(0.02, 0.76, 0.13), (0.20, 0.80, 0.13), (0.40, 0.79, 0.12), (0.60, 0.80, 0.13), (0.80, 0.78, 0.13), (0.98, 0.75, 0.13), (0.5, 0.98, 0.25), (0.1, 0.98, 0.2), (0.9, 0.98, 0.2)], '#8a5ac8', '#2a1452', seed=4)
    cv.add('#c89aff', blur(ell(0.445, 0.790, 0.170, 0.090), 0.050) * 0.95)
    bolt = [(0.475, 0.690), (0.425, 0.765), (0.475, 0.785), (0.405, 0.870), (0.445, 0.885), (0.385, 0.985)]
    streak(cv, bolt, '#c8b0ff', 0.027, 1.8, 1.0)
    streak(cv, [(0.475, 0.785), (0.555, 0.830), (0.540, 0.865), (0.610, 0.915)], '#c8b0ff', 0.016, 1.8, 0.95)
    streak(cv, [(0.425, 0.765), (0.355, 0.795), (0.345, 0.830)], '#c8b0ff', 0.013, 1.8, 0.9)
    cumulus(cv, [(0.03, 0.95, 0.13), (0.19, 0.99, 0.12), (0.76, 0.98, 0.13), (0.93, 0.93, 0.15)], '#a87ae0', '#2a1250', seed=6, sun=(0.35, -0.75, 0.40))
    # --- the lens: decks from below upwards, each a flat disc with lights round its rim
    cx, kk = 0.5, 0.165
    rng = cv.rng
    cv.add('#a070ff', blur(ell(cx, 0.46, 0.44, 0.17), 0.05) * 0.40)
    decks = [(0.598, 0.120, 0.034), (0.566, 0.215, 0.034), (0.528, 0.300, 0.036), (0.484, 0.372, 0.038), (0.436, 0.418, 0.042), (0.382, 0.366, 0.036), (0.334, 0.298, 0.034), (0.288, 0.222, 0.032), (0.246, 0.142, 0.030)]
    for i, (y, w, th) in enumerate(decks):
        side = union(ell(cx, y, w, kk * w), ell(cx, y + th, w, kk * w), rect(cx - w, y, cx + w, y + th))
        up = i >= 4
        cv.shape(side, hgrad('#8a66d8' if up else '#6a48b8', '#22124a' if up else '#1a0c3a', cx - w, cx + w), bevel=0.010, gloss=0.4, shadow=0.45, outline=0.6, sh_off=(0.0, 0.016))
        top = ell(cx, y, w * 0.985, kk * w * 0.96)
        cv.over(hgrad('#5a4488', '#1c1038', cx - w, cx + w), top)
        if up:                                                               # gardens and lamps on the terraces
            cv.over('#3fa060', sub(ell(cx, y, w * 0.95, kk * w * 0.90), ell(cx, y - 0.004, w * 0.80, kk * w * 0.70)) * 0.60)
        cv.over('#f0e4ff', arc(cx, y, w * 0.992, kk * w * 0.98, 8, 172, 0.0065) * (0.80 if up else 0.45))
        rows = (0.5,) if th < 0.036 else (0.32, 0.72)
        for q in rows:
            nw = int(w * 62)
            it = []
            for j in range(nw):
                ph = math.radians(-82 + 164.0 * (j + 0.5) / nw)
                if rng.random() < 0.10:
                    continue
                it.append((cx + w * math.sin(ph), y + th * q + kk * w * math.cos(ph), 0.0092 * (0.45 + 0.55 * math.cos(ph)), 0.0098 if len(rows) == 1 else 0.0080))
            wm = many(it)
            cv.add('#ff8a20', np.clip(blur(wm, 0.010) * 1.2, 0, 1))
            cv.over('#ffe08a', wm)
    # --- the crown: a glass hall and a mast
    cv.shape(ell(cx, 0.240, 0.082, 0.075) * band(-1, 0.243), '#ffd98a', bevel=0.030, gloss=0.8, shadow=0)
    for f_ in (0.0, 0.5):
        cv.over('#7a4a2a', arc(cx, 0.240, 0.082 * f_ + 0.001, 0.074, 180, 360, 0.006) * 0.6)
    cv.shape(rect(cx - 0.006, 0.090, cx + 0.006, 0.170), '#cdb4f0', bevel=0.004, gloss=0.4, shadow=0)
    cv.glow(ell(cx, 0.090, 0.012), '#ff5a5a', 0.028, 1.2)
    cv.over('#ffd0d0', ell(cx, 0.090, 0.012))
    cv.shape(union(ell(cx, 0.650, 0.030, 0.034), rect(cx - 0.007, 0.660, cx + 0.007, 0.715)), '#b8a0e0', bevel=0.012, gloss=0.6, shadow=0)      # keel light
    cv.glow(ell(cx, 0.655, 0.016), '#9ad8ff', 0.03, 1.1)
    for x, y, d in ((0.185, 0.285, 1), (0.800, 0.300, -1)):                  # ferries: so small, so large is the city
        streak(cv, [(x - d * 0.085, y - 0.022), (x - d * 0.012, y - 0.003)], '#ffa040', 0.010, 1.5, 0.95)
        cv.shape(rot(KP.curve_m([(x - 0.022, y - 0.008), (x + 0.010, y - 0.009), (x + 0.028, y), (x + 0.010, y + 0.009), (x - 0.022, y + 0.008)]) if d > 0 else KP.curve_m([(x + 0.022, y - 0.008), (x - 0.010, y - 0.009), (x - 0.028, y), (x - 0.010, y + 0.009), (x + 0.022, y + 0.008)]), -15 * d, x, y),
                 '#f6f2ff', bevel=0.006, gloss=0.6, shadow=0, outline=0.7, ow=0.008)
    return fin(cv, 'copper')


@reg
def fb5_great_red_spot_observatory():
    """a telescope at the rail above the largest storm there is"""
    cv = Canvas(7221)
    cx, cy, rx, ry = 0.555, 0.385, 0.375, 0.265
    dx, dy = (XN - cx) / rx, (YN - cy) / ry
    e = np.sqrt(dx * dx + dy * dy)
    an = np.arctan2(dy, dx)
    # inside: a wound-up spiral, outside: belts that part and flow round it
    tw = an + 4.2 * np.clip(1.15 - e, 0, 2) + 0.4
    n1 = samp(tile(1.55, 500), 0.5 + 0.42 * e * np.cos(tw), 0.5 + 0.42 * e * np.sin(tw))
    arm = 0.5 + 0.5 * np.sin(2.0 * an - 9.0 * np.power(np.clip(e, 0.02, 3), 0.75) * 1.7 + 0.5 * n1)
    c_in = ramp(np.clip(e, 0, 1.2) / 1.2, [(0, '#7a160c'), (0.22, '#b02a16'), (0.45, '#cf4322'), (0.66, '#e87040'), (0.80, '#f7b884'), (0.90, '#ffeeda'), (1.0, '#fff6e8')])
    c_in = c_in * (1 + (0.34 * (arm - 0.5) + 0.10 * n1) * np.clip(1.10 - e, 0, 1) ** 0.5)[..., None]
    psi = dy * (1 - 1 / np.maximum(e, 0.6) ** 2.2) + 0.10 * n1 * 0.6
    n2 = samp(tile(1.45, 501, sx=2.4), XN * 0.55 + 0.2 * psi, psi * 0.42 + 0.3)
    c_out = ramp(np.clip((psi + 0.10 * n2 + 2.0) / 4.6, 0, 1), [(0.0, '#c88a5c'), (0.12, '#f3d8b4'), (0.24, '#a8542c'), (0.33, '#d99a68'), (0.40, '#fff2de'), (0.46, '#ffeeda'), (0.53, '#e2ab7c'), (0.60, '#b0623a'), (0.68, '#e8c096'), (0.78, '#fff0dc'), (0.90, '#b86a40'), (1.0, '#8a4424')])
    w = step(0.98, 1.16, e)
    c = lerp3(f32(c_in), f32(c_out), w)
    cv.fill(f32(np.clip(c, 0, 1)))
    cv.mul(blur(ring(cx, cy, rx * 0.93, ry * 0.93, 0.020), 0.012), 0.40)     # the rim falls away inwards
    cv.add('#fff4e0', arc(cx, cy, rx * 1.03, ry * 1.03, 180, 292, 0.013) * 0.55)
    cv.mul(np.clip((YN - 0.66) / 0.4, 0, 1), 0.45)
    # --- platform: deck, rail, lamp
    st, dk = '#5a6a7c', '#28323e'
    cv.shape(poly([(-0.05, 0.835), (0.715, 0.835), (0.855, 1.05), (-0.05, 1.05)]), vgrad('#6c7c8e', '#28323e', 0.835, 1.0), bevel=0.012, gloss=0.4, shadow=0.5)
    for x in (0.16, 0.34, 0.50, 0.65):
        cv.mul(line([(x, 0.845), (x + (x - 0.1) * 0.24, 1.03)], 0.008), 0.35)
    cv.shape(poly([(-0.05, 0.828), (0.720, 0.828), (0.730, 0.856), (-0.05, 0.856)]), '#e0a040', bevel=0.008, gloss=0.5, shadow=0.1)
    rail = union(*[rect(x - 0.006, 0.665, x + 0.006, 0.835) for x in (0.095, 0.280, 0.560, 0.695)], rect(-0.05, 0.660, 0.705, 0.676), rect(-0.05, 0.745, 0.700, 0.756))
    cv.shape(rail, '#d8dee6', bevel=0.005, gloss=0.6, shadow=0.35)
    # --- telescope on its pillar, aimed into the eye
    px, py, a = 0.388, 0.625, 27.0
    cv.shape(poly([(px - 0.075, 0.875), (px - 0.030, 0.845), (px + 0.030, 0.845), (px + 0.075, 0.875)]), dk, bevel=0.012, gloss=0.5, shadow=0.4)
    cv.shape(poly([(px - 0.030, 0.855), (px - 0.018, 0.655), (px + 0.018, 0.655), (px + 0.030, 0.855)]), '#8494a6', bevel=0.014, gloss=0.6, shadow=0.3)
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    P = lambda u, v: (px + u * ca + v * sa, py - u * sa + v * ca)
    cv.shape(poly([P(-0.175, -0.036), P(0.090, -0.048), P(0.090, 0.048), P(-0.175, 0.036)]), lerp3('#ffffff', '#8a98a8', np.clip(((XN - px) * sa + (YN - py) * ca) / 0.09 + 0.45, 0, 1)), bevel=0.022, gloss=0.8, shadow=0.35)
    cv.shape(poly([P(0.080, -0.062), P(0.265, -0.066), P(0.265, 0.066), P(0.080, 0.062)]), lerp3('#ffffff', '#8a98a8', np.clip(((XN - px) * sa + (YN - py) * ca) / 0.12 + 0.45, 0, 1)), bevel=0.028, gloss=0.8, shadow=0.35)
    for u, h in ((0.082, 0.066), (0.262, 0.070), (-0.172, 0.040)):
        cv.shape(poly([P(u - 0.012, -h), P(u + 0.012, -h), P(u + 0.012, h), P(u - 0.012, h)]), '#e0a83a', bevel=0.008, gloss=0.8, shadow=0.1)
    cv.shape(poly([P(-0.225, -0.018), P(-0.180, -0.018), P(-0.180, 0.018), P(-0.225, 0.018)]), dk, bevel=0.008, gloss=0.6)
    cv.shape(ell(px, py + 0.010, 0.036), '#e0a83a', bevel=0.014, gloss=0.8, shadow=0.2)
    # --- the watcher at the eyepiece
    KP.fig(cv, {'h': (0.143, 0.655), 'n': (0.126, 0.705), 'p': (0.118, 0.840), 'a1': [(0.163, 0.770), (0.208, 0.720)], 'l1': [(0.133, 0.930), (0.128, 1.02)], 'l2': [(0.103, 0.930), (0.098, 1.02)], 'dir': 1}, 0.42, '#2f7f9a', '#2a3a4a', skin='#d8a47a')
    KP.hair(cv, 0.143, 0.655, 0.42, 1, '#3a2418')
    return fin(cv, 'copper', vig=0.2)


@reg
def fb5_metallic_hydrogen_tap():
    """one heavy drop of liquid mirror"""
    cv = Canvas(7222)
    cv.fill(rgrad(0.60, 0.86, 0.95, '#e8481a', '#1c0205', 0.55))
    n = samp(tile(1.6, 510), XN * 0.6, YN * 0.6)
    cv.img = f32(np.clip(cv.img * (1 + 0.09 * n[..., None]), 0, 1))
    for x, w in ((0.80, 0.085), (0.925, 0.060)):                             # pipes in the dark behind
        cv.over(ramp(np.clip((XN - x + w) / (2 * w), 0, 1), [(0, '#3a0a0a'), (0.3, '#8a2a1c'), (0.55, '#5a1410'), (1, '#1a0406')]), rect(x - w, -0.02, x + w, 0.80) * 0.75)
        for y in (0.20, 0.52):
            cv.over('#1a0406', rect(x - w * 1.12, y, x + w * 1.12, y + 0.022) * 0.8)
    x0 = 0.600
    # --- the bowl and its fire
    by = 0.822
    cv.glow(ell(x0, by, 0.22, 0.05), '#ff7a20', 0.09, 0.9)
    bowl = union(ell(x0, by, 0.258, 0.140) * f32(YN >= by), ell(x0, by, 0.258, 0.062))
    cv.shape(bowl, vgrad('#b8704a', '#3a140e', by - 0.04, by + 0.14), bevel=0.050, gloss=0.7, shadow=0.45)
    cv.over('#ffb060', arc(x0, by + 0.012, 0.236, 0.076, 18, 162, 0.010, soft=1.2) * 0.65)
    cv.over(ramp(np.clip(np.hypot((XN - x0) / 0.226, (YN - by) / 0.050), 0, 1), [(0, '#fffbe0'), (0.40, '#ffd45a'), (0.75, '#ff8a1e'), (1, '#c83a0c')]), ell(x0, by, 0.226, 0.050))
    for q in (0.42, 0.74):
        cv.over('#fff6d0', ring(x0, by + 0.002, 0.226 * q, 0.050 * q, 0.007) * 0.75)
    # --- the tap: brass, pipe from the left wall, body, spout
    cy = 0.300
    br = [(0, '#8a5a1a'), (0.16, '#ffe9a0'), (0.34, '#f2b83c'), (0.62, '#b8741c'), (0.86, '#6a3a10'), (1, '#c86a2a')]
    cv.shape(rect(-0.05, cy - 0.072, 0.40, cy + 0.072), ramp((YN - cy + 0.072) / 0.144, br), bevel=0.010, gloss=0.3, shadow=0.4, grad=0)
    cv.shape(rrect(0.088, cy - 0.118, 0.142, cy + 0.118, 0.014), ramp((YN - cy + 0.118) / 0.236, br), bevel=0.012, gloss=0.4, shadow=0.35, grad=0)
    for y in (-0.084, 0.0, 0.084):
        cv.shape(regpoly(0.115, cy + y, 0.017, 6), '#ffe08a', bevel=0.007, gloss=0.7, shadow=0.2, outline=0.6, ow=0.008)
    spout = KP.tube([(0.36, cy), (0.50, cy - 0.002), (0.582, cy + 0.030), (x0, cy + 0.090), (x0, cy + 0.150)], (0.150, 0.146, 0.142, 0.134, 0.130), bend=0.25)
    cv.shape(spout, '#e8ac38', bevel=0.055, gloss=0.8, shadow=0.35)
    cv.shape(rrect(x0 - 0.084, cy + 0.128, x0 + 0.084, cy + 0.178, 0.016), hgrad('#ffe48a', '#8a5012', x0 - 0.084, x0 + 0.084), bevel=0.014, gloss=0.8, shadow=0.3)
    cv.shape(ell(0.335, cy, 0.108, 0.112), '#e8ac38', bevel=0.060, gloss=0.9, shadow=0.35)
    cv.shape(poly([(0.285, cy - 0.095), (0.385, cy - 0.095), (0.368, cy - 0.155), (0.302, cy - 0.155)]), hgrad('#ffe08a', '#8a5012', 0.285, 0.385), bevel=0.012, gloss=0.8, shadow=0.2)
    cv.shape(rect(0.321, 0.100, 0.349, cy - 0.14), hgrad('#f4f6fa', '#5a6470', 0.321, 0.349), bevel=0.008, gloss=0.8, shadow=0.1)
    # the handwheel, seen a little from above
    wh = union(sub(ell(0.335, 0.118, 0.165, 0.052), ell(0.335, 0.118, 0.128, 0.032)), poly([(0.185, 0.110), (0.485, 0.110), (0.485, 0.126), (0.185, 0.126)]), line([(0.250, 0.083), (0.420, 0.153)], 0.018), line([(0.250, 0.153), (0.420, 0.083)], 0.018))
    cv.shape(wh, '#3f8ad0', bevel=0.012, gloss=0.8, shadow=0.35)
    cv.shape(ell(0.335, 0.116, 0.034, 0.020), '#ffe08a', bevel=0.010, gloss=0.8, shadow=0.1)
    # --- the drop of mirror
    y0 = cy + 0.170
    cv.over('#2a1206', ell(x0, y0 + 0.004, 0.062, 0.013))
    drop = KP.curve_m([(x0 - 0.045, y0), (x0 - 0.027, y0 + 0.035), (x0 - 0.027, y0 + 0.080), (x0 - 0.072, y0 + 0.140), (x0 - 0.098, y0 + 0.205), (x0 - 0.072, y0 + 0.268), (x0, y0 + 0.294), (x0 + 0.072, y0 + 0.268),
                       (x0 + 0.098, y0 + 0.205), (x0 + 0.072, y0 + 0.140), (x0 + 0.027, y0 + 0.080), (x0 + 0.027, y0 + 0.035), (x0 + 0.045, y0)])
    cv.glow(drop, '#ffd0b0', 0.035, 0.5)
    u, v = (XN - x0) / 0.100, (YN - (y0 + 0.205)) / 0.094                   # what the bulb mirrors: bright above, the dark hall, the fire below
    bend = v + 0.34 * (1 - np.clip(u * u, 0, 1)) - 0.12
    env = ramp(np.clip((bend + 1.3) / 2.6, 0, 1), [(0, '#ffffff'), (0.24, '#eef3f8'), (0.40, '#c2ccd8'), (0.50, '#7c8694'), (0.545, '#1c1216'), (0.62, '#3a141a'), (0.70, '#8a94a4'), (0.80, '#ffb060'), (0.92, '#fff0c0'), (1, '#ff9a40')])
    cv.shape(drop, env, bevel=0.020, gloss=0.5, shadow=0.15, outline=0.7, grad=0)
    cv.over('#ffffff', rot(ell(x0 - 0.050, y0 + 0.165, 0.014, 0.036, soft=1.2), -28, x0 - 0.050, y0 + 0.165))
    cv.over('#ffffff', ell(x0 - 0.010, y0 + 0.060, 0.006, 0.026, soft=1.2) * 0.9)
    spark(cv, x0 - 0.056, y0 + 0.156, 0.075, '#ffffff', 1.0)
    return fin(cv, 'copper')


@reg
def fb5_galilean_transit_ring():
    """the moons as a metro map"""
    cv = Canvas(7223)
    cv.fill(rgrad(0.5, 0.5, 0.8, '#1c3580', '#081030', 0.9))
    K.stars(cv, 60)
    cx, cy = 0.5, 0.5
    ax, ay = np.abs(XN - cx), np.abs(YN - cy)
    # distance to an octagon with rounded corners: that is how metro maps draw circles
    p = 14.0
    oct_ = f32(((ax + 1e-6) ** p + (ay + 1e-6) ** p + ((ax + ay) / math.sqrt(2)) ** p) ** (1 / p))
    R_ = (0.196, 0.262, 0.328, 0.400)
    cols = ('#ffd22a', '#4ac8ff', '#3fd07a', '#ff4a4a')
    w = 0.0275
    for R, c in zip(R_, cols):
        m = f32(np.clip((w / 2 - np.abs(oct_ - R)) * U + 0.5, 0, 1))
        cv.shape(m, c, bevel=0.007, gloss=0.35, shadow=0.35, outline=0.55, ow=0.008)

    def at(R, deg):
        """point of the octagon of size R in the direction deg (counter-clockwise from the right)"""
        a = math.radians(deg)
        c_, s_ = math.cos(a), -math.sin(a)
        q = (abs(c_) ** p + abs(s_) ** p + ((abs(c_) + abs(s_)) / math.sqrt(2)) ** p) ** (1 / p)
        return cx + c_ * R / q, cy + s_ * R / q

    def stop(x, y, r=0.0175):
        cv.shape(ell(x, y, r + 0.008), '#0a1430', bevel=0, shadow=0.2, outline=0)
        cv.over('#ffffff', ell(x, y, r))

    def change(R0, R1, deg):                                                 # a station where one changes lines
        a, b = at(R0, deg), at(R1, deg)
        cv.over('#0a1430', line([a, b], 0.052))
        cv.over('#ffffff', line([a, b], 0.036))
        for R in R_:
            if R0 - 0.01 <= R <= R1 + 0.01:
                cv.over('#0a1430', ell(*at(R, deg), 0.0085))
    for R, ds in ((R_[0], (90, 270)), (R_[1], (180, 300)), (R_[2], (0, 100)), (R_[3], (180, 45, 270))):
        for d in ds:
            stop(*at(R, d))
    change(R_[0], R_[1], 25)
    change(R_[2], R_[3], 335)
    change(R_[1], R_[3], 225)
    cv.glow(ell(cx, cy, 0.13), '#ffb070', 0.035, 0.6)
    K.planet(cv, cx, cy, 0.138, 'jupiter', **dict(JUP, spot=(0.34, 0.27, 0.27, 0.15, '#c8341e')))
    for R, d, r, body, over in ((R_[0], 215, 0.044, 'io', {}), (R_[1], 75, 0.045, 'europa', dict(base='#f6f2ea')), (R_[2], 150, 0.062, 'ganymede', dict(base='#a48a70')), (R_[3], 300, 0.056, 'callisto', dict(base='#5c5048'))):
        x, y = at(R, d)
        cv.over('#081030', ell(x, y, r + 0.013))
        cv.over('#e8f0ff', np.clip(ell(x, y, r + 0.010) - ell(x, y, r + 0.003), 0, 1) * 0.8)
        K.planet(cv, x, y, r, body, **over)
    return fin(cv, 'copper')


@reg
def fb5_jovian_defense_lattice():
    """a net of watchful diamonds; one of them has seen enough"""
    cv = Canvas(7224)
    K.space(cv, '#0a0a1e', neb='#2a1a3a', nstars=80)
    K.planet(cv, 0.72, 0.74, 0.50, 'jupiter', light=(-0.45, -0.55), **dict(JUP, spot=(0.20, 0.10, 0.20, 0.11, '#c23c24')))
    N = [(0.128, 0.555, 0.075), (0.300, 0.400, 0.110), (0.560, 0.250, 0.082), (0.795, 0.165, 0.058), (0.185, 0.800, 0.088), (0.435, 0.645, 0.105), (0.680, 0.470, 0.082), (0.882, 0.350, 0.056), (0.495, 0.862, 0.076), (0.725, 0.745, 0.080), (0.880, 0.595, 0.060)]
    links = [(0, 1), (1, 2), (2, 3), (4, 5), (5, 6), (6, 7), (8, 9), (9, 10), (0, 4), (1, 5), (2, 6), (3, 7), (4, 8), (5, 8), (5, 9), (6, 9), (6, 10), (7, 10), (0, 5), (1, 6), (2, 7)]
    m = Z()
    for i, j in links:
        m = union(m, line([N[i][:2], N[j][:2]], 0.0095))
    cv.mul(blur(shift(m, 0.008, 0.012), 0.006), 0.40)
    cv.add('#2ab8ff', np.clip(blur(m, 0.010) * 1.2, 0, 1) * 0.7)
    cv.over('#a8ecff', m)
    # --- the shot
    fx, fy = N[1][:2]
    a, b = (fx, fy), (0.115, 0.045)
    cv.add('#ff2a10', np.clip(blur(line([a, b], 0.040), 0.026) * 1.2, 0, 1))
    streak(cv, [a, b], '#ff2a18', 0.030, 1.3, 1.1, '#fff0e8')
    for x, y, r in sorted(N, key=lambda q: q[2]):
        hot = (x, y) == (fx, fy)
        h, w = r * 1.02, r * 0.66
        out = poly([(x, y - h), (x + w, y), (x, y + h), (x - w, y)])
        cv.shape(out, '#c4d0de', bevel=0.008, gloss=0.5, shadow=0.45, outline=0.7)
        for pts, c in (([(x, y - h), (x - w, y), (x, y + h * 0.16)], '#f2f7fc'), ([(x, y - h), (x + w, y), (x, y + h * 0.16)], '#a6b6c8'), ([(x - w, y), (x, y + h), (x, y + h * 0.16)], '#7d8ea2'), ([(x + w, y), (x, y + h), (x, y + h * 0.16)], '#4a586a')):
            cv.over(c if not hot else mix(c, '#ff8a6a', 0.35), poly(pts) * out * 0.96)
        e = '#ff3a20' if hot else '#28c8ff'
        cv.glow(ell(x, y + h * 0.10, r * 0.20), e, r * 0.25, 1.1)
        cv.shape(ell(x, y + h * 0.10, r * 0.225), e, bevel=r * 0.10, gloss=0.9, shadow=0, outline=0.7, ow=0.008)
        cv.over('#ffffff', ell(x - r * 0.06, y + h * 0.04, r * 0.075))
    spark(cv, fx - 0.036, fy - 0.070, 0.105, '#ff9a7a', 1.0, turn=0.5)
    return fin(cv, 'copper')


def jar(cv, x, base, w, h, col, fillc, level=0.62, neck=0.42, seed=1):
    """a glass bottle with a glowing filling: x = middle, base = floor, w x h without the neck"""
    r = w * 0.32
    body = union(rrect(x - w / 2, base - h, x + w / 2, base, r), rect(x - w * neck / 2, base - h - 0.055, x + w * neck / 2, base - h + 0.03))
    lip = rrect(x - w * neck / 2 - 0.010, base - h - 0.068, x + w * neck / 2 + 0.010, base - h - 0.044, 0.008)
    cv.mul(blur(shift(body, 0.010, 0.012), 0.012), 0.35)
    cv.over('#c8e4f4', body * 0.16)
    lev = base - h * level
    liq = body * f32(np.clip((YN - lev) * U + 0.5, 0, 1)) * rrect(x - w / 2 + 0.012, base - h, x + w / 2 - 0.012, base - 0.012, r * 0.8)
    n = samp(tile(1.7, 520 + seed), XN * 1.2, YN * 1.2)
    cv.glow(liq, col, 0.05, 0.75)
    cv.over(f32(np.clip(ramp(np.clip((YN - lev) / (base - lev), 0, 1), [(0, lighten(col, 0.55)), (0.5, col), (1, darken(col, 0.35))]) * (1 + 0.10 * n)[..., None], 0, 1)) if fillc is None else fillc, liq * 0.95)
    cv.over(lighten(col, 0.75), ell(x, lev, w / 2 - 0.014, 0.010) * 0.9)
    cv.add('#ffffff', np.clip(body - blur(body, 0.010), 0, 1) * 0.9)
    cv.over('#0a1018', np.clip(blur(body, 0.004) - blur(shrink_(body, 0.006), 0.003), 0, 1) * 0.45)
    cv.add('#ffffff', rrect(x - w * 0.36, base - h + 0.035, x - w * 0.26, base - 0.055, 0.010, soft=1.2) * 0.65)
    cv.shape(lip, '#e2f0f8', bevel=0.008, gloss=0.8, shadow=0.1, outline=0.5, ow=0.008)
    return body


def shrink_(m, d):
    """the mask m with d taken off all round"""
    k = 2 * int(round(d * U)) + 1
    return f32(ndi.minimum_filter(m, size=k))


@reg
def fb7_jovian_helium_separation():
    """the magnet bends the light brother more than the heavy one"""
    cv = Canvas(7225)
    cv.fill(rgrad(0.45, 0.45, 0.80, '#1c2640', '#04050a', 0.9))
    cv.shape(rect(-0.3, 0.892, 1.3, 1.05), vgrad('#6a7a94', '#1a2130', 0.892, 1.0), bevel=0.010, gloss=0.5, shadow=0)
    mx = 0.330
    gold, blue = '#ffd66a', '#2f8cff'
    y0 = 0.460
    # --- the two arcs
    b1, b2 = 0.530, 0.795
    q = lambda x1, y1: [(mx + (x1 - mx) * math.sin(t), y0 + (y1 - y0) * (1 - math.cos(t))) for t in np.linspace(0, math.pi / 2, 30)]
    for pts, c, w in ((q(b2, 0.800), blue, 0.044), (q(b1, 0.800), gold, 0.037)):
        cv.add(c, np.clip(blur(line(pts, w), 0.030) * 0.95, 0, 1))
        cv.over(c, line(pts, w, soft=1.0))
        cv.over(lighten(c, 0.65), line(pts, w * 0.42, soft=1.0))
    # --- the bottles that catch them
    jar(cv, b1, 0.918, 0.192, 0.185, gold, None, 0.72, seed=1)
    jar(cv, b2, 0.918, 0.232, 0.232, blue, None, 0.72, seed=2)
    for x, c in ((b1, gold), (b2, blue)):                                    # the ray falls into the neck
        cv.add(c, rect(x - 0.016, 0.66, x + 0.016, 0.79, soft=2) * 0.8)
    # --- field lines between the poles
    for k in (0.42, 0.72, 1.02):
        cv.add('#7fd8ff', arc(mx, 0.400, 0.115, 0.115 * k, 0, 180, 0.008) * 0.75)
    # --- incoming beam
    cv.add('#ffffff', np.clip(blur(line([(-0.05, y0), (mx + 0.01, y0)], 0.042), 0.028) * 0.9, 0, 1))
    cv.over('#ffffff', line([(-0.05, y0), (mx + 0.012, y0)], 0.040, soft=1.0))
    spark(cv, mx + 0.012, y0, 0.115, '#fff6e0', 1.0)
    # --- the barrel it comes from
    st = lambda h: ramp(np.clip((YN - y0 + h) / (2 * h), 0, 1), [(0, '#5a6678'), (0.2, '#f4f8fc'), (0.42, '#a8b4c4'), (0.8, '#3a4454'), (1, '#6a7688')])
    cv.shape(rect(-0.05, y0 - 0.050, 0.092, y0 + 0.050), st(0.050), bevel=0.006, gloss=0.2, shadow=0.35, grad=0)
    cv.shape(rrect(0.082, y0 - 0.064, 0.118, y0 + 0.064, 0.010), st(0.064), bevel=0.008, gloss=0.3, shadow=0.35, grad=0)
    cv.glow(ell(0.120, y0, 0.010, 0.022), '#ffffff', 0.022, 1.0)
    # --- the horseshoe magnet above
    R, th, top = 0.190, 0.112, 0.264
    shoe = union(sub(ell(mx, top, R, R), ell(mx, top, R - th, R - th)) * band(-1, top + 0.002), rect(mx - R, top, mx - R + th, 0.405), rect(mx + R - th, top, mx + R, 0.405))
    cv.shape(shoe, '#e02a22', bevel=0.030, gloss=0.8, shadow=0.45)
    tips = union(rect(mx - R, 0.332, mx - R + th, 0.405), rect(mx + R - th, 0.332, mx + R, 0.405))
    cv.shape(tips, '#eef2f6', bevel=0.024, gloss=0.8, shadow=0, outline=0.6)
    cv.add('#ffffff', arc(mx, top, R - 0.030, R - 0.030, 198, 262, 0.016, soft=1.4) * 0.65)
    return fin(cv, 'copper')


def cluster(n, seed):
    """n balls of radius 1 packed as tightly as in a nucleus: list of (x, y, z)"""
    rg = np.random.default_rng(seed)
    p = rg.normal(0, 1.2, (n, 3))
    for it in range(900):
        d = p[:, None] - p[None]
        r = np.sqrt((d ** 2).sum(-1)) + np.eye(n) * 9
        push = np.clip(1.86 - r, 0, None)[..., None] * d / r[..., None]
        p += 0.26 * push.sum(1) - 0.018 * p + (rg.normal(0, 0.05, p.shape) if it < 400 else 0)
    p -= p.mean(0)
    return [tuple(q) for q in p[np.argsort(p[:, 2])]]


@reg
def fb7_jovian_nucleosynthetic_refinery():
    """from helium to oxygen: the clusters grow with every flash"""
    cv = Canvas(7226)
    cv.fill(rgrad(0.55, 0.50, 0.85, '#8a1428', '#1a0208', 0.8))
    n = samp(tile(1.7, 530), XN * 0.5, YN * 0.5)
    cv.add('#ff4a50', np.clip(n - 0.7, 0, 1) * 0.18)
    r = 0.049
    C_ = [(2, 0.155, 0.765, 3), (4, 0.300, 0.420, 5), (12, 0.505, 0.705, 11), (16, 0.760, 0.330, 8)]
    pts = [(x, y) for _, x, y, _ in C_]
    for k, x, y, sd in C_:
        P = cluster(k, sd)
        if k == 2:
            P = [(-0.72, 0.52, -0.3), (0.72, -0.52, 0.3)]
        if k == 4:
            P = [(0.0, -0.10, -0.8), (-0.95, 0.52, 0.0), (0.95, 0.52, 0.1), (0.0, -1.02, 0.6)]
        ext = max(math.hypot(q[0], q[1]) for q in P) + 1
        cv.mul(blur(ell(x + 0.014, y + 0.022, ext * r), 0.020), 0.45)
        cv.glow(ell(x, y, ext * r * 0.92), '#ffd0b0', 0.030, 0.55)
        z0, z1 = P[0][2], P[-1][2]
        for i, (u, v, z) in enumerate(P):
            t = (z - z0) / max(0.6, z1 - z0)                                 # those behind lie in the shade
            c = ('#fffaf0', '#ffc27a')[(i * 7 + k) % 2]
            cv.shape(ell(x + u * r, y + v * r, r), mix(mix(c, '#8a2030', 0.58), c, 0.30 + 0.70 * t), bevel=r * 0.80, gloss=0.8 * t + 0.1, shadow=0.35, outline=0.55, ow=0.008, sh_off=(0.006, 0.010), sh_blur=0.010)
            if t > 0.45:
                cv.add('#ffffff', ell(x + u * r - 0.016, y + v * r - 0.018, 0.0092, 0.0072, soft=1.0) * 0.9)
    # --- the flashes in which they join
    for (x, y), s in (((0.215, 0.605), 0.110), ((0.385, 0.565), 0.150), ((0.635, 0.525), 0.215)):
        cv.add('#ff9a50', blur(ell(x, y, s * 0.50), s * 0.34) * 0.95)
        spark(cv, x, y, s, '#ffe2b0', 1.0, turn=0.35)
        spark(cv, x, y, s * 0.66, '#ffffff', 1.0, turn=0.35 + math.pi / 4)
        cv.add('#ffffff', blur(ell(x, y, s * 0.13), s * 0.05))
    return fin(cv, 'copper')


@reg
def fb7_jovian_pressure_forge():
    """two diamonds nose to nose, a metal between them"""
    cv = Canvas(7227)
    cv.fill(rgrad(0.5, 0.5, 0.62, '#5a6470', '#0c0f14', 0.8))
    # --- press columns
    for x in (0.135, 0.865):
        cv.shape(rect(x - 0.062, -0.02, x + 0.062, 1.02), ramp(np.clip((XN - x + 0.062) / 0.124, 0, 1), [(0, '#39424e'), (0.22, '#dfe7ef'), (0.38, '#97a3b0'), (0.75, '#4a5460'), (1, '#1c222a')]), bevel=0.006, gloss=0.2, shadow=0.45, grad=0)
        for y in (0.330, 0.655):
            cv.shape(rrect(x - 0.078, y - 0.014, x + 0.078, y + 0.014, 0.008), '#8a96a4', bevel=0.010, gloss=0.6, shadow=0.25)
    gun = lambda y0, y1: ramp(np.clip((YN - y0) / (y1 - y0), 0, 1), [(0, '#a4b0be'), (0.12, '#76828f'), (0.6, '#48525e'), (1, '#262d36')])
    for s in (-1, 1):                                                        # heavy crossheads, rams, holders
        Y = lambda v: 0.5 + s * v
        a, b = sorted((Y(0.315), Y(0.56)))
        cv.shape(rrect(-0.02, a, 1.02, b, 0.018), gun(a, b), bevel=0.022, gloss=0.5, shadow=0.5)
        for x in (0.060, 0.210, 0.790, 0.940):
            cv.shape(regpoly(x, (a + b) / 2 + s * -0.045, 0.027, 6, 0.3), '#b8c4d0', bevel=0.010, gloss=0.6, shadow=0.35, outline=0.6)
        for q0, q1, w0, w1 in ((0.268, 0.330, 0.205, 0.225), (0.236, 0.272, 0.170, 0.205)):
            cv.shape(poly([(0.5 - w0, Y(q0)), (0.5 + w0, Y(q0)), (0.5 + w1, Y(q1)), (0.5 - w1, Y(q1))]), hgrad('#d0dae4', '#3a444f', 0.5 - w1, 0.5 + w1), bevel=0.012, gloss=0.6, shadow=0.35)
    # --- the light of the bead on everything near it
    cv.add('#ffb860', blur(ell(0.5, 0.5, 0.16), 0.09) * 0.95)
    # --- the diamonds: facets of a brilliant
    for s in (-1, 1):
        Y = lambda v: 0.5 + s * v
        P = lambda u, v: (0.5 + u, Y(v))
        out = [P(-0.125, 0.246), P(0.125, 0.246), P(0.200, 0.178), P(0.016, 0.012), P(-0.016, 0.012), P(-0.200, 0.178)]
        m = poly(out)
        cv.glow(m, '#8fd8ff', 0.030, 0.45)
        cv.shape(m, '#8cc8ee', bevel=0.010, gloss=0.5, shadow=0.4, outline=0.7)
        F = [([P(-0.125, 0.246), P(0.125, 0.246), P(0.075, 0.178), P(-0.075, 0.178)], '#f4fcff'),
             ([P(-0.125, 0.246), P(-0.200, 0.178), P(-0.075, 0.178)], '#c4e6fa'), ([P(0.125, 0.246), P(0.200, 0.178), P(0.075, 0.178)], '#6aaee0'),
             ([P(-0.200, 0.178), P(-0.075, 0.178), P(-0.008, 0.012), P(-0.016, 0.012)], '#e2f5ff'), ([P(-0.075, 0.178), P(0.075, 0.178), P(0.008, 0.012), P(-0.008, 0.012)], '#a4d8f8'),
             ([P(0.200, 0.178), P(0.075, 0.178), P(0.008, 0.012), P(0.016, 0.012)], '#4a8cc8')]
        for pts, c in F:
            cv.over(c, poly(pts) * m * 0.92)
        for i, j in ((P(-0.200, 0.178), P(0.200, 0.178)), (P(-0.075, 0.178), P(-0.008, 0.012)), (P(0.075, 0.178), P(0.008, 0.012)), (P(-0.125, 0.246), P(-0.075, 0.178)), (P(0.125, 0.246), P(0.075, 0.178))):
            cv.over('#ffffff', line([i, j], 0.0060) * m * 0.75)
        hot = m * np.exp(-np.hypot(XN - 0.5, YN - 0.5) / 0.075)
        cv.add('#ffc060', f32(hot) * 1.0)
        spark(cv, 0.5 - 0.118, Y(0.200), 0.045, '#ffffff', 0.8)
    # --- the bead
    cv.add('#fff0c0', np.clip(blur(ell(0.5, 0.5, 0.050, 0.028), 0.022) * 1.6, 0, 1))
    spark(cv, 0.5, 0.5, 0.235, '#ffe2a0', 1.0, n=2)
    spark(cv, 0.5, 0.5, 0.120, '#fff6e0', 1.0, n=4, turn=math.pi / 4)
    cv.shape(ell(0.5, 0.5, 0.036, 0.027), '#ffffff', bevel=0.012, gloss=1.0, shadow=0, outline=0.15, ow=0.006)
    cv.add('#fff4d8', np.clip(blur(ell(0.5, 0.5, 0.036, 0.027), 0.010) * 1.1, 0, 1))
    return fin(cv, 'copper')


@reg
def fb6_docking_traffic_control():
    """every coloured arc ends at the same berth"""
    cv = Canvas(7228)
    cv.fill(rgrad(0.5, 0.40, 0.75, '#1c4a38', '#04120e', 0.9))
    cx, cy, R = 0.500, 0.415, 0.352
    cv.glow(ell(cx, cy, R), '#2fd08a', 0.05, 0.35)
    cv.shape(ell(cx, cy, R + 0.046), '#66788a', bevel=0.022, gloss=0.7)
    for k in range(12):
        a = math.radians(15 + 30 * k)
        cv.shape(ell(cx + (R + 0.024) * math.cos(a), cy + (R + 0.024) * math.sin(a), 0.0095), '#c8d4de', bevel=0.004, gloss=0.7, shadow=0, outline=0.5, ow=0.006)
    scr = ell(cx, cy, R)
    cv.over(rgrad(cx, cy, R, '#0f5a3e', '#03201a', 1.1), scr)
    sx, sy = 0.545, 0.330                                                    # the station
    for q in (0.10, 0.20, 0.31):
        cv.add('#3fe09a', ring(sx, sy, q, q, 0.0065) * scr * 0.42)
    cv.add('#3fe09a', union(rect(sx - 0.0032, 0, sx + 0.0032, 1), rect(0, sy - 0.0032, 1, sy + 0.0032)) * scr * 0.30)

    def path(p0, p1, t):
        return ((1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * p1[0] + t * t * sx, (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * p1[1] + t * t * sy)
    for p0, p1, c, at in (((0.105, 0.300), (0.330, 0.090), '#ffb02a', 0.36), ((0.170, 0.560), (0.250, 0.300), '#ff5a3a', 0.40), ((0.330, 0.085), (0.560, 0.080), '#5ad8ff', 0.30),
                          ((0.850, 0.440), (0.800, 0.120), '#ffe45a', 0.42), ((0.760, 0.660), (0.850, 0.420), '#c88aff', 0.36)):
        pts = [path(p0, p1, t) for t in np.linspace(0, 1, 30)]
        cv.add(c, blur(line(pts, 0.018), 0.012) * scr * 0.9)
        cv.over(c, line(pts, 0.0165) * scr)
        (x, y), (x2, y2) = path(p0, p1, at), path(p0, p1, at + 0.06)         # the ship on its arc
        a = math.atan2(y2 - y, x2 - x)
        q = lambda u, v: (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a))
        tri = poly([q(0.036, 0), q(-0.024, -0.024), q(-0.012, 0), q(-0.024, 0.024)])
        cv.over('#03201a', np.clip(blur(tri, 0.006) * 1.8, 0, 1) * 0.9)
        cv.over('#ffffff', tri)
    cv.glow(ell(sx, sy, 0.045), '#ffe0a0', 0.03, 0.9)
    cv.shape(union(ring(sx, sy, 0.047, 0.047, 0.018), rect(sx - 0.047, sy - 0.006, sx + 0.047, sy + 0.006), rect(sx - 0.006, sy - 0.047, sx + 0.006, sy + 0.047), ell(sx, sy, 0.018)), '#ffffff', bevel=0.007, gloss=0.6, shadow=0.3, outline=0.6)
    cv.add('#ffffff', (arc(cx, cy, R - 0.035, R - 0.035, 196, 246, 0.018, soft=2.5)) * 0.35)
    # --- the console
    cv.shape(poly([(-0.05, 0.880), (1.05, 0.880), (1.05, 1.05), (-0.05, 1.05)]), vgrad('#3f5648', '#12201a', 0.88, 1.0), bevel=0.012, gloss=0.5, shadow=0.4)
    for i, x in enumerate((0.085, 0.135, 0.790, 0.840, 0.890)):
        c = ('#ffb02a', '#5aff9a', '#ff5a3a', '#ffb02a', '#5aff9a')[i]
        cv.glow(ell(x, 0.912, 0.012), c, 0.015, 0.8)
        cv.shape(ell(x, 0.912, 0.0155, 0.0125), c, bevel=0.006, gloss=0.7, shadow=0.1, outline=0.5, ow=0.007)
    # --- the controller from behind
    hx, hy, hr = 0.415, 0.700, 0.108
    KP.bust(cv, 0.420, 0.865, 0.230, 0.235, hx, hy, hr, '#e8902a', '#c98f66', '#2a1a12', kind='hair')
    cv.add('#7affc0', np.clip(shift(ell(hx, hy - 0.004, hr * 0.98, hr * 1.10), 0, 0) - shift(ell(hx, hy, hr * 1.0, hr * 1.12), 0.004, 0.014), 0, 1) * 0.55)
    cv.shape(arc(hx, hy + 0.01, hr * 1.12, hr * 1.26, 186, 354, 0.026), '#dfe6ec', bevel=0.010, gloss=0.8, shadow=0.25)
    for s in (-1, 1):
        cv.shape(rrect(hx + s * hr * 1.10 - 0.026, hy - 0.030, hx + s * hr * 1.10 + 0.026, hy + 0.058, 0.022), '#2c353f', bevel=0.014, gloss=0.6, shadow=0.25)
        cv.shape(ell(hx + s * (hr * 1.10 + 0.012), hy + 0.014, 0.014, 0.026), '#ffb02a', bevel=0.008, gloss=0.6, shadow=0, outline=0.4)
    cv.shape(KP.tube([(hx + hr * 1.12, hy + 0.045), (hx + hr * 1.36, hy + 0.090), (hx + hr * 1.42, hy + 0.120)], (0.014, 0.013, 0.013)), '#dfe6ec', bevel=0.005, gloss=0.6, shadow=0.2)
    cv.shape(ell(hx + hr * 1.42, hy + 0.126, 0.019, 0.015), '#20262e', bevel=0.007, gloss=0.6, shadow=0.2)
    return fin(cv, 'steel')


def hexes(s, ox=0.0, oy=0.0):
    """a wall of pointy-top hexagons of circumradius s: (distance to the nearest joint, tile column, tile row, x and y inside the tile)"""
    a = s * math.sqrt(3) / 2
    X_, Y_ = XN - ox, YN - oy
    best = None
    for k in (0, 1):                                                         # two rectangular lattices, take the nearer centre
        gx = np.round((X_ - k * a) / (2 * a))
        gy = np.round((Y_ - k * 1.5 * s) / (3 * s))
        dx, dy = X_ - k * a - gx * 2 * a, Y_ - k * 1.5 * s - gy * 3 * s
        d2 = dx * dx + dy * dy
        if best is None:
            best = [d2, dx, dy, gx * 2 + k, gy * 2 + k]
        else:
            w = d2 < best[0]
            for i, q in enumerate((d2, dx, dy, gx * 2 + k, gy * 2 + k)):
                best[i] = np.where(w, q, best[i])
    _, dx, dy, i, j = best
    d = a - np.maximum(np.abs(dx), 0.5 * np.abs(dx) + 0.8660254 * np.abs(dy))
    return f32(d), i, j, f32(dx), f32(dy)


@reg
def fb6_vacuum_architecture_institute():
    """a wall that darns its own hole"""
    cv = Canvas(7229)
    d, i, j, dx, dy = hexes(0.098, 0.5, 0.36)
    tone = np.sin(i * 12.9898 + j * 78.233) * 43758.5453
    tone = tone - np.floor(tone)
    h = 0.020 * np.sin(np.clip(d / 0.020, 0, 1) * math.pi / 2)
    l = lit(blur(f32(h), 0.002))
    base = ramp(np.clip(tone * 0.9 + 0.05, 0, 1), [(0, '#cfc4b4'), (0.5, '#e4dacb'), (1, '#f4ece0')])
    c = base * (0.38 + 0.78 * l)[..., None]
    c = lerp3(f32(c), '#6a5e52', np.exp(-np.clip(d, 0, 1) / 0.0035) * 0.9)
    c = c * (1.22 - 0.36 * np.hypot(XN - 0.35, YN - 0.25))[..., None]
    cv.fill(f32(np.clip(c, 0, 1)))
    # --- the puncture: a star with torn arms
    hx, hy = 0.575, 0.365
    rg = np.random.default_rng(5)
    st = []
    nv = 8
    for k in range(2 * nv):
        a = -math.pi / 2 + math.pi * k / nv + 0.18
        q = (0.275 if k % 4 == 0 else 0.215) * rg.uniform(0.94, 1.06) if k % 2 == 0 else 0.128 * rg.uniform(0.92, 1.08)
        st.append((hx + q * math.cos(a), hy + q * math.sin(a)))
    hole = poly(st)
    cv.mul(np.clip(blur(hole, 0.018) * 1.5, 0, 1), 0.40)
    for k in range(0, 2 * nv, 2):                                            # cracks run on from the points
        x, y = st[k]
        a = math.atan2(y - hy, x - hx)
        cv.over('#4a4038', line([(x, y), (x + 0.050 * math.cos(a + 0.3), y + 0.050 * math.sin(a + 0.3)), (x + 0.085 * math.cos(a - 0.1), y + 0.085 * math.sin(a - 0.1))], 0.0075) * 0.75)
    cv.shape(hole, '#0a0d1c', bevel=0.012, depth=-1.0, gloss=0.2, shadow=0, outline=0.8)

    def inside_():
        K.stars(cv, 260, region=lambda x, y: abs(x - hx) < 0.24 and abs(y - hy) < 0.24)
    clipped(cv, hole, inside_)
    cv.add('#c8b49a', np.clip(hole - shift(hole, -0.007, -0.009), 0, 1) * 0.55)       # the broken edge catches the light
    # threads of light from edge to edge: the points are closed already, the middle is still open
    th, hot = Z(), Z()
    for k in range(0, 2 * nv, 2):
        tip, a_, b_ = st[k], st[(k - 1) % (2 * nv)], st[(k + 1) % (2 * nv)]
        for i, t in enumerate((0.20, 0.36, 0.52, 0.68, 0.84, 1.0)):
            p, q = (tip[0] + (a_[0] - tip[0]) * t, tip[1] + (a_[1] - tip[1]) * t), (tip[0] + (b_[0] - tip[0]) * t, tip[1] + (b_[1] - tip[1]) * t)
            th = union(th, line([p, q], 0.0092))
            if i < 5:                                                        # zigzag from one side to the other
                t2 = t + 0.16
                r = (tip[0] + (b_[0] - tip[0]) * t2, tip[1] + (b_[1] - tip[1]) * t2)
                th = union(th, line([p, r], 0.0070) * 0.85)
    cv.add('#28b4ff', np.clip(blur(th, 0.012) * 1.6, 0, 1) * blur(hole, 0.006))
    cv.over('#d0f6ff', th * hole)
    for k in range(2 * nv):                                                  # new knots at the rim
        x, y = st[k]
        cv.glow(ell(x, y, 0.010), '#40c8ff', 0.014, 0.9)
        cv.over('#ffffff', ell(x, y, 0.0100))
    spark(cv, st[3][0], st[3][1], 0.085, '#9ae4ff', 1.0, turn=0.4)           # here it is knitting just now
    spark(cv, st[9][0], st[9][1], 0.070, '#9ae4ff', 1.0, turn=0.1)
    # --- drawing table with ruler and compasses
    cv.shape(rect(-0.3, 0.845, 1.3, 1.05), vgrad('#8a7a68', '#4a3f34', 0.845, 1.0), bevel=0.012, gloss=0.3, shadow=0.45)
    rl = [(0.360, 0.935), (0.985, 0.790), (1.000, 0.868), (0.375, 1.013)]
    rm = poly(rl)
    cv.shape(rm, '#f0c65a', bevel=0.010, gloss=0.5, shadow=0.45)
    ux, uy = (rl[1][0] - rl[0][0]) / 24.0, (rl[1][1] - rl[0][1]) / 24.0
    vx, vy = (rl[3][0] - rl[0][0]), (rl[3][1] - rl[0][1])
    for k in range(1, 24):
        q = 0.52 if k % 4 == 0 else 0.30
        x, y = rl[0][0] + ux * k, rl[0][1] + uy * k
        cv.over('#4a2f10', line([(x, y), (x + vx * q, y + vy * q)], 0.0085, round_caps=False) * rm * 0.9)
    px, py = 0.235, 0.455
    legs = [((px - 0.018, py + 0.02), (0.090, 0.905)), ((px + 0.018, py + 0.02), (0.395, 0.880))]
    for (x0, y0), (x1, y1) in legs:
        xm, ym = x0 + (x1 - x0) * 0.62, y0 + (y1 - y0) * 0.62
        cv.shape(KP.tube([(xm, ym), (x1, y1)], (0.024, 0.008)), '#dfe6ee', bevel=0.008, gloss=0.9, shadow=0.4)
        cv.shape(KP.tube([(x0, y0), (xm, ym)], (0.046, 0.034)), '#e2a536', bevel=0.014, gloss=0.9, shadow=0.4)
        cv.shape(rot(rrect(xm - 0.024, ym - 0.013, xm + 0.024, ym + 0.013, 0.006), math.degrees(math.atan2(x1 - x0, y1 - y0)), xm, ym), '#b87a1c', bevel=0.006, gloss=0.8, shadow=0.1)
    cv.shape(arc(px, py + 0.02, 0.200, 0.200, 58, 119, 0.017), '#b87a1c', bevel=0.007, gloss=0.8, shadow=0.35)          # the quadrant
    cv.shape(rrect(px - 0.013, py - 0.105, px + 0.013, py - 0.030, 0.010), '#c88a24', bevel=0.008, gloss=0.8, shadow=0.35)
    cv.shape(ell(px, py, 0.050), '#e2a536', bevel=0.022, gloss=0.9, shadow=0.4)
    cv.shape(ell(px, py, 0.018), '#7a4a10', bevel=0.007, gloss=0.8, shadow=0, outline=0.5)
    return fin(cv, 'steel', vig=0.2)


def front_man(cv, x, base, s, suit, skin, hair, style='short', arms=((0.150, 0.150), (0.150, 0.150)), trim=None, boots='#2a2f38', mood=1, beard=None, look=0.0, head=None):
    """a person seen from the front, s high, with a large friendly head; arms = (dx, dy) of the hands from the shoulders, left and right, in heights"""
    r = head or 0.098 * s
    hy = base - s + 1.06 * r
    sh = hy + 1.65 * r                                                       # shoulder line
    hip = base - 0.44 * s
    trim = trim if trim is not None else darken(suit, 0.35)
    cv.mul(blur(ell(x + 0.02 * s, base + 0.004, 0.20 * s, 0.022 * s), 0.012 * s), 0.55)
    for g in (-1, 1):
        cv.shape(KP.tube([(x + g * 0.062 * s, hip), (x + g * 0.078 * s, base - 0.22 * s), (x + g * 0.082 * s, base - 0.040 * s)], (0.135 * s, 0.108 * s, 0.088 * s)), darken(suit, 0.12), bevel=0.035 * s, gloss=0.2, shadow=0.2, ow=0.008)
        cv.shape(union(ell(x + g * 0.092 * s, base - 0.018 * s, 0.062 * s, 0.032 * s), rect(x + g * 0.082 * s - 0.045 * s, base - 0.075 * s, x + g * 0.082 * s + 0.045 * s, base - 0.02 * s)), boots, bevel=0.014 * s, gloss=0.4, shadow=0.15, ow=0.008)
    for g, (dx, dy) in zip((-1, 1), arms):
        a = (x + g * 0.150 * s, sh + 0.035 * s)
        c = (a[0] + g * dx * s, a[1] + dy * s)
        L = math.hypot(c[0] - a[0], c[1] - a[1])
        e = ((a[0] + c[0]) / 2 + g * 0.25 * L * 0.35, (a[1] + c[1]) / 2 + 0.22 * L)
        cv.shape(ell(c[0] + g * 0.008 * s, c[1], 0.036 * s, 0.040 * s), skin, bevel=0.014 * s, gloss=0.2, shadow=0.15, ow=0.008)
        cv.shape(KP.tube([a, e, c], (0.092 * s, 0.080 * s, 0.066 * s)), suit, bevel=0.030 * s, gloss=0.2, shadow=0.2, ow=0.008)
    cv.shape(KP.tube([(x, hy + 0.8 * r), (x, sh + 0.02 * s)], (0.085 * s, 0.095 * s)), darken(skin, 0.15), bevel=0.02 * s, gloss=0.1, shadow=0, outline=0.4, ow=0.007)
    body = KP.curve_m([(x - 0.06 * s, sh - 0.035 * s), (x - 0.165 * s, sh + 0.005 * s), (x - 0.180 * s, sh + 0.075 * s), (x - 0.135 * s, sh + 0.20 * s), (x - 0.135 * s, hip + 0.045 * s), (x, hip + 0.065 * s),
                       (x + 0.135 * s, hip + 0.045 * s), (x + 0.135 * s, sh + 0.20 * s), (x + 0.180 * s, sh + 0.075 * s), (x + 0.165 * s, sh + 0.005 * s), (x + 0.06 * s, sh - 0.035 * s), (x, sh - 0.020 * s)])
    cv.shape(body, suit, bevel=0.055 * s, gloss=0.25, shadow=0.25, ow=0.008)
    cv.over(trim, body * rect(x - 0.008 * s, sh, x + 0.008 * s, hip) * 0.85)
    cv.over(trim, body * f32(np.abs(YN - hip + 0.01 * s) < 0.018 * s) * 0.9)
    toon(cv, x, hy, r, skin, hair, style, mood=mood, beard=beard, look=look)
    return hy, sh, hip


@reg
def fb6_airlock_biometric_cordon():
    """hold still, please"""
    cv = Canvas(7230)
    cv.fill(vgrad('#3a4652', '#161c24', 0, 1))
    for y in (0.20, 0.50, 0.80):
        cv.mul(rect(-0.1, y, 1.1, y + 0.010), 0.5)
        cv.add('#a8c0d4', rect(-0.1, y + 0.010, 1.1, y + 0.016) * 0.12)
    for x, y in ((0.10, 0.10), (0.90, 0.10), (0.10, 0.90), (0.90, 0.90)):
        cv.shape(regpoly(x, y, 0.026, 6, 0.2), '#7a8a9a', bevel=0.010, gloss=0.6)
    cx, cy, R = 0.5, 0.490, 0.375
    cv.shape(ell(cx, cy, R + 0.045), '#8494a4', bevel=0.030, gloss=0.7, shadow=0.5)
    cv.shape(ell(cx, cy, R + 0.004), '#36424e', bevel=0.012, gloss=0.5, shadow=0, outline=0.6)
    for k in range(12):
        a = math.radians(15 + 30 * k)
        cv.shape(ell(cx + (R + 0.025) * math.cos(a), cy + (R + 0.025) * math.sin(a), 0.0115), '#dfe8f0', bevel=0.005, gloss=0.8, shadow=0.1, outline=0.6, ow=0.007)
    lock = ell(cx, cy, R - 0.020)
    yb, ryb = 0.452, 0.056

    def scene():
        cv.fill(rgrad(cx, cy - 0.02, 0.42, '#41586a', '#0c141c', 0.8))
        for q, c in ((0.300, '#2a3a48'), (0.235, '#3a5062'), (0.180, '#4a6478')):          # the lock goes on behind
            cv.shape(ring(cx, cy - 0.02, q, q, 0.018), c, bevel=0.008, gloss=0.5, shadow=0.2, outline=0.5)
        cv.shape(ell(cx, cy - 0.02, 0.165), '#587286', bevel=0.014, gloss=0.5, shadow=0, outline=0.5)
        cv.mul(rect(cx - 0.004, cy - 0.19, cx + 0.004, cy + 0.15), 0.6)
        fl = poly([(0.0, 1.0), (1.0, 1.0), (0.70, 0.735), (0.30, 0.735)])
        cv.shape(fl, vgrad('#4a5a68', '#26303a', 0.735, 0.90), bevel=0.006, gloss=0.3, shadow=0, outline=0.4)
        for k in range(-4, 5):
            cv.mul(line([(cx + k * 0.045, 0.735), (cx + k * 0.115, 0.92)], 0.006) * fl, 0.4)
        # luggage on the floor: this one hopes to be let in
        cv.shape(ring(0.640, 0.668, 0.026, 0.026, 0.012), '#5a2418', bevel=0.006, gloss=0.4, shadow=0, outline=0.5)
        cv.shape(rrect(0.578, 0.668, 0.702, 0.792, 0.020), '#d8452c', bevel=0.018, gloss=0.6, shadow=0.35)
        for q in (0.606, 0.664):
            cv.shape(rect(q, 0.668, q + 0.014, 0.792), '#ffc860', bevel=0.004, gloss=0.4, shadow=0, outline=0.3)
        # the far half of the plane of light, the person, the near half
        pl = ell(cx, yb, R - 0.030, ryb)
        cv.add('#1fe070', pl * f32(YN < yb) * 0.85)
        front_man(cv, cx, 0.828, 0.655, '#e8edf2', '#d8a47a', '#4a2a18', 'short', arms=((0.105, 0.225), (0.105, 0.225)), trim='#e87a2a', boots='#39424e', mood=1, head=0.078)
        body = rect(cx - 0.20, 0.0, cx + 0.20, 1.0)
        cv.add('#2aff80', f32(np.exp(-((YN - yb - 0.012) / 0.030) ** 2)) * body * f32(np.abs(XN - cx) < 0.185) * 0.38)
        cv.add('#1fe070', pl * f32(YN >= yb) * 0.60)
        bl = arc(cx, yb, 0.178, 0.034, 0, 180, 0.0125)                       # where it cuts the body
        cv.add('#3aff8a', np.clip(blur(bl, 0.012) * 1.6, 0, 1))
        cv.over('#e6ffee', bl)
        ed = ring(cx, yb, R - 0.032, ryb, 0.0115)
        cv.add('#3aff8a', np.clip(blur(ed, 0.010) * 1.3, 0, 1))
        cv.over('#b8ffd4', ed * 0.85)
    clipped(cv, lock, scene)
    cv.mul(np.clip(lock - blur(ell(cx + 0.006, cy + 0.010, R - 0.030), 0.014), 0, 1), 0.65)
    for s in (-1, 1):                                                        # the two emitters
        x = cx + s * (R - 0.006)
        cv.shape(rrect(x - 0.032, yb - 0.052, x + 0.032, yb + 0.052, 0.014), '#aab8c6', bevel=0.014, gloss=0.7, shadow=0.4)
        cv.glow(rect(x - 0.014, yb - 0.026, x + 0.014, yb + 0.026), '#2aff80', 0.028, 1.2)
        cv.over('#eafff2', rrect(x - 0.014, yb - 0.026, x + 0.014, yb + 0.026, 0.008))
    return fin(cv, 'steel')


@reg
def fb6_hull_integrity_watch():
    """a mite with a lamp and the crack it was built to find"""
    cv = Canvas(7231)
    hz = 0.400
    K.space(cv, '#0a1230', neb='#1a2a5a', nstars=90)
    K.planet(cv, 0.815, 0.185, 0.082, 'earth', light=(-0.5, -0.4))
    yh = hz + 0.16 * (XN - 0.45) ** 2
    d = np.clip(YN - yh, 0, None)
    hull = f32(np.clip((YN - yh) * U / 1.5 + 0.5, 0, 1))
    # --- plates in perspective with rows of rivets
    v = 0.30 / (d + 0.085)
    u = (XN - 0.45) * v
    c = ramp(np.clip(d / 0.6, 0, 1), [(0, '#8a9cb4'), (0.12, '#56667e'), (1, '#27303f')])
    n = samp(tile(1.4, 540), u * 0.4, v * 0.4)
    c = c * (1 + 0.05 * n)[..., None]
    cv.over(f32(np.clip(c, 0, 1)), hull)
    fu, fv = u / 0.62 + 0.18, v / 0.86 + 0.32
    su, sv = np.abs(fu - np.round(fu)) * 0.62, np.abs(fv - np.round(fv)) * 0.86
    k = 0.30 / (d + 0.085)
    seam = np.maximum(np.clip(1.4 - su / k / 0.0042, 0, 1), np.clip(1.4 - sv / k / 0.0042 * 0.30 / (d + 0.085), 0, 1))
    cv.mul(f32(seam) * hull, 0.62)
    cr = [(0.525, 0.862), (0.590, 0.802), (0.622, 0.822), (0.690, 0.752), (0.722, 0.784), (0.782, 0.728), (0.808, 0.757), (0.878, 0.688), (0.935, 0.700)]
    br = ([(0.690, 0.752), (0.697, 0.708), (0.742, 0.676), (0.748, 0.640)], [(0.722, 0.784), (0.772, 0.815), (0.790, 0.858), (0.845, 0.882)], [(0.808, 0.757), (0.858, 0.784), (0.915, 0.776)])

    def crack(k):
        return union(KP.tube(cr, [k * w for w in (0.006, 0.022, 0.030, 0.036, 0.036, 0.033, 0.028, 0.018, 0.004)], bend=0.02),
                     *[KP.tube(q, [k * w for w in (0.026, 0.018, 0.012, 0.003)[:len(q) - 1] + (0.003,)], bend=0.02) for q in br])
    m = crack(1.0)
    ru, rv = np.abs(np.mod(v / 0.86 * 9 + 0.42, 1) - 0.5) * 0.86 / 9, np.abs(np.mod(u / 0.62 * 7 + 0.4, 1) - 0.5) * 0.62 / 7
    rr = np.minimum(np.hypot(su - 0.040, ru), np.hypot(sv - 0.046, rv)) / 0.0185
    riv = f32(np.clip((1 - rr) * 2.6, 0, 1)) * hull * f32(np.clip((d - 0.050) / 0.08, 0, 1)) * (1 - np.clip(blur(m, 0.030) * 2.6, 0, 1))      # no rivets where it is torn
    cv.mul(shift(riv, 0.0035, 0.005) * (1 - riv), 0.55)
    cv.over('#c4d2e4', riv * 0.90)
    cv.over('#d8e4f2', shift(f32(seam), 0.0, 0.0065) * hull * f32(np.clip(d / 0.10, 0, 1)) * 0.22)
    # --- pool of light and the crack in it
    lx, ly = 0.585, 0.440
    px, py, prx, pry = 0.735, 0.790, 0.235, 0.115
    cone = poly([(lx, ly - 0.020), (lx + 0.02, ly + 0.018), (px - prx * 0.92, py + 0.030), (px - prx * 0.3, py + pry), (px + prx * 0.5, py + pry * 0.9), (px + prx, py), (px + prx * 0.75, py - pry * 0.7)], soft=3)
    cv.add('#ffe9a8', cone * np.clip(1.10 - np.hypot(XN - lx, YN - ly) / 0.62, 0, 1) * 0.42)
    pool = ell(px, py, prx, pry, soft=5)
    cv.add('#fff0c0', pool * 0.20)
    cv.mul(np.clip(blur(m, 0.045) * 2.2, 0, 1), 0.55)
    cv.add('#ff4a08', np.clip(blur(m, 0.034) * 2.0, 0, 1) * 0.85)
    cv.add('#ff7a14', np.clip(blur(m, 0.012) * 1.6, 0, 1))
    cv.over('#ff9420', m)
    cv.over('#fff8d8', crack(0.56))
    # --- the mite: far legs, body, near legs
    gx, gy = 0.300, 0.500
    cv.mul(blur(ell(gx + 0.03, 0.800, 0.235, 0.055), 0.020), 0.55)
    yel, dk = '#ffb52a', '#3a4452'

    def leg(pts, dark):
        cv.shape(KP.tube(pts[1:], (0.034, 0.018)), mix('#9aa8b8', '#1a2230', dark), bevel=0.010, gloss=0.6, shadow=0.25)
        cv.shape(KP.tube(pts[:2], (0.044, 0.036)), mix(yel, '#3a2a10', dark), bevel=0.012, gloss=0.5, shadow=0.25)
        cv.shape(ell(*pts[1], 0.024), mix('#5a6674', '#1a2230', dark), bevel=0.010, gloss=0.6, shadow=0.1)
        cv.shape(ell(pts[2][0], pts[2][1] + 0.004, 0.026, 0.013), mix(dk, '#10141c', dark), bevel=0.007, gloss=0.5, shadow=0.2)
    for p in ([(0.215, 0.530), (0.155, 0.425), (0.105, 0.655)], [(0.310, 0.520), (0.330, 0.410), (0.345, 0.640)], [(0.400, 0.530), (0.470, 0.430), (0.500, 0.645)]):
        leg(p, 0.55)
    cv.shape(KP.curve_m([(0.120, 0.500), (0.165, 0.405), (0.275, 0.360), (0.385, 0.395), (0.440, 0.480), (0.400, 0.570), (0.280, 0.610), (0.165, 0.585)]), yel, bevel=0.065, gloss=0.8, shadow=0.35)
    cv.mul(line([(0.275, 0.362), (0.262, 0.480), (0.280, 0.606)], 0.011), 0.50)
    for q in ((0.185, 0.470), (0.215, 0.440)):
        cv.over('#ffe9a8', ell(q[0], q[1], 0.018, 0.012) * 0.55)
    cv.shape(poly([(0.150, 0.555), (0.410, 0.555), (0.380, 0.598), (0.190, 0.605)]), dk, bevel=0.012, gloss=0.4, shadow=0, outline=0.4)
    # head with two lenses and the lamp on its forehead
    cv.shape(KP.tube([(0.420, 0.480), (0.480, 0.470)], (0.085, 0.095)), '#7a8898', bevel=0.020, gloss=0.6, shadow=0.25)
    cv.shape(ell(0.500, 0.470, 0.074, 0.070), yel, bevel=0.032, gloss=0.8, shadow=0.3)
    for x, y, r in ((0.478, 0.482, 0.027), (0.535, 0.488, 0.025)):
        cv.shape(ell(x, y, r, r * 1.08), '#ffffff', bevel=0.010, gloss=0.7, shadow=0, outline=0.7, ow=0.008)
        cv.over('#101820', ell(x + 0.008, y + 0.006, r * 0.52, r * 0.60))
        cv.over('#ffffff', ell(x + 0.003, y - 0.001, r * 0.18))
    la = -26.0                                                               # the lamp on its forehead
    R = lambda m: rot(m, la, 0.525, 0.402)
    cv.shape(R(rrect(0.470, 0.378, 0.560, 0.430, 0.014)), '#46525f', bevel=0.014, gloss=0.8, shadow=0.35)
    cv.shape(R(poly([(0.545, 0.374), (0.590, 0.352), (0.590, 0.456), (0.545, 0.434)])), '#dfe6ee', bevel=0.012, gloss=0.9, shadow=0.3)
    cv.glow(R(ell(0.591, 0.404, 0.018, 0.050)), '#ffe9a0', 0.040, 1.4)
    cv.shape(R(ell(0.591, 0.404, 0.018, 0.051)), '#fffdf0', bevel=0.008, gloss=0.5, shadow=0, outline=0.5, ow=0.008)
    for p in ([(0.185, 0.575), (0.105, 0.520), (0.075, 0.790)], [(0.290, 0.590), (0.265, 0.500), (0.250, 0.835)], [(0.385, 0.575), (0.425, 0.520), (0.440, 0.820)]):
        leg(p, 0.0)
    return fin(cv, 'steel')


@reg
def fb6_habitat_arc_battery():
    """a tame thunderbolt with good aim"""
    cv = Canvas(7232)
    K.space(cv, '#060c22', neb='#122a6a', nstars=80)
    # --- the hull the battery stands on
    yh = 0.840 + 0.30 * (XN - 0.30) ** 2
    hull = f32(np.clip((YN - yh) * U / 1.5 + 0.5, 0, 1))
    cv.over(ramp(np.clip((YN - yh) / 0.16, 0, 1), [(0, '#a8bcd8'), (0.12, '#5a6c86'), (1, '#1c2432')]), hull)
    for x in (0.06, 0.30, 0.54, 0.78):
        cv.mul(line([(x, 0.80), (x + (x - 0.30) * 0.25, 1.02)], 0.009) * hull, 0.5)
    bx, top = 0.270, 0.470
    tx, ty = 0.675, 0.292                                                    # where it strikes
    # --- glow of the discharge on everything
    cv.add('#2a6aff', np.clip(blur(line([(bx, top), (tx, ty)], 0.10), 0.060) * 0.75, 0, 1))
    # --- the warhead, nose down towards us
    a = math.radians(152)                                                    # it points down to the left
    ux, uy = math.cos(a), math.sin(a)
    P = lambda u, v: (tx - 0.020 + 0.0 - u * ux - v * uy, ty + 0.010 - u * uy + v * ux)
    cv.add('#ff8a2a', blur(poly([P(0.20, -0.060), P(0.42, -0.020), P(0.42, 0.020), P(0.20, 0.060)]), 0.018) * 1.0)
    for s in (-1, 1):
        cv.shape(poly([P(0.130, s * 0.055), P(0.235, s * 0.130), P(0.240, s * 0.045)]), '#7a2a24', bevel=0.010, gloss=0.4, shadow=0.2)
    wm = KP.curve_m([P(-0.005, 0.0), P(0.030, 0.036), P(0.085, 0.062), P(0.150, 0.070), P(0.235, 0.064), P(0.245, 0.0), P(0.235, -0.064), P(0.150, -0.070), P(0.085, -0.062), P(0.030, -0.036)])
    vv = (XN - P(0, 0)[0]) * -uy + (YN - P(0, 0)[1]) * ux
    uu = -((XN - P(0, 0)[0]) * ux + (YN - P(0, 0)[1]) * uy)
    cv.shape(wm, ramp(np.clip(uu / 0.24, 0, 1), [(0, '#f04a30'), (0.36, '#d8341e'), (0.38, '#c8d0da'), (1, '#8a96a6')]), bevel=0.045, gloss=0.7, shadow=0.3)
    # --- the bolt: a thick white line that hardly wavers
    rg = np.random.default_rng(11)
    N = 11
    px, py = -(ty - top), (tx - bx)
    q = math.hypot(px, py)
    px, py = px / q, py / q
    J = [0.0] + [0.017 * (-1) ** i * rg.uniform(0.5, 1.2) for i in range(N - 1)] + [0.0]
    pts = [(bx + (tx - bx) * i / N + px * J[i], top + (ty - top) * i / N + py * J[i]) for i in range(N + 1)]
    m = KP.tube(pts, [0.046] * 3 + [0.040] * (N - 4) + [0.036, 0.034], bend=0.05)
    cv.add('#3f8aff', np.clip(blur(m, 0.030) * 1.5, 0, 1))
    cv.add('#7ab8ff', np.clip(blur(m, 0.010) * 1.2, 0, 1))
    cv.over('#ffffff', m)
    for i, dx, dy in ((3, 0.055, 0.075), (5, -0.085, -0.055), (7, 0.080, 0.070), (8, -0.060, -0.060)):       # side branches
        x, y = pts[i]
        b = [(x, y), (x + dx * 0.55 + 0.012, y + dy * 0.45), (x + dx, y + dy), (x + dx * 1.5, y + dy * 1.25)]
        streak(cv, b, '#5a9aff', 0.012, 1.5, 0.95)
    # --- the coil dome: rings of copper on a steel foot
    cv.shape(poly([(bx - 0.215, 0.905), (bx - 0.195, 0.835), (bx + 0.195, 0.835), (bx + 0.215, 0.905)]), hgrad('#c0ccda', '#38424e', bx - 0.2, bx + 0.2), bevel=0.014, gloss=0.6, shadow=0.4)
    for k in range(9):
        t = k / 8.0
        y = 0.826 - 0.262 * math.sin(t * math.pi / 2 * 0.98)
        w = 0.192 * math.cos(t * math.pi / 2 * 0.90) + 0.004
        h = 0.0225 - 0.003 * t
        ringm = union(ell(bx, y + 0.010, w, 0.030 * (0.4 + 0.6 * w / 0.19)), rrect(bx - w, y - h, bx + w, y + h * 0.6, h * 0.8))
        cv.shape(ringm, ramp(np.clip((XN - bx + w) / (2 * w), 0, 1), [(0, '#8a3a14'), (0.16, '#ffd0a0'), (0.34, '#f0823a'), (0.70, '#b04c1c'), (0.92, '#5a1e0a'), (1, '#8ab0ff')]), bevel=0.014, gloss=0.6, shadow=0.35, outline=0.6)
    cv.shape(rect(bx - 0.022, 0.505, bx + 0.022, 0.575), '#e6ecf2', bevel=0.010, gloss=0.8, shadow=0.1)
    cv.shape(ell(bx, top + 0.012, 0.056), '#dfe8f4', bevel=0.034, gloss=1.0, shadow=0.2)
    cv.add('#8fc4ff', blur(ell(bx + 0.02, top - 0.01, 0.045), 0.018) * 0.95)
    spark(cv, bx + 0.018, top - 0.012, 0.120, '#a8d0ff', 1.0, turn=0.5)
    # --- the hit
    hx, hy = pts[-1]
    cv.add('#ffb060', blur(ell(hx - 0.012, hy + 0.008, 0.055), 0.028) * 0.90)
    spark(cv, hx - 0.004, hy + 0.004, 0.150, '#ffffff', 1.0, n=6, turn=0.2)
    spark(cv, hx - 0.004, hy + 0.004, 0.090, '#ffe0a0', 1.0, n=6, turn=0.72)
    return fin(cv, 'steel')


@reg
def fb6_habitat_magistracy():
    """order, order, under the stars"""
    cv = Canvas(7233)
    K.interior(cv, '#241208', '#7a4826', 0.5, 0.38)
    for x in np.arange(-0.02, 1.1, 0.115):                                   # oak panels
        cv.mul(rect(x, 0, x + 0.010, 0.80), 0.5)
        cv.add('#ffc890', rect(x + 0.010, 0, x + 0.015, 0.80) * 0.10)
    wx, wy, wr = 0.5, 0.365, 0.300
    cv.shape(ell(wx, wy, wr + 0.044), '#8a5226', bevel=0.024, gloss=0.7, shadow=0.5)
    cv.shape(ell(wx, wy, wr + 0.012), '#e0b050', bevel=0.008, gloss=0.8, shadow=0, outline=0.5)
    win = ell(wx, wy, wr)

    def view():
        K.space(cv, '#0c1440', neb='#3a4ab0', nstars=230)
        for x, y, r in ((0.285, 0.300, 0.030), (0.735, 0.250, 0.036), (0.660, 0.140, 0.022), (0.330, 0.500, 0.020), (0.745, 0.470, 0.024)):
            spark(cv, x, y, r, '#dfe8ff', 0.95)
    clipped(cv, win, view)
    cv.mul(np.clip(win - ell(wx + 0.010, wy + 0.014, wr - 0.004, soft=4), 0, 1), 0.6)
    # --- the judge
    hx, hy, r = 0.515, 0.330, 0.090
    robe = '#23222c'
    sh = hy + 1.72 * r
    body = KP.curve_m([(hx - 0.055, sh - 0.030), (hx - 0.165, sh + 0.018), (hx - 0.215, sh + 0.110), (hx - 0.245, 0.80), (hx + 0.245, 0.80), (hx + 0.215, sh + 0.110), (hx + 0.165, sh + 0.018), (hx + 0.055, sh - 0.030)])
    cv.shape(KP.tube([(hx, hy + 0.8 * r), (hx, sh + 0.01)], (0.075, 0.085)), '#b97f58', bevel=0.02, gloss=0.1, shadow=0)
    cv.shape(body, robe, bevel=0.060, gloss=0.5, shadow=0.35)
    for g in (-1, 1):
        KP.folds(cv, body, [[(hx + g * 0.055, sh + 0.05), (hx + g * 0.075, sh + 0.12), (hx + g * 0.085, 0.72)], [(hx + g * 0.150, sh + 0.07), (hx + g * 0.165, sh + 0.13), (hx + g * 0.180, 0.72)]], 0.022, 0.45)
    cv.shape(poly([(hx - 0.075, sh - 0.030), (hx - 0.012, sh + 0.020), (hx - 0.052, sh + 0.052)]), '#ffffff', bevel=0.008, gloss=0.2, shadow=0.15)
    cv.shape(poly([(hx + 0.075, sh - 0.030), (hx + 0.012, sh + 0.020), (hx + 0.052, sh + 0.052)]), '#ffffff', bevel=0.008, gloss=0.2, shadow=0.15)
    for g in (-1, 1):                                                        # the bands
        cv.shape(poly([(hx + g * 0.004, sh + 0.012), (hx + g * 0.030, sh + 0.012), (hx + g * 0.038, sh + 0.115), (hx + g * 0.007, sh + 0.115)]), '#ffffff', bevel=0.007, gloss=0.2, shadow=0.15, ow=0.008)
    toon(cv, hx, hy, r, '#c98a60', '#e8e8ee', 'bob', mood=0, look=-0.05)
    ln = union(ell(hx - 0.40 * r, hy + 0.01, 0.30 * r, 0.27 * r), ell(hx + 0.31 * r, hy + 0.01, 0.30 * r, 0.27 * r))
    cv.add('#ffffff', ln * f32((XN + YN - hx - hy) % 0.052 < 0.030) * 0.12 + ln * 0.10)
    gl = union(ring(hx - 0.40 * r, hy + 0.01, 0.31 * r, 0.28 * r, 0.0068), ring(hx + 0.31 * r, hy + 0.01, 0.31 * r, 0.28 * r, 0.0068), line([(hx - 0.10 * r, hy + 0.006), (hx + 0.01 * r, hy + 0.006)], 0.0068), line([(hx - 0.71 * r, hy), (hx - 0.92 * r, hy - 0.008)], 0.0065), line([(hx + 0.62 * r, hy), (hx + 0.92 * r, hy - 0.008)], 0.0065))
    cv.over('#2a1a10', gl * 0.92)
    # --- raised arm with the gavel
    arm = KP.tube([(hx - 0.165, sh + 0.075), (0.248, 0.490), (0.238, 0.350)], (0.105, 0.100, 0.082))
    hd = (0.236, 0.290)
    cv.shape(KP.tube([(0.236, 0.325), hd], (0.052, 0.058)), '#c98a60', bevel=0.018, gloss=0.2, shadow=0.2)
    cv.shape(arm, robe, bevel=0.032, gloss=0.5, shadow=0.35)
    cv.shape(KP.tube([(0.212, 0.362), (0.264, 0.358)], (0.030, 0.030)), '#ffffff', bevel=0.010, gloss=0.2, shadow=0.1)
    w = 13.0
    cv.shape(rot(rrect(hd[0] - 0.013, hd[1] - 0.150, hd[0] + 0.013, hd[1] + 0.066, 0.012), w, *hd), '#c87a36', bevel=0.010, gloss=0.6, shadow=0.35)
    gm = lambda x0, y0, x1, y1, q: rot(rrect(hd[0] + x0, hd[1] + y0, hd[0] + x1, hd[1] + y1, q), w, *hd)
    cv.shape(gm(-0.105, -0.200, 0.105, -0.104, 0.018), '#b0602a', bevel=0.026, gloss=0.8, shadow=0.4)
    for x in (-0.080, 0.066):
        cv.shape(gm(x, -0.204, x + 0.015, -0.100, 0.004), '#f0c25a', bevel=0.006, gloss=0.8, shadow=0, outline=0.4)
    cv.shape(KP.tube([(hd[0] - 0.026, hd[1] + 0.004), (hd[0] + 0.026, hd[1] - 0.008)], (0.034, 0.034)), '#c98a60', bevel=0.012, gloss=0.2, shadow=0.2)
    # --- the high bench
    cv.shape(rect(-0.3, 0.735, 1.3, 1.05), vgrad('#6a3c1c', '#28140a', 0.735, 1.0), bevel=0.010, gloss=0.3, shadow=0.5)
    for x in (0.155, 0.500, 0.845):
        cv.shape(rrect(x - 0.140, 0.800, x + 0.140, 1.10, 0.012), '#4a2812', bevel=0.014, depth=-1.0, gloss=0.4, shadow=0)
    cv.shape(rrect(-0.3, 0.690, 1.3, 0.752, 0.014), vgrad('#b8743a', '#5a3014', 0.69, 0.752), bevel=0.018, gloss=0.8, shadow=0.5)
    cv.shape(star(0.500, 0.880, 0.062, 5, 0.45), '#f0c25a', bevel=0.014, gloss=0.8, shadow=0.35)
    cv.shape(rrect(0.115, 0.660, 0.225, 0.696, 0.008), '#7a3f1a', bevel=0.012, gloss=0.6, shadow=0.35)                 # sound block
    cv.shape(KP.tube([(hx + 0.175, sh + 0.120), (hx + 0.205, 0.625), (hx + 0.110, 0.678)], (0.100, 0.092, 0.070)), robe, bevel=0.030, gloss=0.5, shadow=0.35)
    cv.shape(KP.tube([(hx + 0.115, 0.676), (hx + 0.060, 0.684)], (0.046, 0.040)), '#c98a60', bevel=0.014, gloss=0.2, shadow=0.2)
    return fin(cv, 'steel')


@reg
def fb6_holographic_amphitheatre():
    """a dancer made of light, and everyone holds their breath"""
    cv = Canvas(7234)
    cv.fill(rgrad(0.5, 0.42, 0.75, '#0d3050', '#02040c', 0.8))
    rng = cv.rng
    # --- the tiers behind: rows of faces in the light of the dancer
    for j, (y, rx, ry, n, r) in enumerate(((0.440, 0.560, 0.150, 15, 0.024), (0.545, 0.475, 0.130, 13, 0.028), (0.660, 0.385, 0.110, 11, 0.032))):
        st = ell(0.5, y + 0.060, rx + 0.05, ry) * f32(YN < y + 0.075)
        cv.shape(sub(ell(0.5, y + 0.055, rx + 0.06, ry + 0.02), ell(0.5, y + 0.085, rx + 0.03, ry)) * f32(YN < y + 0.090), '#123048', bevel=0.012, gloss=0.3, shadow=0.4, outline=0.5)
        for i in range(n):
            a = math.radians(188 + 164.0 * (i + 0.5) / n + rng.uniform(-1.5, 1.5))
            x, yy = 0.5 + rx * math.cos(a), y + 0.045 + ry * math.sin(a)
            if abs(x - 0.5) < 0.055:
                continue
            q = r * rng.uniform(0.92, 1.08)
            coat = ('#1f4a6a', '#2a3a6a', '#4a2f5a', '#1a5a5a')[rng.integers(4)]
            cv.shape(KP.shoulders_m(x, yy + 1.1 * q, 6.6 * q, 3.6 * q) * f32(YN < yy + 2.9 * q), coat, bevel=0.5 * q, gloss=0.2, shadow=0.2, outline=0.5, ow=0.006)
            cv.shape(ell(x, yy, q * 0.92, q), mix(('#e8b890', '#a8704a', '#d8a47a', '#7a4a30')[rng.integers(4)], '#5ae0ff', 0.45), bevel=0.4 * q, gloss=0.2, shadow=0.1, outline=0.5, ow=0.006)
            cv.over(('#141018', '#3a2418', '#c8c8d0', '#5a3a1a')[rng.integers(4)], ell(x, yy - 0.35 * q, q * 1.0, q * 0.75) * f32(YN < yy - 0.15 * q))
    # --- the projector disc and its cone of light
    cone = poly([(0.355, 0.755), (0.645, 0.755), (0.830, -0.05), (0.170, -0.05)], soft=12)
    cv.add('#28c8f0', cone * np.clip((YN + 0.05) / 0.85, 0, 1) ** 1.6 * 0.34)
    cv.shape(ell(0.5, 0.768, 0.215, 0.050), '#22415a', bevel=0.012, gloss=0.6, shadow=0.4)
    cv.glow(ell(0.5, 0.760, 0.165, 0.034), '#2ad8ff', 0.050, 1.0)
    cv.over(rgrad(0.5, 0.760, 0.17, '#ffffff', '#3ae0ff', 0.8), ell(0.5, 0.760, 0.168, 0.034))
    # --- the dancer on one toe
    k = 1.20
    T = lambda x, y: (0.485 + (x - 0.5) * k, 0.752 + (y - 0.742) * k)
    Q = lambda pts: [T(*p) for p in pts]
    w = lambda *a: tuple(q * k for q in a)
    ribbon = [T(*p) for p in ((0.700, 0.180), (0.765, 0.215), (0.775, 0.300), (0.700, 0.345), (0.640, 0.400), (0.690, 0.470), (0.775, 0.500), (0.790, 0.575), (0.720, 0.620))]
    rb = KP.tube(ribbon, w(0.006, 0.020, 0.022, 0.018, 0.020, 0.022, 0.018, 0.016, 0.004), bend=0.35)
    cv.glow(rb, '#ff4aa8', 0.025, 0.8)
    cv.over(vgrad('#ffd0ee', '#ff6ac0', T(0, 0.18)[1], T(0, 0.62)[1]), rb * 0.95)
    leg2 = KP.tube(Q([(0.482, 0.478), (0.372, 0.462), (0.262, 0.398), (0.212, 0.362)]), w(0.064, 0.046, 0.026, 0.012))
    leg1 = KP.tube(Q([(0.492, 0.478), (0.512, 0.590), (0.501, 0.700), (0.500, 0.742)]), w(0.066, 0.047, 0.026, 0.014))
    arm2 = KP.tube(Q([(0.512, 0.326), (0.425, 0.300), (0.345, 0.222), (0.325, 0.200)]), w(0.030, 0.024, 0.017, 0.010))
    arm1 = KP.tube(Q([(0.540, 0.328), (0.625, 0.270), (0.690, 0.192), (0.706, 0.172)]), w(0.031, 0.025, 0.017, 0.010))
    trunk = KP.curve_m(Q([(0.528, 0.292), (0.556, 0.318), (0.556, 0.362), (0.530, 0.415), (0.530, 0.480), (0.470, 0.490), (0.468, 0.440), (0.482, 0.400), (0.488, 0.345), (0.500, 0.312)]))
    neck = KP.tube(Q([(0.526, 0.312), (0.536, 0.262)]), w(0.030, 0.026))
    hd = T(0.544, 0.246)
    head = union(KP.head_m(hd[0], hd[1], 0.50 * k, 1), ell(*T(0.508, 0.222), 0.020 * k, 0.018 * k))
    body = union(leg2, leg1, arm2, arm1, trunk, neck, head)
    cv.add('#20c8ff', np.clip(blur(body, 0.050) * 1.10, 0, 1))
    cv.add('#40dcff', np.clip(blur(body, 0.014) * 0.95, 0, 1))
    for m, t in ((arm2, 0.72), (leg2, 0.80), (leg1, 0.95), (trunk, 1.0), (neck, 0.9), (head, 1.0), (arm1, 1.0)):
        cv.over('#0a5a8a', np.clip(blur(m, 0.005) * 1.2 - m, 0, 1) * 0.55)
        cv.over(mix('#58dcf8', '#e8feff', t), m)
        cv.over('#28a8e0', np.clip(m - shift(m, -0.010, -0.007), 0, 1) * 0.75)
    cv.over('#0a4a78', KP.tube(Q([(0.556, 0.243), (0.566, 0.243)]), w(0.008, 0.007)) * 0.9)
    # the skirt, rose
    sk = KP.curve_m(Q([(0.470, 0.418), (0.530, 0.410), (0.580, 0.455), (0.622, 0.520), (0.560, 0.532), (0.500, 0.520), (0.430, 0.548), (0.352, 0.535), (0.300, 0.470), (0.390, 0.440)]))
    cv.glow(sk, '#ff4aa8', 0.030, 0.6)
    cv.over(hgrad('#ff7ac8', '#ffd4ee', T(0.32, 0)[0], T(0.60, 0)[0]), sk * 0.94)
    for a, b in (((0.490, 0.418), (0.345, 0.520)), ((0.500, 0.418), (0.430, 0.540)), ((0.510, 0.416), (0.515, 0.520)), ((0.520, 0.414), (0.585, 0.518))):
        cv.over('#d83a98', line(Q([a, b]), 0.0085, soft=1.0) * sk * 0.60)
    bodice = trunk * f32(YN > T(0, 0.335)[1]) * f32(YN < T(0, 0.440)[1])
    cv.over('#ff9ad4', bodice * 0.85)
    y_ = np.clip(0.5 + 0.5 * np.cos(2 * math.pi * YN / 0.034), 0, 1) ** 3         # faint lines of the picture
    cv.mul(f32(y_) * union(body, sk, rb), 0.16)
    # --- the front rows: dark heads with a bright rim
    for x, y, r, st in ((0.120, 0.880, 0.072, 'bun'), (0.315, 0.915, 0.074, 'short'), (0.695, 0.920, 0.075, 'long'), (0.885, 0.875, 0.072, 'short')):
        m = union(KP.shoulders_m(x, y + 1.12 * r, 6.4 * r, 3.5 * r), ell(x, y, r * 0.94, r * 1.05), rect(x - 0.45 * r, y + 0.6 * r, x + 0.45 * r, y + 1.5 * r))
        if st == 'bun':
            m = union(m, ell(x, y - 1.22 * r, 0.42 * r, 0.36 * r))
        if st == 'long':
            m = union(m, KP.curve_m([(x - 0.95 * r, y), (x - 1.05 * r, y + 1.2 * r), (x - 0.7 * r, y + 1.75 * r), (x + 0.7 * r, y + 1.75 * r), (x + 1.05 * r, y + 1.2 * r), (x + 0.95 * r, y), (x, y - 1.05 * r)]))
        cv.mul(np.clip(blur(m, 0.012) * 1.3, 0, 1), 0.55)
        cv.over(vgrad('#0c1c30', '#04080f', y - r, y + 2 * r), m)
        cv.over('#7aeaff', np.clip(m - shift(m, 0.0, 0.0125), 0, 1) * 0.90)
    # a child on someone's shoulders who has to point
    x, y, r = 0.505, 0.850, 0.050
    kid = union(ell(x, y, r * 0.95, r), KP.shoulders_m(x, y + 1.1 * r, 6.0 * r, 3.0 * r), KP.tube([(x + 0.055, y + 0.085), (x + 0.085, y + 0.010), (x + 0.060, y - 0.075)], (0.034, 0.030, 0.024)))
    cv.mul(np.clip(blur(kid, 0.012) * 1.3, 0, 1), 0.55)
    cv.over(vgrad('#0c1c30', '#04080f', y - r, y + 2 * r), kid)
    cv.over('#7aeaff', np.clip(kid - shift(kid, 0.0, 0.0115), 0, 1) * 0.90)
    return fin(cv, 'steel')


@reg
def fb6_orbital_chartered_exchange():
    """the old trade and the new one"""
    cv = Canvas(7235)
    K.interior(cv, '#2a100a', '#7a3a1e', 0.5, 0.35)
    # --- the window
    x0, y0, x1, y1 = 0.085, 0.085, 0.915, 0.665
    cv.shape(rrect(x0 - 0.030, y0 - 0.030, x1 + 0.030, y1 + 0.030, 0.090), '#d29a3c', bevel=0.018, gloss=0.8, shadow=0.5)
    win = rrect(x0, y0, x1, y1, 0.065)

    def view():
        K.space(cv, '#0c1a4a', neb='#2a4aa8', nstars=110)
        K.limb(cv, 'neptune', 0.545, 0.95, cx=0.75)
        # the freighter: blunt, boxy, proud of it
        fx, fy, a = 0.755, 0.255, math.radians(-7)
        P = lambda u, v: (fx + u * math.cos(a) - v * math.sin(a), fy + u * math.sin(a) + v * math.cos(a))
        B = lambda u0, v0, u1, v1: poly([P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)])
        cv.add('#4ab8ff', np.clip(blur(poly([P(-0.140, -0.034), P(-0.300, 0.0), P(-0.140, 0.034)]), 0.014) * 1.4, 0, 1))
        cv.over('#eafaff', blur(poly([P(-0.140, -0.018), P(-0.215, 0.0), P(-0.140, 0.018)]), 0.004))
        cv.shape(B(-0.120, -0.014, 0.110, 0.014), '#6a7684', bevel=0.006, gloss=0.5, shadow=0.3)
        for i, u in enumerate((-0.088, -0.034, 0.020)):
            for j, v in enumerate((-0.058, 0.006)):
                cv.shape(B(u, v, u + 0.049, v + 0.052), ('#f0802a', '#e8edf2', '#2f9a9a', '#e8edf2', '#f0802a', '#f2c23a')[i * 2 + j], bevel=0.007, gloss=0.4, shadow=0.2, outline=0.6, ow=0.008)
        cv.shape(B(-0.150, -0.046, -0.096, 0.046), '#8a96a4', bevel=0.012, gloss=0.6, shadow=0.2)
        cv.shape(poly([P(0.078, -0.064), P(0.128, -0.058), P(0.146, -0.030), P(0.146, 0.040), P(0.128, 0.062), P(0.078, 0.064)]), '#dfe6ee', bevel=0.014, gloss=0.6, shadow=0.2)
        cv.shape(B(0.106, -0.034, 0.141, -0.010), '#ffd878', bevel=0.004, gloss=0.6, shadow=0, outline=0.7, ow=0.008)
    clipped(cv, win, view)
    cv.mul(np.clip(win - rrect(x0 + 0.010, y0 + 0.014, x1 + 0.02, y1 + 0.02, 0.060, soft=4), 0, 1), 0.65)
    # --- the desk
    n = samp(tile(1.5, 560, sx=3.0), XN * 0.8, YN * 2.4)
    dk = ramp(np.clip((YN - 0.735) / 0.265, 0, 1), [(0, '#c0623a'), (0.25, '#a04a26'), (1, '#5a2010')]) * (1 + 0.08 * n)[..., None]
    cv.shape(rect(-0.3, 0.735, 1.3, 1.10), f32(np.clip(dk, 0, 1)), bevel=0.010, gloss=0.3, shadow=0.45, grad=0)
    # --- the model on its stand
    k, ox, oy = 1.06, -0.028, -0.032
    T = lambda x, y: (ox + x * k, oy + y * k)
    Q = lambda pts: [T(*p) for p in pts]
    cv.mul(blur(ell(*T(0.40, 0.795), 0.26, 0.022), 0.012), 0.6)
    cv.shape(rrect(*T(0.215, 0.768), *T(0.590, 0.805), 0.010), '#7a3418', bevel=0.012, gloss=0.7, shadow=0.35)
    for x in (0.300, 0.505):
        cv.shape(KP.tube(Q([(x, 0.700), (x, 0.768)]), (0.034, 0.022)), '#e8b848', bevel=0.010, gloss=0.9, shadow=0.25)
    # masts, yards, sails: the wind comes from the left
    mast = '#8a5426'
    for x, top, foot in ((0.238, 0.235, 0.56), (0.385, 0.120, 0.58), (0.535, 0.175, 0.57)):
        cv.shape(poly(Q([(x - 0.006, top), (x + 0.006, top), (x + 0.011, foot), (x - 0.011, foot)])), mast, bevel=0.005, gloss=0.4, shadow=0.2)
    cv.shape(poly(Q([(0.625, 0.560), (0.760, 0.468), (0.765, 0.478), (0.640, 0.585)])), mast, bevel=0.005, gloss=0.4, shadow=0.2)

    def sail(x, y, w0, w1, h, b):
        """a square sail: x, y = middle of its upper yard, widths w0 / w1, height h, belly b"""
        m = KP.curve_m(Q([(x - w0, y), (x, y - 0.004), (x + w0, y), (x + w0 + b * 0.8, y + h * 0.35), (x + w1 + b, y + h * 0.72), (x + w1 + b * 0.45, y + h), (x + b * 0.4, y + h * 0.90), (x - w1 + b * 0.1, y + h), (x - w1 + b * 0.75, y + h * 0.60), (x - w0 + b * 0.45, y + h * 0.28)]))
        X0, X1 = T(x - w1, 0)[0], T(x + w1 + b, 0)[0]
        cv.shape(m, hgrad('#fffdf4', '#d8b98a', X0 + 0.02, X1 + 0.01), bevel=0.020, gloss=0.2, shadow=0.35, outline=0.6, ow=0.009)
        cv.shape(poly(Q([(x - w0 - 0.012, y - 0.007), (x + w0 + 0.012, y - 0.007), (x + w0 + 0.012, y + 0.006), (x - w0 - 0.012, y + 0.006)])), mast, bevel=0.004, gloss=0.4, shadow=0.1, outline=0.5, ow=0.007)
    cv.shape(KP.curve_m(Q([(0.548, 0.235), (0.690, 0.505), (0.628, 0.520), (0.575, 0.505)])), '#f6ead0', bevel=0.012, gloss=0.2, shadow=0.25, outline=0.6, ow=0.009)
    cv.shape(KP.curve_m(Q([(0.600, 0.330), (0.752, 0.474), (0.700, 0.505), (0.655, 0.490)])), '#fffaf0', bevel=0.012, gloss=0.2, shadow=0.2, outline=0.6, ow=0.009)
    sail(0.238, 0.262, 0.030, 0.042, 0.090, 0.020)
    sail(0.238, 0.368, 0.044, 0.056, 0.130, 0.024)
    sail(0.535, 0.200, 0.034, 0.046, 0.090, 0.022)
    sail(0.535, 0.305, 0.048, 0.060, 0.105, 0.026)
    sail(0.535, 0.424, 0.062, 0.070, 0.112, 0.028)
    sail(0.385, 0.148, 0.038, 0.052, 0.105, 0.024)
    sail(0.385, 0.268, 0.054, 0.068, 0.125, 0.030)
    sail(0.385, 0.408, 0.070, 0.080, 0.135, 0.032)
    for x, y, c in ((0.238, 0.232, '#d8342a'), (0.385, 0.116, '#d8342a'), (0.535, 0.171, '#d8342a')):                    # pennants
        cv.shape(KP.curve_m(Q([(x, y - 0.012), (x + 0.040, y - 0.020), (x + 0.085, y - 0.004), (x + 0.040, y + 0.002), (x, y + 0.012)])), c, bevel=0.004, gloss=0.3, shadow=0.15, outline=0.5, ow=0.007)
    # the hull
    hull = KP.curve_m(Q([(0.112, 0.470), (0.215, 0.500), (0.222, 0.538), (0.390, 0.566), (0.545, 0.548), (0.560, 0.528), (0.660, 0.520), (0.662, 0.560), (0.628, 0.640), (0.570, 0.702), (0.420, 0.722), (0.230, 0.714), (0.168, 0.672), (0.134, 0.580)]), 5)
    cv.shape(hull, vgrad('#a85a2a', '#5a2410', T(0, 0.50)[1], T(0, 0.72)[1]), bevel=0.028, gloss=0.6, shadow=0.45)
    belt = KP.curve_m(Q([(0.10, 0.553), (0.24, 0.585), (0.40, 0.602), (0.55, 0.592), (0.70, 0.556), (0.70, 0.592), (0.55, 0.634), (0.40, 0.645), (0.24, 0.628), (0.10, 0.592)]))
    cv.over(vgrad('#ffe08a', '#d8962a', T(0, 0.56)[1], T(0, 0.65)[1]), belt * hull * 0.95)
    for x, y in ((0.195, 0.593), (0.255, 0.607), (0.318, 0.615), (0.382, 0.621), (0.446, 0.620), (0.510, 0.614), (0.572, 0.602)):
        cv.shape(rot(rrect(T(x, y)[0] - 0.013, T(x, y)[1] - 0.012, T(x, y)[0] + 0.013, T(x, y)[1] + 0.012, 0.003), -(x - 0.40) * -34, *T(x, y)), '#2a0f08', bevel=0.004, depth=-1.0, gloss=0.2, shadow=0, outline=0.5, ow=0.006)
    cv.over('#ffe08a', KP.tube(Q([(0.118, 0.482), (0.215, 0.512)]), (0.014, 0.012)) * hull)
    for x in (0.150, 0.182):
        cv.shape(rrect(T(x, 0)[0] - 0.010, T(0, 0.522)[1] - 0.010 + (x - 0.15) * 0.3, T(x, 0)[0] + 0.010, T(0, 0.522)[1] + 0.012 + (x - 0.15) * 0.3, 0.003), '#ffe9a0', bevel=0.003, gloss=0.5, shadow=0, outline=0.5, ow=0.006)
    # --- the charter with its seal
    pc = [(0.625, 0.797), (0.895, 0.782), (0.935, 0.905), (0.610, 0.925)]
    pm = KP.curve_m([pc[0], ((pc[0][0] + pc[1][0]) / 2, 0.800), pc[1], (0.935, 0.860), pc[2], (0.780, 0.940), pc[3], (0.612, 0.880)], 4)
    cv.shape(poly(pc), '#f8e8c0', bevel=0.007, gloss=0.2, shadow=0.45, outline=0.6)
    cv.shape(KP.tube([(0.618, 0.794), (0.900, 0.779)], (0.032, 0.030)), '#ffefc8', bevel=0.010, gloss=0.3, shadow=0.25, outline=0.5)
    for t in (0.30, 0.46, 0.62):
        a, b = (0.645 - 0.012 * t, 0.794 + 0.125 * t), (0.875 + 0.030 * t - (0.10 if t > 0.5 else 0.0), 0.782 + 0.122 * t)
        cv.over('#8a6a3a', line([a, b], 0.0095) * 0.75)
    for s in (-1, 1):
        cv.shape(poly([(0.850, 0.860), (0.850 + s * 0.030, 0.938), (0.850 + s * 0.008, 0.930), (0.850 - s * 0.012, 0.944)]), '#a81a18', bevel=0.005, gloss=0.3, shadow=0.2, ow=0.008)
    cv.shape(regpoly(0.850, 0.858, 0.049, 14), '#d8241e', bevel=0.012, gloss=0.8, shadow=0.35)
    cv.shape(ell(0.850, 0.858, 0.031), '#c01a18', bevel=0.008, depth=-1.0, gloss=0.6, shadow=0, outline=0.4)
    cv.shape(star(0.850, 0.858, 0.021, 5, 0.45), '#ff7a62', bevel=0.005, gloss=0.6, shadow=0, outline=0.3)
    return fin(cv, 'steel')


def crab(cv, x, y, s, up=(0.0, 0.0), turn=(24, -24)):
    """a servicing crab with spanners for claws: x, y = middle of the shell, s = its width"""
    P = lambda u, v: (x + u * s, y + v * s)
    ow = min(0.012, 0.004 + 0.022 * s)
    sh = lambda m, c, bv, g=0.6, sd=0.3: cv.shape(m, c, bevel=bv * s, gloss=g, shadow=sd, outline=0.65, ow=ow)
    org, steel = '#ff7a1c', '#b8c4d0'
    cv.mul(blur(ell(*P(0.03, 0.50), 0.86 * s, 0.085 * s), 0.035 * s), 0.55)
    for g in (-1, 1):
        for a, b, c, d in (((0.34, 0.02), (0.74, -0.14), (0.97, 0.36), 0.60), ((0.34, 0.12), (0.68, 0.06), (0.76, 0.47), 0.80), ((0.24, 0.18), (0.44, 0.24), (0.42, 0.55), 1.0)):
            p = [P(g * a[0], a[1]), P(g * b[0], b[1]), P(g * c[0], c[1])]
            sh(KP.tube(p[1:], (0.088 * s, 0.040 * s)), mix('#4a5664', steel, d), 0.025)
            sh(KP.tube(p[:2], (0.120 * s, 0.098 * s)), mix('#8a3408', org, d), 0.035)
            sh(ell(*p[1], 0.062 * s), mix('#3a4452', '#8a96a4', d), 0.025, sd=0.1)
    # --- arms and spanners
    for i, g in enumerate((-1, 1)):
        e, w = P(g * 0.72, -0.30 - up[i]), P(g * 0.655, -0.60 - up[i])
        c = P(g * 0.600, -0.86 - up[i])
        r = 0.245 * s
        jaw = sub(ell(*c, r, r * 1.02), rot(rect(c[0] - 0.098 * s, c[1] - 0.6 * s, c[0] + 0.098 * s, c[1] + 0.045 * s), turn[i], *c))
        sh(union(jaw, KP.tube([w, c], (0.15 * s, 0.13 * s)) * (1 - np.clip(rot(rect(c[0] - 0.098 * s, c[1] - 0.6 * s, c[0] + 0.098 * s, c[1] + 0.045 * s), turn[i], *c), 0, 1))), '#cfd8e2', 0.050, 0.9, 0.35)
        sh(KP.tube([P(g * 0.36, -0.08), e], (0.125 * s, 0.115 * s)), org, 0.035)
        sh(KP.tube([e, w], (0.120 * s, 0.135 * s)), org, 0.035)
        sh(ell(*e, 0.075 * s), '#8a96a4', 0.03, sd=0.1)
    # --- eye stalks
    for g in (-1, 1):
        sh(KP.tube([P(g * 0.13, -0.18), P(g * 0.155, -0.42)], (0.060 * s, 0.050 * s)), '#8a3408', 0.02)
    # --- shell
    m = KP.curve_m([P(*q) for q in ((-0.52, 0.00), (-0.44, -0.18), (-0.22, -0.28), (0, -0.30), (0.22, -0.28), (0.44, -0.18), (0.52, 0.00), (0.40, 0.19), (0.17, 0.28), (-0.17, 0.28), (-0.40, 0.19))])
    sh(m, vgrad('#ff9a3a', '#e05a08', y - 0.30 * s, y + 0.28 * s), 0.130, 0.8, 0.4)
    if s > 0.2:
        for q in ((-0.26, -0.14, 0.040), (0.26, -0.14, 0.040), (0.0, -0.19, 0.050)):
            cv.shape(ell(*P(q[0], q[1]), q[2] * s, q[2] * 0.8 * s), '#ffb868', bevel=0.012 * s, gloss=0.5, shadow=0, outline=0.4, ow=0.007)
    cv.over('#5a1e04', line([P(-0.18, 0.085), P(-0.09, 0.145), P(0, 0.160), P(0.09, 0.145), P(0.18, 0.085)], max(0.045 * s, 0.008)) * 0.95)
    for g in (-1, 1):
        q = P(g * 0.160, -0.45)
        sh(ell(*q, 0.112 * s, 0.118 * s), '#ffffff', 0.05, 0.5, 0.2)
        cv.over('#0e2a4a', ell(q[0] - 0.018 * s, q[1] + 0.012 * s, 0.060 * s, 0.068 * s))
        cv.over('#ffffff', ell(q[0] - 0.040 * s, q[1] - 0.018 * s, 0.024 * s))


@reg
def fb6_robotic_maintenance_swarm():
    """nobody ever has to tell them twice"""
    cv = Canvas(7236)
    K.space(cv, '#070b1a', neb='#142a5a', nstars=90)
    yh = 0.440 + 0.22 * (XN - 0.45) ** 2
    d = np.clip(YN - yh, 0, None)
    hull = f32(np.clip((YN - yh) * U / 1.5 + 0.5, 0, 1))
    c = ramp(np.clip(d / 0.55, 0, 1), [(0, '#ffffff'), (0.10, '#dfe6ee'), (0.5, '#c4ced8'), (1, '#8c98a6')])
    cv.over(c, hull)
    k = 0.30 / (d + 0.10)                                                    # plates in perspective
    u, v = (XN - 0.45) * k, k
    fu, fv = u / 0.62 + 0.5, v / 0.62 + 0.30
    su, sv = np.abs(fu - np.round(fu)) * 0.62 / k, np.abs(fv - np.round(fv)) * 0.62 / (k * k / 0.30)
    seam = np.maximum(np.clip((0.0048 - su) * U + 0.5, 0, 1), np.clip((0.0044 - sv) * U + 0.5, 0, 1))
    cv.mul(f32(seam) * hull * f32(np.clip(d / 0.04, 0, 1)), 0.45)
    # --- three small ones on the horizon
    crab(cv, 0.150, 0.440, 0.105)
    crab(cv, 0.505, 0.405, 0.100, up=(0.10, 0.0))
    crab(cv, 0.850, 0.450, 0.105, up=(0.0, 0.12))
    # --- an open flap with its glowing works, a big bolt that needs a hand
    crab(cv, 0.500, 0.700, 0.375, up=(0.02, 0.02))
    for x, y, r in ((0.165, 0.885, 0.052), (0.835, 0.890, 0.052)):
        cv.mul(blur(ell(x + 0.012, y + 0.030, r * 1.25, r * 0.45), 0.010), 0.5)
        hx = [(x + r * math.cos(math.radians(a)), y + 0.52 * r * math.sin(math.radians(a))) for a in range(10, 370, 60)]
        side = union(poly(hx), poly([(px, py + 0.032) for px, py in hx]), poly([(x - r * 0.985, y + 0.005), (x + r * 0.985, y + 0.005), (x + r * 0.97, y + 0.036), (x - r * 0.97, y + 0.036)]))
        cv.shape(side, '#7a8694', bevel=0.010, gloss=0.6, shadow=0.35)
        cv.shape(poly(hx), '#d8e0e8', bevel=0.010, gloss=0.8, shadow=0, outline=0.5)
    return fin(cv, 'steel')


@reg
def fb6_light_lag_broadcast_relay():
    """good evening Mars, and good night Saturn"""
    cv = Canvas(7237)
    K.space(cv, '#0c1c54', neb='#2448a8', nstars=110)
    mx, my, R = 0.350, 0.475, 0.255
    # --- waves run out, getting weaker
    for i, q in enumerate((0.330, 0.410, 0.495, 0.588, 0.685, 0.790)):
        a = (1.0, 0.90, 0.78, 0.64, 0.50, 0.38)[i]
        m = arc(mx, my, q, q, -76, 14, 0.0215 - 0.0014 * i, soft=1.0)
        cv.add('#3f8aff', np.clip(blur(m, 0.016) * 1.1 * a, 0, 1))
        cv.over(mix('#fff0c0', '#8ac0ff', i / 5.0), m * a)
    K.planet(cv, 0.742, 0.425, 0.066, 'mars', light=(-0.35, -0.25), base='#d8542a')
    K.planet(cv, 0.800, 0.175, 0.062, 'saturn', light=(-0.35, -0.25))
    # --- desk
    cv.shape(rect(-0.3, 0.870, 1.3, 1.05), vgrad('#3a4a78', '#0c1430', 0.87, 1.0), bevel=0.010, gloss=0.6, shadow=0.4)
    # --- foot and rod
    chrome = [(0, '#5a6a84'), (0.18, '#ffffff'), (0.36, '#b8c4d8'), (0.52, '#3a4660'), (0.70, '#8c9cb8'), (0.86, '#e8f0fa'), (1, '#4a5874')]
    cv.mul(blur(ell(mx + 0.02, 0.920, 0.165, 0.024), 0.010), 0.6)
    cv.shape(union(ell(mx, 0.905, 0.140, 0.030), rect(mx - 0.14, 0.885, mx + 0.14, 0.905), ell(mx, 0.885, 0.140, 0.030)), hgrad('#8a9ab8', '#2a3654', mx - 0.14, mx + 0.14), bevel=0.010, gloss=0.6, shadow=0.35)
    cv.shape(ell(mx, 0.883, 0.128, 0.025), '#aab8d0', bevel=0.010, gloss=0.8, shadow=0, outline=0.4)
    cv.shape(rect(mx - 0.021, my + R - 0.02, mx + 0.021, 0.885), ramp(np.clip((XN - mx + 0.021) / 0.042, 0, 1), chrome), bevel=0.004, gloss=0.2, shadow=0.25, grad=0)
    cv.shape(rrect(mx - 0.040, my + R - 0.012, mx + 0.040, my + R + 0.040, 0.012), ramp(np.clip((XN - mx + 0.04) / 0.08, 0, 1), chrome), bevel=0.010, gloss=0.3, shadow=0.25, grad=0)
    # --- the hoop
    cv.mul(np.clip(blur(ring(mx + 0.010, my + 0.014, R - 0.014, R - 0.014, 0.034), 0.010), 0, 1), 0.55)
    dd = np.hypot(XN - mx, YN - my)
    an = np.arctan2(YN - my, XN - mx)
    sheen = 0.5 + 0.5 * np.cos(2 * (an + math.radians(52)))
    hoop = ring(mx, my, R - 0.014, R - 0.014, 0.036)
    cv.shape(hoop, lerp3('#5a6a88', '#ffffff', f32(sheen ** 1.6)), bevel=0.016, gloss=0.7, shadow=0, outline=0.7, grad=0)
    # --- four springs
    for k in range(4):
        a = math.radians(45 + 90 * k)
        r0, r1 = 0.172, R - 0.026
        zz = []
        for j in range(9):
            q = r0 + (r1 - r0) * j / 8.0
            o = 0.0 if j in (0, 8) else 0.0200 * (-1) ** j
            zz.append((mx + q * math.cos(a) - o * math.sin(a), my + q * math.sin(a) + o * math.cos(a)))
        cv.shape(line(zz, 0.0105), '#dfe8f4', bevel=0.004, gloss=0.6, shadow=0.35, outline=0.45, ow=0.006)
        cv.shape(ell(mx + r1 * math.cos(a), my + r1 * math.sin(a), 0.0155), '#e8b848', bevel=0.005, gloss=0.8, shadow=0.1, outline=0.5, ow=0.006)
    # --- the capsule with its grille
    cv.shape(ell(mx, my, 0.184), lerp3('#6a7a98', '#ffffff', f32(sheen ** 1.4)), bevel=0.026, gloss=0.8, shadow=0.45, grad=0)
    cv.shape(ell(mx, my, 0.152), '#c88a2a', bevel=0.010, gloss=0.6, shadow=0, outline=0.6)
    g = ell(mx, my, 0.141)
    cv.over(rgrad(mx - 0.03, my - 0.04, 0.18, '#5a3a14', '#120a05', 0.9), g)
    for t in np.arange(-0.117, 0.118, 0.0390):                               # brass bars
        cv.over(vgrad('#ffe89a', '#d8921e', my - 0.13, my + 0.13), rect(mx - 0.15, my + t - 0.0105, mx + 0.15, my + t + 0.0105) * g)
        cv.over('#fff6d0', rect(mx - 0.15, my + t - 0.0105, mx + 0.15, my + t - 0.0055) * g * 0.55)
    cv.mul(g * f32(np.clip((dd - 0.060) / 0.100, 0, 1) ** 2), 0.55)
    cv.shape(rect(mx - 0.0160, my - 0.152, mx + 0.0160, my + 0.152) * ell(mx, my, 0.153), ramp(np.clip((XN - mx + 0.0160) / 0.032, 0, 1), chrome), bevel=0.005, gloss=0.4, shadow=0.35, grad=0)
    cv.add('#ffffff', rot(ell(mx - 0.080, my - 0.090, 0.052, 0.018, soft=2.0), 44, mx - 0.080, my - 0.090) * 0.55)
    # --- the hour glass: answers take their time
    hx, hb, hh, hw = 0.760, 0.905, 0.265, 0.082
    ym, yt = hb - hh / 2, hb - hh
    cv.mul(blur(ell(hx + 0.014, hb + 0.006, hw * 1.25, 0.016), 0.008), 0.6)
    gl = KP.curve_m([(hx - hw * 0.80, yt + 0.020), (hx - hw * 0.80, yt + 0.060), (hx - hw * 0.34, ym - 0.022), (hx - 0.010, ym), (hx - hw * 0.34, ym + 0.022), (hx - hw * 0.80, hb - 0.060), (hx - hw * 0.80, hb - 0.020),
                     (hx + hw * 0.80, hb - 0.020), (hx + hw * 0.80, hb - 0.060), (hx + hw * 0.34, ym + 0.022), (hx + 0.010, ym), (hx + hw * 0.34, ym - 0.022), (hx + hw * 0.80, yt + 0.060), (hx + hw * 0.80, yt + 0.020)], 5)
    cv.over('#a8d0ff', gl * 0.30)
    sand = '#ffc85a'
    cv.over(vgrad(lighten(sand, 0.3), '#d88a1e', yt, ym), gl * f32(np.clip((YN - (yt + 0.074) - 0.10 * np.clip(0.03 - np.abs(XN - hx), 0, 1)) * U + 0.5, 0, 1)) * f32(YN < ym + 0.004))
    heap = f32(np.clip((YN - (hb - 0.075) - 0.75 * np.abs(XN - hx) * 0.55) * U + 0.5, 0, 1))
    cv.over(vgrad(lighten(sand, 0.4), '#d88a1e', hb - 0.08, hb), gl * heap)
    cv.over('#ffe0a0', rect(hx - 0.0045, ym, hx + 0.0045, hb - 0.05))
    cv.over('#e8f4ff', np.clip(gl - shrink_(gl, 0.006), 0, 1) * 0.75)
    cv.add('#ffffff', rrect(hx - hw * 0.62, yt + 0.030, hx - hw * 0.44, yt + 0.068, 0.006, soft=1.2) * 0.8)
    for x in (hx - hw, hx + hw):
        cv.shape(rect(x - 0.008, yt + 0.01, x + 0.008, hb - 0.01), '#d8a040', bevel=0.005, gloss=0.8, shadow=0.25, ow=0.008)
    for y in (yt, hb - 0.020):
        cv.shape(rrect(hx - hw * 1.24, y, hx + hw * 1.24, y + 0.026, 0.010), '#e2ac48', bevel=0.010, gloss=0.8, shadow=0.3)
    return fin(cv, 'steel')


@reg
def fb6_closed_loop_reagent_works():
    """nothing is ever poured away"""
    cv = Canvas(7238)
    # --- white tiles
    t = 0.142
    tx, ty = np.mod(XN + 0.075, t), np.mod(YN + 0.055, t)
    e = np.minimum(np.minimum(tx, t - tx), np.minimum(ty, t - ty))
    i, j = np.floor((XN + 0.075) / t), np.floor((YN + 0.055) / t)
    q = np.sin(i * 12.9898 + j * 78.233) * 43758.5453
    q = q - np.floor(q)
    c = lerp3('#dfeaee', '#fbfeff', f32(np.clip(0.45 + 0.5 * q, 0, 1))) * (1.03 - 0.26 * np.clip(np.hypot(XN - 0.30, YN - 0.25), 0, 1))[..., None]
    c = c * (1 - 0.10 * f32((ty > t - 0.016) | (tx > t - 0.016)) + 0.05 * f32((ty < 0.014) | (tx < 0.014)))[..., None]
    c = lerp3(f32(c), '#93aab4', f32(np.clip((0.0050 - e) * U + 0.5, 0, 1)))
    cv.fill(f32(np.clip(c, 0, 1)))
    cx, cy, R, w = 0.5, 0.480, 0.285, 0.056
    # --- colour runs with the angle: green, blue, gold, and round again
    an = np.mod(np.degrees(np.arctan2(YN - cy, XN - cx)) - 90, 360) / 360.0   # 0 = bottom, clockwise by the left side
    pal = [(0.0, '#a8c828'), (0.08, '#3fc040'), (0.24, '#1fb45a'), (0.40, '#18a0c8'), (0.50, '#1a6cf0'), (0.592, '#2a50f0'), (0.610, '#ffa81a'), (0.90, '#ffb81e'), (1.0, '#a8c828')]
    liq = ramp(an, pal)
    # --- stand behind the glass
    for x in (0.215, 0.785):
        cv.shape(rect(x - 0.0095, 0.190, x + 0.0095, 0.915), '#5a6674', bevel=0.005, gloss=0.6, shadow=0.35)
    cv.shape(rect(0.215, 0.300, 0.785, 0.316), '#6a7684', bevel=0.005, gloss=0.6, shadow=0.30)
    # --- the bench
    cv.shape(rect(-0.3, 0.900, 1.3, 1.05), vgrad('#5a7a8a', '#22343e', 0.90, 1.0), bevel=0.010, gloss=0.6, shadow=0.35)

    def glass(m, fill, a=0.96, hl=True):
        """a glass vessel m with the liquid in the mask fill"""
        cv.mul(blur(shift(m, 0.014, 0.020), 0.012) * (1 - m), 0.32)
        cv.over('#cfe8f0', m * 0.60)
        inner = shrink_(m, 0.009)
        f = inner * fill
        cv.over(liq, f * a)
        cv.over('#0a2030', np.clip(f - shift(f, -0.014, -0.012), 0, 1) * 0.28)
        cv.add('#ffffff', np.clip(f - shift(f, 0.012, 0.010), 0, 1) * 0.35)
        cv.over('#24485a', np.clip(m - shrink_(m, 0.0055), 0, 1) * 0.85)
        if hl:
            cv.over('#ffffff', np.clip(shift(inner, 0.004, 0.004) * inner - shift(inner, 0.013, 0.012), 0, 1) * 0.60)
    full = np.ones((H, W), np.float32)
    tube = ring(cx, cy, R, R, w)
    cv.mul(blur(shift(tube, 0.014, 0.020), 0.012) * (1 - tube), 0.32)
    cv.over(liq, tube)
    cv.over('#0a2030', np.clip(ring(cx, cy, R - 0.017, R - 0.017, 0.018, soft=2.0), 0, 1) * tube * 0.16)
    cv.over('#24485a', np.clip(tube - shrink_(tube, 0.0055), 0, 1) * 0.85)
    cv.over('#ffffff', ring(cx, cy, R + 0.009, R + 0.009, 0.0085, soft=1.2) * f32(np.clip(0.75 - 0.55 * ((XN - cx) + (YN - cy)) / R, 0.15, 1)))
    for k in range(26):                                                      # bubbles travel along
        a, o = cv.rng.uniform(0, 6.283), cv.rng.uniform(-0.011, 0.011)
        cv.add('#ffffff', ell(cx + (R + o) * math.cos(a), cy + (R + o) * math.sin(a), cv.rng.uniform(0.004, 0.0075)) * 0.7)
    # --- two round flasks, standing on the ring
    for s in (-1, 1):
        x, y, r = cx + s * 0.262, 0.622, 0.142
        body = union(ell(x, y, r), rrect(x - 0.043, y - r - 0.065, x + 0.043, y - r + 0.05, 0.010))
        glass(body, f32(np.clip((YN - (y - 0.045 + 0.006 * np.sin(XN * 60))) * U + 0.5, 0, 1)))
        cv.over(lighten('#3fd070' if s < 0 else '#ffc83a', 0.45), ell(x, y - 0.045, r * 0.90, 0.016) * 0.85)
        cv.shape(rrect(x - 0.056, y - r - 0.080, x + 0.056, y - r - 0.055, 0.010), '#e8b848', bevel=0.008, gloss=0.8, shadow=0.2, outline=0.5, ow=0.008)
        cv.over('#ffffff', rot(ell(x - 0.062, y - 0.062, 0.036, 0.018, soft=1.4), 42, x - 0.062, y - 0.062) * 0.92)
        cv.add('#ffffff', ell(x + 0.055, y + 0.070, 0.036, 0.020, soft=4) * 0.45)
        for u, v, q in ((-0.03, 0.03, 0.010), (0.02, 0.055, 0.013), (0.035, 0.005, 0.008), (-0.055, 0.07, 0.008)):
            cv.add('#ffffff', ring(x + u, y + v, q, q, 0.006) * 0.7)
    # --- the condenser at the top: a jacket with a coil
    y = cy - R
    jac = rrect(cx - 0.185, y - 0.076, cx + 0.185, y + 0.076, 0.040)
    cv.mul(blur(shift(jac, 0.014, 0.022), 0.012) * (1 - jac), 0.32)
    cv.over('#d4ecf6', jac * 0.88)
    for back in (True, False):
        for k in range(6):
            x0 = cx - 0.150 + 0.050 * k
            if back:
                pts = [(x0 + 0.025 + 0.012, y + 0.050), (x0 + 0.050 - 0.012, y - 0.050)]
                cv.over(darken(C(ramp(np.array(0.40 + 0.2 * k / 5), pal)), 0.35), line(pts, 0.017) * 0.55)
            else:
                pts = [(x0 - 0.002, y - 0.050), (x0 + 0.010, y - 0.056), (x0 + 0.036, y + 0.052), (x0 + 0.046, y + 0.050)]
                cv.shape(KP.tube(pts, (0.026, 0.028, 0.028, 0.026)), ramp(np.array(0.40 + 0.2 * k / 5), pal), bevel=0.010, gloss=0.9, shadow=0.2, outline=0.55, ow=0.007)
    cv.over('#24485a', np.clip(jac - shrink_(jac, 0.0055), 0, 1) * 0.85)
    cv.over('#ffffff', rrect(cx - 0.150, y - 0.062, cx + 0.130, y - 0.048, 0.007, soft=1.2) * 0.80)
    for s in (-1, 1):
        cv.shape(rrect(cx + s * 0.185 - 0.018, y - 0.060, cx + s * 0.185 + 0.018, y + 0.060, 0.010), '#e8b848', bevel=0.010, gloss=0.8, shadow=0.25, outline=0.6, ow=0.009)
    # --- the tap below, wide open
    y = cy + R
    cv.shape(rrect(cx - 0.050, y - 0.042, cx + 0.050, y + 0.042, 0.014), '#e8b848', bevel=0.016, gloss=0.9, shadow=0.35)
    cv.shape(rect(cx - 0.010, y - 0.078, cx + 0.010, y - 0.035), '#b87a1c', bevel=0.005, gloss=0.8, shadow=0.1)
    cv.shape(rrect(cx - 0.062, y - 0.098, cx + 0.062, y - 0.070, 0.013), '#e02a22', bevel=0.012, gloss=0.8, shadow=0.35)
    return fin(cv, 'steel', vig=0.2)


def frill_leaf(x0, y0, x1, y1, w, n=13, amp=0.12, p=0.0):
    """mask of a lettuce leaf from its foot (x0, y0) to its tip: broad and round, with a ruffled edge"""
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    pts = []
    k = 6 * n
    for i in range(k):
        a = 2 * math.pi * i / k
        u = 0.5 - 0.5 * math.cos(a)                                          # 0 at the foot, 1 at the tip
        f = 1 + amp * (abs(math.sin(0.5 * n * a + p)) - 0.6) * min(1.0, 2.2 * u)
        q = math.sin(a) * (0.34 + 0.78 * u) * f
        e = 0.5 + (u - 0.5) * (f if u > 0.5 else 1.0)
        pts.append((x0 + ux * L * e - uy * w * 0.60 * q, y0 + uy * L * e + ux * w * 0.60 * q))
    return poly(pts)


def lettuce(cv, x, y, s, tone=0, seed=0, pink=0.55):
    """a head of lettuce: x = middle, y = foot, s = width"""
    pals = (('#1d7030', '#2f9438', '#58bc3e', '#96e054', '#d4f88c'), ('#5a1a4a', '#93305e', '#5aa03a', '#8ad050', '#c8f080'))
    rg = np.random.default_rng(seed * 7 + 3)
    M = Z()
    ow = max(0.005, 0.045 * s)
    for dx, dy, w, k in ((-0.52, -0.26, 0.48, 0), (0.52, -0.26, 0.48, 0), (-0.42, -0.54, 0.54, 1), (0.42, -0.54, 0.54, 1), (-0.14, -0.74, 0.58, 1), (0.18, -0.70, 0.56, 2), (-0.28, -0.42, 0.52, 2), (0.30, -0.40, 0.50, 3), (-0.08, -0.52, 0.50, 3), (0.07, -0.34, 0.44, 4)):
        m = frill_leaf(x, y, x + dx * s + rg.uniform(-0.03, 0.03) * s, y + dy * s, w * s, 11, 0.16, rg.uniform(0, 3))
        cv.shape(m, pals[tone][k], bevel=0.075 * s, gloss=0.35, shadow=0.40, outline=0.45, ow=ow)
        tx, ty = x + dx * s, y + dy * s
        rib = line([(x + dx * 0.1 * s, y + dy * 0.1 * s), (x + dx * 0.75 * s, y + dy * 0.78 * s)], 0.030 * s)
        nx, ny = -dy, dx
        for t in (0.35, 0.58):                                               # side ribs
            for g in (-1, 1):
                rib = union(rib, line([(x + dx * t * s, y + dy * t * s), (x + (dx * (t + 0.18) + g * nx * 0.26) * s, y + (dy * (t + 0.18) + g * ny * 0.26) * s)], 0.018 * s))
        cv.over(lighten(pals[tone][k], 0.45), rib * m * 0.60)
        M = union(M, m)
    if pink:
        cv.add('#ff50e0', np.clip(M - shift(M, 0, 0.07 * s), 0, 1) * pink)
    return M


def berry(cv, x, y, s, a=0.0):
    """a strawberry that hangs from (x, y - 0.6 s)"""
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    P = lambda u, v: (x + (u * ca - v * sa) * s, y + (u * sa + v * ca) * s)
    ow = max(0.005, 0.075 * s)
    m = KP.curve_m([P(*q) for q in ((-0.36, -0.36), (0, -0.44), (0.36, -0.36), (0.50, -0.06), (0.32, 0.34), (0, 0.60), (-0.32, 0.34), (-0.50, -0.06))])
    cv.shape(m, '#e8101e', bevel=0.26 * s, gloss=0.8, shadow=0.45, outline=0.6, ow=ow)
    sd = many([(*P(u, v), 0.030 * s, 0.046 * s) for u, v in ((-0.28, -0.10), (0.0, -0.14), (0.28, -0.10), (-0.15, 0.10), (0.15, 0.10), (0.0, 0.32), (-0.20, 0.29), (0.21, 0.29))])
    cv.over('#ffc84a', sd * m * 0.85)
    cv.add('#ffffff', ell(*P(-0.22, -0.20), 0.11 * s, 0.08 * s, soft=1.0) * 0.7)
    cal = Z()
    for q in (-150, -115, -90, -65, -30, 10, 170):
        q = math.radians(q + a)
        cal = union(cal, KP.tube([P(0, -0.40), (P(0, -0.40)[0] + 0.40 * s * math.cos(q), P(0, -0.40)[1] + 0.34 * s * math.sin(q) + (0.12 * s if math.sin(q) > -0.6 else 0))], (0.17 * s, 0.05 * s)))
    cv.shape(cal, '#5fd048', bevel=0.05 * s, gloss=0.4, shadow=0.2, outline=0.45, ow=ow * 0.8)
    return m


@reg
def fb6_stacked_hydroponic_tiers():
    """salad all the way up"""
    cv = Canvas(7239)
    cv.fill(rgrad(0.5, 0.35, 0.85, '#7230c0', '#12052a', 0.8))
    for x in np.arange(0.02, 1.0, 0.12):                                     # the ribs of the pressure hull behind
        cv.mul(poly([(0.5 + (x - 0.5) * 0.7, 0), (0.5 + (x - 0.5) * 0.7 + 0.010, 0), (0.5 + (x - 0.5) * 1.3 + 0.016, 1), (0.5 + (x - 0.5) * 1.3, 1)]), 0.35)
    hw = lambda y: 0.262 + 0.200 * y
    tiers = [(0.052, 0.46, None, 0.052), (0.182, 0.58, 'b', 0.046), (0.365, 0.76, 'l', 0.044), (0.612, 0.98, 'b', 0.032), (0.905, 1.24, 'l', 0.0)]
    for s in (-1, 1):                                                        # rear posts
        cv.shape(poly([(0.5 + s * (hw(0) - 0.055), -0.02), (0.5 + s * (hw(0) - 0.075), -0.02), (0.5 + s * (hw(1) - 0.120), 1.02), (0.5 + s * (hw(1) - 0.085), 1.02)]), '#5a3a8a', bevel=0.006, gloss=0.4, shadow=0.2)
    hang = []
    for i, (y, s, kind, u) in enumerate(tiers):
        h = hw(y)
        t = 0.034 * s
        if i:                                                                # the lamp above shines on the leaves
            y0 = tiers[i - 1][0] + 0.034 * tiers[i - 1][1] + tiers[i - 1][3] * 0.5
            cv.add('#ff48d8', poly([(0.5 - h * 0.90, y0), (0.5 + h * 0.90, y0), (0.5 + h * 1.0, y), (0.5 - h * 1.0, y)], soft=4) * np.clip(1.10 - (YN - y0) / (y - y0), 0, 1) * 0.62)
        while hang:
            yb, sb, hb = hang.pop()
            q = 0.092 * sb
            for j in range(6):
                x = 0.5 + hb * 0.86 * ((j + 0.5) / 6 * 2 - 1) + 0.010 * math.sin(j * 2.3)
                dy = (0.050, 0.086, 0.058, 0.092, 0.050, 0.080)[j] * sb
                cv.over('#5ac04a', line([(x + 0.016 * sb, yb - 0.004), (x + 0.004, yb + dy * 0.4), (x, yb + dy - 0.45 * q)], max(0.006, 0.010 * sb)))
                berry(cv, x, yb + dy, q, (-8, 6, 0, 10, -6, 4)[j])
        if kind == 'l':
            for j in (0, 3, 1, 2):
                x = 0.5 + h * 0.90 * ((j + 0.5) / 4 * 2 - 1)
                lettuce(cv, x, y + 0.012 * s, 0.205 * s, (0, 1, 0, 0)[(j + i) % 4], seed=j + 5 * i)
        if kind == 'b':
            for j in range(5):                                               # strawberry leaves in threes, white blossoms
                x = 0.5 + h * 0.90 * ((j + 0.5) / 5 * 2 - 1)
                for dx, dy, w, c in ((-0.058, -0.046, 0.066, '#1c6a34'), (0.058, -0.046, 0.066, '#1c6a34'), (-0.026, -0.088, 0.070, '#24803a'), (0.034, -0.080, 0.070, '#2f943e'), (0.0, -0.050, 0.066, '#44aa48')):
                    m = frill_leaf(x, y + 0.010 * s, x + dx * s, y + dy * s, w * s, 15, 0.12, j)
                    cv.shape(m, c, bevel=0.014 * s, gloss=0.35, shadow=0.35, outline=0.45, ow=0.007)
                    cv.over(lighten(c, 0.4), line([(x + dx * 0.2 * s, y + dy * 0.2 * s), (x + dx * 0.8 * s, y + dy * 0.8 * s)], 0.006 * s) * 0.7)
                    cv.add('#ff50e0', np.clip(m - shift(m, 0, 0.012 * s), 0, 1) * 0.45)
                if j % 2 == 0:
                    fx, fy, r = x + 0.052 * s, y - 0.074 * s, 0.0165 * s
                    pt = union(*[ell(fx + 1.05 * r * math.cos(a), fy + 1.05 * r * math.sin(a), 0.72 * r) for a in np.linspace(0, 2 * math.pi, 6)[:5] - math.pi / 2])
                    cv.shape(pt, '#ffffff', bevel=0.4 * r, gloss=0.2, shadow=0.35, outline=0.4, ow=0.006)
                    cv.over('#ffc81e', ell(fx, fy, 0.62 * r))
        # --- tray: underside with its lamp, then the front lip
        if u:
            und = poly([(0.5 - h, y + t * 0.6), (0.5 + h, y + t * 0.6), (0.5 + h * 0.90, y + t + u), (0.5 - h * 0.90, y + t + u)])
            cv.shape(und, vgrad('#4a2880', '#220f42', y, y + t + u), bevel=0.006, gloss=0.2, shadow=0.45, outline=0.6)
            lamp = line([(0.5 - h * 0.84, y + t + u * 0.50), (0.5 + h * 0.84, y + t + u * 0.50)], 0.020 * s)
            cv.add('#ff30d0', np.clip(blur(lamp, 0.024 * s) * 1.8, 0, 1))
            cv.over('#ffd8fa', lamp)
        cv.shape(rrect(0.5 - h - 0.010, y - 0.002, 0.5 + h + 0.010, y + t, 0.008), vgrad('#ffffff', '#a898c8', y, y + t), bevel=0.010 * s, gloss=0.5, shadow=0.35, outline=0.6)
        if kind == 'b':                                                      # the berries hang in front of the light of the next lamp
            hang.append((y, s, h))
        if kind == 'l':
            for j in range(4):                                               # outer leaves hang over the lip
                x = 0.5 + h * 0.90 * ((j + 0.5) / 4 * 2 - 1)
                for g in (-1, 1):
                    m = frill_leaf(x + g * 0.036 * s, y - 0.012 * s, x + g * 0.080 * s, y + 0.040 * s, 0.072 * s, 9, 0.16, j)
                    cv.shape(m, '#3fa83a' if g < 0 else '#2f9438', bevel=0.014 * s, gloss=0.35, shadow=0.3, outline=0.45, ow=0.007)
    for s in (-1, 1):                                                        # front posts
        a, b = 0.5 + s * (hw(-0.02) + 0.012), 0.5 + s * (hw(1.02) + 0.012)
        cv.shape(poly([(a - 0.0115, -0.02), (a + 0.0115, -0.02), (b + 0.022, 1.02), (b - 0.022, 1.02)]), hgrad('#f4ecff', '#8a74b8', min(a, b) - 0.02, max(a, b) + 0.02), bevel=0.010, gloss=0.6, shadow=0.35)
    return fin(cv, 'steel')


@reg
def fb6_low_gravity_convalescence_ward():
    """ninety-one, and look at her go"""
    cv = Canvas(7240)
    fl = 0.760
    cv.fill(vgrad('#a8ecd4', '#5cbfa2', 0.0, fl))
    cv.add('#ffffff', np.clip(1 - np.hypot((XN - 0.30) / 0.6, (YN - 0.30) / 0.5), 0, 1) * 0.25)
    # --- the big window
    win = rrect(0.090, 0.085, 0.655, 0.440, 0.060)
    cv.shape(rrect(0.066, 0.061, 0.679, 0.464, 0.080), '#f2fbf8', bevel=0.016, gloss=0.5, shadow=0.30)

    def view():
        K.space(cv, '#0c2244', neb='#1f5a7a', nstars=170)
        K.limb(cv, 'moon', 0.360, 0.60, cx=0.22)
    clipped(cv, win, view)
    cv.mul(np.clip(win - rrect(0.100, 0.097, 0.680, 0.47, 0.055, soft=4), 0, 1), 0.55)
    # --- rail and floor
    for x in (0.10, 0.36, 0.64, 0.90):
        cv.shape(rect(x - 0.007, 0.612, x + 0.007, 0.645), '#8ab8aa', bevel=0.004, gloss=0.3, shadow=0.15, outline=0.4)
    cv.shape(rrect(-0.1, 0.600, 1.1, 0.620, 0.009), '#fbfffd', bevel=0.007, gloss=0.6, shadow=0.35, outline=0.45)
    cv.shape(rect(-0.3, fl, 1.3, 1.05), vgrad('#dcf6ec', '#6ab8a0', fl, 1.0), bevel=0.006, gloss=0.3, shadow=0.15, outline=0.4)
    cv.mul(rect(-0.1, fl - 0.024, 1.1, fl), 0.22)
    cv.mul(blur(ell(0.365, 0.892, 0.215, 0.026), 0.014), 0.50)               # her shadow, far below
    for i in range(6):                                                       # the way she came
        t = i / 5.0
        cv.over('#ffffff', ell(0.090 + 0.085 * t, 0.905 - 0.290 * t + 0.10 * t * t, 0.0125 - 0.003 * t) * (0.95 - 0.35 * t))
    skin, gown = '#f2c8a4', '#fbfdff'
    # --- far arm and far leg
    cv.shape(KP.tube([(0.225, 0.236), (0.205, 0.190)], (0.040, 0.030)), skin, bevel=0.012, gloss=0.2, shadow=0.2, ow=0.008)
    cv.shape(KP.tube([(0.392, 0.352), (0.305, 0.320), (0.222, 0.225)], (0.066, 0.048, 0.036)), skin, bevel=0.016, gloss=0.2, shadow=0.25, ow=0.009)
    cv.shape(KP.tube([(0.398, 0.350), (0.318, 0.326)], (0.090, 0.082)), gown, bevel=0.022, gloss=0.2, shadow=0.2, ow=0.009)
    cv.shape(KP.tube([(0.335, 0.500), (0.225, 0.580), (0.128, 0.540)], (0.085, 0.062, 0.044)), darken(skin, 0.06), bevel=0.020, gloss=0.2, shadow=0.25, ow=0.009)
    cv.shape(KP.curve_m([(0.140, 0.560), (0.118, 0.562), (0.094, 0.520), (0.088, 0.488), (0.106, 0.484), (0.140, 0.518)]), darken(skin, 0.06), bevel=0.012, gloss=0.2, shadow=0.2, ow=0.009)
    # --- near leg with a slipper
    cv.shape(KP.tube([(0.365, 0.505), (0.492, 0.545), (0.602, 0.628)], (0.092, 0.066, 0.045)), skin, bevel=0.022, gloss=0.2, shadow=0.30, ow=0.009)
    cv.shape(KP.curve_m([(0.582, 0.634), (0.612, 0.606), (0.650, 0.612), (0.690, 0.606), (0.700, 0.626), (0.660, 0.652), (0.612, 0.668), (0.588, 0.660)]), '#ff6a9a', bevel=0.012, gloss=0.4, shadow=0.25, ow=0.009)
    cv.shape(rot(KP.curve_m([(0.076, 0.668), (0.106, 0.652), (0.150, 0.660), (0.176, 0.672), (0.172, 0.690), (0.120, 0.698), (0.080, 0.694)]), 32, 0.125, 0.675), '#ff6a9a', bevel=0.012, gloss=0.4, shadow=0.25, ow=0.009)     # the other one stays behind
    # --- gown
    g = KP.curve_m([(0.398, 0.312), (0.470, 0.326), (0.488, 0.375), (0.462, 0.450), (0.490, 0.515), (0.520, 0.578), (0.440, 0.590), (0.350, 0.598), (0.262, 0.612), (0.182, 0.600), (0.232, 0.530), (0.290, 0.450), (0.345, 0.365)])
    cv.shape(g, gown, bevel=0.034, gloss=0.2, shadow=0.35)
    KP.folds(cv, g, [[(0.345, 0.460), (0.285, 0.530), (0.235, 0.600)], [(0.390, 0.470), (0.360, 0.535), (0.340, 0.595)], [(0.430, 0.470), (0.440, 0.530), (0.445, 0.590)]], 0.020, 0.34)
    dots = many([(x, y, 0.0085, 0.0085) for x, y in ((0.405, 0.385), (0.445, 0.420), (0.365, 0.425), (0.405, 0.455), (0.330, 0.490), (0.375, 0.510), (0.425, 0.505), (0.470, 0.530), (0.285, 0.560), (0.330, 0.560), (0.390, 0.560), (0.435, 0.558), (0.235, 0.580), (0.355, 0.380), (0.455, 0.365), (0.310, 0.440))])
    cv.over('#3fb8d8', dots * g * 0.95)
    # --- near arm, hand in hand
    cv.shape(KP.tube([(0.455, 0.358), (0.555, 0.420), (0.648, 0.400)], (0.064, 0.050, 0.036)), skin, bevel=0.016, gloss=0.2, shadow=0.30, ow=0.009)
    cv.shape(KP.tube([(0.448, 0.352), (0.528, 0.402)], (0.092, 0.084)), gown, bevel=0.024, gloss=0.2, shadow=0.25, ow=0.009)
    toon(cv, 0.432, 0.228, 0.078, skin, '#fbfbff', 'bun', mood=2, look=0.14)
    # --- the nurse
    front_man(cv, 0.800, 0.915, 0.560, '#1f9c98', '#a8694a', '#241612', 'bob', arms=((0.110, -0.215), (0.060, 0.235)), trim='#eafaf6', boots='#ffffff', mood=1, look=-0.22, head=0.066)
    cv.shape(ell(0.655, 0.408, 0.027, 0.025), '#a8694a', bevel=0.010, gloss=0.2, shadow=0.2, ow=0.008)
    cv.shape(ell(0.640, 0.398, 0.021, 0.019), skin, bevel=0.008, gloss=0.2, shadow=0.1, ow=0.007)
    return fin(cv, 'steel', vig=0.2)


def bead(cv, x, y, r, col):
    """a floating drop: perfectly round, clear, the light gathers on its far side"""
    dx, dy = (XN - x) / r, (YN - y) / r
    d = np.sqrt(dx * dx + dy * dy)
    m = ell(x, y, r, soft=0.8)
    t = np.clip(0.5 + 0.42 * (dx * 0.62 + dy * 0.78), 0, 1)                  # dark towards the lamp, bright away from it
    c = ramp(t, [(0, darken(col, 0.42)), (0.45, col), (0.80, lighten(col, 0.42)), (1, lighten(col, 0.70))])
    c = c * (1 - 0.45 * np.clip(d, 0, 1) ** 6)[..., None]
    cv.mul(np.clip(blur(shift(m, 0.012, 0.018), 0.014) - m * 0.4, 0, 1), 0.35)
    cv.over(f32(np.clip(c, 0, 1)), m)
    cv.over('#04161a', np.clip(ell(x, y, r + 0.003) - ell(x, y, r - 0.005), 0, 1) * 0.45)
    cv.add('#ffffff', rot(ell(x - 0.42 * r, y - 0.44 * r, 0.27 * r, 0.16 * r, soft=1.2), 42, x - 0.42 * r, y - 0.44 * r))
    cv.add('#ffffff', ell(x + 0.45 * r, y + 0.50 * r, 0.16 * r, 0.12 * r, soft=2.0) * 0.55)


@reg
def fb6_microgravity_pharmacopoeia():
    """what grows when nothing falls"""
    cv = Canvas(7241)
    cv.fill(rgrad(0.40, 0.42, 0.80, '#3fd8cc', '#04363e', 0.75))
    n = samp(tile(1.8, 600), XN * 0.5, YN * 0.5)
    cv.add('#a8fff4', np.clip(n - 0.5, 0, 1) * 0.10)
    K.rays(cv, 0.405, 0.430, '#d8fffa', 11, 0.20, 0.75)
    # --- the crystal
    cx, cy, a, hh, hw = 0.395, 0.455, math.radians(13), 0.375, 0.172
    P = lambda u, v: (cx + u * hw * math.cos(a) - v * hh * math.sin(a), cy + u * hw * math.sin(a) + v * hh * math.cos(a))
    A, B = (0.05, -1.0), (-0.05, 1.0)
    S = [(-1.0, -0.50), (-0.36, -0.40), (0.48, -0.40), (1.0, -0.52)]
    L = [(-1.0, 0.50), (-0.36, 0.60), (0.48, 0.60), (1.0, 0.48)]
    out = poly([P(*q) for q in (A, S[3], L[3], B, L[0], S[0])])
    cv.glow(out, '#c8fffa', 0.045, 0.75)
    cv.shape(out, '#a8e8f8', bevel=0.010, gloss=0.5, shadow=0.45, outline=0.7)
    F = [((A, S[0], S[1]), '#ffffff'), ((A, S[1], S[2]), '#dcf8ff'), ((A, S[2], S[3]), '#86d4f0'),
         ((S[0], S[1], L[1], L[0]), '#eefcff'), ((S[1], S[2], L[2], L[1]), '#a4e6fa'), ((S[2], S[3], L[3], L[2]), '#4aa8d8'),
         ((L[0], L[1], B), '#96dcf4'), ((L[1], L[2], B), '#5ab8e0'), ((L[2], L[3], B), '#2a78b8')]
    for pts, c in F:
        ys = [P(*q)[1] for q in pts]
        cv.over(vgrad(lighten(c, 0.22), darken(c, 0.06), min(ys), max(ys)), poly([P(*q) for q in pts]) * out * 0.96)
    # what one sees through it: the far edges and shifted light
    for pts, c, k in ((((-0.30, -0.36), (0.02, -0.40), (-0.12, 0.56), (-0.32, 0.56)), '#ffffff', 0.55), (((0.18, -0.38), (0.34, -0.38), (0.10, 0.58), (-0.02, 0.58)), '#ffffff', 0.35),
                      (((-0.92, 0.10), (-0.42, 0.18), (-0.42, 0.32), (-0.92, 0.24)), '#ffb8e8', 0.55), (((-0.92, 0.25), (-0.42, 0.33), (-0.42, 0.44), (-0.92, 0.36)), '#ffe49a', 0.60),
                      (((0.56, -0.10), (0.94, -0.14), (0.94, 0.06), (0.56, 0.12)), '#a89aff', 0.45)):
        cv.over(c, poly([P(*q) for q in pts], soft=1.5) * out * k)
    for i, j in ((S[0], S[1]), (S[1], S[2]), (S[2], S[3]), (S[1], L[1]), (S[2], L[2]), (L[0], L[1]), (L[1], L[2]), (L[2], L[3]), (A, S[1]), (A, S[2]), (B, L[1]), (B, L[2])):
        cv.over('#ffffff', line([P(*i), P(*j)], 0.0075) * out * 0.80)
    spark(cv, *P(-0.70, -0.42), 0.110, '#ffffff', 1.0)
    spark(cv, *P(0.55, 0.58), 0.060, '#d8fffa', 0.9)
    # --- the jar, a little adrift, its lid off
    jx, jy, b = 0.765, 0.715, math.radians(11)
    J = lambda u, v: (jx + u * math.cos(b) - v * math.sin(b), jy + u * math.sin(b) + v * math.cos(b))
    body = KP.curve_m([J(*q) for q in ((-0.078, -0.150), (-0.104, -0.122), (-0.094, -0.060), (-0.088, 0.020), (-0.102, 0.105), (-0.104, 0.150), (-0.080, 0.168), (0, 0.176), (0.080, 0.168), (0.104, 0.150), (0.102, 0.105), (0.088, 0.020), (0.094, -0.060), (0.104, -0.122), (0.078, -0.150))])
    uu = (XN - jx) * math.cos(b) + (YN - jy) * math.sin(b)
    vv = -(XN - jx) * math.sin(b) + (YN - jy) * math.cos(b)
    cv.shape(body, ramp(np.clip(uu / 0.21 + 0.5, 0, 1), [(0, '#d8e4ea'), (0.25, '#ffffff'), (0.6, '#eef2f4'), (1, '#9ab0bc')]), bevel=0.022, gloss=0.8, shadow=0.45, grad=0)
    blue = '#1f55b8'
    for v0, v1 in ((-0.118, -0.098), (-0.086, -0.078), (0.108, 0.128), (0.138, 0.146)):
        w_ = 0.030 * np.clip(1 - (uu / 0.105) ** 2, 0, 1) ** 0.5             # bands bend round the belly
        cv.over(blue, body * f32((vv - w_ + 0.015 > v0) & (vv - w_ + 0.015 < v1)) * 0.92)
    cv.over(blue, rot(ring(*J(0, 0.012), 0.062, 0.068, 0.012), -11, *J(0, 0.012)) * body)
    for g in (-1, 1):                                                        # a sprig on the label
        for v in (-0.024, 0.004, 0.032):
            p0, p1 = J(0, v + 0.014), J(g * 0.034, v - 0.012)
            cv.over('#2f9a4a', KP.tube([p0, ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2), p1], (0.006, 0.020, 0.004)))
    cv.over('#2f9a4a', line([J(0, 0.056), J(0, -0.036)], 0.0075))
    cv.shape(rot(ell(*J(0, -0.150), 0.092, 0.028), -11, *J(0, -0.150)), '#f4f8fa', bevel=0.010, gloss=0.8, shadow=0.2)
    cv.over(vgrad('#062a30', '#0c5a60', jy - 0.18, jy - 0.12), rot(ell(*J(0, -0.151), 0.072, 0.019), -11, *J(0, -0.151)))
    lx, ly, c = 0.850, 0.330, math.radians(24)                               # the lid
    Q = lambda u, v: (lx + u * math.cos(c) - v * math.sin(c), ly + u * math.sin(c) + v * math.cos(c))
    cv.shape(KP.curve_m([Q(*q) for q in ((-0.094, 0.020), (-0.080, -0.006), (-0.045, -0.032), (0, -0.040), (0.045, -0.032), (0.080, -0.006), (0.094, 0.020), (0.050, 0.036), (0, 0.040), (-0.050, 0.036))]), '#f8fafc', bevel=0.020, gloss=0.8, shadow=0.4)
    cv.over(blue, KP.tube([Q(-0.088, 0.014), Q(0, 0.030), Q(0.088, 0.014)], (0.012, 0.014, 0.012)) * 0.9)
    cv.shape(ell(*Q(0, -0.054), 0.021), '#e8b848', bevel=0.012, gloss=0.9, shadow=0.2, ow=0.009)
    # --- drops, perfectly round
    for x, y, r, col in ((0.700, 0.440, 0.044, '#ffb01e'), (0.612, 0.545, 0.025, '#ffb01e'), (0.140, 0.225, 0.058, '#f03a6a'), (0.150, 0.560, 0.036, '#8a4af0'), (0.235, 0.825, 0.072, '#ff8a1e'), (0.655, 0.165, 0.066, '#7a4af0'), (0.485, 0.880, 0.036, '#f03a6a'), (0.120, 0.720, 0.022, '#ffb01e'), (0.555, 0.105, 0.020, '#f03a6a')):
        bead(cv, x, y, r, col)
    return fin(cv, 'steel')


def marble_column(cv, x, w, y0, y1, k=1.0):
    """a fluted column with base and capital; k = brightness"""
    m = poly([(x - w * 0.44, y0 + w * 0.42), (x + w * 0.44, y0 + w * 0.42), (x + w * 0.52, y1 - w * 0.30), (x - w * 0.52, y1 - w * 0.30)])
    u = (XN - x) / w
    c = ramp(np.clip(u + 0.5, 0, 1), [(0, '#c4cce0'), (0.22, '#ffffff'), (0.55, '#dfe4f0'), (0.85, '#8a98bc'), (1, '#6a7aa4')])
    fl = 0.5 + 0.5 * np.cos(2 * math.pi * u * 6.0 / (1 + 0.55 * u * u))
    c = c * (0.80 + 0.22 * f32(fl))[..., None] * k
    cv.shape(m, f32(np.clip(c, 0, 1)), bevel=0.004, gloss=0.1, shadow=0.45, outline=0.6, grad=0)
    st = mix('#22305a', '#e8ecf6', k)
    cv.shape(poly([(x - w * 0.46, y0 + w * 0.46), (x + w * 0.46, y0 + w * 0.46), (x + w * 0.68, y0 + w * 0.20), (x - w * 0.68, y0 + w * 0.20)]), st, bevel=0.012, gloss=0.3, shadow=0.25)
    cv.shape(rect(x - w * 0.72, y0, x + w * 0.72, y0 + w * 0.24), st, bevel=0.008, gloss=0.3, shadow=0.25)
    cv.shape(rrect(x - w * 0.62, y1 - w * 0.40, x + w * 0.62, y1 - w * 0.18, w * 0.1), st, bevel=0.010, gloss=0.3, shadow=0.25)
    cv.shape(rect(x - w * 0.70, y1 - w * 0.20, x + w * 0.70, y1), st, bevel=0.008, gloss=0.3, shadow=0.25)


@reg
def fb6_orbital_lyceum():
    """he still walks up and down while he teaches"""
    cv = Canvas(7242)
    K.space(cv, '#0c1654', neb='#3048b0', nstars=170)
    for x, y, r in ((0.480, 0.200, 0.024), (0.790, 0.215, 0.030), (0.690, 0.330, 0.020), (0.735, 0.180, 0.018), (0.220, 0.190, 0.022)):
        spark(cv, x, y, r, '#dfe8ff', 0.95)
    # --- the hall: columns, beam, steps
    for x in (0.475, 0.712):
        marble_column(cv, x, 0.062, 0.130, 0.640, 0.55)
    cv.shape(rect(-0.3, 0.632, 1.3, 0.780), vgrad('#aab6d6', '#6a78a4', 0.632, 0.78), bevel=0.008, gloss=0.3, shadow=0.35)
    for x in (0.120, 0.885):
        marble_column(cv, x, 0.125, 0.115, 0.780, 0.95)
    cv.shape(rect(-0.3, 0.030, 1.3, 0.118), vgrad('#ffffff', '#a8b4d4', 0.03, 0.118), bevel=0.012, gloss=0.3, shadow=0.45)
    cv.shape(rect(-0.3, 0.112, 1.3, 0.134), '#dfe4f2', bevel=0.007, gloss=0.3, shadow=0.35)
    cv.shape(rect(-0.3, 0.800, 1.3, 1.05), vgrad('#e4e9f4', '#7a88b0', 0.80, 1.0), bevel=0.010, gloss=0.3, shadow=0.40)
    cv.shape(rrect(-0.10, 0.752, 0.500, 0.822, 0.008), vgrad('#ffffff', '#b0bbd8', 0.752, 0.822), bevel=0.012, gloss=0.4, shadow=0.45)
    # --- the teacher, in mid stride
    skin, cream, och = '#d8a47a', '#fbf4e4', '#e89a22'
    x, hy, r = 0.290, 0.262, 0.084
    for dx, a in ((0.082, 1), (-0.062, 1)):                                  # sandals
        cv.shape(KP.curve_m([(x + dx - 0.040, 0.764), (x + dx - 0.030, 0.738), (x + dx + 0.012, 0.740), (x + dx + 0.050, 0.754), (x + dx + 0.052, 0.766), (x + dx, 0.768)]), skin, bevel=0.010, gloss=0.2, shadow=0.35, ow=0.009)
        cv.over('#7a4a1c', line([(x + dx - 0.040, 0.766), (x + dx + 0.052, 0.766)], 0.010))
        cv.over('#7a4a1c', line([(x + dx - 0.004, 0.740), (x + dx + 0.010, 0.764)], 0.009))
    robe = KP.curve_m([(x - 0.040, 0.348), (x - 0.112, 0.374), (x - 0.124, 0.470), (x - 0.112, 0.590), (x - 0.136, 0.728), (x - 0.020, 0.748), (x + 0.124, 0.738), (x + 0.106, 0.590), (x + 0.118, 0.470), (x + 0.110, 0.374), (x + 0.040, 0.348)])
    cv.shape(robe, cream, bevel=0.036, gloss=0.2, shadow=0.45)
    KP.folds(cv, robe, [[(x - 0.080, 0.600), (x - 0.098, 0.735)], [(x - 0.040, 0.640), (x - 0.050, 0.740)], [(x + 0.010, 0.660), (x + 0.014, 0.745)], [(x + 0.060, 0.690), (x + 0.075, 0.738)]], 0.020, 0.42)
    # the arm that carries the lesson
    cv.shape(KP.tube([(x + 0.150, 0.440), (x + 0.262, 0.402)], (0.048, 0.038)), skin, bevel=0.014, gloss=0.2, shadow=0.30, ow=0.009)
    cv.shape(KP.curve_m([(x + 0.240, 0.396), (x + 0.262, 0.378), (x + 0.300, 0.376), (x + 0.334, 0.352), (x + 0.342, 0.362), (x + 0.322, 0.396), (x + 0.284, 0.416), (x + 0.248, 0.418)]), skin, bevel=0.012, gloss=0.2, shadow=0.2, ow=0.009)
    cv.shape(KP.curve_m([(x + 0.060, 0.360), (x + 0.130, 0.392), (x + 0.196, 0.402), (x + 0.214, 0.432), (x + 0.200, 0.520), (x + 0.172, 0.590), (x + 0.138, 0.520), (x + 0.090, 0.470)]), cream, bevel=0.024, gloss=0.2, shadow=0.35)
    him = KP.curve_m([(x + 0.044, 0.352), (x + 0.106, 0.374), (x + 0.122, 0.450), (x + 0.114, 0.560), (x + 0.128, 0.690), (x + 0.066, 0.712), (x - 0.044, 0.676), (x - 0.116, 0.606), (x - 0.120, 0.540), (x - 0.048, 0.506), (x + 0.020, 0.430)])
    cv.shape(him, och, bevel=0.028, gloss=0.2, shadow=0.35)
    KP.folds(cv, him, [[(x + 0.075, 0.385), (x + 0.035, 0.490), (x - 0.090, 0.560)], [(x + 0.105, 0.420), (x + 0.070, 0.540), (x - 0.060, 0.620)], [(x + 0.118, 0.520), (x + 0.085, 0.610), (x + 0.010, 0.670)]], 0.020, 0.42)
    # the other holds a scroll
    cv.shape(KP.tube([(x - 0.175, 0.612), (x - 0.055, 0.560)], (0.046, 0.044)), '#f6e2b0', bevel=0.014, gloss=0.3, shadow=0.35, ow=0.009)
    for q in ((x - 0.175, 0.612), (x - 0.055, 0.560)):
        cv.over('#b8935a', ring(q[0], q[1], 0.0125, 0.0125, 0.006))
    cv.shape(ell(x - 0.112, 0.584, 0.026, 0.024), skin, bevel=0.012, gloss=0.2, shadow=0.25, ow=0.009)
    cv.shape(KP.tube([(x - 0.092, 0.402), (x - 0.142, 0.490), (x - 0.124, 0.566)], (0.080, 0.078, 0.066)), cream, bevel=0.024, gloss=0.2, shadow=0.30)
    toon(cv, x, hy, r, skin, '#c8c8d0', 'bald', mood=1, look=0.16, beard='#d8d8e0')
    # --- the class
    band, bl = '#eafcff', '#38c8ff'

    def lit_band(m):
        cv.glow(m, bl, 0.016, 0.9)
        cv.over(band, m)

    def sitter(px, py, q, coat, sk, hair, style, look):
        cv.shape(KP.curve_m([(px - 0.6 * q, py + 1.0 * q), (px - 1.45 * q, py + 1.5 * q), (px - 1.75 * q, py + 3.2 * q), (px - 1.9 * q, py + 4.6 * q), (px + 1.9 * q, py + 4.6 * q), (px + 1.75 * q, py + 3.2 * q), (px + 1.45 * q, py + 1.5 * q), (px + 0.6 * q, py + 1.0 * q)]), coat, bevel=0.6 * q, gloss=0.2, shadow=0.4)
        toon(cv, px, py, q, sk, hair, style, mood=1, look=look)
        lit_band(KP.tube([(px - 1.00 * q, py - 0.34 * q), (px, py - 0.60 * q), (px + 1.00 * q, py - 0.34 * q)], (0.20 * q, 0.24 * q, 0.20 * q)))
        return px, py - 0.58 * q

    def back(px, py, q, coat, sk, hair):
        KP.bust(cv, px, py + 1.55 * q, 2.2 * q, 2.5 * q, px, py, q, coat, sk, hair, kind='hair')
        lit_band(KP.tube([(px - 0.98 * q, py - 0.16 * q), (px, py + 0.02 * q), (px + 0.98 * q, py - 0.16 * q)], (0.20 * q, 0.24 * q, 0.20 * q)))
        return px, py
    e1 = sitter(0.856, 0.505, 0.062, '#c8406a', '#f0c8a4', '#c8602a', 'bob', -0.20)
    e2 = sitter(0.690, 0.605, 0.066, '#2f8a6a', '#8a5a3a', '#1c1210', 'bun', -0.18)
    e3 = back(0.500, 0.832, 0.076, '#4a62c8', '#e0b090', '#e8c05a')
    e4 = back(0.800, 0.850, 0.078, '#8a4ac0', '#a87048', '#2a1a14')
    # --- the lesson: a ringed planet of light, and its threads
    gx, gy = x + 0.300, 0.282
    for q, c in ((e1, (0.800, 0.330)), (e2, (0.672, 0.400)), (e3, (0.535, 0.560)), (e4, (0.775, 0.500))):
        pts = [((1 - t) ** 2 * gx + 2 * t * (1 - t) * c[0] + t * t * q[0], (1 - t) ** 2 * gy + 2 * t * (1 - t) * c[1] + t * t * q[1]) for t in np.linspace(0, 1, 26)]
        streak(cv, pts, '#2ac0ff', 0.0135, 1.5, 0.95)
        spark(cv, q[0], q[1], 0.042, '#8ae4ff', 1.0)
    cv.glow(ell(gx, gy, 0.050), '#5ad0ff', 0.050, 1.1)
    K.planet(cv, gx, gy, 0.050, 'saturn', light=(-0.4, -0.5))
    cv.add('#8adcff', ell(gx, gy, 0.052, soft=3) * 0.22)
    return fin(cv, 'steel')
