"""Round 8 "Crescendo" - civic buttons of batches VA, VB and VP (48 icons, fin(cv, 'copper')).

VA: Government, Rule, Power, Military, Religion, Society, Justice (14).
VB: Economy, Welfare, Currency, Workforce, Education, Language, Immigration, Agriculture, Garbage, Foreign Affairs (20).
VP: the new category "Purpose" (14). These share one family mark: the picture is seen through a round-headed window
    (dark spandrels, a gold rim and a keystone), the view of what a civilization is FOR. The five destiny civics
    (Harvest of the Sun / Swarm, Beyond the Cradle / Voyage, Biophilia / Garden, League of Peace / Concord,
    Keepers of Memory / Chronicle) have night-blue starry spandrels and a star in the keystone.
Sister modules of round 7 (other motifs): icons_r7_tv.py, icons_r7_ti.py.

Render (from HZ\\art):  python icons_r8_civics.py            -> out/png, out/big, out/r8_civics_icon_N.png
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from scipy import ndimage as _ndi
from paint import *
import kit as K
import kit_extra as X


# ------------------------------------------------------------------ helpers
def lines(segs, w, soft=0.6):
    m = Z()
    for s in segs:
        m = union(m, line(list(s), w, soft))
    return m


def rmask(cx, cy, r):
    d = np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2)
    return np.clip(1 - d / r, 0, 1)


def ellr(cx, cy, rx, ry, ang=0.0):
    """Ellipse rotated ang degrees counter-clockwise."""
    m = ell(cx, cy, rx, ry)
    return rot(m, ang, cx, cy) if ang else m


def rectr(x0, y0, x1, y1, ang, cx=None, cy=None):
    cx = (x0 + x1) / 2 if cx is None else cx
    cy = (y0 + y1) / 2 if cy is None else cy
    return rot(rect(x0, y0, x1, y1), ang, cx, cy)


def tex(cv, m, scale=10, amt=0.18):
    """Darken a mask region with smooth noise (leather, stone, wood grain)."""
    n = noise(cv.rng, scale, 3)
    cv.mul(m * np.clip(n - 0.35, 0, 1), amt)


def lathe(cx, prof, soft=0.6):
    """Symmetric outline from a profile [(y, half_width), ...] top to bottom."""
    pts = [(cx - w, y) for y, w in prof] + [(cx + w, y) for y, w in reversed(prof)]
    return poly(pts, soft)


def cyl(col, cx, rx, lo=0.55, hi=1.22):
    """Cylinder shading: bright a little left of centre, dark at the sides."""
    t = (XN - (cx - 0.3 * rx)) / (1.3 * rx)
    s = lo + (hi - lo) * np.clip(1 - t * t, 0, 1)
    return np.clip(C(col) * s[..., None], 0, 1).astype(np.float32)


def edge(m, w):
    """Inner edge band of a mask, w wide (normalised units)."""
    k = max(2, int(round(w * U)))
    er = _ndi.minimum_filter(m, size=k)
    return np.clip(m - er, 0, 1)


def bez(p0, p1, p2, n=24):
    """Quadratic Bezier as a point list."""
    out = []
    for i in range(n + 1):
        t = i / float(n)
        a, b, c = (1 - t) ** 2, 2 * (1 - t) * t, t * t
        out.append((a * p0[0] + b * p1[0] + c * p2[0], a * p0[1] + b * p1[1] + c * p2[1]))
    return out


def xf(pts, x0, y0, s, flip=False):
    """Local unit points -> canvas (scale s, offset x0, y0; flip mirrors x)."""
    return [(x0 + (-px if flip else px) * s, y0 + py * s) for px, py in pts]


def arrowhead(p_prev, p_end, size):
    dx, dy = p_end[0] - p_prev[0], p_end[1] - p_prev[1]
    L = math.hypot(dx, dy) or 1.0
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    tip = (p_end[0] + ux * size, p_end[1] + uy * size)
    b = (p_end[0] - ux * size * 0.25, p_end[1] - uy * size * 0.25)
    return poly([tip, (b[0] + nx * size * 0.75, b[1] + ny * size * 0.75), (b[0] - nx * size * 0.75, b[1] - ny * size * 0.75)])


def scribble_rows(cv, m, x0, x1, y0, y1, step, w, col, alpha=0.85, wig=0.004, seg=(0.04, 0.12)):
    """Rows of script strokes (never letters), clipped to mask m."""
    out = Z()
    y = y0
    while y <= y1:
        x = x0 + cv.rng.random() * 0.02
        while x < x1:
            L = seg[0] + (seg[1] - seg[0]) * cv.rng.random()
            xe = min(x1, x + L)
            n = max(3, int((xe - x) / 0.012))
            pts = [(x + (xe - x) * i / n, y + wig * math.sin(i * 2.1 + cv.rng.random())) for i in range(n + 1)]
            out = union(out, line(pts, w, 0.5))
            x = xe + 0.015 + 0.015 * cv.rng.random()
        y += step
    cv.over(col, out * m * alpha)


def sparkle(cv, x, y, r, col='#ffffff', a=1.0):
    """Four-pointed glint."""
    m = union(poly([(x - r, y), (x, y - r * 0.16), (x + r, y), (x, y + r * 0.16)], 1.0),
              poly([(x, y - r), (x + r * 0.16, y), (x, y + r), (x - r * 0.16, y)], 1.0))
    cv.glow(ell(x, y, r * 0.3), col, r * 0.5, 0.8 * a)
    cv.add(col, m * a)


def fist(cv, cx, cy, ang, s, skin, cuff=None, cuffw=None, sleeve=None):
    """A hand closed round a rod that passes through (cx, cy). Local frame (ang = 0): the rod is vertical, the forearm
    comes in horizontally from the right, the fingers wrap the front of the rod and point left. ang rotates the whole
    hand counter-clockwise (degrees). Draw the rod first; the hand goes over it."""
    R = lambda m: rot(m, ang, cx, cy) if ang else m
    dark = darken(skin, 0.22)
    arm = R(rect(cx + 0.10 * s, cy - 0.105 * s, cx + 1.3 * s, cy + 0.105 * s))
    cv.shape(arm, hgrad(skin, dark, cx, cx + 0.9 * s) if not ang else skin, bevel=0.03 * s / 0.4, gloss=0.15, shadow=0.35, outline=0.6)
    if cuff is not None:
        cw = cuffw or 0.5 * s
        if sleeve is not None:
            cv.shape(R(rect(cx + 0.30 * s + cw * 0.6, cy - 0.15 * s, cx + 1.4 * s, cy + 0.15 * s)), sleeve, bevel=0.02 * s / 0.4, gloss=0.2,
                     shadow=0.3, outline=0.6)
        cm = R(rect(cx + 0.30 * s, cy - 0.135 * s, cx + 0.30 * s + cw, cy + 0.135 * s))
        cv.shape(cm, cuff, bevel=0.02 * s / 0.4, gloss=0.25, shadow=0.3, outline=0.6)
    back = R(rrect(cx - 0.02 * s, cy - 0.15 * s, cx + 0.20 * s, cy + 0.15 * s, 0.06 * s))
    cv.shape(back, skin, bevel=0.04 * s / 0.4, gloss=0.2, shadow=0.3, outline=0.6)
    for i in range(4):
        y = cy - 0.112 * s + i * 0.075 * s
        f = R(rrect(cx - 0.16 * s, y - 0.036 * s, cx + 0.06 * s, y + 0.036 * s, 0.034 * s))
        cv.shape(f, mix(skin, dark, 0.15 * (i % 2)), bevel=0.022 * s / 0.4, gloss=0.25, shadow=0.2, outline=0.65, ow=0.008)
    th = R(line([(cx + 0.10 * s, cy - 0.16 * s), (cx - 0.02 * s, cy - 0.15 * s), (cx - 0.09 * s, cy - 0.12 * s)], 0.07 * s))
    cv.shape(th, lighten(skin, 0.06), bevel=0.022 * s / 0.4, gloss=0.3, shadow=0.25, outline=0.65, ow=0.008)


# ------------------------------------------------------------------ the Purpose window (family mark of batch VP)
WIN_RX, WIN_CY, WIN_RY = 0.452, 0.43, 0.352


def window_inside():
    return union(ell(0.5, WIN_CY, WIN_RX, WIN_RY), rect(0.5 - WIN_RX, WIN_CY, 0.5 + WIN_RX, 1.2))


def purpose_window(cv, destiny=False):
    """Frame the finished scene in the round-headed window: dark spandrels, a gold rim, a keystone."""
    inside = window_inside()
    out = 1 - inside
    # the picture sits a little behind the window: soft shadow under the rim
    cv.mul(np.clip(blur(shift(out, 0.008, 0.014), 0.014) - out, 0, 1), 0.55)
    if destiny:
        sp = rgrad(0.5, 0.0, 0.75, '#1c2a68', '#050818')
    else:
        sp = rgrad(0.5, 0.0, 0.75, '#4a2a16', '#120a06')
    cv.over(sp, out)
    n = noise(cv.rng, 14, 3)
    cv.mul(out * np.clip(n - 0.4, 0, 1), 0.35)
    if destiny:
        for (x, y, r) in ((0.13, 0.13, 0.010), (0.21, 0.085, 0.007), (0.10, 0.27, 0.006), (0.87, 0.13, 0.010), (0.79, 0.085, 0.007),
                          (0.90, 0.27, 0.006)):
            cv.add('#dfe8ff', ell(x, y, r, soft=1.0) * out)
    rim = arc(0.5, WIN_CY, WIN_RX, WIN_RY, 178, 362, 0.024)
    cv.shape(rim, vgrad('#fff0b0', '#c08a2a', 0.07, 0.45), bevel=0.01, gloss=0.6, shadow=0.35, outline=0.6, ow=0.007, grad=0)
    ks = poly([(0.462, 0.048), (0.538, 0.048), (0.528, 0.118), (0.472, 0.118)])
    cv.shape(ks, vgrad('#fff4c0', '#d8a038', 0.05, 0.12), bevel=0.012, gloss=0.6, shadow=0.35, outline=0.6, ow=0.007, grad=0)
    if destiny:
        cv.glow(ell(0.5, 0.083, 0.02), '#fff6d0', 0.02, 0.7)
        cv.shape(star(0.5, 0.084, 0.03, 4, 0.36), '#fffaf0', bevel=0.006, gloss=0.8, shadow=0, outline=0.45, ow=0.005)


def finish_purpose(cv, destiny=False):
    purpose_window(cv, destiny)
    return fin(cv, 'copper')


# ================================================================== VA
# ------------------------------------------------------------------ Government
def hz_civic_futarchy():
    cv = Canvas(8101)
    K.interior(cv, '#050b20', '#1c3468', 0.5, 0.36)
    g = Z()
    for k in range(1, 9):
        g = union(g, line([(0.06, k * 0.11), (0.94, k * 0.11)], 0.004), line([(k * 0.11, 0.06), (k * 0.11, 0.94)], 0.004))
    cv.add('#4a7ac8', g * 0.22)
    # ballot box: right side, front, lid
    side = poly([(0.72, 0.60), (0.84, 0.52), (0.84, 0.84), (0.72, 0.92)])
    front = rect(0.18, 0.60, 0.72, 0.92)
    top = poly([(0.18, 0.60), (0.30, 0.52), (0.84, 0.52), (0.72, 0.60)])
    cv.shape(side, '#555b66', bevel=0.01, gloss=0.2, shadow=0.55, outline=0.65)
    cv.shape(front, hgrad('#b4bac4', '#8a909c', 0.18, 0.72), bevel=0.016, gloss=0.3, shadow=0.55, outline=0.65, grad=0)
    cv.shape(top, '#d2d6dc', bevel=0.01, gloss=0.4, shadow=0, outline=0.6)
    cv.shape(rect(0.24, 0.66, 0.66, 0.86), '#9aa0aa', bevel=0.012, depth=-1, gloss=0, shadow=0, outline=0.35)
    slot = poly([(0.38, 0.575), (0.43, 0.548), (0.66, 0.548), (0.61, 0.575)])
    cv.shape(slot, '#0e1014', bevel=0, shadow=0, outline=0.3)
    # the price line: out of the slot, up to the fork, then a green climb and a red fall
    stem = [(0.52, 0.56), (0.49, 0.48), (0.46, 0.47), (0.42, 0.39), (0.38, 0.36)]
    upl = [(0.38, 0.36), (0.47, 0.27), (0.53, 0.30), (0.62, 0.19), (0.68, 0.22), (0.80, 0.11)]
    dnl = [(0.38, 0.36), (0.48, 0.37), (0.55, 0.33), (0.63, 0.42), (0.70, 0.39), (0.80, 0.46)]
    sm = line(stem, 0.034)
    um = union(line(upl, 0.034), arrowhead(upl[-2], upl[-1], 0.06))
    dm = union(line(dnl, 0.034), arrowhead(dnl[-2], dnl[-1], 0.06))
    cv.glow(sm, '#ffffff', 0.03, 0.5)
    cv.glow(um, '#3aff6a', 0.04, 0.8)
    cv.glow(dm, '#ff3a2a', 0.04, 0.8)
    cv.shape(sm, '#f4f8ff', bevel=0.01, gloss=0.5, shadow=0.35, outline=0.6, ow=0.008)
    cv.shape(dm, '#ff4632', bevel=0.012, gloss=0.5, shadow=0.35, outline=0.6, ow=0.008)
    cv.shape(um, '#44f070', bevel=0.012, gloss=0.5, shadow=0.35, outline=0.6, ow=0.008)
    cv.glow(ell(0.38, 0.36, 0.02), '#ffffff', 0.03, 0.9)
    cv.shape(ell(0.38, 0.36, 0.024), '#ffffff', bevel=0.01, gloss=0.8, shadow=0, outline=0.5, ow=0.006)
    return fin(cv, 'copper')


def hz_civic_demarchy():
    cv = Canvas(8102)
    K.interior(cv, '#040b26', '#1d3c80', 0.42, 0.40)
    cv.shape(rect(0.10, 0.85, 0.90, 0.93), '#a89e88', bevel=0.012, gloss=0.2, shadow=0.55, outline=0.6)
    slab = poly([(0.14, 0.86), (0.16, 0.15), (0.64, 0.15), (0.66, 0.86)])
    cv.shape(slab, hgrad('#f2ead6', '#cfc5ae', 0.14, 0.66), bevel=0.02, gloss=0.15, shadow=0.6, outline=0.65, grad=0)
    tex(cv, slab, 13, 0.16)
    cv.shape(rect(0.13, 0.10, 0.67, 0.16), '#f6efde', bevel=0.012, gloss=0.2, shadow=0.35, outline=0.6)
    # rows of narrow slots, some still holding bronze name tickets
    for c in range(5):
        x = 0.205 + c * 0.082
        for r in range(10):
            y = 0.205 + r * 0.062
            cv.shape(rect(x, y, x + 0.056, y + 0.017), '#2a241c', bevel=0.004, depth=-1, shadow=0, outline=0.2, gloss=0)
            if (c * 7 + r * 3) % 5 in (0, 2):
                cv.shape(rect(x + 0.006, y - 0.016, x + 0.05, y + 0.006), '#c88a3a', bevel=0.004, gloss=0.6, shadow=0.25, outline=0.45, ow=0.005)
    # bronze tube with its column of black and white balls, funnel on top
    B = hgrad('#f0b860', '#7a4818', 0.70, 0.84)
    cv.shape(rect(0.705, 0.13, 0.835, 0.88), '#5a3412', bevel=0.012, gloss=0.2, shadow=0.55, outline=0.65)
    cv.shape(poly([(0.66, 0.06), (0.88, 0.06), (0.835, 0.15), (0.705, 0.15)]), B, bevel=0.012, gloss=0.6, shadow=0.35, outline=0.65, grad=0)
    cv.shape(ell(0.77, 0.062, 0.11, 0.022), '#2a1606', bevel=0, shadow=0, outline=0.4)
    pat = [1, 0, 0, 1, 0, 1, 1, 0, 1, 0, 0]
    for i, b in enumerate(pat):
        y = 0.19 + i * 0.062
        cv.shape(ell(0.77, y, 0.031), '#f6f2e6' if b == 0 else '#1a1a20', bevel=0.02, gloss=0.8 if b else 0.5, shadow=0.3, outline=0.6, ow=0.006)
    for x0 in (0.70, 0.815):
        cv.shape(rect(x0, 0.14, x0 + 0.022, 0.88), B, bevel=0.008, gloss=0.6, shadow=0.25, outline=0.55, ow=0.006, grad=0)
    for y in (0.15, 0.50, 0.86):
        cv.shape(rect(0.695, y - 0.015, 0.845, y + 0.015), '#d89a48', bevel=0.008, gloss=0.6, shadow=0.2, outline=0.55, ow=0.006)
    return fin(cv, 'copper')


# ------------------------------------------------------------------ Rule
def hz_civic_open_government():
    cv = Canvas(8103)
    cv.fill(vgrad('#10161e', '#2c3846', 0.0, 1.0))
    cv.add('#3a6a8a', rmask(0.5, 0.5, 0.6) ** 2 * 0.4)
    GL = '#8ff0ff'
    ped = poly([(0.09, 0.31), (0.5, 0.12), (0.91, 0.31)])
    ent = rect(0.11, 0.31, 0.89, 0.37)
    hall = rect(0.13, 0.37, 0.87, 0.77)
    steps = union(rect(0.10, 0.77, 0.90, 0.82), rect(0.07, 0.82, 0.93, 0.88))
    body = union(ped, ent, hall, steps)
    cv.over('#2a5a70', body * 0.35)
    # what is plain to see inside: shelves of files and a desk with papers
    for yb in (0.50, 0.63):
        cv.shape(rect(0.15, yb, 0.85, yb + 0.014), '#6a4a2a', bevel=0.004, shadow=0.2, outline=0.4, ow=0.005)
        x = 0.16
        k = 0
        while x < 0.83:
            w = 0.022 + 0.012 * ((k * 7) % 3)
            h = 0.075 + 0.02 * ((k * 5) % 3)
            c = ('#f0a830', '#e08a20', '#f8c858', '#d87a1c')[k % 4]
            cv.shape(rect(x, yb - h, x + w, yb), c, bevel=0.005, gloss=0.4, shadow=0.15, outline=0.5, ow=0.005)
            x += w + 0.006
            k += 1
    cv.shape(rect(0.36, 0.69, 0.64, 0.715), '#8a5a30', bevel=0.006, shadow=0.3, outline=0.5, ow=0.006)
    cv.shape(union(rect(0.37, 0.715, 0.39, 0.77), rect(0.61, 0.715, 0.63, 0.77)), '#6a4422', bevel=0.004, shadow=0, outline=0.5, ow=0.005)
    for i, (x, a) in enumerate(((0.43, -8), (0.50, 4), (0.56, -3))):
        cv.shape(rot(rect(x - 0.03, 0.665, x + 0.03, 0.692), a, x, 0.68), '#fff2cc', bevel=0.004, shadow=0.15, outline=0.5, ow=0.005)
    # the glass shell: faint fill, bright edges
    cols = Z()
    for x in (0.19, 0.35, 0.65, 0.81):
        cols = union(cols, rect(x - 0.03, 0.37, x + 0.03, 0.77))
    cv.over('#bff8ff', cols * 0.16)
    cv.over('#bff8ff', union(ped, ent, steps) * 0.2)
    E = union(edge(ped, 0.012), edge(ent, 0.01), edge(steps, 0.01), edge(cols, 0.01), edge(hall, 0.008) * 0.6,
              edge(poly([(0.17, 0.295), (0.5, 0.155), (0.83, 0.295)]), 0.008))
    cv.glow(E, GL, 0.02, 0.6)
    cv.over(lighten(GL, 0.4), E * 0.95)
    gl = Z()
    for k in range(3):
        x = 0.16 + k * 0.28
        gl = union(gl, poly([(x, 0.88), (x + 0.07, 0.88), (x + 0.30, 0.13), (x + 0.23, 0.13)]))
    cv.add('#ffffff', gl * body * 0.10)
    return fin(cv, 'copper')


def hz_civic_polycentric_governance():
    cv = Canvas(8104)
    K.space(cv, '#05060f', nstars=60)
    rings = [(0.33, 0.33, 0.165, '#ff8a2a'), (0.66, 0.31, 0.155, '#2ad8c0'), (0.73, 0.62, 0.17, '#b06aff'),
             (0.47, 0.71, 0.16, '#ffd23a'), (0.25, 0.60, 0.15, '#4ae05a')]
    ms = []
    for (x, y, r, c) in rings:
        m = ring(x, y, r, r, 0.036)
        ms.append(m)
        cv.glow(m, c, 0.03, 0.55)
    for m, (x, y, r, c) in zip(ms, rings):
        cv.add(c, m * 0.85)
        cv.add('#ffffff', ring(x - 0.004, y - 0.006, r, r, 0.01) * 0.25)
    cross = Z()
    for i in range(len(ms)):
        for j in range(i + 1, len(ms)):
            cross = union(cross, np.minimum(ms[i], ms[j]))
    cross = np.clip(cross * 1.5, 0, 1)
    cv.glow(cross, '#ffffff', 0.025, 1.0)
    cv.add('#ffffff', cross)
    return fin(cv, 'copper')


# ------------------------------------------------------------------ Power
def hourglass_mask(cx, y0, y1, w, neck=0.016):
    prof = []
    for i in range(49):
        t = i / 48.0
        y = y0 + (y1 - y0) * t
        u = abs(2 * t - 1)
        a = min(1.0, u / 0.72)
        hw = neck + (w - neck) * math.sin(a * math.pi / 2) ** 0.9
        if u > 0.72:
            hw *= 1 - 0.22 * ((u - 0.72) / 0.28) ** 2
        prof.append((y, hw))
    return lathe(cx, prof)


def hz_civic_trustees_of_posterity():
    cv = Canvas(8105)
    cv.fill(vgrad('#8fb0e0', '#fcd8b4', 0.0, 0.95))
    cv.add('#fff0c8', rmask(0.5, 0.98, 0.6) ** 2 * 0.7)
    cx, top, bot = 0.5, 0.17, 0.83
    WOOD = '#4a2a14'
    glass = hourglass_mask(cx, top, bot, 0.165)
    # back posts
    for x in (0.27, 0.73):
        cv.shape(rect(x - 0.022, 0.13, x + 0.022, 0.87), hgrad('#7a4a24', '#3a200c', x - 0.022, x + 0.022), bevel=0.012, gloss=0.4, shadow=0.45,
                 outline=0.65, grad=0)
        for y in (0.30, 0.50, 0.70):
            cv.shape(ell(x, y, 0.034, 0.022), '#6a3e1c', bevel=0.012, gloss=0.5, shadow=0.1, outline=0.6, ow=0.006)
    cv.over('#e8f6ff', glass * 0.30)
    upper = glass * band(-1, 0.5)
    lower = glass * band(0.5, 2)
    # what is left of the sand above
    sand = inter(upper, union(rect(0, 0.39, 1, 0.5), Z()))
    sand = sub(sand, ell(cx, 0.385, 0.08, 0.035))
    cv.shape(sand, '#e8c070', bevel=0.01, gloss=0.3, shadow=0, outline=0.25)
    for i, y in enumerate((0.53, 0.575, 0.62)):
        cv.shape(ell(cx + (0.004 if i % 2 else -0.003), y, 0.008), '#e8c070', bevel=0.004, gloss=0.4, shadow=0, outline=0.4, ow=0.004)
    # soil and the sapling in the lower bulb
    soil = inter(lower, union(rect(0, 0.76, 1, 0.9), ell(cx, 0.77, 0.12, 0.045)))
    cv.shape(soil, '#6a4424', bevel=0.012, gloss=0.15, shadow=0, outline=0.3)
    cv.shape(line([(cx, 0.77), (cx - 0.005, 0.70), (cx + 0.004, 0.63)], 0.016), '#4a7a24', bevel=0.005, gloss=0.3, shadow=0.15, outline=0.5, ow=0.005)
    lm = union(rot(X.leaf(cx - 0.055, 0.69, 0.13, 0), 20, cx - 0.055, 0.69), rot(X.leaf(cx + 0.058, 0.655, 0.14, 0), -20, cx + 0.058, 0.655),
               X.leaf(cx, 0.60, 0.12, -90))
    cv.shape(lm, vgrad('#8af04a', '#2f9a2a', 0.55, 0.74), bevel=0.016, gloss=0.5, shadow=0.25, outline=0.55, ow=0.006, grad=0)
    cv.over('#2a6a1a', union(line([(cx - 0.10, 0.70), (cx - 0.01, 0.685)], 0.005), line([(cx + 0.11, 0.66), (cx + 0.01, 0.65)], 0.005)) * 0.6)
    # glass edges and shine
    cv.add('#ffffff', edge(glass, 0.01) * 0.75)
    cv.add('#ffffff', inter(glass, union(ellr(cx - 0.09, 0.30, 0.018, 0.07, -10), ellr(cx - 0.09, 0.70, 0.018, 0.07, 10))) * 0.6)
    # front posts and the two plates
    for x in (0.29, 0.71):
        cv.shape(rect(x - 0.016, 0.15, x + 0.016, 0.85), hgrad('#8a5a2e', '#4a2a10', x - 0.016, x + 0.016), bevel=0.01, gloss=0.4, shadow=0.35,
                 outline=0.65, grad=0)
    for (y0, y1) in ((0.09, 0.16), (0.84, 0.91)):
        cv.shape(rrect(0.20, y0, 0.80, y1, 0.02), hgrad('#8a5428', WOOD, 0.2, 0.8), bevel=0.016, gloss=0.4, shadow=0.5, outline=0.7, grad=0)
    return fin(cv, 'copper')


def hz_civic_franchise_of_minds():
    cv = Canvas(8106)
    K.interior(cv, '#040a24', '#1a2e6a', 0.5, 0.42)
    ang, cx, cy = -6, 0.5, 0.52
    slip = rot(rrect(0.23, 0.13, 0.77, 0.91, 0.012), ang, cx, cy)
    left = slip * rot(rect(-1, -1, 0.5, 2), ang, cx, cy)
    right = slip * rot(rect(0.5, -1, 2, 2), ang, cx, cy)
    cv.shape(slip, '#ffffff', bevel=0.012, gloss=0.2, shadow=0.55, outline=0.65)
    cv.over(vgrad('#ffffff', '#e4e8ee', 0.1, 0.9), left)
    cv.over(vgrad('#2aa060', '#0f6a3a', 0.1, 0.9), right)
    # the seam: paper breaks into board pixels
    px = Z()
    for r in range(12):
        for k in range(3):
            if (r * 5 + k * 3) % 4 != 0:
                x = 0.50 - 0.03 * k - 0.004
                y = 0.15 + r * 0.063
                px = union(px, rect(x - 0.022, y, x, y + 0.05))
    cv.over('#1f8a50', rot(px, ang, cx, cy) * slip)
    # gold traces and pads on the board half
    tr = lines([[(0.52, 0.62), (0.60, 0.62), (0.64, 0.66), (0.72, 0.66)], [(0.52, 0.70), (0.58, 0.70), (0.62, 0.74), (0.72, 0.74)],
                [(0.53, 0.80), (0.66, 0.80), (0.70, 0.84)], [(0.60, 0.56), (0.66, 0.56), (0.70, 0.52), (0.72, 0.52)],
                [(0.56, 0.86), (0.56, 0.82)]], 0.012)
    pads = union(*[ell(x, y, 0.015) for (x, y) in ((0.72, 0.66), (0.72, 0.74), (0.70, 0.84), (0.72, 0.52), (0.60, 0.62))])
    cv.shape(rot(union(tr, pads), ang, cx, cy) * right, '#f0c040', bevel=0.004, gloss=0.6, shadow=0.15, outline=0.35, ow=0.004)
    cv.shape(rot(rrect(0.60, 0.885, 0.70, 0.905, 0.004), ang, cx, cy) * right, '#1a1a1a', bevel=0, shadow=0, outline=0.2)
    # writing on the paper half
    lr = lines([[(0.28, 0.62), (0.45, 0.62)], [(0.28, 0.70), (0.43, 0.70)], [(0.28, 0.78), (0.46, 0.78)], [(0.28, 0.86), (0.40, 0.86)]], 0.016)
    cv.over('#9aa2ae', rot(lr, ang, cx, cy) * left)
    # the box and the bold tick, straddling paper and board
    box = rot(sub(rect(0.36, 0.22, 0.64, 0.48), rect(0.385, 0.245, 0.615, 0.455)), ang, cx, cy)
    cv.shape(box * left, '#1c2a4a', bevel=0.004, shadow=0, outline=0.3)
    cv.shape(box * right, '#f0c040', bevel=0.004, gloss=0.6, shadow=0, outline=0.3)
    tick = rot(line([(0.34, 0.33), (0.45, 0.45), (0.68, 0.16)], 0.06), ang, cx, cy)
    cv.shape(tick * left, '#16245a', bevel=0.014, gloss=0.4, shadow=0.35, outline=0.6, ow=0.007)
    cv.glow(tick * right, '#ffe070', 0.025, 0.7)
    cv.shape(tick * right, '#ffd84a', bevel=0.014, gloss=0.7, shadow=0.35, outline=0.6, ow=0.007)
    return fin(cv, 'copper')


# ------------------------------------------------------------------ Military
def hz_civic_deterrence():
    cv = Canvas(8107)
    cv.fill(vgrad('#020204', '#0e1014', 0.0, 1.0))
    cv.shape(rrect(0.07, 0.24, 0.93, 0.88, 0.03), vgrad('#7a828c', '#3e444c', 0.24, 0.88), bevel=0.03, gloss=0.4, shadow=0.6, outline=0.7, grad=0)
    cv.shape(rrect(0.12, 0.29, 0.88, 0.83, 0.02), vgrad('#646c76', '#4a5058', 0.29, 0.83), bevel=0.014, depth=-1, gloss=0.1, shadow=0, outline=0.4, grad=0)
    for (x, y) in ((0.10, 0.27), (0.90, 0.27), (0.10, 0.85), (0.90, 0.85)):
        cv.shape(ell(x, y, 0.013), '#a8b0b8', bevel=0.006, gloss=0.6, shadow=0.2, outline=0.5, ow=0.004)
    cv.over('#2a2e34', lines([[(0.12, 0.56), (0.88, 0.56)]], 0.006) * 0.6)
    for x in (0.25, 0.75):
        # blank label plate, chrome bezel, keyhole
        cv.shape(rect(x - 0.08, 0.73, x + 0.08, 0.78), '#2e3238', bevel=0.004, shadow=0, outline=0.4)
        cv.shape(ell(x, 0.64, 0.072), hgrad('#f0f4f8', '#7a828c', x - 0.07, x + 0.07), bevel=0.02, gloss=0.8, shadow=0.45, outline=0.7, grad=0)
        cv.shape(ell(x, 0.64, 0.045), '#202428', bevel=0.012, depth=-1, gloss=0, shadow=0, outline=0.4)
        # brass key standing in the lock, unturned
        BR = hgrad('#ffe08a', '#a8701c', x - 0.06, x + 0.06)
        cv.shape(rect(x - 0.014, 0.46, x + 0.014, 0.645), BR, bevel=0.008, gloss=0.6, shadow=0.35, outline=0.6, ow=0.006, grad=0)
        bow = sub(union(ell(x, 0.36, 0.068, 0.072), rect(x - 0.03, 0.40, x + 0.03, 0.47)), ell(x, 0.345, 0.022))
        cv.shape(bow, BR, bevel=0.022, gloss=0.8, shadow=0.5, outline=0.7, grad=0)
        cv.shape(rect(x - 0.032, 0.455, x + 0.032, 0.48), '#d8a03a', bevel=0.006, gloss=0.6, shadow=0.15, outline=0.5, ow=0.005)
    # the small unlit red lamp between them
    cv.shape(ell(0.5, 0.47, 0.05), '#3a3e44', bevel=0.012, gloss=0.4, shadow=0.35, outline=0.6)
    cv.shape(ell(0.5, 0.47, 0.034), rgrad(0.49, 0.455, 0.04, '#b0302a', '#4a0a08'), bevel=0.02, gloss=0.6, shadow=0, outline=0.5, grad=0)
    cv.add('#ffffff', ell(0.488, 0.457, 0.009, soft=1.0) * 0.6)
    return fin(cv, 'copper')


def hz_civic_human_control():
    cv = Canvas(8108)
    K.interior(cv, '#141a0c', '#4a5430', 0.55, 0.40)
    # robot forearm from the upper right to its wrist, then the open gripper
    ST = '#9aa6b2'
    fa = line([(1.08, 0.20), (0.50, 0.44)], 0.15)
    cv.shape(fa, agrad('#dfe6ee', '#5a6672', 75), bevel=0.04, gloss=0.8, shadow=0.55, outline=0.7, grad=0)
    cv.over('#4a545e', union(line([(1.0, 0.20), (0.60, 0.365)], 0.008), line([(1.0, 0.28), (0.62, 0.44)], 0.006)) * 0.7)
    cv.shape(ell(0.48, 0.45, 0.085), agrad('#e8eef4', '#56606a', 60), bevel=0.03, gloss=0.8, shadow=0.45, outline=0.7, grad=0)
    cv.shape(ell(0.48, 0.45, 0.04), '#3a424a', bevel=0.012, depth=-1, gloss=0.2, shadow=0, outline=0.5)
    cv.shape(ell(0.48, 0.45, 0.018), '#ff9a2a', bevel=0.006, gloss=0.7, shadow=0, outline=0.4, ow=0.004)
    for (p, q, r_) in (((0.42, 0.47), (0.25, 0.40), (0.15, 0.46)), ((0.43, 0.50), (0.29, 0.56), (0.20, 0.66))):
        cv.shape(line([p, q], 0.055), ST, bevel=0.016, gloss=0.7, shadow=0.45, outline=0.7)
        cv.shape(line([q, r_], 0.045), '#b8c2cc', bevel=0.014, gloss=0.7, shadow=0.35, outline=0.7)
        cv.shape(ell(q[0], q[1], 0.03), '#6a7480', bevel=0.012, gloss=0.6, shadow=0.2, outline=0.6)
    # the human hand from below gripping the forearm behind the wrist
    SK = '#d49a70'
    cv.shape(line([(0.62, 1.08), (0.66, 0.66)], 0.16), hgrad('#c88a5e', '#9a6440', 0.56, 0.74), bevel=0.04, gloss=0.2, shadow=0.5, outline=0.7, grad=0)
    cv.shape(ellr(0.665, 0.58, 0.11, 0.09, 15), SK, bevel=0.04, gloss=0.2, shadow=0.4, outline=0.7)
    for i in range(4):
        x0 = 0.585 + i * 0.05
        y0 = 0.52 - i * 0.018
        f = line([(x0 + 0.015, y0 + 0.07), (x0 - 0.02, y0 - 0.03), (x0 - 0.035, y0 - 0.075)], 0.052 - 0.004 * i)
        cv.shape(f, SK if i % 2 == 0 else '#c88e66', bevel=0.02, gloss=0.25, shadow=0.35, outline=0.7, ow=0.009)
    cv.shape(line([(0.58, 0.60), (0.52, 0.55), (0.49, 0.51)], 0.055), '#dba680', bevel=0.02, gloss=0.3, shadow=0.35, outline=0.7, ow=0.009)
    cv.over('#7a4a2a', lines([[(0.545, 0.565), (0.56, 0.575)], [(0.66, 0.66), (0.70, 0.64)]], 0.006) * 0.6)
    return fin(cv, 'copper')


# ------------------------------------------------------------------ Religion
def chair(kind, k=1.25):
    """Masks + colours of one chair seen from above, placed at the top of the table (back to the outside = up)."""
    cx, cy = 0.5, 0.5 - 0.285
    q = lambda v: v * k
    parts = []
    if kind == 'carved':
        parts.append((rrect(cx - q(0.055), cy - q(0.04), cx + q(0.055), cy + q(0.05), q(0.012)), '#9a5428'))
        parts.append((union(rrect(cx - q(0.072), cy - q(0.078), cx + q(0.072), cy - q(0.040), q(0.016)), ell(cx, cy - q(0.078), q(0.032), q(0.02))),
                      '#5a2e12'))
        parts.append((union(rect(cx - q(0.074), cy - q(0.04), cx - q(0.054), cy + q(0.05)), rect(cx + q(0.054), cy - q(0.04), cx + q(0.074), cy + q(0.05))),
                      '#5a2e12'))
        parts.append((ell(cx, cy + q(0.005), q(0.026), q(0.022)), '#e0b040'))
    elif kind == 'plain':
        parts.append((rect(cx - q(0.05), cy - q(0.035), cx + q(0.05), cy + q(0.05)), '#ecc080'))
        parts.append((rect(cx - q(0.058), cy - q(0.07), cx + q(0.058), cy - q(0.042)), '#a87038'))
    elif kind == 'cushion':
        parts.append((rrect(cx - q(0.056), cy - q(0.04), cx + q(0.056), cy + q(0.05), q(0.01)), '#7a4a26'))
        parts.append((rrect(cx - q(0.064), cy - q(0.08), cx + q(0.064), cy - q(0.042), q(0.014)), '#5a3418'))
        parts.append((rrect(cx - q(0.044), cy - q(0.03), cx + q(0.044), cy + q(0.042), q(0.02)), '#3a6ae0'))
    elif kind == 'stool':
        parts.append((ell(cx, cy + q(0.005), q(0.048)), '#f4d68c'))
        parts.append((ring(cx, cy + q(0.005), q(0.03), q(0.03), q(0.007)), '#b08a50'))
    elif kind == 'bench':
        parts.append((rrect(cx - q(0.095), cy - q(0.03), cx + q(0.095), cy + q(0.04), q(0.01)), '#2aa09a'))
        parts.append((rect(cx - q(0.095), cy - q(0.002), cx + q(0.095), cy + q(0.007)), '#1a5a5a'))
    elif kind == 'mat':
        parts.append((rrect(cx - q(0.054), cy - q(0.047), cx + q(0.054), cy + q(0.052), q(0.03)), '#4aa840'))
        parts.append((rrect(cx - q(0.03), cy - q(0.025), cx + q(0.03), cy + q(0.03), q(0.02)), '#f0e070'))
    elif kind == 'high':
        parts.append((rrect(cx - q(0.052), cy - q(0.03), cx + q(0.052), cy + q(0.05), q(0.01)), '#f2ece0'))
        parts.append((rrect(cx - q(0.066), cy - q(0.10), cx + q(0.066), cy - q(0.032), q(0.018)), '#c8c0b0'))
        parts.append((ell(cx, cy - q(0.066), q(0.02)), '#4a5ab0'))
    return parts


def hz_civic_interfaith_dialogue():
    cv = Canvas(8109)
    K.interior(cv, '#2a0404', '#8a1a14', 0.5, 0.5)
    cv.add('#ff9a5a', rmask(0.5, 0.5, 0.5) ** 2 * 0.25)
    kinds = ['carved', 'plain', 'cushion', 'stool', 'bench', 'mat', 'high']
    for k, kind in enumerate(kinds):
        a = -(k * 360.0 / 7)
        for m, c in chair(kind):
            cv.shape(rot(m, a, 0.5, 0.5), c, bevel=0.014, gloss=0.35, shadow=0.5, outline=0.7, ow=0.008)
    # the round table, seen from straight above
    t = ell(0.5, 0.5, 0.17)
    d = np.sqrt((XN - 0.5) ** 2 + (YN - 0.5) ** 2)
    n = noise(cv.rng, 9, 2)
    grain = 0.5 + 0.5 * np.sin(d * 140 + n * 6)
    wood = np.clip(C('#c07a3a') * (0.80 + 0.28 * grain[..., None]), 0, 1)
    cv.shape(t, wood, bevel=0.03, gloss=0.5, shadow=0.6, outline=0.7, grad=0)
    cv.shape(ring(0.5, 0.5, 0.148, 0.148, 0.008), '#8a4a1a', bevel=0, shadow=0, outline=0)
    cv.add('#fff0c8', ellr(0.45, 0.44, 0.065, 0.03, 35) * t * 0.35)
    return fin(cv, 'copper')


def hz_civic_ecotheology():
    cv = Canvas(8110)
    cv.fill(rgrad(0.5, 0.40, 0.75, '#fff0b8', '#c8902a'))
    cv.add('#fffbe8', rmask(0.5, 0.25, 0.4) ** 2 * 0.6)
    # the leaf, held upright between the palms
    cv.shape(line([(0.5, 0.40), (0.5, 0.30)], 0.014), '#3a8a2a', bevel=0.004, gloss=0.3, shadow=0.2, outline=0.5, ow=0.005)
    lf = X.leaf(0.5, 0.195, 0.33, -90)
    cv.glow(lf, '#d8ff9a', 0.03, 0.6)
    cv.shape(lf, hgrad('#8af050', '#2a9a2a', 0.42, 0.58), bevel=0.03, gloss=0.6, shadow=0.4, outline=0.65, grad=0)
    vm = line([(0.5, 0.31), (0.5, 0.09)], 0.008)
    for k in range(4):
        y = 0.29 - k * 0.045
        vm = union(vm, line([(0.5, y), (0.455, y - 0.035)], 0.005), line([(0.5, y), (0.545, y - 0.035)], 0.005))
    cv.over('#e0ffb0', vm * lf * 0.7)
    # forearms in light sleeves, coming up from below
    for sgn in (-1, 1):
        sl = poly([(0.5 + sgn * 0.03, 0.80), (0.5 + sgn * 0.16, 0.73), (0.5 + sgn * 0.42, 1.06), (0.5 + sgn * 0.10, 1.06)])
        cv.shape(sl, hgrad('#fffaf0', '#c8b898', 0.5 - 0.4, 0.5 + 0.4), bevel=0.03, gloss=0.3, shadow=0.45, outline=0.7, grad=0)
        cv.shape(poly([(0.5 + sgn * 0.03, 0.80), (0.5 + sgn * 0.16, 0.73), (0.5 + sgn * 0.19, 0.775), (0.5 + sgn * 0.06, 0.85)]), '#e8d8b0', bevel=0.012,
                 gloss=0.3, shadow=0.2, outline=0.6, ow=0.006)
    # the two hands pressed palm to palm, fingers up, thumbs side by side
    for sgn, c0, c1 in ((-1, '#f4c494', '#c88a5e'), (1, '#e0a274', '#a8683e')):
        pts = [(0.5, 0.29), (0.5 + sgn * 0.035, 0.32), (0.5 + sgn * 0.075, 0.41), (0.5 + sgn * 0.105, 0.52), (0.5 + sgn * 0.125, 0.63),
               (0.5 + sgn * 0.13, 0.72), (0.5 + sgn * 0.11, 0.79), (0.5, 0.82)]
        hand = poly(smooth(pts, 4))
        cv.shape(hand, hgrad(c0, c1, 0.38, 0.62) if sgn < 0 else hgrad(c0, c1, 0.5, 0.63), bevel=0.035, gloss=0.3, shadow=0.45, outline=0.75, grad=0)
        fl = Z()
        for j in range(3):
            fl = union(fl, line([(0.5 + sgn * (0.014 + 0.021 * j), 0.345 + 0.035 * j), (0.5 + sgn * (0.03 + 0.03 * j), 0.53 + 0.012 * j)], 0.006))
        cv.over('#7a4424', fl * hand * 0.55)
        cv.over('#7a4424', arc(0.5 + sgn * 0.07, 0.58, 0.05, 0.02, 200 if sgn < 0 else 270, 270 if sgn < 0 else 340, 0.006) * hand * 0.4)
    for sgn, c in ((1, '#d89a6c'), (-1, '#f0bc8c')):
        th = line([(0.5 + sgn * 0.032, 0.77), (0.5 + sgn * 0.028, 0.66), (0.5 + sgn * 0.02, 0.585)], 0.052)
        cv.shape(th, c, bevel=0.022, gloss=0.35, shadow=0.3, outline=0.7, ow=0.008)
    return fin(cv, 'copper')


# ------------------------------------------------------------------ Society
def body_mask(cx=0.5):
    head = ell(cx, 0.165, 0.062, 0.074)
    neck = rect(cx - 0.024, 0.22, cx + 0.024, 0.27)
    torso = poly([(cx - 0.125, 0.28), (cx + 0.125, 0.28), (cx + 0.10, 0.52), (cx + 0.11, 0.58), (cx - 0.11, 0.58), (cx - 0.10, 0.52)])
    arms = union(line([(cx - 0.11, 0.30), (cx - 0.18, 0.45), (cx - 0.225, 0.60)], 0.052), line([(cx + 0.11, 0.30), (cx + 0.18, 0.45), (cx + 0.225, 0.60)], 0.052))
    hands = union(ell(cx - 0.232, 0.625, 0.03, 0.04), ell(cx + 0.232, 0.625, 0.03, 0.04))
    legs = union(line([(cx - 0.055, 0.56), (cx - 0.065, 0.73), (cx - 0.07, 0.88)], 0.07), line([(cx + 0.055, 0.56), (cx + 0.065, 0.73), (cx + 0.07, 0.88)], 0.07))
    feet = union(ell(cx - 0.085, 0.905, 0.045, 0.022), ell(cx + 0.085, 0.905, 0.045, 0.022))
    return union(head, neck, torso, arms, hands, legs, feet)


def hz_civic_morphological_freedom():
    cv = Canvas(8111)
    cv.fill(vgrad('#020206', '#0a0c16', 0.0, 1.0))
    cv.add('#3a1a08', rmask(0.25, 0.5, 0.6) ** 2 * 0.6)
    cv.add('#06284a', rmask(0.75, 0.5, 0.6) ** 2 * 0.8)
    bm = body_mask()
    L = bm * np.clip((0.5 - XN) / 0.004 + 0.5, 0, 1)
    Rm = bm * np.clip((XN - 0.5) / 0.004 + 0.5, 0, 1)
    cv.glow(L, '#ff9a4a', 0.025, 0.4)
    cv.glow(Rm, '#2ab4ff', 0.03, 0.7)
    cv.shape(bm, '#000000', bevel=0, shadow=0.5, outline=0.6, gloss=0)
    cv.shape(L, hgrad('#f4c094', '#b8784c', 0.27, 0.5), bevel=0.03, gloss=0.3, shadow=0, outline=0, grad=0)
    cv.over(vgrad('#0a2448', '#04122a', 0.1, 0.9), Rm)
    # lattice of lines and nodes on the right half
    pts = []
    for r in range(17):
        for c in range(6):
            x = 0.505 + c * 0.05 + (0.025 if r % 2 else 0)
            y = 0.09 + r * 0.05
            pts.append((x + 0.008 * math.sin(r * 1.7 + c), y + 0.008 * math.cos(c * 2.3 + r)))
    lm = Z()
    nm = Z()
    cols = 6
    for i, (x, y) in enumerate(pts):
        r, c = divmod(i, cols)
        nb = []
        if c + 1 < cols:
            nb.append(pts[i + 1])
        if r + 1 < 17:
            nb.append(pts[i + cols])
            j = i + cols + (1 if r % 2 else -1)
            if 0 <= j - (r + 1) * cols < cols:
                nb.append(pts[j])
        for q in nb:
            lm = union(lm, line([(x, y), q], 0.007))
        nm = union(nm, ell(x, y, 0.011, soft=0.8))
    cv.glow(lm * Rm, '#3ac8ff', 0.012, 0.8)
    cv.add('#7fe0ff', lm * Rm * 0.9)
    cv.add('#e0f8ff', nm * Rm)
    cv.add('#bff0ff', edge(Rm, 0.01) * 0.9)
    cv.add('#ffffff', line([(0.5, 0.10), (0.5, 0.60)], 0.006) * bm * 0.5)
    return fin(cv, 'copper')


HUMAN = [(0.18, 1.70), (0.22, 1.05), (0.20, 0.88), (0.05, 0.64), (0.035, 0.40), (0.13, 0.16), (0.30, 0.035), (0.46, 0.0), (0.64, 0.04),
         (0.76, 0.15), (0.82, 0.29), (0.84, 0.40), (0.815, 0.455), (0.87, 0.55), (0.94, 0.625), (0.88, 0.665), (0.845, 0.68), (0.865, 0.745),
         (0.83, 0.775), (0.855, 0.82), (0.80, 0.865), (0.835, 0.95), (0.75, 1.01), (0.62, 1.05), (0.60, 1.70)]
CHIMP = [(0.12, 1.70), (0.16, 1.02), (0.05, 0.74), (0.02, 0.46), (0.12, 0.20), (0.28, 0.08), (0.44, 0.06), (0.62, 0.16), (0.74, 0.29),
         (0.82, 0.37), (0.74, 0.43), (0.84, 0.52), (0.97, 0.63), (1.02, 0.74), (0.96, 0.80), (0.98, 0.87), (0.84, 0.97), (0.66, 1.0),
         (0.56, 1.08), (0.55, 1.70)]
MACHINE = [(0.20, 1.70), (0.24, 1.0), (0.08, 0.80), (0.02, 0.50), (0.08, 0.22), (0.22, 0.06), (0.42, 0.0), (0.66, 0.06), (0.82, 0.22),
           (0.88, 0.36), (0.90, 0.60), (0.86, 0.80), (0.74, 0.95), (0.56, 1.00), (0.52, 1.06), (0.52, 1.70)]


def hz_civic_plural_personhood():
    cv = Canvas(8112)
    K.interior(cv, '#031a0e', '#1a5a34', 0.55, 0.40)
    s = 0.40
    # machine head at the back
    mx, my = 0.44, 0.10
    mm = poly(xf(MACHINE, mx, my, s))
    cv.shape(mm, agrad('#a8c0dc', '#3a5474', 60), bevel=0.03, gloss=0.7, shadow=0.5, outline=0.7, grad=0)
    cv.over('#2a3a54', union(line(xf([(0.30, 0.62), (0.88, 0.62)], mx, my, s), 0.006), line(xf([(0.50, 0.04), (0.46, 0.40)], mx, my, s), 0.006)) * mm * 0.7)
    ex, ey = mx + 0.74 * s, my + 0.42 * s
    cv.glow(ell(ex, ey, 0.03), '#3af0ff', 0.04, 1.0)
    cv.shape(ell(ex, ey, 0.026), '#c8fcff', bevel=0.01, gloss=0.9, shadow=0, outline=0.5, ow=0.005)
    # chimpanzee in the middle
    cx_, cy_ = 0.32, 0.25
    cm = poly(xf(CHIMP, cx_, cy_, s))
    cv.shape(cm, agrad('#c08a58', '#6a4220', 60), bevel=0.03, gloss=0.3, shadow=0.55, outline=0.7, grad=0)
    cv.shape(ell(cx_ + 0.30 * s, cy_ + 0.52 * s, 0.11 * s, 0.14 * s), '#a87448', bevel=0.012, gloss=0.2, shadow=0.2, outline=0.6, ow=0.006)
    cv.shape(ell(cx_ + 0.70 * s, cy_ + 0.43 * s, 0.022), '#2a160a', bevel=0, shadow=0, outline=0)
    cv.over('#4a2a12', line(xf([(0.62, 0.36), (0.80, 0.37)], cx_, cy_, s), 0.012) * cm * 0.8)
    cv.over('#e0b890', ell(cx_ + 0.86 * s, cy_ + 0.72 * s, 0.13 * s, 0.11 * s) * cm * 0.45)
    # human in front
    hx, hy = 0.20, 0.40
    hm = poly(xf(HUMAN, hx, hy, s))
    cv.shape(hm, agrad('#fff8e8', '#c8b490', 60), bevel=0.03, gloss=0.4, shadow=0.6, outline=0.75, grad=0)
    cv.over('#7a6a50', arc(hx + 0.70 * s, hy + 0.43 * s, 0.03, 0.012, 200, 340, 0.006) * 0.8)
    cv.over('#8a7a5a', arc(hx + 0.36 * s, hy + 0.50 * s, 0.05 * s, 0.10 * s, 100, 300, 0.008) * 0.7)
    return fin(cv, 'copper')


# ------------------------------------------------------------------ Justice
def hz_civic_restorative_justice():
    cv = Canvas(8113)
    cv.fill(rgrad(0.45, 0.35, 0.85, '#eef0f2', '#9aa0a8'))
    cv.mul(ell(0.52, 0.86, 0.30, 0.05, soft=6.0), 0.35)
    G = vgrad('#fff4a8', '#d8a020', 0.2, 0.9)
    rimy, rx, ry = 0.40, 0.38, 0.11
    body = union(inter(ell(0.5, rimy, rx, 0.42), band(rimy, 2)), ell(0.5, rimy, rx, ry))
    foot = rect(0.40, 0.76, 0.60, 0.84)
    cv.shape(foot, '#6a3a1c', bevel=0.012, gloss=0.2, shadow=0.4, outline=0.6)
    glaze = hgrad('#b0683a', '#5a2c12', 0.15, 0.85)
    cv.shape(body, glaze, bevel=0.05, gloss=0.6, shadow=0.5, outline=0.7, grad=0)
    inside = ell(0.5, rimy, rx - 0.025, ry - 0.018)
    cv.shape(inside, vgrad('#4a220c', '#8a4a24', rimy - ry, rimy + ry), bevel=0.02, depth=-1, gloss=0.3, shadow=0, outline=0.4, grad=0)
    cv.add('#ffe8c8', ellr(0.30, 0.55, 0.05, 0.12, 20) * body * 0.25)
    seams = union(
        line([(0.30, 0.335), (0.33, 0.45), (0.29, 0.56), (0.33, 0.66), (0.36, 0.75)], 0.016),
        line([(0.33, 0.45), (0.42, 0.52), (0.50, 0.50), (0.56, 0.59), (0.66, 0.62)], 0.014),
        line([(0.66, 0.62), (0.72, 0.52), (0.84, 0.44)], 0.014),
        line([(0.56, 0.59), (0.55, 0.70), (0.58, 0.79)], 0.012),
        line([(0.58, 0.31), (0.62, 0.37), (0.60, 0.43), (0.64, 0.47)], 0.012))
    cv.glow(seams, '#ffd860', 0.015, 0.5)
    cv.shape(seams, G, bevel=0.006, gloss=0.9, shadow=0.2, outline=0.45, ow=0.005, grad=0)
    return fin(cv, 'copper')


def heater(x0, x1, y0, ymid, ytip):
    cx = (x0 + x1) / 2
    pts = [(x0, y0), (x1, y0), (x1, ymid)]
    for i in range(1, 13):
        t = i / 12.0
        pts.append((x1 + (cx - x1) * t ** 1.4, ymid + (ytip - ymid) * math.sin(t * math.pi / 2)))
    pts += [(cx, ytip)]
    for i in range(12, 0, -1):
        t = i / 12.0
        pts.append((x0 + (cx - x0) * t ** 1.4, ymid + (ytip - ymid) * math.sin(t * math.pi / 2)))
    pts.append((x0, ymid))
    return poly(pts)


def hz_civic_cognitive_liberty():
    cv = Canvas(8114)
    cv.fill(rgrad(0.5, 0.4, 0.8, '#fffaf0', '#e0d0b4'))
    s = 0.66
    hx, hy = 0.13, 0.10
    hm = poly(xf(HUMAN, hx, hy, s))
    cv.shape(hm, agrad('#5a2a9a', '#2a0c52', 60), bevel=0.03, gloss=0.3, shadow=0.5, outline=0.7, grad=0)
    cx, cy = hx + 0.40 * s, hy + 0.36 * s
    sh = heater(cx - 0.12, cx + 0.12, cy - 0.13, cy + 0.01, cy + 0.15)
    cv.glow(sh, '#e8f0ff', 0.03, 0.6)
    cv.shape(sh, agrad('#ffffff', '#8a96a8', 55), bevel=0.035, gloss=0.9, shadow=0.45, outline=0.7, grad=0)
    cv.shape(heater(cx - 0.085, cx + 0.085, cy - 0.10, cy + 0.01, cy + 0.11), agrad('#f4f8fc', '#a8b2c0', 55), bevel=0.02, depth=-1, gloss=0.4,
             shadow=0, outline=0.3, grad=0)
    for (dx, dy, L) in ((-0.10, -0.12, 0.13), (-0.13, -0.05, 0.10), (-0.04, -0.15, 0.10)):
        x0, y0 = cx + dx * 0.6, cy + dy * 0.6
        cv.add('#ffffff', line([(x0, y0), (x0 + dx / math.hypot(dx, dy) * L, y0 + dy / math.hypot(dx, dy) * L)], 0.006) * 0.9)
    sparkle(cv, cx - 0.07, cy - 0.09, 0.05)
    return fin(cv, 'copper')


# ================================================================== VB
def reach_hand(cv, tx, ty, ang, s, col='#f0d4b8', sleeve=None):
    """A small hand pinching at (tx, ty); ang = CCW direction of the arm (0 = the arm runs off to the right)."""
    R = lambda m: rot(m, ang, tx, ty)
    dk = darken(col, 0.25)
    if sleeve:
        cv.shape(R(rect(tx + 0.20 * s, ty - 0.075 * s, tx + 1.3 * s, ty + 0.075 * s)), sleeve, bevel=0.012, gloss=0.2, shadow=0.35, outline=0.6, ow=0.007)
    cv.shape(R(rect(tx + 0.10 * s, ty - 0.055 * s, tx + 0.30 * s if sleeve else tx + 1.3 * s, ty + 0.055 * s)), col, bevel=0.012, gloss=0.2,
             shadow=0.35, outline=0.6, ow=0.007)
    cv.shape(R(ellr(tx + 0.10 * s, ty + 0.005 * s, 0.085 * s, 0.07 * s)), col, bevel=0.015, gloss=0.2, shadow=0.3, outline=0.6, ow=0.007)
    cv.shape(R(line([(tx + 0.08 * s, ty - 0.05 * s), (tx + 0.02 * s, ty - 0.055 * s), (tx - 0.01 * s, ty - 0.03 * s)], 0.04 * s)), col, bevel=0.01,
             gloss=0.25, shadow=0.25, outline=0.6, ow=0.006)
    cv.shape(R(line([(tx + 0.09 * s, ty + 0.06 * s), (tx + 0.03 * s, ty + 0.05 * s), (tx + 0.005 * s, ty + 0.028 * s)], 0.042 * s)), dk, bevel=0.01,
             gloss=0.25, shadow=0.25, outline=0.6, ow=0.006)


def hex_m(cx, cy, r):
    return regpoly(cx, cy, r, 6, math.pi / 6)


# ------------------------------------------------------------------ Economy
def hz_civic_peer_production():
    cv = Canvas(8201)
    K.interior(cv, '#040a26', '#1a3270', 0.5, 0.52)
    r = 0.074
    dx, dy = math.sqrt(3) * r, 1.5 * r
    cx, cy = 0.5, 0.58
    cells = [(-0.5, -1), (0.5, -1), (-1, 0), (0, 0), (1, 0), (-1.5, 1), (-0.5, 1), (0.5, 1), (1.5, 1), (-1, 2), (0, 2), (1, 2)]
    for (i, j) in cells:
        x, y = cx + i * dx, cy + j * dy
        c = mix('#f6c040', '#d8901c', ((i * 3 + j * 5) % 4) / 4.0)
        cv.shape(hex_m(x, y, r * 0.93), c, bevel=0.02, gloss=0.55, shadow=0.45, outline=0.65, ow=0.007)
        cv.shape(hex_m(x, y, r * 0.55), darken(c, 0.12), bevel=0.012, depth=-1, gloss=0.2, shadow=0, outline=0.25)
    # tiles still being placed by many hands
    for (tx, ty, a, sz) in ((cx - 1.5 * dx - 0.035, cy - dy - 0.01, 200, 0.48), (cx + 2.0 * dx + 0.02, cy + 2 * dy + 0.01, -20, 0.48),
                            (cx - 1.9 * dx, cy + 2.0 * dy + 0.07, 230, 0.46)):
        cv.shape(hex_m(tx, ty, r * 0.82), '#e8a830', bevel=0.018, gloss=0.55, shadow=0.45, outline=0.65, ow=0.007)
        reach_hand(cv, tx + 0.03 * math.cos(math.radians(a)), ty - 0.03 * math.sin(math.radians(a)), a, sz)
    # the last tile, glowing, going into the top slot
    gx, gy = cx, cy - 2 * dy - 0.03
    cv.shape(hex_m(cx, cy - 2 * dy, r * 0.93), '#0c1638', bevel=0.012, depth=-1, gloss=0, shadow=0, outline=0.45)
    cv.glow(hex_m(gx, gy, r), '#fff0a0', 0.06, 1.0)
    cv.shape(hex_m(gx, gy, r * 0.93), rgrad(gx - 0.02, gy - 0.02, 0.09, '#fffbe0', '#ffd040'), bevel=0.02, gloss=0.8, shadow=0.4, outline=0.6, ow=0.007, grad=0)
    reach_hand(cv, gx + 0.045, gy - 0.035, 40, 0.50)
    return fin(cv, 'copper')


def hz_civic_asteroid_homesteading():
    cv = Canvas(8202)
    K.space(cv, '#04050e', nstars=70)
    cv.add('#8a9ad0', rot(arc(0.5, 0.52, 0.56, 0.17, 0, 360, 0.006), 14, 0.5, 0.52) * band(-1, 0.6) * 0.55)
    pts = []
    for i in range(48):
        t = 2 * math.pi * i / 48
        rr = 1 + 0.07 * math.sin(3 * t + 0.4) + 0.05 * math.sin(7 * t + 1.3) + 0.03 * math.sin(11 * t)
        pts.append((0.5 + 0.40 * rr * math.cos(t), 0.72 + 0.23 * rr * math.sin(t)))
    rock = poly(pts)
    n = noise(cv.rng, 10, 3)
    cv.shape(rock, np.clip(C('#8e877c') * (0.75 + 0.4 * n[..., None]), 0, 1), bevel=0.06, depth=1.2, gloss=0.2, shadow=0.5, outline=0.7, grad=0.25)
    for (x, y, rx) in ((0.30, 0.74, 0.07), (0.66, 0.80, 0.06), (0.48, 0.86, 0.045), (0.76, 0.66, 0.04), (0.22, 0.64, 0.035)):
        cm = ell(x, y, rx, rx * 0.42)
        cv.mul(cm * rock, 0.4)
        cv.add('#ffffff', sub(shift(cm, 0.0, 0.008), cm) * rock * 0.25)
    cv.add('#fff4e0', inter(rock, ellr(0.36, 0.58, 0.16, 0.05, 8)) * 0.18)
    # claim stake with a rust-red pennant, a few stones round its foot
    cv.shape(poly([(0.493, 0.18), (0.517, 0.18), (0.517, 0.60), (0.505, 0.635), (0.493, 0.60)]), hgrad('#d8b080', '#7a5428', 0.49, 0.52),
             bevel=0.008, gloss=0.4, shadow=0.45, outline=0.65, grad=0)
    cv.shape(ell(0.505, 0.175, 0.016), '#c8ccd2', bevel=0.006, gloss=0.7, shadow=0, outline=0.5, ow=0.005)
    pen = poly([(0.517, 0.20), (0.62, 0.215), (0.73, 0.26), (0.64, 0.285), (0.517, 0.33)])
    cv.shape(pen, vgrad('#e05a2a', '#9a2a12', 0.2, 0.33), bevel=0.016, gloss=0.4, shadow=0.45, outline=0.65, grad=0)
    cv.over('#6a1a0a', line([(0.53, 0.30), (0.64, 0.26)], 0.006) * pen * 0.6)
    for (x, y, r_) in ((0.47, 0.625, 0.022), (0.54, 0.628, 0.02), (0.505, 0.645, 0.022)):
        cv.shape(ell(x, y, r_, r_ * 0.7), '#6a645a', bevel=0.01, gloss=0.2, shadow=0.3, outline=0.6, ow=0.006)
    return fin(cv, 'copper')


# ------------------------------------------------------------------ Welfare
def hz_civic_national_insurance():
    cv = Canvas(8203)
    K.interior(cv, '#031a0e', '#1e5a36', 0.5, 0.5)
    cv.add('#a8f0c0', rmask(0.5, 0.62, 0.45) ** 2 * 0.2)
    archm = arc(0.5, 0.86, 0.37, 0.66, 180, 360, 0.075)
    cv.shape(archm, vgrad('#ffffff', '#c8d4cc', 0.2, 0.86), bevel=0.03, gloss=0.5, shadow=0.55, outline=0.7, grad=0)
    for x in (0.13, 0.87):
        cv.shape(rect(x - 0.055, 0.84, x + 0.055, 0.91), '#e8eee8', bevel=0.012, gloss=0.3, shadow=0.45, outline=0.65)
    cv.shape(rrect(0.46, 0.17, 0.54, 0.24, 0.01), '#ffffff', bevel=0.012, gloss=0.5, shadow=0.3, outline=0.6)
    # walking stick behind, leaning across
    W = '#e0c08a'
    cane = line([(0.74, 0.90), (0.40, 0.38)], 0.034)
    crook = arc(0.355, 0.385, 0.045, 0.05, 180, 360, 0.034)
    cv.shape(union(cane, crook), hgrad('#f0d8a8', '#a8824a', 0.3, 0.75), bevel=0.012, gloss=0.5, shadow=0.45, outline=0.65, grad=0)
    cv.shape(ell(0.31, 0.39, 0.019), '#c8a46a', bevel=0.008, gloss=0.5, shadow=0, outline=0.5, ow=0.005)
    # the cradle in front, on curved rockers, with its hood
    rk = arc(0.5, 0.64, 0.27, 0.22, 25, 155, 0.03)
    cv.shape(rk, '#b08850', bevel=0.012, gloss=0.4, shadow=0.45, outline=0.65)
    basket = union(rrect(0.28, 0.58, 0.72, 0.78, 0.04), inter(ell(0.5, 0.58, 0.22, 0.20), band(0.58, 2)))
    basket = inter(basket, band(0.56, 0.81))
    cv.shape(basket, hgrad('#f2dcb0', '#c49a5e', 0.28, 0.72), bevel=0.03, gloss=0.35, shadow=0.5, outline=0.7, grad=0)
    sl = Z()
    for k in range(9):
        x = 0.31 + k * 0.048
        sl = union(sl, line([(x, 0.61), (x, 0.76)], 0.006))
    cv.mul(sl * basket, 0.25)
    hood = union(inter(ell(0.33, 0.585, 0.11, 0.15), band(-1, 0.585)), rect(0.22, 0.575, 0.44, 0.60))
    cv.shape(hood, hgrad('#fff4dc', '#d8b884', 0.22, 0.44), bevel=0.03, gloss=0.4, shadow=0.45, outline=0.7, grad=0)
    cv.shape(rrect(0.27, 0.565, 0.73, 0.60, 0.015), '#d8b884', bevel=0.012, gloss=0.4, shadow=0.2, outline=0.6)
    cv.shape(ell(0.60, 0.545, 0.075, 0.03), '#f8f0f4', bevel=0.012, gloss=0.3, shadow=0.15, outline=0.5, ow=0.006)
    return fin(cv, 'copper')


def hz_civic_longevity_dividend():
    cv = Canvas(8204)
    K.interior(cv, '#12052a', '#4a1e7a', 0.5, 0.45)
    cy = 0.62
    # the hourglass laid on its side: the sand stops, time is slowed
    glass = rot(hourglass_mask(0.5, cy - 0.29, cy + 0.29, 0.135), 90, 0.5, cy)
    cv.over('#e8e0ff', glass * 0.22)
    sand = inter(glass, rect(0, cy + 0.03, 1, 1))
    sand = union(inter(sand, rect(0, 0, 0.47, 1)), inter(sand, rect(0.53, 0, 1, 1)))
    cv.shape(sand, vgrad('#ffe48a', '#c8901c', cy + 0.02, cy + 0.14), bevel=0.012, gloss=0.5, shadow=0, outline=0.3, grad=0)
    cv.add('#ffffff', edge(glass, 0.01) * 0.75)
    cv.add('#ffffff', inter(glass, union(ellr(0.33, cy - 0.085, 0.07, 0.016, 0), ellr(0.67, cy - 0.085, 0.07, 0.016, 0))) * 0.55)
    for x in (0.18, 0.82):
        cv.shape(rrect(x - 0.035, cy - 0.17, x + 0.035, cy + 0.17, 0.015), hgrad('#ffe7a0', '#a8741c', x - 0.035, x + 0.035), bevel=0.014, gloss=0.7,
                 shadow=0.45, outline=0.7, grad=0)
    for y in (cy - 0.15, cy + 0.15):
        cv.shape(rect(0.19, y - 0.008, 0.81, y + 0.008), '#d8a840', bevel=0.004, gloss=0.6, shadow=0.25, outline=0.55, ow=0.005)
    # a green branch sprouting from the bulb that was below, new leaves opening
    br = bez((0.62, cy - 0.02), (0.66, 0.22), (0.40, 0.18), 30)
    cv.shape(line(br, 0.022), '#5a7a2a', bevel=0.008, gloss=0.3, shadow=0.4, outline=0.6, ow=0.006)
    tw = bez((0.56, 0.255), (0.62, 0.14), (0.72, 0.13), 16)
    cv.shape(line(tw, 0.014), '#5a7a2a', bevel=0.006, gloss=0.3, shadow=0.3, outline=0.6, ow=0.005)
    lv = [(0.66, 0.42, 0.13, 30), (0.70, 0.30, 0.12, -20), (0.52, 0.21, 0.12, 70), (0.42, 0.21, 0.11, 140), (0.36, 0.17, 0.10, 170),
          (0.73, 0.12, 0.11, -40), (0.62, 0.12, 0.10, 60)]
    lm = Z()
    for (x, y, s_, a) in lv:
        lm = union(lm, X.leaf(x, y, s_, a))
    cv.shape(lm, vgrad('#9cf060', '#34a02a', 0.08, 0.5), bevel=0.016, gloss=0.55, shadow=0.35, outline=0.6, ow=0.006, grad=0)
    cv.over('#1e6a14', inter(lines([[(x - 0.035 * math.cos(math.radians(a)), y + 0.035 * math.sin(math.radians(a))),
                                     (x + 0.035 * math.cos(math.radians(a)), y - 0.035 * math.sin(math.radians(a)))] for (x, y, s_, a) in lv], 0.005),
                               lm) * 0.5)
    return fin(cv, 'copper')


# ------------------------------------------------------------------ Currency
def hz_civic_clearing_union():
    cv = Canvas(8205)
    K.interior(cv, '#030818', '#16285a', 0.5, 0.42)
    SV = lambda x0, x1: hgrad('#f4f8fc', '#7a8698', x0, x1)
    cv.shape(rrect(0.16, 0.78, 0.84, 0.88, 0.02), SV(0.16, 0.84), bevel=0.02, gloss=0.6, shadow=0.55, outline=0.7, grad=0)
    cv.shape(poly([(0.40, 0.79), (0.47, 0.60), (0.53, 0.60), (0.60, 0.79)]), SV(0.40, 0.60), bevel=0.018, gloss=0.6, shadow=0.45, outline=0.7, grad=0)
    cv.shape(rrect(0.12, 0.575, 0.88, 0.615, 0.012), SV(0.12, 0.88), bevel=0.012, gloss=0.7, shadow=0.45, outline=0.7, grad=0)
    for x in (0.26, 0.74):
        cv.shape(rect(x - 0.016, 0.47, x + 0.016, 0.585), SV(x - 0.016, x + 0.016), bevel=0.008, gloss=0.6, shadow=0.3, outline=0.65, grad=0)
        cv.shape(union(inter(ell(x, 0.465, 0.15, 0.055), band(0.465, 2)), ell(x, 0.465, 0.15, 0.02)), SV(x - 0.15, x + 0.15), bevel=0.016, gloss=0.7,
                 shadow=0.4, outline=0.7, grad=0)
    K.planet(cv, 0.26, 0.355, 0.10, 'earth')
    K.planet(cv, 0.74, 0.37, 0.085, 'moon')
    cv.mul(ell(0.26, 0.455, 0.09, 0.012, soft=2), 0.3)
    cv.mul(ell(0.74, 0.455, 0.075, 0.012, soft=2), 0.3)
    # the single coin at the pivot
    cv.shape(ell(0.5, 0.595, 0.062), SV(0.44, 0.56), bevel=0.02, gloss=0.8, shadow=0.45, outline=0.7, grad=0)
    rid = Z()
    for k in range(36):
        a = 2 * math.pi * k / 36
        rid = union(rid, line([(0.5 + 0.052 * math.cos(a), 0.595 + 0.052 * math.sin(a)), (0.5 + 0.062 * math.cos(a), 0.595 + 0.062 * math.sin(a))], 0.004))
    cv.mul(rid, 0.35)
    cv.shape(ring(0.5, 0.595, 0.036, 0.036, 0.008), '#c8d0dc', bevel=0.004, depth=-1, gloss=0.4, shadow=0, outline=0.3)
    cv.shape(star(0.5, 0.597, 0.022, 5, 0.45), '#ffffff', bevel=0.006, gloss=0.6, shadow=0, outline=0.3, ow=0.004)
    return fin(cv, 'copper')


def hz_civic_water_standard():
    cv = Canvas(8206)
    K.interior(cv, '#022024', '#0e5a5e', 0.5, 0.45)
    s, cx, cy = 0.74, 0.5, 0.50
    d = X.drop(cx, cy, s)
    big = X.drop(cx, cy - 0.006, s * 1.12)
    big = union(big, ell(cx, cy + s * 0.18, s * 0.32 + 0.04))
    rim = np.clip(big - d, 0, 1)
    ang = np.arctan2(YN - (cy + s * 0.18), XN - cx)
    ridges = (np.sin(ang * 46) > 0).astype(np.float32)
    ridges = _ndi.gaussian_filter(ridges, 1.0)
    cv.shape(big, hgrad('#dff6ff', '#5a90a8', 0.2, 0.8), bevel=0.02, gloss=0.7, shadow=0.55, outline=0.7, grad=0)
    cv.mul(rim * ridges, 0.35)
    cv.shape(d, rgrad(0.42, 0.50, 0.40, '#9ae4ff', '#1468b8'), bevel=0.06, depth=1.3, gloss=0.9, shadow=0.2, outline=0.6, grad=0)
    cv.add('#ffffff', ellr(cx - 0.11, cy + 0.04, 0.035, 0.09, 20) * d * 0.55)
    # small ice crystal at the centre
    kx, ky, kr = cx, cy + s * 0.20, 0.085
    km = Z()
    for k in range(6):
        a = math.pi / 2 + k * math.pi / 3
        ex, ey = kx + kr * math.cos(a), ky + kr * math.sin(a)
        km = union(km, line([(kx, ky), (ex, ey)], 0.016))
        for t in (0.55,):
            bx, by = kx + kr * t * math.cos(a), ky + kr * t * math.sin(a)
            for sgn in (-1, 1):
                b2 = a + sgn * math.pi / 3.5
                km = union(km, line([(bx, by), (bx + 0.035 * math.cos(b2), by + 0.035 * math.sin(b2))], 0.012))
    cv.glow(km, '#ffffff', 0.02, 0.6)
    cv.shape(km, '#ffffff', bevel=0.005, gloss=0.6, shadow=0.2, outline=0.35, ow=0.005)
    return fin(cv, 'copper')


# ------------------------------------------------------------------ Workforce
def hz_civic_collective_bargaining():
    cv = Canvas(8207)
    cv.fill(rgrad(0.5, 0.4, 0.8, '#fbf4e2', '#d8c8a0'))
    pa = rot(rect(0.13, 0.52, 0.87, 0.95), -5, 0.5, 0.73)
    cv.shape(pa, vgrad('#ffffff', '#eceae2', 0.5, 0.95), bevel=0.01, gloss=0.15, shadow=0.45, outline=0.6, grad=0)
    lm = Z()
    for k in range(4):
        y = 0.58 + k * 0.05
        lm = union(lm, line([(0.19, y), (0.81 - (0.18 if k == 3 else 0.0), y)], 0.012))
    cv.over('#8a8e98', rot(lm, -5, 0.5, 0.73) * 0.8)
    sig = [(0.52 + 0.02 * i, 0.855 + 0.02 * math.sin(i * 1.7)) for i in range(14)]
    cv.over('#1c2e7a', rot(line(sig, 0.008), -5, 0.5, 0.73) * 0.9)
    cv.over('#7a7e88', rot(line([(0.50, 0.89), (0.82, 0.89)], 0.005), -5, 0.5, 0.73) * 0.7)
    # the one pen
    p0, p1 = (0.56, 0.84), (0.32, 0.16)
    pm = line([p0, p1], 0.05)
    cv.shape(pm, '#1a1a22', bevel=0.016, gloss=0.8, shadow=0.45, outline=0.7)
    cv.shape(poly([(0.548, 0.80), (0.585, 0.81), (0.565, 0.86)]), '#e0b840', bevel=0.004, gloss=0.8, shadow=0, outline=0.5, ow=0.004)
    ang = math.degrees(math.atan2(p0[0] - p1[0], p0[1] - p1[1]))
    # gloved hand low on the pen from the right, the shirt-cuffed hand higher from the left
    gx, gy = 0.507, 0.69
    fist(cv, gx, gy, ang, 0.40, '#24407e', cuff='#c42a2a', cuffw=0.07, sleeve='#1a2c5c')
    hx, hy = 0.38, 0.33
    fist(cv, hx, hy, ang + 180, 0.38, '#d9a27c', cuff='#f4f4f0', cuffw=0.05, sleeve='#b02a28')
    return fin(cv, 'copper')


def hz_civic_right_to_disconnect():
    cv = Canvas(8208)
    K.interior(cv, '#06061e', '#24245a', 0.55, 0.50)
    K.stars(cv, 18, region=lambda x, y: y < 0.40)
    # crescent moon
    cm = sub(ell(0.28, 0.21, 0.095), ell(0.325, 0.185, 0.085))
    cv.glow(cm, '#e8eeff', 0.04, 0.6)
    cv.shape(cm, '#f2f4ff', bevel=0.02, gloss=0.6, shadow=0, outline=0.5)
    # wall socket
    cv.shape(rrect(0.58, 0.34, 0.88, 0.72, 0.03), vgrad('#e8ecf4', '#9aa2b2', 0.34, 0.72), bevel=0.02, gloss=0.6, shadow=0.55, outline=0.7, grad=0)
    cv.shape(rrect(0.64, 0.45, 0.82, 0.61, 0.01), '#14161e', bevel=0.012, depth=-1, gloss=0, shadow=0, outline=0.5)
    cv.shape(rect(0.70, 0.43, 0.76, 0.46), '#14161e', bevel=0, shadow=0, outline=0.4)
    pins = Z()
    for k in range(6):
        x = 0.665 + k * 0.024
        pins = union(pins, rect(x, 0.465, x + 0.01, 0.50))
    cv.shape(pins, '#e0b840', bevel=0, shadow=0, outline=0.2)
    for y in (0.37, 0.69):
        cv.shape(ell(0.73, y, 0.012), '#b8c0cc', bevel=0.004, gloss=0.6, shadow=0, outline=0.4, ow=0.004)
    # the cable, glowing softly, and its plug pulled out and resting
    cab = bez((0.06, 0.98), (0.12, 0.62), (0.28, 0.66), 30)
    cm2 = line(cab, 0.05)
    cv.glow(cm2, '#c8d8ff', 0.04, 0.6)
    cv.shape(cm2, '#e8ecf8', bevel=0.02, gloss=0.6, shadow=0.45, outline=0.65)
    cv.shape(rrect(0.25, 0.62, 0.33, 0.70, 0.015), '#c8cede', bevel=0.016, gloss=0.6, shadow=0.4, outline=0.65)
    body = rrect(0.32, 0.605, 0.47, 0.715, 0.012)
    cv.glow(body, '#c8d8ff', 0.03, 0.5)
    cv.shape(body, vgrad('#f4f8ff', '#b4bccc', 0.6, 0.72), bevel=0.016, gloss=0.8, shadow=0.45, outline=0.7, grad=0)
    cv.shape(poly([(0.36, 0.605), (0.44, 0.605), (0.42, 0.58), (0.37, 0.58)]), '#d8dee8', bevel=0.008, gloss=0.6, shadow=0.2, outline=0.6, ow=0.006)
    cp = Z()
    for k in range(6):
        y = 0.62 + k * 0.016
        cp = union(cp, rect(0.445, y, 0.47, y + 0.008))
    cv.shape(cp, '#f0c848', bevel=0, gloss=0.6, shadow=0, outline=0.2)
    return fin(cv, 'copper')


# ------------------------------------------------------------------ Education
def mortarboard(cv, cx, cy, s):
    cap = inter(ell(cx, cy + 0.10 * s, 0.30 * s, 0.30 * s), band(cy, 2))
    cv.shape(cap, '#1c1a20', bevel=0.02 * s / 0.3, gloss=0.4, shadow=0.45, outline=0.7, ow=0.006)
    board = poly([(cx - 0.50 * s, cy), (cx + 0.02 * s, cy - 0.24 * s), (cx + 0.50 * s, cy - 0.02 * s), (cx - 0.02 * s, cy + 0.22 * s)])
    cv.shape(board, agrad('#4a4652', '#16141a', 60), bevel=0.03 * s / 0.3, gloss=0.5, shadow=0.45, outline=0.75, ow=0.006, grad=0)
    cv.shape(ell(cx, cy - 0.01 * s, 0.045 * s), '#f0c040', bevel=0.012 * s / 0.3, gloss=0.8, shadow=0, outline=0.5, ow=0.005)
    tas = line([(cx, cy - 0.01 * s), (cx + 0.36 * s, cy + 0.02 * s), (cx + 0.40 * s, cy + 0.30 * s)], 0.025 * s)
    cv.shape(tas, '#f0c040', bevel=0.006, gloss=0.6, shadow=0.3, outline=0.5, ow=0.005)
    cv.shape(ellr(cx + 0.40 * s, cy + 0.36 * s, 0.035 * s, 0.08 * s), '#ffd44a', bevel=0.01, gloss=0.6, shadow=0.3, outline=0.55, ow=0.005)


def hz_civic_mass_higher_education():
    cv = Canvas(8209)
    cv.fill(rgrad(0.70, 0.20, 1.0, '#e0404a', '#5a0610'))
    caps = []
    for k in range(7):
        t = k / 6.0
        s = 0.36 * (0.80 ** (k * 1.25))
        x = 0.33 + 0.56 * (1 - 0.80 ** (k * 1.6)) / (1 - 0.80 ** (6 * 1.6))
        y = 0.70 - 0.58 * (1 - 0.80 ** (k * 1.6)) / (1 - 0.80 ** (6 * 1.6))
        caps.append((x, y, s))
    for (x, y, s) in reversed(caps):
        mortarboard(cv, x, y, s)
    return fin(cv, 'copper')


def hz_civic_lifelong_learning():
    cv = Canvas(8210)
    K.interior(cv, '#040a26', '#1a2c66', 0.5, 0.30)
    cv.add('#ffcf6a', rmask(0.5, 0.15, 0.45) ** 2 * 0.6)
    X.book(cv, 0.5, 0.76, 0.64, cover='#6a3a1a', pages='#f2e2b8')
    # the spiral staircase of pages climbing from the book
    cv.shape(rect(0.49, 0.22, 0.51, 0.70), hgrad('#f8d870', '#a87a1c', 0.49, 0.51), bevel=0.006, gloss=0.6, shadow=0.3, outline=0.55, ow=0.005, grad=0)
    steps = []
    N = 11
    for i in range(N):
        th = 0.9 + i * 0.78
        f = 1 - i * 0.05
        y = 0.68 - i * 0.044
        x = 0.5 + 0.20 * f * math.sin(th)
        depth = math.cos(th)
        steps.append((depth, i, x, y, f))
    for front in (False, True):
        for (depth, i, x, y, f) in sorted(steps, key=lambda t: t[1]):
            if (depth > 0) != front:
                continue
            w, h = 0.085 * f, 0.022 * f
            m = poly([(0.5, y - h * 0.4), (x - w * 0.15, y - h), (x + w, y - h * 0.6), (x + w * 0.9, y + h * 0.4), (0.5, y + h * 0.5)]) if x > 0.5 else \
                poly([(0.5, y - h * 0.4), (x + w * 0.15, y - h), (x - w, y - h * 0.6), (x - w * 0.9, y + h * 0.4), (0.5, y + h * 0.5)])
            c = mix('#fff4d4', '#c8a868', 0.0 if front else 0.45)
            cv.shape(m, c, bevel=0.008, gloss=0.3, shadow=0.35, outline=0.6, ow=0.005)
    # the lamp at the top
    cv.glow(ell(0.5, 0.15, 0.06), '#ffd870', 0.08, 1.0)
    cv.shape(union(ellr(0.5, 0.215, 0.085, 0.035), poly([(0.58, 0.20), (0.66, 0.17), (0.60, 0.225)])), vgrad('#ffe7a0', '#a87018', 0.18, 0.25), bevel=0.014,
             gloss=0.7, shadow=0.4, outline=0.65, grad=0)
    cv.shape(arc(0.43, 0.215, 0.03, 0.025, 90, 270, 0.012), '#c8902a', bevel=0.004, gloss=0.5, shadow=0.2, outline=0.5, ow=0.004)
    K.flame(cv, 0.555, 0.19, 0.10)
    return fin(cv, 'copper')


# ------------------------------------------------------------------ Language
def hz_civic_language_academies():
    cv = Canvas(8211)
    cv.fill(rgrad(0.45, 0.4, 0.8, '#fbf3dc', '#d2c094'))
    cv.mul(ell(0.48, 0.90, 0.32, 0.04, soft=5.0), 0.35)
    cv.shape(poly([(0.20, 0.12), (0.30, 0.09), (0.30, 0.88), (0.20, 0.90)]), hgrad('#1e4a2c', '#0e2a18', 0.2, 0.3), bevel=0.016, gloss=0.4, shadow=0.5,
             outline=0.7, grad=0)
    for y in (0.20, 0.30, 0.70, 0.80):
        cv.shape(poly([(0.20, y), (0.30, y - 0.02), (0.30, y), (0.20, y + 0.02)]), '#e0b040', bevel=0.004, gloss=0.6, shadow=0, outline=0.4, ow=0.004)
    cv.shape(poly([(0.30, 0.09), (0.72, 0.07), (0.70, 0.09), (0.30, 0.11)]), '#f2e6c4', bevel=0.004, shadow=0, outline=0.5, ow=0.005)
    cov = rrect(0.30, 0.09, 0.72, 0.88, 0.012)
    cv.shape(cov, hgrad('#2f7a48', '#164a2a', 0.3, 0.72), bevel=0.02, gloss=0.4, shadow=0.55, outline=0.7, grad=0)
    tex(cv, cov, 16, 0.22)
    brd = sub(rrect(0.34, 0.13, 0.68, 0.84, 0.01), rrect(0.355, 0.145, 0.665, 0.825, 0.008))
    cv.shape(brd, '#f0c040', bevel=0.004, gloss=0.6, shadow=0, outline=0.3, ow=0.004)
    for (x, y) in ((0.36, 0.15), (0.66, 0.15), (0.36, 0.82), (0.66, 0.82)):
        cv.shape(star(x, y, 0.02, 4, 0.4), '#f0c040', bevel=0.004, gloss=0.6, shadow=0, outline=0.3, ow=0.004)
    # laurel sprig across the cover
    st = bez((0.36, 0.72), (0.50, 0.50), (0.66, 0.26), 20)
    cv.shape(line(st, 0.014), '#c89a2a', bevel=0.005, gloss=0.6, shadow=0.3, outline=0.55, ow=0.005)
    lm = Z()
    for k in range(1, 9):
        x, y = st[k * 2]
        for sgn in (-1, 1):
            a = 52 + sgn * 50
            lm = union(lm, X.leaf(x + sgn * 0.03, y + 0.012 * sgn, 0.085, a))
    x, y = st[-1]
    lm = union(lm, X.leaf(x + 0.012, y - 0.02, 0.09, 55))
    cv.shape(lm, vgrad('#ffe27a', '#b08418', 0.25, 0.75), bevel=0.012, gloss=0.7, shadow=0.35, outline=0.6, ow=0.005, grad=0)
    # quill leaning beside it
    vane = ellr(0.82, 0.38, 0.045, 0.21, -14)
    cv.shape(vane, hgrad('#ffffff', '#c8ccd2', 0.78, 0.86), bevel=0.016, gloss=0.4, shadow=0.5, outline=0.65, grad=0)
    cv.over('#9aa0a8', line([(0.86, 0.17), (0.78, 0.58)], 0.005) * vane * 0.8)
    cv.shape(line([(0.785, 0.56), (0.765, 0.67), (0.755, 0.72)], 0.012), '#e0d4b0', bevel=0.004, gloss=0.5, shadow=0.3, outline=0.55, ow=0.005)
    cv.shape(poly([(0.748, 0.715), (0.762, 0.72), (0.75, 0.76)]), '#2a2420', bevel=0, shadow=0, outline=0.3)
    return fin(cv, 'copper')


def hz_civic_plain_language():
    cv = Canvas(8212)
    cv.fill(rgrad(0.5, 0.4, 0.8, '#eceef0', '#a8aeb6'))
    pa = rot(rect(0.17, 0.09, 0.83, 0.92), 3, 0.5, 0.5)
    cv.shape(pa, vgrad('#ffffff', '#eef0f2', 0.1, 0.9), bevel=0.01, gloss=0.15, shadow=0.5, outline=0.6, grad=0)
    # the old tangle, crossed out
    tg = Z()
    pts = []
    for i in range(70):
        t = i / 69.0
        x = 0.25 + 0.48 * t + 0.035 * math.sin(i * 1.9)
        y = 0.25 + 0.06 * math.sin(i * 0.77) + 0.035 * math.cos(i * 2.6)
        pts.append((x, y))
    tg = union(line(pts, 0.008), line([(p[0], p[1] + 0.05) for p in pts[::-1]], 0.008))
    cv.over('#5a5e66', rot(tg, 3, 0.5, 0.5) * 0.75)
    xo = rot(union(line([(0.22, 0.17), (0.78, 0.40)], 0.022), line([(0.22, 0.40), (0.78, 0.17)], 0.022)), 3, 0.5, 0.5)
    cv.shape(xo, '#16161a', bevel=0.006, gloss=0.3, shadow=0.2, outline=0.4, ow=0.005)
    # three short clean lines and the big green tick
    for k, L in enumerate((0.30, 0.26, 0.20)):
        y = 0.55 + k * 0.10
        cv.shape(rot(rrect(0.23, y, 0.23 + L, y + 0.035, 0.012), 3, 0.5, 0.5), '#16161a', bevel=0.006, gloss=0.3, shadow=0.15, outline=0.4, ow=0.005)
    tick = line([(0.59, 0.66), (0.66, 0.76), (0.80, 0.50)], 0.06)
    cv.glow(tick, '#40e060', 0.02, 0.3)
    cv.shape(tick, vgrad('#5ae06a', '#1a9a3a', 0.5, 0.78), bevel=0.02, gloss=0.6, shadow=0.45, outline=0.65, grad=0)
    return fin(cv, 'copper')


# ------------------------------------------------------------------ Immigration
def hz_civic_climate_passport():
    cv = Canvas(8213)
    cv.fill(rgrad(0.45, 0.4, 0.8, '#f8e6c0', '#c8a46a'))
    a, cx, cy = 7, 0.47, 0.47
    R = lambda m: rot(m, a, cx, cy)
    # forearm and palm behind the booklet (the fingers hold it from behind)
    cv.shape(line([(0.90, 1.08), (0.70, 0.86)], 0.16), hgrad('#d89a6e', '#9a6038', 0.62, 0.95), bevel=0.04, gloss=0.2, shadow=0.45, outline=0.7, grad=0)
    cv.shape(ellr(0.64, 0.80, 0.11, 0.09, 30), '#c08058', bevel=0.035, gloss=0.2, shadow=0.35, outline=0.7)
    cv.shape(R(rect(0.255, 0.13, 0.715, 0.83)), '#f2e8d0', bevel=0.008, shadow=0.5, outline=0.6)
    cv.over('#c8bca0', R(lines([[(0.70, 0.14 + k * 0.012), (0.70, 0.82)] for k in range(1)], 0.004)) * 0.6)
    cov = R(rrect(0.24, 0.12, 0.69, 0.82, 0.02))
    cv.shape(cov, hgrad('#2a3a7a', '#141e48', 0.24, 0.69), bevel=0.02, gloss=0.35, shadow=0.45, outline=0.7, grad=0)
    tex(cv, cov, 18, 0.15)
    cv.shape(R(sub(rrect(0.28, 0.16, 0.65, 0.78, 0.012), rrect(0.29, 0.17, 0.64, 0.77, 0.01))), '#c8a850', bevel=0, shadow=0, outline=0, gloss=0)
    # the stamp: a rising sun over a wave
    sx, sy = 0.465, 0.44
    sun = R(inter(ell(sx, sy, 0.11), band(-1, sy + 0.01)))
    cv.glow(sun, '#ff9a30', 0.03, 0.5)
    cv.shape(sun, vgrad('#ffc040', '#f06a14', sy - 0.11, sy), bevel=0.016, gloss=0.6, shadow=0.2, outline=0.5, grad=0)
    rays = Z()
    for k in range(7):
        an = math.radians(180 + 15 + k * 25)
        rays = union(rays, line([(sx + 0.135 * math.cos(an), sy + 0.135 * math.sin(an)), (sx + 0.17 * math.cos(an), sy + 0.17 * math.sin(an))], 0.012))
    cv.shape(R(rays), '#ff9a30', bevel=0.003, shadow=0, outline=0.3, ow=0.004)
    wv = []
    for i in range(41):
        t = i / 40.0
        wv.append((0.32 + 0.30 * t, sy + 0.06 + 0.025 * math.sin(t * 2 * math.pi * 1.5)))
    wm = union(line(wv, 0.026), line([(p[0], p[1] + 0.06) for p in wv], 0.02))
    cv.shape(R(wm), '#ffffff', bevel=0.006, gloss=0.4, shadow=0.2, outline=0.4, ow=0.005)
    # the thumb in front, pressing the lower corner of the cover
    cv.shape(line([(0.72, 0.87), (0.655, 0.80), (0.615, 0.745)], 0.06), hgrad('#f0b888', '#b8784c', 0.58, 0.74), bevel=0.024, gloss=0.35, shadow=0.45,
             outline=0.75, ow=0.009, grad=0)
    cv.shape(ellr(0.618, 0.748, 0.018, 0.012, 50), '#f8dcc8', bevel=0.006, gloss=0.4, shadow=0, outline=0.4, ow=0.004)
    return fin(cv, 'copper')


def hz_civic_upload_citizenship():
    cv = Canvas(8214)
    cv.fill(vgrad('#020306', '#080c14', 0.0, 1.0))
    cv.add('#06303a', rmask(0.3, 0.45, 0.5) ** 2 * 0.9)
    # server rack
    rk = rrect(0.60, 0.20, 0.90, 0.92, 0.015)
    cv.shape(rk, hgrad('#6a7480', '#2a3038', 0.6, 0.9), bevel=0.016, gloss=0.5, shadow=0.55, outline=0.7, grad=0)
    for k in range(7):
        y = 0.25 + k * 0.095
        cv.shape(rect(0.625, y, 0.875, y + 0.075), vgrad('#3a424c', '#1e242a', y, y + 0.075), bevel=0.008, gloss=0.4, shadow=0.15, outline=0.55, ow=0.005,
                 grad=0)
        for j in range(3):
            c = '#3af0ff' if (k + j) % 3 else '#5aff8a'
            cv.add(c, ell(0.645 + j * 0.022, y + 0.038, 0.007, soft=1.0))
        cv.over('#0c1014', line([(0.73, y + 0.038), (0.86, y + 0.038)], 0.01) * 0.8)
    # the citizenship seal on the rack
    cv.shape(union(poly([(0.72, 0.40), (0.745, 0.40), (0.73, 0.52), (0.715, 0.49), (0.70, 0.52)]),
                   poly([(0.765, 0.40), (0.79, 0.40), (0.80, 0.52), (0.785, 0.49), (0.77, 0.52)])), '#c42a2a', bevel=0.006, gloss=0.4, shadow=0.35,
             outline=0.6, ow=0.005)
    sm = star(0.755, 0.355, 0.085, 16, 0.86)
    cv.shape(sm, vgrad('#ffe48a', '#b8801c', 0.27, 0.44), bevel=0.016, gloss=0.8, shadow=0.45, outline=0.7, grad=0)
    cv.shape(ell(0.755, 0.355, 0.05), '#e8b840', bevel=0.012, depth=-1, gloss=0.4, shadow=0, outline=0.4)
    cv.shape(star(0.755, 0.357, 0.035, 5, 0.45), '#fff4c0', bevel=0.006, gloss=0.6, shadow=0, outline=0.3, ow=0.004)
    # the profile drawn in glowing dots, streaming into the rack
    s, hx, hy = 0.50, 0.05, 0.16
    P = xf(HUMAN, hx, hy, s)
    P = [p for p in P if p[1] < 0.88]
    dots = Z()
    for (a, b) in zip(P[:-1], P[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        n = max(1, int(L / 0.028))
        for i in range(n):
            t = i / float(n)
            dots = union(dots, ell(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 0.0115, soft=0.8))
    hm = poly(xf(HUMAN, hx, hy, s))
    inner = Z()
    for r in range(9):
        for c in range(8):
            x, y = hx + 0.06 + c * 0.05, hy + 0.06 + r * 0.06
            inner = union(inner, ell(x, y, 0.007, soft=0.8))
    cv.add('#1a8aa0', inner * hm * 0.6)
    st = Z()
    for k in range(26):
        t = k / 25.0
        x = 0.46 + 0.16 * t
        y = 0.40 + 0.08 * math.sin(t * 3.0) * (1 - t) + 0.06 * t + 0.03 * math.sin(k * 2.7)
        st = union(st, ell(x, y, 0.011 * (1 - 0.4 * t), soft=0.8))
    cv.glow(union(dots, st), '#2ae8ff', 0.02, 0.9)
    cv.add('#c8fbff', union(dots, st))
    return fin(cv, 'copper')


# ------------------------------------------------------------------ Agriculture
def hz_civic_latifundia():
    cv = Canvas(8215)
    cv.fill(vgrad('#9cc4e8', '#f4ead0', 0.0, 0.48))
    hz = 0.47
    cv.over(vgrad('#a8a070', '#c8b47a', hz, 0.6), band(hz, 2))
    cv.shape(union(ell(0.5, 0.60, 0.46, 0.20)), vgrad('#b8b070', '#8a8a48', 0.40, 0.62), bevel=0.02, gloss=0.1, shadow=0.15, outline=0.3)
    cv.over(vgrad('#d0b06a', '#8a6a34', 0.55, 1.0), band(0.56, 2))
    vx, vy = 0.5, 0.41
    rows = Z()
    trees = []
    for k in range(-7, 8):
        xb = 0.5 + k * 0.16
        rows = union(rows, line([(vx + (xb - vx) * 0.12, 0.575), (xb, 1.02)], 0.010))
        if k % 2 == 0:
            for t in (0.25, 0.45, 0.68, 0.95):
                x = vx + (xb - vx) * (0.12 + 0.88 * t)
                y = 0.575 + (1.02 - 0.575) * t
                trees.append((y, x, 0.018 + 0.05 * t))
    cv.over('#5a7a2a', rows * band(0.565, 2) * 0.85)
    for (y, x, r) in sorted(trees):
        cv.shape(ell(x, y - r * 0.6, r * 1.1, r * 0.8), mix('#8a9a58', '#5a6e34', 0.5), bevel=r * 0.4, gloss=0.2, shadow=0.35, outline=0.55, ow=0.005)
        cv.add('#d8e0b0', ell(x - r * 0.3, y - r * 0.9, r * 0.45, r * 0.3) * 0.35)
    # the villa on its hill, cypresses beside it
    for x, h in ((0.22, 0.17), (0.28, 0.13), (0.73, 0.15), (0.79, 0.12)):
        cv.shape(ellr(x, 0.43 - h / 2, 0.022, h / 2), '#2e4a24', bevel=0.012, gloss=0.2, shadow=0.3, outline=0.6, ow=0.005)
    W = '#efe0b8'
    T = '#c0502a'
    for (x0, x1, y0) in ((0.30, 0.42, 0.37), (0.58, 0.70, 0.37)):
        cv.shape(rect(x0, y0, x1, 0.45), W, bevel=0.01, gloss=0.2, shadow=0.35, outline=0.6)
        cv.shape(poly([(x0 - 0.01, y0 + 0.005), (x0 + 0.02, y0 - 0.03), (x1 - 0.02, y0 - 0.03), (x1 + 0.01, y0 + 0.005)]), T, bevel=0.01, gloss=0.3,
                 shadow=0.3, outline=0.6)
    cv.shape(rect(0.40, 0.31, 0.60, 0.45), lighten(W, 0.1), bevel=0.012, gloss=0.2, shadow=0.4, outline=0.6)
    cv.shape(poly([(0.385, 0.315), (0.5, 0.25), (0.615, 0.315)]), T, bevel=0.012, gloss=0.3, shadow=0.3, outline=0.6)
    for x in (0.425, 0.465, 0.505, 0.545, 0.585):
        cv.shape(union(rect(x - 0.012, 0.38, x + 0.012, 0.45), ell(x, 0.38, 0.012)), '#6a4a30', bevel=0, shadow=0, outline=0.3, gloss=0)
    for x in (0.32, 0.36, 0.64, 0.68):
        cv.shape(rect(x - 0.008, 0.395, x + 0.008, 0.42), '#6a4a30', bevel=0, shadow=0, outline=0.3, gloss=0)
    return fin(cv, 'copper')


def hz_civic_bioregenerative_farming():
    cv = Canvas(8216)
    cv.fill(vgrad('#020306', '#060a12', 0.0, 1.0))
    K.stars(cv, 30)
    cv.add('#0a3a24', rmask(0.5, 0.55, 0.5) ** 2 * 0.8)
    # base ring
    cv.shape(rrect(0.18, 0.80, 0.82, 0.88, 0.02), hgrad('#c8d0d8', '#5a6470', 0.18, 0.82), bevel=0.014, gloss=0.6, shadow=0.5, outline=0.7, grad=0)
    jar = union(inter(ell(0.5, 0.44, 0.29, 0.30), band(-1, 0.44)), rect(0.21, 0.44, 0.79, 0.80))
    cv.over('#a8f0ff', jar * 0.10)
    # water droplet at the roots, soil, plant
    cv.shape(inter(ell(0.5, 0.80, 0.22, 0.05), band(-1, 0.80)), '#5a3a1e', bevel=0.01, gloss=0.2, shadow=0, outline=0.4)
    cv.shape(line([(0.5, 0.78), (0.49, 0.62), (0.50, 0.48)], 0.02), '#3a8a2a', bevel=0.006, gloss=0.4, shadow=0.2, outline=0.5, ow=0.005)
    lv = [(0.38, 0.66, 0.20, 160), (0.62, 0.62, 0.20, 20), (0.40, 0.52, 0.17, 140), (0.60, 0.48, 0.17, 40), (0.50, 0.42, 0.14, 90)]
    lm = Z()
    for (x, y, s_, a) in lv:
        lm = union(lm, X.leaf(x, y, s_, a))
    cv.shape(lm, vgrad('#9cff5a', '#2aa83a', 0.38, 0.72), bevel=0.02, gloss=0.6, shadow=0.35, outline=0.6, ow=0.006, grad=0)
    cv.over('#1e7a24', lines([[(0.5, 0.66), (0.30, 0.70)], [(0.5, 0.62), (0.70, 0.60)], [(0.5, 0.54), (0.34, 0.54)], [(0.5, 0.50), (0.66, 0.44)]], 0.005) * lm * 0.6)
    dm = X.drop(0.5, 0.735, 0.10)
    cv.shape(dm, rgrad(0.49, 0.74, 0.06, '#c8f4ff', '#2a8ae0'), bevel=0.014, gloss=0.9, shadow=0.3, outline=0.55, ow=0.005, grad=0)
    bub = Z()
    for (x0, y0) in ((0.30, 0.60), (0.68, 0.56), (0.56, 0.36)):
        for k in range(4):
            bub = union(bub, ring(x0 + 0.012 * math.sin(k * 2), y0 - 0.05 - k * 0.055, 0.013 + 0.003 * k, 0.013 + 0.003 * k, 0.006))
    cv.add('#c8f8ff', bub * jar * 0.95)
    # the glass
    cv.add('#e0fbff', edge(jar, 0.012) * 0.8)
    cv.add('#ffffff', inter(jar, ellr(0.32, 0.36, 0.035, 0.13, -20)) * 0.45)
    cv.add('#ffffff', inter(jar, ellr(0.71, 0.60, 0.015, 0.10, 0)) * 0.25)
    cv.shape(ell(0.5, 0.13, 0.03), '#c8d0d8', bevel=0.01, gloss=0.6, shadow=0.3, outline=0.6)
    return fin(cv, 'copper')


# ------------------------------------------------------------------ Garbage
def hz_civic_debris_mitigation():
    cv = Canvas(8217)
    K.space(cv, '#061a4a', nstars=55)
    K.planet(cv, 0.86, 1.36, 0.70, 'earth')
    # the orbit behind it, clear
    cv.add('#a8c0ff', rot(arc(0.5, 0.62, 0.62, 0.30, 180, 360, 0.006), 10, 0.5, 0.62) * 0.55)
    # curved arrow down toward the rim of the Earth
    ap = bez((0.42, 0.40), (0.62, 0.40), (0.68, 0.64), 30)
    am = Z()
    for i in range(0, 28, 4):
        am = union(am, line(ap[i:i + 3], 0.026))
    am = union(am, arrowhead(ap[-3], ap[-1], 0.06))
    cv.glow(am, '#ff8a2a', 0.02, 0.6)
    cv.shape(am, '#ff9a3a', bevel=0.008, gloss=0.5, shadow=0.3, outline=0.6, ow=0.006)
    # satellite, its solar wings folded against the body
    sx, sy, a = 0.30, 0.31, -18
    R = lambda m: rot(m, a, sx, sy)
    cv.shape(R(rect(sx - 0.15, sy - 0.07, sx - 0.07, sy + 0.07)), '#2a4ab0', bevel=0.012, gloss=0.6, shadow=0.45, outline=0.65)
    cv.shape(R(rect(sx + 0.07, sy - 0.07, sx + 0.15, sy + 0.07)), '#2a4ab0', bevel=0.012, gloss=0.6, shadow=0.45, outline=0.65)
    gr = Z()
    for k in range(3):
        for x0 in (sx - 0.15, sx + 0.07):
            gr = union(gr, rect(x0, sy - 0.07 + k * 0.047, x0 + 0.08, sy - 0.07 + k * 0.047 + 0.004))
    cv.over('#8ab0ff', R(gr) * 0.7)
    cv.shape(R(rrect(sx - 0.075, sy - 0.085, sx + 0.075, sy + 0.085, 0.012)), hgrad('#f4f6fa', '#8a94a4', sx - 0.07, sx + 0.07), bevel=0.02, gloss=0.8,
             shadow=0.5, outline=0.7, grad=0)
    cv.shape(R(rect(sx - 0.005, sy - 0.15, sx + 0.005, sy - 0.08)), '#c8d0d8', bevel=0.003, shadow=0, outline=0.5, ow=0.005)
    cv.shape(R(ell(sx, sy - 0.155, 0.035, 0.015)), '#eef2f6', bevel=0.008, gloss=0.6, shadow=0.2, outline=0.6, ow=0.005)
    cv.shape(R(rect(sx - 0.04, sy + 0.085, sx + 0.04, sy + 0.11)), '#e0a030', bevel=0.006, gloss=0.6, shadow=0.2, outline=0.6, ow=0.005)
    return fin(cv, 'copper')


def hz_civic_planetary_protection():
    cv = Canvas(8218)
    K.space(cv, '#04060e', nstars=50)
    cx, cy, R_ = 0.42, 0.42, 0.29
    sph = ell(cx, cy, R_)
    cv.glow(sph, '#7ae0ff', 0.04, 0.35)
    cv.over('#5ab8e0', sph * 0.12)
    K.planet(cv, cx, cy, 0.15, 'earth')
    cv.add('#c8f4ff', ring(cx, cy, R_ - 0.006, R_ - 0.006, 0.016) * 0.8)
    cv.add('#ffffff', inter(sph, sub(ell(cx - 0.04, cy - 0.05, R_ * 0.92), ell(cx - 0.01, cy - 0.02, R_ * 0.93))) * 0.35)
    cv.add('#ffffff', ellr(cx - 0.15, cy - 0.17, 0.06, 0.025, 40) * 0.6)
    # gloved hand with a sterile swab, outside the sphere
    p0, p1 = (0.64, 0.66), (0.84, 0.88)
    cv.shape(line([p0, p1], 0.016), '#f4f4f0', bevel=0.004, gloss=0.4, shadow=0.35, outline=0.6, ow=0.005)
    cv.shape(ellr(0.635, 0.655, 0.024, 0.036, 42), '#ffffff', bevel=0.01, gloss=0.4, shadow=0.35, outline=0.6, ow=0.005)
    ang = math.degrees(math.atan2(p1[0] - p0[0], p1[1] - p0[1])) + 180
    fist(cv, 0.765, 0.795, ang, 0.32, '#dcf2e0', cuff='#a8dcbc', cuffw=0.10, sleeve='#e8f0ec')
    return fin(cv, 'copper')


# ------------------------------------------------------------------ Foreign Affairs
def hz_civic_planetary_defense_coalition():
    cv = Canvas(8219)
    K.space(cv, '#04060e', nstars=60)
    cx, cy = 0.5, 0.565
    rin, hh, ww = 0.118, 0.20, 0.176
    charges = ('star', 'chevron', 'ring', 'bend', 'fess')
    for k in range(5):
        a = -90 + k * 72
        phi = math.degrees(math.atan2(math.cos(math.radians(a)), math.sin(math.radians(a))))
        sh = rot(heater(cx - ww / 2, cx + ww / 2, cy + rin, cy + rin + hh * 0.45, cy + rin + hh), phi, cx, cy)
        cv.shape(sh, agrad('#c8dcf4', '#4a6a9a', 55), bevel=0.02, gloss=0.8, shadow=0.5, outline=0.75, grad=0)
        inner = rot(heater(cx - ww / 2 + 0.022, cx + ww / 2 - 0.022, cy + rin + 0.02, cy + rin + hh * 0.45, cy + rin + hh - 0.035), phi, cx, cy)
        cv.shape(inner, agrad('#5a82c0', '#1e3a6a', 55), bevel=0.01, depth=-1, gloss=0.3, shadow=0, outline=0.35, grad=0)
        px, py = cx + (rin + hh * 0.40) * math.cos(math.radians(a)), cy + (rin + hh * 0.40) * math.sin(math.radians(a))
        ch = charges[k]
        if ch == 'star':
            cm = star(px, py, 0.035, 5, 0.45)
        elif ch == 'chevron':
            cm = line([(px - 0.035, py + 0.018), (px, py - 0.018), (px + 0.035, py + 0.018)], 0.016)
        elif ch == 'ring':
            cm = ring(px, py, 0.022, 0.022, 0.012)
        elif ch == 'bend':
            cm = line([(px - 0.028, py - 0.028), (px + 0.028, py + 0.028)], 0.016)
        else:
            cm = rect(px - 0.035, py - 0.009, px + 0.035, py + 0.009)
        cv.shape(cm * inner, '#f4f6fa', bevel=0.004, gloss=0.6, shadow=0.2, outline=0.4, ow=0.004)
    K.planet(cv, cx, cy, 0.105, 'earth')
    # the asteroid, turned aside
    tr = bez((0.36, 0.03), (0.58, 0.26), (0.84, 0.14), 30)
    tm = Z()
    for i, p in enumerate(tr[:-2]):
        tm = union(tm, ell(p[0], p[1], 0.004 + 0.012 * i / 30.0, soft=1.0))
    cv.glow(tm, '#ff9a3a', 0.02, 0.5)
    cv.add('#ffc080', tm * 0.6)
    ax, ay = 0.85, 0.14
    am = poly([(ax + 0.05 * math.cos(t) * (1 + 0.2 * math.sin(3 * t)), ay + 0.04 * math.sin(t) * (1 + 0.2 * math.sin(3 * t + 1))) for t in np.linspace(0, 6.28, 20)])
    cv.glow(am, '#ff7a2a', 0.03, 0.6)
    cv.shape(am, rgrad(ax - 0.02, ay - 0.02, 0.07, '#ffb060', '#b04a14'), bevel=0.018, gloss=0.4, shadow=0.3, outline=0.65, grad=0)
    return fin(cv, 'copper')


def hz_civic_sol_commons():
    cv = Canvas(8220)
    K.interior(cv, '#020818', '#122a5a', 0.5, 0.40)
    K.stars(cv, 25)
    cx, cy = 0.5, 0.38
    # the circle of linked hands: small figures holding hands round the outermost orbit
    figs = Z()
    nF, Rr = 14, 0.30
    for k in range(nF):
        a = 2 * math.pi * k / nF
        x, y = cx + Rr * math.cos(a), cy + Rr * math.sin(a) * 0.95
        ox, oy = math.cos(a), math.sin(a)
        figs = union(figs, ell(x + ox * 0.03, y + oy * 0.03, 0.017))
        figs = union(figs, line([(x - ox * 0.005, y - oy * 0.005), (x + ox * 0.02, y + oy * 0.02)], 0.026))
    cv.add('#ffd860', ring(cx, cy, Rr, Rr * 0.95, 0.012) * 0.9)
    cv.glow(figs, '#ffd860', 0.02, 0.4)
    cv.shape(figs, '#f4c848', bevel=0.006, gloss=0.6, shadow=0.2, outline=0.5, ow=0.005)
    for (rx, ry, a0, pc) in ((0.12, 0.05, 30, '#c8e0ff'), (0.18, 0.075, 200, '#7ab0ff'), (0.235, 0.10, 320, '#e0b8a0')):
        cv.add('#c8dcff', rot(ring(cx, cy, rx, ry, 0.006), 15, cx, cy) * 0.7)
        px, py = rx * math.cos(math.radians(a0)), ry * math.sin(math.radians(a0))
        t = math.radians(15)
        X_, Y_ = cx + px * math.cos(t) + py * math.sin(t), cy - px * math.sin(t) + py * math.cos(t)
        cv.shape(ell(X_, Y_, 0.02), pc, bevel=0.01, gloss=0.6, shadow=0.2, outline=0.5, ow=0.005)
    cv.glow(ell(cx, cy, 0.07), '#ffd040', 0.08, 1.0)
    cv.shape(ell(cx, cy, 0.068), rgrad(cx - 0.02, cy - 0.02, 0.08, '#fffbe0', '#ffb820'), bevel=0.02, gloss=0.8, shadow=0, outline=0.5, grad=0)
    # the open hand below, palm up
    HC = '#b8d0f0'
    cv.shape(line([(0.62, 1.08), (0.56, 0.86)], 0.16), hgrad('#c8dcf8', '#6a84b0', 0.48, 0.70), bevel=0.04, gloss=0.3, shadow=0.45, outline=0.7, grad=0)
    palm = ellr(0.50, 0.80, 0.17, 0.085, -6)
    cv.shape(palm, vgrad('#e0ecff', '#8aa4d0', 0.72, 0.88), bevel=0.04, gloss=0.4, shadow=0.45, outline=0.7, grad=0)
    for i, (x0, y0, x1, y1) in enumerate(((0.35, 0.80, 0.24, 0.74), (0.37, 0.765, 0.27, 0.69), (0.40, 0.75, 0.31, 0.665), (0.44, 0.745, 0.36, 0.655))):
        cv.shape(line([(x0, y0), (x1, y1)], 0.05 - 0.004 * i), '#d0e0fa', bevel=0.016, gloss=0.4, shadow=0.3, outline=0.7, ow=0.008)
    cv.shape(line([(0.62, 0.80), (0.70, 0.72), (0.72, 0.66)], 0.055), '#c8daf6', bevel=0.018, gloss=0.4, shadow=0.35, outline=0.7, ow=0.008)
    cv.over('#6a84b0', arc(0.50, 0.78, 0.10, 0.03, 20, 160, 0.006) * 0.6)
    return fin(cv, 'copper')


# ================================================================== VP (Purpose)
def smooth(pts, n=8):
    """Catmull-Rom curve through pts."""
    out = []
    P = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / float(n)
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 +
                                    (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    out.append(pts[-1])
    return out


def ribbon(pts, widths, soft=0.6):
    """Variable-width band along a point path."""
    Lp, Rp = [], []
    n = len(pts)
    for i in range(n):
        p = pts[i]
        a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        l = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / l, dx / l
        w = widths[i] / 2.0
        Lp.append((p[0] + nx * w, p[1] + ny * w))
        Rp.append((p[0] - nx * w, p[1] - ny * w))
    return poly(Lp + Rp[::-1], soft)


def leaf_poly(p, d, L, W, soft=0.6):
    """Lens-shaped leaf from base p along unit direction d, length L, half-width W."""
    dx, dy = d
    nx, ny = -dy, dx
    lp, rp = [], []
    for i in range(13):
        s = i / 12.0
        hw = W * math.sin(math.pi * s) ** 0.85
        cx_, cy_ = p[0] + dx * L * s, p[1] + dy * L * s
        lp.append((cx_ + nx * hw, cy_ + ny * hw))
        rp.append((cx_ - nx * hw, cy_ - ny * hw))
    return poly(lp + rp[::-1], soft)


def wheat_ear_m(x, y, ang, L=0.10, w=0.022):
    """One ear of grain centred at (x, y), rotated ang degrees counter-clockwise from upright."""
    m = Z()
    for k in range(6):
        t = -0.5 + k / 5.0
        for sgn in (-1, 1):
            m = union(m, ellr(x + sgn * w * 0.45, y + t * L * 0.9, w * 0.55, L * 0.16, sgn * 25))
    m = union(m, ell(x, y - L * 0.55, w * 0.4, L * 0.14))
    return rot(m, ang, x, y)


def hz_civic_endurance():
    cv = Canvas(8301)
    hz = 0.64
    cv.fill(vgrad('#081236', '#34407e', 0.0, hz))
    cv.add('#ff9050', np.clip(1 - (hz - YN) / 0.22, 0, 1) ** 2 * (YN < hz + 0.01) * 0.6)
    K.stars(cv, 14, region=lambda x, y: y < 0.42)
    sparkle(cv, 0.30, 0.24, 0.04, '#fff2c8')
    cv.over(vgrad('#7a5232', '#2a180c', hz, 1.0), band(hz, 2))
    n = noise(cv.rng, 18, 3)
    cv.mul(band(hz, 2) * np.clip(n - 0.45, 0, 1), 0.5)
    cv.over('#ffb070', np.clip(1 - np.abs(YN - hz) / 0.012, 0, 1) * 0.5)
    # the sealed storage jar
    jx = 0.62
    prof = [(0.30, 0.072), (0.335, 0.066), (0.365, 0.10), (0.40, 0.165), (0.46, 0.205), (0.54, 0.215), (0.63, 0.20), (0.72, 0.165), (0.80, 0.12),
            (0.845, 0.09)]
    jar = lathe(jx, prof)
    cv.mul(ell(jx + 0.04, 0.85, 0.24, 0.035, soft=4.0), 0.5)
    cv.shape(jar, cyl('#b8603a', jx, 0.215), bevel=0.04, gloss=0.35, shadow=0.55, outline=0.7, grad=0.25)
    cv.over('#6a2a14', inter(jar, band(0.445, 0.465)) * 0.8)
    wv = [(jx - 0.22 + 0.44 * i / 30.0, 0.56 + 0.014 * math.sin(i * 1.3)) for i in range(31)]
    cv.over('#5a2410', line(wv, 0.009) * jar * 0.8)
    cap = union(ell(jx, 0.30, 0.09, 0.045), rect(jx - 0.085, 0.30, jx + 0.085, 0.335))
    cv.shape(cap, vgrad('#f0e2b8', '#b09a6a', 0.25, 0.34), bevel=0.02, gloss=0.3, shadow=0.35, outline=0.65, grad=0)
    cv.shape(rect(jx - 0.088, 0.322, jx + 0.088, 0.338), '#7a3a1a', bevel=0.005, gloss=0.3, shadow=0.15, outline=0.5, ow=0.005)
    cv.shape(line([(jx + 0.06, 0.335), (jx + 0.08, 0.385)], 0.009), '#7a3a1a', bevel=0.003, shadow=0.1, outline=0.4, ow=0.004)
    cv.shape(ell(jx, 0.262, 0.042, 0.018), '#c84a2a', bevel=0.008, gloss=0.4, shadow=0.1, outline=0.5, ow=0.005)
    # the bound sheaf leaning against the jar
    bx, by = 0.36, 0.89
    tie = (0.39, 0.61)
    lean = -12
    stalks = Z()
    earl = []
    for k in range(7):
        ph = math.radians(-33 + 11 * k)
        ux_, uy_ = math.sin(ph), -math.cos(ph)
        base_ = (tie[0] + ux_ * 0.16, tie[1] + uy_ * 0.16)
        foot = (bx - 0.07 + 0.14 * k / 6.0, by)
        stalks = union(stalks, line([foot, (tie[0] + (k - 3) * 0.005, tie[1]), base_], 0.011))
        earl.append((k, base_[0] + ux_ * 0.07, base_[1] + uy_ * 0.07, -math.degrees(ph), ux_, uy_))
    cv.shape(rot(stalks, lean, bx, by), hgrad('#f4d070', '#b08a2a', 0.28, 0.5), bevel=0.006, gloss=0.4, shadow=0.45, outline=0.6, ow=0.006, grad=0)
    for (k, x, y, a, ux_, uy_) in sorted(earl, key=lambda e: abs(e[0] - 3), reverse=True):
        aw = lines([[(x + ux_ * 0.05 + dx_ * 0.012, y + uy_ * 0.05), (x + ux_ * 0.115 + dx_ * 0.03, y + uy_ * 0.115)] for dx_ in (-1, 0, 1)], 0.004)
        cv.over('#f0d070', rot(aw, lean, bx, by) * 0.9)
        em = rot(wheat_ear_m(x, y, a, 0.12, 0.03), lean, bx, by)
        cv.shape(em, vgrad('#ffe890', '#c8901e', 0.18, 0.42), bevel=0.012, gloss=0.55, shadow=0.35, outline=0.7, ow=0.007, grad=0)
    cv.shape(rot(rrect(tie[0] - 0.048, tie[1] - 0.022, tie[0] + 0.048, tie[1] + 0.022, 0.01), lean, bx, by), '#8a5a24', bevel=0.008, gloss=0.4,
             shadow=0.3, outline=0.6, ow=0.006)
    return finish_purpose(cv)


def hz_civic_ancestral_glory():
    cv = Canvas(8302)
    cv.fill(rgrad(0.45, 0.40, 0.85, '#c4281e', '#4a0604'))
    cv.add('#ff8a6a', ellr(0.30, 0.30, 0.30, 0.07, 30) * 0.12)
    # an ox shoulder blade: socket at the top, the blade flaring to a broad uneven end
    pts = [(0.44, 0.19), (0.53, 0.18), (0.57, 0.27), (0.63, 0.40), (0.70, 0.55), (0.77, 0.70), (0.815, 0.82), (0.76, 0.875), (0.66, 0.90),
           (0.56, 0.885), (0.46, 0.915), (0.36, 0.895), (0.265, 0.86), (0.29, 0.74), (0.33, 0.62), (0.375, 0.47), (0.405, 0.35), (0.42, 0.26)]
    bone = union(poly(smooth(pts + [pts[0]], 4)), ell(0.485, 0.155, 0.075, 0.052))
    bone = rot(bone, -8, 0.5, 0.55)
    n = noise(cv.rng, 22, 3)
    col = np.clip(C('#f2e6c8') * (0.86 + 0.2 * n[..., None]), 0, 1)
    cv.mul(blur(shift(bone, 0.015, 0.022), 0.02), 0.55)
    cv.shape(bone, col, bevel=0.035, gloss=0.3, shadow=0.0, outline=0.7, grad=0.2)
    cv.shape(rot(ell(0.485, 0.15, 0.048, 0.03), -8, 0.5, 0.55), '#d8c8a2', bevel=0.012, depth=-1, gloss=0.2, shadow=0, outline=0.4)
    # scorched hollows, each with its heat crack: a long split and a short branch off it
    for (x, y) in ((0.42, 0.46), (0.40, 0.61), (0.37, 0.76), (0.53, 0.77)):
        cv.over('#6a3010', ellr(x, y, 0.03, 0.044) * bone * 0.45)
        cv.over('#2a1206', ellr(x, y, 0.015, 0.027) * bone * 0.65)
        cr = union(line([(x + 0.032, y - 0.065), (x + 0.036, y - 0.04), (x + 0.03, y - 0.01), (x + 0.036, y + 0.025), (x + 0.032, y + 0.06)], 0.006),
                   line([(x + 0.034, y - 0.03), (x + 0.05, y - 0.036), (x + 0.064, y - 0.029), (x + 0.082, y - 0.036)], 0.006))
        cv.over('#120a06', cr * bone * 0.9)
    # a short column of carved pictographs (sun, hill, field, water), not a script
    sx = 0.625
    sg = union(ring(sx, 0.49, 0.02, 0.02, 0.008), ell(sx, 0.49, 0.006),
               line([(sx - 0.03, 0.575), (sx - 0.018, 0.548), (sx - 0.006, 0.572), (sx + 0.006, 0.540), (sx + 0.018, 0.572), (sx + 0.03, 0.55)], 0.008),
               sub(rrect(sx - 0.022, 0.61, sx + 0.022, 0.65, 0.006), rrect(sx - 0.014, 0.618, sx + 0.014, 0.642, 0.004)), ell(sx, 0.63, 0.006),
               line([(sx - 0.03, 0.70 + 0.008 * math.sin(i * 1.6)) if i == 0 else (sx - 0.03 + 0.012 * i, 0.70 + 0.008 * math.sin(i * 1.6)) for i in range(6)], 0.007),
               line([(sx - 0.03 + 0.012 * i, 0.725 + 0.008 * math.sin(i * 1.6)) for i in range(6)], 0.007))
    sg = rot(sg, -8, 0.5, 0.55)
    cv.over('#1a0e08', sg * bone * 0.9)
    cv.add('#ffffff', sub(shift(sg, -0.004, -0.004), sg) * bone * 0.25)
    return finish_purpose(cv)


def hz_civic_eternal_city():
    cv = Canvas(8303)
    cv.fill(vgrad('#3a2a70', '#ffb070', 0.08, 0.80))
    cv.add('#ffe0a0', rmask(0.5, 0.82, 0.5) ** 2 * 0.6)
    base = 0.90
    for (x0, x1, h) in ((0.10, 0.24, 0.12), (0.22, 0.36, 0.17), (0.64, 0.78, 0.15), (0.76, 0.90, 0.11)):
        cv.shape(rect(x0, base - h, x1, base), '#e0a066', bevel=0.008, gloss=0.2, shadow=0.2, outline=0.45, ow=0.005)
        cv.shape(poly([(x0 - 0.01, base - h + 0.005), ((x0 + x1) / 2, base - h - 0.04), (x1 + 0.01, base - h + 0.005)]), '#c05a30', bevel=0.008,
                 gloss=0.3, shadow=0.15, outline=0.45, ow=0.005)
    for (x, y, r) in ((0.25, 0.70, 0.06), (0.75, 0.73, 0.055)):
        cv.shape(rect(x - r, y, x + r, base), '#eab078', bevel=0.008, gloss=0.2, shadow=0.2, outline=0.45, ow=0.005)
        K.dome(cv, x, y, r, r * 1.05, col='#e89a50', finial='#ffe08a', gloss=0.5)
    cv.shape(rect(0.41, 0.66, 0.59, base), '#f2c890', bevel=0.012, gloss=0.3, shadow=0.3, outline=0.55)
    colm = Z()
    for x in (0.43, 0.47, 0.53, 0.57):
        colm = union(colm, rect(x - 0.008, 0.68, x + 0.008, 0.74))
    cv.over('#a86a3a', colm * 0.6)
    K.dome(cv, 0.5, 0.66, 0.095, 0.11, col='#f0a850', finial='#ffe08a', gloss=0.6, ribs=6)
    cv.add('#ffd890', rmask(0.62, 0.62, 0.3) * band(0.5, 2) * 0.25)
    # the white marble triumphal arch with three openings
    body = rect(0.16, 0.36, 0.84, 0.97)
    attic = rect(0.15, 0.265, 0.85, 0.36)
    hc = union(rect(0.385, 0.55, 0.615, 0.98), ell(0.5, 0.55, 0.115, 0.115))
    hl = union(rect(0.20, 0.71, 0.30, 0.98), ell(0.25, 0.71, 0.05, 0.05))
    hr = union(rect(0.70, 0.71, 0.80, 0.98), ell(0.75, 0.71, 0.05, 0.05))
    holes = union(hc, hl, hr)
    am = sub(union(body, attic), holes)
    cv.shape(am, hgrad('#fffaf0', '#d8ccb4', 0.15, 0.85), bevel=0.02, gloss=0.4, shadow=0.55, outline=0.7, grad=0)
    for (y0, y1) in ((0.25, 0.272), (0.35, 0.375)):
        cv.shape(rect(0.135, y0, 0.865, y1), '#fffaf0', bevel=0.008, gloss=0.4, shadow=0.3, outline=0.6)
    cv.shape(rect(0.30, 0.285, 0.70, 0.34), '#e8dfcc', bevel=0.008, depth=-1, gloss=0.2, shadow=0, outline=0.35)
    for (x0, x1) in ((0.20, 0.30), (0.70, 0.80)):
        cv.shape(rect(x0, 0.47, x1, 0.60), '#e4dac6', bevel=0.008, depth=-1, gloss=0.2, shadow=0, outline=0.35)
    for x in (0.18, 0.345, 0.655, 0.82):
        cv.shape(rect(x - 0.016, 0.395, x + 0.016, 0.97), hgrad('#ffffff', '#cfc4ae', x - 0.016, x + 0.016), bevel=0.008, gloss=0.5, shadow=0.35,
                 outline=0.6, ow=0.006, grad=0)
        cv.shape(rect(x - 0.025, 0.375, x + 0.025, 0.40), '#f0e8d8', bevel=0.005, gloss=0.4, shadow=0.15, outline=0.55, ow=0.005)
    cv.add('#ffc870', edge(am, 0.012) * hc * 0 + blur(hc, 0.02) * am * 0.25)
    return finish_purpose(cv)


def hz_civic_holy_mission():
    cv = Canvas(8304)
    hz = 0.55
    cv.fill(vgrad('#4a4c9a', '#ffb4a0', 0.0, hz))
    sx, sy = 0.64, hz
    cv.add('#ffe0b0', rmask(sx, sy, 0.45) ** 2 * 0.8)
    K.rays(cv, sx, sy, col='#fff0d0', n=11, strength=0.15, length=0.6)
    sun = inter(ell(sx, sy, 0.075), band(-1, sy))
    cv.glow(sun, '#ffd0a0', 0.05, 0.8)
    cv.over('#fff4d8', sun)
    K.hills(cv, hz - 0.012, '#b88a96', 0.01)
    cv.over(vgrad('#f0cc90', '#a87a44', hz, 1.0), band(hz + 0.004, 2))
    n = noise(cv.rng, 16, 3)
    cv.mul(band(hz + 0.004, 2) * np.clip(n - 0.5, 0, 1), 0.35)
    cl = smooth([(0.86, 1.06), (0.70, 0.90), (0.76, 0.76), (0.63, 0.66), (0.665, 0.595), (0.64, 0.556)], 8)
    ws = [0.30 * (1 - i / float(len(cl) - 1)) ** 1.6 + 0.006 for i in range(len(cl))]
    road = ribbon(cl, ws)
    cv.shape(road, vgrad('#fff0cc', '#f0d8a4', hz, 1.0), bevel=0, gloss=0, shadow=0, outline=0.3, grad=0)
    cv.over('#d8b47a', inter(ribbon(cl, [w * 0.12 for w in ws]), road) * 0.5)
    # the milestone, the closed book lying on it, the staff leaning on the book
    ms = rrect(0.19, 0.615, 0.41, 0.95, 0.05)
    cv.shape(ms, cyl('#dcd6c8', 0.30, 0.11), bevel=0.025, gloss=0.25, shadow=0.55, outline=0.7, grad=0)
    tex(cv, ms, 14, 0.2)
    cv.over('#8a8478', union(line([(0.21, 0.70), (0.39, 0.70)], 0.006), line([(0.21, 0.715), (0.39, 0.715)], 0.004)) * ms * 0.6)
    cv.shape(poly([(0.135, 0.598), (0.465, 0.598), (0.465, 0.632), (0.135, 0.632)]), '#4a2410', bevel=0.006, gloss=0.3, shadow=0.5, outline=0.65)
    cv.shape(poly([(0.145, 0.585), (0.455, 0.585), (0.455, 0.622), (0.145, 0.622)]), vgrad('#fff6dc', '#d8c49a', 0.585, 0.622), bevel=0.004, gloss=0.2,
             shadow=0, outline=0.6, ow=0.005, grad=0)
    cv.mul(lines([[(0.15, 0.594 + k * 0.009), (0.45, 0.594 + k * 0.009)] for k in range(3)], 0.003), 0.25)
    cov = poly([(0.175, 0.530), (0.425, 0.530), (0.47, 0.588), (0.13, 0.588)])
    cv.shape(cov, hgrad('#a8642c', '#5a2c10', 0.13, 0.47), bevel=0.012, gloss=0.4, shadow=0.25, outline=0.7, grad=0)
    for (x, y, sg_) in ((0.15, 0.578, 1), (0.45, 0.578, -1)):
        cv.shape(poly([(x, y + 0.008), (x + sg_ * 0.05, y + 0.008), (x + sg_ * 0.03, y - 0.028)]), '#e8b850', bevel=0.004, gloss=0.6, shadow=0,
                 outline=0.5, ow=0.004)
    cv.shape(ellr(0.30, 0.558, 0.035, 0.013), '#e8b850', bevel=0.006, gloss=0.7, shadow=0, outline=0.5, ow=0.004)
    st = line([(0.535, 0.955), (0.405, 0.20)], 0.03)
    cv.shape(st, hgrad('#d09a60', '#6a3e1c', 0.40, 0.54), bevel=0.01, gloss=0.4, shadow=0.5, outline=0.75, grad=0)
    cv.shape(ell(0.403, 0.19, 0.024), '#8a5428', bevel=0.01, gloss=0.4, shadow=0.2, outline=0.7)
    return finish_purpose(cv)


def sq_sail(cx, y0, y1, w0, w1):
    return poly(smooth([(cx - w0, y0), (cx + w0, y0), (cx + w1, y1 - 0.012), (cx, y1 + 0.006), (cx - w1, y1 - 0.012), (cx - w0, y0)], 4))


def hz_civic_mercantile_ambition():
    cv = Canvas(8305)
    hz = 0.42
    cv.fill(vgrad('#3a78c8', '#d8ecf8', 0.05, hz))
    n = noise(cv.rng, 5, 3)
    cv.over('#ffffff', np.clip((n - 0.55) * 2.4, 0, 1) * 0.35 * (YN < hz))
    K.sea(cv, '#1e64a0', hz)
    # the merchant ship
    hull = union(poly([(0.20, 0.375), (0.30, 0.385), (0.70, 0.385), (0.84, 0.365), (0.77, 0.45), (0.28, 0.455)]), rect(0.21, 0.345, 0.31, 0.39))
    for (x, top) in ((0.34, 0.17), (0.50, 0.115), (0.645, 0.145)):
        cv.shape(rect(x - 0.006, top, x + 0.006, 0.39), '#4a2a14', bevel=0.003, shadow=0.2, outline=0.5, ow=0.004)
    cv.shape(line([(0.80, 0.375), (0.90, 0.33)], 0.008), '#4a2a14', bevel=0.003, shadow=0.2, outline=0.5, ow=0.004)
    cv.shape(poly([(0.652, 0.16), (0.89, 0.335), (0.66, 0.34)]), hgrad('#ffffff', '#d8d8d0', 0.65, 0.89), bevel=0.012, gloss=0.2, shadow=0.35,
             outline=0.6, grad=0)
    for (x, top, k) in ((0.34, 0.17, 0.82), (0.50, 0.115, 1.0), (0.645, 0.145, 0.9)):
        H = 0.375 - top
        for j, (a, b) in enumerate(((0.0, 0.30), (0.33, 0.62), (0.65, 1.0))):
            w = 0.068 * k * (0.78 + 0.22 * (j + 1) / 3.0)
            sm = sq_sail(x, top + H * a + 0.008, top + H * b, w * 0.92, w)
            cv.shape(sm, hgrad('#ffffff', '#cfcfc6', x - w, x + w), bevel=0.014, gloss=0.25, shadow=0.35, outline=0.6, ow=0.006, grad=0)
    cv.shape(poly([(0.50, 0.115), (0.55, 0.125), (0.50, 0.135)]), '#c83a2a', bevel=0.003, shadow=0, outline=0.4, ow=0.004)
    cv.shape(hull, hgrad('#7a4a24', '#4a2a12', 0.2, 0.84), bevel=0.014, gloss=0.3, shadow=0.45, outline=0.7, grad=0)
    cv.over('#e0b860', inter(hull, band(0.398, 0.41)) * 0.9)
    cv.add('#ffffff', inter(band(0.448, 0.462), rect(0.24, 0, 0.82, 1)) * 0.35)
    # the counting-house table and the brass scale
    cv.shape(band(0.875, 1.2), vgrad('#7a4a26', '#3a1e0c', 0.875, 1.0), bevel=0.01, gloss=0.3, shadow=0.4, outline=0.6, grad=0)
    BR = lambda x0, x1: hgrad('#fff0a0', '#a8701c', x0, x1)
    cv.shape(rrect(0.40, 0.85, 0.60, 0.89, 0.01), BR(0.4, 0.6), bevel=0.01, gloss=0.6, shadow=0.45, outline=0.65, grad=0)
    cv.shape(rect(0.487, 0.52, 0.513, 0.86), BR(0.487, 0.513), bevel=0.008, gloss=0.6, shadow=0.4, outline=0.65, grad=0)
    tilt = 5
    cv.shape(rot(rrect(0.25, 0.522, 0.75, 0.542, 0.008), tilt, 0.5, 0.532), BR(0.25, 0.75), bevel=0.008, gloss=0.7, shadow=0.4, outline=0.65, grad=0)
    cv.shape(ell(0.5, 0.515, 0.024), '#ffe48a', bevel=0.01, gloss=0.8, shadow=0.3, outline=0.6)
    L_end = (0.5 - 0.25 * math.cos(math.radians(tilt)), 0.532 + 0.25 * math.sin(math.radians(tilt)))
    R_end = (0.5 + 0.25 * math.cos(math.radians(tilt)), 0.532 - 0.25 * math.sin(math.radians(tilt)))
    for (e, py) in ((L_end, 0.78), (R_end, 0.735)):
        ch = union(line([e, (e[0] - 0.095, py)], 0.006), line([e, (e[0] + 0.095, py)], 0.006))
        cv.shape(ch, '#c89a3a', bevel=0, shadow=0.2, outline=0.4, ow=0.004)
        pan = union(inter(ell(e[0], py, 0.11, 0.05), band(py, 2)), ell(e[0], py, 0.11, 0.016))
        if e is L_end:
            for (cxx, cyy, rr) in ((-0.05, -0.005, 1), (0.05, -0.005, 1), (0.0, -0.005, 1), (-0.025, -0.03, 1), (0.025, -0.03, 1), (0.0, -0.055, 1)):
                cv.shape(ell(e[0] + cxx, py + cyy, 0.034, 0.014), '#f6c840', bevel=0.008, gloss=0.8, shadow=0.25, outline=0.6, ow=0.005)
        else:
            cv.shape(union(rect(e[0] - 0.03, py - 0.055, e[0] + 0.03, py - 0.005), ell(e[0], py - 0.055, 0.03, 0.01)), BR(e[0] - 0.03, e[0] + 0.03),
                     bevel=0.01, gloss=0.6, shadow=0.3, outline=0.6, grad=0)
            cv.shape(ell(e[0], py - 0.068, 0.01), '#ffe48a', bevel=0.004, gloss=0.6, shadow=0, outline=0.5, ow=0.004)
        cv.shape(pan, BR(e[0] - 0.11, e[0] + 0.11), bevel=0.012, gloss=0.7, shadow=0.45, outline=0.65, grad=0)
    return finish_purpose(cv)


def hz_civic_manifest_destiny():
    cv = Canvas(8306)
    hz = 0.56
    cv.fill(vgrad('#5a1a30', '#ff8a2a', 0.06, hz - 0.04))
    cv.add('#ffd070', np.clip(1 - np.abs(YN - hz) / 0.14, 0, 1) ** 2 * 0.7 * (YN < hz + 0.02))
    sun = ell(0.5, hz - 0.055, 0.075)
    cv.glow(sun, '#ffcf60', 0.08, 0.9)
    cv.over('#fff2b8', sun)
    pts = [(XMIN - 0.1, hz + 0.01), (0.0, hz - 0.03), (0.08, hz - 0.065), (0.17, hz - 0.035), (0.26, hz - 0.085), (0.36, hz - 0.045), (0.44, hz - 0.025),
           (0.56, hz - 0.035), (0.66, hz - 0.08), (0.76, hz - 0.04), (0.86, hz - 0.07), (0.95, hz - 0.03), (XMAX + 0.1, hz - 0.02), (XMAX + 0.1, hz + 0.01)]
    cv.shape(poly(pts), vgrad('#3a4a98', '#6a70b0', hz - 0.09, hz), bevel=0.006, gloss=0.1, shadow=0, outline=0.3, grad=0)
    cv.over(vgrad('#c89a44', '#8a6020', hz, 1.0), band(hz, 2))
    n = noise(cv.rng, 34, 2)
    cv.mul(band(hz, 2) * np.clip(n - 0.5, 0, 1), 0.45)
    cv.add('#ffd080', band(hz, hz + 0.05) * np.clip(1 - (YN - hz) / 0.05, 0, 1) * 0.35)
    vx, vy = 0.5, hz
    sl = Z()
    for k in range(18):
        z = 1.0 + 0.42 * k
        y = vy + (1.04 - vy) / z
        f = (y - vy) / (1.04 - vy)
        th = 0.034 * f
        if th < 0.0025:
            continue
        sl = union(sl, rect(vx - 0.34 * f, y - th / 2, vx + 0.34 * f, y + th / 2, soft=0.5))
    cv.shape(sl, '#5a3a1e', bevel=0.004, gloss=0.25, shadow=0.35, outline=0.5, ow=0.005)
    for sgn in (-1, 1):
        xb = vx + sgn * 0.24
        rail = poly([(vx + sgn * 0.0015, vy), (xb - 0.017, 1.04), (xb + 0.017, 1.04)])
        cv.shape(rail, '#8a949e', bevel=0.004, gloss=0.6, shadow=0.35, outline=0.6, ow=0.005)
        cv.add('#fff0d0', poly([(vx + sgn * 0.001, vy), (xb - 0.006 + sgn * 0.004, 1.04), (xb + 0.004 + sgn * 0.004, 1.04)]) * 0.6)
    # the surveyor's stake with its ribbon
    cv.mul(ellr(0.835, 0.87, 0.05, 0.012, 0), 0.4)
    cv.shape(poly([(0.785, 0.62), (0.815, 0.62), (0.815, 0.84), (0.80, 0.875), (0.785, 0.84)]), hgrad('#f0c890', '#8a5a2a', 0.785, 0.815), bevel=0.008,
             gloss=0.4, shadow=0.45, outline=0.65, grad=0)
    cv.shape(poly([(0.815, 0.635), (0.875, 0.65), (0.85, 0.665), (0.885, 0.685), (0.815, 0.69)]), '#e0281e', bevel=0.008, gloss=0.4, shadow=0.35,
             outline=0.6, ow=0.006)
    return finish_purpose(cv)


def hz_civic_workshop_of_the_world():
    cv = Canvas(8307)
    cv.fill(vgrad('#b8904a', '#f6e2a0', 0.05, 0.78))
    n = noise(cv.rng, 4, 3)
    cv.over('#e8d4a0', np.clip((n - 0.5) * 2, 0, 1) * 0.4)
    stacks = ((0.21, 0.245), (0.36, 0.15), (0.64, 0.175), (0.79, 0.26))
    for (x, top) in stacks:
        K.puff(cv, x + 0.03, top - 0.035, 0.085, n=5, col='#7a7670', drift=(0.055, -0.03), a=0.85)
    cv.shape(band(0.66, 1.2), '#5a3024', bevel=0, gloss=0, shadow=0, outline=0.3)
    for i in range(-2, 10):
        x0 = 0.02 + i * 0.12
        cv.shape(poly([(x0, 0.70), (x0, 0.60), (x0 + 0.12, 0.70)]), '#4a4450', bevel=0.008, gloss=0.2, shadow=0.25, outline=0.5, ow=0.005)
        cv.shape(poly([(x0 + 0.004, 0.62), (x0 + 0.004, 0.695), (x0 + 0.03, 0.695), (x0 + 0.03, 0.645)]), '#ffd880', bevel=0, shadow=0, outline=0.3)
    for (x, top) in stacks:
        cv.shape(poly([(x - 0.036, 0.70), (x - 0.026, top), (x + 0.026, top), (x + 0.036, 0.70)]), hgrad('#c0583a', '#6a2414', x - 0.036, x + 0.036),
                 bevel=0.012, gloss=0.3, shadow=0.4, outline=0.65, grad=0)
        cv.mul(inter(poly([(x - 0.036, 0.70), (x - 0.026, top), (x + 0.026, top), (x + 0.036, 0.70)]),
                     union(band(top + 0.05, top + 0.06), band(top + 0.16, top + 0.17))), 0.35)
        cv.shape(rect(x - 0.034, top - 0.012, x + 0.034, top + 0.014), '#3a2a26', bevel=0.006, gloss=0.3, shadow=0.15, outline=0.6, ow=0.005)
    # the great iron gear wheel
    gx, gy, gr = 0.5, 0.715, 0.29
    gm = K.gear(gx, gy, gr, teeth=14, hole=0.07)
    holes = Z()
    for k in range(6):
        a0 = k * 60 + 10
        holes = union(holes, pie(gx, gy, gr * 0.64, a0, a0 + 40))
    gm = sub(gm, sub(holes, ell(gx, gy, gr * 0.27)))
    cv.shape(gm, agrad('#6a6a74', '#121214', 60), bevel=0.03, gloss=0.6, shadow=0.6, outline=0.75, grad=0)
    cv.over('#000000', ring(gx, gy, gr * 0.70, gr * 0.70, 0.008) * gm * 0.5)
    cv.shape(sub(ell(gx, gy, gr * 0.17), ell(gx, gy, gr * 0.07)), agrad('#8a8a94', '#202024', 60), bevel=0.014, gloss=0.7, shadow=0.35, outline=0.65,
             grad=0)
    return finish_purpose(cv)


def rocket_parts(cx, base, L, w, ang):
    R = lambda m: rot(m, ang, cx, base)
    body = union(rect(cx - w / 2, base - L * 0.76, cx + w / 2, base), inter(ell(cx, base - L * 0.76, w / 2, L * 0.24), band(-1, base - L * 0.76)))
    fins = union(poly([(cx - w / 2, base - L * 0.24), (cx - w * 1.2, base + L * 0.03), (cx - w / 2, base - 0.005)]),
                 poly([(cx + w / 2, base - L * 0.24), (cx + w * 1.2, base + L * 0.03), (cx + w / 2, base - 0.005)]))
    nozzle = poly([(cx - w * 0.32, base), (cx + w * 0.32, base), (cx + w * 0.42, base + L * 0.06), (cx - w * 0.42, base + L * 0.06)])
    return R(body), R(fins), R(nozzle)


def hz_civic_great_power_rivalry():
    cv = Canvas(8308)
    cv.fill(vgrad('#020618', '#1a2a6a', 0.0, 1.0))
    K.stars(cv, 40, region=lambda x, y: y < 0.6)
    specs = (('L', 0.375, -6, '#d42a20', '#8a140e', '#f4f4f4'), ('R', 0.625, 6, '#f6f6f2', '#c8ccd4', '#1e48b0'))
    L, w, base = 0.40, 0.072, 0.60
    for (_, x, ang, *_r) in specs:
        a = math.radians(ang)
        dx, dy = math.sin(a), math.cos(a)
        nx_, ny_ = x + dx * L * 0.06, base + dy * L * 0.06
        pm = Z()
        for i in range(16):
            t = i / 15.0
            r_ = 0.022 + 0.085 * t
            pm = union(pm, ell(nx_ + dx * 0.48 * t + 0.012 * math.sin(i * 1.9), ny_ + dy * 0.48 * t, r_, r_ * 0.9, soft=3.0))
        cv.glow(pm, '#ffffff', 0.04, 0.35)
        cv.over(vgrad('#ffffff', '#c8d0e0', base, 1.05), np.clip(pm * 1.2, 0, 1))
        cv.mul(shift(pm, 0.02, 0.0) * (1 - pm), 0.15)
        cv.glow(ell(nx_ + dx * 0.025, ny_ + dy * 0.025, 0.03), '#ffb040', 0.04, 0.9)
        cv.over('#fff2c0', ell(nx_ + dx * 0.02, ny_ + dy * 0.02, 0.018, 0.03))
    for (side, x, ang, body_c, fin_c, band_c) in specs:
        body, fins, nozzle = rocket_parts(x, base, L, w, ang)
        cv.shape(nozzle, '#6a7078', bevel=0.006, gloss=0.5, shadow=0.3, outline=0.6, ow=0.005)
        cv.shape(fins, fin_c, bevel=0.01, gloss=0.4, shadow=0.4, outline=0.65)
        cv.shape(body, hgrad(lighten(body_c, 0.25), darken(body_c, 0.3), x - w / 2, x + w / 2), bevel=0.022, gloss=0.7, shadow=0.5, outline=0.7, grad=0)
        R = lambda m: rot(m, ang, x, base)
        if side == 'L':
            cv.over('#f4f4f0', R(band(base - L * 0.98, base - L * 0.86)) * body)
            cv.over('#8a140e', R(band(base - L * 0.30, base - L * 0.27)) * body * 0.8)
        else:
            cv.over(band_c, R(band(base - L * 0.62, base - L * 0.52)) * body)
            cv.over(band_c, R(band(base - L * 0.99, base - L * 0.90)) * body)
        cv.shape(R(ell(x, base - L * 0.70, w * 0.2)), '#9ad0ff' if side == 'L' else '#1e2a40', bevel=0.006, gloss=0.8, shadow=0, outline=0.5,
                 ow=0.004)
    return finish_purpose(cv)


def hz_civic_high_frontier():
    cv = Canvas(8309)
    K.space(cv, '#02040c', nstars=55)
    cv.add('#fff0c0', rmask(0.02, 0.06, 0.65) ** 2 * 0.35)
    K.planet(cv, 0.80, 0.80, 0.075, 'earth')
    A, B = (0.21, 0.63), (0.75, 0.40)
    ux, uy = B[0] - A[0], B[1] - A[1]
    Ln = math.hypot(ux, uy)
    ux, uy = ux / Ln, uy / Ln
    nx, ny = uy, -ux
    c25, s25 = math.cos(math.radians(26)), math.sin(math.radians(26))

    def petal(sgn, spread, w0, w1, Lp):
        h = (B[0] + sgn * nx * 0.072, B[1] + sgn * ny * 0.072)
        cs, sn = math.cos(math.radians(spread)), math.sin(math.radians(spread))
        d = (-ux * cs + sgn * nx * sn, -uy * cs + sgn * ny * sn)
        t = (h[0] + d[0] * Lp, h[1] + d[1] * Lp)
        return poly([h, (h[0] + sgn * nx * w0, h[1] + sgn * ny * w0), (t[0] + sgn * nx * w1, t[1] + sgn * ny * w1), t]), t
    MIR = lambda: agrad('#fffdf0', '#d8a850', 120)
    back, _ = petal(1, 9, 0.025, 0.04, 0.42)
    cv.shape(back, '#8a96a8', bevel=0.006, gloss=0.6, shadow=0.3, outline=0.6, ow=0.005)
    up, tu = petal(1, 27, 0.05, 0.11, 0.40)
    cv.glow(up, '#fff0b0', 0.03, 0.5)
    cv.shape(up, MIR(), bevel=0.01, gloss=0.9, shadow=0.4, outline=0.65, grad=0)
    cv.add('#ffffff', inter(up, line([(tu[0] + 0.05, tu[1] - 0.02), (B[0] - 0.12, B[1] - 0.09)], 0.012)) * 0.6)
    M = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)
    deg = math.degrees(math.atan2(-uy, ux))
    body = rot(rrect(M[0] - Ln / 2, M[1] - 0.075, M[0] + Ln / 2, M[1] + 0.075, 0.03), deg, M[0], M[1])
    d = (XN - M[0]) * nx + (YN - M[1]) * ny
    prof = 0.55 + 0.75 * np.clip(1 - ((d - 0.025) / 0.085) ** 2, 0, 1)
    cv.shape(body, np.clip(C('#d8dee8') * prof[..., None], 0, 1), bevel=0.02, gloss=0.7, shadow=0.5, outline=0.7, grad=0)
    for lo, hi in ((0.012, 0.036), (-0.040, -0.016)):
        cv.over('#16305a', body * ((d > lo) & (d < hi)).astype(np.float32) * 0.85)
        cv.add('#7ab0e8', body * ((d > lo) & (d < lo + 0.006)).astype(np.float32) * 0.6)
    rb = Z()
    for k in range(1, 6):
        p = (A[0] + ux * Ln * k / 6.0, A[1] + uy * Ln * k / 6.0)
        rb = union(rb, line([(p[0] + nx * 0.08, p[1] + ny * 0.08), (p[0] - nx * 0.08, p[1] - ny * 0.08)], 0.005))
    cv.mul(rb * body, 0.3)
    cv.shape(rot(ell(A[0] + ux * 0.01, A[1] + uy * 0.01, 0.022, 0.074), deg, A[0] + ux * 0.01, A[1] + uy * 0.01), '#9aa4b2', bevel=0.012, gloss=0.5,
             shadow=0, outline=0.6)
    dn, td = petal(-1, 27, 0.05, 0.11, 0.40)
    cv.glow(dn, '#fff0b0', 0.03, 0.4)
    cv.shape(dn, MIR(), bevel=0.01, gloss=0.9, shadow=0.45, outline=0.65, grad=0)
    cv.add('#ffffff', inter(dn, line([(td[0] + 0.02, td[1] - 0.06), (B[0] - 0.05, B[1] + 0.12)], 0.012)) * 0.5)
    return finish_purpose(cv)


def hz_civic_harvest_of_the_sun():
    cv = Canvas(8310)
    cv.fill(vgrad('#020204', '#07060c', 0.0, 1.0))
    K.stars(cv, 25)
    cx, cy = 0.5, 0.52
    orbits = [(0.355, 0.11, -18, 15), (0.31, 0.13, 32, 13), (0.27, 0.095, 78, 11)]
    coll = []
    for oi, (rx, ry, tilt, n) in enumerate(orbits):
        ca, sa = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
        cv.add('#c89a3a', rot(ring(cx, cy, rx, ry, 0.004), tilt, cx, cy) * 0.35)
        for k in range(n):
            t = 2 * math.pi * k / n + oi * 0.4
            lx, ly = rx * math.cos(t), ry * math.sin(t)
            x, y = cx + lx * ca + ly * sa, cy - lx * sa + ly * ca
            coll.append((math.sin(t) > 0, x, y, 0.021 + 0.006 * ((k * 7 + oi) % 3), (k * 5 + oi * 3) % 6 == 0))

    def draw(front):
        for (f, x, y, s, b) in coll:
            if f != front:
                continue
            col = vgrad('#fff0a0', '#c8901c', y - s, y + s) if front else vgrad('#c8a050', '#6a4a10', y - s, y + s)
            cv.shape(hex_m(x, y, s), col, bevel=0.008, gloss=0.8, shadow=0.2, outline=0.55, ow=0.004, grad=0)
            if b and front:
                sparkle(cv, x - s * 0.3, y - s * 0.3, 0.045, '#fff8e0')
    draw(False)
    cv.glow(ell(cx, cy, 0.14), '#ffb020', 0.14, 1.0)
    cv.glow(ell(cx, cy, 0.12), '#fff0a0', 0.05, 1.0)
    cv.shape(ell(cx, cy, 0.115), rgrad(cx - 0.02, cy - 0.02, 0.13, '#ffffff', '#ffd23a'), bevel=0.02, gloss=0.3, shadow=0, outline=0, grad=0)
    draw(True)
    return finish_purpose(cv, True)


def hz_civic_beyond_the_cradle():
    cv = Canvas(8311)
    K.space(cv, '#0c1246', nstars=45)
    for (x, y, r) in ((0.32, 0.22, 0.03), (0.80, 0.34, 0.025), (0.22, 0.42, 0.02), (0.74, 0.14, 0.02)):
        sparkle(cv, x, y, r, '#e8f0ff', 0.9)
    ex, ey, er = 0.5, 0.63, 0.27
    disc = ell(ex, ey, er)
    cv.over('#060c26', disc)
    for (x, y) in ((0.42, 0.78), (0.47, 0.80), (0.55, 0.79), (0.60, 0.76), (0.38, 0.74), (0.51, 0.76)):
        cv.add('#ffcf70', ell(x, y, 0.005, soft=1.0) * 0.8)
    cres = sub(disc, ell(ex, ey - 0.045, er * 0.99))
    cv.glow(cres, '#5aaaff', 0.04, 0.9)
    cv.over(vgrad('#3a8ae0', '#e8f6ff', ey + er - 0.08, ey + er), cres)
    cv.add('#4a9aff', sub(ell(ex, ey, er + 0.014), disc) * np.clip((YN - ey) / er, 0, 1) * 0.7)
    # the beam, and the light sail it pushes outward
    sx, sy = 0.60, 0.24
    bm = poly([(0.47, 0.86), (0.53, 0.86), (sx + 0.03, sy + 0.04), (sx - 0.03, sy + 0.04)])
    cv.glow(bm, '#b07aff', 0.03, 0.5)
    cv.add('#d8b8ff', blur(bm, 0.006) * 0.55)
    sail = poly([(sx, sy - 0.12), (sx + 0.13, sy - 0.005), (sx, sy + 0.10), (sx - 0.13, sy - 0.005)])
    cv.glow(sail, '#d8c8ff', 0.03, 0.6)
    cv.shape(sail, agrad('#ffffff', '#8a94b0', 60), bevel=0.01, gloss=0.9, shadow=0.3, outline=0.6, grad=0)
    cv.over('#7a84a0', inter(sail, union(line([(sx, sy - 0.12), (sx, sy + 0.10)], 0.004), line([(sx - 0.13, sy - 0.005), (sx + 0.13, sy - 0.005)], 0.004))) * 0.6)
    cv.shape(ell(sx, sy - 0.005, 0.016), '#ffe08a', bevel=0.006, gloss=0.8, shadow=0, outline=0.5, ow=0.004)
    return finish_purpose(cv, True)


def hz_civic_biophilia():
    cv = Canvas(8312)
    cv.fill(rgrad(0.5, 0.35, 0.85, '#dcf2ff', '#4a9ce0'))
    cv.shape(line([(0.27, 0.77), (0.13, 0.91)], 0.03), '#5a9a2a', bevel=0.01, gloss=0.4, shadow=0.45, outline=0.65)
    lf = X.leaf(0.50, 0.52, 1.0, -135)
    cv.shape(lf, rgrad(0.40, 0.42, 0.62, '#9aea60', '#2a8a2a'), bevel=0.05, gloss=0.5, shadow=0.55, outline=0.7, grad=0)
    G = '#f2c84a'
    pc, pr = (0.50, 0.52), 0.165
    globe = ell(pc[0], pc[1], pr)
    cv.over(rgrad(pc[0] - 0.05, pc[1] - 0.05, 0.22, '#8ad8ff', '#2a7ac8'), globe * 0.85)
    conts = union(poly(smooth([(0.37, 0.43), (0.44, 0.39), (0.47, 0.42), (0.45, 0.46), (0.47, 0.49), (0.44, 0.53), (0.46, 0.58), (0.44, 0.65),
                               (0.415, 0.62), (0.405, 0.55), (0.38, 0.51), (0.37, 0.43)], 4)),
                  poly(smooth([(0.51, 0.40), (0.58, 0.375), (0.65, 0.41), (0.665, 0.47), (0.62, 0.48), (0.60, 0.52), (0.615, 0.585), (0.585, 0.64),
                               (0.555, 0.60), (0.545, 0.53), (0.515, 0.50), (0.53, 0.45), (0.51, 0.40)], 4)),
                  ellr(0.615, 0.635, 0.022, 0.012, 20))
    conts = inter(conts, ell(pc[0], pc[1], pr - 0.01))
    cv.over(vgrad('#9aea60', '#3a9a2a', 0.38, 0.66), conts)
    cv.add('#ffffff', inter(globe, ellr(pc[0] - 0.07, pc[1] - 0.08, 0.05, 0.025, 40)) * 0.35)
    veins = union(ring(pc[0], pc[1], pr, pr, 0.013), edge(conts, 0.008),
                  line([(0.26, 0.76), (pc[0] - pr * 0.707, pc[1] + pr * 0.707)], 0.016),
                  line([(pc[0] + pr * 0.707, pc[1] - pr * 0.707), (0.75, 0.27)], 0.013))
    for (t, sgn) in ((0.12, 1), (0.12, -1), (0.80, 1), (0.80, -1), (0.92, 1), (0.92, -1)):
        bx, by = 0.26 + (0.75 - 0.26) * t, 0.76 + (0.27 - 0.76) * t
        if sgn > 0:
            ex_, ey_ = bx + 0.10, by + 0.05
        else:
            ex_, ey_ = bx - 0.05, by - 0.10
        veins = union(veins, line(bez((bx, by), ((bx + ex_) / 2 + 0.02 * sgn, (by + ey_) / 2 - 0.02), (ex_, ey_), 10), 0.009))
    for a in (200, 250, 20, 70):
        x0, y0 = pc[0] + pr * math.cos(math.radians(a)), pc[1] + pr * math.sin(math.radians(a))
        x1, y1 = pc[0] + (pr + 0.10) * math.cos(math.radians(a - 25)), pc[1] + (pr + 0.10) * math.sin(math.radians(a - 25))
        veins = union(veins, line([(x0, y0), (x1, y1)], 0.009))
    veins = inter(veins, lf)
    cv.shape(veins, vgrad('#fff0a0', '#c8961e', 0.2, 0.8), bevel=0.004, gloss=0.6, shadow=0.2, outline=0.35, ow=0.004, grad=0)
    dm = X.drop(0.79, 0.265, 0.10)
    cv.shape(dm, rgrad(0.78, 0.27, 0.06, '#ffffff', '#4aa8ff'), bevel=0.015, gloss=0.9, shadow=0.35, outline=0.6, ow=0.005, grad=0)
    cv.add('#ffffff', ell(0.776, 0.262, 0.008, 0.014) * 0.8)
    return finish_purpose(cv, True)


def hz_civic_league_of_peace():
    cv = Canvas(8313)
    K.interior(cv, '#030a2c', '#1a3a8c', 0.5, 0.50)
    K.stars(cv, 22)
    cx, cy, R_ = 0.5, 0.55, 0.32
    SV = agrad('#ffffff', '#8a96a8', 60)
    cv.shape(arc(cx, cy, R_, R_, -62, 242, 0.016), SV, bevel=0.006, gloss=0.7, shadow=0.4, outline=0.6, ow=0.006, grad=0)
    lm, om = Z(), Z()
    for k in range(17):
        t = math.radians(-50 + k * 17.5)
        px, py = cx + R_ * math.cos(t), cy + R_ * math.sin(t)
        tx, ty = -math.sin(t), math.cos(t)
        side = 1 if k % 2 == 0 else -1
        rx_, ry_ = math.cos(t), math.sin(t)
        d = (tx * 0.80 + rx_ * 0.60 * side, ty * 0.80 + ry_ * 0.60 * side)
        dl = math.hypot(*d)
        lm = union(lm, leaf_poly((px, py), (d[0] / dl, d[1] / dl), 0.105, 0.019))
        if k % 4 == 1:
            om = union(om, ell(px - rx_ * 0.035 * side, py - ry_ * 0.035 * side, 0.016, 0.02))
    cv.shape(lm, SV, bevel=0.008, gloss=0.8, shadow=0.4, outline=0.6, ow=0.005, grad=0)
    cv.shape(om, '#c8d8f0', bevel=0.008, gloss=0.9, shadow=0.3, outline=0.6, ow=0.005)
    P = ((0.5, 0.40), (0.375, 0.635), (0.625, 0.635))
    gl = lines([[P[0], P[1]], [P[1], P[2]], [P[2], P[0]]], 0.012)
    cv.glow(gl, '#ffd860', 0.02, 0.7)
    cv.over('#ffe08a', gl)
    for (x, y), body in zip(P, ('earth', 'mars', 'jupiter')):
        K.planet(cv, x, y, 0.072, body)
    return finish_purpose(cv, True)


def hz_civic_keepers_of_memory():
    cv = Canvas(8314)
    cv.fill('#0a0604')
    vx, vy = 0.5, 0.52
    op = union(inter(ell(0.5, 0.47, 0.27, 0.27), band(-1, 0.47)), rect(0.23, 0.47, 0.77, 1.1))
    # the two walls of shelves running into the dark
    xL, xF = 0.23, 0.435
    pal = [C(c) for c in ('#7a2a1c', '#2a4a7a', '#3a6a3a', '#a8782a', '#5a2a4a', '#8a5a2a', '#e8d8b0', '#4a3a2a')]
    for side in (-1, 1):
        if side < 0:
            dd = np.clip((XN - xL) / (xF - xL), 0, 1)
            wall = (XN >= xL) & (XN <= xF)
        else:
            dd = np.clip(((1 - XN) - xL) / (xF - xL), 0, 1)
            wall = (XN >= 1 - xF) & (XN <= 1 - xL)
        sc = 1 - 0.74 * dd
        h = (YN - vy) / (0.48 * sc)
        wz = 1.0 / (1.0 - 0.72 * dd)
        idx = np.floor(wz * 9).astype(int)
        shelf_band = np.abs((h * 5 + 0.5) - np.round(h * 5 + 0.5)) < 0.06
        colr = np.zeros((H, W, 3), np.float32)
        for i, c in enumerate(pal):
            colr[(idx * 5 + np.floor(h * 5 + 0.5).astype(int) * 3) % len(pal) == i] = c
        hh = (h * 5 + 0.5) - np.floor(h * 5 + 0.5)
        colr = colr * (0.7 + 0.5 * np.clip(1 - hh, 0, 1))[..., None]
        colr[shelf_band] = C('#6a4a2a')
        edge_l = (np.abs(wz * 9 - np.round(wz * 9)) < 0.06)
        colr[edge_l & ~shelf_band] *= 0.5
        fade = np.clip(1 - dd, 0, 1) ** 1.3
        m = (wall & (np.abs(h) < 1.0)).astype(np.float32)
        cv.over(np.clip(colr * fade[..., None], 0, 1), _ndi.gaussian_filter(m, 0.8) * op)
    flo = poly([(0.23, 1.0), (0.77, 1.0), (1 - xF, vy + 0.48 * 0.26), (xF, vy + 0.48 * 0.26)])
    cv.over(vgrad('#120a06', '#5a4030', vy + 0.12, 1.0), flo * op)
    cv.mul(rmask(vx, vy, 0.22) * op, 0.6)
    # the stone archway
    stone = sub(window_inside(), op)
    n = noise(cv.rng, 12, 3)
    cv.shape(stone, np.clip(C('#c4a47a') * (0.82 + 0.3 * n[..., None]), 0, 1), bevel=0.02, gloss=0.2, shadow=0, outline=0.5, grad=0.2)
    jm = Z()
    for a in range(190, 360, 20):
        t = math.radians(a)
        jm = union(jm, line([(0.5 + 0.275 * math.cos(t), 0.47 + 0.275 * math.sin(t)), (0.5 + 0.47 * math.cos(t), 0.47 + 0.47 * math.sin(t))], 0.005))
    for y in (0.56, 0.66, 0.76, 0.86):
        jm = union(jm, line([(0.0, y), (0.23, y)], 0.005), line([(0.77, y), (1.0, y)], 0.005))
    cv.mul(jm * stone, 0.45)
    cv.mul(np.clip(blur(shift(stone, 0.01, 0.015), 0.012) - stone, 0, 1) * op, 0.6)
    # the golden record standing in the opening
    rx_, ry_, rr = 0.5, 0.62, 0.175
    cv.shape(poly([(0.44, 0.88), (0.56, 0.88), (0.53, 0.78), (0.47, 0.78)]), '#3a2a1e', bevel=0.008, gloss=0.3, shadow=0.45, outline=0.6)
    cv.glow(ell(rx_, ry_, rr), '#ffcf60', 0.04, 0.45)
    disc = ell(rx_, ry_, rr)
    cv.shape(disc, rgrad(rx_ - 0.05, ry_ - 0.06, 0.24, '#fff0a0', '#a8701c'), bevel=0.02, gloss=0.8, shadow=0.55, outline=0.7, grad=0)
    gr = Z()
    for k in range(7):
        r_ = 0.065 + k * 0.015
        gr = union(gr, ring(rx_, ry_, r_, r_, 0.004))
    cv.mul(gr * disc, 0.3)
    cv.shape(ell(rx_, ry_, 0.055), rgrad(rx_ - 0.02, ry_ - 0.02, 0.07, '#fff6c8', '#d8a838'), bevel=0.01, gloss=0.6, shadow=0, outline=0.45, grad=0)
    cv.shape(ell(rx_, ry_, 0.012), '#1a1008', bevel=0, shadow=0, outline=0.3)
    cv.add('#ffffff', inter(disc, ellr(rx_ - 0.07, ry_ - 0.07, 0.03, 0.10, 45)) * 0.35)
    sparkle(cv, rx_ - 0.09, ry_ - 0.10, 0.05, '#fffbe8')
    return finish_purpose(cv, True)


# ==== END OF SCENES ====

ICONS = {k: v for k, v in list(globals().items()) if k.startswith('hz_civic_') and callable(v)}

ORDER_VA = ['hz_civic_futarchy', 'hz_civic_demarchy', 'hz_civic_open_government', 'hz_civic_polycentric_governance',
            'hz_civic_trustees_of_posterity', 'hz_civic_franchise_of_minds', 'hz_civic_deterrence', 'hz_civic_human_control',
            'hz_civic_interfaith_dialogue', 'hz_civic_ecotheology', 'hz_civic_morphological_freedom', 'hz_civic_plural_personhood',
            'hz_civic_restorative_justice', 'hz_civic_cognitive_liberty']
ORDER_VB = ['hz_civic_peer_production', 'hz_civic_asteroid_homesteading', 'hz_civic_national_insurance', 'hz_civic_longevity_dividend',
            'hz_civic_clearing_union', 'hz_civic_water_standard', 'hz_civic_collective_bargaining', 'hz_civic_right_to_disconnect',
            'hz_civic_mass_higher_education', 'hz_civic_lifelong_learning', 'hz_civic_language_academies', 'hz_civic_plain_language',
            'hz_civic_climate_passport', 'hz_civic_upload_citizenship', 'hz_civic_latifundia', 'hz_civic_bioregenerative_farming',
            'hz_civic_debris_mitigation', 'hz_civic_planetary_protection', 'hz_civic_planetary_defense_coalition', 'hz_civic_sol_commons']
ORDER_VP = ['hz_civic_endurance', 'hz_civic_ancestral_glory', 'hz_civic_eternal_city', 'hz_civic_holy_mission',
            'hz_civic_mercantile_ambition', 'hz_civic_manifest_destiny', 'hz_civic_workshop_of_the_world', 'hz_civic_great_power_rivalry',
            'hz_civic_high_frontier', 'hz_civic_harvest_of_the_sun', 'hz_civic_beyond_the_cradle', 'hz_civic_biophilia',
            'hz_civic_league_of_peace', 'hz_civic_keepers_of_memory']


def _chunk_sheets(groups):
    """Review sheets (true 64 px shown 2x, 48 px, 192 px preview): out/r8_civics_icon_N.png, at most 15 per sheet."""
    from PIL import ImageDraw as _D
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
    paths = []
    for n, ch in enumerate(groups, 1):
        c = 5
        rows = (len(ch) + c - 1) // c
        sh_ = Image.new('RGB', (c * 340 + 8, rows * 222 + 8), (40, 40, 44))
        d = _D.Draw(sh_)
        for i, k in enumerate(ch):
            x, y = 8 + (i % c) * 340, 8 + (i // c) * 222
            try:
                sm = Image.open(os.path.join(out, 'png', k + '.png')).convert('RGB')
                bg = Image.open(os.path.join(out, 'big', k + '.png')).convert('RGB')
            except Exception:
                continue
            sh_.paste(sm.resize((128, 128), Image.NEAREST), (x, y))
            sh_.paste(sm.resize((48, 48), Image.LANCZOS), (x + 40, y + 140))
            sh_.paste(bg, (x + 136, y))
            d.text((x, y + 198), k[9:52], fill=(220, 220, 220))
        p = os.path.join(out, 'r8_civics_icon_%d.png' % n)
        sh_.save(p)
        paths.append(p)
    return paths


def _groups():
    allk = [k for k in ORDER_VA + ORDER_VB + ORDER_VP if k in ICONS]
    va = [k for k in ORDER_VA if k in ICONS]
    vb = [k for k in ORDER_VB if k in ICONS]
    vp = [k for k in ORDER_VP if k in ICONS]
    gs = [va, vb[:10], vb[10:], vp]
    return [g for g in gs if g], allk


if __name__ == '__main__':
    from sheet import run
    groups, allk = _groups()
    if len(sys.argv) > 1 and sys.argv[1] == 'sheets':
        for p in _chunk_sheets(groups):
            print(p)
        sys.exit(0)
    keys = [k for k in sys.argv[1:] if k in ICONS] or allk
    run('icons_r8_civics', 'r8_civics_all', keys=keys, procs=2, cols=10)
    for p in _chunk_sheets(groups):
        print(p)
    print('R8CIV_DONE')
