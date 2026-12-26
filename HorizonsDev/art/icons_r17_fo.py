"""Round 17 "Mosaic" - batch FO (Information era): 17 ordinary-building buttons, 5 World Wonders + 1 National Wonder
(the National Animal Gene Bank, decision 15) - icon 64 + splash 720 x 480 from ONE scene each - of
content/r17/staging/FO/_work/art_FO.tsv. Painter r17-art5, 2026-12-19.

    python icons_r17_fo.py [ids] --procs 3                                                         -> out/r17_fo/icon
    $env:PAINT_MODE='splash'; python icons_r17_fo.py [ids] --procs 3; Remove-Item Env:PAINT_MODE   -> out/r17_fo/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import lightpool, bez3                                     # noqa: F401
from icons_r8_world_b import curve                                               # noqa: F401
from icons_r11_wm import figure, blobm, tex, smoke                               # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
ERA = 'information'


# ===================================================================================== helpers
def room(cv, wall_top, wall_bot, fy=0.76, f_top='#5a5a5a', f_bot='#2a2a2a'):
    """A plain room over the full width: wall gradient down to the floor line fy, floor below."""
    cv.fill(vgrad(wall_top, wall_bot, 0.0, fy))
    cv.over(vgrad(f_top, f_bot, fy, 1.0), band(fy, 1.02))
    cv.over(darken(f_top, 0.4), band(fy - 0.008, fy + 0.004) * 0.7)


def screen(cv, x0, y0, x1, y1, scr='#081830', bezel='#2a2e36', glow='#3aa0ff', b=0.012):
    S(cv, rrect(x0, y0, x1, y1, 0.01), bezel, bv=0.008, gl=0.3, sh=0.3)
    m = rect(x0 + b, y0 + b, x1 - b, y1 - b)
    cv.over(scr, m)
    cv.glow(m, glow, 0.02, 0.25)
    return m


def text_lines(cv, m, x0, y0, x1, y1, rows, cols=('#7aff9a', '#e8fff0'), a=0.85, w=None):
    """Rows of dashes standing for lines of a formal proof (no readable text)."""
    rng = cv.rng
    segs = {c: [] for c in cols}
    for j in range(rows):
        y = y0 + (y1 - y0) * (j + 0.5) / rows
        x = x0 + (0.03 if j % 3 else 0.0) * (x1 - x0) * 3
        while x < x1:
            L = (x1 - x0) * (0.06 + 0.16 * rng.random())
            segs[cols[int(rng.random() * len(cols))]].append(((x, y), (min(x + L, x1), y)))
            x += L + (x1 - x0) * 0.03
    for c, s_ in segs.items():
        if s_:
            cv.over(c, lines(s_, w or mw(0.012, 0.004)) * m * a)


def sphere(cv, x, y, r, col, ol=0.5):
    S(cv, ell(x, y, r, r), rgrad(x - r * 0.38, y - r * 0.42, r * 1.7, lighten(col, 0.55), darken(col, 0.35)), bv=r * 0.25, gl=0.85, sh=0.3, ol=ol)


def ball_pyramid(cv, cx, base, r, n, front='#c8ccd4', back='#f08a2a'):
    """The face-centred stack seen from the front: n rows of silver balls, the next layer's balls (orange) showing in
    the gaps."""
    dy = r * 1.732
    for row in range(n - 1):
        k = n - row
        y = base - r - row * dy - r * 0.62
        for i in range(k - 1):
            sphere(cv, cx + (i - (k - 2) / 2) * 2 * r, y, r * 0.98, back, ol=0.4)
    for row in range(n):
        k = n - row
        y = base - r - row * dy
        for i in range(k):
            sphere(cv, cx + (i - (k - 1) / 2) * 2 * r, y, r, front)


def tick(cv, x, y, s, col='#6aff8a'):
    m = line([(x - s * 0.5, y), (x - s * 0.15, y + s * 0.38), (x + s * 0.55, y - s * 0.45)], s * 0.18)
    cv.glow(m, col, s * 0.25, 0.8)
    S(cv, m, col, bv=s * 0.05, gl=0.6, sh=0.0, ol=0.3)


def books_stack(cv, x, base, w, n, cols=('#f2f0ea', '#e8e4da', '#f6f4ee')):
    y = base
    for i in range(n):
        h = w * 0.16
        dx = (0.02 * ((i * 7) % 3 - 1))
        S(cv, rect(x - w / 2 + dx, y - h, x + w / 2 + dx, y), cols[i % len(cols)], bv=0.003, gl=0.3, sh=0.25, ol=0.45)
        cv.over('#9a9a9a', lines([((x - w / 2 + dx + 0.004, y - h * (0.3 + 0.4 * t)), (x + w / 2 + dx - 0.004, y - h * (0.3 + 0.4 * t))) for t in (0, 1)], mw(0.004, 0.0012)) * 0.5)
        y -= h


def hexgrid(cv, m, x0, y0, x1, y1, r, col, w):
    segs = []
    for j in range(int((y1 - y0) / (r * 1.5)) + 2):
        for i in range(int((x1 - x0) / (r * 1.732)) + 2):
            cx = x0 + i * r * 1.732 + (r * 0.866 if j % 2 else 0)
            cy = y0 + j * r * 1.5
            pts = [(cx + r * math.cos(math.radians(30 + 60 * k)), cy + r * math.sin(math.radians(30 + 60 * k))) for k in range(7)]
            segs += [(pts[k], pts[k + 1]) for k in range(6)]
    cv.over(col, lines(segs, w) * m)


def orange_fruit(cv, x, y, r):
    sphere(cv, x, y, r, '#f08a1a', ol=0.45)
    cv.over('#3a7a2a', ell(x + r * 0.1, y - r * 0.85, r * 0.18, r * 0.1))


# ---- brain network
def brain_mask(cx, cy, s):
    """A brain in side view (front to the right), s = length."""
    cer = ell(cx, cy - s * 0.02, s * 0.50, s * 0.36) * band(-9, cy + s * 0.20)
    temp = ell(cx + s * 0.08, cy + s * 0.12, s * 0.30, s * 0.13)
    cbl = ell(cx - s * 0.30, cy + s * 0.21, s * 0.17, s * 0.10)
    stem = poly([(cx - s * 0.14, cy + s * 0.18), (cx - s * 0.04, cy + s * 0.18), (cx - s * 0.10, cy + s * 0.44), (cx - s * 0.18, cy + s * 0.42)])
    return union(cer, temp, cbl, stem)


def _in_brain(x, y, cx, cy, s):
    u, v = (x - cx) / s, (y - cy) / s
    if (u / 0.48) ** 2 + ((v + 0.02) / 0.34) ** 2 <= 1 and v < 0.19:
        return True
    if ((u - 0.08) / 0.28) ** 2 + ((v - 0.12) / 0.11) ** 2 <= 1:
        return True
    return ((u + 0.30) / 0.15) ** 2 + ((v - 0.21) / 0.085) ** 2 <= 1


def brain_net(cv, cx, cy, s, n, col='#4ab8ff', node='#e8f6ff', spark='#ffd25a', sparks=6, fill=0.18):
    rng = cv.rng
    m = brain_mask(cx, cy, s)
    cv.over('#0a2a5a', m * fill)
    cv.glow(m, col, s * 0.05, 0.35)
    pts = []
    while len(pts) < n:
        x, y = cx + s * (rng.random() - 0.5), cy + s * 0.8 * (rng.random() - 0.5)
        if _in_brain(x, y, cx, cy, s):
            pts.append((x, y))
    segs = []
    P = np.array(pts)
    for i, p in enumerate(pts):
        d = np.hypot(P[:, 0] - p[0], P[:, 1] - p[1])
        for j in np.argsort(d)[1:4]:
            if j > i or i not in np.argsort(np.hypot(P[:, 0] - P[j][0], P[:, 1] - P[j][1]))[1:4]:
                segs.append((p, tuple(P[j])))
    net = lines(segs, mw(0.006, 0.0022))
    cv.glow(net, col, mw(0.012, 0.005), 0.6)
    cv.over(lighten(col, 0.25), net * 0.9)
    # the outline and a few gyri
    edge = np.clip(m - blur(m, mw(0.012, 0.005)) * 1.0, 0, 1) * 2.0
    cv.add(lighten(col, 0.3), np.clip(edge, 0, 1) * 0.8)
    for p in pts:
        cv.over(node, ell(p[0], p[1], mw(0.009, 0.0035)) * 0.95)
    for k in range(sparks):
        p = pts[int(rng.random() * len(pts))]
        glowdot(cv, p[0], p[1], mw(0.016, 0.006), spark, 0.95)
    return m


# ---- landscape pieces
def birch(cv, x, base, h, w=0.018, lean=0.0, leaf='#8ab84a'):
    m = taper([(x, base), (x + lean, base - h)], w, w * 0.45)
    if leaf:
        cv.over(leaf, blur(ells([(x + lean + dx * h * 0.12, base - h * (0.8 + dy * 0.12), h * 0.13, h * 0.11) for dx, dy in ((-1, 0), (1, 0.3), (0, -0.6), (-0.6, 0.9), (0.7, 1.1))]), 0.006) * 0.95)
    S(cv, m, '#eeeae2', bv=0.004, gl=0.3, sh=0.25, ol=0.5)
    n = max(3, int(h / 0.035))
    cv.over('#2a2420', lines([((x + lean * (i + 0.5) / n - w * 0.5, base - h * (i + 0.5) / n), (x + lean * (i + 0.5) / n + w * 0.05, base - h * (i + 0.5) / n - 0.004)) for i in range(n)],
                             mw(0.008, 0.003)) * m * 0.9)


def watchtower(cv, cx, base, h, w, rust=True):
    """The square concrete observation tower of the inner-German border (type BT-11): a slim shaft, a wider
    eight-sided cab with a band of windows, a flat roof with a searchlight."""
    CON = '#b4b2a8'
    shaft = rect(cx - w / 2, base - h * 0.78, cx + w / 2, base)
    S(cv, shaft, hgrad(lighten(CON, 0.1), darken(CON, 0.3), cx - w / 2, cx + w / 2), bv=w * 0.12, gl=0.2, sh=0.4)
    cv.over(darken(CON, 0.25), lines([((cx - w / 2, base - h * t), (cx + w / 2, base - h * t)) for t in np.arange(0.12, 0.78, 0.13)], mw(0.006, 0.002)) * 0.6)
    D(cv, rect(cx - w * 0.18, base - h * 0.12, cx + w * 0.18, base), '#3a3a38', depth=-1)
    cw = w * 1.9
    cy0, cy1 = base - h * 0.98, base - h * 0.76
    cab = poly([(cx - cw / 2, cy1), (cx - cw / 2 - w * 0.08, cy0 + (cy1 - cy0) * 0.25), (cx - cw / 2, cy0), (cx + cw / 2, cy0), (cx + cw / 2 + w * 0.08, cy0 + (cy1 - cy0) * 0.25), (cx + cw / 2, cy1)])
    S(cv, cab, hgrad(lighten(CON, 0.12), darken(CON, 0.28), cx - cw / 2, cx + cw / 2), bv=w * 0.1, gl=0.25, sh=0.4)
    win = union(*[rect(cx - cw / 2 + cw * (i + 0.12) / 4, cy0 + (cy1 - cy0) * 0.18, cx - cw / 2 + cw * (i + 0.88) / 4, cy0 + (cy1 - cy0) * 0.62) for i in range(4)])
    D(cv, win, vgrad('#3a4652', '#1a2228', cy0, cy1), depth=-1)
    cv.add('#a8c8e0', win * band(cy0, cy0 + (cy1 - cy0) * 0.3) * 0.3)
    S(cv, rect(cx - cw / 2 - w * 0.14, cy0 - w * 0.10, cx + cw / 2 + w * 0.14, cy0 + w * 0.02), lighten(CON, 0.08), bv=0.004, gl=0.3, sh=0.3)
    thin(cv, union(line([(cx - cw / 2 - w * 0.1, cy0 - w * 0.1), (cx - cw / 2 - w * 0.1, cy0 - w * 0.36)], mw(0.008, 0.0025)), line([(cx + cw / 2 + w * 0.1, cy0 - w * 0.1), (cx + cw / 2 + w * 0.1, cy0 - w * 0.36)], mw(0.008, 0.0025)),
                   line([(cx - cw / 2 - w * 0.1, cy0 - w * 0.36), (cx + cw / 2 + w * 0.1, cy0 - w * 0.36)], mw(0.008, 0.0025))), '#5a5048', sh=0.1)
    S(cv, union(rect(cx + w * 0.05, cy0 - w * 0.34, cx + w * 0.40, cy0 - w * 0.10), ell(cx + w * 0.40, cy0 - w * 0.22, w * 0.08, w * 0.13)), '#6a6058', bv=0.004, gl=0.4, sh=0.2)
    if rust:
        rng = cv.rng
        st = []
        for _ in range(9):
            x = cx - cw / 2 + cw * rng.random()
            st.append(((x, cy1 - 0.004), (x + 0.002, cy1 + h * (0.04 + 0.12 * rng.random()))))
        cv.over('#8a4a22', lines(st, mw(0.008, 0.003)) * union(shaft, cab) * 0.55)
        cv.over('#9a5428', blur(rect(cx - cw / 2, cy0 - 0.005, cx + cw / 2, cy0 + 0.02), 0.006) * cab * 0.5)
    return shaft


def stork(cv, x, base, s, d=1, fly=False):
    """A white stork: white body, black flight feathers, long red beak and legs. base = feet (standing) / centre (flying)."""
    RED = '#d8401e'
    if fly:
        y = base
        far = poly([(x - d * s * 0.04, y - s * 0.03), (x - d * s * 0.30, y - s * 0.42), (x - d * s * 0.10, y - s * 0.46), (x + d * s * 0.12, y - s * 0.04)])
        S(cv, far, '#e4e4e0', bv=s * 0.02, gl=0.3, sh=0.15, ol=0.45)
        cv.over('#1a1a1a', far * band(-9, y - s * 0.22) * 0.95)
        thin(cv, line([(x - d * s * 0.18, y + s * 0.02), (x - d * s * 0.58, y + s * 0.06)], s * 0.022), RED, sh=0)
        S(cv, ell(x, y, s * 0.24, s * 0.075), '#f8f8f4', bv=s * 0.03, gl=0.4, sh=0.15, ol=0.45)
        S(cv, line([(x + d * s * 0.18, y - s * 0.01), (x + d * s * 0.44, y - s * 0.03)], s * 0.05), '#f8f8f4', bv=s * 0.015, gl=0.3, sh=0.0, ol=0.45)
        S(cv, ell(x + d * s * 0.46, y - s * 0.035, s * 0.045, s * 0.035), '#f8f8f4', bv=s * 0.015, gl=0.3, sh=0.0, ol=0.45)
        thin(cv, poly([(x + d * s * 0.49, y - s * 0.05), (x + d * s * 0.72, y - s * 0.01), (x + d * s * 0.49, y - s * 0.02)]), RED, sh=0)
        near = poly([(x - d * s * 0.10, y + s * 0.0), (x - d * s * 0.02, y + s * 0.40), (x + d * s * 0.20, y + s * 0.44), (x + d * s * 0.12, y + s * 0.02)])
        S(cv, near, '#f4f4f0', bv=s * 0.02, gl=0.3, sh=0.2, ol=0.45)
        cv.over('#1a1a1a', near * band(y + s * 0.22, 9) * 0.95)
        return
    for k in (-0.04, 0.04):
        thin(cv, line([(x + k * s, base - s * 0.45), (x + k * s * 1.4, base)], s * 0.03), RED, sh=0.15)
    body = ell(x, base - s * 0.55, s * 0.22, s * 0.12)
    S(cv, body, '#f6f6f2', bv=s * 0.04, gl=0.3, sh=0.25, ol=0.45)
    cv.over('#1a1a1a', inter(body, poly([(x - d * s * 0.3, base - s * 0.56), (x + d * s * 0.05, base - s * 0.50), (x + d * s * 0.05, base - s * 0.40), (x - d * s * 0.3, base - s * 0.40)])) * 0.95)
    S(cv, line([(x + d * s * 0.14, base - s * 0.60), (x + d * s * 0.18, base - s * 0.86)], s * 0.06), '#f6f6f2', bv=s * 0.02, gl=0.3, sh=0.1, ol=0.45)
    S(cv, ell(x + d * s * 0.19, base - s * 0.88, s * 0.05, s * 0.045), '#f6f6f2', bv=s * 0.02, gl=0.3, sh=0.1, ol=0.45)
    thin(cv, poly([(x + d * s * 0.22, base - s * 0.90), (x + d * s * 0.42, base - s * 0.80), (x + d * s * 0.22, base - s * 0.86)]), RED, sh=0)


def cattle(cv, cx, base, u, d=1, col='#c8c6be', horns='#ece4d0', long_=1.0):
    """A long-horned steer in side view, head a little low (u = body length)."""
    for k, dk in ((0.26, 0.35), (-0.30, 0.35), (0.20, 0), (-0.36, 0)):
        thin(cv, line([(cx + d * k * u, base - u * 0.30), (cx + d * (k + 0.03) * u, base)], u * 0.075), darken(col, dk + 0.1), sh=0.1)
    body = union(ell(cx - d * u * 0.05, base - u * 0.42, u * 0.42, u * 0.17), ell(cx + d * u * 0.22, base - u * 0.46, u * 0.18, u * 0.18),
                 poly([(cx + d * u * 0.34, base - u * 0.58), (cx + d * u * 0.56, base - u * 0.46), (cx + d * u * 0.60, base - u * 0.30), (cx + d * u * 0.46, base - u * 0.32), (cx + d * u * 0.30, base - u * 0.36)]))
    S(cv, body, vgrad(lighten(col, 0.15), darken(col, 0.3), base - u * 0.62, base - u * 0.25), bv=0.012, gl=0.35, sh=0.35)
    cv.over(darken(col, 0.35), inter(body, ell(cx + d * u * 0.50, base - u * 0.40, u * 0.14, u * 0.14)) * 0.5)
    D(cv, ell(cx + d * u * 0.58, base - u * 0.31, u * 0.05, u * 0.04), '#3a3a3a')
    L = long_
    for (bx, by, ex, ey) in ((0.36, 0.54, -0.10, 0.20), (0.44, 0.56, 0.14, 0.22)):
        p0 = (cx + d * u * bx, base - u * by)
        p1 = (cx + d * u * (bx + ex * 0.6 * L), base - u * (by + ey * 0.4 * L))
        p2 = (cx + d * u * (bx + ex * 1.0 * L), base - u * (by + ey * 1.0 * L))
        S(cv, taper([p0, p1, p2], u * 0.045, u * 0.018), horns, bv=0.004, gl=0.5, sh=0.1)
        cv.over('#2a2420', ell(p2[0], p2[1], u * 0.015) * 0.9)
    D(cv, ell(cx + d * u * 0.46, base - u * 0.46, u * 0.02), '#101010')
    thin(cv, line([(cx - d * u * 0.46, base - u * 0.50), (cx - d * u * 0.52, base - u * 0.22)], u * 0.03), darken(col, 0.3), sh=0)


def vapour(cv, x, y, s, n=5, drift=(0.03, -0.04), a=0.75, col='#f4faff'):
    m = Z()
    for i in range(n):
        m = union(m, ell(x + drift[0] * i * s / 0.1, y + drift[1] * i * s / 0.1, s * (0.30 + 0.10 * i), s * (0.22 + 0.07 * i), soft=4.0))
    cv.over(col, m * a)


def ln2_tank(cv, cx, base, w, h, col='#a8b2bc', open_=False):
    """A squat liquid-nitrogen storage tank on castors."""
    top = base - h
    body = union(rrect(cx - w / 2, top + w * 0.08, cx + w / 2, base - w * 0.04, w * 0.14), ell(cx, top + w * 0.1, w / 2, w * 0.12))
    S(cv, body, hgrad(lighten(col, 0.35), darken(col, 0.4), cx - w / 2, cx + w / 2), bv=w * 0.12, gl=0.8, sh=0.4)
    D(cv, rect(cx - w / 2, base - h * 0.42, cx + w / 2, base - h * 0.37) * body, darken(col, 0.2))
    for k in (-0.34, 0.34):
        S(cv, ell(cx + k * w, base - w * 0.03, w * 0.06, w * 0.05), '#2a2e34', bv=0.003, gl=0.3, sh=0.2)
    if open_:
        S(cv, ell(cx, top + w * 0.08, w * 0.30, w * 0.07), '#1e2a34', bv=0.004, sh=0, ol=0.5)
    else:
        S(cv, union(ell(cx, top + w * 0.05, w * 0.30, w * 0.08), rect(cx - w * 0.13, top - w * 0.05, cx + w * 0.13, top + w * 0.06)), '#e8f2f8', bv=0.008, gl=0.8, sh=0.2)
        S(cv, rect(cx - w * 0.05, top - w * 0.12, cx + w * 0.05, top - w * 0.04), '#3a6aa8', bv=0.004, gl=0.5, sh=0.2)
    cv.add('#ffffff', inter(body, band(top, top + w * 0.25)) * 0.3)
    return body


def gantry(cv, x0, x1, base, top, col='#e0a020'):
    """A dockside A-frame crane leg pair with the top beam."""
    for x in (x0, x1):
        S(cv, rect(x - 0.02, top, x + 0.02, base), hgrad(lighten(col, 0.2), darken(col, 0.3), x - 0.02, x + 0.02), bv=0.008, gl=0.4, sh=0.35)
    S(cv, rect(x0 - 0.03, top - 0.04, x1 + 0.03, top + 0.01), col, bv=0.008, gl=0.4, sh=0.35)


def truck(cv, cx, base, L, d=1, col='#b8a878'):
    """A plain 6 x 6 lorry in side view, cab at the front (d)."""
    X = lambda t: cx + d * t * L
    S(cv, rect(min(X(-0.50), X(0.34)), base - L * 0.20, max(X(-0.50), X(0.34)), base - L * 0.12), darken(col, 0.2), bv=0.006, gl=0.3, sh=0.35)
    cab = poly([(X(0.30), base - L * 0.12), (X(0.30), base - L * 0.36), (X(0.44), base - L * 0.36), (X(0.52), base - L * 0.24), (X(0.52), base - L * 0.12)])
    S(cv, cab, vgrad(lighten(col, 0.15), darken(col, 0.2), base - L * 0.36, base - L * 0.12), bv=0.01, gl=0.4, sh=0.35)
    D(cv, poly([(X(0.33), base - L * 0.24), (X(0.33), base - L * 0.33), (X(0.43), base - L * 0.33), (X(0.48), base - L * 0.24)]), '#2a3440', depth=-1)
    for t in (-0.38, -0.22, 0.38):
        wheel(cv, X(t), base - L * 0.07, L * 0.075, col='#2a2a2a', spokes=0, hub='#6a6a60')


def drone_q(cv, cx, cy, s, col='#e8eaee'):
    """A small quadcopter from the side."""
    S(cv, rrect(cx - s * 0.18, cy - s * 0.06, cx + s * 0.18, cy + s * 0.06, s * 0.04), col, bv=s * 0.04, gl=0.6, sh=0.3)
    thin(cv, line([(cx - s * 0.50, cy - s * 0.04), (cx + s * 0.50, cy - s * 0.04)], mw(0.01, 0.004)), '#3a3e46', sh=0.1)
    for k in (-1, 1):
        cv.over('#c8d0d8', ell(cx + k * s * 0.50, cy - s * 0.10, s * 0.22, s * 0.035) * 0.8)
        thin(cv, line([(cx + k * s * 0.50, cy - s * 0.04), (cx + k * s * 0.50, cy - s * 0.10)], mw(0.008, 0.003)), '#3a3e46', sh=0)
    S(cv, ell(cx, cy + s * 0.10, s * 0.06, s * 0.06), '#2a2e36', bv=0.004, gl=0.6, sh=0.2)


def uav(cv, cx, cy, s, col='#9aa0a8'):
    """A fixed-wing training drone seen from a little above and in front: long straight wings, slim body, V tail."""
    wing = poly([(cx - s * 0.50, cy + s * 0.02), (cx - s * 0.46, cy - s * 0.03), (cx + s * 0.46, cy - s * 0.03), (cx + s * 0.50, cy + s * 0.02)])
    for k in (-1, 1):
        S(cv, poly([(cx - s * 0.01, cy - s * 0.02), (cx + k * s * 0.15, cy - s * 0.09), (cx + k * s * 0.17, cy - s * 0.07), (cx + k * s * 0.02, cy + s * 0.0)]), darken(col, 0.12), bv=0.004, gl=0.3, sh=0.2)
    S(cv, wing, vgrad(lighten(col, 0.25), darken(col, 0.15), cy - s * 0.03, cy + s * 0.02), bv=0.006, gl=0.5, sh=0.3)
    S(cv, ell(cx, cy + s * 0.01, s * 0.07, s * 0.06), vgrad(lighten(col, 0.3), darken(col, 0.2), cy - s * 0.05, cy + s * 0.07), bv=s * 0.03, gl=0.6, sh=0.3)
    D(cv, ell(cx, cy + s * 0.05, s * 0.03, s * 0.025), '#1e2a3a')
    cv.over('#2a2e34', ell(cx, cy - s * 0.01, s * 0.11, s * 0.012) * 0.6)


def tank_(cv, cx, base, L, d=1, col='#6a7044'):
    X = lambda t: cx + d * t * L
    tr = rrect(min(X(-0.48), X(0.48)), base - L * 0.18, max(X(-0.48), X(0.48)), base, L * 0.09)
    S(cv, tr, '#3a3630', bv=0.01, gl=0.4, sh=0.4)
    for t in np.linspace(-0.38, 0.38, 6):
        wheel(cv, X(t), base - L * 0.08, L * 0.065, col='#5a5448', spokes=0, hub='#2a2a2a')
    S(cv, poly([(X(-0.50), base - L * 0.17), (X(-0.46), base - L * 0.32), (X(0.38), base - L * 0.32), (X(0.52), base - L * 0.22), (X(0.48), base - L * 0.17)]),
      vgrad(lighten(col, 0.15), darken(col, 0.25), base - L * 0.32, base - L * 0.17), bv=0.012, gl=0.4, sh=0.35)
    S(cv, poly([(X(-0.24), base - L * 0.32), (X(-0.20), base - L * 0.48), (X(0.16), base - L * 0.48), (X(0.22), base - L * 0.32)]), vgrad(lighten(col, 0.2), darken(col, 0.2), base - L * 0.48, base - L * 0.32), bv=0.012, gl=0.45, sh=0.35)
    S(cv, rect(min(X(0.20), X(0.66)), base - L * 0.42, max(X(0.20), X(0.66)), base - L * 0.39), darken(col, 0.35), bv=0.004, gl=0.5, sh=0.3)
    return (X(-0.02), base - L * 0.48)


def beetle(cv, x, y, s, col='#2a7a4a'):
    cv.over('#1a1a1a', union(lines([((x - s * 0.28, y + s * k * 0.2), (x - s * 0.52, y + s * (k * 0.2 + 0.16))) for k in (-1, 0, 1)] +
                                    [((x + s * 0.28, y + s * k * 0.2), (x + s * 0.52, y + s * (k * 0.2 + 0.16))) for k in (-1, 0, 1)] +
                                    [((x - s * 0.06, y - s * 0.58), (x - s * 0.20, y - s * 0.78)), ((x + s * 0.06, y - s * 0.58), (x + s * 0.20, y - s * 0.78))], mw(0.012, 0.003))))
    S(cv, union(ell(x, y, s * 0.30, s * 0.42), ell(x, y - s * 0.48, s * 0.17, s * 0.12)), vgrad(lighten(col, 0.35), darken(col, 0.3), y - s * 0.6, y + s * 0.4), bv=s * 0.1, gl=0.85, sh=0.25, ol=0.5)
    cv.over('#0e1e14', line([(x, y - s * 0.38), (x, y + s * 0.4)], mw(0.008, 0.0018)))


def dna_strand(cv, x, y0, y1, amp, turns, c1='#5ae8ff', c2='#ff8ad8', w=None, glow=True, rungs=True):
    """A vertical double helix from y0 to y1."""
    w = w or mw(0.022, 0.008)
    n = 80
    ys = np.linspace(y0, y1, n)
    ph = np.linspace(0, 2 * math.pi * turns, n)
    a = [(x + amp * math.sin(p), y) for p, y in zip(ph, ys)]
    b = [(x + amp * math.sin(p + math.pi), y) for p, y in zip(ph, ys)]
    if rungs:
        rs = [((x + amp * math.sin(p), y), (x + amp * math.sin(p + math.pi), y)) for p, y in zip(ph[2::5], ys[2::5])]
        cv.over('#e8f4ff', lines(rs, w * 0.45) * 0.7)
    ma, mb = line(a, w), line(b, w)
    if glow:
        cv.glow(union(ma, mb), c1, w * 1.5, 0.6)
    S(cv, mb, c2, bv=w * 0.3, gl=0.6, sh=0.0, ol=0.3)
    S(cv, ma, c1, bv=w * 0.3, gl=0.6, sh=0.0, ol=0.3)


def jag(rng, p0, p1, n=8, amp=0.03):
    pts = [p0]
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy) + 1e-9
    nx, ny = -dy / L, dx / L
    for i in range(1, n):
        t = i / n
        o = (rng.random() - 0.5) * 2 * amp
        pts.append((p0[0] + dx * t + nx * o, p0[1] + dy * t + ny * o))
    pts.append(p1)
    return pts


def life_tree(cx, base, L, depth, ang=90.0, spread=26.0, shrink=0.74, rng=None):
    """Segments (p0, p1, level) and tips of a branching tree, trunk up from (cx, base)."""
    segs, tips = [], []

    def grow(x, y, a, l, dep):
        x2 = x + l * math.cos(math.radians(a))
        y2 = y - l * math.sin(math.radians(a))
        segs.append(((x, y), (x2, y2), dep))
        if dep == 0:
            tips.append((x2, y2, a))
            return
        j = (rng.random() - 0.5) * 10 if rng is not None else 0
        grow(x2, y2, a + spread + j, l * shrink, dep - 1)
        grow(x2, y2, a - spread + j, l * shrink, dep - 1)
    grow(cx, base, ang, L, depth)
    return segs, tips


def tip_sil(kind, x, y, r):
    """Tiny silhouettes at the twig ends: bird | fish | fern | mushroom | microbe."""
    if kind == 'bird':
        return union(ell(x, y, r * 0.55, r * 0.32), ell(x + r * 0.5, y - r * 0.3, r * 0.25), poly([(x - r * 0.2, y - r * 0.1), (x - r * 0.9, y - r * 0.8), (x + r * 0.1, y - r * 0.15)]))
    if kind == 'fish':
        return union(ell(x, y, r * 0.6, r * 0.3), poly([(x - r * 0.5, y), (x - r * 1.0, y - r * 0.35), (x - r * 1.0, y + r * 0.35)]))
    if kind == 'fern':
        return union(line([(x, y + r * 0.6), (x, y - r * 0.8)], r * 0.18), *[ell(x + k * r * 0.3, y - r * 0.6 + r * 0.35 * i, r * 0.32 * (1 - i * 0.15), r * 0.12) for i in range(4) for k in (-1, 1)])
    if kind == 'mushroom':
        return union(ell(x, y - r * 0.2, r * 0.6, r * 0.42) * band(-9, y - r * 0.15), rect(x - r * 0.14, y - r * 0.2, x + r * 0.14, y + r * 0.55))
    return union(ell(x, y, r * 0.42, r * 0.42), *[line([(x, y), (x + r * 0.75 * math.cos(t), y + r * 0.75 * math.sin(t))], r * 0.08) for t in np.linspace(0, 2 * math.pi, 9)[:-1]])


def module_cyl_h(cv, x0, x1, cy, r, col='#f0f0ec', ports=0, ribs=3):
    """A habitat module lying on its side: a white cylinder with domed ends, rib bands and portholes."""
    body = union(rect(x0 + r * 0.4, cy - r, x1 - r * 0.4, cy + r), ell(x0 + r * 0.4, cy, r * 0.4, r), ell(x1 - r * 0.4, cy, r * 0.4, r))
    S(cv, body, vgrad(lighten(col, 0.08), darken(col, 0.3), cy - r, cy + r), bv=r * 0.3, gl=0.6, sh=0.4)
    for t in np.linspace(0.15, 0.85, ribs):
        x = x0 + (x1 - x0) * t
        D(cv, rect(x - r * 0.05, cy - r, x + r * 0.05, cy + r) * body, darken(col, 0.12))
    for i in range(ports):
        x = x0 + (x1 - x0) * (i + 0.5) / ports
        S(cv, ell(x, cy - r * 0.15, r * 0.22, r * 0.22), '#8a9098', bv=0.004, gl=0.5, sh=0.1, ol=0.45)
        D(cv, ell(x, cy - r * 0.15, r * 0.15, r * 0.15), vgrad('#ffe0a0', '#c88a3a', cy - r * 0.3, cy), gl=0.6)
    return body


def stand(cv, x, cy, r, base, col='#5a6068'):
    for k in (-1, 1):
        S(cv, poly([(x + k * r * 0.6, cy + r * 0.6), (x + k * r * 0.9, base), (x + k * r * 0.7, base), (x + k * r * 0.4, cy + r * 0.7)]), col, bv=0.004, gl=0.3, sh=0.3)
    S(cv, rect(x - r * 1.0, base - 0.012, x + r * 1.0, base), darken(col, 0.1), bv=0.003, gl=0.3, sh=0.3)


def clock_face(cv, x, y, r):
    S(cv, ell(x, y, r, r), '#2a2e34', bv=r * 0.1, gl=0.5, sh=0.35)
    D(cv, ell(x, y, r * 0.86, r * 0.86), '#f4f4ee')
    tk = [((x + r * 0.72 * math.cos(t), y + r * 0.72 * math.sin(t)), (x + r * 0.82 * math.cos(t), y + r * 0.82 * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 13)[:-1]]
    cv.over('#2a2a2a', lines(tk, max(r * 0.06, mw(0.008, 0.003))))
    cv.over('#2a2a2a', union(line([(x, y), (x + r * 0.35, y - r * 0.35)], r * 0.09), line([(x, y), (x - r * 0.05, y - r * 0.65)], r * 0.06)))
    cv.over('#c82a2a', line([(x, y), (x + r * 0.6, y + r * 0.3)], r * 0.03))


def mars_mock(cv, x0, x1, top, base, rng, nrocks=8):
    m = poly([(x0, base), (x0 + (x1 - x0) * 0.06, top), (x1 - (x1 - x0) * 0.04, top + (base - top) * 0.1), (x1, base)])
    cv.over(vgrad('#d8784a', '#9a3e22', top, base), m)
    tex(cv, m, 0.25, 40)
    for _ in range(nrocks):
        x, y = x0 + (x1 - x0) * (0.1 + 0.8 * rng.random()), top + (base - top) * (0.3 + 0.6 * rng.random())
        r = (base - top) * (0.05 + 0.08 * rng.random())
        S(cv, blobm(x, y, r * 1.3, r * 0.8, rng, 0.3, 7), '#7a3a26', bv=r * 0.3, gl=0.3, sh=0.3, ol=0.45)
    return m


# ===================================================================================== ordinary buildings
@building(ERA, 'lab')
def hz_nanofabrication_cleanroom(cv):
    """A worker in a white bunny suit at a yellow-lit bench, a wafer under the probe."""
    room(cv, '#f4e49a', '#d8b850', 0.74, '#e8e2cc', '#b8ae90')
    cv.over('#c8a440', lines([((x, 0.0), (x, 0.20)) for x in np.arange(XL, XR, 0.08)] + [((XL, 0.20), (XR, 0.20))], mw(0.006, 0.002)) * 0.5)
    cv.over('#fff6c8', ells([(x, 0.10, 0.03, 0.012) for x in np.arange(XL + 0.04, XR, 0.16)]) * 0.9)
    cv.glow(band(0.0, 0.22), '#ffe070', 0.05, 0.3)
    # the bench and the probe station
    S(cv, rect(0.40, 0.60, 0.97, 0.66), '#e8eaec', bv=0.008, gl=0.6, sh=0.4)
    S(cv, rect(0.44, 0.66, 0.92, 0.92), vgrad('#c8ccd0', '#8a9096', 0.66, 0.92), bv=0.01, gl=0.3, sh=0.35)
    D(cv, rect(0.48, 0.70, 0.88, 0.88), '#b0b6bc', depth=-1)
    S(cv, rect(0.80, 0.22, 0.86, 0.60), hgrad('#d8dce0', '#7a8088', 0.80, 0.86), bv=0.01, gl=0.5, sh=0.35)
    S(cv, poly([(0.86, 0.26), (0.66, 0.30), (0.66, 0.36), (0.86, 0.34)]), '#c8ccd2', bv=0.008, gl=0.5, sh=0.35)
    S(cv, rect(0.62, 0.30, 0.70, 0.46), hgrad('#e8eaee', '#8a9098', 0.62, 0.70), bv=0.01, gl=0.6, sh=0.3)
    S(cv, poly([(0.64, 0.46), (0.68, 0.46), (0.67, 0.52), (0.65, 0.52)]), '#3a3e44', bv=0.003, gl=0.5, sh=0.2)
    wy = 0.585
    S(cv, ell(0.66, wy, 0.15, 0.035), '#8a9098', bv=0.006, gl=0.5, sh=0.3)
    wm = ell(0.66, wy - 0.008, 0.13, 0.026)
    S(cv, wm, hgrad('#c8a8ff', '#5ad8e8', 0.53, 0.79), bv=0.008, gl=0.9, sh=0.0, ol=0.4)
    cv.over('#5a4aa8', lines([((x, wy - 0.03), (x, wy + 0.02)) for x in np.arange(0.55, 0.78, 0.025)] + [((0.53, wy - 0.008), (0.79, wy - 0.008))], mw(0.005, 0.0015)) * wm * 0.6)
    glowdot(cv, 0.66, 0.55, mw(0.016, 0.006), '#fff6c0', 0.8)
    # the worker in the bunny suit, hood, mask and goggles
    P = figure(cv, 0.26, 0.95, 0.70, d=1, pose='work', coat='#f6f6f4', legs='#eeeeec', skin=SKINS[1], hat='hair')
    hx, hy = P['h']
    S(cv, ell(hx, hy, 0.075, 0.08), '#f8f8f6', bv=0.02, gl=0.4, sh=0.2, ol=0.5)
    D(cv, rrect(hx - 0.035, hy - 0.035, hx + 0.065, hy + 0.0, 0.015), '#3a4a6a', gl=0.8)
    D(cv, rrect(hx - 0.025, hy + 0.01, hx + 0.06, hy + 0.05, 0.015), '#e4ecf4')
    cv.over('#ffffff', line([(hx - 0.02, hy - 0.025), (hx + 0.02, hy - 0.028)], mw(0.008, 0.003)) * 0.6)
    S(cv, union(ell(P['a1'][1][0], P['a1'][1][1], 0.025, 0.02), ell(P['a2'][1][0], P['a2'][1][1], 0.025, 0.02)), '#5a8ad8', bv=0.006, gl=0.5, sh=0.2)


@building(ERA, 'interior')
def hz_remote_pilot_school(cv):
    """A ground control station: two screens and a stick; a grey training drone on its stand behind."""
    room(cv, '#d8c8a0', '#a89870', 0.62, '#8a8478', '#5a564e')
    cv.over('#c8b88c', lines([((x, 0.0), (x, 0.62)) for x in np.arange(XL, XR, 0.12)], mw(0.006, 0.002)) * 0.4)
    S(cv, rect(0.46, 0.38, 0.54, 0.62), '#4a4e56', bv=0.006, gl=0.3, sh=0.3)
    S(cv, rect(0.38, 0.60, 0.62, 0.63), '#3a3e46', bv=0.004, gl=0.3, sh=0.3)
    uav(cv, 0.50, 0.30, 0.82, col='#a0a6ae')
    # the console
    S(cv, poly([(0.04, 0.70), (0.96, 0.70), (0.98, 0.98), (0.02, 0.98)]), vgrad('#7a8088', '#3a3e46', 0.70, 0.98), bv=0.01, gl=0.3, sh=0.4)
    S(cv, rect(0.03, 0.68, 0.97, 0.72), '#9aa0a8', bv=0.006, gl=0.5, sh=0.35)
    for (x0, x1, kind) in ((0.08, 0.47, 'cam'), (0.53, 0.92, 'map')):
        m = screen(cv, x0, 0.44, x1, 0.70, scr='#0e2a58', glow='#4aa8ff')
        if kind == 'cam':
            cv.over(vgrad('#6aa8e8', '#b8d8f0', 0.45, 0.56), m * band(0.44, 0.56))
            cv.over(vgrad('#c8b070', '#8a7448', 0.56, 0.70), m * band(0.56, 0.72))
            cv.over('#e8f4ff', union(line([(0.22, 0.57), (0.33, 0.57)], mw(0.008, 0.003)), line([(0.275, 0.52), (0.275, 0.62)], mw(0.008, 0.003))) * 0.8)
        else:
            cv.over('#3a8ad8', lines([((x, 0.45), (x, 0.69)) for x in np.arange(0.56, 0.91, 0.04)] + [((0.54, y), (0.91, y)) for y in np.arange(0.47, 0.69, 0.04)], mw(0.004, 0.0015)) * m * 0.6)
            cv.over('#ffd84a', curve([(0.58, 0.66), (0.66, 0.54), (0.76, 0.60), (0.86, 0.50)], mw(0.012, 0.004)) * m)
            glowdot(cv, 0.86, 0.50, mw(0.016, 0.006), '#ffd84a', 0.9)
    # the stick
    S(cv, ell(0.50, 0.90, 0.10, 0.035), '#2a2e34', bv=0.008, gl=0.4, sh=0.35)
    S(cv, taper([(0.50, 0.89), (0.52, 0.78)], 0.035, 0.03), '#3a3e46', bv=0.01, gl=0.5, sh=0.3)
    S(cv, ell(0.522, 0.77, 0.034, 0.03), '#2a2e34', bv=0.01, gl=0.6, sh=0.2)
    glowdot(cv, 0.53, 0.755, mw(0.01, 0.004), '#ff6a3a', 0.8)


@building(ERA, 'lab')
def hz_flight_recorder_laboratory(cv):
    """A battered orange flight recorder with its cylindrical beacon on a white bench under a lamp."""
    room(cv, '#5a6a7a', '#34404c', 0.66, '#f2f2f0', '#c8ccd0')
    cv.over('#4a5866', lines([((XL, y), (XR, y)) for y in np.arange(0.06, 0.66, 0.1)], mw(0.006, 0.002)) * 0.5)
    S(cv, line([(0.04, 0.02), (0.20, 0.14), (0.36, 0.08)], mw(0.022, 0.008)), '#c8ccd2', bv=0.006, gl=0.5, sh=0.3)
    S(cv, poly([(0.30, 0.06), (0.46, 0.10), (0.42, 0.20), (0.28, 0.16)]), '#d8dce0', bv=0.008, gl=0.6, sh=0.3)
    cv.add('#fff4d8', blur(poly([(0.36, 0.18), (0.44, 0.20), (0.98, 0.76), (0.20, 0.76)]), 0.03) * 0.3)
    lightpool(cv, 0.52, 0.68, 0.45, '#fff8e0', 0.35)
    OR = '#f07818'
    S(cv, rect(0.12, 0.70, 0.90, 0.76), hgrad(OR, darken(OR, 0.3), 0.12, 0.90), bv=0.008, gl=0.4, sh=0.4)          # the mounting tray
    for x in (0.16, 0.86):
        D(cv, ell(x, 0.73, 0.012, 0.012), '#3a3a3a')
    body = rrect(0.30, 0.34, 0.86, 0.70, 0.03)                                                          # the memory unit
    S(cv, body, vgrad(lighten(OR, 0.2), darken(OR, 0.25), 0.34, 0.70), bv=0.02, gl=0.5, sh=0.45)
    cv.over(darken(OR, 0.35), lines([((x, 0.36), (x, 0.50)) for x in np.arange(0.34, 0.84, 0.045)], mw(0.012, 0.004)) * body * 0.7)
    D(cv, rect(0.30, 0.55, 0.86, 0.60) * body, '#f4f4f0', gl=0.6)
    D(cv, rect(0.30, 0.62, 0.86, 0.645) * body, '#f4f4f0', gl=0.6)
    rng = cv.rng
    for _ in range(9):                                                                                   # scuffs and dents
        x, y = 0.32 + 0.52 * rng.random(), 0.36 + 0.32 * rng.random()
        cv.over('#5a3418', blobm(x, y, 0.02 + 0.02 * rng.random(), 0.008 + 0.01 * rng.random(), rng, 0.4, 7) * body * 0.45)
    cv.over('#2a1a10', lines([((0.62, 0.38), (0.70, 0.44)), ((0.40, 0.66), (0.46, 0.62))], mw(0.008, 0.003)) * 0.6)
    S(cv, rrect(0.10, 0.50, 0.32, 0.64, 0.03), hgrad('#d8dce2', '#7a8088', 0.10, 0.32), bv=0.02, gl=0.7, sh=0.35)    # the beacon
    S(cv, ell(0.10, 0.57, 0.022, 0.07), '#9aa0a8', bv=0.008, gl=0.6, sh=0.2)
    for x in (0.17, 0.24):
        D(cv, rect(x, 0.50, x + 0.012, 0.64), '#5a6068')
    S(cv, rect(0.84, 0.48, 0.92, 0.58), '#3a3e44', bv=0.006, gl=0.5, sh=0.3)                              # the connector


@building(ERA, 'lab')
def hz_protein_engineering_laboratory(cv):
    """A glowing ribbon model of a folded protein above a rack of sample tubes."""
    room(cv, '#e8f0f6', '#b8c8d8', 0.70, '#f4f6f8', '#c8d0d8')
    cv.over('#1a2a48', rrect(0.06, 0.06, 0.94, 0.62, 0.04) * 0.92)
    cv.glow(rrect(0.06, 0.06, 0.94, 0.62, 0.04), '#5ac8e8', 0.02, 0.3)
    MAG, TEAL = '#ff4ab8', '#2ad8c8'
    # loops
    loop = curve([(0.16, 0.50), (0.22, 0.30), (0.34, 0.18), (0.50, 0.22), (0.58, 0.40), (0.70, 0.46), (0.82, 0.34), (0.80, 0.16), (0.66, 0.14)], mw(0.016, 0.006))
    cv.over('#c8d8e8', loop * 0.9)
    # the helix: a coiled ribbon
    hx0, hx1, hy, amp = 0.20, 0.56, 0.42, 0.10
    n = 90
    xs = np.linspace(hx0, hx1, n)
    ph = np.linspace(0, 2 * math.pi * 3.5, n)
    back, front = [], []
    for i in range(n - 1):
        p0 = (xs[i], hy + amp * math.sin(ph[i]))
        p1 = (xs[i + 1], hy + amp * math.sin(ph[i + 1]))
        (front if math.cos(ph[i]) > 0 else back).append((p0, p1))
    cv.over(darken(MAG, 0.4), lines(back, mw(0.03, 0.012)))
    fm = lines(front, mw(0.04, 0.015))
    cv.glow(fm, MAG, 0.03, 0.6)
    S(cv, fm, MAG, bv=0.01, gl=0.8, sh=0.1, ol=0.4)
    # the beta strands as broad arrows
    for (x0, y0, x1, y1) in ((0.60, 0.52, 0.86, 0.40), (0.84, 0.30, 0.60, 0.24), (0.62, 0.14, 0.86, 0.10)):
        a = math.atan2(y1 - y0, x1 - x0)
        nx, ny = -math.sin(a), math.cos(a)
        w = 0.035
        hx_, hy_ = x1 - math.cos(a) * 0.06, y1 - math.sin(a) * 0.06
        arr = poly([(x0 + nx * w, y0 + ny * w), (hx_ + nx * w, hy_ + ny * w), (hx_ + nx * w * 1.9, hy_ + ny * w * 1.9), (x1, y1), (hx_ - nx * w * 1.9, hy_ - ny * w * 1.9), (hx_ - nx * w, hy_ - ny * w), (x0 - nx * w, y0 - ny * w)])
        cv.glow(arr, TEAL, 0.025, 0.5)
        S(cv, arr, vgrad(lighten(TEAL, 0.3), darken(TEAL, 0.2), min(y0, y1) - 0.05, max(y0, y1) + 0.05), bv=0.01, gl=0.7, sh=0.1, ol=0.45)
    # the rack of tubes
    S(cv, rect(0.10, 0.76, 0.90, 0.92), vgrad('#f4f6f8', '#b8c0c8', 0.76, 0.92), bv=0.01, gl=0.4, sh=0.4)
    caps = (TEAL, MAG, '#f8d24a', TEAL, MAG, '#8a7aff', TEAL, MAG)
    for i, x in enumerate(np.linspace(0.16, 0.84, 8)):
        S(cv, rrect(x - 0.025, 0.64, x + 0.025, 0.80, 0.02), vgrad('#f4fbff', '#c8dce8', 0.64, 0.80), bv=0.008, gl=0.7, sh=0.2, ol=0.45)
        cv.over(lighten(caps[i], 0.2), rect(x - 0.02, 0.72, x + 0.02, 0.79) * 0.6)
        S(cv, rect(x - 0.03, 0.62, x + 0.03, 0.66), caps[i], bv=0.006, gl=0.6, sh=0.2)
    D(cv, rect(0.10, 0.80, 0.90, 0.82), '#9aa4ae')


@building(ERA, 'industrial')
def hz_digital_print_works(cv):
    """A wide-format printer feeding out a bright poster in cyan, magenta, yellow and black."""
    room(cv, '#8a8e94', '#5a5e64', 0.80, '#6a6e74', '#3a3e44')
    cv.over('#7a7e84', lines([((x, 0.0), (x, 0.80)) for x in np.arange(XL, XR, 0.1)], mw(0.006, 0.002)) * 0.5)
    for x in (0.12, 0.88):                                                                               # legs
        S(cv, rect(x - 0.025, 0.40, x + 0.025, 0.90), hgrad('#5a5e66', '#2a2e34', x - 0.025, x + 0.025), bv=0.008, gl=0.3, sh=0.35)
        S(cv, rect(x - 0.07, 0.88, x + 0.07, 0.92), '#2a2e34', bv=0.004, gl=0.3, sh=0.3)
    S(cv, rect(0.04, 0.18, 0.96, 0.40), vgrad('#f0f2f4', '#a8aeb4', 0.18, 0.40), bv=0.02, gl=0.6, sh=0.45)   # the body
    S(cv, rect(0.04, 0.16, 0.96, 0.22), '#3a3e46', bv=0.008, gl=0.5, sh=0.3)
    S(cv, rect(0.78, 0.22, 0.94, 0.30), '#2a2e36', bv=0.006, gl=0.5, sh=0.2)
    cv.over('#5ab0ff', rect(0.80, 0.235, 0.92, 0.285) * 0.8)
    for i, c in enumerate(('#00b4e8', '#e8288a', '#f8d81a', '#1a1a1a')):
        D(cv, rect(0.08 + i * 0.05, 0.25, 0.12 + i * 0.05, 0.31), c, gl=0.5)
    D(cv, rect(0.06, 0.36, 0.94, 0.39), '#1a1c20', depth=-1)
    # the poster: CMYK bands, curling at the foot
    pm = union(rect(0.14, 0.375, 0.86, 0.82), ell(0.50, 0.82, 0.36, 0.05))
    cols = ('#00b4e8', '#e8288a', '#f8d81a', '#1a1a1a', '#00b4e8', '#e8288a', '#f8d81a')
    ys = np.linspace(0.40, 0.87, len(cols) + 1)
    S(cv, pm, '#f8f8f6', bv=0.01, gl=0.3, sh=0.45, ol=0.45)
    for i, c in enumerate(cols):
        band_m = poly([(0.10, ys[i] + 0.06), (0.90, ys[i] - 0.06), (0.90, ys[i + 1] - 0.06), (0.10, ys[i + 1] + 0.06)])
        cv.over(c, band_m * pm * 0.95)
    cv.mul(blur(band(0.79, 0.88) * pm, 0.01), 0.25)
    cv.add('#ffffff', rect(0.14, 0.375, 0.20, 0.82) * pm * 0.15)
    S(cv, union(ell(0.50, 0.88, 0.37, 0.03)), '#e8e8e4', bv=0.008, gl=0.5, sh=0.4)


@building(ERA, 'interior')
def hz_parcel_sorting_hub(cv):
    """Brown parcels riding a curving conveyor past a red scanner arch."""
    room(cv, '#9aa8b8', '#6a7888', 0.56, '#9a9ea4', '#5a5e64')
    cv.over('#4a5868', lines([((x, 0.0), (x + 0.1, 0.18)) for x in np.arange(XL, XR, 0.12)] + [((XL, 0.18), (XR, 0.18)), ((XL, 0.04), (XR, 0.04))], mw(0.008, 0.003)) * 0.7)
    cv.over('#fffbe8', ells([(x, 0.22, 0.035, 0.01) for x in np.arange(XL + 0.06, XR, 0.2)]) * 0.9)
    for (x0, y0) in ((0.04, 0.30), (0.62, 0.32)):                                                       # racking far behind
        S(cv, rect(x0, y0, x0 + 0.30, 0.56), '#4a6a8a', bv=0.004, sh=0.2, ol=0.3)
        for y in np.arange(y0 + 0.06, 0.56, 0.08):
            cv.over('#b08a5a', union(*[rect(x0 + 0.02 + k * 0.07, y - 0.04, x0 + 0.07 + k * 0.07, y) for k in range(4)]) * 0.85)
    path = [(-0.10, 0.58), (0.20, 0.60), (0.48, 0.66), (0.66, 0.76), (0.78, 0.90), (0.84, 1.05)]
    pts = bez3(path[0], (0.30, 0.58), (0.80, 0.64), path[-1], 40)
    ws = np.linspace(0.06, 0.20, len(pts))
    belt = union(*[line([pts[i], pts[i + 1]], ws[i]) for i in range(len(pts) - 1)])
    rails = union(*[line([pts[i], pts[i + 1]], ws[i] * 1.25) for i in range(len(pts) - 1)])
    S(cv, rails, '#8a9098', bv=0.008, gl=0.5, sh=0.45)
    S(cv, belt, vgrad('#4a4e54', '#2a2e34', 0.56, 1.0), bv=0.004, gl=0.2, sh=0.0, ol=0.4)
    cv.over('#5a5e66', lines([((pts[i][0] - ws[i] * 0.5, pts[i][1] + ws[i] * 0.1), (pts[i][0] + ws[i] * 0.5, pts[i][1] - ws[i] * 0.1)) for i in range(0, len(pts), 2)], mw(0.006, 0.002)) * belt * 0.7)
    # the scanner arch over the belt
    i = 17
    ax, ay = pts[i]
    aw = ws[i] * 1.6
    for k in (-1, 1):
        S(cv, rect(ax + k * aw / 2 - 0.025, ay - 0.30, ax + k * aw / 2 + 0.025, ay + 0.04), hgrad('#e8402a', '#8a1a10', ax + k * aw / 2 - 0.025, ax + k * aw / 2 + 0.025), bv=0.01, gl=0.5, sh=0.4)
    S(cv, rect(ax - aw / 2 - 0.04, ay - 0.36, ax + aw / 2 + 0.04, ay - 0.27), vgrad('#f0503a', '#a8241a', ay - 0.36, ay - 0.27), bv=0.012, gl=0.6, sh=0.4)
    cv.glow(rect(ax - aw / 2, ay - 0.27, ax + aw / 2, ay - 0.255), '#ff6a5a', 0.02, 0.8)
    cv.add('#ff4a3a', blur(poly([(ax - aw / 2, ay - 0.26), (ax + aw / 2, ay - 0.26), (ax + aw / 2, ay + 0.02), (ax - aw / 2, ay + 0.02)]), 0.01) * 0.12)
    # parcels along the belt
    for j, (k, sc) in enumerate(((5, 0.75), (12, 1.0), (23, 1.35), (32, 1.7))):
        x, y = pts[k]
        s = 0.13 * sc
        parcel(cv, x, y - s * 0.35, s, col=('#c8945a', '#b8844a', '#d0a066', '#c08a50')[j], label=True)


@building(ERA, 'desert', tod='noon', horizon=0.60)
def hz_directed_energy_test_range(cv):
    """A flat-panel microwave emitter on a lorry aimed at a target drone on a mast across a desert range."""
    rng = cv.rng
    for (x, s) in ((0.40, 0.012), (0.56, 0.010), (0.70, 0.008)):                                         # range markers
        S(cv, rect(x - 0.004, 0.62 - s * 3, x + 0.004, 0.62), '#e8e0d0', bv=0.002, sh=0.2, ol=0.3)
        cv.over('#d84a2a', rect(x - 0.004, 0.62 - s * 3, x + 0.004, 0.62 - s * 2))
    thin(cv, line([(0.82, 0.64), (0.82, 0.30)], mw(0.016, 0.006)), '#8a8a88', sh=0.2)
    for k in (-1, 1):
        cv.over('#6a6a68', line([(0.82, 0.36), (0.82 + k * 0.08, 0.64)], mw(0.006, 0.002)) * 0.7)
    drone_q(cv, 0.82, 0.26, 0.20, col='#d84a2a')
    # the beam: arcs of microwave fronts
    for i, r in enumerate(np.linspace(0.10, 0.44, 6)):
        a = arc(0.42, 0.46, r, r * 0.9, -40, 15, mw(0.016, 0.006))
        cv.glow(a, '#5ab8ff', 0.02, 0.5 - i * 0.05)
        cv.over('#bfe6ff', a * (0.85 - i * 0.08))
    truck(cv, 0.32, 0.86, 0.62, d=1, col='#b8a878')
    # the emitter panel on its mount
    S(cv, rect(0.18, 0.62, 0.30, 0.70), '#7a7058', bv=0.006, gl=0.3, sh=0.3)
    panel = poly([(0.14, 0.30), (0.40, 0.38), (0.40, 0.64), (0.14, 0.60)])
    S(cv, panel, vgrad('#d8d0b0', '#8a8466', 0.30, 0.64), bv=0.012, gl=0.5, sh=0.4)
    cv.over('#5a5844', lines([((0.14 + 0.26 * t, 0.30 + 0.08 * t), (0.14 + 0.26 * t, 0.60 + 0.04 * t)) for t in np.linspace(0.12, 0.88, 6)] +
                             [((0.14, 0.30 + 0.30 * t), (0.40, 0.38 + 0.26 * t)) for t in np.linspace(0.15, 0.85, 5)], mw(0.006, 0.002)) * panel * 0.7)
    cv.add('#5ab8ff', panel * 0.08)
    cv.over('#e8d8a8', blur(band(0.86, 0.90), 0.01) * 0.3)


@building(ERA, 'lab')
def hz_lunar_simulant_laboratory(cv):
    """A glass box of grey powdery soil, a small wheeled rover test model leaving tracks in it."""
    room(cv, '#e0e6ec', '#a8b0b8', 0.50, '#c8ccd0', '#8a9096')
    S(cv, ell(0.20, 0.20, 0.10, 0.10), rgrad(0.17, 0.17, 0.14, '#f4f4f0', '#9a9a96'), bv=0.02, gl=0.4, sh=0.3)    # a lunar photograph on the wall
    for (x, y, r) in ((0.18, 0.18, 0.02), (0.23, 0.23, 0.015), (0.16, 0.24, 0.012)):
        D(cv, ell(x, y, r, r), '#8a8a86', depth=-1)
    # the box in perspective
    T = [(0.18, 0.40), (0.82, 0.40), (0.98, 0.62), (0.02, 0.62)]
    soil_top = poly(T)
    S(cv, poly([(0.02, 0.62), (0.98, 0.62), (0.98, 0.86), (0.02, 0.86)]), vgrad('#9a9a98', '#5a5a58', 0.62, 0.86), bv=0.004, gl=0.2, sh=0.45, ol=0.5)
    tex(cv, rect(0.02, 0.62, 0.98, 0.86), 0.3, 60)
    cv.over(vgrad('#b8b8b4', '#8a8a86', 0.40, 0.62), soil_top)
    tex(cv, soil_top, 0.25, 70)
    rng = cv.rng
    for _ in range(14):
        x, y = 0.15 + 0.7 * rng.random(), 0.42 + 0.18 * rng.random()
        r = 0.006 + 0.012 * rng.random() * (y - 0.3) * 3
        cv.over('#6a6a68', ring(x, y, r * 1.3, r * 0.6, mw(0.006, 0.002)) * 0.4)
    # wheel tracks curving to the rover
    for off in (-0.035, 0.035):
        tr = [(0.06 + off * 0.3, 0.61 + off), (0.22, 0.57 + off * 0.8), (0.36, 0.55 + off * 0.6), (0.46, 0.545 + off * 0.5)]
        cv.over('#4a4a48', curve(tr, mw(0.03, 0.011)) * soil_top * 0.75)
        cv.over('#e0e0dc', curve([(x, y - 0.008) for (x, y) in tr], mw(0.008, 0.003)) * soil_top * 0.6)
    # the rover model
    rx, rb = 0.62, 0.58
    for x in (rx - 0.15, rx, rx + 0.15):
        wheel(cv, x, rb - 0.03, 0.05, col='#3a3e44', spokes=6, hub='#c8ccd2')
    S(cv, rect(rx - 0.19, rb - 0.15, rx + 0.19, rb - 0.06), vgrad('#f4f4f2', '#b8bcc0', rb - 0.15, rb - 0.06), bv=0.01, gl=0.6, sh=0.35)
    S(cv, rect(rx - 0.16, rb - 0.19, rx + 0.03, rb - 0.15), '#2a4a9a', bv=0.005, gl=0.7, sh=0.2)
    cv.over('#8aa8e8', lines([((rx - 0.16 + 0.038 * k, rb - 0.19), (rx - 0.16 + 0.038 * k, rb - 0.15)) for k in range(1, 5)], mw(0.006, 0.002)) * 0.6)
    thin(cv, line([(rx + 0.11, rb - 0.15), (rx + 0.11, rb - 0.29)], mw(0.016, 0.006)), '#c8ccd2', sh=0.2)
    S(cv, rect(rx + 0.07, rb - 0.34, rx + 0.17, rb - 0.27), '#e8e8e6', bv=0.005, gl=0.5, sh=0.2)
    D(cv, ell(rx + 0.12, rb - 0.305, 0.018, 0.018), '#1a2230')
    # the glass walls: a faint blue pane, bold edges and highlights
    pane = poly([(0.02, 0.36), (0.18, 0.16), (0.82, 0.16), (0.98, 0.36), (0.98, 0.86), (0.02, 0.86)])
    cv.over('#bfe4ff', pane * 0.10)
    gl = '#e8f8ff'
    for seg in (((0.18, 0.40), (0.18, 0.16)), ((0.82, 0.40), (0.82, 0.16)), ((0.02, 0.86), (0.02, 0.36)), ((0.98, 0.86), (0.98, 0.36)),
                ((0.02, 0.36), (0.98, 0.36)), ((0.18, 0.16), (0.82, 0.16)), ((0.02, 0.36), (0.18, 0.16)), ((0.98, 0.36), (0.82, 0.16))):
        cv.over('#6a8aa8', line(list(seg), mw(0.020, 0.007)) * 0.6)
        cv.over(gl, line(list(seg), mw(0.010, 0.004)) * 0.95)
    cv.add('#ffffff', poly([(0.06, 0.84), (0.12, 0.84), (0.24, 0.38), (0.18, 0.38)]) * 0.18)
    cv.add('#ffffff', poly([(0.86, 0.84), (0.89, 0.84), (0.95, 0.40), (0.92, 0.40)]) * 0.14)
    S(cv, rect(0.0, 0.86, 1.0, 0.92), '#7a8088', bv=0.006, gl=0.3, sh=0.4)


@building(ERA, 'lab')
def hz_precision_medicine_clinic(cv):
    """A doctor's tablet showing a double helix beside a pill box with a few chosen pills."""
    room(cv, '#e8f4f2', '#b8d4d0', 0.60, '#f4f6f6', '#c8d4d4')
    tab = rot(rrect(0.08, 0.10, 0.58, 0.82, 0.04), -8, 0.33, 0.46)
    S(cv, tab, '#2a3038', bv=0.012, gl=0.6, sh=0.45)
    scr = rot(rrect(0.115, 0.14, 0.545, 0.78, 0.015), -8, 0.33, 0.46)
    cv.over(vgrad('#f4fbfa', '#d0ecea', 0.1, 0.8), scr)
    dna_strand(cv, 0.33, 0.20, 0.72, 0.09, 2.2, c1='#1aa8a0', c2='#f08a2a', glow=False)
    cv.over('#1aa8a0', lines([((0.15, 0.76), (0.28, 0.74))], mw(0.012, 0.004)) * scr * 0.6)
    # the pill box: seven lidded cells, two open with orange pills
    S(cv, rrect(0.50, 0.66, 0.96, 0.84, 0.015), vgrad('#f4f8f8', '#c0d0d0', 0.66, 0.84), bv=0.01, gl=0.5, sh=0.45)
    for i in range(4):
        x0 = 0.52 + i * 0.11
        cell = rect(x0, 0.68, x0 + 0.095, 0.82)
        if i in (1, 2):
            D(cv, cell, '#dfe8e8', depth=-1)
            for (dx, dy) in ((0.03, 0.76), (0.065, 0.735)) if i == 1 else ((0.045, 0.75),):
                S(cv, rrect(x0 + dx - 0.022, dy - 0.012, x0 + dx + 0.022, dy + 0.012, 0.012), hgrad('#ffa040', '#e06a10', x0 + dx - 0.022, x0 + dx + 0.022), bv=0.006, gl=0.8, sh=0.2)
            S(cv, rect(x0, 0.60, x0 + 0.095, 0.675), '#1aa8a0', bv=0.004, gl=0.6, sh=0.25)
        else:
            D(cv, cell, '#2ab8b0', gl=0.5)
    S(cv, ell(0.82, 0.92, 0.04, 0.02), hgrad('#ffa040', '#e06a10', 0.78, 0.86), bv=0.006, gl=0.8, sh=0.3)
    S(cv, rrect(0.64, 0.895, 0.74, 0.935, 0.02), hgrad('#ffffff', '#1aa8a0', 0.64, 0.74), bv=0.006, gl=0.8, sh=0.3)


@building(ERA, 'night', tod='night')
def hz_pulsed_power_works(cv):
    """A ring of tall capacitor tanks around a central hub, thin lightning arcs crackling across."""
    room(cv, '#14101e', '#0a0812', 0.50, '#2a2836', '#0e0c14')
    cv.add('#6a3aff', blur(ell(0.5, 0.40, 0.5, 0.25), 0.08) * 0.25)
    rng = cv.rng
    cx, cy, rx, ry = 0.50, 0.62, 0.42, 0.16
    D(cv, ell(cx, cy, rx + 0.05, ry + 0.03), '#2a2a3a', depth=-1)
    cv.add('#8a5aff', ell(cx, cy, rx * 0.8, ry * 0.8) * 0.12)
    angs = [a for a in range(0, 360, 30)]
    tanks = sorted([(cy + ry * math.sin(math.radians(a)), cx + rx * math.cos(math.radians(a))) for a in angs])
    H = 0.30
    tops = []

    def tank_at(x, y):
        sc = 0.75 + 0.35 * (y - (cy - ry)) / (2 * ry)
        w, h = 0.05 * sc, H * sc
        S(cv, union(rect(x - w, y - h, x + w, y), ell(x, y, w, w * 0.35)), hgrad('#d8dce6', '#4a4e5a', x - w, x + w), bv=w * 0.4, gl=0.7, sh=0.4)
        S(cv, ell(x, y - h, w, w * 0.35), '#b8bcc8', bv=0.004, gl=0.6, sh=0.0, ol=0.45)
        S(cv, rect(x - w * 0.3, y - h - w * 0.5, x + w * 0.3, y - h), '#8a8e9a', bv=0.003, gl=0.6, sh=0.2)
        D(cv, rect(x - w, y - h * 0.5, x + w, y - h * 0.45), '#5a5e6a')
        tops.append((x, y - h - w * 0.5))
    for (y, x) in tanks:
        if y < cy:
            tank_at(x, y)
    S(cv, union(rect(cx - 0.07, cy - 0.40, cx + 0.07, cy), ell(cx, cy, 0.07, 0.025)), hgrad('#e8eaf2', '#4a4e5a', cx - 0.07, cx + 0.07), bv=0.02, gl=0.7, sh=0.45)   # the hub
    S(cv, ell(cx, cy - 0.40, 0.10, 0.035), '#c8ccd8', bv=0.008, gl=0.8, sh=0.3)
    hub = (cx, cy - 0.41)
    arcs = Z()
    for (tx, ty) in tops:
        arcs = union(arcs, line(jag(rng, hub, (tx, ty), 9, 0.025), mw(0.008, 0.003)))
    for _ in range(4):
        a = rng.random() * math.pi
        arcs = union(arcs, line(jag(rng, hub, (cx + math.cos(a) * 0.40, cy - 0.20 - math.sin(a) * 0.30), 8, 0.03), mw(0.006, 0.0025)))
    cv.glow(arcs, '#b06aff', 0.03, 0.9)
    cv.over('#f4e8ff', arcs)
    for (y, x) in tanks:
        if y >= cy:
            tank_at(x, y)
    glowdot(cv, hub[0], hub[1], mw(0.03, 0.012), '#e8d0ff', 0.95)


@building(ERA, 'lab')
def hz_composite_testing_laboratory(cv):
    """A carbon-fibre coupon clamped in a testing machine, a diamond-tipped indenter above it, a red-needled gauge."""
    room(cv, '#d8dee4', '#a0a8b0', 0.84, '#8a9096', '#5a6066')
    ST = '#b8c0c8'
    for x in (0.18, 0.82):
        S(cv, rect(x - 0.035, 0.08, x + 0.035, 0.86), hgrad(lighten(ST, 0.25), darken(ST, 0.4), x - 0.035, x + 0.035), bv=0.012, gl=0.7, sh=0.4)
    S(cv, rect(0.08, 0.10, 0.92, 0.22), vgrad('#5a7aa8', '#2a4a7a', 0.10, 0.22), bv=0.015, gl=0.5, sh=0.45)   # the crosshead
    S(cv, rect(0.08, 0.76, 0.92, 0.90), vgrad('#5a7aa8', '#2a4a7a', 0.76, 0.90), bv=0.015, gl=0.5, sh=0.45)   # the base
    S(cv, rect(0.46, 0.22, 0.54, 0.40), hgrad('#e8ecf0', '#7a8088', 0.46, 0.54), bv=0.01, gl=0.7, sh=0.3)    # the load cell and the indenter
    S(cv, rect(0.48, 0.40, 0.52, 0.50), hgrad('#d8dce0', '#6a7078', 0.48, 0.52), bv=0.006, gl=0.7, sh=0.3)
    gem = poly([(0.47, 0.50), (0.53, 0.50), (0.50, 0.555)])
    cv.glow(gem, '#bfefff', 0.015, 0.6)
    S(cv, gem, hgrad('#ffffff', '#8ad0f0', 0.47, 0.53), bv=0.004, gl=0.9, sh=0.1, ol=0.45)
    for x in (0.28, 0.72):                                                                                 # the supports
        S(cv, poly([(x - 0.06, 0.76), (x + 0.06, 0.76), (x + 0.02, 0.62), (x - 0.02, 0.62)]), '#8a9098', bv=0.006, gl=0.5, sh=0.35)
    coupon = rect(0.20, 0.56, 0.80, 0.62)
    S(cv, coupon, vgrad('#4a4e56', '#141418', 0.56, 0.62), bv=0.006, gl=0.8, sh=0.4)
    cv.over('#5a5e68', union(*[rect(x, 0.56, x + 0.018, 0.59) if int((x - 0.20) / 0.018) % 2 else rect(x, 0.59, x + 0.018, 0.62) for x in np.arange(0.20, 0.80, 0.018)]) * coupon * 0.7)
    for x in (0.20, 0.80):                                                                                 # clamps
        S(cv, rect(x - 0.05, 0.53, x + 0.05, 0.65), '#d8a030', bv=0.008, gl=0.6, sh=0.35)
        D(cv, ell(x, 0.555, 0.012, 0.012), '#5a4a2a')
    # the dial gauge on the right column
    S(cv, ell(0.86, 0.44, 0.10, 0.10), '#3a3e46', bv=0.012, gl=0.6, sh=0.4)
    D(cv, ell(0.86, 0.44, 0.08, 0.08), '#f8f8f4')
    cv.over('#2a2a2a', lines([((0.86 + 0.065 * math.cos(t), 0.44 + 0.065 * math.sin(t)), (0.86 + 0.075 * math.cos(t), 0.44 + 0.075 * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 17)[:-1]], mw(0.008, 0.003)))
    S(cv, line([(0.86, 0.44), (0.80, 0.39)], mw(0.016, 0.006)), '#e0281e', bv=0.003, gl=0.5, sh=0.15, ol=0.35)
    D(cv, ell(0.86, 0.44, 0.012, 0.012), '#2a2a2a')


@building(ERA, 'sea', tod='day', horizon=0.46, water='#2a6a98')
def hz_electromagnetic_catapult_works(cv):
    """A long flat catapult track on a carrier deck with a glowing shuttle, a jet poised at its end."""
    S(cv, poly([(0.80, 0.70), (0.82, 0.36), (0.96, 0.36), (0.98, 0.70)]), vgrad('#a8aeb6', '#6a7078', 0.36, 0.70), bv=0.008, gl=0.3, sh=0.35)   # the island
    D(cv, rect(0.83, 0.40, 0.95, 0.45), '#1e2a38', depth=-1)
    thin(cv, line([(0.89, 0.36), (0.89, 0.20)], mw(0.014, 0.005)), '#5a6068', sh=0.1)
    thin(cv, line([(0.85, 0.25), (0.93, 0.25)], mw(0.012, 0.004)), '#5a6068', sh=0.1)
    deck = poly([(XL, 0.66), (XR, 0.66), (XR, 0.80), (XL, 0.80)])
    cv.over(vgrad('#8a9098', '#5e646c', 0.66, 0.80), deck)
    cv.over('#f4f0e0', lines([((x, 0.775), (x + 0.06, 0.775)) for x in np.arange(XL, XR, 0.12)], mw(0.010, 0.004)) * 0.6)
    S(cv, poly([(XL, 0.80), (XR, 0.80), (XR, 1.02), (XL, 1.02)]), vgrad('#5a6068', '#2a2e34', 0.80, 1.0), bv=0.004, gl=0.1, sh=0.3)
    cv.over('#3a3e44', lines([((x, 0.82), (x, 1.02)) for x in np.arange(XL, XR, 0.1)], mw(0.006, 0.002)) * 0.5)
    track = rect(0.02, 0.715, 0.99, 0.745)
    D(cv, track, '#1e2228', depth=-1)
    cv.glow(rect(0.02, 0.724, 0.99, 0.736), '#3ab8ff', 0.025, 0.9)
    cv.over('#bfeaff', rect(0.02, 0.726, 0.99, 0.734) * 0.95)
    cv.over('#1e2228', union(*[rect(x, 0.72, x + 0.007, 0.742) for x in np.arange(0.05, 0.99, 0.055)]) * 0.8)
    S(cv, poly([(0.04, 0.72), (0.08, 0.50), (0.12, 0.50), (0.14, 0.72)]), vgrad('#b8bec6', '#7a8088', 0.5, 0.72), bv=0.006, gl=0.3, sh=0.3)   # the blast deflector raised
    aircraft(cv, 0.42, 0.55, 0.66, kind='jet', d=1, col='#d8dce4')
    for x in (0.30, 0.62):
        thin(cv, line([(x, 0.60), (x, 0.70)], mw(0.016, 0.006)), '#3a3e44', sh=0.1)
        S(cv, ell(x, 0.705, 0.018, 0.018), '#2a2a2a', bv=0.004, sh=0.1)
    thin(cv, line([(0.62, 0.66), (0.66, 0.72)], mw(0.012, 0.004)), '#3a3e44', sh=0.1)       # the launch bar to the shuttle
    S(cv, rect(0.62, 0.70, 0.72, 0.725), '#e8f6ff', bv=0.004, gl=0.8, sh=0.2)                  # the shuttle
    cv.glow(rect(0.62, 0.70, 0.72, 0.725), '#5ac8ff', 0.035, 1.0)


@building(ERA, 'lab')
def hz_neuroprosthetics_clinic(cv):
    """A cochlear implant with its coiled electrode lead beside the outline of a human ear."""
    room(cv, '#f8eeee', '#e0c8cc', 0.88, '#f4f0f0', '#d8c8cc')
    PINK = '#f0b4b0'
    ear = curve([(0.66, 0.84), (0.60, 0.76), (0.62, 0.64), (0.56, 0.52), (0.54, 0.36), (0.60, 0.20), (0.74, 0.12), (0.86, 0.18), (0.92, 0.34), (0.90, 0.52),
                 (0.84, 0.64), (0.80, 0.76), (0.74, 0.86), (0.66, 0.84)], 0.03)
    body = poly([(0.66, 0.84), (0.60, 0.76), (0.62, 0.64), (0.56, 0.52), (0.54, 0.36), (0.60, 0.20), (0.74, 0.12), (0.86, 0.18), (0.92, 0.34), (0.90, 0.52), (0.84, 0.64), (0.80, 0.76), (0.74, 0.86)])
    S(cv, union(body, ear), vgrad(lighten(PINK, 0.15), darken(PINK, 0.12), 0.12, 0.86), bv=0.03, gl=0.3, sh=0.35, ol=0.45)
    S(cv, curve([(0.80, 0.24), (0.84, 0.36), (0.80, 0.50), (0.72, 0.60), (0.70, 0.70)], mw(0.03, 0.012)), lighten(PINK, 0.12), bv=0.01, gl=0.4, sh=0.2, ol=0.35)
    D(cv, ell(0.66, 0.52, 0.035, 0.05), darken(PINK, 0.35), depth=-1)
    D(cv, curve([(0.62, 0.30), (0.70, 0.22), (0.80, 0.22)], mw(0.02, 0.008)), darken(PINK, 0.18), depth=-1)
    # the implant: coil disc, magnet, stimulator body, lead with its coiled electrode
    TI = '#a8aeb8'
    lead = bez3((0.30, 0.60), (0.36, 0.86), (0.56, 0.80), (0.62, 0.58), 30)
    S(cv, line(lead, mw(0.016, 0.006)), '#e8e4e0', bv=0.004, gl=0.6, sh=0.2, ol=0.45)
    sp = [(0.635 + (0.012 + 0.004 * t) * math.cos(t * 1.2), 0.56 - 0.01 * t + (0.012 + 0.004 * t) * math.sin(t * 1.2)) for t in np.linspace(0, 9, 40)]
    S(cv, line(sp, mw(0.012, 0.004)), '#e8e4e0', bv=0.003, gl=0.6, sh=0.1, ol=0.4)
    S(cv, ell(0.24, 0.30, 0.17, 0.17), vgrad('#f4f4f2', '#c8ccd0', 0.13, 0.47), bv=0.03, gl=0.6, sh=0.4)
    cv.over('#c87a3a', union(*[ring(0.24, 0.30, r, r, mw(0.008, 0.003)) for r in (0.09, 0.115, 0.14)]) * 0.7)
    S(cv, ell(0.24, 0.30, 0.055, 0.055), hgrad('#e8ecf0', '#5a6068', 0.19, 0.29), bv=0.015, gl=0.8, sh=0.2)
    S(cv, rrect(0.20, 0.46, 0.40, 0.62, 0.05), hgrad(lighten(TI, 0.3), darken(TI, 0.35), 0.20, 0.40), bv=0.025, gl=0.8, sh=0.4)
    D(cv, ell(0.25, 0.50, 0.02, 0.012), '#ffffff', gl=0.8)


@building(ERA, 'lab')
def hz_dna_barcoding_laboratory(cv):
    """A strip of coloured DNA bands like a barcode over a beetle and a leaf on a lab tray."""
    room(cv, '#e6ecf0', '#b4bec8', 0.44, '#e8ecee', '#b8c0c6')
    S(cv, rrect(0.06, 0.10, 0.94, 0.36, 0.02), '#fbfbf8', bv=0.01, gl=0.4, sh=0.4)
    rng = cv.rng
    x = 0.10
    cols = ('#2aa83a', '#2a5ad8', '#1a1a1a', '#e0302a')
    while x < 0.89:
        w = 0.012 + 0.022 * rng.random()
        w = min(w, 0.90 - x)
        cv.over(cols[int(rng.random() * 4)], rect(x, 0.14, x + w * 0.8, 0.32))
        x += w
    # the tray
    S(cv, poly([(0.10, 0.48), (0.90, 0.48), (0.98, 0.92), (0.02, 0.92)]), vgrad('#f4f6f8', '#c8d0d8', 0.48, 0.92), bv=0.02, gl=0.6, sh=0.45)
    D(cv, poly([(0.14, 0.52), (0.86, 0.52), (0.92, 0.88), (0.08, 0.88)]), '#e8eef2', depth=-1)
    S(cv, line([(0.62, 0.84), (0.84, 0.58)], mw(0.014, 0.005)), '#4a7a2a', bv=0.003, sh=0.2)
    leaf(cv, 0.72, 0.68, 0.34, col='#4aa83a', ang=48)
    beetle(cv, 0.34, 0.72, 0.24, col='#2a8a6a')
    thin(cv, union(line([(0.34, 0.47), (0.34, 0.37)], mw(0.008, 0.003)), line([(0.70, 0.50), (0.70, 0.37)], mw(0.008, 0.003))), '#8a9aa8', sh=0)


@building(ERA, 'country', tod='day', horizon=0.64)
def hz_crop_editing_station(cv):
    """Rows of tomato plants in a greenhouse, one ripe tomato before a glowing DNA strand."""
    room(cv, '#dff0f6', '#c8e2ea', 0.62, '#8a7a5a', '#5a4a34')
    cv.over('#b8d8c8', band(0.50, 0.62) * 0.6)
    gl = lines([((0.5, -0.1), (x, 0.62)) for x in np.arange(XL - 0.5, XR + 0.6, 0.18)] + [((XL, y), (XR, y)) for y in (0.08, 0.20, 0.34)], mw(0.008, 0.003))
    cv.over('#f8fcfc', gl * 0.8)
    VP = (0.5, 0.52)
    rows_x = (-0.55, -0.15, 0.25, 0.75, 1.15, 1.55)
    rng = cv.rng
    for rx in rows_x:                                                                                       # plant rows converging
        for t in np.linspace(0.0, 1.0, 9)[::-1]:
            x = VP[0] + (rx - VP[0]) * t
            y = VP[1] + (1.02 - VP[1]) * t
            s = 0.05 + 0.20 * t
            if t < 0.08:
                continue
            S(cv, blobm(x, y - s * 0.7, s * 0.28, s * 0.65, rng, 0.25, 9), vgrad('#5aa83a', '#2a6a2a', y - s * 1.3, y), bv=s * 0.1, gl=0.2, sh=0.2, ol=0.4)
            for _ in range(2):
                glowdot(cv, x + (rng.random() - 0.5) * s * 0.35, y - s * (0.4 + 0.6 * rng.random()), s * 0.05, '#e8402a', 0.3)
    dna_strand(cv, 0.62, 0.10, 0.70, 0.08, 2.2, c1='#5af0ff', c2='#a8ff8a')
    # the ripe tomato in front
    tx, ty, tr = 0.40, 0.72, 0.20
    S(cv, ell(tx, ty, tr * 1.1, tr * 0.95), rgrad(tx - tr * 0.4, ty - tr * 0.45, tr * 1.8, '#ff7a5a', '#a81a10'), bv=tr * 0.3, gl=0.9, sh=0.45)
    cv.over('#c8281e', union(*[arc(tx, ty, tr * f, tr * 0.95, 200, 340, mw(0.008, 0.003)) for f in (0.4, 0.8)]) * 0.4)
    cal = star(tx, ty - tr * 0.88, tr * 0.32, 5, 0.35)
    S(cv, cal, '#3a8a2a', bv=0.006, gl=0.4, sh=0.2)
    S(cv, line([(tx, ty - tr * 0.9), (tx + 0.02, ty - tr * 1.2)], mw(0.016, 0.006)), '#3a7a2a', bv=0.004, sh=0.1)


@building(ERA, 'desert', tod='day', horizon=0.56)
def hz_live_virtual_training_range(cv):
    """A tank on desert ground under a translucent grid of network lines linked to a simulator dome."""
    CY = '#4af0ff'
    grid = lines([((0.5, 0.56), (x, 1.05)) for x in np.arange(XL - 1.5, XR + 1.6, 0.2)] + [((XL, y), (XR, y)) for y in (0.60, 0.66, 0.75, 0.88)], mw(0.006, 0.002))
    cv.over(CY, grid * band(0.56, 1.02) * 0.35)
    dome = arc(0.5, 0.56, 0.62, 0.44, 180, 360, mw(0.006, 0.002))
    sky_grid = union(dome, arc(0.5, 0.56, 0.42, 0.30, 180, 360, mw(0.006, 0.002)), *[line([(0.5, 0.12), (0.5 + 0.62 * math.cos(math.radians(a)), 0.56 + 0.44 * math.sin(math.radians(a)))], mw(0.006, 0.002)) for a in range(195, 350, 25)])
    cv.over(CY, sky_grid * 0.3)
    # the simulator dome building
    dx, db, dr = 0.78, 0.62, 0.15
    S(cv, rect(dx - dr * 1.1, db - 0.04, dx + dr * 1.1, db), '#c8c0b0', bv=0.004, gl=0.3, sh=0.3)
    dm = ell(dx, db - 0.04, dr, dr * 0.9) * band(-9, db - 0.04)
    S(cv, dm, rgrad(dx - dr * 0.4, db - dr, dr * 1.8, '#ffffff', '#a8b0b8'), bv=dr * 0.2, gl=0.6, sh=0.35)
    cv.over('#8a96a4', union(*[arc(dx, db - 0.04, dr * f, dr * 0.9, 180, 360, mw(0.006, 0.002)) for f in (0.35, 0.7)], arc(dx, db - 0.04 - dr * 0.45, dr * 0.8, dr * 0.12, 0, 360, mw(0.006, 0.002))) * dm * 0.7)
    tx, ty = tank_(cv, 0.34, 0.86, 0.58, d=1, col='#6a7044')
    nodes = [(tx, ty - 0.06), (0.50, 0.30), (dx, db - dr * 0.9 - 0.04), (0.20, 0.22), (0.66, 0.18)]
    links = [(nodes[0], nodes[1]), (nodes[1], nodes[2]), (nodes[1], nodes[3]), (nodes[1], nodes[4]), (nodes[4], nodes[2])]
    lk = lines(links, mw(0.012, 0.004))
    cv.glow(lk, CY, 0.02, 0.8)
    cv.over('#dffcff', lk * 0.9)
    for (x, y) in nodes:
        glowdot(cv, x, y, mw(0.02, 0.008), CY, 0.95)


@building(ERA, 'harbour', tod='day', horizon=0.40, water='#1e6a9a')
def hz_subsea_vehicle_yard(cv):
    """A yellow box-shaped underwater robot with lights and two arms, hanging from a crane over the dock."""
    q = band(0.82, 1.02)
    S(cv, q, '#a8a296', bv=0.01, sh=0.3, ol=0.4)
    cv.over('#e8c020', lines([((x, 0.83), (x + 0.05, 0.83)) for x in np.arange(XL, XR, 0.1)], mw(0.012, 0.004)) * 0.8)
    for x in (0.10, 0.92):
        S(cv, rect(x - 0.025, 0.06, x + 0.025, 0.86), hgrad('#f0a830', '#a86a10', x - 0.025, x + 0.025), bv=0.01, gl=0.5, sh=0.4)
    S(cv, rect(0.06, 0.04, 0.96, 0.10), vgrad('#f0a830', '#a86a10', 0.04, 0.10), bv=0.01, gl=0.5, sh=0.4)
    S(cv, rect(0.46, 0.10, 0.56, 0.14), '#3a3e44', bv=0.004, gl=0.4, sh=0.3)
    thin(cv, line([(0.51, 0.14), (0.51, 0.26)], mw(0.012, 0.004)), '#2a2a2a', sh=0.1)
    S(cv, poly([(0.48, 0.26), (0.54, 0.26), (0.53, 0.30), (0.49, 0.30)]), '#d8402a', bv=0.003, gl=0.5, sh=0.2)
    for k in (-1, 1):
        cv.over('#2a2a2a', line([(0.51, 0.29), (0.51 + k * 0.20, 0.34)], mw(0.008, 0.003)))
    YL = '#f8c818'
    S(cv, rect(0.28, 0.34, 0.74, 0.46), vgrad(lighten(YL, 0.2), darken(YL, 0.2), 0.34, 0.46), bv=0.012, gl=0.6, sh=0.4)    # buoyancy block
    fr = rect(0.30, 0.46, 0.72, 0.64)
    D(cv, fr, '#2a2e34', depth=-1)
    cv.over('#c8ccd2', union(rect(0.30, 0.46, 0.32, 0.64), rect(0.70, 0.46, 0.72, 0.64), rect(0.30, 0.62, 0.72, 0.64), rect(0.30, 0.54, 0.72, 0.555)))
    for (x, y) in ((0.40, 0.50), (0.60, 0.50)):                                                               # thrusters
        S(cv, ell(x, y, 0.045, 0.03), '#1a1a1e', bv=0.006, gl=0.4, sh=0.2)
    for x in (0.36, 0.66):                                                                                   # lights
        glowdot(cv, x, 0.585, mw(0.024, 0.009), '#fff8d0', 0.95)
    for (k, x0, el, hand_) in ((-1, 0.36, (0.30, 0.70), (0.42, 0.74)), (1, 0.66, (0.76, 0.70), (0.84, 0.80))):     # the two arms
        S(cv, line([(x0, 0.62), el], mw(0.026, 0.01)), '#c8ccd2', bv=0.006, gl=0.6, sh=0.3)
        S(cv, line([el, hand_], mw(0.022, 0.009)), '#c8ccd2', bv=0.006, gl=0.6, sh=0.3)
        S(cv, ell(el[0], el[1], 0.018, 0.018), '#3a3e44', bv=0.004, gl=0.5, sh=0.1)
        thin(cv, union(line([hand_, (hand_[0] - 0.025, hand_[1] + 0.04)], mw(0.012, 0.004)), line([hand_, (hand_[0] + 0.025, hand_[1] + 0.04)], mw(0.012, 0.004))), '#3a3e44', sh=0.1)
    cv.over('#ffffff', line([(0.30, 0.355), (0.72, 0.355)], mw(0.008, 0.003)) * 0.4)


# ===================================================================================== World Wonders (+ the gene bank)
def _flyspeck_room(cv):
    room(cv, '#14244a', '#0c1630', 0.72, '#2a2420', '#14100e')
    # the wall of screens
    xs = [(-0.22, 0.06), (0.08, 0.40), (0.42, 0.74), (0.76, 0.98), (1.00, 1.22)]
    for i, (x0, x1) in enumerate(xs):
        m = screen(cv, x0, 0.08, x1, 0.46, scr='#071a14' if i != 2 else '#0a1630', glow='#3aff9a' if i != 2 else '#6ab0ff')
        if i == 2:
            cv.over('#20305a', m)
            ball_pyramid(cv, (x0 + x1) / 2, 0.42, 0.034, 4)
        else:
            text_lines(cv, m, x0 + 0.03, 0.12, x1 - 0.03, 0.42, 10)
            if i == 3:
                tick(cv, (x0 + x1) / 2 + 0.05, 0.36, 0.07)
    # the whiteboard of hexagons, left, beneath
    wb = rect(-0.24, 0.50, 0.08, 0.70)
    S(cv, wb, '#eef0f2', bv=0.006, gl=0.3, sh=0.3)
    hexgrid(cv, wb, -0.22, 0.52, 0.06, 0.68, 0.025, '#2a4a8a', 0.002)
    cv.over('#c83a2a', curve([(-0.18, 0.66), (-0.10, 0.56), (0.0, 0.62)], 0.003) * 0.8)
    # the table
    S(cv, rect(0.04, 0.70, 1.10, 0.75), '#6a4a30', bv=0.006, gl=0.4, sh=0.4)
    S(cv, rect(0.06, 0.75, 1.08, 0.98), vgrad('#4a3424', '#2a1c14', 0.75, 0.98), bv=0.006, gl=0.2, sh=0.3)
    books_stack(cv, 0.18, 0.705, 0.14, 6)
    books_stack(cv, 0.30, 0.705, 0.12, 4)
    S(cv, ell(0.92, 0.70, 0.10, 0.03) * band(0.68, 9), '#e8e4dc', bv=0.006, gl=0.5, sh=0.4)
    for (x, y) in ((0.86, 0.665), (0.92, 0.66), (0.98, 0.665), (0.89, 0.635), (0.95, 0.635), (0.92, 0.61)):
        orange_fruit(cv, x, y, 0.024)
    ball_pyramid(cv, 0.58, 0.705, 0.03, 4)
    figure(cv, 1.12, 0.98, 0.30, d=-1, pose='point', coat='#3a4a6a', legs='#2a2a30', skin=SKINS[1])
    figure(cv, -0.10, 0.98, 0.28, d=1, pose='stand', coat='#6a3a3a', legs='#2a2a30', skin=SKINS[3], hat='bun')


@wonder(ERA, 'interior', people='none')
def hz_flyspeck_project(cv):
    if not ICON:
        _flyspeck_room(cv)
        return
    cv.fill(vgrad('#0c1838', '#1a2c5e', 0.0, 1.0))
    m = screen(cv, 0.46, 0.08, 0.94, 0.50, scr='#071a14', glow='#3aff9a')
    text_lines(cv, m, 0.50, 0.12, 0.90, 0.46, 6, w=0.012)
    tick(cv, 0.72, 0.30, 0.20)
    S(cv, rect(-0.02, 0.86, 1.02, 1.02), vgrad('#5a3a26', '#2a1c12', 0.86, 1.0), bv=0.006, gl=0.3, sh=0.3)
    ball_pyramid(cv, 0.38, 0.88, 0.072, 4)


def _green_belt(cv):
    rng = cv.rng
    W = not ICON
    if W:
        lake = poly([(XL, 0.50), (0.10, 0.49), (0.24, 0.505), (0.08, 0.53), (XL, 0.53)])
        cv.over(vgrad('#9ac8e8', '#5a98c8', 0.49, 0.53), lake)
        K.hills(cv, 0.56, '#7aa070', 0.03)
    # the green corridor winding away: a band of forest over the farmland
    pts = [(0.62, 0.50), (0.48, 0.56), (0.62, 0.64), (0.30, 0.76), (0.50, 0.92), (0.30, 1.05)] if ICON else \
          [(0.86, 0.52), (0.60, 0.56), (0.82, 0.62), (0.40, 0.70), (0.70, 0.84), (0.36, 1.05)]
    path = [tuple(p) for p in bez3(pts[0], pts[1], pts[2], pts[3], 20)] + [tuple(p) for p in bez3(pts[3], pts[4], pts[4], pts[5], 20)][1:]
    if W:                                                    # the corridor as three layers of merged crowns (cheap)
        for lay in range(3):
            pines, rounds, trunks = Z(), Z(), []
            for i in range(len(path) - 1):
                t = i / (len(path) - 1)
                if int(t * 3) != lay and not (lay == 2 and t >= 1):
                    continue
                x, y = path[i]
                w = 0.04 + 0.34 * t
                for _ in range(3):
                    ox, sz = (rng.random() - 0.5) * w, 0.05 + 0.17 * t
                    bx, by = x + ox, y + 0.012 * rng.random()
                    trunks.append(((bx, by), (bx, by - sz * 0.4)))
                    if rng.random() < 0.4:
                        pines = union(pines, poly([(bx - sz * 0.30, by - sz * 0.15), (bx, by - sz * 1.15), (bx + sz * 0.30, by - sz * 0.15)]))
                    else:
                        rounds = union(rounds, ell(bx, by - sz * 0.62, sz * 0.30, sz * 0.36), ell(bx - sz * 0.16, by - sz * 0.48, sz * 0.2, sz * 0.2), ell(bx + sz * 0.16, by - sz * 0.48, sz * 0.2, sz * 0.2))
            if trunks:
                cv.over('#5a4630', lines(trunks, 0.004 + 0.004 * lay))
            S(cv, pines, vgrad('#3a6a3a', '#1e4024', 0.45, 1.0), bv=0.008, gl=0.2, sh=0.25, ol=0.4)
            S(cv, rounds, vgrad(('#6a9a4a', '#4a8a3a', '#3a7a32')[lay], '#2a5a2a', 0.45, 1.0), bv=0.012, gl=0.25, sh=0.25, ol=0.4)
    for i in range(len(path) - 1 if ICON else 0):
        t = i / (len(path) - 1)
        w = 0.03 + 0.30 * t
        x, y = path[i]
        for _ in range(2):
            ox = (rng.random() - 0.5) * w
            r = 0.01 + 0.05 * t
            c = ('#2a6a2a', '#3a7a32', '#4a8a3a', '#2f5a2c')[int(rng.random() * 4)]
            S(cv, blobm(x + ox, y - r * 0.5, r * 1.2, r, rng, 0.3, 8), vgrad(lighten(c, 0.2), darken(c, 0.2), y - r * 1.5, y), bv=r * 0.2, gl=0.2, sh=0.25, ol=0.35)
    # heather in front
    for _ in range(10 if ICON else 26):
        x, y = XL + (XR - XL) * rng.random() if W else rng.random(), 0.80 + 0.18 * rng.random()
        r = 0.02 + 0.03 * rng.random()
        S(cv, blobm(x, y, r * 1.6, r * 0.6, rng, 0.35, 8), vgrad('#b87ac0', '#7a4a8a', y - r, y + r), bv=r * 0.2, gl=0.2, sh=0.2, ol=0.35)


@wonder(ERA, 'country', tod='day', horizon=0.52, ground='#8aa858', people='none', clouds=0.4)
def hz_european_green_belt(cv):
    _green_belt(cv)
    rng = cv.rng
    if ICON:
        for (x, b, h, l) in ((0.84, 0.80, 0.42, 0.02), (0.92, 0.84, 0.34, -0.02), (0.36, 0.86, 0.30, -0.01)):
            birch(cv, x, b, h, w=0.022, lean=l)
        watchtower(cv, 0.62, 0.86, 0.66, 0.10)
        cv.over('#3a7a2a', union(*[ell(0.60 + 0.03 * math.sin(k * 2.1), 0.84 - 0.05 * k, 0.03, 0.02) for k in range(5)]) * 0.9)
        for (x, a, t) in ((0.12, 8, 0.72), (0.24, -14, 0.76), (0.36, 4, 0.80)):
            S(cv, rot(rect(x - 0.016, t, x + 0.016, 0.97), a, x, 0.97), '#8a6a4a', bv=0.005, gl=0.2, sh=0.3)
        cv.over('#5a5a5a', curve([(0.10, 0.80), (0.20, 0.83), (0.30, 0.84), (0.40, 0.86)], mw(0.008, 0.003)) * 0.8)
        return
    # splash: the old patrol track as a path of perforated slabs gone to grass, broken fence posts, the tower, storks, hikers
    track = poly([(0.10, 1.02), (0.36, 1.02), (0.56, 0.70), (0.62, 0.62), (0.60, 0.62), (0.50, 0.70)])
    cv.over('#a8a890', track * 0.85)
    cv.over('#7a9a50', lines([((0.18 + 0.4 * t, 1.02 - 0.4 * t), (0.30 + 0.3 * t, 1.02 - 0.4 * t)) for t in np.linspace(0.0, 0.9, 14)], 0.003) * track * 0.6)
    for i, x in enumerate(np.arange(XL + 0.03, 0.40, 0.07)):
        a = (rng.random() - 0.5) * 30
        h = 0.10 + 0.05 * rng.random() if i % 3 else 0.05
        S(cv, rot(rect(x - 0.006, 0.66 - h, x + 0.006, 0.66), a, x, 0.66), '#8a7258', bv=0.003, gl=0.2, sh=0.3)
    cv.over('#6a6a66', curve([(XL, 0.58), (0.0, 0.585), (0.2, 0.60), (0.36, 0.62)], 0.0015) * 0.6)
    for (x, b, h, l) in ((0.86, 0.72, 0.36, 0.02), (0.94, 0.74, 0.30, -0.02), (1.04, 0.70, 0.40, 0.01), (1.14, 0.76, 0.32, -0.01), (0.58, 0.72, 0.22, 0.0)):
        birch(cv, x, b, h, w=0.014, lean=l)
    watchtower(cv, 0.76, 0.74, 0.52, 0.07)
    S(cv, blobm(0.74, 0.72, 0.10, 0.04, rng, 0.3, 9), '#3a7a2a', bv=0.006, gl=0.2, sh=0.3)
    for (x, b, s, d) in ((0.40, 0.90, 0.20, 1), (0.46, 0.86, 0.19, 1)):
        figure(cv, x, b, s, d=d, pose='walk', coat=('#c84a2a' if x < 0.42 else '#2a6a8a'), legs='#3a3a44', skin=SKINS[1])
    stork(cv, 0.12, 0.92, 0.16, d=1)
    stork(cv, 0.20, 0.22, 0.26, d=-1, fly=True)
    for (x, b, h) in ((1.18, 0.98, 0.40), (-0.18, 0.98, 0.42)):
        birch(cv, x, b, h, w=0.02, lean=0.01)


def _brain_hall(cv):
    room(cv, '#dfe6ec', '#b8c4ce', 0.76, '#c8ccd0', '#8a9096')
    # windows at both sides: the lake and the mountains
    for (x0, x1) in ((XL, 0.04), (0.96, XR)):
        win = rect(x0, 0.06, x1, 0.62)
        cv.over(vgrad('#8ab8e4', '#dceaf4', 0.06, 0.40), win)
        mt = poly([(x0, 0.40), (x0 + 0.08, 0.26), (x0 + 0.14, 0.34), (x0 + 0.22, 0.22), (x1, 0.36), (x1, 0.44), (x0, 0.44)]) * win
        cv.over('#8a96a8', mt)
        cv.over('#f4f8fc', poly([(x0 + 0.20, 0.25), (x0 + 0.22, 0.22), (x0 + 0.25, 0.26)]) * win)
        cv.over(vgrad('#7aa0b8', '#5a8098', 0.44, 0.62), band(0.44, 0.62) * win)
        cv.over('#eef4f8', lines([((x, 0.06), (x, 0.62)) for x in np.arange(x0, x1, 0.08)] + [((x0, 0.34), (x1, 0.34))], 0.004) * 0.9)
    # the wall screen
    m = screen(cv, 0.06, 0.06, 0.94, 0.62, scr='#04102a', bezel='#1a1e26', glow='#3a8aff', b=0.01)
    cv.add('#1a3a8a', blur(ell(0.5, 0.34, 0.3, 0.2), 0.06) * m * 0.5)
    brain_net(cv, 0.52, 0.34, 0.62, 170, sparks=14)
    # racks behind the glass at the sides, a bench with a microscope
    for x0 in (XL + 0.02, 0.98):
        S(cv, rect(x0, 0.50, x0 + 0.24, 0.76), '#2a2e36', bv=0.004, gl=0.2, sh=0.3)
        rng = cv.rng
        for _ in range(26):
            glowdot(cv, x0 + 0.02 + 0.2 * rng.random(), 0.52 + 0.22 * rng.random(), 0.003, ('#5aff8a', '#5ab8ff')[int(rng.random() * 2)], 0.8)
        cv.add('#dff0ff', rect(x0, 0.50, x0 + 0.24, 0.76) * 0.12)
    S(cv, rect(0.86, 0.80, 1.20, 0.84), '#eef0f2', bv=0.004, gl=0.4, sh=0.3)
    S(cv, rect(0.88, 0.84, 0.90, 0.98), '#8a9096', bv=0.002, sh=0.2)
    S(cv, rect(1.16, 0.84, 1.18, 0.98), '#8a9096', bv=0.002, sh=0.2)
    S(cv, rect(1.00, 0.72, 1.03, 0.80), '#3a3e46', bv=0.003, gl=0.4, sh=0.3)
    S(cv, poly([(1.00, 0.72), (1.05, 0.66), (1.07, 0.68), (1.03, 0.74)]), '#e8eaee', bv=0.003, gl=0.5, sh=0.3)
    S(cv, rect(0.97, 0.78, 1.09, 0.80), '#e8eaee', bv=0.003, gl=0.5, sh=0.3)
    for (x, d, c, p) in ((0.24, 1, '#f4f4f2', 'point'), (0.34, -1, '#2a4a7a', 'stand'), (0.62, 1, '#f4f4f2', 'stand'), (0.74, -1, '#6a4a6a', 'hold'), (1.06, -1, '#f4f4f2', 'work')):
        figure(cv, x, 0.96, 0.30, d=d, pose=p, coat=c, legs='#2a2e3a', skin=SKINS[int(x * 10) % 5])


@wonder(ERA, 'interior', people='none')
def hz_human_brain_project(cv):
    if not ICON:
        _brain_hall(cv)
        return
    cv.fill(rgrad(0.5, 0.5, 0.75, '#0e2050', '#030818'))
    rng = cv.rng
    for _ in range(40):
        cv.over('#3a6aaa', ell(rng.random(), rng.random(), 0.004) * 0.5)
    brain_net(cv, 0.52, 0.52, 0.86, 70, sparks=7, fill=0.22)


def _gene_hall(cv):
    room(cv, '#f4f6f6', '#d4dadc', 0.70, '#e4e8ea', '#a8b0b4')
    win = rect(0.46, 0.08, 1.22, 0.50)
    S(cv, rect(0.44, 0.06, 1.24, 0.52), '#c8ced2', bv=0.006, gl=0.3, sh=0.3)
    cv.over(vgrad('#6aa8e0', '#cfe4f2', 0.08, 0.34), win)
    cv.over(vgrad('#8ab858', '#5a8a38', 0.34, 0.50), band(0.34, 0.50) * win)
    cv.over('#9ab8a0', poly([(0.46, 0.34), (0.70, 0.30), (0.90, 0.33), (1.22, 0.30), (1.22, 0.35), (0.46, 0.35)]) * win)
    for (x, b, u, d) in ((0.62, 0.46, 0.16, 1), (0.84, 0.43, 0.12, -1), (1.02, 0.47, 0.17, -1), (1.14, 0.42, 0.10, 1)):
        cattle(cv, x, b, u * 1.15, d=d, col='#c8c6be', long_=0.9)
    cv.over('#eef2f4', lines([((x, 0.08), (x, 0.50)) for x in (0.65, 0.84, 1.03)] + [((0.46, 0.29), (1.22, 0.29))], 0.006))
    for (x, b, w, h) in ((-0.18, 0.72, 0.13, 0.15), (-0.03, 0.72, 0.13, 0.15), (0.12, 0.72, 0.13, 0.15)):
        ln2_tank(cv, x, b, w, h)
    for (x, b, w, h) in ((0.66, 0.98, 0.22, 0.26), (0.92, 0.98, 0.22, 0.26), (1.18, 0.98, 0.22, 0.26), (-0.18, 0.98, 0.20, 0.24)):
        ln2_tank(cv, x, b, w, h)
    ln2_tank(cv, 0.34, 0.98, 0.26, 0.28, open_=True)
    P = figure(cv, 0.20, 0.98, 0.52, d=1, pose='work', coat='#f8f8f6', legs='#3a4a6a', skin=SKINS[2])
    hx, hy = P['h']
    cv.over('#cfefff', rrect(hx - 0.01, hy - 0.05, hx + 0.06, hy + 0.05, 0.02) * 0.45)
    S(cv, rect(hx - 0.03, hy - 0.06, hx + 0.05, hy - 0.045), '#3a4a6a', bv=0.003, gl=0.4, sh=0.1)
    ax, ay = P['a1'][1]
    cane = rect(ax - 0.012, ay - 0.02, ax + 0.012, ay + 0.20)
    S(cv, cane, hgrad('#f4f8fa', '#9aa8b0', ax - 0.012, ax + 0.012), bv=0.004, gl=0.7, sh=0.2)
    cv.over('#5a8ad8', lines([((ax - 0.008 + 0.004 * k, ay + 0.03), (ax - 0.008 + 0.004 * k, ay + 0.19)) for k in range(5)], 0.002) * cane * 0.7)
    vapour(cv, ax - 0.02, ay + 0.17, 0.06, n=5, drift=(0.02, -0.03), a=0.65)
    vapour(cv, 0.36, 0.70, 0.07, n=5, drift=(0.04, -0.035), a=0.6)


@wonder(ERA, 'country', tod='day', horizon=0.56, ground='#6aa040', people='none', clouds=0.3, national=True)
def hz_national_animal_gene_bank(cv):
    if not ICON:
        _gene_hall(cv)
        return
    cattle(cv, 0.46, 0.74, 0.58, d=-1, col='#c4c2ba', long_=1.25)
    ln2_tank(cv, 0.72, 0.95, 0.34, 0.42)
    vapour(cv, 0.72, 0.48, 0.08, n=5, drift=(0.025, -0.035), a=0.75)


def _tree_scene(cv, cx, base, L, depth, tip_r, gold='#ffc84a'):
    rng = cv.rng
    segs, tips = life_tree(cx, base, L, depth, spread=24 if ICON else 22, shrink=0.76, rng=rng)
    for lev in range(depth, -1, -1):
        w = (0.008 + 0.012 * lev) if ICON else (0.003 + 0.0055 * lev)
        m = lines([(a, b) for (a, b, d_) in segs if d_ == lev], w)
        cv.glow(m, gold, w * 1.5, 0.5)
        S(cv, m, vgrad('#fff0b0', '#c88a20', 0.0, 1.0), bv=w * 0.3, gl=0.6, sh=0.0, ol=0.3)
    kinds_ = ('fern', 'bird', 'fish', 'mushroom', 'microbe')
    cols = {'fern': '#5ad86a', 'bird': '#ff7a6a', 'fish': '#5ad0e8', 'mushroom': '#ff9a7a', 'microbe': '#b8ff8a'}
    for i, (x, y, a) in enumerate(tips):
        k = kinds_[i % len(kinds_)]
        m = tip_sil(k, x, y - tip_r * 0.3, tip_r)
        cv.glow(m, cols[k], tip_r * 0.6, 0.6)
        cv.over(cols[k], m)


@wonder(ERA, 'interior', people='none')
def hz_open_tree_of_life(cv):
    if ICON:
        cv.fill(rgrad(0.5, 0.45, 0.8, '#14286a', '#040a24'))
        K.stars(cv, 25)
        _tree_scene(cv, 0.52, 0.96, 0.26, 5, 0.035)
        return
    cv.fill(vgrad('#020616', '#0a1640', 0.0, 0.8))
    dome = ell(0.5, 0.80, 0.95, 0.80) * band(-9, 0.80)
    cv.over(rgrad(0.5, 0.5, 0.9, '#122a6a', '#050c2a'), dome)
    cv.over('#1e3470', union(*[arc(0.5, 0.80, 0.95 * f, 0.80, 180, 360, 0.002) for f in (0.3, 0.6, 0.85)], arc(0.5, 0.80, 0.95, 0.80, 180, 360, 0.004)) * 0.8)
    K.stars(cv, 60)
    _tree_scene(cv, 0.5, 0.80, 0.18, 7, 0.016)
    # the balcony, its rail, the visitors and the touch table
    S(cv, rect(XL, 0.80, XR, 1.02), vgrad('#1a1e2e', '#0a0c14', 0.80, 1.0), bv=0.004, gl=0.1, sh=0.3)
    cv.over('#6a7aa0', line([(XL, 0.84), (XR, 0.84)], 0.004) * 0.8)
    cv.over('#3a4660', lines([((x, 0.84), (x, 0.92)) for x in np.arange(XL, XR, 0.04)], 0.002) * 0.7)
    tt = poly([(0.30, 0.90), (0.70, 0.90), (0.76, 0.96), (0.24, 0.96)])
    S(cv, tt, '#1a1e2a', bv=0.004, gl=0.3, sh=0.3)
    cv.over(vgrad('#2a5ab8', '#1a3a7a', 0.90, 0.96), poly([(0.31, 0.905), (0.69, 0.905), (0.745, 0.955), (0.255, 0.955)]))
    cv.glow(tt, '#5aa8ff', 0.02, 0.4)
    cv.over('#ffc84a', curve([(0.40, 0.95), (0.46, 0.92), (0.52, 0.93), (0.56, 0.91)], 0.003))
    cv.over('#ff7a6a', ell(0.56, 0.91, 0.006, 0.004))
    for (x, d, c, p) in ((0.20, 1, '#5a6a8a', 'point'), (0.30, 1, '#8a5a4a', 'stand'), (0.70, -1, '#4a7a6a', 'work'), (0.80, -1, '#7a6a9a', 'stand'),
                         (-0.10, 1, '#5a5a6a', 'point'), (1.12, -1, '#6a5a4a', 'stand')):
        P = figure(cv, x, 1.04, 0.30, d=d, pose=p, coat=c, legs='#1a1a24', skin=SKINS[int(x * 13) % 5])
    cv.mul(band(0.86, 1.02), 0.25)


def _mars500_hall(cv):
    rng = cv.rng
    room(cv, '#9aa0a8', '#6a7078', 0.66, '#7a7e84', '#4a4e54')
    cv.over('#5a6068', lines([((x, 0.0), (x + 0.1, 0.14)) for x in np.arange(XL, XR, 0.14)] + [((XL, 0.14), (XR, 0.14))], 0.004) * 0.7)
    for x in np.arange(XL + 0.08, XR, 0.3):
        cv.add('#fff6d8', blur(poly([(x - 0.02, 0.14), (x + 0.02, 0.14), (x + 0.14, 0.66), (x - 0.14, 0.66)]), 0.03) * 0.08)
    clock_face(cv, -0.10, 0.28, 0.08)
    # the mock Martian surface, right
    mars_mock(cv, 0.86, XR, 0.62, 0.92, rng, nrocks=10)
    for x in (0.94, 1.14):
        thin(cv, line([(x, 0.14), (x, 0.36)], 0.003), '#3a3e44', sh=0)
        S(cv, poly([(x - 0.03, 0.36), (x + 0.03, 0.36), (x + 0.02, 0.40), (x - 0.02, 0.40)]), '#2a2e34', bv=0.003, sh=0.1)
        cv.add('#fff0d0', blur(poly([(x - 0.02, 0.40), (x + 0.02, 0.40), (x + 0.10, 0.80), (x - 0.10, 0.80)]), 0.03) * 0.15)
    # the modules: a long row on supports, joined by short tunnels
    mods = ((-0.22, 0.14, 0.50, 0.11), (0.22, 0.62, 0.48, 0.13), (0.68, 0.84, 0.50, 0.09))
    for (a, b) in ((0.14, 0.22), (0.62, 0.68)):
        S(cv, rect(a - 0.02, 0.47, b + 0.02, 0.53), vgrad('#f0f0ec', '#a8aaa8', 0.47, 0.53), bv=0.006, gl=0.5, sh=0.3)
    for (x0, x1, cy, r) in mods:
        for x in np.linspace(x0 + 0.06, x1 - 0.06, 3):
            stand(cv, x, cy, r * 0.6, 0.80)
        module_cyl_h(cv, x0, x1, cy, r, ports=2 if x1 - x0 > 0.3 else 1, ribs=4)
    # the porthole with the crew member writing in the log
    px, py, pr = 0.42, 0.50, 0.075
    S(cv, ell(px, py, pr * 1.25, pr * 1.25), '#8a9098', bv=0.01, gl=0.6, sh=0.3)
    win = ell(px, py, pr, pr)
    cv.over(vgrad('#f4e4c0', '#c8a878', py - pr, py + pr), win)
    P = figure(cv, px + 0.01, py + pr * 2.4, pr * 3.2, d=-1, pose='work', coat='#2a5aa8', legs='#2a5aa8', skin=SKINS[1])
    cv.over(vgrad('#f4e4c0', '#c8a878', py - pr, py + pr), sub(ell(px, py, pr * 1.6, pr * 1.6), win))
    S(cv, sub(ell(px, py, pr * 1.25, pr * 1.25), win), '#8a9098', bv=0.01, gl=0.6, sh=0.0)
    cv.add('#ffffff', inter(win, ell(px - pr * 0.4, py - pr * 0.4, pr * 0.4, pr * 0.25)) * 0.3)
    for (x, b, d, c) in ((0.06, 0.96, 1, '#f4f4f2'), (0.70, 0.98, -1, '#3a3e46')):
        figure(cv, x, b, 0.26, d=d, pose='stand' if d > 0 else 'hold', coat=c, legs='#2a2e3a', skin=SKINS[2])


@wonder(ERA, 'hall', people='none')
def hz_mars_500(cv):
    if not ICON:
        _mars500_hall(cv)
        return
    room(cv, '#a8aeb4', '#7a8088', 0.66, '#7a7e84', '#4a4e54')
    rng = cv.rng
    mars_mock(cv, 0.40, 1.02, 0.70, 1.02, rng, nrocks=5)
    S(cv, rect(0.30, 0.36, 0.40, 0.44), vgrad('#f0f0ec', '#a8aaa8', 0.36, 0.44), bv=0.006, gl=0.5, sh=0.3)
    S(cv, rect(0.64, 0.36, 0.72, 0.44), vgrad('#f0f0ec', '#a8aaa8', 0.36, 0.44), bv=0.006, gl=0.5, sh=0.3)
    for (x0, x1, cy, r) in ((0.02, 0.34, 0.40, 0.12), (0.36, 0.68, 0.40, 0.15), (0.70, 0.98, 0.40, 0.10)):
        for x in (x0 + 0.08, x1 - 0.08):
            stand(cv, x, cy, r * 0.5, 0.66)
        module_cyl_h(cv, x0, x1, cy, r, ports=1, ribs=3)
    figure(cv, 0.22, 0.96, 0.30, d=1, pose='point', coat='#2a5aa8', legs='#2a5aa8', skin=SKINS[1])


if __name__ == '__main__':
    run(__name__, ICONS, 'r17_fo', procs=3)
