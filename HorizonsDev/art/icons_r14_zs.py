"""Round 14 "Cavalcade" - batch ZS (Part III World Wonders, Atomic era): 10 wonders, icon 64 + splash 720 x 480 from one
scene each (@wonder).  Requests: content/r14/staging/ZS/art_ZS.tsv; facts: ZS/notes_ZS.md.  Painter r14-art-w2, 2026-12-05.

No text, no flags (the Nuremberg courtroom has plain curtains and anonymous figures in the dock; the Antarctic poles are
bare), no likenesses: the kit's faceless figures only.

    python icons_r14_zs.py [ids] --procs 4                                                         -> out/r14_zs/icon
    $env:PAINT_MODE='splash'; python icons_r14_zs.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r14_zs/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r11_ph import ellpts, glowline, haze                                 # noqa: F401
from icons_r11_wm import figure, crowd, tex, specks, smoke                            # noqa: F401
from icons_r8_threads_a import busts                                            # noqa: F401
from icons_r8_world_b import ridge, blob, curve, tufts                          # noqa: F401
from icons_r12_ke import water, foam                                            # noqa: F401
from icons_r11_pg import pylon                                                  # noqa: F401
import kit_scenery as KS

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05

STEELG = '#8a929c'
SANDST = '#d8c08c'
GRAPH = '#2c2c30'
OAK = '#5a3a22'


# ===================================================================================== shared bits
def parab(cx, half, y_end, y_top, n=40, x0=None, x1=None):
    """points of a parabolic arch: y_end at cx +- half, y_top at cx"""
    out = []
    for x in np.linspace(cx - half if x0 is None else x0, cx + half if x1 is None else x1, n):
        t = (x - cx) / half
        out.append((x, y_end - (y_end - y_top) * (1 - t * t)))
    return out


def headphones(cv, P, s, col='#1a1a1e'):
    hx, hy = P['h']
    cv.over(col, arc(hx, hy, s * 0.09, s * 0.095, 185, 355, mw(0.010, 0.004)))
    for k in (-1, 1):
        cv.over(col, ell(hx + k * s * 0.085, hy + s * 0.01, s * 0.022, s * 0.032))


def parka(cv, x, base, s, d=1, pose='stand', coat='#d8402a', **kw):
    return figure(cv, x, base, s, d=d, pose=pose, coat=coat, legs=kw.pop('legs', '#2a2a34'), hat='hood', hatc=coat, skin=SKINS[1], **kw)


def penguin(cv, x, base, s, d=1):
    S(cv, ell(x, base - s * 0.45, s * 0.20, s * 0.45), '#1e2228', bv=s * 0.08, gl=0.3, sh=0.3, ol=0.5)
    D(cv, ell(x + d * s * 0.06, base - s * 0.40, s * 0.12, s * 0.34), '#f2f2ee', bv=s * 0.04)
    S(cv, ell(x + d * s * 0.02, base - s * 0.92, s * 0.12, s * 0.11), '#1e2228', bv=s * 0.04, gl=0.3, sh=0.2, ol=0.5)
    cv.over('#e8b040', poly([(x + d * s * 0.10, base - s * 0.94), (x + d * s * 0.24, base - s * 0.90), (x + d * s * 0.10, base - s * 0.88)]))
    cv.over('#f0c040', ell(x + d * s * 0.02, base - s * 0.78, s * 0.07, s * 0.03) * 0.8)


def elephant_swim(cv, x, y, s):
    """the head, back and raised trunk of a swimming elephant"""
    S(cv, ell(x - s * 0.5, y, s * 0.6, s * 0.18) * band(-9, y), '#7a7470', bv=s * 0.1, gl=0.2, sh=0.1, ol=0.5)
    S(cv, ell(x, y - s * 0.05, s * 0.28, s * 0.25) * band(-9, y + 0.002), '#8a8480', bv=s * 0.1, gl=0.2, sh=0.1, ol=0.5)
    thin(cv, line(bez((x + s * 0.2, y - s * 0.05), (x + s * 0.55, y - s * 0.1), (x + s * 0.5, y - s * 0.55), 12), s * 0.09), '#8a8480', sh=0)
    cv.add('#ffffff', ring(x - s * 0.2, y + 0.004, s * 0.9, s * 0.05, 0.002) * 0.4)


def sheep_(cv, x, base, s, d=1):
    for k in (-0.22, -0.08, 0.10, 0.22):
        thin(cv, line([(x + k * s, base - s * 0.25), (x + k * s, base)], s * 0.06), '#3a3430', sh=0)
    S(cv, ell(x, base - s * 0.42, s * 0.36, s * 0.22), '#ece6d6', bv=s * 0.1, gl=0.2, sh=0.25, ol=0.5)
    S(cv, ell(x + d * s * 0.38, base - s * 0.48, s * 0.12, s * 0.09), '#3a3430', bv=s * 0.04, gl=0.3, sh=0.1, ol=0.5)


# ===================================================================================== 1 Sydney Harbour Bridge
@wonder('atomic', 'sea', tod='day', horizon=0.52, water='#2a78b0', people='none', clouds=0.35)
def hz_sydney_harbour_bridge(cv):
    """1932: a two-hinged steel through-arch of 503 m, deck hung beneath, granite-faced pylons at both ends."""
    if not ICON:
        # far shores: the city of the 1930s on the left, wooded headlands on the right
        for i, x in enumerate(np.linspace(XL, 0.12, 14)):
            h = 0.04 + 0.08 * ((i * 37) % 11) / 10
            house(cv, x, 0.535, 0.045, h, wall=mix('#d8c8a8', '#b89a78', (i % 3) / 2), roof='flat', windows='grid', door=False)
        ridge(cv, [(0.70, 0.53), (0.86, 0.47), (1.02, 0.49), (1.15, 0.44), (XR, 0.47)], '#4a7a42', '#3a6234', y_bottom=0.545)
        for x in np.linspace(0.76, 1.28, 14):
            K.tree(cv, x, 0.52 + 0.01 * math.sin(x * 40), 0.05, kind='round', leaf='#3a6a34')
        for (x, d_) in ((-0.10, 1), (1.05, -1)):
            ship(cv, x, 0.86, 0.16, kind='steamer', d=d_, hull='#2a4a3a', trim='#e8d8a8', upper='#f2efe8', funnel='#d8a030')
        for x in (0.30, 0.62, 1.16):
            S(cv, poly([(x, 0.74), (x + 0.012, 0.66), (x + 0.04, 0.74)]), '#f6f4ee', bv=0.004, gl=0.3, sh=0.2)
            S(cv, poly([(x - 0.01, 0.745), (x + 0.05, 0.745), (x + 0.04, 0.755), (x, 0.755)]), '#3a4a5a', bv=0.003, sh=0.1)
    else:
        ridge(cv, [(0.0, 0.53), (0.30, 0.50), (0.70, 0.515), (1.0, 0.49)], '#5a8a52', '#3a6234', y_bottom=0.545)
    deck = 0.60 if ICON else 0.62
    cx, half = 0.5, 0.36 if ICON else 0.38
    # approach spans beyond the pylons
    for x in (np.linspace(XL, cx - half - 0.06, 6) if not ICON else []):
        S(cv, rect(x - 0.008, deck, x + 0.008, 0.86), '#c8b080', bv=0.004, sh=0.2)
    for x in (np.linspace(cx + half + 0.06, XR, 6) if not ICON else []):
        S(cv, rect(x - 0.008, deck, x + 0.008, 0.86), '#c8b080', bv=0.004, sh=0.2)
    # the arch: two chords and a lattice web
    up = parab(cx, half, deck - 0.02, 0.20 if ICON else 0.22)
    lo = parab(cx, half, 0.78, 0.30 if ICON else 0.32)
    arch_m = poly(up + lo[::-1])
    S(cv, arch_m, vgrad('#a8b0b8', '#5a626c', 0.2, 0.8), bv=0.008, gl=0.3, sh=0.35, ol=0.6)
    n = 16
    web = []
    for i in range(n):
        a, b = up[int(i * 39 / n)], lo[int((i + 1) * 39 / n)]
        c = up[int((i + 1) * 39 / n)]
        web += [(a, b), (b, c)]
    cv.over('#3a4048', lines(web, mw(0.010, 0.003)) * arch_m * 0.75)
    cv.add('#e8f0f8', line(up, mw(0.008, 0.003)) * 0.5)
    # hangers and the deck
    hang = [((x, y), (x, deck)) for (x, y) in lo[3:-3:2] if y < deck - 0.01]
    thin(cv, lines(hang, mw(0.007, 0.0025)), '#6a727c', sh=0, ol=0.3)
    dm = rect(XL, deck - 0.012, XR, deck + 0.024)
    S(cv, dm, vgrad('#7a828c', '#3a4048', deck - 0.012, deck + 0.024), bv=0.006, gl=0.3, sh=0.4, ol=0.6)
    cv.over('#2a2e34', lines([((x, deck + 0.004), (x + 0.012, deck + 0.022)) for x in np.arange(XL, XR, 0.02)], mw(0.004, 0.0015)) * dm * 0.5)
    if not ICON:   # a train on the deck
        S(cv, rrect(0.28, deck - 0.03, 0.46, deck - 0.01, 0.006), '#6a7a3a', bv=0.004, gl=0.3, sh=0.2)
        cv.over('#f2e8b0', lines([((x, deck - 0.022), (x + 0.008, deck - 0.022)) for x in np.arange(0.29, 0.45, 0.016)], 0.004) * 0.8)
    # the granite pylons (a pair at each end; the far one paler)
    for side in (-1, 1):
        px = cx + side * (half + 0.03)
        for (dx, sc, col) in ((side * 0.05, 0.86, '#c8b48a'), (0.0, 1.0, SANDST)):
            if ICON and dx:
                continue
            w, top = 0.075 * sc, (0.38 if ICON else 0.36) + (1 - sc) * 0.1
            m = union(poly([(px + dx - w, 0.84), (px + dx - w * 0.82, top), (px + dx + w * 0.82, top), (px + dx + w, 0.84)]))
            S(cv, m, hgrad(lighten(col, 0.12), darken(col, 0.3), px + dx - w, px + dx + w), bv=0.01, gl=0.2, sh=0.35, ol=0.55)
            S(cv, rect(px + dx - w * 0.9, top - 0.03, px + dx + w * 0.9, top), lighten(col, 0.05), bv=0.006, sh=0.2)
            D(cv, rect(px + dx - w * 0.35, top + 0.05, px + dx + w * 0.35, top + 0.12), darken(col, 0.35), depth=-1)
            cv.over(darken(col, 0.3), lines([((px + dx - w * 0.9, y), (px + dx + w * 0.9, y)) for y in np.arange(top + 0.16, 0.84, 0.05)], mw(0.004, 0.0015)) * m * 0.6)
    cv.add('#ffffff', water_glints(cv, 0.86, 1.0, 30 if ICON else 70) * 0.5)


def water_glints(cv, y0, y1, n):
    rng = cv.rng
    m = Z()
    for _ in range(n):
        x, y = randx(rng), y0 + (y1 - y0) * rng.random()
        L = 0.01 + 0.03 * rng.random()
        m = union(m, line([(x - L, y), (x + L, y)], mw(0.006, 0.002)))
    return m


# ===================================================================================== 2 Chicago Pile-1
@wonder('atomic', 'interior', people='none')
def hz_chicago_pile_1(cv):
    """2 December 1942, a squash court under the west stands of Stagg Field: a flattened sphere of graphite bricks
    with uranium lumps, in a timber frame; the first self-sustaining chain reaction."""
    cv.fill(vgrad('#4a3e30', '#1e1812', 0.0, 0.78))
    cv.over(vgrad('#3a2e22', '#140e0a', 0.76, 1.0), band(0.76, 1.02))
    cv.over('#0a0806', band(0.755, 0.77) * 0.7)
    lx, ly = (0.62, 0.10) if ICON else (0.50, 0.08)
    if not ICON:
        # the balcony under the stands: a rail, watchers in suits and coats, a pen recorder
        S(cv, rect(XL, 0.26, XR, 0.30), '#4a3a28', bv=0.006, sh=0.4, ol=0.5)
        cv.over('#2a2016', band(0.0, 0.26) * 0.5)
        crowd(cv, -0.18, 0.30, 0.25, 0.075, ['#3a3a40', '#5a4a3a', '#d8d4cc', '#2a3040'], hats=('hair', 'hair', 'bowler'), dim=0.2)
        crowd(cv, 0.72, 1.18, 0.25, 0.075, ['#2a3040', '#d8d4cc', '#4a4038'], hats=('hair',), dim=0.2)
        S(cv, rect(0.36, 0.20, 0.46, 0.26), '#5a5a5e', bv=0.006, gl=0.4, sh=0.3)
        cv.over('#f2eee0', rect(0.37, 0.21, 0.45, 0.24))
        cv.over('#2a2a2e', line([(0.37, 0.23), (0.40, 0.225), (0.42, 0.215), (0.45, 0.212)], 0.002))
        thin(cv, lines([((x, 0.26), (x, 0.30)) for x in np.arange(XL, XR, 0.04)], 0.003), '#2a2016', sh=0)
    thin(cv, line([(lx, 0.0), (lx, ly)], mw(0.006, 0.002)), '#1a1a1a', sh=0)
    cv.add('#ffc860', np.clip(1 - np.hypot(XN - lx, (YN - ly) * 0.8) / 0.8, 0, 1) ** 2 * 0.45)
    S(cv, poly([(lx - 0.05, ly + 0.01), (lx + 0.05, ly + 0.01), (lx + 0.02, ly - 0.02), (lx - 0.02, ly - 0.02)]), '#3a3a34', bv=0.004, gl=0.4, sh=0.2)
    glowdot(cv, lx, ly + 0.03, mw(0.022, 0.012), '#fff2c0')
    # the pile
    cx, cy, rx, ry = 0.5, 0.60 if ICON else 0.58, 0.42 if ICON else 0.36, 0.26 if ICON else 0.22
    base = cy + ry * 0.97
    pile = ell(cx, cy, rx, ry) * band(-9, base)
    S(cv, pile, rgrad(cx - rx * 0.25, cy - ry * 0.55, rx * 1.3, '#5a5a62', '#08080a'), bv=0.06, gl=0.5, sh=0.5, ol=0.6)
    hb = ry * 2 / (9 if ICON else 13)
    joints = []
    for i, y in enumerate(np.arange(cy - ry, base, hb)):
        joints.append(((cx - rx, y), (cx + rx, y)))
        off = (i % 2) * 0.5
        for x in np.arange(cx - rx + off * hb * 2.2, cx + rx, hb * 2.2):
            joints.append(((x, y), (x, y + hb)))
    cv.over('#000000', lines(joints, mw(0.006, 0.002)) * pile * 0.7)
    cv.add('#ffe0a0', ell(cx - rx * 0.15, cy - ry * 0.62, rx * 0.45, ry * 0.16, soft=4) * pile * 0.35)
    cv.add('#c8ccd8', ring(cx, cy, rx * 0.97, ry * 0.97, mw(0.012, 0.005)) * band(-9, cy) * 0.25)
    # the timber frame
    posts = [cx - rx * 1.02, cx - rx * 0.55, cx + rx * 0.55, cx + rx * 1.02]
    for x in posts:
        S(cv, rect(x - 0.014, cy - ry * 1.15, x + 0.014, base + 0.02), vgrad('#9a6a3a', '#5a3a1e', cy - ry, base), bv=0.006, gl=0.3, sh=0.4)
    S(cv, rect(posts[0] - 0.02, cy - ry * 1.2, posts[-1] + 0.02, cy - ry * 1.08), '#8a5e32', bv=0.006, gl=0.3, sh=0.4)
    S(cv, rect(posts[0] - 0.02, cy + ry * 0.15, posts[1] + 0.02, cy + ry * 0.25), '#8a5e32', bv=0.005, gl=0.3, sh=0.3)
    S(cv, rect(posts[2] - 0.02, cy + ry * 0.15, posts[3] + 0.02, cy + ry * 0.25), '#8a5e32', bv=0.005, gl=0.3, sh=0.3)
    # the control rod drawn out to the right, a man beside it
    ry_ = cy + ry * 0.05
    S(cv, rect(cx + rx * 0.7, ry_ - 0.008, cx + rx + (0.08 if ICON else 0.30), ry_ + 0.008), '#b8b8bc', bv=0.004, gl=0.6, sh=0.3)
    if not ICON:
        P = figure(cv, cx + rx + 0.24, 0.94, 0.30, d=-1, pose='hold', coat='#4a4a52', legs='#2a2a30', skin=SKINS[1], hat='hair')
        figure(cv, cx - rx - 0.16, 0.94, 0.28, d=1, pose='stand', coat='#e8e4dc', legs='#3a3a40', skin=SKINS[0], hat='hair')


# ===================================================================================== 3 ENIAC
def eniac_panel(cv, x0, x1, top, base, lit=1.0, small=False):
    """one ENIAC cabinet face: a glowing row of tubes, dials, switch rows, black patch cords"""
    w = x1 - x0
    m = rect(x0, top, x1, base)
    S(cv, m, hgrad('#a8acb2', '#6a6e76', x0, x1), bv=0.006, gl=0.25, sh=0.35, ol=0.55)
    t0, t1 = top + (base - top) * 0.05, top + (base - top) * 0.22
    D(cv, rect(x0 + w * 0.08, t0, x1 - w * 0.08, t1), '#2a1a10', depth=-1)
    for x in np.linspace(x0 + w * 0.15, x1 - w * 0.15, 3 if small else 5):
        cv.glow(ell(x, (t0 + t1) / 2, w * 0.04, (t1 - t0) * 0.3), '#ff9a40', w * 0.15, 0.7 * lit)
        cv.over('#ffc880', ell(x, (t0 + t1) / 2, w * 0.03, (t1 - t0) * 0.28) * lit)
    for j, y in enumerate(np.linspace(top + (base - top) * 0.32, top + (base - top) * 0.58, 2 if small else 3)):
        for x in np.linspace(x0 + w * 0.2, x1 - w * 0.2, 2 if small else 3):
            D(cv, ell(x, y, w * 0.10, w * 0.10), '#f2eee4', bv=0.003)
            cv.over('#1a1a1a', line([(x, y), (x + w * 0.06, y - w * 0.04)], mw(0.006, 0.0015)))
    yb = top + (base - top) * 0.70
    cv.over('#1a1a1e', lines([((x, yb - 0.008), (x, yb + 0.008)) for x in np.linspace(x0 + w * 0.12, x1 - w * 0.12, 6)], mw(0.006, 0.002)))


@wonder('atomic', 'interior', people='none')
def hz_eniac(cv):
    """1946, the Moore School: ~18,000 tubes in 40 panels in a U along three walls of a room, set up by plugging
    cables and setting switches."""
    cv.fill(vgrad('#d8d4c8', '#a8a498', 0.0, 0.74))
    cv.over(vgrad('#6a6458', '#3a362e', 0.74, 1.0), band(0.74, 1.02))
    cv.over('#2a2620', band(0.735, 0.75) * 0.6)
    if ICON:
        xs = np.linspace(0.08, 0.92, 5)
        for i in range(4):
            eniac_panel(cv, xs[i] + 0.005, xs[i + 1] - 0.005, 0.12, 0.84, small=True)
        cords = [bez((0.20, 0.62), (0.34, 0.92), (0.46, 0.64), 14), bez((0.52, 0.66), (0.66, 0.96), (0.80, 0.62), 14),
                 bez((0.28, 0.66), (0.50, 0.86), (0.70, 0.68), 14)]
        for c in cords:
            thin(cv, line(c, 0.022), '#18181c', sh=0.3, ol=0.3)
        return
    # back wall, and the two side walls of the U in perspective
    xs = np.linspace(0.02, 0.98, 9)
    for i in range(8):
        eniac_panel(cv, xs[i] + 0.004, xs[i + 1] - 0.004, 0.16, 0.74)
    for side in (-1, 1):
        for k in range(4):
            xa = 0.0 - k * 0.07 if side < 0 else 1.0 + k * 0.07
            xb = xa - 0.07 if side < 0 else xa + 0.07
            t_a, t_b = 0.16 - k * 0.035, 0.16 - (k + 1) * 0.035
            b_a, b_b = 0.74 + k * 0.035, 0.74 + (k + 1) * 0.035
            m = poly([(xa, t_a), (xb, t_b), (xb, b_b), (xa, b_a)])
            S(cv, m, hgrad('#9a9ea6', '#7a7e86', min(xa, xb), max(xa, xb)), bv=0.004, gl=0.2, sh=0.3, ol=0.55)
            tm, tb = t_a + (b_a - t_a) * 0.1, t_a + (b_a - t_a) * 0.22
            cv.glow(poly([(xa, tm), (xb, tm - 0.035 * 0.1 - 0.004), (xb, tb - 0.006), (xa, tb)]), '#ff9a40', 0.02, 0.6)
            for f in (0.38, 0.50):
                D(cv, ell((xa + xb) / 2, t_a + (b_a - t_a) * f, 0.012, 0.016), '#eeeae0', bv=0.002)
    cords = [bez((0.16, 0.56), (0.25, 0.80), (0.38, 0.58), 16), bez((0.40, 0.60), (0.55, 0.86), (0.66, 0.58), 16),
             bez((0.62, 0.62), (0.78, 0.90), (0.90, 0.58), 16), bez((0.10, 0.62), (0.40, 0.84), (0.55, 0.64), 16)]
    for c in cords:
        thin(cv, line(c, 0.008), '#18181c', sh=0.3, ol=0.3)
    # two programmers at the panels, a man reading the printout
    P = figure(cv, 0.30, 0.96, 0.36, d=1, pose='hold', coat='#3a4a6a', robe='#3a4a6a', skin=SKINS[0], hat='bun', hatc='#4a3020')
    thin(cv, line(bez(P['a1'][1], (0.40, 0.72), (0.46, 0.60), 10), 0.008), '#18181c', sh=0.2)
    figure(cv, 0.58, 0.96, 0.36, d=1, pose='point', coat='#7a3a3a', robe='#7a3a3a', skin=SKINS[1], hat='bun', hatc='#2a1e16')
    P = figure(cv, 0.84, 0.97, 0.37, d=-1, pose='hold', coat='#4a4a50', legs='#2a2a30', skin=SKINS[0], hat='hair')
    hx, hy = P['a1'][1]
    S(cv, poly([(hx - 0.05, hy - 0.02), (hx + 0.005, hy - 0.02), (hx, hy + 0.12), (hx - 0.045, hy + 0.13)]), '#f2eee0', bv=0.003, gl=0.2, sh=0.2)
    cv.over('#8a8a9a', lines([((hx - 0.04, y), (hx - 0.01, y)) for y in np.arange(hy, hy + 0.11, 0.015)], 0.0015) * 0.7)


# ===================================================================================== 4 Kariba Dam
@wonder('atomic', 'country', tod='day', horizon=0.34, ground='#8a7048', people='none', clouds=0.3)
def hz_kariba_dam(cv):
    """1955-59, Kariba Gorge on the Zambezi: a double-curvature concrete arch 128 m high, 579 m long; six floodgates;
    Lake Kariba behind it, its drowned forest; Operation Noah's swimming animals."""
    lake_y = 0.36
    water(cv, band(lake_y, 0.46), '#4a88b0', '#2a6890', lake_y, 0.46, n=12, a=0.4)
    if not ICON:
        for x in (-0.20, -0.12, -0.05, 1.06, 1.14, 1.22):                         # drowned treetops
            thin(cv, lines([((x, 0.44), (x, 0.395)), ((x, 0.405), (x - 0.014, 0.385)), ((x, 0.40), (x + 0.016, 0.382))], 0.003), '#5a4a3a', sh=0)
        elephant_swim(cv, 1.12, 0.425, 0.03)
    # the dam: a curved wall seen from downstream, crest arcing away
    cx = 0.5
    hw = 0.36 if ICON else 0.42
    crest = [(x, 0.40 - 0.05 * (1 - ((x - cx) / hw) ** 2)) for x in np.linspace(cx - hw, cx + hw, 30)]
    foot = [(x, 0.80 - 0.10 * (1 - ((x - cx) / (hw * 0.55)) ** 2) if abs(x - cx) < hw * 0.55 else 0.80) for x in np.linspace(cx + hw * 0.55, cx - hw * 0.55, 20)]
    wall = poly(crest + [(cx + hw * 0.55, 0.80)] + foot + [(cx - hw * 0.55, 0.80)])
    S(cv, wall, hgrad('#f2f0ea', '#a8a49a', cx - hw, cx + hw), bv=0.01, gl=0.25, sh=0.35, ol=0.55)
    cv.over('#8a867c', lines([((x, 0.40), (cx + (x - cx) * 0.55, 0.80)) for x in np.linspace(cx - hw, cx + hw, 11)], mw(0.004, 0.0015)) * wall * 0.35)
    S(cv, line(crest, mw(0.02, 0.008)), '#e8e6e0', bv=0.004, gl=0.4, sh=0.2)
    # the gorge walls (drawn over the dam's ends)
    for side in (-1, 1):
        far = [(cx + side * 0.9, 0.22)] if ICON else [(cx + side * 0.95, 0.47), (cx + side * (hw + 0.22), 0.45), (cx + side * (hw + 0.06), 0.33)]
        pts = [(cx + side * (hw - 0.02), 0.28), (cx + side * (hw * 0.75), 0.56), (cx + side * hw * 0.52, 0.80), (cx + side * hw * 0.5, 1.02),
               (cx + side * 0.95, 1.02)] + far
        m = blob(pts)
        S(cv, m, hgrad('#a8805a', '#5a3e28', 0.0, 1.0) if side < 0 else hgrad('#8a6444', '#4a321e', 0.0, 1.0), bv=0.02, gl=0.15, sh=0.35, ol=0.5)
        tex(cv, m, 0.35, 30)
        if ICON:
            cv.over('#4a6a2a', blob([(cx + side * 0.9, 0.22), (cx + side * (hw - 0.02), 0.28), (cx + side * (hw + 0.06), 0.26), (cx + side * 0.9, 0.18)]) * 0.9)
        else:
            cv.over('#5a7a32', blob([(cx + side * (hw - 0.02), 0.29), (cx + side * (hw + 0.06), 0.325), (cx + side * (hw + 0.22), 0.44), (cx + side * 0.95, 0.465),
                                     (cx + side * 0.95, 0.44), (cx + side * (hw + 0.22), 0.42), (cx + side * (hw + 0.06), 0.30)]) * 0.9)
            for k in (0.12, 0.30, 0.48):
                pylon(cv, cx + side * (hw + k), 0.34 + k * 0.23, 0.10, col='#5a5e66')
            thin(cv, line([(cx + side * (hw + 0.12), 0.25), (cx + side * (hw + 0.30), 0.29), (cx + side * (hw + 0.48), 0.33)], 0.0015), '#3a3a40', sh=0)
    # six floodgates with white jets into the plunge pool
    pool = 0.86
    cv.over(vgrad('#5a8aa0', '#2a5a70', 0.80, 1.0), band(0.80, 1.02) * blur(rect(cx - hw * 0.56, 0.78, cx + hw * 0.56, 1.1), 0.02))
    for k in range(6):
        gx = cx + (k - 2.5) * hw * 0.16
        gy = 0.52 - 0.02 * (1 - ((gx - cx) / hw) ** 2)
        D(cv, rect(gx - 0.012, gy - 0.012, gx + 0.012, gy + 0.012), '#3a3a3a', depth=-1)
        jet = bez((gx, gy), (gx + (gx - cx) * 0.15, gy + 0.06), (gx + (gx - cx) * 0.4, pool), 14)
        m = taper(jet, mw(0.022, 0.012), mw(0.05, 0.035))
        cv.glow(m, '#ffffff', 0.015, 0.4)
        cv.over('#f4f8fa', m * 0.9)
    spray = blur(ell(cx, pool + 0.02, hw * 0.55, 0.06), 0.03)
    cv.over('#f6f8fa', spray * 0.85)
    foam(cv, ell(cx, pool + 0.05, hw * 0.45, 0.05), a=0.6)


# ===================================================================================== 5 Nuremberg Trials
@wonder('atomic', 'interior', people='none')
def hz_nuremberg_trials(cv):
    """1945-46, courtroom 600 of the Palace of Justice: wood panelling, the judges' bench before curtains, the
    interpreters' glass booth, headphones on every desk, film lights.  No flags; the dock figures are anonymous."""
    cv.fill(vgrad('#6a4a30', '#3a2618', 0.0, 0.80))
    cv.over(vgrad('#3a2a1e', '#1a120c', 0.78, 1.0), band(0.78, 1.02))
    pan = [((x, 0.0), (x, 0.80)) for x in np.arange(XMIN, XMAX, 0.08)]
    cv.over('#2a1a10', lines(pan, mw(0.006, 0.002)) * 0.6)
    cv.over('#8a6a48', lines([((XMIN, y), (XMAX, y)) for y in (0.56, 0.60)], mw(0.006, 0.002)) * 0.6)
    # tall plain curtains behind the bench
    cx = 0.5
    cw = 0.40 if ICON else 0.36
    cur = rect(cx - cw, 0.04, cx + cw, 0.56)
    folds = 0.5 + 0.5 * np.sin((XN - cx) * (60 if ICON else 90))
    cv.over(vgrad('#8a8c7a', '#5a5c4c', 0.04, 0.56), cur)
    cv.mul(cur * (1 - folds) * 0.3)
    for k in range(4 if ICON else 5):
        x0 = cx - cw + k * 2 * cw / (4 if ICON else 5)
        x1 = x0 + 2 * cw / (4 if ICON else 5)
        S(cv, ell((x0 + x1) / 2, 0.06, (x1 - x0) / 2, 0.05) * band(0.06, 9), '#7a7c6a', bv=0.01, gl=0.25, sh=0.3, ol=0.45)
    S(cv, rect(cx - cw - 0.02, 0.02, cx + cw + 0.02, 0.06), OAK, bv=0.006, gl=0.3, sh=0.3)
    cv.add('#fff4d8', blur(ell(cx, 0.45, cw * 0.9, 0.25), 0.06) * 0.18)
    # film lights
    for x in ((0.18, 0.82) if ICON else (-0.12, 0.20, 0.80, 1.12)):
        cv.glow(ell(x, 0.03, 0.03, 0.02), '#ffffff', 0.08, 0.6)
        cv.add('#fff8e0', poly([(x - 0.02, 0.03), (x + 0.02, 0.03), (x + 0.25, 0.9), (x - 0.25, 0.9)]) * 0.06)
    # the bench, judges in robes
    bt, bb = (0.56, 0.80) if ICON else (0.50, 0.66)
    if not ICON:
        # eight judges seated at the bench, facing the court: tall chair backs, robed shoulders, headphones on
        xs_ = list(np.linspace(cx - cw + 0.06, cx + cw - 0.06, 8))
        bs = 0.13
        for x in xs_:
            S(cv, union(rect(x - 0.035, bt - 0.20, x + 0.035, bt), ell(x, bt - 0.20, 0.035, 0.02)), vgrad('#5a2e1e', '#2a140c', bt - 0.22, bt), bv=0.006, gl=0.3, sh=0.35, ol=0.5)
        busts(cv, xs_, bt - 0.035, bs, ['#141418'], hats=('hair',), hatcs={'hair': '#8a8a88'}, skins=SKINS[:3], jit=0.0)
        for x in xs_:
            hx, hy, hr = x, bt - 0.035 - bs * 0.42, bs * 0.20
            cv.over('#1a1a1e', arc(hx, hy, hr * 1.05, hr * 1.1, 185, 355, 0.004))
            for k in (-1, 1):
                cv.over('#1a1a1e', ell(hx + k * hr * 0.98, hy + hr * 0.15, hr * 0.22, hr * 0.32))
    S(cv, rect(cx - cw - 0.03, bt, cx + cw + 0.03, bb), vgrad('#7a5232', '#4a2e1a', bt, bb), bv=0.008, gl=0.3, sh=0.4, ol=0.6)
    cv.over('#2a1a10', lines([((x, bt + 0.03), (x, bb - 0.02)) for x in np.linspace(cx - cw, cx + cw, 9)], mw(0.006, 0.002)) * 0.6)
    S(cv, rect(cx - cw - 0.04, bt - 0.02, cx + cw + 0.04, bt + 0.01), '#8a6040', bv=0.005, gl=0.4, sh=0.3)
    # headphones laid on the desk
    for x in ((0.32, 0.68) if ICON else (0.30, 0.70)):
        s_ = 0.07 if ICON else 0.04
        thin(cv, arc(x, bt - 0.02, s_, s_ * 0.9, 180, 360, mw(0.014, 0.005)), '#1a1a1e', sh=0.2)
        S(cv, ell(x - s_, bt - 0.02, s_ * 0.3, s_ * 0.35), '#1a1a1e', bv=0.004, gl=0.4, sh=0.2)
        S(cv, ell(x + s_, bt - 0.02, s_ * 0.3, s_ * 0.35), '#1a1a1e', bv=0.004, gl=0.4, sh=0.2)
    if ICON:
        return
    # the dock on the left: anonymous figures in two rows, white-helmeted guards behind them
    S(cv, rect(XMIN, 0.70, 0.08, 0.80), '#5a3a22', bv=0.006, sh=0.3)
    crowd(cv, -0.22, 0.04, 0.62, 0.12, ['#2a2a30', '#3a3a40', '#4a4a4c'], hats=('hair',), dim=0.25)
    crowd(cv, -0.20, 0.06, 0.70, 0.13, ['#2a2a30', '#4a4038', '#3a3a40'], hats=('hair',), dim=0.15)
    for x in (-0.20, -0.06, 0.06):
        person(cv, x, 0.60, 0.20, d=1, pose='stand', coat='#6a6a4a', legs='#4a4a34', head='helmet', headc='#f4f4f0')
    S(cv, rect(XMIN, 0.70, 0.08, 0.80), '#6a4428', bv=0.006, gl=0.3, sh=0.3, ol=0.5)
    # the interpreters' glass booth on the right
    bm = rect(0.94, 0.40, 1.24, 0.66)
    S(cv, rect(0.93, 0.62, 1.25, 0.80), '#5a3a22', bv=0.006, sh=0.3)
    crowd(cv, 0.98, 1.20, 0.60, 0.11, ['#4a4a5a', '#7a5a4a', '#3a4a3a'], hats=('hair', 'bun'))
    cv.over('#c8e0e8', bm * 0.22)
    cv.add('#ffffff', lines([((0.98, 0.42), (1.04, 0.52)), ((1.12, 0.42), (1.18, 0.52))], 0.003) * 0.5)
    thin(cv, lines([((0.94, 0.40), (1.24, 0.40)), ((0.94, 0.40), (0.94, 0.66)), ((1.09, 0.40), (1.09, 0.66))], 0.006), '#3a2a1a', sh=0)
    S(cv, rect(0.93, 0.66, 1.25, 0.80), '#6a4428', bv=0.006, gl=0.3, sh=0.3, ol=0.5)
    # counsel's tables in the foreground, backs to us
    S(cv, rect(0.12, 0.84, 0.88, 0.90), '#5a3a22', bv=0.006, gl=0.3, sh=0.3)
    crowd(cv, 0.18, 0.82, 0.95, 0.14, ['#2a2a30', '#3a3a44', '#4a3a30'], hats=('hair',), dim=0.3)


# ===================================================================================== 6 Maracana
@wonder('atomic', 'country', tod='day', horizon=0.40, ground='#8a8a86', people='none', clouds=0.3)
def hz_maracana_stadium(cv):
    """1950, Rio de Janeiro: a vast oval concrete bowl, a ring roof, the Corcovado with its statue behind."""
    rng = cv.rng
    # Corcovado and the far hills
    if not ICON:                                                                        # the Sugarloaf, far off by the sea
        cv.over(vgrad('#6ab0d8', '#3a88b8', 0.375, 0.42), rect(XL, 0.378, 0.20, 0.43))
        for (sl, c) in (([(-0.250, 0.40), (-0.232, 0.345), (-0.205, 0.318), (-0.170, 0.320), (-0.140, 0.355), (-0.125, 0.40)], '#6f8a84'), ([(-0.160, 0.40), (-0.146, 0.318), (-0.118, 0.255), (-0.082, 0.236), (-0.046, 0.262), (-0.022, 0.330), (-0.010, 0.40)], '#7f8f8a')):
            sm = KP.curve_m(sl, 6) * band(-1, 0.398)
            cv.over(c, sm)
            KS.rock_face(cv, sm, 4, a=0.9, ribs=0.9)
            cv.over('#4a7a52', sm * KS.step(0.345, 0.375, YN + 0.02 * noise(cv.rng, 30, 2)) * 0.9)
    hm = poly(KS.crest([(XL, 0.415), (-0.02, 0.398), (0.10, 0.352), (0.20, 0.350), (0.31, 0.380), (0.46, 0.352), (0.60, 0.305), (0.69, 0.232), (0.735, 0.180), (0.762, 0.166), (0.790, 0.184), (0.835, 0.238), (0.92, 0.300), (1.04, 0.332), (XR, 0.365)], 7, rough=0.10) + [(XR, 0.46), (XL, 0.46)])
    KS.woods(cv, hm, '#4c8252', mw(0.026, 0.0115), 7, grow=2.0, y0=0.28, other='#3a6c48', share=0.4)
    KS.rock_face(cv, hm, 9, a=0.95, ribs=1.15)
    cv.over('#b8d4e4', hm * KS.step(0.40, 0.20, YN) * 0.22)
    if not ICON:                                                                        # streets, trees and the crowd still streaming in
        gd = band(0.435, 1.03)
        cv.over(vgrad('#a8a69c', '#77756e', 0.435, 1.0), gd * 0.75)
        for (p0, p1, w0, w1) in (((0.06, 0.440), (-0.30, 0.640), 0.020, 0.055), ((0.95, 0.440), (1.30, 0.620), 0.020, 0.055), ((0.03, 0.900), (-0.32, 1.00), 0.060, 0.090), ((0.97, 0.900), (1.32, 1.00), 0.060, 0.090)):
            rd = KP.tube([p0, ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 + 0.01), p1], [w0, (w0 + w1) / 2, w1])
            cv.over('#5a5a5c', rd * 0.9)
            for c in ('#f2d23a', '#2a8a3a', '#f4f0e6', '#c8483a', '#2a5ab8'):
                specks(cv, rd, 60, 0.0034, c, 0.95)
        rg_ = sub(ell(0.5, 0.69, 0.715, 0.385), ell(0.5, 0.69, 0.640, 0.318)) * gd
        for c in ('#f2d23a', '#2a8a3a', '#f4f0e6', '#c8483a', '#2a5ab8', '#3a2a22'):
            specks(cv, rg_, 170, 0.0036, c, 0.95)
        r_ = np.random.default_rng(50)
        x = -0.27
        while x < 1.27:                                                                 # apartment blocks at the foot of the hills
            w_, h_ = float(r_.uniform(0.014, 0.030)), float(r_.uniform(0.018, 0.062)) * (0.55 if 0.60 < x < 0.92 else 1.0)
            c = mix(('#f4efe4', '#e6dccb', '#d9dde2', '#e9d3bd')[int(r_.integers(4))], '#b8d4e4', 0.12)
            b_ = rect(x, 0.448 - h_, x + w_, 0.450)
            S(cv, b_, hgrad(lighten(c, 0.1), darken(c, 0.22), x, x + w_), bv=0.0016, gl=0.1, sh=0.25, ol=0.3)
            cv.over('#5a6a78', lines([((x, y), (x + w_, y)) for y in np.arange(0.448 - h_ + 0.006, 0.444, 0.0066)], 0.0022) * b_ * 0.55)
            x += w_ + float(r_.uniform(0.001, 0.016))
        tr_ = [(x, y, 0.060 + 0.055 * (y - 0.45)) for x, y in ((-0.20, 0.505), (-0.13, 0.480), (-0.05, 0.468), (1.05, 0.468), (1.12, 0.485), (1.20, 0.510), (-0.22, 0.700), (-0.20, 0.775), (-0.23, 0.850), (1.21, 0.705), (1.23, 0.780), (1.20, 0.860), (0.14, 0.985), (0.24, 1.010), (0.76, 1.010), (0.86, 0.985))]
        for (x, y, s_) in tr_:
            K.tree(cv, x + 0.01 * float(r_.random()), y, s_ * 1.5, kind='palm' if r_.random() < 0.35 else 'round', leaf='#3f7f42')
    sx, sy = 0.765, 0.165
    S(cv, union(rect(sx - 0.004, sy - 0.04, sx + 0.004, sy), rect(sx - 0.02, sy - 0.035, sx + 0.02, sy - 0.029)), '#e8e4dc', bv=0.002, gl=0.3, sh=0.1, ol=0.3)
    cx, cy = 0.5, 0.66
    rx, ry = (0.46, 0.27) if ICON else (0.62, 0.30)
    # outer wall, roof ring, stands, pitch
    S(cv, ell(cx, cy + 0.03, rx, ry), vgrad('#e4e0d4', '#9a968a', cy - ry, cy + ry), bv=0.02, gl=0.25, sh=0.4, ol=0.55)
    cv.over('#6a665c', lines([((cx + rx * math.cos(a), cy + 0.03 + ry * math.sin(a)), (cx + rx * 0.93 * math.cos(a), cy + 0.03 + ry * 0.93 * math.sin(a)))
                              for a in np.linspace(0, math.pi, 22)], mw(0.006, 0.002)) * 0.6)
    S(cv, ring(cx, cy, rx * 0.95, ry * 0.92, mw(0.05, 0.03)), '#f2f0ea', bv=0.008, gl=0.4, sh=0.3, ol=0.5)
    st = ell(cx, cy + 0.01, rx * 0.88, ry * 0.82)
    cv.over(rgrad(cx, cy, rx, '#c8a83a', '#7a7a3a'), st)
    specks(cv, st, 220 if ICON else 900, mw(0.012, 0.004), '#f2d23a', 0.9)
    specks(cv, st, 150 if ICON else 600, mw(0.012, 0.004), '#2a8a3a', 0.9)
    specks(cv, st, 50 if ICON else 300, mw(0.010, 0.0035), '#f4f4f0', 0.8)
    cv.mul(sub(st, ell(cx, cy + 0.03, rx * 0.80, ry * 0.74)) * band(-9, cy) * 0.3)
    pm = ell(cx, cy + 0.03, rx * 0.56, ry * 0.50)
    cv.over('#3a8a3a', pm)
    stripes = (np.floor((XN - cx) / (rx * 0.11)) % 2 == 0).astype(float)
    cv.over('#4aa04a', pm * stripes * 0.6)
    pw, ph = rx * 0.46, ry * 0.36
    cv.over('#f4f8f0', union(lines([((cx - pw, cy + 0.03 - ph), (cx + pw, cy + 0.03 - ph)), ((cx + pw, cy + 0.03 - ph), (cx + pw, cy + 0.03 + ph)),
                                    ((cx + pw, cy + 0.03 + ph), (cx - pw, cy + 0.03 + ph)), ((cx - pw, cy + 0.03 + ph), (cx - pw, cy + 0.03 - ph)),
                                    ((cx, cy + 0.03 - ph), (cx, cy + 0.03 + ph))], mw(0.006, 0.002)),
                             ring(cx, cy + 0.03, pw * 0.18, ph * 0.3, mw(0.006, 0.002))) * 0.85)
    if not ICON:
        for (x, y, c) in ((0.40, 0.66, '#f2d23a'), (0.46, 0.70, '#2a6ac8'), (0.56, 0.64, '#f2d23a'), (0.60, 0.71, '#2a6ac8'), (0.52, 0.68, '#f4f4f0')):
            S(cv, ell(x, y, 0.004, 0.007), c, bv=0.001, sh=0.2, ol=0.4)
        for _ in range(260):                                                       # confetti and paper
            x, y = randx(rng), rng.random() * 0.9
            c = ('#f2d23a', '#2a8a3a', '#f4f4f0', '#2a6ac8')[int(rng.integers(4))]
            cv.over(c, rot(rect(x - 0.004, y - 0.002, x + 0.004, y + 0.002), rng.random() * 180, x, y) * 0.9)


# ===================================================================================== 7 Parkes
@wonder('atomic', 'steppe', tod='dusk', horizon=0.70, ground='#b8a050', people='none', clouds=0.15,
        sun=(1.10, 0.66, 0.04, '#ffd0a0'))
def hz_parkes_radio_telescope(cv):
    """1961, Parkes NSW: a 64 m dish on an alt-azimuth turret atop a squat concrete tower; a tripod holds the focus
    cabin; it carried the Apollo 11 television in 1969."""
    cv.over('#3a2a5a', np.clip(1 - YN / 0.40, 0, 1) * 0.5)
    K.stars(cv, 25 if ICON else 70, region=lambda x, y: y < 0.30)
    if not ICON:
        K.planet(cv, -0.10, 0.48, 0.035, 'moon')
        for x in (-0.18, -0.02, 0.86, 1.02, 1.16):
            S(cv, rect(x - 0.004, 0.84, x + 0.004, 0.90), '#5a4a34', bv=0.002, sh=0.2)
        thin(cv, lines([((XL, 0.855), (XR, 0.855)), ((XL, 0.875), (XR, 0.875))], 0.002), '#6a5a44', sh=0)
        for (x, d_) in ((-0.12, 1), (0.02, -1), (0.92, 1), (1.10, -1), (0.18, 1)):
            sheep_(cv, x, 0.94 + 0.02 * (x > 0.5), 0.05, d=d_)
    tufts(cv, cv.rng, XMIN, XMAX, 0.74, 1.0, 40 if ICON else 160, 0.03, '#d8c070')
    cx = 0.5
    tb = 0.86
    # squat concrete tower with the lit control-room windows
    tw = 0.12 if ICON else 0.10
    S(cv, rect(cx - tw, 0.58, cx + tw, tb), hgrad('#e8e4dc', '#9a968c', cx - tw, cx + tw), bv=0.01, gl=0.2, sh=0.35, ol=0.55)
    S(cv, rect(cx - tw * 1.1, 0.56, cx + tw * 1.1, 0.60), '#d8d4cc', bv=0.006, sh=0.2)
    for y in (0.66, 0.74):
        D(cv, rect(cx - tw * 0.8, y, cx + tw * 0.8, y + 0.03), '#ffd88a', depth=-1)
        cv.glow(rect(cx - tw * 0.8, y, cx + tw * 0.8, y + 0.03), '#ffc860', 0.02, 0.4)
    # turret and dish, tilted toward the sky at upper right
    S(cv, rect(cx - 0.05, 0.50, cx + 0.05, 0.57), '#c8ccd2', bv=0.006, gl=0.3, sh=0.3)
    dx, dy, r = cx, 0.36, 0.36 if ICON else 0.32
    ang = -28
    S(cv, rot(ell(dx, dy, r, r * 0.42), ang, dx, dy), rgrad(dx - r * 0.3, dy - r * 0.2, r * 1.6, '#ffffff', '#9aa0a8'), bv=r * 0.2, gl=0.6, sh=0.35, ol=0.55)
    D(cv, rot(ell(dx + r * 0.02, dy + r * 0.03, r * 0.86, r * 0.34), ang, dx, dy), '#d8dce2')
    cv.over('#9aa0a8', rot(lines([((dx + r * 0.86 * math.cos(t), dy + r * 0.34 * math.sin(t)), (dx, dy)) for t in np.linspace(0, 2 * math.pi, 13)], mw(0.004, 0.0015)), ang, dx, dy)
            * rot(ell(dx, dy, r * 0.86, r * 0.34), ang, dx, dy) * 0.5)
    a = math.radians(ang)
    fx, fy = dx - math.sin(a) * r * 0.75, dy - math.cos(a) * r * 0.75
    feet = [tp([(-0.62, 0.05)], dx, dy, r, ang)[0], tp([(0.62, -0.05)], dx, dy, r, ang)[0], tp([(0.0, 0.40)], dx, dy, r, ang)[0]]
    thin(cv, lines([(f, (fx, fy)) for f in feet], mw(0.010, 0.004)), '#c8ccd2', sh=0.15)
    S(cv, rect(fx - 0.03, fy - 0.035, fx + 0.03, fy + 0.02), '#e8e8ea', bv=0.006, gl=0.4, sh=0.25)
    S(cv, rect(fx - 0.004, fy - 0.07, fx + 0.004, fy - 0.035), '#c8ccd2', bv=0.002, sh=0.1)


# ===================================================================================== 8 Vostok 1
def r7(cv, cx, base, h, col='#e8eae6', band_='#8a8e94', flame_=True):
    """the Vostok launcher (R-7 family): a slender core, four conical strap-ons flaring at the foot, a third stage and
    a pointed payload shroud"""
    w = h * 0.055
    if flame_:
        fl = poly([(cx - w * 3.2, base), (cx + w * 3.2, base), (cx + w * 1.4, base + h * 0.45), (cx - w * 1.4, base + h * 0.45)])
        cv.glow(fl, '#ff8a2a', h * 0.12, 1.0)
        cv.over('#ffb050', blur(fl, h * 0.03) * 0.9)
        cv.over('#fff4d0', blur(poly([(cx - w * 2, base), (cx + w * 2, base), (cx, base + h * 0.3)]), h * 0.02))
    # core and upper stages
    S(cv, rect(cx - w, base - h * 0.78, cx + w, base - h * 0.02), hgrad('#ffffff', darken(col, 0.3), cx - w, cx + w), bv=w * 0.5, gl=0.4, sh=0.3, ol=0.55)
    thin(cv, lines([((cx - w * 0.8, base - h * 0.78), (cx + w * 0.8, base - h * 0.84)), ((cx + w * 0.8, base - h * 0.78), (cx - w * 0.8, base - h * 0.84))], mw(0.006, 0.0025)), '#6a6e74', sh=0)
    S(cv, rect(cx - w * 0.95, base - h * 0.94, cx + w * 0.95, base - h * 0.84), hgrad('#ffffff', darken(col, 0.3), cx - w, cx + w), bv=w * 0.4, gl=0.4, sh=0.3, ol=0.55)
    S(cv, poly([(cx - w * 1.05, base - h * 0.94), (cx + w * 1.05, base - h * 0.94), (cx + w * 0.4, base - h * 1.0), (cx, base - h * 1.04), (cx - w * 0.4, base - h * 1.0)]),
      hgrad('#ffffff', darken(col, 0.35), cx - w, cx + w), bv=w * 0.4, gl=0.5, sh=0.3, ol=0.55)
    cv.over(band_, rect(cx - w, base - h * 0.60, cx + w, base - h * 0.57) * 0.8)
    # strap-on boosters: two at the sides, one in front
    for (dx, sh_) in ((-1, 0.0), (1, 0.0), (0, 0.15)):
        bx = cx + dx * w * 1.55
        m = poly([(bx - w * 0.35, base - h * 0.62), (bx + w * 0.35, base - h * 0.62), (bx + w * 1.15, base - h * 0.06), (bx + w * 1.05, base),
                  (bx - w * 1.05, base), (bx - w * 1.15, base - h * 0.06)])
        S(cv, m, hgrad(lighten(col, 0.1), darken(col, 0.35 + sh_), bx - w * 1.1, bx + w * 1.1), bv=w * 0.4, gl=0.35, sh=0.3, ol=0.6)
        cv.over(band_, poly([(bx - w * 0.75, base - h * 0.32), (bx + w * 0.75, base - h * 0.32), (bx + w * 0.8, base - h * 0.29), (bx - w * 0.8, base - h * 0.29)]) * 0.7)


@wonder('atomic', 'steppe', tod='dawn', horizon=0.78, ground='#a89a68', people='none', clouds=0.3,
        sun=(0.12, 0.70, 0.04, '#ffe0b0'))
def hz_vostok_1(cv):
    """12 April 1961, Baikonur: the first crewed spaceflight; the ball-shaped Vostok capsule with its antennas, on a
    launcher of the R-7 family with four flared strap-on boosters."""
    cv.over('#2a4a8a', np.clip(1 - YN / 0.5, 0, 1) * 0.45)
    # launch pad: a pit and the opened support arms
    base = 0.72
    smoke(cv, 0.30, 0.82, 0.10 if ICON else 0.14, n=7, col='#e8e0d4', a=0.9, drift=(-0.10, 0.0))
    smoke(cv, 0.70, 0.82, 0.10 if ICON else 0.14, n=7, col='#e8e0d4', a=0.9, drift=(0.10, 0.0))
    if not ICON:
        smoke(cv, 0.02, 0.84, 0.12, n=6, col='#d8d0c4', a=0.8, drift=(-0.12, 0.0))
        smoke(cv, 0.98, 0.84, 0.12, n=6, col='#d8d0c4', a=0.8, drift=(0.12, 0.0))
    for side in (-1, 1):
        thin(cv, lines([((0.5 + side * 0.10, 0.86), (0.5 + side * 0.22, 0.62)), ((0.5 + side * 0.22, 0.62), (0.5 + side * 0.25, 0.86))], mw(0.016, 0.006)), '#5a5e66', sh=0.2)
    r7(cv, 0.5, base - (0.04 if not ICON else 0.0), 0.62 if ICON else 0.56)
    S(cv, rect(XL, 0.86, XR, 0.90), '#6a6458', bv=0.004, sh=0.3)
    if not ICON:
        # the inset: the capsule in orbit over the curved Earth
        ix, iy, ir = 1.02, 0.24, 0.17
        disc = ell(ix, iy, ir)
        cv.over('#02040c', disc)
        cv.over(rgrad(ix + 0.05, iy + 0.30, 0.30, '#6aa8e8', '#1a3a7a'), ell(ix + 0.05, iy + 0.36, 0.28) * disc)
        cv.add('#9ad0ff', ring(ix + 0.05, iy + 0.36, 0.28, 0.28, 0.01) * disc * 0.6)
        K.stars(cv, 12, region=lambda x, y: (x - ix) ** 2 + (y - iy) ** 2 < (ir * 0.8) ** 2 and y < iy)
        vostok_capsule(cv, ix - 0.02, iy - 0.04, 0.05)
        S(cv, ring(ix, iy, ir, ir, 0.012), '#c8ccd2', bv=0.004, gl=0.5, sh=0.4)


def vostok_capsule(cv, x, y, r):
    """the Vostok craft: a sphere with its whip antennas on the equipment module (a double cone)"""
    S(cv, poly([(x - r * 0.4, y + r * 0.8), (x + r * 0.4, y + r * 0.8), (x + r * 0.9, y + r * 1.5), (x + r * 0.4, y + r * 2.2), (x - r * 0.4, y + r * 2.2),
                (x - r * 0.9, y + r * 1.5)]), '#9aa0a8', bv=r * 0.2, gl=0.4, sh=0.3)
    S(cv, ell(x, y, r), rgrad(x - r * 0.4, y - r * 0.4, r * 1.8, '#d8dce0', '#4a4e56'), bv=r * 0.4, gl=0.5, sh=0.3)
    D(cv, ell(x + r * 0.3, y - r * 0.2, r * 0.18), '#2a3a5a')
    thin(cv, lines([((x - r * 0.2, y - r * 0.9), (x - r * 0.9, y - r * 2.0)), ((x + r * 0.3, y - r * 0.9), (x + r * 1.0, y - r * 1.9))], 0.003), '#c8ccd2', sh=0)


# ===================================================================================== 9 Hiroshima Peace Memorial
def genbaku(cv, cx, base, s):
    """the A-Bomb Dome: a ruined three-storey brick and stone hall, a taller central stair tower crowned by the bare
    steel ribs of its oval dome; empty windows, broken wall tops"""
    brick = '#8a6a52'
    w = s * 0.95
    wing = poly([(cx - w, base), (cx - w, base - s * 0.34), (cx - w * 0.8, base - s * 0.36), (cx - w * 0.62, base - s * 0.32),
                 (cx - w * 0.5, base - s * 0.40), (cx + w * 0.55, base - s * 0.40), (cx + w * 0.7, base - s * 0.30), (cx + w, base - s * 0.33), (cx + w, base)])
    S(cv, wing, vgrad('#a88a70', '#5a4636', base - s * 0.4, base), bv=0.008, gl=0.2, sh=0.35, ol=0.55)
    tex(cv, wing, 0.25, 40)
    for row, y in enumerate((base - s * 0.30, base - s * 0.19, base - s * 0.08)):
        for x in np.linspace(cx - w * 0.9, cx + w * 0.9, 9):
            if abs(x - cx) < s * 0.25:
                continue
            D(cv, rect(x - s * 0.028, y - s * 0.035, x + s * 0.028, y + s * 0.035), '#2a2018', depth=-1)
    tw = s * 0.26
    tower = poly([(cx - tw, base), (cx - tw, base - s * 0.62), (cx + tw, base - s * 0.62), (cx + tw, base)])
    S(cv, tower, hgrad('#b09478', '#5a4636', cx - tw, cx + tw), bv=0.008, gl=0.2, sh=0.35, ol=0.55)
    tex(cv, tower, 0.25, 40)
    for y in (base - s * 0.52, base - s * 0.38, base - s * 0.22):
        for x in (cx - tw * 0.5, cx + tw * 0.5):
            D(cv, rrect(x - s * 0.04, y - s * 0.05, x + s * 0.04, y + s * 0.05, s * 0.02), '#2a2018', depth=-1)
    S(cv, rect(cx - tw * 1.05, base - s * 0.66, cx + tw * 1.05, base - s * 0.62), '#9a8a78', bv=0.004, sh=0.2)
    # the dome skeleton
    dy = base - s * 0.66
    rx, ry = tw * 1.05, s * 0.34
    ribs = []
    for k in np.linspace(-1, 1, 7):
        pts = [(cx + k * rx * math.cos(t), dy - ry * math.sin(t)) for t in np.linspace(0, math.pi / 2 * 0.92, 12)]
        ribs.append(pts)
    m = Z()
    for pts in ribs:
        m = union(m, line(pts, mw(0.009, 0.003)))
    for f in (0.45,):
        m = union(m, arc(cx, dy - ry * f, rx * math.cos(math.asin(f)), ry * 0.10, 180, 360, mw(0.008, 0.003)))
    m = union(m, ring(cx, dy - ry * 0.93, rx * 0.2, ry * 0.05, mw(0.010, 0.0035)))
    thin(cv, m, '#4a4440', sh=0.15, ol=0.4)


def cranes_string(cv, x, y0, y1, s):
    cols = ('#e83a3a', '#f2a030', '#f2e040', '#4ab84a', '#3a8ad8', '#9a4ac8', '#f070a0')
    for i, y in enumerate(np.arange(y0, y1, s * 1.1)):
        c = cols[(i + int(x * 97)) % len(cols)]
        cv.over(c, poly([(x - s * 0.6, y), (x, y - s * 0.3), (x + s * 0.6, y), (x, y + s * 0.4)]))


@wonder('atomic', 'river', tod='dusk', horizon=0.62, ground='#4a6a3a', people='none', clouds=0.2,
        sun=(0.88, 0.50, 0.03, '#ffc8a0'))
def hz_hiroshima_peace_memorial(cv):
    """The Hiroshima Prefectural Industrial Promotion Hall (1915), left standing as the A-Bomb Dome beside the Motoyasu
    River; the Peace Memorial Park opposite: the saddle-shaped Cenotaph, the Flame of Peace, strings of paper cranes."""
    cv.over('#2a3a6a', np.clip(1 - YN / 0.5, 0, 1) * 0.45)
    hz = 0.62
    for x in (np.linspace(XL, XR, 26) if not ICON else np.linspace(-0.02, 1.02, 9)):
        K.tree(cv, x, hz + 0.005, 0.07 + 0.03 * ((x * 13) % 1), kind='round', leaf='#3a5a34')
    cx = 0.52 if ICON else 0.62
    genbaku(cv, cx, hz + 0.01, 0.52 if ICON else 0.36)
    # the river and its reflection
    rv = band(hz + 0.01, 0.84 if not ICON else 1.02)
    cv.over(vgrad('#6a7a98', '#3a4a6a', hz, 1.0), rv)
    cv.add('#c8a888', blur(rect(cx - 0.12, hz + 0.02, cx + 0.12, hz + 0.18), 0.02) * rv * 0.2)
    water(cv, rv, '#6a7a98', '#3a4a6a', hz, 1.0, n=12, a=0.35)
    if ICON:
        for k, x in enumerate((0.14, 0.22, 0.80, 0.88)):
            cranes_string(cv, x, 0.70 + 0.02 * k, 0.92, 0.028)
        return
    # the park bank: lawn, the Cenotaph, the Flame of Peace in its pool, the crane strings
    cv.over(vgrad('#5a7a4a', '#3a5a32', 0.84, 1.0), band(0.84, 1.02))
    S(cv, rect(XL, 0.835, XR, 0.85), '#a8a49a', bv=0.003, sh=0.2)
    cx2, cb = 0.08, 0.98
    cen = sub(ell(cx2, cb, 0.16, 0.20) * band(-9, cb), ell(cx2, cb + 0.01, 0.10, 0.13))
    cen = union(cen, poly([(cx2 - 0.19, cb - 0.12), (cx2 - 0.10, cb - 0.17), (cx2, cb - 0.205), (cx2 + 0.10, cb - 0.17), (cx2 + 0.19, cb - 0.12),
                           (cx2 + 0.17, cb - 0.10), (cx2 - 0.17, cb - 0.10)]))
    S(cv, cen, vgrad('#c8c4b8', '#7a766c', cb - 0.2, cb), bv=0.01, gl=0.3, sh=0.4, ol=0.55)
    S(cv, rect(cx2 - 0.05, cb - 0.04, cx2 + 0.05, cb), '#3a3a3e', bv=0.004, sh=0.2)
    S(cv, ell(0.52, 0.95, 0.12, 0.03), '#7a8aa0', bv=0.004, gl=0.5, sh=0.2, depth=-1)
    S(cv, union(rect(0.48, 0.90, 0.56, 0.94), rect(0.46, 0.89, 0.50, 0.92), rect(0.54, 0.89, 0.58, 0.92)), '#a8a49a', bv=0.004, sh=0.3)
    K.flame(cv, 0.52, 0.895, 0.05)
    thin(cv, lines([((1.02, 0.76), (1.02, 0.98)), ((1.22, 0.76), (1.22, 0.98)), ((1.00, 0.76), (1.24, 0.76))], 0.006), '#5a4a3a', sh=0.2)
    for x in np.linspace(1.04, 1.20, 7):
        cranes_string(cv, x, 0.78, 0.96, 0.014)
    for x in np.linspace(-0.22, -0.12, 3):
        cranes_string(cv, x, 0.86, 0.98, 0.012)


# ===================================================================================== 10 Antarctic Treaty
def red_hut(cv, cx, base, w, h, col='#c83a2a', roof='#e8e4dc'):
    m = rect(cx - w / 2, base - h, cx + w / 2, base)
    S(cv, m, hgrad(lighten(col, 0.12), darken(col, 0.25), cx - w / 2, cx + w / 2), bv=0.008, gl=0.3, sh=0.35, ol=0.55)
    S(cv, union(rect(cx - w * 0.54, base - h - h * 0.12, cx + w * 0.54, base - h + h * 0.04), ell(cx, base - h - h * 0.10, w * 0.54, h * 0.14) * band(-9, base - h)),
      roof, bv=0.006, gl=0.3, sh=0.3)
    for x in (cx - w * 0.25, cx + w * 0.25):
        D(cv, rect(x - w * 0.08, base - h * 0.7, x + w * 0.08, base - h * 0.45), '#ffe8a0')
    D(cv, rect(cx - w * 0.06, base - h * 0.6, cx + w * 0.06, base), '#5a1e18', depth=-1)


def pole_ring(cv, cx, cy, rx, ry, h, n=12):
    """a ring of bare flagpoles round the striped ceremonial pole with its mirror ball"""
    pts = [(cx + rx * math.cos(t), cy + ry * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    back = [p for p in pts if p[1] <= cy]
    front = [p for p in pts if p[1] > cy]
    def poles(ps):
        for (x, y) in ps:
            sc = 0.85 + 0.3 * (y - cy + ry) / (2 * ry)
            thin(cv, line([(x, y), (x, y - h * sc)], mw(0.010, 0.003)), '#d8dce2', sh=0.2, ol=0.5)
            S(cv, ell(x, y - h * sc, mw(0.012, 0.004)), '#c8b060', bv=0.002, sh=0.1)
            i = pts.index((x, y))
            c = ('#c8322a', '#2a5fb0', '#f0c030', '#2f8a4a', '#e8742a', '#7a3a9a')[i % 6]
            c2 = ('#f4f2ea', '#f0c030', '#2a5fb0', '#f4f2ea', '#f4f2ea', '#f0c030')[(i * 5) % 6]
            fw, fh, y0 = h * 0.40 * sc, h * 0.22 * sc, y - h * sc + h * 0.03
            wave = lambda u: 0.16 * fh * math.sin(5.0 * u + i)
            us = np.linspace(0, 1, 9)
            fl = poly([(x + u * fw, y0 + wave(u) + 0.10 * fh * u) for u in us] + [(x + u * fw, y0 + fh + wave(u) - 0.06 * fh * u) for u in us[::-1]])
            S(cv, fl, c, bv=0.006, gl=0.25, sh=0.25, ol=0.45)
            st_ = (poly([(x + u * fw, y0 + fh * 0.36 + wave(u) + 0.04 * fh * u) for u in us] + [(x + u * fw, y0 + fh * 0.64 + wave(u)) for u in us[::-1]]) if i % 2
                   else rect(x + fw * 0.34, y0 - fh, x + fw * 0.66, y0 + 2 * fh))
            cv.over(c2, fl * st_ * 0.92)
            KP.folds(cv, fl, [[(x + fw * 0.30, y0 - 0.1 * fh), (x + fw * 0.28, y0 + fh * 1.1)], [(x + fw * 0.72, y0 - 0.1 * fh), (x + fw * 0.70, y0 + fh * 1.1)]], fw * 0.10, 0.35)
    poles(back)
    ph = h * 0.75
    pm = rect(cx - mw(0.022, 0.008), cy - ph, cx + mw(0.022, 0.008), cy)
    stripes = ((np.floor((YN - XN * 0.4) / mw(0.04, 0.016)) % 2) == 0).astype(float)
    S(cv, pm, '#f4f4f0', bv=0.004, gl=0.4, sh=0.3, ol=0.55)
    cv.over('#d03a2a', pm * stripes * 0.95)
    S(cv, ell(cx, cy - ph - mw(0.03, 0.012), mw(0.04, 0.014)), rgrad(cx - 0.01, cy - ph - 0.04, 0.05, '#ffffff', '#6a7a8a'), bv=0.01, gl=0.9, sh=0.3)
    poles(front)


@wonder('atomic', 'snow', tod='day', horizon=0.56, people='none', clouds=0.1, sun=(0.84, 0.48, 0.035, '#fff0d0'))
def hz_antarctic_treaty(cv):
    """Signed 1 December 1959 by the twelve nations of the International Geophysical Year: Antarctica for peace and
    science, research free to all.  The ceremonial pole and its ring of poles with pennants in plain colours."""
    cv.over('#e8f0f6', band(0.56, 1.02))
    cv.over('#c8d8e8', blur(band(0.56, 0.62), 0.02) * 0.6)
    if ICON:
        red_hut(cv, 0.30, 0.64, 0.30, 0.13)
        S(cv, rect(0.46, 0.62, 0.50, 0.66), '#e8602a', bv=0.003, sh=0.2)
        pole_ring(cv, 0.56, 0.80, 0.30, 0.09, 0.30, n=10)
        return
    # the polar plateau is flat: paint the sky down to the horizon over the setting's mountains, a low sun
    cv.over(vgrad('#2a58a0', '#a8c4e0', 0.0, 0.565), band(-1, 0.565))
    cv.glow(ell(1.18, 0.50, 0.03, 0.03), '#fff0d0', 0.10, 0.8)
    cv.over('#fffaf0', ell(1.18, 0.50, 0.028, 0.028))
    cv.over('#f6f8fb', band(0.556, 1.02))
    cv.over(vgrad('#d8e4ee', '#f6f8fb', 0.556, 0.70), band(0.556, 0.70) * 0.8)
    cv.over('#8aa4c0', band(0.552, 0.560) * 0.7)
    cv.over('#dfe8f0', lines([((XL, y), (XR, y + 0.01)) for y in (0.70, 0.78, 0.90)], 0.006) * 0.5)
    # one hut on the right, a figure by it
    red_hut(cv, 1.06, 0.66, 0.22, 0.11)
    parka(cv, 0.94, 0.70, 0.12, d=-1, pose='stand', coat='#2a5aa8')
    # the ring of bare poles round the ceremonial marker, long shadows away from the low sun
    rcx, rcy, rrx, rry, rh = 0.48, 0.80, 0.40, 0.12, 0.32
    for t in np.linspace(0, 2 * math.pi, 12, endpoint=False):
        x, y = rcx + rrx * math.cos(t), rcy + rry * math.sin(t)
        cv.over('#a8b8cc', blur(line([(x, y), (x - 0.30, y + 0.03)], 0.005), 0.002) * 0.7)
    cv.over('#a8b8cc', blur(line([(rcx, rcy), (rcx - 0.30, rcy + 0.03)], 0.010), 0.002) * 0.7)
    pole_ring(cv, rcx, rcy, rrx, rry, rh, n=12)


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_zs', procs=4)
