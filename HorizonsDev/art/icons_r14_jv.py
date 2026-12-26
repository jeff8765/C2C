"""Round 14 "Cavalcade" - thread JV "the Ballot" (voting and elections): 6 technology icons, 10 building icons,
2 World Wonders (Kleroterion of the Athenian Agora, Doge's Palace) and the capstone Hall of the Secret Ballot (icon +
splash) of content/r14/staging/JV/_work/art_JV.tsv. Painter r14-art-t3, 2026-12-06.

Ballots, urns, booths and boxes carry no party colours, symbols or flags; "names" on sherds and registers are scratch
marks and ruled dashes, never letters. Observers wear plain light-blue vests (no emblem). The kleroterion follows the
stone in the Agora Museum (a marble stele with columns of slots and a tube at its side); the Doge's Palace its lagoon
front (two tiers of pointed arcades, the lozenge-patterned pink and white wall, the crenellation).

    python icons_r14_jv.py [ids] --procs 4                                                         -> out/r14_jv/icon
    $env:PAINT_MODE='splash'; python icons_r14_jv.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r14_jv/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import lightpool, bez3                                    # noqa: F401
from icons_r11_wm import figure, blobm, tex, specks                             # noqa: F401
from icons_r11_pa import arcade, rarch, parch                                   # noqa: F401
from icons_r11_ea import window_lit                                             # noqa: F401
from icons_r11_rl import ruled                                                  # noqa: F401
from icons_r9_charter import seal as wax                                        # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05

BRONZE = '#b8823a'
MARBLE_ = '#ece8e0'
WAXC = '#c0281e'


# ===================================================================================== helpers
def slotted_slab(cv, x0, y0, x1, y1, cols, rows, col=MARBLE_, fill=0.6, seed=1, token=BRONZE, sh=0.45):
    """A marble slab cut with cols x rows narrow slots, some holding bronze tokens."""
    rng = np.random.default_rng(seed)
    m = rect(x0, y0, x1, y1)
    S(cv, m, vgrad(lighten(col, 0.05), darken(col, 0.18), y0, y1), bv=0.012, gl=0.3, sh=sh)
    tex(cv, m, 0.1, 25)
    cw, rh = (x1 - x0) / cols, (y1 - y0) / rows
    holes, toks = Z(), Z()
    for i in range(cols):
        for j in range(rows):
            cx, cy = x0 + (i + 0.5) * cw, y0 + (j + 0.5) * rh
            sl = rect(cx - cw * 0.32, cy - rh * 0.14, cx + cw * 0.32, cy + rh * 0.14)
            holes = union(holes, sl)
            if rng.random() < fill:
                toks = union(toks, rect(cx - cw * 0.26, cy - rh * 0.32, cx + cw * 0.26, cy + rh * 0.06))
    D(cv, holes, '#3a362e', depth=-1)
    if fill:
        S(cv, toks, BRONZE, bv=0.003, gl=0.6, sh=0.15, ol=0.4)
    return m


def hand_pinch(cv, x, y, s, d=1, sleeve='#e8e0cc', skin=SKINS[2]):
    """A forearm coming in from the upper side, thumb and forefinger pinching at (x, y)."""
    wx, wy = x + d * s * 0.42, y - s * 0.40
    S(cv, line([(x + d * s * 1.3, y - s * 1.1), (wx + d * s * 0.05, wy - s * 0.04)], s * 0.34), sleeve, bv=s * 0.08, gl=0.3, sh=0.35)
    palm = rot(ell(x + d * s * 0.26, y - s * 0.24, s * 0.20, s * 0.14), 40 * d, x + d * s * 0.26, y - s * 0.24)
    index = line([(x + d * s * 0.20, y - s * 0.30), (x - d * s * 0.02, y - s * 0.10), (x, y)], s * 0.10)
    thumb = line([(x + d * s * 0.30, y - s * 0.10), (x + d * s * 0.04, y + s * 0.04)], s * 0.10)
    curl = union(*[line([(x + d * s * (0.30 + 0.06 * k), y - s * (0.30 - 0.05 * k)), (x + d * s * (0.18 + 0.06 * k), y - s * (0.12 - 0.05 * k))], s * 0.09) for k in range(3)])
    S(cv, union(palm, curl), darken(skin, 0.06), bv=s * 0.05, gl=0.3, sh=0.3)
    S(cv, union(index, thumb), skin, bv=s * 0.04, gl=0.35, sh=0.25)


def bronze_urn(cv, cx, base, h, col=BRONZE, half=False):
    """A bronze voting urn (a broad jar with a narrow neck); half=True: the top not yet raised."""
    w = h * 0.62
    body = ell(cx, base - h * 0.42, w / 2, h * 0.40)
    foot = poly([(cx - w * 0.2, base - h * 0.1), (cx + w * 0.2, base - h * 0.1), (cx + w * 0.26, base), (cx - w * 0.26, base)])
    if half:
        jag = [(cx - w / 2 - 0.01, base - h * 0.45)] + [(cx - w / 2 + w * k / 8, base - h * (0.47 + 0.03 * (k % 2))) for k in range(9)] + [(cx + w / 2 + 0.01, base - h * 0.45)]
        body = body * poly(jag + [(cx + w, base + 0.1), (cx - w, base + 0.1)])
    S(cv, foot, darken(col, 0.15), bv=0.006, gl=0.5, sh=0.4)
    S(cv, body, rgrad(cx - w * 0.2, base - h * 0.55, w * 0.9, lighten(col, 0.35), darken(col, 0.35)), bv=h * 0.06, gl=0.7, sh=0.45)
    if half:
        D(cv, ell(cx, base - h * 0.47, w * 0.48, h * 0.05), '#3a2410', depth=-1)
        return
    S(cv, rect(cx - w * 0.13, base - h * 0.92, cx + w * 0.13, base - h * 0.76), col, bv=0.006, gl=0.6, sh=0.2)
    S(cv, ell(cx, base - h * 0.93, w * 0.22, h * 0.05), lighten(col, 0.2), bv=0.006, gl=0.6, sh=0.2)
    D(cv, ell(cx, base - h * 0.93, w * 0.13, h * 0.03), '#2a1a0a', depth=-1)
    for k in (-1, 1):
        S(cv, arc(cx + k * w * 0.42, base - h * 0.62, w * 0.12, h * 0.12, 90 - 90 * k, 270 - 90 * k, mw(0.014, 0.006)), col, bv=0.004, gl=0.6, sh=0.2)


def wax_tablet(cv, x0, y0, x1, y1, frame='#7a4a22', wax_='#d8a040', marks=3):
    S(cv, rrect(x0, y0, x1, y1, 0.006), frame, bv=0.006, gl=0.4, sh=0.35)
    w = (x1 - x0)
    D(cv, rect(x0 + w * 0.1, y0 + (y1 - y0) * 0.1, x1 - w * 0.1, y1 - (y1 - y0) * 0.1), wax_, gl=0.3, depth=-1)
    if marks:
        cv.over(darken(wax_, 0.5), lines([((x0 + w * 0.2, y0 + (y1 - y0) * (0.25 + 0.2 * k)), (x0 + w * (0.55 + 0.1 * (k % 2)), y0 + (y1 - y0) * (0.25 + 0.2 * k))) for k in range(marks)], mw(0.007, 0.0025)) * 0.8)


def ballot_box(cv, cx, base, w, h, col='#1e1e22', seal=WAXC, glass=False, lid=0.0):
    """A ballot box with a slot in its lid; a red wax seal on the front (glass=True: transparent)."""
    body = rect(cx - w / 2, base - h, cx + w / 2, base)
    top = poly([(cx - w / 2, base - h), (cx + w / 2, base - h), (cx + w / 2 - w * 0.1, base - h - h * 0.18), (cx - w / 2 + w * 0.1, base - h - h * 0.18)])
    if glass:
        cv.over('#d8ecf8', body * 0.35)
        cv.over('#ffffff', sub(body, shift(body, 0.006, 0)) * 0.7)
        cv.over('#6a8aa0', sub(body, shift(body, -0.006, 0)) * 0.7)
        cv.over('#6a8aa0', sub(rect(cx - w / 2, base - h, cx + w / 2, base - h + 0.008), Z()) * 0.6)
        for k in range(4):
            y = base - h * 0.15 - k * h * 0.08
            S(cv, rot(rect(cx - w * 0.25, y - h * 0.025, cx + w * 0.2, y + h * 0.025), (k * 37) % 20 - 10, cx, y), '#f4f2ec', bv=0.002, gl=0.2, sh=0.1, ol=0.3)
        S(cv, top, '#d8e0e8', bv=0.004, gl=0.5, sh=0)
        cv.add('#ffffff', blur(rect(cx - w * 0.4, base - h * 0.9, cx - w * 0.32, base - h * 0.1), 0.006) * 0.6)
    else:
        S(cv, body, vgrad(lighten(col, 0.15), darken(col, 0.2), base - h, base), bv=w * 0.05, gl=0.4, sh=0.45)
        S(cv, top, lighten(col, 0.2), bv=0.006, gl=0.4, sh=0)
    D(cv, rect(cx - w * 0.2, base - h - h * 0.11, cx + w * 0.2, base - h - h * 0.07), '#0a0a0a', depth=-1)
    if seal:
        S(cv, ell(cx, base - h * 0.55, w * 0.10), seal, bv=0.006, gl=0.5, sh=0.3)
        D(cv, ring(cx, base - h * 0.55, w * 0.06, w * 0.06, mw(0.006, 0.002)), darken(seal, 0.35))
    return body


def booth(cv, x, base, w, h, wood='#7a4a26', curtain='#e8e4dc', open_=0.5):
    """A wooden voting booth seen from the front, its curtain partly drawn."""
    for k in (-1, 1):
        S(cv, rect(x + k * w / 2 - w * 0.05, base - h, x + k * w / 2 + w * 0.05, base), wood, bv=0.004, gl=0.3, sh=0.3)
    S(cv, rect(x - w / 2 - w * 0.06, base - h - w * 0.08, x + w / 2 + w * 0.06, base - h), darken(wood, 0.1), bv=0.004, gl=0.4, sh=0.35)
    D(cv, rect(x - w * 0.45, base - h, x + w * 0.45, base - h * 0.05), '#3a2a1e', depth=-1)
    D(cv, rect(x - w * 0.35, base - h * 0.55, x + w * 0.35, base - h * 0.5), darken(wood, 0.2))
    cx0, cx1 = x - w * 0.45, x - w * 0.45 + w * 0.9 * (1 - open_)
    if cx1 > cx0 + 0.005:
        cm = rect(cx0, base - h, cx1, base - h * 0.08)
        S(cv, cm, curtain, bv=0.004, gl=0.25, sh=0.25)
        cv.over(darken(curtain, 0.25), lines([((x_, base - h), (x_, base - h * 0.08)) for x_ in np.arange(cx0 + 0.012, cx1, 0.02)], mw(0.006, 0.002)) * cm * 0.6)


def chair(cv, x, base, s, col='#a81e2a', wood='#4a2a14', d=0):
    """A high-backed chair: d=0 facing out (back seen behind), d=+-1 in profile."""
    if d == 0:
        S(cv, union(rect(x - s * 0.22, base - s, x + s * 0.22, base - s * 0.35), ell(x, base - s, s * 0.22, s * 0.08)), wood, bv=0.006, gl=0.4, sh=0.35)
        D(cv, rect(x - s * 0.15, base - s * 0.92, x + s * 0.15, base - s * 0.42), col, gl=0.4)
        S(cv, union(ell(x - s * 0.22, base - s * 1.04, s * 0.04), ell(x + s * 0.22, base - s * 1.04, s * 0.04)), GOLD, bv=0.003, gl=0.7, sh=0.1)
    else:
        S(cv, rect(x - d * s * 0.2 - s * 0.04, base - s, x - d * s * 0.2 + s * 0.04, base), wood, bv=0.004, gl=0.4, sh=0.3)
        S(cv, rect(x - d * s * 0.2, base - s * 0.45, x + d * s * 0.2, base - s * 0.38) if d > 0 else rect(x - s * 0.2, base - s * 0.45, x + s * 0.2, base - s * 0.38), col, bv=0.004, gl=0.4, sh=0.3)
        S(cv, rect(x + d * s * 0.16 - s * 0.03, base - s * 0.4, x + d * s * 0.16 + s * 0.03, base), wood, bv=0.003, gl=0.3, sh=0.2)
        S(cv, ell(x - d * s * 0.2, base - s * 1.03, s * 0.045), GOLD, bv=0.003, gl=0.7, sh=0.1)


def galero(cv, x, y, s, col='#c8201e'):
    """A wide-brimmed red hat hanging on a peg (seen from the side)."""
    S(cv, union(ell(x, y, s * 0.5, s * 0.10), ell(x, y - s * 0.08, s * 0.24, s * 0.16) * band(-9, y)), vgrad(lighten(col, 0.2), darken(col, 0.3), y - s * 0.25, y + s * 0.1), bv=s * 0.06, gl=0.5, sh=0.35)
    for k in (-1, 1):
        cv.over(darken(col, 0.2), line([(x + k * s * 0.15, y + s * 0.05), (x + k * s * 0.22, y + s * 0.45)], mw(0.008, 0.003)))


def vest_person(cv, x, base, s, d=1, pose='stand', skin=SKINS[1], hat='hair', board=True, vest='#8ac0e8', shirt='#f0f0f0', legs='#3a4050'):
    P = figure(cv, x, base, s, d=d, pose=pose, coat=shirt, legs=legs, skin=skin, hat=hat)
    nx, ny = P['n']
    px, py = P['p']
    S(cv, poly([(nx - s * 0.07, ny + s * 0.02), (nx + s * 0.07, ny + s * 0.02), (px + s * 0.08, py + s * 0.02), (px - s * 0.08, py + s * 0.02)]), vest, bv=s * 0.02, gl=0.3, sh=0.1, ol=0.45)
    if board:
        hx, hy = P['a1'][1]
        S(cv, rect(hx - s * 0.05, hy - s * 0.12, hx + s * 0.05, hy + s * 0.02), '#a8784a', bv=0.003, gl=0.3, sh=0.3)
        D(cv, rect(hx - s * 0.04, hy - s * 0.10, hx + s * 0.04, hy + s * 0.01), '#f4f4f0')
    return P


def ensure_hemicycle(cv, cx, cy, r0, r1, rows, groups, seat=0.016):
    """Seats in concentric arcs, coloured in wedges by shares (groups = [(share, colour)])."""
    tot = sum(g for g, _ in groups)
    bounds, acc = [], 0.0
    for g, c in groups:
        bounds.append((acc / tot, (acc + g) / tot, c))
        acc += g
    for k in range(rows):
        r = r0 + (r1 - r0) * k / max(1, rows - 1)
        n = int(math.pi * r / (seat * 2.6))
        for i in range(n):
            t = (i + 0.5) / n
            a = math.pi * (1 - t)
            x, y = cx + r * math.cos(a), cy - r * math.sin(a)
            c = next(cc for (lo, hi, cc) in bounds if lo <= t <= hi + 1e-9)
            S(cv, ell(x, y, seat), c, bv=seat * 0.4, gl=0.5, sh=0.15, ol=0.45)


# ===================================================================================== technologies
@tech('classical')
def hz_tech_sortition(cv):
    slotted_slab(cv, 0.10, 0.40, 0.74, 0.92, 4, 5, fill=0.45, seed=3)
    tx, ty = 0.52, 0.30
    S(cv, rect(tx - 0.045, ty - 0.03, tx + 0.045, ty + 0.06), BRONZE, bv=0.006, gl=0.7, sh=0.35)
    cv.over('#6a4a18', line([(tx - 0.03, ty + 0.01), (tx + 0.03, ty + 0.01)], mw(0.006, 0.002)))
    hand_pinch(cv, tx + 0.01, ty - 0.03, 0.34, d=1, sleeve='#7a8a4a')


@tech('classical')
def hz_tech_ballot_tablets(cv):
    bronze_urn(cv, 0.46, 0.92, 0.50)
    S(cv, rot(rrect(0.36, 0.14, 0.76, 0.40, 0.01), -12, 0.56, 0.27), '#7a4a22', bv=0.008, gl=0.4, sh=0.4)
    D(cv, rot(rect(0.39, 0.17, 0.73, 0.37), -12, 0.56, 0.27), '#d8a040', gl=0.3, depth=-1)
    cv.over('#7a3a12', rot(union(line([(0.43 + 0.025 * k, 0.24 + 0.03 * (k % 2)) for k in range(6)], mw(0.010, 0.004)),
                                line([(0.43, 0.32), (0.58, 0.32)], mw(0.008, 0.003)), line([(0.62, 0.22), (0.68, 0.22)], mw(0.008, 0.003))), -12, 0.56, 0.27) * 0.9)
    cv.over('#a82a1e', rot(ell(0.72, 0.34, 0.015), -12, 0.56, 0.27))
    hand_pinch(cv, 0.74, 0.24, 0.26, d=1, sleeve='#e8e0cc')


@tech('medieval')
def hz_tech_electoral_colleges(cv):
    Q = poly([(0.12, 0.12), (0.88, 0.12), (0.88, 0.56), (0.12, 0.56)])
    S(cv, Q, vgrad('#f4e8c8', '#d8c498', 0.12, 0.56), bv=0.008, gl=0.2, sh=0.4)
    S(cv, rect(0.10, 0.50, 0.90, 0.58), '#e4d4a8', bv=0.006, gl=0.3, sh=0.3)
    ruled(cv, Q, 0.18, 0.82, 0.18, 0.46, 6, col='#4a3a2a', a=0.6)
    for k in range(7):
        x = 0.17 + k * 0.11
        y = 0.70 + 0.05 * (k % 2)
        cv.over('#8a6a2a', line([(x, 0.56), (x, y)], mw(0.010, 0.004)))
        S(cv, ell(x, y + 0.035, 0.045), rgrad(x - 0.015, y + 0.02, 0.06, '#e84a3a', '#8a1a10'), bv=0.012, gl=0.6, sh=0.4)
        D(cv, ring(x, y + 0.035, 0.026, 0.026, mw(0.008, 0.003)), '#6a1408')
    S(cv, rot(union(rect(0.30, 0.355, 0.70, 0.385), ring(0.25, 0.37, 0.05, 0.05, mw(0.03, 0.012)), rect(0.62, 0.385, 0.645, 0.43), rect(0.67, 0.385, 0.695, 0.42)), 18, 0.48, 0.37),
      GOLD, bv=0.008, gl=0.8, sh=0.4)


@tech('industrial')
def hz_tech_secret_ballot(cv):
    booth(cv, 0.38, 0.88, 0.46, 0.72, open_=0.45)
    ballot_box(cv, 0.76, 0.88, 0.26, 0.24)


@tech('atomic')
def hz_tech_proportional_representation(cv):
    S(cv, rect(0.10, 0.70, 0.90, 0.76), '#c8c4b8', bv=0.006, gl=0.3, sh=0.3)
    ensure_hemicycle(cv, 0.50, 0.68, 0.14, 0.38, 6, [(3, '#3a6ac8'), (2, '#d8a030'), (4, '#c83a3a'), (2, '#3a9a4a'), (1, '#8a5ab0')], seat=0.018)
    S(cv, rrect(0.44, 0.60, 0.56, 0.70, 0.01), '#7a5a3a', bv=0.006, gl=0.4, sh=0.3)


@tech('atomic')
def hz_tech_election_observation(cv):
    ballot_box(cv, 0.50, 0.90, 0.56, 0.36, glass=True, seal='#3a8ac8')
    S(cv, rot(rect(0.18, 0.40, 0.52, 0.52), 8, 0.35, 0.46), '#a8784a', bv=0.006, gl=0.3, sh=0.4)
    S(cv, rot(rect(0.20, 0.415, 0.50, 0.51), 8, 0.35, 0.46), '#f6f6f2', bv=0.003, gl=0.2, sh=0)
    for k in range(3):
        y = 0.435 + k * 0.025
        cv.over('#2a6ab0', rot(union(line([(0.23, y), (0.245, y + 0.008), (0.265, y - 0.01)], mw(0.008, 0.003)), line([(0.29, y), (0.46, y)], mw(0.006, 0.002))), 8, 0.35, 0.46))
    S(cv, rot(rect(0.31, 0.395, 0.39, 0.415), 8, 0.35, 0.46), '#8a8a90', bv=0.003, gl=0.7, sh=0.2)
    # binoculars
    bx, by = 0.66, 0.40
    for k in (-1, 1):
        S(cv, rot(rrect(bx + k * 0.07 - 0.055, by - 0.14, bx + k * 0.07 + 0.055, by + 0.06, 0.03), -10, bx, by), '#3a3e46', bv=0.012, gl=0.5, sh=0.4)
        S(cv, rot(ell(bx + k * 0.07, by + 0.06, 0.05, 0.022), -10, bx, by), '#6aa0d0', bv=0.004, gl=0.9, sh=0)
    S(cv, rot(rect(bx - 0.03, by - 0.10, bx + 0.03, by - 0.04), -10, bx, by), '#5a5e66', bv=0.004, gl=0.5, sh=0.2)


# ===================================================================================== buildings
@building('classical', 'town', tod='day', horizon=0.62)
def hz_allotment_court(cv):
    for x in np.arange(XL + 0.03, XR, 0.16):
        S(cv, rect(x - 0.022, 0.14, x + 0.022, 0.62), hgrad('#f4ecd8', '#b8ac94', x - 0.022, x + 0.022), bv=0.008, gl=0.3, sh=0.25)
    S(cv, rect(XL, 0.08, XR, 0.14), '#e8dcc0', bv=0.006, gl=0.3, sh=0.3)
    cv.over('#b0583a', band(-0.1, 0.08))
    cv.over(vgrad('#d8c8a0', '#b8a478', 0.62, 1.0), band(0.62, 1.02))
    slotted_slab(cv, 0.08, 0.38, 0.66, 0.80, 8, 6, fill=0.7, seed=5)
    S(cv, rect(0.06, 0.80, 0.68, 0.86), '#c8c0ac', bv=0.004, gl=0.3, sh=0.4)
    # the wooden chest with its lid open
    cx, base = 0.81, 0.88
    S(cv, rect(cx - 0.12, base - 0.20, cx + 0.12, base), vgrad('#8a5a2a', '#4a2e14', base - 0.2, base), bv=0.008, gl=0.4, sh=0.45)
    D(cv, union(rect(cx - 0.12, base - 0.16, cx + 0.12, base - 0.145), rect(cx - 0.12, base - 0.06, cx + 0.12, base - 0.045)), '#3a3028')
    S(cv, poly([(cx - 0.12, base - 0.20), (cx + 0.12, base - 0.20), (cx + 0.10, base - 0.38), (cx - 0.14, base - 0.36)]), '#6a4422', bv=0.006, gl=0.4, sh=0.3)
    specks(cv, ell(cx, base - 0.205, 0.10, 0.02), 14, 0.008, BRONZE, 1.0)


@building('classical', 'town', tod='noon', horizon=0.50)
def hz_ostraka_pit(cv):
    cv.over(vgrad('#e0c890', '#c8a870', 0.50, 1.0), band(0.50, 1.02))
    for x in np.arange(XL + 0.05, XR, 0.13):
        S(cv, rect(x - 0.018, 0.22, x + 0.018, 0.50), hgrad('#f4ecd8', '#b8ac94', x - 0.018, x + 0.018), bv=0.006, gl=0.3, sh=0.2)
    S(cv, rect(XL, 0.17, XR, 0.23), '#e8dcc0', bv=0.006, gl=0.3, sh=0.3)
    S(cv, ell(0.50, 0.80, 0.44, 0.13), '#a8a090', bv=0.01, gl=0.3, sh=0.3)
    D(cv, ell(0.50, 0.80, 0.39, 0.10), '#5a4a38', depth=-1)
    rng = np.random.default_rng(8)
    for i in range(34):
        x = 0.50 + rng.uniform(-0.34, 0.34)
        y = 0.80 - 0.18 * (1 - ((x - 0.5) / 0.36) ** 2) * rng.random() + rng.uniform(-0.02, 0.04)
        s = 0.035 + 0.02 * rng.random()
        pts = [(x + s * math.cos(a) * (0.7 + 0.5 * rng.random()), y + s * 0.7 * math.sin(a) * (0.7 + 0.5 * rng.random())) for a in np.linspace(0, 2 * math.pi, 6)[:-1]]
        c = ('#c86a3a', '#b05a2e', '#d8804a', '#2a2420')[i % 4]
        S(cv, poly(pts), c, bv=0.004, gl=0.4, sh=0.3, ol=0.5)
    # the sherd in front with a name scratched on it (marks, not letters)
    sh = poly([(0.30, 0.78), (0.52, 0.72), (0.66, 0.80), (0.58, 0.94), (0.34, 0.93)])
    S(cv, sh, vgrad('#e08a50', '#a8502a', 0.72, 0.94), bv=0.012, gl=0.4, sh=0.45)
    D(cv, poly([(0.34, 0.86), (0.60, 0.82), (0.56, 0.91), (0.37, 0.91)]), '#1e1814', gl=0.4)
    cv.over('#e8c8a0', union(line([(0.38 + 0.02 * k, 0.87 + 0.015 * (k % 2)) for k in range(9)], mw(0.007, 0.0025)),
                             line([(0.41, 0.895), (0.50, 0.89)], mw(0.006, 0.002))) * 0.9)


@building('classical', 'town', tod='day', horizon=0.30)
def hz_voting_enclosure(cv):
    cv.over(vgrad('#e0cfa0', '#c8b080', 0.30, 1.0), band(0.30, 1.02))
    # colonnade across the back
    S(cv, rect(XL, 0.16, XR, 0.36), '#efe4c8', bv=0.006, gl=0.2, sh=0.3)
    for x in np.arange(XL + 0.02, XR, 0.07):
        D(cv, rect(x + 0.012, 0.20, x + 0.058, 0.36), '#8a7458', depth=-1)
    S(cv, poly([(XL, 0.16), (XR, 0.16), (XR, 0.10), (XL, 0.10)]), '#b8583a', bv=0.006, gl=0.3, sh=0.3)
    # wooden fences dividing lanes, converging toward the back
    vx = 0.5
    for k in range(-3, 4):
        xb = 0.5 + k * 0.30
        xt = vx + k * 0.10
        a, b = (xt, 0.37), (xb, 1.02)
        thin(cv, line([a, b], mw(0.016, 0.006)), '#7a4a22', sh=0.25)
        tpt = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        for t in np.arange(0.06, 1.0, 0.16):
            x, y = tpt(t)
            S(cv, rect(x - 0.006 - 0.006 * t, y - 0.05 - 0.07 * t, x + 0.006 + 0.006 * t, y), '#6a3e1c', bv=0.002, gl=0.3, sh=0.2)
        x1, y1 = tpt(0.0)
        x2, y2 = tpt(1.0)
        thin(cv, line([(x1, y1 - 0.05), (x2, y2 - 0.12)], mw(0.012, 0.005)), '#8a5a2a', sh=0.15)
    coats = ('#f0ece0', '#c8a878', '#e8e0cc', '#a87a4a')
    for k in (-2, -1, 0, 1):
        for j, t in enumerate((0.25, 0.55, 0.85)):
            xb = 0.5 + (k + 0.5) * 0.30
            xt = vx + (k + 0.5) * 0.10
            x, y = xt + (xb - xt) * t, 0.37 + 0.65 * t
            s = 0.10 + 0.16 * t
            figure(cv, x, y, s, d=1, pose='walk', coat=coats[(k + j) % 4], robe=coats[(k + j) % 4], skin=SKINS[1 + (k + j) % 3], hat='hair')


@building('classical', 'workshop')
def hz_ballot_urn_maker(cv):
    S(cv, poly([(XL, 0.62), (XR, 0.62), (XR, 0.68), (XL, 0.68)]), '#8a5a2e', bv=0.006, gl=0.4, sh=0.4)
    S(cv, rect(XL, 0.68, XR, 1.02), vgrad('#5a3a1e', '#2a1a0c', 0.68, 1.0), bv=0.006, gl=0.2, sh=0.2)
    bronze_urn(cv, 0.68, 0.63, 0.44, half=True)
    for k in range(5):
        y = 0.62 - k * 0.032
        S(cv, rrect(0.12 + 0.006 * (k % 2), y - 0.03, 0.40 + 0.006 * (k % 2), y, 0.004), '#7a4a22' if k % 2 else '#8a5a2a', bv=0.004, gl=0.4, sh=0.35)
    wax_tablet(cv, 0.14, 0.30, 0.38, 0.44, marks=2)
    for (x, a) in ((0.20, 0.0), (0.30, 8), (0.42, -10)):
        S(cv, rot(rect(x - 0.007, 0.64, x + 0.007, 0.76), 90 + a, x + 0.06, 0.70), '#c8a040', bv=0.003, gl=0.7, sh=0.3)
    S(cv, rot(union(rect(0.84, 0.70, 0.90, 0.86), rect(0.78, 0.66, 0.96, 0.71)), -20, 0.87, 0.76), '#5a4a3a', bv=0.006, gl=0.4, sh=0.3)


@building('medieval', 'interior', horizon=0.68)
def hz_electors_chamber(cv):
    cv.over(vgrad('#6a4426', '#3a2414', 0.0, 0.68), band(-0.1, 0.68))
    for x in np.arange(XL, XR, 0.14):
        D(cv, rect(x + 0.015, 0.10, x + 0.125, 0.40), '#5a3a20', depth=-1)
        D(cv, rect(x + 0.015, 0.44, x + 0.125, 0.64), '#5a3a20', depth=-1)
    cv.over(vgrad('#5a2020', '#3a1010', 0.68, 1.0), band(0.68, 1.02))
    for x in (0.26, 0.50, 0.74):
        chair(cv, x, 0.74, 0.40)
    S(cv, poly([(0.18, 0.62), (0.82, 0.62), (0.90, 0.74), (0.10, 0.74)]), '#5a3418', bv=0.008, gl=0.4, sh=0.4)
    S(cv, rect(0.10, 0.74, 0.90, 0.80), '#4a2a14', bv=0.006, gl=0.3, sh=0.35)
    for (x, d) in ((0.08, 1), (0.92, -1)):
        chair(cv, x, 0.94, 0.40, d=d)
    for (x, d) in ((0.20, 1), (0.80, -1)):
        chair(cv, x, 0.98, 0.44, d=d)
    S(cv, poly([(0.38, 0.64), (0.62, 0.64), (0.64, 0.71), (0.36, 0.71)]), '#f2e6c4', bv=0.004, gl=0.3, sh=0.3)
    for k in range(3):
        S(cv, ell(0.44 + 0.06 * k, 0.725, 0.014), WAXC, bv=0.004, gl=0.5, sh=0.3)


@building('medieval', 'town', tod='day', horizon=0.96, clouds=0.3)
def hz_conclave_hall(cv):
    """The locked door of the conclave, barred, and on the roof above the chimney with its thread of smoke."""
    wall = rect(XL, 0.36, XR, 1.02)
    S(cv, poly([(XL, 0.36), (XR, 0.36), (XR, 0.30), (XL, 0.30)]), '#9a5a3a', bv=0.006, gl=0.3, sh=0.3)
    S(cv, wall, vgrad('#d8ccb4', '#a89c84', 0.36, 1.0), bv=0.008, gl=0.15, sh=0.3)
    tex(cv, wall, 0.15, 25)
    # the chimney on the roof, a thin thread of smoke rising
    S(cv, rect(0.72, 0.16, 0.80, 0.31), vgrad('#8a8a90', '#5a5a62', 0.16, 0.31), bv=0.006, gl=0.4, sh=0.35)
    S(cv, rect(0.70, 0.145, 0.82, 0.175), '#6a6a72', bv=0.004, gl=0.4, sh=0.3)
    pts = bez3((0.76, 0.145), (0.73, 0.11), (0.82, 0.10), (0.80, 0.05), n=20)
    cv.over('#f4f4f2', blur(line(pts, mw(0.032, 0.012)), 0.008) * 0.95)
    # the great arched door, barred and chained shut
    S(cv, rarch(0.46, 0.68, 0.56, 0.97), '#a8a294', bv=0.012, gl=0.3, sh=0.4)
    door = rarch(0.46, 0.68, 0.48, 0.96)
    S(cv, door, vgrad('#6a4020', '#3a2010', 0.42, 0.96), bv=0.01, gl=0.3, sh=0.3)
    cv.over('#2a160a', lines([((x, 0.2), (x, 1.0)) for x in np.arange(0.22, 0.72, 0.05)], mw(0.006, 0.002)) * door * 0.6)
    cv.over('#1a0e06', rect(0.458, 0.29, 0.462, 0.96) * door)
    for y in (0.54, 0.88):
        cv.over('#3a3a40', band(y, y + 0.025) * door)
    for x in (0.16, 0.76):
        S(cv, rect(x - 0.035, 0.62, x + 0.035, 0.74), '#3a3e46', bv=0.006, gl=0.5, sh=0.35)
    S(cv, rect(0.13, 0.655, 0.79, 0.705), vgrad('#8a8e96', '#3a3e46', 0.655, 0.705), bv=0.008, gl=0.6, sh=0.45)
    S(cv, union(ring(0.46, 0.745, 0.035, 0.035, mw(0.016, 0.007)) * band(-9, 0.75), rect(0.43, 0.745, 0.49, 0.80)), '#4a4e56', bv=0.006, gl=0.5, sh=0.35)
    D(cv, union(ell(0.46, 0.77, 0.008), rect(0.457, 0.77, 0.463, 0.79)), '#141414', depth=-1)


def doge_front(cv, x0, x1, base, top, n_low, water=True):
    """The lagoon front of the Doge's Palace between x0 and x1: arcade, loggia with roundels, lozenge wall, crenellation."""
    W = x1 - x0
    H = base - top
    y_ar, y_lg, y_wl = base - H * 0.30, base - H * 0.52, top + H * 0.06
    # upper wall: pink and white lozenges
    wall = rect(x0, y_wl, x1, y_lg)
    S(cv, wall, '#ecc8c0', bv=0.006, gl=0.15, sh=0.35)
    d = max(W / 40, mw(0.03, 0.012))
    seg = [((x, y_wl), (x + (y_lg - y_wl), y_lg)) for x in np.arange(x0 - (y_lg - y_wl), x1, d)] + \
          [((x, y_wl), (x - (y_lg - y_wl), y_lg)) for x in np.arange(x0, x1 + (y_lg - y_wl), d)]
    cv.over('#d89890', lines(seg, mw(0.008, 0.003)) * wall * 0.7)
    cv.over('#fff4f0', lines([((a[0] + d * 0.5, a[1]), (b[0] + d * 0.5, b[1])) for a, b in seg[:len(seg) // 2]], mw(0.005, 0.002)) * wall * 0.5)
    nwin = max(3, int(W / 0.16))
    for i in range(nwin):
        cx = x0 + W * (i + 0.5) / nwin
        if abs(cx - (x0 + x1) / 2) < W / nwin * 0.6 and nwin % 2:
            S(cv, rect(cx - W * 0.035, y_wl + H * 0.04, cx + W * 0.035, y_lg - H * 0.02), '#f4f0e8', bv=0.004, gl=0.3, sh=0.3)
            D(cv, parch(cx, y_wl + H * 0.14, W * 0.04, y_lg - H * 0.05), '#2a2a32', depth=-1)
        else:
            D(cv, parch(cx, y_wl + H * 0.12, W * 0.035, y_wl + H * 0.27), '#2a2a32', depth=-1)
            D(cv, sub(parch(cx, y_wl + H * 0.115, W * 0.05, y_wl + H * 0.28), parch(cx, y_wl + H * 0.12, W * 0.035, y_wl + H * 0.27)), '#f4f0e8')
    # crenellation
    S(cv, rect(x0, y_wl - H * 0.015, x1, y_wl + H * 0.01), '#f4f0e8', bv=0.003, gl=0.3, sh=0.2)
    nm = max(8, int(W / mw(0.05, 0.03)))
    for i in range(nm):
        cx = x0 + W * (i + 0.5) / nm
        S(cv, union(rect(cx - W / nm * 0.25, y_wl - H * 0.05, cx + W / nm * 0.25, y_wl - H * 0.01), poly([(cx - W / nm * 0.12, y_wl - H * 0.05), (cx + W / nm * 0.12, y_wl - H * 0.05), (cx, y_wl - H * 0.08)])), '#f4f0e8', bv=0.003, gl=0.3, sh=0.2)
    # loggia: twice as many pointed arches, roundels above
    lg = rect(x0, y_lg, x1, y_ar)
    S(cv, lg, '#f2ece2', bv=0.006, gl=0.2, sh=0.3)
    n2 = n_low * 2
    holes = Z()
    for i in range(n2):
        cx = x0 + W * (i + 0.5) / n2
        holes = union(holes, parch(cx, y_lg + (y_ar - y_lg) * 0.50, W / n2 * 0.62, y_ar - (y_ar - y_lg) * 0.12))
        if i < n2 - 1:
            rx = x0 + W * (i + 1) / n2
            D(cv, ring(rx, y_lg + (y_ar - y_lg) * 0.22, W / n2 * 0.22, W / n2 * 0.22, mw(0.006, 0.002)), '#c8bca8')
    D(cv, holes, '#3a3238', depth=-1)
    S(cv, rect(x0, y_ar - (y_ar - y_lg) * 0.12, x1, y_ar), '#f4f0e8', bv=0.003, gl=0.3, sh=0.2)
    # ground arcade
    ga = rect(x0, y_ar, x1, base)
    S(cv, ga, '#ece4d6', bv=0.006, gl=0.2, sh=0.3)
    holes = Z()
    for i in range(n_low):
        cx = x0 + W * (i + 0.5) / n_low
        holes = union(holes, parch(cx, y_ar + (base - y_ar) * 0.45, W / n_low * 0.74, base))
    D(cv, holes, '#4a3a34', depth=-1)
    return y_wl


@building('industrial', 'interior', horizon=0.72)
def hz_polling_station(cv):
    cv.over(vgrad('#e8e2d4', '#c8c0b0', 0.0, 0.72), band(-0.1, 0.72))
    cv.over(vgrad('#8a5a32', '#5a3a1e', 0.72, 1.0), band(0.72, 1.02))
    cv.over('#4a2e16', lines([((XL, y), (XR, y)) for y in (0.78, 0.86, 0.96)], mw(0.006, 0.002)) * 0.5)
    window_lit(cv, 0.06, 0.06, 0.20, 0.30, col='#f0f4f8', frame='#5a4a3a')
    window_lit(cv, 0.80, 0.06, 0.94, 0.30, col='#f0f4f8', frame='#5a4a3a')
    for i, x in enumerate((0.16, 0.38, 0.60, 0.82)):
        booth(cv, x, 0.74, 0.20, 0.42, open_=(0.0, 0.5, 0.0, 0.3)[i])
    S(cv, rect(0.20, 0.72, 0.80, 0.76), '#7a4a26', bv=0.006, gl=0.4, sh=0.45)
    S(cv, rect(0.22, 0.76, 0.78, 0.80), '#c8282a', bv=0.004, gl=0.3, sh=0.3)
    for x in (0.24, 0.76):
        S(cv, rect(x - 0.015, 0.80, x + 0.015, 0.96), '#5a3a1e', bv=0.004, gl=0.3, sh=0.3)
    ballot_box(cv, 0.50, 0.72, 0.24, 0.20, col='#5a3418')
    S(cv, rect(0.30, 0.70, 0.40, 0.72), '#f4f2ec', bv=0.002, gl=0.2, sh=0.2)


@building('industrial', 'interior')
def hz_electoral_office(cv):
    for (y0, y1) in ((0.06, 0.24), (0.26, 0.44), (0.46, 0.64)):
        S(cv, rect(XL, y1, XR, y1 + 0.02), '#5a3a1e', bv=0.004, gl=0.3, sh=0.4)
        x = XL + 0.01
        k = 0
        while x < XR:
            w = 0.035 + 0.01 * ((k * 7) % 3)
            c = ('#2a5a3a', '#1e4a2e', '#3a6a44', '#24523a')[k % 4]
            S(cv, rect(x, y0 + 0.01 * (k % 3), x + w, y1), vgrad(lighten(c, 0.1), darken(c, 0.2), y0, y1), bv=0.004, gl=0.4, sh=0.2, ol=0.4)
            D(cv, union(rect(x + w * 0.15, y0 + 0.03 + 0.01 * (k % 3), x + w * 0.85, y0 + 0.04 + 0.01 * (k % 3)), rect(x + w * 0.15, y1 - 0.04, x + w * 0.85, y1 - 0.03)), GOLD, gl=0.6)
            x += w + 0.004
            k += 1
    S(cv, poly([(0.06, 0.70), (0.94, 0.70), (1.0, 0.80), (0.0, 0.80)]), '#6a4426', bv=0.008, gl=0.4, sh=0.4)
    S(cv, rect(0.0, 0.80, 1.0, 1.02), '#4a2e18', bv=0.006, gl=0.2, sh=0.3)
    pp = poly([(0.28, 0.68), (0.62, 0.66), (0.66, 0.78), (0.26, 0.80)])
    S(cv, pp, '#f6f0e0', bv=0.004, gl=0.2, sh=0.3)
    ruled(cv, pp, 0.30, 0.62, 0.69, 0.78, 4, col='#2a2a2a', a=0.6)
    D(cv, ring(0.55, 0.745, 0.03, 0.022, mw(0.010, 0.004)), '#3a4a8a')
    D(cv, ring(0.55, 0.745, 0.015, 0.011, mw(0.006, 0.002)), '#3a4a8a')
    S(cv, rot(union(rect(0.74, 0.60, 0.78, 0.70), ell(0.76, 0.59, 0.03, 0.02)), -15, 0.76, 0.70), '#6a3a1e', bv=0.006, gl=0.5, sh=0.3)
    S(cv, rect(0.70, 0.70, 0.84, 0.74), '#3a3a40', bv=0.004, gl=0.5, sh=0.3)


@building('atomic', 'interior', horizon=0.40)
def hz_counting_hall(cv):
    cv.over(vgrad('#dfe6ec', '#b8c4cc', 0.0, 0.40), band(-0.1, 0.40))
    cv.over(vgrad('#a8b0b8', '#7a848e', 0.40, 1.0), band(0.40, 1.02))
    for x in (0.2, 0.5, 0.8):
        S(cv, rect(x - 0.12, 0.05, x + 0.12, 0.075), '#f8fcff', bv=0.004, gl=0.6, sh=0.1)
        cv.glow(rect(x - 0.12, 0.05, x + 0.12, 0.075), '#ffffff', 0.04, 0.6)
    # two long tables running away, trays of sorted papers, tellers bending over
    for (x0b, x1b, x0t, x1t) in ((-0.20, 0.42, 0.30, 0.44), (0.58, 1.20, 0.56, 0.70)):
        S(cv, poly([(x0t, 0.44), (x1t, 0.44), (x1b, 0.86), (x0b, 0.86)]), '#d8c49a', bv=0.006, gl=0.4, sh=0.4)
        S(cv, poly([(x0b, 0.86), (x1b, 0.86), (x1b, 0.90), (x0b, 0.90)]), '#a8905e', bv=0.004, gl=0.2, sh=0.3)
        for t in np.arange(0.08, 1.0, 0.18):
            y = 0.44 + 0.42 * t
            xl = x0t + (x0b - x0t) * t
            xr = x1t + (x1b - x1t) * t
            for u in (0.25, 0.70):
                cx = xl + (xr - xl) * u
                w = 0.04 + 0.08 * t
                S(cv, rect(cx - w / 2, y - 0.03 * (0.4 + t), cx + w / 2, y), '#5a7ab0', bv=0.003, gl=0.4, sh=0.3)
                for k in range(3):
                    D(cv, rect(cx - w * 0.42, y - 0.03 * (0.4 + t) - 0.006 * (k + 1), cx + w * 0.42, y - 0.03 * (0.4 + t) - 0.006 * k), '#f8f8f4', ol=0.25)
    for (x, s, d) in ((0.10, 0.36, 1), (0.92, 0.36, -1), (0.36, 0.22, 1), (0.62, 0.22, -1)):
        figure(cv, x, 0.98 if s > 0.3 else 0.70, s, d=d, pose='work', coat=('#3a4a6a', '#6a3a3a', '#4a5a4a', '#5a5a6a')[int(x * 4) % 4], legs='#2a2a30', skin=SKINS[1 + int(x * 10) % 3], hat='hair')


@building('atomic', 'interior', horizon=0.74)
def hz_election_observers_mission(cv):
    cv.over(vgrad('#e4e8ec', '#c4ccd4', 0.0, 0.74), band(-0.1, 0.74))
    cv.over(vgrad('#9aa2aa', '#6a727a', 0.74, 1.0), band(0.74, 1.02))
    S(cv, rect(0.26, 0.66, 0.74, 0.70), '#b8bec4', bv=0.004, gl=0.4, sh=0.4)
    for x in (0.30, 0.70):
        S(cv, rect(x - 0.012, 0.70, x + 0.012, 0.86), '#7a8088', bv=0.003, gl=0.3, sh=0.3)
    ballot_box(cv, 0.50, 0.66, 0.24, 0.20, glass=True, seal='#3a8ac8')
    S(cv, rot(rect(0.36, 0.38, 0.58, 0.41), 25, 0.40, 0.42), '#d8e0e8', bv=0.004, gl=0.5, sh=0.3)
    figure(cv, 0.40, 0.92, 0.42, d=1, pose='hold', coat='#4a5060', legs='#2a2e36', skin=SKINS[2], hat='hair')
    vest_person(cv, 0.14, 0.94, 0.46, d=1, pose='hold', skin=SKINS[0], hat='hair')
    vest_person(cv, 0.84, 0.94, 0.46, d=-1, pose='hold', skin=SKINS[3], hat='hair')


# ===================================================================================== World Wonders and the capstone
def kleroterion(cv, x0, x1, top, base, seed=1):
    """The allotment stone: a marble stele with columns of slots (tokens in many), a bronze tube down its left side,
    black and white dice at its foot."""
    W = x1 - x0
    slotted_slab(cv, x0 + W * 0.14, top, x1, base, 5, 11, fill=0.75, seed=seed)
    S(cv, rect(x0 + W * 0.12, top - W * 0.05, x1 + W * 0.02, top + W * 0.01), '#f4f0e8', bv=0.006, gl=0.3, sh=0.3)
    tube = union(rect(x0, top + (base - top) * 0.02, x0 + W * 0.10, base - (base - top) * 0.04), ell(x0 + W * 0.05, top + (base - top) * 0.02, W * 0.08, W * 0.03))
    S(cv, tube, hgrad('#f0c070', '#7a4a18', x0, x0 + W * 0.10), bv=W * 0.025, gl=0.7, sh=0.35)
    D(cv, ell(x0 + W * 0.05, top + (base - top) * 0.02, W * 0.06, W * 0.02), '#2a1a0a', depth=-1)
    for k, y in enumerate(np.linspace(top + (base - top) * 0.15, base - (base - top) * 0.1, 5)):
        D(cv, rect(x0 - W * 0.01, y, x0 + W * 0.11, y + (base - top) * 0.012), '#8a5a1e')


def dice(cv, pts, s):
    for i, (x, y) in enumerate(pts):
        S(cv, ell(x, y, s), '#141414' if i % 2 == 0 else '#f4f2ec', bv=s * 0.4, gl=0.6, sh=0.4)


def agora_splash(cv):
    cv.fill(vgrad('#5a90d0', '#f8dcb0', 0.0, 0.56))
    cv.add('#ffd090', blur(ell(1.1, 0.50, 0.4, 0.15), 0.08) * 0.5)
    K.hills(cv, 0.50, '#a89a8a', 0.03)
    # the Acropolis rock far off on the left
    S(cv, poly([(-0.30, 0.54), (-0.22, 0.42), (0.06, 0.40), (0.14, 0.54)]), '#a89480', bv=0.01, gl=0.1, sh=0.0, ol=0.25)
    S(cv, rect(-0.14, 0.36, 0.02, 0.41), '#e8dcc4', bv=0.004, gl=0.2, sh=0, ol=0.3)
    cv.over(vgrad('#d8c08a', '#b89a66', 0.56, 1.0), band(0.54, 1.02))
    tex(cv, band(0.54, 1.02), 0.12, 40)
    # the stoa: a long colonnade glowing in the low sun
    S(cv, rect(0.20, 0.30, XR, 0.58), vgrad('#e8c890', '#b88a58', 0.30, 0.58), bv=0.006, gl=0.2, sh=0.25)
    for x in np.arange(0.24, XR, 0.07):
        S(cv, rect(x - 0.016, 0.33, x + 0.016, 0.58), hgrad('#fff0d0', '#d0a070', x - 0.016, x + 0.016), bv=0.006, gl=0.4, sh=0.2)
    S(cv, rect(0.18, 0.27, XR, 0.33), '#f4e2c0', bv=0.006, gl=0.3, sh=0.3)
    S(cv, poly([(0.16, 0.27), (XR, 0.27), (XR, 0.22), (0.20, 0.22)]), '#b8603a', bv=0.006, gl=0.3, sh=0.3)
    # the kleroterion, the magistrate at the tube, the herald, the crowd
    kleroterion(cv, 0.36, 0.62, 0.32, 0.86, seed=11)
    dice(cv, [(0.37, 0.885), (0.40, 0.89), (0.43, 0.885)], 0.011)
    figure(cv, 0.27, 0.92, 0.36, d=1, pose='offer', coat='#f2ece0', robe='#f2ece0', skin=SKINS[2], hat='hair')
    figure(cv, 0.74, 0.92, 0.36, d=-1, pose='raise', coat='#e8dcc0', robe='#c87a3a', skin=SKINS[2], hat='hair')
    crowd = ((-0.20, 1, '#e8e0cc'), (-0.08, 1, '#a8783a'), (0.04, 1, '#f0ece0'), (0.14, 1, '#7a8a5a'), (0.86, -1, '#c8a878'), (0.98, -1, '#f0ece0'),
             (1.10, -1, '#8a5a3a'), (1.20, -1, '#d8c8a0'))
    for i, (x, d, c) in enumerate(crowd):
        figure(cv, x, 0.94 + 0.02 * (i % 2), 0.32, d=d, pose='stand', coat=c, robe=c, skin=SKINS[1 + i % 3], hat='hair')


@wonder('classical', 'town', people='none', tod='dawn', horizon=0.62)
def hz_kleroterion_of_the_athenian_agora(cv):
    if not ICON:
        agora_splash(cv)
        return
    for x in np.arange(0.0, 1.05, 0.12):
        S(cv, rect(x - 0.02, 0.22, x + 0.02, 0.62), hgrad('#fff0d0', '#c8a070', x - 0.02, x + 0.02), bv=0.006, gl=0.3, sh=0.2)
    S(cv, rect(-0.1, 0.18, 1.1, 0.23), '#f0dcb8', bv=0.004, gl=0.3, sh=0.3)
    cv.over(vgrad('#d8c08a', '#b89a66', 0.62, 1.0), band(0.62, 1.02))
    kleroterion(cv, 0.30, 0.76, 0.16, 0.86)
    dice(cv, [(0.24, 0.885), (0.31, 0.90), (0.84, 0.89), (0.78, 0.905)], 0.028)


def doge_splash(cv):
    cv.fill(vgrad('#5a98d8', '#e8f0f4', 0.0, 0.62))
    # behind: the campanile and the domes of San Marco
    S(cv, rect(-0.20, 0.10, -0.12, 0.60), vgrad('#b8604a', '#8a4030', 0.1, 0.6), bv=0.006, gl=0.2, sh=0.2)
    S(cv, rect(-0.21, 0.13, -0.11, 0.19), '#f0e8dc', bv=0.004, gl=0.3, sh=0.2)
    S(cv, poly([(-0.21, 0.13), (-0.11, 0.13), (-0.16, 0.02)]), '#5a9a7a', bv=0.006, gl=0.4, sh=0.2)
    for (x, r) in ((0.10, 0.06), (0.22, 0.05)):
        S(cv, ell(x, 0.36, r, r * 1.1) * band(-9, 0.37), '#7a9a8a', bv=0.01, gl=0.4, sh=0.2)
    doge_front(cv, 0.0, 1.22, 0.74, 0.22, 17)
    # the quay and the lagoon
    S(cv, rect(XL, 0.74, XR, 0.80), '#d8d0c0', bv=0.004, gl=0.3, sh=0.3)
    sea = band(0.80, 1.02)
    cv.over(vgrad('#4a8ab0', '#1e4a6a', 0.80, 1.0), sea)
    cv.add('#ffffff', lines([((x, y), (x + 0.06, y)) for x, y in zip(np.linspace(XL, XR, 26), np.tile([0.84, 0.90, 0.96, 0.87, 0.93], 6))], 0.003) * 0.4)
    # the two columns of the Piazzetta on the left
    for x in (-0.24, -0.08):
        S(cv, rect(x - 0.012, 0.36, x + 0.012, 0.74), hgrad('#e8e0d0', '#9a9284', x - 0.012, x + 0.012), bv=0.004, gl=0.3, sh=0.3)
        S(cv, rect(x - 0.02, 0.34, x + 0.02, 0.37), '#d8d0c0', bv=0.003, sh=0.2)
    # patricians in red robes going in under the arcade
    for i, x in enumerate((0.30, 0.36, 0.42, 0.56, 0.62)):
        figure(cv, x, 0.77, 0.12, d=1 if i < 3 else -1, pose='walk', coat='#b01e1e', robe='#b01e1e', skin=SKINS[1], hat='coif', hatc='#8a1414')
    # the gilded state barge with its red canopy, gondolas
    bx, wl = 0.56, 0.88
    S(cv, poly([(bx - 0.30, wl - 0.05), (bx + 0.30, wl - 0.05), (bx + 0.36, wl - 0.09), (bx + 0.26, wl + 0.02), (bx - 0.26, wl + 0.02)]), vgrad('#ffe080', '#a87818', wl - 0.09, wl + 0.02), bv=0.01, gl=0.8, sh=0.3)
    S(cv, rect(bx - 0.24, wl - 0.14, bx + 0.20, wl - 0.05), '#a81e1e', bv=0.006, gl=0.4, sh=0.3)
    S(cv, rect(bx - 0.26, wl - 0.16, bx + 0.22, wl - 0.13), GOLD, bv=0.004, gl=0.8, sh=0.2)
    cv.over('#c8a040', lines([((bx - 0.26 + k * 0.05, wl - 0.02), (bx - 0.30 + k * 0.05, wl + 0.06)) for k in range(11)], 0.003))
    for (x, y, d) in ((-0.10, 0.92, 1), (0.98, 0.86, -1), (1.16, 0.95, -1)):
        S(cv, poly([(x - 0.12, y), (x + 0.10, y), (x + 0.14, y - 0.035), (x + 0.08, y + 0.012), (x - 0.10, y + 0.012), (x - 0.14, y - 0.03)]), '#141418', bv=0.004, gl=0.6, sh=0.3)
        figure(cv, x + d * 0.08, y, 0.10, d=d, pose='brace', coat='#f0ece0', legs='#2a2a30', skin=SKINS[1], hat='hair')


@wonder('medieval', 'sea', people='none', tod='day', horizon=0.62)
def hz_doges_palace(cv):
    if not ICON:
        doge_splash(cv)
        return
    cv.fill(vgrad('#6aa8e0', '#e0eef6', 0.0, 0.80))
    doge_front(cv, 0.06, 0.94, 0.80, 0.18, 7)
    S(cv, rect(-0.1, 0.80, 1.1, 0.84), '#d8d0c0', bv=0.004, gl=0.3, sh=0.3)
    cv.over(vgrad('#4a8ab0', '#1e4a6a', 0.84, 1.0), band(0.84, 1.02))
    cv.add('#ffffff', lines([((x, y), (x + 0.08, y)) for x, y in ((0.1, 0.88), (0.5, 0.92), (0.7, 0.87), (0.3, 0.95))], mw(0.008, 0.003)) * 0.5)


def secret_ballot_splash(cv):
    room(cv, (0.0, 0.10, 1.0, 0.64), (0.5, 0.40), vgrad('#c8b898', '#a89878', 0.0, 0.64), vgrad('#6a4a2a', '#3a2414', 0.64, 1.0), ceil='#8a7a5a')
    for x in (0.08, 0.92, -0.14, 1.14):
        thin(cv, line([(x, 0.0), (x, 0.08)], 0.004), '#3a2a1a', sh=0)
        glowdot(cv, x, 0.10, 0.014, '#ffe090', 0.9)
        lightpool(cv, x, 0.25, 0.22, '#ffd070', 0.3)
    # the booths along the back wall
    for i, x in enumerate((0.20, 0.36, 0.52, 0.68)):
        booth(cv, x, 0.64, 0.14, 0.34, open_=(0.0, 0.6, 0.0, 0.0)[i])
    figure(cv, 0.385, 0.635, 0.26, d=1, pose='hold', coat='#2a2a30', legs='#3a3a40', skin=SKINS[1], hat='hair')
    # the queue of voters on the left
    hats = ('top', 'bowler', 'hair', 'top', 'cap')
    for i, x in enumerate((-0.20, -0.10, 0.00, 0.08)):
        figure(cv, x, 0.94 - 0.03 * i, 0.38 - 0.03 * i, d=1, pose='stand', coat=('#2a2a32', '#4a3a2a', '#3a3a44', '#5a4a3a')[i], legs='#2a2a30', skin=SKINS[(i % 3) + 1], hat=hats[i], hatc='#1a1a1e' if hats[i] in ('top', 'bowler') else None)
    # the presiding officer seals the black ballot box
    S(cv, rect(0.40, 0.70, 0.70, 0.74), '#5a3418', bv=0.006, gl=0.4, sh=0.4)
    for x in (0.42, 0.68):
        S(cv, rect(x - 0.01, 0.74, x + 0.01, 0.92), '#4a2a14', bv=0.003, gl=0.3, sh=0.3)
    ballot_box(cv, 0.55, 0.70, 0.14, 0.12)
    P = figure(cv, 0.74, 0.94, 0.40, d=-1, pose='offer', coat='#1a1a22', legs='#2a2a30', skin=SKINS[1], hat='hair', hatc='#6a6a6a')
    hx, hy = P['a1'][1]
    S(cv, rect(hx - 0.012, hy - 0.05, hx + 0.012, hy), '#6a3a1e', bv=0.003, gl=0.5, sh=0.2)
    glowdot(cv, 0.60, 0.63, 0.008, '#ff8a40', 0.6)
    # the clerks at a long table with the register
    for x in (1.00, 1.16):
        S(cv, rect(x + 0.03, 0.70, x + 0.06, 0.95), '#3a2414', bv=0.003, sh=0.2)
        figure(cv, x, 0.95, 0.40, d=-1, pose='sit', coat='#2a2a34', legs='#2a2a30', skin=SKINS[1], hat='hair')
    S(cv, rect(0.86, 0.74, XR, 0.78), '#6a4426', bv=0.006, gl=0.4, sh=0.4)
    for x in (0.89, 1.22):
        S(cv, rect(x - 0.012, 0.78, x + 0.012, 0.97), '#4a2e18', bv=0.004, gl=0.3, sh=0.3)
    S(cv, poly([(0.90, 0.72), (1.06, 0.72), (1.08, 0.76), (0.88, 0.76)]), '#f2e8cc', bv=0.003, gl=0.3, sh=0.3)
    D(cv, rect(0.975, 0.72, 0.985, 0.76), '#2a5a3a')


@wonder('industrial', 'town', national=True, people='none', tod='day', horizon=0.86)
def hz_capstone_ballot(cv):
    if not ICON:
        secret_ballot_splash(cv)
        return
    m = rect(0.12, 0.40, 0.88, 0.90)
    S(cv, m, vgrad('#c0583a', '#7a3020', 0.40, 0.90), bv=0.01, gl=0.15, sh=0.4)
    cv.over('#6a2818', lines([((0.12, y), (0.88, y)) for y in np.arange(0.42, 0.90, 0.022)], mw(0.005, 0.002)) * m * 0.35)
    S(cv, poly([(0.10, 0.40), (0.90, 0.40), (0.80, 0.32), (0.20, 0.32)]), '#5a3a3a', bv=0.006, gl=0.3, sh=0.3)
    # the clock tower
    t = rect(0.40, 0.08, 0.60, 0.40)
    S(cv, t, vgrad('#c8603e', '#8a3a22', 0.08, 0.40), bv=0.01, gl=0.2, sh=0.4)
    S(cv, poly([(0.38, 0.10), (0.62, 0.10), (0.50, -0.02)]), '#4a4a52', bv=0.008, gl=0.4, sh=0.3)
    S(cv, ell(0.50, 0.20, 0.065), '#f4ecd8', bv=0.008, gl=0.4, sh=0.3)
    D(cv, ring(0.50, 0.20, 0.065, 0.065, mw(0.01, 0.004)), '#c8a060')
    cv.over('#1a1a1a', union(line([(0.50, 0.20), (0.50, 0.155)], mw(0.010, 0.004)), line([(0.50, 0.20), (0.535, 0.215)], mw(0.010, 0.004))))
    # the great arched door with sandstone dressings and the carved sealed box above it
    D(cv, rarch(0.50, 0.66, 0.30, 0.92), '#e0c08a')
    D(cv, rarch(0.50, 0.66, 0.24, 0.90), '#3a2010', depth=-1)
    cv.over('#2a1408', rect(0.499, 0.60, 0.501, 0.90))
    S(cv, rect(0.36, 0.44, 0.64, 0.56), '#e0c08a', bv=0.008, gl=0.3, sh=0.35)
    S(cv, rect(0.42, 0.47, 0.58, 0.54), '#d0b07a', bv=0.006, gl=0.3, sh=0.2)
    D(cv, rect(0.47, 0.465, 0.53, 0.475), '#7a5a30', depth=-1)
    S(cv, ell(0.50, 0.508, 0.022), WAXC, bv=0.006, gl=0.6, sh=0.3)
    for x in (0.22, 0.78):
        D(cv, rarch(x, 0.52, 0.10, 0.70), '#2a3040', depth=-1)
        D(cv, sub(rarch(x, 0.515, 0.13, 0.71), rarch(x, 0.52, 0.10, 0.70)), '#e0c08a')
    S(cv, rect(0.06, 0.90, 0.94, 0.94), '#a8a090', bv=0.004, gl=0.3, sh=0.3)


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_jv', procs=4)
