"""Horizons round 7 "Tapestry", batch TL - the Loom (fibres, cloth, dyes): painter TL.

7 technology emblems (fin(cv, 'azure')), 9 ordinary buildings (bronze before the Industrial era, steel after),
4 World Wonders (fin(cv, 'gold', 'gold')) and 1 National Wonder (fin(cv, 'silver', 'silver')); the five wonders are
icon + splash from ONE scene function each (the icon and the splash take different compositions of the subject).

Render (from this folder):
    python icons_r7_tl.py                                  -> 64 px icons
    $env:PAINT_MODE='splash'; python icons_r7_tl.py <ids>  -> 720 x 480 splashes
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
from icons_r4_qa import body, hd, sline, spoly, ellp, cr, rp, arcpts, steam, drop_m, edge_m
from icons_r2_ev import hmask, vmask, rmask, rim, sag

ICON = (MODE == 'icon')
OW = 0.012 if ICON else 0.0045


# ============================================================== helpers
def mw(i, o):
    """Mode-dependent size: thin things must survive the 6x reduction of an icon."""
    return i if ICON else o


def S(cv, m, col, bv=0.01, gl=0.25, sh=0.3, ol=0.55, ow=None, depth=1.0, grad=0.18):
    cv.shape(m, col, bevel=bv, depth=depth, gloss=gl, shadow=sh, outline=ol, ow=OW if ow is None else ow, grad=grad)


def F(cv, m, col, ol=0.45, ow=None):
    """Flat detail sitting on another shape."""
    cv.shape(m, col, bevel=0, gloss=0, shadow=0, outline=ol, ow=OW * 0.6 if ow is None else ow, grad=0)


def masonry(bw, bh, x0=0.0, y0=0.0, lw=0.004):
    """Mortar-line mask of a running-bond wall (1 on the joints)."""
    ry = (YN - y0) / bh
    row = np.floor(ry)
    fy = ry - row
    fx = ((XN - x0) / bw + (row % 2) * 0.5) % 1.0
    hy = np.clip(1 - np.minimum(fy, 1 - fy) * bh / lw, 0, 1)
    hx = np.clip(1 - np.minimum(fx, 1 - fx) * bw / lw, 0, 1)
    return np.maximum(hx, hy).astype(np.float32)


def parch_pts(cx, ytop, w, h, n=8):
    """Outline of a pointed (equilateral) Gothic arch opening."""
    ys = ytop + 0.866 * w
    pts = [(cx - w / 2, ytop + h), (cx - w / 2, ys)]
    for i in range(1, n + 1):
        a = math.radians(180 + 60 * i / n)
        pts.append((cx + w / 2 + w * math.cos(a), ys + w * math.sin(a)))
    for i in range(1, n + 1):
        a = math.radians(300 + 60 * i / n)
        pts.append((cx - w / 2 + w * math.cos(a), ys + w * math.sin(a)))
    pts.append((cx + w / 2, ytop + h))
    return pts


def rarch_pts(cx, ytop, w, h, n=10):
    """Outline of a round-headed opening."""
    r = w / 2
    pts = [(cx - r, ytop + h), (cx - r, ytop + r)]
    for i in range(1, n):
        a = math.radians(180 + 180 * i / n)
        pts.append((cx + r * math.cos(a), ytop + r + r * math.sin(a)))
    pts += [(cx + r, ytop + r), (cx + r, ytop + h)]
    return pts


def quadpt(P, u, v):
    tl, tr, br, bl = P
    top = (tl[0] + (tr[0] - tl[0]) * u, tl[1] + (tr[1] - tl[1]) * u)
    bot = (bl[0] + (br[0] - bl[0]) * u, bl[1] + (br[1] - bl[1]) * u)
    return (top[0] + (bot[0] - top[0]) * v, top[1] + (bot[1] - top[1]) * v)


def punched_card(cv, P, rows=2, cols=8, col='#e8d49c', hole='#2a1e14', seed=0, shade=0.0, sh=0.25, ol=0.5, bv=None,
                 full=False):
    """A stiff buff Jacquard card on the quad P = [tl, tr, br, bl], with rows of round punched holes."""
    m = poly(P)
    w = math.hypot(P[1][0] - P[0][0], P[1][1] - P[0][1])
    hgt = math.hypot(P[3][0] - P[0][0], P[3][1] - P[0][1])
    S(cv, m, col, bv=bv if bv is not None else min(w, hgt) * 0.12, gl=0.15, sh=sh, ol=ol)
    if shade:
        cv.mul(m, shade)
    rng = np.random.default_rng(seed)
    es = []
    r = min(w / cols * 0.26, hgt / rows * 0.26)
    for i in range(rows):
        for j in range(cols):
            if not full and rng.random() < 0.28:
                continue
            x, y = quadpt(P, 0.07 + 0.86 * (j + 0.5) / cols, 0.12 + 0.76 * (i + 0.5) / rows)
            es.append((x, y, r, r))
    if es:
        cv.over(hole, ells(es) * m)
    return m


def hang_cloth(cv, x0, x1, y0, y1, col, folds=3, wave=0.008, sh=0.35, phase=0.0, ol=0.55, bv=None, fringe=False):
    """A length of cloth hanging from a pole at y0, with soft vertical folds."""
    n = 12
    left = [(x0 + wave * math.sin(t * 5 + phase), y0 + (y1 - y0) * t) for t in np.linspace(0, 1, n)]
    bottom = [(x0 + (x1 - x0) * t, y1 + wave * 1.5 * math.sin(t * 9 + 1 + phase)) for t in np.linspace(0, 1, n)]
    right = [(x1 + wave * math.sin(t * 5 + 2 + phase), y0 + (y1 - y0) * t) for t in np.linspace(1, 0, n)]
    m = poly(left + bottom + right)
    S(cv, m, col, bv=bv if bv is not None else (x1 - x0) * 0.08, gl=0.2, sh=sh, ol=ol)
    f = 0.5 + 0.5 * np.sin((XN - x0) / max(1e-3, x1 - x0) * folds * 2 * math.pi + phase)
    cv.mul(m * (1 - f), 0.28)
    cv.add('#ffffff', m * f ** 6 * 0.18)
    if fringe:
        fr = lines([((x, y1 + wave * 1.5 * math.sin((x - x0) / (x1 - x0) * 9 + 1 + phase)), (x, y1 + 0.025 + wave * 1.5 * math.sin((x - x0) / (x1 - x0) * 9 + 1 + phase)))
                    for x in np.linspace(x0 + 0.005, x1 - 0.005, 9)], mw(0.006, 0.0025))
        cv.over(darken(col, 0.15), fr)
    return m


def vat(cv, cx, ytop, rx, h, liquid, wood='#7a5232', hoop='#3a2a20', ry=None, ol=0.55, sh=0.35, froth=None):
    """A round wooden dye vat: staved body, two hoops, the coloured liquor inside the rim."""
    ry = ry or rx * 0.28
    rb = rx * 0.9
    bodym = union(poly([(cx - rx, ytop), (cx + rx, ytop), (cx + rb, ytop + h), (cx - rb, ytop + h)]), ell(cx, ytop + h, rb, ry * 0.9))
    S(cv, bodym, hgrad(lighten(wood, 0.12), darken(wood, 0.35), cx - rx, cx + rx), bv=rx * 0.2, gl=0.2, sh=sh, ol=ol)
    st = []
    for u in np.linspace(-0.78, 0.78, 7):
        st.append(((cx + rx * u, ytop), (cx + rb * u, ytop + h + ry * 0.9 * math.sqrt(max(0, 1 - u * u)))))
    cv.mul(lines(st, mw(0.006, max(0.0018, rx * 0.02))) * bodym, 0.35)
    for t in (0.22, 0.78):
        y = ytop + h * t
        rxt = rx + (rb - rx) * t
        u = np.clip((XN - cx) / rxt, -1, 1)
        curve = y + ry * np.sqrt(np.clip(1 - u * u, 0, 1))
        hw = max(mw(0.011, 0.004), h * 0.06)
        hm = bodym * np.clip(1 - np.abs(YN - curve) / hw, 0, 1) ** 0.5
        cv.over(hoop, hm)
        cv.add('#ffffff', hm * np.clip(-(YN - curve) / hw, 0, 1) * 0.25)
    top = ell(cx, ytop, rx, ry)
    S(cv, top, darken(wood, 0.45), bv=0, gl=0, sh=0, ol=ol)
    liq = ell(cx, ytop + ry * 0.15, rx * 0.86, ry * 0.68) * top
    cv.over(rgrad(cx - rx * 0.3, ytop - ry * 0.2, rx * 1.2, lighten(liquid, 0.25), darken(liquid, 0.35)), liq)
    if froth:
        cv.over(froth, liq * np.clip((noise(cv.rng, 40, 2) - 0.55) * 4, 0, 1) * 0.7)
    cv.add('#ffffff', ellp(cx - rx * 0.3, ytop - ry * 0.1, rx * 0.3, ry * 0.18, -8) * liq * 0.35)
    rimm = np.clip(top - ell(cx, ytop + ry * 0.06, rx * 0.88, ry * 0.75), 0, 1)
    cv.over(lighten(wood, 0.25), rimm * 0.9)
    return bodym, liq


def weave_tex(period, ang=0.0):
    """0..1 plain-weave texture (over-under checks)."""
    a = math.radians(ang)
    u = (XN * math.cos(a) + YN * math.sin(a)) / period
    v = (-XN * math.sin(a) + YN * math.cos(a)) / period
    cu = 0.5 + 0.5 * np.sin(u * 2 * math.pi)
    cvv = 0.5 + 0.5 * np.sin(v * 2 * math.pi)
    chk = (np.floor(u) + np.floor(v)) % 2
    return np.where(chk > 0, cu, cvv).astype(np.float32)


def dashed(pts, dash, gap):
    """Split a polyline into dash segments (for stitches)."""
    segs, cur, left, on = [], [pts[0]], dash, True
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        L = math.hypot(x1 - x0, y1 - y0)
        t = 0.0
        while L - t > 1e-9:
            step = min(left, L - t)
            t += step
            p = (x0 + (x1 - x0) * t / L, y0 + (y1 - y0) * t / L)
            left -= step
            if on:
                cur.append(p)
            if left <= 1e-9:
                if on:
                    segs.append(cur)
                on = not on
                left = dash if on else gap
                cur = [p]
    if on and len(cur) > 1:
        segs.append(cur)
    return segs


def stand(cv, x, base, s, d=1, cloth='#6a4a8a', skin='#d8a07a', legc='#4a3a2c', shoe='#2a1c14', ra=None, robe=None,
          robec=None, sh=0.3, sleeve=0.5, **hk):
    """Standing person. ra = relative arm joints ((du, dv) pairs in units of s, du toward d, dv up from base) for
    (back, front) arms; robe = 'gown' for a long gown over the legs."""
    hip = (x, base - s * 0.47)
    neck = (x + d * s * 0.01, base - s * 0.83)
    head = (x + d * s * 0.02, base - s * 0.92)
    legs = ([(x - d * s * 0.03, base - s * 0.24), (x - d * s * 0.05, base - s * 0.015)],
            [(x + d * s * 0.03, base - s * 0.24), (x + d * s * 0.06, base - s * 0.015)])
    if ra is None:
        ra = ([(-0.05, 0.62), (-0.04, 0.47)], [(0.05, 0.62), (0.07, 0.47)])
    arms = tuple(None if a is None else [(x + d * u * s, base - v * s) for (u, v) in a] for a in ra)
    if robe == 'gown':
        robe = [(x - s * 0.11, base - s * 0.74), (x + s * 0.11, base - s * 0.74), (x + s * 0.17, base - s * 0.03),
                (x - s * 0.17, base - s * 0.03)]
        robec = robec or cloth
    b = body(cv, neck, hip, s, d, arms=arms, legs=legs, cloth=cloth, skin=skin, legc=legc, shoe=shoe, robe=robe,
             robec=robec, head=head, sh=sh, sleeve=sleeve)
    hk.setdefault('expr', 'calm')
    hd(cv, head[0], head[1], s * 0.08, skin, d=d, **hk)
    return b, head


def spindle_m(x, y0, y1, w):
    """Mask of a tapering spindle shaft from y0 (top) to y1."""
    return blade([(x, y0), (x, (y0 + y1) / 2), (x, y1)], w * 0.5, w * 0.35) if False else \
        poly([(x - w * 0.25, y0), (x + w * 0.25, y0), (x + w * 0.5, y0 + (y1 - y0) * 0.6), (x + w * 0.2, y1),
              (x - w * 0.2, y1), (x - w * 0.5, y0 + (y1 - y0) * 0.6)])


def drop_spindle(cv, x, y0, y1, s, whorl='#b5543a', wood='#7a4a26', thread='#f2e8cf'):
    """Small drop spindle hanging at x from y0 (top) to y1: shaft, a cop of thread, the whorl near the bottom."""
    S(cv, spindle_m(x, y0, y1, s * 0.12), wood, bv=s * 0.03, gl=0.4, sh=0.25, ol=0.5)
    cy0, cy1 = y0 + (y1 - y0) * 0.14, y0 + (y1 - y0) * 0.58
    cop = spoly([(x, cy0), (x + s * 0.17, cy0 + (cy1 - cy0) * 0.35), (x + s * 0.18, cy0 + (cy1 - cy0) * 0.75), (x, cy1),
                 (x - s * 0.18, cy0 + (cy1 - cy0) * 0.75), (x - s * 0.17, cy0 + (cy1 - cy0) * 0.35)], 5)
    S(cv, cop, thread, bv=s * 0.08, gl=0.3, sh=0.15, ol=0.5)
    wy = y0 + (y1 - y0) * 0.74
    wb = union(ell(x, wy + s * 0.06, s * 0.3, s * 0.1), rect(x - s * 0.3, wy, x + s * 0.3, wy + s * 0.06))
    S(cv, wb, darken(whorl, 0.15), bv=s * 0.05, gl=0.3, sh=0.2, ol=0.5)
    S(cv, ell(x, wy, s * 0.3, s * 0.1), lighten(whorl, 0.15), bv=s * 0.04, gl=0.35, sh=0, ol=0.4)


def wool_bale(cv, x0, y0, x1, y1, col='#e6dcc2', cord='#6a5236'):
    m = rrect(x0, y0, x1, y1, (y1 - y0) * 0.35)
    S(cv, m, col, bv=(y1 - y0) * 0.3, gl=0.15, sh=0.35, ol=0.55)
    cv.mul(m * np.clip((noise(cv.rng, 50, 2) - 0.4) * 1.5, 0, 1), 0.12)
    cw = mw(0.008, 0.003)
    cv.over(cord, lines([((x0 + (x1 - x0) * t, y0), (x0 + (x1 - x0) * t + 0.004, y1)) for t in (0.3, 0.7)], cw) * m * 0.9)
    return m


def silk_bolt(cv, x0, y0, x1, y1, col, wrap='#e8e0cc'):
    """A folded bolt of cloth seen side-on (stacked folds)."""
    m = rrect(x0, y0, x1, y1, (y1 - y0) * 0.3)
    S(cv, m, col, bv=(y1 - y0) * 0.25, gl=0.35, sh=0.35, ol=0.55)
    n = 4
    cv.mul(lines([((x0 + 0.004, y0 + (y1 - y0) * k / n), (x1 - 0.004, y0 + (y1 - y0) * k / n)) for k in range(1, n)], mw(0.006, 0.0022)) * m, 0.4)
    return m


def gauge(cv, x, y, r, face='#f2efe6', rimc='#9aa4ae', needle=-35):
    S(cv, ell(x, y, r), rimc, bv=r * 0.3, gl=0.5, sh=0.3, ol=0.55)
    F(cv, ell(x, y, r * 0.75), face, ol=0.3)
    a = math.radians(needle - 90)
    cv.over('#c0201c', line([(x, y), (x + r * 0.6 * math.cos(a), y + r * 0.6 * math.sin(a))], max(r * 0.12, mw(0.006, 0.002))))
    tk = lines([((x + r * 0.6 * math.cos(math.radians(a_)), y + r * 0.6 * math.sin(math.radians(a_))),
                 (x + r * 0.72 * math.cos(math.radians(a_)), y + r * 0.72 * math.sin(math.radians(a_)))) for a_ in range(150, 400, 40)], max(r * 0.06, 0.0015))
    cv.over('#2a2a2a', tk * 0.7)


def cotton_boll(cv, x, y, r, rng=None):
    """An open cotton boll: white lobes in a brown star of bracts."""
    br = star(x, y + r * 0.2, r * 1.25, 5, 0.45, rot=-math.pi / 2 + 0.3)
    S(cv, br, '#6a4a2a', bv=r * 0.2, gl=0.2, sh=0.25, ol=0.5)
    lo = ells([(x - r * 0.45, y + r * 0.05, r * 0.55, r * 0.5), (x + r * 0.45, y + r * 0.05, r * 0.55, r * 0.5),
               (x, y - r * 0.35, r * 0.55, r * 0.5), (x, y + r * 0.35, r * 0.45, r * 0.4)])
    S(cv, lo, '#fbfaf4', bv=r * 0.35, gl=0.2, sh=0.15, ol=0.5)
    return lo


def horse(cv, cx, base, s, d=1, col='#6a4a32', mane='#2a1c14', walk=0.0):
    """Simple draught horse in profile facing d."""
    f = lambda u: cx + d * u * s
    y = lambda v: base - v * s
    lw = s * 0.07
    legs_b = lines([((f(-0.30), y(0.42)), (f(-0.32 - walk), y(0.18)), (f(-0.30 - walk), y(0.02))),
                    ((f(0.22), y(0.42)), (f(0.25 + walk), y(0.2)), (f(0.24 + walk), y(0.02)))], lw)
    S(cv, legs_b, darken(col, 0.25), bv=s * 0.02, gl=0.15, sh=0.25, ol=0.5, ow=0.004)
    bodym = union(ellp(f(-0.02), y(0.52), s * 0.36, s * 0.15, 0), ell(f(-0.30), y(0.5), s * 0.14, s * 0.13), ell(f(0.24), y(0.52), s * 0.13, s * 0.14))
    neck = poly([(f(0.18), y(0.62)), (f(0.30), y(0.88)), (f(0.40), y(0.84)), (f(0.34), y(0.50))])
    head = ellp(f(0.44), y(0.80), s * 0.12, s * 0.055, 35 * d)
    tail = sline([(f(-0.42), y(0.6)), (f(-0.50), y(0.45)), (f(-0.48), y(0.28))], s * 0.05)
    legs_f = lines([((f(-0.24), y(0.42)), (f(-0.22 + walk), y(0.2)), (f(-0.24 + walk), y(0.02))),
                    ((f(0.28), y(0.42)), (f(0.30 - walk), y(0.2)), (f(0.31 - walk), y(0.02)))], lw)
    S(cv, union(bodym, neck, head), col, bv=s * 0.05, gl=0.25, sh=0.3, ol=0.5, ow=0.004)
    S(cv, tail, mane, bv=s * 0.01, gl=0.2, sh=0, ol=0.5, ow=0.004)
    S(cv, legs_f, col, bv=s * 0.02, gl=0.2, sh=0, ol=0.5, ow=0.004)
    S(cv, sline([(f(0.22), y(0.66)), (f(0.31), y(0.88)), (f(0.36), y(0.9))], s * 0.04), mane, bv=0.002, gl=0.2, sh=0, ol=0.4, ow=0.003)
    cv.over('#1a1410', ell(f(0.43), y(0.83), s * 0.012))
    # collar of the harness
    S(cv, ellp(f(0.28), y(0.66), s * 0.05, s * 0.12, -20 * d), '#3a2a1c', bv=0.003, gl=0.3, sh=0, ol=0.5, ow=0.003)


# ============================================================== TECHNOLOGIES (azure, emblems)
def hz_tech_spinning():
    cv = Canvas(70101)
    K.parchment(cv, '#d6bc86')
    sx = 0.60
    # tuft of fleece at the top left
    fl = ells([(0.30, 0.24, 0.11, 0.09), (0.23, 0.18, 0.065, 0.06), (0.36, 0.16, 0.07, 0.055), (0.29, 0.13, 0.06, 0.045),
               (0.40, 0.25, 0.06, 0.055), (0.21, 0.27, 0.05, 0.045)])
    S(cv, fl, '#f8f0de', bv=0.045, gl=0.15, sh=0.35)
    cv.mul(fl * np.clip((noise(cv.rng, 34, 2) - 0.42) * 2.2, 0, 1), 0.2)
    wisp = lines([((0.30 + 0.11 * math.cos(a), 0.20 + 0.10 * math.sin(a)), (0.30 + 0.16 * math.cos(a + 0.15), 0.20 + 0.15 * math.sin(a + 0.15)))
                  for a in np.linspace(3.0, 6.0, 9)], 0.008)
    cv.over('#f8f0de', wisp * 0.8)
    # the drafted strand narrowing into the thread at the hook
    dr = blade(bez((0.39, 0.28), (0.50, 0.28), (sx + 0.005, 0.355)), 0.045, 0.012)
    S(cv, dr, '#f2e8d0', bv=0.012, gl=0.1, sh=0.25, ol=0.5)
    # shaft (dark wood)
    S(cv, spindle_m(sx, 0.34, 0.93, 0.05), '#6e4220', bv=0.012, gl=0.45, sh=0.35)
    # cop of wound thread
    cop = spoly([(sx, 0.42), (sx + 0.075, 0.50), (sx + 0.08, 0.62), (sx, 0.69), (sx - 0.08, 0.62), (sx - 0.075, 0.50)], 6)
    S(cv, cop, '#f4ead2', bv=0.035, gl=0.3, sh=0.3)
    cv.mul(lines([((sx - 0.09, 0.47 + k * 0.035), (sx + 0.09, 0.51 + k * 0.035)) for k in range(6)], 0.006) * cop, 0.22)
    S(cv, line([(sx + 0.004, 0.355), (sx + 0.02, 0.38), (sx - 0.02, 0.40), (sx + 0.03, 0.44)], 0.012), '#f2e8d0', bv=0.003, gl=0.1, sh=0.1, ol=0.45)
    # hook at the top of the shaft
    S(cv, arc(sx + 0.012, 0.345, 0.014, 0.014, 160, 430, 0.009), '#4a2a14', bv=0, gl=0, sh=0, ol=0.4)
    # the clay whorl
    wy = 0.765
    wb = union(ell(sx, wy + 0.035, 0.14, 0.048), rect(sx - 0.14, wy, sx + 0.14, wy + 0.035))
    S(cv, wb, '#9c4128', bv=0.02, gl=0.3, sh=0.4)
    S(cv, ell(sx, wy, 0.14, 0.048), '#cf6c48', bv=0.025, gl=0.35, sh=0, ol=0.45)
    cv.mul(ring(sx, wy, 0.095, 0.032, 0.007), 0.35)
    S(cv, rect(sx - 0.013, wy - 0.07, sx + 0.013, wy + 0.004), '#6e4220', bv=0.006, gl=0.45, sh=0, ol=0.45)
    return fin(cv, 'azure')


def hz_tech_dyeing():
    cv = Canvas(70102)
    K.parchment(cv, '#dcc490')
    # madder-red cloth drying over the back rim (behind the hank)
    vx, vy, vr = 0.5, 0.62, 0.33
    # the vat
    vat(cv, vx, vy, vr, 0.26, '#1d2868', wood='#7a5232', froth='#3a9a8a')
    red = poly([(0.66, vy - 0.03), (0.86, vy + 0.02), (0.84, 0.84), (0.79, 0.86), (0.76, 0.70), (0.68, vy + 0.07)])
    S(cv, red, '#b8302a', bv=0.02, gl=0.25, sh=0.35)
    cv.mul(red * np.clip(0.5 + 0.5 * np.sin((XN - 0.7) * 70), 0, 1), 0.2)
    # the stick and the hank lifted on it
    S(cv, line([(0.12, 0.30), (0.88, 0.17)], 0.035), '#8a5a30', bv=0.012, gl=0.4, sh=0.35)
    hk = spoly([(0.43, 0.24), (0.55, 0.22), (0.58, 0.32), (0.585, 0.44), (0.56, 0.53), (0.50, 0.56), (0.44, 0.53), (0.415, 0.44), (0.42, 0.32)], 6)
    col = vgrad('#1c2a78', '#2f8a5a', 0.24, 0.56)
    S(cv, hk, col, bv=0.03, gl=0.3, sh=0.35)
    cv.mul(hk * np.clip(0.5 + 0.5 * np.sin((XN - 0.43) * 150), 0, 1), 0.3)
    cv.add('#9fd0ff', hk * hmask(0.47, 0.42) * 0.25)
    # stick again in front of the hank's top loop
    S(cv, line([(0.40, 0.235), (0.60, 0.20)], 0.035), '#8a5a30', bv=0.012, gl=0.4, sh=0.2)
    # drops falling back into the vat, with rings
    for (x, y, r) in ((0.47, 0.585, 0.012), (0.535, 0.60, 0.010), (0.50, 0.63, 0.008)):
        S(cv, drop_m(x, y, r, -90), '#2a4a9a', bv=0.006, gl=0.6, sh=0, ol=0.45)
    cv.add('#7fb8ff', ring(0.505, 0.665, 0.05, 0.012, 0.006) * 0.6)
    return fin(cv, 'azure')


def hz_tech_spinning_wheel():
    cv = Canvas(70103)
    K.parchment(cv, '#e0cc98')
    wood, dark = '#c8893a', '#7a4a1e'
    wx, wy, wr = 0.62, 0.40, 0.27
    # bench and legs
    legs = lines([((0.22, 0.73), (0.13, 0.92)), ((0.30, 0.74), (0.34, 0.92)), ((0.80, 0.76), (0.86, 0.92))], 0.03)
    S(cv, legs, dark, bv=0.01, gl=0.3, sh=0.35)
    S(cv, poly([(0.10, 0.68), (0.90, 0.73), (0.90, 0.79), (0.10, 0.75)]), wood, bv=0.018, gl=0.35, sh=0.4)
    # wheel post
    S(cv, poly([(wx - 0.03, 0.74), (wx + 0.03, 0.74), (wx + 0.018, wy), (wx - 0.018, wy)]), dark, bv=0.01, gl=0.35, sh=0.35)
    # spindle head (post + spindle) on the left
    S(cv, poly([(0.205, 0.70), (0.255, 0.70), (0.245, 0.46), (0.215, 0.46)]), dark, bv=0.01, gl=0.35, sh=0.35)
    S(cv, rrect(0.19, 0.43, 0.27, 0.48, 0.015), wood, bv=0.012, gl=0.4, sh=0.3)
    # driving band: pulley -> top and bottom of the wheel rim
    bd = lines([((0.25, 0.445), (wx, wy - wr + 0.005)), ((0.25, 0.465), (wx, wy + wr - 0.005))], 0.009)
    S(cv, bd, '#5a3a1e', bv=0, gl=0, sh=0.15, ol=0.35)
    # the great wheel
    spokes = lines([((wx + 0.03 * math.cos(a), wy + 0.03 * math.sin(a)), (wx + (wr - 0.02) * math.cos(a), wy + (wr - 0.02) * math.sin(a)))
                    for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)], 0.014)
    S(cv, spokes, wood, bv=0.005, gl=0.3, sh=0.3)
    S(cv, ring(wx, wy, wr, wr, 0.038), wood, bv=0.016, gl=0.45, sh=0.35)
    S(cv, ell(wx, wy, 0.045), dark, bv=0.015, gl=0.5, sh=0.2)
    S(cv, ell(wx, wy, 0.016), wood, bv=0.006, gl=0.5, sh=0, ol=0.4)
    # spindle with a cop of thread, the thread running off its tip
    S(cv, line([(0.11, 0.455), (0.27, 0.455)], 0.012), '#5a5048', bv=0.004, gl=0.5, sh=0.2)
    S(cv, ellp(0.165, 0.455, 0.04, 0.026), '#f4ead2', bv=0.012, gl=0.3, sh=0.2)
    S(cv, sline([(0.11, 0.455), (0.10, 0.40), (0.14, 0.31), (0.12, 0.22)], 0.011), '#f4ead2', bv=0.003, gl=0.1, sh=0.15, ol=0.5)
    return fin(cv, 'azure')


def hz_tech_jacquard_loom():
    cv = Canvas(70104)
    K.interior(cv, '#15171f', '#383e52')
    # threads running out below the chain
    for (x0, x1, c) in ((0.44, 0.26, '#c8202c'), (0.48, 0.40, '#e8b030'), (0.52, 0.60, '#c8202c'), (0.56, 0.76, '#e8b030')):
        S(cv, sline([(x0, 0.70), ((x0 + x1) / 2 + 0.02, 0.82), (x1, 0.95)], 0.013), c, bv=0.004, gl=0.5, sh=0.25, ol=0.5)
    # brass cylinder
    cyl = rrect(0.12, 0.15, 0.88, 0.31, 0.03)
    S(cv, cyl, vgrad('#f6dc8e', '#8a5a18', 0.15, 0.31), bv=0.05, gl=0.55, sh=0.4)
    for x in (0.12, 0.88):
        S(cv, ell(x, 0.23, 0.03, 0.08), '#a87428', bv=0.012, gl=0.5, sh=0, ol=0.5)
        S(cv, ell(x, 0.23, 0.012, 0.03), '#4a3010', bv=0.004, gl=0.3, sh=0, ol=0.3)
    # the card over the cylinder
    top = [(0.25, 0.16), (0.75, 0.16), (0.75, 0.30), (0.25, 0.30)]
    punched_card(cv, top, rows=2, cols=7, seed=1, sh=0, bv=0.03)
    cv.mul(rect(0.25, 0.16, 0.75, 0.30) * np.clip(np.abs(YN - 0.21) / 0.1, 0, 1), 0.35)
    # the folding chain of cards hanging from it
    ys = [0.30, 0.40, 0.505, 0.605, 0.70]
    for i in range(4):
        y0, y1 = ys[i], ys[i + 1]
        a, b = (0.25, 0.22) if i % 2 == 0 else (0.22, 0.25)
        P = [(0.5 - a, y0), (0.5 + a, y0), (0.5 + b, y1), (0.5 - b, y1)]
        punched_card(cv, P, rows=2, cols=7, seed=10 + i, shade=0.0 if i % 2 == 0 else 0.22, sh=0.3, bv=0.022)
    # lacing ties at the folds
    ties = rects([(0.5 + sx * 0.12 - 0.012, y - 0.008, 0.5 + sx * 0.12 + 0.012, y + 0.008) for y in ys[1:4] for sx in (-1, 1)])
    S(cv, ties, '#7a2020', bv=0.003, gl=0.3, sh=0, ol=0.4)
    return fin(cv, 'azure')


def hz_tech_synthetic_dyes():
    cv = Canvas(70105)
    cv.fill(rgrad(0.5, 0.5, 0.75, '#2a1a30', '#060408'))
    fx, by, br = 0.48, 0.66, 0.24
    cv.add('#b040e0', rmask(fx, by, 0.55) ** 2 * 0.35)
    # silk strip, back half (behind the neck)
    back = blade([(0.43, 0.17), (0.37, 0.22), (0.31, 0.32), (0.28, 0.42)], 0.10, 0.11)
    S(cv, back, '#7a2a98', bv=0.006, gl=0.2, sh=0.3)
    cv.over('#7a2a98', lines([((0.23 + k * 0.016, 0.44), (0.23 + k * 0.016, 0.475)) for k in range(7)], 0.007))
    # flask: neck + bulb
    neck = rect(fx - 0.055, 0.16, fx + 0.055, 0.46)
    fl = union(ell(fx, by, br), neck, ell(fx, 0.16, 0.075, 0.022))
    cv.over('#d8e0f0', fl * 0.12)
    liq = ell(fx, by, br - 0.012) * (YN > 0.55)
    cv.over(rgrad(fx - 0.08, by - 0.08, 0.3, '#e870ff', '#5a0a7a'), liq)
    cv.over('#f0a0ff', ell(fx, 0.555, br * 0.92, 0.022) * liq * 0.8)
    cv.glow(liq, '#c040ff', 0.05, 0.45)
    cv.over('#f6f0ff', np.clip(edge_m(fl, 7) * 1.4, 0, 1) * 0.85)
    cv.add('#ffffff', ellp(fx - 0.12, by - 0.08, 0.035, 0.07, 30, soft=1.5) * 0.7)
    cv.add('#ffffff', rect(fx - 0.04, 0.2, fx - 0.025, 0.44) * 0.35)
    S(cv, ring(fx, 0.16, 0.07, 0.02, 0.016), '#e8eef8', bv=0.005, gl=0.6, sh=0, ol=0.4)
    # silk strip, front half: over the lip and hanging down the right
    front = blade([(0.43, 0.165), (0.50, 0.14), (0.57, 0.17), (0.64, 0.26), (0.68, 0.38), (0.69, 0.52), (0.71, 0.64)], 0.10, 0.12)
    S(cv, front, '#b448d8', bv=0.008, gl=0.3, sh=0.4)
    # soft lengthwise folds and a satin sheen
    cv.mul(front * np.clip(np.sin((XN - 0.62) * 70 + YN * 6) * 0.5 + 0.5, 0, 1), 0.25)
    cv.add('#ffd8ff', front * np.clip(np.sin((XN - 0.60) * 70 + YN * 6 + 1.6) - 0.5, 0, 1) * 0.6)
    fr = lines([((0.655 + k * 0.016, 0.655), (0.655 + k * 0.016, 0.70)) for k in range(8)], 0.007)
    cv.over('#b448d8', fr)
    return fin(cv, 'azure')


def hz_tech_synthetic_fibers():
    cv = Canvas(70106)
    cv.fill(vgrad('#3c5672', '#111a26'))
    cx, cy, rx, ry = 0.5, 0.25, 0.27, 0.085
    # filaments from the holes to the gathering point, then one yarn
    gx, gy = 0.5, 0.74
    holes = []
    for k in range(13):
        u = -0.85 + 1.7 * k / 12
        holes.append((cx + rx * 0.8 * u, cy + ry * 0.35 * math.sin(k * 1.7)))
    fil = lines([((hx_, hy_), (hx_ + (gx - hx_) * 0.5, hy_ + (gy - hy_) * 0.55), (gx, gy)) for (hx_, hy_) in holes], 0.008)
    cv.glow(fil, '#8fd0ff', 0.02, 0.6)
    cv.over('#f4f8ff', fil * 0.9)
    yarn = sline([(gx, gy), (0.54, 0.83), (0.64, 0.92)], 0.026)
    S(cv, yarn, '#f4f8ff', bv=0.01, gl=0.8, sh=0.3, ol=0.45)
    cv.glow(yarn, '#8fd0ff', 0.02, 0.5)
    S(cv, ell(gx, gy, 0.022), '#c8d4e0', bv=0.008, gl=0.7, sh=0.2, ol=0.5)
    # steel spinneret seen from below at an angle
    side = union(rect(cx - rx, 0.12, cx + rx, cy), ell(cx, cy, rx, ry))
    S(cv, side, hgrad('#dfe6ee', '#56606c', cx - rx, cx + rx), bv=0.02, gl=0.6, sh=0.4)
    face = ell(cx, cy, rx * 0.97, ry * 0.92)
    cv.over(rgrad(cx - 0.08, cy - 0.02, 0.3, '#c4ccd6', '#6a7480'), face * (YN > cy - ry * 0.2))
    S(cv, rect(cx - rx * 0.6, 0.06, cx + rx * 0.6, 0.13), '#8a96a4', bv=0.012, gl=0.5, sh=0.3)
    cv.over('#1a2028', ells([(hx_, hy_ + 0.012, 0.009, 0.006) for (hx_, hy_) in holes]) * 0.9)
    return fin(cv, 'azure')


def hz_tech_smart_fabrics():
    cv = Canvas(70107)
    cv.fill(vgrad('#5a6a82', '#1c2433'))
    P = [(0.15, 0.20), (0.80, 0.13), (0.87, 0.80), (0.20, 0.87)]
    edge = []
    for i in range(4):
        (ax, ay), (bx, by) = P[i], P[(i + 1) % 4]
        for t in np.linspace(0, 1, 14, endpoint=False):
            w_ = 0.012 * math.sin(t * math.pi * 3 + i)
            L = math.hypot(bx - ax, by - ay)
            edge.append((ax + (bx - ax) * t + (by - ay) / L * w_, ay + (by - ay) * t - (bx - ax) / L * w_))
    cloth = poly(edge)
    S(cv, cloth, '#3a3c44', bv=0.03, gl=0.15, sh=0.5)
    cv.mul(cloth * weave_tex(mw(0.028, 0.012), -6), 0.35)
    cv.add('#ffffff', cloth * agrad('#000000', '#303030', 225)[..., 0] * 0.4)
    # soft drape folds across the cloth
    cv.mul(cloth * np.clip(np.sin((XN * 0.7 + YN) * 9 + 1.0), 0, 1) ** 2, 0.25)
    cv.add('#ffffff', cloth * np.clip(np.sin((XN * 0.7 + YN) * 9 + 2.6) - 0.6, 0, 1) * 0.25)
    # folded-over corner showing the lighter back of the cloth
    ax, ay, bx, by = 0.86, 0.64, 0.70, 0.83
    cross = (bx - ax) * (YN - ay) - (by - ay) * (XN - ax)
    beyond = np.clip(-cross / 0.002, 0, 1) * np.clip(blur(cloth, 0.004) * 1.5, 0, 1)
    cv.over(vgrad('#5a6a82', '#1c2433'), beyond)
    fc = poly([(ax, ay), (bx, by), (0.70, 0.66)])
    S(cv, fc, '#5a5e68', bv=0.012, gl=0.3, sh=0.45)
    cv.mul(fc * weave_tex(mw(0.028, 0.012), 30), 0.25)
    # the conductive thread, stitched in a circuit pattern, ending in a sensor
    sx, sy = 0.62, 0.62
    paths = [[(0.24, 0.30), (0.42, 0.30), (0.42, 0.50), (0.56, 0.50), (sx - 0.02, sy - 0.05)],
             [(0.26, 0.62), (0.40, 0.62), (sx - 0.06, sy)],
             [(0.70, 0.24), (0.70, 0.42), (sx + 0.02, 0.48), (sx + 0.02, sy - 0.06)],
             [(0.30, 0.78), (0.48, 0.78), (0.48, 0.70), (sx - 0.04, sy + 0.05)]]
    tr = lines(paths, 0.016)
    cv.glow(tr, '#2ab8ff', 0.03, 0.8)
    st = lines([sg for p in paths for sg in dashed(p, 0.03, 0.012)], 0.016)
    cv.over('#bfeaff', st)
    pads = ells([(p[0][0], p[0][1], 0.022, 0.022) for p in paths])
    S(cv, pads, '#c8d0dc', bv=0.008, gl=0.6, sh=0.2, ol=0.5)
    cv.glow(pads, '#2ab8ff', 0.02, 0.6)
    S(cv, ell(sx, sy, 0.065), '#c8d0dc', bv=0.02, gl=0.6, sh=0.35)
    cv.glow(ell(sx, sy, 0.03), '#3ac8ff', 0.05, 1.0)
    cv.over('#e8faff', ell(sx, sy, 0.03))
    return fin(cv, 'azure')


# ============================================================== ORDINARY BUILDINGS
def hz_spinners_workshop():
    cv = Canvas(70111)
    cv.fill(vgrad('#3f7cc4', '#c8e2f4', 0.0, 0.2))
    wall = rect(XMIN - 0.1, 0.15, XMAX + 0.1, 0.72)
    cv.over(vgrad('#deae6c', '#b8844a', 0.15, 0.72), wall)
    cv.mul(masonry(0.11, 0.05, 0.02, 0.17, 0.0035) * wall, 0.22)
    S(cv, rect(XMIN - 0.1, 0.13, XMAX + 0.1, 0.18), '#caa060', bv=0.012, gl=0.2, sh=0.4)
    # dark doorway at the right
    door = poly(rarch_pts(0.80, 0.30, 0.18, 0.43))
    cv.over('#3a2414', door)
    cv.mul(door * vmask(0.73, 0.3), 0.4)
    # sunlit courtyard floor
    cv.over(vgrad('#d8ae74', '#a4783e', 0.72, 1.0), band(0.72, 1.01))
    cv.mul(blur(poly([(0.20, 0.86), (0.66, 0.86), (0.78, 0.92), (0.24, 0.93)]), 0.01), 0.3)
    # basket of fleece (left) and balls of thread (right)
    bk = union(poly([(0.07, 0.80), (0.27, 0.80), (0.24, 0.93), (0.10, 0.93)]), ell(0.17, 0.80, 0.10, 0.025))
    S(cv, bk, '#a8783c', bv=0.012, gl=0.2, sh=0.4)
    cv.mul(bk * np.clip(0.5 + 0.5 * np.sin((XN - 0.07) * 160), 0, 1), 0.25)
    S(cv, ells([(0.13, 0.78, 0.05, 0.04), (0.20, 0.77, 0.055, 0.045), (0.17, 0.74, 0.045, 0.035)]), '#f6eedc', bv=0.02, gl=0.15, sh=0.2)
    for (x, y, r, c) in ((0.80, 0.885, 0.035, '#f2e6c8'), (0.875, 0.895, 0.03, '#c87a3a'), (0.845, 0.845, 0.028, '#e8d8b0')):
        m = ell(x, y, r)
        S(cv, m, c, bv=r * 0.4, gl=0.3, sh=0.35)
        cv.mul(m * np.clip(0.5 + 0.5 * np.sin((XN - x + YN - y) * 260), 0, 1), 0.2)
    # the distaff behind her, fleece on top
    x, base, s = 0.37, 0.87, 0.66
    S(cv, line([(0.31, 0.78), (0.22, 0.22)], 0.018), '#7a4a26', bv=0.005, gl=0.4, sh=0.3)
    fl = ells([(0.22, 0.22, 0.075, 0.085), (0.18, 0.17, 0.05, 0.05), (0.26, 0.16, 0.045, 0.045), (0.21, 0.12, 0.04, 0.035)])
    S(cv, fl, '#f8f0de', bv=0.035, gl=0.15, sh=0.35)
    # low stool
    S(cv, union(rect(0.27, 0.755, 0.45, 0.785), lines([((0.29, 0.78), (0.28, 0.87)), ((0.43, 0.78), (0.44, 0.87))], 0.018)), '#7a4a26', bv=0.008, gl=0.3, sh=0.35)
    # the spinner
    skin, dress = '#c48a62', '#5a3e2c'
    skirt = [(0.27, 0.70), (0.47, 0.68), (0.60, 0.70), (0.63, 0.75), (0.63, 0.86), (0.50, 0.865), (0.48, 0.79), (0.29, 0.79)]
    body(cv, (0.375, 0.505), (0.36, 0.745), s, 1, arms=([(0.33, 0.62), (0.40, 0.60)], [(0.52, 0.56), (0.66, 0.44)]),
         legs=(None, None), cloth=dress, skin=skin, robe=skirt, robec=dress, head=(0.39, 0.44), sleeve=0.6)
    S(cv, ell(0.63, 0.866, 0.035, 0.014), '#3a2416', bv=0.006, gl=0.3, sh=0.2)
    hd(cv, 0.392, 0.44, 0.064, skin, d=1, expr='calm', hair='bun', hairc='#2e1c12', hat='hood', hatc='#e6d6b4', look=(1, 0.3))
    # thread from the fleece to her hand, and down to the spindle
    S(cv, lines([((0.27, 0.24), (0.66, 0.43)), ((0.665, 0.45), (0.672, 0.58))], 0.008), '#f8f0de', bv=0, gl=0, sh=0.15, ol=0.45)
    drop_spindle(cv, 0.672, 0.58, 0.86, 0.30)
    return fin(cv, 'bronze')


def hz_dyehouse():
    cv = Canvas(70112)
    K.sky(cv, 'day', horizon=0.62, clouds=0.25)
    K.hills(cv, 0.52, '#6f8a5a', 0.04)
    # drying frame with three lengths of cloth
    S(cv, union(line([(0.07, 0.15), (0.93, 0.13)], 0.022), lines([((0.09, 0.15), (0.09, 0.62)), ((0.91, 0.13), (0.91, 0.62))], 0.024)),
      '#6a4426', bv=0.008, gl=0.3, sh=0.4)
    for (x0, x1, c, ph, yb) in ((0.13, 0.33, '#25409a', 0.0, 0.52), (0.39, 0.59, '#c0302a', 1.3, 0.50), (0.65, 0.86, '#e8b828', 2.4, 0.48)):
        hang_cloth(cv, x0, x1, 0.15, yb, c, folds=2, wave=0.01, phase=ph)
    # yard
    cv.over(vgrad('#8a6a48', '#5a4430', 0.60, 0.84), band(0.60, 0.86))
    # coloured river below
    riv = band(0.84, 1.01)
    cv.over(vgrad('#3a6a9a', '#1e3c62', 0.84, 1.0), riv)
    cv.over('#3050b0', riv * np.clip((noise(cv.rng, 8, 2) - 0.45) * 3, 0, 1) * 0.6)
    cv.over('#b83a3a', riv * np.clip((noise(cv.rng, 9, 2) - 0.58) * 4, 0, 1) * 0.6)
    cv.add('#ffffff', riv * np.clip(np.sin((YN - 0.84) * 140 + noise(cv.rng, 20, 2) * 6) - 0.8, 0, 1) * 1.5)
    S(cv, band(0.835, 0.855), '#6a5440', bv=0.006, gl=0.2, sh=0.4)
    # three steaming vats
    for (x, y, r, c) in ((0.21, 0.66, 0.12, '#1f3488'), (0.49, 0.69, 0.13, '#b02a26'), (0.77, 0.70, 0.12, '#e0b020')):
        vat(cv, x, y, r, 0.11, c, wood='#7a5232')
        steam(cv, x, y - 0.02, 0.14, n=2, w=0.016, a=0.5, spread=0.05, phase=x * 9)
    # the dyer lifting a hank out of the yellow vat, blue to the elbows
    skin, blue = '#c89068', '#2a3a8a'
    dx_, db, ds = 0.86, 0.80, 0.30
    ra_ = ([(0.02, 0.62), (0.10, 0.80)], [(0.12, 0.66), (0.24, 0.78)])
    stand(cv, dx_, db, ds, -1, cloth='#d8ccb0', skin=skin, legc='#5a4430', shoe=None, ra=ra_, sleeve=0.3, hair='short', hairc='#2a1a10')
    for a_ in ra_:
        pts = [(dx_ - u * ds, db - v * ds) for (u, v) in a_]
        S(cv, sline(pts, ds * 0.075), blue, bv=0.004, gl=0.3, sh=0, ol=0.5, ow=0.006)
        S(cv, ell(pts[-1][0], pts[-1][1], ds * 0.045), blue, bv=0.004, gl=0.3, sh=0, ol=0.5, ow=0.006)
    S(cv, line([(0.86 - 0.24 * 0.30 + 0.03, 0.80 - 0.80 * 0.30), (0.62, 0.52)], 0.012), '#8a5a30', bv=0.003, gl=0.3, sh=0.25, ol=0.5)
    hk = spoly([(0.66, 0.535), (0.70, 0.545), (0.705, 0.60), (0.69, 0.64), (0.67, 0.64), (0.655, 0.60)], 5)
    S(cv, hk, '#e8b828', bv=0.01, gl=0.3, sh=0.3)
    return fin(cv, 'bronze')


def hz_clothiers_house():
    cv = Canvas(70114)
    K.sky(cv, 'day', ground='#8c8070', horizon=0.86, clouds=0.3)
    oak, plaster = '#4e3220', '#efe4cc'
    # roof and chimney
    S(cv, rect(0.53, 0.04, 0.60, 0.22), '#a8503a', bv=0.01, gl=0.25, sh=0.35)
    S(cv, rect(0.52, 0.03, 0.61, 0.06), '#8a3c2c', bv=0.006, gl=0.25, sh=0.2)
    S(cv, poly([(0.05, 0.29), (0.36, 0.035), (0.67, 0.29)]), '#8a4a30', bv=0.02, gl=0.25, sh=0.4)
    # gable, upper storey (jettied) and ground storey
    gab = poly([(0.11, 0.27), (0.36, 0.075), (0.61, 0.27)])
    up = rect(0.08, 0.27, 0.64, 0.50)
    lo = rect(0.12, 0.52, 0.60, 0.86)
    S(cv, lo, plaster, bv=0.006, gl=0.1, sh=0.4)
    cv.mul(blur(rect(0.10, 0.50, 0.62, 0.56), 0.012) * lo, 0.35)
    S(cv, union(up, gab), plaster, bv=0.006, gl=0.1, sh=0.5)
    # close-set oak studs and rails
    studs = rects([(x - 0.008, 0.27, x + 0.008, 0.50) for x in np.arange(0.095, 0.64, 0.045)] +
                  [(x - 0.008, 0.52, x + 0.008, 0.86) for x in np.arange(0.13, 0.60, 0.045)] +
                  [(x - 0.007, 0.12, x + 0.007, 0.27) for x in np.arange(0.185, 0.56, 0.045)])
    cv.over(oak, studs * union(up, gab, lo))
    rails = rects([(0.07, 0.255, 0.65, 0.28), (0.06, 0.49, 0.66, 0.515), (0.11, 0.84, 0.61, 0.865), (0.11, 0.66, 0.61, 0.675)])
    S(cv, rails, oak, bv=0.005, gl=0.25, sh=0.3, ol=0.5)
    S(cv, union(line([(0.07, 0.29), (0.36, 0.06)], 0.022), line([(0.36, 0.06), (0.65, 0.29)], 0.022)), oak, bv=0.006, gl=0.3, sh=0.3)
    # leaded oriel window upstairs, window and door below
    win = rect(0.20, 0.31, 0.47, 0.45)
    S(cv, win, '#2a3a4c', bv=0.006, gl=0.5, sh=0.3, depth=-1)
    cv.add('#cfe2f0', win * vmask(0.45, 0.31) * 0.35)
    cv.over('#8a9aa8', win * np.clip(np.maximum(np.cos((XN + YN) * 120), np.cos((XN - YN) * 120)) - 0.85, 0, 1) * 4)
    S(cv, rects([(0.2, 0.37, 0.47, 0.385), (0.33, 0.31, 0.345, 0.45)]), oak, bv=0.003, gl=0.2, sh=0, ol=0.4)
    w2 = rect(0.17, 0.58, 0.32, 0.65)
    S(cv, w2, '#2a3a4c', bv=0.005, gl=0.5, sh=0.2, depth=-1)
    cv.add('#cfe2f0', w2 * vmask(0.65, 0.58) * 0.3)
    door = poly(rarch_pts(0.465, 0.62, 0.11, 0.24))
    S(cv, door, '#3a2416', bv=0.008, gl=0.3, sh=0.2, depth=-1)
    # cart with wool bales and a bolt of red cloth
    S(cv, line([(0.86, 0.72), (1.1, 0.74)], 0.02), '#6a4426', bv=0.005, gl=0.3, sh=0.3)
    S(cv, rect(0.60, 0.67, 0.93, 0.735), '#7a5030', bv=0.01, gl=0.3, sh=0.4)
    wool_bale(cv, 0.62, 0.55, 0.77, 0.675)
    wool_bale(cv, 0.765, 0.56, 0.915, 0.675, col='#ddd2b6')
    silk_bolt(cv, 0.66, 0.485, 0.86, 0.56, '#b42a2a')
    wx_, wy_, wr = 0.77, 0.80, 0.075
    sp = lines([((wx_ + 0.012 * math.cos(a), wy_ + 0.012 * math.sin(a)), (wx_ + wr * math.cos(a), wy_ + wr * math.sin(a))) for a in np.linspace(0, math.pi, 4, endpoint=False) for a in (a, a + math.pi)], 0.012)
    S(cv, sp, '#6a4426', bv=0.004, gl=0.3, sh=0.3)
    S(cv, ring(wx_, wy_, wr, wr, 0.02), '#5a3a20', bv=0.008, gl=0.4, sh=0.35)
    S(cv, ell(wx_, wy_, 0.018), '#3a2a1a', bv=0.006, gl=0.4, sh=0)
    # the clothier in a fur-trimmed gown, counting coins
    b, (hx_, hy_) = stand(cv, 0.42, 0.93, 0.36, 1, cloth='#2a3a7a', skin='#e0b090', legc='#2a2a3a', shoe='#1a1410', robe='gown',
                          ra=([(-0.04, 0.62), (0.02, 0.50)], [(0.10, 0.62), (0.20, 0.60)]), hair='short', hairc='#6a4a2a', hat='hood', hatc='#6a1c22')
    S(cv, rect(0.42 - 0.36 * 0.17, 0.93 - 0.36 * 0.09, 0.42 + 0.36 * 0.17, 0.93 - 0.36 * 0.03), '#8a6a48', bv=0.006, gl=0.1, sh=0, ol=0.45)
    S(cv, ellp(0.42 + 0.005, 0.93 - 0.36 * 0.76, 0.36 * 0.12, 0.36 * 0.05), '#8a6a48', bv=0.006, gl=0.1, sh=0, ol=0.45)
    S(cv, ells([(0.42 + 0.36 * 0.22, 0.93 - 0.36 * 0.64, 0.012, 0.012), (0.42 + 0.36 * 0.27, 0.93 - 0.36 * 0.67, 0.011, 0.011)]), '#f2c840', bv=0.005, gl=0.7, sh=0.1, ol=0.45)
    return fin(cv, 'bronze')


def hz_fulling_mill():
    cv = Canvas(70115)
    K.sky(cv, 'day', horizon=0.60, clouds=0.3)
    K.hills(cv, 0.44, '#7a9a5e', 0.05)
    K.hills(cv, 0.56, '#5a7f44', 0.04)
    cv.over(vgrad('#6a8a4a', '#4a6a34', 0.6, 0.86), band(0.62, 0.86))
    # stream
    riv = band(0.82, 1.01)
    cv.over(vgrad('#4a86b0', '#244a70', 0.82, 1.0), riv)
    cv.add('#ffffff', riv * np.clip((noise(cv.rng, 22, 2) - 0.55) * 3, 0, 1) * 0.6)
    # mill: stone walls and roof
    wall = rect(0.08, 0.36, 0.58, 0.84)
    S(cv, wall, vgrad('#b4b0a4', '#7a766c', 0.36, 0.84), bv=0.01, gl=0.15, sh=0.45)
    cv.mul(masonry(0.07, 0.045, 0.08, 0.36, 0.004) * wall, 0.3)
    S(cv, poly([(0.04, 0.38), (0.62, 0.38), (0.53, 0.18), (0.13, 0.18)]), '#6a5038', bv=0.02, gl=0.2, sh=0.4)
    cv.mul(lines([((x, 0.19), (x - 0.02, 0.37)) for x in np.arange(0.16, 0.56, 0.04)], 0.005) * poly([(0.04, 0.38), (0.62, 0.38), (0.53, 0.18), (0.13, 0.18)]), 0.25)
    # the open side: dark workroom
    op = rect(0.13, 0.46, 0.53, 0.80)
    cv.over('#2a1c12', op)
    cv.add('#ffb860', op * rmask(0.30, 0.60, 0.40) ** 1.2 * 0.6)
    S(cv, rect(0.11, 0.43, 0.55, 0.47), '#6a4a2c', bv=0.008, gl=0.3, sh=0.4)
    # trough with the wet cloth
    S(cv, rect(0.15, 0.70, 0.47, 0.785), '#6a4428', bv=0.01, gl=0.3, sh=0.3)
    S(cv, ells([(0.23, 0.70, 0.085, 0.028), (0.37, 0.705, 0.085, 0.025)]), '#4a6aa8', bv=0.012, gl=0.45, sh=0.2)
    # two fulling stocks: beams from a pivot, heavy notched heads pounding the cloth
    pv = (0.50, 0.49)
    for (hx_, hy_, ang) in ((0.38, 0.585, 30), (0.24, 0.655, 16)):
        S(cv, line([pv, (hx_ + 0.03, hy_ - 0.01)], 0.03), '#c08a50', bv=0.01, gl=0.35, sh=0.35)
        hm = rot(poly([(hx_ - 0.075, hy_ - 0.045), (hx_ + 0.06, hy_ - 0.045), (hx_ + 0.06, hy_ + 0.045), (hx_ - 0.02, hy_ + 0.045),
                       (hx_ - 0.035, hy_ + 0.02), (hx_ - 0.05, hy_ + 0.045), (hx_ - 0.075, hy_ + 0.045)]), ang, hx_, hy_)
        S(cv, hm, '#d09a5a', bv=0.014, gl=0.35, sh=0.45)
    S(cv, ell(pv[0], pv[1], 0.02), '#4a3220', bv=0.006, gl=0.5, sh=0.2)
    # camshaft end with its cams
    S(cv, union(ell(0.49, 0.67, 0.035), rot(rrect(0.49 - 0.055, 0.665, 0.49 + 0.055, 0.675, 0.004), 30, 0.49, 0.67)), '#6a4426', bv=0.008, gl=0.4, sh=0.3)
    # waterwheel with flume
    wx_, wy_, wr = 0.73, 0.64, 0.19
    sp = lines([((wx_, wy_), (wx_ + wr * math.cos(a), wy_ + wr * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)], 0.016)
    S(cv, sp, '#7a5030', bv=0.005, gl=0.3, sh=0.3)
    S(cv, ring(wx_, wy_, wr, wr, 0.03), '#6a4426', bv=0.01, gl=0.35, sh=0.4)
    pad = polys([[(wx_ + (wr - 0.01) * math.cos(a) - 0.02 * math.sin(a), wy_ + (wr - 0.01) * math.sin(a) + 0.02 * math.cos(a)),
                  (wx_ + (wr + 0.035) * math.cos(a) - 0.02 * math.sin(a), wy_ + (wr + 0.035) * math.sin(a) + 0.02 * math.cos(a)),
                  (wx_ + (wr + 0.035) * math.cos(a) + 0.02 * math.sin(a), wy_ + (wr + 0.035) * math.sin(a) - 0.02 * math.cos(a)),
                  (wx_ + (wr - 0.01) * math.cos(a) + 0.02 * math.sin(a), wy_ + (wr - 0.01) * math.sin(a) - 0.02 * math.cos(a))]
                 for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)])
    S(cv, pad, '#8a5a34', bv=0.006, gl=0.3, sh=0.2)
    S(cv, ell(wx_, wy_, 0.03), '#4a3220', bv=0.008, gl=0.5, sh=0.2)
    S(cv, poly([(0.70, 0.41), (1.1, 0.38), (1.1, 0.42), (0.70, 0.45)]), '#6a4426', bv=0.008, gl=0.3, sh=0.35)
    fall = poly([(0.69, 0.44), (0.74, 0.44), (0.76, 0.62), (0.70, 0.62)], soft=2)
    cv.over('#e8f4ff', fall * np.clip(0.4 + noise(cv.rng, 40, 2), 0, 1) * 0.7)
    sp_ = ells([(wx_ + (cv.rng.random() - 0.5) * 0.3, 0.83 + cv.rng.random() * 0.04, 0.02 + 0.02 * cv.rng.random(), 0.012) for _ in range(9)], soft=2)
    cv.over('#f4faff', sp_ * 0.85)
    return fin(cv, 'bronze')


def hz_jacquard_weaving_shed():
    cv = Canvas(70117)
    cv.fill(vgrad('#5a4a40', '#2a221c', 0.0, 0.86))
    cv.mul(masonry(0.10, 0.04, 0.0, 0.0, 0.003), 0.25)
    # tall window light at the left
    win = rect(0.03, 0.10, 0.15, 0.62)
    cv.over(vgrad('#e8eef0', '#b0c0c8', 0.1, 0.62), win)
    cv.add('#fff0d0', poly([(0.15, 0.10), (0.15, 0.62), (0.60, 0.95), (0.62, 0.40)], soft=12) * 0.1)
    cv.over('#3a2e24', band(0.86, 1.01))
    wood, dark = '#7a4a28', '#4a2a16'
    # card chain hanging in a loop at the right
    pts_down = [(0.735 + 0.01 * t, 0.20 + 0.50 * t) for t in np.linspace(0, 1, 11)]
    pts_up = [(0.865 - 0.01 * t, 0.70 - 0.50 * t) for t in np.linspace(0, 1, 11)]
    for (px, py) in pts_down + pts_up:
        punched_card(cv, [(px - 0.035, py - 0.02), (px + 0.035, py - 0.02), (px + 0.035, py + 0.02), (px - 0.035, py + 0.02)],
                     rows=1, cols=5, seed=int(py * 100), sh=0.2, bv=0.006, ol=0.45)
    S(cv, union(arc(0.80, 0.70, 0.065, 0.04, 0, 180, 0.04)), '#e8d49c', bv=0.008, gl=0.2, sh=0.2, ol=0.45)
    # loom frame
    S(cv, rects([(0.18, 0.24, 0.23, 0.95), (0.77, 0.24, 0.82, 0.95)]), wood, bv=0.012, gl=0.35, sh=0.45)
    S(cv, rect(0.15, 0.22, 0.85, 0.27), wood, bv=0.012, gl=0.35, sh=0.4)
    # harness cords from the machine down to the warp
    cords = lines([((0.36 + 0.28 * t, 0.24), (0.27 + 0.46 * t, 0.50)) for t in np.linspace(0, 1, 15)], 0.005)
    cv.over('#e8dcc0', cords * 0.75)
    # the Jacquard machine on top: a box of hooks and its card prism
    S(cv, rect(0.32, 0.06, 0.68, 0.24), '#5a3820', bv=0.015, gl=0.35, sh=0.45)
    F(cv, rect(0.35, 0.09, 0.65, 0.21), '#2a1a10', ol=0.3)
    cv.over('#c8b080', rects([(x - 0.004, 0.10, x + 0.004, 0.20) for x in np.arange(0.37, 0.64, 0.025)]) * 0.8)
    S(cv, rect(0.68, 0.12, 0.76, 0.20), '#c89a40', bv=0.012, gl=0.6, sh=0.3)
    # silk on the loom: the woven red and gold pattern from the fell down to the cloth beam
    cl = rect(0.25, 0.50, 0.75, 0.76)
    S(cv, cl, vgrad('#c4202c', '#8a1420', 0.5, 0.76), bv=0.006, gl=0.35, sh=0.3)
    u, v = (XN - 0.5) / 0.08, (YN - 0.50) / 0.065
    dia = np.clip(1 - (np.abs(u - np.round(u)) + np.abs(v - np.round(v))) / 0.35, 0, 1)
    cv.over('#f0c040', cl * np.clip(dia * 3, 0, 1) * 0.95)
    S(cv, rect(0.22, 0.48, 0.78, 0.515), '#6a4426', bv=0.006, gl=0.3, sh=0.25)
    S(cv, rrect(0.17, 0.74, 0.83, 0.80, 0.03), '#5a3820', bv=0.02, gl=0.4, sh=0.4)
    return fin(cv, 'steel')


def hz_pattern_card_studio():
    cv = Canvas(70118)
    cv.fill(vgrad('#6a4428', '#3a2414'))
    cv.mul(np.clip(0.5 + 0.5 * np.sin(YN * 90 + noise(cv.rng, 6, 3) * 8), 0, 1) * 0.15, 1.0)
    # pool of warm lamplight on the table
    cv.add('#ffcf80', rmask(0.70, 0.30, 0.8) ** 2 * 0.35)
    # sheet of point paper with a flower worked square by square
    pap = [(0.09, 0.14), (0.62, 0.10), (0.66, 0.66), (0.12, 0.70)]
    pm = poly(pap)
    S(cv, pm, '#f2ead2', bv=0.008, gl=0.1, sh=0.5)
    G = ["............",
         ".....rr.....",
         "...rrRRrr...",
         "..rRRyyRRr..",
         "..rRyyyyRr..",
         "...rRyyRr...",
         "....rrrr....",
         ".....gg..g..",
         "..gg.gg.gg..",
         "...gggggg...",
         ".....gg.....",
         "............"]
    cols = {'r': '#d04060', 'R': '#a01c3c', 'y': '#f0c030', 'g': '#3a9a4a'}
    n = len(G)
    for key, c in cols.items():
        qs = []
        for i, row in enumerate(G):
            for j, ch in enumerate(row):
                if ch == key:
                    qs.append([quadpt(pap, 0.06 + 0.88 * (j + dj) / n, 0.06 + 0.88 * (i + di) / n) for (dj, di) in ((0, 0), (1, 0), (1, 1), (0, 1))])
        if qs:
            cv.over(c, polys(qs) * 0.95)
    gl_ = []
    for k in range(n + 1):
        gl_.append((quadpt(pap, 0.06 + 0.88 * k / n, 0.06), quadpt(pap, 0.06 + 0.88 * k / n, 0.94)))
        gl_.append((quadpt(pap, 0.06, 0.06 + 0.88 * k / n), quadpt(pap, 0.94, 0.06 + 0.88 * k / n)))
    cv.over('#7a9a8a', lines(gl_, mw(0.004, 0.0015)) * 0.6)
    # stack of punched cards
    for k in range(4):
        dx, dy = k * 0.008, -k * 0.012
        P = [(0.52 + dx, 0.60 + dy), (0.90 + dx, 0.66 + dy), (0.88 + dx, 0.82 + dy), (0.50 + dx, 0.76 + dy)]
        punched_card(cv, P, rows=3, cols=9, seed=30 + k, sh=0.35 if k == 0 else 0.1, bv=0.012)
    # hand punch: a wooden handle with a steel point
    S(cv, line([(0.10, 0.88), (0.30, 0.79)], 0.045), '#b07a40', bv=0.018, gl=0.45, sh=0.45)
    S(cv, line([(0.30, 0.79), (0.40, 0.745)], 0.016), '#c8d0d8', bv=0.006, gl=0.7, sh=0.35)
    S(cv, ring(0.30, 0.79, 0.012, 0.02, 0.01), '#d8a840', bv=0.004, gl=0.6, sh=0, ol=0.4)
    # brass lamp
    S(cv, ell(0.80, 0.42, 0.06, 0.02), '#a07020', bv=0.01, gl=0.5, sh=0.4)
    S(cv, rect(0.79, 0.20, 0.81, 0.42), '#c89a40', bv=0.006, gl=0.6, sh=0.3)
    sh_ = poly([(0.70, 0.24), (0.90, 0.24), (0.86, 0.12), (0.74, 0.12)])
    S(cv, sh_, '#2f6a4a', bv=0.015, gl=0.5, sh=0.35)
    cv.glow(rect(0.71, 0.235, 0.89, 0.25), '#ffd890', 0.04, 0.9)
    return fin(cv, 'steel')


def hz_dyestuffs_laboratory():
    cv = Canvas(70120)
    K.interior(cv, '#1a2230', '#46546a', 0.5, 0.35)
    cv.over(vgrad('#5a3a22', '#3a2414', 0.66, 1.0), band(0.66, 1.01))
    cols = ['#e8208a', '#7a2ad8', '#14b070', '#e8261c', '#f0b818']
    xs = np.linspace(0.24, 0.76, 5)
    # rack base and back posts
    S(cv, rect(0.14, 0.60, 0.86, 0.66), '#7a4a26', bv=0.012, gl=0.3, sh=0.45)
    S(cv, rects([(0.15, 0.30, 0.19, 0.62), (0.81, 0.30, 0.85, 0.62)]), '#6a4020', bv=0.01, gl=0.3, sh=0.35)
    for x, c in zip(xs, cols):
        tube = rrect(x - 0.042, 0.16, x + 0.042, 0.62, 0.042)
        cv.over('#d8e4f0', tube * 0.2)
        liq = tube * (YN > 0.32)
        cv.over(hgrad(lighten(c, 0.2), darken(c, 0.3), x - 0.04, x + 0.04), liq)
        cv.glow(liq, c, 0.03, 0.35)
        cv.over('#f6faff', np.clip(edge_m(tube, 6) * 1.4, 0, 1) * 0.8)
        cv.add('#ffffff', rect(x - 0.028, 0.20, x - 0.016, 0.58) * 0.4)
        S(cv, ring(x, 0.16, 0.045, 0.012, 0.01), '#eef4fa', bv=0.003, gl=0.5, sh=0, ol=0.35)
    S(cv, rect(0.13, 0.38, 0.87, 0.43), '#8a5a30', bv=0.012, gl=0.35, sh=0.4)
    # swatches of dyed silk
    for k, c in enumerate(cols[:4]):
        m = rot(rect(0.10 + k * 0.08, 0.72, 0.24 + k * 0.08, 0.86), 12 - k * 8, 0.17 + k * 0.08, 0.79)
        S(cv, m, c, bv=0.012, gl=0.45, sh=0.4)
    # brass balance
    bx = 0.76
    S(cv, rect(bx - 0.09, 0.86, bx + 0.09, 0.90), '#8a5a2a', bv=0.008, gl=0.3, sh=0.4)
    S(cv, rect(bx - 0.008, 0.70, bx + 0.008, 0.87), '#d8a840', bv=0.005, gl=0.6, sh=0.3)
    S(cv, line([(bx - 0.10, 0.71), (bx + 0.10, 0.70)], 0.012), '#d8a840', bv=0.004, gl=0.6, sh=0.3)
    for px in (bx - 0.10, bx + 0.10):
        cv.over('#c89a40', lines([((px, 0.705), (px - 0.03, 0.78)), ((px, 0.705), (px + 0.03, 0.78))], 0.004))
        S(cv, ell(px, 0.785, 0.04, 0.012), '#e0b048', bv=0.006, gl=0.6, sh=0.25)
    return fin(cv, 'steel')


def hz_polyester_plant():
    cv = Canvas(70124)
    cv.fill(vgrad('#2a3646', '#10161e'))
    # high windows strip with cold light
    cv.over('#5a7a9a', rects([(x, 0.08, x + 0.08, 0.20) for x in (0.06, 0.18, 0.74, 0.86)]))
    cv.add('#6aa0d0', poly([(0.0, 0.2), (0.3, 0.2), (0.5, 0.9), (0.0, 0.9)], soft=14) * 0.12)
    # pipes and gauges
    S(cv, lines([((0.06, 0.30), (0.36, 0.30)), ((0.64, 0.24), (0.94, 0.24)), ((0.86, 0.24), (0.86, 0.60))], 0.03), '#7a8896', bv=0.012, gl=0.5, sh=0.4)
    gauge(cv, 0.16, 0.30, 0.045, needle=-40)
    gauge(cv, 0.86, 0.40, 0.04, needle=30)
    # the melt-spinning column
    col_ = rect(0.40, 0.04, 0.60, 0.34)
    S(cv, col_, hgrad('#dfe6ee', '#4a545e', 0.40, 0.60), bv=0.03, gl=0.6, sh=0.45)
    S(cv, rects([(0.38, 0.12, 0.62, 0.145), (0.38, 0.24, 0.62, 0.265)]), '#8a96a4', bv=0.008, gl=0.6, sh=0.2)
    S(cv, rrect(0.34, 0.33, 0.66, 0.39, 0.02), '#9aa6b4', bv=0.015, gl=0.6, sh=0.35)
    # the curtain of filaments falling to the bobbins
    bx = [0.18, 0.39, 0.61, 0.82]
    fil = []
    for i, b in enumerate(bx):
        for k in range(6):
            x0 = 0.36 + 0.28 * (i * 6 + k) / 23.0
            fil.append(((x0, 0.39), (b + (k - 2.5) * 0.004, 0.70)))
    fm = lines(fil, 0.006)
    cv.glow(fm, '#8fc8ff', 0.02, 0.5)
    cv.over('#f2f8ff', fm * 0.85)
    # winder with spinning bobbins
    S(cv, rect(0.06, 0.80, 0.94, 0.92), '#4a5664', bv=0.015, gl=0.4, sh=0.45)
    for b in bx:
        S(cv, rect(b - 0.012, 0.70, b + 0.012, 0.81), '#9aa6b4', bv=0.004, gl=0.6, sh=0.2)
        bob = rrect(b - 0.07, 0.72, b + 0.07, 0.80, 0.025)
        S(cv, bob, '#f4f6fa', bv=0.02, gl=0.6, sh=0.35)
        cv.mul(bob * np.clip(0.5 + 0.5 * np.sin(XN * 300), 0, 1), 0.1)
    cv.add('#3aa0ff', rects([(0.10, 0.85, 0.16, 0.865)]) * 0.9)
    return fin(cv, 'steel')


def hz_smart_textile_lab():
    cv = Canvas(70125)
    cv.fill(vgrad('#dde4ec', '#9eaabb', 0.0, 0.72))
    cv.over(vgrad('#8a96a6', '#5a6474', 0.72, 1.0), band(0.72, 1.01))
    cv.over('#ffffff', rects([(0.06, 0.06, 0.94, 0.08)]) * 0.6)
    # mannequin on its stand
    mx = 0.38
    S(cv, union(rect(mx - 0.012, 0.62, mx + 0.012, 0.88), poly([(mx - 0.13, 0.92), (mx, 0.87), (mx + 0.13, 0.92), (mx, 0.90)])), '#5a606a', bv=0.006, gl=0.5, sh=0.4)
    S(cv, union(rrect(mx - 0.035, 0.12, mx + 0.035, 0.24, 0.02), ell(mx, 0.12, 0.04, 0.015)), '#ece4d8', bv=0.015, gl=0.3, sh=0.3)
    torso = spoly([(mx - 0.17, 0.25), (mx - 0.05, 0.215), (mx + 0.05, 0.215), (mx + 0.17, 0.25), (mx + 0.16, 0.40), (mx + 0.13, 0.52),
                   (mx + 0.15, 0.64), (mx - 0.15, 0.64), (mx - 0.13, 0.52), (mx - 0.16, 0.40)], 5)
    S(cv, torso, '#ece4d8', bv=0.04, gl=0.3, sh=0.45)
    shirt = spoly([(mx - 0.13, 0.24), (mx - 0.06, 0.23), (mx, 0.29), (mx + 0.06, 0.23), (mx + 0.13, 0.24), (mx + 0.125, 0.36),
                   (mx + 0.13, 0.52), (mx + 0.155, 0.66), (mx - 0.155, 0.66), (mx - 0.13, 0.52), (mx - 0.125, 0.36)], 4)
    S(cv, shirt, '#30333a', bv=0.03, gl=0.25, sh=0.2)
    grid = lines([((mx - 0.16, y), (mx + 0.16, y)) for y in (0.36, 0.46, 0.56)] + [((x, 0.25), (x, 0.66)) for x in (mx - 0.07, mx + 0.07)], 0.009)
    cv.glow(grid * shirt, '#2ab8ff', 0.02, 0.8)
    cv.over('#bfeaff', grid * shirt)
    S(cv, ell(mx + 0.07, 0.36, 0.028), '#c8d0dc', bv=0.01, gl=0.6, sh=0.2)
    cv.glow(ell(mx + 0.07, 0.36, 0.012), '#3ac8ff', 0.03, 1.0)
    # laptop showing the heartbeat
    S(cv, poly([(0.58, 0.81), (0.92, 0.81), (0.95, 0.86), (0.55, 0.86)]), '#7a8290', bv=0.01, gl=0.4, sh=0.45)
    scr = poly([(0.60, 0.55), (0.90, 0.53), (0.91, 0.81), (0.59, 0.81)])
    S(cv, scr, '#3a3e48', bv=0.012, gl=0.4, sh=0.35)
    inner = poly([(0.62, 0.575), (0.885, 0.557), (0.89, 0.785), (0.615, 0.79)])
    cv.over('#0c1a24', inner)
    hb = [(0.625, 0.70), (0.68, 0.70), (0.70, 0.66), (0.72, 0.75), (0.745, 0.61), (0.77, 0.72), (0.79, 0.69), (0.885, 0.69)]
    cv.glow(line(hb, 0.009), '#40ff90', 0.02, 0.7)
    cv.over('#b0ffd0', line(hb, 0.008) * inner)
    return fin(cv, 'steel')


# ============================================================== WONDERS
# ---------------------------------------------------------------- Paracas Mantles (World Wonder)
PAR_PALS = [
    dict(face='#d8904e', skin='#d8904e', mask='#f4cc40', body='#22306a', band='#3f9a52', pink='#e07a96', gold='#e8b040', green='#3f9a52', dark='#14183a', staff='#3f9a52'),
    dict(face='#e07a96', skin='#e8b878', mask='#f4cc40', body='#3f9a52', band='#e8b040', pink='#e8b040', gold='#e8c060', green='#22306a', dark='#14183a', staff='#e8b040'),
    dict(face='#e8c060', skin='#d8904e', mask='#f4cc40', body='#e07a96', band='#22306a', pink='#3f9a52', gold='#e8b040', green='#22306a', dark='#14183a', staff='#22306a'),
]


def paracas_fig(cv, cx, cy, s, flip=1, pal=None, ol=0.6):
    """A stylised embroidered Paracas 'flying' masked figure: frontal head with big eyes and a diadem, tunic, a staff
    in the front hand, a fan raised behind, legs kicked back, a streamer ending in a small head."""
    pal = pal or PAR_PALS[0]
    P = lambda u, v: (cx + flip * u * s, cy + v * s)
    PP = lambda pts: [P(u, v) for (u, v) in pts]
    bv = s * 0.025
    ow = mw(0.008, max(0.0018, s * 0.012))

    def D(m, c):
        cv.shape(m, c, bevel=bv, gloss=0.12, shadow=0, outline=ol, ow=ow, grad=0.08)

    w = s * 0.075
    D(sline(PP([(-0.08, -0.36), (0.14, -0.40), (0.32, -0.30), (0.42, -0.12), (0.40, 0.02)]), w), pal['green'])
    D(ell(*P(0.40, 0.08), s * 0.07), pal['gold'])
    cv.over(pal['dark'], ells([(*P(0.38, 0.07), s * 0.014, s * 0.014), (*P(0.43, 0.07), s * 0.014, s * 0.014)]))
    D(sline(PP([(-0.02, -0.06), (0.08, -0.18), (0.10, -0.30)]), w), pal['face'])
    D(poly(PP([(0.10, -0.28), (0.00, -0.46), (0.10, -0.52), (0.20, -0.46)])), pal['pink'])
    D(sline(PP([(0.12, 0.10), (0.20, 0.34), (0.36, 0.40)]), s * 0.09), pal['gold'])
    D(sline(PP([(0.14, 0.10), (0.30, 0.28), (0.48, 0.22)]), s * 0.09), pal['gold'])
    D(ells([(*P(0.36, 0.40), s * 0.045, s * 0.045), (*P(0.48, 0.22), s * 0.045, s * 0.045)]), pal['pink'])
    tun = poly(PP([(-0.24, -0.14), (-0.02, -0.16), (0.22, 0.04), (0.18, 0.20), (-0.10, 0.10)]))
    D(tun, pal['body'])
    st = np.clip(np.sin(((XN - cx) * flip + (YN - cy)) / s * 22) * 3 - 1.5, 0, 1)
    cv.over(pal['band'], tun * st * 0.95)
    D(sline(PP([(-0.18, -0.06), (-0.30, 0.04), (-0.39, 0.0)]), w), pal['face'])
    D(sline(PP([(-0.46, -0.32), (-0.36, 0.40)]), s * 0.055), pal['staff'])
    D(ell(*P(-0.465, -0.34), s * 0.055), pal['pink'])
    D(ell(*P(-0.39, 0.0), s * 0.045), pal['face'])
    # long hair falling behind the head
    D(spoly(PP([(-0.36, -0.36), (-0.10, -0.38), (-0.03, -0.24), (0.0, -0.08), (-0.07, -0.05), (-0.14, -0.20)]), 4), pal['dark'])
    # forehead ornament: a bar with a bird-shaped plume
    D(poly(PP([(-0.30, -0.40), (-0.24, -0.60), (-0.16, -0.66), (-0.19, -0.52), (-0.16, -0.40)])), pal['pink'])
    # the face
    head = spoly(PP([(-0.40, -0.40), (-0.06, -0.40), (-0.05, -0.18), (-0.14, -0.08), (-0.32, -0.08), (-0.41, -0.18)]), 4)
    D(head, pal['skin'])
    D(poly(PP([(-0.42, -0.45), (-0.04, -0.45), (-0.06, -0.38), (-0.40, -0.38)])), pal['gold'])
    for u in (-0.30, -0.16):
        cv.over('#f8f0e0', ell(*P(u, -0.29), s * 0.05))
        cv.over(pal['dark'], ell(*P(u, -0.29), s * 0.03))
    # the gold mouth mask with curled whiskers spreading beyond the face
    mk = spoly(PP([(-0.23, -0.20), (-0.34, -0.22), (-0.47, -0.30), (-0.52, -0.22), (-0.44, -0.13), (-0.30, -0.11), (-0.23, -0.13),
                   (-0.16, -0.11), (-0.02, -0.13), (0.06, -0.22), (0.01, -0.30), (-0.12, -0.22)]), 3)
    D(mk, pal['mask'])
    cv.over(pal['dark'], ell(*P(-0.23, -0.15), s * 0.03, s * 0.018))


def stitch_tex(cv, m, period, a=0.14):
    """Satin-stitch sheen over embroidered areas."""
    st = 0.5 + 0.5 * np.sin((XN * 0.8 + YN) / period * 2 * math.pi)
    cv.mul(m * st, a)


def step_border(cv, m, col, motif, cell):
    """Fill mask m with a stepped-fret (zigzag) band pattern."""
    cv.over(col, m)
    u = (XN + YN) / cell
    z = np.abs((u % 2) - 1)
    pat = np.clip((np.abs(((XN - YN) / cell) % 1 - 0.5) - z * 0.35) * 8, 0, 1)
    cv.over(motif, m * pat * 0.9)


def hz_paracas_mantles():
    cv = Canvas(70113)
    if ICON:
        cv.fill(vgrad('#9a2420', '#6e1612'))
        cv.mul(np.clip((noise(cv.rng, 60, 2) - 0.5) * 2, 0, 1), 0.12)
        cv.mul(weave_tex(0.012), 0.12)
        brd = sub(rect(0, 0, 1, 1, 0), rrect(0.15, 0.15, 0.85, 0.85, 0.01))
        step_border(cv, brd, '#1e2a5a', '#e8b040', 0.06)
        F(cv, sub(rrect(0.15, 0.15, 0.85, 0.85, 0.01), rrect(0.165, 0.165, 0.835, 0.835, 0.01)), '#3f9a52', ol=0.4)
        paracas_fig(cv, 0.53, 0.58, 0.60, 1, PAR_PALS[0])
        stitch_tex(cv, rrect(0.17, 0.17, 0.83, 0.83, 0.01), 0.012, 0.10)
        return fin(cv, 'gold', 'gold')
    # ---- splash: Tello's team unfolding a mantle at Paracas, dawn
    cv.fill(vgrad('#38487e', '#f4bc88', 0.0, 0.45))
    cv.add('#ffd8a0', rmask(1.12, 0.44, 0.7) ** 2 * 0.6)
    cv.over(vgrad('#5a7090', '#3a5070', 0.42, 0.52), band(0.42, 0.53))
    cv.add('#ffe0c0', band(0.42, 0.53) * np.clip(np.sin(YN * 400 + noise(cv.rng, 30, 2) * 8) - 0.85, 0, 1) * 2)
    head = poly([(0.30, 0.47), (0.52, 0.40), (0.70, 0.35), (0.92, 0.33), (1.10, 0.34), (XMAX + 0.1, 0.36), (XMAX + 0.1, 0.55), (0.30, 0.55)], soft=2)
    cv.over(vgrad('#f0d6a8', '#d8b480', 0.33, 0.52), head)
    cv.mul(head * np.clip((XN - 0.30) / 0.3, 0, 1) * np.clip(1 - (XN - 0.30) / 0.4, 0, 1) * vmask(0.40, 0.52), 0.25)
    sand = poly([(XMIN - 0.1, 0.52), (0.4, 0.50), (XMAX + 0.1, 0.49), (XMAX + 0.1, 1.05), (XMIN - 0.1, 1.05)], soft=2)
    cv.over(vgrad('#ecd0a0', '#c6965e', 0.5, 1.0), sand)
    cv.mul(sand * np.clip(0.5 + 0.5 * np.sin(YN * 160 + noise(cv.rng, 6, 3) * 10), 0, 1) * vmask(0.5, 1.0), 0.12)
    # the bundle (left) and a crate and tools (right)
    if WIDE:
        bm = spoly([(-0.10, 0.50), (-0.02, 0.56), (0.03, 0.70), (0.04, 0.86), (-0.10, 0.90), (-0.24, 0.86), (-0.23, 0.70), (-0.18, 0.56)], 6)
        S(cv, bm, '#cbb487', bv=0.03, gl=0.2, sh=0.45)
        cv.mul(lines([((-0.25, 0.62 + k * 0.06), (0.05, 0.60 + k * 0.06 + 0.02)) for k in range(5)], 0.006) * bm, 0.35)
        cv.over('#9a6a3a', bm * np.clip((noise(cv.rng, 20, 2) - 0.5) * 3, 0, 1) * 0.4)
        S(cv, ell(-0.10, 0.47, 0.05, 0.045), '#b49a6a', bv=0.015, gl=0.2, sh=0.3)
        S(cv, rect(1.02, 0.74, 1.18, 0.86), '#9a7a50', bv=0.01, gl=0.25, sh=0.45)
        cv.mul(lines([((1.02, 0.78), (1.18, 0.78)), ((1.02, 0.82), (1.18, 0.82))], 0.003) * rect(1.02, 0.74, 1.18, 0.86), 0.4)
        S(cv, line([(1.20, 0.88), (1.08, 0.62)], 0.008), '#6a4a2a', bv=0.003, gl=0.3, sh=0.3)
        S(cv, poly([(1.06, 0.62), (1.12, 0.60), (1.09, 0.66)]), '#8a8a8a', bv=0.004, gl=0.5, sh=0.2)
    # the mantle held up, its lower part lying on the sand
    S(cv, poly([(0.20, 0.73), (0.80, 0.73), (0.87, 0.84), (0.13, 0.84)]), '#8e1f1c', bv=0.01, gl=0.15, sh=0.4)
    cv.mul(poly([(0.20, 0.73), (0.80, 0.73), (0.87, 0.84), (0.13, 0.84)]) * vmask(0.73, 0.84), 0.2)
    top = sag(0.20, 0.28, 0.80, 0.28, 0.02, 20)
    mm = poly(top + [(0.81, 0.74), (0.19, 0.74)])
    S(cv, mm, '#962220', bv=0.01, gl=0.12, sh=0.5)
    cv.mul(mm * weave_tex(0.006), 0.1)
    inner = poly([(x, y + 0.035) for (x, y) in sag(0.235, 0.28, 0.765, 0.28, 0.02, 20)] + [(0.765, 0.705), (0.235, 0.705)])
    step_border(cv, sub(mm, inner), '#1e2a5a', '#e8b040', 0.03)
    k = 0
    for r_, y in enumerate((0.40, 0.53, 0.65)):
        for c_, x in enumerate((0.31, 0.43, 0.56, 0.69)):
            paracas_fig(cv, x, y, 0.105, 1 if (r_ + c_) % 2 == 0 else -1, PAR_PALS[k % 3], ol=0.5)
            k += 1
    f = 0.5 + 0.5 * np.sin((XN - 0.2) / 0.6 * 5 * 2 * math.pi)
    cv.mul(mm * (1 - f), 0.12)
    # two archaeologists of the 1920s holding the top corners
    stand(cv, 0.12, 0.93, 0.56, 1, cloth='#c8b68c', skin='#a8724a', legc='#7a6a4c', shoe='#3a2a1c',
          ra=([(-0.02, 0.66), (0.06, 0.55)], [(0.08, 0.98), (0.14, 1.16)]), sleeve=0.7, hat='hardhat', hatc='#e4d8b4', hair='short', hairc='#1a1410', expr='happy')
    stand(cv, 0.88, 0.93, 0.56, -1, cloth='#d4c49a', skin='#d8a47a', legc='#6a5a40', shoe='#3a2a1c',
          ra=([(-0.02, 0.66), (0.06, 0.55)], [(0.08, 0.98), (0.14, 1.16)]), sleeve=0.7, hat='hardhat', hatc='#ece2c2', hair='short', hairc='#4a3020', expr='awe')
    return fin(cv, 'gold', 'gold')


# ---------------------------------------------------------------- Ypres Cloth Hall (World Wonder)
def cloth_hall(cv, cx, base, sc, x0, x1, ends=(), stone='#cfba8a', slate='#4c5c74', banners=False):
    """The Ypres Lakenhalle: long two-storey Gothic front with a steep slate roof and the square central belfry with four
    corner turrets and a tall pyramid roof. sc = belfry height (base to the tip of its finial)."""
    fh = 0.30 * sc
    ft = base - fh
    rh = 0.17 * sc
    lw = mw(0.010, 0.0035)
    # roof of the long hall
    roof = poly([(x0, ft + 0.004), (x1, ft + 0.004), (x1, ft - rh), (x0, ft - rh)])
    S(cv, roof, vgrad('#6a7a94', darken(slate, 0.2), ft - rh, ft), bv=0.006, gl=0.2, sh=0.3)
    cv.mul(roof * np.clip(np.sin((XN - x0) / (0.012 * sc) * math.pi) - 0.6, 0, 1), 0.3)
    step = 0.11 * sc
    for x in np.arange(x0 + step * 0.5, x1, step):
        if abs(x - cx) < 0.16 * sc:
            continue
        dm = poly([(x - 0.022 * sc, ft - rh * 0.25), (x + 0.022 * sc, ft - rh * 0.25), (x, ft - rh * 0.62)])
        S(cv, dm, lighten(slate, 0.1), bv=0.004, gl=0.2, sh=0.25, ol=0.5)
        cv.over('#2a2a30', poly([(x - 0.008 * sc, ft - rh * 0.27), (x + 0.008 * sc, ft - rh * 0.27), (x, ft - rh * 0.45)]))
    # the front: two storeys of pointed openings
    fr = rect(x0, ft, x1, base)
    S(cv, fr, vgrad(lighten(stone, 0.12), darken(stone, 0.12), ft, base), bv=0.004, gl=0.1, sh=0.3)
    cv.mul(masonry(0.05 * sc, 0.018 * sc, x0, ft, 0.0015) * fr, 0.12)
    up, dn = [], []
    s1 = 0.045 * sc
    for x in np.arange(x0 + s1 * 0.5, x1, s1):
        up.append(parch_pts(x, ft + 0.03 * sc, 0.022 * sc, 0.11 * sc))
    s2 = 0.07 * sc
    for x in np.arange(x0 + s2 * 0.5, x1, s2):
        dn.append(parch_pts(x, base - 0.115 * sc, 0.045 * sc, 0.115 * sc))
    um = polys(up)
    dm_ = polys(dn)
    cv.over('#3a3440', um)
    cv.over('#2a2228', dm_)
    cv.add('#f0d8a0', um * vmask(ft + 0.14 * sc, ft + 0.03 * sc) * 0.25)
    cv.over(darken(stone, 0.25), rect(x0, ft + 0.15 * sc, x1, ft + 0.158 * sc))
    cv.over(lighten(stone, 0.2), rect(x0, ft - 0.002, x1, ft + 0.008 * sc))
    if banners:
        for x in np.arange(x0 + s1 * 0.5 + s1 * 2, x1, s1 * 5):
            if abs(x - cx) < 0.16 * sc:
                continue
            bm = poly([(x - 0.011 * sc, ft + 0.03 * sc), (x + 0.011 * sc, ft + 0.03 * sc), (x + 0.011 * sc, ft + 0.15 * sc), (x, ft + 0.13 * sc), (x - 0.011 * sc, ft + 0.15 * sc)])
            S(cv, bm, '#e8b828', bv=0.002, gl=0.3, sh=0.3, ol=0.5)
            cv.over('#1a1410', bm * rect(x - 0.004 * sc, ft + 0.03 * sc, x + 0.004 * sc, ft + 0.15 * sc))
    # end turrets of the hall
    for ex in ends:
        tw = 0.03 * sc
        tm = rect(ex - tw, ft - 0.08 * sc, ex + tw, base)
        S(cv, tm, hgrad(lighten(stone, 0.15), darken(stone, 0.2), ex - tw, ex + tw), bv=0.005, gl=0.15, sh=0.3)
        S(cv, poly([(ex - tw * 1.2, ft - 0.08 * sc), (ex + tw * 1.2, ft - 0.08 * sc), (ex, ft - 0.26 * sc)]), slate, bv=0.005, gl=0.25, sh=0.3)
    # the belfry
    bw = 0.12 * sc
    tt = base - 0.60 * sc
    tower = rect(cx - bw, tt, cx + bw, base)
    S(cv, tower, hgrad(lighten(stone, 0.18), darken(stone, 0.22), cx - bw, cx + bw), bv=0.008 * sc, gl=0.15, sh=0.45)
    cv.mul(masonry(0.04 * sc, 0.016 * sc, cx - bw, tt, 0.0015) * tower, 0.12)
    for (yy, n_, ww, hh) in ((tt + 0.05 * sc, 2, 0.04 * sc, 0.16 * sc), (tt + 0.25 * sc, 3, 0.03 * sc, 0.10 * sc)):
        xs = np.linspace(cx - bw * 0.5, cx + bw * 0.5, n_) if n_ > 1 else [cx]
        cv.over('#2a2430', polys([parch_pts(x, yy, ww, hh) for x in xs]))
    cv.over('#241c20', poly(parch_pts(cx, base - 0.15 * sc, 0.07 * sc, 0.15 * sc)))
    S(cv, rect(cx - bw * 1.04, tt - 0.012 * sc, cx + bw * 1.04, tt + 0.008 * sc), lighten(stone, 0.15), bv=0.003, gl=0.2, sh=0.25, ol=0.45)
    # central pyramid roof
    S(cv, poly([(cx - bw * 0.85, tt), (cx + bw * 0.85, tt), (cx, base - 0.93 * sc)]), hgrad(lighten(slate, 0.2), darken(slate, 0.3), cx - bw, cx + bw), bv=0.006, gl=0.25, sh=0.35)
    S(cv, line([(cx, base - 0.92 * sc), (cx, base - 1.0 * sc)], lw), '#c8a040', bv=0.002, gl=0.5, sh=0.1, ol=0.4)
    S(cv, ell(cx, base - 0.955 * sc, 0.012 * sc), '#e8c050', bv=0.003, gl=0.6, sh=0, ol=0.4)
    # four corner turrets
    tw = 0.026 * sc
    for ex in (cx - bw, cx + bw):
        tm = rect(ex - tw, tt - 0.09 * sc, ex + tw, tt + 0.03 * sc)
        S(cv, tm, hgrad(lighten(stone, 0.2), darken(stone, 0.2), ex - tw, ex + tw), bv=0.004, gl=0.15, sh=0.3)
        S(cv, poly([(ex - tw * 1.25, tt - 0.09 * sc), (ex + tw * 1.25, tt - 0.09 * sc), (ex, tt - 0.25 * sc)]), slate, bv=0.004, gl=0.25, sh=0.3)
    return tower


def hz_ypres_cloth_hall():
    cv = Canvas(70116)
    if ICON:
        cv.fill(vgrad('#4a7ab8', '#f2d4a4', 0.0, 0.88))
        n = noise(cv.rng, 5, 3)
        cv.over('#fff0d8', np.clip((n - 0.55) * 2.4, 0, 1) * 0.3 * vmask(0.9, 0.0))
        cv.over(vgrad('#b8a888', '#8a7a62', 0.88, 1.0), band(0.88, 1.01))
        cloth_hall(cv, 0.56, 0.89, 0.84, -0.1, 1.1)
        return fin(cv, 'gold', 'gold')
    # ---- splash: the market square around 1300
    cv.fill(vgrad('#4f80c0', '#f6dcb0', 0.0, 0.66))
    n = noise(cv.rng, 4, 3)
    cv.over('#fff2dc', np.clip((n - 0.55) * 2.4, 0, 1) * 0.35 * vmask(0.66, 0.0))
    cloth_hall(cv, 0.5, 0.66, 0.64, XMIN - 0.1, XMAX + 0.1, ends=(-0.17, 1.17), banners=True)
    sq = band(0.655, 1.01)
    cv.over(vgrad('#b8a688', '#7a6a52', 0.655, 1.0), sq)
    cv.mul(sq * masonry(0.03, 0.012, 0.0, 0.66, 0.0012) * vmask(0.66, 1.0), 0.25)
    cv.mul(blur(band(0.66, 0.70), 0.01) * hmask(0.2, -0.2), 0.3)
    # a cart of English wool being unloaded (left)
    S(cv, line([(-0.05, 0.84), (-0.24, 0.90)], 0.008), '#6a4426', bv=0.003, gl=0.3, sh=0.3)
    S(cv, rect(-0.06, 0.78, 0.26, 0.82), '#7a5030', bv=0.006, gl=0.3, sh=0.4)
    for (x0_, y0_) in ((-0.04, 0.70), (0.05, 0.705), (0.14, 0.71), (0.0, 0.63), (0.09, 0.64)):
        wool_bale(cv, x0_, y0_, x0_ + 0.10, y0_ + 0.08)
    for (wx_, r_) in ((0.02, 0.06), (0.20, 0.06)):
        S(cv, ring(wx_, 0.86, r_, r_, 0.012), '#5a3a20', bv=0.004, gl=0.4, sh=0.35)
        cv.over('#5a3a20', lines([((wx_ - r_ * math.cos(a), 0.86 - r_ * math.sin(a)), (wx_ + r_ * math.cos(a), 0.86 + r_ * math.sin(a))) for a in np.linspace(0, math.pi, 4, endpoint=False)], 0.006))
    stand(cv, 0.32, 0.92, 0.30, -1, cloth='#5a6a3a', skin='#e0b090', legc='#4a3a2a', ra=([(0.06, 0.70), (0.16, 0.80)], [(0.14, 0.72), (0.22, 0.80)]), hair='short', hairc='#5a3a1a')
    wool_bale(cv, 0.21, 0.59, 0.32, 0.67)
    # the cloth inspector holding a length of red cloth up to the light, two merchants watching
    stand(cv, 0.58, 0.95, 0.34, -1, cloth='#2a3a7a', skin='#e8bc98', legc='#3a2a3a', robe='gown',
          ra=([(0.10, 0.98), (0.16, 1.18)], [(0.22, 0.95), (0.26, 1.16)]), hair='short', hairc='#3a2a1a', hat='hood', hatc='#2a2a3a', expr='puzzled', look=(-1, -1))
    hang_cloth(cv, 0.38, 0.52, 0.55, 0.83, '#b8282a', folds=2, wave=0.006, bv=0.01)
    stand(cv, 0.72, 0.94, 0.32, -1, cloth='#7a2028', skin='#f0c8a0', legc='#2a2a2a', robe='gown', hair='short', hairc='#c8c0b0', beard='short', beardc='#d8d0c4',
          ra=([(-0.05, 0.62), (0.02, 0.50)], [(0.10, 0.64), (0.18, 0.58)]), expr='happy')
    stand(cv, 0.86, 0.92, 0.30, -1, cloth='#3a6a5a', skin='#d8a47a', legc='#3a3028', robe='gown', hair='short', hairc='#2a1a10', hat='hood', hatc='#b8862a',
          ra=([(-0.05, 0.62), (-0.04, 0.47)], [(0.08, 0.62), (0.16, 0.66)]))
    silk_bolt(cv, 0.90, 0.69, 0.98, 0.735, '#2a4aa8')
    if WIDE:
        for (x0_, c) in ((1.02, '#2a4aa8'), (1.10, '#b8282a'), (1.06, '#2a6a3a')):
            silk_bolt(cv, x0_, 0.82 - (0.04 if x0_ == 1.06 else 0), x0_ + 0.10, 0.865 - (0.04 if x0_ == 1.06 else 0), c)
        stand(cv, 1.17, 0.90, 0.28, -1, cloth='#8a6a3a', skin='#e0b090', legc='#4a3a2a', hair='short', hairc='#6a4a2a')
    return fin(cv, 'gold', 'gold')


# ---------------------------------------------------------------- Croix-Rousse (World Wonder)
def loom_silhouette(x0, y0, x1, y1):
    """Mask of a Jacquard loom seen through a window: frame, machine box on top, a hanging card chain."""
    w, h = x1 - x0, y1 - y0
    lw = max(w * 0.06, mw(0.007, 0.0016))
    m = rects([(x0 + w * 0.18, y0 + h * 0.18, x0 + w * 0.18 + lw, y1), (x1 - w * 0.18 - lw, y0 + h * 0.18, x1 - w * 0.18, y1),
               (x0 + w * 0.12, y0 + h * 0.16, x1 - w * 0.12, y0 + h * 0.16 + lw), (x0 + w * 0.30, y0 + h * 0.04, x1 - w * 0.30, y0 + h * 0.18),
               (x0 + w * 0.15, y0 + h * 0.62, x1 - w * 0.15, y0 + h * 0.62 + lw * 1.4)])
    ch = [(x1 - w * 0.30 + w * 0.10 * ((k % 2) * 2 - 1) * 0.5, y0 + h * (0.12 + 0.06 * k)) for k in range(9)]
    m = union(m, line(ch, lw * 0.9))
    m = union(m, lines([((x0 + w * (0.34 + 0.32 * t), y0 + h * 0.18), (x0 + w * (0.26 + 0.48 * t), y0 + h * 0.6)) for t in np.linspace(0, 1, 5)], lw * 0.4))
    return m


def canut_house(cv, x0, x1, top, base, nc, nr, wall, shutter='#7a8088', roof='#a8503a', lit=(), haze=0.0, sill=None):
    """A tall plain Lyon house of the 1830s: stucco front, many storeys of very tall windows with shutters; the windows
    in `lit` ((row, col) pairs) glow with a loom silhouette inside."""
    w = x1 - x0
    m = rect(x0, top, x1, base)
    S(cv, m, vgrad(lighten(wall, 0.08), darken(wall, 0.18), top, base), bv=0.004, gl=0.08, sh=0.35, ol=0.45)
    cv.mul(m * np.clip((noise(cv.rng, 30, 2) - 0.5) * 2, 0, 1), 0.1)
    S(cv, rect(x0 - w * 0.03, top - 0.012, x1 + w * 0.03, top + 0.006), roof, bv=0.003, gl=0.2, sh=0.4, ol=0.5)
    cw = w / nc
    rh = (base - top) / nr
    ww, wh = cw * 0.44, rh * 0.68
    for r_ in range(nr):
        for c_ in range(nc):
            cx = x0 + cw * (c_ + 0.5)
            wy0 = top + rh * r_ + rh * 0.14
            wy1 = wy0 + wh
            sm = rects([(cx - ww / 2 - ww * 0.45, wy0, cx - ww / 2 - ww * 0.04, wy1), (cx + ww / 2 + ww * 0.04, wy0, cx + ww / 2 + ww * 0.45, wy1)])
            S(cv, sm, shutter, bv=0.002, gl=0.15, sh=0.2, ol=0.45)
            cv.mul(sm * np.clip(np.sin((YN - wy0) / wh * 30) - 0.4, 0, 1), 0.25)
            wm = rect(cx - ww / 2, wy0, cx + ww / 2, wy1)
            F(cv, rect(cx - ww / 2 - ww * 0.06, wy0 - ww * 0.06, cx + ww / 2 + ww * 0.06, wy1 + ww * 0.1), lighten(wall, 0.25), ol=0.3)
            if (r_, c_) in lit:
                cv.over(vgrad('#ffe7a0', '#e89a3a', wy0, wy1), wm)
                cv.glow(wm, '#ffb04a', mw(0.03, 0.02), 0.5)
                cv.over('#3a2010', loom_silhouette(cx - ww / 2, wy0 + wh * 0.18, cx + ww / 2, wy1) * wm)
            else:
                cv.over(vgrad('#4a5268', '#2a2e3c', wy0, wy1), wm)
                cv.add('#f0b080', wm * vmask(wy1, wy0) * 0.2)
            cv.over('#cfc4b0', rect(cx - 0.003, wy0, cx + 0.003, wy1) * 0.5 * (1 if (r_, c_) not in lit else 0))
    if haze:
        cv.over('#e8b890', m * haze)
    return m


def hz_croix_rousse():
    cv = Canvas(70119)
    if ICON:
        cv.fill(vgrad('#4a3a78', '#f4a070', 0.0, 0.9))
        cv.add('#ffd090', rmask(0.15, 0.55, 0.6) ** 2 * 0.4)
        canut_house(cv, 0.04, 0.32, 0.36, 0.96, 2, 3, '#e8d4a8')
        canut_house(cv, 0.74, 0.97, 0.22, 0.96, 2, 4, '#c88a4c')
        canut_house(cv, 0.30, 0.76, 0.08, 0.96, 2, 4, '#dca456', lit={(1, 0)})
        st = poly([(XMIN, 0.86), (XMAX, 0.92), (XMAX, 1.05), (XMIN, 1.05)])
        cv.over(vgrad('#7a6a5a', '#4a3e34', 0.86, 1.0), st)
        S(cv, poly(rarch_pts(0.53, 0.80, 0.12, 0.10)), '#1c1410', bv=0.004, gl=0.1, sh=0, depth=-1)
        return fin(cv, 'gold', 'gold')
    # ---- splash: the slope of the Croix-Rousse at evening
    cv.fill(vgrad('#463a7a', '#f6aa74', 0.0, 0.55))
    cv.add('#ffd8a0', rmask(-0.15, 0.40, 0.8) ** 2 * 0.5)
    # back row higher up the hill, in haze
    for (x0, x1, t, c) in ((-0.30, -0.06, 0.05, '#d8b07a'), (-0.06, 0.20, 0.02, '#e2c696'), (0.20, 0.44, 0.06, '#cf9c5c'),
                           (0.44, 0.70, 0.10, '#e0bc84'), (0.70, 0.96, 0.14, '#d0a060'), (0.96, 1.30, 0.20, '#e4c898')):
        canut_house(cv, x0, x1, t, 0.60, 3, 4, c, lit={(1, 1), (2, 2)} if x0 > 0 else {(2, 0)}, haze=0.35)
    # front row stepping down towards the river
    rows = ((-0.28, 0.02, 0.22, '#e6cc98', {(1, 0), (2, 1)}), (0.02, 0.30, 0.24, '#d49a52', {(0, 1), (2, 0)}), (0.30, 0.58, 0.28, '#e8d2a4', {(1, 1)}),
            (0.58, 0.84, 0.33, '#cc8c48', {(0, 0), (2, 1)}), (0.84, 1.06, 0.40, '#e2c08a', {(1, 0)}))
    for (x0, x1, t, c, lt) in rows:
        canut_house(cv, x0, x1, t, 0.98, 2, 4, c, lit=lt)
    st = poly([(XMIN - 0.1, 0.80), (1.0, 0.87), (1.06, 0.87), (1.06, 1.05), (XMIN - 0.1, 1.05)])
    cv.over(vgrad('#8a7462', '#4a3c32', 0.80, 1.0), st)
    cv.mul(st * masonry(0.03, 0.012, 0, 0.80, 0.0012) * vmask(0.8, 1.0), 0.2)
    # the river Saone below the quay at the right
    if WIDE:
        rv = poly([(1.06, 0.84), (XMAX + 0.1, 0.84), (XMAX + 0.1, 1.05), (1.06, 1.05)])
        cv.over(vgrad('#c88a6a', '#3a4a6a', 0.84, 1.0), rv)
        cv.add('#ffd0a0', rv * np.clip(np.sin(YN * 300 + noise(cv.rng, 20, 2) * 6) - 0.7, 0, 1) * 1.5)
        S(cv, rect(1.04, 0.84, 1.07, 1.05), '#9a8a74', bv=0.004, gl=0.15, sh=0.3)
    # the dark arch of a traboule and a weaver carrying a bolt of silk out of it
    S(cv, poly(rarch_pts(0.40, 0.70, 0.11, 0.16)), '#140e0a', bv=0.004, gl=0.1, sh=0, depth=-1)
    cv.add('#ffb050', poly(rarch_pts(0.40, 0.70, 0.11, 0.16)) * rmask(0.40, 0.86, 0.12) * 0.25)
    x, base, s = 0.52, 0.92, 0.30
    stand(cv, x, base, s, 1, cloth='#4a5a7a', skin='#e0b090', legc='#3a3028', shoe='#1a1410',
          ra=([(-0.02, 0.70), (0.06, 0.86)], [(0.10, 0.70), (0.08, 0.86)]), hair='short', hairc='#3a2416', hat='cap' if False else None)
    bolt = rot(rrect(x - 0.13, base - s * 0.98, x + 0.11, base - s * 0.86, 0.018), 8, x, base - s * 0.92)
    S(cv, bolt, '#ece2cc', bv=0.01, gl=0.3, sh=0.4)
    sk = rot(ell(x + 0.115, base - s * 0.935, 0.012, 0.018), 8, x, base - s * 0.92)
    S(cv, sk, '#e86aa0', bv=0.006, gl=0.8, sh=0, ol=0.45)
    cv.glow(sk, '#ffd0e8', 0.01, 0.6)
    stand(cv, 0.24, 0.90, 0.26, 1, cloth='#7a3a3a', skin='#e8c0a0', legc='#3a3028', robe='gown', hair='bun', hairc='#4a2a16', ra=([(-0.05, 0.62), (-0.04, 0.47)], [(0.06, 0.62), (0.12, 0.70)]))
    return fin(cv, 'gold', 'gold')


# ---------------------------------------------------------------- Greenford Dye Works (World Wonder)
def skein(cv, x0, y0, x1, y1, w, col, twists=4):
    """A twisted hank (skein) of silk lying from (x0, y0) to (x1, y1), loop at the far end."""
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy, ux
    pts = [(x0 + ux * L * t, y0 + uy * L * t) for t in np.linspace(0, 1, 20)]
    b = blade(pts, w * 0.6, w)
    loop = ell(x1 + ux * w * 0.3, y1 + uy * w * 0.3, w * 0.75)
    S(cv, union(b, loop), col, bv=w * 0.35, gl=0.55, sh=0.45)
    cv.over(darken(col, 0.45), ell(x1 + ux * w * 0.35, y1 + uy * w * 0.35, w * 0.32) * 0.95)
    tw = []
    for k in range(twists * 2):
        t = (k + 0.5) / (twists * 2)
        cxp, cyp = x0 + ux * L * t * 0.95, y0 + uy * L * t * 0.95
        ww = w * (0.3 + 0.2 * t)
        tw.append(((cxp - nx * ww - ux * w * 0.35, cyp - ny * ww - uy * w * 0.35), (cxp + nx * ww + ux * w * 0.35, cyp + ny * ww + uy * w * 0.35)))
    cv.mul(lines(tw, mw(0.008, w * 0.08)) * b, 0.45)
    cv.add('#ffe0ff', b * np.clip(np.sin(((XN - x0) * ux + (YN - y0) * uy) / L * twists * 2 * math.pi * 2) - 0.6, 0, 1) * 0.5)
    cv.glow(union(b, loop), '#d070ff', w * 0.4, 0.25)


def hank(cv, cx, cy, rx, ry, ang, w, col, tie='#f2e8d0'):
    """An open hank of silk: a long loop of many glossy strands, tied with a band at one end."""
    outer = rot(ell(cx, cy, rx + w / 2, ry + w / 2), ang, cx, cy)
    inner = rot(ell(cx, cy, rx - w / 2, max(0.004, ry - w / 2)), ang, cx, cy)
    m = np.clip(outer - inner, 0, 1)
    cv.over('#000000', blur(shift(m, 0.012, 0.02), 0.012) * 0.4)
    cv.glow(m, '#d070ff', w * 0.6, 0.35)
    S(cv, m, col, bv=w * 0.45, gl=0.55, sh=0, ol=0.55)
    st = Z()
    for f in (-0.3, 0.0, 0.3):
        st = union(st, rot(ring(cx, cy, rx + w * f, max(0.004, ry + w * f), mw(0.006, w * 0.06)), ang, cx, cy))
    cv.mul(st * m, 0.3)
    hl = rot(ring(cx, cy - w * 0.12, rx, ry, w * 0.18), ang, cx, cy) * rot((YN < cy).astype(np.float32), ang, cx, cy)
    cv.add('#ffe0ff', blur(hl * m, 0.004) * 0.6)
    a = math.radians(ang)
    tx, ty = cx - rx * 0.78 * math.cos(a), cy + rx * 0.78 * math.sin(a)
    tb = rot(rrect(tx - w * 0.22, ty - w * 1.0, tx + w * 0.22, ty + w * 1.0, w * 0.1), ang, tx, ty)
    S(cv, tb * np.clip(blur(m, 0.01) * 3, 0, 1), tie, bv=w * 0.12, gl=0.3, sh=0.2, ol=0.5)
    return m


def dye_works(cv, x0, x1, base, top, chim_x, chim_top, smoke=True):
    """Small Victorian red-brick chemical works: gabled block with arched windows, a tall chimney beside it."""
    w = x1 - x0
    wall = rect(x0, top, x1, base)
    S(cv, wall, vgrad('#b0583c', '#7a3a26', top, base), bv=0.006, gl=0.12, sh=0.4)
    cv.mul(masonry(0.022 * w / 0.5, 0.009 * w / 0.5, x0, top, 0.0012) * wall, 0.22)
    S(cv, poly([(x0 - 0.01, top + 0.005), (x1 + 0.01, top + 0.005), (x1 - w * 0.08, top - w * 0.12), (x0 + w * 0.08, top - w * 0.12)]), '#4a4e58', bv=0.006, gl=0.2, sh=0.35)
    nwin = 5
    ws = []
    for k in range(nwin):
        cx = x0 + w * (k + 0.5) / nwin
        ws.append(rarch_pts(cx, top + (base - top) * 0.22, w * 0.07, (base - top) * 0.40))
    wm = polys(ws)
    cv.over('#2a2a32', wm)
    cv.add('#ffc870', wm * 0.12)
    S(cv, poly(rarch_pts(x0 + w * 0.5, base - (base - top) * 0.32, w * 0.12, (base - top) * 0.32)), '#3a2a20', bv=0.004, gl=0.1, sh=0, depth=-1)
    cw = w * 0.07
    ch = poly([(chim_x - cw, base), (chim_x + cw, base), (chim_x + cw * 0.7, chim_top), (chim_x - cw * 0.7, chim_top)])
    S(cv, ch, hgrad('#b8603e', '#6a3020', chim_x - cw, chim_x + cw), bv=0.006, gl=0.15, sh=0.4)
    cv.mul(masonry(0.02, 0.008, chim_x, chim_top, 0.001) * ch, 0.15)
    S(cv, rect(chim_x - cw * 0.95, chim_top - 0.01, chim_x + cw * 0.95, chim_top + 0.012), '#5a2a1a', bv=0.003, gl=0.2, sh=0.2)
    if smoke:
        for k in range(9):
            t = k / 8.0
            r = 0.02 + 0.07 * t
            cv.over('#4e4a48', blur(ell(chim_x + 0.05 + 0.35 * t, chim_top - 0.03 - 0.06 * t + 0.02 * math.sin(k), r, r * 0.7), 0.01) * (0.75 - 0.4 * t))


def carboy(cv, x, base, s):
    """A large glass bottle in a wicker basket."""
    S(cv, union(ell(x, base - s * 0.5, s * 0.4, s * 0.45), rect(x - s * 0.08, base - s * 1.05, x + s * 0.08, base - s * 0.8)), '#9ab8a8', bv=s * 0.1, gl=0.6, sh=0.35, ol=0.5)
    bs = union(rect(x - s * 0.42, base - s * 0.55, x + s * 0.42, base), ell(x, base - s * 0.55, s * 0.42, s * 0.08))
    S(cv, bs, '#a8803e', bv=s * 0.08, gl=0.2, sh=0.4, ol=0.5)
    cv.mul(bs * np.clip(0.5 + 0.5 * np.sin((XN - x) / s * 30), 0, 1) * np.clip(0.5 + 0.5 * np.sin((YN - base) / s * 30), 0, 1), 0.3)


def barrel(cv, x, base, s, col='#7a5030'):
    m = union(rrect(x - s * 0.3, base - s * 0.85, x + s * 0.3, base, s * 0.1), ell(x, base - s * 0.42, s * 0.34, s * 0.4))
    S(cv, m, hgrad(lighten(col, 0.15), darken(col, 0.3), x - s * 0.34, x + s * 0.34), bv=s * 0.08, gl=0.25, sh=0.4, ol=0.5)
    cv.over('#3a3030', rects([(x - s * 0.35, base - s * 0.70, x + s * 0.35, base - s * 0.65), (x - s * 0.35, base - s * 0.22, x + s * 0.35, base - s * 0.17)]) * m)


def hz_greenford_dye_works():
    cv = Canvas(70121)
    if ICON:
        cv.fill(vgrad('#6e747c', '#c4c4bc', 0.0, 0.72))
        n = noise(cv.rng, 5, 3)
        cv.over('#9a9c9e', np.clip((n - 0.5) * 2.0, 0, 1) * 0.5 * vmask(0.7, 0.0))
        cv.over(vgrad('#6a7a50', '#4a5a38', 0.64, 0.74), band(0.64, 0.74))
        dye_works(cv, 0.12, 0.60, 0.70, 0.42, 0.74, 0.08)
        S(cv, rect(0.58, 0.54, 0.70, 0.70), '#8a6a48', bv=0.006, gl=0.15, sh=0.35)
        S(cv, poly([(0.57, 0.545), (0.71, 0.545), (0.64, 0.50)]), '#5a5048', bv=0.004, gl=0.2, sh=0.3)
        can = band(0.72, 1.01)
        cv.over(vgrad('#4a6a50', '#22382a', 0.72, 1.0), can)
        cv.add('#c0d0c0', can * np.clip(np.sin(YN * 200 + noise(cv.rng, 20, 2) * 5) - 0.8, 0, 1) * 1.5)
        S(cv, band(0.70, 0.73), '#7a7064', bv=0.004, gl=0.2, sh=0.35)
        S(cv, poly([(0.42, 0.74), (0.94, 0.74), (0.91, 0.80), (0.46, 0.80)]), '#4a3020', bv=0.01, gl=0.25, sh=0.35)
        S(cv, rrect(0.50, 0.70, 0.84, 0.75, 0.02), '#6a6458', bv=0.01, gl=0.2, sh=0.2)
        S(cv, line([(0.04, 0.50), (0.50, 0.44)], 0.03), '#8a6038', bv=0.01, gl=0.4, sh=0.4)
        hk = spoly([(0.21, 0.475), (0.33, 0.46), (0.37, 0.56), (0.38, 0.70), (0.36, 0.84), (0.29, 0.90), (0.20, 0.86), (0.17, 0.72), (0.18, 0.56)], 6)
        cv.glow(hk, '#d070ff', 0.04, 0.5)
        S(cv, hk, hgrad('#c860f0', '#7a1ca0', 0.17, 0.38), bv=0.035, gl=0.6, sh=0.45)
        cv.mul(hk * np.clip(0.5 + 0.5 * np.sin((XN - 0.17) * 150 + (YN - 0.46) * 8), 0, 1), 0.3)
        cv.add('#ffe0ff', hk * np.clip(np.sin((XN - 0.17) * 40 + 1.0) - 0.75, 0, 1) * 1.6)
        cv.mul(spoly([(0.25, 0.52), (0.30, 0.52), (0.31, 0.70), (0.29, 0.83), (0.26, 0.83), (0.24, 0.70)], 5) * hk, 0.35)
        S(cv, line([(0.15, 0.488), (0.40, 0.461)], 0.03), '#8a6038', bv=0.01, gl=0.4, sh=0.2)
        return fin(cv, 'gold', 'gold')
    # ---- splash: Greenford Green, 1858
    cv.fill(vgrad('#62686e', '#c6c4bc', 0.0, 0.62))
    n = noise(cv.rng, 4, 3)
    cv.over('#8a8c8e', np.clip((n - 0.5) * 2.0, 0, 1) * 0.5 * vmask(0.62, 0.0))
    K.hills(cv, 0.50, '#7a8a6a', 0.02)
    # canal with towpath, a horse towing the barge
    can = band(0.56, 0.64)
    cv.over(vgrad('#5a7058', '#2e4232', 0.56, 0.64), can)
    cv.add('#c8d0c4', can * np.clip(np.sin(YN * 500 + noise(cv.rng, 20, 2) * 5) - 0.8, 0, 1) * 1.2)
    S(cv, band(0.52, 0.565), '#8a8070', bv=0.003, gl=0.1, sh=0.2)
    S(cv, poly([(0.14, 0.565), (0.48, 0.565), (0.46, 0.61), (0.17, 0.61)]), '#4a3020', bv=0.004, gl=0.25, sh=0.3)
    S(cv, rrect(0.18, 0.54, 0.42, 0.575, 0.01), '#6a6458', bv=0.004, gl=0.2, sh=0.2)
    # the works and its chimney across the canal
    dye_works(cv, 0.46, 1.12, 0.565, 0.33, 0.96, 0.10)
    for (x0, x1, t) in ((-0.30, -0.06, 0.44), (0.00, 0.26, 0.42)):
        S(cv, rect(x0, t, x1, 0.53), '#7a6650', bv=0.004, gl=0.1, sh=0.35)
        cv.mul(rect(x0, t, x1, 0.53) * np.clip(np.sin((XN - x0) * 300) - 0.6, 0, 1), 0.3)
        S(cv, poly([(x0 - 0.01, t), (x1 + 0.01, t), ((x0 + x1) / 2, t - 0.06)]), '#4a4440', bv=0.004, gl=0.15, sh=0.3)
    if WIDE:
        horse(cv, -0.14, 0.56, 0.12, 1, walk=0.04)
        cv.over('#3a3028', line([(-0.07, 0.49), (0.16, 0.565)], 0.0018))
    # the yard
    yd = band(0.64, 1.01)
    cv.over(vgrad('#8a7e6a', '#4e4436', 0.64, 1.0), yd)
    cv.mul(yd * np.clip((noise(cv.rng, 20, 3) - 0.4) * 1.5, 0, 1), 0.2)
    S(cv, band(0.635, 0.655), '#8a8070', bv=0.003, gl=0.1, sh=0.3)
    for (x, b_, s_) in ((0.08, 0.86, 0.13), (0.15, 0.89, 0.12), (1.05, 0.86, 0.13)):
        carboy(cv, x, b_, s_)
    for (x, b_, s_) in ((-0.10, 0.84, 0.14), (-0.18, 0.90, 0.15), (0.96, 0.90, 0.15), (1.16, 0.84, 0.14)):
        barrel(cv, x, b_, s_)
    # workers gathered round
    stand(cv, 0.26, 0.94, 0.34, 1, cloth='#5a5248', skin='#e0b494', legc='#3a3430', hair='short', hairc='#3a2a1a', hat='hood', hatc='#3a3a3a', expr='awe',
          ra=([(-0.05, 0.62), (-0.04, 0.47)], [(0.08, 0.62), (0.10, 0.48)]))
    stand(cv, 0.76, 0.95, 0.35, -1, cloth='#6a5a48', skin='#d8a888', legc='#2e2a26', hair='short', hairc='#5a3a1e', beard='full', beardc='#5a3a1e', expr='delight',
          ra=([(-0.05, 0.62), (-0.04, 0.47)], [(0.06, 0.66), (0.10, 0.78)]))
    stand(cv, 0.88, 0.92, 0.31, -1, cloth='#4a5260', skin='#e8c0a0', legc='#2e2a26', hair='bun', hairc='#6a3a1a', robe='gown', robec='#5a4a6a', expr='wonder')
    # the young chemist holding up a length of mauve silk on a glass rod
    x, base, s = 0.40, 0.97, 0.42
    sm = hang_cloth(cv, 0.505, 0.655, 0.475, 0.86, '#a83cd0', folds=3, wave=0.006, bv=0.01, fringe=True)
    cv.glow(sm, '#d070ff', 0.035, 0.4)
    S(cv, line([(0.50, 0.47), (0.67, 0.465)], 0.008), '#e8f0f4', bv=0.003, gl=0.8, sh=0.2, ol=0.4)
    stand(cv, x, base, s, 1, cloth='#2a2a32', skin='#f0c8a8', legc='#22222a', shoe='#141414',
          ra=([(-0.05, 0.62), (-0.03, 0.47)], [(0.18, 0.98), (0.27, 1.20)]), sleeve=0.8, hair='tousled', hairc='#4a2e1a', expr='grin', look=(1, -0.3))
    return fin(cv, 'gold', 'gold')


# ---------------------------------------------------------------- The Textile Institute (National Wonder, capstone)
def shield_pts(cx, top, w, h):
    pts = [(cx - w / 2, top), (cx + w / 2, top), (cx + w / 2, top + h * 0.5)]
    for t in np.linspace(0, 1, 12)[1:]:
        pts.append((cx + w / 2 * (1 - t), top + h * 0.5 + h * 0.5 * math.sin(t * math.pi / 2)))
    for t in np.linspace(0, 1, 12)[1:]:
        pts.append((cx - w / 2 * t, top + h * 0.5 + h * 0.5 * math.cos(t * math.pi / 2)))
    return pts


def hz_textile_institute():
    cv = Canvas(70122)
    if ICON:
        K.interior(cv, '#2a1a10', '#6a4a30')
        cx = 0.53
        # wreath of cotton: two curving stems with bolls
        for sgn in (-1, 1):
            pts = [(cx + sgn * (0.27 * math.sin(a)), 0.48 + 0.33 * math.cos(a) * 0.9 + 0.04) for a in np.linspace(0.55, 2.7, 12)]
            S(cv, sline(pts, 0.022), '#4a7a3a', bv=0.006, gl=0.3, sh=0.3)
            for k, a in enumerate((0.9, 1.5, 2.1)):
                bx, by = cx + sgn * 0.27 * math.sin(a), 0.52 + 0.30 * math.cos(a)
                S(cv, X.leaf(bx + sgn * 0.035, by - 0.02, 0.07, -40 if sgn > 0 else -140), '#5a8a44', bv=0.008, gl=0.3, sh=0.2)
                cotton_boll(cv, bx, by, 0.045)
        sh = poly(shield_pts(cx, 0.17, 0.42, 0.56))
        S(cv, sh, '#e8bc48', bv=0.03, gl=0.6, sh=0.5)
        inner = poly(shield_pts(cx, 0.195, 0.37, 0.50))
        S(cv, inner, vgrad('#2a4ab0', '#142a70', 0.2, 0.7), bv=0.02, gl=0.3, sh=0, ol=0.5)
        # spindle (with its cop and whorl) and shuttle crossed in saltire, a chemist's flask in base
        ccy = 0.35
        sp = rot(spindle_m(cx, ccy - 0.17, ccy + 0.17, 0.05), 40, cx, ccy)
        S(cv, sp, '#f2c850', bv=0.01, gl=0.6, sh=0.3)
        S(cv, rot(ellp(cx, ccy - 0.05, 0.035, 0.065), 40, cx, ccy), '#f8f2e2', bv=0.014, gl=0.3, sh=0.2)
        S(cv, rot(ellp(cx, ccy + 0.10, 0.06, 0.02), 40, cx, ccy), '#f2c850', bv=0.008, gl=0.6, sh=0.2)
        sht = rot(spoly([(cx - 0.18, ccy), (cx - 0.08, ccy - 0.035), (cx + 0.08, ccy - 0.035), (cx + 0.18, ccy), (cx + 0.08, ccy + 0.035), (cx - 0.08, ccy + 0.035)], 4), 50, cx, ccy)
        S(cv, sht, '#f2c850', bv=0.015, gl=0.6, sh=0.35)
        F(cv, rot(rrect(cx - 0.055, ccy - 0.014, cx + 0.055, ccy + 0.014, 0.01), 50, cx, ccy), '#6a4010', ol=0.3)
        S(cv, rot(ellp(cx, ccy, 0.035, 0.01), 50, cx, ccy), '#f8f2e2', bv=0.005, gl=0.3, sh=0, ol=0.3)
        fy0, fy1 = 0.49, 0.625
        fl = poly([(cx - 0.022, fy0), (cx + 0.022, fy0), (cx + 0.022, fy0 + 0.04), (cx + 0.078, fy1), (cx - 0.078, fy1), (cx - 0.022, fy0 + 0.04)])
        S(cv, fl, '#f4f6fa', bv=0.014, gl=0.6, sh=0.3)
        cv.over('#b048d0', fl * (YN > fy0 + 0.08))
        S(cv, rect(cx - 0.03, fy0 - 0.01, cx + 0.03, fy0 + 0.006), '#f4f6fa', bv=0.004, gl=0.5, sh=0, ol=0.4)
        return fin(cv, 'silver', 'silver')
    # ---- splash: a lecture room in Manchester, about 1910
    cv.fill(vgrad('#5a3a24', '#2e1c10', 0.0, 0.72))
    pan = Z()
    for x in np.arange(XMIN, XMAX, 0.16):
        pan = union(pan, rrect(x + 0.02, 0.42, x + 0.14, 0.68, 0.006))
    cv.mul(edge_m(pan, 5), 0.5)
    cv.add('#c08850', pan * 0.08)
    S(cv, band(0.38, 0.41), '#6a4428', bv=0.004, gl=0.3, sh=0.4)
    # tall window with mill chimneys
    wx0, wx1 = 0.86, 1.14
    wm = rect(wx0, 0.06, wx1, 0.66)
    cv.over(vgrad('#8a9098', '#c8c4b8', 0.06, 0.66), wm)
    for (cx_, t_) in ((0.92, 0.20), (1.00, 0.30), (1.08, 0.14)):
        cv.over('#6a5a54', rect(cx_ - 0.012, t_, cx_ + 0.012, 0.66) * wm)
        cv.over('#5a5654', blur(union(*[ell(cx_ + 0.02 * k, t_ - 0.02 - 0.012 * k, 0.012 + 0.006 * k) for k in range(5)]), 0.006) * wm * 0.7)
    cv.over('#8a8478', rect(wx0, 0.48, wx1, 0.66) * wm * 0.6)
    S(cv, union(rect(wx0 - 0.015, 0.05, wx1 + 0.015, 0.075), rect(wx0 - 0.015, 0.645, wx1 + 0.015, 0.67), rect(0.995, 0.06, 1.005, 0.66), rect(wx0, 0.355, wx1, 0.365),
                rect(wx0 - 0.015, 0.06, wx0, 0.66), rect(wx1, 0.06, wx1 + 0.015, 0.66)), '#4a2e1a', bv=0.003, gl=0.2, sh=0.3)
    # blackboard with a chalk diagram of a stretching curve
    if WIDE:
        bb = rect(-0.22, 0.12, 0.10, 0.36)
        S(cv, bb, '#1e2a24', bv=0.004, gl=0.15, sh=0.4)
        cv.over('#d8dcd0', lines([((-0.18, 0.32), (-0.18, 0.15)), ((-0.18, 0.32), (0.06, 0.32))], 0.0025) * 0.8)
        cv.over('#d8dcd0', line([(-0.18, 0.32), (-0.10, 0.24), (-0.02, 0.20), (0.03, 0.19), (0.05, 0.26)], 0.0025) * 0.8)
        S(cv, rect(-0.23, 0.36, 0.11, 0.375), '#6a4428', bv=0.003, gl=0.2, sh=0.3)
    # hanging lamps
    for lx in (0.18, 0.62):
        cv.over('#2a1a10', line([(lx, 0.0), (lx, 0.10)], 0.003))
        S(cv, poly([(lx - 0.05, 0.14), (lx + 0.05, 0.14), (lx + 0.02, 0.10), (lx - 0.02, 0.10)]), '#3a5a3a', bv=0.006, gl=0.5, sh=0.2)
        cv.glow(ell(lx, 0.15, 0.03, 0.01), '#ffd890', 0.06, 0.9)
        cv.add('#ffc870', rmask(lx, 0.25, 0.5) ** 2 * 0.25)
    # floor
    cv.over(vgrad('#4a3020', '#2a1a10', 0.72, 1.0), band(0.72, 1.01))
    # the lecturer, behind the table, pointing at the tester
    stand(cv, 0.30, 0.88, 0.52, 1, cloth='#26262c', skin='#f0c8a8', legc='#1e1e24', shoe='#101010',
          ra=([(-0.05, 0.62), (0.0, 0.50)], [(0.15, 0.88), (0.27, 1.0)]), sleeve=0.85, hair='short', hairc='#8a8078', beard='short', beardc='#a8a098', expr='happy', look=(1, -0.5))
    cv.add('#ffc870', rmask(0.45, 0.62, 0.45) ** 2 * 0.3)
    # demonstration table with the yarn-strength tester, samples and microscope
    S(cv, rect(0.12, 0.62, 0.86, 0.66), '#7a4a26', bv=0.008, gl=0.35, sh=0.4)
    S(cv, rect(0.15, 0.66, 0.83, 0.80), '#5a3418', bv=0.006, gl=0.2, sh=0.3)
    tx = 0.50
    S(cv, rect(tx - 0.06, 0.59, tx + 0.06, 0.625), '#3a3a3e', bv=0.006, gl=0.5, sh=0.3)
    S(cv, rect(tx - 0.012, 0.22, tx + 0.012, 0.60), '#3a3a3e', bv=0.006, gl=0.6, sh=0.35)
    S(cv, rect(tx - 0.05, 0.20, tx + 0.05, 0.235), '#4a4a50', bv=0.006, gl=0.6, sh=0.3)
    S(cv, rects([(tx + 0.04, 0.25, tx + 0.08, 0.27), (tx + 0.04, 0.47, tx + 0.08, 0.49)]), '#c8a040', bv=0.004, gl=0.7, sh=0.25)
    cv.over('#f4ecd8', line([(tx + 0.06, 0.27), (tx + 0.06, 0.47)], 0.0028))
    S(cv, line([(tx + 0.012, 0.36), (tx + 0.20, 0.30)], 0.008), '#c8a040', bv=0.003, gl=0.7, sh=0.3)
    S(cv, rect(tx + 0.18, 0.31, tx + 0.22, 0.37), '#5a5a60', bv=0.005, gl=0.6, sh=0.3)
    gauge(cv, tx, 0.31, 0.035, needle=20)
    # microscope
    mxx = 0.73
    S(cv, union(poly([(mxx - 0.05, 0.625), (mxx + 0.03, 0.625), (mxx + 0.02, 0.60), (mxx - 0.04, 0.60)]),
                sline([(mxx + 0.005, 0.60), (mxx + 0.03, 0.55), (mxx + 0.025, 0.47)], 0.016)), '#2a2a2e', bv=0.006, gl=0.6, sh=0.35)
    S(cv, rect(mxx - 0.05, 0.535, mxx + 0.02, 0.548), '#2a2a2e', bv=0.004, gl=0.6, sh=0.2)
    S(cv, rot(rrect(mxx - 0.016, 0.40, mxx + 0.016, 0.53, 0.006), -18, mxx, 0.48), '#c89a40', bv=0.008, gl=0.7, sh=0.3)
    S(cv, rot(rect(mxx - 0.012, 0.37, mxx + 0.012, 0.40), -18, mxx, 0.48), '#2a2a2e', bv=0.004, gl=0.6, sh=0.2)
    for (x0_, c) in ((0.17, '#2a4aa8'), (0.23, '#b8282a'), (0.29, '#a83cd0')):
        silk_bolt(cv, x0_, 0.585, x0_ + 0.07, 0.62, c)
    for (bx, by) in ((0.36, 0.60), (0.40, 0.61), (0.63, 0.605)):
        cotton_boll(cv, bx, by, 0.014)
    # the audience, seen from behind: men in dark coats, women in big hats
    aud = ((-0.18, 0.66, '#2a2a30', 'm'), (0.02, 0.70, '#4a3a4a', 'w'), (0.22, 0.68, '#2e2e36', 'm'), (0.42, 0.72, '#3a4a5a', 'w'),
           (0.62, 0.69, '#2a2a30', 'm'), (0.82, 0.70, '#5a3a3a', 'w'), (1.02, 0.67, '#2a2a30', 'm'), (1.20, 0.71, '#3a4a3a', 'w'))
    hats = ('#6a2a3a', '#2a3a5a', '#4a5a3a', '#5a3a5a')
    for i, (x, sy, c, kind) in enumerate(aud):
        S(cv, spoly([(x - 0.11, 1.05), (x - 0.10, sy + 0.13), (x - 0.06, sy + 0.085), (x + 0.06, sy + 0.085), (x + 0.10, sy + 0.13), (x + 0.11, 1.05)], 4), c, bv=0.02, gl=0.2, sh=0.4)
        if kind == 'w':
            S(cv, union(ell(x, sy + 0.045, 0.042, 0.05), ell(x, sy + 0.085, 0.03, 0.022)), '#6a3a1e' if i % 4 != 1 else '#a87a3a', bv=0.015, gl=0.35, sh=0.2)
            cv.over('#e0b494', rect(x - 0.012, sy + 0.095, x + 0.012, sy + 0.11) * 0.9)
            hc = hats[i % 4]
            S(cv, union(ell(x, sy + 0.005, 0.12, 0.028), ell(x, sy - 0.02, 0.06, 0.042) * (YN < sy + 0.005)), hc, bv=0.012, gl=0.3, sh=0.35)
            S(cv, blade(bez((x - 0.04, sy - 0.03), (x + 0.02, sy - 0.10), (x + 0.10, sy - 0.05)), 0.03, 0.006), '#f0e8ec', bv=0.008, gl=0.3, sh=0.15)
        else:
            S(cv, ell(x, sy + 0.04, 0.045, 0.055), '#d8a888', bv=0.02, gl=0.25, sh=0.2)
            S(cv, ell(x, sy + 0.025, 0.047, 0.045) * (YN < sy + 0.065), '#3a2a1c' if i % 3 else '#8a8078', bv=0.015, gl=0.35, sh=0.1)
            S(cv, rect(x - 0.035, sy + 0.085, x + 0.035, sy + 0.10), '#f2f0ea', bv=0.002, gl=0.3, sh=0.0, ol=0.3)
    return fin(cv, 'silver', 'silver')


ICONS = {
    'hz_tech_spinning': hz_tech_spinning,
    'hz_tech_dyeing': hz_tech_dyeing,
    'hz_tech_spinning_wheel': hz_tech_spinning_wheel,
    'hz_tech_jacquard_loom': hz_tech_jacquard_loom,
    'hz_tech_synthetic_dyes': hz_tech_synthetic_dyes,
    'hz_tech_synthetic_fibers': hz_tech_synthetic_fibers,
    'hz_tech_smart_fabrics': hz_tech_smart_fabrics,
    'hz_spinners_workshop': hz_spinners_workshop,
    'hz_dyehouse': hz_dyehouse,
    'hz_paracas_mantles': hz_paracas_mantles,
    'hz_clothiers_house': hz_clothiers_house,
    'hz_fulling_mill': hz_fulling_mill,
    'hz_ypres_cloth_hall': hz_ypres_cloth_hall,
    'hz_jacquard_weaving_shed': hz_jacquard_weaving_shed,
    'hz_pattern_card_studio': hz_pattern_card_studio,
    'hz_croix_rousse': hz_croix_rousse,
    'hz_dyestuffs_laboratory': hz_dyestuffs_laboratory,
    'hz_greenford_dye_works': hz_greenford_dye_works,
    'hz_textile_institute': hz_textile_institute,
    'hz_polyester_plant': hz_polyester_plant,
    'hz_smart_textile_lab': hz_smart_textile_lab,
}

SPLASH_IDS = ['hz_paracas_mantles', 'hz_ypres_cloth_hall', 'hz_croix_rousse', 'hz_greenford_dye_works', 'hz_textile_institute']

if __name__ == '__main__':
    from sheet import run
    if MODE == 'splash' and len(sys.argv) == 1:
        sys.argv += SPLASH_IDS
    run('icons_r7_tl', 'r7_tl_icon' if MODE == 'icon' else 'r7_tl', procs=int(os.environ.get('TL_PROCS', '3')))
