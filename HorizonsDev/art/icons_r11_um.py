"""Round 11 "Grandeur" - batch UM: 32 famous regiments and mercenary companies (painter r11-art-u1).

    python icons_r11_um.py [ids] [--procs 4]     -> art/out/r11_um/icon, big, sheets, lint

Each formation carries the ONE thing it was known by (dress, weapon, mount, aircraft), as the record in the batch's
texts has it: no flags, no invented insignia, no likenesses; weapons held or shouldered, never turned on a person.
Real markings only where they ARE the identity (roundels, red stars, the Tuskegee red tail, the Flying Tigers' shark
mouth, the Desert Rats' jerboa, the Polish chequer of No. 303).  Gear library: icons_r11_ub; new here `fighter()`
(monoplane / biplane in side view with markings), `tank()`, `birch()`, `palm()`, `olive()`, `cypress()`.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r11_ub import (hat, round_shield, scutum, kite, javelin, pole_head, club, bow, gun, knife, standard, cattle, bird,
                          along, POSE_THROW, POSE_POINT, POSE_KNEEL, POSE_BEND, POSE_ARMS_UP, POSE_CRADLE, POSE_GLOVE,
                          POSE_HAUL, POSE_HOLD2, POSE_KNEEL_AIM, POSE_RIDE_POINT, POSE_RIDE_DRAW)
from icons_r8_units_a import HLEGS

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)

POSE_RUN = dict(h=(0.07, 0.90), n=(0.05, 0.78), p=(0.0, 0.45), l1=[(0.16, 0.30), (0.26, 0.10)], l2=[(-0.08, 0.20), (-0.22, 0.04)],
                a1=[(0.06, 0.62), (0.14, 0.70)], a2=[(0.10, 0.64), (0.06, 0.56)])
POSE_PORT = dict(h=(0.05, 0.91), n=(0.03, 0.79), p=(0.0, 0.46), l1=[(0.14, 0.26), (0.22, 0.02)], l2=[(-0.07, 0.22), (-0.18, 0.0)],
                 a1=[(0.10, 0.62), (0.18, 0.66)], a2=[(0.10, 0.66), (0.06, 0.76)])
POSE_LEVEL = dict(h=(0.06, 0.88), n=(0.04, 0.77), p=(-0.02, 0.45), l1=[(0.13, 0.24), (0.21, 0.0)], l2=[(-0.08, 0.22), (-0.18, 0.0)],
                  a1=[(0.12, 0.58), (0.22, 0.62)], a2=[(0.04, 0.56), (0.06, 0.48)])
POSE_RIDE_RAISE = dict(h=(0.03, 0.92), n=(0.0, 0.80), p=(0.0, 0.44), l1=[(0.16, 0.30), (0.12, 0.02)],
                       a1=[(0.10, 0.90), (0.16, 1.04)], a2=[(-0.08, 0.62), (0.04, 0.56)])
POSE_RIDE_LEVEL = dict(h=(0.04, 0.92), n=(0.01, 0.80), p=(0.0, 0.44), l1=[(0.16, 0.30), (0.12, 0.02)],
                       a1=[(0.12, 0.62), (0.22, 0.64)], a2=[(0.08, 0.64), (0.16, 0.60)])
POSE_PRONE = dict(h=(0.46, 0.14), n=(0.36, 0.12), p=(0.0, 0.08), l1=[(-0.26, 0.06), (-0.50, 0.04)], l2=[(-0.24, 0.10), (-0.48, 0.10)],
                  a1=[(0.40, 0.04), (0.52, 0.10)], a2=[(0.44, 0.02), (0.58, 0.08)])


# ------------------------------------------------------------------------------------------------- scenery
def birch(cv, x, base, h, leaf='#e0a030'):
    S(cv, rect(x - h * 0.03, base - h, x + h * 0.03, base), '#f2f0ea', bv=0.004, gl=0.3, sh=0.25)
    cv.over('#2a2a2a', lines([((x - h * 0.03, base - h * t), (x + h * 0.01, base - h * t)) for t in (0.2, 0.35, 0.55, 0.7, 0.85)], mw(0.008, 0.003)) * 0.8)
    S(cv, union(ell(x, base - h * 0.85, h * 0.16, h * 0.12), ell(x - h * 0.10, base - h * 0.70, h * 0.12, h * 0.10), ell(x + h * 0.10, base - h * 0.74, h * 0.12, h * 0.10)), leaf, bv=0.01, gl=0.2, sh=0.2)


def palm(cv, x, base, h, lean=0.06):
    thin(cv, line(bez((x, base), (x + lean * 0.3, base - h * 0.5), (x + lean, base - h), 10), h * 0.06), '#7a5a3a', sh=0.2)
    tx, ty = x + lean, base - h
    for a in (200, 230, 260, 290, 320, 350):
        r = h * 0.42
        S(cv, line(bez((tx, ty), (tx + r * 0.6 * math.cos(math.radians(a)), ty + r * 0.6 * math.sin(math.radians(a)) - h * 0.06), (tx + r * math.cos(math.radians(a)), ty + r * math.sin(math.radians(a)) + h * 0.12), 8), h * 0.05), '#3a6a2a', bv=0.004, gl=0.3, sh=0.15)


def olive(cv, x, base, h):
    thin(cv, line([(x, base), (x - h * 0.08, base - h * 0.4), (x + h * 0.04, base - h * 0.6)], h * 0.08), '#6a5a4a', sh=0.2)
    S(cv, union(ell(x, base - h * 0.72, h * 0.34, h * 0.18), ell(x - h * 0.2, base - h * 0.62, h * 0.18, h * 0.12), ell(x + h * 0.22, base - h * 0.64, h * 0.2, h * 0.12)), '#8a9a6a', bv=0.01, gl=0.2, sh=0.2)


def cypress(cv, x, base, h):
    S(cv, union(ell(x, base - h * 0.5, h * 0.09, h * 0.5)), vgrad('#3a6a3a', '#1a3a20', base - h, base), bv=0.01, gl=0.2, sh=0.25)


# ------------------------------------------------------------------------------------------------- craft
def fighter(cv, cx, cy, L, d=1, ang=0, kind='mono', col='#a8aeb4', under=None, nose=None, tail=None, shark=False,
            roundel=None, starc=None, chequer=False, camo=None, pilot=None):
    """A piston fighter in side view.  kind mono | biplane.  roundel = (outer, mid, inner) colours; star = colour of a
    five-pointed star on fuselage and fin (starc); camo = a second colour in blotches; pilot = helmet colour (open cockpit)."""
    R_ = (lambda m: rot(m, ang, cx, cy)) if ang else (lambda m: m)

    def X(t):
        return cx + d * t * L
    h = L * 0.08
    fus = poly([(X(0.44), cy - h * 0.55), (X(0.30), cy - h * 0.75), (X(-0.10), cy - h * 0.70), (X(-0.44), cy - h * 0.25), (X(-0.47), cy + h * 0.05),
                (X(-0.40), cy + h * 0.25), (X(0.10), cy + h * 0.75), (X(0.40), cy + h * 0.65), (X(0.46), cy + h * 0.1)])
    fin = poly([(X(-0.30), cy - h * 0.5), (X(-0.40), cy - h * 2.4), (X(-0.47), cy - h * 2.3), (X(-0.47), cy - h * 0.1)])
    stab_far = poly([(X(-0.30), cy - h * 0.2), (X(-0.44), cy - h * 0.55), (X(-0.48), cy - h * 0.4), (X(-0.42), cy - h * 0.1)])
    S(cv, R_(stab_far), darken(col, 0.25), bv=0.006, gl=0.3, sh=0.25)
    if kind == 'biplane':
        S(cv, R_(rrect(min(X(-0.02), X(0.30)), cy - h * 2.6, max(X(-0.02), X(0.30)), cy - h * 1.9, h * 0.3)), darken(col, 0.05), bv=0.008, gl=0.5, sh=0.35)
        thin(cv, R_(lines([((X(0.02), cy - h * 1.95), (X(0.06), cy + h * 0.2)), ((X(0.26), cy - h * 1.95), (X(0.24), cy + h * 0.2))], mw(0.008, 0.003))), '#3a3a3a', sh=0.1)
    S(cv, R_(fin), tail or col, bv=0.008, gl=0.5, sh=0.3)
    fm = R_(fus)
    S(cv, fm, vgrad(lighten(col, 0.25), darken(col, 0.25), cy - h, cy + h), bv=0.016, gl=0.7, sh=0.4)
    if camo:
        cv.over(camo, R_(ells([(X(t), cy + o * h, L * 0.06, h * 0.35) for t, o in ((0.25, -0.3), (0.0, 0.2), (-0.22, -0.2), (0.12, 0.3))])) * fm * 0.9)
    if under:
        cv.over(under, R_(band(cy + h * 0.15, 9)) * fm)
    if nose:
        S(cv, R_(fus * (rect(X(0.30), -1, X(0.6), 2) if d > 0 else rect(X(0.6), -1, X(0.30), 2))), nose, bv=0.012, gl=0.7, sh=0)
    if shark:
        mouth = poly([(X(0.44), cy + h * 0.05), (X(0.28), cy - h * 0.05), (X(0.20), cy + h * 0.25), (X(0.30), cy + h * 0.60), (X(0.42), cy + h * 0.45)])
        D(cv, R_(mouth), '#a8141e')
        cv.over('#ffffff', R_(union(*[poly([(X(0.42 - 0.035 * i), cy + h * (0.02 + 0.02 * i)), (X(0.40 - 0.035 * i), cy + h * (0.22 + 0.02 * i)), (X(0.385 - 0.035 * i), cy + h * (0.02 + 0.02 * i))]) for i in range(5)])))
        cv.over('#ffffff', R_(union(*[poly([(X(0.41 - 0.035 * i), cy + h * (0.55 - 0.02 * i)), (X(0.395 - 0.035 * i), cy + h * (0.35 - 0.02 * i)), (X(0.38 - 0.035 * i), cy + h * (0.55 - 0.02 * i))]) for i in range(4)])))
        D(cv, R_(ell(X(0.30), cy - h * 0.25, h * 0.14)), '#ffffff')
        D(cv, R_(ell(X(0.30), cy - h * 0.25, h * 0.07)), '#101010')
    if chequer:
        for i in range(2):
            for j in range(2):
                D(cv, R_(rect(min(X(0.33 + 0.025 * i), X(0.355 + 0.025 * i)), cy - h * 0.45 + j * h * 0.3, max(X(0.33 + 0.025 * i), X(0.355 + 0.025 * i)), cy - h * 0.15 + j * h * 0.3)),
                  '#d8141e' if (i + j) % 2 else '#ffffff', bv=0.002, gl=0.3)
    if kind == 'biplane' or pilot:
        S(cv, R_(ell(X(0.04), cy - h * 0.95, h * 0.38, h * 0.42) * band(-9, cy - h * 0.6)), pilot or '#5a3a22', bv=0.004, gl=0.5, sh=0.1)
    else:
        S(cv, R_(ell(X(0.02), cy - h * 0.70, L * 0.10, h * 0.55) * band(-9, cy - h * 0.6)), vgrad('#dff2ff', '#4a6a8a', cy - h * 1.2, cy - h * 0.6), bv=0.006, gl=0.95, sh=0.1, ol=0.4)
    if roundel:
        for r_, c_ in zip((0.36, 0.24, 0.12), roundel):
            if c_:
                D(cv, R_(ell(X(-0.22), cy + h * 0.05, h * r_ * 1.6, h * r_ * 1.6)), c_, bv=0.002, gl=0.3)
    if starc:
        for (t, o, r_) in ((-0.20, 0.05, 0.42), (-0.41, -1.3, 0.38)):
            D(cv, R_(star(X(t), cy + o * h, h * r_, 5, 0.42)), starc, bv=0.002, gl=0.4)
    wing = poly([(X(0.18), cy + h * 0.35), (X(-0.06), cy + h * 0.45), (X(-0.12), cy + h * 1.15), (X(0.14), cy + h * 1.05)])
    S(cv, R_(wing), darken(col, 0.08) if not under else under, bv=0.008, gl=0.5, sh=0.3)
    if roundel and kind != 'biplane':
        D(cv, R_(ell(X(0.03), cy + h * 0.80, h * 0.36, h * 0.22)), roundel[0], bv=0.002)
    S(cv, R_(ell(X(0.47), cy, h * 0.32, h * 0.38)), nose or '#3a3a3a', bv=0.006, gl=0.7, sh=0.1)
    cv.add('#e0e4e8', R_(ell(X(0.50), cy, h * 0.14, h * 1.6)) * 0.35)
    stab = poly([(X(-0.32), cy - h * 0.05), (X(-0.46), cy + h * 0.25), (X(-0.50), cy + h * 0.1), (X(-0.44), cy - h * 0.1)])
    S(cv, R_(stab), col, bv=0.006, gl=0.4, sh=0.2)
    if kind == 'biplane':
        S(cv, R_(rrect(min(X(-0.02), X(0.26)), cy + h * 0.5, max(X(-0.02), X(0.26)), cy + h * 1.1, h * 0.3)), col, bv=0.008, gl=0.5, sh=0.3)
        if starc:
            D(cv, R_(star(X(0.12), cy - h * 2.25, h * 0.3, 5, 0.42)), starc, bv=0.002, gl=0.4)
        wheel(cv, X(0.16), cy + h * 1.8, h * 0.4, col='#2a2a2a', spokes=0)
        thin(cv, R_(line([(X(0.12), cy + h * 0.7), (X(0.16), cy + h * 1.8)], mw(0.008, 0.003))), '#3a3a3a', sh=0)


def tank(cv, cx, base, L, d=1, col='#c8b07a', emblem=True):
    def X(t):
        return cx + d * t * L
    tr = rrect(min(X(-0.48), X(0.48)), base - L * 0.18, max(X(-0.48), X(0.48)), base, L * 0.09)
    S(cv, tr, '#3a3630', bv=0.01, gl=0.4, sh=0.4)
    for t in np.linspace(-0.38, 0.38, 6):
        wheel(cv, X(t), base - L * 0.08, L * 0.065, col='#5a5448', spokes=0, hub='#2a2a2a')
    S(cv, poly([(X(-0.50), base - L * 0.17), (X(-0.46), base - L * 0.32), (X(0.38), base - L * 0.32), (X(0.52), base - L * 0.22), (X(0.48), base - L * 0.17)]),
      vgrad(lighten(col, 0.15), darken(col, 0.25), base - L * 0.32, base - L * 0.17), bv=0.012, gl=0.4, sh=0.35)
    S(cv, poly([(X(-0.24), base - L * 0.32), (X(-0.20), base - L * 0.48), (X(0.16), base - L * 0.48), (X(0.22), base - L * 0.32)]), vgrad(lighten(col, 0.2), darken(col, 0.2), base - L * 0.48, base - L * 0.32), bv=0.012, gl=0.45, sh=0.35)
    S(cv, rect(min(X(0.20), X(0.62)), base - L * 0.42, max(X(0.20), X(0.62)), base - L * 0.39), darken(col, 0.35), bv=0.004, gl=0.5, sh=0.3)
    if emblem:       # the red jerboa, the 7th Armoured Division's sign
        jx, jy, js = X(-0.28), base - L * 0.245, L * 0.09
        S(cv, union(ell(jx, jy, js * 0.35, js * 0.25), ell(jx + d * js * 0.35, jy - js * 0.22, js * 0.18), line([(jx - d * js * 0.3, jy), (jx - d * js * 0.9, jy + js * 0.1), (jx - d * js * 1.1, jy - js * 0.2)], js * 0.08),
                    line([(jx - d * js * 0.05, jy + js * 0.15), (jx + d * js * 0.25, jy + js * 0.45)], js * 0.12)), '#c8201e', bv=0.002, gl=0.3, sh=0, ol=0.2)


def hoplite(cv, x, base, s, d=1, spear_ang=60, shield='#c8963a', tunic='#a8281e', crest='#c8281e'):
    P = person(cv, x, base, s, d=d, pose=POSE_LEVEL, wang=spear_ang, coat=tunic, legs=SKINS[2], skin=SKINS[2], head='none', armour='#c8a050')
    hat(cv, 'crested', P, s, d, col2=crest)
    hx, hy = P['a1'][1]
    a = math.radians(spear_ang)
    pole_head(cv, (hx - d * math.cos(a) * s * 0.5, hy + math.sin(a) * s * 0.5), (hx + d * math.cos(a) * s * 1.0, hy - math.sin(a) * s * 1.0), 'pike', w=0.012)
    sx, sy = P['a2'][1]
    round_shield(cv, sx + d * s * 0.06, sy, s * 0.24, col=shield, rim=lighten(shield, 0.2))
    return P


# ================================================================================================= UM scenes
@unit('desert', 'ancient', tod='noon')
def hz_sherden_guard(cv):
    S(cv, poly([(0.56, 0.20), (0.82, 0.20), (0.86, 0.72), (0.52, 0.72)]), vgrad('#e8d0a0', '#b89a6a', 0.2, 0.72), bv=0.01, sh=0.3)
    cv.over('#a88a5a', lines([((0.58, y), (0.84, y)) for y in np.arange(0.28, 0.70, 0.08)], mw(0.006, 0.0025)) * 0.5)
    wheel(cv, 0.80, 0.78, 0.14, col='#d8a838', spokes=6)
    s = 0.74
    P = person(cv, 0.38, 0.93, s, d=1, pose='hold', wang=86, coat='#f2ece0', legs=SKINS[3], skin=SKINS[3], head='none', belt='#c8963a')
    hat(cv, 'horned', P, s, 1)
    hx, hy = P['a1'][1]
    sword(cv, hx + 0.01, hy - 0.16, 0.36, ang=-4, blade='#d8b060', hilt='#c8963a')
    sx, sy = P['a2'][1]
    round_shield(cv, sx - 0.01, sy + 0.02, 0.13, col='#b88a3a', rim='#8a6a2a', bosses=8)


@unit('snow', 'classical', tod='day')
def hz_ten_thousand(cv):
    K.sea(cv, '#3a7ab8', horizon=0.66)
    S(cv, poly([(-0.02, 0.66), (0.40, 0.70), (1.02, 0.66), (1.02, 1.02), (-0.02, 1.02)]), vgrad('#f4f8fc', '#c8d8e4', 0.66, 1.0), bv=0.02, gl=0.2, sh=0.2)
    for i, (x, sc) in enumerate(((0.62, 0.56), (0.44, 0.62), (0.24, 0.68))):
        hoplite(cv, x, 0.93 - 0.01 * (2 - i), sc, d=1, spear_ang=24, shield=('#b8863a', '#c8963a', '#d8a848')[i], crest=('#8a1e1a', '#a8281e', '#c8281e')[i])


@unit('steppe', 'classical', tod='dusk')
def hz_companion_cavalry(cv):
    A = horse(cv, 0.46, 0.93, 0.44, d=1, col='#5a3a22', legs='gallop', head='fwd', tail='flow')
    sx, sy = A['back']
    rs = 0.46
    P = person(cv, sx + 0.005, sy + rs * 0.40, rs, d=1, pose=POSE_RIDE_LEVEL, wang=10, coat='#f2ece0', legs=SKINS[2], skin=SKINS[2], head='none', cape='#6a2a7a', armour='#c8a050')
    hat(cv, 'galea', P, rs, 1, col='#c8963a')
    hx, hy = P['a1'][1]
    pole_head(cv, (hx - 0.24, hy + 0.04), (hx + 0.42, hy - 0.03), 'pike', w=0.012)


@unit('country', 'classical', tod='day', clouds=0.6)
def hz_tenth_legion(cv):
    standard(cv, (0.76, 0.93), (0.76, 0.24), 0.40, kind='eagle')
    for y in (0.40, 0.50, 0.60):
        S(cv, ell(0.76, y, 0.035), '#c8963a', bv=0.006, gl=0.8, sh=0.2)
    s = 0.72

    def bull(x, y, w, h):
        S(cv, union(ell(x, y + h * 0.04, w * 0.26, h * 0.10), ell(x + w * 0.22, y - h * 0.02, w * 0.10, h * 0.07),
                    line([(x + w * 0.20, y - h * 0.08), (x + w * 0.14, y - h * 0.16)], w * 0.04), line([(x + w * 0.27, y - h * 0.08), (x + w * 0.33, y - h * 0.16)], w * 0.04),
                    lines([((x - w * 0.16, y + h * 0.1), (x - w * 0.16, y + h * 0.2)), ((x + w * 0.12, y + h * 0.1), (x + w * 0.12, y + h * 0.2))], w * 0.05)), GOLD, bv=0.004, gl=0.7, sh=0)
    P = person(cv, 0.34, 0.93, s, d=1, pose='walk', coat='#8a9098', legs=SKINS[2], skin=SKINS[2], head='none', belt='#5a3a1e')
    hat(cv, 'galea', P, s, 1)
    sx, sy = P['a2'][1]
    scutum(cv, sx + 0.06, sy - 0.02, 0.24, 0.42, col='#a8201a', trim='#e0b040', d=1, charge=bull)


@unit('hall', 'medieval')
def hz_varangian_guard(cv):
    S(cv, union(rect(0.50, 0.10, 0.98, 0.86)), vgrad('#c89a3a', '#7a5a1a', 0.1, 0.86), bv=0.012, gl=0.5, sh=0.3)
    door = union(rect(0.60, 0.36, 0.88, 0.86), ell(0.74, 0.36, 0.14, 0.14))
    S(cv, door, vgrad('#2a4a8a', '#14284a', 0.2, 0.86), bv=0.01, gl=0.3, sh=0, ol=0.4)
    cv.over('#ffd860', lines([((0.62 + 0.04 * i, 0.30 + 0.02 * (i % 2)), (0.64 + 0.04 * i, 0.32 + 0.02 * (i % 2))) for i in range(6)] +
                             [((0.66, y), (0.82, y)) for y in (0.50, 0.62, 0.74)], mw(0.008, 0.003)) * door * 0.8)
    S(cv, ring(0.74, 0.36, 0.14, 0.14, 0.03) * band(0, 0.36), '#e8c050', bv=0.006, gl=0.8, sh=0.1)
    cv.add('#ffcf70', blur(ell(0.3, 0.4, 0.3, 0.4), 0.06) * 0.25)
    s = 0.80
    P = person(cv, 0.34, 0.95, s, d=1, pose='shoulder', coat='#8a9098', legs='#4a3a5a', skin=SKINS[0], head='none', cape='#8a1e2a', belt='#c8963a')
    hat(cv, 'nasal', P, s, 1, col='#c8ccd2')
    hx, hy = P['a1'][1]
    pole_head(cv, (hx + 0.08, hy + 0.12), (hx - 0.16, hy - 0.38), 'axe', w=0.02, shaft='#8a6238', head='#e0e4ea')


@unit('mountain', 'medieval', tod='noon', ground='#b0a070')
def hz_catalan_company(cv):
    olive(cv, 0.80, 0.80, 0.36)
    olive(cv, 0.12, 0.74, 0.22)
    S(cv, poly([(-0.02, 0.76), (0.60, 0.86), (1.02, 0.96), (1.02, 1.02), (-0.02, 1.02)]), '#a8966a', bv=0.01, gl=0.15, sh=0.2)
    s = 0.72
    P = person(cv, 0.42, 0.93, s, d=1, pose=POSE_RUN, wang=90, coat='#c89048', legs='#7a5030', skin=SKINS[2], head='none', belt='#3a2a1a')
    hat(cv, 'leather_cap', P, s, 1, col='#5a3a1e')
    hx, hy = P['a1'][1]
    for k in (0, 1):
        javelin(cv, (hx - 0.24 + 0.02 * k, hy + 0.12 + 0.03 * k), (hx + 0.30 + 0.02 * k, hy - 0.22 + 0.03 * k), w=0.010)
    px, py = P['p']
    sword(cv, px - 0.04, py + 0.04, 0.16, ang=-150, blade='#c8ccd2', hilt='#5a3a22')


@unit('country', 'medieval', tod='day')
def hz_white_company(cv):
    cypress(cv, 0.82, 0.74, 0.40)
    cypress(cv, 0.92, 0.74, 0.30)
    K.wall(cv, 0.56, 0.98, 0.72, 0.10, col='#d8c8a8', n=4)
    s = 0.76
    P = person(cv, 0.36, 0.94, s, d=1, pose=POSE_RIDE_DRAW | dict(l1=[(0.10, 0.24), (0.16, 0.0)], l2=[(-0.06, 0.23), (-0.12, 0.0)], p=(-0.01, 0.46)), wang=70,
               coat='#f6f4ee', legs='#8a9098', skin=SKINS[0], head='kettle', headc='#c8ccd2', belt='#a8281e')
    bow(cv, P['a2'][1], 0.70, d=1, string_to=P['a1'][1], col='#8a5a2a', w=0.016)
    thin(cv, line([P['a1'][1], (P['a2'][1][0] + 0.06, P['a2'][1][1])], mw(0.008, 0.003)), '#e8dcc0', sh=0.1)


@unit('desert', 'medieval', tod='noon')
def hz_knights_templar(cv):
    K.wall(cv, 0.62, 1.04, 0.74, 0.16, col='#d8c098', n=4)
    for x in (0.68, 0.94):
        S(cv, rect(x - 0.05, 0.46, x + 0.05, 0.74), '#d0b890', bv=0.008, sh=0.3)
        S(cv, union(*[rect(x - 0.05 + 0.04 * k, 0.43, x - 0.03 + 0.04 * k, 0.46) for k in range(3)]), '#d0b890', bv=0.004, sh=0.2)
    A, P = mounted(cv, 0.42, 0.93, 0.84, mount='horse', d=1, mcol='#f2efe8', coat='#f8f6f0', legs='#9aa0a8', head='none', gait='walk',
                   weapon_='lance', caparison='#f6f4ee')
    hat(cv, 'great_helm', P, 0.84 * 0.66, 1)
    n_, p_ = P['n'], P['p']
    cx_, cy_ = (n_[0] + p_[0]) / 2, (n_[1] + p_[1]) / 2
    # art fix pass: the order's cross PATTEE (arms flaring to the ends), on the mantle only - none on the caparison
    L, w0, w1 = 0.042, 0.007, 0.026
    pattee = union(*[poly([(cx_ + dy * w0, cy_ - dx * w0), (cx_ + dx * L + dy * w1, cy_ + dy * L - dx * w1),
                           (cx_ + dx * L - dy * w1, cy_ + dy * L + dx * w1), (cx_ - dy * w0, cy_ + dx * w0)])
                     for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))])
    D(cv, pattee, '#b8141e')


@unit('snow', 'renaissance', tod='day')
def hz_streltsy(cv):
    for x, h, c in ((0.70, 0.30, '#3a8a5a'), (0.84, 0.22, '#d8a030'), (0.94, 0.16, '#3a6ab0')):
        S(cv, rect(x - 0.05, 0.72 - h * 0.6, x + 0.05, 0.72), '#f4ecd8', bv=0.006, sh=0.2)
        S(cv, union(ell(x, 0.72 - h * 0.6 - 0.04, 0.065, 0.06), poly([(x - 0.03, 0.72 - h * 0.6 - 0.08), (x, 0.72 - h * 0.6 - 0.15), (x + 0.03, 0.72 - h * 0.6 - 0.08)])), c, bv=0.012, gl=0.6, sh=0.25)
    s = 0.74
    P = person(cv, 0.36, 0.93, s, d=1, pose='hold', wang=86, coat='#b81e1e', legs='#b81e1e', skin=SKINS[0], head='none', belt='#e0b040')
    hat(cv, 'fur_cap', P, s, 1, col='#b81e1e', col2='#4a3020')
    px, py = P['p']
    D(cv, poly([(px - 0.07, py - 0.02), (px + 0.07, py - 0.02), (px + 0.10, py + 0.20), (px - 0.10, py + 0.20)]), '#a81818')
    hx, hy = P['a1'][1]
    pole_head(cv, (hx + 0.01, 0.93), (hx + 0.06, hy - 0.30), 'berdiche', w=0.016, shaft='#6a4a2a', head='#d8dce2')
    sx, sy = P['a2'][1]
    gun(cv, (sx - 0.12, sy + 0.04), (sx + 0.10, sy - 0.40), 0.04, stock='#6a4424')


@unit('country', 'renaissance', tod='dusk', ground='#6a7a4a')
def hz_black_bands(cv):
    S(cv, rect(0.40, 0.74, 1.02, 0.86), '#9a8a72', bv=0.01, gl=0.2, sh=0.4)
    cv.over('#6a5a4a', lines([((x, 0.74), (x, 0.86)) for x in np.arange(0.44, 1.0, 0.08)] + [((0.40, 0.80), (1.02, 0.80))], mw(0.006, 0.0025)) * 0.6)
    s = 0.72
    P = person(cv, 0.34, 0.93, s, d=1, pose='aim', wang=82, coat='#16161a', legs='#16161a', skin=SKINS[1], head='none', weapon_='musket')
    hat(cv, 'feather_cap', P, s, 1)
    for k in range(3):
        D(cv, rect(P['n'][0] - 0.05 + 0.035 * k, P['n'][1] + 0.05, P['n'][0] - 0.035 + 0.035 * k, P['n'][1] + 0.14), '#8a1a20')
    mx, my = P['a1'][1][0] + 0.36, P['a1'][1][1] - 0.01
    puffs(cv, [(mx + 0.06, my - 0.02, 0.05), (mx + 0.12, my - 0.06, 0.06), (mx + 0.04, my - 0.08, 0.04)], '#d8d4cc', a=0.75, soft=2)


@unit('country', 'renaissance', tod='day', ground='#5a6a42')
def hz_ironsides(cv):
    cv.over('#4a5260', band(0.0, 0.5) * 0.45)
    A = horse(cv, 0.46, 0.93, 0.44, d=1, col='#3a2a20', legs='trot', head='fwd', tail='hang')
    sx, sy = A['back']
    rs = 0.46
    P = person(cv, sx + 0.005, sy + rs * 0.40, rs, d=1, pose=POSE_RIDE_RAISE, wang=70, coat='#c8a46a', legs='#3a3a40', skin=SKINS[1], head='none', armour='#9aa0a8')
    hat(cv, 'lobster', P, rs, 1)
    hx, hy = P['a1'][1]
    sword(cv, hx + 0.02, hy - 0.10, 0.22, ang=-12)


@unit('city', 'renaissance', tod='night')
def hz_bow_street_runners(cv):
    S(cv, rect(0.66, 0.10, 1.02, 0.86), '#4a3a34', bv=0.01, sh=0.3)
    S(cv, union(rect(0.74, 0.40, 0.94, 0.86), ell(0.84, 0.40, 0.10, 0.06)), '#1e2a22', bv=0.01, gl=0.3, sh=0.2)
    D(cv, ell(0.84, 0.56, 0.02), GOLD)
    cv.over('#3a3a3e', lines([((x, 0.86), (x + 0.04, 1.0)) for x in np.arange(-0.02, 1.0, 0.09)] + [((0.0, y), (1.0, y)) for y in (0.90, 0.95)], mw(0.006, 0.0025)) * 0.6)
    for k in range(3):
        cv.over('#b8b0a0', blur(ell(0.3 + 0.3 * k, 0.60, 0.3, 0.07), 0.04) * 0.2)
    person(cv, 0.20, 0.90, 0.56, d=1, pose='walk', coat='#2a2a34', legs='#1a1a22', skin=SKINS[1], head='tricorn')
    s = 0.70
    P = person(cv, 0.46, 0.93, s, d=1, pose='hold', wang=84, coat='#30303a', legs='#1a1a22', skin=SKINS[1], head='tricorn')
    hx, hy = P['a1'][1]
    thin(cv, line([(hx, hy), (hx, hy + 0.08)], mw(0.008, 0.003)), '#3a3a40', sh=0)
    S(cv, rrect(hx - 0.035, hy + 0.08, hx + 0.035, hy + 0.17, 0.01), '#3a3a40', bv=0.004, gl=0.6, sh=0.2)
    cv.glow(ell(hx, hy + 0.125, 0.03), '#ffd070', 0.08, 1.0)
    cv.over('#fff0a0', ell(hx, hy + 0.125, 0.02, 0.03))
    sx, sy = P['a2'][1]
    S(cv, union(line([(sx, sy), (sx + 0.02, sy - 0.12)], 0.018), ell(sx + 0.02, sy - 0.13, 0.016)), '#d8b048', bv=0.004, gl=0.8, sh=0.2)


@unit('snow', 'renaissance', tod='day')
def hz_rogers_rangers(cv):
    cv.over(vgrad('#d8ecf8', '#a8c8e0', 0.72, 0.80), rect(-0.1, 0.72, 1.1, 0.80) * 0.9)
    for x, h in ((0.08, 0.40), (0.86, 0.48), (0.96, 0.36)):
        K.tree(cv, x, 0.86, h, kind='pine', leaf='#2a4a32')
    s = 0.72
    P = person(cv, 0.42, 0.90, s, d=1, pose='walk', coat='#2a5a3a', legs='#3a4a3a', skin=SKINS[1], head='none', weapon_='musket', belt='#6a4a2a')
    hat(cv, 'bonnet', P, s, 1, col='#1e2a4a')
    for fx, fy in (P['l1'][1], P['l2'][1]):
        S(cv, ell(fx + 0.02, fy + 0.01, 0.07, 0.022), '#8a6a3a', bv=0.004, gl=0.3, sh=0.2)
        cv.over('#4a3a24', lines([((fx - 0.04, fy + 0.01), (fx + 0.08, fy + 0.01)), ((fx + 0.02, fy - 0.008), (fx + 0.02, fy + 0.03))], mw(0.005, 0.002)) * 0.8)


@unit('country', 'renaissance', tod='day', clouds=0.6)
def hz_wild_geese(cv):
    for (x, y, r) in ((0.78, 0.60, 0.10), (0.90, 0.52, 0.08), (0.70, 0.50, 0.07)):
        cv.over('#e0dcd4', blur(ell(x, y, r * 1.2, r), 0.02) * 0.7)
    s = 0.74
    P = person(cv, 0.36, 0.93, s, d=1, pose=POSE_LEVEL, wang=8, coat='#b81e1e', legs='#f0ece0', skin=SKINS[0], head='tricorn', belt='#f0ece0')
    D(cv, rect(P['n'][0] - 0.02, P['n'][1] + 0.02, P['n'][0] + 0.04, P['n'][1] + 0.18), '#1e3a7a')
    hx, hy = P['a1'][1]
    butt, muz = (hx - 0.18, hy + 0.05), (hx + 0.30, hy - 0.04)
    gun(cv, butt, muz, 0.04, stock='#6a4424')
    pole_head(cv, muz, (muz[0] + 0.12, muz[1] - 0.02), 'bayonet', w=0.006, head='#d8dce2')


@unit('forest', 'renaissance', tod='day', ground='#8a7a3a')
def hz_hakkapeliitta(cv):
    for x, h in ((0.08, 0.58), (0.20, 0.50), (0.90, 0.56)):
        birch(cv, x, 0.82, h, leaf=('#e0a030', '#c86a20', '#d8b040')[int(x * 10) % 3])
    A = horse(cv, 0.50, 0.93, 0.44, d=1, col='#6a4a2a', legs='gallop', head='fwd', tail='flow')
    sx, sy = A['back']
    rs = 0.46
    P = person(cv, sx + 0.005, sy + rs * 0.40, rs, d=1, pose=POSE_RIDE_RAISE, wang=70, coat='#c8a46a', legs='#3a3a40', skin=SKINS[0], head='kettle', headc='#8a9098')
    hx, hy = P['a1'][1]
    S(cv, union(rot(rect(hx - 0.014, hy - 0.13, hx + 0.014, hy + 0.01), -10, hx, hy), rot(rrect(hx - 0.026, hy - 0.005, hx + 0.034, hy + 0.05, 0.012), -10, hx, hy)), '#3a2e26', bv=0.004, gl=0.6, sh=0.25)
    px, py = P['p']
    sword(cv, px + 0.06, py + 0.10, 0.18, ang=-160)


@unit('country', 'renaissance', tod='dusk', ground='#7a7a3a')
def hz_mysore_rocket_corps(cv):
    for x, h in ((0.82, 0.44), (0.94, 0.36)):
        palm(cv, x, 0.74, h)
    S(cv, poly([(0.02, 0.82), (0.10, 0.74), (0.66, 0.74), (0.74, 0.82)]), '#8a6a3a', bv=0.012, gl=0.2, sh=0.4)
    fire_jet(cv, (0.70, 0.22), (0.86, 0.32), 0.012, 0.05)
    S(cv, rot(rect(0.60, 0.19, 0.70, 0.23), 22, 0.65, 0.21), '#3a3a40', bv=0.004, gl=0.7, sh=0.2)
    thin(cv, line([(0.60, 0.21), (0.36, 0.11)], mw(0.008, 0.003)), '#c8a868', sh=0)
    s = 0.62
    P = person(cv, 0.34, 0.80, s, d=1, pose='hold', wang=60, coat='#f4f0e6', legs='#f4f0e6', skin=SKINS[3], head='turban', headc='#c8201e', belt='#c8201e')
    hx, hy = P['a1'][1]
    thin(cv, line([(hx - 0.20, hy + 0.18), (hx + 0.24, hy - 0.16)], mw(0.012, 0.005)), '#c8b070', sh=0.2)
    S(cv, line([(hx + 0.18, hy - 0.11), (hx + 0.30, hy - 0.20)], 0.03), '#3a3a40', bv=0.004, gl=0.7, sh=0.2)


@unit('mountain', 'renaissance', tod='noon', ground='#a8a060')
def hz_the_thousand(cv):
    for k in range(4):
        S(cv, poly([(-0.02, 0.62 + 0.10 * k), (1.02, 0.52 + 0.10 * k), (1.02, 0.56 + 0.10 * k), (-0.02, 0.66 + 0.10 * k)]), '#9a8a5a', bv=0.006, gl=0.15, sh=0.2)
    s = 0.74
    P = person(cv, 0.42, 0.93, s, d=1, pose=POSE_PORT, wang=60, coat='#d81e1e', legs='#8a8e96', skin=SKINS[1], head='hair', belt='#3a2a1a')
    hx, hy = P['a1'][1]
    butt, muz = (hx - 0.14, hy + 0.14), (hx + 0.24, hy - 0.30)
    gun(cv, butt, muz, 0.036, stock='#6a4424')
    pole_head(cv, muz, along(butt, muz, 1.3), 'bayonet', w=0.006, head='#d8dce2')


@unit('mountain', 'renaissance', tod='noon', ground='#c8a870')
def hz_zouaves(cv):
    for (x, y, r) in ((0.80, 0.86, 0.14), (0.10, 0.90, 0.10)):
        S(cv, poly([(x - r * 1.4, y + 0.04), (x - r * 0.5, y - r), (x + r * 0.6, y - r * 0.8), (x + r * 1.4, y + 0.04)]), '#b09a72', bv=0.02, sh=0.3)
    s = 0.74
    P = person(cv, 0.42, 0.93, s, d=1, pose=POSE_PORT, wang=60, coat='#1e2a5a', legs='#c81e1e', skin=SKINS[1], head='none', belt='#2a6ab0')
    hat(cv, 'fez', P, s, 1)
    px, py = P['p']
    for (kx, ky), (fx, fy) in ((P['l1'][0], P['l1'][1]), (P['l2'][0], P['l2'][1])):
        S(cv, taper([(px, py), (kx, ky), ((kx + fx) / 2, (ky + fy) / 2)], 0.10, 0.085), '#d0221e', bv=0.02, gl=0.35, sh=0.2)
        S(cv, rrect(fx - 0.03, (ky + fy) / 2, fx + 0.03, fy, 0.01), '#f4f2ea', bv=0.006, gl=0.3, sh=0.1)
    D(cv, rect(px - 0.07, py - 0.05, px + 0.07, py - 0.02), '#2a6ab0')
    hx, hy = P['a1'][1]
    gun(cv, (hx - 0.14, hy + 0.14), (hx + 0.24, hy - 0.30), 0.036, stock='#6a4424')


@unit('country', 'renaissance', tod='day', ground='#5a5a3a', clouds=0.7)
def hz_scots_greys(cv):
    for (x, y, r) in ((0.10, 0.62, 0.10), (0.86, 0.64, 0.12)):
        cv.over('#d0ccc4', blur(ell(x, y, r * 1.3, r), 0.03) * 0.7)
    A = horse(cv, 0.48, 0.93, 0.44, d=1, col='#d0d0cc', shade='#7a7a78', mane='#8a8a88', legs='gallop', head='fwd', tail='flow')
    sx, sy = A['back']
    rs = 0.46
    P = person(cv, sx + 0.005, sy + rs * 0.40, rs, d=1, pose=POSE_RIDE_RAISE, wang=70, coat='#c81e1e', legs='#f0ece0', skin=SKINS[0], head='none', belt='#f0ece0')
    hat(cv, 'bearskin', P, rs, 1)
    hx, hy = P['a1'][1]
    sword(cv, hx + 0.03, hy - 0.10, 0.22, ang=-14, curved=True)


@unit('country', 'renaissance', tod='dusk', clouds=0.6)
def hz_old_guard(cv):
    for (x, y, r) in ((0.16, 0.56, 0.12), (0.84, 0.50, 0.10)):
        cv.over('#c8c0b4', blur(ell(x, y, r * 1.3, r), 0.03) * 0.6)
    standard(cv, (0.76, 0.93), (0.76, 0.22), 0.40, kind='eagle')
    s = 0.76
    P = person(cv, 0.40, 0.94, s, d=1, pose='shoulder', coat='#1e2a6a', legs='#f0ece0', skin=SKINS[0], head='none', weapon_='musket', belt='#f0ece0')
    hat(cv, 'bearskin', P, s, 1, col2='#c81e1e')
    n_, p_ = P['n'], P['p']
    D(cv, poly([(n_[0] - 0.02, n_[1] + 0.02), (n_[0] + 0.05, n_[1] + 0.02), (p_[0] + 0.04, p_[1] - 0.06), (p_[0] - 0.01, p_[1] - 0.06)]), '#f4f2ea')
    D(cv, union(rect(p_[0] - 0.06, p_[1] - 0.06, p_[0] + 0.06, p_[1] - 0.03), line([(n_[0] - 0.05, n_[1] + 0.02), (p_[0] + 0.06, p_[1] - 0.04)], 0.014)), '#f4f2ea')


@unit('meadow', 'industrial', tod='day', ground='#7a9a48')
def hz_berdans_sharpshooters(cv):
    for x in (0.10, 0.24, 0.86):
        K.tree(cv, x, 0.66, 0.26, kind='round', leaf='#3a6a2a')
    cv.over('#d8d4c8', blur(ell(0.66, 0.60, 0.20, 0.05), 0.03) * 0.5)
    s = 0.80
    base = 0.80
    P = person(cv, 0.38, base, s, d=1, pose=POSE_PRONE, wang=8, coat='#1e4a2a', legs='#2a3a5a', skin=SKINS[1], head='none')
    hat(cv, 'forage', P, s, 1, col='#1a3a22')
    hx, hy = P['a2'][1]
    gun(cv, (hx - 0.22, hy + 0.05), (hx + 0.32, hy - 0.04), 0.036, stock='#6a4424')
    S(cv, rrect(0.30, base + 0.0, 0.98, base + 0.10, 0.05), vgrad('#9a7a50', '#4a3420', base, base + 0.10), bv=0.025, gl=0.3, sh=0.45)
    for x in (0.44, 0.66, 0.88):
        D(cv, ring(x, base + 0.05, 0.022, 0.035, mw(0.008, 0.003)), '#3a2a18')
    S(cv, ell(0.98, base + 0.05, 0.035, 0.05), '#c8a878', bv=0.01, gl=0.3, sh=0.2)


@unit('desert', 'industrial', tod='noon', ground='#c8603a')
def hz_buffalo_soldiers(cv):
    for x0, x1, h in ((-0.02, 0.26, 0.40), (0.74, 1.02, 0.46)):
        S(cv, poly([(x0, 0.74), (x0, 0.74 - h), (x1 - 0.04, 0.74 - h - 0.02), (x1, 0.74)]), vgrad('#d8784a', '#8a3a22', 0.74 - h, 0.74), bv=0.02, gl=0.15, sh=0.3)
        cv.over('#7a3a22', lines([((x0, 0.74 - h * t), (x1, 0.74 - h * t)) for t in (0.3, 0.55, 0.8)], mw(0.006, 0.0025)) * 0.5)
    A, P = mounted(cv, 0.46, 0.93, 0.80, mount='horse', d=1, mcol='#6a4024', coat='#2a3a6a', legs='#3a4a6a', head='none', gait='walk', saddlecloth='#2a3a6a')
    hat(cv, 'campaign', P, 0.80 * 0.66, 1)
    Q = A['Q']
    a, b = Q(-0.14, 0.70), Q(0.10, 0.48)
    S(cv, taper([a, b], 0.03, 0.026), '#6a4424', bv=0.004, gl=0.4, sh=0.2)


@unit('meadow', 'industrial', tod='noon', ground='#7aa040')
def hz_rough_riders(cv):
    S(cv, poly([(-0.02, 0.92), (0.40, 0.70), (0.80, 0.56), (1.02, 0.54), (1.02, 1.02), (-0.02, 1.02)]), vgrad('#8ab048', '#5a7a2a', 0.54, 1.0), bv=0.02, gl=0.1, sh=0.2)
    grass(cv, 0.60, 0.98, '#4a6a2a', n=20, h=0.05, x0=-0.02, x1=1.02)
    s = 0.74
    P = person(cv, 0.40, 0.94, s, d=1, pose=POSE_RUN, wang=60, coat='#3a5a9a', legs='#a8885a', skin=SKINS[0], head='none', belt='#6a4a2a')
    hat(cv, 'slouch', P, s, 1, col='#8a6a3a', col2=True)
    hx, hy = P['a1'][1]
    gun(cv, (hx - 0.14, hy + 0.12), (hx + 0.26, hy - 0.22), 0.034, stock='#6a4424')


@unit('country', 'atomic', tod='dawn', ground='#5a4a3a', clouds=0.7)
def hz_harlem_hellfighters(cv):
    cv.over('#8a8a8e', band(0.0, 0.70) * 0.35)
    S(cv, poly([(-0.02, 0.62), (1.02, 0.60), (1.02, 1.02), (-0.02, 1.02)]), '#4a3a2a', bv=0.01, gl=0.15, sh=0.2)
    S(cv, rect(-0.02, 0.70, 1.02, 1.02), '#3a2e22', bv=0.006, sh=0)
    thin(cv, lines([((x, 0.62), (x, 1.0)) for x in np.arange(0.02, 1.0, 0.06)], mw(0.012, 0.005)), '#6a5038', sh=0.2)
    for x in (0.70, 0.88):
        thin(cv, lines([((x, 0.62), (x + 0.02, 0.48))], mw(0.010, 0.004)), '#5a4a3a', sh=0.1)
    s = 0.76
    P = person(cv, 0.40, 0.96, s, d=1, pose='hold', wang=84, coat='#8a7a4a', legs='#6a5a3a', skin=SKINS[4], head='none', belt='#5a4a32')
    hat(cv, 'adrian', P, s, 1, col='#5a6048')
    hx, hy = P['a1'][1]
    butt, muz = (hx - 0.01, hy + 0.16), (hx + 0.04, hy - 0.36)
    gun(cv, butt, muz, 0.034, stock='#6a4424')
    pole_head(cv, muz, along(butt, muz, 1.3), 'bayonet', w=0.006, head='#d8dce2')


@unit('country', 'atomic', tod='day', ground='#7a6a4a', clouds=0.4)
def hz_lafayette_escadrille(cv):
    for (x, y, r) in ((0.20, 0.86, 0.06), (0.52, 0.90, 0.05), (0.80, 0.84, 0.07)):
        S(cv, ell(x, y, r, r * 0.35), '#4a3a2a', bv=0.006, gl=0.1, sh=0, depth=-1)
    fighter(cv, 0.50, 0.46, 0.80, d=1, ang=14, kind='biplane', col='#b8bcc0', roundel=('#1e3a8a', '#ffffff', '#c81e1e'), pilot='#5a3a22')


@unit('city', 'atomic', tod='day', ground='#8a8478')
def hz_international_brigades(cv):
    for x in (0.08, 0.30, 0.72):
        S(cv, rect(x - 0.10, 0.20, x + 0.10, 0.66), '#a89a88', bv=0.01, sh=0.25)
        for y in (0.30, 0.46):
            D(cv, poly([(x - 0.05, y), (x + 0.05, y), (x + 0.05, y + 0.08), (x - 0.05, y + 0.08)]), '#2a2a30')
            cv.over('#8a9aa8', poly([(x - 0.05, y), (x + 0.01, y), (x - 0.03, y + 0.05)]) * 0.6)
    for i in range(3):
        for j in range(5):
            S(cv, rrect(0.32 + j * 0.13 + (0.06 if i % 2 else 0), 0.86 - 0.07 * i - 0.06, 0.44 + j * 0.13 + (0.06 if i % 2 else 0), 0.86 - 0.07 * i, 0.015),
              ('#8a8478', '#c8b88a', '#9a9488')[(i + j) % 3], bv=0.01, gl=0.2, sh=0.3)
    s = 0.70
    P = person(cv, 0.30, 0.93, s, d=1, pose='aim', wang=82, coat='#4a4a5a', legs='#3a4a7a', skin=SKINS[1], head='beret', headc='#1a1a22')
    hx, hy = P['a1'][1]
    gun(cv, (hx - 0.12, hy + 0.01), (hx + 0.36, hy - 0.01), 0.032, stock='#6a4424')


@unit('forest', 'atomic', tod='day', ground='#3a6a2a')
def hz_chindits(cv):
    cv.over('#2a5a2a', band(0.0, 0.70) * 0.5)
    for x in (0.06, 0.92):
        S(cv, rect(x - 0.03, 0.0, x + 0.03, 0.82), '#5a4a32', bv=0.008, sh=0.3)
    S(cv, poly([(0.54, 0.62), (0.96, 0.58), (0.98, 0.61), (0.56, 0.65)]), '#c8ccc0', bv=0.006, gl=0.4, sh=0.3)
    st = HLEGS['walk']
    A = horse(cv, 0.66, 0.92, 0.36, d=1, col='#6a5440', kind='mule', legs='walk', head='high')
    sx, sy = A['back']
    S(cv, union(rrect(sx - 0.10, sy - 0.10, sx + 0.06, sy + 0.04, 0.02), rrect(sx - 0.06, sy - 0.16, sx + 0.04, sy - 0.08, 0.02)), '#6a6a3a', bv=0.01, gl=0.3, sh=0.3)
    s = 0.70
    P = person(cv, 0.32, 0.93, s, d=1, pose='walk', coat='#3a5a32', legs='#3a5a32', skin=SKINS[1], head='none', weapon_='rifle', belt='#5a4a2a')
    hat(cv, 'slouch', P, s, 1, col='#5a5a3a', col2=True)
    hx, hy = P['a2'][1]
    thin(cv, line([(hx, hy), A['mouth']], mw(0.008, 0.003)), '#5a3a1a', sh=0)


@unit('country', 'atomic', tod='night', ground='#2a3020')
def hz_night_witches(cv):
    S(cv, ell(0.20, 0.18, 0.06), '#fff6d8', bv=0.01, gl=0.5, sh=0, ol=0.2)
    cv.glow(ell(0.20, 0.18, 0.06), '#fff6d8', 0.06, 0.7)
    for x0, a in ((0.70, 0.30), (0.92, -0.2)):
        cv.add('#d8e4ff', blur(poly([(x0, 0.92), (x0 + a - 0.02, 0.0), (x0 + a + 0.04, 0.0)]), 0.012) * 0.18)
    fighter(cv, 0.50, 0.50, 0.78, d=1, ang=-6, kind='biplane', col='#3a5a32', starc='#d81e1e', pilot='#4a2e1a')


@unit('mountain', 'atomic', tod='day', ground='#6a9a4a', clouds=0.6)
def hz_flying_tigers(cv):
    for k in range(3):
        S(cv, poly([(-0.02, 0.80 + 0.06 * k), (0.40, 0.76 + 0.06 * k), (1.02, 0.78 + 0.06 * k), (1.02, 0.81 + 0.06 * k), (-0.02, 0.83 + 0.06 * k)]), '#5a8a3a', bv=0.004, gl=0.1, sh=0.15)
    cv.over('#7ab0d0', poly([(0.30, 1.02), (0.46, 0.76), (0.52, 0.76), (0.50, 1.02)]) * 0.8)
    fighter(cv, 0.50, 0.44, 0.84, d=1, ang=-10, col='#8a7a52', camo='#4a5a32', under='#c8ccc0', shark=True)


@unit('desert', 'atomic', tod='noon')
def hz_desert_rats(cv):
    cv.over('#e0c890', blur(ell(0.20, 0.70, 0.3, 0.12), 0.04) * 0.6)
    tank(cv, 0.52, 0.90, 0.80, d=1, col='#d0b47a')
    hx, hy = 0.48, 0.52
    S(cv, ell(hx, hy, 0.03, 0.034), SKINS[1], bv=0.008, gl=0.2, sh=0.1)
    S(cv, ell(hx - 0.005, hy - 0.022, 0.034, 0.016), '#1a1a20', bv=0.006, gl=0.3, sh=0)
    S(cv, rect(hx - 0.04, hy + 0.03, hx + 0.04, hy + 0.06), '#c8b07a', bv=0.004, sh=0)


@unit('country', 'atomic', tod='day', ground='#6a9a48', clouds=0.7)
def hz_no_303_squadron(cv):
    cv.over('#4a7a3a', lines([((x, 0.74), (x + 0.1, 1.0)) for x in np.arange(-0.1, 1.0, 0.16)] + [((0.0, 0.82), (1.0, 0.80)), ((0.0, 0.92), (1.0, 0.90))], mw(0.010, 0.004)) * 0.6)
    fighter(cv, 0.50, 0.42, 0.84, d=1, ang=-22, col='#7a6a42', camo='#4a5a32', under='#b8c0b0', roundel=('#1e2a6a', '#ffffff', '#c81e1e'), chequer=True)


@unit('mountain', 'atomic', tod='day', clouds=0.2)
def hz_tuskegee_airmen(cv):
    cv.fill(vgrad('#1a3a8a', '#6a9ad8', 0.0, 0.8))
    K.mountains(cv, 0.98, '#e8eef6', n=5, height=0.24)
    for (x, y) in ((0.16, 0.74), (0.32, 0.80)):
        S(cv, union(rect(x - 0.06, y - 0.008, x + 0.06, y + 0.008), rect(x - 0.012, y - 0.03, x + 0.012, y + 0.03)), '#4a5260', bv=0.002, gl=0.4, sh=0.1)
        cv.add('#ffffff', line([(x - 0.06, y), (x - 0.30, y + 0.02)], mw(0.008, 0.003)) * 0.5)
    cv.add('#ffffff', line([(0.10, 0.40), (0.30, 0.38)], mw(0.012, 0.005)) * 0.5)
    fighter(cv, 0.56, 0.38, 0.80, d=1, ang=4, col='#c8ccd2', nose='#c81e1e', tail='#c81e1e')


if __name__ == '__main__':
    run('icons_r11_um', ICONS, 'r11_um', procs=4)
