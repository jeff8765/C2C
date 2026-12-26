"""Round 14 "Cavalcade" - batch ZQ: 6 World Wonders (Renaissance), icon 64 + splash 720 x 480 from ONE scene each, of
staging/ZQ/_work/art_ZQ.tsv. Painter r14-art-w1, 2026-12-05.

    python icons_r14_zq.py [ids] --procs 4                                                         -> out/r14_zq/icon
    $env:PAINT_MODE='splash'; python icons_r14_zq.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r14_zq/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_world_b import blob, curve                                         # noqa: F401
from icons_r11_wm import figure, palm_tree, blobm, tex, crowd, spread_tree       # noqa: F401
from icons_r11_pa import parch, rarch, lead_dome                                 # noqa: F401
from icons_r11_pc import ea_roof, reflect                                        # noqa: F401
from icons_r12_ke import water, courses                                          # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05


# ===================================================================================== helpers
def cedar(cv, x, base, h, col='#24402a', trunk='#6a3a26'):
    """A Japanese cedar (sugi): tall straight red-brown trunk, a narrow dark spire of foliage tiers."""
    w = h * 0.20
    S(cv, rect(x - w * 0.10, base - h * 0.75, x + w * 0.10, base), hgrad(lighten(trunk, 0.2), darken(trunk, 0.3), x - w * 0.1, x + w * 0.1), bv=w * 0.04, gl=0.2, sh=0.3, ol=0.45)
    for i in range(6):
        t = i / 6.0
        y = base - h * (0.28 + 0.12 * i)
        ww = w * (1.0 - 0.75 * t)
        S(cv, poly([(x - ww, y + h * 0.03), (x, y - h * 0.16), (x + ww, y + h * 0.03)]), vgrad(lighten(col, 0.15), darken(col, 0.2), y - h * 0.16, y), bv=0.004, gl=0.15, sh=0.3, ol=0.4)


def brackets(cv, x0, x1, y0, y1, n=None):
    """A dense band of gilded and painted bracket sets (tokyo) under an eave."""
    n = n or max(4, int((x1 - x0) / 0.04))
    S(cv, rect(x0, y0, x1, y1), '#2a6a5a', bv=0.003, gl=0.3, sh=0.25)
    g = (x1 - x0) / n
    cv.over(GOLD, union(*[rect(x0 + g * (i + 0.2), y0 + (y1 - y0) * 0.15, x0 + g * (i + 0.8), y1 - (y1 - y0) * 0.15) for i in range(n)]) * 0.9)
    cv.over('#c83a2a', union(*[rect(x0 + g * (i + 0.42), y0, x0 + g * (i + 0.58), y1) for i in range(n)]) * 0.8)


def karahafu(cv, cx, y, w, h, col='#1e1e24', trim=GOLD):
    """The cusped, undulating Chinese gable (kara-hafu) over the front of a Japanese gate."""
    top = bez((cx - w / 2, y), (cx - w * 0.30, y - h * 0.15), (cx - w * 0.12, y - h * 1.0), 10) + [(cx, y - h * 1.05)]
    top = top + [(2 * cx - px, py) for (px, py) in top[::-1]][1:]
    m = poly(top + [(cx + w / 2, y + h * 0.12), (cx - w / 2, y + h * 0.12)])
    S(cv, m, vgrad(lighten(col, 0.18), darken(col, 0.2), y - h, y), bv=0.006, gl=0.4, sh=0.3)
    thin(cv, line(top, mw(0.014, 0.005)), trim, sh=0.0, ol=0.3, ow=0.002)
    S(cv, ell(cx, y - h * 0.45, w * 0.08, h * 0.30), trim, bv=0.004, gl=0.7, sh=0.0)


def yomeimon(cv, cx, base, s):
    """The Yomeimon gate of Nikko: white lacquered columns, gilded brackets in two tiers, a balcony, a black roof
    with a cusped front gable."""
    W = 0.62 * s
    S(cv, rect(cx - W * 0.62, base - 0.035 * s, cx + W * 0.62, base), vgrad('#c8c4b8', '#8a867c', base - 0.035 * s, base), bv=0.006, gl=0.3, sh=0.35)
    lb, lt = base - 0.035 * s, base - 0.30 * s
    D(cv, rect(cx - W / 2, lt, cx + W / 2, lb), '#2a1e1a', depth=-1)
    for i in range(5):
        x = cx - W / 2 + W * i / 4
        cw = 0.035 * s
        S(cv, rect(x - cw / 2, lt, x + cw / 2, lb), hgrad('#ffffff', '#c8c4bc', x - cw / 2, x + cw / 2), bv=cw * 0.25, gl=0.5, sh=0.3, ol=0.45)
        cv.over('#b8b0a0', lines([((x - cw * 0.3, y), (x + cw * 0.3, y + 0.01 * s)) for y in np.arange(lt + 0.02 * s, lb, 0.03 * s)], mw(0.006, 0.0015)) * 0.6)
    for k in (-1, 1):
        S(cv, rect(cx + k * W * 0.375 - W * 0.09, lt + 0.03 * s, cx + k * W * 0.375 + W * 0.09, lb), '#f4f2ec', bv=0.004, gl=0.3, sh=0.3)
        S(cv, ell(cx + k * W * 0.375, lt + 0.14 * s, W * 0.06, 0.06 * s), '#c8a040', bv=0.004, gl=0.6, sh=0.2)
    brackets(cv, cx - W * 0.56, cx + W * 0.56, lt - 0.05 * s, lt)
    ea_roof(cv, cx, lt - 0.05 * s, W * 1.22, 0.07 * s, col='#22222a', ridge=0.92, tip=0.05 * s, lift=0.6, under=None)
    ub = lt - 0.09 * s
    S(cv, rect(cx - W * 0.56, ub - 0.025 * s, cx + W * 0.56, ub), '#f4f0e6', bv=0.003, gl=0.3, sh=0.2)
    cv.over('#c83a2a', union(*[rect(x - 0.004 * s, ub - 0.025 * s, x + 0.004 * s, ub) for x in np.linspace(cx - W * 0.54, cx + W * 0.54, 13)]) * 0.9)
    ut = ub - 0.14 * s
    S(cv, rect(cx - W * 0.42, ut, cx + W * 0.42, ub - 0.025 * s), '#f6f4ee', bv=0.004, gl=0.3, sh=0.25)
    for i in range(4):
        x = cx - W * 0.42 + W * 0.84 * (i + 0.5) / 4
        S(cv, rect(x - W * 0.07, ut + 0.02 * s, x + W * 0.07, ub - 0.04 * s), '#1e1e24', bv=0.003, gl=0.3, sh=0.0)
        cv.over(GOLD, ring(x, (ut + ub) / 2 - 0.02 * s, W * 0.045, 0.035 * s, mw(0.01, 0.003)) * 0.9)
    brackets(cv, cx - W * 0.50, cx + W * 0.50, ut - 0.05 * s, ut)
    ry = ut - 0.05 * s
    ea_roof(cv, cx, ry, W * 1.34, 0.15 * s, col='#1a1a20', ridge=0.62, tip=0.07 * s, lift=0.55, under=None)
    karahafu(cv, cx, ry + 0.005 * s, W * 0.46, 0.08 * s)
    for k in (-1, 1):
        S(cv, ell(cx + k * W * 0.31, ry - 0.15 * s, 0.018 * s, 0.03 * s), GOLD, bv=0.004, gl=0.7, sh=0.1)


def pagoda5(cv, cx, base, h, w, body='#c8402a', roof='#2a2a30'):
    """A five-storey pagoda: red storeys under five spreading roofs, a bronze finial of nine rings."""
    st = h * 0.13
    y = base
    for i in range(5):
        ww = w * (0.46 - 0.04 * i)
        S(cv, rect(cx - ww / 2, y - st * 0.7, cx + ww / 2, y), vgrad(lighten(body, 0.1), darken(body, 0.2), y - st * 0.7, y), bv=0.004, gl=0.2, sh=0.3)
        D(cv, rect(cx - ww * 0.12, y - st * 0.55, cx + ww * 0.12, y), '#3a1a14', depth=-1)
        ea_roof(cv, cx, y - st * 0.62, w * (1.0 - 0.08 * i), st * 0.42, col=roof, ridge=0.2, tip=w * 0.05, lift=0.7, under=None, lines_=False)
        y -= st
    thin(cv, line([(cx, y + st * 0.3), (cx, base - h)], mw(0.012, 0.004)), '#8a6a3a', sh=0.1)
    cv.over('#a8843a', lines([((cx - w * 0.06, yy), (cx + w * 0.06, yy)) for yy in np.linspace(y, base - h * 0.95, 9)], mw(0.008, 0.002)))


def bell_top(cv, cx, base, w, h, col='#a8a49c'):
    """The bell-shaped cap of a tower of Mexico City Cathedral (Ortiz de Castro): a squat inverted bell - flared
    lip, concave waist, round shoulder - ribbed, carrying a small lantern, a ball and a cross."""
    T = [0.0, 0.06, 0.18, 0.34, 0.50, 0.64, 0.76, 0.86, 0.94, 1.0]
    Rf = [1.00, 0.90, 0.74, 0.64, 0.62, 0.60, 0.54, 0.44, 0.28, 0.0]
    bh = h * 0.62
    pts = [(cx + w / 2 * r, base - bh * t) for t, r in zip(T, Rf)]
    m = poly(pts + [(2 * cx - x, y) for (x, y) in pts[::-1]])
    m = blur(m, w * 0.02)
    S(cv, m, hgrad(lighten(col, 0.22), darken(col, 0.28), cx - w / 2, cx + w / 2), bv=w * 0.12, gl=0.6, sh=0.35)
    ribs = []
    for k in (-0.66, -0.33, 0.0, 0.33, 0.66):
        ribs.append([(cx + k * w / 2 * r, base - bh * t) for t, r in zip(T[:-1], Rf[:-1])])
    cv.over(darken(col, 0.35), union(*[line(r_, mw(0.006, 0.002)) for r_ in ribs]) * m * 0.55)
    S(cv, rect(cx - w * 0.52, base - h * 0.015, cx + w * 0.52, base + h * 0.02), lighten(col, 0.1), bv=0.003, gl=0.3, sh=0.25)
    ly = base - bh
    S(cv, rect(cx - w * 0.07, ly - h * 0.12, cx + w * 0.07, ly + h * 0.01), col, bv=0.004, gl=0.3, sh=0.2)
    S(cv, ell(cx, ly - h * 0.12, w * 0.10, w * 0.05) * band(-9, ly - h * 0.12), col, bv=0.003, gl=0.4, sh=0.1)
    S(cv, ell(cx, ly - h * 0.20, w * 0.075, w * 0.075), GOLD, bv=0.004, gl=0.7, sh=0.1)
    thin(cv, union(line([(cx, ly - h * 0.22), (cx, ly - h * 0.36)], mw(0.008, 0.003)), line([(cx - w * 0.07, ly - h * 0.31), (cx + w * 0.07, ly - h * 0.31)], mw(0.008, 0.003))), '#4a4440', sh=0.0)


def cathedral_tower(cv, cx, base, w, h, stone='#a8a49c', rose='#a86a5a'):
    """One of the two towers: a rose-stone shaft, two belfry storeys of arched openings, the bell cap."""
    S(cv, rect(cx - w / 2, base - h * 0.55, cx + w / 2, base), hgrad(lighten(stone, 0.1), darken(stone, 0.2), cx - w / 2, cx + w / 2), bv=0.006, gl=0.2, sh=0.35)
    for (y0, y1, ww) in ((base - h * 0.55, base - h * 0.30, 0.92), (base - h * 0.30 - h * 0.25 * 0.0, base - h * 0.55, 1.0)):
        pass
    b1 = base - h * 0.55
    S(cv, rect(cx - w * 0.46, b1 - h * 0.20, cx + w * 0.46, b1), lighten(stone, 0.05), bv=0.006, gl=0.2, sh=0.3)
    D(cv, union(*[rarch(cx + k * w * 0.22, b1 - h * 0.13, w * 0.15, b1 - h * 0.02) for k in (-1, 1)]), '#2a2420', depth=-1)
    b2 = b1 - h * 0.20
    S(cv, rect(cx - w * 0.38, b2 - h * 0.13, cx + w * 0.38, b2), lighten(stone, 0.08), bv=0.006, gl=0.2, sh=0.3)
    D(cv, union(*[rarch(cx + k * w * 0.16, b2 - h * 0.08, w * 0.11, b2 - h * 0.015) for k in (-1, 1)]), '#2a2420', depth=-1)
    for y in (b1, b2):
        S(cv, rect(cx - w * 0.52, y - h * 0.012, cx + w * 0.52, y + h * 0.008), lighten(stone, 0.15), bv=0.003, gl=0.3, sh=0.2)
    cv.over(rose, rect(cx - w * 0.36, base - h * 0.50, cx + w * 0.36, base - h * 0.08) * 0.35)
    bell_top(cv, cx, b2 - h * 0.13, w * 1.02, h * 0.30, col=stone)


def canal_house(cv, x, base, w, h, col='#8a3a2a', gable='step', trim='#f4f2ec'):
    """A tall narrow Amsterdam merchant house: brick front, white window frames, a step / bell / neck gable with a
    hoisting beam at the top."""
    body = rect(x - w / 2, base - h, x + w / 2, base)
    gh = w * 0.75
    gt = base - h - gh
    if gable == 'step':
        g = union(*[rect(x - w / 2 * (1 - k / 4), base - h - gh * (k + 1) / 4 - 0.002, x + w / 2 * (1 - k / 4), base - h + 0.002) for k in range(4)])
    elif gable == 'bell':
        pts = [(x + w / 2 * (1 - t) ** 0.55 * (0.9 + 0.1 * math.cos(t * 6.28)), base - h - gh * t) for t in np.linspace(0, 1, 14)]
        g = poly(pts + [(2 * x - px, py) for (px, py) in pts[::-1]])
    elif gable == 'neck':
        g = union(rect(x - w * 0.22, gt, x + w * 0.22, base - h + 0.002), poly([(x - w / 2, base - h + 0.002), (x - w * 0.22, base - h - gh * 0.45), (x - w * 0.22, base - h + 0.002)]),
                  poly([(x + w / 2, base - h + 0.002), (x + w * 0.22, base - h - gh * 0.45), (x + w * 0.22, base - h + 0.002)]))
    else:
        g = poly([(x - w / 2, base - h + 0.002), (x, gt), (x + w / 2, base - h + 0.002)])
    m = union(body, g)
    S(cv, m, vgrad(lighten(col, 0.12), darken(col, 0.15), gt, base), bv=0.004, gl=0.2, sh=0.3, ol=0.5)
    if gable in ('bell', 'neck'):
        cv.over(trim, ring(x, gt + gh * 0.1, w * 0.1, w * 0.06, mw(0.008, 0.003)) * 0.0)
        D(cv, rect(x - w * 0.24, gt - 0.004, x + w * 0.24, gt + 0.006), trim)
    rows = max(2, int(h / (w * 0.55)))
    wins = []
    for j in range(rows):
        y0 = base - h + h * (j + 0.18) / rows
        y1 = base - h + h * (j + 0.78) / rows
        for k in (-1, 1) if w > 0.06 else (0,):
            wx = x + k * w * 0.2
            wins.append(rect(wx - w * 0.14, y0, wx + w * 0.14, y1))
    S(cv, union(*wins), trim, bv=0.002, gl=0.3, sh=0.0, ol=0.4)
    D(cv, union(*[inter(wn, shift(wn, 0.0, 0.0)) for wn in wins]) * 0.0, '#2a3440')
    cv.over('#3a4a5a', union(*[ndi_shrink(wn) for wn in wins]) * 0.9)
    thin(cv, line([(x, gt + gh * 0.08), (x + w * 0.16, gt + gh * 0.08)], mw(0.008, 0.003)), '#3a2a1e', sh=0.0)


def ndi_shrink(m, k=0.28):
    """A window mask shrunk towards its own centre (the glass inside a white frame)."""
    ys, xs = np.nonzero(m > 0.5)
    if len(xs) == 0:
        return m
    H = m.shape[0]
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    dx, dy = (x1 - x0) * k / 2, (y1 - y0) * k / 2
    out = np.zeros_like(m)
    out[int(y0 + dy):int(y1 - dy) + 1, int(x0 + dx):int(x1 - dx) + 1] = 1.0
    return out


def elm(cv, x, base, h, col='#4a7a34'):
    """A canal elm: a dark trunk and a tall rounded crown of leaf clumps."""
    rng = np.random.default_rng(int(abs(x) * 1000) + 7)
    thin(cv, union(line([(x, base), (x, base - h * 0.55)], h * 0.05), line([(x, base - h * 0.4), (x - h * 0.12, base - h * 0.62)], h * 0.025),
                   line([(x, base - h * 0.45), (x + h * 0.14, base - h * 0.66)], h * 0.025)), '#3a2e24', sh=0.2)
    for k in range(7):
        a = k / 7.0 * 6.28
        cx_, cy_ = x + math.cos(a) * h * 0.18, base - h * 0.72 + math.sin(a) * h * 0.16
        S(cv, blobm(cx_, cy_, h * 0.16, h * 0.13, rng, 0.25, 8), vgrad(lighten(col, 0.2), darken(col, 0.2), cy_ - h * 0.15, cy_ + h * 0.15), bv=h * 0.03, gl=0.2, sh=0.25, ol=0.4)


def iran_arches(cv, x0, x1, top, base, n, col, hole, spring=0.5):
    """A row of n pointed arches pierced through a wall from top to base."""
    g = (x1 - x0) / n
    sy = top + (base - top) * (1 - spring)
    holes = union(*[parch(x0 + g * (i + 0.5), sy, g * 0.66, base, rise=g * 0.42) for i in range(n)])
    D(cv, holes, hole, depth=-1)
    return holes


def poplar(cv, x, base, h, col='#5a7a3a'):
    S(cv, ell(x, base - h * 0.55, h * 0.10, h * 0.46), vgrad(lighten(col, 0.2), darken(col, 0.2), base - h, base), bv=h * 0.04, gl=0.2, sh=0.3, ol=0.4)
    thin(cv, line([(x, base), (x, base - h * 0.15)], mw(0.01, 0.004)), '#4a3a2a', sh=0.0)


def relief_panel(cv, x, y, s, kind, bg='#d89a4a', fg='#f4f0e6', dark='#3a2418'):
    """One square painted bas-relief of the Abomey palace walls: an animal or a ship on a coloured ground."""
    m = rect(x - s / 2, y - s / 2, x + s / 2, y + s / 2)
    S(cv, m, bg, bv=s * 0.08, gl=0.2, sh=0.0, ol=0.5, depth=-1)
    u = s * 0.36
    if kind == 'lion':
        f = union(ell(x - u * 0.1, y + u * 0.1, u * 0.7, u * 0.32), ell(x + u * 0.62, y - u * 0.18, u * 0.32, u * 0.34),
                  lines([((x + k * u * 0.45, y + u * 0.2), (x + k * u * 0.5, y + u * 0.8)) for k in (-1, -0.5, 0.3, 0.8)], u * 0.18),
                  curve([(x - u * 0.75, y), (x - u * 1.0, y - u * 0.5), (x - u * 0.85, y - u * 0.7)], u * 0.1))
    elif kind == 'shark':
        f = union(ell(x, y, u * 0.9, u * 0.26), poly([(x - u * 0.1, y - u * 0.2), (x + u * 0.1, y - u * 0.75), (x + u * 0.3, y - u * 0.2)]),
                  poly([(x - u * 0.8, y), (x - u * 1.05, y - u * 0.45), (x - u * 1.0, y + u * 0.4)]))
    elif kind == 'ship':
        f = union(poly([(x - u * 0.9, y + u * 0.2), (x + u * 0.9, y + u * 0.2), (x + u * 0.6, y + u * 0.6), (x - u * 0.6, y + u * 0.6)]),
                  rect(x - u * 0.04, y - u * 0.8, x + u * 0.04, y + u * 0.2), poly([(x + u * 0.06, y - u * 0.7), (x + u * 0.6, y + u * 0.1), (x + u * 0.06, y + u * 0.1)]))
    elif kind == 'buffalo':
        f = union(ell(x, y + u * 0.1, u * 0.7, u * 0.35), ell(x + u * 0.7, y, u * 0.25, u * 0.22), lines([((x + k * u * 0.45, y + u * 0.3), (x + k * u * 0.45, y + u * 0.8)) for k in (-1, -0.4, 0.4, 1)], u * 0.16),
                  curve([(x + u * 0.6, y - u * 0.15), (x + u * 0.5, y - u * 0.55), (x + u * 0.75, y - u * 0.65)], u * 0.08))
    else:   # bird
        f = union(ell(x, y, u * 0.35, u * 0.5), ell(x + u * 0.1, y - u * 0.6, u * 0.2, u * 0.2), poly([(x - u * 0.2, y - u * 0.1), (x - u * 0.95, y - u * 0.5), (x - u * 0.3, y + u * 0.3)]),
                  poly([(x + u * 0.25, y - u * 0.65), (x + u * 0.55, y - u * 0.55), (x + u * 0.25, y - u * 0.5)]))
    S(cv, f * m, fg, bv=s * 0.04, gl=0.3, sh=0.25, ol=0.5)
    cv.over(dark, ells([(x + u * 0.68, y - u * 0.24, u * 0.05, u * 0.05)]) * f * (1.0 if kind in ('lion', 'buffalo') else 0.0))


def thatch(cv, x0, x1, eave, h, col='#b8944a'):
    m = poly([(x0 - 0.02, eave + 0.02), (x0 + h * 0.5, eave - h), (x1 - h * 0.5, eave - h), (x1 + 0.02, eave + 0.02)])
    S(cv, m, vgrad(lighten(col, 0.15), darken(col, 0.25), eave - h, eave), bv=0.01, gl=0.15, sh=0.4)
    cv.over(darken(col, 0.35), lines([((x, eave + 0.02), (x + 0.01, eave - h)) for x in np.arange(x0, x1, mw(0.02, 0.008))], mw(0.006, 0.002)) * m * 0.45)
    cv.over('#4a3418', band(eave - 0.004, eave + 0.025) * rect(x0 - 0.02, -1, x1 + 0.02, 2) * 0.35)


def parasol(cv, x, base, h, col='#c83a2a', trim='#f0c030'):
    thin(cv, line([(x, base), (x, base - h)], mw(0.012, 0.004)), '#4a3420', sh=0.1)
    r = h * 0.32
    m = ell(x, base - h, r, r * 0.42) * band(-9, base - h + r * 0.06)
    S(cv, union(m, rect(x - r, base - h, x + r, base - h + r * 0.28)), col, bv=r * 0.08, gl=0.3, sh=0.3)
    cv.over(trim, rect(x - r, base - h + r * 0.16, x + r, base - h + r * 0.26) * 0.9)


def drum(cv, x, base, s, col='#8a5a34'):
    S(cv, poly([(x - s * 0.18, base - s * 0.7), (x + s * 0.18, base - s * 0.7), (x + s * 0.12, base), (x - s * 0.12, base)]), vgrad(lighten(col, 0.15), darken(col, 0.2), base - s * 0.7, base), bv=s * 0.04, gl=0.3, sh=0.3)
    S(cv, ell(x, base - s * 0.7, s * 0.18, s * 0.05), '#e8dcc0', bv=0.003, gl=0.3, sh=0.0)


def samrat(cv, x0, base, L, H, col='#d8a85a', lime='#f4ece0'):
    """The Vrihat Samrat Yantra in side view: a right-angled gnomon whose hypotenuse is a staircase, rising from x0."""
    x1 = x0 + L
    tri = poly([(x0, base), (x1, base - H), (x1, base)])
    S(cv, tri, hgrad(lighten(col, 0.08), darken(col, 0.15), x0, x1), bv=0.01, gl=0.2, sh=0.35)
    n = 16
    st = []
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        st.append(rect(x0 + L * t0, base - H * t1, x0 + L * t1 + 0.002, base - H * t0 + 0.004))
    S(cv, union(*st) * dilate_tri(tri), lime, bv=0.003, gl=0.4, sh=0.0, ol=0.35)
    cv.over(darken(col, 0.3), lines([((x0 + L * (i / n), base - H * (i / n)), (x0 + L * (i / n), base - H * (i / n) + 0.01)) for i in range(1, n)], mw(0.006, 0.002)) * 0.6)
    D(cv, union(*[rarch(x0 + L * t, base - H * t * 0.35, L * 0.06, base) for t in (0.55, 0.75, 0.9)]), '#5a3a22', depth=-1)
    S(cv, rect(x1 - L * 0.04, base - H - 0.03, x1 + L * 0.02, base - H + 0.004), lime, bv=0.003, gl=0.4, sh=0.2)
    return tri


def dilate_tri(m):
    return np.clip(m * 1.0 + blur(m, 0.01) * 2.0, 0, 1)


def quadrant(cv, cx, top, r, w, col='#d8a85a', scale='#f8f4ec'):
    """A graduated quadrant: a curved masonry band (seen face-on) with a white marble scale on its face."""
    m = arc(cx, top, r, r, 0, 180, w)
    S(cv, m, vgrad(lighten(col, 0.1), darken(col, 0.2), top, top + r), bv=w * 0.2, gl=0.2, sh=0.35)
    S(cv, arc(cx, top, r, r, 0, 180, w * 0.4), scale, bv=w * 0.06, gl=0.5, sh=0.0, ol=0.35)
    marks = []
    for k in range(37):
        a = math.radians(5 * k)
        marks.append(((cx + math.cos(a) * (r - w * 0.2), top + math.sin(a) * (r - w * 0.2)), (cx + math.cos(a) * (r + w * 0.2), top + math.sin(a) * (r + w * 0.2))))
    cv.over('#5a4a3a', lines(marks, mw(0.006, 0.0015)) * 0.6)


def jai_prakash(cv, cx, cy, rx, ry, col='#d8a85a'):
    """A sunken hemispherical bowl instrument, seen from above at a slant, with its marble grid of arcs."""
    S(cv, ell(cx, cy, rx * 1.08, ry * 1.12), lighten(col, 0.1), bv=0.006, gl=0.3, sh=0.3)
    D(cv, ell(cx, cy, rx, ry), vgrad('#f4ece0', '#a8946a', cy - ry, cy + ry), depth=-1)
    gl = [ring(cx, cy + ry * 0.1 * k, rx * (1 - 0.25 * k), ry * (1 - 0.25 * k), mw(0.006, 0.0015)) for k in range(1, 4)]
    cv.over('#7a6a50', union(*gl, lines([((cx, cy - ry), (cx, cy + ry)), ((cx - rx, cy), (cx + rx, cy))], mw(0.006, 0.0015))) * ell(cx, cy, rx, ry) * 0.6)


# ===================================================================================== the wonders
def _nikko_splash(cv):
    pagoda5(cv, -0.10, 0.62, 0.56, 0.16)
    for i, x in enumerate(np.linspace(0.26, 0.44, 5)):
        b = 1.00 - (x - 0.26) * 1.3
        P = figure(cv, x, b, 0.16 - 0.02 * (x - 0.06), d=1, pose='shoulder', coat=('#2a2a30', '#8a2a24', '#2a2a30', '#5a4a2a', '#8a2a24')[i], legs='#2a2420',
                   skin=SKINS[1], hat='helmet', hatc='#2a2a2e')
        thin(cv, line([P['a1'][1], (P['a1'][1][0] + 0.03, P['a1'][1][1] - 0.16)], mw(0.008, 0.003)), '#5a3a22', sh=0.0)


@wonder('renaissance', 'forest', tod='day', horizon=0.48, ground='#4a6a3a', people='none', clouds=0.2, splash=_nikko_splash)
def hz_nikko_toshogu(cv):
    cv.over(vgrad('#8ab4c8', '#d8e4e0', 0.0, 0.5), band(-1, 0.5))
    rng = cv.rng
    xs = [0.04, 0.96, 0.14, 0.86] if ICON else list(np.linspace(XL + 0.02, XR - 0.02, 14))
    for x in xs:
        if not ICON and 0.18 < x < 0.82:
            continue
        cedar(cv, x, 0.80 if ICON else 0.70, (0.95 if ICON else 0.80) + 0.1 * rng.random())
    if not ICON:
        for x in np.linspace(0.20, 0.80, 5):
            cedar(cv, x, 0.42, 0.40, col='#2a4a32')
    if ICON:
        cv.over(vgrad('#8a8a84', '#5a5a54', 0.88, 1.0), band(0.88, 1.02))
        yomeimon(cv, 0.50, 0.92, 0.94)
    else:
        steps = poly([(-0.10, 1.02), (0.30, 0.68), (0.70, 0.68), (1.10, 1.02)])
        S(cv, steps, vgrad('#a8a49a', '#6a6a64', 0.68, 1.0), bv=0.006, gl=0.2, sh=0.3)
        cv.over('#4a4a44', lines([((0.30 - 0.40 * t, 0.68 + 0.34 * t), (0.70 + 0.40 * t, 0.68 + 0.34 * t)) for t in np.linspace(0.04, 1.0, 16) ** 1.3], 0.003) * steps * 0.7)
        for x in (0.27, 0.73):
            S(cv, union(rect(x - 0.015, 0.56, x + 0.015, 0.70), poly([(x - 0.035, 0.58), (x, 0.55), (x + 0.035, 0.58)])), '#a8a49a', bv=0.004, gl=0.2, sh=0.3)   # stone lanterns
        yomeimon(cv, 0.50, 0.70, 0.86)


def _cathedral_splash(cv):
    for (x0, x1, c) in ((-0.22, -0.14, '#c84a3a'), (-0.12, -0.04, '#2a7ab8'), (0.00, 0.08, '#e8a030'), (0.86, 0.94, '#3a9a5a')):
        awning(cv, x0, x1, 0.80, c, drop=0.06)
        S(cv, rect(x0 + 0.005, 0.86, x1 - 0.005, 0.90), '#8a5a34', bv=0.003, sh=0.3)
    D(cv, rect(0.90, 0.86, XR, 1.02), '#6a5e50', depth=-1)                 # the excavated older temple
    for i in range(4):
        y = 0.88 + 0.03 * i
        S(cv, rect(0.96 + 0.025 * i, y, 1.22 - 0.025 * i, y + 0.028), '#a89a88', bv=0.004, gl=0.1, sh=0.3)
    S(cv, rect(0.90, 0.85, XR, 0.865), '#4a4a4a', bv=0.002, sh=0.2)
    crowd(cv, -0.20, 0.30, 0.96, 0.10, coats=('#c84a3a', '#2a4a7a', '#e8c040', '#f4f0e6', '#3a8a5a'), hats=('hair', 'hair', 'bonnet', 'hair'), n=9)
    crowd(cv, 0.62, 0.86, 0.98, 0.10, coats=('#e86a3a', '#4a2a6a', '#f4f0e6', '#2a6a8a', '#c8a040'), hats=('hair', 'hair', 'hair', 'bonnet'), n=5)


@wonder('renaissance', 'town', tod='day', horizon=0.66, ground='#c8bca8', people='none', clouds=0.25, splash=_cathedral_splash)
def hz_mexico_city_cathedral(cv):
    STN = '#a8a49c'
    ROSE = '#b06a5a'
    if not ICON:
        K.mountains(cv, 0.62, '#9aa0b8', n=5, height=0.12, snow=True)
        cv.over(vgrad('#d8d0c0', '#b0a890', 0.66, 1.0), band(0.66, 1.02))
        cv.over('#8a8270', lines([((XL, y), (XR, y)) for y in (0.74, 0.84, 0.95)] + [((x, 0.66), (x + (x - 0.5) * 0.5, 1.02)) for x in np.arange(XL, XR, 0.1)], 0.002) * band(0.66, 1.02) * 0.4)
    base = 0.94 if ICON else 0.80
    s = 0.86 if ICON else 0.78
    cx = 0.50
    if not ICON:                                                          # the Sagrario beside it, in red tezontle
        S(cv, rect(0.95, base - 0.26, 1.24, base), vgrad('#b0584a', '#7a3a30', base - 0.26, base), bv=0.006, gl=0.2, sh=0.3)
        S(cv, ell(1.10, base - 0.26, 0.06, 0.06) * band(-9, base - 0.26), '#c8a868', bv=0.006, gl=0.5, sh=0.3)
        ret = union(rect(1.04, base - 0.30, 1.16, base), poly([(1.04, base - 0.30), (1.10, base - 0.36), (1.16, base - 0.30)]))
        S(cv, ret, '#e4d4b4', bv=0.004, gl=0.3, sh=0.3)
        cv.over('#a08a60', union(lines([((1.05, y), (1.15, y)) for y in np.arange(base - 0.30, base, 0.03)], 0.003), lines([((x, base - 0.30), (x, base - 0.04)) for x in (1.06, 1.08, 1.12, 1.14)], 0.004)) * ret * 0.7)
        D(cv, rarch(1.10, base - 0.08, 0.04, base), '#3a2e28', depth=-1)
    dome_x, dome_y = cx, base - 0.50 * s                                  # the dome over the crossing, behind the front
    S(cv, rect(dome_x - 0.10 * s, dome_y - 0.06 * s, dome_x + 0.10 * s, dome_y + 0.04 * s), STN, bv=0.006, gl=0.2, sh=0.3)
    S(cv, ell(dome_x, dome_y - 0.06 * s, 0.10 * s, 0.10 * s) * band(-9, dome_y - 0.06 * s), rgrad(dome_x - 0.04 * s, dome_y - 0.13 * s, 0.16 * s, '#f0d070', '#a87a2a'), bv=0.02 * s, gl=0.7, sh=0.3)
    cv.over('#8a5a1a', lines([((dome_x + k * 0.02 * s, dome_y - 0.06 * s), (dome_x + k * 0.008 * s, dome_y - 0.155 * s)) for k in (-3, -1.5, 0, 1.5, 3)], mw(0.006, 0.002)) * 0.5)
    S(cv, rect(dome_x - 0.02 * s, dome_y - 0.21 * s, dome_x + 0.02 * s, dome_y - 0.15 * s), STN, bv=0.004, gl=0.3, sh=0.2)
    S(cv, ell(dome_x, dome_y - 0.215 * s, 0.025 * s, 0.02 * s) * band(-9, dome_y - 0.21 * s), STN, bv=0.003, gl=0.4, sh=0.1)
    W = 0.80 * s
    front = rect(cx - W / 2, base - 0.40 * s, cx + W / 2, base)
    S(cv, front, vgrad(lighten(STN, 0.08), darken(STN, 0.15), base - 0.40 * s, base), bv=0.008, gl=0.2, sh=0.35)
    for k in (-1, 0, 1):                                                  # three portals
        px = cx + k * 0.17 * s
        pw = (0.11 if k == 0 else 0.08) * s
        S(cv, rect(px - pw * 0.8, base - (0.36 if k == 0 else 0.28) * s, px + pw * 0.8, base), lighten(STN, 0.12), bv=0.004, gl=0.3, sh=0.25)
        D(cv, rarch(px, base - (0.20 if k == 0 else 0.15) * s, pw, base), '#3a2e28', depth=-1)
        cv.over(ROSE, rect(px - pw * 0.8, base - (0.36 if k == 0 else 0.28) * s, px + pw * 0.8, base - (0.30 if k == 0 else 0.24) * s) * 0.5)
    S(cv, rect(cx - 0.11 * s, base - 0.50 * s, cx + 0.11 * s, base - 0.38 * s), lighten(STN, 0.1), bv=0.004, gl=0.3, sh=0.3)    # the clock storey
    S(cv, ell(cx, base - 0.44 * s, 0.03 * s, 0.03 * s), '#f4f0e6', bv=0.003, gl=0.4, sh=0.1)
    for k in (-1, 0, 1):
        S(cv, ell(cx + k * 0.06 * s, base - 0.53 * s, 0.014 * s, 0.03 * s), '#d8d4cc', bv=0.003, gl=0.3, sh=0.2)
    for k in (-1, 1):
        cathedral_tower(cv, cx + k * 0.40 * s, base, 0.18 * s, (0.66 if ICON else 0.74) * s, stone=STN, rose=ROSE)


def _amsterdam_splash(cv):
    for (x, wl, d) in ((-0.10, 0.86, 1), (1.12, 0.84, -1)):
        S(cv, poly([(x - 0.12, wl - 0.02), (x + 0.12, wl - 0.025), (x + 0.10, wl + 0.02), (x - 0.10, wl + 0.02)]), '#3a3a3a', bv=0.004, gl=0.3, sh=0.2)
        for k in range(3):
            S(cv, ell(x - 0.06 + 0.05 * k, wl - 0.04, 0.02, 0.022), '#8a5a34', bv=0.004, gl=0.3, sh=0.3)
            cv.over('#4a3420', lines([((x - 0.075 + 0.05 * k, wl - 0.05), (x - 0.045 + 0.05 * k, wl - 0.05))], 0.002) * 0.8)
    figure(cv, -0.04, 0.595, 0.10, d=-1, pose='carry', coat='#3a3a4a', legs='#2a2a2e', skin=SKINS[0], hat='hair')
    figure(cv, 1.06, 0.595, 0.10, d=1, pose='hold', coat='#5a3a2a', legs='#2a2a2e', skin=SKINS[0], hat='hair')
    for x in (-0.10, 1.14):
        S(cv, rect(x - 0.012, 0.575, x + 0.012, 0.598), '#8a5a34', bv=0.003, gl=0.3, sh=0.3)


@wonder('renaissance', 'town', tod='day', horizon=0.56, ground='#8a8478', people='none', clouds=0.4, splash=_amsterdam_splash)
def hz_amsterdam_canal_ring(cv):
    cv.over(vgrad('#9ab8d4', '#e4ecf0', 0.0, 0.56), band(-1, 0.56))
    if not ICON:
        church_x = 0.84
        S(cv, rect(church_x - 0.035, 0.10, church_x + 0.035, 0.40), '#6a5a4a', bv=0.006, gl=0.2, sh=0.3)
        S(cv, poly([(church_x - 0.04, 0.10), (church_x, -0.02), (church_x + 0.04, 0.10)]), '#3a4a48', bv=0.006, gl=0.3, sh=0.3)
    cols = ('#8a3a2a', '#5a2a22', '#a8583a', '#6a4a3a', '#7a2e24', '#4a3a34', '#9a4a32')
    gables = ('step', 'bell', 'neck', 'step', 'bell', 'spout', 'neck')
    x = 0.04 if ICON else XL
    k = 0
    qy = 0.52 if ICON else 0.56
    while x < (0.96 if ICON else XR):
        w = (0.17 if ICON else 0.10) * (0.85 + 0.3 * ((k * 37) % 10) / 10)
        h = (0.30 if ICON else 0.26) * (0.9 + 0.25 * ((k * 53) % 10) / 10)
        canal_house(cv, x + w / 2, qy, w, h, col=cols[k % 7], gable=gables[k % 7])
        x += w + 0.004
        k += 1
    quay = band(qy - 0.002, qy + 0.04)
    S(cv, quay, '#8a8478', bv=0.004, gl=0.2, sh=0.3)
    if not ICON:
        for xx in np.arange(XL + 0.06, XR, 0.22):
            if abs(xx - 0.5) > 0.22:
                elm(cv, xx, qy + 0.03, 0.30, col='#5a8a3a')
    wl = qy + 0.06
    cv.over(vgrad('#4a6a5a', '#2a4a3e', wl, 1.0), band(wl, 1.02))
    bx, bw = 0.50, (1.10 if ICON else 0.80)                                # the hump-backed bridge across the canal, nearer to us
    top, foot = (0.58, 0.82) if ICON else (0.60, 0.80)
    span = bw * 0.42
    hump = [(bx - bw / 2, foot), (bx - bw * 0.36, top + 0.07), (bx, top), (bx + bw * 0.36, top + 0.07), (bx + bw / 2, foot)]
    opening = ell(bx, foot, span / 2, (foot - top) * 0.62)
    brg = sub(poly(hump), opening)
    S(cv, brg, vgrad('#8a5a44', '#5a3a2e', top, foot), bv=0.008, gl=0.25, sh=0.35)
    courses(cv, brg, top, foot, 0.016, '#3a2a22', a=0.35)
    S(cv, curve(hump[:1] + hump[1:4] + hump[4:], mw(0.03, 0.01)), '#d8d0c0', bv=0.006, gl=0.4, sh=0.25)
    D(cv, sub(ell(bx, foot, span / 2 + 0.02, (foot - top) * 0.62 + 0.02), opening) * band(-9, foot), '#e8e2d4')
    reflect(cv, foot, a=0.55, tint='#2a4a40', y1=1.0, ripple=1.2)
    if ICON:
        elm(cv, 0.94, 0.62, 0.40, col='#5a8a3a')


def _sio_splash(cv):
    for x in (XL + 0.04, -0.12, 1.12, XR - 0.04):
        poplar(cv, x, 0.58, 0.26)
    for (x, s) in ((0.14, 0.08), (0.40, 0.08), (0.62, 0.075), (0.86, 0.08)):
        figure(cv, x, 0.505, s, d=1 if x < 0.5 else -1, pose='walk', coat='#3a3a5a', robe='#5a3a4a', skin=SKINS[2], hat='hair')
    for (x, s) in ((0.27, 0.06), (0.73, 0.06)):
        figure(cv, x, 0.665, s, d=1, pose='sit', coat='#6a3a2a', robe='#6a3a2a', skin=SKINS[2], hat='hair')


@wonder('renaissance', 'river', tod='dusk', horizon=0.52, ground='#a88a5a', people='none', clouds=0.3, splash=_sio_splash)
def hz_si_o_se_pol(cv):
    cv.over(vgrad('#4a3a7a', '#f0a050', 0.0, 0.52), band(-1, 0.52))
    cv.add('#ffd890', blur(ell(0.78, 0.40, 0.10, 0.06), 0.06) * 0.6)
    if not ICON:
        rng = cv.rng
        for x in np.arange(XL, XR, 0.13):
            h = 0.05 + 0.04 * rng.random()
            S(cv, rect(x, 0.46 - h, x + 0.10, 0.48), '#8a6a5a', bv=0.003, sh=0.2, ol=0.3)
        for (x, r) in ((0.12, 0.05), (0.54, 0.04), (1.08, 0.045)):
            S(cv, ell(x, 0.40, r, r * 1.1) * band(-9, 0.40), '#3a8aa0', bv=0.006, gl=0.5, sh=0.2)
            S(cv, rect(x - r * 0.9, 0.40, x + r * 0.9, 0.46), '#a8846a', bv=0.003, sh=0.2)
        S(cv, rect(0.66, 0.24, 0.68, 0.46), '#a8846a', bv=0.003, sh=0.2)
    cv.over('#7a6a4a', band(0.48, 0.52) * 0.8)
    BR = '#d8a868'
    x0, x1 = (-0.06, 1.06) if ICON else (XL, XR)
    deck, wl = (0.46, 0.74) if ICON else (0.46, 0.70)
    upper = deck + (wl - deck) * 0.42
    S(cv, rect(x0, deck - 0.03, x1, wl), vgrad(lighten(BR, 0.12), darken(BR, 0.12), deck, wl), bv=0.006, gl=0.2, sh=0.3)
    S(cv, rect(x0, deck - 0.035, x1, deck - 0.025), lighten(BR, 0.15), bv=0.003, gl=0.3, sh=0.2)
    g = 0.22 if ICON else 0.13
    n = int((x1 - x0) / g) + 1
    big = union(*[parch(x0 + g * (i + 0.5), upper + (wl - upper) * 0.45, g * 0.56, wl + 0.01, rise=g * 0.36) for i in range(n)])
    small = union(*[parch(x0 + g * (i + 0.25 + 0.5 * j), deck + (upper - deck) * 0.45, g * 0.30, upper - 0.012, rise=g * 0.2) for i in range(n) for j in (0, 1)])
    D(cv, small, '#4a2a22', depth=-1)
    cv.add('#ffc870', small * 0.12)
    D(cv, big, '#3a2a28', depth=-1)
    cv.over('#a87848', band(upper - 0.012, upper - 0.004) * rect(x0, -1, x1, 2) * 0.8)
    water(cv, band(wl, 1.02), '#5a7aa0', '#2a3a6a', wl, 1.0, n=6, a=0.2)
    reflect(cv, wl, a=0.55, tint='#3a3a6a', y1=1.0, ripple=1.4)
    cv.add('#ffb860', blur(rect(0.70, wl + 0.02, 0.86, 1.0), 0.03) * 0.25)


def _abomey_splash(cv):
    for (x, h) in ((XL + 0.04, 0.34), (1.18, 0.36)):
        palm_tree(cv, x, 0.60, h, lean=0.02, col='#4a7a3a')
    cols = ('#c83a2a', '#2a4a8a', '#e8b030', '#3a7a3a')
    for i, x in enumerate((0.10, 0.34, 0.66, 0.90)):
        parasol(cv, x, 0.92, 0.26, col=cols[i], trim='#f4f0e6' if i % 2 else '#f0c030')
    for i, x in enumerate((0.06, 0.14, 0.86, 0.94)):
        figure(cv, x, 0.98, 0.16, d=1 if x < 0.5 else -1, pose='stand', coat='#f4f0e6', robe=('#e8d8b0', '#2a4a8a', '#c83a2a', '#f4f0e6')[i], skin=SKINS[4], hat='hair')
    for (x, d) in ((0.44, 1), (0.56, -1), (-0.08, 1), (1.10, -1)):
        figure(cv, x, 0.98, 0.15, d=d, pose='work', coat='#f4f0e6', legs='#2a4a8a', skin=SKINS[4], hat='hair')
        drum(cv, x + d * 0.05, 0.98, 0.09)


@wonder('renaissance', 'desert', tod='noon', horizon=0.56, ground='#d8b07a', people='none', clouds=0.0, splash=_abomey_splash)
def hz_palaces_of_abomey(cv):
    cv.over(vgrad('#8ab0d0', '#f0e0b8', 0.0, 0.56), band(-1, 0.56))
    yard = band(0.56, 1.02)
    cv.over(vgrad('#e0bc84', '#c8985a', 0.56, 1.0), yard)
    tex(cv, yard, 0.15, 40)
    RED = '#a8442a'
    x0, x1 = (-0.06, 1.06) if ICON else (XL, XR)
    top, base = (0.34, 0.92) if ICON else (0.34, 0.78)
    wall = rect(x0, top, x1, base)
    S(cv, wall, vgrad('#b8523a', '#8a3420', top, base), bv=0.008, gl=0.1, sh=0.3)
    tex(cv, wall, 0.2, 30)
    thatch(cv, x0, x1, top + 0.01, 0.16 if ICON else 0.14)
    kinds_ = ('lion', 'shark', 'ship', 'buffalo', 'bird')
    bgs = ('#e0a84a', '#2a3a7a', '#f2ece0', '#c86a3a', '#3a7a5a')
    s = 0.22 if ICON else 0.13
    rows = (0.52, 0.76) if ICON else (0.48, 0.66)
    xs = np.arange(0.18 if ICON else XL + 0.1, (0.95 if ICON else XR - 0.05), s * 1.35)
    k = 0
    for j, y in enumerate(rows):
        for x in xs:
            relief_panel(cv, x + (s * 0.68 if j % 2 else 0) - (0.0 if ICON else 0), y, s, kinds_[k % 5], bg=bgs[(k * 3) % 5], fg='#f4ece0' if bgs[(k * 3) % 5] != '#f2ece0' else '#a8442a')
            k += 1
    S(cv, rect(x0, base, x1, base + 0.02), darken(RED, 0.2), bv=0.003, sh=0.3)


def _jantar_splash(cv):
    jai_prakash(cv, -0.10, 0.86, 0.13, 0.05)
    jai_prakash(cv, 1.08, 0.88, 0.13, 0.05)
    for (x, d) in ((0.10, 1), (0.92, -1)):
        P = figure(cv, x, 0.96, 0.17, d=d, pose='hold', coat='#f4f0e6', robe='#f4f0e6', skin=SKINS[3], hat='turban', hatc='#c83a2a')
        hx, hy = P['a1'][1]
        thin(cv, line([(hx, hy), (hx, hy + 0.08)], 0.0015), '#4a3a2a', sh=0.0, ol=0.0)
        S(cv, ell(hx, hy + 0.085, 0.006, 0.008), '#8a6a3a', bv=0.002, sh=0.0)


@wonder('renaissance', 'desert', tod='noon', horizon=0.70, ground='#d8b47a', people='none', clouds=0.0, splash=_jantar_splash)
def hz_jantar_mantar(cv):
    cv.over(vgrad('#1e5ab8', '#8ac0ec', 0.0, 0.70), band(-1, 0.70))
    OCH = '#d8a058'
    if not ICON:                                                          # the pink City Palace behind the wall
        S(cv, rect(-0.22, 0.30, 0.10, 0.70), vgrad('#e8a8a0', '#c88078', 0.30, 0.70), bv=0.006, gl=0.2, sh=0.3)
        for y in (0.36, 0.46, 0.56):
            D(cv, union(*[rarch(x, y + 0.025, 0.025, y + 0.06) for x in np.arange(-0.19, 0.09, 0.05)]), '#6a3a3a', depth=-1)
        for x in (-0.16, -0.06, 0.04):
            S(cv, ell(x, 0.30, 0.025, 0.025) * band(-9, 0.30), '#f4ece4', bv=0.003, gl=0.4, sh=0.2)
        S(cv, rect(XL, 0.60, XR, 0.72), '#d89a8a', bv=0.004, gl=0.1, sh=0.3)
    yard = band(0.70, 1.02)
    cv.over(vgrad('#e8c890', '#c8a068', 0.70, 1.0), yard)
    if ICON:
        quadrant(cv, 0.50, 0.30, 0.42, 0.07, col=OCH)
        samrat(cv, 0.10, 0.92, 0.74, 0.74, col=OCH)
        cv.over('#e8c890', band(0.92, 1.02))
        return
    for (cx, r) in ((0.32, 0.32), (0.86, 0.26)):
        quadrant(cv, cx, 0.58, r * 0.9, 0.05, col=OCH)
    samrat(cv, 0.16, 0.90, 0.62, 0.70, col=OCH)
    S(cv, ell(1.06, 0.66, 0.05, 0.08) * 0.0, OCH)
    for (cx, r) in ((1.04, 0.10),):                                       # a Ram Yantra drum, open to the sky
        S(cv, rect(cx - r, 0.62, cx + r, 0.84), vgrad('#e0b070', '#b8844a', 0.62, 0.84), bv=0.006, gl=0.2, sh=0.3)
        D(cv, union(*[rarch(cx + k * r * 0.5, 0.70, r * 0.3, 0.84) for k in (-1, 0, 1)]), '#5a3a22', depth=-1)
        S(cv, rect(cx - 0.01, 0.52, cx + 0.01, 0.62), '#f4ece0', bv=0.003, gl=0.4, sh=0.2)


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_zq', procs=4)
