"""Horizons round 8 "Crescendo" - painter r8-art-threads-e: four technology threads from early history to the far
future.

    CN  the Mind   (memory arts, psychiatry, neurology ... machine ethics)     9 emblems, 19 buildings (7 wonders)
    CB  the Brush  (figurines, fresco, landscape ... generative art)           7 emblems, 14 buildings (5 wonders)
    CW  the Wheel  (sledges, turnpikes, tramways ... pressurized rovers)       7 emblems, 14 buildings (5 wonders)
    CD  the Seal   (census, chancery, embassies ... interplanetary federalism) 8 emblems, 16 buildings (6 wonders)

Finishes (ROUND7_ART / ROUND8_ART): a technology is an emblem, fin(cv, 'azure'), on parchment before the Industrial
era and on a graded field after it (space threads on space); ordinary buildings 'bronze' before the Industrial era and
'steel' from it on, space buildings by body (Luna / cislunar 'steel', Mars 'copper'); World Wonders
fin(cv, 'gold', 'gold'), National Wonders (the four capstones and the AI Safety Institute) fin(cv, 'silver', 'silver').
A wonder is ONE scene function: in icon mode it paints the button of its icon brief, in splash mode the 720 x 480
painting of its splash brief.

Every picture is original: shapes, light and colour in code. No text, letters or digits anywhere (house numbers,
name cards, departure boards and queue displays are blank shapes); no present-day national flags (banners and the
children's paper flags are plain pennants); no likeness of a real person.

Render (from HZ\\art; ONE process each, at most two at a time):
    python icons_r8_threads_e.py [ids]                    -> out/png, out/big; sheets out/r8_threads_e_icon_N.png
    PAINT_MODE=splash python icons_r8_threads_e.py [ids]  -> out/splash; sheets out/r8_threads_e_splash_N.png
    python icons_r8_threads_e.py --sheets                 -> only rebuild the sheets from the existing pictures
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
from icons_r2_ev import rects, lines, ells, polys, bez, sag, sparkles, vmask, hmask, rim, person, quad
from icons_r2_ev import head as head2
from icons_r4_qa import body, hd, spoly, sline, ellp, arcpts, rp, cr, sitting
from icons_r4_qz import horse
import kit_scenery as KS

ICONS = {}
SPLASH_IDS = []
ICON = (MODE == 'icon')
SHEET_ICONS, SHEET_SPLASH = 15, 9


def scene(f):
    ICONS[f.__name__] = f
    return f


def wonder(f):
    SPLASH_IDS.append(f.__name__)
    return scene(f)


# ============================================================== helpers
def mw(icon, other):
    """Mode-dependent size: thin things must survive the 6x reduction of an icon."""
    return icon if ICON else other


def S(cv, m, col, bv=0.012, gl=0.25, sh=0.3, ol=0.55, ow=None, depth=1.0, grad=0.18):
    cv.shape(m, col, bevel=bv, depth=depth, gloss=gl, shadow=sh, outline=ol, ow=ow if ow is not None else mw(0.012, 0.005),
             grad=grad)


def D(cv, m, col, bv=0.006, gl=0.2, ol=0.35, depth=1.0, grad=0.18):
    """A detail lying on another shape: no drop shadow, a light outline."""
    cv.shape(m, col, bevel=bv, depth=depth, gloss=gl, shadow=0, outline=ol, ow=mw(0.008, 0.004), grad=grad)


def tex(cv, col, scale=20, k=0.2, octv=3):
    n = noise(cv.rng, scale, octv)
    return np.clip(full3(col) * (1 - k / 2 + k * n)[..., None], 0, 1)


def texg(cv, g, scale=20, k=0.2, octv=3):
    n = noise(cv.rng, scale, octv)
    return np.clip(g * (1 - k / 2 + k * n)[..., None], 0, 1)


def grain_field(cv, col, scale=60.0, vertical=False, k=0.25, warp=6.0):
    n = noise(cv.rng, 3, 3)
    u = XN if vertical else YN
    s = (0.5 + 0.5 * np.sin(u * scale + n * warp)) ** 3
    return np.clip(full3(col) * (1 + k * 0.4 - k * s)[..., None], 0, 1)


def field(cv, inner, outer, cx=0.5, cy=0.42, r=0.85, k=0.12):
    """Calm graded backdrop of a technology emblem from the Industrial era on."""
    cv.fill(rgrad(cx, cy, r, inner, outer, 0.9))
    n = noise(cv.rng, 6, 3)
    cv.img = np.clip(cv.img * (1 - k / 2 + k * n[..., None]), 0, 1)


def edge(m, w):
    """Soft line along the outline of mask m (w = blur width; at least about one output pixel)."""
    e = blur(m, max(w, mw(0.006, 0.0015)))
    return np.clip(1 - np.abs(e - 0.5) * 2.6, 0, 1)


def radial(cx, cy, r):
    """Scalar 0..1 mask falling off linearly from (cx, cy) to radius r."""
    return np.clip(1 - np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2) / r, 0, 1)


def glowdot(cv, x, y, r, col, g=2.5, a=1.0):
    m = ell(x, y, r, soft=1.0)
    cv.glow(m, col, r * g, 0.9 * a)
    cv.add(lighten(col, 0.6), m * a)


def inside(cv, m, fn):
    """Run fn(cv) and keep what it painted only inside mask m."""
    keep = cv.img.copy()
    fn(cv)
    a = np.clip(m, 0, 1)[..., None]
    cv.img = keep * (1 - a) + cv.img * a


def T(cx, cy, ang=0.0, sx=1.0, sy=None):
    """Local (u, v) -> screen: scaled, then rotated ang degrees counter-clockwise about (cx, cy); v points down."""
    sy = sx if sy is None else sy
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    return lambda u, v: (cx + u * sx * ca + v * sy * sa, cy - u * sx * sa + v * sy * ca)


def TP(f, pts):
    return [f(u, v) for (u, v) in pts]


def tube(pts, widths, n=8, soft=0.6):
    """Smooth tube of varying width along a Catmull-Rom curve through pts."""
    P = cr(pts, n)
    wi = np.interp(np.linspace(0, len(widths) - 1, len(P)), np.arange(len(widths)), widths)
    return ells([(x, y, w / 2.0, w / 2.0) for (x, y), w in zip(P, wi)], soft)


def leaf_m(x, y, L, Wd, ang, soft=0.6):
    """Pointed leaf from its base (x, y) toward ang (degrees clockwise from +x)."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    n = 10
    for i in range(n + 1):
        t = i / float(n)
        u, v = L * t, Wd / 2.0 * math.sin(math.pi * t) * (1.0 - 0.3 * t)
        pts.append((x + u * ca - v * sa, y + u * sa + v * ca))
    for i in range(n - 1, 0, -1):
        t = i / float(n)
        u, v = L * t, -Wd / 2.0 * math.sin(math.pi * t) * (1.0 - 0.3 * t)
        pts.append((x + u * ca - v * sa, y + u * sa + v * ca))
    return poly(pts, soft)


def heart_m(cx, cy, s):
    r = s * 0.27
    return union(ell(cx - r * 0.95, cy - r * 0.4, r), ell(cx + r * 0.95, cy - r * 0.4, r),
                 poly([(cx - r * 1.9, cy - r * 0.15), (cx, cy + s * 0.55), (cx + r * 1.9, cy - r * 0.15), (cx, cy - r * 0.6)]))


def hand_m(x, y, s, ang=0.0, flip=1, fl=(0.40, 0.46, 0.43, 0.34), spread=(-9, -3, 3, 10), curl=(0, 0, 0, 0),
           thumb=-50.0, fw=0.13):
    """Open hand seen palm-on: palm centre (x, y), palm width ~0.5 s, fingers up when ang = 0 (ang in degrees
    clockwise). flip = -1 mirrors it. curl[i] (0..1) folds finger i (index first). Returns the mask."""
    def P(u, v):
        return rp((x + flip * u * s, y - v * s), (x, y), ang)
    palm = poly([P(u, v) for (u, v) in cr([(-0.25, -0.20), (-0.26, 0.10), (-0.20, 0.22), (0.20, 0.22), (0.26, 0.12),
                                            (0.24, -0.22), (0.02, -0.34)], 5, True)])
    ms = [palm]
    fx = (-0.17, -0.055, 0.06, 0.175)
    for i in range(4):
        L = fl[i] * (1 - 0.75 * curl[i])
        a = math.radians(spread[i])
        b = (fx[i], 0.15)
        tip = (b[0] + math.sin(a) * L, b[1] + math.cos(a) * L)
        ms.append(line([P(*b), P(*tip)], fw * s))
    a = math.radians(thumb)
    b0 = (-0.20, -0.10)
    b1 = (b0[0] + math.sin(a) * 0.17, b0[1] + math.cos(a) * 0.17)
    b2 = (b1[0] + math.sin(a + 0.5) * 0.16, b1[1] + math.cos(a + 0.5) * 0.16)
    ms.append(line([P(*b0), P(*b1), P(*b2)], fw * s * 1.15))
    return union(*ms)


def man(cv, x, base, s, d, cloth, skin='#d8a07a', legc='#3a3a44', shoe='#2a1e18', arms=None, legs=None, robe=None,
        robec=None, hr=None, sleeve=0.9, sh=0.3, lean=0.0, **hk):
    """Standing person from qa's body() + hd(). Points (u, v): u forward (times d), v up from the feet, in units of s.
    lean > 0 bends the upper body forward. Returns (body dict, head centre, head radius)."""
    P = lambda u, v: (x + d * u * s, base - v * s)
    hip = P(0.0, 0.44)
    neck = P(lean * 0.12, 0.76 - abs(lean) * 0.03)
    head = P(0.015 + lean * 0.17, 0.865 - abs(lean) * 0.05)
    if legs is None:
        legs = ([(-0.03, 0.22), (-0.05, 0.0)], [(0.03, 0.22), (0.05, 0.0)])
    L = tuple(None if l is None else [P(*q) for q in l] for l in legs)
    if arms is None:
        arms = ([(-0.03, 0.58), (-0.02, 0.43)], [(0.03, 0.58), (0.04, 0.43)])
    A = tuple(None if a is None else [P(*q) for q in a] for a in arms)
    rb = [P(*q) for q in robe] if robe else None
    b = body(cv, neck, hip, s, d, arms=A, legs=L, cloth=cloth, skin=skin, legc=legc, shoe=shoe, sleeve=sleeve, robe=rb,
             robec=robec, head=head, sh=sh)
    r = hr or s * 0.09
    hd(cv, head[0], head[1], r, skin, d=d, **hk)
    return b, head, r


def back_view(cv, x, base, s, cloth, hairc='#3a2a1a', skin='#e0b090', wig=False, bald=False, sh=0.25, collar=None):
    """Shoulders and head of a person seen from behind (seated in a row, or behind a desk). base = bottom of the
    shoulders. Returns (head x, head y, head r)."""
    hr = s * 0.13
    tor = union(rrect(x - s * 0.25, base - s * 0.40, x + s * 0.25, base + s * 0.05, s * 0.12), ell(x, base - s * 0.38, s * 0.2, s * 0.07))
    S(cv, tor, cloth, bv=s * 0.08, gl=0.15, sh=sh, ow=mw(0.008, 0.004))
    if collar:
        D(cv, ell(x, base - s * 0.42, s * 0.09, s * 0.035), collar, bv=0.003)
    hx, hy = x, base - s * 0.56
    S(cv, union(ell(hx, hy, hr, hr * 1.08), ell(hx - hr, hy + hr * 0.1, hr * 0.22, hr * 0.3), ell(hx + hr, hy + hr * 0.1, hr * 0.22, hr * 0.3)),
      skin, bv=hr * 0.4, gl=0.2, sh=0.15, ow=mw(0.008, 0.004))
    if bald:
        hm = ell(hx, hy + hr * 0.45, hr * 1.02, hr * 0.5)
    else:
        hm = ell(hx, hy - hr * 0.06, hr * 1.04, hr * 1.04) * band(-1, hy + hr * (0.55 if not wig else 0.9))
    if wig:
        hm = union(hm, ell(hx - hr * 0.9, hy + hr * 0.35, hr * 0.32, hr * 0.26), ell(hx + hr * 0.9, hy + hr * 0.35, hr * 0.32, hr * 0.26))
    D(cv, hm, hairc, bv=hr * 0.35, gl=0.3)
    if wig:
        D(cv, ell(hx, hy + hr * 1.05, hr * 0.28, hr * 0.18), '#1a1a1a', bv=hr * 0.1)
    return hx, hy, hr


def brimhat(cv, hx, hy, hr, col='#4a4a4c', crown=0.9, brim=1.75):
    """Broad-brimmed round hat on a head drawn by hd() / back_view()."""
    m = union(ell(hx, hy - hr * 0.62, hr * brim, hr * 0.24), rrect(hx - hr * 0.78, hy - hr * (0.62 + crown), hx + hr * 0.78, hy - hr * 0.55, hr * 0.3))
    D(cv, m, col, bv=hr * 0.2, gl=0.25, ol=0.5)


def tophat(cv, hx, hy, hr, col='#1c1b20', h=1.25):
    m = union(ell(hx, hy - hr * 0.62, hr * 1.4, hr * 0.2), rect(hx - hr * 0.78, hy - hr * (0.62 + h), hx + hr * 0.78, hy - hr * 0.6))
    D(cv, m, col, bv=hr * 0.18, gl=0.35, ol=0.5)


def cap(cv, hx, hy, hr, col='#f4f2ea'):
    """White bonnet cap of a woman of about 1800."""
    D(cv, ell(hx - hr * 0.1, hy - hr * 0.42, hr * 1.12, hr * 0.78) * band(-1, hy + hr * 0.05), col, bv=hr * 0.25, gl=0.3)


def brick_fill(cv, m, col, mortar='#d8c8b0', bh=0.02, bw=0.055, k=0.45, bv=0.012, sh=0.3, ol=0.55):
    S(cv, m, tex(cv, col, 30, 0.22), bv=bv, sh=sh, ol=ol)
    rows = np.floor(YN / bh)
    u = (XN / bw + (rows % 2) * 0.5) % 1.0
    v = (YN / bh) % 1.0
    joint = np.clip(np.maximum((np.abs(u - 0.5) > 0.45) * 1.0, (v < 0.13) * 1.0), 0, 1)
    cv.over(mortar, ndi.gaussian_filter(joint.astype(np.float32), 0.5) * m * k)


def courses(cv, m, col, ch=0.03, k=0.3, joints=True, cw=0.09):
    """Ashlar courses on mask m."""
    rows = np.floor(YN / ch)
    v = (YN / ch) % 1.0
    jm = (v < 0.1) * 1.0
    if joints:
        u = (XN / cw + (rows % 2) * 0.5) % 1.0
        jm = np.maximum(jm, (np.abs(u - 0.5) > 0.47) * 1.0)
    cv.mul(ndi.gaussian_filter(jm.astype(np.float32), 0.6) * m, k)


def sash(cv, x0, y0, x1, y1, glass='#3a4a5c', frame='#f4f0e6', bars=(1, 2), bv=0.004, lit=None):
    """Sash / casement window with glazing bars."""
    D(cv, rect(x0, y0, x1, y1), frame, bv=bv)
    fw = (x1 - x0) * 0.12
    gm = rect(x0 + fw, y0 + fw, x1 - fw, y1 - fw)
    cv.over(vgrad(lighten(glass, 0.25), glass, y0, y1), gm)
    if lit:
        cv.add(lit, gm * 0.5)
    bm = Z()
    for i in range(1, bars[0] + 1):
        x = x0 + (x1 - x0) * i / (bars[0] + 1)
        bm = union(bm, rect(x - fw * 0.3, y0, x + fw * 0.3, y1))
    for j in range(1, bars[1] + 1):
        y = y0 + (y1 - y0) * j / (bars[1] + 1)
        bm = union(bm, rect(x0, y - fw * 0.3, x1, y + fw * 0.3))
    cv.over(frame, bm * gm)


def picture(cv, x0, y0, x1, y1, art=None, fcol='#c89a3a', fw=None, sh=0.35):
    """A framed picture; art(cv, mask, x0, y0, x1, y1) paints the inside (or a colour)."""
    fw = fw if fw is not None else min(x1 - x0, y1 - y0) * 0.12
    S(cv, rect(x0, y0, x1, y1), fcol, bv=fw * 0.6, gl=0.5, sh=sh, ow=mw(0.008, 0.004))
    im = rect(x0 + fw, y0 + fw, x1 - fw, y1 - fw)
    if art is None:
        cv.over('#6a5a40', im)
    elif isinstance(art, str):
        cv.over(art, im)
    else:
        art(cv, im, x0 + fw, y0 + fw, x1 - fw, y1 - fw)
    cv.mul(sub(im, shift(im, 0.004, 0.006)), 0.0)
    cv.mul(sub(rect(x0 + fw, y0 + fw, x1 - fw, y1 - fw), rect(x0 + fw * 1.4, y0 + fw * 1.4, x1 - fw, y1 - fw)), 0.35)


def landscape_art(cv, m, x0, y0, x1, y1, sky='#c8d8e0', hill='#6a7a4a', far='#9aaab0', sun=None):
    """A tiny painted landscape inside a frame."""
    h = y1 - y0
    cv.over(vgrad(sky, lighten(sky, 0.3), y0, y1), m)
    cv.over(far, m * poly([(x0 - 0.01, y0 + h * 0.62), (x0 + (x1 - x0) * 0.3, y0 + h * 0.42), (x0 + (x1 - x0) * 0.6, y0 + h * 0.58),
                           (x1 + 0.01, y0 + h * 0.48), (x1 + 0.01, y1 + 0.01), (x0 - 0.01, y1 + 0.01)]))
    cv.over(hill, m * poly([(x0 - 0.01, y0 + h * 0.80), (x0 + (x1 - x0) * 0.45, y0 + h * 0.66), (x1 + 0.01, y0 + h * 0.78),
                            (x1 + 0.01, y1 + 0.01), (x0 - 0.01, y1 + 0.01)]))
    if sun:
        cv.over(sun, m * ell(x0 + (x1 - x0) * 0.72, y0 + h * 0.3, h * 0.08))


def wood_floor(cv, y0, col='#8a5a34', vp=(0.5, 0.3), n=24, k=0.25):
    """Floorboards converging to a vanishing point, from y0 to the bottom."""
    fm = band(y0, 1.05)
    g = vgrad(darken(col, 0.15), lighten(col, 0.08), y0, 1.0)
    cv.over(texg(cv, g, 40, 0.18), fm)
    lm = Z()
    for i in range(-n, n + 1):
        xb = 0.5 + i * 0.09
        t = (y0 - vp[1]) / (1.0 - vp[1])
        xa = vp[0] + (xb - vp[0]) * t
        lm = union(lm, line([(xa, y0), (xb, 1.0)], mw(0.006, 0.0025)))
    cv.mul(lm * fm, k)


def rayfan(cv, x, y, col, ang0, ang1, L, a=0.25, n=3):
    """Soft shafts of light from (x, y) between screen angles ang0 and ang1."""
    m = Z()
    for i in range(n):
        t0 = ang0 + (ang1 - ang0) * (i + 0.15) / n
        t1 = ang0 + (ang1 - ang0) * (i + 0.75) / n
        a0, a1 = math.radians(t0), math.radians(t1)
        m = union(m, poly([(x, y), (x + math.cos(a0) * L, y + math.sin(a0) * L), (x + math.cos(a1) * L, y + math.sin(a1) * L)]))
    cv.add(col, blur(m, 0.02) * a)


def chalk_lines(cv, x0, y0, x1, y1, rows, col='#eef2ea', rng=None, w=None, a=0.85):
    """Rows of hand-written strokes that suggest writing (never letters)."""
    rng = rng or cv.rng
    w = w or mw(0.006, 0.0028)
    m = Z()
    for r_ in range(rows):
        y = y0 + (y1 - y0) * (r_ + 0.5) / rows
        x = x0
        while x < x1 - 0.01:
            L = 0.02 + 0.06 * rng.random()
            xe = min(x1, x + L)
            pts = [(x + (xe - x) * t, y + 0.006 * math.sin(t * 9 + r_ + x * 50)) for t in np.linspace(0, 1, 7)]
            m = union(m, line(pts, w))
            x = xe + 0.012 + 0.012 * rng.random()
    cv.over(col, m * a)


def ui_bars(cv, x0, y0, x1, y1, col, rows=4, rng=None, w=None, a=0.9):
    """Short horizontal bars - lines of 'text' on a screen or a card, never letters."""
    rng = rng or cv.rng
    m = Z()
    hh = (y1 - y0) / rows
    for r_ in range(rows):
        y = y0 + hh * (r_ + 0.5)
        xe = x0 + (x1 - x0) * (0.45 + 0.55 * rng.random())
        m = union(m, rect(x0, y - hh * 0.18, xe, y + hh * 0.18))
    cv.over(col, m * a)


def statuette(cv, x, base, h, kind, col):
    """Small antique figure for a cabinet shelf."""
    if kind == 'stand':
        m = X.figure(x, base, h, robe=True)
    elif kind == 'seat':
        m = union(rect(x - h * 0.16, base - h * 0.45, x + h * 0.16, base), ell(x, base - h * 0.62, h * 0.12), rect(x - h * 0.1, base - h * 0.55, x + h * 0.1, base - h * 0.4))
    elif kind == 'bust':
        m = union(ell(x, base - h * 0.62, h * 0.18, h * 0.22), poly([(x - h * 0.28, base - h * 0.08), (x - h * 0.2, base - h * 0.38), (x + h * 0.2, base - h * 0.38), (x + h * 0.28, base - h * 0.08)]),
                  rect(x - h * 0.16, base - h * 0.1, x + h * 0.16, base))
    elif kind == 'vase':
        m = union(ell(x, base - h * 0.4, h * 0.22, h * 0.3), rect(x - h * 0.08, base - h * 0.9, x + h * 0.08, base - h * 0.6), rect(x - h * 0.12, base - h * 0.1, x + h * 0.12, base))
    elif kind == 'animal':
        m = union(ell(x, base - h * 0.35, h * 0.36, h * 0.16), ell(x + h * 0.32, base - h * 0.55, h * 0.12, h * 0.1),
                  rects([(x - h * 0.28, base - h * 0.3, x - h * 0.2, base), (x + h * 0.18, base - h * 0.3, x + h * 0.26, base)]))
    else:
        m = union(rect(x - h * 0.08, base - h * 0.85, x + h * 0.08, base), ell(x, base - h * 0.9, h * 0.1))
    S(cv, m, col, bv=h * 0.06, gl=0.4, sh=0.3, ow=mw(0.008, 0.003))


class FCanvas(Canvas):
    """Canvas whose shape() and glow() work on the bounding box of the mask (plus a generous margin) instead of the
    whole picture: the same arithmetic as paint.Canvas, many times faster on the 1440 x 960 splash canvas."""
    PAD = 0.13

    def _box(self, m, pad_u):
        nz = m > 0.003
        rows = np.flatnonzero(nz.any(axis=1))
        if not len(rows):
            return None
        cols = np.flatnonzero(nz.any(axis=0))
        pad = int(U * pad_u) + 8
        return max(0, rows[0] - pad), min(H, rows[-1] + pad + 1), max(0, cols[0] - pad), min(W, cols[-1] + pad + 1)

    # December 2026: shape() of paint.Canvas works on the bounding box itself; the copy that stood here had the older shading

    def glow(self, m, col, size=0.04, strength=0.8):
        bx = self._box(m, 4.2 * size)
        if bx is None:
            return
        r0, r1, c0, c1 = bx
        a = np.clip(ndi.gaussian_filter(m[r0:r1, c0:c1], size * U) * strength, 0, 1)[..., None]
        cc = col if isinstance(col, np.ndarray) and col.ndim == 3 else C(col)
        if isinstance(cc, np.ndarray) and cc.ndim == 3:
            cc = cc[r0:r1, c0:c1]
        self.img[r0:r1, c0:c1] = 1 - (1 - self.img[r0:r1, c0:c1]) * (1 - cc * a)


# ============================================================== CN - the Mind
@scene
def hz_tech_memory_arts():
    cv = FCanvas(84101)
    field(cv, '#2a4aa6', '#0a1238', cy=0.52)
    gold = '#f0c64a'
    cv.glow(rect(0.22, 0.40, 0.78, 0.76), '#4a7ae0', 0.12, 0.35)
    S(cv, rect(0.10, 0.82, 0.90, 0.875), gold, bv=0.012, gl=0.55)
    S(cv, rect(0.13, 0.775, 0.87, 0.825), gold, bv=0.012, gl=0.55)
    for x in (0.17, 0.39, 0.61, 0.83):
        S(cv, rect(x - 0.028, 0.39, x + 0.028, 0.775), gold, bv=0.016, gl=0.6, sh=0.25)
        S(cv, rect(x - 0.045, 0.372, x + 0.045, 0.40), gold, bv=0.008, gl=0.6, sh=0.2)
        S(cv, rect(x - 0.042, 0.752, x + 0.042, 0.778), gold, bv=0.008, gl=0.6, sh=0.2)
    S(cv, rect(0.10, 0.32, 0.90, 0.375), gold, bv=0.014, gl=0.6)
    outer = poly([(0.08, 0.325), (0.5, 0.105), (0.92, 0.325)])
    inner = poly([(0.21, 0.297), (0.5, 0.168), (0.79, 0.297)])
    S(cv, sub(outer, inner), gold, bv=0.012, gl=0.6)
    for gx in (0.28, 0.50, 0.72):
        cv.glow(ell(gx, 0.575, 0.06), '#ffe6a0', 0.06, 0.85)
    # a key, a ring, a hand - the images set in the places
    kx = 0.28
    key = union(ring(kx, 0.47, 0.036, 0.036, 0.024), rect(kx - 0.012, 0.50, kx + 0.012, 0.69),
                rect(kx, 0.625, kx + 0.045, 0.645), rect(kx, 0.665, kx + 0.038, 0.69))
    S(cv, key, '#fff4cc', bv=0.008, gl=0.6, sh=0.2)
    S(cv, ring(0.5, 0.61, 0.052, 0.052, 0.022), '#fff0c0', bv=0.008, gl=0.7, sh=0.2)
    S(cv, ell(0.5, 0.538, 0.028), '#e8303a', bv=0.014, gl=0.8, sh=0.2)
    S(cv, hand_m(0.72, 0.625, 0.17, 0, fw=0.15), '#ffe6cc', bv=0.01, gl=0.4, sh=0.2)
    return fin(cv, 'azure')


@scene
def hz_tech_neurology():
    cv = FCanvas(84102)
    K.parchment(cv, '#ead6a8')
    rng = cv.rng
    ink = '#1c1410'
    sx, sy = 0.40, 0.38
    cv.over('#c8503a', blur(ell(sx, sy, 0.12), 0.035) * 0.4)
    segs = []

    def branch(p, ang, L, w, depth):
        a = math.radians(ang)
        q = (p[0] + math.cos(a) * L, p[1] + math.sin(a) * L)
        mid = ((p[0] + q[0]) / 2 + (rng.random() - 0.5) * L * 0.3, (p[1] + q[1]) / 2 + (rng.random() - 0.5) * L * 0.3)
        segs.append(([p, mid, q], w))
        if depth > 0:
            for k in (-1, 1):
                branch(q, ang + k * (20 + 16 * rng.random()), L * 0.7, w * 0.62, depth - 1)
    for ang in (-150, -95, -40, 8, 160, 122):
        a = math.radians(ang)
        branch((sx + math.cos(a) * 0.045, sy + math.sin(a) * 0.045), ang, 0.115, mw(0.028, 0.016), 2)
    m = Z()
    for pts, w in segs:
        m = union(m, line(pts, w))
    ax = cr([(sx + 0.03, sy + 0.04), (0.50, 0.53), (0.58, 0.63), (0.66, 0.71), (0.76, 0.80)], 6)
    m = union(m, line(ax, mw(0.02, 0.012)))
    tx, ty = ax[-1]
    for (ex, ey) in ((0.88, 0.78), (0.86, 0.88), (0.76, 0.90)):
        m = union(m, line([(tx, ty), ((tx + ex) / 2 + 0.01, (ty + ey) / 2 - 0.01), (ex, ey)], mw(0.012, 0.007)),
                  ell(ex, ey, mw(0.016, 0.01)))
    soma = union(star(sx, sy, 0.085, n=5, inner=0.55, rot=-1.3), ell(sx, sy, 0.055))
    m = union(m, soma)
    cv.shape(m, ink, bevel=0.004, gloss=0.12, shadow=0.15, outline=0, sh_off=(0.006, 0.008))
    S(cv, ell(sx + 0.005, sy, 0.02), '#b8322a', bv=0.008, gl=0.5, sh=0, ol=0.3)
    return fin(cv, 'azure')


@scene
def hz_tech_psychiatry():
    cv = FCanvas(84103)
    K.parchment(cv, '#f0e6cc')
    S(cv, ell(0.5, 0.80, 0.13, 0.045), '#7a5434', bv=0.012, gl=0.1, sh=0.25)
    S(cv, sline([(0.5, 0.80), (0.49, 0.68), (0.51, 0.56), (0.50, 0.42)], mw(0.022, 0.01)), '#3f7a30', bv=0.006, gl=0.3, sh=0.2)
    lv = union(leaf_m(0.50, 0.70, 0.15, 0.08, 200), leaf_m(0.50, 0.66, 0.15, 0.08, -20), leaf_m(0.505, 0.58, 0.13, 0.07, 215),
               leaf_m(0.505, 0.55, 0.13, 0.07, -35), leaf_m(0.50, 0.44, 0.11, 0.065, -90))
    S(cv, lv, '#5ab04a', bv=0.014, gl=0.45, sh=0.25)
    cx, cy, rx, ry = 0.50, 0.57, 0.34, 0.31
    iron = '#6a6f78'
    angs = list(np.arange(-44, 225, 19.0))
    nA = len(angs)
    for i, a in enumerate(angs):
        t = math.radians(a)
        px, py = cx + rx * math.cos(t), cy + ry * math.sin(t)
        tang = a + 90
        end = min(i, nA - 1 - i)
        if end < 2:
            k = 1 if i < 2 else -1
            drop = (2 - end) * 0.045
            px += k * drop * 0.5
            py += drop
            tang += k * 30 * (2 - end)
        if i % 2 == 0:
            lm = sub(ellp(px, py, 0.054, 0.035, tang), ellp(px, py, 0.031, 0.013, tang))
        else:
            lm = ellp(px, py, 0.052, 0.014, tang)
        if end == 0:
            lm = lm * (1 - ell(px + 0.032 * math.cos(math.radians(tang)) * (1 if i < 2 else -1), py + 0.032 * math.sin(math.radians(tang)) * (1 if i < 2 else -1), 0.024))
        S(cv, lm, iron, bv=0.008, gl=0.55, sh=0.3)
    sp = union(line([(0.44, 0.17), (0.40, 0.11)], mw(0.008, 0.004)), line([(0.56, 0.17), (0.60, 0.11)], mw(0.008, 0.004)),
               line([(0.50, 0.16), (0.50, 0.09)], mw(0.008, 0.004)))
    cv.over('#8a6a40', sp * 0.6)
    return fin(cv, 'azure')


@scene
def hz_tech_psychoanalysis():
    cv = FCanvas(84104)
    field(cv, '#6a543e', '#1e1610', cy=0.36)
    green = '#2f5c40'
    cv.mul(blur(ell(0.5, 0.87, 0.44, 0.045), 0.02), 0.55)
    for x in (0.14, 0.50, 0.86):
        S(cv, poly([(x - 0.026, 0.74), (x + 0.026, 0.74), (x + 0.014, 0.87), (x - 0.014, 0.87)]), '#3a2414', bv=0.008)
    frame = poly(cr([(0.07, 0.77), (0.07, 0.42), (0.11, 0.30), (0.20, 0.26), (0.27, 0.36), (0.33, 0.52), (0.40, 0.555), (0.91, 0.555), (0.93, 0.62),
                     (0.93, 0.77)], 3, True))
    S(cv, frame, green, bv=0.035, gl=0.35)
    rug = poly(cr([(0.10, 0.50), (0.12, 0.33), (0.20, 0.295), (0.27, 0.40), (0.33, 0.535), (0.40, 0.545), (0.90, 0.545), (0.91, 0.60), (0.90, 0.80),
                   (0.22, 0.80), (0.20, 0.66), (0.11, 0.62)], 3, True))
    S(cv, rug, '#a8442a', bv=0.02, gl=0.25, sh=0.35)
    k = max(3, int(0.035 * U))
    inner = np.clip(ndi.grey_erosion(rug, size=(k, k)), 0, 1)
    inner2 = np.clip(ndi.grey_erosion(rug, size=(2 * k, 2 * k)), 0, 1)
    cv.over('#d8a848', np.clip(rug - inner, 0, 1) * 0.85)
    cv.over('#2a3a5a', np.clip(inner - inner2, 0, 1) * 0.6)
    for (mx, my) in ((0.47, 0.67), (0.73, 0.67)):
        cv.over('#e0b450', poly([(mx - 0.08, my), (mx, my - 0.06), (mx + 0.08, my), (mx, my + 0.06)]) * inner2)
        cv.over('#1e3050', poly([(mx - 0.04, my), (mx, my - 0.03), (mx + 0.04, my), (mx, my + 0.03)]) * inner2)
    cv.over('#e0b450', poly([(0.15, 0.43), (0.19, 0.39), (0.23, 0.43), (0.19, 0.47)]) * inner2)
    cv.over('#e8d0a0', rects([(x - 0.004, 0.80, x + 0.004, 0.835) for x in np.arange(0.24, 0.90, 0.018)]) * 0.9)
    cush = spoly([(0.15, 0.46), (0.19, 0.36), (0.31, 0.36), (0.36, 0.45), (0.32, 0.54), (0.18, 0.54)])
    S(cv, cush, '#c89a3a', bv=0.03, gl=0.35)
    cv.over('#8a4a20', ring(0.255, 0.45, 0.05, 0.04, mw(0.01, 0.005)) * cush * 0.8)
    return fin(cv, 'azure')


@scene
def hz_tech_artificial_intelligence():
    cv = FCanvas(84105)
    field(cv, '#26446e', '#0a1426', cx=0.62, cy=0.40)
    nodes = {'r': (0.44, 0.30), 'a': (0.60, 0.18), 'b': (0.60, 0.44), 'aa': (0.75, 0.12), 'ab': (0.75, 0.26),
             'ba': (0.75, 0.40), 'bb': (0.75, 0.56), 'x1': (0.88, 0.33), 'x2': (0.88, 0.45), 'y1': (0.88, 0.58), 'y2': (0.88, 0.72)}
    edges = [('r', 'a'), ('r', 'b'), ('a', 'aa'), ('a', 'ab'), ('b', 'ba'), ('b', 'bb'), ('ba', 'x1'), ('ba', 'x2'), ('bb', 'y1'), ('bb', 'y2')]
    path = [('r', 'b'), ('b', 'bb'), ('bb', 'y2')]
    lm = lines([(nodes[a], nodes[b]) for (a, b) in edges if (a, b) not in path], mw(0.012, 0.005))
    cv.glow(lm, '#7ac4ff', 0.02, 0.6)
    cv.over('#b8e2ff', lm * 0.9)
    pm = lines([(nodes[a], nodes[b]) for (a, b) in path], mw(0.018, 0.007))
    cv.glow(pm, '#ff8a2a', 0.025, 0.8)
    cv.over('#ffb060', pm)
    nm = ells([(x, y, mw(0.024, 0.012), mw(0.024, 0.012)) for k, (x, y) in nodes.items() if k != 'y2'])
    cv.glow(nm, '#9fd8ff', 0.02, 0.8)
    S(cv, nm, '#dff2ff', bv=0.008, gl=0.6, sh=0, ol=0.4)
    gx, gy = nodes['y2']
    cv.glow(ell(gx, gy, 0.03), '#ffa040', 0.04, 1.0)
    S(cv, star(gx, gy, 0.045, 5, 0.45), '#ffb050', bv=0.008, gl=0.7, sh=0, ol=0.4)
    # the robot
    S(cv, ell(0.17, 0.83, 0.04), '#1a1c20', bv=0.012, gl=0.3)
    S(cv, ell(0.33, 0.83, 0.04), '#1a1c20', bv=0.012, gl=0.3)
    S(cv, rrect(0.10, 0.62, 0.40, 0.81, 0.015), '#9aa2ac', bv=0.02, gl=0.4)
    D(cv, rect(0.10, 0.68, 0.40, 0.71), '#ff7a1a', bv=0.004)
    D(cv, rect(0.15, 0.73, 0.30, 0.78), '#5a626c', bv=0.004)
    S(cv, rect(0.235, 0.33, 0.265, 0.62), '#2a2e34', bv=0.008)
    S(cv, rrect(0.14, 0.23, 0.34, 0.34, 0.012), '#b8c0ca', bv=0.016, gl=0.5)
    S(cv, ell(0.345, 0.285, 0.035), '#1a1c22', bv=0.012, gl=0.8, sh=0.1)
    cv.add('#8ad0ff', ell(0.335, 0.275, 0.012) * 0.8)
    D(cv, rect(0.15, 0.20, 0.25, 0.235), '#ff7a1a', bv=0.004)
    return fin(cv, 'azure')


@scene
def hz_tech_cognitive_science():
    cv = FCanvas(84106)
    field(cv, '#3c4c5a', '#121a22')
    prof = [(0.34, 0.93), (0.33, 0.77), (0.24, 0.62), (0.22, 0.44), (0.27, 0.27), (0.40, 0.16), (0.56, 0.15), (0.68, 0.22),
            (0.74, 0.33), (0.75, 0.41), (0.745, 0.445), (0.81, 0.545), (0.755, 0.575), (0.765, 0.61), (0.74, 0.635),
            (0.755, 0.665), (0.73, 0.70), (0.735, 0.745), (0.67, 0.79), (0.60, 0.79), (0.60, 0.93)]
    m = line(cr(prof, 6), mw(0.024, 0.012))
    cv.add('#123a3a', blur(poly(cr(prof, 6)), 0.02) * 0.6)
    cv.glow(m, '#3ad6c4', 0.03, 0.8)
    S(cv, m, '#5ae8d6', bv=0.006, gl=0.5, sh=0.25, ol=0.4)
    bx = [(0.38, 0.31), (0.56, 0.31), (0.38, 0.47), (0.56, 0.47)]
    lm = lines([(bx[0], bx[1]), (bx[0], bx[2]), (bx[1], bx[3]), (bx[2], bx[3]), (bx[3], (0.62, 0.60))], mw(0.012, 0.006))
    cv.glow(lm, '#9ffff0', 0.015, 0.7)
    cv.over('#e8fffa', lm)
    bm = union(*[rrect(x - 0.045, y - 0.035, x + 0.045, y + 0.035, 0.008) for (x, y) in bx])
    cv.glow(bm, '#7affee', 0.025, 0.8)
    S(cv, bm, '#f4fffd', bv=0.008, gl=0.5, sh=0.2, ol=0.4)
    S(cv, poly([(0.62, 0.57), (0.65, 0.60), (0.62, 0.63), (0.59, 0.60)]), '#f4fffd', bv=0.006, gl=0.5, sh=0.2, ol=0.4)
    return fin(cv, 'azure')


@scene
def hz_tech_language_models():
    cv = FCanvas(84107)
    field(cv, '#0e1c38', '#02040a')
    rng = cv.rng
    cx, cy, rx, ry = 0.52, 0.42, 0.36, 0.27
    pts = []
    for i in range(22):
        a = 2 * math.pi * i / 22
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    n_out = len(pts)
    tip = (0.20, 0.87)
    pts.append(tip)
    tries = 0
    while len(pts) < n_out + 1 + 14 and tries < 4000:
        tries += 1
        x, y = cx + (rng.random() * 2 - 1) * rx * 0.82, cy + (rng.random() * 2 - 1) * ry * 0.82
        if ((x - cx) / (rx * 0.82)) ** 2 + ((y - cy) / (ry * 0.82)) ** 2 > 1:
            continue
        if min(math.hypot(x - p[0], y - p[1]) for p in pts) < 0.085:
            continue
        pts.append((x, y))
    links = set()
    for i in range(n_out):
        links.add((i, (i + 1) % n_out))
    a1 = min(range(n_out), key=lambda i: math.hypot(pts[i][0] - 0.33, pts[i][1] - 0.62))
    a2 = min(range(n_out), key=lambda i: math.hypot(pts[i][0] - 0.44, pts[i][1] - 0.67))
    links.add((a1, n_out))
    links.add((a2, n_out))
    for i in range(n_out + 1, len(pts)):
        d = sorted(range(len(pts)), key=lambda j: math.hypot(pts[j][0] - pts[i][0], pts[j][1] - pts[i][1]))
        for j in d[1:4]:
            links.add((min(i, j), max(i, j)))
    fillm = union(ell(cx, cy, rx, ry), poly([pts[a1], tip, pts[a2]]))
    cv.add('#123c90', blur(fillm, 0.02) * 0.45)
    lm = lines([(pts[i], pts[j]) for (i, j) in links], mw(0.009, 0.0035))
    cv.glow(lm, '#2a7aff', 0.02, 0.7)
    cv.over('#8ac4ff', lm * 0.95)
    nm = ells([(x, y, mw(0.019, 0.009), mw(0.019, 0.009)) for (x, y) in pts])
    cv.glow(nm, '#4a9aff', 0.025, 0.9)
    S(cv, nm, '#eef6ff', bv=0.006, gl=0.6, sh=0, ol=0.3)
    return fin(cv, 'azure')


@scene
def hz_tech_machine_ethics():
    cv = FCanvas(84108)
    field(cv, '#4c2c8c', '#120830')
    gold = '#f2c850'
    cv.glow(ell(0.5, 0.45, 0.3), '#8a6ae0', 0.1, 0.3)
    S(cv, rect(0.483, 0.25, 0.517, 0.80), gold, bv=0.012, gl=0.6)
    S(cv, poly([(0.34, 0.875), (0.66, 0.875), (0.59, 0.80), (0.41, 0.80)]), gold, bv=0.014, gl=0.6)
    for x in (0.22, 0.78):
        D(cv, lines([((x, 0.255), (x - 0.115, 0.575)), ((x, 0.255), (x + 0.115, 0.575))], mw(0.009, 0.004)), '#f8ecc0')
    S(cv, rrect(0.13, 0.235, 0.87, 0.27, 0.014), gold, bv=0.01, gl=0.7)
    S(cv, ell(0.5, 0.225, 0.04), gold, bv=0.016, gl=0.8)
    S(cv, heart_m(0.22, 0.505, 0.15), '#e22a3c', bv=0.03, gl=0.65, sh=0.3)
    X.chip(cv, 0.78, 0.505, 0.13, col='#262e3a', pin='#f2d870', core='#f4f6ff')
    for x in (0.22, 0.78):
        S(cv, ell(x, 0.575, 0.145, 0.055) * band(0.572, 2), gold, bv=0.012, gl=0.6)
        D(cv, rect(x - 0.145, 0.568, x + 0.145, 0.582), lighten(gold, 0.2), bv=0.004)
    return fin(cv, 'azure')


@scene
def hz_tech_memory_prostheses():
    cv = FCanvas(84109)
    field(cv, '#1c2c5c', '#050a1c')
    pink = '#f2a6ba'
    outline = [(0.50, 0.13), (0.565, 0.165), (0.65, 0.205), (0.78, 0.22), (0.81, 0.245), (0.79, 0.275), (0.66, 0.29), (0.60, 0.33), (0.585, 0.40),
               (0.64, 0.49), (0.665, 0.60), (0.635, 0.70), (0.56, 0.765), (0.47, 0.76), (0.42, 0.70), (0.40, 0.56), (0.415, 0.42), (0.45, 0.30),
               (0.445, 0.20)]
    bm = poly(cr(outline, 5, True))
    tail = tube([(0.47, 0.72), (0.44, 0.82), (0.47, 0.90), (0.55, 0.92), (0.59, 0.86), (0.555, 0.825)], [0.11, 0.075, 0.055, 0.045, 0.035, 0.025])
    fin_ = poly(cr([(0.415, 0.46), (0.33, 0.49), (0.32, 0.57), (0.405, 0.60)], 3, True))
    crown = ells([(0.47, 0.135, 0.02, 0.022), (0.505, 0.115, 0.02, 0.024), (0.54, 0.13, 0.02, 0.022)])
    allm = union(bm, tail, crown)
    S(cv, fin_, '#f8c8d4', bv=0.012, gl=0.3, sh=0.25)
    cv.mul(lines([((0.405, 0.48 + k * 0.03), (0.335, 0.50 + k * 0.02)) for k in range(4)], mw(0.006, 0.003)) * fin_, 0.25)
    cv.glow(allm, '#ff7aa0', 0.04, 0.35)
    S(cv, allm, pink, bv=0.05, gl=0.4, sh=0.3)
    rm = lines([((0.43 + 0.006 * k, 0.40 + 0.055 * k), (0.60 + 0.02 * math.sin(k), 0.42 + 0.055 * k)) for k in range(6)], mw(0.007, 0.003))
    cv.over('#c86a86', rm * bm * 0.45)
    wm = union(sline([(0.42, 0.33), (0.30, 0.42), (0.20, 0.52), (0.12, 0.60)], mw(0.008, 0.004)),
               sline([(0.42, 0.34), (0.33, 0.50), (0.25, 0.64), (0.16, 0.74)], mw(0.008, 0.004)))
    cv.glow(wm, '#ffd060', 0.012, 0.5)
    S(cv, wm, '#e8b840', bv=0.003, gl=0.7, sh=0.2, ol=0.4)
    cm = rot(rrect(0.40, 0.29, 0.48, 0.37, 0.008), -20, 0.44, 0.33)
    pm = Z()
    for k in (-0.024, 0.0, 0.024):
        pm = union(pm, rot(rect(0.39, 0.33 + k - 0.004, 0.49, 0.33 + k + 0.004), -20, 0.44, 0.33))
    S(cv, pm, '#f0d070', bv=0.003, gl=0.7, sh=0.2, ol=0.4)
    S(cv, cm, '#d8a830', bv=0.012, gl=0.8, sh=0.3)
    cv.glow(ell(0.44, 0.33, 0.012), '#ffffff', 0.02, 0.6)
    return fin(cv, 'azure')


# ---- CN buildings
@scene
def hz_mnemonist_school():
    cv = FCanvas(84111)
    cv.fill(texg(cv, vgrad('#c8724a', '#7a3a22', 0.0, 1.0), 18, 0.18))
    S(cv, poly([(0.37, 0.31), (0.65, 0.11), (0.93, 0.31)]), '#a8462a', bv=0.02, gl=0.3)
    S(cv, rect(0.41, 0.30, 0.89, 0.71), '#efe2c4', bv=0.012)
    D(cv, rect(0.41, 0.49, 0.89, 0.515), '#c8b48a', bv=0.003)
    rooms = [(0.53, 0.33, 0.77, 0.475), (0.44, 0.535, 0.635, 0.69), (0.665, 0.535, 0.86, 0.69)]
    for (a, b, c, d) in rooms:
        S(cv, rect(a, b, c, d), '#2a1810', bv=0.008, depth=-1.0, gl=0.0, sh=0)
    # sword (upper room), ship (lower left), lamp (lower right)
    sw = union(rect(0.565, 0.398, 0.72, 0.41), poly([(0.72, 0.392), (0.745, 0.404), (0.72, 0.416)]), rect(0.555, 0.385, 0.565, 0.423))
    cv.glow(sw, '#fff2c0', 0.02, 0.7)
    S(cv, sw, '#f4f4f6', bv=0.006, gl=0.8, sh=0, ol=0.3)
    D(cv, rect(0.535, 0.398, 0.555, 0.41), '#f0c040', bv=0.004)
    shp = union(poly([(0.465, 0.64), (0.61, 0.64), (0.585, 0.67), (0.49, 0.67)]), poly([(0.535, 0.56), (0.585, 0.635), (0.535, 0.635)]),
                rect(0.53, 0.555, 0.537, 0.64))
    cv.glow(shp, '#9ad0ff', 0.02, 0.7)
    S(cv, shp, '#e8f4ff', bv=0.006, gl=0.6, sh=0, ol=0.3)
    lamp = union(ell(0.76, 0.655, 0.05, 0.022), poly([(0.70, 0.65), (0.73, 0.64), (0.735, 0.66)]), rect(0.79, 0.645, 0.815, 0.655))
    cv.glow(ell(0.715, 0.615, 0.03), '#ffb040', 0.04, 1.0)
    S(cv, lamp, '#e8b048', bv=0.008, gl=0.6, sh=0, ol=0.3)
    K.flame(cv, 0.712, 0.645, 0.06, glow=False)
    # the wax tablet and stylus
    f = T(0.30, 0.74, 10)
    fr = poly(TP(f, [(-0.20, -0.14), (0.20, -0.14), (0.20, 0.14), (-0.20, 0.14)]))
    S(cv, fr, '#6a3e1e', bv=0.014, gl=0.25, sh=0.4)
    wx = poly(TP(f, [(-0.165, -0.105), (0.165, -0.105), (0.165, 0.105), (-0.165, 0.105)]))
    S(cv, wx, '#e8c25a', bv=0.008, depth=-1.0, gl=0.2, sh=0, ol=0.4)
    sm = Z()
    for k in range(4):
        v = -0.065 + k * 0.045
        sm = union(sm, line(TP(f, [(-0.13, v), (-0.05, v + 0.006), (0.04, v - 0.004), (0.12 - 0.05 * (k == 3), v + 0.003)]), mw(0.007, 0.003)))
    cv.mul(sm * wx, 0.45)
    st = line(TP(f, [(-0.17, 0.20), (0.24, -0.02)]), mw(0.02, 0.008))
    S(cv, st, '#d8c8a0', bv=0.006, gl=0.5, sh=0.35)
    S(cv, ell(f(0.245, -0.025)[0], f(0.245, -0.025)[1], 0.018), '#c8a868', bv=0.008, gl=0.5)
    return fin(cv, 'bronze')


@scene
def hz_school_for_the_deaf():
    cv = FCanvas(84112)
    cv.fill(texg(cv, vgrad('#4a7ab8', '#22406e', 0.0, 1.0), 10, 0.12))
    X.book(cv, 0.5, 0.40, 0.84, cover='#24467e', pages='#f6f2e6')
    skin = '#e8b08a'
    for (x0, x1, flip, ang) in ((0.18, 0.36, 1, -14), (0.82, 0.64, -1, 14)):
        S(cv, line([(x0, 1.04), (x1, 0.70)], 0.11), '#3a62a0', bv=0.03, gl=0.2, sh=0.35)
        S(cv, line([(x0 + (x1 - x0) * 0.62, 1.04 - 0.34 * 0.62), (x1, 0.70)], 0.085), skin, bv=0.025, gl=0.25, sh=0.2)
    hl = hand_m(0.37, 0.62, 0.26, -14, flip=1, curl=(0, 0, 0.55, 0.6), spread=(-12, -4, 4, 10))
    hr_ = hand_m(0.63, 0.60, 0.26, 16, flip=-1, curl=(0, 0.1, 0, 0), spread=(-14, -5, 5, 14))
    S(cv, hl, skin, bv=0.025, gl=0.3, sh=0.35)
    S(cv, hr_, skin, bv=0.025, gl=0.3, sh=0.35)
    mm = union(arc(0.37, 0.43, 0.12, 0.05, 200, 260, mw(0.012, 0.005)), arc(0.63, 0.41, 0.12, 0.05, 280, 340, mw(0.012, 0.005)),
               arc(0.37, 0.40, 0.17, 0.07, 205, 255, mw(0.01, 0.004)), arc(0.63, 0.38, 0.17, 0.07, 285, 335, mw(0.01, 0.004)))
    cv.over('#ffffff', mm * 0.85)
    return fin(cv, 'bronze')


def _york_house(cv, x0, x1, top, base, cupola=True, wings=0, scale=1.0):
    """Plain Georgian brick block of the York Retreat (two storeys, hipped slate roof, white cupola)."""
    s = scale
    brick_fill(cv, rect(x0, top, x1, base), '#a8503a', bh=0.02 * s, bw=0.05 * s, bv=0.01 * s)
    S(cv, poly([(x0 - 0.015 * s, top + 0.004), (x0 + 0.07 * s, top - 0.085 * s), (x1 - 0.07 * s, top - 0.085 * s), (x1 + 0.015 * s, top + 0.004)]),
      '#5a6068', bv=0.012 * s, gl=0.3)
    D(cv, rect(x0 - 0.01 * s, top - 0.004, x1 + 0.01 * s, top + 0.012 * s), '#ece6da', bv=0.004)
    n = max(3, int(round((x1 - x0) / (0.085 * s))))
    h = base - top
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        w = 0.022 * s
        for (a, b) in ((top + h * 0.12, top + h * 0.40), (top + h * 0.56, top + h * 0.86)):
            if abs(x - (x0 + x1) / 2) < 0.03 * s and b > top + h * 0.5:
                continue
            sash(cv, x - w, a, x + w, b, glass='#33404e', frame='#f2eee4', bars=(1, 2))
    cxm = (x0 + x1) / 2
    D(cv, union(rect(cxm - 0.03 * s, base - h * 0.42, cxm + 0.03 * s, base), ell(cxm, base - h * 0.42, 0.03 * s)), '#f2eee4', bv=0.004)
    D(cv, rect(cxm - 0.02 * s, base - h * 0.38, cxm + 0.02 * s, base), '#2a3a2c', bv=0.004)
    if cupola:
        cy0 = top - 0.085 * s
        S(cv, rect(cxm - 0.035 * s, cy0 - 0.03 * s, cxm + 0.035 * s, cy0 + 0.004), '#f4f0e8', bv=0.006 * s)
        S(cv, rect(cxm - 0.025 * s, cy0 - 0.075 * s, cxm + 0.025 * s, cy0 - 0.028 * s), '#f4f0e8', bv=0.006 * s)
        D(cv, rect(cxm - 0.008 * s, cy0 - 0.068 * s, cxm + 0.008 * s, cy0 - 0.036 * s), '#3a4048', bv=0.002)
        S(cv, ell(cxm, cy0 - 0.075 * s, 0.03 * s, 0.03 * s) * band(-1, cy0 - 0.074 * s), '#7a8088', bv=0.01 * s, gl=0.5)
        S(cv, rect(cxm - 0.003 * s, cy0 - 0.13 * s, cxm + 0.003 * s, cy0 - 0.1 * s), '#e8c050', bv=0.002, sh=0)


@wonder
def hz_york_retreat():
    cv = FCanvas(84113)
    if ICON:
        K.sky(cv, 'day', horizon=0.70, clouds=0.25)
        K.hills(cv, 0.64, '#7aa860', 0.03)
        K.land(cv, '#5f9a48', 0.72, haze_col='#cfe6f0', haze=0.3)
        _york_house(cv, 0.15, 0.73, 0.44, 0.73, scale=1.0)
        S(cv, poly([(0.41, 0.73), (0.47, 0.73), (0.52, 0.93), (0.36, 0.93)]), '#d8c8a0', bv=0.006, gl=0.1, sh=0.1)
        for (x, y, c) in ((0.24, 0.80, '#e8506a'), (0.28, 0.85, '#f2d040'), (0.62, 0.80, '#e8506a'), (0.58, 0.86, '#c870e0'), (0.20, 0.88, '#f2f0e8'), (0.67, 0.88, '#f2d040')):
            S(cv, ell(x, y, 0.035, 0.022), '#3f7a34', bv=0.01, gl=0.2, sh=0.2)
            cv.over(c, ells([(x - 0.015, y - 0.006, 0.008, 0.008), (x + 0.01, y - 0.01, 0.008, 0.008), (x, y + 0.004, 0.008, 0.008)]))
        K.tree(cv, 0.84, 0.82, 0.42, leaf='#4a8a3a')
        return fin(cv, 'gold', 'gold')
    _york_splash(cv)
    return fin(cv, 'gold', 'gold')


def _york_splash(cv):
    rng = cv.rng
    cv.fill(vgrad('#7f9cc8', '#f4dcb4', 0.0, 0.47))
    n = noise(rng, 4, 3)
    cv.over('#fff2dc', np.clip((n - 0.55) * 2.2, 0, 1) * 0.35 * np.clip(1.2 - YN / 0.46, 0, 1))
    cv.add('#ffd9a0', np.clip(1 - np.sqrt((XN - 1.12) ** 2 + (YN - 0.40) ** 2) / 0.55, 0, 1) ** 2 * 0.7)
    hz_ = '#b8a8b4'
    cv.over(hz_, rects([(-0.30, 0.425, 0.30, 0.475), (-0.26, 0.41, -0.18, 0.43), (0.18, 0.415, 0.26, 0.43)]) * 0.75)
    mn = union(rect(-0.13, 0.355, -0.105, 0.45), rect(-0.07, 0.355, -0.045, 0.45), rect(-0.11, 0.39, -0.07, 0.45),
               rect(-0.045, 0.385, 0.20, 0.45), rect(0.035, 0.32, 0.085, 0.40), poly([(-0.045, 0.385), (0.20, 0.385), (0.19, 0.37), (-0.04, 0.37)]))
    for x in (-0.13, -0.105, -0.07, -0.045, 0.035, 0.085):
        mn = union(mn, poly([(x - 0.004, 0.36 if x < 0 else 0.325), (x, 0.335 if x < 0 else 0.30), (x + 0.004, 0.36 if x < 0 else 0.325)]))
    cv.over(darken(hz_, 0.12), mn * 0.85)
    cv.over('#f2dcc0', np.clip(1 - np.abs(YN - 0.46) / 0.05, 0, 1) * 0.55)
    # the green hill the Retreat stands on
    hill = poly([(XMIN - 0.05, 0.50), (0.0, 0.46), (0.3, 0.43), (0.7, 0.42), (1.0, 0.43), (XMAX + 0.05, 0.45), (XMAX + 0.05, 1.05), (XMIN - 0.05, 1.05)], soft=1.5)
    cv.over(texg(cv, vgrad('#8ab868', '#4a7a3a', 0.42, 1.0), 14, 0.2), hill)
    for x in (1.02, 1.20):
        K.tree(cv, x, 0.47, 0.16, leaf='#5a8a46')
    _york_house(cv, 0.40, 0.66, 0.30, 0.50, scale=0.9)
    for (a, b) in ((0.03, 0.40), (0.66, 1.03)):
        _york_house(cv, a, b, 0.355, 0.50, cupola=False, scale=0.8)
    _york_house(cv, 0.40, 0.66, 0.30, 0.50, scale=0.9)
    # gardens: open beds, no walls
    for i, y in enumerate((0.58, 0.64, 0.71, 0.79, 0.88)):
        sm = poly([(XMIN - 0.05, y - 0.012 - i * 0.002), (XMAX + 0.05, y - 0.02 - i * 0.002), (XMAX + 0.05, y + 0.014 + i * 0.004), (XMIN - 0.05, y + 0.02 + i * 0.004)])
        cv.over(texg(cv, full3('#7a5a3a'), 30, 0.25), sm * 0.85)
        es = []
        x = XMIN + rng.random() * 0.05
        while x < XMAX:
            r_ = 0.012 + i * 0.004
            es.append((x, y - 0.004, r_ * 1.3, r_))
            x += r_ * 3.2
        cm = ells(es)
        S(cv, cm, '#4f9a3c' if i % 2 else '#6aae4a', bv=0.006, gl=0.3, sh=0.25, ol=0.35)
    S(cv, poly([(0.47, 0.50), (0.53, 0.50), (0.62, 1.05), (0.38, 1.05)], soft=1.0), tex(cv, '#d8c8a0', 30, 0.15), bv=0.004, gl=0.1, sh=0.1, ol=0.2)
    sk = '#e8b896'
    grey, grey2, white = '#7a7a7e', '#5a5c62', '#f2efe8'
    # a man with a barrow far left
    person(cv, -0.06, 0.70, 0.17, '#6a5a4a', sk, 1, arm=70, arm2=60, stride=0.15, lean=0.2, hat='cap', hatc='#4a3a2a')
    S(cv, poly([(0.0, 0.645), (0.10, 0.655), (0.085, 0.685), (0.01, 0.68)]), '#8a6a44', bv=0.006)
    S(cv, ell(0.09, 0.69, 0.016), '#3a2a1a', bv=0.006)
    cv.over('#4f9a3c', ells([(0.03, 0.645, 0.012, 0.01), (0.055, 0.64, 0.012, 0.01), (0.075, 0.648, 0.01, 0.009)]))
    # Quaker attendant hoeing beside a patient digging
    b, hc, hr = man(cv, 0.24, 0.90, 0.36, 1, grey, skin=sk, legc=grey2, arms=([(0.10, 0.60), (0.20, 0.52)], [(0.14, 0.58), (0.24, 0.47)]),
                    legs=([(-0.02, 0.22), (-0.06, 0.0)], [(0.06, 0.22), (0.08, 0.0)]), expr='calm', hair='short', hairc='#6a5a4a')
    brimhat(cv, hc[0], hc[1], hr, '#3a3a3c')
    S(cv, line([(0.22, 0.66), (0.40, 0.90)], 0.008), '#7a5a34', bv=0.003, sh=0.2, ow=0.004)
    S(cv, poly([(0.39, 0.895), (0.43, 0.885), (0.425, 0.90), (0.395, 0.905)]), '#8a8c90', bv=0.003, sh=0.2, ow=0.004)
    b, hc, hr = man(cv, 0.47, 0.92, 0.36, -1, '#f2efe6', skin='#e2a886', legc='#5a4a3a', sleeve=0.6,
                    arms=([(0.10, 0.56), (0.18, 0.40)], [(0.12, 0.55), (0.2, 0.42)]), legs=([(0.04, 0.24), (0.02, 0.0)], [(0.12, 0.2), (0.16, 0.06)]),
                    expr='calm', hair='tousled', hairc='#8a5a30', lean=0.3)
    D(cv, poly([(0.43, 0.70), (0.51, 0.70), (0.51, 0.78), (0.43, 0.78)]) * b['mask'], '#6a4a2a', bv=0.004)
    S(cv, line([(0.38, 0.62), (0.405, 0.90)], 0.008), '#7a5a34', bv=0.003, sh=0.2, ow=0.004)
    S(cv, poly([(0.39, 0.89), (0.42, 0.89), (0.425, 0.93), (0.385, 0.93)]), '#9a9ca0', bv=0.004, sh=0.2, ow=0.004)
    # woman attendant with a basket
    b, hc, hr = man(cv, 0.66, 0.84, 0.32, 1, grey, skin=sk, legc=grey, arms=([(0.06, 0.6), (0.14, 0.5)], [(0.08, 0.56), (0.16, 0.48)]),
                    legs=(None, None), robe=[(-0.16, 0.0), (0.16, 0.0), (0.12, 0.5), (-0.12, 0.5)], robec=grey,
                    expr='calm', hair='bun', hairc='#5a3a24')
    cap(cv, hc[0], hc[1], hr)
    S(cv, union(ell(0.71, 0.70, 0.045, 0.025) * band(0.69, 2), rect(0.665, 0.685, 0.755, 0.70)), '#b8904a', bv=0.006, gl=0.3)
    cv.over('#4f9a3c', ells([(0.69, 0.68, 0.014, 0.012), (0.715, 0.675, 0.014, 0.012), (0.74, 0.68, 0.012, 0.011)]))
    cv.over('#e07a30', ell(0.705, 0.665, 0.012, 0.01))
    # a patient kneeling to pick beans
    b, h_ = sitting(cv, 0.82, 0.86, 0.30, -1, '#5a6a8a', '#e8b48e', arms=([(0.78, 0.74), (0.74, 0.80)], [(0.77, 0.72), (0.72, 0.78)]),
                    legc='#4a4a52', shoe='#2a2018', expr='calm', hair='bun', hairc='#7a5a3a')
    # the bench and the woman reading under a tree
    K.tree(cv, 1.16, 0.80, 0.42, leaf='#4a8a3a')
    S(cv, rect(0.93, 0.745, 1.12, 0.76), '#7a5434', bv=0.004)
    S(cv, rects([(0.945, 0.76, 0.955, 0.80), (1.095, 0.76, 1.105, 0.80)]), '#5a3a24', bv=0.003)
    S(cv, rect(0.93, 0.70, 1.12, 0.712), '#7a5434', bv=0.004)
    b, h_ = sitting(cv, 1.02, 0.75, 0.24, -1, '#8a6a7a', '#ecc0a0', arms=([(0.99, 0.66), (0.955, 0.66)], [(0.995, 0.67), (0.96, 0.67)]),
                    legc='#8a6a7a', shoe='#2a2018', expr='serene', hair='bun', hairc='#3a2a20',
                    robe=[(1.04, 0.70), (0.93, 0.74), (0.92, 0.80), (1.05, 0.80)])
    S(cv, poly([(0.94, 0.645), (0.975, 0.655), (0.975, 0.68), (0.94, 0.67)]), '#f2ecd8', bv=0.003, sh=0.2, ow=0.003)
    cv.over('#fff0d8', np.clip(1 - (YN - 0.3) / 0.7, 0, 1) * 0.06)


@wonder
def hz_jeunes_sourds():
    cv = FCanvas(84114)
    if ICON:
        K.sky(cv, 'day', horizon=0.66, clouds=0.2)
        stone = '#e6dcc8'
        S(cv, rect(0.20, 0.30, 0.90, 0.68), tex(cv, stone, 20, 0.1), bv=0.012)
        courses(cv, rect(0.20, 0.30, 0.90, 0.68), stone, ch=0.03, k=0.12)
        S(cv, poly([(0.18, 0.31), (0.24, 0.23), (0.86, 0.23), (0.92, 0.31)]), '#5a6a80', bv=0.012, gl=0.4)
        S(cv, rect(0.46, 0.18, 0.64, 0.31), stone, bv=0.01)
        S(cv, poly([(0.44, 0.19), (0.55, 0.125), (0.66, 0.19)]), '#5a6a80', bv=0.01, gl=0.4)
        for row, (a, b_) in enumerate(((0.33, 0.40), (0.44, 0.51))):
            for i in range(6):
                x = 0.25 + i * 0.12
                if 0.47 < x < 0.63 and row == 1:
                    continue
                sash(cv, x - 0.022, a, x + 0.022, b_, glass='#3c4a62', frame='#f4f0e8', bars=(1, 1))
        D(cv, rect(0.495, 0.20, 0.605, 0.27), '#4a5a72', bv=0.004)
        S(cv, union(rect(0.49, 0.58, 0.61, 0.68), ell(0.55, 0.58, 0.06)), '#2a3140', bv=0.008, depth=-1, gl=0, sh=0)
        gm = Z()
        for x in np.arange(0.50, 0.61, 0.018):
            gm = union(gm, rect(x - 0.003, 0.53, x + 0.003, 0.68))
        cv.over('#1a1c22', gm * union(rect(0.49, 0.58, 0.61, 0.68), ell(0.55, 0.58, 0.06)))
        cv.glow(ell(0.55, 0.445, 0.08), '#ffe080', 0.05, 0.8)
        S(cv, ell(0.55, 0.445, 0.085), '#344a7a', bv=0.014, gl=0.4)
        hm = union(hand_m(0.515, 0.46, 0.10, -20, 1), hand_m(0.59, 0.45, 0.10, 22, -1, curl=(0, 0, 0.6, 0.6)))
        S(cv, hm, '#f0c650', bv=0.008, gl=0.7, sh=0.2, ol=0.4)
        cv.over(tex(cv, '#d8ccb0', 40, 0.25), poly([(0.0, 0.68), (1.0, 0.68), (1.0, 1.0), (0.0, 1.0)]))
        for (x, b_, s) in ((0.10, 0.92, 0.36), (0.22, 0.80, 0.24), (0.90, 0.92, 0.36), (0.80, 0.80, 0.24)):
            K.tree(cv, x, b_, s, leaf='#4f8a3a')
        return fin(cv, 'gold', 'gold')
    _sourds_splash(cv)
    return fin(cv, 'gold', 'gold')


def _sourds_splash(cv):
    rng = cv.rng
    cv.fill(texg(cv, vgrad('#efe4cc', '#d8c8a4', 0.0, 0.7), 12, 0.08))
    # left wall with tall windows, in perspective
    lw = poly([(XMIN - 0.05, -0.05), (0.02, 0.06), (0.02, 0.74), (XMIN - 0.05, 1.05)])
    cv.over(texg(cv, vgrad('#e2d4b4', '#c8b48c', 0, 1), 12, 0.08), lw)
    for (a, b_) in ((-0.22, -0.10), (-0.06, 0.0)):
        t0, t1 = (a - XMIN) / (0.02 - XMIN), (b_ - XMIN) / (0.02 - XMIN)
        ya0, ya1 = -0.05 + 0.11 * t0 + 0.1, -0.05 + 0.11 * t1 + 0.1
        yb0, yb1 = 1.05 - 0.31 * t0 - 0.36, 1.05 - 0.31 * t1 - 0.36
        wm = poly([(a, ya0), (b_, ya1), (b_, yb1), (a, yb0)])
        cv.over(vgrad('#f8fcff', '#cfe6f6', 0.1, 0.7), wm)
        cv.over('#e8dcc0', union(*[line([(a, ya0 + (yb0 - ya0) * k / 4.0), (b_, ya1 + (yb1 - ya1) * k / 4.0)], 0.004) for k in range(1, 4)],
                                 line([((a + b_) / 2, (ya0 + ya1) / 2), ((a + b_) / 2, (yb0 + yb1) / 2)], 0.004)) * wm)
        cv.add('#fff6d8', blur(poly([(b_, ya1), (b_, yb1), (0.55, 1.05), (0.95, 1.05)]), 0.03) * 0.18)
    cv.over(texg(cv, vgrad('#8a5a34', '#5a3a20', 0.62, 1.0), 30, 0.2), poly([(XMIN - 0.05, 1.05), (0.02, 0.74), (XMAX + 0.05, 0.74), (XMAX + 0.05, 1.05)]))
    wood_floor(cv, 0.74, '#8a5a34', vp=(0.6, 0.35), n=30, k=0.2)
    D(cv, rect(0.02, 0.56, XMAX + 0.05, 0.74), grain_field(cv, '#9a6a3a', 120, vertical=True, k=0.2), bv=0.004)
    for x in np.arange(0.06, XMAX, 0.14):
        cv.mul(rect(x, 0.58, x + 0.11, 0.72) * 0.0 + sub(rect(x, 0.58, x + 0.11, 0.72), rect(x + 0.006, 0.588, x + 0.11, 0.72)), 0.3)
    # the blackboard
    S(cv, rect(0.12, 0.14, 0.56, 0.50), '#6a4a2a', bv=0.008, gl=0.3, sh=0.35)
    S(cv, rect(0.135, 0.155, 0.545, 0.485), texg(cv, full3('#2a3430'), 20, 0.15), bv=0.004, depth=-1, gl=0.05, sh=0)
    chalk_lines(cv, 0.16, 0.18, 0.52, 0.44, 5, '#e8eee6', rng)
    # visitors on the bench along the right wall
    S(cv, rect(0.70, 0.62, XMAX + 0.05, 0.645), '#6a4626', bv=0.004)
    vis = [(0.76, '#5a7aa8', '#ece8e0'), (0.88, '#8a4a6a', '#ece8e0'), (1.00, '#4a6a4a', '#e8e4dc'), (1.12, '#3a3a44', '#3a2a20')]
    for i, (x, coat, wigc) in enumerate(vis):
        b, h_ = sitting(cv, x, 0.635, 0.30, -1, coat, '#ecc0a0', arms=([(x - 0.04, 0.55), (x - 0.07, 0.52)], [(x - 0.04, 0.56), (x - 0.075, 0.53)]),
                        legc='#e8e2d4' if i < 3 else '#3a3a44', shoe='#2a2018', expr='calm', hair='wig', hairc=wigc)
        if i in (1, 3):
            S(cv, poly([(x - 0.095, 0.50), (x - 0.06, 0.505), (x - 0.06, 0.545), (x - 0.095, 0.54)]), '#f6f0de', bv=0.003, sh=0.2, ow=0.003)
    # the abbe at the board, signing
    b, hc, hr = man(cv, 0.60, 0.86, 0.50, -1, '#16161a', skin='#ecc4a2', legc='#16161a',
                    arms=([(0.10, 0.70), (0.16, 0.84)], [(0.12, 0.62), (0.20, 0.74)]), legs=(None, None),
                    robe=[(-0.17, 0.0), (0.17, 0.0), (0.13, 0.55), (-0.13, 0.55)], robec='#16161a', expr='happy', hair='short', hairc='#d8d4cc')
    D(cv, rect(hc[0] - 0.018, hc[1] + hr * 1.2, hc[0] + 0.012, hc[1] + hr * 1.75), '#f6f6f2', bv=0.003)
    for hnd in b['hands']:
        if hnd:
            cv.over('#ffffff', arc(hnd[0], hnd[1] - 0.02, 0.04, 0.025, 200, 320, 0.0035) * 0.8)
    # the pupils on benches, answering with their hands
    S(cv, rect(0.04, 0.80, 0.50, 0.825), '#6a4626', bv=0.004)
    kids = [(0.08, '#3a5a8a', 'short', '#5a3a20', 1), (0.20, '#8a3a3a', 'bun', '#2a1a10', 0), (0.32, '#4a6a3a', 'short', '#8a6a3a', 1),
            (0.44, '#6a5a8a', 'long', '#4a3020', 1), (-0.06, '#7a5a3a', 'short', '#2a1a10', 0), (-0.18, '#3a4a6a', 'bun', '#6a4a2a', 1)]
    for (x, coat, hair, hairc, up) in kids:
        arms = ([(x + 0.05, 0.70), (x + 0.07, 0.64)], [(x + 0.06, 0.72), (x + 0.10, 0.62)]) if up else 'knees'
        b, h_ = sitting(cv, x, 0.815, 0.24, 1, coat, '#ecc4a0', arms=arms, legc='#e8e0d0', shoe='#2a2018', expr='happy', hair=hair, hairc=hairc)
    for x in (0.0, 0.40):
        S(cv, rect(x - 0.18, 0.90, x + 0.16, 0.925), '#6a4626', bv=0.004)
    for (x, coat, hair, hairc) in ((-0.12, '#5a3a5a', 'short', '#3a2a1a'), (0.02, '#2a4a7a', 'bun', '#6a3a1a'), (0.30, '#7a6a3a', 'short', '#2a1a10'), (0.46, '#3a5a5a', 'tousled', '#8a5a2a')):
        back_view(cv, x, 0.995, 0.30, coat, hairc=hairc, skin='#ecc4a0')
    cv.add('#fff8e0', blur(poly([(-0.25, 0.1), (0.1, 0.15), (0.7, 1.0), (0.3, 1.0)]), 0.05) * 0.10)


@scene
def hz_braille_press():
    cv = FCanvas(84115)
    cv.fill(texg(cv, rgrad(0.4, 0.4, 0.9, '#34477a', '#141c36'), 30, 0.15))
    f = T(0.5, 0.52, 7)
    pm = poly(TP(f, [(-0.40, -0.34), (0.42, -0.34), (0.42, 0.36), (-0.40, 0.36)]))
    S(cv, pm, tex(cv, '#f2e8d2', 40, 0.1), bv=0.02, gl=0.15, sh=0.45)
    rng = cv.rng
    dots = []
    for r_ in range(3):
        for c_ in range(5):
            cu, cv_ = -0.32 + c_ * 0.155, -0.24 + r_ * 0.22
            pat = [rng.random() < 0.5 for _ in range(6)]
            if not any(pat):
                pat[0] = True
            for k in range(6):
                if pat[k]:
                    du, dv = (k // 3) * 0.058, (k % 3) * 0.058
                    dots.append(f(cu + du, cv_ + dv))
    dm = ells([(x, y, 0.021, 0.021) for (x, y) in dots])
    cv.mul(blur(shift(dm, 0.008, 0.011), 0.008), 0.35)
    D(cv, dm, '#fbf4e2', bv=0.016, gl=0.75, ol=0.25)
    fm = sline([(1.04, 1.06), (0.86, 0.86), (0.70, 0.66)], 0.15)
    S(cv, fm, '#e2a682', bv=0.06, gl=0.3, sh=0.45)
    nail = ellp(0.725, 0.665, 0.04, 0.03, -50)
    D(cv, nail, '#f4cdb8', bv=0.012, gl=0.6)
    cv.mul(union(arc(0.80, 0.80, 0.05, 0.03, 200, 320, mw(0.008, 0.003)), arc(0.86, 0.87, 0.05, 0.03, 200, 320, mw(0.008, 0.003))) * fm, 0.25)
    return fin(cv, 'bronze')


def brain_m(cx, cy, s, d=1):
    """Brain in profile (front toward d): cerebrum, cerebellum, stem."""
    f = lambda u, v: (cx + d * u * s, cy + v * s)
    cer = spoly([f(-0.48, 0.10), f(-0.46, -0.16), f(-0.30, -0.36), f(-0.02, -0.44), f(0.26, -0.38), f(0.44, -0.20), f(0.50, 0.02),
                 f(0.40, 0.18), f(0.20, 0.20), f(0.06, 0.26), f(-0.18, 0.24), f(-0.38, 0.24)])
    cbl = ellp(f(-0.30, 0.30)[0], f(-0.30, 0.30)[1], s * 0.18, s * 0.11, -10 * d)
    stem = poly([f(-0.08, 0.22), f(0.04, 0.22), f(-0.02, 0.52), f(-0.12, 0.52)])
    return cer, cbl, stem


def brain_paint(cv, cx, cy, s, col='#f0c4c8', fold='#b86a7a', d=1, a=1.0, ol=0.5, sh=0.3):
    cer, cbl, stem = brain_m(cx, cy, s, d)
    S(cv, stem, darken(col, 0.08), bv=s * 0.05, gl=0.2, sh=sh, ol=ol)
    S(cv, cbl, darken(col, 0.05), bv=s * 0.06, gl=0.3, sh=sh, ol=ol)
    S(cv, cer, col, bv=s * 0.1, gl=0.35, sh=sh, ol=ol)
    n = noise(cv.rng, max(4, int(9 / max(s, 0.1) * 0.5)), 2)
    folds = np.clip(1 - np.abs(np.sin(n * 26 + XN * 9 / max(s, 0.2))) * 5, 0, 1)
    cv.over(fold, folds * blur(cer, s * 0.03) * 0.55 * a)
    cv.over(fold, arc(cx - d * s * 0.05, cy + s * 0.32, s * 0.38, s * 0.3, 205 if d > 0 else 275, 265 if d > 0 else 335, s * 0.035) * cer * 0.8 * a)
    folds2 = np.clip(1 - np.abs(np.sin((YN - cy) / s * 30 + n * 6)) * 4, 0, 1)
    cv.over(fold, folds2 * cbl * 0.4 * a)
    return union(cer, cbl, stem)


@scene
def hz_neurological_clinic():
    cv = FCanvas(84116)
    cv.fill(texg(cv, vgrad('#d4e6f4', '#8eb0d0', 0.0, 1.0), 10, 0.08))
    brain_paint(cv, 0.47, 0.44, 0.66, '#f2c8cc', '#b8687a')
    f = T(0.47, 0.56, -42)
    S(cv, line([f(-0.38, 0.0), f(0.30, 0.0)], 0.04), '#c4ccd6', bv=0.014, gl=0.75, sh=0.4)
    S(cv, line([f(-0.40, 0.0), f(-0.30, 0.0)], 0.05), '#8a929c', bv=0.016, gl=0.6, sh=0.3)
    head = spoly(TP(f, [(0.28, -0.13), (0.36, -0.12), (0.43, 0.0), (0.36, 0.12), (0.28, 0.13), (0.30, 0.0)]))
    S(cv, head, '#d82a2a', bv=0.03, gl=0.55, sh=0.4)
    return fin(cv, 'bronze')


def _salp_chapel(cv, cx, base, s, stone='#e8dcc4', slate='#5a6474', gold='#e8c050'):
    """Chapel of the Salpetriere: portico front, octagonal drum, slate dome with gold ribs, lantern."""
    f = lambda u, v: (cx + u * s, base - v * s)
    S(cv, rect(*f(-0.20, 0.42), *f(0.20, 0.0)), stone, bv=0.012 * s)
    D(cv, union(rect(*f(-0.07, 0.24), *f(0.07, 0.0)), ell(f(0, 0.24)[0], f(0, 0.24)[1], 0.07 * s)), '#3a3028', bv=0.004)
    for u in (-0.15, -0.10, 0.10, 0.15):
        D(cv, rect(*f(u - 0.018, 0.36), *f(u + 0.018, 0.02)), lighten(stone, 0.12), bv=0.006 * s)
    S(cv, poly([f(-0.23, 0.41), f(0.0, 0.52), f(0.23, 0.41)]), stone, bv=0.012 * s)
    S(cv, rect(*f(-0.15, 0.70), *f(0.15, 0.46)), stone, bv=0.012 * s)
    cv.mul(rect(*f(-0.15, 0.70), *f(-0.07, 0.46)), 0.12)
    cv.mul(rect(*f(0.07, 0.70), *f(0.15, 0.46)), 0.28)
    for u in (-0.11, 0.0, 0.11):
        D(cv, union(rect(*f(u - 0.022, 0.64), *f(u + 0.022, 0.52)), ell(f(u, 0.64)[0], f(u, 0.64)[1], 0.022 * s)), '#3a4250', bv=0.003)
    dm = ell(f(0, 0.70)[0], f(0, 0.70)[1], 0.17 * s, 0.24 * s) * band(-1, f(0, 0.70)[1] + 0.002)
    S(cv, dm, slate, bv=0.06 * s, gl=0.45)
    rb = Z()
    for k in (-0.6, -0.25, 0.25, 0.6):
        rb = union(rb, arc(f(0, 0.70)[0], f(0, 0.70)[1], abs(k) * 0.17 * s, 0.24 * s, 270 if k > 0 else 180, 360 if k > 0 else 270, 0.008 * s))
    cv.over(gold, rb * dm * 0.9)
    S(cv, rect(*f(-0.04, 1.0), *f(0.04, 0.93)), stone, bv=0.008 * s)
    S(cv, ell(f(0, 1.0)[0], f(0, 1.0)[1], 0.045 * s, 0.04 * s) * band(-1, f(0, 1.0)[1]), slate, bv=0.01 * s, gl=0.4)
    S(cv, union(rect(*f(-0.006, 1.10), *f(0.006, 1.03)), ell(f(0, 1.11)[0], f(0, 1.11)[1], 0.012 * s)), gold, bv=0.004, gl=0.8, sh=0)


@wonder
def hz_salpetriere():
    cv = FCanvas(84117)
    if ICON:
        K.sky(cv, 'day', horizon=0.78, clouds=0.3)
        stone = '#e8dcc4'
        for (a, b_) in ((0.07, 0.42), (0.68, 0.93)):
            S(cv, rect(a, 0.56, b_, 0.80), stone, bv=0.01)
            S(cv, poly([(a - 0.01, 0.565), (a + 0.02, 0.50), (b_ - 0.02, 0.50), (b_ + 0.01, 0.565)]), '#5a6474', bv=0.01, gl=0.35)
            for i in range(int((b_ - a) / 0.06)):
                x = a + 0.03 + i * 0.06
                for (y0, y1) in ((0.59, 0.65), (0.69, 0.75)):
                    sash(cv, x - 0.012, y0, x + 0.012, y1, glass='#3a4454', frame='#f2ece0', bars=(0, 1))
        _salp_chapel(cv, 0.55, 0.82, 0.62)
        K.land(cv, '#8aa070', 0.80, haze_col=None)
        return fin(cv, 'gold', 'gold')
    _salp_splash(cv)
    return fin(cv, 'gold', 'gold')


def _salp_splash(cv):
    rng = cv.rng
    cv.fill(texg(cv, vgrad('#b8ab94', '#8a7c66', 0.0, 0.8), 10, 0.1))
    for x in (-0.20, 0.04):
        wm = union(rect(x, 0.06, x + 0.16, 0.60), ell(x + 0.08, 0.06, 0.08, 0.05))
        S(cv, wm, vgrad('#e8eef2', '#b8c4cc', 0.0, 0.6), bv=0.006, depth=-1, gl=0.2, sh=0, ol=0.5)
        cv.over('#7a6a54', union(rect(x + 0.077, 0.0, x + 0.083, 0.60), *[rect(x, y, x + 0.16, y + 0.005) for y in (0.18, 0.30, 0.42, 0.54)]) * wm)
        cv.add('#eef2f4', blur(poly([(x, 0.10), (x + 0.16, 0.10), (x + 0.75, 1.0), (x + 0.30, 1.0)]), 0.04) * 0.10)
    D(cv, rect(XMIN - 0.05, 0.62, XMAX + 0.05, 1.05), texg(cv, vgrad('#6a5038', '#3a2a1c', 0.6, 1.0), 30, 0.15), bv=0.004)
    D(cv, rect(XMIN - 0.05, 0.60, XMAX + 0.05, 0.625), '#5a4430', bv=0.003)

    def chart(cv, m, x0, y0, x1, y1):
        cv.over(tex(cv, '#efe6d0', 30, 0.1), m)
        cxx = (x0 + x1) / 2
        hh = y1 - y0
        fig_ = union(ell(cxx, y0 + hh * 0.13, hh * 0.07, hh * 0.085), poly([(cxx - hh * 0.11, y0 + hh * 0.24), (cxx + hh * 0.11, y0 + hh * 0.24),
                     (cxx + hh * 0.08, y0 + hh * 0.56), (cxx - hh * 0.08, y0 + hh * 0.56)]),
                     poly([(cxx - hh * 0.08, y0 + hh * 0.55), (cxx - hh * 0.01, y0 + hh * 0.55), (cxx - hh * 0.03, y0 + hh * 0.95), (cxx - hh * 0.09, y0 + hh * 0.95)]),
                     poly([(cxx + hh * 0.01, y0 + hh * 0.55), (cxx + hh * 0.08, y0 + hh * 0.55), (cxx + hh * 0.09, y0 + hh * 0.95), (cxx + hh * 0.03, y0 + hh * 0.95)]))
        em_ = edge(fig_, 0.003)
        cv.over('#6a3a2a', em_ * 0.9)
        nv = lines([((cxx, y0 + hh * 0.18), (cxx, y0 + hh * 0.56))] + [((cxx, y0 + hh * (0.26 + 0.05 * k)), (cxx + (hh * 0.1 if k % 2 else -hh * 0.1), y0 + hh * (0.3 + 0.05 * k))) for k in range(6)]
                   + [((cxx - hh * 0.05, y0 + hh * 0.58), (cxx - hh * 0.06, y0 + hh * 0.9)), ((cxx + hh * 0.05, y0 + hh * 0.58), (cxx + hh * 0.06, y0 + hh * 0.9))], 0.003)
        cv.over('#c0302a', nv * 0.8)
        cv.over('#c0302a', ell(cxx, y0 + hh * 0.12, hh * 0.04, hh * 0.035) * 0.6)
    picture(cv, 0.70, 0.06, 1.02, 0.56, chart, fcol='#4a3624', fw=0.012)
    # rows of doctors and students at the left, taking notes
    sk = '#e6b896'
    beards = ['full', 'short', 'full', None, 'long', 'full', 'short', 'full']
    coats = ['#1e1e22', '#2a2622', '#1a1c22', '#3a3228', '#22222a', '#2c2420', '#1e2026', '#2a2a2a']
    hairs = ['#3a2a1a', '#6a5a4a', '#1a1410', '#8a7a6a', '#2a1e14', '#5a4a3a', '#c8c4bc', '#3a2a1a']
    k = 0
    for row, (base, s, xs) in enumerate(((0.70, 0.40, (-0.22, -0.10, 0.02)), (0.84, 0.48, (-0.17, -0.03, 0.11)), (1.02, 0.58, (-0.24, -0.06, 0.12)))):
        for x in xs:
            b, hc, hr = man(cv, x, base, s, 1, coats[k % 8], skin=sk, legc=coats[k % 8], legs=(None, None),
                            arms=([(0.10, 0.56), (0.18, 0.50)], [(0.12, 0.55), (0.22, 0.52)]), expr='calm', hair='bald' if k % 3 == 1 else 'short',
                            hairc=hairs[k % 8], beard=beards[k % 8], beardc=hairs[k % 8], look=(1, 0))
            hx, hy = b['hands'][1] if b['hands'][1] else (x + 0.1 * s, base - 0.5 * s)
            S(cv, poly([(hx - 0.03 * s / 0.4, hy - 0.015), (hx + 0.03 * s / 0.4, hy - 0.02), (hx + 0.03 * s / 0.4, hy + 0.02), (hx - 0.03 * s / 0.4, hy + 0.025)]),
              '#f4efe0', bv=0.003, sh=0.2, ow=0.003)
            k += 1
    # Charcot speaking, the patient supported by an assistant
    b, hc, hr = man(cv, 0.50, 0.92, 0.56, -1, '#16161a', skin='#e8bc9a', legc='#16161a',
                    arms=([(0.06, 0.58), (0.06, 0.44)], [(0.12, 0.62), (0.17, 0.76)]), expr='calm', hair='short', hairc='#4a3c30', look=(1, 0))
    D(cv, rect(hc[0] - 0.02, hc[1] + hr * 1.15, hc[0] + 0.014, hc[1] + hr * 1.6), '#f4f2ec', bv=0.003)
    b, hc, hr = man(cv, 0.80, 0.93, 0.54, -1, '#2a2a30', skin='#e4b494', legc='#2a2a30',
                    arms=([(-0.04, 0.64), (0.02, 0.70)], [(0.10, 0.62), (0.16, 0.68)]), expr='calm', hair='short', hairc='#2a1e14', beard='short', beardc='#2a1e14')
    b, hc, hr = man(cv, 0.70, 0.94, 0.52, -1, '#f2eee4', skin='#ecc4a6', legc='#3a3040', sleeve=0.9,
                    arms=([(-0.02, 0.58), (0.0, 0.44)], [(0.02, 0.58), (0.04, 0.45)]), legs=(None, None),
                    robe=[(-0.17, 0.0), (0.17, 0.0), (0.12, 0.46), (-0.12, 0.46)], robec='#3a3040', expr='bliss', hair='bun', hairc='#3a2418', lean=-0.25)
    cv.over('#c0302a', rect(0.18, 0.80, 0.30, 0.83) * 0.0)
    S(cv, rect(0.26, 0.74, 0.44, 0.78), '#7a2a24', bv=0.006, gl=0.3)
    S(cv, rects([(0.27, 0.78, 0.285, 0.95), (0.415, 0.78, 0.43, 0.95)]), '#3a2a1c', bv=0.004)
    cv.add('#e8eef2', blur(poly([(-0.25, 0.0), (0.2, 0.0), (0.9, 1.0), (0.2, 1.0)]), 0.06) * 0.06)


@scene
def hz_child_guidance_clinic():
    cv = FCanvas(84118)
    cv.fill(texg(cv, vgrad('#a8d4ee', '#7ab4dc', 0.0, 0.72), 10, 0.08))
    wood_floor(cv, 0.70, '#b08458', vp=(0.5, 0.3), n=10, k=0.2)
    D(cv, rect(-0.1, 0.68, 1.1, 0.71), '#f2ece0', bv=0.004)
    S(cv, rect(0.36, 0.12, 0.66, 0.40), '#fbf8f0', bv=0.006, gl=0.1, sh=0.35)
    cv.over('#ffd030', ell(0.46, 0.22, 0.045))
    rm = Z()
    for k in range(10):
        a = 2 * math.pi * k / 10
        rm = union(rm, line([(0.46 + 0.06 * math.cos(a), 0.22 + 0.06 * math.sin(a)), (0.46 + 0.085 * math.cos(a), 0.22 + 0.085 * math.sin(a))], mw(0.01, 0.004)))
    cv.over('#ffb020', rm)
    cv.over('#4aa83a', line([(0.38, 0.35), (0.50, 0.33), (0.64, 0.355)], mw(0.014, 0.006)))
    cv.over('#e04a3a', union(rect(0.56, 0.27, 0.59, 0.33), poly([(0.555, 0.27), (0.575, 0.245), (0.595, 0.27)])))
    S(cv, ell(0.51, 0.13, 0.014), '#d02a2a', bv=0.006, gl=0.7, sh=0.2)
    yel = '#f0c040'
    cv.mul(blur(ell(0.25, 0.86, 0.13, 0.025), 0.01), 0.4)
    S(cv, rects([(0.16, 0.42, 0.185, 0.86), (0.15, 0.46, 0.18, 0.52)]), yel, bv=0.008, gl=0.4)
    S(cv, rects([(0.155, 0.47, 0.19, 0.50), (0.155, 0.54, 0.19, 0.57)]), darken(yel, 0.1), bv=0.006)
    S(cv, rects([(0.31, 0.66, 0.33, 0.86), (0.20, 0.66, 0.22, 0.86)]), darken(yel, 0.1), bv=0.006)
    S(cv, rrect(0.15, 0.62, 0.35, 0.67, 0.01), yel, bv=0.012, gl=0.4)
    br = '#9a6a48'
    cv.mul(blur(ell(0.70, 0.88, 0.2, 0.03), 0.01), 0.45)
    S(cv, rrect(0.70, 0.38, 0.88, 0.82, 0.05), br, bv=0.04, gl=0.3)
    S(cv, rrect(0.52, 0.62, 0.86, 0.80, 0.04), lighten(br, 0.06), bv=0.04, gl=0.3)
    S(cv, rrect(0.50, 0.55, 0.58, 0.80, 0.03), darken(br, 0.05), bv=0.03, gl=0.3)
    S(cv, rects([(0.53, 0.80, 0.55, 0.87), (0.83, 0.80, 0.85, 0.87)]), '#4a3020', bv=0.004)
    return fin(cv, 'steel')


def _vienna_door(cv):
    stone = '#eadfc6'
    cv.fill(tex(cv, stone, 16, 0.1))
    cv.mul(lines([((-0.1, y), (1.1, y)) for y in np.arange(0.08, 1.0, 0.075)], mw(0.008, 0.004)), 0.18)
    cx, ay, r = 0.5, 0.42, 0.25
    vm = sub(union(ell(cx, ay, r + 0.06), rect(cx - r - 0.06, ay, cx + r + 0.06, 0.95)), union(ell(cx, ay, r), rect(cx - r, ay, cx + r, 1.0)))
    S(cv, vm, lighten(stone, 0.06), bv=0.02, gl=0.25)
    for k in range(9):
        a = math.radians(180 + 22.5 * k)
        cv.mul(line([(cx + r * math.cos(a), ay + r * math.sin(a)), (cx + (r + 0.06) * math.cos(a), ay + (r + 0.06) * math.sin(a))], mw(0.006, 0.003)), 0.3)
    S(cv, poly([(cx - 0.045, ay - r - 0.075), (cx + 0.045, ay - r - 0.075), (cx + 0.03, ay - r + 0.012), (cx - 0.03, ay - r + 0.012)]), lighten(stone, 0.1), bv=0.01)
    S(cv, ell(cx, ay - r - 0.035, 0.03, 0.022), '#c8a050', bv=0.01, gl=0.7)
    fan = ell(cx, ay, r) * band(-1, ay + 0.004)
    cv.over(vgrad('#3a4a50', '#1a2428', ay - r, ay), fan)
    fb = Z()
    for k in range(1, 6):
        a = math.radians(180 + 30 * k)
        fb = union(fb, line([(cx, ay), (cx + r * math.cos(a), ay + r * math.sin(a))], mw(0.008, 0.004)))
    fb = union(fb, arc(cx, ay, r * 0.4, r * 0.4, 180, 360, mw(0.008, 0.004)))
    D(cv, fb * fan, '#c8a050', bv=0.003, gl=0.6)
    dgreen = '#24503a'
    for sgn in (-1, 1):
        x0, x1 = (cx - r, cx - 0.004) if sgn < 0 else (cx + 0.004, cx + r)
        S(cv, rect(x0, ay + 0.012, x1, 0.95), dgreen, bv=0.012, gl=0.3, sh=0.2)
        for (a, b) in ((ay + 0.05, ay + 0.24), (ay + 0.29, ay + 0.48)):
            D(cv, rect(x0 + 0.03, a, x1 - 0.03, b), lighten(dgreen, 0.08), bv=0.012, gl=0.3)
    S(cv, union(ell(cx - 0.035, 0.70, 0.016), ell(cx + 0.035, 0.70, 0.016)), '#e0b850', bv=0.008, gl=0.8, sh=0.2)
    S(cv, rect(0.14, 0.95, 0.86, 0.99), lighten(stone, 0.05), bv=0.006)


@wonder
def hz_berggasse_19():
    cv = FCanvas(84119)
    if ICON:
        _vienna_door(cv)
        return fin(cv, 'gold', 'gold')
    _freud_room(cv)
    return fin(cv, 'gold', 'gold')


def rug_paint(cv, m, x0, y0, x1, y1, base='#9a2a24', b1='#1e3a6a', b2='#e0b860', rng=None):
    """Oriental rug pattern inside mask m (bounding box x0..x1, y0..y1)."""
    cv.over(base, m)
    w, h = x1 - x0, y1 - y0
    bw = min(w, h) * 0.12
    inner = rect(x0 + bw, y0 + bw, x1 - bw, y1 - bw)
    cv.over(b1, sub(m, inner) * m * 0.9)
    cv.over(b2, sub(rect(x0 + bw * 0.4, y0 + bw * 0.4, x1 - bw * 0.4, y1 - bw * 0.4), rect(x0 + bw * 0.6, y0 + bw * 0.6, x1 - bw * 0.6, y1 - bw * 0.6)) * m * 0.8)
    n = max(1, int(round(w / max(h, 1e-3) * 1.4)))
    for i in range(n):
        mx = x0 + w * (i + 0.5) / n
        my = (y0 + y1) / 2
        dm = poly([(mx - w / n * 0.38, my), (mx, my - h * 0.28), (mx + w / n * 0.38, my), (mx, my + h * 0.28)])
        cv.over(b1, dm * m)
        cv.over(b2, poly([(mx - w / n * 0.2, my), (mx, my - h * 0.14), (mx + w / n * 0.2, my), (mx, my + h * 0.14)]) * m)
        cv.over(base, ell(mx, my, w / n * 0.06, h * 0.05) * m)


def _freud_room(cv):
    rng = cv.rng
    cv.fill(texg(cv, vgrad('#7a3a2a', '#4a2018', 0.0, 0.8), 16, 0.12))
    # window with lace curtains at the left, afternoon light
    wm = rect(-0.22, 0.06, -0.02, 0.62)
    S(cv, wm, vgrad('#fff4dc', '#f2dcb4', 0.06, 0.62), bv=0.006, depth=-1, gl=0.1, sh=0, ol=0.5)
    lace = np.clip((np.sin(XN * 220) * np.sin(YN * 220) + 0.4 * noise(rng, 50, 2) - 0.2), 0, 1)
    cv.over('#fbf6ea', wm * (0.55 + 0.35 * lace))
    D(cv, rect(-0.24, 0.04, 0.0, 0.07), '#4a2a18', bv=0.004)
    cv.add('#ffe6b0', blur(poly([(-0.02, 0.10), (-0.02, 0.60), (0.95, 1.05), (0.55, 1.05)]), 0.05) * 0.16)
    # rug hung on the wall above the couch
    rm = rect(0.02, 0.12, 0.56, 0.50)
    S(cv, rm, '#9a2a24', bv=0.01, gl=0.15, sh=0.35)
    rug_paint(cv, rm, 0.02, 0.12, 0.56, 0.50, '#8a2420', '#24406e', '#d8b058', rng)
    for (x0, y0, x1, y1) in ((0.575, 0.14, 0.645, 0.24), (0.575, 0.30, 0.645, 0.40)):
        picture(cv, x0, y0, x1, y1, '#d8cbb0', fcol='#3a2a1a', fw=0.008, sh=0.3)
    # glass cabinet of antiquities at the right
    cx0, cx1 = 0.66, 0.98
    S(cv, rect(cx0, 0.08, cx1, 0.80), '#3a2414', bv=0.01, gl=0.3, sh=0.45)
    S(cv, rect(cx0 + 0.02, 0.10, cx1 - 0.02, 0.76), '#5a3a26', bv=0.004, depth=-1, gl=0.1, sh=0)
    kinds = ['stand', 'bust', 'seat', 'vase', 'animal', 'stand', 'bust', 'vase']
    cols = ['#b88a4a', '#d8ccb0', '#3a5a4a', '#c8784a', '#8a6a3a', '#e0d4bc', '#6a7a5a', '#a0602a']
    for j, y in enumerate((0.25, 0.42, 0.59, 0.755)):
        D(cv, rect(cx0 + 0.02, y, cx1 - 0.02, y + 0.012), '#6a4a30', bv=0.003)
        x = cx0 + 0.04
        i = j
        while x < cx1 - 0.04:
            h = 0.07 + 0.05 * rng.random()
            statuette(cv, x, y, h, kinds[i % 8], cols[(i * 3 + j) % 8])
            x += 0.035 + 0.02 * rng.random()
            i += 1
    cv.add('#ffffff', blur(poly([(cx0 + 0.04, 0.10), (cx0 + 0.09, 0.10), (cx0 + 0.02, 0.76), (cx0 - 0.03, 0.76)]), 0.01) * 0.12)
    S(cv, union(*[rect(x - 0.006, 0.08, x + 0.006, 0.80) for x in (cx0 + 0.01, (cx0 + cx1) / 2, cx1 - 0.01)]), '#3a2414', bv=0.004, sh=0.2)
    # bookshelves at the far right
    S(cv, rect(1.02, 0.04, XMAX + 0.05, 0.80), '#3a2414', bv=0.008, sh=0.4)
    for y in (0.20, 0.38, 0.56, 0.74):
        x = 1.04
        while x < XMAX:
            w = 0.012 + 0.012 * rng.random()
            hh = 0.10 + 0.04 * rng.random()
            c = ['#6a2a20', '#2a3a5a', '#4a5a2a', '#8a6a3a', '#3a2a20'][int(rng.integers(0, 5))]
            D(cv, rect(x, y - hh, x + w, y), c, bv=0.003)
            x += w + 0.002
        D(cv, rect(1.03, y, XMAX + 0.05, y + 0.012), '#5a3a26', bv=0.003)
    # floor and carpet
    D(cv, rect(XMIN - 0.05, 0.80, XMAX + 0.05, 1.05), texg(cv, vgrad('#5a3420', '#2a160c', 0.8, 1.0), 30, 0.15), bv=0.003)
    fm = poly([(-0.10, 0.84), (0.80, 0.84), (0.90, 1.0), (-0.20, 1.0)])
    rug_paint(cv, fm, -0.20, 0.84, 0.90, 1.0, '#7a2420', '#1e3050', '#c8a050', rng)
    # the armchair at the head of the couch
    S(cv, rrect(-0.24, 0.48, -0.06, 0.86, 0.05), '#3a5a40', bv=0.04, gl=0.3)
    S(cv, rrect(-0.25, 0.64, -0.03, 0.82, 0.04), '#4a6a4c', bv=0.04, gl=0.3)
    # the couch with its rug and cushions
    S(cv, rects([(0.03, 0.80, 0.05, 0.86), (0.57, 0.80, 0.59, 0.86)]), '#2a1a10', bv=0.004)
    S(cv, rrect(0.0, 0.62, 0.62, 0.81, 0.03), '#5a2a20', bv=0.03, gl=0.3)
    cm = poly([(0.06, 0.60), (0.63, 0.60), (0.65, 0.66), (0.63, 0.86), (0.04, 0.86), (0.06, 0.66)])
    S(cv, cm, '#9a2a24', bv=0.02, gl=0.2, sh=0.3)
    rug_paint(cv, cm, 0.04, 0.60, 0.65, 0.86, '#a02c26', '#24406e', '#d8b058', rng)
    S(cv, spoly([(0.02, 0.62), (0.03, 0.50), (0.10, 0.47), (0.17, 0.52), (0.16, 0.62)]), '#c89a3a', bv=0.03, gl=0.35)
    S(cv, spoly([(0.10, 0.62), (0.13, 0.53), (0.22, 0.52), (0.25, 0.60), (0.22, 0.64)]), '#4a6a8a', bv=0.03, gl=0.35)
    # the desk with statues, ashtray and cigar
    S(cv, rect(0.70, 0.78, 1.20, 0.83), '#4a2a16', bv=0.008, gl=0.4, sh=0.45)
    S(cv, rect(0.72, 0.83, 1.18, 1.05), grain_field(cv, '#3a2212', 90, vertical=False, k=0.2), bv=0.008, gl=0.25)
    for i, x in enumerate((0.76, 0.84, 1.08, 1.15)):
        statuette(cv, x, 0.785, 0.10 + 0.03 * (i % 2), ['stand', 'seat', 'bust', 'animal'][i], ['#c8a060', '#5a6a4a', '#e0d4bc', '#8a5a2a'][i])
    S(cv, ell(0.97, 0.775, 0.045, 0.014), '#c8b080', bv=0.006, gl=0.7, sh=0.3)
    S(cv, line([(0.95, 0.768), (1.02, 0.762)], 0.009), '#6a3a1a', bv=0.003, gl=0.3, sh=0.2)
    cv.add('#ff6a20', ell(1.022, 0.762, 0.005))
    sm = sline([(1.024, 0.755), (1.02, 0.70), (1.04, 0.64), (1.025, 0.58)], 0.006)
    cv.over('#e8e4dc', blur(sm, 0.004) * 0.5)


@scene
def hz_expert_systems_office():
    cv = FCanvas(84120)
    cv.fill(texg(cv, vgrad('#c8c0ac', '#8a8270', 0.0, 0.7), 10, 0.08))
    D(cv, rect(-0.1, 0.70, 1.1, 1.05), texg(cv, vgrad('#7a6a52', '#4a3e30', 0.7, 1.0), 20, 0.12), bv=0.004)
    beige = '#e2d8bc'
    S(cv, rrect(0.12, 0.14, 0.66, 0.64, 0.03), beige, bv=0.03, gl=0.35, sh=0.45)
    scr = rrect(0.17, 0.19, 0.61, 0.56, 0.03)
    S(cv, scr, '#0a120c', bv=0.02, depth=-1.0, gl=0.3, sh=0)
    rng = cv.rng
    lm = Z()
    for r_ in range(7):
        y = 0.24 + r_ * 0.045
        x = 0.21 + (0.03 if r_ % 3 else 0.0)
        kw = rect(x, y - 0.011, x + 0.035, y + 0.011)
        lm = union(lm, kw)
        x += 0.05
        while x < 0.55:
            L = 0.02 + 0.05 * rng.random()
            lm = union(lm, rect(x, y - 0.008, min(x + L, 0.56), y + 0.008))
            x += L + 0.018
    cv.glow(lm * scr, '#3aff6a', 0.012, 0.6)
    cv.over('#7aff9a', lm * scr * 0.95)
    cv.add('#4aff7a', scr * 0.05)
    S(cv, poly([(0.08, 0.70), (0.70, 0.70), (0.74, 0.84), (0.04, 0.84)]), beige, bv=0.015, gl=0.3, sh=0.4)
    km = Z()
    for r_ in range(3):
        for c_ in range(10):
            x = 0.10 + c_ * 0.058 + r_ * 0.012
            y = 0.72 + r_ * 0.035
            km = union(km, rect(x, y, x + 0.042, y + 0.025))
    D(cv, km, '#c8bc9e', bv=0.004)
    for i in range(6):
        y = 0.86 - i * 0.045
        S(cv, rect(0.70 - i * 0.004, y - 0.04, 0.94 + i * 0.003, y), '#f4f2ea', bv=0.004, gl=0.1, sh=0.25)
        cv.over('#bfe2b8', rect(0.72, y - 0.03, 0.92, y - 0.018) * 0.7)
    sh_ = poly([(0.70, 0.62), (0.94, 0.62), (0.97, 0.66), (0.98, 0.94), (0.92, 0.96), (0.93, 0.68), (0.71, 0.66)])
    S(cv, sh_, '#f6f4ec', bv=0.004, gl=0.1, sh=0.2)
    cv.over('#cfe8c8', union(rect(0.72, 0.635, 0.92, 0.648), rect(0.945, 0.70, 0.958, 0.90)) * sh_)
    return fin(cv, 'steel')


def _shakey(cv, x, base, s, tilt=0.0, grey='#9aa0a8', orange='#ff7a1a'):
    """Shakey: wheeled base, electronics box, tall mast with TV camera and range finder, whip antenna."""
    f = lambda u, v: rp((x + u * s, base - v * s), (x, base), -tilt)
    R_ = lambda u0, v0, u1, v1: poly([f(u0, v0), f(u1, v0), f(u1, v1), f(u0, v1)])
    ow = mw(0.012, 0.005)
    S(cv, line([f(-0.12, 1.02), f(-0.17, 1.34)], mw(0.012, 0.004)), '#2a2a2a', bv=0.002, sh=0.2, ow=ow)
    S(cv, union(line([f(-0.30, 0.10), f(-0.38, 0.06)], mw(0.008, 0.003)), line([f(0.30, 0.10), f(0.38, 0.06)], mw(0.008, 0.003))), '#2a2a2a', bv=0.002, sh=0.1)
    for u in (-0.17, 0.17):
        S(cv, ell(f(u, 0.065)[0], f(u, 0.065)[1], 0.065 * s), '#141416', bv=0.02 * s, gl=0.3, sh=0.3)
        D(cv, ell(f(u, 0.065)[0], f(u, 0.065)[1], 0.025 * s), '#6a6c70', bv=0.006 * s)
    S(cv, R_(-0.30, 0.17, 0.30, 0.07), '#2e3034', bv=0.02 * s, gl=0.3)
    S(cv, R_(-0.24, 0.50, 0.24, 0.17), grey, bv=0.03 * s, gl=0.35)
    D(cv, R_(-0.20, 0.44, 0.04, 0.24), darken(grey, 0.25), bv=0.01 * s)
    D(cv, R_(0.08, 0.44, 0.20, 0.38), orange, bv=0.008 * s)
    for k in range(3):
        cv.add('#7affa0' if k != 1 else '#ff5a4a', ell(f(0.10 + 0.04 * k, 0.30)[0], f(0.10 + 0.04 * k, 0.30)[1], 0.012 * s))
    S(cv, R_(-0.17, 0.62, 0.17, 0.50), darken(grey, 0.18), bv=0.02 * s, gl=0.3)
    S(cv, R_(-0.03, 0.92, 0.03, 0.62), '#1c1c20', bv=0.01 * s, gl=0.3)
    S(cv, R_(-0.14, 1.03, 0.11, 0.90), grey, bv=0.02 * s, gl=0.4)
    S(cv, ell(f(0.13, 0.965)[0], f(0.13, 0.965)[1], 0.05 * s), '#121418', bv=0.015 * s, gl=0.8)
    cv.add('#8ac0ff', ell(f(0.135, 0.975)[0], f(0.135, 0.975)[1], 0.015 * s) * 0.8)
    S(cv, R_(-0.10, 1.10, 0.06, 1.03), orange, bv=0.012 * s, gl=0.4)
    S(cv, ell(f(0.075, 1.065)[0], f(0.075, 1.065)[1], 0.025 * s), '#1a1a1a', bv=0.008 * s, gl=0.8)


@wonder
def hz_shakey():
    cv = FCanvas(84121)
    if ICON:
        cv.fill(texg(cv, vgrad('#b8d0b0', '#8aa884', 0.0, 0.78), 12, 0.08))
        S(cv, rect(0.06, 0.24, 0.30, 0.78), '#3a4a3c', bv=0.008, depth=-1, gl=0.05, sh=0)
        D(cv, sub(rect(0.04, 0.22, 0.32, 0.78), rect(0.06, 0.24, 0.30, 0.78)), '#6a7a64', bv=0.004)
        D(cv, rect(-0.1, 0.76, 1.1, 1.05), texg(cv, vgrad('#a8a090', '#7a7264', 0.76, 1.0), 20, 0.1), bv=0.004)
        D(cv, rect(-0.1, 0.74, 1.1, 0.77), '#6a7a64', bv=0.003)
        S(cv, rect(0.78, 0.66, 0.93, 0.80), '#ff8a2a', bv=0.02, gl=0.4)
        cv.mul(blur(ell(0.55, 0.875, 0.24, 0.025), 0.01), 0.45)
        _shakey(cv, 0.53, 0.875, 0.60)
        return fin(cv, 'gold', 'gold')
    _shakey_splash(cv)
    return fin(cv, 'gold', 'gold')


def _shakey_splash(cv):
    rng = cv.rng
    cv.fill(texg(cv, vgrad('#c4d8bc', '#98b490', 0.0, 0.70), 12, 0.07))
    D(cv, rect(XMIN - 0.05, 0.08, XMAX + 0.05, 0.10), '#e8eee2', bv=0.003)
    for (a, b_) in ((-0.06, 0.12), (0.84, 1.02)):
        S(cv, rect(a, 0.22, b_, 0.70), '#3c4c3e', bv=0.008, depth=-1, gl=0.05, sh=0)
        D(cv, sub(rect(a - 0.015, 0.205, b_ + 0.015, 0.70), rect(a, 0.22, b_, 0.70)), '#6e8268', bv=0.004)
    D(cv, rect(XMIN - 0.05, 0.68, XMAX + 0.05, 1.05), texg(cv, vgrad('#b4ac9a', '#7e7666', 0.68, 1.0), 25, 0.1), bv=0.003)
    D(cv, rect(XMIN - 0.05, 0.665, XMAX + 0.05, 0.69), '#6e8268', bv=0.003)
    # platform, ramp and the block
    S(cv, rect(0.62, 0.70, 0.92, 0.84), grain_field(cv, '#b08a5a', 160, vertical=False, k=0.18), bv=0.01, gl=0.25, sh=0.4)
    D(cv, rect(0.62, 0.68, 0.92, 0.71), '#c8a070', bv=0.004)
    ramp = poly([(0.30, 0.86), (0.62, 0.69), (0.62, 0.74), (0.33, 0.885)])
    S(cv, ramp, '#c09a68', bv=0.008, gl=0.25, sh=0.4)
    S(cv, poly([(0.62, 0.69), (0.62, 0.84), (0.36, 0.84)]), '#8a6a44', bv=0.006, sh=0.2)
    S(cv, rect(0.75, 0.565, 0.87, 0.685), '#ff8a2a', bv=0.02, gl=0.4)
    cv.mul(blur(poly([(0.38, 0.84), (0.54, 0.75), (0.58, 0.77), (0.42, 0.86)]), 0.01), 0.35)
    _shakey(cv, 0.47, 0.785, 0.34, tilt=27)
    # the console, the teletype and the researchers
    for x, coat, tie, hair, hc_ in ((-0.16, '#f2f2ee', '#3a4a7a', 'short', '#3a2a1a'), (-0.02, '#c8dcef', '#7a2a2a', 'bald', '#6a5a4a'), (0.12, '#f4f0e6', '#2a2a2a', 'short', '#1a1410')):
        b, hc, hr = man(cv, x, 0.94, 0.42, 1, coat, skin='#e8b896', legc='#3a3a44', sleeve=0.45,
                        arms=([(0.06, 0.58), (0.10, 0.46)], [(0.10, 0.58), (0.20, 0.52)]), expr='wonder', hair=hair, hairc=hc_, look=(1, 0.3))
        D(cv, poly([(x + 0.004, 0.94 - 0.42 * 0.74), (x + 0.012, 0.94 - 0.42 * 0.74), (x + 0.014, 0.94 - 0.42 * 0.5), (x + 0.004, 0.94 - 0.42 * 0.48)]), tie, bv=0.002)
    S(cv, rect(-0.24, 0.70, 0.20, 0.95), '#8a9098', bv=0.012, gl=0.35, sh=0.45)
    D(cv, poly([(-0.24, 0.70), (0.20, 0.70), (0.17, 0.64), (-0.21, 0.64)]), '#a8aeb4', bv=0.008)
    lm = Z()
    for i in range(16):
        for j in range(2):
            x, y = -0.21 + i * 0.024, 0.66 + j * 0.022
            if rng.random() < 0.55:
                lm = union(lm, ell(x, y, 0.005))
    cv.glow(lm, '#ffcf40', 0.01, 0.6)
    cv.add('#ffe080', lm)
    S(cv, rect(0.20, 0.62, 0.30, 0.80), '#dcd2b8', bv=0.01, gl=0.3, sh=0.4)
    S(cv, rect(0.21, 0.56, 0.29, 0.62), '#f6f4ea', bv=0.004, gl=0.1, sh=0.2)
    S(cv, rects([(0.215, 0.80, 0.225, 0.95), (0.275, 0.80, 0.285, 0.95)]), '#5a5a5a', bv=0.003)


@scene
def hz_cognitive_therapy_clinic():
    cv = FCanvas(84122)
    cv.fill(texg(cv, rgrad(0.5, 0.42, 0.85, '#7ac8c4', '#2a7a7a'), 10, 0.08))
    cl = union(ell(0.52, 0.44, 0.30, 0.20), ell(0.30, 0.42, 0.13, 0.13), ell(0.74, 0.42, 0.13, 0.13), ell(0.40, 0.30, 0.13, 0.12),
               ell(0.62, 0.29, 0.14, 0.12), ell(0.42, 0.56, 0.13, 0.10), ell(0.64, 0.56, 0.13, 0.10))
    S(cv, cl, '#fbfdfc', bv=0.03, gl=0.2, sh=0.35)
    S(cv, ell(0.23, 0.72, 0.045), '#fbfdfc', bv=0.015, gl=0.2, sh=0.3)
    S(cv, ell(0.15, 0.84, 0.028), '#fbfdfc', bv=0.01, gl=0.2, sh=0.3)
    pts = []
    for t in np.linspace(0, 1, 120):
        x = 0.24 + 0.25 * t + 0.045 * math.cos(t * 38) * (1 - t)
        y = 0.43 + 0.09 * math.sin(t * 27 + 1.0) * (1 - t) ** 0.8 + 0.03 * math.sin(t * 61) * (1 - t)
        pts.append((x, y))
    pts += [(0.62, 0.43), (0.80, 0.43)]
    S(cv, line(pts, mw(0.016, 0.007)), '#2a2e33', bv=0.004, gl=0.2, sh=0.15, ol=0.2)
    return fin(cv, 'steel')


def shield_m(cx, cy, w, h):
    """Heater shield with a flat top."""
    return poly(cr([(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy - h * 0.05), (cx + w * 0.36, cy + h * 0.3),
                    (cx, cy + h / 2), (cx - w * 0.36, cy + h * 0.3), (cx - w / 2, cy - h * 0.05)], 4, True))


@wonder
def hz_capstone_mind():
    cv = FCanvas(84123)
    if ICON:
        field(cv, '#2a3c66', '#0c1428')
        sm = shield_m(0.54, 0.53, 0.66, 0.74)
        S(cv, sm, '#d8dee6', bv=0.03, gl=0.7, sh=0.45)
        inner = shield_m(0.54, 0.53, 0.56, 0.64)
        S(cv, inner, vgrad('#2a4a8a', '#14244a', 0.2, 0.85), bv=0.02, depth=-1, gl=0.2, sh=0)
        brain_paint(cv, 0.545, 0.47, 0.44, '#e8eef4', '#8a98b0', sh=0.3)
        cv.glow(ell(0.53, 0.43, 0.04), '#ff3a2a', 0.05, 1.0)
        S(cv, union(rect(0.515, 0.38, 0.545, 0.48), rect(0.48, 0.415, 0.58, 0.445)), '#e8302a', bv=0.008, gl=0.6, sh=0.2, ol=0.4)
        return fin(cv, 'silver', 'silver')
    _mni_splash(cv)
    return fin(cv, 'silver', 'silver')


def _mni_splash(cv):
    rng = cv.rng
    cv.fill(texg(cv, vgrad('#a8b8b4', '#7a8a88', 0.0, 0.75), 12, 0.06))
    tiles = np.clip((np.abs(((XN / 0.05) % 1.0) - 0.5) > 0.47) * 1.0 + (np.abs(((YN / 0.05) % 1.0) - 0.5) > 0.47) * 1.0, 0, 1)
    cv.mul(tiles * band(0.36, 0.75), 0.12)
    # the window: Mount Royal and the grey stone tower of the Institute at dusk
    wm = rect(-0.23, 0.06, 0.13, 0.58)

    def view(c):
        c.over(vgrad('#3a4a7a', '#e8a070', 0.06, 0.58), wm)
        c.over('#2a3a2c', poly([(-0.3, 0.42), (-0.1, 0.30), (0.05, 0.27), (0.2, 0.36), (0.2, 0.6), (-0.3, 0.6)], soft=2.0))
        tw = union(rect(-0.07, 0.17, 0.0, 0.50), rect(-0.085, 0.24, 0.015, 0.50), rect(-0.13, 0.34, 0.06, 0.50), poly([(-0.07, 0.17), (-0.035, 0.12), (0.0, 0.17)]))
        c.over('#8a8c90', tw)
        c.over('#5a5c62', rect(-0.035, 0.17, 0.0, 0.50) * tw)
        for yy in np.arange(0.20, 0.48, 0.035):
            c.add('#ffd88a', rects([(-0.06, yy, -0.05, yy + 0.015), (-0.03, yy, -0.02, yy + 0.015)]) * 0.8)
        c.over('#1e2a1e', poly([(-0.3, 0.52), (-0.15, 0.46), (0.0, 0.50), (0.2, 0.47), (0.2, 0.6), (-0.3, 0.6)], soft=2.0))
    inside(cv, wm, view)
    D(cv, sub(rect(-0.25, 0.04, 0.15, 0.60), wm), '#c8ccc8', bv=0.006)
    cv.over('#c8ccc8', union(rect(-0.055, 0.06, -0.045, 0.58), rect(-0.23, 0.31, 0.13, 0.32)) * wm)
    D(cv, rect(XMIN - 0.05, 0.75, XMAX + 0.05, 1.05), texg(cv, vgrad('#8a9894', '#5a6664', 0.75, 1.0), 20, 0.08), bv=0.003)
    # the overhead lamp and its warm light
    cv.add('#fff0c8', blur(poly([(0.48, 0.14), (0.66, 0.14), (0.86, 0.80), (0.30, 0.80)]), 0.05) * 0.22)
    S(cv, rect(0.565, -0.02, 0.575, 0.08), '#5a6060', bv=0.003)
    S(cv, ell(0.57, 0.12, 0.10, 0.045), '#d8dcd8', bv=0.02, gl=0.6)
    cv.glow(ell(0.57, 0.15, 0.07, 0.02), '#fff4d0', 0.04, 0.9)
    # the paper map of the brain on its stand, the assistant noting answers
    def bmap(c, m, x0, y0, x1, y1):
        c.over('#f4f0e4', m)
        brain_paint(c, (x0 + x1) / 2 + 0.01, (y0 + y1) / 2 - 0.01, (x1 - x0) * 0.85, '#f2e4dc', '#b89088', ol=0.3, sh=0.0)
        for (u, v) in ((0.35, 0.35), (0.5, 0.3), (0.62, 0.42), (0.45, 0.5), (0.3, 0.48), (0.56, 0.58)):
            S(c, rect(x0 + (x1 - x0) * u - 0.008, y0 + (y1 - y0) * v - 0.006, x0 + (x1 - x0) * u + 0.008, y0 + (y1 - y0) * v + 0.006), '#ffffff', bv=0.002, sh=0.3, ol=0.4, ow=0.003)
    S(cv, rects([(0.115, 0.56, 0.125, 0.90), (0.265, 0.56, 0.275, 0.90)]), '#5a5e60', bv=0.003)
    picture(cv, 0.08, 0.26, 0.31, 0.58, bmap, fcol='#9aa0a0', fw=0.008)
    b, h_ = sitting(cv, 0.34, 0.86, 0.36, 1, '#eef2f0', '#ecc4a6', arms=([(0.38, 0.74), (0.42, 0.72)], [(0.39, 0.74), (0.44, 0.71)]),
                    legc='#d8dcda', shoe='#2a2a2a', expr='calm', hair='bun', hairc='#5a3a24')
    S(cv, poly([(0.405, 0.695), (0.46, 0.70), (0.455, 0.735), (0.40, 0.73)]), '#f8f6ee', bv=0.003, sh=0.2, ow=0.003)
    S(cv, rect(0.25, 0.86, 0.36, 0.88), '#6a7070', bv=0.003)
    # the table, the draped patient, awake and speaking
    S(cv, rect(0.42, 0.62, 0.86, 0.68), '#3a6a5a', bv=0.012, gl=0.3, sh=0.45)
    S(cv, rect(0.60, 0.68, 0.66, 0.92), '#7a8484', bv=0.008, gl=0.4)
    S(cv, rect(0.54, 0.91, 0.72, 0.94), '#5a6464', bv=0.006)
    S(cv, spoly([(0.44, 0.63), (0.47, 0.57), (0.62, 0.555), (0.76, 0.57), (0.80, 0.62), (0.80, 0.66), (0.44, 0.66)]), '#4a8a6e', bv=0.03, gl=0.25)
    hx, hy, hr = 0.835, 0.585, 0.034
    hd(cv, hx, hy, hr, '#ecc4a6', d=-1, expr='calm', hair='short', hairc='#4a3020', tilt=-60)
    cv.over('#2a1a14', ell(hx - 0.012, hy + 0.016, 0.006, 0.004))
    tent = poly([(0.80, 0.50), (0.90, 0.48), (0.92, 0.56), (0.86, 0.565), (0.85, 0.53), (0.81, 0.535)])
    S(cv, tent, '#5aa88a', bv=0.012, gl=0.25, sh=0.3)
    S(cv, line([(0.79, 0.56), (0.94, 0.48)], 0.006), '#c8cccc', bv=0.002, sh=0.2)
    # the surgeon bending over the head
    b, hc, hr = man(cv, 0.97, 0.92, 0.56, -1, '#f4f6f4', skin='#e8bc9a', legc='#e8ecea', sleeve=1.0,
                    arms=([(0.14, 0.62), (0.22, 0.66)], [(0.18, 0.64), (0.25, 0.70)]), expr='calm', hair=None, lean=0.6)
    D(cv, ell(hc[0], hc[1] - hr * 0.35, hr * 1.08, hr * 0.8) * band(-1, hc[1] - hr * 0.1), '#e8f0ec', bv=0.004)
    D(cv, ellp(hc[0] - hr * 0.35, hc[1] + hr * 0.45, hr * 0.75, hr * 0.42, 0), '#dfe8e4', bv=0.004)
    # the instrument trolley
    S(cv, rect(1.06, 0.66, 1.24, 0.69), '#c8ced0', bv=0.006, gl=0.6)
    for (x, c) in ((1.09, '#d8dcdc'), (1.13, '#b8c0c4'), (1.18, '#d8dcdc')):
        D(cv, rect(x, 0.645, x + 0.03, 0.66), c, bv=0.003)
    S(cv, rects([(1.07, 0.69, 1.08, 0.94), (1.22, 0.69, 1.23, 0.94)]), '#8a9294', bv=0.003)


@scene
def hz_model_training_cluster():
    cv = FCanvas(84124)
    vx, vy = 0.5, 0.47
    cv.fill(vgrad('#1a2030', '#0a0c14', 0.0, 1.0))
    cm = poly([(-0.1, -0.05), (1.1, -0.05), (vx + 0.05, vy - 0.04), (vx - 0.05, vy - 0.04)])
    cv.over(vgrad('#f4f6f8', '#b8c0c8', 0.0, vy), cm)
    for k in (-0.6, -0.2, 0.2, 0.6):
        tr = poly([(0.5 + k * 0.6 - 0.05, -0.05), (0.5 + k * 0.6 + 0.05, -0.05), (vx + k * 0.05 + 0.006, vy - 0.04), (vx + k * 0.05 - 0.006, vy - 0.04)])
        S(cv, tr, '#e0b84a' if k in (-0.2, 0.2) else '#9aa4b0', bv=0.006, gl=0.4, sh=0.3)
    fl = poly([(-0.1, 1.05), (1.1, 1.05), (vx + 0.05, vy + 0.03), (vx - 0.05, vy + 0.03)])
    cv.over(vgrad('#1a2232', '#3a4458', vy, 1.0), fl)
    for sgn in (-1, 1):
        wall = poly([(0.5 + sgn * 0.62, -0.05), (vx + sgn * 0.05, vy - 0.04), (vx + sgn * 0.05, vy + 0.03), (0.5 + sgn * 0.62, 1.05)])
        S(cv, wall, '#14161c', bv=0.004, gl=0.2, sh=0)
        lm = Z()
        for z in (1.0, 1.35, 1.8, 2.5, 3.6, 5.5):
            xe = vx + sgn * 0.45 / z
            lm = union(lm, line([(xe, vy - 0.48 / z), (xe, vy + 0.52 / z)], mw(0.006, 0.003)))
            for j in range(8):
                ly = vy - 0.40 / z + j * 0.105 / z
                for i in range(3):
                    lx = xe - sgn * (0.03 + 0.06 * i) / z
                    if (i + j) % 3 != 1:
                        lm = union(lm, ell(lx, ly, 0.008 / z ** 0.5 * mw(1.4, 1.0)))
        cv.over('#2a3040', lm * 0.0)
        cv.glow(lm * wall, '#2a8cff', 0.012, 0.7)
        cv.add('#7ac0ff', lm * wall * 0.9)
    cv.add('#2a6aff', blur(fl * (1 - vmask(vy + 0.05, 1.0)), 0.04) * 0.15)
    cv.add('#3a8aff', blur(rect(vx - 0.06, vy - 0.04, vx + 0.06, vy + 0.03), 0.03) * 0.5)
    return fin(cv, 'steel')


@scene
def hz_crew_companion():
    cv = FCanvas(84125)
    cv.fill(vgrad('#3a4250', '#1a1e26', 0.0, 1.0))
    wm = rrect(0.10, 0.10, 0.90, 0.90, 0.12)
    def view(c):
        c.fill(vgrad('#02040c', '#0a1024', 0.0, 1.0))
        K.stars(c, 50)
        K.planet(c, 0.5, 1.55, 0.80, 'earth', light=(-0.3, -0.9))
    inside(cv, wm, view)
    S(cv, sub(rrect(0.06, 0.06, 0.94, 0.94, 0.14), wm), '#5a6270', bv=0.03, gl=0.4, sh=0)
    cv.glow(ell(0.5, 0.48, 0.28), '#8ac8ff', 0.05, 0.35)
    sp = ell(0.5, 0.48, 0.28)
    S(cv, sp, rgrad(0.40, 0.36, 0.45, '#ffffff', '#b8c2cc'), bv=0.12, depth=1.3, gl=0.5, sh=0.3)
    for (fx, fy, r_) in ((0.24, 0.50, 0.05), (0.76, 0.50, 0.05), (0.5, 0.22, 0.045), (0.36, 0.71, 0.04), (0.64, 0.71, 0.04)):
        D(cv, ell(fx, fy, r_), '#6a7480', bv=0.01, depth=-1)
        cv.mul(union(*[line([(fx, fy), (fx + r_ * 0.9 * math.cos(a), fy + r_ * 0.9 * math.sin(a))], mw(0.008, 0.003)) for a in (0.3, 2.4, 4.5)]) * ell(fx, fy, r_), 0.5)
    sc = rrect(0.37, 0.39, 0.63, 0.60, 0.05)
    S(cv, sc, '#101a2c', bv=0.012, depth=-1, gl=0.4, sh=0)
    face = union(ell(0.45, 0.47, 0.022, 0.03), ell(0.55, 0.47, 0.022, 0.03), arc(0.5, 0.51, 0.06, 0.04, 20, 160, mw(0.016, 0.007)))
    cv.glow(face, '#3ab0ff', 0.015, 0.8)
    cv.add('#8ad8ff', face)
    return fin(cv, 'steel')


@scene
def hz_memory_clinic():
    cv = FCanvas(84126)
    cv.fill(texg(cv, rgrad(0.5, 0.42, 0.85, '#dcecf6', '#8eb4d2'), 10, 0.06))
    cer, cbl, stem = brain_m(0.60, 0.36, 0.66)
    bm = union(cer, cbl, stem)
    cv.over('#f6d0dc', bm * 0.5)
    n = noise(cv.rng, 8, 2)
    folds = np.clip(1 - np.abs(np.sin(n * 26 + XN * 14)) * 5, 0, 1)
    cv.over('#e090a8', folds * blur(cer, 0.02) * 0.4)
    cv.over('#c86a88', edge(bm, 0.006) * 0.85)
    glove = '#8cc6ec'
    hx, hy, hs, ang = 0.34, 0.76, 0.44, 30
    S(cv, sline([(0.02, 1.10), (0.16, 0.94), (0.27, 0.84)], 0.21), glove, bv=0.07, gl=0.4, sh=0.4)
    D(cv, sline([(0.02, 1.10), (0.10, 1.01)], 0.23), lighten(glove, 0.15), bv=0.04)
    hm = hand_m(hx, hy, hs, ang, flip=1, curl=(0, 1, 1, 1), thumb=-62)
    S(cv, hm, glove, bv=0.05, gl=0.55, sh=0.4)
    tx, ty = finger_tip(hx, hy, hs, ang, 1, 0, curl=(0, 1, 1, 1))
    ix, iy = tx + 0.005, ty - 0.045
    imp = rot(rrect(ix - 0.08, iy - 0.024, ix + 0.08, iy + 0.024, 0.024), 18, ix, iy)
    cv.mul(blur(shift(imp, 0.008, 0.014), 0.008), 0.35)
    S(cv, imp, hgrad('#f6f8fa', '#8a949e', ix - 0.08, ix + 0.08), bv=0.022, gl=0.9, sh=0)
    D(cv, rot(rect(ix + 0.02, iy - 0.024, ix + 0.032, iy + 0.024), 18, ix, iy), '#e0b850', bv=0.004, gl=0.7)
    return fin(cv, 'steel')


def head_profile_m(cx, cy, s, d=1):
    """Filled head-and-neck silhouette in profile facing d."""
    prof = [(-0.16, 0.48), (-0.17, 0.32), (-0.28, 0.16), (-0.30, -0.06), (-0.24, -0.24), (-0.10, -0.34), (0.06, -0.35), (0.18, -0.28),
            (0.24, -0.16), (0.25, -0.08), (0.245, -0.05), (0.31, 0.05), (0.255, 0.08), (0.265, 0.12), (0.24, 0.14), (0.25, 0.17),
            (0.23, 0.21), (0.235, 0.25), (0.17, 0.29), (0.10, 0.29), (0.10, 0.48)]
    return poly(cr([(cx + d * u * s, cy + v * s) for (u, v) in prof], 6, True))


@scene
def hz_neuroprotection_ward():
    cv = FCanvas(84127)
    K.space(cv, '#0a1640', neb='#14306a', nstars=50)
    hx = regpoly(0.5, 0.5, 0.39, 6, rot=0.0)
    hi = regpoly(0.5, 0.5, 0.35, 6, rot=0.0)
    cv.add('#3a6ad0', hi * 0.22)
    cv.glow(sub(hx, hi), '#ffb840', 0.04, 0.9)
    S(cv, sub(hx, hi), '#ffd070', bv=0.008, gl=0.7, sh=0, ol=0.3)
    hm = head_profile_m(0.52, 0.50, 0.62, d=-1) * hi
    S(cv, hm, vgrad('#ffffff', '#c8d4e4', 0.2, 0.8), bv=0.04, gl=0.4, sh=0.3)
    for (x0, y0, x1, y1, rx, ry) in ((1.0, 0.04, 0.80, 0.24, 0.98, 0.14), (1.0, 0.36, 0.90, 0.42, 1.0, 0.56), (0.70, -0.02, 0.62, 0.15, 0.50, 0.04),
                                     (1.0, 0.70, 0.88, 0.70, 0.98, 0.84)):
        rm = line([(x0, y0), (x1, y1)], mw(0.012, 0.005))
        bm = line([(x1, y1), (rx, ry)], mw(0.008, 0.004))
        cv.glow(rm, '#ffe6a0', 0.01, 0.7)
        cv.add('#fff6e0', rm)
        cv.add('#ffd080', bm * 0.7)
        glowdot(cv, x1, y1, 0.012, '#ffd070', g=3)
    return fin(cv, 'steel')


@scene
def hz_algorithm_audit_office():
    cv = FCanvas(84128)
    cv.fill(texg(cv, rgrad(0.45, 0.40, 0.9, '#fbfaf6', '#d8d4c8'), 20, 0.05))
    ink = '#2a2e3a'

    def chart(c, k=1.0, ox=0.0, oy=0.0):
        bxs = [(0.17, 0.12, 0.41, 0.24), (0.17, 0.40, 0.41, 0.52), (0.52, 0.12, 0.76, 0.24), (0.52, 0.48, 0.76, 0.60)]
        for (a, b_, cc, d) in bxs:
            m = rrect(ox + a * k, oy + b_ * k, ox + cc * k, oy + d * k, 0.012 * k)
            S(c, m, '#ffffff', bv=0.008 * k, gl=0.2, sh=0.25, ol=0.0)
            c.over(ink, edge(m, 0.004) * 0.9)
        dm = poly([(ox + 0.29 * k, oy + 0.64 * k), (ox + 0.37 * k, oy + 0.72 * k), (ox + 0.29 * k, oy + 0.80 * k), (ox + 0.21 * k, oy + 0.72 * k)])
        S(c, dm, '#ffffff', bv=0.008 * k, gl=0.2, sh=0.25, ol=0.0)
        c.over(ink, edge(dm, 0.004) * 0.9)
        ar = lines([((ox + 0.29 * k, oy + 0.24 * k), (ox + 0.29 * k, oy + 0.38 * k)), ((ox + 0.41 * k, oy + 0.18 * k), (ox + 0.50 * k, oy + 0.18 * k)),
                    ((ox + 0.64 * k, oy + 0.24 * k), (ox + 0.64 * k, oy + 0.46 * k)), ((ox + 0.29 * k, oy + 0.52 * k), (ox + 0.29 * k, oy + 0.62 * k))], mw(0.012, 0.005) * k)
        heads = polys([[(ox + 0.27 * k, oy + 0.37 * k), (ox + 0.31 * k, oy + 0.37 * k), (ox + 0.29 * k, oy + 0.40 * k)],
                       [(ox + 0.49 * k, oy + 0.16 * k), (ox + 0.49 * k, oy + 0.20 * k), (ox + 0.52 * k, oy + 0.18 * k)],
                       [(ox + 0.62 * k, oy + 0.45 * k), (ox + 0.66 * k, oy + 0.45 * k), (ox + 0.64 * k, oy + 0.48 * k)],
                       [(ox + 0.27 * k, oy + 0.61 * k), (ox + 0.31 * k, oy + 0.61 * k), (ox + 0.29 * k, oy + 0.64 * k)]])
        c.over(ink, union(ar, heads))
        c.glow(ell(ox + 0.64 * k, oy + 0.35 * k, 0.03 * k), '#ff3a2a', 0.02 * k, 0.6)
        S(c, ell(ox + 0.64 * k, oy + 0.35 * k, 0.03 * k), '#e82a2a', bv=0.012 * k, gl=0.7, sh=0.2, ol=0.4)
    chart(cv)
    lx, ly, lr = 0.62, 0.40, 0.17
    lens = ell(lx, ly, lr)
    def mag(c):
        c.fill(texg(c, rgrad(0.45, 0.40, 0.9, '#fbfaf6', '#d8d4c8'), 20, 0.05))
        chart(c, 1.6, lx - 0.64 * 1.6 + 0.0, ly - 0.35 * 1.6)
        c.add('#cfe6ff', lens * 0.12)
    inside(cv, lens, mag)
    cv.add('#ffffff', ell(lx - lr * 0.4, ly - lr * 0.45, lr * 0.3, lr * 0.16, soft=3) * 0.5)
    S(cv, line([(lx + lr * 0.75, ly + lr * 0.75), (0.92, 0.90)], 0.06), '#3a2a1e', bv=0.02, gl=0.4, sh=0.45)
    S(cv, ring(lx, ly, lr + 0.02, lr + 0.02, 0.04), '#d8a848', bv=0.016, gl=0.75, sh=0.4)
    return fin(cv, 'steel')


@wonder
def hz_ai_safety_institute():
    cv = FCanvas(84129)
    if ICON:
        field(cv, '#2a3a5c', '#0a1224')
        sm = shield_m(0.55, 0.54, 0.64, 0.74)
        S(cv, sm, '#d4dae2', bv=0.03, gl=0.7, sh=0.45)
        inner = shield_m(0.55, 0.54, 0.54, 0.64)
        S(cv, inner, vgrad('#22345e', '#101a34', 0.2, 0.9), bv=0.02, depth=-1, gl=0.2, sh=0)
        tr = lines([((0.34, 0.30), (0.42, 0.30), (0.46, 0.36)), ((0.76, 0.30), (0.68, 0.30), (0.64, 0.36)), ((0.32, 0.50), (0.40, 0.50)),
                    ((0.78, 0.50), (0.70, 0.50)), ((0.38, 0.66), (0.44, 0.60)), ((0.72, 0.66), (0.66, 0.60))], mw(0.012, 0.005))
        cv.over('#9aa8bc', tr * inner)
        cv.over('#c8d0dc', ells([(0.34, 0.30, 0.018, 0.018), (0.76, 0.30, 0.018, 0.018), (0.32, 0.50, 0.018, 0.018), (0.78, 0.50, 0.018, 0.018),
                                 (0.38, 0.66, 0.016, 0.016), (0.72, 0.66, 0.016, 0.016)]))
        eye = inter(ell(0.55, 0.62 - 0.14, 0.17, 0.17), ell(0.55, 0.34 + 0.14, 0.17, 0.17))
        eye = inter(ell(0.55, 0.55, 0.15, 0.15), ell(0.55, 0.41, 0.15, 0.15))
        S(cv, eye, '#f4f8fc', bv=0.015, gl=0.5, sh=0.2)
        cv.glow(ell(0.55, 0.48, 0.045), '#3aff8a', 0.03, 0.8)
        S(cv, ell(0.55, 0.48, 0.045), '#2ac870', bv=0.015, gl=0.8, sh=0)
        D(cv, ell(0.55, 0.48, 0.02), '#0a1a14', bv=0.006)
        S(cv, line([(0.48, 0.70), (0.53, 0.75), (0.63, 0.64)], mw(0.035, 0.016)), '#3ad870', bv=0.01, gl=0.6, sh=0.3)
        return fin(cv, 'silver', 'silver')
    _aisi_splash(cv)
    return fin(cv, 'silver', 'silver')


def _aisi_splash(cv):
    rng = cv.rng
    cv.fill(vgrad('#1a2440', '#0e1428', 0.0, 1.0))
    for y in (0.05, 0.12):
        cv.add('#dfe8ff', blur(rect(XMIN, y, XMAX, y + 0.008), 0.004) * 0.6)
    # the evaluation wall
    gx0, gy0, gx1, gy1 = -0.22, 0.16, 0.40, 0.50
    S(cv, rect(gx0 - 0.015, gy0 - 0.015, gx1 + 0.015, gy1 + 0.015), '#0a0e18', bv=0.006, gl=0.3, sh=0.4)
    nc, nr = 16, 8
    gm, rm = Z(), Z()
    for i in range(nc):
        for j in range(nr):
            x0 = gx0 + (gx1 - gx0) * i / nc
            y0 = gy0 + (gy1 - gy0) * j / nr
            m = rect(x0 + 0.004, y0 + 0.004, x0 + (gx1 - gx0) / nc - 0.004, y0 + (gy1 - gy0) / nr - 0.004)
            if rng.random() < 0.78 - 0.03 * j:
                gm = union(gm, m)
            else:
                rm = union(rm, m)
    cv.glow(gm, '#2aff8a', 0.01, 0.5)
    cv.over('#2ad078', gm * 0.95)
    cv.glow(rm, '#ff3a3a', 0.01, 0.5)
    cv.over('#e83a3a', rm * 0.95)
    # the glass wall: old brick buildings and lawns in floodlight
    gw = rect(0.52, 0.02, XMAX + 0.05, 0.62)

    def campus(c):
        c.fill(vgrad('#0a1028', '#1a2850', 0.0, 0.6))
        K.stars(c, 15, region=lambda x, y: y < 0.25)
        for (a, b_, top) in ((0.55, 0.80, 0.24), (0.84, 1.06, 0.20), (1.10, 1.30, 0.26)):
            bm = rect(a, top, b_, 0.50)
            c.over('#5a2e24', bm)
            c.over('#3a2a2a', poly([(a - 0.01, top), ((a + b_) / 2, top - 0.06), (b_ + 0.01, top)]))
            for yy in np.arange(top + 0.03, 0.47, 0.05):
                for xx in np.arange(a + 0.02, b_ - 0.02, 0.04):
                    if rng.random() < 0.6:
                        c.add('#ffc870', rect(xx, yy, xx + 0.018, yy + 0.025) * 0.85)
        c.over('#3a8a3a', band(0.50, 0.70))
        c.add('#c8ff9a', blur(ells([(0.68, 0.56, 0.12, 0.04), (0.98, 0.58, 0.14, 0.04), (1.2, 0.57, 0.1, 0.03)]), 0.02) * 0.6)
        for x in (0.62, 0.92, 1.16):
            K.tree(c, x, 0.55, 0.14, leaf='#1e4a2a')
    inside(cv, gw, campus)
    cv.add('#9ac0ff', gw * 0.06)
    S(cv, union(*[rect(x - 0.006, 0.02, x + 0.006, 0.62) for x in (0.52, 0.72, 0.92, 1.12)]), '#8a96a8', bv=0.004, gl=0.5, sh=0.2)
    D(cv, rect(0.50, 0.60, XMAX + 0.05, 0.63), '#8a96a8', bv=0.004)
    D(cv, rect(XMIN - 0.05, 0.62, XMAX + 0.05, 1.05), vgrad('#1e2844', '#0c1222', 0.62, 1.0), bv=0.003)
    # desks with screens and researchers
    for row, (y, s) in enumerate(((0.72, 0.30), (0.92, 0.40))):
        S(cv, rect(XMIN - 0.05, y, XMAX + 0.05, y + 0.03), '#c8d0dc', bv=0.006, gl=0.5, sh=0.4)
        xs = np.arange(-0.18 + row * 0.05, 1.22, 0.24 + row * 0.04)
        for i, x in enumerate(xs):
            sm = rect(x - 0.06 * s / 0.3, y - 0.12 * s / 0.3, x + 0.06 * s / 0.3, y - 0.03 * s / 0.3)
            S(cv, sm, '#0a0e18', bv=0.004, gl=0.4, sh=0.3)
            inner = rect(x - 0.055 * s / 0.3, y - 0.115 * s / 0.3, x + 0.055 * s / 0.3, y - 0.035 * s / 0.3)
            cv.over('#14203a', inner)
            bars = Z()
            for k in range(6):
                bh = (0.02 + 0.05 * rng.random()) * s / 0.3
                bx = x - 0.045 * s / 0.3 + k * 0.016 * s / 0.3
                bars = union(bars, rect(bx, y - 0.04 * s / 0.3 - bh, bx + 0.01 * s / 0.3, y - 0.04 * s / 0.3))
            cv.add(['#2ae08a', '#e8eef8', '#ff5a4a'][i % 3], bars * inner * 0.85)
            cv.add('#8ab0ff', blur(inner, 0.01) * 0.25)
            if (i + row) % 2 == 0 or row == 1:
                back_view(cv, x + 0.02, y + 0.045 * s / 0.3, s * 0.62, ['#3a4a6a', '#e8eef4', '#5a3a4a', '#2a2a30'][(i + row) % 4],
                          hairc=['#2a1e14', '#6a4a2a', '#1a1410', '#8a6a4a'][i % 4], skin=['#e8b896', '#c88a64', '#8a5a3c', '#ecc4a6'][(i * 3 + row) % 4])


# ============================================================== CB - the Brush
def swallow_m(x, y, s, ang=0.0, flip=1):
    """Swallow in flight seen from the side (wings up and down, forked tail); s = span; flies toward +x (flip -1: -x).
    ang = degrees clockwise (nose down)."""
    def P(u, v):
        return rp((x + flip * u * s, y + v * s), (x, y), ang * flip)
    bm = poly([P(u, v) for (u, v) in cr([(0.22, -0.005), (0.12, -0.05), (-0.05, -0.04), (-0.18, 0.0), (-0.05, 0.05), (0.12, 0.05)], 4, True)])
    w1 = poly([P(0.08, -0.03), P(0.0, -0.20), P(-0.16, -0.46), P(-0.10, -0.20), P(-0.06, -0.03)])
    w2 = poly([P(0.06, 0.03), P(-0.02, 0.17), P(-0.25, 0.34), P(-0.12, 0.14), P(-0.08, 0.04)])
    tl = union(poly([P(-0.14, -0.01), P(-0.46, -0.11), P(-0.20, 0.02)]), poly([P(-0.14, 0.02), P(-0.44, 0.14), P(-0.20, 0.035)]))
    return union(bm, w1, w2, tl, ell(P(0.15, -0.005)[0], P(0.15, -0.005)[1], s * 0.05))


def swallow(cv, x, y, s, ang=0.0, flip=1, col='#1e2a4a', throat='#c83a2a', sh=0.25, ol=0.5):
    m = swallow_m(x, y, s, ang, flip)
    S(cv, m, col, bv=s * 0.04, gl=0.35, sh=sh, ol=ol, ow=mw(0.008, 0.003))
    tx, ty = rp((x + flip * 0.13 * s, y + 0.03 * s), (x, y), ang * flip)
    cv.over(throat, ell(tx, ty, s * 0.05, s * 0.03) * m)
    return m


def lily(cv, x, base, h, col='#d8302a', stem='#8a3a24', flowers=((0.0, 1.0),), sh=0.2):
    """Akrotiri lily: stems from (x, base); each flower (dx, k) sits at height k h with three curling petals."""
    for (dx, k) in flowers:
        fx, fy = x + dx * h, base - k * h
        st = sline([(x, base), (x + dx * h * 0.45, base - k * h * 0.5), (fx, fy)], max(h * 0.035, mw(0.01, 0.003)))
        S(cv, st, stem, bv=0.003, gl=0.2, sh=sh, ol=0.4, ow=mw(0.006, 0.003))
        pw = h * 0.10
        pt = union(tube([(fx, fy), (fx - h * 0.015, fy - h * 0.12), (fx, fy - h * 0.23)], [pw, pw * 0.8, pw * 0.15]),
                   tube([(fx, fy), (fx - h * 0.10, fy - h * 0.09), (fx - h * 0.17, fy - h * 0.03), (fx - h * 0.19, fy + h * 0.04)], [pw, pw * 0.8, pw * 0.5, pw * 0.12]),
                   tube([(fx, fy), (fx + h * 0.10, fy - h * 0.09), (fx + h * 0.17, fy - h * 0.03), (fx + h * 0.19, fy + h * 0.04)], [pw, pw * 0.8, pw * 0.5, pw * 0.12]))
        S(cv, pt, col, bv=pw * 0.4, gl=0.35, sh=sh, ol=0.45, ow=mw(0.006, 0.003))
        cv.over('#f2c440', lines([((fx, fy - h * 0.03), (fx + h * 0.06 * t, fy - h * 0.17)) for t in (-1, 0, 1)], max(0.003, h * 0.012)))


def rock_bands(cv, clip, ytop, ybot, cols, amp, scale=4, edge='#2a1e18'):
    """Akrotiri's coloured volcanic rocks: stacked undulating layers with dark edges."""
    for i, c in enumerate(cols):
        y = ytop + (ybot - ytop) * i / float(len(cols))
        prof = y + (noise(cv.rng, scale + i, 2)[0, :] - 0.5) * amp * 2
        m = ndi.gaussian_filter((YN >= prof[None, :]).astype(np.float32), 1.0)
        cv.over(c, m * clip)
        cv.over(edge, np.clip(m - shift(m, 0.0, mw(0.012, 0.005)), 0, 1) * clip * 0.8)


def _spring_fresco(cv, clip, x0, y0, x1, y1, swallows=2, lilies=3, rng=None, k=1.0):
    """The Spring Fresco of Akrotiri inside mask clip (box x0..x1, y0..y1): plaster, rocks, lilies, swallows."""
    rng = rng or cv.rng
    h = y1 - y0
    cv.over(texg(cv, vgrad('#f4ead6', '#ead8b8', y0, y1), 30, 0.12), clip)
    rock_bands(cv, clip, y0 + h * 0.58, y1, ('#e2a840', '#c0442c', '#2e3a5a', '#e8c878', '#c0442c'), h * 0.12, 3)
    xs = np.linspace(x0 + (x1 - x0) * 0.15, x1 - (x1 - x0) * 0.15, lilies) if lilies > 1 else [(x0 + x1) / 2]
    for i, x in enumerate(xs):
        lb = y0 + h * (0.62 + 0.05 * math.sin(i * 2.1))
        lily(cv, x, lb, h * 0.32 * k, flowers=((-0.25, 0.9), (0.0, 1.15), (0.28, 0.85)), sh=0.15)
    for j in range(swallows):
        t = (j + 0.5) / swallows
        sx = x0 + (x1 - x0) * (0.2 + 0.6 * t) + (rng.random() - 0.5) * 0.04
        sy = y0 + h * (0.14 + 0.16 * (j % 2))
        swallow(cv, sx, sy, h * 0.17 * k, ang=-15 + 30 * (j % 2), flip=1 if j % 2 == 0 else -1, sh=0.15, ol=0.4)


@scene
def hz_tech_figurines():
    cv = FCanvas(84201)
    cv.fill(texg(cv, rgrad(0.5, 0.42, 0.85, '#5c4028', '#1c120a'), 12, 0.4))
    cv.over('#a8401e', ells([(0.17, 0.22, 0.022, 0.022), (0.23, 0.30, 0.017, 0.017), (0.81, 0.25, 0.019, 0.019), (0.85, 0.34, 0.015, 0.015),
                             (0.76, 0.19, 0.013, 0.013), (0.15, 0.36, 0.012, 0.012)]) * 0.8)
    cv.mul(blur(ell(0.51, 0.885, 0.15, 0.028), 0.01), 0.55)
    ivory = '#efe2c2'
    S(cv, poly([(0.43, 0.60), (0.51, 0.60), (0.49, 0.875), (0.42, 0.875)]), darken(ivory, 0.12), bv=0.03, gl=0.3, sh=0.4)
    front = poly([(0.50, 0.60), (0.585, 0.60), (0.61, 0.875), (0.535, 0.875)])
    torso = spoly([(0.425, 0.64), (0.415, 0.45), (0.435, 0.33), (0.51, 0.29), (0.58, 0.33), (0.595, 0.46), (0.585, 0.64)])
    ear = poly([(0.425, 0.175), (0.445, 0.095), (0.49, 0.16)])
    headm = union(ell(0.505, 0.215, 0.08, 0.076), ellp(0.572, 0.25, 0.046, 0.038, 6), ear, ell(0.51, 0.29, 0.05, 0.03))
    body_ = union(front, torso, headm)
    S(cv, body_, ivory, bv=0.04, gl=0.35, sh=0.45)
    cv.mul(poly([(0.437, 0.165), (0.447, 0.12), (0.47, 0.158)]), 0.3)
    arm = sline([(0.535, 0.345), (0.565, 0.48), (0.56, 0.645)], 0.06)
    S(cv, arm, ivory, bv=0.022, gl=0.35, sh=0.3)
    st = lines([((0.535, 0.40 + k * 0.035), (0.59, 0.405 + k * 0.035)) for k in range(6)], mw(0.007, 0.003))
    cv.mul(st * arm, 0.5)
    cv.mul(union(ellp(0.548, 0.205, 0.016, 0.009, -10), poly([(0.606, 0.236), (0.622, 0.242), (0.608, 0.252)]),
                 line([(0.575, 0.272), (0.612, 0.27)], mw(0.006, 0.003))), 0.65)
    cr_ = lines([((0.47, 0.36), (0.465, 0.52)), ((0.56, 0.66), (0.575, 0.82))], mw(0.005, 0.002))
    cv.mul(cr_ * body_, 0.35)
    return fin(cv, 'azure')


@scene
def hz_tech_fresco_painting():
    cv = FCanvas(84202)
    cv.fill(texg(cv, vgrad('#a8987e', '#7a6a56', 0.0, 1.0), 30, 0.4))
    ep_ = [(0.70, -0.05), (0.72, 0.18), (0.66, 0.36), (0.73, 0.54), (0.67, 0.72), (0.74, 1.05)]
    im = poly([(-0.05, -0.05)] + cr(ep_, 4) + [(-0.05, 1.05)], soft=1.2)
    S(cv, im, texg(cv, full3('#f6f0e2'), 40, 0.06), bv=0.014, gl=0.15, sh=0.35)
    lily(cv, 0.30, 0.86, 0.46, flowers=((-0.18, 0.80), (0.08, 1.0)), sh=0.15)
    swallow(cv, 0.42, 0.22, 0.30, ang=-12, flip=1, col='#1f5fd0', throat='#c83a2a', sh=0.2)
    f = T(0.80, 0.72, 40)
    S(cv, line([f(-0.02, 0.0), f(0.30, 0.0)], 0.045), '#8a5a30', bv=0.015, gl=0.4, sh=0.4)
    S(cv, poly(TP(f, [(-0.06, -0.035), (-0.02, -0.035), (-0.02, 0.035), (-0.06, 0.035)])), '#b8b8bc', bv=0.01, gl=0.7, sh=0.3)
    br = poly(TP(f, [(-0.22, -0.055), (-0.06, -0.04), (-0.06, 0.04), (-0.22, 0.055)]))
    S(cv, br, '#d8c8a0', bv=0.012, gl=0.2, sh=0.3)
    cv.over('#1f5fd0', br * poly(TP(f, [(-0.25, -0.07), (-0.15, -0.07), (-0.15, 0.07), (-0.25, 0.07)])) * 0.95)
    cv.over('#1f5fd0', sline([(0.50, 0.50), (0.56, 0.47), (0.62, 0.50)], mw(0.016, 0.006)) * im)
    return fin(cv, 'azure')


def _fan_kuan(cv, clip, x0, y0, x1, y1, seal=True):
    """Evocation (not a copy) of a Northern Song monumental landscape: a sheer central mountain to the top edge, a thin
    waterfall, mist at its foot, boulders and trees in front and a small mule train on a road by a stream."""
    w, h = x1 - x0, y1 - y0
    X_ = lambda u: x0 + u * w
    Y_ = lambda v: y0 + v * h
    PP = lambda pts: [(X_(u), Y_(v)) for (u, v) in pts]
    cv.over(texg(cv, vgrad('#e4d4ac', '#cdb68a', y0, y1), 40, 0.12), clip)
    far = poly(cr(PP([(-0.05, 0.62), (0.08, 0.44), (0.18, 0.40), (0.26, 0.50), (0.74, 0.48), (0.84, 0.38), (0.94, 0.42), (1.05, 0.60), (1.05, 0.7), (-0.05, 0.7)]), 4))
    cv.over('#a8a088', far * clip * 0.7)
    mt = poly(cr(PP([(0.10, 0.66), (0.15, 0.36), (0.24, 0.16), (0.36, 0.04), (0.47, -0.04), (0.60, 0.0), (0.72, 0.12), (0.82, 0.32), (0.88, 0.66)]), 5))
    n = noise(cv.rng, max(6, int(14 * h)), 3)
    strokes = np.clip((np.sin((XN - x0) / w * 70 + n * 9) * 0.5 + 0.5) ** 3, 0, 1)
    g = vgrad('#2a2a24', '#5e6650', y0, y0 + h * 0.66)
    g = g * (0.75 + 0.35 * strokes[..., None])
    cv.over(np.clip(g, 0, 1), mt * clip)
    cv.over('#1a1a16', np.clip(mt - shift(mt, 0.006 * w, 0.006 * w), 0, 1) * clip * 0.6)
    cr_ = lines([PP([(0.36, 0.10), (0.33, 0.30), (0.36, 0.50)]), PP([(0.52, 0.04), (0.50, 0.26), (0.53, 0.46)]), PP([(0.64, 0.12), (0.66, 0.34)])],
                max(0.003, w * 0.012))
    cv.over('#14140e', cr_ * mt * clip * 0.7)
    tr = ells([(X_(0.30 + 0.04 * k), Y_(0.05 + 0.02 * abs(k - 4) ** 1.3 + 0.03), w * 0.018, w * 0.014) for k in range(9)])
    cv.over('#1a1c14', tr * clip * 0.8)
    wf = line(PP([(0.70, 0.22), (0.705, 0.38), (0.71, 0.56)]), max(0.003, w * 0.012))
    cv.over('#f4ecd8', wf * clip * 0.9)
    mist = blur(rect(X_(-0.1), Y_(0.58), X_(1.1), Y_(0.68)), h * 0.03)
    cv.over('#f2ead6', np.clip(mist * 1.3, 0, 1) * clip * 0.92)
    mid = poly(cr(PP([(-0.05, 0.86), (0.08, 0.74), (0.22, 0.70), (0.36, 0.76), (0.52, 0.72), (0.66, 0.78), (0.86, 0.74), (1.05, 0.80), (1.05, 1.05), (-0.05, 1.05)]), 4))
    cv.over(np.clip(vgrad('#5a6448', '#3a3e30', Y_(0.70), Y_(1.0)) * (0.85 + 0.25 * strokes[..., None]), 0, 1), mid * clip)
    bl = ells([(X_(0.12), Y_(0.92), w * 0.12, h * 0.06), (X_(0.28), Y_(0.95), w * 0.09, h * 0.05), (X_(0.86), Y_(0.93), w * 0.1, h * 0.05)])
    cv.over('#24241c', bl * clip)
    cv.over('#6a6a58', np.clip(bl - shift(bl, w * 0.01, h * 0.01), 0, 1) * clip * 0.6)
    tm = Z()
    for (u, v, s_) in ((0.18, 0.80, 0.07), (0.24, 0.79, 0.06), (0.80, 0.81, 0.06)):
        tm = union(tm, line(PP([(u, v + 0.06), (u + 0.01, v + 0.02), (u - 0.01, v - 0.02)]), max(0.003, w * 0.008)),
                   ells([(X_(u + dx), Y_(v - 0.03 + dy), w * s_ * 0.5, h * s_ * 0.22) for (dx, dy) in ((-0.03, 0.0), (0.02, -0.02), (0.04, 0.01))]))
    cv.over('#1e2018', tm * clip)
    cv.over('#d8ccae', line(PP([(0.40, 1.02), (0.50, 0.92), (0.66, 0.88), (0.80, 0.90)]), max(0.004, w * 0.02)) * clip * 0.7)
    cv.over('#c8d0c8', line(PP([(0.62, 1.02), (0.72, 0.95), (0.98, 0.94)]), max(0.003, w * 0.012)) * clip * 0.6)
    mules = ells([(X_(0.50 + 0.04 * k), Y_(0.905 - 0.005 * k), w * 0.014, h * 0.008) for k in range(5)])
    cv.over('#14120e', mules * clip)
    if seal:
        cv.over('#c42a1e', rect(X_(0.88), Y_(0.86), X_(0.88) + w * 0.045, Y_(0.86) + w * 0.045) * clip * 0.9)


@scene
def hz_tech_landscape_painting():
    cv = FCanvas(84203)
    K.parchment(cv, '#dccfae')
    cv.mul(blur(rect(0.31, 0.12, 0.73, 0.86), 0.02), 0.3)
    S(cv, lines([((0.40, 0.115), (0.50, 0.05)), ((0.60, 0.115), (0.50, 0.05))], mw(0.009, 0.004)), '#6a4a2a', bv=0.003, sh=0.2)
    S(cv, rect(0.30, 0.12, 0.70, 0.80), '#4a6a6a', bv=0.01, gl=0.25)
    pa = rect(0.345, 0.19, 0.655, 0.73)
    _fan_kuan(cv, pa, 0.345, 0.19, 0.655, 0.73, seal=False)
    cv.over('#c42a1e', rect(0.60, 0.65, 0.635, 0.685))
    S(cv, rrect(0.27, 0.10, 0.73, 0.14, 0.012), '#3a2414', bv=0.012, gl=0.4)
    S(cv, rrect(0.28, 0.79, 0.72, 0.87, 0.035), '#e2d4b0', bv=0.03, gl=0.3)
    cv.mul(lines([((0.29, 0.81 + k * 0.016), (0.71, 0.81 + k * 0.016)) for k in range(4)], mw(0.004, 0.002)), 0.2)
    for x in (0.25, 0.75):
        S(cv, ell(x, 0.83, 0.03, 0.045), '#3a2414', bv=0.012, gl=0.5)
    return fin(cv, 'azure')


@scene
def hz_tech_lithography():
    cv = FCanvas(84204)
    K.parchment(cv, '#e2d2aa')
    A, B, Dd = (0.10, 0.50), (0.54, 0.33), (0.46, 0.69)
    Cc = (B[0] + Dd[0] - A[0], B[1] + Dd[1] - A[1])
    th = 0.11
    P = lambda u, v: (A[0] + u * (B[0] - A[0]) + v * (Dd[0] - A[0]), A[1] + u * (B[1] - A[1]) + v * (Dd[1] - A[1]))
    cv.mul(blur(poly([(A[0], A[1] + th), (Dd[0], Dd[1] + th), (Cc[0], Cc[1] + th), (Cc[0] + 0.05, Cc[1] + th + 0.03), (Dd[0] + 0.04, Dd[1] + th + 0.04)]), 0.02), 0.4)
    S(cv, poly([A, Dd, (Dd[0], Dd[1] + th), (A[0], A[1] + th)]), tex(cv, '#8e897c', 30, 0.25), bv=0.01, gl=0.15, sh=0.3)
    S(cv, poly([Dd, Cc, (Cc[0], Cc[1] + th), (Dd[0], Dd[1] + th)]), tex(cv, '#a8a294', 30, 0.25), bv=0.01, gl=0.15, sh=0.2)
    top = poly([A, B, Cc, Dd])
    S(cv, top, tex(cv, '#d8d2c2', 40, 0.12), bv=0.01, gl=0.3, sh=0.0)
    prof = [(-0.16, 0.48), (-0.17, 0.32), (-0.28, 0.16), (-0.30, -0.06), (-0.24, -0.24), (-0.10, -0.34), (0.06, -0.35), (0.18, -0.28),
            (0.24, -0.16), (0.25, -0.08), (0.245, -0.05), (0.31, 0.05), (0.255, 0.08), (0.265, 0.12), (0.24, 0.14), (0.25, 0.17),
            (0.23, 0.21), (0.235, 0.25), (0.17, 0.29), (0.10, 0.29), (0.10, 0.48)]
    pts = [P(0.48 - x * 0.95, 0.50 + y * 0.95) for (x, y) in prof]
    head_ = poly(pts)
    hair = head_ * poly([P(0.48, -0.2), P(1.2, -0.2), P(1.2, 1.2), P(0.62, 1.2), P(0.60, 0.50), P(0.52, 0.30)])
    cv.over('#2a2622', hair * top * 0.75)
    cv.over('#2a2622', head_ * top * 0.12)
    dm = line(cr(pts, 4), mw(0.022, 0.007))
    cv.over('#141210', dm * top * 0.95)
    cv.over('#141210', ells([(P(0.30, 0.42)[0], P(0.30, 0.42)[1], 0.012, 0.008)]) * top)
    rx0, rx1 = P(0.04, 0.92), P(0.98, 0.92)
    r0, r1 = (rx0[0], rx0[1] - 0.045), (rx1[0], rx1[1] - 0.045)
    S(cv, line([(r0[0] - 0.07, r0[1] + 0.025), r0], 0.03), '#5a3a1e', bv=0.01, gl=0.4, sh=0.3)
    S(cv, line([r1, (r1[0] + 0.07, r1[1] - 0.025)], 0.03), '#5a3a1e', bv=0.01, gl=0.4, sh=0.3)
    rl = line([r0, r1], 0.085)
    S(cv, rl, '#8a5a32', bv=0.035, gl=0.45, sh=0.45)
    cv.over('#1a1614', rl * 0.35)
    return fin(cv, 'azure')


@scene
def hz_tech_public_museums():
    cv = FCanvas(84205)
    K.parchment(cv, '#e4d4ac')
    marble = '#f2eee6'
    cv.mul(blur(rect(0.12, 0.84, 0.88, 0.88), 0.01), 0.4)
    S(cv, rect(0.10, 0.82, 0.90, 0.875), darken(marble, 0.08), bv=0.012)
    S(cv, rect(0.13, 0.775, 0.87, 0.825), marble, bv=0.012)
    S(cv, rect(0.17, 0.40, 0.83, 0.78), darken(marble, 0.12), bv=0.01, sh=0.2)
    door = rect(0.395, 0.47, 0.605, 0.78)
    S(cv, door, vgrad('#8a1a1a', '#4a0a0a', 0.47, 0.78), bv=0.008, depth=-1, gl=0.1, sh=0)
    cv.add('#ffd890', blur(rect(0.43, 0.52, 0.57, 0.70), 0.02) * 0.3)
    picture(cv, 0.435, 0.54, 0.565, 0.66, lambda c, m, a, b, cc, d: landscape_art(c, m, a, b, cc, d, sky='#d8c890', hill='#5a6a3a', far='#8a9a7a'),
            fcol='#e8b840', fw=0.016, sh=0.4)
    for (x0, x1) in ((0.36, 0.395), (0.605, 0.64)):
        S(cv, rect(x0, 0.47, x1, 0.78), '#5a3a20', bv=0.006, gl=0.3, sh=0.3)
    for x in (0.21, 0.32, 0.68, 0.79):
        S(cv, rect(x - 0.032, 0.42, x + 0.032, 0.775), marble, bv=0.02, gl=0.4, sh=0.3)
        S(cv, rect(x - 0.045, 0.40, x + 0.045, 0.43), marble, bv=0.008, sh=0.2)
        cv.mul(lines([((x - 0.012, 0.44), (x - 0.012, 0.76)), ((x + 0.008, 0.44), (x + 0.008, 0.76))], mw(0.006, 0.003)), 0.15)
    S(cv, rect(0.12, 0.34, 0.88, 0.405), marble, bv=0.014)
    D(cv, rect(0.12, 0.385, 0.88, 0.40), '#d8b040', bv=0.004, gl=0.6)
    S(cv, poly([(0.10, 0.345), (0.5, 0.15), (0.90, 0.345)]), marble, bv=0.02)
    S(cv, poly([(0.20, 0.325), (0.5, 0.19), (0.80, 0.325)]), darken(marble, 0.1), bv=0.008, depth=-1, sh=0)
    cv.glow(ell(0.5, 0.275, 0.03), '#ffd860', 0.03, 0.6)
    S(cv, ell(0.5, 0.275, 0.032), '#e8b840', bv=0.012, gl=0.7, sh=0.2)
    return fin(cv, 'azure')


@scene
def hz_tech_comics():
    cv = FCanvas(84206)
    field(cv, '#ffe46a', '#e89a1c')
    cv.mul(blur(rect(0.15, 0.17, 0.87, 0.86), 0.015), 0.4)
    S(cv, rect(0.13, 0.14, 0.87, 0.85), '#141414', bv=0.006, gl=0.2, sh=0.0, ol=0.0)
    pm = rect(0.16, 0.17, 0.84, 0.82)
    cv.over('#fbf8f0', pm)
    dots = np.clip(1 - np.hypot((XN / 0.04) % 1.0 - 0.5, (YN / 0.04) % 1.0 - 0.5) / 0.32, 0, 1)
    cv.over('#ffb0a0', dots * pm * 0.8)
    S(cv, rrect(0.20, 0.68, 0.52, 0.86, 0.06) * pm, '#e8302a', bv=0.02, gl=0.3, sh=0.25)
    hd(cv, 0.36, 0.56, 0.135, '#ffd6ae', d=1, expr='grin', hair='tousled', hairc='#d8501e', look=(1, -0.5), ol=0.7)
    bl = union(ell(0.62, 0.35, 0.19, 0.13), poly([(0.52, 0.42), (0.47, 0.53), (0.58, 0.45)]))
    S(cv, bl, '#ffffff', bv=0.01, gl=0.1, sh=0.2, ol=0.9)
    S(cv, union(poly([(0.60, 0.26), (0.645, 0.26), (0.633, 0.385), (0.612, 0.385)]), ell(0.622, 0.425, 0.022)), '#e82a2a', bv=0.01, gl=0.5, sh=0.15, ol=0.5)
    return fin(cv, 'azure')


@scene
def hz_tech_generative_art():
    cv = FCanvas(84207)
    field(cv, '#3a3c4c', '#101016')
    pm = rect(0.10, 0.30, 0.90, 0.90)
    S(cv, pm, '#fbfbf8', bv=0.008, gl=0.1, sh=0.45)
    rng = cv.rng
    k = 0
    for (cx, cy) in ((0.34, 0.66), (0.62, 0.58), (0.50, 0.78)):
        for i in range(6):
            r = 0.06 + i * 0.04
            a0 = rng.random() * 360
            col = mix('#1f6aff', '#ff1ec8', k / 17.0)
            cv.over(col, arc(cx, cy, r, r, a0, a0 + 200 + 120 * rng.random(), mw(0.009, 0.004)) * pm)
            k += 1
    S(cv, rect(0.06, 0.20, 0.94, 0.25), '#8a929c', bv=0.012, gl=0.6, sh=0.4)
    for x in (0.06, 0.90):
        S(cv, rect(x, 0.18, x + 0.04, 0.32), '#4a4e56', bv=0.01, gl=0.4)
    px, py = 0.66, 0.62
    S(cv, rect(px - 0.025, 0.22, px + 0.025, 0.88), '#a8b0ba', bv=0.012, gl=0.6, sh=0.35)
    S(cv, rrect(px - 0.06, py - 0.06, px + 0.06, py + 0.02, 0.012), '#3a3e46', bv=0.014, gl=0.4, sh=0.4)
    S(cv, poly([(px - 0.012, py + 0.02), (px + 0.012, py + 0.02), (px, py + 0.07)]), '#ff2ad0', bv=0.006, gl=0.6, sh=0.2)
    glowdot(cv, px, py + 0.07, 0.008, '#ff6ae0', g=3)
    return fin(cv, 'azure')


# ---- CB buildings
@scene
def hz_mammoth_ivory_carver():
    cv = FCanvas(84211)
    cv.fill(texg(cv, rgrad(0.55, 0.40, 0.9, '#7a4a28', '#1e120a'), 10, 0.3))
    cv.add('#ff9a40', radial(0.80, 0.90, 0.6) * 0.12)
    skin = '#a8744e'
    S(cv, sline([(-0.05, 1.05), (0.12, 0.84), (0.30, 0.70)], 0.16), skin, bv=0.05, gl=0.25, sh=0.4)
    palm = spoly([(0.26, 0.64), (0.44, 0.58), (0.66, 0.60), (0.72, 0.66), (0.60, 0.74), (0.36, 0.76)])
    S(cv, palm, skin, bv=0.04, gl=0.3, sh=0.4)
    ivory = '#efe2c4'
    bodym = ellp(0.48, 0.48, 0.16, 0.078, -3)
    neck = tube([(0.57, 0.46), (0.62, 0.40), (0.67, 0.36), (0.71, 0.36)], [0.12, 0.11, 0.09, 0.075])
    headm = ellp(0.735, 0.405, 0.064, 0.038, 64)
    ear = poly([(0.69, 0.345), (0.705, 0.30), (0.722, 0.345)])
    legs = union(*[line([(x, 0.52), (x + dx, 0.585)], 0.036) for (x, dx) in ((0.37, -0.01), (0.42, 0.0), (0.55, 0.01), (0.60, 0.015))])
    tail = line([(0.33, 0.47), (0.30, 0.53)], 0.032)
    hm_ = union(bodym, neck, headm, ear, legs, tail)
    S(cv, hm_, ivory, bv=0.03, gl=0.45, sh=0.45)
    cv.mul(union(arc(0.64, 0.42, 0.08, 0.07, 200, 290, mw(0.007, 0.003)), *[line([(0.40 + 0.04 * k, 0.455), (0.415 + 0.04 * k, 0.53)], mw(0.006, 0.003)) for k in range(4)]) * hm_, 0.35)
    cv.mul(ell(0.738, 0.39, 0.009), 0.6)
    fm = union(sline([(0.66, 0.66), (0.72, 0.60), (0.70, 0.53)], 0.055), sline([(0.62, 0.70), (0.69, 0.66), (0.68, 0.59)], 0.05),
               sline([(0.30, 0.66), (0.29, 0.58), (0.33, 0.54)], 0.055))
    S(cv, fm, skin, bv=0.025, gl=0.3, sh=0.3)
    fl = poly([(0.60, 0.88), (0.74, 0.82), (0.92, 0.80), (0.82, 0.88), (0.66, 0.92)])
    S(cv, fl, '#7a7c80', bv=0.012, gl=0.6, sh=0.4)
    cv.mul(lines([((0.68, 0.87), (0.72, 0.83)), ((0.76, 0.86), (0.80, 0.82)), ((0.84, 0.84), (0.87, 0.81))], mw(0.006, 0.003)) * fl, 0.4)
    cv.over(ivory, union(arc(0.20, 0.90, 0.03, 0.02, 180, 420, mw(0.01, 0.004)), arc(0.40, 0.92, 0.025, 0.016, 200, 440, mw(0.01, 0.004)),
                         arc(0.90, 0.68, 0.025, 0.018, 160, 400, mw(0.01, 0.004))) * 0.9)
    return fin(cv, 'bronze')


@scene
def hz_egyptian_blue_workshop():
    cv = FCanvas(84212)
    brick_fill(cv, rect(-0.1, -0.1, 1.1, 0.80), '#c8a070', mortar='#e8d4a8', bh=0.05, bw=0.12, k=0.35, bv=0.0, sh=0, ol=0)
    D(cv, rect(-0.1, 0.78, 1.1, 1.1), texg(cv, vgrad('#a8845a', '#6a4e30', 0.78, 1.0), 25, 0.2), bv=0.003)
    km = union(ell(0.74, 0.62, 0.22, 0.36) * band(-1, 0.84), rect(0.52, 0.62, 0.96, 0.84))
    S(cv, km, tex(cv, '#b0603a', 20, 0.2), bv=0.05, gl=0.25, sh=0.4)
    mouth = union(rect(0.64, 0.62, 0.84, 0.84), ell(0.74, 0.62, 0.10, 0.08))
    S(cv, mouth, '#2a0e04', bv=0.012, depth=-1, gl=0, sh=0)
    cv.add('#ff8a20', blur(mouth, 0.03) * 0.9)
    K.flame(cv, 0.74, 0.84, 0.16, glow=True)
    cv.glow(ell(0.74, 0.62, 0.22, 0.30), '#ff9a40', 0.06, 0.25)
    S(cv, ell(0.33, 0.78, 0.23, 0.08) * band(0.75, 2), '#b0603a', bv=0.03, gl=0.3, sh=0.45)
    S(cv, ell(0.33, 0.75, 0.23, 0.05), '#8a4628', bv=0.01, gl=0.2, sh=0.0)
    blue = '#1f62d0'
    balls = []
    for row, (n, y) in enumerate(((5, 0.715), (4, 0.655), (3, 0.595), (2, 0.535), (1, 0.475))):
        for i in range(n):
            balls.append((0.33 + (i - (n - 1) / 2.0) * 0.074, y))
    for (x, y) in balls:
        S(cv, ell(x, y, 0.04), blue, bv=0.028, gl=0.7, sh=0.3, ol=0.45)
    return fin(cv, 'bronze')


@wonder
def hz_akrotiri():
    cv = FCanvas(84213)
    if ICON:
        cv.fill(texg(cv, rgrad(0.5, 0.45, 0.8, '#3a2c22', '#120c08'), 12, 0.2))
        rng = cv.rng
        pts = []
        for i in range(28):
            a = 2 * math.pi * i / 28
            r = 0.40 + (rng.random() - 0.5) * 0.06
            pts.append((0.5 + r * math.cos(a) * 1.02, 0.5 + r * math.sin(a) * 0.98))
        fr = poly(pts, soft=0.8)
        cv.mul(blur(shift(fr, 0.015, 0.02), 0.02), 0.6)
        _spring_fresco(cv, fr, 0.10, 0.10, 0.90, 0.90, swallows=0, lilies=3, k=0.85)
        swallow(cv, 0.42, 0.21, 0.26, ang=-10, flip=1)
        swallow(cv, 0.70, 0.25, 0.23, ang=20, flip=-1)
        cv.mul(np.clip(fr - blur(fr, 0.01) * 0.0 - np.clip(ndi.grey_erosion(fr, size=(9, 9)), 0, 1), 0, 1), 0.35)
        cr_ = lines([((0.30, 0.12), (0.36, 0.30), (0.33, 0.42)), ((0.88, 0.62), (0.70, 0.66))], mw(0.006, 0.003))
        cv.mul(cr_ * fr, 0.4)
        return fin(cv, 'gold', 'gold')
    _akrotiri_splash(cv)
    return fin(cv, 'gold', 'gold')


def _akrotiri_splash(cv):
    rng = cv.rng
    wall = band(-0.1, 0.80)
    _spring_fresco(cv, wall * (1 - rect(0.64, 0.20, 0.88, 0.80)), XMIN, 0.08, XMAX, 0.80, swallows=0, lilies=8, k=0.9)
    for (x, y, s, a, fl) in ((-0.16, 0.18, 0.12, -10, 1), (-0.05, 0.24, 0.10, 15, -1), (0.30, 0.14, 0.12, -5, 1), (0.42, 0.20, 0.10, 20, -1),
                             (1.00, 0.16, 0.12, -12, 1), (1.12, 0.24, 0.10, 18, -1)):
        swallow(cv, x, y, s, ang=a, flip=fl, sh=0.15, ol=0.4)
    D(cv, rect(XMIN - 0.05, 0.0, XMAX + 0.05, 0.075), grain_field(cv, '#6a4426', 120, k=0.25), bv=0.006)
    for x in np.arange(XMIN, XMAX, 0.16):
        S(cv, ell(x, 0.075, 0.03, 0.012), '#5a3820', bv=0.004, sh=0.2)
    dw = rect(0.64, 0.20, 0.88, 0.80)

    def outside(c):
        c.fill(vgrad('#6ab0e8', '#cfe8f4', 0.20, 0.44))
        c.over(vgrad('#2a6ab0', '#123c78', 0.44, 0.80), band(0.44, 0.9))
        vol = poly([(0.70, 0.45), (0.76, 0.38), (0.81, 0.37), (0.88, 0.45)], soft=1.5)
        c.over('#6a5a54', vol)
        c.over('#e8e4e0', blur(ells([(0.785, 0.33, 0.015, 0.015), (0.795, 0.29, 0.02, 0.018), (0.81, 0.25, 0.026, 0.02)]), 0.008) * 0.5)
        for (x0, x1, y0, col) in ((0.62, 0.74, 0.60, '#d8c49a'), (0.72, 0.84, 0.58, '#c8b088'), (0.80, 0.92, 0.62, '#e2d0a8'), (0.66, 0.78, 0.68, '#c0a47c'),
                                  (0.76, 0.90, 0.70, '#d8c49a'), (0.64, 0.74, 0.76, '#e2d0a8'), (0.70, 0.79, 0.53, '#c8b088'), (0.78, 0.86, 0.50, '#d8c49a')):
            c.shape(rect(x0, y0, x1, y0 + 0.08), col, bevel=0.004, gloss=0.1, shadow=0.3, outline=0.4, ow=0.003)
            c.over('#3a2a1e', rects([(x0 + 0.02, y0 + 0.02, x0 + 0.035, y0 + 0.045), (x1 - 0.04, y0 + 0.02, x1 - 0.025, y0 + 0.045)]))
        for (x, y) in ((0.70, 0.48), (0.82, 0.47)):
            c.over('#6a3a1e', ell(x, y, 0.02, 0.005))
    inside(cv, dw, outside)
    D(cv, sub(rect(0.62, 0.18, 0.90, 0.80), dw), '#8a6a4a', bv=0.006)
    D(cv, rect(XMIN - 0.05, 0.80, XMAX + 0.05, 1.05), texg(cv, vgrad('#b8a07a', '#7a6448', 0.8, 1.0), 25, 0.2), bv=0.003)
    fm = Z()
    for x in np.arange(XMIN, XMAX, 0.18):
        fm = union(fm, line([(x, 0.80), (x - 0.12, 1.05)], 0.004))
    cv.mul(union(fm, lines([((XMIN, 0.88), (XMAX, 0.88)), ((XMIN, 0.97), (XMAX, 0.97))], 0.004)), 0.3)
    # the painter on her stool adding a blue line, pigment pots at her feet
    S(cv, rect(0.26, 0.86, 0.40, 0.89), '#7a5434', bv=0.006)
    S(cv, rects([(0.27, 0.89, 0.285, 0.97), (0.375, 0.89, 0.39, 0.97)]), '#5a3a24', bv=0.004)
    skin = '#c8885e'
    b, h_ = sitting(cv, 0.33, 0.865, 0.42, -1, '#e0a838', skin, arms=([(0.28, 0.72), (0.24, 0.66)], [(0.26, 0.66), (0.18, 0.58)]),
                    legc=skin, shoe=None, robe=[(0.36, 0.72), (0.40, 0.86), (0.28, 0.97), (0.18, 0.97), (0.24, 0.82)],
                    expr='calm', hair='long', hairc='#1e1410')
    sk = poly([(0.36, 0.72), (0.40, 0.86), (0.28, 0.97), (0.18, 0.97), (0.24, 0.82)])
    for k, c in enumerate(('#2a5ab0', '#c0402a', '#f2ead8', '#2a5ab0')):
        cv.over(c, sk * band(0.80 + k * 0.045, 0.82 + k * 0.045) * 0.9)
    S(cv, line([(0.18, 0.58), (0.135, 0.535)], 0.008), '#8a5a30', bv=0.003, sh=0.2)
    cv.over('#1f5fd0', sline([(0.14, 0.53), (0.10, 0.50), (0.06, 0.53), (0.02, 0.51)], 0.008))
    for (x, c) in ((0.08, '#c0402a'), (0.15, '#1f5fd0'), (0.45, '#e8b840'), (0.52, '#1a1a1a')):
        S(cv, ell(x, 0.955, 0.035, 0.018) * band(0.95, 2), '#a8603a', bv=0.008, gl=0.2, sh=0.3)
        cv.over(c, ell(x, 0.952, 0.03, 0.01))


@scene
def hz_scroll_painters_studio():
    cv = FCanvas(84214)
    cv.fill(texg(cv, vgrad('#e2d4b4', '#b8a47e', 0.0, 0.45), 12, 0.1))
    wm = rect(0.46, 0.05, 0.92, 0.34)
    S(cv, wm, vgrad('#f6f0dc', '#e2d8bc', 0.05, 0.34), bv=0.006, depth=-1, gl=0.1, sh=0, ol=0.5)
    lat = Z()
    for x in np.arange(0.46, 0.93, 0.058):
        lat = union(lat, rect(x - 0.006, 0.05, x + 0.006, 0.34))
    for y in np.arange(0.05, 0.35, 0.058):
        lat = union(lat, rect(0.46, y - 0.006, 0.92, y + 0.006))
    S(cv, lat * wm, '#4a2c1a', bv=0.004, gl=0.3, sh=0.3)
    D(cv, sub(rect(0.44, 0.03, 0.94, 0.36), wm), '#4a2c1a', bv=0.006)
    tm = poly([(0.06, 0.40), (0.94, 0.40), (0.99, 0.84), (0.01, 0.84)])
    S(cv, tm, vgrad('#b8342a', '#8a1e18', 0.40, 0.84), bv=0.012, gl=0.5, sh=0.4)
    S(cv, poly([(0.01, 0.84), (0.99, 0.84), (0.99, 0.89), (0.01, 0.89)]), '#6a1612', bv=0.008, gl=0.3)
    S(cv, rects([(0.05, 0.89, 0.10, 0.98), (0.90, 0.89, 0.95, 0.98)]), '#5a1410', bv=0.008)
    sc = poly([(0.10, 0.46), (0.78, 0.46), (0.81, 0.72), (0.06, 0.72)])
    S(cv, sc, '#ece2c8', bv=0.006, gl=0.1, sh=0.35)
    pm = poly([(0.10, 0.46), (0.46, 0.46), (0.46, 0.72), (0.06, 0.72)]) * sc
    for (x, y, w_, h_) in ((0.17, 0.70, 0.09, 0.20), (0.27, 0.70, 0.07, 0.15), (0.36, 0.70, 0.08, 0.17)):
        cv.over(vgrad('#1e1e1a', '#5a5e52', y - h_, y), poly([(x - w_, y), (x - w_ * 0.2, y - h_ * 0.9), (x, y - h_), (x + w_ * 0.3, y - h_ * 0.85), (x + w_, y)]) * pm * 0.9)
    cv.over('#f2ead6', blur(rect(0.05, 0.64, 0.48, 0.67), 0.012) * pm * 0.85)
    S(cv, rrect(0.76, 0.455, 0.85, 0.735, 0.035), '#e2d6ba', bv=0.025, gl=0.3, sh=0.3)
    for y in (0.46, 0.73):
        S(cv, ell(0.805, y, 0.05, 0.016), '#3a2414', bv=0.006, gl=0.5)
    rest = poly([(0.14, 0.82), (0.18, 0.77), (0.21, 0.79), (0.24, 0.76), (0.29, 0.82)])
    S(cv, rest, '#2a2422', bv=0.008, gl=0.4, sh=0.3)
    S(cv, line([(0.08, 0.785), (0.36, 0.77)], 0.02), '#c8a868', bv=0.006, gl=0.5, sh=0.3)
    S(cv, poly([(0.36, 0.760), (0.43, 0.771), (0.36, 0.782)]), '#141414', bv=0.004, gl=0.4, sh=0.2)
    S(cv, rrect(0.56, 0.745, 0.80, 0.83, 0.02), '#3a3a3e', bv=0.016, gl=0.4, sh=0.4)
    S(cv, rrect(0.59, 0.76, 0.72, 0.815, 0.02), '#0c0c0e', bv=0.012, depth=-1, gl=0.8, sh=0)
    return fin(cv, 'bronze')


@wonder
def hz_fan_kuan_travelers():
    cv = FCanvas(84215)
    if ICON:
        _fan_kuan(cv, rect(-0.1, -0.1, 1.1, 1.1), 0.0, 0.0, 1.0, 1.0, seal=True)
        return fin(cv, 'gold', 'gold')
    rng = cv.rng
    cv.fill(grain_field(cv, '#4a2e1c', 90, vertical=True, k=0.2))
    for (a, b_) in ((XMIN + 0.02, 0.10), (0.90, XMAX - 0.02)):
        wm = rect(a, 0.10, b_, 0.70)
        cv.over(vgrad('#f6eccc', '#e2d0a4', 0.1, 0.7), wm)
        lat = Z()
        for x in np.arange(a, b_, 0.05):
            lat = union(lat, rect(x - 0.005, 0.10, x + 0.005, 0.70))
        for y in np.arange(0.10, 0.70, 0.05):
            lat = union(lat, rect(a, y - 0.005, b_, y + 0.005))
        cv.over('#3a2414', lat * wm)
        cv.add('#fff0c8', blur(poly([(a, 0.1), (b_, 0.1), (b_ + 0.3, 1.0), (a + 0.1, 1.0)]), 0.05) * 0.08)
    D(cv, rect(XMIN - 0.05, 0.86, XMAX + 0.05, 1.05), texg(cv, vgrad('#5a3a22', '#2a180c', 0.86, 1.0), 25, 0.15), bv=0.003)
    S(cv, lines([((0.40, 0.04), (0.50, 0.0)), ((0.60, 0.04), (0.50, 0.0))], 0.004), '#6a4a2a', bv=0.002, sh=0.2)
    S(cv, rect(0.36, 0.035, 0.64, 0.88), '#5a6a62', bv=0.008, gl=0.25, sh=0.45)
    S(cv, rect(0.345, 0.03, 0.655, 0.05), '#2a1a10', bv=0.006, gl=0.4)
    S(cv, rrect(0.345, 0.86, 0.655, 0.89, 0.012), '#2a1a10', bv=0.008, gl=0.4)
    pa = rect(0.385, 0.08, 0.615, 0.80)
    _fan_kuan(cv, pa, 0.385, 0.08, 0.615, 0.80, seal=True)
    b, hc, hr = man(cv, 0.74, 0.985, 0.50, -1, '#22222a', skin='#e2b48e', legc='#22222a',
                    arms=([(0.10, 0.56), (0.12, 0.50)], [(0.12, 0.56), (0.13, 0.50)]), legs=(None, None),
                    robe=[(-0.18, 0.0), (0.18, 0.0), (0.14, 0.55), (-0.14, 0.55)], robec='#22222a', expr='serene', hair='topknot', hairc='#1a1410',
                    beard='long', beardc='#3a3028')
    D(cv, rect(hc[0] - hr * 0.6, hc[1] - hr * 1.5, hc[0] + hr * 0.6, hc[1] - hr * 0.8), '#141414', bv=0.003)
    return fin(cv, 'gold', 'gold')


@scene
def hz_lithographic_press():
    cv = FCanvas(84216)
    cv.fill(texg(cv, vgrad('#a89c88', '#6a6050', 0.0, 0.8), 12, 0.1))
    D(cv, rect(-0.1, 0.84, 1.1, 1.1), texg(cv, vgrad('#5a4a3a', '#3a2e22', 0.84, 1.0), 20, 0.15), bv=0.003)
    oak = '#8a5a30'
    for (x0, x1) in ((0.10, 0.15), (0.64, 0.69)):
        S(cv, rect(x0, 0.62, x1, 0.94), darken(oak, 0.15), bv=0.012, gl=0.3)
    S(cv, rect(0.70, 0.12, 0.76, 0.94), darken(oak, 0.1), bv=0.014, gl=0.3)
    S(cv, rect(0.82, 0.30, 0.87, 0.94), darken(oak, 0.2), bv=0.012, gl=0.3)
    S(cv, rect(0.66, 0.10, 0.90, 0.16), oak, bv=0.012, gl=0.3)
    S(cv, line([(0.78, 0.18), (0.96, 0.06)], 0.026), '#3a2a1e', bv=0.008, gl=0.5, sh=0.35)
    S(cv, ell(0.965, 0.055, 0.025), '#2a1e14', bv=0.01, gl=0.5)
    S(cv, poly([(0.04, 0.62), (0.80, 0.62), (0.84, 0.70), (0.06, 0.70)]), grain_field(cv, oak, 140, k=0.2), bv=0.012, gl=0.3, sh=0.45)
    st = poly([(0.12, 0.52), (0.58, 0.52), (0.62, 0.62), (0.10, 0.62)])
    S(cv, st, tex(cv, '#cfc8b8', 40, 0.12), bv=0.008, gl=0.3, sh=0.3)
    S(cv, poly([(0.10, 0.62), (0.62, 0.62), (0.62, 0.65), (0.10, 0.65)]), '#9a9488', bv=0.004, sh=0.0)
    mp = union(sline([(0.16, 0.56), (0.22, 0.54), (0.28, 0.565), (0.34, 0.545), (0.38, 0.58), (0.46, 0.555), (0.52, 0.585), (0.57, 0.565)], mw(0.008, 0.003)),
               sline([(0.30, 0.60), (0.33, 0.58), (0.36, 0.60), (0.40, 0.59)], mw(0.006, 0.003)),
               ells([(0.25, 0.585, 0.01, 0.007), (0.44, 0.60, 0.01, 0.007), (0.50, 0.545, 0.009, 0.006)]))
    cv.over('#1a2a4a', mp * st * 0.9)
    S(cv, line([(0.40, 0.505), (0.66, 0.50)], 0.045), '#7a4a26', bv=0.02, gl=0.45, sh=0.4)
    for (a, b_) in (((0.34, 0.51), (0.40, 0.505)), ((0.66, 0.50), (0.72, 0.495))):
        S(cv, line([a, b_], 0.016), '#4a2e18', bv=0.005, gl=0.4, sh=0.3)
    wx, wy = 0.36, 0.78
    sp = union(*[line([(wx, wy), (wx + 0.11 * math.cos(math.radians(a)), wy + 0.11 * math.sin(math.radians(a)))], 0.018) for a in (20, 80, 140, 200, 260, 320)])
    S(cv, sp, '#5a3a20', bv=0.006, gl=0.4, sh=0.4)
    S(cv, ell(wx, wy, 0.03), '#3a2a1a', bv=0.012, gl=0.5, sh=0.3)
    return fin(cv, 'bronze')


@scene
def hz_poster_printer():
    cv = FCanvas(84217)
    cv.fill(texg(cv, vgrad('#1e2e5e', '#0a1028', 0.0, 1.0), 14, 0.15))
    cv.add('#ffcf7a', radial(0.10, 0.08, 0.55) * 0.3)
    S(cv, line([(0.08, 0.0), (0.08, 0.10)], 0.012), '#1a1a1a', bv=0.004, sh=0.2)
    S(cv, poly([(0.05, 0.10), (0.11, 0.10), (0.10, 0.16), (0.06, 0.16)]), '#2a2a2a', bv=0.006)
    glowdot(cv, 0.08, 0.135, 0.018, '#ffd890', g=3)
    pm = rect(0.20, 0.06, 0.84, 0.95)
    S(cv, pm, '#f2e6c8', bv=0.008, gl=0.1, sh=0.5)
    up = rect(0.22, 0.08, 0.82, 0.70)
    cv.over(texg(cv, rgrad(0.52, 0.35, 0.5, '#4a7ac0', '#1e3a7a'), 30, 0.1), up)
    cv.add('#ffe080', radial(0.52, 0.40, 0.34) * up * 0.3)
    skin = '#f6d0b0'
    sk = spoly([(0.47, 0.38), (0.58, 0.38), (0.74, 0.46), (0.79, 0.58), (0.70, 0.56), (0.66, 0.66), (0.56, 0.60), (0.46, 0.67), (0.38, 0.58),
                (0.28, 0.62), (0.31, 0.50)])
    S(cv, line([(0.60, 0.58), (0.72, 0.67)], 0.032), '#141414', bv=0.008, gl=0.4, sh=0.2)
    S(cv, sk, '#ffd02a', bv=0.04, gl=0.4, sh=0.3)
    cv.over('#f08a1a', union(sline([(0.40, 0.48), (0.46, 0.58)], mw(0.012, 0.005)), sline([(0.56, 0.46), (0.60, 0.58)], mw(0.012, 0.005)),
                             sline([(0.66, 0.48), (0.72, 0.55)], mw(0.012, 0.005))) * sk * 0.8)
    S(cv, poly([(0.47, 0.25), (0.57, 0.25), (0.585, 0.40), (0.46, 0.40)]), '#e8302a', bv=0.02, gl=0.3, sh=0.2)
    S(cv, union(sline([(0.475, 0.27), (0.40, 0.20), (0.35, 0.12)], 0.035), sline([(0.565, 0.27), (0.64, 0.19), (0.70, 0.12)], 0.035)), skin, bv=0.012, gl=0.3, sh=0.2)
    hd(cv, 0.52, 0.19, 0.06, skin, d=1, expr='laugh', hair='bun', hairc='#1a1410', ol=0.6)
    bm = Z()
    rng = cv.rng
    for (y0, y1) in ((0.74, 0.81), (0.84, 0.91)):
        x = 0.25
        while x < 0.78:
            w_ = 0.03 + 0.05 * rng.random()
            bm = union(bm, rrect(x, y0, min(x + w_, 0.79), y1, 0.012))
            x += w_ + 0.018
    S(cv, bm, '#e02a20', bv=0.008, gl=0.3, sh=0.2, ol=0.3)
    return fin(cv, 'bronze')


@scene
def hz_plaster_cast_gallery():
    cv = FCanvas(84218)
    cv.fill(texg(cv, vgrad('#9a3a2c', '#5a1e16', 0.0, 0.82), 12, 0.12))
    D(cv, rect(-0.1, 0.82, 1.1, 1.1), texg(cv, vgrad('#7a5a3c', '#4a3422', 0.82, 1.0), 20, 0.15), bv=0.003)
    plaster = '#f2eee4'
    S(cv, rect(0.52, 0.55, 0.84, 0.94), '#d8d2c4', bv=0.02, gl=0.3, sh=0.45)
    S(cv, rect(0.50, 0.52, 0.86, 0.565), '#e8e2d4', bv=0.01, gl=0.3)
    S(cv, rect(0.50, 0.92, 0.86, 0.95), '#c8c2b4', bv=0.008)
    hm_ = union(head_profile_m(0.68, 0.32, 0.40, d=-1), rect(0.62, 0.40, 0.74, 0.52))
    S(cv, hm_, plaster, bv=0.05, gl=0.35, sh=0.45)
    curls = ells([(0.68 + 0.06 * math.cos(a), 0.235 + 0.07 * math.sin(a), 0.03, 0.03) for a in np.linspace(math.pi * 0.95, math.pi * 2.1, 9)]
                 + [(0.74, 0.28, 0.03, 0.03), (0.76, 0.33, 0.028, 0.028), (0.75, 0.38, 0.026, 0.026)])
    S(cv, curls * band(-1, 0.40), plaster, bv=0.014, gl=0.3, sh=0.15)
    cv.mul(ell(0.585, 0.30, 0.01, 0.006), 0.5)
    S(cv, rect(0.60, 0.50, 0.76, 0.53), '#e2dccc', bv=0.006)
    f = T(0.30, 0.74, 9)
    bd = poly(TP(f, [(-0.17, -0.21), (0.17, -0.21), (0.17, 0.21), (-0.17, 0.21)]))
    S(cv, bd, '#9a6a3c', bv=0.012, gl=0.3, sh=0.45)
    pp = poly(TP(f, [(-0.145, -0.185), (0.145, -0.185), (0.145, 0.185), (-0.145, 0.185)]))
    cv.over(tex(cv, '#f4ecd8', 40, 0.1), pp)
    sk = line(cr(TP(f, [(0.06, 0.15), (0.05, 0.03), (-0.02, -0.02), (-0.04, -0.06), (-0.025, -0.08), (-0.03, -0.12), (0.02, -0.16), (0.08, -0.13), (0.10, -0.05)]), 4), mw(0.008, 0.003))
    hatch = union(*[line([f(0.05 + 0.02 * k, -0.12), f(0.02 + 0.02 * k, -0.02)], mw(0.005, 0.002)) for k in range(4)])
    cv.over('#2e2e30', union(sk, hatch) * pp * 0.85)
    return fin(cv, 'bronze')


def _bm_front(cv, cx, top, base, n, wing_w, scale=1.0, stone='#ece6d8', sky_shadow='#b8b4a8', people=None):
    """The British Museum's south front: central octastyle portico with sculpted pediment, colonnaded wings."""
    s = scale
    pw = 0.48 * s
    x0, x1 = cx - pw / 2, cx + pw / 2
    colh = (base - top)
    # wings
    for sgn in (-1, 1):
        a, b_ = (x0 - wing_w, x0) if sgn < 0 else (x1, x1 + wing_w)
        S(cv, rect(min(a, b_), top + colh * 0.10, max(a, b_), base), darken(stone, 0.18), bv=0.008 * s, sh=0.25)
        nn = max(2, int(abs(b_ - a) / (0.06 * s)))
        for i in range(nn):
            x = a + (b_ - a) * (i + 0.5) / nn
            S(cv, rect(x - 0.012 * s, top + colh * 0.18, x + 0.012 * s, base - 0.01 * s), stone, bv=0.008 * s, gl=0.35, sh=0.25)
        S(cv, rect(min(a, b_) - 0.005, top + colh * 0.06, max(a, b_) + 0.005, top + colh * 0.18), stone, bv=0.008 * s)
    S(cv, rect(x0 + 0.01 * s, top, x1 - 0.01 * s, base), darken(stone, 0.22), bv=0.008 * s, sh=0.3)
    for i in range(n):
        x = x0 + 0.03 * s + (pw - 0.06 * s) * (i + 0.5) / n
        S(cv, rect(x - 0.014 * s, top + colh * 0.06, x + 0.014 * s, base), stone, bv=0.01 * s, gl=0.4, sh=0.3)
        D(cv, union(ell(x - 0.014 * s, top + colh * 0.06, 0.008 * s), ell(x + 0.014 * s, top + colh * 0.06, 0.008 * s)), stone, bv=0.004)
    S(cv, rect(x0 - 0.01 * s, top - 0.05 * s, x1 + 0.01 * s, top + colh * 0.06), stone, bv=0.01 * s)
    ped = poly([(x0 - 0.02 * s, top - 0.045 * s), (cx, top - 0.17 * s), (x1 + 0.02 * s, top - 0.045 * s)])
    S(cv, ped, stone, bv=0.012 * s)
    tym = poly([(x0 + 0.05 * s, top - 0.058 * s), (cx, top - 0.145 * s), (x1 - 0.05 * s, top - 0.058 * s)])
    cv.over(darken(stone, 0.15), tym)
    figs = Z()
    for i in range(9):
        t = (i + 0.5) / 9.0
        x = x0 + 0.07 * s + (pw - 0.14 * s) * t
        hgt = (0.09 - 0.07 * abs(t - 0.5) * 2) * s
        figs = union(figs, X.figure(x, top - 0.06 * s, hgt, robe=True))
    D(cv, figs * tym, lighten(stone, 0.05), bv=0.003)
    return x0, x1


@wonder
def hz_british_museum():
    cv = FCanvas(84219)
    if ICON:
        K.sky(cv, 'day', horizon=0.80, clouds=0.25)
        stone = '#ece6d8'
        S(cv, rect(0.04, 0.76, 0.96, 0.82), darken(stone, 0.06), bv=0.008)
        S(cv, rect(0.24, 0.80, 0.76, 0.86), stone, bv=0.008)
        S(cv, rect(0.20, 0.84, 0.80, 0.90), darken(stone, 0.05), bv=0.008)
        _bm_front(cv, 0.5, 0.42, 0.78, 8, 0.20, scale=1.0)
        K.land(cv, '#8a9070', 0.90, haze_col=None)
        return fin(cv, 'gold', 'gold')
    _bm_splash(cv)
    return fin(cv, 'gold', 'gold')


def gent(cv, x, base, s, coat, skin='#e8b896', d=1, hat='tall', hatc='#1c1b20', legs='#2a2a30', arm=0, arm2=0, stride=0.0, lean=0.0):
    return person(cv, x, base, s, coat, skin, d, arm=arm, arm2=arm2, stride=stride, lean=lean, legs=legs, hat=hat, hatc=hatc)


def lady(cv, x, base, s, dress, skin='#ecc4a6', d=1, hat='hood', hatc='#e8dcc0', wide=1.0, arm=12, arm2=8):
    """Woman in a bell-shaped skirt (crinoline / panniers), a crowd figure. Returns the head (x, y, r)."""
    hand, m, hh = person(cv, x, base, s, dress, skin, d, arm=arm, arm2=arm2, robe=0.0, hat=hat, hatc=hatc)
    w = s * 0.30 * wide
    sk = spoly([(x - s * 0.07, base - s * 0.58), (x + s * 0.07, base - s * 0.58), (x + w * 0.72, base - s * 0.25), (x + w, base - s * 0.02),
                (x, base + s * 0.012), (x - w, base - s * 0.02), (x - w * 0.72, base - s * 0.25)])
    S(cv, sk, dress, bv=s * 0.08, gl=0.25, sh=0.25, ow=mw(0.008, 0.004))
    cv.mul(sk * vmask(base - s * 0.5, base), 0.15)
    return hh


def _bm_splash(cv):
    rng = cv.rng
    cv.fill(vgrad('#8aa8c8', '#e8e0cc', 0.0, 0.60))
    n = noise(rng, 4, 3)
    cv.over('#f6f0e2', np.clip((n - 0.5) * 2.2, 0, 1) * 0.35 * np.clip(1.2 - YN / 0.6, 0, 1))
    stone = '#e6e0d0'
    D(cv, rect(XMIN - 0.05, 0.66, XMAX + 0.05, 1.05), texg(cv, vgrad('#c8bca4', '#9a8e78', 0.66, 1.0), 25, 0.12), bv=0.003)
    for x0_, x1_, top in ((XMIN - 0.05, 0.215, 0.25), (0.785, XMAX + 0.05, 0.25)):
        S(cv, rect(x0_, top, x1_, 0.66), darken(stone, 0.2), bv=0.006, sh=0.25)
        for x in np.arange(x0_ + 0.03, x1_ - 0.01, 0.055):
            S(cv, rect(x - 0.011, top + 0.06, x + 0.011, 0.66), stone, bv=0.008, gl=0.35, sh=0.25)
        S(cv, rect(x0_, top, x1_, top + 0.06), stone, bv=0.008)
    x0, x1 = _bm_front(cv, 0.5, 0.26, 0.60, 8, 0.0, scale=1.25)
    dm = rect(0.465, 0.38, 0.535, 0.60)
    S(cv, dm, '#2a1e12', bv=0.004, depth=-1, gl=0, sh=0)

    def hall(c):
        c.fill(vgrad('#6a4a24', '#c8902a', 0.38, 0.60))
        c.add('#ffd27a', blur(ell(0.50, 0.44, 0.05, 0.04), 0.02) * 0.8)
        c.shape(rect(0.482, 0.53, 0.518, 0.60), '#5a4a3a', bevel=0.004, gloss=0.2, shadow=0.2, outline=0.4, ow=0.003)
        c.shape(union(ell(0.50, 0.475, 0.022, 0.03), poly([(0.47, 0.53), (0.475, 0.48), (0.525, 0.48), (0.53, 0.53)]),
                      poly([(0.474, 0.47), (0.50, 0.43), (0.526, 0.47), (0.53, 0.51), (0.47, 0.51)])), '#a8402a', bevel=0.008, gloss=0.4, shadow=0.2, outline=0.4, ow=0.003)
        c.over('#e8c890', ell(0.50, 0.475, 0.012, 0.016) * 0.4)
    inside(cv, dm, hall)
    S(cv, rect(x0 - 0.04, 0.60, x1 + 0.04, 0.635), stone, bv=0.006)
    S(cv, rect(x0 - 0.08, 0.63, x1 + 0.08, 0.665), darken(stone, 0.05), bv=0.006)
    S(cv, rect(x0 - 0.12, 0.66, x1 + 0.12, 0.70), darken(stone, 0.1), bv=0.006)
    rail = Z()
    for x in np.arange(XMIN, XMAX, 0.03):
        rail = union(rail, rect(x - 0.003, 0.84, x + 0.003, 0.92))
    rail = union(rail, rect(XMIN - 0.05, 0.84, XMAX + 0.05, 0.85), rect(XMIN - 0.05, 0.91, XMAX + 0.05, 0.92))
    gate = rect(0.30, 0.80, 0.70, 0.95)
    for x in (-0.18, 0.22, 0.78, 1.18):
        S(cv, rect(x - 0.006, 0.62, x + 0.006, 0.92), '#2a2a2a', bv=0.003, sh=0.2)
        S(cv, poly([(x - 0.02, 0.60), (x + 0.02, 0.60), (x + 0.014, 0.63), (x - 0.014, 0.63)]), '#3a3a30', bv=0.004)
        glowdot(cv, x, 0.615, 0.012, '#ffd27a', g=3)
    crowd = [(0.38, 0.66, 'g', '#2a2a30'), (0.44, 0.645, 'l', '#6a3a5a'), (0.56, 0.65, 'g', '#3a3226'), (0.62, 0.665, 'l', '#2a4a6a'),
             (0.29, 0.73, 'l', '#8a3a2a'), (0.33, 0.735, 'g', '#1e1e24'), (0.70, 0.74, 'g', '#2a2a30'), (0.76, 0.735, 'l', '#4a5a3a'),
             (0.12, 0.86, 'g', '#2a2622'), (0.18, 0.865, 'l', '#5a3a6a'), (0.88, 0.87, 'l', '#7a4a2a'), (0.94, 0.86, 'g', '#1e2026'),
             (-0.12, 0.80, 'g', '#2a2a2a'), (1.12, 0.82, 'l', '#3a5a7a')]
    for (x, base, kind, c) in sorted(crowd, key=lambda t: t[1]):
        s = 0.10 + (base - 0.64) * 0.55
        if kind == 'g':
            gent(cv, x, base, s, c, d=1 if x < 0.5 else -1, hat='tall', stride=0.12)
        else:
            lady(cv, x, base, s, c, d=1 if x < 0.5 else -1, hat='hood', hatc='#e8dcc0', wide=1.2)
    S(cv, sub(rail, gate), '#1e1e22', bv=0.002, gl=0.4, sh=0.25)


def wreath(cv, cx, cy, r, leaf='#d8b040', n=8, gap=60, L=None, Wd=None, sh=0.3, ry=None, stem=None):
    """Two laurel branches rising round (cx, cy) from the bottom, open at the top. Returns the mask."""
    ry = ry or r
    L = L or r * 0.36
    Wd = Wd or L * 0.42
    stem = stem or darken(leaf, 0.35)
    leaves, stems = [], []
    for side in (-1, 1):
        a0, a1 = (98.0, 270.0 - gap / 2.0) if side < 0 else (82.0, -90.0 + gap / 2.0)
        stems.append(arcpts(cx, cy, r, ry, a0, a1, 30))
        for i in range(n):
            t = (i + 0.55) / n
            a = math.radians(a0 + (a1 - a0) * t)
            px, py = cx + r * math.cos(a), cy + ry * math.sin(a)
            sgn = 1 if a1 > a0 else -1
            tang = math.degrees(math.atan2(ry * math.cos(a) * sgn, -r * math.sin(a) * sgn))
            sc = 1.0 - 0.28 * t
            for k in (-1, 1):
                leaves.append(leaf_m(px, py, L * sc, Wd * sc, tang + k * 38))
    sm = lines(stems, max(mw(0.012, 0.004), r * 0.035))
    S(cv, sm, stem, bv=0.004, gl=0.2, sh=sh * 0.6, ol=0.5)
    lm = union(*leaves)
    S(cv, lm, leaf, bv=mw(0.008, 0.004), gl=0.5, sh=sh, ol=0.55)
    return union(sm, lm)


def crown_m(cx, base, w, h):
    """Royal crown: band, five points with pearls, arches."""
    band_ = rect(cx - w / 2, base - h * 0.28, cx + w / 2, base)
    pts = [(cx - w / 2, base - h * 0.26)]
    for i in range(5):
        x = cx - w / 2 + w * i / 4.0
        pts += [(x, base - h * (0.75 if i % 2 == 0 else 0.6))]
        if i < 4:
            pts += [(x + w / 8.0, base - h * 0.32)]
    pts += [(cx + w / 2, base - h * 0.26)]
    top = poly(pts)
    pearls = ells([(cx - w / 2 + w * i / 4.0, base - h * (0.78 if i % 2 == 0 else 0.63), w * 0.05, w * 0.05) for i in range(5)])
    orb = union(ell(cx, base - h * 0.92, w * 0.07), rect(cx - w * 0.012, base - h * 1.06, cx + w * 0.012, base - h * 0.94),
                rect(cx - w * 0.04, base - h * 1.02, cx + w * 0.04, base - h * 0.995))
    return union(band_, top), pearls, orb


@wonder
def hz_capstone_brush():
    cv = FCanvas(84220)
    if ICON:
        field(cv, '#3a1a1a', '#0e0606')
        wreath(cv, 0.53, 0.56, 0.33, leaf='#e0b444', n=8, gap=70, sh=0.35)
        sm = shield_m(0.53, 0.58, 0.40, 0.48)
        S(cv, sm, '#e0b444', bv=0.02, gl=0.6, sh=0.4)
        S(cv, shield_m(0.53, 0.58, 0.34, 0.42), vgrad('#c8202a', '#7a0e14', 0.36, 0.80), bv=0.016, depth=-1, gl=0.3, sh=0)
        for (a, col) in ((-30, '#e8d0a0'), (0, '#c89a5a'), (30, '#e8d0a0')):
            f = T(0.53, 0.60, a)
            S(cv, line([f(0.0, 0.0), f(0.0, -0.22)], 0.016), '#1a1a1a', bv=0.005, gl=0.4, sh=0.3)
            S(cv, poly(TP(f, [(-0.014, -0.22), (0.014, -0.22), (0.0, -0.28)])), col, bv=0.005, gl=0.3, sh=0.2)
        pal = sub(ellp(0.53, 0.64, 0.13, 0.085, -10), union(ell(0.47, 0.62, 0.022), ell(0.43, 0.69, 0.035)))
        S(cv, pal, '#f2e2b8', bv=0.02, gl=0.5, sh=0.35)
        for (x, y, c) in ((0.52, 0.59, '#2a5ad0'), (0.58, 0.60, '#f2d030'), (0.62, 0.65, '#2aa040'), (0.58, 0.70, '#ffffff'), (0.51, 0.70, '#141414')):
            S(cv, ell(x, y, 0.018), c, bv=0.008, gl=0.6, sh=0.15, ol=0.4)
        cm, pearls, orb = crown_m(0.53, 0.33, 0.24, 0.20)
        S(cv, cm, '#e8bc48', bv=0.012, gl=0.7, sh=0.35)
        D(cv, pearls, '#f8f4ec', bv=0.006, gl=0.8)
        S(cv, orb, '#e8bc48', bv=0.008, gl=0.7, sh=0.2)
        D(cv, rect(0.41, 0.30, 0.65, 0.32), '#c8202a', bv=0.004)
        return fin(cv, 'silver', 'silver')
    _ra_splash(cv)
    return fin(cv, 'silver', 'silver')


def widehat(cv, hx, hy, hr, col='#2a2a30', feather=None):
    m = union(ell(hx, hy - hr * 0.55, hr * 2.1, hr * 0.38), ell(hx, hy - hr * 0.95, hr * 0.95, hr * 0.55))
    D(cv, m, col, bv=hr * 0.3, gl=0.3, ol=0.5)
    if feather:
        D(cv, ellp(hx + hr * 0.7, hy - hr * 1.35, hr * 0.95, hr * 0.32, -30), feather, bv=hr * 0.2)


def _ra_splash(cv):
    rng = cv.rng
    cv.fill(texg(cv, vgrad('#a82a26', '#6a1614', 0.1, 0.8), 14, 0.12))
    cv.over(vgrad('#fffaf0', '#f2e2c0', 0.0, 0.08), band(-0.1, 0.075))
    D(cv, rect(XMIN - 0.05, 0.07, XMAX + 0.05, 0.10), '#e8dcc0', bv=0.006)
    cv.add('#fff6e0', blur(band(0.08, 0.40), 0.08) * 0.10)
    fm = Z()
    pics = []
    y = 0.12
    while y < 0.70:
        rh = min(0.06 + 0.07 * rng.random(), 0.72 - y)
        x = XMIN + rng.random() * 0.03
        while x < XMAX - 0.02:
            w_ = rh * (0.6 + 1.1 * rng.random())
            pics.append((x, y, min(x + w_, XMAX), y + rh - 0.008))
            x += w_ + 0.008
        y += rh
    for (a, b_, c, d) in pics:
        if 0.18 < a < 0.62 and 0.38 < b_ < 0.56:
            continue
        fw_ = max(0.006, min(c - a, d - b_) * 0.1)
        fm = union(fm, sub(rect(a, b_, c, d), rect(a + fw_, b_ + fw_, c - fw_, d - fw_)))
        im = rect(a + fw_, b_ + fw_, c - fw_, d - fw_)
        k = rng.random()
        if k < 0.45:
            landscape_art(cv, im, a + fw_, b_ + fw_, c - fw_, d - fw_, sky=['#c8d4d8', '#e8d0a0', '#b8c8d8'][int(rng.integers(0, 3))],
                          hill=['#5a6a3a', '#4a5a3a', '#7a6a3a'][int(rng.integers(0, 3))], far='#8a9a8a')
        elif k < 0.80:
            cv.over(vgrad('#3a2a1e', '#1a120c', b_, d), im)
            cx_, cy_ = (a + c) / 2, b_ + (d - b_) * 0.4
            cv.over('#e0b896', ell(cx_, cy_, (c - a) * 0.12, (d - b_) * 0.14) * im)
            cv.over(['#2a2a3a', '#6a1a1a', '#1a3a2a'][int(rng.integers(0, 3))], ell(cx_, d, (c - a) * 0.32, (d - b_) * 0.36) * im)
        else:
            cv.over(vgrad('#5a4a3a', '#2a1e14', b_, d), im)
            cv.over('#c8a070', ells([(a + (c - a) * u, b_ + (d - b_) * 0.6, (c - a) * 0.05, (d - b_) * 0.18) for u in (0.25, 0.4, 0.55, 0.7)]) * im)
    S(cv, fm, '#d8a840', bv=0.004, gl=0.6, sh=0.35, ow=0.003)
    picture(cv, 0.20, 0.38, 0.60, 0.56, lambda c, m, a, b, cc, d: landscape_art(c, m, a, b, cc, d, sky='#e8d8a8', hill='#4a5a32', far='#8a9878', sun='#fff4d0'),
            fcol='#e0b040', fw=0.016)
    D(cv, rect(XMIN - 0.05, 0.70, XMAX + 0.05, 1.05), texg(cv, vgrad('#7a5a3a', '#4a3420', 0.70, 1.0), 25, 0.12), bv=0.003)
    sk = '#ecc0a0'
    crowd = [(-0.20, 0.86, 'm', '#3a4a6a'), (-0.08, 0.84, 'w', '#c8a0b0'), (0.70, 0.84, 'w', '#8ab0c8'), (0.82, 0.85, 'm', '#6a3a2a'),
             (0.95, 0.83, 'w', '#e8d0a0'), (1.08, 0.86, 'm', '#2a4a3a'), (1.18, 0.84, 'w', '#a87ab0'), (0.06, 0.85, 'm', '#5a4a6a')]
    for (x, base, kind, c) in crowd:
        s = 0.36
        if kind == 'm':
            hand, m, (hx, hy, hr) = person(cv, x, base, s, c, sk, -1 if x > 0.5 else 1, arm=150 if x in (0.82,) else 10, arm2=5, hat='tricorn', hatc='#1e1c1c')
        else:
            hx, hy, hr = lady(cv, x, base, s, c, sk, -1 if x > 0.5 else 1, hat='bun', hatc='#f2eee6', wide=1.25, arm=20)
            widehat(cv, hx, hy, hr, '#2a2a30' if x < 0.9 else '#f2eee6', feather='#f8f4ec')
    b, hc, hr = man(cv, 0.34, 0.99, 0.56, 1, '#1a1a20', skin='#e8bc9a', legc='#1a1a20',
                    arms=([(0.06, 0.58), (0.08, 0.44)], [(0.18, 0.80), (0.30, 1.02)]), expr='happy', hair='wig', hairc='#ece8e0', look=(1, -1))
    b, hc, hr = man(cv, 0.52, 0.99, 0.48, 1, '#4a6a9a', skin='#f0c8a8', legc='#e8e0d0',
                    arms=([(0.08, 0.58), (0.14, 0.52)], [(0.10, 0.56), (0.18, 0.50)]), expr='wonder', hair='tousled', hairc='#8a5a2a', look=(1, -1))
    S(cv, poly([(0.585, 0.725), (0.64, 0.715), (0.645, 0.775), (0.59, 0.785)]), '#f4eedc', bv=0.004, sh=0.25, ow=0.004)
    cv.mul(line([(0.595, 0.74), (0.63, 0.735)], 0.003), 0.4)


@scene
def hz_comic_book_publisher():
    cv = FCanvas(84221)
    cv.fill(texg(cv, rgrad(0.5, 0.4, 0.9, '#f4ecd2', '#c8b88e'), 20, 0.1))
    dots = np.clip(1 - np.hypot((XN / 0.05) % 1.0 - 0.5, (YN / 0.05) % 1.0 - 0.5) / 0.25, 0, 1)
    cv.over('#d8c8a0', dots * 0.5)
    cols = ['#2a5ad0', '#2aa04a', '#e8302a', '#f2c020', '#8a3ad0']
    for i in range(5):
        y = 0.86 - i * 0.045
        off = (i % 2) * 0.02 - 0.01
        m = poly([(0.14 + off, y - 0.03), (0.86 + off, y - 0.03), (0.88 + off, y), (0.12 + off, y)])
        S(cv, m, cols[i], bv=0.006, gl=0.3, sh=0.35)
        cv.over('#f6f0e0', poly([(0.14 + off, y - 0.012), (0.86 + off, y - 0.012), (0.87 + off, y - 0.004), (0.13 + off, y - 0.004)]) * 0.7)
    cover = poly([(0.18, 0.16), (0.84, 0.14), (0.88, 0.64), (0.14, 0.66)])
    S(cv, cover, vgrad('#ffe040', '#ffb020', 0.14, 0.66), bv=0.01, gl=0.3, sh=0.45)
    cv.over('#e8302a', poly([(0.18, 0.16), (0.84, 0.14), (0.845, 0.24), (0.175, 0.255)]))
    cv.over('#fff6e0', ells([(0.28, 0.205, 0.03, 0.022), (0.40, 0.20, 0.03, 0.022), (0.52, 0.198, 0.03, 0.022)]) * 0.0)
    burst = star(0.52, 0.46, 0.20, n=10, inner=0.7)
    cv.over('#ffffff', burst * cover * 0.85)
    hero = union(ell(0.60, 0.33, 0.035), poly([(0.57, 0.36), (0.63, 0.37), (0.56, 0.50), (0.50, 0.48)]),
                 line([(0.60, 0.37), (0.72, 0.30)], 0.03), line([(0.58, 0.38), (0.48, 0.34)], 0.03),
                 line([(0.53, 0.49), (0.44, 0.56), (0.38, 0.53)], 0.034), line([(0.55, 0.50), (0.52, 0.60), (0.45, 0.63)], 0.034))
    cape = poly([(0.58, 0.37), (0.62, 0.38), (0.48, 0.58), (0.40, 0.62)])
    S(cv, cape, '#2a5ad0', bv=0.01, gl=0.4, sh=0.2)
    S(cv, hero, '#e8302a', bv=0.012, gl=0.5, sh=0.3)
    cv.over('#141414', lines([((0.30, 0.40), (0.40, 0.45)), ((0.28, 0.48), (0.38, 0.50)), ((0.32, 0.56), (0.40, 0.56))], mw(0.008, 0.004)))
    return fin(cv, 'steel')


@scene
def hz_manga_studio():
    cv = FCanvas(84222)
    cv.fill(texg(cv, rgrad(0.40, 0.45, 0.9, '#5a4430', '#140e08'), 10, 0.1))
    cv.add('#ffcf7a', radial(0.42, 0.50, 0.55) * 0.35)
    S(cv, line([(0.06, 0.0), (0.16, 0.10), (0.30, 0.06)], 0.02), '#2a2a2a', bv=0.006, gl=0.5, sh=0.3)
    sh_ = poly([(0.24, 0.04), (0.38, 0.10), (0.36, 0.20), (0.20, 0.16)])
    S(cv, sh_, '#3a3a3e', bv=0.012, gl=0.5)
    cv.glow(ell(0.30, 0.19, 0.05, 0.02), '#fff0c0', 0.04, 0.9)
    cv.add('#ffe8b0', blur(poly([(0.24, 0.17), (0.37, 0.19), (0.80, 0.90), (0.10, 0.90)]), 0.03) * 0.15)
    pg = poly([(0.20, 0.24), (0.80, 0.22), (0.86, 0.88), (0.14, 0.90)])
    S(cv, pg, '#fbfaf6', bv=0.008, gl=0.1, sh=0.45)
    P = lambda u, v: (0.20 + u * 0.60 - v * 0.06 + u * v * 0.12, 0.24 - u * 0.02 + v * 0.66 + u * v * 0.0)
    panels = [(0.06, 0.06, 0.94, 0.30), (0.06, 0.34, 0.46, 0.64), (0.50, 0.34, 0.94, 0.64), (0.06, 0.68, 0.94, 0.94)]
    for i, (u0, v0, u1, v1) in enumerate(panels):
        pm = poly([P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)])
        cv.over('#141414', edge(pm, 0.003))
        inked = i in (0, 1)
        col = '#141414' if inked else '#9a9a9a'
        if i == 0:
            cv.over(col, lines([(P(0.15 + 0.08 * k, 0.08), P(0.10 + 0.1 * k, 0.28)) for k in range(9)], mw(0.006, 0.003)) * pm)
            cv.over(col, ell(P(0.62, 0.18)[0], P(0.62, 0.18)[1], 0.05, 0.05) * pm)
        elif i == 1:
            cv.over(col, union(ell(P(0.26, 0.45)[0], P(0.26, 0.45)[1], 0.05, 0.055), poly([P(0.12, 0.64), P(0.20, 0.52), P(0.32, 0.52), P(0.40, 0.64)])) * pm)
        elif i == 2:
            cv.over(col, union(arc(P(0.72, 0.48)[0], P(0.72, 0.48)[1], 0.05, 0.05, 0, 360, mw(0.006, 0.003)),
                               line([P(0.58, 0.62), P(0.86, 0.40)], mw(0.006, 0.003))) * pm * 0.8)
        else:
            cv.over(col, lines([(P(0.12, 0.80), P(0.88, 0.76)), (P(0.20, 0.88), P(0.70, 0.86))], mw(0.006, 0.003)) * pm * 0.8)
    tone = poly([(0.02, 0.70), (0.30, 0.66), (0.34, 0.98), (0.04, 1.02)])
    dots = np.clip(1 - np.hypot((XN / 0.022) % 1.0 - 0.5, (YN / 0.022) % 1.0 - 0.5) / 0.3, 0, 1)
    S(cv, tone, '#d8d8dc', bv=0.004, gl=0.2, sh=0.35)
    cv.over('#5a5a60', dots * tone * 0.8)
    S(cv, line([(0.70, 0.94), (0.94, 0.70)], 0.022), '#141414', bv=0.006, gl=0.6, sh=0.4)
    S(cv, poly([(0.94, 0.70), (0.97, 0.66), (0.955, 0.715)]), '#c8ccd2', bv=0.004, gl=0.8, sh=0.2)
    S(cv, union(rrect(0.84, 0.78, 0.96, 0.92, 0.02), rect(0.87, 0.74, 0.93, 0.79)), '#141418', bv=0.02, gl=0.8, sh=0.4)
    return fin(cv, 'steel')


@scene
def hz_generative_art_studio():
    cv = FCanvas(84223)
    cv.fill(texg(cv, vgrad('#4a4e5a', '#1e2028', 0.0, 0.7), 10, 0.08))
    D(cv, rect(-0.1, 0.66, 1.1, 1.1), texg(cv, vgrad('#8a8e98', '#4a4e58', 0.66, 1.0), 20, 0.1), bv=0.004)
    S(cv, rrect(0.06, 0.10, 0.56, 0.56, 0.02), '#1a1c22', bv=0.02, gl=0.4, sh=0.45)
    scr = rect(0.09, 0.13, 0.53, 0.53)
    cv.over('#06070c', scr)

    def spiral(c, cx, cy, r, k, clip, w):
        pts_all = []
        for j in range(5):
            pts = []
            for t in np.linspace(0, 1, 90):
                a = t * 9.0 + j * 1.25
                rr = r * (0.08 + 0.92 * t)
                pts.append((cx + rr * math.cos(a) * (1 + 0.15 * math.sin(3 * a + j)), cy + rr * math.sin(a)))
            c.over(mix('#2a7aff', '#ff2ad0', j / 4.0), line(pts[:int(len(pts) * k)], w) * clip)
    spiral(cv, 0.31, 0.33, 0.18, 1.0, scr, mw(0.008, 0.003))
    cv.glow(scr * 0.3, '#5a6aff', 0.02, 0.3)
    S(cv, rect(0.27, 0.56, 0.35, 0.66), '#2a2c32', bv=0.008)
    S(cv, poly([(0.56, 0.62), (0.96, 0.62), (0.98, 0.82), (0.54, 0.82)]), '#c8ccd2', bv=0.012, gl=0.4, sh=0.45)
    pp = poly([(0.60, 0.635), (0.92, 0.635), (0.935, 0.80), (0.585, 0.80)])
    cv.over('#fbfbf8', pp)
    spiral(cv, 0.76, 0.72, 0.075, 0.65, pp, mw(0.006, 0.0025))
    S(cv, rect(0.56, 0.60, 0.96, 0.635), '#5a5e66', bv=0.008, gl=0.5)
    S(cv, rect(0.785, 0.56, 0.82, 0.76), '#3a3e46', bv=0.008, gl=0.4)
    S(cv, poly([(0.795, 0.76), (0.81, 0.76), (0.80, 0.785)]), '#ff2ad0', bv=0.003, gl=0.5)
    return fin(cv, 'steel')


@wonder
def hz_cybernetic_serendipity():
    cv = FCanvas(84224)
    if ICON:
        cv.fill(texg(cv, rgrad(0.5, 0.5, 0.8, '#ffffff', '#e2e2de'), 30, 0.04))
        cx, cy = 0.52, 0.52
        m = Z()
        for k in range(18):
            side = 0.62 * 0.88 ** k
            sq = rot(sub(rect(cx - side / 2, cy - side / 2, cx + side / 2, cy + side / 2),
                         rect(cx - side / 2 + mw(0.012, 0.004), cy - side / 2 + mw(0.012, 0.004), cx + side / 2 - mw(0.012, 0.004), cy + side / 2 - mw(0.012, 0.004))),
                     45 + 8 * k, cx, cy)
            if k == 4:
                cv.over('#ff6a10', rot(rect(cx - side / 2, cy - side / 2, cx + side / 2, cy + side / 2), 45 + 8 * k, cx, cy))
            m = union(m, sq)
        cv.over('#141414', m)
        return fin(cv, 'gold', 'gold')
    _cs_splash(cv)
    return fin(cv, 'gold', 'gold')


def _cs_splash(cv):
    rng = cv.rng
    cv.fill(texg(cv, vgrad('#f8f8f6', '#dcdcd8', 0.0, 0.70), 20, 0.04))
    cv.add('#a8c8ff', radial(0.5, 0.0, 0.8) * 0.12)
    D(cv, rect(XMIN - 0.05, 0.70, XMAX + 0.05, 1.05), texg(cv, vgrad('#c8c8c4', '#9a9a96', 0.70, 1.0), 25, 0.06), bv=0.003)
    # the wall of plotter drawings
    for i, x in enumerate(np.arange(-0.22, 0.30, 0.13)):
        def art(c, m, a, b, cc, d, i=i):
            c.over('#fdfdfb', m)
            cx_, cy_ = (a + cc) / 2, (b + d) / 2
            mm = Z()
            for k in range(10):
                side = (cc - a) * 0.9 * 0.85 ** k
                mm = union(mm, rot(sub(rect(cx_ - side / 2, cy_ - side / 2, cx_ + side / 2, cy_ + side / 2),
                                       rect(cx_ - side / 2 + 0.002, cy_ - side / 2 + 0.002, cx_ + side / 2 - 0.002, cy_ + side / 2 - 0.002)), 10 * k * (1 if i % 2 else -1), cx_, cy_))
            c.over('#1a1a1a', mm * m)
        picture(cv, x, 0.22 + 0.04 * (i % 2), x + 0.10, 0.36 + 0.04 * (i % 2), art, fcol='#e8e8e4', fw=0.006, sh=0.25)
    # hanging mobiles
    for (x, L, kind) in ((0.06, 0.20, 'disc'), (0.40, 0.14, 'cyl'), (0.84, 0.18, 'disc'), (1.12, 0.22, 'cyl')):
        S(cv, line([(x, -0.02), (x, L)], 0.003), '#8a8a8a', bv=0.001, sh=0.1)
        if kind == 'disc':
            S(cv, line([(x - 0.10, L), (x + 0.10, L)], 0.006), '#c8ccd2', bv=0.003, gl=0.8, sh=0.2)
            for k, dx in enumerate((-0.10, -0.03, 0.05, 0.10)):
                S(cv, line([(x + dx, L), (x + dx, L + 0.05 + 0.03 * k)], 0.002), '#8a8a8a', bv=0.001, sh=0.1)
                S(cv, ellp(x + dx, L + 0.07 + 0.03 * k, 0.03, 0.01, 0), '#dfe4ea', bv=0.006, gl=0.9, sh=0.25)
            cv.glow(ell(x, L, 0.012), '#ff7a2a', 0.02, 0.8)
        else:
            S(cv, rrect(x - 0.03, L, x + 0.03, L + 0.16, 0.02), '#e8ecf2', bv=0.02, gl=0.8, sh=0.3)
            for k in range(3):
                glowdot(cv, x, L + 0.04 + k * 0.04, 0.008, '#ff8a2a', g=3)
    # the ear sculpture leaning to a laughing child
    S(cv, rect(0.66, 0.56, 0.74, 0.86), '#f4f4f2', bv=0.012, gl=0.3, sh=0.4)
    segs = [(0.70, 0.56), (0.67, 0.47), (0.61, 0.43), (0.56, 0.46)]
    for i in range(len(segs) - 1):
        S(cv, line([segs[i], segs[i + 1]], 0.028), '#c8ced6', bv=0.01, gl=0.8, sh=0.3)
        S(cv, ell(segs[i][0], segs[i][1], 0.022), '#8a929c', bv=0.008, gl=0.6, sh=0.2)
    S(cv, ellp(0.53, 0.50, 0.07, 0.03, 40), '#eef2f6', bv=0.012, gl=0.8, sh=0.3)
    S(cv, ellp(0.53, 0.50, 0.05, 0.018, 40), '#9aa4ae', bv=0.008, depth=-1, gl=0.4, sh=0)
    b, hc, hr = man(cv, 0.48, 0.90, 0.32, 1, '#ff7a2a', skin='#ecc4a6', legc='#2a4a8a',
                    arms=([(0.06, 0.6), (0.10, 0.5)], [(0.12, 0.66), (0.16, 0.76)]), expr='laugh', hair='bun', hairc='#5a3a1a', look=(1, -1))
    # the small robot on wheels before the drawings
    S(cv, ell(0.04, 0.87, 0.025), '#1a1a1a', bv=0.008)
    S(cv, ell(0.16, 0.87, 0.025), '#1a1a1a', bv=0.008)
    S(cv, rrect(0.02, 0.70, 0.18, 0.86, 0.015), '#d8dce2', bv=0.016, gl=0.6, sh=0.35)
    S(cv, rrect(0.05, 0.60, 0.15, 0.70, 0.015), '#c8ccd2', bv=0.014, gl=0.6, sh=0.3)
    for x in (0.08, 0.12):
        glowdot(cv, x, 0.645, 0.01, '#ff6a1a', g=3)
    S(cv, line([(0.10, 0.60), (0.10, 0.52)], 0.004), '#5a5a5a', bv=0.002, sh=0.2)
    glowdot(cv, 0.10, 0.515, 0.008, '#ff6a1a', g=3)
    # racks of equipment and the whistler
    for x in (1.00, 1.10, 1.20):
        S(cv, rect(x - 0.045, 0.36, x + 0.045, 0.86), '#7a8088', bv=0.008, gl=0.4, sh=0.4)
        for y in np.arange(0.40, 0.84, 0.06):
            D(cv, rect(x - 0.035, y, x + 0.035, y + 0.045), '#5a6068', bv=0.003)
            for k in range(3):
                cv.add(['#ff8a2a', '#7aff9a', '#ffffff'][(k + int(y * 50)) % 3], ell(x - 0.02 + 0.02 * k, y + 0.022, 0.005))
    S(cv, line([(0.88, 0.90), (0.88, 0.64)], 0.006), '#3a3a3a', bv=0.002, gl=0.6, sh=0.2)
    S(cv, ell(0.88, 0.625, 0.014, 0.02), '#2a2a2a', bv=0.006, gl=0.6)
    b, hc, hr = man(cv, 0.93, 0.92, 0.42, -1, '#3a7ac8', skin='#ecc4a6', legc='#ecc4a6', sleeve=0.4,
                    arms=([(0.06, 0.6), (0.08, 0.48)], [(0.10, 0.68), (0.06, 0.78)]), legs=([(-0.03, 0.24), (-0.04, 0.0)], [(0.03, 0.24), (0.05, 0.0)]),
                    robe=[(-0.15, 0.40), (0.15, 0.40), (0.13, 0.55), (-0.13, 0.55)], robec='#3a7ac8', expr='sniff', hair='bun', hairc='#1a1410')
    vis = [(0.24, 0.88, '#e8c020', 'w'), (0.32, 0.90, '#3a3a44', 'm'), (1.18, 0.95, '#c83a6a', 'w'), (-0.14, 0.94, '#2a5a3a', 'm'), (0.60, 0.97, '#5a3a8a', 'w')]
    for (x, base, c, k) in vis:
        if k == 'm':
            person(cv, x, base, 0.34, c, '#e8b896', 1 if x < 0.5 else -1, arm=10, arm2=5, legs='#2a2a30', hat='hair', hatc='#2a1e14')
        else:
            hand, m, hh = person(cv, x, base, 0.32, c, '#ecc4a6', 1 if x < 0.5 else -1, arm=10, arm2=5, legs='#ecc4a6', robe=0.42, robec=c, hat='hair', hatc='#1a1410')


# ============================================================== CW - the Wheel
def wheel_m(cx, cy, r, spokes=12, rim_w=None, hub=None):
    rim_w = rim_w or r * 0.17
    sp = lines([((cx, cy), (cx + r * 0.92 * math.cos(2 * math.pi * k / spokes), cy + r * 0.92 * math.sin(2 * math.pi * k / spokes))) for k in range(spokes)],
               max(r * 0.09, mw(0.006, 0.002)))
    return union(ring(cx, cy, r - rim_w / 2, r - rim_w / 2, rim_w), sp, ell(cx, cy, hub or r * 0.2))


def coach_parts(x, base, s, d=1):
    """Masks of a mail coach (side view, travelling toward d): wheels, lower body, upper body, boot, box, roof, perch."""
    f = lambda u, v: (x + d * u * s, base - v * s)
    R_ = lambda u0, v0, u1, v1: poly([f(u0, v0), f(u1, v0), f(u1, v1), f(u0, v1)])
    out = {}
    out['wheels'] = union(wheel_m(*f(-0.40, 0.30), r=0.30 * s, spokes=12), wheel_m(*f(0.42, 0.24), r=0.24 * s, spokes=10))
    out['perch'] = line([f(-0.40, 0.30), f(0.42, 0.26), f(0.70, 0.40)], max(0.04 * s, mw(0.008, 0.003)))
    out['lower'] = poly(cr([f(-0.50, 0.66), f(0.38, 0.66), f(0.36, 0.44), f(0.20, 0.38), f(-0.36, 0.38), f(-0.50, 0.46)], 4, True))
    out['upper'] = R_(-0.46, 0.92, 0.34, 0.66)
    out['win'] = union(R_(-0.38, 0.86, -0.12, 0.72), R_(0.0, 0.86, 0.26, 0.72))
    out['roof'] = R_(-0.52, 0.98, 0.40, 0.92)
    out['boot'] = R_(-0.72, 0.80, -0.50, 0.50)
    out['box'] = union(R_(0.38, 0.80, 0.62, 0.72), line([f(0.40, 0.72), f(0.66, 0.46)], max(0.035 * s, mw(0.008, 0.003))))
    out['f'] = f
    return out


def coach_mask(x, base, s, d=1, horses=True):
    """Silhouette of a coach and four (for a painted sign)."""
    p = coach_parts(x, base, s, d)
    m = union(p['wheels'], p['perch'], p['lower'], p['upper'], p['roof'], p['boot'], p['box'])
    m = sub(m, p['win'] * 0.8)
    if horses:
        f = p['f']
        for (u, v_off) in ((1.05, 0.0), (1.75, 0.0), (1.15, 0.05), (1.85, 0.05)):
            hx, hb = f(u, v_off)
            m = union(m, quad(hx, hb, 0.62 * s, d, 'horse', run=0.8))
        m = union(m, line([f(0.62, 0.45), f(1.95, 0.55)], max(0.02 * s, mw(0.006, 0.002))))
    return m


def mail_coach(cv, x, base, s, d=1, body='#6a1a20', upper='#1a1a1c', wheel='#c8302a', horse_cols=('#5a3018', '#2a1a10', '#7a4a24', '#3a2414'),
               pose='gallop', people=True, sh=0.3):
    """Mail coach and four in side view, travelling toward d. s = coach height (ground to roof)."""
    p = coach_parts(x, base, s, d)
    f = p['f']
    hs = 0.50 * s
    # far horses first (offset up the picture), then the near ones
    for (u, dv, c, far) in ((1.82, 0.10, horse_cols[1], True), (1.12, 0.10, horse_cols[3], True)):
        hx, hb = f(u, dv)
        horse(cv, hx, hb, hs, d=d, col=darken(c, 0.15), pose=pose, tail='stream', flow=0.6, sh=0.15, ol=0.5, eye=False, parts=('far', 'body', 'near'))
    S(cv, line([f(0.62, 0.45), f(2.05, 0.55)], max(0.02 * s, mw(0.008, 0.003))), '#2a1a10', bv=0.003, sh=0.2)
    for (u, c) in ((1.75, horse_cols[0]), (1.05, horse_cols[2])):
        hx, hb = f(u, 0.0)
        horse(cv, hx, hb, hs, d=d, col=c, pose=pose, tail='stream', flow=0.6, sh=sh, ol=0.55)
    S(cv, p['perch'], '#2a1a14', bv=0.004, sh=sh)
    S(cv, p['wheels'], wheel, bv=0.006 * s / 0.2, gl=0.4, sh=sh, ow=mw(0.008, 0.003))
    S(cv, p['boot'], upper, bv=0.012 * s, gl=0.3, sh=sh)
    S(cv, p['lower'], body, bv=0.03 * s, gl=0.45, sh=sh)
    S(cv, p['upper'], upper, bv=0.02 * s, gl=0.4, sh=0.1)
    cv.over('#3a4a5a', p['win'])
    cv.add('#a8c0d8', p['win'] * vmask(f(0, 0.86)[1], f(0, 0.72)[1]) * 0.3)
    S(cv, p['roof'], upper, bv=0.01 * s, gl=0.3, sh=0.1)
    S(cv, p['box'], upper, bv=0.01 * s, gl=0.3, sh=0.2)
    cv.over('#e8c048', ell(f(-0.05, 0.53)[0], f(-0.05, 0.53)[1], 0.05 * s) * 0.9)
    if people:
        for (u, v, coat, hatc) in ((0.52, 0.80, '#2a2a30', '#1c1b20'), (-0.62, 0.80, '#b8202a', '#1c1b20')):
            hx, hy = f(u, v)
            hr = 0.07 * s
            S(cv, rrect(hx - 0.08 * s, hy - 0.22 * s, hx + 0.08 * s, hy, 0.03 * s), coat, bv=0.02 * s, gl=0.3, sh=0.2, ow=mw(0.008, 0.003))
            head2(cv, hx, hy - 0.29 * s, hr, '#e8b896', d, 'tall', hatc)


def tram(cv, x, base, s, d=1, body='#f0c030', trim='#8a2a1e', band_=None, roof='#5a4636', tilt=0.0, L=1.0, pole_to=None, sh=0.3):
    """Electric streetcar in side view. x = centre, base = rail level, s = height rail to roof, L stretches its length.
    tilt = degrees counter-clockwise (climbing to the right). pole_to = (u, v) of the trolley wheel in units of s.
    Returns the screen point of the trolley wheel."""
    f = lambda u, v: rp((x + d * u * s, base - v * s), (x, base), -tilt)
    R_ = lambda u0, v0, u1, v1: poly([f(u0, v0), f(u1, v0), f(u1, v1), f(u0, v1)])
    a, b_ = 0.62 * L, 0.86 * L
    for u in (-0.42 * L, 0.42 * L):
        S(cv, ell(f(u, 0.10)[0], f(u, 0.10)[1], 0.10 * s), '#1e1e22', bv=0.03 * s, gl=0.4, sh=sh)
    S(cv, R_(-0.55 * L, 0.20, 0.55 * L, 0.12), '#2a2a2e', bv=0.01 * s, gl=0.3, sh=sh)
    for sg in (-1, 1):
        S(cv, R_(sg * a, 0.44, sg * b_, 0.18), trim, bv=0.02 * s, gl=0.4, sh=sh)
        S(cv, line([f(sg * b_, 0.44), f(sg * b_, 0.80)], max(0.02 * s, mw(0.008, 0.003))), roof, bv=0.004, sh=0.2)
    S(cv, R_(-a, 0.80, a, 0.18), body, bv=0.03 * s, gl=0.4, sh=sh)
    D(cv, R_(-a, 0.40, a, 0.18), trim, bv=0.01 * s)
    if band_:
        D(cv, R_(-a, 0.76, a, 0.46), band_, bv=0.006 * s)
    nw = max(3, int(round(5 * L)))
    wm = Z()
    for i in range(nw):
        u0 = -a + 0.06 + (2 * a - 0.12) * i / nw
        u1 = u0 + (2 * a - 0.12) / nw - 0.05
        wm = union(wm, R_(u0, 0.72, u1, 0.50))
    cv.over(vgrad('#c8dcec', '#5a6a7a', f(0, 0.72)[1], f(0, 0.50)[1]), wm)
    S(cv, R_(-b_ - 0.02, 0.86, b_ + 0.02, 0.79), roof, bv=0.012 * s, gl=0.35, sh=0.15)
    S(cv, R_(-a + 0.05, 0.93, a - 0.05, 0.86), lighten(roof, 0.1), bv=0.01 * s, gl=0.35, sh=0.1)
    end = pole_to or (0.55, 1.75)
    p0, p1 = f(-0.25, 0.93), f(*end)
    S(cv, R_(-0.34, 0.97, -0.16, 0.93), '#2a2a2a', bv=0.006 * s, sh=0.1)
    S(cv, line([p0, p1], max(0.018 * s, mw(0.008, 0.003))), '#2a2a2e', bv=0.004, gl=0.4, sh=0.25)
    S(cv, ell(p1[0], p1[1], max(0.03 * s, 0.006)), '#b8a060', bv=0.004, gl=0.7, sh=0.1)
    return p1


def spark(cv, x, y, r, col='#ffffff', glow_='#9fd8ff'):
    cv.glow(ell(x, y, r * 0.5), glow_, r * 1.5, 1.0)
    S(cv, star(x, y, r, n=8, inner=0.35, rot=0.2), col, bv=0.0, gl=0.0, sh=0, ol=0.0)
    cv.add('#ffffff', ell(x, y, r * 0.35))


@scene
def hz_tech_sledges():
    cv = FCanvas(84301)
    K.parchment(cv, '#e2d4b0')
    sn = poly([(-0.1, 0.64), (0.3, 0.60), (0.7, 0.62), (1.1, 0.58), (1.1, 1.1), (-0.1, 1.1)], soft=2.0)
    cv.over(vgrad('#ffffff', '#c8d8e8', 0.58, 1.0), sn)
    cv.mul(blur(ell(0.46, 0.74, 0.40, 0.035), 0.012), 0.35)
    wood = '#9a6438'
    hide = '#d8a868'
    oy = -0.08

    def runner(dx, dy):
        return sline([(0.06 + dx, 0.78 + dy + oy), (0.62 + dx, 0.78 + dy + oy), (0.77 + dx, 0.765 + dy + oy), (0.86 + dx, 0.70 + dy + oy),
                      (0.885 + dx, 0.58 + dy + oy), (0.84 + dx, 0.52 + dy + oy)], 0.045)
    S(cv, runner(0.04, -0.05), darken(wood, 0.3), bv=0.012, gl=0.3, sh=0.2)
    for x in (0.14, 0.34, 0.54, 0.70):
        S(cv, rect(x + 0.03, 0.60 + oy, x + 0.055, 0.73 + oy), darken(wood, 0.3), bv=0.006, sh=0.1)
    S(cv, poly([(0.08, 0.585 + oy), (0.80, 0.585 + oy), (0.82, 0.63 + oy), (0.06, 0.63 + oy)]), wood, bv=0.014, gl=0.35, sh=0.3)
    for x in (0.12, 0.32, 0.52, 0.68):
        S(cv, rect(x, 0.625 + oy, x + 0.032, 0.78 + oy), wood, bv=0.008, gl=0.3, sh=0.25)
    S(cv, runner(0.0, 0.0), wood, bv=0.016, gl=0.4, sh=0.35)
    lash = Z()
    for x in (0.136, 0.336, 0.536, 0.696):
        lash = union(lash, rects([(x - 0.016, 0.605 + oy, x + 0.016, 0.645 + oy), (x - 0.016, 0.75 + oy, x + 0.016, 0.79 + oy)]))
    S(cv, lash, hide, bv=0.006, gl=0.3, sh=0.15)
    cv.mul(lines([((x - 0.016, y + oy), (x + 0.016, y + 0.008 + oy)) for x in (0.136, 0.336, 0.536, 0.696) for y in (0.612, 0.626, 0.758, 0.772)],
                 mw(0.005, 0.002)), 0.4)
    S(cv, sline([(0.84, 0.50 + oy), (0.90, 0.56 + oy), (0.94, 0.70 + oy), (1.02, 0.76 + oy)], mw(0.02, 0.008)), hide, bv=0.005, gl=0.3, sh=0.3)
    return fin(cv, 'azure')


def tollhouse(cv, x, base, s, wall='#b0563a', roof='#4a4e58', trim='#f2eee4'):
    """Six-sided toll house: front face and two angled faces, a pyramid roof and a chimney."""
    w = 0.30 * s
    fx0, fx1 = x - w / 2, x + w / 2
    h = 0.55 * s
    S(cv, poly([(fx0 - 0.12 * s, base - 0.04 * s), (fx0, base), (fx0, base - h), (fx0 - 0.12 * s, base - h - 0.04 * s)]), darken(wall, 0.25), bv=0.008 * s, sh=0.3)
    S(cv, poly([(fx1, base), (fx1 + 0.12 * s, base - 0.04 * s), (fx1 + 0.12 * s, base - h - 0.04 * s), (fx1, base - h)]), darken(wall, 0.1), bv=0.008 * s, sh=0.3)
    S(cv, rect(fx0, base - h, fx1, base), wall, bv=0.01 * s, sh=0.3)
    S(cv, poly([(fx0 - 0.15 * s, base - h - 0.03 * s), (fx1 + 0.15 * s, base - h - 0.03 * s), (x, base - h - 0.40 * s)]), roof, bv=0.02 * s, gl=0.35)
    S(cv, rect(x + 0.06 * s, base - h - 0.42 * s, x + 0.11 * s, base - h - 0.18 * s), darken(wall, 0.1), bv=0.006 * s)
    sash(cv, fx0 + 0.04 * s, base - h * 0.78, fx0 + 0.13 * s, base - h * 0.42, glass='#2a3442', frame=trim, bars=(1, 1))
    D(cv, rect(fx1 - 0.13 * s, base - h * 0.75, fx1 - 0.03 * s, base), '#3a2a1e', bv=0.004)


@scene
def hz_tech_turnpike_roads():
    cv = FCanvas(84302)
    K.parchment(cv, '#e4d6b2')
    cv.over(vgrad('#9aa870', '#6a7a48', 0.40, 1.0), poly([(-0.1, 0.46), (1.1, 0.42), (1.1, 1.1), (-0.1, 1.1)], soft=2.0) * 0.7)
    rd = poly([(0.47, 0.42), (0.55, 0.42), (0.92, 1.05), (0.10, 1.05)])
    S(cv, rd, texg(cv, vgrad('#b8b0a0', '#7a7266', 0.42, 1.0), 40, 0.35), bv=0.006, gl=0.1, sh=0.15)
    st = ells([(0.30 + 0.5 * cv.rng.random(), 0.6 + 0.4 * cv.rng.random(), 0.008, 0.005) for _ in range(30)])
    cv.mul(st * rd, 0.35)
    tollhouse(cv, 0.20, 0.64, 0.62)
    for x in (0.38, 0.90):
        S(cv, rect(x - 0.022, 0.46, x + 0.022, 0.76), '#f4f0e6', bv=0.01, gl=0.4, sh=0.35)
        S(cv, ell(x, 0.455, 0.028), '#f4f0e6', bv=0.012, gl=0.5, sh=0.2)
    pole = rect(0.38, 0.555, 0.90, 0.595)
    S(cv, pole, '#f4f0e6', bv=0.012, gl=0.4, sh=0.4)
    st_ = Z()
    for k in range(7):
        x = 0.42 + k * 0.07
        st_ = union(st_, poly([(x, 0.555), (x + 0.035, 0.555), (x + 0.025, 0.595), (x - 0.01, 0.595)]))
    cv.over('#c8302a', st_ * pole)
    return fin(cv, 'azure')


@scene
def hz_tech_streetcars():
    cv = FCanvas(84303)
    field(cv, '#3a5ab0', '#0c1a4e', cy=0.30)
    S(cv, line([(-0.1, 0.15), (1.1, 0.17)], mw(0.012, 0.005)), '#1a1a20', bv=0.002, sh=0.2)
    p1 = tram(cv, 0.40, 1.16, 0.66, d=1, body='#1f5a3a', trim='#14402a', roof='#3a3026', pole_to=(0.53, 1.51))
    D(cv, rect(-0.1, 0.635, 1.1, 0.65), '#d8b048', bv=0.004, gl=0.7)
    spark(cv, p1[0], p1[1] - 0.005, 0.09)
    return fin(cv, 'azure')


@scene
def hz_tech_traffic_control():
    cv = FCanvas(84304)
    field(cv, '#7a96b8', '#26364c', cy=0.35)
    S(cv, rect(0.47, 0.70, 0.53, 1.05), '#1a1a1e', bv=0.012, gl=0.4)
    S(cv, rrect(0.30, 0.07, 0.70, 0.72, 0.03), '#2a2a2e', bv=0.014, gl=0.3, sh=0.45)
    cv.over('#e8c020', sub(rrect(0.30, 0.07, 0.70, 0.72, 0.03), rrect(0.32, 0.09, 0.68, 0.70, 0.025)) * 0.9)
    S(cv, rrect(0.36, 0.10, 0.64, 0.69, 0.04), '#141416', bv=0.016, gl=0.4)
    for (y, col, lit) in ((0.20, '#c8201a', False), (0.395, '#e89a10', False), (0.59, '#2ae060', True)):
        hood = ell(0.5, y, 0.10, 0.10) * band(-1, y - 0.01) * (1 - ell(0.5, y + 0.01, 0.082, 0.082))
        S(cv, hood, '#0e0e10', bv=0.008, gl=0.3, sh=0.3)
        lm = ell(0.5, y, 0.075)
        if lit:
            cv.glow(lm, col, 0.08, 1.0)
            S(cv, lm, lighten(col, 0.2), bv=0.03, gl=0.8, sh=0, ol=0.4)
            cv.add('#ffffff', ell(0.48, y - 0.02, 0.03, 0.02) * 0.6)
        else:
            S(cv, lm, darken(col, 0.62), bv=0.03, gl=0.5, sh=0, ol=0.4)
    return fin(cv, 'azure')


def hs_train(cv, tip, base, s, cars=2.5, body='#f4f6f8', stripe='#1e4aa0', win='#1e2a3a', kind='modern', tilt=0.0, sh=0.35):
    """High-speed train in side view heading right, nose tip at x = tip; base = rail level, s = car height.
    kind 'modern' = long sloping nose, kind 'zero' = the round bullet nose of 1964 with blue lower band."""
    f = lambda u, v: rp((tip + u * s, base - v * s), (tip, base), -tilt)
    Lb = cars * 3.2
    if kind == 'zero':
        top = [(-1.0, 1.0), (-0.70, 0.98), (-0.45, 0.90), (-0.25, 0.76), (-0.11, 0.58), (-0.03, 0.42), (0.0, 0.30), (-0.02, 0.18), (-0.10, 0.10)]
    else:
        top = [(-1.9, 1.0), (-1.4, 0.95), (-0.9, 0.78), (-0.5, 0.56), (-0.2, 0.36), (0.0, 0.22), (-0.04, 0.14), (-0.12, 0.10)]
    pts = [f(-Lb, 1.0)] + [f(u, v) for (u, v) in cr(top, 5)] + [f(-0.2, 0.08), f(-Lb, 0.08)]
    bm = poly(pts)
    S(cv, bm, body, bv=0.12 * s, gl=0.6, sh=sh)
    lowb = bm * poly([f(-Lb - 1, 0.40), f(0.3, 0.40 if kind == 'zero' else 0.30), f(0.3, -0.2), f(-Lb - 1, -0.2)])
    cv.over(stripe, lowb * 0.95)
    if kind != 'zero':
        cv.over(stripe, bm * poly([f(-Lb - 1, 0.52), f(-0.6, 0.52), f(-0.2, 0.42), f(-0.2, 0.46), f(-0.6, 0.58), f(-Lb - 1, 0.58)]))
    ws = poly([f(u, v) for (u, v) in ([(-0.66, 0.96), (-0.45, 0.89), (-0.30, 0.78), (-0.52, 0.79), (-0.70, 0.88)] if kind == 'zero' else
                                      [(-1.30, 0.93), (-0.92, 0.79), (-0.70, 0.66), (-1.05, 0.72), (-1.36, 0.86)])])
    D(cv, ws, win, bv=0.02 * s, gl=0.8)
    wm = Z()
    u = -1.3 if kind == 'zero' else -2.1
    while u > -Lb + 0.3:
        wm = union(wm, poly([f(u, 0.78), f(u - 0.22, 0.78), f(u - 0.22, 0.62), f(u, 0.62)]))
        u -= 0.36
    cv.over(win, wm * bm)
    gm = Z()
    for k in range(1, int(cars) + 1):
        ug = -3.2 * k + (0.8 if kind == 'zero' else 0.0)
        if ug > -Lb:
            gm = union(gm, poly([f(ug, 0.98), f(ug - 0.06, 0.98), f(ug - 0.06, 0.10), f(ug, 0.10)]))
    cv.over('#3a3e46', gm * 0.9)
    if kind == 'zero':
        D(cv, ell(f(-0.035, 0.30)[0], f(-0.035, 0.30)[1], 0.07 * s, 0.075 * s), '#e8eef4', bv=0.03 * s, gl=0.9)
        for v in (0.48,):
            glowdot(cv, f(-0.10, v)[0], f(-0.10, v)[1], 0.03 * s, '#fff6d0', g=2.5)
    else:
        glowdot(cv, f(-0.10, 0.20)[0], f(-0.10, 0.20)[1], 0.03 * s, '#fff6d0', g=2.5)
    D(cv, poly([f(-Lb, 0.10), f(-0.35, 0.10), f(-0.35, 0.02), f(-Lb, 0.02)]), '#2a2c30', bv=0.01 * s)
    return bm


@scene
def hz_tech_high_speed_rail():
    cv = FCanvas(84305)
    field(cv, '#f0f4f8', '#98acc4', cx=0.7, cy=0.45)
    sp = Z()
    for (y, x0, x1) in ((0.16, 0.02, 0.56), (0.25, 0.10, 0.46), (0.33, 0.02, 0.30), (0.84, 0.02, 0.40), (0.91, 0.12, 0.34)):
        sp = union(sp, line([(x0, y), (x1, y)], mw(0.016, 0.006)))
    cv.over('#ffffff', rot(sp, 10, 0.5, 0.5) * 0.9)
    hs_train(cv, 0.93, 0.74, 0.40, cars=1.0, kind='modern', tilt=10)
    return fin(cv, 'azure')


@scene
def hz_tech_electric_vehicles():
    cv = FCanvas(84306)
    field(cv, '#3a3e44', '#121416', cy=0.45)
    cv.mul(blur(ell(0.66, 0.86, 0.30, 0.03), 0.012), 0.5)
    car = spoly([(0.38, 0.80), (0.38, 0.68), (0.46, 0.60), (0.56, 0.48), (0.72, 0.47), (0.84, 0.58), (0.94, 0.62), (0.95, 0.80)])
    S(cv, car, '#f2f4f6', bv=0.04, gl=0.6, sh=0.4)
    D(cv, spoly([(0.50, 0.60), (0.58, 0.51), (0.71, 0.505), (0.80, 0.60)]), '#2a3a5a', bv=0.012, gl=0.8)
    cv.over('#f2f4f6', rect(0.64, 0.50, 0.66, 0.61))
    for x in (0.48, 0.84):
        S(cv, ell(x, 0.80, 0.06), '#141416', bv=0.02, gl=0.4, sh=0.3)
        D(cv, ell(x, 0.80, 0.03), '#9aa2ac', bv=0.01, gl=0.6)
    D(cv, ell(0.405, 0.66, 0.018), '#2ad070', bv=0.006, gl=0.6)
    bolt = [(0.405, 0.66), (0.30, 0.58), (0.20, 0.46), (0.34, 0.44), (0.20, 0.28), (0.30, 0.18)]
    cm = line(bolt, mw(0.04, 0.016), round_caps=True)
    cv.glow(cm, '#3aff8a', 0.03, 0.6)
    S(cv, cm, '#2ad070', bv=0.012, gl=0.6, sh=0.35)
    plug = rot(rrect(0.24, 0.07, 0.36, 0.19, 0.02), -18, 0.30, 0.13)
    S(cv, plug, '#e8ecf0', bv=0.02, gl=0.6, sh=0.4)
    D(cv, rot(rects([(0.27, 0.05, 0.285, 0.08), (0.315, 0.05, 0.33, 0.08)]), -18, 0.30, 0.13), '#c8ccd2', bv=0.004)
    return fin(cv, 'azure')


def rover(cv, x, base, s, d=1, body='#f2f4f6', foil='#d8a838', glass='#1a2230', hatch=True, sh=0.35):
    """Pressurized rover in side view (front toward d): boxy cabin, dark windscreen, round docking hatch at the rear,
    gold foil, six mesh wheels (three on the near side). s = height ground to roof."""
    f = lambda u, v: (x + d * u * s, base - v * s)
    R_ = lambda u0, v0, u1, v1: poly([f(u0, v0), f(u1, v0), f(u1, v1), f(u0, v1)])
    for u in (-0.62, 0.0, 0.62):
        S(cv, ell(f(u + 0.06, 0.30)[0], f(u + 0.06, 0.30)[1], 0.24 * s), '#3a3c40', bv=0.04 * s, gl=0.2, sh=0.2)
    cab = poly(cr([f(-1.0, 0.42), f(-1.0, 0.96), f(-0.92, 1.0), f(0.62, 1.0), f(0.86, 0.90), f(1.0, 0.66), f(1.0, 0.42)], 3, True))
    S(cv, cab, body, bv=0.08 * s, gl=0.55, sh=sh)
    D(cv, R_(-1.0, 0.50, 1.0, 0.42), foil, bv=0.02 * s, gl=0.8)
    ws = poly([f(0.66, 0.96), f(0.86, 0.88), f(0.97, 0.68), f(0.70, 0.68)])
    D(cv, ws, glass, bv=0.03 * s, gl=0.9)
    cv.add('#8ab0d8', poly([f(0.70, 0.93), f(0.78, 0.92), f(0.72, 0.72), f(0.70, 0.72)]) * 0.3)
    D(cv, R_(-0.70, 1.06, 0.30, 1.0), foil, bv=0.02 * s, gl=0.8)
    if hatch:
        hx, hy = f(-0.74, 0.70)
        D(cv, ring(hx, hy, 0.16 * s, 0.16 * s, 0.06 * s), '#9aa2ac', bv=0.02 * s, gl=0.6)
        D(cv, ell(hx, hy, 0.12 * s), '#c8ced6', bv=0.03 * s, depth=-1, gl=0.4)
    sash(cv, f(-0.30, 0.86)[0] if d > 0 else f(0.0, 0.86)[0], f(0, 0.86)[1], f(0.0, 0.70)[0] if d > 0 else f(-0.30, 0.70)[0], f(0, 0.70)[1],
         glass=glass, frame=body, bars=(0, 0))
    for u in (-0.62, 0.0, 0.62):
        wx, wy = f(u, 0.26)
        S(cv, ell(wx, wy, 0.26 * s), '#5a5e66', bv=0.05 * s, gl=0.3, sh=sh)
        mesh = np.clip(((np.sin((XN - wx) / s * 60) > 0.6) | (np.sin((YN - wy) / s * 60) > 0.6)) * 1.0, 0, 1)
        cv.mul(mesh * ell(wx, wy, 0.22 * s), 0.35)
        D(cv, ell(wx, wy, 0.08 * s), '#c8ced6', bv=0.02 * s, gl=0.7)


@scene
def hz_tech_pressurized_rovers():
    cv = FCanvas(84307)
    K.surface(cv, 'moon', 0.66)
    cv.mul(blur(poly([(0.12, 0.80), (0.90, 0.80), (0.98, 0.86), (0.18, 0.88)]), 0.01), 0.6)
    rover(cv, 0.52, 0.80, 0.42, d=1)
    return fin(cv, 'azure')


# ---- CW buildings
@scene
def hz_sledge_maker():
    cv = FCanvas(84311)
    cv.fill(texg(cv, rgrad(0.5, 0.35, 0.9, '#c09060', '#4a3020'), 12, 0.25))
    for x in np.arange(-0.05, 1.1, 0.12):
        cv.mul(line([(x, 0.0), (0.5 + (x - 0.5) * 0.4, -0.3)], mw(0.02, 0.008)), 0.15)
    D(cv, rect(-0.1, 0.72, 1.1, 1.1), texg(cv, vgrad('#9a7448', '#5a4028', 0.72, 1.0), 20, 0.2), bv=0.003)
    cv.add('#ffb060', radial(0.0, 1.0, 0.7) * 0.18)
    S(cv, rrect(0.05, 0.58, 0.95, 0.68, 0.04), grain_field(cv, '#7a5232', 80, k=0.2), bv=0.03, gl=0.3, sh=0.45)
    for x in (0.14, 0.86):
        S(cv, rect(x - 0.04, 0.66, x + 0.04, 0.86), '#5a3a22', bv=0.012, sh=0.3)
    wood = '#d09a58'
    S(cv, sline([(0.08, 0.50), (0.70, 0.50), (0.82, 0.46), (0.89, 0.36), (0.87, 0.28)], 0.042), darken(wood, 0.12), bv=0.014, gl=0.35, sh=0.35)
    S(cv, sline([(0.05, 0.585), (0.66, 0.585), (0.79, 0.555), (0.88, 0.46), (0.87, 0.38)], 0.046), wood, bv=0.016, gl=0.45, sh=0.4)
    for (x0, x1) in ((0.22, 0.30), (0.44, 0.52)):
        S(cv, poly([(x0, 0.47), (x1, 0.47), (x1 - 0.05, 0.60), (x0 - 0.05, 0.60)]), lighten(wood, 0.08), bv=0.01, gl=0.35, sh=0.35)
    hide = '#e0b070'
    S(cv, rects([(0.235, 0.565, 0.275, 0.60)]), hide, bv=0.004, sh=0.1)
    for (cx, cy, r) in ((0.24, 0.86, 0.10), (0.46, 0.89, 0.075)):
        S(cv, ell(cx, cy, r, r * 0.55), hide, bv=0.025, gl=0.35, sh=0.4)
        cv.mul(union(ring(cx, cy, r * 0.72, r * 0.38, mw(0.01, 0.004)), ring(cx, cy, r * 0.42, r * 0.2, mw(0.01, 0.004))), 0.4)
    S(cv, line([(0.64, 0.92), (0.84, 0.85)], 0.022), '#f4ecd8', bv=0.008, gl=0.5, sh=0.35)
    S(cv, ell(0.63, 0.925, 0.02), '#f4ecd8', bv=0.008, gl=0.5)
    return fin(cv, 'bronze')


def colossus_statue(cv, x, base, H, d=1, stone='#f0ead8', sledge='#8a5a30', rope='#a8844a', ropes=True):
    """Seated alabaster colossus lashed to a wooden sledge (side view, facing d). H = statue height."""
    f = lambda u, v: (x + d * u * H, base - v * H)
    R_ = lambda u0, v0, u1, v1: poly([f(u0, v0), f(u1, v0), f(u1, v1), f(u0, v1)])
    run = poly([f(-0.50, 0.0), f(0.52, 0.0), f(0.60, 0.05), f(0.64, 0.13), f(0.58, 0.11), f(0.52, 0.065), f(-0.50, 0.065)])
    S(cv, run, sledge, bv=0.02 * H, gl=0.35, sh=0.4)
    S(cv, R_(-0.46, 0.11, 0.50, 0.065), darken(sledge, 0.15), bv=0.01 * H, gl=0.3, sh=0.2)
    S(cv, R_(-0.40, 0.17, 0.44, 0.11), darken(stone, 0.06), bv=0.012 * H, gl=0.3, sh=0.3)
    throne = R_(-0.36, 0.50, -0.02, 0.17)
    S(cv, throne, darken(stone, 0.08), bv=0.03 * H, gl=0.3, sh=0.35)
    fig_ = union(R_(0.20, 0.47, 0.34, 0.17), R_(0.22, 0.19, 0.40, 0.17), R_(-0.12, 0.56, 0.36, 0.44),
                 poly([f(-0.16, 0.52), f(0.10, 0.52), f(0.09, 0.84), f(0.04, 0.90), f(-0.13, 0.90), f(-0.18, 0.84)]))
    S(cv, fig_, stone, bv=0.045 * H, gl=0.35, sh=0.45)
    wig = poly(cr([f(-0.12, 0.84), f(-0.12, 0.97), f(-0.05, 1.01), f(0.05, 0.99), f(0.07, 0.93), f(0.01, 0.89), f(-0.02, 0.81), f(-0.08, 0.79)], 4, True))
    S(cv, wig, darken(stone, 0.04), bv=0.03 * H, gl=0.3, sh=0.3)
    face = ell(f(0.045, 0.925)[0], f(0.045, 0.925)[1], 0.045 * H, 0.058 * H)
    S(cv, face, stone, bv=0.025 * H, gl=0.35, sh=0.2)
    D(cv, union(R_(0.0, 0.62, 0.32, 0.56), ell(f(0.32, 0.59)[0], f(0.32, 0.59)[1], 0.035 * H)), darken(stone, 0.05), bv=0.02 * H)
    cv.mul(ell(f(0.072, 0.935)[0], f(0.072, 0.935)[1], 0.01 * H, 0.007 * H), 0.6)
    if ropes:
        rm = lines([(f(-0.44, 0.09), f(-0.16, 0.86)), (f(-0.20, 0.09), f(0.12, 0.66)), (f(0.16, 0.09), f(0.30, 0.56)), (f(0.44, 0.09), f(0.36, 0.52))],
                   max(0.012 * H, mw(0.009, 0.003)))
        S(cv, rm, rope, bv=0.003, gl=0.3, sh=0.2)
    return f


@wonder
def hz_colossus_of_djehutihotep():
    cv = FCanvas(84312)
    if ICON:
        K.sky(cv, 'noon', horizon=0.74, clouds=0.15)
        cv.over(vgrad('#3a8ad0', '#bfe0f0', 0.0, 0.74), band(-0.1, 0.74) * 0.6)
        K.land(cv, '#d8b060', 0.74, haze_col='#f0e0b0', haze=0.4)
        cv.mul(blur(ell(0.50, 0.86, 0.38, 0.03), 0.012), 0.45)
        f = colossus_statue(cv, 0.44, 0.86, 0.66, d=1)
        rp_ = f(0.60, 0.10)
        S(cv, lines([(rp_, (1.05, 0.84)), (rp_, (1.05, 0.90)), (rp_, (1.05, 0.78))], mw(0.012, 0.004)), '#a8844a', bv=0.003, sh=0.25)
        return fin(cv, 'gold', 'gold')
    _colossus_splash(cv)
    return fin(cv, 'gold', 'gold')


def _colossus_splash(cv):
    rng = cv.rng
    cv.fill(vgrad('#2a7ac8', '#c4e2f2', 0.0, 0.58))
    cv.over('#3a7ab8', band(0.555, 0.585) * 0.8)
    for x in np.arange(XMIN, XMAX, 0.07):
        if rng.random() < 0.55:
            K.tree(cv, x, 0.575, 0.07 + 0.03 * rng.random(), kind='palm', leaf='#3f7a3a')
    ground = band(0.58, 1.1)
    cv.over(texg(cv, vgrad('#e2c07a', '#b08440', 0.58, 1.0), 25, 0.15), ground)
    cv.over('#f0dca0', np.clip(1 - np.abs(YN - 0.585) / 0.03, 0, 1) * 0.6)
    # the crowd waiting ahead with palm branches
    for i in range(14):
        x = 1.0 + i * 0.018 + rng.random() * 0.01
        base = 0.66 + (i % 3) * 0.012
        person(cv, x, base, 0.075, '#f2ece0', '#9a6440', -1, arm=150 if i % 2 else 10, sh=0.15, ol=0.4)
        if i % 2:
            cv.over('#3f8a3a', ellp(x - 0.012, base - 0.085, 0.006, 0.025, 15))
    # the four double rows of haulers
    sx, sy = 0.40, 0.765
    for row, (yr, s) in enumerate(((0.665, 0.075), (0.725, 0.088), (0.805, 0.102), (0.90, 0.118))):
        ry_ = yr - s * 0.52
        S(cv, line([(sx, sy), (0.50, ry_), (0.98, ry_ - 0.006)], 0.004), '#8a6a3a', bv=0.001, sh=0.15)
        n = 9
        for i in range(n):
            x = 0.53 + i * 0.05
            for k, dy in enumerate((-0.010, 0.0)):
                person(cv, x + k * 0.014, yr + dy, s, '#f4efe2', '#9a6440' if (i + k) % 2 else '#8a5434', 1, arm=(100, 40), arm2=(120, 30),
                       stride=0.2, lean=0.45, robe=0.30, robec='#f6f2e6', sh=0.2, ol=0.45)
    # the colossus on its sledge, the man clapping on its knees and the man pouring water before the runners
    cv.mul(blur(ell(0.12, 0.81, 0.32, 0.025), 0.01), 0.45)
    f = colossus_statue(cv, 0.10, 0.80, 0.60, d=1)
    kx, ky = f(0.22, 0.56)
    person(cv, kx, ky, 0.11, '#f4efe2', '#9a6440', -1, arm=(150, 40), arm2=(140, 60), robe=0.3, robec='#f6f2e6', sh=0.2)
    hand, m, hh = person(cv, 0.47, 0.83, 0.13, '#f4efe2', '#8a5434', -1, arm=(80, 20), arm2=40, lean=0.3, robe=0.3, robec='#f6f2e6')
    S(cv, union(ell(0.435, 0.735, 0.022, 0.028), rect(0.425, 0.70, 0.445, 0.715)), '#b0603a', bv=0.008, gl=0.3, sh=0.2)
    cv.over('#cfe8f4', sline([(0.42, 0.73), (0.40, 0.76), (0.395, 0.80)], 0.006) * 0.8)
    cv.over('#a8844a', blur(ell(0.38, 0.81, 0.04, 0.008), 0.004) * 0.6)


@scene
def hz_stagecoach_office():
    cv = FCanvas(84313)
    brick_fill(cv, rect(-0.1, -0.1, 1.1, 1.1), '#8a3a2a', mortar='#c8b090', bh=0.035, bw=0.08, k=0.35, bv=0.0, sh=0, ol=0)
    am = union(rect(0.28, 0.58, 0.72, 1.0), ell(0.5, 0.58, 0.22, 0.14))
    S(cv, am, vgrad('#1a120c', '#3a2a1e', 0.44, 1.0), bv=0.012, depth=-1, gl=0.1, sh=0)
    cv.add('#e8d4a8', blur(rect(0.42, 0.66, 0.58, 0.98), 0.03) * 0.25)
    vm = sub(union(ell(0.5, 0.58, 0.27, 0.19), rect(0.23, 0.58, 0.77, 1.0)), am)
    S(cv, vm * band(-1, 0.68), '#d8c8a8', bv=0.012, gl=0.3, sh=0.3)
    S(cv, rect(0.12, 0.10, 0.88, 0.40), '#e0b040', bv=0.014, gl=0.6, sh=0.45)
    S(cv, rect(0.15, 0.13, 0.85, 0.37), vgrad('#7a1e24', '#4a0e14', 0.13, 0.37), bv=0.008, depth=-1, gl=0.2, sh=0)
    cm = coach_mask(0.32, 0.33, 0.17, d=1, horses=True)
    S(cv, cm * rect(0.15, 0.13, 0.85, 0.37), '#f0c450', bv=0.006, gl=0.6, sh=0.2, ol=0.3)
    for x in (0.20, 0.80):
        S(cv, rect(x - 0.008, 0.04, x + 0.008, 0.11), '#2a2a2a', bv=0.003, sh=0.2)
    hm = union(line([(0.80, 0.46), (0.93, 0.92)], 0.026), poly([(0.905, 0.84), (0.955, 0.84), (0.97, 0.97), (0.89, 0.97)]))
    S(cv, hm, '#e0b448', bv=0.01, gl=0.8, sh=0.4)
    S(cv, ell(0.80, 0.45, 0.018), '#2a2a2a', bv=0.006, gl=0.5, sh=0.2)
    return fin(cv, 'bronze')


@scene
def hz_horse_omnibus_depot():
    cv = FCanvas(84314)
    brick_fill(cv, rect(-0.1, -0.1, 1.1, 0.70), '#9a5a3a', mortar='#c8b496', bh=0.035, bw=0.08, k=0.3, bv=0.0, sh=0, ol=0)
    S(cv, union(rect(0.30, 0.14, 0.94, 0.70), ell(0.62, 0.14, 0.32, 0.08)), '#2a1e16', bv=0.01, depth=-1, gl=0.05, sh=0)
    D(cv, rect(-0.1, 0.70, 1.1, 1.1), texg(cv, vgrad('#8a8478', '#5a554c', 0.7, 1.0), 40, 0.3), bv=0.003)
    yel, grn = '#f2c42a', '#1e4a2e'
    cv.mul(blur(ell(0.56, 0.84, 0.40, 0.025), 0.01), 0.5)
    hf = horse(cv, 0.17, 0.86, 0.17, d=-1, col='#7a3a18', pose='tap', tail='hang', sh=0.15, ol=0.5, eye=False)
    horse(cv, 0.12, 0.88, 0.18, d=-1, col='#a85224', pose='tap', tail='hang', sh=0.3, ol=0.55)
    S(cv, line([(0.24, 0.74), (0.32, 0.70)], 0.012), '#2a1a10', bv=0.003, sh=0.2)
    S(cv, wheel_m(0.82, 0.76, 0.11, 12), '#c8302a', bv=0.006, gl=0.4, sh=0.35)
    S(cv, wheel_m(0.38, 0.78, 0.085, 10), '#c8302a', bv=0.006, gl=0.4, sh=0.35)
    bm = rect(0.30, 0.40, 0.92, 0.70)
    S(cv, bm, yel, bv=0.016, gl=0.45, sh=0.4)
    D(cv, rect(0.30, 0.60, 0.92, 0.70), grn, bv=0.008)
    wm = Z()
    for i in range(5):
        x = 0.34 + i * 0.105
        wm = union(wm, rect(x, 0.45, x + 0.08, 0.56))
    cv.over(vgrad('#a8c0d0', '#3a4a5a', 0.45, 0.56), wm)
    D(cv, rect(0.30, 0.38, 0.92, 0.41), grn, bv=0.006)
    D(cv, rect(0.33, 0.405, 0.89, 0.44), '#f2ead6', bv=0.004)
    cv.over('#3a2a1a', ui_bars_m(0.36, 0.41, 0.86, 0.435, cv.rng) * 0.7)
    S(cv, rect(0.36, 0.33, 0.88, 0.38), '#6a4a2a', bv=0.006, sh=0.2)
    for i, x in enumerate((0.40, 0.48, 0.56, 0.64, 0.72, 0.80)):
        S(cv, rrect(x - 0.022, 0.27, x + 0.022, 0.335, 0.008), ['#2a2a3a', '#6a2a2a', '#2a4a3a', '#3a3a3a', '#5a3a5a', '#2a2a2a'][i], bv=0.006, sh=0.2)
        head2(cv, x, 0.24, 0.022, '#e8b896', -1, 'tall' if i % 2 == 0 else 'hood', '#1c1b20' if i % 2 == 0 else '#e0d0b0')
    S(cv, poly([(0.92, 0.44), (0.97, 0.44), (0.99, 0.72), (0.92, 0.72)]), grn, bv=0.008, sh=0.3)
    return fin(cv, 'bronze')


def ui_bars_m(x0, y0, x1, y1, rng, rows=1):
    m = Z()
    hh = (y1 - y0) / rows
    for r_ in range(rows):
        y = y0 + hh * (r_ + 0.5)
        x = x0
        while x < x1:
            w_ = 0.015 + 0.04 * rng.random()
            m = union(m, rect(x, y - hh * 0.22, min(x + w_, x1), y + hh * 0.22))
            x += w_ + 0.012
    return m


def welsh_hills(cv, layers, rng):
    for (y, col, amp, sc) in layers:
        prof = y + (noise(rng, sc, 3)[0, :] - 0.5) * amp * 2
        m = ndi.gaussian_filter((YN >= prof[None, :]).astype(np.float32), 1.0)
        n = noise(rng, 12, 3)
        g = vgrad(lighten(col, 0.12), darken(col, 0.25), y - amp, y + 0.4)
        g = g * (0.85 + 0.3 * n[..., None])
        cv.over(np.clip(g, 0, 1), m)
        crag = np.clip((noise(rng, 18, 2) - 0.62) * 4, 0, 1) * m * np.clip(1 - (YN - y) / 0.3, 0, 1)
        cv.over('#8a8a86', crag * 0.7)


def milestone(cv, x, base, s):
    m = union(rect(x - 0.4 * s, base - 0.8 * s, x + 0.4 * s, base), ell(x, base - 0.8 * s, 0.4 * s, 0.3 * s))
    S(cv, m, '#f4f2ec', bv=0.15 * s, gl=0.4, sh=0.4)
    cv.mul(lines([((x - 0.25 * s, base - 0.6 * s), (x + 0.25 * s, base - 0.6 * s)), ((x - 0.25 * s, base - 0.42 * s), (x + 0.15 * s, base - 0.42 * s))],
                 max(0.003, 0.05 * s)), 0.3)


@wonder
def hz_holyhead_road():
    cv = FCanvas(84315)
    rng = cv.rng
    if ICON:
        K.sky(cv, 'day', horizon=0.60, clouds=0.3)
        welsh_hills(cv, [(0.30, '#6a8a6a', 0.10, 3), (0.42, '#4f7a4a', 0.08, 4), (0.56, '#5f8f4a', 0.06, 5)], rng)
        rd = poly(cr([(0.30, 1.05), (0.52, 0.84), (0.66, 0.74), (0.58, 0.66), (0.50, 0.60), (0.54, 0.56), (0.56, 0.56), (0.55, 0.60), (0.64, 0.66),
                      (0.76, 0.75), (0.68, 0.86), (0.62, 1.05)], 4), soft=1.0)
        S(cv, rd, texg(cv, full3('#8a8c90'), 30, 0.25), bv=0.008, gl=0.2, sh=0.25)
        S(cv, poly([(0.58, 1.05), (0.70, 0.86), (0.78, 0.75), (0.80, 0.77), (0.72, 0.88), (0.66, 1.05)]), '#6a6c70', bv=0.006, sh=0.2)
        milestone(cv, 0.28, 0.86, 0.14)
        return fin(cv, 'gold', 'gold')
    cv.fill(vgrad('#7aa0c8', '#e8eef0', 0.0, 0.50))
    n = noise(rng, 4, 3)
    cv.over('#ffffff', np.clip((n - 0.5) * 2.2, 0, 1) * 0.4 * np.clip(1.1 - YN / 0.5, 0, 1))
    welsh_hills(cv, [(0.26, '#8a9c86', 0.08, 3), (0.34, '#6a8a64', 0.07, 4)], rng)
    cv.over('#5a88b0', poly([(0.70, 0.47), (XMAX + 0.05, 0.45), (XMAX + 0.05, 0.56), (0.70, 0.56)], soft=1.5))
    cv.over('#7a9a78', poly([(1.08, 0.455), (XMAX + 0.05, 0.44), (XMAX + 0.05, 0.47), (1.08, 0.47)], soft=1.5))
    for x in (0.94, 1.08):
        cv.over('#9a9a96', union(rect(x - 0.008, 0.40, x + 0.008, 0.49), rect(x - 0.012, 0.395, x + 0.012, 0.405)))
    ch = union(line(sag(0.84, 0.46, 0.94, 0.40, 0.0), 0.003), line(sag(0.94, 0.40, 1.08, 0.40, 0.04), 0.003), line(sag(1.08, 0.40, 1.16, 0.455, 0.0), 0.003))
    cv.over('#4a4a4a', ch * 0.9)
    cv.over('#7a7a78', line([(0.84, 0.462), (1.16, 0.462)], 0.003))
    hill = poly([(XMIN - 0.05, 0.40), (0.2, 0.42), (0.6, 0.50), (0.85, 0.58), (XMAX + 0.05, 0.62), (XMAX + 0.05, 1.1), (XMIN - 0.05, 1.1)], soft=1.5)
    cv.over(texg(cv, vgrad('#6a9a52', '#3a6a32', 0.42, 1.0), 14, 0.25), hill)
    valley = poly([(0.50, 1.1), (0.80, 0.70), (XMAX + 0.05, 0.66), (XMAX + 0.05, 1.1)], soft=2.0)
    cv.over(texg(cv, vgrad('#4a7a3e', '#2a4a24', 0.66, 1.0), 14, 0.2), valley)
    wall_top = lambda x: 0.62 + (x - XMIN) * 0.08
    wm = poly([(XMIN - 0.05, wall_top(XMIN - 0.05)), (XMAX + 0.05, wall_top(XMAX + 0.05)), (XMAX + 0.05, wall_top(XMAX + 0.05) + 0.22),
               (XMIN - 0.05, wall_top(XMIN - 0.05) + 0.14)])
    S(cv, wm, tex(cv, '#8a8a84', 30, 0.3), bv=0.008, gl=0.2, sh=0.4)
    courses(cv, wm, '#8a8a84', ch=0.025, k=0.25, cw=0.06)
    rd = poly([(XMIN - 0.05, wall_top(XMIN - 0.05) - 0.06), (XMAX + 0.05, wall_top(XMAX + 0.05) - 0.06), (XMAX + 0.05, wall_top(XMAX + 0.05) + 0.004),
               (XMIN - 0.05, wall_top(XMIN - 0.05) + 0.004)])
    cv.over(texg(cv, full3('#a8a49a'), 30, 0.2), rd)
    pm = Z()
    for x in np.arange(XMIN, XMAX, 0.05):
        pm = union(pm, rect(x, wall_top(x) - 0.012, x + 0.03, wall_top(x) + 0.004))
    S(cv, pm, '#9a9a94', bv=0.004, sh=0.25)
    tollhouse(cv, -0.12, wall_top(-0.12) - 0.05, 0.30)
    milestone(cv, 0.05, wall_top(0.05) - 0.045, 0.075)
    mail_coach(cv, 0.62, wall_top(0.62) - 0.03, 0.20, d=-1, pose='gallop')
    return fin(cv, 'gold', 'gold')


@scene
def hz_interurban_railway():
    cv = FCanvas(84316)
    K.sky(cv, 'day', horizon=0.62, clouds=0.3)
    K.hills(cv, 0.58, '#7aa860', 0.03)
    K.land(cv, '#6aa04a', 0.66, haze_col='#cfe6f0', haze=0.3)
    for y in (0.74, 0.84, 0.95):
        cv.over('#c8b860', band(y, y + 0.025) * 0.4)
    S(cv, poly([(-0.1, 0.70), (1.1, 0.70), (1.1, 0.78), (-0.1, 0.78)]), '#8a7a5a', bv=0.006, gl=0.1, sh=0.2)
    S(cv, rect(-0.1, 0.735, 1.1, 0.745), '#4a4440', bv=0.003, gl=0.5, sh=0.1)
    for x in (0.06, 0.94):
        S(cv, rect(x - 0.01, 0.20, x + 0.01, 0.74), '#6a4a2a', bv=0.004, sh=0.3)
        S(cv, rects([(x - 0.01 * (1 if x < 0.5 else -1), 0.21, x + 0.10 * (1 if x < 0.5 else -1), 0.225)]), '#6a4a2a', bv=0.003, sh=0.2)
    S(cv, line([(-0.1, 0.23), (1.1, 0.23)], mw(0.008, 0.003)), '#1a1a1e', bv=0.002, sh=0.2)
    tram(cv, 0.50, 0.74, 0.26, d=1, body='#c8302a', trim='#8a1e18', band_='#f2e2c0', roof='#5a2a1e', L=1.65, pole_to=(0.35, 1.97))
    return fin(cv, 'steel')


def brick_row(cv, x0, x1, base, top, col, rng, slope=0.0, step=0.12):
    """Row of brick houses stepping up a slope: each house is a narrow brick front with windows and a cornice."""
    x = x0
    while x < x1:
        w = step * (0.8 + 0.4 * rng.random())
        b_ = base - slope * (x - x0)
        t = top - slope * (x - x0) - 0.03 * rng.random()
        c = mix(col, '#6a2a1e', 0.3 * rng.random())
        S(cv, rect(x, t, x + w - 0.004, b_ + 0.05), tex(cv, c, 30, 0.15), bv=0.008, gl=0.2, sh=0.35)
        D(cv, rect(x - 0.004, t - 0.012, x + w, t + 0.004), '#e8dcc4', bv=0.003)
        for yy in np.arange(t + 0.03, b_ - 0.02, 0.07):
            for xx in (x + w * 0.22, x + w * 0.60):
                sash(cv, xx, yy, xx + w * 0.18, yy + 0.04, glass='#2a3442', frame='#efe6d2', bars=(0, 1))
        x += w


@wonder
def hz_richmond_union_passenger_railway():
    cv = FCanvas(84317)
    rng = cv.rng
    slope = 0.42
    if ICON:
        K.sky(cv, 'day', horizon=0.9, clouds=0.25)
        brick_row(cv, 0.0, 1.1, 0.80, 0.42, '#b0503a', rng, slope=slope, step=0.2)
        st = poly([(-0.1, 0.92 + 0.1 * slope), (1.1, 0.92 - 1.1 * slope + 0.06), (1.1, 1.1), (-0.1, 1.1)])
        cv.over(texg(cv, full3('#9a5040'), 40, 0.2), st)
        p1 = tram(cv, 0.46, 0.92 - 0.46 * slope + 0.02, 0.26, d=1, body='#f2c42a', trim='#8a2a1e', roof='#5a3a26', tilt=math.degrees(math.atan(slope)),
                  L=1.0, pole_to=(0.45, 1.90))
        ws = -0.37
        S(cv, line([(-0.1, p1[1] + (-0.1 - p1[0]) * ws), (1.1, p1[1] + (1.1 - p1[0]) * ws)], mw(0.01, 0.004)), '#1a1a1e', bv=0.002, sh=0.2)
        spark(cv, p1[0], p1[1], 0.035)
        return fin(cv, 'gold', 'gold')
    cv.fill(vgrad('#4a8ad8', '#d2e6f4', 0.0, 0.5))
    slope = 0.22
    yb = lambda x: 0.86 - (x - XMIN) * slope
    brick_row(cv, XMIN, XMAX, yb(XMIN) - 0.12, yb(XMIN) - 0.38, '#a84a34', rng, slope=slope, step=0.15)
    st = poly([(XMIN - 0.05, yb(XMIN - 0.05) - 0.06), (XMAX + 0.05, yb(XMAX + 0.05) - 0.06), (XMAX + 0.05, 1.1), (XMIN - 0.05, 1.1)])
    cv.over(texg(cv, full3('#9a4e3e'), 50, 0.2), st)
    bm = Z()
    for x in np.arange(XMIN, XMAX, 0.035):
        bm = union(bm, line([(x, yb(x) - 0.06), (x + 0.1, 1.1)], 0.002))
    cv.mul(bm * st, 0.15)
    sw = poly([(XMIN - 0.05, yb(XMIN - 0.05) - 0.08), (XMAX + 0.05, yb(XMAX + 0.05) - 0.08), (XMAX + 0.05, yb(XMAX + 0.05) - 0.055), (XMIN - 0.05, yb(XMIN - 0.05) - 0.055)])
    cv.over('#c8bca8', sw)
    tx = 0.50
    tb = yb(tx) - 0.01
    tilt = math.degrees(math.atan(slope))
    cx_, cy_ = rp((tx + 0.55 * 0.20, tb - 2.55 * 0.20), (tx, tb), -tilt)
    wy = lambda x: cy_ - (x - cx_) * slope
    for x in np.arange(XMIN + 0.05, XMAX, 0.42):
        S(cv, line([(x, yb(x) - 0.08), (x, wy(x) - 0.02)], 0.008), '#4a3a2a', bv=0.003, sh=0.25)
        S(cv, line([(x, wy(x)), (x + 0.04, wy(x) - 0.004)], 0.005), '#4a3a2a', bv=0.002, sh=0.2)
    wire = line([(XMIN - 0.05, wy(XMIN - 0.05)), (XMAX + 0.05, wy(XMAX + 0.05))], 0.003)
    S(cv, wire, '#1a1a1e', bv=0.001, sh=0.15)
    # the horse car waiting, outmoded, at the foot of the hill
    hb = yb(-0.12) + 0.03
    horse(cv, -0.20, hb, 0.10, d=1, col='#6a4a2a', pose='stand', tail='hang', sh=0.2, ol=0.5)
    S(cv, rect(-0.14, hb - 0.16, 0.02, hb - 0.03), '#3a5a3a', bv=0.006, gl=0.3, sh=0.3)
    cv.over('#c8d8e0', rects([(-0.13 + 0.04 * k, hb - 0.14, -0.10 + 0.04 * k, hb - 0.10) for k in range(4)]))
    for x in (-0.11, 0.0):
        S(cv, wheel_m(x, hb - 0.025, 0.028, 8), '#8a2a1e', bv=0.003, sh=0.2)
    p1 = tram(cv, tx, tb, 0.20, d=1, body='#f2c42a', trim='#8a2a1e', roof='#5a3a26', tilt=tilt, L=1.0, pole_to=(0.55, 2.55))
    spark(cv, p1[0], p1[1], 0.025)
    sk = '#e8b896'
    for (x, dy, kind, c) in ((0.10, 0.07, 'g', '#2a2a30'), (0.18, 0.08, 'l', '#6a3a5a'), (0.82, 0.08, 'g', '#3a3226'), (0.90, 0.075, 'l', '#2a4a6a'),
                             (1.06, 0.08, 'g', '#4a3a2a'), (-0.02, 0.075, 'l', '#7a5a3a')):
        b_ = yb(x) - 0.06 - dy + 0.075
        if kind == 'g':
            gent(cv, x, b_, 0.14, c, sk, -1 if x > 0.5 else 1, hat='bowler', hatc='#2a2420')
        else:
            hh = lady(cv, x, b_, 0.14, c, sk, 1 if x < 0.5 else -1, hat='hood', hatc='#e8dcc0', wide=0.9)
    gent(cv, 0.36, 1.02, 0.30, '#3a3a44', sk, 1, hat='tall', arm=20)
    lady(cv, 0.68, 1.02, 0.30, '#8a3a4a', sk, -1, hat='hood', hatc='#f2ead6', wide=1.0)
    return fin(cv, 'gold', 'gold')


@scene
def hz_road_research_laboratory():
    cv = FCanvas(84318)
    cv.fill(texg(cv, vgrad('#c8ccd0', '#8a9098', 0.0, 0.6), 12, 0.06))
    D(cv, rect(-0.1, 0.42, 1.1, 1.1), texg(cv, vgrad('#9a9a94', '#6a6a64', 0.42, 1.0), 30, 0.1), bv=0.003)
    tr = sub(ell(0.48, 0.66, 0.40, 0.18), ell(0.48, 0.66, 0.25, 0.10))
    S(cv, tr, texg(cv, full3('#2a2a2c'), 60, 0.4), bv=0.012, gl=0.2, sh=0.3)
    cv.over('#f2c020', ring(0.48, 0.66, 0.325, 0.14, mw(0.006, 0.003)) * 0.0)
    S(cv, ell(0.48, 0.66, 0.06, 0.03), '#5a5e66', bv=0.01, gl=0.5)
    S(cv, rect(0.465, 0.46, 0.495, 0.66), '#8a929c', bv=0.01, gl=0.6, sh=0.3)
    S(cv, poly([(0.47, 0.47), (0.49, 0.47), (0.78, 0.62), (0.76, 0.65)]), '#f2c020', bv=0.01, gl=0.5, sh=0.35)
    S(cv, poly([(0.47, 0.47), (0.49, 0.47), (0.20, 0.70), (0.17, 0.68)]), '#f2c020', bv=0.01, gl=0.5, sh=0.35)
    for (wx, wy, r) in ((0.77, 0.66, 0.085), (0.18, 0.72, 0.07)):
        S(cv, ellp(wx, wy, r * 0.55, r, 0), '#141416', bv=0.03, gl=0.4, sh=0.4)
        D(cv, ellp(wx, wy, r * 0.25, r * 0.45, 0), '#b8c0c8', bv=0.012, gl=0.7)
    S(cv, rect(0.82, 0.30, 0.84, 0.86), '#5a5e66', bv=0.006, sh=0.3)
    S(cv, ell(0.83, 0.26, 0.11), '#d8dce0', bv=0.02, gl=0.6, sh=0.4)
    D(cv, ell(0.83, 0.26, 0.085), '#fbfbf6', bv=0.01, depth=-1, gl=0.3)
    tk = Z()
    for k in range(11):
        a = math.radians(150 + k * 24)
        tk = union(tk, line([(0.83 + 0.07 * math.cos(a), 0.26 + 0.07 * math.sin(a)), (0.83 + 0.082 * math.cos(a), 0.26 + 0.082 * math.sin(a))], mw(0.006, 0.003)))
    cv.over('#1a1a1a', tk)
    S(cv, line([(0.83, 0.26), (0.88, 0.20)], mw(0.012, 0.005)), '#d8202a', bv=0.003, sh=0.2)
    S(cv, ell(0.83, 0.26, 0.012), '#1a1a1a', bv=0.004)
    return fin(cv, 'steel')


@wonder
def hz_capstone_wheel():
    cv = FCanvas(84319)
    if ICON:
        field(cv, '#2a5a3a', '#0c2216')
        cv.mul(blur(shift(ell(0.53, 0.54, 0.38), 0.015, 0.02), 0.02), 0.5)
        S(cv, ell(0.53, 0.54, 0.38), '#b07a3a', bv=0.04, gl=0.6, sh=0.0)
        S(cv, ell(0.53, 0.54, 0.32), '#9a6630', bv=0.02, depth=-1, gl=0.3, sh=0)
        rd = poly(cr([(0.36, 0.86), (0.48, 0.76), (0.62, 0.70), (0.54, 0.64), (0.48, 0.60), (0.52, 0.57), (0.55, 0.575), (0.53, 0.60), (0.60, 0.645),
                      (0.70, 0.70), (0.58, 0.78), (0.50, 0.86)], 4))
        S(cv, rd * ell(0.53, 0.54, 0.31), '#d8a868', bv=0.008, gl=0.5, sh=0.25)
        wreath(cv, 0.53, 0.39, 0.165, leaf='#2f6a3a', n=6, gap=80, sh=0.3, ry=0.15)
        S(cv, wheel_m(0.53, 0.37, 0.095, 10), '#f0c450', bv=0.008, gl=0.8, sh=0.35)
        return fin(cv, 'silver', 'silver')
    _congress_splash(cv)
    return fin(cv, 'silver', 'silver')


def _congress_splash(cv):
    rng = cv.rng
    cv.fill(texg(cv, vgrad('#e8dcc0', '#c8b48c', 0.0, 0.6), 12, 0.08))
    for x in (-0.18, 0.06, 0.94, 1.18):
        wm = union(rect(x - 0.07, 0.10, x + 0.07, 0.56), ell(x, 0.10, 0.07, 0.05))

        def blvd(c, x=x):
            c.fill(vgrad('#b8ccd8', '#e8e0cc', 0.05, 0.56))
            c.over('#c8c0a8', band(0.44, 0.60))
            c.over('#e8dcc0', blur(ells([(x - 0.03, 0.44, 0.06, 0.03), (x + 0.04, 0.45, 0.05, 0.025)]), 0.01) * 0.7)
            c.over('#8a8a8a', rects([(x - 0.06, 0.18, x - 0.03, 0.44), (x + 0.03, 0.22, x + 0.06, 0.44)]) * 0.6)
            if x in (0.06, 1.18):
                c.over('#2a2a30', union(rect(x - 0.04, 0.40, x + 0.02, 0.44), rect(x - 0.03, 0.37, x + 0.0, 0.40)))
                c.over('#1a1a1a', ells([(x - 0.03, 0.445, 0.01, 0.01), (x + 0.01, 0.445, 0.01, 0.01)]))
            else:
                c.over('#5a3a20', quad(x + 0.03, 0.445, 0.05, -1, 'horse', 0.4))
                c.over('#2a2a2a', rect(x - 0.05, 0.40, x - 0.0, 0.43))
        inside(cv, wm, blvd)
        D(cv, sub(union(rect(x - 0.085, 0.09, x + 0.085, 0.57), ell(x, 0.09, 0.085, 0.06)), wm), '#d8c8a0', bv=0.006)
        cv.over('#d8c8a0', union(rect(x - 0.004, 0.06, x + 0.004, 0.56), rect(x - 0.07, 0.30, x + 0.07, 0.31)) * wm)
    pal = [('#2a4a8a', '#f2e6c8'), ('#8a2a2a', '#e8c040'), ('#2a6a4a', '#f2e6c8'), ('#6a2a6a', '#e8c040'), ('#c87a2a', '#1e2a4a'), ('#1e5a7a', '#e8c040'), ('#7a2a3a', '#f2e6c8')]
    for i, x in enumerate(np.arange(-0.06, 1.10, 0.12)):
        c1, c2 = pal[i % len(pal)]
        bm = poly([(x - 0.04, 0.04), (x + 0.04, 0.04), (x + 0.04, 0.20), (x, 0.24), (x - 0.04, 0.20)])
        S(cv, bm, c1, bv=0.006, gl=0.2, sh=0.35)
        cv.over(c2, poly([(x - 0.04, 0.10), (x + 0.04, 0.13), (x + 0.04, 0.155), (x - 0.04, 0.125)]) * bm)
        S(cv, rect(x - 0.05, 0.03, x + 0.05, 0.04), '#c8a040', bv=0.003, gl=0.6, sh=0.2)
    D(cv, rect(XMIN - 0.05, 0.58, XMAX + 0.05, 1.05), texg(cv, vgrad('#6a4428', '#3a2414', 0.58, 1.0), 25, 0.15), bv=0.003)
    # the painted cross-section of a road on its easel, the speaker at the rostrum
    bx0, by0, bx1, by1 = 0.56, 0.24, 0.92, 0.56
    S(cv, rect(bx0 - 0.012, by0 - 0.012, bx1 + 0.012, by1 + 0.012), '#5a3a20', bv=0.006, gl=0.3, sh=0.4)
    layers = [('#3a3a3a', 0.12), ('#8a8a86', 0.18), ('#a89a80', 0.22), ('#7a6048', 0.22), ('#5a4030', 0.26)]
    y = by0
    for (c, hh) in layers:
        y1 = y + (by1 - by0) * hh
        cv.over(texg(cv, full3(c), 60, 0.4), rect(bx0, y, bx1, y1))
        if c in ('#8a8a86', '#a89a80'):
            cv.over(lighten(c, 0.25), ells([(bx0 + (bx1 - bx0) * rng.random(), y + (y1 - y) * rng.random(), 0.008, 0.006) for _ in range(30)]) * rect(bx0, y, bx1, y1))
        y = y1
    cv.over('#87b0d8', rect(bx0, by0 - 0.04, bx1, by0) * 0.0)
    S(cv, rects([(0.60, 0.56, 0.61, 0.80), (0.87, 0.56, 0.88, 0.80)]), '#5a3a20', bv=0.003)
    S(cv, poly([(0.98, 0.62), (1.14, 0.62), (1.12, 0.86), (1.00, 0.86)]), '#5a3420', bv=0.01, gl=0.35, sh=0.4)
    b, hc, hr = man(cv, 1.02, 0.78, 0.40, -1, '#16161a', skin='#e8bc9a', legc='#16161a', legs=(None, None),
                    arms=([(0.06, 0.58), (0.08, 0.46)], [(0.14, 0.70), (0.26, 0.84)]), expr='calm', hair='bald', hairc='#6a5a4a', beard='full', beardc='#6a5a4a')
    S(cv, line([b['hands'][1], (0.90, 0.40)], 0.004), '#3a2a1a', bv=0.002, sh=0.2)
    # tiered rows of engineers in frock coats
    sk = ['#e8b896', '#d8a07a', '#ecc4a6', '#c88a64']
    for row, (base, s, x0, x1) in enumerate(((0.70, 0.30, -0.24, 0.50), (0.83, 0.38, -0.20, 0.54), (1.0, 0.48, -0.26, 0.60))):
        S(cv, rect(XMIN - 0.05, base - 0.01, 0.62, base + 0.05), '#5a3820', bv=0.006, gl=0.3, sh=0.4)
        xs = np.arange(x0, x1, 0.12 + row * 0.04)
        for i, x in enumerate(xs):
            hx, hy, hr = back_view(cv, x, base, s * 0.62, ['#1a1a20', '#2a2620', '#22222a', '#1e2024'][(i + row) % 4],
                                   hairc=['#3a2a1a', '#8a7a6a', '#1a1410', '#c8c4bc'][(i * 2 + row) % 4], skin=sk[(i + row) % 4], bald=(i + row) % 3 == 0)


@scene
def hz_high_speed_rail_station():
    cv = FCanvas(84320)
    cv.fill(texg(cv, vgrad('#dfe6ee', '#9aa6b4', 0.0, 0.7), 10, 0.05))
    tr = Z()
    for x in np.arange(-0.1, 1.1, 0.16):
        tr = union(tr, line([(x, 0.0), (x + 0.12, 0.12)], mw(0.012, 0.005)))
    S(cv, union(rect(-0.1, 0.0, 1.1, 0.05), tr * band(-1, 0.13)), '#c8ccd2', bv=0.006, gl=0.5, sh=0.3)
    S(cv, rect(0.10, 0.16, 0.66, 0.30), '#1a1c22', bv=0.01, gl=0.4, sh=0.4)
    rng = cv.rng
    for k in range(3):
        cv.over('#ffb030', ui_bars_m(0.13, 0.18 + k * 0.04, 0.63, 0.21 + k * 0.04, rng) * 0.9)
    S(cv, rects([(0.15, 0.04, 0.16, 0.16), (0.60, 0.04, 0.61, 0.16)]), '#5a5e66', bv=0.003)
    pl = poly([(-0.1, 0.80), (1.1, 0.80), (1.1, 1.1), (-0.1, 1.1)])
    D(cv, pl, texg(cv, vgrad('#c8ccd0', '#8a9098', 0.8, 1.0), 30, 0.08), bv=0.004)
    D(cv, rect(-0.1, 0.80, 1.1, 0.83), '#f2d020', bv=0.004)
    hs_train(cv, 0.90, 0.78, 0.36, cars=2.0, kind='modern', stripe='#1e5ab8', tilt=0.0)
    return fin(cv, 'steel')


def fuji(cv, cx, base, w, h, col='#6a7a9a', snow='#f6f8fc', haze=0.0, hazec='#cfe0ee'):
    """Mount Fuji: hollow flanks, gullies, a ragged cap of snow."""
    KS.volcano(cv, cx, base, h, 1.36 * w, col, snow=base - 0.60 * h, seed=21, crater=0.055, hollow=1.42, haze=0.30 + haze, hazec=hazec)


@wonder
def hz_tokaido_shinkansen():
    cv = FCanvas(84321)
    rng = cv.rng
    if ICON:
        K.sky(cv, 'day', horizon=0.62, clouds=0.15)
        fuji(cv, 0.40, 0.64, 0.62, 0.34, haze=0.25)
        K.land(cv, '#6aa04a', 0.62, haze_col='#d8e8f0', haze=0.3)
        S(cv, rect(-0.1, 0.80, 1.1, 0.83), '#5a5a5e', bv=0.004, gl=0.4, sh=0.2)
        hs_train(cv, 0.86, 0.80, 0.30, cars=1.3, kind='zero', stripe='#1e48a8')
        return fin(cv, 'gold', 'gold')
    cv.fill(vgrad('#3a7ad0', '#d8eaf6', 0.0, 0.52))
    n = noise(rng, 4, 3)
    cv.over('#ffffff', np.clip((n - 0.58) * 2.4, 0, 1) * 0.35 * np.clip(1.1 - YN / 0.5, 0, 1))
    fuji(cv, 0.30, 0.54, 1.10, 0.44, col='#5a6a8e', haze=0.2)
    welsh_hills(cv, [(0.52, '#6a8a5a', 0.03, 4)], rng)
    KS.fields(cv, band(0.55, 1.05), 0.47, ('#86bc50', '#d9bb52', '#6fae48', '#cfae48', '#9cc65c', '#5f9e44'), vx=0.78, ku=1.15, kz=0.50, seed=5, dike='#7f7a48')
    emb = poly([(XMIN - 0.05, 0.58), (XMAX + 0.05, 0.58), (XMAX + 0.05, 0.66), (XMIN - 0.05, 0.70)])
    S(cv, emb, '#7a9a5a', bv=0.008, gl=0.1, sh=0.35)
    S(cv, rect(XMIN - 0.05, 0.565, XMAX + 0.05, 0.585), '#6a6a6a', bv=0.004, gl=0.3, sh=0.2)
    for x in np.arange(XMIN + 0.05, XMAX, 0.22):
        S(cv, rect(x - 0.005, 0.42, x + 0.005, 0.57), '#5a5e66', bv=0.002, sh=0.15)
        S(cv, rect(x - 0.005, 0.425, x + 0.05, 0.432), '#5a5e66', bv=0.002, sh=0.1)
    S(cv, line([(XMIN - 0.05, 0.435), (XMAX + 0.05, 0.435)], 0.002), '#2a2a2e', bv=0.001, sh=0.1)
    hs_train(cv, 0.98, 0.57, 0.11, cars=4.2, kind='zero', stripe='#1e48a8', sh=0.3)
    path = poly([(0.60, 1.1), (0.86, 0.74), (0.92, 0.74), (0.86, 1.1)], soft=1.5)
    cv.over(texg(cv, full3('#b89a6a'), 30, 0.2), path)
    kids = [(0.70, 0.98, '#e85a3a', 'bun', '#2a1a10', '#2a6ad0'), (0.80, 0.95, '#3a6ac8', 'short', '#1a1410', '#f2d030'),
            (0.90, 0.97, '#f2c42a', 'short', '#2a1a10', '#2aa04a')]
    for (x, base, c, hair, hc_, flag) in kids:
        b, hc, hr = man(cv, x, base, 0.20, -1, c, skin='#ecc4a0', legc='#2a2a3a' if hair == 'short' else '#ecc4a0', sleeve=0.6,
                        arms=([(0.04, 0.6), (0.06, 0.46)], [(0.06, 0.70), (0.12, 0.98)]), expr='grin', hair=hair, hairc=hc_, look=(1, -1))
        hx, hy = b['hands'][1]
        S(cv, line([(hx, hy), (hx + 0.005, hy - 0.06)], 0.003), '#6a4a2a', bv=0.001, sh=0.15)
        S(cv, poly([(hx + 0.005, hy - 0.06), (hx - 0.035, hy - 0.05), (hx + 0.005, hy - 0.035)]), flag, bv=0.003, gl=0.3, sh=0.2)
    return fin(cv, 'gold', 'gold')


@scene
def hz_electric_bus_depot():
    cv = FCanvas(84322)
    cv.fill(texg(cv, vgrad('#c8ccd0', '#8a9096', 0.0, 0.62), 10, 0.06))
    tr = Z()
    for x in np.arange(-0.1, 1.1, 0.2):
        tr = union(tr, line([(x, 0.0), (x + 0.1, 0.08), (x + 0.2, 0.0)], mw(0.01, 0.004)))
    S(cv, union(rect(-0.1, 0.0, 1.1, 0.03), tr * band(-1, 0.09)), '#9aa2aa', bv=0.004, gl=0.4, sh=0.3)
    D(cv, rect(-0.1, 0.80, 1.1, 1.1), texg(cv, vgrad('#a8aaa8', '#6a6c6a', 0.8, 1.0), 30, 0.1), bv=0.003)
    S(cv, rrect(0.06, 0.34, 0.16, 0.86, 0.02), '#2a2c30', bv=0.014, gl=0.4, sh=0.4)
    glowdot(cv, 0.11, 0.42, 0.018, '#3aff8a', g=3)
    D(cv, rect(0.08, 0.50, 0.14, 0.58), '#1a3a5a', bv=0.004, gl=0.6)
    bus = rrect(0.22, 0.30, 0.98, 0.80, 0.06)
    S(cv, bus, '#f4f6f6', bv=0.03, gl=0.5, sh=0.4)
    D(cv, rect(0.22, 0.66, 0.98, 0.72), '#3ab04a', bv=0.006, gl=0.4)
    wm = Z()
    for x in (0.26, 0.42, 0.58, 0.74):
        wm = union(wm, rrect(x, 0.36, x + 0.13, 0.56, 0.01))
    cv.over(vgrad('#3a4e64', '#1a2432', 0.36, 0.56), wm)
    cv.add('#9ac0e0', wm * vmask(0.56, 0.36) * 0.2)
    D(cv, rrect(0.90, 0.36, 0.97, 0.66, 0.015), '#2a3a4a', bv=0.006, gl=0.6)
    S(cv, poly([(0.55, 0.585), (0.60, 0.585), (0.585, 0.615), (0.615, 0.615), (0.55, 0.66), (0.565, 0.625), (0.535, 0.625)]), '#2ad060', bv=0.004, gl=0.5, sh=0.1)
    for x in (0.36, 0.84):
        S(cv, ell(x, 0.80, 0.065), '#141416', bv=0.02, gl=0.4, sh=0.3)
        D(cv, ell(x, 0.80, 0.03), '#9aa2ac', bv=0.01, gl=0.6)
    cb = sline([(0.13, 0.58), (0.17, 0.70), (0.21, 0.66), (0.24, 0.60)], 0.026)
    S(cv, cb, '#1e2022', bv=0.008, gl=0.5, sh=0.35)
    D(cv, rect(0.23, 0.56, 0.27, 0.64), '#3ad070', bv=0.004, gl=0.6)
    return fin(cv, 'steel')


@scene
def hz_pressurized_rover_garage():
    cv = FCanvas(84323)
    cv.fill(vgrad('#020308', '#0a0d1a', 0.0, 0.3))
    K.stars(cv, 25, region=lambda x, y: y < 0.22)
    cw = poly([(-0.1, 0.30), (0.2, 0.20), (0.5, 0.16), (0.8, 0.19), (1.1, 0.26), (1.1, 0.78), (-0.1, 0.78)], soft=1.5)
    cv.over(texg(cv, vgrad('#8a8a86', '#4a4a48', 0.16, 0.78), 18, 0.4), cw)
    cv.mul(np.clip((noise(cv.rng, 10, 2) - 0.55) * 3, 0, 1) * cw, 0.35)
    bay = rect(0.22, 0.30, 0.90, 0.74)
    S(cv, bay, vgrad('#ffcf8a', '#b8702a', 0.30, 0.74), bv=0.012, depth=-1, gl=0.2, sh=0)
    cv.over('#7a4a1e', poly([(0.22, 0.30), (0.30, 0.36), (0.30, 0.68), (0.22, 0.74)]))
    cv.over('#8a5422', poly([(0.90, 0.30), (0.82, 0.36), (0.82, 0.68), (0.90, 0.74)]))
    cv.over('#d8944a', poly([(0.30, 0.68), (0.82, 0.68), (0.90, 0.74), (0.22, 0.74)]))
    for x in (0.40, 0.56, 0.72):
        glowdot(cv, x, 0.34, 0.012, '#fff2c8', g=3)
    D(cv, sub(rect(0.20, 0.28, 0.92, 0.76), bay), '#c8ccd0', bv=0.008)
    D(cv, rect(-0.1, 0.76, 1.1, 1.1), texg(cv, vgrad('#9a9a96', '#5a5a58', 0.76, 1.0), 30, 0.35), bv=0.003)
    cv.add('#ffb860', blur(poly([(0.22, 0.74), (0.90, 0.74), (1.1, 1.0), (0.0, 1.0)]), 0.04) * 0.25)
    cv.mul(union(line([(0.40, 1.05), (0.46, 0.76)], 0.03), line([(0.66, 1.05), (0.64, 0.76)], 0.03)), 0.3)
    rover(cv, 0.57, 0.72, 0.26, d=-1)
    return fin(cv, 'steel')


@scene
def hz_mars_traverse_depot():
    cv = FCanvas(84324)
    K.surface(cv, 'mars', 0.50)
    rng = cv.rng
    for i, y in enumerate((0.56, 0.64, 0.74, 0.86)):
        prof = y + (np.sin(XN[0, :] * (9 + i * 3) + i) * 0.02 + (noise(rng, 4, 2)[0, :] - 0.5) * 0.04)
        m = ndi.gaussian_filter((YN >= prof[None, :]).astype(np.float32), 1.0)
        cv.over(texg(cv, vgrad('#d8784a', '#9a4426', y, y + 0.2), 30, 0.15), m)
        cv.add('#ffb488', np.clip(m - shift(m, 0.0, 0.012), 0, 1) * 0.5)
    tk = union(sline([(0.10, 1.05), (0.30, 0.82), (0.46, 0.66), (0.56, 0.56)], mw(0.014, 0.006)), sline([(0.20, 1.05), (0.38, 0.84), (0.52, 0.68), (0.60, 0.57)], mw(0.014, 0.006)))
    cv.mul(tk, 0.35)
    S(cv, rect(0.82, 0.14, 0.84, 0.56), '#c8ccd0', bv=0.004, sh=0.3)
    K.mast(cv, 0.83, 0.56, 0.44, col='#d8dce0', beacon='#ff4a2a')
    S(cv, ell(0.62, 0.56, 0.17, 0.15) * band(-1, 0.56), '#f2f2ee', bv=0.05, gl=0.5, sh=0.4)
    D(cv, union(rect(0.585, 0.49, 0.655, 0.56), ell(0.62, 0.49, 0.035)), '#3a4250', bv=0.006)
    D(cv, rect(0.45, 0.535, 0.79, 0.548), '#ff7a2a', bv=0.004)
    for (x, y) in ((0.22, 0.86), (0.36, 0.72), (0.48, 0.62)):
        S(cv, rect(x - 0.003, y - 0.10, x + 0.003, y), '#e8e8e4', bv=0.002, sh=0.25)
        S(cv, poly([(x + 0.003, y - 0.10), (x + 0.05, y - 0.085), (x + 0.003, y - 0.07)]), '#ff7a1a', bv=0.003, gl=0.3, sh=0.2)
    return fin(cv, 'copper')


# ============================================================== CD - the Seal
def wax_seal(cv, x, y, r, col='#b8202a', emblem='star', sh=0.35):
    rng = cv.rng
    pts = []
    for i in range(18):
        a = 2 * math.pi * i / 18
        rr = r * (1.0 + 0.12 * (rng.random() - 0.5))
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    m = poly(cr(pts, 3, True))
    S(cv, m, col, bv=r * 0.3, gl=0.55, sh=sh)
    D(cv, ring(x, y, r * 0.68, r * 0.68, r * 0.09), lighten(col, 0.08), bv=r * 0.05, depth=-1)
    if emblem == 'star':
        D(cv, star(x, y, r * 0.48, 6, 0.5), lighten(col, 0.12), bv=r * 0.1)
    elif emblem == 'cross':
        D(cv, union(rect(x - r * 0.1, y - r * 0.45, x + r * 0.1, y + r * 0.45), rect(x - r * 0.45, y - r * 0.1, x + r * 0.45, y + r * 0.1)), lighten(col, 0.12), bv=r * 0.08)
    elif emblem == 'tower':
        D(cv, union(rect(x - r * 0.25, y - r * 0.25, x + r * 0.25, y + r * 0.4), rects([(x - r * 0.32, y - r * 0.42, x - r * 0.14, y - r * 0.2), (x - r * 0.09, y - r * 0.42, x + r * 0.09, y - r * 0.2),
                                                                                            (x + r * 0.14, y - r * 0.42, x + r * 0.32, y - r * 0.2)])), lighten(col, 0.12), bv=r * 0.08)
    else:
        D(cv, ell(x, y, r * 0.3), lighten(col, 0.12), bv=r * 0.1)
    return m


def envelope(cv, x, y, w, h, ang=0.0, col='#f8f6ee', line_col='#9a9488', sh=0.3):
    f = T(x, y, ang)
    m = poly(TP(f, [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]))
    S(cv, m, col, bv=min(w, h) * 0.12, gl=0.3, sh=sh, ow=mw(0.008, 0.004))
    cv.over(line_col, line(TP(f, [(-w / 2, -h / 2), (0, h * 0.08), (w / 2, -h / 2)]), max(0.003, h * 0.06)) * m * 0.8)
    return m


@scene
def hz_tech_census():
    cv = FCanvas(84401)
    K.parchment(cv, '#e2d2a8')
    f = T(0.5, 0.48, 4)
    tab = poly(TP(f, cr([(-0.37, -0.27), (0.37, -0.28), (0.38, 0.27), (-0.36, 0.28)], 3, True)))
    S(cv, tab, texg(cv, full3('#c8925a'), 40, 0.18), bv=0.05, gl=0.3, sh=0.45)
    im = Z()
    for row, v in enumerate((-0.10, 0.01, 0.12, 0.22)):
        u = -0.14
        n = (13, 11, 14, 8)[row]
        for k in range(n):
            im = union(im, line([f(u, v - 0.045), f(u + 0.004, v + 0.045)], mw(0.016, 0.006)))
            u += 0.034 if (k + 1) % 5 else 0.06
    ox = union(arc(*f(-0.25, -0.14), 0.05, 0.05, 20, 160, mw(0.016, 0.006)), line([f(-0.30, -0.15), f(-0.33, -0.22), f(-0.29, -0.25)], mw(0.016, 0.006)),
               line([f(-0.20, -0.15), f(-0.17, -0.22), f(-0.21, -0.25)], mw(0.016, 0.006)), line([f(-0.30, -0.15), f(-0.20, -0.15)], mw(0.016, 0.006)),
               ell(f(-0.25, -0.06)[0], f(-0.25, -0.06)[1], 0.02, 0.012))
    im = union(im, ox)
    cv.add('#f2d8a8', shift(im, 0.004, 0.005) * (1 - im) * tab * 0.6)
    cv.mul(im * tab, 0.55)
    st = sline([(0.66, 0.92), (0.78, 0.84), (0.92, 0.78)], mw(0.012, 0.005))
    S(cv, st, '#5a9a3a', bv=0.004, gl=0.3, sh=0.25)
    gr = union(*[leaf_m(0.78 + 0.035 * k, 0.83 - 0.02 * k, 0.05, 0.025, -60 + (k % 2) * 80) for k in range(4)])
    S(cv, gr, '#7ab84a', bv=0.008, gl=0.4, sh=0.2)
    return fin(cv, 'azure')


@scene
def hz_tech_provincial_administration():
    cv = FCanvas(84402)
    K.parchment(cv, '#dccaa0')
    lm = rect(0.12, 0.20, 0.88, 0.80)
    S(cv, lm, texg(cv, full3('#f4e8cc'), 40, 0.08), bv=0.012, gl=0.15, sh=0.45)
    cv.mul(union(line([(0.12, 0.20), (0.30, 0.50), (0.12, 0.80)], mw(0.006, 0.003)), line([(0.88, 0.20), (0.70, 0.50), (0.88, 0.80)], mw(0.006, 0.003))), 0.15)
    land = spoly([(0.20, 0.36), (0.30, 0.27), (0.44, 0.29), (0.52, 0.25), (0.62, 0.33), (0.58, 0.44), (0.64, 0.52), (0.54, 0.62), (0.40, 0.66),
                  (0.28, 0.60), (0.22, 0.50)])
    cv.over('#c8d8e8', land * 0.35)
    ink = '#1e3a7a'
    em_ = edge(land, 0.004)
    cv.over(ink, em_ * 0.9)
    cv.over(ink, union(sline([(0.30, 0.28), (0.36, 0.40), (0.30, 0.52), (0.28, 0.60)], mw(0.008, 0.003)),
                       sline([(0.36, 0.40), (0.48, 0.44), (0.58, 0.44)], mw(0.008, 0.003)), sline([(0.46, 0.44), (0.44, 0.56), (0.46, 0.64)], mw(0.008, 0.003)),
                       sline([(0.48, 0.27), (0.48, 0.44)], mw(0.008, 0.003))) * land * 0.85)
    cv.over(ink, ells([(0.33, 0.34, 0.012, 0.012), (0.52, 0.36, 0.012, 0.012), (0.38, 0.53, 0.012, 0.012), (0.53, 0.54, 0.014, 0.014)]))
    cord = union(rect(0.66, 0.18, 0.69, 0.82), rect(0.10, 0.62, 0.90, 0.65))
    S(cv, cord, '#a8784a', bv=0.006, gl=0.3, sh=0.3)
    cv.mul(lines([((0.66, y), (0.69, y + 0.012)) for y in np.arange(0.20, 0.80, 0.025)] + [((x, 0.62), (x + 0.012, 0.65)) for x in np.arange(0.12, 0.88, 0.025)],
                 mw(0.004, 0.002)) * cord, 0.3)
    wax_seal(cv, 0.675, 0.635, 0.10, '#b8202a', 'tower')
    return fin(cv, 'azure')


@scene
def hz_tech_chancery():
    cv = FCanvas(84403)
    K.parchment(cv, '#dcc8a0')
    S(cv, rect(0.12, 0.05, 0.88, 0.36), texg(cv, full3('#f4eacc'), 40, 0.08), bv=0.01, gl=0.15, sh=0.4)
    chalk_lines(cv, 0.17, 0.08, 0.83, 0.27, 5, col='#4a3424', w=mw(0.008, 0.003), a=0.8)
    S(cv, rect(0.12, 0.30, 0.88, 0.37), '#e8dcb8', bv=0.008, gl=0.2, sh=0.25)
    S(cv, union(sline([(0.46, 0.34), (0.44, 0.40), (0.47, 0.44)], mw(0.016, 0.007)), sline([(0.54, 0.34), (0.56, 0.40), (0.53, 0.44)], mw(0.016, 0.007))),
      '#e0b040', bv=0.006, gl=0.6, sh=0.3)
    x, y, r = 0.5, 0.67, 0.25
    sm = ell(x, y, r)
    S(cv, sm, '#b01e26', bv=0.05, gl=0.55, sh=0.5)
    D(cv, ring(x, y, r * 0.84, r * 0.84, r * 0.05), '#c8303a', bv=0.006, depth=-1)
    beads = ells([(x + r * 0.92 * math.cos(a), y + r * 0.92 * math.sin(a), r * 0.025, r * 0.025) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)])
    D(cv, beads, '#d8404a', bv=0.003)
    relief = '#cc3a40'
    throne = union(rect(x - 0.12, y + 0.02, x + 0.12, y + 0.05), rect(x - 0.13, y - 0.10, x - 0.10, y + 0.15), rect(x + 0.10, y - 0.10, x + 0.13, y + 0.15),
                   ell(x - 0.115, y - 0.11, 0.022), ell(x + 0.115, y - 0.11, 0.022))
    D(cv, throne, relief, bv=0.012, gl=0.5)
    fig_ = union(ell(x, y - 0.115, 0.035), poly([(x - 0.06, y - 0.075), (x + 0.06, y - 0.075), (x + 0.09, y + 0.16), (x - 0.09, y + 0.16)]))
    D(cv, fig_, lighten(relief, 0.08), bv=0.016, gl=0.55)
    cw = poly([(x - 0.04, y - 0.14), (x - 0.04, y - 0.175), (x - 0.02, y - 0.155), (x, y - 0.18), (x + 0.02, y - 0.155), (x + 0.04, y - 0.175), (x + 0.04, y - 0.14)])
    D(cv, cw, '#e05058', bv=0.008, gl=0.6)
    D(cv, union(line([(x - 0.06, y + 0.04), (x - 0.10, y - 0.12)], mw(0.014, 0.006)), star(x - 0.10, y - 0.135, 0.022, 4, 0.5)), '#e05058', bv=0.006, gl=0.6)
    D(cv, union(ell(x + 0.08, y - 0.01, 0.026), rect(x + 0.077, y - 0.065, x + 0.083, y - 0.035), rect(x + 0.067, y - 0.055, x + 0.093, y - 0.049)), '#e05058', bv=0.008, gl=0.6)
    return fin(cv, 'azure')


@scene
def hz_tech_resident_embassies():
    cv = FCanvas(84404)
    K.parchment(cv, '#d8c8a2')
    f = T(0.5, 0.50, -8)
    lm = poly(TP(f, [(-0.38, -0.25), (0.38, -0.25), (0.38, 0.25), (-0.38, 0.25)]))
    S(cv, lm, texg(cv, full3('#f4ead0'), 40, 0.08), bv=0.012, gl=0.15, sh=0.45)
    cv.over('#c8a040', line(TP(f, [(-0.33, -0.20), (0.33, -0.20), (0.33, 0.20), (-0.33, 0.20), (-0.33, -0.20)]), mw(0.008, 0.003)) * 0.8)
    cv.mul(line(TP(f, [(-0.38, -0.25), (0.0, 0.02), (0.38, -0.25)]), mw(0.008, 0.003)), 0.25)
    rb = poly(TP(f, [(-0.46, -0.03), (0.46, -0.03), (0.46, 0.06), (-0.46, 0.06)]))
    S(cv, rb, '#1e2e6a', bv=0.01, gl=0.4, sh=0.3)
    cv.over('#b82a34', poly(TP(f, [(-0.46, -0.03), (0.46, -0.03), (0.46, 0.0), (-0.46, 0.0)])) * rb)
    cv.over('#b82a34', poly(TP(f, [(-0.46, 0.03), (0.46, 0.03), (0.46, 0.06), (-0.46, 0.06)])) * rb)
    for (u, col, em) in ((-0.17, '#b8202a', 'star'), (0.17, '#1e2e7a', 'cross')):
        x, y = f(u, 0.015)
        wax_seal(cv, x, y, 0.105, col, em)
    return fin(cv, 'azure')


@scene
def hz_tech_international_organizations():
    cv = FCanvas(84405)
    field(cv, '#5a80aa', '#162638')
    cx, cy, rx, ry, tl = 0.5, 0.52, 0.42, 0.14, -12

    def ep(t):
        x, y = cx + rx * math.cos(t), cy + ry * math.sin(t)
        return rp((x, y), (cx, cy), tl)
    ts = np.linspace(0, 2 * math.pi, 120)
    back = [ep(t) for t in ts if math.sin(t) < 0]
    front = [ep(t) for t in ts if math.sin(t) >= 0]
    envs = [i * 2 * math.pi / 7 + 0.3 for i in range(7)]
    S(cv, line(back, mw(0.008, 0.003)), '#2a2e34', bv=0.002, gl=0.4, sh=0.2)
    for t in envs:
        if math.sin(t) < 0:
            x, y = ep(t)
            envelope(cv, x, y, 0.10, 0.068, ang=-tl)
    gm = ell(cx, cy, 0.25)
    S(cv, gm, rgrad(cx - 0.08, cy - 0.09, 0.32, '#e8b870', '#7a4a1e'), bv=0.08, gl=0.6, sh=0.4)
    n = noise(cv.rng, 6, 3)
    cont = np.clip((n - 0.52) * 8, 0, 1) * ell(cx, cy, 0.23)
    cv.add('#f0c890', cont * 0.35)
    cv.mul(edge(cont, 0.003), 0.3)
    gl_ = Z()
    for k in (-0.6, -0.2, 0.2, 0.6):
        gl_ = union(gl_, ring(cx, cy, 0.25 * abs(k) if abs(k) > 0.1 else 0.01, 0.25, mw(0.006, 0.003)))
    for v in (-0.12, 0.0, 0.12):
        w = math.sqrt(max(0.0, 0.25 ** 2 - v ** 2))
        gl_ = union(gl_, line([(cx - w, cy + v), (cx + w, cy + v)], mw(0.006, 0.003)))
    cv.mul(gl_ * gm, 0.3)
    S(cv, line(front, mw(0.008, 0.003)), '#2a2e34', bv=0.002, gl=0.4, sh=0.2)
    for x in (ep(0.0), ep(math.pi)):
        D(cv, ell(x[0], x[1], 0.012, 0.018), '#9ad0c8', bv=0.004, gl=0.8)
    for t in envs:
        if math.sin(t) >= 0:
            x, y = ep(t)
            envelope(cv, x, y, 0.11, 0.075, ang=-tl)
    return fin(cv, 'azure')


@scene
def hz_tech_e_government():
    cv = FCanvas(84406)
    field(cv, '#2a9a9a', '#0a3a40')
    f = T(0.44, 0.52, 8)
    cm = poly(TP(f, cr([(-0.33, -0.21), (0.33, -0.21), (0.33, 0.21), (-0.33, 0.21)], 2, True)))
    S(cv, cm, hgrad('#f4fbfa', '#bfe6e2', 0.1, 0.8), bv=0.025, gl=0.6, sh=0.45)
    cv.over('#2a9a9a', poly(TP(f, [(-0.33, -0.21), (0.33, -0.21), (0.33, -0.13), (-0.33, -0.13)])) * cm)
    chip = poly(TP(f, [(-0.27, -0.06), (-0.12, -0.06), (-0.12, 0.08), (-0.27, 0.08)]))
    S(cv, chip, '#e0b040', bv=0.012, gl=0.8, sh=0.2)
    cv.mul(lines([(f(-0.27, 0.01), f(-0.12, 0.01)), (f(-0.195, -0.06), f(-0.195, 0.08)), (f(-0.27, -0.025), f(-0.22, -0.025)), (f(-0.17, 0.045), f(-0.12, 0.045))],
                 mw(0.006, 0.003)) * chip, 0.45)
    ph = poly(TP(f, [(0.10, -0.08), (0.27, -0.08), (0.27, 0.15), (0.10, 0.15)]))
    cv.over('#d8eeec', ph)
    pc = f(0.185, 0.0)
    cv.over('#4a8a8a', union(ell(pc[0], pc[1], 0.032), ell(f(0.185, 0.13)[0], f(0.185, 0.13)[1], 0.07, 0.05)) * ph)
    cv.over('#7ab0b0', union(line([f(-0.27, 0.13), f(0.04, 0.13)], mw(0.012, 0.005)), line([f(-0.27, 0.17), f(-0.02, 0.17)], mw(0.012, 0.005))) * cm)
    lx, ly = 0.80, 0.30
    lk = union(rrect(lx - 0.075, ly - 0.01, lx + 0.075, ly + 0.11, 0.015), arc(lx, ly - 0.01, 0.048, 0.06, 180, 360, mw(0.022, 0.01)))
    cv.glow(lk, '#7affe8', 0.05, 0.9)
    S(cv, lk, '#f4fffc', bv=0.014, gl=0.6, sh=0.3)
    D(cv, union(ell(lx, ly + 0.04, 0.015), rect(lx - 0.006, ly + 0.04, lx + 0.006, ly + 0.08)), '#2a8a8a', bv=0.004)
    return fin(cv, 'azure')


@scene
def hz_tech_commons_governance():
    cv = FCanvas(84407)
    K.space(cv, '#060a1c', nstars=60)
    cx, cy, r = 0.48, 0.50, 0.36
    cres = sub(ell(cx, cy, r), ell(cx - 0.17, cy - 0.06, r * 0.92))
    n = noise(cv.rng, 10, 3)
    col = full3('#c4c4be') * (0.8 + 0.35 * n[..., None])
    S(cv, cres, np.clip(col, 0, 1), bv=0.05, gl=0.3, sh=0.0, ol=0.4)
    for (x, y, rr) in ((0.70, 0.40, 0.03), (0.76, 0.58, 0.025), (0.62, 0.76, 0.03), (0.78, 0.28, 0.02)):
        cv.mul(ell(x, y, rr) * cres, 0.3)
        cv.add('#ffffff', sub(shift(ell(x, y, rr), 0.004, 0.005), ell(x, y, rr)) * cres * 0.3)
    lm = Z()
    for k in (0.55, 0.72, 0.88):
        lm = union(lm, arc(cx, cy, r * k, r * 1.0, 285, 435, mw(0.009, 0.004)))
    for a in (300, 330, 0, 30, 60):
        t = math.radians(a)
        lm = union(lm, line([(cx + r * 0.45 * math.cos(t), cy + r * 0.45 * math.sin(t)), (cx + r * math.cos(t), cy + r * math.sin(t))], mw(0.009, 0.004)))
    lm = lm * cres
    cv.glow(lm, '#2ae0ff', 0.015, 0.8)
    cv.over('#9ff4ff', lm)
    ix, iy = 0.73, 0.49
    cv.add('#2ae0ff', blur(ell(ix, iy, 0.06), 0.01) * cres * 0.4)
    cry = union(*[line([(ix - 0.035 * math.cos(math.radians(a)), iy - 0.035 * math.sin(math.radians(a))), (ix + 0.035 * math.cos(math.radians(a)), iy + 0.035 * math.sin(math.radians(a)))],
                       mw(0.012, 0.005)) for a in (0, 60, 120)])
    cv.glow(cry, '#ffffff', 0.02, 0.9)
    S(cv, cry, '#f4fdff', bv=0.004, gl=0.6, sh=0.2, ol=0.3)
    return fin(cv, 'azure')


@scene
def hz_tech_interplanetary_federalism():
    cv = FCanvas(84408)
    K.space(cv, '#080818', nstars=70)
    cx, cy, r = 0.5, 0.52, 0.30
    rg = ring(cx, cy, r, r, mw(0.014, 0.006))
    cv.glow(rg, '#ffd060', 0.03, 0.8)
    S(cv, rg, '#f2c450', bv=0.004, gl=0.7, sh=0.2, ol=0.3)
    for (a, body_, rr) in ((270, 'earth', 0.12), (30, 'mars', 0.10), (150, 'venus', 0.10)):
        t = math.radians(a)
        x, y = cx + r * math.cos(t), cy + r * math.sin(t)
        cv.glow(ell(x, y, rr), '#ffd060', 0.03, 0.5)
        K.planet(cv, x, y, rr, body_)
        cv.over('#f2c450', ring(x, y, rr + 0.008, rr + 0.008, mw(0.008, 0.003)))
    for a in (90, 210, 330):
        t = math.radians(a)
        S(cv, star(cx + r * math.cos(t), cy + r * math.sin(t), 0.03, 5, 0.45), '#ffe08a', bv=0.004, gl=0.7, sh=0, ol=0.3)
    return fin(cv, 'azure')


# ---- CD buildings
@scene
def hz_khipu_house():
    cv = FCanvas(84411)
    cv.fill(texg(cv, vgrad('#7a7066', '#3a342e', 0.0, 1.0), 10, 0.15))
    rng = cv.rng
    jm = Z()
    y = 0.0
    while y < 1.0:
        hh = 0.14 + 0.05 * rng.random()
        x = -0.1 + rng.random() * 0.1
        while x < 1.1:
            w = 0.16 + 0.08 * rng.random()
            jm = union(jm, rrect(x + 0.005, y + 0.005, x + w - 0.005, y + hh - 0.005, 0.02))
            x += w
        y += hh
    cv.mul(1 - jm, 0.45)
    cols = ['#f2ecdc', '#c8302a', '#d8a030', '#2a3a7a', '#f2ecdc', '#c8302a', '#2a3a7a', '#d8a030', '#f2ecdc', '#c8302a']
    xs = np.linspace(0.16, 0.84, len(cols))
    for i, (x, c) in enumerate(zip(xs, cols)):
        L = 0.62 + 0.12 * rng.random()
        sway = (rng.random() - 0.5) * 0.04
        pts = [(x, 0.21), (x + sway * 0.4, 0.21 + L * 0.5), (x + sway, 0.21 + L)]
        S(cv, sline(pts, mw(0.022, 0.009)), c, bv=0.006, gl=0.3, sh=0.3, ow=mw(0.01, 0.004))
        km = Z()
        for (lvl, cnt) in ((0.17, 1 + i % 4), (0.36, 1 + (i * 3) % 5), (0.55, 1 + (i * 7) % 6)):
            for k in range(cnt):
                v = lvl + k * 0.028
                if v > L - 0.05:
                    continue
                kx = x + sway * (v / L)
                km = union(km, ell(kx, 0.21 + v, mw(0.018, 0.008), mw(0.014, 0.006)))
        S(cv, km, darken(c, 0.12), bv=0.006, gl=0.4, sh=0.2, ow=mw(0.008, 0.003))
        S(cv, ell(x + sway, 0.21 + L + 0.015, mw(0.016, 0.007), 0.025), darken(c, 0.1), bv=0.005, gl=0.2, sh=0.2)
    mc = sline([(0.06, 0.20), (0.30, 0.215), (0.70, 0.205), (0.94, 0.21)], mw(0.04, 0.016))
    S(cv, mc, '#f2ecdc', bv=0.012, gl=0.3, sh=0.4)
    cv.mul(lines([((x, 0.19), (x + 0.02, 0.23)) for x in np.arange(0.07, 0.94, 0.03)], mw(0.006, 0.003)) * mc, 0.35)
    return fin(cv, 'bronze')


def palermo_slab_m(cx, cy, s):
    pts = [(-0.30, -0.33), (-0.10, -0.35), (0.12, -0.34), (0.30, -0.36), (0.33, -0.20), (0.31, -0.02), (0.34, 0.10), (0.24, 0.26), (0.10, 0.35),
           (-0.05, 0.37), (-0.18, 0.30), (-0.30, 0.18), (-0.33, 0.02), (-0.31, -0.15)]
    return poly(cr([(cx + u * s, cy + v * s) for (u, v) in pts], 3, True))


def palermo_slab(cv, cx, cy, s, lit=1.0):
    sm = palermo_slab_m(cx, cy, s)
    S(cv, sm, texg(cv, full3('#24242a'), 40, 0.25), bv=0.04 * s, gl=0.5, sh=0.45)
    rng = cv.rng
    lm = Z()
    for k in range(6):
        y = cy + s * (-0.28 + k * 0.11)
        lm = union(lm, line([(cx - s * 0.36, y), (cx + s * 0.36, y)], max(0.003, s * 0.008)))
    marks = []
    for k in range(5):
        y0 = cy + s * (-0.28 + k * 0.11)
        x = cx - s * 0.32
        while x < cx + s * 0.32:
            if rng.random() < 0.25:
                lm = union(lm, line([(x, y0 + s * 0.01), (x, y0 + s * 0.10)], max(0.003, s * 0.008)))
                x += s * 0.03
                continue
            marks.append((x, y0 + s * (0.035 + 0.04 * rng.random()), s * 0.012 * (0.6 + rng.random()), s * 0.012 * (0.6 + rng.random())))
            x += s * (0.025 + 0.02 * rng.random())
    lm = union(lm, ells(marks))
    cv.over('#b8b4a8', lm * sm * 0.75 * lit)
    return sm


@wonder
def hz_palermo_stone():
    cv = FCanvas(84412)
    if ICON:
        cv.fill(texg(cv, rgrad(0.5, 0.35, 0.8, '#3a4a6a', '#0e1220'), 10, 0.1))
        cv.add('#fff0c8', blur(poly([(0.42, -0.05), (0.62, -0.05), (0.92, 0.95), (0.18, 0.95)]), 0.04) * 0.15)
        fm = palermo_slab_m(0.52, 0.54, 1.06)
        S(cv, sub(fm, palermo_slab_m(0.52, 0.54, 0.96)), '#e0b040', bv=0.012, gl=0.7, sh=0.4)
        palermo_slab(cv, 0.52, 0.54, 0.95)
        return fin(cv, 'gold', 'gold')
    rng = cv.rng
    cv.fill(texg(cv, vgrad('#8a96a4', '#5a6472', 0.0, 0.8), 12, 0.06))
    mm = rect(-0.18, 0.06, 1.18, 0.66)

    def mural(c):
        c.fill(texg(c, vgrad('#e8d4a4', '#d8bc84', 0.06, 0.66), 30, 0.12))
        c.over('#5a8ab0', band(0.56, 0.66) * 0.7)
        for x in np.arange(-0.14, 1.18, 0.16):
            c.over('#c8a46a', rect(x - 0.025, 0.12, x + 0.025, 0.50))
            c.over('#b08a52', rect(x - 0.04, 0.10, x + 0.04, 0.13))
        c.over('#3a3a40', union(rect(0.45, 0.16, 0.55, 0.50), ell(0.50, 0.16, 0.05, 0.03)))
        for row, y in enumerate((0.48, 0.545)):
            for k in range(8):
                x = 0.62 + k * 0.065 if row == 0 else -0.12 + k * 0.065
                c.over('#7a4a2a', quad(x, y, 0.045, -1 if row == 0 else 1, 'aurochs', 0.2))
        for x in (0.12, 0.24, 0.80, 0.94):
            c.over('#e8e0d0', union(ell(x, 0.40, 0.012), poly([(x - 0.02, 0.48), (x + 0.02, 0.48), (x + 0.012, 0.415), (x - 0.012, 0.415)])))
        c.img = np.clip(c.img * 0.7 + 0.3 * C('#e2d0a8'), 0, 1)
    inside(cv, mm, mural)
    D(cv, sub(rect(-0.20, 0.04, 1.20, 0.68), mm), '#4a5260', bv=0.006)
    D(cv, rect(XMIN - 0.05, 0.80, XMAX + 0.05, 1.05), texg(cv, vgrad('#4a505a', '#2a2e36', 0.8, 1.0), 25, 0.1), bv=0.003)
    cv.add('#fff0d0', blur(poly([(0.44, -0.05), (0.56, -0.05), (0.70, 0.84), (0.30, 0.84)]), 0.04) * 0.22)
    S(cv, rect(0.34, 0.66, 0.66, 0.96), '#2a2e36', bv=0.012, gl=0.3, sh=0.5)
    palermo_slab(cv, 0.50, 0.46, 0.46)
    gc = rect(0.33, 0.18, 0.67, 0.66)
    cv.add('#cfe6ff', gc * 0.06)
    cv.over('#e8f4ff', edge(gc, 0.003) * 0.8)
    cv.add('#ffffff', poly([(0.36, 0.20), (0.40, 0.20), (0.36, 0.40)]) * 0.2)
    return fin(cv, 'gold', 'gold')


@scene
def hz_governors_residence():
    cv = FCanvas(84413)
    K.sky(cv, 'noon', horizon=0.82, clouds=0.2)
    stone = '#eee4cc'
    S(cv, rect(0.12, 0.38, 0.88, 0.80), tex(cv, stone, 20, 0.1), bv=0.012)
    S(cv, poly([(0.08, 0.39), (0.20, 0.25), (0.80, 0.25), (0.92, 0.39)]), tex(cv, '#c0603a', 30, 0.2), bv=0.014, gl=0.3)
    cv.mul(lines([((x, 0.26), (x - 0.02 * (x - 0.5) / 0.4, 0.38)) for x in np.arange(0.22, 0.80, 0.04)], mw(0.006, 0.003)) * poly([(0.08, 0.39), (0.20, 0.25), (0.80, 0.25), (0.92, 0.39)]), 0.25)
    for row, (a, b_) in enumerate(((0.43, 0.53), (0.62, 0.74))):
        for x in (0.18, 0.28, 0.72, 0.82):
            sash(cv, x - 0.025, a, x + 0.025, b_, glass='#3a3028', frame='#f4ecd8', bars=(0, 0))
            D(cv, rect(x - 0.045, a, x - 0.028, b_), '#5a7a4a', bv=0.003)
            D(cv, rect(x + 0.028, a, x + 0.045, b_), '#5a7a4a', bv=0.003)
    S(cv, rect(0.36, 0.44, 0.64, 0.49), stone, bv=0.008)
    S(cv, poly([(0.34, 0.445), (0.50, 0.39), (0.66, 0.445)]), stone, bv=0.01)
    D(cv, rect(0.44, 0.58, 0.56, 0.80), '#3a2418', bv=0.004)
    bn = poly([(0.465, 0.50), (0.535, 0.50), (0.535, 0.62), (0.50, 0.65), (0.465, 0.62)])
    S(cv, bn, '#6a2a8a', bv=0.008, gl=0.3, sh=0.3)
    cv.over('#e0b040', union(rect(0.465, 0.50, 0.535, 0.51), star(0.50, 0.56, 0.02, 5, 0.45)) * bn)
    for x in (0.39, 0.45, 0.55, 0.61):
        S(cv, rect(x - 0.016, 0.49, x + 0.016, 0.80), stone, bv=0.012, gl=0.4, sh=0.3)
    cv.over(texg(cv, full3('#d8c8a0'), 40, 0.2), band(0.80, 1.1))
    cv.mul(lines([((x, 0.80), (0.5 + (x - 0.5) * 1.6, 1.0)) for x in np.arange(0.0, 1.05, 0.08)], mw(0.006, 0.003)) * band(0.80, 1.1), 0.2)
    S(cv, rects([(-0.1, 0.88, 0.36, 0.93), (0.64, 0.88, 1.1, 0.93)]), stone, bv=0.008, sh=0.3)
    for x in (0.08, 0.92):
        K.tree(cv, x, 0.88, 0.40, kind='pine', leaf='#3a6a3a')
    return fin(cv, 'bronze')


@scene
def hz_post_house():
    cv = FCanvas(84414)
    K.sky(cv, 'noon', horizon=0.62, clouds=0.15)
    K.land(cv, '#d8b070', 0.62, haze_col='#f0e0b8', haze=0.3)
    sand = '#c8985a'
    S(cv, rect(0.06, 0.30, 0.50, 0.56), tex(cv, sand, 20, 0.15), bv=0.012)
    S(cv, rect(0.04, 0.28, 0.52, 0.31), lighten(sand, 0.1), bv=0.006)
    S(cv, union(rect(0.18, 0.40, 0.34, 0.66), ell(0.26, 0.40, 0.08, 0.06)), '#5a3a20', bv=0.008, gl=0.2, sh=0.2)
    cv.mul(lines([((x, 0.36), (x, 0.66)) for x in (0.22, 0.26, 0.30)], mw(0.006, 0.003)) * union(rect(0.18, 0.40, 0.34, 0.66), ell(0.26, 0.40, 0.08, 0.06)), 0.35)
    wl = union(rect(-0.1, 0.50, 0.60, 0.68), *[rect(x, 0.47, x + 0.04, 0.51) for x in np.arange(-0.08, 0.60, 0.07)])
    S(cv, wl, tex(cv, darken(sand, 0.05), 20, 0.15), bv=0.01)
    S(cv, union(rect(0.38, 0.52, 0.54, 0.68), ell(0.46, 0.52, 0.08, 0.06)), '#3a2414', bv=0.008, depth=-1, gl=0.1, sh=0)
    cv.over('#d8b070', poly([(0.40, 0.68), (0.54, 0.68), (1.1, 0.86), (1.1, 0.96), (0.30, 0.74)]) * 0.6)
    hz_ = horse(cv, 0.74, 0.88, 0.20, d=1, col='#5a2e14', mane='#1a0e06', pose='gallop', tail='stream', flow=1.0, lift=0.02)
    wx, wy = hz_['withers']
    b, hc, hr = man(cv, wx - 0.03, wy + 0.06, 0.22, 1, '#d8402a', skin='#c8885e', legc='#4a3a2a', legs=([(0.08, 0.30), (0.14, 0.10)], [(0.10, 0.30), (0.16, 0.10)]),
                    arms=([(0.12, 0.56), (0.24, 0.52)], [(0.14, 0.55), (0.26, 0.50)]), expr='calm', hair='short', hairc='#1a1410', lean=0.5)
    cl = poly([(hc[0] - 0.03, hc[1] + 0.03), (hc[0] - 0.02, hc[1] + 0.06), (hc[0] - 0.20, hc[1] + 0.10), (hc[0] - 0.24, hc[1] + 0.02)])
    S(cv, cl, '#c8302a', bv=0.01, gl=0.3, sh=0.3)
    D(cv, ell(hc[0], hc[1] - hr * 0.55, hr * 1.05, hr * 0.6) * band(-1, hc[1] - hr * 0.3), '#e8dcc0', bv=0.004)
    cv.over('#e8d0a0', blur(ells([(0.56, 0.86, 0.05, 0.02), (0.50, 0.84, 0.04, 0.018)]), 0.01) * 0.6)
    return fin(cv, 'bronze')


def seal_impression(cv, x, y, r, clay='#c8925a'):
    """Round seal impression of a hero between two rearing beasts (Achaemenid style), in low relief."""
    S(cv, ell(x, y, r), darken(clay, 0.08), bv=r * 0.15, depth=-1, gl=0.2, sh=0)
    rel = lighten(clay, 0.06)
    hero = union(ell(x, y - r * 0.50, r * 0.11), poly([(x - r * 0.13, y - r * 0.38), (x + r * 0.13, y - r * 0.38), (x + r * 0.2, y + r * 0.62), (x - r * 0.2, y + r * 0.62)]),
                 line([(x - r * 0.12, y - r * 0.30), (x - r * 0.42, y - r * 0.22)], r * 0.09), line([(x + r * 0.12, y - r * 0.30), (x + r * 0.42, y - r * 0.22)], r * 0.09),
                 rect(x - r * 0.08, y - r * 0.68, x + r * 0.08, y - r * 0.58))
    beasts = Z()
    for sg in (-1, 1):
        bx = x + sg * r * 0.58
        beasts = union(beasts, ellp(bx, y + r * 0.08, r * 0.14, r * 0.36, -sg * 20), ell(bx + sg * 0.0 - sg * r * 0.08, y - r * 0.28, r * 0.12),
                       line([(bx - sg * r * 0.08, y - r * 0.10), (x + sg * r * 0.45, y - r * 0.22)], r * 0.07),
                       line([(bx, y + r * 0.40), (bx - sg * r * 0.05, y + r * 0.70)], r * 0.08), line([(bx + sg * r * 0.08, y + r * 0.38), (bx + sg * r * 0.12, y + r * 0.70)], r * 0.08),
                       line([(bx + sg * r * 0.12, y + r * 0.30), (bx + sg * r * 0.30, y + r * 0.10), (bx + sg * r * 0.26, y - r * 0.05)], r * 0.04))
    D(cv, union(hero, beasts) * ell(x, y, r * 0.95), rel, bv=r * 0.06, gl=0.3)


def wedges(cv, x0, y0, x1, y1, rows, clip, rng, size=0.02):
    m = Z()
    for r_ in range(rows):
        y = y0 + (y1 - y0) * (r_ + 0.5) / rows
        x = x0
        while x < x1:
            if rng.random() < 0.8:
                s = size * (0.7 + 0.5 * rng.random())
                if rng.random() < 0.6:
                    m = union(m, poly([(x, y - s * 0.6), (x + s * 0.5, y - s * 0.6), (x + s * 0.25, y - s * 0.1)]), line([(x + s * 0.25, y - s * 0.3), (x + s * 0.25, y + s * 0.6)], max(0.002, s * 0.2)))
                else:
                    m = union(m, poly([(x, y), (x + s * 0.55, y - s * 0.3), (x + s * 0.55, y + s * 0.3)]), line([(x + s * 0.4, y), (x + s * 1.1, y)], max(0.002, s * 0.2)))
            x += size * (0.9 + 0.6 * rng.random())
    cv.add('#f0d0a0', shift(m, 0.003, 0.004) * (1 - m) * clip * 0.5)
    cv.mul(m * clip, 0.5)


@wonder
def hz_persepolis_fortification_archive():
    cv = FCanvas(84415)
    if ICON:
        cv.fill(texg(cv, rgrad(0.5, 0.45, 0.85, '#2a3e7a', '#0a1028'), 12, 0.15))
        cv.add('#4a6ac8', blur(ell(0.5, 0.5, 0.35), 0.05) * 0.25)
        tab = rrect(0.20, 0.16, 0.84, 0.86, 0.12)
        S(cv, tab, rgrad(0.44, 0.40, 0.5, '#d8a46a', '#a8723e'), bv=0.08, gl=0.35, sh=0.5)
        wedges(cv, 0.28, 0.22, 0.76, 0.42, 3, tab, cv.rng, size=0.035)
        seal_impression(cv, 0.52, 0.64, 0.17)
        return fin(cv, 'gold', 'gold')
    _persepolis_splash(cv)
    return fin(cv, 'gold', 'gold')


def _persepolis_splash(cv):
    rng = cv.rng
    brick_fill(cv, band(-0.1, 0.80), '#c49a62', mortar='#dcc090', bh=0.04, bw=0.10, k=0.3, bv=0.0, sh=0, ol=0)
    dw = rect(0.74, 0.14, 1.0, 0.80)

    def terrace(c):
        c.fill(vgrad('#3a7ad0', '#bfe0f2', 0.14, 0.60))
        c.over('#c8b088', band(0.60, 0.9))
        c.over('#a89068', band(0.58, 0.62))
        for x in (0.78, 0.86, 0.94, 1.02):
            c.shape(rect(x - 0.008, 0.20, x + 0.008, 0.60), '#e8dcc4', bevel=0.004, gloss=0.3, shadow=0.2, outline=0.4, ow=0.003)
            c.shape(union(rect(x - 0.03, 0.185, x + 0.03, 0.20), ell(x - 0.03, 0.19, 0.012), ell(x + 0.03, 0.19, 0.012)), '#d8c8a8', bevel=0.003, gloss=0.3, shadow=0.2, outline=0.4, ow=0.003)
    inside(cv, dw, terrace)
    D(cv, sub(rect(0.72, 0.12, 1.02, 0.80), dw), '#a8804a', bv=0.006)
    cv.add('#fff0c8', blur(poly([(0.74, 0.14), (1.0, 0.14), (0.86, 1.05), (0.30, 1.05)]), 0.04) * 0.18)
    for y in (0.22, 0.36, 0.50, 0.64):
        S(cv, rect(XMIN - 0.05, y, 0.30, y + 0.018), '#7a5430', bv=0.004, gl=0.3, sh=0.4)
        x = XMIN + 0.02
        while x < 0.28:
            for k in range(int(rng.integers(2, 5))):
                D(cv, rrect(x, y - 0.022 - k * 0.018, x + 0.045, y - 0.004 - k * 0.018, 0.006), mix('#d8a46a', '#b07a40', rng.random()), bv=0.004)
            x += 0.055
    D(cv, rect(XMIN - 0.05, 0.80, XMAX + 0.05, 1.05), texg(cv, vgrad('#b08a58', '#7a5c36', 0.8, 1.0), 25, 0.15), bv=0.003)
    sk = '#c08a5e'
    for (x, d, robe, hat, hc_, task) in ((0.14, 1, '#2a4a9a', 'cap', '#e8e0d0', 'press'), (0.34, 1, '#f2ead8', 'cap', '#2a4a9a', 'roll'), (0.56, -1, '#c8a040', 'cap', '#f2ead8', 'press')):
        b, h_ = sitting(cv, x, 0.92, 0.36, d, robe, sk, arms=([(x + d * 0.08, 0.80), (x + d * 0.12, 0.76)], [(x + d * 0.09, 0.81), (x + d * 0.14, 0.77)]),
                        legc=robe, shoe='#5a3a20', expr='calm', hair='short', hairc='#1a1410', beard='full', beardc='#1a1410')
        hx, hy = (x + d * 0.035 * 0.36, 0.92 - 0.6 * 0.36)
        D(cv, rect(hx - 0.022, hy - 0.075, hx + 0.022, hy - 0.035), hc_, bv=0.004)
        tx = x + d * 0.14
        D(cv, rrect(tx - 0.03, 0.765, tx + 0.03, 0.80, 0.006), '#d8a46a', bv=0.004)
        if task == 'roll':
            S(cv, rect(tx - 0.012, 0.745, tx + 0.012, 0.765), '#3a5ab0', bv=0.004, gl=0.6, sh=0.2)
        else:
            S(cv, line([(tx, 0.77), (tx + d * 0.02, 0.73)], 0.004), '#6a4a2a', bv=0.002, sh=0.2)
    for (x, load) in ((0.66, 'jar'), (0.86, 'sack')):
        hx_, hy_ = x + (0.015 + 0.15 * 0.17) * 0.42, 0.98 - (0.865 - 0.15 * 0.05) * 0.42
        if load == 'jar':
            jm = union(ellp(hx_ - 0.075, hy_ - 0.01, 0.045, 0.075, -35), rect(hx_ - 0.045, hy_ - 0.10, hx_ - 0.025, hy_ - 0.07))
            S(cv, jm, '#b0603a', bv=0.02, gl=0.4, sh=0.3)
        else:
            S(cv, ellp(hx_ - 0.08, hy_ + 0.07, 0.065, 0.075, -15), '#d8c49a', bv=0.025, gl=0.2, sh=0.3)
        b, hc, hr = man(cv, x, 0.98, 0.42, 1, '#d8c8a8', skin=sk, legc='#8a6a4a', arms=([(-0.04, 0.70), (-0.08, 0.80)], [(0.02, 0.64), (-0.06, 0.76)]),
                        expr='calm', hair='short', hairc='#1a1410', beard='short', beardc='#1a1410', lean=0.15)


@scene
def hz_muniment_room():
    cv = FCanvas(84416)
    cv.fill(texg(cv, vgrad('#6a6660', '#2e2c28', 0.0, 0.85), 10, 0.2))
    courses(cv, band(-0.1, 0.85), '#6a6660', ch=0.07, k=0.3, cw=0.16)
    D(cv, rect(-0.1, 0.85, 1.1, 1.1), texg(cv, vgrad('#4a3a2a', '#2a2018', 0.85, 1.0), 20, 0.15), bv=0.003)
    oak = '#5a3a20'
    lid = poly([(0.12, 0.48), (0.88, 0.48), (0.84, 0.16), (0.16, 0.16)])
    S(cv, lid, grain_field(cv, oak, 120, vertical=False, k=0.2), bv=0.012, gl=0.25, sh=0.3)
    S(cv, union(poly([(0.24, 0.48), (0.28, 0.48), (0.27, 0.16), (0.23, 0.16)]), poly([(0.72, 0.48), (0.76, 0.48), (0.77, 0.16), (0.73, 0.16)])), '#5a5e66', bv=0.006, gl=0.5)
    S(cv, poly([(0.14, 0.50), (0.86, 0.50), (0.86, 0.58), (0.14, 0.58)]), '#1a120c', bv=0.004, depth=-1, sh=0)
    for i in range(5):
        x = 0.24 + i * 0.13
        S(cv, rrect(x - 0.06, 0.44 + 0.01 * (i % 2), x + 0.06, 0.53 + 0.01 * (i % 2), 0.04), '#f2e6c8', bv=0.03, gl=0.3, sh=0.3)
        S(cv, ell(x + 0.055, 0.485 + 0.01 * (i % 2), 0.018, 0.04), '#e2d2b0', bv=0.012, gl=0.3, sh=0.1)
    S(cv, rect(0.12, 0.54, 0.88, 0.90), grain_field(cv, oak, 120, vertical=False, k=0.2), bv=0.016, gl=0.3, sh=0.5)
    iron = '#5a5e66'
    S(cv, union(rect(0.22, 0.54, 0.27, 0.90), rect(0.73, 0.54, 0.78, 0.90), rect(0.12, 0.54, 0.88, 0.58), rect(0.12, 0.86, 0.88, 0.90)), iron, bv=0.008, gl=0.5, sh=0.2)
    D(cv, ells([(x, y, 0.009, 0.009) for x in (0.245, 0.755) for y in (0.62, 0.70, 0.78)]), '#9aa0a8', bv=0.004, gl=0.7)
    S(cv, rrect(0.44, 0.60, 0.56, 0.74, 0.012), iron, bv=0.01, gl=0.5, sh=0.3)
    D(cv, union(ell(0.50, 0.655, 0.014), rect(0.495, 0.655, 0.505, 0.70)), '#1a1a1a', bv=0.003)
    for (x, l_) in ((0.34, 0.20), (0.62, 0.16)):
        S(cv, line([(x, 0.52), (x + 0.01, 0.52 + l_)], 0.006), '#e0c060', bv=0.002, sh=0.2)
        wax_seal(cv, x + 0.01, 0.53 + l_ + 0.04, 0.045, '#b8202a', 'ring')
    return fin(cv, 'bronze')


def gothic_arch_m(cx, base, w, ys):
    """Pointed (two-centred) arch opening of width w from the base up to the springing line ys; the apex stands
    0.775 w above ys."""
    r = w * 0.85
    return union(rect(cx - w / 2, ys, cx + w / 2, base), inter(ell(cx + w / 2 - r, ys, r, r), ell(cx - w / 2 + r, ys, r, r)) * band(-1, ys + 0.001))


@wonder
def hz_archive_crown_of_aragon():
    cv = FCanvas(84417)
    if ICON:
        gold_stone = '#d8b070'
        cv.fill(tex(cv, gold_stone, 16, 0.15))
        courses(cv, band(-0.1, 1.1), gold_stone, ch=0.06, k=0.2, cw=0.14)
        outer = gothic_arch_m(0.5, 1.0, 0.58, 0.75)
        S(cv, outer, lighten(gold_stone, 0.1), bv=0.03, gl=0.3, sh=0.3)
        mid = gothic_arch_m(0.5, 1.0, 0.49, 0.75)
        S(cv, mid, darken(gold_stone, 0.08), bv=0.02, depth=-1, gl=0.2, sh=0)
        op = gothic_arch_m(0.5, 1.0, 0.40, 0.75)

        def shelves(c):
            c.fill(vgrad('#6a4424', '#2a1a0e', 0.4, 1.0))
            c.add('#ffcf7a', blur(ell(0.5, 0.62, 0.18, 0.2), 0.05) * 0.4)
            for y in (0.56, 0.70, 0.84, 0.98):
                x = 0.26
                while x < 0.74:
                    w_ = 0.022 + 0.012 * c.rng.random()
                    col = ['#7a2a1a', '#8a5a2a', '#5a3a1a', '#9a6a3a', '#6a1a14'][int(c.rng.integers(0, 5))]
                    c.shape(rect(x, y - 0.11 - 0.02 * c.rng.random(), x + w_, y), col, bevel=0.004, gloss=0.3, shadow=0.2, outline=0.4, ow=0.004)
                    x += w_ + 0.003
                c.shape(rect(0.24, y, 0.76, y + 0.012), '#4a2e18', bevel=0.003, gloss=0.3, shadow=0.3, outline=0.4, ow=0.004)
        inside(cv, op, shelves)
        sm = shield_m(0.50, 0.21, 0.20, 0.24)
        S(cv, sm, '#f0c040', bv=0.012, gl=0.6, sh=0.4)
        cv.over('#c8202a', union(*[rect(0.425 + k * 0.042, 0.09, 0.445 + k * 0.042, 0.34) for k in range(4)]) * shield_m(0.50, 0.21, 0.18, 0.22))
        return fin(cv, 'gold', 'gold')
    _aragon_splash(cv)
    return fin(cv, 'gold', 'gold')


def _aragon_splash(cv):
    rng = cv.rng
    gs = '#d8b070'
    cv.fill(texg(cv, vgrad('#e4c084', '#b88c50', 0.0, 0.9), 16, 0.12))
    D(cv, rect(XMIN - 0.05, 0.0, XMAX + 0.05, 0.08), tex(cv, '#c8a060', 20, 0.15), bv=0.006)
    for (y0, y1, w) in ((0.10, 0.30, 0.10), (0.38, 0.78, 0.16)):
        x = XMIN
        while x < XMAX:
            op = gothic_arch_m(x + w / 2, y1, w * 0.78, y0 + 0.02 + 0.775 * w * 0.78)
            S(cv, op, vgrad('#5a3a1e', '#2a1a0e', y0, y1), bv=0.01, depth=-1, gl=0.05, sh=0)
            S(cv, rect(x + w - 0.008, y0 + (y1 - y0) * 0.3, x + w + 0.008, y1), lighten(gs, 0.1), bv=0.006, gl=0.4, sh=0.3)
            x += w
        D(cv, rect(XMIN - 0.05, y1, XMAX + 0.05, y1 + 0.02), lighten(gs, 0.05), bv=0.004)
    S(cv, rect(XMIN - 0.05, 0.30, XMAX + 0.05, 0.36), tex(cv, gs, 20, 0.12), bv=0.008, gl=0.3, sh=0.4)
    for i, x in enumerate(np.arange(-0.18, 1.22, 0.24)):
        bm = poly([(x - 0.045, 0.36), (x + 0.045, 0.36), (x + 0.045, 0.56), (x, 0.60), (x - 0.045, 0.56)])
        S(cv, bm, '#f0c040', bv=0.006, gl=0.3, sh=0.4)
        cv.over('#c01e26', union(*[rect(x - 0.040 + k * 0.022, 0.36, x - 0.029 + k * 0.022, 0.60) for k in range(4)]) * bm)
    D(cv, rect(XMIN - 0.05, 0.78, XMAX + 0.05, 1.05), texg(cv, vgrad('#c8a068', '#8a6a3e', 0.78, 1.0), 25, 0.12), bv=0.003)
    st = poly([(XMIN - 0.05, 1.05), (XMIN - 0.05, 0.92), (0.62, 0.36), (0.74, 0.36), (0.20, 1.05)])
    S(cv, st, tex(cv, '#e2c088', 20, 0.12), bv=0.012, gl=0.3, sh=0.45)
    sm = Z()
    for k in range(18):
        t = k / 18.0
        xa = XMIN - 0.05 + (0.62 - XMIN + 0.05) * t
        ya = 0.92 + (0.36 - 0.92) * t
        sm = union(sm, line([(xa, ya), (xa + 0.12 + 0.13 * (1 - t), ya + 0.0)], 0.003))
    cv.mul(sm * st, 0.3)
    S(cv, poly([(0.20, 1.05), (0.74, 0.36), (0.78, 0.36), (0.26, 1.05)]), lighten(gs, 0.05), bv=0.008, gl=0.3, sh=0.4)
    sk = '#e2b08c'
    for (t, robe, hc_) in ((0.25, '#3a2a4a', '#2a1a10'), (0.50, '#7a2a1e', '#4a3020'), (0.74, '#2a3a5a', '#1a1410')):
        x = XMIN + (0.62 - XMIN) * t + 0.05
        base = 0.92 + (0.36 - 0.92) * t + 0.02
        s = 0.26 - 0.08 * t
        b, hc, hr = man(cv, x, base, s, 1, robe, skin=sk, legc=robe, arms=([(0.10, 0.62), (0.16, 0.70)], [(0.12, 0.60), (0.18, 0.68)]), legs=(None, None),
                        robe=[(-0.15, 0.0), (0.15, 0.0), (0.12, 0.5), (-0.12, 0.5)], robec=robe, expr='calm', hair='short', hairc=hc_)
        bx, by = hc[0] + s * 0.18, hc[1] + s * 0.30
        S(cv, union(rect(bx - s * 0.10, by - s * 0.16, bx + s * 0.10, by), rect(bx - s * 0.09, by - s * 0.24, bx + s * 0.09, by - s * 0.15)), '#7a4a26', bv=0.004, gl=0.3, sh=0.3)
    S(cv, poly([(0.92, 0.66), (1.12, 0.66), (1.10, 0.70), (0.94, 0.70)]), '#4a2c16', bv=0.006, gl=0.3, sh=0.4)
    S(cv, rect(1.00, 0.70, 1.04, 0.98), '#4a2c16', bv=0.006, sh=0.35)
    S(cv, poly([(0.92, 0.62), (1.02, 0.60), (1.12, 0.62), (1.12, 0.67), (1.02, 0.65), (0.92, 0.67)]), '#f2e6c8', bv=0.006, gl=0.2, sh=0.3)
    cv.mul(lines([((0.94, 0.64 - 0.0 + k * 0.008), (1.0, 0.625 + k * 0.008)) for k in range(3)] + [((1.04, 0.625 + k * 0.008), (1.10, 0.64 + k * 0.008)) for k in range(3)], 0.002), 0.4)
    b, hc, hr = man(cv, 1.16, 0.98, 0.44, -1, '#1e1a22', skin=sk, legc='#1e1a22', arms=([(0.10, 0.66), (0.18, 0.72)], [(0.14, 0.62), (0.24, 0.70)]), legs=(None, None),
                    robe=[(-0.16, 0.0), (0.16, 0.0), (0.13, 0.5), (-0.13, 0.5)], robec='#1e1a22', expr='calm', hair='bald', hairc='#6a5a4a', look=(1, 1))
    S(cv, poly([(0.98, 0.60), (1.07, 0.585), (1.08, 0.66), (0.99, 0.675)]), '#f6ecd0', bv=0.004, gl=0.2, sh=0.3)
    S(cv, line([(1.03, 0.67), (1.035, 0.73)], 0.003), '#e0c060', bv=0.001, sh=0.1)
    wax_seal(cv, 1.035, 0.75, 0.022, '#b8202a', 'ring', sh=0.25)


@scene
def hz_legation():
    cv = FCanvas(84418)
    K.sky(cv, 'day', horizon=0.86, clouds=0.25)
    st = '#efe4c8'
    S(cv, rect(0.06, 0.12, 0.94, 0.88), tex(cv, st, 20, 0.08), bv=0.012)
    D(cv, rect(0.04, 0.10, 0.96, 0.14), lighten(st, 0.05), bv=0.006)
    for row, (a, b_) in enumerate(((0.18, 0.32), (0.40, 0.54))):
        for x in (0.20, 0.40, 0.60, 0.80):
            sash(cv, x - 0.04, a, x + 0.04, b_, glass='#2a3a3a', frame='#f8f4ea', bars=(1, 2))
            D(cv, rect(x - 0.07, a, x - 0.045, b_), '#2a5a3a', bv=0.003)
            D(cv, rect(x + 0.045, a, x + 0.07, b_), '#2a5a3a', bv=0.003)
    S(cv, union(rect(0.42, 0.64, 0.58, 0.88), ell(0.50, 0.64, 0.08, 0.05)), '#1e3a2a', bv=0.01, gl=0.3, sh=0.2)
    D(cv, rect(0.495, 0.66, 0.505, 0.88), '#0e2018', bv=0.002)
    S(cv, rect(0.61, 0.70, 0.66, 0.74), '#e8c048', bv=0.006, gl=0.9, sh=0.3)
    S(cv, line([(0.50, 0.58), (0.62, 0.47)], 0.008), '#3a2a1a', bv=0.003, sh=0.3)
    fl = poly([(0.62, 0.47), (0.76, 0.43), (0.73, 0.47), (0.77, 0.51), (0.625, 0.53)])
    S(cv, fl, '#1e5a3a', bv=0.008, gl=0.3, sh=0.3)
    cv.over('#e8c048', poly([(0.62, 0.49), (0.75, 0.46), (0.75, 0.48), (0.62, 0.51)]) * fl)
    D(cv, rect(-0.1, 0.88, 1.1, 1.1), texg(cv, full3('#8a8478'), 40, 0.3), bv=0.003)
    cv.mul(blur(ell(0.20, 0.97, 0.18, 0.02), 0.01), 0.5)
    S(cv, wheel_m(0.10, 0.92, 0.07, 10), '#1e1e22', bv=0.004, sh=0.3)
    S(cv, wheel_m(0.30, 0.93, 0.06, 10), '#1e1e22', bv=0.004, sh=0.3)
    S(cv, spoly([(0.04, 0.88), (0.04, 0.72), (0.10, 0.68), (0.30, 0.68), (0.34, 0.76), (0.34, 0.88)]), '#1e4a30', bv=0.02, gl=0.5, sh=0.4)
    D(cv, rect(0.12, 0.72, 0.22, 0.80), '#3a4a4a', bv=0.006, gl=0.6)
    return fin(cv, 'bronze')


@scene
def hz_audience_hall():
    cv = FCanvas(84419)
    vx, vy = 0.5, 0.42
    cv.fill(vgrad('#8a1a1e', '#4a0a0e', 0.0, 1.0))
    bw = rect(0.34, 0.24, 0.66, 0.60)
    cv.over(texg(cv, vgrad('#a02028', '#6a1016', 0.24, 0.6), 12, 0.1), bw)
    cv.over(texg(cv, vgrad('#8a1a1e', '#5a0c12', 0, 1), 12, 0.1), poly([(-0.1, -0.1), (0.34, 0.24), (0.34, 0.60), (-0.1, 1.1)]))
    cv.over(texg(cv, vgrad('#8a1a1e', '#5a0c12', 0, 1), 12, 0.1), poly([(1.1, -0.1), (0.66, 0.24), (0.66, 0.60), (1.1, 1.1)]))
    cv.over('#e8d8b8', poly([(-0.1, -0.1), (1.1, -0.1), (0.66, 0.24), (0.34, 0.24)]) * 0.35)
    fl = poly([(-0.1, 1.1), (0.34, 0.60), (0.66, 0.60), (1.1, 1.1)])
    chk = ((np.floor((XN - 0.5) / np.maximum(YN - 0.42, 0.02) * 4) + np.floor(1 / np.maximum(YN - 0.42, 0.02) * 2)) % 2)[..., None]
    cv.over(np.clip(full3('#f2eee6') * (0.82 + 0.18 * chk), 0, 1), fl)
    cv.over('#c01a24', poly([(0.44, 0.60), (0.56, 0.60), (0.70, 1.1), (0.30, 1.1)]))
    cv.over('#e0b040', union(line([(0.44, 0.60), (0.30, 1.1)], 0.008), line([(0.56, 0.60), (0.70, 1.1)], 0.008)) * 0.8)
    pil = Z()
    for (xa, xb) in ((0.34, 0.0), (0.24, -0.12)):
        pass
    for t in (0.25, 0.55, 0.85):
        for sg in (-1, 1):
            xe = 0.5 + sg * (0.16 + 0.44 * t)
            ytop, ybot = 0.24 - 0.30 * t, 0.60 + 0.42 * t
            pil = union(pil, rect(xe - 0.012 * (1 + t), ytop, xe + 0.012 * (1 + t), ybot))
    S(cv, pil, '#e0b040', bv=0.006, gl=0.6, sh=0.3)
    S(cv, poly([(0.38, 0.26), (0.62, 0.26), (0.66, 0.32), (0.34, 0.32)]), '#c01a24', bv=0.01, gl=0.3, sh=0.4)
    D(cv, rect(0.34, 0.31, 0.66, 0.335), '#e0b040', bv=0.004, gl=0.6)
    cv.over('#a01018', poly([(0.36, 0.33), (0.40, 0.33), (0.38, 0.58), (0.35, 0.58)]))
    cv.over('#a01018', poly([(0.60, 0.33), (0.64, 0.33), (0.65, 0.58), (0.62, 0.58)]))
    th = union(rect(0.45, 0.40, 0.55, 0.56), ell(0.50, 0.40, 0.05, 0.04), rect(0.43, 0.50, 0.57, 0.53))
    S(cv, th, '#f0c040', bv=0.012, gl=0.7, sh=0.4)
    D(cv, rect(0.465, 0.42, 0.535, 0.50), '#c01a24', bv=0.006)
    S(cv, rect(0.42, 0.56, 0.58, 0.60), '#e8dcc8', bv=0.006)
    for t in (0.35, 0.80):
        for sg in (-1, 1):
            xe = 0.5 + sg * (0.10 + 0.30 * t)
            yb = 0.60 + 0.40 * t
            hh = 0.30 * (0.5 + t)
            S(cv, union(rect(xe - 0.006 * (1 + t), yb - hh, xe + 0.006 * (1 + t), yb), rect(xe - 0.03 * (1 + t), yb - hh, xe + 0.03 * (1 + t), yb - hh + 0.01 * (1 + t)),
                        rect(xe - 0.02 * (1 + t), yb - 0.01, xe + 0.02 * (1 + t), yb)), '#f0c040', bv=0.004, gl=0.7, sh=0.35)
            for dx in (-0.024, 0.0, 0.024):
                cx_ = xe + dx * (1 + t)
                S(cv, rect(cx_ - 0.003 * (1 + t), yb - hh - 0.035 * (1 + t), cx_ + 0.003 * (1 + t), yb - hh), '#f8f4e8', bv=0.002, sh=0.1)
                cv.glow(ell(cx_, yb - hh - 0.045 * (1 + t), 0.006 * (1 + t)), '#ffd060', 0.02, 1.0)
                cv.add('#fff4c0', ell(cx_, yb - hh - 0.045 * (1 + t), 0.004 * (1 + t)))
    return fin(cv, 'bronze')


def athena_m(cx, cy, s):
    """Helmeted Athena in profile facing right: head, neck, crested Corinthian helmet. Returns (face mask, helmet mask, crest mask)."""
    face = head_profile_m(cx, cy, s, d=1)
    helm = union(ell(cx - s * 0.02, cy - s * 0.16, s * 0.30, s * 0.22) * band(-1, cy - s * 0.04), poly([(cx + s * 0.10, cy - s * 0.16), (cx + s * 0.34, cy - s * 0.12), (cx + s * 0.30, cy - s * 0.06), (cx + s * 0.10, cy - s * 0.08)]),
                 poly([(cx - s * 0.30, cy - s * 0.10), (cx - s * 0.26, cy + s * 0.18), (cx - s * 0.16, cy + s * 0.10), (cx - s * 0.18, cy - s * 0.08)]))
    crest = poly(cr([(cx - s * 0.20, cy - s * 0.34), (cx + s * 0.02, cy - s * 0.52), (cx + s * 0.16, cy - s * 0.46), (cx - s * 0.04, cy - s * 0.36), (cx - s * 0.36, cy - s * 0.16),
                     (cx - s * 0.46, cy + s * 0.04), (cx - s * 0.40, cy - s * 0.20)], 4, True))
    return face, helm, crest


@wonder
def hz_capstone_seal():
    cv = FCanvas(84420)
    if ICON:
        field(cv, '#4a1a1e', '#14060a')
        cx, cy, r = 0.53, 0.53, 0.36
        teeth = union(*[ell(cx + (r + 0.012) * math.cos(a), cy + (r + 0.012) * math.sin(a), 0.016) for a in np.linspace(0, 2 * math.pi, 44, endpoint=False)])
        S(cv, union(ell(cx, cy, r + 0.004), teeth), '#e0b040', bv=0.02, gl=0.7, sh=0.45)
        S(cv, ell(cx, cy, r * 0.88), vgrad('#a82030', '#5a0e18', cy - r, cy + r), bv=0.02, depth=-1, gl=0.3, sh=0)
        ivory = '#f2e8d2'
        face, helm, crest = athena_m(cx - 0.06, cy - 0.04, 0.42)
        D(cv, crest * ell(cx, cy, r * 0.86), ivory, bv=0.012, gl=0.4)
        D(cv, face * ell(cx, cy, r * 0.86), ivory, bv=0.016, gl=0.4)
        D(cv, helm * ell(cx, cy, r * 0.86), lighten(ivory, 0.05), bv=0.014, gl=0.5)
        ox, oy = cx - 0.035, cy - 0.255
        owl = union(ell(ox, oy, 0.028, 0.036), poly([(ox - 0.026, oy - 0.02), (ox - 0.02, oy - 0.05), (ox - 0.008, oy - 0.028)]),
                    poly([(ox + 0.026, oy - 0.02), (ox + 0.02, oy - 0.05), (ox + 0.008, oy - 0.028)]))
        D(cv, owl, '#e0b040', bv=0.008, gl=0.6)
        cv.mul(ells([(ox - 0.011, oy - 0.008, 0.007, 0.007), (ox + 0.011, oy - 0.008, 0.007, 0.007)]), 0.6)
        D(cv, poly([(cx + 0.15, cy + 0.12), (cx + 0.21, cy + 0.02), (cx + 0.27, cy + 0.12)]), '#e0b040', bv=0.008, gl=0.6)
        D(cv, union(line([(cx + 0.24, cy + 0.12), (cx + 0.245, cy - 0.06)], mw(0.012, 0.005)), *[leaf_m(cx + 0.245, cy - 0.06, 0.06, 0.02, a) for a in (-160, -120, -60, -20)]), '#e0b040', bv=0.006, gl=0.6)
        rib = poly([(cx - 0.22, cy + 0.20), (cx + 0.22, cy + 0.20), (cx + 0.26, cy + 0.27), (cx + 0.20, cy + 0.26), (cx - 0.20, cy + 0.26), (cx - 0.26, cy + 0.27)])
        D(cv, rib, ivory, bv=0.008, gl=0.4)
        return fin(cv, 'silver', 'silver')
    _vienna_splash(cv)
    return fin(cv, 'silver', 'silver')


def globe(cv, x, base, r, stand='#8a5a2a'):
    S(cv, union(rect(x - 0.006, base - r * 1.2, x + 0.006, base), rect(x - r * 0.5, base - 0.012, x + r * 0.5, base)), stand, bv=0.004, gl=0.4, sh=0.3)
    cy = base - r * 1.5
    S(cv, ell(x, cy, r), rgrad(x - r * 0.3, cy - r * 0.3, r * 1.3, '#f2e2b8', '#a8865a'), bv=r * 0.4, gl=0.4, sh=0.35)
    n = noise(cv.rng, 30, 2)
    cv.over('#8a6a3a', np.clip((n - 0.55) * 6, 0, 1) * ell(x, cy, r * 0.95) * 0.5)
    cv.mul(union(ring(x, cy, r * 0.5, r, 0.002), line([(x - r, cy), (x + r, cy)], 0.002)) * ell(x, cy, r), 0.35)
    S(cv, arc(x, cy, r * 1.12, r * 1.12, 120, 420, 0.006), '#c8a040', bv=0.002, gl=0.7, sh=0.2)


def _vienna_splash(cv):
    rng = cv.rng
    pg = '#b8cfae'
    cv.fill(texg(cv, vgrad('#c4d8ba', '#9ab490', 0.0, 0.85), 12, 0.06))
    for x in np.arange(XMIN, XMAX, 0.20):
        for (a, b_) in ((0.06, 0.40), (0.48, 0.80)):
            D(cv, rect(x + 0.02, a, x + 0.18, b_), lighten(pg, 0.06), bv=0.006)
            cv.over('#d8b048', edge(rect(x + 0.025, a + 0.005, x + 0.175, b_ - 0.005), 0.002) * 0.8)
    D(cv, rect(XMIN - 0.05, 0.42, XMAX + 0.05, 0.46), '#d8b048', bv=0.004, gl=0.6)
    for x in (-0.24, -0.02):
        wm = union(rect(x, 0.08, x + 0.16, 0.74), ell(x + 0.08, 0.08, 0.08, 0.05))

        def garden(c, x=x):
            c.fill(vgrad('#8ab8e0', '#e0ecf2', 0.04, 0.45))
            c.over('#6a9a4a', band(0.45, 0.8))
            for k in range(4):
                c.over('#3a6a2a', line([(x - 0.05, 0.50 + k * 0.06), (x + 0.22, 0.50 + k * 0.06)], 0.012))
                c.over('#e8d8b0', line([(x - 0.05, 0.53 + k * 0.06), (x + 0.22, 0.53 + k * 0.06)], 0.006))
            for xx in (x + 0.03, x + 0.13):
                c.over('#2a5a2a', union(rect(xx - 0.004, 0.36, xx + 0.004, 0.46), ell(xx, 0.33, 0.025, 0.06)))
            c.over('#cfe8f8', ell(x + 0.08, 0.47, 0.02, 0.01))
        inside(cv, wm, garden)
        S(cv, sub(union(rect(x - 0.015, 0.07, x + 0.175, 0.75), ell(x + 0.08, 0.07, 0.095, 0.06)), wm), '#f2ece0', bv=0.006, gl=0.3, sh=0.3)
        cv.over('#f2ece0', union(rect(x + 0.077, 0.03, x + 0.083, 0.74), rect(x, 0.30, x + 0.16, 0.306), rect(x, 0.52, x + 0.16, 0.526)) * wm)
    picture(cv, 0.40, 0.08, 0.56, 0.36, lambda c, m, a, b, cc, d: (c.over(vgrad('#3a3a4a', '#1e1e28', b, d), m),
            c.over('#ecd0b8', ell((a + cc) / 2, b + (d - b) * 0.32, (cc - a) * 0.16, (d - b) * 0.12) * m),
            c.over('#f2eee6', ell((a + cc) / 2, b + (d - b) * 0.18, (cc - a) * 0.2, (d - b) * 0.1) * m),
            c.over('#5a7ac8', ell((a + cc) / 2, d, (cc - a) * 0.42, (d - b) * 0.48) * m)), fcol='#d8b048', fw=0.014)

    def omap(c, m, a, b, cc, d):
        c.over('#efe2c0', m)
        w_, h_ = cc - a, d - b
        c.over('#a8c8d8', poly([(a + w_ * 0.0, b + h_ * 0.55), (a + w_ * 0.45, b + h_ * 0.60), (a + w_ * 0.70, b + h_ * 0.48), (a + w_ * 1.0, b + h_ * 0.52),
                                 (cc, d), (a, d)]) * m)
        c.over('#a8c8d8', ell(a + w_ * 0.72, b + h_ * 0.30, w_ * 0.16, h_ * 0.08) * m)
        c.over('#8a6a3a', lines([((a + w_ * 0.2, b + h_ * 0.2), (a + w_ * 0.4, b + h_ * 0.4)), ((a + w_ * 0.5, b + h_ * 0.15), (a + w_ * 0.6, b + h_ * 0.42))], 0.002) * m)
    picture(cv, 0.62, 0.10, 0.84, 0.30, omap, fcol='#8a6a3a', fw=0.008)
    picture(cv, 1.00, 0.10, 1.20, 0.30, omap, fcol='#8a6a3a', fw=0.008)
    D(cv, rect(XMIN - 0.05, 0.80, XMAX + 0.05, 1.05), texg(cv, vgrad('#9a7048', '#6a4a2c', 0.8, 1.0), 25, 0.12), bv=0.003)
    globe(cv, 0.62, 0.80, 0.055)
    globe(cv, 1.18, 0.80, 0.05)
    S(cv, poly([(0.84, 0.50), (1.02, 0.46), (1.04, 0.62), (0.86, 0.66)]), '#f4ead0', bv=0.006, gl=0.2, sh=0.4)
    sc = Z()
    for k in range(6):
        y0 = 0.505 + k * 0.024
        pts = [(0.87 + 0.15 * t, y0 - 0.006 * t + 0.008 * math.sin(t * 18 + k)) for t in np.linspace(0, 1, 30)]
        sc = union(sc, line(pts, 0.0028))
        sc = union(sc, ells([(0.88 + 0.13 * rng.random(), y0 - 0.008, 0.002, 0.002) for _ in range(3)]))
    cv.over('#2a1e14', sc * 0.85)
    S(cv, rect(0.93, 0.64, 0.96, 0.84), '#5a3a20', bv=0.004, sh=0.3)
    b, hc, hr = man(cv, 1.10, 0.97, 0.50, -1, '#2a2a3a', skin='#ecc0a0', legc='#e8e0d0', arms=([(0.06, 0.58), (0.08, 0.44)], [(0.18, 0.80), (0.30, 0.86)]),
                    expr='calm', hair='wig', hairc='#e8e4dc')
    blue = '#2a4a8a'
    for row, (y, s) in enumerate(((0.76, 0.30), (0.95, 0.40))):
        S(cv, rect(XMIN - 0.05, y, 0.78, y + 0.03), '#6a4426', bv=0.006, gl=0.3, sh=0.4)
        for i, x in enumerate(np.arange(-0.18 + row * 0.06, 0.74, 0.20 + row * 0.04)):
            S(cv, poly([(x + 0.01, y - 0.004), (x + 0.10, y - 0.004), (x + 0.11, y + 0.012), (x + 0.0, y + 0.012)]), '#f6f0e0', bv=0.002, sh=0.2, ow=0.003)
            cv.over('#3a2a1a', line([(x + 0.02 + 0.07 * t, y + 0.002 + 0.004 * math.sin(t * 20)) for t in np.linspace(0, 1, 12)], 0.002) * 0.7)
            back_view(cv, x + 0.05, y + 0.06 * s / 0.3, s * 0.62, blue, hairc='#ece8e0', skin='#ecc4a6', wig=True, collar='#f6f2ea')


@scene
def hz_conference_hall():
    cv = FCanvas(84421)
    cv.fill(texg(cv, vgrad('#c8b898', '#8a7a5a', 0.0, 0.5), 10, 0.08))
    for x in np.arange(-0.1, 1.1, 0.12):
        cv.mul(rect(x, 0.0, x + 0.006, 0.5), 0.2)
    S(cv, ell(0.5, 0.17, 0.085), '#c8a040', bv=0.02, gl=0.7, sh=0.4)
    D(cv, ell(0.5, 0.17, 0.068), '#fbf8ee', bv=0.008, depth=-1)
    tk = Z()
    for k in range(12):
        a = 2 * math.pi * k / 12
        tk = union(tk, line([(0.5 + 0.052 * math.cos(a), 0.17 + 0.052 * math.sin(a)), (0.5 + 0.062 * math.cos(a), 0.17 + 0.062 * math.sin(a))], mw(0.008, 0.003)))
    cv.over('#1a1a1a', union(tk, line([(0.5, 0.17), (0.5, 0.13)], mw(0.01, 0.004)), line([(0.5, 0.17), (0.53, 0.18)], mw(0.01, 0.004))))
    S(cv, rect(-0.1, 0.30, 1.1, 0.40), '#5a3a20', bv=0.008, gl=0.3, sh=0.4)
    S(cv, rect(0.18, 0.28, 0.82, 0.33), '#2a5a3a', bv=0.008, gl=0.3, sh=0.4)
    S(cv, rect(0.20, 0.33, 0.80, 0.40), '#6a4426', bv=0.008, gl=0.3)
    D(cv, rect(-0.1, 0.40, 1.1, 1.1), texg(cv, vgrad('#6a3a2a', '#3a2016', 0.4, 1.0), 25, 0.12), bv=0.003)
    for (r_, ry, w) in ((0.30, 0.10, 0.045), (0.44, 0.16, 0.05), (0.58, 0.22, 0.055)):
        dk = sub(ell(0.5, 0.42, r_ + w, ry + w * 0.6), ell(0.5, 0.42, r_, ry)) * band(0.44, 1.1)
        S(cv, dk, '#5a3820', bv=0.01, gl=0.3, sh=0.4)
        top = sub(ell(0.5, 0.42, r_ + w * 0.8, ry + w * 0.45), ell(0.5, 0.42, r_ + w * 0.1, ry + w * 0.05)) * band(0.44, 1.1)
        cv.over('#2a6a3a', top * 0.9)
        for a in np.linspace(15, 165, 7):
            t = math.radians(a)
            x, y = 0.5 + (r_ + w * 0.45) * math.cos(t), 0.42 + (ry + w * 0.25) * math.sin(t)
            S(cv, rect(x - 0.012, y - 0.014, x + 0.012, y), '#fbfaf4', bv=0.003, gl=0.2, sh=0.25, ow=0.004)
            D(cv, ell(x + 0.02, y - 0.004, 0.006), '#c8a040', bv=0.003, gl=0.7)
    return fin(cv, 'steel')


def kilo_bells(cv, x, base, s):
    """The kilogram cylinder under its triple glass bells, on a small stand."""
    S(cv, rect(x - s * 0.55, base - s * 0.08, x + s * 0.55, base), '#5a6070', bv=s * 0.04, gl=0.5, sh=0.35)
    S(cv, rect(x - s * 0.14, base - s * 0.40, x + s * 0.14, base - s * 0.08), '#e4e8ee', bv=s * 0.1, gl=0.9, sh=0.3)
    for k, (w, h) in enumerate(((0.34, 0.62), (0.42, 0.78), (0.50, 0.94))):
        bell = union(rect(x - s * w, base - s * h * 0.75, x + s * w, base - s * 0.08), ell(x, base - s * h * 0.75, s * w, s * h * 0.25) * band(-1, base - s * h * 0.75))
        cv.add('#cfe6ff', bell * 0.04)
        cv.over('#f4faff', edge(bell, 0.002) * 0.7)
        cv.add('#ffffff', ellp(x - s * w * 0.6, base - s * h * 0.5, s * 0.03, s * h * 0.2, 0) * bell * 0.35)
    S(cv, union(ell(x, base - s * 1.02, s * 0.06), rect(x - s * 0.02, base - s * 0.98, x + s * 0.02, base - s * 0.93)), '#e8eef4', bv=s * 0.03, gl=0.8, sh=0.2)


@wonder
def hz_pavillon_de_breteuil():
    cv = FCanvas(84422)
    if ICON:
        field(cv, '#24407a', '#08122c', cy=0.40)
        cv.glow(ell(0.68, 0.40, 0.16), '#7aa8ff', 0.06, 0.3)
        kilo_bells(cv, 0.68, 0.62, 0.40)
        f = T(0.38, 0.84, 20)
        bar = poly(TP(f, [(-0.34, -0.035), (0.26, -0.035), (0.26, 0.035), (-0.34, 0.035)]))
        cv.mul(blur(shift(bar, 0.012, 0.02), 0.015), 0.5)
        S(cv, bar, hgrad('#f4f6f8', '#8a929c', 0.1, 0.7), bv=0.02, gl=0.9, sh=0.0)
        cv.mul(poly(TP(f, [(-0.34, -0.006), (0.26, -0.006), (0.26, 0.006), (-0.34, 0.006)])), 0.35)
        ex, ey = f(0.26, 0.0)
        xm = union(*[rot(rect(ex - 0.06, ey - 0.015, ex + 0.06, ey + 0.015), a, ex, ey) for a in (45, -45)])
        S(cv, xm, '#dfe4ea', bv=0.012, gl=0.8, sh=0.2)
        return fin(cv, 'gold', 'gold')
    _breteuil_splash(cv)
    return fin(cv, 'gold', 'gold')


def _breteuil_splash(cv):
    rng = cv.rng
    cv.fill(vgrad('#8aaed0', '#f2dcb8', 0.0, 0.42))
    cv.over('#c8b4a4', rects([(x, 0.40 - 0.03 * rng.random(), x + 0.035, 0.44) for x in np.arange(XMIN, 0.20, 0.04)]) * 0.7)
    cv.over('#b8a8a0', poly([(-0.12, 0.33), (-0.10, 0.25), (-0.085, 0.33)]) * 0.8)
    cv.over('#6a9ac0', poly([(XMIN - 0.05, 0.445), (0.30, 0.44), (0.30, 0.46), (XMIN - 0.05, 0.47)]))
    hill = poly([(XMIN - 0.05, 0.45), (0.3, 0.44), (0.7, 0.42), (XMAX + 0.05, 0.40), (XMAX + 0.05, 0.62), (XMIN - 0.05, 0.62)], soft=1.5)
    cv.over(texg(cv, vgrad('#8a9a5a', '#5a6a3a', 0.4, 0.62), 14, 0.2), hill)
    for x in np.arange(XMIN + 0.02, XMAX, 0.07):
        if 0.24 < x < 0.76:
            continue
        K.tree(cv, x, 0.60 - 0.02 * rng.random(), 0.16 + 0.06 * rng.random(), leaf=['#d8902a', '#c8602a', '#e8b040', '#9a8a3a'][int(rng.integers(0, 4))])
    stone = '#ece2cc'
    S(cv, rect(0.30, 0.34, 0.70, 0.60), tex(cv, stone, 20, 0.08), bv=0.01)
    S(cv, poly([(0.28, 0.35), (0.33, 0.24), (0.67, 0.24), (0.72, 0.35)]), '#5a6070', bv=0.012, gl=0.4)
    S(cv, poly([(0.44, 0.35), (0.50, 0.29), (0.56, 0.35)]), stone, bv=0.008)
    for row, (a, b_) in enumerate(((0.38, 0.46), (0.50, 0.59))):
        for x in np.arange(0.34, 0.68, 0.055):
            sash(cv, x - 0.014, a, x + 0.014, b_, glass='#3a4454', frame='#f6f2e8', bars=(1, 2))
    for (x, b_, s) in ((0.26, 0.62, 0.24), (0.76, 0.62, 0.26), (0.20, 0.62, 0.2)):
        K.tree(cv, x, b_, s, leaf='#d8902a')
    soil = band(0.62, 1.1)
    cv.over(texg(cv, vgrad('#7a5a3a', '#4a3420', 0.62, 1.0), 20, 0.35), soil)
    cv.over('#5a8a3a', band(0.615, 0.635))
    cv.over('#8a7a68', ells([(XMIN + (XMAX - XMIN) * rng.random(), 0.66 + 0.34 * rng.random(), 0.015, 0.01) for _ in range(40)]) * soil * 0.6)
    vault = union(rect(0.14, 0.76, 0.86, 1.02), ell(0.50, 0.76, 0.36, 0.11) * band(-1, 0.76))
    S(cv, vault, vgrad('#e8d0a0', '#a88a5a', 0.65, 1.0), bv=0.012, depth=-1, gl=0.1, sh=0, ol=0.6)
    D(cv, sub(union(rect(0.12, 0.76, 0.88, 1.05), ell(0.50, 0.76, 0.38, 0.13) * band(-1, 0.76)), vault), '#b8a080', bv=0.008)
    cv.add('#ffe0a0', blur(ell(0.50, 0.82, 0.25, 0.12), 0.04) * 0.4)
    for x in (0.26, 0.74):
        glowdot(cv, x, 0.74, 0.012, '#ffd890', g=3)
    kilo_bells(cv, 0.44, 0.97, 0.20)
    S(cv, rect(0.62, 0.80, 0.80, 0.97), '#4a3020', bv=0.008, gl=0.3, sh=0.4)
    bal = rect(0.635, 0.82, 0.785, 0.96)
    cv.add('#cfe6ff', bal * 0.08)
    cv.over('#f2f6fa', edge(bal, 0.002) * 0.7)
    S(cv, union(rect(0.705, 0.86, 0.715, 0.95), line([(0.66, 0.865), (0.76, 0.865)], 0.005)), '#d8b048', bv=0.003, gl=0.7, sh=0.2)
    for x in (0.66, 0.76):
        S(cv, ell(x, 0.90, 0.02, 0.006), '#d8b048', bv=0.003, gl=0.7, sh=0.1)
    b, hc, hr = man(cv, 0.30, 1.02, 0.30, 1, '#1e1e24', skin='#e8bc9a', legc='#1e1e24', legs=(None, None),
                    arms=([(0.12, 0.62), (0.22, 0.56)], [(0.14, 0.64), (0.26, 0.60)]), expr='calm', hair='bald', hairc='#8a7a6a', beard='full', beardc='#8a7a6a', lean=0.3)
    b, hc, hr = man(cv, 0.58, 1.02, 0.28, -1, '#2a2a30', skin='#e8bc9a', legc='#2a2a30', legs=(None, None),
                    arms=([(0.08, 0.60), (0.14, 0.56)], [(0.12, 0.62), (0.20, 0.58)]), expr='calm', hair='short', hairc='#3a2a1a', beard='short', beardc='#3a2a1a')


@scene
def hz_citizen_service_center():
    cv = FCanvas(84423)
    cv.fill(vgrad('#f6f8fa', '#d8e0e8', 0.0, 0.7))
    D(cv, rect(-0.1, 0.72, 1.1, 1.1), texg(cv, vgrad('#e8ecf0', '#b8c2cc', 0.72, 1.0), 30, 0.05), bv=0.003)
    S(cv, rrect(0.26, 0.08, 0.86, 0.26, 0.02), '#1e2228', bv=0.012, gl=0.4, sh=0.4)
    rng = cv.rng
    for k in range(3):
        y = 0.115 + k * 0.045
        cv.glow(rect(0.30, y, 0.36, y + 0.025), '#ff9a2a', 0.01, 0.5)
        cv.over('#ffb040', rect(0.30, y, 0.36, y + 0.025))
        cv.over('#ffb040', ui_bars_m(0.40, y, 0.82, y + 0.025, rng) * 0.9)
    for i in range(3):
        x0 = 0.30 + i * 0.22
        S(cv, rect(x0, 0.56, x0 + 0.19, 0.76), '#f4f6f8', bv=0.01, gl=0.3, sh=0.35)
        D(cv, rect(x0, 0.54, x0 + 0.19, 0.57), '#ff8a2a', bv=0.004)
        gm = rect(x0 + 0.01, 0.36, x0 + 0.18, 0.54)
        cv.add('#7ab8e8', gm * 0.25)
        cv.over('#e8f4ff', edge(gm, 0.003) * 0.8)
        back_view(cv, x0 + 0.095, 0.56, 0.20, ['#3a5a8a', '#7a3a3a', '#2a6a5a'][i], hairc=['#2a1e14', '#6a4a2a', '#1a1410'][i], skin=['#e8b896', '#c88a64', '#8a5a3c'][i])
    S(cv, rrect(0.06, 0.34, 0.20, 0.84, 0.02), '#f2f4f6', bv=0.014, gl=0.5, sh=0.4)
    D(cv, rect(0.08, 0.38, 0.18, 0.50), '#2a6ab0', bv=0.006, gl=0.6)
    D(cv, rect(0.06, 0.34, 0.20, 0.36), '#ff8a2a', bv=0.004)
    D(cv, rect(0.10, 0.56, 0.16, 0.58), '#3a3a3a', bv=0.003)
    S(cv, poly([(0.11, 0.58), (0.15, 0.58), (0.15, 0.64), (0.11, 0.63)]), '#fbfbf6', bv=0.002, sh=0.2)
    return fin(cv, 'steel')


def europe_map(cv, x0, y0, x1, y1, col='#5ac8ff', fill='#0e2a4a', a=1.0, sea=None):
    """Stylised outline of northern Europe and the Baltic (lon -6..34 E, lat 70..44 N) in the box."""
    def P(lon, lat):
        return (x0 + (lon + 6) / 40.0 * (x1 - x0), y0 + (70 - lat) / 26.0 * (y1 - y0))
    scand = [(5, 60), (5.5, 62), (10, 64), (14, 67), (18, 69.5), (25, 70.8), (28, 70.5), (30, 69.8), (29, 67.5), (30, 65), (29.5, 63), (30.5, 61.5),
             (28, 60.6), (25, 60.2), (22.5, 60.0), (21.3, 61.0), (21.5, 63.0), (24, 65.0), (25.2, 65.6), (22.5, 65.8), (21, 64.5), (19, 63.2), (17.4, 62.0),
             (17.2, 60.6), (18.8, 59.8), (18.0, 58.8), (16.5, 57.0), (16.0, 56.2), (14.4, 55.5), (12.9, 55.4), (12.5, 56.5), (11.8, 57.8), (11.1, 59.0),
             (10.0, 59.0), (8.0, 58.1), (6.2, 58.3)]
    cont = [(34, 44), (-6, 44), (-1.5, 46.5), (-2.2, 47.3), (-4.6, 48.4), (-1.6, 48.7), (1.5, 50.2), (3.5, 51.3), (4.6, 52.6), (6.9, 53.4), (8.6, 53.9),
            (8.6, 55.3), (8.1, 56.6), (10.2, 57.6), (10.6, 56.3), (10.3, 55.0), (11.3, 54.4), (12.9, 54.3), (14.4, 53.9), (18.0, 54.8), (19.6, 54.4),
            (21.2, 55.2), (21.0, 56.8), (22.6, 57.6), (24.4, 57.1), (24.1, 58.3), (23.4, 58.8), (24.0, 59.4), (26.5, 59.5), (28.0, 59.5), (30.2, 59.9),
            (29.0, 60.2), (30.5, 61.5), (34, 62)]
    brit = [(-5.6, 50.0), (1.4, 51.2), (1.7, 52.7), (0.2, 53.5), (-1.6, 55.6), (-2.0, 57.6), (-3.2, 58.6), (-5.0, 58.6), (-5.6, 56.5), (-4.8, 55.0),
            (-3.0, 54.0), (-4.5, 53.2), (-4.2, 51.6), (-5.6, 51.8)]
    lm = union(poly([P(*p) for p in scand]), poly([P(*p) for p in cont]), poly([P(*p) for p in brit]))
    box = rect(x0, y0, x1, y1)
    if sea:
        cv.over(sea, box * a)
    cv.over(fill, lm * box * a)
    em_ = edge(lm, 0.002) * box
    cv.glow(em_, col, 0.006, 0.6 * a)
    cv.over(col, em_ * a)
    return P


@wonder
def hz_estonian_data_embassy():
    cv = FCanvas(84424)
    if ICON:
        cv.fill(vgrad('#2a2e36', '#14161c', 0.0, 1.0))
        S(cv, rect(0.20, 0.08, 0.80, 0.96), '#24262c', bv=0.016, gl=0.4, sh=0.45)
        rk = rect(0.25, 0.12, 0.75, 0.92)
        cv.over('#0e1014', rk)
        lm = Z()
        for j in range(12):
            y = 0.15 + j * 0.064
            D(cv, rect(0.27, y, 0.73, y + 0.05), '#1e2026', bv=0.003)
            for i in range(5):
                if (i + j) % 3 != 0:
                    lm = union(lm, ell(0.31 + i * 0.03, y + 0.025, mw(0.009, 0.004)))
        cv.glow(lm, '#2a8cff', 0.015, 0.8)
        cv.add('#8ac8ff', lm)
        gl_ = rect(0.20, 0.08, 0.80, 0.96)
        cv.add('#9ac8ff', gl_ * 0.06)
        cv.add('#ffffff', poly([(0.24, 0.08), (0.36, 0.08), (0.24, 0.40)]) * 0.12)
        S(cv, sub(rect(0.18, 0.06, 0.82, 0.98), rect(0.21, 0.09, 0.79, 0.95)), '#b8c0ca', bv=0.008, gl=0.8, sh=0.3)
        S(cv, rect(0.74, 0.44, 0.765, 0.62), '#d8dee6', bv=0.006, gl=0.9, sh=0.3)
        S(cv, shield_m(0.50, 0.46, 0.17, 0.20), '#e0b848', bv=0.01, gl=0.7, sh=0.3)
        D(cv, shield_m(0.50, 0.46, 0.13, 0.16), '#2a5ab0', bv=0.008)
        D(cv, star(0.50, 0.45, 0.04, 5, 0.45), '#f2f4f6', bv=0.004, gl=0.6)
        return fin(cv, 'gold', 'gold')
    _estonia_splash(cv)
    return fin(cv, 'gold', 'gold')


def _estonia_splash(cv):
    rng = cv.rng
    cv.fill(vgrad('#1c2230', '#0c0e16', 0.0, 1.0))
    vx, vy = 0.30, 0.46
    D(cv, poly([(XMIN - 0.05, 1.05), (vx - 0.04, vy + 0.06), (vx + 0.04, vy + 0.06), (0.82, 1.05)]), vgrad('#1a2030', '#3a4458', vy, 1.0), bv=0.003)
    for sgn in (-1, 1):
        lm = Z()
        for z in (1.0, 1.4, 1.9, 2.6, 3.6, 5.0):
            xe = vx + sgn * 0.42 / z
            S(cv, rect(min(xe, xe + sgn * 0.12 / z), vy - 0.40 / z, max(xe, xe + sgn * 0.12 / z), vy + 0.44 / z), '#121418', bv=0.003, gl=0.3, sh=0.3, ow=0.003)
            for j in range(9):
                for i in range(3):
                    if (i + j + int(z * 3)) % 3 != 0:
                        lm = union(lm, ell(xe + sgn * (0.02 + 0.03 * i) / z, vy - 0.36 / z + j * 0.09 / z, 0.005 / z ** 0.5))
        cv.glow(lm, '#2a8cff', 0.01, 0.8)
        cv.add('#9ad0ff', lm)
    gw = rect(XMIN - 0.05, 0.04, 0.70, 0.86)
    cv.add('#9ac8ff', gw * 0.05)
    S(cv, union(*[rect(x - 0.005, 0.04, x + 0.005, 0.86) for x in (-0.20, 0.06, 0.30, 0.54)], rect(XMIN - 0.05, 0.84, 0.72, 0.86), rect(XMIN - 0.05, 0.03, 0.72, 0.05)),
      '#9aa4b0', bv=0.004, gl=0.7, sh=0.3)
    S(cv, rect(0.68, 0.03, 0.72, 0.86), '#9aa4b0', bv=0.006, gl=0.7, sh=0.3)
    S(cv, shield_m(0.42, 0.40, 0.05, 0.06), '#e0b848', bv=0.004, gl=0.7, sh=0.2)
    D(cv, shield_m(0.42, 0.40, 0.036, 0.045), '#2a5ab0', bv=0.003)
    D(cv, rect(0.72, -0.05, XMAX + 0.05, 1.05), vgrad('#161a24', '#0c0e16', 0.0, 1.0), bv=0.0, ol=0.0)
    P = europe_map(cv, 0.78, 0.08, 1.24, 0.66, col='#7ad8ff', fill='#12304e', a=1.0, sea='#081422')
    tl, lu = P(24.75, 59.44), P(6.13, 49.6)
    link = line(bez(tl, ((tl[0] + lu[0]) / 2, min(tl[1], lu[1]) - 0.05), lu), 0.004)
    cv.glow(link, '#ffd060', 0.01, 0.8)
    cv.add('#ffe8a0', link)
    for p in (tl, lu):
        glowdot(cv, p[0], p[1], 0.008, '#ffd060', g=3)
    for (sy, ty) in ((0.30, 0.20), (0.40, 0.34), (0.52, 0.46)):
        lmk = line(bez((0.40, sy), (0.62, sy - 0.12), (0.80, ty)), 0.0025)
        cv.glow(lmk, '#5ac8ff', 0.008, 0.6)
        cv.add('#bfeaff', lmk * 0.8)
    b, hc, hr = man(cv, 0.56, 0.98, 0.50, 1, '#6a6e78', skin='#e8bc9a', legc='#2a2c34', arms=([(0.08, 0.58), (0.12, 0.50)], [(0.14, 0.62), (0.22, 0.60)]),
                    expr='calm', hair='short', hairc='#c8a060', look=(1, 1))
    tb = rot(rrect(0.62, 0.58, 0.70, 0.64, 0.006), 15, 0.66, 0.61)
    S(cv, tb, '#1a1c22', bv=0.004, gl=0.6, sh=0.3)
    cv.add('#7ac8ff', rot(rect(0.628, 0.587, 0.692, 0.633), 15, 0.66, 0.61) * 0.6)


@scene
def hz_resource_rights_registry():
    cv = FCanvas(84425)
    cv.fill(texg(cv, rgrad(0.5, 0.45, 0.85, '#3a4450', '#12161c'), 10, 0.08))
    S(cv, ell(0.5, 0.86, 0.30, 0.07), '#2a2e36', bv=0.02, gl=0.5, sh=0.45)
    D(cv, ell(0.5, 0.85, 0.20, 0.04), '#5ae0ff', bv=0.008, gl=0.8)
    cv.add('#2ab8e8', blur(poly([(0.36, 0.84), (0.64, 0.84), (0.86, 0.20), (0.14, 0.20)]), 0.03) * 0.15)
    am = spoly([(0.24, 0.44), (0.30, 0.28), (0.46, 0.22), (0.62, 0.25), (0.76, 0.32), (0.80, 0.48), (0.72, 0.62), (0.54, 0.66), (0.36, 0.64), (0.26, 0.56)])
    cv.add('#1a8ab8', am * 0.25)
    gl_ = Z()
    for k in (-0.6, -0.3, 0.0, 0.3, 0.6):
        gl_ = union(gl_, arc(0.52, 0.44, 0.30 * (1 - abs(k) * 0.5), 0.22, 270, 450, mw(0.007, 0.003)) if k >= 0 else arc(0.52, 0.44, 0.30 * (1 - abs(k) * 0.5), 0.22, 90, 270, mw(0.007, 0.003)))
    for v in (-0.10, 0.0, 0.10):
        gl_ = union(gl_, arc(0.52, 0.44 + v, 0.30, 0.06, 0, 180, mw(0.007, 0.003)))
    gl_ = gl_ * am
    em_ = edge(am, 0.004)
    cv.glow(union(gl_, em_), '#2ad8ff', 0.012, 0.8)
    cv.over('#9ff2ff', union(gl_ * 0.8, em_))
    pm = ells([(0.40, 0.36, 0.012, 0.012), (0.62, 0.34, 0.012, 0.012), (0.66, 0.52, 0.012, 0.012), (0.40, 0.54, 0.012, 0.012)])
    cv.add('#ffffff', pm)
    sel = poly([(0.46, 0.42), (0.56, 0.41), (0.57, 0.50), (0.47, 0.51)])
    cv.add('#e8fbff', sel * 0.5)
    cv.glow(sel, '#ffffff', 0.02, 0.5)
    S(cv, line([(0.88, 0.96), (0.55, 0.48)], 0.026), '#c8ccd2', bv=0.008, gl=0.8, sh=0.4)
    S(cv, poly([(0.555, 0.50), (0.535, 0.465), (0.57, 0.48)]), '#1e2026', bv=0.004, sh=0.2)
    glowdot(cv, 0.535, 0.465, 0.01, '#ffffff', g=3)
    S(cv, spoly([(0.84, 1.05), (0.80, 0.90), (0.86, 0.84), (0.96, 0.86), (1.02, 1.05)]), '#c89a74', bv=0.03, gl=0.3, sh=0.4)
    return fin(cv, 'steel')


@scene
def hz_federal_delegation():
    cv = FCanvas(84426)
    cv.fill(texg(cv, rgrad(0.5, 0.40, 0.9, '#1e3a7a', '#060c22'), 10, 0.08))
    for k in range(9):
        a = math.radians(-180 + k * 22.5)
        cv.mul(line([(0.5 + 0.9 * math.cos(a), 0.30 + 0.5 * math.sin(a)), (0.5 + 0.48 * math.cos(a), 0.30 + 0.30 * math.sin(a))], mw(0.01, 0.004)), 0.25)
    D(cv, ell(0.5, 0.66, 0.46, 0.20), '#14204a', bv=0.01)
    for (rx, ry, y) in ((0.42, 0.17, 0.66), (0.32, 0.12, 0.68)):
        seats = Z()
        for a in np.linspace(0, 2 * math.pi, 18, endpoint=False):
            x, yy = 0.5 + rx * math.cos(a), y + ry * math.sin(a)
            if yy < y - ry * 0.75:
                continue
            seats = union(seats, rrect(x - 0.022, yy - 0.04, x + 0.022, yy + 0.006, 0.01))
        S(cv, seats, '#d8a838', bv=0.008, gl=0.6, sh=0.4)
    cv.add('#cfe0ff', blur(poly([(0.44, 0.70), (0.56, 0.70), (0.66, 0.24), (0.34, 0.24)]), 0.03) * 0.25)
    S(cv, ell(0.5, 0.70, 0.08, 0.025), '#3a4a7a', bv=0.006, gl=0.6, sh=0.3)
    cx, cy, r = 0.5, 0.38, 0.17
    rg = ring(cx, cy, r, r * 0.55, mw(0.012, 0.005))
    cv.glow(rg, '#ffd060', 0.025, 0.8)
    cv.over('#ffe08a', rg)
    for (a, body_, rr) in ((200, 'earth', 0.07), (340, 'mars', 0.06), (90, 'venus', 0.06)):
        t = math.radians(a)
        x, y = cx + r * math.cos(t), cy + r * 0.55 * math.sin(t)
        cv.glow(ell(x, y, rr), '#cfe6ff', 0.03, 0.6)
        K.planet(cv, x, y, rr, body_)
    return fin(cv, 'steel')


def finger_tip(x, y, s, ang, flip, i=0, fl=(0.40, 0.46, 0.43, 0.34), spread=(-9, -3, 3, 10), curl=(0, 0, 0, 0)):
    """Screen point of the tip of finger i of hand_m(x, y, s, ang, flip, ...)."""
    fx = (-0.17, -0.055, 0.06, 0.175)
    L = fl[i] * (1 - 0.75 * curl[i])
    a = math.radians(spread[i])
    u, v = fx[i] + math.sin(a) * L, 0.15 + math.cos(a) * L
    return rp((x + flip * u * s, y - v * s), (x, y), ang)


# ============================================================== rendering and sheets
def make_sheets(keys, outdir, mode, tag=''):
    """Contact sheets: icons 15 per sheet (192 px view + 64, 48 and 32 px), splashes 9 per sheet."""
    from PIL import Image, ImageDraw
    outs = []
    if mode == 'splash':
        ok = [k for k in keys if os.path.exists(os.path.join(outdir, 'splash', k + '.png'))]
        tw, th, cols = 432, 288, 3
        for si in range(0, len(ok), SHEET_SPLASH):
            chunk = ok[si:si + SHEET_SPLASH]
            rows = int(math.ceil(len(chunk) / float(cols)))
            sh = Image.new('RGB', (cols * (tw + 8) + 8, rows * (th + 22) + 8), (40, 40, 44))
            d = ImageDraw.Draw(sh)
            for i, k in enumerate(chunk):
                im = Image.open(os.path.join(outdir, 'splash', k + '.png')).convert('RGB').resize((tw, th), Image.LANCZOS)
                x, y = 8 + (i % cols) * (tw + 8), 8 + (i // cols) * (th + 22)
                sh.paste(im, (x, y))
                d.text((x, y + th + 4), k, fill=(220, 220, 220))
            p = os.path.join(outdir, 'r8_threads_e_splash%s_%d.png' % (tag, si // SHEET_SPLASH + 1))
            sh.save(p)
            outs.append(p)
        return outs
    ok = [k for k in keys if os.path.exists(os.path.join(outdir, 'big', k + '.png'))]
    cols, cw, chh = 5, 208, 290
    for si in range(0, len(ok), SHEET_ICONS):
        chunk = ok[si:si + SHEET_ICONS]
        rows = int(math.ceil(len(chunk) / float(cols)))
        sh = Image.new('RGB', (cols * cw + 8, rows * chh + 8), (40, 40, 44))
        d = ImageDraw.Draw(sh)
        for i, k in enumerate(chunk):
            x, y = 8 + (i % cols) * cw, 8 + (i // cols) * chh
            sh.paste(Image.open(os.path.join(outdir, 'big', k + '.png')).convert('RGB'), (x, y))
            sm = Image.open(os.path.join(outdir, 'png', k + '.png')).convert('RGB')
            sh.paste(sm, (x, y + 198))
            sh.paste(sm.resize((48, 48), Image.LANCZOS), (x + 72, y + 214))
            sh.paste(sm.resize((32, 32), Image.LANCZOS), (x + 128, y + 230))
            d.text((x, y + 268), k[:34], fill=(220, 220, 220))
        p = os.path.join(outdir, 'r8_threads_e_icon%s_%d.png' % (tag, si // SHEET_ICONS + 1))
        sh.save(p)
        outs.append(p)
    return outs


if __name__ == '__main__':
    import time
    from sheet import _work
    HERE = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(HERE, 'out')
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    tag = ''
    for a in sys.argv[1:]:
        if a.startswith('--tag='):
            tag = '_' + a.split('=', 1)[1]
    allkeys = list(ICONS.keys()) if MODE != 'splash' else list(SPLASH_IDS)
    keys = [k for k in args if k in allkeys] or allkeys
    if '--sheets' not in sys.argv:
        nerr = 0
        t0 = time.time()
        for k in keys:
            t1 = time.time()
            kk, e = _work(('icons_r8_threads_e', k, out))
            if e:
                nerr += 1
                print('ERROR in', k, '\n', e)
            else:
                print('ok %-44s %.1fs' % (k, time.time() - t1))
            sys.stdout.flush()
        print('mode %s: rendered %d, errors %d, %.0fs' % (MODE, len(keys) - nerr, nerr, time.time() - t0))
    for p in make_sheets(keys if (args or tag) else allkeys, out, MODE, tag):
        print(p)
    print('DONE')
