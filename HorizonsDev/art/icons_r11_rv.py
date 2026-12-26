"""Round 11 "Grandeur" - thread RV "the Screen": 14 ids (9 buildings, 4 World Wonders, 1 capstone National Wonder),
icon + splash from one scene each.  Painter r11-art-b5, 2026-11-28.  Requests: staging/RV/art_RV.tsv.

    python icons_r11_rv.py [ids] [--procs 4]                        -> art/out/r11_rv/ icons, sheets, lint
    $env:PAINT_MODE='splash'; python icons_r11_rv.py; Remove-Item Env:PAINT_MODE

Projected light from the camera obscura to the light stage.  Signs, marquees, clocks and screens carry no letters
or digits; the two-moon desert on the production stage is Mars with Phobos and Deimos."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_threads_a import hat_m, HATC
from icons_r8_units_a import fig as _fig
import kit_people as KP

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.06, XMAX + 0.06


# ===================================================================================== own helpers
MORE_POSES = {
    'sit': dict(h=(0.02, 0.76), n=(0.0, 0.64), p=(-0.02, 0.32), l1=[(0.20, 0.32), (0.20, 0.0)], l2=[(0.17, 0.31), (0.15, 0.0)],
                a1=[(0.08, 0.46), (0.22, 0.46)], a2=[(0.06, 0.46), (0.18, 0.47)]),
    'bend': dict(h=(0.20, 0.70), n=(0.14, 0.64), p=(-0.02, 0.44), l1=[(0.08, 0.24), (0.10, 0.0)], l2=[(-0.04, 0.23), (-0.08, 0.0)],
                 a1=[(0.22, 0.48), (0.30, 0.36)], a2=[(0.16, 0.50), (0.24, 0.40)]),
    'work': dict(h=(0.10, 0.80), n=(0.07, 0.70), p=(-0.02, 0.44), l1=[(0.10, 0.24), (0.14, 0.0)], l2=[(-0.04, 0.23), (-0.08, 0.0)],
                 a1=[(0.16, 0.54), (0.28, 0.46)], a2=[(0.12, 0.54), (0.24, 0.42)]),
    'point': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                  a1=[(0.16, 0.76), (0.32, 0.84)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
    'dance': dict(h=(0.04, 0.92), n=(0.02, 0.80), p=(0.0, 0.48), l1=[(0.14, 0.30), (0.26, 0.20)], l2=[(-0.02, 0.24), (-0.04, 0.0)],
                  a1=[(0.14, 0.88), (0.24, 1.00)], a2=[(-0.14, 0.82), (-0.26, 0.90)]),
}
HATM_KINDS = ('top', 'boater', 'bowler', 'wig', 'toque', 'basin', 'bonnet', 'long', 'bun', 'coif', 'veil', 'skull',
              'futou', 'tonsure', 'feather')


def figure(cv, cx, base, s, d=1, pose='stand', coat='#7a3a2a', legs=None, robe=None, skin=None, hat='hair', hatc=None,
           weapon_=None, wang=None, armc=None, sh=0.2):
    """person() plus round-8 hats (top, bowler, wig ...), extra poses and a long robe (copied from icons_r11_wm)."""
    J = dict(MORE_POSES.get(pose) or POSES.get(pose)) if isinstance(pose, str) else dict(pose)
    P, T = pz(cx, base, s, d, **J)
    P['_pose'] = pose if isinstance(pose, str) else 'custom'
    P['_wang'] = wang if wang is not None else 82
    skin = SKINS[1] if skin is None else skin
    hx, hy = P['h']
    hr = s * 0.077
    back, top = (hat_m(hx, hy, hr, hat, d) if hat in HATM_KINDS else (None, None))
    hc = HATC.get(hat, '#2a1e16') if hatc is None else hatc
    seat = isinstance(pose, str) and pose == 'sit'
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
        if hat in HEADGEAR and hat != 'none':
            headgear(cv, hat, hx, hy, s, d, hatc)
        elif top is not None:
            KP.put_on(cv, hat, top, hc, hx, hy, hr, d, skin)
    _fig(cv, P, s, coat, legc=legs, armc=armc, skin=skin, feet='#2a2018', mid=mid, before=before)
    if weapon_:
        weapon(cv, weapon_, P, s, d)
    return P


def beam(cv, p, q0, q1, col='#fff4d0', a=0.3, soft=0.02):
    """a projected cone of light from point p to the edge q0-q1"""
    cv.add(col, blur(poly([p, q0, q1]), soft) * a)


def city_view(cv, y0, y1, x0=XL, x1=XR, tone=('#7a8a7a', '#5a6a6a', '#a8b0a8')):
    """roofs, spires and far hills (the camera obscura's living picture)"""
    rng = cv.rng
    h = y1 - y0
    cv.over(vgrad('#c8dce8', '#e8eef0', y0, y0 + h * 0.5), band(y0, y1))
    K.hills(cv, y0 + h * 0.45, '#7a9a7a', 0.03)
    m = Z()
    x = x0
    while x < x1:
        w = 0.03 + 0.04 * rng.random()
        hh = h * (0.12 + 0.18 * rng.random())
        m = union(m, rect(x, y1 - hh, x + w, y1), poly([(x - 0.003, y1 - hh), (x + w / 2, y1 - hh - h * 0.08), (x + w + 0.003, y1 - hh)]))
        if rng.random() < 0.12:
            m = union(m, poly([(x + w * 0.3, y1 - hh), (x + w * 0.5, y1 - hh - h * 0.35), (x + w * 0.7, y1 - hh)]))
        x += w
    cv.over(tone[1], m * band(y0, y1))
    cv.over(tone[0], lines([((xx, y1 - h * 0.3), (xx, y1)) for xx in np.arange(x0, x1, 0.05)], mw(0.004, 0.0015)) * m * 0.4)


def dish_(cv, cx, cy, r, ang=-35, col='#eef2f6'):
    """a parabolic dish seen three-quarter (a filled ellipse with a rim and a feed), tilted ang deg"""
    S(cv, rot(ell(cx, cy, r, r * 0.45), ang, cx, cy), rgrad(cx - r * 0.3, cy - r * 0.2, r * 1.6, '#ffffff', darken(col, 0.3)), bv=r * 0.25, gl=0.7, sh=0.35)
    D(cv, rot(ell(cx + r * 0.05, cy + r * 0.04, r * 0.8, r * 0.33), ang, cx, cy), darken(col, 0.12))
    a = math.radians(ang)
    fx, fy = cx - math.sin(a) * r * 0.6, cy - math.cos(a) * r * 0.6
    thin(cv, line([(cx, cy), (fx, fy)], mw(0.012, 0.004)), '#8a9098', sh=0.1)
    S(cv, ell(fx, fy, r * 0.08), '#5a6068', bv=0.004, sh=0.1)


def false_colour(cv, x0, y0, x1, y1):
    """a false-colour satellite scene: red vegetation fields, pale bare soil, a dark blue river"""
    rng = cv.rng
    cv.over('#d8c8a8', rect(x0, y0, x1, y1))
    cols = ['#d83a3a', '#b82a4a', '#e86a5a', '#f2e0c0', '#9a2a3a', '#c8b898']
    nx, ny = 5, 4
    for i in range(nx):
        for j in range(ny):
            xa, ya = x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny
            cv.over(cols[int(rng.integers(len(cols)))], rect(xa + 0.003, ya + 0.003, xa + (x1 - x0) / nx - 0.003, ya + (y1 - y0) / ny - 0.003) * 0.95)
    cv.over('#1a3a8a', line(bez((x0, y0 + (y1 - y0) * 0.3), (x0 + (x1 - x0) * 0.5, y0 + (y1 - y0) * 0.9), (x1, y0 + (y1 - y0) * 0.6), 16), max((y1 - y0) * 0.08, mw(0.012, 0.005))) * rect(x0, y0, x1, y1))


def reel(cv, cx, cy, r, col='#c8ccd4'):
    """a film reel: rim, hub and six round holes"""
    S(cv, ell(cx, cy, r), col, bv=r * 0.15, gl=0.8, sh=0.35)
    D(cv, union(*[ell(cx + r * 0.55 * math.cos(math.radians(a)), cy + r * 0.55 * math.sin(math.radians(a)), r * 0.2) for a in range(0, 360, 60)]), '#2a2a2e', depth=-1)
    S(cv, ell(cx, cy, r * 0.15), darken(col, 0.3), bv=0.004, gl=0.5, sh=0.1)


def film_strip(cv, pts, w, col='#1a1a1e', frames='#c8a878'):
    """a strip of film with sprocket holes along a polyline"""
    S(cv, line(pts, w), col, bv=0.004, gl=0.5, sh=0.3, ol=0.5)
    for (xa, ya), (xb, yb) in zip(pts[:-1], pts[1:]):
        L = math.hypot(xb - xa, yb - ya)
        n = max(1, int(L / (w * 1.2)))
        for t in np.linspace(0.5 / n, 1 - 0.5 / n, n):
            x, y = xa + (xb - xa) * t, ya + (yb - ya) * t
            cv.over(frames, ell(x, y, w * 0.28, w * 0.24) * 0.7)


def locomotive(cv, cx, rail, L, d=1, col='#1e1e22', smoke=True):
    """a steam locomotive in side view (simple: boiler, cab, chimney, wheels)"""
    Q = lambda a, b: (cx + d * a * L, rail - b * L)
    S(cv, union(rect(*Q(-0.30, 0.34), *Q(0.40, 0.14)) if d > 0 else rect(Q(0.40, 0)[0], rail - 0.34 * L, Q(-0.30, 0)[0], rail - 0.14 * L)), col, bv=0.01, gl=0.5, sh=0.3)
    S(cv, rect(min(Q(-0.50, 0)[0], Q(-0.26, 0)[0]), rail - 0.46 * L, max(Q(-0.50, 0)[0], Q(-0.26, 0)[0]), rail - 0.12 * L), col, bv=0.01, gl=0.4, sh=0.3)
    cx_, _ = Q(0.30, 0)
    S(cv, rect(cx_ - L * 0.04, rail - 0.50 * L, cx_ + L * 0.04, rail - 0.33 * L), col, bv=0.006, gl=0.4, sh=0.2)
    for a in (-0.38, -0.12, 0.12, 0.30):
        wheel(cv, Q(a, 0)[0], rail - 0.07 * L, 0.07 * L * (1.4 if -0.2 < a < 0.2 else 1.0), col='#5a1e1a', spokes=8)
    if smoke:
        K.puff(cv, cx_ - d * L * 0.06, rail - 0.58 * L, L * 0.14, 5)


# ===================================================================================== Medieval (2)
@building('medieval', 'interior')
def hz_view_painters_studio(cv):
    thin(cv, lines([((0.18, 0.92), (0.30, 0.10)), ((0.54, 0.92), (0.42, 0.10)), ((0.36, 0.92), (0.36, 0.30))], mw(0.022, 0.009)), '#6a4426', sh=0.35)   # easel
    S(cv, rect(0.12, 0.70, 0.60, 0.74), '#6a4426', bv=0.006, sh=0.3)
    can = rect(0.10, 0.22, 0.62, 0.68)
    S(cv, can, '#f2ead6', bv=0.006, gl=0.2, sh=0.4)
    def painting(c):
        c.over(vgrad('#a8c8e0', '#e8e0c8', 0.22, 0.48), band(-1, 2))
        for x, w, h in ((0.14, 0.10, 0.12), (0.24, 0.08, 0.16), (0.44, 0.10, 0.10), (0.52, 0.09, 0.14)):
            S(c, rect(x, 0.48 - h, x + w, 0.50), '#e0b88a', bv=0.004, sh=0.1)
        S(c, ell(0.34, 0.36, 0.06, 0.06) * band(-9, 0.37), '#8a9aa8', bv=0.01, gl=0.5, sh=0.1)          # domes
        S(c, rect(0.29, 0.37, 0.39, 0.50), '#e8dcc0', bv=0.004, sh=0.1)
        S(c, ell(0.48, 0.38, 0.03, 0.03) * band(-9, 0.385), '#8a9aa8', bv=0.006, gl=0.5, sh=0.1)
        c.over(vgrad('#3a8ab8', '#1a5a8a', 0.50, 0.68), band(0.50, 2))                                    # the canal
        c.add('#ffffff', lines([((x, 0.56 + 0.03 * (i % 3)), (x + 0.05, 0.56 + 0.03 * (i % 3))) for i, x in enumerate(np.arange(0.12, 0.60, 0.07))], mw(0.006, 0.0025)) * 0.5)
    inside(cv, can * rect(0.10, 0.22, 0.46, 0.68), painting)                                              # half finished: the right part is still bare
    cv.over('#8a7a5a', lines([((0.46, 0.30), (0.58, 0.30)), ((0.46, 0.42), (0.60, 0.40)), ((0.48, 0.52), (0.60, 0.54))], mw(0.006, 0.0025)) * 0.5)
    S(cv, rect(0.64, 0.52, 0.94, 0.72), vgrad('#a8784a', '#6a4426', 0.52, 0.72), bv=0.012, gl=0.3, sh=0.45)   # the box camera
    S(cv, poly([(0.64, 0.54), (0.70, 0.46), (0.94, 0.46), (0.94, 0.52)]), '#8a5a32', bv=0.008, sh=0.3)
    S(cv, union(rect(0.56, 0.58, 0.64, 0.66), ell(0.56, 0.62, 0.02, 0.04)), BRASS, bv=0.008, gl=0.8, sh=0.3)
    S(cv, ell(0.555, 0.62, 0.014, 0.03), '#3a5a7a', bv=0.004, gl=0.9, sh=0)
    S(cv, rect(0.68, 0.72, 0.90, 0.92), '#5a3a22', bv=0.006, sh=0.3)


def _outlook(cv, base, s, x=0.5):
    """Short's Observatory / the Outlook Tower on Castlehill: a tall stone tenement with a domed camera-obscura turret"""
    w = 0.34 * s
    h = 0.54 * s
    b = house(cv, x, base, w, h, wall='#8a8478', roof='flat', windows='rows', winc='#2a3038', courses='stone', door=True, storeys=5)
    S(cv, rect(x - w / 2 - 0.01, base - h - 0.03, x + w / 2 + 0.01, base - h), '#6a645a', bv=0.006, sh=0.3)            # parapet
    cv.over('#5a544a', lines([((xx, base - h - 0.05), (xx, base - h - 0.03)) for xx in np.arange(x - w / 2, x + w / 2 + 0.001, 0.025)], mw(0.008, 0.003)) * 0.9)
    tw = w * 0.50
    S(cv, rect(x - tw / 2, base - h - 0.17 * s, x + tw / 2, base - h - 0.02), '#7a7468', bv=0.008, sh=0.3)            # the octagonal turret
    D(cv, rect(x - tw * 0.12, base - h - 0.14 * s, x + tw * 0.12, base - h - 0.06 * s), '#2a3038', depth=-1)
    S(cv, ell(x, base - h - 0.17 * s, tw * 0.58, 0.10 * s) * band(-9, base - h - 0.17 * s + 0.002), '#2a2e34', bv=0.012, gl=0.5, sh=0.25)   # dark dome
    S(cv, union(rect(x - 0.012 * s, base - h - 0.31 * s, x + 0.012 * s, base - h - 0.25 * s), ell(x, base - h - 0.25 * s, 0.03 * s, 0.012 * s)), '#3a3e46', bv=0.004, sh=0.2)
    S(cv, ell(x, base - h - 0.32 * s, 0.022 * s), '#8ac0e0', bv=0.004, gl=0.9, sh=0.1)                                    # the lens
    return b


@wonder('medieval', 'city', tod='day', flank='town', people='none', horizon=0.76)
def hz_outlook_tower(cv):
    """The Outlook Tower, Edinburgh: Maria Short's camera obscura (1853), Patrick Geddes's 'index museum' (1892)."""
    if ICON:
        house(cv, 0.12, 0.92, 0.22, 0.36, wall='#9a9488', roof='gable', roofc='#4a4e56', windows='rows', courses='stone', door=False)
        house(cv, 0.88, 0.92, 0.22, 0.30, wall='#a49e90', roof='gable', roofc='#4a4e56', windows='rows', courses='stone', door=False)
        _outlook(cv, 0.94, 1.02)
        return
    # splash: the dark round room at the top, Victorians around the white dish with the living picture of the city
    cv.fill(vgrad('#1a1a20', '#0a0a0e', 0.0, 1.0))
    cv.add('#fff4d8', blur(poly([(0.48, -0.05), (0.52, -0.05), (0.80, 0.62), (0.20, 0.62)]), 0.04) * 0.10)
    S(cv, union(rect(0.47, -0.05, 0.53, 0.06), ell(0.5, 0.06, 0.05, 0.02)), '#3a3e46', bv=0.006, gl=0.5, sh=0.2)     # lens housing in the ceiling
    S(cv, poly([(0.30, 0.62), (0.70, 0.62), (0.62, 0.96), (0.38, 0.96)]), '#3a2a1c', bv=0.01, sh=0.3)              # the table's pedestal
    dish = ell(0.5, 0.60, 0.46, 0.17)
    S(cv, dish, '#f4f2ea', bv=0.02, gl=0.3, sh=0.4)
    inside(cv, ell(0.5, 0.60, 0.43, 0.15), lambda c: city_view(c, 0.45, 0.75, 0.07, 0.93))
    cv.glow(dish, '#fff4d8', 0.06, 0.4)
    for (x, d_, hat, c) in ((-0.03, 1, 'top', '#2a2a30'), (-0.14, 1, 'bonnet', '#4a2a3a'), (1.03, -1, 'bowler', '#2a2e3a'), (1.14, -1, 'bonnet', '#3a3a2a')):
        P = figure(cv, x, 0.98, 0.42, d=d_, pose='bend', coat=c, legs='#1a1a1e', robe=c if hat == 'bonnet' else None, hat=hat)
        cv.add('#fff4d8', blur(ell(P['h'][0], P['h'][1], 0.04), 0.02) * 0.25)


# ===================================================================================== Renaissance (2)
@building('renaissance', 'hall', horizon=0.80)
def hz_lantern_theatre(cv):
    cv.mul(band(-1, 2), 0.72)
    S(cv, rect(0.12, 0.08, 0.88, 0.56), '#e8e4d8', bv=0.006, gl=0.1, sh=0.4)                              # the screen
    cv.mul(band(-1, 2) * (1 - rect(0.12, 0.08, 0.88, 0.56)), 0.3)
    disc = ell(0.50, 0.32, 0.20)
    cv.over('#ffe8a0', disc)
    cv.glow(disc, '#ffd870', 0.06, 0.6)
    S(cv, ell(0.52, 0.31, 0.12), rgrad(0.48, 0.28, 0.14, '#fff8e0', '#c8b080'), bv=0.02, gl=0.3, sh=0.1, ol=0.3)   # the painted moon
    D(cv, ells([(0.48, 0.28, 0.025, 0.02), (0.56, 0.34, 0.02, 0.016), (0.50, 0.37, 0.012, 0.01)]), '#b8a070', depth=-1)
    beam(cv, (0.50, 0.74), (0.32, 0.32), (0.68, 0.32), '#fff4d0', 0.22)
    S(cv, rect(0.24, 0.80, 0.76, 0.84), '#5a3a22', bv=0.006, sh=0.4)                                       # table
    S(cv, union(rect(0.40, 0.66, 0.60, 0.80), ell(0.50, 0.66, 0.10, 0.02)), vgrad('#e8c060', '#9a7020', 0.62, 0.80), bv=0.016, gl=0.8, sh=0.4)   # the brass lantern
    S(cv, union(rect(0.47, 0.56, 0.53, 0.66), poly([(0.45, 0.58), (0.50, 0.53), (0.55, 0.58)])), '#b88a30', bv=0.006, gl=0.7, sh=0.2)
    S(cv, union(rect(0.56, 0.70, 0.66, 0.75), ell(0.66, 0.725, 0.012, 0.03)), BRASS, bv=0.006, gl=0.8, sh=0.2)
    S(cv, ell(0.666, 0.725, 0.01, 0.022), '#fff4d0', bv=0.002, sh=0)
    busts(cv, list(np.linspace(-0.02, 1.02, 8)), 0.98, 0.14, ['#1a1a20', '#2a2420', '#2a2a36'], hats=('top', 'hair', 'bonnet'), dim=0.4)


@wonder('renaissance', 'town', tod='dusk', flank='town', people='none', horizon=0.80)
def hz_royal_polytechnic_institution(cv):
    """The Royal Polytechnic Institution, 309 Regent Street (1838): the home of the great magic-lantern shows."""
    if ICON:
        stone = '#ece2c8'
        S(cv, rect(0.06, 0.18, 0.94, 0.92), vgrad(stone, '#b8aa88', 0.18, 0.92), bv=0.01, sh=0.4)          # the classical front
        S(cv, rect(0.04, 0.12, 0.96, 0.19), lighten(stone, 0.1), bv=0.008, gl=0.3, sh=0.3)
        for x in (0.14, 0.30, 0.70, 0.86):
            S(cv, rect(x - 0.035, 0.20, x + 0.035, 0.86), hgrad(lighten(stone, 0.12), darken(stone, 0.18), x - 0.035, x + 0.035), bv=0.012, gl=0.3, sh=0.3)
            S(cv, rect(x - 0.05, 0.19, x + 0.05, 0.23), lighten(stone, 0.1), bv=0.004, sh=0.2)
        win = union(rect(0.38, 0.30, 0.62, 0.60), ell(0.50, 0.30, 0.12, 0.10))
        cv.over(vgrad('#fff4c0', '#ffb040', 0.20, 0.60), win)                                              # the great glowing window
        cv.glow(win, '#ffc860', 0.06, 0.8)
        D(cv, lines([((0.50, 0.20), (0.50, 0.60)), ((0.38, 0.45), (0.62, 0.45))], mw(0.012, 0.005)), '#4a3a2a')
        D(cv, union(rect(0.43, 0.70, 0.57, 0.92), ell(0.50, 0.70, 0.07)), '#2a1e16', depth=-1)
        S(cv, rect(0.06, 0.88, 0.94, 0.92), darken(stone, 0.15), bv=0.004, sh=0.3)
        return
    # splash: the crowded lecture theatre, a ship in a storm on the great screen, the lantern on its platform
    cv.fill(vgrad('#1a1418', '#0a080a', 0.0, 1.0))
    scr = rect(0.12, 0.06, 0.88, 0.52)
    def storm(c):
        c.fill(vgrad('#2a3a5a', '#5a7aa0', 0.06, 0.40))
        c.over(vgrad('#1a3a6a', '#0a1a3a', 0.36, 0.52), band(0.36, 2))
        for x in np.arange(0.12, 0.90, 0.08):
            c.over('#e8f0f8', poly([(x, 0.40), (x + 0.04, 0.34), (x + 0.07, 0.40)]) * 0.8)
        ship(c, 0.50, 0.40, 0.36, kind='sail', d=1, hull='#2a1a12', sail='#f2ead6')
    inside(cv, scr, storm)
    cv.glow(scr, '#ffe8b0', 0.05, 0.3)
    D(cv, sub(rect(0.11, 0.05, 0.89, 0.53), scr), '#2a2018')
    beam(cv, (1.12, 0.52), (0.12, 0.06), (0.88, 0.52), '#fff0c0', 0.08, soft=0.04)
    S(cv, rect(1.00, 0.62, 1.30, 0.70), '#3a2a1c', bv=0.006, sh=0.3)                                       # the platform
    S(cv, union(rect(1.06, 0.38, 1.18, 0.62), ell(1.12, 0.38, 0.06, 0.015)), vgrad('#e8c060', '#9a7020', 0.38, 0.62), bv=0.016, gl=0.8, sh=0.4)   # the tall lantern
    S(cv, union(rect(1.02, 0.46, 1.06, 0.54), ell(1.02, 0.50, 0.012, 0.04)), BRASS, bv=0.006, gl=0.8, sh=0.2)
    cv.glow(ell(1.01, 0.50, 0.015), '#fff4c0', 0.04, 1.0)
    P = figure(cv, -0.10, 0.70, 0.40, d=1, pose='point', coat='#1a1a20', legs='#1a1a20', hat='hair', hatc='#4a3a2a', weapon_='staff', wang=40)
    for row, (y, s_) in enumerate(((0.80, 0.13), (0.92, 0.16), (1.04, 0.19))):
        busts(cv, list(np.linspace(XL + 0.06, XR - 0.06, 14 - row * 2)), y, s_, ['#1a1a20', '#2a2420', '#3a2a36', '#2a2a2a', '#4a3a2a'],
              hats=('top', 'top', 'bonnet', 'hair'), dim=0.35 - row * 0.1)


# ===================================================================================== Industrial (2)
@building('industrial', 'city', tod='dusk')
def hz_newsreel_theatre(cv):
    S(cv, rect(0.10, 0.10, 0.90, 0.88), vgrad('#f0e6cc', '#c8b890', 0.1, 0.88), bv=0.01, sh=0.4)            # cream front
    S(cv, rect(0.06, 0.06, 0.94, 0.12), '#a8281e', bv=0.006, sh=0.3)
    S(cv, ell(0.50, 0.24, 0.09), '#f8f4ea', bv=0.012, gl=0.5, sh=0.3)                                       # the round clock (no numerals)
    S(cv, ring(0.50, 0.24, 0.09, 0.09, mw(0.016, 0.006)), '#1a1a1e', bv=0.004, gl=0.5, sh=0)
    cv.over('#1a1a1e', union(*[ell(0.50 + 0.068 * math.cos(math.radians(a)), 0.24 + 0.068 * math.sin(math.radians(a)), 0.007) for a in range(0, 360, 30)]))
    cv.over('#1a1a1e', union(line([(0.50, 0.24), (0.50, 0.185)], mw(0.014, 0.005)), line([(0.50, 0.24), (0.545, 0.26)], mw(0.012, 0.004))))
    mq = poly([(0.06, 0.40), (0.94, 0.40), (0.98, 0.50), (0.02, 0.50)])                                    # the lit marquee
    S(cv, mq, '#a8281e', bv=0.01, gl=0.4, sh=0.45)
    D(cv, rect(0.12, 0.42, 0.88, 0.47), '#f8f0d0')
    for x in np.arange(0.06, 0.95, 0.04):
        glowdot(cv, x, 0.405, mw(0.008, 0.004), '#ffe8a0', 0.8)
        glowdot(cv, x, 0.495, mw(0.008, 0.004), '#ffe8a0', 0.8)
    D(cv, rect(0.36, 0.56, 0.64, 0.88), '#1a1a1e', depth=-1)                                               # doors, warm inside
    cv.over('#ffc870', rect(0.38, 0.58, 0.49, 0.86) * 0.7)
    cv.over('#ffc870', rect(0.51, 0.58, 0.62, 0.86) * 0.7)
    for x in (0.20, 0.80):
        D(cv, rect(x - 0.06, 0.58, x + 0.06, 0.76), '#2a2a30', depth=-1)
    S(cv, rect(0.70, 0.78, 0.90, 0.94), '#3a3a40', bv=0.006, sh=0.3)                                       # the newspaper stand
    for i in range(3):
        S(cv, rot(rect(0.71 + i * 0.06, 0.74, 0.77 + i * 0.06, 0.82), 8, 0.74 + i * 0.06, 0.78), '#f2eee4', bv=0.003, sh=0.2)
        cv.over('#5a5a5a', lines([((0.72 + i * 0.06, 0.76 + k * 0.015), (0.76 + i * 0.06, 0.76 + k * 0.015)) for k in range(4)], mw(0.004, 0.0015)) * 0.6)


@wonder('industrial', 'interior', national=True, people='none', horizon=0.80)
def hz_capstone_screen(cv):
    """The GPO Film Unit (London, 1933-1940; Night Mail, 1936): its film can (icon) and its cutting room (splash)."""
    if ICON:
        K.interior(cv, '#2a1414', '#8a2a24', 0.5, 0.44)
        S(cv, ell(0.40, 0.58, 0.30, 0.30), vgrad('#e8eaee', '#8a9098', 0.28, 0.88), bv=0.04, gl=0.8, sh=0.45)      # the can
        S(cv, ring(0.40, 0.58, 0.26, 0.26, mw(0.012, 0.005)), '#a8acb4', bv=0.004, gl=0.6, sh=0)
        S(cv, crown_m(0.40, 0.50, 0.16), '#c8342a', bv=0.006, gl=0.4, sh=0, ol=0.4)                            # stamped crown ...
        posthorn(cv, 0.40, 0.68, 0.16, col='#c8342a', cord='#c8342a')                                         # ... and posthorn
        S(cv, rot(ell(0.66, 0.30, 0.26, 0.22), 30, 0.66, 0.30) * band(-9, 0.42), vgrad('#f2f4f6', '#9aa0a8', 0.1, 0.42), bv=0.03, gl=0.8, sh=0.4)   # lid half open
        reel(cv, 0.70, 0.36, 0.13)
        film_strip(cv, [(0.80, 0.42), (0.90, 0.56), (0.86, 0.74), (0.74, 0.88), (0.58, 0.92)], mw(0.05, 0.03))
        return
    # splash: the cutting room in the 1930s - editing bench, strips hanging on a line, the mail train on the wall screen
    cv.mul(band(-1, 2), 0.55)
    scr = rect(0.50, 0.08, 0.96, 0.40)
    def night_mail(c):
        c.fill(vgrad('#0a0e1a', '#2a3044', 0.08, 0.40))
        c.over('#4a4e56', band(0.34, 0.40))
        locomotive(c, 0.62, 0.34, 0.26, d=1)
        for i in range(3):
            S(c, rect(0.36 - i * 0.12, 0.24, 0.46 - i * 0.12, 0.33), '#3a3a2a', bv=0.004, sh=0.1)
            c.over('#ffd880', rect(0.375 - i * 0.12, 0.26, 0.445 - i * 0.12, 0.28))
    S(cv, rrect(0.49, 0.07, 0.97, 0.41, 0.01), '#2a2420', bv=0.006, sh=0.3)
    inside(cv, scr, night_mail)
    thin(cv, line([(-0.25, 0.10), (0.44, 0.12)], 0.004), '#5a4a3a', sh=0)                                  # the line of hanging strips
    for x in np.arange(-0.20, 0.42, 0.06):
        film_strip(cv, [(x, 0.115), (x + 0.01, 0.34 + 0.06 * math.sin(x * 20))], 0.022, col='#2a2420', frames='#a89070')
    thin(cv, line([(0.20, 0.0), (0.20, 0.44)], 0.004), '#3a3a3a', sh=0)
    S(cv, poly([(0.14, 0.44), (0.26, 0.44), (0.24, 0.48), (0.16, 0.48)]), '#3a5a4a', bv=0.006, sh=0.2)
    cv.add('#ffd890', blur(ell(0.20, 0.66, 0.40, 0.18), 0.06) * 0.35)
    S(cv, rect(-0.20, 0.68, 0.70, 0.74), '#5a3a22', bv=0.008, sh=0.4)                                      # the editing bench
    for x in (-0.04, 0.38):
        reel(cv, x, 0.62, 0.07)
    film_strip(cv, [(-0.04, 0.68), (0.18, 0.66), (0.38, 0.68)], 0.02)
    for x, d_, robe, c in ((0.06, 1, None, '#f2ece0'), (0.20, 1, '#5a3a4a', '#8a6a5a'), (0.48, -1, None, '#e8e0d0')):
        figure(cv, x, 0.98, 0.40, d=d_, pose='bend', coat=c, robe=robe, legs='#3a3a44', hat='bun' if robe else 'hair', hatc='#4a3020')
    figure(cv, 0.80, 0.98, 0.42, d=-1, pose='stand', coat='#6a5a42', legs='#3a3a44', hat='hair')


def crown_m(cx, cy, s):
    """a simple crown outline mask (the stamp on the can)"""
    return union(poly([(cx - s * 0.5, cy + s * 0.3), (cx - s * 0.5, cy - s * 0.2), (cx - s * 0.25, cy + s * 0.05), (cx, cy - s * 0.35),
                       (cx + s * 0.25, cy + s * 0.05), (cx + s * 0.5, cy - s * 0.2), (cx + s * 0.5, cy + s * 0.3)]),
                 ells([(cx - s * 0.5, cy - s * 0.24, s * 0.06, s * 0.06), (cx, cy - s * 0.40, s * 0.07, s * 0.07), (cx + s * 0.5, cy - s * 0.24, s * 0.06, s * 0.06)]))


# ===================================================================================== Atomic (4)
@building('atomic', 'interior')
def hz_video_rental_store(cv):
    S(cv, rect(0.04, 0.06, 0.96, 0.22), '#1e4ac8', bv=0.01, gl=0.4, sh=0.4)                                # the bright sign: a film reel
    reel(cv, 0.50, 0.14, 0.065, col='#ffd030')
    film_strip(cv, [(0.56, 0.16), (0.70, 0.12), (0.88, 0.15)], mw(0.035, 0.02), col='#ffd030', frames='#1e4ac8')
    film_strip(cv, [(0.44, 0.16), (0.30, 0.12), (0.12, 0.15)], mw(0.035, 0.02), col='#ffd030', frames='#1e4ac8')
    cols = ['#e8302a', '#ffd030', '#2a6ad8', '#2aa84a', '#f2f2ee', '#e86aa8', '#1a1a1e', '#f28a2a']
    rng = cv.rng
    for r, y in enumerate((0.44, 0.64, 0.84)):
        S(cv, rect(0.04, y, 0.96, y + 0.03), '#c8ccd2', bv=0.004, gl=0.5, sh=0.4)                         # shelves
        x = 0.06
        while x < 0.92:
            w = 0.055 + 0.01 * rng.random()
            c = cols[int(rng.integers(len(cols)))]
            S(cv, rect(x, y - 0.17, x + w - 0.006, y), vgrad(lighten(c, 0.15), darken(c, 0.15), y - 0.17, y), bv=0.004, gl=0.5, sh=0.25, ol=0.45)
            D(cv, rect(x + 0.008, y - 0.12, x + w - 0.014, y - 0.08), '#f8f4ea' if c != '#f2f2ee' else '#2a2a2e')
            x += w


@building('atomic', 'country', tod='day', horizon=0.62)
def hz_earth_observation_centre(cv):
    house(cv, 0.30, 0.74, 0.44, 0.16, wall='#e8eaee', roof='flat', windows='band', winc='#3a5a7a', door=True)
    thin(cv, line([(0.30, 0.58), (0.30, 0.44)], mw(0.02, 0.008)), '#c8ccd2', sh=0.3)
    dish_(cv, 0.30, 0.36, 0.20, ang=-30)
    S(cv, rect(0.54, 0.40, 0.96, 0.92), '#2a2e36', bv=0.012, gl=0.4, sh=0.45)                               # the screen in front
    false_colour(cv, 0.57, 0.43, 0.93, 0.80)
    cv.glow(rect(0.57, 0.43, 0.93, 0.80), '#ff8a8a', 0.02, 0.3)
    S(cv, rect(0.62, 0.92, 0.88, 0.96), '#3a3e46', bv=0.004, sh=0.3)


@wonder('atomic', 'country', tod='day', ground='#7a9a48', people='none', horizon=0.62)
def hz_eros_data_center(cv):
    """The EROS Data Center near Sioux Falls, South Dakota (1973): the Landsat archive on the open prairie."""
    rng = cv.rng
    cv.over(vgrad('#6a9ad8', '#c8e0f4', 0.0, 0.62), band(-1, 0.62))
    cv.over('#c8a850', band(0.66, 0.70) * 0.6)
    for i in range(int(14 * (XMAX - XMIN))):                                                             # prairie grass streaks
        x, y = randx(rng), 0.70 + 0.30 * rng.random()
        cv.over('#9ab858' if rng.random() < 0.5 else '#d8c070', line([(x, y), (x + 0.04, y)], mw(0.008, 0.003)) * 0.5)
    x0, x1 = (0.04, 0.70) if ICON else (-0.20, 0.70)
    S(cv, rect(x0, 0.56, x1, 0.70), vgrad('#d8d4c8', '#a8a498', 0.56, 0.70), bv=0.008, sh=0.4)               # long low concrete block
    cv.over('#1e2a36', rect(x0 + 0.02, 0.59, x1 - 0.02, 0.655) * 0.95)                                     # dark glass band
    cv.over('#c8c4b8', lines([((x, 0.59), (x, 0.655)) for x in np.arange(x0 + 0.06, x1, 0.06)], mw(0.008, 0.003)) * 0.9)
    S(cv, rect(x0 - 0.01, 0.545, x1 + 0.01, 0.565), '#e8e4d8', bv=0.004, sh=0.3)
    thin(cv, line([(0.82, 0.70), (0.80, 0.46)], mw(0.026, 0.01)), '#c8ccd2', sh=0.3)
    S(cv, poly([(0.74, 0.70), (0.90, 0.70), (0.84, 0.62), (0.78, 0.62)]), '#b8bcc4', bv=0.006, sh=0.3)
    dish_(cv, 0.80, 0.36, 0.20, ang=-38)
    if not ICON:
        win = rect(0.30, 0.595, 0.46, 0.655)                                                              # a technician at a lit window
        cv.over('#ffe8b0', win)
        false_colour(cv, 0.38, 0.60, 0.45, 0.65)
        cv.over('#2a2a30', union(ell(0.34, 0.615, 0.01, 0.012), rect(0.325, 0.627, 0.355, 0.655)) * win)
        for x in (1.0, 1.12, -0.24):
            K.tree(cv, x, 0.70, 0.12, kind='round', leaf='#4a7a3a')


@building('atomic', 'interior')
def hz_digital_cinema(cv):
    cv.fill(vgrad('#0a0a10', '#14141c', 0.0, 1.0))
    beam(cv, (0.84, 0.30), (0.02, 0.06), (0.02, 0.62), '#f4f8ff', 0.35)
    m = poly([(0.84, 0.30), (0.02, 0.06), (0.02, 0.62)])
    cv.over('#ffffff', lines([((0.84, 0.30), (0.02, y)) for y in np.linspace(0.08, 0.60, 9)] +
                             [((0.84 - 0.82 * t, 0.30 - 0.24 * t), (0.84 - 0.82 * t, 0.30 + 0.32 * t)) for t in np.linspace(0.15, 0.95, 8)], mw(0.004, 0.0015)) * m * 0.35)   # the pixel grid
    S(cv, rrect(0.72, 0.20, 0.98, 0.42, 0.02), vgrad('#3a3e46', '#1a1c22', 0.2, 0.42), bv=0.012, gl=0.6, sh=0.4)   # the projector
    S(cv, ell(0.74, 0.30, 0.03, 0.05), '#ffffff', bv=0.006, gl=0.9, sh=0)
    cv.glow(ell(0.74, 0.30, 0.03), '#ffffff', 0.06, 1.0)
    cv.over('#e8302a', lines([((0.80, y), (0.94, y)) for y in (0.36, 0.38)], mw(0.006, 0.002)) * 0.6)
    for r, y in enumerate((0.70, 0.82, 0.95)):                                                             # red seats
        for x in np.arange(0.04 + 0.03 * (r % 2), 0.98, 0.10):
            S(cv, union(rrect(x - 0.04, y - 0.08, x + 0.04, y, 0.02), rect(x - 0.045, y - 0.02, x + 0.045, y + 0.02)), vgrad('#d83a3a', '#7a1a1a', y - 0.08, y + 0.02), bv=0.012, gl=0.3, sh=0.4)


# ===================================================================================== Information (4)
@building('information', 'orbit', limb_y=1.5)
def hz_earth_viewing_cupola(cv):
    def earth(c):
        K.planet(c, 0.5, 0.95, 0.80, 'earth')
    inside(cv, band(-1, 2), earth)
    frame = band(-1, 2)
    hexo = regpoly(0.5, 0.52, 0.47, 6, math.pi / 6)
    hexi = regpoly(0.5, 0.52, 0.20, 6, math.pi / 6)
    win = Z()
    for k in range(6):                                                                                   # six trapezoid windows round a big round one
        a0, a1 = math.radians(30 + 60 * k + 4), math.radians(90 + 60 * k - 4)
        win = union(win, poly([(0.5 + 0.23 * math.cos(a0), 0.52 + 0.23 * math.sin(a0)), (0.5 + 0.43 * math.cos(a0), 0.52 + 0.43 * math.sin(a0)),
                               (0.5 + 0.43 * math.cos(a1), 0.52 + 0.43 * math.sin(a1)), (0.5 + 0.23 * math.cos(a1), 0.52 + 0.23 * math.sin(a1))]))
    win = union(win, ell(0.5, 0.52, 0.17))
    cv.shape(sub(frame, win), '#9aa2ac', bevel=0.02, gloss=0.6, shadow=0.0, outline=0.6, ow=mw(0.012, 0.005))
    cv.shape(sub(hexo, win), '#c8ccd4', bevel=0.02, gloss=0.6, shadow=0.0, outline=0.6, ow=mw(0.012, 0.005))
    cv.mul(sub(frame, hexo), 0.45)
    cv.add('#ffffff', win * blur(poly([(0.30, 0.20), (0.46, 0.20), (0.30, 0.50)]), 0.02) * 0.25)


@building('information', 'hall', horizon=0.82)
def hz_virtual_production_stage(cv):
    cv.fill(vgrad('#14141c', '#0a0a10', 0.0, 1.0))
    scr = ell(0.5, 0.80, 0.60, 0.72) * band(0.08, 0.80)
    def mars(c):
        c.fill(vgrad('#e8a060', '#f4c890', 0.08, 0.50))
        c.over(vgrad('#c8603a', '#8a3a22', 0.50, 0.80), band(0.50, 2))
        K.hills(c, 0.52, '#b85a34', 0.04)
        S(c, ell(0.30, 0.22, 0.05), '#a89a8a', bv=0.01, gl=0.3, sh=0)
        S(c, ell(0.70, 0.16, 0.025), '#c8bcaa', bv=0.006, gl=0.3, sh=0)
    inside(cv, scr, mars)
    cv.over('#000000', lines([((x, 0.0), (x, 0.82)) for x in np.arange(-0.1, 1.1, 0.08)] + [((-0.1, y), (1.1, y)) for y in np.arange(0.12, 0.82, 0.08)], mw(0.004, 0.0015)) * scr * 0.35)   # LED panels
    cv.glow(scr, '#ff9a5a', 0.05, 0.3)
    cv.over('#2a2a30', band(0.80, 1.05))
    cv.add('#ff8a4a', blur(ell(0.5, 0.82, 0.5, 0.06), 0.04) * 0.4)
    figure(cv, 0.46, 0.84, 0.22, d=-1, pose='stand', coat='#e8e4d8', legs='#5a4a3a', hat='hair')            # the actor
    S(cv, rect(0.80, 0.70, 0.84, 0.92), '#3a3e46', bv=0.006, sh=0.3)                                      # camera crane
    thin(cv, line([(0.82, 0.72), (0.66, 0.52)], mw(0.024, 0.01)), '#4a4e56', sh=0.3)
    S(cv, rrect(0.60, 0.48, 0.70, 0.56, 0.01), '#1a1a1e', bv=0.008, gl=0.6, sh=0.3)
    S(cv, ell(0.60, 0.52, 0.012, 0.025), '#4a8ac8', bv=0.004, gl=0.9, sh=0)
    S(cv, poly([(0.74, 0.94), (0.90, 0.94), (0.86, 0.90), (0.78, 0.90)]), '#2a2a30', bv=0.006, sh=0.3)


def _light_stage(cv, cx, cy, r, sitter=True):
    """a geodesic dome of small white lamps and cameras on black struts around a seated figure"""
    pts = []
    for ring_i, (lat, n) in enumerate(((-70, 5), (-45, 10), (-20, 14), (5, 16), (30, 14))):
        for k in range(n):
            lon = 360.0 * k / n + (ring_i % 2) * 180.0 / n
            x = cx + r * math.cos(math.radians(lat)) * math.sin(math.radians(lon))
            y = cy + r * math.sin(math.radians(lat)) * 0.92
            z = math.cos(math.radians(lat)) * math.cos(math.radians(lon))
            pts.append((x, y, z, ring_i, k, n))
    segs = []
    by_ring = {}
    for p in pts:
        by_ring.setdefault(p[3], []).append(p)
    for ri, row in by_ring.items():
        for i in range(len(row)):
            a, b = row[i], row[(i + 1) % len(row)]
            if a[2] > -0.2 or b[2] > -0.2:
                segs.append(((a[0], a[1]), (b[0], b[1])))
        if ri + 1 in by_ring:
            nxt = by_ring[ri + 1]
            for a in row:
                b = min(nxt, key=lambda q: (q[0] - a[0]) ** 2 + (q[1] - a[1]) ** 2)
                segs.append(((a[0], a[1]), (b[0], b[1])))
    thin(cv, lines(segs, mw(0.008, 0.004)), '#5a6474', sh=0.1, ol=0.3)
    back = [p for p in pts if p[2] < 0]
    front = [p for p in pts if p[2] >= 0]
    for (x, y, z, *_r) in back:
        glowdot(cv, x, y, mw(0.016, 0.006), '#e8f0ff', 0.7)
    if sitter:
        cv.add('#bfe4ff', blur(ell(cx, cy + r * 0.10, r * 0.34, r * 0.40), 0.05) * 0.35)
        KP.bust(cv, cx, cy + r * 0.26, r * 0.36, r * 0.25, cx, cy + r * 0.015, r * 0.115, '#3a4a66', '#e2bc9c', '#4a3020', front=True, sh=0.2, ol=0.5)
    for i, (x, y, z, *_r) in enumerate(front):
        if i % 4 == 0:
            S(cv, rect(x - r * 0.025, y - r * 0.02, x + r * 0.025, y + r * 0.02), '#1a1a1e', bv=0.003, gl=0.6, sh=0.1, ol=0.4)
        else:
            glowdot(cv, x, y, mw(0.022, 0.008), '#ffffff', 1.0)


@wonder('information', 'hall', people='none', horizon=0.86)
def hz_light_stage(cv):
    """The light stage of Paul Debevec's group (USC Institute for Creative Technologies, from 2000): a sphere of lights."""
    cv.fill(vgrad('#0a0c14', '#05060a', 0.0, 1.0))
    cv.add('#9ad8ff', blur(ell(0.5, 0.50, 0.40, 0.40), 0.06) * 0.30)
    _light_stage(cv, 0.5, 0.50, 0.40)
    S(cv, rect(0.42, 0.78, 0.58, 0.92), '#1a1a20', bv=0.006, sh=0.3)
    if not ICON:
        for x in (-0.18, 1.06):                                                                           # technicians at their monitors
            for k in range(3):
                S(cv, rect(x + k * 0.07, 0.66, x + k * 0.07 + 0.06, 0.72), '#0a1420', bv=0.004, gl=0.5, sh=0.2)
                cv.over('#5aa8e8', rect(x + k * 0.07 + 0.005, 0.665, x + k * 0.07 + 0.055, 0.715) * 0.8)
            S(cv, rect(x - 0.02, 0.72, x + 0.22, 0.76), '#2a2a30', bv=0.004, sh=0.3)
            figure(cv, x + 0.10, 0.98, 0.34, d=1 if x < 0 else -1, pose='sit', coat='#2a3040', legs='#1a1a20', hat='hair')


@building('information', 'space', frame='steel')
def hz_volumetric_playhouse(cv):
    hull_m = sub(band(-1, 2), ell(0.5, 0.40, 0.56, 0.34) * band(-1, 0.54))
    cv.over(vgrad('#2a2e3a', '#14161e', 0.0, 1.0), hull_m)                                               # the curved hull window
    cv.shape(sub(ell(0.5, 0.40, 0.58, 0.36), ell(0.5, 0.40, 0.56, 0.34)) * band(-1, 0.55), '#6a707c', bevel=0.01, gloss=0.6, shadow=0, outline=0.5, ow=mw(0.01, 0.004))
    S(cv, ell(0.5, 0.82, 0.38, 0.10), vgrad('#2a2a34', '#0e0e14', 0.72, 0.92), bv=0.02, gl=0.4, sh=0.4)    # the round stage
    cv.add('#5affff', ring(0.5, 0.82, 0.36, 0.09, mw(0.012, 0.005)) * 0.8)
    cv.add('#7a5aff', blur(poly([(0.40, 0.82), (0.60, 0.82), (0.66, 0.20), (0.34, 0.20)]), 0.04) * 0.25)
    P = figure(cv, 0.50, 0.74, 0.48, d=1, pose='dance', coat='#5affff', legs='#5affff', skin='#aaffff', hat='bun', hatc='#5affff', sh=0)   # dancer of light
    m = blur(ell(0.5, 0.48, 0.14, 0.28), 0.03)
    cv.add('#7affff', m * 0.25)
    cv.over('#0a0a14', lines([((0.30, y), (0.70, y)) for y in np.arange(0.24, 0.76, 0.02)], mw(0.004, 0.0015)) * ell(0.5, 0.50, 0.18, 0.28) * 0.35)   # scan lines
    cv.glow(ell(0.5, 0.48, 0.10, 0.24), '#7a5aff', 0.06, 0.5)


if __name__ == '__main__':
    run('icons_r11_rv', ICONS, 'r11_rv', procs=4)
