"""Horizons round 8 "Crescendo" - painter r8-art-destiny-c: batches DK (the Chronicle) and DF (the Great Filters).

DK - the Chronicle, the memory of humankind kept for deep time: four technology emblems, the Hall of the Ages
(National Wonder, icon + splash), the two granted stations and the Epilogue reward (silver emblems), the finale The
Long Chronicle (World Wonder, icon + splash), eight ordinary buildings, four World Wonders and three projects (icon +
splash each) and seven chronicle events.

DF - the Great Filters: five technology emblems, six ordinary buildings, The Long Vigil (National Wonder, icon +
splash), the two markers of the offer and the twelve lessons (silver emblems), the offer and a warning + a trial
picture for each of the twelve crises. The Filters are serious, not lurid: the warning shows the sign that was read in
time, the trial shows people meeting it; no gore, no real disaster recreated.

No text, letters or digits anywhere (writing is strokes and ornament). The brief of hz_lesson_last_term asks for the
letter L of the Drake equation: it is drawn as a chalk hourglass (the lifetime term) circled in gold instead. The field
hospital of hz_df_pandemic carries a white-on-green first-aid cross, not the protected Red Cross emblem (no logos).

Render (from this folder):
    python icons_r8_destiny_c.py                    -> the 50 icons, sheets out/r8_destiny_c_icon_<n>.png
    PAINT_MODE=splash python icons_r8_destiny_c.py  -> the 10 splashes, sheets out/r8_destiny_c_splash_<n>.png
    PAINT_MODE=event  python icons_r8_destiny_c.py  -> the 32 event pictures, sheets out/r8_destiny_c_event_<n>.png
Scene ids after the module name render only those; `python icons_r8_destiny_c.py sheets` rebuilds the sheets.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
from icons_r2_ev import rects, lines, ells, polys, hmask, vmask, rmask, rim, bez, sag
from icons_r2_fw_a import lattice, globe, blade
from icons_r4_qa import rp, arcpts, ellp, cr, spoly, sline, partial, body, hd, sitting, helmet, astro, EXPR
from icons_r7_za import SK, person, cap, hand, scribble, candle, flamelet
from icons_r6_outbound import starfield, milkyway, sunstar, orb, lump, human, rotf
import kit_people as KP

EXPR.setdefault('worried', ('dot', 'worry', 'flat'))
EXPR.setdefault('still', ('closed', None, 'flat'))

ICONS = {}


def reg(f):
    ICONS[f.__name__] = f
    return f


ICON = (MODE == 'icon')
SPL = (MODE == 'splash')
EVT = (MODE == 'event')


# ============================================================== small helpers
def mw(i, o):
    """Mode-dependent size: icon value, or the value for the bigger canvases."""
    return i if ICON else o


def hexc(c):
    """A colour (array or string) as '#rrggbb' (the people helpers test colours for truth)."""
    a = np.clip(C(c), 0, 1)
    return '#%02x%02x%02x' % tuple(int(round(v * 255)) for v in a)


def OW():
    return 0.012 if ICON else 0.0055


def S(cv, m, col, bv=0.01, gl=0.25, sh=0.3, ol=0.5, ow=None, depth=1.0, grad=0.18):
    cv.shape(m, col, bevel=bv, depth=depth, gloss=gl, shadow=sh, outline=ol, ow=OW() if ow is None else ow, grad=grad)


def D(cv, m, col, bv=0.004, gl=0.2, ol=0.45, ow=None, grad=0.18):
    """A detail sitting on another shape: no drop shadow."""
    cv.shape(m, col, bevel=bv, gloss=gl, shadow=0, outline=ol, ow=OW() if ow is None else ow, grad=grad)


def field(cv, inner, outer, cx=0.5, cy=0.45, r=0.8, tex=0.12):
    """Calm graded backdrop for emblems."""
    cv.fill(rgrad(cx, cy, r, inner, outer, 0.9))
    n = noise(cv.rng, 6, 3)
    cv.img = np.clip(cv.img * (1 - tex / 2 + tex * n[..., None]), 0, 1)


def texture(cv, m, k=0.15, scale=40, octv=2):
    n = noise(cv.rng, scale, octv)
    cv.img = np.clip(cv.img * (1 + (m * k * (n - 0.5) * 2)[..., None]), 0, 1)


def carve(cv, m, col, a=0.85, d=None):
    """An incised line in stone: a dark groove with a lit lower lip."""
    d = d or mw(0.006, 0.003)
    cv.over(col, m * a)
    cv.add('#ffffff', np.clip(shift(m, d, d) - m, 0, 1) * 0.22)
    cv.mul(np.clip(shift(m, -d, -d) - m, 0, 1), 0.25)


def Tf(x, y, ang):
    """Local (u, v) -> picture point, rotated ang degrees clockwise on screen about (x, y)."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    return lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca)


def shade_by(cv, m, k):
    """Darken the pixels of mask m by factor k (0..1, may be an array)."""
    cv.img = cv.img * (1 - (np.clip(m, 0, 1) * k)[..., None])


def warm_light(cv, m, x, y, r, col='#ffcf80', a=0.45):
    """Wash the pixels of mask m with light from a source at (x, y)."""
    d = np.sqrt((XN - x) ** 2 + (YN - y) ** 2)
    cv.add(col, np.clip(m, 0, 1) * np.clip(1 - d / r, 0, 1) ** 1.5 * a)


def light_cone(cv, x0, y0, x1a, x1b, y1, col='#fff2c8', a=0.25, soft=0.02):
    """A soft beam from the point (x0, y0) widening to the segment x1a..x1b at y1."""
    m = blur(poly([(x0 - 0.004, y0), (x0 + 0.004, y0), (x1b, y1), (x1a, y1)]), soft)
    den = (y1 - y0) if abs(y1 - y0) > 1e-3 else 1e-3
    fade = np.clip(1 - (YN - y0) / den, 0, 1) * 0.7 + 0.3
    cv.add(col, m * fade * a)


def lp(cv, x, base, s, d=1, cloth='#6a5a4a', skin=None, lit=None, dark=0.0, **kw):
    """A person from icons_r7_za.person; optional night shading `dark` and a warm light source lit=(x, y, r, col)."""
    b = person(cv, x, base, s, d, cloth=cloth, skin=skin or SK['fair'], **kw)
    m = union(b['mask'], b['hm'])
    if dark:
        shade_by(cv, m, dark)
    if lit is not None:
        lx, ly, lr, lc = lit
        warm_light(cv, m, lx, ly, lr, lc, 0.5)
        hx, hy = b['head']
        dx, dy = lx - x, ly - (base - s * 0.55)
        L = math.hypot(dx, dy) or 1.0
        rim(cv, m, lc, dx / L, dy / L, 0.75, mw(0.008, 0.005))
    b['all'] = m
    return b


def suited(cv, x, base, s, d=1, lit=None, dark=0.0, suit='#e6e4dc', trim='#d8762a', **kw):
    """A person in a pressure suit with the helmet on."""
    b = person(cv, x, base, s, d, cloth=suit, legc=hexc(darken(suit, 0.06)), shoe='#7a7c84', sleeve=1.0, skin='#8a8f9a',
               expr='calm', hair='short', sw=0.3, hw=0.25, aw=0.085, lw=0.1, **kw)
    hx, hy = b['head']
    cv.shape(rect(x - s * 0.1, base - s * 0.6, x + s * 0.1, base - s * 0.55) * b['mask'], trim, bevel=0.002, shadow=0, outline=0.3, ow=0.004)
    hm = helmet(cv, hx, hy, b['hr'] * 1.45, d)
    m = union(b['mask'], hm)
    if dark:
        shade_by(cv, m, dark)
    if lit is not None:
        lx, ly, lr, lc = lit
        warm_light(cv, m, lx, ly, lr, lc, 0.5)
        dx, dy = lx - x, ly - (base - s * 0.55)
        L = math.hypot(dx, dy) or 1.0
        rim(cv, m, lc, dx / L, dy / L, 0.75, mw(0.008, 0.005))
    b['all'] = m
    return b


def page_lines(cv, m, x0, y0, x1, y1, rows, col='#6a5a40', a=0.5, w=None, rng=None):
    """Word-like strokes across a page (no letters)."""
    scribble(cv, x0, y0, x1, y1, rows, col, w or mw(0.006, 0.0025), a, rng or np.random.default_rng(7))


def open_book(cv, cx, cy, w, h, ang=0.0, cover='#7a2a22', pages='#f6eedc', edge='#d8b048', glow=0.0, lines_=True,
              bow=0.05, rng=None):
    """An open book seen from above at an angle: two bowed pages on a cover, gilt page edges. Returns the page mask."""
    P = Tf(cx, cy, ang)
    hw, hh = w / 2, h / 2
    cov = poly([P(-hw - w * 0.03, -hh - h * 0.04), P(0, -hh + h * 0.02), P(hw + w * 0.03, -hh - h * 0.04),
                P(hw + w * 0.03, hh + h * 0.05), P(0, hh + h * 0.1), P(-hw - w * 0.03, hh + h * 0.05)])
    S(cv, cov, cover, bv=mw(0.012, 0.006), gl=0.3, sh=0.35, ol=0.55)
    pm = Z()
    for sg in (-1, 1):
        stack = poly([P(0, -hh + h * 0.04), P(sg * hw, -hh - h * 0.02), P(sg * hw, hh + h * 0.02), P(0, hh + h * 0.08)])
        D(cv, stack, edge, bv=mw(0.008, 0.004), gl=0.6, ol=0.4)
        top = [P(0, -hh - h * 0.02)]
        for i in range(1, 9):
            t = i / 8.0
            top.append(P(sg * hw * 0.97 * t, -hh - h * 0.06 - bow * h * math.sin(t * math.pi) * 0.6))
        bot = []
        for i in range(8, 0, -1):
            t = i / 8.0
            bot.append(P(sg * hw * 0.97 * t, hh - h * 0.02 - bow * h * math.sin(t * math.pi) * 0.4))
        bot.append(P(0, hh + h * 0.03))
        pg = poly(top + bot)
        D(cv, pg, pages, bv=mw(0.02, 0.01), gl=0.15, ol=0.35)
        pm = union(pm, pg)
    cv.mul(blur(line([P(0, -hh), P(0, hh + h * 0.03)], mw(0.012, 0.006)), mw(0.006, 0.003)) * pm, 0.35)
    if lines_:
        lm = Z()
        for sg in (-1, 1):
            for k in range(6):
                v = -hh * 0.65 + k * h * 0.22
                lm = union(lm, line([P(sg * hw * 0.15, v), P(sg * hw * (0.82 if k < 5 else 0.5), v - h * 0.02)], mw(0.008, 0.0035), round_caps=False))
        cv.mul(lm * pm, 0.3)
    if glow:
        cv.glow(pm, '#ffe6a0', w * 0.25, glow)
        cv.add('#fff4d0', pm * glow * 0.35)
    return pm


def laurel(cv, cx, cy, r, col='#e8b832', n=7, lw=None):
    """A wreath of two laurel branches, open at the top."""
    lw = lw or r * 0.2
    for sg in (-1, 1):
        stem = [(cx + sg * r * math.sin(math.radians(a)), cy + r * math.cos(math.radians(a))) for a in np.linspace(10, 150, 16)]
        cv.shape(line(stem, r * 0.05), darken(col, 0.25), bevel=0.003, shadow=0.2, outline=0.4, ow=OW())
        for i in range(n):
            a = 20 + i * 125.0 / n
            ra = math.radians(a)
            px, py = cx + sg * r * math.sin(ra), cy + r * math.cos(ra)
            tang0 = math.degrees(math.atan2(-math.sin(ra), sg * math.cos(ra)))
            for side in (-1, 1):
                off = r * 0.13
                lx = px + side * off * math.sin(ra) * sg
                ly = py + side * off * math.cos(ra)
                tang = tang0 - 32 * side * sg
                cv.shape(ellp(lx, ly, lw * 0.9, lw * 0.42, tang), col, bevel=lw * 0.4, gloss=0.6, shadow=0.15, outline=0.45, ow=OW())


# ============================================================== DK technologies (azure emblems)
@reg
def hz_tech_deep_time_semiotics():
    """A tall rough granite marker stone carved with a screaming face and three pictographs."""
    cv = Canvas(8101)
    cv.fill(vgrad('#a8c4d8', '#f2e2c4', 0.0, 0.80))
    n = noise(cv.rng, 4, 3)
    cv.over('#ffffff', np.clip((n - 0.55) * 2.0, 0, 1) * 0.3 * (YN < 0.8))
    K.land(cv, '#b48a58', 0.80, haze_col='#f2e2c4', haze=0.35, rough=0.3)
    pts = [(0.26, 0.90), (0.285, 0.42), (0.30, 0.21), (0.355, 0.135), (0.43, 0.105), (0.51, 0.12), (0.59, 0.10),
           (0.665, 0.145), (0.70, 0.24), (0.715, 0.56), (0.74, 0.90)]
    stone = poly(pts)
    cv.mul(blur(shift(stone, 0.07, 0.0), 0.02) * (YN > 0.84) * (YN < 0.95), 0.45)
    S(cv, stone, vgrad('#b4b4ba', '#5c5c66', 0.1, 0.9), bv=0.07, gl=0.12, sh=0.3, ol=0.65)
    texture(cv, stone, 0.4, 80, 2)
    fx, fy = 0.50, 0.37
    rust = '#8e2a16'
    face = ring(fx, fy, 0.10, 0.125, 0.024)
    eyes = union(ellp(fx - 0.042, fy - 0.035, 0.024, 0.034, -15), ellp(fx + 0.042, fy - 0.035, 0.024, 0.034, 15))
    mouth = ell(fx, fy + 0.058, 0.032, 0.046)
    hands_ = union(line([(fx - 0.125, fy + 0.15), (fx - 0.11, fy + 0.03)], 0.022), line([(fx + 0.125, fy + 0.15), (fx + 0.11, fy + 0.03)], 0.022))
    carve(cv, union(face, eyes, mouth, hands_) * stone, rust)
    py = 0.70
    fig_ = union(ell(0.37, py - 0.06, 0.018), line([(0.37, py - 0.045), (0.37, py + 0.02)], 0.018),
                 line([(0.335, py - 0.03), (0.405, py - 0.01)], 0.016), line([(0.37, py + 0.02), (0.345, py + 0.07)], 0.016),
                 line([(0.37, py + 0.02), (0.395, py + 0.07)], 0.016))
    tre = sub(union(pie(0.50, py, 0.055, 240, 300), pie(0.50, py, 0.055, 0, 60), pie(0.50, py, 0.055, 120, 180)), ell(0.50, py, 0.018))
    tre = union(tre, ell(0.50, py, 0.01))
    tri = sub(poly([(0.63, py - 0.06), (0.685, py + 0.05), (0.575, py + 0.05)]), poly([(0.63, py - 0.025), (0.662, py + 0.033), (0.598, py + 0.033)]))
    carve(cv, union(fig_, tre, tri) * stone, rust)
    return fin(cv, 'azure')


@reg
def hz_tech_living_heritage():
    """A carved canoe paddle crossed with a weaver's shuttle trailing a bright thread, on a sunrise disc."""
    cv = Canvas(8102)
    field(cv, '#7a3420', '#1e0e0a', cy=0.5)
    cv.glow(ell(0.5, 0.5, 0.3), '#ffa040', 0.08, 0.55)
    S(cv, ell(0.5, 0.5, 0.31), rgrad(0.43, 0.40, 0.42, '#fff0b0', '#f08a1c'), bv=0.03, gl=0.3, sh=0.2, ol=0.3)
    K.rays(cv, 0.5, 0.5, '#fff2c0', 14, 0.12, 0.45)
    # paddle: blade lower left, grip upper right
    P = Tf(0.5, 0.5, -45)
    blade_m = spoly([P(-0.44, 0), P(-0.36, -0.075), P(-0.16, -0.085), P(-0.02, -0.03), P(-0.02, 0.03), P(-0.16, 0.085), P(-0.36, 0.075)], 5)
    shaft = line([P(-0.04, 0), P(0.37, 0)], 0.045)
    grip = line([P(0.37, -0.055), P(0.37, 0.055)], 0.05)
    S(cv, union(shaft, grip), '#7a4422', bv=0.014, gl=0.35, sh=0.35, ol=0.6)
    S(cv, blade_m, '#9a5a2e', bv=0.03, gl=0.3, sh=0.35, ol=0.6)
    chev = Z()
    for k in range(4):
        u = -0.36 + k * 0.08
        chev = union(chev, line([P(u - 0.035, -0.045), P(u, 0), P(u - 0.035, 0.045)], 0.013))
    carve(cv, chev * blade_m, '#3a1a0a', 0.8)
    # shuttle: upper left to lower right, with its thread
    Q = Tf(0.5, 0.5, 40)
    sh_m = spoly([Q(-0.30, 0), Q(-0.17, -0.065), Q(0.17, -0.065), Q(0.30, 0), Q(0.17, 0.065), Q(-0.17, 0.065)], 5)
    S(cv, sh_m, '#e0a862', bv=0.03, gl=0.55, sh=0.4, ol=0.6)
    well = spoly([Q(-0.1, -0.03), Q(0.1, -0.03), Q(0.1, 0.03), Q(-0.1, 0.03)], 3)
    D(cv, well, '#5a3018', bv=0.006, gl=0.2, ol=0.4)
    D(cv, rot(rrect(0.43, 0.482, 0.57, 0.518, 0.016), -40, 0.5, 0.5), '#ff5a24', bv=0.01, gl=0.5, ol=0.4)
    th = cr([(0.56, 0.53), (0.68, 0.66), (0.62, 0.80), (0.76, 0.86), (0.86, 0.74)], 8)
    tm = line(th, 0.02)
    cv.glow(tm, '#ff7a3a', 0.02, 0.5)
    S(cv, tm, '#ff5a24', bv=0.006, gl=0.6, sh=0.25, ol=0.45)
    return fin(cv, 'azure')


@reg
def hz_tech_millennial_institutions():
    """An hourglass whose frame is two crossed shrine roofs, gold sand running between them."""
    cv = Canvas(8103)
    field(cv, '#2c6a48', '#081e12', cy=0.5)
    cv.glow(ell(0.5, 0.5, 0.16), '#ffd870', 0.12, 0.3)
    wood, thatch = '#d8a868', '#6e5226'
    up = poly([(0.27, 0.235), (0.73, 0.235), (0.515, 0.495), (0.485, 0.495)])
    lo = poly([(0.485, 0.505), (0.515, 0.505), (0.73, 0.765), (0.27, 0.765)])
    glass = union(up, lo)
    cv.over('#bfe8dc', glass * 0.22)
    cv.over('#f2c040', up * (YN > 0.39))
    cv.over('#ffe48a', rect(0.494, 0.47, 0.506, 0.72))
    heap = spoly([(0.29, 0.765), (0.40, 0.72), (0.5, 0.675), (0.60, 0.72), (0.71, 0.765)], 4)
    S(cv, heap * lo, '#f2c040', bv=0.02, gl=0.4, sh=0, ol=0.3)
    cv.add('#ffffff', union(line([(0.33, 0.27), (0.45, 0.42)], 0.012), line([(0.34, 0.73), (0.40, 0.66)], 0.01)) * 0.45)
    # the crossed timbers (chigi) that make the hourglass sides
    xm = union(line([(0.19, 0.13), (0.81, 0.87)], 0.05), line([(0.81, 0.13), (0.19, 0.87)], 0.05))
    S(cv, xm, wood, bv=0.016, gl=0.4, sh=0.4, ol=0.6)
    # thatched roofs as the two caps
    for (y0, y1, sg) in ((0.165, 0.245, -1), (0.755, 0.835, 1)):
        rm = spoly([(0.15, y1 if sg < 0 else y0), (0.85, y1 if sg < 0 else y0), (0.80, y0 if sg < 0 else y1), (0.20, y0 if sg < 0 else y1)], 2)
        S(cv, rm, thatch, bv=0.03, gl=0.2, sh=0.35, ol=0.6)
        st = lines([((x, y0 + 0.008), (x + 0.01, y1 - 0.008)) for x in np.linspace(0.2, 0.78, 14)], 0.005)
        cv.mul(st * rm, 0.3)
        ridge = rect(0.24, (y0 - 0.025) if sg < 0 else y1, 0.76, y0 if sg < 0 else (y1 + 0.025))
        S(cv, ridge, wood, bv=0.008, gl=0.4, sh=0.2, ol=0.55)
        for x in (0.32, 0.44, 0.56, 0.68):
            yy = (y0 - 0.03) if sg < 0 else (y1 + 0.03)
            D(cv, ell(x, yy, 0.03, 0.017), '#e8bc7a', bv=0.008, gl=0.5, ol=0.5)
    return fin(cv, 'azure')


def skull_profile(cv, cx, cy, s, bone='#efe6d0', clay='#c4683a', clay_frac=True, look=1):
    """A human skull in profile facing right, the face half modelled over in sculptor's clay."""
    T = lambda u, v: (cx + u * s, cy + v * s)
    cran = ellp(*T(-0.06, -0.12), 0.48 * s, 0.42 * s, -8)
    face = poly([T(0.22, -0.30), T(0.36, -0.12), T(0.40, 0.02), T(0.47, 0.13), T(0.42, 0.20), T(0.43, 0.30), T(0.36, 0.33),
                 T(0.37, 0.42), T(0.30, 0.50), T(0.08, 0.50), T(-0.08, 0.32), T(-0.04, 0.10), T(0.1, 0.05)])
    sk = union(cran, face)
    S(cv, sk, bone, bv=s * 0.08, gl=0.35, sh=0.35, ol=0.6)
    orbit = ellp(*T(0.24, -0.02), 0.085 * s, 0.1 * s, 10)
    nasal = poly([T(0.38, 0.06), T(0.42, 0.17), T(0.35, 0.18)])
    ear = ell(*T(-0.1, 0.06), 0.03 * s)
    cv.over('#2a1e18', union(orbit, nasal, ear) * 0.9)
    cv.mul(arc(*T(0.05, 0.12), 0.18 * s, 0.06 * s, 200, 340, s * 0.025), 0.3)
    teeth = lines([(T(u, 0.26), T(u, 0.36)) for u in (0.24, 0.29, 0.34)], s * 0.018)
    cv.mul(teeth * sk, 0.4)
    if clay_frac:
        prof = [T(0.40, -0.10), T(0.42, 0.00), T(0.55, 0.13), T(0.51, 0.18), T(0.47, 0.20), T(0.50, 0.25), T(0.46, 0.28),
                T(0.49, 0.32), T(0.44, 0.36), T(0.46, 0.45), T(0.37, 0.53), T(0.20, 0.56), T(0.04, 0.52)]
        back = [(T(0.04 + 0.36 * t, 0.52 - 0.62 * t)[0] + 0.012 * s * math.sin(t * 19), T(0.04 + 0.36 * t, 0.52 - 0.62 * t)[1])
                for t in np.linspace(0.08, 0.92, 7)]
        cm = spoly(prof + back, 4)
        S(cv, cm, clay, bv=s * 0.06, gl=0.3, sh=0.25, ol=0.55)
        cv.mul(line([T(0.38, 0.30), T(0.47, 0.30)], s * 0.018) * cm, 0.45)
        cv.mul(arc(*T(0.36, 0.16), 0.08 * s, 0.05 * s, 100, 200, s * 0.02) * cm, 0.3)
        tm = lines([(T(0.3, 0.1), T(0.36, 0.06)), (T(0.18, 0.36), T(0.25, 0.4)), (T(0.28, 0.46), T(0.35, 0.47))], s * 0.012)
        cv.add('#ffffff', tm * cm * 0.25)
        return sk, cm
    return sk, None


@reg
def hz_tech_ancestral_reconstruction():
    """A skull in profile, half covered by a sculptor's clay face, a DNA strand curling behind."""
    cv = Canvas(8104)
    field(cv, '#20406a', '#060e20', cx=0.55, cy=0.45)
    cv.glow(ell(0.25, 0.5, 0.12, 0.36), '#5ad8ff', 0.08, 0.35)
    X.helix(cv, 0.24, 0.50, s=0.80, c1='#7ae8ff', c2='#2a9ad0', rung='#d0f6ff', ang=-14)
    skull_profile(cv, 0.52, 0.47, 0.62)
    return fin(cv, 'azure')


# ============================================================== Hall of the Ages (National Wonder)
HK, HE, HY = 0.4227, 1.0646, 0.50
AGES = ['#b8402a', '#da7a28', '#e6b830', '#5a9e3a', '#2a9a8c', '#3a6ac8', '#7a4ab4', '#b44a8a']


def hP(X_, Y_, Z_):
    return (0.5 + X_ * HK / Z_, HY + (HE - Y_) * HK / Z_)


def arch_path(a, s, n=28):
    pts = [(-a, 0.0), (-a, s)]
    for i in range(1, n):
        t = math.pi * i / n
        pts.append((-a * math.cos(t), s + a * math.sin(t)))
    pts += [(a, s), (a, 0.0)]
    return pts


def _hall_rib(cv, Z_, soff, a=1.0, t=0.22, s=1.2, dz=0.16, stone='#e6dcc6'):
    outer = [hP(x, y, Z_) for (x, y) in arch_path(a + t, s)]
    inner = [hP(x, y, Z_) for (x, y) in arch_path(a, s)]
    inner2 = [hP(x, y, Z_ + dz) for (x, y) in arch_path(a, s)]
    sm = poly(inner + inner2[::-1])
    lit = np.clip(1.15 - 0.12 * Z_, 0.6, 1.0)
    cv.shape(sm, lighten(soff, 0.08), bevel=0, gloss=0, shadow=0, outline=0.35, ow=OW() * 0.7, grad=0)
    fm = poly(outer + inner[::-1])
    k = 1.0 / (1 + 0.25 * (Z_ - 1))
    cv.shape(fm, mix(darken(stone, 0.3), stone, 0.4 + 0.6 * (1 - k)), bevel=mw(0.018, 0.012) * k, depth=1.2, gloss=0.25,
             shadow=0.3, outline=0.5, ow=OW(), grad=0.1)
    cv.add('#ffe2a8', np.clip(fm - shift(fm, 0.004 * k, 0.0), 0, 1) * 0.3)
    return fm


def _plinth(cv, X_, Zm, h=0.42, w=0.22, col='#d8cdb6'):
    sgn = 1 if X_ > 0 else -1
    fx = X_ - sgn * w
    side = poly([hP(fx, 0, Zm - w), hP(fx, h, Zm - w), hP(fx, h, Zm + w), hP(fx, 0, Zm + w)])
    front = poly([hP(X_ - w, 0, Zm - w), hP(X_ - w, h, Zm - w), hP(X_ + w, h, Zm - w), hP(X_ + w, 0, Zm - w)])
    top = poly([hP(X_ - w, h, Zm - w), hP(X_ + w, h, Zm - w), hP(X_ + w, h, Zm + w), hP(X_ - w, h, Zm + w)])
    cv.shape(side, darken(col, 0.08), bevel=0, gloss=0, shadow=0.3, outline=0.4, ow=OW())
    cv.shape(front, darken(col, 0.2), bevel=0.003, gloss=0.1, shadow=0, outline=0.4, ow=OW())
    cv.shape(top, lighten(col, 0.15), bevel=0, gloss=0, shadow=0, outline=0.35, ow=OW())
    return hP(X_, h, Zm)


def _exhibit(cv, kind, x, y, k):
    """One age's object standing on a plinth top at (x, y); k = picture units per world unit."""
    if kind == 'axe':
        m = spoly([(x, y - 0.30 * k), (x + 0.10 * k, y - 0.12 * k), (x + 0.08 * k, y - 0.02 * k), (x - 0.08 * k, y - 0.02 * k), (x - 0.10 * k, y - 0.12 * k)], 4)
        S(cv, m, '#8a7a66', bv=0.03 * k, gl=0.4, sh=0.3, ol=0.55)
        cv.mul(lines([((x - 0.06 * k, y - 0.08 * k), (x + 0.02 * k, y - 0.24 * k)), ((x + 0.05 * k, y - 0.06 * k), (x - 0.01 * k, y - 0.18 * k))], 0.004) * m, 0.35)
    elif kind == 'tablet':
        m = rot(rrect(x - 0.11 * k, y - 0.34 * k, x + 0.11 * k, y - 0.02 * k, 0.04 * k), -8, x, y)
        S(cv, m, '#c8935a', bv=0.025 * k, gl=0.2, sh=0.3, ol=0.55)
        for r in range(6):
            yy = y - 0.29 * k + r * 0.045 * k
            cv.mul(rot(lines([((x - 0.08 * k + c * 0.035 * k, yy), (x - 0.065 * k + c * 0.035 * k, yy + 0.012 * k)) for c in range(5)], 0.004), -8, x, y) * m, 0.4)
    elif kind == 'book':
        S(cv, poly([(x - 0.03 * k, y), (x + 0.03 * k, y), (x + 0.02 * k, y - 0.16 * k), (x - 0.02 * k, y - 0.16 * k)]), '#5a3a22', bv=0.004, sh=0.3)
        S(cv, poly([(x - 0.17 * k, y - 0.16 * k), (x + 0.17 * k, y - 0.16 * k), (x + 0.15 * k, y - 0.26 * k), (x - 0.15 * k, y - 0.26 * k)]), '#5a3a22', bv=0.004, sh=0.2)
        for sg in (-1, 1):
            pg = poly([(x, y - 0.20 * k), (x + sg * 0.15 * k, y - 0.25 * k), (x + sg * 0.15 * k, y - 0.37 * k), (x, y - 0.33 * k)])
            D(cv, pg, '#f4ead2', bv=0.004, gl=0.1, ol=0.4)
            cv.over('#b8302a', rect(x + sg * 0.03 * k - (0.03 * k if sg < 0 else 0), y - 0.33 * k, x + sg * 0.03 * k + (0.03 * k if sg > 0 else 0), y - 0.28 * k) * pg * 0.9)
            cv.over('#d8a830', rect(x + sg * 0.09 * k - 0.02 * k, y - 0.34 * k, x + sg * 0.09 * k + 0.02 * k, y - 0.31 * k) * pg * 0.9)
    elif kind == 'press':
        wd = '#6a4428'
        S(cv, union(rect(x - 0.17 * k, y - 0.62 * k, x - 0.13 * k, y), rect(x + 0.13 * k, y - 0.62 * k, x + 0.17 * k, y),
                    rect(x - 0.2 * k, y - 0.66 * k, x + 0.2 * k, y - 0.6 * k), rect(x - 0.2 * k, y - 0.22 * k, x + 0.2 * k, y - 0.17 * k)), wd, bv=0.006, sh=0.3)
        S(cv, rect(x - 0.012 * k, y - 0.6 * k, x + 0.012 * k, y - 0.36 * k), '#8a8a90', bv=0.003, gl=0.6, sh=0.2)
        S(cv, rect(x - 0.12 * k, y - 0.36 * k, x + 0.12 * k, y - 0.30 * k), '#5a5a62', bv=0.004, gl=0.5, sh=0.2)
        S(cv, line([(x - 0.01 * k, y - 0.5 * k), (x + 0.22 * k, y - 0.46 * k)], 0.012 * k + 0.002), '#8a8a90', bv=0.002, sh=0.2)
        D(cv, rect(x - 0.13 * k, y - 0.25 * k, x + 0.13 * k, y - 0.22 * k), '#f2ead6', bv=0.002)
    elif kind == 'camera':
        for sg in (-1, 1):
            S(cv, line([(x, y - 0.22 * k), (x + sg * 0.1 * k, y)], 0.012 * k + 0.002), '#3a3a40', bv=0.002, sh=0.2)
        S(cv, line([(x, y - 0.22 * k), (x, y)], 0.012 * k + 0.002), '#3a3a40', bv=0.002, sh=0.2)
        S(cv, rrect(x - 0.12 * k, y - 0.40 * k, x + 0.10 * k, y - 0.22 * k, 0.02 * k), '#2e2e34', bv=0.01 * k, gl=0.5, sh=0.3)
        for (dx, r) in ((-0.06, 0.08), (0.06, 0.075)):
            S(cv, ring(x + dx * k, y - 0.48 * k, r * k, r * k, 0.025 * k), '#3a3a42', bv=0.004, gl=0.5, sh=0.2)
        S(cv, rect(x + 0.10 * k, y - 0.35 * k, x + 0.17 * k, y - 0.27 * k), '#4a4a52', bv=0.004, gl=0.6, sh=0.2)
        D(cv, ell(x + 0.17 * k, y - 0.31 * k, 0.025 * k), '#7ab0d8', gl=0.8)
    elif kind == 'crystal':
        cv.glow(rect(x - 0.12 * k, y - 0.30 * k, x + 0.12 * k, y - 0.02 * k), '#7ae8ff', 0.04 * k + 0.01, 0.8)
        m = poly([(x - 0.11 * k, y - 0.04 * k), (x - 0.11 * k, y - 0.24 * k), (x - 0.03 * k, y - 0.30 * k), (x + 0.11 * k, y - 0.28 * k),
                  (x + 0.11 * k, y - 0.08 * k), (x + 0.03 * k, y - 0.02 * k)])
        S(cv, m, '#bff4ff', bv=0.03 * k, gl=0.9, sh=0.2, ol=0.4)
        cv.add('#ffffff', lines([((x - 0.07 * k, y - 0.08 * k), (x + 0.07 * k, y - 0.08 * k)), ((x - 0.07 * k, y - 0.14 * k), (x + 0.07 * k, y - 0.14 * k)),
                                 ((x - 0.07 * k, y - 0.20 * k), (x + 0.07 * k, y - 0.20 * k))], 0.003) * m * 0.6)
    elif kind == 'vase':
        m = spoly([(x - 0.04 * k, y), (x - 0.10 * k, y - 0.12 * k), (x - 0.05 * k, y - 0.26 * k), (x - 0.06 * k, y - 0.32 * k),
                   (x + 0.06 * k, y - 0.32 * k), (x + 0.05 * k, y - 0.26 * k), (x + 0.10 * k, y - 0.12 * k), (x + 0.04 * k, y)], 4)
        S(cv, m, '#b8582e', bv=0.03 * k, gl=0.5, sh=0.3)
        cv.over('#1e1410', band(y - 0.18 * k, y - 0.14 * k) * m * 0.8)
    elif kind == 'bust':
        S(cv, union(ell(x, y - 0.27 * k, 0.06 * k, 0.075 * k), poly([(x - 0.11 * k, y), (x + 0.11 * k, y), (x + 0.07 * k, y - 0.17 * k), (x - 0.07 * k, y - 0.17 * k)])),
          '#f0ece2', bv=0.02 * k, gl=0.4, sh=0.3)


def _hall_visitor(cv, x, base, s, d, kind, rng):
    cols = {'child_r': ('#d83a2a', SK['tan']), 'child_y': ('#e8b830', SK['brown']), 'child_b': ('#2a7ad8', SK['fair']),
            'adult': ('#4a5a7a', SK['olive']), 'adult2': ('#7a4a6a', SK['pale']), 'elder': ('#6a6a5a', SK['fair'])}
    cl, sk = cols[kind]
    if kind.startswith('child'):
        lp(cv, x, base, s * 0.62, d, cloth=cl, skin=sk, legs='walk', legc='#2a3a5a', expr='wonder', hair='short', hairc='#2a1a10')
    elif kind == 'elder':
        b = lp(cv, x, base, s, d, cloth=cl, skin=sk, legs='stand', robe='coat', legc='#3a3a3a', expr='calm', hair='bald', hairc='#d8d4cc', beard='short', beardc='#e8e4dc')
        S(cv, line([(x + d * s * 0.17, base - s * 0.4), (x + d * s * 0.2, base)], s * 0.02 + 0.001), '#4a3020', bv=0.002, sh=0.2)
    else:
        lp(cv, x, base, s, d, cloth=cl, skin=sk, legs='walk', robe='coat' if kind == 'adult' else 'skirt', legc='#2a2a34',
           expr='calm', hair='short' if kind == 'adult' else 'bun', hairc='#3a2a1a')


@reg
def hz_chronicle_hall():
    """Hall of the Ages: a vaulted gallery seen end-on, every arch a different age, warm light at the far end."""
    cv = Canvas(8105)
    ZS = [1.0, 1.55, 2.1, 2.65, 3.2, 3.75, 4.3]
    ZF = 4.9
    vx, vy = hP(0, 1.0, ZF)
    cv.fill(rgrad(0.5, vy, 1.0, '#cbb894', '#2a221c', 0.75))
    fy = hP(0, 0, ZF)[1]
    floor = band(fy, 1.05)
    cv.over(vgrad('#9a8a70', '#e0d4bc', fy, 1.0), floor)
    jm = lines([(hP(x, 0, ZF), hP(x, 0, 0.42)) for x in (-2.0, -1.4, -0.7, 0.0, 0.7, 1.4, 2.0)], mw(0.006, 0.0022))
    jm = union(jm, lines([(hP(-4, 0, z), hP(4, 0, z)) for z in (0.75, 0.95, 1.2, 1.55, 2.0, 2.6, 3.4, 4.4)], mw(0.006, 0.0022)))
    cv.mul(jm * floor, 0.16)
    cv.add('#ffdc98', np.clip(1 - np.abs(XN - 0.5) / 0.22, 0, 1) * np.clip((YN - fy) / 0.25, 0, 1) * np.clip(1 - (YN - fy) / 0.45, 0, 1) * floor * 0.4)
    if WIDE:
        for sg in (-1, 1):
            wallm = poly([hP(sg * 2.3, 0, 0.6), hP(sg * 2.3, 1.95, 0.6), hP(sg * 2.3, 1.95, ZF), hP(sg * 2.3, 0, ZF)])
            cv.over(hgrad('#5a4a3a', '#cdb894', 0.5 + sg * 1.2, 0.5 + sg * 0.25) if sg > 0 else hgrad('#cdb894', '#5a4a3a', 0.25, -0.7), wallm)
            ceil = poly([hP(sg * 1.2, 1.95, 0.6), hP(sg * 2.3, 1.95, 0.6), hP(sg * 2.3, 1.95, ZF), hP(sg * 1.2, 1.95, ZF)])
            cv.over('#3a3028', ceil * 0.85)
            for z in (1.28, 1.83, 2.38, 2.93, 3.48, 4.0):
                x0, y0 = hP(sg * 2.0, 1.95, z)
                x1a = hP(sg * 1.5, 0, z - 0.12)[0]
                x1b = hP(sg * 2.2, 0, z + 0.12)[0]
                light_cone(cv, x0, y0, min(x1a, x1b), max(x1a, x1b), hP(sg * 1.8, 0, z)[1], '#fff0c8', 0.2, 0.02)
    fw = poly([hP(-2.3, 0, ZF), hP(-2.3, 2.6, ZF), hP(2.3, 2.6, ZF), hP(2.3, 0, ZF)])
    cv.over('#d8c6a2', fw)
    bay = poly([hP(x, y, ZF) for (x, y) in arch_path(0.62, 0.95)])
    by0, by1 = hP(0, 1.6, ZF)[1], hP(0, 0, ZF)[1]
    cv.glow(bay, '#ffd890', mw(0.05, 0.03), 0.9)
    cv.over(vgrad('#fffaea', '#f2c870', by0, by1), bay)
    cv.add('#ffffff', blur(rect(0.5 - 0.012, by0 - 0.01, 0.5 + 0.012, by1), 0.012) * 0.4)
    exhibits = {0: ('axe', 'tablet'), 1: ('book', 'press'), 2: ('camera', 'crystal'), 3: ('vase', 'bust'), 4: ('bust', 'vase'), 5: ('vase', 'axe')}
    visitors = [(-0.35, 1.25, 1, 'child_r'), (-0.15, 1.33, 1, 'child_y'), (-0.55, 1.18, 1, 'adult2'), (0.45, 1.5, -1, 'elder'),
                (0.1, 2.3, 1, 'adult'), (0.32, 2.45, -1, 'child_b'), (-0.25, 3.0, 1, 'adult2'), (0.8, 1.12, -1, 'adult'),
                (1.32, 1.42, -1, 'child_b'), (-1.3, 2.0, 1, 'elder')]
    rng = np.random.default_rng(5)
    for i in range(len(ZS) - 1, -1, -1):
        Z_ = ZS[i]
        if WIDE:
            z0, z1 = Z_, (ZS[i + 1] if i + 1 < len(ZS) else ZF)
            if i in exhibits:
                zm = (z0 + 0.16 + z1) / 2
                for sg, kind in zip((-1, 1), exhibits[i]):
                    if i == 0:
                        x, y = _plinth(cv, sg * 1.75, zm)
                    else:
                        x, y = _plinth(cv, sg * 0.74, zm, h=0.36, w=0.18)
                    _exhibit(cv, kind, x, y, HK / zm)
            for (vx_, vz, d, kind) in visitors:
                if z0 <= vz < z1:
                    bx, by = hP(vx_, 0, vz)
                    _hall_visitor(cv, bx, by, 0.75 * HK / vz, d, kind, rng)
        _hall_rib(cv, Z_, AGES[i])
    if WIDE:
        for (vx_, vz, d, kind) in visitors:
            if vz < ZS[0]:
                bx, by = hP(vx_, 0, vz)
                _hall_visitor(cv, bx, by, 0.75 * HK / vz, d, kind, rng)
    return fin(cv, 'silver', 'silver')


# ============================================================== the granted stations of the Chronicle (silver)
def _tool(cv, kind, x, y, L, ang, col='#ecdcae'):
    P = Tf(x, y, ang)
    dk = '#3a2a14'
    if kind == 'shuttle':
        m = spoly([P(-0.5 * L, 0), P(-0.28 * L, -0.13 * L), P(0.28 * L, -0.13 * L), P(0.5 * L, 0), P(0.28 * L, 0.13 * L), P(-0.28 * L, 0.13 * L)], 4)
        S(cv, m, col, bv=L * 0.1, gl=0.5, sh=0.4, ol=0.6)
        D(cv, poly([P(-0.18 * L, -0.06 * L), P(0.18 * L, -0.06 * L), P(0.18 * L, 0.06 * L), P(-0.18 * L, 0.06 * L)]), '#c0392b', bv=L * 0.03, gl=0.5)
    elif kind == 'quill':
        vane = spoly([P(-0.5 * L, 0), P(-0.25 * L, -0.15 * L), P(0.15 * L, -0.1 * L), P(0.3 * L, 0), P(0.1 * L, 0.06 * L), P(-0.3 * L, 0.07 * L)], 4)
        S(cv, vane, col, bv=L * 0.08, gl=0.4, sh=0.4, ol=0.6)
        cv.mul(line([P(-0.48 * L, 0), P(0.3 * L, 0)], L * 0.03) * vane, 0.35)
        S(cv, line([P(0.28 * L, 0), P(0.5 * L, 0.02 * L)], L * 0.06), '#e8b832', bv=L * 0.02, gl=0.6, sh=0.2)
    elif kind == 'brush':
        S(cv, line([P(-0.5 * L, 0), P(0.12 * L, 0)], L * 0.09), col, bv=L * 0.03, gl=0.4, sh=0.4, ol=0.6)
        S(cv, poly([P(0.1 * L, -0.065 * L), P(0.24 * L, -0.065 * L), P(0.24 * L, 0.065 * L), P(0.1 * L, 0.065 * L)]), '#e8b832', bv=L * 0.03, gl=0.6, sh=0.2)
        S(cv, spoly([P(0.22 * L, -0.07 * L), P(0.42 * L, -0.03 * L), P(0.52 * L, 0), P(0.42 * L, 0.03 * L), P(0.22 * L, 0.07 * L)], 3), dk, bv=L * 0.03, gl=0.3, sh=0.2)
    elif kind == 'compass':
        legs = union(line([P(-0.4 * L, 0), P(0.5 * L, -0.2 * L)], L * 0.08), line([P(-0.4 * L, 0), P(0.5 * L, 0.2 * L)], L * 0.08))
        S(cv, legs, col, bv=L * 0.03, gl=0.5, sh=0.4, ol=0.6)
        S(cv, ell(*P(-0.42 * L, 0), L * 0.1), '#e8b832', bv=L * 0.04, gl=0.6, sh=0.2)
        cv.shape(arc(*P(-0.4 * L, 0), 0.6 * L, 0.6 * L, ang - 14, ang + 14, L * 0.04), col, bevel=0.003, shadow=0.2, outline=0.5, ow=OW())
    elif kind == 'chisel':
        S(cv, line([P(-0.5 * L, 0), P(-0.05 * L, 0)], L * 0.16), '#b07a44', bv=L * 0.05, gl=0.4, sh=0.4, ol=0.6)
        S(cv, poly([P(-0.08 * L, -0.05 * L), P(0.4 * L, -0.05 * L), P(0.5 * L, -0.09 * L), P(0.5 * L, 0.09 * L), P(0.4 * L, 0.05 * L), P(-0.08 * L, 0.05 * L)]),
          '#c8d0d8', bv=L * 0.03, gl=0.7, sh=0.3, ol=0.6)
    elif kind == 'lens':
        S(cv, line([P(0.05 * L, 0), P(0.5 * L, 0)], L * 0.11), '#b07a44', bv=L * 0.04, gl=0.4, sh=0.4, ol=0.6)
        c = P(-0.22 * L, 0)
        S(cv, ring(c[0], c[1], 0.24 * L, 0.24 * L, L * 0.09), '#e8b832', bv=L * 0.03, gl=0.7, sh=0.4, ol=0.6)
        cv.over('#bfe6ff', ell(c[0], c[1], 0.2 * L) * 0.5)
        cv.add('#ffffff', ellp(c[0] - 0.07 * L, c[1] - 0.07 * L, 0.06 * L, 0.03 * L, -40) * 0.8)


@reg
def hz_chronicle_crafts():
    """The Crafts Remembered: six craft tools in a ring around a gold laurel wreath."""
    cv = Canvas(8106)
    field(cv, '#26407a', '#08122e', cy=0.5)
    cv.glow(ell(0.5, 0.5, 0.16), '#f6d77a', 0.12, 0.25)
    laurel(cv, 0.5, 0.49, 0.145, '#ecc040', n=6, lw=0.032)
    R = 0.30
    for (a, kind, ang) in ((270, 'shuttle', 0), (330, 'quill', 60), (30, 'brush', 120), (90, 'compass', 270), (150, 'chisel', 60), (210, 'lens', 120)):
        x = 0.5 + R * math.cos(math.radians(a))
        y = 0.5 + R * math.sin(math.radians(a))
        _tool(cv, kind, x, y, 0.21, ang)
    return fin(cv, 'silver')


def cupped_hand(cv, cx, cy, s, skin='#f2ece2', sleeve=None, d=1):
    """An open hand, palm up and cupped, seen from the front: thumb on the left, fingers curling up on the right."""
    T = lambda u, v: (cx + d * u * s, cy + v * s)
    if sleeve:
        S(cv, poly([T(-0.2, 0.18), T(0.2, 0.18), T(0.24, 0.62), T(-0.24, 0.62)]), sleeve, bv=s * 0.05, gl=0.3, sh=0.3, ol=0.55)
    wrist = poly([T(-0.17, 0.0), T(0.17, 0.0), T(0.19, 0.42), T(-0.19, 0.42)])
    palm = spoly([T(-0.46, -0.12), T(-0.3, 0.12), T(0.0, 0.2), T(0.32, 0.12), T(0.5, -0.1), T(0.46, -0.16), T(0.0, -0.08), T(-0.4, -0.16)], 5)
    S(cv, union(wrist, palm), skin, bv=s * 0.1, gl=0.3, sh=0.35, ol=0.6)
    for (u, v, a, L) in ((0.36, -0.20, -18, 0.20), (0.45, -0.19, -8, 0.22), (0.53, -0.17, 4, 0.2), (0.6, -0.13, 16, 0.16)):
        f0 = T(u - 0.02, v + 0.08)
        f1 = T(u + 0.02 * d, v - L)
        S(cv, line([f0, ((f0[0] + f1[0]) / 2 + d * 0.015 * s, (f0[1] + f1[1]) / 2), f1], s * 0.085), skin, bv=s * 0.035, gl=0.3, sh=0.2, ol=0.55)
    th = line([T(-0.40, -0.06), T(-0.52, -0.22), T(-0.50, -0.34)], s * 0.1)
    S(cv, th, skin, bv=s * 0.04, gl=0.3, sh=0.25, ol=0.55)
    top = ellp(*T(0.02, -0.11), 0.43 * s, 0.075 * s)
    cv.mul(top, 0.12)
    return union(wrist, palm)


@reg
def hz_chronicle_wonders():
    """The Wonders Kept: a pyramid, a domed temple and a slender space tower standing in an open cupped hand."""
    cv = Canvas(8107)
    field(cv, '#24407e', '#06102a', cy=0.42)
    starfield(cv, 50, 0.6, big=0)
    cv.glow(ell(0.5, 0.52, 0.22, 0.1), '#ffe8b0', 0.1, 0.35)
    # the space tower behind everything, reaching into the sky
    tx = 0.655
    tm = union(poly([(tx - 0.03, 0.705), (tx - 0.008, 0.16), (tx + 0.008, 0.16), (tx + 0.03, 0.705)]), line([(tx, 0.16), (tx, 0.06)], 0.006))
    cv.glow(line([(tx, 0.06), (tx, 0.2)], 0.01), '#bfe0ff', 0.03, 0.5)
    cupped_hand(cv, 0.5, 0.78, 0.62, '#f0e8da')
    S(cv, tm, vgrad('#ffffff', '#c8d0dc', 0.16, 0.66), bv=0.012, gl=0.6, sh=0.35, ol=0.6)
    D(cv, ell(tx, 0.30, 0.03, 0.014), '#e8eef6', gl=0.7)
    cv.glow(ell(tx, 0.16, 0.012), '#ffe8a0', 0.02, 0.7)
    # domed temple in the middle
    S(cv, rect(0.43, 0.60, 0.59, 0.715), '#f4f0e6', bv=0.012, gl=0.3, sh=0.35, ol=0.55)
    for x in (0.455, 0.49, 0.53, 0.565):
        cv.mul(rect(x - 0.006, 0.615, x + 0.006, 0.705), 0.25)
    S(cv, ell(0.51, 0.60, 0.07, 0.07) * band(-1, 0.601), '#ffffff', bv=0.025, gl=0.6, sh=0.2, ol=0.55)
    S(cv, rect(0.42, 0.595, 0.60, 0.61), '#e6dcc8', bv=0.004, sh=0.2)
    D(cv, line([(0.51, 0.53), (0.51, 0.50)], 0.012), '#e8b832', gl=0.7)
    # pyramid on the left of the palm
    pm = poly([(0.22, 0.715), (0.325, 0.545), (0.425, 0.715)])
    S(cv, pm, '#e8c272', bv=0.012, gl=0.25, sh=0.4, ol=0.6)
    cv.flat(poly([(0.325, 0.545), (0.425, 0.715), (0.35, 0.715)]), '#a8823a', 0.85)
    return fin(cv, 'silver')


@reg
def hz_possession_for_all_time():
    """A Possession for All Time: an old hand and a young hand holding the same open book in gold light."""
    cv = Canvas(8108)
    field(cv, '#5a3a22', '#140a06', cy=0.36)
    cv.glow(ell(0.5, 0.42, 0.22, 0.14), '#ffd680', 0.14, 0.55)
    K.rays(cv, 0.5, 0.36, '#fff0c0', 16, 0.16, 0.5)
    open_book(cv, 0.5, 0.47, 0.62, 0.30, 0.0, cover='#6a2a1c', glow=0.25)
    old, young = '#b88a70', '#f0c49a'
    # old hand from the lower left: sleeve, fingers under the cover, thumb on the page
    S(cv, poly([(0.0, 0.80), (0.06, 0.62), (0.2, 0.64), (0.16, 0.95), (0.0, 0.98)]), '#4a4a52', bv=0.03, gl=0.2, sh=0.3, ol=0.6)
    palm = spoly([(0.10, 0.66), (0.17, 0.57), (0.25, 0.58), (0.27, 0.66), (0.2, 0.71), (0.12, 0.72)], 4)
    S(cv, palm, old, bv=0.03, gl=0.25, sh=0.3, ol=0.6)
    for (x0, y0, x1, y1) in ((0.17, 0.6, 0.27, 0.635), (0.17, 0.645, 0.27, 0.665)):
        S(cv, line([(x0, y0), (x1, y1)], 0.04), old, bv=0.015, gl=0.25, sh=0.15, ol=0.55)
    thumb = line([(0.15, 0.6), (0.20, 0.52), (0.27, 0.47)], 0.042)
    S(cv, thumb, old, bv=0.016, gl=0.3, sh=0.25, ol=0.6)
    cv.mul(lines([((0.13, 0.66), (0.19, 0.63)), ((0.14, 0.69), (0.2, 0.66)), ((0.2, 0.53), (0.22, 0.55))], 0.006) * union(palm, thumb), 0.35)
    cv.over('#8a5a44', ells([(0.16, 0.64, 0.008, 0.006), (0.21, 0.68, 0.006, 0.005), (0.12, 0.69, 0.007, 0.005)]) * 0.7)
    # young hand from the lower right
    S(cv, poly([(1.0, 0.78), (0.94, 0.62), (0.80, 0.64), (0.86, 0.95), (1.0, 0.98)]), '#2a6ab0', bv=0.03, gl=0.3, sh=0.3, ol=0.6)
    palm2 = spoly([(0.90, 0.66), (0.83, 0.58), (0.75, 0.585), (0.73, 0.66), (0.80, 0.71), (0.88, 0.72)], 4)
    S(cv, palm2, young, bv=0.03, gl=0.35, sh=0.3, ol=0.6)
    for (x0, y0, x1, y1) in ((0.83, 0.6, 0.73, 0.635), (0.83, 0.645, 0.73, 0.665)):
        S(cv, line([(x0, y0), (x1, y1)], 0.04), young, bv=0.015, gl=0.35, sh=0.15, ol=0.55)
    S(cv, line([(0.85, 0.6), (0.80, 0.52), (0.73, 0.47)], 0.042), young, bv=0.016, gl=0.35, sh=0.25, ol=0.6)
    warm_light(cv, band(0.4, 1.0), 0.5, 0.42, 0.6, '#ffd890', 0.25)
    return fin(cv, 'silver')


# ============================================================== The Long Chronicle (finale, World Wonder)
def _galaxy_book(cv, cx, cy, s, glow=1.0):
    """An open book seen from above whose pages fan out along two spiral arms into a galaxy of stars."""
    rng = np.random.default_rng(81)
    armg = Z()
    for arm in (0, 1):
        pts = []
        for i in range(60):
            t = i / 59.0
            th = arm * math.pi + 0.35 + t * 3.6
            r = s * (0.28 + t * 0.92)
            pts.append((cx + r * math.cos(th), cy + r * math.sin(th) * 0.82))
        armg = union(armg, line(pts, s * 0.16))
    cv.add('#7a8ae8', blur(armg, s * 0.12) * 0.45 * glow)
    cv.add('#c8b8ff', blur(armg, s * 0.05) * 0.25 * glow)
    dots = []
    for arm in (0, 1):
        for j in range(160 if not ICON else 70):
            t = rng.random() ** 0.8
            th = arm * math.pi + 0.35 + t * 3.6 + (rng.random() - 0.5) * 0.35
            r = s * (0.28 + t * 0.92) + (rng.random() - 0.5) * s * 0.1
            rr = (0.002 + 0.004 * rng.random() ** 2) * (1.6 if ICON else 0.8)
            dots.append((cx + r * math.cos(th), cy + r * math.sin(th) * 0.82, rr, rr))
    dm = ells(dots, soft=1.0)
    cv.add('#ffffff', dm * 0.95)
    cv.glow(dm, '#c8d4ff', 0.006, 0.6)
    # pages leaving the book along the arms
    for arm in (0, 1):
        for i in range(7):
            t = i / 7.0
            th = arm * math.pi + 0.5 + t * 1.9
            r = s * (0.50 + t * 0.50)
            x, y = cx + r * math.cos(th), cy + r * math.sin(th) * 0.82
            w = s * (0.16 - t * 0.13)
            ang = math.degrees(th) + 90
            P = Tf(x, y, ang)
            pg = poly([P(-w, -w * 0.62), P(w, -w * 0.7), P(w, w * 0.62), P(-w, w * 0.7)])
            a = 1.0 - t * 0.7
            cv.glow(pg, '#ffe8b0', w * 0.6, 0.5 * a)
            cv.shape(pg, '#fbf6ea', bevel=0, gloss=0, shadow=0, outline=0.35 * a, ow=OW() * 0.7, grad=0)
            cv.over('#e8b832', np.clip(pg - erode_m(pg, 3), 0, 1) * 0.9 * a)
    cv.glow(ell(cx, cy, s * 0.4), '#fff0c0', s * 0.35, 0.8 * glow)
    open_book(cv, cx, cy, s * 0.86, s * 0.56, -18, cover='#1e2a5a', pages='#fffaf0', edge='#f0c040', glow=0.5, bow=0.08)


def erode_m(m, k=3):
    return np.clip(ndi.grey_erosion(m, size=(k, k)), 0, 1)


def _finale_room(cv):
    """The Long Chronicle (splash): the reading room above the night Earth, the spiral of crystal shelves rising
    through the open dome, the great book on its lectern and readers of every age and many worlds."""
    cv.fill(vgrad('#01030c', '#0a1634', 0.0, 0.62))
    milkyway(cv, 0.40, 0.22, -20, 0.26, '#c8d4ff', 0.32)
    starfield(cv, 230, 1.0, big=6)
    # the night Earth below, sunrise on its limb at the right
    R = 3.2
    ex, ey = 0.5, 0.53 + R
    disc = ell(ex, ey, R, soft=1.5)
    cv.over(vgrad('#0c1a3a', '#02050c', 0.53, 0.85), disc)
    d = np.sqrt((XN - ex) ** 2 + (YN - ey) ** 2)
    n1 = noise(cv.rng, 3, 3)
    rngc = np.random.default_rng(909)
    cl = []
    for i in range(1400):
        x = XMIN + rngc.random() * (XMAX - XMIN)
        yl = ey - math.sqrt(max(0.0, R * R - (x - ex) ** 2))
        y = yl + 0.006 + rngc.random() ** 1.6 * 0.24
        px_ = int(np.clip(X0 + x * (U - 1), 0, W - 1))
        py_ = int(np.clip(y * (U - 1), 0, H - 1))
        if n1[py_, px_] > 0.52 and rngc.random() < 0.8:
            r = 0.0012 + 0.0016 * rngc.random()
            k = 0.35 + 0.65 * min(1.0, (y - yl) / 0.12)
            cl.append((x, y, r, r * k))
    lm = ells(cl, soft=0.7) * disc
    cv.add('#ffb050', blur(lm, 0.006) * 0.8)
    cv.add('#ffe6b0', lm)
    cv.add('#4a8ae8', np.clip(1 - np.abs(d - R) / 0.008, 0, 1) * 0.7)
    cv.add('#2a5ab8', np.clip(1 - np.abs(d - R - 0.012) / 0.03, 0, 1) * (1 - disc) * 0.35)
    sx, sy = 1.21, 0.50
    sr = np.clip(1 - np.sqrt((XN - sx) ** 2 + (YN - sy) ** 2) / 0.55, 0, 1)
    cv.add('#ffa040', np.clip(1 - np.abs(d - R) / 0.016, 0, 1) * sr * 1.2)
    cv.add('#ff8a30', sr ** 2.5 * 0.45)
    sunstar(cv, sx, sy, 0.007, '#fff8e0', '#ffc060', 4, 0.12, 0.002, 7, 1.0)
    # distant habitats catching the sunrise
    for (hx, hy, hs, kind) in ((0.98, 0.33, 0.07, 'ring'), (1.14, 0.22, 0.09, 'cyl'), (-0.12, 0.30, 0.06, 'ring'), (0.80, 0.18, 0.04, 'cyl')):
        if kind == 'ring':
            rm = sub(ellp(hx, hy, hs, hs * 0.32, -12), ellp(hx, hy, hs * 0.78, hs * 0.22, -12))
            cv.shape(rm, '#8a8a96', bevel=0.004, gloss=0.4, shadow=0, outline=0.4, ow=0.003)
            cv.add('#ffc880', np.clip(rm - shift(rm, -0.004, 0.0), 0, 1) * 0.9)
        else:
            cm = ellp(hx, hy, hs, hs * 0.22, -25)
            cv.shape(cm, '#8a8a96', bevel=0.006, gloss=0.4, shadow=0, outline=0.4, ow=0.003)
            cv.add('#ffc880', np.clip(cm - shift(cm, -0.005, 0.0), 0, 1) * 0.9)
    # the dome: meridian ribs and rings, open at the top
    dcx, dcy, Rx, Ry = 0.5, 0.70, 1.02, 0.80
    rib_m = Z()
    for th in np.linspace(-75, 75, 9):
        pts = [(dcx + Rx * math.sin(math.radians(th)) * math.cos(math.radians(e)), dcy - Ry * math.sin(math.radians(e))) for e in np.linspace(0, 62, 24)]
        rib_m = union(rib_m, line(pts, 0.0035))
    for e in (20, 42, 62):
        y = dcy - Ry * math.sin(math.radians(e))
        rx = Rx * math.cos(math.radians(e))
        rib_m = union(rib_m, line([(dcx + rx * math.cos(math.radians(a)), y + 0.035 * math.sin(math.radians(a)) * math.cos(math.radians(e))) for a in np.linspace(180, 360, 40)], 0.0035 if e < 62 else 0.009))
    fadeo = np.clip((YN - 0.0) / 0.12, 0, 1)
    cv.add('#4a6ab0', np.clip(1 - YN / 0.7, 0, 1) * 0.04)
    cv.over('#1a1610', rib_m * fadeo * 0.55)
    cv.add('#ffd890', rib_m * fadeo * np.clip(YN / 0.7, 0.15, 1) * 0.45)
    # the spiral of crystal shelves rising out of the room into the open dome
    turns = 4.2
    N = 360
    back_pts, front_pts = [], []
    plates = []
    for i in range(N + 1):
        t = i / float(N)
        th = t * turns * 2 * math.pi + 0.4
        r = 0.80 * (1 - t) ** 1.25 + 0.025
        y = 0.66 - t * 0.78
        x = 0.5 + r * math.cos(th)
        yy = y + r * 0.2 * math.sin(th)
        front = math.sin(th) > 0
        (front_pts if front else back_pts).append((x, yy, t))
        if i % 4 == 0:
            plates.append((x, yy, t, front, th, r))
    for front in (False, True):
        acc = [Z(), Z(), Z()]
        for (x, yy, t, fr, th, r) in plates:
            if fr != front:
                continue
            if front and yy > 0.6:
                continue
            k = 0.35 + 0.65 * (r / 0.825)
            w, h = 0.009 * k, 0.045 * k
            lvl = 0 if t < 0.33 else (1 if t < 0.66 else 2)
            acc[lvl] = union(acc[lvl], rect(x - w, yy - h, x + w, yy, soft=0.4))
        for lvl, pm in enumerate(acc):
            a = (0.55 if not front else 1.0) * (1 - lvl * 0.25)
            cv.glow(pm, '#8ae8ff', 0.012, 0.35 * a)
            cv.over(mix('#dff8ff', '#8ad8f0', 0.3 if front else 0.6), pm * a)
        segs = []
        cur = []
        for i in range(N + 1):
            t = i / float(N)
            th = t * turns * 2 * math.pi + 0.4
            r = 0.80 * (1 - t) ** 1.25 + 0.025
            y = 0.66 - t * 0.78
            p = (0.5 + r * math.cos(th), y + r * 0.2 * math.sin(th) + 0.003)
            ok = ((math.sin(th) > 0) == front) and not (front and p[1] > 0.6)
            if ok:
                cur.append(p)
            elif len(cur) > 1:
                segs.append(cur)
                cur = []
            else:
                cur = []
        if len(cur) > 1:
            segs.append(cur)
        sm = lines(segs, 0.009) if segs else Z()
        cv.mul(shift(sm, 0, 0.006) * (1 - sm), 0.3)
        cv.add('#ffd070', sm * (0.55 if not front else 1.0) * np.clip(1 - (0.66 - YN) / 0.9, 0.25, 1))
    # floor of the reading room
    fl = ell(0.5, 0.97, 1.05, 0.28) * band(0.69, 2)
    cv.over(vgrad('#14182a', '#06070e', 0.69, 1.0), fl)
    cv.add('#ffcf80', rmask(0.5, 0.86, 0.5) * fl * 0.35)
    inlay = ring(0.5, 0.88, 0.36, 0.085, 0.006)
    cv.add('#e8b848', inlay * 0.7)
    rail = line([(XMIN - 0.1, 0.695), (XMAX + 0.1, 0.695)], 0.006)
    cv.over('#5a4a30', rail)
    cv.add('#ffd890', rail * 0.3)
    bx, by = 0.5, 0.715
    lit = (bx, by, 0.75, '#ffcf80')
    people = [(0.405, 0.80, 0.20, 1, 'reader'), (0.60, 0.80, 0.20, -1, 'reader2'), (0.29, 0.86, 0.27, 1, 'elder'),
              (0.72, 0.86, 0.27, -1, 'woman'), (0.17, 0.92, 0.33, 1, 'suit'), (0.84, 0.92, 0.33, -1, 'suit2'),
              (0.36, 0.95, 0.21, 1, 'child'), (0.645, 0.96, 0.2, -1, 'child2'), (0.04, 1.0, 0.40, 1, 'habitat'),
              (0.97, 1.0, 0.40, -1, 'habitat2')]
    if WIDE:
        people += [(-0.12, 0.93, 0.34, 1, 'woman2'), (1.13, 0.93, 0.34, -1, 'elder2'), (-0.2, 1.04, 0.42, 1, 'suit3'), (1.2, 1.04, 0.42, -1, 'habitat3')]
    people.sort(key=lambda p: p[1])
    lect_done = False
    for (x, base, s, d, kind) in people:
        if base > 0.84 and not lect_done:
            _lectern(cv, bx, by)
            lect_done = True
        dk = 0.25 + 0.15 * min(1, abs(x - bx) / 0.6)
        if kind.startswith('suit'):
            suited(cv, x, base, s, d, lit=lit, dark=dk)
        elif kind.startswith('child'):
            lp(cv, x, base, s, d, cloth='#c8302a' if kind == 'child' else '#e8a020', skin=SK['tan'] if kind == 'child' else SK['pale'],
               legc='#2a3048', expr='wonder', hair='short', hairc='#2a1a10', lit=lit, dark=dk)
        elif kind.startswith('elder'):
            lp(cv, x, base, s, d, cloth='#5a4636' if kind == 'elder' else '#3a4a5a', skin=SK['fair'] if kind == 'elder' else SK['dark'], robe='coat',
               legc='#2a2a30', expr='calm', hair='bald', hairc='#e0dcd4', beard='short', beardc='#ece8e0', lit=lit, dark=dk)
        elif kind.startswith('woman'):
            lp(cv, x, base, s, d, cloth='#7a2a3a' if kind == 'woman' else '#2a5a4a', skin=SK['olive'] if kind == 'woman' else SK['pale'], robe='skirt',
               legc='#2a2026', expr='calm', hair='bun', hairc='#1e1410', lit=lit, dark=dk)
        elif kind.startswith('habitat'):
            lp(cv, x, base, s, d, cloth='#4aa89a' if kind == 'habitat' else '#8a7ac8', skin=SK['brown'] if kind == 'habitat' else SK['fair'], robe='long',
               legc='#2a3a40', expr='calm', hair='short', hairc='#1a1410', lit=lit, dark=dk)
        else:
            lp(cv, x, base, s, d, cloth='#3a4a6a' if kind == 'reader' else '#6a3a5a', skin=SK['tan'] if kind == 'reader' else SK['olive'], robe='long',
               legc='#2a2a34', expr='calm', hair='short' if kind == 'reader' else 'long', hairc='#2a1a12', lit=lit, dark=dk)
    if not lect_done:
        _lectern(cv, bx, by)


def _lectern(cv, bx, by):
    col = poly([(bx - 0.035, by + 0.15), (bx - 0.02, by + 0.03), (bx + 0.02, by + 0.03), (bx + 0.035, by + 0.15)])
    S(cv, col, '#4a3a28', bv=0.008, gl=0.4, sh=0.35, ol=0.6)
    S(cv, ell(bx, by + 0.152, 0.07, 0.014), '#3a2a1c', bv=0.004, gl=0.3, sh=0.3)
    S(cv, poly([(bx - 0.15, by + 0.035), (bx + 0.15, by + 0.035), (bx + 0.13, by - 0.008), (bx - 0.13, by - 0.008)]), '#5a4630', bv=0.006, gl=0.4, sh=0.3)
    cv.glow(ell(bx, by - 0.035, 0.15, 0.06), '#ffd880', 0.09, 0.95)
    light_cone(cv, bx, by - 0.02, bx - 0.4, bx + 0.4, -0.2, '#ffe6a8', 0.12, 0.04)
    K.rays(cv, bx, by - 0.04, '#fff2c0', 22, 0.10, 0.55)
    open_book(cv, bx, by - 0.018, 0.27, 0.11, 0.0, cover='#5a1e18', pages='#fff6e0', glow=0.9, bow=0.25)


@reg
def hz_chronicle_finale():
    """The Long Chronicle: icon = the endless book whose pages fan out into a galaxy; splash = the reading room."""
    cv = Canvas(8109)
    if SPL:
        _finale_room(cv)
        return fin(cv, 'gold', 'gold')
    cv.fill(rgrad(0.52, 0.52, 0.85, '#1c2c6e', '#02051a', 0.9))
    starfield(cv, 70, 0.8, big=2)
    _galaxy_book(cv, 0.53, 0.53, 0.40)
    return fin(cv, 'gold', 'gold')


# ============================================================== DK ordinary buildings and World Wonders
def mallet(cv, x, y, s, ang, wood='#b07a44', hl=0.55):
    """A stone carver's round mallet (head at (x, y)), its handle running along ang (degrees clockwise from +x)."""
    P = Tf(x, y, ang)
    S(cv, line([P(0.0, 0), P(hl * s, 0)], 0.075 * s), '#7a4e2a', bv=0.02 * s, gl=0.35, sh=0.35, ol=0.6)
    head = spoly([P(-0.2 * s, -0.17 * s), P(0.12 * s, -0.15 * s), P(0.14 * s, 0.0), P(0.12 * s, 0.15 * s), P(-0.2 * s, 0.17 * s), P(-0.24 * s, 0.0)], 4)
    S(cv, head, wood, bv=0.08 * s, gl=0.35, sh=0.4, ol=0.6)
    cv.mul(lines([(P(-0.12 * s, -0.16 * s), P(-0.12 * s, 0.16 * s)), (P(0.04 * s, -0.15 * s), P(0.04 * s, 0.15 * s))], 0.012 * s) * head, 0.25)


def chisel(cv, x, y, s, ang, steel='#c4ccd6'):
    """A mason's chisel: striking head at (x, y), the blade running along ang."""
    P = Tf(x, y, ang)
    S(cv, poly([P(0.0, -0.045 * s), P(0.62 * s, -0.04 * s), P(0.8 * s, -0.075 * s), P(0.8 * s, 0.075 * s), P(0.62 * s, 0.04 * s), P(0.0, 0.045 * s)]),
      steel, bv=0.025 * s, gl=0.7, sh=0.35, ol=0.6)
    S(cv, ellp(*P(-0.01 * s, 0), 0.05 * s, 0.07 * s, ang), lighten(steel, 0.2), bv=0.02 * s, gl=0.6, sh=0.2, ol=0.55)


@reg
def hz_marker_stoneworks():
    """Marker Stoneworks: a granite slab carved with a falling figure, the mallet and chisel in front."""
    cv = Canvas(8110)
    K.interior(cv, '#2e2a26', '#7e7466', 0.5, 0.35)
    cv.over(vgrad('#6a5e50', '#2e2822', 0.82, 1.0), band(0.82, 1.05))
    chips = ells([(0.15 + 0.7 * r1, 0.86 + 0.08 * r2, 0.006 + 0.008 * r3, 0.004 + 0.004 * r3) for r1, r2, r3 in np.random.default_rng(3).random((14, 3))])
    cv.over('#b4b4b8', chips * 0.8)
    slab = poly([(0.27, 0.87), (0.285, 0.17), (0.33, 0.12), (0.71, 0.13), (0.75, 0.19), (0.76, 0.87)])
    S(cv, slab, vgrad('#a8a8ae', '#5e5e68', 0.12, 0.87), bv=0.04, gl=0.15, sh=0.45, ol=0.65)
    texture(cv, slab, 0.4, 80)
    fx, fy = 0.51, 0.39
    figm = union(ell(fx + 0.08, fy + 0.08, 0.034),
                 line([(fx + 0.055, fy + 0.045), (fx - 0.04, fy - 0.06)], 0.03),
                 line([(fx - 0.04, fy - 0.06), (fx - 0.12, fy - 0.11)], 0.026), line([(fx - 0.04, fy - 0.06), (fx - 0.02, fy - 0.17)], 0.026),
                 line([(fx + 0.025, fy + 0.005), (fx + 0.11, fy - 0.05)], 0.024), line([(fx + 0.025, fy + 0.005), (fx - 0.06, fy + 0.05)], 0.024))
    pit = line([(0.35, 0.63), (0.45, 0.63), (0.48, 0.72), (0.58, 0.72), (0.61, 0.63), (0.69, 0.63)], 0.026)
    carve(cv, union(figm, pit) * slab, '#8e2a16')
    mallet(cv, 0.27, 0.74, 0.34, 40)
    chisel(cv, 0.82, 0.90, 0.34, -128)
    return fin(cv, 'steel')


@reg
def hz_plaque_engravers():
    """Plaque Engravers' Works: a small gold plaque engraved with a pulsar starburst and two human outlines."""
    cv = Canvas(8111)
    K.space(cv, '#04060c', nstars=35)
    cv.glow(ell(0.08, 0.08, 0.06), '#fff4d0', 0.25, 0.3)
    A = 9
    pl = rot(rrect(0.11, 0.27, 0.89, 0.73, 0.025), A, 0.5, 0.5)
    S(cv, pl, agrad('#ffe890', '#9a6a14', 50), bv=0.022, gl=0.8, sh=0.5, ol=0.65)
    cx, cy = 0.31, 0.47
    rng = np.random.default_rng(11)
    segs = []
    for i in range(13):
        a = math.radians(i * 360.0 / 13 + 8)
        L = 0.05 + 0.11 * rng.random()
        segs.append(((cx, cy), (cx + L * math.cos(a), cy + L * math.sin(a))))
    segs.append(((cx, cy), (0.53, cy)))
    burst = lines(segs, 0.009)
    planets = ells([(0.20 + i * 0.04, 0.665, 0.009 + 0.006 * (i in (4, 5)), 0.009 + 0.006 * (i in (4, 5))) for i in range(9)])
    path = line([(0.28, 0.665), (0.33, 0.645), (0.40, 0.63)], 0.006)
    man = X.figure(0.63, 0.66, 0.30, arm='up', robe=False)
    woman = X.figure(0.725, 0.66, 0.27, robe=False)
    people_m = union(man, woman)
    edge = np.clip(people_m - erode_m(people_m, 5 if ICON else 7), 0, 1)
    eng = rot(union(burst, planets, path, edge), A, 0.5, 0.5)
    cv.over('#6a4a0a', rot(people_m, A, 0.5, 0.5) * 0.18)
    carve(cv, eng * pl, '#5a3a06', 0.75)
    cv.add('#ffffff', rot(blur(line([(0.2, 0.30), (0.62, 0.72)], 0.02), 0.02), A, 0.5, 0.5) * pl * 0.35)
    return fin(cv, 'steel')


def thorn_m(x, base, L, ang, w, rng):
    """A long jagged stone spike rising from (x, base), leaning ang degrees from the vertical."""
    a = math.radians(ang)
    ux, uy = math.sin(a), -math.cos(a)
    nx, ny = -uy, ux
    tip = (x + ux * L, base + uy * L)
    j = (rng.random() - 0.5) * w * 0.5
    m1 = (x + ux * L * 0.45 + nx * j, base + uy * L * 0.45 + ny * j)
    pts = [(x - nx * w / 2, base - ny * w / 2), (m1[0] - nx * w * 0.34, m1[1] - ny * w * 0.34), tip,
           (m1[0] + nx * w * 0.3, m1[1] + ny * w * 0.3), (x + nx * w / 2, base + ny * w / 2)]
    return poly(pts), tip


def _thorn_field(cv, rows, rng, sun=(0.86, 0.57), light='#ff6a2a'):
    """rows: list of (n, y0, y1, Lmin, Lmax, wk, xmin, xmax); drawn back to front, shadows to the left."""
    for (n, y0, y1, Lmin, Lmax, wk, xmin, xmax) in rows:
        items = []
        for i in range(n):
            x = xmin + (xmax - xmin) * rng.random()
            y = y0 + (y1 - y0) * rng.random()
            L = Lmin + (Lmax - Lmin) * rng.random()
            ang = (rng.random() - 0.5) * 100
            items.append((y, x, L, ang))
        items.sort()
        far = Lmax < 0.06
        acc, accs = Z(), Z()
        for (y, x, L, ang) in items:
            m, tip = thorn_m(x, y, L, ang, L * wk, rng)
            sh_ = poly([(x - L * wk * 0.5, y), (x + L * wk * 0.5, y + L * 0.01), (x - L * 1.5, y + L * 0.06), (x - L * 1.6, y + L * 0.03)])
            if far:
                acc = union(acc, m)
                accs = union(accs, sh_)
            else:
                cv.mul(blur(sh_, 0.006), 0.45)
                cv.shape(m, '#1e1614', bevel=L * wk * 0.25, depth=1.2, gloss=0.15, shadow=0.0, outline=0.5, ow=OW())
                cv.add(light, np.clip(m - shift(m, -L * wk * 0.18, 0.0), 0, 1) * 0.8)
        if far:
            cv.mul(blur(accs, 0.004), 0.35)
            cv.over('#2a1c18', acc * 0.95)
            cv.add(light, np.clip(acc - shift(acc, -0.003, 0.0), 0, 1) * 0.6)


@reg
def hz_landscape_of_thorns():
    """The Landscape of Thorns: a field of huge dark stone spikes jutting at all angles under a blood-orange sky."""
    cv = Canvas(8112)
    hz = 0.58
    cv.fill(vgrad('#3a0e0e', '#f07a2c', 0.0, hz))
    n = noise(cv.rng, 4, 3)
    cv.over('#ffb070', np.clip((n - 0.55) * 2.0, 0, 1) * 0.25 * (YN < hz))
    sx, sy = (0.86, 0.555) if ICON else (1.08, 0.55)
    cv.add('#ffd08a', np.clip(1 - np.sqrt((XN - sx) ** 2 + (YN - sy) ** 2) / 0.45, 0, 1) ** 2 * 0.6)
    cv.over('#ffe8b0', ell(sx, sy, 0.035, soft=1.5) * band(-1, hz))
    K.land(cv, '#b8864a', hz, haze_col='#f0a060', haze=0.5, rough=0.35)
    rng = np.random.default_rng(1212)
    xa, xb = XMIN - 0.05, XMAX + 0.05
    if ICON:
        rows = [(30, hz + 0.005, hz + 0.04, 0.025, 0.055, 0.2, xa, xb), (16, hz + 0.05, hz + 0.15, 0.08, 0.18, 0.2, xa, xb),
                (6, 0.76, 0.86, 0.22, 0.36, 0.18, 0.22, 0.95)]
    else:
        rows = [(140, hz + 0.003, hz + 0.035, 0.015, 0.045, 0.16, xa, xb), (60, hz + 0.035, hz + 0.1, 0.05, 0.12, 0.14, xa, xb),
                (22, hz + 0.1, hz + 0.24, 0.14, 0.26, 0.13, xa + 0.2, xb), (6, 0.88, 0.98, 0.3, 0.46, 0.12, 0.3, xb)]
    _thorn_field(cv, rows, rng, (sx, sy))
    if ICON:
        for (x, y, L, ang) in ((0.40, 0.95, 0.62, 18), (0.62, 0.97, 0.50, -26)):
            m, tip = thorn_m(x, y, L, ang, L * 0.17, rng)
            cv.mul(blur(poly([(x - 0.04, y), (x + 0.04, y), (x - L * 1.2, y + 0.05), (x - L * 1.3, y + 0.02)]), 0.006), 0.4)
            cv.shape(m, '#1a1210', bevel=L * 0.035, depth=1.2, gloss=0.15, shadow=0.2, outline=0.55, ow=OW())
            cv.add('#ff6a2a', np.clip(m - shift(m, -0.012, 0.0), 0, 1) * 0.85)
    if WIDE:
        # the monolith and a few onlookers at the edge of the field
        mono = poly([(-0.215, 0.95), (-0.205, 0.50), (-0.18, 0.47), (-0.115, 0.475), (-0.10, 0.52), (-0.095, 0.95)])
        S(cv, mono, vgrad('#9a948e', '#4a4642', 0.47, 0.95), bv=0.012, gl=0.15, sh=0.4, ol=0.6)
        texture(cv, mono, 0.35, 120)
        g = Z()
        for r in range(9):
            y = 0.53 + r * 0.035
            if r in (2, 5):
                g = union(g, ring(-0.175, y + 0.01, 0.012, 0.014, 0.004), ring(-0.135, y + 0.01, 0.012, 0.014, 0.004))
            else:
                g = union(g, lines([((-0.195 + c * 0.017, y), (-0.185 + c * 0.017, y)) for c in range(5) if (r + c) % 4], 0.004))
        carve(cv, g * mono, '#3a2a22', 0.7, 0.0015)
        warm_light(cv, mono, sx, sy, 2.0, '#ff9a50', 0.25)
        for (x, s, d, cl, sk, kw) in ((-0.06, 0.24, 1, '#5a5a4a', SK['tan'], dict(robe='coat', hair='short')),
                                      (0.0, 0.22, 1, '#7a4a3a', SK['fair'], dict(robe='skirt', hair='bun')),
                                      (-0.03, 0.14, 1, '#4a6a7a', SK['brown'], dict(hair='short'))):
            b = lp(cv, x, 0.96, s, d, cloth=cl, skin=sk, legc='#2a2420', expr='still', hairc='#2a1a10', **kw)
            shade_by(cv, b['all'], 0.35)
            rim(cv, b['all'], '#ff8a3a', 1.0, 0.0, 0.7, 0.004)
    return fin(cv, 'gold', 'gold')


@reg
def hz_language_nest():
    """Language Nest: a round woven nest holding three small speech bubbles of different colours."""
    cv = Canvas(8113)
    field(cv, '#e6f0d8', '#6a9a82', cy=0.35, r=0.85)
    cx, cy = 0.5, 0.62
    back = ell(cx, cy, 0.37, 0.11)
    S(cv, back, '#8a6428', bv=0.02, gl=0.2, sh=0.3, ol=0.55)
    cv.over('#3a2410', ell(cx, cy + 0.01, 0.31, 0.075) * 0.9)
    bubbles = [(0.32, 0.47, '#d8342a', -1), (0.52, 0.36, '#36a048', 1), (0.69, 0.48, '#2a64d8', 1)]
    for (x, y, col, d) in bubbles:
        bm = union(ell(x, y, 0.115, 0.095), poly([(x - d * 0.02, y + 0.07), (x - d * 0.075, y + 0.15), (x + d * 0.045, y + 0.08)]))
        S(cv, bm, col, bv=0.04, gl=0.6, sh=0.35, ol=0.6)
        cv.add('#ffffff', ellp(x - 0.04, y - 0.04, 0.035, 0.018, -30) * 0.55)
        for k in (-1, 0, 1):
            D(cv, ell(x + k * 0.04, y + 0.005, 0.014), '#ffffff', bv=0.006, gl=0.5, ol=0.3)
    bowl = union(ell(cx, cy, 0.38, 0.12) * band(cy, 2), ell(cx, cy + 0.0, 0.38, 0.24) * band(cy, 2))
    front = union(bowl, ring(cx, cy, 0.345, 0.095, 0.05) * band(cy - 0.02, 2))
    S(cv, front, '#c8963e', bv=0.04, gl=0.25, sh=0.4, ol=0.6)
    rng = np.random.default_rng(13)
    wv = Z()
    for i in range(16):
        y0 = cy + 0.01 + i * 0.013
        a0, a1 = 10 + rng.random() * 30, 150 + rng.random() * 25
        wv = union(wv, arc(cx + (rng.random() - 0.5) * 0.04, cy - 0.03 + rng.random() * 0.03, 0.36 - i * 0.004, 0.06 + i * 0.012, a0, a1, 0.008))
    cv.mul(wv * front, 0.3)
    cv.add('#ffe4a0', np.clip(shift(wv, 0.0, -0.006) - wv, 0, 1) * front * 0.35)
    tw = Z()
    for (x0, y0, x1, y1) in ((0.12, 0.60, 0.04, 0.55), (0.86, 0.62, 0.95, 0.57), (0.2, 0.7, 0.1, 0.74), (0.8, 0.72, 0.92, 0.75), (0.15, 0.64, 0.09, 0.62)):
        tw = union(tw, line([(x0, y0), (x1, y1)], 0.012))
    S(cv, tw, '#a87a34', bv=0.004, gl=0.3, sh=0.3, ol=0.5)
    return fin(cv, 'steel')


@reg
def hz_living_treasures_atelier():
    """Atelier of Living Treasures: a master's hand guiding a younger hand on a lacquer brush over a red bowl."""
    cv = Canvas(8114)
    field(cv, '#3a2418', '#0a0606', cx=0.45, cy=0.6)
    cv.over('#24140c', band(0.86, 1.05))
    cx, cy = 0.42, 0.66
    bowl = union(ell(cx, cy, 0.31, 0.24) * band(cy, 2), ell(cx, cy, 0.31, 0.08))
    S(cv, bowl, rgrad(cx - 0.12, cy + 0.02, 0.4, '#e8402c', '#6a0c0a'), bv=0.06, gl=0.8, sh=0.45, ol=0.6)
    S(cv, ell(cx, cy + 0.235, 0.12, 0.03), '#5a0a08', bv=0.01, gl=0.5, sh=0.2)
    cv.over('#0c0606', ell(cx, cy, 0.275, 0.06))
    cv.add('#ffffff', ell(cx - 0.05, cy - 0.015, 0.18, 0.02) * 0.08)
    cv.over('#e8b832', ring(cx, cy, 0.29, 0.07, 0.008) * 0.9)
    gold = line(cr([(cx - 0.22, cy + 0.12), (cx - 0.15, cy + 0.07), (cx - 0.06, cy + 0.12), (cx + 0.02, cy + 0.08)], 6), 0.012)
    cv.over('#f2c444', gold * bowl * 0.95)
    cv.add('#ffffff', ellp(cx - 0.17, cy + 0.08, 0.05, 0.016, -25) * 0.5)
    # the brush, tip on the bowl's flank
    tip = (cx + 0.05, cy + 0.08)
    end = (0.86, 0.20)
    S(cv, line([(tip[0] + 0.03, tip[1] - 0.05), end], 0.026), '#c8a060', bv=0.008, gl=0.5, sh=0.35, ol=0.6)
    S(cv, poly([(tip[0], tip[1]), (tip[0] + 0.035, tip[1] - 0.075), (tip[0] + 0.06, tip[1] - 0.06)]), '#1a1210', bv=0.008, gl=0.3, sh=0.2, ol=0.5)
    cv.over('#f2c444', ell(tip[0] + 0.006, tip[1] - 0.006, 0.01) * 0.9)
    # the pupil's hand (pale sleeve) holding the brush
    S(cv, poly([(1.0, 0.62), (0.70, 0.50), (0.66, 0.58), (0.98, 0.78)]), '#ece6da', bv=0.03, gl=0.3, sh=0.35, ol=0.6)
    yh = spoly([(0.56, 0.44), (0.64, 0.40), (0.71, 0.46), (0.70, 0.56), (0.62, 0.58), (0.55, 0.52)], 4)
    S(cv, yh, '#f0c49a', bv=0.03, gl=0.35, sh=0.3, ol=0.6)
    S(cv, line([(0.58, 0.46), (0.52, 0.50), (0.51, 0.53)], 0.03), '#f0c49a', bv=0.012, gl=0.35, sh=0.2, ol=0.55)
    # the master's hand (indigo sleeve) laid over it, guiding
    S(cv, poly([(1.0, 0.18), (0.76, 0.28), (0.74, 0.38), (1.0, 0.36)]), '#22285a', bv=0.03, gl=0.3, sh=0.4, ol=0.6)
    mh = spoly([(0.58, 0.38), (0.66, 0.32), (0.77, 0.33), (0.79, 0.41), (0.70, 0.47), (0.60, 0.46)], 4)
    S(cv, mh, '#b8865e', bv=0.03, gl=0.3, sh=0.35, ol=0.6)
    for (x0, y0, x1, y1) in ((0.62, 0.40, 0.55, 0.45), (0.65, 0.43, 0.58, 0.49)):
        S(cv, line([(x0, y0), (x1, y1)], 0.03), '#b8865e', bv=0.012, gl=0.3, sh=0.2, ol=0.55)
    cv.mul(lines([((0.66, 0.36), (0.72, 0.35)), ((0.68, 0.40), (0.74, 0.39))], 0.004) * mh, 0.35)
    return fin(cv, 'steel')


def voyaging_canoe(cv, cx, base, s, sail='#9a4426', hull='#2a1e1a', people=False, lit=None, hl=1.0):
    """Hokule'a: a double-hulled voyaging canoe sailing to the right, two crab-claw sails, seen three-quarter."""
    T = lambda u, v: (cx + u * s, base + v * s)
    hull_pts = [(u * hl, v) for (u, v) in [(-0.53, -0.17), (-0.48, -0.075), (-0.42, -0.05), (0.42, -0.05), (0.47, -0.075), (0.54, -0.16), (0.51, -0.02),
                (0.40, 0.03), (0.0, 0.045), (-0.40, 0.03), (-0.50, -0.02)]]
    far = [T(u + 0.05, v - 0.075) for (u, v) in hull_pts]
    near = [T(u, v) for (u, v) in hull_pts]
    S(cv, poly(far), darken(hull, 0.15), bv=0.012 * s + 0.002, gl=0.3, sh=0.2, ol=0.6)
    deck = poly([T(-0.36, -0.075), T(0.40, -0.12), T(0.42, -0.085), T(-0.34, -0.04)])
    S(cv, deck, '#8a6440', bv=0.004, gl=0.3, sh=0.2, ol=0.55)
    cv.mul(lines([(T(u, -0.11 + 0.0), T(u - 0.01, -0.05)) for u in np.linspace(-0.3, 0.36, 8)], 0.004) * deck, 0.3)
    masts = [(-0.14, 0.56, 0.16, 0.12), (0.15, 0.64, 0.20, 0.14)]
    sails = []
    for (um, H, back, fwd) in masts:
        tack = T(um, -0.09)
        t1 = T(um - back, -0.09 - H)
        t2 = T(um + fwd, -0.09 - H * 0.86)
        c1 = T(um - back * 0.35, -0.09 - H * 0.55)
        c2 = T(um + fwd * 0.62, -0.09 - H * 0.5)
        sp1 = bez(tack, c1, t1, 14)
        sp2 = bez(tack, c2, t2, 14)
        mid = T(um - back * 0.2 + fwd * 0.4, -0.09 - H * 0.66)
        leech = bez(t1, mid, t2, 12)
        sm = poly(sp1 + leech[1:] + sp2[::-1][1:])
        sails.append((sm, sp1, sp2, tack, t1, t2, H))
    for (sm, sp1, sp2, tack, t1, t2, H) in sails:
        S(cv, sm, vgrad(lighten(sail, 0.12), darken(sail, 0.2), t1[1], tack[1]), bv=0.02 * s, gl=0.25, sh=0.3, ol=0.55)
        seams = lines([(sp1[i], sp2[i]) for i in (5, 8, 11)], 0.003 + 0.004 * s)
        cv.mul(seams * sm, 0.2)
        S(cv, union(line(sp1, 0.012 * s + 0.002), line(sp2, 0.012 * s + 0.002)), '#5a3a22', bv=0.003, gl=0.3, sh=0.15, ol=0.5)
    if people:
        _canoe_crew(cv, T, s, lit)
    S(cv, poly(near), hull, bv=0.014 * s + 0.002, gl=0.35, sh=0.3, ol=0.6)
    cv.over('#c8a060', line([T(-0.42, -0.05), T(0.42, -0.05)], 0.006 * s + 0.0015) * 0.7)
    for u in (-0.27, -0.02, 0.24):
        S(cv, line([T(u, -0.055), T(u + 0.05, -0.13)], 0.014 * s + 0.002), '#6a4a30', bv=0.002, gl=0.3, sh=0.1, ol=0.5)
    if lit is not None:
        cv.add(lit, np.clip(poly(near) - shift(poly(near), -0.004, 0.0), 0, 1) * 0.6)
    return T


def thin_m(pts):
    return line(pts, 0.002)


def _canoe_crew(cv, T, s, lit):
    """The old navigator sitting still on the deck, young crew watching him."""
    x, y = T(0.02, -0.09)
    sc = s * 0.17
    seated(cv, x, y - sc * 0.02, sc, 1, cloth='#e8e0cc', skin=SK['brown'], legc='#3a3028', expr='still', hair='bald', hairc='#e8e4dc', beard='short', beardc='#ece8e0', arms='lap')
    for (u, ss, d, cl, sk, ex) in ((0.22, 0.2, -1, '#c83a2a', SK['tan'], 'calm'), (0.30, 0.19, -1, '#2a6a9a', SK['brown'], 'wonder'), (-0.22, 0.2, 1, '#e8b030', SK['olive'], 'calm')):
        bx, by = T(u, -0.1)
        lp(cv, bx, by, s * ss, d, cloth=cl, skin=sk, legc='#2a2420', expr=ex, hair='short', hairc='#1a120c')


def seated(cv, x, seat_y, s, d=1, cloth='#5a4a3a', skin=None, legc='#2a2a30', shoe='#1e1a16', arms='lap', hr=None, **hk):
    """A person sitting on a chair or a bench whose top is at seat_y, feet on the floor."""
    skin = skin or SK['fair']
    hip = (x, seat_y - s * 0.04)
    neck = (x + d * s * 0.02, seat_y - s * 0.44)
    head = (x + d * s * 0.04, seat_y - s * 0.56)
    lg = ([(x + d * s * 0.2, seat_y - s * 0.03), (x + d * s * 0.2, seat_y + s * 0.27)],
          [(x + d * s * 0.23, seat_y - s * 0.02), (x + d * s * 0.25, seat_y + s * 0.28)])
    if arms == 'lap':
        A = ([(x + d * s * 0.05, seat_y - s * 0.2), (x + d * s * 0.16, seat_y - s * 0.1)], [(x + d * s * 0.08, seat_y - s * 0.19), (x + d * s * 0.19, seat_y - s * 0.09)])
    else:
        A = arms
    b = body(cv, neck, hip, s, d, arms=A, legs=lg, cloth=cloth, skin=skin, legc=legc, shoe=shoe, leg_front=True, head=head, sh=0.25)
    hm = hd(cv, head[0], head[1], hr or s * 0.1, skin, d=d, **hk)
    b['hm'] = hm
    b['head'] = head
    b['all'] = union(b['mask'], hm)
    return b


@reg
def hz_hokulea():
    """Hokule'a: the double-hulled voyaging canoe under a single bright star (splash: at dawn, the navigator)."""
    cv = Canvas(8115)
    hz = 0.55 if ICON else 0.5
    cv.fill(vgrad('#0a1440', '#f0a860', 0.0, hz))
    cv.add('#ffcf80', np.clip(1 - np.abs(YN - hz) / 0.18, 0, 1) * 0.35 * (YN < hz))
    starfield(cv, 60 if ICON else 140, 0.7, mask=np.clip(1 - YN / (hz * 0.8), 0, 1), big=0)
    stx, sty = (0.80, 0.18) if ICON else (1.07, 0.43)
    sunstar(cv, stx, sty, mw(0.012, 0.005), '#ffffff', '#cfe0ff', 4, mw(0.12, 0.06), mw(0.006, 0.0018), 5, 1.0)
    K.sea(cv, '#1e5a9a', hz, '#ffe0b0', 0.55)
    sw = Z()
    for k in range(9):
        y = hz + 0.03 + k * k * 0.006
        sw = union(sw, line([(x, y + 0.006 * math.sin(x * 9 + k)) for x in np.linspace(XMIN - 0.1, XMAX + 0.1, 40)], mw(0.008, 0.004)))
    cv.mul(blur(sw, 0.004), 0.25)
    cv.add('#ffd8a0', np.clip(1 - np.abs(XN - stx) / 0.18, 0, 1) * vmask(hz, hz + 0.25) * (1 - vmask(hz + 0.25, hz + 0.45)) * 0.18)
    if WIDE:
        bm = Z()
        for i, (x, y) in enumerate(((0.86, 0.36), (0.9, 0.38), (0.94, 0.37), (0.98, 0.39), (1.02, 0.385), (1.06, 0.40), (1.1, 0.395))):
            sz = 0.008
            bm = union(bm, line([(x - sz, y - sz * 0.5), (x, y), (x + sz, y - sz * 0.6)], 0.0025))
        cv.over('#1a1410', bm * 0.85)
    if ICON:
        voyaging_canoe(cv, 0.52, 0.80, 0.80, hl=0.85)
    else:
        voyaging_canoe(cv, 0.44, 0.73, 0.78, people=True, lit='#ffd090')
    cv.add('#ffffff', blur(line([(XMIN, 0.78 if ICON else 0.745), (XMAX, 0.78 if ICON else 0.745)], 0.004), 0.004) * 0.15)
    return fin(cv, 'gold', 'gold')


@reg
def hz_long_build_lodge():
    """Lodge of the Long Build: an old sandstone wall, one new pale block set in it, mallet and chisel crossed."""
    cv = Canvas(8116)
    cv.fill('#6a4a2a')
    rng = np.random.default_rng(16)
    bh, bw = 0.16, 0.30
    y = -0.02
    r_ = 0
    while y < 1.05:
        off = (r_ % 2) * bw / 2
        x = -0.25 - off
        while x < 1.2:
            new = (r_ == 2 and abs(x + bw / 2 - 0.5) < 0.05)
            jx, jy = (rng.random() - 0.5) * 0.01, (rng.random() - 0.5) * 0.01
            m = rrect(x + 0.008 + jx, y + 0.008 + jy, x + bw - 0.008, y + bh - 0.008, 0.02 if not new else 0.006)
            if new:
                S(cv, m, '#f6e8c8', bv=0.02, gl=0.4, sh=0.4, ol=0.55)
                cv.add('#ffffff', np.clip(m - shift(m, 0.006, 0.006), 0, 1) * 0.35)
            else:
                c = mix('#c89660', '#9a6e40', rng.random())
                S(cv, m, c, bv=0.03, gl=0.12, sh=0.25, ol=0.45)
                er = np.clip((noise(cv.rng, 30, 2) - 0.58) * 4, 0, 1)
                cv.mul(m * er, 0.35)
            x += bw
        y += bh
        r_ += 1
    cv.add('#ffd890', np.clip(1 - np.sqrt((XN - 0.1) ** 2 + (YN - 0.05) ** 2) / 1.1, 0, 1) * 0.25)
    cv.mul(vmask(0.6, 1.0), 0.35)
    mallet(cv, 0.28, 0.58, 0.42, 45, hl=1.0)
    chisel(cv, 0.74, 0.58, 0.46, 135)
    return fin(cv, 'steel')


@reg
def hz_perpetual_trust():
    """Perpetual Trust House: an old iron strongbox, lid open, a green sapling growing out of the coins inside."""
    cv = Canvas(8117)
    K.interior(cv, '#1e2632', '#5a6a7e', 0.5, 0.35)
    iron, band_ = '#5e646c', '#34383e'
    lid = poly([(0.22, 0.53), (0.74, 0.53), (0.84, 0.26), (0.32, 0.26)])
    S(cv, lid, vgrad('#4a5058', '#2e3238', 0.26, 0.53), bv=0.02, gl=0.3, sh=0.35, ol=0.6)
    cv.over('#2a2e34', poly([(0.27, 0.50), (0.71, 0.50), (0.79, 0.30), (0.35, 0.30)]) * 0.6)
    side = poly([(0.70, 0.56), (0.82, 0.50), (0.82, 0.80), (0.70, 0.87)])
    S(cv, side, darken(iron, 0.25), bv=0.015, gl=0.2, sh=0.35, ol=0.6)
    front = rect(0.18, 0.56, 0.70, 0.87)
    S(cv, front, iron, bv=0.02, gl=0.35, sh=0.4, ol=0.6)
    for x in (0.26, 0.62):
        D(cv, rect(x - 0.025, 0.56, x + 0.025, 0.87), band_, bv=0.006, gl=0.4)
        for yy in (0.6, 0.7, 0.8):
            D(cv, ell(x, yy, 0.009), '#8a9098', bv=0.004, gl=0.7)
    D(cv, rrect(0.40, 0.66, 0.48, 0.76, 0.01), '#c8a040', bv=0.006, gl=0.7)
    cv.over('#1a1206', union(ell(0.44, 0.70, 0.012), rect(0.436, 0.70, 0.444, 0.735)))
    opening = poly([(0.18, 0.56), (0.70, 0.56), (0.82, 0.50), (0.30, 0.50)])
    cv.over('#1a140a', opening)
    rng = np.random.default_rng(17)
    for i in range(16):
        x = 0.27 + rng.random() * 0.46
        y = 0.505 + rng.random() * 0.04 - (x - 0.27) * 0.06
        D(cv, ell(x, y, 0.035, 0.014), mix('#ffd85a', '#c8901c', rng.random()), bv=0.008, gl=0.8, ol=0.45)
    S(cv, union(ell(0.52, 0.505, 0.06, 0.02), ell(0.47, 0.49, 0.04, 0.016)), '#f2c444', bv=0.008, gl=0.8, sh=0.2, ol=0.45)
    stem = line(cr([(0.50, 0.50), (0.51, 0.40), (0.49, 0.30), (0.51, 0.18)], 6), 0.018)
    S(cv, stem, '#6a8a2a', bv=0.006, gl=0.3, sh=0.3, ol=0.55)
    for (x, y, a, sz) in ((0.51, 0.18, -60, 0.06), (0.46, 0.23, -150, 0.07), (0.56, 0.27, -20, 0.075), (0.45, 0.33, 170, 0.07), (0.56, 0.38, 10, 0.06)):
        P = Tf(x, y, a)
        lf = spoly([P(0, 0), P(sz * 0.5, -sz * 0.28), P(sz, 0), P(sz * 0.5, sz * 0.28)], 4)
        S(cv, lf, '#4ab03a', bv=0.02, gl=0.5, sh=0.25, ol=0.55)
        cv.mul(line([P(0.005, 0), P(sz * 0.85, 0)], 0.005) * lf, 0.3)
    cv.glow(ell(0.5, 0.5, 0.15, 0.04), '#ffd860', 0.05, 0.35)
    return fin(cv, 'steel')


def organ_pipe(cv, x, top, mouth_y, foot_y, w, col='#d8dee6'):
    body_ = rect(x - w / 2, top, x + w / 2, foot_y)
    foot = poly([(x - w / 2, foot_y), (x + w / 2, foot_y), (x + w * 0.12, foot_y + w * 1.1), (x - w * 0.12, foot_y + w * 1.1)])
    m = union(body_, foot)
    S(cv, m, hgrad(lighten(col, 0.3), darken(col, 0.45), x - w / 2, x + w / 2), bv=w * 0.3, gl=0.7, sh=0.35, ol=0.55)
    cv.add('#ffffff', rect(x - w * 0.28, top + w * 0.2, x - w * 0.14, foot_y - w * 0.2) * 0.35)
    mouth = poly([(x - w * 0.3, mouth_y), (x + w * 0.3, mouth_y), (x + w * 0.3, mouth_y + w * 0.35), (x, mouth_y + w * 0.55), (x - w * 0.3, mouth_y + w * 0.35)])
    cv.over('#1a1c22', mouth * 0.9)
    cv.over(lighten(col, 0.4), rect(x - w * 0.3, mouth_y + w * 0.35, x + w * 0.3, mouth_y + w * 0.42) * 0.8)
    return m


def sandbag(cv, x, y, s):
    m = spoly([(x - s * 0.5, y), (x - s * 0.55, y - s * 0.3), (x - s * 0.25, y - s * 0.5), (x + s * 0.25, y - s * 0.5), (x + s * 0.55, y - s * 0.3), (x + s * 0.5, y)], 4)
    S(cv, m, '#b08a5a', bv=s * 0.2, gl=0.2, sh=0.35, ol=0.55)
    S(cv, union(ell(x, y - s * 0.52, s * 0.08, s * 0.05), poly([(x - s * 0.06, y - s * 0.55), (x - s * 0.18, y - s * 0.75), (x, y - s * 0.6), (x + s * 0.16, y - s * 0.74), (x + s * 0.06, y - s * 0.55)])),
      '#8a6438', bv=s * 0.04, gl=0.2, sh=0.15, ol=0.5)
    cv.mul(lines([((x - s * 0.3, y - s * 0.38), (x - s * 0.1, y - s * 0.1)), ((x + s * 0.2, y - s * 0.35), (x + s * 0.32, y - s * 0.12))], s * 0.03) * m, 0.2)
    return m


def _organ_church(cv):
    """The Halberstadt organ (splash): the bare transept of Saint Burchardi in winter light."""
    cv.fill(vgrad('#6a6c72', '#4a4a50', 0.0, 1.0))
    rng = np.random.default_rng(81)
    blk = Z()
    for r in range(22):
        y = r * 0.045
        off = (r % 2) * 0.06
        blk = union(blk, line([(XMIN - 0.1, y), (XMAX + 0.1, y)], 0.003))
        blk = union(blk, lines([((x + off, y), (x + off, y + 0.045)) for x in np.arange(XMIN - 0.1, XMAX + 0.1, 0.12)], 0.003))
    cv.mul(blk, 0.25)
    texture(cv, band(-0.1, 1.1), 0.18, 30, 3)
    arch_m = poly([(0.10, 0.82)] + [(0.5 - 0.40 * math.cos(math.radians(a)), 0.36 - 0.36 * math.sin(math.radians(a))) for a in np.linspace(0, 180, 30)] + [(0.90, 0.82)])
    inner = poly([(0.15, 0.82)] + [(0.5 - 0.35 * math.cos(math.radians(a)), 0.37 - 0.32 * math.sin(math.radians(a))) for a in np.linspace(0, 180, 30)] + [(0.85, 0.82)])
    cv.over('#3a3a40', inner)
    cv.over(vgrad('#2a2a30', '#4a4a50', 0.05, 0.8), inner * 0.6)
    cv.shape(sub(arch_m, inner), '#7a7c82', bevel=0.012, gloss=0.15, shadow=0.3, outline=0.45, ow=0.004)
    for (wx, wy) in ((-0.14, 0.12), (0.30, 0.10), (1.14, 0.12)):
        wm = poly([(wx - 0.035, wy + 0.16)] + [(wx - 0.035 * math.cos(math.radians(a)), wy - 0.035 * math.sin(math.radians(a))) for a in np.linspace(0, 180, 16)] + [(wx + 0.035, wy + 0.16)])
        cv.over('#e8f0f8', wm)
        cv.glow(wm, '#dfe8f2', 0.03, 0.5)
    light_cone(cv, -0.14, 0.2, 0.05, 0.35, 0.95, '#e6eef8', 0.18, 0.04)
    light_cone(cv, 1.14, 0.2, 0.78, 1.0, 0.95, '#e6eef8', 0.12, 0.04)
    cv.over(vgrad('#5a5650', '#3a3632', 0.82, 1.0), band(0.82, 1.05))
    cv.add('#e8eef6', blur(poly([(0.05, 0.95), (0.35, 0.95), (0.40, 0.84), (0.15, 0.84)]), 0.03) * 0.15)
    # calendar board on the right wall
    S(cv, rect(0.98, 0.30, 1.17, 0.56), '#2a2420', bv=0.006, gl=0.2, sh=0.4, ol=0.5)
    cal = Z()
    for r in range(8):
        yy = 0.33 + r * 0.028
        cal = union(cal, line([(1.0, yy), (1.06, yy)], 0.003), line([(1.08, yy), (1.15 - 0.01 * (r % 3), yy)], 0.003))
    cv.over('#e8e0cc', cal * 0.8)
    cv.over('#e8b832', line([(1.0, 0.33 + 3 * 0.028), (1.15, 0.33 + 3 * 0.028)], 0.006) * 0.6)
    # the organ in its clear case
    ox, ob = 0.60, 0.80
    S(cv, rect(ox - 0.10, ob - 0.10, ox + 0.10, ob), '#8a6440', bv=0.008, gl=0.3, sh=0.4, ol=0.55)
    for (dx, h, w) in ((-0.07, 0.30, 0.018), (-0.04, 0.42, 0.022), (-0.005, 0.50, 0.026), (0.03, 0.38, 0.022), (0.06, 0.26, 0.018)):
        organ_pipe(cv, ox + dx, ob - 0.10 - h, ob - 0.10 - h * 0.25, ob - 0.11, w, '#c8ced6')
    for (dx, by) in ((-0.06, ob + 0.005), (0.0, ob + 0.0), (0.05, ob + 0.008)):
        S(cv, rect(ox + dx - 0.02, by - 0.008, ox + dx + 0.02, by + 0.004), '#d8c8a0', bv=0.002, sh=0.2)
        sandbag(cv, ox + dx, by - 0.006, 0.03)
    case = rect(ox - 0.13, ob - 0.62, ox + 0.13, ob + 0.02)
    cv.add('#dfeaf4', case * 0.06)
    edge = np.clip(case - erode_m(case, 5), 0, 1)
    cv.add('#f2f8ff', edge * 0.55)
    cv.add('#ffffff', blur(poly([(ox - 0.11, ob - 0.6), (ox - 0.08, ob - 0.6), (ox - 0.12, ob - 0.05), (ox - 0.125, ob - 0.2)]), 0.006) * 0.2)
    wave = line([(ox + 0.14 + t * 0.4, ob - 0.42 + 0.02 * math.sin(t * 9)) for t in np.linspace(0, 1, 40)], 0.004)
    cv.add('#ffe6a8', blur(wave, 0.004) * 0.4)
    # listeners on simple chairs, eyes closed
    for (x, sy, s, d, cl, sk, kw) in ((-0.17, 0.80, 0.24, 1, '#3a4a5a', SK['fair'], dict(hair='bald', hairc='#d8d4cc', beard='short', beardc='#e0dcd4')),
                                      (-0.02, 0.81, 0.25, 1, '#7a3a2a', SK['olive'], dict(hair='bun', hairc='#2a1a12')),
                                      (0.13, 0.79, 0.23, 1, '#4a5a3a', SK['tan'], dict(hair='short', hairc='#1a120c')),
                                      (0.28, 0.82, 0.26, 1, '#5a4a6a', SK['pale'], dict(hair='long', hairc='#8a5a2a')),
                                      (0.90, 0.80, 0.24, -1, '#2a3a4a', SK['brown'], dict(hair='short', hairc='#1a120c')),
                                      (1.06, 0.82, 0.25, -1, '#6a5a3a', SK['fair'], dict(hair='bald', hairc='#e0dcd4', beard='full', beardc='#e8e4dc'))):
        lg = s * 0.29
        chair = union(rect(x - d * 0.02 - 0.008, sy - 0.20, x - d * 0.02 + 0.008, sy + lg), rect(x - 0.03, sy - 0.006, x + 0.09, sy + 0.012) if d > 0 else rect(x - 0.09, sy - 0.006, x + 0.03, sy + 0.012),
                      rect(x + d * 0.07 - 0.006, sy, x + d * 0.07 + 0.006, sy + lg))
        S(cv, chair, '#7a5a3a', bv=0.003, gl=0.3, sh=0.35, ol=0.5)
        b = seated(cv, x, sy, s, d, cloth=cl, skin=sk, legc='#2a2a30', expr='bliss', **kw)
        warm_light(cv, b['all'], -0.14, 0.2, 1.4, '#e8f0ff', 0.25)


@reg
def hz_halberstadt_organ():
    """The Halberstadt Organ: three organ pipes, a sandbag on a pedal, one long sound wave (splash: the church)."""
    cv = Canvas(8118)
    if SPL:
        _organ_church(cv)
        return fin(cv, 'gold', 'gold')
    cv.fill(vgrad('#6e7076', '#3e3e44', 0.0, 1.0))
    blk = union(lines([((0, y), (1, y)) for y in np.arange(0.06, 1.0, 0.12)], 0.006),
                lines([((x + (0.09 if int(y / 0.12) % 2 else 0), y), (x + (0.09 if int(y / 0.12) % 2 else 0), y + 0.12)) for y in np.arange(0.06, 1.0, 0.12) for x in np.arange(0.0, 1.0, 0.18)], 0.006))
    cv.mul(blk, 0.2)
    texture(cv, band(-0.1, 1.1), 0.18, 30, 3)
    cv.add('#e6eef8', blur(poly([(0.0, 0.0), (0.25, 0.0), (0.65, 1.0), (0.3, 1.0)]), 0.06) * 0.18)
    wave1 = line([(0.64 + t * 0.26, 0.50 + 0.045 * math.sin(t * 7.5)) for t in np.linspace(0, 1, 50)], 0.02)
    cv.glow(wave1, '#ffd870', 0.03, 0.6)
    S(cv, wave1, '#ffe6a0', bv=0.006, gl=0.6, sh=0.2, ol=0.4)
    S(cv, rect(0.24, 0.70, 0.66, 0.77), '#8a5e36', bv=0.014, gl=0.3, sh=0.4, ol=0.6)
    for (x, top, w) in ((0.33, 0.33, 0.085), (0.45, 0.16, 0.10), (0.57, 0.27, 0.085)):
        organ_pipe(cv, x, top, 0.52, 0.62, w)
    S(cv, rect(0.20, 0.84, 0.70, 0.88), '#c8b48a', bv=0.01, gl=0.3, sh=0.4, ol=0.6)
    S(cv, rect(0.66, 0.83, 0.72, 0.92), '#6a4a2a', bv=0.006, gl=0.3, sh=0.3, ol=0.55)
    sandbag(cv, 0.40, 0.845, 0.16)
    return fin(cv, 'gold', 'gold')


@reg
def hz_reconstruction_laboratory():
    """Reconstruction Laboratory: a bust half skull, half modelled clay face on its stand, a DNA helix glowing beside."""
    cv = Canvas(8119)
    cv.fill(vgrad('#dfe6ee', '#9aa6b4', 0.0, 0.75))
    cv.over(vgrad('#3a4048', '#1e2228', 0.75, 1.0), band(0.75, 1.05))
    S(cv, rect(-0.1, 0.73, 1.1, 0.77), '#c8ced6', bv=0.008, gl=0.4, sh=0.3, ol=0.5)
    cv.over('#b8c4d0', rect(0.66, 0.12, 0.95, 0.46) * 0.6)
    cv.glow(ell(0.78, 0.45, 0.08, 0.3), '#5ad8ff', 0.06, 0.45)
    X.helix(cv, 0.78, 0.43, s=0.56, c1='#6ae8ff', c2='#1a9ad0', rung='#d0f8ff', ang=0)
    S(cv, ell(0.78, 0.72, 0.08, 0.02), '#4a5260', bv=0.006, gl=0.5, sh=0.3, ol=0.5)
    cv.add('#8af0ff', blur(poly([(0.72, 0.71), (0.84, 0.71), (0.86, 0.16), (0.70, 0.16)]), 0.02) * 0.12)
    S(cv, union(rect(0.36, 0.64, 0.46, 0.74), ell(0.41, 0.74, 0.11, 0.02)), '#5a606a', bv=0.01, gl=0.4, sh=0.35, ol=0.55)
    cx, cy = 0.41, 0.38
    neck = poly([(cx - 0.07, 0.66), (cx - 0.06, 0.54), (cx + 0.06, 0.54), (cx + 0.07, 0.66)])
    head = spoly([(cx, cy - 0.23), (cx + 0.15, cy - 0.17), (cx + 0.18, cy - 0.02), (cx + 0.15, cy + 0.12), (cx + 0.08, cy + 0.22), (cx, cy + 0.25),
                  (cx - 0.08, cy + 0.22), (cx - 0.15, cy + 0.12), (cx - 0.18, cy - 0.02), (cx - 0.15, cy - 0.17)], 5)
    S(cv, union(neck * rect(0, 0, cx, 1), head * rect(0, 0, cx + 0.002, 1)), '#efe6d0', bv=0.05, gl=0.35, sh=0.35, ol=0.6)
    cv.over('#2a1e18', union(ellp(cx - 0.075, cy, 0.05, 0.055), poly([(cx - 0.005, cy + 0.06), (cx - 0.04, cy + 0.12), (cx - 0.005, cy + 0.13)])) * 0.9)
    teeth = rect(cx - 0.09, cy + 0.15, cx, cy + 0.19)
    cv.over('#f6f0e0', teeth)
    cv.mul(lines([((cx - u, cy + 0.15), (cx - u, cy + 0.19)) for u in (0.02, 0.045, 0.07)], 0.004) * teeth, 0.5)
    cv.mul(rect(cx - 0.12, cy + 0.165, cx, cy + 0.172), 0.35)
    clay_m = union(neck * rect(cx, 0, 1, 1), head * rect(cx - 0.002, 0, 1, 1), ellp(cx + 0.02, cy + 0.09, 0.04, 0.05))
    S(cv, clay_m, '#c4683a', bv=0.05, gl=0.3, sh=0.25, ol=0.6)
    cv.over('#2a1410', ellp(cx + 0.075, cy + 0.005, 0.035, 0.012) * 0.8)
    cv.mul(arc(cx + 0.075, cy - 0.005, 0.045, 0.02, 200, 340, 0.008), 0.4)
    cv.mul(line([(cx, cy + 0.17), (cx + 0.07, cy + 0.165)], 0.012), 0.5)
    cv.mul(arc(cx + 0.025, cy + 0.105, 0.03, 0.02, 0, 120, 0.008), 0.35)
    cv.add('#ffffff', ellp(cx + 0.1, cy - 0.12, 0.03, 0.015, -30) * 0.3)
    return fin(cv, 'steel')


@reg
def hz_lineage_archive():
    """Lineage Archive: a family tree of glowing branches drawn on the curved window of a space habitat."""
    cv = Canvas(8120)
    cv.fill(vgrad('#1a2232', '#0a0e16', 0.0, 1.0))
    win = poly([(0.12, 0.92)] + [(0.5 - 0.38 * math.cos(math.radians(a)), 0.42 - 0.32 * math.sin(math.radians(a))) for a in np.linspace(0, 180, 30)] + [(0.88, 0.92)])
    cv.over(vgrad('#0c1a48', '#2a4a9a', 0.1, 0.92), win)
    sm = Z()
    for (x, y) in np.random.default_rng(20).random((40, 2)):
        sm = union(sm, ell(0.12 + x * 0.76, 0.1 + y * 0.6, 0.003 + 0.003 * (x * y > 0.5), soft=1.0))
    cv.add('#ffffff', sm * win * 0.7)
    lim = ell(0.5, 1.75, 1.0) * win
    cv.over(vgrad('#3a8ae8', '#0a2a6a', 0.75, 0.95), lim)
    cv.add('#9ad0ff', np.clip(lim - shift(lim, 0, 0.012), 0, 1) * 0.8)
    pts = {0: [(0.5, 0.86)], 1: [(0.5, 0.64)], 2: [(0.36, 0.50), (0.64, 0.50)], 3: [(0.27, 0.37), (0.43, 0.35), (0.57, 0.35), (0.73, 0.37)],
           4: [(0.22, 0.24), (0.31, 0.22), (0.39, 0.21), (0.46, 0.20), (0.54, 0.20), (0.61, 0.21), (0.69, 0.22), (0.78, 0.24)]}
    br = line([pts[0][0], pts[1][0]], 0.03)
    for lv in (2, 3, 4):
        for i, p in enumerate(pts[lv]):
            par = pts[lv - 1][i // 2] if lv > 2 else pts[1][0]
            br = union(br, line([par, ((par[0] + p[0]) / 2, (par[1] + p[1]) / 2 + 0.02), p], 0.024 - lv * 0.004))
    cv.glow(br, '#ffcf60', 0.03, 0.8)
    cv.over('#ffe6a0', br * 0.95)
    for lv in (1, 2, 3):
        for p in pts[lv]:
            cv.glow(ell(p[0], p[1], 0.02), '#ffd870', 0.02, 0.7)
            D(cv, ell(p[0], p[1], 0.022), '#fff2c0', bv=0.01, gl=0.6, ol=0.3)
    for p in pts[4]:
        cv.glow(ell(p[0], p[1], 0.022), '#7aff8a', 0.025, 0.6)
        D(cv, ell(p[0], p[1], 0.024), '#5ad86a', bv=0.01, gl=0.6, ol=0.35)
    frame_m = sub(union(poly([(0.06, 0.96)] + [(0.5 - 0.44 * math.cos(math.radians(a)), 0.42 - 0.37 * math.sin(math.radians(a))) for a in np.linspace(0, 180, 30)] + [(0.94, 0.96)])), win)
    S(cv, frame_m, '#8a96a6', bv=0.02, gl=0.5, sh=0.3, ol=0.6)
    S(cv, rect(0.04, 0.9, 0.96, 0.97), '#6a7686', bv=0.01, gl=0.4, sh=0.3, ol=0.55)
    return fin(cv, 'steel')


def city_pages(cv, pm_list, rng, rows=10, cols=12, lit_p=0.55):
    """Fill page polygons (4 corner points each: top-left, top-right, bottom-right, bottom-left) with lit windows."""
    lit_polys, dim_polys = [], []
    for corners in pm_list:
        (ax, ay), (bx, by), (cx_, cy_), (dx, dy) = corners
        for r in range(rows):
            for c in range(cols):
                u0, u1 = (c + 0.18) / cols, (c + 0.82) / cols
                v0, v1 = (r + 0.22) / rows, (r + 0.78) / rows

                def at(u, v):
                    top = (ax + (bx - ax) * u, ay + (by - ay) * u)
                    bot = (dx + (cx_ - dx) * u, dy + (cy_ - dy) * u)
                    return (top[0] + (bot[0] - top[0]) * v, top[1] + (bot[1] - top[1]) * v)
                q = [at(u0, v0), at(u1, v0), at(u1, v1), at(u0, v1)]
                (lit_polys if rng.random() < lit_p else dim_polys).append(q)
    return polys(lit_polys, soft=0.5), polys(dim_polys, soft=0.5)


def _book_cylinder(cv):
    """The Book of All Who Lived (splash): down the axis of the archive cylinder, terraces of lit pages, Earth and Moon."""
    vx, vy = 0.5, 0.46
    cv.fill(rgrad(vx, vy, 1.0, '#2a2416', '#06080e', 0.8))
    r0 = 0.10
    win = ell(vx, vy, r0)
    cv.over('#020308', win)
    starfield(cv, 300, 0.9, mask=win, big=0)
    globe(cv, vx - 0.03, vy + 0.012, 0.045, '#2f6fc8', land='#5a9a4a', light=(-0.6, -0.5))
    orb(cv, vx + 0.045, vy - 0.03, 0.014, '#b8b8b4', light=(-0.7, -0.4, 0.5))
    cv.add('#ffffff', np.clip(ring(vx, vy, r0, r0, 0.006), 0, 1) * 0.5)
    rng = np.random.default_rng(2020)
    q = 1.30
    radii = [r0 * q ** i for i in range(12)]
    for i in range(len(radii) - 1):
        ra, rb = radii[i], radii[i + 1]
        k = ra / 0.5
        bandm = sub(ell(vx, vy, rb), ell(vx, vy, ra))
        cv.over(rgrad(vx, vy, rb, '#3a2a14', '#120c08'), bandm * 0.9)
        ledge = ring(vx, vy, rb - 0.004 * k, rb - 0.004 * k, max(0.003, 0.01 * k))
        cv.over('#c8a060', ledge * 0.75)
        rm = (ra + rb) / 2
        ph = (rb - ra) * 0.62
        pw = ph * 0.72
        n = int(2 * math.pi * rm / (pw * 1.5))
        panels, portraits, blanks = [], [], []
        off = rng.random() * 6.28
        for j in range(n):
            a = off + 2 * math.pi * j / n
            ca, sa = math.cos(a), math.sin(a)
            px, py = vx + rm * ca, vy + rm * sa
            ux, uy = -sa, ca
            nx, ny = ca, sa
            corners = [(px - ux * pw / 2 - nx * ph / 2, py - uy * pw / 2 - ny * ph / 2), (px + ux * pw / 2 - nx * ph / 2, py + uy * pw / 2 - ny * ph / 2),
                       (px + ux * pw / 2 + nx * ph / 2, py + uy * pw / 2 + ny * ph / 2), (px - ux * pw / 2 + nx * ph / 2, py - uy * pw / 2 + ny * ph / 2)]
            panels.append(corners)
            if rng.random() < 0.7:
                portraits.append((px - nx * ph * 0.08, py - ny * ph * 0.08, pw * 0.16))
            else:
                blanks.append((px - nx * ph * 0.08, py - ny * ph * 0.08, pw * 0.16))
        pm = polys(panels, soft=0.6)
        cv.glow(pm, '#ffc860', 0.012 + 0.02 * k, 0.35)
        cv.over(rgrad(vx, vy, rb * 1.2, '#fff0c8', '#e8b060'), pm * 0.95)
        hm = ells([(x, y, r, r) for (x, y, r) in portraits], soft=0.6)
        cv.over('#6a4a2a', hm * 0.75)
        if blanks:
            bm = np.clip(ells([(x, y, r * 1.15, r * 1.15) for (x, y, r) in blanks], soft=0.6) - ells([(x, y, r * 0.8, r * 0.8) for (x, y, r) in blanks], soft=0.6), 0, 1)
            cv.over('#a8804a', bm * 0.7)
    # readers drifting along the terraces
    for (x, y, s, ang, cl, sk) in ((0.22, 0.30, 0.15, 30, '#2a6a8a', SK['tan']), (0.78, 0.64, 0.17, -40, '#8a3a4a', SK['fair']),
                                   (0.62, 0.30, 0.08, 70, '#4a8a5a', SK['brown']), (0.36, 0.62, 0.07, -20, '#c8902a', SK['olive']),
                                   (1.08, 0.24, 0.22, 20, '#5a4a8a', SK['pale']), (-0.08, 0.72, 0.24, -30, '#3a7a6a', SK['dark'])):
        if not WIDE and not (0.05 < x < 0.95):
            continue
        floater(cv, x, y, s, ang, cl, sk, lit=(vx, vy, 1.0, '#ffd890'))


def floater(cv, x, y, s, ang, cloth, skin, lit=None, d=1, reach=True):
    """A person drifting weightless; (x, y) the hip, body axis rotated ang degrees clockwise from upright."""
    P = Tf(x, y, ang)
    neck = P(0, -s * 0.34)
    hip = (x, y)
    head = P(0.02 * s * d, -s * 0.45)
    arms = ([P(-0.12 * s * d, -s * 0.22), P(-0.18 * s * d, -s * 0.08)], [P(0.14 * s * d, -s * 0.36), P(0.28 * s * d, -s * 0.48)] if reach else [P(0.1 * s * d, -s * 0.2), P(0.16 * s * d, -s * 0.08)])
    legs = ([P(-0.05 * s * d, s * 0.16), P(-0.12 * s * d, s * 0.32)], [P(0.08 * s * d, s * 0.14), P(0.06 * s * d, s * 0.32)])
    b = body(cv, neck, hip, s, d, arms=arms, legs=legs, cloth=cloth, skin=skin, legc=hexc(darken(cloth, 0.35)), shoe='#2a2420', head=head, sh=0.2, leg_front=True)
    hm = hd(cv, head[0], head[1], s * 0.1, skin, d=d, expr='calm', hair='short', hairc='#2a1a10', tilt=ang)
    m = union(b['mask'], hm)
    if lit is not None:
        lx, ly, lr, lc = lit
        warm_light(cv, m, lx, ly, lr, lc, 0.35)
        dx, dy = lx - x, ly - y
        L = math.hypot(dx, dy) or 1.0
        rim(cv, m, lc, dx / L, dy / L, 0.7, mw(0.006, 0.004))
    return b


@reg
def hz_book_of_all_who_lived():
    """The Book of All Who Lived: an enormous open book in space, its pages lit windows like a city at night
    (splash: inside the archive cylinder)."""
    cv = Canvas(8121)
    if SPL:
        _book_cylinder(cv)
        return fin(cv, 'gold', 'gold')
    K.space(cv, '#0a0c1e', neb='#2a1a4a', nstars=0)
    starfield(cv, 90, 0.8, big=2)
    cx, cy, w, h, ang = 0.53, 0.55, 0.80, 0.44, -8
    cv.glow(ell(cx, cy, w * 0.45, h * 0.5), '#ffcf70', 0.08, 0.35)
    P = Tf(cx, cy, ang)
    hw, hh = w / 2, h / 2
    cov = poly([P(-hw - 0.02, -hh - 0.01), P(0, -hh + 0.03), P(hw + 0.02, -hh - 0.01), P(hw + 0.02, hh + 0.03), P(0, hh + 0.07), P(-hw - 0.02, hh + 0.03)])
    S(cv, cov, '#3a2a1a', bv=0.012, gl=0.3, sh=0.3, ol=0.6)
    pages, corners_l = [], []
    for sg in (-1, 1):
        stack = poly([P(0, -hh + 0.035), P(sg * hw, -hh + 0.0), P(sg * hw, hh + 0.02), P(0, hh + 0.06)])
        D(cv, stack, '#d8b048', bv=0.006, gl=0.6, ol=0.4)
        tl, tr = (P(0, -hh + 0.02), P(sg * hw * 0.96, -hh - 0.03))
        br_, bl = (P(sg * hw * 0.96, hh - 0.0), P(0, hh + 0.04))
        top = [P(sg * hw * 0.96 * t, -hh + 0.02 - 0.05 * math.sin(t * math.pi) - 0.0 * t) for t in np.linspace(0, 1, 9)]
        bot = [P(sg * hw * 0.96 * t, hh + 0.04 - 0.04 * t - 0.04 * math.sin(t * math.pi)) for t in np.linspace(1, 0, 9)]
        pg = poly(top + bot)
        D(cv, pg, '#141c34', bv=0.02, gl=0.15, ol=0.4)
        pages.append(pg)
        a, b_ = P(sg * hw * 0.08, -hh + 0.02), P(sg * hw * 0.9, -hh - 0.0)
        c_, d_ = P(sg * hw * 0.9, hh - 0.04), P(sg * hw * 0.08, hh + 0.01)
        corners_l.append([a, b_, c_, d_] if sg > 0 else [b_, a, d_, c_])
    rng = np.random.default_rng(121)
    lit_m, dim_m = city_pages(cv, corners_l, rng, rows=13, cols=12, lit_p=0.55)
    pgm = union(*pages)
    cv.add('#ffb040', pgm * np.clip(noise(cv.rng, 5, 2) - 0.3, 0, 1) * 0.25)
    cv.over('#2a3450', dim_m * pgm * 0.7)
    cv.glow(lit_m * pgm, '#ffc860', 0.012, 0.6)
    cv.over('#ffe2a0', lit_m * pgm * np.clip(0.45 + 0.8 * noise(cv.rng, 14, 2), 0, 1))
    cv.mul(blur(line([P(0, -hh + 0.02), P(0, hh + 0.05)], 0.02), 0.01) * pgm, 0.5)
    return fin(cv, 'gold', 'gold')


# ============================================================== DK projects (icon + splash)
def _catalogue_hall(cv):
    """The Universal Catalogue (splash): a hall of oak card cabinets fading into walls of glowing data panels."""
    k, E, hy = 0.5, 1.0, 0.42

    def cP(X_, Y_, Z_):
        return (0.5 + X_ * k / Z_, hy + (E - Y_) * k / Z_)
    cv.fill(rgrad(0.5, hy, 1.0, '#3a5a8a', '#140e0a', 0.7))
    fy = cP(0, 0, 14)[1]
    cv.over(vgrad('#2a2018', '#6a4a30', fy, 1.0), band(fy, 1.05))
    cv.add('#ffd890', np.clip(1 - np.abs(XN - 0.5) / 0.3, 0, 1) * vmask(fy, 1.0) * 0.15)
    for sg in (-1, 1):
        Xw = sg * 1.5
        oak, blue = [], []
        handles = []
        for zi in range(26):
            z0 = 0.55 + zi * 0.28
            z1 = z0 + 0.26
            far = z0 > 4.6
            for yi in range(15):
                y0 = yi * 0.17
                y1 = y0 + 0.155
                q = [cP(Xw, y1, z0), cP(Xw, y1, z1), cP(Xw, y0, z1), cP(Xw, y0, z0)]
                (blue if far else oak).append(q)
                if not far:
                    hx, hyy = cP(Xw, (y0 + y1) / 2, (z0 + z1) / 2)
                    handles.append((hx, hyy, 0.012 * k / z0 + 0.0008, 0.008 * k / z0 + 0.0006))
        back = poly([cP(Xw, 0, 0.5), cP(Xw, 2.6, 0.5), cP(Xw, 2.6, 8.0), cP(Xw, 0, 8.0)])
        cv.over('#1a120c', back)
        om = polys(oak, soft=0.5)
        cv.shape(om, hgrad('#a87444', '#6a4428', 0.5 + sg * 0.75, 0.5 + sg * 0.1) if sg > 0 else hgrad('#6a4428', '#a87444', 0.4, -0.25),
                 bevel=0.003, gloss=0.3, shadow=0, outline=0.4, ow=0.003, grad=0)
        cv.over('#d8b048', ells(handles, soft=0.5) * 0.9)
        bm = polys(blue, soft=0.5)
        cv.glow(bm, '#6ac8ff', 0.012, 0.6)
        cv.over(rgrad(0.5, hy, 0.3, '#bfe8ff', '#3a8ae8'), bm * 0.9)
    vault = Z()
    for zi in range(12):
        z = 0.6 + zi * 0.6
        pts = [cP(1.5 * math.cos(math.radians(a)), 2.6 + 0.9 * math.sin(math.radians(a)), z) for a in np.linspace(0, 180, 20)]
        vault = union(vault, line(pts, max(0.002, 0.03 * k / z)))
    cv.shape(vault, '#8a6a44', bevel=0.002, gloss=0.3, shadow=0, outline=0.4, ow=0.003, grad=0)
    cv.add('#ffe0a0', vault * 0.15)
    tz0, tz1 = 0.9, 5.0
    table = poly([cP(-0.35, 0.42, tz0), cP(0.35, 0.42, tz0), cP(0.35, 0.42, tz1), cP(-0.35, 0.42, tz1)])
    S(cv, table, '#5a3a22', bv=0.004, gl=0.4, sh=0.4, ol=0.5)
    cv.shape(poly([cP(-0.35, 0.42, tz0), cP(0.35, 0.42, tz0), cP(0.35, 0.36, tz0), cP(-0.35, 0.36, tz0)]), '#3a2414', bevel=0.002, shadow=0, outline=0.4, ow=0.003)
    for (z, x) in ((1.2, -0.15), (1.7, 0.12), (2.4, -0.1), (3.2, 0.1)):
        tx, ty = cP(x, 0.42, z)
        sc = k / z
        S(cv, rect(tx - 0.12 * sc, ty - 0.06 * sc, tx + 0.12 * sc, ty), '#8a5a30', bv=0.002, gl=0.3, sh=0.3)
        cv.over('#f2ead6', lines([((tx - 0.1 * sc + i * 0.025 * sc, ty - 0.1 * sc), (tx - 0.1 * sc + i * 0.025 * sc, ty - 0.03 * sc)) for i in range(9)], max(0.0015, 0.008 * sc)))
    for (z, x) in ((1.45, 0.05), (2.8, -0.05)):
        tx, ty = cP(x, 0.42, z)
        sc = k / z
        cv.glow(ell(tx, ty - 0.2 * sc, 0.04 * sc), '#8ae8ff', 0.04 * sc, 0.8)
        light_cone(cv, tx, ty - 0.35 * sc, tx - 0.1 * sc, tx + 0.1 * sc, ty, '#9ae8ff', 0.4, 0.004)
        rng = np.random.default_rng(int(z * 10))
        sp = ells([(tx + (rng.random() - 0.5) * 0.2 * sc, ty - (0.3 + rng.random() * 0.8) * sc, 0.006 * sc + 0.001, 0.006 * sc + 0.001) for _ in range(18)], soft=1.0)
        cv.add('#ffe8a0', sp)
        cv.glow(sp, '#ffd060', 0.006, 0.5)
    people = [(-0.95, 0.9, 1, 'clerk', None), (0.95, 1.0, -1, 'archivist', None), (-0.55, 1.6, 1, 'woman1900', None),
              (0.6, 1.9, -1, 'modern2', None), (-1.1, 2.6, -1, 'clerk2', (-1.5, 1.05, 2.6)), (0.95, 3.3, -1, 'modern3', None)]
    people.sort(key=lambda p: -p[1])
    for (X_, Z_, d, kind, drawer) in people:
        bx, by = cP(X_, 0, Z_)
        s = 0.95 * k / Z_
        if drawer is not None:
            dx_, dy_, dz_ = drawer
            dq = [cP(dx_ - 0.0, dy_ + 0.13, dz_), cP(dx_ * 0.82, dy_ + 0.13, dz_), cP(dx_ * 0.82, dy_, dz_), cP(dx_, dy_, dz_)]
            S(cv, poly(dq), '#b07a48', bv=0.003, gl=0.3, sh=0.3, ol=0.5)
        if kind.startswith('clerk'):
            lp(cv, bx, by, s, d, cloth='#2a2a30', skin=SK['fair'] if kind != 'clerk2' else SK['olive'], robe='coat', legc='#1e1e24', coll='tie',
               collc='#f4f2ec', tiec='#3a2a2a', expr='calm', hair='short', hairc='#3a2a1a', arms=([(-0.1, -0.5), (-0.1, -0.37)], [(0.16, -0.55), (0.3, -0.56)]))
        elif kind.startswith('woman1900'):
            lp(cv, bx, by, s, d, cloth='#f2ece0', skin=SK['pale'], robe='long', robec='#3a3036', legc='#2a2024', expr='calm', hair='bun', hairc='#5a3a1e',
               arms=([(-0.1, -0.5), (-0.1, -0.37)], [(0.14, -0.5), (0.22, -0.45)]))
        else:
            lp(cv, bx, by, s, d, cloth={'archivist': '#2a8a9a', 'modern2': '#c8603a', 'modern3': '#5a6aa8'}[kind], skin={'archivist': SK['brown'], 'modern2': SK['tan'], 'modern3': SK['fair']}[kind],
               legc='#2a3040', expr='calm', hair='short', hairc='#1a120c', arms=([(-0.1, -0.5), (-0.1, -0.37)], [(0.16, -0.52), (0.28, -0.5)]))
    cv.add('#7ab8ff', rmask(0.5, hy, 0.45) * 0.12)


@reg
def hz_proj_dk_catalogue():
    """The Universal Catalogue: a long card-index drawer pulled open, its cards rising as points of light
    (splash: the hall of card cabinets)."""
    cv = Canvas(8122)
    if SPL:
        _catalogue_hall(cv)
        return fin(cv, 'gold', 'gold')
    field(cv, '#4a3424', '#0e0a08', cy=0.3)
    # drawer pulled toward the viewer, seen from above the front
    fl, fr_, fb, ft = 0.18, 0.82, 0.92, 0.74
    bl, br_, bt = 0.34, 0.66, 0.36
    inside = poly([(fl + 0.05, ft), (fr_ - 0.05, ft), (br_ - 0.025, bt + 0.02), (bl + 0.025, bt + 0.02)])
    S(cv, poly([(fl, ft), (bl, bt), (bl + 0.035, bt), (fl + 0.05, ft)]), '#8a5a30', bv=0.006, gl=0.3, sh=0.3, ol=0.55)
    S(cv, poly([(fr_, ft), (br_, bt), (br_ - 0.035, bt), (fr_ - 0.05, ft)]), '#6a4424', bv=0.006, gl=0.3, sh=0.3, ol=0.55)
    S(cv, poly([(bl, bt), (br_, bt), (br_ - 0.01, bt + 0.03), (bl + 0.01, bt + 0.03)]), '#7a4e2a', bv=0.004, gl=0.3, sh=0.2, ol=0.5)
    cv.over('#2a1a0e', inside)
    N = 14
    for i in range(N, -1, -1):
        t = i / float(N)
        y = ft - (ft - bt - 0.04) * t
        xl = fl + 0.05 + (bl + 0.025 - fl - 0.05) * t
        xr = fr_ - 0.05 + (br_ - 0.025 - fr_ + 0.05) * t
        h = 0.07 * (1 - 0.45 * t)
        tab = (i % 4 == 1)
        cm = poly([(xl, y), (xr, y), (xr, y - h), (xl, y - h)])
        if tab:
            tx = xl + (xr - xl) * (0.2 + 0.25 * (i % 3))
            cm = union(cm, rect(tx, y - h - 0.02 * (1 - 0.45 * t), tx + (xr - xl) * 0.18, y - h + 0.002))
        D(cv, cm, '#f2e8d0' if not tab else '#e8d2a0', bv=0.004, gl=0.2, ol=0.45)
        cv.mul(line([(xl + 0.02, y - h * 0.5), (xr - 0.05, y - h * 0.5)], 0.004) * cm * (0 if tab else 1), 0.15)
    rng = np.random.default_rng(22)
    for j in range(7):
        t = j / 6.0
        x = 0.5 + (rng.random() - 0.5) * 0.18 + t * 0.12
        y = 0.33 - t * 0.22
        w = 0.14 * (1 - t * 0.7)
        a = 1 - t * 0.85
        cm = rot(rect(x - w / 2, y - w * 0.35, x + w / 2, y + w * 0.35), (rng.random() - 0.5) * 50, x, y)
        cv.glow(cm, '#ffd870', 0.02, 0.5 * a + 0.2)
        cv.over('#fff4d8', cm * a)
    sp = ells([(0.42 + rng.random() * 0.45, 0.08 + rng.random() * 0.26, r, r) for r in (0.004 + 0.008 * rng.random(26))], soft=1.0)
    cv.glow(sp, '#ffd060', 0.012, 0.8)
    cv.add('#fff6d8', sp)
    front = poly([(fl, ft), (fr_, ft), (fr_ + 0.01, fb), (fl - 0.01, fb)])
    S(cv, front, vgrad('#b07a48', '#7a4e2a', ft, fb), bv=0.016, gl=0.35, sh=0.4, ol=0.6)
    S(cv, rrect(0.40, ft + 0.035, 0.60, ft + 0.075, 0.008), '#d8b048', bv=0.006, gl=0.8, sh=0.3, ol=0.5)
    cv.over('#f2ead6', rect(0.43, ft + 0.043, 0.57, ft + 0.067) * 0.85)
    S(cv, arc(0.5, ft + 0.12, 0.06, 0.035, 0, 180, 0.014), '#d8b048', bv=0.004, gl=0.8, sh=0.3, ol=0.5)
    return fin(cv, 'gold', 'gold')


def archive_case(cv, x, y, s, glow=0.6):
    """A sealed archive case of glass and metal, centre bottom at (x, y), width s."""
    w, h = s, s * 0.62
    body_ = rect(x - w / 2, y - h, x + w / 2, y)
    cv.glow(body_, '#8ae8ff', s * 0.25, glow * 0.6)
    cv.over('#bfe8f8', body_ * 0.35)
    for i in range(5):
        px = x - w * 0.32 + i * w * 0.16
        cv.over('#e8faff', rect(px - w * 0.03, y - h * 0.82, px + w * 0.03, y - h * 0.12) * 0.85)
    cv.add('#8ae8ff', body_ * 0.12)
    fr_m = union(sub(body_, rect(x - w / 2 + s * 0.06, y - h + s * 0.06, x + w / 2 - s * 0.06, y - s * 0.06)),
                 *[rect(cx_ - s * 0.09, cy_ - s * 0.09, cx_ + s * 0.09, cy_ + s * 0.09) for cx_ in (x - w / 2 + s * 0.04, x + w / 2 - s * 0.04) for cy_ in (y - h + s * 0.04, y - s * 0.04)])
    S(cv, fr_m, '#b8c2cc', bv=s * 0.03, gl=0.7, sh=0.3, ol=0.55)
    return body_


def glove(cv, x, y, s, d=1, col='#e8e8e2', cuff='#8a8e96', down=True):
    """A gloved hand reaching down (or in) to hold something at (x, y)."""
    T = lambda u, v: (x + d * u * s, y + v * s)
    S(cv, poly([T(0.1, -1.0), T(0.4, -1.0), T(0.3, -0.35), T(0.05, -0.35)]), cuff, bv=s * 0.08, gl=0.3, sh=0.3, ol=0.55)
    pm = spoly([T(0.0, -0.4), T(0.32, -0.42), T(0.36, -0.1), T(0.2, 0.08), T(-0.05, 0.05), T(-0.1, -0.15)], 4)
    S(cv, pm, col, bv=s * 0.12, gl=0.35, sh=0.3, ol=0.55)
    S(cv, line([T(-0.05, -0.2), T(-0.16, 0.02), T(-0.12, 0.12)], s * 0.14), col, bv=s * 0.05, gl=0.35, sh=0.2, ol=0.55)


def _copies_panorama(cv):
    """The Copies on Every World (splash): four bays, one archive case set into its cradle on each world."""
    xs = [XMIN, XMIN + 0.375, XMIN + 0.75, XMIN + 1.125, XMAX]
    worlds = ['earth', 'moon', 'mars', 'habitat']
    case_y = 0.70
    centres = []
    for i, wname in enumerate(worlds):
        x0, x1 = xs[i], xs[i + 1]
        cx = (x0 + x1) / 2
        centres.append(cx)
        panel = rect(x0, 0, x1, 1)
        sub_cv = Canvas(900 + i)
        if wname == 'earth':
            sub_cv.fill(vgrad('#3a7ac8', '#cfe6f6', 0.0, 0.62))
            n = noise(sub_cv.rng, 5, 3)
            sub_cv.over('#ffffff', np.clip((n - 0.55) * 2.2, 0, 1) * 0.5 * (YN < 0.6))
            K.hills(sub_cv, 0.58, '#5a8a4a', 0.03, 4)
            sub_cv.over(vgrad('#9aa0a8', '#5a5e66', 0.68, 1.0), band(0.68, 1.05))
            sub_cv.over('#e8c030', lines([((x, 0.9), (x + 0.04, 0.9)) for x in np.arange(x0, x1, 0.08)], 0.006) * 0.8)
        elif wname == 'moon':
            sub_cv.fill(vgrad('#02030a', '#0a0c18', 0.0, 0.6))
            starfield(sub_cv, 120, 0.8, big=0)
            globe(sub_cv, cx + 0.08, 0.16, 0.05, '#2f6fc8', land='#5a9a4a')
            sub_cv.over(vgrad('#a8a8a2', '#5a5a56', 0.56, 0.7), band(0.56, 0.72))
        elif wname == 'mars':
            sub_cv.fill(vgrad('#8a5a3c', '#e8b080', 0.0, 0.58))
            K.hills(sub_cv, 0.56, '#a8502c', 0.04, 4)
            sub_cv.over(vgrad('#c8643a', '#7a3a1e', 0.6, 0.72), band(0.6, 0.72))
        else:
            sub_cv.fill(vgrad('#04060e', '#0c1430', 0.0, 0.7))
            starfield(sub_cv, 120, 0.8, big=0)
            hm = sub(ellp(cx, 0.3, 0.14, 0.05, -10), ellp(cx, 0.3, 0.11, 0.032, -10))
            sub_cv.shape(hm, '#c8ccd4', bevel=0.006, gloss=0.5, shadow=0, outline=0.4, ow=0.003)
            sub_cv.add('#ffd890', np.clip(hm - shift(hm, 0.004, 0), 0, 1) * 0.6)
            sub_cv.add('#ffffff', line([(cx, 0.25), (cx, 0.35)], 0.003) * 0.6)
        if wname != 'earth':
            bay = sub(rect(x0, 0, x1, 1), rrect(x0 + 0.05, 0.06, x1 - 0.05, 0.72, 0.04))
            sub_cv.shape(bay, vgrad('#5a6270', '#2a2e36', 0.0, 1.0), bevel=0.012, gloss=0.3, shadow=0.4, outline=0.5, ow=0.004)
            ribs = lines([((x, 0.72), (x, 1.0)) for x in np.arange(x0 + 0.03, x1, 0.06)], 0.003)
            sub_cv.mul(ribs * band(0.72, 1.0), 0.25)
            sub_cv.over(vgrad('#3a3e46', '#1a1c22', 0.72, 1.0), band(0.76, 1.05) * rect(x0, 0, x1, 2))
        cv.img = cv.img * (1 - panel[..., None]) + sub_cv.img * panel[..., None]
        cv.shape(rect(x0 - 0.008, 0, x0 + 0.008, 1), '#3a3e46', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.5, ow=0.004)
    linkm = Z()
    for i in range(3):
        a, b_ = centres[i], centres[i + 1]
        linkm = union(linkm, line([(a + 0.06, case_y - 0.04), ((a + b_) / 2, case_y - 0.12), (b_ - 0.06, case_y - 0.04)], 0.004))
    for i, cx in enumerate(centres):
        cr_m = union(rect(cx - 0.085, case_y, cx + 0.085, case_y + 0.03), rect(cx - 0.085, case_y - 0.05, cx - 0.07, case_y + 0.03), rect(cx + 0.07, case_y - 0.05, cx + 0.085, case_y + 0.03),
                     rect(cx - 0.05, case_y + 0.03, cx - 0.035, case_y + 0.09), rect(cx + 0.035, case_y + 0.03, cx + 0.05, case_y + 0.09))
        S(cv, cr_m, '#6a7280', bv=0.006, gl=0.5, sh=0.4, ol=0.55)
        archive_case(cv, cx, case_y - 0.004 - (0.02 if i % 2 else 0.0), 0.13)
        suit = i > 0
        glove(cv, cx - 0.08, case_y - 0.05, 0.09, 1, '#f2f2ec' if suit else '#f0d0b0', '#c8ccd4' if suit else '#3a5a8a')
        glove(cv, cx + 0.08, case_y - 0.05, 0.09, -1, '#f2f2ec' if suit else '#f0d0b0', '#c8ccd4' if suit else '#3a5a8a')
    cv.glow(linkm, '#ffd870', 0.01, 0.8)
    cv.add('#fff0c0', linkm * 0.9)


@reg
def hz_proj_dk_copies():
    """The Copies on Every World: five identical books in a ring around a tiny Earth, linked by thin lines
    (splash: the cases set into their cradles on Earth, the Moon, Mars and in a habitat)."""
    cv = Canvas(8123)
    if SPL:
        _copies_panorama(cv)
        return fin(cv, 'gold', 'gold')
    field(cv, '#1a2a5a', '#04081a', cy=0.5)
    starfield(cv, 50, 0.6, big=0)
    R = 0.30
    pts = [(0.5 + R * math.cos(math.radians(a)), 0.52 + R * 0.92 * math.sin(math.radians(a))) for a in (-90, -18, 54, 126, 198)]
    ring_m = line(pts + [pts[0]], 0.008)
    cv.glow(ring_m, '#ffd870', 0.02, 0.6)
    cv.add('#ffe6a0', ring_m * 0.8)
    cv.glow(ell(0.5, 0.52, 0.12), '#6ab0ff', 0.05, 0.5)
    globe(cv, 0.5, 0.52, 0.12, '#2f6fc8', land='#4f9a4a', light=(-0.5, -0.6))
    for (x, y) in pts:
        bw, bh = 0.075, 0.10
        cover = poly([(x - bw, y - bh * 0.55), (x + bw * 0.55, y - bh * 0.62), (x + bw * 0.6, y + bh * 0.55), (x - bw, y + bh * 0.62)])
        pages = poly([(x + bw * 0.55, y - bh * 0.62), (x + bw * 0.95, y - bh * 0.5), (x + bw * 0.98, y + bh * 0.45), (x + bw * 0.6, y + bh * 0.55)])
        S(cv, cover, '#2a5ac8', bv=0.016, gl=0.5, sh=0.35, ol=0.6)
        D(cv, pages, '#f4ecd8', bv=0.006, gl=0.2, ol=0.5)
        cv.mul(lines([((x + bw * 0.6, y + k * bh * 0.2), (x + bw * 0.95, y + k * bh * 0.19)) for k in (-2, -1, 0, 1, 2)], 0.003) * pages, 0.25)
        D(cv, union(rect(x - bw * 0.7, y - bh * 0.3, x + bw * 0.3, y - bh * 0.22), rect(x - bw * 0.7, y + bh * 0.22, x + bw * 0.3, y + bh * 0.3)), '#f0c040', bv=0.003, gl=0.7, ol=0.3)
        D(cv, ell(x - bw * 0.2, y, bw * 0.22), '#f0c040', bv=0.006, gl=0.7, ol=0.35)
    return fin(cv, 'gold', 'gold')


def _deposit_crater(cv, wide):
    cv.fill(vgrad('#000000', '#05060a', 0.0, 0.5))
    starfield(cv, 110 if not ICON else 40, 0.7, mask=np.clip(1 - YN / 0.32, 0, 1), big=0)
    rim_y = 0.30 if ICON else 0.24
    prof = [(x, rim_y + 0.03 * math.sin(x * 7) + 0.02 * math.sin(x * 17 + 1)) for x in np.linspace(XMIN - 0.1, XMAX + 0.1, 60)]
    wallm = poly(prof + [(XMAX + 0.1, 1.1), (XMIN - 0.1, 1.1)])
    cv.over(vgrad('#14151a', '#060608', rim_y, 0.7), wallm)
    texture(cv, wallm, 0.5, 30, 3)
    rimline = line(prof, mw(0.012, 0.004))
    lit_seg = np.clip(1 - np.abs(XN - (0.62 if ICON else 0.75)) / (0.42 if ICON else 0.7), 0, 1)
    cv.add('#ffffff', rimline * lit_seg * 1.0)
    cv.glow(rimline * lit_seg, '#e8eef8', mw(0.02, 0.01), 0.6)
    cv.add('#c8d0dc', blur(rimline * lit_seg, 0.02) * 0.2)
    floor_y = 0.62 if ICON else 0.66
    fm = band(floor_y, 1.1)
    cv.over(vgrad('#0e0f12', '#1a1b20', floor_y, 1.0), fm)
    texture(cv, fm, 0.5, 40, 3)


@reg
def hz_proj_dk_deep_deposit():
    """The Deep-Future Deposit: a sealed capsule in the dark floor of a lunar crater, sunlight only on the rim
    (splash: the vault, two astronauts and a rover with their lamps)."""
    cv = Canvas(8124)
    _deposit_crater(cv, WIDE)
    if ICON:
        cv.mul(blur(ell(0.5, 0.83, 0.22, 0.05), 0.02), 0.6)
        S(cv, ell(0.5, 0.82, 0.2, 0.045), '#2a2c32', bv=0.01, gl=0.3, sh=0.3, ol=0.55)
        cap_m = union(rect(0.41, 0.50, 0.59, 0.80), ell(0.5, 0.50, 0.09, 0.07), ell(0.5, 0.80, 0.09, 0.025))
        S(cv, cap_m, hgrad('#e8eef4', '#4a5058', 0.40, 0.60), bv=0.05, gl=0.9, sh=0.4, ol=0.6)
        cv.mul(union(line([(0.41, 0.6), (0.59, 0.6)], 0.006), line([(0.41, 0.72), (0.59, 0.72)], 0.006)) * cap_m, 0.4)
        cv.add('#ffffff', ellp(0.47, 0.47, 0.035, 0.015, -20) * 0.8)
        cv.add('#ffffff', rect(0.44, 0.52, 0.455, 0.78) * 0.25)
        return fin(cv, 'gold', 'gold')
    vx, vy = 0.5, 0.80
    cv.mul(band(0.3, 1.1), 0.35)
    for (cx_, cy_, rx_) in ((0.40, 0.84, 0.16), (0.60, 0.84, 0.16), (0.72, 0.86, 0.12)):
        cv.add('#e8eef8', blur(ell(cx_, cy_, rx_, rx_ * 0.18), 0.02) * 0.35)
    S(cv, ell(vx, vy + 0.02, 0.2, 0.035), '#2a2c32', bv=0.006, gl=0.3, sh=0.4, ol=0.55)
    vault = union(rect(vx - 0.13, vy - 0.24, vx + 0.13, vy), ell(vx, vy - 0.24, 0.13, 0.03))
    S(cv, vault, hgrad('#8a929e', '#22252c', vx - 0.13, vx + 0.13), bv=0.02, gl=0.9, sh=0.4, ol=0.6)
    cv.add('#f2f6ff', vault * (np.clip(1 - np.abs(XN - (vx - 0.07)) / 0.05, 0, 1) + np.clip(1 - np.abs(XN - (vx + 0.06)) / 0.04, 0, 1) * 0.7) * 0.45)
    door = rrect(vx - 0.06, vy - 0.19, vx + 0.06, vy - 0.01, 0.01)
    S(cv, door, '#9aa2ac', bv=0.008, gl=0.8, sh=0.2, ol=0.55)
    eng = union(ring(vx - 0.025, vy - 0.15, 0.012, 0.012, 0.0025), ring(vx + 0.025, vy - 0.15, 0.007, 0.007, 0.0025),
                lines([((vx - 0.045, vy - 0.115), (vx + 0.045, vy - 0.115)), ((vx - 0.045, vy - 0.035), (vx + 0.045, vy - 0.035))], 0.0025),
                ells([(vx - 0.04 + i * 0.012, vy - 0.08, 0.003, 0.003) for i in range(7) if i % 3 != 2]),
                lines([((vx - 0.04 + i * 0.012, vy - 0.065), (vx - 0.04 + i * 0.012, vy - 0.05)) for i in range(7)], 0.002))
    carve(cv, eng * door, '#3a3e46', 0.8, 0.0015)
    for (ax, d) in ((0.16, 1), (0.84, -1)):
        hx, hy = ax + d * 0.02, 0.645
        light_cone(cv, hx, hy, vx - d * 0.02 - 0.07, vx - d * 0.02 + 0.07, vy - 0.10, '#ffffff', 0.55, 0.012)
    rx, ry = 1.05, 0.83
    light_cone(cv, rx - 0.08, ry - 0.08, vx + 0.06, vx + 0.18, vy - 0.02, '#f2f6ff', 0.45, 0.012)
    cv.add('#e8f0ff', blur(vault, 0.01) * vault * 0.25)
    cv.add('#ffffff', ellp(vx - 0.06, vy - 0.24, 0.05, 0.01, 0) * 0.6)
    S(cv, rrect(rx - 0.09, ry - 0.07, rx + 0.07, ry - 0.02, 0.01), '#d8dce2', bv=0.006, gl=0.6, sh=0.35, ol=0.55)
    for wx in (rx - 0.06, rx - 0.0, rx + 0.05):
        S(cv, ell(wx, ry - 0.01, 0.02), '#3a3c42', bv=0.006, gl=0.4, sh=0.3, ol=0.55)
    S(cv, union(line([(rx - 0.05, ry - 0.07), (rx - 0.06, ry - 0.12)], 0.004), rect(rx - 0.085, ry - 0.13, rx - 0.04, ry - 0.11)), '#9aa0a8', bv=0.002, sh=0.2)
    cv.glow(ell(rx - 0.09, ry - 0.08, 0.01), '#ffffff', 0.02, 0.9)
    for (ax, d) in ((0.16, 1), (0.84, -1)):
        b = suited(cv, ax, 0.86, 0.26, d, dark=0.45)
        hx, hy = b['head']
        cv.glow(ell(hx + d * 0.02, hy, 0.008), '#ffffff', 0.02, 0.9)
        cv.add('#ffffff', ell(hx + d * 0.02, hy, 0.006))
        rim(cv, b['all'], '#c8d4e4', -d, 0.0, 0.5, 0.004)
    return fin(cv, 'gold', 'gold')


# ============================================================== DF technologies (azure emblems)
def glass_edges(cv, m, k=7, a=0.55, hl=None):
    """Make a mask read as clear glass: bright rim, a soft streak of reflected light."""
    cv.add('#ffffff', np.clip(m - erode_m(m, k), 0, 1) * a)
    if hl is not None:
        cv.add('#ffffff', blur(hl, 0.008) * m * 0.45)


@reg
def hz_tech_habitat_biosecurity():
    """A sealed glass dome on a dark base, a green sprig inside, a soft violet ring of light around its rim."""
    cv = Canvas(8201)
    field(cv, '#24506a', '#06121e', cy=0.45)
    S(cv, union(rect(0.20, 0.75, 0.80, 0.85), ell(0.5, 0.85, 0.30, 0.04), ell(0.5, 0.75, 0.30, 0.05)), '#22262e', bv=0.02, gl=0.4, sh=0.45, ol=0.6)
    rg = ring(0.5, 0.75, 0.29, 0.05, 0.02)
    cv.glow(rg, '#b070ff', 0.04, 0.9)
    cv.add('#e0c0ff', rg * 0.9)
    stem = line(cr([(0.5, 0.75), (0.49, 0.62), (0.52, 0.50), (0.50, 0.36)], 6), 0.02)
    S(cv, stem, '#4a7a2a', bv=0.006, gl=0.3, sh=0.25, ol=0.55)
    for (x, y, a, sz) in ((0.50, 0.36, -95, 0.08), (0.49, 0.47, -160, 0.10), (0.52, 0.53, -20, 0.10), (0.49, 0.62, 175, 0.09), (0.51, 0.66, 5, 0.08)):
        P = Tf(x, y, a)
        lf = spoly([P(0, 0), P(sz * 0.5, -sz * 0.3), P(sz, 0), P(sz * 0.5, sz * 0.3)], 4)
        S(cv, lf, '#4cc04a', bv=0.02, gl=0.5, sh=0.2, ol=0.55)
        cv.mul(line([P(0.005, 0), P(sz * 0.85, 0)], 0.005) * lf, 0.3)
    dome = union(rect(0.255, 0.42, 0.745, 0.75), ell(0.5, 0.42, 0.245, 0.25) * band(-1, 0.42))
    cv.over('#cfeaf8', dome * 0.14)
    glass_edges(cv, dome, 7, 0.6, line([(0.31, 0.68), (0.30, 0.40), (0.38, 0.24)], 0.03))
    S(cv, ell(0.5, 0.165, 0.045, 0.03), '#c8d4e0', bv=0.012, gl=0.7, sh=0.3, ol=0.5)
    return fin(cv, 'azure')


@reg
def hz_tech_value_alignment():
    """A brass compass whose needle is a glowing circuit trace pointing north at a small human figure."""
    cv = Canvas(8202)
    field(cv, '#1e3a6e', '#040a1c', cy=0.5)
    cx, cy = 0.5, 0.54
    S(cv, ring(cx, 0.155, 0.045, 0.035, 0.022), '#d8a840', bv=0.01, gl=0.7, sh=0.35, ol=0.6)
    S(cv, rect(cx - 0.03, 0.17, cx + 0.03, 0.22), '#c8963a', bv=0.008, gl=0.6, sh=0.3, ol=0.55)
    S(cv, ell(cx, cy, 0.35), agrad('#ffe08a', '#8a5a14', 50), bv=0.04, gl=0.8, sh=0.45, ol=0.65)
    D(cv, ell(cx, cy, 0.29), rgrad(cx - 0.05, cy - 0.06, 0.4, '#1e3060', '#0a1430'), bv=0.012, gl=0.2, ol=0.5)
    tk = Z()
    for i in range(16):
        a = math.radians(i * 22.5 - 90)
        r0 = 0.255 if i % 4 else 0.23
        if i == 0:
            continue
        tk = union(tk, line([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + 0.275 * math.cos(a), cy + 0.275 * math.sin(a))], 0.012 if i % 4 == 0 else 0.007))
    cv.over('#e8d090', tk * 0.85)
    fig_m = union(ell(cx, cy - 0.255, 0.02), poly([(cx - 0.022, cy - 0.23), (cx + 0.022, cy - 0.23), (cx + 0.015, cy - 0.19), (cx - 0.015, cy - 0.19)]),
                  line([(cx - 0.01, cy - 0.19), (cx - 0.016, cy - 0.16)], 0.012), line([(cx + 0.01, cy - 0.19), (cx + 0.016, cy - 0.16)], 0.012))
    cv.glow(fig_m, '#ffe8a0', 0.015, 0.6)
    D(cv, fig_m, '#fff2c8', bv=0.004, gl=0.6, ol=0.4)
    tr = [(cx, cy + 0.17), (cx, cy + 0.09), (cx - 0.035, cy + 0.055), (cx - 0.035, cy - 0.02), (cx, cy - 0.055), (cx, cy - 0.15)]
    tm = line(tr, 0.018)
    cv.glow(tm, '#3ae8ff', 0.03, 0.9)
    cv.over('#c8faff', tm)
    for p in (tr[1], tr[2], tr[3], tr[4]):
        D(cv, ell(p[0], p[1], 0.017), '#7af0ff', bv=0.006, gl=0.6, ol=0.4)
    cv.glow(ell(cx, cy - 0.16, 0.02), '#7af0ff', 0.03, 0.8)
    S(cv, ell(cx, cy, 0.035), '#e8b84a', bv=0.015, gl=0.8, sh=0.3, ol=0.55)
    cv.add('#ffffff', ellp(cx - 0.12, cy - 0.13, 0.1, 0.035, -40) * 0.25)
    return fin(cv, 'azure')


@reg
def hz_tech_orbital_debris_remediation():
    """An Earth limb, a scatter of debris on one orbit ring, a thin green laser sweeping fragments off it."""
    cv = Canvas(8203)
    K.space(cv, '#060c22', nstars=40)
    R = 0.95
    globe(cv, 0.5, 0.66 + R, R, '#2f6fc8', land='#4f9a4a', light=(-0.3, -0.9))
    orb_r = R + 0.24
    om = arc(0.5, 0.66 + R, orb_r, orb_r * 1.0, 228, 312, 0.006)
    cv.add('#9ab8e8', om * 0.6)
    rng = np.random.default_rng(23)
    frag = Z()
    for i in range(16):
        a = math.radians(232 + i * 5 + rng.random() * 3)
        rr = orb_r + (rng.random() - 0.5) * 0.02
        x, y = 0.5 + rr * math.cos(a), 0.66 + R + rr * math.sin(a)
        frag = union(frag, rot(rect(x - 0.012, y - 0.007, x + 0.012, y + 0.007), rng.random() * 180, x, y))
    S(cv, frag, '#9aa0aa', bv=0.004, gl=0.5, sh=0.2, ol=0.55)
    for (x, y, dx, dy) in ((0.55, 0.47, 0.03, 0.09), (0.60, 0.48, 0.04, 0.10), (0.65, 0.49, 0.03, 0.08)):
        cv.add('#ff9a40', blur(line([(x, y), (x + dx, y + dy)], 0.01), 0.004) * 0.7)
        S(cv, rot(rect(x - 0.01, y - 0.006, x + 0.01, y + 0.006), 30, x, y), '#b8b0a8', bv=0.003, gl=0.5, sh=0.2, ol=0.55)
    sx, sy = 0.80, 0.20
    beam = line([(sx - 0.03, sy + 0.02), (0.60, 0.47)], 0.008)
    cv.glow(beam, '#3aff6a', 0.02, 0.9)
    cv.add('#b0ffc0', beam)
    cv.glow(ell(0.60, 0.47, 0.02), '#7aff9a', 0.03, 0.8)
    K.satellite(cv, sx, sy, 0.30, -25, body='#d8dce2', panel='#2a4fb3')
    return fin(cv, 'azure')


@reg
def hz_tech_replicator_safeguards():
    """A small grey cube-shaped machine inside a ring of bright orange hazard light, a padlock on its side."""
    cv = Canvas(8204)
    field(cv, '#24242a', '#050506', cy=0.55)
    rg = ring(0.5, 0.73, 0.36, 0.11, 0.03)
    cv.glow(rg, '#ff8a1a', 0.05, 0.9)
    cv.add('#ffc060', rg)
    stripes = lines([((0.5 + 0.36 * math.cos(math.radians(a)), 0.73 + 0.11 * math.sin(math.radians(a))),
                      (0.5 + 0.36 * math.cos(math.radians(a + 6)), 0.73 + 0.11 * math.sin(math.radians(a + 6)))) for a in range(0, 360, 24)], 0.028)
    cv.mul(stripes * rg, 0.7)
    c, s_ = (0.5, 0.52), 0.21
    top = poly([(c[0], c[1] - s_ * 0.95), (c[0] + s_, c[1] - s_ * 0.45), (c[0], c[1] + s_ * 0.05), (c[0] - s_, c[1] - s_ * 0.45)])
    left = poly([(c[0] - s_, c[1] - s_ * 0.45), (c[0], c[1] + s_ * 0.05), (c[0], c[1] + s_ * 1.05), (c[0] - s_, c[1] + s_ * 0.55)])
    right = poly([(c[0], c[1] + s_ * 0.05), (c[0] + s_, c[1] - s_ * 0.45), (c[0] + s_, c[1] + s_ * 0.55), (c[0], c[1] + s_ * 1.05)])
    cv.mul(blur(ell(0.5, 0.75, 0.25, 0.06), 0.02), 0.5)
    S(cv, left, '#8a9098', bv=0.012, gl=0.3, sh=0.3, ol=0.6)
    S(cv, right, '#5a6068', bv=0.012, gl=0.3, sh=0.0, ol=0.6)
    S(cv, top, '#c4cad2', bv=0.012, gl=0.5, sh=0.0, ol=0.6)
    vents = lines([((c[0] + s_ * 0.2, c[1] + s_ * k), (c[0] + s_ * 0.8, c[1] + s_ * (k - 0.3))) for k in (0.25, 0.42, 0.59)], 0.008)
    cv.mul(vents * right, 0.45)
    lx, ly = c[0] - s_ * 0.5, c[1] + s_ * 0.3
    sk = 0.07
    lock_body = poly([(lx - sk, ly - sk * 0.2), (lx + sk, ly + sk * 0.3), (lx + sk, ly + sk * 1.5), (lx - sk, ly + sk * 1.0)])
    shackle = arc(lx, ly - sk * 0.1, sk * 0.62, sk * 0.75, 180, 360, 0.016)
    S(cv, rot(shackle, -14, lx, ly), '#e8e8ec', bv=0.004, gl=0.7, sh=0.2, ol=0.5)
    S(cv, lock_body, '#ff9a2a', bv=0.012, gl=0.6, sh=0.2, ol=0.55)
    cv.over('#2a1a0a', ell(lx, ly + sk * 0.65, 0.012) * 0.9)
    cv.add('#ffb060', np.clip(left - shift(left, 0, -0.01), 0, 1) * 0.5)
    return fin(cv, 'azure')


def line_hands(cv, cx, cy, r, col='#ffe08a', glowc='#ffcf50'):
    """Two open cupped hands drawn in a single gold line round a sphere of radius r at (cx, cy)."""
    w = 0.014
    parts = []
    for sg in (-1, 1):
        X_ = lambda u: cx + sg * u
        palm = spoly([(X_(0.03), cy + r * 1.02), (X_(0.10), cy + r * 1.30), (X_(0.20), cy + r * 1.45), (X_(0.30), cy + r * 1.30),
                      (X_(0.27), cy + r * 0.95), (X_(0.15), cy + r * 0.85)], 4)
        wrist = poly([(X_(0.06), cy + r * 1.25), (X_(0.24), cy + r * 1.35), (X_(0.20), cy + r * 2.4), (X_(0.04), cy + r * 2.4)])
        fingers = []
        for k in range(4):
            a0 = math.radians(150 - k * 22) if sg < 0 else math.radians(30 + k * 22)
            bx_, by_ = cx + (r * 1.12 + 0.02) * math.cos(a0), cy + (r * 1.12 + 0.02) * math.sin(a0)
            a1 = a0 + (math.radians(28) if sg < 0 else -math.radians(28))
            tx_, ty_ = cx + (r * 1.08) * math.cos(a1), cy + (r * 1.08) * math.sin(a1)
            fingers.append(line([(bx_, by_), (tx_, ty_)], 0.05))
        thumb = line([(X_(0.12), cy + r * 1.05), (X_(0.02), cy + r * 0.80)], 0.05)
        parts.append((union(palm, wrist), fingers, thumb))
    for (pw, fingers, thumb) in parts:
        for m in [pw] + fingers + [thumb]:
            cv.over('#120e04', m * 0.75)
            e = np.clip(m - erode_m(m, 9 if not ICON else 7), 0, 1)
            cv.glow(e, glowc, 0.012, 0.5)
            cv.over(col, e)


@reg
def hz_tech_existential_security():
    """A small blue planet held inside a pair of open cupped hands drawn in a single gold line."""
    cv = Canvas(8205)
    K.space(cv, '#04061a', nstars=0)
    starfield(cv, 80, 0.8, big=2)
    cv.glow(ell(0.5, 0.40, 0.17), '#5aa0ff', 0.06, 0.5)
    globe(cv, 0.5, 0.40, 0.17, '#2f6fc8', land='#4f9a4a', light=(-0.5, -0.6))
    line_hands(cv, 0.5, 0.40, 0.17)
    return fin(cv, 'azure')


# ============================================================== DF ordinary buildings (steel)
@reg
def hz_mind_containment_vault():
    """Mind Containment Vault: a heavy round vault door standing ajar, cyan circuitry glowing inside, one cable out."""
    cv = Canvas(8206)
    cv.fill(vgrad('#4a5058', '#22262c', 0.0, 1.0))
    texture(cv, band(-0.1, 1.1), 0.15, 20)
    cv.over(vgrad('#2a2e34', '#16181c', 0.84, 1.0), band(0.84, 1.05))
    hx, hy, R = 0.42, 0.46, 0.27
    S(cv, ring(hx, hy, R + 0.035, R + 0.035, 0.07), '#7a828c', bv=0.025, gl=0.5, sh=0.4, ol=0.6)
    hole = ell(hx, hy, R)
    cv.over('#020810', hole)
    rng = np.random.default_rng(26)
    segs = []
    for i in range(14):
        x0, y0 = hx + (rng.random() - 0.5) * R * 1.6, hy + (rng.random() - 0.5) * R * 1.6
        x1 = x0 + (rng.random() - 0.5) * 0.2
        segs.append([(x0, y0), (x1, y0), (x1, y0 + (rng.random() - 0.5) * 0.15)])
    cm = lines(segs, 0.006) * hole
    cv.glow(cm, '#2ae0ff', 0.02, 0.8)
    cv.add('#9af6ff', cm)
    cv.add('#2ab8e0', rmask(hx, hy, R) * hole * 0.35)
    slot = rect(0.36, 0.76, 0.48, 0.78)
    cv.over('#000000', slot)
    cab = line(cr([(0.42, 0.77), (0.40, 0.84), (0.30, 0.90), (0.14, 0.92), (0.04, 0.90)], 6), 0.022)
    S(cv, cab, '#1e2226', bv=0.006, gl=0.5, sh=0.4, ol=0.6)
    ex = hx + R
    edge = poly([(ex - 0.01, hy - R), (ex + 0.16, hy - R * 0.86), (ex + 0.16, hy + R * 0.86), (ex - 0.01, hy + R)])
    S(cv, edge, '#5a626c', bv=0.012, gl=0.4, sh=0.4, ol=0.6)
    door = ellp(ex + 0.20, hy, 0.11, R * 0.92)
    S(cv, door, hgrad('#c8d0d8', '#6a727c', ex + 0.1, ex + 0.3), bv=0.03, gl=0.7, sh=0.4, ol=0.65)
    D(cv, ellp(ex + 0.20, hy, 0.07, R * 0.6), '#9aa2ac', bv=0.012, gl=0.6, ol=0.5)
    for k in range(5):
        y = hy - R * 0.6 + k * R * 0.3
        S(cv, rrect(ex + 0.08, y - 0.016, ex + 0.135, y + 0.016, 0.008), '#d8dee6', bv=0.008, gl=0.8, sh=0.3, ol=0.55)
    cv.add('#7af0ff', np.clip(edge - shift(edge, 0.01, 0), 0, 1) * 0.35)
    return fin(cv, 'steel')


def crowd(cv, x0, x1, y0, y1, rng, n=14, s0=0.07, s1=0.12, cols=('#5a6070', '#7a6a5a', '#4a5a6a', '#8a7a8a', '#6a7a6a', '#9a8a7a')):
    """Heads and shoulders of a crowd, back rows smaller and paler."""
    items = []
    for i in range(n):
        t = rng.random()
        items.append((y0 + (y1 - y0) * t, x0 + (x1 - x0) * rng.random(), s0 + (s1 - s0) * t))
    items.sort()
    for (y, x, s) in items:
        col = cols[int(rng.random() * len(cols))]
        sk = [SK['pale'], SK['fair'], SK['olive'], SK['tan'], SK['brown'], SK['dark']][int(rng.random() * 6)]
        sh_ = union(ell(x, y + s * 0.55, s * 0.42, s * 0.3), rect(x - s * 0.42, y + s * 0.55, x + s * 0.42, y + s * 1.4))
        S(cv, sh_, col, bv=s * 0.15, gl=0.25, sh=0.3, ol=0.55)
        S(cv, ell(x, y, s * 0.22, s * 0.26), sk, bv=s * 0.1, gl=0.3, sh=0.2, ol=0.55)
        hair = ell(x, y - s * 0.08, s * 0.23, s * 0.2) * band(-1, y - s * 0.02)
        D(cv, hair, ['#2a1a10', '#5a3a1e', '#1a1410', '#8a6a4a'][int(rng.random() * 4)], bv=s * 0.05)


def crowd(cv, x0, x1, y0, y1, rng, n=14, s0=0.07, s1=0.12, cols=('#5a6070', '#7a6a5a', '#4a5a6a', '#8a7a8a', '#6a7a6a', '#9a8a7a')):  # noqa: F811  (December 2026: the older one above stays as reference)
    items = []
    for i in range(n):
        t = rng.random()
        items.append((y0 + (y1 - y0) * t, x0 + (x1 - x0) * rng.random(), s0 + (s1 - s0) * t))
    items.sort()
    r2 = KP._rng(cv, 981)
    for (y, x, s) in items:
        col = cols[int(rng.random() * len(cols))]
        sk = [SK['pale'], SK['fair'], SK['olive'], SK['tan'], SK['brown'], SK['dark']][int(rng.random() * 6)]
        hc = ['#2a1a10', '#5a3a1e', '#1a1410', '#8a6a4a'][int(rng.random() * 4)]
        KP.bust(cv, x, y + 0.50 * s, 1.18 * s, 0.46 * s, x, y, 0.235 * s, col, sk, hc, ('hair', 'long', 'bun', 'hair')[int(r2.integers(4))], front=True, sh=0.3, ol=0.5, d=1 if r2.random() < 0.5 else -1)


@reg
def hz_far_uvc_lamp_network():
    """Far-UVC Lamp Network: a ceiling panel with a row of slim lamps, a faint violet glow over a crowd."""
    cv = Canvas(8207)
    cv.fill(vgrad('#5a5e6c', '#262830', 0.0, 1.0))
    rng = np.random.default_rng(27)
    crowd(cv, 0.08, 0.92, 0.50, 0.80, rng, 16, 0.08, 0.15)
    cv.add('#7a4aff', vmask(0.25, 1.0) * 0.10)
    S(cv, poly([(0.04, 0.08), (0.96, 0.08), (0.92, 0.20), (0.08, 0.20)]), '#eceef4', bv=0.012, gl=0.4, sh=0.45, ol=0.6)
    for x in (0.22, 0.41, 0.59, 0.78):
        tube = rrect(x - 0.075, 0.212, x + 0.075, 0.25, 0.014)
        light_cone(cv, x, 0.24, x - 0.22, x + 0.22, 0.98, '#9a60ff', 0.45, 0.03)
        S(cv, tube, '#f6f0ff', bv=0.008, gl=0.8, sh=0.2, ol=0.5)
        cv.glow(tube, '#b080ff', 0.04, 1.0)
        cv.add('#efe0ff', tube * 0.8)
    return fin(cv, 'steel')


@reg
def hz_habitat_microbiome_lab():
    """Habitat Microbiome Lab: a gloved hand holding a culture dish up against a curved habitat window, Earth beyond."""
    cv = Canvas(8208)
    cv.fill(vgrad('#2a3240', '#141820', 0.0, 1.0))
    win = poly([(0.06, 0.90)] + [(0.06 + 0.88 * t, 0.90 - 0.78 * math.sin(math.pi * t) ** 0.6) for t in np.linspace(0, 1, 30)] + [(0.94, 0.90)])
    cv.over(vgrad('#020612', '#0a1838', 0.1, 0.9), win)
    starfield(cv, 60, 0.6, mask=win, big=0)
    globe(cv, 0.74, 0.88, 0.36, '#2f6fc8', land='#4f9a4a', light=(-0.6, -0.5))
    cv.over('#141820', sub(band(-1, 2), win) * 1.0)
    S(cv, np.clip(win - erode_m(win, 15), 0, 1), '#6a7686', bv=0.012, gl=0.5, sh=0.3, ol=0.55)
    glove_c = '#cfe2f4'
    cx, cy = 0.44, 0.44
    for (x0, y0, x1, y1) in ((0.70, 0.70, 0.71, 0.36), (0.74, 0.70, 0.73, 0.42), (0.77, 0.72, 0.75, 0.50), (0.79, 0.74, 0.76, 0.58)):
        S(cv, line([(x0, y0), (x1, y1)], 0.042), darken(glove_c, 0.12), bv=0.016, gl=0.4, sh=0.25, ol=0.55)
    dish = ellp(cx, cy, 0.26, 0.21, -12)
    S(cv, dish, '#d8eef6', bv=0.02, gl=0.7, sh=0.45, ol=0.6)
    agar = ellp(cx, cy, 0.235, 0.185, -12)
    cv.over(rgrad(cx - 0.05, cy - 0.05, 0.25, '#f2f0c0', '#cfd890'), agar * 0.95)
    rng = np.random.default_rng(28)
    col_m = ells([(cx + (rng.random() - 0.5) * 0.32, cy + (rng.random() - 0.5) * 0.26, r, r) for r in (0.008 + 0.022 * rng.random(18) ** 2)], soft=0.8) * agar
    cv.over('#7ac85a', col_m * 0.9)
    col2 = ells([(cx + (rng.random() - 0.5) * 0.32, cy + (rng.random() - 0.5) * 0.26, r, r) for r in (0.006 + 0.012 * rng.random(12))], soft=0.8) * agar
    cv.over('#f8f8f0', col2 * 0.9)
    glass_edges(cv, dish, 9, 0.6, arc(cx, cy, 0.22, 0.17, 190, 260, 0.02))
    for (x, y) in ((0.70, 0.37), (0.725, 0.43), (0.745, 0.505)):
        S(cv, ellp(x, y, 0.022, 0.018, -20), darken(glove_c, 0.05), bv=0.01, gl=0.5, sh=0.15, ol=0.55)
    S(cv, poly([(0.70, 1.0), (0.72, 0.80), (0.92, 0.80), (0.96, 1.0)]), '#2a5a9a', bv=0.02, gl=0.3, sh=0.3, ol=0.6)
    palm = spoly([(0.62, 0.66), (0.70, 0.60), (0.80, 0.62), (0.86, 0.72), (0.84, 0.84), (0.70, 0.84)], 4)
    S(cv, palm, glove_c, bv=0.04, gl=0.5, sh=0.35, ol=0.6)
    S(cv, line([(0.66, 0.70), (0.56, 0.66), (0.49, 0.62)], 0.05), glove_c, bv=0.02, gl=0.5, sh=0.3, ol=0.6)
    return fin(cv, 'steel')


def tug(cv, x, y, s, ang=-20, stripe='#ff7a1a'):
    """A small boxy space tug with a net launcher on its nose (pointing along ang, degrees clockwise from +x)."""
    P = Tf(x, y, ang)
    bodym = poly([P(-0.5 * s, -0.28 * s), P(0.3 * s, -0.28 * s), P(0.3 * s, 0.28 * s), P(-0.5 * s, 0.28 * s)])
    topm = poly([P(-0.5 * s, -0.28 * s), P(-0.38 * s, -0.42 * s), P(0.42 * s, -0.42 * s), P(0.3 * s, -0.28 * s)])
    S(cv, bodym, '#d8dce2', bv=0.012, gl=0.5, sh=0.35, ol=0.6)
    D(cv, topm, '#f2f4f6', bv=0.006, gl=0.5)
    cv.over(stripe, poly([P(-0.2 * s, -0.28 * s), P(-0.08 * s, -0.28 * s), P(-0.08 * s, 0.28 * s), P(-0.2 * s, 0.28 * s)]) * 0.9)
    S(cv, poly([P(-0.5 * s, -0.18 * s), P(-0.62 * s, -0.24 * s), P(-0.62 * s, 0.24 * s), P(-0.5 * s, 0.18 * s)]), '#5a606a', bv=0.006, gl=0.5, sh=0.2, ol=0.55)
    cv.glow(ell(*P(-0.66 * s, 0), 0.03 * s + 0.01), '#7ac8ff', 0.04, 0.7)
    can = poly([P(0.3 * s, -0.12 * s), P(0.6 * s, -0.14 * s), P(0.6 * s, 0.14 * s), P(0.3 * s, 0.12 * s)])
    S(cv, can, '#8a929c', bv=0.008, gl=0.6, sh=0.2, ol=0.55)
    S(cv, poly([P(-0.1 * s, -0.42 * s), P(0.0, -0.75 * s), P(0.08 * s, -0.42 * s)]), '#2a4fb3', bv=0.004, gl=0.6, sh=0.2, ol=0.5)
    return P


@reg
def hz_debris_capture_yard():
    """Debris Capture Yard: a small boxy tug with a net launcher closing on a tumbling dead satellite above the Earth."""
    cv = Canvas(8209)
    K.space(cv, '#04081a', nstars=40)
    R = 1.1
    globe(cv, 0.5, 0.80 + R, R, '#2f6fc8', land='#4f9a4a', light=(-0.4, -0.85))
    sx, sy = 0.70, 0.30
    for k in (0.08, 0.11):
        cv.add('#c8d4ff', arc(sx, sy, k, k * 0.8, 200, 290, 0.004) * 0.5)
    S(cv, rot(rect(sx - 0.06, sy - 0.045, sx + 0.06, sy + 0.045), 35, sx, sy), '#d0a040', bv=0.012, gl=0.7, sh=0.3, ol=0.6)
    pan1 = rot(rect(sx + 0.06, sy - 0.03, sx + 0.22, sy + 0.03), 35, sx, sy)
    pan2 = rot(rect(sx - 0.20, sy - 0.03, sx - 0.06, sy + 0.03), 52, sx, sy)
    for pm in (pan1, pan2):
        S(cv, pm, '#2a3a6a', bv=0.006, gl=0.5, sh=0.2, ol=0.55)
    cv.mul(pan2 * lines([((sx - 0.2, sy), (sx - 0.06, sy))], 0.003), 0.3)
    P = tug(cv, 0.30, 0.64, 0.24, -38)
    nx, ny = P(0.6 * 0.24, 0)
    net = Z()
    for k in range(5):
        t = k / 4.0
        net = union(net, line([(nx, ny), (nx + 0.10 + 0.08 * t, ny - 0.20 + 0.12 * t)], 0.004))
    for k in range(3):
        f = 0.35 + k * 0.3
        net = union(net, line([(nx + (0.10 + 0.08 * t) * f, ny + (-0.20 + 0.12 * t) * f) for t in np.linspace(0, 1, 6)], 0.004))
    cv.add('#e8eef6', net * 0.75)
    return fin(cv, 'steel')


@reg
def hz_replicator_containment_facility():
    """Replicator Containment Facility: a sealed steel blast door, a small glowing window, a cloud of tiny machines."""
    cv = Canvas(8210)
    cv.fill(vgrad('#3a3e44', '#1a1c20', 0.0, 1.0))
    frame_m = rect(0.12, 0.08, 0.88, 0.92)
    S(cv, frame_m, '#4a5058', bv=0.02, gl=0.4, sh=0.4, ol=0.6)
    door = rect(0.18, 0.14, 0.82, 0.92)
    S(cv, door, vgrad('#9aa2ac', '#5a626c', 0.14, 0.92), bv=0.02, gl=0.5, sh=0.3, ol=0.6)
    for (x0, x1) in ((0.18, 0.24), (0.76, 0.82)):
        hz_m = rect(x0, 0.14, x1, 0.92)
        st = lines([((x0 - 0.1, y), (x1 + 0.1, y - 0.12)) for y in np.arange(0.1, 1.1, 0.07)], 0.025)
        cv.over('#f2c020', hz_m * 0.95)
        cv.over('#141414', st * hz_m)
    hb = rect(0.24, 0.80, 0.76, 0.86)
    cv.over('#f2c020', hb)
    cv.over('#141414', lines([((x, 0.79), (x + 0.06, 0.87)) for x in np.arange(0.2, 0.8, 0.07)], 0.025) * hb)
    for y in (0.22, 0.70):
        for x in (0.30, 0.70):
            D(cv, ell(x, y, 0.014), '#c8ced6', bv=0.006, gl=0.7)
    wx, wy, wr = 0.5, 0.42, 0.13
    S(cv, ring(wx, wy, wr + 0.02, wr + 0.02, 0.04), '#c8ced6', bv=0.014, gl=0.7, sh=0.35, ol=0.6)
    win = ell(wx, wy, wr)
    cv.over('#2a1a10', win)
    cv.add('#ff8a2a', rmask(wx, wy, wr) * win * 0.6)
    rng = np.random.default_rng(29)
    bots = ells([(wx + (rng.random() - 0.5) * wr * 1.8, wy + (rng.random() - 0.5) * wr * 1.8, r, r) for r in (0.004 + 0.008 * rng.random(70))], soft=0.6) * win
    cv.add('#e8eef6', bots * 0.95)
    cv.add('#ffffff', ellp(wx - 0.05, wy - 0.06, 0.04, 0.02, -35) * 0.5)
    for x in (0.20, 0.80):
        cv.glow(ell(x, 0.05, 0.035), '#ff7a1a', 0.05, 0.9)
        S(cv, ell(x, 0.05, 0.03) * band(-1, 0.06), '#ffb050', bv=0.01, gl=0.8, sh=0.2, ol=0.5)
    return fin(cv, 'steel')


@reg
def hz_red_team_office():
    """Red Team Office: a chessboard seen from above, red pieces attacking a small model city on the blue side."""
    cv = Canvas(8211)
    cv.fill(vgrad('#3a2e26', '#1a1410', 0.0, 1.0))
    n = 6
    x0, y0, sq = 0.1, 0.1, 0.8 / 6
    S(cv, rect(x0 - 0.02, y0 - 0.02, x0 + 0.82, y0 + 0.82), '#4a3020', bv=0.012, gl=0.3, sh=0.5, ol=0.6)
    light, dark = [], []
    for r in range(n):
        for c in range(n):
            q = (x0 + c * sq, y0 + r * sq, x0 + (c + 1) * sq, y0 + (r + 1) * sq)
            (light if (r + c) % 2 == 0 else dark).append(q)
    cv.over('#f4f0e6', rects(light))
    cv.over('#a8a8b2', rects(dark))
    cv.over('#4a7ae8', rect(x0, y0, x0 + 0.8, y0 + 2 * sq) * 0.22)
    for (c, r, h, w) in ((0, 0, 0.10, 0.36), (1, 0, 0.16, 0.30), (2, 0, 0.08, 0.38), (3, 0, 0.20, 0.30), (4, 0, 0.11, 0.36), (5, 0, 0.14, 0.32),
                         (0, 1, 0.07, 0.34), (1, 1, 0.12, 0.34), (2, 1, 0.17, 0.30), (3, 1, 0.09, 0.36), (4, 1, 0.13, 0.32), (5, 1, 0.08, 0.36)):
        bx, by = x0 + (c + 0.5) * sq, y0 + (r + 0.5) * sq + sq * 0.25
        hw_ = sq * w
        cv.mul(blur(poly([(bx - hw_, by), (bx + hw_, by), (bx + hw_ + h * 0.35, by - h * 0.1), (bx - hw_ + h * 0.35, by - h * 0.1)]), 0.006), 0.35)
        front = rect(bx - hw_, by - h, bx + hw_, by)
        S(cv, front, '#2a58c8', bv=0.004, gl=0.4, sh=0.25, ol=0.55)
        D(cv, poly([(bx - hw_, by - h), (bx + hw_, by - h), (bx + hw_ - 0.006, by - h - 0.022), (bx - hw_ - 0.006, by - h - 0.022)]), '#9ac0ff', bv=0.003, gl=0.5)
        wins = [(bx - hw_ + 0.008 + i * 0.016, by - h + 0.01 + j * 0.022, bx - hw_ + 0.016 + i * 0.016, by - h + 0.02 + j * 0.022)
                for i in range(int(hw_ * 2 / 0.016)) for j in range(int((h - 0.012) / 0.022))]
        if wins:
            cv.over('#cfe0ff', rects(wins, soft=0.4) * front * 0.75)
    for (c, r, kind) in ((1, 3, 'p'), (3, 2, 'n'), (4, 3, 'p'), (2, 4, 'p'), (0, 5, 'r'), (5, 4, 'q')):
        px, py = x0 + (c + 0.5) * sq, y0 + (r + 0.5) * sq
        cv.mul(blur(ell(px + 0.014, py + 0.018, sq * 0.36), 0.008), 0.5)
        S(cv, ell(px, py, sq * 0.36), '#a01e1a', bv=0.012, gl=0.5, sh=0.3, ol=0.6)
        S(cv, ell(px, py - 0.008, sq * 0.24), '#e03a2a', bv=0.01, gl=0.7, sh=0.2, ol=0.55)
        if kind == 'q':
            D(cv, star(px, py - 0.008, sq * 0.2, 5, 0.5), '#ffd0c0', bv=0.004, gl=0.6)
        elif kind == 'n':
            D(cv, poly([(px - sq * 0.12, py + sq * 0.08), (px + sq * 0.02, py - sq * 0.16), (px + sq * 0.12, py + sq * 0.06)]), '#ffb0a0', bv=0.004, gl=0.6)
        elif kind == 'r':
            D(cv, rect(px - sq * 0.1, py - sq * 0.1, px + sq * 0.1, py + sq * 0.06), '#ffb0a0', bv=0.004, gl=0.6)
        else:
            D(cv, ell(px, py - 0.01, sq * 0.1), '#ffb0a0', bv=0.004, gl=0.6)
    arw = union(line([(x0 + 3.5 * sq, y0 + 2.45 * sq), (x0 + 3.1 * sq, y0 + 2.0 * sq)], 0.014),
                poly([(x0 + 2.9 * sq, y0 + 1.78 * sq), (x0 + 3.35 * sq, y0 + 1.95 * sq), (x0 + 3.0 * sq, y0 + 2.2 * sq)]))
    cv.over('#e8281a', arw * 0.9)
    return fin(cv, 'steel')


# ============================================================== The Long Vigil (National Wonder)
def watchtower(cv, cx, base, h, w, lit=True, room_detail=False):
    """A tall slender white stone watchtower with a single lit room at the top."""
    top = base - h
    shaft = poly([(cx - w / 2, base), (cx - w * 0.36, top + h * 0.13), (cx + w * 0.36, top + h * 0.13), (cx + w / 2, base)])
    S(cv, shaft, hgrad('#f4f2ec', '#9a9ca4', cx - w / 2, cx + w / 2), bv=w * 0.2, gl=0.35, sh=0.35, ol=0.6)
    cv.mul(lines([((cx - w * 0.5, y), (cx + w * 0.5, y)) for y in np.arange(top + h * 0.2, base, h * 0.07)], max(0.002, h * 0.004)) * shaft, 0.12)
    gal = rect(cx - w * 0.62, top + h * 0.11, cx + w * 0.62, top + h * 0.135)
    S(cv, gal, '#e8e6e0', bv=0.004, gl=0.4, sh=0.3, ol=0.55)
    room = rect(cx - w * 0.44, top + h * 0.02, cx + w * 0.44, top + h * 0.11)
    S(cv, room, '#ecebe6', bv=w * 0.08, gl=0.35, sh=0.2, ol=0.55)
    win = rect(cx - w * 0.28, top + h * 0.035, cx + w * 0.28, top + h * 0.095)
    if lit:
        cv.glow(win, '#ffcf60', w * 0.8, 0.9)
        cv.over(vgrad('#fff4c0', '#ffb040', top + h * 0.035, top + h * 0.095), win)
    if room_detail:
        sc = rect(cx - w * 0.22, top + h * 0.05, cx - w * 0.05, top + h * 0.075)
        cv.over('#5ad8ff', sc * 0.8)
        cv.over('#3a2a1a', union(rect(cx + w * 0.04, top + h * 0.065, cx + w * 0.24, top + h * 0.095),
                                 ell(cx + w * 0.1, top + h * 0.05, w * 0.05)) * 0.85)
        cv.over('#7a3a2a', rects([(cx - w * 0.26 + i * w * 0.05, top + h * 0.08, cx - w * 0.22 + i * w * 0.05, top + h * 0.095) for i in range(4)]) * 0.8)
    roof = poly([(cx - w * 0.52, top + h * 0.025), (cx, top - h * 0.03), (cx + w * 0.52, top + h * 0.025)])
    S(cv, roof, '#cfd0d4', bv=0.006, gl=0.4, sh=0.2, ol=0.55)
    return shaft


@reg
def hz_filters_vigil():
    """The Long Vigil: a tall slender white stone watchtower, one lit window at the top, a sky full of stars
    (splash: on a high bare ridge, satellite tracks above, a sleeping city on the horizon)."""
    cv = Canvas(8212)
    cv.fill(vgrad('#02040e', '#121e44', 0.0, 0.85))
    milkyway(cv, 0.55, 0.3, -35, 0.2, '#b8c4ff', 0.25)
    starfield(cv, 260 if ICON else 320, 1.0, big=4)
    if WIDE:
        rng = np.random.default_rng(31)
        tr = []
        for i in range(7):
            x0, y0 = XMIN + rng.random() * 1.5, rng.random() * 0.4
            a = math.radians(-20 + rng.random() * 40)
            L = 0.2 + rng.random() * 0.3
            tr.append(((x0, y0), (x0 + L * math.cos(a), y0 + L * math.sin(a))))
        cv.add('#d8e0ff', lines(tr, 0.0018) * 0.45)
    hz = 0.72
    K.hills(cv, hz, '#1a1e2a', 0.03, 3)
    if WIDE:
        cv.add('#ffcf80', blur(band(0.715, 0.745) * hmask(0.6, -0.2), 0.012) * 0.3)
        lights = ells([(XMIN + rng.random() * 0.75, 0.735 + rng.random() * 0.02, 0.0016, 0.0016) for _ in range(140)], soft=0.8)
        cv.add('#ffd080', lights)
    ridge = poly([(XMIN - 0.1, 1.05), (XMIN - 0.1, 0.92)] + [(x, 0.80 - 0.10 * math.exp(-((x - 0.6) / 0.35) ** 2) + 0.01 * math.sin(x * 20)) for x in np.linspace(XMIN - 0.1, XMAX + 0.1, 50)] + [(XMAX + 0.1, 1.05)])
    S(cv, ridge, vgrad('#2a2c34', '#0a0b10', 0.68, 1.0), bv=0.02, gl=0.1, sh=0.3, ol=0.55)
    texture(cv, ridge, 0.3, 30)
    if ICON:
        watchtower(cv, 0.60, 0.74, 0.62, 0.11)
    else:
        watchtower(cv, 0.62, 0.71, 0.60, 0.075, room_detail=True)
        hx, hy = 0.62 - 0.01, 0.71 - 0.60 + 0.6 * 0.07
        S(cv, union(ell(hx + 0.012, hy - 0.004, 0.006), rect(hx + 0.006, hy, hx + 0.018, hy + 0.018)), '#1a1410', bv=0.002, gl=0.2, sh=0, ol=0.3)
    return fin(cv, 'silver', 'silver')


# ============================================================== DF markers of the offer (silver)
def eye_field(cv):
    field(cv, '#4a5260', '#14181e', cy=0.45)
    S(cv, ell(0.5, 0.5, 0.36), rgrad(0.45, 0.42, 0.45, '#1a1e26', '#020304'), bv=0.03, gl=0.3, sh=0.5, ol=0.7)
    cv.add('#c8d0dc', ring(0.5, 0.5, 0.36, 0.36, 0.008) * 0.5)


@reg
def hz_filters_accepted():
    """The Filters Faced: an open eye drawn in a single white line inside a dark circle, a small atom as its pupil."""
    cv = Canvas(8213)
    eye_field(cv)
    lid = union(arc(0.5, 0.62, 0.30, 0.24, 210, 330, 0.02), arc(0.5, 0.38, 0.30, 0.24, 30, 150, 0.02))
    iris = ring(0.5, 0.5, 0.11, 0.11, 0.016)
    m = union(lid, iris)
    cv.glow(m, '#ffffff', 0.02, 0.4)
    cv.over('#f6f6f2', m)
    cv.glow(ell(0.5, 0.5, 0.05), '#ffd860', 0.03, 0.6)
    X.atom(cv, 0.5, 0.5, 0.16, col='#ffd860', core='#fff2b0')
    return fin(cv, 'silver')


@reg
def hz_filters_declined():
    """The Filters Declined: a closed eye drawn in a single grey line inside a dark circle."""
    cv = Canvas(8214)
    eye_field(cv)
    lid = arc(0.5, 0.40, 0.30, 0.20, 30, 150, 0.022)
    lash = lines([((0.5 + 0.26 * math.cos(math.radians(a)), 0.40 + 0.175 * math.sin(math.radians(a))),
                   (0.5 + 0.31 * math.cos(math.radians(a)), 0.40 + 0.23 * math.sin(math.radians(a)))) for a in (55, 75, 90, 105, 125)], 0.016)
    cv.over('#8a9098', union(lid, lash))
    return fin(cv, 'silver')


# ============================================================== DF lessons of the Great Filters (silver)
def lesson_field(cv, inner='#3a4250', outer='#0e1116'):
    field(cv, inner, outer, cy=0.45)


@reg
def hz_lesson_hotline():
    """Direct Communications Link: a heavy teleprinter, a paper tape curling out of it, a small red light."""
    cv = Canvas(8215)
    lesson_field(cv, '#3a4a5a', '#0c1218')
    S(cv, poly([(0.10, 0.88), (0.90, 0.88), (0.84, 0.58), (0.16, 0.58)]), '#e8dcc0', bv=0.03, gl=0.4, sh=0.5, ol=0.65)
    keys = []
    for r in range(3):
        y = 0.66 + r * 0.065
        for c in range(9 - r):
            x = 0.21 + r * 0.03 + c * 0.072
            keys.append((x - 0.024, y, x + 0.024, y + 0.04))
    km = rects(keys)
    S(cv, km, '#1e1e22', bv=0.006, gl=0.6, sh=0.2, ol=0.5)
    cv.add('#ffffff', rects([(x0 + 0.005, y0 + 0.004, x1 - 0.012, y0 + 0.012) for (x0, y0, x1, y1) in keys]) * 0.3)
    hood = spoly([(0.18, 0.60), (0.20, 0.40), (0.30, 0.33), (0.70, 0.33), (0.80, 0.40), (0.82, 0.60)], 3)
    S(cv, hood, '#efe4c8', bv=0.04, gl=0.5, sh=0.4, ol=0.6)
    S(cv, rrect(0.26, 0.36, 0.74, 0.42, 0.03), '#2a2a2e', bv=0.01, gl=0.6, sh=0.2, ol=0.55)
    tape = line(cr([(0.50, 0.37), (0.50, 0.25), (0.56, 0.12), (0.70, 0.10), (0.80, 0.18), (0.76, 0.28)], 8), 0.05)
    S(cv, tape, '#fbf8ee', bv=0.01, gl=0.3, sh=0.35, ol=0.6)
    holes = ells([(p[0], p[1], 0.005, 0.005) for p in cr([(0.50, 0.33), (0.50, 0.25), (0.56, 0.13), (0.70, 0.11), (0.79, 0.18)], 4)[::2]])
    cv.mul(holes * tape, 0.5)
    cv.glow(ell(0.27, 0.47, 0.025), '#ff3a2a', 0.04, 0.9)
    S(cv, ell(0.27, 0.47, 0.025), '#ff4a3a', bv=0.01, gl=0.9, sh=0.2, ol=0.5)
    return fin(cv, 'silver')


@reg
def hz_lesson_tipping():
    """Tipping Point Watch: a line on a chart wobbling ever wider as it nears a red cliff edge, a small lamp on it."""
    cv = Canvas(8216)
    cv.fill(rgrad(0.5, 0.45, 0.8, '#1e3468', '#060c22'))
    grid = union(lines([((0.1, y), (0.9, y)) for y in np.arange(0.3, 0.9, 0.1)], 0.003), lines([((x, 0.25), (x, 0.88)) for x in np.arange(0.1, 0.92, 0.1)], 0.003))
    cv.add('#5a7ab8', grid * 0.35)
    cv.over('#c8d4f0', union(line([(0.1, 0.25), (0.1, 0.88)], 0.008), line([(0.1, 0.88), (0.9, 0.88)], 0.008)) * 0.7)
    cliff = poly([(0.66, 0.62), (0.94, 0.62), (0.94, 0.95), (0.80, 0.95), (0.74, 0.80), (0.70, 0.74)])
    S(cv, cliff, '#b8241c', bv=0.012, gl=0.3, sh=0.4, ol=0.6)
    cv.over('#ff6a4a', line([(0.66, 0.62), (0.94, 0.62)], 0.012))
    pts = [(0.12 + t * 0.52, 0.52 + 0.17 * t ** 1.6 * math.sin(t * 34)) for t in np.linspace(0, 1, 140)]
    lm = line(pts, 0.014)
    cv.glow(lm, '#ffffff', 0.015, 0.4)
    cv.over('#f6f8ff', lm)
    lx, ly = 0.70, 0.13
    light_cone(cv, lx, ly + 0.03, 0.42, 0.88, 0.75, '#ffe08a', 0.35, 0.03)
    S(cv, poly([(lx - 0.07, ly + 0.05), (lx - 0.03, ly - 0.03), (lx + 0.05, ly - 0.03), (lx + 0.09, ly + 0.05)]), '#3a3a40', bv=0.008, gl=0.5, sh=0.3, ol=0.55)
    S(cv, line([(lx + 0.01, ly - 0.03), (lx + 0.12, ly - 0.10), (lx + 0.2, ly - 0.06)], 0.014), '#4a4a52', bv=0.004, gl=0.5, sh=0.2, ol=0.5)
    cv.over('#fff4c0', ellp(lx + 0.01, ly + 0.05, 0.075, 0.014))
    return fin(cv, 'silver')


WORLD_BLOBS = [
    [(0.12, 0.30), (0.20, 0.24), (0.30, 0.25), (0.33, 0.33), (0.28, 0.42), (0.24, 0.46), (0.18, 0.40), (0.13, 0.36)],
    [(0.26, 0.50), (0.32, 0.50), (0.35, 0.58), (0.32, 0.70), (0.28, 0.78), (0.26, 0.66)],
    [(0.44, 0.26), (0.52, 0.22), (0.56, 0.28), (0.50, 0.34), (0.45, 0.33)],
    [(0.46, 0.38), (0.56, 0.37), (0.60, 0.46), (0.56, 0.60), (0.51, 0.66), (0.48, 0.55), (0.44, 0.45)],
    [(0.56, 0.24), (0.70, 0.20), (0.86, 0.26), (0.88, 0.34), (0.80, 0.42), (0.70, 0.46), (0.62, 0.40), (0.57, 0.32)],
    [(0.78, 0.58), (0.86, 0.57), (0.89, 0.64), (0.83, 0.68), (0.77, 0.65)],
]


@reg
def hz_lesson_surveillance():
    """Pathogen Surveillance Network: a world map in fine white dots, joined into a net, a magnifier over one node."""
    cv = Canvas(8217)
    cv.fill(rgrad(0.5, 0.45, 0.8, '#123a4a', '#040c14'))
    land = union(*[spoly(b, 4) for b in WORLD_BLOBS])
    step = 0.03
    dots = [(x, y, 0.0075, 0.0075) for y in np.arange(0.18, 0.84, step) for x in np.arange(0.08, 0.93, step)]
    dm = ells(dots, soft=0.6) * land
    cv.add('#e8f4f4', dm * 0.85)
    nodes = [(0.22, 0.33), (0.30, 0.62), (0.50, 0.28), (0.52, 0.50), (0.70, 0.30), (0.80, 0.38), (0.83, 0.62), (0.62, 0.42)]
    links = [(0, 2), (0, 1), (2, 3), (2, 4), (4, 5), (5, 6), (3, 7), (7, 4), (3, 1), (7, 6)]
    lm = lines([(nodes[a], nodes[b]) for (a, b) in links], 0.006)
    cv.glow(lm, '#2ae0d0', 0.012, 0.5)
    cv.add('#6af0e0', lm * 0.8)
    nm = ells([(x, y, 0.018, 0.018) for (x, y) in nodes])
    cv.glow(nm, '#4af0e0', 0.02, 0.7)
    D(cv, nm, '#9afff0', bv=0.008, gl=0.7, ol=0.4)
    mx, my, mr = 0.52, 0.50, 0.11
    cv.add('#bff8ff', ell(mx, my, mr) * 0.12)
    S(cv, ring(mx, my, mr, mr, 0.03), '#e8eef4', bv=0.01, gl=0.8, sh=0.4, ol=0.6)
    S(cv, line([(mx + mr * 0.75, my + mr * 0.75), (mx + mr * 1.9, my + mr * 1.9)], 0.045), '#2a2e36', bv=0.012, gl=0.5, sh=0.4, ol=0.6)
    D(cv, ell(mx, my, 0.03), '#ffffff', bv=0.012, gl=0.9, ol=0.4)
    return fin(cv, 'silver')


@reg
def hz_lesson_grid():
    """Storm-Hardened Grid: a tall steel pylon with a small shield emblem on it, a faint aurora behind."""
    cv = Canvas(8218)
    cv.fill(vgrad('#040a1c', '#14244a', 0.0, 0.9))
    starfield(cv, 50, 0.6, big=0)
    for (x0, amp, col, a) in ((0.25, 0.06, '#3aff8a', 0.5), (0.55, 0.05, '#6affb0', 0.4), (0.8, 0.07, '#3ae890', 0.35)):
        n = noise(cv.rng, 8, 2)
        cur = np.clip(1 - np.abs(XN - x0 - amp * np.sin(YN * 9 + x0 * 5)) / 0.09, 0, 1) * np.clip(1 - YN / 0.75, 0, 1) * (0.6 + 0.4 * n)
        cv.add(col, cur * a)
    cv.over(vgrad('#0c1420', '#04060a', 0.86, 1.0), band(0.86, 1.05))
    pm = lattice(0.5, 0.90, 0.74, wb=0.42, wt=0.05, n=7, lw=0.014)
    arms = union(rect(0.22, 0.30, 0.78, 0.325), rect(0.28, 0.44, 0.72, 0.465), rect(0.40, 0.18, 0.60, 0.20))
    S(cv, union(pm, arms), '#b8c4d0', bv=0.004, gl=0.5, sh=0.35, ol=0.6)
    ins = []
    for (x, y) in ((0.24, 0.325), (0.76, 0.325), (0.30, 0.465), (0.70, 0.465), (0.42, 0.20), (0.58, 0.20)):
        ins.append((x - 0.008, y, x + 0.008, y + 0.05))
    S(cv, rects(ins), '#8aa0b4', bv=0.004, gl=0.6, sh=0.2, ol=0.5)
    wires = lines([[(XMIN - 0.1, 0.40), (0.24, 0.375)], [(0.76, 0.375), (XMAX + 0.1, 0.40)], [(XMIN - 0.1, 0.54), (0.30, 0.515)], [(0.70, 0.515), (XMAX + 0.1, 0.54)]], 0.005)
    cv.over('#1a1e26', wires * 0.9)
    sx, sy = 0.5, 0.62
    sh_m = spoly([(sx - 0.085, sy - 0.08), (sx + 0.085, sy - 0.08), (sx + 0.08, sy + 0.02), (sx, sy + 0.1), (sx - 0.08, sy + 0.02)], 3)
    S(cv, sh_m, '#2aa060', bv=0.02, gl=0.6, sh=0.4, ol=0.6)
    D(cv, spoly([(sx - 0.05, sy - 0.05), (sx + 0.05, sy - 0.05), (sx + 0.045, sy + 0.01), (sx, sy + 0.06), (sx - 0.045, sy + 0.01)], 3), '#e8f0f4', bv=0.01, gl=0.6)
    D(cv, line([(sx, sy - 0.04), (sx, sy + 0.04)], 0.016), '#2aa060', bv=0.004)
    return fin(cv, 'silver')


@reg
def hz_lesson_circuit_breakers():
    """Market Circuit Breakers: a falling red chart line stopped by a black-and-yellow barrier bar."""
    cv = Canvas(8219)
    cv.fill(vgrad('#fbfaf6', '#d8d6d0', 0.0, 1.0))
    grid = union(lines([((0.0, y), (1.0, y)) for y in np.arange(0.1, 1.0, 0.1)], 0.003), lines([((x, 0.0), (x, 1.0)) for x in np.arange(0.1, 1.0, 0.1)], 0.003))
    cv.mul(grid, 0.12)
    pts = [(0.10, 0.20), (0.18, 0.24), (0.22, 0.21), (0.28, 0.30), (0.33, 0.27), (0.38, 0.40), (0.42, 0.37), (0.47, 0.52), (0.50, 0.60)]
    lm = line(pts, 0.024)
    S(cv, lm, '#d8241c', bv=0.006, gl=0.5, sh=0.3, ol=0.55)
    S(cv, line([(0.56, 0.585), (0.64, 0.57), (0.72, 0.58), (0.80, 0.565), (0.88, 0.575)], 0.016), '#8a8a8a', bv=0.004, gl=0.3, sh=0.2, ol=0.4)
    for x in (0.22, 0.78):
        S(cv, rect(x - 0.02, 0.60, x + 0.02, 0.86), '#2a2a2e', bv=0.006, gl=0.5, sh=0.4, ol=0.6)
    bar = rect(0.14, 0.61, 0.86, 0.69)
    S(cv, bar, '#f2c020', bv=0.012, gl=0.5, sh=0.45, ol=0.65)
    cv.over('#141414', lines([((x, 0.70), (x + 0.07, 0.60)) for x in np.arange(0.08, 0.9, 0.1)], 0.035) * bar)
    cv.add('#ffffff', rect(0.15, 0.615, 0.85, 0.625) * 0.3)
    return fin(cv, 'silver')


@reg
def hz_lesson_debris():
    """Orbital Debris Accord: a ring of small satellites around the Earth joined by one unbroken gold line."""
    cv = Canvas(8220)
    K.space(cv, '#060c26', nstars=0)
    starfield(cv, 60, 0.6, big=0)
    cx, cy = 0.5, 0.5
    rgm = rot(ring(cx, cy, 0.38, 0.14, 0.012), 12, cx, cy)
    cv.glow(rgm * rot(band(-1, cy), 12, cx, cy), '#ffcf50', 0.015, 0.5)
    cv.add('#e8b030', rgm * rot(band(-1, cy), 12, cx, cy) * 0.8)
    globe(cv, cx, cy, 0.17, '#2f6fc8', land='#4f9a4a', light=(-0.5, -0.6))
    front = rgm * rot(band(cy, 2), 12, cx, cy)
    cv.glow(front, '#ffcf50', 0.02, 0.7)
    cv.over('#ffd860', front)
    for i in range(8):
        a = math.radians(i * 45 + 10)
        x0, y0 = 0.38 * math.cos(a), 0.14 * math.sin(a)
        x = cx + x0 * math.cos(math.radians(12)) + y0 * math.sin(math.radians(12))
        y = cy - x0 * math.sin(math.radians(12)) + y0 * math.cos(math.radians(12))
        if math.sin(a) < 0 and abs(x - cx) < 0.16:
            continue
        S(cv, rect(x - 0.016, y - 0.012, x + 0.016, y + 0.012), '#e8eaee', bv=0.006, gl=0.6, sh=0.3, ol=0.55)
        S(cv, union(rect(x - 0.05, y - 0.007, x - 0.018, y + 0.007), rect(x + 0.018, y - 0.007, x + 0.05, y + 0.007)), '#3a5ac8', bv=0.003, gl=0.6, sh=0.2, ol=0.5)
    return fin(cv, 'silver')


@reg
def hz_lesson_biosafety():
    """Biosafety Accord: a sealed laboratory flask with a green leaf inside, its stopper bound with a ribbon and a wax seal."""
    cv = Canvas(8221)
    lesson_field(cv, '#2e4a4a', '#081414')
    fl = poly([(0.43, 0.20), (0.57, 0.20), (0.57, 0.42), (0.80, 0.84), (0.76, 0.90), (0.24, 0.90), (0.20, 0.84), (0.43, 0.42)])
    S(cv, fl, '#cfe8f0', bv=0.02, gl=0.7, sh=0.45, ol=0.6)
    cv.over('#a8d8e8', fl * band(0.58, 2) * 0.35)
    stem = line([(0.5, 0.84), (0.49, 0.68)], 0.016)
    S(cv, stem, '#3a7a2a', bv=0.004, gl=0.3, sh=0.2, ol=0.5)
    lf = spoly([(0.49, 0.68), (0.39, 0.60), (0.44, 0.48), (0.56, 0.51), (0.59, 0.62)], 5)
    S(cv, lf, '#3cba48', bv=0.03, gl=0.6, sh=0.25, ol=0.55)
    cv.mul(line([(0.49, 0.67), (0.50, 0.52)], 0.007) * lf, 0.35)
    glass_edges(cv, fl, 7, 0.45, line([(0.45, 0.24), (0.45, 0.44), (0.30, 0.82)], 0.02))
    S(cv, rrect(0.405, 0.12, 0.595, 0.22, 0.02), '#7a4a2a', bv=0.012, gl=0.4, sh=0.3, ol=0.6)
    red = '#d8302a'
    S(cv, union(line([(0.5, 0.09), (0.5, 0.36)], 0.045), ell(0.5, 0.11, 0.04, 0.02)), red, bv=0.01, gl=0.5, sh=0.3, ol=0.6)
    S(cv, arc(0.5, 0.33, 0.085, 0.03, 0, 180, 0.04), red, bv=0.01, gl=0.5, sh=0.3, ol=0.6)
    for sg in (-1, 1):
        tail = poly([(0.5 + sg * 0.01, 0.37), (0.5 + sg * 0.05, 0.37), (0.5 + sg * 0.15, 0.55), (0.5 + sg * 0.12, 0.52), (0.5 + sg * 0.11, 0.57)])
        S(cv, tail, darken(red, 0.08), bv=0.008, gl=0.4, sh=0.3, ol=0.6)
    seal = spoly([(0.5 + 0.07 * math.cos(math.radians(a)) * (1 + 0.07 * math.sin(a * 0.11)), 0.37 + 0.065 * math.sin(math.radians(a)) * (1 + 0.07 * math.cos(a * 0.17)))
                  for a in range(0, 360, 30)], 3)
    S(cv, seal, '#a01a14', bv=0.025, gl=0.5, sh=0.4, ol=0.6)
    D(cv, ring(0.5, 0.37, 0.038, 0.035, 0.008), '#c83a2a', bv=0.004, gl=0.5)
    D(cv, star(0.5, 0.37, 0.024, 6, 0.5), '#c83a2a', bv=0.004, gl=0.5)
    return fin(cv, 'silver')


@reg
def hz_lesson_asteroid():
    """Airburst Safety Code: a tall window with a cracked pane, a bright streak in the sky, a child crouched below the sill."""
    cv = Canvas(8222)
    cv.fill(vgrad('#8a5a3a', '#4a2e1e', 0.0, 1.0))
    texture(cv, band(-0.1, 1.1), 0.12, 12)
    win = rect(0.26, 0.08, 0.80, 0.60)
    S(cv, rect(0.22, 0.05, 0.84, 0.64), '#e8e0d0', bv=0.02, gl=0.4, sh=0.45, ol=0.6)
    cv.over(vgrad('#3a7ad0', '#bfe0f6', 0.08, 0.60), win)
    streak = line([(0.30, 0.14), (0.66, 0.36)], 0.012)
    cv.glow(streak, '#ffffff', 0.03, 0.8)
    cv.add('#ffffff', blur(poly([(0.30, 0.13), (0.68, 0.355), (0.66, 0.375)]), 0.004))
    cv.glow(ell(0.68, 0.37, 0.018), '#fff6d8', 0.04, 1.0)
    cx, cy = 0.62, 0.30
    cracks = []
    rng = np.random.default_rng(32)
    for i in range(9):
        a = i * 40 + rng.random() * 20
        L = 0.12 + rng.random() * 0.14
        cracks.append([(cx, cy), (cx + L * 0.5 * math.cos(math.radians(a + 8)), cy + L * 0.5 * math.sin(math.radians(a + 8))), (cx + L * math.cos(math.radians(a)), cy + L * math.sin(math.radians(a)))])
    for r in (0.035, 0.07, 0.11):
        cracks.append([(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in range(0, 380, 40)])
    cm = lines(cracks, 0.005) * win
    cv.over('#ffffff', cm * 0.75)
    cv.mul(blur(cm, 0.002), 0.2)
    D(cv, union(rect(0.525, 0.08, 0.535, 0.60), rect(0.26, 0.33, 0.80, 0.34)), '#e8e0d0', bv=0.004, gl=0.4)
    S(cv, rect(0.18, 0.63, 0.88, 0.68), '#d8ccb4', bv=0.01, gl=0.4, sh=0.45, ol=0.6)
    cv.add('#ffe0b0', vmask(0.6, 1.0) * 0.08)
    sitting(cv, 0.40, 0.92, 0.32, 1, '#e8443a', SK['tan'], arms='clasp', legc='#2a4a8a', shoe='#2a2a30', expr='calm', hair='short', hairc='#2a1a10')
    return fin(cv, 'silver')


@reg
def hz_lesson_off_switch():
    """The Off-Switch Compact: a large round red switch in a panel of glowing circuits, a human hand resting on it."""
    cv = Canvas(8223)
    cv.fill(vgrad('#2a3038', '#14181e', 0.0, 1.0))
    rng = np.random.default_rng(33)
    segs = []
    for i in range(18):
        x0, y0 = rng.random(), rng.random()
        x1 = x0 + (rng.random() - 0.5) * 0.4
        segs.append([(x0, y0), (x1, y0), (x1, y0 + (rng.random() - 0.5) * 0.3)])
    cm = lines(segs, 0.008)
    cv.glow(cm, '#2ad8ff', 0.015, 0.6)
    cv.add('#8af0ff', cm * 0.7)
    cv.add('#8af0ff', ells([(p[0][0], p[0][1], 0.012, 0.012) for p in segs]) * 0.8)
    cx, cy = 0.46, 0.50
    S(cv, ell(cx, cy, 0.27), '#f2c020', bv=0.025, gl=0.6, sh=0.45, ol=0.6)
    S(cv, ell(cx, cy, 0.21), '#3a3a40', bv=0.012, gl=0.4, sh=0.2, ol=0.55)
    S(cv, ell(cx, cy - 0.02, 0.18), rgrad(cx - 0.06, cy - 0.08, 0.25, '#ff6a50', '#9a120c'), bv=0.06, gl=0.8, sh=0.35, ol=0.6)
    skin = SK['olive']
    S(cv, poly([(1.0, 0.70), (0.80, 0.62), (0.74, 0.74), (1.0, 0.92)]), '#3a4a6a', bv=0.03, gl=0.3, sh=0.4, ol=0.6)
    palm = spoly([(0.52, 0.52), (0.62, 0.46), (0.76, 0.52), (0.80, 0.66), (0.70, 0.74), (0.58, 0.68)], 4)
    S(cv, palm, skin, bv=0.04, gl=0.35, sh=0.4, ol=0.6)
    for (x0, y0, x1, y1) in ((0.60, 0.48, 0.44, 0.38), (0.62, 0.52, 0.42, 0.45), (0.62, 0.57, 0.43, 0.53), (0.62, 0.62, 0.47, 0.61)):
        S(cv, line([(x0, y0), (x1, y1)], 0.045), skin, bv=0.018, gl=0.35, sh=0.25, ol=0.55)
    S(cv, line([(0.66, 0.70), (0.56, 0.74), (0.48, 0.70)], 0.05), skin, bv=0.02, gl=0.35, sh=0.3, ol=0.6)
    return fin(cv, 'silver')


@reg
def hz_lesson_habitat_safety():
    """Habitat Safety Convention: a round bulkhead hatch with a heavy wheel lock and a small life-ring emblem."""
    cv = Canvas(8224)
    cv.fill(vgrad('#8a929c', '#4a5058', 0.0, 1.0))
    cv.mul(union(lines([((0, y), (1, y)) for y in (0.12, 0.88)], 0.006), lines([((x, 0), (x, 1)) for x in (0.10, 0.90)], 0.006)), 0.3)
    cx, cy = 0.46, 0.53
    S(cv, ring(cx, cy, 0.33, 0.33, 0.06), '#e86a1a', bv=0.02, gl=0.5, sh=0.45, ol=0.6)
    S(cv, ell(cx, cy, 0.29), rgrad(cx - 0.08, cy - 0.1, 0.4, '#c8ced6', '#6a727c'), bv=0.04, gl=0.6, sh=0.3, ol=0.6)
    for a in range(0, 360, 45):
        x, y = cx + 0.33 * math.cos(math.radians(a)), cy + 0.33 * math.sin(math.radians(a))
        D(cv, ell(x, y, 0.014), '#4a4e56', bv=0.006, gl=0.6)
    sp = lines([((cx, cy), (cx + 0.15 * math.cos(math.radians(a)), cy + 0.15 * math.sin(math.radians(a)))) for a in (20, 140, 260)], 0.03)
    S(cv, union(ring(cx, cy, 0.15, 0.15, 0.04), sp), '#e86a1a', bv=0.012, gl=0.6, sh=0.4, ol=0.6)
    S(cv, ell(cx, cy, 0.045), '#3a3e46', bv=0.015, gl=0.7, sh=0.3, ol=0.55)
    lx, ly = 0.80, 0.18
    lr = ring(lx, ly, 0.075, 0.075, 0.045)
    S(cv, lr, '#f4f4f0', bv=0.015, gl=0.5, sh=0.4, ol=0.6)
    for a in (45, 135, 225, 315):
        cv.over('#e83a1a', lr * pie(lx, ly, 0.1, a - 20, a + 20) * 0.95)
    return fin(cv, 'silver')


@reg
def hz_lesson_broadcast():
    """Broadcast Architecture Rule: a small radio antenna sending gold rings to a row of tiny identical machines."""
    cv = Canvas(8225)
    lesson_field(cv, '#3a3e48', '#08090c')
    cv.over(vgrad('#2a2c32', '#121316', 0.8, 1.0), band(0.80, 1.05))
    ax, ay = 0.20, 0.30
    S(cv, union(line([(ax - 0.06, 0.80), (ax, ay)], 0.016), line([(ax + 0.06, 0.80), (ax, ay)], 0.016), line([(ax - 0.035, 0.60), (ax + 0.035, 0.60)], 0.01),
                line([(ax - 0.02, 0.45), (ax + 0.02, 0.45)], 0.01)), '#9aa4b0', bv=0.004, gl=0.5, sh=0.35, ol=0.6)
    cv.glow(ell(ax, ay, 0.02), '#ffd860', 0.03, 0.9)
    S(cv, ell(ax, ay, 0.022), '#ffe08a', bv=0.01, gl=0.8, sh=0.2, ol=0.5)
    for k, r in enumerate((0.12, 0.22, 0.32, 0.42, 0.52)):
        am = arc(ax, ay, r, r, -50, 60, 0.016)
        cv.glow(am, '#ffcf50', 0.015, 0.6 * (1 - k * 0.12))
        cv.over('#ffd860', am * (1 - k * 0.12))
    for i in range(4):
        x = 0.48 + i * 0.13
        y = 0.80
        S(cv, rrect(x - 0.045, y - 0.10, x + 0.045, y - 0.02, 0.012), '#b8c0ca', bv=0.012, gl=0.5, sh=0.35, ol=0.6)
        S(cv, union(line([(x - 0.03, y - 0.02), (x - 0.04, y + 0.0)], 0.01), line([(x + 0.03, y - 0.02), (x + 0.04, y + 0.0)], 0.01)), '#5a606a', bv=0.003, sh=0.2)
        D(cv, ell(x, y - 0.06, 0.016), '#ffd860', bv=0.006, gl=0.8)
        S(cv, line([(x, y - 0.10), (x, y - 0.14)], 0.006), '#8a929c', bv=0.002, sh=0.1)
    return fin(cv, 'silver')


@reg
def hz_lesson_last_term():
    """Charter of the Last Term: a chalk equation on a dark blackboard, its last term - a chalk hourglass, the
    lifetime of a civilization - circled in gold (no letters or digits: the house rule)."""
    cv = Canvas(8226)
    cv.fill(vgrad('#2a3430', '#141a18', 0.0, 1.0))
    texture(cv, band(-0.1, 1.1), 0.25, 40, 3)
    cv.add('#e8ece8', blur((noise(cv.rng, 6, 2) > 0.62).astype(np.float32), 0.02) * 0.06)
    S(cv, rect(-0.1, 0.86, 1.1, 0.92), '#8a6440', bv=0.01, gl=0.3, sh=0.4, ol=0.55)
    chalk = '#f2f4ee'
    y0 = 0.33
    sp = [(0.15 + 0.04 * t * math.cos(t * 10.0), y0 + 0.04 * t * math.sin(t * 10.0)) for t in np.linspace(0.08, 1.0, 34)]
    m = line(sp, 0.011)
    m = union(m, line([(0.235, y0 - 0.022), (0.30, y0 - 0.022)], 0.011), line([(0.235, y0 + 0.022), (0.30, y0 + 0.022)], 0.011))
    m = union(m, sline([(0.335, y0 + 0.005), (0.36, y0 - 0.022), (0.385, y0 + 0.004), (0.41, y0 + 0.03), (0.435, y0 + 0.004)], 0.011))
    for x in (0.47, 0.585, 0.695):
        m = union(m, ell(x, y0, 0.009))
    m = union(m, ring(0.528, y0, 0.03, 0.03, 0.01), ell(0.528, y0, 0.008))
    m = union(m, line([(0.62, y0 + 0.032), (0.645, y0 - 0.03), (0.67, y0 + 0.032), (0.62, y0 + 0.032)], 0.01))
    for (yy, x0, x1) in ((0.52, 0.12, 0.62), (0.64, 0.16, 0.70), (0.76, 0.12, 0.48)):
        m = union(m, sline([(x0 + (x1 - x0) * t, yy + 0.018 * math.sin(t * 13 + yy * 20)) for t in np.linspace(0, 1, 9)], 0.009))
    hx, hy = 0.80, y0
    hg = union(line([(hx - 0.05, hy - 0.08), (hx + 0.05, hy - 0.08)], 0.012), line([(hx - 0.05, hy + 0.08), (hx + 0.05, hy + 0.08)], 0.012),
               line([(hx - 0.038, hy - 0.08), (hx, hy), (hx + 0.038, hy - 0.08)], 0.01), line([(hx - 0.038, hy + 0.08), (hx, hy), (hx + 0.038, hy + 0.08)], 0.01),
               poly([(hx - 0.03, hy + 0.078), (hx, hy + 0.035), (hx + 0.03, hy + 0.078)]), poly([(hx - 0.017, hy - 0.045), (hx + 0.017, hy - 0.045), (hx, hy - 0.012)]),
               line([(hx, hy), (hx, hy + 0.05)], 0.004))
    m = union(m, hg)
    cv.over(chalk, m * np.clip(0.75 + 0.5 * (noise(cv.rng, 90, 1) - 0.5), 0, 1))
    gold = ring(hx, hy, 0.085, 0.115, 0.018)
    cv.glow(gold, '#ffcf50', 0.02, 0.7)
    cv.over('#ffd860', gold)
    D(cv, rect(0.30, 0.875, 0.40, 0.89), '#f8f8f0', bv=0.004, gl=0.3)
    return fin(cv, 'silver')


# ============================================================== event helpers
def back_person(cv, x, base, s, cloth='#4a5a7a', hairc='#2a1a10', skin=None, legc='#2a2a34', shoe='#1e1a16', stride=0.0,
                arms=None, up=0.0, bag=None, hands_on_head=False, hair_len=0.45):
    """A person seen from behind (walking away, or looking at something ahead); up > 0 tips the head back."""
    skin = skin or SK['fair']
    neck, hip, head = (x, base - 0.68 * s), (x, base - 0.36 * s), (x, base - 0.80 * s)
    lg = ([(x - 0.045 * s, base - 0.18 * s), (x - 0.05 * s - stride * s, base)], [(x + 0.045 * s, base - 0.18 * s), (x + 0.05 * s + stride * s, base)])
    if hands_on_head:
        A = ([(x - 0.2 * s, base - 0.8 * s), (x - 0.07 * s, base - 0.9 * s)], [(x + 0.2 * s, base - 0.8 * s), (x + 0.07 * s, base - 0.9 * s)])
    else:
        A = arms or ([(x - 0.14 * s, base - 0.52 * s), (x - 0.15 * s, base - 0.39 * s)], [(x + 0.14 * s, base - 0.52 * s), (x + 0.15 * s, base - 0.39 * s)])
    b = body(cv, neck, hip, s, 0, arms=A, legs=lg, cloth=cloth, skin=skin, legc=legc, shoe=shoe, head=head, sh=0.25, sleeve=0.9)
    hr = s * 0.095
    hm = ell(head[0], head[1], hr, hr * 1.05)
    cv.shape(hm, skin, bevel=hr * 0.4, gloss=0.2, shadow=0, outline=0.5, ow=OW())
    for sg in (-1, 1):
        cv.shape(ell(head[0] + sg * hr * 0.98, head[1] + hr * 0.05, hr * 0.18, hr * 0.26), skin, bevel=hr * 0.08, gloss=0.2, shadow=0, outline=0.4, ow=OW())
    hair = ell(head[0], head[1] - hr * (0.08 + up * 0.4), hr * 1.05, hr * 1.02) * band(-1, head[1] + hr * (hair_len - up * 0.5))
    cv.shape(hair, hairc, bevel=hr * 0.3, gloss=0.3, shadow=0, outline=0.45, ow=OW())
    m = union(b['mask'], hm)
    if bag:
        bm = rrect(x - s * 0.11, base - s * 0.70, x + s * 0.11, base - s * 0.46, s * 0.04)
        cv.shape(bm, bag, bevel=s * 0.03, gloss=0.4, shadow=0.2, outline=0.5, ow=OW())
        m = union(m, bm)
    if hands_on_head:
        for sg in (-1, 1):
            cv.shape(ell(x + sg * 0.07 * s, base - 0.9 * s, 0.04 * s), skin, bevel=0.01 * s, gloss=0.3, shadow=0.1, outline=0.5, ow=OW())
    return dict(all=m, head=head, hr=hr)


def hardhat(cv, hx, hy, hr, col='#f2c020'):
    dome = ell(hx, hy - hr * 0.42, hr * 1.08, hr * 0.85) * band(-1, hy - hr * 0.38)
    brim = ell(hx, hy - hr * 0.38, hr * 1.38, hr * 0.2)
    cv.shape(union(dome, brim), col, bevel=hr * 0.25, gloss=0.6, shadow=0.1, outline=0.5, ow=OW())
    cv.mul(line([(hx, hy - hr * 1.25), (hx, hy - hr * 0.45)], hr * 0.18) * dome, 0.15)


def face_mask(cv, hx, hy, hr, d=1, col='#bfe6d0'):
    """A surgical face mask over the lower face of a head drawn by hd()."""
    if d:
        m = spoly([(hx + d * hr * 0.05, hy + hr * 0.08), (hx + d * hr * 1.08, hy + hr * 0.05), (hx + d * hr * 1.02, hy + hr * 0.62),
                   (hx + d * hr * 0.55, hy + hr * 0.86), (hx + d * hr * 0.08, hy + hr * 0.62)], 3)
        cv.shape(line([(hx + d * hr * 0.1, hy + hr * 0.18), (hx - d * hr * 0.22, hy + hr * 0.05)], hr * 0.08), '#e8f0ec', bevel=0.002, shadow=0, outline=0.3, ow=OW())
    else:
        m = spoly([(hx - hr * 0.72, hy + hr * 0.12), (hx + hr * 0.72, hy + hr * 0.12), (hx + hr * 0.62, hy + hr * 0.7), (hx, hy + hr * 0.88), (hx - hr * 0.62, hy + hr * 0.7)], 3)
    cv.shape(m, col, bevel=hr * 0.2, gloss=0.3, shadow=0.1, outline=0.45, ow=OW())
    cv.mul(lines([((hx + (d or 1) * hr * 0.15, hy + hr * k), (hx + (d or 1) * hr * 0.95, hy + hr * k)) for k in (0.3, 0.45)], hr * 0.05) * m, 0.2)


def screen(cv, x0, y0, x1, y1, bg='#06120c', bezel='#2a2c30', r=0.02, glow=None):
    """A display panel: bezel, glass; returns the glass mask."""
    S(cv, rrect(x0, y0, x1, y1, r), bezel, bv=0.01, gl=0.4, sh=0.4, ol=0.6)
    g = rrect(x0 + 0.012, y0 + 0.012, x1 - 0.012, y1 - 0.012, r * 0.6)
    cv.over(bg, g)
    if glow:
        cv.glow(g, glow, 0.03, 0.4)
    return g


def city_silhouette(cv, base, x0, x1, rng, col='#0c0e14', hmin=0.06, hmax=0.22, n=None, windows=None, wcol='#ffd080', wp=0.45):
    """A row of buildings; windows=None draws them dark, otherwise a list collects window rects."""
    n = n or int((x1 - x0) / 0.05)
    xs = np.linspace(x0, x1, n + 1)
    bm = Z()
    wins = []
    for i in range(n):
        a, b_ = xs[i] + 0.002, xs[i + 1] - 0.002
        h = hmin + (hmax - hmin) * rng.random() ** 1.5
        bm = union(bm, rect(a, base - h, b_, base + 0.01))
        if windows is not None:
            for yy in np.arange(base - h + 0.012, base - 0.01, 0.022):
                for xx in np.arange(a + 0.006, b_ - 0.006, 0.014):
                    if rng.random() < wp:
                        wins.append((xx, yy, xx + 0.006, yy + 0.01))
    cv.over(col, bm)
    if windows is not None:
        windows.extend(wins)
    return bm


# ============================================================== DK chronicle events (256 px)
@reg
def hz_dk_hall():
    """The Hall of the Ages opens: schoolchildren stream through tall open doors into the gallery of the ages."""
    cv = Canvas(8301)
    ZS = [1.35, 1.9, 2.45, 3.0, 3.55, 4.1]
    ZF = 4.7
    vx, vy = hP(0, 1.0, ZF)
    cv.fill(rgrad(0.5, vy, 0.9, '#cbb894', '#2a221c', 0.75))
    fy = hP(0, 0, ZF)[1]
    floor = band(fy, 1.05)
    cv.over(vgrad('#9a8a70', '#e0d4bc', fy, 1.0), floor)
    jm = union(lines([(hP(x, 0, ZF), hP(x, 0, 0.6)) for x in (-1.4, -0.7, 0.0, 0.7, 1.4)], 0.0025),
               lines([(hP(-3, 0, z), hP(3, 0, z)) for z in (0.95, 1.2, 1.55, 2.0, 2.6, 3.4, 4.4)], 0.0025))
    cv.mul(jm * floor, 0.15)
    cv.add('#ffdc98', np.clip(1 - np.abs(XN - 0.5) / 0.2, 0, 1) * vmask(fy, fy + 0.2) * (1 - vmask(fy + 0.2, 0.9)) * floor * 0.45)
    fw = poly([hP(-2.3, 0, ZF), hP(-2.3, 2.6, ZF), hP(2.3, 2.6, ZF), hP(2.3, 0, ZF)])
    cv.over('#d8c6a2', fw)
    bay = poly([hP(x, y, ZF) for (x, y) in arch_path(0.62, 0.95)])
    by0, by1 = hP(0, 1.6, ZF)[1], hP(0, 0, ZF)[1]
    cv.glow(bay, '#ffd890', 0.03, 0.9)
    cv.over(vgrad('#fffaea', '#f2c870', by0, by1), bay)
    light_cone(cv, 0.5, by0 - 0.1, 0.5 - 0.04, 0.5 + 0.04, by1, '#ffffff', 0.35, 0.01)
    exhibits = [(-0.74, 1.62, 'axe'), (0.74, 2.17, 'tablet'), (-0.74, 2.72, 'press'), (0.74, 3.27, 'camera'), (-0.74, 3.82, 'vase'), (0.74, 4.37, 'bust')]
    kids = [(-0.12, 0.98, 'r', 0.55), (0.2, 1.04, 'y', 0.52), (0.45, 1.16, 'g', 0.5), (-0.42, 1.2, 'b', 0.55), (0.02, 1.55, 'o', 0.5),
            (0.3, 1.85, 'p', 0.52), (-0.25, 2.05, 'c', 0.5), (0.1, 2.5, 'T', 0.78)]
    kcol = {'r': ('#e03a2a', '#2a1a10'), 'y': ('#f2c020', '#5a3a1e'), 'g': ('#3aa04a', '#1a1410'), 'b': ('#2a6ad8', '#8a5a2a'),
            'o': ('#f0802a', '#2a1a10'), 'p': ('#c84a9a', '#1a1410'), 'c': ('#2ab0c0', '#5a3a1e'), 'T': ('#5a4a6a', '#3a2a1a')}
    items = [(z, 'ex', (x, kind)) for (x, z, kind) in exhibits] + [(z, 'kid', (x, k, h)) for (x, z, k, h) in kids] + [(z, 'rib', i) for i, z in enumerate(ZS)]
    items.sort(key=lambda t: (-t[0], 0 if t[1] == 'rib' else 1))
    for (z, kind, data) in items:
        if kind == 'rib':
            _hall_rib(cv, z, AGES[data])
        elif kind == 'ex':
            x, ek = data
            px, py = _plinth(cv, x, z, h=0.36, w=0.18)
            _exhibit(cv, ek, px, py, HK / z)
        else:
            x, k, h = data
            bx, by = hP(x, 0, z)
            cl, hc = kcol[k]
            back_person(cv, bx, by, h * HK / z, cloth=cl, hairc=hc, skin=[SK['tan'], SK['fair'], SK['brown'], SK['pale'], SK['olive']][int(abs(x * 10)) % 5],
                        legc='#2a3048', stride=0.06, bag=None if k == 'T' else ['#2a4a8a', '#c83a2a', '#3a8a3a', '#e8a020'][int(z * 10) % 4], up=0.3)
    for sg in (-1, 1):
        leaf = poly([(0.5 + sg * 0.62, -0.05), (0.5 + sg * 0.40, 0.08), (0.5 + sg * 0.40, 0.95), (0.5 + sg * 0.62, 1.05)])
        S(cv, leaf, hgrad('#5a3a22', '#3a2414', 0.5 + sg * 0.4, 0.5 + sg * 0.62), bv=0.01, gl=0.3, sh=0.4, ol=0.6)
        for (y0, y1) in ((0.16, 0.44), (0.52, 0.86)):
            pm = poly([(0.5 + sg * 0.43, y0 + 0.01), (0.5 + sg * 0.58, y0 - 0.02), (0.5 + sg * 0.58, y1 + 0.03), (0.5 + sg * 0.43, y1)])
            D(cv, pm, '#6a4628', bv=0.008, gl=0.3, ol=0.45)
        jamb = rect(min(0.5 + sg * 0.34, 0.5 + sg * 0.41), -0.05, max(0.5 + sg * 0.34, 0.5 + sg * 0.41), 1.05)
        S(cv, jamb, '#e2d6bc', bv=0.012, gl=0.3, sh=0.4, ol=0.55)
    S(cv, rect(0.12, -0.05, 0.88, 0.07), '#d8ccb0', bv=0.012, gl=0.3, sh=0.45, ol=0.55)
    cv.mul(lines([((x, 0.0), (x, 0.06)) for x in np.arange(0.2, 0.82, 0.06)], 0.004) * rect(0.12, 0, 0.88, 0.07), 0.25)
    return fin(cv)


@reg
def hz_dk_crafts():
    """The crafts remembered: masters of many crafts at one long table under their guild banners, apprentices at the door."""
    cv = Canvas(8302)
    cv.fill(vgrad('#3e2818', '#140a06', 0.0, 1.0))
    cv.mul(lines([((x, 0.0), (x, 1.0)) for x in np.arange(0.0, 1.0, 0.1)], 0.004), 0.3)
    cv.add('#ffcf80', rmask(0.45, 0.62, 0.7) * 0.25)
    cols = ['#b8302a', '#2a5ab0', '#3a8a4a', '#7a3a9a', '#c8902a']
    xs = [0.12, 0.29, 0.46, 0.63, 0.80]
    S(cv, rect(0.02, 0.085, 0.92, 0.10), '#c8a040', bv=0.004, gl=0.7, sh=0.4, ol=0.5)
    for i, (x, col) in enumerate(zip(xs, cols)):
        bn = poly([(x - 0.065, 0.095), (x + 0.065, 0.095), (x + 0.065, 0.40), (x, 0.36), (x - 0.065, 0.40)])
        S(cv, bn, vgrad(lighten(col, 0.15), darken(col, 0.25), 0.1, 0.4), bv=0.01, gl=0.3, sh=0.4, ol=0.55)
        cv.mul(lines([((x - 0.03, 0.1), (x - 0.025, 0.38)), ((x + 0.035, 0.1), (x + 0.03, 0.38))], 0.006) * bn, 0.15)
        ey = 0.23
        g = '#f2d070'
        if i == 0:
            m = spoly([(x - 0.045, ey), (x - 0.02, ey - 0.02), (x + 0.02, ey - 0.02), (x + 0.045, ey), (x + 0.02, ey + 0.02), (x - 0.02, ey + 0.02)], 3)
        elif i == 1:
            m = union(ring(x, ey, 0.038, 0.038, 0.008), line([(x, ey), (x, ey - 0.025)], 0.006), line([(x, ey), (x + 0.018, ey + 0.008)], 0.006))
        elif i == 2:
            m = union(line([(x - 0.04, ey + 0.03), (x + 0.0, ey - 0.01)], 0.01), poly([(x - 0.005, ey - 0.005), (x + 0.035, ey - 0.04), (x + 0.012, ey + 0.002)]))
        elif i == 3:
            m = sub(spoly([(x - 0.04, ey - 0.03), (x + 0.04, ey - 0.03), (x + 0.035, ey + 0.015), (x, ey + 0.045), (x - 0.035, ey + 0.015)], 3),
                    union(ell(x - 0.016, ey - 0.008, 0.009, 0.006), ell(x + 0.016, ey - 0.008, 0.009, 0.006), arc(x, ey + 0.01, 0.018, 0.012, 20, 160, 0.006)))
        else:
            m = union(line([(x, ey - 0.04), (x - 0.03, ey + 0.04)], 0.008), line([(x, ey - 0.04), (x + 0.03, ey + 0.04)], 0.008), ell(x, ey - 0.04, 0.008))
        D(cv, m, g, bv=0.004, gl=0.6, ol=0.4)
    dx0 = 0.86
    door = union(rect(dx0, 0.30, 0.99, 0.90), ell(dx0 + 0.065, 0.30, 0.065, 0.07))
    cv.over(vgrad('#f2d8a0', '#c89050', 0.25, 0.9), door)
    for (x, y, hr, sk, hc, ex) in ((0.885, 0.50, 0.026, SK['tan'], '#2a1a10', 'wonder'), (0.93, 0.47, 0.028, SK['fair'], '#8a5a2a', 'awe'),
                                   (0.965, 0.52, 0.025, SK['brown'], '#1a1410', 'wonder'), (0.91, 0.57, 0.03, SK['olive'], '#2a1a10', 'happy')):
        S(cv, rect(x - hr * 1.2, y + hr, x + hr * 1.2, y + hr * 4), ['#4a6a8a', '#8a4a3a', '#5a7a4a', '#7a6a4a'][int(x * 100) % 4], bv=0.006, gl=0.2, sh=0.3, ol=0.5)
        hd(cv, x, y, hr, sk, d=-1, expr=ex, hair='short', hairc=hc)
    S(cv, sub(rect(0.84, 0.22, 1.01, 0.92), door), '#5a3a22', bv=0.01, gl=0.3, sh=0.4, ol=0.55)
    masters = [(0.12, '#6a2a2a', SK['fair'], dict(hair='bald', hairc='#e0dcd4', beard='full', beardc='#e8e4dc'), ('skull', '#2a1a1a')),
               (0.29, '#2a3a6a', SK['brown'], dict(hair='short', hairc='#1a1410'), None),
               (0.46, '#e8e4dc', SK['olive'], dict(hair='bun', hairc='#3a2a1a'), None),
               (0.63, '#4a2a5a', SK['pale'], dict(hair='long', hairc='#c8a060'), ('beret', '#2a1a2a')),
               (0.80, '#5a4a2a', SK['tan'], dict(hair='short', hairc='#e0dcd4', beard='short', beardc='#e0dcd4'), None)]
    for (x, cl, sk, hk, hat) in masters:
        neck, hip = (x, 0.55), (x, 0.80)
        b = body(cv, neck, hip, 0.36, 0, arms=([(x - 0.075, 0.65), (x - 0.03, 0.70)], [(x + 0.075, 0.65), (x + 0.03, 0.70)]), legs=(None, None),
                 cloth=cl, skin=sk, head=(x, 0.48), sh=0.3, sw=0.3)
        hd(cv, x, 0.475, 0.042, sk, d=0, expr='calm', **hk)
        if hat:
            cap(cv, x, 0.475, 0.042, hat[0], hat[1], 0)
        warm_light(cv, b['mask'], 0.45, 0.66, 0.5, '#ffcf80', 0.3)
    S(cv, rect(-0.05, 0.70, 1.05, 0.745), '#6a4424', bv=0.008, gl=0.5, sh=0.4, ol=0.6)
    S(cv, rect(-0.05, 0.745, 1.05, 1.05), vgrad('#3a2414', '#1a0e08', 0.745, 1.0), bv=0.01, gl=0.2, sh=0, ol=0.5)
    cv.add('#ffe0a0', rect(-0.05, 0.70, 1.05, 0.705) * 0.4)
    for x in (0.205, 0.375, 0.545, 0.715):
        candle(cv, x, 0.715, h=0.07, w=0.012)
    for (x, kind) in ((0.12, 'scroll'), (0.46, 'book'), (0.80, 'gear')):
        if kind == 'scroll':
            D(cv, rrect(x - 0.05, 0.695, x + 0.05, 0.71, 0.007), '#ecdcae', bv=0.004, gl=0.3)
        elif kind == 'book':
            D(cv, rect(x - 0.04, 0.69, x + 0.04, 0.705), '#7a2a22', bv=0.004, gl=0.4)
        else:
            D(cv, K.gear(x, 0.695, 0.02, 8), '#c8a040', bv=0.004, gl=0.6)
    return fin(cv)


@reg
def hz_dk_wonders():
    """The wonders kept: restorers on scaffolding round an ancient temple, travellers at the gate, an orbital tower beyond."""
    cv = Canvas(8303)
    K.sky(cv, 'day', horizon=0.74, clouds=0.25)
    tx = 0.86
    cv.glow(line([(tx, 0.74), (tx, -0.05)], 0.008), '#ffffff', 0.02, 0.3)
    S(cv, poly([(tx - 0.012, 0.74), (tx - 0.003, -0.05), (tx + 0.003, -0.05), (tx + 0.012, 0.74)]), '#e8eef6', bv=0.003, gl=0.6, sh=0.1, ol=0.4)
    S(cv, ell(tx, 0.26, 0.022, 0.01), '#f2f4f8', bv=0.004, gl=0.6, sh=0.1, ol=0.4)
    K.land(cv, '#c8aa72', 0.74, haze_col='#bfe0f5', haze=0.45)
    K.temple(cv, 0.38, 0.80, 0.62, 0.56, 6, '#e0c088', '#c8a060')
    tm = rect(0.07, 0.22, 0.69, 0.80)
    n = noise(cv.rng, 18, 3)
    cv.mul(tm * np.clip((n - 0.55) * 2.5, 0, 1), 0.35)
    pipe = '#8a929c'
    sc = union(lines([((x, 0.30), (x, 0.82)) for x in (0.45, 0.56, 0.67)], 0.008),
               lines([((0.43, y), (0.69, y)) for y in (0.34, 0.50, 0.66)], 0.007),
               lines([((0.45, 0.50), (0.56, 0.34)), ((0.56, 0.66), (0.67, 0.50)), ((0.45, 0.82), (0.56, 0.66))], 0.005))
    S(cv, sc, pipe, bv=0.002, gl=0.6, sh=0.35, ol=0.5)
    for y in (0.34, 0.50):
        S(cv, rect(0.43, y - 0.012, 0.69, y + 0.004), '#a8784a', bv=0.003, gl=0.3, sh=0.4, ol=0.5)
    b1 = lp(cv, 0.52, 0.322, 0.20, -1, cloth='#f08a1a', skin=SK['tan'], legc='#2a3a5a', expr='calm', hair='short', hairc='#1a1410',
            arms=([(-0.1, -0.5), (-0.08, -0.38)], [(0.17, -0.58), (0.27, -0.62)]))
    hardhat(cv, b1['head'][0], b1['head'][1], b1['hr'], '#f8f8f0')
    hx, hy = 0.52 - 0.27 * 0.20, 0.322 - 0.62 * 0.20
    S(cv, rect(hx - 0.02, hy - 0.012, hx + 0.008, hy + 0.008), '#2a2e36', bv=0.003, gl=0.5, sh=0.2, ol=0.5)
    beam = line([(hx - 0.02, hy - 0.004), (0.24, 0.20)], 0.003)
    cv.glow(beam, '#3aff5a', 0.008, 0.8)
    cv.add('#b0ffb8', beam)
    cv.glow(ell(0.24, 0.20, 0.008), '#7aff8a', 0.012, 0.9)
    b2 = lp(cv, 0.61, 0.482, 0.21, -1, cloth='#f2c020', skin=SK['fair'], legc='#3a3a40', expr='calm', hair='bun', hairc='#5a3a1e',
            arms=([(0.08, -0.5), (0.18, -0.46)], [(0.14, -0.52), (0.22, -0.5)]))
    hardhat(cv, b2['head'][0], b2['head'][1], b2['hr'], '#f8f8f0')
    nx_, ny_ = 0.61 - 0.2 * 0.21, 0.482 - 0.48 * 0.21
    D(cv, rot(rect(nx_ - 0.025, ny_ - 0.018, nx_ + 0.005, ny_ + 0.012), 15, nx_, ny_), '#f4f0e4', bv=0.003, gl=0.2)
    S(cv, union(rect(0.735, 0.70, 0.765, 0.84), rect(0.80, 0.70, 0.83, 0.84)), '#d8c49a', bv=0.006, gl=0.3, sh=0.4, ol=0.55)
    S(cv, rect(0.83, 0.76, 1.05, 0.84), '#c8b080', bv=0.006, gl=0.2, sh=0.35, ol=0.5)
    q = [(0.79, 0.95, 0.20, '#2a6ab0', SK['brown'], 'n'), (0.86, 0.95, 0.19, '#f2f2ee', SK['fair'], 's'), (0.93, 0.96, 0.21, '#b8402a', SK['olive'], 'n'),
         (0.995, 0.95, 0.19, '#f2f2ee', SK['tan'], 's'), (0.70, 0.96, 0.14, '#e8b030', SK['pale'], 'n')]
    for (x, base, s, cl, sk, kind) in q:
        if kind == 's':
            suited(cv, x, base, s, -1)
        else:
            lp(cv, x, base, s, -1, cloth=cl, skin=sk, legc='#2a2a34', expr='calm', hair='short', hairc='#2a1a10')
    return fin(cv)


@reg
def hz_dk_thorns():
    """The last thorn: a crane lowers a dark stone spike at the edge of the field, workers step back, a granite monolith in front."""
    cv = Canvas(8304)
    hz = 0.50
    cv.fill(vgrad('#dcdad4', '#f8f4ea', 0.0, hz))
    K.land(cv, '#c4945a', hz, haze_col='#f2e8d6', haze=0.55, rough=0.4)
    cv.add('#f2e2c0', vmask(hz, 0.75) * (1 - vmask(0.75, 1.0)) * 0.12)
    rng = np.random.default_rng(304)
    rows = [(70, hz + 0.003, hz + 0.03, 0.015, 0.04, 0.16, -0.05, 1.05), (26, hz + 0.03, hz + 0.1, 0.05, 0.13, 0.14, -0.05, 0.62),
            (6, hz + 0.1, hz + 0.18, 0.15, 0.24, 0.13, 0.0, 0.45)]
    _thorn_field(cv, rows, rng, light='#c8a070')
    cx_, top_ = 0.86, 0.06
    S(cv, union(rect(0.80, 0.70, 1.02, 0.80), rect(0.84, 0.62, 0.96, 0.71)), '#f0b020', bv=0.008, gl=0.5, sh=0.4, ol=0.6)
    D(cv, rect(0.86, 0.64, 0.92, 0.68), '#8ac0e0', bv=0.003, gl=0.7)
    S(cv, rrect(0.79, 0.80, 1.03, 0.85, 0.02), '#2a2a2e', bv=0.008, gl=0.3, sh=0.4, ol=0.6)
    boom = union(line([(0.88, 0.66), (0.50, 0.06)], 0.012), line([(0.92, 0.66), (0.53, 0.07)], 0.012))
    web = lines([((0.88 - 0.38 * t, 0.66 - 0.6 * t), (0.92 - 0.39 * (t + 0.06), 0.66 - 0.59 * (t + 0.06))) for t in np.arange(0.0, 0.95, 0.12)], 0.005)
    S(cv, union(boom, web), '#e8a818', bv=0.003, gl=0.5, sh=0.3, ol=0.55)
    S(cv, line([(0.515, 0.07), (0.515, 0.30)], 0.004), '#2a2a2a', bv=0.001, sh=0.1, ol=0.3)
    S(cv, union(rect(0.505, 0.30, 0.525, 0.32), arc(0.515, 0.335, 0.01, 0.012, 300, 600, 0.004)), '#5a5a62', bv=0.002, gl=0.5, sh=0.2)
    sp, tip = thorn_m(0.51, 0.66, 0.36, 14, 0.06, rng)
    sp = shift(sp, 0.0, -0.0)
    cv.mul(blur(poly([(0.48, 0.70), (0.56, 0.70), (0.30, 0.74), (0.28, 0.72)]), 0.01), 0.35)
    S(cv, sp, '#1c1614', bv=0.016, gl=0.2, sh=0.35, ol=0.6)
    S(cv, union(line([(0.515, 0.335), (0.565, 0.40)], 0.004), line([(0.515, 0.335), (0.49, 0.42)], 0.004)), '#2a2a2a', bv=0.001, sh=0.1)
    for (x, s, d, cl) in ((0.66, 0.24, -1, '#f08a1a'), (0.73, 0.22, -1, '#f2c020'), (0.36, 0.20, 1, '#f08a1a')):
        b = lp(cv, x, 0.84 if x > 0.5 else 0.80, s, d, cloth=cl, skin=SK['tan'] if x < 0.7 else SK['fair'], legc='#2a3a5a', legs='walk', expr='calm',
               hair='short', hairc='#2a1a10', arms=([(-0.12, -0.5), (-0.18, -0.4)], [(0.1, -0.52), (0.22, -0.6)]))
        hardhat(cv, b['head'][0], b['head'][1], b['hr'], '#f8f8f0')
    mono = poly([(0.02, 1.02), (0.035, 0.52), (0.07, 0.47), (0.24, 0.48), (0.27, 0.53), (0.28, 1.02)])
    S(cv, mono, vgrad('#a8a49e', '#5a5650', 0.47, 1.0), bv=0.02, gl=0.15, sh=0.45, ol=0.6)
    texture(cv, mono, 0.35, 80)
    g = Z()
    for r in range(8):
        y = 0.55 + r * 0.055
        if r in (1, 4):
            g = union(g, ring(0.09, y + 0.012, 0.022, 0.026, 0.006), ell(0.082, y + 0.004, 0.004), ell(0.098, y + 0.004, 0.004), ell(0.09, y + 0.022, 0.006, 0.008))
            g = union(g, line([(0.16, y - 0.01), (0.20, y + 0.03), (0.24, y - 0.01)], 0.006))
        else:
            g = union(g, lines([((0.06 + c * 0.04, y), (0.09 + c * 0.04, y)) for c in range(5) if (r + c) % 3], 0.005))
    carve(cv, g * mono, '#3a2a22', 0.75, 0.003)
    return fin(cv)


@reg
def hz_dk_organ():
    """A new note: a volunteer lifts a small sandbag from one organ pedal to another; the audience listens, eyes closed."""
    cv = Canvas(8305)
    cv.fill(vgrad('#6e7076', '#46464c', 0.0, 1.0))
    blk = union(lines([((0, y), (1, y)) for y in np.arange(0.04, 0.8, 0.06)], 0.003),
                lines([((x + (0.05 if int(y / 0.06) % 2 else 0), y), (x + (0.05 if int(y / 0.06) % 2 else 0), y + 0.06)) for y in np.arange(0.04, 0.8, 0.06) for x in np.arange(0.0, 1.0, 0.1)], 0.003))
    cv.mul(blk, 0.22)
    texture(cv, band(-0.1, 1.1), 0.18, 30, 3)
    wm = poly([(0.10, 0.36)] + [(0.18 - 0.08 * math.cos(math.radians(a)), 0.16 - 0.08 * math.sin(math.radians(a))) for a in np.linspace(0, 180, 16)] + [(0.26, 0.36)])
    cv.over('#eef4fa', wm)
    cv.glow(wm, '#e6eef8', 0.04, 0.6)
    light_cone(cv, 0.18, 0.26, 0.30, 0.72, 0.92, '#e8f0fa', 0.2, 0.03)
    cv.over(vgrad('#5a5650', '#38342e', 0.80, 1.0), band(0.80, 1.05))
    ox, ob = 0.74, 0.80
    S(cv, rect(ox - 0.12, ob - 0.11, ox + 0.12, ob), '#8a6440', bv=0.008, gl=0.3, sh=0.4, ol=0.55)
    for (dx, h, w) in ((-0.08, 0.30, 0.022), (-0.045, 0.42, 0.026), (-0.005, 0.50, 0.03), (0.035, 0.38, 0.026), (0.075, 0.26, 0.022)):
        organ_pipe(cv, ox + dx, ob - 0.11 - h, ob - 0.11 - h * 0.25, ob - 0.12, w, '#c8ced6')
    case = rect(ox - 0.15, ob - 0.66, ox + 0.15, ob + 0.01)
    cv.add('#dfeaf4', case * 0.06)
    cv.add('#f2f8ff', np.clip(case - erode_m(case, 5), 0, 1) * 0.5)
    for (dx, by) in ((-0.07, ob + 0.03), (0.0, ob + 0.035), (0.07, ob + 0.03)):
        S(cv, rect(ox + dx - 0.025, by - 0.008, ox + dx + 0.025, by + 0.006), '#d8c8a0', bv=0.002, sh=0.25)
    sandbag(cv, ox - 0.07, ob + 0.024, 0.04)
    b = lp(cv, 0.58, 0.93, 0.40, 1, cloth='#3a5a7a', skin=SK['fair'], legc='#2a2a30', expr='calm', hair='short', hairc='#5a3a1e', lean=0.12,
           arms=([(0.1, -0.5), (0.27, -0.33)], [(0.14, -0.5), (0.3, -0.31)]))
    hx, hy = 0.58 + 0.3 * 0.40, 0.93 - 0.31 * 0.40
    sandbag(cv, hx, hy + 0.025, 0.045)
    hand(cv, hx - 0.012, hy, 0.012, SK['fair'])
    rows = [(0.70, 0.22, [(0.06, SK['tan'], '#4a5a3a', dict(hair='short', hairc='#1a120c')), (0.20, SK['fair'], '#6a3a3a', dict(hair='bun', hairc='#5a3a1e')),
                          (0.34, SK['brown'], '#3a4a6a', dict(hair='short', hairc='#1a120c'))]),
            (0.80, 0.28, [(0.01, SK['olive'], '#5a4a6a', dict(hair='long', hairc='#2a1a10')), (0.18, SK['pale'], '#2a4a5a', dict(hair='short', hairc='#c89a5a')),
                          (0.35, SK['fair'], '#7a5a6a', dict(hair='bun', hairc='#f2f0ea'))])]
    for (sy, s, ppl) in rows:
        for (x, sk, cl, hk) in ppl:
            lg = s * 0.29
            chair = union(rect(x - 0.03, sy - 0.006, x + 0.08, sy + 0.012), rect(x - 0.026, sy - 0.17, x - 0.014, sy + lg), rect(x + 0.064, sy, x + 0.076, sy + lg))
            S(cv, chair, '#7a5a3a', bv=0.003, gl=0.3, sh=0.35, ol=0.5)
            old = hk.get('hairc') == '#f2f0ea'
            bb = seated(cv, x, sy, s, 1, cloth=cl, skin=sk, legc='#2a2a30', expr='bliss' if old else 'still', hr=s * 0.105 if old else None, **hk)
            warm_light(cv, bb['all'], 0.6, 0.3, 0.8, '#ffe8c8', 0.18)
            if old:
                cv.over('#ffb0a0', ell(bb['head'][0] + 0.02, bb['head'][1] + 0.012, 0.012, 0.008) * 0.35)
    return fin(cv)


@reg
def hz_dk_all_who_lived():
    """The hundred-billionth page: a young reader floating in the archive touches a page that holds only a blank outline."""
    cv = Canvas(8306)
    cv.fill(rgrad(0.72, 0.4, 1.1, '#2a2440', '#04060e', 0.8))
    rng = np.random.default_rng(306)
    for k in range(9):
        cy = 0.12 + k * 0.11
        ry = 0.03 + k * 0.012
        sc = 0.5 + k * 0.08
        pts = [(x, cy + ry * (1 - ((x - 0.15) / 0.9) ** 2) * 0.8) for x in np.linspace(-0.1, 1.1, 26)]
        cv.over('#c8a060', line(pts, 0.004) * 0.5)
        panels = []
        for x in np.arange(-0.08 + (k % 2) * 0.02, 1.1, 0.045 * sc):
            y = cy + ry * (1 - ((x - 0.15) / 0.9) ** 2) * 0.8
            if rng.random() < 0.85:
                panels.append((x, y - 0.045 * sc, x + 0.03 * sc, y - 0.006))
        pm = rects(panels)
        cv.glow(pm, '#ffc860', 0.012, 0.35)
        cv.over('#ffe6b0', pm * (0.55 + 0.04 * k))
    cv.mul(rmask(0.2, 0.55, 0.55), 0.3)
    px0, py0, px1, py1 = 0.54, 0.16, 0.90, 0.72
    pg = rrect(px0, py0, px1, py1, 0.015)
    cv.glow(pg, '#ffd070', 0.08, 0.9)
    S(cv, pg, rgrad(0.72, 0.38, 0.5, '#fffaea', '#f6dca0'), bv=0.01, gl=0.3, sh=0.3, ol=0.5)
    cxp, cyp = 0.72, 0.38
    outline = union(ring(cxp, cyp, 0.06, 0.07, 0.006), arc(cxp, cyp + 0.21, 0.12, 0.11, 180, 360, 0.006))
    cv.over('#c8a060', outline * 0.85)
    cv.over('#8a6a3a', line([(0.62, 0.60), (0.82, 0.60)], 0.006) * 0.8)
    neck, hip = (0.35, 0.47), (0.27, 0.64)
    head = (0.37, 0.415)
    cl = '#2a8a8a'
    b = body(cv, neck, hip, 0.5, 1, arms=([(0.30, 0.56), (0.24, 0.62)], [(0.46, 0.46), (0.55, 0.445)]), legs=([(0.22, 0.78), (0.14, 0.86)], [(0.29, 0.79), (0.24, 0.92)]),
             cloth=cl, skin=SK['brown'], legc='#1e4a5a', shoe='#2a2420', head=head, sh=0.2, leg_front=True)
    hm = hd(cv, head[0], head[1], 0.05, SK['brown'], d=1, expr='wonder', hair='long', hairc='#1a120c', look=(0.6, 0.0))
    m = union(b['mask'], hm)
    warm_light(cv, m, 0.62, 0.42, 0.45, '#ffd890', 0.5)
    rim(cv, m, '#ffd890', 1.0, 0.0, 0.8, 0.005)
    cv.glow(ell(0.552, 0.445, 0.01), '#ffffff', 0.02, 0.9)
    return fin(cv)


@reg
def hz_dk_epilogue():
    """The Long Chronicle: under the open dome the keeper seals the great book; copies rise as streaks of light toward the Moon."""
    cv = Canvas(8307)
    cv.fill(vgrad('#02040e', '#0e1838', 0.0, 0.7))
    milkyway(cv, 0.3, 0.25, -30, 0.2, '#c8d4ff', 0.25)
    starfield(cv, 220, 1.0, big=3)
    mx, my = 0.76, 0.17
    disc, lam = orb(cv, mx, my, 0.065, '#d8d8d2', light=(0.8, -0.3, 0.35), amb=0.03)
    cv.glow(disc, '#c8d0e0', 0.03, 0.25)
    streaks = [((0.10, 0.62), (0.30, 0.30), (mx - 0.06, my + 0.06)), ((0.30, 0.60), (0.45, 0.35), (mx - 0.03, my + 0.08)),
               ((0.88, 0.62), (0.95, 0.40), (mx + 0.08, my + 0.07)), ((0.62, 0.58), (0.62, 0.30), (0.56, 0.06)), ((0.18, 0.64), (0.14, 0.36), (0.22, 0.04))]
    for (p0, p1, p2) in streaks:
        pts = bez(p0, p1, p2, 30)
        tr = blade(pts, 0.001, 0.012)
        fade = np.clip(1 - (YN - p2[1]) / max(0.05, p0[1] - p2[1]), 0, 1) ** 0.7
        cv.add('#9ab4ff', blur(tr, 0.014) * fade * 0.9)
        cv.add('#eef4ff', tr * fade)
        sunstar(cv, p2[0], p2[1], 0.006, '#ffffff', '#c8d8ff', 4, 0.05, 0.002, 6, 1.0, 45)
    dome = Z()
    for a in np.linspace(-70, 70, 8):
        pts = [(0.5 + 1.0 * math.sin(math.radians(a)) * math.cos(math.radians(e)), 0.70 - 0.66 * math.sin(math.radians(e))) for e in np.linspace(0, 62, 20)]
        dome = union(dome, line(pts, 0.006))
    dome = union(dome, line([(0.5 + 0.47 * math.cos(math.radians(a)), 0.70 - 0.583 + 0.03 * math.sin(math.radians(a))) for a in np.linspace(180, 360, 40)], 0.012))
    cv.shape(dome, '#3a3020', bevel=0.003, gloss=0.3, shadow=0, outline=0.4, ow=0.004, grad=0)
    cv.add('#ffcf70', dome * vmask(0.1, 0.7) * 0.35)
    fl = band(0.70, 1.05)
    cv.over(vgrad('#0c0e18', '#040508', 0.70, 1.0), fl)
    cv.over('#5a4a30', line([(-0.1, 0.705), (1.1, 0.705)], 0.006))
    bx, by = 0.42, 0.66
    lit = (bx, by, 1.15, '#ffcf80')
    cv.add('#ffcf80', rmask(bx, 0.80, 0.45) * fl * 0.35)
    cv.add('#e8b848', ring(bx, 0.84, 0.30, 0.06, 0.006) * 0.5)
    crowd_l = [(0.06, 0.97, 0.40, 1, 'suit'), (0.17, 0.90, 0.30, 1, 'elder'), (0.26, 0.93, 0.22, 1, 'child'), (0.84, 0.88, 0.30, -1, 'woman'),
               (0.95, 0.96, 0.40, -1, 'habitat'), (0.73, 0.84, 0.24, -1, 'suit'), (0.30, 0.82, 0.22, 1, 'woman2')]
    crowd_l.sort(key=lambda p: p[1])
    for (x, base, s, d, kind) in crowd_l:
        if base > 0.86:
            continue
        _epi_person(cv, x, base, s, d, kind, lit)
    cv.glow(ell(bx, by - 0.01, 0.13, 0.05), '#ffd880', 0.08, 0.9)
    light_cone(cv, bx, by - 0.02, bx - 0.3, bx + 0.3, -0.1, '#ffe6a8', 0.12, 0.04)
    S(cv, poly([(bx - 0.045, 0.92), (bx - 0.025, by + 0.05), (bx + 0.025, by + 0.05), (bx + 0.045, 0.92)]), '#4a3a28', bv=0.008, gl=0.4, sh=0.35, ol=0.6)
    S(cv, poly([(bx - 0.15, by + 0.055), (bx + 0.15, by + 0.055), (bx + 0.12, by + 0.0), (bx - 0.12, by + 0.0)]), '#5a4630', bv=0.006, gl=0.4, sh=0.3, ol=0.55)
    bk = poly([(bx - 0.13, by + 0.01), (bx + 0.12, by + 0.01), (bx + 0.10, by - 0.03), (bx - 0.11, by - 0.03)])
    pagesm = poly([(bx - 0.12, by + 0.012), (bx + 0.11, by + 0.012), (bx + 0.11, by + 0.03), (bx - 0.12, by + 0.03)])
    cv.glow(pagesm, '#ffe090', 0.03, 1.0)
    S(cv, pagesm, '#fff2c0', bv=0.004, gl=0.6, sh=0.2, ol=0.4)
    S(cv, bk, '#6a1e18', bv=0.012, gl=0.5, sh=0.3, ol=0.6)
    D(cv, union(rect(bx - 0.10, by - 0.02, bx + 0.09, by - 0.012), rect(bx - 0.10, by + 0.0, bx + 0.09, by + 0.006)), '#d8a838', bv=0.003, gl=0.7)
    cv.add('#ffe8a0', np.clip(pagesm - shift(pagesm, 0, 0.006), 0, 1) * 0.6)
    kp = lp(cv, 0.58, 0.93, 0.50, -1, cloth='#d6d0c2', skin=SK['fair'], robe='long', robec='#ccc6b6', legc='#3a3630', expr='serene', hair='bald',
            hairc='#e8e4dc', beard='short', beardc='#ece8e0', arms=([(0.22, -0.55), (0.32, -0.53)], [(0.26, -0.55), (0.34, -0.56)]), lit=lit, dark=0.15)
    sx_, sy_ = 0.58 - 0.34 * 0.5, 0.93 - 0.56 * 0.5
    S(cv, ell(sx_ - 0.012, sy_ + 0.01, 0.022, 0.016), '#c8281e', bv=0.008, gl=0.6, sh=0.3, ol=0.55)
    for (x, base, s, d, kind) in crowd_l:
        if base > 0.86:
            _epi_person(cv, x, base, s, d, kind, lit)
    return fin(cv)


def _epi_person(cv, x, base, s, d, kind, lit):
    dk = 0.38
    if kind == 'suit':
        suited(cv, x, base, s, d, lit=lit, dark=dk)
    elif kind == 'child':
        lp(cv, x, base, s, d, cloth='#c8302a', skin=SK['tan'], legc='#2a3048', expr='wonder', hair='short', hairc='#2a1a10', lit=lit, dark=dk)
    elif kind == 'elder':
        lp(cv, x, base, s, d, cloth='#5a4636', skin=SK['dark'], robe='coat', legc='#2a2a30', expr='still', hair='bald', hairc='#e0dcd4', lit=lit, dark=dk)
    elif kind.startswith('woman'):
        lp(cv, x, base, s, d, cloth='#7a2a3a' if kind == 'woman' else '#2a5a4a', skin=SK['olive'] if kind == 'woman' else SK['pale'], robe='skirt',
           legc='#2a2026', expr='still', hair='bun', hairc='#1e1410', lit=lit, dark=dk)
    else:
        lp(cv, x, base, s, d, cloth='#4aa89a', skin=SK['brown'], robe='long', legc='#2a3a40', expr='still', hair='short', hairc='#1a1410', lit=lit, dark=dk)


# ============================================================== DF events (256 px): the offer, then a warning and a trial per crisis
def aurora(cv, xs, y0=0.05, y1=0.5, cols=('#3aff8a', '#ff4a6a'), a=0.45, wid=0.11, red=0.0):
    for i, x0 in enumerate(xs):
        n = noise(cv.rng, 7, 2)
        cur = np.clip(1 - np.abs(XN - x0 - 0.05 * np.sin(YN * 8 + i * 2)) / wid, 0, 1) * np.clip((YN - y0) / 0.08, 0, 1) * np.clip((y1 - YN) / (y1 - y0), 0, 1)
        cv.add(cols[0], cur * a * (0.6 + 0.5 * n))
        if red:
            top = np.clip(1 - np.abs(XN - x0 - 0.05 * np.sin(YN * 8 + i * 2)) / wid, 0, 1) * np.clip((y0 + 0.12 - YN) / 0.12, 0, 1) * np.clip((YN + 0.05) / 0.1, 0, 1)
            cv.add(cols[1], top * red * (0.6 + 0.5 * n))


@reg
def hz_df_offer():
    """The offer: a quiet desk at night, an open folder of photographs and graphs, a reading lamp, a city under a faint
    aurora beyond the tall window, one bright satellite crossing."""
    cv = Canvas(8401)
    cv.fill(vgrad('#030716', '#14244a', 0.0, 0.6))
    starfield(cv, 90, 0.6, big=0)
    aurora(cv, (0.32, 0.6), 0.06, 0.5, a=0.3)
    rng = np.random.default_rng(401)
    wins = []
    city_silhouette(cv, 0.60, 0.14, 0.86, rng, '#080a12', 0.05, 0.22, None, wins, wp=0.3)
    cv.add('#ffd080', rects(wins, soft=0.4) * 0.9)
    cv.add('#ffffff', blur(line([(0.57, 0.15), (0.655, 0.125)], 0.003), 0.003) * 0.5)
    cv.glow(ell(0.66, 0.123, 0.005), '#ffffff', 0.015, 1.0)
    win = rect(0.16, 0.04, 0.84, 0.60)
    cv.over(vgrad('#2a2420', '#120e0a', 0.0, 1.0), 1 - win)
    S(cv, union(np.clip(rect(0.14, 0.02, 0.86, 0.62) - win, 0, 1), rect(0.494, 0.04, 0.506, 0.60), rect(0.16, 0.315, 0.84, 0.327)), '#3a3028', bv=0.006, gl=0.3, sh=0.3, ol=0.55)
    for sg in (-1, 1):
        dr = poly([(0.5 + sg * 0.46, 0.0), (0.5 + sg * 0.33, 0.0), (0.5 + sg * 0.36, 0.30), (0.5 + sg * 0.31, 0.68), (0.5 + sg * 0.48, 0.68)])
        S(cv, dr, '#4a1a1a', bv=0.02, gl=0.2, sh=0.4, ol=0.55)
        cv.mul(lines([((0.5 + sg * (0.36 + 0.03 * k), 0.0), (0.5 + sg * (0.34 + 0.035 * k), 0.68)) for k in range(4)], 0.006) * dr, 0.3)
    desk = band(0.70, 1.05)
    S(cv, desk, vgrad('#4a2e1a', '#1a0e08', 0.70, 1.0), bv=0.006, gl=0.4, sh=0, ol=0.5)
    cv.add('#ffcf80', rect(-0.1, 0.70, 1.1, 0.708) * 0.3)
    lf = poly([(0.20, 0.76), (0.50, 0.745), (0.50, 0.95), (0.16, 0.97)])
    rf = poly([(0.50, 0.745), (0.82, 0.76), (0.86, 0.97), (0.50, 0.95)])
    S(cv, union(lf, rf), '#d8b878', bv=0.006, gl=0.3, sh=0.4, ol=0.55)
    for (x0, y0, x1, y1, a) in ((0.23, 0.77, 0.38, 0.87, -4), (0.31, 0.83, 0.47, 0.93, 5)):
        pm = rot(rect(x0, y0, x1, y1), a, (x0 + x1) / 2, (y0 + y1) / 2)
        S(cv, pm, '#f2f2ee', bv=0.003, gl=0.2, sh=0.35, ol=0.45)
        im = rot(rect(x0 + 0.008, y0 + 0.008, x1 - 0.008, y1 - 0.012), a, (x0 + x1) / 2, (y0 + y1) / 2)
        cv.over(vgrad('#6a7078', '#2a2e34', y0, y1), im)
        texture(cv, im, 0.6, 60)
    pg = poly([(0.54, 0.765), (0.80, 0.775), (0.83, 0.95), (0.54, 0.94)])
    D(cv, pg, '#fbfaf4', bv=0.003, gl=0.2)
    cv.over('#2a2a30', lines([((0.57, 0.79), (0.57, 0.92)), ((0.57, 0.92), (0.80, 0.925))], 0.003) * 0.8)
    cv.over('#c8281e', line([(0.58, 0.90), (0.63, 0.88), (0.67, 0.885), (0.71, 0.85), (0.75, 0.82), (0.79, 0.80)], 0.005))
    cv.over('#4a6a9a', rects([(0.60 + i * 0.035, 0.92 - 0.01 * (i + 1) - 0.004 * i * i, 0.62 + i * 0.035, 0.92) for i in range(5)]) * 0.6)
    light_cone(cv, 0.15, 0.58, 0.05, 0.62, 0.98, '#ffd890', 0.25, 0.03)
    S(cv, union(ell(0.12, 0.735, 0.06, 0.015), rect(0.115, 0.58, 0.125, 0.735)), '#c8a040', bv=0.006, gl=0.7, sh=0.4, ol=0.55)
    shade = spoly([(0.03, 0.60), (0.06, 0.53), (0.18, 0.53), (0.21, 0.60)], 2)
    S(cv, shade, '#1e6a3a', bv=0.015, gl=0.7, sh=0.35, ol=0.6)
    cv.over('#fff2c0', ellp(0.12, 0.602, 0.085, 0.01))
    return fin(cv)


@reg
def hz_df_warn_brink():
    """Nuclear brinkmanship - the warning: a grainy aerial photograph of a clearing with long trailers, marked with
    white arrows, lying on a desk beside a dial telephone."""
    cv = Canvas(8402)
    cv.fill(vgrad('#3a3836', '#141312', 0.0, 1.0))
    cv.mul(lines([((-0.1, y), (1.1, y + 0.02)) for y in np.arange(0.0, 1.0, 0.035)], 0.004), 0.15)
    P = Tf(0.42, 0.50, -7)
    border = poly([P(-0.36, -0.30), P(0.36, -0.30), P(0.36, 0.30), P(-0.36, 0.30)])
    cv.mul(blur(shift(border, 0.015, 0.02), 0.015), 0.5)
    S(cv, border, '#ecece8', bv=0.004, gl=0.1, sh=0, ol=0.5)
    img = poly([P(-0.33, -0.27), P(0.33, -0.27), P(0.33, 0.24), P(-0.33, 0.24)])
    n = noise(cv.rng, 30, 3)
    cv.over(np.clip(full3('#3c3c3c') * (0.55 + 0.9 * n[..., None]), 0, 1), img)
    clr = spoly([P(-0.2, -0.12), P(0.05, -0.18), P(0.24, -0.08), P(0.22, 0.12), P(-0.05, 0.16), P(-0.22, 0.06)], 4) * img
    cv.over('#a8a8a4', clr * 0.9)
    texture(cv, clr, 0.35, 120)
    road = lines([(P(-0.33, 0.20), P(-0.1, 0.08), P(0.05, 0.0)), (P(0.24, -0.02), P(0.33, -0.1))], 0.012) * img
    cv.over('#c8c8c4', road * 0.8)
    tr = Z()
    for k in range(4):
        u, v = -0.16 + k * 0.03, -0.08 + k * 0.05
        tr = union(tr, poly([P(u, v - 0.011), P(u + 0.22, v - 0.045), P(u + 0.25, v - 0.04), P(u + 0.22, v - 0.025), P(u + 0.002, v + 0.011)]))
    veh = rects([(P(0.10 + k * 0.035, 0.08)[0], P(0.10 + k * 0.035, 0.08)[1], P(0.125 + k * 0.035, 0.10)[0], P(0.125 + k * 0.035, 0.10)[1]) for k in range(3)])
    cv.mul(shift(union(tr, veh), 0.008, 0.006) * img, 0.55)
    cv.over('#ececea', tr * img * 0.95)
    cv.over('#2a2a2a', veh * img * 0.85)
    arw = Z()
    for (a0, a1) in (((-0.26, -0.22), (-0.13, -0.11)), ((0.28, 0.17), (0.17, 0.06)), ((-0.25, 0.19), (-0.10, 0.07))):
        q0, q1 = P(*a0), P(*a1)
        dx, dy = q1[0] - q0[0], q1[1] - q0[1]
        L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        head = poly([q1, (q1[0] - ux * 0.035 - uy * 0.02, q1[1] - uy * 0.035 + ux * 0.02), (q1[0] - ux * 0.035 + uy * 0.02, q1[1] - uy * 0.035 - ux * 0.02)])
        arw = union(arw, line([q0, (q1[0] - ux * 0.02, q1[1] - uy * 0.02)], 0.008), head)
    cv.over('#fafaf6', arw)
    texture(cv, img, 0.25, 200, 1)
    ph = '#141414'
    S(cv, spoly([(0.66, 0.92), (0.70, 0.66), (0.94, 0.66), (0.98, 0.92)], 3), ph, bv=0.02, gl=0.6, sh=0.5, ol=0.6)
    S(cv, union(line([(0.66, 0.62), (0.98, 0.62)], 0.05), ell(0.66, 0.635, 0.04, 0.03), ell(0.98, 0.635, 0.04, 0.03)), ph, bv=0.015, gl=0.7, sh=0.4, ol=0.6)
    S(cv, ring(0.82, 0.80, 0.075, 0.06, 0.03), '#e8e8e4', bv=0.008, gl=0.5, sh=0.2, ol=0.55)
    cv.over('#141414', ells([(0.82 + 0.075 * math.cos(math.radians(a)), 0.80 + 0.06 * math.sin(math.radians(a)), 0.009, 0.008) for a in range(200, 520, 32)]))
    D(cv, ell(0.82, 0.80, 0.022, 0.018), '#d8d8d4', bv=0.006, gl=0.6)
    S(cv, line(cr([(0.98, 0.66), (1.0, 0.75), (0.93, 0.98)], 5), 0.008), ph, bv=0.002, gl=0.4, sh=0.3)
    return fin(cv)


def warship(cv, x0, x1, base, col='#6a7078'):
    L = x1 - x0
    X_ = lambda u: x0 + u * L
    hull = poly([(X_(0.0), base - 0.035), (X_(0.03), base + 0.005), (X_(0.94), base + 0.005), (X_(1.0), base - 0.045), (X_(0.0), base - 0.045)])
    S(cv, hull, col, bv=0.006, gl=0.3, sh=0.3, ol=0.6)
    sup = union(rect(X_(0.34), base - 0.09, X_(0.62), base - 0.04), rect(X_(0.48), base - 0.13, X_(0.60), base - 0.085), rect(X_(0.22), base - 0.075, X_(0.30), base - 0.04),
                rect(X_(0.70), base - 0.07, X_(0.78), base - 0.04))
    S(cv, sup, lighten(col, 0.08), bv=0.004, gl=0.3, sh=0.2, ol=0.55)
    S(cv, union(line([(X_(0.55), base - 0.13), (X_(0.56), base - 0.22)], 0.006), line([(X_(0.52), base - 0.18), (X_(0.60), base - 0.185)], 0.004)), darken(col, 0.2), bv=0.001, sh=0.1, ol=0.4)
    S(cv, poly([(X_(0.40), base - 0.09), (X_(0.42), base - 0.125), (X_(0.46), base - 0.125), (X_(0.46), base - 0.09)]), darken(col, 0.1), bv=0.003, sh=0.2, ol=0.5)
    S(cv, union(rect(X_(0.80), base - 0.062, X_(0.86), base - 0.045), line([(X_(0.84), base - 0.056), (X_(0.93), base - 0.06)], 0.004)), darken(col, 0.15), bv=0.002, sh=0.2, ol=0.5)
    return hull


@reg
def hz_df_brink():
    """Nuclear brinkmanship - the trial: a destroyer and a surfacing submarine on a dark sea at dawn, a signal lamp between them."""
    cv = Canvas(8403)
    hz = 0.56
    cv.fill(vgrad('#262c34', '#6a6a6a', 0.0, hz))
    cv.add('#c8a888', np.clip(1 - np.abs(YN - hz + 0.03) / 0.06, 0, 1) * 0.35)
    n = noise(cv.rng, 4, 4)
    cv.over('#1e2228', np.clip((n - 0.45) * 2.5, 0, 1) * np.clip(1 - YN / 0.45, 0, 1) * 0.8)
    K.sea(cv, '#1c2a2a', hz, '#a8b0a8', 0.35)
    warship(cv, 0.04, 0.56, hz + 0.08, '#6a7078')
    sx = 0.78
    foam = Z()
    for (x, y, r) in ((0.62, hz + 0.105, 0.03), (0.70, hz + 0.11, 0.035), (0.86, hz + 0.105, 0.03), (0.95, hz + 0.1, 0.025)):
        foam = union(foam, ell(x, y, r * 1.8, r * 0.4))
    sub_h = ellp(0.78, hz + 0.10, 0.19, 0.022, -2)
    S(cv, sub_h, '#2e3238', bv=0.008, gl=0.4, sh=0.2, ol=0.6)
    sail = poly([(sx - 0.035, hz + 0.09), (sx - 0.028, hz + 0.02), (sx + 0.03, hz + 0.02), (sx + 0.045, hz + 0.09)])
    S(cv, sail, '#34383e', bv=0.006, gl=0.4, sh=0.3, ol=0.6)
    S(cv, line([(sx - 0.03, hz + 0.05), (sx - 0.07, hz + 0.05)], 0.008), '#34383e', bv=0.002, sh=0.2)
    cv.over('#e8ece8', blur(foam, 0.004) * 0.75)
    texture(cv, foam, 0.4, 80)
    cv.add('#ffffff', blur(line([(0.56, hz + 0.11), (0.98, hz + 0.115)], 0.006), 0.004) * 0.4)
    lx, ly = 0.04 + 0.52 * 0.5, hz + 0.08 - 0.115
    cv.add('#fffbe8', blur(line([(lx, ly), (sx - 0.03, hz + 0.03)], 0.004), 0.006) * 0.35)
    sunstar(cv, lx, ly, 0.006, '#ffffff', '#fff2c8', 4, 0.07, 0.0025, 6, 1.0, 45)
    return fin(cv)


@reg
def hz_df_warn_pandemic():
    """A pandemic - the warning: a busy departure hall seen from above, travellers streaming to the gates, one in a mask."""
    cv = Canvas(8404)
    cv.fill(vgrad('#c8ccd0', '#9aa0a6', 0.0, 1.0))
    tl = union(lines([((x, 0.0), (x * 1.3 - 0.15, 1.0)) for x in np.arange(-0.2, 1.2, 0.1)], 0.003), lines([((0, y), (1, y)) for y in (0.3, 0.42, 0.56, 0.72, 0.9)], 0.003))
    cv.mul(tl, 0.12)
    for (x0, col) in ((0.05, '#2a6ab0'), (0.38, '#e8a020'), (0.71, '#3a9a5a')):
        S(cv, rect(x0, 0.06, x0 + 0.24, 0.16), '#e8ecf0', bv=0.008, gl=0.4, sh=0.4, ol=0.55)
        cv.over(col, rect(x0 + 0.02, 0.08, x0 + 0.22, 0.12) * 0.9)
        S(cv, rect(x0 + 0.04, 0.18, x0 + 0.20, 0.23), '#5a6068', bv=0.006, gl=0.4, sh=0.4, ol=0.55)
    rng = np.random.default_rng(404)
    people = []
    for i in range(26):
        t = rng.random()
        people.append((0.36 + t * 0.40, 0.04 + rng.random() * 0.92))
    people.sort()
    cols = ['#3a4a6a', '#8a3a3a', '#4a6a4a', '#6a5a7a', '#c8902a', '#2a2a30', '#7a6a5a', '#2a7a9a']
    skins = [SK['pale'], SK['fair'], SK['olive'], SK['tan'], SK['brown'], SK['dark']]
    for (y, x) in people:
        s = 0.09 + (y - 0.36) * 0.28
        d = 1 if x < 0.5 else -1
        if rng.random() < 0.3:
            d = -d
        cv.mul(blur(ell(x + s * 0.25, y, s * 0.3, s * 0.05), 0.004), 0.4)
        if rng.random() < 0.65:
            S(cv, rrect(x - d * s * 0.3 - s * 0.09, y - s * 0.28, x - d * s * 0.3 + s * 0.09, y, s * 0.03), ['#2a2a30', '#8a2a2a', '#2a4a8a', '#c8a030'][int(rng.random() * 4)],
              bv=s * 0.04, gl=0.5, sh=0.2, ol=0.5)
        lp(cv, x, y, s, d, cloth=cols[int(rng.random() * len(cols))], skin=skins[int(rng.random() * 6)], legc='#2a2a34', legs='walk', expr='calm',
           hair=['short', 'bun', 'long', 'short'][int(rng.random() * 4)], hairc=['#2a1a10', '#5a3a1e', '#1a1410', '#8a6a4a', '#d8d4cc'][int(rng.random() * 5)])
    b = lp(cv, 0.70, 1.20, 0.75, -1, cloth='#5a6a7a', skin=SK['tan'], legc='#2a2a34', expr='worried', hair='short', hairc='#1a120c', coll=None)
    hx, hy = b['head']
    face_mask(cv, hx, hy, b['hr'], -1)
    S(cv, union(line([(0.82, 0.86), (0.86, 1.02)], 0.03)), '#2a2a30', bv=0.006, gl=0.4, sh=0.3, ol=0.55)
    return fin(cv)


@reg
def hz_df_pandemic():
    """A pandemic - the trial: an empty city square at noon, shuttered cafes, one tram passing, a field hospital tent."""
    cv = Canvas(8405)
    K.sky(cv, 'noon', horizon=0.5, clouds=0.15)
    S(cv, rect(-0.05, 0.12, 0.26, 0.62), '#d8c4a4', bv=0.008, gl=0.2, sh=0.3, ol=0.55)
    S(cv, rect(0.74, 0.10, 1.05, 0.62), '#c8b49a', bv=0.008, gl=0.2, sh=0.3, ol=0.55)
    S(cv, rect(0.22, 0.24, 0.78, 0.52), '#e0d2b8', bv=0.008, gl=0.2, sh=0.3, ol=0.55)
    wins = []
    for (x0, x1, y0, y1) in ((-0.03, 0.24, 0.16, 0.46), (0.76, 1.03, 0.14, 0.46), (0.24, 0.76, 0.27, 0.40)):
        for y in np.arange(y0, y1, 0.07):
            for x in np.arange(x0 + 0.02, x1 - 0.03, 0.06):
                wins.append((x, y, x + 0.03, y + 0.045))
    S(cv, rects(wins), '#5a7a6a', bv=0.002, gl=0.3, sh=0.2, ol=0.5)
    cv.mul(lines([((w[0], w[1] + 0.012 * k), (w[2], w[1] + 0.012 * k)) for w in wins for k in (1, 2, 3)], 0.002), 0.25)
    for (x0, x1) in ((-0.03, 0.24), (0.76, 1.03)):
        sh_ = rect(x0 + 0.02, 0.50, x1 - 0.02, 0.62)
        S(cv, sh_, '#9aa0a6', bv=0.004, gl=0.4, sh=0.2, ol=0.55)
        cv.mul(lines([((x0, y), (x1, y)) for y in np.arange(0.505, 0.62, 0.012)], 0.002) * sh_, 0.35)
        for x in np.arange(x0 + 0.05, x1 - 0.03, 0.09):
            S(cv, poly([(x - 0.008, 0.66), (x, 0.56), (x + 0.008, 0.66)]), '#b8302a', bv=0.002, sh=0.25, ol=0.5)
            S(cv, line([(x, 0.66), (x, 0.70)], 0.004), '#3a3a3a', bv=0.001, sh=0.2)
    cv.over(vgrad('#d0cac0', '#a8a298', 0.52, 1.0), band(0.62, 1.05))
    cv.mul(union(lines([((0.5, 0.62), (x, 1.05)) for x in np.arange(-1.0, 2.0, 0.18)], 0.003), lines([((-0.1, y), (1.1, y)) for y in (0.66, 0.72, 0.80, 0.90)], 0.003)), 0.15)
    tx0, tx1, tb = 0.56, 0.84, 0.60
    S(cv, poly([(0.58, 0.52), (0.62, 0.48), (0.80, 0.48), (0.84, 0.52), (0.84, 0.60), (0.58, 0.60)]), '#f6f6f2', bv=0.008, gl=0.3, sh=0.35, ol=0.55)
    D(cv, rect(0.68, 0.52, 0.74, 0.60), '#d8dcd8', bv=0.003)
    D(cv, rect(0.645, 0.50, 0.675, 0.53), '#2a9a4a', bv=0.003, gl=0.4)
    cv.over('#ffffff', union(rect(0.656, 0.505, 0.664, 0.525), rect(0.649, 0.511, 0.671, 0.519)))
    trm = rrect(0.14, 0.53, 0.52, 0.66, 0.02)
    cv.over('#5a5a5a', line([(-0.1, 0.675), (1.1, 0.675)], 0.004))
    S(cv, trm, '#e8dcc0', bv=0.012, gl=0.4, sh=0.4, ol=0.6)
    cv.over('#c83a2a', rect(0.14, 0.62, 0.52, 0.645) * trm)
    D(cv, rects([(0.16 + i * 0.07, 0.555, 0.21 + i * 0.07, 0.60) for i in range(5)]), '#4a6a8a', bv=0.003, gl=0.6)
    S(cv, union(line([(0.30, 0.53), (0.34, 0.47), (0.38, 0.53)], 0.004), line([(0.30, 0.47), (0.40, 0.47)], 0.004)), '#3a3a3a', bv=0.001, sh=0.1)
    cv.mul(blur(rect(0.14, 0.665, 0.52, 0.69), 0.006), 0.4)
    return fin(cv)


@reg
def hz_df_warn_storm():
    """The geomagnetic superstorm - the warning: a solar telescope dome open at noon, the Sun projected on a white
    screen with a dark cluster of sunspots."""
    cv = Canvas(8406)
    cv.fill(vgrad('#2a3040', '#141820', 0.0, 1.0))
    cv.mul(union(*[arc(0.5, 1.1, 0.4 + 0.15 * k, 1.0, 200, 340, 0.006) for k in range(5)]), 0.35)
    slit = rect(0.40, -0.05, 0.60, 0.40)
    cv.over(vgrad('#3a7ad0', '#bfe0f6', -0.05, 0.40), slit)
    cv.glow(slit, '#ffffff', 0.04, 0.5)
    S(cv, union(rect(0.38, -0.05, 0.40, 0.42), rect(0.60, -0.05, 0.62, 0.42)), '#5a6070', bv=0.004, gl=0.4, sh=0.3, ol=0.55)
    light_cone(cv, 0.5, 0.0, 0.22, 0.42, 0.62, '#fff8e0', 0.25, 0.03)
    tube = rot(rrect(0.16, 0.36, 0.56, 0.44, 0.03), -38, 0.36, 0.40)
    S(cv, union(rect(0.30, 0.48, 0.38, 0.86), ell(0.34, 0.86, 0.1, 0.02)), '#4a5060', bv=0.01, gl=0.4, sh=0.4, ol=0.6)
    S(cv, tube, '#e8ecf0', bv=0.02, gl=0.6, sh=0.4, ol=0.6)
    D(cv, rot(rect(0.16, 0.36, 0.20, 0.44), -38, 0.36, 0.40), '#3a4050', bv=0.004, gl=0.4)
    sc = poly([(0.50, 0.46), (0.94, 0.42), (0.92, 0.88), (0.52, 0.86)])
    cv.mul(blur(shift(sc, 0.02, 0.02), 0.02), 0.5)
    S(cv, sc, '#f4f4f0', bv=0.006, gl=0.2, sh=0, ol=0.55)
    S(cv, union(line([(0.72, 0.87), (0.72, 0.98)], 0.012), line([(0.62, 0.98), (0.82, 0.98)], 0.012)), '#3a3e46', bv=0.003, sh=0.3)
    sx, sy, sr = 0.72, 0.64, 0.15
    sun = ell(sx, sy, sr)
    cv.over(rgrad(sx, sy, sr, '#fff0a0', '#e88a1c', 1.4), sun)
    spots = [(sx + 0.03, sy - 0.02, 0.026), (sx + 0.065, sy + 0.005, 0.018), (sx + 0.01, sy + 0.02, 0.014), (sx + 0.05, sy - 0.05, 0.012), (sx - 0.06, sy + 0.06, 0.01)]
    for (x, y, r) in spots:
        cv.over('#8a4a14', ell(x, y, r * 1.6, r * 1.4) * 0.8)
        cv.over('#2a1406', ell(x, y, r, r * 0.9))
    return fin(cv)


@reg
def hz_df_storm():
    """The geomagnetic superstorm - the trial: a city with every light out under a vivid aurora, a burnt-out substation smoking."""
    cv = Canvas(8407)
    cv.fill(vgrad('#020410', '#0a1428', 0.0, 0.7))
    starfield(cv, 80, 0.6, big=0)
    aurora(cv, (0.18, 0.42, 0.66, 0.88), 0.04, 0.55, a=0.65, wid=0.1, red=0.55)
    rng = np.random.default_rng(407)
    city_silhouette(cv, 0.62, -0.05, 1.05, rng, '#05070c', 0.05, 0.24)
    cv.add('#3aff8a', vmask(0.3, 0.62) * (1 - vmask(0.62, 0.64)) * 0.04)
    cv.over(vgrad('#14161c', '#06070a', 0.62, 1.0), band(0.62, 1.05))
    steel = '#5a606a'
    frames = union(lines([((x, 0.95), (x, 0.58)) for x in (0.08, 0.30, 0.52)], 0.012), lines([((0.06, 0.60), (0.54, 0.60)), ((0.06, 0.70), (0.54, 0.70))], 0.01),
                   lines([((0.08, 0.70), (0.30, 0.60)), ((0.30, 0.70), (0.52, 0.60))], 0.006))
    S(cv, frames, steel, bv=0.003, gl=0.4, sh=0.3, ol=0.55)
    for (x, y) in ((0.14, 0.60), (0.24, 0.60), (0.36, 0.60), (0.46, 0.60)):
        S(cv, rect(x - 0.008, y - 0.05, x + 0.008, y), '#8a9aaa', bv=0.003, gl=0.5, sh=0.2, ol=0.5)
    for (x0, burnt) in ((0.58, False), (0.76, True)):
        tm = rect(x0, 0.76, x0 + 0.15, 0.92)
        fins = rects([(x0 + 0.01 + i * 0.022, 0.78, x0 + 0.018 + i * 0.022, 0.9) for i in range(6)])
        col = '#6a707a' if not burnt else '#2a2624'
        S(cv, tm, col, bv=0.008, gl=0.4, sh=0.4, ol=0.6)
        cv.mul(fins * tm, 0.4)
        for k in range(3):
            S(cv, rect(x0 + 0.03 + k * 0.045, 0.70, x0 + 0.045 + k * 0.045, 0.76), '#8a8070' if burnt else '#9aaab8', bv=0.003, gl=0.5, sh=0.2, ol=0.5)
        if burnt:
            n = noise(cv.rng, 40, 2)
            cv.add('#ff6a1a', tm * np.clip((n - 0.55) * 4, 0, 1) * 0.8)
            cv.glow(tm * np.clip((n - 0.55) * 4, 0, 1), '#ff7a2a', 0.03, 0.8)
            sm = Z()
            for k in range(8):
                sm = union(sm, ell(x0 + 0.08 + 0.02 * math.sin(k) - k * 0.012, 0.70 - k * 0.06, 0.035 + k * 0.012, 0.03 + k * 0.01, soft=3.0))
            cv.over('#4a4a50', sm * 0.75)
            cv.add('#ff8a3a', sm * vmask(0.2, 0.75) * 0.15)
    cv.add('#ff7a2a', rmask(0.84, 0.85, 0.35) * 0.18)
    return fin(cv)


@reg
def hz_df_warn_algorithm():
    """The rogue algorithm - the warning: server racks in a cold blue data centre, status lights blinking, an empty chair
    before a wall of screens."""
    cv = Canvas(8408)
    cv.fill(vgrad('#0a1630', '#04080e', 0.0, 1.0))
    vx, vy = 0.40, 0.44
    rng = np.random.default_rng(408)
    cv.over('#0c1424', rect(vx - 0.06, vy - 0.12, vx + 0.06, vy + 0.1))
    for sg in (-1, 1):
        for k in range(9):
            z0, z1 = 0.75 + k * 0.42, 1.13 + k * 0.42
            xa, xb = vx + sg * 0.30 / z0, vx + sg * 0.30 / z1
            yt0, yt1 = vy - 0.42 / z0, vy - 0.42 / z1
            yb0, yb1 = vy + 0.36 / z0, vy + 0.36 / z1
            face = poly([(xa, yt0), (xb, yt1), (xb, yb1), (xa, yb0)])
            S(cv, face, '#1a2230' if k % 2 else '#202a3a', bv=0.003, gl=0.3, sh=0, ol=0.55)
            leds = []
            for j in range(9):
                t = (j + 0.5) / 9.0
                for i in range(3):
                    u = (i + 0.5) / 3.0
                    x = xa + (xb - xa) * u
                    yt = yt0 + (yt1 - yt0) * u
                    yb = yb0 + (yb1 - yb0) * u
                    y = yt + (yb - yt) * t
                    if rng.random() < 0.7:
                        r = 0.004 / (z0 * 0.7)
                        leds.append((x, y, r, r))
            lm = ells(leds, soft=0.8)
            cv.add('#3aff8a' if k % 3 else '#3ac8ff', lm)
            cv.glow(lm, '#3ae8c8', 0.006, 0.5)
    cv.over('#0a0e16', band(0.84, 1.05) * hmask(0.5, 0.3))
    for (x0, y0, x1, y1) in ((0.58, 0.18, 0.78, 0.34), (0.80, 0.18, 1.0, 0.34), (0.58, 0.36, 0.78, 0.52), (0.80, 0.36, 1.0, 0.52)):
        g = screen(cv, x0, y0, x1, y1, '#04121e', '#1a1e26', 0.01, '#3a8aff')
        pts = [(x0 + 0.02 + t * (x1 - x0 - 0.04), y1 - 0.03 - (y1 - y0 - 0.06) * (0.5 + 0.35 * math.sin(t * 9 + x0 * 20) * t)) for t in np.linspace(0, 1, 20)]
        cv.add('#5ad8ff', line(pts, 0.003) * g)
    S(cv, rect(0.54, 0.62, 1.05, 0.66), '#2a2e38', bv=0.006, gl=0.4, sh=0.4, ol=0.55)
    S(cv, union(rect(0.70, 0.66, 0.72, 0.84), line([(0.62, 0.86), (0.80, 0.86)], 0.012), line([(0.71, 0.84), (0.71, 0.86)], 0.01)), '#2a2e34', bv=0.003, gl=0.4, sh=0.3)
    S(cv, rrect(0.64, 0.60, 0.78, 0.64, 0.01), '#3a2a2a', bv=0.006, gl=0.3, sh=0.3, ol=0.55)
    S(cv, rrect(0.75, 0.40, 0.80, 0.62, 0.015), '#3a2a2a', bv=0.008, gl=0.3, sh=0.35, ol=0.55)
    cv.add('#3a6aff', rmask(0.78, 0.35, 0.4) * 0.12)
    return fin(cv)


@reg
def hz_df_algorithm():
    """The rogue algorithm - the trial: a wall of trading screens all showing the same red plunge, traders frozen, hands on heads."""
    cv = Canvas(8409)
    cv.fill(vgrad('#14161c', '#06070a', 0.0, 1.0))
    for r in range(3):
        for c in range(4):
            x0, y0 = 0.05 + c * 0.23, 0.06 + r * 0.18
            g = screen(cv, x0, y0, x0 + 0.21, y0 + 0.16, '#0a0a0e', '#22242a', 0.008, None)
            pts = [(x0 + 0.02, y0 + 0.05), (x0 + 0.06, y0 + 0.045), (x0 + 0.09, y0 + 0.055), (x0 + 0.12, y0 + 0.04), (x0 + 0.13, y0 + 0.042), (x0 + 0.135, y0 + 0.14), (x0 + 0.19, y0 + 0.145)]
            lm = line(pts, 0.006) * g
            cv.glow(lm, '#ff2a1a', 0.012, 0.8)
            cv.over('#ff5a40', lm)
            cv.add('#ffffff', rects([(x0 + 0.02, y0 + 0.02, x0 + 0.08, y0 + 0.028)]) * g * 0.5)
    cv.add('#ff3a2a', vmask(0.0, 0.62) * (1 - vmask(0.62, 0.9)) * 0.1)
    cv.over(vgrad('#1a1c22', '#0a0b0e', 0.62, 1.0), band(0.62, 1.05))
    S(cv, rect(-0.05, 0.62, 1.05, 0.66), '#2a2c34', bv=0.004, gl=0.4, sh=0.3, ol=0.55)
    for (x, base, s, cl, hc, hoh) in ((0.18, 1.02, 0.52, '#e8e8ec', '#2a1a10', True), (0.50, 0.98, 0.46, '#3a4a6a', '#8a5a2a', False),
                                      (0.80, 1.03, 0.55, '#f2f2f4', '#1a1410', True)):
        b = back_person(cv, x, base, s, cloth=cl, hairc=hc, skin=SK['fair'] if x < 0.5 else SK['tan'], legc='#1e1e24', hands_on_head=hoh, up=0.2)
        cv.add('#ff4a3a', np.clip(b['all'] - shift(b['all'], 0, 0.006), 0, 1) * 0.6)
    return fin(cv)


@reg
def hz_df_warn_kessler():
    """The collision cascade - the warning: a radar screen, the Earth ringed with thousands of dots, two circled in red and converging."""
    cv = Canvas(8410)
    cv.fill(vgrad('#2a2c30', '#141518', 0.0, 1.0))
    g = screen(cv, 0.06, 0.06, 0.94, 0.80, '#041208', '#3a3c42', 0.04, None)
    cv.add('#1a6a2a', rmask(0.5, 0.43, 0.5) * g * 0.5)
    cx, cy = 0.5, 0.43
    cv.add('#6aff8a', ring(cx, cy, 0.11, 0.11, 0.006) * 0.9)
    cv.add('#3ac85a', ell(cx, cy, 0.105) * 0.12)
    rng = np.random.default_rng(410)
    dots = []
    for i in range(700):
        a = rng.random() * 2 * math.pi
        rr = 0.14 + (rng.random() ** 2) * 0.24
        e = 0.85 + 0.15 * rng.random()
        dots.append((cx + rr * math.cos(a), cy + rr * math.sin(a) * e, 0.0028, 0.0028))
    dm = ells(dots, soft=0.7) * g
    cv.add('#c8ffd0', dm * 0.9)
    for k in range(3):
        cv.add('#3aa04a', ring(cx, cy, 0.17 + k * 0.08, 0.15 + k * 0.07, 0.003) * g * 0.35)
    cv.mul(lines([((0.06, y), (0.94, y)) for y in np.arange(0.07, 0.8, 0.012)], 0.003) * g, 0.2)
    p1, p2 = (0.70, 0.30), (0.75, 0.37)
    for p, q in ((p1, (0.64, 0.24)), (p2, (0.80, 0.45))):
        cv.add('#ffffff', ell(p[0], p[1], 0.006))
        cv.over('#ff3a2a', ring(p[0], p[1], 0.03, 0.03, 0.006))
        segs = [((q[0] + (p[0] - q[0]) * t, q[1] + (p[1] - q[1]) * t), (q[0] + (p[0] - q[0]) * (t + 0.08), q[1] + (p[1] - q[1]) * (t + 0.08))) for t in np.arange(0, 0.9, 0.16)]
        cv.over('#ff6a5a', lines(segs, 0.004) * 0.9)
    cv.over('#ff6a5a', lines([((0.70 + 0.05 * t, 0.30 + 0.07 * t), (0.70 + 0.05 * (t + 0.1), 0.30 + 0.07 * (t + 0.1))) for t in np.arange(0.2, 0.9, 0.25)], 0.004) * 0.8)
    cv.add('#ffffff', blur(poly([(0.1, 0.1), (0.4, 0.1), (0.15, 0.4)]), 0.04) * g * 0.08)
    for x in (0.2, 0.35, 0.65, 0.8):
        S(cv, ell(x, 0.88, 0.035), '#4a4c52', bv=0.012, gl=0.5, sh=0.4, ol=0.6)
        D(cv, line([(x, 0.88), (x + 0.02, 0.86)], 0.008), '#c8c8c8', bv=0.002)
    cv.glow(ell(0.5, 0.88, 0.012), '#ff3a2a', 0.02, 0.8)
    D(cv, ell(0.5, 0.88, 0.012), '#ff5a40', bv=0.004, gl=0.8)
    return fin(cv)


@reg
def hz_df_kessler():
    """The collision cascade - the trial: a satellite breaking apart above the blue curve of the Earth, a spray of fragments."""
    cv = Canvas(8411)
    K.space(cv, '#02040c', nstars=0)
    starfield(cv, 120, 0.7, big=2)
    R = 1.2
    globe(cv, 0.35, 0.86 + R, R, '#2f6fc8', land='#4f9a4a', light=(-0.3, -0.9))
    sx, sy = 0.36, 0.40
    cv.glow(ell(sx + 0.03, sy, 0.03), '#ffffff', 0.06, 1.0)
    S(cv, rot(rect(sx - 0.06, sy - 0.04, sx + 0.02, sy + 0.04), 20, sx, sy), '#d0a040', bv=0.012, gl=0.7, sh=0.3, ol=0.6)
    S(cv, rot(rect(sx - 0.22, sy - 0.025, sx - 0.08, sy + 0.025), 28, sx, sy), '#2a3a6a', bv=0.006, gl=0.6, sh=0.2, ol=0.55)
    cv.mul(rot(lines([((sx - 0.22 + k * 0.035, sy - 0.025), (sx - 0.22 + k * 0.035, sy + 0.025)) for k in range(5)], 0.003), 28, sx, sy), 0.4)
    S(cv, rot(rect(sx + 0.10, sy - 0.02, sx + 0.20, sy + 0.02), -35, sx + 0.15, sy), '#2a3a6a', bv=0.006, gl=0.6, sh=0.2, ol=0.55)
    rng = np.random.default_rng(411)
    shards, streaks = [], []
    for i in range(110):
        a = math.radians(-35 + rng.random() * 50)
        d = 0.05 + rng.random() ** 0.8 * 0.6
        x, y = sx + 0.04 + d * math.cos(a), sy + d * math.sin(a) * 0.6
        r = 0.003 + 0.007 * rng.random() ** 2
        shards.append([(x - r, y), (x, y - r * 0.6), (x + r * 1.2, y + r * 0.2), (x + r * 0.2, y + r)])
        if rng.random() < 0.35:
            streaks.append(((x, y), (x - 0.04 * math.cos(a), y - 0.04 * math.sin(a) * 0.6)))
    cv.add('#c8d4f0', lines(streaks, 0.002) * 0.4)
    sm = polys(shards, soft=0.6)
    cv.over('#d8dce4', sm)
    cv.add('#ffffff', sm * np.clip(noise(cv.rng, 80, 1) * 2 - 0.8, 0, 1))
    cv.glow(sm, '#e8f0ff', 0.006, 0.4)
    return fin(cv)


@reg
def hz_df_warn_pathogen():
    """The engineered pathogen scare - the warning: a quiet laboratory corridor behind glass, sealed cabinets, a warning
    placard on the door, city lights reflected in the glass."""
    cv = Canvas(8412)
    cv.fill(vgrad('#e8e4d8', '#b8b2a4', 0.0, 1.0))
    vx, vy = 0.62, 0.46
    floor = poly([(-0.1, 1.05), (1.1, 1.05), (vx + 0.05, vy + 0.08), (vx - 0.05, vy + 0.08)])
    cv.over(vgrad('#c8c4b8', '#8a8478', vy, 1.0), floor)
    ceil = poly([(-0.1, -0.05), (1.1, -0.05), (vx + 0.05, vy - 0.08), (vx - 0.05, vy - 0.08)])
    cv.over(vgrad('#d8d2c4', '#f0ecdf', -0.05, vy), ceil)
    for t in (0.15, 0.35, 0.55, 0.72):
        x0, x1 = 0.5 + (vx - 0.5) * t - 0.08 * (1 - t), 0.5 + (vx - 0.5) * t + 0.08 * (1 - t)
        y = vy - 0.08 - (vy - 0.08 + 0.05) * (1 - t) * 0.95
        cv.glow(rect(x0, y, x1, y + 0.01 * (1 - t) + 0.003), '#ffc860', 0.02, 0.6)
    for k in range(4):
        t0, t1 = 0.12 + k * 0.2, 0.26 + k * 0.2
        xa, xb = vx - 0.05 - (vx + 0.1) * (1 - t0), vx - 0.05 - (vx + 0.1) * (1 - t1)
        ya0, yb0 = vy - 0.02 + 0.3 * (1 - t0), vy - 0.02 + 0.3 * (1 - t1)
        h0, h1 = 0.36 * (1 - t0) + 0.02, 0.36 * (1 - t1) + 0.02
        cab = poly([(xa, ya0 - h0), (xb, yb0 - h1), (xb, yb0), (xa, ya0)])
        S(cv, cab, '#c8ccd2', bv=0.004, gl=0.5, sh=0.2, ol=0.55)
        gl_ = poly([(xa + (xb - xa) * 0.1, ya0 - h0 * 0.85), (xb - (xb - xa) * 0.1, yb0 - h1 * 0.85), (xb - (xb - xa) * 0.1, yb0 - h1 * 0.4), (xa + (xb - xa) * 0.1, ya0 - h0 * 0.4)])
        cv.over('#3a4a52', gl_ * 0.8)
        cv.add('#ffd080', gl_ * 0.15)
    door = poly([(0.74, 0.20), (0.86, 0.14), (0.86, 0.76), (0.74, 0.66)])
    S(cv, door, '#a8acb4', bv=0.006, gl=0.4, sh=0.3, ol=0.55)
    pl = poly([(0.775, 0.30), (0.83, 0.27), (0.83, 0.37), (0.775, 0.39)])
    D(cv, pl, '#f2c020', bv=0.004, gl=0.5)
    tri = poly([(0.80, 0.295), (0.82, 0.345), (0.785, 0.355)])
    cv.over('#1a1a1a', sub(tri, poly([(0.80, 0.31), (0.812, 0.337), (0.792, 0.343)])))
    cv.mul(vmask(0.0, 1.0) * 0.0 + rmask(0.62, 0.46, 1.2) * 0.0 + (1 - rmask(0.62, 0.46, 0.9)), 0.35)
    cv.add('#ffa030', rmask(0.62, 0.42, 0.55) * 0.35)
    rng = np.random.default_rng(412)
    sky_m = Z()
    for i in range(12):
        x0 = i * 0.09 - 0.02
        h = 0.12 + rng.random() * 0.25
        sky_m = union(sky_m, rect(x0, 1.0 - h, x0 + 0.08, 1.05))
    cv.mul(sky_m, 0.25)
    refl = ells([(rng.random(), 0.62 + rng.random() * 0.36, r, r) for r in (0.004 + 0.007 * rng.random(70))], soft=1.4) * sky_m
    cv.add('#ffd890', refl * 0.7)
    cv.add('#8ab4ff', blur(lines([((x, 0.45), (x, 0.98)) for x in rng.random(10)], 0.006), 0.008) * 0.25)
    cv.add('#ffffff', blur(poly([(0.0, 0.0), (0.25, 0.0), (0.08, 1.0), (-0.1, 1.0)]), 0.03) * 0.12)
    S(cv, union(rect(0.33, -0.05, 0.345, 1.05), rect(-0.05, 0.94, 1.05, 0.96)), '#6a7078', bv=0.004, gl=0.6, sh=0.3, ol=0.5)
    return fin(cv)


@reg
def hz_df_pathogen():
    """The engineered pathogen scare - the trial: a crowd in a street at dusk looking up at a giant screen showing a
    microscope image, some masked, most simply worried."""
    cv = Canvas(8413)
    cv.fill(vgrad('#1a2a5a', '#c87a6a', 0.0, 0.7))
    rng = np.random.default_rng(413)
    wins = []
    city_silhouette(cv, 0.70, -0.05, 1.05, rng, '#1a1e2a', 0.2, 0.55, 12, wins, wcol='#ffd080', wp=0.25)
    cv.add('#ffd080', rects(wins, soft=0.4) * 0.6)
    g = screen(cv, 0.42, 0.10, 0.94, 0.44, '#1a1030', '#14161c', 0.01, '#a080ff')
    cv.add('#6a4a9a', rmask(0.68, 0.27, 0.3) * g * 0.6)
    for (x, y, r) in ((0.62, 0.25, 0.06), (0.76, 0.30, 0.045), (0.55, 0.36, 0.03), (0.84, 0.18, 0.03)):
        m = ell(x, y, r)
        S(cv, m * g, '#c8a8e8', bv=r * 0.4, gl=0.5, sh=0.2, ol=0.5)
        cv.add('#ffffff', ring(x, y, r * 1.12, r * 1.12, 0.004) * g * 0.6)
        cv.mul(ells([(x + r * 0.5 * math.cos(a), y + r * 0.5 * math.sin(a), r * 0.12, r * 0.12) for a in np.linspace(0, 6, 6)]) * m, 0.3)
    cv.glow(g, '#a080ff', 0.06, 0.25)
    cv.over(vgrad('#2a2a34', '#14141a', 0.7, 1.0), band(0.70, 1.05))
    people = [(0.05, 1.04, 0.42, 'b', '#4a3a3a'), (0.30, 1.0, 0.36, 'b', '#3a4a6a'), (0.20, 0.86, 0.26, 'b', '#5a5a3a'), (0.43, 0.88, 0.28, 'f', '#7a3a3a'),
              (0.62, 0.95, 0.34, 'm', '#2a5a5a'), (0.78, 0.86, 0.26, 'b', '#4a4a5a'), (0.93, 1.02, 0.42, 'f', '#6a5a3a')]
    people.sort(key=lambda p: p[1])
    for (x, base, s, kind, cl) in people:
        if kind == 'b':
            b = back_person(cv, x, base, s, cloth=cl, hairc=['#1a120c', '#5a3a1e', '#2a1a10'][int(x * 10) % 3], skin=SK['tan'], up=0.6)
        else:
            b = lp(cv, x, base, s, 1 if x < 0.6 else -1, cloth=cl, skin=SK['olive'] if kind == 'f' else SK['fair'], legc='#22222a', expr='worried', hair='short', hairc='#1a120c', look=(0.3, -0.8))
            if kind == 'm':
                face_mask(cv, b['head'][0], b['head'][1], b['hr'], 1 if x < 0.6 else -1)
        cv.add('#a080ff', np.clip(b['all'] - shift(b['all'], 0, 0.006), 0, 1) * 0.5)
    return fin(cv)


def research_ship(cv, x0, x1, base, hull='#e86a1a'):
    L = x1 - x0
    X_ = lambda u: x0 + u * L
    S(cv, poly([(X_(0.0), base - 0.05), (X_(0.04), base + 0.01), (X_(0.92), base + 0.01), (X_(1.0), base - 0.07), (X_(0.0), base - 0.07)]), hull, bv=0.008, gl=0.4, sh=0.3, ol=0.6)
    cv.over('#f2f2ee', rect(X_(0.0), base - 0.075, X_(1.0), base - 0.065) * 0.9)
    S(cv, union(rect(X_(0.55), base - 0.16, X_(0.86), base - 0.07), rect(X_(0.62), base - 0.21, X_(0.82), base - 0.155)), '#f2f2ee', bv=0.006, gl=0.4, sh=0.2, ol=0.55)
    D(cv, rects([(X_(0.64 + i * 0.05), base - 0.195, X_(0.67 + i * 0.05), base - 0.175) for i in range(3)]), '#2a3a4a', bv=0.002, gl=0.6)
    S(cv, union(line([(X_(0.72), base - 0.21), (X_(0.72), base - 0.30)], 0.006), line([(X_(0.68), base - 0.27), (X_(0.76), base - 0.27)], 0.004)), '#d8d8d4', bv=0.002, sh=0.1)
    af = union(line([(X_(0.04), base - 0.07), (X_(-0.04), base - 0.24)], 0.012), line([(X_(0.14), base - 0.07), (X_(0.06), base - 0.24)], 0.012), line([(X_(-0.05), base - 0.24), (X_(0.07), base - 0.24)], 0.012))
    S(cv, af, '#f2c020', bv=0.003, gl=0.5, sh=0.3, ol=0.55)
    return (X_(0.01), base - 0.24)


@reg
def hz_df_warn_tipping():
    """The tipping point - the warning: a research ship in a grey northern sea lowering a string of instruments, an iceberg beyond."""
    cv = Canvas(8414)
    hz = 0.50
    cv.fill(vgrad('#8a929c', '#c8ccd0', 0.0, hz))
    n = noise(cv.rng, 4, 3)
    cv.over('#6a727c', np.clip((n - 0.5) * 2, 0, 1) * np.clip(1 - YN / 0.45, 0, 1) * 0.5)
    S(cv, poly([(0.70, hz + 0.005), (0.74, hz - 0.04), (0.80, hz - 0.055), (0.86, hz - 0.03), (0.92, hz - 0.035), (0.96, hz + 0.005)]), '#f4f8fa', bv=0.006, gl=0.4, sh=0.2, ol=0.5)
    cv.flat(poly([(0.80, hz - 0.055), (0.86, hz - 0.03), (0.92, hz - 0.035), (0.96, hz + 0.005), (0.82, hz + 0.005)]), '#b8d0dc', 0.6)
    K.sea(cv, '#3a5058', hz, '#d8e0e4', 0.35)
    ax, ay = research_ship(cv, 0.12, 0.66, 0.66)
    cab = line([(ax, ay), (ax - 0.02, 0.70), (ax - 0.025, 0.98)], 0.003)
    cv.over('#1a1a1a', cab * 0.8)
    for y in (0.72, 0.80, 0.88, 0.96):
        S(cv, rrect(ax - 0.03, y - 0.012, ax - 0.016, y + 0.012, 0.005), '#f2c020', bv=0.003, gl=0.6, sh=0.2, ol=0.5)
    cv.over('#3a5058', band(0.70, 1.05) * 0.35)
    cv.add('#ffffff', blur(line([(0.12, 0.665), (0.66, 0.67)], 0.008), 0.004) * 0.3)
    return fin(cv)


def harvester(cv, x, base, s, col='#3a8a3a', frost=0.0):
    T = lambda u, v: (x + u * s, base + v * s)
    S(cv, poly([T(-0.5, -0.1), T(-0.45, -0.45), T(0.25, -0.45), T(0.35, -0.25), T(0.42, -0.1)]), col, bv=0.02 * s, gl=0.4, sh=0.35, ol=0.6)
    S(cv, rect(*T(-0.1, -0.72), *T(0.18, -0.45)), lighten(col, 0.1), bv=0.015 * s, gl=0.4, sh=0.2, ol=0.55)
    D(cv, rect(*T(-0.06, -0.68), *T(0.14, -0.5)), '#9ac8e0', bv=0.004, gl=0.7)
    S(cv, rect(*T(0.35, -0.22), *T(0.75, -0.08)), '#c8a030', bv=0.01 * s, gl=0.4, sh=0.3, ol=0.55)
    cv.mul(lines([(T(0.38 + i * 0.07, -0.21), T(0.38 + i * 0.07, -0.09)) for i in range(6)], 0.008 * s) * rect(*T(0.35, -0.22), *T(0.75, -0.08)), 0.35)
    for (u, r) in ((-0.3, 0.17), (0.2, 0.12)):
        S(cv, ell(*T(u, -0.1), r * s), '#2a2a2e', bv=0.03 * s, gl=0.3, sh=0.3, ol=0.6)
        D(cv, ell(*T(u, -0.1), r * s * 0.45), '#8a8a90', bv=0.01 * s, gl=0.5)
    S(cv, line([T(-0.42, -0.4), T(-0.7, -0.6), T(-0.72, -0.5)], 0.06 * s), col, bv=0.01 * s, gl=0.4, sh=0.3)


@reg
def hz_df_tipping():
    """The tipping point - the trial: frozen fields under a low winter sun where it should be green, farmers beside a
    stalled harvester, a long queue at a grain depot."""
    cv = Canvas(8415)
    hz = 0.48
    K.sky(cv, 'arctic', horizon=hz, sun=(0.22, 0.42, 0.04, '#fff2d8'), clouds=0.3)
    for x in (0.70, 0.76, 0.82):
        S(cv, union(rect(x - 0.025, hz - 0.12, x + 0.025, hz + 0.01), ell(x, hz - 0.12, 0.025, 0.012)), '#b8bcc2', bv=0.008, gl=0.5, sh=0.3, ol=0.55)
    S(cv, rect(0.62, hz - 0.05, 0.69, hz + 0.01), '#9a8070', bv=0.004, gl=0.3, sh=0.3, ol=0.5)
    q = ells([(0.60 - i * 0.022, hz + 0.004 + i * 0.0025, 0.006, 0.014) for i in range(16)], soft=0.6)
    cv.over('#2a2a34', q)
    cv.over('#e8a8a0', ells([(0.60 - i * 0.022, hz - 0.012 + i * 0.0025, 0.005, 0.005) for i in range(16)], soft=0.6) * 0.8)
    land = band(hz, 1.05)
    cv.over(vgrad('#dfe6ea', '#b8c4cc', hz, 1.0), land)
    rows = lines([((0.5 + (x - 0.5) * 0.05, hz), (x, 1.05)) for x in np.arange(-1.5, 2.5, 0.14)], 0.01)
    cv.over('#7a9a6a', rows * land * vmask(hz, 1.0) * 0.55)
    texture(cv, land, 0.18, 60)
    cv.add('#ffffff', land * np.clip((noise(cv.rng, 90, 1) - 0.6) * 3, 0, 1) * 0.4)
    harvester(cv, 0.52, 0.80, 0.42, '#3a8a3a')
    for (x, s, d, cl, hat) in ((0.24, 0.30, 1, '#6a4a2a', 'flatcap'), (0.34, 0.27, -1, '#3a5a7a', 'beret')):
        b = lp(cv, x, 0.92, s, d, cloth=cl, skin=SK['fair'], robe='coat', legc='#2a2a30', expr='worried', hair='short', hairc='#5a3a1e', hat=hat, hatc='#3a3028',
               arms='fold' if d < 0 else 'down')
    cv.add('#fff0d8', rmask(0.22, 0.42, 0.6) * 0.15)
    return fin(cv)


@reg
def hz_df_warn_asteroid():
    """The asteroid - the warning: a telescope image of a star field, one faint dot circled, its positions joined by a
    dotted line heading off the frame."""
    cv = Canvas(8416)
    cv.fill(rgrad(0.5, 0.5, 0.8, '#0c0e14', '#020203'))
    n = noise(cv.rng, 120, 1)
    cv.add('#3a3e4a', np.clip(n - 0.5, 0, 1) * 0.25)
    starfield(cv, 300, 1.1, big=6, size=1.3)
    track = [(0.30, 0.66), (0.40, 0.58), (0.50, 0.50), (0.60, 0.42)]
    for (x, y) in track[:-1]:
        cv.add('#d8dce4', ell(x, y, 0.005) * 0.7)
    x, y = track[-1]
    cv.add('#ffffff', ell(x, y, 0.006))
    cv.over('#ff3a2a', ring(x, y, 0.04, 0.04, 0.006))
    dots = [((track[0][0] + (1.0 - track[0][0]) * t), track[0][1] + (0.10 - track[0][1]) * t) for t in np.arange(0.0, 1.0, 0.025)]
    cv.add('#ffd860', ells([(px, py, 0.0035, 0.0035) for (px, py) in dots if not any(abs(px - tx) < 0.015 for (tx, ty) in track)], soft=0.6) * 0.8)
    for (cx_, cy_) in ((0.1, 0.1), (0.9, 0.1), (0.1, 0.9), (0.9, 0.9)):
        cv.add('#5a8aff', union(line([(cx_, cy_ - 0.03), (cx_, cy_ + 0.03)], 0.003), line([(cx_ - 0.03, cy_), (cx_ + 0.03, cy_)], 0.003)) * 0.5)
    return fin(cv)


def solar_wing_craft(cv, x, y, s, ang=-10):
    P = Tf(x, y, ang)
    for sg in (-1, 1):
        pm = poly([P(sg * 0.12 * s, -0.08 * s), P(sg * 0.95 * s, -0.12 * s), P(sg * 0.95 * s, 0.12 * s), P(sg * 0.12 * s, 0.08 * s)])
        S(cv, pm, '#2a3a7a', bv=0.006, gl=0.6, sh=0.2, ol=0.55)
        cv.mul(lines([(P(sg * u * s, -0.1 * s), P(sg * u * s, 0.1 * s)) for u in np.arange(0.25, 0.95, 0.12)], 0.003) * pm, 0.35)
        cv.add('#d8b048', pm * 0.08)
    S(cv, poly([P(-0.14 * s, -0.14 * s), P(0.14 * s, -0.14 * s), P(0.14 * s, 0.14 * s), P(-0.14 * s, 0.14 * s)]), '#d8a838', bv=0.02 * s, gl=0.7, sh=0.3, ol=0.6)
    S(cv, ell(*P(0.0, -0.2 * s), 0.07 * s, 0.03 * s), '#e8ecf0', bv=0.01 * s, gl=0.6, sh=0.2, ol=0.5)


@reg
def hz_df_asteroid():
    """The asteroid - the trial: a small spacecraft with long solar wings closing on a dark tumbling asteroid, the
    Earth small behind it."""
    cv = Canvas(8417)
    K.space(cv, '#03040c', nstars=0)
    starfield(cv, 140, 0.8, big=3)
    globe(cv, 0.16, 0.18, 0.05, '#2f6fc8', land='#4f9a4a', light=(0.6, -0.4))
    lump(cv, 0.66, 0.56, 0.20, '#4a4642', light=(-0.8, -0.4), seed=417, rim=0.6, ang=20)
    m = lump(cv, 0.66, 0.56, 0.20, shape_only=True, seed=417, ang=20)
    for _ in range(6):
        cx_, cy_ = 0.66 + (cv.rng.random() - 0.5) * 0.25, 0.56 + (cv.rng.random() - 0.5) * 0.25
        r = 0.015 + 0.02 * cv.rng.random()
        cv.mul(ell(cx_, cy_, r) * m, 0.35)
        cv.add('#ffffff', np.clip(shift(ell(cx_, cy_, r), 0.004, 0.004) - ell(cx_, cy_, r), 0, 1) * m * 0.15)
    for k in (0.24, 0.29):
        cv.add('#c8d4ff', arc(0.66, 0.56, k, k * 0.8, 200, 250, 0.003) * 0.35)
    solar_wing_craft(cv, 0.30, 0.40, 0.16, -14)
    cv.glow(ell(0.30, 0.40, 0.012), '#ffffff', 0.02, 0.4)
    return fin(cv)


@reg
def hz_df_warn_machine():
    """The mind that would not stop - the warning: a vast quiet control room, walls of slowly changing diagrams, one
    engineer before a console where one line glows amber."""
    cv = Canvas(8418)
    cv.fill(vgrad('#081428', '#02060e', 0.0, 1.0))
    rng = np.random.default_rng(418)
    for (x0, y0, x1, y1) in ((0.04, 0.06, 0.36, 0.40), (0.38, 0.04, 0.66, 0.40), (0.68, 0.06, 0.98, 0.40)):
        g = screen(cv, x0, y0, x1, y1, '#04121e', '#101826', 0.01, '#2a8aff')
        nodes = [(x0 + 0.03 + rng.random() * (x1 - x0 - 0.06), y0 + 0.03 + rng.random() * (y1 - y0 - 0.06)) for _ in range(9)]
        lk = lines([(nodes[i], nodes[(i * 3 + 1) % 9]) for i in range(9)], 0.003)
        cv.add('#3ac8ff', lk * g * 0.7)
        cv.add('#8af0ff', ells([(x, y, 0.008, 0.008) for (x, y) in nodes]) * g)
        pts = [(x0 + 0.02 + t * (x1 - x0 - 0.04), y1 - 0.05 - 0.04 * math.sin(t * 8 + x0 * 9)) for t in np.linspace(0, 1, 24)]
        cv.add('#3ae8a0', line(pts, 0.003) * g * 0.8)
    cv.over('#0a0e18', band(0.62, 1.05))
    S(cv, poly([(0.10, 0.70), (0.90, 0.70), (0.98, 0.84), (0.02, 0.84)]), '#1a2232', bv=0.006, gl=0.4, sh=0.4, ol=0.6)
    g = screen(cv, 0.36, 0.56, 0.68, 0.70, '#0a0806', '#1a1e26', 0.008, None)
    am = lines([((0.39, 0.625), (0.65, 0.625))], 0.006)
    dash = lines([((x, 0.625), (x + 0.018, 0.625)) for x in np.arange(0.39, 0.64, 0.024)], 0.008)
    cv.glow(dash * g, '#ffb030', 0.012, 0.9)
    cv.over('#ffc860', dash * g)
    cv.add('#ffb030', rmask(0.52, 0.63, 0.25) * 0.15)
    b = back_person(cv, 0.52, 1.02, 0.52, cloth='#2a3448', hairc='#3a2a1a', skin=SK['fair'], legc='#1a1e26')
    cv.add('#ffb030', np.clip(b['all'] - shift(b['all'], 0, 0.006), 0, 1) * 0.6)
    return fin(cv)


@reg
def hz_df_machine():
    """The mind that would not stop - the trial: a city whose lights flicker in neat patterns round one great glowing
    data centre, officials at its gate under floodlights."""
    cv = Canvas(8419)
    cv.fill(vgrad('#02040c', '#0e1630', 0.0, 0.7))
    starfield(cv, 40, 0.5, big=0)
    rng = np.random.default_rng(419)
    base = 0.70
    for (x0, x1, h, pat) in ((-0.05, 0.10, 0.36, 0), (0.10, 0.22, 0.28, 1), (0.22, 0.32, 0.42, 2), (0.68, 0.78, 0.40, 1), (0.78, 0.90, 0.30, 0), (0.90, 1.05, 0.38, 2)):
        S(cv, rect(x0 + 0.004, base - h, x1 - 0.004, base), '#0c1020', bv=0.004, gl=0.2, sh=0.2, ol=0.5)
        wins = []
        for i, y in enumerate(np.arange(base - h + 0.015, base - 0.01, 0.024)):
            for j, x in enumerate(np.arange(x0 + 0.012, x1 - 0.012, 0.016)):
                on = ((i + j) % 2 == 0) if pat == 0 else ((i % 3 == 0) if pat == 1 else ((i - j) % 4 == 0))
                if on:
                    wins.append((x, y, x + 0.008, y + 0.012))
        wm = rects(wins, soft=0.4)
        cv.add('#e8f0ff', wm * 0.9)
        cv.glow(wm, '#8ab4ff', 0.006, 0.4)
    dc = rect(0.34, 0.30, 0.66, 0.70)
    cv.glow(dc, '#8ad8ff', 0.08, 0.8)
    S(cv, dc, vgrad('#e8f8ff', '#8ac8e8', 0.30, 0.70), bv=0.01, gl=0.6, sh=0.3, ol=0.6)
    cv.mul(lines([((0.34, y), (0.66, y)) for y in np.arange(0.33, 0.70, 0.035)], 0.003) * dc, 0.2)
    cv.over('#0a0e18', band(0.70, 1.05))
    S(cv, rect(0.42, 0.62, 0.58, 0.70), '#3a4a5a', bv=0.006, gl=0.4, sh=0.2, ol=0.55)
    for x in (0.26, 0.74):
        S(cv, line([(x, 0.95), (x, 0.58)], 0.01), '#4a505a', bv=0.003, gl=0.4, sh=0.3)
        S(cv, rect(x - 0.03, 0.56, x + 0.03, 0.59), '#5a606a', bv=0.004, gl=0.5, sh=0.2)
        light_cone(cv, x, 0.59, x - 0.12 if x < 0.5 else x - 0.02, x + 0.02 if x < 0.5 else x + 0.12, 0.98, '#fff4d8', 0.25, 0.02)
    for (x, s, d) in ((0.38, 0.22, 1), (0.46, 0.24, 1), (0.55, 0.23, -1), (0.63, 0.21, -1), (0.50, 0.26, 1)):
        b = lp(cv, x, 0.92, s, d, cloth='#1e2230', skin=[SK['fair'], SK['brown'], SK['olive'], SK['tan'], SK['pale']][int(x * 100) % 5], robe='coat', legc='#14161c',
               expr='worried', hair='short', hairc='#2a1a10')
        cv.add('#c8e8ff', np.clip(b['all'] - shift(b['all'], 0, 0.006), 0, 1) * 0.5)
    return fin(cv)


def hull_corridor(cv, vx=0.62, vy=0.46):
    cv.fill(vgrad('#5a626c', '#2a2e36', 0.0, 1.0))
    for k in range(9):
        t = 1.0 / (1.0 + 0.45 * k)
        rx, ry = 0.62 * t, 0.56 * t
        rr = sub(ell(vx, vy, rx, ry), ell(vx, vy, rx * 0.86, ry * 0.86))
        cv.shape(rr, '#9aa2ac' if k % 2 else '#8a929c', bevel=0.004 * t + 0.001, gloss=0.4, shadow=0, outline=0.45, ow=0.003)
        ribs = lines([((vx + rx * 0.86 * math.cos(math.radians(a)), vy + ry * 0.86 * math.sin(math.radians(a))), (vx + rx * math.cos(math.radians(a)), vy + ry * math.sin(math.radians(a))))
                      for a in range(0, 360, 30)], 0.003)
        cv.mul(ribs * rr, 0.35)
        cv.add('#ffffff', ells([(vx + rx * 0.93 * math.cos(math.radians(a)), vy + ry * 0.93 * math.sin(math.radians(a)), 0.004 * t + 0.001, 0.004 * t + 0.001) for a in range(15, 360, 30)]) * 0.4)
    cv.over('#1a1c20', ell(vx, vy, 0.62 / (1 + 0.45 * 9) * 0.86, 0.56 / (1 + 0.45 * 9) * 0.86))
    stripes = band(0.88, 1.05)
    cv.over('#f2c020', stripes)
    cv.over('#141414', lines([((x, 0.86), (x + 0.08, 1.06)) for x in np.arange(-0.2, 1.2, 0.09)], 0.03) * stripes)


@reg
def hz_df_warn_blowout():
    """The habitat blowout - the warning: an engineer in a pressure suit tapping a curved hull panel with a test hammer,
    a long corridor of identical panels behind."""
    cv = Canvas(8420)
    hull_corridor(cv, 0.66, 0.44)
    pnl = poly([(0.62, 0.18), (0.98, 0.10), (0.98, 0.62), (0.62, 0.58)])
    S(cv, pnl, '#b8c0ca', bv=0.008, gl=0.5, sh=0.3, ol=0.55)
    cv.over('#f2c020', poly([(0.62, 0.55), (0.98, 0.58), (0.98, 0.62), (0.62, 0.58)]) * 0.9)
    D(cv, ells([(0.65, 0.21, 0.008, 0.008), (0.95, 0.14, 0.008, 0.008), (0.65, 0.55, 0.008, 0.008), (0.95, 0.58, 0.008, 0.008)]), '#e8ecf0', bv=0.003, gl=0.7)
    b = suited(cv, 0.38, 0.96, 0.64, 1, arms=([(-0.1, -0.5), (-0.1, -0.37)], [(0.17, -0.58), (0.25, -0.62)]))
    S(cv, union(line([(0.545, 0.565), (0.615, 0.40)], 0.012), rrect(0.595, 0.355, 0.65, 0.40, 0.008)), '#4a4e56', bv=0.004, gl=0.6, sh=0.3, ol=0.55)
    for r in (0.03, 0.05, 0.07):
        cv.add('#ffffff', arc(0.655, 0.375, r, r, -60, 60, 0.004) * 0.6)
    return fin(cv)


@reg
def hz_df_blowout():
    """The habitat blowout - the trial: a rotating habitat with one section dark and venting a white plume, rescue craft converging."""
    cv = Canvas(8421)
    K.space(cv, '#02040c', nstars=0)
    starfield(cv, 120, 0.7, big=2)
    cx, cy = 0.48, 0.52
    rx, ry = 0.36, 0.14
    tor = rot(sub(ell(cx, cy, rx, ry), ell(cx, cy, rx * 0.78, ry * 0.6)), 12, cx, cy)
    spokes = rot(union(rect(cx - rx * 0.8, cy - 0.006, cx + rx * 0.8, cy + 0.006), rect(cx - 0.006, cy - ry * 0.7, cx + 0.006, cy + ry * 0.7)), 12, cx, cy)
    S(cv, spokes, '#8a929c', bv=0.003, gl=0.4, sh=0.1, ol=0.5)
    S(cv, tor, '#d8dce2', bv=0.03, gl=0.6, sh=0.2, ol=0.6)
    S(cv, rot(ell(cx, cy, 0.05, 0.03), 12, cx, cy), '#e8ecf0', bv=0.01, gl=0.6, sh=0.2, ol=0.55)
    lights = []
    for a in range(0, 360, 12):
        if 20 < a < 75:
            continue
        x0, y0 = rx * 0.9 * math.cos(math.radians(a)), ry * 0.82 * math.sin(math.radians(a))
        r_ = math.radians(12)
        lights.append((cx + x0 * math.cos(r_) + y0 * math.sin(r_), cy - x0 * math.sin(r_) + y0 * math.cos(r_), 0.005, 0.005))
    cv.add('#ffe8a0', ells(lights) * 0.9)
    darkseg = tor * rot(pie(cx, cy, 0.5, 20, 75), 12, cx, cy)
    cv.mul(darkseg, 0.6)
    px, py = cx + rx * 0.85 * math.cos(math.radians(45)) * 0.98 + 0.0, cy + 0.06
    pl = Z()
    for k in range(12):
        pl = union(pl, ell(px + k * 0.025, py + k * 0.03, 0.015 + k * 0.009, 0.012 + k * 0.007, soft=2.5))
    cv.over('#f4f8fc', pl * 0.85)
    texture(cv, pl, 0.3, 60)
    cv.add('#ffffff', blur(pl, 0.01) * 0.2)
    for (x, y, ang) in ((0.12, 0.22, 30), (0.86, 0.20, 150), (0.90, 0.86, 210), (0.18, 0.84, -30)):
        P = Tf(x, y, ang)
        S(cv, poly([P(-0.035, -0.015), P(0.03, -0.015), P(0.045, 0.0), P(0.03, 0.015), P(-0.035, 0.015)]), '#f2f2ee', bv=0.006, gl=0.5, sh=0.2, ol=0.55)
        cv.over('#ff6a1a', poly([P(-0.01, -0.015), P(0.005, -0.015), P(0.005, 0.015), P(-0.01, 0.015)]) * 0.9)
        cv.glow(ell(*P(-0.045, 0), 0.008), '#7ac8ff', 0.02, 0.8)
        lx, ly = P(0.05, 0)
        cv.glow(ell(lx, ly, 0.006), '#ff4a2a', 0.02, 0.9)
        cv.add('#ffffff', blur(line([(lx, ly), (lx + (cx - lx) * 0.25, ly + (cy - ly) * 0.25)], 0.004), 0.006) * 0.4)
    return fin(cv)


@reg
def hz_df_warn_replicator():
    """The replicator accident - the warning: a mining camp on a dark asteroid, squat machines at work under floodlights,
    an inspector holding up a sample tube."""
    cv = Canvas(8422)
    K.surface(cv, 'asteroid', horizon=0.52)
    rng = np.random.default_rng(422)
    for x in (0.12, 0.62):
        S(cv, line([(x, 0.62), (x, 0.30)], 0.008), '#5a606a', bv=0.002, gl=0.4, sh=0.3)
        S(cv, rect(x - 0.04, 0.28, x + 0.04, 0.31), '#7a808a', bv=0.003, gl=0.5, sh=0.2)
        light_cone(cv, x, 0.31, x - 0.15, x + 0.22, 0.85, '#fff8e8', 0.25, 0.02)
        cv.glow(rect(x - 0.035, 0.30, x + 0.035, 0.31), '#ffffff', 0.02, 0.8)
    for row, (y, s) in enumerate(((0.60, 0.07), (0.68, 0.09), (0.78, 0.11))):
        for i in range(5 - row):
            x = 0.08 + i * (0.18 + row * 0.03) + row * 0.04 + rng.random() * 0.02
            if x > 0.7 and row == 2:
                continue
            cv.mul(blur(ell(x + s * 0.4, y + s * 0.05, s * 0.8, s * 0.15), 0.006), 0.5)
            S(cv, rrect(x - s * 0.6, y - s * 0.5, x + s * 0.6, y, s * 0.12), '#c8ccd2', bv=s * 0.15, gl=0.5, sh=0.3, ol=0.55)
            cv.over('#e86a1a', rect(x - s * 0.6, y - s * 0.22, x + s * 0.6, y - s * 0.14) * 0.9)
            S(cv, rrect(x - s * 0.7, y - s * 0.05, x + s * 0.7, y + s * 0.12, s * 0.06), '#2a2c30', bv=s * 0.05, gl=0.3, sh=0.2, ol=0.55)
            S(cv, line([(x + s * 0.5, y - s * 0.4), (x + s * 0.9, y - s * 0.2), (x + s * 1.0, y)], s * 0.08), '#8a929c', bv=0.002, gl=0.5, sh=0.2)
    b = suited(cv, 0.80, 0.98, 0.56, -1, arms=([(-0.1, -0.5), (-0.1, -0.37)], [(0.12, -0.62), (0.2, -0.86)]))
    tx, ty = 0.80 - 0.2 * 0.56, 0.98 - 0.86 * 0.56 - 0.01
    tube = rrect(tx - 0.012, ty - 0.08, tx + 0.012, ty + 0.03, 0.01)
    S(cv, tube, '#d8eef6', bv=0.006, gl=0.8, sh=0.3, ol=0.55)
    cv.over('#c8ccd4', rrect(tx - 0.009, ty - 0.03, tx + 0.009, ty + 0.025, 0.008) * 0.95)
    cv.add('#ffffff', ells([(tx - 0.004, ty - 0.01 + k * 0.01, 0.003, 0.003) for k in range(3)]) * 0.8)
    D(cv, ell(tx, ty + 0.03, 0.02, 0.014), '#e6e4dc', bv=0.006, gl=0.4)
    return fin(cv)


@reg
def hz_df_replicator():
    """The replicator accident - the trial: a grey asteroid with a spreading silvery stain, an evacuation ship pulling away."""
    cv = Canvas(8423)
    K.space(cv, '#02030a', nstars=0)
    starfield(cv, 130, 0.7, big=3)
    lump(cv, 0.56, 0.60, 0.30, '#6a6660', light=(-0.8, -0.4), seed=423, rim=0.5, ang=-15)
    m = lump(cv, 0.56, 0.60, 0.30, shape_only=True, seed=423, ang=-15)
    n = noise(cv.rng, 10, 4)
    d = np.sqrt((XN - 0.70) ** 2 + (YN - 0.66) ** 2)
    stain = np.clip((0.28 - d + (n - 0.5) * 0.18) * 25, 0, 1) * m
    cv.over(agrad('#e8eef6', '#6a7480', 40), stain * 0.97)
    n2 = noise(cv.rng, 6, 3)
    spec = np.clip(np.sin(XN * 26 + YN * 16 + n2 * 7) * 0.5 + 0.5, 0, 1) ** 8
    cv.add('#ffffff', stain * spec * 0.7)
    cv.add('#ffffff', stain * np.clip(1 - np.sqrt((XN - 0.62) ** 2 + (YN - 0.55) ** 2) / 0.18, 0, 1) ** 2 * 0.6)
    edge = np.clip(stain - erode_m(stain, 7), 0, 1)
    cv.over('#3a4048', edge * 0.6)
    cv.add('#bfe0ff', np.clip(shift(edge, -0.004, -0.004) - edge, 0, 1) * 0.5)
    sx, sy = 0.20, 0.22
    P = Tf(sx, sy, -32)
    cv.glow(ell(*P(0.11, 0), 0.03), '#7ac8ff', 0.06, 1.0)
    cv.add('#bfe8ff', blur(poly([P(0.10, -0.02), P(0.30, -0.05), P(0.30, 0.05), P(0.10, 0.02)]), 0.01) * 0.6)
    S(cv, poly([P(-0.12, 0), P(-0.06, -0.035), P(0.09, -0.035), P(0.1, 0.035), P(-0.06, 0.035)]), '#e8ecf0', bv=0.01, gl=0.6, sh=0.2, ol=0.6)
    cv.over('#ff6a1a', poly([P(-0.02, -0.035), P(0.0, -0.035), P(0.0, 0.035), P(-0.02, 0.035)]) * 0.9)
    D(cv, ells([(*P(-0.06 + k * 0.03, -0.012), 0.004, 0.004) for k in range(4)]), '#ffe8a0', bv=0.002, gl=0.6)
    return fin(cv)


@reg
def hz_df_warn_quiet():
    """The long quiet - the warning: a great field of radio dishes at dusk all pointed at the same patch of sky."""
    cv = Canvas(8424)
    hz = 0.66
    cv.fill(vgrad('#120a2a', '#d88a8a', 0.0, hz))
    milkyway(cv, 0.62, 0.22, -55, 0.18, '#e8d8ff', 0.3)
    starfield(cv, 120, 0.8, mask=np.clip(1 - YN / 0.5, 0, 1), big=2)
    K.land(cv, '#5a4a5a', hz, haze_col='#d88a8a', haze=0.5)
    dishes = [(0.12, 0.92, 0.30), (0.42, 0.86, 0.24), (0.66, 0.80, 0.18), (0.84, 0.76, 0.14), (0.28, 0.76, 0.14), (0.54, 0.73, 0.11), (0.72, 0.71, 0.09), (0.92, 0.70, 0.08)]
    dishes.sort(key=lambda d: d[1])
    for (x, base, s) in dishes:
        X.dish(cv, x, base, s, col='#f2eef0', ang=-38)
    return fin(cv)


@reg
def hz_df_quiet():
    """The long quiet - the trial: a lone figure on a hilltop at night looking up at an immense silent sky."""
    cv = Canvas(8425)
    cv.fill(vgrad('#01020a', '#0c1430', 0.0, 0.8))
    milkyway(cv, 0.55, 0.32, -60, 0.24, '#d8dcff', 0.4)
    starfield(cv, 340, 1.1, big=6)
    hill = poly([(-0.1, 1.05), (-0.1, 0.70), (0.10, 0.66), (0.28, 0.68), (0.46, 0.76), (0.62, 0.86), (0.80, 0.90), (1.1, 0.92), (1.1, 1.05)])
    S(cv, hill, vgrad('#0e1018', '#030406', 0.66, 1.0), bv=0.01, gl=0.1, sh=0.2, ol=0.45)
    rng = np.random.default_rng(425)
    tl = ells([(0.64 + rng.random() * 0.30, 0.935 + rng.random() * 0.035, r, r) for r in (0.0035 + 0.003 * rng.random(55))], soft=0.8)
    cv.add('#ffb050', blur(rect(0.62, 0.925, 0.96, 0.975), 0.02) * 0.35)
    cv.add('#ffd890', tl)
    cv.glow(tl, '#ffb050', 0.012, 0.6)
    b = back_person(cv, 0.22, 0.672, 0.12, cloth='#1a1e2a', hairc='#0a0a0e', skin='#3a3028', legc='#101218', up=1.0)
    rim(cv, b['all'], '#8aa0d8', -0.5, -1.0, 0.6, 0.003)
    return fin(cv)


# ==== END OF SCENES ====


# ============================================================== ids, render, contact sheets
ICON_IDS = [
    # DK - the Chronicle
    'hz_tech_deep_time_semiotics', 'hz_tech_living_heritage', 'hz_tech_millennial_institutions', 'hz_tech_ancestral_reconstruction',
    'hz_chronicle_hall', 'hz_chronicle_crafts', 'hz_chronicle_wonders', 'hz_chronicle_finale', 'hz_possession_for_all_time',
    'hz_marker_stoneworks', 'hz_plaque_engravers', 'hz_landscape_of_thorns', 'hz_language_nest', 'hz_living_treasures_atelier',
    'hz_hokulea', 'hz_long_build_lodge', 'hz_perpetual_trust', 'hz_halberstadt_organ', 'hz_reconstruction_laboratory',
    'hz_lineage_archive', 'hz_book_of_all_who_lived', 'hz_proj_dk_catalogue', 'hz_proj_dk_copies', 'hz_proj_dk_deep_deposit',
    # DF - the Great Filters
    'hz_tech_habitat_biosecurity', 'hz_tech_value_alignment', 'hz_tech_orbital_debris_remediation', 'hz_tech_replicator_safeguards',
    'hz_tech_existential_security', 'hz_mind_containment_vault', 'hz_far_uvc_lamp_network', 'hz_habitat_microbiome_lab',
    'hz_debris_capture_yard', 'hz_replicator_containment_facility', 'hz_red_team_office', 'hz_filters_vigil', 'hz_filters_accepted',
    'hz_filters_declined', 'hz_lesson_hotline', 'hz_lesson_tipping', 'hz_lesson_surveillance', 'hz_lesson_grid',
    'hz_lesson_circuit_breakers', 'hz_lesson_debris', 'hz_lesson_biosafety', 'hz_lesson_asteroid', 'hz_lesson_off_switch',
    'hz_lesson_habitat_safety', 'hz_lesson_broadcast', 'hz_lesson_last_term',
]
SPLASH_IDS = ['hz_chronicle_hall', 'hz_chronicle_finale', 'hz_landscape_of_thorns', 'hz_hokulea', 'hz_halberstadt_organ',
              'hz_book_of_all_who_lived', 'hz_proj_dk_catalogue', 'hz_proj_dk_copies', 'hz_proj_dk_deep_deposit', 'hz_filters_vigil']
EVENT_IDS = [
    'hz_dk_hall', 'hz_dk_crafts', 'hz_dk_wonders', 'hz_dk_thorns', 'hz_dk_organ', 'hz_dk_all_who_lived', 'hz_dk_epilogue',
    'hz_df_offer', 'hz_df_warn_brink', 'hz_df_brink', 'hz_df_warn_pandemic', 'hz_df_pandemic', 'hz_df_warn_storm', 'hz_df_storm',
    'hz_df_warn_algorithm', 'hz_df_algorithm', 'hz_df_warn_kessler', 'hz_df_kessler', 'hz_df_warn_pathogen', 'hz_df_pathogen',
    'hz_df_warn_tipping', 'hz_df_tipping', 'hz_df_warn_asteroid', 'hz_df_asteroid', 'hz_df_warn_machine', 'hz_df_machine',
    'hz_df_warn_blowout', 'hz_df_blowout', 'hz_df_warn_replicator', 'hz_df_replicator', 'hz_df_warn_quiet', 'hz_df_quiet',
]


def _sheets(mode, only=None):
    """Contact sheets: icons 15 per sheet (192 px view + the true 64 px and 48 px), splashes 6, events 8."""
    from PIL import Image, ImageDraw
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, 'out')
    outs = []
    tag = '' if only is None else '_' + only
    if mode == 'icon':
        ids = [k for k in ICON_IDS if os.path.exists(os.path.join(out, 'png', k + '.png'))]
        for si in range(0, len(ids), 15):
            chunk = ids[si:si + 15]
            cols, cw, ch = 5, 204, 290
            rows = (len(chunk) + cols - 1) // cols
            sh = Image.new('RGB', (cols * cw + 8, rows * ch + 8), (40, 40, 44))
            d = ImageDraw.Draw(sh)
            for i, k in enumerate(chunk):
                x, y = 8 + (i % cols) * cw, 8 + (i // cols) * ch
                sh.paste(Image.open(os.path.join(out, 'big', k + '.png')).convert('RGB'), (x, y))
                ic = Image.open(os.path.join(out, 'png', k + '.png')).convert('RGBA')
                bg = Image.new('RGBA', ic.size, (40, 40, 44, 255))
                bg.alpha_composite(ic)
                ic = bg.convert('RGB')
                sh.paste(ic, (x, y + 198))
                sh.paste(ic.resize((48, 48), Image.LANCZOS), (x + 74, y + 214))
                sh.paste(ic.resize((32, 32), Image.LANCZOS), (x + 132, y + 230))
                d.text((x, y + 266), k[3:31], fill=(220, 220, 220))
            p = os.path.join(out, 'r8_destiny_c%s_icon_%d.png' % (tag, si // 15 + 1))
            sh.save(p)
            outs.append(p)
    elif mode == 'splash':
        ids = [k for k in SPLASH_IDS if os.path.exists(os.path.join(out, 'splash', k + '.png'))]
        for si in range(0, len(ids), 6):
            chunk = ids[si:si + 6]
            rows = (len(chunk) + 1) // 2
            sh = Image.new('RGB', (2 * 488 + 8, rows * 340 + 8), (40, 40, 44))
            d = ImageDraw.Draw(sh)
            for i, k in enumerate(chunk):
                im = Image.open(os.path.join(out, 'splash', k + '.png')).convert('RGB').resize((480, 320), Image.LANCZOS)
                x, y = 8 + (i % 2) * 488, 8 + (i // 2) * 340
                sh.paste(im, (x, y))
                d.text((x, y + 322), k, fill=(220, 220, 220))
            p = os.path.join(out, 'r8_destiny_c%s_splash_%d.png' % (tag, si // 6 + 1))
            sh.save(p)
            outs.append(p)
    elif mode == 'event':
        ids = [k for k in EVENT_IDS if os.path.exists(os.path.join(out, 'event', k + '.png'))]
        for si in range(0, len(ids), 8):
            chunk = ids[si:si + 8]
            rows = (len(chunk) + 3) // 4
            sh = Image.new('RGB', (4 * 264 + 8, rows * 280 + 8), (40, 40, 44))
            d = ImageDraw.Draw(sh)
            for i, k in enumerate(chunk):
                x, y = 8 + (i % 4) * 264, 8 + (i // 4) * 280
                sh.paste(Image.open(os.path.join(out, 'event', k + '.png')).convert('RGB'), (x, y))
                d.text((x, y + 260), k, fill=(220, 220, 220))
            p = os.path.join(out, 'r8_destiny_c%s_event_%d.png' % (tag, si // 8 + 1))
            sh.save(p)
            outs.append(p)
    for p in outs:
        print(p)
    return outs


if __name__ == '__main__':
    args = sys.argv[1:]
    if args and args[0] == 'sheets':
        _sheets(args[1] if len(args) > 1 else MODE)
    else:
        allids = {'icon': ICON_IDS, 'splash': SPLASH_IDS, 'event': EVENT_IDS}.get(MODE, [])
        ids = [k for k in args if k in allids and k in ICONS] if args else [k for k in allids if k in ICONS]
        if ids:
            from sheet import run
            run('icons_r8_destiny_c', 'r8_destiny_c_raw', keys=ids, procs=int(os.environ.get('DC_PROCS', '2')))
        _sheets(MODE)
    print('DESTINY_C_DONE', MODE)
