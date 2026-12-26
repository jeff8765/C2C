"""Round 11 "Grandeur" - thread RZ "the Dome": buildings, World Wonders, capstone and unit (staging/RZ/art_RZ.tsv,
technology icons excluded; the Geodesic Mission is dropped by decision 26 and not painted).  Painter r11-art-b4.

    python icons_r11_rz.py [ids] [--procs 4]                              -> art/out/r11_rz/icon, big, sheets, lint
    $env:PAINT_MODE='splash'; python icons_r11_rz.py; Remove-Item Env:PAINT_MODE   -> the wonder / capstone splashes
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_threads_a import hat_m, HATC
from icons_r8_units_a import fig as _fig
import kit_people as KP

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)


# ===================================================================================== own helpers (thread RZ)
def ends():
    return (-0.05, 1.05) if ICON else (XMIN - 0.05, XMAX + 0.05)


MORE_POSES = {
    'point': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                  a1=[(0.16, 0.76), (0.32, 0.84)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
    'sit': dict(h=(0.02, 0.76), n=(0.0, 0.64), p=(-0.02, 0.32), l1=[(0.20, 0.32), (0.20, 0.0)], l2=[(0.17, 0.31), (0.15, 0.0)],
                a1=[(0.08, 0.46), (0.22, 0.46)], a2=[(0.06, 0.46), (0.18, 0.47)]),
    'kneel': dict(h=(0.04, 0.72), n=(0.02, 0.60), p=(-0.02, 0.30), l1=[(0.16, 0.30), (0.17, 0.0)], l2=[(-0.04, 0.02), (-0.22, 0.02)],
                  a1=[(0.10, 0.44), (0.22, 0.40)], a2=[(0.06, 0.44), (0.16, 0.40)]),
    'work': dict(h=(0.10, 0.80), n=(0.07, 0.70), p=(-0.02, 0.44), l1=[(0.10, 0.24), (0.14, 0.0)], l2=[(-0.04, 0.23), (-0.08, 0.0)],
                 a1=[(0.16, 0.54), (0.28, 0.46)], a2=[(0.12, 0.54), (0.24, 0.42)]),
    'look': dict(h=(0.06, 0.90), n=(0.03, 0.79), p=(0.0, 0.46), l1=[(0.06, 0.24), (0.10, 0.0)], l2=[(-0.03, 0.24), (-0.07, 0.0)],
                 a1=[(0.12, 0.70), (0.14, 0.86)], a2=[(0.10, 0.66), (0.12, 0.82)]),
}
HATM_KINDS = ('top', 'boater', 'bowler', 'wig', 'toque', 'basin', 'bonnet', 'long', 'bun', 'coif', 'veil', 'skull', 'futou')


def figure(cv, cx, base, s, d=1, pose='stand', coat='#7a3a2a', legs=None, robe=None, skin=None, hat='hair', hatc=None):
    """A person (copied from icons_r11_wm.figure): round-8 hats, extra poses, robe = long gown to the feet."""
    J = dict(MORE_POSES.get(pose) or POSES.get(pose)) if isinstance(pose, str) else dict(pose)
    P, T = pz(cx, base, s, d, **J)
    P['_pose'] = pose if isinstance(pose, str) else 'custom'
    P['_wang'] = 82
    skin = SKINS[1] if skin is None else skin
    hx, hy = P['h']
    hr = s * 0.077
    back, top = (hat_m(hx, hy, hr, hat, d) if hat in HATM_KINDS else (None, None))
    hc = HATC.get(hat, '#2a1e16') if hatc is None else hatc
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
              vgrad(lighten(robe, 0.08), darken(robe, 0.2), n_[1], hem), bv=s * 0.04, gl=0.2, sh=0.2, ol=0.5)

    def mid():
        if hat in HEADGEAR and hat not in ('none',):
            headgear(cv, hat, hx, hy, s, d, hatc)
        elif top is not None:
            KP.put_on(cv, hat, top, hc, hx, hy, hr, d, skin)
    _fig(cv, P, s, coat, legc=legs, skin=skin, feet='#2a2018', mid=mid, before=before)
    return P


def crowd(cv, x0, x1, y, s, coats, hats=('hair',), n=None):
    n = n or max(2, int((x1 - x0) / (s * 0.8)))
    return busts(cv, list(np.linspace(x0, x1, n)), y, s, coats, hats=hats)


def ea_roof(cv, cx, y, w, h, col='#4a4e54', ridge=0.6, tip=0.03, lift=0.5, under='#2a2220', ridgec=None):
    """An East Asian tiled roof in front view (copied from icons_r11_pc.ea_roof)."""
    L, R = cx - w / 2, cx + w / 2
    lt, rt = (L - tip, y - h * lift), (R + tip, y - h * lift)
    bot = bez(lt, (cx - w * 0.30, y + h * 0.12), (cx, y + h * 0.02), 10) + bez((cx, y + h * 0.02), (cx + w * 0.30, y + h * 0.12), rt, 10)[1:]
    top = bez(rt, (R - w * 0.05, y - h * 0.62), (cx + w * ridge / 2, y - h), 8)[1:] + bez((cx - w * ridge / 2, y - h), (L + w * 0.05, y - h * 0.62), lt, 8)[:-1]
    m = poly(bot + top)
    if under:
        D(cv, rect(L + w * 0.08, y - h * 0.1, R - w * 0.08, y + h * 0.30), under, depth=-1)
    S(cv, m, vgrad(lighten(col, 0.18), darken(col, 0.25), y - h, y), bv=0.01, gl=0.3, sh=0.35)
    cv.over(darken(col, 0.35), lines([((cx + t * w * 0.5, y + h * 0.1), (cx + t * w * max(ridge, 0.1) * 0.5, y - h)) for t in np.linspace(-0.92, 0.92, 13)],
                                     mw(0.006, 0.0025)) * m * 0.45)
    if ridge > 0.12:
        D(cv, line([(cx - w * ridge / 2, y - h), (cx + w * ridge / 2, y - h)], mw(0.016, 0.007)), ridgec or darken(col, 0.3))
    return m


def armillary(cv, cx, cy, s, col=BRASS, stand=WOOD):
    """The kit's armillary sphere, safe at small sizes (the kit's flattest ring fails below s ~0.3)."""
    r = s * 0.36
    S(cv, union(rect(cx - s * 0.025, cy + r * 0.9, cx + s * 0.025, cy + s * 0.42), ell(cx, cy + s * 0.46, s * 0.2, s * 0.045)), stand, bv=0.01)
    for a, (rx, ry) in ((0, (r, r)), (0, (r, r * 0.32)), (60, (r, r * 0.32)), (-60, (r, r * 0.32)), (90, (r, r * 0.12))):
        w = min(mw(0.022, 0.009), ry * 1.6)
        m = ring(cx, cy, rx, ry, w)
        S(cv, rot(m, a, cx, cy) if a else m, col, bv=min(0.008, w * 0.4), gl=0.7, sh=0.25)
    S(cv, ell(cx, cy, s * 0.05), '#3a7ac8', bv=0.02 * s / 0.4, gl=0.6, sh=0.2)
    S(cv, rot(rect(cx - mw(0.008, 0.003), cy - r * 1.15, cx + mw(0.008, 0.003), cy + r * 1.15), -23, cx, cy), darken(col, 0.3), bv=0.004)


def starfield(cv, y1, n=60, big=0.006):
    rng = cv.rng
    a0, a1 = ends()
    for _ in range(int(n * (a1 - a0))):
        x, y = a0 + (a1 - a0) * rng.random(), y1 * rng.random()
        r = big * (0.3 + rng.random() ** 3)
        cv.add('#ffffff', ell(x, y, r, soft=0.8) * (0.4 + 0.6 * rng.random()))


def candle(cv, x, base, h=0.08, w=0.016):
    S(cv, rect(x - w / 2, base - h, x + w / 2, base), '#f4ecd8', bv=0.003, gl=0.4, sh=0.2)
    S(cv, X.drop(x, base - h - 0.018, 0.016), '#ffd060', bv=0.004, gl=0.8, sh=0, ol=0.2)
    cv.glow(ell(x, base - h - 0.02, 0.01), '#ffc040', 0.06, 0.9)


def mirror_disc(cv, x, y, r, tilt=0.45, col='#e8eef4'):
    S(cv, ell(x, y, r, r * tilt), rgrad(x - r * 0.3, y - r * 0.2, r * 1.4, '#ffffff', '#8a98a8'), bv=r * 0.3, gl=0.9, sh=0.2, ol=0.5)
    cv.add('#ffffff', ell(x - r * 0.3, y - r * tilt * 0.3, r * 0.3, r * tilt * 0.25) * 0.5)


# ===================================================================================== Classical: Star Catalogues
@building('classical', 'country', tod='night', ground='#5a6a4a')
def hz_astronomers_terrace(cv):
    starfield(cv, 0.6, 50)
    stone = '#a8a49a'
    for i, (w, y) in enumerate(((0.86, 0.90), (0.72, 0.82), (0.60, 0.74))):          # the stepped square platform
        S(cv, rect(0.5 - w / 2, y - 0.08, 0.5 + w / 2, y), vgrad(lighten(stone, 0.1 - 0.04 * i), darken(stone, 0.2), y - 0.08, y), bv=0.008, gl=0.2, sh=0.35)
    cv.over(darken(stone, 0.3), lines([((0.5 + 0.05 * k, 0.90), (0.5 + 0.05 * k, 0.74)) for k in (-1, 0, 1)], mw(0.006, 0.0025)) * 0.5)
    S(cv, poly([(0.30, 0.66), (0.33, 0.12), (0.37, 0.12), (0.40, 0.66)]), hgrad('#d8a050', '#7a5020', 0.30, 0.40), bv=0.008, gl=0.6, sh=0.35)   # the bronze gnomon
    S(cv, rect(0.26, 0.62, 0.44, 0.67), '#8a6a3a', bv=0.004, sh=0.2)
    armillary(cv, 0.68, 0.48, 0.32, col='#c8963a', stand='#6a5a4a')                     # the ring instrument
    cv.add('#c8d8ff', blur(ell(0.35, 0.1, 0.04), 0.03) * 0.4)


def _lingtai_splash(cv):
    for x0, x1 in ((XMIN - 0.05, -0.02), (1.02, XMAX + 0.05)):                         # the walled precinct
        S(cv, rect(x0, 0.70, x1, 0.80), '#8a6a42', bv=0.006, sh=0.3)
        ea_roof(cv, (x0 + x1) / 2, 0.70, x1 - x0, 0.04, col='#3a3a40', ridge=0.9, under=None)
    for x, c in ((0.46, '#2a2a3a'), (0.52, '#6a2a24')):                               # officials on the terrace, one pointing to a star
        figure(cv, x, 0.37, 0.11, d=1 if x < 0.5 else -1, pose='point' if x < 0.5 else 'stand', coat=c, robe=c, hat='futou')
    figure(cv, -0.12, 0.92, 0.16, d=1, pose='kneel', coat='#4a3a2a', robe='#4a3a2a', hat='futou')
    slips(cv, -0.03, 0.86, 0.10)
    S(cv, ell(-0.20, 0.88, 0.012), '#ffd060', bv=0.003, gl=0.8, sh=0)
    cv.glow(ell(-0.20, 0.88, 0.01), '#ffc040', 0.08, 0.9)


@wonder('classical', 'night', flank=None, people='none', splash=_lingtai_splash, ground='#4a4030')
def hz_lingtai_of_luoyang(cv):
    starfield(cv, 0.55, 60)
    glowdot(cv, 0.80, 0.14, 0.012, '#fff4d0', 0.9)
    earth = '#b88a52'
    # the high square terrace of rammed earth, layered, stairs up its face
    S(cv, poly([(0.10, 0.90), (0.24, 0.36), (0.76, 0.36), (0.90, 0.90)]), vgrad(lighten(earth, 0.08), darken(earth, 0.3), 0.36, 0.9), bv=0.012, gl=0.1, sh=0.4)
    cv.over(darken(earth, 0.3), lines([((0.10 + (0.14 * (0.9 - y) / 0.54), y), (0.90 - (0.14 * (0.9 - y) / 0.54), y)) for y in np.arange(0.40, 0.90, 0.035)], mw(0.005, 0.002)) * 0.4)
    st = poly([(0.42, 0.90), (0.46, 0.36), (0.54, 0.36), (0.58, 0.90)])
    S(cv, st, '#8a6a42', bv=0.004, sh=0.1, ol=0.4)
    cv.over('#5a4428', lines([((0.42 + 0.04 * (0.9 - y) / 0.54, y), (0.58 - 0.04 * (0.9 - y) / 0.54, y)) for y in np.arange(0.38, 0.90, 0.03)], mw(0.005, 0.002)) * st * 0.6)
    # on top: a small pavilion of red lacquer and the bronze armillary sphere
    for x in (0.58, 0.72):
        S(cv, rect(x - 0.014, 0.23, x + 0.014, 0.36), '#c8281e', bv=0.004, gl=0.4, sh=0.2)
    ea_roof(cv, 0.65, 0.24, 0.26, 0.10, col='#4a4a52', ridge=0.4, under=None)
    armillary(cv, 0.38, 0.27, 0.20, col='#d8a048', stand='#5a4430')


# ===================================================================================== Medieval: Naked-Eye Observatories
@building('medieval', 'interior')
def hz_mural_quadrant(cv):
    stone = '#b8b0a0'
    cv.fill(vgrad(lighten(stone, 0.05), darken(stone, 0.25), 0.0, 1.0))
    cv.over(darken(stone, 0.35), lines([((-0.1, y), (1.1, y)) for y in np.arange(0.08, 1.0, 0.11)] +
                                       [((x + 0.08 * (int(y * 9) % 2), y), (x + 0.08 * (int(y * 9) % 2), y + 0.11)) for y in np.arange(0.08, 1.0, 0.11) for x in np.arange(-0.1, 1.1, 0.16)],
                                       mw(0.006, 0.0025)) * 0.35)
    px, py, R = 0.14, 0.12, 0.76
    q = sub(pie(px, py, R, 0, 90), pie(px, py, R - 0.08, 0, 90))
    S(cv, q, hgrad('#f0cc70', '#a87a2a', px, px + R), bv=0.012, gl=0.8, sh=0.45)            # the brass arc
    cv.over('#5a3a10', lines([((px + (R - 0.08) * math.cos(math.radians(a)), py + (R - 0.08) * math.sin(math.radians(a))),
                                (px + (R - 0.035 - 0.02 * (a % 10 == 0)) * math.cos(math.radians(a)), py + (R - 0.035 - 0.02 * (a % 10 == 0)) * math.sin(math.radians(a))))
                               for a in range(2, 90, 5)], mw(0.006, 0.0025)) * 0.8)
    for a in (0, 90):
        S(cv, line([(px, py), (px + R * math.cos(math.radians(a)), py + R * math.sin(math.radians(a)))], mw(0.03, 0.012)), '#c89a48', bv=0.008, gl=0.7, sh=0.35)
    a = math.radians(38)
    S(cv, line([(px, py), (px + (R + 0.02) * math.cos(a), py + (R + 0.02) * math.sin(a))], mw(0.022, 0.009)), '#7a5a2a', bv=0.006, gl=0.6, sh=0.4)   # the sighting arm
    for t in (0.35, 0.92):
        S(cv, rect(px + R * t * math.cos(a) - 0.02, py + R * t * math.sin(a) - 0.03, px + R * t * math.cos(a) + 0.02, py + R * t * math.sin(a) + 0.03), '#5a4020', bv=0.004, sh=0.2)
    S(cv, ell(px, py, 0.04), '#e8c060', bv=0.01, gl=0.8, sh=0.3)


def _maragheh_splash(cv):
    for i, x in enumerate((0.58, 0.68, 0.80)):
        figure(cv, x, 0.94, 0.20, d=-1 if i else 1, pose='point' if i == 1 else 'stand', coat=('#3a5a7a', '#e8dcc0', '#6a3a4a')[i],
               robe=('#3a5a7a', '#e8dcc0', '#6a3a4a')[i], hat='turban', hatc='#f2ece0')
    S(cv, rect(0.60, 0.78, 0.66, 0.82), '#f2e8cf', bv=0.003, sh=0.2)
    armillary(cv, 1.14, 0.70, 0.26, col='#c8963a', stand='#6a5040')
    house(cv, -0.16, 0.98, 0.14, 0.10, wall='#c8a878', roof='flat', windows='rows', door=False)
    house(cv, -0.04, 0.99, 0.10, 0.08, wall='#b89868', roof='dome', roofc='#4aa0a8', windows='none', door=False)


@wonder('medieval', 'mountain', flank=None, tod='dusk', people='none', splash=_maragheh_splash, ground='#8a7050')
def hz_maragheh_observatory(cv):
    starfield(cv, 0.4, 30)
    sand = '#d8b070'
    a0, a1 = ends()
    hill = poly([(a0, 0.98), (a0, 0.84), (0.10, 0.74), (0.30, 0.66), (0.70, 0.64), (0.92, 0.72), (a1, 0.80), (a1, 1.05), (a0, 1.05)])
    S(cv, hill, vgrad('#9a7a52', '#5a4430', 0.64, 1.0), bv=0.012, gl=0.1, sh=0.3)
    # the long curved stone quadrant wall (the great meridian arc)
    q = sub(pie(0.30, 0.66, 0.34, 270, 360), pie(0.30, 0.66, 0.29, 270, 360))
    S(cv, q, vgrad(lighten(sand, 0.1), darken(sand, 0.2), 0.32, 0.66), bv=0.01, gl=0.2, sh=0.4)
    cv.over(darken(sand, 0.4), lines([((0.30 + 0.29 * math.cos(math.radians(a)), 0.66 + 0.29 * math.sin(math.radians(a))),
                                       (0.30 + 0.34 * math.cos(math.radians(a)), 0.66 + 0.34 * math.sin(math.radians(a)))) for a in range(274, 360, 9)], mw(0.006, 0.0025)) * q * 0.6)
    S(cv, rect(0.28, 0.30, 0.32, 0.66), darken(sand, 0.1), bv=0.006, sh=0.3)
    # the round tower with its turquoise-tiled dome
    S(cv, rect(0.56, 0.30, 0.84, 0.68), hgrad(lighten(sand, 0.15), darken(sand, 0.3), 0.56, 0.84), bv=0.01, gl=0.2, sh=0.4)
    cv.over(darken(sand, 0.3), lines([((0.56, y), (0.84, y)) for y in np.arange(0.34, 0.68, 0.04)], mw(0.005, 0.002)) * 0.35)
    D(cv, union(rect(0.68, 0.50, 0.72, 0.68), ell(0.70, 0.50, 0.02)), '#3a2a1c', depth=-1)
    D(cv, rect(0.56, 0.36, 0.84, 0.39), '#3aa8b0')
    S(cv, ell(0.70, 0.30, 0.15, 0.13) * band(-9, 0.305), rgrad(0.64, 0.22, 0.2, '#8ae0e0', '#1a6a78'), bv=0.03, gl=0.7, sh=0.3)
    S(cv, line([(0.70, 0.17), (0.70, 0.13)], mw(0.012, 0.005)), GOLD, bv=0.003, gl=0.7, sh=0)


# ===================================================================================== Renaissance: Celestial Mechanics
def orrery(cv, cx, cy, s):
    S(cv, union(ell(cx, cy + s * 0.42, s * 0.42, s * 0.10), rect(cx - s * 0.42, cy + s * 0.36, cx + s * 0.42, cy + s * 0.42)), vgrad('#8a5a32', '#4a2e18', cy + s * 0.3, cy + s * 0.52), bv=0.012, gl=0.4, sh=0.45)
    S(cv, ell(cx, cy + s * 0.36, s * 0.42, s * 0.10), '#9a6a3a', bv=0.008, gl=0.5, sh=0)
    S(cv, rect(cx - s * 0.02, cy, cx + s * 0.02, cy + s * 0.36), '#c8a048', bv=0.004, gl=0.7, sh=0.2)
    for i, (r, a, pr, col) in enumerate(((0.18, 200, 0.035, '#c8b8a0'), (0.27, 330, 0.045, '#e8c890'), (0.36, 40, 0.05, '#4a8ad8'), (0.46, 150, 0.04, '#d86a3a'))):
        cv.over('#b8902a', ring(cx, cy, s * r, s * r * 0.30, mw(0.006, 0.0025)) * 0.7)
        px, py = cx + s * r * math.cos(math.radians(a)), cy + s * r * 0.30 * math.sin(math.radians(a))
        S(cv, line([(cx, cy), (px, py - s * 0.08)], mw(0.008, 0.003)), '#c8a048', bv=0.002, gl=0.6, sh=0.1)
        S(cv, line([(px, py - s * 0.08), (px, py - s * 0.02)], mw(0.008, 0.003)), '#c8a048', bv=0.002, gl=0.6, sh=0.1)
        S(cv, ell(px, py - s * 0.08 - s * pr, s * pr), rgrad(px - s * pr * 0.4, py - s * 0.1, s * pr * 2, lighten(col, 0.4), darken(col, 0.3)), bv=s * pr * 0.5, gl=0.8, sh=0.35)
    S(cv, ell(cx, cy - s * 0.04, s * 0.09), rgrad(cx - s * 0.03, cy - s * 0.07, s * 0.14, '#fff4b0', '#c88a1a'), bv=s * 0.04, gl=0.9, sh=0.35)
    cv.glow(ell(cx, cy - s * 0.04, s * 0.07), '#ffd860', 0.03, 0.5)


@building('renaissance', 'workshop')
def hz_orrery_workshop(cv):
    S(cv, rect(-0.05, 0.80, 1.05, 0.86), '#6a4a2a', bv=0.008, gl=0.3, sh=0.4)           # the bench
    for x in (0.10, 0.18):                                                                  # tools on the wall
        thin(cv, line([(x, 0.18), (x, 0.40)], mw(0.014, 0.005)), '#8a8a90', sh=0.2)
    S(cv, ring(0.86, 0.26, 0.06, 0.06, mw(0.016, 0.006)), '#b8902a', bv=0.004, gl=0.6, sh=0.2)
    orrery(cv, 0.52, 0.46, 0.80)


def _principia_scene(cv):
    """Splash: a panelled Cambridge study in 1686, a window and a candle, the man in a long wig over his diagrams."""
    cv.fill(vgrad('#5a3c22', '#2e1e10', 0.0, 0.70))
    for x in np.arange(XMIN, XMAX, 0.14):
        S(cv, rect(x + 0.01, 0.10, x + 0.13, 0.36), '#4e3420', bv=0.006, gl=0.15, sh=0.1, ol=0.3)
        S(cv, rect(x + 0.01, 0.40, x + 0.13, 0.66), '#4e3420', bv=0.006, gl=0.15, sh=0.1, ol=0.3)
    win = rect(-0.22, 0.08, 0.02, 0.56)
    cv.over(vgrad('#e8f0f4', '#a8c0d0', 0.08, 0.56), win)
    cv.over('#3a2414', lines([((-0.10, 0.08), (-0.10, 0.56)), ((-0.22, 0.32), (0.02, 0.32))], 0.008) * 1.0)
    cv.add('#fff6d8', blur(poly([(-0.22, 0.08), (0.02, 0.08), (0.60, 0.80), (0.10, 0.90)]), 0.06) * 0.18)
    cv.over(vgrad('#6a4a2c', '#3a2414', 0.66, 1.0), band(0.66, 1.02))
    S(cv, rect(0.04, 0.70, 1.10, 0.76), '#6a4424', bv=0.008, gl=0.3, sh=0.4)               # the table, papers, diagrams of orbits
    for i, (x, a) in enumerate(((0.16, -6), (0.34, 4), (0.56, -3), (0.84, 7))):
        S(cv, rot(rect(x - 0.07, 0.69, x + 0.07, 0.725), a, x, 0.71), '#f2e8cf', bv=0.003, sh=0.2, ol=0.3)
        cv.over('#3a2a1a', rot(ring(x, 0.707, 0.045, 0.012, 0.003), a, x, 0.71) * 0.7)
    for i in range(3):                                                                     # a stack of papers, the big printed book propped on it
        S(cv, rect(0.88 - 0.004 * i, 0.68 - 0.012 * i, 1.08 - 0.004 * i, 0.70 - 0.012 * i), '#efe4c8', bv=0.002, sh=0.2, ol=0.3)
    pg = rot(rect(0.92, 0.46, 1.06, 0.66), -8, 0.99, 0.66)
    S(cv, rot(rect(0.915, 0.455, 1.07, 0.665), -8, 0.99, 0.66), '#5a2e18', bv=0.006, gl=0.3, sh=0.35)
    S(cv, pg, '#f6eed8', bv=0.004, gl=0.2, sh=0)
    cv.over('#3a2a1a', rot(union(ring(0.99, 0.56, 0.05, 0.075, 0.003), ring(0.99, 0.56, 0.042, 0.067, 0.002)), -8, 0.99, 0.66) * 0.5)   # a printer's border only
    S(cv, rot(union(rect(0.62, 0.62, 0.86, 0.645), rect(0.60, 0.615, 0.64, 0.65)), 18, 0.74, 0.63), '#c8963a', bv=0.006, gl=0.8, sh=0.3)   # brass telescope
    S(cv, poly([(0.40, 0.69), (0.46, 0.69), (0.43, 0.63)]), '#d8f0f8', bv=0.004, gl=0.9, sh=0.3)  # prism
    cv.add('#ff6a4a', line([(0.46, 0.665), (0.54, 0.68)], 0.004) * 0.5)
    cv.add('#6a8aff', line([(0.46, 0.67), (0.54, 0.695)], 0.004) * 0.5)
    candle(cv, 0.26, 0.70, 0.08, 0.018)
    figure(cv, 0.70, 0.98, 0.56, d=-1, pose='work', coat='#1e1a1e', robe='#1e1a1e', hat='wig', hatc='#e8e2d4')
    cv.add('#ffd890', blur(ell(0.26, 0.60, 0.25, 0.2), 0.08) * 0.25)


@wonder('renaissance', 'interior', people='none')
def hz_principia(cv):
    if not ICON:
        _principia_scene(cv)
        return
    cv.fill(rgrad(0.5, 0.42, 0.75, '#6a4a2c', '#2a1a0e'))
    S(cv, poly([(0.04, 0.40), (0.50, 0.30), (0.96, 0.40), (0.96, 0.86), (0.50, 0.78), (0.04, 0.86)]), '#5a2e18', bv=0.02, gl=0.4, sh=0.5)   # the leather boards
    for k in (-1, 1):                                                                          # the open pages, thick
        pg = poly([(0.5, 0.30), (0.5 + k * 0.42, 0.38), (0.5 + k * 0.42, 0.80), (0.5, 0.74)])
        S(cv, pg, vgrad('#f8f0dc', '#d8c8a4', 0.3, 0.8), bv=0.012, gl=0.2, sh=0.2)
        cv.over('#a89878', lines([((0.5 + k * 0.42, y + 0.006), (0.5 + k * 0.40, y + 0.012)) for y in (0.80, 0.81)], mw(0.006, 0.0025)) * 0.8)
    cv.over('#7a6a50', lines([((0.56, 0.36 + 0.032 * i + 0.002 * i), (0.86, 0.40 + 0.032 * i)) for i in range(12)], mw(0.006, 0.0025)) * 0.35)   # ruled lines only
    # the diagram on the left page: an ellipse, the Sun at one focus, a planet on its orbit
    ex, ey = 0.28, 0.555
    S(cv, ring(ex, ey, 0.16, 0.09, mw(0.014, 0.005)), '#2a2018', bv=0.002, gl=0.1, sh=0, ol=0.2)
    S(cv, ell(ex - 0.10, ey, 0.03), rgrad(ex - 0.11, ey - 0.01, 0.05, '#fff2a0', '#d89020'), bv=0.008, gl=0.8, sh=0.1)
    cv.over('#2a2018', union(line([(ex - 0.10, ey), (ex + 0.12, ey - 0.06)], mw(0.008, 0.003)), line([(ex - 0.10, ey), (ex + 0.15, ey + 0.03)], mw(0.008, 0.003))) * 0.6)
    S(cv, ell(ex + 0.12, ey - 0.063, 0.014), '#2a2018', bv=0.003, sh=0)
    S(cv, poly([(0.48, 0.30), (0.52, 0.30), (0.53, 0.86), (0.47, 0.86)]), '#3a1a0c', bv=0.006, gl=0.3, sh=0.2)   # the ribbon marker
    D(cv, poly([(0.47, 0.86), (0.53, 0.86), (0.50, 0.82)]), '#2a1a10')


# ===================================================================================== Industrial: Astrophotography
@building('industrial', 'interior')
def hz_plate_measuring_bureau(cv):
    S(cv, rect(-0.05, 0.70, 1.05, 0.78), '#6a4428', bv=0.008, gl=0.3, sh=0.4)              # the desk
    S(cv, rect(0.20, 0.62, 0.62, 0.70), '#3a3a40', bv=0.006, gl=0.4, sh=0.3)               # the lit measuring stage
    cv.over('#fff8d8', rect(0.24, 0.63, 0.58, 0.66))
    cv.glow(rect(0.24, 0.63, 0.58, 0.66), '#fff2c0', 0.04, 0.6)
    S(cv, poly([(0.22, 0.56), (0.60, 0.56), (0.62, 0.63), (0.20, 0.63)]), '#cfe4ec', bv=0.004, gl=0.9, sh=0.2, ol=0.4)   # the glass plate
    cv.over('#2a3040', ells([(0.26 + 0.31 * ((i * 37) % 11) / 11, 0.575 + 0.045 * ((i * 17) % 7) / 7, 0.004, 0.003) for i in range(22)]) * 0.8)
    S(cv, union(rect(0.62, 0.30, 0.67, 0.62), rect(0.50, 0.29, 0.67, 0.34)), '#2a2a30', bv=0.008, gl=0.5, sh=0.35)   # the measuring engine's pillar and arm
    S(cv, union(rect(0.44, 0.20, 0.52, 0.48), rect(0.455, 0.48, 0.505, 0.54)), hgrad('#f8d880', '#8a6a2a', 0.44, 0.52), bv=0.01, gl=0.8, sh=0.35)   # the brass microscope
    S(cv, rect(0.43, 0.13, 0.53, 0.20), '#2a2a2e', bv=0.006, gl=0.6, sh=0.3)
    S(cv, ell(0.70, 0.46, 0.035), '#c8a048', bv=0.008, gl=0.8, sh=0.3)                   # the screw wheel
    for k, x in ((0, 0.72), (1, 0.86)):                                                     # the ledger, ruled
        S(cv, poly([(x, 0.60), (x + 0.13, 0.60 - 0.01 * k), (x + 0.13, 0.70), (x, 0.70)]), '#f2e8cf', bv=0.004, sh=0.25)
        cv.over('#7a6a50', lines([((x + 0.015, 0.62 + 0.016 * i), (x + 0.115, 0.62 + 0.016 * i)) for i in range(5)], mw(0.005, 0.002)) * 0.6)
    S(cv, rect(0.71, 0.695, 1.0, 0.71), '#2a4a3a', bv=0.003, sh=0.2)


def _yerkes_splash(cv):
    cv.over(vgrad('#1a2a4a', '#0a1426', 0.82, 1.0), band(0.86, 1.02))                    # the dark lake below the lawn
    cv.add('#c8d8ff', blur(band(0.88, 0.89), 0.01) * 0.2)
    cv.add('#d8e0ff', blur(poly([(-0.20, -0.05), (0.10, -0.05), (0.70, 0.40), (0.50, 0.40)]), 0.06) * 0.12)   # the Milky Way


@wonder('industrial', 'country', flank='trees', tod='night', people='none', splash=_yerkes_splash, ground='#2a4030')
def hz_yerkes_observatory(cv):
    starfield(cv, 0.55, 60)
    cream, copper = '#e2d6b4', '#5a8a78'
    S(cv, rect(0.02, 0.56, 0.98, 0.82), vgrad(lighten(cream, 0.0), darken(cream, 0.35), 0.56, 0.82), bv=0.008, gl=0.15, sh=0.35)   # the long Romanesque range
    D(cv, union(*[union(rect(x - 0.014, 0.64, x + 0.014, 0.76), ell(x, 0.64, 0.014)) for x in np.arange(0.08, 0.60, 0.06)]), '#2a2a34', depth=-1)
    cv.over('#ffd88a', union(rect(0.186, 0.66, 0.214, 0.76), ell(0.20, 0.66, 0.012)) * 0.95)
    cv.glow(rect(0.186, 0.66, 0.214, 0.76), '#ffc860', 0.03, 0.6)
    for x, r in ((0.14, 0.07), (0.40, 0.07)):                                               # two smaller domes on towers
        S(cv, rect(x - r, 0.46, x + r, 0.56), darken(cream, 0.1), bv=0.006, sh=0.3)
        S(cv, ell(x, 0.46, r, r * 0.9) * band(-9, 0.465), rgrad(x - r * 0.3, 0.42, r * 1.4, lighten(copper, 0.3), darken(copper, 0.35)), bv=r * 0.3, gl=0.5, sh=0.3)
    # the great dome on its drum, the slit open, the refractor's tube pointing out
    S(cv, rect(0.58, 0.36, 0.96, 0.58), darken(cream, 0.06), bv=0.008, sh=0.35)
    dm = ell(0.77, 0.36, 0.20, 0.19) * band(-9, 0.365)
    S(cv, dm, rgrad(0.70, 0.26, 0.28, lighten(copper, 0.3), darken(copper, 0.4)), bv=0.03, gl=0.5, sh=0.35)
    slit = poly([(0.73, 0.36), (0.75, 0.17), (0.80, 0.17), (0.82, 0.36)]) * dm
    D(cv, slit, '#0a0e1a', depth=-1)
    S(cv, rot(rect(0.74, 0.22, 0.82, 0.27), -62, 0.77, 0.30), '#3a3e46', bv=0.006, gl=0.5, sh=0.2)
    cv.glow(slit, '#ffd88a', 0.01, 0.2)


def _medal(cv, cx, cy, r):
    for k in (-1, 1):                                                                       # the dark red ribbon
        S(cv, poly([(cx + k * 0.02, cy - r * 0.6), (cx + k * 0.20, 0.0), (cx + k * 0.36, 0.0), (cx + k * 0.12, cy - r * 0.6)]), vgrad('#b02030', '#5a0a14', 0.0, cy), bv=0.008, gl=0.3, sh=0.4)
    S(cv, ell(cx, cy, r), rgrad(cx - r * 0.3, cy - r * 0.35, r * 1.5, '#fff0a0', '#9a6a10'), bv=r * 0.18, gl=0.9, sh=0.5)
    S(cv, ring(cx, cy, r * 0.84, r * 0.84, mw(0.012, 0.005)), '#b8861a', bv=0.003, gl=0.6, sh=0, ol=0.3)
    # the relief: a telescope on its stand under stars
    S(cv, rot(union(rect(cx - r * 0.48, cy - r * 0.10, cx + r * 0.42, cy + r * 0.04), rect(cx + r * 0.36, cy - r * 0.14, cx + r * 0.50, cy + r * 0.08)), 28, cx, cy),
      '#e8c050', bv=0.008, gl=0.8, sh=0.3, ol=0.5)
    S(cv, union(line([(cx, cy + r * 0.02), (cx - r * 0.26, cy + r * 0.62)], mw(0.016, 0.006)), line([(cx, cy + r * 0.02), (cx + r * 0.26, cy + r * 0.62)], mw(0.016, 0.006))),
      '#d8b040', bv=0.003, gl=0.7, sh=0.2, ol=0.5)
    for (x, y, s_) in ((-0.42, -0.50, 0.12), (0.10, -0.62, 0.10), (0.46, -0.30, 0.09), (-0.58, 0.04, 0.08)):
        S(cv, star(cx + x * r, cy + y * r, s_ * r, 5, 0.45), '#fff4c0', bv=0.004, gl=0.8, sh=0.2, ol=0.5)


@wonder('industrial', 'interior', national=True, people='none')
def hz_capstone_dome(cv):
    if ICON:
        cv.fill(rgrad(0.5, 0.45, 0.75, '#2a2a30', '#0a0a0c'))
        _medal(cv, 0.5, 0.56, 0.30)
        return
    # splash: the founding meeting in a London tavern room, 1820 - candles, star charts, a small brass telescope
    cv.fill(vgrad('#5a3a22', '#2a1a0e', 0.0, 0.72))
    for x0 in (XMIN, 0.86):
        S(cv, rect(x0, 0.0, x0 + 0.38, 0.70), vgrad('#a82a2a', '#5a1010', 0.0, 0.7), bv=0.01, gl=0.2, sh=0.2)        # red curtains
        cv.over('#4a0a0a', lines([((x, 0.0), (x, 0.70)) for x in np.arange(x0 + 0.03, x0 + 0.38, 0.06)], 0.006) * 0.5)
    S(cv, rect(0.20, 0.12, 0.80, 0.50), '#2a1a0e', bv=0.006, sh=0.3)                      # a star chart on the wall
    S(cv, rect(0.22, 0.14, 0.78, 0.48), '#1a2440', bv=0.004, sh=0)
    for i in range(40):
        x, y = 0.24 + 0.52 * ((i * 37) % 41) / 41, 0.16 + 0.30 * ((i * 23) % 29) / 29
        cv.add('#fff4d0', ell(x, y, 0.004 + 0.003 * (i % 3)))
    cv.over('#c8b070', ring(0.5, 0.31, 0.24, 0.15, 0.003) * 0.5)
    cv.over(vgrad('#5a3a22', '#2a1a0e', 0.70, 1.0), band(0.70, 1.02))
    S(cv, rect(XMIN + 0.2, 0.74, XMAX - 0.2, 0.80), '#4a2c16', bv=0.008, gl=0.3, sh=0.4)
    for i, x in enumerate(np.arange(XMIN + 0.3, XMAX - 0.3, 0.16)):
        S(cv, poly([(x, 0.745), (x + 0.11, 0.74), (x + 0.12, 0.77), (x - 0.01, 0.775)]), ('#e8dcb8', '#1e2a4a', '#e0d0a8')[i % 3], bv=0.003, sh=0.1, ol=0.3)
    for x in (0.05, 0.40, 0.95):
        candle(cv, x, 0.74, 0.08, 0.016)
    S(cv, rot(union(rect(0.56, 0.70, 0.76, 0.72), rect(0.55, 0.695, 0.59, 0.725)), 12, 0.66, 0.71), '#c8963a', bv=0.006, gl=0.8, sh=0.3)
    crowd(cv, XMIN + 0.3, 0.30, 0.86, 0.11, ['#1e1e24', '#2a2a30', '#3a2a24', '#1a2a3a'], hats=('hair', 'hair', 'wig'))
    crowd(cv, 0.72, XMAX - 0.3, 0.86, 0.11, ['#1e1e24', '#3a3434', '#2a2a30'], hats=('hair', 'wig', 'hair'))
    P = figure(cv, 0.50, 0.97, 0.38, d=1, pose='hold', coat='#1e1e24', legs='#c8c0a8', hat='hair', hatc='#8a7a6a')
    hx, hy = P['a1'][1]
    S(cv, rect(hx - 0.005, hy - 0.05, hx + 0.05, hy + 0.01), '#f4ecd8', bv=0.003, sh=0.2)
    cv.add('#ffc860', blur(ell(0.5, 0.74, 0.8, 0.25), 0.1) * 0.15)


# ===================================================================================== Atomic: Heliophysics, Space Telescopes
@building('atomic', 'mountain', tod='noon')
def hz_solar_tower_telescope(cv):
    x, top, base = 0.46, 0.18, 0.92
    segs = [[(x - 0.10, base), (x - 0.035, top)], [(x + 0.10, base), (x + 0.035, top)]]
    ys = np.linspace(base, top, 9)
    for i in range(8):
        wa, wb = 0.10 - 0.065 * i / 8, 0.10 - 0.065 * (i + 1) / 8
        segs += [[(x - wa, ys[i]), (x + wb, ys[i + 1])], [(x + wa, ys[i]), (x - wb, ys[i + 1])], [(x - wb, ys[i + 1]), (x + wb, ys[i + 1])]]
    thin(cv, lines(segs, mw(0.014, 0.005)), '#5a626e', sh=0.2, ol=0.4)                     # the open steel lattice tower
    cv.add('#fff0a0', rect(x - 0.012, top, x + 0.012, base) * 0.85)                        # the shaft of sunlight
    cv.glow(rect(x - 0.01, top, x + 0.01, base), '#ffe060', 0.03, 0.8)
    S(cv, union(rect(x - 0.06, top - 0.03, x + 0.06, top + 0.01), ell(x, top - 0.03, 0.06, 0.05) * band(-9, top - 0.028)), '#f4f4f2', bv=0.012, gl=0.6, sh=0.3)
    S(cv, rect(x + 0.03, top - 0.08, x + 0.05, top - 0.04), '#c8ccd2', bv=0.003, gl=0.7, sh=0.1)   # the coelostat mirror
    S(cv, rect(0.20, 0.84, 0.74, 0.92), '#e8e4dc', bv=0.006, sh=0.3)                       # the low laboratory at the foot
    D(cv, rect(0.24, 0.86, 0.38, 0.89), '#3a4a5a')
    S(cv, ell(0.86, 0.12, 0.06), '#fff6c0', bv=0.01, gl=0.9, sh=0, ol=0.2)
    cv.glow(ell(0.86, 0.12, 0.05), '#ffe070', 0.08, 0.9)


@building('atomic', 'interior')
def hz_space_telescope_operations_centre(cv):
    cv.fill(vgrad('#1a2440', '#080c18', 0.0, 1.0))
    a = np.linspace(-0.95, 0.95, 6)
    for i, t in enumerate(a[:-1]):                                                          # the curved wall of screens
        x0, x1 = 0.5 + t * 0.52, 0.5 + a[i + 1] * 0.52
        y0 = 0.14 + 0.08 * abs(t + (a[1] - a[0]) / 2) ** 2
        m = rect(x0 + 0.008, y0, x1 - 0.008, y0 + 0.40)
        S(cv, m, vgrad('#2a4a88', '#14284a', y0, y0 + 0.4), bv=0.004, gl=0.4, sh=0.2, ol=0.6)
        cv.glow(m, '#3a7ac8', 0.03, 0.25)
        cv.over('#3ac8e8', lines([((x0 + 0.02, y0 + 0.30 + 0.025 * k), (x1 - 0.03 - 0.02 * k, y0 + 0.30 + 0.025 * k)) for k in range(3)], mw(0.006, 0.0025)) * 0.5)
    gx, gy = 0.5, 0.30                                                                      # the spiral galaxy on the middle screens
    for arm in (0, math.pi):
        pts = [(gx + 0.016 * t * math.cos(t * 0.9 + arm), gy + 0.008 * t * math.sin(t * 0.9 + arm)) for t in np.linspace(0.5, 11, 40)]
        cv.add('#c8b0ff', blur(line(pts, 0.03), 0.012) * 0.9)
    cv.add('#fff0d8', blur(ell(gx, gy, 0.06, 0.03), 0.01) * 1.0)
    cv.glow(ell(gx, gy, 0.12, 0.05), '#7a6aff', 0.05, 0.4)
    S(cv, poly([(-0.05, 0.70), (1.05, 0.70), (1.05, 0.78), (-0.05, 0.78)]), '#2a3040', bv=0.006, gl=0.3, sh=0.4)    # the desk
    cv.over('#3ac8e8', rect(-0.05, 0.70, 1.05, 0.705) * 0.6)
    busts(cv, [0.62], 0.80, 0.22, ['#2a3a5a'], hats=('hair',))
    cv.add('#7ac8ff', blur(ell(0.62, 0.62, 0.1, 0.06), 0.03) * 0.3)


# ===================================================================================== Information: Multi-Messenger Astronomy
@building('information', 'steppe', tod='day', ground='#c8b070')
def hz_cosmic_ray_observatory(cv):
    for k in range(9):                                                                      # the faint particle shower
        x = 0.30 + 0.06 * (k - 4)
        cv.add('#d0e8ff', line([(0.30 + 0.01 * (k - 4), 0.02), (x * 1.6 - 0.18, 0.66)], mw(0.008, 0.003)) * 0.35)
    glowdot(cv, 0.30, 0.04, 0.012, '#e8f4ff', 0.6)
    grass(cv, 0.70, 0.98, '#a89850', n=60, h=0.05)
    S(cv, union(rect(0.20, 0.58, 0.78, 0.82), ell(0.49, 0.82, 0.29, 0.05), ell(0.49, 0.58, 0.29, 0.06)), hgrad('#fbf6e8', '#c8c0a8', 0.2, 0.78), bv=0.03, gl=0.5, sh=0.45)   # the water tank
    S(cv, ell(0.49, 0.58, 0.29, 0.06), '#f2ecdc', bv=0.01, gl=0.4, sh=0)
    for x in (0.34, 0.49, 0.64):
        S(cv, ell(x, 0.58, 0.03, 0.012), '#d8d0bc', bv=0.004, sh=0)
    S(cv, rot(rect(0.56, 0.42, 0.80, 0.50), -15, 0.68, 0.46), '#24407a', bv=0.006, gl=0.8, sh=0.35)   # the solar panel
    cv.over('#8aa0c8', rot(lines([((0.56 + 0.06 * i, 0.42), (0.56 + 0.06 * i, 0.50)) for i in range(1, 4)], mw(0.005, 0.002)), -15, 0.68, 0.46) * 0.8)
    thin(cv, line([(0.66, 0.53), (0.66, 0.58)], mw(0.012, 0.005)), '#8a8e96')
    thin(cv, line([(0.30, 0.56), (0.30, 0.30)], mw(0.01, 0.004)), '#8a8e96')                 # the antenna mast
    S(cv, rect(0.28, 0.28, 0.32, 0.36), '#e8e8e4', bv=0.004, gl=0.5, sh=0.2)


# ===================================================================================== Stellar: Hypertelescopes (orbit)
@building('stellar', 'space', stars=90, neb='#2a3a7a')
def hz_formation_flying_mirror_array(cv):
    fx, fy = 0.50, 0.16                                                                     # the tiny focal craft
    mirrors = []
    for row, (y, n, w, r) in enumerate(((0.74, 6, 0.38, 0.060), (0.61, 5, 0.33, 0.052), (0.50, 4, 0.27, 0.044), (0.42, 3, 0.20, 0.036))):
        for i in range(n):
            t = -1 + 2 * i / (n - 1)
            mirrors.append((0.5 + t * w, y + 0.05 * (1 - t * t) * (row + 1) * 0.5, r))
    for (x, y, r) in mirrors:
        cv.add('#e8f4ff', line([(x, y), (fx, fy)], mw(0.005, 0.0018)) * 0.35)
    for (x, y, r) in sorted(mirrors, key=lambda m: m[1]):
        mirror_disc(cv, x, y, r)
    S(cv, rect(fx - 0.03, fy - 0.02, fx + 0.03, fy + 0.02), '#d8b048', bv=0.006, gl=0.8, sh=0.2)
    for k in (-1, 1):
        solar_wing(cv, fx + k * 0.07, fy, 0.07, 0.025)
    cv.glow(ell(fx, fy + 0.02, 0.012), '#ffffff', 0.03, 0.8)


@building('stellar', 'space', stars=50)
def hz_stellar_imager(cv):
    cx, cy, R = 0.5, 0.48, 0.30
    S(cv, ell(cx, cy, R), rgrad(cx - 0.08, cy - 0.08, R * 1.4, '#ffd070', '#c84a10'), bv=0.03, gl=0.3, sh=0, ol=0.2)   # the star
    cv.glow(ell(cx, cy, R), '#ff8a30', 0.06, 0.6)
    n = noise(cv.rng, 18, 3)
    cv.add('#fff0a0', ell(cx, cy, R * 0.98) * np.clip((n - 0.55) * 2, 0, 1) * 0.4)
    for (x, y, r) in ((-0.10, -0.06, 0.035), (-0.05, -0.04, 0.02), (0.09, 0.08, 0.03), (0.13, 0.05, 0.018), (-0.02, 0.15, 0.022)):
        S(cv, ell(cx + x, cy + y, r, r * 0.8), '#3a1406', bv=0.006, gl=0.1, sh=0, ol=0.3)
    for (x0, x1, h) in ((-0.13, -0.02, 0.06), (0.07, 0.16, 0.05)):                         # bright magnetic loops at the edge
        cv.add('#fff4c0', arc(cx + (x0 + x1) / 2, cy - R * 0.92, (x1 - x0) / 2, h, 180, 360, mw(0.012, 0.005)) * 0.9)
    cv.add('#ffe0a0', arc(cx + R * 0.95, cy - 0.02, 0.05, 0.04, 270, 450, mw(0.012, 0.005)) * 0.9)
    for a in np.linspace(0, 2 * math.pi, 13)[:-1]:                                          # the ring of small mirrors in front
        mirror_disc(cv, 0.5 + 0.40 * math.cos(a), 0.48 + 0.40 * math.sin(a), 0.04, tilt=0.9)


# ===================================================================================== unit
@unit('mountain', 'industrial', tod='day')
def hz_eclipse_expedition(cv):
    cv.mul(band(-1, 2), 0.62)                                                               # the light of totality
    cv.add('#1a2a4a', band(-1, 0.7) * 0.3)
    cv.glow(ell(0.76, 0.18, 0.08), '#f4f8ff', 0.10, 1.0)                                   # the corona round the black disc
    for a in range(0, 360, 30):
        cv.add('#e8f0ff', blur(line([(0.76 + 0.08 * math.cos(math.radians(a)), 0.18 + 0.08 * math.sin(math.radians(a))),
                                     (0.76 + (0.15 + 0.04 * (a % 60 == 0)) * math.cos(math.radians(a)), 0.18 + (0.15 + 0.04 * (a % 60 == 0)) * math.sin(math.radians(a)))], 0.012), 0.012) * 0.6)
    S(cv, ell(0.76, 0.18, 0.08), '#06060a', bv=0.004, gl=0.1, sh=0, ol=0.3)
    cv.add('#ffffff', ring(0.76, 0.18, 0.082, 0.082, mw(0.008, 0.003)) * 0.9)
    # the long telescope on its wooden stand, a box camera at its end
    thin(cv, lines([((0.62, 0.92), (0.70, 0.58)), ((0.80, 0.92), (0.70, 0.58)), ((0.70, 0.92), (0.70, 0.58))], mw(0.016, 0.006)), '#8a6a3a', sh=0.2)
    S(cv, rot(rect(0.40, 0.52, 0.96, 0.58), -24, 0.70, 0.56), hgrad('#d8d8d0', '#9a9a90', 0.4, 0.96), bv=0.01, gl=0.6, sh=0.35)
    S(cv, rot(rect(0.38, 0.49, 0.48, 0.61), -24, 0.70, 0.56), '#5a3a20', bv=0.006, gl=0.4, sh=0.3)
    # the astronomer in pith helmet and shirtsleeves
    figure(cv, 0.30, 0.94, 0.62, d=1, pose='look', coat='#f0ece0', legs='#8a7a5a', hat='topi', hatc='#e8dcc0')


if __name__ == '__main__':
    run(__name__, ICONS, 'r11_rz')
