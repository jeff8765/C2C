"""Round 11 "Grandeur" - unit buttons of batch UD (Atomic and Information land units, 25 units).

    python icons_r11_ud.py [ids] [--procs 4]      -> art/out/r11_ud/icon, big, sheets, lint

Painter r11-art-u2.  Craft motifs come from icons_r11_ur; this module adds land vehicles (tracks, wheels, trucks,
cars, helicopters), extra figure poses (kneel, crouch, prone, run) and small held kit (binoculars, radio, tablet).
Kit candidates: tracked() / wheeled_box() / car() / helicopter(), POSES_X.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r11_ur import (hull, at, box, gun, foam, trail, missile, heads, lattice, plan, oblique, plan_hull,   # noqa: F401
                          plan_box, cloudbank, farshore, kingpost)
import kit_scenery as KS

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)

OLIVE, TAN, WOODLAND, DESERT, NAVYSUIT = '#5a6238', '#c8aa72', '#56603a', '#b89a68', '#22252c'

# ===================================================================================== extra poses (body units)
POSES_X = {
    'kneel': dict(h=(0.07, 0.66), n=(0.05, 0.56), p=(-0.02, 0.30), l1=[(0.17, 0.30), (0.19, 0.0)], l2=[(0.02, 0.03), (-0.20, 0.03)],
                  a1=[(0.14, 0.44), (0.26, 0.48)], a2=[(0.12, 0.44), (0.22, 0.50)]),
    'kneel_aim': dict(h=(0.09, 0.66), n=(0.06, 0.56), p=(-0.02, 0.30), l1=[(0.17, 0.30), (0.19, 0.0)], l2=[(0.02, 0.03), (-0.20, 0.03)],
                      a1=[(0.16, 0.54), (0.28, 0.58)], a2=[(0.14, 0.52), (0.24, 0.58)]),
    'crouch': dict(h=(0.14, 0.62), n=(0.10, 0.53), p=(-0.04, 0.34), l1=[(0.14, 0.26), (0.12, 0.0)], l2=[(-0.02, 0.18), (-0.14, 0.0)],
                   a1=[(0.18, 0.40), (0.28, 0.36)], a2=[(0.14, 0.42), (0.24, 0.40)]),
    'prone': dict(h=(0.46, 0.13), n=(0.36, 0.10), p=(0.0, 0.08), l1=[(-0.24, 0.06), (-0.48, 0.04)], l2=[(-0.22, 0.09), (-0.46, 0.09)],
                  a1=[(0.42, 0.03), (0.54, 0.08)], a2=[(0.40, 0.03), (0.50, 0.07)]),
    'run': dict(h=(0.10, 0.90), n=(0.07, 0.78), p=(0.0, 0.46), l1=[(0.16, 0.30), (0.26, 0.10)], l2=[(-0.08, 0.24), (-0.22, 0.12)],
                a1=[(0.12, 0.62), (0.24, 0.68)], a2=[(0.10, 0.60), (0.20, 0.64)]),
    'throw': dict(h=(-0.02, 0.92), n=(-0.02, 0.80), p=(0.0, 0.46), l1=[(0.08, 0.25), (0.14, 0.0)], l2=[(-0.06, 0.23), (-0.14, 0.0)],
                  a1=[(0.08, 0.90), (0.14, 1.04)], a2=[(0.08, 0.64), (0.16, 0.62)]),
    'point': dict(h=(0.02, 0.92), n=(0.01, 0.80), p=(0.0, 0.46), l1=[(0.03, 0.24), (0.05, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                  a1=[(0.16, 0.80), (0.30, 0.90)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
    'lean': dict(h=(-0.04, 0.92), n=(-0.03, 0.80), p=(0.02, 0.46), l1=[(0.10, 0.24), (0.18, 0.0)], l2=[(0.06, 0.24), (0.12, 0.0)],
                 a1=[(0.08, 0.62), (0.16, 0.58)], a2=[(-0.08, 0.60), (-0.12, 0.46)]),
}


def guy(cv, cx, base, s, d=1, pose='stand', coat=WOODLAND, legs=None, head='helmet', headc=None, vest=None, weapon_=None, skin=None, belt=None):
    """a person in one of the kit poses or POSES_X"""
    p = POSES_X.get(pose, pose) if isinstance(pose, str) else pose
    return person(cv, cx, base, s, d=d, pose=p, coat=coat, legs=legs if legs is not None else darken(coat, 0.15), head=head, headc=headc, armour=vest,
                  weapon_=weapon_, skin=skin, belt=belt, wang=None if isinstance(p, str) else 0)


def rifle_at(cv, P, s, d, ang=0.0, L=0.62, col='#2a2a2e', stock='#3a3a30'):
    """a modern rifle held at the near hand, pointing ang deg above the horizontal toward d"""
    hx, hy = P['a1'][1]
    a = math.radians(ang)
    ux, uy = d * math.cos(a), -math.sin(a)
    butt = (hx - ux * s * 0.20, hy - uy * s * 0.20 + s * 0.01)
    muz = (hx + ux * s * L * 0.62, hy + uy * s * L * 0.62)
    S(cv, taper([butt, (hx, hy)], s * 0.05, s * 0.035), stock, bv=0.004, gl=0.4, sh=0.25)
    S(cv, line([(hx, hy), muz], s * 0.03), col, bv=0.004, gl=0.5, sh=0.25)
    D(cv, rect(hx + min(0, ux) * s * 0.06 + ux * s * 0.02 - s * 0.02, hy + s * 0.01, hx + ux * s * 0.06 + s * 0.02, hy + s * 0.07), col)
    cv.shape(ell(hx, hy, s * 0.04), SKINS[1], bevel=s * 0.02, shadow=0.1, outline=0.5, ow=0.005)


def binoculars(cv, x, y, s, col='#2a2a2e'):
    S(cv, union(rrect(x - s * 0.5, y - s * 0.3, x - s * 0.05, y + s * 0.3, s * 0.12), rrect(x + s * 0.05, y - s * 0.3, x + s * 0.5, y + s * 0.3, s * 0.12),
                rect(x - s * 0.1, y - s * 0.1, x + s * 0.1, y + s * 0.1)), col, bv=0.004, gl=0.6, sh=0.2)


def screen(cv, x0, y0, x1, y1, glow='#7af0c0', body='#1e2226'):
    S(cv, rrect(x0, y0, x1, y1, 0.008), body, bv=0.004, gl=0.5, sh=0.2)
    m = rect(x0 + 0.008, y0 + 0.008, x1 - 0.008, y1 - 0.008)
    cv.over(glow, m * 0.85)
    cv.glow(m, glow, 0.03, 0.5)


def med_sign(cv, x, y, r, field='#f4f2ec', ink='#2a5a3a'):
    """art fix pass: a NEUTRAL medical sign (never a cross - the red cross on white is a protected emblem): a plate with
    a hospital bed pictogram (headboard, mattress, pillow, legs) in dark green"""
    S(cv, rect(x - r, y - r, x + r, y + r), field, bv=0.004, gl=0.3, sh=0.1, ol=0.4)
    bed = union(rect(x - r * 0.72, y - r * 0.55, x - r * 0.56, y + r * 0.55),            # headboard
                rect(x - r * 0.72, y + r * 0.02, x + r * 0.72, y + r * 0.26),             # mattress
                rect(x + r * 0.56, y + r * 0.02, x + r * 0.72, y + r * 0.55),             # foot post
                ell(x - r * 0.32, y - r * 0.10, r * 0.18, r * 0.11))                       # pillow / patient's head
    D(cv, bed, ink, ol=0.1)


def ruin(cv, x0, x1, base, h, col='#a8a090', holes=True, seed=0):
    """a broken wall: jagged top, window holes"""
    xs = np.linspace(x0, x1, 9)
    tops = [base - h * (0.55 + 0.45 * abs(math.sin(i * 2.3 + seed))) for i in range(len(xs))]
    pts = list(zip(xs, tops)) + [(x1, base), (x0, base)]
    m = poly(pts)
    S(cv, m, vgrad(lighten(col, 0.08), darken(col, 0.2), base - h, base), bv=0.008, gl=0.15, sh=0.3)
    if holes:
        w = (x1 - x0) / 5.0
        for k in (1, 3):
            D(cv, m * rect(x0 + w * k, base - h * 0.55, x0 + w * (k + 0.7), base - h * 0.25), '#2a2622', depth=-1)
    return m


def rubble(cv, x0, x1, base, col='#9a9284', n=7):
    rng = cv.rng
    for k in range(n):
        x = x0 + (x1 - x0) * (k + rng.random() * 0.6) / n
        r = 0.02 + 0.025 * rng.random()
        S(cv, regpoly(x, base - r * 0.4, r, 5, rng.random()), darken(col, 0.15 * rng.random()), bv=0.006, gl=0.2, sh=0.25)


# ===================================================================================== land vehicles
def tracked(cv, x0, x1, base, th, col, wheels=6, skirt=True):
    """running gear: a track loop between x0 and x1 of height th standing on base, with road wheels"""
    S(cv, rrect(x0, base - th, x1, base, th * 0.48), '#2e2c28', bv=0.012, gl=0.15, sh=0.45)
    r = th * 0.32
    for k in range(wheels):
        x = x0 + th * 0.5 + (x1 - x0 - th) * k / max(1, wheels - 1)
        S(cv, ell(x, base - th * 0.42, r), '#5a564e', bv=r * 0.4, gl=0.3, sh=0, ol=0.4)
        D(cv, ell(x, base - th * 0.42, r * 0.35), '#2a2824')
    if skirt:
        S(cv, rect(x0 + th * 0.2, base - th * 1.02, x1 - th * 0.2, base - th * 0.62), darken(col, 0.08), bv=0.008, gl=0.2, sh=0.2)


def tyre(cv, x, y, r):
    S(cv, ell(x, y, r), '#1e1e20', bv=r * 0.35, gl=0.3, sh=0.3)
    D(cv, ell(x, y, r * 0.5), '#6a6a66')
    D(cv, ell(x, y, r * 0.18), '#2a2a2a')


def car(cv, x0, x1, base, h, col, kind='sedan50', d=1, glass='#2a3644'):
    """a car in side view from x0 to x1 (front toward d): sedan50 (1950s, long bonnet, tail fins) | limo (modern, long) |
    ambulance (box body, cab) | suv"""
    L = x1 - x0
    fx = x1 if d > 0 else x0
    bx = x0 if d > 0 else x1

    def X(t):
        return bx + d * L * t
    wr = h * 0.30
    if kind in ('sedan50', 'limo'):
        body = poly([(X(0.0), base - h * 0.30), (X(0.0), base - h * 0.62), (X(0.08 if kind == 'sedan50' else 0.02), base - h * (0.72 if kind == 'sedan50' else 0.62)),
                     (X(0.70), base - h * 0.62), (X(1.0), base - h * 0.55), (X(1.0), base - h * 0.30), (X(0.98), base - h * 0.18), (X(0.02), base - h * 0.18)])
        cab = poly([(X(0.22), base - h * 0.60), (X(0.30), base - h), (X(0.58 if kind == 'sedan50' else 0.68), base - h), (X(0.72 if kind == 'sedan50' else 0.78), base - h * 0.60)])
        S(cv, union(body, cab), vgrad(lighten(col, 0.25), darken(col, 0.2), base - h, base), bv=0.014, gl=0.8, sh=0.4)
        for a, b in ((0.26, 0.44), (0.47, 0.56 if kind == 'sedan50' else 0.66)):
            D(cv, poly([(X(a + 0.01), base - h * 0.63), (X(a + 0.04), base - h * 0.93), (X(b - 0.01), base - h * 0.93), (X(b + 0.02), base - h * 0.63)]), glass, gl=0.8)
        D(cv, rect(min(X(0.02), X(0.98)), base - h * 0.44, max(X(0.02), X(0.98)), base - h * 0.40), '#d8dce0' if kind == 'sedan50' else '#3a3a40', gl=0.9)
        tyre(cv, X(0.20), base - wr, wr)
        tyre(cv, X(0.80), base - wr, wr)
    elif kind == 'ambulance':
        S(cv, rrect(min(X(0.0), X(0.66)), base - h, max(X(0.0), X(0.66)), base - h * 0.2, 0.008), col, bv=0.01, gl=0.4, sh=0.35)
        S(cv, poly([(X(0.66), base - h * 0.2), (X(0.66), base - h * 0.78), (X(0.84), base - h * 0.78), (X(1.0), base - h * 0.48), (X(1.0), base - h * 0.2)]), darken(col, 0.05), bv=0.01, gl=0.4, sh=0.3)
        D(cv, poly([(X(0.70), base - h * 0.72), (X(0.82), base - h * 0.72), (X(0.92), base - h * 0.52), (X(0.70), base - h * 0.52)]), glass)
        tyre(cv, X(0.18), base - wr, wr)
        tyre(cv, X(0.80), base - wr, wr)
    elif kind == 'suv':
        S(cv, poly([(X(0.0), base - h * 0.2), (X(0.0), base - h * 0.95), (X(0.62), base - h * 0.95), (X(0.78), base - h * 0.55), (X(1.0), base - h * 0.5), (X(1.0), base - h * 0.2)]),
          col, bv=0.012, gl=0.4, sh=0.35)
        D(cv, poly([(X(0.40), base - h * 0.88), (X(0.60), base - h * 0.88), (X(0.72), base - h * 0.6), (X(0.40), base - h * 0.6)]), glass)
        tyre(cv, X(0.20), base - wr, wr * 1.1)
        tyre(cv, X(0.80), base - wr, wr * 1.1)


def helicopter(cv, cx, cy, s, d=1, col='#2a3a6a', kind='utility', rotor=True, skids=True):
    """a helicopter in side view, cabin centred (cx, cy), s = length: kind utility (cabin + boom) | bubble (glass bubble,
    open lattice boom)"""
    if kind == 'bubble':
        thin(cv, line([(cx - d * s * 0.05, cy), (cx - d * s * 0.55, cy - s * 0.04)], mw(0.014, 0.006)), col, sh=0.2)
        cv.over('#e8e8e0', lines([((cx - d * s * (0.1 + 0.08 * k), cy - s * 0.02), (cx - d * s * (0.14 + 0.08 * k), cy + s * 0.02)) for k in range(5)], mw(0.005, 0.002)) * 0.6)
        S(cv, rect(cx - s * 0.08, cy - s * 0.02, cx + s * 0.08, cy + s * 0.08), col, bv=0.006, gl=0.3, sh=0.25)
        S(cv, ell(cx + d * s * 0.08, cy - s * 0.02, s * 0.16, s * 0.14), '#cfe8f4', bv=0.02, gl=0.9, sh=0.2, ol=0.5)
        S(cv, ell(cx - d * s * 0.55, cy - s * 0.05, s * 0.05), '#3a3a3a', bv=0.004, sh=0)
        top = cy - s * 0.17
        mx = cx
    else:
        body = union(ell(cx, cy, s * 0.26, s * 0.13), poly([(cx - d * s * 0.1, cy - s * 0.08), (cx - d * s * 0.6, cy - s * 0.05), (cx - d * s * 0.6, cy - s * 0.01), (cx - d * s * 0.1, cy + s * 0.08)]))
        S(cv, body, vgrad(lighten(col, 0.25), darken(col, 0.25), cy - s * 0.13, cy + s * 0.13), bv=0.016, gl=0.7, sh=0.35)
        D(cv, ell(cx + d * s * 0.14, cy - s * 0.03, s * 0.1, s * 0.07) * band(-1, cy + s * 0.02), '#1e2a36', gl=0.8)
        S(cv, poly([(cx - d * s * 0.56, cy - s * 0.04), (cx - d * s * 0.62, cy - s * 0.18), (cx - d * s * 0.66, cy - s * 0.18), (cx - d * s * 0.62, cy - s * 0.02)]), darken(col, 0.1), bv=0.004, sh=0.1)
        S(cv, ell(cx - d * s * 0.63, cy - s * 0.06, s * 0.05), '#3a3a3a', bv=0.004, sh=0)
        S(cv, rrect(cx - s * 0.08, cy - s * 0.18, cx + s * 0.08, cy - s * 0.11, s * 0.03), darken(col, 0.1), bv=0.006, gl=0.5, sh=0.1)
        top = cy - s * 0.19
        mx = cx
    if skids:
        thin(cv, lines([((cx - s * 0.18, cy + s * 0.22), (cx + s * 0.2, cy + s * 0.22)), ((cx - s * 0.1, cy + s * 0.1), (cx - s * 0.12, cy + s * 0.22)), ((cx + s * 0.1, cy + s * 0.1), (cx + s * 0.12, cy + s * 0.22))], mw(0.01, 0.004)), '#2a2a2e', sh=0.2)
    thin(cv, line([(mx, top + s * 0.02), (mx, top - s * 0.02)], mw(0.012, 0.005)), '#2a2a2e', sh=0)
    if rotor:
        cv.over('#1e1e22', ell(mx, top - s * 0.025, s * 0.62, s * 0.022) * 0.75)
    return top


def sandbags(cv, x0, x1, base, rows=3, col='#b8a070'):
    for r in range(rows):
        y = base - r * 0.045
        off = 0.03 if r % 2 else 0.0
        for x in np.arange(x0 + off, x1 - 0.02, 0.07):
            S(cv, rrect(x, y - 0.048, x + 0.068, y, 0.02), col if (r + int(x * 30)) % 3 else darken(col, 0.08), bv=0.012, gl=0.2, sh=0.25, ol=0.5)


def birch(cv, x, base, h):
    thin(cv, line([(x, base), (x, base - h)], mw(0.022, 0.009)), '#ece8e0', sh=0.2)
    cv.over('#2a2a2a', lines([((x - 0.008, base - h * k), (x + 0.006, base - h * k)) for k in (0.2, 0.4, 0.55, 0.75)], mw(0.006, 0.0025)) * 0.8)
    S(cv, union(ell(x, base - h * 0.85, 0.07, 0.10), ell(x - 0.04, base - h * 0.7, 0.05, 0.07), ell(x + 0.04, base - h * 0.72, 0.05, 0.07)), '#7aa04a', bv=0.02, gl=0.2, sh=0.2)


# ===================================================================================== UD scenes
@unit('country', 'atomic', tod='day', ground='#a89a62', clouds=0.3)
def hz_mobile_surgical_hospital(cv):
    def tent(x, base, w, h, col='#6a7044'):
        m = poly([(x - w / 2, base), (x - w / 2, base - h * 0.45), (x - w * 0.3, base - h), (x + w * 0.3, base - h), (x + w / 2, base - h * 0.45), (x + w / 2, base)])
        S(cv, m, vgrad(lighten(col, 0.12), darken(col, 0.2), base - h, base), bv=0.012, gl=0.2, sh=0.35)
        D(cv, rect(x - w * 0.08, base - h * 0.38, x + w * 0.08, base), '#2a2a1e', depth=-1)
    tent(0.18, 0.66, 0.26, 0.18, '#5e6440')
    tent(0.52, 0.64, 0.50, 0.30)
    med_sign(cv, 0.52, 0.47, 0.07)
    car(cv, 0.70, 0.98, 0.74, 0.16, '#eeece4', kind='ambulance', d=-1)
    med_sign(cv, 0.86, 0.66, 0.03)
    cv.over('#e8d8a8', blur(ell(0.42, 0.88, 0.30, 0.05), 0.02) * 0.6)                   # dust under the landing helicopter
    helicopter(cv, 0.40, 0.76, 0.48, d=1, col='#5a6238', kind='bubble', skids=True)


@unit('desert', 'information', tod='day', clouds=0.2)
def hz_forward_surgical_team(cv):
    sh_m = union(ell(0.68, 0.70, 0.30, 0.24) * band(-1, 0.72), rect(0.38, 0.62, 0.98, 0.72))
    S(cv, sh_m, vgrad('#d8c08a', '#9a8458', 0.46, 0.72), bv=0.03, gl=0.3, sh=0.35)         # the inflatable shelter
    cv.over('#7a6840', lines([((0.48 + 0.1 * k, 0.50 + 0.01 * abs(k - 2)), (0.46 + 0.1 * k, 0.72)) for k in range(5)], mw(0.01, 0.004)) * sh_m * 0.7)
    D(cv, union(rect(0.42, 0.58, 0.56, 0.72), ell(0.49, 0.58, 0.07, 0.04)), '#2a2418', depth=-1)
    screen(cv, 0.45, 0.60, 0.53, 0.66, '#8ae8ff')
    med_sign(cv, 0.76, 0.56, 0.05)
    for x0, pr in ((0.08, 1), (0.30, 1)):
        pass
    S(cv, rrect(0.12, 0.71, 0.38, 0.75, 0.015), '#4a5a3a', bv=0.006, gl=0.3, sh=0.3)       # the stretcher
    S(cv, ell(0.20, 0.705, 0.08, 0.025), '#c8d8e8', bv=0.008, gl=0.3, sh=0)
    for x in (0.10, 0.38):                                                                   # two bearers (two more behind)
        guy(cv, x + 0.04, 0.95, 0.40, d=1, pose='walk', coat=DESERT, head='helmet', headc='#a08a5a', vest='#8a7448')
    for x in (0.06, 0.34):
        heads(cv, [(x, 0.58)], 0.07, '#8a7448')
    car(cv, 0.70, 0.98, 0.92, 0.14, '#a89060', kind='suv', d=-1)


@unit('town', 'atomic', tod='day', ground='#8a8470')
def hz_body_armored_infantry(cv):
    ruin(cv, -0.02, 0.40, 0.72, 0.36, '#b0a490', seed=1)
    ruin(cv, 0.58, 1.02, 0.70, 0.30, '#a09684', seed=4)
    rubble(cv, 0.0, 1.0, 0.90)
    for x, s, base in ((0.70, 0.44, 0.84), (0.18, 0.46, 0.88), (0.44, 0.60, 0.97)):
        P = guy(cv, x, base, s, d=1, pose='aim', coat=WOODLAND, head='helmet', headc='#4a5032', vest='#3e4630')
        rifle_at(cv, P, s, 1, ang=2)


@unit('desert', 'information', tod='day', horizon=0.80)
def hz_anti_materiel_snipers(cv):
    S(cv, poly([(XMIN, 0.66), (0.2, 0.62), (0.5, 0.63), (0.8, 0.60), (XMAX, 0.62), (XMAX, 1.1), (XMIN, 1.1)]), vgrad('#a8865a', '#5a4430', 0.60, 1.0), bv=0.01, gl=0.15, sh=0.3)   # the ridge
    for x, y, r in ((0.10, 0.82, 0.07), (0.88, 0.84, 0.08), (0.50, 0.92, 0.06)):
        S(cv, regpoly(x, y, r, 6, 0.3), '#8a6e48', bv=0.01, gl=0.2, sh=0.3)
    P2 = guy(cv, 0.90, 0.55, 0.50, d=-1, pose='prone', coat='#7a6a48', head='hood', headc='#6a5a3a')     # the spotter
    binoculars(cv, P2['h'][0] - 0.06, P2['h'][1] - 0.005, 0.065)
    P = guy(cv, 0.72, 0.645, 0.74, d=-1, pose='prone', coat='#8a7650', head='hood', headc='#7a6844')    # the sniper on the crest
    S(cv, poly([(0.40, 0.56), (0.72, 0.55), (0.92, 0.60), (0.96, 0.645), (0.42, 0.645)]), '#7a6a44', bv=0.02, gl=0.1, sh=0.1, ol=0.35)   # the ghillie drape
    hx, hy = P['a1'][1]
    S(cv, line([(hx + 0.12, hy - 0.005), (0.04, hy - 0.05)], mw(0.03, 0.012)), '#26262a', bv=0.004, gl=0.5, sh=0.25)   # the long barrel
    S(cv, rrect(hx - 0.03, hy - 0.035, hx + 0.20, hy + 0.025, 0.012), '#34342e', bv=0.006, gl=0.4, sh=0.25)
    S(cv, rect(0.02, hy - 0.075, 0.08, hy - 0.025), '#1e1e22', bv=0.004, gl=0.5, sh=0.15)       # the big muzzle brake
    S(cv, rrect(hx + 0.01, hy - 0.085, hx + 0.15, hy - 0.05, 0.014), '#1a1a1c', bv=0.004, gl=0.6, sh=0.1)   # scope
    thin(cv, lines([((0.22, hy - 0.03), (0.17, 0.65)), ((0.22, hy - 0.03), (0.27, 0.65))], mw(0.014, 0.006)), '#26262a', sh=0.1)


@unit('mountain', 'information', tod='day', clouds=0.2)
def hz_combat_controllers(cv):
    trail(cv, [(0.98, 0.10), (0.50, 0.18), (0.10, 0.24)], 0.008, 0.03, '#ffffff', 0.7, 0.008)
    plan(cv, [(0.5, 0), (-0.1, 0.5), (-0.3, 0.4), (-0.2, 0), (-0.3, -0.4), (-0.1, -0.5)], 0.99, 0.095, 0.05, 172, '#d8dce2', sh=0)
    S(cv, poly([(XMIN, 0.78), (0.3, 0.70), (0.7, 0.72), (XMAX, 0.66), (XMAX, 1.1), (XMIN, 1.1)]), vgrad('#8a8a7a', '#4a4a3e', 0.66, 1.0), bv=0.01, gl=0.15, sh=0.35)
    # the designator on its tripod, aimed down-valley to the left
    tx, ty = 0.30, 0.74
    thin(cv, lines([((tx, ty - 0.08), (tx - 0.06, ty + 0.02)), ((tx, ty - 0.08), (tx + 0.05, ty + 0.02)), ((tx, ty - 0.08), (tx + 0.0, ty + 0.03))], mw(0.01, 0.004)), '#2a2a2a', sh=0.2)
    S(cv, rrect(tx - 0.08, ty - 0.14, tx + 0.06, ty - 0.08, 0.01), '#4a4e44', bv=0.006, gl=0.5, sh=0.25)
    S(cv, ell(tx - 0.085, ty - 0.11, 0.015, 0.028), '#5ac8ff', bv=0.004, gl=0.9, sh=0, ol=0.5)
    P = guy(cv, 0.40, 0.84, 0.42, d=-1, pose='kneel_aim', coat='#6a5a44', legs='#4a4a3a', head='cap', headc='#3a3a32')
    P2 = guy(cv, 0.72, 0.80, 0.42, d=-1, pose='kneel', coat='#5a6248', legs='#6a5a40', head='helmet', headc='#5a5a42', vest='#4a4a36')
    hx, hy = P2['h']
    S(cv, rrect(hx - 0.004, hy - 0.01, hx + 0.03, hy + 0.04, 0.008), '#1e1e1e', bv=0.004, gl=0.5, sh=0.1)   # handset at the ear
    S(cv, rrect(0.78, 0.60, 0.86, 0.72, 0.01), '#3a3e30', bv=0.006, gl=0.3, sh=0.25)        # radio pack
    thin(cv, line([(0.84, 0.60), (0.88, 0.44)], mw(0.008, 0.003)), '#2a2a2a', sh=0)


@unit('country', 'atomic', tod='day', ground='#7a8a4a', clouds=0.3)
def hz_grenade_launcher_team(cv):
    for x, y in ((0.14, 0.62), (0.26, 0.60), (0.20, 0.57)):
        puffs(cv, [(x, y, 0.03)], '#c8c4b8', a=0.75)
    S(cv, poly([(XMIN, 0.68), (0.2, 0.62), (0.4, 0.66), (XMAX, 0.70), (XMAX, 0.74), (XMIN, 0.74)]), '#6a7a40', bv=0.01, sh=0.1)
    heads(cv, [(0.60, 0.70), (0.82, 0.71)], 0.20, '#4a5032')
    for x in (0.60, 0.82):
        S(cv, ell(x, 0.585, 0.045, 0.03) * band(-1, 0.595), '#4a5032', bv=0.008, gl=0.5, sh=0.1)
    gx, gy = 0.48, 0.64                                                                         # the launcher on its tripod
    thin(cv, lines([((gx, gy + 0.02), (gx - 0.08, gy + 0.10)), ((gx, gy + 0.02), (gx + 0.08, gy + 0.10))], mw(0.012, 0.005)), '#2a2a2a', sh=0.2)
    S(cv, rrect(gx - 0.08, gy - 0.05, gx + 0.08, gy + 0.03, 0.012), '#1e1e22', bv=0.008, gl=0.5, sh=0.3)
    S(cv, line([(gx - 0.06, gy - 0.02), (gx - 0.24, gy - 0.04)], mw(0.026, 0.011)), '#1a1a1e', bv=0.004, gl=0.6, sh=0.2)
    S(cv, rect(gx - 0.25, gy - 0.06, gx - 0.21, gy - 0.02), '#1a1a1e', bv=0.004, sh=0)
    belt = bez((gx + 0.06, gy - 0.0), (gx + 0.16, gy + 0.12), (gx + 0.30, gy + 0.06), 9)
    for x, y in belt:                                                                           # the belt of fat grenades
        S(cv, ell(x, y, 0.016, 0.022), '#8a8a4a', bv=0.006, gl=0.6, sh=0.1)
    sandbags(cv, 0.02, 0.98, 0.98, rows=4)


@unit('town', 'information', tod='day', ground='#8a8676')
def hz_thermobaric_rocket_team(cv):
    S(cv, union(rect(0.62, 0.16, 1.02, 0.92), poly([(0.62, 0.16), (0.72, 0.10), (0.80, 0.18), (0.90, 0.08), (1.02, 0.12), (1.02, 0.2)])), vgrad('#c0bcb2', '#8a8680', 0.1, 0.92), bv=0.01, gl=0.15, sh=0.35)   # concrete corner
    D(cv, rect(0.74, 0.30, 0.90, 0.46), '#2a2826', depth=-1)
    thin(cv, lines([((0.66, 0.20), (0.70, 0.30)), ((0.92, 0.50), (0.96, 0.62))], mw(0.008, 0.003)), '#5a5650', sh=0)
    rubble(cv, 0.0, 0.6, 0.92, '#a8a498', 5)
    P2 = guy(cv, 0.74, 0.92, 0.50, d=-1, pose='stand', coat='#6a7048', head='helmet', headc='#5a6040', vest='#4a5034')
    for k in (0, 1):                                                                             # spare tubes on his back
        S(cv, rot(rrect(0.78 + 0.03 * k, 0.40, 0.81 + 0.03 * k, 0.74, 0.01), -8, 0.8, 0.57), '#5a6a3a', bv=0.006, gl=0.4, sh=0.2)
    P = guy(cv, 0.42, 0.94, 0.54, d=-1, pose='kneel', coat='#6a7048', head='helmet', headc='#5a6040', vest='#4a5034')
    sx, sy = P['n'][0], P['n'][1] - 0.01
    tube = [(sx + 0.20, sy + 0.02), (sx - 0.30, sy - 0.03)]
    S(cv, line(tube, mw(0.05, 0.02)), '#5e6a3a', bv=0.01, gl=0.5, sh=0.3)
    D(cv, union(rect(sx - 0.31, sy - 0.06, sx - 0.27, sy + 0.0), rect(sx + 0.17, sy - 0.01, sx + 0.21, sy + 0.05)), '#3a4424')
    S(cv, rect(sx - 0.08, sy - 0.07, sx - 0.02, sy - 0.03), '#2a2a2a', bv=0.003, gl=0.5, sh=0.1)


@unit('meadow', 'information', tod='day', clouds=0.3)
def hz_loitering_munition_team(cv):
    trail(cv, [(0.42, 0.72), (0.56, 0.48), (0.70, 0.30)], 0.03, 0.01, '#f2f2ee', 0.7, 0.01)
    plan(cv, [(0.5, 0), (0.0, 0.05), (-0.02, 0.48), (-0.10, 0.48), (-0.12, 0.05), (-0.40, 0.04), (-0.46, 0.20), (-0.50, 0.20), (-0.48, 0), (-0.50, -0.20), (-0.46, -0.20), (-0.40, -0.04), (-0.12, -0.05), (-0.10, -0.48), (-0.02, -0.48), (0.0, -0.05)],
         0.74, 0.26, 0.22, 50, '#7a8270')
    S(cv, rot(rrect(0.34, 0.70, 0.52, 0.75, 0.02), 40, 0.43, 0.74), '#4a5236', bv=0.008, gl=0.5, sh=0.3)   # the launch tube
    thin(cv, lines([((0.40, 0.78), (0.36, 0.86)), ((0.44, 0.78), (0.48, 0.86))], mw(0.01, 0.004)), '#2a2a2a', sh=0.1)
    guy(cv, 0.24, 0.92, 0.46, d=1, pose='crouch', coat='#5a6440', head='helmet', headc='#4a5432', vest='#424a30')
    P = guy(cv, 0.76, 0.94, 0.52, d=-1, pose='hold', coat='#5a6440', head='helmet', headc='#4a5432', vest='#424a30')
    hx, hy = P['a1'][1]
    screen(cv, hx - 0.07, hy - 0.06, hx + 0.01, hy + 0.0, '#9ae8b0')
    grass(cv, 0.80, 1.0, '#8aa04a', n=40, h=0.10, w=mw(0.01, 0.004))


@unit('forest', 'information', tod='day', ground='#6a8a48')
def hz_mobile_point_defence(cv):
    for x, h in ((0.06, 0.50), (0.16, 0.42), (0.90, 0.48)):
        birch(cv, x, 0.74, h)
    col = '#5a6a44'
    tracked(cv, 0.12, 0.86, 0.90, 0.11, col, wheels=6)
    S(cv, poly([(0.08, 0.80), (0.16, 0.72), (0.86, 0.72), (0.92, 0.80)]), col, bv=0.012, gl=0.3, sh=0.3)
    S(cv, poly([(0.34, 0.72), (0.36, 0.60), (0.66, 0.60), (0.70, 0.72)]), lighten(col, 0.05), bv=0.012, gl=0.35, sh=0.3)   # turret
    for k in (-1, 1):                                                                           # missile boxes either side
        x = 0.50 + k * 0.19
        S(cv, rrect(x - 0.05, 0.56, x + 0.05, 0.64, 0.01), '#4a5636', bv=0.006, gl=0.4, sh=0.25)
        D(cv, union(ell(x + 0.035, 0.585, 0.008), ell(x + 0.035, 0.615, 0.008)), '#1a1a1a')
    for dy in (0.0, 0.025):                                                                    # twin cannon
        S(cv, line([(0.62, 0.64 - dy), (0.92, 0.56 - dy)], mw(0.014, 0.006)), '#2a2e28', bv=0.004, gl=0.5, sh=0.2)
    thin(cv, line([(0.50, 0.60), (0.50, 0.46)], mw(0.012, 0.005)), '#3a4030', sh=0.2)
    S(cv, ell(0.50, 0.38, 0.14, 0.09), '#c8ccc4', bv=0.02, gl=0.7, sh=0.35)                  # the round radar dish
    D(cv, ell(0.50, 0.38, 0.10, 0.06), '#9aa098')
    S(cv, ell(0.50, 0.38, 0.02), '#4a4e44', bv=0.004, sh=0)


@unit('desert', 'information', tod='noon', ground='#c8aa72')
def hz_mine_protected_vehicle(cv):
    cv.over('#d8c090', poly([(0.3, 0.72), (0.7, 0.72), (1.1, 1.0), (-0.1, 1.0)]) * 0.6)      # the dusty road
    puffs(cv, [(0.10, 0.82, 0.07), (0.02, 0.78, 0.06)], '#e8d4a8', a=0.7)
    col = '#c4a46a'
    for x in (0.30, 0.74):
        tyre(cv, x, 0.84, 0.085)
    S(cv, poly([(0.16, 0.74), (0.46, 0.86), (0.58, 0.86), (0.90, 0.74), (0.90, 0.70), (0.16, 0.70)]), darken(col, 0.15), bv=0.01, gl=0.3, sh=0.3)   # V-shaped belly
    S(cv, poly([(0.14, 0.72), (0.14, 0.34), (0.66, 0.34), (0.70, 0.46), (0.92, 0.50), (0.92, 0.72)]), vgrad(lighten(col, 0.15), darken(col, 0.15), 0.34, 0.72), bv=0.014, gl=0.35, sh=0.4)
    for x0 in (0.22, 0.40):
        D(cv, rect(x0, 0.40, x0 + 0.10, 0.48), '#2a3238', gl=0.6)
    D(cv, poly([(0.68, 0.48), (0.88, 0.52), (0.88, 0.56), (0.68, 0.56)]), '#2a3238', gl=0.6)
    D(cv, rect(0.16, 0.58, 0.90, 0.60), darken(col, 0.25))
    S(cv, rrect(0.30, 0.26, 0.48, 0.34, 0.01), darken(col, 0.05), bv=0.008, gl=0.4, sh=0.25)  # roof turret
    S(cv, line([(0.46, 0.29), (0.62, 0.28)], mw(0.014, 0.006)), '#2a2a2a', bv=0.004, gl=0.5, sh=0.2)
    for x in (0.30, 0.74):
        tyre(cv, x, 0.84, 0.085)


@unit('coast', 'information', tod='day', water='#3a7a9a', ground='#e4cc94', clouds=0.3)
def hz_air_cushion_assault_craft(cv):
    puffs(cv, [(0.12, 0.72, 0.08), (0.24, 0.78, 0.07), (0.80, 0.80, 0.07), (0.66, 0.82, 0.06)], '#f4f8f8', a=0.85)
    S(cv, poly([(0.06, 0.72), (0.94, 0.70), (0.96, 0.82), (0.08, 0.84)]), '#1e1e20', bv=0.02, gl=0.3, sh=0.35)   # the black skirt
    S(cv, poly([(0.06, 0.66), (0.94, 0.64), (0.94, 0.72), (0.06, 0.74)]), '#8a949e', bv=0.008, gl=0.35, sh=0.2)   # the deck edge
    S(cv, rect(0.62, 0.46, 0.80, 0.65), '#9aa4ae', bv=0.008, gl=0.3, sh=0.25)                # the side structure / cabin
    D(cv, rect(0.66, 0.49, 0.76, 0.53), '#1e2a36')
    tracked(cv, 0.24, 0.52, 0.65, 0.05, '#6a6e4a', wheels=5, skirt=False)                    # the tank on the open deck
    S(cv, poly([(0.24, 0.61), (0.28, 0.56), (0.52, 0.56), (0.54, 0.61)]), '#6a6e4a', bv=0.008, gl=0.3, sh=0.2)
    S(cv, rrect(0.32, 0.51, 0.46, 0.56, 0.01), '#6a6e4a', bv=0.008, gl=0.3, sh=0.2)
    S(cv, line([(0.46, 0.53), (0.62, 0.52)], mw(0.014, 0.006)), '#4a4e34', bv=0.004, sh=0.1)
    for x in (0.10, 0.22):                                                                      # two big ducted propellers at the rear
        S(cv, ring(x, 0.48, 0.07, 0.15, 0.025), '#9aa4ae', bv=0.008, gl=0.5, sh=0.3)
        cv.over('#3a3e44', ell(x, 0.48, 0.05, 0.13) * 0.6)
        S(cv, rect(x - 0.005, 0.40, x + 0.005, 0.56), '#2a2a2a', bv=0.002, sh=0)
    puffs(cv, [(0.92, 0.86, 0.06), (0.50, 0.88, 0.07), (0.30, 0.86, 0.05)], '#ffffff', a=0.7)


@unit('country', 'information', tod='day', ground='#8a9a58', clouds=0.3)
def hz_drone_recon_team(cv):
    car(cv, 0.52, 1.02, 0.84, 0.22, '#5a6440', kind='suv', d=1)
    cv.over('#3a4428', ells([(0.62, 0.70, 0.04, 0.02), (0.80, 0.74, 0.05, 0.02), (0.92, 0.70, 0.03, 0.02)]) * 0.7)
    P = guy(cv, 0.30, 0.94, 0.56, d=1, pose='throw', coat='#5e6844', head='helmet', headc='#4a5432', vest='#424a30')
    hx, hy = P['a1'][1]
    plan(cv, [(0.5, 0), (0.05, 0.03), (0.0, 0.50), (-0.06, 0.50), (-0.10, 0.03), (-0.40, 0.03), (-0.44, 0.15), (-0.50, 0.15), (-0.48, 0), (-0.50, -0.15), (-0.44, -0.15), (-0.40, -0.03), (-0.10, -0.03), (-0.06, -0.50), (0.0, -0.50), (0.05, -0.03)],
         hx + 0.06, hy - 0.06, 0.34, 20, '#9aa0a6')
    P2 = guy(cv, 0.62, 0.95, 0.48, d=-1, pose='hold', coat='#5e6844', head='cap', headc='#3a4228')
    x2, y2 = P2['a1'][1]
    S(cv, rrect(x2 - 0.06, y2 - 0.03, x2 + 0.02, y2 + 0.03, 0.01), '#2a2c2e', bv=0.006, gl=0.5, sh=0.2)
    thin(cv, line([(x2 - 0.05, y2 - 0.03), (x2 - 0.07, y2 - 0.08)], mw(0.008, 0.003)), '#2a2a2a', sh=0)


@unit('hall', 'information')
def hz_avionics_technicians(cv):
    cv.mul(band(-1, 2), 0.85)
    jet = poly([(-0.05, 0.10), (0.70, 0.12), (0.98, 0.26), (0.70, 0.36), (-0.05, 0.34)])          # the fighter's belly overhead
    S(cv, jet, vgrad('#aab2ba', '#5a626a', 0.10, 0.36), bv=0.02, gl=0.5, sh=0.4)
    D(cv, rect(0.28, 0.30, 0.50, 0.36), '#1e2226', depth=-1)                                 # the open avionics bay
    cv.over('#d8a040', lines([((0.30, 0.33), (0.48, 0.33)), ((0.33, 0.31), (0.36, 0.35))], mw(0.006, 0.0025)) * 0.8)
    S(cv, poly([(0.50, 0.36), (0.60, 0.48), (0.62, 0.46), (0.53, 0.36)]), '#8a929a', bv=0.004, gl=0.4, sh=0.2)   # bay door
    for x in (0.12, 0.80):
        thin(cv, line([(x, 0.34), (x, 0.70)], mw(0.016, 0.006)), '#3a3e44', sh=0.3)
        tyre(cv, x, 0.72, 0.05)
    P = guy(cv, 0.40, 0.86, 0.48, d=1, pose='kneel', coat='#2a4a8a', legs='#24427a', head='cap', headc='#2a3a6a')
    hx, hy = P['a1'][1]
    S(cv, rrect(hx - 0.03, hy - 0.05, hx + 0.04, hy + 0.0, 0.006), '#3a6a3a', bv=0.004, gl=0.5, sh=0.2)   # the module
    D(cv, rect(hx - 0.02, hy - 0.04, hx + 0.03, hy - 0.035), '#d8b040')
    S(cv, rect(0.64, 0.76, 0.92, 0.88), '#c8302a', bv=0.01, gl=0.4, sh=0.35)                  # toolbox
    S(cv, poly([(0.66, 0.76), (0.88, 0.76), (0.86, 0.74), (0.68, 0.74)]), '#3a3a40', bv=0.004, sh=0.1)
    S(cv, poly([(0.68, 0.74), (0.72, 0.62), (0.88, 0.62), (0.86, 0.74)]), '#2a2c30', bv=0.006, gl=0.5, sh=0.2)   # laptop
    cv.over('#7ac0ff', poly([(0.70, 0.73), (0.735, 0.635), (0.865, 0.635), (0.845, 0.73)]) * 0.85)
    cv.over('#ffffff', lines([((0.73, 0.66), (0.80, 0.66)), ((0.76, 0.66), (0.76, 0.71)), ((0.76, 0.71), (0.84, 0.71))], mw(0.005, 0.002)) * 0.7)


@unit('city', 'information', tod='day')
def hz_close_protection_detail(cv):
    car(cv, -0.02, 0.84, 0.84, 0.26, '#141418', kind='limo', d=-1)
    for x, base, s, d in ((0.88, 0.90, 0.60, -1), (0.48, 0.98, 0.50, 1), (0.16, 0.98, 0.48, 1)):
        P = guy(cv, x, base, s, d=d, pose='walk' if x < 0.7 else 'stand', coat=NAVYSUIT, legs='#1a1c22', head='hair', headc='#2a2018')
        hx, hy = P['h']
        D(cv, rect(hx - s * 0.04 + d * s * 0.03, hy - s * 0.02, hx + s * 0.06 * d + s * 0.02, hy + s * 0.012), '#0a0a0a')   # dark glasses
        D(cv, rect(P['n'][0] - s * 0.02, P['n'][1] + s * 0.02, P['n'][0] + s * 0.02, P['n'][1] + s * 0.18), '#f2f2ee')       # shirt front
        thin(cv, line([(hx - d * s * 0.05, hy + s * 0.02), (hx - d * s * 0.07, hy + s * 0.12)], mw(0.006, 0.0025)), '#e8e8e8', sh=0, ol=0.2)   # earpiece cord


@unit('town', 'information', tod='day', ground='#a8a088')
def hz_exoskeleton_guard(cv):
    S(cv, rect(XMIN, 0.30, XMAX, 0.74), '#e4dcc8', bv=0.006, sh=0.2)                        # the palace front
    for x in np.arange(-0.2, 1.3, 0.12):
        S(cv, rect(x - 0.025, 0.32, x + 0.025, 0.72), '#f0e8d6', bv=0.008, gl=0.3, sh=0.25)
    S(cv, rect(XMIN, 0.26, XMAX, 0.32), '#d8cfb8', bv=0.006, sh=0.2)
    S(cv, union(rect(0.36, 0.40, 0.64, 0.80), ell(0.5, 0.40, 0.14, 0.08)), '#2a2a2e', bv=0.006, sh=0.3)   # the iron gate
    cv.over('#c8a040', lines([((0.38 + 0.04 * k, 0.36), (0.38 + 0.04 * k, 0.80)) for k in range(7)], mw(0.008, 0.003)) * union(rect(0.36, 0.40, 0.64, 0.80), ell(0.5, 0.40, 0.14, 0.08)))
    for x in (0.22, 0.78):
        P = guy(cv, x, 0.94, 0.60, d=1 if x < 0.5 else -1, pose='hold', coat='#26282c', legs='#1e2024', head='helmet', headc='#1a1c20', vest='#34363c')
        d = 1 if x < 0.5 else -1
        S(cv, rrect(x - d * 0.12 - 0.03, 0.50, x - d * 0.12 + 0.03, 0.66, 0.01), '#3a3e44', bv=0.006, gl=0.5, sh=0.2)   # power pack
        for k in (-0.03, 0.03):                                                                   # leg struts
            thin(cv, line([(x + k, 0.70), (x + k + 0.01, 0.92)], mw(0.012, 0.005)), '#8a9098', sh=0.1)
        hx, hy = P['h']
        D(cv, rect(hx - 0.03 + d * 0.01, hy - 0.01, hx + 0.03 + d * 0.01, hy + 0.012), '#5ac8ff')
        S(cv, line([(x - 0.10, 0.66), (x + 0.12, 0.52)], mw(0.022, 0.009)), '#1e1e22', bv=0.004, gl=0.5, sh=0.2)


@unit('city', 'atomic', tod='dusk')
def hz_case_officers(cv):
    cv.over('#d8c8c0', band(-1, 2) * 0.35)                                                     # mist
    S(cv, rrect(0.30, 0.52, 1.10, 0.68, 0.02), '#8a3a2a', bv=0.01, gl=0.3, sh=0.2)          # the tram behind the trees
    for x in np.arange(0.36, 1.05, 0.09):
        D(cv, rect(x, 0.55, x + 0.06, 0.60), '#f0d890')
    thin(cv, line([(0.30, 0.48), (1.1, 0.48)], mw(0.006, 0.0025)), '#3a3a3a', sh=0)
    cv.over('#c8b8b0', band(-1, 2) * 0.25)
    for x in (0.12, 0.86):                                                                      # bare trees
        thin(cv, union(line([(x, 0.90), (x, 0.30)], mw(0.02, 0.008)), line([(x, 0.50), (x - 0.10, 0.30)], mw(0.012, 0.005)), line([(x, 0.44), (x + 0.10, 0.26)], mw(0.012, 0.005))), '#2a2622', sh=0.1)
    S(cv, rect(0.40, 0.76, 0.84, 0.80), '#6a4a2a', bv=0.006, gl=0.3, sh=0.3)                # the bench
    S(cv, rect(0.40, 0.68, 0.84, 0.71), '#6a4a2a', bv=0.006, gl=0.3, sh=0.2)
    thin(cv, lines([((0.44, 0.80), (0.44, 0.88)), ((0.80, 0.80), (0.80, 0.88))], mw(0.012, 0.005)), '#2a2a2a', sh=0.2)
    P = guy(cv, 0.40, 0.92, 0.62, d=1, pose='crouch', coat='#6a6a6a', legs='#3a3a3e', head='hair', headc='#2a2420')
    hx, hy = P['h']
    S(cv, union(ell(hx, hy - 0.04, 0.06, 0.02), ell(hx, hy - 0.055, 0.035, 0.03) * band(-1, hy - 0.04)), '#3a3a3e', bv=0.006, gl=0.3, sh=0.1)   # the hat
    ax, ay = P['a1'][1]
    S(cv, rect(ax, ay - 0.01, ax + 0.07, ay + 0.035), '#c8a878', bv=0.004, gl=0.3, sh=0.2)   # the package


@unit('night', 'information', ground='#3a3a40')
def hz_racketeers(cv):
    S(cv, rect(XMIN, 0.20, XMAX, 0.76), '#3a2a2a', bv=0.006, sh=0.2)                        # the bar front
    D(cv, rect(0.56, 0.40, 0.90, 0.70), '#c87a3a')
    cv.glow(rect(0.56, 0.40, 0.90, 0.70), '#ffb060', 0.04, 0.5)
    sign = union(line([(0.18, 0.26), (0.30, 0.26), (0.24, 0.34), (0.18, 0.26)], mw(0.012, 0.005)), line([(0.24, 0.34), (0.24, 0.42)], mw(0.012, 0.005)),
                 line([(0.20, 0.42), (0.28, 0.42)], mw(0.012, 0.005)))                         # neon: a cocktail glass
    cv.glow(sign, '#ff3a8a', 0.04, 1.0)
    cv.over('#ffd0e8', sign)
    neon2 = arc(0.72, 0.30, 0.10, 0.05, 180, 360, mw(0.012, 0.005))
    cv.glow(neon2, '#3ae8ff', 0.04, 1.0)
    cv.over('#d0faff', neon2)
    car(cv, 0.02, 0.98, 0.94, 0.30, '#141416', kind='sedan50', d=1)
    for x, d in ((0.30, 1), (0.66, -1)):
        P = guy(cv, x, 0.84, 0.50, d=d, pose='lean' if x < 0.5 else 'hold', coat='#2e2a30', legs='#1e1c22', head='hair', headc='#1a1618')
        hx, hy = P['h']
        S(cv, union(ell(hx, hy - 0.035, 0.05, 0.016), ell(hx, hy - 0.05, 0.03, 0.026) * band(-1, hy - 0.035)), '#2a2628', bv=0.004, gl=0.3, sh=0.1)
        if d < 0:
            ax, ay = P['a1'][1]
            S(cv, rrect(ax - 0.035, ay - 0.02, ax + 0.005, ay + 0.015, 0.006), '#7aa86a', bv=0.004, gl=0.3, sh=0.1)   # the roll of notes


@unit('town', 'atomic', tod='day', ground='#8a8470')
def hz_combat_engineer_vehicle(cv):
    ruin(cv, 0.50, 1.04, 0.70, 0.40, '#a8a090', seed=2)
    col = '#5a6236'
    tracked(cv, 0.30, 0.94, 0.90, 0.12, col, wheels=6)
    S(cv, poly([(0.26, 0.78), (0.34, 0.66), (0.92, 0.66), (0.96, 0.78)]), col, bv=0.012, gl=0.3, sh=0.3)
    S(cv, poly([(0.50, 0.66), (0.52, 0.56), (0.78, 0.56), (0.82, 0.66)]), lighten(col, 0.05), bv=0.012, gl=0.3, sh=0.3)
    thin(cv, lines([((0.56, 0.56), (0.86, 0.46)), ((0.86, 0.46), (0.94, 0.56))], mw(0.022, 0.009)), '#4a5230', sh=0.25)   # folded crane arm
    S(cv, line([(0.34, 0.74), (0.18, 0.80)], mw(0.024, 0.01)), '#3a3e28', bv=0.004, sh=0.2)
    S(cv, poly([(0.06, 0.64), (0.14, 0.62), (0.16, 0.92), (0.06, 0.94)]), '#6a6a3e', bv=0.012, gl=0.4, sh=0.35)   # the dozer blade
    for x, y, r in ((0.04, 0.88, 0.035), (0.0, 0.82, 0.03), (0.06, 0.80, 0.025)):
        S(cv, regpoly(x, y, r, 5, 0.5), '#a8a294', bv=0.006, gl=0.2, sh=0.25)
    rubble(cv, 0.0, 0.3, 0.97, '#a8a294', 4)


@unit('steppe', 'information', tod='dawn', ground='#c8a450', clouds=0.2)
def hz_anti_poaching_rangers(cv):
    S(cv, union(line([(0.82, 0.66), (0.80, 0.44)], mw(0.018, 0.007)), line([(0.80, 0.50), (0.70, 0.42)], mw(0.012, 0.005)), line([(0.81, 0.48), (0.92, 0.40)], mw(0.012, 0.005))), '#3a2a1e', bv=0.004, sh=0)
    KS.acacia(cv, 0.81, 0.68, 0.36, '#5a6a30', '#3a2a1e')
    for x, u in ((0.30, 0.20), (0.48, 0.16), (0.60, 0.13)):                                  # the elephant herd
        elephant(cv, x, 0.70, u, d=1, col='#7a7672')
    cv.over('#e8a868', band(0.55, 0.72) * 0.18)
    for x, d, s in ((0.30, 1, 0.56), (0.62, 1, 0.52)):
        P = guy(cv, x, 0.96, s, d=d, pose='walk', coat='#5a6034', legs='#4a5030', head='cap', headc='#4a5030')
        nx, ny = P['n']
        S(cv, line([(nx - 0.06, ny + 0.20), (nx + 0.03, ny - 0.04)], mw(0.016, 0.006)), '#2a2a2a', bv=0.004, gl=0.4, sh=0.2)   # slung rifle
    grass(cv, 0.78, 1.0, '#d8b050', n=46, h=0.14, w=mw(0.01, 0.004))


@unit('coast', 'information', tod='day', water='#3a7aa0', ground='#d8c490', horizon=0.48, clouds=0.3)
def hz_expeditionary_marines(cv):
    H = hull(cv, 0.40, 0.98, 0.475, 0.05, '#8a949e', bow='raked', grad=False)                # the assault ship offshore
    S(cv, rect(0.40, H['Y'](0.5) - 0.01, 0.98, H['Y'](0.5) + 0.002), '#9aa2aa', bv=0.003, sh=0.1)
    S(cv, rect(0.62, H['Y'](0.5) - 0.05, 0.70, H['Y'](0.5) - 0.01), '#a8b0b8', bv=0.003, sh=0.1)
    for x in (0.48, 0.84):
        cv.over('#4a5a3a', ell(x, H['Y'](0.5) - 0.016, 0.02, 0.008))
    cv.over(vgrad('#5ab0c8', '#2a7a9a', 0.50, 0.80), band(0.50, 0.80))                        # surf over the beach
    cv.add('#ffffff', lines([((x, 0.60 + 0.05 * (i % 3)), (x + 0.1, 0.60 + 0.05 * (i % 3))) for i, x in enumerate(np.arange(-0.1, 1.1, 0.13))], mw(0.01, 0.004)) * 0.5)
    S(cv, poly([(0.10, 0.70), (0.18, 0.56), (0.62, 0.56), (0.66, 0.70)]), '#a89a6a', bv=0.012, gl=0.3, sh=0.3)   # the amphibious vehicle
    S(cv, rrect(0.40, 0.50, 0.52, 0.56, 0.01), '#a89a6a', bv=0.008, gl=0.3, sh=0.2)
    S(cv, line([(0.50, 0.52), (0.60, 0.50)], mw(0.012, 0.005)), '#3a3a30', bv=0.004, sh=0.1)
    D(cv, rect(0.20, 0.60, 0.60, 0.62), '#7a6e4a')
    cv.over('#ffffff', blur(rect(0.08, 0.69, 0.68, 0.72), 0.01) * 0.7)
    for x, s in ((0.36, 0.40), (0.60, 0.46), (0.84, 0.50)):
        P = guy(cv, x, 0.96, s, d=1, pose='walk', coat=DESERT, legs='#9a8458', head='helmet', headc='#a08a5a', vest='#7a6a44')
        rifle_at(cv, P, s, 1, ang=20, L=0.5)
    cv.over(vgrad('#4aa0c0', '#2a6a8a', 0.86, 1.0), band(0.88, 1.05) * 0.75)                 # the water at their knees
    cv.add('#ffffff', blur(band(0.875, 0.89), 0.006) * 0.6)


@unit('meadow', 'information', tod='day', ground='#9aa05a', clouds=0.3)
def hz_tiltrotor_assault_infantry(cv):
    puffs(cv, [(0.12, 0.84, 0.08), (0.90, 0.84, 0.08), (0.50, 0.86, 0.06)], '#d8cca0', a=0.6)
    body = union(rrect(0.20, 0.44, 0.88, 0.66, 0.08), poly([(0.86, 0.46), (0.98, 0.54), (0.88, 0.64)]))
    S(cv, poly([(0.06, 0.62), (0.22, 0.48), (0.24, 0.66)]), '#7a8490', bv=0.008, gl=0.3, sh=0.3)   # the lowered rear ramp
    S(cv, body, vgrad('#a8b0b8', '#5e6670', 0.44, 0.66), bv=0.02, gl=0.6, sh=0.35)
    D(cv, poly([(0.88, 0.48), (0.95, 0.53), (0.88, 0.54)]), '#1e2a36')
    D(cv, rect(0.24, 0.50, 0.30, 0.60), '#1e2226', depth=-1)
    S(cv, poly([(0.18, 0.46), (0.26, 0.30), (0.30, 0.30), (0.28, 0.46)]), '#8a929c', bv=0.008, gl=0.4, sh=0.25)   # tail fin
    S(cv, rect(0.40, 0.40, 0.78, 0.44), '#8a929c', bv=0.006, gl=0.4, sh=0.25)                # the wing
    for x in (0.40, 0.78):                                                                       # nacelles and rotors pointing up
        S(cv, rrect(x - 0.03, 0.26, x + 0.03, 0.44, 0.02), '#7a828c', bv=0.008, gl=0.5, sh=0.3)
        cv.over('#2a2a2e', ell(x, 0.25, 0.22, 0.018) * 0.7)
    for x in (0.36, 0.62):
        tyre(cv, x, 0.70, 0.035)
    for x, s in ((0.10, 0.36), (0.30, 0.40)):
        P = guy(cv, x, 0.92 if x > 0.2 else 0.86, s, d=-1, pose='run', coat='#5a6440', head='helmet', headc='#4a5432', vest='#424a30')
        rifle_at(cv, P, s, -1, ang=10, L=0.5)


@unit('steppe', 'information', tod='day', ground='#a0985a', clouds=0.2)
def hz_autoloading_howitzer(cv):
    col = '#6a6e48'
    tracked(cv, 0.06, 0.70, 0.88, 0.11, col, wheels=6)
    S(cv, poly([(0.02, 0.78), (0.08, 0.66), (0.72, 0.66), (0.74, 0.78)]), col, bv=0.012, gl=0.3, sh=0.3)
    S(cv, poly([(0.10, 0.66), (0.12, 0.46), (0.52, 0.46), (0.58, 0.66)]), lighten(col, 0.05), bv=0.014, gl=0.35, sh=0.35)   # the big turret
    D(cv, rect(0.16, 0.52, 0.24, 0.58), '#2a2a22')
    br = [(0.50, 0.52), (0.86, 0.20)]
    S(cv, line(br, mw(0.028, 0.011)), '#4a4e36', bv=0.006, gl=0.5, sh=0.3)                  # the long barrel raised high
    S(cv, rot(rect(0.83, 0.19, 0.90, 0.24), 41, 0.86, 0.215), '#3a3e2a', bv=0.004, gl=0.4, sh=0.1)
    cv.glow(ell(0.92, 0.15, 0.05), '#ffb040', 0.06, 1.0)
    cv.over('#fff0b0', star(0.92, 0.15, 0.07, 7, 0.4))
    puffs(cv, [(0.96, 0.10, 0.06), (1.02, 0.18, 0.07), (0.88, 0.08, 0.05)], '#d8d4c8', a=0.85)
    for x, y in ((0.80, 0.90), (0.86, 0.92), (0.92, 0.89)):
        S(cv, rot(rrect(x - 0.025, y - 0.01, x + 0.025, y + 0.01, 0.008), 20, x, y), '#c89a4a', bv=0.004, gl=0.7, sh=0.2)


@unit('interior', 'information')
def hz_incident_response_team(cv):
    cv.mul(band(-1, 2), 0.35)
    for r in range(2):                                                                           # the wall of screens
        for c in range(3):
            x0, y0 = 0.06 + c * 0.30, 0.08 + r * 0.24
            screen(cv, x0, y0, x0 + 0.28, y0 + 0.22, '#0e2a4a', body='#16181c')
            pts = [(x0 + 0.05 + 0.18 * ((k * 7 + c) % 5) / 4.0, y0 + 0.05 + 0.12 * ((k * 3 + r) % 4) / 3.0) for k in range(6)]
            cv.over('#5ac8ff', lines([(pts[k], pts[(k + 2) % 6]) for k in range(6)], mw(0.006, 0.0025)) * 0.7)
            for k, (x, y) in enumerate(pts):
                glowdot(cv, x, y, 0.008, '#ff3a2a' if (k + c + r) % 4 == 0 else '#7ae8ff', 0.8)
    cv.add('#3a8ac8', blur(band(0.55, 0.95), 0.05) * 0.2)
    S(cv, rect(-0.1, 0.80, 1.1, 0.84), '#3a3a40', bv=0.006, sh=0.3)                          # the desk
    for x in (0.18, 0.80):
        P = guy(cv, x, 1.10, 0.52, d=1, pose='stand', coat='#e8e8e4', legs='#3a3a40', head='hair', headc='#2a2018')
    P = guy(cv, 0.50, 0.96, 0.62, d=1, pose='point', coat='#f0f0ec', legs='#2a2a30', head='hair', headc='#3a2a1e')
    D(cv, rect(P['n'][0] - 0.01, P['n'][1] + 0.02, P['n'][0] + 0.01, P['n'][1] + 0.16), '#3a4a8a')


@unit('interior', 'atomic')
def hz_tunnel_boring_crew(cv):
    cv.fill(rgrad(0.5, 0.42, 0.7, '#8a8478', '#2a2824'))
    for k in range(8):                                                                           # the concrete ring segments
        a0 = k * 45
        cv.over('#4a4640', arc(0.5, 0.42, 0.62, 0.62, a0, a0 + 2, mw(0.012, 0.005)) * 0.8)
    cv.over('#6a645a', ring(0.5, 0.42, 0.50, 0.50, mw(0.01, 0.004)) * 0.6)
    whl = ell(0.5, 0.42, 0.40)                                                                   # the cutting wheel
    S(cv, whl, rgrad(0.42, 0.32, 0.5, '#c8a040', '#6a5020'), bv=0.03, gl=0.5, sh=0.4)
    for k in range(6):
        a = math.radians(k * 60 + 15)
        S(cv, line([(0.5, 0.42), (0.5 + 0.38 * math.cos(a), 0.42 + 0.38 * math.sin(a))], mw(0.04, 0.016)), '#8a6a2a', bv=0.008, gl=0.4, sh=0.2)
    for k in range(18):
        a, r = math.radians(k * 41), 0.12 + 0.26 * ((k * 7) % 9) / 8.0
        S(cv, ell(0.5 + r * math.cos(a), 0.42 + r * math.sin(a), 0.018), '#d8dcdc', bv=0.006, gl=0.7, sh=0.15)
    S(cv, ell(0.5, 0.42, 0.07), '#5a4a2a', bv=0.02, gl=0.5, sh=0.2)
    S(cv, band(0.82, 1.1), '#6a645a', bv=0.006, sh=0.3)
    for x, d, c in ((0.26, 1, '#e8702a'), (0.72, -1, '#f08030')):
        guy(cv, x, 0.98, 0.50, d=d, pose='stand' if x < 0.5 else 'hold', coat=c, legs=darken(c, 0.2), head='hardhat', headc='#f2f2ee')


@unit('city', 'information', tod='night')
def hz_police_air_support_unit(cv):
    m = Z()
    for i, x in enumerate(np.arange(-0.02, 1.04, 0.13)):                                         # rooftops below
        h = 0.18 + 0.12 * ((i * 5) % 3) / 2.0
        m = union(m, rect(x, 1.0 - h, x + 0.12, 1.02))
    cv.over('#1a1e2a', m)
    for i, x in enumerate(np.arange(0.0, 1.0, 0.045)):
        if (i * 7) % 3:
            cv.over('#e8c870', rect(x, 0.88 + 0.03 * (i % 3), x + 0.015, 0.895 + 0.03 * (i % 3)) * m)
    beam = poly([(0.56, 0.48), (0.34, 1.02), (0.78, 1.02)])
    cv.add('#fff6d0', blur(beam, 0.02) * 0.35)
    cv.add('#fff6d0', blur(ell(0.56, 0.96, 0.20, 0.05), 0.02) * 0.4)
    helicopter(cv, 0.48, 0.38, 0.64, d=1, col='#1e2e5a', kind='utility', skids=True)
    S(cv, ell(0.62, 0.48, 0.035), '#3a3e44', bv=0.008, gl=0.6, sh=0.2)                       # the ball camera under the nose
    D(cv, ell(0.635, 0.485, 0.014), '#7ac8ff')
    glowdot(cv, 0.56, 0.47, 0.016, '#fffbe8', 1.0)
    glowdot(cv, 0.20, 0.34, 0.008, '#ff3a3a', 0.9)


if __name__ == '__main__':
    run('icons_r11_ud', ICONS, 'r11_ud')
