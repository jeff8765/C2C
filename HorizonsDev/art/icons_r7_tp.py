"""Horizons round 7 "Tapestry", batch TP - the thread "the Purse" (money and trade): painter TP.

Six technology emblems (fin(cv, 'azure')), eight ordinary buildings (bronze before the Industrial era, steel from it
on) and six wonders drawn as icon + splash from ONE scene function (World Wonders fin(cv, 'gold', 'gold'), the Royal
Exchange as National Wonder fin(cv, 'silver', 'silver')).

Render:   python icons_r7_tp.py [ids]                      -> 64 px icons, out/r7_tp_sheet.png, out/r7_tp_big.png
          PAINT_MODE=splash python icons_r7_tp.py [ids]    -> 720 x 480 splashes, out/r7_tp_splash_N.png
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
from icons_r2_fw_a import rects, lines, ells, polys, glowdot, bez, blade
import kit_people as KP
import kit_scenery as KS

ICON = (MODE == 'icon')


# ============================================================== helpers
def mw(icon, other):
    """Mode-dependent size: thin things must stay visible after the 6x reduction of an icon."""
    return icon if ICON else other


def OW(s=None):
    return mw(0.010, 0.0045)


def shp(cv, m, col, bv=0.01, gloss=0.25, sh=0.25, ol=0.55, ow=None, depth=1.0, grad=0.18):
    cv.shape(m, col, bevel=bv, depth=depth, gloss=gloss, shadow=sh, outline=ol, ow=ow or OW(), grad=grad)


def flatp(cv, m, col, ol=0.0, ow=None):
    cv.shape(m, col, bevel=0, gloss=0, shadow=0, outline=ol, ow=ow or OW(), grad=0)


def edge_light(cv, m, col='#ffffff', d=(0.004, 0.005), k=0.5):
    """Thin highlight along the top-left edge of a mask."""
    cv.add(col, np.clip(m - shift(m, d[0], d[1]), 0, 1) * k)


def parch(cx, ys, w, base, k=0.75, n=24):
    """Pointed-arch opening: straight sides from `base` up to the springing line `ys`, two arcs of radius k*w."""
    r = max(k, 0.5) * w
    cl = cx - w / 2 + r
    pts = [(cx - w / 2, base)]
    for i in range(n + 1):
        x = cx - w / 2 + (w / 2) * i / n
        pts.append((x, ys - math.sqrt(max(0.0, r * r - (x - cl) ** 2))))
    cr = cx + w / 2 - r
    for i in range(n + 1):
        x = cx + (w / 2) * i / n
        pts.append((x, ys - math.sqrt(max(0.0, r * r - (x - cr) ** 2))))
    pts.append((cx + w / 2, base))
    return poly(pts)


def rarch(cx, ys, w, base):
    """Round-arch opening."""
    return union(rect(cx - w / 2, ys, cx + w / 2, base), ell(cx, ys, w / 2, w / 2) * (YN <= ys + 0.002))


def bright_star(cv, x, y, r, col='#fff6d8', glow='#ffe6a0', k=1.0):
    d = np.sqrt((XN - x) ** 2 + (YN - y) ** 2)
    cv.add(glow, np.clip(1 - d / (r * 6), 0, 1) ** 2.5 * 0.7 * k)
    sp = union(poly([(x - r * 4.5, y), (x, y - r * 0.5), (x + r * 4.5, y), (x, y + r * 0.5)], soft=1.0),
               poly([(x, y - r * 4.5), (x + r * 0.5, y), (x, y + r * 4.5), (x - r * 0.5, y)], soft=1.0))
    cv.add(col, sp * 0.95 * k)
    cv.add('#ffffff', ell(x, y, r, soft=1.0) * k)


def scatter_stars(cv, n, y1=0.7, r=None, k=0.8):
    rng = cv.rng
    rr = r or mw(0.006, 0.0022)
    m = Z()
    for _ in range(n):
        x, y = randx(rng), rng.random() * y1
        m = union(m, ell(x, y, rr * (0.5 + rng.random()), soft=1.0))
    cv.add('#e8eeff', m * k)


def coin_face(cv, x, y, r, col='#f1cc5a', rim=True, ry=None, sh=0.3, ol=0.6, gloss=0.7):
    """A coin seen face-on (or as an ellipse with ry)."""
    ry = ry or r
    m = ell(x, y, r, ry)
    shp(cv, m, col, bv=r * 0.35, gloss=gloss, sh=sh, ol=ol)
    if rim:
        inner = ell(x, y, r * 0.80, ry * 0.80)
        cv.mul(np.clip(ell(x, y, r * 0.84, ry * 0.84) - inner, 0, 1), 0.35)
        cv.add('#ffffff', np.clip(inner - shift(inner, r * 0.04, ry * 0.05), 0, 1) * 0.35)
    return m


def coin_stack(cv, x, base, r, n, col, ry=None, sh=0.25):
    """Stack of n coins seen from the front-above; returns the top ellipse centre."""
    ry = ry or r * 0.36
    th = ry * 0.55
    side = rect(x - r, base - n * th, x + r, base)
    allm = union(side, ell(x, base, r, ry), ell(x, base - n * th, r, ry))
    if sh:
        cv.mul(blur(shift(allm, r * 0.25, ry * 0.4), r * 0.15), sh)
    body = union(side, ell(x, base, r, ry))
    shp(cv, body, hgrad(lighten(col, 0.15), darken(col, 0.35), x - r, x + r), bv=r * 0.25, gloss=0.4, sh=0, ol=0.6, grad=0)
    grooves = Z()
    for i in range(1, n):
        yy = base - i * th
        grooves = union(grooves, arc(x, yy, r, ry, 0, 180, mw(0.006, 0.002)))
    cv.mul(grooves * body, 0.45)
    top = ell(x, base - n * th, r, ry)
    shp(cv, top, lighten(col, 0.12), bv=ry * 0.4, gloss=0.6, sh=0, ol=0.5)
    cv.mul(np.clip(ell(x, base - n * th, r * 0.78, ry * 0.78) - ell(x, base - n * th, r * 0.7, ry * 0.7), 0, 1), 0.3)
    return (x, base - n * th)


def wax_seal(cv, x, y, r, col='#b8231e', rot0=0.0):
    pts = []
    for i in range(36):
        a = 2 * math.pi * i / 36 + rot0
        rr = r * (1.0 + 0.10 * math.sin(a * 5 + 1.3) + 0.05 * math.sin(a * 11))
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    m = poly(pts)
    shp(cv, m, col, bv=r * 0.35, gloss=0.6, sh=0.3, ol=0.6)
    inner = ell(x, y, r * 0.58)
    cv.shape(inner, darken(col, 0.2), bevel=r * 0.18, depth=-1.0, gloss=0.2, shadow=0, outline=0, grad=0)
    return m


def quill(cv, p0, p1, w, vane='#f4f0e6', shaft='#d8cfbc', tip='#3a2a1e'):
    """A goose quill from nib p0 to feather end p1; w = vane width."""
    x0, y0 = p0
    x1, y1 = p1
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy, ux
    pts_l, pts_r = [], []
    for i in range(21):
        t = 0.30 + 0.70 * i / 20
        wid = w * math.sin(min(1.0, (t - 0.30) / 0.62) * math.pi * 0.5) * (1 - max(0.0, t - 0.92) / 0.08 * 0.8)
        cx_, cy_ = x0 + ux * L * t, y0 + uy * L * t
        pts_l.append((cx_ + nx * wid * 1.15, cy_ + ny * wid * 1.15))
        pts_r.append((cx_ - nx * wid * 0.75, cy_ - ny * wid * 0.75))
    vm = poly(pts_l + pts_r[::-1])
    shp(cv, vm, vane, bv=w * 0.5, gloss=0.3, sh=0.3, ol=0.5)
    # barbs
    bl = []
    for i in range(1, 12):
        t = 0.36 + 0.55 * i / 12
        cx_, cy_ = x0 + ux * L * t, y0 + uy * L * t
        bl.append(((cx_, cy_), (cx_ + nx * w * 0.9 + ux * w * 0.6, cy_ + ny * w * 0.9 + uy * w * 0.6)))
    cv.mul(lines(bl, mw(0.006, 0.0018)) * vm, 0.25)
    cv.shape(line([(x0 + ux * L * 0.06, y0 + uy * L * 0.06), (x0 + ux * L * 0.97, y0 + uy * L * 0.97)], max(w * 0.18, mw(0.012, 0.003))),
             shaft, bevel=0.003, gloss=0.5, shadow=0, outline=0.4, ow=OW())
    nib = poly([(x0, y0), (x0 + ux * L * 0.12 + nx * w * 0.14, y0 + uy * L * 0.12 + ny * w * 0.14),
                (x0 + ux * L * 0.12 - nx * w * 0.14, y0 + uy * L * 0.12 - ny * w * 0.14)])
    shp(cv, nib, tip, bv=0.003, gloss=0.4, sh=0, ol=0.4)
    return vm


def scribble(rng, x0, x1, y, amp, n=None, wav=0.012):
    """Points of a line of handwriting (a wavy stroke) from x0 to x1."""
    n = n or max(8, int((x1 - x0) / 0.006))
    pts = []
    for i in range(n + 1):
        t = i / n
        x = x0 + (x1 - x0) * t
        pts.append((x, y + amp * math.sin(t * (x1 - x0) / wav * 2 * math.pi + rng.random() * 0.8)))
    return pts


def gold_bar(cv, x, base, w, h, col='#f2c445', depth=0.4):
    """A trapezoid ingot seen from the front with its top face."""
    tw = w * 0.72
    front = poly([(x - w / 2, base), (x + w / 2, base), (x + tw / 2, base - h), (x - tw / 2, base - h)])
    top = poly([(x - tw / 2, base - h), (x + tw / 2, base - h), (x + tw / 2 - w * 0.05, base - h - h * depth), (x - tw / 2 + w * 0.05, base - h - h * depth)])
    shp(cv, front, col, bv=h * 0.25, gloss=0.6, sh=0.3, ol=0.6)
    shp(cv, top, lighten(col, 0.3), bv=h * 0.15, gloss=0.8, sh=0, ol=0.5)
    return union(front, top)


# ------------------------------------------------------------ animals and people
def camel(cv, x, base, s, d=-1, col='#c8964f', bags=True, lying=False, bagc=('#b8312a', '#f0c040', '#3a2a6a'),
          bell=True, bale=None, step=0.0, ol=0.6, haze=0.0, hazec='#e8d8b0'):
    """Dromedary in profile; d = +1 faces right, -1 faces left. s ~ height to the top of the head."""
    def T(u, v):
        return (x + d * u * s, base + v * s)

    def TP(pts):
        return [T(u, v) for (u, v) in pts]
    ow = mw(0.010, max(0.0025, s * 0.012))
    dark = darken(col, 0.25)
    c2 = mix(col, hazec, haze) if haze else col
    d2 = mix(dark, hazec, haze) if haze else dark
    if not lying:
        a = step
        legs_far = [[(-0.25, -0.46), (-0.31 - a * 0.05, -0.24), (-0.34 - a * 0.08, -0.01)],
                    [(0.20, -0.46), (0.25 + a * 0.05, -0.24), (0.30 + a * 0.08, -0.01)]]
        legs_near = [[(-0.21, -0.46), (-0.17 + a * 0.05, -0.24), (-0.12 + a * 0.08, -0.01)],
                     [(0.24, -0.46), (0.19 - a * 0.05, -0.24), (0.14 - a * 0.08, -0.01)]]
        lw_ = s * 0.06
        fm = lines([TP(l) for l in legs_far], lw_)
        fm = union(fm, ells([(T(l[-1][0] + 0.02, -0.012)[0], T(0, -0.012)[1], s * 0.045, s * 0.02) for l in legs_far]))
        cv.shape(fm, d2, bevel=s * 0.02, gloss=0.1, shadow=0.25 if not haze else 0, outline=ol, ow=ow)
        nm = lines([TP(l) for l in legs_near], lw_)
        nm = union(nm, ells([(T(l[-1][0] + 0.02, -0.012)[0], T(0, -0.012)[1], s * 0.045, s * 0.02) for l in legs_near]))
        bodyv = -0.56
    else:
        nm = ells([(T(-0.16, -0.06)[0], T(0, -0.06)[1], s * 0.14, s * 0.05), (T(0.18, -0.06)[0], T(0, -0.06)[1], s * 0.14, s * 0.05)])
        bodyv = -0.20
    body = ell(*T(-0.02, bodyv), s * 0.33, s * 0.135)
    hump = ell(*T(-0.05, bodyv - 0.11), s * 0.18, s * 0.16) * (YN < T(0, bodyv)[1])
    if lying:
        neckp = bez(T(0.22, bodyv - 0.03), T(0.48, bodyv + 0.02), T(0.47, bodyv - 0.36), 16)
        hx, hy = 0.0, bodyv - 0.37 + 0.88
    else:
        neckp = bez(T(0.20, -0.62), T(0.50, -0.52), T(0.47, -0.88), 16)
        hx, hy = 0.0, 0.0
    neck = blade(neckp, s * 0.15, s * 0.075)
    hd = TP([(0.43 + hx, -0.92 + hy), (0.50 + hx, -0.955 + hy), (0.58 + hx, -0.935 + hy), (0.64 + hx, -0.895 + hy),
             (0.645 + hx, -0.855 + hy), (0.57 + hx, -0.845 + hy), (0.47 + hx, -0.85 + hy)])
    head = poly(hd)
    ear = ell(*T(0.455 + hx, -0.955 + hy), s * 0.022, s * 0.03)
    tail = line([T(-0.34, bodyv - 0.04), T(-0.39, bodyv + 0.14)], s * 0.025)
    allm = union(nm, body, hump, neck, head, ear, tail)
    cv.shape(allm, c2, bevel=s * 0.06, gloss=0.25, shadow=0.3 if not haze else 0, outline=ol, ow=ow)
    # belly shading and the lit back
    cv.mul(allm * np.clip((YN - (T(0, bodyv)[1])) / (s * 0.14), 0, 1) * 0.35, 1.0)
    cv.over(darken(col, 0.6), ell(*T(0.565 + hx, -0.91 + hy), s * 0.012, s * 0.012) * 0.9)
    cv.over(darken(col, 0.5), ell(*T(0.635 + hx, -0.875 + hy), s * 0.008, s * 0.008) * 0.8)
    out = {'allm': allm, 'T': T}
    if bags:
        # saddle blanket over the hump, two bulging striped bags, cords
        hv = bodyv - 0.11
        blanket = poly(TP([(-0.22, bodyv - 0.05), (-0.15, hv - 0.13), (0.03, hv - 0.15), (0.13, bodyv - 0.07), (0.10, bodyv + 0.04), (-0.20, bodyv + 0.04)]))
        cv.shape(blanket, bagc[0], bevel=s * 0.03, gloss=0.2, shadow=0, outline=0.4, ow=ow)
        fr = line(TP([(-0.21, bodyv + 0.035), (0.11, bodyv + 0.035)]), s * 0.022)
        cv.over(bagc[1], fr * 0.9)
        for (bu, br) in ((0.06, 0.10), (-0.16, 0.10)):
            bc = T(bu, bodyv + 0.04)
            bm = union(rrect(*sorted_rect(T(bu - 0.08, bodyv - 0.05), T(bu + 0.08, bodyv + 0.10)), s * 0.03),
                       ell(*T(bu, bodyv + 0.10), s * 0.085, s * 0.045))
            cv.shape(bm, bagc[2], bevel=s * 0.05, gloss=0.3, shadow=0.2, outline=ol, ow=ow)
            st = Z()
            for k in range(-2, 3):
                yy = bc[1] + k * s * br * 0.38
                st = union(st, rect(bc[0] - s * 0.2, yy - s * br * 0.08, bc[0] + s * 0.2, yy + s * br * 0.08))
            cv.over(bagc[1], st * bm * 0.9)
            st2 = Z()
            for k in (-1, 1):
                yy = bc[1] + k * s * br * 0.19
                st2 = union(st2, rect(bc[0] - s * 0.2, yy - s * br * 0.05, bc[0] + s * 0.2, yy + s * br * 0.05))
            cv.over(bagc[0], st2 * bm * 0.9)
            cv.add('#ffffff', np.clip(bm - shift(bm, s * 0.02, s * 0.025), 0, 1) * 0.3)
        cord = lines([TP([(-0.17, bodyv - 0.07), (-0.06, hv - 0.15)]), TP([(0.07, bodyv - 0.07), (-0.02, hv - 0.15)])], max(s * 0.012, mw(0.006, 0.0018)))
        cv.over('#3a2414', cord * 0.8)
    if bale is not None:
        hv = bodyv - 0.11
        bm = rrect(*T(-0.24, hv - 0.30), *T(0.10, hv - 0.05), s * 0.04) if d > 0 else rrect(T(0.10, 0)[0], T(0, hv - 0.30)[1], T(-0.24, 0)[0], T(0, hv - 0.05)[1], s * 0.04)
        cv.shape(bm, bale, bevel=s * 0.05, gloss=0.2, shadow=0.15, outline=ol, ow=ow)
        cv.over(darken(bale, 0.45), lines([TP([(-0.10, hv - 0.31), (-0.10, hv - 0.04)]), TP([(-0.04, hv - 0.31), (-0.04, hv - 0.04)])], max(s * 0.012, 0.0015)) * bm * 0.8)
    if bell and not lying:
        bt = T(0.37, -0.60)
        bb = T(0.37, -0.50)
        cv.over('#3a2414', line([bt, bb], max(s * 0.012, mw(0.006, 0.0015))) * 0.9)
        bw = s * 0.032
        belm = poly([(bb[0] - bw * 0.6, bb[1]), (bb[0] + bw * 0.6, bb[1]), (bb[0] + bw * 1.1, bb[1] + bw * 1.6), (bb[0] - bw * 1.1, bb[1] + bw * 1.6)])
        belm = union(belm, ell(bb[0], bb[1] + bw * 0.1, bw * 0.6, bw * 0.4))
        cv.shape(belm, '#f0c040', bevel=bw * 0.5, gloss=0.8, shadow=0, outline=0.6, ow=ow)
        nl = line(TP([(0.30, -0.66), (0.40, -0.62)]), max(s * 0.016, mw(0.006, 0.0018)))
        cv.over('#b8312a', nl * 0.85)
    return out


def horse(cv, x, base, s, d=1, col='#2a2018', mane='#141010', step=0.0, ol=0.6):
    def T(u, v):
        return (x + d * u * s, base + v * s)

    def TP(pts):
        return [T(u, v) for (u, v) in pts]
    ow = mw(0.010, max(0.0025, s * 0.012))
    a = step
    legs_far = [[(-0.26, -0.50), (-0.30 - a * 0.06, -0.24), (-0.30 - a * 0.10, -0.01)], [(0.24, -0.50), (0.30 + a * 0.08, -0.26), (0.34 + a * 0.06, -0.01)]]
    legs_near = [[(-0.22, -0.50), (-0.16 + a * 0.06, -0.26), (-0.14 + a * 0.10, -0.01)], [(0.28, -0.50), (0.22 - a * 0.06, -0.26), (0.18 - a * 0.10, -0.01)]]
    lw_ = s * 0.065
    cv.shape(lines([TP(l) for l in legs_far], lw_), darken(col, 0.3), bevel=s * 0.02, gloss=0.1, shadow=0.2, outline=ol, ow=ow)
    nm = lines([TP(l) for l in legs_near], lw_)
    body = ell(*T(0.0, -0.60), s * 0.34, s * 0.15)
    neck = blade(bez(T(0.24, -0.62), T(0.36, -0.80), T(0.44, -0.92), 12), s * 0.18, s * 0.10)
    head = poly(TP([(0.40, -0.98), (0.47, -0.97), (0.62, -0.80), (0.60, -0.75), (0.53, -0.76), (0.41, -0.86)]))
    ear = poly(TP([(0.41, -0.96), (0.43, -1.04), (0.46, -0.97)]))
    tail = blade(bez(T(-0.33, -0.66), T(-0.46, -0.58), T(-0.44, -0.36), 10), s * 0.07, s * 0.03)
    allm = union(nm, body, neck, head, ear)
    cv.shape(tail, mane, bevel=s * 0.02, shadow=0.2, outline=ol, ow=ow)
    cv.shape(allm, col, bevel=s * 0.05, gloss=0.35, shadow=0.3, outline=ol, ow=ow)
    cv.shape(blade(bez(T(0.40, -0.97), T(0.30, -0.86), T(0.22, -0.66), 10), s * 0.05, s * 0.03), mane, bevel=s * 0.01, shadow=0, outline=0.3, ow=ow)
    return T


def pers(cv, x, base, s, d=1, coat='#6a2a2a', skin='#c89a74', hem=1.0, flare=0.6, legc='#2a2420', hat=None, hatc='#f2eee4',
         hair='#2a1a10', arm=0, arm2=0, ruff=False, beard=None, fur=None, wide=1.0, sh=0.25, trim=None, ol=0.55, haze=0.0,
         hazec='#cfd8e0', face=True, belt=None):
    """A standing person, gowned or doubleted. hem = how far down the coat reaches (1.0 = to the ground).
    arm / arm2: front / back arm angles (0 down, 90 forward, 160 raised; a tuple bends the elbow); None hides it.
    hat: None, 'turban', 'cap', 'beret', 'tophat', 'flat', 'hood', 'crown', 'bonnet', 'helmet', 'fez'.
    Returns (front hand, back hand, head centre, head radius)."""
    def T(u, v):
        return (x + d * u * s, base + v * s)

    def hz(c):
        return mix(c, hazec, haze) if haze else C(c)
    ow = mw(0.010, max(0.0022, s * 0.013))
    hr = s * 0.068
    hx, hy = T(0.0, -0.905)
    sw, ww = 0.125 * wide, 0.09 * wide
    hv = -(1.0 - hem) if hem < 0.97 else 0.0
    hw = ww + flare * 0.16 * (hem - 0.5) / 0.5 * wide
    # legs
    if hem < 0.95:
        lm = lines([[T(-0.045, -0.48), T(-0.055, -0.03)], [T(0.045, -0.48), T(0.06, -0.03)]], s * 0.058)
        lm = union(lm, ells([(T(-0.055 + 0.02, 0)[0], base - s * 0.018, s * 0.045, s * 0.022), (T(0.06 + 0.02, 0)[0], base - s * 0.018, s * 0.045, s * 0.022)]))
        cv.shape(lm, hz(legc), bevel=s * 0.02, gloss=0.15, shadow=sh, outline=ol, ow=ow)
        sh2 = 0
    else:
        fm = ells([(T(-0.05, 0)[0], base - s * 0.012, s * 0.05, s * 0.022), (T(0.07, 0)[0], base - s * 0.012, s * 0.05, s * 0.022)])
        cv.shape(fm, hz(darken(legc, 0.2)), bevel=0.002, gloss=0.1, shadow=sh, outline=ol, ow=ow)
        sh2 = sh
    hands = []
    arms_m = Z()
    for a, sg in ((arm2, -1), (arm, 1)):
        if a is None:
            hands.append(None)
            continue
        p = T(sg * sw * 0.78, -0.76)
        pts = [p]
        segs = [(a, 0.36)] if not isinstance(a, tuple) else [(a[0], 0.19), (a[1], 0.17)]
        for (aa, L) in segs:
            r_ = math.radians(aa)
            p = (p[0] + d * math.sin(r_) * s * L, p[1] + math.cos(r_) * s * L)
            pts.append(p)
        hands.append(p)
        am = line(pts, s * 0.07)
        if sg == -1:
            cv.shape(am, hz(darken(coat, 0.15)), bevel=s * 0.02, gloss=0.15, shadow=0, outline=ol, ow=ow)
        else:
            arms_m = am
    gown = poly([T(-sw, -0.79), T(sw, -0.79), T(ww, -0.52), T(hw, hv), T(-hw, hv), T(-ww, -0.52)])
    gown = union(gown, ell(*T(-sw * 0.8, -0.775), s * 0.05, s * 0.03), ell(*T(sw * 0.8, -0.775), s * 0.05, s * 0.03),
                 rect(*T(-0.03, -0.86), *T(0.03, -0.76)) if d > 0 else rect(T(0.03, 0)[0], T(0, -0.86)[1], T(-0.03, 0)[0], T(0, -0.76)[1]))
    cv.shape(gown, hz(coat), bevel=s * 0.04, gloss=0.2, shadow=sh2, outline=ol, ow=ow)
    if trim is not None:
        tm = union(line([T(0, -0.78), T(0, hv)], s * 0.035), line([T(-hw, hv - 0.02), T(hw, hv - 0.02)], s * 0.035)) * gown
        cv.over(hz(trim), tm * 0.9)
    if belt is not None:
        cv.over(hz(belt), rect(*sorted_rect(T(-ww - 0.02, -0.55), T(ww + 0.02, -0.51))) * gown * 0.95)
    if fur is not None:
        fm = union(ell(*T(0, -0.78), s * sw * 1.15, s * 0.06), line([T(-0.0, -0.78), T(0.0, hv)], s * 0.05) * gown,
                   line([T(-hw * 0.98, hv - 0.025), T(hw * 0.98, hv - 0.025)], s * 0.05) * gown)
        cv.shape(fm, hz(fur), bevel=s * 0.02, gloss=0.05, shadow=0, outline=0.3, ow=ow)
    if arms_m.max() > 0:
        cv.shape(arms_m, hz(lighten(coat, 0.05)), bevel=s * 0.025, gloss=0.2, shadow=0, outline=ol, ow=ow)
    for h in hands:
        if h is not None:
            cv.shape(ell(h[0], h[1], s * 0.036), hz(skin), bevel=0.002, gloss=0.1, shadow=0, outline=0.35, ow=ow)
    if ruff:
        cv.shape(ell(*T(0, -0.815), s * 0.085, s * 0.035), hz('#f6f4ee'), bevel=s * 0.015, gloss=0.2, shadow=0, outline=0.4, ow=ow)
    head = KP.peg_m(hx, hy, hr, d)
    cv.shape(head, hz(skin), bevel=s * 0.02, gloss=0.15, shadow=0, outline=ol, ow=ow)
    if hair is not None and hat not in ('turban', 'hood', 'bonnet', 'helmet'):
        cv.shape(KP.peg_hair(hx, hy, hr, d), hz(hair), bevel=0.002, shadow=0, outline=0.3, ow=ow)
    if beard is not None:
        cv.shape(ell(hx + d * hr * 0.25, hy + hr * 0.62, hr * 0.62, hr * 0.5), hz(beard), bevel=0.002, shadow=0, outline=0.3, ow=ow)
    if hat == 'turban':
        tm = union(ell(hx, hy - hr * 0.55, hr * 1.15, hr * 0.75), ell(hx - d * hr * 0.1, hy - hr * 0.95, hr * 0.85, hr * 0.55))
        cv.shape(tm, hz(hatc), bevel=s * 0.03, gloss=0.3, shadow=0, outline=0.45, ow=ow)
        cv.mul(arc(hx, hy - hr * 0.5, hr * 1.0, hr * 0.5, 200, 340, max(0.0015, s * 0.01)) * tm, 0.3)
    elif hat == 'fez':
        cv.shape(poly([(hx - hr * 0.8, hy - hr * 0.55), (hx + hr * 0.8, hy - hr * 0.55), (hx + hr * 0.65, hy - hr * 1.6), (hx - hr * 0.65, hy - hr * 1.6)]),
                 hz(hatc), bevel=s * 0.02, gloss=0.3, shadow=0, outline=0.45, ow=ow)
    elif hat == 'cap':      # Florentine cap: soft rounded crown
        cv.shape(union(ell(hx, hy - hr * 0.62, hr * 1.12, hr * 0.62), ell(hx - d * hr * 0.15, hy - hr * 0.95, hr * 0.9, hr * 0.5)),
                 hz(hatc), bevel=s * 0.03, gloss=0.3, shadow=0, outline=0.45, ow=ow)
    elif hat == 'beret':
        cv.shape(ell(hx + d * hr * 0.15, hy - hr * 0.75, hr * 1.35, hr * 0.42), hz(hatc), bevel=s * 0.02, gloss=0.3, shadow=0, outline=0.45, ow=ow)
    elif hat == 'flat':     # Tudor flat cap
        cv.shape(union(ell(hx, hy - hr * 0.72, hr * 1.5, hr * 0.32), ell(hx, hy - hr * 0.95, hr * 0.85, hr * 0.38)), hz(hatc), bevel=s * 0.015, gloss=0.3, shadow=0, outline=0.45, ow=ow)
    elif hat == 'tophat':
        cv.shape(union(rect(hx - hr * 0.78, hy - hr * 2.3, hx + hr * 0.78, hy - hr * 0.6), ell(hx, hy - hr * 0.62, hr * 1.25, hr * 0.25)),
                 hz(hatc), bevel=s * 0.015, gloss=0.4, shadow=0, outline=0.5, ow=ow)
    elif hat == 'hood':
        cv.shape(sub(ell(hx, hy - hr * 0.1, hr * 1.3, hr * 1.35), ell(hx + d * hr * 0.3, hy + hr * 0.2, hr * 0.75, hr * 0.85)), hz(hatc), bevel=s * 0.025, gloss=0.2, shadow=0, outline=0.45, ow=ow)
    elif hat == 'bonnet':
        cv.shape(sub(ell(hx - d * hr * 0.15, hy - hr * 0.25, hr * 1.35, hr * 1.25), ell(hx + d * hr * 0.45, hy + hr * 0.25, hr * 0.8, hr * 0.85)), hz(hatc), bevel=s * 0.025, gloss=0.2, shadow=0, outline=0.45, ow=ow)
    elif hat == 'crown':
        cm = union(rect(hx - hr * 0.75, hy - hr * 1.25, hx + hr * 0.75, hy - hr * 0.7),
                   poly([(hx - hr * 0.75, hy - hr * 1.2), (hx - hr * 0.55, hy - hr * 1.7), (hx - hr * 0.3, hy - hr * 1.2), (hx, hy - hr * 1.8),
                         (hx + hr * 0.3, hy - hr * 1.2), (hx + hr * 0.55, hy - hr * 1.7), (hx + hr * 0.75, hy - hr * 1.2)]))
        cv.shape(cm, hz('#f2c84a'), bevel=s * 0.012, gloss=0.8, shadow=0, outline=0.5, ow=ow)
    elif hat == 'helmet':
        cv.shape(union(ell(hx, hy - hr * 0.3, hr * 1.15, hr * 1.0) * (YN < hy - hr * 0.1), ell(hx, hy - hr * 0.15, hr * 1.6, hr * 0.22)),
                 hz(hatc), bevel=s * 0.02, gloss=0.6, shadow=0, outline=0.5, ow=ow)
    return hands[1], hands[0], (hx, hy), hr


def sorted_rect(p, q):
    return (min(p[0], q[0]), min(p[1], q[1]), max(p[0], q[0]), max(p[1], q[1]))


def stall_scale(cv, cx, cy, s, col='#d8a83a', pans=('#e0b040', '#e0b040'), tilt=0.0):
    """A hand balance on a stand: post, beam, two hanging pans. s = overall height."""
    ow = OW()
    post = union(rect(cx - s * 0.03, cy - s * 0.45, cx + s * 0.03, cy + s * 0.42), rrect(cx - s * 0.2, cy + s * 0.40, cx + s * 0.2, cy + s * 0.48, s * 0.03))
    shp(cv, post, col, bv=s * 0.025, gloss=0.6, sh=0.3)
    by0 = cy - s * 0.36
    dy = math.tan(math.radians(tilt)) * s * 0.42
    beam = line([(cx - s * 0.44, by0 + dy), (cx + s * 0.44, by0 - dy)], s * 0.045)
    shp(cv, beam, col, bv=s * 0.02, gloss=0.7, sh=0.15)
    shp(cv, ell(cx, cy - s * 0.45, s * 0.05), col, bv=s * 0.03, gloss=0.8, sh=0)
    for sx, pc, yy in ((-1, pans[0], by0 + dy), (1, pans[1], by0 - dy)):
        px = cx + sx * s * 0.42
        cm = lines([[(px, yy), (px - s * 0.14, yy + s * 0.34)], [(px, yy), (px + s * 0.14, yy + s * 0.34)]], max(mw(0.006, 0.0018), s * 0.012))
        cv.over('#4a3a22', cm * 0.9)
        pan = ell(px, yy + s * 0.34, s * 0.19, s * 0.07) * (YN >= yy + s * 0.32)
        pan = union(pan, ell(px, yy + s * 0.34, s * 0.19, s * 0.025))
        shp(cv, pan, pc, bv=s * 0.03, gloss=0.6, sh=0.2)


# ============================================================== TECHNOLOGIES (fin azure)
def hz_tech_caravan_trade():
    cv = Canvas(70101)
    cv.fill(vgrad('#071233', '#22366e', 0.0, 0.85))
    scatter_stars(cv, 22, 0.6, k=0.6)
    bright_star(cv, 0.76, 0.19, 0.016, k=1.0)
    # low dune line at the bottom
    dune = poly([(XMIN - 0.1, 0.84), (0.2, 0.80), (0.55, 0.83), (0.9, 0.79), (XMAX + 0.1, 0.82), (XMAX + 0.1, 1.1), (XMIN - 0.1, 1.1)], soft=1.0)
    cv.over(vgrad('#6a4c2a', '#3a2814', 0.8, 1.0), dune)
    cv.add('#a88050', np.clip(dune - shift(dune, 0, 0.01), 0, 1) * 0.5)
    camel(cv, 0.54, 0.875, 0.64, d=-1, col='#d4a258', step=0.6)
    return fin(cv, 'azure')


def hz_tech_bills_of_exchange():
    cv = Canvas(70102)
    K.interior(cv, '#0f2a1c', '#2f5a40')
    rng = cv.rng
    cx, cy, ang = 0.47, 0.53, 8
    sheet = rot(rect(cx - 0.33, cy - 0.25, cx + 0.33, cy + 0.25), ang, cx, cy)
    shp(cv, sheet, '#f0e2c0', bv=0.02, gloss=0.1, sh=0.4, ol=0.6)
    # the fold: lower third turned up, a crease with shading
    fold = rot(rect(cx - 0.33, cy + 0.07, cx + 0.33, cy + 0.25), ang, cx, cy)
    cv.over('#e2d0a8', fold * 0.9)
    cv.mul(rot(rect(cx - 0.33, cy + 0.065, cx + 0.33, cy + 0.085, soft=2), ang, cx, cy), 0.35)
    cv.add('#ffffff', rot(rect(cx - 0.33, cy + 0.088, cx + 0.33, cy + 0.10, soft=2), ang, cx, cy) * 0.4)
    # handwriting
    hw = []
    for k, (xa, xb) in enumerate(((0.20, 0.62), (0.18, 0.74), (0.18, 0.70), (0.18, 0.50))):
        hw.append(scribble(rng, cx - 0.33 + xa * 0.66 / 0.66 * 0.66 - 0.0, cx - 0.33 + xb * 0.66, cy - 0.17 + k * 0.058, 0.006, wav=0.02))
    hm = rot(lines(hw, 0.012), ang, cx, cy)
    cv.over('#6a3a1c', hm * 0.85)
    sig = rot(lines([scribble(rng, cx + 0.05, cx + 0.27, cy + 0.17, 0.012, wav=0.03)], 0.011), ang, cx, cy)
    cv.over('#6a3a1c', sig * 0.85)
    # wax seal on the fold
    sx, sy = cx - 0.17, cy + 0.17
    wax_seal(cv, sx, sy, 0.09)
    # goose quill across the sheet
    quill(cv, (0.24, 0.86), (0.86, 0.12), 0.06)
    return fin(cv, 'azure')


def hz_tech_double_entry_bookkeeping():
    cv = Canvas(70103)
    K.interior(cv, '#0c1a3a', '#28406e')
    # open ledger from above
    y0, y1 = 0.38, 0.88
    cover = rrect(0.08, y0 - 0.02, 0.92, y1 + 0.025, 0.02)
    shp(cv, cover, '#6a2420', bv=0.02, gloss=0.3, sh=0.45, ol=0.6)
    for sg in (-1, 1):
        x_in, x_out = 0.5 + sg * 0.006, 0.5 + sg * 0.40
        pg = poly([(x_in, y0 + 0.02), (x_out, y0), (x_out, y1), (x_in, y1 - 0.015)])
        shp(cv, pg, hgrad('#f6eedc', '#d8ccb0', 0.5 + sg * 0.4, 0.5) if sg > 0 else hgrad('#d8ccb0', '#f6eedc', 0.5, 0.1),
            bv=0.015, gloss=0.05, sh=0, ol=0.5)
        # column rules
        xs = sorted((x_in + sg * 0.05, x_out - sg * 0.11))
        rul = lines([[(xs[1], y0 + 0.03), (xs[1], y1 - 0.03)], [(xs[0], y0 + 0.03), (xs[0], y1 - 0.03)]], 0.006)
        cv.over('#b0605a', rul * pg * 0.7)
        # figures: short strokes in the right-hand column, ink black on the left page, red on the right
        ink = '#1a1a22' if sg < 0 else '#b02a22'
        fm = Z()
        for k in range(6):
            yy = y0 + 0.07 + k * 0.058
            fm = union(fm, line([(xs[1] + 0.012, yy), (x_out - sg * 0.02 if sg > 0 else xs[1] + 0.085, yy - 0.004)], 0.016))
            fm = union(fm, line([(xs[0] + 0.012, yy), (xs[0] + 0.13 - (k % 3) * 0.025, yy - 0.003)], 0.012))
        cv.over(ink, fm * pg * 0.85)
    cv.mul(rect(0.49, y0, 0.51, y1, soft=3), 0.5)
    # the gold balance line joining both totals
    bal = line([(0.13, y1 - 0.075), (0.87, y1 - 0.075)], 0.026)
    cv.glow(bal, '#ffd060', 0.02, 0.6)
    shp(cv, bal, '#f2c445', bv=0.01, gloss=0.8, sh=0, ol=0.5)
    shp(cv, line([(0.13, y1 - 0.045), (0.87, y1 - 0.045)], 0.012), '#f2c445', bv=0.004, gloss=0.6, sh=0, ol=0.4)
    # small scales above
    stall_scale(cv, 0.5, 0.215, 0.27, col='#f0c445', tilt=0)
    return fin(cv, 'azure')


def hz_tech_central_banking():
    cv = Canvas(70104)
    K.interior(cv, '#0a1230', '#263a70', cy=0.36)
    # facade: crimson recess behind the colonnade, columns, entablature, pediment
    x0, x1, top, base = 0.13, 0.87, 0.14, 0.66
    shp(cv, rect(x0 + 0.02, 0.33, x1 - 0.02, base), '#7a1a26', bv=0.01, gloss=0.1, sh=0.4)
    cv.mul(rect(x0 + 0.02, 0.33, x1 - 0.02, 0.40, soft=4), 0.4)
    K.columns(cv, x0 + 0.02, x1 - 0.02, 0.34, base - 0.02, 6, '#ece4d2')
    shp(cv, rect(x0 - 0.01, 0.275, x1 + 0.01, 0.345), '#f2ecdc', bv=0.012, gloss=0.3, sh=0.2)
    cv.mul(rect(x0, 0.31, x1, 0.316), 0.25)
    ped = poly([(x0 - 0.03, 0.28), (0.5, top), (x1 + 0.03, 0.28)])
    shp(cv, ped, '#ece4d2', bv=0.025, depth=1.2, sh=0.25)
    shp(cv, poly([(x0 + 0.08, 0.262), (0.5, top + 0.045), (x1 - 0.08, 0.262)]), '#9a2030', bv=0.01, sh=0, ol=0.3)
    for k in range(3):
        shp(cv, rect(x0 - 0.04 - k * 0.02, base - 0.02 + k * 0.03, x1 + 0.04 + k * 0.02, base + 0.012 + k * 0.03), '#d8d0bc', bv=0.008, sh=0.15, ol=0.45)
    # stack of gold bars in front of the steps
    for (bx, bb) in ((0.33, 0.90), (0.50, 0.90), (0.67, 0.90), (0.415, 0.815), (0.585, 0.815), (0.50, 0.73)):
        gold_bar(cv, bx, bb, 0.17, 0.065)
    cv.glow(ell(0.5, 0.82, 0.2, 0.1), '#ffd060', 0.05, 0.25)
    return fin(cv, 'azure')


def hz_tech_advertising():
    cv = Canvas(70105)
    cv.fill(vgrad('#0e1a40', '#2a3a78', 0.0, 0.85))
    cv.add(rgrad(0.15, 0.30, 0.45, '#ffb860', '#000000'), full3('#ffffff')[..., 0] * 0.25)
    cv.over(vgrad('#1a1e2a', '#0c0e14', 0.84, 1.0), band(0.84, 1.2))
    cx, y_top, y_bot, r = 0.5, 0.30, 0.86, 0.17
    body = rect(cx - r, y_top, cx + r, y_bot)
    shp(cv, body, '#d8d0c0', bv=0.0, gloss=0, sh=0.4, ol=0.6)
    # posters (overlapping blocks) wrapped round the column
    rng = cv.rng
    posters = [(-1.0, 0.31, -0.15, 0.55, '#d8302a'), (-0.25, 0.32, 0.55, 0.50, '#f2c230'), (0.45, 0.31, 1.0, 0.60, '#2a5ab8'),
               (-1.0, 0.54, -0.05, 0.84, '#2a5ab8'), (-0.15, 0.48, 0.65, 0.70, '#f4f0e4'), (0.50, 0.58, 1.0, 0.85, '#d8302a'),
               (-0.10, 0.68, 0.55, 0.85, '#f2c230')]
    for (u0, y0_, u1, y1_, c) in posters:
        pm = rect(cx + u0 * r, y0_, cx + u1 * r, y1_) * body
        flatp(cv, pm, c, ol=0.45)
    # bold abstract shapes on the posters
    shp(cv, ell(cx - 0.07, 0.42, 0.045), '#f2c230', bv=0.01, sh=0, ol=0.4)
    flatp(cv, poly([(cx + 0.02, 0.45), (cx + 0.07, 0.36), (cx + 0.12, 0.45)]) * body, '#d8302a', ol=0.4)
    flatp(cv, rect(cx - 0.02, 0.555, cx + 0.10, 0.575) * body, '#2a5ab8')
    flatp(cv, rect(cx - 0.02, 0.60, cx + 0.07, 0.618) * body, '#2a5ab8')
    shp(cv, star(cx + 0.12, 0.70, 0.04, 5, 0.45) * body, '#f4f0e4', bv=0.006, sh=0, ol=0.4)
    flatp(cv, ell(cx - 0.11, 0.72, 0.04, 0.05) * body, '#d8302a', ol=0.3)
    # cylinder shading
    u = np.clip((XN - cx) / r, -1, 1)
    shade = 0.55 + 0.6 * np.clip(np.cos((u + 0.35) * 1.25), 0, 1)
    cv.img = cv.img * (1 - body[..., None]) + cv.img * body[..., None] * shade[..., None]
    cv.add('#ffffff', body * np.clip(1 - np.abs(u + 0.45) / 0.12, 0, 1) * 0.22)
    # cornice ring, dome cap with finial, foot ring
    shp(cv, rrect(cx - r - 0.03, y_top - 0.035, cx + r + 0.03, y_top + 0.005, 0.01), '#2e5a44', bv=0.012, gloss=0.4, sh=0.2)
    dm = ell(cx, y_top - 0.034, r + 0.01, 0.13) * (YN < y_top - 0.034)
    shp(cv, dm, '#3a7a5a', bv=0.04, depth=1.4, gloss=0.5, sh=0.15)
    shp(cv, union(rect(cx - 0.008, 0.10, cx + 0.008, 0.16), ell(cx, 0.10, 0.02)), '#d8b048', bv=0.008, gloss=0.8, sh=0)
    shp(cv, rrect(cx - r - 0.025, y_bot - 0.03, cx + r + 0.025, y_bot + 0.01, 0.01), '#2e5a44', bv=0.012, gloss=0.4, sh=0.3)
    return fin(cv, 'azure')


def hz_tech_distributed_ledgers():
    cv = Canvas(70106)
    K.interior(cv, '#141c24', '#34424e')
    pts = [(0.185, 0.63), (0.47, 0.50), (0.755, 0.37)]
    sz, dp = 0.10, 0.036
    # links between the blocks: short metal bars with cyan light running through them
    lk = lines([[pts[0], pts[1]], [pts[1], pts[2]]], 0.06)
    cv.glow(lk, '#30e0ff', 0.06, 1.0)
    shp(cv, lk, '#46586a', bv=0.02, gloss=0.6, sh=0.25)
    core = lines([[pts[0], pts[1]], [pts[1], pts[2]]], 0.02)
    cv.glow(core, '#40f0ff', 0.02, 0.9)
    cv.add('#c8fcff', core)
    for (x, y) in pts:
        top = poly([(x - sz, y - sz), (x - sz + dp, y - sz - dp), (x + sz + dp, y - sz - dp), (x + sz, y - sz)])
        side = poly([(x + sz, y - sz), (x + sz + dp, y - sz - dp), (x + sz + dp, y + sz - dp), (x + sz, y + sz)])
        front = rect(x - sz, y - sz, x + sz, y + sz)
        cv.glow(union(front, top, side), '#20c8f0', 0.04, 0.6)
        shp(cv, union(front, top, side), '#d8e4ec', bv=0.0, sh=0.35, ol=0.65)
        cv.over('#ffffff', top * 0.9)
        cv.over('#7a8c9c', side * 0.9)
        shp(cv, rect(x - sz + 0.012, y - sz + 0.012, x + sz - 0.012, y + sz - 0.012), vgrad('#eaf2f8', '#b4c6d4', y - sz, y + sz),
            bv=0.02, gloss=0.4, sh=0, ol=0.3)
        cv.over('#30d8ff', rect(x - sz + 0.012, y - sz + 0.012, x + sz - 0.012, y - sz + 0.032) * 0.85)
        kh = union(ell(x, y - 0.010, 0.030), poly([(x - 0.017, y + 0.004), (x + 0.017, y + 0.004), (x + 0.028, y + 0.062), (x - 0.028, y + 0.062)]))
        cv.shape(kh, '#141c24', bevel=0.01, depth=-1.0, gloss=0, shadow=0, outline=0.3, ow=0.006)
    return fin(cv, 'azure')


# ============================================================== ORDINARY BUILDINGS
def hz_caravanserai():
    cv = Canvas(70201)
    K.sky(cv, 'day', ground='#c8a46a', horizon=0.80, clouds=0.25)
    wallc, trim = '#d2aa72', '#b8603a'
    # back wall and corner towers (the square seen slightly from above: the far wall shows over the front one)
    shp(cv, rect(0.17, 0.40, 0.83, 0.50), darken(wallc, 0.18), bv=0.01, sh=0.2)
    fw = rect(0.10, 0.46, 0.90, 0.80)
    shp(cv, fw, wallc, bv=0.012, gloss=0.1, sh=0.35)
    # brick courses
    cv.mul(lines([[(0.10, 0.52 + k * 0.06), (0.90, 0.52 + k * 0.06)] for k in range(5)], 0.004) * fw, 0.18)
    cv.over(trim, rect(0.10, 0.46, 0.90, 0.485) * 0.9)
    for tx in (0.11, 0.89):
        tm = union(rect(tx - 0.055, 0.42, tx + 0.055, 0.81), ell(tx, 0.42, 0.055, 0.02))
        shp(cv, tm, lighten(wallc, 0.06), bv=0.03, depth=1.4, gloss=0.2, sh=0.3)
        cv.over(trim, rect(tx - 0.055, 0.44, tx + 0.055, 0.46) * 0.9)
    # the tall portal (pishtaq) with its pointed arch
    pm = rect(0.33, 0.24, 0.67, 0.81)
    shp(cv, pm, lighten(wallc, 0.1), bv=0.02, gloss=0.2, sh=0.4)
    frame = sub(rect(0.355, 0.27, 0.645, 0.81), parch(0.5, 0.48, 0.22, 0.81, 0.72))
    cv.over(trim, frame * 0.25)
    cv.over(trim, sub(rect(0.345, 0.255, 0.655, 0.81), rect(0.36, 0.272, 0.64, 0.82)) * 0.9)
    cv.over('#2f7ab8', rect(0.37, 0.282, 0.63, 0.30) * 0.85)
    door = parch(0.5, 0.50, 0.20, 0.81, 0.72)
    cv.shape(door, vgrad('#3a2216', '#1c120c', 0.35, 0.81), bevel=0.02, depth=-1.0, gloss=0, shadow=0, outline=0.5, ow=0.01)
    cv.add('#f0c070', rect(0.42, 0.66, 0.58, 0.81) * door * 0.25)
    # camel resting by the gate
    camel(cv, 0.205, 0.875, 0.34, d=1, col='#c08a4a', lying=True, bags=False, bell=False)
    return fin(cv, 'bronze')


def hz_money_changer():
    cv = Canvas(70202)
    K.interior(cv, '#2e1a10', '#6a4428', cy=0.40)
    # bench: top seen slightly from above, green cloth draped over the front
    top = poly([(0.14, 0.56), (0.86, 0.56), (0.94, 0.66), (0.06, 0.66)])
    for lx in (0.12, 0.88):
        shp(cv, rect(lx - 0.025, 0.66, lx + 0.025, 0.92), '#7a4a24', bv=0.01, gloss=0.2, sh=0.3)
    cloth = union(top, poly([(0.06, 0.66), (0.94, 0.66), (0.93, 0.80), (0.07, 0.80)]))
    shp(cv, cloth, '#2a7a3a', bv=0.015, gloss=0.15, sh=0.4, ol=0.6)
    cv.over('#3a9a4a', top * 0.6)
    cv.mul(lines([[(0.07 + 0.086 * k, 0.67), (0.07 + 0.086 * k + 0.004, 0.80)] for k in range(11)], 0.008) * cloth, 0.2)
    fr = Z()
    for k in range(22):
        xx = 0.08 + k * 0.04
        fr = union(fr, line([(xx, 0.80), (xx, 0.835)], 0.008))
    shp(cv, fr, '#d8b048', bv=0.002, gloss=0.4, sh=0, ol=0.3)
    # scale in the middle, coin stacks: gold, silver, copper
    stall_scale(cv, 0.5, 0.41, 0.32, col='#d8b048', tilt=-6)
    coin_stack(cv, 0.22, 0.655, 0.075, 5, '#f1cc5a')
    coin_stack(cv, 0.33, 0.68, 0.06, 3, '#f1cc5a')
    coin_stack(cv, 0.72, 0.655, 0.075, 4, '#cfd6de')
    coin_stack(cv, 0.83, 0.68, 0.06, 2, '#cfd6de')
    coin_stack(cv, 0.58, 0.70, 0.06, 2, '#c8723a')
    coin_stack(cv, 0.43, 0.70, 0.055, 1, '#c8723a')
    return fin(cv, 'bronze')


def open_hand(cv, wx, wy, s, ang, skin, thumb=1, sleeve=None, cuff=None, arm_len=0.9, back=False):
    """A hand seen flat (palm or back towards the viewer), built pointing UP from the wrist (wx, wy) and then rotated
    by ang degrees counter-clockwise. thumb = +1 / -1 puts the thumb on the right / left of the upright hand.
    sleeve: draws the forearm in a sleeve from below the wrist."""
    def R(m):
        return rot(m, ang, wx, wy)
    ow = OW()
    if sleeve is not None:
        arm = R(rrect(wx - s * 0.30, wy - s * 0.02, wx + s * 0.30, wy + s * arm_len, s * 0.1))
        shp(cv, arm, sleeve, bv=s * 0.12, gloss=0.25, sh=0.35, ol=0.6)
        if cuff is not None:
            shp(cv, R(rrect(wx - s * 0.32, wy - s * 0.02, wx + s * 0.32, wy + s * 0.16, s * 0.05)), cuff, bv=s * 0.06, gloss=0.4, sh=0, ol=0.5)
    palm = rrect(wx - s * 0.25, wy - s * 0.56, wx + s * 0.25, wy - s * 0.02, s * 0.14)
    fingers = []
    for (fx, L, a) in ((-0.185, 0.30, 6), (-0.062, 0.38, 2), (0.062, 0.36, -2), (0.185, 0.29, -7)):
        bx, by = wx + fx * s * thumb, wy - s * 0.50
        ar = math.radians(a * thumb)
        fingers.append(line([(bx, by), (bx - math.sin(ar) * L * s, by - math.cos(ar) * L * s)], s * 0.105))
    th0 = (wx + thumb * s * 0.20, wy - s * 0.14)
    th1 = (wx + thumb * s * 0.40, wy - s * 0.30)
    th2 = (wx + thumb * s * 0.47, wy - s * 0.46)
    thumbm = line([th0, th1, th2], s * 0.13)
    hm = R(union(palm, thumbm, *fingers))
    shp(cv, hm, skin, bv=s * 0.08, gloss=0.25, sh=0.35, ol=0.65)
    # creases between the fingers and across the palm, nails on the back of the hand
    gaps = Z()
    for fx in (-0.124, 0.0, 0.124):
        gx = wx + fx * s * thumb
        gaps = union(gaps, line([(gx, wy - s * 0.52), (gx, wy - s * 0.80)], max(0.004, s * 0.018)))
    cv.mul(R(gaps) * hm, 0.45)
    if back:
        nails = Z()
        for (fx, L, a) in ((-0.185, 0.30, 6), (-0.062, 0.38, 2), (0.062, 0.36, -2), (0.185, 0.29, -7)):
            bx, by = wx + fx * s * thumb, wy - s * 0.50
            ar = math.radians(a * thumb)
            nails = union(nails, ell(bx - math.sin(ar) * (L - 0.05) * s, by - math.cos(ar) * (L - 0.05) * s, s * 0.035, s * 0.045))
        cv.add('#ffffff', R(nails) * 0.35)
        cv.mul(R(line([(wx - s * 0.16, wy - s * 0.42), (wx + s * 0.16, wy - s * 0.44)], max(0.004, s * 0.015))) * hm, 0.2)
    else:
        cv.mul(R(arc(wx, wy - s * 0.26, s * 0.20, s * 0.14, 200, 330, max(0.004, s * 0.016))) * hm, 0.3)
    return hm


def hz_hawala_office():
    cv = Canvas(70203)
    K.interior(cv, '#0c3238', '#2a6a6c', cy=0.38)
    # counter with a brass bell
    shp(cv, rect(0.04, 0.80, 0.96, 0.98), '#7a4a26', bv=0.015, gloss=0.2, sh=0.4)
    shp(cv, rect(0.02, 0.76, 0.98, 0.81), '#a06a3a', bv=0.012, gloss=0.4, sh=0.3)
    cv.mul(lines([[(0.04, 0.88), (0.96, 0.88)]], 0.006), 0.25)
    for px in (0.25, 0.5, 0.75):
        cv.mul(rect(px - 0.004, 0.81, px + 0.004, 0.98), 0.3)
    bx, by = 0.22, 0.765
    shp(cv, ell(bx, by - 0.003, 0.075, 0.016), '#8a6a2a', bv=0.006, gloss=0.4, sh=0.3)
    bel = ell(bx, by - 0.012, 0.062, 0.06) * (YN < by - 0.012)
    shp(cv, bel, '#e8b840', bv=0.025, gloss=0.9, sh=0)
    shp(cv, union(rect(bx - 0.007, by - 0.10, bx + 0.007, by - 0.065), ell(bx, by - 0.102, 0.016, 0.009)), '#e8b840', bv=0.006, gloss=0.8, sh=0)
    # receiving hand from the right, palm open towards us, reaching up-left
    open_hand(cv, 0.70, 0.64, 0.25, 48, '#a8704a', thumb=1, sleeve='#c8963a', cuff='#f2e8d0')
    # the folded note
    note = rot(rrect(0.36, 0.38, 0.56, 0.48, 0.008), 18, 0.46, 0.43)
    shp(cv, note, '#f8f4ea', bv=0.012, gloss=0.2, sh=0.4, ol=0.65)
    cv.mul(rot(rect(0.457, 0.38, 0.463, 0.48, soft=1.5), 18, 0.46, 0.43), 0.35)
    cv.over('#2a6a6c', rot(line([(0.385, 0.415), (0.44, 0.413)], 0.008), 18, 0.46, 0.43) * 0.7)
    # giving hand from the upper left, back of the hand towards us, fingertips on the note
    open_hand(cv, 0.25, 0.21, 0.24, -128, '#d8a47a', thumb=-1, sleeve='#f2eee4', cuff='#3a8a8a', back=True)
    return fin(cv, 'bronze')


def hz_counting_house():
    cv = Canvas(70204)
    K.interior(cv, '#5a3a10', '#b08a3a', cy=0.40)
    wood, dk = '#5a321a', '#3a1e0e'
    # legs and stretcher
    for lx in (0.20, 0.80):
        shp(cv, rect(lx - 0.03, 0.48, lx + 0.03, 0.93), wood, bv=0.012, gloss=0.25, sh=0.35)
    shp(cv, rect(0.20, 0.86, 0.80, 0.885), dk, bv=0.008, sh=0.2)
    # iron strongbox under the desk
    sb = rrect(0.31, 0.66, 0.69, 0.86, 0.012)
    shp(cv, sb, '#5a6068', bv=0.02, gloss=0.4, sh=0.4)
    shp(cv, rrect(0.30, 0.64, 0.70, 0.69, 0.01), '#6a7078', bv=0.012, gloss=0.5, sh=0.2)
    straps = rects([(0.36, 0.64, 0.39, 0.86), (0.61, 0.64, 0.64, 0.86)])
    shp(cv, straps, '#3a3e44', bv=0.006, gloss=0.4, sh=0, ol=0.4)
    rv = ells([(x, y, 0.008, 0.008) for x in (0.375, 0.625) for y in (0.70, 0.76, 0.82)])
    cv.add('#c8d0d8', rv * 0.7)
    shp(cv, rrect(0.47, 0.72, 0.53, 0.79, 0.01), '#c8a040', bv=0.01, gloss=0.8, sh=0.1)
    cv.over('#1a1a1a', union(ell(0.5, 0.745, 0.009), rect(0.496, 0.745, 0.504, 0.772)) * 0.95)
    # desk body and sloping top (seen from the side front, the slope rising to the back)
    shp(cv, poly([(0.14, 0.49), (0.86, 0.49), (0.86, 0.56), (0.14, 0.56)]), wood, bv=0.012, gloss=0.25, sh=0.35)
    slope = poly([(0.10, 0.50), (0.90, 0.50), (0.84, 0.32), (0.16, 0.32)])
    shp(cv, slope, '#6e3e20', bv=0.012, gloss=0.35, sh=0.3)
    shp(cv, rect(0.14, 0.28, 0.86, 0.325), wood, bv=0.01, gloss=0.3, sh=0.2)
    # open ledger on the slope
    for sg in (-1, 1):
        pg = poly([(0.5, 0.335), (0.5 + sg * 0.30, 0.325), (0.5 + sg * 0.33, 0.49), (0.5, 0.495)])
        shp(cv, pg, '#f2e8d0', bv=0.012, gloss=0.05, sh=0.15, ol=0.5)
        lm = lines([[(0.5 + sg * 0.04, 0.37 + k * 0.03), (0.5 + sg * (0.26 + k * 0.006), 0.367 + k * 0.03)] for k in range(4)], 0.007)
        cv.mul(lm * pg, 0.45)
    cv.mul(rect(0.495, 0.33, 0.505, 0.495, soft=2), 0.5)
    # inkwell with quill on the top ledge
    shp(cv, union(rrect(0.70, 0.205, 0.80, 0.285, 0.015), rect(0.725, 0.19, 0.775, 0.21)), '#20242c', bv=0.015, gloss=0.8, sh=0.3)
    quill(cv, (0.745, 0.215), (0.60, 0.07), 0.045)
    return fin(cv, 'bronze')


def hz_clearing_house():
    cv = Canvas(70205)
    K.interior(cv, '#8a9096', '#dfe3e6', cy=0.42)
    stall_scale(cv, 0.5, 0.60, 0.52, col='#d8a83a', tilt=0)
    for ang, cx_, cy_ in ((30, 0.5, 0.33), (-30, 0.5, 0.33)):
        w, h, th = 0.25, 0.105, 0.04
        stack = rot(rrect(cx_ - w, cy_ - h, cx_ + w, cy_ + h + th, 0.012), ang, cx_, cy_)
        shp(cv, stack, '#e6dcc4', bv=0.012, gloss=0.1, sh=0.4, ol=0.6)
        edges = Z()
        for k in range(1, 6):
            edges = union(edges, rot(line([(cx_ - w, cy_ + h + th * k / 6), (cx_ + w, cy_ + h + th * k / 6)], 0.005), ang, cx_, cy_))
        cv.mul(edges * stack, 0.25)
        face = rot(rrect(cx_ - w, cy_ - h, cx_ + w, cy_ + h, 0.012), ang, cx_, cy_)
        shp(cv, face, '#f4ecd6', bv=0.012, gloss=0.15, sh=0, ol=0.5)
        border = sub(face, rot(rect(cx_ - w + 0.02, cy_ - h + 0.02, cx_ + w - 0.02, cy_ + h - 0.02), ang, cx_, cy_))
        cv.over('#2a6a4a', border * 0.85)
        wl = rot(lines([scribble(cv.rng, cx_ - 0.20, cx_ + 0.06, cy_ - 0.04, 0.006, wav=0.02), [(cx_ - 0.20, cy_ + 0.05), (cx_ + 0.10, cy_ + 0.05)]], 0.01), ang, cx_, cy_)
        cv.over('#2a4a3a', wl * 0.8)
        shp(cv, rot(rrect(cx_ + 0.13, cy_ - 0.05, cx_ + 0.22, cy_ + 0.02, 0.006), ang, cx_, cy_), '#d8b048', bv=0.006, gloss=0.6, sh=0, ol=0.4)
        band_ = rot(rect(cx_ - 0.045, cy_ - h - 0.006, cx_ + 0.045, cy_ + h + th + 0.006), ang, cx_, cy_)
        shp(cv, band_, '#1e5a3a', bv=0.01, gloss=0.4, sh=0.15, ol=0.5)
    return fin(cv, 'steel')


def hz_trade_mark_registry():
    cv = Canvas(70206)
    K.interior(cv, '#0c2a1a', '#2a5a3a')
    cx, cy, ang = 0.46, 0.50, 6
    lab = rot(rrect(cx - 0.32, cy - 0.27, cx + 0.32, cy + 0.27, 0.05), ang, cx, cy)
    shp(cv, lab, '#f4ead2', bv=0.02, gloss=0.15, sh=0.45, ol=0.65)
    inner = sub(rot(rrect(cx - 0.29, cy - 0.24, cx + 0.29, cy + 0.24, 0.035), ang, cx, cy), rot(rrect(cx - 0.275, cy - 0.225, cx + 0.275, cy + 0.225, 0.03), ang, cx, cy))
    cv.over('#1a1a1a', inner * 0.8)
    # an invented maker's mark: a dark blue fish above one wavy line
    fx, fy = cx - 0.02, cy - 0.05
    fish = union(ell(fx + 0.03, fy, 0.15, 0.075),
                 poly([(fx - 0.10, fy), (fx - 0.21, fy - 0.075), (fx - 0.185, fy), (fx - 0.21, fy + 0.075)]),
                 poly([(fx - 0.02, fy - 0.06), (fx + 0.04, fy - 0.115), (fx + 0.08, fy - 0.06)]))
    fish = rot(fish, ang, cx, cy)
    shp(cv, fish, '#1c3a7a', bv=0.02, gloss=0.35, sh=0.1, ol=0.5)
    cv.add('#ffffff', rot(ell(fx + 0.12, fy - 0.015, 0.014), ang, cx, cy) * 0.9)
    wave = rot(line([(cx - 0.22 + 0.02 * i, cy + 0.12 + 0.018 * math.sin(i * 1.3)) for i in range(20)], 0.022), ang, cx, cy)
    shp(cv, wave, '#1c3a7a', bv=0.006, gloss=0.3, sh=0, ol=0.4)
    # round official seal (black ink stamp ring) overlapping the corner
    sx, sy, r = 0.69, 0.69, 0.135
    seal = sub(ell(sx, sy, r), ell(sx, sy, r * 0.82))
    seal = union(seal, sub(ell(sx, sy, r * 0.66), ell(sx, sy, r * 0.58)))
    ticks = Z()
    for k in range(24):
        a = 2 * math.pi * k / 24
        ticks = union(ticks, line([(sx + r * 0.68 * math.cos(a), sy + r * 0.68 * math.sin(a)), (sx + r * 0.78 * math.cos(a), sy + r * 0.78 * math.sin(a))], 0.008))
    seal = union(seal, ticks, star(sx, sy, r * 0.42, 5, 0.45))
    tex = np.clip(0.75 + (noise(cv.rng, 30, 2) - 0.5) * 1.2, 0, 1)
    cv.over('#141414', seal * tex * 0.9)
    return fin(cv, 'steel')


def hz_display_windows():
    cv = Canvas(70207)
    cv.fill(vgrad('#070c22', '#18234a', 0.0, 0.9))
    # shop front
    shp(cv, rect(0.06, 0.20, 0.94, 0.90), '#3a2a2a', bv=0.012, gloss=0.2, sh=0.3)
    win = rect(0.13, 0.36, 0.87, 0.80)
    cv.over(rgrad(0.5, 0.55, 0.55, '#fff2b0', '#e8a030'), win)
    # goods: hat on a stand, dress on a form, pyramid of boxes
    shp(cv, union(rect(0.235, 0.62, 0.245, 0.78), ell(0.24, 0.785, 0.05, 0.012)), '#5a3a20', bv=0.004, sh=0.2, ol=0.4)
    shp(cv, union(ell(0.24, 0.60, 0.085, 0.022), ell(0.24, 0.565, 0.045, 0.045) * (YN < 0.60)), '#2a3a8a', bv=0.015, gloss=0.4, sh=0.25)
    cv.over('#d8302a', rect(0.195, 0.575, 0.285, 0.59) * ell(0.24, 0.565, 0.046, 0.05))
    dress = union(poly([(0.46, 0.46), (0.54, 0.46), (0.53, 0.55), (0.60, 0.77), (0.40, 0.77), (0.47, 0.55)]), ell(0.5, 0.445, 0.035, 0.02))
    shp(cv, union(rect(0.497, 0.40, 0.503, 0.78), ell(0.5, 0.40, 0.012)), '#5a3a20', bv=0.003, sh=0, ol=0.4)
    shp(cv, dress, '#c8283a', bv=0.02, gloss=0.35, sh=0.3)
    cv.over('#f4e8c0', rect(0.465, 0.535, 0.535, 0.55) * dress * 0.9)
    for (bx, by, bw, bh, c) in ((0.70, 0.78, 0.075, 0.06, '#2a7a5a'), (0.78, 0.78, 0.075, 0.06, '#f2eee0'), (0.74, 0.72, 0.075, 0.06, '#d8a030')):
        bm = rect(bx - bw / 2, by - bh, bx + bw / 2, by)
        shp(cv, bm, c, bv=0.01, gloss=0.3, sh=0.25)
        cv.over('#c8283a', union(rect(bx - 0.006, by - bh, bx + 0.006, by), rect(bx - bw / 2, by - bh / 2 - 0.005, bx + bw / 2, by - bh / 2 + 0.005)) * bm * 0.9)
    # window frame and mullions, glass sheen
    cv.shape(sub(rect(0.12, 0.35, 0.88, 0.81), rect(0.135, 0.365, 0.865, 0.795)), '#1a1414', bevel=0.004, shadow=0, outline=0.4)
    cv.add('#ffffff', poly([(0.62, 0.37), (0.70, 0.37), (0.55, 0.79), (0.47, 0.79)], soft=2) * 0.12)
    cv.glow(win, '#ffc860', 0.05, 0.3)
    # light pool on the pavement
    cv.over('#2a2a30', band(0.86, 1.2))
    cv.add('#ffc860', ell(0.5, 0.88, 0.42, 0.05, soft=6) * 0.35)
    # striped awning with scalloped edge
    aw = poly([(0.08, 0.22), (0.92, 0.22), (0.98, 0.34), (0.02, 0.34)])
    sc = ells([(0.02 + 0.06 * (k + 0.5), 0.34, 0.03, 0.022) for k in range(16)])
    awm = union(aw, sc * (YN > 0.33))
    stripes = Z()
    for k in range(16):
        if k % 2 == 0:
            x0_ = 0.02 + 0.06 * k
            stripes = union(stripes, poly([(0.08 + (x0_ - 0.02) * 0.84 / 0.96, 0.22), (0.08 + (x0_ + 0.04) * 0.84 / 0.96, 0.22), (x0_ + 0.06, 0.37), (x0_, 0.37)]))
    shp(cv, awm, '#f4f0e6', bv=0.02, gloss=0.2, sh=0.45)
    cv.over('#d02a2a', stripes * awm * 0.95)
    cv.mul(awm * np.clip((YN - 0.22) / 0.14, 0, 1) * 0.25, 1.0)
    return fin(cv, 'steel')


def hz_provenance_ledger():
    cv = Canvas(70208)
    K.interior(cv, '#16181c', '#3a3e44')
    # chain of small linked blocks arcing from the crate to the leaf and the gem
    path = bez((0.32, 0.56), (0.48, 0.10), (0.80, 0.40), 20)
    blocks = [path[i] for i in (3, 8, 13)]
    ch = line(path, 0.016)
    cv.glow(ch, '#30e0ff', 0.03, 0.8)
    cv.add('#a8f6ff', ch * 0.9)
    for (x, y) in blocks:
        s = 0.045
        m = rrect(x - s, y - s, x + s, y + s, 0.008)
        cv.glow(m, '#20d0ff', 0.03, 0.6)
        shp(cv, m, '#e4f2f8', bv=0.012, gloss=0.5, sh=0.25, ol=0.6)
        cv.over('#30d0f0', rect(x - s + 0.01, y - s + 0.01, x + s - 0.01, y - s + 0.022) * 0.9)
    # leaf and gemstone at the end of the chain
    lf = X.leaf(0.83, 0.25, 0.20, 40)
    shp(cv, lf, '#4ab84a', bv=0.02, gloss=0.4, sh=0.3)
    cv.mul(line([(0.77, 0.30), (0.88, 0.20)], 0.006) * lf, 0.35)
    gx, gy, gr = 0.80, 0.52, 0.085
    gem = poly([(gx - gr, gy - gr * 0.35), (gx - gr * 0.55, gy - gr * 0.8), (gx + gr * 0.55, gy - gr * 0.8), (gx + gr, gy - gr * 0.35), (gx, gy + gr)])
    cv.glow(gem, '#bff4ff', 0.03, 0.5)
    shp(cv, gem, '#d8f6ff', bv=0.0, gloss=0, sh=0.35, ol=0.65)
    for (pts, c) in (([(gx - gr, gy - gr * 0.35), (gx - gr * 0.3, gy - gr * 0.35), (gx, gy + gr)], '#8ad8f0'),
                     ([(gx + gr, gy - gr * 0.35), (gx + gr * 0.3, gy - gr * 0.35), (gx, gy + gr)], '#5ab0d8'),
                     ([(gx - gr * 0.3, gy - gr * 0.35), (gx + gr * 0.3, gy - gr * 0.35), (gx, gy + gr)], '#b8ecfc'),
                     ([(gx - gr * 0.55, gy - gr * 0.8), (gx + gr * 0.55, gy - gr * 0.8), (gx + gr * 0.3, gy - gr * 0.35), (gx - gr * 0.3, gy - gr * 0.35)], '#ffffff')):
        cv.over(c, poly(pts) * 0.9)
    cv.add('#ffffff', star(gx - gr * 0.3, gy - gr * 0.55, 0.03, 4, 0.25) * 0.9)
    # shipping crate
    front = rect(0.10, 0.56, 0.50, 0.90)
    top = poly([(0.10, 0.56), (0.20, 0.49), (0.60, 0.49), (0.50, 0.56)])
    side = poly([(0.50, 0.56), (0.60, 0.49), (0.60, 0.83), (0.50, 0.90)])
    shp(cv, union(front, top, side), '#a8743e', bv=0.0, sh=0.45, ol=0.65)
    cv.over('#c89a5a', top * 0.95)
    cv.over('#7a5028', side * 0.95)
    cv.mul(lines([[(0.10, 0.56 + 0.085 * k), (0.50, 0.56 + 0.085 * k)] for k in range(1, 4)], 0.006) * front, 0.35)
    bat = union(rect(0.10, 0.56, 0.135, 0.90), rect(0.465, 0.56, 0.50, 0.90), line([(0.12, 0.88), (0.48, 0.58)], 0.03))
    shp(cv, bat, '#8a5a2c', bv=0.01, gloss=0.2, sh=0.15, ol=0.5)
    return fin(cv, 'steel')


# ============================================================== WONDERS (icon + splash)
def hz_sultan_han():
    cv = Canvas(70301)
    if ICON:
        _sultan_icon(cv)
    else:
        _sultan_splash(cv)
    return fin(cv, 'gold', 'gold')


def carve_pattern(cv, m, scale, col, k=0.45, kind='star'):
    """Geometric carving inside mask m: darker grooves in a star / lattice pattern."""
    f = 2 * math.pi / scale
    if kind == 'star':
        # interlaced lattice: diagonal grooves plus a square grid, crossing in eight-pointed knots
        a1 = np.abs(np.sin(f * (XN + YN) / 1.414))
        a2 = np.abs(np.sin(f * (XN - YN) / 1.414))
        a3 = np.abs(np.sin(f * XN))
        a4 = np.abs(np.sin(f * YN))
        g = np.minimum(np.minimum(a1, a2), np.minimum(a3, a4) * 1.6)
        th = mw(0.30, 0.16)
        pat = np.clip((th - g) / th * 2.0, 0, 1)
    else:
        g = np.abs(np.sin(f * (XN + YN))) * np.abs(np.sin(f * (XN - YN)))
        pat = np.clip((0.12 - g) * 8, 0, 1)
    cv.mul(pat * m, k)
    cv.add('#fff4d8', shift(pat, -0.002, -0.002) * m * (1 - pat) * k * 0.4)


def muqarnas(cv, x0, x1, y0, y1, rows, col, dark):
    """Stalactite hood: rows of small pointed niches, each row offset by half a cell."""
    h = (y1 - y0) / rows
    for r_ in range(rows):
        n = 3 + r_ * 2
        w = (x1 - x0) / n
        for i in range(n):
            cx = x0 + w * (i + 0.5)
            yb = y0 + h * (r_ + 1)
            cell = parch(cx, yb - h * 0.45, w * 0.82, yb, 0.75)
            cv.shape(cell, dark, bevel=w * 0.2, depth=-1.0, gloss=0, shadow=0, outline=0.35, ow=mw(0.006, 0.002))
            cv.add(lighten(col, 0.5), np.clip(cell - shift(cell, w * 0.06, h * 0.06), 0, 1) * 0.0)


def portal(cv, cx, top, base, w, stone='#e0b26a', carve=True, rows=4, ow=None):
    """The Seljuk portal: tall rectangular frame of carved bands, recessed pointed niche with a muqarnas hood, door."""
    ow = ow or OW()
    fr = rect(cx - w / 2, top, cx + w / 2, base)
    shp(cv, fr, stone, bv=w * 0.04, gloss=0.25, sh=0.4, ol=0.6)
    # crest of small merlons along the top
    cr = rects([(cx - w / 2 + w * (k + 0.2) / 9, top - w * 0.05, cx - w / 2 + w * (k + 0.8) / 9, top + 0.002) for k in range(9)])
    shp(cv, cr, stone, bv=w * 0.012, gloss=0.2, sh=0, ol=0.5)
    # carved bands (three nested frames)
    bands = Z()
    for (inset, bw) in ((0.05, 0.07), (0.15, 0.05)):
        o = rect(cx - w / 2 + w * inset, top + w * inset, cx + w / 2 - w * inset, base + 0.01)
        i_ = rect(cx - w / 2 + w * (inset + bw), top + w * (inset + bw), cx + w / 2 - w * (inset + bw), base + 0.02)
        bands = union(bands, sub(o, i_))
    cv.over(darken(stone, 0.12), bands * 0.6)
    if carve:
        carve_pattern(cv, bands, w * 0.07, stone, k=0.55)
    edge = Z()
    for inset in (0.05, 0.12, 0.15, 0.20):
        o = rect(cx - w / 2 + w * inset, top + w * inset, cx + w / 2 - w * inset, base + 0.02)
        edge = union(edge, sub(o, rect(cx - w / 2 + w * inset + mw(0.006, 0.002), top + w * inset + mw(0.006, 0.002),
                                       cx + w / 2 - w * inset - mw(0.006, 0.002), base + 0.03)))
    cv.mul(edge, 0.45)
    # the recessed niche with its pointed arch, muqarnas in its head
    nw = w * 0.52
    ys = top + w * 0.62
    niche = parch(cx, ys, nw, base, 0.72)
    cv.shape(niche, darken(stone, 0.35), bevel=nw * 0.08, depth=-1.2, gloss=0, shadow=0, outline=0.55, ow=ow)
    hood_b = ys + nw * 0.25
    hm = niche * (YN < hood_b)
    cv.over(darken(stone, 0.1), hm * 0.9)
    h_ = (hood_b - (ys - nw * 0.62)) / rows
    for r_ in range(rows):
        n = 2 * r_ + 2
        yb = ys - nw * 0.62 + h_ * (r_ + 1)
        cw = nw / n
        cells = Z()
        for i in range(n):
            x_ = cx - nw / 2 + cw * (i + 0.5)
            cells = union(cells, parch(x_, yb - h_ * 0.35, cw * 0.78, yb, 0.75))
        cv.over(darken(stone, 0.55), cells * hm * 0.75)
        cv.add('#fff0d0', np.clip(shift(cells, -cw * 0.08, -h_ * 0.1) - cells, 0, 1) * hm * 0.35)
    # door: dark rectangular opening under a small pointed arch, with a lit glimpse
    dw = nw * 0.62
    door = parch(cx, base - (base - hood_b) * 0.55, dw, base, 0.6)
    cv.shape(door, '#20140c', bevel=dw * 0.06, depth=-1, gloss=0, shadow=0, outline=0.6, ow=ow)
    return fr, door


def _sultan_icon(cv):
    cv.fill(vgrad('#7ab0dc', '#e8eef0', 0.0, 0.85))
    cv.over(vgrad('#c8a060', '#a8804a', 0.84, 1.0), band(0.84, 1.2))
    stone = '#e2b46c'
    # long walls either side, with a buttress tower
    shp(cv, rect(XMIN - 0.1, 0.52, XMAX + 0.1, 0.86), darken(stone, 0.06), bv=0.012, gloss=0.1, sh=0.2)
    cv.mul(lines([[(XMIN, 0.58 + 0.07 * k), (XMAX, 0.58 + 0.07 * k)] for k in range(4)], 0.004), 0.15)
    for tx in (0.10, 0.92):
        shp(cv, union(rect(tx - 0.045, 0.48, tx + 0.045, 0.86), ell(tx, 0.48, 0.045, 0.015)), stone, bv=0.025, depth=1.4, gloss=0.2, sh=0.3)
    fr, door = portal(cv, 0.565, 0.17, 0.86, 0.56, stone=stone, rows=3)
    return


def hz_medici_bank():
    cv = Canvas(70302)
    if ICON:
        _medici_icon(cv)
    else:
        _medici_splash(cv)
    return fin(cv, 'gold', 'gold')


def palle(cv, cx, cy, s, coin=True, ball='#c8201c', top='#2448a8', shield='#f1cc5a'):
    """The Medici arms: a shield with six balls, 1-2-2-1, the top one blue."""
    sm = poly([(cx - s * 0.42, cy - s * 0.5), (cx + s * 0.42, cy - s * 0.5), (cx + s * 0.42, cy + s * 0.05),
               (cx + s * 0.2, cy + s * 0.38), (cx, cy + s * 0.5), (cx - s * 0.2, cy + s * 0.38), (cx - s * 0.42, cy + s * 0.05)])
    cv.shape(sm, shield, bevel=s * 0.06, depth=1.3, gloss=0.6, shadow=0.25, outline=0.6, ow=OW())
    br = s * 0.105
    pos = [(0, -0.32), (-0.20, -0.08), (0.20, -0.08), (-0.25, 0.15), (0.25, 0.15), (0, 0.32)]
    pos = [(0, -0.32), (-0.2, -0.10), (0.2, -0.10), (-0.2, 0.12), (0.2, 0.12), (0, 0.31)]
    for i, (u, v) in enumerate(pos):
        bm = ell(cx + u * s, cy + v * s, br)
        cv.shape(bm, top if i == 0 else ball, bevel=br * 0.7, depth=1.4, gloss=0.8, shadow=0.3, outline=0.6, ow=mw(0.008, 0.003), sh_off=(br * 0.15, br * 0.2))
    return sm


def _medici_icon(cv):
    K.interior(cv, '#0a1640', '#26408a', cx=0.56, cy=0.5)
    # folded bill of exchange under the coin
    bill = rot(rect(0.18, 0.56, 0.92, 0.90), -8, 0.55, 0.73)
    shp(cv, bill, '#f0e2c0', bv=0.015, gloss=0.1, sh=0.45, ol=0.6)
    cv.mul(rot(rect(0.18, 0.725, 0.92, 0.735, soft=2), -8, 0.55, 0.73), 0.3)
    wl = rot(lines([scribble(cv.rng, 0.24, 0.50, 0.62 + 0.05 * k, 0.005, wav=0.02) for k in range(2)], 0.01), -8, 0.55, 0.73)
    cv.over('#6a3a1c', wl * 0.7)
    wax_seal(cv, 0.80, 0.80, 0.07)
    # big gold florin with the arms stamped on it
    x, y, r = 0.55, 0.47, 0.30
    coin_face(cv, x, y, r, '#f0c848', sh=0.5)
    bead = Z()
    for k in range(36):
        a = 2 * math.pi * k / 36
        bead = union(bead, ell(x + r * 0.89 * math.cos(a), y + r * 0.89 * math.sin(a), 0.008))
    cv.mul(bead, 0.3)
    palle(cv, x, y + 0.01, 0.36, shield='#f6d66a')
    return


def hz_palazzo_san_giorgio():
    cv = Canvas(70303)
    if ICON:
        _sangiorgio_icon(cv)
    else:
        _sangiorgio_splash(cv)
    return fin(cv, 'gold', 'gold')


def swallowtail(x0, x1, y, h, n):
    """Ghibelline (swallow-tail) merlons along a wall top."""
    w = (x1 - x0) / n
    ps = []
    for k in range(n):
        a, b = x0 + w * (k + 0.15), x0 + w * (k + 0.85)
        m = (a + b) / 2
        ps.append([(a, y), (a, y - h), (m - w * 0.05, y - h * 0.62), (b, y - h), (b, y)])
    return polys(ps)


def _sangiorgio_facade(cv, x0, x1, top, base, rng, icon=True):
    """The harbour front: brick lower storey with an arcade, a frescoed upper facade, swallow-tail battlements."""
    W_ = x1 - x0
    body = rect(x0, top, x1, base)
    shp(cv, body, '#d89a52', bv=0.01, gloss=0.1, sh=0.35, ol=0.6)
    split = top + (base - top) * 0.55
    cv.over('#a8442a', rect(x0, split, x1, base) * 0.95)
    # brick texture
    cv.mul(lines([[(x0, split + (base - split) * k / 6), (x1, split + (base - split) * k / 6)] for k in range(1, 6)], mw(0.003, 0.0012)), 0.18)
    # ground-floor arcade
    n = 5 if icon else 7
    aw = W_ / n
    arches = Z()
    for k in range(n):
        ax = x0 + aw * (k + 0.5)
        arches = union(arches, rarch(ax, split + (base - split) * 0.42, aw * 0.62, base + 0.01))
    cv.shape(arches, '#3a1e14', bevel=aw * 0.05, depth=-1.0, gloss=0, shadow=0, outline=0.5, ow=OW())
    # painted upper facade: framed panels with fresco figures and painted windows
    np_ = 4 if icon else 6
    pw = W_ / np_
    for k in range(np_):
        px = x0 + pw * (k + 0.5)
        pnl = rect(px - pw * 0.40, top + (split - top) * 0.12, px + pw * 0.40, split - (split - top) * 0.10)
        cv.over('#e6c07a', pnl * 0.9)
        cv.over('#7a4a2a', sub(pnl, rect(px - pw * 0.40 + mw(0.008, 0.003), top + (split - top) * 0.12 + mw(0.008, 0.003),
                                       px + pw * 0.40 - mw(0.008, 0.003), split - (split - top) * 0.10 - mw(0.008, 0.003))) * 0.7)
        if k % 2 == 0:
            # a fresco figure: a standing robed saint / warrior
            fh = (split - top) * 0.62
            fb = split - (split - top) * 0.16
            fm = union(ell(px, fb - fh * 0.88, fh * 0.09), poly([(px - fh * 0.12, fb - fh * 0.78), (px + fh * 0.12, fb - fh * 0.78), (px + fh * 0.2, fb), (px - fh * 0.2, fb)]))
            cv.over(['#a83a2a', '#3a6aa8', '#4a8a4a'][k // 2 % 3], fm * 0.85)
            cv.over('#e8c890', ell(px, fb - fh * 0.88, fh * 0.07) * 0.9)
        else:
            wm = rarch(px, top + (split - top) * 0.40, pw * 0.34, split - (split - top) * 0.22)
            cv.shape(wm, '#3a3040', bevel=0.004, depth=-1, gloss=0, shadow=0, outline=0.4, ow=OW())
            cv.over('#e8d8a8', rect(px - 0.003, top, px + 0.003, split) * wm * 0.6)
    # cornice and swallow-tail battlements
    shp(cv, rect(x0 - 0.01, top - 0.012, x1 + 0.01, top + 0.012), '#c88a4a', bv=0.006, gloss=0.2, sh=0.2, ol=0.5)
    bm = swallowtail(x0, x1, top - 0.01, (base - top) * (0.14 if icon else 0.12), 8 if icon else 12)
    shp(cv, bm, '#b0502e', bv=0.006, gloss=0.2, sh=0.2, ol=0.55)
    return body


def _sangiorgio_icon(cv):
    cv.fill(vgrad('#5a9ad8', '#d8e8f0', 0.0, 0.72))
    # steep city on the hill behind
    hill = poly([(XMIN - 0.1, 0.62), (0.3, 0.42), (0.6, 0.36), (XMAX + 0.1, 0.46), (XMAX + 0.1, 0.8), (XMIN - 0.1, 0.8)], soft=2)
    cv.over('#8aa070', hill)
    for (hx, hb, hw_, hh) in ((0.86, 0.50, 0.04, 0.14), (0.40, 0.44, 0.04, 0.06), (0.70, 0.40, 0.035, 0.12)):
        shp(cv, rect(hx - hw_ / 2, hb - hh, hx + hw_ / 2, hb + 0.1), '#d8b888', bv=0.008, sh=0.2, ol=0.45)
    _sangiorgio_facade(cv, 0.12, 0.88, 0.38, 0.74, cv.rng, icon=True)
    # quay edge and the sea in front
    shp(cv, rect(XMIN - 0.1, 0.735, XMAX + 0.1, 0.77), '#b8aa90', bv=0.006, gloss=0.2, sh=0.3)
    cv.over(vgrad('#2a6aa8', '#123a68', 0.77, 1.0), band(0.77, 1.2))
    wv = np.clip((np.sin(XN * 60 + np.sin(YN * 40) * 2 + noise(cv.rng, 8, 2) * 4) - 0.6) * 3, 0, 1)
    cv.add('#a8d0f0', wv * (YN > 0.79) * 0.35)
    refl = np.clip(1 - np.abs(XN - 0.5) / 0.36, 0, 1) * (YN > 0.78)
    cv.add('#d88a4a', refl * np.clip((noise(cv.rng, 40, 2) - 0.45) * 3, 0, 1) * 0.25)
    return


def hz_royal_exchange():
    cv = Canvas(70304)
    if ICON:
        _rex_icon(cv)
    else:
        _rex_splash(cv)
    return fin(cv, 'silver', 'silver')


def grasshopper(cv, cx, cy, s, col='#f2c445', d=1):
    """The Gresham grasshopper weathervane in profile (facing d)."""
    def T(u, v):
        return (cx + d * u * s, cy + v * s)
    ow = mw(0.008, max(0.002, s * 0.02))
    body = poly([T(-0.50, 0.02), T(-0.20, -0.10), T(0.25, -0.12), T(0.42, -0.04), T(0.45, 0.06), T(0.25, 0.10), T(-0.20, 0.08)])
    head = ell(*T(0.42, -0.02), s * 0.10, s * 0.09)
    leg = lines([[T(-0.05, 0.0), T(-0.32, -0.30), T(-0.48, 0.12)], [T(0.22, 0.06), T(0.20, 0.24)], [T(0.32, 0.06), T(0.38, 0.24)]], s * 0.05)
    ant = lines([[T(0.46, -0.08), T(0.62, -0.30), T(0.72, -0.34)]], s * 0.025)
    wing = poly([T(-0.42, -0.02), T(-0.05, -0.20), T(0.18, -0.13), T(-0.10, -0.04)])
    m = union(body, head, leg, ant)
    cv.glow(m, '#ffd870', s * 0.2, 0.4)
    cv.shape(m, col, bevel=s * 0.06, gloss=0.8, shadow=0.2, outline=0.6, ow=ow)
    cv.shape(wing, darken(col, 0.15), bevel=s * 0.04, gloss=0.6, shadow=0, outline=0.4, ow=ow)
    return m


def _rex_icon(cv):
    K.interior(cv, '#34485e', '#8aa2bc', cy=0.32)
    x0, x1, base = 0.10, 0.90, 0.80
    stone = '#e8e2d4'
    # rod and the gilded grasshopper above the pediment
    shp(cv, rect(0.495, 0.13, 0.505, 0.25), '#c8a040', bv=0.004, gloss=0.6, sh=0.1)
    grasshopper(cv, 0.52, 0.13, 0.22, d=1)
    ped = poly([(x0 - 0.03, 0.42), (0.5, 0.25), (x1 + 0.03, 0.42)])
    shp(cv, ped, stone, bv=0.025, depth=1.2, sh=0.25)
    tym = poly([(x0 + 0.07, 0.405), (0.5, 0.285), (x1 - 0.07, 0.405)])
    shp(cv, tym, '#b8b0a0', bv=0.008, sh=0, ol=0.3)
    # relief figures in the tympanum
    for k, fx in enumerate((0.30, 0.38, 0.46, 0.54, 0.62, 0.70)):
        fh = 0.07 - abs(fx - 0.5) * 0.12
        fm = union(ell(fx, 0.40 - fh, 0.012), rect(fx - 0.012, 0.40 - fh + 0.01, fx + 0.012, 0.402))
        cv.shape(fm * tym, '#e8e2d4', bevel=0.006, gloss=0.2, shadow=0, outline=0.25, ow=0.005)
    shp(cv, rect(x0 - 0.01, 0.415, x1 + 0.01, 0.475), stone, bv=0.01, gloss=0.3, sh=0.2)
    cv.mul(rect(x0, 0.445, x1, 0.45), 0.25)
    cv.over('#2a3040', rect(x0 + 0.01, 0.475, x1 - 0.01, base - 0.05) * 0.85)
    K.columns(cv, x0 + 0.005, x1 - 0.005, 0.475, base - 0.05, 8, stone)
    for k in range(4):
        shp(cv, rect(x0 - 0.02 - k * 0.018, base - 0.05 + k * 0.026, x1 + 0.02 + k * 0.018, base - 0.024 + k * 0.026), '#d8d2c4', bv=0.006, sh=0.15, ol=0.45)
    return


def hz_bank_of_england():
    cv = Canvas(70305)
    if ICON:
        _boe_icon(cv)
    else:
        _boe_splash(cv)
    return fin(cv, 'gold', 'gold')


def soane_wall(cv, x0, x1, top, base, stone='#e6e0d0', niches=True, icon=True):
    """Soane's windowless curtain wall: plain ashlar, a base course, blind niches between engaged columns."""
    wm = rect(x0, top, x1, base)
    shp(cv, wm, stone, bv=0.008, gloss=0.15, sh=0.3, ol=0.55)
    cv.mul(lines([[(x0, top + (base - top) * k / 7), (x1, top + (base - top) * k / 7)] for k in range(1, 7)], mw(0.003, 0.0012)), 0.12)
    shp(cv, rect(x0, base - (base - top) * 0.14, x1, base), darken(stone, 0.08), bv=0.006, gloss=0.1, sh=0, ol=0.4)
    shp(cv, rect(x0 - 0.005, top - 0.015, x1 + 0.005, top + 0.01), lighten(stone, 0.05), bv=0.006, gloss=0.3, sh=0.15, ol=0.45)
    if niches:
        n = max(1, int((x1 - x0) / (0.12 if icon else 0.09)))
        g = (x1 - x0) / n
        nm = Z()
        for k in range(n):
            cx = x0 + g * (k + 0.5)
            nm = union(nm, rarch(cx, top + (base - top) * 0.40, g * 0.36, base - (base - top) * 0.20))
        cv.shape(nm, darken(stone, 0.22), bevel=g * 0.08, depth=-1.0, gloss=0, shadow=0, outline=0.35, ow=OW())
    return wm


def tivoli_corner(cv, cx, top, base, r, stone='#ece6d6', icon=True):
    """The rounded columned corner: a drum with engaged Corinthian columns and an attic."""
    hgt = base - top
    ry = r * 0.28                       # the drum is seen slightly from below: curved cornice and base lines
    c0, c1 = top + hgt * 0.18, base - hgt * 0.12
    drum = union(rect(cx - r, top, cx + r, base), ell(cx, base, r, ry * 0.6) * (YN > base - 0.001))
    shp(cv, drum, stone, bv=0.0, gloss=0, sh=0.4, ol=0.65)
    u = np.clip((XN - cx) / r, -1, 1)
    sh_ = 0.50 + 0.60 * np.clip(np.cos((u + 0.35) * 1.35), 0, 1)
    # dark recess behind the free-standing columns
    rec = drum * rect(cx - r, c0, cx + r, c1)
    cv.over('#6a6252', rec * 0.75)
    cv.img = cv.img * (1 - drum[..., None]) + cv.img * (drum * sh_)[..., None]
    n = 6 if icon else 8
    for k in range(n):
        a = math.pi * (k + 0.5) / n
        x = cx - r * math.cos(a)
        w = max(r * 0.17 * math.sin(a) ** 0.8, mw(0.008, 0.003))
        col = rect(x - w, c0, x + w, c1)
        lit = 0.55 + 0.6 * max(0.0, math.cos((-math.cos(a) + 0.35) * 1.35))
        cv.shape(col, np.clip(C(stone) * lit, 0, 1), bevel=w * 0.9, depth=1.3, gloss=0.35, shadow=0, outline=0.5, ow=OW())
        cv.shape(rect(x - w * 1.35, c0, x + w * 1.35, c0 + hgt * 0.05), np.clip(C(stone) * lit * 1.05, 0, 1), bevel=w * 0.4, gloss=0.3, shadow=0, outline=0.4, ow=OW())
    # curved entablature, attic with a curved top, curved plinth
    ent = union(rect(cx - r - 0.008, top + hgt * 0.08, cx + r + 0.008, c0), ell(cx, c0, r + 0.008, ry) * (YN > c0 - 0.001))
    shp(cv, ent, lighten(stone, 0.05), bv=0.006, gloss=0.3, sh=0.25, ol=0.5)
    cv.mul(arc(cx, top + hgt * 0.13, r + 0.004, ry, 0, 180, mw(0.008, 0.003)), 0.35)
    attic = union(rect(cx - r * 0.86, top - hgt * 0.02, cx + r * 0.86, top + hgt * 0.09), ell(cx, top - hgt * 0.02, r * 0.86, ry * 0.6) * (YN < top - hgt * 0.02 + 0.001))
    shp(cv, attic, stone, bv=0.01, gloss=0.25, sh=0.2, ol=0.55)
    pan = Z()
    for k in range(5):
        a = math.pi * (k + 0.5) / 5
        x = cx - r * 0.78 * math.cos(a)
        w = max(r * 0.10 * math.sin(a), mw(0.006, 0.002))
        pan = union(pan, rect(x - w, top + hgt * 0.005, x + w, top + hgt * 0.06))
    cv.mul(pan * attic, 0.25)
    cv.img = cv.img * (1 - attic[..., None]) + cv.img * (attic * np.clip(sh_ + 0.15, 0, 1.1))[..., None]
    plinth = union(rect(cx - r - 0.008, c1, cx + r + 0.008, base), ell(cx, base, r + 0.008, ry * 0.7) * (YN > base - 0.001))
    shp(cv, plinth, darken(stone, 0.06), bv=0.006, sh=0, ol=0.5)
    return drum


def _boe_icon(cv):
    cv.fill(vgrad('#1a2a5a', '#5a78a8', 0.0, 0.80))
    cv.over(vgrad('#3a3a44', '#22222a', 0.80, 1.0), band(0.80, 1.2))
    stone = '#e8e2d0'
    soane_wall(cv, XMIN - 0.05, 0.36, 0.40, 0.80, darken(stone, 0.04))
    soane_wall(cv, 0.64, XMAX + 0.05, 0.42, 0.80, darken(stone, 0.14))
    tivoli_corner(cv, 0.50, 0.28, 0.80, 0.17, stone)
    # small gold sovereign with a crown on it
    x, y, r = 0.76, 0.80, 0.115
    coin_face(cv, x, y, r, '#f2c445', sh=0.5)
    cr = union(rect(x - 0.045, y + 0.0, x + 0.045, y + 0.03),
               poly([(x - 0.05, y + 0.005), (x - 0.04, y - 0.045), (x - 0.018, y - 0.005), (x, y - 0.055), (x + 0.018, y - 0.005), (x + 0.04, y - 0.045), (x + 0.05, y + 0.005)]))
    cv.shape(cr, '#f8d86a', bevel=0.01, gloss=0.7, shadow=0, outline=0.45, ow=0.006)
    return


def hz_piccadilly_lights():
    cv = Canvas(70306)
    if ICON:
        _picc_icon(cv)
    else:
        _picc_splash(cv)
    return fin(cv, 'gold', 'gold')


NEON = ['#ff3a3a', '#ffd23a', '#3a8aff', '#3aff7a', '#ff6ad8', '#ffffff', '#ff9a2a']


def sign(cv, m, col, rng, kind=0, k=1.0):
    """A glowing advertising panel: coloured field with abstract light shapes (no letters)."""
    cv.glow(m, col, mw(0.03, 0.02), 0.7 * k)
    cv.over(mix(col, '#000000', 0.25), m)
    cv.add('#ffffff', m * 0.15 * k)
    ys = np.where(m.max(axis=1) > 0.5)[0]
    xs = np.where(m.max(axis=0) > 0.5)[0]
    if not len(ys) or not len(xs):
        return
    y0, y1 = ys[0] / U, ys[-1] / U
    x0, x1 = (xs[0] - X0) / U, (xs[-1] - X0) / U
    w, h = x1 - x0, y1 - y0
    c2 = NEON[int(rng.integers(len(NEON)))]
    if kind == 0:      # rows of bulbs
        bm = Z()
        nx = max(2, int(w / mw(0.035, 0.012)))
        for i in range(nx):
            for yy in (y0 + h * 0.25, y0 + h * 0.75):
                bm = union(bm, ell(x0 + w * (i + 0.5) / nx, yy, mw(0.009, 0.003)))
        cv.add(c2, bm * m)
    elif kind == 1:    # a bold disc and a swoosh
        cv.add(c2, ell(x0 + w * 0.3, y0 + h * 0.5, min(w, h) * 0.32) * m * 0.9)
        cv.add('#ffffff', arc(x0 + w * 0.65, y0 + h * 0.9, w * 0.3, h * 0.55, 200, 330, mw(0.012, 0.004)) * m * 0.8)
    elif kind == 2:    # bars
        cv.add(c2, rects([(x0 + w * 0.1, y0 + h * (0.2 + 0.25 * j), x0 + w * (0.9 - 0.2 * j), y0 + h * (0.32 + 0.25 * j)) for j in range(3)]) * m * 0.9)
    else:              # a bottle silhouette shape
        cv.add(c2, union(rect(x0 + w * 0.45, y0 + h * 0.15, x0 + w * 0.55, y0 + h * 0.4), rrect(x0 + w * 0.36, y0 + h * 0.38, x0 + w * 0.64, y0 + h * 0.9, w * 0.05)) * m * 0.9)
    cv.add(col, np.clip(m - shift(m, mw(0.006, 0.002), mw(0.006, 0.002)), 0, 1) * 0.6)


def anteros(cv, x, base, s, col='#3a4a3a'):
    """The winged archer on the fountain, a dark silhouette with a rim light."""
    ow = mw(0.008, max(0.002, s * 0.02))
    m = union(ell(x, base - s * 0.86, s * 0.07),
              poly([(x - s * 0.08, base - s * 0.78), (x + s * 0.06, base - s * 0.78), (x + s * 0.05, base - s * 0.45), (x - s * 0.06, base - s * 0.45)]),
              line([(x - s * 0.03, base - s * 0.46), (x - s * 0.12, base - s * 0.02)], s * 0.06),
              line([(x + s * 0.02, base - s * 0.46), (x + s * 0.18, base - s * 0.30), (x + s * 0.30, base - s * 0.16)], s * 0.055),
              line([(x + s * 0.04, base - s * 0.74), (x + s * 0.32, base - s * 0.80)], s * 0.045),
              line([(x - s * 0.05, base - s * 0.74), (x + s * 0.12, base - s * 0.66)], s * 0.045))
    wing = poly([(x - s * 0.04, base - s * 0.76), (x - s * 0.40, base - s * 1.10), (x - s * 0.30, base - s * 0.85), (x - s * 0.36, base - s * 0.78), (x - s * 0.06, base - s * 0.62)])
    bow = arc(x + s * 0.22, base - s * 0.80, s * 0.06, s * 0.30, 270, 450, max(s * 0.025, mw(0.006, 0.002)))
    allm = union(m, wing, bow)
    cv.shape(allm, col, bevel=s * 0.03, gloss=0.4, shadow=0, outline=0.6, ow=ow)
    cv.add('#ffcf8a', np.clip(allm - shift(allm, -s * 0.03, 0.0), 0, 1) * 0.6)
    return allm


def fountain(cv, x, base, s, stone='#3a3832'):
    """The memorial fountain: stepped base, basin, octagonal pedestal; returns the top of the pedestal."""
    ow = OW()
    steps = union(rect(x - s * 0.5, base - s * 0.08, x + s * 0.5, base), rect(x - s * 0.42, base - s * 0.15, x + s * 0.42, base - s * 0.07))
    cv.shape(steps, stone, bevel=s * 0.02, gloss=0.2, shadow=0.3, outline=0.6, ow=ow)
    basin = union(ell(x, base - s * 0.22, s * 0.36, s * 0.07), rect(x - s * 0.36, base - s * 0.22, x + s * 0.36, base - s * 0.14), ell(x, base - s * 0.14, s * 0.36, s * 0.05))
    cv.shape(basin, lighten(stone, 0.1), bevel=s * 0.03, gloss=0.4, shadow=0, outline=0.6, ow=ow)
    ped = union(poly([(x - s * 0.12, base - s * 0.22), (x + s * 0.12, base - s * 0.22), (x + s * 0.07, base - s * 0.62), (x - s * 0.07, base - s * 0.62)]),
                ell(x, base - s * 0.62, s * 0.11, s * 0.035), ell(x, base - s * 0.40, s * 0.14, s * 0.03))
    cv.shape(ped, lighten(stone, 0.05), bevel=s * 0.03, gloss=0.5, shadow=0, outline=0.6, ow=ow)
    return base - s * 0.64


def _picc_icon(cv):
    cv.fill(vgrad('#05060e', '#141a32', 0.0, 0.9))
    rng = cv.rng
    # the corner building: left face and right face meeting at an angle, covered with signs
    bl = poly([(0.30, 0.16), (0.62, 0.10), (0.62, 0.82), (0.30, 0.80)])
    br = poly([(0.62, 0.10), (0.94, 0.20), (0.94, 0.84), (0.62, 0.82)])
    shp(cv, union(bl, br), '#1a1820', bv=0.0, sh=0.3, ol=0.6)
    cv.over('#24202c', br * 0.9)
    cols = ['#ff3a3a', '#ffd23a', '#3a8aff', '#ff3a3a', '#3aff7a', '#ffd23a']
    k = 0
    for (pts, c) in (([(0.32, 0.20), (0.60, 0.15), (0.60, 0.33), (0.32, 0.37)], '#ff3a3a'),
                     ([(0.32, 0.40), (0.60, 0.36), (0.60, 0.55), (0.32, 0.58)], '#3a8aff'),
                     ([(0.64, 0.15), (0.92, 0.24), (0.92, 0.40), (0.64, 0.33)], '#ffd23a'),
                     ([(0.64, 0.36), (0.92, 0.43), (0.92, 0.60), (0.64, 0.55)], '#ff3a3a'),
                     ([(0.64, 0.58), (0.92, 0.63), (0.92, 0.74), (0.64, 0.71)], '#3aff7a'),
                     ([(0.32, 0.61), (0.60, 0.58), (0.60, 0.70), (0.32, 0.72)], '#ffd23a')):
        sign(cv, poly(pts), c, rng, kind=k % 4)
        k += 1
    cv.add('#ffffff', line([(0.62, 0.10), (0.62, 0.82)], 0.006) * 0.3)
    # wet street and the fountain with the archer in front, left
    cv.over(vgrad('#1a1a24', '#0a0a10', 0.80, 1.0), band(0.80, 1.2))
    for (x, c) in ((0.46, '#3a8aff'), (0.78, '#ffd23a'), (0.70, '#ff3a3a')):
        cv.add(c, rect(x - 0.08, 0.84, x + 0.08, 0.96, soft=8) * 0.35)
    top = fountain(cv, 0.24, 0.90, 0.36, stone='#2e2c2a')
    anteros(cv, 0.22, top, 0.28)
    return


# ------------------------------------------------------------ splash helpers
def spear(cv, hand, s, lean=0.06, wood='#6a4a2a'):
    if hand is None:
        return
    hx, hy = hand
    p0, p1 = (hx - lean * s * 0.3, hy + s * 0.25), (hx + lean * s, hy - s * 0.75)
    cv.shape(line([p0, p1], max(0.003, s * 0.025)), wood, bevel=0.002, gloss=0.2, shadow=0.15, outline=0.45, ow=OW())
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    ux, uy = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L
    tip = poly([(p1[0] - uy * s * 0.03, p1[1] + ux * s * 0.03), (p1[0] + ux * s * 0.10, p1[1] + uy * s * 0.10), (p1[0] + uy * s * 0.03, p1[1] - ux * s * 0.03)])
    cv.shape(tip, '#c8ccd2', bevel=0.002, gloss=0.7, shadow=0, outline=0.45, ow=OW())


def barrel(cv, x, base, s, col='#8a5a30', lying=False):
    if lying:
        m = union(rrect(x - s * 0.45, base - s * 0.62, x + s * 0.45, base, s * 0.25), ell(x + s * 0.45, base - s * 0.31, s * 0.12, s * 0.31))
        shp(cv, m, col, bv=s * 0.15, gloss=0.3, sh=0.3)
        cv.mul(lines([[(x - s * 0.25, base - s * 0.62), (x - s * 0.25, base)], [(x + s * 0.25, base - s * 0.62), (x + s * 0.25, base)]], max(0.002, s * 0.05)) * m, 0.45)
        return m
    m = union(rrect(x - s * 0.32, base - s, x + s * 0.32, base, s * 0.12), ell(x, base - s * 0.5, s * 0.36, s * 0.42))
    shp(cv, m, col, bv=s * 0.15, gloss=0.3, sh=0.3)
    cv.mul(lines([[(x - s * 0.36, base - s * 0.22), (x + s * 0.36, base - s * 0.22)], [(x - s * 0.36, base - s * 0.78), (x + s * 0.36, base - s * 0.78)]], max(0.002, s * 0.05)) * m, 0.5)
    return m


def bale(cv, x, base, w, h, col='#e8dcc0', cord='#6a4a2a'):
    m = rrect(x - w / 2, base - h, x + w / 2, base, min(w, h) * 0.2)
    shp(cv, m, col, bv=min(w, h) * 0.25, gloss=0.15, sh=0.3)
    cv.over(cord, lines([[(x - w * 0.18, base - h), (x - w * 0.18, base)], [(x + w * 0.18, base - h), (x + w * 0.18, base)],
                         [(x - w / 2, base - h * 0.5), (x + w / 2, base - h * 0.5)]], max(0.0015, h * 0.06)) * m * 0.8)
    return m


def tile_floor(cv, y0, y1, col, vx=0.5, vy=0.2, n=16, rows=6, line_col=None, k=0.35):
    """Perspective tile floor between y0 and y1 with lines converging on (vx, vy)."""
    fm = band(y0, y1 + 0.2)
    cv.over(vgrad(darken(col, 0.15), col, y0, y1), fm)
    ls = []
    for i in range(-n, n + 1):
        xb = vx + i * 0.12
        t = (y0 - vy) / (1.05 - vy)
        ls.append([(vx + (xb - vx) * t, y0), (xb, 1.05)])
    gm = lines(ls, 0.002)
    for j in range(1, rows + 1):
        f = (j / rows) ** 1.8
        yy = y0 + (y1 + 0.05 - y0) * f
        gm = union(gm, line([(XMIN - 0.1, yy), (XMAX + 0.1, yy)], 0.002 + 0.002 * f))
    cv.mul(gm * fm, k)


def umbrella(cv, hand, s, col='#18181c'):
    hx, hy = hand
    top = hy - s * 0.55
    cv.over('#3a3a3a', line([(hx, hy + s * 0.04), (hx, top)], max(0.002, s * 0.012)))
    dm = ell(hx, top + s * 0.02, s * 0.36, s * 0.2) * (YN < top + s * 0.03)
    sc = ells([(hx + s * 0.36 * (k / 2.5 - 1) + s * 0.07, top + s * 0.03, s * 0.075, s * 0.03) for k in range(5)])
    m = sub(dm, sc * (YN > top + s * 0.005))
    cv.shape(m, col, bevel=s * 0.05, gloss=0.6, shadow=0.15, outline=0.6, ow=OW())
    cv.add('#ffffff', np.clip(m - shift(m, s * 0.01, s * 0.015), 0, 1) * 0.25)
    return m


def bus(cv, x0, base, w, h, d=-1, col='#c8201c', far=0.0):
    """A red double-deck bus in side view; d = the end the driver's cab is at (-1 left)."""
    hz = lambda c: mix(c, '#1a1a24', far) if far else C(c)
    ow = OW()
    body = rrect(x0, base - h, x0 + w, base - h * 0.10, h * 0.08)
    cv.shape(body, hz(col), bevel=h * 0.06, gloss=0.4, shadow=0.35, outline=0.6, ow=ow)
    cv.over(hz('#f2e8c8'), rect(x0, base - h * 0.57, x0 + w, base - h * 0.52) * body)
    for (ya, yb) in ((base - h * 0.90, base - h * 0.64), (base - h * 0.48, base - h * 0.25)):
        n = max(3, int(w / (h * 0.36)))
        g = w / n
        wins = rects([(x0 + g * (i + 0.12), ya, x0 + g * (i + 0.88), yb) for i in range(n)])
        cv.over(hz('#ffd480'), wins * 0.95)
        cv.glow(wins, '#ffc860', 0.012, 0.35 * (1 - far))
        heads = ells([(x0 + g * (i + 0.5) + g * 0.12 * ((i % 3) - 1), ya + (yb - ya) * 0.66, g * 0.085, (yb - ya) * 0.16) for i in range(n) if (i * 7 + int(ya * 100)) % 3])
        shoulders = ells([(x0 + g * (i + 0.5) + g * 0.12 * ((i % 3) - 1), yb, g * 0.17, (yb - ya) * 0.17) for i in range(n) if (i * 7 + int(ya * 100)) % 3])
        cv.over(hz('#3a2a24'), union(heads, shoulders) * wins * 0.8)
        cv.over(hz('#2a1c1c'), rects([(x0 + g * i - g * 0.12, ya, x0 + g * i + g * 0.12, yb) for i in range(1, n)]) * 0.9)
    cabx = x0 if d < 0 else x0 + w
    cv.over(hz('#2a1c1c'), rect(min(cabx, cabx - d * w * 0.1), base - h * 0.48, max(cabx, cabx - d * w * 0.1), base - h * 0.25) * 0.9)
    for wx_ in (x0 + w * 0.17, x0 + w * 0.80):
        cv.shape(ell(wx_, base - h * 0.10, h * 0.12), '#141414', bevel=h * 0.03, gloss=0.3, shadow=0, outline=0.6, ow=ow)
        cv.over('#6a6a6a', ell(wx_, base - h * 0.10, h * 0.05))
    hl = ell(cabx - d * w * 0.015, base - h * 0.18, h * 0.035)
    cv.glow(hl, '#fff2c0', 0.03, 0.9)
    cv.add('#ffffff', hl)
    return body


def taxi(cv, x0, base, w, d=-1, col='#141416'):
    h = w * 0.62
    ow = OW()
    lower = rrect(x0, base - h * 0.55, x0 + w, base - h * 0.12, h * 0.12)
    cab = poly([(x0 + w * 0.22, base - h * 0.52), (x0 + w * 0.30, base - h), (x0 + w * 0.80, base - h), (x0 + w * 0.86, base - h * 0.52)])
    fend = ells([(x0 + w * 0.18, base - h * 0.30, w * 0.17, h * 0.22), (x0 + w * 0.82, base - h * 0.30, w * 0.17, h * 0.22)])
    m = union(lower, cab, fend)
    cv.shape(m, col, bevel=h * 0.08, gloss=0.6, shadow=0.35, outline=0.6, ow=ow)
    cv.over('#4a4a40', rects([(x0 + w * 0.33, base - h * 0.92, x0 + w * 0.53, base - h * 0.58), (x0 + w * 0.57, base - h * 0.92, x0 + w * 0.78, base - h * 0.58)]) * 0.9)
    cv.add('#ffcf80', rects([(x0 + w * 0.33, base - h * 0.92, x0 + w * 0.53, base - h * 0.58)]) * 0.15)
    lamp = rrect(x0 + w * 0.50, base - h * 1.08, x0 + w * 0.62, base - h * 0.99, 0.003)
    cv.glow(lamp, '#ffb030', 0.012, 0.9)
    cv.add('#ffd070', lamp)
    for wx_ in (x0 + w * 0.18, x0 + w * 0.82):
        cv.shape(ell(wx_, base - h * 0.12, h * 0.13), '#0a0a0a', bevel=h * 0.03, gloss=0.3, shadow=0, outline=0.6, ow=ow)
        cv.over('#8a8a8a', ell(wx_, base - h * 0.12, h * 0.05))
    hl = ell(x0 + (w * 0.02 if d < 0 else w * 0.98), base - h * 0.40, h * 0.06)
    cv.glow(hl, '#fff2c0', 0.03, 0.9)
    cv.add('#ffffff', hl)
    return m


def wheel(cv, x, y, r, col='#c8a040', hub='#3a2a1a', n=10):
    ow = OW()
    rim = ring(x, y, r, r, r * 0.16)
    sp = lines([[(x + r * 0.15 * math.cos(2 * math.pi * k / n), y + r * 0.15 * math.sin(2 * math.pi * k / n)),
                 (x + r * 0.95 * math.cos(2 * math.pi * k / n), y + r * 0.95 * math.sin(2 * math.pi * k / n))] for k in range(n)], max(0.002, r * 0.07))
    cv.shape(union(rim, sp), col, bevel=r * 0.05, gloss=0.4, shadow=0.2, outline=0.6, ow=ow)
    cv.shape(ell(x, y, r * 0.2), hub, bevel=r * 0.05, gloss=0.5, shadow=0, outline=0.5, ow=ow)


def mirror_reflect(cv, y_line, y_from, k=0.4, ripple=0.004, blur_px=3, tint=None):
    """Reflect the picture above y_line into the region below it (wet street / harbour water)."""
    q = int(y_line * (U - 1))
    rows = np.arange(q, H)
    src = np.clip(2 * q - rows, int(y_from * (U - 1)), H - 1)
    refl = cv.img[src].copy()
    off = (np.sin(rows * 0.21) * ripple * U).astype(int)
    for i in range(len(rows)):
        if off[i]:
            refl[i] = np.roll(refl[i], off[i], axis=0)
    refl = ndi.gaussian_filter(refl, (blur_px * 2.5, blur_px * 0.6, 0))
    if tint is not None:
        refl = refl * C(tint)
    fade = np.clip(1 - (rows - q) / (0.5 * U), 0, 1)[:, None, None]
    cv.img[q:] = cv.img[q:] * (1 - k * fade) + refl * k * fade


# ------------------------------------------------------------ Sultan Han splash
def _sultan_splash(cv):
    rng = cv.rng
    hor = 0.56
    cv.fill(vgrad('#3a76c0', '#ece0c4', 0.0, hor))
    n = noise(rng, 4, 3)
    cv.over('#ffffff', np.clip((n - 0.56) * 2.5, 0, 1) * np.clip(1 - YN / 0.38, 0, 1) * 0.35)
    # snow-capped volcanoes on the horizon (Hasan Dag to the left), a lower range to the right
    far = poly(KS.crest([(0.45, hor + 0.01), (0.64, 0.500), (0.80, 0.452), (0.95, 0.425), (1.06, 0.445), (1.17, 0.375), (XMAX + 0.1, 0.44)], 8, rough=0.14) + [(XMAX + 0.1, hor + 0.01)], soft=1.0)
    cv.over(vgrad('#9aa2bc', '#c8c6c6', 0.38, hor), far)
    KS.rock_face(cv, far, 8, a=0.75, snow=0.425)
    noise(rng, 30, 2)
    KS.volcano(cv, 0.035, hor + 0.01, 0.330, 1.06, '#8289a6', snow=0.345, seed=12, crater=0.055, hollow=1.22, haze=0.55, hazec='#dcd2c0')
    # golden plain
    cv.over(vgrad('#d8b46c', '#b08446', hor, 1.0), band(hor, 1.3))
    tx = noise(rng, 30, 3)
    cv.img = np.where((YN > hor)[..., None], cv.img * (0.92 + 0.16 * tx[..., None]), cv.img)
    road = poly([(0.43, 0.665), (0.57, 0.665), (1.40, 1.05), (0.70, 1.05)], soft=4)
    cv.over('#d8bc88', road * 0.55)
    # the long blank walls with buttress towers
    stone = '#e0b26c'
    top, base = 0.40, 0.668
    shp(cv, rect(-0.14, top, 1.14, base), darken(stone, 0.04), bv=0.006, gloss=0.1, sh=0.3)
    cv.mul(lines([[(-0.14, top + (base - top) * k / 9), (1.14, top + (base - top) * k / 9)] for k in range(1, 9)], 0.0012) * rect(-0.14, top, 1.14, base), 0.15)
    shp(cv, rect(-0.145, top - 0.012, 1.145, top + 0.006), lighten(stone, 0.06), bv=0.004, gloss=0.2, sh=0.15)
    for tx_ in (0.07, 0.22, 0.78, 0.93):
        bm = poly([(tx_ - 0.030, base), (tx_ - 0.026, top - 0.022), (tx_ + 0.026, top - 0.022), (tx_ + 0.030, base)])
        shp(cv, bm, stone, bv=0.012, depth=1.3, gloss=0.2, sh=0.3)
    for tx_ in (-0.14, 1.14):
        tm = union(rect(tx_ - 0.045, top - 0.035, tx_ + 0.045, base), ell(tx_, top - 0.035, 0.045, 0.012))
        shp(cv, tm, lighten(stone, 0.04), bv=0.03, depth=1.4, gloss=0.2, sh=0.35)
    # the great portal
    fr, door = portal(cv, 0.5, 0.10, base, 0.30, stone=stone, rows=4)
    # the courtyard glimpsed through the gate: sunlit pavement, the far arcade, the kiosk mosque on its arches
    cv.over(vgrad('#e8cc94', '#f2dcaa', 0.50, base), door)
    cv.over('#8a6a48', door * band(0.44, 0.555))
    cv.over('#5a4030', door * rects([(0.452 + 0.024 * i, 0.47, 0.466 + 0.024 * i, 0.555) for i in range(4)]))
    km = rect(0.478, 0.505, 0.522, 0.585)
    cv.over('#e8c48a', km * door)
    cv.over('#4a3424', door * union(rarch(0.489, 0.555, 0.014, 0.585), rarch(0.511, 0.555, 0.014, 0.585)))
    cv.over('#c89a62', door * rect(0.474, 0.50, 0.526, 0.512))
    cv.mul(door * blur(rect(0.40, 0.40, 0.60, 0.48), 0.02), 0.5)
    # caravan: back to front, filing in along the road
    g1, _, _, _ = pers(cv, 0.39, 0.70, 0.12, d=1, coat='#6a6e78', hat='helmet', hatc='#b8bcc4', arm=(25, 160), arm2=10, skin='#b88a64', beard='#2a1a10')
    spear(cv, g1, 0.13)
    camel(cv, 0.575, 0.705, 0.14, d=-1, col='#c89654', bags=False, bale='#ece0c8', bell=True, step=0.5)
    l1, _, _, _ = pers(cv, 0.475, 0.708, 0.12, d=-1, coat='#2a5a8a', hat='turban', hatc='#f4f0e4', arm=(35, 70), arm2=5, skin='#b88a64', beard='#2a1a10')
    if l1 is not None:
        cv.over('#3a2414', line([l1, (0.575 - 0.14 * 0.62, 0.705 - 0.14 * 0.86)], 0.0018) * 0.8)
    camel(cv, 0.76, 0.775, 0.21, d=-1, col='#b88444', bags=True, step=-0.5)
    pers(cv, 0.87, 0.795, 0.19, d=-1, coat='#8a6a3a', hat='turban', hatc='#c8302a', arm=(15, 35), arm2=-5, skin='#c09070', beard='#3a2a1a', belt='#5a2a1a')
    camel(cv, 1.01, 0.885, 0.29, d=-1, col='#cc9a58', bags=False, bale='#a85a3a', step=0.6)
    pers(cv, 1.17, 0.94, 0.28, d=-1, coat='#7a2a2a', hat='turban', hatc='#f2eee4', arm=(30, 70), arm2=5, skin='#b88a64', beard='#1a120c', trim='#e0b040')
    # resting party in the left foreground
    camel(cv, -0.10, 0.955, 0.26, d=1, col='#c4904e', lying=True, bags=False, bell=False)
    bale(cv, 0.15, 0.925, 0.11, 0.07, '#e4d8bc')
    bale(cv, 0.24, 0.94, 0.10, 0.065, '#b0603c')
    barrel(cv, 0.40, 0.95, 0.07, '#8a5a30')
    pers(cv, 0.10, 0.99, 0.30, d=1, coat='#3a6a4a', hat='turban', hatc='#f4f0e4', arm=(40, 115), arm2=8, skin='#c09070', beard='#3a2a1a', trim='#e0b040')
    pers(cv, 0.31, 1.00, 0.30, d=-1, coat='#5a3a6a', hat='turban', hatc='#e8c040', arm=(20, 55), arm2=5, skin='#a87a54', beard='#e8e2d8', belt='#c8a040')
    g2, _, _, _ = pers(cv, -0.20, 1.00, 0.32, d=1, coat='#6a6e78', hat='helmet', hatc='#b8bcc4', arm=(25, 160), arm2=5, skin='#b88a64', beard='#2a1a10')
    spear(cv, g2, 0.34)
    # warm late-afternoon light
    cv.add('#ffb050', band(0.0, 1.0) * np.clip((XN - 0.2), 0, 1) * 0.06)


# ------------------------------------------------------------ Medici Bank splash
def _florence_view(cv, win):
    """Florence through the window: sky, red roofs, Giotto's bell tower and Brunelleschi's dome."""
    rng = cv.rng
    cv.over(vgrad('#6aa8dc', '#e6eef0', 0.10, 0.50), win)
    cv.over('#8a9a80', win * poly([(0.6, 0.47), (0.8, 0.42), (1.0, 0.44), (1.2, 0.41), (1.3, 0.6), (0.6, 0.6)], soft=3))
    # Giotto's campanile
    cm = union(rect(0.795, 0.22, 0.835, 0.50), rect(0.79, 0.21, 0.84, 0.225))
    cv.over('#efe6da', cm * win)
    cv.over('#d8a0a0', rects([(0.795, 0.27 + 0.06 * k, 0.835, 0.276 + 0.06 * k) for k in range(4)]) * win)
    cv.over('#4a4a5a', rects([(0.807, 0.235, 0.823, 0.262), (0.807, 0.30, 0.823, 0.33)]) * win)
    cv.mul(rect(0.818, 0.22, 0.835, 0.50) * win, 0.15)
    # the dome: drum, pointed red dome with white ribs, lantern
    dx, dbase = 0.95, 0.335
    drum = rect(dx - 0.085, dbase, dx + 0.085, 0.40)
    cv.over('#e6dccc', drum * win)
    cv.over('#5a7a5a', rects([(dx - 0.085, dbase + 0.012, dx + 0.085, dbase + 0.018)]) * win)
    cv.over('#3a3a4a', ells([(dx - 0.05 + 0.05 * k, dbase + 0.035, 0.008, 0.008) for k in range(3)]) * win)
    dome = parch(dx, dbase, 0.17, dbase + 0.002, 0.82)
    cv.over('#c8603a', dome * win)
    cv.mul(dome * win * np.clip((XN - dx) / 0.085, 0, 1), 0.3)
    cv.over('#f4ece0', lines([[(dx, dbase - 0.15), (dx, dbase)], [(dx - 0.03, dbase - 0.13), (dx - 0.05, dbase)], [(dx + 0.03, dbase - 0.13), (dx + 0.05, dbase)],
                              [(dx - 0.075, dbase - 0.02), (dx + 0.075, dbase - 0.02)]], 0.004) * dome * win * 0.9)
    cv.over('#f2ece0', win * union(rect(dx - 0.012, dbase - 0.20, dx + 0.012, dbase - 0.135), ell(dx, dbase - 0.205, 0.008)))
    # red roofs
    for k in range(70):
        x = 0.64 + rng.random() * 0.62
        y = 0.40 + rng.random() * 0.20
        w, h = 0.02 + rng.random() * 0.04, 0.012 + rng.random() * 0.012
        c = ['#c0603a', '#a8502e', '#d07048', '#b85a3a'][k % 4]
        cv.over(c, win * poly([(x - w / 2, y), (x - w * 0.35, y - h), (x + w * 0.35, y - h), (x + w / 2, y)]))
        cv.over('#ecdcc0', win * rect(x - w * 0.45, y, x + w * 0.45, y + 0.02))


def _medici_splash(cv):
    rng = cv.rng
    plaster, pietra = '#ece0c8', '#7a8088'
    cv.fill(vgrad('#e8dcc2', '#c8b490', 0.0, 0.62))
    # Brunelleschian bays: grey pietra serena pilasters and arches on white plaster
    cv.over('#b8a888', band(0.0, 0.06))
    for (acx, r_) in ((0.24, 0.36), (0.98, 0.32)):
        cv.mul(ell(acx, 0.40, r_ - 0.01, r_ - 0.01) * (YN < 0.40), 0.06)
        shp(cv, arc(acx, 0.40, r_, r_, 180, 360, 0.024), pietra, bv=0.008, gloss=0.3, sh=0.2)
    for px in (-0.135, 0.635, 1.32):
        shp(cv, rect(px - 0.028, 0.06, px + 0.028, 0.62), pietra, bv=0.012, gloss=0.3, sh=0.3)
        shp(cv, rect(px - 0.04, 0.38, px + 0.04, 0.415), lighten(pietra, 0.1), bv=0.008, gloss=0.3, sh=0.2)
    # tall arched window with the view of Florence
    win = rarch(0.95, 0.24, 0.32, 0.585)
    _florence_view(cv, win)
    frame = sub(rarch(0.95, 0.24, 0.36, 0.60), rarch(0.95, 0.24, 0.32, 0.585))
    shp(cv, frame, pietra, bv=0.008, gloss=0.3, sh=0.2)
    shp(cv, rect(0.775, 0.585, 1.125, 0.605), lighten(pietra, 0.1), bv=0.006, gloss=0.3, sh=0.25)
    # the carved shield with the six balls above the table
    shp(cv, ell(0.30, 0.215, 0.115, 0.135), '#c8b48a', bv=0.02, gloss=0.3, sh=0.35)
    palle(cv, 0.30, 0.22, 0.17, shield='#e8d49a')
    # seated: clerk with a ledger, the banker reading the letter of exchange, clerk at the scales
    pers(cv, 0.04, 0.80, 0.40, d=1, coat='#2e3e5e', hat='cap', hatc='#22222e', arm=(30, 80), arm2=(20, 70), skin='#d8a888')
    h1, h2, (hx, hy), hr = pers(cv, 0.32, 0.77, 0.44, d=1, coat='#6a1418', hat='cap', hatc='#c41e1c', arm=(70, 150), arm2=(60, 140),
                                skin='#d4a082', hair='#3a2a1a', fur='#8a1a1a')
    lt = rot(rrect(0.355, 0.36, 0.445, 0.47, 0.004), -8, 0.40, 0.415)
    shp(cv, lt, '#f2e6c8', bv=0.006, gloss=0.1, sh=0.35)
    cv.over('#6a3a1c', rot(lines([scribble(rng, 0.365, 0.43, 0.38 + 0.017 * k, 0.002, wav=0.008) for k in range(5)], 0.003), -8, 0.40, 0.415) * 0.8)
    wax_seal(cv, 0.43, 0.455, 0.012)
    pers(cv, 0.575, 0.80, 0.40, d=1, coat='#3e5a34', hat='cap', hatc='#3a2a1a', arm=(35, 85), arm2=(20, 70), skin='#d8a888', hair='#5a3a1a')
    # table with green cloth
    top_m = poly([(XMIN - 0.1, 0.60), (0.80, 0.60), (0.84, 0.665), (XMIN - 0.1, 0.665)])
    front = rect(XMIN - 0.1, 0.66, 0.84, 0.86)
    shp(cv, union(top_m, front), '#1e6430', bv=0.01, gloss=0.15, sh=0.45)
    cv.over('#2e8a44', top_m * 0.9)
    cv.mul(lines([[(XMIN + 0.06 * k, 0.67), (XMIN + 0.06 * k + 0.004, 0.86)] for k in range(19)], 0.006) * front, 0.25)
    fr_ = Z()
    for k in range(70):
        fr_ = union(fr_, line([(XMIN + 0.016 * k, 0.86), (XMIN + 0.016 * k, 0.88)], 0.004))
    shp(cv, fr_ * (XN < 0.84), '#d8b048', bv=0.001, gloss=0.4, sh=0, ol=0.3)
    # on the table: open ledgers, scales with florins, stacks of coins
    for (bx, bw) in ((0.06, 0.13), (0.62, 0.10)):
        for sg in (-1, 1):
            pg = poly([(bx, 0.618), (bx + sg * bw, 0.612), (bx + sg * bw * 1.06, 0.648), (bx, 0.652)])
            shp(cv, pg, '#f2e8d0', bv=0.004, gloss=0.05, sh=0.2, ol=0.5)
            cv.mul(lines([[(bx + sg * 0.012, 0.624 + 0.008 * k), (bx + sg * bw * 0.9, 0.622 + 0.008 * k)] for k in range(3)], 0.0025) * pg, 0.4)
    stall_scale(cv, 0.73, 0.505, 0.20, col='#d8b048', tilt=-5)
    coin_stack(cv, 0.47, 0.645, 0.026, 6, '#f1cc5a')
    coin_stack(cv, 0.53, 0.65, 0.022, 4, '#f1cc5a')
    coin_stack(cv, 0.24, 0.648, 0.024, 3, '#cfd6de')
    for k in range(9):
        x = 0.36 + rng.random() * 0.22
        coin_face(cv, x, 0.615 + rng.random() * 0.04, 0.012, '#f1cc5a', rim=False, ry=0.006, sh=0.2, ol=0.5)
    # floor
    tile_floor(cv, 0.86, 1.0, '#b06a44', vx=0.4, vy=0.3, rows=4)
    # standing: a Flemish merchant in a fur-trimmed coat (left), the cardinal's agent in black with the papal letter (right)
    pers(cv, -0.14, 0.99, 0.58, d=1, coat='#4a5038', fur='#b89870', hat='tophat', hatc='#1a1612', arm=(20, 120), arm2=8, skin='#e0b49a',
         hair='#8a6a3a', wide=1.1)
    hA, hB, _, _ = pers(cv, 1.10, 0.99, 0.58, d=-1, coat='#16161c', hat='cap', hatc='#16161c', arm=(30, 100), arm2=5, skin='#d4a488', hair='#2a2018')
    if hA is not None:
        lx, ly = hA
        lm = rrect(lx - 0.07, ly - 0.03, lx + 0.01, ly + 0.025, 0.004)
        shp(cv, lm, '#f4ecd8', bv=0.006, gloss=0.1, sh=0.35)
        cv.over('#c8201c', line([(lx - 0.03, ly + 0.025), (lx - 0.03, ly + 0.06)], 0.004))
        coin_face(cv, lx - 0.03, ly + 0.07, 0.014, '#a8a8a0', rim=False, sh=0.2)
    cv.add('#fff0c8', rgrad(0.95, 0.40, 0.6, '#fff0c8', '#000000')[..., 0] * 0.12)


# ------------------------------------------------------------ Palazzo San Giorgio splash
def _galley(cv, x0, x1, wl, s):
    hull = poly([(x0 - 0.04, wl - s * 0.07), (x0 + 0.03, wl - s * 0.05), (x1 - 0.02, wl - s * 0.06), (x1 + 0.01, wl - s * 0.12),
                 (x1 + 0.005, wl - s * 0.02), (x1 - 0.04, wl + s * 0.02), (x0 + 0.04, wl + s * 0.02)])
    oars = lines([[(x0 + 0.06 + (x1 - x0 - 0.12) * k / 13, wl - s * 0.03), (x0 + 0.02 + (x1 - x0 - 0.12) * k / 13, wl + s * 0.10)] for k in range(14)], 0.0028)
    cv.shape(oars, '#8a6a42', bevel=0, shadow=0.2, outline=0.4, ow=OW())
    shp(cv, hull, '#5a2a1c', bv=0.006, gloss=0.3, sh=0.25)
    cv.over('#c8302a', line([(x0 + 0.0, wl - s * 0.045), (x1 - 0.01, wl - s * 0.05)], 0.006) * hull)
    cv.over('#f0e0b0', line([(x0 + 0.0, wl - s * 0.025), (x1 - 0.01, wl - s * 0.03)], 0.003) * hull)
    # stern awning, mast with a lateen yard and the furled sail
    shp(cv, poly([(x1 - 0.08, wl - s * 0.07), (x1 - 0.075, wl - s * 0.13), (x1 - 0.005, wl - s * 0.14), (x1, wl - s * 0.08)]), '#b8302a', bv=0.004, gloss=0.2, sh=0.15)
    mx = x0 + (x1 - x0) * 0.42
    shp(cv, line([(mx, wl - s * 0.06), (mx, wl - s * 0.62)], 0.006), '#6a4a2a', bv=0.002, sh=0.1)
    shp(cv, line([(x0 + 0.01, wl - s * 0.30), (mx + 0.16, wl - s * 0.72)], 0.012), '#ece2c8', bv=0.004, gloss=0.2, sh=0.15)
    cv.over('#3a2a1a', lines([[(mx, wl - s * 0.6), (x1 - 0.02, wl - s * 0.08)], [(mx, wl - s * 0.6), (x0 + 0.02, wl - s * 0.06)]], 0.0015) * 0.6)


def _roundship(cv, x0, x1, wl, s):
    w = x1 - x0
    hull = poly([(x0, wl - s * 0.14), (x0 + w * 0.18, wl - s * 0.10), (x0 + w * 0.72, wl - s * 0.10), (x0 + w * 0.76, wl - s * 0.24), (x1, wl - s * 0.26),
                 (x1 - w * 0.02, wl - s * 0.04), (x1 - w * 0.1, wl + s * 0.04), (x0 + w * 0.12, wl + s * 0.04)])
    shp(cv, hull, '#6a4024', bv=0.008, gloss=0.3, sh=0.25)
    cv.over('#e0b050', lines([[(x0 + w * 0.05, wl - s * 0.07), (x1 - w * 0.02, wl - s * 0.08)], [(x0 + w * 0.76, wl - s * 0.19), (x1 - w * 0.01, wl - s * 0.20)]], 0.004) * hull)
    for (mx, mt, yards) in ((x0 + w * 0.30, wl - s * 0.95, (0.80, 0.55)), (x0 + w * 0.55, wl - s * 1.10, (0.95, 0.70, 0.40)), (x0 + w * 0.85, wl - s * 0.70, ())):
        shp(cv, line([(mx, wl - s * 0.10), (mx, mt)], 0.007), '#5a3a1e', bv=0.002, sh=0.1)
        for yf in yards:
            yy = wl - s * yf
            hw = s * 0.12 * (1.2 - 0.4 * (yf - 0.4))
            shp(cv, line([(mx - hw, yy), (mx + hw, yy)], 0.006), '#5a3a1e', bv=0.002, sh=0)
            shp(cv, rrect(mx - hw * 0.9, yy, mx + hw * 0.9, yy + s * 0.035, 0.006), '#ece2c8', bv=0.004, gloss=0.1, sh=0.1)
    mz = x0 + w * 0.85
    shp(cv, line([(mz - 0.03, wl - s * 0.40), (mz + 0.05, wl - s * 0.78)], 0.006), '#ece2c8', bv=0.002, sh=0.1)
    rig = lines([[(x0 + w * 0.30, wl - s * 0.95), (x0, wl - s * 0.15)], [(x0 + w * 0.55, wl - s * 1.10), (x1, wl - s * 0.26)],
                 [(x0 + w * 0.55, wl - s * 1.10), (x0 + w * 0.30, wl - s * 0.95)]], 0.0015)
    cv.over('#2a1e14', rig * 0.6)


def _sangiorgio_splash(cv):
    rng = cv.rng
    cv.fill(vgrad('#3a7cc8', '#dce8f0', 0.0, 0.55))
    n = noise(rng, 4, 3)
    cv.over('#ffffff', np.clip((n - 0.58) * 2.5, 0, 1) * np.clip(1 - YN / 0.30, 0, 1) * 0.4)
    # the steep city on its hills
    hill = poly([(XMIN - 0.1, 0.42), (-0.10, 0.26), (0.15, 0.17), (0.45, 0.14), (0.75, 0.18), (1.0, 0.24), (XMAX + 0.1, 0.30), (XMAX + 0.1, 0.70), (XMIN - 0.1, 0.70)], soft=2)
    cv.over('#7e9670', hill)
    cv.img = np.where((hill > 0.5)[..., None], cv.img * (0.88 + 0.24 * noise(rng, 20, 3)[..., None]), cv.img)
    cols = ['#e2b474', '#e4a28a', '#ead48e', '#eee4d2', '#d89a6a']
    for band_i, (ya, yb) in enumerate(((0.20, 0.34), (0.30, 0.46), (0.42, 0.58), (0.52, 0.67))):
        per = {c: [] for c in cols}
        roofs = []
        for k in range(60):
            x = randx(rng)
            y = ya + rng.random() * (yb - ya)
            if hill[min(H - 1, int(y * (U - 1))), min(W - 1, max(0, int(X0 + x * (U - 1))))] < 0.5:
                continue
            w, h = 0.025 + rng.random() * 0.035, 0.04 + rng.random() * 0.06
            per[cols[int(rng.integers(len(cols)))]].append((x - w / 2, y - h, x + w / 2, y + 0.04))
            roofs.append([(x - w * 0.6, y - h), (x, y - h - 0.014), (x + w * 0.6, y - h)])
        for c in cols:
            if per[c]:
                m = rects(per[c])
                shp(cv, m, c, bv=0.003, gloss=0.1, sh=0.25, ol=0.35)
                cv.mul(m * (np.sin(XN * 300) > 0.6) * (np.sin(YN * 260) > 0.3), 0.35)
        if roofs:
            shp(cv, polys(roofs), '#b05a3a', bv=0.002, gloss=0.1, sh=0, ol=0.35)
        if band_i < 2:
            for _ in range(2):
                x = randx(rng)
                y = ya + rng.random() * (yb - ya)
                shp(cv, rect(x - 0.012, y - 0.13, x + 0.012, y + 0.04), '#e8dcc0', bv=0.004, gloss=0.2, sh=0.25, ol=0.4)
                shp(cv, poly([(x - 0.016, y - 0.13), (x, y - 0.17), (x + 0.016, y - 0.13)]), '#8a5a3a', bv=0.003, sh=0, ol=0.4)
    # the Lanterna on its rock at the far right
    shp(cv, poly([(1.05, 0.70), (1.10, 0.58), (1.24, 0.57), (XMAX + 0.1, 0.70)]), '#8a8070', bv=0.01, sh=0.2)
    shp(cv, rect(1.145, 0.30, 1.195, 0.58), '#ece4d4', bv=0.008, gloss=0.2, sh=0.25)
    shp(cv, rect(1.150, 0.20, 1.190, 0.30), '#ece4d4', bv=0.008, gloss=0.2, sh=0.25)
    shp(cv, rects([(1.14, 0.295, 1.20, 0.305), (1.145, 0.195, 1.195, 0.205)]), '#c8a070', bv=0.003, sh=0)
    shp(cv, union(rect(1.158, 0.165, 1.182, 0.20), ell(1.17, 0.165, 0.014, 0.01)), '#4a4a50', bv=0.004, gloss=0.4, sh=0)
    # the palace
    _sangiorgio_facade(cv, 0.20, 0.80, 0.30, 0.665, rng, icon=False)
    shp(cv, rects([(0.44 - 0.015 * k, 0.665 + 0.008 * k, 0.56 + 0.015 * k, 0.673 + 0.008 * k) for k in range(3)]), '#c8bca4', bv=0.003, sh=0.2, ol=0.4)
    # quay and harbour water with the reflection of the city
    shp(cv, rect(XMIN - 0.1, 0.665, XMAX + 0.1, 0.725), '#bcae94', bv=0.006, gloss=0.2, sh=0.3)
    cv.mul(lines([[(XMIN + 0.08 * k, 0.665), (XMIN + 0.08 * k, 0.725)] for k in range(20)], 0.0015), 0.2)
    cv.over(vgrad('#2a6aa8', '#123864', 0.725, 1.0), band(0.725, 1.3))
    mirror_reflect(cv, 0.725, 0.30, k=0.35, ripple=0.004, blur_px=2)
    wv = np.clip((np.sin(XN * 140 + YN * 900 * 0.05 + noise(rng, 18, 3) * 9) * np.sin(YN * 300 + noise(rng, 9, 2) * 6) - 0.7) * 4, 0, 1)
    cv.add('#c8e4ff', wv * (YN > 0.735) * 0.18)
    # ships at the quay
    _galley(cv, -0.30, 0.16, 0.80, 0.42)
    _roundship(cv, 0.86, 1.26, 0.86, 0.48)
    shp(cv, poly([(0.42, 0.915), (0.60, 0.915), (0.57, 0.94), (0.45, 0.94)]), '#7a4a2a', bv=0.004, gloss=0.2, sh=0.25)
    pers(cv, 0.50, 0.925, 0.06, d=1, coat='#c8a060', hat=None, arm=(90, 100), skin='#b88a64')
    # people on the quay: porters with bales and barrels, officials on the steps, a merchant paying duty
    bale(cv, 0.08, 0.705, 0.05, 0.03)
    bale(cv, 0.12, 0.712, 0.05, 0.03, '#b0603c')
    bale(cv, 0.10, 0.683, 0.045, 0.026)
    barrel(cv, 0.84, 0.712, 0.04)
    barrel(cv, 0.88, 0.715, 0.04)
    barrel(cv, 0.86, 0.68, 0.035)
    barrel(cv, 0.68, 0.718, 0.035, lying=True)
    for (x, d, c, carry) in ((0.02, 1, '#8a6a3a', 'bale'), (0.17, 1, '#6a4a2a', 'bale'), (0.63, -1, '#7a5a3a', 'barrel'), (0.95, -1, '#5a4a3a', 'bale'), (1.03, -1, '#8a5a3a', 'bale')):
        h1, h2, (hx, hy), hr = pers(cv, x, 0.718, 0.10, d=d, coat=c, hem=0.62, legc='#4a3a2a', hat='cap', hatc='#a83a2a', arm=(150, 170) if carry == 'bale' else (40, 80), skin='#b88a64', sh=0.2)
        if carry == 'bale':
            bale(cv, hx - d * 0.012, hy - 0.004, 0.045, 0.03, '#e4d8bc')
    # merchant paying duty under the arcade; officials in black with ledgers on the steps
    shp(cv, rect(0.28, 0.645, 0.34, 0.652), '#6a4024', bv=0.002, sh=0.2, ol=0.4)
    shp(cv, rects([(0.284, 0.652, 0.288, 0.668), (0.332, 0.652, 0.336, 0.668)]), '#5a3420', bv=0.001, sh=0, ol=0.4)
    pers(cv, 0.355, 0.668, 0.075, d=-1, coat='#18181c', hat='cap', hatc='#18181c', arm=(80, 100), skin='#d8a888')
    pers(cv, 0.265, 0.668, 0.08, d=1, coat='#2a5a8a', hat='cap', hatc='#c8302a', arm=(80, 90), skin='#d8a888', fur='#c8a878')
    coin_face(cv, 0.31, 0.642, 0.006, '#f1cc5a', rim=False, sh=0)
    for (x, b) in ((0.47, 0.675), (0.53, 0.683), (0.59, 0.69)):
        h1, h2, _, _ = pers(cv, x, b, 0.085, d=-1, coat='#141418', hat='cap', hatc='#141418', arm=(40, 70), skin='#d8a888')
        if h1 is not None:
            shp(cv, rect(h1[0] - 0.012, h1[1] - 0.01, h1[0] + 0.004, h1[1] + 0.008), '#8a2a1a', bv=0.002, sh=0, ol=0.4)


# ------------------------------------------------------------ Royal Exchange splash
def tudor_queen(cv, x, base, s):
    """Elizabeth I in a white and gold gown: farthingale skirt with a gold lattice, jewelled forepart, pointed bodice,
    puffed sleeves, a great lace ruff, red hair and a small crown."""
    rng = cv.rng
    wy = base - s * 0.50
    L = bez((x - s * 0.07, wy), (x - s * 0.20, base - s * 0.30), (x - s * 0.40, base - s * 0.01), 12)
    Rr = bez((x + s * 0.07, wy), (x + s * 0.20, base - s * 0.30), (x + s * 0.40, base - s * 0.01), 12)
    skirt = poly(L + [(x - s * 0.36, base + s * 0.012), (x + s * 0.36, base + s * 0.012)] + Rr[::-1])
    shp(cv, skirt, '#f2ede2', bv=s * 0.06, gloss=0.25, sh=0.4, ol=0.6)
    cv.mul(skirt * np.clip((np.abs(XN - x) - s * 0.10) / (s * 0.3), 0, 1), 0.18)
    sp = s * 0.07
    d1 = np.abs(np.sin(math.pi * ((XN - x) + (YN - wy)) / sp))
    d2 = np.abs(np.sin(math.pi * ((XN - x) - (YN - wy)) / sp))
    cv.over('#d8a830', skirt * np.clip((0.16 - np.minimum(d1, d2)) * 9, 0, 1) * 0.85)
    cv.add('#ffffff', skirt * np.clip((0.35 - d1 - d2) * 6, 0, 1) * 0.8)
    fp = poly([(x - s * 0.03, wy + s * 0.01), (x + s * 0.03, wy + s * 0.01), (x + s * 0.13, base), (x - s * 0.13, base)])
    shp(cv, fp, '#e8c050', bv=s * 0.02, gloss=0.5, sh=0, ol=0.5)
    cv.over('#b8202a', ells([(x + (rng.random() - 0.5) * s * 0.16 * (k / 8), wy + s * 0.05 + k * s * 0.055, s * 0.009, s * 0.009) for k in range(9)]) * 0.9)
    cv.add('#ffffff', ells([(x + (k % 2 - 0.5) * s * 0.05 * (1 + k / 8), wy + s * 0.07 + k * s * 0.05, s * 0.007, s * 0.007) for k in range(9)]) * 0.8)
    # puffed sleeves (behind the bodice), hands folded at the waist
    for sg in (-1, 1):
        sl = union(ell(x + sg * s * 0.15, base - s * 0.70, s * 0.08, s * 0.10),
                   line([(x + sg * s * 0.17, base - s * 0.66), (x + sg * s * 0.13, base - s * 0.53), (x + sg * s * 0.04, base - s * 0.50)], s * 0.09))
        shp(cv, sl, '#f4f0e6', bv=s * 0.04, gloss=0.3, sh=0.2, ol=0.6)
        cv.over('#d8a830', lines([[(x + sg * s * 0.10, base - s * 0.76), (x + sg * s * 0.20, base - s * 0.66)],
                                  [(x + sg * s * 0.09, base - s * 0.70), (x + sg * s * 0.20, base - s * 0.61)]], s * 0.012) * sl * 0.9)
    bod = poly([(x - s * 0.11, base - s * 0.80), (x + s * 0.11, base - s * 0.80), (x + s * 0.08, base - s * 0.58), (x, base - s * 0.44), (x - s * 0.08, base - s * 0.58)])
    shp(cv, bod, '#f4f0e6', bv=s * 0.03, gloss=0.3, sh=0, ol=0.6)
    stom = poly([(x - s * 0.045, base - s * 0.78), (x + s * 0.045, base - s * 0.78), (x, base - s * 0.47)])
    shp(cv, stom, '#e8c050', bv=s * 0.015, gloss=0.6, sh=0, ol=0.45)
    cv.over('#b8202a', ells([(x, base - s * (0.74 - 0.07 * k), s * 0.01, s * 0.01) for k in range(4)]))
    shp(cv, ells([(x - s * 0.03, base - s * 0.50, s * 0.03, s * 0.025), (x + s * 0.03, base - s * 0.50, s * 0.03, s * 0.025)]), '#f2d8c8', bv=0.003, sh=0, ol=0.45)
    cv.add('#ffffff', ells([(x + s * 0.09 * math.sin(t), base - s * 0.79 + s * 0.20 * (1 - math.cos(t)) * 0.5, s * 0.008, s * 0.008)
                            for t in np.linspace(-1.4, 1.4, 13)]) * 0.9)
    # great lace ruff, head, red curls, crown
    hx, hy, hr = x, base - s * 0.90, s * 0.062
    ruff = ell(hx, base - s * 0.83, s * 0.15, s * 0.055)
    shp(cv, ruff, '#fbfaf4', bv=s * 0.02, gloss=0.3, sh=0.2, ol=0.55)
    cv.mul(ruff * np.clip((np.abs(np.sin(np.arctan2(YN - (base - s * 0.83), XN - hx) * 14)) - 0.7) * 3, 0, 1), 0.25)
    shp(cv, ell(hx, hy, hr, hr * 1.12), '#f4dccc', bv=s * 0.02, gloss=0.2, sh=0.15, ol=0.6)
    cv.over('#2a1a14', ells([(hx - hr * 0.35, hy - hr * 0.05, hr * 0.09, hr * 0.09), (hx + hr * 0.35, hy - hr * 0.05, hr * 0.09, hr * 0.09)]))
    cv.over('#c84040', ell(hx, hy + hr * 0.5, hr * 0.18, hr * 0.08))
    hair = sub(union(ell(hx, hy - hr * 0.55, hr * 1.25, hr * 0.75), ells([(hx + k * hr * 0.42, hy - hr * 0.95, hr * 0.32, hr * 0.32) for k in (-2, -1, 0, 1, 2)])),
               ell(hx, hy + hr * 0.15, hr * 0.95, hr * 0.95))
    shp(cv, hair, '#c0502a', bv=s * 0.015, gloss=0.3, sh=0, ol=0.5)
    cm = union(rect(hx - hr * 0.7, hy - hr * 1.45, hx + hr * 0.7, hy - hr * 1.05),
               poly([(hx - hr * 0.7, hy - hr * 1.4), (hx - hr * 0.5, hy - hr * 1.95), (hx - hr * 0.25, hy - hr * 1.4), (hx, hy - hr * 2.1),
                     (hx + hr * 0.25, hy - hr * 1.4), (hx + hr * 0.5, hy - hr * 1.95), (hx + hr * 0.7, hy - hr * 1.4)]))
    shp(cv, cm, '#f2c84a', bv=s * 0.01, gloss=0.8, sh=0, ol=0.5)
    cv.over('#c8202a', ell(hx, hy - hr * 1.25, hr * 0.13))


def _rex_splash(cv):
    rng = cv.rng
    cv.fill(vgrad('#8a929e', '#d2d6d8', 0.0, 0.32))
    n = noise(rng, 5, 3)
    cv.over('#eef0f2', np.clip((n - 0.5) * 2, 0, 1) * band(0, 0.3) * 0.4)
    stone, dark = '#dcd2bc', '#3a3430'
    roof_t, gal_t, gal_b, arc_b = 0.20, 0.26, 0.42, 0.66
    # back range: slate roof with dormers, the gallery of little shops, the arcade
    shp(cv, rect(XMIN - 0.1, roof_t, XMAX + 0.1, gal_t), '#4e525c', bv=0.006, gloss=0.2, sh=0.2)
    tx = 0.84
    for k in range(14):
        x = XMIN + 0.05 + k * 0.11
        if abs(x - tx) < 0.09:
            continue
        shp(cv, union(rect(x - 0.02, roof_t + 0.012, x + 0.02, gal_t), poly([(x - 0.026, roof_t + 0.015), (x, roof_t - 0.012), (x + 0.026, roof_t + 0.015)])),
            stone, bv=0.004, sh=0.15, ol=0.45)
        cv.over('#3a4048', rect(x - 0.011, roof_t + 0.02, x + 0.011, gal_t - 0.005))
    shp(cv, rect(XMIN - 0.1, gal_t, XMAX + 0.1, arc_b), stone, bv=0.006, gloss=0.15, sh=0.3)
    bw = 0.13
    nb = int((XMAX - XMIN) / bw) + 2
    xs = [0.40 + bw * (i - nb // 2) for i in range(nb)]
    for x in xs:
        if abs(x - tx) < 0.05:
            continue
        wm = rect(x - 0.042, gal_t + 0.03, x + 0.042, gal_b - 0.03)
        cv.shape(wm, '#5a6470', bevel=0.004, depth=-1, gloss=0, shadow=0, outline=0.45, ow=OW())
        cv.over('#c8d0d4', lines([[(x - 0.042, gal_t + 0.03 + 0.02 * j), (x + 0.042, gal_t + 0.03 + 0.02 * j)] for j in range(1, 5)] +
                                 [[(x - 0.042 + 0.021 * j, gal_t + 0.03), (x - 0.042 + 0.021 * j, gal_b - 0.03)] for j in range(1, 4)], 0.0015) * wm * 0.6)
        cv.add('#ffd890', wm * 0.15)
    shp(cv, rect(XMIN - 0.1, gal_b - 0.012, XMAX + 0.1, gal_b + 0.012), lighten(stone, 0.06), bv=0.004, gloss=0.3, sh=0.2)
    # the bell tower rising from the range, topped by the gilded grasshopper
    shp(cv, rect(tx - 0.06, 0.12, tx + 0.06, gal_b), stone, bv=0.012, gloss=0.2, sh=0.35)
    for (ya, yb) in ((0.16, 0.23), (0.28, 0.36)):
        shp(cv, rarch(tx, ya + 0.02, 0.045, yb), dark, bv=0.006, depth=-1, gloss=0, sh=0)
    shp(cv, rect(tx - 0.072, 0.108, tx + 0.072, 0.125), lighten(stone, 0.05), bv=0.004, gloss=0.3, sh=0.2)
    shp(cv, rect(tx - 0.068, 0.25, tx + 0.068, 0.262), lighten(stone, 0.05), bv=0.004, gloss=0.3, sh=0.2)
    shp(cv, union(rect(tx - 0.045, 0.07, tx + 0.045, 0.108), ell(tx, 0.07, 0.045, 0.035) * (YN < 0.07)), '#5a5e66', bv=0.012, gloss=0.5, sh=0.15)
    shp(cv, rect(tx - 0.003, 0.012, tx + 0.003, 0.04), '#c8a040', bv=0.002, gloss=0.6, sh=0)
    grasshopper(cv, tx + 0.006, 0.018, 0.085, d=1)
    # the arcade: round arches on columns, shadowed walk behind; the big entrance arch to the street
    arcs = Z()
    for x in xs:
        if abs(x - 0.40) < 0.01:
            continue
        arcs = union(arcs, rarch(x, 0.52, bw * 0.74, arc_b))
    cv.shape(arcs, '#4a423a', bevel=0.01, depth=-1.0, gloss=0, shadow=0, outline=0.5, ow=OW())
    cv.over('#7a6e5e', arcs * (YN > 0.60) * 0.6)
    ent = rarch(0.40, 0.50, bw * 0.92, arc_b + 0.01)
    cv.shape(ent, '#e8e6e0', bevel=0.01, depth=-1.0, gloss=0, shadow=0, outline=0.5, ow=OW())
    cv.over(vgrad('#c8ccd0', '#8a8478', 0.46, arc_b), ent * 0.6)
    cols = rects([(x + bw * 0.5 - 0.012, gal_b + 0.012, x + bw * 0.5 + 0.012, arc_b) for x in xs])
    shp(cv, cols, lighten(stone, 0.08), bv=0.008, gloss=0.4, sh=0.2)
    shp(cv, rects([(x + bw * 0.5 - 0.02, gal_b + 0.012, x + bw * 0.5 + 0.02, gal_b + 0.03) for x in xs]), lighten(stone, 0.1), bv=0.004, gloss=0.3, sh=0)
    # paved courtyard
    tile_floor(cv, arc_b, 1.0, '#cfc6b2', vx=0.40, vy=0.50, rows=6, k=0.25)
    # courtiers coming through the entrance behind the Queen
    for (x, c) in ((0.35, '#2a2a30'), (0.45, '#6a2030')):
        pers(cv, x, 0.73, 0.21, d=1 if x < 0.4 else -1, coat=c, hem=0.62, legc='#e8e2d4', hat='flat', hatc='#141414', ruff=True, arm=(10, 30), arm2=5,
             skin='#e0b49a', haze=0.15, hazec='#c8ccd0')
    # heralds sounding trumpets, turned outwards to the crowd
    for (x, d) in ((0.16, -1), (0.66, 1)):
        h1, h2, (hx, hy), hr = pers(cv, x, 0.84, 0.30, d=d, coat='#b82a2a', hem=0.60, legc='#e8d8b0', hat='flat', hatc='#141414', trim='#e8c040',
                                    arm=(60, 125), arm2=(40, 120), skin='#e0b49a')
        t0 = (hx + d * hr * 0.9, hy + hr * 0.3)
        t1 = (hx + d * 0.17, hy - 0.15)
        cv.shape(line([t0, t1], 0.007), '#f0c84a', bevel=0.002, gloss=0.8, shadow=0.15, outline=0.45, ow=OW())
        bx, by = t1
        cv.shape(rot(poly([(bx - 0.016, by + 0.0), (bx + 0.016, by + 0.0), (bx + 0.026, by - 0.03), (bx - 0.026, by - 0.03)]), -d * 47, bx, by), '#f2d050',
                 bevel=0.004, gloss=0.8, shadow=0, outline=0.5, ow=OW())
        mx, my = hx + d * 0.09, hy - 0.07
        ban = poly([(mx - 0.026, my), (mx + 0.026, my - d * 0.01), (mx + 0.026, my + 0.055), (mx, my + 0.07), (mx - 0.026, my + 0.06)])
        shp(cv, ban, '#c8202a', bv=0.006, gloss=0.2, sh=0.2)
        cv.over('#f0c840', sub(ban, shrink(ban, 0.005)) * 0.9)
        shp(cv, ell(mx, my + 0.028, 0.012), '#f0c840', bv=0.004, gloss=0.5, sh=0, ol=0.4)
    # Queen Elizabeth in white and gold
    tudor_queen(cv, 0.41, 0.90, 0.44)
    # merchants of many nations, in groups, bargaining and reading letters
    group = [(-0.20, 0.93, 0.36, 1, '#2a4a3a', None, 'beret', '#1a1a1a', 'talk'),       # Hanseatic
             (-0.05, 0.95, 0.38, -1, '#141418', '#6a4a2a', 'flat', '#141414', 'letter'),  # English
             (0.04, 0.80, 0.24, -1, '#3a2a20', '#c8a878', 'flat', '#141414', None),
             (0.82, 0.93, 0.36, 1, '#141418', '#5a3a1e', 'flat', '#141414', 'letter'),   # English
             (0.97, 0.95, 0.38, -1, '#4a5038', '#c8a878', 'tophat', '#1a1612', 'talk'),  # Flemish
             (1.13, 0.90, 0.34, -1, '#8a1a1e', None, 'cap', '#5a1014', 'letter'),        # Italian
             (0.60, 0.755, 0.20, 1, '#2a2a3a', None, 'flat', '#141414', None),
             (0.76, 0.75, 0.20, -1, '#5a4a2a', '#c8a878', 'flat', '#141414', 'talk'),
             (1.02, 0.765, 0.21, -1, '#141418', None, 'flat', '#141414', None),
             (-0.12, 0.775, 0.21, 1, '#3a3a46', None, 'beret', '#141414', None)]
    for (x, b, s, d, c, fur, hat, hc, item) in sorted(group, key=lambda g: g[1]):
        arm = {'letter': (30, 125), 'talk': (40, 105), None: (10, 25)}[item]
        h1, h2, _, _ = pers(cv, x, b, s, d=d, coat=c, fur=fur, hat=hat, hatc=hc, ruff=True, arm=arm, arm2=(8, 20),
                            skin='#e0b49a', hair='#5a3a1e', beard='#5a3a1e' if s > 0.3 and d < 0 else None, hem=0.80 if s > 0.3 else 0.75,
                            legc='#1a1a1a')
        if item == 'letter' and h1 is not None:
            lx, ly = h1
            lm = rot(rrect(lx - 0.035, ly - 0.055, lx + 0.025, ly + 0.0, 0.004), -d * 12, lx, ly)
            shp(cv, lm, '#f4ecd8', bv=0.004, gloss=0.1, sh=0.3)
            cv.mul(rot(lines([[(lx - 0.025, ly - 0.045 + 0.01 * j), (lx + 0.015, ly - 0.045 + 0.01 * j)] for j in range(4)], 0.002), -d * 12, lx, ly) * lm, 0.4)


def shrink(m, w):
    """Erode a mask by about w (normalised units)."""
    return np.clip((blur(m, w) - 0.5) * 4, 0, 1) * m


# ------------------------------------------------------------ Bank of England splash
def _old_lady(cv, x, base, s):
    """A stout old lady in a dress of banknotes, sitting on a strongbox (after the 1797 cartoon)."""
    rng = cv.rng
    ow = OW()
    box = rrect(x - s * 0.36, base - s * 0.34, x + s * 0.36, base, s * 0.03)
    shp(cv, box, '#4a4e56', bv=s * 0.04, gloss=0.4, sh=0.4)
    shp(cv, rects([(x - s * 0.30, base - s * 0.34, x - s * 0.24, base), (x + s * 0.24, base - s * 0.34, x + s * 0.30, base)]), '#2e3238', bv=s * 0.01, gloss=0.3, sh=0, ol=0.4)
    shp(cv, rrect(x - s * 0.05, base - s * 0.24, x + s * 0.05, base - s * 0.12, s * 0.01), '#d8b048', bv=s * 0.015, gloss=0.8, sh=0)
    # gold spilling from under the lid
    for k in range(7):
        coin_face(cv, x - s * 0.30 + k * s * 0.09 + rng.random() * 0.01, base - s * 0.345 + rng.random() * 0.01, s * 0.03, '#f1cc5a', rim=False, ry=s * 0.014, sh=0.1, ol=0.5)
    # skirt (draped over the box front), body, shawl, head with a big bonnet
    skirt = poly([(x - s * 0.14, base - s * 0.62), (x + s * 0.14, base - s * 0.62), (x + s * 0.32, base - s * 0.36), (x + s * 0.26, base - s * 0.16),
                  (x - s * 0.20, base - s * 0.16), (x - s * 0.34, base - s * 0.36)])
    torso = union(ell(x, base - s * 0.62, s * 0.19, s * 0.15), poly([(x - s * 0.15, base - s * 0.80), (x + s * 0.15, base - s * 0.80), (x + s * 0.19, base - s * 0.58), (x - s * 0.19, base - s * 0.58)]))
    dress = union(skirt, torso)
    shp(cv, dress, '#f4efe0', bv=s * 0.05, gloss=0.2, sh=0.35, ol=0.6)
    for k in range(26):
        nx = x + (rng.random() - 0.5) * s * 0.62
        ny = base - s * (0.18 + rng.random() * 0.60)
        nm = rot(rect(nx - s * 0.06, ny - s * 0.035, nx + s * 0.06, ny + s * 0.035), (rng.random() - 0.5) * 50, nx, ny)
        cv.over('#fbf8ee', nm * dress)
        cv.over('#2a2a2a', sub(nm, shrink(nm, s * 0.006)) * dress * 0.6)
        cv.over('#3a3a3a', rot(lines([scribble(rng, nx - s * 0.04, nx + s * 0.02, ny - s * 0.01, s * 0.004, wav=s * 0.012), [(nx - s * 0.04, ny + s * 0.015), (nx + s * 0.035, ny + s * 0.015)]],
                                     max(0.0015, s * 0.006)), 0, nx, ny) * nm * dress * 0.55)
    # feet
    shp(cv, ells([(x - s * 0.10, base - s * 0.14, s * 0.05, s * 0.025), (x + s * 0.12, base - s * 0.14, s * 0.05, s * 0.025)]), '#2a1e18', bv=s * 0.01, sh=0.2, ol=0.5)
    # arms folded over the middle
    arms = union(line([(x - s * 0.17, base - s * 0.74), (x - s * 0.15, base - s * 0.60), (x + s * 0.10, base - s * 0.60)], s * 0.08),
                 line([(x + s * 0.17, base - s * 0.74), (x + s * 0.16, base - s * 0.62), (x - s * 0.08, base - s * 0.63)], s * 0.08))
    shp(cv, arms, '#e8e2d0', bv=s * 0.03, gloss=0.2, sh=0.2, ol=0.6)
    shp(cv, ells([(x + s * 0.10, base - s * 0.60, s * 0.03, s * 0.03), (x - s * 0.08, base - s * 0.63, s * 0.03, s * 0.03)]), '#f0c8b0', bv=0.003, sh=0, ol=0.4)
    shp(cv, poly([(x - s * 0.18, base - s * 0.80), (x + s * 0.18, base - s * 0.80), (x + s * 0.10, base - s * 0.70), (x, base - s * 0.66), (x - s * 0.10, base - s * 0.70)]),
        '#c83a3a', bv=s * 0.02, gloss=0.2, sh=0, ol=0.5)
    hx, hy, hr = x, base - s * 0.90, s * 0.10
    shp(cv, ell(hx, hy, hr, hr * 1.05), '#f0c8b0', bv=s * 0.02, gloss=0.2, sh=0.15, ol=0.6)
    cv.add('#ff8080', ells([(hx - hr * 0.5, hy + hr * 0.25, hr * 0.22, hr * 0.15), (hx + hr * 0.5, hy + hr * 0.25, hr * 0.22, hr * 0.15)]) * 0.35)
    cv.over('#2a1a14', ells([(hx - hr * 0.35, hy - hr * 0.05, hr * 0.08, hr * 0.08), (hx + hr * 0.35, hy - hr * 0.05, hr * 0.08, hr * 0.08)]))
    cv.over('#8a3a3a', arc(hx, hy + hr * 0.35, hr * 0.3, hr * 0.15, 20, 160, max(0.002, s * 0.01)))
    bon = sub(union(ell(hx, hy - hr * 0.45, hr * 1.45, hr * 1.0), ell(hx, hy - hr * 1.15, hr * 0.9, hr * 0.7)), ell(hx, hy + hr * 0.25, hr * 0.95, hr * 0.95))
    shp(cv, bon, '#f6f2e8', bv=s * 0.03, gloss=0.2, sh=0.15, ol=0.6)
    cv.over('#c83a3a', arc(hx, hy - hr * 0.3, hr * 1.1, hr * 0.6, 200, 340, max(0.003, s * 0.02)) * bon * 0.9)


def _boe_splash(cv):
    rng = cv.rng
    cv.fill(vgrad('#a8b4c2', '#ece6da', 0.0, 0.70))
    # London beyond the corner: roofs, chimneys with smoke, St Paul's dome far off
    rf = []
    for k in range(9):
        x = 0.80 + k * 0.06
        h = 0.36 + rng.random() * 0.08
        rf.append((x, h, x + 0.06, 0.70))
    shp(cv, rects(rf), '#9a8a7a', bv=0.004, gloss=0.1, sh=0.1, ol=0.35)
    cv.over('#c4ccd4', band(0.0, 0.70) * (XN > 0.78) * 0.25)
    sx, sy = 1.12, 0.36
    cv.over('#a8b0bc', union(rect(sx - 0.05, sy, sx + 0.05, sy + 0.05), ell(sx, sy, 0.045, 0.05) * (YN < sy), rect(sx - 0.008, sy - 0.08, sx + 0.008, sy - 0.04),
                             ell(sx, sy - 0.085, 0.006), rect(sx - 0.075, sy + 0.04, sx + 0.075, 0.42)))
    cv.over('#c8ced6', ell(sx - 0.015, sy - 0.015, 0.02, 0.03) * ell(sx, sy, 0.045, 0.05) * 0.6)
    for (cx_, cy_) in ((0.86, 0.36), (1.0, 0.37), (1.22, 0.35), (-0.18, 0.27)):
        shp(cv, rect(cx_ - 0.008, cy_ - 0.03, cx_ + 0.008, cy_ + 0.02), '#7a5a4a', bv=0.003, sh=0, ol=0.4)
        for j in range(5):
            cv.over('#8a8a90', ell(cx_ - 0.03 * j - 0.01, cy_ - 0.05 - 0.035 * j, 0.02 + 0.012 * j, soft=8) * (0.45 - 0.07 * j))
    # the Bank: long windowless wall, the rounded columned corner, the wall turning away beyond it
    stone = '#e8e2d2'
    soane_wall(cv, XMIN - 0.05, 0.62, 0.30, 0.70, stone, icon=False)
    beyond = poly([(0.78, 0.30), (0.98, 0.36), (0.98, 0.665), (0.78, 0.70)])
    shp(cv, beyond, darken(stone, 0.15), bv=0.004, gloss=0.1, sh=0.2)
    cv.over(darken(stone, 0.32), polys([[(0.82, 0.43), (0.86, 0.445), (0.86, 0.60), (0.82, 0.61)], [(0.90, 0.455), (0.94, 0.47), (0.94, 0.585), (0.90, 0.59)]]) * 0.8)
    tivoli_corner(cv, 0.70, 0.24, 0.70, 0.10, stone, icon=False)
    # pavement and cobbled street
    shp(cv, rect(XMIN - 0.1, 0.70, XMAX + 0.1, 0.735), '#b0a898', bv=0.004, gloss=0.1, sh=0.2)
    cv.over(vgrad('#7a7266', '#5a544a', 0.735, 1.0), band(0.735, 1.3))
    cb = noise(rng, 80, 1)
    cv.img = np.where((YN > 0.74)[..., None], cv.img * (0.85 + 0.3 * cb[..., None]), cv.img)
    # clerks in top hats with ledgers, a messenger with a strapped bag of gold
    for (x, d, c) in ((0.10, 1, '#1e1e26'), (0.24, -1, '#2a2a36'), (0.34, 1, '#24242c')):
        h1, h2, _, _ = pers(cv, x, 0.735, 0.20, d=d, coat=c, hem=0.62, legc='#6a6a70', hat='tophat', hatc='#141418', arm=(20, 60), arm2=-10,
                            skin='#e0b49a', ruff=False)
        if h1 is not None:
            shp(cv, rrect(h1[0] - 0.025, h1[1] - 0.04, h1[0] + 0.01, h1[1] + 0.01, 0.004), '#6a2a1a', bv=0.004, gloss=0.3, sh=0.2)
    h1, h2, (hx, hy), hr = pers(cv, 1.15, 0.88, 0.26, d=-1, coat='#6a2a1a', hem=0.62, legc='#c8c0a8', hat='tophat', hatc='#18181c', arm=(70, 110), arm2=(-40, -10), skin='#e0b49a')
    cv.shape(line([(1.15 + 0.03, 0.88 - 0.26 * 0.78), (1.15 - 0.04, 0.88 - 0.26 * 0.45)], 0.008), '#3a2414', bevel=0.002, shadow=0, outline=0.4, ow=OW())
    bg = union(rrect(1.09, 0.88 - 0.26 * 0.50, 1.15, 0.88 - 0.26 * 0.30, 0.01), ell(1.12, 0.88 - 0.26 * 0.50, 0.02, 0.012))
    shp(cv, bg, '#7a4a24', bv=0.008, gloss=0.3, sh=0.25)
    cv.add('#ffd860', ells([(1.10, 0.88 - 0.26 * 0.52, 0.008, 0.005), (1.115, 0.88 - 0.26 * 0.53, 0.007, 0.004)]) * 0.9)
    # black coach drawn by two horses
    horse(cv, 1.00, 0.955, 0.26, d=1, col='#2a1e16', step=0.6)
    horse(cv, 0.94, 0.935, 0.25, d=1, col='#5a3a24', step=-0.5)
    cv.over('#1a1410', lines([[(0.70, 0.84), (0.98, 0.80)], [(0.70, 0.85), (1.06, 0.80)]], 0.004))
    cb_ = union(rrect(0.46, 0.66, 0.72, 0.87, 0.03), poly([(0.46, 0.80), (0.72, 0.80), (0.70, 0.89), (0.48, 0.89)]))
    shp(cv, cb_, '#16161a', bv=0.012, gloss=0.6, sh=0.4)
    cv.over('#a8b8c4', rrect(0.50, 0.69, 0.57, 0.75, 0.006) * 0.85)
    cv.over('#a8b8c4', rrect(0.62, 0.69, 0.69, 0.75, 0.006) * 0.85)
    cv.over('#8a1a1a', sub(rrect(0.585, 0.69, 0.61, 0.86, 0.004), rrect(0.588, 0.693, 0.607, 0.857, 0.003)) * 0.8)
    shp(cv, rect(0.72, 0.74, 0.80, 0.76), '#16161a', bv=0.004, gloss=0.4, sh=0.2)
    pers(cv, 0.765, 0.80, 0.19, d=1, coat='#2a3a5a', hem=0.62, legc='#c8c0a8', hat='tophat', hatc='#141418', arm=(50, 90), arm2=(30, 80), skin='#e0b49a', sh=0.1)
    shp(cv, rect(0.72, 0.745, 0.81, 0.775), '#16161a', bv=0.004, gloss=0.4, sh=0.2)
    wheel(cv, 0.50, 0.90, 0.07, '#b8222a')
    wheel(cv, 0.69, 0.90, 0.075, '#b8222a')
    # the Old Lady of Threadneedle Street in the lower-left corner
    _old_lady(cv, -0.08, 0.995, 0.40)


# ------------------------------------------------------------ Piccadilly Lights splash
def _picc_splash(cv):
    rng = cv.rng
    cv.fill(vgrad('#05060e', '#1a1e34', 0.0, 0.6))
    # buildings at the left: dark facades with lit windows
    lb = rect(XMIN - 0.1, 0.16, 0.30, 0.62)
    shp(cv, lb, '#1e1c24', bv=0.004, gloss=0.1, sh=0.2)
    wins = []
    for i in range(10):
        for j in range(6):
            if rng.random() < 0.55:
                x = XMIN + 0.02 + i * 0.055
                y = 0.20 + j * 0.065
                wins.append((x, y, x + 0.025, y + 0.035))
    cv.over('#ffc870', rects(wins) * lb * 0.55)
    # the curved corner building: its face wraps round a drum, so panels narrow towards both ends;
    # covered from the pavement to the roof in lights
    cx0, R = 0.82, 0.62
    roofline = 0.05 + 0.03 * ((XN - cx0) / R) ** 2
    face = (YN > roofline) * (YN < 0.62) * (XN > 0.28)
    face = blur(face.astype(np.float32), 0.001)
    cv.over('#16141c', face)
    cv.over('#2a2630', np.clip(1 - np.abs(YN - roofline) / 0.008, 0, 1) * (XN > 0.28))
    ts = np.linspace(-1.05, 1.25, 15)
    edges = [cx0 + R * math.sin(t) for t in ts]
    rows = [(0.08, 0.20), (0.22, 0.33), (0.35, 0.46), (0.48, 0.555)]
    k = 0
    for ri, (ya, yb) in enumerate(rows):
        i = 0
        while i < len(edges) - 1:
            span = 1 + int(rng.integers(3)) if ri != 1 else 1 + int(rng.integers(2))
            j = min(i + span, len(edges) - 1)
            x0, x1 = edges[i] + 0.006, edges[j] - 0.006
            if x1 - x0 > 0.02 and x0 > 0.29 and rng.random() < 0.9:
                tm = (ts[i] + ts[j]) / 2
                curve = 0.03 * math.sin(tm) ** 2
                ya2, yb2 = ya + curve + rng.random() * 0.012, yb + curve - rng.random() * 0.012
                shape_k = int(rng.integers(6))
                if shape_k == 5 and (x1 - x0) < 0.16:
                    m = ell((x0 + x1) / 2, (ya2 + yb2) / 2, (x1 - x0) / 2, (yb2 - ya2) / 2)
                else:
                    m = rrect(x0, ya2, x1, yb2, 0.008)
                col = NEON[k % 5]
                sign(cv, m, col, rng, kind=int(rng.integers(4)))
                # chaser bulbs round the edge of every other sign
                if k % 2 == 0:
                    ring_m = sub(m, shrink(m, 0.006))
                    dots = np.clip((np.sin(XN * 520) * np.sin(YN * 520) - 0.2) * 3, 0, 1)
                    cv.add('#fff6d0', ring_m * dots * 0.9)
                k += 1
            i = j
    # shop fronts at street level
    cv.add('#ffe0a0', rects([(0.32 + 0.06 * i, 0.575, 0.36 + 0.06 * i, 0.615) for i in range(16)]) * (XN > 0.30) * 0.35)
    # the curve: light falls off where the facade turns away
    u = np.clip((XN - cx0) / R, -1, 1)
    cv.img = np.where((face > 0.5)[..., None], cv.img * np.clip(0.50 + 0.60 * np.cos(np.arcsin(u) * 0.9 - 0.1), 0.3, 1.15)[..., None], cv.img)
    # wet street with the lights reflected in it
    cv.over('#121218', band(0.62, 1.3))
    mirror_reflect(cv, 0.62, 0.06, k=0.65, ripple=0.006, blur_px=4)
    cv.add('#ffffff', np.clip((noise(rng, 60, 2) - 0.7) * 4, 0, 1) * (YN > 0.63) * 0.15)
    # buses and taxis
    bus(cv, 0.86, 0.73, 0.38, 0.21, d=-1, far=0.25)
    taxi(cv, -0.24, 0.80, 0.20, d=1)
    bus(cv, 0.40, 0.88, 0.50, 0.30, d=-1)
    taxi(cv, 0.96, 0.93, 0.26, d=-1)
    # the fountain with the winged archer, and the flower seller on its steps
    top = fountain(cv, 0.14, 0.90, 0.46, stone='#34322e')
    anteros(cv, 0.12, top, 0.30)
    pers(cv, 0.34, 0.93, 0.24, d=-1, coat='#5a3a4a', hat='bonnet', hatc='#3a2a3a', arm=(40, 95), arm2=(20, 60), skin='#e0b49a', wide=1.2)
    bk = union(ell(0.275, 0.865, 0.05, 0.022) * (YN > 0.86), ell(0.275, 0.865, 0.05, 0.012))
    fl = ells([(0.24 + 0.012 * i + rng.random() * 0.004, 0.855 - rng.random() * 0.012, 0.009, 0.009) for i in range(7)])
    shp(cv, fl, '#ff5a8a', bv=0.003, gloss=0.4, sh=0, ol=0.4)
    cv.over('#ffe04a', ells([(0.245 + 0.024 * i, 0.85, 0.006, 0.006) for i in range(3)]))
    shp(cv, bk, '#8a6a3a', bv=0.006, gloss=0.3, sh=0.2)
    # people under umbrellas in the rain, in the foreground
    walkers = [(-0.17, 1.03, 0.32, 1, '#4a4038', '#141418'), (0.58, 1.04, 0.34, 1, '#6a5a44', '#a01a22'),
               (0.74, 1.03, 0.31, -1, '#3a3a40', '#1a2a4a'), (1.12, 1.04, 0.34, -1, '#2a2a30', '#141418')]
    for (x, b, s, d, c, uc) in walkers:
        h1, h2, (hx, hy), hr = pers(cv, x, b, s, d=d, coat=c, hem=0.72, legc='#1a1a1e', hat='beret' if d > 0 else 'tophat', hatc='#222226',
                                    arm=(30, 170), arm2=(10, 25), skin='#e0b49a', sh=0.15)
        if h1 is not None:
            umbrella(cv, h1, s, uc)
    # rain
    drops = []
    for _ in range(170):
        x, y = randx(rng), rng.random()
        drops.append([(x, y), (x - 0.008, y + 0.035)])
    cv.add('#c8d4e8', lines(drops, 0.0015, soft=1.0) * 0.35)


ICONS = {
    'hz_tech_caravan_trade': hz_tech_caravan_trade,
    'hz_tech_bills_of_exchange': hz_tech_bills_of_exchange,
    'hz_tech_double_entry_bookkeeping': hz_tech_double_entry_bookkeeping,
    'hz_tech_central_banking': hz_tech_central_banking,
    'hz_tech_advertising': hz_tech_advertising,
    'hz_tech_distributed_ledgers': hz_tech_distributed_ledgers,
    'hz_caravanserai': hz_caravanserai,
    'hz_sultan_han': hz_sultan_han,
    'hz_money_changer': hz_money_changer,
    'hz_hawala_office': hz_hawala_office,
    'hz_medici_bank': hz_medici_bank,
    'hz_counting_house': hz_counting_house,
    'hz_palazzo_san_giorgio': hz_palazzo_san_giorgio,
    'hz_royal_exchange': hz_royal_exchange,
    'hz_clearing_house': hz_clearing_house,
    'hz_bank_of_england': hz_bank_of_england,
    'hz_trade_mark_registry': hz_trade_mark_registry,
    'hz_display_windows': hz_display_windows,
    'hz_piccadilly_lights': hz_piccadilly_lights,
    'hz_provenance_ledger': hz_provenance_ledger,
}

SPLASH_IDS = ['hz_sultan_han', 'hz_medici_bank', 'hz_palazzo_san_giorgio', 'hz_royal_exchange', 'hz_bank_of_england', 'hz_piccadilly_lights']

if __name__ == '__main__':
    from sheet import run
    keys = None
    if MODE == 'splash' and len(sys.argv) <= 1:
        keys = SPLASH_IDS
    run('icons_r7_tp', 'r7_tp', keys=keys, procs=3)
