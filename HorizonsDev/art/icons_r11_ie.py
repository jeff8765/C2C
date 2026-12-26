"""Round 11 "Grandeur" - batch IE: 13 civics of live categories (Welfare, Currency, Workforce, Immigration,
Agriculture, Garbage, Foreign Policy, Justice, Purpose) and the five new LANGUAGE rungs, painter r11-art-e1.

Like the pack's earlier civics of these categories (icons_r7_ti), each icon is one bold object on a plain ground of its
own colour, copper frame. The Language rungs follow the pack's Language icons (books, quills, speech bubbles on plain
grounds). New motifs here (also used by icons_r11_id): padlock, anchor, gavel, bubble, ingot, seedling.

    python icons_r11_ie.py [ids] [--procs 4]      -> art/out/r11_ie/
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r11_ia import family_kinds, porthole, clasp, pointed_arch   # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
fam, civic_on = family_kinds(civic)
IRON = '#5a5e66'


# ===================================================================================== motifs (motif signature)
def padlock(cv, cx, cy, s, body='#c89a3a', shackle='#a8aeb6', open_=False, broken=False):
    lift = s * 0.14 if open_ else 0.0
    sy = cy - s * 0.06 - lift
    sh_m = arc(cx, sy, s * 0.2, s * 0.26, 180, 360, s * 0.085)
    legL = rect(cx - s * 0.2 - s * 0.042, sy, cx - s * 0.2 + s * 0.042, cy + (0.0 if not open_ else -s * 0.10))
    legR = rect(cx + s * 0.2 - s * 0.042, sy, cx + s * 0.2 + s * 0.042, cy + s * 0.02)
    if broken:
        sh_m = sub(sh_m, rect(cx - s * 0.06, sy - s * 0.4, cx + s * 0.0, sy))
        sh_m = union(rot(sh_m * (XN < cx - s * 0.03), 25, cx - s * 0.2, sy), sh_m * (XN >= cx - s * 0.03))
        legL = rot(legL, 25, cx - s * 0.2, sy)
    S(cv, union(sh_m, legL, legR), shackle, bv=0.012, gl=0.8, sh=0.4)
    b = rrect(cx - s * 0.32, cy - s * 0.02, cx + s * 0.32, cy + s * 0.44, s * 0.06)
    S(cv, b, vgrad(lighten(body, 0.2), darken(body, 0.3), cy, cy + s * 0.44), bv=0.025, gl=0.6, sh=0.45)
    D(cv, union(ell(cx, cy + s * 0.17, s * 0.05), poly([(cx - s * 0.03, cy + s * 0.18), (cx + s * 0.03, cy + s * 0.18), (cx + s * 0.045, cy + s * 0.32), (cx - s * 0.045, cy + s * 0.32)])), '#1a1210', depth=-1)


def anchor(cv, cx, cy, s, col=IRON):
    m = union(rect(cx - s * 0.045, cy - s * 0.34, cx + s * 0.045, cy + s * 0.38),
              ring(cx, cy - s * 0.42, s * 0.08, s * 0.08, s * 0.05),
              rrect(cx - s * 0.24, cy - s * 0.27, cx + s * 0.24, cy - s * 0.21, s * 0.03),
              arc(cx, cy + s * 0.06, s * 0.34, s * 0.32, 15, 165, s * 0.075))
    for k in (-1, 1):
        x, y = cx + k * s * 0.34 * math.cos(math.radians(15)), cy + s * 0.06 + s * 0.32 * math.sin(math.radians(15))
        m = union(m, poly([(x - k * s * 0.02, y + s * 0.06), (x + k * s * 0.09, y - s * 0.12), (x + k * s * 0.04, y + s * 0.02)]))
    S(cv, m, vgrad(lighten(col, 0.25), darken(col, 0.25), cy - s * 0.5, cy + s * 0.5), bv=0.02, gl=0.6, sh=0.5)
    return m


def gavel(cv, cx, cy, s, ang=30, wood='#6a3a1e', band_=GOLD, block=False):
    if block:
        S(cv, union(ell(cx, cy + s * 0.36, s * 0.24, s * 0.06), rect(cx - s * 0.24, cy + s * 0.30, cx + s * 0.24, cy + s * 0.36), ell(cx, cy + s * 0.30, s * 0.24, s * 0.06)), darken(wood, 0.1), bv=0.012, gl=0.5, sh=0.4)
    R_ = (lambda m: rot(m, ang, cx, cy))
    S(cv, R_(rrect(cx - s * 0.035, cy - s * 0.02, cx + s * 0.035, cy + s * 0.5, s * 0.03)), lighten(wood, 0.1), bv=0.01, gl=0.5, sh=0.4)
    hd = R_(rrect(cx - s * 0.26, cy - s * 0.16, cx + s * 0.26, cy + s * 0.02, s * 0.05))
    S(cv, hd, vgrad(lighten(wood, 0.2), darken(wood, 0.25), cy - s * 0.2, cy + s * 0.05), bv=0.025, gl=0.6, sh=0.45)
    D(cv, R_(union(rect(cx - s * 0.15, cy - s * 0.16, cx - s * 0.12, cy + s * 0.02), rect(cx + s * 0.12, cy - s * 0.16, cx + s * 0.15, cy + s * 0.02))), band_, gl=0.7)


def bubble(cv, cx, cy, rx, ry, tail=(-1, 1), col='#ffffff', lines_=None, ink='#3a4a6a'):
    tx, ty = tail
    m = union(ell(cx, cy, rx, ry), poly([(cx + tx * rx * 0.25, cy + ty * ry * 0.5), (cx + tx * rx * 1.05, cy + ty * ry * 1.35), (cx + tx * rx * 0.65, cy + ty * ry * 0.35)]))
    S(cv, m, vgrad(lighten(col, 0.15), darken(col, 0.12), cy - ry, cy + ry), bv=0.03, gl=0.5, sh=0.5, ol=0.7)
    cv.add('#ffffff', inter(arc(cx, cy, rx * 0.8, ry * 0.75, 200, 250, mw(0.018, 0.007)), m) * 0.45)
    if lines_:
        cv.over(ink, lines([((cx - rx * 0.55, cy - ry * 0.25 + i * ry * 0.4), (cx + rx * (0.55 - 0.25 * i), cy - ry * 0.25 + i * ry * 0.4)) for i in range(lines_)], mw(0.018, 0.007)) * 0.85)
    return m


def ingot(cv, cx, cy, s, col=GOLD):
    top = poly([(cx - s * 0.30, cy - s * 0.10), (cx + s * 0.30, cy - s * 0.10), (cx + s * 0.38, cy + s * 0.02), (cx - s * 0.38, cy + s * 0.02)])
    S(cv, union(top, rect(cx - s * 0.46, cy + s * 0.02, cx + s * 0.46, cy + s * 0.18)), vgrad(lighten(col, 0.3), darken(col, 0.3), cy - s * 0.1, cy + s * 0.18), bv=0.02, gl=0.9, sh=0.45)
    D(cv, top, lighten(col, 0.3), gl=0.9)


def seedling(cv, cx, base, s):
    S(cv, ell(cx, base, s * 0.42, s * 0.14) * band(-9, base + s * 0.02), vgrad('#7a5030', '#4a2e18', base - s * 0.14, base), bv=0.02, gl=0.2, sh=0.4)
    S(cv, line(bez((cx, base - s * 0.08), (cx - s * 0.02, base - s * 0.3), (cx + s * 0.01, base - s * 0.5), 10), mw(0.02, 0.008)), '#5a9a3a', bv=0.004, gl=0.4, sh=0.3)
    S(cv, X.leaf(cx - s * 0.17, base - s * 0.55, s * 0.24, 20), '#6ac04a', bv=0.02, gl=0.5, sh=0.35)
    S(cv, X.leaf(cx + s * 0.17, base - s * 0.58, s * 0.24, -20), '#5ab040', bv=0.02, gl=0.5, sh=0.35)


def robot_hand(cv, cx, cy, s, col='#b8c0c8', joint='#3a3e46', d=-1):
    """An open jointed metal hand, palm toward the viewer, fingers up (wrist at the bottom)."""
    S(cv, rect(cx - s * 0.10, cy + s * 0.18, cx + s * 0.10, cy + s * 0.46), darken(col, 0.15), bv=0.012, gl=0.6, sh=0.4)
    S(cv, rrect(cx - s * 0.2, cy - s * 0.06, cx + s * 0.2, cy + s * 0.22, s * 0.05), col, bv=0.02, gl=0.7, sh=0.45)
    for i in range(4):
        x = cx + (i - 1.5) * s * 0.1
        top = cy - s * (0.40 - abs(i - 1.5) * 0.05)
        for (y0, y1) in ((cy - s * 0.07, (cy + top) / 2), ((cy + top) / 2 - s * 0.01, top)):
            S(cv, rrect(x - s * 0.035, y1, x + s * 0.035, y0, s * 0.02), col, bv=0.01, gl=0.7, sh=0.3)
        D(cv, ell(x, (cy + top) / 2, s * 0.03), joint)
    S(cv, rot(rrect(cx - d * s * 0.18 - s * 0.03, cy - s * 0.04, cx - d * s * 0.18 + s * 0.03, cy + s * 0.18, s * 0.02), d * 35, cx - d * s * 0.18, cy + s * 0.14), col, bv=0.01, gl=0.7, sh=0.3)


def waves(cv, y, col='#6ab8e8', x0=0.14, x1=0.86, n=4, amp=0.02):
    pts = [(x, y + amp * math.sin((x - x0) / (x1 - x0) * n * 2 * math.pi)) for x in np.linspace(x0, x1, 40)]
    S(cv, line(pts, mw(0.02, 0.008)), col, bv=0.004, gl=0.5, sh=0.2)


# ===================================================================================== WELFARE / CURRENCY / WORKFORCE
@civic_on('#0a1430', '#2a4a8a')
def hz_civic_habitat_guarantee(cv):
    hand(cv, 0.5, 0.56, 0.78, skin=SKINS[1])                                                  # the protecting hand
    S(cv, rect(0.38, 0.82, 0.62, 0.92), '#4a5a7a', bv=0.01, gl=0.3, sh=0.3)
    # the clear breathing mask held before the palm, its short hose, air bubbles rising
    S(cv, line(bez((0.60, 0.62), (0.76, 0.66), (0.80, 0.50), 12), mw(0.03, 0.012)), '#a8c8d8', bv=0.008, gl=0.6, sh=0.3)
    mk = union(ell(0.47, 0.58, 0.15, 0.13), rect(0.40, 0.66, 0.54, 0.72))
    cv.over('#dff2fa', mk * 0.55)
    S(cv, ring(0.47, 0.58, 0.15, 0.13, 0.025), '#8ab8d0', bv=0.006, gl=0.8, sh=0.3)
    S(cv, rect(0.40, 0.66, 0.54, 0.72), '#9ac0d4', bv=0.006, gl=0.7, sh=0.2)
    S(cv, ell(0.47, 0.58, 0.05), '#6a8aa0', bv=0.01, gl=0.6, sh=0.2)
    cv.add('#ffffff', arc(0.45, 0.55, 0.10, 0.08, 200, 260, mw(0.014, 0.006)) * 0.8)
    for i, (x, y, r) in enumerate(((0.40, 0.34, 0.025), (0.46, 0.26, 0.03), (0.54, 0.19, 0.022), (0.36, 0.20, 0.018))):
        S(cv, ring(x, y, r, r, mw(0.012, 0.005)), '#bfe8ff', bv=0.004, gl=0.8, sh=0, ol=0.3)


@civic_on('#6a5a3a', '#f0e4c4')
def hz_civic_bretton_woods_order(cv):
    for i in range(4):                                                                       # a neat stack of banknotes
        y = 0.78 - i * 0.065
        S(cv, rect(0.20, y - 0.06, 0.80, y), vgrad('#8ac08a', '#3a7a4a', y - 0.06, y), bv=0.006, gl=0.3, sh=0.35)
        D(cv, ring(0.5, y - 0.03, 0.04, 0.022, mw(0.008, 0.003)), '#2a5a3a')
    S(cv, rect(0.44, 0.52, 0.56, 0.78), '#e8dcb0', bv=0.004, gl=0.3, sh=0.2)                     # the band
    # the chain that pegs the notes to the gold
    for i, y in enumerate((0.47, 0.41)):
        S(cv, ring(0.5, y, 0.02 if i % 2 else 0.03, 0.035 if i % 2 else 0.025, mw(0.014, 0.006)), '#9aa0a8', bv=0.004, gl=0.7, sh=0.2)
    ingot(cv, 0.5, 0.30, 0.56)
    cv.glow(ell(0.5, 0.30, 0.26, 0.08), '#fff0a0', 0.05, 0.4)


@civic_on('#6a4a2a', '#d8b880')
def hz_civic_craft_collegia(cv):
    pl = rrect(0.15, 0.17, 0.85, 0.83, 0.04)
    S(cv, pl, vgrad('#c86a48', '#8a3a24', 0.17, 0.83), bv=0.03, gl=0.3, sh=0.5)
    D(cv, sub(rrect(0.18, 0.20, 0.82, 0.80, 0.03), rrect(0.20, 0.22, 0.80, 0.78, 0.02)), '#e08a60')
    wreath(cv, 0.5, 0.32, 0.12, leaf='#6a9a4a', n=6, gap=80)
    S(cv, ell(0.5, 0.60, 0.17, 0.15), rgrad(0.45, 0.55, 0.22, '#e8a860', '#8a4a18'), bv=0.03, gl=0.4, sh=0.45)   # the round loaf
    cv.over('#6a3010', lines([((0.5 + 0.15 * math.cos(math.radians(a)), 0.60 + 0.13 * math.sin(math.radians(a))), (0.5, 0.60)) for a in range(0, 360, 45)], mw(0.008, 0.003)) * 0.5)
    S(cv, line([(0.26, 0.78), (0.72, 0.44)], mw(0.034, 0.014)), '#8a5a2a', bv=0.008, gl=0.4, sh=0.4)   # the smith's hammer
    S(cv, rot(rrect(0.62, 0.395, 0.82, 0.485, 0.015), -54, 0.72, 0.44), '#b8823a', bv=0.016, gl=0.8, sh=0.4)


@civic_on('#0a0c18', '#3a4256')
def hz_civic_teleoperated_labor(cv):
    K.planet(cv, 0.5, 0.36, 0.09, 'moon')
    cv.over('#141826', ell(0.535, 0.345, 0.082))                                              # a crescent
    for t in np.linspace(0.1, 0.9, 9):
        x = 0.26 + 0.48 * t
        y = 0.62 - 0.40 * math.sin(math.pi * t)
        glowdot(cv, x, y, 0.012, '#7af0ff', 0.9)
    # left: a hand in a sensor glove; right: the robot hand making the same gesture
    S(cv, rect(0.15, 0.78, 0.33, 0.90), '#3a4a6a', bv=0.01, gl=0.3, sh=0.3)
    hand(cv, 0.24, 0.68, 0.30, skin='#5a6272')
    cv.over('#40d8ff', ells([(0.24 + (i - 1.5) * 0.03, 0.58 - abs(i - 1.5) * 0.008, 0.008, 0.008) for i in range(4)] + [(0.24, 0.70, 0.012, 0.012)]))
    robot_hand(cv, 0.76, 0.66, 0.40)


# ===================================================================================== IMMIGRATION / AGRICULTURE / GARBAGE
@civic_on('#0e2a48', '#3a7ab0')
def hz_civic_assisted_passage(cv):
    cv.over('#5a9ad0', lines([((0.12, y), (0.88, y + 0.02)) for y in np.arange(0.18, 0.88, 0.09)], mw(0.006, 0.0025)) * 0.35)
    tk = sub(rot(rect(0.16, 0.30, 0.84, 0.70), 8, 0.5, 0.5), union(*[rot(ell(0.165, y, 0.02, 0.02), 8, 0.5, 0.5) for y in np.arange(0.32, 0.70, 0.04)]))
    S(cv, tk, vgrad('#fbf4e0', '#e0d0a8', 0.3, 0.7), bv=0.01, gl=0.2, sh=0.5)
    cv.over('#2a2a2a', rot(lines([((0.24, 0.36), (0.50, 0.36)), ((0.24, 0.62), (0.44, 0.62)), ((0.54, 0.62), (0.76, 0.62))], mw(0.008, 0.003)), 8, 0.5, 0.5) * 0.6)
    ship(cv, 0.44, 0.54, 0.34, kind='steamer', d=1, hull='#1e1e24', trim='#c8342a', funnel='#1e1e24')
    S(cv, ring(0.70, 0.44, 0.08, 0.08, mw(0.02, 0.008)), '#c8302a', bv=0.004, gl=0.2, sh=0, ol=0.2)   # the round stamp
    cv.over('#c8302a', lines([((0.65, 0.44), (0.75, 0.44)), ((0.67, 0.41), (0.73, 0.41)), ((0.67, 0.47), (0.73, 0.47))], mw(0.008, 0.003)) * 0.8)


@civic_on('#1a2a40', '#5a7aa0')
def hz_civic_points_based_immigration(cv):
    S(cv, rrect(0.12, 0.24, 0.88, 0.80, 0.03), '#7a1a22', bv=0.02, gl=0.3, sh=0.5)            # the open passport
    for pg in (rect(0.15, 0.27, 0.495, 0.77), rect(0.505, 0.27, 0.85, 0.77)):
        S(cv, pg, vgrad('#f8f0dc', '#e0d4b8', 0.27, 0.77), bv=0.006, gl=0.2, sh=0.2)
    cv.over('#a89a7a', lines([((0.20, y), (0.44, y)) for y in np.arange(0.52, 0.74, 0.045)], mw(0.008, 0.003)) * 0.7)
    S(cv, rrect(0.22, 0.31, 0.38, 0.47, 0.01), '#c8d0d8', bv=0.006, sh=0.2)                    # the photo box
    D(cv, union(ell(0.30, 0.37, 0.03, 0.035), ell(0.30, 0.46, 0.06, 0.04) * band(-9, 0.47)), '#6a7a8a')
    for i, h in enumerate((0.10, 0.17, 0.24, 0.32)):
        x = 0.55 + i * 0.07
        S(cv, rect(x, 0.72 - h, x + 0.05, 0.72), ('#3a7ab0', '#3a9a7a', '#7ab040', '#e8a030')[i], bv=0.006, gl=0.4, sh=0.3)
    star_badge(cv, 0.78, 0.33, 0.14)
    cv.glow(ell(0.78, 0.33, 0.04), '#ffe080', 0.04, 0.6)


@civic_on('#06203a', '#1a5a8a')
def hz_civic_catch_quotas(cv):
    S(cv, ring(0.5, 0.48, 0.28, 0.28, 0.05), vgrad('#e8ecf0', '#8a98a8', 0.2, 0.76), bv=0.016, gl=0.7, sh=0.45)   # the gauge ring
    D(cv, lines([((0.5 + 0.22 * math.cos(math.radians(a)), 0.48 + 0.22 * math.sin(math.radians(a))), (0.5 + 0.255 * math.cos(math.radians(a)) * (1.0 if a % 45 else 0.9), 0.48 + 0.255 * math.sin(math.radians(a)) * (1.0 if a % 45 else 0.9))) for a in range(0, 360, 15)], mw(0.008, 0.003)), '#f0f4f8')
    S(cv, arc(0.5, 0.48, 0.28, 0.28, 300, 350, 0.05), '#e8483a', bv=0.01, gl=0.5, sh=0)          # the limit mark
    fish(cv, 0.5, 0.48, 0.56, col='#a8bcc8', belly='#f0f4f6', d=1, kind='herring')
    waves(cv, 0.84, '#5ab0d8')
    waves(cv, 0.88, '#3a8ab8', x0=0.2, x1=0.8)


@civic_on('#8a8e94', '#eceef2')
def hz_civic_producer_responsibility(cv):
    S(cv, rect(0.26, 0.42, 0.66, 0.82), vgrad('#c8965a', '#9a6a3a', 0.42, 0.82), bv=0.012, gl=0.2, sh=0.5)
    S(cv, poly([(0.66, 0.42), (0.76, 0.34), (0.76, 0.74), (0.66, 0.82)]), '#8a5a30', bv=0.01, gl=0.2, sh=0.3)
    S(cv, poly([(0.26, 0.42), (0.66, 0.42), (0.76, 0.34), (0.36, 0.34)]), '#dcae70', bv=0.008, gl=0.2, sh=0)
    D(cv, rect(0.42, 0.42, 0.50, 0.82), '#e8d0a0')
    # the arrow leaving the box, looping round and pointing back in
    loop = [(0.66, 0.60), (0.80, 0.62), (0.88, 0.46), (0.80, 0.26), (0.58, 0.18), (0.36, 0.22), (0.24, 0.30)]
    pts = bez(loop[0], (0.92, 0.66), (0.86, 0.32), 10) + bez((0.86, 0.32), (0.66, 0.08), (0.34, 0.24), 12)[1:]
    m = line(pts, mw(0.05, 0.02))
    m = union(m, poly([(0.36, 0.38), (0.24, 0.30), (0.40, 0.24)]))
    S(cv, m, '#2a9a4a', bv=0.012, gl=0.5, sh=0.45)
    leaf(cv, 0.86, 0.22, 0.16, col='#5ac04a', ang=20)


# ===================================================================================== FOREIGN / JUSTICE / PURPOSE
@civic_on('#0e2a5a', '#3a7ac8')
def hz_civic_proxeny(cv):
    mar = '#f4f2ea'
    S(cv, rect(0.16, 0.80, 0.84, 0.86), mar, bv=0.008, gl=0.3, sh=0.4)
    for x in (0.22, 0.36, 0.50, 0.64, 0.78):
        S(cv, rect(x - 0.03, 0.64, x + 0.03, 0.80), vgrad(mar, '#b8b4a8', 0.64, 0.80), bv=0.008, gl=0.3, sh=0.3)
    S(cv, rect(0.15, 0.60, 0.85, 0.645), mar, bv=0.008, gl=0.3, sh=0.3)
    S(cv, poly([(0.13, 0.60), (0.5, 0.46), (0.87, 0.60)]), mar, bv=0.012, gl=0.3, sh=0.4)        # the pediment
    D(cv, poly([(0.22, 0.585), (0.5, 0.49), (0.78, 0.585)]), '#c86a42')
    clasp(cv, 0.5, 0.30, 0.50, sl1='#f0ece0', sl2='#c86a42', sk1=SKINS[1], sk2=SKINS[3], rise=0.26)
    for i in range(5):                                                                        # an olive sprig
        y = 0.22 + i * 0.05
        S(cv, X.leaf(0.82 + 0.03 * (i % 2 * 2 - 1), y, 0.05, 30 if i % 2 else -30), '#6a8a3a', bv=0.01, gl=0.4, sh=0.3)
    D(cv, line([(0.82, 0.18), (0.82, 0.44)], mw(0.008, 0.003)), '#5a4a2a')


@civic_on('#6a2a10', '#f0904a')
def hz_civic_porto_franco(cv):
    waves(cv, 0.84, '#3a8ac8', n=5)
    waves(cv, 0.88, '#2a6aa8', x0=0.2, x1=0.8, n=4)
    anchor(cv, 0.46, 0.50, 0.70)
    S(cv, line([(0.46, 0.15), (0.56, 0.20), (0.62, 0.30)], mw(0.014, 0.006)), '#c8a040', bv=0.004, gl=0.6, sh=0.3)   # the hook
    padlock(cv, 0.66, 0.38, 0.30, open_=True)


@civic_on('#3a0a0a', '#9a2a2a')
def hz_civic_habeas_corpus(cv):
    S(cv, rect(0.22, 0.30, 0.78, 0.88), '#3a2a20', bv=0.012, gl=0.2, sh=0.5)                  # door frame
    dr = rect(0.26, 0.34, 0.74, 0.88)
    S(cv, dr, vgrad('#8a5a32', '#4a2e18', 0.34, 0.88), bv=0.012, gl=0.3, sh=0.2)
    cv.over('#2a1a0e', lines([((x, 0.35), (x, 0.87)) for x in (0.38, 0.50, 0.62)], mw(0.008, 0.003)) * 0.6)
    D(cv, union(rect(0.26, 0.42, 0.74, 0.46), rect(0.26, 0.74, 0.74, 0.78)), IRON, gl=0.5)
    cv.over('#14100c', union(*[rect(x - 0.012, 0.50, x + 0.012, 0.62) for x in (0.42, 0.50, 0.58)]))  # the grille
    D(cv, sub(rect(0.38, 0.49, 0.62, 0.63), rect(0.39, 0.50, 0.61, 0.62)), IRON)
    S(cv, rrect(0.58, 0.64, 0.70, 0.74, 0.01), IRON, bv=0.01, gl=0.6, sh=0.3)                  # lock plate
    key(cv, 0.70, 0.66, 0.34, col=BRASS, ang=-80)
    scales(cv, 0.5, 0.16, 0.24, col=GOLD)
    cv.glow(ell(0.5, 0.16, 0.12, 0.06), '#ffd870', 0.05, 0.5)


@civic_on('#a88a6a', '#fbe8c8')
def hz_civic_intergenerational_justice(cv):
    for r in (0.30, 0.25, 0.20, 0.15, 0.10):
        cv.over('#c8a070', ring(0.5, 0.46, r, r, mw(0.01, 0.004)) * 0.45)
    seedling(cv, 0.38, 0.80, 0.58)
    gavel(cv, 0.68, 0.62, 0.52, ang=55)


@civic_on('#0e0e30', '#3a3a8a')
def hz_civic_spirit_of_adventure(cv):
    cr = sub(ell(0.72, 0.28, 0.13), ell(0.77, 0.25, 0.125))                                  # a thin red crescent
    cv.glow(cr, '#ff7040', 0.03, 0.6)
    S(cv, cr, vgrad('#ff9a5a', '#c8402a', 0.15, 0.41), bv=0.01, gl=0.4, sh=0.2, ol=0.3)
    pk = poly([(0.12, 0.86), (0.34, 0.54), (0.44, 0.42), (0.50, 0.30), (0.58, 0.44), (0.70, 0.56), (0.88, 0.86)])
    S(cv, pk, vgrad('#8a8aa8', '#3a3a5a', 0.3, 0.86), bv=0.02, gl=0.2, sh=0.4)
    S(cv, poly([(0.38, 0.50), (0.44, 0.42), (0.50, 0.30), (0.58, 0.44), (0.64, 0.52), (0.58, 0.50), (0.54, 0.54), (0.49, 0.48), (0.44, 0.53)]), '#f4f8fc', bv=0.012, gl=0.5, sh=0)
    # an ice axe planted on the summit
    S(cv, line([(0.50, 0.34), (0.52, 0.10)], mw(0.03, 0.012)), '#e85a2a', bv=0.006, gl=0.5, sh=0.4)
    S(cv, union(poly([(0.44, 0.11), (0.52, 0.08), (0.66, 0.12), (0.52, 0.13)]), poly([(0.45, 0.10), (0.38, 0.14), (0.45, 0.13)])), '#e8ecf2', bv=0.008, gl=0.8, sh=0.4)
    cv.glow(ell(0.52, 0.11, 0.06), '#ffd8a0', 0.04, 0.5)


# ===================================================================================== LANGUAGE (five new rungs)
@civic_on('#030620', '#1a2a6c')
def hz_civic_standard_tongue(cv):
    # a thick dictionary, open, seen from the front, with thumb-index tabs and one gilded initial block
    S(cv, poly([(0.10, 0.36), (0.50, 0.40), (0.90, 0.36), (0.92, 0.82), (0.50, 0.86), (0.08, 0.82)]), '#7a1420', bv=0.016, gl=0.3, sh=0.5)
    for k in (-1, 1):
        for j in range(4):                                                                # page block edges
            D(cv, line([(0.5 + k * 0.40, 0.78 - j * 0.012), (0.5, 0.82 - j * 0.012)], mw(0.008, 0.003)), '#e8dcc0')
        pg = poly([(0.5, 0.30), (0.5 + k * 0.40, 0.26), (0.5 + k * 0.40, 0.74), (0.5, 0.78)])
        S(cv, pg, vgrad('#fbf6e8', '#e4d8bc', 0.26, 0.78), bv=0.012, gl=0.2, sh=0.25)
        cv.over('#6a5a40', lines([((0.5 + k * 0.06, 0.40 + i * 0.05), (0.5 + k * (0.34 - 0.06 * (i % 3 == 2)), 0.37 + i * 0.05)) for i in range(7) if not (k < 0 and i < 3)], mw(0.008, 0.003)) * pg * 0.55)
    # the illuminated initial: a square gold block with a red scroll in it (an ornament, not a letter)
    S(cv, rect(0.16, 0.32, 0.30, 0.48), '#d8a830', bv=0.01, gl=0.8, sh=0.3)
    D(cv, union(arc(0.23, 0.40, 0.045, 0.05, 180, 450, mw(0.014, 0.006))), '#a81e1e')
    D(cv, ell(0.23, 0.40, 0.015), '#2a4ab0')
    for i, (y, c) in enumerate(((0.32, '#c8302a'), (0.42, '#2a6ab0'), (0.52, '#3a9a4a'), (0.62, '#d8a830'))):   # index tabs
        S(cv, rrect(0.89, y, 0.94, y + 0.07, 0.012), c, bv=0.006, gl=0.5, sh=0.3)
    S(cv, line([(0.5, 0.30), (0.52, 0.66), (0.50, 0.92)], mw(0.016, 0.007)), '#c8302a', bv=0.004, gl=0.4, sh=0.3)   # ribbon


@civic_on('#1a2228', '#4a5a66')
def hz_civic_auxiliary_language(cv):
    bubble(cv, 0.30, 0.38, 0.20, 0.15, tail=(-1, 1), col='#f8f8f4', lines_=2)
    bubble(cv, 0.70, 0.60, 0.20, 0.15, tail=(1, 1), col='#a8d0f0', lines_=2)
    cv.glow(ell(0.52, 0.50, 0.08), '#80ff90', 0.05, 0.7)
    S(cv, star(0.52, 0.50, 0.13, 5, 0.45), '#2ec84a', bv=0.02, gl=0.7, sh=0.45)


@civic_on('#121216', '#3a3a44')
def hz_civic_machine_aided_translation(cv):
    m = bubble(cv, 0.5, 0.46, 0.36, 0.27, tail=(-1, 1), col='#f4f4f0')
    # left half: rounded joined strokes; right half: upright angular strokes (two scripts, nothing readable)
    for i in range(3):
        y = 0.36 + i * 0.09
        cv.over('#2a3a6a', line([(x, y + 0.02 * math.sin(x * 60)) for x in np.linspace(0.22, 0.44, 12)], mw(0.016, 0.007)) * 0.85)
        cv.over('#7a3a10', lines([((x, y - 0.025), (x + 0.012 * ((j % 3) - 1), y + 0.025)) for j, x in enumerate(np.arange(0.56, 0.80, 0.035))] +
                                 [((0.56, y - 0.025), (0.79, y - 0.025))], mw(0.012, 0.005)) * 0.85)
    ck = line([(0.5, 0.20), (0.5, 0.32), (0.47, 0.36), (0.47, 0.48), (0.53, 0.54), (0.53, 0.64), (0.5, 0.72)], mw(0.016, 0.007))
    cv.glow(ck, '#3ab8ff', 0.03, 0.9)
    cv.over('#c8f0ff', ck)
    for (x, y) in ((0.5, 0.20), (0.47, 0.42), (0.53, 0.59), (0.5, 0.72)):
        glowdot(cv, x, y, 0.014, '#ffc040', 0.9)


@civic_on('#04183a', '#1a4a8a')
def hz_civic_interspecies_accord(cv):
    waves(cv, 0.74, '#3a8ac8', x0=0.12, x1=0.52, n=2, amp=0.012)
    # the raised tail fluke of a whale: a stalk and two broad curved lobes with a notch
    st = poly([(0.25, 0.78), (0.29, 0.44), (0.35, 0.44), (0.39, 0.78)])
    fl = sub(union(rot(ell(0.21, 0.36, 0.14, 0.055), -18, 0.21, 0.36), rot(ell(0.43, 0.36, 0.14, 0.055), 18, 0.43, 0.36), ell(0.32, 0.41, 0.06, 0.05)),
             ell(0.32, 0.32, 0.025, 0.03))
    S(cv, union(st, fl), vgrad('#6a7a8c', '#1e2a3a', 0.28, 0.78), bv=0.025, gl=0.5, sh=0.45)
    D(cv, fl * band(0.37, 0.45), '#a8b4c0')
    # a sound wave running from the fluke tip to a human ear
    pts = [(x, 0.30 + 0.07 * (x - 0.56) / 0.16 - 0.05 * math.sin((x - 0.56) * 34)) for x in np.linspace(0.56, 0.72, 30)]
    wl = line(pts, mw(0.018, 0.007))
    cv.glow(wl, '#ffe08a', 0.03, 0.8)
    cv.over('#fff2c0', wl)
    ear = union(arc(0.80, 0.42, 0.08, 0.13, 220, 470, mw(0.04, 0.016)), ell(0.79, 0.44, 0.02, 0.03))
    S(cv, ear, SKINS[1], bv=0.012, gl=0.4, sh=0.4)


@civic_on('#04040a', '#1e2030')
def hz_civic_habitat_creoles(cv):
    rng = cv.rng
    for _ in range(30):
        cv.add('#ffffff', ell(0.1 + 0.8 * rng.random(), 0.1 + 0.8 * rng.random(), mw(0.006, 0.0025)) * (0.3 + 0.6 * rng.random()))
    hb = ((0.22, 0.66, '#e8882a'), (0.50, 0.58, '#2ab8a8'), (0.78, 0.66, '#9a5ad8'))
    bpos = [(x, y - 0.27) for x, y, _ in hb]
    lm = line([(x, y) for x, y in bpos], mw(0.012, 0.005))
    cv.glow(lm, '#fff2c0', 0.02, 0.8)
    cv.over('#fff8e0', lm)
    for (x, y, col), (bx, by) in zip(hb, bpos):
        S(cv, ring(x, y, 0.11, 0.11, 0.035), vgrad('#eef0f4', '#7a8490', y - 0.12, y + 0.12), bv=0.012, gl=0.7, sh=0.4)
        S(cv, ell(x, y, 0.04), '#c8ccd2', bv=0.012, gl=0.7, sh=0.3)
        D(cv, ells([(x + 0.11 * math.cos(math.radians(a)), y + 0.11 * math.sin(math.radians(a)), 0.008, 0.008) for a in range(0, 360, 45)]), '#ffe9a0')
        bubble(cv, bx, by, 0.085, 0.065, tail=(0, 1), col=col)


if __name__ == '__main__':
    run('icons_r11_ie', ICONS, 'r11_ie', procs=4)
