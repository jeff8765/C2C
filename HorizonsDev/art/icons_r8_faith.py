"""Horizons round 8 "Crescendo", painter "faith": religions (FA, FB), corporations (FC), Preparedness (YP), specialists (YS).

99 icons and 11 splashes.  Finishes: technology 'azure' (emblem, no badge); religion button 'gold' (no badge);
corporation sign 'copper'; specialist 'bronze'; unit 'jade'; building 'bronze' before the Industrial era, 'steel'
from it on; space buildings by body (Luna / cislunar 'steel', Titan 'copper', Mars-type surface 'copper', deep space
'violet'); World Wonder and holy-city shrine 'gold' + gold badge; National Wonder 'silver' + silver badge;
Preparedness level buildings 'steel'.

Living traditions are painted from public imagery only: no closed ceremony, no sacred-secret design, no deity drawn as
a person.  The painted rock shelter shows an X-ray barramundi and hand stencils, not a Wandjina (the building's own
text says the right to paint those belongs to particular people); Bon is the sacred mountain under sun and moon, never
the yungdrung; carved mantras and inscriptions are strokes, never letters.  The Spiritist hospital wears a green
cross: the red cross is a protected emblem.

Render:  python icons_r8_faith.py [ids]                    (two worker processes; sheets out/r8_faith_icon_N.png)
         PAINT_MODE=splash python icons_r8_faith.py [ids]  (sheets out/r8_faith_splash_N.png)
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
from icons_r2_fw_a import rects, lines, ells, polys, glowdot, lattice, blade, globe
from icons_r2_ev import hmask, vmask, rmask, bez, sag, sparkles, rim
from icons_r4_qa import body, hd, sline, spoly, cr, ellp, arcpts, rp, tfm, laurel, motion
import kit_scenery as KS

HERE = os.path.dirname(os.path.abspath(__file__))
ICON = (MODE == 'icon')
XL, XR = XMIN - 0.06, XMAX + 0.06
ICONS = {}
SPLASH = []


def reg(splash=False):
    def deco(f):
        ICONS[f.__name__] = f
        if splash:
            SPLASH.append(f.__name__)
        return f
    return deco


# ====================================================================== general helpers
def mw(a, b):
    return a if ICON else b


def S(cv, m, col, bv=0.01, gloss=0.25, sh=0.3, ol=0.5, ow=0.006, depth=1.0, grad=0.18):
    cv.shape(m, col, bevel=bv, depth=depth, gloss=gloss, shadow=sh, outline=ol, ow=ow, grad=grad)


def D(cv, m, col, bv=0.004, gloss=0.2, ol=0.0, ow=0.005, depth=1.0):
    cv.shape(m, col, bevel=bv, depth=depth, gloss=gloss, shadow=0, outline=ol, ow=ow)


def texture(cv, m, amt=0.2, scale=40, octv=2):
    n = noise(cv.rng, scale, octv)
    cv.img = np.clip(cv.img * (1 - (m * amt * (n - 0.5) * 2)[..., None]), 0, 1)


def field(cv, inner, outer, cx=0.5, cy=0.42, r=0.8, tex=0.12, scale=6):
    cv.fill(rgrad(cx, cy, r, inner, outer, 0.9))
    if tex:
        n = noise(cv.rng, scale, 3)
        cv.img = np.clip(cv.img * (1 - tex / 2 + tex * n[..., None]), 0, 1)


def skyfill(cv, top, bottom, horizon=0.76, clouds=0.3, cl='#ffffff', scale=5):
    cv.fill(vgrad(top, bottom, 0.0, horizon))
    if clouds:
        n = noise(cv.rng, scale, 3)
        cv.over(cl, np.clip((n - 0.55) * 2.4, 0, 1) * clouds * np.clip(1.15 - YN / max(horizon, 0.01), 0, 1))


def sundisc(cv, x, y, r, col='#fff4c8', glow='#ffd880', reach=4.5, a=0.75):
    d = np.sqrt((XN - x) ** 2 + (YN - y) ** 2)
    cv.add(glow, np.clip(1 - d / (r * reach), 0, 1) ** 2 * a)
    cv.over(col, ell(x, y, r, soft=1.5))


def ground(cv, y, col, tex=0.25, scale=14, light=0.12, dark=0.38):
    g = vgrad(lighten(col, light), darken(col, dark), y, 1.0)
    n = noise(cv.rng, scale, 3)
    cv.over(np.clip(g * (1 - tex / 2 + tex * n[..., None]), 0, 1), band(y, 1.06, 1.0))


def ground(cv, y, col, tex=0.25, scale=14, light=0.12, dark=0.38):  # noqa: F811  (December 2026: the older one above stays as reference)
    return KS.free_ground(cv, y, lighten(col, light), darken(col, dark), tex, scale)


def ridge(cv, pts, col, bv=0.02, sh=0.0, ol=0.3, light=0.08, dark=0.3, gloss=0.05):
    """Hill / mountain silhouette through crest points (x, y), closed down to the bottom edge."""
    P = list(pts)
    m = poly([(P[0][0], 1.1)] + P + [(P[-1][0], 1.1)])
    top = min(p[1] for p in P)
    cv.shape(m, vgrad(lighten(col, light), darken(col, dark), top, 1.0), bevel=bv, gloss=gloss, shadow=sh, outline=ol, grad=0)
    return m


def tufts(cv, y0, y1, col, n=26, h=0.04, w=0.006, x0=None, x1=None):
    x0 = XL if x0 is None else x0
    x1 = XR if x1 is None else x1
    segs = []
    for _ in range(int(n * (x1 - x0))):
        x, y = x0 + (x1 - x0) * cv.rng.random(), y0 + (y1 - y0) * cv.rng.random()
        hh = h * (0.6 + 0.8 * cv.rng.random())
        segs += [((x, y), (x - hh * 0.35, y - hh)), ((x, y), (x + hh * 0.3, y - hh * 0.85)), ((x, y), (x + 0.02 * hh, y - hh * 1.1))]
    if segs:
        cv.shape(lines(segs, w), col, bevel=0, shadow=0.1, outline=0.25, ow=0.004, grad=0.3)


def spinifex(cv, x, y, s, col='#b4ac4c'):
    segs = []
    for k in range(13):
        a = math.radians(-172 + 164 * k / 12.0)
        L = s * (0.72 + 0.28 * math.sin(k * 1.7) ** 2)
        segs.append(((x, y), (x + L * math.cos(a), y + L * 0.72 * math.sin(a))))
    m = union(lines(segs, max(0.004, s * 0.07)), ell(x, y, s * 0.55, s * 0.3) * band(-1, y))
    cv.shape(m, col, bevel=0.004, shadow=0.3, outline=0.45, ow=0.004, gloss=0.2)


def gum_tree(cv, x, base, s, trunk='#e6dfd2', leaf='#7f9c80', lean=0.0, burnt=0.0):
    tx = x + lean * s
    tr = union(sline([(x, base), (x + lean * s * 0.5, base - s * 0.45), (tx, base - s * 0.78)], s * 0.065),
               sline([(x + lean * s * 0.45, base - s * 0.42), (x + lean * s * 0.45 - s * 0.2, base - s * 0.70)], s * 0.035),
               sline([(x + lean * s * 0.6, base - s * 0.52), (x + lean * s * 0.6 + s * 0.22, base - s * 0.80)], s * 0.03))
    S(cv, tr, trunk, bv=s * 0.025, gloss=0.3, sh=0.25, ol=0.45)
    if burnt:
        cv.over('#1e1814', tr * vmask(base - s * 0.28, base) * burnt)
    cl = [(tx + u * s, base + v * s, r * s * 1.15, r * s * 0.8) for (u, v, r) in
          ((-0.22, -0.74, 0.13), (0.22, -0.82, 0.14), (0.0, -0.96, 0.15), (-0.08, -0.80, 0.11), (0.12, -0.66, 0.10), (-0.3, -0.62, 0.08))]
    cm = ells(cl)
    S(cv, cm, leaf, bv=s * 0.05, gloss=0.1, sh=0.25, ol=0.4)
    cv.mul(cm * np.clip((noise(cv.rng, 12.0 / max(s, 0.05), 2) - 0.5) * 3, 0, 1), 0.3)
    cv.add('#eef4dc', cm * vmask(base - s * 0.6, base - s * 1.1) * 0.12)


# ------------------------------------------------------------------ dots, bands, ticks
def dots_on(pts, r, soft=0.7):
    return ells([(x, y, r, r) for (x, y) in pts], soft)


def ring_pts(cx, cy, r, spacing, a0=0.0, a1=360.0):
    full = abs(a1 - a0) >= 359.9
    n = max(3, int(math.radians(abs(a1 - a0)) * r / spacing))
    out = []
    for i in range(n if full else n + 1):
        a = math.radians(a0 + (a1 - a0) * i / float(n))
        out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out


def path_pts(pts, spacing):
    out = []
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / spacing))
        out += [(x0 + (x1 - x0) * k / float(n), y0 + (y1 - y0) * k / float(n)) for k in range(n)]
    return out + [pts[-1]]


def dotted(cv, pts, r, col, sh=0.25):
    m = dots_on(pts, r)
    cv.shape(m, col, bevel=r * 0.7, gloss=0.35, shadow=sh, outline=0.35, ow=0.004, sh_off=(0.003, 0.005), sh_blur=0.005)
    return m


def crescent_band(cx, cy, r, w, a0, a1, n=48, taper=0.6, tip=0.25):
    outer, inner = [], []
    for i in range(n + 1):
        t = i / float(n)
        a = math.radians(a0 + (a1 - a0) * t)
        ww = w * (tip + (1 - tip) * math.sin(math.pi * t) ** taper) / 2
        outer.append((cx + (r + ww) * math.cos(a), cy + (r + ww) * math.sin(a)))
        inner.append((cx + (r - ww) * math.cos(a), cy + (r - ww) * math.sin(a)))
    return poly(outer + inner[::-1])


def seg_ticks(p0, p1, n, half, t0=0.15, t1=0.85):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    out = []
    for k in range(n):
        t = t0 + (t1 - t0) * k / max(1, n - 1)
        x, y = p0[0] + dx * t, p0[1] + dy * t
        out.append(((x - nx * half, y - ny * half), (x + nx * half, y + ny * half)))
    return out


def strokes(x0, x1, y, n, gap=0.3, rows=1, dy=0.03):
    """Segments that suggest a line of writing (never letters)."""
    out = []
    for r_ in range(rows):
        w = (x1 - x0) / n
        for k in range(n):
            a = x0 + w * k
            out.append(((a, y + r_ * dy), (a + w * (1 - gap) * (0.6 + 0.4 * ((k * 7 + r_ * 3) % 5) / 4.0), y + r_ * dy)))
    return out


def rayed_sun(cv, cx, cy, r, n=12, L=1.9, col='#f4c840', ray_w=0.42, glow=0.6, rot0=-90.0, sh=0.25):
    rays = []
    b = math.pi / n * ray_w
    for k in range(n):
        a = math.radians(rot0 + 360.0 * k / n)
        rays.append([(cx + r * 0.9 * math.cos(a - b), cy + r * 0.9 * math.sin(a - b)), (cx + r * L * math.cos(a), cy + r * L * math.sin(a)),
                     (cx + r * 0.9 * math.cos(a + b), cy + r * 0.9 * math.sin(a + b))])
    if glow:
        cv.glow(ell(cx, cy, r * 1.2), '#ffd870', r * 1.5, glow)
    S(cv, polys(rays), col, bv=r * 0.15, gloss=0.6, sh=sh, ol=0.45, ow=0.004)
    S(cv, ell(cx, cy, r), lighten(col, 0.1), bv=r * 0.45, gloss=0.7, sh=sh * 0.8, ol=0.45)


def ering(x, y, rx, ry, w):
    """Fast elliptical ring (wall seen from above at a slant): returns (mask, normalised radius)."""
    r = np.sqrt(((XN - x) / rx) ** 2 + ((YN - y) / ry) ** 2)
    d = (r - 1.0) * rx
    return np.clip((w / 2 - np.abs(d)) * U / 1.5 + 0.5, 0, 1).astype(np.float32), r


# ------------------------------------------------------------------ Tibetan architecture
TIB_W, TIB_R, TIB_M, GOLD_R = '#f4efe2', '#9a2a26', '#5e1618', '#e8b838'
FLAG5 = ['#2f5fd0', '#f4f4ee', '#d2302a', '#2e9a4a', '#f0c42a']


def prayer_flags(cv, p0, p1, sagv, n, fs, cord='#4a3a2c', cw=0.003):
    pts = sag(p0[0], p0[1], p1[0], p1[1], sagv, 40)
    cv.shape(line(pts, cw), cord, bevel=0, shadow=0.1, outline=0.2, ow=0.003)
    for i in range(n):
        x, y = pts[int((i + 0.5) / n * 40)]
        m = poly([(x - fs * 0.45, y), (x + fs * 0.45, y), (x + fs * 0.5, y + fs * 1.1), (x - fs * 0.4, y + fs * 1.15)])
        cv.shape(m, FLAG5[i % 5], bevel=fs * 0.12, gloss=0.25, shadow=0.15, outline=0.35, ow=0.003)


def tib_window(cv, cx, cy, w, h, glass='#2a2028'):
    D(cv, poly([(cx - w * 0.78, cy + h * 0.56), (cx - w * 0.56, cy - h * 0.5), (cx + w * 0.56, cy - h * 0.5), (cx + w * 0.78, cy + h * 0.56)]), '#141012', bv=0.003)
    D(cv, rect(cx - w * 0.38, cy - h * 0.36, cx + w * 0.38, cy + h * 0.42), glass, bv=0.003, gloss=0.4)
    D(cv, rect(cx - w * 0.66, cy - h * 0.66, cx + w * 0.66, cy - h * 0.5), '#b03a26', bv=0.002)


def tib_block(cv, x0, x1, base, h, wall=TIB_W, frieze=TIB_M, fh=None, batter=0.02, sh=0.35, wins=(), win=(0.03, 0.04), red_top=0.0, found=0.0):
    """Tibetan building: battered whitewashed (or red) walls, dark parapet frieze, black-framed trapezoid windows."""
    top = base - h
    fh = min(0.045, h * 0.2) if fh is None else fh
    if found:
        S(cv, rect(x0 + 0.004, base - 0.01, x1 - 0.004, base + found), '#8a7a62', bv=0.008, gloss=0.1, sh=0.3, ol=0.45)
    m = poly([(x0, base), (x0 + batter, top + fh), (x1 - batter, top + fh), (x1, base)])
    S(cv, m, wall, bv=0.012, gloss=0.12, sh=sh, ol=0.5)
    if red_top:
        D(cv, m * band(top, top + fh + red_top), TIB_R, bv=0.008, gloss=0.1)
    fr = rect(x0 + batter - 0.008, top, x1 - batter + 0.008, top + fh)
    S(cv, fr, frieze, bv=0.006, gloss=0.1, sh=0.25, ol=0.5)
    cv.mul(fr * np.clip(noise(cv.rng, 90, 1) * 1.6 - 0.5, 0, 1), 0.3)
    cv.over('#f6f2e8', rect(x0 + batter, top + fh, x1 - batter, top + fh + 0.006) * 0.85)
    for (wx, wy) in wins:
        tib_window(cv, wx, wy, win[0], win[1])
    return m


def gyaltsen(cv, x, base, s):
    m = union(rrect(x - s * 0.3, base - s, x + s * 0.3, base, s * 0.1), ell(x, base - s, s * 0.34, s * 0.16), ell(x, base - s * 1.18, s * 0.12))
    S(cv, m, GOLD_R, bv=s * 0.15, gloss=0.8, sh=0.25, ol=0.5, ow=0.004)


def golden_roof(cv, cx, base, w, h, col=GOLD_R):
    cv.shape(rect(cx - w * 0.36, base - h * 0.3, cx + w * 0.36, base + 0.004), '#7a2020', bevel=0.004, shadow=0.2, outline=0.5, gloss=0.1)
    roofm = poly([(cx - w * 0.62, base - h * 0.22), (cx - w * 0.5, base - h * 0.42), (cx - w * 0.3, base - h * 0.95), (cx + w * 0.3, base - h * 0.95),
                  (cx + w * 0.5, base - h * 0.42), (cx + w * 0.62, base - h * 0.22), (cx + w * 0.52, base - h * 0.32), (cx - w * 0.52, base - h * 0.32)])
    S(cv, roofm, col, bv=0.01, gloss=0.75, sh=0.3, ol=0.5)
    gyaltsen(cv, cx, base - h * 0.95, h * 0.55)


def monk(cv, x, base, s, d=1, book=False, sk='#b88458'):
    """Small walking monk in maroon (for splash crowds); s = height."""
    b = body(cv, (x, base - 0.76 * s), (x - d * 0.01 * s, base - 0.42 * s), s, d=d,
             arms=([(x - d * 0.08 * s, base - 0.6 * s), (x - d * 0.05 * s, base - 0.46 * s)], [(x + d * 0.1 * s, base - 0.62 * s), (x + d * 0.14 * s, base - 0.56 * s)]),
             legs=([(x - d * 0.06 * s, base - 0.2 * s), (x - d * 0.1 * s, base)], [(x + d * 0.06 * s, base - 0.2 * s), (x + d * 0.1 * s, base)]),
             cloth='#e0a82a', skin=sk, legc='#6e1820', shoe='#3a2418', sleeve=0, head=(x, base - 0.84 * s),
             robe=[(x - 0.16 * s, base - 0.46 * s), (x + 0.16 * s, base - 0.46 * s), (x + 0.2 * s, base - 0.02 * s), (x - 0.2 * s, base - 0.02 * s)], robec='#7a1c22')
    S(cv, poly([(x - 0.12 * s, base - 0.78 * s), (x + 0.02 * s, base - 0.78 * s), (x + 0.12 * s, base - 0.44 * s), (x - 0.1 * s, base - 0.44 * s)]), '#7a1c22', bv=s * 0.03, gloss=0.2, sh=0.15)
    S(cv, ell(x + d * 0.01 * s, base - 0.88 * s, 0.075 * s), sk, bv=s * 0.03, gloss=0.25, sh=0.15, ol=0.5)
    if book:
        S(cv, rrect(x + d * 0.06 * s, base - 0.66 * s, x + d * 0.24 * s, base - 0.54 * s, 0.01 * s) if d > 0 else
          rrect(x - 0.24 * s, base - 0.66 * s, x - 0.06 * s, base - 0.54 * s, 0.01 * s), '#e8b030', bv=s * 0.03, gloss=0.4, sh=0.2)
    return b


# ------------------------------------------------------------------ Mithraic pieces
def phrygian(cx, base, s, d=1, lappet=True):
    """The soft cap with the forward-curled top; s = height, base = lower edge."""
    P = [(-0.46, 0.0), (-0.52, -0.30), (-0.42, -0.62), (-0.16, -0.88), (0.14, -0.98), (0.40, -0.93), (0.56, -0.74),
         (0.54, -0.56), (0.42, -0.52), (0.38, -0.40), (0.44, 0.0)]
    m = spoly([(cx + d * u * s, base + v * s) for (u, v) in P], 5)
    if lappet:
        m = union(m, spoly([(cx + d * u * s, base + v * s) for (u, v) in ((-0.46, -0.06), (-0.42, 0.34), (-0.22, 0.32), (-0.20, -0.02))], 4))
    return m


def tauroctony(cv, cx, cy, s, bull='#ece4d4', man='#ece4d4', cloak='#b8281e', cap=None, bv=None, sh=0.35):
    """The cult image: the bull to the left with its head pulled up, Mithras kneeling on its back, cloak flying up right.
    s = width of the group, (cx, cy) its middle."""
    f = lambda u, v: (cx + u * s, cy + v * s)
    E = lambda u, v, ru, rv, a=0.0: ellp(cx + u * s, cy + v * s, ru * s, rv * s, a)
    Ln = lambda pts, w: sline([f(u, v) for (u, v) in pts], w * s)
    bv = s * 0.04 if bv is None else bv
    bullm = union(spoly([f(u, v) for (u, v) in ((-0.30, -0.03), (-0.08, -0.08), (0.18, -0.07), (0.34, -0.02), (0.38, 0.10), (0.28, 0.16), (-0.05, 0.17), (-0.28, 0.14))], 5),
                  Ln([(-0.24, 0.04), (-0.34, -0.04), (-0.41, -0.10)], 0.13), E(-0.45, -0.13, 0.075, 0.05, -30),
                  Ln([(-0.22, 0.13), (-0.31, 0.22), (-0.20, 0.26)], 0.055), Ln([(-0.12, 0.15), (-0.16, 0.26)], 0.05),
                  Ln([(0.30, 0.13), (0.38, 0.28)], 0.055), Ln([(0.22, 0.15), (0.21, 0.28)], 0.05),
                  Ln([(0.37, 0.00), (0.47, -0.07), (0.46, -0.18)], 0.025))
    S(cv, bullm, bull, bv=bv, gloss=0.3, sh=sh, ol=0.5)
    S(cv, Ln([(-0.47, -0.17), (-0.43, -0.24), (-0.37, -0.25)], 0.022), lighten(bull, 0.1), bv=bv * 0.3, gloss=0.4, sh=0.1, ol=0.45)
    clm = spoly([f(u, v) for (u, v) in ((-0.06, -0.33), (0.10, -0.42), (0.34, -0.50), (0.26, -0.32), (0.16, -0.18), (0.02, -0.17))], 4)
    S(cv, clm, cloak, bv=bv, gloss=0.3, sh=sh * 0.7, ol=0.5)
    manm = union(spoly([f(u, v) for (u, v) in ((-0.12, -0.32), (0.0, -0.33), (0.08, -0.12), (-0.02, -0.08))], 4),
                 Ln([(0.04, -0.11), (-0.04, -0.04), (-0.10, -0.07)], 0.075),
                 Ln([(0.05, -0.11), (0.18, 0.02), (0.30, 0.18)], 0.07),
                 Ln([(-0.08, -0.30), (-0.24, -0.22), (-0.40, -0.15)], 0.055),
                 Ln([(-0.04, -0.28), (-0.14, -0.14), (-0.20, -0.03)], 0.055),
                 E(-0.10, -0.40, 0.065, 0.07))
    S(cv, manm, man, bv=bv, gloss=0.3, sh=sh * 0.7, ol=0.5)
    S(cv, phrygian(cx - 0.10 * s, cy - 0.41 * s, 0.13 * s, d=-1, lappet=False), cap or cloak, bv=bv * 0.6, gloss=0.3, sh=0.1, ol=0.5)
    D(cv, Ln([(-0.20, -0.03), (-0.22, 0.04)], 0.02), '#d8dce4', bv=0.002, ol=0.4)


def roman_lamp(cv, x, y, s, d=1, clay='#c8743c'):
    m = union(ell(x, y, s * 0.5, s * 0.24), poly([(x + d * s * 0.2, y - s * 0.14), (x + d * s * 0.78, y - s * 0.06), (x + d * s * 0.78, y + s * 0.08), (x + d * s * 0.2, y + s * 0.16)]),
              ell(x + d * s * 0.78, y + s * 0.01, s * 0.1, s * 0.09))
    S(cv, m, clay, bv=s * 0.12, gloss=0.4, sh=0.3, ol=0.5, ow=0.004)
    D(cv, ell(x, y - s * 0.1, s * 0.16, s * 0.06), darken(clay, 0.4), bv=0.002)
    fx, fy = x + d * s * 0.82, y - s * 0.06
    cv.glow(ell(fx, fy - s * 0.2, s * 0.25), '#ffb040', s * 1.2, 0.9)
    K.flame(cv, fx, fy, s * 0.6, glow=False)


def roman_altar(cv, cx, base, s, stone='#e6dcc6', gold='#e8b83a'):
    w = s * 0.42
    S(cv, rect(cx - w * 0.62, base - s * 0.10, cx + w * 0.62, base), darken(stone, 0.06), bv=0.012, gloss=0.2, sh=0.45)
    S(cv, rect(cx - w * 0.54, base - s * 0.145, cx + w * 0.54, base - s * 0.09), stone, bv=0.008, gloss=0.2, sh=0.2)
    shaft = rect(cx - w * 0.46, base - s * 0.66, cx + w * 0.46, base - s * 0.14)
    S(cv, shaft, stone, bv=0.014, gloss=0.2, sh=0.3)
    cv.over('#6a5a46', lines(strokes(cx - w * 0.34, cx + w * 0.34, base - s * 0.58, 4, 0.3, rows=5, dy=s * 0.075), max(0.004, s * 0.014)) * 0.75)
    S(cv, rect(cx - w * 0.56, base - s * 0.75, cx + w * 0.56, base - s * 0.65), lighten(stone, 0.05), bv=0.01, gloss=0.25, sh=0.3)
    for sx in (-1, 1):
        bm = ell(cx + sx * w * 0.42, base - s * 0.80, w * 0.15, s * 0.065)
        S(cv, bm, stone, bv=w * 0.08, gloss=0.3, sh=0.2)
        D(cv, ring(cx + sx * w * 0.42, base - s * 0.80, w * 0.07, s * 0.03, 0.004), darken(stone, 0.3), bv=0)
    S(cv, poly([(cx - w * 0.28, base - s * 0.75), (cx, base - s * 0.86), (cx + w * 0.28, base - s * 0.75)]), stone, bv=0.008, gloss=0.2, sh=0.15)
    rayed_sun(cv, cx, base - s * 0.79, w * 0.12, n=9, L=1.9, col=gold, glow=0.4, sh=0.15)


# ------------------------------------------------------------------ rock art pieces
def hand_m(cx, cy, s, ang=0.0):
    m = ellp(cx, cy, s * 0.3, s * 0.36, ang)
    for (a, L, w) in ((-122, 0.62, 0.12), (-101, 0.74, 0.13), (-82, 0.72, 0.13), (-62, 0.6, 0.12), (-178, 0.52, 0.14)):
        t = math.radians(a + ang)
        m = union(m, line([(cx + s * 0.22 * math.cos(t), cy + s * 0.26 * math.sin(t)), (cx + s * L * math.cos(t), cy + s * L * math.sin(t))], s * w))
    return m


def kangaroo_m(cx, base, s, d=1):
    f = lambda u, v: (cx + d * u * s, base + v * s)
    return union(ellp(cx, base - 0.45 * s, 0.17 * s, 0.27 * s, 30 * d), ellp(cx - d * 0.04 * s, base - 0.22 * s, 0.16 * s, 0.13 * s),
                 sline([f(-0.06, -0.04), f(0.24, -0.02)], 0.06 * s), sline([f(-0.12, -0.24), f(-0.36, -0.12), f(-0.52, -0.02)], 0.07 * s),
                 sline([f(0.08, -0.68), f(0.16, -0.80)], 0.08 * s), ellp(cx + d * 0.20 * s, base - 0.84 * s, 0.09 * s, 0.06 * s, -15 * d),
                 poly([f(0.12, -0.88), f(0.14, -1.0), f(0.18, -0.88)]), sline([f(0.12, -0.58), f(0.22, -0.50)], 0.04 * s))


def emu_track_m(x, y, s, ang=0.0):
    out = Z()
    for a in (-55, 0, 55):
        t = math.radians(a + ang - 90)
        k = 0.8 if a else 1.0
        out = union(out, line([(x, y), (x + s * math.cos(t) * k, y + s * math.sin(t) * k)], s * 0.16))
    return out


def stickman_m(x, base, s):
    return union(ell(x, base - s * 0.86, s * 0.1), line([(x, base - s * 0.76), (x, base - s * 0.36)], s * 0.1),
                 line([(x - s * 0.3, base - s * 0.92), (x - s * 0.22, base - s * 0.62), (x, base - s * 0.66), (x + s * 0.22, base - s * 0.62), (x + s * 0.3, base - s * 0.92)], s * 0.08),
                 line([(x - s * 0.2, base), (x, base - s * 0.38), (x + s * 0.2, base)], s * 0.09))


def boulder(cv, cx, cy, r, col='#7a2e1c', sq=0.8, ang=0.0, sh=0.45):
    rng = cv.rng
    pts = []
    for k in range(8):
        a = 2 * math.pi * k / 8 + ang
        rr = r * (0.84 + 0.26 * rng.random())
        pts.append((cx + rr * math.cos(a) * 1.08, cy + rr * math.sin(a) * sq))
    m = spoly(pts, 4)
    S(cv, m, mix(col, '#4a1a10', 0.3 * rng.random()), bv=r * 0.4, gloss=0.25, sh=sh, ol=0.55, depth=1.3)
    cv.mul(m * np.clip((noise(rng, 30, 2) - 0.45) * 2.5, 0, 1), 0.25)
    return m


def pecked(cv, m, col='#e8d6b8', a=0.85):
    n = noise(cv.rng, mw(110, 260), 1)
    cv.over(col, m * np.clip(0.55 + (n - 0.5) * 1.6, 0, 1) * a)


# ------------------------------------------------------------------ space craft
def shuttle(cv, cx, cy, s, ang=-8.0, d=1, hull='#f2f4f6', emblem=None, glow='#9fdcff'):
    """Small white spaceplane seen from the side; emblem(cv, x, y, r) is painted on the tail fin."""
    T = lambda pts: tfm(pts, cx, cy, s, ang * d, flip=d)
    fus = spoly(T([(-0.50, -0.02), (-0.30, -0.075), (0.10, -0.08), (0.36, -0.06), (0.50, -0.005), (0.44, 0.045), (0.10, 0.065), (-0.50, 0.06)]), 4)
    wing = poly(T([(-0.36, 0.04), (0.06, 0.05), (-0.30, 0.17), (-0.46, 0.17)]))
    fin_ = poly(T([(-0.50, -0.02), (-0.30, -0.06), (-0.40, -0.31), (-0.51, -0.31)]))
    ex, ey = T([(-0.53, 0.02)])[0]
    cv.glow(ell(ex, ey, s * 0.05), glow, s * 0.12, 0.9)
    S(cv, wing, darken(hull, 0.28), bv=s * 0.02, gloss=0.3, sh=0.35)
    S(cv, fin_, hull, bv=s * 0.025, gloss=0.4, sh=0.3)
    S(cv, fus, hull, bv=s * 0.04, gloss=0.6, sh=0.35, depth=1.3)
    D(cv, spoly(T([(0.30, -0.055), (0.42, -0.035), (0.45, -0.005), (0.30, -0.012)]), 3), '#1c2838', bv=s * 0.01, gloss=0.8)
    D(cv, poly(T([(-0.30, 0.012), (0.30, 0.018), (0.30, 0.03), (-0.30, 0.026)])), '#b8c0ca', bv=0.002)
    D(cv, ell(ex, ey, s * 0.03), '#e8f8ff', bv=0.002)
    if emblem:
        fx, fy = T([(-0.43, -0.19)])[0]
        emblem(cv, fx, fy, s * 0.07)


# ====================================================================== FA 1: the Dreaming
@reg()
def hz_tech_the_dreaming():
    cv = Canvas(81001)
    field(cv, '#5e3822', '#1c0e06', 0.5, 0.48, 0.8, tex=0.22, scale=9)
    rng = cv.rng
    cv.over('#80502e', dots_on([(0.07 + 0.86 * rng.random(), 0.07 + 0.86 * rng.random()) for _ in range(170)], 0.0065) * 0.75)
    cx, cy = 0.5, 0.5
    S(cv, crescent_band(cx, cy, 0.29, 0.16, 105, 375, taper=0.5, tip=0.3), '#9c3a20', bv=0.035, gloss=0.25, sh=0.45)
    dotted(cv, ring_pts(cx, cy, 0.29, 0.036, 107, 373), 0.0145, '#eeb44a')
    dotted(cv, ring_pts(cx, cy, 0.243, 0.032, 132, 348), 0.011, '#f4eee2')
    dotted(cv, ring_pts(cx, cy, 0.337, 0.036, 132, 348), 0.011, '#f4eee2')
    dotted(cv, ring_pts(cx, cy, 0.135, 0.034), 0.0135, '#c8482a')
    S(cv, ring(cx, cy, 0.093, 0.093, 0.026), '#f4eee2', bv=0.01, gloss=0.4, sh=0.3)
    S(cv, ell(cx, cy, 0.05), '#e8a83a', bv=0.02, gloss=0.5, sh=0.3)
    D(cv, ell(cx, cy, 0.016), '#f8f2e4', bv=0.006)
    return fin(cv, 'azure')


@reg()
def hz_rel_dreaming():
    cv = Canvas(81002)
    field(cv, '#6a2c16', '#1e0a04', 0.5, 0.45, 0.85, tex=0.15)
    disc = K.token(cv, '#4e2c18', 'copper', 0.40)
    rng = cv.rng
    pts = []
    for _ in range(200):
        rr, a = 0.37 * math.sqrt(rng.random()), 2 * math.pi * rng.random()
        pts.append((0.5 + rr * math.cos(a), 0.5 + rr * math.sin(a)))
    cv.over('#7a4a2a', dots_on(pts, 0.006) * disc * 0.8)
    bx, by, sx, sy = 0.41, 0.42, 0.66, 0.67
    S(cv, line([(bx + 0.11, by + 0.11), (sx - 0.05, sy - 0.05)], 0.032), '#a83c22', bv=0.01, gloss=0.2, sh=0.35)
    dotted(cv, path_pts([(bx + 0.13, by + 0.13), (sx - 0.07, sy - 0.07)], 0.03), 0.011, '#f4eee2')
    for (r, sp, dr, col) in ((0.15, 0.034, 0.013, '#f4eee2'), (0.112, 0.032, 0.013, '#c8482a'), (0.074, 0.03, 0.012, '#eeb44a')):
        dotted(cv, ring_pts(bx, by, r, sp), dr, col)
    S(cv, ell(bx, by, 0.04), '#f4eee2', bv=0.016, gloss=0.5, sh=0.3)
    dotted(cv, ring_pts(sx, sy, 0.062, 0.03), 0.012, '#c8482a')
    S(cv, ell(sx, sy, 0.03), '#eeb44a', bv=0.012, gloss=0.5, sh=0.3)
    return fin(cv, 'gold')


@reg()
def hz_message_stick_carrier():
    cv = Canvas(81003)
    skyfill(cv, '#3c7ac8', '#f0d6b0', 0.66, clouds=0.15)
    ridge(cv, [(XL, 0.645), (0.0, 0.63), (0.05, 0.52), (0.13, 0.49), (0.22, 0.50), (0.27, 0.63), (0.66, 0.645), (0.74, 0.58), (0.86, 0.56),
               (0.92, 0.64), (XR, 0.65)], '#a84a2c', bv=0.012, ol=0.3)
    ground(cv, 0.645, '#c45a2e', tex=0.3)
    for (x, y, s) in ((0.12, 0.88, 0.10), (0.87, 0.80, 0.08), (0.80, 0.96, 0.11), (0.05, 0.72, 0.05), (0.63, 0.70, 0.05), (0.30, 0.69, 0.04)):
        spinifex(cv, x, y, s)
    sk = '#5a3424'
    b = body(cv, (0.47, 0.35), (0.45, 0.59), 0.68, d=1,
             arms=([(0.40, 0.47), (0.385, 0.585)], [(0.565, 0.375), (0.605, 0.26)]),
             legs=([(0.40, 0.75), (0.33, 0.925)], [(0.52, 0.75), (0.58, 0.925)]),
             cloth=sk, skin=sk, shoe=sk, sleeve=0, head=(0.475, 0.285),
             robe=[(0.39, 0.565), (0.51, 0.565), (0.525, 0.645), (0.385, 0.645)], robec='#d8c49a')
    paint = union(lines([((0.425, y), (0.515, y - 0.012)) for y in (0.405, 0.44, 0.475)], 0.009),
                  dots_on([(0.53 + 0.012 * k, 0.37 - 0.03 * k) for k in range(3)] + [(0.41, 0.66), (0.43, 0.70), (0.53, 0.68), (0.545, 0.72)], 0.008))
    cv.over('#f4f0e6', paint * b['mask'] * 0.9)
    hd(cv, 0.478, 0.283, 0.056, sk, d=1, expr='calm', hair='short', hairc='#1a120c', beard='full', beardc='#241810', hat='headband', hatc='#c8442a')
    p0, p1 = (0.598, 0.300), (0.636, 0.135)
    S(cv, line([p0, p1], 0.03), '#dcb47c', bv=0.01, gloss=0.4, sh=0.35)
    cv.over('#5a3018', lines(seg_ticks(p0, p1, 6, 0.013, 0.3, 0.92), 0.0055) * 0.9)
    S(cv, ell(0.604, 0.262, 0.021), sk, bv=0.008, gloss=0.2, sh=0.1, ol=0.45)
    return fin(cv, 'jade')


@reg()
def hz_bora_ground():
    cv = Canvas(81010)
    skyfill(cv, '#4a86d0', '#e6ecee', 0.34, clouds=0.25)
    ridge(cv, [(XL, 0.345), (0.2, 0.325), (0.45, 0.335), (0.7, 0.32), (XR, 0.34)], '#7d8e70', bv=0.008, ol=0.2)
    ground(cv, 0.34, '#cbb47a', tex=0.3, light=0.04, dark=0.22)
    gum_tree(cv, 0.12, 0.42, 0.34, lean=0.1)
    gum_tree(cv, 0.90, 0.40, 0.30, lean=-0.1)
    gum_tree(cv, 0.58, 0.36, 0.17)
    tufts(cv, 0.40, 1.0, '#a8955a', n=30, h=0.03)
    cv.over('#d8ae78', union(ell(0.37, 0.71, 0.245, 0.095), ell(0.745, 0.505, 0.115, 0.042)) * 0.85)
    cv.over('#d4a874', poly([(0.553, 0.630), (0.633, 0.524), (0.665, 0.548), (0.585, 0.654)]) * 0.85)
    inner = union(ell(0.37, 0.71, 0.243, 0.088), ell(0.745, 0.505, 0.114, 0.037))
    pathb = sub(lines([((0.553, 0.630), (0.633, 0.524)), ((0.585, 0.654), (0.665, 0.548))], 0.012), inner)
    banks = union(ring(0.37, 0.71, 0.257, 0.102, 0.03), ring(0.745, 0.505, 0.125, 0.047, 0.02), pathb)
    S(cv, banks, '#b4542c', bv=0.012, gloss=0.25, sh=0.45)
    texture(cv, banks, 0.25, 90)
    return fin(cv, 'bronze')


def dancer(cv, x, base, s, d, sk='#3a2216', paint='#f4f0e6', lit='#ffb060'):
    nk, hp = (x, base - 0.66 * s), (x - d * 0.01 * s, base - 0.38 * s)
    b = body(cv, nk, hp, s, d=d,
             arms=([(x - d * 0.15 * s, base - 0.68 * s), (x - d * 0.24 * s, base - 0.84 * s)], [(x + d * 0.16 * s, base - 0.62 * s), (x + d * 0.27 * s, base - 0.74 * s)]),
             legs=([(x - d * 0.15 * s, base - 0.20 * s), (x - d * 0.17 * s, base)], [(x + d * 0.15 * s, base - 0.22 * s), (x + d * 0.21 * s, base)]),
             cloth=sk, skin=sk, shoe=sk, sleeve=0, head=(x + d * 0.01 * s, base - 0.76 * s))
    hd(cv, x + d * 0.012 * s, base - 0.775 * s, 0.075 * s, sk, d=d, expr='calm', hair='short', hairc='#140c08')
    st = lines([((x - 0.32 * s, base - y * s), (x + 0.32 * s, base - y * s)) for y in (0.08, 0.16, 0.26, 0.48, 0.53, 0.58)], 0.02 * s)
    cv.over(paint, st * b['mask'] * 0.9)
    rim(cv, b['mask'], lit, d, 0.3, 0.7, 0.012)
    return b


@reg()
def hz_corroboree_ground():
    cv = Canvas(81011)
    cv.fill(vgrad('#0a1036', '#3c3266', 0.0, 0.70))
    sparkles(cv, 30, XL, 0.03, XR, 0.42, '#e8ecff', 0.002, 0.004, 0.8, 0.3)
    cv.add('#d07040', vmask(0.50, 0.70) * band(-1, 0.70) * 0.35)
    ridge(cv, [(XL, 0.70), (0.0, 0.66), (0.08, 0.62), (0.16, 0.66), (0.3, 0.67), (0.75, 0.665), (0.84, 0.61), (0.94, 0.65), (XR, 0.69)],
          '#14142a', bv=0.006, ol=0.2, light=0.0, dark=0.1)
    ground(cv, 0.70, '#3a2618', tex=0.3)
    cv.add('#ff9a3a', rmask(0.5, 0.80, 0.6) ** 1.6 * 0.75)
    dancer(cv, 0.30, 0.93, 0.52, 1)
    dancer(cv, 0.71, 0.93, 0.52, -1)
    sk = '#3a2216'
    body(cv, (0.115, 0.70), (0.12, 0.84), 0.36, d=1, arms=([(0.15, 0.76), (0.19, 0.72)], [(0.16, 0.78), (0.21, 0.75)]),
         legs=([(0.19, 0.80), (0.20, 0.88)], [(0.20, 0.81), (0.22, 0.89)]), cloth=sk, skin=sk, shoe=sk, sleeve=0, head=(0.115, 0.655))
    hd(cv, 0.118, 0.65, 0.03, sk, d=1, expr='calm', hair='short', hairc='#140c08', beard='full', beardc='#d8d4cc')
    S(cv, lines([((0.17, 0.665), (0.235, 0.745)), ((0.175, 0.755), (0.245, 0.70))], 0.012), '#d8b07a', bv=0.003, gloss=0.4, sh=0.2, ol=0.45)
    S(cv, lines([((0.42, 0.93), (0.58, 0.895)), ((0.43, 0.895), (0.57, 0.935))], 0.026), '#5a3a20', bv=0.008, gloss=0.2, sh=0.3)
    K.flame(cv, 0.5, 0.925, 0.23)
    return fin(cv, 'bronze')


def barramundi(cv, cx, cy, L, d=1, white='#f2eadc', red='#b4402a'):
    """A barramundi in the X-ray style: pale body, red outline, backbone, ribs and gut."""
    f = lambda u, v: (cx + d * u * L, cy + v * L)
    bm = spoly([f(u, v) for (u, v) in ((0.50, 0.02), (0.40, -0.10), (0.20, -0.18), (-0.05, -0.20), (-0.28, -0.13), (-0.38, -0.05), (-0.38, 0.05),
                                       (-0.25, 0.12), (0.0, 0.16), (0.25, 0.14), (0.42, 0.09))], 5)
    tail = poly([f(-0.36, 0.0), f(-0.52, -0.17), f(-0.57, -0.15), f(-0.50, 0.0), f(-0.57, 0.16), f(-0.52, 0.18)])
    fins = union(poly([f(0.10, -0.17), f(-0.02, -0.31), f(-0.17, -0.19)]), poly([f(-0.04, 0.15), f(-0.10, 0.26), f(-0.20, 0.12)]))
    allm = union(bm, tail, fins)
    cv.over(white, allm * 0.92)
    k = max(3, int(L * 0.045 * U))
    cv.over(red, np.clip(allm - np.clip(ndi.grey_erosion(allm, size=(k, k)), 0, 1), 0, 1) * 0.95)
    xr = union(line([f(0.36, -0.01), f(-0.42, 0.0)], L * 0.024),
               lines([(f(u, -0.11 + 0.15 * abs(u)), f(u, 0.09 - 0.12 * abs(u))) for u in np.arange(-0.28, 0.30, 0.075)], L * 0.013),
               ellp(cx + d * 0.14 * L, cy + 0.06 * L, L * 0.08, L * 0.04),
               arc(cx + d * 0.30 * L, cy, L * 0.06, L * 0.1, -70, 70, L * 0.014) if d > 0 else arc(cx - 0.30 * L, cy, L * 0.06, L * 0.1, 110, 250, L * 0.014),
               lines([(f(-0.48, -0.12), f(-0.42, 0.0)), (f(-0.48, 0.12), f(-0.42, 0.0)), (f(0.02, -0.26), f(-0.04, -0.17)), (f(-0.08, -0.24), f(-0.10, -0.16))], L * 0.012))
    cv.over(red, xr * 0.95)
    cv.over(red, ring(cx + d * 0.40 * L, cy - 0.04 * L, L * 0.028, L * 0.028, L * 0.012))


@reg()
def hz_painted_rock_shelter():
    cv = Canvas(81012)
    skyfill(cv, '#3e80d0', '#a8cce8', 0.2, clouds=0.2)
    wall = rect(XL, 0.12, XR, 0.82)
    cv.over(vgrad('#8a4a26', '#cc7c40', 0.14, 0.80), wall)
    cv.mul(blur(lines([((XL, y + 0.015), (0.4, y - 0.01), (XR, y + 0.01)) for y in (0.30, 0.42, 0.57, 0.70)], 0.008), 0.004) * wall, 0.25)
    texture(cv, wall, 0.25, 30)
    ground(cv, 0.80, '#c48a52', tex=0.3)
    wall_img = cv.img.copy()
    for (x, y, s, a) in ((0.17, 0.40, 0.09, -15), (0.85, 0.36, 0.085, 12), (0.80, 0.66, 0.07, 25)):
        cv.over('#efe4d0', blur(ell(x, y - s * 0.15, s * 0.78, s * 0.88), 0.02) * 0.8)
        hm = hand_m(x, y, s, a)
        cv.img = cv.img * (1 - hm[..., None]) + wall_img * hm[..., None]
    barramundi(cv, 0.48, 0.55, 0.56, d=1)
    oh = poly([(XL, -0.1), (0.6, -0.1), (0.72, 0.03), (0.9, 0.07), (XR, 0.08), (XR, 0.22), (0.84, 0.25), (0.62, 0.21), (0.40, 0.25), (0.15, 0.21), (XL, 0.24)])
    S(cv, oh, vgrad('#c87a44', '#4a2414', 0.0, 0.25), bv=0.03, gloss=0.15, sh=0.5, grad=0)
    texture(cv, oh, 0.3, 24)
    cv.mul(vmask(0.34, 0.16) * sub(wall, oh), 0.4)
    return fin(cv, 'bronze')


@reg()
def hz_cultural_burning_grounds():
    cv = Canvas(81013)
    skyfill(cv, '#86a8cc', '#f0e2b8', 0.52, clouds=0.15)
    ridge(cv, [(XL, 0.53), (0.2, 0.50), (0.5, 0.52), (0.8, 0.49), (XR, 0.52)], '#8a9a78', bv=0.008, ol=0.15)
    ground(cv, 0.52, '#d8b860', tex=0.3, light=0.05, dark=0.25)
    fl = lambda x: 0.70 + 0.04 * math.sin(x * 5.0) - 0.03 * (x - 0.5)
    xs = np.linspace(XL, XR, 60)
    burnt = poly([(XL, 0.52)] + [(x, fl(x)) for x in xs] + [(XR, 0.52)])
    cv.over(vgrad('#4a3c30', '#2a221c', 0.52, 0.75), burnt * 0.92)
    cv.over('#8a8478', burnt * np.clip((noise(cv.rng, 60, 2) - 0.62) * 4, 0, 1) * 0.5)
    gum_tree(cv, 0.20, 0.64, 0.58, burnt=0.8)
    gum_tree(cv, 0.86, 0.62, 0.48, lean=-0.08, burnt=0.8)
    sm = Z()
    for x in np.arange(XL, XR, 0.07):
        for k in range(5):
            sm = union(sm, ell(x + k * 0.035, fl(x) - 0.04 - k * 0.07, 0.03 + 0.012 * k, 0.025 + 0.01 * k, soft=3.0))
    cv.over('#ece8e0', blur(sm, 0.01) * 0.4)
    sk = '#5a3424'
    body(cv, (0.60, 0.47), (0.60, 0.565), 0.30, d=-1, arms=([(0.635, 0.52), (0.64, 0.57)], [(0.565, 0.52), (0.545, 0.565)]),
         legs=([(0.62, 0.615), (0.64, 0.665)], [(0.58, 0.615), (0.565, 0.665)]), cloth='#b04a2c', skin=sk, legc='#3a3a44', shoe='#2a2018', head=(0.60, 0.44))
    hd(cv, 0.598, 0.435, 0.026, sk, d=-1, expr='calm', hair='short', hairc='#1a120c')
    S(cv, line([(0.545, 0.565), (0.49, 0.695)], 0.009), '#6a4426', bv=0.003, gloss=0.3, sh=0.2)
    K.flame(cv, 0.488, 0.70, 0.05)
    tufts(cv, 0.72, 1.0, '#b89a40', n=40, h=0.05)
    for i, x in enumerate(np.arange(XL + 0.02, XR, 0.065)):
        K.flame(cv, x, fl(x) + 0.012, 0.055 + 0.025 * ((i * 7) % 3) / 2.0)
    return fin(cv, 'bronze')


def trap_field(cv, rows, wall='#a49c90', water_hi='#a88a5c'):
    """Maze of curved stone walls and ponds across a river (rows of overlapping elliptical rings, foam below them)."""
    wm, fo, calm = Z(), Z(), Z()
    rng = cv.rng
    for j, (y, rx, ry, w, off) in enumerate(rows):
        x = XL - rx * 1.2 + off * rx * 1.84
        i = 0
        while x < XR + rx * 1.2:
            if rng.random() < 0.12:
                x += rx * 1.84
                i += 1
                continue
            k = 0.82 + 0.36 * rng.random()
            xx, yy = x + (rng.random() - 0.5) * rx * 0.35, y + (rng.random() - 0.5) * ry * 0.35
            m, r = ering(xx, yy, rx * k, ry * k, w)
            wm = np.maximum(wm, m)
            fo = np.maximum(fo, np.clip(1 - np.abs((r - 1) * rx * k - w * 0.95) / (w * 0.6), 0, 1) * np.clip((YN - yy) / ry * 1.5, 0, 1))
            calm = np.maximum(calm, np.clip((1 - r) * 4, 0, 1) * (0.4 + 0.3 * ((i * 5 + j * 3) % 3)))
            x += rx * 1.84
            i += 1
    cv.over(water_hi, calm * 0.3)
    cv.add('#ffffff', blur(fo, 0.004) * 0.75)
    cv.shape(wm, wall, bevel=0.006, gloss=0.25, shadow=0.45, outline=0.4, ow=0.004, grad=0)
    cv.mul(wm * np.clip((noise(cv.rng, mw(70, 140), 1) - 0.45) * 3, 0, 1), 0.35)
    return wm


@reg(splash=True)
def hz_baiames_ngunnhu():
    cv = Canvas(81014)
    if ICON:
        cv.fill(vgrad('#94784e', '#5e4628', 0.2, 1.0))
        cv.add('#d8c8a0', np.clip((noise(cv.rng, 18, 2) - 0.55) * 3, 0, 1) * 0.15)
        bank = poly([(XL, -0.1), (XR, -0.1), (XR, 0.21), (0.75, 0.235), (0.45, 0.20), (0.15, 0.23), (XL, 0.22)])
        S(cv, bank, vgrad('#9a9a62', '#6a6a3e', 0.0, 0.24), bv=0.015, gloss=0.1, sh=0.4, grad=0)
        tufts(cv, 0.02, 0.2, '#c8c080', n=20, h=0.025)
        gum_tree(cv, 0.70, 0.20, 0.26, trunk='#d8d0c4', leaf='#6f8a68')
        gum_tree(cv, 0.93, 0.22, 0.22, trunk='#d8d0c4', leaf='#728c66')
        trap_field(cv, [(0.30, 0.075, 0.045, 0.014, 0.0), (0.385, 0.088, 0.054, 0.016, 0.5), (0.49, 0.105, 0.065, 0.019, 0.0),
                        (0.615, 0.125, 0.078, 0.023, 0.5), (0.77, 0.15, 0.094, 0.027, 0.0), (0.955, 0.18, 0.112, 0.031, 0.5)])
        return fin(cv, 'gold', 'gold')
    cv.fill(vgrad('#86b0da', '#f6f2e4', 0.0, 0.40))
    sundisc(cv, 1.02, 0.07, 0.045, '#fffdf4', '#fff2c8', reach=7, a=0.85)
    ridge(cv, [(XL, 0.395), (0.1, 0.375), (0.5, 0.39), (0.9, 0.37), (XR, 0.385)], '#b0a070', bv=0.008, ol=0.2)
    for (x, s) in ((-0.18, 0.30), (0.02, 0.26), (0.30, 0.34), (0.62, 0.24), (0.86, 0.32), (1.12, 0.28)):
        gum_tree(cv, x, 0.405, s, trunk='#dcd4c6', leaf='#748c68', lean=0.05)
    cv.over(vgrad('#c8b898', '#6a5232', 0.41, 1.0), band(0.41, 1.1))
    cv.add('#e8dcc0', np.clip((noise(cv.rng, 30, 2) - 0.55) * 3, 0, 1) * band(0.41, 1.1) * 0.15)
    rows, y, k = [], 0.45, 0
    while y < 1.08:
        t = (y - 0.41) / 0.6
        rx = 0.035 + 0.17 * t
        rows.append((y, rx, rx * 0.36, 0.010 + 0.034 * t, 0.5 * (k % 2)))
        y += rx * 0.62
        k += 1
    trap_field(cv, rows)
    sk = '#4a2c1e'
    for (x, base, s, d, cloth, kind) in ((0.60, 0.84, 0.36, 1, '#a8442a', 'net'), (0.75, 0.81, 0.31, -1, '#d8c49a', 'bag'), (0.87, 0.80, 0.21, -1, '#c87a3a', 'child')):
        wl = base - 0.2 * s
        b = body(cv, (x, base - 0.70 * s), (x, base - 0.40 * s), s, d=d,
                 arms=([(x - d * 0.1 * s, base - 0.56 * s), (x - d * 0.08 * s, base - 0.44 * s)], [(x + d * 0.14 * s, base - 0.56 * s), (x + d * 0.24 * s, base - 0.46 * s)]),
                 legs=([(x - d * 0.06 * s, base - 0.2 * s), (x - d * 0.08 * s, base)], [(x + d * 0.07 * s, base - 0.2 * s), (x + d * 0.1 * s, base)]),
                 cloth=sk, skin=sk, sleeve=0, head=(x, base - 0.8 * s),
                 robe=[(x - 0.13 * s, base - 0.44 * s), (x + 0.13 * s, base - 0.44 * s), (x + 0.15 * s, base - 0.28 * s), (x - 0.15 * s, base - 0.28 * s)], robec=cloth)
        if kind == 'bag':
            S(cv, rrect(x - 0.12 * s, base - 0.69 * s, x + 0.12 * s, base - 0.52 * s, 0.03 * s), cloth, bv=0.006, gloss=0.2, sh=0.15)
            S(cv, ell(x - d * 0.12 * s, base - 0.40 * s, 0.07 * s, 0.09 * s), '#a87a4a', bv=0.006, gloss=0.2, sh=0.3)
        hd(cv, x, base - 0.82 * s, 0.085 * s, sk, d=d, expr='calm', hair='long' if kind == 'bag' else 'short', hairc='#1a120c')
        if kind == 'net':
            hx, hy = x + d * 0.24 * s, base - 0.46 * s
            S(cv, line([(hx - d * 0.05 * s, hy - 0.05 * s), (hx + d * 0.22 * s, wl + 0.01)], 0.006), '#8a6038', bv=0.002, sh=0.2, ol=0.4)
            hoop = (hx + d * 0.30 * s, wl + 0.012)
            cv.over('#3a2a1a', lines([((hoop[0] - 0.09 * s + 0.03 * s * i, hoop[1] - 0.03 * s), (hoop[0] - 0.06 * s + 0.03 * s * i, hoop[1] + 0.03 * s)) for i in range(6)], 0.003)
                    * ell(hoop[0], hoop[1], 0.1 * s, 0.035 * s) * 0.7)
            S(cv, ring(hoop[0], hoop[1], 0.1 * s, 0.035 * s, 0.005), '#8a6038', bv=0.002, sh=0.1, ol=0.4)
        cv.over('#7a6040', b['mask'] * band(wl, 2) * 0.85)
        cv.add('#ffffff', ring(x, wl, 0.16 * s, 0.035 * s, 0.005) * 0.6)
    return fin(cv, 'gold', 'gold')


@reg(splash=True)
def hz_murujuga():
    cv = Canvas(81015)
    if ICON:
        skyfill(cv, '#2c6cc8', '#a8d0ec', 0.62, clouds=0.15)
        ms = {}
        for (key, x, y, r) in (('a', 0.62, 0.36, 0.15), ('b', 0.32, 0.43, 0.13), ('c', 0.86, 0.48, 0.12), ('d', 0.14, 0.60, 0.14), ('e', 0.50, 0.60, 0.19),
                               ('f', 0.84, 0.72, 0.16), ('g', 0.28, 0.83, 0.17), ('h', 0.66, 0.90, 0.15), ('i', 0.06, 0.93, 0.12)):
            ms[key] = boulder(cv, x, y, r)
            if key == 'd':
                pecked(cv, union(emu_track_m(0.13, 0.66, 0.065), emu_track_m(0.19, 0.585, 0.05, 10)) * ms[key])
            if key == 'e':
                pecked(cv, kangaroo_m(0.49, 0.70, 0.19, d=1) * ms[key])
            if key == 'f':
                pecked(cv, stickman_m(0.84, 0.80, 0.14) * ms[key])
            if key == 'g':
                pecked(cv, emu_track_m(0.25, 0.89, 0.06, -10) * ms[key])
            if key in ('c', 'f'):
                spinifex(cv, 0.37 if key == 'c' else 0.48, 0.71 if key == 'c' else 0.98, 0.06)
        spinifex(cv, 0.97, 0.60, 0.05)
        return fin(cv, 'gold', 'gold')
    cv.fill(vgrad('#3a5aa8', '#f4c890', 0.0, 0.52))
    sundisc(cv, 1.10, 0.44, 0.05, '#fff0c8', '#ffb060', reach=6, a=0.8)
    K.sea(cv, '#1e9aa8', 0.52, waves=0.45)
    for (a, b_, h) in ((-0.32, 0.05, 0.035), (0.92, 1.30, 0.03)):
        S(cv, spoly([(a, 0.525), ((a + b_) / 2 - 0.05, 0.525 - h), ((a + b_) / 2 + 0.05, 0.525 - h * 0.8), (b_, 0.525)], 4), '#8a3a24', bv=0.006, gloss=0.1, sh=0, ol=0.25)
    rng = cv.rng
    bl = []
    for i in range(30):
        x = -0.32 + 1.18 * rng.random()
        top = 0.30 + 0.32 * ((x - 0.30) / 0.6) ** 2
        y = top + (1.0 - top) * rng.random() ** 0.8
        bl.append((y, x, 0.05 + 0.06 * rng.random() * (0.6 + y)))
    for (y, x, r) in sorted(bl):
        m = boulder(cv, x, y, r)
        rim(cv, m, '#ffb070', 1.0, -0.2, 0.45, 0.01)
        if rng.random() < 0.35:
            spinifex(cv, x + r * 0.9, y + r * 0.5, r * 0.5)
    for (x, y, r, kind) in ((-0.16, 0.95, 0.16, 'k'), (0.05, 0.86, 0.17, 'k2'), (0.42, 0.82, 0.15, 'm'), (0.72, 0.93, 0.14, 't')):
        m = boulder(cv, x, y, r)
        rim(cv, m, '#ffb070', 1.0, -0.2, 0.45, 0.01)
        if kind == 'k':
            em = kangaroo_m(x, y + r * 0.45, r * 0.9, d=-1)
        elif kind == 'k2':
            em = union(kangaroo_m(x - r * 0.15, y + r * 0.5, r * 1.0, d=1), emu_track_m(x + r * 0.55, y + r * 0.2, r * 0.3))
        elif kind == 'm':
            em = union(stickman_m(x - r * 0.3, y + r * 0.45, r * 0.8), stickman_m(x + r * 0.3, y + r * 0.45, r * 0.8))
        else:
            em = union(*[emu_track_m(x - r * 0.5 + r * 0.35 * k_, y + r * (0.4 - 0.25 * k_), r * 0.28, 15) for k_ in range(4)])
        pecked(cv, em * m)
    spinifex(cv, 0.24, 0.98, 0.07)
    spinifex(cv, 0.90, 0.99, 0.06)
    return fin(cv, 'gold', 'gold')


# ====================================================================== FA 2: Bon
@reg()
def hz_tech_bon():
    cv = Canvas(81004)
    field(cv, '#2c4cb4', '#08103a', 0.5, 0.40, 0.8, tex=0.1)
    sparkles(cv, 18, 0.08, 0.06, 0.92, 0.45, '#dfe8ff', 0.002, 0.004, 0.7, 0.3)
    cv.glow(ell(0.29, 0.22, 0.07), '#ffd060', 0.08, 0.6)
    S(cv, ell(0.29, 0.22, 0.068), '#f6c838', bv=0.03, gloss=0.6, sh=0.2)
    S(cv, sub(ell(0.71, 0.22, 0.068), ell(0.738, 0.198, 0.06)), '#e6ecf6', bv=0.015, gloss=0.6, sh=0.2)
    ridge(cv, [(XL, 0.84), (0.25, 0.80), (0.75, 0.81), (XR, 0.84)], '#1c2c66', bv=0.01, ol=0.2)
    pk = poly([(0.13, 0.81), (0.34, 0.50), (0.43, 0.39), (0.5, 0.355), (0.57, 0.39), (0.66, 0.50), (0.87, 0.81)])
    S(cv, pk, vgrad('#ffffff', '#c6d2ec', 0.35, 0.81), bv=0.03, gloss=0.35, sh=0.4)
    cv.over('#7f93c4', poly([(0.5, 0.355), (0.57, 0.39), (0.66, 0.50), (0.87, 0.81), (0.56, 0.81), (0.52, 0.5)]) * pk * 0.55)
    cv.over('#5a6a9a', union(line([(0.5, 0.42), (0.5, 0.64)], 0.016), lines([((0.40, 0.52), (0.60, 0.52)), ((0.35, 0.60), (0.65, 0.60))], 0.006)) * pk * 0.45)
    prayer_flags(cv, (0.06, 0.73), (0.94, 0.73), 0.045, 9, 0.052)
    return fin(cv, 'azure')


@reg()
def hz_rel_bon():
    cv = Canvas(81005)
    field(cv, '#1a2a6a', '#050a22', tex=0.1)
    disc = K.token(cv, '#1d3c9e', 'gold', 0.40)
    cv.over('#0e1e5a', disc * band(0.75, 1.0) * 0.8)
    st = [(0.20, 0.765), (0.25, 0.765), (0.285, 0.685), (0.32, 0.685), (0.355, 0.605), (0.39, 0.605), (0.43, 0.525), (0.455, 0.525), (0.5, 0.42),
          (0.545, 0.525), (0.57, 0.525), (0.61, 0.605), (0.645, 0.605), (0.68, 0.685), (0.715, 0.685), (0.75, 0.765), (0.80, 0.765)]
    pk = poly(st)
    S(cv, pk, vgrad('#ffffff', '#d4def2', 0.42, 0.77), bv=0.02, gloss=0.4, sh=0.4)
    cv.over('#93a6d4', pk * hmask(0.49, 0.53) * 0.5)
    S(cv, sub(ell(0.5, 0.29, 0.088), ell(0.5, 0.258, 0.083)) * band(0.24, 1), '#e8eef8', bv=0.012, gloss=0.6, sh=0.25)
    cv.glow(ell(0.5, 0.262, 0.05), '#ffd060', 0.06, 0.6)
    S(cv, ell(0.5, 0.262, 0.05), '#f6c838', bv=0.022, gloss=0.65, sh=0.2)
    return fin(cv, 'gold')


@reg()
def hz_bonpo_lama():
    cv = Canvas(81006)
    skyfill(cv, '#2a5cc0', '#c4dcf0', 0.62, clouds=0.22)
    K.mountains(cv, 0.6, '#8c8aa0', n=4, height=0.22, snow=True)
    ridge(cv, [(XL, 0.66), (0.2, 0.62), (0.5, 0.65), (0.8, 0.61), (XR, 0.64)], '#9a7448', bv=0.015)
    ground(cv, 0.70, '#a8814e', tex=0.3)
    sk, mar = '#c08a5c', '#7a1c22'
    body(cv, (0.46, 0.37), (0.45, 0.61), 0.66, d=1,
         arms=([(0.39, 0.49), (0.40, 0.59)], [(0.55, 0.47), (0.615, 0.50)]),
         legs=([(0.42, 0.77), (0.38, 0.925)], [(0.50, 0.77), (0.555, 0.925)]),
         cloth='#e0a82a', skin=sk, legc=mar, shoe='#3a2418', sleeve=0, head=(0.465, 0.31),
         robe=[(0.355, 0.57), (0.555, 0.57), (0.605, 0.935), (0.33, 0.935)], robec='#6e1820')
    S(cv, spoly([(0.395, 0.365), (0.47, 0.36), (0.535, 0.56), (0.47, 0.62), (0.40, 0.60)], 4), mar, bv=0.014, gloss=0.2, sh=0.2)
    hx, hy, hr = 0.468, 0.305, 0.054
    hd(cv, hx, hy, hr, sk, d=1, expr='calm')
    hat = union(poly([(hx - 0.07, hy - 0.025), (hx - 0.045, hy - 0.08), (hx - 0.012, hy - 0.205), (hx + 0.022, hy - 0.215), (hx + 0.05, hy - 0.08), (hx + 0.07, hy - 0.025)]),
                poly([(hx - 0.07, hy - 0.03), (hx - 0.088, hy + 0.07), (hx - 0.055, hy + 0.075), (hx - 0.045, hy - 0.02)]))
    S(cv, hat, '#f2c22c', bv=0.012, gloss=0.5, sh=0.2)
    cv.mul(lines([((hx - 0.03 + 0.012 * k, hy - 0.05), (hx - 0.005 + 0.004 * k, hy - 0.19)) for k in range(4)], 0.004) * hat, 0.25)
    S(cv, line([(0.615, 0.50), (0.633, 0.375)], 0.012), '#6a4426', bv=0.004, gloss=0.3, sh=0.25)
    S(cv, rrect(0.603, 0.30, 0.667, 0.375, 0.01), '#e8c048', bv=0.016, gloss=0.75, sh=0.3)
    D(cv, union(rect(0.603, 0.305, 0.667, 0.318), rect(0.603, 0.357, 0.667, 0.37)), '#b8302a', bv=0.003)
    S(cv, ell(0.635, 0.29, 0.012), '#e8c048', bv=0.006, gloss=0.7, sh=0.1, ol=0.4)
    S(cv, line([(0.667, 0.33), (0.69, 0.375)], 0.004), '#5a4a3a', bv=0, sh=0, ol=0.25)
    S(cv, ell(0.692, 0.38, 0.011), '#c8a040', bv=0.005, gloss=0.6, sh=0.15, ol=0.45)
    S(cv, ell(0.616, 0.50, 0.02), sk, bv=0.008, gloss=0.2, sh=0.1, ol=0.45)
    return fin(cv, 'jade')


@reg()
def hz_bon_temple():
    cv = Canvas(81016)
    skyfill(cv, '#1e5cc8', '#aacce8', 0.62, clouds=0.25)
    K.mountains(cv, 0.64, '#9c7a58', n=3, height=0.22, snow=True)
    ground(cv, 0.80, '#aa824c', tex=0.3)
    for (px, top) in ((0.08, 0.40), (0.93, 0.40)):
        S(cv, rect(px - 0.008, top, px + 0.008, 0.86), '#6a4a2a', bv=0.003, gloss=0.3, sh=0.3)
    prayer_flags(cv, (0.08, 0.41), (0.27, 0.50), 0.04, 4, 0.045)
    prayer_flags(cv, (0.73, 0.50), (0.93, 0.41), 0.04, 4, 0.045)
    tib_block(cv, 0.24, 0.76, 0.86, 0.36, wins=((0.33, 0.66), (0.67, 0.66)), win=(0.04, 0.06))
    golden_roof(cv, 0.5, 0.50, 0.30, 0.11)
    for x in (0.27, 0.73):
        gyaltsen(cv, x, 0.50, 0.05)
    D(cv, rect(0.43, 0.665, 0.57, 0.86), '#1a1414', bv=0.003)
    S(cv, rect(0.445, 0.68, 0.555, 0.86), '#2a58b8', bv=0.008, gloss=0.4, sh=0, ol=0.4)
    D(cv, line([(0.5, 0.68), (0.5, 0.86)], 0.004), '#142a60', bv=0)
    D(cv, union(ell(0.48, 0.77, 0.007), ell(0.52, 0.77, 0.007)), '#f0c040', bv=0.003, gloss=0.8)
    cv.glow(ell(0.5, 0.615, 0.03), '#ffd060', 0.03, 0.5)
    S(cv, ell(0.5, 0.615, 0.03), '#f2c43a', bv=0.014, gloss=0.7, sh=0.2, ol=0.45)
    return fin(cv, 'bronze')


@reg()
def hz_bon_monastery():
    cv = Canvas(81017)
    skyfill(cv, '#2a64c8', '#d0e2ee', 0.45, clouds=0.2)
    ridge(cv, [(XL, 0.42), (-0.05, 0.36), (0.06, 0.30), (0.16, 0.38), (0.24, 0.42)], '#b4b8c8', bv=0.01)
    hill = ridge(cv, [(XL, 0.86), (0.0, 0.78), (0.2, 0.64), (0.45, 0.44), (0.66, 0.26), (0.82, 0.14), (0.95, 0.10), (XR, 0.09)], '#8a6a44', bv=0.03, ol=0.4)
    texture(cv, hill, 0.25, 18)
    blds = [(0.58, 0.86, 0.29, 0.14, 1), (0.30, 0.56, 0.47, 0.12, 0), (0.64, 0.94, 0.50, 0.14, 0), (0.08, 0.40, 0.66, 0.14, 0),
            (0.42, 0.72, 0.75, 0.17, 1), (0.74, 0.98, 0.86, 0.14, 0), (0.04, 0.30, 0.92, 0.12, 0)]
    for (x0, x1, base, h, red) in blds:
        n = max(2, int((x1 - x0) / 0.09))
        wins = [(x0 + (x1 - x0) * (k + 0.5) / n, base - h * 0.42) for k in range(n)]
        tib_block(cv, x0, x1, base, h, wall=TIB_R if red else TIB_W, frieze='#3e0e10' if red else TIB_M, wins=wins, win=(0.018, 0.03), found=0.1)
    golden_roof(cv, 0.72, 0.15, 0.17, 0.07)
    return fin(cv, 'bronze')


@reg()
def hz_bon_dialectic_school():
    cv = Canvas(81018)
    skyfill(cv, '#3a7ad0', '#dce8f2', 0.3, clouds=0.15)
    tib_block(cv, XL, XR, 0.62, 0.44, batter=0.0, wins=((0.16, 0.36), (0.50, 0.36), (0.84, 0.36)), win=(0.045, 0.06))
    ground(cv, 0.62, '#b0a898', tex=0.2)
    joints = lines([((XL, y), (XR, y)) for y in (0.68, 0.75, 0.84, 0.95)] + [((0.5 + (x - 0.5) * 0.45, 0.62), (x, 1.05)) for x in np.arange(-0.9, 1.95, 0.14)], 0.004)
    cv.mul(joints * band(0.62, 1.1), 0.25)
    sk, mar, yel = '#b88458', '#7a1c22', '#e2a82a'
    body(cv, (0.35, 0.40), (0.34, 0.62), 0.62, d=1,
         arms=([(0.30, 0.31), (0.33, 0.19)], [(0.44, 0.44), (0.53, 0.40)]),
         legs=([(0.31, 0.77), (0.28, 0.92)], [(0.40, 0.76), (0.46, 0.90)]),
         cloth=yel, skin=sk, legc=mar, shoe='#3a2418', sleeve=0, head=(0.355, 0.345),
         robe=[(0.26, 0.58), (0.43, 0.58), (0.48, 0.90), (0.24, 0.92)], robec='#6e1820')
    S(cv, spoly([(0.29, 0.40), (0.36, 0.395), (0.42, 0.58), (0.36, 0.64), (0.29, 0.62)], 4), mar, bv=0.014, gloss=0.2, sh=0.2)
    hd(cv, 0.357, 0.34, 0.052, sk, d=1, expr='happy')
    motion(cv, [[(0.27, 0.16), (0.24, 0.13)], [(0.30, 0.12), (0.30, 0.09)], [(0.36, 0.14), (0.39, 0.11)]], '#ffffff', 0.006, 0.9)
    S(cv, ell(0.73, 0.86, 0.15, 0.055), '#6e1820', bv=0.02, gloss=0.2, sh=0.4)
    body(cv, (0.73, 0.62), (0.735, 0.82), 0.55, d=-1, arms=([(0.80, 0.72), (0.83, 0.83)], [(0.66, 0.72), (0.62, 0.83)]),
         cloth=yel, skin=sk, sleeve=0, head=(0.728, 0.57))
    S(cv, spoly([(0.69, 0.62), (0.76, 0.615), (0.79, 0.80), (0.72, 0.84), (0.68, 0.80)], 4), mar, bv=0.014, gloss=0.2, sh=0.2)
    hd(cv, 0.726, 0.565, 0.05, sk, d=-1, expr='calm')
    return fin(cv, 'bronze')


@reg()
def hz_matri_mantra_wall():
    cv = Canvas(81019)
    skyfill(cv, '#1c56c4', '#bad6ee', 0.6, clouds=0.25)
    K.mountains(cv, 0.6, '#8c7658', n=3, height=0.24, snow=True)
    ground(cv, 0.6, '#9c8258', tex=0.3)
    prayer_flags(cv, (XL, 0.14), (0.62, 0.30), 0.06, mw(9, 13), 0.045)
    prayer_flags(cv, (0.38, 0.22), (XR, 0.10), 0.05, mw(8, 12), 0.042)

    def P(u, v):
        f = 1 - (1 - u) ** 1.7
        x = -0.02 + 0.99 * f
        top = 0.54 + 0.065 * f
        bot = 0.93 - 0.23 * f
        return (x, top + (bot - top) * v)
    S(cv, poly([P(0, 0), P(1, 0), P(1, 1), P(0, 1)]), '#7e7e7a', bv=0.008, gloss=0.1, sh=0.4)
    cols_ = ['#f4f0e6', '#d63a2a', '#f0c030']
    nu, nv = 7, 3
    for i in range(nu):
        for j in range(nv):
            u0, u1, v0, v1 = i / float(nu), (i + 1) / float(nu), j / float(nv), (j + 1) / float(nv)
            q = poly([P(u0 + 0.01, v0 + 0.03), P(u1 - 0.01, v0 + 0.03), P(u1 - 0.01, v1 - 0.03), P(u0 + 0.01, v1 - 0.03)])
            S(cv, q, mix('#aaaaa4', '#7c7c78', ((i * 3 + j * 5) % 7) / 7.0), bv=0.006, gloss=0.2, sh=0.15, ol=0.35)
            segs = []
            for r_ in range(2):
                vv = v0 + (v1 - v0) * (0.38 + 0.3 * r_)
                for k in range(3):
                    ua = u0 + (u1 - u0) * (0.12 + 0.27 * k)
                    segs.append((P(ua, vv), P(ua + (u1 - u0) * 0.2, vv)))
            cv.over(cols_[(i + j) % 3], lines(segs, mw(0.008, 0.005)) * q * 0.95)
    tops = [(P(u, 0)[0] + 0.01, P(u, 0)[1] - 0.012, 0.045 * (1.2 - u), 0.016 * (1.2 - u)) for u in np.linspace(0.02, 0.98, 16)]
    S(cv, ells(tops), '#9a9a94', bv=0.006, gloss=0.2, sh=0.3, ol=0.4)
    return fin(cv, 'bronze')


def tib_monastery(cv, x0, x1, base, h, wins_rows=2, red_top=0.0, roofs=()):
    """A big Tibetan monastery building with window rows and golden roofs."""
    n = max(3, int((x1 - x0) / 0.1))
    wins = []
    for r_ in range(wins_rows):
        y = base - h * (0.2 + 0.28 * r_)
        wins += [(x0 + (x1 - x0) * (k + 0.5) / n, y) for k in range(n)]
    tib_block(cv, x0, x1, base, h, wins=wins, win=(0.022 * (x1 - x0) / 0.4 + 0.01, 0.034), red_top=red_top)
    for (cx, w) in roofs:
        golden_roof(cv, cx, base - h, w, w * 0.4)
    for x in (x0 + 0.03, x1 - 0.03):
        gyaltsen(cv, x, base - h, 0.035)


@reg(splash=True)
def hz_yeru_wensakha():
    cv = Canvas(81020)
    skyfill(cv, '#1546b8', '#a6c6e6', 0.46, clouds=mw(0.08, 0.12))
    for pts, col, q, sn, rb in (([(XL, 0.330), (-0.08, 0.235), (0.05, 0.190), (0.16, 0.245), (0.31, 0.205), (0.45, 0.255), (0.62, 0.215), (0.74, 0.150), (0.86, 0.215), (1.02, 0.185), (XR, 0.27)], '#8a96b6', 3, 0.285, 1.2),
                                ([(XL, 0.43), (-0.12, 0.345), (0.02, 0.285), (0.16, 0.365), (0.30, 0.310), (0.48, 0.245), (0.64, 0.320), (0.80, 0.275), (0.98, 0.350), (1.14, 0.300), (XR, 0.38)], '#a07c58', 4, None, 1.3),
                                ([(XL, 0.455), (0.0, 0.425), (0.25, 0.455), (0.55, 0.415), (0.85, 0.445), (1.1, 0.415), (XR, 0.46)], '#b48e60', 9, None, 0.9)):
        m = poly(KS.crest(pts, q, rough=0.15) + [(XR, 0.62), (XL, 0.62)], soft=1.0)
        cv.over(vgrad(lighten(col, 0.10), darken(col, 0.12), min(p[1] for p in pts), 0.50), m)
        KS.rock_face(cv, m, q, snow=sn, ribs=rb)
        cv.over('#c6d4e4' if q == 3 else '#d8c4a4', m * KS.step(0.24, 0.48, YN) * (0.55 if q == 3 else 0.28))
    ground(cv, 0.47, '#c8a874', tex=0.25)
    rv = poly([(XL, 0.885), (0.2, 0.865), (0.5, 0.90), (0.8, 0.855), (XR, 0.875), (XR, 0.96), (0.8, 0.935), (0.5, 0.985), (0.2, 0.945), (XL, 0.965)])
    cv.over(vgrad('#5a96d0', '#2a5a98', 0.85, 0.99), rv)
    cv.add('#ffffff', rv * np.clip((noise(cv.rng, 40, 2) - 0.6) * 3, 0, 1) * 0.4)
    wall_w, wall_m = TIB_W, '#7a2224'
    S(cv, rect(0.10, 0.455, 0.90, 0.50), wall_w, bv=0.008, gloss=0.1, sh=0.3)
    D(cv, rect(0.10, 0.455, 0.90, 0.468), wall_m, bv=0.003)
    for side in (-1, 1):
        xa, xb = (0.10, 0.02) if side < 0 else (0.90, 0.98)
        S(cv, poly([(xa, 0.455), (xb, 0.70), (xb, 0.76), (xa, 0.50)]), darken(wall_w, 0.12), bv=0.006, gloss=0.1, sh=0.2)
    tib_monastery(cv, 0.14, 0.34, 0.60, 0.11, wins_rows=1)
    tib_monastery(cv, 0.66, 0.86, 0.60, 0.12, wins_rows=1)
    tib_block(cv, 0.35, 0.65, 0.64, 0.21, wall=TIB_R, frieze='#3e0e10', wins=[(0.40, 0.53), (0.47, 0.53), (0.53, 0.53), (0.60, 0.53)], win=(0.02, 0.035))
    golden_roof(cv, 0.5, 0.43, 0.16, 0.07)
    gyaltsen(cv, 0.375, 0.43, 0.035)
    gyaltsen(cv, 0.625, 0.43, 0.035)
    if WIDE:
        for (x, d, bk) in ((0.30, 1, True), (0.40, 1, True), (0.62, -1, True), (0.72, -1, False), (0.20, 1, False)):
            monk(cv, x, 0.735, 0.085, d=d, book=bk)
        K.stupa(cv, 1.12, 0.66, 0.18)
        K.stupa(cv, -0.13, 0.67, 0.16)
    S(cv, rect(0.02, 0.70, 0.98, 0.77), wall_w, bv=0.01, gloss=0.12, sh=0.35)
    D(cv, rect(0.02, 0.70, 0.98, 0.716), wall_m, bv=0.004)
    D(cv, union(rect(0.46, 0.725, 0.54, 0.77), ell(0.5, 0.725, 0.04, 0.02)), '#3a2018', bv=0.004)
    return fin(cv, 'gold', 'gold')


@reg(splash=True)
def hz_menri_monastery():
    cv = Canvas(81021)
    skyfill(cv, '#2a6ac8', '#dceaf2', 0.45, clouds=0.2)
    if WIDE:
        K.mountains(cv, 0.40, '#a8b0c8', n=5, height=0.16, snow=True)
    slope = ridge(cv, [(XL, 0.62), (0.0, 0.52), (0.2, 0.38), (0.42, 0.24), (0.62, 0.16), (0.82, 0.14), (1.0, 0.20), (XR, 0.26)], '#5a8c4a', bv=0.03, ol=0.35)
    texture(cv, slope, 0.3, 14)
    if WIDE:
        rv = poly([(XL, 0.97), (-0.1, 0.90), (0.0, 0.86), (0.05, 0.92), (-0.02, 1.05), (XL, 1.05)])
        cv.over('#4a86c0', rv * 0.9)
        prayer_flags(cv, (0.74, 0.30), (1.25, 0.20), 0.07, 9, 0.034)
        prayer_flags(cv, (0.26, 0.30), (-0.25, 0.36), 0.06, 9, 0.034)
        for (x0, x1, base, h) in ((-0.24, 0.10, 0.80, 0.14), (0.90, 1.24, 0.78, 0.15), (-0.12, 0.10, 0.58, 0.10), (0.92, 1.14, 0.56, 0.11)):
            tib_monastery(cv, x0, x1, base, h, wins_rows=1, red_top=0.04)
    tib_monastery(cv, 0.16, 0.84, 0.86, 0.46, wins_rows=3, red_top=0.13, roofs=((0.32, 0.12), (0.5, 0.16), (0.68, 0.12)))
    S(cv, poly([(0.43, 0.86), (0.57, 0.86), (0.60, 1.02), (0.40, 1.02)]), '#cfc6b4', bv=0.008, gloss=0.2, sh=0.3)
    cv.mul(lines([((0.40, y), (0.60, y)) for y in np.arange(0.88, 1.02, 0.025)], 0.004) * poly([(0.43, 0.86), (0.57, 0.86), (0.60, 1.02), (0.40, 1.02)]), 0.3)
    if WIDE:
        for (x, y, d) in ((0.47, 0.93, 1), (0.53, 0.97, -1), (0.36, 0.95, 1), (0.66, 0.94, -1)):
            monk(cv, x, y, 0.08, d=d)
    return fin(cv, 'gold', 'gold')


# ====================================================================== FA 3: Mithraism
@reg()
def hz_tech_mithraism():
    cv = Canvas(81007)
    field(cv, '#1e2a5e', '#05081a', 0.5, 0.35, 0.85, tex=0.08)
    sparkles(cv, 22, 0.06, 0.06, 0.94, 0.4, '#dfe6ff', 0.002, 0.004, 0.8, 0.3)
    rock = poly([(0.06, 0.95), (0.08, 0.42), (0.16, 0.23), (0.32, 0.13), (0.5, 0.10), (0.68, 0.13), (0.84, 0.23), (0.92, 0.42), (0.94, 0.95)])
    mouth = union(ell(0.5, 0.50, 0.25, 0.27) * band(-1, 0.50), rect(0.25, 0.495, 0.75, 0.97))
    cv.over(rgrad(0.5, 0.56, 0.38, '#b02c1c', '#3a0a0c'), mouth)
    S(cv, sub(rock, mouth), '#5a463a', bv=0.04, gloss=0.15, sh=0.45, depth=1.3)
    cv.mul(sub(rock, mouth) * np.clip((noise(cv.rng, 14, 3) - 0.45) * 2.0, 0, 1), 0.35)
    for k in range(7):
        a = math.radians(200 + 140 * k / 6.0)
        x, y = 0.5 + 0.285 * math.cos(a), 0.50 + 0.305 * math.sin(a)
        cv.glow(ell(x, y, 0.012), '#ffe28a', 0.02, 0.6)
        S(cv, star(x, y, 0.024, 5, 0.45), '#ffe07a', bv=0.006, gloss=0.6, sh=0.2, ol=0.4, ow=0.004)
    rayed_sun(cv, 0.5, 0.56, 0.062, n=12, L=2.0, col='#f4c638', glow=0.7)
    p0, p1 = (0.31, 0.80), (0.70, 0.30)
    g = (p0[0] + (p1[0] - p0[0]) * 0.24, p0[1] + (p1[1] - p0[1]) * 0.24)
    S(cv, line([p0, g], 0.034), '#6a3a20', bv=0.01, gloss=0.3, sh=0.35)
    S(cv, blade([g, p1], 0.06, 0.004), '#e8ecf2', bv=0.014, gloss=0.85, sh=0.4)
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    nx, ny = -(p1[1] - p0[1]) / L, (p1[0] - p0[0]) / L
    S(cv, line([(g[0] - nx * 0.07, g[1] - ny * 0.07), (g[0] + nx * 0.07, g[1] + ny * 0.07)], 0.026), '#e2b23c', bv=0.008, gloss=0.7, sh=0.3)
    S(cv, ell(p0[0], p0[1], 0.026), '#e2b23c', bv=0.012, gloss=0.7, sh=0.3)
    return fin(cv, 'azure')


@reg()
def hz_rel_mithraism():
    cv = Canvas(81008)
    field(cv, '#1a224e', '#04071a', tex=0.08)
    disc = K.token(cv, '#1c2a66', 'gold', 0.40)
    rng = cv.rng
    sm = Z()
    for _ in range(30):
        rr, a = 0.36 * math.sqrt(rng.random()), 2 * math.pi * rng.random()
        x, y = 0.5 + rr * math.cos(a), 0.5 + rr * math.sin(a)
        if abs(x - 0.5) < 0.18 and 0.17 < y < 0.86:
            continue
        sm = union(sm, star(x, y, 0.012 + 0.008 * rng.random(), 4, 0.35))
    cv.add('#e8eeff', sm * disc * 0.9)
    rayed_sun(cv, 0.5, 0.31, 0.058, n=7, L=2.25, col='#f6c838', ray_w=0.5, glow=0.6)
    capm = phrygian(0.5, 0.77, 0.30, d=1, lappet=True)
    S(cv, capm, '#c62a22', bv=0.03, gloss=0.4, sh=0.4)
    D(cv, capm * band(0.735, 0.79), '#8a1a16', bv=0.006)
    return fin(cv, 'gold')


@reg()
def hz_mithraic_initiate():
    cv = Canvas(81009)
    field(cv, '#4a3428', '#120a06', 0.62, 0.40, 0.75, tex=0.25, scale=7)
    ys = (0.16, 0.30, 0.44, 0.58, 0.72)
    jm = lines([((XL, y), (XR, y)) for y in ys] + [((x + 0.08 * (r % 2), y0), (x + 0.08 * (r % 2), y0 + 0.14)) for r, y0 in enumerate(ys) for x in np.arange(-0.1, 1.2, 0.16)], 0.006)
    cv.mul(jm * band(-1, 0.86), 0.35)
    ground(cv, 0.86, '#2e221a', tex=0.3)
    cv.add('#ffb050', rmask(0.67, 0.44, 0.5) ** 2 * 0.65)
    sk = '#c8946a'
    S(cv, spoly([(0.37, 0.33), (0.47, 0.33), (0.46, 0.52), (0.41, 0.80), (0.28, 0.84), (0.30, 0.56)], 4), '#a82020', bv=0.02, gloss=0.2, sh=0.4)
    b = body(cv, (0.45, 0.35), (0.44, 0.60), 0.66, d=1,
             arms=([(0.385, 0.47), (0.375, 0.58)], [(0.535, 0.46), (0.63, 0.45)]),
             legs=([(0.41, 0.76), (0.39, 0.925)], [(0.48, 0.76), (0.50, 0.925)]),
             cloth='#c08a3c', skin=sk, legc=sk, shoe='#5a3a20', sleeve=0.3, head=(0.455, 0.29),
             robe=[(0.37, 0.57), (0.52, 0.57), (0.545, 0.72), (0.35, 0.72)], robec='#a8281e')
    cv.mul(lines([((0.40, y), (0.50, y)) for y in (0.42, 0.46, 0.50, 0.54)], 0.005) * b['mask'] * rect(0.39, 0.38, 0.51, 0.565), 0.35)
    D(cv, rect(0.375, 0.565, 0.515, 0.585), '#e0b050', bv=0.004, ol=0.35)
    hd(cv, 0.457, 0.29, 0.054, sk, d=1, expr='calm', hair='short', hairc='#3a2414', beard='short', beardc='#3a2414')
    S(cv, phrygian(0.455, 0.278, 0.115, d=1), '#b82822', bv=0.012, gloss=0.35, sh=0.15)
    roman_lamp(cv, 0.665, 0.447, 0.07, d=1)
    S(cv, ell(0.632, 0.452, 0.02), sk, bv=0.008, gloss=0.2, sh=0.1, ol=0.45)
    rim(cv, b['mask'], '#ffc070', 1.0, -0.2, 0.5, 0.008)
    return fin(cv, 'jade')


def mithraeum_room(cv, relief=True, benches_lit=True, far='#5a4434', altar=False):
    """Long low vaulted hall in one-point perspective: benches both sides, far niche with the cult image."""
    cv.fill(vgrad('#2a1e18', '#140e0a', 0, 1))
    for side in (-1, 1):
        wm = poly([(0.5 + side * 0.62, 0.86), (0.5 + side * 0.12, 0.62), (0.5 + side * 0.12, 0.34), (0.5 + side * 0.62, 0.0), (0.5 + side * 1.0, -0.2), (0.5 + side * 1.0, 0.9)])
        cv.over(vgrad('#4a3a30', '#6a5444', 0.0, 0.8), wm)
        texture(cv, wm, 0.35, 26)
    for t in (0.18, 0.42, 0.7):
        cy, rr = 0.42 + 0.30 * t, 0.12 + 0.62 * t
        S(cv, arc(0.5, cy, rr, rr * 0.8, 180, 360, 0.012 + 0.03 * t), '#3a2c24', bv=0.008, gloss=0.15, sh=0.3, ol=0.4)
    niche = union(rect(0.38, 0.40, 0.62, 0.64), ell(0.5, 0.40, 0.12, 0.10) * band(-1, 0.40))
    cv.over(vgrad('#8a6a4e', far, 0.3, 0.64), niche)
    cv.add('#ffb050', rmask(0.5, 0.50, 0.26) ** 1.5 * 0.7)
    if relief:
        tauroctony(cv, 0.5, 0.52, 0.20, bull='#e6d8c0', man='#e6d8c0', sh=0.25)
    for side in (-1, 1):
        top = poly([(0.5 + side * 0.62, 0.80), (0.5 + side * 0.22, 0.80), (0.5 + side * 0.06, 0.62), (0.5 + side * 0.12, 0.62)])
        face = poly([(0.5 + side * 0.22, 0.80), (0.5 + side * 0.22, 1.05), (0.5 + side * 0.06, 0.66), (0.5 + side * 0.06, 0.62)])
        S(cv, top, '#8a7058', bv=0.006, gloss=0.2, sh=0.3, ol=0.4)
        S(cv, face, '#5a4434', bv=0.006, gloss=0.1, sh=0.2, ol=0.4)
    cv.over(vgrad('#3a2c22', '#6a5240', 0.64, 1.0), poly([(0.28, 1.05), (0.72, 1.05), (0.56, 0.66), (0.44, 0.66)]))
    if benches_lit:
        for side in (-1, 1):
            cv.add('#ffa040', rmask(0.5 + side * 0.36, 0.72, 0.3) ** 2 * 0.45)
            roman_lamp(cv, 0.5 + side * 0.34, 0.765, 0.05, d=-side)
    if altar:
        S(cv, rect(0.455, 0.60, 0.545, 0.68), '#efe8dc', bv=0.006, gloss=0.3, sh=0.4)


@reg()
def hz_mithraeum():
    cv = Canvas(81022)
    mithraeum_room(cv)
    return fin(cv, 'bronze')


@reg()
def hz_mithraic_brotherhood():
    cv = Canvas(81023)
    field(cv, '#8a2018', '#240606', 0.5, 0.42, 0.75, tex=0.15)
    rails = rects([(0.385, 0.10, 0.415, 0.92), (0.585, 0.10, 0.615, 0.92)])
    rungs = rects([(0.40, y - 0.012, 0.60, y + 0.012) for y in np.linspace(0.17, 0.85, 7)])
    S(cv, union(rails, rungs), '#ecdcb0', bv=0.01, gloss=0.4, sh=0.45)
    sk1, sk2 = '#d8a07a', '#c08a5e'
    S(cv, sline([(-0.06, 0.88), (0.20, 0.72), (0.45, 0.57)], 0.12), sk1, bv=0.03, gloss=0.3, sh=0.4)
    S(cv, sline([(1.06, 0.88), (0.80, 0.72), (0.55, 0.57)], 0.12), sk2, bv=0.03, gloss=0.3, sh=0.4)
    S(cv, sline([(-0.08, 0.90), (0.15, 0.76)], 0.16), '#a8221a', bv=0.03, gloss=0.3, sh=0.3)
    D(cv, sline([(0.135, 0.79), (0.165, 0.735)], 0.028), '#e8c050', bv=0.006, ol=0.4)
    S(cv, sline([(1.08, 0.90), (0.85, 0.76)], 0.16), '#c8903a', bv=0.03, gloss=0.5, sh=0.3)
    D(cv, sline([(0.865, 0.79), (0.835, 0.735)], 0.028), '#f0e0b0', bv=0.006, ol=0.4)
    S(cv, ellp(0.465, 0.565, 0.075, 0.06, -28), sk1, bv=0.025, gloss=0.3, sh=0.3)
    S(cv, ellp(0.535, 0.55, 0.075, 0.058, 28), sk2, bv=0.025, gloss=0.3, sh=0.3)
    fing = lines([((0.49 + 0.022 * k, 0.505 + 0.006 * k), (0.47 + 0.022 * k, 0.585 + 0.004 * k)) for k in range(4)], 0.018)
    S(cv, fing * ellp(0.52, 0.55, 0.075, 0.07, 0), sk2, bv=0.006, gloss=0.3, sh=0.1, ol=0.55)
    S(cv, sline([(0.43, 0.53), (0.47, 0.50), (0.53, 0.495)], 0.026), sk1, bv=0.008, gloss=0.3, sh=0.15, ol=0.55)
    return fin(cv, 'bronze')


@reg()
def hz_painted_mithraeum():
    cv = Canvas(81024)
    cv.fill('#1a1410')
    vault = ell(0.5, 0.58, 0.62, 0.54) * band(-1, 0.58)
    cv.over(vgrad('#2a48a8', '#101c54', 0.04, 0.58), vault)
    rng = cv.rng
    st = Z()
    for _ in range(mw(16, 40)):
        x, y = 0.08 + 0.84 * rng.random(), 0.08 + 0.42 * rng.random()
        st = union(st, star(x, y, 0.016 + 0.012 * rng.random(), 6, 0.45))
    st = st * vault
    cv.glow(st, '#ffe08a', 0.012, 0.5)
    S(cv, st, '#f2cc52', bv=0.004, gloss=0.6, sh=0.15, ol=0.35, ow=0.004)
    S(cv, sub(ell(0.5, 0.58, 0.66, 0.58), ell(0.5, 0.58, 0.62, 0.54)) * band(-1, 0.58), '#6a5444', bv=0.012, gloss=0.2, sh=0.4)
    cv.over(vgrad('#efe2c8', '#c8b490', 0.56, 0.92), rect(XL, 0.56, XR, 0.93))
    S(cv, rect(0.15, 0.585, 0.85, 0.885), '#a8281e', bv=0.008, gloss=0.2, sh=0.35)
    cv.over(vgrad('#f4ead6', '#e4d4b4', 0.6, 0.87), rect(0.18, 0.605, 0.82, 0.865))
    tauroctony(cv, 0.5, 0.75, 0.42, bull='#f8f2e6', man='#f0e4d0', cloak='#c42a1e', sh=0.2)
    S(cv, ell(0.24, 0.65, 0.026), '#f0b830', bv=0.01, gloss=0.5, sh=0.1, ol=0.4)
    S(cv, sub(ell(0.76, 0.65, 0.026), ell(0.772, 0.642, 0.022)), '#c8ccd8', bv=0.006, gloss=0.5, sh=0.1, ol=0.4)
    ground(cv, 0.93, '#3a2c22', tex=0.2)
    for side in (-1, 1):
        cv.mul(blur(poly([(0.5 + side * 0.5, 0.0), (0.5 + side * 0.62, 0.0), (0.5 + side * 0.62, 1.0), (0.5 + side * 0.44, 1.0)]), 0.03), 0.5)
    return fin(cv, 'bronze')


@reg()
def hz_frontier_mithraeum():
    cv = Canvas(81025)
    skyfill(cv, '#76889a', '#d0d6da', 0.6, clouds=0.45, cl='#eef0f2')
    ridge(cv, [(XL, 0.50), (0.3, 0.46), (0.7, 0.48), (XR, 0.45)], '#6a8a6a', bv=0.01, ol=0.2)
    ground(cv, 0.62, '#5a8a40', tex=0.25)
    fw = rect(XL, 0.30, XR, 0.64)
    S(cv, fw, '#9a968c', bv=0.012, gloss=0.15, sh=0.3)
    cv.mul(lines([((XL, y), (XR, y)) for y in np.arange(0.34, 0.64, 0.045)] +
                  [((x + 0.04 * (int(y * 100) % 2), y), (x + 0.04 * (int(y * 100) % 2), y + 0.045)) for y in np.arange(0.30, 0.62, 0.045) for x in np.arange(-0.1, 1.2, 0.09)], 0.004) * fw, 0.3)
    S(cv, rects([(x, 0.255, x + 0.06, 0.305) for x in np.arange(XL, XR, 0.11)]), '#9a968c', bv=0.008, gloss=0.15, sh=0.25)
    S(cv, rect(0.76, 0.16, 0.98, 0.64), '#a29e94', bv=0.012, gloss=0.15, sh=0.35)
    S(cv, rects([(0.76 + 0.055 * k, 0.12, 0.79 + 0.055 * k, 0.165) for k in range(4)]), '#a29e94', bv=0.006, sh=0.2)
    D(cv, union(rect(0.85, 0.30, 0.89, 0.40), ell(0.87, 0.30, 0.02)), '#2a2420', bv=0.003)
    S(cv, rect(0.14, 0.50, 0.58, 0.82), '#b4aa98', bv=0.012, gloss=0.15, sh=0.45)
    cv.mul(lines([((0.14, y), (0.58, y)) for y in np.arange(0.54, 0.82, 0.04)], 0.004) * rect(0.14, 0.50, 0.58, 0.82), 0.3)
    S(cv, poly([(0.11, 0.51), (0.36, 0.40), (0.61, 0.51)]), '#8a4a3a', bv=0.012, gloss=0.2, sh=0.35)
    door = union(rect(0.30, 0.64, 0.42, 0.82), ell(0.36, 0.64, 0.06, 0.04) * band(-1, 0.64))
    cv.over(rgrad(0.36, 0.76, 0.12, '#ffb050', '#2a1408'), door)
    S(cv, ring(0.36, 0.64, 0.066, 0.046, 0.012) * band(-1, 0.645), '#c8bca6', bv=0.004, sh=0.1, ol=0.4)
    sk = '#c8946a'
    S(cv, spoly([(0.62, 0.53), (0.71, 0.53), (0.73, 0.80), (0.63, 0.84), (0.60, 0.70)], 4), '#b02420', bv=0.02, gloss=0.2, sh=0.35)
    b = body(cv, (0.665, 0.54), (0.67, 0.72), 0.48, d=-1, arms=([(0.71, 0.63), (0.72, 0.71)], [(0.62, 0.62), (0.60, 0.56)]),
             legs=([(0.69, 0.82), (0.70, 0.93)], [(0.65, 0.82), (0.64, 0.93)]), cloth='#8a8e94', skin=sk, legc=sk, shoe='#4a3020', sleeve=0.3,
             head=(0.665, 0.49), robe=[(0.62, 0.70), (0.72, 0.70), (0.73, 0.79), (0.61, 0.79)], robec='#a82a20')
    S(cv, line([(0.60, 0.26), (0.595, 0.94)], 0.01), '#7a5a38', bv=0.003, gloss=0.3, sh=0.3)
    S(cv, poly([(0.587, 0.26), (0.60, 0.21), (0.613, 0.26)]), '#c8ccd2', bv=0.004, gloss=0.7, sh=0.2)
    S(cv, ell(0.60, 0.56, 0.016), sk, bv=0.006, gloss=0.2, sh=0.1, ol=0.45)
    hd(cv, 0.665, 0.485, 0.04, sk, d=-1, expr='calm')
    S(cv, union(ell(0.668, 0.47, 0.046, 0.036) * band(-1, 0.48), rect(0.62, 0.465, 0.715, 0.48)), '#c89a48', bv=0.008, gloss=0.6, sh=0.1, ol=0.45)
    return fin(cv, 'bronze')


@reg(splash=True)
def hz_carnuntum_mithraeum():
    cv = Canvas(81026)
    if ICON:
        cv.fill(vgrad('#6e6458', '#3a322a', 0, 0.86))
        texture(cv, band(-1, 0.86), 0.3, 12)
        cv.mul(lines([((XL, y), (XR, y)) for y in (0.2, 0.36, 0.52, 0.68)], 0.006), 0.35)
        mouth = union(ell(0.5, 0.40, 0.25, 0.25) * band(-1, 0.40), rect(0.25, 0.40, 0.75, 0.88))
        cv.over(rgrad(0.5, 0.62, 0.36, '#c03a20', '#2a0806'), mouth)
        S(cv, sub(ell(0.5, 0.40, 0.29, 0.29) * band(-1, 0.40), ell(0.5, 0.40, 0.25, 0.25)), '#8a7c68', bv=0.014, gloss=0.2, sh=0.4)
        ground(cv, 0.86, '#9a8c74', tex=0.25)
        roman_altar(cv, 0.5, 0.95, 0.66)
        return fin(cv, 'gold', 'gold')
    cv.fill(vgrad('#7a828c', '#c8ccd0', 0.0, 0.46))
    texture(cv, band(-1, 0.46), 0.12, 4)
    ridge(cv, [(XL, 0.435), (0.2, 0.425), (0.6, 0.43), (1.0, 0.42), (XR, 0.43)], '#4a5a4a', bv=0.004, ol=0.2)
    cv.over(vgrad('#8a98a0', '#5a6870', 0.44, 0.54), band(0.44, 0.54))
    cv.add('#e0e6ea', band(0.44, 0.54) * np.clip((noise(cv.rng, 40, 2) - 0.6) * 3, 0, 1) * 0.3)
    ground(cv, 0.53, '#8c8a72', tex=0.3)
    cv.over('#e8ecf0', band(0.53, 1.1) * np.clip((noise(cv.rng, 60, 2) - 0.6) * 2.5, 0, 1) * 0.35)
    for x in (-0.18, -0.06, 1.06, 1.18):
        S(cv, line([(x, 0.18), (x, 0.80)], 0.008), '#5a4028', bv=0.003, gloss=0.3, sh=0.3)
        S(cv, ells([(x, 0.26 + 0.07 * k, 0.03, 0.03) for k in range(4)]), '#d8b048', bv=0.01, gloss=0.7, sh=0.3)
        S(cv, rect(x - 0.05, 0.53, x + 0.05, 0.64), '#b02a20', bv=0.006, gloss=0.2, sh=0.3)
        D(cv, rect(x - 0.05, 0.53, x + 0.05, 0.545), '#e8c050', bv=0.002)
    S(cv, union(ellp(-0.06, 0.15, 0.05, 0.025), ell(-0.06, 0.13, 0.018)), '#d8b048', bv=0.008, gloss=0.7, sh=0.3)
    mound = spoly([(0.12, 0.62), (0.3, 0.44), (0.7, 0.44), (0.88, 0.62)], 5)
    S(cv, mound, '#6a7a4a', bv=0.03, gloss=0.1, sh=0.3)
    S(cv, rect(0.24, 0.52, 0.76, 0.78), '#a49a88', bv=0.012, gloss=0.15, sh=0.35)
    cv.mul(lines([((0.24, y), (0.76, y)) for y in np.arange(0.56, 0.78, 0.04)], 0.003) * rect(0.24, 0.52, 0.76, 0.78), 0.3)
    door = union(rect(0.42, 0.62, 0.58, 0.80), ell(0.5, 0.62, 0.08, 0.06) * band(-1, 0.62))
    cv.over(rgrad(0.5, 0.74, 0.14, '#d05a28', '#2a0a06'), door)
    S(cv, rect(0.20, 0.78, 0.80, 0.82), '#b8ae9a', bv=0.006, gloss=0.2, sh=0.3)
    roman_altar(cv, 0.5, 0.92, 0.36)
    sk = '#d8a882'
    for (x, d, arm) in ((0.12, 1, False), (0.27, 1, True), (0.73, -1, False), (0.88, -1, False)):
        S(cv, spoly([(x - 0.06, 0.62), (x + 0.06, 0.62), (x + 0.09 * d + 0.02, 0.96), (x - 0.06 * d, 0.97)], 4), '#5a1e6a', bv=0.02, gloss=0.3, sh=0.4)
        b = body(cv, (x, 0.63), (x, 0.80), 0.42, d=d, arms=([(x - d * 0.05, 0.72), (x - d * 0.04, 0.80)], [(x + d * 0.08, 0.66 if arm else 0.72), (x + d * 0.12, 0.58 if arm else 0.79)]),
                 legs=([(x - d * 0.02, 0.88), (x - d * 0.03, 0.97)], [(x + d * 0.03, 0.88), (x + d * 0.04, 0.97)]), cloth='#ece6da', skin=sk, legc='#ece6da',
                 shoe='#6a3a20', sleeve=0.4, head=(x, 0.585), robe=[(x - 0.05, 0.78), (x + 0.05, 0.78), (x + 0.06, 0.90), (x - 0.06, 0.90)], robec='#e2dccf')
        S(cv, spoly([(x - 0.055, 0.63), (x + 0.04, 0.625), (x + 0.07 * d, 0.70), (x - 0.03, 0.74)], 4), '#6a2478', bv=0.012, gloss=0.3, sh=0.2)
        hd(cv, x + d * 0.002, 0.58, 0.032, sk, d=d, expr='calm', hair='short', hairc='#5a4a3a', beard='short', beardc='#6a5a4a')
        S(cv, arc(x + d * 0.002, 0.58, 0.035, 0.032, 195, 345, 0.009), '#e8c040', bv=0.003, gloss=0.7, sh=0.1, ol=0.4)
    return fin(cv, 'gold', 'gold')


@reg(splash=True)
def hz_san_clemente_mithraeum():
    cv = Canvas(81027)
    if ICON:
        cv.fill(vgrad('#5a4e44', '#2a221c', 0, 1))
        texture(cv, band(-1, 1.1), 0.45, 16, 3)
        bumps = np.clip((noise(cv.rng, 22, 2) - 0.5) * 3, 0, 1)
        cv.add('#a89480', bumps * 0.18)
        S(cv, sub(ell(0.5, 0.62, 0.62, 0.56), ell(0.5, 0.62, 0.55, 0.49)) * band(-1, 0.62), '#4a3e34', bv=0.02, gloss=0.15, sh=0.4)
        cv.add('#ffb050', rmask(0.16, 0.56, 0.6) ** 1.6 * 0.55)
        ground(cv, 0.88, '#4a3c30', tex=0.3)
        S(cv, rect(0.24, 0.84, 0.76, 0.92), '#d8d0c2', bv=0.01, gloss=0.25, sh=0.45)
        S(cv, rect(0.28, 0.40, 0.72, 0.85), '#efe9de', bv=0.016, gloss=0.3, sh=0.45)
        S(cv, rect(0.25, 0.34, 0.75, 0.41), '#f4efe6', bv=0.01, gloss=0.3, sh=0.35)
        cv.mul(rect(0.31, 0.46, 0.69, 0.80), 0.12)
        tauroctony(cv, 0.5, 0.64, 0.34, bull='#f2ece2', man='#f2ece2', cloak='#d8cfc2', cap='#d8cfc2', sh=0.3)
        cv.over('#b8302a', phrygian(0.466, 0.501, 0.044, d=-1, lappet=False) * 0.6)
        roman_lamp(cv, 0.16, 0.86, 0.06, d=1)
        return fin(cv, 'gold', 'gold')
    mithraeum_room(cv, relief=False, far='#6a5a4c', benches_lit=True)
    cv.add('#a89480', np.clip((noise(cv.rng, 30, 2) - 0.5) * 3, 0, 1) * rect(0.38, 0.30, 0.62, 0.64) * 0.25)
    S(cv, rect(0.40, 0.84, 0.60, 0.90), '#d8d0c2', bv=0.008, gloss=0.25, sh=0.45)
    S(cv, rect(0.415, 0.62, 0.585, 0.85), '#efe9de', bv=0.012, gloss=0.3, sh=0.45)
    S(cv, rect(0.405, 0.59, 0.595, 0.63), '#f4efe6', bv=0.008, gloss=0.3, sh=0.35)
    cv.mul(rect(0.425, 0.65, 0.575, 0.83), 0.12)
    tauroctony(cv, 0.5, 0.74, 0.13, bull='#f2ece2', man='#f2ece2', cloak='#d8cfc2', cap='#d8cfc2', sh=0.3)
    cv.add('#ffb050', rmask(0.5, 0.72, 0.3) ** 2 * 0.35)
    return fin(cv, 'gold', 'gold')


# ====================================================================== FB 1: Manichaeism
@reg()
def hz_tech_manichaeism():
    cv = Canvas(82001)
    K.parchment(cv, '#d8c08a')
    cx, cy, r = 0.5, 0.60, 0.28
    disc = ell(cx, cy, r)
    xs = np.linspace(cx - r - 0.05, cx + r + 0.05, 40)
    curve = [(x, cy + 0.07 * math.sin((x - cx) / r * math.pi)) for x in xs]
    darkm = poly(curve + [(cx + r + 0.05, cy + r + 0.05), (cx - r - 0.05, cy + r + 0.05)]) * disc
    S(cv, disc, rgrad(cx - 0.1, cy - 0.15, 0.4, '#ffe490', '#d8962a'), bv=0.04, gloss=0.6, sh=0.4)
    D(cv, darkm, rgrad(cx + 0.05, cy + 0.15, 0.35, '#3a3aa0', '#14124a'), bv=0.03, gloss=0.3)
    S(cv, ring(cx, cy, r, r, 0.016), '#a8741c', bv=0.006, gloss=0.6, sh=0.2)
    fx, fy = cx - 0.05, cy - r + 0.03
    fm = spoly([(fx - 0.05, fy), (fx - 0.065, fy - 0.07), (fx - 0.03, fy - 0.15), (fx + 0.005, fy - 0.24), (fx + 0.03, fy - 0.14), (fx + 0.06, fy - 0.07), (fx + 0.05, fy)], 4)
    cv.glow(fm, '#fff6d8', 0.04, 0.7)
    S(cv, fm, '#ffffff', bv=0.02, gloss=0.4, sh=0.15, ol=0.35)
    D(cv, spoly([(fx - 0.02, fy), (fx - 0.025, fy - 0.05), (fx, fy - 0.11), (fx + 0.02, fy - 0.05), (fx + 0.02, fy)], 4), '#ffe8a0', bv=0.008)
    return fin(cv, 'azure')


@reg()
def hz_rel_manichaeism():
    cv = Canvas(82002)
    field(cv, '#2a2a6e', '#05051a', 0.5, 0.35, 0.8, tex=0.08)
    K.rays(cv, 0.5, 0.42, '#fff0b0', n=14, strength=0.22, length=0.55)
    cv.glow(ell(0.5, 0.42, 0.3), '#ffd060', 0.08, 0.5)
    S(cv, ell(0.5, 0.42, 0.29), rgrad(0.42, 0.32, 0.4, '#fff0a8', '#e09a28'), bv=0.05, gloss=0.6, sh=0.3)
    wave = [(x, 0.56 + 0.025 * math.sin(x * 14) + 0.015 * math.sin(x * 31)) for x in np.linspace(XL, XR, 60)]
    cv.over(vgrad('#262478', '#08061e', 0.55, 1.0), poly(wave + [(XR, 1.1), (XL, 1.1)]))
    cv.add('#6a68d0', blur(line(wave, 0.006), 0.004) * 0.6)
    cv.add('#c8d0ff', blur(poly([(0.49, 0.70), (0.51, 0.70), (0.505, 0.84), (0.495, 0.84)]), 0.012) * 0.45)
    cv.glow(ell(0.5, 0.68, 0.03), '#ffffff', 0.07, 1.0)
    S(cv, ell(0.5, 0.68, 0.026), '#ffffff', bv=0.012, gloss=0.6, sh=0, ol=0.2)
    return fin(cv, 'gold')


@reg()
def hz_manichaean_elect():
    cv = Canvas(82007)
    skyfill(cv, '#6a9ad0', '#f2e2c0', 0.62, clouds=0.15)
    ridge(cv, [(XL, 0.62), (0.1, 0.56), (0.3, 0.60), (0.55, 0.55), (0.8, 0.59), (XR, 0.56)], '#c89a64', bv=0.015, ol=0.25)
    ground(cv, 0.66, '#d8b47c', tex=0.25)
    cv.over('#ecd6a8', poly([(0.40, 0.66), (0.52, 0.66), (0.95, 1.05), (0.05, 1.05)]) * 0.6)
    sk = '#c8946a'
    S(cv, line([(0.335, 0.22), (0.37, 0.94)], 0.012), '#7a5a34', bv=0.004, gloss=0.3, sh=0.3)
    body(cv, (0.47, 0.35), (0.46, 0.60), 0.62, d=1,
         arms=([(0.40, 0.46), (0.355, 0.52)], [(0.54, 0.45), (0.515, 0.42)]),
         legs=([(0.43, 0.76), (0.40, 0.92)], [(0.50, 0.76), (0.55, 0.92)]),
         cloth='#ece2c8', skin=sk, legc='#ece2c8', shoe='#6a4a2a', sleeve=0.9, head=(0.475, 0.29),
         robe=[(0.38, 0.56), (0.55, 0.56), (0.60, 0.93), (0.35, 0.93)], robec='#e2d6b8')
    bk = rot(rrect(0.475, 0.385, 0.555, 0.475, 0.006), -12, 0.515, 0.43)
    S(cv, bk, '#6a3a1c', bv=0.008, gloss=0.4, sh=0.3)
    D(cv, rot(rect(0.47, 0.42, 0.56, 0.435), -12, 0.515, 0.43) * bk, '#e8b840', bv=0.003)
    S(cv, ell(0.52, 0.425, 0.019), sk, bv=0.007, gloss=0.2, sh=0.1, ol=0.45)
    hd(cv, 0.478, 0.29, 0.052, sk, d=1, expr='calm', hair='short', hairc='#3a2a1c', beard='long', beardc='#4a3a2a')
    S(cv, rrect(0.43, 0.14, 0.525, 0.265, 0.02), '#f4efe2', bv=0.014, gloss=0.3, sh=0.2)
    cv.over('#f0e0c0', blur(ells([(0.40, 0.935, 0.05, 0.015), (0.57, 0.935, 0.05, 0.015), (0.30, 0.945, 0.04, 0.012)]), 0.01) * 0.6)
    return fin(cv, 'jade')


@reg()
def hz_manichaean_temple():
    cv = Canvas(82010)
    skyfill(cv, '#3a86d6', '#d6eaf6', 0.74, clouds=0.25)
    ground(cv, 0.80, '#c8aa78', tex=0.25)
    K.tree(cv, 0.10, 0.84, 0.42, 'palm')
    K.tree(cv, 0.92, 0.82, 0.34, 'palm', leaf='#4a8a3c')
    S(cv, rect(0.20, 0.48, 0.80, 0.84), '#f2ede2', bv=0.014, gloss=0.15, sh=0.4)
    S(cv, rect(0.18, 0.46, 0.82, 0.50), '#e2dccf', bv=0.008, gloss=0.15, sh=0.3)
    K.dome(cv, 0.5, 0.46, 0.15, 0.13, '#f4f0e6', finial='#e8b838', gloss=0.4)
    door = union(rect(0.44, 0.67, 0.56, 0.84), ell(0.5, 0.67, 0.06, 0.06) * band(-1, 0.67))
    S(cv, door, '#6a4426', bv=0.008, gloss=0.3, sh=0, ol=0.5)
    rayed_sun(cv, 0.5, 0.565, 0.032, n=12, L=1.8, col='#f0c030', glow=0.4, sh=0.1)
    for x in (0.29, 0.71):
        D(cv, union(rect(x - 0.025, 0.58, x + 0.025, 0.70), ell(x, 0.58, 0.025)), '#3a5a8a', bv=0.003, ol=0.4)
    return fin(cv, 'bronze')


@reg()
def hz_manichaean_monastery():
    cv = Canvas(82011)
    skyfill(cv, '#4a8ad0', '#f2dcb0', 0.6, clouds=0.1)
    ridge(cv, [(XL, 0.58), (0.1, 0.50), (0.3, 0.54), (0.6, 0.48), (0.9, 0.53), (XR, 0.50)], '#b89a7a', bv=0.012, ol=0.2)
    ground(cv, 0.60, '#d8b07a', tex=0.25)
    for (x, h) in ((0.07, 0.36), (0.15, 0.42), (0.25, 0.34), (0.76, 0.36), (0.85, 0.44), (0.94, 0.38)):
        S(cv, line([(x, 0.56), (x, 0.56 - h * 0.3)], 0.008), '#6a5034', bv=0.002, sh=0.2, ol=0.4)
        S(cv, ellp(x, 0.56 - h * 0.6, 0.032, h * 0.42), '#5a9a44', bv=0.02, gloss=0.15, sh=0.25)
    K.dome(cv, 0.2, 0.50, 0.075, 0.065, '#c89058', finial=None, gloss=0.2)
    K.dome(cv, 0.8, 0.50, 0.075, 0.065, '#c89058', finial=None, gloss=0.2)
    wallm = rect(0.05, 0.50, 0.95, 0.86)
    S(cv, wallm, '#c89058', bv=0.012, gloss=0.12, sh=0.4)
    cv.mul(lines([((0.05, y), (0.95, y)) for y in np.arange(0.53, 0.86, 0.03)], 0.003) * wallm, 0.2)
    gate = rect(0.33, 0.33, 0.67, 0.86)
    S(cv, gate, '#d4a066', bv=0.014, gloss=0.15, sh=0.45)
    S(cv, rect(0.31, 0.31, 0.69, 0.35), '#b88050', bv=0.006, sh=0.2)
    op = union(rect(0.405, 0.50, 0.595, 0.86), ell(0.5, 0.50, 0.095, 0.11) * band(-1, 0.50))
    S(cv, op, rgrad(0.5, 0.62, 0.2, '#5a3a22', '#24140a'), bv=0.012, depth=-1.0, gloss=0, sh=0, ol=0.55)
    ban = rect(0.465, 0.45, 0.535, 0.72)
    S(cv, ban, '#b8282a', bv=0.006, gloss=0.3, sh=0.4)
    cv.over('#f0c040', sub(ban, rect(0.473, 0.458, 0.527, 0.712)) * 0.95)
    S(cv, union(ell(0.5, 0.54, 0.012), poly([(0.488, 0.55), (0.512, 0.55), (0.52, 0.63), (0.48, 0.63)])), '#f4f0e4', bv=0.003, gloss=0.2, sh=0, ol=0.35)
    D(cv, line([(0.455, 0.45), (0.545, 0.45)], 0.008), '#7a4a2a', bv=0.002, ol=0.4)
    return fin(cv, 'bronze')


@reg()
def hz_bema_hall():
    cv = Canvas(82012)
    cv.fill(vgrad('#1c2c70', '#0a1034', 0, 0.86))
    rng = cv.rng
    cv.add('#e8c050', dots_on([(XL + (XR - XL) * rng.random(), 0.86 * rng.random()) for _ in range(60)], 0.005) * 0.6)
    ground(cv, 0.86, '#5a4a3a', tex=0.2)
    for x in (0.12, 0.88):
        cv.add('#ffb050', rmask(x, 0.48, 0.3) ** 2 * 0.5)
        S(cv, line([(x, 0.50), (x, 0.88)], 0.014), '#c8a040', bv=0.005, gloss=0.6, sh=0.3)
        S(cv, ell(x, 0.50, 0.045, 0.018), '#d8b048', bv=0.008, gloss=0.6, sh=0.2)
        K.flame(cv, x, 0.495, 0.1)
    S(cv, rects([(0.21, 0.19, 0.245, 0.88), (0.755, 0.19, 0.79, 0.88)]), '#d8b048', bv=0.01, gloss=0.6, sh=0.4)
    S(cv, rect(0.18, 0.10, 0.82, 0.20), '#2a4ab0', bv=0.01, gloss=0.3, sh=0.4)
    D(cv, union(rect(0.18, 0.10, 0.82, 0.115), rect(0.18, 0.185, 0.82, 0.20)), '#e8c050', bv=0.003)
    S(cv, ells([(x, 0.205, 0.03, 0.03) for x in np.arange(0.21, 0.80, 0.06)]) * band(0.2, 1), '#2440a0', bv=0.008, gloss=0.3, sh=0.3)
    cv.add('#f0d060', dots_on([(x, 0.15) for x in np.arange(0.22, 0.80, 0.06)], 0.01) * 0.9)
    for i in range(5):
        w = 0.50 - i * 0.07
        y1 = 0.88 - i * 0.06
        S(cv, rect(0.5 - w / 2, y1 - 0.06, 0.5 + w / 2, y1), '#f2ede4', bv=0.008, gloss=0.3, sh=0.4)
        D(cv, rect(0.5 - w / 2, y1 - 0.06, 0.5 + w / 2, y1 - 0.052), '#e2b23c', bv=0.002)
    S(cv, rrect(0.42, 0.35, 0.58, 0.60, 0.02), '#f6f2ea', bv=0.012, gloss=0.3, sh=0.45)
    D(cv, sub(rrect(0.42, 0.35, 0.58, 0.60, 0.02), rrect(0.435, 0.365, 0.565, 0.585, 0.015)), '#e2b23c', bv=0.003)
    S(cv, rects([(0.39, 0.50, 0.43, 0.58), (0.57, 0.50, 0.61, 0.58)]), '#f2ede4', bv=0.006, gloss=0.3, sh=0.3)
    dr = poly([(0.44, 0.58), (0.56, 0.58), (0.585, 0.88), (0.415, 0.88)])
    S(cv, dr, '#fbfaf6', bv=0.008, gloss=0.3, sh=0.3)
    D(cv, dr * union(hmask(0.425, 0.44) * (1 - hmask(0.44, 0.455)), hmask(0.545, 0.56) * (1 - hmask(0.56, 0.575))), '#e2b23c', bv=0)
    return fin(cv, 'bronze')


def mani_statue(cv, cx, base, s, stone='#93a296'):
    """The rock-cut Buddha of Light at Cao'an: seated, long hair over the shoulders, hands palms up."""
    S(cv, ell(cx, base - 0.62 * s, 0.30 * s), '#b8c4b4', bv=0.02 * s, gloss=0.2, sh=0.2, ol=0.4)
    cv.mul(lines([((cx, base - 0.62 * s), (cx + 0.32 * s * math.cos(a), base - 0.62 * s + 0.32 * s * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)],
                 max(0.002, 0.006 * s)) * ell(cx, base - 0.62 * s, 0.30 * s), 0.12)
    bm = spoly([(cx - 0.32 * s, base), (cx - 0.27 * s, base - 0.18 * s), (cx - 0.19 * s, base - 0.46 * s), (cx - 0.08 * s, base - 0.55 * s),
                (cx + 0.08 * s, base - 0.55 * s), (cx + 0.19 * s, base - 0.46 * s), (cx + 0.27 * s, base - 0.18 * s), (cx + 0.32 * s, base)], 4)
    S(cv, bm, stone, bv=0.08 * s, gloss=0.3, sh=0.35, ol=0.5)
    hair = spoly([(cx - 0.10 * s, base - 0.74 * s), (cx - 0.14 * s, base - 0.56 * s), (cx - 0.17 * s, base - 0.44 * s), (cx - 0.08 * s, base - 0.50 * s),
                  (cx + 0.08 * s, base - 0.50 * s), (cx + 0.17 * s, base - 0.44 * s), (cx + 0.14 * s, base - 0.56 * s), (cx + 0.10 * s, base - 0.74 * s)], 4)
    S(cv, hair, darken(stone, 0.3), bv=0.04 * s, gloss=0.2, sh=0.2, ol=0.5)
    S(cv, ell(cx, base - 0.64 * s, 0.085 * s, 0.10 * s), lighten(stone, 0.15), bv=0.05 * s, gloss=0.3, sh=0.2, ol=0.5)
    S(cv, ell(cx, base - 0.72 * s, 0.09 * s, 0.05 * s) * band(-1, base - 0.71 * s), darken(stone, 0.3), bv=0.02 * s, gloss=0.2, sh=0, ol=0.45)
    S(cv, ell(cx, base - 0.2 * s, 0.13 * s, 0.05 * s), lighten(stone, 0.12), bv=0.03 * s, gloss=0.3, sh=0.2, ol=0.45)
    cv.mul(lines([((cx - 0.2 * s + 0.1 * s * k, base - 0.42 * s), (cx - 0.26 * s + 0.13 * s * k, base - 0.02 * s)) for k in range(5)], max(0.002, 0.008 * s)) * bm, 0.15)


@reg(splash=True)
def hz_caoan_temple():
    cv = Canvas(82013)
    skyfill(cv, '#4a8ad0', '#eef2ee', 0.45, clouds=0.25)
    if WIDE:
        ridge(cv, [(XL, 0.52), (0.0, 0.50), (1.0, 0.49), (XR, 0.51)], '#88aa78', bv=0.006, ol=0.15)
        cv.mul(lines([((XL, y), (XR, y + 0.01)) for y in np.arange(0.52, 0.62, 0.02)], 0.003) * band(0.5, 0.64), 0.15)
    slope = ridge(cv, [(XL, 0.56), (0.0, 0.48), (0.3, 0.36), (0.6, 0.31), (0.9, 0.35), (XR, 0.42)], '#5a9450', bv=0.02, ol=0.3)
    texture(cv, slope, 0.3, 16)
    K.tree(cv, 0.11, 0.66, 0.30, 'round', leaf='#3a7a3a')
    K.tree(cv, 0.90, 0.64, 0.32, 'round', leaf='#3e7e3a')
    if WIDE:
        for (x, s) in ((-0.12, 0.34), (1.10, 0.30), (-0.2, 0.26)):
            K.tree(cv, x, 0.70, s, 'pine', leaf='#2e6a3a')
    wallm = rect(0.24, 0.50, 0.76, 0.84)
    S(cv, wallm, '#a8a8a2', bv=0.012, gloss=0.15, sh=0.45)
    cv.mul(lines([((0.24, y), (0.76, y)) for y in np.arange(0.54, 0.84, 0.045)], 0.004) * wallm, 0.3)
    roof = poly([(0.12, 0.53), (0.20, 0.475), (0.30, 0.38), (0.70, 0.38), (0.80, 0.475), (0.88, 0.53), (0.80, 0.505), (0.20, 0.505)])
    S(cv, roof, '#a8402e', bv=0.014, gloss=0.3, sh=0.45)
    cv.mul(lines([((x, 0.385), (x + (x - 0.5) * 0.25, 0.50)) for x in np.arange(0.31, 0.70, 0.03)], 0.004) * roof, 0.3)
    S(cv, union(line([(0.29, 0.38), (0.71, 0.38)], 0.018), line([(0.26, 0.37), (0.29, 0.38)], 0.012), line([(0.71, 0.38), (0.74, 0.37)], 0.012)), '#6a2a20', bv=0.005, gloss=0.3, sh=0.2)
    op = rect(0.385, 0.56, 0.615, 0.84)
    cv.over(rgrad(0.5, 0.66, 0.22, '#6a5a44', '#1e1a16'), op)
    cv.add('#ffc070', rmask(0.5, 0.70, 0.2) ** 2 * op * 0.35)
    mani_statue(cv, 0.5, 0.83, 0.27)
    S(cv, sub(rect(0.375, 0.55, 0.625, 0.84), op), '#7a7a74', bv=0.006, gloss=0.2, sh=0.2)
    S(cv, rect(0.20, 0.84, 0.80, 0.88), '#b8b8b0', bv=0.006, gloss=0.2, sh=0.4)
    S(cv, rect(0.26, 0.88, 0.74, 0.92), '#c4c4bc', bv=0.006, gloss=0.2, sh=0.4)
    if WIDE:
        S(cv, union(ell(-0.02, 0.94, 0.06, 0.025), rect(-0.06, 0.87, 0.02, 0.94)), '#6a5a3a', bv=0.01, gloss=0.4, sh=0.4)
        cv.over('#f0ece4', blur(sline([(-0.02, 0.86), (0.0, 0.76), (-0.04, 0.64), (0.0, 0.52), (0.04, 0.42)], 0.012), 0.01) * 0.6)
    return fin(cv, 'gold', 'gold')


@reg()
def hz_manichaean_scriptorium():
    cv = Canvas(82014)
    K.interior(cv, '#2a1a10', '#6a4628', 0.5, 0.5)
    S(cv, rect(0.18, 0.09, 0.82, 0.91), '#efe4c8', bv=0.012, gloss=0.15, sh=0.5)
    cv.mul(rect(0.18, 0.09, 0.82, 0.91) * np.clip((noise(cv.rng, 20, 2) - 0.5) * 2, 0, 1), 0.12)
    D(cv, sub(rect(0.23, 0.14, 0.77, 0.86), rect(0.245, 0.155, 0.755, 0.845)), '#d8a830', bv=0.002, gloss=0.6)
    fl = []
    for t in np.linspace(0, 1, 9):
        fl += [(0.23 + 0.54 * t, 0.14), (0.23 + 0.54 * t, 0.86)]
    for t in np.linspace(0.12, 0.88, 8):
        fl += [(0.23, 0.14 + 0.72 * t), (0.77, 0.14 + 0.72 * t)]
    S(cv, dots_on(fl, 0.02), '#c8302a', bv=0.006, gloss=0.4, sh=0.2, ol=0.4)
    cv.over('#f2c040', dots_on(fl, 0.007) * 0.95)
    cv.over('#2a1a14', lines(strokes(0.28, 0.72, 0.21, 6, 0.25, rows=4, dy=0.045) + strokes(0.28, 0.72, 0.68, 6, 0.25, rows=4, dy=0.045), 0.009) * 0.85)
    pan = rect(0.30, 0.38, 0.70, 0.635)
    S(cv, pan, '#2a4aa8', bv=0.006, gloss=0.3, sh=0.25)
    D(cv, sub(rect(0.295, 0.375, 0.705, 0.64), rect(0.31, 0.39, 0.69, 0.625)), '#e8b838', bv=0.002, gloss=0.6)
    for x in (0.37, 0.45, 0.53, 0.61):
        S(cv, union(poly([(x - 0.032, 0.615), (x + 0.032, 0.615), (x + 0.018, 0.47), (x - 0.018, 0.47)]), ell(x, 0.455, 0.018), rrect(x - 0.016, 0.40, x + 0.016, 0.45, 0.006)),
          '#f6f2ea', bv=0.006, gloss=0.25, sh=0.2, ol=0.45)
    S(cv, union(ell(0.66, 0.56, 0.012), ell(0.645, 0.585, 0.01), ell(0.672, 0.588, 0.01)), '#d8302a', bv=0.003, gloss=0.4, sh=0.1, ol=0.3)
    return fin(cv, 'bronze')


def cosmos_book(cv, cx, cy, s, cover='#7a2a1c'):
    """Open book seen from the front; the double page shows the realm of Light above, the realm of Darkness below,
    and small ships of light between them."""
    cv.shape(poly([(cx - s * 0.53, cy - s * 0.27), (cx, cy - s * 0.21), (cx + s * 0.53, cy - s * 0.27), (cx + s * 0.53, cy + s * 0.31), (cx, cy + s * 0.37),
                   (cx - s * 0.53, cy + s * 0.31)]), cover, bevel=0.014, gloss=0.3, shadow=0.45, outline=0.5)
    pg = union(*[poly([(cx, cy - s * 0.2), (cx + sg * s * 0.48, cy - s * 0.27), (cx + sg * s * 0.48, cy + s * 0.26), (cx, cy + s * 0.32)]) for sg in (-1, 1)])
    S(cv, pg, '#f2e6c8', bv=0.012, gloss=0.15, sh=0.2, depth=0.8)
    light = pg * band(-1, cy - s * 0.02)
    cv.over(vgrad('#fff2b0', '#e0a030', cy - s * 0.27, cy - s * 0.02), light * 0.95)
    cv.add('#fffbe0', light * rmask(cx, cy - s * 0.22, s * 0.35) * 0.5)
    wv = [(x, cy + s * 0.10 + s * 0.02 * math.sin((x - cx) / s * 30)) for x in np.linspace(cx - s * 0.5, cx + s * 0.5, 40)]
    dark = pg * poly(wv + [(cx + s * 0.5, cy + s * 0.4), (cx - s * 0.5, cy + s * 0.4)])
    cv.over(vgrad('#2a2a8a', '#0c0a30', cy + s * 0.08, cy + s * 0.33), dark * 0.97)
    cv.over('#c8402a', pg * band(cy - s * 0.02, cy + s * 0.003) * 0.7)
    for (u, v) in ((-0.36, 0.045), (-0.18, 0.06), (0.14, 0.05), (0.32, 0.04)):
        bx, by = cx + u * s, cy + v * s
        boat = union(ell(bx, by, s * 0.05, s * 0.02) * band(by, 2), line([(bx, by), (bx, by - s * 0.05)], max(0.003, s * 0.006)))
        cv.glow(boat, '#fff0c0', s * 0.03, 0.6)
        cv.over('#fffbea', boat)
    cv.over('#f8f4ff', dots_on([(cx + u * s, cy + s * 0.2 + v * s) for (u, v) in ((-0.3, 0.0), (-0.1, 0.03), (0.2, -0.01), (0.36, 0.02))], s * 0.012) * dark)
    cv.mul(rect(cx - 0.006, cy - s * 0.2, cx + 0.006, cy + s * 0.33), 0.45)


@reg(splash=True)
def hz_arzhang():
    cv = Canvas(82015)
    if ICON:
        K.interior(cv, '#22140c', '#5a3a22', 0.5, 0.5)
        cosmos_book(cv, 0.5, 0.53, 0.76, cover='#8a2a1c')
        return fin(cv, 'silver', 'silver')
    cv.fill(vgrad('#3a2416', '#140a06', 0, 1))
    texture(cv, band(-1, 1.1), 0.2, 8)
    for x in (-0.05, 0.22, 0.78, 1.05):
        S(cv, rect(x - 0.045, 0.0, x + 0.045, 0.86), '#6a4a30', bv=0.02, gloss=0.2, sh=0.4)
        D(cv, rect(x - 0.055, 0.0, x + 0.055, 0.05), '#8a6a44', bv=0.006)
    ground(cv, 0.86, '#4a3020', tex=0.25)
    for x in (0.08, 0.92):
        cv.add('#ffb050', rmask(x, 0.40, 0.35) ** 2 * 0.6)
        S(cv, line([(x, 0.42), (x, 0.90)], 0.012), '#c8a040', bv=0.004, gloss=0.6, sh=0.3)
        S(cv, ell(x, 0.42, 0.04, 0.015), '#d8b048', bv=0.006, gloss=0.6, sh=0.2)
        K.flame(cv, x, 0.415, 0.08)
    cv.add('#ffc070', rmask(0.5, 0.45, 0.45) ** 2 * 0.35)
    S(cv, union(line([(0.36, 0.95), (0.62, 0.66)], 0.02), line([(0.64, 0.95), (0.38, 0.66)], 0.02)), '#5a3420', bv=0.006, gloss=0.3, sh=0.4)
    S(cv, rect(0.30, 0.64, 0.70, 0.68), '#6a4028', bv=0.006, gloss=0.3, sh=0.4)
    cosmos_book(cv, 0.5, 0.48, 0.62)
    return fin(cv, 'silver', 'silver')


# ====================================================================== FB 2: Spiritism
def walker(cv, x, base, s, cloth, d=1, sk='#d8a882', legc='#2a2a34', hair='#3a2a1c'):
    b = body(cv, (x, base - 0.74 * s), (x, base - 0.42 * s), s, d=d,
             arms=([(x - d * 0.05 * s, base - 0.58 * s), (x - d * 0.04 * s, base - 0.45 * s)], [(x + d * 0.06 * s, base - 0.58 * s), (x + d * 0.07 * s, base - 0.45 * s)]),
             legs=([(x - d * 0.04 * s, base - 0.2 * s), (x - d * 0.07 * s, base)], [(x + d * 0.04 * s, base - 0.2 * s), (x + d * 0.08 * s, base)]),
             cloth=cloth, skin=sk, legc=legc, shoe='#2a2018', sleeve=0.8, head=(x, base - 0.84 * s))
    S(cv, ell(x, base - 0.86 * s, 0.075 * s), sk, bv=0.03 * s, gloss=0.25, sh=0.15, ol=0.5)
    S(cv, ell(x - d * 0.01 * s, base - 0.9 * s, 0.078 * s, 0.05 * s) * band(-1, base - 0.875 * s), hair, bv=0.02 * s, gloss=0.3, sh=0, ol=0.45)
    return b


def book_emblem(cv, cx, cy, s, col='#f0c040'):
    m = union(poly([(cx, cy - s * 0.25), (cx - s * 0.5, cy - s * 0.42), (cx - s * 0.5, cy + s * 0.3), (cx, cy + s * 0.45)]),
              poly([(cx, cy - s * 0.25), (cx + s * 0.5, cy - s * 0.42), (cx + s * 0.5, cy + s * 0.3), (cx, cy + s * 0.45)]))
    S(cv, sub(m, line([(cx, cy - s * 0.3), (cx, cy + s * 0.5)], s * 0.08)), col, bv=s * 0.08, gloss=0.6, sh=0.2, ol=0.4, ow=0.004)


@reg()
def hz_tech_spiritism():
    cv = Canvas(82003)
    field(cv, '#24408a', '#0a1236', 0.5, 0.45, 0.8, tex=0.08)
    sparkles(cv, 14, 0.08, 0.08, 0.92, 0.5, '#dfe8ff', 0.002, 0.004, 0.7, 0.3)
    S(cv, poly([(0.08, 0.60), (0.50, 0.64), (0.92, 0.60), (0.95, 0.86), (0.50, 0.91), (0.05, 0.86)]), '#5a2a2a', bv=0.015, gloss=0.3, sh=0.45)
    for sg in (-1, 1):
        pg = spoly([(0.5, 0.635), (0.5 + sg * 0.2, 0.57), (0.5 + sg * 0.41, 0.575), (0.5 + sg * 0.43, 0.83), (0.5 + sg * 0.2, 0.83), (0.5, 0.87)], 3)
        S(cv, pg, '#f4ecd6', bv=0.02, gloss=0.15, sh=0.2, depth=0.8)
        cv.mul(lines([((0.5 + sg * 0.08, 0.66 + 0.04 * k), (0.5 + sg * 0.37, 0.61 + 0.045 * k)) for k in range(5)], 0.006) * pg, 0.35)
    cv.mul(blur(line([(0.5, 0.63), (0.5, 0.88)], 0.02), 0.01), 0.35)
    cv.add('#cfe0ff', blur(poly([(0.47, 0.32), (0.53, 0.32), (0.70, 0.70), (0.30, 0.70)]), 0.03) * 0.25)
    cv.glow(ell(0.5, 0.30, 0.06), '#ffffff', 0.08, 0.9)
    S(cv, star(0.5, 0.30, 0.11, 5, 0.45), '#ffffff', bv=0.015, gloss=0.5, sh=0.1, ol=0.3)
    return fin(cv, 'azure')


@reg()
def hz_rel_spiritism():
    cv = Canvas(82004)
    field(cv, '#1c3270', '#060c26', tex=0.08)
    K.token(cv, '#1e3a86', 'gold', 0.40)
    lm = spoly([(0.43, 0.56), (0.41, 0.46), (0.45, 0.36), (0.50, 0.21), (0.55, 0.36), (0.59, 0.46), (0.57, 0.56)], 4)
    cv.glow(lm, '#e8f0ff', 0.05, 0.8)
    cv.over('#ffffff', blur(lm, 0.01) * 0.85)
    X.book(cv, 0.5, 0.66, 0.56, cover='#2a2a6a', pages='#f4ecd6')
    cv.glow(ell(0.5, 0.55, 0.08, 0.03), '#ffffff', 0.03, 0.6)
    return fin(cv, 'gold')


@reg()
def hz_spiritist_medium():
    cv = Canvas(82008)
    cv.fill(vgrad('#3e3c2c', '#1e1c14', 0, 0.7))
    cv.mul(lines([((x, 0.0), (x, 0.66)) for x in np.arange(-0.3, 1.3, 0.06)], 0.012), 0.18)
    S(cv, rect(XL, 0.62, XR, 0.66), '#5a3a22', bv=0.004, sh=0.2)
    cv.over(vgrad('#4a2c18', '#2a180c', 0.66, 1.0), band(0.66, 1.1))
    cv.add('#ffc070', rmask(0.16, 0.36, 0.5) ** 2 * 0.5)
    S(cv, rect(0.06, 0.42, 0.26, 0.445), '#5a3a22', bv=0.004, sh=0.3)
    S(cv, union(ell(0.16, 0.40, 0.035, 0.022), rect(0.15, 0.30, 0.17, 0.39)), '#c8a040', bv=0.006, gloss=0.6, sh=0.2)
    cv.glow(ell(0.16, 0.28, 0.02), '#ffd080', 0.05, 0.8)
    S(cv, ell(0.16, 0.28, 0.022, 0.035), '#fff2c0', bv=0.01, gloss=0.4, sh=0, ol=0.3)
    sk = '#e0b896'
    body(cv, (0.47, 0.40), (0.47, 0.66), 0.62, d=1, arms=([(0.40, 0.55), (0.47, 0.645)], [(0.56, 0.55), (0.61, 0.645)]),
         cloth='#1e1e26', skin=sk, sleeve=0.9, head=(0.47, 0.335))
    D(cv, poly([(0.45, 0.40), (0.49, 0.40), (0.475, 0.47)]), '#f4f0e8', bv=0.003)
    D(cv, poly([(0.46, 0.405), (0.48, 0.405), (0.47, 0.425)]), '#1a1a1a', bv=0.002)
    hd(cv, 0.47, 0.335, 0.052, sk, d=1, expr='serene', hair='short', hairc='#3a2a1c', beard='short', beardc='#3a2a1c')
    S(cv, ell(0.55, 0.72, 0.32, 0.07), '#5a3418', bv=0.02, gloss=0.4, sh=0.45)
    S(cv, poly([(0.53, 0.77), (0.57, 0.77), (0.58, 0.94), (0.52, 0.94)]), '#4a2a14', bv=0.008, sh=0.3)
    S(cv, ell(0.55, 0.95, 0.12, 0.025), '#4a2a14', bv=0.006, sh=0.3)
    paper = poly([(0.52, 0.67), (0.69, 0.665), (0.71, 0.715), (0.53, 0.725)])
    S(cv, paper, '#f4ecd8', bv=0.004, gloss=0.2, sh=0.25)
    cv.mul(lines(strokes(0.55, 0.68, 0.685, 3, 0.25, rows=3, dy=0.012), 0.003) * paper, 0.4)
    S(cv, ell(0.47, 0.665, 0.022), sk, bv=0.008, gloss=0.2, sh=0.15, ol=0.45)
    S(cv, line([(0.615, 0.70), (0.645, 0.635)], 0.006), '#2a2a2a', bv=0.002, sh=0.1, ol=0.3)
    S(cv, ell(0.61, 0.69, 0.02), sk, bv=0.008, gloss=0.2, sh=0.15, ol=0.45)
    cv.add('#e8f0ff', blur(ell(0.62, 0.60, 0.07, 0.05), 0.03) * 0.55)
    return fin(cv, 'jade')


@reg()
def hz_spiritist_center():
    cv = Canvas(82016)
    skyfill(cv, '#2a3a7a', '#e8a070', 0.72, clouds=0.2, cl='#ffd0b0')
    ground(cv, 0.84, '#8a8070', tex=0.2)
    K.tree(cv, 0.08, 0.84, 0.36, 'round', leaf='#2e5a34')
    K.tree(cv, 0.93, 0.84, 0.30, 'round', leaf='#335e38')
    S(cv, rect(0.16, 0.50, 0.84, 0.84), '#f2eee6', bv=0.012, gloss=0.15, sh=0.4)
    S(cv, poly([(0.12, 0.51), (0.26, 0.36), (0.74, 0.36), (0.88, 0.51)]), '#b4553a', bv=0.014, gloss=0.25, sh=0.4)
    for x in (0.24, 0.76):
        wnd = rect(x - 0.04, 0.62, x + 0.04, 0.74)
        cv.glow(wnd, '#ffd080', 0.03, 0.5)
        D(cv, wnd, '#ffd870', bv=0.004, gloss=0.5)
        D(cv, line([(x, 0.62), (x, 0.74)], 0.004), '#8a6a3a', bv=0)
        D(cv, union(rect(x - 0.072, 0.615, x - 0.042, 0.745), rect(x + 0.042, 0.615, x + 0.072, 0.745)), '#2a5aa8', bv=0.004, ol=0.4)
    door = rect(0.455, 0.68, 0.545, 0.84)
    cv.glow(door, '#ffc060', 0.04, 0.5)
    D(cv, door, '#ffcc66', bv=0.004, gloss=0.4)
    S(cv, poly([(0.35, 0.60), (0.65, 0.60), (0.69, 0.665), (0.31, 0.665)]), '#a84e36', bv=0.008, gloss=0.2, sh=0.4)
    S(cv, rects([(0.335, 0.665, 0.35, 0.84), (0.65, 0.665, 0.665, 0.84)]), '#ece6da', bv=0.004, sh=0.3)
    S(cv, rect(0.40, 0.52, 0.60, 0.58), '#f8f6ee', bv=0.004, gloss=0.2, sh=0.3)
    D(cv, sub(rect(0.40, 0.52, 0.60, 0.58), rect(0.41, 0.53, 0.59, 0.57)), '#2a58a8', bv=0)
    for (x, c, s) in ((0.43, '#8a3a3a', 0.22), (0.57, '#3a6a4a', 0.21), (0.50, '#4a5a8a', 0.18)):
        walker(cv, x, 0.86 if s > 0.2 else 0.84, s, c)
    return fin(cv, 'steel')


@reg()
def hz_spiritist_study_society():
    cv = Canvas(82017)
    cv.fill(vgrad('#3a2416', '#1a0e08', 0, 0.62))
    cv.mul(lines([((x, 0.30), (x, 0.62)) for x in np.arange(-0.3, 1.3, 0.12)], 0.006), 0.25)
    S(cv, rect(XL, 0.29, XR, 0.31), '#5a3a22', bv=0.004, sh=0.2)
    ground(cv, 0.62, '#4a2c18', tex=0.2)
    cv.add('#ffd890', rmask(0.5, 0.62, 0.55) ** 2 * 0.45)
    S(cv, line([(0.5, -0.05), (0.5, 0.16)], 0.01), '#7a6a50', bv=0.003, gloss=0.5, sh=0.2)
    cv.glow(ell(0.5, 0.20, 0.05), '#ffe090', 0.08, 0.9)
    S(cv, ell(0.5, 0.20, 0.045), '#fff2c0', bv=0.02, gloss=0.6, sh=0.1, ol=0.4)
    S(cv, poly([(0.465, 0.16), (0.535, 0.16), (0.52, 0.17), (0.48, 0.17)]), '#b89a50', bv=0.003, sh=0)
    for side in (-1, 1):
        for k, (x, y, h) in enumerate(((0.5 + side * 0.27, 0.50, 0.12), (0.5 + side * 0.33, 0.62, 0.15), (0.5 + side * 0.41, 0.77, 0.19))):
            S(cv, union(rect(x - 0.012, y - h, x + 0.012, y + 0.08), rect(x - 0.035, y - h, x + 0.035, y - h + 0.03)), '#5a3018', bv=0.006, gloss=0.3, sh=0.35)
    top = poly([(0.32, 0.52), (0.68, 0.52), (0.86, 0.86), (0.14, 0.86)])
    S(cv, top, vgrad('#7a4422', '#5a2e14', 0.52, 0.86), bv=0.01, gloss=0.5, sh=0.45)
    S(cv, poly([(0.14, 0.86), (0.86, 0.86), (0.86, 0.90), (0.14, 0.90)]), '#3a1e0e', bv=0.004, sh=0.3)
    for (cx, cy, s) in ((0.48, 0.74, 0.30), (0.42, 0.59, 0.18)):
        for sg in (-1, 1):
            pg = poly([(cx, cy - s * 0.12), (cx + sg * s * 0.48, cy - s * 0.15), (cx + sg * s * 0.5, cy + s * 0.12), (cx, cy + s * 0.15)])
            S(cv, pg, '#f2e8d0', bv=0.006, gloss=0.2, sh=0.3)
            cv.mul(lines([((cx + sg * s * 0.08, cy - s * 0.06 + k * s * 0.06), (cx + sg * s * 0.42, cy - s * 0.08 + k * s * 0.06)) for k in range(3)], 0.004) * pg, 0.4)
    S(cv, rot(rect(0.58, 0.58, 0.68, 0.66), -8, 0.63, 0.62), '#2a3a5a', bv=0.006, gloss=0.4, sh=0.3)
    S(cv, union(ell(0.68, 0.80, 0.03, 0.02), rect(0.655, 0.765, 0.705, 0.80)), '#1a1a22', bv=0.006, gloss=0.6, sh=0.35)
    S(cv, line([(0.68, 0.77), (0.74, 0.66)], 0.006), '#f4f0e6', bv=0.002, sh=0.2, ol=0.35)
    S(cv, poly([(0.74, 0.66), (0.765, 0.62), (0.75, 0.68)]), '#f4f0e6', bv=0.002, sh=0.1, ol=0.35)
    return fin(cv, 'steel')


@reg()
def hz_spiritist_federation_house():
    cv = Canvas(82018)
    skyfill(cv, '#3a7ad0', '#d8e8f4', 0.7, clouds=0.3)
    ground(cv, 0.86, '#9a9488', tex=0.2)
    K.tree(cv, 0.05, 0.88, 0.32, 'round', leaf='#3a7a3a')
    K.tree(cv, 0.95, 0.88, 0.28, 'round', leaf='#3e7e3c')
    S(cv, rect(0.10, 0.28, 0.90, 0.80), '#f0ece2', bv=0.014, gloss=0.15, sh=0.4)
    S(cv, rects([(0.08, 0.255, 0.92, 0.29), (0.09, 0.45, 0.91, 0.465), (0.09, 0.625, 0.91, 0.64)]), '#e0dacc', bv=0.005, gloss=0.2, sh=0.25)
    wins = []
    for (y0, y1) in ((0.33, 0.42), (0.50, 0.59), (0.67, 0.77)):
        wins += [(x - 0.026, y0, x + 0.026, y1) for x in (0.16, 0.25, 0.34, 0.66, 0.75, 0.84)]
    D(cv, rects(wins), '#2a4a7a', bv=0.004, gloss=0.5, ol=0.4)
    S(cv, rect(0.42, 0.31, 0.58, 0.47), '#2a4ab0', bv=0.006, gloss=0.3, sh=0.35)
    D(cv, sub(rect(0.42, 0.31, 0.58, 0.47), rect(0.43, 0.32, 0.57, 0.46)), '#e8c050', bv=0)
    book_emblem(cv, 0.5, 0.39, 0.10)
    D(cv, rect(0.46, 0.66, 0.54, 0.80), '#3a2a20', bv=0.004)
    S(cv, poly([(0.34, 0.53), (0.5, 0.48), (0.66, 0.53)]), '#f6f2ea', bv=0.008, gloss=0.2, sh=0.3)
    K.columns(cv, 0.34, 0.66, 0.53, 0.80, n=4, col='#f8f4ec')
    for (a, b_, y0, y1) in ((0.30, 0.70, 0.80, 0.825), (0.26, 0.74, 0.825, 0.85), (0.22, 0.78, 0.85, 0.875)):
        S(cv, rect(a, y0, b_, y1), '#e2ddd2', bv=0.004, gloss=0.2, sh=0.25)
    return fin(cv, 'steel')


def dolmen(cv, cx, base, s, granite='#8c8c8a'):
    """The tomb of Allan Kardec: two rough granite uprights, a back slab, a capstone, and the bronze bust beneath it."""
    S(cv, rect(cx - 0.27 * s, base - 0.62 * s, cx + 0.27 * s, base), darken(granite, 0.25), bv=0.02 * s, gloss=0.1, sh=0.3)
    for sg in (-1, 1):
        up = poly([(cx + sg * 0.42 * s, base), (cx + sg * 0.45 * s, base - 0.62 * s), (cx + sg * 0.26 * s, base - 0.64 * s), (cx + sg * 0.24 * s, base)])
        S(cv, up, granite, bv=0.04 * s, gloss=0.2, sh=0.45)
        texture(cv, up, 0.3, mw(40, 70))
    S(cv, rect(cx - 0.085 * s, base - 0.30 * s, cx + 0.085 * s, base), '#a8a69e', bv=0.02 * s, gloss=0.2, sh=0.35)
    br = '#7a6a3e'
    S(cv, ell(cx, base - 0.35 * s, 0.15 * s, 0.07 * s), br, bv=0.04 * s, gloss=0.6, sh=0.3)
    S(cv, ell(cx, base - 0.47 * s, 0.062 * s, 0.078 * s), lighten(br, 0.08), bv=0.03 * s, gloss=0.6, sh=0.2)
    S(cv, ell(cx, base - 0.415 * s, 0.045 * s, 0.035 * s), darken(br, 0.1), bv=0.015 * s, gloss=0.5, sh=0.1)
    cv.over('#5a8a6a', np.clip((noise(cv.rng, 80, 1) - 0.6) * 3, 0, 1) * union(ell(cx, base - 0.35 * s, 0.15 * s, 0.07 * s), ell(cx, base - 0.47 * s, 0.062 * s, 0.078 * s)) * 0.4)
    cap = poly([(cx - 0.53 * s, base - 0.61 * s), (cx + 0.54 * s, base - 0.63 * s), (cx + 0.49 * s, base - 0.81 * s), (cx - 0.50 * s, base - 0.79 * s)])
    S(cv, cap, lighten(granite, 0.05), bv=0.04 * s, gloss=0.2, sh=0.5)
    texture(cv, cap, 0.3, mw(40, 70))
    cv.over('#4a4a48', lines(strokes(cx - 0.36 * s, cx + 0.36 * s, base - 0.73 * s, 7, 0.3, rows=2, dy=0.06 * s), max(0.004, 0.012 * s)) * cap * 0.7)


def flowers(cv, x0, x1, y0, y1, n, size=0.018):
    rng = cv.rng
    cols = ['#d82a3a', '#f0c030', '#f4f0f0', '#e870a8', '#f08a2a', '#a83ad8']
    es = {c: [] for c in cols}
    for i in range(n):
        x, y = x0 + (x1 - x0) * rng.random(), y0 + (y1 - y0) * rng.random() ** 0.7
        es[cols[i % len(cols)]].append((x, y, size * (0.7 + 0.6 * rng.random()), size * (0.6 + 0.5 * rng.random())))
    S(cv, ells([(x0 + (x1 - x0) * rng.random(), y0 + (y1 - y0) * rng.random(), size * 1.6, size) for _ in range(n // 3)]), '#3a7a3a', bv=0.004, gloss=0.2, sh=0.3, ol=0.4)
    for c, lst in es.items():
        if lst:
            S(cv, ells(lst), c, bv=size * 0.4, gloss=0.4, sh=0.2, ol=0.35, ow=0.004)


@reg(splash=True)
def hz_tomb_of_allan_kardec():
    cv = Canvas(82019)
    skyfill(cv, '#9aa4ae', '#dcdcd6', 0.6, clouds=0.4, cl='#f0f0ec')
    for (x, b_, s, c) in ((0.06, 0.62, 0.42, '#b8902a'), (0.92, 0.60, 0.40, '#9a7a2a'), (0.5, 0.40, 0.3, '#7a8a3a')) + (((-0.15, 0.66, 0.4, '#c89a30'), (1.16, 0.64, 0.42, '#a8822a')) if WIDE else ()):
        K.tree(cv, x, b_, s, 'round', leaf=c, trunk='#4a3a2a')
    for (x, w, h) in ((0.12, 0.10, 0.20), (0.86, 0.09, 0.24)) + (((-0.05, 0.12, 0.26), (1.06, 0.1, 0.2)) if WIDE else ()):
        S(cv, rect(x - w / 2, 0.70 - h, x + w / 2, 0.70), '#9a9890', bv=0.01, gloss=0.15, sh=0.35)
        S(cv, poly([(x - w * 0.6, 0.70 - h), (x, 0.70 - h - w * 0.5), (x + w * 0.6, 0.70 - h)]), '#8a8880', bv=0.008, sh=0.3)
    ground(cv, 0.72, '#8a8070', tex=0.25)
    cv.mul(lines([((XL, y), (XR, y)) for y in np.arange(0.74, 1.0, 0.04)], 0.003) * band(0.72, 1.1), 0.15)
    dolmen(cv, 0.5, 0.86, 0.70)
    flowers(cv, 0.20, 0.80, 0.78, 0.93, mw(70, 160), mw(0.02, 0.014))
    if WIDE:
        rng = cv.rng
        lv = [(XL + (XR - XL) * rng.random(), 0.74 + 0.26 * rng.random(), 0.008, 0.005) for _ in range(90)]
        S(cv, ells(lv), '#d8a030', bv=0.002, gloss=0.4, sh=0.2, ol=0.3)
    return fin(cv, 'gold', 'gold')


@reg()
def hz_spiritist_hospital():
    cv = Canvas(82020)
    skyfill(cv, '#4a8ad8', '#dceefa', 0.66, clouds=0.3)
    ground(cv, 0.78, '#6a9a4a', tex=0.25)
    for (x, b_, s) in ((0.08, 0.72, 0.36), (0.92, 0.72, 0.34), (0.30, 0.56, 0.22), (0.72, 0.55, 0.2)):
        K.tree(cv, x, b_, s, 'round', leaf='#3a7a3a')
    S(cv, rect(0.12, 0.56, 0.88, 0.82), '#f4f2ec', bv=0.012, gloss=0.15, sh=0.4)
    S(cv, rect(0.10, 0.54, 0.90, 0.57), '#c8c2b4', bv=0.004, gloss=0.2, sh=0.3)
    S(cv, rect(0.36, 0.50, 0.64, 0.82), '#f8f6f0', bv=0.012, gloss=0.15, sh=0.4)
    S(cv, poly([(0.33, 0.51), (0.5, 0.38), (0.67, 0.51)]), '#f8f6f0', bv=0.01, gloss=0.15, sh=0.35)
    S(cv, union(line([(0.33, 0.515), (0.5, 0.375)], 0.016), line([(0.5, 0.375), (0.67, 0.515)], 0.016)), '#9a4a34', bv=0.004, gloss=0.3, sh=0.3)
    S(cv, union(rect(0.485, 0.405, 0.515, 0.495), rect(0.455, 0.435, 0.545, 0.465)), '#2a9a4a', bv=0.006, gloss=0.4, sh=0.2)
    book_emblem(cv, 0.5, 0.565, 0.07, col='#2a58a8')
    wins = [(x - 0.025, 0.63, x + 0.025, 0.72) for x in (0.17, 0.25, 0.75, 0.83)] + [(0.40, 0.63, 0.44, 0.72), (0.56, 0.63, 0.60, 0.72)]
    D(cv, rects(wins), '#5a8ac0', bv=0.003, gloss=0.6, ol=0.4)
    D(cv, rect(0.47, 0.70, 0.53, 0.82), '#4a6a8a', bv=0.003, ol=0.4)
    S(cv, ells([(x, 0.83, 0.05, 0.03) for x in (0.18, 0.30, 0.70, 0.82)]), '#4a8a3a', bv=0.01, gloss=0.2, sh=0.3)
    return fin(cv, 'steel')


def hand_press(cv, x0, x1, base, top, iron='#2c2c32'):
    w = x1 - x0
    S(cv, union(rect(x0 + w * 0.08, top, x0 + w * 0.2, base), rect(x1 - w * 0.2, top, x1 - w * 0.08, base)), iron, bv=0.012, gloss=0.6, sh=0.4)
    S(cv, rrect(x0, top - 0.02, x1, top + 0.08, 0.02), iron, bv=0.014, gloss=0.6, sh=0.4)
    S(cv, rect(x0 + w * 0.36, top + 0.08, x0 + w * 0.64, top + 0.24), '#3a3a42', bv=0.01, gloss=0.6, sh=0.3)
    S(cv, rect(x0 + w * 0.2, top + 0.24, x1 - w * 0.2, top + 0.29), '#4a4a52', bv=0.008, gloss=0.6, sh=0.3)
    S(cv, rect(x0 - w * 0.12, base - 0.24, x1 + w * 0.05, base - 0.19), '#3a3a40', bv=0.008, gloss=0.5, sh=0.4)
    S(cv, line([(x0 + w * 0.6, top + 0.16), (x1 + w * 0.25, top + 0.34)], 0.016), '#5a5a62', bv=0.004, gloss=0.7, sh=0.3)
    S(cv, ell(x1 + w * 0.26, top + 0.345, 0.02), '#8a6a3a', bv=0.006, gloss=0.4, sh=0.2)
    D(cv, rect(x0 + w * 0.36, top + 0.0, x0 + w * 0.64, top + 0.012), '#c8a040', bv=0.002, gloss=0.8)


def book_stack(cv, x0, x1, base, n, cloth='#2a4aa8', emblem=True):
    h = 0.055
    for i in range(n):
        o = (i % 2) * 0.012 - 0.006
        y1 = base - i * h
        S(cv, rect(x0 + o, y1 - h, x1 + o, y1), cloth if i % 3 else lighten(cloth, 0.12), bv=0.008, gloss=0.4, sh=0.35)
        D(cv, rect(x0 + o, y1 - h * 0.62, x1 + o, y1 - h * 0.5), '#e8c050', bv=0.002, gloss=0.7)
        D(cv, rect(x1 + o - 0.012, y1 - h + 0.006, x1 + o - 0.004, y1 - 0.006), '#f2ead6', bv=0)
    if emblem:
        ty = base - n * h
        S(cv, poly([(x0 - 0.01, ty), (x1 + 0.01, ty), (x1 - 0.02, ty - 0.07), (x0 + 0.02, ty - 0.07)]), cloth, bv=0.008, gloss=0.4, sh=0.35)
        book_emblem(cv, (x0 + x1) / 2, ty - 0.036, 0.05)


@reg(splash=True)
def hz_spiritist_publishing_house():
    cv = Canvas(82021)
    if ICON:
        K.interior(cv, '#1e1a16', '#4e4438', 0.4, 0.4)
        ground(cv, 0.88, '#3a3028', tex=0.2)
        hand_press(cv, 0.58, 0.84, 0.90, 0.20)
        book_stack(cv, 0.10, 0.46, 0.90, 6)
        return fin(cv, 'silver', 'silver')
    cv.fill(vgrad('#6a5a46', '#3a3024', 0, 0.7))
    for x in np.arange(-0.2, 1.3, 0.3):
        cv.over(vgrad('#cfe0f0', '#9ab0c8', 0.06, 0.30), rect(x, 0.06, x + 0.14, 0.30))
        D(cv, line([(x + 0.07, 0.06), (x + 0.07, 0.30)], 0.006), '#4a3a2a', bv=0)
    for x in np.arange(-0.15, 1.25, 0.25):
        S(cv, line([(x, -0.02), (x, 0.32)], 0.004), '#2a2a2a', bv=0, sh=0, ol=0.2)
        S(cv, poly([(x - 0.04, 0.36), (x + 0.04, 0.36), (x + 0.02, 0.32), (x - 0.02, 0.32)]), '#2e4a3a', bv=0.004, gloss=0.4, sh=0.2)
        cv.glow(ell(x, 0.37, 0.02), '#ffe0a0', 0.06, 0.8)
        cv.add('#ffd890', rmask(x, 0.5, 0.3) ** 2 * 0.3)
    S(cv, rect(0.70, 0.12, 0.86, 0.34), '#8a6a2a', bv=0.008, gloss=0.5, sh=0.4)
    cv.over(vgrad('#6a5a4a', '#2a2018', 0.14, 0.32), rect(0.715, 0.135, 0.845, 0.325))
    hd(cv, 0.78, 0.21, 0.035, '#e0bca0', d=0, expr='serene', hair='bald', hairc='#c8c4bc', beard='long', beardc='#d8d4cc')
    S(cv, ell(0.78, 0.31, 0.06, 0.03) * band(-1, 0.325), '#2a2a30', bv=0.006, sh=0, ol=0.3)
    ground(cv, 0.62, '#5a4c3c', tex=0.2)
    for (x0, x1, y) in ((-0.22, 0.30, 0.58), (0.36, 0.64, 0.60)):
        S(cv, rect(x0, y - 0.24, x1, y), '#2e3a34', bv=0.02, gloss=0.4, sh=0.45)
        for k in range(3):
            cx = x0 + (x1 - x0) * (0.2 + 0.3 * k)
            S(cv, ell(cx, y - 0.14, 0.06, 0.08), '#5a6a62', bv=0.03, gloss=0.6, sh=0.2)
            S(cv, ell(cx, y - 0.14, 0.035, 0.05), '#f2eee4', bv=0.015, gloss=0.4, sh=0.1)
        cv.over('#f6f2ea', rect(x0 + 0.02, y - 0.03, x1 - 0.02, y - 0.012) * 0.9)
    for (x0, x1, y) in ((0.70, 1.28, 0.80), (-0.28, 0.32, 0.86)):
        S(cv, rect(x0, y, x1, y + 0.035), '#7a4a26', bv=0.006, gloss=0.4, sh=0.4)
        S(cv, rects([(x0 + 0.02, y + 0.035, x0 + 0.04, y + 0.2), (x1 - 0.04, y + 0.035, x1 - 0.02, y + 0.2)]), '#5a3418', bv=0.004, sh=0.3)
        for k in range(4):
            bx = x0 + 0.06 + (x1 - x0 - 0.16) * k / 3.0
            book_stack(cv, bx, bx + 0.08, y, 3 + k % 2, emblem=False)
    for (x, d, c) in ((0.86, -1, '#6a4a3a'), (1.06, 1, '#3a4a6a'), (0.10, 1, '#5a3a3a')):
        b = walker(cv, x, 1.0, 0.36, c, d=d)
        S(cv, rrect(x + d * 0.03, 0.73, x + d * 0.03 + 0.09 * d if d > 0 else x - 0.03, 0.80, 0.006) if d > 0 else rrect(x - 0.12, 0.73, x - 0.03, 0.80, 0.006),
          '#c89a5a', bv=0.006, gloss=0.3, sh=0.3)
    return fin(cv, 'silver', 'silver')


# ====================================================================== FB 3: Gaianism
@reg()
def hz_tech_gaianism():
    cv = Canvas(82005)
    K.space(cv, '#060a1e', nstars=40)
    globe(cv, 0.5, 0.45, 0.25, '#2a6ad0', land='#4f9a4a')
    for sg in (-1, 1):
        lf = spoly([(0.5, 0.90), (0.5 + sg * 0.20, 0.87), (0.5 + sg * 0.36, 0.75), (0.5 + sg * 0.41, 0.58), (0.5 + sg * 0.38, 0.42), (0.5 + sg * 0.30, 0.56),
                    (0.5 + sg * 0.18, 0.70), (0.5 + sg * 0.05, 0.78)], 5)
        S(cv, lf, vgrad('#7ad060', '#2e8a3a', 0.42, 0.9), bv=0.03, gloss=0.4, sh=0.4)
        mid = [(0.5, 0.89), (0.5 + sg * 0.22, 0.79), (0.5 + sg * 0.33, 0.64), (0.5 + sg * 0.385, 0.46)]
        vein = union(sline(mid, 0.008), lines([(mid[k], (mid[k][0] - sg * 0.06, mid[k][1] - 0.07)) for k in (1, 2)], 0.005))
        cv.over('#1e6a2a', vein * lf * 0.8)
    return fin(cv, 'azure')


@reg()
def hz_rel_gaianism():
    cv = Canvas(82006)
    K.space(cv, '#05081c', nstars=35)
    globe(cv, 0.5, 0.5, 0.28, '#2a6ad0', land='#4f9a4a')
    leaves = Z()
    for k in range(20):
        a = 2 * math.pi * k / 20
        leaves = union(leaves, ellp(0.5 + 0.372 * math.cos(a), 0.5 + 0.372 * math.sin(a), 0.05, 0.022, math.degrees(a) + 125))
    S(cv, ring(0.5, 0.5, 0.372, 0.372, 0.014), '#2e7a3a', bv=0.004, gloss=0.3, sh=0.3)
    S(cv, leaves, '#4cb04a', bv=0.008, gloss=0.4, sh=0.3, ol=0.45)
    return fin(cv, 'gold')


@reg()
def hz_gaian_missionary():
    cv = Canvas(82009)
    skyfill(cv, '#3a8ad8', '#d8ecf6', 0.62, clouds=0.35)
    ridge(cv, [(XL, 0.60), (0.2, 0.54), (0.5, 0.58), (0.8, 0.52), (XR, 0.56)], '#6aa060', bv=0.015, ol=0.25)
    ridge(cv, [(XL, 0.68), (0.3, 0.64), (0.7, 0.67), (XR, 0.63)], '#5a9450', bv=0.015, ol=0.25)
    ground(cv, 0.70, '#6a9a4a', tex=0.25)
    cv.over('#c8aa78', poly([(0.47, 0.70), (0.53, 0.70), (0.75, 1.05), (0.25, 1.05)]) * 0.8)
    sk = '#c89070'
    body(cv, (0.47, 0.36), (0.46, 0.61), 0.66, d=1,
         arms=([(0.40, 0.48), (0.37, 0.58)], [(0.55, 0.47), (0.62, 0.52)]),
         legs=([(0.42, 0.77), (0.38, 0.93)], [(0.51, 0.77), (0.56, 0.93)]),
         cloth='#8a6a40', skin=sk, legc='#3a4a5a', shoe='#4a3020', sleeve=0.9, head=(0.47, 0.30))
    S(cv, union(ellp(0.47, 0.365, 0.052, 0.022), sline([(0.45, 0.37), (0.43, 0.43), (0.445, 0.49)], 0.024)), '#3aa050', bv=0.008, gloss=0.3, sh=0.2)
    hd(cv, 0.472, 0.30, 0.052, sk, d=1, expr='calm', hair='short', hairc='#6a4a2a')
    S(cv, line([(0.325, 0.545), (0.405, 0.625)], 0.032), '#efe6cc', bv=0.01, gloss=0.3, sh=0.3)
    D(cv, ell(0.325, 0.545, 0.016), '#c8b890', bv=0.004, ol=0.4)
    S(cv, ell(0.37, 0.585, 0.02), sk, bv=0.007, gloss=0.2, sh=0.1, ol=0.45)
    sp = union(sline([(0.645, 0.49), (0.648, 0.42)], 0.008), ellp(0.625, 0.43, 0.025, 0.012, -30), ellp(0.67, 0.415, 0.028, 0.012, 25))
    S(cv, sp, '#4cb04a', bv=0.006, gloss=0.4, sh=0.2)
    S(cv, poly([(0.60, 0.48), (0.69, 0.48), (0.675, 0.56), (0.615, 0.56)]), '#c0603a', bv=0.01, gloss=0.3, sh=0.3)
    D(cv, ell(0.645, 0.483, 0.045, 0.01), '#4a3020', bv=0.002)
    S(cv, ell(0.615, 0.52, 0.02), sk, bv=0.007, gloss=0.2, sh=0.1, ol=0.45)
    return fin(cv, 'jade')


@reg()
def hz_gaian_circle():
    cv = Canvas(82022)
    cv.fill(vgrad('#4e8e3c', '#2e6a2a', 0, 1))
    texture(cv, band(-1, 1.1), 0.25, 30)
    cv.over('#a8b878', blur(ell(0.5, 0.58, 0.37, 0.23), 0.02) * 0.8)
    tufts(cv, 0.0, 1.0, '#6aa84a', n=30, h=0.03)
    for (x, y, s) in ((0.12, 0.30, 0.24), (0.88, 0.28, 0.26), (0.5, 0.18, 0.2), (0.30, 0.20, 0.18), (0.70, 0.19, 0.18)):
        K.tree(cv, x, y, s, 'round', leaf='#3e8a3a')
    logs = []
    for k in range(10):
        a = 2 * math.pi * k / 10 + 0.3
        logs.append((0.58 + 0.19 * math.sin(a), 0.5 + 0.31 * math.cos(a)))
    for (y, x) in sorted(logs):
        S(cv, union(rect(x - 0.036, y - 0.06, x + 0.036, y), ell(x, y, 0.036, 0.016)), '#8a5a34', bv=0.012, gloss=0.3, sh=0.35)
        S(cv, ell(x, y - 0.06, 0.036, 0.016), '#d8b080', bv=0.006, gloss=0.3, sh=0, ol=0.45)
        D(cv, ring(x, y - 0.06, 0.018, 0.008, 0.004), '#a87a4a', bv=0)
        if abs(y - 0.58) < 0.001:
            pass
    S(cv, ell(0.46, 0.58, 0.05, 0.035), '#8a8a86', bv=0.02, gloss=0.3, sh=0.4)
    S(cv, ell(0.56, 0.59, 0.045, 0.022), '#6a4426', bv=0.012, gloss=0.4, sh=0.4)
    D(cv, ell(0.56, 0.585, 0.034, 0.014), '#4a8ad0', bv=0.004, gloss=0.8)
    return fin(cv, 'steel')


@reg()
def hz_gaian_retreat():
    cv = Canvas(82023)
    skyfill(cv, '#4a90d8', '#dcecf4', 0.55, clouds=0.3)
    for i, x in enumerate(np.arange(XL, XR, 0.07)):
        K.tree(cv, x, 0.58, 0.24 + 0.06 * ((i * 7) % 3) / 2.0, 'pine', leaf='#2e5a34')
    ground(cv, 0.58, '#6a9a4a', tex=0.25)
    wallm = rect(0.10, 0.48, 0.90, 0.68)
    S(cv, wallm, '#9a6a3c', bv=0.01, gloss=0.2, sh=0.4)
    cv.mul(lines([((x, 0.48), (x, 0.68)) for x in np.arange(0.11, 0.90, 0.025)], 0.003) * wallm, 0.25)
    roof = poly([(0.06, 0.495), (0.18, 0.35), (0.82, 0.35), (0.94, 0.495)])
    S(cv, roof, vgrad('#7ab04a', '#4a8a2e', 0.35, 0.5), bv=0.02, gloss=0.15, sh=0.45, grad=0)
    texture(cv, roof, 0.35, 40)
    tufts(cv, 0.34, 0.37, '#8ac05a', n=40, h=0.025, x0=0.18, x1=0.82)
    for x in (0.20, 0.32, 0.68, 0.80):
        cv.glow(rect(x - 0.03, 0.54, x + 0.03, 0.61), '#ffd890', 0.02, 0.4)
        D(cv, rect(x - 0.03, 0.54, x + 0.03, 0.61), '#ffe0a0', bv=0.003, gloss=0.5, ol=0.4)
    D(cv, rect(0.46, 0.54, 0.54, 0.68), '#5a3a20', bv=0.003, ol=0.4)
    for k in range(3):
        y0 = 0.73 + k * 0.08
        bed = poly([(0.12 - k * 0.04, y0), (0.88 + k * 0.04, y0), (0.89 + k * 0.05, y0 + 0.045), (0.11 - k * 0.05, y0 + 0.045)])
        S(cv, bed, '#6a4428', bv=0.008, gloss=0.1, sh=0.3)
        S(cv, dots_on([(0.14 - k * 0.04 + 0.05 * i, y0 + 0.012) for i in range(int((0.74 + k * 0.08) / 0.05) + 1)], 0.015 + 0.004 * k) * bed, '#4cae3c',
          bv=0.006, gloss=0.3, sh=0.2, ol=0.35)
    return fin(cv, 'steel')


@reg()
def hz_gaian_assembly():
    cv = Canvas(82024)
    skyfill(cv, '#3a86d8', '#d6eaf6', 0.66, clouds=0.3)
    ground(cv, 0.72, '#6a9a4a', tex=0.25)
    K.tree(cv, 0.5, 0.56, 0.5, 'round', leaf='#3a8a3a')
    glass = union(rect(0.10, 0.57, 0.90, 0.80), ell(0.5, 0.80, 0.40, 0.09))
    S(cv, glass, hgrad('#a8d4f0', '#4a7aa8', 0.1, 0.9), bv=0.02, gloss=0.6, sh=0.4)
    cv.mul(lines([((x, 0.57), (x, 0.80 + 0.09 * math.sqrt(max(0.0, 1 - ((x - 0.5) / 0.4) ** 2)))) for x in np.arange(0.14, 0.88, 0.06)], 0.004) * glass, 0.45)
    cv.add('#fff8e0', glass * band(0.6, 0.66) * 0.25)
    rf = sub(ell(0.5, 0.57, 0.43, 0.11), ell(0.5, 0.565, 0.16, 0.045))
    S(cv, rf, vgrad('#7ab84a', '#4a8a2e', 0.46, 0.68), bv=0.02, gloss=0.15, sh=0.4, grad=0)
    texture(cv, rf, 0.35, 40)
    S(cv, sub(ell(0.5, 0.585, 0.435, 0.115), ell(0.5, 0.57, 0.43, 0.11)), '#a8743a', bv=0.004, gloss=0.3, sh=0.2)
    S(cv, rect(0.485, 0.52, 0.515, 0.575) * ell(0.5, 0.565, 0.16, 0.045), '#6a4426', bv=0.004, sh=0, ol=0.3)
    pn = [((x - 0.03, 0.835 + 0.02 * ((x - 0.5) / 0.4) ** 2), (x + 0.03, 0.82 + 0.02 * ((x - 0.5) / 0.4) ** 2)) for x in np.arange(0.17, 0.85, 0.075)]
    S(cv, lines(pn, 0.022), '#1e3a7a', bv=0.004, gloss=0.8, sh=0.35, ol=0.45)
    return fin(cv, 'steel')


@reg(splash=True)
def hz_sanctuary_of_the_living_earth():
    cv = Canvas(82025)
    cv.fill(vgrad('#1e2638', '#0a0c14', 0, 1))
    oc = ell(0.5, 0.05, mw(0.13, 0.16), 0.05)
    for k, rr in enumerate((1.6, 1.25, 0.95, 0.68, 0.45)):
        S(cv, ring(0.5, 0.05, rr * 0.5, rr * 0.36, 0.012), '#3a4258', bv=0.004, gloss=0.2, sh=0.3, ol=0.4)
    if WIDE:
        for a in np.linspace(15, 165, 11):
            t = math.radians(a)
            cv.mul(line([(0.5 + 0.16 * math.cos(t), 0.05 + 0.06 * math.sin(t)), (0.5 + 0.9 * math.cos(t), 0.05 + 0.62 * math.sin(t))], 0.008), 0.3)
    cv.over(vgrad('#f0a070', '#5a6ab0', -0.02, 0.1), oc)
    cv.add('#ffe8c0', blur(poly([(0.42, 0.06), (0.58, 0.06), (0.70, 0.75), (0.30, 0.75)]), 0.04) * 0.18)
    S(cv, line([(0.5, 0.05), (0.5, 0.22)], 0.005), '#8a8a90', bv=0, sh=0, ol=0.3)
    cv.glow(ell(0.5, 0.47, 0.25), '#6ab0ff', 0.08, 0.8)
    globe(cv, 0.5, 0.47, 0.25, '#2a6ad0', land='#4f9a4a', light=(-0.5, -0.6))
    ground(cv, 0.80, '#3a3428', tex=0.2)
    cv.add('#4a88d0', rmask(0.5, 0.8, 0.5) ** 2 * band(0.78, 1.1) * 0.3)
    tufts(cv, 0.78, 0.98, '#7ab05a', n=mw(30, 50), h=0.06)
    flowers(cv, XL, XR, 0.84, 0.98, mw(18, 60), mw(0.012, 0.009))
    if WIDE:
        for (x, d) in ((0.08, 1), (0.92, -1), (-0.12, 1), (1.12, -1)):
            S(cv, rect(x - 0.09, 0.86, x + 0.09, 0.885), '#8a5a34', bv=0.006, gloss=0.3, sh=0.4)
            sk = '#c89a78'
            body(cv, (x, 0.72), (x + d * 0.01, 0.86), 0.42, d=d, arms=([(x + d * 0.04, 0.80), (x + d * 0.07, 0.85)], [(x + d * 0.05, 0.80), (x + d * 0.08, 0.85)]),
                 legs=([(x + d * 0.08, 0.87), (x + d * 0.09, 0.96)], [(x + d * 0.09, 0.87), (x + d * 0.10, 0.96)]), cloth='#4a5a6a', skin=sk, legc='#2a2e3a',
                 shoe='#2a2018', sleeve=0.8, head=(x, 0.675))
            hd(cv, x, 0.67, 0.034, sk, d=d, expr='serene', hair='short', hairc='#3a2a1c')
            rim(cv, ell(x, 0.78, 0.06, 0.12), '#6ab0ff', -d, 0.0, 0.3, 0.008)
    return fin(cv, 'gold', 'gold')


@reg()
def hz_natural_burial_ground():
    cv = Canvas(82026)
    skyfill(cv, '#4a92dc', '#e6f2f8', 0.5, clouds=0.3)
    ridge(cv, [(XL, 0.50), (0.15, 0.44), (0.3, 0.47), (0.55, 0.43), (0.8, 0.46), (XR, 0.44)], '#3a6a34', bv=0.015, ol=0.25)
    ground(cv, 0.50, '#7aa84a', tex=0.3)
    path = poly([(0.47, 0.50), (0.53, 0.50), (0.60, 0.64), (0.72, 1.05), (0.36, 1.05), (0.44, 0.64)])
    cv.over('#a8c870', path * 0.85)
    rng = cv.rng
    pts = [(XL + (XR - XL) * rng.random(), 0.52 + 0.48 * rng.random() ** 0.8) for _ in range(mw(170, 380))]
    pts = [(x, y) for (x, y) in pts if not (0.42 - (y - 0.5) * 0.15 < x < 0.58 + (y - 0.5) * 0.35)]
    tufts(cv, 0.55, 1.0, '#5a8a3a', n=30, h=0.06)
    for i, c in enumerate(('#f2c830', '#9a5ad0', '#f4f0f0')):
        sel = pts[i::3]
        S(cv, dots_on([(x, y) for (x, y) in sel], 0.006 + 0.012 * 0.5), c, bv=0.003, gloss=0.4, sh=0.2, ol=0.3) if sel else None
    for (x, base, s) in ((0.20, 0.62, 0.20), (0.82, 0.60, 0.22), (0.34, 0.54, 0.12)):
        S(cv, line([(x, base), (x, base - s * 0.6)], 0.006), '#6a4a2a', bv=0.002, sh=0.2, ol=0.35)
        S(cv, ells([(x, base - s * 0.75, s * 0.22, s * 0.2), (x - s * 0.12, base - s * 0.62, s * 0.14, s * 0.12), (x + s * 0.12, base - s * 0.64, s * 0.14, s * 0.12)]),
          '#4a9a3a', bv=0.012, gloss=0.2, sh=0.3)
    bx, by = 0.76, 0.76
    S(cv, rects([(bx - 0.11, by - 0.005, bx - 0.095, by + 0.07), (bx + 0.095, by - 0.005, bx + 0.11, by + 0.07)]), '#6a4426', bv=0.004, sh=0.3)
    S(cv, rect(bx - 0.13, by - 0.02, bx + 0.13, by + 0.008), '#a8743e', bv=0.006, gloss=0.3, sh=0.4)
    S(cv, rect(bx - 0.13, by - 0.09, bx + 0.13, by - 0.06), '#a8743e', bv=0.006, gloss=0.3, sh=0.35)
    S(cv, rects([(bx - 0.11, by - 0.06, bx - 0.095, by - 0.02), (bx + 0.095, by - 0.06, bx + 0.11, by - 0.02)]), '#8a5a30', bv=0.003, sh=0.2)
    return fin(cv, 'steel')


def round_house(cv, x, base, r, h, wall='#e2c274', roof='#5a9a3a'):
    S(cv, union(rect(x - r, base - h, x + r, base), ell(x, base, r, r * 0.28)), hgrad(lighten(wall, 0.1), darken(wall, 0.25), x - r, x + r), bv=0.01, gloss=0.2, sh=0.4, grad=0)
    D(cv, union(rect(x - r * 0.18, base - h * 0.62, x + r * 0.18, base + r * 0.27), ell(x, base - h * 0.62, r * 0.18, r * 0.12)), '#6a4426', bv=0.003, ol=0.4)
    D(cv, ell(x + r * 0.55, base - h * 0.55, r * 0.12, r * 0.14), '#5a8ac0', bv=0.003, gloss=0.6, ol=0.4)
    rf = union(ell(x, base - h, r * 1.2, r * 0.32), ell(x, base - h, r * 1.02, r * 0.75) * band(-1, base - h))
    S(cv, rf, vgrad(lighten(roof, 0.15), darken(roof, 0.2), base - h - r * 0.75, base - h + r * 0.3), bv=0.02, gloss=0.2, sh=0.35, grad=0)
    texture(cv, rf, 0.3, 50)


@reg()
def hz_gaian_ecovillage():
    cv = Canvas(82027)
    skyfill(cv, '#3a8ad8', '#d8ecf6', 0.56, clouds=0.3)
    ridge(cv, [(XL, 0.56), (0.2, 0.50), (0.5, 0.54), (0.8, 0.48), (XR, 0.52)], '#6aa060', bv=0.015, ol=0.25)
    S(cv, line([(0.83, 0.52), (0.83, 0.22)], 0.01), '#eef0f2', bv=0.003, gloss=0.5, sh=0.3)
    bl = Z()
    for a in (-90, 30, 150):
        t = math.radians(a + 12)
        bl = union(bl, line([(0.83, 0.22), (0.83 + 0.12 * math.cos(t), 0.22 + 0.12 * math.sin(t))], 0.012))
    S(cv, bl, '#f6f8fa', bv=0.004, gloss=0.6, sh=0.3)
    S(cv, ell(0.83, 0.22, 0.014), '#d0d4d8', bv=0.005, gloss=0.6, sh=0.2)
    ground(cv, 0.58, '#72a24a', tex=0.25)
    for k in range(3):
        y0 = 0.66 + k * 0.05
        bed = poly([(0.36 - k * 0.02, y0), (0.64 + k * 0.02, y0), (0.65 + k * 0.025, y0 + 0.03), (0.35 - k * 0.025, y0 + 0.03)])
        S(cv, bed, '#6a4428', bv=0.006, gloss=0.1, sh=0.25)
        S(cv, dots_on([(0.37 - k * 0.02 + 0.035 * i, y0 + 0.008) for i in range(9 + k)], 0.011) * bed, '#4cae3c', bv=0.004, gloss=0.3, sh=0.2, ol=0.35)
    round_house(cv, 0.50, 0.58, 0.09, 0.08)
    round_house(cv, 0.20, 0.70, 0.12, 0.11)
    round_house(cv, 0.80, 0.72, 0.12, 0.11, roof='#4e8e34')
    round_house(cv, 0.50, 0.94, 0.10, 0.07, wall='#e8cc84')
    return fin(cv, 'steel')


# ====================================================================== FC 1: company signs
def grow(m, r=0.008):
    return np.clip(blur(m, r) * 3.0, 0, 1)


def corp_badge(cv, f_in, f_out, badge):
    field(cv, f_in, f_out, 0.5, 0.42, 0.85, tex=0.1)
    return K.token(cv, badge, 'copper', 0.40)


def cog_parts(cx, base, s, d=1):
    """Masks (hull, rigging, sail) of a Hanseatic cog: round hull with raised castles, one mast, a square sail."""
    f = lambda u, v: (cx + d * u * s, base + v * s)
    hull = poly([f(-0.47, -0.31), f(-0.37, -0.31), f(-0.35, -0.22), f(0.33, -0.22), f(0.37, -0.33), f(0.49, -0.33), f(0.43, -0.10), f(0.30, 0.0), f(-0.30, 0.0), f(-0.45, -0.12)])
    rig = union(line([f(0.0, -0.22), f(0.0, -0.99)], s * 0.035), line([f(-0.31, -0.88), f(0.31, -0.88)], s * 0.03), poly([f(0.0, -0.99), f(0.24, -0.95), f(0.0, -0.91)]))
    sail = spoly([f(-0.29, -0.87), f(0.0, -0.89), f(0.29, -0.87), f(0.33, -0.60), f(0.30, -0.37), f(0.0, -0.40), f(-0.30, -0.37), f(-0.33, -0.60)], 4)
    return hull, rig, sail


@reg()
def hz_corp_hansa():
    cv = Canvas(83001)
    corp_badge(cv, '#5a1a18', '#1e0606', '#f4f0e8')
    hull, rig, sail = cog_parts(0.5, 0.70, 0.46)
    red = '#9a1c1c'
    S(cv, rig, red, bv=0.006, gloss=0.3, sh=0.25)
    S(cv, sail, '#b42a24', bv=0.02, gloss=0.3, sh=0.3)
    cv.mul(lines([((0.40 + 0.05 * k, 0.31), (0.39 + 0.055 * k, 0.53)) for k in range(4)], 0.004) * sail, 0.25)
    S(cv, hull, red, bv=0.016, gloss=0.35, sh=0.3)
    S(cv, sline([(0.24, 0.76), (0.32, 0.74), (0.40, 0.76), (0.48, 0.74), (0.56, 0.76), (0.64, 0.74), (0.72, 0.76)], 0.014), red, bv=0.004, gloss=0.3, sh=0.2)
    return fin(cv, 'copper')


def voc_mark(cv, cx, cy, s, col='#161616', gap='#f4f0e8'):
    """The company mark: a large V with an O on its left arm and a C on its right arm, interlaced (s = height)."""
    P = lambda u, v: (cx + u * s, cy + v * s)
    vm = union(line([P(-0.40, -0.46), P(0.0, 0.48)], s * 0.14), line([P(0.40, -0.46), P(0.0, 0.48)], s * 0.14),
               line([P(-0.53, -0.46), P(-0.27, -0.46)], s * 0.07), line([P(0.27, -0.46), P(0.53, -0.46)], s * 0.07))
    oc = union(ring(cx - 0.235 * s, cy - 0.04 * s, 0.17 * s, 0.17 * s, 0.075 * s), arc(cx + 0.235 * s, cy - 0.04 * s, 0.17 * s, 0.17 * s, 45, 315, 0.075 * s))
    bv = max(0.002, s * 0.03)
    S(cv, oc, col, bv=bv, gloss=0.4, sh=0.25, ol=0.3)
    cv.over(gap, grow(vm, s * 0.025) * 0.95)
    S(cv, vm, col, bv=bv, gloss=0.4, sh=0.25, ol=0.3)
    top = oc * band(-1, cy - 0.10 * s)
    cv.over(gap, grow(top, s * 0.02) * band(-1, cy - 0.12 * s) * 0.95)
    S(cv, top, col, bv=bv, gloss=0.4, sh=0, ol=0.3)


@reg()
def hz_corp_voc():
    cv = Canvas(83005)
    corp_badge(cv, '#3a3a3a', '#0e0e0e', '#f4f0e8')
    voc_mark(cv, 0.5, 0.50, 0.52)
    return fin(cv, 'copper')


@reg()
def hz_corp_clean_room_foundries():
    cv = Canvas(83009)
    corp_badge(cv, '#1e3a5a', '#08121e', '#f2f4f6')
    blue = '#3a6a9a'
    pins = []
    for k in range(5):
        o = -0.12 + 0.06 * k
        pins += [(0.5 + o - 0.012, 0.24, 0.5 + o + 0.012, 0.34), (0.5 + o - 0.012, 0.66, 0.5 + o + 0.012, 0.76),
                 (0.24, 0.5 + o - 0.012, 0.34, 0.5 + o + 0.012), (0.66, 0.5 + o - 0.012, 0.76, 0.5 + o + 0.012)]
    S(cv, rects(pins), lighten(blue, 0.2), bv=0.006, gloss=0.6, sh=0.3)
    S(cv, rrect(0.32, 0.32, 0.68, 0.68, 0.02), blue, bv=0.02, gloss=0.4, sh=0.35)
    S(cv, rrect(0.41, 0.41, 0.59, 0.59, 0.01), '#8ab4dc', bv=0.01, gloss=0.7, sh=0, ol=0.4)
    cv.mul(lines([((0.41, y), (0.59, y)) for y in (0.47, 0.53)] + [((x, 0.41), (x, 0.59)) for x in (0.47, 0.53)], 0.004), 0.25)
    return fin(cv, 'copper')


def ice_crystal_m(cx, cy, s, ang=-25):
    return rot(poly([(cx, cy - s), (cx + s * 0.42, cy - s * 0.62), (cx + s * 0.42, cy + s * 0.62), (cx, cy + s), (cx - s * 0.42, cy + s * 0.62), (cx - s * 0.42, cy - s * 0.62)]), ang, cx, cy)


@reg()
def hz_corp_shackleton_ice():
    cv = Canvas(83013)
    corp_badge(cv, '#2a2e34', '#0a0b0e', '#3a3e46')
    S(cv, sub(ell(0.46, 0.53, 0.27), ell(0.585, 0.43, 0.25)), '#f4f6f8', bv=0.03, gloss=0.5, sh=0.4)
    cm = ice_crystal_m(0.585, 0.44, 0.15)
    cv.glow(cm, '#9fdcff', 0.03, 0.6)
    S(cv, cm, '#a8e0ff', bv=0.03, gloss=0.8, sh=0.3, depth=1.4)
    cv.add('#ffffff', rot(rect(0.555, 0.34, 0.575, 0.52), -25, 0.585, 0.44) * cm * 0.4)
    return fin(cv, 'copper')


@reg()
def hz_corp_lagrange_habitat():
    cv = Canvas(83017)
    corp_badge(cv, '#1e4a2a', '#06140a', '#f2f4f0')
    g = '#2e9a4a'
    sp = Z()
    for a in (0, 90, 180, 270):
        t = math.radians(a + 20)
        sp = union(sp, line([(0.5, 0.5), (0.5 + 0.26 * math.cos(t), 0.5 + 0.11 * math.sin(t))], 0.02))
    S(cv, rot(sp, 18, 0.5, 0.5), darken(g, 0.15), bv=0.006, gloss=0.3, sh=0.25)
    S(cv, rot(ring(0.5, 0.5, 0.28, 0.12, 0.06), 18, 0.5, 0.5), g, bv=0.022, gloss=0.5, sh=0.35)
    S(cv, ell(0.5, 0.5, 0.045), lighten(g, 0.2), bv=0.02, gloss=0.6, sh=0.25)
    return fin(cv, 'copper')


@reg()
def hz_corp_outer_volatiles():
    cv = Canvas(83021)
    corp_badge(cv, '#14244e', '#040814', '#1a2a5a')
    o = '#f08a2a'
    S(cv, rrect(0.39, 0.45, 0.61, 0.80, 0.1), o, bv=0.04, gloss=0.6, sh=0.4)
    D(cv, union(rect(0.39, 0.52, 0.61, 0.54), rect(0.39, 0.71, 0.61, 0.73)), '#b85a14', bv=0.003)
    S(cv, X.drop(0.5, 0.30, 0.17), o, bv=0.03, gloss=0.7, sh=0.35)
    return fin(cv, 'copper')


@reg()
def hz_corp_sunward_power():
    cv = Canvas(83025)
    corp_badge(cv, '#14244e', '#040814', '#1a2a5a')
    rayed_sun(cv, 0.5, 0.5, 0.14, n=12, L=1.95, col='#f6cc30', glow=0.5)
    bolt = poly([(0.60, 0.25), (0.46, 0.50), (0.53, 0.50), (0.40, 0.76), (0.47, 0.76), (0.62, 0.47), (0.55, 0.47), (0.66, 0.25)])
    S(cv, bolt, '#1a2a5a', bv=0.004, gloss=0.2, sh=0, ol=0.2)
    return fin(cv, 'copper')


@reg()
def hz_corp_deep_space_shipwrights():
    cv = Canvas(83029)
    corp_badge(cv, '#3a1a6a', '#0e061e', '#3a1a6a')
    sail = poly([(0.5, 0.17), (0.79, 0.5), (0.5, 0.83), (0.21, 0.5)])
    S(cv, sail, agrad('#ffffff', '#c8c0e0', 45), bv=0.01, gloss=0.7, sh=0.45, grad=0)
    cv.add('#ffffff', poly([(0.5, 0.17), (0.79, 0.5), (0.5, 0.5)]) * 0.15)
    S(cv, lines([((0.5, 0.18), (0.5, 0.82)), ((0.22, 0.5), (0.78, 0.5))], 0.012), '#5a3a9a', bv=0.003, gloss=0.4, sh=0.15, ol=0.3)
    S(cv, rrect(0.465, 0.45, 0.535, 0.55, 0.02), '#f0ecfa', bv=0.012, gloss=0.6, sh=0.3, ol=0.6)
    return fin(cv, 'copper')


# ====================================================================== FC 2: the old companies
def stepped_gable(x0, x1, top, base, n=4, eave=None):
    w = x1 - x0
    eave = base - (base - top) * 0.55 if eave is None else eave
    st = (eave - top) / n
    pts = [(x0, base), (x0, eave)]
    for i in range(n):
        xa = x0 + w * 0.1 * (i + 1)
        pts += [(xa, eave - st * i), (xa, eave - st * (i + 1))]
    right = [(x1 - (p[0] - x0), p[1]) for p in pts[::-1]]
    return poly(pts + [(x0 + w * 0.5, top - 0.01)] + right)


@reg()
def hz_hanseatic_diet_hall():
    cv = Canvas(83002)
    skyfill(cv, '#5a8ad0', '#dce8f2', 0.84, clouds=0.35)
    ground(cv, 0.86, '#8a8478', tex=0.2)
    fac = union(*[stepped_gable(x0, x1, 0.15, 0.86, 4, 0.42) for (x0, x1) in ((0.10, 0.38), (0.36, 0.64), (0.62, 0.90))])
    S(cv, fac, '#8e2c1e', bv=0.012, gloss=0.15, sh=0.4)
    cv.mul(lines([((0.08, y), (0.92, y)) for y in np.arange(0.18, 0.86, 0.022)], 0.003) * fac, 0.2)
    for xc in (0.24, 0.5, 0.76):
        pan = union(*[union(rect(xc + o - 0.022, 0.24, xc + o + 0.022, 0.38), ell(xc + o, 0.24, 0.022, 0.03) * band(-1, 0.24)) for o in (-0.045, 0.045)])
        D(cv, pan, '#efe8da', bv=0.003, ol=0.35)
    lanc = Z()
    for x in np.arange(0.15, 0.87, 0.065):
        if abs(x - 0.5) > 0.06:
            lanc = union(lanc, rect(x - 0.018, 0.50, x + 0.018, 0.70), ell(x, 0.50, 0.018, 0.03) * band(-1, 0.50))
    S(cv, lanc, '#2a3448', bv=0.004, gloss=0.6, sh=0, ol=0.5)
    cv.over('#f2ece0', sub(grow(lanc, 0.004), lanc) * 0.8)
    door = union(rect(0.45, 0.70, 0.55, 0.86), ell(0.5, 0.70, 0.05, 0.06) * band(-1, 0.70))
    S(cv, door, '#3a2418', bv=0.006, gloss=0.3, sh=0, ol=0.5)
    S(cv, line([(0.42, 0.565), (0.58, 0.565)], 0.008), '#4a3a2a', bv=0.002, sh=0.2, ol=0.4)
    S(cv, rect(0.455, 0.57, 0.545, 0.61), '#c8202a', bv=0.004, gloss=0.3, sh=0.3)
    S(cv, poly([(0.455, 0.61), (0.545, 0.61), (0.545, 0.66), (0.5, 0.64), (0.455, 0.66)]), '#f4f2ee', bv=0.004, gloss=0.3, sh=0.3)
    return fin(cv, 'bronze')


@reg()
def hz_hanseatic_kontor():
    cv = Canvas(83003)
    skyfill(cv, '#6a96cc', '#dfe8ee', 0.5, clouds=0.4)
    ridge(cv, [(XL, 0.40), (0.1, 0.30), (0.3, 0.36), (0.55, 0.26), (0.8, 0.33), (XR, 0.30)], '#5a7a6a', bv=0.015, ol=0.25)
    cols = ['#c8902a', '#a8302a', '#f0ece2', '#c87a2a', '#9a2a24']
    for i in range(5):
        x0 = 0.06 + i * 0.176
        x1 = x0 + 0.17
        xc = (x0 + x1) / 2
        hm = union(rect(x0, 0.40, x1, 0.72), poly([(x0 - 0.008, 0.41), (xc, 0.20 + 0.02 * (i % 2)), (x1 + 0.008, 0.41)]))
        S(cv, hm, cols[i], bv=0.01, gloss=0.2, sh=0.4)
        cv.mul(lines([((x, 0.22), (x, 0.72)) for x in np.arange(x0 + 0.012, x1, 0.022)], 0.003) * hm, 0.2)
        D(cv, rects([(xc - 0.05, 0.46, xc - 0.02, 0.51), (xc + 0.02, 0.46, xc + 0.05, 0.51), (xc - 0.05, 0.56, xc - 0.02, 0.61), (xc + 0.02, 0.56, xc + 0.05, 0.61),
                     (xc - 0.018, 0.32, xc + 0.018, 0.37)]), '#2a2a34', bv=0.003, ol=0.4)
        S(cv, line([(xc, 0.25), (xc, 0.30)], 0.008), '#5a3a20', bv=0.002, sh=0.2, ol=0.35)
    S(cv, rect(XL, 0.72, XR, 0.78), '#7a5434', bv=0.008, gloss=0.2, sh=0.4)
    cv.mul(lines([((x, 0.72), (x, 0.78)) for x in np.arange(-0.3, 1.3, 0.05)], 0.003), 0.25)
    for (x, y) in ((0.16, 0.72), (0.24, 0.725), (0.20, 0.68)):
        S(cv, union(rect(x - 0.035, y - 0.07, x + 0.035, y), ell(x, y, 0.035, 0.012)), '#8a5a2c', bv=0.012, gloss=0.3, sh=0.4)
        S(cv, ell(x, y - 0.07, 0.035, 0.012), '#a8743c', bv=0.004, gloss=0.3, sh=0)
        D(cv, union(rect(x - 0.035, y - 0.055, x + 0.035, y - 0.048), rect(x - 0.035, y - 0.022, x + 0.035, y - 0.015)), '#3a2a1a', bv=0)
    for (x, y) in ((0.66, 0.725), (0.76, 0.725), (0.71, 0.675)):
        S(cv, rrect(x - 0.05, y - 0.05, x + 0.05, y, 0.015), '#d8c49a', bv=0.012, gloss=0.2, sh=0.4)
        cv.mul(lines([((x - 0.05, y - 0.025), (x + 0.05, y - 0.025)), ((x, y - 0.05), (x, y))], 0.004) * rrect(x - 0.05, y - 0.05, x + 0.05, y, 0.015), 0.35)
    K.sea(cv, '#2a6aa8', 0.78, waves=0.5)
    return fin(cv, 'bronze')


@reg()
def hz_hanseatic_merchant():
    cv = Canvas(83004)
    skyfill(cv, '#6a96cc', '#e2eaf0', 0.62, clouds=0.35)
    K.sea(cv, '#3a6aa0', 0.60, waves=0.4)
    hull, rig, sail = cog_parts(0.84, 0.66, 0.40, d=-1)
    S(cv, rig, '#5a3a20', bv=0.004, gloss=0.3, sh=0.2)
    S(cv, sail, '#f0e6d0', bv=0.016, gloss=0.2, sh=0.25)
    S(cv, hull, '#6a4224', bv=0.012, gloss=0.3, sh=0.3)
    S(cv, rect(XL, 0.18, 0.18, 0.70), '#8e2c1e', bv=0.01, gloss=0.15, sh=0.35)
    S(cv, poly([(XL, 0.18), (0.08, 0.06), (0.20, 0.18)]), '#8e2c1e', bv=0.008, sh=0.3)
    ground(cv, 0.70, '#8a8274', tex=0.25)
    cv.mul(lines([((XL, y), (XR, y)) for y in (0.76, 0.84, 0.94)], 0.003), 0.25)
    S(cv, rrect(0.58, 0.80, 0.74, 0.92, 0.03), '#d0bc8e', bv=0.016, gloss=0.2, sh=0.45)
    cv.mul(lines([((0.58, 0.86), (0.74, 0.86)), ((0.66, 0.80), (0.66, 0.92))], 0.006) * rrect(0.58, 0.80, 0.74, 0.92, 0.03), 0.4)
    S(cv, ell(0.66, 0.86, 0.016), '#b8201e', bv=0.006, gloss=0.6, sh=0.2)
    sk = '#e0b896'
    body(cv, (0.42, 0.36), (0.42, 0.60), 0.64, d=1,
         arms=([(0.355, 0.47), (0.385, 0.53)], [(0.50, 0.47), (0.53, 0.57)]),
         legs=([(0.39, 0.78), (0.37, 0.93)], [(0.46, 0.78), (0.49, 0.93)]),
         cloth='#7a3226', skin=sk, legc='#4a4448', shoe='#2a1e14', sleeve=0.9, head=(0.425, 0.30),
         robe=[(0.34, 0.56), (0.51, 0.56), (0.54, 0.82), (0.31, 0.82)], robec='#6a2c22')
    D(cv, rect(0.345, 0.555, 0.505, 0.58), '#3a2a1a', bv=0.003, ol=0.3)
    S(cv, rot(rect(0.33, 0.44, 0.40, 0.55), 10, 0.365, 0.495), '#5a3a20', bv=0.006, gloss=0.3, sh=0.3)
    D(cv, rot(rect(0.393, 0.445, 0.40, 0.545), 10, 0.365, 0.495), '#efe4c8', bv=0)
    S(cv, ell(0.385, 0.53, 0.018), sk, bv=0.006, gloss=0.2, sh=0.1, ol=0.45)
    hd(cv, 0.428, 0.30, 0.05, sk, d=1, expr='calm', hair='short', hairc='#6a4a2a', beard='full', beardc='#6a4a2a')
    fh = union(ell(0.425, 0.255, 0.068, 0.045), rect(0.36, 0.255, 0.49, 0.28))
    S(cv, fh, '#6a5a4a', bv=0.02, gloss=0.2, sh=0.2)
    texture(cv, fh, 0.4, 120)
    return fin(cv, 'jade')


@reg()
def hz_oost_indisch_huis():
    cv = Canvas(83006)
    skyfill(cv, '#5a8ad0', '#e2ecf4', 0.7, clouds=0.35)
    S(cv, poly([(0.04, 0.27), (0.14, 0.15), (0.86, 0.15), (0.96, 0.27)]), '#3a4048', bv=0.012, gloss=0.3, sh=0.4)
    for x in (0.26, 0.5, 0.74):
        S(cv, union(rect(x - 0.03, 0.16, x + 0.03, 0.24), poly([(x - 0.036, 0.17), (x, 0.13), (x + 0.036, 0.17)])), '#e8dcc0', bv=0.004, gloss=0.2, sh=0.25)
    bld = rect(0.06, 0.26, 0.94, 0.76)
    S(cv, bld, '#a84a32', bv=0.012, gloss=0.15, sh=0.4)
    cv.mul(lines([((0.06, y), (0.94, y)) for y in np.arange(0.28, 0.76, 0.02)], 0.002) * bld, 0.18)
    D(cv, rects([(0.06, 0.26, 0.94, 0.285), (0.06, 0.46, 0.94, 0.475), (0.06, 0.62, 0.94, 0.635)]), '#e8d8b0', bv=0.003)
    wins = [(x - 0.026, y0, x + 0.026, y1) for x in (0.12, 0.20, 0.28, 0.36, 0.64, 0.72, 0.80, 0.88) for (y0, y1) in ((0.31, 0.44), (0.49, 0.60), (0.65, 0.74))]
    S(cv, rects(wins), '#f2eee4', bv=0.003, gloss=0.2, sh=0.15, ol=0.4)
    cv.over('#2a3448', rects([(a + 0.007, b + 0.007, c - 0.007, d - 0.007) for (a, b, c, d) in wins]) * 0.9)
    S(cv, rect(0.41, 0.30, 0.59, 0.76), '#e8d8b0', bv=0.01, gloss=0.2, sh=0.3)
    S(cv, poly([(0.40, 0.31), (0.5, 0.25), (0.60, 0.31)]), '#e8d8b0', bv=0.006, gloss=0.2, sh=0.3)
    S(cv, ell(0.5, 0.42, 0.06), '#f6f2e8', bv=0.008, gloss=0.3, sh=0.25)
    voc_mark(cv, 0.5, 0.42, 0.085, gap='#f6f2e8')
    D(cv, union(rect(0.455, 0.58, 0.545, 0.76), ell(0.5, 0.58, 0.045, 0.04) * band(-1, 0.58)), '#2a1c14', bv=0.004, ol=0.4)
    S(cv, rect(XL, 0.76, XR, 0.80), '#b8ae9a', bv=0.006, gloss=0.2, sh=0.3)
    K.sea(cv, '#2a4a5a', 0.80, waves=0.4)
    cv.over('#a84a32', blur(rect(0.06, 0.81, 0.94, 0.95), 0.01) * 0.25)
    return fin(cv, 'bronze')


@reg()
def hz_voc_trading_lodge():
    cv = Canvas(83007)
    skyfill(cv, '#2a8ad8', '#e6f4f0', 0.62, clouds=0.25)
    ground(cv, 0.66, '#d8c08a', tex=0.25)
    K.tree(cv, 0.07, 0.70, 0.50, 'palm')
    K.tree(cv, 0.93, 0.68, 0.44, 'palm', leaf='#3a8a3a')
    S(cv, rect(0.20, 0.42, 0.80, 0.66), '#f2efe6', bv=0.012, gloss=0.15, sh=0.4)
    rf = poly([(0.16, 0.43), (0.28, 0.30), (0.72, 0.30), (0.84, 0.43)])
    S(cv, rf, '#c8582a', bv=0.012, gloss=0.25, sh=0.4)
    cv.mul(lines([((0.16, y), (0.84, y)) for y in np.arange(0.32, 0.43, 0.022)], 0.004) * rf, 0.3)
    for x in (0.30, 0.42, 0.58, 0.70):
        D(cv, rect(x - 0.025, 0.47, x + 0.025, 0.55), '#2a3a2a', bv=0.003, ol=0.4)
        D(cv, union(rect(x - 0.045, 0.465, x - 0.025, 0.555), rect(x + 0.025, 0.465, x + 0.045, 0.555)), '#2e7a4a', bv=0.003, ol=0.4)
    S(cv, line([(0.74, 0.17), (0.74, 0.66)], 0.009), '#6a4a2a', bv=0.003, gloss=0.3, sh=0.3)
    for k, c in enumerate(('#e87a20', '#f6f4ee', '#2a4aa8')):
        S(cv, rect(0.745, 0.175 + 0.027 * k, 0.87, 0.202 + 0.027 * k), c, bv=0.003, gloss=0.3, sh=0.1 if k else 0.25, ol=0.35)
    wl = union(rect(XL, 0.62, 0.42, 0.72), rect(0.58, 0.62, XR, 0.72))
    S(cv, wl, '#ece8de', bv=0.008, gloss=0.15, sh=0.4)
    S(cv, rects([(0.27, 0.76, 0.39, 0.84), (0.31, 0.70, 0.41, 0.76), (0.18, 0.78, 0.27, 0.85)]), '#9a6a3a', bv=0.008, gloss=0.2, sh=0.4)
    cv.mul(lines([((0.27, 0.80), (0.39, 0.80)), ((0.31, 0.73), (0.41, 0.73))], 0.004), 0.3)
    logs = [(0.62 + 0.04 * i + 0.02 * j, 0.84 - 0.034 * j, 0.022) for j in range(3) for i in range(4 - j)]
    S(cv, union(*[rect(x, y - r, x + 0.12, y + r) for (x, y, r) in logs]), '#b07a4a', bv=0.008, gloss=0.2, sh=0.4)
    S(cv, ells([(x, y, r, r) for (x, y, r) in logs]), '#d8a070', bv=0.008, gloss=0.3, sh=0.2, ol=0.45)
    return fin(cv, 'bronze')


@reg()
def hz_voc_factor():
    cv = Canvas(83008)
    skyfill(cv, '#6a96cc', '#e4ecf0', 0.64, clouds=0.35)
    K.sea(cv, '#2e5a8a', 0.62, waves=0.4)
    S(cv, poly([(0.62, 0.62), (1.06, 0.62), (1.02, 0.67), (0.66, 0.67)]), '#4a2e1c', bv=0.008, gloss=0.2, sh=0.2)
    S(cv, lines([((0.74, 0.62), (0.74, 0.20)), ((0.92, 0.62), (0.92, 0.26)), ((0.66, 0.36), (0.82, 0.36)), ((0.84, 0.40), (1.0, 0.40))], 0.006), '#4a3a2a', bv=0, sh=0, ol=0.3)
    ground(cv, 0.68, '#8a8070', tex=0.25)
    S(cv, rects([(0.70, 0.74, 0.86, 0.86), (0.74, 0.66, 0.84, 0.74)]), '#9a6a3a', bv=0.008, gloss=0.2, sh=0.4)
    sk = '#e6c0a0'
    body(cv, (0.44, 0.38), (0.44, 0.62), 0.64, d=1,
         arms=([(0.38, 0.50), (0.41, 0.56)], [(0.52, 0.48), (0.58, 0.43)]),
         legs=([(0.41, 0.78), (0.39, 0.93)], [(0.48, 0.78), (0.51, 0.93)]),
         cloth='#1e1e24', skin=sk, legc='#1e1e24', shoe='#141414', sleeve=0.9, head=(0.445, 0.31),
         robe=[(0.36, 0.58), (0.52, 0.58), (0.545, 0.76), (0.34, 0.76)], robec='#26262c')
    S(cv, ell(0.445, 0.39, 0.075, 0.028), '#f6f4ee', bv=0.008, gloss=0.3, sh=0.2)
    S(cv, rect(0.37, 0.50, 0.45, 0.61), '#e8dcc0', bv=0.006, gloss=0.2, sh=0.3)
    D(cv, rect(0.37, 0.50, 0.38, 0.61), '#6a4a2a', bv=0)
    S(cv, ell(0.41, 0.56, 0.018), sk, bv=0.006, gloss=0.2, sh=0.1, ol=0.45)
    S(cv, sline([(0.58, 0.44), (0.62, 0.36), (0.655, 0.30)], 0.008), '#f6f4ee', bv=0.003, gloss=0.4, sh=0.2, ol=0.4)
    S(cv, ellp(0.635, 0.33, 0.012, 0.04, 30), '#f6f4ee', bv=0.004, gloss=0.3, sh=0.1, ol=0.4)
    S(cv, ell(0.58, 0.435, 0.018), sk, bv=0.006, gloss=0.2, sh=0.1, ol=0.45)
    hd(cv, 0.447, 0.31, 0.05, sk, d=1, expr='calm', hair='long', hairc='#6a4a2a', beard='short', beardc='#6a4a2a')
    S(cv, union(ell(0.447, 0.268, 0.105, 0.022), rrect(0.405, 0.195, 0.49, 0.272, 0.012)), '#141418', bv=0.008, gloss=0.4, sh=0.25)
    return fin(cv, 'jade')


# ====================================================================== FC 3: the modern and space companies
def rainbow(t):
    t = t % 1.0
    return np.stack([np.clip(np.abs(t * 6 - 3) - 1, 0, 1), np.clip(2 - np.abs(t * 6 - 2), 0, 1), np.clip(2 - np.abs(t * 6 - 4), 0, 1)], -1).astype(np.float32)


def wafer(cv, cx, cy, r, grid=0.045):
    disc = sub(ell(cx, cy, r), rect(cx - r * 0.2, cy + r * 0.94, cx + r * 0.2, cy + r * 1.1))
    col = C('#c8ccd8') * 0.5 + rainbow(0.62 + 0.35 * ((XN - cx) - (YN - cy)) / r + 0.08 * noise(cv.rng, 6, 2)) * 0.5
    S(cv, disc, np.clip(col, 0, 1), bv=r * 0.08, gloss=0.8, sh=0.4, grad=0)
    cv.mul(lines([((cx - r, y), (cx + r, y)) for y in np.arange(cy - r, cy + r, grid)] + [((x, cy - r), (x, cy + r)) for x in np.arange(cx - r, cx + r, grid)], max(0.002, grid * 0.08)) * disc, 0.35)
    cv.add('#ffffff', ellp(cx - r * 0.35, cy - r * 0.4, r * 0.35, r * 0.12, -35) * disc * 0.35)
    return disc


@reg()
def hz_hq_clean_room_foundries():
    cv = Canvas(83010)
    skyfill(cv, '#3a8ae0', '#d8ecf8', 0.62, clouds=0.1)
    ground(cv, 0.78, '#7a9a5a', tex=0.2)
    S(cv, poly([(0.06, 0.50), (0.20, 0.42), (0.95, 0.42), (0.82, 0.50)]), '#d8dce2', bv=0.006, gloss=0.2, sh=0.3)
    S(cv, poly([(0.82, 0.50), (0.95, 0.42), (0.95, 0.74), (0.82, 0.82)]), '#c4c8d0', bv=0.008, gloss=0.2, sh=0.35)
    S(cv, rect(0.06, 0.50, 0.82, 0.82), '#f4f6f8', bv=0.01, gloss=0.2, sh=0.45)
    cv.mul(lines([((x, 0.50), (x, 0.82)) for x in np.arange(0.10, 0.82, 0.06)], 0.003) * rect(0.06, 0.50, 0.82, 0.82), 0.12)
    D(cv, rect(0.06, 0.58, 0.82, 0.60), '#3a6a9a', bv=0.002)
    D(cv, rects([(x - 0.03, 0.72, x + 0.03, 0.82) for x in (0.20, 0.32, 0.44)]), '#9aa2ae', bv=0.003, ol=0.35)
    for row, (y, x0, x1) in enumerate(((0.44, 0.24, 0.90), (0.475, 0.14, 0.80))):
        for x in np.arange(x0, x1, 0.09):
            S(cv, rect(x - 0.03, y - 0.035, x + 0.03, y + 0.006), '#b8c0ca', bv=0.006, gloss=0.4, sh=0.3)
            D(cv, ell(x, y - 0.035, 0.022, 0.008), '#4a525e', bv=0.002)
    return fin(cv, 'steel')


@reg()
def hz_wafer_fab():
    cv = Canvas(83011)
    cv.fill(vgrad('#efe6b8', '#b8a868', 0, 1))
    cv.mul(lines([((x, 0.0), (x, 1.0)) for x in np.arange(0.0, 1.0, 0.1)], 0.01), 0.08)
    wafer(cv, 0.44, 0.42, 0.30)
    S(cv, sline([(1.10, 1.10), (0.86, 0.86), (0.72, 0.72)], 0.24), '#f2f4f8', bv=0.05, gloss=0.3, sh=0.45)
    cv.mul(lines([((0.80, 0.98), (0.98, 0.80)), ((0.86, 1.02), (1.02, 0.86))], 0.006), 0.15)
    gl = '#7a5ad0'
    S(cv, ellp(0.66, 0.66, 0.08, 0.06, -40), gl, bv=0.03, gloss=0.5, sh=0.35)
    S(cv, union(*[sline([(0.64 - 0.02 * k, 0.62 - 0.03 * k), (0.60 - 0.035 * k, 0.60 - 0.04 * k), (0.585 - 0.04 * k, 0.635 - 0.035 * k)], 0.03) for k in range(3)]),
      gl, bv=0.01, gloss=0.5, sh=0.25, ol=0.55)
    S(cv, sline([(0.70, 0.62), (0.70, 0.56), (0.69, 0.52)], 0.032), gl, bv=0.01, gloss=0.5, sh=0.25, ol=0.55)
    return fin(cv, 'steel')


@reg()
def hz_foundry_executive():
    cv = Canvas(83012)
    cv.fill(vgrad('#2e3e58', '#141c2a', 0, 1))
    cv.over(vgrad('#6a9ad0', '#2a4a7a', 0.1, 0.7), rect(0.56, 0.08, 1.2, 0.70) * 0.6)
    cv.mul(lines([((x, 0.08), (x, 0.70)) for x in np.arange(0.56, 1.2, 0.1)] + [((0.56, 0.36), (1.2, 0.36))], 0.008), 0.5)
    ground(cv, 0.82, '#2a2e36', tex=0.1)
    sk = '#c89474'
    body(cv, (0.44, 0.37), (0.44, 0.62), 0.64, d=1,
         arms=([(0.38, 0.50), (0.45, 0.535)], [(0.52, 0.49), (0.60, 0.53)]),
         legs=([(0.42, 0.78), (0.41, 0.93)], [(0.47, 0.78), (0.49, 0.93)]),
         cloth='#2e3036', skin=sk, legc='#2a2a30', shoe='#141414', sleeve=0.9, head=(0.445, 0.30))
    D(cv, poly([(0.425, 0.375), (0.465, 0.375), (0.445, 0.43)]), '#f2f2f4', bv=0.002)
    hd(cv, 0.447, 0.30, 0.05, sk, d=1, expr='calm', hair='bun', hairc='#2a1a14')
    case = rrect(0.44, 0.43, 0.64, 0.60, 0.012)
    S(cv, case, '#cfe4f0', bv=0.008, gloss=0.8, sh=0.35)
    wafer(cv, 0.54, 0.515, 0.068, grid=0.016)
    cv.add('#ffffff', case * rect(0.45, 0.44, 0.48, 0.59) * 0.3)
    S(cv, ell(0.45, 0.535, 0.018), sk, bv=0.006, gloss=0.2, sh=0.1, ol=0.45)
    S(cv, ell(0.60, 0.53, 0.018), sk, bv=0.006, gloss=0.2, sh=0.1, ol=0.45)
    return fin(cv, 'jade')


def em_ice(cv, x, y, r):
    S(cv, ice_crystal_m(x, y, r * 1.15, -20), '#4ab0f0', bv=r * 0.3, gloss=0.6, sh=0, ol=0.45, ow=0.003)


def em_ring(cv, x, y, r):
    S(cv, ring(x, y, r * 0.95, r * 0.55, r * 0.42), '#2e9a4a', bv=r * 0.2, gloss=0.5, sh=0, ol=0.45, ow=0.003)


def em_drop(cv, x, y, r):
    S(cv, X.drop(x, y + r * 0.1, r * 2.3), '#f08a2a', bv=r * 0.3, gloss=0.6, sh=0, ol=0.45, ow=0.003)


def em_sun(cv, x, y, r):
    rayed_sun(cv, x, y, r * 0.5, n=10, L=1.9, col='#f6c430', glow=0, sh=0)


def em_sail(cv, x, y, r):
    S(cv, rect(x - r * 0.85, y - r * 0.85, x + r * 0.85, y + r * 0.85), '#6a3ab8', bv=r * 0.2, gloss=0.5, sh=0, ol=0.45, ow=0.003)


@reg()
def hz_hq_shackleton_ice():
    cv = Canvas(83014)
    cv.fill(vgrad('#020308', '#07080f', 0, 0.6))
    K.stars(cv, 50, region=lambda x, y: y < 0.5)
    K.planet(cv, 0.80, 0.20, 0.065, 'earth')
    S(cv, poly([(XL, 0.56), (0.2, 0.53), (0.55, 0.55), (0.85, 0.52), (XR, 0.55), (XR, 0.62), (XL, 0.62)]), '#8a8a86', bv=0.008, gloss=0.1, sh=0, ol=0.25)
    cv.over('#050506', ell(0.5, 0.62, 0.75, 0.07))
    ground(cv, 0.66, '#a4a49e', tex=0.3, light=0.15, dark=0.3)
    cv.add('#fff6e0', vmask(0.75, 0.66) * band(0.66, 0.70) * 0.4)
    for (x, h) in ((0.13, 0.30), (0.22, 0.32), (0.80, 0.30), (0.89, 0.28)):
        cv.mul(blur(poly([(x, 0.80), (x + 0.4, 0.80), (x + 0.4, 0.82), (x, 0.82)]), 0.004), 0.45)
        S(cv, line([(x, 0.80), (x, 0.80 - h)], 0.008), '#8a8e96', bv=0.003, gloss=0.5, sh=0.2, ol=0.4)
        pn = rect(x - 0.035, 0.80 - h - 0.02, x + 0.035, 0.80 - h * 0.35)
        S(cv, pn, '#d8b040', bv=0.006, gloss=0.6, sh=0.3)
        cv.mul(lines([((x - 0.035, y), (x + 0.035, y)) for y in np.arange(0.80 - h, 0.80 - h * 0.35, 0.025)] + [((x, 0.80 - h - 0.02), (x, 0.80 - h * 0.35))], 0.003) * pn, 0.35)
    S(cv, line([(0.40, 0.76), (0.62, 0.77)], 0.03), '#c8ccd2', bv=0.008, gloss=0.5, sh=0.3)
    S(cv, ell(0.40, 0.78, 0.17, 0.12) * band(-1, 0.78), '#eef0f2', bv=0.05, gloss=0.6, sh=0.45, depth=1.4)
    S(cv, ell(0.64, 0.785, 0.095, 0.07) * band(-1, 0.785), '#e6e8ec', bv=0.03, gloss=0.6, sh=0.45, depth=1.4)
    D(cv, rects([(0.33, 0.73, 0.36, 0.75), (0.39, 0.72, 0.42, 0.74), (0.45, 0.73, 0.48, 0.75)]), '#ffe09a', bv=0.002, gloss=0.8)
    S(cv, rect(0.20, 0.775, 0.76, 0.80), '#9a9ea6', bv=0.005, gloss=0.3, sh=0.3)
    return fin(cv, 'steel')


@reg()
def hz_polar_ice_claim_office():
    cv = Canvas(83015)
    K.interior(cv, '#1a1e26', '#3a4250')
    mp = rot(rect(0.10, 0.12, 0.84, 0.80), 6, 0.47, 0.46)
    S(cv, mp, '#e8e8e2', bv=0.008, gloss=0.15, sh=0.45)
    cv.mul(union(*[ring(0.42, 0.40, 0.06 * k, 0.045 * k, 0.004) for k in range(1, 7)]) * mp, 0.4)
    cv.over('#6a6a70', ell(0.42, 0.40, 0.05, 0.035) * 0.8)
    for (x, y) in ((0.15, 0.16), (0.80, 0.21), (0.12, 0.74)):
        S(cv, ell(x, y, 0.02), '#c8302a', bv=0.008, gloss=0.7, sh=0.35)
    tb = rot(rrect(0.36, 0.46, 0.92, 0.90, 0.03), -8, 0.64, 0.68)
    S(cv, tb, '#1a1c22', bv=0.012, gloss=0.6, sh=0.5)
    sc = rot(rrect(0.39, 0.49, 0.89, 0.87, 0.015), -8, 0.64, 0.68)
    cv.over('#0e2848', sc)
    cv.mul(union(*[ring(0.62, 0.68, 0.04 * k, 0.03 * k, 0.003) for k in range(1, 6)]) * sc, -0.6)
    blobs = ells([(0.58, 0.66, 0.06, 0.035), (0.70, 0.72, 0.05, 0.03), (0.54, 0.76, 0.04, 0.02), (0.76, 0.62, 0.03, 0.02)])
    cv.glow(blobs * sc, '#7fe0ff', 0.03, 0.7)
    cv.over('#9fe8ff', blobs * sc * 0.75)
    cv.add('#7fd0ff', blur(sc, 0.03) * 0.2)
    return fin(cv, 'steel')


@reg()
def hz_ice_prospector():
    cv = Canvas(83016)
    K.surface(cv, 'moon', 0.72, sky_body='earth', sky_pos=(0.80, 0.20, 0.075))
    cv.mul(blur(ell(0.50, 0.86, 0.22, 0.03), 0.02), 0.5)
    shuttle(cv, 0.48, 0.46, 0.66, ang=-10, d=1, emblem=em_ice)
    return fin(cv, 'jade')


@reg()
def hz_hq_lagrange_habitat():
    cv = Canvas(83018)
    K.space(cv, '#060a1e', nstars=50)
    K.planet(cv, 0.14, 0.84, 0.075, 'earth')
    K.planet(cv, 0.26, 0.90, 0.025, 'moon')
    cx, cy, ang = 0.53, 0.44, -14
    outer = rot(ell(cx, cy, 0.40, 0.21), ang, cx, cy)
    inner = rot(ell(cx, cy, 0.30, 0.13), ang, cx, cy)
    tor = sub(outer, inner)
    far = tor * rot(band(-1, cy), ang, cx, cy)
    near = tor * rot(band(cy, 2), ang, cx, cy)
    fields = C('#4caa3c') * (0.75 + 0.5 * (np.sin(XN * 90) > 0)[..., None] * 0.4)
    cv.over(np.clip(fields, 0, 1), far)
    cv.over('#c8b860', far * (np.sin(XN * 37 + YN * 20) > 0.6) * 0.5)
    cv.add('#fff4d0', far * 0.15)
    S(cv, rot(lines([((cx, cy), (cx + 0.31 * math.cos(math.radians(a)), cy + 0.14 * math.sin(math.radians(a)))) for a in (30, 150, 210, 330)], 0.01), ang, cx, cy),
      '#9aa4b0', bv=0.003, gloss=0.4, sh=0.2)
    S(cv, ell(cx, cy, 0.045), '#dfe4ea', bv=0.02, gloss=0.6, sh=0.3)
    S(cv, near, hgrad('#f2f4f6', '#8a929c', 0.2, 0.9), bv=0.03, gloss=0.6, sh=0.4, grad=0)
    cv.over('#5ab06a', near * rot(band(cy + 0.15, cy + 0.17), ang, cx, cy) * 0.8)
    S(cv, sub(outer, inner) * 0 + rot(ring(cx, cy, 0.30, 0.13, 0.012), ang, cx, cy) * rot(band(-1, cy), ang, cx, cy), '#6a7480', bv=0.003, sh=0, ol=0.3)
    return fin(cv, 'steel')


@reg()
def hz_habitat_outfitting_yard():
    cv = Canvas(83019)
    K.space(cv, '#070b1c', nstars=40)
    K.limb(cv, 'earth', 0.86, 0.9)
    fr = lines([((0.12, 0.30), (0.80, 0.30)), ((0.12, 0.70), (0.80, 0.70)), ((0.12, 0.30), (0.12, 0.70)), ((0.80, 0.30), (0.80, 0.70))] +
               [((x, 0.30), (x, 0.70)) for x in np.arange(0.20, 0.80, 0.12)] + [((x, 0.30), (x + 0.12, 0.70)) for x in np.arange(0.12, 0.70, 0.12)], 0.007)
    S(cv, fr * band(-1, 0.5), '#7a8290', bv=0.002, gloss=0.4, sh=0.2, ol=0.4)
    body_m = union(rect(0.18, 0.37, 0.70, 0.63), ell(0.18, 0.50, 0.04, 0.13))
    S(cv, body_m, vgrad('#f2f4f6', '#7a828e', 0.37, 0.63), bv=0.03, gloss=0.6, sh=0.35, grad=0)
    cv.mul(lines([((x, 0.37), (x, 0.63)) for x in np.arange(0.24, 0.70, 0.08)], 0.004) * body_m, 0.25)
    opn = ell(0.70, 0.50, 0.065, 0.13)
    cv.over('#1a1e18', opn)
    cv.over('#4cba3c', opn * union(*[band(0.40 + 0.04 * k, 0.415 + 0.04 * k) for k in range(6)]) * 0.9)
    cv.add('#fff0c0', opn * 0.25)
    S(cv, ring(0.70, 0.50, 0.065, 0.13, 0.012), '#c8ccd2', bv=0.004, gloss=0.5, sh=0.2)
    S(cv, fr * band(0.5, 2), '#8a929e', bv=0.002, gloss=0.4, sh=0.2, ol=0.4)
    for (x, y) in ((0.12, 0.30), (0.80, 0.30), (0.12, 0.70), (0.80, 0.70), (0.44, 0.30), (0.44, 0.70)):
        glowdot(cv, x, y, 0.008, '#ffd890', g=3, strength=0.9)
    return fin(cv, 'steel')


@reg()
def hz_habitat_agent():
    cv = Canvas(83020)
    K.space(cv, '#060a1e', nstars=60)
    K.ring_station(cv, 0.74, 0.25, 0.34, tilt=-12)
    shuttle(cv, 0.46, 0.62, 0.66, ang=-6, d=-1, emblem=em_ring)
    return fin(cv, 'jade')


@reg()
def hz_hq_outer_volatiles():
    cv = Canvas(83022)
    K.space(cv, '#080614', nstars=40)
    K.planet(cv, 0.62, 0.38, 0.33, 'titan')
    a0, a1 = (0.03, 0.74), (0.97, 0.56)
    P = lambda t, o=0.0: (a0[0] + (a1[0] - a0[0]) * t, a0[1] + (a1[1] - a0[1]) * t + o)
    S(cv, line([P(0.08), P(0.86)], 0.022), '#7a828e', bv=0.006, gloss=0.4, sh=0.35)
    S(cv, lines([(P(t, -0.02), P(t + 0.05, 0.02)) for t in np.arange(0.12, 0.80, 0.05)], 0.004), '#5a626e', bv=0, sh=0, ol=0.3)
    S(cv, rects([(P(0.18)[0] - 0.01, P(0.18)[1] - 0.10, P(0.18)[0] + 0.01, P(0.18)[1] - 0.02), (P(0.18)[0] - 0.01, P(0.18)[1] + 0.02, P(0.18)[0] + 0.01, P(0.18)[1] + 0.10)]),
      '#c84a2a', bv=0.003, gloss=0.3, sh=0.2)
    for t in (0.30, 0.42, 0.54, 0.66, 0.78):
        x, y = P(t)
        S(cv, ell(x, y, 0.058), '#eeeeea', bv=0.035, gloss=0.6, sh=0.4, depth=1.4)
        D(cv, ell(x, y, 0.058) * band(y - 0.008, y + 0.008), '#e88a2a', bv=0.002)
    xe, ye = P(0.06)
    cv.glow(ell(xe - 0.03, ye + 0.006, 0.03), '#9fd8ff', 0.05, 0.9)
    S(cv, poly([(xe + 0.04, ye - 0.035), (xe + 0.04, ye + 0.035), (xe - 0.02, ye + 0.05), (xe - 0.02, ye - 0.04)]), '#9aa2ae', bv=0.008, gloss=0.5, sh=0.3)
    xc, yc = P(0.9)
    S(cv, rrect(xc - 0.04, yc - 0.035, xc + 0.04, yc + 0.035, 0.012), '#dfe4ea', bv=0.012, gloss=0.6, sh=0.35)
    glowdot(cv, xc + 0.02, yc - 0.01, 0.005, '#ffe0a0', g=3)
    return fin(cv, 'copper')


@reg()
def hz_volatiles_bunkering_depot():
    cv = Canvas(83023)
    K.space(cv, '#070612', nstars=40)
    K.planet(cv, 0.84, 0.18, 0.06, 'saturn')
    sh_ = poly([(0.03, 0.14), (0.28, 0.08), (0.32, 0.88), (0.05, 0.93)])
    S(cv, sh_, hgrad('#e8d48a', '#a88a3a', 0.03, 0.32), bv=0.01, gloss=0.6, sh=0.3, grad=0)
    cv.mul(lines([((0.03 + 0.05 * k, 0.13 - 0.012 * k), (0.05 + 0.054 * k, 0.92 - 0.008 * k)) for k in range(6)], 0.003) * sh_, 0.25)
    S(cv, lines([((0.30, 0.30), (0.62, 0.40)), ((0.30, 0.66), (0.62, 0.56)), ((0.45, 0.30), (0.45, 0.72)), ((0.62, 0.30), (0.62, 0.72))], 0.012), '#8a909a', bv=0.004, gloss=0.4, sh=0.25)
    for (x, y, r) in ((0.48, 0.32, 0.10), (0.68, 0.36, 0.11), (0.50, 0.58, 0.12), (0.72, 0.62, 0.10), (0.60, 0.47, 0.09)):
        S(cv, ell(x, y, r), '#f2f2ee', bv=r * 0.6, gloss=0.6, sh=0.45, depth=1.4)
        D(cv, ell(x, y, r) * band(y + r * 0.1, y + r * 0.25), '#e88a2a', bv=0.002)
    S(cv, sline([(0.76, 0.66), (0.84, 0.74), (0.86, 0.80)], 0.014), '#9aa2ae', bv=0.004, gloss=0.5, sh=0.3)
    X.freighter(cv, 0.80, 0.86, 0.30, ang=-8, trim='#e88a2a')
    return fin(cv, 'copper')


@reg()
def hz_volatiles_broker():
    cv = Canvas(83024)
    K.space(cv, '#0a0612', nstars=50)
    K.planet(cv, 0.70, 0.36, 0.26, 'titan')
    shuttle(cv, 0.44, 0.64, 0.66, ang=-12, d=1, emblem=em_drop)
    return fin(cv, 'jade')


def hex_field(cv, region, r, col='#d8b040', gap='#3a2a10', squash=0.75):
    hx = []
    ys = np.arange(0.0, 1.0, r * 1.5 * squash)
    for j, y in enumerate(ys):
        for x in np.arange(-0.2, 1.2, r * 1.74):
            xx = x + (r * 0.87 if j % 2 else 0.0)
            px, py = int(round(_P.X0 + xx * U)), int(round(y * U))
            if 0 <= px < W and 0 <= py < H and region[py, px] > 0.5:
                hx.append([(xx + r * 0.9 * math.cos(math.radians(30 + 60 * k)), y + r * 0.9 * squash * math.sin(math.radians(30 + 60 * k))) for k in range(6)])
    cv.over(gap, region * 0.9)
    if hx:
        S(cv, polys(hx) * region, col, bv=r * 0.3, gloss=0.7, sh=0, ol=0.3, ow=0.003)


@reg()
def hz_hq_sunward_power():
    cv = Canvas(83026)
    K.space(cv, '#060818', nstars=40)
    sundisc(cv, 0.04, 0.05, 0.06, '#fffbe8', '#ffd060', reach=5, a=0.9)
    K.planet(cv, 0.82, 0.88, 0.22, 'earth')
    reg_ = poly([(0.10, 0.22), (0.62, 0.10), (0.76, 0.44), (0.22, 0.58)])
    cv.mul(blur(shift(reg_, 0.015, 0.02), 0.01), 0.5)
    hex_field(cv, reg_, 0.035)
    S(cv, sub(grow(reg_, 0.004), reg_), '#c8ccd4', bv=0.002, gloss=0.5, sh=0, ol=0.3)
    X.beam(cv, 0.47, 0.40, 0.74, 0.76, '#fff2b0', 0.03, 0.7)
    S(cv, ell(0.47, 0.40, 0.03), '#e8ecf0', bv=0.012, gloss=0.7, sh=0.3)
    return fin(cv, 'steel')


@reg()
def hz_power_beaming_exchange():
    cv = Canvas(83027)
    skyfill(cv, '#2a5a9a', '#cfe0ee', 0.50, clouds=0.2)
    ridge(cv, [(XL, 0.52), (0.3, 0.49), (0.7, 0.51), (XR, 0.48)], '#5a7a5a', bv=0.01, ol=0.2)
    ground(cv, 0.52, '#6a9a4a', tex=0.2)
    rows = []
    y, k = 0.55, 0
    while y < 1.02:
        t = (y - 0.52) / 0.5
        rows.append(((XL, y), (XR, y)))
        y += 0.02 + 0.06 * t
        k += 1
    S(cv, lines(rows, 0.012), '#c8ccd4', bv=0.004, gloss=0.6, sh=0.3, ol=0.35)
    cv.mul(lines([((0.5 + (x - 0.5) * 0.12, 0.52), (x, 1.05)) for x in np.arange(-0.6, 1.7, 0.08)], 0.004) * band(0.52, 1.1), 0.25)
    bm = poly([(0.56, -0.05), (0.64, -0.05), (0.66, 0.80), (0.38, 0.80)])
    cv.add('#fff6c0', blur(bm, 0.03) * 0.45)
    cv.add('#fffbe0', blur(line([(0.60, -0.05), (0.52, 0.80)], 0.02), 0.01) * 0.5)
    S(cv, rect(0.80, 0.46, 0.95, 0.58), '#eef0f2', bv=0.008, gloss=0.3, sh=0.4)
    D(cv, rects([(0.82, 0.50, 0.85, 0.53), (0.87, 0.50, 0.90, 0.53)]), '#3a5a8a', bv=0.002, gloss=0.6)
    S(cv, line([(0.92, 0.46), (0.92, 0.38)], 0.006), '#9aa2ae', bv=0, sh=0.2, ol=0.3)
    return fin(cv, 'steel')


@reg()
def hz_power_agent():
    cv = Canvas(83028)
    K.space(cv, '#100a06', nstars=25)
    K.rays(cv, 0.72, 0.30, '#fff0b0', n=16, strength=0.3, length=0.9)
    sundisc(cv, 0.72, 0.30, 0.15, '#fffbe8', '#ffb030', reach=3.2, a=0.95)
    shuttle(cv, 0.42, 0.64, 0.66, ang=-14, d=1, emblem=em_sun)
    return fin(cv, 'jade')


def hull_ribs(cv, x0, x1, cy, ry, n, col='#c8ccd6', w=0.008, plated=0.0):
    rx = (x1 - x0) / 2
    cx = (x0 + x1) / 2
    ribs = []
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / float(n)
        h = ry * math.sqrt(max(0.0, 1 - ((x - cx) / rx) ** 2) ** 0.6) if abs(x - cx) < rx else 0.0
        ribs.append(((x, cy - h), (x, cy + h)))
    rib = lines(ribs, w)
    strg = union(*[arc(cx, cy, rx, ry * f, 180, 360, w * 0.8) for f in (0.5, 1.0)], *[arc(cx, cy, rx, ry * f, 0, 180, w * 0.8) for f in (0.5, 1.0)])
    if plated:
        pm = ell(cx, cy, rx, ry) * hmask(x1 - (x1 - x0) * plated - 0.01, x1 - (x1 - x0) * plated + 0.01)
        S(cv, pm, '#e6e8ee', bv=ry * 0.4, gloss=0.6, sh=0.3, grad=0)
    S(cv, union(rib, strg), col, bv=0.003, gloss=0.5, sh=0.25, ol=0.4)


@reg()
def hz_hq_deep_space_shipwrights():
    cv = Canvas(83030)
    K.space(cv, '#0a0618', neb='#3a1a6a', nstars=50)
    fr = lines([((0.08, 0.22), (0.92, 0.22)), ((0.08, 0.78), (0.92, 0.78)), ((0.08, 0.22), (0.08, 0.78)), ((0.92, 0.22), (0.92, 0.78))] +
               [((x, 0.22), (x, 0.78)) for x in (0.29, 0.50, 0.71)] + [((x, 0.22), (x + 0.21, 0.78)) for x in (0.08, 0.29, 0.50, 0.71)], 0.008)
    S(cv, fr, '#7a7088', bv=0.003, gloss=0.4, sh=0.2, ol=0.4)
    hull_ribs(cv, 0.12, 0.88, 0.50, 0.17, 12, plated=0.35)
    for (x, y) in ((0.08, 0.22), (0.92, 0.22), (0.08, 0.78), (0.92, 0.78), (0.50, 0.22), (0.50, 0.78), (0.29, 0.78), (0.71, 0.22)):
        glowdot(cv, x, y, 0.008, '#ffd890', g=3, strength=0.9)
    for (x, y, a) in ((0.30, 0.30, 10), (0.66, 0.70, -15), (0.18, 0.66, 20)):
        S(cv, rot(rrect(x - 0.022, y - 0.012, x + 0.022, y + 0.012, 0.005), a, x, y), '#dcd8e4', bv=0.004, gloss=0.5, sh=0.2)
        glowdot(cv, x - 0.03, y, 0.004, '#bfe0ff', g=3)
    return fin(cv, 'violet')


@reg()
def hz_orbital_slipway():
    cv = Canvas(83031)
    K.space(cv, '#080618', neb='#2a1a5a', nstars=45)
    K.limb(cv, 'earth', 0.90, 0.9)
    S(cv, union(line([(0.06, 0.30), (0.66, 0.30)], 0.02), lines([((x, 0.30), (x - 0.03, 0.46)) for x in (0.14, 0.34, 0.54)], 0.012)), '#8a8296', bv=0.005, gloss=0.4, sh=0.3)
    cv.mul(lines([((x, 0.29), (x + 0.03, 0.31)) for x in np.arange(0.07, 0.66, 0.03)], 0.003), 0.3)
    hull_ribs(cv, 0.08, 0.60, 0.56, 0.10, 9, plated=0.45)
    S(cv, ell(0.70, 0.28, 0.035, 0.07), '#c8c4d4', bv=0.012, gloss=0.6, sh=0.3)
    film = poly([(0.70, 0.21), (0.70, 0.35), (1.0, 0.92), (1.08, 0.70)])
    cv.over(hgrad('#f8f8ff', '#c8b8ff', 0.7, 1.05), film * 0.92)
    cv.add('#ffffff', blur(line([(0.72, 0.24), (1.04, 0.74)], 0.01), 0.008) * film * 0.7)
    cv.glow(film, '#d8c8ff', 0.02, 0.3)
    return fin(cv, 'violet')


@reg()
def hz_shipwrights_agent():
    cv = Canvas(83032)
    K.space(cv, '#0a0618', neb='#3a1a6a', nstars=50)
    S(cv, lines([((0.58, 0.10), (0.94, 0.10)), ((0.58, 0.40), (0.94, 0.40)), ((0.58, 0.10), (0.58, 0.40)), ((0.94, 0.10), (0.94, 0.40)), ((0.58, 0.10), (0.76, 0.40)),
                 ((0.76, 0.10), (0.94, 0.40))], 0.006), '#7a7088', bv=0.002, gloss=0.4, sh=0.2, ol=0.35)
    hull_ribs(cv, 0.61, 0.91, 0.25, 0.07, 7, plated=0.4)
    shuttle(cv, 0.44, 0.64, 0.66, ang=-6, d=1, emblem=em_sail)
    return fin(cv, 'jade')


# ====================================================================== YP: Preparedness
def rain(cv, n, a=0.45, mask=None, col='#c8d0dc'):
    rng = cv.rng
    segs = []
    for _ in range(int(n * (XMAX - XMIN))):
        x, y = randx(rng), rng.random() * 1.1 - 0.05
        segs.append(((x, y), (x - 0.03, y + 0.09)))
    m = lines(segs, 0.004)
    cv.over(col, m * (1 if mask is None else mask) * a)


def brick_wall(cv, m, col='#9a4a34', mortar=0.3, bh=0.05, bw=0.12):
    S(cv, m, col, bv=0.0, gloss=0.0, sh=0.0, ol=0.0, grad=0.1)
    segs = [((XL, y), (XR, y)) for y in np.arange(0.0, 1.05, bh)]
    for r_, y in enumerate(np.arange(0.0, 1.05, bh)):
        segs += [((x + (bw / 2 if r_ % 2 else 0), y), (x + (bw / 2 if r_ % 2 else 0), y + bh)) for x in np.arange(XL, XR, bw)]
    cv.mul(lines(segs, 0.006) * m, mortar)
    texture(cv, m, 0.2, 40)


@reg()
def hz_preparedness_exposed():
    cv = Canvas(84001)
    skyfill(cv, '#2a2e3a', '#5a6270', 0.72, clouds=0.0)
    cl = ells([(0.08, 0.20, 0.20, 0.12), (0.32, 0.14, 0.22, 0.13), (0.58, 0.18, 0.24, 0.14), (0.84, 0.15, 0.22, 0.12), (0.45, 0.28, 0.30, 0.10)])
    S(cv, cl, vgrad('#4a505c', '#262a32', 0.02, 0.38), bv=0.05, gloss=0.1, sh=0.4, ol=0.3, grad=0)
    ground(cv, 0.74, '#4a4e44', tex=0.25)
    S(cv, rect(0.30, 0.53, 0.70, 0.82), '#8a4a3e', bv=0.012, gloss=0.15, sh=0.45)
    rf = poly([(0.24, 0.54), (0.5, 0.35), (0.76, 0.54)])
    S(cv, rf, '#4a5262', bv=0.014, gloss=0.2, sh=0.4)
    cv.mul(lines([((0.26 + 0.05 * k, 0.53), (0.5 + 0.0 * k, 0.36)) for k in range(0)] + [((0.28, y), (0.72, y)) for y in (0.44, 0.49)], 0.004) * rf, 0.3)
    S(cv, sline([(0.42, 0.40), (0.46, 0.45), (0.43, 0.48), (0.48, 0.53)], 0.012), '#16181e', bv=0, gloss=0, sh=0, ol=0.2)
    D(cv, rects([(0.57, 0.46, 0.61, 0.49), (0.36, 0.49, 0.40, 0.52)]), '#16181e', bv=0)
    cv.glow(rect(0.56, 0.60, 0.64, 0.68), '#ffc060', 0.03, 0.6)
    D(cv, rect(0.56, 0.60, 0.64, 0.68), '#ffd070', bv=0.004, gloss=0.5, ol=0.4)
    D(cv, rect(0.38, 0.64, 0.46, 0.82), '#2a1e18', bv=0.003, ol=0.4)
    cv.over('#7a8a9a', ells([(0.24, 0.90, 0.10, 0.02), (0.74, 0.93, 0.12, 0.022)]) * 0.5)
    rain(cv, 120, 0.4)
    return fin(cv, 'steel')


@reg()
def hz_preparedness_unready():
    cv = Canvas(84002)
    brick_wall(cv, band(-1, 0.80), '#9a4a34')
    cv.over('#b8664c', union(poly([(0.36, 0.30), (0.60, 0.30), (0.57, 0.60), (0.39, 0.60)]), arc(0.48, 0.30, 0.12, 0.10, 180, 360, 0.01)) * 0.55)
    S(cv, rect(0.46, 0.15, 0.50, 0.21), '#3a3a40', bv=0.006, gloss=0.5, sh=0.4)
    S(cv, sline([(0.48, 0.20), (0.48, 0.26), (0.50, 0.29), (0.53, 0.27), (0.53, 0.24)], 0.014), '#2a2a2e', bv=0.004, gloss=0.6, sh=0.45)
    ground(cv, 0.80, '#7a7a76', tex=0.2)
    cv.mul(lines([((XL, 0.86), (XR, 0.86)), ((XL, 0.94), (XR, 0.94))] + [((x, 0.80), (x - 0.04, 1.0)) for x in np.arange(0.0, 1.1, 0.16)], 0.004) * band(0.8, 1.1), 0.25)
    bk = rot(poly([(0.40, 0.72), (0.62, 0.72), (0.59, 0.96), (0.43, 0.96)]), 78, 0.52, 0.84)
    S(cv, bk, '#c8302a', bv=0.02, gloss=0.5, sh=0.45)
    S(cv, rot(ell(0.51, 0.72, 0.112, 0.03), 78, 0.52, 0.84), '#3a0e0c', bv=0.006, gloss=0.2, sh=0, ol=0.5)
    S(cv, rot(arc(0.51, 0.72, 0.11, 0.09, 180, 360, 0.01), 78, 0.52, 0.84), '#3a3a40', bv=0.003, gloss=0.5, sh=0.2)
    cv.over('#6a8aa8', ells([(0.30, 0.92, 0.12, 0.02)]) * 0.5)
    return fin(cv, 'steel')


@reg()
def hz_preparedness_watchful():
    cv = Canvas(84003)
    skyfill(cv, '#0e1a4a', '#4a5a9a', 0.82, clouds=0.12, cl='#8a9ad0')
    sparkles(cv, 25, 0.06, 0.05, 0.94, 0.45, '#e8ecff', 0.002, 0.004, 0.8, 0.3)
    ridge(cv, [(XL, 0.84), (0.2, 0.80), (0.5, 0.83), (0.8, 0.79), (XR, 0.82)], '#141a30', bv=0.006, ol=0.2, light=0.0)
    tw = poly([(0.40, 0.95), (0.60, 0.95), (0.56, 0.40), (0.44, 0.40)])
    S(cv, tw, '#5a5048', bv=0.016, gloss=0.15, sh=0.4)
    cv.mul(lines([((0.38, y), (0.62, y)) for y in np.arange(0.46, 0.95, 0.05)], 0.004) * tw, 0.35)
    S(cv, rect(0.40, 0.36, 0.60, 0.41), '#4a4038', bv=0.006, gloss=0.2, sh=0.3)
    S(cv, rects([(0.41, 0.24, 0.43, 0.37), (0.57, 0.24, 0.59, 0.37)]), '#4a4038', bv=0.004, gloss=0.2, sh=0.3)
    S(cv, poly([(0.36, 0.25), (0.5, 0.15), (0.64, 0.25)]), '#3a3230', bv=0.01, gloss=0.2, sh=0.35)
    cv.glow(ell(0.5, 0.31, 0.04), '#ffc860', 0.12, 0.95)
    S(cv, rrect(0.475, 0.28, 0.525, 0.345, 0.008), '#ffe8a0', bv=0.008, gloss=0.6, sh=0, ol=0.5)
    D(cv, rect(0.47, 0.27, 0.53, 0.285), '#2a2420', bv=0.002)
    cv.add('#ffc860', rmask(0.5, 0.31, 0.25) ** 2 * 0.25)
    return fin(cv, 'steel')


@reg()
def hz_preparedness_prepared():
    cv = Canvas(84004)
    cv.fill(vgrad('#f4f0e6', '#d8d2c4', 0, 1))
    texture(cv, band(-1, 1.1), 0.1, 20)
    S(cv, rect(0.08, 0.17, 0.92, 0.23), '#7a5434', bv=0.008, gloss=0.3, sh=0.4)
    for x in (0.31, 0.66):
        S(cv, sline([(x, 0.22), (x, 0.27), (x + 0.02, 0.29)], 0.012), '#3a3a40', bv=0.003, gloss=0.6, sh=0.3)
    S(cv, arc(0.31, 0.38, 0.13, 0.10, 180, 360, 0.012), '#5a5a62', bv=0.004, gloss=0.6, sh=0.35)
    bk = poly([(0.17, 0.38), (0.45, 0.38), (0.41, 0.72), (0.21, 0.72)])
    S(cv, bk, hgrad('#ee4a3a', '#a81e1a', 0.17, 0.45), bv=0.025, gloss=0.6, sh=0.45, grad=0)
    D(cv, rect(0.17, 0.375, 0.45, 0.40), '#f2c040', bv=0.004, gloss=0.8)
    D(cv, bk * band(0.52, 0.555), '#f6f2ea', bv=0.003)
    coil = union(*[ring(0.66, 0.52, rr, rr, 0.03) for rr in (0.07, 0.11, 0.15, 0.19)])
    S(cv, coil, '#e0d0a8', bv=0.012, gloss=0.3, sh=0.45)
    cv.mul(coil * np.clip((noise(cv.rng, 80, 1) - 0.5) * 2, 0, 1), 0.15)
    S(cv, union(rrect(0.645, 0.70, 0.675, 0.80, 0.008), poly([(0.648, 0.80), (0.672, 0.80), (0.666, 0.86), (0.654, 0.86)])), '#d8a840', bv=0.008, gloss=0.8, sh=0.35)
    return fin(cv, 'steel')


@reg()
def hz_preparedness_resilient():
    cv = Canvas(84005)
    skyfill(cv, '#5a9ad8', '#e0eef6', 0.62, clouds=0.25)
    ground(cv, 0.68, '#8a8a6a', tex=0.25)
    hs = rect(0.28, 0.46, 0.72, 0.80)
    S(cv, hs, '#c8b490', bv=0.012, gloss=0.15, sh=0.45)
    cv.mul(lines([((0.28, y), (0.72, y)) for y in np.arange(0.50, 0.80, 0.045)] + [((x + 0.04 * (int(y * 100) % 2), y), (x + 0.04 * (int(y * 100) % 2), y + 0.045)) for y in np.arange(0.46, 0.80, 0.045) for x in np.arange(0.30, 0.72, 0.09)], 0.004) * hs, 0.3)
    cv.mul(hs * band(0.71, 0.80), 0.25)
    S(cv, rect(0.60, 0.20, 0.65, 0.34), '#9a8a70', bv=0.006, gloss=0.2, sh=0.3)
    S(cv, poly([(0.22, 0.47), (0.5, 0.17), (0.78, 0.47)]), '#5a5a64', bv=0.016, gloss=0.25, sh=0.4)
    D(cv, rect(0.33, 0.55, 0.40, 0.63), '#3a4a5a', bv=0.003, gloss=0.5, ol=0.4)
    D(cv, rect(0.46, 0.60, 0.56, 0.80), '#5a3a22', bv=0.004, ol=0.4)
    for row, (y, n, x0) in enumerate(((0.80, 5, 0.40), (0.765, 4, 0.425))):
        S(cv, ells([(x0 + 0.05 * k, y, 0.03, 0.02) for k in range(n)]), '#d8c08a', bv=0.01, gloss=0.2, sh=0.4)
    wv = [(x, 0.86 + 0.012 * math.sin(x * 25)) for x in np.linspace(XL, XR, 50)]
    wat = poly(wv + [(XR, 1.1), (XL, 1.1)])
    cv.over(vgrad('#9ac8e8', '#5a92c0', 0.86, 1.0), wat * 0.85)
    cv.add('#ffffff', blur(line(wv, 0.006), 0.004) * 0.6)
    cv.add('#ffffff', wat * np.clip((noise(cv.rng, 40, 2) - 0.6) * 3, 0, 1) * 0.3)
    return fin(cv, 'steel')


def bell_m(cx, top, s):
    return union(spoly([(cx - s * 0.18, top + s * 0.1), (cx - s * 0.24, top + s * 0.5), (cx - s * 0.42, top + s * 0.8), (cx + s * 0.42, top + s * 0.8),
                        (cx + s * 0.24, top + s * 0.5), (cx + s * 0.18, top + s * 0.1), (cx, top)], 4),
                 ell(cx, top + s * 0.9, s * 0.1))


@reg()
def hz_preparedness_steadfast():
    cv = Canvas(84006)
    field(cv, '#2a3a4e', '#0a1018', tex=0.1)
    S(cv, ell(0.5, 0.52, 0.40), '#9ab0c8', bv=0.03, gloss=0.6, sh=0.45)
    S(cv, ell(0.5, 0.52, 0.35), rgrad(0.42, 0.42, 0.45, '#5a8ac0', '#2a4a78'), bv=0.03, gloss=0.4, sh=0, depth=-0.8)
    house = union(lines([((0.33, 0.56), (0.5, 0.42), (0.67, 0.56))], 0.035), lines([((0.37, 0.53), (0.37, 0.76), (0.63, 0.76), (0.63, 0.53))], 0.032),
                  rect(0.46, 0.64, 0.54, 0.76) - rect(0.475, 0.655, 0.525, 0.76))
    S(cv, np.clip(house, 0, 1), '#f6f8fa', bv=0.008, gloss=0.5, sh=0.3)
    S(cv, line([(0.43, 0.22), (0.57, 0.22)], 0.014), '#f6f8fa', bv=0.004, gloss=0.5, sh=0.3)
    S(cv, bell_m(0.5, 0.235, 0.15), '#f6f8fa', bv=0.02, gloss=0.6, sh=0.35)
    return fin(cv, 'steel')


@reg()
def hz_preparedness_unshakable():
    cv = Canvas(84007)
    cv.fill(vgrad('#0a1030', '#1a2450', 0, 1))
    cx, cy, r = 0.5, 0.54, 0.33
    inside = ell(cx, cy, r)
    out = 1 - inside
    cl = ells([(0.1, 0.12, 0.2, 0.1), (0.5, 0.06, 0.3, 0.08), (0.9, 0.14, 0.2, 0.1), (0.05, 0.6, 0.12, 0.2), (0.95, 0.62, 0.12, 0.2)])
    cv.over('#2a2e40', cl * out * 0.9)
    rain(cv, 140, 0.45, mask=out)
    for (x0, y0, x1, y1) in ((0.86, 0.10, 0.80, 0.30), (0.10, 0.20, 0.17, 0.42)):
        pts = [(x0, y0), ((x0 + x1) / 2 + 0.03, (y0 + y1) / 2), ((x0 + x1) / 2 - 0.02, (y0 + y1) / 2 + 0.03), (x1, y1)]
        cv.glow(line(pts, 0.008), '#c8d8ff', 0.02, 0.7)
        cv.over('#f4f8ff', line(pts, 0.008) * out)
    cv.over('#24346a', inside * 0.8)
    cv.add('#ffe8a0', rmask(cx, cy, r) * inside * 0.25)
    for (x, w, top) in ((0.40, 0.08, 0.40), (0.5, 0.09, 0.30), (0.60, 0.08, 0.44)):
        S(cv, union(rect(x - w / 2, top, x + w / 2, 0.80), ell(x, top, w / 2, 0.02)), '#f2f4f8', bv=0.012, gloss=0.5, sh=0.35)
        D(cv, rects([(x - w * 0.3, y, x + w * 0.3, y + 0.012) for y in np.arange(top + 0.04, 0.78, 0.04)]), '#a8c8f0', bv=0)
    S(cv, line([(0.5, 0.30), (0.5, 0.24)], 0.006), '#f2f4f8', bv=0, sh=0.2, ol=0.3)
    cv.mul(sub(rect(XL, 0.80, XR, 1.1), out), 0.0)
    cv.over('#1a2240', inside * band(0.80, 1.1))
    cv.glow(ring(cx, cy, r, r, 0.02), '#ffd870', 0.04, 0.9)
    S(cv, ring(cx, cy, r, r, 0.022), '#f6cc48', bv=0.008, gloss=0.8, sh=0.2)
    return fin(cv, 'steel')


@reg()
def hz_lifeboat_moorings():
    cv = Canvas(84008)
    K.space(cv, '#060a1a', nstars=40)
    K.limb(cv, 'earth', 0.92, 0.9, cx=0.85)
    S(cv, lines([((0.5, 0.5), (0.5 + 0.7 * math.cos(math.radians(a)), 0.5 + 0.7 * math.sin(math.radians(a)))) for a in (45, 135, 225, 315)], 0.03), '#5a606a', bv=0.006, gloss=0.4, sh=0.3)
    S(cv, ell(0.5, 0.5, 0.20), '#3a3e46', bv=0.04, gloss=0.4, sh=0.4)
    D(cv, union(ring(0.5, 0.5, 0.15, 0.15, 0.008), ring(0.5, 0.5, 0.09, 0.09, 0.008)), '#5a606a', bv=0.002)
    S(cv, ell(0.5, 0.5, 0.05), '#22252a', bv=0.01, gloss=0.4, sh=0)
    for k in range(6):
        a = math.radians(-90 + 60 * k)
        ca, sa = math.cos(a), math.sin(a)
        P = lambda rr, t: (0.5 + ca * rr - sa * t, 0.5 + sa * rr + ca * t)
        cap = union(poly([P(0.21, -0.02), P(0.21, 0.02), P(0.32, 0.055), P(0.32, -0.055)]), ellp(*P(0.325, 0.0), 0.022, 0.058, math.degrees(a)))
        S(cv, cap, '#f2f4f6', bv=0.012, gloss=0.6, sh=0.35)
        cv.glow(ell(*P(0.27, 0.0), 0.008), '#5aff7a', 0.02, 0.9)
        D(cv, ell(*P(0.27, 0.0), 0.009), '#7aff8a', bv=0.003, gloss=0.8)
    return fin(cv, 'steel')


@reg()
def hz_bulkhead_compartments():
    cv = Canvas(84009)
    K.space(cv, '#0a0818', nstars=40)
    x0, x1, y0, y1 = 0.10, 0.90, 0.32, 0.68
    S(cv, union(rect(x0, y0, x1, y1), ell(x0, 0.5, 0.05, 0.18), ell(x1, 0.5, 0.05, 0.18)), '#8a929e', bv=0.02, gloss=0.5, sh=0.45)
    segs = np.linspace(x0, x1, 6)
    for i in range(5):
        a, b = segs[i] + 0.022, segs[i + 1] - 0.022
        red = (i == 2)
        inner = rect(a, y0 + 0.035, b, y1 - 0.035)
        cv.over(vgrad('#ff6a5a', '#7a1a1a', y0, y1) if red else vgrad('#9ad8ff', '#2a5aa8', y0, y1), inner)
        if not red:
            cv.add('#ffffff', inner * band(y0 + 0.035, y0 + 0.06) * 0.4)
            S(cv, rect(a + 0.01, y1 - 0.075, b - 0.01, y1 - 0.045), '#5a7aa8', bv=0.003, gloss=0.3, sh=0.2)
    for x in segs:
        S(cv, rect(x - 0.022, y0 + 0.01, x + 0.022, y1 - 0.01), '#6a727e', bv=0.008, gloss=0.4, sh=0.3)
    for x in (segs[2], segs[3]):
        S(cv, ell(x, 0.5, 0.05, 0.075), '#9aa2ae', bv=0.012, gloss=0.6, sh=0.3)
        D(cv, union(ring(x, 0.5, 0.025, 0.04, 0.008), line([(x - 0.03, 0.5), (x + 0.03, 0.5)], 0.006), line([(x, 0.45), (x, 0.55)], 0.006)), '#4a525e', bv=0.002)
    S(cv, rects([(x0, y0 - 0.01, x1, y0 + 0.03), (x0, y1 - 0.03, x1, y1 + 0.01)]), '#b8c0ca', bv=0.008, gloss=0.6, sh=0.2)
    return fin(cv, 'violet')


@reg()
def hz_district_air_reserves():
    cv = Canvas(84010)
    cv.fill(vgrad('#a8522e', '#6a2e18', 0, 1))
    texture(cv, band(-1, 1.1), 0.35, 14, 3)
    cv.mul(lines([((XL, y + 0.03 * math.sin(y * 30)), (XR, y)) for y in np.arange(0.1, 0.9, 0.13)], 0.006), 0.3)
    al = rect(0.52, 0.30, 0.93, 0.86)
    S(cv, al, '#3a2418', bv=0.02, depth=-1.0, gloss=0, sh=0, ol=0.5)
    cv.add('#ffe0b0', al * vmask(0.86, 0.30) * 0.2)
    for x in (0.58, 0.67, 0.76, 0.85):
        S(cv, rrect(x - 0.035, 0.38, x + 0.035, 0.85, 0.03), hgrad('#e0f2fc', '#7aa8c8', x - 0.035, x + 0.035), bv=0.02, gloss=0.7, sh=0.4, grad=0)
        D(cv, rect(x - 0.035, 0.45, x + 0.035, 0.465), '#3a6a8a', bv=0)
        S(cv, rect(x - 0.01, 0.345, x + 0.01, 0.385), '#8a8e96', bv=0.004, gloss=0.6, sh=0.2)
    ground(cv, 0.86, '#7a3a20', tex=0.3)
    cx, cy = 0.29, 0.60
    S(cv, ell(cx, cy, 0.20), '#5a3a2a', bv=0.02, depth=-1.0, gloss=0, sh=0, ol=0.5)
    S(cv, ell(cx, cy, 0.17), '#a8b0ba', bv=0.03, gloss=0.6, sh=0.4)
    D(cv, union(*[ell(cx + 0.145 * math.cos(math.radians(a)), cy + 0.145 * math.sin(math.radians(a)), 0.01) for a in range(0, 360, 30)]), '#6a727e', bv=0.004, gloss=0.6)
    S(cv, union(ring(cx, cy, 0.07, 0.07, 0.016), *[line([(cx, cy), (cx + 0.07 * math.cos(math.radians(a)), cy + 0.07 * math.sin(math.radians(a)))], 0.012) for a in (0, 60, 120, 180, 240, 300)]),
      '#d8dce2', bv=0.006, gloss=0.7, sh=0.35)
    air = union(*[sline([(cx - 0.08, 0.30 + 0.035 * k), (cx - 0.02, 0.29 + 0.035 * k), (cx + 0.05, 0.30 + 0.035 * k), (cx + 0.07, 0.275 + 0.035 * k)], 0.014) for k in range(3)])
    cv.glow(air, '#5ae07a', 0.02, 0.5)
    S(cv, air, '#4ac860', bv=0.004, gloss=0.5, sh=0.2)
    return fin(cv, 'copper')


# ====================================================================== YS: specialists
@reg()
def hz_spec_envoy():
    cv = Canvas(85001)
    field(cv, '#b0a89a', '#5e574e', 0.5, 0.4, 0.85, tex=0.08)
    S(cv, line([(0.20, 1.02), (0.36, 0.10)], 0.018), '#7a5a34', bv=0.006, gloss=0.4, sh=0.35)
    S(cv, spoly([(0.32, 0.16), (0.37, 0.15), (0.355, 0.36), (0.31, 0.38), (0.30, 0.26)], 4), '#b82a26', bv=0.012, gloss=0.3, sh=0.3)
    D(cv, lines([((0.31, 0.22), (0.37, 0.24)), ((0.305, 0.30), (0.36, 0.32))], 0.008), '#f0c040', bv=0.002)
    S(cv, ell(0.365, 0.095, 0.016), '#e8c040', bv=0.006, gloss=0.7, sh=0.2)
    sk = '#d8a882'
    body(cv, (0.5, 0.47), (0.5, 1.00), 1.0, d=0,
         arms=([(0.33, 0.70), (0.43, 0.70)], [(0.67, 0.70), (0.57, 0.70)]),
         cloth='#1e3a8a', skin=sk, sleeve=0.95, head=(0.5, 0.38), sw=0.30, hw=0.28)
    D(cv, union(arc(0.5, 0.47, 0.11, 0.06, 0, 180, 0.012), line([(0.5, 0.53), (0.5, 1.0)], 0.01)), '#e8c040', bv=0.003, gloss=0.6)
    hd(cv, 0.5, 0.34, 0.085, sk, d=0, expr='calm', hair='short', hairc='#3a2a1c')
    lt = rect(0.39, 0.635, 0.61, 0.765)
    S(cv, lt, '#f4ecd6', bv=0.008, gloss=0.3, sh=0.4)
    cv.mul(lines([((0.39, 0.635), (0.5, 0.70)), ((0.61, 0.635), (0.5, 0.70))], 0.004) * lt, 0.35)
    S(cv, ell(0.5, 0.70, 0.032), '#b81e1e', bv=0.012, gloss=0.6, sh=0.3)
    S(cv, ells([(0.415, 0.70, 0.03, 0.032), (0.585, 0.70, 0.03, 0.032)]), sk, bv=0.01, gloss=0.25, sh=0.2, ol=0.45)
    return fin(cv, 'bronze')


@reg()
def hz_spec_athlete():
    cv = Canvas(85002)
    skyfill(cv, '#a8c8e8', '#eef4f8', 0.6, clouds=0.25)
    S(cv, rect(XL, 0.58, XR, 0.64), '#6a9a4a', bv=0.004, gloss=0.1, sh=0.2)
    trk = rect(XL, 0.64, XR, 1.1)
    cv.over(vgrad('#c4583a', '#8a3a24', 0.64, 1.0), trk)
    cv.over('#f4f0ea', lines([((XL, y), (XR, y)) for y in (0.70, 0.79, 0.91)], 0.006) * 0.9)
    cv.over('#ffffff', poly([(0.56, 0.64), (0.585, 0.64), (0.64, 1.05), (0.60, 1.05)]))
    sk = '#b8783e'
    b = body(cv, (0.49, 0.30), (0.45, 0.55), 0.74, d=1,
             arms=([(0.40, 0.40), (0.34, 0.47)], [(0.57, 0.37), (0.65, 0.31)]),
             legs=([(0.38, 0.70), (0.27, 0.80)], [(0.57, 0.65), (0.62, 0.83)]),
             cloth='#9a5e2c', skin=sk, legc=sk, shoe='#4a3020', sleeve=0, head=(0.505, 0.235),
             robe=[(0.39, 0.52), (0.52, 0.52), (0.54, 0.61), (0.38, 0.61)], robec='#7a4a24')
    hd(cv, 0.508, 0.23, 0.056, sk, d=1, expr='calm', hair='short', hairc='#2a1a10')
    laurel(cv, 0.505, 0.205, 0.058, 0.024, '#7ab040')
    motion(cv, [[(0.20, 0.36), (0.28, 0.36)], [(0.17, 0.46), (0.27, 0.46)], [(0.20, 0.56), (0.30, 0.56)]], '#ffffff', 0.006, 0.8)
    return fin(cv, 'bronze')


@reg()
def hz_spec_warden():
    cv = Canvas(85003)
    cv.fill(vgrad('#0e1a3a', '#050914', 0, 1))
    cv.add('#3a4a7a', blur(poly([(0.0, 1.0), (0.12, 1.0), (0.42, -0.1), (0.36, -0.1)]), 0.03) * 0.35)
    S(cv, rects([(XL, 0.80, 0.10, 1.1), (0.08, 0.86, 0.22, 1.1), (0.80, 0.84, 0.95, 1.1), (0.92, 0.78, XR, 1.1)]), '#121828', bv=0.004, gloss=0, sh=0, ol=0.2)
    sk = '#d8a882'
    lx, ly = 0.75, 0.40
    cv.add('#ffc860', rmask(lx, ly, 0.6) ** 2 * 0.55)
    b = body(cv, (0.44, 0.52), (0.44, 1.05), 1.0, d=1,
             arms=([(0.30, 0.74), (0.32, 0.96)], [(0.64, 0.68), (0.73, 0.47)]),
             cloth='#1c2a4a', skin=sk, sleeve=0.92, head=(0.45, 0.42), sw=0.30, hw=0.28)
    S(cv, spoly([(0.36, 0.53), (0.45, 0.50), (0.53, 0.53), (0.50, 0.59), (0.45, 0.555), (0.40, 0.59)], 4), '#24345a', bv=0.01, gloss=0.3, sh=0.2)
    S(cv, sline([(0.52, 0.56), (0.49, 0.66), (0.43, 0.74), (0.40, 0.80)], 0.008), '#e6e2d8', bv=0.002, gloss=0.4, sh=0.2, ol=0.35)
    S(cv, rrect(0.385, 0.79, 0.425, 0.815, 0.006), '#c8ccd2', bv=0.004, gloss=0.8, sh=0.2)
    hd(cv, 0.452, 0.40, 0.08, sk, d=1, expr='calm', hair='short', hairc='#3a2a1c', look=(1, -0.3))
    hm = union(ell(0.452, 0.335, 0.165, 0.035), ell(0.452, 0.325, 0.105, 0.085) * band(-1, 0.335))
    S(cv, hm, '#7a7e86', bv=0.02, gloss=0.6, sh=0.3)
    cv.over('#fafaf6', line([(0.405, 0.262), (0.424, 0.318), (0.447, 0.282), (0.470, 0.318), (0.489, 0.262)], 0.016, round_caps=False))
    S(cv, sline([(lx - 0.03, ly - 0.07), (lx, ly - 0.10), (lx + 0.03, ly - 0.07)], 0.008), '#3a3a40', bv=0.002, gloss=0.6, sh=0.2)
    cv.glow(rrect(lx - 0.045, ly - 0.07, lx + 0.045, ly + 0.06, 0.01), '#ffd070', 0.06, 0.9)
    S(cv, rrect(lx - 0.045, ly - 0.07, lx + 0.045, ly + 0.06, 0.01), '#ffe6a0', bv=0.012, gloss=0.6, sh=0.2)
    D(cv, union(rect(lx - 0.05, ly - 0.08, lx + 0.05, ly - 0.06), rect(lx - 0.05, ly + 0.05, lx + 0.05, ly + 0.07), rect(lx - 0.006, ly - 0.07, lx + 0.006, ly + 0.06)), '#3a3a40', bv=0.003, gloss=0.6)
    S(cv, ell(0.735, 0.475, 0.03), sk, bv=0.01, gloss=0.25, sh=0.2, ol=0.45)
    rim(cv, b['mask'], '#ffc060', 1.0, -0.3, 0.6, 0.012)
    return fin(cv, 'bronze')


# ==== END OF SCENES


def make_sheets(mode, keys, tag=None):
    """Contact sheets: 15 icons (3x nearest + true size + 32 px) or 9 splashes per sheet."""
    from PIL import Image, ImageDraw
    out = os.path.join(HERE, 'out')
    base = 'r8_faith_%s' % mode + ('_' + tag if tag else '')
    paths = []
    per, cols, cw, ch = (9, 3, 368, 262) if mode == 'splash' else (15, 5, 200, 280)
    for si in range(0, len(keys), per):
        chunk = keys[si:si + per]
        rows = (len(chunk) + cols - 1) // cols
        sh = Image.new('RGB', (cols * cw + 8, rows * ch + 8), (44, 44, 48))
        d = ImageDraw.Draw(sh)
        for i, k in enumerate(chunk):
            x, y = 8 + (i % cols) * cw, 8 + (i // cols) * ch
            if mode == 'splash':
                im = Image.open(os.path.join(out, 'splash', k + '.png')).convert('RGB')
                sh.paste(im.resize((360, 240), Image.LANCZOS), (x, y))
                d.text((x, y + 244), k[:52], fill=(215, 215, 215))
            else:
                im = Image.open(os.path.join(out, 'png', k + '.png')).convert('RGB')
                sh.paste(im.resize((192, 192), Image.NEAREST), (x, y))
                sh.paste(im, (x, y + 196))
                sh.paste(im.resize((32, 32), Image.LANCZOS), (x + 72, y + 196))
                d.text((x, y + 264), k[:30], fill=(215, 215, 215))
        p = os.path.join(out, '%s_%d.png' % (base, si // per + 1))
        sh.save(p)
        paths.append(p)
    return paths


if __name__ == '__main__':
    from multiprocessing import Pool
    import sheet as _sheet
    args = sys.argv[1:]
    only_sheet = '--sheet' in args
    args = [a for a in args if a != '--sheet']
    pool_keys = list(SPLASH) if MODE == 'splash' else list(ICONS.keys())
    keys = [k for k in args if k in pool_keys] or ([] if args else pool_keys)
    errs = []
    if not only_sheet and keys:
        with Pool(min(int(os.environ.get('R8_PROCS', '2')), len(keys))) as p:
            res = p.map(_sheet._work, [('icons_r8_faith', k, os.path.join(HERE, 'out')) for k in keys], chunksize=1)
        errs = [(k, e) for k, e in res if e]
        for k, e in errs:
            print('ERROR in', k, '\n', e)
        keys = [k for k, e in res if not e]
    for pth in make_sheets(MODE, keys, os.environ.get('SHEET_TAG') or None):
        print(pth)
    print('mode %s: ok %d, errors %d' % (MODE, len(keys), len(errs)))
    print('R8_FAITH_DONE')
