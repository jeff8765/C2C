"""Round 11 "Grandeur" - painter r11-art-e2: batch WM, the 14 new map resources of Earth.

Three kinds of picture per resource (staging/WM/art_WM.tsv + glyphs_WM.tsv):
    hz_bonus_<name>     the resource button: the round-7 resource language (a studio field, a steel-rimmed medallion)
                        with the thing itself, as it occurs, on the ground it comes from, inside the medallion
    hz_<building>       its one ordinary building (@building: bronze before the Industrial era, steel from it on)
    hz_glyph_<name>     its font sign, 20 x 20 and 16 x 16 (GLYPHS below; the round-9 glyph interface, see glyphs_r9.py)

    python icons_r11_wm.py [ids] [--procs 4]     icons -> art/out/r11_wm/icon, big, sheets, lint
    python icons_r11_wm.py --glyphs [--proof]    the 28 sign files -> art/out/r11_wm/glyph/ and the review sheet
                                                 art/out/r11_wm/r11_wm_glyphs.png (live signs, round 7's 17 and the new
                                                 14 at real size on dark / black / parchment, x4, and per resource its
                                                 icon beside its sign)

Glyph interface (as glyphs_r9.py, for the install tooling): GLYPHS = [(id, bonus Type, FontButtonIndex, function)],
CELLS = [{'id', 'bonus', 'index', 'row', 'col', 'png20', 'png16'}] with row = 17 + index // 25, col = index % 25
(indexes read from staging/WM/glyphs_WM.tsv: -68 -> row 14 col 7 ... -55 -> row 14 col 20), draw(gid, size) -> PIL RGBA image, write_all(dest=None) writes
<id>.png and <id>_16.png (default dest art/out/r11_wm/glyph; the font tool passes art/prod/glyph).
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_world_b import cow, tufts, flowers, blob, blade, curve, vmask, ridge   # tested round-8 pieces
import kit_people as KP

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)


# ===================================================================================== small shared pieces
def clipped(cv, mask, fn):
    """Run fn() and keep what it painted only inside mask (the scene inside a resource medallion)."""
    old = cv.img.copy()
    fn()
    m = np.clip(mask, 0, 1)[..., None]
    cv.img = old * (1 - m) + cv.img * m


def blobm(cx, cy, rx, ry, rng, k=0.25, n=9, rot0=0.0):
    pts = []
    for i in range(n):
        a = rot0 + 2 * math.pi * i / n
        r = 1 + k * (rng.random() - 0.5) * 2
        pts.append((cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)))
    return blob(pts)


def tex(cv, m, amt=0.25, scale=30, octaves=2):
    n = noise(cv.rng, scale, octaves)
    cv.img = np.clip(cv.img * (1 + (n - 0.5)[..., None] * 2 * amt * m[..., None]), 0, 1)


def specks(cv, m, n, r, col, a=1.0):
    ys, xs = np.where(m > 0.6)
    if len(xs) == 0:
        return
    idx = cv.rng.integers(0, len(xs), n)
    es = []
    for i in idx:
        rr = r * (0.6 + 0.8 * cv.rng.random())
        es.append(((xs[i] - X0) / float(U), ys[i] / float(U), rr, rr))
    cv.over(col, ells(es) * m * a)


def glint(cv, x, y, r=0.03, col='#ffffff', a=0.9):
    m = union(line([(x - r, y), (x + r, y)], r * 0.16, soft=1.0), line([(x, y - r), (x, y + r)], r * 0.16, soft=1.0))
    cv.glow(ell(x, y, r * 0.3), col, r * 0.6, 0.8)
    cv.add(col, m * a)


def lens(cx, cy, L, W, ang=0.0, n=24, p=0.85):
    """Pointed oval (pod, leaf) of length L and width W along ang (deg, CCW on screen)."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    top, bot = [], []
    for i in range(n + 1):
        t = -1 + 2 * i / n
        w = (1 - abs(t) ** 2) ** p * W / 2
        x = t * L / 2
        top.append((cx + x * ca + w * sa, cy - x * sa + w * ca))
        bot.append((cx + x * ca - w * sa, cy - x * sa - w * ca))
    return poly(top + bot[::-1])


def med(cv, disc='#3a4a3a', rim='steel', bg='#141a18', hot='#3a4a40'):
    """The resource medallion of the pack (round 7): studio field + rimmed disc; returns the disc mask."""
    K.interior(cv, bg, hot)
    return K.token(cv, disc, rim)


def bonus(rim='steel', disc='#3a4a3a', bg='#141a18', hot='#3a4a40'):
    """Resource button: body(cv, d) paints the scene (clip to d with clipped()) and the objects in front."""
    def deco(body):
        name = body.__name__

        def scene():
            cv = Canvas(seed_of(name))
            d = med(cv, disc, rim, bg, hot)
            body(cv, d)
            return fin(cv, 'steel', vig=0.15)
        scene.__name__ = name
        ICONS[name] = scene
        return scene
    return deco


def sky_in(cv, d, top, bottom, hz, clouds=0.0):
    cv.over(vgrad(top, bottom, 0.08, hz), d)
    if clouds:
        n = noise(cv.rng, 6, 3)
        cv.over('#ffffff', np.clip((n - 0.55) * 2.4, 0, 1) * clouds * d * np.clip(1.1 - YN / hz, 0, 1))


def cedar_tree(cv, cx, base, s, leaf='#2f5a34', trunk='#5a3a26'):
    """A cedar of Lebanon: a thick trunk with flat, tiered, shelf-like branches."""
    S(cv, poly([(cx - s * 0.06, base), (cx - s * 0.035, base - s * 0.75), (cx + s * 0.035, base - s * 0.75), (cx + s * 0.07, base)]), trunk, bv=0.01, sh=0.3)
    for i, (y, w, dx) in enumerate(((0.86, 0.17, -0.02), (0.68, 0.30, 0.03), (0.50, 0.42, -0.04), (0.30, 0.50, 0.02))):
        yy = base - s * y
        m = blob([(cx + dx * s - w * s, yy + s * 0.03), (cx + dx * s - w * s * 0.55, yy - s * 0.05), (cx + dx * s, yy - s * 0.07),
                  (cx + dx * s + w * s * 0.6, yy - s * 0.05), (cx + dx * s + w * s, yy + s * 0.035), (cx + dx * s, yy + s * 0.07)])
        S(cv, m, vgrad(lighten(leaf, 0.25), darken(leaf, 0.3), yy - s * 0.07, yy + s * 0.07), bv=0.012, gl=0.15, sh=0.35)
        tex(cv, m, 0.3, 50)


def palm_fan(cv, cx, cy, r, col='#5a9a3a', a0=200, a1=340, n=13, stalk=None):
    """A fan-palm leaf: n pointed segments radiating from (cx, cy) between angles a0..a1 (clockwise from +x)."""
    m = Z()
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * i / (n - 1))
        m = union(m, lens(cx + math.cos(a) * r * 0.52, cy + math.sin(a) * r * 0.52, r * 1.0, r * 0.2, -math.degrees(a)))
    S(cv, m, col, bv=0.008, gl=0.25, sh=0.3, ol=0.45)
    if stalk:
        thin(cv, line([(cx, cy), stalk], mw(0.014, 0.006)), darken(col, 0.3))
    return m


def palm_tree(cv, x, base, h, lean=0.0, col='#4a8a3a', trunk='#7a6248', fan=False):
    top = (x + lean * h, base - h)
    S(cv, taper([(x, base), (x + lean * h * 0.5, base - h * 0.5), top], h * 0.06, h * 0.035), trunk, bv=0.006, sh=0.25)
    if fan:                       # a round head of fan-shaped leaves on short stalks (Copernicia)
        for (a, k) in ((-150, 0.9), (-110, 1.0), (-70, 1.0), (-30, 0.9), (10, 0.8), (170, 0.8)):
            ex, ey = top[0] + h * 0.16 * math.cos(math.radians(a)), top[1] + h * 0.16 * math.sin(math.radians(a))
            thin(cv, line([top, (ex, ey)], mw(0.008, 0.003)), '#6a7a3a')
            palm_fan(cv, ex, ey + h * 0.06, h * 0.17 * k, col if a < 0 else darken(col, 0.15), a - 70, a + 70, 9)
    else:
        for a in (-160, -125, -90, -55, -20, 15, 195):
            ex, ey = top[0] + h * 0.36 * math.cos(math.radians(a)), top[1] + h * 0.36 * math.sin(math.radians(a)) + h * 0.12
            mx, my = top[0] + h * 0.22 * math.cos(math.radians(a)), top[1] + h * 0.22 * math.sin(math.radians(a)) - h * 0.04
            S(cv, blade(bez(top, (mx, my), (ex, ey), 12), h * 0.09, 0.0), col, bv=0.006, gl=0.2, sh=0.25, ol=0.45)


def spread_tree(cv, x, base, h, w, col='#4a7a34', trunk='#5a4030', feathery=True, gnarl=0.0):
    """A broad-crowned tree (tamarind, shea): short gnarled trunk, wide dome crown of soft lobes."""
    S(cv, union(taper([(x, base), (x + gnarl * h, base - h * 0.35), (x - gnarl * h * 0.5, base - h * 0.55)], h * 0.12, h * 0.07),
                taper([(x, base - h * 0.4), (x - w * 0.3, base - h * 0.62)], h * 0.06, h * 0.03),
                taper([(x, base - h * 0.42), (x + w * 0.32, base - h * 0.64)], h * 0.06, h * 0.03)), trunk, bv=0.01, sh=0.3)
    rng = np.random.default_rng(int(x * 1000) + 7)
    lobes = [(x + w * (rng.random() - 0.5) * 0.9, base - h * (0.62 + 0.28 * rng.random()), w * (0.16 + 0.08 * rng.random())) for _ in range(11)]
    m = ells([(lx, ly, r, r * 0.72) for lx, ly, r in lobes])
    S(cv, m, vgrad(lighten(col, 0.25), darken(col, 0.3), base - h, base - h * 0.5), bv=0.02, gl=0.15, sh=0.35)
    if feathery:
        tex(cv, m, 0.35, 70)
    return m


# ===================================================================================== the 14 resource buttons
@bonus('steel', '#5a6a7a')
def hz_bonus_cedar(cv, d):
    def sc():
        sky_in(cv, d, '#8ab8e0', '#dce8f0', 0.62, 0.3)
        S(cv, poly([(0.06, 0.70), (0.30, 0.36), (0.44, 0.48), (0.62, 0.26), (0.96, 0.66), (0.96, 1.0), (0.06, 1.0)]), vgrad('#f4f8fc', '#a8b8c8', 0.26, 0.8), bv=0.01, sh=0.1, ol=0.3)
        S(cv, poly([(0.0, 0.78), (0.5, 0.62), (1.0, 0.74), (1.0, 1.0), (0.0, 1.0)]), vgrad('#eef4f8', '#b8c4cc', 0.62, 1.0), bv=0.01, sh=0.2, ol=0.3)
        cedar_tree(cv, 0.52, 0.84, 0.66)
    clipped(cv, d, sc)
    for i, (x, y) in enumerate(((0.26, 0.86), (0.36, 0.86), (0.31, 0.80))):     # cut logs at its foot
        S(cv, rect(x - 0.10, y - 0.035, x + 0.02, y + 0.035), '#8a5a34', bv=0.012, sh=0.35)
        S(cv, ell(x + 0.02, y, 0.022, 0.036), rgrad(x + 0.02, y, 0.04, '#f0c890', '#b07a44'), bv=0.008, sh=0, ol=0.5)


@bonus('copper', '#8a6a44', '#1a140e', '#4a3a28')
def hz_bonus_bitumen(cv, d):
    def sc():
        sky_in(cv, d, '#f0c890', '#f8e8c8', 0.40)
        cv.over(vgrad('#d8b078', '#9a7448', 0.40, 1.0), d * band(0.40, 1.1))
        cv.over('#5a3e24', lines([((0.12, 0.5), (0.26, 0.56), (0.2, 0.66)), ((0.7, 0.46), (0.84, 0.54), (0.9, 0.5)), ((0.6, 0.86), (0.72, 0.8), (0.86, 0.9))], mw(0.008, 0.003)) * d * 0.7)
    clipped(cv, d, sc)
    pool = blob([(0.14, 0.66), (0.30, 0.54), (0.56, 0.52), (0.80, 0.58), (0.84, 0.72), (0.62, 0.80), (0.30, 0.80)])
    S(cv, pool, rgrad(0.38, 0.6, 0.5, '#3a3430', '#08080a'), bv=0.03, gl=0.9, sh=0.3, ol=0.6)
    S(cv, ell(0.48, 0.56, 0.11, 0.09) * band(-1, 0.62), rgrad(0.44, 0.50, 0.14, '#4a4440', '#0a0a0c'), bv=0.04, gl=1.0, sh=0.2)   # the bubble
    cv.add('#fff4e0', ring(0.47, 0.54, 0.07, 0.05, 0.01) * band(-1, 0.53) * 0.7)
    cv.add('#ffffff', ell(0.30, 0.63, 0.06, 0.012) * 0.5)
    m = union(rect(0.68, 0.70, 0.88, 0.86), ell(0.78, 0.70, 0.10, 0.03), ell(0.78, 0.86, 0.10, 0.03))     # pitched reed basket
    S(cv, m, '#2a2018', bv=0.02, gl=0.7, sh=0.4)
    cv.over('#6a5038', lines([((0.68, y), (0.88, y)) for y in (0.75, 0.79, 0.83)], mw(0.008, 0.003)) * m * 0.7)


@bonus('jade', '#2a3a24', '#0e140c', '#2a3a20')
def hz_bonus_cardamom(cv, d):
    def sc():
        cv.over(rgrad(0.5, 0.6, 0.5, '#4a5a2a', '#1a2210'), d)
        for (x, y, a) in ((0.22, 0.30, 30), (0.30, 0.22, 60), (0.78, 0.28, 140), (0.70, 0.20, 110)):
            S(cv, lens(x, y, 0.36, 0.09, a), '#3a7a34', bv=0.01, gl=0.3, sh=0.3)
        S(cv, line([(0.18, 0.86), (0.24, 0.48), (0.30, 0.30)], mw(0.016, 0.006)), '#4a6a2a', bv=0.004, sh=0.2)
        for (x, y) in ((0.23, 0.56), (0.26, 0.44), (0.28, 0.36)):
            S(cv, star(x + 0.03, y, 0.03, 5, 0.5), '#f8f6ee', bv=0.004, gl=0.4, sh=0.2)
            cv.over('#c8a0d8', ell(x + 0.03, y, 0.008))
    clipped(cv, d, sc)
    pods = [(0.40, 0.70, 20), (0.52, 0.66, -10), (0.62, 0.72, 35), (0.48, 0.78, 75), (0.70, 0.62, -40), (0.36, 0.80, -20), (0.60, 0.82, 10)]
    for (x, y, a) in pods:
        m = lens(x, y, 0.15, 0.08, a, p=0.7)
        S(cv, m, '#a8d078', bv=0.02, gl=0.5, sh=0.4)
        cv.over('#6a9a44', lens(x, y, 0.12, 0.008, a) * 0.6)
    m = lens(0.66, 0.50, 0.20, 0.11, 25, p=0.7)                     # the split pod with its black seeds
    S(cv, m, '#b8dc88', bv=0.02, gl=0.5, sh=0.45)
    S(cv, lens(0.66, 0.50, 0.15, 0.06, 25), '#e8f0d0', bv=0.01, depth=-1, sh=0)
    D(cv, ells([(0.62, 0.52, 0.018, 0.016), (0.66, 0.50, 0.018, 0.016), (0.70, 0.48, 0.018, 0.016)]), '#1a1410')


@bonus('copper', '#8a7a4a', '#1a1408', '#4a3a1a')
def hz_bonus_shea(cv, d):
    def sc():
        sky_in(cv, d, '#9ac8e8', '#f0e0b0', 0.58)
        cv.over(vgrad('#e0b850', '#a07a2a', 0.56, 1.0), d * band(0.56, 1.1))
        tufts(cv, cv.rng, 0.1, 0.9, 0.58, 0.9, 40, 0.05, '#c89a3a', w=mw(0.006, 0.003))
        spread_tree(cv, 0.50, 0.64, 0.46, 0.66, col='#3a6a2a', trunk='#4a3a2a', gnarl=0.08)
    clipped(cv, d, sc)
    for (x, y) in ((0.24, 0.80), (0.33, 0.82), (0.28, 0.74), (0.20, 0.86), (0.38, 0.88), (0.30, 0.88)):    # shea nuts
        S(cv, ell(x, y, 0.045, 0.04), rgrad(x - 0.015, y - 0.015, 0.06, '#b07a4a', '#5a3418'), bv=0.02, gl=0.5, sh=0.35)
        D(cv, ell(x + 0.012, y + 0.01, 0.012, 0.01), '#d8b890')
    S(cv, union(ell(0.66, 0.82, 0.18, 0.10) * band(0.80, 2), rect(0.48, 0.79, 0.84, 0.82)), '#a8743a', bv=0.02, gl=0.4, sh=0.45)   # calabash
    S(cv, ell(0.66, 0.79, 0.17, 0.045), '#7a4e24', bv=0.01, sh=0, ol=0.4)
    S(cv, union(ell(0.66, 0.77, 0.14, 0.05), ell(0.64, 0.73, 0.08, 0.05)), '#f4ecd2', bv=0.03, gl=0.5, sh=0.2)


@bonus('jade', '#5a7aa0', '#0e1418', '#2a4050')
def hz_bonus_alfalfa(cv, d):
    def sc():
        sky_in(cv, d, '#5a98d8', '#d0e4f4', 0.54, 0.45)
        cv.over(vgrad('#7aa84a', '#3a6a24', 0.52, 1.0), d * band(0.52, 1.1))
        horse(cv, 0.66, 0.62, 0.20, d=-1, col='#8a5a34', legs='stand', head='low')
        tufts(cv, cv.rng, 0.08, 0.92, 0.60, 1.0, 90, 0.07, '#4a8a2a', w=mw(0.007, 0.003))
        rng = cv.rng
        for _ in range(60):
            x, y = 0.1 + 0.8 * rng.random(), 0.62 + 0.36 * rng.random()
            cv.over('#9a6ad8', ell(x, y, 0.008 + 0.012 * (y - 0.6), 0.012 + 0.016 * (y - 0.6)) * 0.9)
    clipped(cv, d, sc)
    for (x, y, k) in ((0.30, 0.80, 1.0), (0.42, 0.84, 0.9)):                 # a sprig in front
        for (dx, dy) in ((-0.04, 0.0), (0.04, 0.0), (0.0, -0.045)):
            S(cv, ell(x + dx * k, y + dy * k, 0.032 * k, 0.026 * k), '#5aa040', bv=0.01, gl=0.3, sh=0.3)
        S(cv, ell(x, y - 0.10 * k, 0.022, 0.035), '#8a5ad0', bv=0.01, gl=0.4, sh=0.3)


@bonus('silver', '#3ab8c0', '#0a1a1e', '#1e4a54')
def hz_bonus_cowrie(cv, d):
    def sc():
        cv.over(vgrad('#6ae0e0', '#1a98b0', 0.1, 0.56), d)
        cv.over(vgrad('#f0e2b8', '#c8b080', 0.50, 1.0), d * blob([(-0.1, 0.54), (0.3, 0.48), (0.6, 0.56), (1.1, 0.50), (1.1, 1.1), (-0.1, 1.1)]))
        cv.add('#ffffff', d * band(0.50, 0.54) * 0.4)
        cv.over('#a8946a', d * band(0.56, 0.62) * 0.25)
    clipped(cv, d, sc)
    thin(cv, curve([(0.14, 0.62), (0.30, 0.72), (0.52, 0.70), (0.80, 0.78)], mw(0.012, 0.005)), '#8a6a3a')
    for i, (x, y) in enumerate(((0.22, 0.67), (0.36, 0.715), (0.50, 0.705), (0.64, 0.735))):
        S(cv, ell(x, y, 0.04, 0.03), rgrad(x - 0.01, y - 0.01, 0.05, '#fffaf0', '#d8c088'), bv=0.02, gl=0.8, sh=0.3)
    for (x, y, a, s) in ((0.42, 0.42, 20, 1.0), (0.64, 0.50, -25, 0.85), (0.34, 0.84, -10, 0.9), (0.66, 0.86, 15, 1.0)):
        m = rot(ell(x, y, 0.11 * s, 0.075 * s), a, x, y)
        S(cv, m, rgrad(x - 0.03, y - 0.03, 0.14 * s, '#fffcf0', '#d8b868'), bv=0.03, gl=0.9, sh=0.45)
        sl = rot(line([(x - 0.08 * s, y + 0.005), (x + 0.08 * s, y - 0.005)], mw(0.016, 0.007)), a, x, y)
        D(cv, sl, '#5a3a1a', depth=-1)
        cv.over('#fff8e8', rot(lines([((x + t * s, y - 0.012), (x + t * s, y + 0.012)) for t in np.linspace(-0.06, 0.06, 6)], mw(0.006, 0.0025)), a, x, y) * 0.8)


@bonus('steel', '#4a6a6a', '#0e1416', '#2a3a40')
def hz_bonus_herring(cv, d):
    def sc():
        sky_in(cv, d, '#8aa0b0', '#d0d8dc', 0.40, 0.4)
        cv.over(vgrad('#5a8a80', '#13302e', 0.40, 1.0), d * band(0.40, 1.1))
        cv.add('#d8f0ec', lines([((x, 0.42 + 0.02 * (i % 3)), (x + 0.1, 0.42 + 0.02 * (i % 3))) for i, x in enumerate(np.arange(0.1, 0.9, 0.12))], mw(0.006, 0.0025)) * d * 0.5)
        x0, wl = 0.50, 0.42                                          # a herring boat with brown sails above the shoal
        S(cv, poly([(0.30, wl - 0.04), (0.70, wl - 0.05), (0.64, wl + 0.02), (0.36, wl + 0.02)]), '#5a3a24', bv=0.008, sh=0.2)
        for (mx, h, w) in ((0.42, 0.24, 0.09), (0.56, 0.30, 0.11)):
            thin(cv, line([(mx, wl - 0.04), (mx, wl - 0.04 - h)], mw(0.008, 0.003)), '#3a2a1a')
            S(cv, poly([(mx + 0.006, wl - 0.04 - h), (mx + w, wl - 0.07 - h * 0.4), (mx + 0.006, wl - 0.06)]), '#9a5a2a', bv=0.008, gl=0.2, sh=0.2)
        rng = cv.rng
        for i in range(26):
            x, y = 0.14 + 0.72 * rng.random(), 0.52 + 0.40 * rng.random()
            a = 12 + 14 * (rng.random() - 0.5)
            m = lens(x, y, 0.10, 0.025, a)
            S(cv, m, vgrad('#2a7a7a', '#e8f0f4', y - 0.012, y + 0.012), bv=0.008, gl=0.9, sh=0.1, ol=0.35)
            if rng.random() < 0.3:
                glint(cv, x, y, 0.02)
    clipped(cv, d, sc)


@bonus('copper', '#8a7a5a', '#1a140c', '#4a3820')
def hz_bonus_tamarind(cv, d):
    def sc():
        sky_in(cv, d, '#e8c890', '#f8ecd0', 0.6)
        cv.over(vgrad('#c8a060', '#8a6a3a', 0.58, 1.0), d * band(0.58, 1.1))
        spread_tree(cv, 0.52, 0.66, 0.50, 0.80, col='#5a8a3a', trunk='#4a3424', gnarl=0.04)
    clipped(cv, d, sc)
    S(cv, line([(0.14, 0.40), (0.86, 0.36)], mw(0.022, 0.009)), '#4a3420', bv=0.006, sh=0.35)      # a branch with a cluster of pods
    for (x0, x1, y1, bend) in ((0.30, 0.22, 0.74, -0.10), (0.42, 0.40, 0.80, 0.10), (0.56, 0.60, 0.76, -0.08), (0.68, 0.78, 0.70, 0.10)):
        pts = bez((x0, 0.40), (x0 + bend, (0.40 + y1) / 2), (x1, y1), 14)
        m = taper(pts, 0.048, 0.036)                                                      # art fix pass: slimmer pods, deep waists
        S(cv, m, vgrad('#b88250', '#6a3a1a', 0.4, y1), bv=0.016, gl=0.35, sh=0.45)
        cv.mul(blur(ells([(px, py, 0.030, 0.008) for px, py in pts[3::3]]), 0.006) * m, 0.40)          # the waists between the seeds
    m = taper(bez((0.48, 0.88), (0.66, 0.80), (0.86, 0.86), 12), 0.08, 0.07)                 # one cracked open in front
    S(cv, m, '#b0804a', bv=0.02, gl=0.3, sh=0.45)
    S(cv, taper(bez((0.60, 0.86), (0.70, 0.82), (0.84, 0.86), 10), 0.05, 0.045), '#5a2410', bv=0.02, gl=0.9, sh=0, ol=0.6)


@bonus('silver', '#3aa8b8', '#0a1618', '#1e4a50')
def hz_bonus_lignum_vitae(cv, d):
    def sc():
        sky_in(cv, d, '#58b0e8', '#d8eef8', 0.42, 0.3)
        cv.over(vgrad('#4ad8d0', '#1a88a8', 0.42, 0.56), d * band(0.42, 1.1))
        cv.over(vgrad('#f4e8c0', '#d0b880', 0.56, 1.0), d * blob([(-0.1, 0.58), (0.4, 0.54), (1.1, 0.60), (1.1, 1.1), (-0.1, 1.1)]))
        S(cv, union(taper([(0.50, 0.70), (0.44, 0.56), (0.52, 0.44)], 0.05, 0.03), taper([(0.46, 0.58), (0.30, 0.46)], 0.03, 0.015),
                    taper([(0.50, 0.50), (0.68, 0.40)], 0.03, 0.015)), '#6a5a48', bv=0.008, sh=0.3)
        m = ells([(0.30, 0.42, 0.10, 0.06), (0.44, 0.36, 0.12, 0.07), (0.60, 0.36, 0.12, 0.07), (0.70, 0.42, 0.09, 0.05), (0.52, 0.30, 0.10, 0.05)])
        S(cv, m, '#3a7a3a', bv=0.02, gl=0.2, sh=0.3)
        tex(cv, m, 0.3, 60)
        specks(cv, m, 30, 0.012, '#6a8aff', 1.0)
    clipped(cv, d, sc)
    S(cv, rect(0.40, 0.70, 0.74, 0.86), '#6a5a44', bv=0.02, sh=0.4)                          # the cut log
    cv.over('#3a3024', lines([((0.44, y), (0.72, y + 0.01)) for y in (0.73, 0.77, 0.81)], mw(0.008, 0.003)) * 0.6)
    fx, fy = 0.36, 0.78
    S(cv, ell(fx, fy, 0.08, 0.085), '#d8c070', bv=0.012, sh=0.3, ol=0.6)
    S(cv, ell(fx, fy, 0.066, 0.07), rgrad(fx, fy, 0.07, '#3a3a18', '#6a6a30'), bv=0.01, sh=0, ol=0.3)
    cv.over('#8a8a4a', union(*[ring(fx, fy, r, r * 1.05, mw(0.005, 0.002)) for r in (0.02, 0.035, 0.05)]) * 0.7)


@bonus('steel', '#4ab0c0', '#0a1418', '#1e4048')
def hz_bonus_trepang(cv, d):
    def sc():
        cv.over(vgrad('#cfe8f0', '#9ad0e0', 0.1, 0.30), d)
        S(cv, poly([(0.60, 0.29), (0.64, 0.14), (0.72, 0.28)]), '#d8c8a0', bv=0.004, sh=0.1, ol=0.3)      # a prau's sail far off
        S(cv, poly([(0.56, 0.29), (0.76, 0.29), (0.73, 0.31), (0.59, 0.31)]), '#5a3a24', bv=0.003, sh=0, ol=0.3)
        cv.over(vgrad('#50c8d8', '#2a90b0', 0.30, 0.62), d * band(0.30, 1.1))
        cv.over(vgrad('#e8dcb0', '#c8b080', 0.60, 1.0), d * band(0.58, 1.1))
        for i in range(5):
            x = 0.1 + 0.2 * i
            cv.add('#e0ffff', blur(poly([(x, 0.30), (x + 0.03, 0.30), (x + 0.10, 1.0), (x + 0.05, 1.0)]), 0.02) * d * 0.18)
        cv.add('#ffffff', d * lines([((0.1 + 0.15 * i, 0.70 + 0.05 * (i % 2)), (0.2 + 0.15 * i, 0.72 + 0.05 * (i % 2))) for i in range(5)], mw(0.008, 0.003)) * 0.3)
    clipped(cv, d, sc)
    for (x, y, L, a) in ((0.34, 0.62, 0.30, 8), (0.66, 0.70, 0.34, -6), (0.42, 0.83, 0.40, 3)):
        knobs = [(x + t * L, y - L * 0.13) for t in np.linspace(-0.34, 0.36, 6)]
        m = rot(union(ell(x, y, L / 2, L * 0.15), *[poly([(kx - L * 0.045, ky + L * 0.05), (kx, ky - L * 0.07), (kx + L * 0.045, ky + L * 0.05)]) for kx, ky in knobs]), a, x, y)
        S(cv, m, vgrad('#6a5038', '#1e1410', y - L * 0.2, y + L * 0.15), bv=0.02, gl=0.4, sh=0.45)
        D(cv, rot(ells([(kx, ky - L * 0.03, L * 0.016, L * 0.016) for kx, ky in knobs]), a, x, y), '#d8b890')
        D(cv, rot(ells([(x - L * 0.5 + L * 0.02, y + L * 0.02 * k, L * 0.03, L * 0.012) for k in (-2, 0, 2)]), a, x, y), '#b89a7a')


@bonus('silver', '#6a7a8a', '#101418', '#2c3844')
def hz_bonus_eider(cv, d):
    def sc():
        sky_in(cv, d, '#a8b8c8', '#e0e6ec', 0.36, 0.4)
        cv.over(vgrad('#6a8898', '#3a5868', 0.36, 0.50), d * band(0.36, 1.1))
        S(cv, blob([(0.05, 0.56), (0.22, 0.46), (0.40, 0.50), (0.56, 0.44), (0.80, 0.50), (1.0, 0.48), (1.0, 1.1), (0.05, 1.1)]), vgrad('#7a8a5a', '#4a5a3a', 0.44, 1.0), bv=0.01, sh=0.2)
        for (x, y, r) in ((0.16, 0.66, 0.10), (0.84, 0.70, 0.12), (0.72, 0.90, 0.10)):
            S(cv, blobm(x, y, r, r * 0.7, cv.rng), '#8a8a88', bv=0.02, gl=0.2, sh=0.35)
        tufts(cv, cv.rng, 0.1, 0.9, 0.52, 0.95, 40, 0.05, '#6a8a4a', w=mw(0.006, 0.003))
    clipped(cv, d, sc)
    S(cv, ell(0.50, 0.84, 0.16, 0.06), '#7a6a5a', bv=0.02, sh=0.4)                               # the nest of grey down
    m = union(*[ell(0.50 + 0.12 * math.cos(a), 0.82 + 0.035 * math.sin(a), 0.05, 0.035) for a in np.linspace(0, 2 * math.pi, 9)])
    S(cv, m, '#c8c8c4', bv=0.03, gl=0.2, sh=0.2, ol=0.35)
    tex(cv, m, 0.3, 80)
    for (x, y) in ((0.46, 0.81), (0.54, 0.815)):
        S(cv, ell(x, y, 0.03, 0.022), '#c8d8b8', bv=0.012, gl=0.6, sh=0.1)
    eider(cv, 0.68, 0.64, 0.30, d=-1, male=True)
    eider(cv, 0.30, 0.68, 0.26, d=1, male=False)


def eider(cv, cx, base, s, d=1, male=True):
    """A common eider in side view; s = body length; base = under the body."""
    body = union(ell(cx, base - s * 0.22, s * 0.48, s * 0.22), ell(cx - d * s * 0.38, base - s * 0.30, s * 0.14, s * 0.10))
    head = union(ell(cx + d * s * 0.36, base - s * 0.58, s * 0.14, s * 0.12), taper([(cx + d * s * 0.30, base - s * 0.30), (cx + d * s * 0.36, base - s * 0.55)], s * 0.18, s * 0.16))
    bill = poly([(cx + d * s * 0.46, base - s * 0.62), (cx + d * s * 0.66, base - s * 0.50), (cx + d * s * 0.46, base - s * 0.52)])
    if male:
        S(cv, union(body, head), '#f4f2ec', bv=s * 0.08, gl=0.3, sh=0.35)
        D(cv, body * band(base - s * 0.20, 9), '#1a1a1e')
        D(cv, ell(cx - d * s * 0.36, base - s * 0.26, s * 0.16, s * 0.10), '#1a1a1e')
        D(cv, head * band(-9, base - s * 0.62) * (1 - ell(cx + d * s * 0.28, base - s * 0.58, s * 0.06, s * 0.2)), '#1a1a1e')
        D(cv, ell(cx + d * s * 0.28, base - s * 0.54, s * 0.05, s * 0.04), '#a8d890')
        S(cv, bill, '#9ab08a', bv=0.006, sh=0.1)
    else:
        S(cv, union(body, head), '#9a6a42', bv=s * 0.08, gl=0.25, sh=0.35)
        cv.over('#5a3a22', lines([((cx + k * s * 0.1, base - s * 0.34), (cx + k * s * 0.1 - d * s * 0.06, base - s * 0.12)) for k in range(-3, 4)], mw(0.006, 0.0025)) * body * 0.6)
        S(cv, bill, '#5a5a4a', bv=0.006, sh=0.1)
    D(cv, ell(cx + d * s * 0.40, base - s * 0.60, s * 0.022), '#101010')


@bonus('copper', '#b06a44', '#1e100a', '#5a3020')
def hz_bonus_sisal(cv, d):
    def sc():
        sky_in(cv, d, '#a8c8e0', '#f0e0c8', 0.44)
        cv.over(vgrad('#c8603a', '#7a3a20', 0.44, 1.0), d * band(0.44, 1.1))
        for (x, y, s) in ((0.20, 0.50, 0.12), (0.40, 0.50, 0.12), (0.60, 0.50, 0.12), (0.80, 0.50, 0.12), (0.30, 0.60, 0.18), (0.70, 0.60, 0.18)):
            rosette(cv, x, y, s)
    clipped(cv, d, sc)
    thin(cv, line([(0.12, 0.66), (0.88, 0.66)], mw(0.012, 0.005)), '#5a4030')                # fibre drying on a line
    for x in (0.24, 0.40, 0.56, 0.72):
        m = poly([(x - 0.05, 0.66), (x + 0.05, 0.66), (x + 0.065, 0.86), (x - 0.065, 0.86)])
        S(cv, m, '#f0e2b8', bv=0.012, gl=0.3, sh=0.4)
        cv.over('#c8b080', lines([((x + t, 0.67), (x + t * 1.3, 0.85)) for t in np.linspace(-0.04, 0.04, 6)], mw(0.005, 0.002)) * m * 0.7)


def rosette(cv, cx, base, s, col='#8aa890', n=11):
    """A sisal / agave rosette: stiff sword-shaped leaves fanning out from the ground."""
    for i in range(n):
        a = math.radians(-170 + 160 * i / (n - 1))
        L = s * (0.85 + 0.25 * (1 - abs(i - n / 2) / (n / 2)))
        tip = (cx + math.cos(a) * L, base + math.sin(a) * L * 0.9)
        S(cv, blade([(cx, base), ((cx + tip[0]) / 2, (base + tip[1]) / 2), tip], s * 0.16, 0.0), darken(col, 0.15 if i % 2 else 0.0), bv=0.006, gl=0.3, sh=0.2, ol=0.45)


@bonus('copper', '#b0905a', '#1a140a', '#4a3a1e')
def hz_bonus_carnauba(cv, d):
    def sc():
        sky_in(cv, d, '#a0c8e8', '#f4e6c4', 0.62)
        cv.over(vgrad('#c8a46a', '#8a6a3a', 0.62, 1.0), d * band(0.62, 1.1))
        for (x, h, l) in ((0.26, 0.36, -0.05), (0.52, 0.44, 0.02), (0.76, 0.34, 0.06)):
            palm_tree(cv, x, 0.66, h, l, col='#6a9a4a', fan=True)
        for x in (0.18, 0.40, 0.62, 0.84):                       # cut leaves spread out to dry
            palm_fan(cv, x, 0.80, 0.08, '#a8b878', 190, 350, 9)
    clipped(cv, d, sc)
    S(cv, poly([(0.54, 0.76), (0.80, 0.74), (0.84, 0.86), (0.56, 0.88)]), vgrad('#fff0a0', '#c8a030', 0.74, 0.88), bv=0.02, gl=0.6, sh=0.45)   # a block of wax
    S(cv, poly([(0.54, 0.76), (0.80, 0.74), (0.78, 0.71), (0.56, 0.72)]), '#fff6c0', bv=0.006, gl=0.5, sh=0)


@bonus('steel', '#8a7a5a', '#141210', '#3a3428')
def hz_bonus_monazite(cv, d):
    def sc():
        sky_in(cv, d, '#58a8e0', '#dceef8', 0.38, 0.3)
        cv.over(vgrad('#3ac0c8', '#1a7a98', 0.38, 0.50), d * band(0.38, 1.1))
        cv.over('#e8d8a8', d * band(0.50, 1.1))
        for i, (y, col) in enumerate(((0.54, '#2a2420'), (0.60, '#c89a3a'), (0.66, '#3a3028'), (0.73, '#d8a840'), (0.82, '#2a221c'))):
            cv.over(col, d * blob([(-0.1, y), (0.3, y - 0.02), (0.6, y + 0.015), (1.1, y - 0.01), (1.1, y + 0.035), (0.6, y + 0.05), (0.3, y + 0.025), (-0.1, y + 0.04)]) * 0.85)
        for (x, h, l) in ((0.20, 0.42, 0.06), (0.32, 0.36, 0.1), (0.80, 0.40, -0.08)):
            palm_tree(cv, x, 0.52, h, l, col='#3a8a3a')
    clipped(cv, d, sc)
    S(cv, union(ell(0.62, 0.84, 0.20, 0.07), rect(0.42, 0.80, 0.82, 0.84)), '#8a8e96', bv=0.02, gl=0.6, sh=0.45)   # a miner's pan
    m = ell(0.62, 0.81, 0.17, 0.04)
    S(cv, m, '#2a2420', bv=0.01, sh=0, ol=0.4)
    specks(cv, m, 30, 0.006, '#f0c040', 1.0)
    glint(cv, 0.70, 0.79, 0.035)


# ===================================================================================== people (shared by the r11 story modules)
from icons_r8_threads_a import hat_m, HATC          # noqa: E402  (hairstyles and hats of round 8)
from icons_r8_units_a import fig as _fig            # noqa: E402

# extra poses in body units (x forward, y up, feet at 0)
MORE_POSES = {
    'sit': dict(h=(0.02, 0.76), n=(0.0, 0.64), p=(-0.02, 0.32), l1=[(0.20, 0.32), (0.20, 0.0)], l2=[(0.17, 0.31), (0.15, 0.0)],
                a1=[(0.08, 0.46), (0.22, 0.46)], a2=[(0.06, 0.46), (0.18, 0.47)]),
    'kneel': dict(h=(0.04, 0.72), n=(0.02, 0.60), p=(-0.02, 0.30), l1=[(0.16, 0.30), (0.17, 0.0)], l2=[(-0.04, 0.02), (-0.22, 0.02)],
                  a1=[(0.10, 0.44), (0.22, 0.40)], a2=[(0.06, 0.44), (0.16, 0.40)]),
    'work': dict(h=(0.10, 0.80), n=(0.07, 0.70), p=(-0.02, 0.44), l1=[(0.10, 0.24), (0.14, 0.0)], l2=[(-0.04, 0.23), (-0.08, 0.0)],
                 a1=[(0.16, 0.54), (0.28, 0.46)], a2=[(0.12, 0.54), (0.24, 0.42)]),
    'point': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                  a1=[(0.16, 0.76), (0.32, 0.84)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
    'both': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                 a1=[(0.14, 0.88), (0.18, 1.02)], a2=[(-0.10, 0.88), (-0.14, 1.02)]),
    'bow': dict(h=(0.30, 0.50), n=(0.22, 0.52), p=(-0.02, 0.40), l1=[(0.06, 0.22), (0.04, 0.0)], l2=[(-0.04, 0.22), (-0.06, 0.0)],
                a1=[(0.26, 0.36), (0.30, 0.20)], a2=[(0.22, 0.36), (0.26, 0.20)]),
    'offer': dict(h=(0.02, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                  a1=[(0.16, 0.64), (0.30, 0.66)], a2=[(0.12, 0.64), (0.26, 0.62)]),
}
HATM_KINDS = ('top', 'boater', 'bowler', 'wig', 'toque', 'basin', 'bonnet', 'long', 'bun', 'coif', 'veil', 'skull',
              'futou', 'tonsure', 'feather')


def figure(cv, cx, base, s, d=1, pose='stand', coat='#7a3a2a', legs=None, robe=None, skin=None, hat='hair', hatc=None,
           weapon_=None, wang=None, armc=None, sh=0.2):
    """A person as r11kit.person, plus: the round-8 hats and hairstyles (HATM_KINDS: top, bowler, wig, long, bun, veil,
    coif ...), the poses of MORE_POSES (sit, kneel, work, point, both, bow, offer) and robe=colour (a long robe, gown or
    skirt down to the feet instead of legs). Returns the pose dict P."""
    J = dict(MORE_POSES.get(pose) or POSES.get(pose)) if isinstance(pose, str) else dict(pose)
    P, T = pz(cx, base, s, d, **J)
    P['_pose'] = pose if isinstance(pose, str) else 'custom'
    P['_wang'] = wang if wang is not None else {'brace': 12, 'hold': 84, 'ride': 70, 'raise': 80}.get(P['_pose'], 82)
    skin = SKINS[1] if skin is None else skin
    hx, hy = P['h']
    hr = s * 0.077
    back, top = (hat_m(hx, hy, hr, hat, d) if hat in HATM_KINDS else (None, None))
    hc = HATC.get(hat, '#2a1e16') if hatc is None else hatc
    seat = isinstance(pose, str) and pose in ('sit', 'kneel')
    if robe is not None:
        for k in ('l1', 'l2'):
            if not seat:
                P.pop(k, None)

    def before():
        if back is not None:
            S(cv, back, hc, bv=hr * 0.4, gl=0.25, sh=0.1, ol=0.45)
        if robe is not None:
            n_, p_ = P['n'], P['p']
            hem = base if not seat else p_[1] + s * 0.06
            S(cv, poly([(n_[0] - s * 0.09, n_[1] + s * 0.02), (n_[0] + s * 0.09, n_[1] + s * 0.02), (p_[0] + s * 0.15, hem), (p_[0] - s * 0.15, hem)]),
              vgrad(lighten(robe, 0.08), darken(robe, 0.2), n_[1], hem), bv=s * 0.04, gl=0.2, sh=sh, ol=0.5)

    def mid():
        if hat in HEADGEAR and hat not in ('hair', 'none'):
            headgear(cv, hat, hx, hy, s, d, hatc)
        elif hat == 'hair':
            headgear(cv, 'hair', hx, hy, s, d, hatc)
        elif top is not None:
            KP.put_on(cv, hat, top, hc, hx, hy, hr, d, skin)
    _fig(cv, P, s, coat, legc=legs, armc=armc, skin=skin, feet='#2a2018', mid=mid, before=before)
    if robe is not None and not seat:
        for k in (-1, 1):
            S(cv, ell(P['p'][0] + k * s * 0.06 + d * s * 0.03, base - s * 0.01, s * 0.05, s * 0.025), '#2a2018', bv=0.004, sh=0.1, ol=0.4)
    if weapon_:
        weapon(cv, weapon_, P, s, d)
        wx, wy = P['a1'][1]
        cv.shape(ell(wx, wy, s * 0.068 * 0.62), skin, bevel=s * 0.02, shadow=0.1, outline=0.5, ow=0.005)
    return P


def crowd(cv, x0, x1, y, s, coats, hats=('hair',), n=None, dim=0.0, seed=0):
    """A row of head-and-shoulder figures (round 8's busts) from x0 to x1 at shoulder line y."""
    n = n or max(2, int((x1 - x0) / (s * 0.8)))
    return busts(cv, list(np.linspace(x0, x1, n)), y, s, coats, hats=hats, dim=dim)


def table(cv, x0, x1, y, h, top='#7a5030', cloth=None, legs=True):
    if legs:
        for x in (x0 + 0.03, x1 - 0.03):
            S(cv, rect(x - 0.012, y, x + 0.012, y + h), darken(top, 0.25), bv=0.004, sh=0.25)
    S(cv, rect(x0, y - 0.02, x1, y + 0.01), cloth or top, bv=0.006, gl=0.3, sh=0.35)
    if cloth:
        S(cv, rect(x0, y + 0.005, x1, y + h * 0.55), darken(cloth, 0.06), bv=0.006, gl=0.1, sh=0.2)


def smoke(cv, x, y, s, n=4, col='#d8d4cc', a=0.7, drift=(0.02, -0.06)):
    m = Z()
    for i in range(n):
        m = union(m, ell(x + drift[0] * i * s / 0.1, y + drift[1] * i * s / 0.1, s * (0.35 + 0.12 * i), soft=4.0))
    cv.over(col, m * a)


def cauldron(cv, cx, base, w, col='#2a2a2e', fill='#1a1612', fire=True):
    if fire:
        for k in (-1, 0, 1):
            S(cv, poly([(cx + k * w * 0.25 - w * 0.08, base), (cx + k * w * 0.25, base - w * 0.28), (cx + k * w * 0.25 + w * 0.08, base)]), '#ffb040', bv=0.004, gl=0.5, sh=0, ol=0.3)
        cv.glow(ell(cx, base - w * 0.1, w * 0.4, w * 0.15), '#ff8a2a', 0.04, 0.8)
    m = union(ell(cx, base - w * 0.42, w * 0.5, w * 0.36) * band(base - w * 0.5, 9), rect(cx - w * 0.5, base - w * 0.56, cx + w * 0.5, base - w * 0.42))
    S(cv, m, vgrad(lighten(col, 0.2), darken(col, 0.3), base - w * 0.6, base - w * 0.1), bv=0.02, gl=0.5, sh=0.4)
    S(cv, ell(cx, base - w * 0.56, w * 0.5, w * 0.08), darken(col, 0.3), bv=0.006, sh=0, ol=0.5)
    D(cv, ell(cx, base - w * 0.55, w * 0.44, w * 0.06), fill, gl=0.9)


def basket(cv, cx, base, w, h, col='#b8904a', heap=None):
    if heap:
        S(cv, ell(cx, base - h, w * 0.46, h * 0.45) * band(-9, base - h + 0.005), heap, bv=0.02, gl=0.3, sh=0.2)
    m = poly([(cx - w / 2, base - h), (cx + w / 2, base - h), (cx + w * 0.4, base), (cx - w * 0.4, base)])
    S(cv, m, col, bv=0.01, gl=0.2, sh=0.4)
    cv.over(darken(col, 0.35), lines([((cx - w / 2, base - h + h * t), (cx + w / 2, base - h + h * t)) for t in (0.3, 0.6)], mw(0.006, 0.0025)) * m * 0.6)


def sack(cv, cx, base, s, col='#c8b48a'):
    m = union(ell(cx, base - s * 0.36, s * 0.33, s * 0.38), rrect(cx - s * 0.31, base - s * 0.45, cx + s * 0.31, base, s * 0.12),
              poly([(cx - s * 0.11, base - s * 0.70), (cx + s * 0.11, base - s * 0.70), (cx + s * 0.19, base - s * 0.86), (cx - s * 0.19, base - s * 0.86)]))
    S(cv, m, col, bv=s * 0.12, sh=0.35, gl=0.15)
    D(cv, rect(cx - s * 0.13, base - s * 0.75, cx + s * 0.13, base - s * 0.69), darken(col, 0.4))
    return m


def thatch_roof(cv, x0, x1, y, h, col='#c8a058', posts='#6a4a2a', post_base=None):
    if post_base:
        for x in (x0 + 0.03, x1 - 0.03):
            S(cv, rect(x - 0.012, y, x + 0.012, post_base), posts, bv=0.004, sh=0.3)
    m = poly([(x0 - 0.04, y + 0.02), ((x0 + x1) / 2, y - h), (x1 + 0.04, y + 0.02)])
    S(cv, m, vgrad(lighten(col, 0.15), darken(col, 0.2), y - h, y), bv=0.015, gl=0.15, sh=0.35)
    cv.over(darken(col, 0.3), lines([(((x0 + x1) / 2, y - h), (x0 - 0.04 + (x1 - x0 + 0.08) * t, y + 0.02)) for t in np.linspace(0.05, 0.95, 9)], mw(0.006, 0.0025)) * m * 0.4)


# ===================================================================================== the 14 resource buildings
@building('classical', 'coast', tod='day')
def hz_cedar_shipwrights(cv):
    S(cv, poly([(-0.02, 0.80), (0.70, 0.86), (0.70, 1.02), (-0.02, 1.02)]), '#b89a6a', bv=0.01, sh=0.2)           # slipway
    for x in np.arange(0.05, 0.7, 0.09):
        D(cv, rect(x, 0.82 + (x * 0.08), x + 0.02, 0.86 + x * 0.08), '#6a4a2a')
    keel = (0.12, 0.74), (0.86, 0.70)
    for i, t in enumerate(np.linspace(0.08, 0.92, 9)):                  # pale cedar ribs of the half-built galley
        x = keel[0][0] + (keel[1][0] - keel[0][0]) * t
        y = keel[0][1] + (keel[1][1] - keel[0][1]) * t
        h = 0.26 * math.sin(math.pi * (0.15 + 0.7 * t)) + 0.06
        S(cv, arc(x, y - h * 0.5, 0.05, h * 0.5, 90, 270, mw(0.018, 0.007)), '#e8c890', bv=0.004, gl=0.3, sh=0.25)
    S(cv, taper([keel[0], (0.5, 0.75), keel[1], (0.92, 0.52)], 0.03, 0.02), '#d8b078', bv=0.006, sh=0.3)
    S(cv, union(*[rect(0.14 + 0.06 * j, 0.66 - 0.01 * j, 0.40 + 0.06 * j, 0.685 - 0.01 * j) for j in range(1)]), '#c8a070', bv=0.006, sh=0.2)
    for i, (x, y) in enumerate(((0.06, 0.92), (0.14, 0.92), (0.10, 0.88))):     # a stack of cedar logs
        S(cv, rect(x - 0.06, y - 0.03, x + 0.10, y + 0.03), '#8a5a34', bv=0.01, sh=0.3)
        S(cv, ell(x - 0.06, y, 0.018, 0.03), '#f0c890', bv=0.006, sh=0, ol=0.5)
    figure(cv, 0.46, 0.96, 0.30, d=1, pose='raise', coat='#e8dcc0', legs='#a87454', skin=SKINS[3], weapon_='staff', wang=60)
    figure(cv, 0.80, 0.96, 0.28, d=-1, pose='work', coat='#9a5a3a', legs='#a87454', skin=SKINS[2])


@building('ancient', 'desert', tod='noon')
def hz_bitumen_works(cv):
    house(cv, 0.30, 0.80, 0.56, 0.36, wall='#c8a070', roof='flat', windows='none', door=False, courses='brick')    # mud-brick wall
    for r in range(3):                                                    # baked bricks stacked
        for c in range(3 - r):
            S(cv, rect(0.66 + c * 0.075 + r * 0.035, 0.84 - (r + 1) * 0.04, 0.73 + c * 0.075 + r * 0.035, 0.84 - r * 0.04), '#b0603a', bv=0.006, sh=0.25)
    basket(cv, 0.88, 0.92, 0.12, 0.10, col='#2a2018')
    cauldron(cv, 0.44, 0.92, 0.30, fill='#0a0808')
    smoke(cv, 0.44, 0.58, 0.07, 4, '#e0dcd4', 0.6)
    figure(cv, 0.20, 0.94, 0.34, d=1, pose='work', coat='#e8dcc0', legs='#a87454', skin=SKINS[3], hat='hair')
    thin(cv, line([(0.29, 0.80), (0.42, 0.68)], mw(0.016, 0.006)), '#6a4a2a')
    figure(cv, 0.66, 0.96, 0.30, d=-1, pose='carry', coat='#d8c8a0', legs='#a87454', skin=SKINS[3])


@building('classical', 'interior')
def hz_garbling_house(cv):
    for x in (0.20, 0.50, 0.80):                                         # a vaulted storeroom
        D(cv, union(rect(x - 0.13, 0.16, x + 0.13, 0.74), ell(x, 0.16, 0.13, 0.10)), '#7a6048', depth=-1)
    for (x, y) in ((0.10, 0.74), (0.22, 0.74), (0.86, 0.72)):
        sack(cv, x, y, 0.16, '#c8b48a')
    for (x, col) in ((0.36, '#a89a6a'), (0.66, '#b8a878')):
        basket(cv, x, 0.94, 0.20, 0.10, heap='#8ac060' if x < 0.5 else '#a8d078')
    figure(cv, 0.24, 0.94, 0.40, d=1, pose='offer', coat='#2a5a7a', robe='#2a5a7a', skin=SKINS[2], hat='turban')
    figure(cv, 0.80, 0.94, 0.40, d=-1, pose='offer', coat='#8a3a2a', robe='#8a3a2a', skin=SKINS[3], hat='hair')
    for x in (0.40, 0.62):                                               # the wide round sieves
        S(cv, ell(x, 0.68, 0.11, 0.035), '#c8a060', bv=0.01, gl=0.3, sh=0.35)
        D(cv, ell(x, 0.675, 0.09, 0.025), '#7aa848')
        cv.over('#4a6a2a', ells([(x + 0.05 * (k - 1), 0.75 + 0.02 * k, 0.008, 0.012) for k in range(3)]) * 0.9)


@building('classical', 'steppe', tod='dusk', ground='#c8a058')
def hz_shea_butter_press(cv):
    thatch_roof(cv, 0.06, 0.94, 0.34, 0.20, post_base=0.80)
    for (x, s) in ((0.30, 1.0), (0.70, 1.0)):                            # wide clay basins of brown paste
        S(cv, union(ell(x, 0.84, 0.17, 0.05), poly([(x - 0.17, 0.84), (x + 0.17, 0.84), (x + 0.13, 0.92), (x - 0.13, 0.92)])), '#a8603a', bv=0.02, gl=0.3, sh=0.4)
        D(cv, ell(x, 0.84, 0.15, 0.04), '#6a3e1e', gl=0.6)
    figure(cv, 0.20, 0.82, 0.36, d=1, pose='work', coat='#c83a2a', robe='#e8a030', skin=SKINS[4], hat='bun')
    figure(cv, 0.82, 0.82, 0.36, d=-1, pose='work', coat='#2a6a8a', robe='#3a8a5a', skin=SKINS[4], hat='coif', hatc='#e8c040')
    for (x, y) in ((0.48, 0.95), (0.56, 0.95)):                          # bowls of ivory butter, calabashes of nuts
        S(cv, ell(x, y, 0.045, 0.03) * band(y - 0.005, 9), '#8a5a34', bv=0.01, sh=0.3)
        S(cv, ell(x, y - 0.01, 0.035, 0.02), '#f4ecd2', bv=0.01, gl=0.4, sh=0)
    S(cv, ell(0.92, 0.94, 0.07, 0.04), '#b07a3a', bv=0.012, gl=0.3, sh=0.3)
    D(cv, ells([(0.90, 0.92, 0.014, 0.012), (0.93, 0.915, 0.014, 0.012), (0.95, 0.925, 0.014, 0.012)]), '#5a3418')


@building('classical', 'meadow', tod='day')
def hz_alfalfa_hay_barns(cv):
    house(cv, 0.40, 0.66, 0.76, 0.26, wall='#8a6a4a', roof='gable', roofc='#6a4a32', rh=0.13, windows='none', door=False, courses='timber')
    for x in (0.20, 0.44):                                               # open doors on stacked green-gold hay
        D(cv, rect(x - 0.09, 0.45, x + 0.09, 0.66), '#2a1a10', depth=-1)
        bales = union(*[rect(x - 0.08 + 0.08 * (k % 2), 0.47 + 0.048 * (k // 2), x + 0.0 + 0.08 * (k % 2) - 0.004, 0.512 + 0.048 * (k // 2)) for k in range(8)])
        S(cv, bales, vgrad('#d8d070', '#8aa040', 0.47, 0.66), bv=0.006, gl=0.2, sh=0.2, ol=0.4)
    cv.over(vgrad('#6aa040', '#3a7028', 0.70, 1.0), band(0.70, 1.02))      # the flowering alfalfa in front
    tufts(cv, cv.rng, -0.05, 1.05, 0.72, 1.0, 80, 0.06, '#4a8a2a', w=mw(0.008, 0.003))
    rng = cv.rng
    for _ in range(70):
        x, y = rng.random(), 0.74 + 0.24 * rng.random()
        cv.over('#9a5ae0', ell(x, y, 0.008 + 0.01 * (y - 0.7), 0.012 + 0.014 * (y - 0.7)))
    S(cv, rect(0.70, 0.60, 0.94, 0.66), '#7a5030', bv=0.006, sh=0.3)    # the manger, a horse eating at it
    S(cv, ell(0.82, 0.60, 0.11, 0.025), '#a8b850', bv=0.006, sh=0)
    horse(cv, 0.80, 0.80, 0.26, d=-1, col='#6a3a22', legs='stand', head='low')


@building('classical', 'town', tod='noon', ground='#c8a070')
def hz_cowrie_exchange(cv):
    house(cv, 0.50, 0.62, 0.90, 0.30, wall='#d8b888', roof='flat', windows='none', door=True, doorc='#4a2a18')
    awning(cv, 0.08, 0.92, 0.30, col='#2a6a7a', stripe='#f0e2c0', drop=0.08)
    S(cv, poly([(0.06, 0.78), (0.94, 0.78), (0.98, 0.92), (0.02, 0.92)]), '#c89a4a', bv=0.006, gl=0.1, sh=0.3)   # the mat
    cv.over('#8a5a2a', lines([((0.06 + 0.1 * i, 0.78), (0.02 + 0.106 * i, 0.92)) for i in range(10)], mw(0.006, 0.0025)) * 0.5)
    for (x, y, r) in ((0.40, 0.84, 0.07), (0.58, 0.86, 0.06)):          # heaps of cowries
        m = ells([(x + r * 0.6 * math.cos(a), y + r * 0.3 * math.sin(a), 0.016, 0.012) for a in np.linspace(0, 6, 14)] + [(x, y - 0.01, 0.016, 0.012)])
        S(cv, m, '#fff4d8', bv=0.006, gl=0.8, sh=0.3)
    for k in range(3):
        S(cv, line([(0.46 + 0.035 * k, 0.70), (0.46 + 0.035 * k, 0.80)], mw(0.012, 0.005)), '#fff0d0', bv=0.004, gl=0.6, sh=0.2)
    scales(cv, 0.82, 0.70, 0.18)
    figure(cv, 0.22, 0.90, 0.38, d=1, pose='sit', coat='#e8e0d0', robe='#3a5a8a', skin=SKINS[4], hat='turban', hatc='#3a5a8a')
    basket(cv, 0.92, 0.95, 0.10, 0.08, heap='#fff0d0')


@building('medieval', 'interior', horizon=0.82)
def hz_herring_smokehouse(cv):
    cv.mul(band(-1, 2), 0.45)                                            # a tall dark brick smokehouse
    cv.over('#3a2018', lines([((0, y), (1, y)) for y in np.arange(0.06, 0.8, 0.04)], mw(0.006, 0.0025)) * 0.5)
    for i, y in enumerate((0.20, 0.36, 0.52)):                           # rods hung with golden-brown herrings
        S(cv, rect(0.06, y - 0.012, 0.94, y + 0.004), '#6a4a2a', bv=0.004, sh=0.3)
        for x in np.arange(0.12 + 0.03 * (i % 2), 0.9, 0.075):
            S(cv, lens(x, y + 0.08, 0.15, 0.04, 90), vgrad('#f0c060', '#8a5020', y, y + 0.16), bv=0.008, gl=0.6, sh=0.2, ol=0.45)
            S(cv, poly([(x - 0.018, y + 0.16), (x + 0.018, y + 0.16), (x, y + 0.14)]), '#7a4a1a', bv=0.003, sh=0)
    cv.glow(ell(0.5, 0.90, 0.30, 0.06), '#ff7a2a', 0.05, 0.8)                 # smouldering chips
    S(cv, ell(0.5, 0.90, 0.28, 0.04), '#3a2014', bv=0.01, sh=0.2)
    cv.add('#ff9a3a', ells([(0.5 + 0.22 * (k / 6.0 - 0.5) * 2, 0.895, 0.02, 0.008) for k in range(7)]) * 0.8)
    smoke(cv, 0.40, 0.76, 0.10, 5, '#a8a090', 0.35, (0.01, -0.08))
    smoke(cv, 0.62, 0.78, 0.10, 5, '#a8a090', 0.30, (-0.01, -0.08))


@building('medieval', 'town', tod='day', ground='#c8a878')
def hz_tamarind_confectioners(cv):
    awning(cv, 0.04, 0.96, 0.24, col='#c84a3a', stripe='#f8e8c0', drop=0.10)
    for x in (0.08, 0.92):
        S(cv, rect(x - 0.015, 0.30, x + 0.015, 0.76), '#6a4a2a', bv=0.004, sh=0.3)
    S(cv, rect(0.04, 0.70, 0.96, 0.92), '#8a5a34', bv=0.01, sh=0.35)     # the stall
    S(cv, union(ell(0.36, 0.70, 0.24, 0.10) * band(-9, 0.70)), '#8a4a24', bv=0.03, gl=0.3, sh=0.3)    # a heap of sweets
    rng = cv.rng
    for _ in range(26):
        x, y = 0.36 + 0.2 * (rng.random() - 0.5) * 2, 0.64 + 0.06 * rng.random()
        S(cv, ell(x, y, 0.022, 0.016), '#9a4a2a', bv=0.008, gl=0.4, sh=0.1, ol=0.3)
    specks(cv, ell(0.36, 0.66, 0.22, 0.06), 60, 0.005, '#e8302a', 0.9)
    for (x, h) in ((0.66, 0.22), (0.78, 0.18)):                           # glass jars of dark syrup
        S(cv, rrect(x - 0.05, 0.70 - h, x + 0.05, 0.70, 0.02), vgrad('#7a3010', '#2a0c04', 0.7 - h, 0.7), bv=0.02, gl=0.9, sh=0.3)
        S(cv, rect(x - 0.035, 0.68 - h, x + 0.035, 0.70 - h), '#c8a060', bv=0.004, sh=0)
    sack(cv, 0.86, 0.70, 0.22, '#c8a878')
    for k in range(4):
        S(cv, lens(0.80 + 0.03 * k, 0.53, 0.12, 0.035, 60 + 12 * k), '#8a5a30', bv=0.006, gl=0.3, sh=0.2)


@building('renaissance', 'workshop')
def hz_lignum_vitae_turnery(cv):
    cv.add('#fff0c0', blur(poly([(0.70, 0.0), (0.92, 0.0), (0.60, 0.80), (0.30, 0.80)]), 0.03) * 0.35)   # sunlight from a window
    S(cv, rect(0.62, 0.66, 0.98, 0.70), '#7a5030', bv=0.006, sh=0.35)                # bench with sheaves and mallets
    for x in (0.70, 0.80, 0.90):
        S(cv, ell(x, 0.62, 0.035), '#3a3a20', bv=0.012, gl=0.5, sh=0.3)
        D(cv, ell(x, 0.62, 0.012), '#8a8a50')
    S(cv, union(rect(0.66, 0.54, 0.72, 0.58), rect(0.71, 0.53, 0.75, 0.60)), '#4a4024', bv=0.006, sh=0.2)
    S(cv, rect(0.10, 0.60, 0.56, 0.64), '#6a4a2a', bv=0.006, sh=0.3)                # the treadle lathe: bed, legs, centres
    for x in (0.14, 0.52):
        S(cv, rect(x - 0.015, 0.64, x + 0.015, 0.90), '#5a3a22', bv=0.004, sh=0.3)
    S(cv, union(rect(0.14, 0.48, 0.18, 0.60), rect(0.46, 0.48, 0.50, 0.60)), '#4a4e56', bv=0.004, sh=0.2)
    S(cv, union(ell(0.32, 0.51, 0.04, 0.09), rect(0.18, 0.50, 0.46, 0.52)), '#3a3a1e', bv=0.012, gl=0.6, sh=0.3)  # the pulley wheel
    D(cv, ell(0.32, 0.51, 0.02, 0.05), '#6a6a34', depth=-1)
    S(cv, poly([(0.14, 0.92), (0.40, 0.86), (0.42, 0.88), (0.16, 0.94)]), '#6a4a2a', bv=0.004, sh=0.3)   # treadle
    thin(cv, line([(0.40, 0.87), (0.36, 0.52)], mw(0.006, 0.0025)), '#c8b890')
    figure(cv, 0.40, 0.94, 0.46, d=-1, pose='work', coat='#4a5a3a', legs='#3a3028', hat='cap', hatc='#5a3a2a')


@building('renaissance', 'coast', tod='dusk')
def hz_trepang_curing_house(cv):
    S(cv, poly([(0.72, 0.60), (0.96, 0.60), (0.94, 0.63), (0.74, 0.63)]), '#5a3a24', bv=0.004, sh=0.1)        # a moored prau
    S(cv, poly([(0.82, 0.60), (0.86, 0.36), (0.94, 0.58)]), '#d8c090', bv=0.004, sh=0.1, ol=0.3)
    cauldron(cv, 0.86, 0.80, 0.16, col='#3a3a40', fill='#5a4a3a', fire=False)                   # iron boiling pans
    cv.glow(ell(0.40, 0.88, 0.22, 0.05), '#ff7a2a', 0.05, 0.9)
    smoke(cv, 0.40, 0.66, 0.10, 4, '#b8b0a8', 0.45, (0.0, -0.06))
    for x in (0.14, 0.66):                                                 # bamboo racks over the fire
        S(cv, rect(x - 0.012, 0.56, x + 0.012, 0.92), '#c8b070', bv=0.004, sh=0.3)
    for y in (0.58, 0.70):
        S(cv, rect(0.12, y, 0.68, y + 0.016), '#d8c080', bv=0.004, sh=0.3)
        for x in np.arange(0.18, 0.64, 0.07):
            S(cv, union(ell(x, y - 0.02, 0.03, 0.02), ell(x + 0.02, y - 0.02, 0.02, 0.016)), '#3a2618', bv=0.008, gl=0.3, sh=0.25)
    S(cv, poly([(0.20, 0.92), (0.40, 0.84), (0.60, 0.92)]), '#3a2a20', bv=0.006, sh=0.2)
    cv.over('#ffc040', poly([(0.30, 0.90), (0.40, 0.78), (0.50, 0.90)]) * 0.9)


@building('renaissance', 'interior')
def hz_eiderdown_quilters(cv):
    window_view(cv, rect(0.60, 0.14, 0.92, 0.46), lambda c: (c.over(vgrad('#c8d4e0', '#8aa0b4', 0.14, 0.32), rect(0.6, 0.14, 0.92, 0.33)),
                                                             c.over(vgrad('#4a6a80', '#2a3e50', 0.32, 0.46), rect(0.6, 0.32, 0.92, 0.46))),
                frame='#5a3a22', bars=[((0.76, 0.14), (0.76, 0.46)), ((0.60, 0.30), (0.92, 0.30))])
    cv.over('#5a3a22', lines([((0.0, y), (1.0, y)) for y in np.arange(0.08, 0.74, 0.07)], mw(0.006, 0.0025)) * 0.3)   # timber walls
    S(cv, rect(0.10, 0.36, 0.50, 0.40), '#7a5030', bv=0.006, sh=0.3)                  # the wooden rack
    for x in np.arange(0.12, 0.5, 0.04):
        D(cv, rect(x, 0.40, x + 0.012, 0.66), '#6a4428')
    S(cv, rect(0.10, 0.66, 0.50, 0.70), '#7a5030', bv=0.006, sh=0.3)
    m = ells([(0.30 + 0.16 * math.cos(a), 0.54 + 0.08 * math.sin(a), 0.05, 0.04) for a in np.linspace(0, 6, 10)])
    cv.over('#d8d8d4', blur(m, 0.01) * 0.9)
    figure(cv, 0.12, 0.92, 0.40, d=1, pose='offer', coat='#7a2a2a', robe='#3a3a5a', skin=SKINS[0], hat='coif')
    figure(cv, 0.50, 0.92, 0.40, d=-1, pose='offer', coat='#2a4a6a', robe='#5a4a3a', skin=SKINS[0], hat='veil', hatc='#f0ece0')
    S(cv, rect(0.60, 0.78, 0.96, 0.82), '#7a5030', bv=0.006, sh=0.35)                  # bench and folded white quilt
    S(cv, rrect(0.64, 0.66, 0.92, 0.78, 0.02), '#f8f6f0', bv=0.03, gl=0.3, sh=0.4)
    cv.over('#c8c8c4', lines([((0.64, 0.70), (0.92, 0.70)), ((0.64, 0.74), (0.92, 0.74))], mw(0.006, 0.0025)) * 0.6)


@building('industrial', 'country', tod='day', ground='#b8603a')
def hz_sisal_decorticating_mill(cv):
    b = house(cv, 0.70, 0.70, 0.50, 0.26, wall='#a8acb0', roof='shed', roofc='#8a8e94', windows='none', door=True, doorc='#3a3a3e')
    cv.over('#6a6e74', lines([((x, 0.44), (x, 0.70)) for x in np.arange(0.46, 0.95, 0.03)], mw(0.005, 0.002)) * rect(0.45, 0.44, 0.95, 0.70) * 0.6)
    chimney(cv, 0.88, 0.40, 0.24, 0.05, col='#8a4a34')
    for k, y in enumerate((0.74, 0.80)):                                   # long lines of creamy fibre drying
        thin(cv, line([(0.02, y - 0.06), (0.60, y - 0.06)], mw(0.008, 0.003)), '#4a3a2a')
        for x in np.arange(0.05 + 0.02 * k, 0.58, 0.06):
            S(cv, poly([(x - 0.022, y - 0.06), (x + 0.022, y - 0.06), (x + 0.028, y + 0.05), (x - 0.028, y + 0.05)]), '#f4e8c4', bv=0.006, gl=0.3, sh=0.3, ol=0.4)
    S(cv, rect(0.58, 0.84, 0.86, 0.92), '#7a5030', bv=0.006, sh=0.35)                 # a cart of green leaves
    S(cv, ell(0.72, 0.84, 0.15, 0.05) * band(-9, 0.845), '#6a9a6a', bv=0.02, gl=0.3, sh=0.2)
    cv.over('#4a7a5a', lines([((0.60 + 0.03 * k, 0.84), (0.62 + 0.03 * k, 0.80)) for k in range(8)], mw(0.006, 0.0025)) * 0.8)
    wheel(cv, 0.64, 0.92, 0.04, col='#5a3a22', spokes=8)
    wheel(cv, 0.80, 0.92, 0.04, col='#5a3a22', spokes=8)


@building('industrial', 'desert', tod='day', ground='#c8a46a')
def hz_carnauba_wax_works(cv):
    house(cv, 0.36, 0.62, 0.64, 0.24, wall='#e0d4b8', roof='gable', roofc='#9a5a3a', rh=0.10, windows='rows', door=True)
    S(cv, union(ell(0.86, 0.66, 0.12, 0.08) * band(-9, 0.66)), '#b8a878', bv=0.02, gl=0.2, sh=0.3)       # dried palm leaves
    for k in range(5):
        palm_fan(cv, 0.80 + 0.03 * k, 0.62, 0.05, '#c8c090', 200, 340, 7)
    S(cv, rect(0.06, 0.76, 0.70, 0.86), '#7a5030', bv=0.01, sh=0.4)                  # wooden moulds of cooling wax
    for x in np.arange(0.08, 0.68, 0.10):
        D(cv, rect(x, 0.775, x + 0.08, 0.845), vgrad('#fff4b0', '#d8b040', 0.775, 0.845), depth=-0.6)
    for x in (0.80, 0.92):
        sack(cv, x, 0.96, 0.16, '#a8a8a0')
    S(cv, rect(0.20, 0.86, 0.32, 0.94), '#f0d870', bv=0.01, gl=0.6, sh=0.4)


@building('industrial', 'town', tod='dusk')
def hz_gas_mantle_works(cv):
    house(cv, 0.40, 0.76, 0.76, 0.36, wall=BRICK, roof='sawtooth', roofc='#5a5a62', windows='arched', lit=True, courses='brick', door=False)
    S(cv, rect(0.04, 0.80, 0.56, 0.84), '#7a5030', bv=0.006, sh=0.35)                # bench with jars of pale powder and dark sand
    for (x, col) in ((0.12, '#f4f0e0'), (0.24, '#f0e8d0'), (0.38, '#3a2a1e'), (0.50, '#2a2018')):
        S(cv, rrect(x - 0.04, 0.70, x + 0.04, 0.80, 0.015), vgrad('#e8f0f4', '#b8c8d0', 0.7, 0.8), bv=0.012, gl=0.9, sh=0.3)
        D(cv, rect(x - 0.03, 0.74, x + 0.03, 0.795), col)
    S(cv, rect(0.775, 0.30, 0.795, 0.96), '#2a2a2e', bv=0.004, gl=0.4, sh=0.35)      # the brass street lamp
    S(cv, poly([(0.72, 0.30), (0.85, 0.30), (0.82, 0.14), (0.75, 0.14)]), '#c8a040', bv=0.006, gl=0.6, sh=0.3)
    S(cv, poly([(0.73, 0.14), (0.84, 0.14), (0.785, 0.08)]), '#8a6a2a', bv=0.006, gl=0.5, sh=0.2)
    D(cv, poly([(0.735, 0.28), (0.835, 0.28), (0.81, 0.155), (0.76, 0.155)]), '#fff4c8')        # lit glass panes
    cv.glow(ell(0.785, 0.22, 0.05, 0.06), '#fff8e0', 0.08, 1.0)
    S(cv, ell(0.785, 0.22, 0.026, 0.04), '#ffffff', bv=0.01, gl=0.9, sh=0, ol=0.2)     # the glowing white mantle
    cv.add('#fff0c0', blur(ell(0.785, 0.22, 0.28, 0.28), 0.06) * 0.45)


# ===================================================================================== the 14 font signs (glyphs)
from glyphs_r8 import Canvas as GCanvas, CLEAR, F as GF          # noqa: E402  (the shared glyph kit of rounds 7-9)
from PIL import Image, ImageDraw, ImageFilter                     # noqa: E402

HZ = os.path.dirname(HERE)
MODR = os.path.dirname(HZ)
GOUT = os.path.join(HERE, 'out', 'r11_wm')
FONTS = os.path.join(MODR, 'Assets', 'res', 'Fonts')
PRODG = os.path.join(HERE, 'prod', 'glyph')


def g_edge(c, m, col, w=0.6, alpha=255):
    c.flat(c.SUB(c.grow(m, w), m), col, alpha)


def g_lit(c, m, col, dx, dy, alpha=230):
    sh = Image.new('L', m.size, 0)
    sh.paste(m, (int(round(dx * GF)), int(round(dy * GF))))
    c.flat(c.SUB(m, sh), col, alpha)


def g_lens(c, cx, cy, L, W, ang, p=0.85, n=30):
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    top, bot = [], []
    for i in range(n + 1):
        t = -1 + 2.0 * i / n
        w = (1 - abs(t) ** 2) ** p * W / 2
        x = t * L / 2
        top.append((cx + x * ca - w * sa, cy + x * sa + w * ca))
        bot.append((cx + x * ca + w * sa, cy + x * sa - w * ca))
    return c.poly(top + bot[::-1])


def g_cedar(c):
    """Cedar: a dark green cedar of Lebanon with flat, layered branches like shelves, on a brown trunk."""
    s = c.small
    trunk = c.OR(c.poly([(8.7, 19.6), (9.3, 6.0), (10.7, 6.0), (11.4, 19.6)]),
                 c.OR(c.stroke([(10, 13.0), (5.0, 9.6)], 1.0), c.stroke([(10, 10.0), (15.4, 6.6)], 1.0)))
    g_edge(c, trunk, (40, 22, 10), 0.6)
    c.grad(trunk, (190, 130, 80), (130, 80, 42), (70, 40, 18))
    tiers = ((4.0, 7.6, 2.2, 1.2), (8.6, 8.4, 2.2, -1.0), (13.2, 8.8, 2.3, 0.6)) if not s else \
            ((4.4, 7.8, 2.8, 1.0), (9.6, 8.6, 2.8, -0.8), (14.4, 8.8, 2.8, 0.5))
    for (y, w, t, dx) in tiers:
        cx = 10 + dx
        m = c.blob([(cx - w, y + t * 0.35), (cx - w * 0.55, y - t * 0.45), (cx, y - t * 0.55), (cx + w * 0.6, y - t * 0.45),
                    (cx + w, y + t * 0.3), (cx + w * 0.3, y + t * 0.5), (cx - w * 0.3, y + t * 0.5)], 8)
        g_edge(c, m, (6, 28, 12), 0.6)
        c.grad(m, (120, 200, 110), (40, 120, 56), (12, 56, 26), light=(-0.2, -0.98))
        g_lit(c, m, (170, 236, 150), 0, 0.9 if not s else 1.1, 200)


def g_bitumen(c):
    """Bitumen: a black glossy blob (a pool) with a single fat bubble on top; light catches its rim."""
    s = c.small
    pool = c.blob([(1.2, 15.4), (3.6, 11.6), (8.0, 10.6), (13.0, 10.8), (17.6, 12.4), (19.0, 15.6), (15.4, 18.6), (9.0, 19.0), (3.0, 18.2)], 8)
    bub = c.ell(10.2, 8.6, 4.6 if not s else 5.0, 4.4 if not s else 4.8)
    allm = c.OR(pool, bub)
    g_edge(c, allm, (150, 118, 72), 0.6)
    c.grad(allm, (96, 88, 82), (26, 22, 22), (4, 4, 6), mode='rad', focus=(8.0, 7.0))
    g_lit(c, allm, (238, 214, 168), 0.9, 0.9, 220)
    c.flat(c.AND(c.ring(10.2, 8.6, 2.6, 3.4 if not s else 3.7), c.poly([(4, 2), (10, 2), (10, 9), (4, 9)])), (255, 250, 240), 235)
    c.dot(8.6, 6.6, 0.9 if not s else 1.0, (255, 255, 255))
    if not s:
        c.flat(c.ell(5.0, 14.6, 2.6, 0.7, -12), (210, 200, 190), 170)


def g_cardamom(c):
    """Cardamom: three small pale green pods fanned out like a hand from one stem."""
    s = c.small
    pods = ((-32, 6.6), (32, 6.6), (0, 7.4))
    for (a, r) in pods:
        cx = 10 + r * math.sin(math.radians(a))
        cy = 17.4 - r * math.cos(math.radians(a))
        m = g_lens(c, cx, cy, 9.6 if not s else 10.0, 4.6 if not s else 5.4, a - 90, p=0.6)
        g_edge(c, m, (30, 66, 18), 0.6)
        c.grad(m, (236, 252, 200), (162, 214, 112), (78, 132, 46))
        if not s:
            c.line([(cx - 3.4 * math.sin(math.radians(a)), cy + 3.4 * math.cos(math.radians(a))),
                    (cx + 3.4 * math.sin(math.radians(a)), cy - 3.4 * math.cos(math.radians(a)))], 0.5, (96, 150, 60), 200, smooth=False)
    st = c.stroke([(10, 16.8), (10, 19.6)], 1.4)
    c.flat(st, (96, 130, 50))


def g_shea(c):
    """Shea: a round brown shea nut beside a lump of ivory butter."""
    s = c.small
    nut = c.ell(7.0, 9.6, 6.0 if not s else 6.4, 6.6 if not s else 7.0)
    g_edge(c, nut, (40, 20, 8), 0.6)
    c.grad(nut, (228, 160, 100), (150, 86, 40), (64, 30, 12), mode='rad', focus=(5.0, 6.6))
    c.flat(c.ell(7.6, 12.6, 2.2, 1.6), (232, 206, 164), 230)
    but = c.blob([(9.4, 18.6), (10.0, 13.6), (12.6, 11.4), (16.0, 11.6), (18.8, 14.4), (19.2, 18.8)], 8)
    g_edge(c, but, (110, 92, 54), 0.6)
    c.grad(but, (255, 254, 244), (240, 228, 188), (176, 156, 110))
    if not s:
        c.line([(12.4, 14.6), (15.4, 13.6), (17.6, 15.4)], 0.6, (196, 176, 130), 220)


def g_alfalfa(c):
    """Alfalfa: a sprig of three rounded green leaves on a stem, a small purple flower head above them."""
    s = c.small
    c.line([(10, 19.6), (10, 6.0)], 1.2 if not s else 1.4, (70, 130, 40))
    fl = c.ell(10, 3.8, 2.6 if not s else 3.0, 3.4 if not s else 3.6)
    g_edge(c, fl, (60, 20, 90), 0.6)
    c.grad(fl, (230, 180, 255), (156, 86, 220), (80, 30, 130), mode='rad')
    if not s:
        for (x, y) in ((9.0, 2.6), (11.0, 3.4), (9.6, 5.0)):
            c.dot(x, y, 0.55, (250, 220, 255), 220)
    for (x, y, a) in ((5.0, 12.4, 25), (15.0, 12.4, -25), (10.0, 9.8 if not s else 10.0, 0)):
        if a == 0:
            continue
        m = c.ell(x, y, 3.8 if not s else 4.1, 3.0 if not s else 3.4, a)
        g_edge(c, m, (20, 70, 20), 0.6)
        c.grad(m, (180, 246, 130), (80, 172, 60), (26, 96, 30))
    m = c.ell(10, 13.6, 3.0 if not s else 3.4, 3.6 if not s else 3.9)
    g_edge(c, m, (20, 70, 20), 0.6)
    c.grad(m, (180, 246, 130), (80, 172, 60), (26, 96, 30))
    if not s:
        c.line([(10, 11.0), (10, 16.0)], 0.5, (40, 110, 36), 200, smooth=False)


def g_cowrie(c):
    """Cowrie: a small cream cowrie shell seen from below, its toothed slit down the middle."""
    s = c.small
    # an egg-shaped shell, broad end up, standing a little tilted: glossy yellow-cream with an orange ring on the back,
    # and the long aperture with its white teeth running down the middle
    c.rotate(10, 10, 18)
    sh = c.blob([(10, 0.6), (15.2, 3.6), (16.6, 9.6), (15.0, 16.4), (10, 19.4), (5.0, 16.4), (3.4, 9.6), (4.8, 3.6)], 8)
    c.rotate(0, 0, 0)
    g_edge(c, sh, (96, 64, 20), 0.6)
    c.grad(sh, (255, 254, 236), (248, 222, 140), (176, 128, 50), mode='rad', focus=(7.6, 5.4))
    c.rotate(10, 10, 18)
    c.flat(c.ring(10, 8.6, 4.2, 5.2 if not s else 5.6, 1.25), (226, 140, 40), 200)
    gap = c.poly([(8.6, 2.6), (11.4, 2.6), (11.0, 18.0), (9.0, 18.0)]) if not s else c.poly([(8.4, 2.4), (11.6, 2.4), (11.2, 18.4), (8.8, 18.4)])
    c.rotate(0, 0, 0)
    c.flat(gap, (70, 40, 16))
    c.rotate(10, 10, 18)
    for y in (np.arange(4.0, 17.2, 2.0) if not s else np.arange(4.4, 17.0, 3.0)):
        for k in (-1, 1):
            c.line([(10 + k * 1.6, y), (10 + k * 0.35, y + 0.3)], 0.75 if not s else 1.0, (255, 252, 236), 255, smooth=False)
    c.rotate(0, 0, 0)
    c.dot(6.4, 5.2, 1.0 if not s else 1.1, (255, 255, 255), 230)


def g_herring(c):
    """Herring: a slim silver fish with a blue-green back, swimming up to the right."""
    s = c.small
    c.rotate(10, 10, -32)
    body = c.blob([(17.8, 10.2), (15.8, 8.0), (11.0, 7.1), (5.6, 8.4), (2.8, 9.9), (5.6, 11.4), (11.0, 12.6), (15.8, 12.0)], 8) if not s else \
        c.blob([(18.0, 10.2), (15.8, 7.6), (11.0, 6.6), (5.6, 8.0), (2.8, 9.9), (5.6, 11.8), (11.0, 13.0), (15.8, 12.4)], 8)
    tail = c.poly([(3.8, 9.9), (0.4, 6.6), (1.6, 9.9), (0.4, 13.2)])
    back = c.poly([(0, 0), (20, 0), (20, 9.4), (0, 9.4)])
    c.rotate(0, 0, 0)
    allm = c.OR(body, tail)
    g_edge(c, allm, (14, 40, 52), 0.6)
    c.grad(allm, (255, 255, 255), (206, 220, 232), (120, 136, 156), light=(0.3, 0.95))
    c.grad(c.AND(allm, back), (120, 220, 210), (34, 130, 140), (10, 66, 80))
    c.rotate(10, 10, -32)
    if not s:
        c.line([(14.4, 8.4), (13.8, 10.0), (14.4, 11.6)], 0.5, (90, 110, 130), 220)
    c.rotate(0, 0, 0)
    ex, ey = 10 + (16.2 - 10) * math.cos(math.radians(-32)) - (9.4 - 10) * math.sin(math.radians(-32)), \
        10 + (16.2 - 10) * math.sin(math.radians(-32)) + (9.4 - 10) * math.cos(math.radians(-32))
    c.dot(ex, ey, 0.75 if not s else 0.8, (10, 14, 20))


def g_tamarind(c):
    """Tamarind: a curved brown bean pod, its shell cracked open at the end to show sticky brown pulp."""
    s = c.small
    pts = [(2.4, 6.2), (5.6, 11.6), (10.0, 14.8), (14.4, 15.0), (17.6, 12.2)]
    pod = c.OR(c.stroke(pts, 5.0 if not s else 5.6), c.ell(17.4, 12.0, 2.6 if not s else 3.0))
    if not s:
        for (x, y) in ((5.0, 10.6), (9.4, 14.4)):
            pod = c.SUB(pod, c.ell(x + 1.8, y + 2.8, 1.0, 0.8))
    g_edge(c, pod, (52, 30, 10), 0.6)
    c.grad(pod, (236, 196, 136), (176, 124, 66), (98, 60, 26))
    if not s:
        c.flat(c.AND(pod, c.stroke([(3.0, 6.8), (5.8, 11.0), (10.0, 13.8), (13.4, 14.0)], 0.8)), (246, 216, 160), 160)
    pulp = c.blob([(12.8, 12.8), (15.2, 10.4), (18.4, 9.8), (19.6, 12.4), (18.0, 15.6), (14.4, 16.4)], 8)
    c.grad(pulp, (176, 92, 52), (110, 48, 22), (52, 20, 8), mode='rad', focus=(16.0, 11.4))
    crack = c.SUB(c.grow(pulp, 0.6), pulp)
    c.flat(c.AND(crack, pod), (250, 226, 180), 230)
    c.dot(16.4, 11.6, 0.8 if not s else 0.9, (255, 220, 190), 230)


def g_lignum_vitae(c):
    """Lignum vitae: the end of a log, dark olive-brown heartwood with tight growth rings, a pale sapwood band and a
    radial crack, inside its bark."""
    s = c.small
    r = 8.6 if not s else 9.0
    rnd = random.Random(5)
    pts = []
    for i in range(28):                                       # rough, furrowed bark outline
        a = 2 * math.pi * i / 28
        rr = r + (0.9 if i % 2 else 0.0) + rnd.uniform(-0.2, 0.2)
        pts.append((10 + rr * math.cos(a), 10 + rr * math.sin(a)))
    bark = c.poly(pts)
    g_edge(c, bark, (30, 22, 12), 0.5)
    c.grad(bark, (150, 120, 90), (96, 74, 52), (44, 32, 20), mode='rad')
    sap = c.ell(10, 10, r - (0.6 if not s else 0.7))
    c.grad(sap, (226, 212, 150), (196, 176, 110), (150, 128, 70), mode='rad')
    heart = c.ell(10, 10, r - (1.6 if not s else 2.0))
    c.grad(heart, (120, 120, 60), (70, 72, 34), (34, 36, 14), mode='rad', focus=(8.0, 7.6))
    for rr in ((1.4, 2.6, 3.8, 5.0, 6.0) if not s else (2.0, 3.8, 5.4)):
        c.flat(c.ring(10, 10, rr, rr + (0.45 if not s else 0.7)), (150, 150, 84), 190)
    c.dot(10, 10, 0.7, (30, 26, 12))
    crack = c.poly([(10.2, 9.8), (17.4, 6.2), (17.6, 7.6)])
    c.flat(crack, (20, 16, 8), 240)


def g_trepang(c):
    """Trepang: a plump dark sea cucumber with small pale knobs along its back."""
    s = c.small
    # a long, curved, slug-like body with conical warts standing out of its back and a fringe of tentacles at the mouth
    path = [(3.6, 13.2), (7.0, 12.2), (11.0, 12.0), (14.6, 12.4), (17.0, 13.6)]
    body = c.stroke(path, 7.0 if not s else 7.6)
    warts = c.blank()
    wl = [(5.4, 9.4), (8.4, 8.6), (11.4, 8.4), (14.4, 8.8), (16.8, 10.2)] if not s else [(5.6, 9.2), (9.6, 8.2), (13.4, 8.4), (16.8, 9.8)]
    for (x, y) in wl:
        warts = c.OR(warts, c.poly([(x - 1.3, y + 1.9), (x, y - 1.0), (x + 1.3, y + 1.9)]))
    tent = c.blank()
    for a in (150, 185, 220):
        tent = c.OR(tent, c.stroke([(2.4, 13.4), (2.4 + 2.2 * math.cos(math.radians(a)), 13.4 + 2.2 * math.sin(math.radians(a)))], 0.9 if not s else 1.2))
    allm = c.OR(c.OR(body, warts), tent)
    g_edge(c, allm, (226, 196, 150), 0.5)
    c.grad(allm, (130, 104, 66), (70, 52, 30), (26, 18, 10), light=(-0.3, -0.95))
    for (x, y) in wl:
        c.dot(x, y - 0.4, 0.6 if not s else 0.75, (240, 206, 150))
    c.flat(tent, (196, 160, 110), 230)


def g_eider(c):
    """Eider: a black-and-white male eider duck swimming (white back and breast, black flanks and cap)."""
    s = c.small
    body = c.blob([(2.6, 12.4), (5.4, 9.6), (11.0, 9.0), (16.2, 9.8), (19.4, 8.2), (18.8, 12.4), (15.4, 15.4), (6.4, 15.6)], 8)
    head = c.OR(c.ell(5.2, 6.0, 3.2 if not s else 3.5, 2.9 if not s else 3.2), c.stroke([(5.0, 8.0), (6.2, 10.6)], 3.6))
    bill = c.poly([(2.6, 5.4), (0.2, 7.8), (2.8, 7.6)])
    allm = c.OR(c.OR(body, head), bill)
    g_edge(c, allm, (20, 24, 30), 0.6)
    c.grad(c.OR(body, head), (255, 255, 255), (232, 232, 226), (150, 152, 150))
    black = c.AND(body, c.poly([(0, 12.0), (20, 10.4), (20, 20), (0, 20)]))
    c.grad(black, (90, 94, 104), (28, 28, 32), (6, 6, 8))
    c.flat(c.AND(body, c.ell(18.6, 10.4, 2.2, 2.6)), (24, 24, 28))
    c.flat(c.AND(head, c.ell(5.6, 3.8, 3.2, 1.6)), (20, 20, 24))
    c.grad(bill, (210, 230, 170), (150, 180, 120), (80, 100, 60))
    if not s:
        c.flat(c.AND(head, c.ell(7.4, 6.8, 1.4, 1.2)), (150, 220, 140), 220)
    c.dot(4.4, 5.6, 0.55 if not s else 0.6, (10, 10, 10))
    wl = c.stroke([(1.0, 16.6), (6.0, 16.0), (12.0, 16.6), (19.0, 16.0)], 1.0 if not s else 1.25)
    c.flat(wl, (90, 170, 230))


def g_sisal(c):
    """Sisal: a rosette of stiff grey-green sword-shaped leaves."""
    s = c.small
    n = 9 if not s else 7
    order = sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2.0))
    for i in order:
        a = math.radians(-172 + 164 * i / (n - 1))
        L = (8.6 if not s else 9.0) + (1.2 if abs(i - (n - 1) / 2.0) < 2 else 0.0)
        bx, by = 10, 18.4
        tip = (bx + math.cos(a) * L * 1.05, by + math.sin(a) * L * 1.7 * 0.62)
        w = 2.6 if not s else 3.2
        nx, ny = -math.sin(a), math.cos(a)
        m = c.poly([(bx + nx * w / 2, by + ny * w / 2), tip, (bx - nx * w / 2, by - ny * w / 2)])
        g_edge(c, m, (20, 44, 30), 0.55)
        front = abs(i - (n - 1) / 2.0) < 1.5
        c.grad(m, (220, 250, 220) if front else (184, 222, 190), (136, 182, 146), (60, 100, 70))
    c.flat(c.ell(10, 18.6, 3.0, 1.2), (90, 120, 90))


def g_carnauba(c):
    """Carnauba: a fan-shaped palm leaf on its stalk, with a pale yellow drop of wax."""
    s = c.small
    cx, cy, R = 8.6, 12.0, (8.4 if not s else 8.8)
    c.line([(cx, cy), (5.0, 19.6)], 1.2 if not s else 1.4, (90, 120, 50))
    segs = 9 if not s else 7
    fan = c.blank()
    for i in range(segs):
        a = math.radians(196 + (344 - 196) * i / (segs - 1))
        fan = c.OR(fan, g_lens(c, cx + math.cos(a) * R * 0.5, cy + math.sin(a) * R * 0.5, R * 1.02, R * (0.30 if not s else 0.36), math.degrees(a), p=0.7))
    g_edge(c, fan, (16, 54, 20), 0.6)
    c.grad(fan, (170, 236, 120), (70, 160, 60), (22, 84, 28), mode='rad', focus=(6.0, 6.0), spread=1.1)
    if not s:
        for i in range(segs):
            a = math.radians(196 + (344 - 196) * i / (segs - 1))
            c.line([(cx, cy), (cx + math.cos(a) * R * 0.85, cy + math.sin(a) * R * 0.85)], 0.45, (30, 100, 36), 200, smooth=False)
    drop = c.OR(c.ell(16.0, 15.6, 3.0 if not s else 3.3), c.poly([(13.6, 14.0), (16.0, 9.4), (18.4, 14.0)]))
    g_edge(c, drop, (120, 90, 10), 0.6)
    c.grad(drop, (255, 252, 210), (246, 222, 110), (186, 146, 36), mode='rad', focus=(15.0, 14.0))
    c.dot(15.0, 14.6, 0.75 if not s else 0.85, (255, 255, 255))


def g_monazite(c):
    """Monazite: a small heap of dark golden sand grains, a white spark above it."""
    s = c.small
    heap = c.blob([(0.8, 18.8), (3.2, 14.6), (7.4, 10.6), (10.0, 9.4), (13.2, 11.2), (17.0, 14.8), (19.4, 18.8), (10.0, 19.6)], 8)
    g_edge(c, heap, (40, 26, 8), 0.6)
    c.grad(heap, (236, 190, 96), (160, 108, 40), (64, 40, 14), light=(-0.4, -0.92))
    rnd = random.Random(11)
    for _ in range(26 if not s else 12):
        x, y = rnd.uniform(2.5, 17.5), rnd.uniform(11.5, 18.6)
        if abs(x - 10) > (y - 9.4) * 1.05:
            continue
        c.dot(x, y, 0.55 if not s else 0.7, (34, 24, 14) if rnd.random() < 0.5 else (255, 214, 110), 235)
    sp = c.star(15.6, 4.4, 4.2 if not s else 4.4, 0.24, 4, rot=-90)
    glow = sp.filter(ImageFilter.GaussianBlur(GF * 0.8))
    c.flat(glow, (255, 240, 180), 200)
    g_edge(c, sp, (90, 70, 20), 0.4, 200)
    c.flat(sp, (255, 255, 255))


def _glyph_table():
    """(id, bonus Type, FontButtonIndex, function): the indexes are READ from staging/WM/glyphs_WM.tsv at run time
    (the batch's reviewer owns them; 2026-11-28 they moved from -75..-62 to -68..-55, the old cells hold live signs)."""
    import csv
    fns = {'CEDAR': g_cedar, 'BITUMEN': g_bitumen, 'CARDAMOM': g_cardamom, 'SHEA': g_shea, 'ALFALFA': g_alfalfa,
           'COWRIE': g_cowrie, 'HERRING': g_herring, 'TAMARIND': g_tamarind, 'LIGNUM_VITAE': g_lignum_vitae,
           'TREPANG': g_trepang, 'EIDER': g_eider, 'SISAL': g_sisal, 'CARNAUBA': g_carnauba, 'MONAZITE': g_monazite}
    out = []
    with open(os.path.join(HZ, 'staging', 'WM', 'glyphs_WM.tsv'), encoding='utf-8') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            key = r['bonus'][len('BONUS_HZ_'):]
            out.append(('hz_glyph_' + key.lower(), r['bonus'], int(r['font_index']), fns[key]))
    assert len(out) == 14 and len({o[2] for o in out}) == 14, 'glyphs_WM.tsv: expected 14 distinct indexes'
    return out


GLYPHS = _glyph_table()
FIX = {}          # hand corrections after the drawing: FIX[(id, size)] = {(x, y): (r, g, b, a) or None}
CELLS = [{'id': g, 'bonus': b, 'index': i, 'row': 17 + i // 25, 'col': i % 25, 'png20': g + '.png', 'png16': g + '_16.png'}
         for g, b, i, _ in GLYPHS]


def draw(gid, size):
    fn = dict((g[0], g[3]) for g in GLYPHS)[gid]
    c = GCanvas(size)
    fn(c)
    im = c.result()
    px = im.load()
    for (x, y), v in FIX.get((gid, size), {}).items():
        px[x, y] = CLEAR if v is None else v
    return im


def write_all(dest=None):
    dest = dest or os.path.join(GOUT, 'glyph')
    os.makedirs(dest, exist_ok=True)
    new = {}
    for cell in CELLS:
        for size in (20, 16):
            im = draw(cell['id'], size)
            new[(cell['id'], size)] = im
            im.save(os.path.join(dest, cell['png20'] if size == 20 else cell['png16']))
    return new


GSPEC = {20: dict(fn='GameFont.tga', pitch=21, y0=72), 16: dict(fn='GameFont_75.tga', pitch=17, y0=56)}
GBGS = [(43, 31, 22), (8, 8, 10), (226, 208, 166)]
G_LIVE = [10, 15, 19, 40, 59, 60, 56, 55, 72, 36, 22, 171, 192, 228, 38, 141, 187, 232, 109, 35, 6, 28, 61, 94, 115, 123, 168, 184, 223, 227]
R7 = ['ginseng', 'sandalwood', 'cinchona', 'camphor', 'cork_oak', 'yerba_mate', 'betel', 'lapis_lazuli', 'opals', 'nitre',
      'guano', 'malachite', 'alabaster', 'mica', 'oysters', 'red_coral', 'sturgeon']


def glyph_sheet(new):
    """Rows per size: live bonus signs | round 7's 17 | the new 14, on dark brown, black and parchment; the block at
    real size, then x4; then per resource its 64 px icon beside the sign x5 on dark and light."""
    def row(cells, size, bg, gap=4):
        w = gap + sum((size + gap) if g is not None else size for g in cells)
        out = Image.new('RGBA', (w, size + 2 * gap), bg + (255,))
        x = gap
        for g in cells:
            if g is None:
                x += size
                continue
            out.alpha_composite(g, (x, gap))
            x += size + gap
        return out
    rows = []
    for size in (20, 16):
        sp = GSPEC[size]
        tex_ = Image.open(os.path.join(FONTS, sp['fn'])).convert('RGBA')
        live = [tex_.crop((i % 25 * sp['pitch'], sp['y0'] + (17 + i // 25) * sp['pitch'], i % 25 * sp['pitch'] + size,
                           sp['y0'] + (17 + i // 25) * sp['pitch'] + size)) for i in G_LIVE]
        r7 = []
        for n in R7:
            p = os.path.join(PRODG, 'hz_glyph_%s%s.png' % (n, '' if size == 20 else '_16'))
            if os.path.isfile(p):
                r7.append(Image.open(p).convert('RGBA'))
        seq = live + [None] + r7 + [None] + [new[(g[0], size)] for g in GLYPHS]
        for bg in GBGS:
            rows.append(row(seq, size, bg))
    W = max(r.size[0] for r in rows)
    H = sum(r.size[1] for r in rows)
    block = Image.new('RGBA', (W, H), (128, 128, 128, 255))
    y = 0
    for r in rows:
        block.paste(r, (0, y))
        y += r.size[1]
    newonly = []
    for size in (20, 16):
        for bg in (GBGS[0], GBGS[2]):
            newonly.append(row([new[(g[0], size)] for g in GLYPHS], size, bg, 3).resize(
                ((3 + 14 * (size + 3)) * 4, (size + 6) * 4), Image.NEAREST))
    tiles = []
    for gid, bonus_, idx, _ in GLYPHS:
        name = gid[len('hz_glyph_'):]
        t = Image.new('RGBA', (64 + 8 + 4 * (20 * 5 + 6), 104), (60, 60, 64, 255))
        ip = os.path.join(GOUT, 'icon', 'hz_bonus_%s.png' % name)
        if os.path.isfile(ip):
            t.alpha_composite(Image.open(ip).convert('RGBA'), (4, 4))
        x = 72
        for (sz, z) in ((20, 5), (16, 6)):
            for bg in (GBGS[0], GBGS[2]):
                b = Image.new('RGBA', (sz, sz), bg + (255,))
                b.alpha_composite(new[(gid, sz)])
                t.alpha_composite(b.resize((sz * z, sz * z), Image.NEAREST), (x, 4))
                x += sz * z + 2
        ImageDraw.Draw(t).text((4, 72), name[:14], fill=(230, 230, 230, 255))
        tiles.append(t)
    tw, th = tiles[0].size
    grid = Image.new('RGBA', (2 * (tw + 6), 7 * (th + 6)), (40, 40, 44, 255))
    for i, t in enumerate(tiles):
        grid.paste(t, ((i % 2) * (tw + 6), (i // 2) * (th + 6)))
    big = block.resize((W * 3, H * 3), Image.NEAREST)
    WW = max(big.size[0], grid.size[0], max(n.size[0] for n in newonly))
    HH = H + 8 + big.size[1] + 8 + sum(n.size[1] + 4 for n in newonly) + 8 + grid.size[1]
    out = Image.new('RGB', (WW, HH), (90, 90, 96))
    y = 0
    out.paste(block.convert('RGB'), (0, y))
    y += H + 8
    out.paste(big.convert('RGB'), (0, y))
    y += big.size[1] + 8
    for n in newonly:
        out.paste(n.convert('RGB'), (0, y))
        y += n.size[1] + 4
    y += 8
    out.paste(grid.convert('RGB'), (0, y))
    p = os.path.join(GOUT, 'r11_wm_glyphs.png')
    out.save(p)
    return p


def glyph_check(new):
    """Every sign: nothing outside its cell (by construction 20 / 16 px), not empty, and the target cells empty today."""
    lines_ = []
    for size in (20, 16):
        sp = GSPEC[size]
        tex_ = Image.open(os.path.join(FONTS, sp['fn'])).convert('RGBA')
        for cell in CELLS:
            im = new[(cell['id'], size)]
            assert im.size == (size, size)
            cover = sum(1 for v in im.getdata() if v[3] > 0)
            box = (cell['col'] * sp['pitch'], sp['y0'] + cell['row'] * sp['pitch'])
            busy = any(v[3] != 0 for v in tex_.crop(box + (box[0] + size, box[1] + size)).getdata())
            if cover < size * size * 0.2 or busy:
                lines_.append('%s %d px: %d pixels drawn%s' % (cell['id'], size, cover, ', TARGET CELL NOT EMPTY' if busy else ''))
    cells = ', '.join('%d (row %d col %d)' % (c['index'], c['row'], c['col']) for c in (CELLS[0], CELLS[-1]))
    return lines_ or ['all 28 signs drawn, every target cell empty in both textures (%s ... )' % cells.replace(', ', ' to ', 1)]


def glyph_proof(new):
    """Place the 14 signs into copies of BOTH installed font textures IN MEMORY (nothing is written to the game),
    report every target cell that is not empty today, and save a x3 picture of rows 13-15 with the signs placed:
    art/out/r11_wm/r11_wm_glyphs_cells_proof.png. Returns (ok, lines)."""
    parts, lines_, bad = [], [], 0
    for size in (20, 16):
        sp = GSPEC[size]
        tex_ = Image.open(os.path.join(FONTS, sp['fn'])).convert('RGBA')
        pat = tex_.copy()
        for cell in CELLS:
            x0, y0 = cell['col'] * sp['pitch'], sp['y0'] + cell['row'] * sp['pitch']
            occ = sum(1 for v in tex_.crop((x0, y0, x0 + size, y0 + size)).getdata() if v[3] != 0)
            if occ:
                bad += 1
                lines_.append('%s index %d (row %d col %d): target cell OCCUPIED (%d pixels)' % (sp['fn'], cell['index'], cell['row'], cell['col'], occ))
            pat.paste(Image.new('RGBA', (size, size), (0, 0, 0, 0)), (x0, y0))
            pat.paste(new[(cell['id'], size)], (x0, y0))
        top, bot = sp['y0'] + 13 * sp['pitch'], sp['y0'] + 16 * sp['pitch']
        crop = pat.crop((0, top, 25 * sp['pitch'], bot))
        for bg in (GBGS[0], GBGS[2]):
            b = Image.new('RGBA', crop.size, bg + (255,))
            b.alpha_composite(crop)
            parts.append(b.resize((crop.size[0] * 3, crop.size[1] * 3), Image.NEAREST).convert('RGB'))
    W = max(p.size[0] for p in parts)
    out = Image.new('RGB', (W, sum(p.size[1] + 6 for p in parts)), (255, 0, 255))
    y = 0
    for p in parts:
        out.paste(p, (0, y))
        y += p.size[1] + 6
    path = os.path.join(GOUT, 'r11_wm_glyphs_cells_proof.png')
    out.save(path)
    lines_.append(path)
    lines_.append('PROOF %s: %d signs x 2 sizes placed in memory at indexes %d..%d (row %d, columns %d-%d), %d target cells occupied'
                  % ('CLEAN' if not bad else 'FAILED', len(CELLS), CELLS[0]['index'], CELLS[-1]['index'], CELLS[0]['row'],
                     CELLS[0]['col'], CELLS[-1]['col'], bad))
    return bad == 0, lines_


if __name__ == '__main__':
    if '--glyphs' in sys.argv:
        new = write_all()                                  # review copies -> art/out/r11_wm/glyph
        print(glyph_sheet(new))
        for l_ in glyph_check(new):
            print(l_)
        if '--proof' in sys.argv:
            ok, ls = glyph_proof(new)
            for l_ in ls:
                print(l_)
            if ok:
                write_all(PRODG)                           # the font tool's folder, only after a clean proof
                print('wrote %d files to %s' % (2 * len(CELLS), PRODG))
            else:
                print('NOT written to %s (proof failed)' % PRODG)
    else:
        run('icons_r11_wm', ICONS, 'r11_wm', procs=4)
