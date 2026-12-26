"""Round 17 "Mosaic" - batch FT (Atomic era, first half): 20 ordinary-building buttons, 7 World Wonders + 1 National
Wonder (Ministry of Information) - icon 64 + splash 720 x 480 from ONE scene each - of
content/r17/staging/FT/_work/art_FT.tsv. Painter r17-art8, 2026-12-19.

    python icons_r17_ft.py [ids] --procs 2                                                         -> out/r17_ft/icon
    $env:PAINT_MODE='splash'; python icons_r17_ft.py [ids] --procs 2; Remove-Item Env:PAINT_MODE   -> out/r17_ft/splash

House rules kept here: no text (equations, letters and leaflets are dashes and blocks), no flags of living states (the
Ministry's pole is bare, the treaty hall has drapes, not flags), no protected emblem (the casualty clearing station
carries NO cross), weapons as objects on ranges and plinths.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import lightpool, bez3                                     # noqa: F401
from icons_r11_wm import figure, blobm, tex, smoke                               # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
ERA = 'atomic'
CONC = '#c8c2b4'
PORTLAND = '#e8e2d2'


# ===================================================================================== helpers
def full(cv, col):
    """Fill the whole picture (all modes) with a colour or gradient."""
    cv.over(col, band(-1, 2))


def sandbags(cv, x0, x1, base, rows=3, h=0.045, col='#c8b48a'):
    """A wall of sandbags laid in courses, x0..x1, standing on base."""
    for r in range(rows):
        y = base - h * (r + 0.5)
        w = h * 2.0
        off = (r % 2) * w * 0.5
        bags = [ell(x, y, w * 0.54, h * 0.58) for x in np.arange(x0 + off + w / 2, x1 - w * 0.3, w)]
        if bags:
            S(cv, union(*bags), vgrad(lighten(col, 0.1), darken(col, 0.22), y - h * 0.6, y + h * 0.6), bv=h * 0.3, gl=0.2, sh=0.3, ol=0.5)


def lattice_tower(cv, x, base, top, w0, w1, col='#3a3e46', lw=None, n=None):
    """A tapering steel lattice mast (two legs, rungs and a zig-zag web)."""
    n = n or max(4, int((base - top) / max(w0 * 0.9, 0.02)))
    lw = lw or mw(0.012, 0.004)
    segs = [((x - w0 / 2, base), (x - w1 / 2, top)), ((x + w0 / 2, base), (x + w1 / 2, top))]
    for i in range(n + 1):
        t = i / n
        y = base + (top - base) * t
        w = w0 + (w1 - w0) * t
        segs.append(((x - w / 2, y), (x + w / 2, y)))
        if i < n:
            t2 = (i + 1) / n
            y2 = base + (top - base) * t2
            w2 = w0 + (w1 - w0) * t2
            a, b = ((x - w / 2, y), (x + w2 / 2, y2)) if i % 2 else ((x + w / 2, y), (x - w2 / 2, y2))
            segs.append((a, b))
    thin(cv, lines(segs, lw), col, sh=0.25, ol=0.5)


def gauge(cv, cx, cy, r, ang=-30, face='#f4f0e2', rim=BRASS):
    S(cv, ell(cx, cy, r), rim, bv=r * 0.25, gl=0.8, sh=0.4)
    S(cv, ell(cx, cy, r * 0.82), face, bv=r * 0.1, gl=0.3, sh=0, ol=0.4)
    cv.over('#3a3a3a', lines([((cx + r * 0.6 * math.cos(math.radians(a)), cy + r * 0.6 * math.sin(math.radians(a))),
                               (cx + r * 0.74 * math.cos(math.radians(a)), cy + r * 0.74 * math.sin(math.radians(a)))) for a in range(135, 406, 30)], mw(0.008, 0.003)))
    cv.over('#c83a2a', arc(cx, cy, r * 0.67, r * 0.67, 345, 405, mw(0.014, 0.005)) * 0.8)
    a = math.radians(ang)
    S(cv, taper([(cx, cy), (cx + r * 0.66 * math.cos(a), cy + r * 0.66 * math.sin(a))], r * 0.14, r * 0.04), '#1a1a1a', bv=0.003, gl=0.3, sh=0.2)
    S(cv, ell(cx, cy, r * 0.09), '#3a3a3a', bv=0.004, gl=0.6, sh=0)


def flask_closed(cv, cx, base, s, glass='#cfe8f0', stopper='#8a4a2a', liquid=None):
    """A stoppered conical laboratory flask standing on base, height s."""
    neck_w, body_w = s * 0.11, s * 0.40
    m = union(poly([(cx - neck_w, base - s * 0.72), (cx + neck_w, base - s * 0.72), (cx + body_w, base - s * 0.06), (cx - body_w, base - s * 0.06)]),
              rrect(cx - body_w, base - s * 0.14, cx + body_w, base, s * 0.06), rect(cx - neck_w, base - s * 0.90, cx + neck_w, base - s * 0.70))
    cv.over(glass, m * 0.55)
    if liquid:
        cv.over(liquid, m * band(base - s * 0.28, 9) * 0.8)
    cv.over('#ffffff', line([(cx - body_w * 0.55, base - s * 0.16), (cx - neck_w * 0.6, base - s * 0.62)], mw(0.016, 0.006)) * 0.55)
    cv.shape(m, glass, bevel=0, depth=1, gloss=0, shadow=0.3, outline=0.6, ow=mw(0.012, 0.004))
    cv.over(glass, m * 0.35)
    cv.add('#ffffff', line([(cx - body_w * 0.55, base - s * 0.16), (cx - neck_w * 0.6, base - s * 0.62)], mw(0.014, 0.005)) * 0.5)
    S(cv, rrect(cx - neck_w * 1.25, base - s * 1.02, cx + neck_w * 1.25, base - s * 0.86, s * 0.03), stopper, bv=s * 0.03, gl=0.4, sh=0.2)
    S(cv, rect(cx - neck_w * 1.4, base - s * 0.90, cx + neck_w * 1.4, base - s * 0.86), '#b02a24', bv=0.004, gl=0.5, sh=0.1)


def biplane(cv, cx, cy, s, d=1, col='#f0c020', trim='#2a2a2a', ang=0):
    """A biplane in flight, side view (s = length): fuselage, two wings with struts, tail, fixed wheels."""
    R_ = (lambda m: rot(m, ang, cx, cy)) if ang else (lambda m: m)
    X = lambda t: cx + d * s * t
    thin(cv, R_(lines([((X(0.04), cy - s * 0.04), (X(0.04), cy - s * 0.26)), ((X(0.20), cy - s * 0.04), (X(0.20), cy - s * 0.26)),
                       ((X(0.16), cy + s * 0.20), (X(0.10), cy + s * 0.04)), ((X(0.16), cy + s * 0.20), (X(0.24), cy + s * 0.04))], mw(0.010, 0.004))), trim, sh=0.1)
    S(cv, R_(poly([(X(0.44), cy - s * 0.10), (X(0.46), cy + s * 0.04), (X(-0.36), cy + s * 0.04), (X(-0.48), cy - s * 0.02), (X(-0.40), cy - s * 0.07), (X(0.06), cy - s * 0.11)])),
      vgrad(lighten(col, 0.2), darken(col, 0.25), cy - s * 0.11, cy + s * 0.05), bv=0.008, gl=0.5, sh=0.3)
    S(cv, R_(poly([(X(-0.36), cy - s * 0.04), (X(-0.44), cy - s * 0.22), (X(-0.50), cy - s * 0.22), (X(-0.47), cy - s * 0.01)])), col, bv=0.006, gl=0.4, sh=0.2)
    for (y, a, b) in ((-0.27, -0.08, 0.30), (-0.03, -0.04, 0.28)):
        lo, hi = sorted((X(a), X(b)))
        S(cv, R_(rrect(lo, cy + s * y - s * 0.03, hi, cy + s * y + s * 0.03, s * 0.025)), lighten(col, 0.1), bv=0.005, gl=0.5, sh=0.25)
    D(cv, R_(ell(X(0.08), cy - s * 0.12, s * 0.05, s * 0.03)), '#2a2a2a')
    S(cv, R_(ell(X(0.47), cy - s * 0.03, s * 0.02, s * 0.15)), '#5a5a5a', bv=0.003, gl=0.4, sh=0.1)
    for x in (X(0.12), X(0.22)):
        S(cv, R_(ell(x, cy + s * 0.21, s * 0.045, s * 0.045)), '#2a2a2a', bv=0.006, gl=0.3, sh=0.2)


def rhomboid_tank(cv, cx, cy, L, ang=0, d=1, col='#6a6a4a'):
    """A First World War rhomboid tank (tracks running right round the hull, side sponson with a short gun), side view,
    centred at (cx, cy), length L, tilted ang degrees (positive = nose up when d = 1)."""
    R_ = lambda m: rot(m, ang * d, cx, cy)
    X = lambda t: cx + d * L * t
    h = L * 0.42
    outer = poly([(X(-0.50), cy + h * 0.10), (X(-0.42), cy - h * 0.48), (X(0.22), cy - h * 0.50), (X(0.50), cy - h * 0.02), (X(0.30), cy + h * 0.50), (X(-0.40), cy + h * 0.50)])
    S(cv, R_(outer), '#3a3428', bv=0.012, gl=0.3, sh=0.4, ol=0.6)
    cv.over('#5a5240', R_(lines([((X(t), cy - h * 0.50), (X(t), cy - h * 0.40)) for t in np.arange(-0.40, 0.22, 0.05)] +
                                 [((X(t), cy + h * 0.40), (X(t), cy + h * 0.50)) for t in np.arange(-0.38, 0.30, 0.05)], mw(0.010, 0.004))) * 0.9)
    inner = poly([(X(-0.42), cy + h * 0.06), (X(-0.36), cy - h * 0.36), (X(0.18), cy - h * 0.38), (X(0.40), cy - h * 0.02), (X(0.24), cy + h * 0.38), (X(-0.34), cy + h * 0.38)])
    S(cv, R_(inner), vgrad(lighten(col, 0.15), darken(col, 0.25), cy - h * 0.4, cy + h * 0.4), bv=0.008, gl=0.3, sh=0.2, ol=0.5)
    cv.over(darken(col, 0.45), R_(ells([(X(t), cy + h * s_, L * 0.008, L * 0.008) for t in np.arange(-0.30, 0.22, 0.08) for s_ in (-0.30, 0.30)])) * 0.9)
    sp = rrect(min(X(-0.14), X(0.10)), cy - h * 0.10, max(X(-0.14), X(0.10)), cy + h * 0.26, L * 0.03)
    S(cv, R_(sp), darken(col, 0.08), bv=0.008, gl=0.3, sh=0.3)
    S(cv, R_(rect(min(X(0.08), X(0.26)), cy + h * 0.04, max(X(0.08), X(0.26)), cy + h * 0.10)), '#2a2a26', bv=0.004, gl=0.4, sh=0.2)
    S(cv, R_(rect(min(X(-0.22), X(0.02)), cy - h * 0.66, max(X(-0.22), X(0.02)), cy - h * 0.48)), darken(col, 0.05), bv=0.006, gl=0.3, sh=0.25)


def tank(cv, cx, base, L, d=1, col='#6a6e4a'):
    """A Second World War tank in side view (no markings)."""
    X = lambda t: cx + d * t * L
    S(cv, rrect(min(X(-0.48), X(0.48)), base - L * 0.18, max(X(-0.48), X(0.48)), base, L * 0.09), '#2e2c28', bv=0.01, gl=0.4, sh=0.4)
    for t in np.linspace(-0.38, 0.38, 6):
        wheel(cv, X(t), base - L * 0.08, L * 0.065, col='#5a5448', spokes=0, hub='#2a2a2a')
    S(cv, poly([(X(-0.50), base - L * 0.17), (X(-0.46), base - L * 0.32), (X(0.38), base - L * 0.32), (X(0.52), base - L * 0.22), (X(0.48), base - L * 0.17)]),
      vgrad(lighten(col, 0.15), darken(col, 0.25), base - L * 0.32, base - L * 0.17), bv=0.012, gl=0.4, sh=0.35)
    S(cv, poly([(X(-0.24), base - L * 0.32), (X(-0.20), base - L * 0.48), (X(0.16), base - L * 0.48), (X(0.22), base - L * 0.32)]), vgrad(lighten(col, 0.2), darken(col, 0.2), base - L * 0.48, base - L * 0.32), bv=0.012, gl=0.45, sh=0.35)
    S(cv, rect(min(X(0.20), X(0.66)), base - L * 0.43, max(X(0.20), X(0.66)), base - L * 0.39), darken(col, 0.35), bv=0.004, gl=0.5, sh=0.3)


def barrage_balloon(cv, x, y, s, col='#b8bcc0'):
    S(cv, union(ell(x, y, s * 0.5, s * 0.2), ell(x - s * 0.1, y, s * 0.42, s * 0.22)), vgrad(lighten(col, 0.25), darken(col, 0.25), y - s * 0.22, y + s * 0.22), bv=s * 0.1, gl=0.6, sh=0.2)
    for dy in (-1, 1):
        S(cv, ell(x - s * 0.44, y + dy * s * 0.14, s * 0.12, s * 0.07), darken(col, 0.1), bv=s * 0.03, gl=0.4, sh=0.1)
    S(cv, ell(x - s * 0.46, y, s * 0.12, s * 0.05), darken(col, 0.1), bv=s * 0.03, gl=0.4, sh=0.1)
    cv.over('#4a4a4a', line([(x, y + s * 0.2), (x + s * 0.3, y + s * 2.6)], mw(0.006, 0.0018)) * 0.6)


def iceberg(cv, pts, col='#eef6fc'):
    m = poly(pts)
    y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
    S(cv, m, vgrad('#ffffff', '#9ec0d8', y0, y1), bv=0.02, gl=0.6, sh=0.35)
    xs = [p[0] for p in pts]
    cv.mul(blur(poly([(max(xs) - (max(xs) - min(xs)) * 0.35, y0), (max(xs) + 0.05, y0), (max(xs) + 0.05, y1), (max(xs) - (max(xs) - min(xs)) * 0.55, y1)]), 0.03) * m, 0.25)
    return m


def cutter(cv, cx, wl, L, d=1, hull='#f2f2ee', funnel='#d8b060'):
    """A 1920s-30s patrol cutter in side view: white hull and upperworks, one buff funnel, two masts."""
    X = lambda t: cx + d * L * t
    hh = L * 0.10
    S(cv, poly([(X(-0.48), wl - hh * 0.9), (X(0.50), wl - hh * 1.35), (X(0.42), wl + hh * 0.4), (X(-0.44), wl + hh * 0.4)]),
      vgrad('#ffffff', darken(hull, 0.18), wl - hh * 1.3, wl + hh * 0.4), bv=0.008, gl=0.5, sh=0.2)
    D(cv, poly([(X(-0.46), wl + hh * 0.05), (X(0.46), wl + hh * 0.05), (X(0.42), wl + hh * 0.4), (X(-0.44), wl + hh * 0.4)]), '#2a2a2e')
    top = wl - hh * 1.0
    S(cv, rect(min(X(-0.22), X(0.20)), top - hh * 0.9, max(X(-0.22), X(0.20)), top + 0.002), hull, bv=0.005, gl=0.4, sh=0.2)
    S(cv, rect(min(X(0.06), X(0.20)), top - hh * 1.7, max(X(0.06), X(0.20)), top - hh * 0.85), hull, bv=0.004, gl=0.4, sh=0.2)
    D(cv, rect(min(X(0.08), X(0.19)), top - hh * 1.5, max(X(0.08), X(0.19)), top - hh * 1.25), '#2a3a4a')
    D(cv, ells([(X(t), top - hh * 0.45, L * 0.008, L * 0.008) for t in np.arange(-0.18, 0.04, 0.045)]), '#2a3a4a')
    S(cv, poly([(X(-0.09), top - hh * 0.9), (X(-0.01), top - hh * 0.9), (X(-0.02), top - hh * 2.4), (X(-0.10), top - hh * 2.4)]), funnel, bv=0.005, gl=0.4, sh=0.2)
    D(cv, rect(min(X(-0.10), X(-0.02)), top - hh * 2.4, max(X(-0.10), X(-0.02)), top - hh * 2.1), '#1a1a1a')
    for t, hm in ((0.30, 3.6), (-0.32, 2.8)):
        thin(cv, line([(X(t), top - hh * 0.2), (X(t), top - hh * hm)], mw(0.010, 0.003)), '#5a5048', sh=0.1)
    cv.add('#ffffff', blur(rect(cx - L * 0.55, wl + hh * 0.35, cx + L * 0.55, wl + hh * 0.6), 0.008) * 0.4)


def horn(cv, x, y, s, d=1, col='#e8eaec'):
    """A microwave horn antenna on its mount: a flaring square horn with a dark mouth facing d (side view)."""
    X = lambda t: x + d * s * t
    S(cv, poly([(X(-0.10), y - s * 0.10), (X(0.55), y - s * 0.34), (X(0.55), y + s * 0.34), (X(-0.10), y + s * 0.10)]), vgrad(lighten(col, 0.1), darken(col, 0.3), y - s * 0.34, y + s * 0.34), bv=0.008, gl=0.5, sh=0.3)
    S(cv, ell(X(0.56), y, s * 0.07, s * 0.34), '#2a2e36', bv=0.004, gl=0.3, sh=0.1, ol=0.5)
    S(cv, rect(min(X(-0.22), X(-0.06)), y - s * 0.07, max(X(-0.22), X(-0.06)), y + s * 0.07), '#7a8088', bv=0.004, gl=0.4, sh=0.2)


def chalet(cv, cx, base, w, h, col, roof='#c84a3a'):
    S(cv, rect(cx - w / 2, base - h, cx + w / 2, base), vgrad(lighten(col, 0.08), darken(col, 0.15), base - h, base), bv=0.006, gl=0.2, sh=0.3)
    S(cv, poly([(cx - w * 0.62, base - h + 0.004), (cx, base - h - w * 0.42), (cx + w * 0.62, base - h + 0.004)]), roof, bv=0.006, gl=0.3, sh=0.3)
    D(cv, rect(cx - w * 0.14, base - h * 0.62, cx + w * 0.14, base), '#3a2a24', depth=-1)
    D(cv, rect(cx + w * 0.22, base - h * 0.7, cx + w * 0.42, base - h * 0.38), '#8ac0e0', depth=-1)


def gasmask(cv, P, s, d=1, col='#3a3c34'):
    """Over a figure's head: a full-face respirator with two round eyepieces and a filter canister."""
    hx, hy = P['h']
    S(cv, ell(hx + d * s * 0.01, hy, s * 0.08, s * 0.09), col, bv=s * 0.02, gl=0.4, sh=0, ol=0.5)
    cv.over('#cfe0e8', ells([(hx + d * s * 0.03, hy - s * 0.02, s * 0.022, s * 0.022), (hx + d * s * 0.065, hy - s * 0.02, s * 0.016, s * 0.022)]) * 0.9)
    S(cv, ell(hx + d * s * 0.07, hy + s * 0.06, s * 0.035, s * 0.03), '#5a5c50', bv=s * 0.01, gl=0.4, sh=0, ol=0.5)


def leaflets(cv, x0, x1, y, n, col='#f2eee0', ink='#4a4a4a', s=0.08):
    """Sheets pegged to a sagging line from x0 to x1 at y (dashed print, no text)."""
    pts = [(x0 + (x1 - x0) * t, y + 0.03 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 20)]
    thin(cv, line(pts, mw(0.006, 0.002)), '#d8d0b8', sh=0.1, ol=0.3)
    for i in range(n):
        t = (i + 0.5) / n
        x, yy = x0 + (x1 - x0) * t, y + 0.03 * math.sin(math.pi * t)
        w = s * 0.7
        S(cv, rect(x - w / 2, yy, x + w / 2, yy + s), vgrad(col, darken(col, 0.12), yy, yy + s), bv=0.003, gl=0.2, sh=0.3, ol=0.5)
        cv.over(ink, lines([((x - w * 0.36, yy + s * (0.22 + 0.13 * k)), (x + w * (0.36 if k % 2 == 0 else 0.1), yy + s * (0.22 + 0.13 * k))) for k in range(5)], mw(0.008, 0.003)) * 0.6)
        S(cv, rect(x - w * 0.08, yy - s * 0.08, x + w * 0.08, yy + s * 0.06), '#8a6a3a', bv=0.002, sh=0, ol=0.4)


# ===================================================================================== World / National Wonders
def _unite_splash(cv):
    for (x, b_, h) in ((-0.20, 0.97, 0.20), (-0.08, 0.99, 0.16), (1.08, 0.98, 0.18), (1.20, 0.96, 0.22)):
        S(cv, blobm(x, b_ - h * 0.75, h * 0.45, h * 0.42, cv.rng, 0.25, 9), vgrad('#5a9a4a', '#2a5a2a', b_ - h, b_), bv=0.012, gl=0.2, sh=0.3)
    for i, x in enumerate((0.10, 0.30, 0.62, 0.86)):
        figure(cv, x, 0.98, 0.13, d=1 if i % 2 else -1, pose='walk', coat=('#2a4a7a', '#c84a3a', '#e8dcc0', '#3a6a4a')[i], skin=SKINS[1 + i % 3])


@wonder('atomic', 'town', tod='noon', horizon=0.70, ground='#8ab060', people='none', clouds=0.15, splash=_unite_splash)
def hz_unite_d_habitation(cv):
    """Le Corbusier's slab in Marseille: raw concrete on tapering pilotis, the loggia grid with coloured side walls,
    the roof terrace with its funnel-shaped ventilation stack."""
    if not ICON:
        K.mountains(cv, 0.66, '#a8b0b8', n=4, height=0.14, snow=False)
        park = band(0.70, 1.02)
        cv.over(vgrad('#8ab060', '#5a8a3a', 0.70, 1.0), park)
    x0, x1 = (0.06, 0.94) if ICON else (-0.12, 1.12)
    top, bot = (0.36, 0.70) if ICON else (0.24, 0.62)
    piers = 0.86 if ICON else 0.80
    n = 5 if ICON else 9
    for i in range(n):                                                     # the tapering pilotis
        x = x0 + (x1 - x0) * (i + 0.5) / n
        w0, w1 = (0.036, 0.016) if ICON else (0.026, 0.012)
        S(cv, poly([(x - w0, bot), (x + w0, bot), (x + w1, piers), (x - w1, piers)]), hgrad('#d8d2c4', '#8a8478', x - w0, x + w0), bv=0.006, gl=0.2, sh=0.35)
    cv.mul(blur(rect(x0, bot, x1, bot + 0.05), 0.02), 0.35)
    S(cv, rect(x0, top, x1, bot), vgrad('#d8d2c4', '#a8a296', top, bot), bv=0.008, gl=0.15, sh=0.4)
    tex(cv, rect(x0, top, x1, bot), 0.15, 40)
    cols_ = ('#d83a2a', '#f0c030', '#2a6ab8', '#4a9a4a', '#f2f0e8')
    nc, nr = (7, 5) if ICON else (24, 8)
    gw, gh = (x1 - x0 - 0.02) / nc, (bot - top - 0.03) / nr
    k = 0
    for r in range(nr):
        for c in range(nc):
            cx0, cy0 = x0 + 0.01 + c * gw, top + 0.015 + r * gh
            D(cv, rect(cx0 + gw * 0.10, cy0 + gh * 0.12, cx0 + gw * 0.92, cy0 + gh * 0.88), '#2a2824', depth=-1)
            cv.over(cols_[(c * 3 + r * 2) % 5], rect(cx0 + gw * 0.10, cy0 + gh * 0.12, cx0 + gw * 0.34, cy0 + gh * 0.88) * 0.95)
            k += 1
    cv.over('#e8e2d6', lines([((x0, top + 0.015 + r * gh + gh * 0.88), (x1, top + 0.015 + r * gh + gh * 0.88)) for r in range(nr)], mw(0.012, 0.004)) * 0.9)
    S(cv, rect(x0 - 0.004, top - 0.02, x1 + 0.004, top + 0.004), '#d0cabc', bv=0.004, gl=0.2, sh=0.25)
    sx = x0 + (x1 - x0) * (0.74 if ICON else 0.62)                         # the roof terrace: funnel stack, gym vault
    S(cv, poly([(sx - 0.05, top - 0.02), (sx + 0.05, top - 0.02), (sx + 0.075, top - 0.20), (sx - 0.035, top - 0.20)]), hgrad('#e0dace', '#8a8478', sx - 0.05, sx + 0.08), bv=0.012, gl=0.3, sh=0.35)
    S(cv, ell(sx + 0.02, top - 0.20, 0.056, 0.016), '#6a665e', bv=0.004, sh=0.1)
    gx = x0 + (x1 - x0) * (0.40 if ICON else 0.30)
    S(cv, ell(gx, top - 0.02, 0.09 if ICON else 0.08, 0.06) * band(-9, top - 0.02), vgrad('#e4ded2', '#a8a296', top - 0.08, top), bv=0.01, gl=0.3, sh=0.3)
    if not ICON:
        cv.over('#a87a5a', rect(x0 + 0.02, top - 0.035, x1 - 0.02, top - 0.022) * 0.8)       # the running track's parapet
        S(cv, rect(x1 - 0.20, top - 0.10, x1 - 0.06, top - 0.02), '#d8d2c4', bv=0.006, gl=0.2, sh=0.3)


def _moi_splash(cv):
    for (x, y, s) in ((-0.16, 0.12, 0.13), (0.10, 0.06, 0.09), (0.94, 0.10, 0.11), (1.16, 0.20, 0.14)):
        barrage_balloon(cv, x, y, s)
    leaflets(cv, -0.22, 0.06, 0.66, 4, col='#e8d8b0', ink='#8a2a1e', s=0.07)
    sandbags(cv, 0.40, 0.60, 0.95, rows=3, h=0.035)
    for i, x in enumerate((0.30, 0.68, 0.80)):
        figure(cv, x, 0.96, 0.14, d=1 if i == 0 else -1, pose='walk', coat=('#3a3a40', '#5a4a3a', '#4a5040')[i], hat='bowler' if i != 2 else 'hair', skin=SKINS[1])


@wonder('atomic', 'city', tod='storm', horizon=0.80, ground='#8a8a86', people='none', clouds=0.4, national=True, splash=_moi_splash)
def hz_ministry_of_information(cv):
    """Senate House, Bloomsbury: the stepped Portland-stone tower, seen from below in a grey wartime sky."""
    if ICON:
        cv.over(vgrad('#6a7480', '#b8bec4', 0.0, 0.9), band(-1, 0.96))
        tiers = [(0.86, 0.98, 0.62), (0.64, 0.62, 0.44), (0.46, 0.44, 0.28), (0.30, 0.28, 0.16)]   # (width, base, top)
        cx = 0.52
    else:
        far_town(cv, 0.80, '#7a7a80', 6, modern=False)
        for (xa, xb) in ((-0.26, 0.20), (0.80, 1.26)):                       # the long side wings
            S(cv, rect(xa, 0.52, xb, 0.92), vgrad(PORTLAND, '#a8a294', 0.52, 0.92), bv=0.006, gl=0.15, sh=0.35)
            D(cv, union(*[rect(x, y, x + 0.025, y + 0.05) for x in np.arange(xa + 0.02, xb - 0.02, 0.05) for y in (0.58, 0.68, 0.78)]), '#ffd88a', depth=-1)
            for x in np.arange(xa + 0.03, xb - 0.03, 0.10):
                cv.over('#3a3020', ell(x + 0.012, 0.62, 0.006, 0.008) * 0.8)
        tiers = [(0.66, 0.94, 0.62), (0.50, 0.62, 0.42), (0.36, 0.42, 0.26), (0.22, 0.26, 0.14)]
        cx = 0.50
    for (w, b_, t) in tiers:
        S(cv, rect(cx - w / 2, t, cx + w / 2, b_), hgrad(lighten(PORTLAND, 0.06), '#8a8678', cx - w / 2, cx + w / 2), bv=0.008, gl=0.15, sh=0.4)
        nwin = max(2, int(w / 0.07))
        D(cv, union(*[rect(cx - w / 2 + w * (i + 0.35) / nwin, t + 0.025, cx - w / 2 + w * (i + 0.65) / nwin, b_ - 0.02) for i in range(nwin)]),
          '#4a4e56' if ICON else '#6a6048', depth=-1)
        S(cv, rect(cx - w / 2 - 0.006, t - 0.006, cx + w / 2 + 0.006, t + 0.008), lighten(PORTLAND, 0.05), bv=0.003, gl=0.3, sh=0.25)
    if not ICON:
        cv.over('#ffd88a', union(*[rect(cx - 0.30 + 0.07 * i + 0.012, 0.70, cx - 0.30 + 0.07 * i + 0.028, 0.88) for i in range(9)]) * 0.55)
        D(cv, rect(cx - 0.05, 0.84, cx + 0.05, 0.94), '#2a2420', depth=-1)
    ft = tiers[-1][2]
    thin(cv, line([(cx, ft), (cx, ft - 0.10)], mw(0.012, 0.004)), '#d8d4c8', sh=0.2)
    S(cv, ell(cx, ft - 0.10, mw(0.012, 0.005)), GOLD, bv=0.003, gl=0.6, sh=0)


def _einstein_splash(cv):
    for x in (-0.22, -0.12, -0.02, 1.02, 1.12, 1.22):
        K.tree(cv, x, 0.86 + 0.02 * math.sin(x * 9), 0.30 + 0.05 * math.cos(x * 7), kind='pine', leaf='#2f5a2c')


@wonder('atomic', 'forest', tod='dawn', horizon=0.66, ground='#6a8a4a', people='none', clouds=0.2, splash=_einstein_splash)
def hz_einstein_tower(cv):
    """Mendelsohn's solar observatory at Potsdam: a flowing rendered tower with deep curved windows, the dome on top,
    the low laboratory wing behind."""
    ST = '#f2e8d2'
    s = 1.0 if ICON else 0.82
    cx, base = (0.50, 0.94) if ICON else (0.50, 0.90)
    if not ICON:
        S(cv, union(rrect(0.56, 0.74, 1.04, 0.90, 0.03), ell(1.04, 0.82, 0.035, 0.08)), vgrad(ST, '#b8a888', 0.74, 0.90), bv=0.012, gl=0.3, sh=0.35)   # the low lab wing
        S(cv, rect(0.60, 0.72, 1.02, 0.745), lighten(ST, 0.04), bv=0.004, gl=0.3, sh=0.25)
        D(cv, rrect(0.66, 0.78, 1.00, 0.81, 0.012), '#3a3a40', depth=-1)
    Y = lambda t: base - s * t
    W = lambda t: s * t
    body = union(poly([(cx - W(0.36), Y(0.0)), (cx - W(0.30), Y(0.16)), (cx - W(0.16), Y(0.28)), (cx - W(0.12), Y(0.56)), (cx + W(0.12), Y(0.56)),
                       (cx + W(0.16), Y(0.28)), (cx + W(0.30), Y(0.16)), (cx + W(0.36), Y(0.0))]),
                 ell(cx - W(0.30), Y(0.06), W(0.08), W(0.09)), ell(cx + W(0.30), Y(0.06), W(0.08), W(0.09)),
                 rrect(cx - W(0.15), Y(0.68), cx + W(0.15), Y(0.54), W(0.05)))
    S(cv, body, hgrad(lighten(ST, 0.06), '#a89a7a', cx - W(0.36), cx + W(0.36)), bv=W(0.06), gl=0.35, sh=0.4)
    S(cv, ell(cx, Y(0.68), W(0.13), W(0.11)) * band(-9, Y(0.68)), vgrad('#f8f4ea', '#a8a090', Y(0.79), Y(0.68)), bv=W(0.04), gl=0.6, sh=0.25)   # the dome
    S(cv, rect(cx - W(0.16), Y(0.69), cx + W(0.16), Y(0.665)), lighten(ST, 0.04), bv=0.003, gl=0.3, sh=0.2)
    for k in (-1, 1):                                                       # flowing buttress forms
        S(cv, poly([(cx + k * W(0.18), Y(0.02)), (cx + k * W(0.26), Y(0.02)), (cx + k * W(0.20), Y(0.22)), (cx + k * W(0.14), Y(0.30))]), darken(ST, 0.05 if k < 0 else 0.18), bv=W(0.03), gl=0.3, sh=0.2)
    wins = union(rrect(cx - W(0.07), Y(0.50), cx + W(0.07), Y(0.44), W(0.03)), rrect(cx - W(0.08), Y(0.40), cx + W(0.08), Y(0.33), W(0.035)),
                 rrect(cx - W(0.09), Y(0.62), cx + W(0.09), Y(0.58), W(0.02)))
    D(cv, wins, '#2a2e3a', depth=-1)
    for k in (-1, 1):
        D(cv, rrect(cx + k * W(0.25) - W(0.035), Y(0.13), cx + k * W(0.25) + W(0.035), Y(0.07), W(0.03)), '#2a2e3a', depth=-1)
    D(cv, union(ell(cx, Y(0.10), W(0.08), W(0.08)) * band(-9, Y(0.10)), rect(cx - W(0.08), Y(0.10), cx + W(0.08), Y(0.0))), '#3a2e28', depth=-1)
    S(cv, poly([(cx - W(0.14), Y(0.22)), (cx + W(0.14), Y(0.22)), (cx + W(0.10), Y(0.18)), (cx - W(0.10), Y(0.18))]), lighten(ST, 0.05), bv=0.004, gl=0.4, sh=0.3)
    if ICON:
        for x in (0.10, 0.90):
            K.tree(cv, x, 0.94, 0.42, kind='pine', leaf='#2f5a2c')


def _icepatrol_splash(cv):
    ship(cv, -0.12, 0.555, 0.22, kind='liner', hull='#3a3a42', funnel='#c8a030', upper='#e8e4dc')
    cv.over('#c8d0d8', blur(band(0.50, 0.58), 0.03) * 0.25)
    aircraft(cv, 0.98, 0.14, 0.20, kind='prop', d=-1, col='#d8dce2', trim='#3a4a6a', ang=4)


@wonder('atomic', 'sea', tod='storm', horizon=0.56, water='#1e3448', people='none', clouds=0.5, splash=_icepatrol_splash)
def hz_international_ice_patrol(cv):
    """A white patrol cutter steaming past a tall jagged iceberg in North Atlantic fog."""
    cv.add('#d8e0e8', blur(band(0.30, 0.62), 0.08) * 0.35)
    if ICON:
        pts = [(0.06, 0.78), (0.10, 0.52), (0.22, 0.38), (0.30, 0.30), (0.40, 0.12), (0.48, 0.30), (0.56, 0.44), (0.62, 0.60), (0.66, 0.78)]
        m = iceberg(cv, pts)
        cv.over('#7aa8c8', lines([((0.32, 0.30), (0.28, 0.60)), ((0.44, 0.24), (0.46, 0.66))], mw(0.012, 0.004)) * m * 0.5)
        cv.over('#9ec8e0', poly([(0.04, 0.78), (0.68, 0.78), (0.60, 0.86), (0.10, 0.86)]) * 0.35)
        cutter(cv, 0.70, 0.82, 0.48, d=-1)
    else:
        pts = [(-0.06, 0.72), (0.00, 0.46), (0.12, 0.34), (0.20, 0.20), (0.30, 0.06), (0.38, 0.24), (0.48, 0.30), (0.54, 0.48), (0.60, 0.72)]
        m = iceberg(cv, pts)
        cv.over('#7aa8c8', lines([((0.22, 0.24), (0.16, 0.58)), ((0.34, 0.18), (0.36, 0.62))], 0.004) * m * 0.5)
        cv.over('#9ec8e0', poly([(-0.08, 0.72), (0.62, 0.72), (0.54, 0.80), (0.00, 0.80)]) * 0.35)
        for (x, y, r) in ((0.72, 0.60, 0.03), (0.84, 0.63, 0.02), (-0.18, 0.62, 0.025)):
            iceberg(cv, [(x - r * 2, y), (x - r, y - r * 1.2), (x + r * 0.5, y - r * 1.6), (x + r * 2, y)])
        cutter(cv, 0.82, 0.86, 0.52, d=-1)
    cv.add('#e8eef2', blur(band(0.0, 0.5), 0.1) * 0.12)


def _cuchi_tree(cv, x, base, h, w=0.016):
    S(cv, rect(x - w, base - h, x + w, base), hgrad('#a89a88', '#5a5048', x - w, x + w), bv=w * 0.4, gl=0.2, sh=0.25)
    cv.over('#4a4038', lines([((x - w, base - h * t), (x + w, base - h * t + 0.01)) for t in np.linspace(0.1, 0.7, 5)], 0.002) * 0.4)
    S(cv, blobm(x, base - h - 0.04, 0.09, 0.07, cv.rng, 0.3, 9), vgrad('#5a9a3a', '#2a5a22', base - h - 0.11, base - h + 0.03), bv=0.02, gl=0.2, sh=0.3)


@wonder('atomic', 'forest', tod='day', horizon=0.30, ground='#6a5a34', people='none', clouds=0.1)
def hz_cu_chi_tunnels(cv):
    """The tunnel network of Cu Chi: in the icon a leaf-covered trapdoor open over a narrow shaft; in the splash a
    cut-away of the red earth under the rubber trees, galleries and small chambers branching at several levels."""
    rng = cv.rng
    if ICON:
        full(cv, vgrad('#2a4a22', '#6a8a3a', 0.0, 0.30))
        for x in (0.14, 0.34, 0.62, 0.86):
            S(cv, rect(x - 0.022, -0.02, x + 0.022, 0.34), hgrad('#a89a88', '#5a5048', x - 0.022, x + 0.022), bv=0.008, gl=0.2, sh=0.25)
        floor = band(0.30, 1.02)
        cv.over(vgrad('#8a6a3a', '#5a4024', 0.30, 1.0), floor)
        lv = []
        for _ in range(70):
            x, y = 0.02 + 0.96 * rng.random(), 0.32 + 0.66 * rng.random()
            r = 0.012 + 0.03 * (y - 0.3)
            lv.append(rot(ell(x, y, r * 1.6, r * 0.7), 360 * rng.random(), x, y))
        cv.over('#a87a3a', union(*lv[::2]) * 0.9)
        cv.over('#6a7a2a', union(*lv[1::2]) * 0.9)
        a, b, c_, d_ = (0.30, 0.56), (0.60, 0.56), (0.64, 0.84), (0.26, 0.84)       # the square opening in perspective
        hole = poly([a, b, c_, d_])
        cv.over('#2a1608', poly([(0.285, 0.545), (0.615, 0.545), (0.66, 0.855), (0.24, 0.855)]))
        cv.over('#000000', hole)
        cv.over(vgrad('#c8603a', '#4a1a0c', 0.56, 0.74), poly([a, b, (0.55, 0.70), (0.35, 0.70)]))   # far wall: red earth
        cv.over('#6a2410', poly([a, (0.35, 0.70), (0.33, 0.78), d_]) * 0.9)
        cv.over('#3a140a', poly([b, c_, (0.57, 0.78), (0.55, 0.70)]) * 0.9)
        cv.over('#000000', poly([(0.35, 0.70), (0.55, 0.70), (0.57, 0.78), (0.33, 0.78)]))
        lid = poly([(0.62, 0.52), (0.92, 0.50), (0.96, 0.74), (0.66, 0.78)])            # the leaf-covered lid, pushed aside
        S(cv, lid, vgrad('#7a5a34', '#5a4024', 0.50, 0.78), bv=0.01, gl=0.2, sh=0.5)
        cv.over('#a87a3a', union(*[ell(0.66 + 0.26 * rng.random(), 0.53 + 0.22 * rng.random(), 0.035, 0.014) for _ in range(12)]) * lid)
        cv.over('#6a8a2a', union(*[ell(0.66 + 0.26 * rng.random(), 0.53 + 0.22 * rng.random(), 0.032, 0.014) for _ in range(10)]) * lid)
        S(cv, poly([(0.66, 0.78), (0.96, 0.74), (0.96, 0.765), (0.66, 0.805)]), '#4a3018', bv=0.004, gl=0.2, sh=0.2)
        return
    # splash: the cut-away section
    gy = 0.40
    earth = band(gy, 1.02)
    cv.over(vgrad('#b8542a', '#6a2a14', gy, 1.0), earth)
    tex(cv, earth, 0.25, 30)
    cv.over('#8a6a3a', band(gy - 0.01, gy + 0.02))
    for i, x in enumerate(np.arange(XL + 0.05, XR, 0.13)):
        _cuchi_tree(cv, x, gy + 0.01, 0.24 + 0.05 * math.sin(i * 1.7))
    TUN = '#1e0e08'
    paths = [[(-0.30, 0.56), (0.00, 0.58), (0.30, 0.55), (0.60, 0.60), (0.95, 0.57), (1.30, 0.60)],
             [(-0.30, 0.76), (0.05, 0.74), (0.35, 0.78), (0.70, 0.76), (1.05, 0.80), (1.30, 0.78)],
             [(0.10, 0.92), (0.40, 0.90), (0.80, 0.93), (1.10, 0.91)]]
    for p in paths:
        S(cv, line(p, 0.032), TUN, bv=0.0, gl=0.0, sh=0.0, ol=0.5, depth=-1)
    shafts = [((0.30, gy), (0.30, 0.55)), ((0.60, 0.60), (0.62, 0.76)), ((0.05, 0.58), (0.05, 0.74)), ((0.80, 0.76), (0.80, 0.92)), ((1.00, 0.57), (1.02, 0.80))]
    S(cv, lines(shafts, 0.026), TUN, bv=0.0, gl=0.0, sh=0.0, ol=0.5, depth=-1)
    for (x, y, rx, ry) in ((-0.12, 0.76, 0.07, 0.04), (0.45, 0.90, 0.08, 0.045), (0.78, 0.59, 0.06, 0.035), (1.16, 0.79, 0.06, 0.04), (0.20, 0.55, 0.05, 0.03)):
        S(cv, ell(x, y, rx, ry), TUN, bv=0.0, gl=0.0, sh=0.0, ol=0.5, depth=-1)
        cv.add('#ffb060', ell(x, y + ry * 0.2, rx * 0.4, ry * 0.4) * 0.15)
    cv.over('#7a5a34', rect(0.26, gy - 0.012, 0.34, gy + 0.004))                 # the trapdoor, lid ajar
    S(cv, rot(rect(0.34, gy - 0.016, 0.42, gy - 0.004), 18, 0.34, gy - 0.01), '#7a5a34', bv=0.004, gl=0.2, sh=0.3)
    cv.over('#a87a3a', ells([(0.36 + 0.015 * k, gy - 0.02 - 0.005 * k, 0.01, 0.005) for k in range(4)]))


def _zephyr_poles(cv, y0, y1):
    for i, x in enumerate(np.arange(XL, XR, 0.18)):
        thin(cv, line([(x, y1), (x, y0)], 0.004), '#5a4a3a', sh=0.1)
        thin(cv, line([(x - 0.02, y0 + 0.01), (x + 0.02, y0 + 0.01)], 0.003), '#5a4a3a', sh=0)
    cv.over('#3a3a3a', lines([((x, y0 + 0.012), (x + 0.18, y0 + 0.02)) for x in np.arange(XL, XR, 0.18)], 0.0015) * 0.6)


@wonder('atomic', 'steppe', tod='dawn', horizon=0.60, ground='#b8a262', people='none', clouds=0.2)
def hz_pioneer_zephyr(cv):
    """The Burlington's stainless-steel streamliner of 1934: the shovel nose head-on in the icon, the whole fluted
    train racing across the prairie at dawn in the splash."""
    if ICON:
        _zephyr_poles(cv, 0.40, 0.58)
        cv.over('#7a6a4a', band(0.78, 0.82))
        thin(cv, line([(-0.05, 0.795), (1.05, 0.795)], 0.012), '#c8c8c8', sh=0.1)
        smoke(cv, 0.02, 0.70, 0.10, n=3, col='#d8c098', a=0.5, drift=(-0.05, -0.01))
        _zephyr_side(cv, -0.20, 0.62, 0.44, 0.78, wx=0.085, flute=0.022)
        return
    _zephyr_poles(cv, 0.50, 0.64)
    cv.over('#7a6a4a', band(0.70, 0.73))
    thin(cv, line([(XL, 0.705), (XR, 0.705)], 0.004), '#c8c8c8', sh=0.1)
    smoke(cv, -0.10, 0.64, 0.12, n=5, col='#d8c098', a=0.45, drift=(-0.06, -0.01))
    smoke(cv, -0.22, 0.60, 0.10, n=4, col='#e0caa0', a=0.35, drift=(-0.05, -0.01))
    _zephyr_side(cv, -0.18, 0.86, 0.48, 0.70, wx=0.062, flute=0.012)


def _zephyr_side(cv, x0, xn, y0, y1, wx=0.062, flute=0.012):
    """The articulated stainless train in side view from x0 to the start of its nose at xn (the nose runs on to about
    xn + 0.86 (y1 - y0)), body between y0 and y1."""
    H = y1 - y0
    m = union(rect(x0, y0 + H * 0.09, xn, y1), ell(x0, (y0 + y1) / 2 + H * 0.05, H * 0.23, H * 0.45),
              poly([(xn, y1), (xn, y0 + H * 0.09), (xn + H * 0.45, y0 + H * 0.32), (xn + H * 0.86, y1 - H * 0.09), (xn + H * 0.82, y1)]),
              ell(xn, y0 + H * 0.23, H * 0.45, H * 0.14) * band(-9, y0 + H * 0.23))
    S(cv, m, vgrad('#ffffff', '#7a828c', y0, y1), bv=H * 0.09, gl=0.9, sh=0.4)
    cv.over('#7a828c', lines([((x0 - 0.1, y), (xn + H, y)) for y in np.arange(y0 + H * 0.55, y1, flute)], mw(0.008, 0.0025)) * m * 0.6)
    cv.over('#ffc8a0', blur(rect(x0 - 0.1, y0, xn + H, y0 + H * 0.18), 0.01) * m * 0.35)
    ww = wx * 0.72
    D(cv, union(*[rrect(x, y0 + H * 0.18, x + ww, y0 + H * 0.38, H * 0.04) for x in np.arange(x0 + 0.03, xn - ww, wx)]), '#2a3644', depth=-1)
    D(cv, poly([(xn + H * 0.18, y0 + H * 0.23), (xn + H * 0.48, y0 + H * 0.36), (xn + H * 0.52, y0 + H * 0.45), (xn + H * 0.18, y0 + H * 0.45)]), '#2a3644', depth=-1)
    L = xn - x0
    for t in (0.33, 0.66):
        cv.over('#4a525c', rect(x0 + L * t - 0.004, y0 + H * 0.09, x0 + L * t + 0.004, y1) * 0.8)
    for t in (0.06, 0.33, 0.66, 0.95):
        x = x0 + L * t
        S(cv, rect(x - H * 0.22, y1 - 0.005, x + H * 0.22, y1 + H * 0.09), '#3a3a3e', bv=0.004, gl=0.3, sh=0.2)
    glowdot(cv, xn + H * 0.74, y1 - H * 0.36, mw(0.022, 0.012), '#fff6d0', 1.0)


def _solvay_splash(cv):
    pass


@wonder('atomic', 'hall', horizon=0.76, people='none', splash=_solvay_splash)
def hz_solvay_conference(cv):
    """The Solvay Conference: in the icon the green-baize table under a blackboard of (unreadable) equations; in the
    splash the conference photograph - two rows of physicists in dark suits on the steps, sepia light."""
    if ICON:
        full(cv, vgrad('#7a6a58', '#4a3e34', 0.0, 0.62))
        S(cv, rect(0.30, 0.12, 0.92, 0.50), '#5a3a22', bv=0.01, gl=0.2, sh=0.4)
        bb = rect(0.33, 0.15, 0.89, 0.47)
        cv.over(vgrad('#2a3a30', '#1a2620', 0.15, 0.47), bb)
        rng = cv.rng
        segs = []
        for r in range(4):
            y = 0.20 + r * 0.07
            x = 0.37
            while x < 0.84:
                L = 0.03 + 0.05 * rng.random()
                segs.append(((x, y + 0.01 * rng.random()), (x + L, y + 0.01 * rng.random())))
                x += L + 0.025
        cv.over('#e8ece4', lines(segs, 0.012) * bb * 0.85)
        cv.over('#e8ece4', union(arc(0.70, 0.40, 0.05, 0.03, 180, 360, 0.010), line([(0.58, 0.42), (0.64, 0.36)], 0.010)) * 0.8)
        floor = band(0.62, 1.02)
        cv.over(vgrad('#6a4a30', '#3a2818', 0.62, 1.0), floor)
        tbl = poly([(0.22, 0.60), (0.78, 0.60), (1.00, 0.92), (0.00, 0.92)])
        S(cv, tbl, vgrad('#4a8a4a', '#1e5a2a', 0.60, 0.92), bv=0.01, gl=0.2, sh=0.4)
        S(cv, poly([(0.00, 0.92), (1.00, 0.92), (1.00, 0.98), (0.00, 0.98)]), '#5a3a22', bv=0.006, gl=0.2, sh=0.3)
        for (x, y, a) in ((0.30, 0.70, -8), (0.62, 0.66, 6), (0.46, 0.80, -3), (0.76, 0.80, 10)):
            S(cv, rot(rect(x - 0.05, y - 0.03, x + 0.05, y + 0.03), a, x, y), '#f4f0e4', bv=0.003, gl=0.2, sh=0.3, ol=0.5)
            cv.over('#6a6a6a', rot(lines([((x - 0.035, y - 0.012 + 0.012 * k), (x + 0.03, y - 0.012 + 0.012 * k)) for k in range(3)], 0.006), a, x, y) * 0.6)
        for x in (0.14, 0.86):
            S(cv, rrect(x - 0.06, 0.48, x + 0.06, 0.62, 0.02), '#6a3a22', bv=0.01, gl=0.3, sh=0.3)
        return
    # the photograph: building front, steps, two rows of figures; sepia
    full(cv, vgrad('#d8c4a0', '#a8946e', 0.0, 1.0))
    S(cv, rect(XL, 0.0, XR, 0.66), vgrad('#e0d0b0', '#b8a480', 0.0, 0.66), bv=0.0, gl=0.0, sh=0.0, ol=0.0)
    cv.over('#a8946e', lines([((XL, y), (XR, y)) for y in np.arange(0.06, 0.66, 0.06)], 0.002) * 0.4)
    for x in (-0.10, 0.50, 1.10):
        D(cv, union(rect(x - 0.12, 0.08, x + 0.12, 0.40), ell(x, 0.08, 0.12, 0.08)), '#6a5a44', depth=-1)
        cv.over('#d8c8a8', lines([((x, 0.0), (x, 0.40)), ((x - 0.12, 0.24), (x + 0.12, 0.24))], 0.004) * ell(x, 0.24, 0.13, 0.30) * 0.8)
    for i, y in enumerate((0.66, 0.74, 0.82, 0.90)):
        S(cv, rect(XL, y, XR, y + 0.08), vgrad('#d8c8a8', '#a8946e', y, y + 0.08), bv=0.004, gl=0.2, sh=0.25, ol=0.35)
    skins = ('#e4cca8', '#dcc4a0', '#e8d0b0')
    n = 10
    for i in range(n):
        x = 0.02 + 0.96 * i / (n - 1) + (-0.02 if i % 2 else 0.0)
        figure(cv, x, 0.72, 0.30, d=1 if x < 0.5 else -1, pose='stand', coat='#2a2420', legs='#2a2420', skin=skins[i % 3], hat='hair', hatc=('#3a2a1e', '#8a8070', '#d8d0c0')[i % 3])
    for i in range(8):
        x = 0.08 + 0.84 * i / 7
        figure(cv, x, 0.92, 0.30, d=1 if x < 0.5 else -1, pose='sit', coat='#1e1a18', legs='#1e1a18', skin=skins[(i + 1) % 3], hat='hair', hatc=('#5a4a3a', '#c8c0b0', '#2a1e16')[i % 3])
        S(cv, rect(x - 0.03, 0.84, x + 0.03, 0.92), '#5a4630', bv=0.003, gl=0.2, sh=0.2)
    for (x, d) in ((-0.20, 1), (1.20, -1)):
        figure(cv, x, 0.92, 0.30, d=d, pose='stand', coat='#2a2420', legs='#2a2420', skin=skins[0], hat='hair')
    S(cv, rect(-0.18, 0.86, -0.04, 0.96), '#2a2a26', bv=0.006, gl=0.2, sh=0.3)
    cv.over('#d8d0c0', lines([((-0.16, 0.89), (-0.08, 0.89)), ((-0.15, 0.92), (-0.06, 0.92))], 0.003) * 0.8)
    for (x, a) in ((0.30, -10), (0.66, 12), (1.04, -6)):
        S(cv, rot(rect(x - 0.03, 0.955, x + 0.03, 0.975), a, x, 0.965), '#f0e8d8', bv=0.002, sh=0.2, ol=0.4)
    g = cv.img.mean(axis=2, keepdims=True)                                    # tone the whole photograph sepia
    cv.img = np.clip(g * np.array([1.08, 0.96, 0.78], np.float32) * 0.75 + cv.img * 0.25, 0, 1).astype(np.float32)


def _bwc_splash(cv):
    pass


@wonder('atomic', 'hall', horizon=0.74, people='none', splash=_bwc_splash)
def hz_biological_weapons_convention(cv):
    """The Biological Weapons Convention of 1972: the signed treaty with its ribbon and seal beside a closed flask; in
    the splash the signing at a long table under chandeliers, the sealed flask on its pedestal in front."""
    if ICON:
        K.interior(cv, '#1e2a3e', '#5a7090', 0.5, 0.40)
        doc = rot(rect(0.14, 0.18, 0.62, 0.84), 6, 0.38, 0.51)
        S(cv, doc, vgrad('#fbf6e6', '#d8ccaa', 0.18, 0.84), bv=0.008, gl=0.2, sh=0.45)
        cv.over('#6a6a6a', rot(lines([((0.20, y), (0.56 - (0.08 if k % 3 == 2 else 0), y)) for k, y in enumerate(np.arange(0.26, 0.58, 0.045))], 0.010), 6, 0.38, 0.51) * 0.55)
        cv.over('#1e2a6a', rot(union(line([(0.20, 0.66), (0.26, 0.62), (0.30, 0.67), (0.36, 0.62)], 0.012), line([(0.40, 0.72), (0.46, 0.68), (0.52, 0.72)], 0.012)), 6, 0.38, 0.51) * 0.8)
        for (a, b) in (((0.30, 0.78), (0.22, 0.95)), ((0.34, 0.78), (0.40, 0.96))):
            S(cv, line([a, b], 0.04), '#c8282a', bv=0.006, gl=0.4, sh=0.3)
        S(cv, ell(0.32, 0.78, 0.07), rgrad(0.30, 0.76, 0.08, '#e85a4a', '#8a1a16'), bv=0.02, gl=0.6, sh=0.35)
        S(cv, ell(0.32, 0.78, 0.04), '#a82420', bv=0.008, gl=0.4, sh=0, ol=0.4)
        flask_closed(cv, 0.74, 0.86, 0.52)
        return
    full(cv, vgrad('#8a6a48', '#4a3424', 0.0, 0.74))
    for x in np.arange(XL + 0.08, XR, 0.25):                                    # tall windows, gold drapes
        D(cv, union(rect(x - 0.06, 0.10, x + 0.06, 0.56), ell(x, 0.10, 0.06, 0.05)), vgrad('#c8dcec', '#8aa8c0', 0.05, 0.56), depth=-1)
        for k in (-1, 1):
            S(cv, poly([(x + k * 0.06, 0.04), (x + k * 0.10, 0.04), (x + k * 0.11, 0.60), (x + k * 0.05, 0.60)]), vgrad('#d8a84a', '#8a6020', 0.04, 0.60), bv=0.01, gl=0.4, sh=0.3)
    for x in (0.10, 0.50, 0.90):
        chandelier(cv, x, 0.10, 0.10)
    floor = band(0.74, 1.02)
    cv.over(vgrad('#8a2a24', '#4a1410', 0.74, 1.0), floor)
    seated_ = [(x, '#2a2a30') for x in np.arange(-0.16, 1.20, 0.12)]
    for i, (x, c) in enumerate(seated_):
        figure(cv, x, 0.80, 0.22, d=1 if i % 2 else -1, pose='sit', coat=c if i % 3 else '#3a3a48', legs=c, skin=SKINS[i % 5], hat='hair', hatc=('#2a1e16', '#8a8070', '#1a1410')[i % 3])
    S(cv, rect(XL, 0.68, XR, 0.74), vgrad('#5a3a22', '#3a2414', 0.68, 0.74), bv=0.006, gl=0.3, sh=0.4)
    S(cv, rect(XL, 0.72, XR, 0.84), '#2a5a3a', bv=0.006, gl=0.2, sh=0.4)
    for x in np.arange(-0.14, 1.20, 0.12):
        S(cv, rot(rect(x - 0.03, 0.695, x + 0.03, 0.715), 4, x, 0.705), '#f4f0e4', bv=0.002, sh=0.2, ol=0.4)
    S(cv, rrect(0.44, 0.86, 0.56, 1.02, 0.01), vgrad('#f2ece0', '#a8a090', 0.86, 1.0), bv=0.01, gl=0.3, sh=0.4)
    flask_closed(cv, 0.50, 0.87, 0.24)


def chandelier(cv, cx, cy, s, col='#d8a84a'):
    thin(cv, line([(cx, -0.05), (cx, cy)], 0.003), col, sh=0)
    S(cv, ell(cx, cy + s * 0.25, s * 0.45, s * 0.12), col, bv=s * 0.05, gl=0.6, sh=0.2)
    for k in np.linspace(-0.4, 0.4, 5):
        glowdot(cv, cx + s * k, cy + s * 0.1, s * 0.05, '#fff2c0', 0.8)


# ===================================================================================== ordinary buildings
@building(ERA, 'coast', tod='noon', horizon=0.40)
def hz_holiday_camp(cv):
    """Chalet lines round a swimming pool: a diving board, a striped pennant on its pole."""
    lawn = band(0.46, 1.02)
    cv.over(vgrad('#8ac060', '#5a9a3a', 0.46, 1.0), lawn)
    cols = ('#f4e4a0', '#a8d8e8', '#f4c0c8', '#c8e8b0', '#f4f0e8')
    for i, x in enumerate(np.arange(0.08, 0.96, 0.135)):
        chalet(cv, x, 0.56, 0.10, 0.07, cols[i % 5], roof=('#c84a3a', '#2a6ab8', '#3a8a4a')[i % 3])
    pool = poly([(0.16, 0.64), (0.84, 0.64), (0.96, 0.94), (0.04, 0.94)])
    S(cv, poly([(0.13, 0.62), (0.87, 0.62), (1.0, 0.97), (0.0, 0.97)]), '#ece6d8', bv=0.008, gl=0.3, sh=0.3)
    cv.over(vgrad('#6ad8e8', '#1a8ab8', 0.64, 0.94), pool)
    cv.add('#ffffff', lines([((0.20 + 0.12 * k, 0.70 + 0.04 * (k % 3)), (0.28 + 0.12 * k, 0.70 + 0.04 * (k % 3))) for k in range(6)], 0.008) * pool * 0.5)
    S(cv, rect(0.72, 0.52, 0.76, 0.68), '#e8e4dc', bv=0.004, gl=0.3, sh=0.3)          # the diving tower and board
    S(cv, poly([(0.70, 0.52), (0.62, 0.55), (0.62, 0.57), (0.70, 0.545)]), '#f0c030', bv=0.004, gl=0.4, sh=0.3)
    thin(cv, line([(0.18, 0.66), (0.18, 0.18)], 0.016), '#e8e8e8', sh=0.3)
    pen = poly([(0.19, 0.19), (0.44, 0.25), (0.19, 0.31)])
    S(cv, pen, '#d83a2a', bv=0.004, gl=0.3, sh=0.25)
    cv.over('#f4f0e0', union(*[rect(0.19 + 0.06 * k, 0.17, 0.22 + 0.06 * k, 0.33) for k in range(4)]) * pen)
    for (x, c) in ((0.36, '#d83a2a'), (0.52, '#2a6ab8')):
        figure(cv, x, 0.615, 0.10, d=1, pose='walk', coat=c, legs=SKINS[1], skin=SKINS[1])


@building(ERA, 'country', tod='dusk', horizon=0.74)
def hz_shortwave_broadcasting_station(cv):
    """A row of lattice masts carrying a curtain array of wire dipoles over a low transmitter hall."""
    xs = (0.12, 0.50, 0.88)
    top, foot = 0.12, 0.78
    for x in xs:
        lattice_tower(cv, x, foot, top, 0.07, 0.03, col='#2a2a34')
        glowdot(cv, x, top - 0.01, 0.014, '#ff4a3a', 0.9)
    for (a, b) in ((xs[0], xs[1]), (xs[1], xs[2])):
        segs = []
        ys = np.linspace(0.20, 0.52, 5)
        for y in ys:
            segs.append(((a + 0.03, y), (b - 0.03, y)))
        xs_ = np.linspace(a + 0.06, b - 0.06, 6)
        for x in xs_:
            segs.append(((x, ys[0]), (x, ys[-1])))
        segs.append(((a, top + 0.02), (a + 0.03, 0.20)))
        segs.append(((b, top + 0.02), (b - 0.03, 0.20)))
        thin(cv, lines(segs, mw(0.008, 0.003)), '#1e1e28', sh=0.1, ol=0.3)
        cv.over('#d8d0c0', ells([(x, y, 0.006, 0.006) for x in xs_ for y in ys]) * 0.8)
    S(cv, rect(0.18, 0.70, 0.82, 0.86), vgrad('#d8d0c0', '#8a8478', 0.70, 0.86), bv=0.008, gl=0.2, sh=0.4)
    S(cv, rect(0.17, 0.68, 0.83, 0.71), '#6a6460', bv=0.004, sh=0.2)
    D(cv, union(*[rect(x, 0.74, x + 0.05, 0.80) for x in np.arange(0.23, 0.78, 0.09)]), '#ffd88a', depth=-1)
    cv.glow(union(*[rect(x, 0.74, x + 0.05, 0.80) for x in np.arange(0.23, 0.78, 0.09)]), '#ffcc66', 0.02, 0.4)


@building(ERA, 'country', tod='day', horizon=0.54)
def hz_casualty_clearing_station(cv):
    """Canvas marquees of a casualty clearing station, stretchers on trestles, a field ambulance (no emblem)."""
    CAN = '#c8b88a'
    for (x0, x1, b_, h) in ((0.04, 0.54, 0.70, 0.30), (0.46, 0.96, 0.64, 0.24)):
        cx = (x0 + x1) / 2
        w = x1 - x0
        S(cv, rect(x0, b_ - h * 0.45, x1, b_), vgrad(lighten(CAN, 0.05), darken(CAN, 0.2), b_ - h * 0.45, b_), bv=0.008, gl=0.2, sh=0.4)
        roof = poly([(x0 - 0.02, b_ - h * 0.42), (x0 + w * 0.25, b_ - h), (x0 + w * 0.75, b_ - h), (x1 + 0.02, b_ - h * 0.42)])
        S(cv, roof, vgrad(lighten(CAN, 0.12), darken(CAN, 0.12), b_ - h, b_ - h * 0.42), bv=0.01, gl=0.25, sh=0.3)
        for t in (0.25, 0.75):
            thin(cv, line([(x0 + w * t, b_ - h), (x0 + w * t, b_ - h - 0.04)], 0.012), '#6a5a3a', sh=0.1)
        cv.over(darken(CAN, 0.3), lines([((x0 + w * t, b_ - h * 0.45), (x0 + w * t, b_)) for t in (0.2, 0.4, 0.6, 0.8)], 0.006) * 0.5)
        D(cv, poly([(cx - 0.05, b_), (cx, b_ - h * 0.42), (cx + 0.05, b_)]), '#3a3020', depth=-1)
        thin(cv, lines([((x0 - 0.04, b_), (x0 + w * 0.1, b_ - h * 0.45)), ((x1 + 0.04, b_), (x1 - w * 0.1, b_ - h * 0.45))], 0.006), '#8a7a5a', sh=0)
    # field ambulance
    S(cv, rrect(0.60, 0.62, 0.92, 0.80, 0.015), vgrad('#6a7048', '#3a3e28', 0.62, 0.80), bv=0.01, gl=0.3, sh=0.4)
    S(cv, poly([(0.92, 0.66), (0.98, 0.70), (0.98, 0.80), (0.92, 0.80)]), '#5a6040', bv=0.006, gl=0.3, sh=0.3)
    D(cv, rect(0.93, 0.68, 0.965, 0.72), '#2a3a4a')
    for x in (0.66, 0.90):
        wheel(cv, x, 0.82, 0.035, col='#2a2a26', spokes=8, hub='#6a6a5a')
    for (x, y) in ((0.12, 0.86), (0.36, 0.90)):                            # stretchers on trestles
        for k in (-1, 1):
            thin(cv, line([(x + k * 0.08, y), (x + k * 0.07, y - 0.05)], 0.010), '#5a4a32', sh=0.2)
        S(cv, rect(x - 0.11, y - 0.07, x + 0.11, y - 0.05), '#8a7048', bv=0.004, gl=0.3, sh=0.3)
        S(cv, rrect(x - 0.09, y - 0.09, x + 0.09, y - 0.06, 0.01), '#7a8088', bv=0.006, gl=0.3, sh=0.2)
        S(cv, ell(x - 0.075, y - 0.085, 0.02, 0.015), '#f2efe6', bv=0.004, gl=0.3, sh=0.1)
    figure(cv, 0.52, 0.90, 0.18, d=-1, pose='carry', coat='#7a7050', legs='#5a5038', hat='cap', hatc='#6a6448', skin=SKINS[1])


@building(ERA, 'country', tod='day', horizon=0.46, ground='#7a8a4a')
def hz_machine_gun_training_centre(cv):
    """A water-cooled machine gun on its tripod behind sandbags, aimed at targets on the earth bank of the range."""
    bank = poly([(-0.02, 0.62), (0.10, 0.40), (0.90, 0.38), (1.02, 0.60)])
    S(cv, bank, vgrad('#9a7a50', '#6a5034', 0.38, 0.62), bv=0.01, gl=0.15, sh=0.3)
    tex(cv, bank, 0.2, 30)
    for x in (0.26, 0.50, 0.74):
        thin(cv, lines([((x - 0.04, 0.58), (x - 0.04, 0.47)), ((x + 0.04, 0.58), (x + 0.04, 0.47))], 0.010), '#5a4a32', sh=0.2)
        S(cv, rect(x - 0.07, 0.30, x + 0.07, 0.48), '#f2eee2', bv=0.004, gl=0.2, sh=0.35)
        for r, c in ((0.055, '#2a2a2a'), (0.035, '#f2eee2'), (0.018, '#c83a2a')):
            cv.over(c, ell(x, 0.39, r, r))
    sandbags(cv, -0.02, 1.04, 0.96, rows=4, h=0.055)
    gx, gy = 0.44, 0.66                                                      # the gun: jacket, receiver, tripod
    thin(cv, lines([((gx, gy + 0.04), (gx - 0.16, 0.80)), ((gx, gy + 0.04), (gx + 0.10, 0.80)), ((gx, gy + 0.04), (gx - 0.02, 0.80))], 0.020), '#3a3a3a', sh=0.3)
    S(cv, rrect(gx - 0.14, gy - 0.05, gx + 0.04, gy + 0.04, 0.01), '#3a3c40', bv=0.008, gl=0.5, sh=0.4)
    S(cv, rrect(gx + 0.02, gy - 0.065, gx + 0.34, gy + 0.025, 0.04), vgrad('#6a7078', '#2a2e34', gy - 0.065, gy + 0.025), bv=0.014, gl=0.7, sh=0.4)
    for t in (0.10, 0.18, 0.26):
        D(cv, rect(gx + t, gy - 0.065, gx + t + 0.012, gy + 0.025), '#2a2e34')
    S(cv, rect(gx + 0.33, gy - 0.035, gx + 0.42, gy - 0.005), '#2a2a2e', bv=0.004, gl=0.5, sh=0.2)
    S(cv, union(rect(gx - 0.20, gy - 0.02, gx - 0.14, gy + 0.01), rect(gx - 0.22, gy - 0.04, gx - 0.19, gy + 0.03)), '#2a2a2e', bv=0.004, gl=0.4, sh=0.2)
    S(cv, rect(gx - 0.08, gy + 0.08, gx + 0.04, gy + 0.16), '#5a6040', bv=0.006, gl=0.3, sh=0.3)
    thin(cv, line([(gx - 0.04, gy + 0.03), (gx - 0.03, gy + 0.09)], 0.018), '#a88a4a', sh=0.1)


@building(ERA, 'country', tod='storm', horizon=0.44, ground='#6a5a40')
def hz_tank_proving_ground(cv):
    """An early rhomboid tank climbing a steep earth ramp on a muddy test track marked with posts."""
    rng = cv.rng
    mud = band(0.44, 1.02)
    cv.over(vgrad('#7a6a4a', '#4a3a28', 0.44, 1.0), mud)
    ramp = poly([(-0.02, 0.96), (0.70, 0.52), (0.84, 0.52), (1.02, 0.72), (1.02, 0.96)])
    S(cv, ramp, vgrad('#8a6a44', '#5a4028', 0.44, 0.96), bv=0.012, gl=0.15, sh=0.35)
    tex(cv, ramp, 0.3, 30)
    cv.over('#3a2a1a', lines([((0.02 + 0.06 * k, 0.94 - 0.037 * k), (0.06 + 0.06 * k, 0.92 - 0.037 * k)) for k in range(11)], 0.012) * ramp * 0.5)
    for (x, y) in ((0.08, 0.66), (0.20, 0.56), (0.86, 0.54), (0.94, 0.62)):
        S(cv, rect(x - 0.012, y - 0.10, x + 0.012, y), '#f2eee2', bv=0.004, gl=0.3, sh=0.3)
        D(cv, union(rect(x - 0.012, y - 0.08, x + 0.012, y - 0.06), rect(x - 0.012, y - 0.04, x + 0.012, y - 0.02)), '#c83a2a')
    for _ in range(8):
        x, y = rng.random(), 0.88 + 0.1 * rng.random()
        cv.over('#9ab0b8', ell(x, y, 0.05, 0.012) * 0.6)
    rhomboid_tank(cv, 0.47, 0.57, 0.72, ang=31, d=1, col='#7a7650')


@building(ERA, 'interior')
def hz_underground_printing_press(cv):
    """A hand-cranked press in a brick cellar under one bare bulb, leaflets pegged up to dry."""
    full(cv, vgrad('#4a3226', '#1e140e', 0.0, 0.78))
    cv.over('#2a1a12', lines([((-0.1, y), (1.1, y)) for y in np.arange(0.06, 0.78, 0.05)], 0.006) * 0.5)
    cv.over('#2a1a12', lines([((x + (0.04 if int(y / 0.05) % 2 else 0), y), (x + (0.04 if int(y / 0.05) % 2 else 0), y + 0.05)) for y in np.arange(0.06, 0.74, 0.05) for x in np.arange(0.0, 1.0, 0.08)], 0.005) * 0.4)
    D(cv, union(ell(0.5, -0.05, 0.62, 0.16)), '#3a2a20')
    cv.over(vgrad('#3a2a1e', '#160e0a', 0.78, 1.0), band(0.78, 1.02))
    lightpool(cv, 0.50, 0.30, 0.55, '#ffc870', 0.5)
    leaflets(cv, 0.06, 0.94, 0.20, 5, s=0.10)
    thin(cv, line([(0.50, -0.05), (0.50, 0.08)], 0.008), '#2a2a2a', sh=0)
    glowdot(cv, 0.50, 0.11, 0.03, '#fff0b0', 1.0)
    # the press: a cast frame, the inked drum, the crank wheel, a stack of sheets
    S(cv, rect(0.20, 0.60, 0.78, 0.66), '#3a3a3e', bv=0.006, gl=0.4, sh=0.4)
    for x in (0.24, 0.74):
        S(cv, poly([(x - 0.04, 0.88), (x + 0.04, 0.88), (x + 0.02, 0.60), (x - 0.02, 0.60)]), '#2a2a2e', bv=0.006, gl=0.4, sh=0.4)
    S(cv, rect(0.30, 0.46, 0.66, 0.60), vgrad('#5a5a60', '#2a2a2e', 0.46, 0.60), bv=0.01, gl=0.5, sh=0.4)
    S(cv, ell(0.48, 0.50, 0.15, 0.07), vgrad('#9a9aa0', '#3a3a40', 0.43, 0.57), bv=0.02, gl=0.8, sh=0.3)
    cv.over('#1a1a1e', ell(0.48, 0.53, 0.13, 0.03) * 0.6)
    wheel(cv, 0.76, 0.48, 0.10, col='#3a3a40', spokes=5, hub='#8a8a90')
    thin(cv, line([(0.76, 0.48), (0.86, 0.40)], 0.020), '#3a3a40', sh=0.2)
    S(cv, rrect(0.84, 0.37, 0.90, 0.42, 0.02), '#8a5a2a', bv=0.006, gl=0.4, sh=0.2)
    S(cv, rect(0.30, 0.58, 0.48, 0.61), '#f2eee0', bv=0.003, gl=0.2, sh=0.3)
    S(cv, rect(0.06, 0.78, 0.22, 0.90), '#f2eee0', bv=0.004, gl=0.2, sh=0.35)
    cv.over('#c8c4b4', lines([((0.06, y), (0.22, y)) for y in np.arange(0.80, 0.90, 0.02)], 0.004) * 0.7)


@building(ERA, 'country', tod='day', horizon=0.36)
def hz_crop_dusting_airstrip(cv):
    """A yellow biplane flying low over striped green fields, trailing a white cloud of spray."""
    VP = (0.5, 0.30)
    cols = ('#5aa040', '#8ac050', '#4a8a34', '#a8c860')
    for k in range(-8, 9):
        strip = poly([VP, (0.5 + k * 0.16, 1.04), (0.5 + (k + 1) * 0.16, 1.04)]) * band(0.36, 1.02)
        cv.over(cols[k % 4], strip)
    cv.over('#3a6a2a', lines([(VP, (0.5 + k * 0.16, 1.04)) for k in range(-8, 10)], 0.006) * band(0.36, 1.02) * 0.5)
    cv.over('#7a9ab0', band(0.34, 0.37) * 0.4)
    spray = union(*[ell(0.06 + 0.10 * i, 0.48 + 0.01 * i, 0.06 + 0.02 * i, 0.05 + 0.012 * i, soft=6.0) for i in range(5)])
    cv.over('#f4f6f0', blur(spray, 0.02) * 0.8)
    biplane(cv, 0.64, 0.40, 0.56, d=1, col='#f0c020', ang=4)


@building(ERA, 'coast', tod='day', horizon=0.46, water='#2a6a90')
def hz_landing_craft_yard(cv):
    """A flat-bottomed landing boat on the slipway, its square bow ramp lowered, beside the boat shed."""
    S(cv, poly([(0.30, 0.62), (1.04, 0.62), (1.04, 1.04), (0.30, 1.04)]), vgrad('#c8c0b0', '#8a8478', 0.62, 1.0), bv=0.006, gl=0.2, sh=0.3)
    slip = poly([(1.04, 0.72), (1.04, 0.80), (-0.04, 1.06), (-0.04, 0.98)])        # the slipway, running down into the water
    cv.over(vgrad('#3a7aa0', '#1a4a6a', 0.80, 1.0), poly([(-0.04, 0.84), (0.40, 0.84), (0.40, 1.04), (-0.04, 1.04)]))
    S(cv, poly([(1.04, 0.70), (1.04, 1.04), (-0.04, 1.04), (-0.04, 0.96)]), vgrad('#b8b2a4', '#6a665c', 0.70, 1.0), bv=0.006, gl=0.2, sh=0.3)
    thin(cv, lines([((1.04, 0.725), (-0.04, 0.985)), ((1.04, 0.78), (-0.04, 1.04))], 0.012), '#6a5a4a', sh=0.2)
    cv.over('#2a5a80', poly([(-0.04, 0.92), (0.24, 0.92), (0.24, 1.04), (-0.04, 1.04)]) * 0.75)
    S(cv, rect(0.62, 0.26, 1.0, 0.62), vgrad('#a89070', '#6a5640', 0.26, 0.62), bv=0.008, gl=0.2, sh=0.4)
    S(cv, poly([(0.58, 0.28), (0.80, 0.14), (1.04, 0.28)]), '#6a7078', bv=0.008, gl=0.3, sh=0.3)
    cv.over('#5a4a34', lines([((x, 0.28), (x, 0.62)) for x in np.arange(0.64, 1.0, 0.03)], 0.004) * 0.5)
    D(cv, rect(0.70, 0.36, 0.94, 0.62), '#2a221a', depth=-1)
    # the boat in side view on the slip, bow down toward the water, its square ramp lowered onto the slip
    GR = '#7a8a9a'
    for x in (0.40, 0.66):                                                     # the cradle on the slip rails
        S(cv, poly([(x - 0.06, 0.74), (x + 0.06, 0.74), (x + 0.05, 0.87 - (x - 0.40) * 0.24), (x - 0.05, 0.89 - (x - 0.40) * 0.24)]), '#5a4a3a', bv=0.006, gl=0.2, sh=0.4)
    S(cv, poly([(0.28, 0.52), (0.84, 0.52), (0.86, 0.60), (0.80, 0.74), (0.30, 0.74)]), vgrad(lighten(GR, 0.2), darken(GR, 0.3), 0.52, 0.74), bv=0.014, gl=0.45, sh=0.5)
    D(cv, rect(0.29, 0.54, 0.84, 0.565), lighten(GR, 0.35))
    D(cv, rect(0.30, 0.70, 0.80, 0.74), '#2a3038')
    S(cv, rect(0.66, 0.40, 0.78, 0.53), darken(GR, 0.12), bv=0.006, gl=0.3, sh=0.3)            # the coxswain's armoured shield
    S(cv, ell(0.72, 0.39, 0.035, 0.024), '#5a6048', bv=0.006, gl=0.5, sh=0.1)
    D(cv, rect(0.28, 0.52, 0.32, 0.74), '#1e2228', depth=-1)                                   # the open bow
    ramp_ = poly([(0.30, 0.74), (0.27, 0.70), (0.07, 0.89), (0.11, 0.925)])                    # the square ramp, lowered
    S(cv, ramp_, vgrad(lighten(GR, 0.3), darken(GR, 0.2), 0.70, 0.925), bv=0.008, gl=0.5, sh=0.45)
    cv.over(darken(GR, 0.35), lines([((0.27 - 0.045 * k, 0.715 + 0.042 * k), (0.295 - 0.045 * k, 0.745 + 0.042 * k)) for k in range(1, 5)], 0.010) * 0.8)


@building(ERA, 'hall', horizon=0.80)
def hz_diesel_engine_works(cv):
    """A great black multi-cylinder diesel engine on its test bed in a tall erecting hall, the crane hook above."""
    full(cv, vgrad('#8aa0b0', '#4a5a68', 0.0, 0.80))
    for x in (0.10, 0.36, 0.64, 0.90):
        D(cv, rect(x - 0.08, 0.06, x + 0.08, 0.44), vgrad('#d8e8f0', '#9ab8c8', 0.06, 0.44), depth=-1)
        cv.over('#4a5a68', lines([((x, 0.06), (x, 0.44)), ((x - 0.08, 0.25), (x + 0.08, 0.25))], 0.008) * 0.7)
    cv.over(vgrad('#6a6a66', '#3a3a38', 0.80, 1.0), band(0.80, 1.02))
    S(cv, rect(-0.02, 0.06, 1.02, 0.11), '#e0b030', bv=0.006, gl=0.4, sh=0.4)            # the overhead crane girder
    cv.over('#2a2a2a', lines([((x, 0.06), (x + 0.04, 0.11)) for x in np.arange(0.0, 1.0, 0.06)], 0.006) * 0.6)
    S(cv, rect(0.44, 0.11, 0.56, 0.16), '#c89a20', bv=0.004, gl=0.4, sh=0.3)
    thin(cv, lines([((0.48, 0.16), (0.48, 0.27)), ((0.52, 0.16), (0.52, 0.27))], 0.008), '#3a3a3a', sh=0.1)
    S(cv, rect(0.45, 0.26, 0.55, 0.30), '#d8a030', bv=0.004, gl=0.4, sh=0.3)
    S(cv, arc(0.50, 0.34, 0.035, 0.035, 0, 270, 0.018), '#3a3a3a', bv=0.004, gl=0.6, sh=0.3)
    S(cv, rect(0.04, 0.80, 0.96, 0.90), '#a8a49a', bv=0.008, gl=0.2, sh=0.4)                # the test bed
    S(cv, rect(0.16, 0.52, 0.84, 0.80), vgrad('#3a3c40', '#141416', 0.52, 0.80), bv=0.012, gl=0.5, sh=0.45)
    for i in range(6):                                                         # cylinder heads
        x = 0.21 + i * 0.104
        S(cv, rrect(x - 0.042, 0.42, x + 0.042, 0.54, 0.012), '#2a2c30', bv=0.008, gl=0.6, sh=0.3)
        S(cv, rect(x - 0.03, 0.40, x + 0.03, 0.43), '#a8281e', bv=0.004, gl=0.5, sh=0.2)
    thin(cv, line([(0.18, 0.47), (0.84, 0.47)], 0.014), '#8a8a90', sh=0.2)
    S(cv, ell(0.10, 0.66, 0.09, 0.14), vgrad('#5a5c60', '#1e1e20', 0.52, 0.80), bv=0.02, gl=0.6, sh=0.4)   # the flywheel
    S(cv, ell(0.10, 0.66, 0.025, 0.04), '#8a8a90', bv=0.006, gl=0.6, sh=0.1)
    gauge(cv, 0.86, 0.62, 0.05)


@building(ERA, 'town', tod='day', horizon=0.66)
def hz_armoured_corps_training_school(cv):
    """A brick barracks; a tank on a plinth before it; the gate pillar carries a black beret with a silver badge."""
    b = house(cv, 0.44, 0.62, 0.80, 0.30, wall='#a84a32', roof='hip', roofc='#4a4e56', windows='rows', courses='brick', storeys=2)
    cv.over(vgrad('#b8ae98', '#8a826e', 0.62, 1.0), band(0.62, 1.02))
    S(cv, rect(0.88, 0.30, 0.98, 0.80), vgrad('#b8563a', '#7a3424', 0.30, 0.80), bv=0.008, gl=0.2, sh=0.4)   # gate pillar
    S(cv, rect(0.86, 0.28, 1.0, 0.32), '#d8d0c0', bv=0.004, gl=0.3, sh=0.3)
    S(cv, ell(0.93, 0.46, 0.07, 0.04), '#1a1a1e', bv=0.012, gl=0.3, sh=0.3)
    S(cv, ell(0.905, 0.475, 0.03, 0.015), '#1a1a1e', bv=0.006, gl=0.3, sh=0.1)
    S(cv, ell(0.95, 0.47, 0.018, 0.022), '#d8dce2', bv=0.006, gl=0.8, sh=0.1)
    thin(cv, line([(0.80, 0.80), (0.88, 0.60)], 0.012), '#2a2a2a', sh=0.2)
    S(cv, rect(0.10, 0.76, 0.80, 0.90), vgrad('#d8d2c4', '#9a9488', 0.76, 0.90), bv=0.008, gl=0.2, sh=0.45)   # the plinth
    S(cv, rect(0.08, 0.74, 0.82, 0.77), '#c8c2b4', bv=0.004, gl=0.3, sh=0.3)
    tank(cv, 0.44, 0.74, 0.62, d=1, col='#6a7048')


@building(ERA, 'desert', tod='dusk', horizon=0.70)
def hz_rocket_tracking_station(cv):
    """A tracking telescope on a heavy fork mount in a small hut whose roof is rolled back; a rocket's trail above."""
    trail = bez((0.10, 0.70), (0.20, 0.10), (0.62, 0.10), 30)
    cv.over('#fff4e0', blur(taper(trail, 0.006, 0.03), 0.01) * 0.8)
    glowdot(cv, 0.62, 0.10, 0.02, '#fffbe8', 1.0)
    S(cv, rect(0.40, 0.58, 0.96, 0.88), vgrad('#e8dcc8', '#a8987c', 0.58, 0.88), bv=0.008, gl=0.2, sh=0.4)
    S(cv, rect(0.82, 0.50, 1.04, 0.60), '#c8ccd2', bv=0.006, gl=0.4, sh=0.4)              # the rolled-back roof
    D(cv, rect(0.46, 0.70, 0.54, 0.88), '#3a2e24', depth=-1)
    cv.over('#2a2420', rect(0.42, 0.58, 0.82, 0.62) * 0.5)
    S(cv, rect(0.60, 0.48, 0.72, 0.60), '#4a4e56', bv=0.008, gl=0.4, sh=0.3)              # the pier and fork
    for k in (-1, 1):
        S(cv, poly([(0.66 + k * 0.06, 0.48), (0.66 + k * 0.04, 0.48), (0.66 + k * 0.05, 0.34), (0.66 + k * 0.08, 0.34)]), '#5a5e66', bv=0.006, gl=0.4, sh=0.3)
    tube = rot(rrect(0.40, 0.34, 0.90, 0.42, 0.03), 32, 0.66, 0.38)
    S(cv, tube, vgrad('#f2f2f0', '#9aa0a8', 0.2, 0.5), bv=0.014, gl=0.7, sh=0.4)
    S(cv, rot(ell(0.90, 0.38, 0.02, 0.045), 32, 0.66, 0.38), '#2a3a4a', bv=0.004, gl=0.8, sh=0.1)
    S(cv, ell(0.66, 0.38, 0.035), '#3a3e46', bv=0.006, gl=0.5, sh=0.2)
    S(cv, rect(0.10, 0.74, 0.30, 0.90), '#8a8e96', bv=0.006, gl=0.3, sh=0.35)
    thin(cv, line([(0.20, 0.74), (0.20, 0.56)], 0.010), '#5a5e66', sh=0.2)
    S(cv, ell(0.20, 0.54, 0.05, 0.03), '#d8dce2', bv=0.006, gl=0.6, sh=0.2)


@building(ERA, 'interior')
def hz_photomontage_studio(cv):
    """A collage of cut-out photographs, bold blocks and a gear wheel pinned to a board; scissors and paste pot."""
    full(cv, vgrad('#d8d0c0', '#9a9284', 0.0, 0.78))
    cv.over(vgrad('#7a5a3a', '#4a3424', 0.78, 1.0), band(0.78, 1.02))
    S(cv, rect(0.10, 0.08, 0.90, 0.76), '#2a2a2c', bv=0.01, gl=0.2, sh=0.45)
    S(cv, rect(0.13, 0.11, 0.87, 0.73), '#efe8d6', bv=0.004, gl=0.1, sh=0.0, ol=0.3)
    ph = rot(rect(0.17, 0.16, 0.50, 0.50), -6, 0.33, 0.33)                     # a photograph: factory chimneys
    S(cv, ph, vgrad('#b8b8b4', '#5a5a58', 0.16, 0.50), bv=0.004, gl=0.1, sh=0.35, ol=0.5)
    cv.over('#2a2a2a', rot(union(rect(0.22, 0.26, 0.26, 0.46), rect(0.31, 0.22, 0.35, 0.46), rect(0.20, 0.38, 0.46, 0.46)), -6, 0.33, 0.33) * 0.85)
    S(cv, rot(rect(0.40, 0.14, 0.86, 0.24), 20, 0.63, 0.19), '#d8281e', bv=0.004, gl=0.2, sh=0.35, ol=0.5)
    S(cv, ell(0.70, 0.48, 0.10), '#1a1a1a', bv=0.006, gl=0.2, sh=0.35, ol=0.5)
    gear(cv, 0.70, 0.48, 0.17, col='#c8ccd2', teeth=10)
    ph2 = rot(rect(0.20, 0.52, 0.48, 0.70), 8, 0.34, 0.61)
    S(cv, ph2, vgrad('#c8bca4', '#6a5e4c', 0.52, 0.70), bv=0.004, gl=0.1, sh=0.35, ol=0.5)
    cv.over('#2a2420', rot(union(ell(0.34, 0.58, 0.05, 0.035), ell(0.34, 0.58, 0.02, 0.02)), 8, 0.34, 0.61) * 0.85)
    cv.over('#f4f0e6', rot(ell(0.34, 0.58, 0.03, 0.02), 8, 0.34, 0.61) * 0.6)
    S(cv, rot(poly([(0.52, 0.56), (0.62, 0.72), (0.46, 0.72)]), 0, 0.5, 0.6), '#d8281e', bv=0.004, gl=0.2, sh=0.35, ol=0.5)
    for (x, y) in ((0.20, 0.17), (0.48, 0.18), (0.70, 0.36), (0.26, 0.54)):
        S(cv, ell(x, y, 0.014), '#e8c030', bv=0.004, gl=0.6, sh=0.2)
    scissors(cv, 0.30, 0.88, 0.20, col='#d8dde4', grip='#2a2a2a', ang=-20)
    S(cv, union(rect(0.66, 0.80, 0.82, 0.94), ell(0.74, 0.80, 0.08, 0.02)), vgrad('#f2f0ea', '#a8a49a', 0.78, 0.94), bv=0.01, gl=0.5, sh=0.4)
    thin(cv, line([(0.76, 0.80), (0.86, 0.66)], 0.016), '#a87a3a', sh=0.2)


@building(ERA, 'industrial', tod='dusk', horizon=0.80)
def hz_catalyst_works(cv):
    """Rows of steel reactor tubes, one cut open to show the catalyst pellets, the manifold pipes and a gauge."""
    xs = np.linspace(0.14, 0.86, 6)
    for i, x in enumerate(xs):
        w = 0.05
        S(cv, union(rect(x - w, 0.24, x + w, 0.86), ell(x, 0.24, w, 0.02)), hgrad('#eef0f2', '#6a7078', x - w, x + w), bv=0.012, gl=0.7, sh=0.4)
        for y in (0.36, 0.56, 0.76):
            D(cv, rect(x - w, y, x + w, y + 0.015), '#8a9098')
    cut = rect(xs[2] - 0.035, 0.42, xs[2] + 0.035, 0.74)
    cv.over('#1e1610', rect(xs[2] - 0.042, 0.41, xs[2] + 0.042, 0.75))
    cv.over('#3a2a1a', cut)
    rng = cv.rng
    cv.over('#e0a040', ells([(xs[2] - 0.03 + 0.06 * rng.random(), 0.43 + 0.30 * rng.random(), 0.010, 0.008) for _ in range(40)]) * cut)
    S(cv, rect(0.06, 0.16, 0.94, 0.21), vgrad('#c8ccd2', '#6a7078', 0.16, 0.21), bv=0.01, gl=0.6, sh=0.4)
    for x in xs:
        S(cv, rect(x - 0.012, 0.19, x + 0.012, 0.25), '#8a9098', bv=0.004, gl=0.5, sh=0.2)
    S(cv, rect(0.04, 0.84, 0.96, 0.89), '#a8281e', bv=0.008, gl=0.5, sh=0.4)
    gauge(cv, 0.68, 0.62, 0.10)


@building(ERA, 'hall', horizon=0.82)
def hz_isotope_separation_plant(cv):
    """An oval racetrack of great magnet tanks in a vast hall, operators at the control panels in front."""
    full(cv, vgrad('#c8ccc0', '#8a9088', 0.0, 0.30))
    cv.over(vgrad('#a8ac9c', '#6a6e60', 0.30, 1.0), band(0.30, 1.02))
    thin(cv, lines([((x, 0.0), (x, 0.30)) for x in np.arange(0.0, 1.05, 0.125)], 0.010), '#6a6e64', sh=0.1)
    cx, cy, rx, ry = 0.50, 0.46, 0.42, 0.14
    n = 22
    for i in sorted(range(n), key=lambda i: math.sin(2 * math.pi * i / n)):
        a = 2 * math.pi * i / n
        x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
        f = 0.75 + 0.25 * (math.sin(a) + 1) / 2
        w, h = 0.040 * f, 0.10 * f
        S(cv, rrect(x - w / 2, y - h, x + w / 2, y, 0.008), vgrad('#5a8a8a', '#24484a', y - h, y), bv=0.006, gl=0.5, sh=0.3)
        D(cv, rect(x - w / 2, y - h * 0.62, x + w / 2, y - h * 0.5), '#c8a040')
    S(cv, ell(cx, cy - 0.03, rx * 0.78, ry * 0.55), '#7a7e70', bv=0.006, gl=0.1, sh=0.0, ol=0.3)
    S(cv, rect(0.0, 0.70, 1.0, 0.86), vgrad('#5a6458', '#3a4238', 0.70, 0.86), bv=0.008, gl=0.3, sh=0.4)   # control panels
    for x in np.arange(0.06, 0.96, 0.10):
        gauge(cv, x + 0.03, 0.75, 0.025, ang=-60 + 40 * math.sin(x * 20), face='#f4f0e2', rim='#2a2e2a')
    cv.over('#e8d020', ells([(x, 0.82, 0.008, 0.008) for x in np.arange(0.04, 0.98, 0.05)]) * 0.9)
    for (x, c) in ((0.20, '#3a5a8a'), (0.50, '#8a3a3a'), (0.80, '#4a6a4a')):
        busts(cv, [x], 0.97, 0.12, [c], hats=('bun',))


@building(ERA, 'town', tod='storm', horizon=0.60)
def hz_decontamination_station(cv):
    """A low concrete station with shower doors and a hose rack, two workers in rubber suits and respirators."""
    S(cv, rect(0.04, 0.34, 0.96, 0.80), vgrad('#c8c4b8', '#8a867c', 0.34, 0.80), bv=0.008, gl=0.15, sh=0.4)
    S(cv, rect(0.02, 0.30, 0.98, 0.35), '#7a766c', bv=0.006, gl=0.2, sh=0.3)
    cv.over('#e0c020', union(*[poly([(x, 0.35), (x + 0.04, 0.35), (x + 0.0, 0.39), (x - 0.04, 0.39)]) for x in np.arange(0.06, 0.98, 0.08)]) * rect(0.04, 0.35, 0.96, 0.39))
    cv.over('#1a1a1a', union(*[poly([(x + 0.04, 0.35), (x + 0.08, 0.35), (x + 0.04, 0.39), (x + 0.0, 0.39)]) for x in np.arange(0.06, 0.98, 0.08)]) * rect(0.04, 0.35, 0.96, 0.39) * 0.9)
    for x in (0.30, 0.52, 0.74):
        D(cv, rect(x - 0.07, 0.46, x + 0.07, 0.80), '#3a5a6a', depth=-1)
        S(cv, ell(x, 0.50, 0.03, 0.012), '#c8ccd2', bv=0.004, gl=0.6, sh=0.1)
        cv.over('#bfe0f0', lines([((x + k * 0.012, 0.52), (x + k * 0.02, 0.62)) for k in (-1, 0, 1)], 0.006) * 0.7)
    S(cv, ell(0.12, 0.56, 0.06), '#c83a2a', bv=0.012, gl=0.5, sh=0.4)          # the hose reel
    S(cv, ring(0.12, 0.56, 0.04, 0.04, 0.012), '#8a2a1e', bv=0.004, gl=0.4, sh=0)
    S(cv, ell(0.12, 0.56, 0.014), '#c8ccd2', bv=0.004, gl=0.6, sh=0)
    thin(cv, line([(0.12, 0.62), (0.14, 0.80), (0.24, 0.90)], 0.012), '#c83a2a', sh=0.2)
    cv.over('#6a6860', band(0.80, 1.02))
    for (x, d, c) in ((0.42, 1, '#e8c030'), (0.66, -1, '#5a7a4a')):
        P = figure(cv, x, 0.97, 0.36, d=d, pose='stand', coat=c, legs=darken(c, 0.1), hat='hood', hatc=c, skin='#3a3c34')
        gasmask(cv, P, 0.36, d=d)
        for k in ('a1', 'a2'):
            hx, hy = P[k][1]
            S(cv, ell(hx, hy, 0.022), '#2a2a2a', bv=0.006, gl=0.4, sh=0.1)
        S(cv, rect(P['p'][0] - 0.06, 0.93, P['p'][0] + 0.06, 0.97), '#2a2a2a', bv=0.004, gl=0.3, sh=0.2)


@building(ERA, 'interior')
def hz_cine_club(cv):
    """A small dark screening room: the projector's beam over rows of folding seats onto a screen with an eye."""
    full(cv, vgrad('#141828', '#0a0c16', 0.0, 1.0))
    scr = rect(0.22, 0.14, 0.78, 0.48)
    S(cv, rect(0.20, 0.12, 0.80, 0.50), '#2a2a30', bv=0.006, gl=0.2, sh=0.3)
    cv.over(vgrad('#f4f2ea', '#c8c4b8', 0.14, 0.48), scr)
    eye = inter(ell(0.50, 0.46, 0.26, 0.22), ell(0.50, 0.16, 0.26, 0.22))      # an almond: two circles' overlap
    cv.over('#1a1a1e', sub(inter(ell(0.50, 0.475, 0.28, 0.24), ell(0.50, 0.145, 0.28, 0.24)), eye) * 0.95)
    cv.over('#5a7a9a', ell(0.50, 0.31, 0.075) * eye)
    cv.over('#0a0a0e', ell(0.50, 0.31, 0.035) * 0.95)
    cv.over('#ffffff', ell(0.475, 0.29, 0.015) * 0.9)
    cv.add('#cfe0ff', blur(poly([(0.86, 0.02), (0.92, 0.04), (0.78, 0.48), (0.22, 0.48), (0.22, 0.14)]), 0.02) * 0.22)
    glowdot(cv, 0.89, 0.03, 0.03, '#ffffff', 1.0)
    for r, (y, s) in enumerate(((0.62, 0.06), (0.74, 0.08), (0.88, 0.10))):
        for x in np.arange(0.06 - 0.03 * r, 1.0, s * 1.5):
            S(cv, rrect(x - s * 0.55, y - s * 0.7, x + s * 0.55, y + s * 0.2, s * 0.15), '#8a2a2a', bv=s * 0.15, gl=0.4, sh=0.3)
            D(cv, rect(x - s * 0.55, y + s * 0.2, x + s * 0.55, y + s * 0.35), '#5a1a1a')
    busts(cv, [0.30, 0.64], 0.72, 0.10, ['#2a2a34', '#3a2a2a'], hats=('hair',), dim=0.3)


@building(ERA, 'hall', horizon=0.82)
def hz_aircraft_overhaul_depot(cv):
    """A propeller aircraft on trestles in a hangar, its engine cowling off, a mechanic up a ladder at the engine."""
    full(cv, vgrad('#4a5448', '#2a3028', 0.0, 0.82))
    for x in np.arange(-0.1, 1.1, 0.2):
        thin(cv, line([(x, 0.0), (x + 0.1, 0.12), (x + 0.2, 0.0)], 0.010), '#6a7468', sh=0.1)
    D(cv, rect(0.0, 0.40, 1.0, 0.82), '#5a6458', depth=-1)
    cv.over('#c8d8e0', rect(0.06, 0.44, 0.94, 0.62) * 0.4)
    cv.over(vgrad('#8a8a84', '#4a4a46', 0.82, 1.0), band(0.82, 1.02))
    AL = '#c8ccd2'
    fus = poly([(0.30, 0.46), (0.96, 0.50), (1.02, 0.56), (0.96, 0.60), (0.30, 0.62)])
    S(cv, fus, vgrad('#f2f4f6', '#8a9098', 0.46, 0.62), bv=0.014, gl=0.7, sh=0.4)
    S(cv, poly([(0.86, 0.50), (0.94, 0.30), (0.99, 0.30), (0.98, 0.52)]), AL, bv=0.008, gl=0.6, sh=0.3)
    D(cv, union(*[rect(x, 0.50, x + 0.03, 0.535) for x in np.arange(0.44, 0.80, 0.06)]), '#2a3a4a')
    S(cv, poly([(0.40, 0.60), (0.74, 0.60), (0.64, 0.70), (0.44, 0.70)]), darken(AL, 0.1), bv=0.008, gl=0.5, sh=0.3)
    S(cv, ell(0.27, 0.54, 0.05, 0.10), '#3a3a3e', bv=0.01, gl=0.4, sh=0.3)          # the bare radial engine
    for a in range(0, 360, 40):
        x, y = 0.27 + 0.05 * math.cos(math.radians(a)) * 0.8, 0.54 + 0.10 * math.sin(math.radians(a)) * 0.8
        S(cv, rot(rrect(x - 0.025, y - 0.012, x + 0.025, y + 0.012, 0.008), -a, x, y), '#7a7a80', bv=0.004, gl=0.6, sh=0.1)
    S(cv, ell(0.27, 0.54, 0.018), '#a8a8b0', bv=0.004, gl=0.7, sh=0.1)
    S(cv, rect(0.21, 0.30, 0.23, 0.78), '#2a2a2c', bv=0.004, gl=0.4, sh=0.2)          # the propeller, one blade up
    S(cv, union(ell(0.34, 0.82, 0.10, 0.04), rect(0.24, 0.76, 0.44, 0.82)), '#a8b0b8', bv=0.01, gl=0.6, sh=0.35)   # the cowling ring on the floor
    for x in (0.42, 0.78):
        thin(cv, lines([((x - 0.05, 0.86), (x, 0.62)), ((x + 0.05, 0.86), (x, 0.62))], 0.014), '#c8a030', sh=0.3)
        S(cv, rect(x - 0.04, 0.61, x + 0.04, 0.64), '#c8a030', bv=0.004, gl=0.4, sh=0.2)
    thin(cv, lines([((0.10, 0.90), (0.14, 0.40)), ((0.18, 0.90), (0.20, 0.40))] + [((0.105 + 0.005 * k, 0.86 - 0.09 * k), (0.183 + 0.003 * k, 0.86 - 0.09 * k)) for k in range(5)], 0.010), '#d8b040', sh=0.3)
    figure(cv, 0.17, 0.58, 0.26, d=1, pose='work', coat='#3a4a6a', legs='#3a4a6a', hat='cap', hatc='#2a3a5a', skin=SKINS[1])


@building(ERA, 'mountain', tod='day', horizon=0.72)
def hz_microwave_relay_station(cv):
    """A tall steel relay tower on a hilltop carrying horn antennas aimed in different directions."""
    S(cv, poly([(-0.04, 1.02), (-0.04, 0.84), (0.30, 0.76), (0.70, 0.75), (1.04, 0.84), (1.04, 1.02)]), vgrad('#7aa050', '#4a7034', 0.75, 1.0), bv=0.01, gl=0.15, sh=0.3)
    lattice_tower(cv, 0.50, 0.80, 0.22, 0.24, 0.10, col='#4a4e56', lw=0.014)
    S(cv, rect(0.40, 0.20, 0.60, 0.24), '#5a5e66', bv=0.004, gl=0.4, sh=0.3)
    S(cv, rect(0.42, 0.46, 0.58, 0.49), '#5a5e66', bv=0.004, gl=0.4, sh=0.3)
    horn(cv, 0.40, 0.14, 0.24, d=-1)
    horn(cv, 0.60, 0.14, 0.24, d=1)
    horn(cv, 0.42, 0.40, 0.18, d=-1, col='#dcdfe2')
    horn(cv, 0.58, 0.40, 0.18, d=1, col='#dcdfe2')
    S(cv, rect(0.30, 0.74, 0.46, 0.82), '#e8e4dc', bv=0.006, gl=0.2, sh=0.4)
    S(cv, rect(0.29, 0.72, 0.47, 0.75), '#8a8478', bv=0.004, sh=0.2)
    D(cv, rect(0.36, 0.77, 0.40, 0.82), '#3a3a40', depth=-1)


@building(ERA, 'workshop', horizon=0.62)
def hz_turbine_blade_foundry(cv):
    """A fan of curved, polished turbine blades on the bench before a glowing casting furnace."""
    full(cv, vgrad('#3a2a22', '#1e1612', 0.0, 0.62))
    S(cv, union(rect(0.22, 0.10, 0.78, 0.62), ell(0.50, 0.10, 0.28, 0.08)), vgrad('#7a4a32', '#4a2a1a', 0.02, 0.62), bv=0.012, gl=0.2, sh=0.4)
    cv.over('#3a2216', lines([((0.22, y), (0.78, y)) for y in np.arange(0.14, 0.62, 0.05)], 0.006) * 0.5)
    mouth = union(ell(0.50, 0.32, 0.16, 0.10) * band(-9, 0.32), rect(0.34, 0.32, 0.66, 0.50))
    cv.over(rgrad(0.50, 0.42, 0.22, '#fff0a0', '#e04a10'), mouth)
    cv.glow(mouth, '#ff8a2a', 0.08, 0.6)
    cv.over(vgrad('#5a4a3e', '#2a221c', 0.62, 1.0), band(0.62, 1.02))
    S(cv, rect(-0.02, 0.66, 1.02, 0.74), vgrad('#6a6a6e', '#3a3a3e', 0.66, 0.74), bv=0.008, gl=0.4, sh=0.4)
    S(cv, rect(-0.02, 0.74, 1.02, 0.80), '#3a3a3e', bv=0.004, sh=0.3)
    px, py = 0.50, 0.90
    for k, a in enumerate(np.linspace(150, 30, 7)):
        r = math.radians(a)
        tip = (px + 0.44 * math.cos(r), py - 0.44 * math.sin(r))
        mid = (px + 0.26 * math.cos(r + 0.10), py - 0.26 * math.sin(r + 0.10))
        pts = bez((px + 0.10 * math.cos(r), py - 0.10 * math.sin(r)), mid, tip, 12)
        blade = taper(pts, 0.05, 0.075)
        S(cv, blade, vgrad('#ffffff', '#8a9098', 0.40, 0.90), bv=0.012, gl=0.9, sh=0.35)
        cv.add('#ffb060', blade * 0.12)
    S(cv, ell(px, py, 0.08, 0.05), '#5a5c60', bv=0.012, gl=0.6, sh=0.3)


@building(ERA, 'lab', horizon=0.82)
def hz_silicon_refinery(cv):
    """A float-zone furnace: a long grey silicon rod clamped upright, a glowing heater ring melting a zone along it."""
    S(cv, rect(0.30, 0.04, 0.70, 0.12), '#5a6068', bv=0.008, gl=0.5, sh=0.4)
    S(cv, rect(0.30, 0.82, 0.70, 0.94), '#5a6068', bv=0.008, gl=0.5, sh=0.4)
    for x in (0.33, 0.67):
        thin(cv, line([(x, 0.12), (x, 0.82)], 0.016), '#9aa0a8', sh=0.2)
    glass = rect(0.38, 0.12, 0.62, 0.82)
    cv.over('#cfe8f4', glass * 0.25)
    cv.add('#ffffff', line([(0.40, 0.14), (0.40, 0.80)], 0.010) * 0.4)
    S(cv, rect(0.46, 0.12, 0.54, 0.16), '#2a2e34', bv=0.004, gl=0.5, sh=0.2)
    rod = union(rrect(0.45, 0.16, 0.55, 0.50, 0.02), rrect(0.46, 0.56, 0.54, 0.80, 0.02))
    S(cv, rod, hgrad('#a8acb4', '#3a3e46', 0.45, 0.55), bv=0.02, gl=0.8, sh=0.3)
    S(cv, rect(0.47, 0.49, 0.53, 0.57), rgrad(0.50, 0.53, 0.05, '#fff8c0', '#ff7a1a'), bv=0.01, gl=0.6, sh=0.1)
    cv.glow(ell(0.50, 0.53, 0.06, 0.04), '#ff8a2a', 0.08, 0.9)
    S(cv, ell(0.50, 0.53, 0.13, 0.035) * sub(band(-9, 9), ell(0.50, 0.53, 0.07, 0.018)), '#e88a3a', bv=0.008, gl=0.7, sh=0.2)
    cv.glow(ring(0.50, 0.53, 0.10, 0.027, 0.012), '#ffb060', 0.04, 0.6)
    S(cv, rect(0.47, 0.80, 0.53, 0.82), '#2a2e34', bv=0.004, gl=0.5, sh=0.2)
    S(cv, rect(0.76, 0.40, 0.96, 0.94), vgrad('#e8ecf0', '#a8b0b8', 0.40, 0.94), bv=0.01, gl=0.3, sh=0.4)
    D(cv, rect(0.79, 0.44, 0.93, 0.56), '#0e2a3a', depth=-1)
    cv.over('#5aff9a', line([(0.80, 0.52), (0.84, 0.48), (0.88, 0.51), (0.92, 0.47)], 0.008) * 0.9)
    for y in (0.62, 0.70):
        glowdot(cv, 0.82, y, 0.012, '#5aff9a' if y < 0.66 else '#ffb030', 0.8)


if __name__ == '__main__':
    run(__name__, ICONS, 'r17_ft', procs=2)
