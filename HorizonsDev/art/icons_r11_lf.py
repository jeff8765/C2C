"""Round 11 "Grandeur" - thread LF "the Frost" (ice trade, artificial cold, cryogenics, cold in space): 9 buildings,
3 World Wonders, 1 capstone National Wonder (icon + splash).  Painter r11-art-b6, 2026-11-28.
Requests: staging/LF/art_LF.tsv (tech icons are another painter's), facts: staging/LF/notes_LF.md.

    python icons_r11_lf.py [ids] [--procs 4]                        -> art/out/r11_lf/ icons, sheets, lint
    $env:PAINT_MODE='splash'; python icons_r11_lf.py; Remove-Item Env:PAINT_MODE
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_world_b import blade                     # round-8 helper (tapering ribbon)
from icons_r8_threads_a import hat_m, HATC             # round-8 hats (top hat, bowler ...)
import kit_people as KP

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)


# ===================================================================================== own motifs
def xl(pad=0.04):
    return pad if ICON else XMIN - 0.05


def xr(pad=0.04):
    return 1 - pad if ICON else XMAX + 0.05


MORE_POSES = {
    'work': dict(h=(0.10, 0.80), n=(0.07, 0.70), p=(-0.02, 0.44), l1=[(0.10, 0.24), (0.14, 0.0)], l2=[(-0.04, 0.23), (-0.08, 0.0)],
                 a1=[(0.16, 0.54), (0.28, 0.46)], a2=[(0.12, 0.54), (0.24, 0.42)]),
    'point': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                  a1=[(0.16, 0.76), (0.32, 0.84)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
    'lift': dict(h=(0.02, 0.92), n=(0.01, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                 a1=[(0.14, 0.74), (0.22, 0.86)], a2=[(0.10, 0.74), (0.18, 0.86)]),
}


def figure(cv, cx, base, s, d=1, pose='stand', coat='#7a3a2a', legs=None, skin=None, hat='hair', hatc=None):
    """r11kit.person plus the round-8 hats (top, bowler, ...) and the extra poses above"""
    J = dict(MORE_POSES.get(pose) or POSES.get(pose)) if isinstance(pose, str) else dict(pose)
    P, T = pz(cx, base, s, d, **J)
    skin = SKINS[1] if skin is None else skin
    hx, hy = P['h']
    hr = s * 0.077
    back, top = (hat_m(hx, hy, hr, hat, d) if (hat in HATC and hat not in HEADGEAR) else (None, None))
    hc = HATC.get(hat, '#2a1e16') if hatc is None else hatc

    def before():
        if back is not None:
            S(cv, back, hc, bv=hr * 0.4, gl=0.25, sh=0.1, ol=0.45)

    def mid():
        if hat in HEADGEAR and hat != 'none':
            headgear(cv, hat, hx, hy, s, d, hatc)
        elif top is not None:
            KP.put_on(cv, hat, top, hc, hx, hy, hr, d, skin)
    fig(cv, P, s, coat, legc=legs, skin=skin, feet='#2a2018', mid=mid, before=before)
    return P


def palm_tree(cv, x, base, h, lean=0.0, col='#4a8a3a', trunk='#7a6248'):
    top = (x + lean * h, base - h)
    S(cv, taper([(x, base), (x + lean * h * 0.5, base - h * 0.5), top], h * 0.06, h * 0.035), trunk, bv=0.006, sh=0.25)
    for a in (-160, -125, -90, -55, -20, 15, 195):
        ex, ey = top[0] + h * 0.36 * math.cos(math.radians(a)), top[1] + h * 0.36 * math.sin(math.radians(a)) + h * 0.12
        mx, my = top[0] + h * 0.22 * math.cos(math.radians(a)), top[1] + h * 0.22 * math.sin(math.radians(a)) - h * 0.04
        S(cv, blade(bez(top, (mx, my), (ex, ey), 12), h * 0.09, 0.0), col, bv=0.006, gl=0.2, sh=0.25, ol=0.45)


def vapour(cv, x, y, s, n=5, drift=(0.03, 0.03), a=0.75, col='#f4faff'):
    m = Z()
    for i in range(n):
        m = union(m, ell(x + drift[0] * i * s / 0.1, y + drift[1] * i * s / 0.1, s * (0.30 + 0.10 * i), s * (0.22 + 0.07 * i), soft=4.0))
    cv.over(col, m * a)


def snowflake(cv, cx, cy, r, col='#f4fbff'):
    segs = []
    for k in range(6):
        a = math.radians(90 + 60 * k)
        ca, sa = math.cos(a), -math.sin(a)
        segs.append(((cx, cy), (cx + ca * r, cy + sa * r)))
        for t, L in ((0.45, 0.32), (0.72, 0.22)):
            px, py = cx + ca * r * t, cy + sa * r * t
            for b in (-1, 1):
                bb = a + b * math.radians(50)
                segs.append(((px, py), (px + math.cos(bb) * r * L, py - math.sin(bb) * r * L)))
    S(cv, lines(segs, max(r * 0.12, mw(0.014, 0.006))), col, bv=r * 0.04, gl=0.8, sh=0.25, ol=0.5)


def animal_sil(kind, cx, cy, s):
    """a small silhouette mask: horse | rhino | condor (box of height s)"""
    if kind == 'horse':
        body = ell(cx, cy, s * 0.30, s * 0.13)
        neck = poly([(cx + s * 0.16, cy - s * 0.06), (cx + s * 0.30, cy - s * 0.32), (cx + s * 0.40, cy - s * 0.28), (cx + s * 0.28, cy + s * 0.02)])
        head = ell(cx + s * 0.40, cy - s * 0.26, s * 0.10, s * 0.05)
        legs = lines([((cx + k, cy + s * 0.08), (cx + k, cy + s * 0.40)) for k in (-s * 0.22, -s * 0.14, s * 0.14, s * 0.22)], s * 0.06)
        tail = line([(cx - s * 0.28, cy - s * 0.04), (cx - s * 0.38, cy + s * 0.22)], s * 0.06)
        return union(body, neck, head, legs, tail)
    if kind == 'rhino':
        body = ell(cx, cy + s * 0.02, s * 0.34, s * 0.19)
        head = poly([(cx + s * 0.22, cy - s * 0.10), (cx + s * 0.48, cy + s * 0.02), (cx + s * 0.46, cy + s * 0.14), (cx + s * 0.22, cy + s * 0.12)])
        horn = poly([(cx + s * 0.38, cy - s * 0.02), (cx + s * 0.46, cy - s * 0.20), (cx + s * 0.46, cy + s * 0.0)])
        legs = lines([((cx + k, cy + s * 0.12), (cx + k, cy + s * 0.36)) for k in (-s * 0.22, -s * 0.10, s * 0.10, s * 0.20)], s * 0.09)
        return union(body, head, horn, legs)
    # condor with spread wings
    wings = poly([(cx - s * 0.50, cy - s * 0.04), (cx - s * 0.30, cy - s * 0.14), (cx, cy - s * 0.06), (cx + s * 0.30, cy - s * 0.14), (cx + s * 0.50, cy - s * 0.04),
                  (cx + s * 0.42, cy + s * 0.02), (cx + s * 0.46, cy + s * 0.06), (cx + s * 0.10, cy + s * 0.06), (cx, cy + s * 0.14), (cx - s * 0.10, cy + s * 0.06),
                  (cx - s * 0.46, cy + s * 0.06), (cx - s * 0.42, cy + s * 0.02)])
    head = ell(cx, cy - s * 0.12, s * 0.05)
    return union(wings, head)


def dewar(cv, cx, base, w, h, col='#a8b2bc', lid_open=False, frost=True):
    """a squat liquid-nitrogen storage dewar"""
    top = base - h
    body = union(rrect(cx - w / 2, top + w * 0.08, cx + w / 2, base, w * 0.12), ell(cx, top + w * 0.1, w / 2, w * 0.12))
    S(cv, body, hgrad(lighten(col, 0.35), darken(col, 0.4), cx - w / 2, cx + w / 2), bv=w * 0.12, gl=0.8, sh=0.4)
    D(cv, rect(cx - w / 2, base - h * 0.35, cx + w / 2, base - h * 0.30) * body, darken(col, 0.2))
    if lid_open:
        S(cv, ell(cx, top + w * 0.08, w * 0.34, w * 0.08), '#2a3640', bv=0.004, sh=0, ol=0.5)
        S(cv, rot(ell(cx + w * 0.42, top - w * 0.12, w * 0.24, w * 0.07), -60, cx + w * 0.42, top - w * 0.12), '#e8f0f6', bv=0.008, gl=0.6, sh=0.3)
    else:
        S(cv, union(ell(cx, top + w * 0.05, w * 0.30, w * 0.08), rect(cx - w * 0.12, top - w * 0.04, cx + w * 0.12, top + w * 0.06)), '#e8f2f8' if frost else '#c8ccd2', bv=0.008, gl=0.8, sh=0.2)
    if frost:
        cv.add('#ffffff', inter(body, band(top, top + w * 0.25)) * 0.35)


# ===================================================================================== Renaissance / Industrial
@building('renaissance', 'interior')
def hz_sorbet_house(cv):
    walnut = '#5a3420'
    S(cv, ell(0.56, 0.30, 0.17, 0.20), rgrad(0.52, 0.26, 0.24, '#f0d070', '#9a7020'), bv=0.03, gl=0.8, sh=0.35)   # gilt mirror
    D(cv, ell(0.56, 0.30, 0.13, 0.16), vgrad('#d8e4ea', '#8a9aa8', 0.14, 0.46), gl=0.9)
    S(cv, rect(0.04, 0.60, 0.96, 0.92), vgrad(lighten(walnut, 0.1), darken(walnut, 0.3), 0.6, 0.92), bv=0.01, gl=0.3, sh=0.4)   # the counter
    S(cv, rect(0.02, 0.57, 0.98, 0.61), lighten(walnut, 0.2), bv=0.006, gl=0.5, sh=0.3)
    for x in (0.18, 0.50, 0.82):
        D(cv, rrect(x - 0.11, 0.66, x + 0.11, 0.86, 0.03), darken(walnut, 0.15), depth=-1)
        D(cv, ring(x, 0.76, 0.04, 0.05, mw(0.01, 0.004)), '#c8a040')
    for x, scoop in ((0.18, '#f2a8b8'), (0.34, '#f4e078'), (0.50, '#b8e0a8')):          # three tall glasses of sorbet
        S(cv, union(rect(x - 0.012, 0.44, x + 0.012, 0.55), ell(x, 0.555, 0.05, 0.014)), '#d8eaf0', bv=0.004, gl=0.9, sh=0.3, ol=0.4)
        S(cv, poly([(x - 0.07, 0.30), (x + 0.07, 0.30), (x + 0.02, 0.45), (x - 0.02, 0.45)]), '#e4f2f6', bv=0.008, gl=0.9, sh=0.3, ol=0.45)
        S(cv, union(ell(x, 0.28, 0.07, 0.06), ell(x, 0.23, 0.05, 0.05)), scoop, bv=0.02, gl=0.4, sh=0.15)
    S(cv, union(rect(0.64, 0.30, 0.90, 0.56), ell(0.77, 0.30, 0.13, 0.03)), vgrad('#9a6a3a', '#5a3a1e', 0.3, 0.56), bv=0.012, gl=0.3, sh=0.4)   # the freezing tub
    D(cv, union(rect(0.64, 0.36, 0.90, 0.38), rect(0.64, 0.49, 0.90, 0.51)), '#3a3a40')
    cv.over('#e8f6ff', ell(0.77, 0.30, 0.12, 0.025))
    S(cv, union(rect(0.71, 0.18, 0.83, 0.30), ell(0.77, 0.18, 0.06, 0.015)), hgrad('#e8ecf0', '#7a8088', 0.71, 0.83), bv=0.012, gl=0.8, sh=0.2)   # pewter pot
    S(cv, line([(0.77, 0.17), (0.77, 0.10), (0.82, 0.08)], mw(0.014, 0.006)), '#5a3a1e', bv=0.004, sh=0.2)


@building('industrial', 'snow', tod='day')
def hz_ice_warehouse(cv):
    wood = '#8a8478'
    b = house(cv, 0.44, 0.84, 0.62, 0.50, wall=wood, roof='gable', roofc='#4a4a52', rh=0.14, windows='none', door=False)
    cv.over(darken(wood, 0.35), lines([((x, b['top']), (x, 0.84)) for x in np.arange(b['x0'] + 0.03, b['x1'], 0.04)], mw(0.005, 0.002)) * rect(b['x0'], b['top'], b['x1'], 0.84) * 0.6)
    S(cv, rect(b['x0'] - 0.02, b['top'] - 0.005, b['x1'] + 0.02, b['top'] + 0.03), darken(wood, 0.2), bv=0.006, sh=0.3)   # the thick double wall shows at the eaves
    door = rect(0.28, 0.46, 0.60, 0.84)
    D(cv, door, '#2a2018', depth=-1)
    for r in range(4):                                                                 # stacked ice under straw, seen through the door
        y0 = 0.50 + r * 0.085
        cv.over('#d8b048', rect(0.30, y0, 0.58, y0 + 0.022))
        for c in range(3):
            x0 = 0.305 + c * 0.093
            S(cv, rect(x0, y0 + 0.024, x0 + 0.085, y0 + 0.082), vgrad('#eaf8ff', '#8ac0dc', y0, y0 + 0.08), bv=0.006, gl=0.8, sh=0, ol=0.35)
    S(cv, rect(0.25, 0.44, 0.63, 0.47), darken(wood, 0.3), bv=0.004, sh=0.2)
    S(cv, poly([(0.62, 0.84), (0.96, 0.92), (0.96, 0.96), (0.62, 0.88)]), '#7a5a3a', bv=0.006, sh=0.3)   # the ramp, a block coming up it
    ice_block(cv, 0.84, 0.84, 0.14, tongs=False)
    cv.over('#d8b048', ell(0.84, 0.92, 0.10, 0.02) * 0.7)


@wonder('industrial', 'sea', tod='noon', horizon=0.62, water='#1a5aa8', flank='palms', people='none')
def hz_ice_house_of_madras(cv):
    sand = '#e8d098'
    cv.over(vgrad(lighten(sand, 0.06), darken(sand, 0.1), 0.70, 1.0), band(0.70, 1.02))
    cv.add('#ffffff', line([(xl(0.0), 0.705), (xr(0.0), 0.71)], mw(0.012, 0.005)) * 0.7)
    for (x, h, l) in ((0.08, 0.46, 0.05), (0.92, 0.42, -0.06)):
        palm_tree(cv, x, 0.86, h, l, col='#3a8a3a')
    white = '#f6f4ee'
    body = union(rect(0.24, 0.34, 0.76, 0.84), ell(0.5, 0.84, 0.26, 0.03))                # the round, thick-walled ice house
    S(cv, body, hgrad('#ffffff', '#b8b4a8', 0.24, 0.76), bv=0.03, gl=0.3, sh=0.45)
    S(cv, union(rect(0.22, 0.30, 0.78, 0.35), ell(0.5, 0.35, 0.28, 0.02)), hgrad('#ffffff', '#a8a498', 0.22, 0.78), bv=0.008, sh=0.3)   # parapet
    for x in np.arange(0.25, 0.77, 0.03):                                               # balustrade
        S(cv, union(rect(x - 0.005, 0.26, x + 0.005, 0.31), ell(x, 0.285, 0.009, 0.014)), hgrad('#ffffff', '#c0bcb0', 0.22, 0.78), bv=0.003, sh=0.1, ol=0.35)
    S(cv, rect(0.22, 0.245, 0.78, 0.262), white, bv=0.004, sh=0.2)
    S(cv, union(rect(0.44, 0.17, 0.56, 0.25), ell(0.5, 0.17, 0.06, 0.02)), hgrad('#ffffff', '#b8b4a8', 0.44, 0.56), bv=0.008, sh=0.3)   # the stair turret on the roof
    D(cv, rect(0.24, 0.56, 0.76, 0.58), '#d8d4c8')
    for row, y in enumerate((0.38, 0.62)):
        for x in (0.32, 0.43, 0.57, 0.68):
            wx = 0.5 + (x - 0.5) * (1.0 if abs(x - 0.5) < 0.1 else 0.95)
            D(cv, union(rect(wx - 0.016, y + 0.02, wx + 0.016, y + 0.13), ell(wx, y + 0.02, 0.016, 0.016)), '#3a4a5a', depth=-1)
    D(cv, union(rect(0.46, 0.74, 0.54, 0.84), ell(0.5, 0.74, 0.04, 0.03)), '#4a3a2a', depth=-1)
    if not ICON:
        ship(cv, -0.06, 0.60, 0.34, kind='sail', d=1, hull='#2a2420', trim='#e8e0c8')
        S(cv, poly([(1.02, 0.74), (1.22, 0.74), (1.20, 0.78), (1.04, 0.78)]), '#8a6a42', bv=0.006, sh=0.3)    # the surf boat
        for i, x in enumerate((0.84, 0.98, 1.12)):
            P = person(cv, x, 0.94 + 0.01 * (i % 2), 0.20, d=-1, pose='carry', coat='#6a4a34', legs='#f4f0e4', skin=SKINS[3], head='turban', headc='#f4f0e4')
            hx, hy = P['a1'][1]
            S(cv, rect(hx - 0.05, hy - 0.06, hx + 0.03, hy + 0.0), '#c8a868', bv=0.006, sh=0.2)
            cv.add('#e8f8ff', rect(hx - 0.04, hy - 0.05, hx + 0.02, hy - 0.04) * 0.6)


@building('industrial', 'industrial', tod='day')
def hz_air_separation_plant(cv):
    b = house(cv, 0.24, 0.86, 0.40, 0.30, wall=BRICK, roof='sawtooth', roofc='#5a5a62', courses='brick', windows='arched', door=False)
    for x, h in ((0.56, 0.70), (0.68, 0.62)):                                          # the two distillation columns
        S(cv, union(rect(x - 0.045, 0.86 - h, x + 0.045, 0.86), ell(x, 0.86 - h, 0.045, 0.02)), hgrad('#f4f6f8', '#7a8088', x - 0.045, x + 0.045), bv=0.02, gl=0.9, sh=0.4)
        D(cv, union(*[rect(x - 0.045, y, x + 0.045, y + 0.008) for y in np.arange(0.86 - h + 0.08, 0.84, 0.10)]), '#9aa0a8')
        cv.over('#4a4e56', line([(x + 0.05, 0.86 - h + 0.04), (x + 0.05, 0.86)], mw(0.006, 0.0025)) * 0.8)
    vapour(cv, 0.56, 0.12, 0.05, drift=(0.04, -0.02))
    S(cv, union(rect(0.76, 0.66, 0.96, 0.86), ell(0.86, 0.66, 0.10, 0.035)), hgrad('#ffffff', '#a8b0b8', 0.76, 0.96), bv=0.03, gl=0.7, sh=0.4)   # squat white tank
    thin(cv, lines([((0.44, 0.70), (0.52, 0.70)), ((0.60, 0.78), (0.76, 0.78)), ((0.72, 0.30), (0.72, 0.30))], mw(0.014, 0.006)), '#d8e4ec', sh=0.2)
    cv.add('#ffffff', line([(0.60, 0.78), (0.76, 0.78)], mw(0.02, 0.008)) * 0.3)


@wonder('industrial', 'interior', people='none')
def hz_kamerlingh_onnes_laboratory(cv):
    cv.fill(vgrad('#9a4a36', '#5a2a20', 0.0, 0.80))                                    # brick laboratory wall
    cv.over('#4a2018', lines([((XMIN, y), (XMAX, y)) for y in np.arange(0.02, 0.8, 0.035)], mw(0.004, 0.0015)) * 0.35)
    cv.over(vgrad('#6a5a4a', '#2a2018', 0.80, 1.0), band(0.80, 1.02))
    if not ICON:                                                                         # tall windows, evening over the canal
        for x in (-0.14, 1.14):
            m = union(rect(x - 0.07, 0.10, x + 0.07, 0.62), ell(x, 0.10, 0.07))
            cv.over(vgrad('#f0b070', '#6a7aa0', 0.04, 0.62), m)
            cv.over('#2a1a14', lines([((x, 0.04), (x, 0.62)), ((x - 0.07, 0.36), (x + 0.07, 0.36))], 0.006) * m)
            cv.glow(m, '#ffc880', 0.05, 0.4)
    thin(cv, lines([((xl(0.0), 0.16), (xr(0.0), 0.16)), ((xl(0.0), 0.20), (xr(0.0), 0.20))], mw(0.014, 0.006)), '#8a7a5a', sh=0.25)   # pipes along the wall
    thin(cv, lines([((0.16, 0.20), (0.16, 0.66)), ((0.86, 0.16), (0.86, 0.60))], mw(0.014, 0.006)), BRASS, sh=0.25)
    for x, y in ((0.16, 0.34), (0.86, 0.30)):
        S(cv, ell(x, y, 0.06), '#f4f0e4', bv=0.008, gl=0.6, sh=0.3)
        S(cv, ring(x, y, 0.06, 0.06, mw(0.014, 0.006)), BRASS, bv=0.004, gl=0.8, sh=0)
        cv.over('#2a2a2a', line([(x, y), (x + 0.03, y - 0.03)], mw(0.01, 0.004)))
    for k in (-1, 0, 1):                                                                # iron stand
        S(cv, line([(0.50, 0.70), (0.50 + k * 0.20, 0.90)], mw(0.022, 0.009)), IRON, bv=0.006, sh=0.35)
    S(cv, rect(0.34, 0.68, 0.66, 0.72), IRON, bv=0.006, sh=0.35)
    outer = union(rect(0.38, 0.22, 0.62, 0.66), ell(0.5, 0.66, 0.12, 0.04))               # the nested glass vessels
    cv.over('#d8eef8', outer * 0.30)
    S(cv, ring(0.5, 0.44, 0.12, 0.22, mw(0.01, 0.004)) * 0, '#ffffff')
    cv.over('#f4fbff', union(rect(0.38, 0.22, 0.392, 0.66), rect(0.608, 0.22, 0.62, 0.66)) * 0.8)
    cv.over('#e8f6ff', union(rect(0.43, 0.26, 0.44, 0.64), rect(0.56, 0.26, 0.57, 0.64)) * 0.6)
    liq = union(rect(0.44, 0.56, 0.56, 0.63), ell(0.5, 0.63, 0.06, 0.02))
    cv.glow(liq, '#c8a8ff', 0.05, 0.9)
    cv.over(vgrad('#e8dcff', '#a888f0', 0.56, 0.65), liq)
    cv.add('#ffffff', rect(0.40, 0.26, 0.41, 0.60) * 0.6)
    S(cv, union(rect(0.36, 0.18, 0.64, 0.23), rect(0.47, 0.10, 0.53, 0.18)), vgrad('#f0cc70', '#8a6020', 0.10, 0.23), bv=0.01, gl=0.8, sh=0.35)   # brass head and tubes
    thin(cv, line([(0.53, 0.12), (0.70, 0.12), (0.70, 0.04)], mw(0.014, 0.006)), BRASS, sh=0.2)
    if not ICON:
        figure(cv, 0.26, 0.96, 0.40, d=1, pose='work', coat='#2a2a30', legs='#2a2a30', hat='hair', hatc='#e8e4dc')
        figure(cv, 0.76, 0.96, 0.36, d=-1, pose='work', coat='#5a4a3a', legs='#2a2a30', hat='hair')
        figure(cv, 0.88, 0.94, 0.38, d=-1, pose='stand', coat='#3a3a44', legs='#2a2a30', hat='hair')
        for x in (-0.20, 1.24):                                                          # compressors on the floor
            S(cv, rect(x - 0.06, 0.70, x + 0.06, 0.86), '#4a4e56', bv=0.008, sh=0.35)
            wheel(cv, x, 0.66, 0.06, col='#3a3a40', spokes=6)


@wonder('industrial', 'town', national=True, tod='day', people='none', ground='#9a8a6a')
def hz_capstone_frost(cv):
    if ICON:                                                                            # the emblem: snowflake in a cogwheel, laurel
        K.interior(cv, '#142238', '#4a6a96', 0.5, 0.48)
        laurel(cv, 0.5, 0.52, 0.80, col='#d8b04a')
        gear(cv, 0.5, 0.48, 0.56, col='#8aa0b8', teeth=12, hole=0.0)
        S(cv, ell(0.5, 0.48, 0.19), rgrad(0.46, 0.44, 0.26, '#3a6aa8', '#14284a'), bv=0.02, gl=0.4, sh=0, ol=0.5)
        snowflake(cv, 0.5, 0.48, 0.16)
        return
    stone = '#d8cfbc'                                                                   # Paris 1908: the congress hall, delegates on the steps
    for i in range(4):
        S(cv, rect(0.12 - i * 0.04, 0.70 + i * 0.04, 0.88 + i * 0.04, 0.74 + i * 0.04), darken(stone, 0.05 * i), bv=0.006, sh=0.3)
    S(cv, rect(0.16, 0.28, 0.84, 0.70), vgrad(lighten(stone, 0.06), darken(stone, 0.15), 0.28, 0.70), bv=0.01, sh=0.4)
    S(cv, poly([(0.12, 0.29), (0.5, 0.12), (0.88, 0.29)]), stone, bv=0.01, gl=0.2, sh=0.35)
    for x in np.arange(0.20, 0.84, 0.08):
        S(cv, rect(x - 0.016, 0.31, x + 0.016, 0.70), lighten(stone, 0.08), bv=0.008, sh=0.3)
    D(cv, union(rect(0.44, 0.50, 0.56, 0.70), ell(0.5, 0.50, 0.06)), '#3a2a20', depth=-1)
    gear(cv, 0.5, 0.22, 0.12, col='#8aa0b8', teeth=12, hole=0.0)
    snowflake(cv, 0.5, 0.22, 0.04)
    for x in (0.06, 0.94):
        for y in (0.30, 0.42):
            cv.over('#c8a040', arc(x, y, 0.10, 0.04, 0, 180, 0.008) * 0.8)              # garlands of bunting
    for i, x in enumerate((0.26, 0.34, 0.42, 0.58, 0.66, 0.74)):
        figure(cv, x, 0.80 + (0.04 if i % 2 else 0.0), 0.18, d=1 if x < 0.5 else -1, pose='stand', coat=('#1e1e24', '#2a2a32', '#3a3030')[i % 3],
               legs='#1e1e24', hat='top' if i % 2 == 0 else 'bowler')
    for x in (-0.16, -0.06):                                                             # autumn trees
        K.tree(cv, x, 0.86, 0.30, kind='round', leaf='#d8902a')
    S(cv, rect(1.02, 0.56, 1.26, 0.80), '#f2f2ee', bv=0.01, gl=0.3, sh=0.4)               # the refrigerated railway wagon on show
    D(cv, union(*[rect(x, 0.60, x + 0.04, 0.70) for x in (1.06, 1.16)]), '#c8d8e4')
    for x in (1.06, 1.22):
        wheel(cv, x, 0.82, 0.03, col='#2a2a2a', spokes=6)
    S(cv, rect(0.98, 0.84, 1.30, 0.86), '#5a5a5a', bv=0.003, sh=0.2)
    cv.add('#e8f6ff', rect(1.02, 0.56, 1.26, 0.58) * 0.5)


# ===================================================================================== Atomic
@building('atomic', 'lab')
def hz_cryobank(cv):
    cv.over('#a8d0ea', band(0.0, 0.76) * 0.45)
    cv.over('#7aa8c8', band(0.76, 1.02) * 0.35)
    D(cv, union(*[rect(x - 0.002, 0.0, x + 0.002, 0.76) for x in (0.33, 0.66)]), '#c8dcea')
    dewar(cv, 0.18, 0.80, 0.22, 0.26, col='#7a92aa')
    dewar(cv, 0.82, 0.80, 0.22, 0.26, col='#7a92aa')
    dewar(cv, 0.50, 0.90, 0.32, 0.38, col='#7a92aa', lid_open=True)
    vapour(cv, 0.46, 0.48, 0.08, n=6, drift=(-0.03, -0.035), a=0.95, col='#ffffff')
    vapour(cv, 0.40, 0.56, 0.06, n=5, drift=(-0.035, 0.05), a=0.85, col='#f4fbff')
    cv.over('#ffffff', blur(ell(0.40, 0.90, 0.20, 0.035), 0.02) * 0.7)
    S(cv, rrect(0.60, 0.68, 0.72, 0.84, 0.01), '#e8d8a0', bv=0.006, gl=0.4, sh=0.3)      # a rack of vials lifted out
    D(cv, union(*[rect(0.62 + 0.025 * i, 0.70, 0.635 + 0.025 * i, 0.76) for i in range(4)]), '#5a8ac8')


@wonder('atomic', 'lab', people='none')
def hz_frozen_zoo(cv):
    if not ICON:                                                                        # the window on the paddock
        m = rect(0.98, 0.10, 1.24, 0.56)
        cv.over(vgrad('#9ad0f0', '#e8f0e0', 0.10, 0.40), m)
        cv.over(vgrad('#8ac060', '#5a9a3a', 0.40, 0.56), rect(0.98, 0.40, 1.24, 0.56))
        palm_tree(cv, 1.20, 0.44, 0.26, -0.05, col='#3a8a3a')
        horse(cv, 1.06, 0.52, 0.10, d=1, col='#c8a066', legs='stand', head='high', tail='hang')
        S(cv, animal_sil('rhino', 1.18, 0.49, 0.10), '#b8b4ac', bv=0.006, gl=0.3, sh=0.2)
        cv.over('#e8ecf0', union(rect(0.97, 0.09, 1.25, 0.11), rect(0.97, 0.55, 1.25, 0.57), rect(0.97, 0.09, 0.99, 0.57), rect(1.10, 0.09, 1.12, 0.57), rect(1.23, 0.09, 1.25, 0.57)))
        figure(cv, -0.10, 0.94, 0.48, d=1, pose='lift', coat='#f4f6f8', legs='#4a4a54', hat='hair', hatc='#c8c8c8')
        S(cv, rect(-0.06, 0.40, 0.04, 0.46), '#c8ccd2', bv=0.004, sh=0.2)
        vapour(cv, 0.02, 0.48, 0.05, drift=(0.02, -0.03), a=0.6)
        dewar(cv, -0.20, 0.90, 0.16, 0.20, lid_open=True)
    steel = '#7a8ea4'                                                                    # the cutaway cryotank
    outer = union(rect(0.18, 0.20, 0.82, 0.86), ell(0.5, 0.20, 0.32, 0.07), ell(0.5, 0.86, 0.32, 0.06))
    S(cv, outer, hgrad(lighten(steel, 0.35), darken(steel, 0.45), 0.18, 0.82), bv=0.04, gl=0.8, sh=0.45)
    cut = rect(0.235, 0.28, 0.765, 0.80)
    D(cv, cut, '#1a2a3a', depth=-1)
    cv.over(vgrad('#2a4a6a', '#0e1a2a', 0.28, 0.80), cut)
    cv.add('#bfe8ff', blur(cut, 0.02) * band(0.70, 0.80) * 0.4)
    for i, (x, kind) in enumerate(((0.36, 'horse'), (0.50, 'rhino'), (0.64, 'condor'))):  # three frosted vials, each a species
        x = 0.5 + (x - 0.5) * 1.12
        v = rrect(x - 0.068, 0.32, x + 0.068, 0.76, 0.05)
        S(cv, v, vgrad('#f4fbff', '#a8d0e8', 0.32, 0.76), bv=0.015, gl=0.9, sh=0.3, ol=0.45)
        S(cv, rect(x - 0.072, 0.30, x + 0.072, 0.36), '#d8a83a', bv=0.006, gl=0.6, sh=0.15)
        S(cv, animal_sil(kind, x - 0.008 if kind != 'condor' else x, 0.54, 0.16 if kind != 'condor' else 0.15), '#b8701a', bv=0.004, gl=0.3, sh=0, ol=0.5)
    cv.add('#ffffff', cut * band(0.28, 0.34) * 0.25)
    S(cv, ell(0.5, 0.18, 0.30, 0.06), '#e8f2f8', bv=0.01, gl=0.8, sh=0.2)
    vapour(cv, 0.40, 0.10, 0.04, n=4, drift=(0.03, -0.02), a=0.6)


@building('information', 'lab')
def hz_atom_trapping_laboratory(cv):
    cv.mul(band(-1, 2), 0.30)                                                            # a darkened optics room
    S(cv, poly([(0.02, 0.92), (0.10, 0.52), (0.90, 0.52), (0.98, 0.92)]), vgrad('#2a2c32', '#121316', 0.52, 0.92), bv=0.01, gl=0.2, sh=0.4)   # optical table
    cv.over('#3a3c44', ells([(x, y, 0.004, 0.003) for y in np.arange(0.56, 0.90, 0.05) for x in np.arange(0.10, 0.92, 0.05)]) * 0.9)
    c = (0.50, 0.58)
    beams = [((0.10, 0.70), (0.90, 0.46)), ((0.10, 0.46), (0.90, 0.70)), ((0.50, 0.16), (0.50, 0.86))]
    for p0, p1 in beams:
        m = line([p0, p1], mw(0.014, 0.005))
        cv.glow(m, '#ff2a2a', 0.02, 0.7)
        cv.add('#ff6a5a', m * 0.9)
    for (x, y) in ((0.10, 0.70), (0.90, 0.46), (0.10, 0.46), (0.90, 0.70), (0.50, 0.86)):   # mirror mounts
        S(cv, rect(x - 0.012, y, x + 0.012, y + 0.10), '#5a5c64', bv=0.004, gl=0.5, sh=0.3)
        S(cv, ell(x, y, 0.035), '#c8ccd4', bv=0.008, gl=0.9, sh=0.2)
    S(cv, union(rect(0.42, 0.50, 0.58, 0.66), rect(0.48, 0.66, 0.52, 0.76)), '#a8d8ee', bv=0.01, gl=0.9, sh=0.3, ol=0.4)   # glass vacuum cell
    cv.over('#0a0a10', rect(0.43, 0.51, 0.57, 0.65) * 0.5)
    cv.glow(ell(*c, 0.03), '#ff9a8a', 0.05, 1.0)
    glowdot(cv, *c, 0.016, '#ffd0c8', 1.0)
    S(cv, union(rect(0.44, 0.16, 0.56, 0.24), rect(0.48, 0.24, 0.52, 0.30)), '#6a6c74', bv=0.008, gl=0.6, sh=0.3)    # camera above


@building('information', 'orbit', limb_y=0.92)
def hz_cryocooler_plant(cv):
    for i, a in enumerate((-40, -15, 10, 35)):                                           # radiators fanned out behind, hard shadow
        cx, cy = 0.50, 0.66
        m = rot(rect(cx - 0.05, cy - 0.58, cx + 0.05, cy - 0.06), a, cx, cy)
        S(cv, m, vgrad('#ffffff', '#9aa4ae', 0.1, 0.6), bv=0.006, gl=0.6, sh=0.4)
        cv.over('#6a7480', rot(lines([((cx - 0.05, y), (cx + 0.05, y)) for y in np.arange(0.14, 0.60, 0.06)], mw(0.005, 0.002)), a, cx, cy) * m * 0.6)
    truss_m = Z()
    S(cv, rect(0.06, 0.66, 0.94, 0.74), '#8a929c', bv=0.006, sh=0.4)
    cv.over('#3a4048', lines([((x, 0.66), (x + 0.04, 0.74)) for x in np.arange(0.06, 0.94, 0.06)], mw(0.006, 0.0025)) * 0.8)
    for x in (0.22, 0.38, 0.62, 0.78):                                                   # the cryocooler heads in gold foil
        S(cv, rect(x - 0.05, 0.54, x + 0.05, 0.66), rgrad(x - 0.02, 0.57, 0.10, '#ffe08a', '#9a6a1a'), bv=0.012, gl=0.9, sh=0.4)
        S(cv, union(rect(x - 0.025, 0.42, x + 0.025, 0.54), ell(x, 0.42, 0.025, 0.012)), hgrad('#ffffff', '#8a929c', x - 0.025, x + 0.025), bv=0.01, gl=0.8, sh=0.3)
        glowdot(cv, x, 0.40, 0.008, '#9ae0ff', 0.7)
    cv.mul(poly([(0.50, 0.74), (0.94, 0.74), (0.98, 0.90), (0.62, 0.90)]), 0.0)


@building('information', 'moon', sky_body=None, horizon=0.36)
def hz_cold_trap_cryostore(cv):
    cv.fill(vgrad('#020308', '#05060c', 0.0, 0.34))
    K.stars(cv, 40, region=lambda x, y: y < 0.30)
    rim = poly([(-0.02, 0.34), (0.2, 0.30), (0.5, 0.28), (0.8, 0.30), (1.02, 0.33), (1.02, 0.40), (0.5, 0.36), (-0.02, 0.41)])
    S(cv, rim, vgrad('#f4f4f0', '#8a8a86', 0.28, 0.40), bv=0.006, gl=0.6, sh=0, ol=0.3)     # the sunlit crater rim, far away
    cv.add('#fff6d8', blur(ell(0.92, 0.29, 0.06, 0.02), 0.02) * 0.9)
    cv.over(vgrad('#2a2a2e', '#0a0a0c', 0.38, 1.0), band(0.39, 1.02))                    # the floor in permanent shadow
    rng = cv.rng
    cv.add('#cfe8ff', ells([(rng.random(), 0.45 + 0.5 * rng.random(), 0.003, 0.002) for _ in range(60)]) * 0.6)   # cold-trapped frost
    S(cv, ell(0.50, 0.74, 0.40, 0.16) * band(-9, 0.74), vgrad('#7a7a80', '#2a2a30', 0.58, 0.74), bv=0.04, gl=0.4, sh=0.3)   # the half-buried dome
    cv.over('#1a1a1e', ell(0.50, 0.74, 0.46, 0.06) * band(0.74, 9))
    cv.add('#c8d8ff', arc(0.50, 0.74, 0.40, 0.16, 200, 340, mw(0.01, 0.004)) * 0.5)
    for x in (0.38, 0.50, 0.62):
        D(cv, rect(x - 0.025, 0.66, x + 0.025, 0.70), '#ffe0a0')
        cv.glow(rect(x - 0.025, 0.66, x + 0.025, 0.70), '#ffcc66', 0.02, 0.5)
    S(cv, rect(0.82, 0.58, 0.83, 0.76), '#5a5a60', bv=0, sh=0.2)                         # a floodlight mast
    glowdot(cv, 0.825, 0.58, 0.012, '#ffffff', 0.9)
    cv.add('#e8eeff', blur(poly([(0.825, 0.58), (0.60, 0.86), (0.96, 0.86)]), 0.03) * 0.15)


@building('atomic', 'lab')
def hz_therapeutic_hypothermia_unit(cv):
    cv.add('#7ac0f0', blur(ell(0.46, 0.20, 0.30, 0.12), 0.06) * 0.6)                    # soft blue light above the bed
    S(cv, rrect(0.30, 0.12, 0.62, 0.16, 0.02), '#e8f2fa', bv=0.006, gl=0.6, sh=0.2)
    cv.add('#a8d8ff', blur(poly([(0.32, 0.16), (0.60, 0.16), (0.74, 0.62), (0.18, 0.62)]), 0.04) * 0.25)
    for x in (0.14, 0.66):
        S(cv, rect(x - 0.01, 0.66, x + 0.01, 0.84), '#8a929c', bv=0.004, sh=0.3)
        wheel(cv, x, 0.86, 0.022, col='#3a3a40', spokes=0)
    S(cv, rect(0.08, 0.60, 0.72, 0.68), '#e8ecf0', bv=0.008, gl=0.4, sh=0.4)               # the bed
    S(cv, rect(0.06, 0.46, 0.10, 0.68), '#c8ccd2', bv=0.006, sh=0.3)
    S(cv, ell(0.18, 0.55, 0.07, 0.04), '#f4f6f8', bv=0.012, gl=0.4, sh=0.2)                # pillow and head
    S(cv, ell(0.20, 0.52, 0.035, 0.035), SKINS[1], bv=0.01, gl=0.3, sh=0.2)
    blanket = union(rrect(0.22, 0.52, 0.70, 0.61, 0.03), ell(0.40, 0.53, 0.14, 0.03))
    S(cv, blanket, vgrad('#bfe4f8', '#6aa8d8', 0.50, 0.61), bv=0.016, gl=0.5, sh=0.25)       # the cooling blanket
    cv.over('#4a88c0', lines([((x, 0.53), (x, 0.60)) for x in np.arange(0.28, 0.70, 0.06)], mw(0.005, 0.002)) * blanket * 0.6)
    thin(cv, line(bez((0.68, 0.58), (0.78, 0.66), (0.80, 0.78), 12), mw(0.012, 0.005)), '#9ad0f0', sh=0.15)
    S(cv, rrect(0.74, 0.74, 0.92, 0.88, 0.015), '#f2f4f6', bv=0.008, gl=0.4, sh=0.35)       # the cooling unit
    S(cv, rect(0.83, 0.30, 0.845, 0.74), '#8a929c', bv=0.004, sh=0.25)                     # slim monitor on a pole
    S(cv, rrect(0.72, 0.18, 0.96, 0.36, 0.015), '#2a3038', bv=0.008, gl=0.5, sh=0.35)
    D(cv, rect(0.74, 0.20, 0.94, 0.34), '#0e1a1e')
    cv.add('#7af0a0', line([(0.75, 0.22), (0.80, 0.23), (0.85, 0.27), (0.89, 0.31), (0.93, 0.32)], mw(0.01, 0.004)))


if __name__ == '__main__':
    run('icons_r11_lf', ICONS, 'r11_lf', procs=4)
