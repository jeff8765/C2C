"""Round 14 "Cavalcade" - thread NL "the Second Life of Things": 3 technology icons, 10 building icons, 2 World Wonders
and the capstone (icon + splash from one scene each), of content/r14/staging/NL/_work/art_NL.tsv. Painter r14-art-t1,
2026-12-05.

    python icons_r14_nl.py [ids] --procs 4                                                         -> out/r14_nl/icon
    $env:PAINT_MODE='splash'; python icons_r14_nl.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r14_nl/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_world_b import blob, curve, tufts                                  # noqa: F401
from icons_r8_units_a import lightpool, bez3                                     # noqa: F401
from icons_r11_wm import figure, crowd, tex, specks, smoke                       # noqa: F401
from icons_r11_ph import glowline                                                # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
JUNK = ('#c8c0a8', '#5a7aa0', '#a84a3a', '#e8e4d8', '#6a8a4a', '#7a5a3a', '#3a3a40')


# ===================================================================================== helpers
def box3(cv, x0, y0, x1, y1, ex, ey, col, top=None, side=None, bv=0.006, gl=0.3, sh=0.3, ol=0.5):
    """An oblique box: front face (x0, y0)-(x1, y1), depth vector (ex, ey) (ey < 0 = going up): top and side faces."""
    t = top or lighten(col, 0.18)
    sd = side or darken(col, 0.24)
    if ey < 0:
        S(cv, poly([(x0, y0), (x1, y0), (x1 + ex, y0 + ey), (x0 + ex, y0 + ey)]), t, bv=bv, gl=gl, sh=sh, ol=ol)
    if ex > 0:
        S(cv, poly([(x1, y0), (x1 + ex, y0 + ey), (x1 + ex, y1 + ey), (x1, y1)]), sd, bv=bv, gl=gl * 0.5, sh=sh, ol=ol)
    elif ex < 0:
        S(cv, poly([(x0, y0), (x0 + ex, y0 + ey), (x0 + ex, y1 + ey), (x0, y1)]), sd, bv=bv, gl=gl * 0.5, sh=sh, ol=ol)
    S(cv, rect(x0, y0, x1, y1), col, bv=bv, gl=gl, sh=sh, ol=ol)


def ibeam(cv, x0, top, B, H, ex, ey, col='#7a8ea8', tf=None, tw=None):
    """A steel I-beam: its I-shaped end towards us at (x0, top) size B x H, running back along (ex, ey)."""
    tf = tf or H * 0.17
    tw = tw or B * 0.22
    xm = x0 + B / 2
    box3(cv, x0, top + H - tf, x0 + B, top + H, ex, ey, col)
    box3(cv, xm - tw / 2, top + tf, xm + tw / 2, top + H - tf, ex, ey, darken(col, 0.06))
    box3(cv, x0, top, x0 + B, top + tf, ex, ey, col)


def i_end(x, y, s):
    """mask: a small I-section (end view of a beam), height s."""
    return union(rect(x - s * 0.45, y - s * 0.5, x + s * 0.45, y - s * 0.34), rect(x - s * 0.1, y - s * 0.4, x + s * 0.1, y + s * 0.4),
                 rect(x - s * 0.45, y + s * 0.34, x + s * 0.45, y + s * 0.5))


def phone_m(cx, cy, w, h, ang=0.0):
    return rot(rrect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, w * 0.16), ang, cx, cy)


def phone(cv, cx, cy, w, h, ang=0.0, body='#2e3036', glass='#0c1016', crack=False, sh=0.35):
    """A slab mobile phone: rounded body, dark glass, a glare; crack=True: a star of cracks."""
    R = (lambda m: rot(m, ang, cx, cy))
    S(cv, phone_m(cx, cy, w, h, ang), body, bv=w * 0.10, gl=0.55, sh=sh, ol=0.6)
    sc = R(rrect(cx - w * 0.40, cy - h * 0.43, cx + w * 0.40, cy + h * 0.43, w * 0.07))
    D(cv, sc, glass, bv=0.002, gl=0.7)
    cv.add('#ffffff', R(poly([(cx - w * 0.40, cy - h * 0.43), (cx + w * 0.05, cy - h * 0.43), (cx - w * 0.40, cy + h * 0.08)])) * sc * 0.14)
    if crack:
        o = (cx - w * 0.08, cy - h * 0.06)
        segs = [(o, (cx - w * 0.40, cy - h * 0.32)), (o, (cx + w * 0.40, cy - h * 0.18)), (o, (cx + w * 0.12, cy + h * 0.43)),
                (o, (cx - w * 0.40, cy + h * 0.22)), (o, (cx + w * 0.10, cy - h * 0.43))]
        cv.over('#d8e4f0', R(lines(segs, mw(0.007, 0.0025))) * sc * 0.85)


def phone_heap(cv, x0, x1, base, top, n, cols=('#26282e', '#3a3c44', '#8a8e96', '#1a1c20', '#5a5048'), sz=0.07):
    """A heap of old phones, drawn in a few layers (one solid per layer: cheap in splashes)."""
    rng = cv.rng
    layers = 4
    for L in range(layers):
        ms, scr = [], []
        for i in range(n // layers):
            t = rng.random()
            x = x0 + (x1 - x0) * t
            hump = 1 - (2 * t - 1) ** 2
            y = base - (base - top) * hump * (0.25 + 0.75 * (L + rng.random()) / layers)
            w = sz * (0.45 + 0.25 * rng.random())
            h = w * (1.7 + 0.5 * rng.random())
            a = rng.random() * 180
            ms.append(phone_m(x, y, w, h, a))
            scr.append(rot(rrect(x - w * 0.38, y - h * 0.4, x + w * 0.38, y + h * 0.4, w * 0.06), a, x, y))
        col = cols[L % len(cols)]
        S(cv, union(*ms), col, bv=sz * 0.08, gl=0.5, sh=0.4, ol=0.6)
        D(cv, union(*scr), '#0c0e14', bv=0.002, gl=0.7)


def junk(cv, cx, cy, rx, ry, n, cols=JUNK, sz=0.022, sh=0.25):
    """Scattered rubbish: small irregular pieces in a few colours inside an ellipse."""
    rng = cv.rng
    groups = {c: [] for c in cols}
    for i in range(n):
        a = rng.random() * 2 * math.pi
        rr = math.sqrt(rng.random())
        x, y = cx + rx * rr * math.cos(a), cy + ry * rr * math.sin(a)
        s = sz * (0.5 + rng.random())
        k = int(rng.integers(3, 6))
        r0 = rng.random() * 6.28
        groups[cols[i % len(cols)]].append([(x + s * math.cos(r0 + 6.283 * j / k) * (0.6 + 0.6 * rng.random()),
                                             y + s * 0.7 * math.sin(r0 + 6.283 * j / k) * (0.6 + 0.6 * rng.random())) for j in range(k)])
    for c, ps in groups.items():
        if ps:
            S(cv, polys(ps), c, bv=0.003, gl=0.3, sh=sh, ol=0.5)


def medal(cv, cx, cy, r, col=GOLD, rim=True):
    """A plain medal: a polished disc (with a raised rim unless rim=False), no emblem."""
    S(cv, ell(cx, cy, r, r), rgrad(cx - r * 0.35, cy - r * 0.4, r * 1.7, lighten(col, 0.5), darken(col, 0.35)), bv=r * 0.22, gl=0.8, sh=0.45, ol=0.6)
    if rim:
        D(cv, ring(cx, cy, r * 0.80, r * 0.80, r * 0.05), darken(col, 0.18), bv=0.002)
    cv.add('#ffffff', ell(cx - r * 0.35, cy - r * 0.42, r * 0.26, r * 0.12) * 0.35)


def digger(cv, x, base, s, d=1, col='#e8b020', elbow=None, tip=None, bucket_ang=0.0, load=None):
    """A hydraulic excavator side-on: tracks, house and cab, boom, stick and bucket (tip = the bucket's pin)."""
    S(cv, rrect(x - s * 0.34, base - s * 0.13, x + s * 0.34, base, s * 0.065), '#2e2e30', bv=0.006, gl=0.25, sh=0.35)
    D(cv, ells([(x + k * s * 0.11, base - s * 0.065, s * 0.035, s * 0.035) for k in (-2, -1, 0, 1, 2)]), '#5a5a5e')
    hx0, hx1 = (x - s * 0.32, x + s * 0.16) if d > 0 else (x - s * 0.16, x + s * 0.32)
    S(cv, rect(hx0, base - s * 0.32, hx1, base - s * 0.13), col, bv=0.008, gl=0.35, sh=0.3)
    D(cv, rect(hx0, base - s * 0.20, hx1, base - s * 0.17), darken(col, 0.35))
    cx0, cx1 = sorted((x + d * s * 0.0, x + d * s * 0.17))
    S(cv, rect(cx0, base - s * 0.50, cx1, base - s * 0.31), col, bv=0.006, gl=0.35, sh=0.25)
    D(cv, rect(cx0 + s * 0.02, base - s * 0.47, cx1 - s * 0.02, base - s * 0.36), '#3a5468', gl=0.8)
    P0 = (x + d * s * 0.20, base - s * 0.30)
    elbow = elbow or (x + d * s * 0.62, base - s * 0.78)
    tip = tip or (x + d * s * 0.86, base - s * 0.36)
    thin(cv, line([(x + d * s * 0.16, base - s * 0.22), ((P0[0] + elbow[0]) / 2, (P0[1] + elbow[1]) / 2)], mw(0.012, 0.005)), '#c8ccd2', sh=0.1)
    S(cv, taper([P0, elbow], s * 0.10, s * 0.07), col, bv=0.008, gl=0.4, sh=0.3)
    S(cv, taper([elbow, tip], s * 0.07, s * 0.05), darken(col, 0.06), bv=0.006, gl=0.4, sh=0.3)
    loc = [(0, 0), (0.13, 0.02), (0.18, 0.12), (0.13, 0.22), (-0.02, 0.17)]
    pts = tp([(d * px, py) for px, py in loc], tip[0], tip[1], s, bucket_ang)
    S(cv, poly(pts), '#4a4a4e', bv=0.006, gl=0.35, sh=0.3)
    if load:
        mx = sum(p[0] for p in pts) / len(pts)
        my = sum(p[1] for p in pts) / len(pts)
        junk(cv, mx, my - s * 0.05, s * 0.09, s * 0.05, 10, sz=s * 0.03, sh=0.1)
    return pts


def conveyor(cv, p0, p1, w, base=None, belt='#2a2a2e', frame='#8a8e96', legs=4):
    """A belt conveyor from p0 to p1: frame, belt, legs down to base."""
    if base is not None:
        segs = []
        for t in np.linspace(0.1, 0.9, legs):
            x, y = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t
            segs.append(((x, y), (x, base)))
        thin(cv, lines(segs, mw(0.012, 0.004)), frame, sh=0.2)
    S(cv, line([p0, p1], w), frame, bv=0.004, gl=0.4, sh=0.35, ol=0.55)
    D(cv, line([(p0[0], p0[1] - w * 0.2), (p1[0], p1[1] - w * 0.2)], w * 0.55), belt, bv=0.002)


def osprey(cv, x, y, s, col='#4a3a30'):
    """A soaring osprey seen from below: kinked wings (a shallow M), pale body."""
    thin(cv, union(taper([(x - s, y - s * 0.05), (x - s * 0.5, y - s * 0.32), (x, y)], mw(0.008, 0.003), s * 0.18),
                   taper([(x + s, y - s * 0.05), (x + s * 0.5, y - s * 0.32), (x, y)], mw(0.008, 0.003), s * 0.18)), col, sh=0, ol=0.3)
    cv.over('#e8e4dc', ell(x, y + s * 0.04, s * 0.09, s * 0.16))


# ===================================================================================== technologies
@tech('atomic')
def hz_tech_urban_mining(cv):
    """A cracked phone spilling its metals; a horseshoe magnet pulls the steel bits out of the gold and copper."""
    S(cv, ell(0.48, 0.80, 0.40, 0.085), vgrad('#5a5e66', '#1e2024', 0.71, 0.89), bv=0.02, gl=0.4, sh=0.4)
    D(cv, ell(0.48, 0.79, 0.34, 0.06), '#2a2d33', depth=-1)
    # phone in two pieces, split along a jagged line
    cx, cy, w, h, a = 0.34, 0.54, 0.24, 0.42, -28
    jag = [(-0.2, 0.62), (0.22, 0.50), (0.30, 0.56), (0.40, 0.47), (0.48, 0.52), (0.9, 0.38)]
    upper = poly([(-0.2, -0.2)] + jag + [(0.9, -0.2)])
    whole = phone_m(cx, cy, w, h, a)
    low = whole * (1 - upper)
    S(cv, shift(low, 0.05, 0.05), '#2e3036', bv=0.02, gl=0.5, sh=0.4, ol=0.6)
    D(cv, shift(low * rot(rrect(cx - w * 0.4, cy - h * 0.43, cx + w * 0.4, cy + h * 0.43, 0.02), a, cx, cy), 0.05, 0.05), '#0c1016', gl=0.7)
    # the green board showing in the break, gold and copper flakes pouring out
    D(cv, shift(line(jag, 0.03), 0.02, 0.03) * shift(whole, 0.03, 0.03), '#2a8a4a')
    rng = cv.rng
    fl = [(0.46 + 0.30 * rng.random(), 0.72 + 0.09 * rng.random()) for _ in range(16)] + \
         [(0.40 + 0.08 * rng.random(), 0.56 + 0.14 * rng.random()) for _ in range(5)]
    for i, (x, y) in enumerate(fl):
        s = 0.018 + 0.012 * rng.random()
        S(cv, rot(poly([(x - s, y), (x - s * 0.2, y - s * 0.6), (x + s, y - s * 0.2), (x + s * 0.3, y + s * 0.5)]), rng.random() * 90, x, y),
          ('#f0c840', '#d07838', '#f4d870')[i % 3], bv=0.004, gl=0.8, sh=0.3, ol=0.5)
    S(cv, upper * whole, '#34363c', bv=0.02, gl=0.55, sh=0.4, ol=0.6)
    sc = rot(rrect(cx - w * 0.4, cy - h * 0.43, cx + w * 0.4, cy + h * 0.43, 0.02), a, cx, cy)
    D(cv, upper * sc, '#0c1016', gl=0.7)
    o = (cx - 0.02, cy - 0.08)
    cv.over('#d8e4f0', lines([(o, (cx - 0.12, cy - 0.20)), (o, (cx + 0.10, cy - 0.16)), (o, (cx - 0.10, cy + 0.02))], mw(0.007, 0.0025)) * upper * sc * 0.85)
    # the magnet, steel slivers flying to its poles
    mx, my, r, mwd = 0.70, 0.20, 0.10, 0.065
    for (x, y, an) in ((0.62, 0.38, 30), (0.70, 0.44, -20), (0.80, 0.40, 60), (0.76, 0.50, 10)):
        S(cv, rot(rect(x - 0.022, y - 0.006, x + 0.022, y + 0.006), an, x, y), '#a8b0ba', bv=0.003, gl=0.7, sh=0.2, ol=0.5)
    body = union(arc(mx, my, r, r * 0.8, 180, 360, mwd), rect(mx - r - mwd / 2, my, mx - r + mwd / 2, my + 0.08),
                 rect(mx + r - mwd / 2, my, mx + r + mwd / 2, my + 0.08))
    S(cv, body, '#c8282a', bv=0.02, gl=0.6, sh=0.35, ol=0.6)
    S(cv, union(rect(mx - r - mwd / 2, my + 0.08, mx - r + mwd / 2, my + 0.125), rect(mx + r - mwd / 2, my + 0.08, mx + r + mwd / 2, my + 0.125)),
      '#dfe4ea', bv=0.012, gl=0.7, sh=0.2, ol=0.6)


@tech('transhuman', field='field')
def hz_tech_material_passports(cv):
    """A data card with a chip lying across a steel I-beam, a faint grid over both."""
    ibeam(cv, 0.12, 0.54, 0.26, 0.30, 0.50, -0.32, col='#6a88aa')
    cx, cy, a = 0.52, 0.42, 24
    R = (lambda m: rot(m, a, cx, cy))
    S(cv, R(rrect(cx - 0.20, cy - 0.12, cx + 0.20, cy + 0.12, 0.025)), vgrad('#ffffff', '#d8e0e8', cy - 0.12, cy + 0.12), bv=0.012, gl=0.6, sh=0.5, ol=0.6)
    D(cv, R(rect(cx - 0.20, cy + 0.04, cx + 0.20, cy + 0.085)), '#3aa84a', bv=0.003)
    D(cv, R(rrect(cx - 0.14, cy - 0.07, cx - 0.04, cy + 0.005, 0.012)), '#e8c048', bv=0.006, gl=0.8)
    cv.over('#8a6a20', R(lines([((cx - 0.14, cy - 0.032), (cx - 0.04, cy - 0.032)), ((cx - 0.09, cy - 0.07), (cx - 0.09, cy + 0.005))], mw(0.005, 0.002))) * 0.8)
    cv.over('#9aa8b8', R(lines([((cx + 0.0, cy - 0.06), (cx + 0.15, cy - 0.06)), ((cx + 0.0, cy - 0.02), (cx + 0.12, cy - 0.02))], mw(0.008, 0.003))) * 0.8)
    g = lines([((x, 0.08), (x, 0.92)) for x in np.arange(0.12, 0.9, 0.08)] + [((0.08, y), (0.92, y)) for y in np.arange(0.12, 0.9, 0.08)], mw(0.004, 0.0015))
    cv.add('#7ae0ff', g * 0.12)


@tech('transhuman', field='field')
def hz_tech_landfill_mining(cv):
    """A turning drum sieve (trommel) on an old mound; an excavator bucket lifts a scoop of old rubbish above it."""
    S(cv, poly([(0.04, 0.95), (0.06, 0.78), (0.24, 0.70), (0.52, 0.72), (0.80, 0.68), (0.96, 0.76), (0.96, 0.95)]), vgrad('#8a7a62', '#4a3e30', 0.68, 0.95), bv=0.02, gl=0.2, sh=0.3)
    junk(cv, 0.5, 0.82, 0.40, 0.08, 26, sz=0.016, sh=0.15)
    # the trommel: a long tilted mesh drum on a frame
    cx, cy, L, r, a = 0.58, 0.56, 0.56, 0.12, -10
    thin(cv, lines([((0.38, 0.62), (0.36, 0.76)), ((0.78, 0.58), (0.80, 0.74)), ((0.36, 0.70), (0.80, 0.68))], mw(0.016, 0.006)), '#5a5e66', sh=0.3)
    drum = rot(rect(cx - L / 2, cy - r, cx + L / 2, cy + r), a, cx, cy)
    S(cv, drum, vgrad('#e8b830', '#8a6a18', cy - r, cy + r), bv=0.03, gl=0.5, sh=0.4, ol=0.6)
    holes = ells([(cx - L / 2 + 0.05 + i * 0.045 + 0.0225 * (j % 2), cy - r * 0.7 + j * r * 0.35, 0.011, 0.011) for i in range(11) for j in range(5)])
    D(cv, rot(holes, a, cx, cy) * drum, '#2a2418', depth=-1)
    for t in (-0.42, 0.0, 0.42):
        D(cv, rot(rect(cx + t * L - 0.012, cy - r, cx + t * L + 0.012, cy + r), a, cx, cy), '#a8781a')
    ex, ey = cx + math.cos(math.radians(a)) * L / 2, cy - math.sin(math.radians(a)) * L / 2
    S(cv, ell(ex, ey, 0.04, r * 1.02), '#c89a28', bv=0.012, gl=0.4, sh=0.2)
    D(cv, ell(ex + 0.004, ey, 0.028, r * 0.8), '#1e1a12', depth=-1)
    junk(cv, ex + 0.04, ey + 0.10, 0.05, 0.05, 8, sz=0.016, sh=0.2)
    # the bucket above, coming in from the top left
    S(cv, taper([(-0.02, 0.06), (0.22, 0.22)], 0.07, 0.05), '#e8b020', bv=0.01, gl=0.4, sh=0.3)
    pts = [(0.16, 0.20), (0.36, 0.20), (0.40, 0.30), (0.34, 0.40), (0.18, 0.38)]
    S(cv, poly(pts), '#5a5a5e', bv=0.012, gl=0.4, sh=0.35)
    D(cv, lines([((0.34 + 0.012 * k, 0.40 - 0.03 * k), (0.38 + 0.012 * k, 0.43 - 0.03 * k)) for k in range(3)], mw(0.014, 0.005)), '#8a8a90')
    junk(cv, 0.26, 0.20, 0.10, 0.045, 16, sz=0.022, sh=0.2)


# ===================================================================================== Atomic buildings (Urban Mining)
@building('atomic', 'workshop')
def hz_scrap_sorting_hall(cv):
    """A round lifting magnet holding a tangle of steel scrap over the sorting belt."""
    cv.over(vgrad('#3a3834', '#5a5248', 0.0, 0.76), band(-1, 0.76))
    cv.over('#2a2a30', band(0.0, 0.10))
    thin(cv, lines([((x, 0.0), (x + 0.12, 0.10)) for x in np.arange(-0.1, 1.1, 0.24)] + [((XL, 0.10), (XR, 0.10))], mw(0.012, 0.004)), '#5a5048', sh=0.1)
    thin(cv, lines([((0.42, 0.0), (0.46, 0.22)), ((0.58, 0.0), (0.54, 0.22))], mw(0.014, 0.005)), '#4a4a50', sh=0.1)
    # the magnet: a thick disc seen a little from below
    S(cv, rect(0.22, 0.20, 0.78, 0.34), vgrad('#6a6e76', '#30333a', 0.20, 0.34), bv=0.01, gl=0.4, sh=0.4)
    S(cv, ell(0.50, 0.20, 0.28, 0.055), '#7a7e86', bv=0.01, gl=0.5, sh=0.2)
    D(cv, rect(0.22, 0.25, 0.78, 0.275), '#e07a2a')
    S(cv, ell(0.50, 0.34, 0.28, 0.05) * band(0.34, 9), '#3a3d44', bv=0.006, sh=0.0)
    cv.glow(ell(0.50, 0.38, 0.26, 0.03), '#5ac8ff', 0.06, 0.9)
    # the scrap tangle hanging from it
    rng = cv.rng
    segs = {'#b0602e': [], '#8a8e96': [], '#7a3a1e': []}
    for i in range(26):
        x, y = 0.50 + (rng.random() - 0.5) * 0.42, 0.46 + (rng.random() - 0.3) * 0.16
        L, an = 0.05 + 0.08 * rng.random(), rng.random() * math.pi
        segs[list(segs)[i % 3]].append(((x - L * math.cos(an), y - L * math.sin(an) * 0.6), (x + L * math.cos(an), y + L * math.sin(an) * 0.6)))
    for c, ss in segs.items():
        thin(cv, lines(ss, mw(0.018, 0.007)), c, sh=0.35, ol=0.55)
    # the belt below, more scrap riding on it
    S(cv, rect(XL, 0.76, XR, 0.84), '#4a4c52', bv=0.01, gl=0.3, sh=0.4)
    D(cv, rect(XL, 0.755, XR, 0.775), '#1e1e22')
    D(cv, ells([(x, 0.80, 0.018, 0.018) for x in np.arange(XMIN, XMAX, 0.08)]), '#8a8e96')
    thin(cv, lines([((x, 0.84), (x, 0.92)) for x in np.arange(XMIN + 0.04, XMAX, 0.24)], mw(0.016, 0.006)), '#3a3c42')
    junk(cv, 0.5, 0.735, 0.42, 0.025, 14, cols=('#b0602e', '#8a8e96', '#6a3a1e'), sz=0.02)


@building('atomic', 'lab')
def hz_electronics_dismantling_works(cv):
    """A circuit board held in a gloved hand; a screwdriver lifts a gold-plated chip off it."""
    cx, cy, a = 0.46, 0.58, 14
    R = (lambda m: rot(m, a, cx, cy))
    board = R(rrect(cx - 0.32, cy - 0.22, cx + 0.32, cy + 0.22, 0.02))
    S(cv, board, vgrad('#3aa05a', '#1a6a34', cy - 0.22, cy + 0.22), bv=0.012, gl=0.4, sh=0.45, ol=0.6)
    tr = [((cx - 0.28, cy - 0.15 + k * 0.06), (cx + 0.05, cy - 0.15 + k * 0.06)) for k in range(6)] + \
         [((cx + 0.05, cy - 0.15 + k * 0.06), (cx + 0.12, cy - 0.10 + k * 0.06)) for k in range(6)]
    cv.over('#d8b048', R(lines(tr, mw(0.006, 0.002))) * board * 0.7)
    for (x0, y0, x1, y1) in ((-0.22, -0.12, -0.06, 0.02), (-0.02, 0.06, 0.16, 0.16), (0.16, -0.16, 0.26, -0.06)):
        D(cv, R(rect(cx + x0, cy + y0, cx + x1, cy + y1)), '#1a1a1e', gl=0.4)
    D(cv, R(rect(cx + 0.13, cy - 0.02, cx + 0.22, cy + 0.04)), '#0e2a16', depth=-1)
    # the glove, holding the board's lower left edge
    gl_ = '#e2eaf2'
    S(cv, union(ell(0.16, 0.84, 0.10, 0.08), rrect(0.04, 0.80, 0.16, 0.98, 0.04)), gl_, bv=0.02, gl=0.4, sh=0.35)
    S(cv, rot(rrect(0.14, 0.70, 0.30, 0.76, 0.03), 18, 0.16, 0.74), gl_, bv=0.015, gl=0.4, sh=0.3)
    # screwdriver and the lifted chip
    tipx, tipy = 0.62, 0.42
    S(cv, rot(rect(tipx - 0.02, tipy - 0.10, tipx + 0.14, tipy + 0.0, soft=0.6), -18, tipx + 0.06, tipy - 0.05), '#e8c04a', bv=0.006, gl=0.9, sh=0.45, ol=0.6)
    cv.over('#a8802a', lines([((tipx + 0.04 + i * 0.016, tipy - 0.005), (tipx + 0.04 + i * 0.016, tipy + 0.01)) for i in range(5)], mw(0.006, 0.002)))
    thin(cv, line([(tipx, tipy), (0.80, 0.22)], mw(0.022, 0.008)), '#c8ccd4', sh=0.3, ol=0.55)
    S(cv, taper([(0.78, 0.24), (0.92, 0.08)], 0.07, 0.08), vgrad('#3a5aa8', '#1a2a5a', 0.08, 0.24), bv=0.02, gl=0.6, sh=0.4)


@building('atomic', 'interior')
def hz_community_repair_clinic(cv):
    """A workbench under a desk lamp: an opened toaster, a soldering iron in its stand, a spool of thread; tools on a pegboard."""
    S(cv, rect(0.08, 0.10, 0.92, 0.50), '#b89a6a', bv=0.006, gl=0.1, sh=0.2, ol=0.4)
    D(cv, ells([(x, y, 0.006, 0.006) for x in np.arange(0.12, 0.9, 0.05) for y in np.arange(0.14, 0.48, 0.05)]), '#6a5434', depth=-1)
    for (pts, c) in (([(0.16, 0.16), (0.16, 0.38)], '#8a8e96'), ([(0.24, 0.16), (0.28, 0.36)], '#c84a2a'), ([(0.86, 0.16), (0.86, 0.34)], '#3a5a9a')):
        thin(cv, line(pts, mw(0.02, 0.008)), c, sh=0.3)
    S(cv, ring(0.78, 0.24, 0.05, 0.05, mw(0.016, 0.006)), '#c87a38', bv=0.004, gl=0.5, sh=0.3)
    # the bench
    S(cv, rect(XL, 0.70, XR, 0.80), vgrad('#c08a50', '#7a5028', 0.70, 0.80), bv=0.01, gl=0.35, sh=0.4)
    cv.over('#5a3a1e', lines([((x, 0.71), (x + 0.2, 0.79)) for x in np.arange(XMIN, XMAX, 0.17)], mw(0.004, 0.0015)) * 0.3)
    # lamp: arm from the right, a warm pool of light on the toaster
    lightpool(cv, 0.40, 0.62, 0.45, '#ffd890', 0.45)
    thin(cv, line([(0.96, 0.70), (0.86, 0.36), (0.62, 0.22)], mw(0.016, 0.006)), '#3a3a40', sh=0.2)
    S(cv, poly([(0.54, 0.20), (0.66, 0.18), (0.70, 0.30), (0.52, 0.34)]), '#2a5a4a', bv=0.01, gl=0.5, sh=0.3)
    cv.glow(ell(0.60, 0.33, 0.06, 0.015), '#fff0c0', 0.03, 0.9)
    # the toaster, its cover lifted off and laid aside
    S(cv, rrect(0.16, 0.44, 0.52, 0.72, 0.03), vgrad('#f0f2f4', '#9aa0a8', 0.44, 0.72), bv=0.02, gl=0.8, sh=0.45, ol=0.6)
    D(cv, rect(0.20, 0.50, 0.48, 0.68), '#2a1e18', depth=-1)
    for x in (0.27, 0.34, 0.41):
        cv.glow(line([(x, 0.52), (x, 0.66)], mw(0.016, 0.006)), '#ff8a3a', 0.015, 0.6)
        cv.over('#e86a2a', lines([((x - 0.02, y), (x + 0.02, y + 0.01)) for y in np.arange(0.52, 0.66, 0.025)], mw(0.006, 0.002)))
    S(cv, rot(rrect(0.04, 0.62, 0.20, 0.70, 0.02), 12, 0.12, 0.66), '#d8dce2', bv=0.01, gl=0.8, sh=0.4)
    # soldering iron in its coil stand, a spool of cream thread
    thin(cv, ring(0.76, 0.62, 0.05, 0.02, mw(0.012, 0.004)), '#8a8e96', sh=0.2)
    thin(cv, lines([((0.72 + k * 0.016, 0.56 + k * 0.008), (0.72 + k * 0.016, 0.62 + k * 0.008)) for k in range(5)], mw(0.008, 0.003)), '#9aa0a8', sh=0.1)
    S(cv, taper([(0.86, 0.48), (0.66, 0.62)], 0.045, 0.03), '#3a3a40', bv=0.01, gl=0.6, sh=0.35)
    S(cv, line([(0.66, 0.62), (0.60, 0.66)], mw(0.014, 0.005)), '#d8a060', bv=0.003, gl=0.6, sh=0.2)
    cv.glow(ell(0.60, 0.66, 0.012, 0.012), '#ff6a2a', 0.02, 0.8)
    S(cv, rect(0.82, 0.62, 0.90, 0.70), '#b8864a', bv=0.006, gl=0.3, sh=0.35)
    S(cv, rect(0.83, 0.635, 0.89, 0.685), '#f0e4c4', bv=0.006, gl=0.4, sh=0.0)


def engine_block(cv, cx, base, w, h, col, worn=False):
    """An engine block in three-quarter view: four bores on the deck, bolt bosses on the side, a sump below."""
    ex, ey = w * 0.30, -h * 0.40
    x0, x1, top = cx - w / 2, cx + w / 2, base - h
    S(cv, poly([(x0 + w * 0.08, base - h * 0.15), (x1 - w * 0.06, base - h * 0.15), (x1 - w * 0.12, base + h * 0.06), (x0 + w * 0.14, base + h * 0.06)]),
      darken(col, 0.2), bv=0.006, gl=0.3, sh=0.4)
    box3(cv, x0, top, x1, base - h * 0.15, ex, ey, col, bv=0.008, gl=0.6 if not worn else 0.15)
    bores = [(x0 + w * (0.16 + 0.22 * i) + ex * 0.5, top + ey * 0.5, w * 0.09, -ey * 0.30) for i in range(4)]
    D(cv, ells(bores), darken(col, 0.55), depth=-1)
    D(cv, ells([(x0 + w * (0.14 + 0.24 * i), top + h * 0.40, w * 0.045, w * 0.045) for i in range(4)]), lighten(col, 0.1))
    if worn:
        specks(cv, rect(x0, top + ey, x1 + ex, base), 40, 0.008, '#5a2a12', 0.8)
        cv.over('#c8702a', rect(x0, top + h * 0.6, x1, base - h * 0.15) * blur((noise(cv.rng, 20, 2) > 0.55).astype(float), 0.004) * 0.6)
    else:
        cv.add('#ffffff', poly([(x0 + w * 0.05, top + h * 0.05), (x0 + w * 0.25, top + h * 0.05), (x0 + w * 0.10, base - h * 0.2), (x0 + w * 0.02, base - h * 0.2)]) * 0.25)


@building('atomic', 'lab')
def hz_remanufacturing_plant(cv):
    """A worn, rusty engine block on the floor beside the same block rebuilt, gleaming on its stand."""
    cv.over(vgrad('#c8d8e8', '#8aa0b8', 0.0, 0.76), band(-1, 0.765))
    D(cv, rect(XL, 0.40, XR, 0.44), '#3a6aa8')
    engine_block(cv, 0.24, 0.86, 0.26, 0.24, '#8a5a3a', worn=True)
    thin(cv, lines([((0.68, 0.62), (0.68, 0.88)), ((0.56, 0.90), (0.82, 0.90)), ((0.60, 0.62), (0.76, 0.62))], mw(0.026, 0.01)), '#2a5aa8', sh=0.35)
    engine_block(cv, 0.64, 0.60, 0.34, 0.30, '#c8d0da')
    cv.glow(ell(0.70, 0.16, 0.20, 0.02), '#ffffff', 0.03, 0.5)


@building('atomic', 'town', tod='day', horizon=0.70)
def hz_demolition_audit_office(cv):
    """An old brick wall half taken down: a checklist on a clipboard pinned to it, the saved bricks stacked below."""
    top = [(0.08, 0.20), (0.22, 0.20), (0.22, 0.26), (0.36, 0.26), (0.36, 0.34), (0.50, 0.34), (0.50, 0.44), (0.62, 0.44), (0.62, 0.54),
           (0.74, 0.54), (0.74, 0.62), (0.92, 0.62)]
    wall = poly(top + [(0.92, 0.84), (0.08, 0.84)])
    S(cv, wall, vgrad('#b8583a', '#7a3424', 0.2, 0.84), bv=0.01, gl=0.15, sh=0.4)
    segs = [((0.08, y), (0.92, y)) for y in np.arange(0.23, 0.84, 0.03)]
    for j, y in enumerate(np.arange(0.20, 0.84, 0.03)):
        segs += [((x, y), (x, y + 0.03)) for x in np.arange(0.08 + 0.03 * (j % 2), 0.92, 0.06)]
    cv.over('#d8c8b0', lines(segs, mw(0.005, 0.002)) * wall * 0.5)
    # the clipboard
    cx, cy = 0.29, 0.50
    R = (lambda m: rot(m, 5, cx, cy))
    S(cv, R(rrect(cx - 0.13, cy - 0.17, cx + 0.13, cy + 0.17, 0.015)), '#a87a48', bv=0.01, gl=0.3, sh=0.45)
    S(cv, R(rect(cx - 0.10, cy - 0.13, cx + 0.10, cy + 0.15)), '#f6f4ee', bv=0.004, gl=0.2, sh=0.15)
    S(cv, R(rrect(cx - 0.05, cy - 0.19, cx + 0.05, cy - 0.12, 0.01)), '#b8bcc4', bv=0.006, gl=0.8, sh=0.3)
    for k in range(4):
        y = cy - 0.08 + k * 0.06
        D(cv, R(rect(cx - 0.08, y - 0.015, cx - 0.05, y + 0.015)), '#ffffff', bv=0.002, ol=0.6)
        cv.over('#7a8a9a', R(line([(cx - 0.03, y), (cx + 0.08, y)], mw(0.008, 0.003))) * 0.8)
        if k < 3:
            cv.over('#2a8a3a', R(line([(cx - 0.085, y - 0.002), (cx - 0.07, y + 0.012), (cx - 0.045, y - 0.022)], mw(0.008, 0.003))))
    # pallets of cleaned bricks
    for (x0, x1, base, n) in ((0.58, 0.80, 0.92, 5), (0.80, 0.96, 0.90, 4)):
        S(cv, rect(x0, base - 0.03, x1, base), '#a88a5a', bv=0.004, gl=0.2, sh=0.4)
        stack = rect(x0 + 0.01, base - 0.03 - n * 0.035, x1 - 0.01, base - 0.03)
        S(cv, stack, '#b85a3a', bv=0.008, gl=0.25, sh=0.4)
        cv.over('#e8d8c0', lines([((x0 + 0.01, base - 0.03 - k * 0.035), (x1 - 0.01, base - 0.03 - k * 0.035)) for k in range(1, n)] +
                             [((x, base - 0.03 - (k + 1) * 0.035), (x, base - 0.03 - k * 0.035)) for k in range(n)
                              for x in np.arange(x0 + 0.04 + 0.025 * (k % 2), x1 - 0.02, 0.05)], mw(0.005, 0.002)) * stack * 0.7)


# ===================================================================================== World Wonders
@wonder('atomic', 'hall', people='none')
def hz_tokyo_urban_mine_medals(cv):
    """2017-2019: medals cast from metal recovered from donated phones and small electronics; the collection was sorted
    in halls. Icon: a plain gold medal on its ribbon on a heap of old phones. Splash: the sorting tables of a sports
    hall, and the three plain medals on a dark cloth in front."""
    if ICON:
        cv.fill(vgrad('#2a2630', '#0c0a10', 0.0, 1.0))
        cv.add('#ffe0a0', blur(ell(0.5, 0.42, 0.40, 0.30), 0.08) * 0.25)
        phone_heap(cv, 0.0, 1.0, 1.0, 0.62, 28, cols=('#4a4c54', '#6a6e78', '#a8acb4', '#3a3c44', '#7a6a5a'), sz=0.12)
        S(cv, poly([(0.36, 0.04), (0.50, 0.04), (0.56, 0.36), (0.48, 0.36)]), vgrad('#d02838', '#8a1420', 0.0, 0.36), bv=0.01, gl=0.3, sh=0.3)
        S(cv, poly([(0.66, 0.04), (0.80, 0.04), (0.62, 0.36), (0.54, 0.36)]), vgrad('#b01e2c', '#701018', 0.0, 0.36), bv=0.01, gl=0.3, sh=0.3)
        S(cv, rrect(0.53, 0.33, 0.63, 0.39, 0.01), '#c8a038', bv=0.006, gl=0.7, sh=0.3)
        medal(cv, 0.58, 0.56, 0.20, '#e8b830')
        return
    # the sports hall: a pale wall with high windows, a light-wood floor, rows of lights
    LIGHT = ('#7a7e88', '#a8acb6', '#d0d4dc', '#8a8e98', '#b8a898')
    cv.fill(vgrad('#f4f2ea', '#d8d4c8', 0.0, 0.58))
    cv.over('#8a8a92', band(-1, 0.06))
    for x in np.arange(XMIN + 0.05, XMAX, 0.22):
        S(cv, rect(x, 0.10, x + 0.15, 0.28), vgrad('#e0f0fa', '#a8cce4', 0.10, 0.28), bv=0.004, gl=0.5, sh=0.15, ol=0.4)
        cv.glow(ell(x + 0.075, 0.075, 0.03, 0.008), '#fffbe8', 0.03, 0.8)
    cv.add('#fff8e0', blur(band(0.10, 0.30), 0.05) * 0.15)
    cv.over(vgrad('#ecc898', '#c89a62', 0.58, 1.0), band(0.58, 1.02))
    cv.over('#a87a48', lines([((x, 0.58), (0.5 + (x - 0.5) * 2.4, 1.02)) for x in np.arange(XMIN, XMAX, 0.07)], 0.0015) * 0.25)
    # volunteers sorting at long tables heaped with old phones
    coats = ['#2a6ab0', '#2a8a6a', '#c86a2a', '#2a6ab0', '#6a4a9a']
    for i, x in enumerate(np.arange(XMIN + 0.08, XMAX - 0.05, 0.16)):
        figure(cv, x, 0.70, 0.26, d=1 if i % 2 else -1, pose='work', coat=coats[i % len(coats)], legs='#2a2a30', skin=SKINS[i % 3], hat='hair')
    S(cv, rect(XL, 0.56, XR, 0.60), '#f4f2ec', bv=0.004, gl=0.3, sh=0.3)
    S(cv, rect(XL, 0.60, XR, 0.66), '#d8d2c4', bv=0.004, gl=0.1, sh=0.25)
    for (a, b) in ((XMIN + 0.02, -0.02), (0.04, 0.46), (0.54, 0.96), (1.02, XMAX - 0.02)):
        phone_heap(cv, a, b, 0.575, 0.49, 20, cols=LIGHT, sz=0.045)
    # collection boxes of donated phones in front, left and right
    for x in (-0.16, 0.06, 0.94, 1.16):
        w, top, base = 0.17, 0.76, 0.98
        S(cv, rect(x - w / 2, top, x + w / 2, base), vgrad('#ffffff', '#d8dcd8', top, base), bv=0.01, gl=0.4, sh=0.4)
        D(cv, rect(x - w / 2, top + 0.10, x + w / 2, top + 0.14), '#2a9a5a')
        D(cv, rect(x - w * 0.3, top + 0.03, x + w * 0.3, top + 0.05), '#3a3c44', depth=-1)
        phone_heap(cv, x - w / 2 + 0.01, x + w / 2 - 0.01, top + 0.01, top - 0.07, 12, cols=LIGHT, sz=0.05)
    # the stand: a pale wooden bar on two posts, the three plain medals hanging on short ribbons
    S(cv, rect(0.20, 0.92, 0.80, 1.02), vgrad('#e8d0a8', '#b8946a', 0.92, 1.02), bv=0.01, gl=0.3, sh=0.4)
    for x in (0.23, 0.77):
        S(cv, rect(x - 0.012, 0.66, x + 0.012, 0.92), '#c8a878', bv=0.004, gl=0.4, sh=0.3)
    S(cv, rect(0.21, 0.65, 0.79, 0.675), '#d8b888', bv=0.004, gl=0.5, sh=0.35)
    for (x, c) in ((0.34, '#d0d4dc'), (0.50, '#f0c040'), (0.66, '#d08a50')):
        S(cv, poly([(x - 0.035, 0.675), (x + 0.035, 0.675), (x + 0.012, 0.75), (x - 0.012, 0.75)]), '#2a5aa8', bv=0.004, gl=0.3, sh=0.25)
        medal(cv, x, 0.81, 0.07, c, rim=False)

@wonder('information', 'meadow', tod='day', horizon=0.50, people='none', clouds=0.15)
def hz_freshkills_park(cv):
    """Freshkills Park, Staten Island: the capped mounds of the old Fresh Kills landfill turned to grassland, paths and
    a timber bird tower; tidal creeks with ospreys; Manhattan's towers far off."""
    cv.over(vgrad('#8ab8e0', '#f4dcaa', 0.0, 0.50), band(-1, 0.505))
    cv.add('#fff0c8', blur(ell(0.92, 0.46, 0.22, 0.10), 0.06) * 0.5)
    rng = cv.rng
    # far towers
    m = Z()
    for x in np.arange(0.56 if ICON else 0.40, 0.92 if ICON else 1.12, 0.022):
        h = 0.02 + 0.07 * rng.random() ** 2
        m = union(m, rect(x, 0.50 - h, x + 0.014, 0.51))
    cv.over('#8a9ab0', m * 0.6)
    # the mounds: broad, smooth, grassy
    for (y0, amp, ph, c1, c2) in ((0.50, 0.08, 0.3, '#a8b878', '#8aa058'), (0.58, 0.12, 1.7, '#9ab460', '#6a8a3a'), (0.70, 0.10, 3.1, '#c8b860', '#8a9a3a')):
        xs = np.linspace(XL, XR, 60)
        pts = [(x, y0 - amp * (0.5 + 0.5 * math.sin(x * 3.2 + ph)) ** 1.6) for x in xs]
        mm = poly(pts + [(XR, 1.05), (XL, 1.05)])
        S(cv, mm, vgrad(c1, c2, y0 - amp, 1.0), bv=0.02, gl=0.15, sh=0.15, ol=0.25)
        tex(cv, mm, 0.10, 40)
    # the winding path
    path = bez3((0.08, 1.02), (0.40, 0.88), (0.10, 0.74), (0.42, 0.62), 30)
    S(cv, taper(path, 0.05, 0.012), '#e8dcc0', bv=0.004, gl=0.2, sh=0.1, ol=0.3)
    # the creek through the marsh
    creek = bez3((XR, 0.86), (0.90, 0.80), (0.70, 0.98), (0.48, 1.04), 30)
    S(cv, taper(creek, 0.05, 0.08), vgrad('#a8d0e8', '#4a88b8', 0.8, 1.0), bv=0.006, gl=0.6, sh=0.0, ol=0.3)
    grass(cv, 0.88, 0.98, '#8a8a3a', n=30, h=0.05, x0=0.52, x1=XMAX)
    # the bird tower: timber legs, braces, a roofed platform
    tx, base, h = 0.30, 0.64, 0.38
    legs = [(tx - 0.07, base), (tx - 0.04, base - h)], [(tx + 0.07, base), (tx + 0.04, base - h)]
    br = [((tx - 0.065, base - h * k / 4), (tx + 0.055, base - h * (k + 1) / 4)) for k in range(3)] + \
         [((tx + 0.065, base - h * k / 4), (tx - 0.055, base - h * (k + 1) / 4)) for k in range(3)]
    thin(cv, lines(br, mw(0.008, 0.003)), '#7a5a3a', sh=0.2)
    for L_ in legs:
        S(cv, line(L_, mw(0.018, 0.007)), '#8a6440', bv=0.004, gl=0.3, sh=0.3)
    S(cv, rect(tx - 0.08, base - h - 0.02, tx + 0.08, base - h + 0.01), '#9a7048', bv=0.004, gl=0.3, sh=0.3)
    thin(cv, lines([((tx - 0.075, base - h - 0.02), (tx - 0.075, base - h - 0.07)), ((tx + 0.075, base - h - 0.02), (tx + 0.075, base - h - 0.07))], mw(0.008, 0.003)), '#7a5a3a')
    S(cv, poly([(tx - 0.10, base - h - 0.07), (tx + 0.10, base - h - 0.07), (tx + 0.06, base - h - 0.12), (tx - 0.06, base - h - 0.12)]), '#6a4a30', bv=0.004, gl=0.3, sh=0.3)
    osprey(cv, 0.66, 0.18, 0.06)
    osprey(cv, 0.80, 0.28, 0.04)
    if not ICON:
        osprey(cv, -0.10, 0.22, 0.05)
        osprey(cv, 1.10, 0.14, 0.045)
        for x in (-0.16, 1.06):
            figure(cv, x, 0.90, 0.16, d=1, pose='walk', coat='#c84a3a', legs='#3a3a40', skin=SKINS[1], hat='hair')


# ===================================================================================== Transhuman buildings
@building('transhuman', 'workshop')
def hz_materials_recovery_works(cv):
    """A sorting line: aluminium, copper and glass ride in their own lanes under a gantry of scanning lights."""
    cv.fill(vgrad('#1c2430', '#0a0e14', 0.0, 1.0))
    nl, nr, fl, fr, ny, fy = 0.02, 0.98, 0.50, 0.70, 0.98, 0.34
    belt = poly([(nl, ny), (nr, ny), (fr, fy), (fl, fy)])
    S(cv, poly([(nl - 0.02, ny + 0.04), (nr + 0.02, ny + 0.04), (fr + 0.01, fy), (fl - 0.01, fy)]), '#4a5058', bv=0.006, gl=0.3, sh=0.3)
    S(cv, belt, vgrad('#2a2e34', '#3a4048', fy, ny), bv=0.004, gl=0.2, sh=0.0)
    for t in (1 / 3, 2 / 3):
        cv.over('#6a7078', line([(nl + (nr - nl) * t, ny), (fl + (fr - fl) * t, fy)], mw(0.006, 0.002)) * 0.8)
    rng = cv.rng
    for i in range(24):
        d_ = 0.15 + 0.85 * rng.random() ** 0.7
        y = fy + (ny - fy) * d_
        sc = 0.3 + 0.7 * d_
        lane = i % 3
        x = (fl + (nl - fl) * d_) + ((fr + (nr - fr) * d_) - (fl + (nl - fl) * d_)) * (lane + 0.5) / 3 + (rng.random() - 0.5) * 0.06 * sc
        s = 0.10 * sc
        if lane == 0:
            S(cv, rrect(x - s * 0.5, y - s * 0.4, x + s * 0.5, y + s * 0.4, s * 0.2), vgrad('#f4f6f8', '#8a9098', y - s, y + s), bv=s * 0.2, gl=0.9, sh=0.3)
        elif lane == 1:
            S(cv, ring(x, y, s * 0.45, s * 0.3, s * 0.22), '#d8803a', bv=s * 0.1, gl=0.8, sh=0.3)
        else:
            S(cv, poly([(x - s * 0.5, y + s * 0.3), (x - s * 0.1, y - s * 0.5), (x + s * 0.5, y + s * 0.2)]), '#6ad0b0', bv=s * 0.1, gl=0.9, sh=0.2)
    # the scanning gantry
    S(cv, rect(0.08, 0.18, 0.92, 0.24), '#5a6068', bv=0.006, gl=0.4, sh=0.35)
    thin(cv, lines([((0.10, 0.24), (0.10, 0.98)), ((0.90, 0.24), (0.90, 0.98))], mw(0.022, 0.008)), '#4a5058', sh=0.3)
    for x in (0.30, 0.50, 0.70):
        cv.add('#5af0ff', blur(poly([(x - 0.02, 0.24), (x + 0.02, 0.24), (x + 0.10 + (x - 0.5) * 0.3, 0.72), (x - 0.10 + (x - 0.5) * 0.3, 0.72)]), 0.02) * 0.22)
        S(cv, rect(x - 0.04, 0.22, x + 0.04, 0.27), '#2a2e34', bv=0.004, gl=0.4, sh=0.2)
        cv.glow(rect(x - 0.03, 0.26, x + 0.03, 0.275), '#7af8ff', 0.02, 0.9)


@building('transhuman', 'interior')
def hz_material_passport_registry(cv):
    """A tall cabinet of glowing index drawers; each front bears the small drawing of a beam, a window or a pipe."""
    cv.fill(vgrad('#1a2438', '#0c1220', 0.0, 0.80))
    cv.over(vgrad('#2a2420', '#120e0c', 0.80, 1.0), band(0.80, 1.02))
    x0, x1, y0, y1 = 0.18, 0.76, 0.10, 0.88
    box3(cv, x0, y0, x1, y1, 0.08, -0.05, '#5a3a22', top='#7a5434', side='#3a2414', bv=0.01, gl=0.4)
    cols, rows = 3, 5
    gw, gh = (x1 - x0 - 0.04) / cols, (y1 - y0 - 0.04) / rows
    for i in range(cols):
        for j in range(rows):
            a, b = x0 + 0.02 + i * gw + 0.01, y0 + 0.02 + j * gh + 0.01
            c, d = a + gw - 0.02, b + gh - 0.02
            D(cv, rect(a, b, c, d), '#2a1a10', depth=-1)
            cv.glow(ring((a + c) / 2, (b + d) / 2, (c - a) / 2, (d - b) / 2, mw(0.008, 0.003)), '#ffb040', 0.012, 0.55)
            D(cv, rect(a + 0.012, b + 0.012, c - 0.012, d - 0.012), '#7a5232', gl=0.4)
            mx, my, s = (a + c) / 2, (b + d) / 2 - 0.01, (d - b) * 0.42
            k = (i + j) % 3
            if k == 0:
                pic = i_end(mx, my, s)
            elif k == 1:
                pic = union(ring(mx, my, s * 0.5, s * 0.5, mw(0.008, 0.003)) * 0, sub(rect(mx - s * 0.5, my - s * 0.5, mx + s * 0.5, my + s * 0.5),
                            union(rect(mx - s * 0.38, my - s * 0.38, mx - s * 0.06, my - s * 0.06), rect(mx + s * 0.06, my - s * 0.38, mx + s * 0.38, my - s * 0.06),
                                  rect(mx - s * 0.38, my + s * 0.06, mx - s * 0.06, my + s * 0.38), rect(mx + s * 0.06, my + s * 0.06, mx + s * 0.38, my + s * 0.38))))
            else:
                pic = line([(mx - s * 0.5, my - s * 0.35), (mx + s * 0.2, my - s * 0.35), (mx + s * 0.2, my + s * 0.5)], s * 0.28)
            cv.over('#9ad8ff', pic * 0.9)
            S(cv, rrect(mx - 0.025, d - 0.028, mx + 0.025, d - 0.016, 0.005), '#d8b060', bv=0.003, gl=0.8, sh=0.2)


@building('transhuman', 'hall')
def hz_component_bank(cv):
    """A tall store of reclaimed parts: cantilever racks of steel beams (ends tagged in orange) and racked window frames."""
    cv.fill(vgrad('#c8ccd0', '#9aa0a6', 0.0, 0.80))
    for x in (0.30, 0.62):
        S(cv, rect(x, 0.04, x + 0.10, 0.22), vgrad('#e8f2fa', '#a8c0d4', 0.04, 0.22), bv=0.004, gl=0.5, sh=0.15, ol=0.4)
    cv.over(vgrad('#8a8e92', '#5a5e62', 0.80, 1.0), band(0.80, 1.02))
    # the beam rack: a column with arms, beam ends stacked on each arm
    S(cv, rect(0.08, 0.10, 0.13, 0.86), '#e07a2a', bv=0.008, gl=0.4, sh=0.4)
    for y in (0.34, 0.58, 0.82):
        S(cv, rect(0.08, y, 0.60, y + 0.025), '#e07a2a', bv=0.006, gl=0.4, sh=0.35)
        xs = np.arange(0.18, 0.56, 0.085)
        S(cv, union(*[i_end(x, y - 0.065, 0.12) for x in xs]), vgrad('#a8b2bc', '#5a6470', y - 0.13, y), bv=0.006, gl=0.6, sh=0.35)
        for x in xs[::2]:
            S(cv, rect(x - 0.012, y - 0.04, x + 0.012, y - 0.01), '#ff8a2a', bv=0.003, gl=0.5, sh=0.2)
    # racked window frames, leaning
    for k in range(4):
        x = 0.64 + k * 0.06
        f = rot(rect(x, 0.36, x + 0.16, 0.86), -6, x, 0.86)
        S(cv, f, '#f2f2ee', bv=0.006, gl=0.4, sh=0.4)
        D(cv, rot(rect(x + 0.02, 0.39, x + 0.14, 0.83), -6, x, 0.86), '#8ab8d8', gl=0.8)
        D(cv, rot(rect(x + 0.075, 0.39, x + 0.085, 0.83), -6, x, 0.86), '#f2f2ee')
    thin(cv, line([(0.62, 0.88), (0.96, 0.88)], mw(0.02, 0.008)), '#4a4e54', sh=0.3)


@building('transhuman', 'industrial', tod='day', horizon=0.26, clouds=0.1)
def hz_landfill_mine(cv):
    """An open pit cut into an old dump: banded walls of buried rubbish, an excavator dropping a bucketful onto the belt."""
    cv.over(vgrad('#cfe2f0', '#eef2f0', 0.0, 0.26), band(-1, 0.265))
    # terraced pit walls
    S(cv, band(0.26, 1.02), vgrad('#8a7a62', '#5a4a3a', 0.26, 1.0), bv=0.0, gl=0.0, sh=0.0, ol=0.0)
    steps = [(0.26, 0.04, 0.96), (0.40, 0.10, 0.90), (0.54, 0.16, 0.84), (0.68, 0.22, 0.78)]
    for (y, a, b) in steps:
        S(cv, poly([(a, y), (b, y), (b - 0.06, y + 0.14), (a + 0.06, y + 0.14)]), vgrad('#7a6a54', '#4a3c2e', y, y + 0.14), bv=0.006, gl=0.15, sh=0.3)
        cv.over('#3a2e24', poly([(a + 0.06, y + 0.14), (b - 0.06, y + 0.14), (b - 0.06, y + 0.15), (a + 0.06, y + 0.15)]) * 0.6)
        junk(cv, (a + b) / 2, y + 0.07, (b - a) / 2 - 0.05, 0.04, 22, sz=0.012, sh=0.1)
    S(cv, rect(0.28, 0.82, 0.72, 1.02), '#4a3e30', bv=0.004, gl=0.1, sh=0.0, ol=0.3)
    # the belt climbing out of the pit to the right
    conveyor(cv, (0.58, 0.70), (0.98, 0.28), 0.03, base=None)
    thin(cv, lines([((0.66, 0.62), (0.66, 0.82)), ((0.78, 0.49), (0.78, 0.70)), ((0.90, 0.37), (0.90, 0.56))], mw(0.014, 0.005)), '#6a6e76', sh=0.2)
    junk(cv, 0.76, 0.48, 0.12, 0.02, 10, sz=0.014, sh=0.1)
    # the excavator, bucket over the belt's tail
    pts = digger(cv, 0.30, 0.86, 0.46, d=1, col='#f0b818', elbow=(0.50, 0.38), tip=(0.62, 0.48), bucket_ang=-60)
    junk(cv, 0.62, 0.62, 0.03, 0.06, 8, sz=0.016, sh=0.15)


@building('transhuman', 'desert', tod='day', horizon=0.44, ground='#b8a888', clouds=0.1)
def hz_bioleaching_heap(cv):
    """A terraced heap of incinerator ash on a black liner: drip lines on every terrace, the blue-green pregnant liquor
    collecting in a lined pond at its foot."""
    S(cv, poly([(0.02, 0.80), (0.98, 0.80), (0.94, 0.70), (0.06, 0.70)]), '#141418', bv=0.004, gl=0.4, sh=0.3)
    tiers = [(0.72, 0.06, 0.94), (0.60, 0.14, 0.86), (0.48, 0.22, 0.78), (0.38, 0.30, 0.70)]
    for (y, a, b) in tiers:
        S(cv, poly([(a, y), (b, y), (b - 0.05, y - 0.10), (a + 0.05, y - 0.10)]), vgrad('#5a5a5e', '#2a2a2e', y - 0.10, y), bv=0.008, gl=0.2, sh=0.35)
        D(cv, rect(a + 0.05, y - 0.105, b - 0.05, y - 0.09), '#6a6a6e')
        thin(cv, line([(a + 0.06, y - 0.098), (b - 0.06, y - 0.098)], mw(0.008, 0.003)), '#1a1a1e', sh=0.0)
        cv.over('#5ad0c8', ells([(x, y - 0.06, 0.004, 0.01) for x in np.arange(a + 0.09, b - 0.06, 0.06)]) * 0.9)
    tex(cv, poly([(0.06, 0.72), (0.94, 0.72), (0.65, 0.28), (0.35, 0.28)]), 0.18, 50)
    thin(cv, line([(0.88, 0.34), (0.88, 0.62), (0.80, 0.62)], mw(0.014, 0.005)), '#e8e8ec', sh=0.2)
    # the pond
    S(cv, ell(0.66, 0.89, 0.27, 0.06), '#1a1a1e', bv=0.006, gl=0.3, sh=0.3)
    D(cv, ell(0.66, 0.89, 0.24, 0.045), '#2ab0a0', gl=0.9)
    cv.add('#ffffff', ell(0.58, 0.88, 0.08, 0.01) * 0.4)
    thin(cv, line([(0.80, 0.62), (0.80, 0.80), (0.74, 0.86)], mw(0.012, 0.004)), '#e8e8ec', sh=0.2)


# ===================================================================================== capstone
def seal_disc(cv, cx, cy, r):
    """The exchange's sign: a looping green arrow around a steel beam end and a gold gear wheel."""
    S(cv, ell(cx, cy, r, r), rgrad(cx - r * 0.3, cy - r * 0.3, r * 1.5, '#f6fbf4', '#c8dcc8'), bv=r * 0.08, gl=0.5, sh=0.4, ol=0.6)
    a0, a1 = 210, 500
    pts = [(cx + r * 0.76 * math.cos(math.radians(t)), cy + r * 0.76 * math.sin(math.radians(t))) for t in np.linspace(a0, a1, 40)]
    S(cv, line(pts, r * 0.13), '#2a9a3a', bv=r * 0.04, gl=0.5, sh=0.2, ol=0.5)
    ex_, ey_ = pts[-1]
    t = math.radians(a1)
    tx, ty = -math.sin(t), math.cos(t)
    nx_, ny_ = math.cos(t), math.sin(t)
    S(cv, poly([(ex_ + nx_ * r * 0.17, ey_ + ny_ * r * 0.17), (ex_ - nx_ * r * 0.17, ey_ - ny_ * r * 0.17), (ex_ + tx * r * 0.22, ey_ + ty * r * 0.22)]),
      '#2a9a3a', bv=r * 0.03, gl=0.5, sh=0.2, ol=0.5)
    S(cv, i_end(cx - r * 0.18, cy, r * 0.62), vgrad('#a8b4c0', '#5a6674', cy - r * 0.3, cy + r * 0.3), bv=r * 0.04, gl=0.6, sh=0.3)
    gear(cv, cx + r * 0.24, cy + r * 0.12, r * 0.44, col='#d8a830', teeth=9)


@wonder('transhuman', 'hall', national=True, people='none')
def hz_capstone_second_life_of_things(cv):
    """The Secondary Materials Exchange: a trading hall whose great screen bears the exchange's sign, desks of glowing
    terminals below; in the splash, screens of salvaged lots and a glass wall onto the stockyard, cranes lifting beams."""
    cv.fill(vgrad('#e8eef0', '#b8c4c8', 0.0, 0.74))
    cv.over(vgrad('#6a7074', '#3a3e42', 0.74, 1.0), band(0.74, 1.02))
    S(cv, rect(0.14, 0.08, 0.86, 0.60), '#1a2028', bv=0.01, gl=0.4, sh=0.4)
    cv.over(vgrad('#1e3a2e', '#0e1a16', 0.10, 0.58), rect(0.16, 0.10, 0.84, 0.58))
    seal_disc(cv, 0.50, 0.34, 0.20)
    if not ICON:
        # side screens: a lot of beams, a stack of window panes, copper coils
        for (x0, kind) in ((1.00, 'beam'), (1.13, 'coil')):
            S(cv, rect(x0, 0.12, x0 + 0.11, 0.40), '#1a2028', bv=0.006, gl=0.4, sh=0.35)
            cv.over('#10202a', rect(x0 + 0.01, 0.13, x0 + 0.10, 0.39))
            if kind == 'beam':
                cv.over('#9ab0c4', union(*[i_end(x0 + 0.03 + 0.03 * (k % 2), 0.18 + 0.06 * k, 0.04) for k in range(3)]))
            else:
                cv.over('#d8803a', union(*[ring(x0 + 0.055, 0.20 + 0.07 * k, 0.03, 0.02, 0.008) for k in range(3)]))
            cv.over('#5ad0a0', rect(x0 + 0.06, 0.34, x0 + 0.095, 0.36))
        # the glass wall onto the stockyard: cranes lifting beams onto a lorry
        S(cv, rect(XL, 0.06, -0.01, 0.74), '#4a5258', bv=0.006, gl=0.3, sh=0.3)
        cv.over(vgrad('#bcd8ec', '#e8ece4', 0.08, 0.74), rect(XL, 0.08, -0.03, 0.72))
        cv.over('#9aa088', rect(XL, 0.60, -0.03, 0.72))
        thin(cv, lines([((-0.20, 0.60), (-0.20, 0.16)), ((-0.24, 0.16), (-0.06, 0.16)), ((-0.10, 0.16), (-0.10, 0.36))], mw(0.01, 0.005)), '#e8a020', sh=0.1)
        S(cv, rect(-0.15, 0.36, -0.05, 0.38), '#6a7a8a', bv=0.003, gl=0.5, sh=0.2)
        S(cv, rect(-0.26, 0.54, -0.08, 0.60), '#d8dcd8', bv=0.004, gl=0.3, sh=0.2)
        S(cv, rect(-0.08, 0.52, -0.04, 0.60), '#2a6aa8', bv=0.004, gl=0.4, sh=0.2)
        thin(cv, lines([((x, 0.08), (x, 0.72)) for x in np.arange(XMIN + 0.10, -0.02, 0.10)], mw(0.008, 0.003)), '#4a5258', sh=0.0)
    # the trading desks: terminals glowing green, traders seated (splash)
    xs = np.arange(0.06, 0.95, 0.15) if ICON else np.arange(0.02, 1.25, 0.15)

    S(cv, rect(XL if not ICON else 0.04, 0.74, XR if not ICON else 0.96, 0.80), '#e8e8e4', bv=0.006, gl=0.4, sh=0.4)
    S(cv, rect(XL if not ICON else 0.04, 0.80, XR if not ICON else 0.96, 0.92), '#8a9298', bv=0.006, gl=0.2, sh=0.3)
    for x in xs:
        S(cv, rect(x, 0.64, x + 0.10, 0.74), '#22282e', bv=0.004, gl=0.4, sh=0.3)
        cv.glow(rect(x + 0.01, 0.65, x + 0.09, 0.725), '#5ae0a0', 0.01, 0.5)
        cv.over('#d8fff0', lines([((x + 0.02, y), (x + 0.07, y)) for y in (0.67, 0.69, 0.71)], mw(0.004, 0.0015)) * 0.6)
    if not ICON:
        for i, x in enumerate(xs[::2]):
            figure(cv, x + 0.05 + (0.15 if i % 2 else 0.0), 1.02, 0.40, d=-1 if i % 2 else 1, pose='sit', coat=('#2a3a5a', '#e8e4dc', '#5a5a62')[i % 3], legs='#2a2a30', skin=SKINS[i % 4], hat='hair')


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_nl', procs=4)
