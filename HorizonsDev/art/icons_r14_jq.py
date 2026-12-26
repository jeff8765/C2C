"""Round 14 "Cavalcade" - thread JQ "the Proof": 5 technology icons, 10 building icons, 2 World Wonders and the capstone
(icon + splash from one scene each), of content/r14/staging/JQ/_work/art_JQ.tsv. Painter r14-art-t5, 2026-12-06.
House rule for this thread: mathematics is shown as instruments, diagrams and figures (balance, compass, polygon, lattice,
counters, chalk constructions) - never formulas, digits or letters; writing is rows of dashes.

    python icons_r14_jq.py [ids] --procs 4                                                         -> out/r14_jq/icon
    $env:PAINT_MODE='splash'; python icons_r14_jq.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r14_jq/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import lightpool, bez3                                     # noqa: F401
from icons_r11_wm import figure, tex, smoke                                      # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
INK, CHALK, BOARD = '#1e1c1e', '#eef0ea', '#24402e'


# ===================================================================================== helpers
def R(x0, y0, x1, y1):
    return rect(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))


def print_rows(cv, x0, x1, y0, y1, n, col=INK, a=0.75, w=None, off=0):
    segs = []
    for i, y in enumerate(np.linspace(y0, y1, n)):
        x, j = x0, 0
        while x < x1 - 0.01:
            L = min(x1 - x, 0.03 + 0.05 * (((i * 7 + j * 3 + off) % 5) / 4.0))
            segs.append(((x, y), (x + L, y)))
            x += L + 0.012
            j += 1
    cv.over(col, lines(segs, w or mw(0.008, 0.003)) * a)


def outline(pts, w):
    return line(list(pts) + [pts[0]], w)


def ngon(cx, cy, r, n, a0=-90.0):
    return [(cx + r * math.cos(math.radians(a0 + 360.0 * i / n)), cy + r * math.sin(math.radians(a0 + 360.0 * i / n))) for i in range(n)]


def dividers(cv, hx, hy, L, ang=0.0, spread=26, col='#c8b060'):
    """A pair of brass dividers: hinge at (hx, hy), legs of length L opening `spread` deg about direction ang (deg from
    straight down, positive = to the right)."""
    for s_ in (-1, 1):
        a = math.radians(ang + s_ * spread / 2)
        tx, ty = hx + math.sin(a) * L, hy + math.cos(a) * L
        S(cv, poly([(hx - 0.012 * math.cos(a), hy + 0.012 * math.sin(a)), (hx + 0.012 * math.cos(a), hy - 0.012 * math.sin(a)), (tx, ty)]),
          col, bv=0.006, gl=0.6, sh=0.35)
    S(cv, ell(hx, hy, 0.024), lighten(col, 0.1), bv=0.008, gl=0.7, sh=0.3)
    S(cv, R(hx - 0.008, hy - 0.06, hx + 0.008, hy - 0.02), col, bv=0.004, gl=0.6, sh=0.2)


def cube(cv, cx, cy, s, top, left, right, ol=0.5, sh=0.3):
    """An isometric cube centred at (cx, cy), edge ~s; returns (top, left, right) masks."""
    h = s * 0.5
    t = poly([(cx, cy - s), (cx + s * 0.87, cy - h), (cx, cy), (cx - s * 0.87, cy - h)])
    l_ = poly([(cx - s * 0.87, cy - h), (cx, cy), (cx, cy + s), (cx - s * 0.87, cy + h)])
    r_ = poly([(cx, cy), (cx + s * 0.87, cy - h), (cx + s * 0.87, cy + h), (cx, cy + s)])
    S(cv, union(t, l_, r_), left, bv=0.0, sh=sh, ol=ol)
    for m, c in ((t, top), (l_, left), (r_, right)):
        D(cv, m, c, bv=0.004, gl=0.3, ol=0.3)
    return t, l_, r_


def chalk(cv, m, a=0.9):
    cv.over(CHALK, m * a)


def gothic_window(cv, cx, y0, y1, w, glass='#dfe8f0', stone='#8a8a86'):
    m = union(R(cx - w / 2, y0 + w * 0.6, cx + w / 2, y1), inter(ell(cx - w * 0.25, y0 + w * 0.6, w * 0.75, w * 0.9), ell(cx + w * 0.25, y0 + w * 0.6, w * 0.75, w * 0.9)) * band(0, y0 + w * 0.6))
    S(cv, m, stone, bv=0.006, sh=0.2)
    inner = union(R(cx - w * 0.38, y0 + w * 0.65, cx + w * 0.38, y1 - 0.01), inter(ell(cx - w * 0.19, y0 + w * 0.65, w * 0.57, w * 0.75), ell(cx + w * 0.19, y0 + w * 0.65, w * 0.57, w * 0.75)) * band(0, y0 + w * 0.65))
    cv.over(vgrad(lighten(glass, 0.3), glass, y0, y1), inner)
    cv.over(stone, R(cx - 0.004, y0 + w * 0.3, cx + 0.004, y1) * inner)
    return inner


def chair(cv, x, base, s, col='#5a3a22', d=1):
    S(cv, R(x - s * 0.25, base - s * 0.55, x + s * 0.25, base - s * 0.47), col, bv=0.004, sh=0.25)
    for xx in (x - s * 0.22, x + s * 0.18):
        S(cv, R(xx, base - s * 0.5, xx + s * 0.05, base), darken(col, 0.15), bv=0.003, sh=0.2)
    bx = x - d * s * 0.22
    S(cv, R(bx - s * 0.03, base - s * 1.0, bx + s * 0.03, base - s * 0.5), col, bv=0.004, sh=0.25)
    S(cv, R(bx - s * 0.05, base - s * 1.0, bx + s * 0.05, base - s * 0.78), col, bv=0.004, sh=0.2)


def tree_autumn(cv, cx, base, s, col='#d89a30'):
    S(cv, R(cx - s * 0.05, base - s * 0.45, cx + s * 0.05, base), '#5a3a22', bv=0.006, sh=0.3)
    rng = cv.rng
    m = Z()
    for i in range(7):
        m = union(m, ell(cx + (rng.random() - 0.5) * s * 0.6, base - s * (0.55 + 0.35 * rng.random()), s * (0.22 + 0.1 * rng.random())))
    S(cv, m, vgrad(lighten(col, 0.15), darken(col, 0.25), base - s, base - s * 0.3), bv=0.03, gl=0.2, sh=0.35)


# ===================================================================================== technologies
@tech('renaissance')
def hz_tech_symbolic_algebra(cv):
    # a balance in equilibrium: the closed casket - the unknown "thing" of the cossists - against known weights
    S(cv, R(0.47, 0.30, 0.53, 0.84), '#8a6a3a', bv=0.01, gl=0.4, sh=0.35)
    S(cv, poly([(0.32, 0.88), (0.68, 0.88), (0.60, 0.82), (0.40, 0.82)]), '#6a4a26', bv=0.01, gl=0.3, sh=0.4)
    S(cv, R(0.12, 0.29, 0.88, 0.32), '#b08a4a', bv=0.006, gl=0.5, sh=0.3)
    S(cv, poly([(0.47, 0.30), (0.50, 0.20), (0.53, 0.30)]), '#b08a4a', bv=0.006, gl=0.6, sh=0.2)
    for x in (0.22, 0.78):
        cv.over('#4a3a24', lines([((x, 0.31), (x - 0.10, 0.60)), ((x, 0.31), (x + 0.10, 0.60))], mw(0.007, 0.003)))
        S(cv, union(ell(x, 0.61, 0.13, 0.03), R(x - 0.13, 0.60, x + 0.13, 0.61)), '#c89a50', bv=0.008, gl=0.6, sh=0.35)
    # the casket
    S(cv, R(0.13, 0.46, 0.31, 0.59), vgrad('#c8382a', '#7a1a14', 0.46, 0.59), bv=0.012, gl=0.5, sh=0.35)
    S(cv, union(R(0.12, 0.43, 0.32, 0.47), ell(0.22, 0.43, 0.10, 0.03) * band(0, 0.43)), '#a8281e', bv=0.01, gl=0.6, sh=0.2)
    D(cv, union(R(0.21, 0.47, 0.23, 0.53), ell(0.22, 0.52, 0.018)), '#e8c048', bv=0.003, gl=0.7)
    # the weights
    for (x, w, h) in ((0.70, 0.07, 0.10), (0.79, 0.06, 0.08), (0.865, 0.04, 0.05)):
        S(cv, R(x - w / 2, 0.59 - h, x + w / 2, 0.59), vgrad('#e8c87a', '#8a6a2a', 0.59 - h, 0.59), bv=0.01, gl=0.6, sh=0.3)
        S(cv, ell(x, 0.59 - h - 0.01, w * 0.22, 0.015), '#c8a050', bv=0.004, gl=0.6, sh=0.15)


@tech('renaissance')
def hz_tech_number_theory(cv):
    # a slate sieve: counters in a square grid, the primes glowing gold among the dimmed rest
    S(cv, rrect(0.13, 0.13, 0.87, 0.87, 0.04), '#6a4a2a', bv=0.02, gl=0.35, sh=0.45)
    cv.over(vgrad('#1e2e5a', '#0e1838', 0.16, 0.84), rrect(0.16, 0.16, 0.84, 0.84, 0.03))
    primes = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47}
    n = 7
    dim, hot = [], []
    for i in range(n * n):
        k = i + 1
        x = 0.21 + (i % n) * 0.097
        y = 0.21 + (i // n) * 0.097
        (hot if k in primes else dim).append((x, y))
    cv.over('#5a6a8a', ells([(x, y, 0.018, 0.018) for x, y in dim]) * 0.8)
    for x, y in hot:
        cv.glow(ell(x, y, 0.03), '#ffcc40', 0.02, 0.6)
        S(cv, ell(x, y, 0.032), rgrad(x - 0.01, y - 0.01, 0.05, '#fff0a0', '#d89a1a'), bv=0.012, gl=0.7, sh=0.2, ol=0.4)


@tech('industrial')
def hz_tech_set_theory(cv):
    cv.over('#06060e', ell(0.5, 0.5, 0.42) * 0.6)
    # the countable: separate silver beads on the outer ring
    for i in range(14):
        a = math.radians(i * 360 / 14 - 90)
        x, y = 0.5 + 0.34 * math.cos(a), 0.5 + 0.34 * math.sin(a)
        S(cv, ell(x, y, 0.03), rgrad(x - 0.01, y - 0.01, 0.045, '#ffffff', '#8a90a8'), bv=0.012, gl=0.7, sh=0.25, ol=0.4)
    # the continuum: points packed so close they make an unbroken glowing line
    pts = [(0.5 + 0.19 * math.cos(math.radians(t)), 0.5 + 0.19 * math.sin(math.radians(t))) for t in range(0, 361, 2)]
    m = line(pts, mw(0.03, 0.012))
    cv.glow(m, '#b070ff', 0.04, 0.9)
    cv.over('#f0e0ff', m)
    cv.over('#ffffff', ells([(x, y, 0.006, 0.006) for x, y in pts[::6]]) * 0.9)
    glowdot(cv, 0.5, 0.5, 0.02, '#d8b8ff', 0.8)


@tech('information')
def hz_tech_proof_assistants(cv):
    S(cv, rrect(0.10, 0.14, 0.90, 0.76, 0.03), '#2a2e36', bv=0.02, gl=0.4, sh=0.45)
    cv.over(vgrad('#1a2a2e', '#0e181c', 0.17, 0.73), R(0.13, 0.17, 0.87, 0.73))
    S(cv, poly([(0.40, 0.86), (0.60, 0.86), (0.56, 0.76), (0.44, 0.76)]), '#3a3e46', bv=0.01, sh=0.35)
    S(cv, R(0.30, 0.86, 0.70, 0.89), '#3a3e46', bv=0.006, sh=0.3)
    # indented lines of a proof
    ind = (0, 1, 2, 2, 1, 2, 3, 1, 0)
    segs = []
    for i, k in enumerate(ind):
        y = 0.22 + i * 0.054
        x0 = 0.17 + 0.05 * k
        segs.append(((x0, y), (x0 + 0.08 + 0.04 * (i % 3), y)))
        segs.append(((x0 + 0.14 + 0.04 * (i % 3), y), (min(0.60, x0 + 0.26 + 0.05 * (i % 2)), y)))
    cv.over('#b8e8c8', lines(segs, mw(0.014, 0.006)) * 0.85)
    # the closing check mark
    ck = line([(0.56, 0.52), (0.66, 0.64), (0.84, 0.36)], mw(0.07, 0.03))
    cv.glow(ck, '#40ff80', 0.03, 0.7)
    S(cv, ck, '#3ad870', bv=0.02, gl=0.6, sh=0.3, ol=0.5)


@tech('transhuman', field='field')
def hz_tech_automated_mathematics(cv):
    # a pyramid of glowing blocks, each bearing a figure; a robot hand sets the last one
    s = 0.085
    rows = [(0.70, 3), (0.70 - s * 1.5, 2)]
    for (y, n) in rows:
        for i in range(n):
            x = 0.5 + (i - (n - 1) / 2) * s * 1.74
            t, l_, r_ = cube(cv, x, y, s, '#9af0ff', '#2a8ab8', '#1a5a8a')
            cv.glow(t, '#5ae0ff', 0.02, 0.3)
            fig = [ring(x - s * 0.43, y + s * 0.02, s * 0.2, s * 0.24, mw(0.008, 0.003)),
                   outline([(x + s * 0.43, y - s * 0.22), (x + s * 0.65, y + s * 0.2), (x + s * 0.21, y + s * 0.26)], mw(0.008, 0.003))]
            cv.over('#d8faff', union(*fig) * 0.85)
    # the top block in the hand
    tx, ty = 0.50, 0.38
    cube(cv, tx, ty, s, '#c8faff', '#4ab8e8', '#2a7ab0')
    cv.glow(ell(tx, ty, s), '#5ae0ff', 0.04, 0.5)
    cv.over('#ffffff', R(tx - s * 0.5, ty - s * 0.7, tx + s * 0.5, ty - s * 0.3) * 0.0)
    # the hand: palm above and right, three jointed fingers gripping the block
    S(cv, rrect(0.60, 0.14, 0.82, 0.28, 0.03), '#c8ccd4', bv=0.02, gl=0.6, sh=0.4)
    limb(cv, [(0.82, 0.20), (0.96, 0.10)], mw(0.06, 0.025), '#9aa0aa')
    for (p0, p1, p2) in (((0.62, 0.25), (0.56, 0.30), (0.53, 0.33)), ((0.70, 0.27), (0.66, 0.34), (0.62, 0.40)), ((0.78, 0.27), (0.76, 0.36), (0.70, 0.42))):
        limb(cv, [p0, p1, p2], mw(0.03, 0.012), '#d8dce4')
        S(cv, ell(p1[0], p1[1], 0.016), '#5a606a', bv=0.004, sh=0.1)
    glowdot(cv, 0.71, 0.21, 0.012, '#5ae0ff', 0.9)


# ===================================================================================== buildings
@building('renaissance', 'interior', horizon=0.62)
def hz_reckoning_school(cv):
    # the slanted pupil's desk with its slate, and the reckoning table ruled in lines with brass counters
    S(cv, poly([(0.54, 0.54), (0.92, 0.54), (0.88, 0.20), (0.58, 0.24)]), '#5a3a22', bv=0.01, gl=0.25, sh=0.4)
    S(cv, poly([(0.60, 0.50), (0.87, 0.50), (0.84, 0.25), (0.62, 0.28)]), '#3a3e44', bv=0.008, gl=0.3, sh=0.2)
    cv.over(CHALK, ells([(0.66 + 0.035 * (i % 5), 0.33 + 0.045 * (i // 5), 0.008, 0.008) for i in range(13)]) * 0.8)
    cv.over(CHALK, line([(0.64, 0.46), (0.84, 0.44)], mw(0.006, 0.0025)) * 0.7)
    S(cv, poly([(0.02, 0.94), (0.98, 0.94), (0.86, 0.60), (0.14, 0.60)]), '#6a4426', bv=0.012, gl=0.2, sh=0.45)
    cloth = poly([(0.08, 0.90), (0.92, 0.90), (0.82, 0.63), (0.18, 0.63)])
    cv.over(vgrad('#2a5a3a', '#1e4a2e', 0.63, 0.90), cloth)
    ys = np.linspace(0.67, 0.86, 5)
    for y in ys:
        t = (y - 0.63) / 0.27
        cv.over('#e8e4d0', line([(0.18 - 0.10 * t, y), (0.82 + 0.10 * t, y)], mw(0.006, 0.0025)) * 0.8)
    cv.over('#e8e4d0', line([(0.50, 0.63), (0.50, 0.90)], mw(0.006, 0.0025)) * 0.8)
    jet = []
    for i, y in enumerate(ys):
        t = (y - 0.63) / 0.27
        for j in range(1 + (i * 3) % 4):
            jet.append((0.26 - 0.06 * t + j * 0.05, y))
        for j in range((i * 2 + 1) % 4):
            jet.append((0.60 + j * 0.05, y))
    for (x, y) in jet:
        S(cv, ell(x, y, 0.022, 0.014), '#e0b040', bv=0.006, gl=0.7, sh=0.3, ol=0.4)


@building('renaissance', 'interior', horizon=0.66)
def hz_cossists_study(cv):
    cv.over(vgrad('#3a2a1c', '#1e140c', 0.0, 0.66), R(XL, 0.0, XR, 0.66))
    S(cv, R(-0.1, 0.66, 1.1, 0.72), '#5a3a20', bv=0.008, gl=0.2, sh=0.3)
    cv.over('#24180e', R(-0.1, 0.72, 1.1, 1.0))
    # the candle and its light
    lightpool(cv, 0.18, 0.56, 0.6, '#ffc060', 0.45)
    S(cv, R(0.15, 0.40, 0.21, 0.66), '#f2e8d0', bv=0.008, gl=0.3, sh=0.3)
    S(cv, ell(0.18, 0.66, 0.07, 0.015), '#c09040', bv=0.004, sh=0.2)
    cv.glow(ell(0.18, 0.33, 0.06, 0.09), '#ffcc50', 0.06, 1.0)
    S(cv, poly([(0.18, 0.27), (0.20, 0.35), (0.18, 0.39), (0.16, 0.35)]), '#fff0a0', bv=0.004, gl=0.9, sh=0.0, ol=0.2)
    # the open book: a square completed by its gnomon on the left, a cube cut into its parts on the right
    S(cv, poly([(0.28, 0.76), (0.96, 0.76), (0.94, 0.40), (0.30, 0.40)]), '#6a3a1e', bv=0.01, gl=0.3, sh=0.5)
    L = poly([(0.62, 0.45), (0.32, 0.42), (0.32, 0.72), (0.62, 0.74)])
    Rp = poly([(0.62, 0.45), (0.92, 0.42), (0.92, 0.72), (0.62, 0.74)])
    S(cv, union(L, Rp), '#f0e2c0', bv=0.006, gl=0.1, sh=0.2)
    cv.add('#ffd080', union(L, Rp) * np.clip((0.9 - XN) / 0.6, 0, 1) * 0.25)
    cv.mul(blur(R(0.60, 0.44, 0.64, 0.74), 0.01), 0.4)
    cv.over('#c8a870', R(0.36, 0.48, 0.52, 0.64) * 0.8)
    cv.over('#8a3020', union(R(0.36, 0.48, 0.52, 0.52), R(0.48, 0.48, 0.52, 0.64)) * 0.75)
    cv.over(INK, union(outline([(0.36, 0.48), (0.52, 0.48), (0.52, 0.64), (0.36, 0.64)], mw(0.006, 0.0025)),
                       line([(0.36, 0.52), (0.52, 0.52)], mw(0.005, 0.002)), line([(0.48, 0.48), (0.48, 0.64)], mw(0.005, 0.002))) * 0.85)
    print_rows(cv, 0.36, 0.56, 0.67, 0.70, 2, a=0.5)
    cx, cy, s = 0.77, 0.60, 0.085
    for (p, q) in (((cx, cy), (cx, cy - s)), ((cx - s * 0.87, cy - s * 0.5), (cx, cy)), ((cx + s * 0.87, cy - s * 0.5), (cx, cy))):
        pass
    tpts = [(cx, cy - s * 1.0), (cx + s * 0.87, cy - s * 0.5), (cx, cy), (cx - s * 0.87, cy - s * 0.5)]
    cv.over('#d8b880', poly(tpts) * 0.7)
    cv.over('#b89060', poly([(cx - s * 0.87, cy - s * 0.5), (cx, cy), (cx, cy + s), (cx - s * 0.87, cy + s * 0.5)]) * 0.7)
    cv.over(INK, union(outline(tpts, mw(0.006, 0.0025)), outline([(cx - s * 0.87, cy - s * 0.5), (cx, cy), (cx, cy + s), (cx - s * 0.87, cy + s * 0.5)], mw(0.006, 0.0025)),
                       outline([(cx, cy), (cx + s * 0.87, cy - s * 0.5), (cx + s * 0.87, cy + s * 0.5), (cx, cy + s)], mw(0.006, 0.0025)),
                       line([(cx - s * 0.30, cy - s * 0.83), (cx + s * 0.57, cy - s * 0.33), (cx + s * 0.57, cy + s * 0.67)], mw(0.005, 0.002)),
                       line([(cx + s * 0.30, cy - s * 0.83), (cx - s * 0.57, cy - s * 0.33), (cx - s * 0.57, cy + s * 0.67)], mw(0.005, 0.002))) * 0.85)
    print_rows(cv, 0.68, 0.88, 0.47, 0.47, 1, a=0.5)


@building('renaissance', 'town', tod='day', horizon=0.80)
def hz_problem_challenge_board(cv):
    # the church front: dressed stone, a deep round-arched door in dark red, and the challenge nailed up beside it
    S(cv, R(0.02, 0.06, 0.98, 0.86), vgrad('#d8ccb0', '#a89a7a', 0.06, 0.86), bv=0.01, gl=0.15, sh=0.3)
    cv.over('#7a6a50', lines([((0.02, y), (0.98, y)) for y in np.arange(0.10, 0.86, 0.06)], mw(0.005, 0.002)) * 0.35)
    S(cv, union(R(0.10, 0.40, 0.50, 0.86), ell(0.30, 0.40, 0.20, 0.20) * band(0, 0.40)), '#bfb090', bv=0.012, gl=0.2, sh=0.3)
    door = union(R(0.14, 0.42, 0.46, 0.86), ell(0.30, 0.42, 0.16, 0.16) * band(0, 0.42))
    S(cv, door, vgrad('#9a2a22', '#5a1410', 0.26, 0.86), bv=0.01, gl=0.25, sh=0.2)
    cv.over('#3a0c08', lines([((x, 0.30), (x, 0.86)) for x in (0.22, 0.30, 0.38)], mw(0.006, 0.0025)) * door * 0.7)
    cv.over('#2a2a2a', ells([(x, y, 0.008, 0.008) for x in (0.18, 0.42) for y in (0.50, 0.62, 0.74)]) * 0.9)
    # the board
    S(cv, R(0.56, 0.26, 0.92, 0.70), '#c8a878', bv=0.012, gl=0.25, sh=0.45)
    cv.over('#8a6a3a', lines([((0.56, y), (0.92, y)) for y in (0.40, 0.55)], mw(0.005, 0.002)) * 0.6)
    S(cv, R(0.60, 0.30, 0.88, 0.66), '#f2e8cc', bv=0.005, gl=0.1, sh=0.25)
    for x, y in ((0.585, 0.29), (0.895, 0.29), (0.585, 0.67), (0.895, 0.67)):
        S(cv, ell(x, y, 0.01), '#3a3a3e', bv=0.003, gl=0.6, sh=0.2)
    # the questions: figures, not words
    cv.over(INK, outline([(0.64, 0.42), (0.72, 0.34), (0.74, 0.42)], mw(0.008, 0.003)) * 0.85)
    cv.over(INK, union(ring(0.81, 0.39, 0.045, 0.045, mw(0.008, 0.003)), outline(ngon(0.81, 0.39, 0.045, 3), mw(0.006, 0.0025))) * 0.85)
    cv.over(INK, union(outline([(0.64, 0.58), (0.72, 0.58), (0.72, 0.50), (0.64, 0.50)], mw(0.008, 0.003)), line([(0.64, 0.58), (0.72, 0.50)], mw(0.006, 0.0025))) * 0.85)
    cv.over('#a82a1a', union(R(0.62, 0.315, 0.86, 0.32), R(0.77, 0.52, 0.86, 0.525), R(0.77, 0.56, 0.84, 0.565), R(0.77, 0.60, 0.86, 0.605)))
    # onlookers' long shadows on the paving
    cv.mul(blur(union(poly([(0.50, 0.96), (0.56, 0.96), (0.72, 0.86), (0.68, 0.86)]), poly([(0.62, 0.98), (0.68, 0.98), (0.84, 0.86), (0.80, 0.86)])), 0.01), 0.45)


@building('renaissance', 'hall', horizon=0.70)
def hz_mathematical_tripos_hall(cv):
    cv.over(vgrad('#b8b4a8', '#8a867c', 0.0, 0.70), R(XL, 0.0, XR, 0.70))
    # tall gothic windows down the long wall, receding
    for i, (x, w, y0, y1) in enumerate(((0.14, 0.12, 0.08, 0.58), (0.34, 0.10, 0.14, 0.56), (0.51, 0.08, 0.19, 0.55), (0.65, 0.065, 0.23, 0.54), (0.77, 0.05, 0.26, 0.53))):
        inner = gothic_window(cv, x, y0, y1, w)
        cv.add('#ffffff', blur(inner, 0.01) * 0.25)
    cv.over('#7a766c', poly([(0.86, 0.0), (1.1, 0.0), (1.1, 0.80), (0.86, 0.56)]))
    # rows of examination desks receding
    for i, (y, x0, x1, h) in enumerate(((0.62, 0.50, 0.84, 0.02), (0.68, 0.36, 0.82, 0.03), (0.76, 0.20, 0.80, 0.04), (0.86, 0.04, 0.76, 0.05))):
        S(cv, R(x0, y, x1, y + h * 0.4), '#5a3a22', bv=0.004, gl=0.25, sh=0.3)
        for x in np.linspace(x0 + 0.02, x1 - 0.02, 3 + i):
            S(cv, R(x - 0.005, y + h * 0.4, x + 0.005, y + h * 1.6), '#3a2614', bv=0.002, sh=0.2)
            cv.over('#f2ecd8', R(x - 0.03 - 0.01 * i, y - 0.004, x + 0.01, y + 0.002))
    # the black gown hung over a chair
    chair(cv, 0.86, 0.98, 0.36, '#4a2e1a', d=1)
    S(cv, poly([(0.74, 0.62), (0.82, 0.60), (0.88, 0.70), (0.90, 0.96), (0.78, 0.96), (0.76, 0.76)]), '#1e1e24', bv=0.02, gl=0.3, sh=0.4)
    cv.over('#3a3a44', lines([((0.80, 0.66), (0.81, 0.94)), ((0.85, 0.70), (0.86, 0.94))], mw(0.006, 0.0025)) * 0.7)


@building('renaissance', 'interior', horizon=0.68)
def hz_academy_prize_committee(cv):
    cv.over(vgrad('#3a2e40', '#22182a', 0.0, 0.68), R(XL, 0.0, XR, 0.68))
    S(cv, R(-0.1, 0.62, 1.1, 1.0), vgrad('#6a1a1e', '#3a0e10', 0.62, 1.0), bv=0.006, sh=0.2)
    # the sealed envelope
    env = poly([(0.10, 0.80), (0.82, 0.86), (0.90, 0.48), (0.20, 0.42)])
    S(cv, env, '#f2e8cc', bv=0.01, gl=0.15, sh=0.45)
    cv.over('#c8b890', union(line([(0.20, 0.42), (0.52, 0.66), (0.90, 0.48)], mw(0.008, 0.003)), line([(0.10, 0.80), (0.44, 0.62)], mw(0.006, 0.0025)), line([(0.82, 0.86), (0.60, 0.62)], mw(0.006, 0.0025))) * 0.8)
    S(cv, star(0.52, 0.65, 0.075, 9, 0.75), '#b01a1a', bv=0.02, gl=0.6, sh=0.35)
    D(cv, ring(0.52, 0.65, 0.035, 0.035, mw(0.008, 0.003)), '#7a0e0e', bv=0.004, depth=-1)
    # the medal on its ribbon
    rib = union(poly([(0.40, 0.06), (0.50, 0.06), (0.58, 0.36), (0.50, 0.38)]), poly([(0.66, 0.06), (0.76, 0.06), (0.62, 0.38), (0.54, 0.36)]))
    S(cv, rib, vgrad('#2a4aa8', '#1a2a6a', 0.06, 0.38), bv=0.01, gl=0.4, sh=0.35)
    cv.over('#e8c048', union(line([(0.45, 0.07), (0.54, 0.37)], mw(0.008, 0.003)), line([(0.71, 0.07), (0.58, 0.37)], mw(0.008, 0.003))) * 0.8)
    S(cv, ell(0.56, 0.50, 0.15), rgrad(0.50, 0.44, 0.22, '#fff0a0', '#b8861a'), bv=0.04, gl=0.8, sh=0.5)
    D(cv, ring(0.56, 0.50, 0.12, 0.12, mw(0.01, 0.004)), '#a8761a', bv=0.004, gl=0.5)
    # a laurel wreath in relief (no face, no words)
    lv = Z()
    for k in (-1, 1):
        for i in range(6):
            a = math.radians(110 + i * 22) if k < 0 else math.radians(70 - i * 22)
            x, y = 0.56 + 0.075 * math.cos(a), 0.52 + 0.075 * math.sin(a)
            lv = union(lv, rot(ell(x, y, 0.018, 0.009), -math.degrees(a) + 90, x, y))
    D(cv, lv, '#d8a830', bv=0.004, gl=0.7, ol=0.4)
    S(cv, ell(0.56, 0.37, 0.025), '#d8a830', bv=0.006, gl=0.7, sh=0.2)


@building('industrial', 'interior', horizon=0.70)
def hz_mathematical_seminar(cv):
    cv.over(vgrad('#c8b898', '#a09070', 0.0, 0.70), R(XL, 0.0, XR, 0.70))
    # the blackboard and its chalk constructions
    S(cv, R(0.10, 0.08, 0.90, 0.48), '#6a4a2a', bv=0.01, gl=0.25, sh=0.4)
    cv.over(vgrad('#2e4a38', '#1e3426', 0.10, 0.46), R(0.12, 0.10, 0.88, 0.46))
    chalk(cv, union(ring(0.26, 0.30, 0.09, 0.09, mw(0.008, 0.003)), line([(0.24, 0.15), (0.41, 0.32)], mw(0.007, 0.003)), line([(0.26, 0.30), (0.324, 0.236)], mw(0.006, 0.0025)),
                    ell(0.324, 0.236, 0.01), ell(0.26, 0.30, 0.008)))
    chalk(cv, union(outline([(0.44, 0.40), (0.62, 0.40), (0.56, 0.16)], mw(0.008, 0.003)), line([(0.56, 0.16), (0.56, 0.40)], mw(0.006, 0.0025))))
    chalk(cv, union(line([(0.68, 0.42), (0.68, 0.14)], mw(0.007, 0.003)), line([(0.66, 0.40), (0.86, 0.40)], mw(0.007, 0.003)),
                    line(bez3((0.69, 0.38), (0.74, 0.12), (0.78, 0.40), (0.85, 0.20), 20), mw(0.008, 0.003))))
    S(cv, R(0.14, 0.47, 0.86, 0.49), '#8a6a42', bv=0.004, sh=0.2)
    # the round table with its chairs
    for x in (0.18, 0.82):
        chair(cv, x, 0.84, 0.28, '#5a3a20', d=1 if x < 0.5 else -1)
    S(cv, ell(0.50, 0.70, 0.30, 0.08), vgrad('#9a6a3a', '#6a4422', 0.62, 0.78), bv=0.02, gl=0.35, sh=0.45)
    S(cv, R(0.47, 0.75, 0.53, 0.92), '#5a3a20', bv=0.006, sh=0.3)
    S(cv, ell(0.50, 0.92, 0.12, 0.02), '#4a2e18', bv=0.004, sh=0.3)
    for x, y in ((0.40, 0.68), (0.58, 0.69)):
        S(cv, rot(R(x - 0.05, y - 0.015, x + 0.05, y + 0.015), 6, x, y), '#f2ecd8', bv=0.003, gl=0.1, sh=0.15)
    chair(cv, 0.50, 1.02, 0.30, '#5a3a20', d=1)


@building('industrial', 'hall', horizon=0.74)
def hz_mathematical_society(cv):
    cv.over(vgrad('#6a2a30', '#3e161a', 0.0, 0.74), R(XL, 0.0, XR, 0.74))
    for x in (0.22, 0.78):
        S(cv, ell(x, 0.16, 0.035), '#ffe0a0', bv=0.006, gl=0.6, sh=0.2)
        cv.glow(ell(x, 0.16, 0.05), '#ffd080', 0.05, 0.6)
        limb(cv, [(x, 0.20), (x, 0.32)], mw(0.012, 0.005), BRASS)
    # the lectern with the society's journal
    S(cv, poly([(0.40, 0.74), (0.60, 0.74), (0.56, 0.44), (0.44, 0.44)]), '#5a3a20', bv=0.012, gl=0.25, sh=0.4)
    S(cv, poly([(0.34, 0.46), (0.66, 0.46), (0.62, 0.36), (0.38, 0.36)]), '#7a4e2a', bv=0.01, gl=0.3, sh=0.35)
    S(cv, poly([(0.40, 0.42), (0.60, 0.42), (0.58, 0.30), (0.42, 0.30)]), '#8a1e2a', bv=0.008, gl=0.4, sh=0.3)
    D(cv, poly([(0.44, 0.39), (0.56, 0.39), (0.555, 0.33), (0.445, 0.33)]), '#a83a44', bv=0.003)
    S(cv, R(0.47, 0.20, 0.53, 0.30), BRASS, bv=0.004, gl=0.6, sh=0.2)
    cv.glow(ell(0.50, 0.26, 0.04, 0.02), '#ffe0a0', 0.03, 0.6)
    # rows of seats seen from behind
    for r_, (y, n, w) in enumerate(((0.70, 5, 0.12), (0.80, 5, 0.15), (0.92, 4, 0.20))):
        xs = np.linspace(0.5 - (n - 1) * w * 0.55, 0.5 + (n - 1) * w * 0.55, n)
        for x in xs:
            if r_ == 0 and abs(x - 0.5) < 0.1:
                continue
            S(cv, rrect(x - w * 0.45, y - w * 0.5, x + w * 0.45, y + 0.04, w * 0.15), vgrad('#a82a3a', '#6a1420', y - w * 0.5, y), bv=0.012, gl=0.3, sh=0.4)
            D(cv, R(x - w * 0.45, y + 0.02, x + w * 0.45, y + 0.04), BRASS, bv=0.003)


@building('industrial', 'interior', horizon=0.80)
def hz_foundations_seminar(cv):
    cv.over(vgrad('#1a2a5a', '#0c1430', 0.0, 0.80), R(XL, 0.0, XR, 0.80))
    cv.over('#4a6aa8', ells([(0.1 + 0.8 * cv.rng.random(), 0.05 + 0.4 * cv.rng.random(), 0.004, 0.004) for _ in range(20)]) * 0.6)
    S(cv, R(-0.1, 0.80, 1.1, 1.0), '#22283a', bv=0.004, sh=0.2)
    # the one pillar on its steps
    S(cv, R(0.28, 0.86, 0.72, 0.92), '#c8c0b0', bv=0.008, gl=0.25, sh=0.4)
    S(cv, R(0.33, 0.81, 0.67, 0.86), '#d8d0c0', bv=0.008, gl=0.25, sh=0.35)
    S(cv, R(0.40, 0.48, 0.60, 0.81), hgrad('#9a948a', '#f0ece2', 0.40, 0.52), bv=0.012, gl=0.3, sh=0.4)
    cv.over('#8a847a', lines([((x, 0.50), (x, 0.80)) for x in (0.44, 0.48, 0.52, 0.56)], mw(0.006, 0.0025)) * 0.6)
    S(cv, R(0.36, 0.44, 0.64, 0.49), '#e8e2d6', bv=0.008, gl=0.3, sh=0.35)
    # the floating cube of chalk figures, lit from below
    cv.glow(ell(0.50, 0.42, 0.14, 0.03), '#8ab8ff', 0.04, 0.6)
    cx, cy, s = 0.50, 0.24, 0.15
    t, l_, r_ = cube(cv, cx, cy, s, '#3a4a6a', '#2a3656', '#1e2844', ol=0.7)
    w = mw(0.007, 0.003)
    chalk(cv, outline([(cx - s * 0.7, cy + s * 0.55), (cx - s * 0.15, cy + s * 0.75), (cx - s * 0.45, cy - s * 0.05)], w) * l_)
    lat = []
    for i in range(3):
        for j in range(3):
            px, py = cx + s * (0.2 + 0.25 * i), cy - s * (0.08 + 0.12 * i) + s * (0.0 + 0.3 * j)
            lat.append((px, py, 0.008 if ICON else 0.004, 0.008 if ICON else 0.004))
    chalk(cv, union(ells(lat), lines([((cx + s * 0.2, cy - s * 0.08 + s * 0.3 * j), (cx + s * 0.7, cy - s * 0.32 + s * 0.3 * j)) for j in range(3)], w)) * r_)
    chalk(cv, ring(cx, cy - s * 0.5, s * 0.3, s * 0.15, w) * t)


@building('information', 'lab', horizon=0.86)
def hz_formal_proof_library(cv):
    cv.over(vgrad('#14203a', '#0a1222', 0.0, 0.86), R(XL, 0.0, XR, 0.86))
    # two tall racks either side of an aisle, rows of glowing cartridges with green ticks
    for (x0, x1, k) in ((0.06, 0.44, 1), (0.56, 0.94, -1)):
        S(cv, R(x0, 0.06, x1, 0.90), '#2a3450', bv=0.01, gl=0.3, sh=0.4)
        for r_ in range(6):
            y = 0.10 + r_ * 0.13
            S(cv, R(x0 + 0.015, y + 0.10, x1 - 0.015, y + 0.115), '#5a6a8a', bv=0.003, sh=0.2)
            for c in range(4):
                xa = x0 + 0.025 + c * (x1 - x0 - 0.04) / 4
                xb = xa + (x1 - x0 - 0.04) / 4 - 0.012
                S(cv, rrect(xa, y + 0.01, xb, y + 0.10, 0.008), vgrad('#1e3a6a', '#0e1e3a', y, y + 0.1), bv=0.004, gl=0.4, sh=0.15, ol=0.4)
                cv.glow(R(xa + 0.005, y + 0.02, xb - 0.005, y + 0.03), '#5ab8ff', 0.008, 0.6)
                ck = line([(xa + 0.018, y + 0.062), (xa + 0.03, y + 0.078), (xa + 0.05, y + 0.045)], mw(0.012, 0.004))
                cv.over('#40e070', ck)
    cv.add('#3a8aff', blur(R(0.46, 0.06, 0.54, 0.90), 0.03) * 0.25)


@building('transhuman', 'lab', horizon=0.80)
def hz_theorem_foundry(cv):
    cv.over(vgrad('#2a3440', '#141a22', 0.0, 0.80), R(XL, 0.0, XR, 0.80))
    S(cv, R(-0.1, 0.80, 1.1, 1.0), '#3a4450', bv=0.004, sh=0.2)
    # the white machine
    S(cv, rrect(0.06, 0.26, 0.48, 0.86, 0.04), vgrad('#fbfcfd', '#b8c2cc', 0.26, 0.86), bv=0.03, gl=0.6, sh=0.5)
    D(cv, R(0.10, 0.34, 0.44, 0.36), '#d8e0e8', bv=0.003)
    S(cv, R(0.44, 0.44, 0.50, 0.52), '#1a2028', bv=0.004, sh=0.0)
    for i in range(3):
        glowdot(cv, 0.14 + 0.05 * i, 0.30, 0.008, '#5ae0ff', 0.8)
    # the ribbon of figures flowing out and folding into a stack
    rib = bez3((0.47, 0.48), (0.70, 0.40), (0.62, 0.70), (0.80, 0.68), 30)
    m = Z()
    for i in range(len(rib) - 1):
        m = union(m, line([rib[i], rib[i + 1]], mw(0.06, 0.025)))
    cv.glow(m, '#40d8ff', 0.03, 0.7)
    cv.over('#a8f0ff', m * 0.85)
    for i, (x, y) in enumerate(rib[3:-3:4]):
        sym = [ring(x, y, 0.012, 0.012, mw(0.006, 0.0025)), regpoly(x, y, 0.014, 3, -math.pi / 2), R(x - 0.01, y - 0.01, x + 0.01, y + 0.01)][i % 3]
        cv.over('#0e3a5a', sym * 0.85)
    for i in range(6):
        y = 0.82 - i * 0.025
        S(cv, R(0.70, y, 0.94, y + 0.02), '#c8f4ff', bv=0.004, gl=0.5, sh=0.2, ol=0.4)
        cv.glow(R(0.70, y, 0.94, y + 0.02), '#40d8ff', 0.01, 0.3)


# ===================================================================================== wonders
def seventeen_gon(cv, cx, cy, r, w, col=INK, a=0.9, arcs=True):
    """The heptadecagon as a polygon, not a wheel: a pale-washed figure with bold straight edges and vertex points, its
    circumscribed circle faint, one compass arc; no diameters."""
    pts = ngon(cx, cy, r, 17)
    cv.over('#e2c47a', poly(pts) * a * 0.75)
    cv.over(col, outline(pts, w * 1.1) * a)
    if arcs:      # the compass's first step: an arc struck from one vertex through its neighbours, outside the figure
        cv.over('#8a2a1a', arc(pts[0][0], pts[0][1], r * 0.40, r * 0.40, 200, 340, w * 0.6) * a * 0.7)
    cv.over('#8a2a1a', ells([(x, y, w * 2.2, w * 2.2) for x, y in pts]) * a)


def _disq_splash(cv):
    # the plain study: a window onto grey Brunswick roofs on the left, heaped papers, inkwell and quill, a candle
    lit_x0, lit_x1 = -0.20, 0.06
    S(cv, R(lit_x0 - 0.015, 0.08, lit_x1 + 0.015, 0.56), '#5a4a3a', bv=0.006, sh=0.3)
    cv.over(vgrad('#c8d0d8', '#e8ecee', 0.10, 0.54), R(lit_x0, 0.10, lit_x1, 0.54))
    for x, w, h in ((-0.18, 0.08, 0.10), (-0.09, 0.07, 0.14), (-0.01, 0.06, 0.08)):
        cv.over('#8a8e96', union(R(x, 0.54 - h, x + w, 0.54), poly([(x - 0.005, 0.54 - h), (x + w / 2, 0.54 - h - 0.06), (x + w + 0.005, 0.54 - h)])))
    cv.over('#5a4a3a', union(R((lit_x0 + lit_x1) / 2 - 0.006, 0.10, (lit_x0 + lit_x1) / 2 + 0.006, 0.54), R(lit_x0, 0.31, lit_x1, 0.322)))
    cv.add('#e8eef4', blur(poly([(lit_x0, 0.54), (lit_x1, 0.54), (0.40, 0.92), (-0.10, 0.92)]), 0.05) * 0.15)
    rng = cv.rng
    for i in range(9):
        x, y = 0.94 + 0.24 * rng.random(), 0.64 + 0.06 * rng.random()
        S(cv, rot(R(x - 0.06, y - 0.04, x + 0.06, y + 0.04), rng.uniform(-20, 20), x, y), '#f2ead6', bv=0.003, gl=0.1, sh=0.2, ol=0.35)
        print_rows(cv, x - 0.045, x + 0.045, y - 0.02, y + 0.02, 3, a=0.35, w=0.0018)
    S(cv, R(1.02, 0.56, 1.10, 0.66), '#1a1a22', bv=0.008, gl=0.6, sh=0.3)
    quill(cv, 1.10, 0.50, 0.16, ang=60, ink=False)
    S(cv, R(-0.06, 0.48, -0.02, 0.64), '#f2e8d0', bv=0.006, sh=0.3)
    cv.glow(ell(-0.04, 0.44, 0.03, 0.04), '#ffd060', 0.04, 0.8)
    # a loose sheet with the polygon construction drawn large
    S(cv, rot(R(0.80, 0.70, 1.00, 0.86), -6, 0.9, 0.78), '#f4ecd8', bv=0.003, gl=0.1, sh=0.25)
    seventeen_gon(cv, 0.90, 0.78, 0.06, 0.0025, a=0.8, arcs=False)


@wonder('renaissance', 'interior', people='none', splash=_disq_splash, horizon=0.62)
def hz_disquisitiones_arithmeticae(cv):
    cv.over(vgrad('#8a7a62', '#5a4a38', 0.0, 0.62), R(XL, 0.0, XR, 0.62))
    S(cv, R(XL if not ICON else -0.1, 0.62, XR if not ICON else 1.1, 1.0), vgrad('#7a5232', '#4a2e1a', 0.62, 1.0), bv=0.006, gl=0.2, sh=0.3)
    sc, oy = (1.0, 0.0) if ICON else (0.62, 0.30)

    def P(x, y):
        return (0.5 + (x - 0.5) * sc, oy + y * sc)
    # the leather volume lying open
    S(cv, poly([P(0.05, 0.84), P(0.95, 0.84), P(0.93, 0.28), P(0.07, 0.28)]), '#6a4222', bv=0.014 * sc, gl=0.3, sh=0.5)
    for k in (-1, 1):
        for j in range(3):
            off = 0.012 * (3 - j)
            S(cv, poly([P(0.5, 0.34 + off), P(0.5 + k * 0.42, 0.30 + off), P(0.5 + k * 0.42, 0.78 + off), P(0.5, 0.82 + off)]), '#d8ccac' if j < 2 else '#f6efdc',
              bv=0.003, gl=0.1, sh=0.15, ol=0.35)
    # left: the Latin text, as dashes
    lx0, lx1 = P(0.13, 0)[0], P(0.44, 0)[0]
    print_rows(cv, lx0, lx1, P(0, 0.40)[1], P(0, 0.76)[1], 12, a=0.6, w=None if ICON else 0.0022)
    cv.over(INK, R(lx0, P(0, 0.355)[1], lx1, P(0, 0.365)[1]) * 0.8)
    # right: the seventeen-sided polygon inscribed in its circle, construction lines
    cx, cy = P(0.715, 0.52)
    seventeen_gon(cv, cx, cy, 0.185 * sc, mw(0.009, 0.0025))
    cv.mul(blur(R(P(0.47, 0)[0], P(0, 0.32)[1], P(0.53, 0)[0], P(0, 0.84)[1]), 0.015 * sc), 0.35)
    # the compass lying along the foot of the page
    dividers(cv, P(0.94, 0.86)[0], P(0, 0.86)[1], 0.30 * sc, ang=-78, spread=18)


FULD_BRICK, FULD_ROOF, FULD_WHITE, FULD_GLASS = ('#8e3e2e', '#6e3024'), '#5e7a74', '#f4f2ec', '#2a3442'


def fuld_block(cv, x0, x1, top, base, roof_h=0.08, dormers=True, chimneys=True, colonnade=True):
    """One brick block of Fuld Hall (after the Commons photographs of its front, 2023): dark red brick, a green-grey
    standing-seam hipped roof with dormers, tall white-framed sash windows, a white colonnade along the ground floor."""
    S(cv, R(x0, top, x1, base), vgrad(FULD_BRICK[0], FULD_BRICK[1], top, base), bv=0.008, gl=0.12, sh=0.35)
    cv.over('#4a1a12', lines([((x0, y), (x1, y)) for y in np.arange(top + 0.012, base, 0.016)], mw(0.003, 0.0012)) * R(x0, top, x1, base) * 0.25)
    roof = poly([(x0 - 0.01, top + 0.004), (x1 + 0.01, top + 0.004), (x1 - roof_h * 0.6, top - roof_h), (x0 + roof_h * 0.6, top - roof_h)])
    S(cv, roof, vgrad(lighten(FULD_ROOF, 0.12), darken(FULD_ROOF, 0.2), top - roof_h, top), bv=0.008, gl=0.3, sh=0.3)
    cv.over(darken(FULD_ROOF, 0.3), lines([((x, top - roof_h), (x, top)) for x in np.arange(x0 + 0.01, x1, 0.016)], mw(0.003, 0.0012)) * roof * 0.4)
    if chimneys:
        for x in (x0 + 0.03, x1 - 0.06):
            S(cv, R(x, top - roof_h - 0.05, x + 0.03, top - roof_h * 0.4), FULD_BRICK[0], bv=0.004, sh=0.2)
    xs = np.arange(x0 + 0.035, x1 - 0.02, 0.055)
    if dormers:
        for x in xs[1::2]:
            S(cv, union(R(x - 0.014, top - roof_h * 0.75, x + 0.014, top - 0.01), poly([(x - 0.018, top - roof_h * 0.75), (x, top - roof_h - 0.01), (x + 0.018, top - roof_h * 0.75)])),
              FULD_WHITE, bv=0.003, sh=0.2)
            D(cv, R(x - 0.008, top - roof_h * 0.68, x + 0.008, top - 0.016), FULD_GLASS, bv=0.001)
    rows = np.arange(top + 0.03, base - (0.10 if colonnade else 0.04), 0.085)
    for x in xs:
        for y in rows:
            S(cv, R(x - 0.014, y, x + 0.014, y + 0.06), FULD_WHITE, bv=0.002, sh=0.15, ol=0.35)
            D(cv, R(x - 0.009, y + 0.005, x + 0.009, y + 0.055), FULD_GLASS, bv=0.001, ol=0.1)
            cv.over(FULD_WHITE, R(x - 0.009, y + 0.029, x + 0.009, y + 0.032))
    if colonnade:
        cv.over('#3a2a24', R(x0, base - 0.08, x1, base))
        S(cv, R(x0, base - 0.088, x1, base - 0.074), FULD_WHITE, bv=0.003, gl=0.3, sh=0.2)
        for x in np.arange(x0 + 0.015, x1, 0.05):
            S(cv, R(x - 0.007, base - 0.074, x + 0.007, base), FULD_WHITE, bv=0.003, gl=0.4, sh=0.2)


def _ias_splash(cv):
    # the end wings stepping back to both sides, trees, the lawn and its path
    fuld_block(cv, -0.20, 0.035, 0.52, 0.86, roof_h=0.07, chimneys=True)
    fuld_block(cv, 0.965, 1.20, 0.52, 0.86, roof_h=0.07, chimneys=True)
    cv.over('#c8bea8', R(XL, 0.86, XR, 0.885))
    for x, c, s in ((-0.24, '#d8902a', 0.40), (1.24, '#b8542a', 0.40)):
        tree_autumn(cv, x, 0.90, s, c)


@wonder('industrial', 'meadow', people='none', splash=_ias_splash, tod='day', horizon=0.62, ground='#6a9a44')
def hz_institute_for_advanced_study(cv):
    # Fuld Hall (1939): the long Georgian brick front, its pedimented centre with an oculus and three arched windows,
    # and the modest white clock tower and cupola above it; a lawn in front; nobody in the picture
    fuld_block(cv, 0.04, 0.96, 0.46, 0.86, roof_h=0.08)
    # the pedimented centre pavilion
    S(cv, R(0.36, 0.40, 0.64, 0.86), vgrad('#9a4434', FULD_BRICK[1], 0.40, 0.86), bv=0.008, gl=0.12, sh=0.35)
    S(cv, poly([(0.34, 0.405), (0.50, 0.33), (0.66, 0.405)]), FULD_WHITE, bv=0.006, gl=0.3, sh=0.3)
    S(cv, poly([(0.37, 0.398), (0.50, 0.345), (0.63, 0.398)]), FULD_BRICK[0], bv=0.004, sh=0.0, ol=0.2)
    S(cv, ring(0.50, 0.375, 0.016, 0.016, mw(0.008, 0.003)), FULD_WHITE, bv=0.003, sh=0.1)
    for x in (0.42, 0.50, 0.58):
        S(cv, union(R(x - 0.022, 0.44, x + 0.022, 0.50), ell(x, 0.44, 0.022) * band(0, 0.44)), FULD_WHITE, bv=0.003, sh=0.15)
        D(cv, union(R(x - 0.015, 0.445, x + 0.015, 0.495), ell(x, 0.445, 0.015) * band(0, 0.445)), FULD_GLASS, bv=0.001)
        for y in (0.53, 0.62, 0.71):
            S(cv, R(x - 0.018, y, x + 0.018, y + 0.065), FULD_WHITE, bv=0.002, sh=0.15, ol=0.35)
            D(cv, R(x - 0.012, y + 0.005, x + 0.012, y + 0.06), FULD_GLASS, bv=0.001, ol=0.1)
    # the doorway
    S(cv, R(0.465, 0.78, 0.535, 0.86), FULD_WHITE, bv=0.004, gl=0.3, sh=0.3)
    S(cv, ell(0.50, 0.78, 0.04, 0.02) * band(0, 0.78), FULD_WHITE, bv=0.004, sh=0.2)
    D(cv, R(0.48, 0.79, 0.52, 0.86), '#3a2e28', bv=0.002)
    # the tower: white base on the roof, clock stage (a plain dial), octagonal belfry, green dome, spire and vane
    S(cv, R(0.44, 0.28, 0.56, 0.335), FULD_WHITE, bv=0.006, gl=0.3, sh=0.3)
    for x in (0.435, 0.565):
        S(cv, ell(x, 0.27, 0.008, 0.012), FULD_WHITE, bv=0.003, sh=0.1)
    S(cv, R(0.455, 0.20, 0.545, 0.28), FULD_WHITE, bv=0.006, gl=0.35, sh=0.25)
    S(cv, ell(0.50, 0.24, 0.026), '#f8f8f4', bv=0.004, gl=0.4, sh=0.1, ol=0.6)
    cv.over('#2a2a2e', union(line([(0.50, 0.24), (0.50, 0.222)], mw(0.006, 0.002)), line([(0.50, 0.24), (0.514, 0.246)], mw(0.006, 0.002))))
    S(cv, R(0.468, 0.145, 0.532, 0.20), FULD_WHITE, bv=0.005, gl=0.35, sh=0.2)
    for x in (0.482, 0.50, 0.518):
        D(cv, union(R(x - 0.005, 0.16, x + 0.005, 0.195), ell(x, 0.16, 0.005)), '#4a5460', bv=0.001)
    S(cv, ell(0.50, 0.145, 0.034, 0.03) * band(0, 0.145), '#3e7a64', bv=0.008, gl=0.6, sh=0.2)
    limb(cv, [(0.50, 0.12), (0.50, 0.05)], mw(0.008, 0.003), '#3e6a5a')
    cv.over('#2a2a2e', line([(0.49, 0.06), (0.512, 0.06)], mw(0.005, 0.002)))
    # the lawn in front, trees to the sides (icon)
    cv.over('#c8bea8', R(XL if not ICON else 0.0, 0.86, XR if not ICON else 1.0, 0.885))
    if ICON:
        for x, c, s in ((0.03, '#c86a2a', 0.30), (0.97, '#d8902a', 0.32)):
            tree_autumn(cv, x, 0.90, s, c)


def _lodge_splash(cv):
    # the wooded valley: dark pines on rising slopes to both sides, a second wing of the house, a footpath
    for k, (x0, x1) in ((1, (XL, -0.02)), (-1, (1.02, XR))):
        S(cv, poly([(x0, 0.86), (x1, 0.86), (x1 if k > 0 else x0, 0.40)]), '#2a4a2a', bv=0.0, sh=0.0, ol=0.0)
        for x in np.arange(x0 + 0.02, x1, 0.05):
            hh = 0.18 + 0.08 * cv.rng.random()
            K.tree(cv, x, 0.84 + 0.02 * cv.rng.random(), hh, kind='pine', leaf='#1e3a22')
    house(cv, 1.12, 0.86, 0.16, 0.14, wall='#4a3424', roof='hip', roofc='#3a2c24', windows='rows', winc='#ffd880', lit=True)


@wonder('industrial', 'forest', national=True, people='none', splash=_lodge_splash, tod='dusk', horizon=0.62)
def hz_capstone_proof(cv):
    # the dark timber lodge in its clearing: a great hipped roof, lit windows, a blackboard glimpsed inside
    S(cv, R(-0.1 if not ICON else 0.0, 0.84, 1.1 if not ICON else 1.0, 1.0), '#3a5a2e', bv=0.0, sh=0.0, ol=0.0)
    S(cv, R(0.12, 0.50, 0.88, 0.86), vgrad('#5a3e28', '#3a2818', 0.50, 0.86), bv=0.01, gl=0.15, sh=0.4)
    cv.over('#2a1a0e', lines([((x, 0.50), (x, 0.86)) for x in np.arange(0.13, 0.88, 0.025)], mw(0.004, 0.0015)) * R(0.12, 0.50, 0.88, 0.86) * 0.45)
    S(cv, poly([(0.04, 0.54), (0.96, 0.54), (0.74, 0.20), (0.26, 0.20)]), vgrad('#5a4a42', '#2e2420', 0.20, 0.54), bv=0.016, gl=0.2, sh=0.4)
    S(cv, union(R(0.44, 0.30, 0.56, 0.42), poly([(0.42, 0.31), (0.50, 0.25), (0.58, 0.31)])), '#4a3424', bv=0.006, sh=0.2)
    cv.over('#ffd880', R(0.465, 0.33, 0.535, 0.40))
    wins = [(0.18, 0.60), (0.30, 0.60), (0.62, 0.60), (0.74, 0.60), (0.18, 0.72), (0.74, 0.72)]
    for (x, y) in wins:
        S(cv, R(x - 0.005, y - 0.005, x + 0.085, y + 0.075), '#efe6d6', bv=0.004, sh=0.2)
        cv.over(vgrad('#ffe8a0', '#ffc060', y, y + 0.07), R(x, y, x + 0.08, y + 0.07))
        cv.over('#7a5a3a', union(R(x + 0.038, y, x + 0.042, y + 0.07), R(x, y + 0.033, x + 0.08, y + 0.037)))
        cv.glow(R(x, y, x + 0.08, y + 0.07), '#ffb040', 0.03, 0.35)
    # the big room window: blackboard dense with chalk, lamp light
    S(cv, R(0.40, 0.58, 0.60, 0.80), '#efe6d6', bv=0.006, sh=0.25)
    cv.over('#ffe0a0', R(0.41, 0.59, 0.59, 0.79))
    cv.over('#234030', R(0.43, 0.61, 0.57, 0.71))
    chalk(cv, union(ring(0.47, 0.66, 0.02, 0.02, mw(0.006, 0.002)), line([(0.50, 0.69), (0.55, 0.63)], mw(0.006, 0.002)),
                    line(bez3((0.44, 0.69), (0.48, 0.62), (0.52, 0.70), (0.56, 0.66), 12), mw(0.005, 0.002))), 0.85)
    cv.over('#5a3a22', R(0.41, 0.73, 0.59, 0.75))
    cv.over('#3a2818', ells([(x, 0.73, 0.012, 0.014) for x in (0.45, 0.50, 0.55)]))
    cv.glow(R(0.41, 0.59, 0.59, 0.79), '#ffb040', 0.04, 0.4)
    S(cv, R(0.34, 0.76, 0.38, 0.86), '#2a1a0e', bv=0.004, sh=0.2)
    if ICON:
        for x, s in ((0.06, 0.30), (0.94, 0.32)):
            K.tree(cv, x, 0.88, s, kind='pine', leaf='#1e3a22')


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_jq', procs=4)
