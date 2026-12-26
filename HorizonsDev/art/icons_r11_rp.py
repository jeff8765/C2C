"""Round 11 "Grandeur" - thread RP, the Powder: fire-drug workshops to lunar excavation (13 buildings, 5 of them
World / National Wonders with splashes, 2 unit buttons). Weapons are shown as objects, never in use against a person.

    python icons_r11_rp.py [ids] [--procs 4]                                -> art/out/r11_rp/icon, big, sheets, lint
    $env:PAINT_MODE='splash'; python icons_r11_rp.py; Remove-Item Env:PAINT_MODE     -> the 5 splashes

Painter r11-art-b1, 2026-11-28. Wonders hand-drawn as themselves; the Tsar Cannon starts from the r11kit sample scene
(now in winter, as the brief asks). figure() is copied from icons_r11_wm (never imported).
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_threads_a import hat_m, HATC
from icons_r8_units_a import fig as _fig
import kit_people as KP

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
L0, L1 = XMIN - 0.06, XMAX + 0.06


def lx(pad=0.0):
    return pad if ICON else L0


def rx_(pad=0.0):
    return 1 - pad if ICON else L1


# ===================================================================================== people (thread-local copies)
MORE_POSES = {
    'sit': dict(h=(0.02, 0.76), n=(0.0, 0.64), p=(-0.02, 0.32), l1=[(0.20, 0.32), (0.20, 0.0)], l2=[(0.17, 0.31), (0.15, 0.0)],
                a1=[(0.08, 0.46), (0.22, 0.46)], a2=[(0.06, 0.46), (0.18, 0.47)]),
    'work': dict(h=(0.10, 0.80), n=(0.07, 0.70), p=(-0.02, 0.44), l1=[(0.10, 0.24), (0.14, 0.0)], l2=[(-0.04, 0.23), (-0.08, 0.0)],
                 a1=[(0.16, 0.54), (0.28, 0.46)], a2=[(0.12, 0.54), (0.24, 0.42)]),
    'point': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                  a1=[(0.16, 0.76), (0.32, 0.84)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
    'look': dict(h=(-0.02, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                 a1=[(0.06, 0.62), (0.08, 0.47)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
    'ram': dict(h=(0.02, 0.92), n=(0.01, 0.80), p=(0.0, 0.46), l1=[(0.07, 0.24), (0.11, 0.0)], l2=[(-0.05, 0.24), (-0.09, 0.0)],
                a1=[(0.12, 0.64), (0.16, 0.74)], a2=[(0.10, 0.64), (0.12, 0.56)]),
}
HATM_KINDS = ('top', 'boater', 'bowler', 'wig', 'toque', 'basin', 'bonnet', 'long', 'bun', 'coif', 'veil', 'skull', 'futou', 'tonsure', 'feather')


def figure(cv, cx, base, s, d=1, pose='stand', coat='#7a3a2a', legs=None, robe=None, skin=None, hat='hair', hatc=None, armc=None, sh=0.2):
    """A person (copied from icons_r11_wm.figure): round-8 hats, extra poses, robe = a long robe to the feet;
    hat may be a function hat(P) that draws custom headgear."""
    J = dict(MORE_POSES.get(pose) or POSES.get(pose)) if isinstance(pose, str) else dict(pose)
    P, T = pz(cx, base, s, d, **J)
    skin = SKINS[1] if skin is None else skin
    hx, hy = P['h']
    hr = s * 0.077
    back, top = (hat_m(hx, hy, hr, hat, d) if (isinstance(hat, str) and hat in HATM_KINDS) else (None, None))
    hc = HATC.get(hat, '#2a1e16') if hatc is None and isinstance(hat, str) else (hatc or '#2a1e16')
    seat = isinstance(pose, str) and pose in ('sit', 'kneel')
    if robe is not None and not seat:
        P.pop('l1', None)
        P.pop('l2', None)

    def before():
        if back is not None:
            S(cv, back, hc, bv=hr * 0.4, gl=0.25, sh=0.1, ol=0.45)
        if robe is not None:
            n_, p_ = P['n'], P['p']
            hem = base if not seat else p_[1] + s * 0.06
            S(cv, poly([(n_[0] - s * 0.09, n_[1] + s * 0.02), (n_[0] + s * 0.09, n_[1] + s * 0.02), (p_[0] + s * 0.15, hem), (p_[0] - s * 0.15, hem)]),
              vgrad(lighten(robe, 0.08), darken(robe, 0.2), n_[1], hem), bv=s * 0.04, gl=0.2, sh=sh, ol=0.5)

    def mid():
        if callable(hat):
            hat(P)
        elif hat in HEADGEAR and hat not in ('none',):
            headgear(cv, hat, hx, hy, s, d, hatc)
        elif top is not None:
            KP.put_on(cv, hat, top, hc, hx, hy, hr, d, skin)
    _fig(cv, P, s, coat, legc=legs, armc=armc, skin=skin, feet='#2a2018', mid=mid, before=before)
    return P


def fur_hat(cv, s, col='#3a2a1e'):
    """-> a hat(P) function: a round fur hat."""
    def f(P):
        hx, hy = P['h']
        S(cv, union(ell(hx, hy - s * 0.07, s * 0.085, s * 0.06), rect(hx - s * 0.085, hy - s * 0.07, hx + s * 0.085, hy - s * 0.03)), col, bv=s * 0.03, gl=0.2, sh=0, ol=0.45)
    return f


# ===================================================================================== thread motifs
def ea_roof(cv, x0, x1, y, h, col='#5a5e66', ridge='#3a3e46'):
    """A grey East Asian tiled roof with upturned eaves, eave line at y."""
    w = x1 - x0
    m = poly([(x0 - w * 0.10, y - h * 0.18), (x0 - w * 0.02, y), (x1 + w * 0.02, y), (x1 + w * 0.10, y - h * 0.18), (x1 - w * 0.12, y - h * 0.62), (x1 - w * 0.22, y - h),
              (x0 + w * 0.22, y - h), (x0 + w * 0.12, y - h * 0.62)])
    S(cv, m, vgrad(lighten(col, 0.15), darken(col, 0.25), y - h, y), bv=0.012, gl=0.3, sh=0.35)
    cv.over(darken(col, 0.4), lines([((x0 + w * t, y - 0.004), (x0 + w * (0.22 + 0.56 * t), y - h * 0.96)) for t in np.linspace(0.05, 0.95, 12)], mw(0.006, 0.0025)) * m * 0.45)
    S(cv, rect(x0 + w * 0.2, y - h - 0.02, x1 - w * 0.2, y - h + 0.008), ridge, bv=0.006, gl=0.3, sh=0.2)


def water_wheel(cv, cx, cy, r, col='#6a4a2a', water=True):
    if water:
        cv.over(vgrad('#cfeaf8', '#4a8ac0', cy - r, cy + r * 1.2), poly([(cx - r * 0.2, cy - r * 1.05), (cx + r * 0.25, cy - r * 1.05), (cx + r * 0.35, cy + r * 1.3), (cx - r * 0.05, cy + r * 1.3)]) * 0.75)
    wheel(cv, cx, cy, r, col=col, spokes=12, rimw=r * 0.12)
    m = Z()
    for a in np.linspace(0, 2 * math.pi, 16, endpoint=False):
        m = union(m, rot(rect(cx + r * 0.95, cy - r * 0.05, cx + r * 1.12, cy + r * 0.05), -math.degrees(a), cx, cy))
    S(cv, m, darken(col, 0.1), bv=0.004, sh=0.2)


def rocket_iron(cv, x0, y0, x1, y1, w=0.03, tube='#5a5e66', stick='#b08a58'):
    """A Mysorean war rocket: an iron tube lashed to the head of a long bamboo guide stick (x0,y0 = stick end)."""
    thin(cv, line([(x0, y0), (x1, y1)], mw(w * 0.45, w * 0.2)), stick, sh=0.25)
    L = math.hypot(x1 - x0, y1 - y0) or 1
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    a = (x1 - ux * L * 0.22, y1 - uy * L * 0.22)
    S(cv, taper([a, (x1, y1)], w, w), vgrad(lighten(tube, 0.25), darken(tube, 0.3), min(a[1], y1) - w, max(a[1], y1) + w), bv=w * 0.4, gl=0.7, sh=0.35)
    S(cv, poly([(x1 + ux * w * 1.4, y1 + uy * w * 1.4), (x1 - uy * w * 0.55, y1 + ux * w * 0.55), (x1 + uy * w * 0.55, y1 - ux * w * 0.55)]), darken(tube, 0.15), bv=0.004, gl=0.6, sh=0.2)
    for t in (0.3, 0.7):
        q = (a[0] + (x1 - a[0]) * t, a[1] + (y1 - a[1]) * t)
        D(cv, ell(q[0], q[1], w * 0.55), '#7a5a3a')


def smoke_trail(cv, pts, w0, w1, col='#f4f2ec', a=0.75):
    m = Z()
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        r = w0 + (w1 - w0) * i / max(1, n - 1)
        m = union(m, ell(x, y, r, r * 0.9, soft=3.0))
    cv.over(col, m * a)
    cv.add('#ffffff', blur(shift(m, -0.006, -0.008), 0.008) * m * 0.15)


def arc_pts(p0, p1, h, n=14):
    mx, my = (p0[0] + p1[0]) / 2, min(p0[1], p1[1]) - h
    return bez(p0, (mx, my), p1, n)


def onion_dome(cv, cx, base, w, h, col=GOLD):
    pts = [(cx + w * 0.5 * math.sin(math.pi * t) ** 0.8 * (1 - 0.55 * t), base - h * t) for t in np.linspace(0, 1, 16)]
    S(cv, poly(pts + [(2 * cx - x, y) for x, y in pts[::-1]]), rgrad(cx - w * 0.15, base - h * 0.55, w * 0.7, lighten(col, 0.35), darken(col, 0.3)), bv=0.012, gl=0.8, sh=0.3)
    thin(cv, line([(cx, base - h), (cx, base - h - 0.04)], mw(0.008, 0.003)), GOLD, sh=0.1)


def crenels(cv, x0, x1, y, h=0.03, w=0.03, col='#9a9690'):
    m = Z()
    for x in np.arange(x0, x1 - w * 0.5, w * 2):
        m = union(m, rect(x, y - h, x + w, y + 0.003))
    S(cv, m, col, bv=0.004, sh=0.2)


def barge(cv, cx, wl, L, d=1, hull='#4a3424', load=None):
    S(cv, poly([(cx - L / 2, wl - L * 0.07), (cx + L / 2, wl - L * 0.07), (cx + L * 0.45, wl + L * 0.03), (cx - L * 0.45, wl + L * 0.03)]), hull, bv=0.006, gl=0.3, sh=0.2)
    if load:
        S(cv, rect(cx - L * 0.32, wl - L * 0.14, cx + L * 0.3, wl - L * 0.07), load, bv=0.006, gl=0.3, sh=0.2)
    thin(cv, line([(cx - L * 0.1, wl - L * 0.07), (cx - L * 0.1, wl - L * 0.55)], mw(0.008, 0.003)), '#3a2a1a', sh=0.1)


# ===================================================================================== Fire Lances (Medieval)
@building('medieval', 'country', tod='day', ground='#8a9a58')
def hz_fire_drug_workshop(cv):
    wall = '#8a6038'
    S(cv, rect(0.12, 0.52, 0.80, 0.84), vgrad('#a07448', '#5a3a20', 0.52, 0.84), bv=0.008, gl=0.15, sh=0.35)
    cv.over('#3a2412', lines([((x, 0.52), (x, 0.84)) for x in np.arange(0.12, 0.81, 0.085)] + [((0.12, 0.68), (0.80, 0.68))], mw(0.012, 0.005)) * 0.8)
    D(cv, rect(0.36, 0.62, 0.52, 0.84), '#1e120a', depth=-1)                                              # the open door, a fire inside
    cv.glow(rect(0.39, 0.72, 0.49, 0.84), '#ff8a2a', 0.04, 0.8)
    S(cv, poly([(0.40, 0.84), (0.44, 0.76), (0.48, 0.84)]), '#ffb040', bv=0.003, gl=0.5, sh=0, ol=0.3)
    for x in (0.60, 0.72):
        D(cv, rect(x - 0.04, 0.60, x + 0.04, 0.66), '#3a2412', depth=-1)
        cv.over('#8a6038', lines([((x - 0.04 + i * 0.02, 0.60), (x - 0.04 + i * 0.02, 0.66)) for i in range(5)], mw(0.006, 0.002)) * 0.8)
    ea_roof(cv, 0.12, 0.80, 0.53, 0.22)
    smoke_trail(cv, [(0.66, 0.30), (0.69, 0.24), (0.66, 0.18), (0.70, 0.11), (0.74, 0.05)], 0.018, 0.04, col='#e4e0d8', a=0.6)
    # bamboo tubes stacked by the door: a pyramid of tube ends
    for row, n in enumerate((4, 3, 2)):
        for i in range(n):
            x = 0.70 + (i - (n - 1) / 2) * 0.065 + 0.04
            y = 0.90 - row * 0.056
            S(cv, ell(x, y, 0.032), rgrad(x - 0.01, y - 0.01, 0.04, '#e8d870', '#9a8a30'), bv=0.008, gl=0.5, sh=0.3)
            D(cv, ell(x, y, 0.014), '#5a4a18', depth=-1)
    for x in (0.10, 0.20):                                                                              # bundles of tubes leaning on the wall
        S(cv, rot(rect(x - 0.025, 0.62, x + 0.025, 0.94), -8, x, 0.94), vgrad('#d8c860', '#8a7a2a', 0.62, 0.94), bv=0.008, gl=0.4, sh=0.3)
        D(cv, rot(union(rect(x - 0.026, 0.70, x + 0.026, 0.715), rect(x - 0.026, 0.84, x + 0.026, 0.855)), -8, x, 0.94), '#7a2a1a')


# ===================================================================================== Cannon Founding (Renaissance)
@building('renaissance', 'country', tod='day', ground='#7a9a4a')
def hz_boring_mill(cv):
    S(cv, poly([(0.0, 0.18), (0.62, 0.18), (0.70, 0.30), (0.70, 0.70), (0.0, 0.70)]), '#6a4a2c', bv=0.008, sh=0.3)       # the mill shed
    S(cv, poly([(-0.04, 0.20), (0.36, 0.06), (0.74, 0.20)]), '#5a4a42', bv=0.01, gl=0.2, sh=0.3)
    cv.over('#3a2410', lines([((x, 0.20), (x, 0.70)) for x in np.arange(0.04, 0.70, 0.11)], mw(0.008, 0.003)) * 0.5)
    water_wheel(cv, 0.24, 0.46, 0.21, col='#7a5432')
    # the machine bed and the barrel on it, the boring bar entering the muzzle from the wheel's shaft
    S(cv, rect(0.02, 0.76, 0.98, 0.84), '#7a5432', bv=0.008, gl=0.3, sh=0.4)
    for x in (0.10, 0.48, 0.88):
        S(cv, rect(x - 0.03, 0.84, x + 0.03, 0.96), '#5a3c22', bv=0.006, sh=0.3)
    S(cv, union(rect(0.24, 0.455, 0.42, 0.475), rect(0.36, 0.455, 0.40, 0.66)), '#3a3e46', bv=0.004, gl=0.6, sh=0.2)     # gear train down from the axle
    S(cv, ell(0.38, 0.66, 0.05), '#4a4e56', bv=0.008, gl=0.6, sh=0.3)
    D(cv, ring(0.38, 0.66, 0.035, 0.035, mw(0.008, 0.003)), '#2a2e36')
    S(cv, rect(0.38, 0.655, 0.56, 0.675), '#9aa0a8', bv=0.004, gl=0.8, sh=0.2)                              # the boring bar
    S(cv, union(taper([(0.54, 0.665), (0.96, 0.665)], 0.12, 0.16), ell(0.975, 0.665, 0.03)), vgrad('#8a8e96', '#2a2c32', 0.58, 0.75), bv=0.03, gl=0.6, sh=0.45)   # iron barrel
    for x in (0.62, 0.80, 0.92):
        D(cv, rect(x - 0.008, 0.59, x + 0.008, 0.745), '#9a9ea6')
    D(cv, ell(0.545, 0.665, 0.018, 0.05), '#14120e', depth=-1)
    cv.over('#e8e0d0', ells([(0.56 + 0.02 * i, 0.735 + 0.012 * (i % 2), 0.006, 0.004) for i in range(5)]) * 0.9)          # shavings


@wonder('renaissance', 'town', flank='town', tod='arctic', people='none', ground='#e8eef4', splash=lambda cv: _tsar_splash(cv))
def hz_tsar_cannon(cv):
    if not ICON:
        # the Kremlin in snow: the Ivan the Great Bell Tower, white with a gold dome, beside the cannon
        for x in (1.08,):
            S(cv, rect(x - 0.06, 0.40, x + 0.06, 0.74), '#f4f2ec', bv=0.01, sh=0.3)
            S(cv, rect(x - 0.05, 0.22, x + 0.05, 0.40), '#efece4', bv=0.01, sh=0.3)
            S(cv, rect(x - 0.04, 0.10, x + 0.04, 0.22), '#eae6dc', bv=0.01, sh=0.3)
            for y0, y1, w in ((0.44, 0.52, 0.04), (0.26, 0.34, 0.032), (0.13, 0.19, 0.025)):
                D(cv, union(rect(x - w, y0 + 0.02, x - w * 0.3, y1), rect(x + w * 0.3, y0 + 0.02, x + w, y1), ell(x - w * 0.65, y0 + 0.02, w * 0.35), ell(x + w * 0.65, y0 + 0.02, w * 0.35)), '#3a3a40', depth=-1)
            onion_dome(cv, x, 0.10, 0.08, 0.08)
        S(cv, rect(-0.38, 0.52, 0.30, 0.74), '#b0483a', bv=0.01, sh=0.3)                                   # the red wall and a tower
        for x in np.arange(-0.38, 0.30, 0.06):
            S(cv, poly([(x, 0.52), (x + 0.012, 0.48), (x + 0.03, 0.46), (x + 0.048, 0.48), (x + 0.06, 0.52)]), '#b0483a', bv=0.006, sh=0.2)
        house(cv, -0.12, 0.74, 0.12, 0.40, wall='#b0483a', roof='spire', roofc='#4a6a5a', rh=0.22, windows='slits', door=False)
        cv.over('#ffffff', union(*[rect(x, 0.515, x + 0.06, 0.525) for x in np.arange(-0.38, 0.30, 0.06)]) * 0.9)
    # the bronze barrel on its ornamental carriage (cast by Andrei Chokhov, 1586) - the sample scene, in snow
    bronze = '#9a7a3a'
    for x in (0.26, 0.74):
        wheel(cv, x, 0.73, 0.15, col='#6a5a3a', spokes=12)
    S(cv, poly([(0.10, 0.74), (0.20, 0.60), (0.80, 0.62), (0.86, 0.74), (0.80, 0.78), (0.16, 0.78)]), '#7a6438', bv=0.016, gl=0.4, sh=0.4)
    cannon(cv, 0.44, 0.50, 0.66, d=1, kind='bombard', metal=bronze, ang=4)
    S(cv, ell(0.10, 0.68, 0.05, 0.04), '#7a6438', bv=0.01, gl=0.5, sh=0.2)                                # the lion's head on the carriage
    cv.over('#ffffff', union(rot(ell(0.44, 0.352, 0.17, 0.016), 4, 0.44, 0.352), ell(0.50, 0.606, 0.22, 0.010)) * 0.85)          # snow on the barrel and carriage
    balls(cv, 0.80, 0.94, 0.20, col='#3a3a40', rows=2)
    cv.over('#ffffff', union(ell(0.75, 0.865, 0.03, 0.008), ell(0.85, 0.865, 0.03, 0.008), ell(0.80, 0.82, 0.03, 0.008)) * 0.9)


def _tsar_splash(cv):
    for i, x in enumerate((-0.22, -0.14, 0.96, 1.18, 1.24)):                                     # visitors in fur hats
        figure(cv, x, 0.97 + 0.01 * (i % 2), 0.20, d=1 if x < 0.5 else -1, pose='look', coat=('#5a2a2a', '#2a3a5a', '#4a4a3a', '#6a3a5a', '#3a2a1e')[i],
               robe=('#5a2a2a', '#2a3a5a', '#4a4a3a', '#6a3a5a', '#3a2a1e')[i], hat=fur_hat(cv, 0.20, '#2a1e16'))
    rng = cv.rng
    for _ in range(140):
        x, y = XMIN + (XMAX - XMIN) * rng.random(), rng.random() * 0.9
        cv.over('#ffffff', ell(x, y, 0.003 + 0.003 * rng.random()) * 0.8)


# ===================================================================================== Gunnery (Renaissance)
def quadrant(cv, cx, cy, s, col=BRASS):
    """A gunner's quadrant: a quarter-circle scale on a long arm, plumb line hanging."""
    S(cv, sub(pie(cx, cy, s, 270, 360), pie(cx, cy, s * 0.62, 270, 360)), col, bv=0.006, gl=0.8, sh=0.35)
    cv.over(darken(col, 0.45), lines([((cx + s * 0.64 * math.cos(math.radians(a)), cy + s * 0.64 * math.sin(math.radians(a))),
                                        (cx + s * 0.9 * math.cos(math.radians(a)), cy + s * 0.9 * math.sin(math.radians(a)))) for a in range(275, 360, 10)], mw(0.006, 0.0025)) * 0.7)
    S(cv, rect(cx - s * 0.9, cy - s * 0.05, cx + s * 0.02, cy + s * 0.04), col, bv=0.006, gl=0.8, sh=0.35)
    thin(cv, line([(cx, cy), (cx + s * 0.2, cy + s * 0.0), (cx + s * 0.25, cy + s * 0.02)], mw(0.005, 0.002)), '#2a2a2a', sh=0)
    thin(cv, line([(cx, cy), (cx + s * 0.4, cy - s * 0.0 + s * 0.0)], mw(0.004, 0.0015)), '#2a2a2a', sh=0)
    S(cv, ell(cx + s * 0.42, cy + s * 0.03, s * 0.04), '#5a5a60', bv=0.004, gl=0.6, sh=0.2)


@building('renaissance', 'interior')
def hz_gunnery_school(cv):
    S(cv, rect(0.06, 0.08, 0.80, 0.60), '#6a4a2a', bv=0.01, sh=0.4)                                       # the slate in its frame
    S(cv, rect(0.09, 0.11, 0.77, 0.57), vgrad('#3a4044', '#22282c', 0.1, 0.57), bv=0.004, gl=0.2, sh=0, ol=0.4)
    chalk = '#ecebe4'
    cv.over(chalk, line(bez((0.14, 0.52), (0.40, -0.02), (0.72, 0.50), 20), mw(0.012, 0.005)) * 0.9)     # the chalk parabola
    cv.over(chalk, lines([((0.12, 0.53), (0.74, 0.53)), ((0.14, 0.53), (0.14, 0.18))], mw(0.008, 0.003)) * 0.8)
    cv.over(chalk, lines([((0.14 + 0.07 * i, 0.53), (0.14 + 0.07 * i, 0.51)) for i in range(1, 9)], mw(0.006, 0.0025)) * 0.8)
    for t in np.linspace(0.15, 0.85, 6):
        p = bez((0.14, 0.52), (0.40, -0.02), (0.72, 0.50), 21)[int(t * 20)]
        cv.over(chalk, ell(p[0], p[1], 0.012) * 0.9)
    cv.over(chalk, line([(0.14, 0.52), (0.22, 0.40)], mw(0.008, 0.003)) * 0.6)
    S(cv, rect(0.04, 0.60, 0.82, 0.63), '#5a3a20', bv=0.004, sh=0.3)
    S(cv, rect(0.20, 0.585, 0.26, 0.60), '#f4f2ec', bv=0.003, sh=0.2)                                    # chalk stick
    S(cv, rect(-0.1, 0.74, 1.1, 1.1), vgrad('#7a5030', '#3a2412', 0.74, 1.0), bv=0.008, sh=0.3)          # the desk
    quadrant(cv, 0.66, 0.70, 0.32)
    S(cv, union(taper([(0.06, 0.90), (0.42, 0.84)], 0.07, 0.05), ell(0.03, 0.905, 0.03)), vgrad('#c8964a', '#6a4a1a', 0.8, 0.94), bv=0.014, gl=0.7, sh=0.4)   # a model barrel


@wonder('renaissance', 'mountain', flank=['cypress'], tod='day', people='none', horizon=0.66, splash=lambda cv: _segovia_splash(cv))
def hz_royal_artillery_college(cv):
    cream, slate = '#e8dcc0', '#4a5a78'
    # the rocky spur between two river valleys, its prow to the left
    rock = poly([(lx(-0.1) if not ICON else -0.04, 0.98), (0.02, 0.80), (0.10, 0.66), (0.30, 0.62), (0.80, 0.60), (0.96 if ICON else 1.0, 0.66), (rx_(0.0) if not ICON else 1.04, 0.80), (rx_(0.0) if not ICON else 1.04, 0.98)])
    S(cv, rock, vgrad('#a89070', '#5a4a38', 0.6, 0.98), bv=0.03, gl=0.15, sh=0.3)
    cv.over('#4a3a2a', lines([((0.12, 0.70), (0.08, 0.86)), ((0.30, 0.66), (0.26, 0.90)), ((0.60, 0.64), (0.64, 0.92)), ((0.86, 0.66), (0.90, 0.88))], mw(0.01, 0.004)) * 0.5)
    cv.over('#4a7a3a', poly([(lx(), 0.98), (lx(), 0.86), (0.14, 0.90), (0.50, 0.94), (rx_(), 0.88), (rx_(), 0.98)]) * 0.9)
    # the walls along the cliff
    S(cv, rect(0.14, 0.50, 0.86, 0.62), vgrad(lighten(cream, 0.05), darken(cream, 0.15), 0.5, 0.62), bv=0.008, sh=0.3)
    D(cv, union(*[rect(x, 0.53, x + 0.018, 0.57) for x in np.arange(0.20, 0.84, 0.06)]), '#3a3a40', depth=-1)
    # the Tower of John II at the back (right): a tall square keep with corner turrets
    S(cv, rect(0.66, 0.16, 0.86, 0.62), vgrad(lighten(cream, 0.08), darken(cream, 0.2), 0.16, 0.62), bv=0.01, gl=0.2, sh=0.4)
    for x in (0.655, 0.765, 0.865):
        S(cv, union(rect(x - 0.022, 0.12, x + 0.022, 0.22), ell(x, 0.22, 0.022, 0.014)), cream, bv=0.006, sh=0.25)
        crenels(cv, x - 0.022, x + 0.024, 0.12, h=0.02, w=0.011, col=cream)
    D(cv, union(*[rect(x, 0.30, x + 0.016, 0.36) for x in (0.70, 0.75, 0.80)]), '#3a3a40', depth=-1)
    cv.over(darken(cream, 0.35), lines([((0.66, 0.26), (0.86, 0.26)), ((0.66, 0.42), (0.86, 0.42))], mw(0.006, 0.0025)) * 0.5)
    # the palace and its slate spires toward the prow
    S(cv, rect(0.24, 0.34, 0.62, 0.52), vgrad(lighten(cream, 0.06), darken(cream, 0.14), 0.34, 0.52), bv=0.008, sh=0.3)
    D(cv, union(*[union(rect(x, 0.40, x + 0.018, 0.46), ell(x + 0.009, 0.40, 0.009)) for x in np.arange(0.28, 0.60, 0.06)]), '#3a3a40', depth=-1)
    S(cv, poly([(0.22, 0.345), (0.43, 0.25), (0.64, 0.345)]), slate, bv=0.01, gl=0.4, sh=0.3)
    for x, top, w, h in ((0.16, 0.40, 0.07, 0.24), (0.26, 0.30, 0.05, 0.20), (0.42, 0.22, 0.05, 0.20), (0.58, 0.28, 0.045, 0.18)):
        S(cv, rect(x - w / 2, top, x + w / 2, 0.60 if x < 0.2 else 0.50), vgrad(lighten(cream, 0.08), darken(cream, 0.2), top, 0.6), bv=0.006, sh=0.3)
        S(cv, poly([(x - w * 0.62, top + 0.004), (x, top - h), (x + w * 0.62, top + 0.004)]), vgrad(lighten(slate, 0.25), darken(slate, 0.2), top - h, top), bv=0.008, gl=0.5, sh=0.3)
        thin(cv, line([(x, top - h), (x, top - h - 0.03)], mw(0.006, 0.002)), '#3a3a40', sh=0)
    cannon(cv, 0.22 if ICON else 0.10, 0.85, 0.25, d=1, metal='#c8964a', kind='field', ang=6)


def _segovia_splash(cv):
    # the town and its Roman aqueduct across the valley to the right; cadets round a cannon with their instructor
    S(cv, rect(1.0, 0.58, 1.32, 0.62), '#c8b490', bv=0.004, sh=0.2)
    for i, x in enumerate(np.arange(1.0, 1.30, 0.03)):
        D(cv, union(rect(x + 0.006, 0.60, x + 0.024, 0.66), ell(x + 0.015, 0.60, 0.009)), '#6a8a5a', depth=-1)
    for x in (1.05, 1.15, 1.22):
        house(cv, x, 0.58, 0.05, 0.04, wall='#e0c8a0', roof='gable', roofc=TILE, windows='none', door=False)
    for i, x in enumerate((-0.20, -0.14, -0.06, 0.02)):
        figure(cv, x, 0.985, 0.18, d=1, pose='look', coat='#2a3a7a', legs='#e8e0d0', hat='tricorn')
    P = figure(cv, 0.26, 0.985, 0.20, d=-1, pose='hold', coat='#2a3a7a', legs='#e8e0d0', hat='tricorn')
    quadrant(cv, P['a1'][1][0] - 0.02, P['a1'][1][1] - 0.01, 0.06)


# ===================================================================================== War Rockets (Renaissance)
@building('renaissance', 'town', tod='day', ground='#b8a07a')
def hz_rocket_manufactory(cv):
    S(cv, rect(-0.1, 0.10, 1.1, 0.84), vgrad('#b0583a', '#7a3a26', 0.1, 0.84), bv=0.006, sh=0.3)          # brick wall
    cv.over('#5a2a1a', lines([((-0.1, y), (1.1, y)) for y in np.arange(0.13, 0.84, 0.035)], mw(0.006, 0.0025)) * 0.5)
    cv.over('#5a2a1a', lines([((x + (0.03 if int((y - 0.13) / 0.035) % 2 else 0), y), (x + (0.03 if int((y - 0.13) / 0.035) % 2 else 0), y + 0.035)) for y in np.arange(0.13, 0.84, 0.035) for x in np.arange(-0.1, 1.1, 0.06)], mw(0.004, 0.0015)) * 0.35)
    S(cv, rect(0.10, 0.20, 0.82, 0.24), '#6a4a2a', bv=0.006, gl=0.3, sh=0.35)                            # the rack's top rail
    for i, x in enumerate(np.linspace(0.16, 0.74, 7)):                                                    # rockets leaning against it
        rocket_iron(cv, x - 0.10, 0.90, x + 0.06, 0.12 + 0.02 * (i % 2), w=0.042)
    S(cv, rect(0.06, 0.84, 1.1, 0.90), '#8a6a4a', bv=0.004, sh=0.3)
    # a powder barrel
    S(cv, union(rect(0.78, 0.66, 0.96, 0.92), ell(0.87, 0.66, 0.09, 0.025), ell(0.87, 0.92, 0.09, 0.025)), hgrad('#9a6a3a', '#5a3a1a', 0.78, 0.96), bv=0.02, gl=0.3, sh=0.45)
    for y in (0.70, 0.79, 0.88):
        D(cv, rect(0.78, y, 0.96, y + 0.014), '#3a3a40')
    S(cv, ell(0.87, 0.66, 0.08, 0.02), '#7a5432', bv=0.004, sh=0, ol=0.4)


@wonder('renaissance', 'river', flank=['palms'], tod='noon', people='none', horizon=0.66, ground='#b8a060', splash=lambda cv: _mysore_splash(cv))
def hz_srirangapatna_fort(cv):
    granite = '#8e8a84'
    if not ICON or True:                                                                       # the white mosque behind: two minarets
        for x in (0.70, 0.86):
            S(cv, rect(x - 0.025, 0.18, x + 0.025, 0.56), vgrad('#ffffff', '#c8c4bc', 0.18, 0.56), bv=0.008, sh=0.25)
            for y in (0.28, 0.38, 0.48):
                D(cv, rect(x - 0.032, y, x + 0.032, y + 0.014), '#e8e4dc')
            S(cv, ell(x, 0.17, 0.028, 0.035), '#f4f2ec', bv=0.006, gl=0.4, sh=0.2)
            thin(cv, line([(x, 0.135), (x, 0.10)], mw(0.006, 0.002)), GOLD, sh=0)
    # the river Kaveri in front
    cv.over(vgrad('#8ab8a0', '#2a6a5a', 0.80, 1.0), band(0.80, 1.02) * (rect(lx(), 0, rx_(), 1)))
    cv.add('#ffffff', lines([((x, 0.86 + 0.03 * (i % 3)), (x + 0.06, 0.86 + 0.03 * (i % 3))) for i, x in enumerate(np.arange(lx(), rx_(), 0.11))], mw(0.006, 0.002)) * 0.35)
    # massive granite ramparts with round bastions, a gate tower in the middle
    S(cv, rect(lx(), 0.56, rx_(), 0.82), vgrad(lighten(granite, 0.12), darken(granite, 0.25), 0.56, 0.82), bv=0.01, gl=0.15, sh=0.35)
    cv.over(darken(granite, 0.35), lines([((lx(), y), (rx_(), y)) for y in (0.62, 0.68, 0.74)] + [((x, 0.56), (x, 0.82)) for x in np.arange(lx(), rx_(), 0.07)], mw(0.006, 0.0025)) * 0.4)
    crenels(cv, lx(), rx_(), 0.56, h=0.03, w=0.025, col=granite)
    for x in ((0.12, 0.88) if ICON else (-0.18, 0.12, 0.88, 1.18)):
        S(cv, union(rect(x - 0.07, 0.50, x + 0.07, 0.84), ell(x, 0.84, 0.07, 0.02)), hgrad(lighten(granite, 0.15), darken(granite, 0.3), x - 0.07, x + 0.07), bv=0.02, gl=0.2, sh=0.4)
        crenels(cv, x - 0.07, x + 0.07, 0.50, h=0.03, w=0.02, col=granite)
    S(cv, rect(0.36, 0.36, 0.64, 0.82), vgrad(lighten(granite, 0.1), darken(granite, 0.25), 0.36, 0.82), bv=0.012, gl=0.15, sh=0.4)   # the gate tower
    D(cv, union(rect(0.44, 0.56, 0.56, 0.82), ell(0.50, 0.56, 0.06, 0.07)), '#2a2420', depth=-1)
    D(cv, union(rect(0.445, 0.555, 0.555, 0.565)), '#c8b070')
    for x in (0.40, 0.60):                                                                       # small domed pavilions on top
        S(cv, rect(x - 0.03, 0.30, x + 0.03, 0.36), '#efe8dc', bv=0.004, sh=0.2)
        S(cv, ell(x, 0.30, 0.035, 0.03) * band(-9, 0.30), '#f4f0e8', bv=0.006, gl=0.4, sh=0.2)
    S(cv, union(rect(0.47, 0.24, 0.53, 0.36), ell(0.50, 0.24, 0.04, 0.035) * band(-9, 0.24)), '#f4f0e8', bv=0.006, gl=0.4, sh=0.2)
    # a rocket's smoke trail arcing over the water
    pts = arc_pts((0.22, 0.48), (0.98 if ICON else 1.25, 0.30), 0.30, n=16)
    smoke_trail(cv, pts[:12], 0.008, 0.03, a=0.7)
    x1, y1 = pts[12]
    rocket_iron(cv, x1 - 0.10, y1 + 0.02, x1, y1 - 0.006, w=0.024)
    cv.glow(ell(pts[11][0], pts[11][1], 0.02), '#ffb040', 0.03, 0.8)


def _mysore_splash(cv):
    def turban(s):
        return lambda P: S(cv, union(ell(P['h'][0], P['h'][1] - s * 0.07, s * 0.09, s * 0.06), ell(P['h'][0], P['h'][1] - s * 0.04, s * 0.085, s * 0.04)), '#f4f0e4', bv=s * 0.02, gl=0.3, sh=0, ol=0.45)
    for x in (-0.22, -0.10, 1.10, 1.22):                                               # rocket men on the ramparts, launching across the water
        s = 0.16
        d = 1 if x < 0.5 else -1
        P = figure(cv, x, 0.56, s, d=d, pose='ram', coat='#e8dcc0', legs='#e8dcc0', skin=SKINS[3], hat=turban(s))
        hx, hy = P['a1'][1]
        rocket_iron(cv, hx - d * 0.05, hy + 0.06, hx + d * 0.06, hy - 0.10, w=0.016)


# ===================================================================================== Royal Arsenal (National Wonder, War Rockets)
@wonder('renaissance', 'river', national=True, flank=['town'], tod='day', people='none', horizon=0.66, ground='#8a9a5a', splash=lambda cv: _woolwich_splash(cv))
def hz_capstone_powder(cv):
    brick, stone = '#a84a32', '#ece4d0'
    cv.over(vgrad('#9ab0b8', '#4a6a7a', 0.86, 1.0), band(0.88, 1.02) * rect(lx(), 0, rx_(), 1))          # the Thames
    S(cv, rect(lx(), 0.56, rx_(), 0.88), vgrad('#b0563c', '#7a3424', 0.56, 0.88), bv=0.008, sh=0.3)       # the arsenal wall
    cv.over('#5a2418', lines([((lx(), y), (rx_(), y)) for y in np.arange(0.59, 0.88, 0.03)], mw(0.005, 0.002)) * 0.4)
    D(cv, rect(lx(), 0.555, rx_(), 0.57), stone)
    # the gateway: a brick block with stone dressings, a round arch, a pediment and a clock turret with a cupola
    S(cv, rect(0.28, 0.34, 0.72, 0.88), vgrad(lighten(brick, 0.08), darken(brick, 0.18), 0.34, 0.88), bv=0.01, gl=0.15, sh=0.4)
    cv.over('#5a2418', lines([((0.28, y), (0.72, y)) for y in np.arange(0.37, 0.88, 0.03)], mw(0.005, 0.002)) * 0.4)
    for x in (0.28, 0.69):
        D(cv, rect(x, 0.34, x + 0.03, 0.88), stone)
    D(cv, union(rect(0.42, 0.60, 0.58, 0.88), ell(0.50, 0.60, 0.08)), '#2a1a14', depth=-1)
    D(cv, sub(ell(0.50, 0.60, 0.095), ell(0.50, 0.60, 0.08)) * band(-9, 0.60), stone)
    S(cv, poly([(0.26, 0.345), (0.50, 0.26), (0.74, 0.345)]), stone, bv=0.008, sh=0.3)
    S(cv, rect(0.43, 0.17, 0.57, 0.30), '#f2ece0', bv=0.008, sh=0.3)
    S(cv, ell(0.50, 0.235, 0.04), '#f8f6f0', bv=0.006, gl=0.4, sh=0.1)
    D(cv, ring(0.50, 0.235, 0.04, 0.04, mw(0.008, 0.003)), '#2a2a2a')
    cv.over('#1a1a1a', lines([((0.50, 0.235), (0.50, 0.208)), ((0.50, 0.235), (0.518, 0.245))], mw(0.007, 0.0025)))
    S(cv, union(ell(0.50, 0.17, 0.06, 0.05) * band(-9, 0.17), rect(0.445, 0.165, 0.555, 0.175)), vgrad('#7aa898', '#3a6a5a', 0.12, 0.17), bv=0.01, gl=0.5, sh=0.2)
    thin(cv, line([(0.50, 0.12), (0.50, 0.07)], mw(0.008, 0.003)), GOLD, sh=0)
    for x, d in ((0.20, 1), (0.80, -1)):                                                  # a pair of old cannon flanking it
        cannon(cv, x, 0.80, 0.25, d=d, metal='#3a3a40', carriage='#4a3a2a', kind='field', ang=4)


def _woolwich_splash(cv):
    for x in (-0.24, -0.08, 1.08, 1.22):                                                  # workshops and foundry chimneys stretching away
        house(cv, x, 0.56, 0.12, 0.10, wall='#a84a32', roof='gable', roofc='#4a4a50', windows='arched', door=False)
    for x in (-0.16, 1.15):
        chimney(cv, x, 0.46, 0.18, w=0.03)
    for x in (-0.20, 0.0):
        barge(cv, x, 0.95, 0.14, hull='#3a2a1e', load='#3a3a40')
    for x in (1.06, 1.12, 1.18, 1.24):                                                   # cannon laid out on the proving ground
        S(cv, taper([(x - 0.03, 0.83), (x + 0.03, 0.80)], 0.025, 0.018), '#2a2a30', bv=0.004, gl=0.6, sh=0.3)
    P = figure(cv, 0.96, 0.87, 0.16, d=1, pose='look', coat='#1e2a5a', legs='#e8e0d0', hat='bicorne')
    smoke_trail(cv, arc_pts((1.10, 0.52), (1.30, 0.06), 0.06, n=12)[:9], 0.006, 0.02, a=0.65)


# ===================================================================================== Percussion Ignition (Renaissance)
@building('renaissance', 'workshop')
def hz_cartridge_works(cv):
    S(cv, rect(0.56, 0.10, 0.92, 0.58), vgrad('#3a5a4a', '#1e3a2e', 0.1, 0.58), bv=0.01, gl=0.3, sh=0.4)      # the stamping press
    S(cv, rect(0.52, 0.06, 0.96, 0.14), '#2a4a3a', bv=0.008, gl=0.4, sh=0.3)
    S(cv, rect(0.70, 0.14, 0.78, 0.50), '#9aa0a8', bv=0.006, gl=0.8, sh=0.2)
    wheel(cv, 0.86, 0.22, 0.10, col='#2a2e34', spokes=6)
    S(cv, rect(0.60, 0.50, 0.88, 0.58), '#4a4e56', bv=0.006, gl=0.5, sh=0.3)
    # the tray and rows of brass cartridges standing in it
    S(cv, poly([(0.02, 0.92), (0.10, 0.64), (0.70, 0.64), (0.78, 0.92)]), '#2a3a30', bv=0.012, gl=0.3, sh=0.45)
    for r in range(4):
        y = 0.70 + r * 0.065
        s = 0.9 + 0.12 * r
        n = 6
        for i in range(n):
            x0, x1 = 0.12 - r * 0.02, 0.68 + r * 0.02
            x = x0 + (x1 - x0) * (i + 0.5) / n
            w, h = 0.022 * s, 0.09 * s
            S(cv, union(rect(x - w, y - h, x + w, y), ell(x, y - h, w, w * 0.4)), hgrad('#ffe08a', '#a8761a', x - w, x + w), bv=0.006, gl=0.8, sh=0.3)
            S(cv, union(rect(x - w * 0.8, y - h - w * 1.2, x + w * 0.8, y - h), ell(x, y - h - w * 1.2, w * 0.8)), '#8a8e96', bv=0.004, gl=0.7, sh=0.1)
            D(cv, rect(x - w, y - h * 0.15, x + w, y - h * 0.05), '#c8901e')


@wonder('renaissance', 'river', flank=['trees'], tod='day', people='none', horizon=0.62, ground='#7a9a4a', splash=lambda cv: _enfield_splash(cv))
def hz_royal_small_arms_factory(cv):
    brick = '#a8523a'
    # the River Lea and its lock in front: two pairs of lock gates
    cv.over(vgrad('#8ac0e0', '#2a6a9a', 0.78, 0.96), band(0.78, 0.96) * rect(lx(), 0, rx_(), 1))
    S(cv, rect(lx(), 0.76, rx_(), 0.785), '#c8c0a8', bv=0.004, sh=0.25)
    S(cv, rect(lx(), 0.955, rx_(), 0.98), '#c8c0a8', bv=0.004, sh=0.25)
    for x in (0.18, 0.56):
        S(cv, poly([(x - 0.07, 0.78), (x, 0.84), (x + 0.07, 0.78), (x + 0.07, 0.80), (x, 0.86), (x - 0.07, 0.80)]), '#4a3424', bv=0.004, gl=0.3, sh=0.3)
        thin(cv, line([(x - 0.07, 0.78), (x - 0.12, 0.74)], mw(0.012, 0.004)), '#2a1a10', sh=0.2)
    # the long brick workshops with a clock tower
    S(cv, rect(lx(), 0.48, rx_(), 0.76), vgrad(lighten(brick, 0.08), darken(brick, 0.2), 0.48, 0.76), bv=0.008, sh=0.35)
    S(cv, poly([(lx() - 0.01, 0.485), (lx() + 0.04, 0.42), (rx_() - 0.04, 0.42), (rx_() + 0.01, 0.485)]), '#4a4a52', bv=0.008, gl=0.3, sh=0.3)
    D(cv, union(*[union(rect(x - 0.016, 0.54, x + 0.016, 0.70), ell(x, 0.54, 0.016)) for x in np.arange(lx() + 0.05, rx_(), 0.075)]), '#2a2a36', depth=-1)
    tx = 0.66
    S(cv, rect(tx - 0.07, 0.16, tx + 0.07, 0.76), vgrad(lighten(brick, 0.1), darken(brick, 0.2), 0.16, 0.76), bv=0.01, gl=0.2, sh=0.4)
    D(cv, union(rect(tx - 0.075, 0.30, tx + 0.075, 0.315), rect(tx - 0.075, 0.46, tx + 0.075, 0.475)), '#ece4d0')
    S(cv, ell(tx, 0.24, 0.045), '#f8f6f0', bv=0.006, gl=0.4, sh=0.1)
    D(cv, ring(tx, 0.24, 0.045, 0.045, mw(0.008, 0.003)), '#2a2a2a')
    cv.over('#1a1a1a', lines([((tx, 0.24), (tx, 0.212)), ((tx, 0.24), (tx + 0.022, 0.25))], mw(0.007, 0.0025)))
    S(cv, poly([(tx - 0.085, 0.165), (tx, 0.08), (tx + 0.085, 0.165)]), '#4a4a52', bv=0.008, gl=0.3, sh=0.3)
    S(cv, union(rect(tx - 0.02, 0.06, tx + 0.02, 0.10), ell(tx, 0.06, 0.02, 0.012)), '#c8ccd2', bv=0.004, gl=0.5, sh=0.2)
    # a rifle laid in front
    S(cv, union(taper([(0.06, 0.93), (0.36, 0.91)], 0.05, 0.03), taper([(0.36, 0.91), (0.94, 0.88)], 0.018, 0.014)), '#6a4020', bv=0.008, gl=0.4, sh=0.4)
    S(cv, taper([(0.30, 0.905), (0.95, 0.875)], 0.012, 0.01), '#3a3a40', bv=0.003, gl=0.7, sh=0.2)
    D(cv, ell(0.34, 0.905, 0.012), '#8a8e96')


def _enfield_splash(cv):
    for x in (-0.20, 1.18):
        barge(cv, x, 0.90, 0.16, hull='#3a2a1e', load='#8a6a3a')
    for i, x in enumerate((-0.04, 0.02, 1.02)):
        figure(cv, x, 0.765, 0.13, d=1 if i < 2 else -1, pose='walk', coat=('#3a3a40', '#5a4a3a', '#3a4a5a')[i], legs='#2a2a30', hat='bowler')


# ===================================================================================== Solid Propellants (Atomic)
@building('atomic', 'interior')
def hz_propellant_casting_plant(cv):
    cv.fill(vgrad('#c8c4bc', '#8a867e', 0.0, 0.80))
    cv.over('#6a665e', lines([((x, 0.0), (x, 0.80)) for x in np.arange(0.0, 1.05, 0.16)], mw(0.006, 0.0025)) * 0.4)
    for x0, x1 in ((-0.1, 0.12), (0.88, 1.1)):                                                          # earth walls seen through the doors
        S(cv, rect(x0, 0.30, x1, 0.80), '#5a5a58', bv=0.006, sh=0.2)
        cv.over('#8ab0d0', rect(x0 + 0.02, 0.34, x1 - 0.02, 0.62))
        cv.over('#8a7a52', poly([(x0 + 0.02, 0.62), (x0 + 0.02, 0.52), ((x0 + x1) / 2, 0.46), (x1 - 0.02, 0.54), (x1 - 0.02, 0.62)]))
    cv.over(vgrad('#7a766e', '#4a4640', 0.80, 1.0), band(0.80, 1.02))
    D(cv, ell(0.5, 0.90, 0.30, 0.05), '#1e1c1a', depth=-1)                                             # the casting pit
    S(cv, rect(-0.1, 0.06, 1.1, 0.12), '#e0a030', bv=0.008, gl=0.4, sh=0.35)                            # overhead crane girder
    S(cv, rect(0.42, 0.10, 0.58, 0.16), '#3a3e46', bv=0.006, gl=0.5, sh=0.3)
    thin(cv, lines([((0.46, 0.16), (0.40, 0.28)), ((0.54, 0.16), (0.60, 0.28))], mw(0.008, 0.003)), '#2a2a2a', sh=0)
    S(cv, rect(0.38, 0.27, 0.62, 0.30), '#3a3e46', bv=0.004, gl=0.5, sh=0.2)
    seg = union(rect(0.32, 0.32, 0.68, 0.80), ell(0.5, 0.32, 0.18, 0.04), ell(0.5, 0.80, 0.18, 0.04))   # the motor segment
    S(cv, seg, hgrad('#f4f2ec', '#a8a49a', 0.32, 0.68), bv=0.04, gl=0.6, sh=0.45)
    D(cv, union(rect(0.32, 0.40, 0.68, 0.43), rect(0.32, 0.70, 0.68, 0.73)), '#c8642a')
    S(cv, ell(0.5, 0.32, 0.17, 0.035), '#c8642a', bv=0.006, gl=0.3, sh=0, ol=0.4)
    D(cv, ell(0.5, 0.32, 0.06, 0.014), '#3a2a1e', depth=-1)
    figure(cv, 0.82, 0.92, 0.26, d=-1, pose='look', coat='#f4f2ec', legs='#f4f2ec', hat='hardhat', hatc='#f2c230')


# ===================================================================================== Explosive Excavation (Nanotech)
@building('nanotech', 'moon', horizon=0.56)
def hz_lunar_excavation_works(cv):
    # a long blasted trench running away from us, its sunlit inner wall and a spoil bank along it
    trench = poly([(0.02, 0.96), (0.30, 0.96), (0.62, 0.62), (0.52, 0.62)])
    S(cv, trench, '#0e1012', bv=0.0, gl=0.0, sh=0, ol=0.7)
    cv.over(vgrad('#c8c8c4', '#6a6a68', 0.62, 0.96), poly([(0.20, 0.96), (0.30, 0.96), (0.62, 0.62), (0.58, 0.62)]))
    S(cv, poly([(0.30, 0.97), (0.44, 0.97), (0.70, 0.64), (0.62, 0.62)]), vgrad('#a8a8a4', '#7a7a76', 0.62, 0.97), bv=0.02, gl=0.15, sh=0.3)
    cv.over('#e8e8e4', line([(0.02, 0.96), (0.52, 0.62)], mw(0.01, 0.004)) * 0.8)
    # the fresh blast's dust plume at the far end, rubble in the air
    cv.over('#d8d6d0', blur(union(ell(0.58, 0.54, 0.06, 0.06), ell(0.62, 0.44, 0.09, 0.07), ell(0.55, 0.36, 0.07, 0.06), ell(0.66, 0.30, 0.06, 0.05)), 0.02) * 0.8)
    for (x, y, r) in ((0.48, 0.40, 0.012), (0.72, 0.36, 0.01), (0.74, 0.50, 0.012), (0.46, 0.50, 0.01), (0.60, 0.24, 0.009)):
        S(cv, ell(x, y, r), '#6a6a66', bv=0.003, sh=0.2)
    # the half-buried white dome shelter beside it
    S(cv, ell(0.80, 0.88, 0.17, 0.15) * band(-9, 0.88), vgrad('#ffffff', '#b8bcc4', 0.72, 0.88), bv=0.04, gl=0.8, sh=0.35)
    S(cv, ell(0.80, 0.90, 0.20, 0.04) * band(0.88, 9), '#8a8a86', bv=0.01, sh=0.2)
    D(cv, union(rect(0.73, 0.81, 0.79, 0.88), ell(0.76, 0.81, 0.03, 0.02)), '#2a3040', depth=-1)
    glowdot(cv, 0.86, 0.78, 0.012, '#ffcc66', 0.8)

@building('nanotech', 'space')
def hz_regolith_blasting_rig(cv):
    rng = cv.rng
    ast = union(*[ell(0.46 + 0.16 * math.cos(a), 0.66 + 0.12 * math.sin(a), 0.22, 0.18) for a in np.linspace(0, 2 * math.pi, 6, endpoint=False)])
    S(cv, ast, rgrad(0.36, 0.52, 0.6, '#5a5654', '#1e1c1c'), bv=0.05, gl=0.2, sh=0.4)
    for (x, y, r) in ((0.30, 0.70, 0.05), (0.56, 0.80, 0.04), (0.64, 0.62, 0.035)):
        D(cv, ell(x, y, r, r * 0.7), '#2a2826', depth=-1)
    # the spidery rig clamped to the surface: a body on six bent legs
    bx, by = 0.42, 0.44
    for k, (fx, fy) in enumerate(((0.20, 0.56), (0.26, 0.62), (0.34, 0.58), (0.58, 0.52), (0.64, 0.58), (0.52, 0.58))):
        kx, ky = (bx + fx) / 2 + (-0.04 if fx < bx else 0.04), min(by, fy) - 0.10
        thin(cv, line([(bx, by), (kx, ky), (fx, fy)], mw(0.016, 0.006)), '#9aa0a8', sh=0.2)
        S(cv, ell(fx, fy, 0.014), '#e07a2a', bv=0.004, gl=0.5, sh=0.2)
    S(cv, ell(bx, by, 0.07, 0.045), vgrad('#e8ecf0', '#7a828c', by - 0.05, by + 0.05), bv=0.015, gl=0.7, sh=0.35)
    S(cv, rect(bx - 0.02, by - 0.08, bx + 0.02, by - 0.03), '#e07a2a', bv=0.004, gl=0.5, sh=0.2)
    # the net catching a small burst of rubble
    net = poly([(0.62, 0.40), (0.86, 0.14), (0.96, 0.30), (0.70, 0.48)])
    cv.over('#c8ccd2', union(lines([((0.62 + 0.24 * t, 0.40 - 0.26 * t), (0.70 + 0.26 * t, 0.48 - 0.18 * t)) for t in np.linspace(0, 1, 7)], mw(0.005, 0.002)),
                             lines([((0.62 + 0.08 * t, 0.40 + 0.08 * t), (0.86 + 0.10 * t, 0.14 + 0.16 * t)) for t in np.linspace(0, 1, 6)], mw(0.005, 0.002))) * 0.8)
    for x0, y0, x1, y1 in ((0.62, 0.40, 0.50, 0.46), (0.70, 0.48, 0.52, 0.50)):
        thin(cv, line([(x0, y0), (x1, y1)], mw(0.008, 0.003)), '#9aa0a8', sh=0.1)
    cv.glow(ell(0.62, 0.56, 0.05), '#ffa040', 0.06, 0.8)
    for _ in range(9):
        t = rng.random()
        x, y = 0.66 + 0.22 * t + 0.04 * rng.random(), 0.48 - 0.24 * t + 0.04 * rng.random()
        S(cv, regpoly(x, y, 0.012 + 0.012 * rng.random(), 5, rng.random()), '#6a6460', bv=0.004, gl=0.3, sh=0.2)


# ===================================================================================== units (Gunnery)
@unit('country', 'renaissance', tod='day')
def hz_howitzer(cv):
    c = cannon(cv, 0.60, 0.70, 0.46, d=1, metal='#c8964a', carriage='#6a6a3a', kind='field', ang=42)
    P = figure(cv, 0.22, 0.93, 0.56, d=1, pose='ram', coat='#2a3a7a', legs='#e8e0d0', hat='tricorn')
    hx, hy = P['a1'][1]
    thin(cv, line([(hx - 0.02, hy + 0.12), (hx + 0.06, hy - 0.36)], mw(0.016, 0.006)), '#8a6a3a', sh=0.25)            # the rammer
    S(cv, union(ell(hx + 0.065, hy - 0.37, 0.03, 0.022)), '#5a3a20', bv=0.006, gl=0.3, sh=0.2)
    balls(cv, 0.86, 0.94, 0.10, col='#2a2a30', rows=2)


@unit('country', 'industrial', tod='day')
def hz_mitrailleuse(cv):
    # the field carriage with large wheels and the bronze casing seen three-quarter on, muzzle face toward us
    S(cv, poly([(0.14, 0.90), (0.48, 0.64), (0.60, 0.66), (0.24, 0.92)]), '#4a4a3a', bv=0.01, gl=0.3, sh=0.4)          # the trail
    wheel(cv, 0.40, 0.70, 0.22, col='#4a4a3a', spokes=12)
    casing = poly([(0.30, 0.50), (0.80, 0.36), (0.86, 0.48), (0.36, 0.62)])
    S(cv, casing, vgrad('#e8c070', '#8a6224', 0.36, 0.62), bv=0.03, gl=0.7, sh=0.45)
    D(cv, union(rot(rect(0.44, 0.47, 0.47, 0.60), 15, 0.455, 0.53), rot(rect(0.64, 0.41, 0.67, 0.54), 15, 0.655, 0.47)), '#a87a2a')
    S(cv, rot(ell(0.83, 0.42, 0.06, 0.075), 15, 0.83, 0.42), '#c89a4a', bv=0.012, gl=0.6, sh=0.3)                       # the muzzle face: a cluster of barrels
    for r_, n in ((0.0, 1), (0.03, 6), (0.055, 9)):
        for i in range(n):
            a = 2 * math.pi * i / max(1, n)
            D(cv, ell(0.83 + r_ * math.cos(a) * 0.8, 0.42 + r_ * math.sin(a), 0.008), '#1a1410', depth=-1)
    S(cv, union(rect(0.22, 0.52, 0.32, 0.58), ell(0.22, 0.55, 0.03)), '#4a4e56', bv=0.008, gl=0.6, sh=0.3)              # the breech and crank
    thin(cv, line([(0.22, 0.55), (0.16, 0.48), (0.12, 0.50)], mw(0.016, 0.006)), '#3a3e46', sh=0.3)
    S(cv, ell(0.12, 0.50, 0.018), '#7a5a3a', bv=0.004, gl=0.4, sh=0.2)
    wheel(cv, 0.62, 0.74, 0.20, col='#5a5a48', spokes=12)


if __name__ == '__main__':
    run('icons_r11_rp', ICONS, 'r11_rp', procs=4)
