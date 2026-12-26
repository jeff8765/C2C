"""Horizons round 9 "Firmament" - painter r9-science: batches BS ("Instruments") and BL ("Laboratories").

    BS  33 icons (5 National Wonders with a splash): telescopes, detectors, surveys of orbital cities
    BL  34 icons (5 National Wonders with a splash): laboratories of orbital cities

Finishes: ordinary buildings of orbital cities fin(cv, 'steel'); National Wonders fin(cv, 'silver', 'silver'), icon
and splash from ONE scene function (icon mode paints the icon brief, splash mode the splash brief).

The danger of these two batches is sixty-seven grey machines on black. So every telescope has its own shape (a
ranging dome, a sunshield stack, a crystal ring, an occulting disc, a baffle tube, a row of small tubes, a magnifier,
a dome on a hull, cross antennas in a lunar shadow ...), outside scenes get a PLACE (Earth's limb, a close Sun, an
icy moon, a banded giant, a far dark), and most laboratories are ROOMS with people and one telling object, with one
sign that this is not Earth (a window strip of stars or Earth, or the habitat's ground curving up outside).

No text, letters or digits anywhere; no flags of present-day nations (the pennants are plain shapes); no logos.

Render (from HZ\\art; ONE process each, at most two at a time):
    python icons_r9_science.py [ids]                    -> out/png, out/big; sheets out/r9_science_icon_N.png
    PAINT_MODE=splash python icons_r9_science.py [ids]  -> out/splash; sheets out/r9_science_splash_N.png
    python icons_r9_science.py --sheets                 -> only rebuild the sheets from the existing pictures
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
from icons_r2_fw_a import rects, lines, ells, polys, fig, bez, blade, globe
from icons_r6_outbound import starfield, sunstar, orb, rock_field, lump, bowl, human, rotf

ICONS = {}
SPLASH_IDS = []
ICON = (MODE == 'icon')
SHEET_ICONS, SHEET_SPLASH = 15, 9


def scene(f):
    ICONS[f.__name__] = f
    return f


def nw(f):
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


def inside(cv, m, fn):
    """Run fn(cv) and keep what it painted only inside mask m."""
    keep = cv.img.copy()
    fn(cv)
    a = np.clip(m, 0, 1)[..., None]
    cv.img = keep * (1 - a) + cv.img * a


def edge(m, w=None):
    e = blur(m, w or mw(0.006, 0.0018))
    return np.clip(1 - np.abs(e - 0.5) * 2.6, 0, 1)


def glowdot(cv, x, y, r, col, g=2.5, a=1.0):
    m = ell(x, y, r, soft=1.0)
    cv.glow(m, col, r * g, 0.9 * a)
    cv.add(lighten(col, 0.6), m * a)


def beam(cv, pts, col, w, glow=None, core=0.9, a=1.0):
    """A glowing thin line of light along pts."""
    m = line(pts, w, soft=1.0)
    cv.glow(m, col, glow or w * 3, 0.8 * a)
    cv.add(col, m * a)
    cv.add(lighten(col, 0.7), line(pts, w * 0.4, soft=1.0) * core * a)
    return m


def radial(cx, cy, r):
    return np.clip(1 - np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2) / r, 0, 1)


def tex(cv, col, scale=10, k=0.12, octv=3):
    n = noise(cv.rng, scale, octv)
    c = col if isinstance(col, np.ndarray) and col.ndim == 3 else full3(col)
    return np.clip(c * (1 - k / 2 + k * n)[..., None], 0, 1)


def arrow_m(x0, y0, x1, y1, w, hl=None, hw=None):
    """Arrow from (x0, y0) to its tip (x1, y1)."""
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    hl = hl or w * 3.2
    hw = hw or w * 2.6
    bx, by = x1 - ux * hl, y1 - uy * hl
    head = poly([(x1, y1), (bx - uy * hw, by + ux * hw), (bx + uy * hw, by - ux * hw)])
    return union(line([(x0, y0), (bx + ux * hl * 0.3, by + uy * hl * 0.3)], w), head)


def raised_hand(cv, x, y, ang, skin, sleeve, point=False, k=1.0):
    """A raised hand with an open palm (or a pointing index finger), its forearm in a sleeve. (x, y) = the wrist."""
    P = rotf(x, y, ang)
    fore = line([P(0, 0.0), P(0, 0.45)], 0.040 * k)
    palm = ell(*P(0, -0.034 * k), 0.031 * k, 0.037 * k)
    fing = Z()
    for j, (du, a) in enumerate(((-0.021, -12), (-0.007, -4), (0.007, 4), (0.021, 12))):
        L = (0.062 if j == 1 else 0.016) * k if point else (0.044 - 0.006 * abs(j - 1.5)) * k
        b0 = P(du * k, -0.060 * k)
        tip = P(du * k + L * math.sin(math.radians(a)), -0.060 * k - L * math.cos(math.radians(a)))
        fing = union(fing, line([b0, tip], 0.014 * k))
    thumb = line([P(-0.026 * k, -0.022 * k), P(-0.052 * k, -0.058 * k)], 0.015 * k)
    S(cv, union(fore, palm, fing, thumb), skin, bv=0.008 * k, gl=0.3, sh=0.3, ol=0.6)
    S(cv, line([P(0, 0.11 * k), P(0, 0.48)], 0.058 * k), sleeve, bv=0.014 * k, gl=0.2, sh=0.2, ol=0.6)


def glass_back(cv, cx, cy, r, tint='#cfe8ff', a=0.16):
    m = ell(cx, cy, r, soft=1.2)
    cv.over(tint, m * a)
    cv.mul(np.clip(m - ell(cx - r * 0.1, cy - r * 0.12, r * 0.92, soft=6), 0, 1), 0.25)
    return m


def glass_front(cv, cx, cy, r, rim='#e8f6ff', k=1.0):
    m = ell(cx, cy, r, soft=1.2)
    cv.add(rim, np.clip(m - ell(cx + r * 0.03, cy + r * 0.03, r * 0.93, soft=4), 0, 1) * 0.5 * k)
    hl = rot(ell(cx - r * 0.42, cy - r * 0.46, r * 0.26, r * 0.11, soft=3), 40, cx - r * 0.42, cy - r * 0.46)
    cv.add('#ffffff', hl * 0.75 * k)
    cv.add(rim, arc(cx, cy, r * 0.84, r * 0.84, 25, 120, r * 0.05, soft=3) * 0.25 * k)
    cv.over('#0a0e14', edge(m, mw(0.005, 0.002)) * 0.45)
    return m


def galaxy(cv, x, y, r, ang=0.0, tilt=0.55, col='#c8b8ff', core='#fff2d8', arms=2, a=1.0, wind=1.6, n=None):
    """A small spiral galaxy: arms of soft dots along log spirals, a bright core."""
    n = n or (14 if ICON else 30)
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    es = []
    for k in range(arms):
        for i in range(n):
            t = i / float(n - 1)
            th = t * wind * math.pi + k * 2 * math.pi / arms
            rr = r * (0.18 + 0.82 * t)
            u, v = rr * math.cos(th), rr * math.sin(th) * tilt
            dr = r * (0.12 - 0.07 * t)
            es.append((x + u * ca + v * sa, y - u * sa + v * ca, dr, dr))
    m = blur(ells(es, soft=1.0), r * 0.07)
    cv.add(col, np.clip(m * 1.4, 0, 1) * 0.8 * a)
    cm = rot(ell(x, y, r * 0.30, r * 0.30 * tilt, soft=2.0), ang, x, y)
    cv.glow(cm, core, r * 0.3, 0.7 * a)
    cv.add(core, cm * 0.8 * a)


def blob_gal(cv, x, y, rx, ry, ang, col, a=1.0):
    m = rot(ell(x, y, rx, ry, soft=1.5), ang, x, y)
    cv.glow(m, col, max(rx, ry) * 0.6, 0.6 * a)
    cv.add(lighten(col, 0.4), m * 0.6 * a)


def sci(cv, x, base, s, d=1, coat='#eef0ee', skin='#c89a74', hair='#2a1e16', arm=0, arm2=0, legs='#343848', lean=0.0,
        back=False, stride=0.0, sh=0.25):
    """A researcher in a lab coat (or any clothes)."""
    return human(cv, x, base, s, d, body=coat, skin=skin, hair=hair, arm=arm, arm2=arm2, stride=stride, lean=lean, back=back,
                 legs=legs, sh=sh)


SKINS = ('#c89a74', '#8a5a3c', '#e8c0a0', '#5a3a28', '#d8a87a', '#a8724a')
HAIRS = ('#2a1e16', '#1a1410', '#8a5a2a', '#c8c0b0', '#4a2a18', '#d8b060')


def bench(cv, x0, x1, y, h=0.07, d=0.07, col='#c8ccd2', front=None):
    """Lab bench / table: top surface receding from the front edge at y, front panel of height h."""
    top = poly([(x0, y), (x1, y), (x1 - d * 0.5, y - d), (x0 + d * 0.5, y - d)])
    fr = rect(x0, y, x1, y + h)
    S(cv, union(top, fr), darken(col, 0.25), bv=0.004, gl=0.1, sh=0.35)
    D(cv, top, lighten(col, 0.08), bv=0.006, gl=0.35)
    D(cv, fr, front or darken(col, 0.3), bv=0.006, gl=0.2)
    return top, fr


def monitor(cv, x0, y0, x1, y1, scr='#3ab0ff', frame='#2a2e36', kind='bars', stand=True):
    if stand:
        S(cv, rect((x0 + x1) / 2 - 0.008, y1, (x0 + x1) / 2 + 0.008, y1 + 0.04), frame, bv=0.003, sh=0.2)
    S(cv, rrect(x0, y0, x1, y1, 0.008), frame, bv=0.006, gl=0.3, sh=0.3)
    sm = rect(x0 + 0.012, y0 + 0.012, x1 - 0.012, y1 - 0.012)
    cv.over(darken(scr, 0.75), sm)
    cv.glow(sm, scr, 0.02, 0.3)
    w = mw(0.008, 0.003)
    if kind == 'bars':
        m = Z()
        hh = (y1 - y0 - 0.03) / 4
        for i in range(4):
            yy = y0 + 0.02 + hh * (i + 0.5)
            m = union(m, rect(x0 + 0.02, yy - w / 2, x0 + 0.02 + (x1 - x0 - 0.04) * (0.4 + 0.5 * ((i * 37) % 7) / 7.0), yy + w / 2))
        cv.add(scr, m * sm)
    elif kind == 'wave':
        pts = [(x0 + 0.02 + (x1 - x0 - 0.04) * t / 30.0, (y0 + y1) / 2 + (y1 - y0) * 0.22 * math.sin(t * 0.9) * (0.4 + 0.6 * (t % 5) / 5.0))
               for t in range(31)]
        cv.add(scr, line(pts, w, soft=1.0) * sm)
    elif kind == 'graph':
        pts = [(x0 + 0.02 + (x1 - x0 - 0.04) * t / 8.0, y1 - 0.02 - (y1 - y0 - 0.04) * (t / 8.0) ** 1.4) for t in range(9)]
        cv.add(scr, line(pts, w, soft=1.0) * sm)
    return sm


def small_sat(cv, x, y, s, ang=0.0, body='#d8b050', panel='#2a4aa0', light=True):
    """A small box satellite with two solar wings; returns the body mask."""
    P = rotf(x, y, ang)
    bm = polys([[P(-0.22 * s, -0.2 * s), P(0.22 * s, -0.2 * s), P(0.22 * s, 0.2 * s), P(-0.22 * s, 0.2 * s)]])
    wl = polys([[P(-0.95 * s, -0.13 * s), P(-0.30 * s, -0.13 * s), P(-0.30 * s, 0.13 * s), P(-0.95 * s, 0.13 * s)],
                [P(0.30 * s, -0.13 * s), P(0.95 * s, -0.13 * s), P(0.95 * s, 0.13 * s), P(0.30 * s, 0.13 * s)]])
    yoke = lines([(P(-0.30 * s, 0), P(-0.22 * s, 0)), (P(0.22 * s, 0), P(0.30 * s, 0))], mw(0.008, max(0.002, s * 0.03)))
    S(cv, yoke, '#9aa0a8', bv=0, sh=0, ol=0.3)
    S(cv, wl, panel, bv=0.004, gl=0.5, sh=0.2, ol=0.5, ow=mw(0.008, 0.003))
    if not ICON or s > 0.08:
        gm = lines([(P(u * s, -0.13 * s), P(u * s, 0.13 * s)) for u in (-0.73, -0.52, 0.52, 0.73)], mw(0.004, 0.0015))
        cv.mul(gm * wl, 0.4)
    S(cv, bm, body, bv=0.01 if ICON else 0.004, gl=0.6, sh=0.2, ol=0.55, ow=mw(0.008, 0.003))
    return bm


def scope_tube(cv, x, y, L, Dm, ang, col='#e8ecf0', ap='#0c1016', shade=True, ring='#9aa0aa'):
    """A telescope tube; (x, y) = centre of its back end, pointing along ang (degrees CCW)."""
    P = rotf(x, y, ang)
    r = Dm / 2
    body = polys([[P(0, -r), P(L, -r), P(L, r), P(0, r)]])
    S(cv, body, col, bv=r * 0.5, gl=0.5, sh=0.3)
    if shade:
        cut = polys([[P(L * 0.78, -r * 1.02), P(L * 1.02, -r * 1.02), P(L * 1.02, r * 0.1)]])
        cv.over(ap, cut * body * 0.85)
    cv.over(ring, lines([(P(L * f, -r), P(L * f, r)) for f in (0.25, 0.5)], mw(0.008, 0.0025)) * body * 0.7)
    fx, fy = P(L, 0)
    a = math.radians(ang)
    S(cv, rot(ell(fx, fy, r * 0.35, r * 1.0), ang, fx, fy), ap, bv=0, gl=0, sh=0, ol=0.5)
    return body, (fx, fy)


# ---------------------------------------------------------------- rooms
def _view(cv, kind, y0, y1, seed=0):
    h = y1 - y0
    if kind in ('stars', 'earth', 'asteroid', 'sat'):
        cv.fill(vgrad('#02040c', '#0b1634', y0, y1))
        starfield(cv, 140, 0.9, big=1, size=mw(1.2, 1.0))
        if kind == 'earth':
            globe(cv, 0.62, y1 + 1.05, 1.15, '#2a6ac8', land='#4f8a4a', atmo='#8fd0ff', light=(-0.2, -0.95), scale=3.0)
        if kind == 'asteroid':
            lump(cv, 0.72, y0 + h * 0.55, h * 0.42, '#7a6a5a', seed=seed + 3)
    elif kind in ('land', 'ring'):
        cv.fill(vgrad('#f4f8fc', '#a8c8e4', y0, y1))
        if kind == 'land':
            yl = y1 - h * 0.08 - h * 0.85 * np.clip(((XN - 0.5) / 0.75) ** 2, 0, 1.5)
        else:
            yl = y1 - h * 0.05 - h * 0.95 * np.clip((XN - XMIN) / (XMAX - XMIN), 0, 1) ** 1.6
        lm = np.clip((YN - yl) * U / 1.5, 0, 1)
        n = noise(cv.rng, 16, 3)
        col = full3('#5f9a48') * (0.75 + 0.5 * n)[..., None]
        fields = np.clip((noise(cv.rng, 9, 2) - 0.55) * 6, 0, 1)
        col = col * (1 - 0.6 * fields[..., None]) + C('#c8b85a') * 0.6 * fields[..., None]
        houses = np.clip((noise(cv.rng, 60, 1) - 0.72) * 8, 0, 1) * np.clip((YN - yl) * U / 3 - 0.5, 0, 1)
        col = col * (1 - houses[..., None]) + C('#f2ece0') * houses[..., None]
        cv.over(np.clip(col, 0, 1), lm)
        hz = np.clip(1 - (YN - y0) / h, 0, 1) ** 1.2
        cv.over('#dfeaf4', lm * hz * 0.7)
        cv.add('#ffffff', np.clip(1 - np.abs(YN - (y0 + h * 0.18)) / (h * 0.07), 0, 1) * 0.6)


def room(cv, wall, floor=None, fy=0.76, win='stars', shape='strip', wy=(0.07, 0.25), frame='#3e434c', n=None, xs=None,
         curve=0.10, spill='#fff0d0', spill_k=0.18, seed=0):
    """Interior of a habitat room: wall, a window (strip / tall / port) on the outside or on the habitat's landscape,
    and a floor. Returns the window mask."""
    cv.fill(vgrad(lighten(wall, 0.10), darken(wall, 0.30), 0.0, fy))
    nz = noise(cv.rng, 9, 3)
    cv.img = np.clip(cv.img * (0.94 + 0.12 * nz[..., None]), 0, 1)
    y0, y1 = wy
    if shape == 'strip':
        top = y0 + curve * (XN - 0.5) ** 2
        wm = np.clip((YN - top) * U / 1.2, 0, 1) * np.clip((top + (y1 - y0) - YN) * U / 1.2, 0, 1)
        step = 0.17
        bars = lines([((x, -0.1), (x, 1.1)) for x in np.arange(0.5 - step * 9, 0.5 + step * 9.5, step)], mw(0.016, 0.007))
        fr = np.clip(blur(wm, mw(0.008, 0.004)) * 3, 0, 1)
    elif shape == 'tall':
        xs = xs or ([0.22, 0.5, 0.78] if ICON else [-0.10, 0.22, 0.5, 0.78, 1.10])
        ww = 0.085
        wm = Z()
        for x in xs:
            wm = union(wm, rect(x - ww, y0 + ww, x + ww, y1), ell(x, y0 + ww, ww, ww) * band(-1, y0 + ww + 0.002))
        bars = lines([((x, y0), (x, y1)) for x in xs] + [((x - ww, (y0 + y1) / 2 + 0.03), (x + ww, (y0 + y1) / 2 + 0.03)) for x in xs],
                     mw(0.012, 0.005))
        fr = np.clip(blur(wm, mw(0.008, 0.004)) * 3, 0, 1)
    else:  # port
        xs = xs or list(np.arange(0.5 - 0.27 * 4, 0.5 + 0.27 * 4.1, 0.27))
        rr = (y1 - y0) / 2
        wm = ells([(x, (y0 + y1) / 2, rr, rr) for x in xs])
        bars = Z()
        fr = ells([(x, (y0 + y1) / 2, rr * 1.25, rr * 1.25) for x in xs])
    S(cv, fr, frame, bv=0.008, gl=0.45, sh=0.25, ol=0.4)
    inside(cv, wm, lambda c: _view(c, win, y0 - 0.02, y1 + curve * 0.3, seed))
    cv.over(frame, bars * wm)
    cv.add(spill, blur(wm, 0.10) * (YN > y0) * spill_k)
    if floor is not None:
        fm = band(fy, 1.05)
        cv.over(vgrad(lighten(floor, 0.08), darken(floor, 0.35), fy, 1.0), fm)
        pl = lines([((0.5 + k * 0.05, fy), (0.5 + k * 0.42, 1.1)) for k in range(-12, 13)], mw(0.006, 0.0025))
        cv.mul(pl * fm, 0.18)
        cv.over('#000000', band(fy - 0.004, fy + 0.006) * 0.35)
        cv.mul(np.clip(1 - (YN - fy) / 0.05, 0, 1) * fm, 0.25)
    return wm


def hull_curve(cv, cx, cy, r, col='#c8ccd2', panel=True):
    """The curved outer hull of a habitat filling one side of the picture (centre far off-picture)."""
    m = ell(cx, cy, r, soft=1.2)
    g = rgrad(cx - r * 0.5, cy - r * 0.6, r * 1.6, lighten(col, 0.25), darken(col, 0.55))
    cv.over(np.clip(g, 0, 1), m)
    if panel:
        ang = np.degrees(np.arctan2(YN - cy, XN - cx))
        d = np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2)
        pan = np.clip(1 - np.abs(np.sin(np.radians(ang) * 90)) * 8, 0, 1) + np.clip(1 - np.abs(np.sin((d - r) * 60)) * 10, 0, 1)
        cv.mul(np.clip(pan, 0, 1) * m, 0.2)
    cv.add('#ffffff', np.clip(m - shift(m, 0.006, 0.008), 0, 1) * 0.5)
    return m


# ============================================================== BS - Instruments
@scene
def hz_laser_ranging_station():
    cv = Canvas(90101)
    cv.fill(vgrad('#01030a', '#081430'))
    starfield(cv, 70, 0.8, big=2)
    globe(cv, 0.02, 1.32, 0.68, '#1f5fb0', land='#4f8a4a', atmo='#7fc0ff', light=(0.55, -0.8))
    # truss
    P = rotf(0.30, 0.76, 10)
    seg = [(P(-0.34, -0.03), P(0.26, -0.03)), (P(-0.34, 0.03), P(0.26, 0.03))]
    for i in range(6):
        u = -0.34 + i * 0.10
        seg.append((P(u, -0.03), P(u + 0.05, 0.03)))
        seg.append((P(u + 0.05, 0.03), P(u + 0.10, -0.03)))
    S(cv, lines(seg, mw(0.013, 0.005)), '#a4aeb8', bv=0.003, gl=0.4, sh=0.35, ol=0.5)
    # the station: drum + dome
    dx, dy = P(-0.02, -0.035)
    S(cv, rect(dx - 0.11, dy - 0.08, dx + 0.11, dy), '#8a96a4', bv=0.012, gl=0.4)
    dome = ell(dx, dy - 0.08, 0.11, 0.11) * band(-1, dy - 0.08)
    S(cv, dome, '#eef2f6', bv=0.04, gl=0.6, sh=0.2)
    slit = rot(rect(dx - 0.012, dy - 0.20, dx + 0.012, dy - 0.09), -38, dx, dy - 0.09) * dome
    cv.over('#0a0e14', slit)
    # the cube-corner reflector on its small satellite
    rx, ry = 0.80, 0.25
    S(cv, line([(rx + 0.06, ry + 0.06), (rx + 0.13, ry + 0.13)], mw(0.014, 0.006)), '#9aa0a8', bv=0, sh=0)
    pan = rot(rect(rx - 0.075, ry - 0.06, rx + 0.075, ry + 0.06), 20, rx, ry)
    S(cv, pan, '#b8c0c8', bv=0.008, gl=0.5)
    cells = Z()
    for i in range(3):
        for j in range(3):
            cells = union(cells, ell(rx - 0.046 + i * 0.046, ry - 0.036 + j * 0.036, 0.016))
    cells = rot(cells, 20, rx, ry)
    cv.over('#1a2a3a', cells)
    cv.add('#b8ffd0', rot(ells([(rx - 0.05 + i * 0.046, ry - 0.04 + j * 0.036, 0.006, 0.006) for i in range(3) for j in range(3)]), 20, rx, ry) * 0.8)
    # the laser
    sx, sy = dx + 0.05, dy - 0.15
    beam(cv, [(sx, sy), (rx - 0.02, ry + 0.02)], '#4aff6a', mw(0.016, 0.004), glow=mw(0.03, 0.012))
    glowdot(cv, rx - 0.02, ry + 0.02, mw(0.018, 0.006), '#6aff8a', g=3)
    glowdot(cv, sx, sy, mw(0.014, 0.005), '#6aff8a', g=2.5)
    return fin(cv, 'steel')


@nw
def hz_sample_receiving_facility():
    cv = Canvas(90102)
    if ICON:
        cv.fill(rgrad(0.52, 0.42, 0.9, '#b8701e', '#1c0e06'))
        cv.over('#000000', np.clip(sum(ring(0.52, 0.42, 0.5 + k * 0.16, 0.42 + k * 0.12, 0.012) for k in range(4)), 0, 1) * 0.35)
        cx, cy, r = 0.54, 0.50, 0.31
        S(cv, poly([(cx - 0.17, 0.92), (cx - 0.09, cy + r - 0.02), (cx + 0.09, cy + r - 0.02), (cx + 0.17, 0.92)]), '#7a828c', bv=0.02, gl=0.4)
        glass_back(cv, cx, cy, r, tint='#ffe6b0', a=0.12)
        # two robot arms
        for d in (-1, 1):
            b0 = (cx + d * 0.17, cy + 0.24)
            b1 = (cx + d * 0.19, cy + 0.04)
            b2 = (cx + d * 0.09, cy - 0.02)
            S(cv, line([b0, b1, b2], 0.045), '#dfe3e8', bv=0.016, gl=0.6, sh=0.35)
            for p in (b0, b1):
                S(cv, ell(p[0], p[1], 0.03), '#e8941e', bv=0.012, gl=0.6, sh=0.2)
            S(cv, line([(b2[0], b2[1] - 0.04), (b2[0] - d * 0.03, b2[1] - 0.04)], 0.02), '#5a6270', bv=0.006, sh=0.1)
            S(cv, line([(b2[0], b2[1] + 0.04), (b2[0] - d * 0.03, b2[1] + 0.04)], 0.02), '#5a6270', bv=0.006, sh=0.1)
        can = rot(rrect(cx - 0.075, cy - 0.10, cx + 0.075, cy + 0.06, 0.05), -8, cx, cy - 0.02)
        S(cv, can, '#f4f2ec', bv=0.03, gl=0.7, sh=0.4)
        cv.over('#8a5a2a', rot(rect(cx - 0.08, cy - 0.04, cx + 0.08, cy - 0.015), -8, cx, cy - 0.02) * can * 0.8)
        cv.mul(np.clip((noise(cv.rng, 30, 2) - 0.6) * 4, 0, 1) * can, 0.35)
        glass_front(cv, cx, cy, r, rim='#fff0d0')
        return fin(cv, 'silver', 'silver')
    # splash: the containment hall
    cv.fill(rgrad(0.5, 0.40, 1.1, '#2a4a7a', '#060c1c'))
    for k in range(6):
        cv.over('#0a1428', ring(0.5, 0.42, 0.30 + k * 0.17, 0.22 + k * 0.13, 0.01) * 0.6)
        cv.add('#ffcf7a', ring(0.5, 0.42, 0.30 + k * 0.17, 0.22 + k * 0.13, 0.003) * 0.15)
    lamps = ells([(0.5 + 0.62 * math.cos(math.radians(a)), 0.42 + 0.47 * math.sin(math.radians(a)), 0.012, 0.012) for a in range(190, 351, 16)])
    cv.glow(lamps, '#ffc060', 0.02, 0.8)
    cv.add('#fff0c0', lamps)
    # the window with the small far Earth
    wx, wy, wr = 1.05, 0.26, 0.15
    S(cv, ell(wx, wy, wr + 0.025), '#6a7480', bv=0.012, gl=0.5)
    inside(cv, ell(wx, wy, wr), lambda c: (c.fill(vgrad('#010208', '#06102a')), starfield(c, 200, 0.9, big=1)))
    orb(cv, wx - 0.03, wy + 0.03, 0.035, '#2f78d8', light=(-0.6, -0.5, 0.6), atmo='#8fcfff', atmo_s=0.6)
    cv.add('#ffffff', rot(ell(wx - 0.06, wy - 0.07, 0.05, 0.015, soft=3), 40, wx - 0.06, wy - 0.07) * 0.4)
    # floor
    cv.over(vgrad('#3a4458', '#121620', 0.70, 1.0), band(0.70, 1.05))
    cv.mul(lines([((0.5 + k * 0.08, 0.70), (0.5 + k * 0.7, 1.1)) for k in range(-12, 13)], 0.002), 0.3)
    cv.add('#ffb050', blur(ell(0.5, 0.72, 0.4, 0.06), 0.05) * 0.4)
    # a scientist in a clean suit behind the glove box, visor lit by the lamps
    sci(cv, 0.50, 0.76, 0.46, d=1, coat='#e8eef4', skin='#e8eef4', hair='#e8eef4', arm=(70, 60), arm2=(60, 50), legs='#c8d0d8')
    cv.over('#3a6ab0', rrect(0.475, 0.335, 0.535, 0.36, 0.01) * 0.9)
    cv.add('#ffd890', rrect(0.48, 0.338, 0.50, 0.345, 0.004) * 0.6)
    # the glove box on its table
    S(cv, rect(0.18, 0.66, 0.82, 0.70), '#c8ccd2', bv=0.006, gl=0.4)
    S(cv, rect(0.22, 0.70, 0.26, 0.86), '#6a727c', bv=0.004)
    S(cv, rect(0.74, 0.70, 0.78, 0.86), '#6a727c', bv=0.004)
    bx0, by0, bx1, by1 = 0.26, 0.40, 0.74, 0.66
    S(cv, rect(bx0 - 0.012, by0 - 0.012, bx1 + 0.012, by1), '#9aa2ac', bv=0.006, gl=0.5)
    inner = rect(bx0, by0, bx1, by1)
    cv.over(vgrad('#3a4a5a', '#1a222c', by0, by1), inner)
    cv.add('#ffd890', blur(rect(bx0, by0, bx1, by0 + 0.03), 0.02) * inner * 0.6)
    S(cv, ell(0.5, 0.60, 0.07, 0.02), '#5a5a58', bv=0.006, sh=0.2)
    can = rot(rrect(0.46, 0.515, 0.54, 0.60, 0.025), 6, 0.5, 0.56)
    S(cv, can, '#a8a094', bv=0.012, gl=0.4, sh=0.3)
    cv.mul(np.clip((noise(cv.rng, 60, 2) - 0.5) * 3, 0, 1) * can, 0.5)
    cv.over('#3a2a1e', rot(rect(0.46, 0.55, 0.54, 0.565), 6, 0.5, 0.56) * can * 0.7)
    cv.add('#ffe8b0', blur(can, 0.01) * 0.25)
    # glove ports with gloves reaching in
    for gx in (0.36, 0.64):
        S(cv, ell(gx, 0.57, 0.045, 0.05), '#2a2e34', bv=0.008)
        hx = gx + (0.07 if gx < 0.5 else -0.07)
        S(cv, line([(gx, 0.58), (hx, 0.585)], 0.05) * inner, '#e0d8c0', bv=0.012, gl=0.4, sh=0.2)
        S(cv, ell(hx, 0.585, 0.028, 0.022) * inner, '#e8e0c8', bv=0.008, gl=0.4, sh=0.1)
    cv.add('#ffffff', poly([(bx0 + 0.02, by0), (bx0 + 0.10, by0), (bx0 + 0.04, by1), (bx0 - 0.02, by1)], soft=3) * inner * 0.18)
    # scientists in clean suits at the gloves, seen from behind
    for (x, d) in ((0.25, 1), (0.75, -1)):
        sci(cv, x, 0.97, 0.40, d=d, coat='#eef2f6', skin='#e6ecf2', hair='#e6ecf2', arm=(85, 70), arm2=(80, 60), back=True, legs='#d0d6de')
    if WIDE:
        for (x, d) in ((-0.10, 1), (1.12, -1)):
            S(cv, rect(x - 0.10, 0.62, x + 0.10, 0.72), '#5a6a7a', bv=0.006, gl=0.3)
            monitor(cv, x - 0.08, 0.50, x + 0.08, 0.61, scr='#ffb84a', kind='wave', stand=False)
            sci(cv, x + d * 0.13, 0.88, 0.36, d=-d, coat='#eef2f6', skin=SKINS[1 if x < 0 else 2], hair=HAIRS[0], arm=60, arm2=10, legs='#c8d0d8')
    return fin(cv, 'silver', 'silver')


@scene
def hz_holographic_star_atlas():
    cv = Canvas(90103)
    cv.fill(rgrad(0.5, 0.42, 0.9, '#14204a', '#04060e'))
    for k in range(4):
        cv.add('#3a5aa8', arc(0.5, 0.95, 0.40 + k * 0.17, 0.62 + k * 0.12, 190, 350, mw(0.008, 0.003)) * 0.25)
    # projector plate
    S(cv, ell(0.5, 0.84, 0.25, 0.06), '#5a6474', bv=0.02, gl=0.6, sh=0.3)
    cv.add('#7ac8ff', ring(0.5, 0.835, 0.20, 0.045, mw(0.012, 0.004)) * 0.9)
    cv.add('#6aa8ff', poly([(0.27, 0.83), (0.73, 0.83), (0.84, 0.30), (0.16, 0.30)], soft=8) * 0.10)
    # the cloud of stars
    rng = cv.rng
    nst = 90 if ICON else 260
    es, eb = [], []
    for i in range(nst):
        a = rng.random() * 6.283
        rr = rng.random() ** 0.6
        x, y = 0.5 + 0.34 * rr * math.cos(a), 0.47 + 0.24 * rr * math.sin(a)
        r = (0.004 + 0.008 * rng.random() ** 3) * (1.0 if ICON else 0.7)
        (eb if rng.random() < 0.15 else es).append((x, y, r * (1.6 if ICON else 1.0), r * (1.6 if ICON else 1.0)))
    m = ells(es, soft=1.0)
    cv.glow(m, '#6ab0ff', mw(0.012, 0.006), 0.7)
    cv.add('#d8ecff', m)
    mb = ells(eb, soft=1.0)
    cv.glow(mb, '#ffffff', mw(0.016, 0.008), 0.9)
    cv.add('#ffffff', mb)
    cv.add('#3a6ad0', blur(ell(0.5, 0.47, 0.30, 0.20), 0.08) * 0.3)
    glowdot(cv, 0.5, 0.47, mw(0.026, 0.012), '#ffd040', g=3.5)
    cv.add('#ffe080', ring(0.5, 0.47, mw(0.05, 0.025), mw(0.05, 0.025), mw(0.008, 0.003)) * 0.8)
    # visitors: a child pointing and an adult
    sci(cv, 0.17, 0.92, 0.36, d=1, coat='#2a3a6a', skin=SKINS[1], hair=HAIRS[1], arm=150, legs='#1a2030', sh=0.1)
    sci(cv, 0.84, 0.95, 0.52, d=-1, coat='#5a3a5a', skin=SKINS[2], hair=HAIRS[2], arm=30, legs='#1a1a24', sh=0.1)
    cv.add('#6ab0ff', blur(rect(0.10, 0.5, 0.95, 1.0), 0.02) * 0.04)
    return fin(cv, 'steel')


@scene
def hz_asteroseismology_observatory():
    cv = Canvas(90104)
    cv.fill(vgrad('#050203', '#120604'))
    starfield(cv, 40, 0.6, big=1)
    cx, cy, r = 0.44, 0.44, 0.34
    cv.glow(ell(cx, cy, r), '#ff7a20', 0.10, 0.9)
    d = np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2) / r
    disc = ell(cx, cy, r, soft=1.2)
    rip = 0.5 + 0.5 * np.cos(d * 26.0)
    col = (C('#ffb040') * (1 - rip)[..., None] + C('#ff7a1a') * rip[..., None]) * (1.15 - 0.45 * d ** 2)[..., None]
    gran = noise(cv.rng, 40, 2)
    col = col * (0.9 + 0.2 * gran)[..., None]
    cv.over(np.clip(col, 0, 1), disc)
    cv.add('#fff0c0', np.clip(1 - d * 1.6, 0, 1) * disc * 0.5)
    cv.over('#7a2a0a', np.clip(disc - ell(cx, cy, r * 0.96, soft=4), 0, 1) * 0.5)
    # small telescope in the foreground, pointing at the star
    body, _ = scope_tube(cv, 0.80, 0.86, 0.26, 0.10, 140, col='#f2f2ee')
    S(cv, rect(0.72, 0.84, 0.92, 0.88), '#1a1a1c', bv=0.004, sh=0.2)
    S(cv, rot(rect(0.74, 0.90, 0.95, 0.94), 0, 0.84, 0.92), '#2a4aa0', bv=0.004, gl=0.5, sh=0.2)
    return fin(cv, 'steel')


@scene
def hz_citizen_sky_survey():
    cv = Canvas(90105)
    room(cv, '#5a2a1a', None, win='land', shape='strip', wy=(0.05, 0.16), frame='#2a1a14', spill_k=0.1)
    cv.add('#ff9a40', blur(band(0.6, 1.1), 0.1) * 0.3)
    # the screen
    sx0, sy0, sx1, sy1 = 0.12, 0.20, 0.88, 0.62
    S(cv, rrect(sx0 - 0.015, sy0 - 0.015, sx1 + 0.015, sy1 + 0.015, 0.01), '#1a1418', bv=0.008, gl=0.3, sh=0.4)
    sm = rect(sx0, sy0, sx1, sy1)
    inside(cv, sm, lambda c: (c.fill(rgrad(0.5, 0.41, 0.5, '#2a1450', '#06030e')), starfield(c, 90, 0.6, big=0)))
    galaxy(cv, 0.5, 0.41, 0.22, ang=20, tilt=0.6, col='#c08aff', core='#fff0e0', wind=1.8)
    cv.glow(sm, '#8a5aff', 0.05, 0.25)
    # hands raised and heads in the warm light
    hands = [(0.17, 0.70, -16, False), (0.33, 0.66, -6, True), (0.50, 0.72, 2, False), (0.66, 0.67, 8, True), (0.83, 0.71, 18, False),
             (0.25, 0.80, -10, True), (0.75, 0.80, 12, True)]
    sleeves = ('#3a5a9a', '#c87a2a', '#6a3a7a', '#2a7a6a', '#b84a3a', '#e8e0d0', '#4a4a5a')
    for i, (x, y, a, pt) in enumerate(hands):
        raised_hand(cv, x, y, a, SKINS[(i * 2) % len(SKINS)], sleeves[i], point=pt, k=1.25)
    for i, x in enumerate((0.10, 0.27, 0.42, 0.57, 0.72, 0.90)):
        hx, hy = x, 0.88 + 0.03 * (i % 2)
        S(cv, union(ell(hx, hy + 0.14, 0.11, 0.08), ell(hx, hy, 0.055, 0.062)), '#2a1a20', bv=0.02, gl=0.15, sh=0.3)
        D(cv, ell(hx, hy - 0.012, 0.056, 0.05) * band(-1, hy + 0.01), HAIRS[i % len(HAIRS)], bv=0.012)
        cv.add('#c08aff', np.clip(ell(hx, hy, 0.055, 0.062) - shift(ell(hx, hy, 0.055, 0.062), 0, 0.01), 0, 1) * 0.5)
    return fin(cv, 'steel')


@nw
def hz_interplanetary_tracking_network():
    cv = Canvas(90106)
    if ICON:
        cv.fill(rgrad(0.5, 0.52, 0.75, '#12286a', '#02061a'))
        starfield(cv, 50, 0.7, big=0)
        cv.add('#5a8ad8', ring(0.5, 0.52, 0.30, 0.20, 0.006) * 0.4)
        sunstar(cv, 0.5, 0.52, 0.035, spikes=4, slen=0.12, halo=4)
        craft = [(0.90, 0.12), (0.08, 0.94), (0.93, 0.62), (0.40, 0.08)]
        dishes = [(0.72, 0.26, -35, (-0.4, 0.6)), (0.22, 0.70, 140, (0.6, -0.5)), (0.78, 0.78, 40, (-0.6, -0.4))]
        lk = [(0, 0), (0, 3), (1, 1), (2, 2), (2, 0)]
        for (di, ci) in lk:
            x, y = dishes[di][0], dishes[di][1]
            cv.add('#cfe6ff', line([(x, y), craft[ci]], mw(0.008, 0.003), soft=1.0) * 0.55)
        for (x, y) in craft:
            glowdot(cv, x, y, mw(0.012, 0.005), '#ffffff', g=2)
        for (x, y, a, ax) in dishes:
            S(cv, ell(x - ax[0] * 0.06, y - ax[1] * 0.06, 0.045, 0.03), '#5a6474', bv=0.01)
            bowl(cv, x, y, 0.11, k=0.55, ang=a, col='#eef2f6', back='#6a7480', axis=ax, light=(-0.5, -0.6))
        return fin(cv, 'silver', 'silver')
    # splash: the control room in a habitat ring
    cv.fill(vgrad('#1a2840', '#0a1020'))
    # curved map wall
    wall = poly([(XMIN - 0.1, 0.06), (XMAX + 0.1, 0.06), (XMAX + 0.1, 0.62), (0.5, 0.56), (XMIN - 0.1, 0.62)])
    cv.over(vgrad('#0a1a34', '#04081a', 0.0, 0.6), wall)
    cx, cy = 0.42, 0.31
    orbits = [0.06, 0.10, 0.15, 0.23, 0.34, 0.47, 0.62]
    for i, rr in enumerate(orbits):
        cv.add('#5a8ad8', ring(cx, cy, rr * 1.5, rr * 0.55, 0.0025) * wall * 0.5)
    sunstar(cv, cx, cy, 0.012, spikes=0, halo=5)
    rng = cv.rng
    pts = []
    for i, rr in enumerate(orbits):
        for j in range(3 + i):
            a = rng.random() * 6.283
            pts.append((cx + rr * 1.5 * math.cos(a), cy + rr * 0.55 * math.sin(a)))
    segs = []
    for k in range(160):
        p, q = pts[rng.integers(len(pts))], pts[rng.integers(len(pts))]
        segs.append((p, q))
    cv.add('#ffc060', lines(segs, 0.0015, soft=0.8) * wall * 0.35)
    for (x, y) in pts:
        glowdot(cv, x, y, 0.004, '#ffe0a0', g=2, a=0.8)
    cv.add('#3a6ab8', edge(wall, 0.003) * 0.6)
    # big window on the right with a huge dish turning against the stars
    wx0, wy0, wx1, wy1 = 0.86, 0.10, 1.22, 0.56
    S(cv, rrect(wx0 - 0.02, wy0 - 0.02, wx1 + 0.02, wy1 + 0.02, 0.03), '#4a5668', bv=0.012, gl=0.4)
    wm = rrect(wx0, wy0, wx1, wy1, 0.02)
    inside(cv, wm, lambda c: (c.fill(vgrad('#02040c', '#081530')), starfield(c, 220, 0.9, big=2)))
    inside(cv, wm, lambda c: bowl(c, 1.06, 0.30, 0.17, k=0.62, ang=-25, col='#eef2f6', back='#4a5260', axis=(0.45, 0.55), light=(-0.6, -0.5)))
    inside(cv, wm, lambda c: S(c, poly([(1.00, 0.60), (1.04, 0.42), (1.08, 0.42), (1.12, 0.60)]), '#6a7480', bv=0.006))
    # floor and consoles curving up at the ends
    fl = np.clip((YN - (0.66 - 0.10 * ((XN - 0.5) / 0.8) ** 2)) * U / 1.5, 0, 1)
    cv.over(vgrad('#3a4458', '#141820', 0.6, 1.0), fl)
    for i, x in enumerate(np.arange(XMIN + 0.05, XMAX, 0.24)):
        yb = 0.80 - 0.10 * ((x - 0.5) / 0.8) ** 2
        S(cv, poly([(x - 0.10, yb), (x + 0.10, yb), (x + 0.08, yb - 0.08), (x - 0.08, yb - 0.08)]), '#4a5668', bv=0.008, gl=0.4)
        cv.add('#ffb84a', rect(x - 0.07, yb - 0.075, x + 0.07, yb - 0.065) * 0.6)
        monitor(cv, x - 0.07, yb - 0.20, x + 0.07, yb - 0.10, scr=['#4ab0ff', '#ffb84a'][i % 2], kind=['bars', 'wave', 'graph'][i % 3],
                stand=True)
        if i % 2 == 0:
            sci(cv, x + 0.02, yb + 0.16, 0.30, d=1, coat=['#3a5a8a', '#6a6a7a', '#2a6a6a'][i % 3], skin=SKINS[i % 6], hair=HAIRS[i % 6],
                arm=70, arm2=60, back=True, legs='#2a2e38')
    return fin(cv, 'silver', 'silver')


@scene
def hz_radio_quiet_array():
    cv = Canvas(90107)
    cv.fill(vgrad('#000000', '#03050a'))
    starfield(cv, 80, 0.8, big=2)
    cx, cy, r = 0.52, 0.50, 0.36
    # earthlight from behind the Moon
    d = np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2)
    halo = np.clip(1 - (d - r) / 0.12, 0, 1) ** 2 * (d > r - 0.01)
    cv.add('#8ab8ff', halo * np.clip(0.4 - (XN - cx) * 1.2 - (YN - cy) * 1.4, 0, 1) * 1.2)
    mf = rock_field(cv, cx, cy, r, '#2a2a2c', mare=0.3, ncr=6)
    orb(cv, cx, cy, r, mf, light=(-0.75, -0.6, -0.25), amb=0.05, gamma=0.9)
    cv.add('#cfe0ff', np.clip(ell(cx, cy, r) - ell(cx + 0.012, cy + 0.014, r * 0.985, soft=2), 0, 1) * 0.9)
    # the swarm of small cross antennas in the shadow
    ants = [(0.30, 0.38, 0.07, 15), (0.56, 0.30, 0.06, -10), (0.74, 0.50, 0.075, 30), (0.42, 0.62, 0.09, 5),
            (0.64, 0.74, 0.07, -25), (0.24, 0.72, 0.06, 40), (0.86, 0.24, 0.05, 0), (0.15, 0.20, 0.045, 20), (0.86, 0.84, 0.05, 10)]
    for (x, y, s, a) in ants:
        P = rotf(x, y, a)
        m = lines([(P(-s, -s), P(s, s)), (P(-s, s), P(s, -s))], mw(0.013, 0.004))
        S(cv, m, '#c8d0d8', bv=0.003, gl=0.5, sh=0.0, ol=0.6)
        S(cv, ell(x, y, s * 0.28), '#8a929c', bv=0.006, gl=0.5, sh=0, ol=0.6)
        glowdot(cv, x, y, mw(0.009, 0.003), '#9affc0', g=2.5)
    return fin(cv, 'steel')


@scene
def hz_sunshielded_infrared_telescope():
    cv = Canvas(90108)
    cv.fill(vgrad('#020308', '#0a0814'))
    starfield(cv, 70, 0.8, big=2)
    cv.add('#ffcf8a', blur(ell(0.5, 1.02, 0.5, 0.1), 0.08) * 0.5)
    # five sunshield layers
    for k in range(5):
        dy = 0.03 * (4 - k)
        m = poly([(0.06, 0.72 + dy), (0.50, 0.60 + dy), (0.94, 0.70 + dy), (0.52, 0.86 + dy)])
        col = mix('#8a6ab0', '#e8e0f4', k / 4.0)
        S(cv, m, col, bv=0.01, gl=0.5, sh=0.25, ol=0.5)
    cv.add('#ffffff', line([(0.10, 0.72), (0.50, 0.605)], mw(0.008, 0.003)) * 0.6)
    # tower and mirror
    S(cv, rect(0.47, 0.50, 0.53, 0.66), '#3a3a42', bv=0.008)
    hexes = []
    c = 0.064
    for (q, rr_) in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (1, -1), (-1, 1), (2, 0), (-2, 0), (2, -1), (-2, 1), (1, 1),
                     (-1, -1), (2, -2), (-2, 2), (1, -2), (-1, 2), (0, 2), (0, -2)]:
        if (q, rr_) == (0, 0):
            continue
        x = 0.5 + c * 1.5 * q * 0.98
        y = 0.33 + c * math.sqrt(3) * (rr_ + q / 2.0) * 0.98
        hexes.append((x, y))
    allm = Z()
    for (x, y) in hexes:
        allm = union(allm, regpoly(x, y, c * 0.95, 6, 0.0))
    S(cv, allm, '#c8901e', bv=0.004, gl=0.1, sh=0.35, ol=0.6)
    for (x, y) in hexes:
        D(cv, regpoly(x, y, c * 0.88, 6, 0.0), vgrad('#ffe27a', '#c8861a', y - c, y + c), bv=0.014, gl=0.8)
    S(cv, lines([((0.5, 0.33), (0.5, 0.08)), ((0.34, 0.50), (0.5, 0.09)), ((0.66, 0.50), (0.5, 0.09))], mw(0.010, 0.004)), '#5a5a62',
      bv=0, sh=0.1, ol=0.4)
    S(cv, ell(0.5, 0.09, 0.022), '#d8a840', bv=0.008, gl=0.6, sh=0.1)
    return fin(cv, 'steel')


@scene
def hz_quantum_repeater_telescope():
    cv = Canvas(90109)
    cv.fill(rgrad(0.5, 0.35, 0.9, '#2a1a6a', '#06041a'))
    starfield(cv, 80, 0.8, big=2)
    sunstar(cv, 0.52, 0.12, mw(0.012, 0.005), col='#ffffff', glow='#b0c0ff', spikes=4, slen=mw(0.08, 0.04))
    a0, a1 = (0.20, 0.66), (0.80, 0.62)
    mid = (0.50, 0.30)
    path = bez(a0, mid, a1, 60)
    for ph, col in ((0.0, '#5af0ff'), (math.pi, '#a8fffa')):
        pts = []
        for i, (x, y) in enumerate(path):
            t = i / 60.0
            j = min(59, i)
            dx, dy = path[j + 1][0] - path[j][0], path[j + 1][1] - path[j][1]
            L = math.hypot(dx, dy) or 1
            amp = 0.035 * math.sin(math.pi * t) + 0.008
            o = amp * math.sin(t * 9 * math.pi + ph)
            pts.append((x - dy / L * o, y + dx / L * o))
        beam(cv, pts, col, mw(0.011, 0.004), glow=mw(0.02, 0.01), a=0.9)
    for t in (0.33, 0.67):
        p = path[int(t * 60)]
        glowdot(cv, p[0], p[1], mw(0.016, 0.006), '#ffffff', g=3)
    for (x, y, a, d) in ((0.17, 0.76, 75, 1), (0.83, 0.72, 105, -1)):
        S(cv, rect(x - 0.08, y + 0.03, x + 0.08, y + 0.06), '#3a3a50', bv=0.006, sh=0.3)
        scope_tube(cv, x, y + 0.02, 0.20, 0.09, a, col='#f0f0f6', ap='#0a0a16')
    return fin(cv, 'steel')


@scene
def hz_solar_irradiance_monitor():
    cv = Canvas(90110)
    cv.fill(vgrad('#020204', '#0a0806'))
    starfield(cv, 40, 0.6, big=1)
    sx, sy, sr = -0.08, 0.40, 0.44
    cv.glow(ell(sx, sy, sr), '#ffd050', 0.14, 0.95)
    d = np.sqrt((XN - sx) ** 2 + (YN - sy) ** 2) / sr
    disc = ell(sx, sy, sr, soft=1.2)
    col = C('#ffd838') * (1.10 - 0.40 * d ** 2)[..., None] * (0.92 + 0.12 * noise(cv.rng, 30, 2))[..., None]
    cv.over(np.clip(col, 0, 1), disc)
    cv.add('#ffffff', np.clip(1 - d * 1.5, 0, 1) * disc * 0.6)
    # satellite
    x, y = 0.66, 0.42
    for (a, b_) in ((0.70, 0.12), (0.70, 0.62)):
        pm = rect(x - 0.05, b_, x + 0.16, b_ + 0.10)
        S(cv, pm, '#2a3a8a', bv=0.006, gl=0.6, sh=0.3)
        cv.mul(lines([((x - 0.05 + k * 0.042, b_), (x - 0.05 + k * 0.042, b_ + 0.1)) for k in range(1, 5)], mw(0.005, 0.002)) * pm, 0.4)
    S(cv, lines([((x + 0.05, 0.22), (x + 0.05, 0.32)), ((x + 0.05, 0.52), (x + 0.05, 0.62))], mw(0.012, 0.005)), '#8a9098', bv=0, sh=0.1)
    box = rect(x - 0.10, y - 0.10, x + 0.14, y + 0.10)
    S(cv, box, '#e8eaee', bv=0.018, gl=0.6, sh=0.35)
    cv.over('#c89a3a', rect(x - 0.10, y + 0.04, x + 0.14, y + 0.10) * box * 0.8)
    S(cv, ell(x - 0.10, y - 0.02, 0.045, 0.06), '#2a2a30', bv=0.012, gl=0.4, sh=0.2)
    cv.add('#ffe060', ring(x - 0.10, y - 0.02, 0.03, 0.04, mw(0.012, 0.004)) * 0.9)
    glowdot(cv, x - 0.11, y - 0.03, mw(0.008, 0.004), '#ffffff', g=2)
    # the thin graph line of the measured light
    pts = [(0.36 + 0.54 * t / 40.0, 0.86 - 0.025 * math.sin(t * 0.32) - 0.01 * math.sin(t * 1.7)) for t in range(41)]
    cv.add('#5a5040', line([(0.36, 0.90), (0.90, 0.90)], mw(0.006, 0.002)) * 0.8)
    beam(cv, pts, '#ffe060', mw(0.009, 0.003), glow=mw(0.016, 0.006), a=0.9)
    return fin(cv, 'steel')


@scene
def hz_night_lights_survey():
    cv = Canvas(90111)
    cv.fill(vgrad('#01020a', '#050a1e'))
    starfield(cv, 60, 0.7, big=1)
    cx, cy, r = 0.5, 1.38, 0.90
    disc = ell(cx, cy, r, soft=1.2)
    cv.add('#3a7aff', np.clip(blur(disc, 0.02) - disc, 0, 1) * 0.9)
    cv.over(vgrad('#0a1a3e', '#020612', cy - r, cy - r + 0.5), disc)
    n = noise(cv.rng, 7, 3)
    cl = np.clip((n - 0.52) * 5, 0, 1)
    pts = np.clip((noise(cv.rng, 70, 1) - 0.62) * 6, 0, 1)
    lights = cl * pts * disc
    cv.glow(lights, '#ffb040', mw(0.012, 0.006), 0.8)
    cv.add('#ffd080', lights)
    cv.add('#7ab0ff', np.clip(disc - ell(cx, cy + 0.006, r - 0.006, soft=2), 0, 1) * 0.8)
    # satellite and its rising graph line
    small_sat(cv, 0.24, 0.24, 0.10, ang=-10, body='#e8eaee', panel='#2a3a8a')
    cv.add('#ffcf6a', poly([(0.20, 0.30), (0.28, 0.30), (0.44, 0.60), (0.10, 0.60)], soft=6) * 0.12)
    pts_ = [(0.44, 0.40), (0.54, 0.37), (0.62, 0.33), (0.70, 0.31), (0.78, 0.24), (0.88, 0.14)]
    cv.add('#3a4a6a', lines([((0.44, 0.42), (0.90, 0.42)), ((0.44, 0.42), (0.44, 0.12))], mw(0.007, 0.003)) * 0.8)
    beam(cv, pts_, '#ffc050', mw(0.012, 0.004), glow=mw(0.02, 0.008))
    for p in pts_:
        glowdot(cv, p[0], p[1], mw(0.012, 0.004), '#ffe0a0', g=1.5)
    return fin(cv, 'steel')


@scene
def hz_active_optics_bay():
    cv = Canvas(90112)
    room(cv, '#3a5a64', '#4a5258', fy=0.82, win='stars', shape='port', wy=(0.05, 0.17), frame='#26343a', spill='#bfe0ff', spill_k=0.1)
    # the mirror in three-quarter view with its actuators
    cx, cy = 0.48, 0.48
    c = 0.068
    cells = [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (1, -1), (-1, 1), (2, -1), (-2, 1), (1, 1), (-1, -1), (2, 0), (-2, 0),
             (1, -2), (-1, 2), (0, 2), (0, -2), (2, -2), (-2, 2)]
    pts = []
    for (q, r_) in cells:
        u = c * 1.5 * q
        v = c * math.sqrt(3) * (r_ + q / 2.0)
        pts.append((cx + u * 0.95 + v * 0.06, cy + v * 0.55 - u * 0.10))
    order = sorted(range(len(pts)), key=lambda i: pts[i][1])
    S(cv, poly([(cx - 0.05, 0.66), (cx + 0.05, 0.66), (cx + 0.10, 0.84), (cx - 0.10, 0.84)]), '#5a646e', bv=0.01, gl=0.4, sh=0.4)
    for i in order:
        x, y = pts[i]
        S(cv, line([(x, y + 0.01), (x + 0.005, y + 0.085)], mw(0.020, 0.007)), '#9aa4ae', bv=0.004, gl=0.5, sh=0.2)
        S(cv, ell(x + 0.005, y + 0.09, mw(0.014, 0.006)), '#d84a2a', bv=0.003, sh=0)
    allm = Z()
    for (x, y) in pts:
        allm = union(allm, poly([(x + c * 0.88 * math.cos(math.radians(a)), y + c * 0.88 * 0.58 * math.sin(math.radians(a))) for a in range(0, 360, 60)]))
    S(cv, allm, '#9a6a14', bv=0.004, gl=0.1, sh=0.4, ol=0.6)
    for (x, y) in pts:
        D(cv, poly([(x + c * 0.80 * math.cos(math.radians(a)), y + c * 0.80 * 0.58 * math.sin(math.radians(a))) for a in range(0, 360, 60)]),
          vgrad('#ffe48a', '#b8801a', y - c * 0.6, y + c * 0.6), bv=0.010, gl=0.9)
    # a technician on a small lift adjusting a segment
    S(cv, rect(0.78, 0.62, 0.94, 0.66), '#e8b020', bv=0.006, gl=0.4)
    S(cv, lines([((0.80, 0.66), (0.80, 0.86)), ((0.92, 0.66), (0.92, 0.86))], mw(0.014, 0.006)), '#5a5a60', bv=0.003)
    sci(cv, 0.85, 0.62, 0.30, d=-1, coat='#e8eef2', skin=SKINS[3], hair=HAIRS[0], arm=(110, 70), arm2=20, legs='#2a3a4a')
    return fin(cv, 'steel')


@scene
def hz_transient_alert_exchange():
    cv = Canvas(90113)
    cv.fill(vgrad('#000000', '#06040a'))
    starfield(cv, 140, 0.9, big=3)
    cx, cy = 0.5, 0.5
    cv.glow(ell(cx, cy, 0.05), '#ff4a3a', 0.12, 1.0)
    sunstar(cv, cx, cy, mw(0.03, 0.014), col='#ffffff', glow='#ff6a4a', spikes=4, slen=mw(0.20, 0.12), sw=mw(0.012, 0.004), halo=4,
            rot0=45)
    for k in range(8):
        a = math.radians(k * 45 + 22.5)
        x0, y0 = cx + 0.40 * math.cos(a), cy + 0.40 * math.sin(a)
        x1, y1 = cx + 0.22 * math.cos(a), cy + 0.22 * math.sin(a)
        S(cv, arrow_m(x0, y0, x1, y1, mw(0.03, 0.014), hl=mw(0.07, 0.035), hw=mw(0.045, 0.024)), '#e83a2a', bv=0.008, gl=0.5, sh=0.3)
    return fin(cv, 'steel')


@scene
def hz_lyot_coronagraph():
    cv = Canvas(90114)
    cv.fill(vgrad('#14161c', '#06070a'))
    cx, cy, R = 0.5, 0.5, 0.39
    S(cv, ring(cx, cy, R + 0.02, R + 0.02, 0.06), '#8a929c', bv=0.02, gl=0.6, sh=0.4)
    fov = ell(cx, cy, R)

    def field(c):
        c.fill(rgrad(cx, cy, R, '#0a0c14', '#010103'))
        starfield(c, 50, 0.5, big=0)
        d = np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2)
        c.add('#fff6e0', np.clip(1 - (d - 0.15) / 0.20, 0, 1) ** 2 * 0.9)
        ang = np.arctan2(YN - cy, XN - cx)
        c.add('#ffe8c0', np.clip(1 - (d - 0.15) / 0.28, 0, 1) ** 2 * (0.5 + 0.5 * np.cos(ang * 6)) * 0.35)
        c.over('#020204', ell(cx, cy, 0.17, soft=1.0))
        c.add('#ffffff', ring(cx, cy, 0.175, 0.175, mw(0.012, 0.004)) * 0.7)
    inside(cv, fov, field)
    glowdot(cv, 0.71, 0.36, mw(0.016, 0.006), '#4a9aff', g=2.5)
    cv.add('#8ac0ff', ring(0.71, 0.36, mw(0.045, 0.02), mw(0.045, 0.02), mw(0.008, 0.003)) * 0.7)
    cv.add('#ffffff', arc(cx, cy, R - 0.01, R - 0.01, 200, 250, mw(0.012, 0.004)) * 0.25)
    return fin(cv, 'steel')


@scene
def hz_laue_lens_telescope():
    cv = Canvas(90115)
    cv.fill(rgrad(0.55, 0.5, 0.9, '#2a1048', '#05020c'))
    starfield(cv, 60, 0.7, big=1)
    lx, ly = 0.28, 0.47
    # incoming gamma rays
    for y in (0.20, 0.32, 0.62, 0.74):
        cv.add('#b07aff', line([(XMIN - 0.1, y), (lx, y)], mw(0.006, 0.002), soft=1.0) * 0.35)
    # rays focusing onto the detector craft
    fx, fy = 0.84, 0.56
    for y in np.linspace(0.16, 0.78, 9):
        cv.add('#c08aff', line([(lx + 0.02, y), (fx, fy)], mw(0.008, 0.003), soft=1.0) * 0.45)
    cv.add('#9a5aff', poly([(lx, 0.15), (fx, fy), (lx, 0.79)], soft=4) * 0.12)
    # the lens: rings of small crystal tiles, seen edge-on at a slant
    S(cv, ring(lx, ly, 0.11, 0.33, mw(0.02, 0.008)), '#6a6a7a', bv=0.006, gl=0.5, sh=0.3)
    tiles = Z()
    glints = []
    rng = cv.rng
    for rr, n in ((0.30, 26), (0.24, 22), (0.18, 17), (0.12, 12)):
        for i in range(n):
            a = 2 * math.pi * i / n
            x, y = lx + rr * 0.34 * math.cos(a), ly + rr * math.sin(a)
            s = 0.016 * (0.8 + 0.4 * abs(math.cos(a)))
            tiles = union(tiles, rect(x - s * 0.5, y - s, x + s * 0.5, y + s))
            if rng.random() < 0.3:
                glints.append((x, y))
    S(cv, tiles, vgrad('#e8e0ff', '#8a7ab0', 0.12, 0.82), bv=0.004, gl=0.8, sh=0.2, ol=0.5, ow=mw(0.006, 0.003))
    for (x, y) in glints:
        glowdot(cv, x, y, mw(0.006, 0.003), '#ffffff', g=2.5)
    # detector craft at the focus
    glowdot(cv, fx, fy, mw(0.02, 0.008), '#e0c0ff', g=3)
    S(cv, rrect(fx + 0.01, fy - 0.05, fx + 0.10, fy + 0.05, 0.015), '#c8ccd4', bv=0.012, gl=0.6, sh=0.3)
    S(cv, rect(fx + 0.04, fy - 0.13, fx + 0.07, fy - 0.05), '#2a3a8a', bv=0.004, gl=0.5)
    S(cv, rect(fx + 0.04, fy + 0.05, fx + 0.07, fy + 0.13), '#2a3a8a', bv=0.004, gl=0.5)
    return fin(cv, 'steel')


@scene
def hz_plume_sampling_program():
    cv = Canvas(90116)
    cv.fill(vgrad('#000208', '#061020'))
    starfield(cv, 60, 0.7, big=1)
    K.planet(cv, 0.18, 0.18, 0.08, 'saturn', light=(0.6, -0.3))
    # icy ground with tiger stripes
    hz_ = 0.74
    gm = np.clip((YN - (hz_ + 0.03 * ((XN - 0.5) / 0.8) ** 2 * -1)) * U / 1.5, 0, 1)
    cv.over(np.clip(vgrad('#eaf4fa', '#9ab8c8', hz_, 1.0) * (0.9 + 0.2 * noise(cv.rng, 20, 3))[..., None], 0, 1), gm)
    cracks = lines([((XMIN, 0.86), (0.2, 0.82), (0.45, 0.85), (0.7, 0.80), (XMAX, 0.84)),
                    ((XMIN, 0.95), (0.3, 0.93), (0.6, 0.96), (XMAX, 0.92))], mw(0.016, 0.006))
    cv.over('#3a7aa8', cracks * gm)
    cv.add('#8ae0ff', blur(cracks, 0.006) * gm * 0.4)
    # jets
    for (x, h, w) in ((0.24, 0.62, 0.15), (0.52, 0.76, 0.19), (0.80, 0.58, 0.14)) + (((-0.12, 0.6, 0.14), (1.12, 0.66, 0.15)) if WIDE else ()):
        base = 0.84
        jm = poly([(x - 0.015, base), (x + 0.015, base), (x + w, base - h), (x - w, base - h)], soft=10)
        jm = jm * np.clip(1 - (base - YN) / h, 0, 1) ** 0.45
        nz = noise(cv.rng, 14, 3)
        cv.glow(jm, '#9ad8ff', 0.04, 0.35)
        cv.add('#f2faff', jm * (0.65 + 0.45 * nz) * 0.95)
        cv.add('#ffffff', poly([(x - 0.012, base), (x + 0.012, base), (x + w * 0.25, base - h * 0.8), (x - w * 0.25, base - h * 0.8)], soft=4) * 0.7)
    # the probe crossing the middle jet
    px, py = 0.60, 0.36
    P = rotf(px, py, 15)
    S(cv, polys([[P(-0.15, -0.025), P(-0.06, -0.025), P(-0.06, 0.025), P(-0.15, 0.025)], [P(0.06, -0.025), P(0.15, -0.025), P(0.15, 0.025), P(0.06, 0.025)]]),
      '#2a4a9a', bv=0.004, gl=0.5, sh=0.2)
    S(cv, rot(rrect(px - 0.06, py - 0.04, px + 0.06, py + 0.04, 0.01), 15, px, py), '#e0b040', bv=0.012, gl=0.6, sh=0.3)
    bowl(cv, px - 0.02, py - 0.075, 0.055, k=0.5, ang=15, col='#f2f2ee', back='#8a9098', axis=(0.2, 0.7), feed=False)
    cv.add('#ffffff', ells([(px + 0.10, py + 0.05, 0.006, 0.006), (px + 0.13, py + 0.02, 0.005, 0.005), (px + 0.07, py + 0.09, 0.005, 0.005)]) * 0.8)
    return fin(cv, 'steel')


def open_book(cv, cx, cy, w, h, page='#f4ecd6', cover='#7a4a22', rule='#8a7a5a', tilt=0.06, rows=7, cols=(0.35, 0.68)):
    """An open book of tables seen from the front and above. Returns (left page, right page)."""
    L = poly([(cx - w, cy - h / 2), (cx - 0.01, cy - h / 2 + tilt), (cx - 0.01, cy + h / 2 + tilt), (cx - w, cy + h / 2)])
    Rr = poly([(cx + 0.01, cy - h / 2 + tilt), (cx + w, cy - h / 2), (cx + w, cy + h / 2), (cx + 0.01, cy + h / 2 + tilt)])
    cvr = poly([(cx - w - 0.02, cy - h / 2 + 0.01), (cx, cy - h / 2 + tilt + 0.01), (cx + w + 0.02, cy - h / 2 + 0.01),
                (cx + w + 0.02, cy + h / 2 + 0.03), (cx, cy + h / 2 + tilt + 0.03), (cx - w - 0.02, cy + h / 2 + 0.03)])
    S(cv, cvr, cover, bv=0.01, gl=0.4, sh=0.4)
    for pm, sgn in ((L, -1), (Rr, 1)):
        S(cv, pm, vgrad(lighten(page, 0.05), darken(page, 0.12), cy - h / 2, cy + h / 2), bv=0.012, gl=0.2, sh=0.1, ol=0.45)
        segs = []
        for i in range(rows):
            t = (i + 1) / (rows + 1.0)
            for (a, b_) in ((0.08, 0.33), (0.38, 0.66), (0.71, 0.93)):
                xa = cx + sgn * (0.02 + (w - 0.02) * (a if sgn > 0 else 1 - b_))
                xb = cx + sgn * (0.02 + (w - 0.02) * (b_ if sgn > 0 else 1 - a))
                if sgn < 0:
                    xa, xb = min(xa, xb), max(xa, xb)
                ya = cy - h / 2 + h * t + (tilt * (1 - abs((xa + xb) / 2 - cx) / w))
                segs.append(((xa, ya), (xb - (xb - xa) * 0.15 * ((i * 7 + int(a * 10)) % 3), ya)))
        cv.over(rule, lines(segs, mw(0.008, 0.0025)) * pm * 0.75)
    cv.mul(blur(line([(cx, cy - h / 2 + tilt), (cx, cy + h / 2 + tilt)], 0.01), 0.01), 0.35)
    return L, Rr


def clock(cv, cx, cy, r, rim='#d8a840', face='#f6efdc', hands=(300, 40)):
    S(cv, ell(cx, cy, r), rim, bv=r * 0.25, gl=0.7, sh=0.4)
    D(cv, ell(cx, cy, r * 0.82), face, bv=r * 0.1, gl=0.2, depth=-0.6)
    ticks = lines([((cx + r * 0.66 * math.cos(math.radians(a)), cy + r * 0.66 * math.sin(math.radians(a))),
                    (cx + r * 0.76 * math.cos(math.radians(a)), cy + r * 0.76 * math.sin(math.radians(a)))) for a in range(0, 360, 30)],
                  max(0.002, r * 0.05))
    cv.over('#3a2a1a', ticks * 0.9)
    for a, L in zip(hands, (0.45, 0.62)):
        cv.over('#2a1a10', line([(cx, cy), (cx + r * L * math.cos(math.radians(a)), cy + r * L * math.sin(math.radians(a)))], max(0.002, r * 0.07)))
    cv.over(rim, ell(cx, cy, r * 0.08))


def pulsar(cv, x, y, r, ang, L, col='#9ad0ff', w=0.06):
    """A spinning neutron star with its two opposite beams (cones of half-angle w rad), beam angle ang (deg, CCW)."""
    for s_ in (1, -1):
        a = math.radians(ang) + (0 if s_ > 0 else math.pi)
        tip = (x + L * math.cos(a), y - L * math.sin(a))
        p1 = (x + L * math.cos(a + w), y - L * math.sin(a + w))
        p2 = (x + L * math.cos(a - w), y - L * math.sin(a - w))
        cm = poly([(x, y), p1, p2], soft=2.0) * np.clip(1 - np.sqrt((XN - x) ** 2 + (YN - y) ** 2) / L, 0, 1) ** 0.7
        cv.add(col, cm * 0.75)
        cv.add('#ffffff', line([(x, y), tip], r * 0.4, soft=2.0) * np.clip(1 - np.sqrt((XN - x) ** 2 + (YN - y) ** 2) / L, 0, 1) * 0.6)
    cv.add(col, rot(ring(x, y, r * 3.0, r * 1.0, max(0.002, r * 0.25)), ang - 90, x, y) * 0.6)
    glowdot(cv, x, y, r, '#ffffff', g=3)


@nw
def hz_interplanetary_almanac():
    cv = Canvas(90117)
    if ICON:
        cv.fill(rgrad(0.5, 0.40, 0.85, '#1e3a7a', '#060c22'))
        starfield(cv, 40, 0.6, big=0)
        open_book(cv, 0.5, 0.76, 0.40, 0.24, rows=6)
        S(cv, poly([(0.62, 0.86), (0.66, 0.86), (0.66, 0.98), (0.64, 0.95), (0.62, 0.98)]), '#c83a2a', bv=0.004, sh=0.2)
        pulsar(cv, 0.56, 0.36, mw(0.026, 0.01), 62, 0.42, col='#8ac8ff', w=0.10)
        cv.add('#ffd860', ring(0.56, 0.36, 0.13, 0.04, mw(0.01, 0.003)) * 0.6)
        return fin(cv, 'silver', 'silver')
    # splash: the quiet hall of the almanac
    cv.fill(vgrad('#f0e6cc', '#c0ae84', 0.25, 0.70))
    # vaulted ceiling painted with pulsars as lighthouses
    vault = np.clip((0.30 + 0.05 * ((XN - 0.5) / 0.8) ** 2 - YN) * U / 1.5, 0, 1)
    cv.over(vgrad('#0a1640', '#1a2e66', 0.0, 0.32), vault)
    inside(cv, vault, lambda c: starfield(c, 140, 0.7, big=1))
    for (x, y, a) in ((-0.05, 0.12, 20), (0.22, 0.08, -30), (0.50, 0.15, 75), (0.78, 0.07, 160), (1.05, 0.14, -10)):
        inside(cv, vault, lambda c, x=x, y=y, a=a: pulsar(c, x, y, 0.008, a, 0.22, col='#ffe6a0', w=0.07))
    cv.add('#e8c060', edge(vault, 0.003) * 0.9)
    # tall arched windows
    for x in np.arange(XMIN + 0.08, XMAX, 0.25):
        y0, y1, ww = 0.34, 0.64, 0.07
        wm = union(rect(x - ww, y0 + ww, x + ww, y1), ell(x, y0 + ww, ww, ww) * band(-1, y0 + ww))
        S(cv, union(rect(x - ww - 0.012, y0 + ww, x + ww + 0.012, y1 + 0.01), ell(x, y0 + ww, ww + 0.012, ww + 0.012)), '#a8946a', bv=0.006, gl=0.3, sh=0.2)
        inside(cv, wm, lambda c: (c.fill(vgrad('#020410', '#0a1840', 0.34, 0.64)), starfield(c, 220, 0.9, big=0)))
        cv.over('#6a5a3a', lines([((x, y0), (x, y1)), ((x - ww, 0.50), (x + ww, 0.50))], 0.004) * wm)
    # floor and rows of long desks with clerks and machines
    cv.over(vgrad('#8a6038', '#3a2414', 0.66, 1.0), band(0.66, 1.05))
    for row, (y, s) in enumerate(((0.72, 0.16), (0.80, 0.22))):
        for i, x in enumerate(np.arange(XMIN + 0.06 + row * 0.08, XMAX, 0.17 + row * 0.05)):
            if (i + row) % 3 == 2:
                S(cv, rect(x - 0.03, y - s * 0.55, x + 0.03, y), '#6a5a4a', bv=0.004, gl=0.4, sh=0.2)
                glowdot(cv, x, y - s * 0.45, 0.005, '#ffc060', g=2)
                glowdot(cv, x - 0.012, y - s * 0.3, 0.004, '#8ad0ff', g=2)
            else:
                sci(cv, x, y + s * 0.30, s, d=1 if i % 2 else -1, coat=['#3a4a6a', '#6a3a3a', '#3a5a4a', '#5a4a6a'][(i + row) % 4],
                    skin=SKINS[(i * 3 + row) % 6], hair=HAIRS[(i + row * 2) % 6], arm=70, arm2=60, back=True, legs='#2a2420', sh=0.15)
        bench(cv, XMIN - 0.05, XMAX + 0.05, y, h=0.03, d=0.025, col='#b08050')
    # the almanac open on the near desk beside a brass clock
    bench(cv, XMIN - 0.05, XMAX + 0.05, 0.92, h=0.10, d=0.06, col='#9a6a3a')
    open_book(cv, 0.42, 0.84, 0.20, 0.10, rows=6, tilt=0.025)
    clock(cv, 0.76, 0.80, 0.08)
    return fin(cv, 'silver', 'silver')


@scene
def hz_stellar_occultation_network():
    cv = Canvas(90118)
    cv.fill(vgrad('#000206', '#04081a'))
    starfield(cv, 90, 0.8, big=2)
    sx, sy = 0.52, 0.24
    # the shadow path: a pale band across the dark
    pb = np.clip(1 - np.abs(YN - (0.74 - (XN - 0.5) * 0.10)) / 0.09, 0, 1)
    cv.add('#3a5a8a', pb * 0.35)
    # sight lines
    xs = [0.12, 0.31, 0.50, 0.69, 0.88]
    for x in xs:
        y = 0.74 - (x - 0.5) * 0.10
        cv.add('#9ac8ff', line([(x, y - 0.08), (sx, sy)], mw(0.006, 0.002), soft=1.0) * 0.3)
    # the star winking out behind a small icy body
    cv.glow(ell(sx, sy, 0.03), '#cfe4ff', 0.06, 0.6)
    sunstar(cv, sx, sy, mw(0.016, 0.006), col='#ffffff', glow='#a8c8ff', spikes=4, slen=mw(0.12, 0.06), halo=3, strength=0.6)
    lump(cv, sx - 0.012, sy + 0.004, 0.05, '#c8d4e0', light=(-0.8, -0.3), seed=7, rim=0.8)
    # the row of small telescopes
    for x in xs:
        y = 0.74 - (x - 0.5) * 0.10
        S(cv, rrect(x - 0.05, y, x + 0.05, y + 0.04, 0.01), '#4a5260', bv=0.008, gl=0.4, sh=0.3)
        S(cv, rect(x - 0.12, y + 0.012, x - 0.055, y + 0.028), '#2a4a9a', bv=0.003, gl=0.5, sh=0)
        scope_tube(cv, x, y + 0.01, 0.12, 0.05, 90 - (sx - x) * 40, col='#eaf2fa', ap='#0a1020')
    return fin(cv, 'steel')


@scene
def hz_earths_attic_survey():
    cv = Canvas(90119)
    cv.fill(vgrad('#000104', '#05070e'))
    starfield(cv, 60, 0.7, big=1)
    orb(cv, 0.80, 0.16, 0.065, '#2f78d8', light=(-0.7, -0.4, 0.5), atmo='#8fcfff', atmo_s=0.7)
    mf = rock_field(cv, 0.66, 0.80, 0.48, '#b4b2aa', mare=0.4, ncr=12)
    orb(cv, 0.66, 0.80, 0.48, mf, light=(-0.7, -0.6, 0.4), amb=0.05)
    # tweezers holding the fragment
    tip = (0.40, 0.42)
    P = rotf(tip[0], tip[1], -38)
    arm1 = poly([P(0.0, -0.012), P(0.62, -0.035), P(0.62, -0.005), P(0.0, 0.0)])
    arm2 = poly([P(0.0, 0.012), P(0.62, 0.035), P(0.62, 0.005), P(0.0, 0.0)])
    rk = lump(cv, tip[0] - 0.03, tip[1] - 0.02, 0.07, '#7a7468', light=(-0.8, -0.5), seed=11, shape_only=True)
    S(cv, rk, '#7c766a', bv=0.03, gl=0.3, sh=0.4, depth=1.4)
    cv.add('#e8e0c8', np.clip(rk - shift(rk, 0.01, 0.012), 0, 1) * 0.5)
    cv.over('#9a8a6a', np.clip((noise(cv.rng, 40, 2) - 0.55) * 4, 0, 1) * rk * 0.5)
    S(cv, arm1, '#dfe4ea', bv=0.008, gl=0.8, sh=0.35)
    S(cv, arm2, '#c4ccd4', bv=0.008, gl=0.8, sh=0.35)
    return fin(cv, 'steel')


@scene
def hz_positioning_beacons():
    cv = Canvas(90120)
    cv.fill(vgrad('#000306', '#020a14'))
    starfield(cv, 60, 0.6, big=1)
    sunstar(cv, 0.5, 0.5, mw(0.028, 0.012), spikes=0, halo=4)
    ship = (0.62, 0.66)
    bcs = [(0.18, 0.22), (0.84, 0.18), (0.14, 0.80), (0.88, 0.84)]
    for (x, y) in bcs:
        a = math.degrees(math.atan2(ship[1] - y, ship[0] - x))
        dd = math.hypot(ship[0] - x, ship[1] - y)
        for k in range(1, 5):
            rr = dd * k / 5.0
            cv.add('#4af0ff', arc(x, y, rr, rr, a - 22, a + 22, mw(0.011, 0.004), soft=1.0) * (0.95 - 0.15 * k))
        S(cv, rot(rect(x - 0.03, y - 0.03, x + 0.03, y + 0.03), 45, x, y), '#e8f0f6', bv=0.012, gl=0.6, sh=0.2)
        glowdot(cv, x, y, mw(0.014, 0.005), '#6af8ff', g=3)
    P = rotf(ship[0], ship[1], 30)
    sm = polys([[P(-0.06, -0.02), P(0.04, -0.02), P(0.07, 0.0), P(0.04, 0.02), P(-0.06, 0.02)]])
    cv.glow(ell(*P(-0.08, 0.0), 0.012), '#9ae8ff', 0.03, 0.9)
    S(cv, sm, '#f4f6f8', bv=0.01, gl=0.7, sh=0.2)
    return fin(cv, 'steel')


@scene
def hz_astrophotonic_spectrograph():
    cv = Canvas(90121)
    cv.fill(rgrad(0.3, 0.55, 0.9, '#121420', '#020204'))
    lx, ly = 0.36, 0.56
    beam(cv, bez((XMIN - 0.05, 0.80), (0.12, 0.60), (lx, ly), 30), '#fff2e0', mw(0.03, 0.012), glow=mw(0.05, 0.02))
    S(cv, rot(poly([(lx - 0.06, ly - 0.035), (lx + 0.03, ly - 0.015), (lx + 0.03, ly + 0.015), (lx - 0.06, ly + 0.035)]), 0, lx, ly), '#8a929c',
      bv=0.008, gl=0.6, sh=0.3)
    n = 9
    rain = ['#ff3a3a', '#ff9a2a', '#ffe83a', '#5aff5a', '#3ae8ff', '#4a6aff', '#b45aff']
    for i in range(n):
        t = i / (n - 1.0)
        ey = 0.16 + 0.70 * t
        ex = 0.80 - 0.06 * abs(t - 0.5)
        pts = bez((lx + 0.03, ly), (lx + 0.22, ly + (ey - ly) * 0.3), (ex, ey), 20)
        cv.add('#e8f0ff', line(pts, mw(0.007, 0.0025), soft=1.0) * 0.7)
        cv.glow(line(pts, mw(0.007, 0.0025)), '#cfe0ff', mw(0.01, 0.004), 0.3)
        for j, c in enumerate(rain):
            cv.add(c, rect(ex + 0.01 + j * 0.016, ey - 0.014, ex + 0.026 + j * 0.016, ey + 0.014, soft=1.0) * 0.95)
        cv.glow(rect(ex + 0.01, ey - 0.012, ex + 0.12, ey + 0.012), '#ffffff', 0.012, 0.25)
    return fin(cv, 'steel')


@scene
def hz_orbiting_guide_star():
    cv = Canvas(90122)
    cv.fill(vgrad('#020616', '#0c1a44'))
    starfield(cv, 70, 0.7, big=2)
    hull_curve(cv, 0.5, 2.30, 1.55, col='#9aa4b0')
    # telescope dome with its open slit
    dx, dy, dr = 0.48, 0.80, 0.24
    S(cv, rect(dx - dr, dy - 0.02, dx + dr, dy + 0.10), '#c8ccd2', bv=0.012, gl=0.4)
    dome = ell(dx, dy - 0.02, dr, dr * 0.95) * band(-1, dy - 0.02)
    S(cv, dome, vgrad('#ffffff', '#b8c0c8', dy - dr, dy), bv=0.05, gl=0.7)
    slit = rot(rect(dx - 0.05, dy - dr - 0.05, dx + 0.05, dy - 0.03), -22, dx, dy - 0.03) * dome
    cv.over('#06081a', slit)
    cv.add('#ffe8a0', rot(ell(dx + 0.02, dy - 0.12, 0.03, 0.018), -22, dx, dy - 0.03) * slit * 0.8)
    # the guide-star satellite shining down
    sx, sy = 0.76, 0.16
    tx, ty = dx + 0.035, dy - 0.15
    dots = ells([(sx + (tx - sx) * t, sy + 0.05 + (ty - sy - 0.05) * t, mw(0.006, 0.0025), mw(0.006, 0.0025)) for t in np.linspace(0.12, 0.92, 9)])
    cv.add('#ffe8a0', dots * 0.75)
    small_sat(cv, sx, sy, 0.11, ang=-15, body='#e0a838', panel='#2a3a7a')
    sunstar(cv, sx - 0.01, sy + 0.05, mw(0.016, 0.007), col='#ffffff', glow='#ffd870', spikes=4, slen=mw(0.10, 0.05), sw=mw(0.008, 0.003),
            halo=4, rot0=45)
    return fin(cv, 'steel')


@scene
def hz_asteroid_neutrino_observatory():
    cv = Canvas(90123)
    cv.fill(vgrad('#020101', '#0a0604'))
    starfield(cv, 60, 0.7, big=1)
    cx, cy, r = 0.50, 0.52, 0.36
    am = lump(cv, cx, cy, r, '#6a4a32', light=(-0.8, -0.5), seed=21, shape_only=True)
    S(cv, am, '#6e4e34', bv=0.08, gl=0.15, sh=0.3, depth=1.3)
    cv.mul(np.clip((noise(cv.rng, 12, 3) - 0.5) * 2, 0, 1) * am, 0.4)
    for (x, y, rr) in ((0.30, 0.34, 0.05), (0.68, 0.30, 0.04), (0.74, 0.70, 0.05), (0.24, 0.66, 0.035)):
        cv.mul(ell(x, y, rr) * am, 0.35)
        cv.add('#c8a070', np.clip(shift(ell(x, y, rr), 0.006, 0.008) - ell(x, y, rr), 0, 1) * am * 0.4)
    # the cut-away face
    cut = poly([(cx - 0.02, cy - 0.30), (cx + 0.30, cy - 0.10), (cx + 0.26, cy + 0.26), (cx - 0.08, cy + 0.30), (cx - 0.24, cy + 0.04)]) * am
    cv.over(np.clip(tex(cv, '#3a2618', 30, 0.4), 0, 1), cut)
    cv.over('#1a0e06', edge(cut, mw(0.006, 0.002)) * 0.8)
    # spherical detector chamber lined with small lights
    kx, ky, kr = cx + 0.03, cy + 0.0, 0.17
    cv.glow(ell(kx, ky, kr), '#ffb030', 0.06, 0.8)
    cv.over(rgrad(kx - 0.04, ky - 0.05, kr * 1.2, '#ffe080', '#a85a10'), ell(kx, ky, kr))
    dots = []
    for lat in range(-60, 61, 30):
        for lon in range(0, 360, 30 if ICON else 18):
            la, lo = math.radians(lat), math.radians(lon)
            z = math.cos(la) * math.cos(lo)
            if z < 0:
                continue
            dots.append((kx + kr * 0.88 * math.cos(la) * math.sin(lo), ky - kr * 0.88 * math.sin(la), mw(0.010, 0.004), mw(0.010, 0.004)))
    dm = ells(dots, soft=1.0)
    cv.over('#5a3006', dm * 0.6)
    cv.add('#fff6c0', ells([(x - 0.002, y - 0.002, rx * 0.5, ry * 0.5) for (x, y, rx, ry) in dots], soft=1.0) * 0.9)
    cv.over('#2a1606', edge(ell(kx, ky, kr), mw(0.008, 0.003)) * 0.8)
    return fin(cv, 'steel')


@scene
def hz_optical_background_probe():
    cv = Canvas(90124)
    cv.fill(vgrad('#000000', '#030305'))
    rng = cv.rng
    for i in range(14 if ICON else 40):
        blob_gal(cv, randx(rng), rng.random(), 0.012 + 0.02 * rng.random(), 0.006 + 0.01 * rng.random(), rng.random() * 180,
                 ['#a89060', '#8a8a9a', '#9a7a5a'][i % 3], a=0.45)
    starfield(cv, 25, 0.5, big=0)
    sunstar(cv, 0.08, 0.90, mw(0.008, 0.004), spikes=4, slen=mw(0.05, 0.025), halo=3, strength=0.8)
    # the probe: a small gold body with a long black baffle tube
    P = rotf(0.30, 0.70, 40)
    L, r = 0.56, 0.075
    tube = polys([[P(0, -r), P(L, -r * 1.15), P(L, r * 1.15), P(0, r)]])
    S(cv, tube, '#16161a', bv=0.02, gl=0.6, sh=0.3, ol=0.7)
    cv.add('#6a6a74', lines([(P(L * f, -r * (1 + 0.15 * f)), P(L * f, r * (1 + 0.15 * f))) for f in (0.2, 0.4, 0.6, 0.8)], mw(0.008, 0.003)) * tube * 0.7)
    cv.add('#9a9aa4', line([P(0.02, -r), P(L, -r * 1.15)], mw(0.008, 0.003)) * 0.8)
    fx, fy = P(L, 0)
    S(cv, rot(ell(fx, fy, r * 0.4, r * 1.18), 40, fx, fy), '#5a5a62', bv=0.006, gl=0.6, sh=0)
    cv.over('#000000', rot(ell(fx, fy, r * 0.30, r * 0.98), 40, fx, fy))
    bx, by = P(-0.06, 0)
    S(cv, rot(rrect(bx - 0.07, by - 0.06, bx + 0.07, by + 0.06, 0.01), 40, bx, by), '#c8963a', bv=0.012, gl=0.7, sh=0.3)
    cv.mul(np.clip((noise(rng, 50, 2) - 0.5) * 3, 0, 1) * rot(rrect(bx - 0.07, by - 0.06, bx + 0.07, by + 0.06, 0.01), 40, bx, by), 0.35)
    S(cv, line([P(-0.10, 0.05), P(-0.24, 0.18)], mw(0.012, 0.005)), '#7a7a80', bv=0, sh=0)
    S(cv, rot(rrect(*P(-0.27, 0.20), *(lambda q: (q[0] + 0.06, q[1] + 0.035))(P(-0.27, 0.20)), 0.01), 40, *P(-0.24, 0.22)), '#4a4a50', bv=0.006,
      gl=0.4, sh=0.1)
    return fin(cv, 'steel')


@scene
def hz_molecular_line_observatory():
    cv = Canvas(90125)
    n1, n2 = noise(cv.rng, 4, 4), noise(cv.rng, 9, 3)
    neb = np.clip((n1 - 0.35) * 1.8, 0, 1)
    cv.fill(vgrad('#0a0414', '#140820'))
    cv.add('#8a2aa8', neb * 0.55)
    cv.add('#e05ab8', np.clip((n2 - 0.55) * 3, 0, 1) * neb * 0.4)
    cv.mul(np.clip((noise(cv.rng, 6, 3) - 0.55) * 4, 0, 1), 0.7)
    starfield(cv, 50, 0.7, big=1)
    # the spectrum strip
    y0, y1 = 0.44, 0.60
    sm = rect(XMIN - 0.1, y0, XMAX + 0.1, y1) if WIDE else rect(0.06, y0, 0.94, y1)
    t = np.clip((XN - 0.06) / 0.88, 0, 1)
    hue = (np.stack([np.clip(1.6 - np.abs(t * 3 - 3.0) * 1.2, 0, 1), np.clip(1.3 - np.abs(t * 3 - 1.8) * 1.2, 0, 1),
                     np.clip(1.2 - np.abs(t * 3 - 0.4) * 1.3, 0, 1)], -1) * 0.5 + C('#ffc860') * 0.6)
    cv.glow(sm, '#ffcf6a', 0.04, 0.4)
    cv.over(np.clip(hue, 0, 1), sm)
    lines_x = [0.17, 0.26, 0.29, 0.43, 0.58, 0.66, 0.79, 0.86]
    dark = lines([((x, y0), (x, y1)) for x in lines_x], mw(0.012, 0.004))
    cv.over('#100818', dark * sm)
    bright = [0.37, 0.52, 0.72]
    for x in bright:
        cv.add('#ffffff', line([(x, y0 - 0.01), (x, y1 + 0.01)], mw(0.012, 0.004)) * 0.9)
        cv.glow(line([(x, y0), (x, y1)], mw(0.012, 0.004)), '#fff0b0', 0.02, 0.8)
        S(cv, poly([(x - 0.025, y0 - 0.075), (x + 0.025, y0 - 0.075), (x, y0 - 0.025)]), '#ffd040', bv=0.006, gl=0.6, sh=0.3)
    cv.over('#2a1a10', edge(sm, mw(0.006, 0.002)) * 0.8)
    return fin(cv, 'steel')


@scene
def hz_planetary_climate_watch():
    cv = Canvas(90126)
    cv.fill(vgrad('#010206', '#06080e'))
    starfield(cv, 60, 0.7, big=1)
    cx, cy, r = 0.44, 0.60, 0.36
    col = full3('#b8522a') * (0.8 + 0.4 * noise(cv.rng, 6, 4))[..., None]
    dx, dy = (XN - cx) / r, (YN - cy) / r
    sw = np.sin(dy * 9 + np.sin(dx * 4 + dy * 2) * 1.6 + noise(cv.rng, 5, 2) * 3)
    cl = np.clip((sw - 0.75) * 4, 0, 1) * np.clip(1 - np.abs(dy) * 0.9, 0, 1)
    col = col * (1 - 0.8 * cl[..., None]) + C('#f6f0ea') * 0.8 * cl[..., None]
    cap = np.clip((-dy - 0.78) * 8, 0, 1)
    col = col * (1 - cap[..., None]) + C('#f4f4f2') * cap[..., None]
    orb(cv, cx, cy, r, col, light=(-0.6, -0.55, 0.55), atmo='#7ab8ff', atmo_s=1.0, amb=0.04)
    # satellite drawing its temperature curve behind it
    sx, sy = 0.80, 0.18
    pts = [(0.08 + (sx - 0.12 - 0.08) * t / 30.0, 0.30 - 0.05 * math.sin(t * 0.5) - 0.03 * t / 30.0) for t in range(31)]
    m = line(pts, mw(0.012, 0.004), soft=1.0)
    g = hgrad('#5aa8ff', '#ff5a3a', 0.08, sx)
    cv.glow(m, '#ffffff', mw(0.012, 0.005), 0.3)
    cv.over(g, m)
    small_sat(cv, sx, sy, 0.10, ang=-20, body='#f0f0ee', panel='#2a4aa0')
    return fin(cv, 'steel')


@scene
def hz_gravitational_wave_triangle():
    cv = Canvas(90127)
    cv.fill(vgrad('#020000', '#080204'))
    starfield(cv, 70, 0.7, big=2)
    # the ripple passing through
    cx, cy = -0.10, 1.10
    d = np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2)
    rip = np.clip(1 - np.abs(np.sin(d * 22)) * 3, 0, 1) * np.clip(1 - np.abs(d - 0.95) / 0.5, 0, 1)
    cv.add('#ffffff', rip * 0.18)
    vs = [(0.50, 0.15), (0.12, 0.80), (0.88, 0.78)]

    def bent(p, q):
        pts = []
        for i in range(31):
            t = i / 30.0
            x, y = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
            dd = math.hypot(x - cx, y - cy)
            o = 0.008 * math.sin(dd * 22)
            pts.append((x + o, y - o))
        return pts
    for i in range(3):
        beam(cv, bent(vs[i], vs[(i + 1) % 3]), '#ff3a2a', mw(0.012, 0.004), glow=mw(0.025, 0.01))
    for (x, y) in vs:
        S(cv, ell(x, y, 0.055, 0.04), '#e8e6e0', bv=0.016, gl=0.7, sh=0.3)
        S(cv, rect(x - 0.055, y - 0.006, x + 0.055, y + 0.006), '#c8a040', bv=0.003, gl=0.5, sh=0)
        glowdot(cv, x, y - 0.002, mw(0.012, 0.005), '#ff6a4a', g=2.5)
    return fin(cv, 'steel')


@scene
def hz_deep_field_telescope():
    cv = Canvas(90128)
    room(cv, '#e8dcc4', '#7a5a3a', fy=0.84, win='land', shape='strip', wy=(0.02, 0.09), frame='#8a7a60', spill_k=0.1)
    x0, y0, x1, y1 = 0.15, 0.14, 0.85, 0.72
    S(cv, rect(x0 - 0.035, y0 - 0.035, x1 + 0.035, y1 + 0.035), vgrad('#ffe08a', '#a8761c', y0, y1), bv=0.02, gl=0.7, sh=0.45)
    fm = rect(x0, y0, x1, y1)
    rng = cv.rng

    def deep(c):
        c.fill(vgrad('#020206', '#04040c'))
        for i in range(70 if ICON else 160):
            x, y = x0 + (x1 - x0) * rng.random(), y0 + (y1 - y0) * rng.random()
            sz = (0.006 + 0.022 * rng.random() ** 2.5) * (1.0 if ICON else 0.8)
            col = ['#ffd890', '#8ab8ff', '#ff8a6a', '#ffffff', '#c8a0ff', '#ffb050'][int(rng.integers(0, 6))]
            if sz > 0.018 and rng.random() < 0.6:
                galaxy(c, x, y, sz * 1.6, ang=rng.random() * 180, tilt=0.4 + 0.5 * rng.random(), col=col, core='#fff4e0', n=8)
            else:
                blob_gal(c, x, y, sz, sz * (0.4 + 0.5 * rng.random()), rng.random() * 180, col, a=0.9)
    inside(cv, fm, deep)
    sunstar(cv, 0.62, 0.30, mw(0.008, 0.003), spikes=4, slen=mw(0.05, 0.02), halo=3, strength=0.8)
    cv.add('#ffffff', poly([(x0, y0), (x0 + 0.20, y0), (x0, y0 + 0.25)], soft=6) * fm * 0.06)
    sci(cv, 0.80, 1.02, 0.46, d=-1, coat='#3a5a7a', skin=SKINS[4], hair=HAIRS[3], arm=10, back=True, legs='#2a2a34')
    return fin(cv, 'steel')


@scene
def hz_nearby_stars_survey():
    cv = Canvas(90129)
    cv.fill(rgrad(0.5, 0.5, 0.75, '#18306a', '#060e26'))
    cx, cy = 0.5, 0.52
    for rr in (0.12, 0.22, 0.32, 0.42):
        cv.add('#e8c060', ring(cx, cy, rr, rr * 0.92, mw(0.007, 0.0025)) * 0.45)
    cv.add('#8aa8e0', lines([((cx - 0.45, cy), (cx + 0.45, cy)), ((cx, cy - 0.42), (cx, cy + 0.42))], mw(0.005, 0.002)) * 0.3)
    starfield(cv, 30, 0.4, big=0)
    reds = [(0.24, 0.30, 0.020), (0.78, 0.36, 0.024), (0.70, 0.78, 0.018), (0.28, 0.74, 0.016), (0.40, 0.20, 0.014), (0.86, 0.60, 0.014)]
    for (x, y, r) in reds:
        n = int(math.hypot(x - cx, y - cy) / 0.03)
        dots = ells([(cx + (x - cx) * (k + 0.5) / n, cy + (y - cy) * (k + 0.5) / n, mw(0.006, 0.0025), mw(0.006, 0.0025)) for k in range(1, n - 1)])
        cv.add('#ffd860', dots * 0.8)
        glowdot(cv, x, y, mw(r, r * 0.5), '#ff4a2a', g=2.5)
        cv.add('#ff6a4a', ring(x, y, mw(r * 2.4, r * 1.6), mw(r * 2.4, r * 1.6), mw(0.009, 0.003)) * 0.9)
    glowdot(cv, cx, cy, mw(0.03, 0.014), '#ffd040', g=3.5)
    return fin(cv, 'steel')


@scene
def hz_cosmic_shear_survey():
    cv = Canvas(90130)
    cv.fill(vgrad('#020208', '#05030e'))
    cx, cy = 0.5, 0.5
    cv.add('#3a1a6a', radial(cx, cy, 0.28) ** 2 * 0.35)
    rng = cv.rng
    cv.add('#6a3ab0', ring(cx, cy, 0.16, 0.16, 0.10, soft=12) * 0.25)
    for i in range(130 if ICON else 360):
        x, y = randx(rng), rng.random()
        d = math.hypot(x - cx, y - cy)
        if d < 0.10:
            continue
        tang = math.degrees(math.atan2(-(y - cy), x - cx)) + 90
        k = 1.25 + 1.8 * math.exp(-(d - 0.10) / 0.18)
        s = (0.013 + 0.016 * rng.random()) * (1.0 if ICON else 0.7)
        col = ['#6a9aff', '#a87aff', '#8ad0ff', '#c8a0ff'][int(rng.integers(0, 4))]
        blob_gal(cv, x, y, s * k, s / k, tang, col, a=0.95)
    return fin(cv, 'steel')


@nw
def hz_far_planet_search():
    cv = Canvas(90131)
    if ICON:
        cv.fill(vgrad('#010206', '#04081a'))
        starfield(cv, 80, 0.6, big=1)
        cx, cy, r = 0.50, 0.48, 0.27
        S(cv, line([(cx + r * 0.7, cy + r * 0.7), (0.90, 0.90)], 0.07), '#3a3e46', bv=0.02, gl=0.5, sh=0.4)
        S(cv, line([(cx + r * 0.9, cy + r * 0.9), (cx + r * 1.15, cy + r * 1.15)], 0.08), '#a8b0ba', bv=0.02, gl=0.6, sh=0.2)
        lm = ell(cx, cy, r)
        inside(cv, lm, lambda c: (c.fill(rgrad(cx, cy, r, '#0a1430', '#02040e')), starfield(c, 30, 1.0, big=0, size=2.2)))
        glowdot(cv, cx + 0.06, cy - 0.04, mw(0.012, 0.005), '#cfe4ff', g=2, a=0.7)
        cv.add('#8ac8ff', ring(cx + 0.06, cy - 0.04, 0.055, 0.055, mw(0.01, 0.004)) * 0.95)
        S(cv, ring(cx, cy, r + 0.015, r + 0.015, 0.035), '#d8dee6', bv=0.012, gl=0.8, sh=0.35)
        cv.add('#ffffff', arc(cx, cy, r - 0.03, r - 0.03, 200, 250, mw(0.014, 0.005), soft=2) * 0.35)
        return fin(cv, 'silver', 'silver')
    # splash: the long dim gallery
    cv.fill(vgrad('#0c1018', '#04060a'))
    vx, vy = 0.5, 0.42
    # converging walls lined with screens of black sky
    for side in (-1, 1):
        for k in range(6):
            z0, z1 = 1.0 / (1 + k * 0.55), 1.0 / (1 + (k + 0.8) * 0.55)
            xa, xb = vx + side * 0.95 * z0, vx + side * 0.95 * z1
            ya0, ya1 = vy - 0.30 * z0, vy + 0.18 * z0
            yb0, yb1 = vy - 0.30 * z1, vy + 0.18 * z1
            sm = poly([(xa, ya0), (xb, yb0), (xb, yb1), (xa, ya1)])
            S(cv, sm, '#2a2e36', bv=0.004, gl=0.2, sh=0.2, ol=0.5)
            inner = poly([(xa - side * 0.01 * z0, ya0 + 0.012 * z0), (xb + side * 0.01 * z1, yb0 + 0.012 * z1), (xb + side * 0.01 * z1, yb1 - 0.012 * z1),
                          (xa - side * 0.01 * z0, ya1 - 0.012 * z0)])
            inside(cv, inner, lambda c: (c.fill('#03050c'), starfield(c, 160, 0.7, big=0)))
            cv.glow(inner, '#5a8ac8', 0.02, 0.12)
    # the far window: the Sun only a bright star
    S(cv, rrect(vx - 0.10, vy - 0.16, vx + 0.10, vy + 0.06, 0.01), '#3a404a', bv=0.006)
    wm = rect(vx - 0.085, vy - 0.145, vx + 0.085, vy + 0.045)
    inside(cv, wm, lambda c: (c.fill('#010206'), starfield(c, 200, 0.8, big=0)))
    sunstar(cv, vx + 0.02, vy - 0.06, 0.006, spikes=4, slen=0.05, halo=4)
    # floor
    fl = poly([(XMIN - 0.1, 1.05), (XMAX + 0.1, 1.05), (vx + 0.12, vy + 0.08), (vx - 0.12, vy + 0.08)])
    cv.over(vgrad('#1a1e26', '#2a303a', vy, 1.0), fl)
    # the desk with two images side by side; the astronomers
    bench(cv, 0.12, 0.88, 0.80, h=0.12, d=0.05, col='#4a505a')
    for (x0_, moved) in ((0.24, False), (0.52, True)):
        S(cv, rect(x0_ - 0.01, 0.53, x0_ + 0.25, 0.75), '#2a2e36', bv=0.008, gl=0.3, sh=0.35)
        im = rect(x0_, 0.545, x0_ + 0.24, 0.735)
        cv.over('#02040a', im)
        rr = np.random.default_rng(5)
        cv.add('#d8e4ff', ells([(x0_ + 0.24 * rr.random(), 0.545 + 0.19 * rr.random(), 0.0025, 0.0025) for _ in range(40)]) * 0.9 * im)
        px = x0_ + (0.15 if moved else 0.12)
        glowdot(cv, px, 0.62, 0.004, '#8ac8ff', g=2)
        if moved:
            cv.add('#8ac8ff', ring(px, 0.62, 0.02, 0.02, 0.003) * 0.9)
        cv.glow(im, '#4a7ab8', 0.03, 0.15)
    sci(cv, 0.12, 1.02, 0.46, d=1, coat='#4a5a6e', skin=SKINS[0], hair=HAIRS[3], arm=(70, 30), arm2=10, legs='#1e222a', back=True)
    sci(cv, 0.88, 1.03, 0.48, d=-1, coat='#5a4a5e', skin=SKINS[1], hair=HAIRS[1], arm=(80, 60), arm2=20, legs='#1e222a', back=True)
    return fin(cv, 'silver', 'silver')


@scene
def hz_habitat_archaeology_survey():
    cv = Canvas(90132)
    cv.fill(vgrad('#f2ecdc', '#c8bea4'))
    # wall panels with teal trim
    cv.over('#4a9a9a', lines([((0.0, 0.06), (1.0, 0.06)), ((0.0, 0.94), (1.0, 0.94))], 0.025))
    cv.mul(lines([((0.33, 0.0), (0.33, 1.0)), ((0.67, 0.0), (0.67, 1.0))], mw(0.006, 0.002)), 0.15)
    # porthole at the side
    S(cv, ell(0.90, 0.30, 0.10), '#9aa2aa', bv=0.016, gl=0.6)
    inside(cv, ell(0.90, 0.30, 0.075), lambda c: (c.fill('#020410'), starfield(c, 200, 1.0, big=1)))
    # the marked square with tape corners
    x0, y0, x1, y1 = 0.18, 0.20, 0.76, 0.78
    cv.mul(rect(x0, y0, x1, y1), 0.06)
    tape = Z()
    L = 0.12
    for (x, y, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        tape = union(tape, rect(min(x, x + sx * L), y - 0.012, max(x, x + sx * L), y + 0.012), rect(x - 0.012, min(y, y + sy * L), x + 0.012, max(y, y + sy * L)))
    S(cv, tape, '#1a9a8a', bv=0.006, gl=0.4, sh=0.2)
    # objects strapped to the wall
    S(cv, rrect(0.28, 0.30, 0.40, 0.46, 0.02), '#e8e8ea', bv=0.014, gl=0.5, sh=0.4)
    S(cv, rect(0.40, 0.34, 0.44, 0.40), '#e8e8ea', bv=0.006, sh=0.2)
    S(cv, rot(rrect(0.50, 0.30, 0.66, 0.34, 0.01), -30, 0.58, 0.32), '#e8761c', bv=0.008, gl=0.5, sh=0.35)
    S(cv, rot(rect(0.48, 0.52, 0.70, 0.66), 8, 0.59, 0.59), '#5a8ac8', bv=0.02, gl=0.2, sh=0.4)
    S(cv, rot(rrect(0.27, 0.56, 0.42, 0.66, 0.015), -10, 0.34, 0.61), '#3a3a40', bv=0.012, gl=0.5, sh=0.4)
    cv.over('#5ab0ff', rot(rect(0.29, 0.575, 0.40, 0.645), -10, 0.34, 0.61) * 0.7)
    straps = lines([((0.26, 0.38), (0.42, 0.38)), ((0.47, 0.59), (0.71, 0.59)), ((0.25, 0.61), (0.44, 0.61))], mw(0.016, 0.006))
    S(cv, straps, '#2a2a2e', bv=0.003, sh=0.2)
    # camera frame overlay
    br = Z()
    L2 = 0.08
    for (x, y, sx, sy) in ((0.10, 0.12, 1, 1), (0.84, 0.12, -1, 1), (0.10, 0.86, 1, -1), (0.84, 0.86, -1, -1)):
        br = union(br, line([(x + sx * L2, y), (x, y), (x, y + sy * L2)], mw(0.018, 0.006)))
    cv.over('#101418', br * 0.9)
    glowdot(cv, 0.80, 0.16, mw(0.014, 0.005), '#ff3a2a', g=1.8)
    return fin(cv, 'steel')


def moon_map(cv, m, x0, y0, x1, y1, col='#8aa8c8', grid='#2a4a7a'):
    """Grid map of a cratered moon inside mask m."""
    def f(c):
        c.fill(vgrad(lighten(col, 0.15), darken(col, 0.1), y0, y1))
        rng = np.random.default_rng(31)
        for i in range(16):
            x, y = x0 + (x1 - x0) * rng.random(), y0 + (y1 - y0) * rng.random()
            r = (0.01 + 0.04 * rng.random() ** 2) * (x1 - x0) / 0.6
            c.over(darken(col, 0.3), ring(x, y, r, r * 0.9, max(0.003, r * 0.25)) * 0.8)
            c.over(darken(col, 0.12), ell(x, y, r * 0.85) * 0.5)
        n = noise(c.rng, 8, 3)
        c.img = np.clip(c.img * (0.9 + 0.2 * n[..., None]), 0, 1)
        g = lines([((x0 + (x1 - x0) * k / 6.0, y0), (x0 + (x1 - x0) * k / 6.0, y1)) for k in range(1, 6)] +
                  [((x0, y0 + (y1 - y0) * k / 5.0), (x1, y0 + (y1 - y0) * k / 5.0)) for k in range(1, 5)], mw(0.006, 0.0025))
        c.over(grid, g * 0.6)
    inside(cv, m, f)


@nw
def hz_bureau_of_planetary_charts():
    cv = Canvas(90133)
    if ICON:
        cv.fill(rgrad(0.5, 0.45, 0.85, '#2a4a7a', '#0c1426'))
        cv.over(vgrad('#6a4a2a', '#3a2614', 0.8, 1.0), band(0.80, 1.05))
        x0, y0, x1, y1 = 0.16, 0.26, 0.84, 0.76
        pm = rect(x0, y0, x1, y1)
        S(cv, pm, '#e8d8a8', bv=0.008, gl=0.1, sh=0.45)
        moon_map(cv, rect(x0 + 0.04, y0 + 0.03, x1 - 0.04, y1 - 0.03), x0 + 0.04, y0 + 0.03, x1 - 0.04, y1 - 0.03)
        cv.over('#7a5a2a', edge(rect(x0 + 0.04, y0 + 0.03, x1 - 0.04, y1 - 0.03), mw(0.006, 0.002)) * 0.8)
        for (y, top) in ((y0, True), (y1, False)):
            roll = rrect(x0 - 0.04, y - 0.045, x1 + 0.04, y + 0.045, 0.045)
            S(cv, roll, vgrad('#f2e4b8', '#b8a070', y - 0.045, y + 0.045), bv=0.03, gl=0.5, sh=0.35)
            S(cv, ell(x0 - 0.04, y, 0.025, 0.045), '#7a4a22', bv=0.01, gl=0.5, sh=0)
            S(cv, ell(x1 + 0.04, y, 0.025, 0.045), '#7a4a22', bv=0.01, gl=0.5, sh=0)
        # dividers
        hx, hy = 0.66, 0.30
        S(cv, line([(hx, hy), (0.36, 0.70)], 0.022), '#d8b048', bv=0.008, gl=0.8, sh=0.4)
        S(cv, line([(hx, hy), (0.50, 0.74)], 0.022), '#c8a038', bv=0.008, gl=0.8, sh=0.4)
        S(cv, ell(hx, hy, 0.035), '#e8c060', bv=0.012, gl=0.8, sh=0.3)
        return fin(cv, 'silver', 'silver')
    # splash: the great drafting hall
    cv.fill(vgrad('#0a1630', '#1a2a50', 0.0, 0.5))
    starfield(cv, 60, 0.4, big=0)
    # arches along the back wall
    for x in np.arange(XMIN + 0.05, XMAX, 0.22):
        S(cv, rect(x - 0.02, 0.10, x + 0.02, 0.56), '#c8b080', bv=0.008, gl=0.4, sh=0.3)
        cv.add('#e8c878', arc(x + 0.11, 0.30, 0.09, 0.14, 180, 360, 0.008) * 0.6)
    # floor: a glowing map of the Solar System in perspective
    fy = 0.56
    fl = band(fy, 1.05)
    cv.over(vgrad('#2a2614', '#0e0c08', fy, 1.0), fl)
    cx, cy = 0.5, 0.76
    for i, rr in enumerate((0.07, 0.12, 0.18, 0.27, 0.42, 0.60, 0.80, 1.0)):
        cv.add('#e8c060', ring(cx, cy, rr * 1.2, rr * 0.22, 0.003) * fl * 0.7)
        a = (i * 67) % 360
        px, py = cx + rr * 1.2 * math.cos(math.radians(a)), cy + rr * 0.22 * math.sin(math.radians(a))
        glowdot(cv, px, py, 0.006, '#fff0c0', g=2)
    glowdot(cv, cx, cy, 0.02, '#ffe080', g=3.5)
    cv.add('#e8c060', blur(ell(cx, cy, 0.8, 0.15), 0.05) * fl * 0.15)
    # the globes of the planets turning overhead
    for (x, y, r, body) in ((0.12, 0.20, 0.10, 'jupiter'), (0.42, 0.13, 0.06, 'mars'), (0.70, 0.20, 0.08, 'earth'), (0.98, 0.14, 0.07, 'saturn'),
                            (-0.18, 0.12, 0.05, 'neptune'), (1.18, 0.26, 0.05, 'moon')):
        S(cv, line([(x, -0.02), (x, y - r)], 0.003), '#c8b080', bv=0, sh=0, ol=0.3)
        K.planet(cv, x, y, r, body, light=(-0.4, -0.7))
        cv.add('#e8c060', ring(x, y, r * 1.12, r * 1.12, 0.004) * 0.7)
    # cartographers walking across the map
    for (x, base, s, d, c) in ((0.24, 0.86, 0.26, 1, '#e8e0cc'), (0.62, 0.70, 0.18, -1, '#3a5a8a'), (0.82, 0.92, 0.30, -1, '#8a3a3a'),
                               (0.04, 0.72, 0.18, 1, '#5a6a3a'), (1.06, 0.80, 0.22, -1, '#e8e0cc')):
        sci(cv, x, base, s, d=d, coat=c, skin=SKINS[int(x * 10) % 6], hair=HAIRS[int(x * 7) % 6], arm=40, arm2=20, stride=0.3, legs='#2a2a30',
            sh=0.2)
    return fin(cv, 'silver', 'silver')


# ============================================================== BL - Laboratories
from icons_r8_threads_e import head_profile_m, brain_paint


def helix_draw(cv, cx, y0, y1, w, turns=2.0, c1='#9ad0ff', c2='#e8f4ff', rung='#cfe8ff', lw=None, snap=None, snapc='#ff9a3a', glow=True):
    """A vertical DNA double helix of light. snap = index of a rung drawn broken and glowing."""
    lw = lw or mw(0.014, 0.005)
    n = 80
    s1, s2 = [], []
    for i in range(n + 1):
        t = i / float(n)
        ph = t * turns * 2 * math.pi
        y = y0 + (y1 - y0) * t
        s1.append((cx + w * math.sin(ph), y))
        s2.append((cx + w * math.sin(ph + math.pi), y))
    nr = int(turns * 7)
    rungs, broken = [], None
    for k in range(nr):
        i = int((k + 0.5) / nr * n)
        if snap is not None and k == snap:
            broken = (s1[i], s2[i])
            continue
        rungs.append((s1[i], s2[i]))
    rm = lines(rungs, lw * 0.7, soft=1.0)
    if glow:
        cv.glow(rm, rung, lw * 1.5, 0.4)
    cv.add(rung, rm * 0.8)
    for s, c in ((s1, c1), (s2, c2)):
        beam(cv, s, c, lw, glow=lw * 2.5, a=0.95)
    if broken:
        (ax, ay), (bx, by) = broken
        mx = (ax + bx) / 2
        for (p, q) in (((ax, ay), (mx - (bx - ax) * 0.12, ay - 0.02)), ((bx, by), (mx + (bx - ax) * 0.12, by + 0.02))):
            beam(cv, [p, q], snapc, lw * 1.1, glow=lw * 3)
        return (mx, ay)
    return None


def tardigrade(cv, cx, cy, s, ang=0.0, col='#d8963a'):
    """A plump water bear: segmented body, round head with a little mouth, four pairs of stubby clawed legs."""
    P = rotf(cx, cy, ang)
    for (du, dv, shade) in ((0.07, -0.05, 0.35), (0.0, 0.0, 0.10)):
        legs = Z()
        claws = Z()
        for k, u in enumerate((-0.32, -0.10, 0.12, 0.33)):
            u = u + du
            a = P(u * s, (0.10 + dv) * s)
            b = P(u * s + 0.02 * s, (0.30 + dv) * s)
            legs = union(legs, line([a, b], 0.13 * s))
            for dd in (-0.045, 0.0, 0.045):
                c = P(u * s + 0.02 * s + dd * s, (0.31 + dv) * s)
                d_ = P(u * s + 0.02 * s + dd * s * 1.8, (0.40 + dv) * s)
                claws = union(claws, line([c, d_], 0.022 * s))
        S(cv, legs, darken(col, shade), bv=0.05 * s, gl=0.3, sh=0.3)
        S(cv, claws, '#2a1a10', bv=0, gl=0, sh=0, ol=0.3)
    segs = [(-0.30, 0.0, 0.21, 0.23), (-0.08, -0.03, 0.22, 0.26), (0.14, -0.03, 0.21, 0.25), (0.36, 0.0, 0.17, 0.20)]
    body = Z()
    for (u, v, ru, rv) in segs:
        x, y = P(u * s, v * s)
        body = union(body, rot(ell(x, y, ru * s, rv * s), ang, x, y))
    S(cv, body, col, bv=0.12 * s, gl=0.35, sh=0.35, depth=1.3)
    wr = Z()
    for (u, v, ru, rv) in segs[1:]:
        x, y = P((u - ru * 0.9) * s, v * s)
        wr = union(wr, rot(arc(x, y, ru * 0.25 * s, rv * 0.85 * s, 290, 430, mw(0.010, 0.004)), ang, x, y))
    cv.over(darken(col, 0.4), wr * body * 0.6)
    s0, s1 = P(0.48 * s, 0.04 * s), P(0.60 * s, 0.07 * s)
    S(cv, line([s0, s1], 0.11 * s), lighten(col, 0.12), bv=0.03 * s, gl=0.4, sh=0.2)
    cv.over('#3a1a0a', ell(s1[0], s1[1], 0.030 * s))
    ex, ey = P(0.44 * s, -0.07 * s)
    cv.over('#1a0a04', ell(ex, ey, 0.018 * s))
    return body


def goat_m(x, base, s, d=1):
    """Filled outline of a young wild goat (bucardo) standing, facing d."""
    f = lambda u, v: (x + d * u * s, base + v * s)
    out = [(-0.34, -0.60), (-0.12, -0.68), (0.12, -0.68), (0.22, -0.72), (0.27, -0.80), (0.33, -0.83), (0.42, -0.78), (0.47, -0.70),
           (0.44, -0.66), (0.38, -0.66), (0.36, -0.58), (0.33, -0.56), (0.30, -0.50), (0.24, -0.40), (0.22, 0.0), (0.16, 0.0),
           (0.14, -0.36), (0.08, -0.38), (-0.18, -0.38), (-0.22, 0.0), (-0.28, 0.0), (-0.31, -0.40), (-0.37, -0.46), (-0.39, -0.56)]
    body = poly([f(*p) for p in out])
    legs2 = lines([(f(0.10, -0.38), f(0.11, 0.0)), (f(-0.12, -0.38), f(-0.14, 0.0))], 0.05 * s)
    horn = union(line([f(*p) for p in bez((0.29, -0.82), (0.30, -1.20), (-0.10, -1.02), 14)], 0.065 * s),
                 line([f(*p) for p in bez((0.31, -0.82), (0.36, -1.12), (0.02, -1.06), 14)], 0.04 * s))
    return body, legs2, horn, f


def goat_lines(cx, base, s, d=1):
    """The goat as strokes for a continuous line drawing."""
    f = lambda u, v: (cx + d * u * s, base + v * s)
    out = [(-0.38, -0.58), (-0.32, -0.62), (-0.10, -0.66), (0.14, -0.66), (0.22, -0.74), (0.28, -0.86), (0.34, -0.88), (0.42, -0.80),
           (0.44, -0.74), (0.36, -0.72), (0.30, -0.66), (0.27, -0.52), (0.22, -0.42), (0.21, 0.0), (0.16, 0.0), (0.14, -0.38),
           (0.08, -0.40), (-0.18, -0.40), (-0.22, 0.0), (-0.27, 0.0), (-0.30, -0.42), (-0.36, -0.48), (-0.38, -0.58)]
    strokes = [[f(*p) for p in out], [f(*p) for p in bez((0.29, -0.87), (0.32, -1.24), (-0.08, -1.04), 14)],
               [f(*p) for p in bez((0.31, -0.88), (0.36, -1.16), (0.06, -1.10), 14)],
               [f(0.10, -0.40), f(0.11, 0.0)], [f(-0.12, -0.40), f(-0.14, 0.0)]]
    return strokes


def frog_lines(cx, base, s, d=1):
    f = lambda u, v: (cx + d * u * s, base + v * s)
    body = [f(-0.30, 0.0), f(-0.34, -0.12), f(-0.22, -0.26), f(0.02, -0.34), f(0.18, -0.36), f(0.26, -0.30), f(0.32, -0.22),
            f(0.30, -0.14), f(0.20, -0.10), f(0.14, 0.0), f(-0.30, 0.0)]
    eye = [f(0.14, -0.36), f(0.17, -0.44), f(0.23, -0.42), f(0.24, -0.33)]
    hind = [f(-0.26, -0.10), f(-0.06, -0.14), f(-0.04, -0.04), f(-0.24, 0.0)]
    front = [f(0.18, -0.12), f(0.24, 0.0), f(0.30, 0.0)]
    return [body, eye, hind, front]


def seahorse_pts(cx, cy, s, d=1):
    """Centre line of a hippocampus: a curled body (tail curled up) with a head bent forward."""
    f = lambda u, v: (cx + d * u * s, cy + v * s)
    pts = [(-0.30, 0.08), (-0.25, -0.05), (-0.13, -0.14), (0.02, -0.17), (0.16, -0.13), (0.25, -0.04), (0.29, 0.06), (0.30, 0.14)]
    return [f(*p) for p in pts]


def hand_m(x, y, s, ang=0.0):
    """A gloved hand seen from the side, fingers pointing along ang (deg CCW), (x, y) = the wrist."""
    P = rotf(x, y, ang)
    palm = polys([[P(0, -0.09 * s), P(0.30 * s, -0.11 * s), P(0.34 * s, 0.08 * s), P(0.0, 0.09 * s)]])
    fing = Z()
    for k, v in enumerate((-0.09, -0.03, 0.03)):
        fing = union(fing, line([P(0.30 * s, v * s), P((0.52 - 0.04 * k) * s, (v - 0.02) * s)], 0.07 * s))
    thumb = line([P(0.14 * s, -0.10 * s), P(0.30 * s, -0.22 * s), P(0.40 * s, -0.20 * s)], 0.08 * s)
    wrist = polys([[P(-0.30 * s, -0.10 * s), P(0.02 * s, -0.09 * s), P(0.02 * s, 0.09 * s), P(-0.30 * s, 0.12 * s)]])
    return union(palm, fing, thumb), wrist


@scene
def hz_cosmic_ray_genomics_lab():
    cv = Canvas(90201)
    room(cv, '#20304e', '#262e40', fy=0.84, win='stars', shape='strip', wy=(0.05, 0.17), frame='#141c30', spill='#9ac0ff', spill_k=0.12)
    S(cv, ell(0.58, 0.87, 0.16, 0.04), '#4a5468', bv=0.012, gl=0.5, sh=0.3)
    cv.add('#6ab0ff', ring(0.58, 0.865, 0.12, 0.028, mw(0.01, 0.004)) * 0.9)
    cv.add('#4a8aff', poly([(0.46, 0.86), (0.70, 0.86), (0.76, 0.22), (0.40, 0.22)], soft=8) * 0.12)
    p = helix_draw(cv, 0.58, 0.24, 0.80, 0.11, turns=1.6, c1='#7ab8ff', c2='#e0f0ff', rung='#bfe0ff', snap=5)
    # the cosmic ray
    if p:
        bx, by = p
        x0, y0 = bx + 0.42, by - 0.42
        x1, y1 = bx - 0.30, by + 0.30
        beam(cv, [(x0, y0), (x1, y1)], '#ff8a2a', mw(0.016, 0.006), glow=mw(0.04, 0.016))
        glowdot(cv, bx, by, mw(0.024, 0.01), '#ffb050', g=3.5)
    sci(cv, 0.17, 0.95, 0.52, d=1, coat='#eef0ee', skin=SKINS[2], hair=HAIRS[2], arm=(75, 40), arm2=5, legs='#2a3042')
    return fin(cv, 'steel')


@scene
def hz_swarm_networking_lab():
    cv = Canvas(90202)
    cv.fill(vgrad('#030a20', '#0a1a40'))
    starfield(cv, 60, 0.7, big=1)
    hull_curve(cv, 1.25, 1.30, 0.62, col='#c0c8d0')
    rng = np.random.default_rng(42)
    pts = []
    while len(pts) < 15:
        x, y = 0.12 + 0.76 * rng.random(), 0.12 + 0.70 * rng.random()
        if all(math.hypot(x - a, y - b) > 0.14 for a, b in pts):
            pts.append((x, y))
    segs = []
    for i, (x, y) in enumerate(pts):
        ds = sorted(range(len(pts)), key=lambda j: math.hypot(pts[j][0] - x, pts[j][1] - y))
        for j in ds[1:4]:
            if j > i or i not in sorted(range(len(pts)), key=lambda q: math.hypot(pts[q][0] - pts[j][0], pts[q][1] - pts[j][1]))[1:4]:
                segs.append(((x, y), pts[j]))
    m = lines(segs, mw(0.009, 0.003), soft=1.0)
    cv.glow(m, '#3aff7a', mw(0.016, 0.008), 0.6)
    cv.add('#9affb0', m * 0.9)
    for i, (x, y) in enumerate(pts):
        s = 0.030 + 0.012 * (i % 3)
        a = (i * 37) % 90
        S(cv, rot(rect(x - 0.06 * s / 0.03 * 0.5, y - 0.006, x + 0.06 * s / 0.03 * 0.5, y + 0.006), a, x, y), '#2a4aa0', bv=0.002, gl=0.5,
          sh=0.1, ol=0.4)
        S(cv, rot(rect(x - s * 0.5, y - s * 0.5, x + s * 0.5, y + s * 0.5), a, x, y), ['#eef2f4', '#e0b040', '#eef2f4'][i % 3], bv=0.008,
          gl=0.6, sh=0.2)
        glowdot(cv, x + s * 0.3, y - s * 0.3, mw(0.006, 0.0025), '#7aff9a', g=2)
    return fin(cv, 'steel')


def circuit_in(cv, m, cx, cy, s, rng, col='#e0e4ec', glowc='#a87aff', n=26):
    segs, nodes = [], []
    for i in range(n):
        x, y = cx + (rng.random() - 0.5) * s, cy + (rng.random() - 0.5) * s
        L1, L2 = (rng.random() - 0.5) * s * 0.5, (rng.random() - 0.5) * s * 0.5
        if rng.random() < 0.5:
            pts = [(x, y), (x + L1, y), (x + L1 + abs(L2) * 0.5 * np.sign(L1), y + L2)]
        else:
            pts = [(x, y), (x, y + L1), (x + L2, y + L1 + abs(L2) * 0.5 * np.sign(L1))]
        segs.append(pts)
        nodes += [pts[0], pts[-1]]
    lm = lines(segs, mw(0.010, 0.0035), soft=1.0) * m
    nm = ells([(x, y, mw(0.012, 0.005), mw(0.012, 0.005)) for (x, y) in nodes], soft=1.0) * m
    cv.glow(lm, glowc, mw(0.012, 0.006), 0.5)
    cv.add(col, lm * 0.85)
    cv.add(col, nm)


@nw
def hz_machine_consciousness_institute():
    cv = Canvas(90203)
    if ICON:
        cv.fill(rgrad(0.55, 0.45, 0.85, '#2a1a4a', '#06040e'))
        hm = head_profile_m(0.56, 0.52, 0.80, d=1)
        cv.over('#1a1030', hm * 0.9)
        cv.add('#6a4ab0', blur(hm, 0.03) * 0.25)
        circuit_in(cv, hm, 0.54, 0.48, 0.60, np.random.default_rng(9))
        cv.add('#d8d0f0', edge(hm, mw(0.008, 0.003)) * 0.9)
        cv.glow(edge(hm, mw(0.008, 0.003)), '#a87aff', 0.02, 0.6)
        cv.glow(ell(0.52, 0.44, 0.10), '#a87aff', 0.08, 0.9)
        sunstar(cv, 0.52, 0.44, mw(0.03, 0.012), col='#ffffff', glow='#c8a0ff', spikes=4, slen=mw(0.13, 0.06), sw=mw(0.014, 0.005),
                halo=3.5)
        cv.add('#e8d8ff', star(0.52, 0.44, 0.09, n=4, inner=0.22) * 0.85)
        return fin(cv, 'silver', 'silver')
    # splash: the circular hall of examiners around the black pillar
    cv.fill(vgrad('#2a2240', '#140e22', 0.0, 0.7))
    # curved wall with soft light panels
    for x in np.arange(XMIN, XMAX + 0.1, 0.16):
        cv.add('#e8e0ff', rect(x - 0.03, 0.12, x + 0.03, 0.52, soft=8) * 0.08)
    # tall window with the Earth
    S(cv, rrect(0.30, 0.02, 0.70, 0.58, 0.02), '#5a5070', bv=0.01, gl=0.4)
    wm = rect(0.32, 0.04, 0.68, 0.56)
    inside(cv, wm, lambda c: (c.fill(vgrad('#01020a', '#06102a')), starfield(c, 200, 0.9, big=1)))
    inside(cv, wm, lambda c: globe(c, 0.56, 0.62, 0.30, '#2a6ac8', land='#4f8a4a', atmo='#9ad0ff', light=(-0.5, -0.8), scale=4.0))
    cv.over('#5a5070', lines([((0.5, 0.04), (0.5, 0.56))], 0.008) * wm)
    # the floor
    fl = band(0.58, 1.05)
    cv.over(vgrad('#3a3050', '#120c1e', 0.58, 1.0), fl)
    cv.add('#c8a0ff', ring(0.5, 0.80, 0.70, 0.16, 0.006) * 0.4)
    # the black pillar
    S(cv, rect(0.44, 0.28, 0.56, 0.82), vgrad('#16141c', '#06060a', 0.28, 0.82), bv=0.01, gl=0.5, sh=0.4)
    cv.add('#b890ff', line([(0.442, 0.30), (0.442, 0.80)], 0.004) * 0.6)
    cv.glow(rect(0.44, 0.28, 0.56, 0.82), '#8a5aff', 0.03, 0.25)
    S(cv, ell(0.50, 0.82, 0.10, 0.025), '#2a2434', bv=0.006, sh=0.2)
    # the ring of desks
    rng = np.random.default_rng(3)
    for k in range(10):
        a = math.radians(k * 36 + 18)
        x, y = 0.5 + 0.62 * math.cos(a), 0.80 + 0.15 * math.sin(a)
        far = math.sin(a) < 0
        s = 0.20 + 0.12 * (math.sin(a) + 1) / 2
        if far:
            sci(cv, x, y - 0.01, s * 0.9, d=1 if x < 0.5 else -1, coat=['#5a4a7a', '#3a4a6a', '#6a5a5a'][k % 3], skin=SKINS[k % 6],
                hair=HAIRS[k % 6], arm=70, arm2=60, legs='#1e1a26', sh=0.15)
        S(cv, rect(x - s * 0.35, y - s * 0.30, x + s * 0.35, y - s * 0.22), '#d8d4e4', bv=0.004, gl=0.4, sh=0.3)
        S(cv, rect(x - s * 0.30, y - s * 0.22, x + s * 0.30, y + s * 0.05), '#4a4060', bv=0.004, sh=0.2)
        sx0, sy0 = x - s * 0.16, y - s * 0.62
        S(cv, rect(sx0, sy0, sx0 + s * 0.32, sy0 + s * 0.30), '#1a1626', bv=0.004, sh=0.2)
        segs = []
        for j in range(5):
            px = sx0 + s * 0.04
            py = sy0 + s * 0.15
            qx = sx0 + s * 0.28
            qy = sy0 + s * (0.04 + 0.055 * j)
            segs.append(((px, py), ((px + qx) / 2, py), ((px + qx) / 2, qy), (qx, qy)))
        cv.add('#c8a0ff', lines(segs, 0.0025) * 0.9)
        if not far:
            sci(cv, x, y + s * 0.40, s * 1.1, d=1 if x > 0.5 else -1, coat=['#6a5a8a', '#4a5a7a', '#7a6a6a'][k % 3], skin=SKINS[(k + 2) % 6],
                hair=HAIRS[(k + 1) % 6], arm=80, arm2=70, back=True, legs='#1e1a26', sh=0.2)
    return fin(cv, 'silver', 'silver')


@scene
def hz_extremophile_research_station():
    cv = Canvas(90204)
    cv.fill(vgrad('#010308', '#060c1c'))
    starfield(cv, 50, 0.6, big=1)
    globe(cv, 0.10, 1.40, 0.72, '#1f5fb0', land='#4f8a4a', atmo='#7fc0ff', light=(0.4, -0.85))
    # station hull with its exposure rack
    S(cv, poly([(0.62, -0.05), (1.05, -0.05), (1.05, 0.46), (0.86, 0.40)]), '#9aa2ac', bv=0.02, gl=0.5)
    cv.mul(lines([((0.70, -0.05), (0.90, 0.42)), ((0.80, -0.05), (0.96, 0.44))], mw(0.006, 0.002)), 0.25)
    S(cv, line([(0.86, 0.36), (0.66, 0.54)], mw(0.03, 0.012)), '#c8ccd2', bv=0.008, gl=0.6)
    # the open sample tray
    tray = poly([(0.10, 0.62), (0.62, 0.50), (0.84, 0.66), (0.30, 0.82)])
    S(cv, tray, '#b8bec6', bv=0.012, gl=0.5, sh=0.4)
    inner = poly([(0.15, 0.625), (0.61, 0.52), (0.78, 0.655), (0.31, 0.79)])
    cv.over('#4a4e56', inner)
    grid = Z()
    for t in (0.33, 0.66):
        grid = union(grid, line([(0.15 + (0.61 - 0.15) * t, 0.625 + (0.52 - 0.625) * t), (0.31 + (0.78 - 0.31) * t, 0.79 + (0.655 - 0.79) * t)],
                                mw(0.012, 0.004)))
    grid = union(grid, line([(0.23, 0.71), (0.70, 0.59)], mw(0.012, 0.004)))
    cv.over('#a8aeb6', grid * inner)
    for (x, y, c) in ((0.27, 0.66, '#3a7a3a'), (0.42, 0.62, '#c8b070'), (0.56, 0.58, '#6a8a4a'), (0.40, 0.74, '#8a6a4a'), (0.58, 0.70, '#4a6a7a')):
        cv.over(c, ell(x, y, 0.035, 0.018) * inner * 0.9)
    # the water bear clinging to the tray's edge
    tardigrade(cv, 0.42, 0.40, 0.56, ang=-14, col='#d89a40')
    return fin(cv, 'steel')


@scene
def hz_cool_flame_lab():
    cv = Canvas(90205)
    room(cv, '#4a525e', '#30363e', fy=0.86, win='stars', shape='port', wy=(0.04, 0.15), frame='#2a3038', spill='#9ab8ff', spill_k=0.08)
    cx, cy = 0.46, 0.50
    S(cv, rect(cx - 0.10, cy + 0.30, cx + 0.10, 0.88), '#3a4048', bv=0.01, gl=0.4)
    S(cv, ell(cx, cy, 0.37), '#8a929c', bv=0.04, gl=0.6, sh=0.45)
    bolts = ells([(cx + 0.33 * math.cos(math.radians(a)), cy + 0.33 * math.sin(math.radians(a)), mw(0.014, 0.006), mw(0.014, 0.006)) for a in range(0, 360, 30)])
    D(cv, bolts, '#c8ccd2', bv=0.004, gl=0.7)
    S(cv, ell(cx, cy, 0.27), '#5a626c', bv=0.02, gl=0.5, sh=0, depth=-1)
    pm = ell(cx, cy, 0.24)

    def inner(c):
        c.fill(rgrad(cx, cy, 0.24, '#06081a', '#010104'))
        c.glow(ring(cx, cy, 0.12, 0.12, 0.02), '#2a6aff', 0.05, 0.9)
        c.add('#4a8aff', ring(cx, cy, 0.12, 0.12, mw(0.03, 0.012)) * 0.75)
        c.add('#9ad0ff', ring(cx, cy, 0.12, 0.12, mw(0.010, 0.004)) * 0.8)
        c.add('#1a3aaa', ell(cx, cy, 0.12) * 0.25)
        glowdot(c, cx, cy, mw(0.018, 0.008), '#e8f0ff', g=2.5)
    inside(cv, pm, inner)
    glass_front(cv, cx, cy, 0.24, rim='#cfe0ff', k=0.7)
    sci(cv, 0.86, 0.98, 0.50, d=-1, coat='#e8ecee', skin=SKINS[1], hair=HAIRS[1], arm=(70, 30), arm2=10, legs='#2a3040', lean=0.2)
    return fin(cv, 'steel')


@nw
def hz_lazarus_institute():
    cv = Canvas(90206)
    if ICON:
        cv.fill(rgrad(0.5, 0.5, 0.8, '#123a22', '#020804'))
        cx, cy, r = 0.53, 0.52, 0.36
        glass_back(cv, cx, cy, r, tint='#8ae0a0', a=0.10)
        S(cv, ell(cx, cy + 0.30, 0.22, 0.05) * ell(cx, cy, r), '#2a6a2a', bv=0.01, gl=0.3, sh=0)
        for (x, a) in ((0.40, 20), (0.66, -25), (0.54, 0)):
            cv.over('#3a9a3a', rot(ell(x, cy + 0.24, 0.02, 0.07), a, x, cy + 0.30) * ell(cx, cy, r))
        strokes = goat_lines(0.60, 0.74, 0.40, d=-1) + frog_lines(0.36, 0.76, 0.22, d=1)
        m = lines(strokes, mw(0.018, 0.006), soft=1.0)
        cv.glow(m, '#ffc840', mw(0.02, 0.01), 0.8)
        cv.add('#ffe8a0', m)
        glass_front(cv, cx, cy, r, rim='#d8ffe0')
        S(cv, ell(cx, cy + r + 0.02, 0.20, 0.04), '#c8a040', bv=0.012, gl=0.7, sh=0.4)
        return fin(cv, 'silver', 'silver')
    # splash: the garden module, a young bucardo on real grass for the first time
    cv.fill(vgrad('#fbfcf2', '#cfe6c8', 0.0, 0.5))
    cv.add('#ffffff', band(0.03, 0.06) * 0.9)
    cv.glow(band(0.03, 0.06), '#fff8d8', 0.04, 0.6)
    # terraces rising up and over to both sides
    for k in range(6, -1, -1):
        yb = 0.62 - k * 0.07
        prof = yb - 0.55 * np.clip(((XN - 0.5) / 0.95) ** 2, 0, 2) * (1 + k * 0.25)
        m = np.clip((YN - prof) * U / 1.5, 0, 1)
        g = mix('#4a8a3a', '#a8cc98', k / 7.0)
        cv.over(np.clip(full3(g) * (0.85 + 0.3 * noise(cv.rng, 20, 2))[..., None], 0, 1), m)
        top = np.clip(1 - (YN - prof) / 0.05, 0, 1) * m
        shr = np.clip((noise(cv.rng, 70, 2) - 0.55) * 5, 0, 1)
        cv.over(darken(g, 0.35), shr * top * 0.8)
        fl = np.clip((noise(cv.rng, 90, 1) - 0.78) * 8, 0, 1)
        cv.over(['#f0d040', '#f2f2f0', '#e87a8a'][k % 3], fl * top * 0.9)
        wh = 0.014 + 0.004 * (6 - k)
        wall = m * np.clip((prof + wh - YN) * U / 1.5, 0, 1)
        cv.over(mix('#e8dcc0', '#c8b890', k / 7.0), wall)
        cv.over('#8a7a5a', np.clip(1 - np.abs(YN - prof - wh) * U / 1.5, 0, 1) * m * 0.7)
        cv.add('#ffffff', np.clip(1 - np.abs(YN - prof) * U / 1.2, 0, 1) * 0.35)
    # near grass
    gm = np.clip((YN - (0.70 - 0.05 * ((XN - 0.5) / 0.9) ** 2)) * U / 1.5, 0, 1)
    cv.over(np.clip(vgrad('#6ab04a', '#2a6a22', 0.7, 1.0) * (0.85 + 0.3 * noise(cv.rng, 60, 2))[..., None], 0, 1), gm)
    # walkway with keepers on the left
    S(cv, rect(XMIN - 0.1, 0.50, 0.24, 0.53), '#d8d0c0', bv=0.006, gl=0.4)
    cv.over('#6a6a6a', lines([((XMIN - 0.1, 0.44), (0.24, 0.44))] + [((x, 0.44), (x, 0.50)) for x in np.arange(XMIN, 0.24, 0.05)], 0.003))
    for (x, c, sk) in ((-0.12, '#3a6a5a', 0), (0.0, '#e8e4d8', 1), (0.12, '#8a5a3a', 2)):
        sci(cv, x, 0.50, 0.18, d=1, coat=c, skin=SKINS[sk], hair=HAIRS[sk], arm=40 if x == 0.0 else 0, legs='#2a2a30', sh=0.1)
    cv.over('#8a8a8a', lines([((XMIN - 0.1, 0.465), (0.24, 0.465))], 0.003))
    # glass tanks of frogs and plants on the right
    for i, x in enumerate((0.84, 1.00, 1.16)):
        tm = rect(x - 0.07, 0.42, x + 0.07, 0.62)
        S(cv, rect(x - 0.075, 0.62, x + 0.075, 0.66), '#5a5a58', bv=0.004)
        cv.over('#8ad0b8', tm * 0.35)
        cv.over('#3a8a3a', ells([(x - 0.03 + 0.02 * j, 0.58, 0.01, 0.04) for j in range(4)]) * tm * 0.8)
        S(cv, ell(x + 0.01 - 0.02 * i, 0.60, 0.022, 0.014), '#6ab040', bv=0.006, gl=0.5, sh=0.1)
        cv.add('#ffffff', edge(tm, 0.003) * 0.6)
        cv.add('#ffffff', rect(x - 0.06, 0.43, x - 0.045, 0.61) * 0.25)
    # the goat stepping onto the grass
    body, legs2, horn, f = goat_m(0.50, 0.90, 0.46, d=-1)
    S(cv, legs2, '#6a5040', bv=0.006, gl=0.2, sh=0.2)
    S(cv, body, vgrad('#a88a68', '#6a5038', 0.5, 0.9), bv=0.03, gl=0.3, sh=0.45)
    S(cv, horn, '#4a3a2a', bv=0.01, gl=0.5, sh=0.1)
    ex, ey = f(0.36, -0.75)
    cv.over('#1a120a', ell(ex, ey, 0.007))
    S(cv, poly([f(0.40, -0.66), f(0.44, -0.66), f(0.41, -0.58)]), '#5a4030', bv=0.004, sh=0.1)
    cv.over('#e8dcc8', ell(*f(0.0, -0.45), 0.08, 0.03) * body * 0.4)
    cv.add('#c8a040', blur(rect(0.25, 0.86, 0.75, 0.94), 0.02) * 0.15)
    return fin(cv, 'silver', 'silver')


@scene
def hz_neural_interface_lab():
    cv = Canvas(90207)
    room(cv, '#dde6ec', '#9aa8b4', fy=0.84, win='earth', shape='strip', wy=(0.04, 0.16), frame='#8a98a6', spill='#ffffff', spill_k=0.05)
    # pedestal and the brain
    S(cv, rect(0.24, 0.70, 0.46, 0.86), '#c8d0d8', bv=0.012, gl=0.5)
    cv.add('#8ac8ff', poly([(0.24, 0.70), (0.46, 0.70), (0.52, 0.28), (0.18, 0.28)], soft=6) * 0.12)
    brain_paint(cv, 0.36, 0.50, 0.40, col='#f4b8c4', fold='#c06a80', d=1)
    # the electrode array on top
    ax, ay = 0.40, 0.33
    S(cv, rot(rect(ax - 0.05, ay - 0.035, ax + 0.05, ay + 0.035), -8, ax, ay), '#c8ccd4', bv=0.008, gl=0.7, sh=0.3)
    cv.over('#4a5260', rot(ells([(ax - 0.035 + i * 0.023, ay - 0.02 + j * 0.02, 0.006, 0.006) for i in range(4) for j in range(3)]), -8, ax, ay))
    # threads of light to the screen
    for k in range(3):
        pts = bez((ax + 0.04, ay - 0.01 + k * 0.012), (0.60, 0.16 + k * 0.05), (0.72, 0.36 + k * 0.04), 20)
        beam(cv, pts, '#4ab0ff', mw(0.008, 0.003), glow=mw(0.016, 0.007), a=0.85)
    monitor(cv, 0.66, 0.26, 0.92, 0.50, scr='#4ab0ff', kind='wave', stand=False)
    sci(cv, 0.78, 1.00, 0.44, d=-1, coat='#f2f4f6', skin=SKINS[5], hair=HAIRS[0], arm=(60, 20), arm2=5, legs='#3a4a6a')
    return fin(cv, 'steel')


@scene
def hz_materials_exposure_lab():
    cv = Canvas(90208)
    cv.fill(vgrad('#01030a', '#06112a'))
    starfield(cv, 50, 0.6, big=1)
    globe(cv, 0.5, 1.55, 0.95, '#1f5fb0', land='#4f8a4a', atmo='#8fd0ff', light=(-0.3, -0.95), scale=3)
    # the twelve-sided cylinder covered in trays
    ang = 18
    cx, cy, L, Rr = 0.50, 0.44, 0.74, 0.17
    P = rotf(cx, cy, ang)
    body = polys([[P(-L / 2, -Rr), P(L / 2, -Rr), P(L / 2, Rr), P(-L / 2, Rr)]])
    cv.mul(blur(shift(body, 0.02, 0.03), 0.02), 0.4)
    facets = 6
    for k in range(facets):
        v0 = -Rr * math.cos(math.pi * k / facets)
        v1 = -Rr * math.cos(math.pi * (k + 1) / facets)
        fm = polys([[P(-L / 2, v0), P(L / 2, v0), P(L / 2, v1), P(-L / 2, v1)]])
        lit = 0.55 + 0.45 * math.sin(math.pi * (k + 0.5) / facets + 0.5)
        cv.over(np.clip(C('#8a929c') * lit * 1.2, 0, 1), fm)
        # trays on the facet
        nt = 7
        for j in range(nt):
            u0 = -L / 2 + L * (j + 0.08) / nt
            u1 = -L / 2 + L * (j + 0.92) / nt
            va, vb = v0 + (v1 - v0) * 0.12, v0 + (v1 - v0) * 0.88
            tm = polys([[P(u0, va), P(u1, va), P(u1, vb), P(u0, vb)]])
            tc = ['#c8903a', '#d8dce0', '#3a6ac8', '#a8783a', '#e8e0c8', '#6a7a8a'][(j * 3 + k * 5) % 6]
            cv.over(np.clip(C(tc) * lit * 1.15, 0, 1), tm * 0.95)
    cv.over('#1a1e24', edge(body, mw(0.008, 0.003)) * 0.9)
    for u in (-L / 2, L / 2):
        x, y = P(u, 0)
        S(cv, rot(ell(x, y, Rr * 0.30, Rr * 1.0), ang, x, y), '#b8c0c8', bv=0.01, gl=0.5, sh=0)
    gx, gy = P(0.05, -Rr - 0.02)
    S(cv, ell(gx, gy, 0.025), '#e8e8e8', bv=0.008, gl=0.6, sh=0.2)
    return fin(cv, 'steel')


@scene
def hz_memory_prosthesis_lab():
    cv = Canvas(90209)
    room(cv, '#1e4a4c', '#1a2c2e', fy=0.86, win='land', shape='tall', wy=(0.04, 0.30), frame='#123234', spill='#bff0e8', spill_k=0.10)
    cv.mul(band(0.0, 1.0), 0.25)
    # the hologram of the hippocampus
    pts = seahorse_pts(0.50, 0.58, 0.70, d=1)
    tube = Z()
    from icons_r4_qa import cr
    P2 = cr(pts, 8, False)
    for i, (x, y) in enumerate(P2):
        t = i / float(len(P2) - 1)
        tube = union(tube, ell(x, y, 0.068 * (1.0 - 0.72 * t) + 0.010))
    hx_, hy_ = P2[0]
    tube = union(tube, ells([(hx_ - 0.05, hy_ + 0.03, 0.025, 0.025), (hx_ - 0.01, hy_ + 0.06, 0.025, 0.025), (hx_ + 0.035, hy_ + 0.06, 0.022, 0.022)]))
    cv.add('#2ad8c0', tube * 0.20)
    e = edge(tube, mw(0.010, 0.004))
    cv.glow(e, '#3affe0', mw(0.02, 0.01), 0.9)
    cv.add('#c8fff4', e)
    ridges = lines([((x - 0.03, y), (x + 0.03, y + 0.01)) for (x, y) in P2[4::6]], mw(0.006, 0.002))
    cv.add('#7affe8', ridges * tube * 0.6)
    # the chip and its two fine wires
    chx, chy = 0.80, 0.78
    pins = lines([((chx - 0.07, chy + k * 0.025), (chx + 0.07, chy + k * 0.025)) for k in (-1, 0, 1)] +
                 [((chx + k * 0.025, chy - 0.07), (chx + k * 0.025, chy + 0.07)) for k in (-1, 0, 1)], mw(0.010, 0.004))
    S(cv, pins, '#d8b048', bv=0.002, gl=0.6, sh=0.2)
    S(cv, rect(chx - 0.05, chy - 0.05, chx + 0.05, chy + 0.05), '#2a2e34', bv=0.01, gl=0.6, sh=0.3)
    cv.add('#ffd860', ring(chx, chy, 0.025, 0.025, mw(0.008, 0.003)) * 0.8)
    for k in (-1, 1):
        beam(cv, bez((chx - 0.05, chy + k * 0.02), (0.66 + k * 0.03, chy + 0.02), (0.70 + k * 0.012, 0.67), 16), '#ffd040', mw(0.008, 0.003),
             glow=mw(0.014, 0.006))
    sci(cv, 0.14, 0.98, 0.50, d=1, coat='#eef4f2', skin=SKINS[4], hair=HAIRS[4], arm=(95, 60), arm2=5, legs='#203a3a')
    return fin(cv, 'steel')


@scene
def hz_closed_ecology_lab():
    cv = Canvas(90210)
    room(cv, '#e6dabc', '#8a6440', fy=0.80, win='stars', shape='strip', wy=(0.05, 0.17), frame='#7a6a4a', spill='#fff2d0', spill_k=0.10)
    bench(cv, 0.04, 0.96, 0.80, h=0.14, d=0.06, col='#d8d0c0', front='#7a6a5a')
    cx, base, r = 0.46, 0.78, 0.36
    dm = ell(cx, base, r, r * 1.05) * band(-1, base)
    cv.over('#cfeaff', dm * 0.18)
    # wheat on the left half, a tank of algae on the right
    soil = rect(cx - r + 0.02, base - 0.06, cx + r - 0.02, base) * dm
    S(cv, soil, '#6a4a2a', bv=0.008, gl=0.2, sh=0)
    stalks = []
    rng = np.random.default_rng(4)
    for i in range(12):
        x = cx - r * 0.82 + i * 0.024
        h = 0.18 + 0.05 * rng.random()
        stalks.append(((x, base - 0.05), (x + 0.01, base - 0.05 - h)))
    S(cv, lines(stalks, mw(0.010, 0.004)) * dm, '#c8a83a', bv=0, sh=0, ol=0.4)
    S(cv, ells([(b[0], b[1] + 0.03, mw(0.012, 0.006), 0.035) for (a, b) in stalks]) * dm, '#f0c84a', bv=0.006, gl=0.5, sh=0)
    tk = rect(cx + 0.06, base - 0.26, cx + 0.24, base - 0.05)
    S(cv, tk, vgrad('#7ae04a', '#2a8a2a', base - 0.26, base), bv=0.012, gl=0.6, sh=0.2)
    cv.add('#e8ffd0', ells([(cx + 0.10 + 0.04 * (k % 3), base - 0.08 - 0.05 * k, 0.008, 0.008) for k in range(4)]) * 0.8)
    # circling air
    for (a0, a1) in ((200, 320), (20, 140)):
        cv.add('#ffffff', arc(cx, base - 0.20, 0.17, 0.08, a0, a1, mw(0.012, 0.004)) * 0.85)
    tipL = (cx + 0.17 * math.cos(math.radians(320)), base - 0.20 + 0.08 * math.sin(math.radians(320)))
    tipR = (cx + 0.17 * math.cos(math.radians(140)), base - 0.20 + 0.08 * math.sin(math.radians(140)))
    cv.add('#ffffff', arrow_m(tipL[0] - 0.03, tipL[1] - 0.02, tipL[0] + 0.02, tipL[1] + 0.02, mw(0.012, 0.004), hl=0.04, hw=0.03) * 0.9)
    cv.add('#ffffff', arrow_m(tipR[0] + 0.03, tipR[1] + 0.02, tipR[0] - 0.02, tipR[1] - 0.02, mw(0.012, 0.004), hl=0.04, hw=0.03) * 0.9)
    # the glass
    cv.add('#e8f6ff', np.clip(dm - ell(cx, base + 0.01, r - 0.02, r * 1.03) , 0, 1) * 0.6)
    cv.add('#ffffff', rot(ell(cx - r * 0.45, base - r * 0.70, r * 0.20, r * 0.07, soft=3), 40, cx - r * 0.45, base - r * 0.70) * 0.6)
    cv.over('#2a3a3a', edge(dm, mw(0.006, 0.002)) * 0.5)
    S(cv, rect(cx - r - 0.02, base - 0.012, cx + r + 0.02, base + 0.02), '#9aa0a8', bv=0.006, gl=0.6, sh=0.2)
    sci(cv, 0.88, 0.98, 0.46, d=-1, coat='#f2efe6', skin=SKINS[3], hair=HAIRS[1], arm=(80, 40), arm2=5, legs='#4a3a2a')
    return fin(cv, 'steel')


def faceted_crystal(cv, cx, cy, h, w, col='#bfe8ff', ang=0.0):
    """A clear faceted crystal: hexagonal prism with pointed ends, seen from the side."""
    P = rotf(cx, cy, ang)
    out = [P(0, -h / 2), P(w / 2, -h / 2 + w * 0.5), P(w / 2, h / 2 - w * 0.5), P(0, h / 2), P(-w / 2, h / 2 - w * 0.5), P(-w / 2, -h / 2 + w * 0.5)]
    m = poly(out)
    cv.glow(m, col, 0.04, 0.4)
    cv.over(col, m * 0.55)
    left = poly([P(0, -h / 2), P(-w / 2, -h / 2 + w * 0.5), P(-w / 2, h / 2 - w * 0.5), P(0, h / 2), P(-w * 0.12, h / 2 - w * 0.5), P(-w * 0.12, -h / 2 + w * 0.5)])
    cv.add('#ffffff', left * 0.35)
    fl = lines([(P(-w * 0.12, -h / 2 + w * 0.5), P(-w * 0.12, h / 2 - w * 0.5)), (P(-w / 2, -h / 2 + w * 0.5), P(w / 2, -h / 2 + w * 0.5)),
                (P(-w / 2, h / 2 - w * 0.5), P(w / 2, h / 2 - w * 0.5))], mw(0.007, 0.0025))
    cv.add('#ffffff', fl * 0.6)
    cv.over('#0a1a2a', edge(m, mw(0.006, 0.002)) * 0.6)
    return m


@scene
def hz_protein_crystal_lab():
    cv = Canvas(90211)
    room(cv, '#16223a', '#1a2030', fy=0.86, win='earth', shape='strip', wy=(0.04, 0.15), frame='#0e1626', spill='#bfe0ff', spill_k=0.10)
    # stage and lamp
    S(cv, rect(0.30, 0.80, 0.70, 0.86), '#5a6270', bv=0.008, gl=0.5)
    S(cv, rect(0.46, 0.86, 0.54, 0.98), '#3a4050', bv=0.006)
    cv.add('#cfeaff', blur(ell(0.50, 0.80, 0.18, 0.03), 0.03) * 0.6)
    # the glass cell
    x0, y0, x1, y1 = 0.30, 0.22, 0.70, 0.80
    cell = rect(x0, y0, x1, y1)
    cv.over('#2a4a6a', cell * 0.35)
    m = faceted_crystal(cv, 0.50, 0.50, 0.46, 0.22, col='#9ad8ff', ang=-12)
    gx, gy = 0.50, 0.52
    gm = K.gear(gx, gy, 0.05, 8, hole=0.4)
    cv.over('#1a4a7a', gm * 0.8)
    cv.add('#ffffff', edge(cell, mw(0.008, 0.003)) * 0.6)
    cv.add('#ffffff', rect(x0 + 0.02, y0 + 0.02, x0 + 0.05, y1 - 0.02) * 0.18)
    cv.over('#0a1020', rect(x0 - 0.01, y0 - 0.03, x1 + 0.01, y0) * 0.9)
    D(cv, rect(x0 - 0.01, y0 - 0.03, x1 + 0.01, y0), '#8a94a2', bv=0.006, gl=0.6)
    sci(cv, 0.12, 0.98, 0.46, d=1, coat='#e8eef4', skin=SKINS[0], hair=HAIRS[5], arm=(80, 50), arm2=5, legs='#1a2a3a', lean=0.15)
    sci(cv, 0.89, 1.00, 0.40, d=-1, coat='#3a5a8a', skin=SKINS[3], hair=HAIRS[1], arm=20, legs='#1a2030')
    return fin(cv, 'steel')


def box3(cv, x0, y0, w, h, d, col, gloss=0.4, sh=0.35, alpha=1.0):
    """Box seen from the front-right: front, top and right side. Returns (all, front, top, side)."""
    front = rect(x0, y0, x0 + w, y0 + h)
    top = poly([(x0, y0), (x0 + d, y0 - d * 0.6), (x0 + w + d, y0 - d * 0.6), (x0 + w, y0)])
    side = poly([(x0 + w, y0), (x0 + w + d, y0 - d * 0.6), (x0 + w + d, y0 + h - d * 0.6), (x0 + w, y0 + h)])
    allm = union(front, top, side)
    if alpha >= 1.0:
        S(cv, allm, col, bv=0.004, gl=0, sh=sh)
    cv.over(np.clip(C(col) * 1.0, 0, 1), front * alpha)
    cv.over(lighten(col, 0.22), top * alpha)
    cv.over(darken(col, 0.30), side * alpha)
    cv.over('#000000', edge(allm, mw(0.006, 0.002)) * 0.5 * alpha)
    return allm, front, top, side


def quad_pt(q, u, v):
    (ax, ay), (bx, by), (cx_, cy_), (dx, dy) = q
    top = (ax + (bx - ax) * u, ay + (by - ay) * u)
    bot = (dx + (cx_ - dx) * u, dy + (cy_ - dy) * u)
    return (top[0] + (bot[0] - top[0]) * v, top[1] + (bot[1] - top[1]) * v)


@scene
def hz_ultracold_atom_lab():
    cv = Canvas(90212)
    room(cv, '#1c1a26', None, fy=0.6, win='stars', shape='port', wy=(0.05, 0.17), frame='#2a2836', spill='#c0a0ff', spill_k=0.06)
    sci(cv, 0.82, 0.86, 0.50, d=-1, coat='#e8e8ee', skin=SKINS[2], hair=HAIRS[0], arm=(80, 40), arm2=10, legs='#2a2a34', lean=0.2)
    tq = ((0.04, 0.56), (0.96, 0.56), (1.06, 1.02), (-0.06, 1.02))
    tm = poly(list(tq))
    S(cv, tm, vgrad('#5a5e66', '#2a2c32', 0.56, 1.0), bv=0.01, gl=0.4, sh=0.4)
    holes = ells([(*quad_pt(tq, (i + 0.5) / 14.0, (j + 0.5) / 6.0), mw(0.005, 0.0022), mw(0.004, 0.0018)) for i in range(14) for j in range(6)])
    cv.over('#16181c', holes * 0.8)
    cx, cy = 0.50, 0.72
    mirrors = [(0.12, 0.74), (0.88, 0.74), (0.26, 0.94), (0.74, 0.62), (0.74, 0.94), (0.26, 0.62)]
    for i in range(0, 6, 2):
        a, b_ = mirrors[i], mirrors[i + 1]
        beam(cv, [(a[0], a[1] - 0.04), (b_[0], b_[1] - 0.04)], '#ff3a2a', mw(0.012, 0.004), glow=mw(0.025, 0.01))
    for (x, y) in mirrors:
        S(cv, rect(x - 0.008, y - 0.04, x + 0.008, y), '#9aa0a8', bv=0.003, sh=0.2)
        S(cv, ell(x, y - 0.045, 0.022, 0.026), '#c8ccd4', bv=0.008, gl=0.8, sh=0.2)
    # the glass vacuum cell with the glowing cloud
    S(cv, rect(cx - 0.016, cy - 0.04, cx + 0.016, cy + 0.06), '#7a8088', bv=0.004, sh=0.3)
    cell = rect(cx - 0.07, cy - 0.15, cx + 0.07, cy - 0.03)
    cv.over('#c8d8ff', cell * 0.15)
    cv.glow(ell(cx, cy - 0.09, 0.02), '#b05aff', 0.05, 1.0)
    glowdot(cv, cx, cy - 0.09, mw(0.022, 0.009), '#d8a0ff', g=3)
    cv.add('#ffffff', edge(cell, mw(0.006, 0.002)) * 0.7)
    D(cv, union(rect(cx - 0.085, cy - 0.17, cx + 0.085, cy - 0.15), rect(cx - 0.085, cy - 0.03, cx + 0.085, cy - 0.01)), '#b8bcc4', bv=0.004, gl=0.6)
    return fin(cv, 'steel')


def shield_m(cx, cy, w, h):
    return poly([(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy), (cx + w * 0.25, cy + h * 0.38), (cx, cy + h / 2),
                 (cx - w * 0.25, cy + h * 0.38), (cx - w / 2, cy)])


@scene
def hz_spaceflight_immunology_lab():
    cv = Canvas(90213)
    room(cv, '#e0eeec', '#8ab0ac', fy=0.86, win='earth', shape='port', wy=(0.04, 0.16), frame='#5a8a86', spill='#ffffff', spill_k=0.05)
    # the wall screen with the shield
    S(cv, rrect(0.06, 0.24, 0.30, 0.46, 0.012), '#2a3a3a', bv=0.008, gl=0.4, sh=0.3)
    cv.over('#0e2a2a', rect(0.08, 0.26, 0.28, 0.44))
    S(cv, shield_m(0.18, 0.35, 0.11, 0.14), '#f4f6f6', bv=0.012, gl=0.6, sh=0.1)
    D(cv, shield_m(0.18, 0.35, 0.075, 0.10), '#e83a3a', bv=0.01, gl=0.6)
    D(cv, ell(0.18, 0.335, 0.018), '#f4f6f6', bv=0.006, gl=0.4)
    # the floating drop with the white blood cell inside
    cx, cy, r = 0.50, 0.55, 0.25
    drop = ell(cx, cy, r, r * 0.94)
    cv.mul(blur(shift(drop, 0.02, 0.05), 0.03), 0.25)
    cv.over('#7ad8d0', drop * 0.35)
    cc = ell(cx + 0.01, cy + 0.02, 0.13)
    bumps = np.clip((noise(cv.rng, 40, 2) - 0.5) * 2, 0, 1)
    S(cv, cc, '#f4f2f4', bv=0.06, gl=0.4, sh=0.25, depth=1.2)
    cv.mul(bumps * cc, 0.18)
    nuc = union(ell(cx - 0.03, cy + 0.0, 0.045, 0.04), ell(cx + 0.04, cy - 0.01, 0.04, 0.035), ell(cx + 0.01, cy + 0.06, 0.04, 0.03))
    D(cv, nuc * cc, '#c8a0d0', bv=0.012, gl=0.3)
    cv.add('#ffffff', np.clip(drop - ell(cx + 0.02, cy + 0.02, r * 0.93, r * 0.88, soft=4), 0, 1) * 0.5)
    cv.add('#ffffff', rot(ell(cx - r * 0.45, cy - r * 0.5, r * 0.25, r * 0.10, soft=3), 40, cx - r * 0.45, cy - r * 0.5) * 0.8)
    cv.over('#2a5a5a', edge(drop, mw(0.006, 0.002)) * 0.5)
    # the researcher with a pipette
    sci(cv, 0.86, 1.00, 0.50, d=-1, coat='#f4f6f6', skin=SKINS[4], hair=HAIRS[2], arm=(100, 70), arm2=10, legs='#2a4a4a')
    S(cv, line([(0.80, 0.50), (0.74, 0.58)], mw(0.016, 0.006)), '#e8ecef', bv=0.004, gl=0.6, sh=0.2)
    return fin(cv, 'steel')


@scene
def hz_complex_plasma_lab():
    cv = Canvas(90214)
    room(cv, '#241c34', '#1c1828', fy=0.88, win='stars', shape='strip', wy=(0.04, 0.14), frame='#16101e', spill='#c8a0ff', spill_k=0.08)
    x0, y0, x1, y1 = 0.22, 0.24, 0.78, 0.76
    S(cv, rect(0.40, y1 + 0.04, 0.60, 0.92), '#3a3448', bv=0.008, gl=0.4)
    ch = rect(x0, y0, x1, y1)
    cv.over('#14081e', ch)
    cv.glow(ch, '#8a3aff', 0.05, 0.4)
    cv.add('#a85aff', radial(0.5, 0.5, 0.34) * ch * 0.7)
    # the hexagonal plasma crystal
    a = mw(0.05, 0.026)
    pts = []
    for j in range(-8, 9):
        for i in range(-10, 11):
            x = 0.5 + (i + 0.5 * (j % 2)) * a
            y = 0.5 + j * a * 0.866
            if ((x - 0.5) / 0.22) ** 2 + ((y - 0.5) / 0.18) ** 2 < 1:
                pts.append((x, y))
    gm = ells([(x, y, mw(0.010, 0.0045), mw(0.010, 0.0045)) for (x, y) in pts], soft=1.0)
    cv.glow(gm, '#e8d0ff', mw(0.01, 0.005), 0.6)
    cv.add('#ffffff', gm)
    # electrodes and the glass
    for (ya, yb) in ((y0 - 0.04, y0 + 0.02), (y1 - 0.02, y1 + 0.04)):
        S(cv, rect(x0 + 0.06, ya, x1 - 0.06, yb), '#b8bcc8', bv=0.01, gl=0.7, sh=0.3)
    cv.add('#ffffff', edge(ch, mw(0.008, 0.003)) * 0.6)
    cv.add('#ffffff', rect(x0 + 0.02, y0 + 0.04, x0 + 0.05, y1 - 0.04) * 0.15)
    sci(cv, 0.10, 0.98, 0.44, d=1, coat='#e8e4f0', skin=SKINS[5], hair=HAIRS[1], arm=(70, 30), legs='#241c30')
    return fin(cv, 'steel')


@scene
def hz_biomining_lab():
    cv = Canvas(90215)
    room(cv, '#7a887c', '#3e4842', fy=0.84, win='asteroid', shape='strip', wy=(0.04, 0.18), frame='#3a443e', spill='#e8ffe8', spill_k=0.06,
         seed=5)
    bench(cv, 0.02, 0.98, 0.80, h=0.12, d=0.06, col='#c8d0c8', front='#5a665e')
    # the culture chamber
    allm, fr, top, side = box3(cv, 0.18, 0.42, 0.50, 0.36, 0.10, '#bfe0d0', alpha=0.25)
    cv.add('#ffffff', edge(allm, mw(0.008, 0.003)) * 0.7)
    rk = poly([(0.22, 0.66), (0.62, 0.62), (0.70, 0.70), (0.30, 0.76)])
    S(cv, rk, '#8a8a86', bv=0.02, gl=0.3, sh=0.3)
    cv.mul(np.clip((noise(cv.rng, 30, 2) - 0.5) * 3, 0, 1) * rk, 0.3)
    film = poly([(0.23, 0.655), (0.61, 0.615), (0.68, 0.675), (0.30, 0.715)])
    cv.glow(film, '#5aff6a', 0.03, 0.8)
    cv.over('#4ae05a', film * 0.85)
    cv.add('#c8ffb0', film * np.clip((noise(cv.rng, 50, 2) - 0.5) * 3, 0, 1) * 0.6)
    rng = np.random.default_rng(15)
    for i in range(10):
        x, y = 0.28 + 0.36 * rng.random(), 0.46 + 0.16 * rng.random()
        glowdot(cv, x, y, mw(0.010, 0.004) * (0.7 + 0.6 * rng.random()), '#ffd040', g=2.5)
    D(cv, top, '#d8ece4', bv=0.004, gl=0.5)
    S(cv, rect(0.17, 0.39, 0.69, 0.42), '#9aa8a0', bv=0.004, gl=0.6, sh=0.1)
    sci(cv, 0.87, 0.98, 0.48, d=-1, coat='#eef2ee', skin=SKINS[1], hair=HAIRS[1], arm=(85, 55), arm2=10, legs='#2a3430')
    return fin(cv, 'steel')


@scene
def hz_neural_organoid_lab():
    cv = Canvas(90216)
    room(cv, '#cfe0ea', None, fy=0.56, win='land', shape='strip', wy=(0.04, 0.20), frame='#7a90a0', spill='#ffffff', spill_k=0.06)
    cv.over(vgrad('#e8eef2', '#a8b4bc', 0.52, 1.0), band(0.52, 1.05))
    cv.over('#000000', band(0.515, 0.525) * 0.3)
    cx, cy = 0.48, 0.74
    S(cv, ell(cx, cy, 0.40, 0.17), '#d8e8f0', bv=0.02, gl=0.6, sh=0.4)
    cv.over('#a8d8f0', ell(cx, cy + 0.005, 0.37, 0.15) * 0.8)
    cv.add('#ffffff', arc(cx, cy, 0.36, 0.14, 190, 260, mw(0.012, 0.004)) * 0.6)
    ox, oy, r = cx, cy - 0.10, 0.15
    S(cv, ell(ox, oy, r), vgrad('#f8d8dc', '#d89aa4', oy - r, oy + r), bv=0.08, gl=0.4, sh=0.4, depth=1.3)
    n = noise(cv.rng, 30, 2)
    folds = np.clip(1 - np.abs(np.sin(n * 22 + (XN - ox) * 30)) * 4, 0, 1)
    cv.over('#b86a78', folds * ell(ox, oy, r * 0.95) * 0.45)
    vs = []
    rng = np.random.default_rng(8)
    for k in range(6):
        a = rng.random() * 6.283
        pts = [(ox + r * 0.2 * math.cos(a), oy + r * 0.2 * math.sin(a))]
        for j in range(4):
            a += (rng.random() - 0.5) * 1.2
            pts.append((pts[-1][0] + r * 0.22 * math.cos(a), pts[-1][1] + r * 0.22 * math.sin(a)))
        vs.append(pts)
    cv.over('#d81a2a', lines(vs, mw(0.010, 0.004)) * ell(ox, oy, r * 0.97) * 0.85)
    cv.add('#ffffff', ell(ox - r * 0.4, oy - r * 0.45, r * 0.2, r * 0.12, soft=3) * 0.5)
    # gloved hand with a pipette
    hm, wr = hand_m(0.86, 0.26, 0.42, ang=-140)
    S(cv, line([(0.74, 0.34), (0.60, 0.50)], mw(0.022, 0.008)), '#f2f4f6', bv=0.006, gl=0.7, sh=0.3)
    S(cv, line([(0.60, 0.50), (0.56, 0.56)], mw(0.010, 0.004)), '#e8c8a0', bv=0.003, sh=0.1)
    S(cv, wr, '#e8ecef', bv=0.02, gl=0.3, sh=0.3)
    S(cv, hm, '#7aa8e8', bv=0.02, gl=0.5, sh=0.3)
    return fin(cv, 'steel')


@scene
def hz_comparative_cognition_lab():
    cv = Canvas(90217)
    cv.fill(vgrad('#3a3e46', '#1e2026'))
    cv.mul(lines([((0.0, 0.5), (1.0, 0.5)), ((0.5, 0.0), (0.5, 1.0))], mw(0.006, 0.002)), 0.2)
    wm = rrect(0.08, 0.08, 0.92, 0.92, 0.12)
    S(cv, rrect(0.06, 0.06, 0.94, 0.94, 0.13), '#7a828c', bv=0.02, gl=0.5, sh=0.3)

    def outside(c):
        c.fill(vgrad('#01020a', '#04081a'))
        starfield(c, 140, 0.9, big=1)
        globe(c, 0.5, 1.55, 0.75, '#2a6ac8', land='#4f8a4a', atmo='#8fd0ff', light=(-0.3, -0.95), scale=3)
    inside(cv, wm, outside)
    # the square frame and the web
    x0, y0, x1, y1 = 0.20, 0.17, 0.80, 0.77
    cx, cy = 0.50, 0.46
    rng = np.random.default_rng(23)
    spokes = []
    ends = []
    for k in range(14):
        a = 2 * math.pi * k / 14 + (rng.random() - 0.5) * 0.15
        dx, dy = math.cos(a), math.sin(a)
        t = min((x1 - cx) / dx if dx > 0 else (x0 - cx) / dx if dx < 0 else 9, (y1 - cy) / dy if dy > 0 else (y0 - cy) / dy if dy < 0 else 9)
        ends.append((a, t))
        spokes.append(((cx, cy), (cx + dx * t, cy + dy * t)))
    sp = []
    for ring_i in range(1, 9):
        pts = []
        for k in range(15):
            a, t = ends[k % 14]
            rr = min(t * 0.95, 0.035 * ring_i * (1 + 0.15 * (rng.random() - 0.5)) * (1.25 if k % 14 in (3, 4) else 1.0))
            pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
        sp.append(pts)
    web = union(lines(spokes, mw(0.006, 0.002), soft=1.0), lines(sp, mw(0.005, 0.0018), soft=1.0))
    cv.add('#e8eef6', web * 0.8)
    S(cv, sub(rect(x0 - 0.02, y0 - 0.02, x1 + 0.02, y1 + 0.02), rect(x0, y0, x1, y1)), '#c8d0d8', bv=0.006, gl=0.8, sh=0.35)
    # the garden spider
    legs = []
    for sgn in (-1, 1):
        for k, (a0, L) in enumerate(((-60, 0.13), (-20, 0.14), (20, 0.12), (60, 0.13))):
            a = math.radians(a0 if sgn > 0 else 180 - a0)
            kx, ky = cx + 0.08 * math.cos(a), cy + 0.08 * math.sin(a) - 0.04
            legs.append(((cx, cy), (kx, ky), (kx + L * 0.6 * math.cos(a), ky + L * 0.8)))
    S(cv, lines(legs, mw(0.012, 0.004)), '#5a3a1a', bv=0.002, sh=0.2, ol=0.5)
    S(cv, ell(cx, cy - 0.03, 0.035, 0.03), '#7a4a1e', bv=0.012, gl=0.5, sh=0.2)
    ab = ell(cx, cy + 0.05, 0.065, 0.075)
    S(cv, ab, vgrad('#d8902a', '#8a5216', cy - 0.02, cy + 0.12), bv=0.03, gl=0.6, sh=0.3)
    cv.add('#fff4d8', union(rect(cx - 0.006, cy + 0.0, cx + 0.006, cy + 0.10), rect(cx - 0.035, cy + 0.035, cx + 0.035, cy + 0.047)) * ab * 0.7)
    return fin(cv, 'steel')


@scene
def hz_minimal_genome_lab():
    cv = Canvas(90218)
    cv.fill(vgrad('#2a2e34', '#14161a'))
    cv.mul(lines([((0.0, 0.2), (1.0, 0.2)), ((0.0, 0.8), (1.0, 0.8))], mw(0.008, 0.003)), 0.4)
    cx, cy, R = 0.5, 0.5, 0.38
    S(cv, ell(cx, cy, R + 0.04), '#8a929c', bv=0.04, gl=0.7, sh=0.45)
    bolts = ells([(cx + (R + 0.015) * math.cos(math.radians(a)), cy + (R + 0.015) * math.sin(math.radians(a)), mw(0.013, 0.005), mw(0.013, 0.005))
                  for a in range(15, 360, 30)])
    D(cv, bolts, '#c8ccd2', bv=0.004, gl=0.8)
    pm = ell(cx, cy, R - 0.02)

    def inner(c):
        c.fill(rgrad(cx, cy, R, '#0e2a14', '#020804'))
        cm = ell(cx, cy, 0.24)
        c.glow(cm, '#4aff6a', 0.04, 0.5)
        c.over('#3aa84a', cm * 0.45)
        c.add('#9aff9a', ring(cx, cy, 0.24, 0.24, mw(0.022, 0.008)) * 0.9)
        rng = np.random.default_rng(12)
        c.add('#c8ffc0', ells([(cx + 0.18 * (rng.random() - 0.5) * 2, cy + 0.18 * (rng.random() - 0.5) * 2, mw(0.008, 0.003), mw(0.008, 0.003))
                               for _ in range(14)]) * cm * 0.6)
        s1, s2 = [], []
        for i in range(61):
            t = 2 * math.pi * i / 60
            rr = 0.11 + 0.012 * math.sin(t * 2)
            w = 0.014 * math.sin(t * 7)
            s1.append((cx + (rr + w) * math.cos(t), cy + (rr + w) * 0.8 * math.sin(t)))
            s2.append((cx + (rr - w) * math.cos(t), cy + (rr - w) * 0.8 * math.sin(t)))
        c.add('#ffffff', union(line(s1, mw(0.012, 0.004), soft=1.0), line(s2, mw(0.012, 0.004), soft=1.0)) * 0.95)
    inside(cv, pm, inner)
    glass_front(cv, cx, cy, R - 0.02, rim='#d0ffd8', k=0.6)
    return fin(cv, 'steel')


@scene
def hz_autonomous_discovery_lab():
    cv = Canvas(90219)
    room(cv, '#e8ecf0', '#b0b8c0', fy=0.82, win='stars', shape='port', wy=(0.04, 0.15), frame='#8a929c', spill='#ffffff', spill_k=0.04)
    # the rack of hundreds of tubes
    rq = ((0.06, 0.62), (0.94, 0.62), (0.98, 0.90), (0.02, 0.90))
    S(cv, poly(list(rq)), '#c8ccd2', bv=0.008, gl=0.4, sh=0.4)
    cols = ['#ff8a2a', '#3ab0ff', '#7ae04a', '#ffd040', '#e84a8a']
    es = {c: [] for c in cols}
    for j in range(5):
        for i in range(14):
            x, y = quad_pt(rq, (i + 0.5) / 14, (j + 0.5) / 5)
            es[cols[(i * 3 + j * 2) % 5]].append((x, y, mw(0.016, 0.008), mw(0.010, 0.005)))
    for c, e in es.items():
        D(cv, ells(e), c, bv=0.004, gl=0.6)
    # robot arm lifting one tube
    base = (0.84, 0.66)
    j1 = (0.74, 0.30)
    j2 = (0.50, 0.30)
    S(cv, ell(base[0], base[1], 0.07, 0.03), '#5a626c', bv=0.01, gl=0.5)
    S(cv, line([base, j1], 0.07), '#f2f2f0', bv=0.025, gl=0.6, sh=0.4)
    S(cv, line([j1, j2], 0.055), '#f2f2f0', bv=0.02, gl=0.6, sh=0.4)
    for p in (base, j1, j2):
        S(cv, ell(p[0], p[1] - (0.02 if p == base else 0), 0.04), '#ff7a1a', bv=0.014, gl=0.6, sh=0.2)
    S(cv, lines([((j2[0] - 0.03, j2[1] + 0.02), (j2[0] - 0.03, j2[1] + 0.08)), ((j2[0] + 0.03, j2[1] + 0.02), (j2[0] + 0.03, j2[1] + 0.08))], 0.018),
      '#5a626c', bv=0.004, sh=0.2)
    tube = rrect(j2[0] - 0.018, j2[1] + 0.05, j2[0] + 0.018, j2[1] + 0.26, 0.018)
    S(cv, tube, '#e8f4ff', bv=0.008, gl=0.8, sh=0.3)
    cv.over('#ff8a2a', rrect(j2[0] - 0.014, j2[1] + 0.15, j2[0] + 0.014, j2[1] + 0.255, 0.014))
    fr = sub(rrect(0.13, 0.20, 0.37, 0.48, 0.02), rrect(0.16, 0.23, 0.34, 0.45, 0.012))
    cv.over('#2a2420', rrect(0.16, 0.23, 0.34, 0.45, 0.012) * 0.35)
    cv.glow(fr, '#ff9a3a', 0.04, 0.9)
    S(cv, fr, '#ffc890', bv=0.008, gl=0.7, sh=0.2, ol=0.4)
    return fin(cv, 'steel')


@scene
def hz_living_materials_lab():
    cv = Canvas(90220)
    room(cv, '#d8c498', '#8a6a44', fy=0.80, win='land', shape='tall', wy=(0.04, 0.34), frame='#8a7450', spill='#fff2d0', spill_k=0.10)
    bench(cv, 0.0, 1.0, 0.82, h=0.12, d=0.06, col='#a87a4a', front='#6a4a2a')
    allm, fr, top, side = box3(cv, 0.14, 0.48, 0.42, 0.26, 0.14, '#e6d6b0')
    n = noise(cv.rng, 40, 2)
    cv.mul(np.clip((n - 0.4), 0, 1) * allm, 0.25)
    rng = np.random.default_rng(6)
    strands = []
    for k in range(9):
        x = 0.16 + 0.40 * rng.random()
        pts = [(x, 0.50)]
        for j in range(5):
            pts.append((pts[-1][0] + (rng.random() - 0.5) * 0.06, pts[-1][1] + 0.045))
        strands.append(pts)
    for k in range(5):
        y = 0.50 + 0.22 * rng.random()
        strands.append([(0.14, y), (0.30, y + 0.02 * (rng.random() - 0.5)), (0.46, y + 0.02), (0.56, y - 0.01)])
    sm = lines(strands, mw(0.010, 0.0035), soft=1.0) * fr
    cv.glow(sm, '#5ad84a', mw(0.01, 0.005), 0.5)
    cv.over('#3aa83a', sm)
    cv.over('#4ab84a', lines([((0.20, 0.47), (0.30, 0.42), (0.42, 0.44), (0.58, 0.40))], mw(0.010, 0.0035)) * top)
    # the new block growing at its corner
    allm2, fr2, top2, side2 = box3(cv, 0.62, 0.62, 0.20, 0.12, 0.08, '#d8e8b0', alpha=0.75)
    cv.over('#5ac84a', lines([((0.63, 0.66), (0.70, 0.70), (0.80, 0.66)), ((0.64, 0.71), (0.74, 0.73))], mw(0.010, 0.0035)) * fr2)
    cv.add('#ffffff', edge(allm2, mw(0.006, 0.002)) * 0.5)
    cv.over('#4ab84a', lines([((0.56, 0.66), (0.60, 0.66), (0.63, 0.67)), ((0.56, 0.70), (0.62, 0.71))], mw(0.010, 0.0035)) * 0.9)
    for (x, y) in ((0.86, 0.58), (0.80, 0.54), (0.88, 0.66)):
        glowdot(cv, x, y, mw(0.008, 0.003), '#c8ffa0', g=2)
    sci(cv, 0.90, 0.98, 0.40, d=-1, coat='#f2eee4', skin=SKINS[0], hair=HAIRS[2], arm=(70, 40), arm2=5, legs='#4a3a2a')
    return fin(cv, 'steel')


@scene
def hz_superheavy_element_lab():
    cv = Canvas(90221)
    room(cv, '#162040', '#121a2c', fy=0.86, win='stars', shape='strip', wy=(0.04, 0.14), frame='#0e1428', spill='#9ab8ff', spill_k=0.08)
    path = bez((XMIN - 0.1, 0.36), (0.30, 0.30), (0.52, 0.60), 40)
    S(cv, line(path, 0.065), '#9aa4b0', bv=0.025, gl=0.7, sh=0.4)
    for t in (0.25, 0.45, 0.65, 0.85):
        i = int(t * 40)
        (x, y), (x2, y2) = path[i], path[min(40, i + 1)]
        a = math.degrees(math.atan2(-(y2 - y), x2 - x))
        S(cv, rot(rect(x - 0.03, y - 0.06, x + 0.03, y + 0.06), a, x, y), '#2a5ad8', bv=0.012, gl=0.6, sh=0.3)
    ex, ey = path[-1]
    S(cv, ell(ex + 0.01, ey + 0.01, 0.045, 0.05), '#c8ccd4', bv=0.012, gl=0.6, sh=0.3)
    beam(cv, [(ex + 0.02, ey + 0.01), (0.66, 0.60)], '#8ac8ff', mw(0.012, 0.004), glow=mw(0.02, 0.008))
    tx, ty, ts = 0.76, 0.58, 0.15
    tm = rrect(tx - ts, ty - ts, tx + ts, ty + ts, 0.03)
    cv.glow(tm, '#cfe4ff', 0.08, 1.0)
    S(cv, tm, vgrad('#ffffff', '#d8e8ff', ty - ts, ty + ts), bv=0.02, gl=0.5, sh=0.3)
    cv.over('#8ab0e8', edge(rrect(tx - ts * 0.82, ty - ts * 0.82, tx + ts * 0.82, ty + ts * 0.82, 0.02), mw(0.006, 0.002)) * 0.8)
    sci(cv, 0.12, 0.98, 0.36, d=1, coat='#e8ecf2', skin=SKINS[3], hair=HAIRS[0], arm=(80, 40), arm2=5, legs='#1a2236')
    return fin(cv, 'steel')


def torus_halo(cv, cx, cy, rx, ry, w, col='#e8b860', back=True, front=True, ang=0.0):
    """A torus habitat drawn as a tilted ring; draw the back half and the front half separately around a subject."""
    m = rot(ring(cx, cy, rx, ry, w), ang, cx, cy)
    upper = rot(rect(cx - rx * 2, cy - ry * 3, cx + rx * 2, cy), ang, cx, cy)
    if back:
        S(cv, m * upper, darken(col, 0.25), bv=w * 0.4, gl=0.4, sh=0, ol=0.5)
    if front:
        S(cv, m * (1 - upper), col, bv=w * 0.45, gl=0.7, sh=0.3, ol=0.55)
        win = rot(ring(cx, cy, rx, ry, w * 0.25), ang, cx, cy) * (1 - upper)
        cv.add('#fff0c0', win * np.clip(np.sin(XN * 140) * 3, 0, 1) * 0.8)


@nw
def hz_space_embryology_institute():
    cv = Canvas(90222)
    if ICON:
        cv.fill(rgrad(0.5, 0.5, 0.8, '#1a2a6a', '#03061a'))
        starfield(cv, 60, 0.7, big=1)
        cx, cy = 0.52, 0.54
        torus_halo(cv, cx, cy, 0.38, 0.13, 0.05, col='#e8b860', front=False, ang=12)
        cv.glow(ell(cx, cy, 0.12), '#ff8aa0', 0.08, 0.9)
        cv.add('#ffc8d0', ring(cx, cy, 0.14, 0.14, mw(0.014, 0.005)) * 0.8)
        for (dx, dy) in ((-0.045, -0.04), (0.045, -0.04), (-0.045, 0.045), (0.045, 0.045), (0.0, 0.0)):
            S(cv, ell(cx + dx, cy + dy, 0.058), vgrad('#ffe0e6', '#e87a90', cy + dy - 0.06, cy + dy + 0.06), bv=0.03, gl=0.6, sh=0.2)
        torus_halo(cv, cx, cy, 0.38, 0.13, 0.05, col='#e8b860', back=False, ang=12)
        return fin(cv, 'silver', 'silver')
    # splash: the softly lit laboratory on the rim, the torus rising beyond the window
    cv.fill(vgrad('#2a2a44', '#141428', 0.0, 0.6))
    # big curved window on the torus's inside
    wm = np.clip((YN - 0.04) * U / 1.5, 0, 1) * np.clip((0.50 - 0.10 * ((XN - 0.5) / 0.8) ** 2 - YN) * U / 1.5, 0, 1)
    inside(cv, wm, lambda c: _view(c, 'ring', 0.02, 0.55, 3))
    cv.over('#3a3450', lines([((x, 0.0), (x, 0.6)) for x in np.arange(XMIN, XMAX + 0.1, 0.22)], 0.012) * wm)
    cv.add('#fff0e0', blur(wm, 0.1) * (YN > 0.3) * 0.15)
    # floor of the rim, gently curving up
    fl = np.clip((YN - (0.60 - 0.10 * ((XN - 0.5) / 0.8) ** 2)) * U / 1.5, 0, 1)
    cv.over(vgrad('#c8b8b8', '#5a4a52', 0.5, 1.0), fl)
    # benches of incubators and researchers at microscopes
    for row, (y, s) in enumerate(((0.66, 0.14), (0.86, 0.22))):
        yb = y - 0.10 * ((0.5 - 0.5) / 0.8) ** 2
        bench(cv, XMIN - 0.1, XMAX + 0.1, y, h=0.05, d=0.03, col='#e8e2dc')
        for i, x in enumerate(np.arange(XMIN + 0.05 + row * 0.1, XMAX, 0.16 + row * 0.08)):
            if (i + row) % 3 == 1:
                S(cv, rect(x - 0.012, y - s * 0.55, x + 0.012, y - 0.01), '#3a3a44', bv=0.003, sh=0.2)
                S(cv, line([(x, y - s * 0.55), (x + 0.03, y - s * 0.70)], 0.012), '#3a3a44', bv=0.003)
                sci(cv, x + 0.08, y + s * 0.5, s * 1.1, d=-1, coat='#f4eeec', skin=SKINS[(i + row) % 6], hair=HAIRS[(i * 2 + row) % 6], arm=(80, 40),
                    arm2=60, lean=0.3, legs='#4a3a48', sh=0.15)
            else:
                bx = rect(x - s * 0.22, y - s * 0.38, x + s * 0.22, y - 0.004)
                S(cv, bx, '#f0e8e8', bv=0.004, gl=0.4, sh=0.3)
                gl = rect(x - s * 0.17, y - s * 0.32, x + s * 0.17, y - s * 0.06)
                cv.over('#ffd8c8', gl)
                cv.glow(gl, '#ffb0a0', 0.02, 0.4)
                cv.over('#e87a8a', ells([(x - s * 0.08 + s * 0.08 * j, y - s * 0.12, s * 0.025, s * 0.025) for j in range(3)]) * 0.9)
    return fin(cv, 'silver', 'silver')


@scene
def hz_brain_to_brain_lab():
    cv = Canvas(90223)
    room(cv, '#221c18', None, fy=0.9, win='earth', shape='strip', wy=(0.03, 0.14), frame='#16120e', spill='#ffe0a0', spill_k=0.06)
    cv.mul(band(0.15, 1.1), 0.2)
    for (x, d, sk, hair) in ((0.22, 1, SKINS[0], HAIRS[1]), (0.78, -1, SKINS[3], HAIRS[0])):
        S(cv, ell(x - d * 0.04, 0.98, 0.20, 0.14), '#3a3240', bv=0.04, gl=0.2, sh=0.3)
        hm = head_profile_m(x, 0.58, 0.56, d=d)
        S(cv, hm, sk, bv=0.03, gl=0.3, sh=0.35)
        cap = hm * band(-1, 0.52) * np.clip(1 - (XN - x) * d * 4, 0, 1)
        cap = hm * band(-1, 0.50)
        D(cv, cap, '#3a3a42', bv=0.02, gl=0.5)
        dots = ells([(x + d * u, y, mw(0.012, 0.005), mw(0.012, 0.005)) for (u, y) in ((-0.10, 0.44), (-0.03, 0.40), (0.04, 0.40), (0.10, 0.44),
                                                                                    (-0.06, 0.47), (0.02, 0.45))]) * cap
        cv.glow(dots, '#ffc840', 0.01, 0.6)
        cv.add('#ffe080', dots)
        cv.over('#1a1410', ell(x + d * 0.10, 0.555, 0.010, 0.007))
    p0, p1 = (0.38, 0.47), (0.62, 0.47)
    beam(cv, [p0, p1], '#ffc840', mw(0.008, 0.003), glow=mw(0.02, 0.008), a=0.7)
    cv.glow(ell(0.5, 0.47, 0.04, 0.02), '#ffd860', 0.05, 1.0)
    cv.add('#ffffff', ell(0.5, 0.47, 0.03, 0.014, soft=2))
    for (x, y) in (p0, p1):
        glowdot(cv, x, y, mw(0.010, 0.004), '#ffe080', g=2)
    return fin(cv, 'steel')


@scene
def hz_torpor_research_lab():
    cv = Canvas(90224)
    room(cv, '#2a3044', '#22242c', fy=0.88, win='stars', shape='strip', wy=(0.03, 0.13), frame='#1a1e2a', spill='#9ab8ff', spill_k=0.08)
    # the tree hollow and the curled lemur
    tm = union(rect(0.04, 0.10, 0.40, 1.0), ell(0.22, 0.95, 0.22, 0.06))
    S(cv, tm, vgrad('#7a5a3a', '#4a3420', 0.1, 1.0), bv=0.04, gl=0.2, sh=0.4)
    cv.mul(np.clip(1 - np.abs(np.sin((XN - 0.04) * 60 + noise(cv.rng, 8, 2) * 4)) * 2, 0, 1) * tm, 0.3)
    hx, hy = 0.22, 0.56
    S(cv, ell(hx, hy, 0.16, 0.19), '#1a120a', bv=0.02, depth=-1, gl=0, sh=0)
    cv.add('#ffcf8a', blur(ell(hx, hy + 0.05, 0.12, 0.12), 0.04) * 0.10)
    body = ell(hx + 0.03, hy + 0.07, 0.12, 0.10)
    S(cv, body, '#9a8672', bv=0.05, gl=0.3, sh=0.3)
    # the fat tail wrapped round the front
    S(cv, line(bez((hx + 0.13, hy + 0.03), (hx + 0.10, hy + 0.20), (hx - 0.11, hy + 0.12), 14), 0.065), '#8a7460', bv=0.025, gl=0.3, sh=0.3)
    # the head tucked down, ears, dark eye rings, closed eyes, pale muzzle
    S(cv, union(ell(hx - 0.085, hy - 0.065, 0.027), ell(hx + 0.015, hy - 0.072, 0.027)), '#8a7460', bv=0.01, gl=0.3, sh=0.2)
    D(cv, union(ell(hx - 0.085, hy - 0.065, 0.014), ell(hx + 0.015, hy - 0.072, 0.014)), '#d8a8a0', bv=0.005)
    head = ell(hx - 0.035, hy - 0.010, 0.080, 0.068)
    S(cv, head, '#c0ae98', bv=0.03, gl=0.3, sh=0.3)
    for ex in (hx - 0.063, hx - 0.010):
        D(cv, ell(ex, hy - 0.018, 0.024, 0.019), '#3a2818', bv=0.006)
        cv.add('#f0e0c8', arc(ex, hy - 0.022, 0.013, 0.008, 20, 160, mw(0.008, 0.003)) * 0.9)
    D(cv, ell(hx - 0.036, hy + 0.028, 0.026, 0.019), '#e0d0b8', bv=0.008)
    cv.over('#2a1810', ell(hx - 0.036, hy + 0.018, 0.009, 0.006))
    S(cv, union(ell(hx - 0.075, hy + 0.06, 0.018, 0.013), ell(hx + 0.005, hy + 0.065, 0.018, 0.013)), '#6a5444', bv=0.006, sh=0.1)
    # the pod and the sleeper
    P = rotf(0.74, 0.66, 8)
    pod = polys([[P(-0.22, -0.11), P(0.22, -0.11), P(0.22, 0.11), P(-0.22, 0.11)]])
    pod = union(pod, ell(*P(-0.22, 0), 0.11), ell(*P(0.22, 0), 0.11))
    S(cv, pod, '#c8d0da', bv=0.04, gl=0.7, sh=0.4)
    lid = union(polys([[P(-0.20, -0.08), P(0.20, -0.08), P(0.20, 0.03), P(-0.20, 0.03)]]), ell(*P(-0.20, -0.025), 0.055), ell(*P(0.20, -0.025), 0.055))
    cv.over('#0e2448', lid)
    cv.glow(lid, '#4a9aff', 0.03, 0.5)
    sx, sy = P(-0.13, -0.02)
    cv.over('#e8eef6', ell(*P(-0.16, 0.0), 0.04, 0.025) * lid)
    S(cv, ell(sx, sy, 0.035) * lid, SKINS[2], bv=0.012, gl=0.3, sh=0)
    S(cv, polys([[P(-0.09, -0.05), P(0.19, -0.05), P(0.19, 0.03), P(-0.09, 0.03)]]) * lid, '#5a8ad8', bv=0.02, gl=0.4, sh=0)
    cv.add('#bfe0ff', lid * 0.25)
    cv.add('#ffffff', polys([[P(-0.18, -0.075), P(0.10, -0.075), P(0.08, -0.06), P(-0.18, -0.06)]]) * 0.4)
    glowdot(cv, *P(0.18, 0.08), mw(0.01, 0.004), '#6ac8ff', g=2)
    return fin(cv, 'steel')


def wire_globe(cv, cx, cy, r, col='#4ab0ff', land='#5aff9a', storms=((0.25, -0.2), (-0.3, 0.25)), k=1.0, seed=2):
    disc = ell(cx, cy, r, soft=1.0)
    cv.add('#0a2a5a', disc * 0.5 * k)
    w = mw(0.008, max(0.0018, r * 0.008))
    gl = Z()
    for lat in range(-60, 61, 30):
        y = cy - r * math.sin(math.radians(lat))
        rx = r * math.cos(math.radians(lat))
        gl = union(gl, ring(cx, y, rx, rx * 0.25, w))
    for lon in range(0, 180, 30):
        rx = abs(r * math.cos(math.radians(lon)))
        gl = union(gl, ring(cx, cy, max(rx, w), r, w))
    gl = gl * disc
    cv.glow(gl, col, mw(0.012, 0.006), 0.6 * k)
    cv.add(col, gl * 0.9 * k)
    rng = np.random.default_rng(seed)
    n = noise(np.random.default_rng(seed), 3.0 / r, 3)
    pts = []
    for i in range(400 if ICON else 1600):
        x, y = cx + (rng.random() * 2 - 1) * r, cy + (rng.random() * 2 - 1) * r
        if (x - cx) ** 2 + (y - cy) ** 2 < (r * 0.96) ** 2:
            iy = min(H - 1, max(0, int(y * (U - 1))))
            ix = min(W - 1, max(0, int(X0 + x * (U - 1))))
            if n[iy, ix] > 0.55:
                pts.append((x, y, mw(0.006, max(0.0015, r * 0.006)), mw(0.006, max(0.0015, r * 0.006))))
    dm = ells(pts, soft=1.0)
    cv.add(land, dm * 0.9 * k)
    for (u, v) in storms:
        sx, sy = cx + u * r, cy + v * r
        spts = [(sx + r * 0.16 * t * math.cos(t * 9), sy + r * 0.10 * t * math.sin(t * 9)) for t in np.linspace(0.05, 1, 30)]
        cv.add('#ffffff', line(spts, w * 1.2, soft=1.0) * 0.9 * k)
    cv.add(lighten(col, 0.4), edge(disc, mw(0.008, 0.003)) * 0.9 * k)
    return disc


@nw
def hz_digital_earth_institute():
    cv = Canvas(90225)
    if ICON:
        cv.fill(rgrad(0.5, 0.5, 0.75, '#0a1a3a', '#01030a'))
        starfield(cv, 30, 0.5, big=0)
        wire_globe(cv, 0.53, 0.53, 0.36)
        for (x, y) in ((0.30, 0.40), (0.72, 0.62), (0.60, 0.30)):
            glowdot(cv, x, y, mw(0.012, 0.005), '#ffffff', g=2.5)
        return fin(cv, 'silver', 'silver')
    # splash: the dark observation room
    cv.fill(vgrad('#04070e', '#0a1020'))
    S(cv, rrect(-0.05, 0.04, 1.05, 0.64, 0.04), '#1a2230', bv=0.01, gl=0.4)
    wm = rrect(-0.03, 0.06, 1.03, 0.62, 0.03)
    inside(cv, wm, lambda c: (c.fill('#010208'), starfield(c, 220, 0.9, big=2),
                              globe(c, 0.95, 1.30, 0.85, '#2a6ac8', land='#4f8a4a', atmo='#9ad0ff', light=(-0.6, -0.7), scale=3.0)))
    cv.over('#1a2230', lines([((0.5, 0.06), (0.5, 0.62))], 0.01) * wm)
    fl = band(0.66, 1.05)
    cv.over(vgrad('#101622', '#04060a', 0.66, 1.0), fl)
    cv.add('#3a8aff', blur(ell(0.42, 0.88, 0.40, 0.06), 0.04) * 0.4)
    S(cv, ell(0.42, 0.90, 0.22, 0.04), '#2a3240', bv=0.01, gl=0.5)
    cv.add('#4ab0ff', ring(0.42, 0.90, 0.18, 0.03, 0.004) * 0.9)
    cv.add('#4ab0ff', poly([(0.24, 0.90), (0.60, 0.90), (0.72, 0.40), (0.12, 0.40)], soft=10) * 0.06)
    wire_globe(cv, 0.42, 0.40, 0.30, k=0.95, storms=((0.30, -0.15), (-0.35, 0.30), (0.05, 0.45)))
    # the storm the researchers point at
    glowdot(cv, 0.51, 0.355, 0.012, '#ffffff', g=3)
    for (x, base, s, d, arm, c) in ((0.18, 1.00, 0.42, 1, 140, '#3a4a6a'), (0.66, 1.02, 0.44, -1, 150, '#5a3a4a'), (0.82, 0.98, 0.36, -1, 20, '#3a5a5a')):
        sci(cv, x, base, s, d=d, coat=c, skin=SKINS[int(x * 10) % 6], hair=HAIRS[int(x * 13) % 6], arm=arm, arm2=10, legs='#1a1e28', sh=0.1)
    cv.add('#4ab0ff', blur(rect(0.10, 0.6, 0.9, 1.0), 0.02) * 0.05)
    return fin(cv, 'silver', 'silver')


def flow_line(y0, a, x0, x1, cx, cy, n=60):
    """A streamline of flow past a disc of radius a centred (cx, cy), far-field height y0 (relative to cy)."""
    pts = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / float(n) - cx
        y = y0 if y0 != 0 else 1e-3
        for _ in range(30):
            r2 = x * x + y * y
            y = y0 / max(1 - a * a / max(r2, 1e-6), 0.05)
        pts.append((cx + x, cy + y))
    return pts


@scene
def hz_metamaterial_optics_lab():
    cv = Canvas(90226)
    cv.fill(rgrad(0.5, 0.5, 0.8, '#2a1240', '#06020c'))
    cx, cy = 0.5, 0.5
    for y0 in (-0.40, -0.31, -0.22, -0.14, -0.07, 0.07, 0.14, 0.22, 0.31, 0.40):
        pts = flow_line(y0, 0.24, XMIN - 0.05, XMAX + 0.05, cx, cy)
        beam(cv, pts, '#b46aff', mw(0.008, 0.003), glow=mw(0.016, 0.007), a=0.75)
    srr = Z()
    gaps = Z()
    for rr, n in ((0.12, 10), (0.18, 15), (0.24, 20)):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (rr > 0.15)) / n
            x, y = cx + rr * math.cos(a), cy + rr * math.sin(a)
            s = 0.026
            sq = rot(sub(rect(x - s, y - s, x + s, y + s), rect(x - s * 0.55, y - s * 0.55, x + s * 0.55, y + s * 0.55)), -math.degrees(a), x, y)
            gp = rot(rect(x + s * 0.3, y - s * 0.2, x + s * 1.1, y + s * 0.2), -math.degrees(a), x, y)
            srr = union(srr, sq)
            gaps = union(gaps, gp)
    srr = sub(srr, gaps)
    S(cv, srr, vgrad('#f0a870', '#a85a28', 0.25, 0.75), bv=0.006, gl=0.8, sh=0.3, ol=0.6, ow=mw(0.006, 0.0025))
    cv.over('#0a0410', ell(cx, cy, 0.08))
    return fin(cv, 'steel')


@scene
def hz_antiproton_therapy_lab():
    cv = Canvas(90227)
    room(cv, '#24242e', '#1c1c22', fy=0.86, win='stars', shape='port', wy=(0.04, 0.15), frame='#16161c', spill='#c8a0ff', spill_k=0.06)
    sci(cv, 0.86, 0.80, 0.34, d=-1, coat='#e8e8f0', skin=SKINS[1], hair=HAIRS[0], arm=(70, 40), legs='#22222a')
    monitor(cv, 0.68, 0.36, 0.84, 0.48, scr='#b46aff', kind='graph', stand=True)
    S(cv, rect(0.36, 0.76, 0.80, 0.82), '#5a5a66', bv=0.008, gl=0.5)
    S(cv, rect(0.54, 0.82, 0.62, 0.92), '#3a3a44', bv=0.004)
    allm, fr, top, side = box3(cv, 0.38, 0.48, 0.30, 0.28, 0.12, '#f0d8b0', alpha=0.45, sh=0.0)
    cv.add('#fff0d8', edge(allm, mw(0.008, 0.003)) * 0.7)
    # the nozzle and the beam ending in a star
    S(cv, poly([(XMIN - 0.1, 0.52), (0.14, 0.55), (0.14, 0.65), (XMIN - 0.1, 0.70)]), '#8a8a96', bv=0.02, gl=0.6, sh=0.3)
    S(cv, rect(0.14, 0.575, 0.18, 0.625), '#5a5a64', bv=0.006, sh=0.1)
    end = (0.58, 0.62)
    beam(cv, [(0.18, 0.60), end], '#a85aff', mw(0.012, 0.004), glow=mw(0.025, 0.01))
    cv.glow(ell(end[0], end[1], 0.03), '#c88aff', 0.06, 1.0)
    st = star(end[0], end[1], 0.07, n=6, inner=0.3)
    cv.add('#ffffff', st * 0.95)
    D(cv, top, '#f8e8c8', bv=0.004, gl=0.4)
    return fin(cv, 'steel')


@scene
def hz_sunshade_cryogenics_lab():
    cv = Canvas(90228)
    cv.fill(vgrad('#020410', '#06102e'))
    starfield(cv, 60, 0.7, big=1)
    sx, sy, sr = -0.16, 0.42, 0.36
    cv.glow(ell(sx, sy, sr), '#ffd860', 0.16, 1.0)
    cv.over('#fff8d8', ell(sx, sy, sr, soft=1.2))
    sun_side = np.clip(1 - (XN - 0.20) / 0.25, 0, 1)
    cv.add('#fff0c0', sun_side * 0.25)
    # the shadow behind the shield: deep blue
    cv.over('#061638', np.clip((XN - 0.48) * 6, 0, 1) * 0.6)
    for k in range(4):
        x = 0.30 + k * 0.045
        m = arc(x + 0.55, 0.5, 0.55, 0.62, 145, 215, mw(0.020, 0.008))
        lit = 1.0 - k * 0.22
        S(cv, m, mix('#7a8494', '#f6f8fc', lit), bv=0.006, gl=0.8, sh=0.2, ol=0.5)
    cv.add('#ffffff', arc(0.85, 0.5, 0.55, 0.62, 150, 210, mw(0.008, 0.003)) * 0.6)
    # the laboratory pod in the cold shadow
    px, py = 0.72, 0.52
    pod = union(rrect(px - 0.09, py - 0.14, px + 0.09, py + 0.14, 0.08))
    S(cv, pod, '#d8e4f0', bv=0.04, gl=0.6, sh=0.3)
    cv.over('#2a4a8a', rect(px - 0.09, py - 0.02, px + 0.09, py + 0.02) * pod * 0.7)
    for (x, y) in ((px - 0.04, py - 0.08), (px + 0.03, py + 0.07)):
        glowdot(cv, x, y, mw(0.010, 0.004), '#7ac8ff', g=2)
    frost = np.clip((noise(cv.rng, 60, 2) - 0.6) * 4, 0, 1) * pod
    cv.add('#e8f6ff', frost * 0.6)
    rng = np.random.default_rng(14)
    sp = ells([(0.56 + 0.40 * rng.random(), 0.10 + 0.8 * rng.random(), mw(0.006, 0.0025), mw(0.006, 0.0025)) for _ in range(16)])
    cv.glow(sp, '#bfe8ff', 0.01, 0.6)
    cv.add('#ffffff', sp)
    return fin(cv, 'steel')


@scene
def hz_social_simulation_lab():
    cv = Canvas(90229)
    room(cv, '#ece2cc', None, fy=0.56, win='ring', shape='strip', wy=(0.04, 0.20), frame='#9a8a6a', spill='#fff8e0', spill_k=0.06)
    sci(cv, 0.12, 0.80, 0.50, d=1, coat='#3a5a8a', skin=SKINS[1], hair=HAIRS[1], arm=(110, 60), arm2=30, lean=0.4, legs='#2a2a30')
    sci(cv, 0.88, 0.80, 0.50, d=-1, coat='#8a3a3a', skin=SKINS[2], hair=HAIRS[3], arm=(100, 50), arm2=20, lean=0.4, legs='#2a2a30')
    tq = ((0.06, 0.54), (0.94, 0.54), (1.04, 1.0), (-0.04, 1.0))
    S(cv, poly(list(tq)), vgrad('#a8784a', '#6a4422', 0.54, 1.0), bv=0.01, gl=0.4, sh=0.4)
    bq = ((0.16, 0.58), (0.84, 0.58), (0.92, 0.94), (0.08, 0.94))
    sq_light, sq_dark = Z(), Z()
    red, blue = [], []
    n = 8
    rng = np.random.default_rng(29)
    for j in range(n):
        for i in range(n):
            ptsq = [quad_pt(bq, i / n, j / n), quad_pt(bq, (i + 1) / n, j / n), quad_pt(bq, (i + 1) / n, (j + 1) / n), quad_pt(bq, i / n, (j + 1) / n)]
            if (i + j) % 2:
                sq_dark = union(sq_dark, poly(ptsq))
            else:
                sq_light = union(sq_light, poly(ptsq))
            if rng.random() < 0.80:
                c = quad_pt(bq, (i + 0.5) / n, (j + 0.5) / n)
                score = (i - 3.5) + 1.8 * math.sin(j * 0.9) + (rng.random() - 0.5) * 2.2
                (red if score < 0 else blue).append(c)
    cv.over('#f4ecd8', sq_light)
    cv.over('#d8ccb0', sq_dark)
    cv.over('#5a4a30', edge(poly(list(bq)), mw(0.006, 0.002)) * 0.8)
    for pts_, col in ((red, '#d83a2a'), (blue, '#2a5ad8')):
        es = [(x, y, 0.026 * (0.8 + 0.4 * (y - 0.58) / 0.36), 0.016 * (0.8 + 0.4 * (y - 0.58) / 0.36)) for (x, y) in pts_]
        S(cv, ells(es), col, bv=0.008, gl=0.6, sh=0.3, ol=0.5, ow=mw(0.008, 0.003))
    return fin(cv, 'steel')


@scene
def hz_isolation_studies_lab():
    cv = Canvas(90230)
    cv.fill(vgrad('#020410', '#060c22'))
    starfield(cv, 120, 0.9, big=3)
    hm = hull_curve(cv, -0.55, 0.50, 1.18, col='#3a3e46')
    cv.mul(hm, 0.35)
    riv = ells([(0.06 + 0.11 * i, 0.08 + 0.12 * j, mw(0.006, 0.0025), mw(0.006, 0.0025)) for i in range(7) for j in range(8)]) * hm
    cv.add('#8a929c', riv * 0.5)
    cx, cy, r = 0.40, 0.50, 0.22
    S(cv, ell(cx, cy, r + 0.05), '#5a606a', bv=0.03, gl=0.6, sh=0.45)
    pm = ell(cx, cy, r)

    def inner(c):
        c.fill(rgrad(cx + 0.05, cy - 0.06, r * 1.4, '#ffe8a0', '#c87a20'))
        hx, hy = cx - 0.02, cy + 0.03
        S(c, union(ell(hx, hy, 0.065, 0.075), ell(hx, hy + 0.20, 0.16, 0.12)), '#2a1a10', bv=0.02, gl=0.2, sh=0)
        c.add('#fff0c0', np.clip(ell(hx, hy, 0.065, 0.075) - shift(ell(hx, hy, 0.065, 0.075), -0.012, 0), 0, 1) * 0.6)
    inside(cv, pm, inner)
    cv.glow(pm, '#ffc860', 0.06, 0.6)
    glass_front(cv, cx, cy, r, rim='#fff0d0', k=0.6)
    return fin(cv, 'steel')


PENNANTS = [('#c83a3a', '#f2e6c8', 'disc'), ('#2a5ab8', '#f0c040', 'diamond'), ('#2a8a4a', '#f2f2ea', 'chev'), ('#e8a020', '#3a2a6a', 'disc'),
            ('#6a2a8a', '#e8d0f0', 'wave'), ('#f2f2ea', '#1a8a8a', 'diamond'), ('#1a1a2a', '#e8c040', 'chev'), ('#e85a8a', '#ffffff', 'wave'),
            ('#3ab0c8', '#1a2a5a', 'disc'), ('#8a5a2a', '#f0d8a0', 'diamond'), ('#c8d83a', '#2a4a1a', 'chev'), ('#4a4a9a', '#f2a040', 'wave')]


def pennant(cv, x, y, w, h, spec, pole=True, d=1):
    """A plain pennant on a short pole: a field colour and one simple sign (never a national flag)."""
    fc, sc, sign = spec
    if pole:
        S(cv, line([(x, y - h * 0.1), (x, y + h * 1.6)], max(0.003, w * 0.07)), '#d8c890', bv=0.002, sh=0.2, ol=0.4)
    m = poly([(x, y), (x + d * w, y + h * 0.15), (x + d * w * 0.78, y + h * 0.5), (x + d * w, y + h * 0.85), (x, y + h)])
    S(cv, m, fc, bv=min(0.01, w * 0.1), gl=0.4, sh=0.25, ol=0.5, ow=mw(0.006, 0.0025))
    cx, cy = x + d * w * 0.36, y + h * 0.5
    if sign == 'disc':
        sm = ell(cx, cy, h * 0.2)
    elif sign == 'diamond':
        sm = poly([(cx, cy - h * 0.26), (cx + h * 0.2, cy), (cx, cy + h * 0.26), (cx - h * 0.2, cy)])
    elif sign == 'chev':
        sm = line([(cx - d * h * 0.18, cy - h * 0.28), (cx + d * h * 0.1, cy), (cx - d * h * 0.18, cy + h * 0.28)], h * 0.12)
    else:
        sm = line([(x + d * w * 0.05, cy + h * 0.1), (x + d * w * 0.25, cy - h * 0.1), (x + d * w * 0.45, cy + h * 0.1), (x + d * w * 0.65, cy - h * 0.1)],
                  h * 0.12)
    cv.over(sc, sm * m)


@nw
def hz_laboratory_of_nations():
    cv = Canvas(90231)
    if ICON:
        cv.fill(rgrad(0.5, 0.55, 0.8, '#1a2a5a', '#04081a'))
        cx, cy = 0.53, 0.58
        for k in range(12):
            a = math.radians(k * 30 + 15)
            x, y = cx + 0.40 * math.cos(a), cy + 0.30 * math.sin(a)
            if math.hypot(x - 0.165, y - 0.165) < 0.15:
                continue
            if math.sin(a) < 0:
                pennant(cv, x, y - 0.08, 0.075, 0.07, PENNANTS[k], d=1 if math.cos(a) >= 0 else -1)
        rm = ring(cx, cy, 0.25, 0.12, 0.05)
        cv.glow(rm, '#ffe080', 0.06, 0.9)
        S(cv, rm, vgrad('#fff4c0', '#c8901e', cy - 0.15, cy + 0.15), bv=0.02, gl=0.8, sh=0.3)
        cv.add('#ffffff', ring(cx, cy, 0.25, 0.12, 0.008) * 0.9)
        for k in range(12):
            a = math.radians(k * 30 + 15)
            x, y = cx + 0.40 * math.cos(a), cy + 0.30 * math.sin(a)
            if math.sin(a) >= 0:
                pennant(cv, x, y - 0.08, 0.075, 0.07, PENNANTS[k], d=1 if math.cos(a) >= 0 else -1)
        return fin(cv, 'silver', 'silver')
    # splash: the long hall, the beam line curving away under the banners of many peoples
    cv.fill(vgrad('#2a2420', '#7a6a58', 0.0, 0.6))
    vx, vy = 0.62, 0.40
    for side in (-1, 1):
        wall = poly([(vx + side * 0.04, vy - 0.06), (vx + side * 0.04, vy + 0.05), (vx + side * 1.5, 1.2), (vx + side * 1.5, -0.4)])
        cv.over(vgrad('#d8c8a8', '#8a7a62', 0.0, 1.0), wall * 0.85)
    cv.over(vgrad('#c8b8a0', '#5a4c3c', vy, 1.0), poly([(vx - 0.04, vy + 0.05), (vx + 0.04, vy + 0.05), (XMAX + 0.5, 1.1), (XMIN - 0.6, 1.1)]))
    cv.add('#fff2d0', radial(vx, vy, 0.25) * 0.5)
    for x in np.arange(XMIN + 0.1, XMAX, 0.30):
        cv.glow(ell(x, 0.03, 0.03, 0.012), '#ffe0a0', 0.06, 0.7)
        cv.add('#fff6e0', ell(x, 0.03, 0.03, 0.012))
    # banners along the walls
    for side in (-1, 1):
        for k in range(7):
            z = 1.0 / (1 + k * 0.55)
            x = vx + side * (0.06 + 0.95 * z)
            y = vy - 0.06 - 0.30 * z
            w, h = 0.16 * z, 0.46 * z
            spec = PENNANTS[(k * 2 + (side > 0)) % len(PENNANTS)]
            bm = poly([(x - w / 2, y), (x + w / 2, y), (x + w / 2, y + h), (x, y + h * 0.82), (x - w / 2, y + h)])
            S(cv, bm, spec[0], bv=0.006 * z + 0.002, gl=0.3, sh=0.25, ol=0.5)
            cx, cy = x, y + h * 0.42
            sm = {'disc': ell(cx, cy, w * 0.28), 'diamond': poly([(cx, cy - w * 0.36), (cx + w * 0.28, cy), (cx, cy + w * 0.36), (cx - w * 0.28, cy)]),
                  'chev': line([(cx - w * 0.3, cy - w * 0.2), (cx, cy + w * 0.15), (cx + w * 0.3, cy - w * 0.2)], w * 0.14),
                  'wave': line([(cx - w * 0.35, cy), (cx - w * 0.12, cy - w * 0.15), (cx + w * 0.12, cy + w * 0.15), (cx + w * 0.35, cy)], w * 0.14)}[spec[2]]
            cv.over(spec[1], sm * bm)
            S(cv, line([(x - w * 0.6, y), (x + w * 0.6, y)], max(0.003, 0.008 * z)), '#c8a040', bv=0.002, sh=0, ol=0.4)
    # the gleaming beam line curving away
    path = bez((XMIN - 0.1, 0.84), (0.40, 0.70), (vx, vy + 0.03), 50)
    widths = np.linspace(0.07, 0.008, len(path))
    tube = ells([(x, y, w / 2, w / 2) for (x, y), w in zip(path, widths)])
    S(cv, tube, vgrad('#f4f6f8', '#8a929c', 0.4, 0.9), bv=0.01, gl=0.9, sh=0.35)
    for t in np.linspace(0.05, 0.85, 9):
        i = int(t * 50)
        (x, y), w = path[i], widths[i]
        S(cv, ell(x, y, w * 0.9, w * 0.9), '#d8a838', bv=w * 0.3, gl=0.7, sh=0.2)
    # scientists in varied dress along the line
    for (x, base, s, d, c, arm) in ((0.02, 0.98, 0.40, 1, '#c83a3a', 60), (0.30, 0.86, 0.30, 1, '#f2efe6', 80), (0.50, 0.74, 0.20, -1, '#2a8a6a', 30),
                                    (0.86, 0.80, 0.26, -1, '#e8a020', 70), (1.10, 0.92, 0.36, -1, '#4a3a8a', 50), (-0.16, 0.90, 0.32, 1, '#f2efe6', 0)):
        sci(cv, x, base, s, d=d, coat=c, skin=SKINS[int(abs(x) * 17) % 6], hair=HAIRS[int(abs(x) * 11) % 6], arm=arm, arm2=10, legs='#2a2a30')
    return fin(cv, 'silver', 'silver')


@scene
def hz_analogue_gravity_lab():
    cv = Canvas(90232)
    room(cv, '#141c2c', '#121620', fy=0.88, win='stars', shape='tall', wy=(0.04, 0.30), frame='#0c121e', spill='#9ab8ff', spill_k=0.08)
    cx, sy, rx, ry = 0.46, 0.38, 0.34, 0.11
    # the glass tank
    side = union(rect(cx - rx, sy, cx + rx, 0.82), ell(cx, 0.82, rx, ry))
    cv.over('#0a2040', side * 0.7)
    # the funnel dropping through the fluid
    fun = poly([(cx - rx * 0.6, sy), (cx + rx * 0.6, sy), (cx + 0.03, 0.62), (cx + 0.005, 0.76), (cx - 0.005, 0.76), (cx - 0.03, 0.62)], soft=3)
    cv.add('#9ad0ff', fun * 0.35)
    sw = []
    for k in range(6):
        y = sy + 0.06 + k * 0.06
        w = rx * 0.6 * (1 - (y - sy) / 0.40) ** 1.5 + 0.01
        sw.append([(cx - w, y - 0.01), (cx, y + 0.012), (cx + w, y - 0.01)])
    cv.add('#e8f6ff', lines(sw, mw(0.008, 0.003), soft=1.0) * 0.6)
    # the surface: a whirlpool
    surf = ell(cx, sy, rx, ry)
    cv.over('#2a6ab0', surf)
    for k in range(3):
        pts = []
        for i in range(60):
            t = i / 59.0
            th = t * 3.2 * math.pi + k * 2 * math.pi / 3
            rr = 1.0 - t * 0.92
            pts.append((cx + rx * rr * math.cos(th), sy + ry * rr * math.sin(th)))
        cv.add('#e8f6ff', line(pts, mw(0.012, 0.004), soft=1.0) * surf * 0.85)
    cv.over('#020814', ell(cx, sy + 0.005, rx * 0.12, ry * 0.18) * 0.9)
    cv.add('#ffffff', edge(side, mw(0.008, 0.003)) * 0.5)
    cv.add('#bfe0ff', ring(cx, sy, rx, ry, mw(0.010, 0.004)) * 0.8)
    rng = np.random.default_rng(32)
    for i in range(9):
        a = rng.random() * 2 * math.pi
        x, y = cx + rx * 1.05 * math.cos(a), sy + ry * 1.05 * math.sin(a) - 0.02
        x2, y2 = cx + rx * 1.25 * math.cos(a), sy + ry * 1.6 * math.sin(a) - 0.06
        cv.add('#fff4c0', line([(x, y), (x2, y2)], mw(0.007, 0.0025), soft=1.0) * 0.8)
        glowdot(cv, x2, y2, mw(0.009, 0.0035), '#fff0a0', g=2.5)
    sci(cv, 0.89, 0.98, 0.46, d=-1, coat='#e8ecf2', skin=SKINS[0], hair=HAIRS[4], arm=(80, 40), legs='#1a2030')
    return fin(cv, 'steel')


@scene
def hz_exotic_atom_lab():
    cv = Canvas(90233)
    cv.fill(rgrad(0.5, 0.5, 0.8, '#2a2010', '#060402'))
    # a normal atom, large and faint
    ax, ay, R = 0.38, 0.44, 0.31
    for k, a in enumerate((0, 60, 120)):
        cv.add('#e8dcc0', rot(ring(ax, ay, R, R * 0.36, mw(0.010, 0.004)), a, ax, ay) * 0.45)
        ex = ax + R * math.cos(math.radians(a)) * (1 if k != 1 else -1)
        ey = ay - R * math.sin(math.radians(a)) * (1 if k != 1 else -1)
        glowdot(cv, ex, ey, mw(0.014, 0.006), '#cfe0ff', g=2)
    glowdot(cv, ax, ay, mw(0.018, 0.008), '#ffe8b0', g=2)
    # the exotic atom, tiny and bright, its heavy particle hugging the nucleus
    tx, ty = 0.76, 0.74
    cv.glow(ell(tx, ty, 0.06), '#ffb030', 0.06, 0.8)
    cv.add('#ffd860', ring(tx, ty, 0.065, 0.035, mw(0.010, 0.004)) * 0.9)
    S(cv, ell(tx, ty, 0.035), vgrad('#fff0a0', '#d8901e', ty - 0.035, ty + 0.035), bv=0.015, gl=0.8, sh=0.3)
    S(cv, ell(tx + 0.06, ty - 0.022, 0.022), '#ff7a2a', bv=0.01, gl=0.7, sh=0.2)
    cv.add('#ffffff', lines([((ax + R * 0.70, ay + R * 0.55), (tx - 0.07, ty - 0.04))], mw(0.005, 0.002)) * 0.25)
    return fin(cv, 'steel')


@scene
def hz_reversible_computing_lab():
    cv = Canvas(90234)
    cv.fill(rgrad(0.5, 0.5, 0.8, '#0e2048', '#02060e'))
    x0, x1, y0, y1 = 0.34, 0.62, 0.26, 0.74
    gate = union(rect(x0, y0, x1 - 0.12, y1), ell(x1 - 0.12, (y0 + y1) / 2, 0.20, (y1 - y0) / 2) * band(-1, 2) * (XN > x1 - 0.12))
    cv.glow(gate, '#3a8aff', 0.06, 0.7)
    S(cv, gate, '#0e1a34', bv=0.02, gl=0.4, sh=0.3)
    cv.add('#9ad8ff', edge(gate, mw(0.012, 0.004)) * 1.0)
    w = mw(0.016, 0.006)
    ys = (0.36, 0.50, 0.64)
    for i, y in enumerate(ys):
        for (xa, xb) in ((0.08, x0), (x1 + 0.08, 0.92)):
            beam(cv, [(xa, y), (xb, y)], '#7ac8ff', w * 0.7, glow=w * 1.5, a=0.9)
        right = (i % 2 == 0)
        for (xa, xb) in ((0.08, x0), (x1 + 0.08, 0.92)):
            xm = (xa + xb) / 2
            am = arrow_m(xm - 0.03, y, xm + 0.03, y, w * 0.6, hl=0.05, hw=0.035) if right else arrow_m(xm + 0.03, y, xm - 0.03, y, w * 0.6, hl=0.05, hw=0.035)
            cv.add('#ffffff', am)
    da = union(arrow_m(0.40, 0.86, 0.22, 0.86, w, hl=0.06, hw=0.04), arrow_m(0.40, 0.86, 0.78, 0.86, w, hl=0.06, hw=0.04))
    cv.glow(da, '#5ab0ff', 0.03, 0.8)
    cv.add('#e8f6ff', da)
    rng = np.random.default_rng(34)
    sp = ells([(0.1 + 0.8 * rng.random(), 0.08 + 0.12 * rng.random(), mw(0.006, 0.0025), mw(0.006, 0.0025)) for _ in range(8)])
    cv.add('#cfeaff', sp * 0.7)
    return fin(cv, 'steel')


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
            p = os.path.join(outdir, 'r9_science_splash%s_%d.png' % (tag, si // SHEET_SPLASH + 1))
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
        p = os.path.join(outdir, 'r9_science_icon%s_%d.png' % (tag, si // SHEET_ICONS + 1))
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
            kk, e = _work(('icons_r9_science', k, out))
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
