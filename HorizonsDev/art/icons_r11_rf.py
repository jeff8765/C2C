"""Round 11 "Grandeur" - thread RF, the Forum: assemblies, pamphlets, petitions, parties and deliberation, from the
Comitium to a chamber for the unborn (14 buildings, 5 of them World / National Wonders with splashes).

    python icons_r11_rf.py [ids] [--procs 4]                                -> art/out/r11_rf/icon, big, sheets, lint
    $env:PAINT_MODE='splash'; python icons_r11_rf.py; Remove-Item Env:PAINT_MODE     -> the 5 splashes

Painter r11-art-b1, 2026-11-28. Wonders hand-drawn as themselves; no text anywhere (pamphlets and petitions carry
ruled lines only), no flag on Tynwald (its Tynwald Day canopy instead). The Polling Institute starts from the r11kit
sample scene. figure() is copied from icons_r11_wm (never imported).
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
    'write': dict(h=(0.06, 0.88), n=(0.04, 0.77), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                  a1=[(0.14, 0.60), (0.26, 0.52)], a2=[(0.12, 0.62), (0.22, 0.54)]),
    'point': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                  a1=[(0.16, 0.76), (0.32, 0.84)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
    'look': dict(h=(-0.02, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                 a1=[(0.06, 0.62), (0.08, 0.47)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
    'climb': dict(h=(0.05, 0.92), n=(0.03, 0.80), p=(0.0, 0.46), l1=[(0.12, 0.30), (0.16, 0.12)], l2=[(-0.04, 0.23), (-0.10, 0.0)],
                  a1=[(0.04, 0.62), (0.06, 0.48)], a2=[(-0.04, 0.62), (-0.06, 0.48)]),
    'carry': dict(h=(0.02, 0.92), n=(0.01, 0.80), p=(0.0, 0.46), l1=[(0.08, 0.25), (0.13, 0.0)], l2=[(-0.04, 0.23), (-0.10, 0.02)],
                  a1=[(0.12, 0.62), (0.20, 0.58)], a2=[(0.08, 0.64), (0.16, 0.60)]),
}
HATM_KINDS = ('top', 'boater', 'bowler', 'wig', 'toque', 'basin', 'bonnet', 'long', 'bun', 'coif', 'veil', 'skull', 'futou', 'tonsure')


def figure(cv, cx, base, s, d=1, pose='stand', coat='#7a3a2a', legs=None, robe=None, skin=None, hat='hair', hatc=None, armc=None, sh=0.2):
    """A person (copied from icons_r11_wm.figure): round-8 hats, extra poses, robe = a long robe to the feet;
    hat may be a function hat(P) that draws custom headgear."""
    J = dict(MORE_POSES.get(pose) or POSES.get(pose)) if isinstance(pose, str) else dict(pose)
    P, T = pz(cx, base, s, d, **J)
    skin = SKINS[1] if skin is None else skin
    hx, hy = P['h']
    hr = s * 0.077
    back, top = (hat_m(hx, hy, hr, hat, d) if (isinstance(hat, str) and hat in HATM_KINDS) else (None, None))
    hc = (HATC.get(hat, '#2a1e16') if isinstance(hat, str) else '#2a1e16') if hatc is None else hatc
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


def toga(cv, x, base, s, d=1, pose='climb', stripe='#7a1a4a'):
    """A senator in a white toga with a purple border."""
    P = figure(cv, x, base, s, d=d, pose=pose, coat='#f4f2ea', robe='#f2efe6', hat='hair', hatc='#3a2a1e')
    n_, p_ = P['n'], P['p']
    D(cv, line([(n_[0] - d * s * 0.08, n_[1] + s * 0.02), (p_[0] + d * s * 0.10, p_[1] + s * 0.10)], s * 0.035), stripe)
    return P


# ===================================================================================== thread motifs
def hand_press(cv, cx, base, s, wood='#7a5030', iron='#2a2a2e'):
    """A wooden common press (s = height): two cheeks, head and winter, the screw and platen, a long iron bar, the
    carriage with tympan and frisket."""
    x0, x1 = cx - s * 0.22, cx + s * 0.22
    for x in (x0, x1):
        S(cv, rect(x - s * 0.05, base - s, x + s * 0.05, base), vgrad(lighten(wood, 0.1), darken(wood, 0.3), base - s, base), bv=0.01, gl=0.3, sh=0.4)
    S(cv, rect(x0 - s * 0.07, base - s * 1.0, x1 + s * 0.07, base - s * 0.86), wood, bv=0.01, gl=0.3, sh=0.35)      # the head
    S(cv, rect(x0, base - s * 0.62, x1, base - s * 0.54), darken(wood, 0.1), bv=0.008, gl=0.3, sh=0.3)            # the till
    S(cv, rect(cx - s * 0.03, base - s * 0.86, cx + s * 0.03, base - s * 0.62), iron, bv=0.006, gl=0.7, sh=0.2)     # the screw
    cv.over('#5a5a60', lines([((cx - s * 0.03, base - s * (0.84 - 0.04 * i)), (cx + s * 0.03, base - s * (0.82 - 0.04 * i))) for i in range(5)], mw(0.005, 0.002)) * 0.8)
    S(cv, rect(cx - s * 0.16, base - s * 0.50, cx + s * 0.16, base - s * 0.44), iron, bv=0.006, gl=0.6, sh=0.3)     # the platen
    S(cv, taper([(cx + s * 0.02, base - s * 0.70), (cx + s * 0.52, base - s * 0.80)], s * 0.04, s * 0.03), iron, bv=0.006, gl=0.7, sh=0.3)   # the bar
    S(cv, ell(cx + s * 0.54, base - s * 0.80, s * 0.04, s * 0.03), wood, bv=0.006, gl=0.4, sh=0.2)
    S(cv, rect(x0 - s * 0.30, base - s * 0.40, x1 + s * 0.12, base - s * 0.34), darken(wood, 0.15), bv=0.008, gl=0.3, sh=0.4)    # carriage / bed
    S(cv, poly([(x0 - s * 0.30, base - s * 0.40), (x0 - s * 0.10, base - s * 0.40), (x0 - s * 0.24, base - s * 0.62), (x0 - s * 0.42, base - s * 0.60)]), '#e8e0c8', bv=0.006, gl=0.3, sh=0.3)   # tympan raised


def sheets_stack(cv, x, base, w, n=6, col='#f2ead6'):
    for i in range(n):
        y = base - i * 0.018
        S(cv, poly([(x - w / 2, y), (x - w / 2 + 0.02, y - 0.012), (x + w / 2 + 0.02, y - 0.012), (x + w / 2, y)]), darken(col, 0.04 * (i % 2)), bv=0.003, gl=0.3, sh=0.25, ol=0.45)
        S(cv, rect(x - w / 2, y, x + w / 2, y + 0.008), darken(col, 0.12), bv=0.002, sh=0.1, ol=0.3)


def rosette(cv, cx, cy, r, col='#2a8a4a', tails=True):
    if tails:
        for k in (-1, 1):
            S(cv, poly([(cx + k * r * 0.2, cy), (cx + k * r * 0.7, cy + r * 1.8), (cx + k * r * 0.4, cy + r * 1.6), (cx + k * r * 0.25, cy + r * 1.9), (cx, cy + r * 0.2)]), darken(col, 0.1), bv=0.004, gl=0.3, sh=0.25)
    S(cv, star(cx, cy, r, 14, 0.78), col, bv=r * 0.2, gl=0.4, sh=0.35)
    cv.over(darken(col, 0.35), union(*[line([(cx, cy), (cx + r * 0.9 * math.cos(a), cy + r * 0.9 * math.sin(a))], mw(0.004, 0.0015)) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)]) * 0.5)
    S(cv, ell(cx, cy, r * 0.35), lighten(col, 0.3), bv=r * 0.1, gl=0.6, sh=0.1)


def ship_ram(cv, x, y, s, d=1, col='#5a7a5a'):
    """A bronze ship's ram (rostrum) sticking out of a wall: a three-finned beak."""
    S(cv, poly([(x, y - s * 0.4), (x + d * s * 0.6, y - s * 0.15), (x + d * s * 0.9, y), (x + d * s * 0.6, y + s * 0.15), (x, y + s * 0.4)]),
      vgrad(lighten(col, 0.3), darken(col, 0.3), y - s * 0.4, y + s * 0.4), bv=s * 0.15, gl=0.8, sh=0.4)
    D(cv, union(line([(x, y - s * 0.2), (x + d * s * 0.85, y - s * 0.02)], mw(0.006, 0.0025)), line([(x, y + s * 0.2), (x + d * s * 0.85, y + s * 0.02)], mw(0.006, 0.0025))), darken(col, 0.4))


def lectern(cv, x, base, h, wood='#5a3418'):
    S(cv, rect(x - 0.025, base - h, x + 0.025, base), wood, bv=0.006, gl=0.3, sh=0.35)
    S(cv, rect(x - 0.08, base - 0.02, x + 0.08, base + 0.01), wood, bv=0.004, sh=0.3)
    S(cv, poly([(x - 0.12, base - h + 0.02), (x + 0.12, base - h - 0.02), (x + 0.10, base - h - 0.07), (x - 0.10, base - h - 0.03)]), lighten(wood, 0.1), bv=0.008, gl=0.3, sh=0.35)


def bookcase(cv, x0, x1, y0, y1, wood='#4a2a14', rng=None):
    """A tall case of uniform leather-bound volumes with gilt bands on the spines."""
    S(cv, rect(x0, y0, x1, y1), wood, bv=0.008, gl=0.2, sh=0.4)
    n_sh = max(3, int((y1 - y0) / 0.14))
    sh_h = (y1 - y0 - 0.02) / n_sh
    for r in range(n_sh):
        ya, yb = y0 + 0.01 + r * sh_h, y0 + 0.01 + (r + 1) * sh_h - 0.016
        D(cv, rect(x0 + 0.012, ya, x1 - 0.012, yb + 0.004), '#1a0e06', depth=-1)
        x = x0 + 0.016
        i = 0
        while x < x1 - 0.03:
            w = 0.026
            c = ('#7a3a1e', '#6a3218', '#844222', '#5e2c14')[i % 4]
            S(cv, rect(x, ya + 0.008, x + w - 0.003, yb), vgrad(lighten(c, 0.12), darken(c, 0.2), ya, yb), bv=0.004, gl=0.4, sh=0.0, ol=0.35)
            D(cv, union(rect(x + 0.002, ya + 0.022, x + w - 0.005, ya + 0.028), rect(x + 0.002, yb - 0.02, x + w - 0.005, yb - 0.014)), GOLD)
            x += w
            i += 1
        S(cv, rect(x0, yb, x1, yb + 0.016), lighten(wood, 0.08), bv=0.004, sh=0.25)


def chair(cv, x, base, s, d=1, col='#c84a3a', high=False):
    """A simple chair in side view (s = seat height)."""
    bh = s * (2.4 if high else 1.6)
    S(cv, rect(x - d * s * 0.05 - (s * 0.06 if d < 0 else 0), base - bh, x - d * s * 0.05 + (s * 0.06 if d > 0 else 0) + (0 if d > 0 else s * 0.06) - (s * 0.06 if d > 0 else 0) + s * 0.06, base), darken(col, 0.15), bv=0.004, gl=0.3, sh=0.25)
    S(cv, rect(x - s * 0.06, base - s, x + d * s * 0.5 + (s * 0.0), base - s + s * 0.12) if d > 0 else rect(x - s * 0.5, base - s, x + s * 0.06, base - s + s * 0.12), col, bv=0.004, gl=0.4, sh=0.25)
    thin(cv, line([(x + d * s * 0.44, base - s), (x + d * s * 0.44, base)], mw(0.01, 0.004)), darken(col, 0.25), sh=0.2)


# ===================================================================================== Mixed Constitution (Classical)
@building('classical', 'town', tod='day', ground='#c8bca0')
def hz_comitium(cv):
    # the round stepped assembly place, seen from above and in front: concentric tiers down to a paved floor
    trav = '#e8dcbc'
    for i, k in enumerate((1.0, 0.86, 0.72, 0.58, 0.44)):
        S(cv, ell(0.46, 0.66, 0.40 * k, 0.20 * k), vgrad(lighten(trav, 0.06 - 0.03 * i), darken(trav, 0.12 + 0.06 * i), 0.66 - 0.2 * k, 0.66 + 0.2 * k), bv=0.008, gl=0.2, sh=0.3 if i == 0 else 0.15)
    S(cv, ell(0.46, 0.67, 0.14, 0.07), '#b8ac8c', bv=0.004, gl=0.2, sh=0)
    cv.over('#9a8c6a', lines([((0.46 - 0.40 * math.cos(a) * 0.44, 0.66 + 0.2 * math.sin(a) * 0.44), (0.46 - 0.40 * math.cos(a), 0.66 + 0.2 * math.sin(a))) for a in np.linspace(0.3, 2.84, 8)], mw(0.005, 0.002)) * 0.4)
    # the Rostra: a speakers' platform with bronze ship rams on its front, a railing on top
    S(cv, rect(0.58, 0.40, 0.98, 0.62), vgrad('#ece2c4', '#a89a7a', 0.4, 0.62), bv=0.01, gl=0.2, sh=0.4)
    S(cv, rect(0.56, 0.36, 1.0, 0.41), '#f2ead0', bv=0.006, sh=0.3)
    cv.over('#6a5a3a', lines([((x, 0.30), (x, 0.36)) for x in np.arange(0.60, 0.99, 0.04)] + [((0.58, 0.30), (0.98, 0.30))], mw(0.008, 0.003)) * 0.9)
    for (x, y) in ((0.64, 0.49), (0.76, 0.52), (0.88, 0.49)):
        ship_ram(cv, x, y, 0.08, d=-1, col='#5a7a5a')
    S(cv, union(rect(0.10, 0.18, 0.13, 0.46), ell(0.115, 0.17, 0.025, 0.012)), '#efe6d2', bv=0.004, sh=0.25)       # an honorific column
    S(cv, ell(0.115, 0.14, 0.02, 0.03), '#5a7a5a', bv=0.004, gl=0.6, sh=0.2)


@wonder('classical', 'town', flank=['columns', 'town'], tod='day', people='none', ground='#c8bca0', splash=lambda cv: _curia_splash(cv))
def hz_curia_julia(cv):
    wall = '#a85a3e' if ICON else '#efe6d2'                                               # brick today; stuccoed in Augustus' time (splash)
    # the paved forum in front
    cv.over('#d8ccb0', poly([(0.20, 0.80), (0.80, 0.80), (1.1, 1.02), (-0.1, 1.02)]) * (1 if ICON else 0))
    if not ICON:
        cv.over('#d8ccb0', band(0.80, 1.02))
    cv.over('#b0a488', lines([((0.5 + (x - 0.5) * 0.5, 0.80), (x, 1.02)) for x in np.arange(-0.1, 1.15, 0.12)] + [((-0.1, y), (1.1, y)) for y in (0.86, 0.93)], mw(0.005, 0.002)) * band(0.80, 1.02) * 0.6)
    # the tall plain hall with its gable, three windows over the great bronze door, steps
    S(cv, rect(0.18, 0.24, 0.82, 0.78), vgrad(lighten(wall, 0.08), darken(wall, 0.18), 0.24, 0.78), bv=0.01, gl=0.15, sh=0.45)
    if ICON:
        cv.over('#6a3020', lines([((0.18, y), (0.82, y)) for y in np.arange(0.27, 0.78, 0.025)], mw(0.005, 0.002)) * 0.35)
    S(cv, poly([(0.15, 0.25), (0.50, 0.08), (0.85, 0.25)]), vgrad(lighten(wall, 0.12), darken(wall, 0.1), 0.08, 0.25), bv=0.01, gl=0.2, sh=0.35)
    D(cv, poly([(0.22, 0.235), (0.50, 0.11), (0.78, 0.235)]), darken(wall, 0.12), depth=-1)
    S(cv, rect(0.15, 0.24, 0.85, 0.27), '#e8dcbc', bv=0.006, sh=0.3)
    for x in (0.32, 0.50, 0.68):
        D(cv, union(rect(x - 0.05, 0.32, x + 0.05, 0.50), ell(x, 0.32, 0.05, 0.04) * 0), '#2a2420', depth=-1)
        D(cv, rect(x - 0.06, 0.50, x + 0.06, 0.515), '#e8dcbc')
    S(cv, rect(0.38, 0.54, 0.62, 0.78), '#e8dcbc', bv=0.006, sh=0.3)                       # the door frame and the bronze doors
    S(cv, rect(0.41, 0.57, 0.59, 0.78), vgrad('#b08a4a', '#5a4220', 0.57, 0.78), bv=0.01, gl=0.8, sh=0.2)
    D(cv, rect(0.495, 0.57, 0.505, 0.78), '#3a2a10')
    cv.over('#e8c070', ells([(x, y, 0.008, 0.008) for x in (0.44, 0.47, 0.53, 0.56) for y in (0.62, 0.68, 0.74)]) * 0.8)
    S(cv, rect(0.14, 0.78, 0.86, 0.82), '#e8dcbc', bv=0.006, sh=0.35)
    cv.over('#a89878', lines([((0.14, 0.795), (0.86, 0.795)), ((0.14, 0.81), (0.86, 0.81))], mw(0.005, 0.002)) * 0.5)


def _curia_splash(cv):
    # senators climbing the steps, a crowd on the comitium, the Rostra with its rams on the left, temples behind
    S(cv, rect(-0.30, 0.62, -0.02, 0.80), vgrad('#ece2c4', '#a89a7a', 0.62, 0.8), bv=0.01, sh=0.35)
    S(cv, rect(-0.32, 0.59, 0.0, 0.63), '#f2ead0', bv=0.006, sh=0.3)
    for x in (-0.24, -0.15, -0.06):
        ship_ram(cv, x, 0.70, 0.05, d=1, col='#5a7a5a')
    for x0, h in ((1.02, 0.36), (1.14, 0.30)):
        S(cv, rect(x0, 0.80 - h, x0 + 0.10, 0.80), '#f4ecd8', bv=0.006, sh=0.3)
        for x in np.arange(x0 + 0.01, x0 + 0.10, 0.025):
            S(cv, rect(x, 0.80 - h + 0.04, x + 0.012, 0.80), '#ffffff', bv=0.003, sh=0.2)
        S(cv, poly([(x0 - 0.01, 0.80 - h + 0.005), (x0 + 0.05, 0.80 - h - 0.05), (x0 + 0.11, 0.80 - h + 0.005)]), '#f4ecd8', bv=0.004, sh=0.2)
    for i, x in enumerate((0.36, 0.44, 0.58)):
        toga(cv, x, 0.80, 0.13, d=1 if i < 2 else -1, pose='climb')
    for i, x in enumerate(np.arange(-0.24, 0.12, 0.05)):
        figure(cv, x, 0.98 - 0.01 * (i % 2), 0.17, d=1, pose='look', coat=('#c8a878', '#8a6a4a', '#f2efe6', '#a87a5a')[i % 4], robe=('#c8a878', '#8a6a4a', '#f2efe6', '#a87a5a')[i % 4], hat='hair')
    for i, x in enumerate((0.92, 1.0, 1.12, 1.2)):
        toga(cv, x, 0.98, 0.17, d=-1, pose='look')


# ===================================================================================== Thing Assemblies (Medieval)
@building('medieval', 'tundra', tod='day', ground='#8a9a62')
def hz_thing_mound(cv):
    S(cv, ell(0.50, 0.80, 0.42, 0.16) * band(-9, 0.80), vgrad('#7aa04a', '#4a6a30', 0.64, 0.80), bv=0.04, gl=0.2, sh=0.35)
    S(cv, ell(0.50, 0.66, 0.26, 0.04), '#8ab05a', bv=0.01, gl=0.2, sh=0)
    grass(cv, 0.64, 0.80, '#5a8a3a', n=24, h=0.025, x0=0.12, x1=0.88)
    S(cv, poly([(0.46, 0.67), (0.47, 0.34), (0.51, 0.30), (0.55, 0.36), (0.54, 0.67)]), vgrad('#a8a8a4', '#5a5a58', 0.3, 0.67), bv=0.02, gl=0.25, sh=0.4)   # the standing stone
    cv.over('#7a8a5a', ells([(0.49, 0.50, 0.012, 0.03), (0.52, 0.42, 0.01, 0.02)]) * 0.5)
    for i, a in enumerate(np.linspace(0, 2 * math.pi, 14, endpoint=False)):                      # the ring of stones at its foot
        x, y = 0.50 + 0.46 * math.cos(a), 0.83 + 0.10 * math.sin(a)
        if y < 0.80 and abs(x - 0.5) < 0.38:
            continue
        s = 0.03 + 0.012 * (math.sin(a) + 1)
        S(cv, poly([(x - s * 0.6, y), (x - s * 0.4, y - s * 1.6), (x + s * 0.3, y - s * 1.8), (x + s * 0.6, y)]), '#9a9a96', bv=0.008, gl=0.2, sh=0.35)


@wonder('medieval', 'meadow', flank=['trees'], tod='day', people='none', ground='#5a9a3a', horizon=0.56, splash=lambda cv: _tynwald_splash(cv))
def hz_tynwald_hill(cv):
    # the white rush-strewn path and St John's chapel beyond
    cv.over('#f0ead8', poly([(0.47, 0.98), (0.53, 0.98), (0.94, 0.62), (0.90, 0.62)]) * 0.95)
    cv.over('#c8b878', lines([((0.48 + 0.42 * t, 0.98 - 0.36 * t), (0.52 + 0.42 * t, 0.98 - 0.36 * t)) for t in np.linspace(0, 1, 14)], mw(0.006, 0.0025)) * 0.5)
    house(cv, 0.90, 0.62, 0.16, 0.12, wall='#9a9890', roof='gable', roofc='#5a5a62', windows='arched', door=True)
    S(cv, rect(0.86, 0.38, 0.90, 0.52), '#9a9890', bv=0.004, sh=0.25)
    S(cv, poly([(0.855, 0.38), (0.88, 0.33), (0.905, 0.38)]), '#5a5a62', bv=0.004, sh=0.2)
    # the round hill of four grassy tiers
    tiers = ((0.40, 0.86, 0.36, 0.10), (0.40, 0.76, 0.28, 0.08), (0.40, 0.66, 0.20, 0.065), (0.40, 0.57, 0.13, 0.05))
    for i, (x, y, rx, ry) in enumerate(tiers):
        S(cv, union(ell(x, y, rx, ry), rect(x - rx, y - ry * 1.4 - 0.05, x + rx, y)) * band(y - 0.10, 9) * band(-9, y + ry), vgrad('#6ab04a', '#3a7a2a', y - 0.10, y + ry), bv=0.02, gl=0.2, sh=0.3)
        S(cv, ell(x, y - 0.10 + 0.0, rx, ry), '#82c05a', bv=0.008, gl=0.2, sh=0)
    # the Tynwald Day canopy on the top tier
    for k in (-1, 1):
        thin(cv, line([(0.40 + k * 0.06, 0.47), (0.40 + k * 0.06, 0.38)], mw(0.01, 0.004)), '#6a4a2a', sh=0.2)
    S(cv, poly([(0.31, 0.40), (0.40, 0.31), (0.49, 0.40)]), '#f4f2ec', bv=0.008, gl=0.3, sh=0.3)
    D(cv, rect(0.33, 0.40, 0.47, 0.42), '#c8281e')
    thin(cv, line([(0.40, 0.31), (0.40, 0.24)], mw(0.012, 0.005)), '#e8e4dc', sh=0.2)


def _tynwald_splash(cv):
    # officials in dark robes and cocked hats seated on the tiers round the canopy, islanders on the field
    for (x, y, s) in ((0.30, 0.765, 0.07), (0.50, 0.765, 0.07), (0.33, 0.665, 0.06), (0.47, 0.665, 0.06), (0.36, 0.57, 0.05), (0.44, 0.57, 0.05)):
        figure(cv, x, y - 0.06, s, d=1 if x < 0.40 else -1, pose='sit', coat='#1e1e24', legs='#1e1e24', hat='bicorne')
    for row in range(2):
        for i, x in enumerate(np.arange(XMIN + 0.04 + row * 0.03, XMAX, 0.065)):
            if -0.02 < x < 1.02:
                continue
            figure(cv, x, 0.96 + row * 0.03, 0.15, d=1 if x < 0.5 else -1, pose='look', coat=('#8a2a2a', '#2a4a7a', '#4a6a3a', '#c8a050', '#5a4a6a')[(i + row) % 5],
                   legs='#2a2a30', hat=('hair', 'cap', 'bun', 'hair')[i % 4])


# ===================================================================================== Pamphleteering (Renaissance)
@building('renaissance', 'workshop')
def hz_pamphlet_press(cv):
    hand_press(cv, 0.46, 0.90, 0.72)
    sheets_stack(cv, 0.84, 0.92, 0.18, n=8)
    sheets_stack(cv, 0.84, 0.76, 0.16, n=4)
    S(cv, rect(0.74, 0.78, 0.94, 0.80), '#5a3a20', bv=0.004, sh=0.3)
    for i in range(3):                                                                           # freshly printed sheets hung to dry
        x = 0.12 + i * 0.12
        thin(cv, line([(0.0, 0.10), (1.0, 0.10)], mw(0.006, 0.002)), '#3a2a1a', sh=0)
        S(cv, rect(x - 0.045, 0.10, x + 0.045, 0.22), '#f2ead6', bv=0.004, gl=0.2, sh=0.3)
        cv.over('#4a3a2a', lines([((x - 0.035, 0.13 + 0.02 * j), (x + 0.035, 0.13 + 0.02 * j)) for j in range(4)], mw(0.006, 0.0025)) * 0.5)


@wonder('renaissance', 'interior', people='none', splash=lambda cv: _thomason_splash(cv))
def hz_thomason_tracts(cv):
    if ICON:
        bookcase(cv, 0.06, 0.94, 0.04, 0.78)
        cv.over(vgrad('#6a4a30', '#3a2414', 0.78, 1.0), band(0.78, 1.02))
        lectern(cv, 0.50, 0.98, 0.26)
        S(cv, poly([(0.30, 0.70), (0.50, 0.66), (0.70, 0.70), (0.70, 0.78), (0.50, 0.74), (0.30, 0.78)]), '#5a2a14', bv=0.006, sh=0.35)
        S(cv, poly([(0.32, 0.69), (0.50, 0.65), (0.50, 0.73), (0.32, 0.77)]), '#f2ead6', bv=0.004, gl=0.2, sh=0.1)
        S(cv, poly([(0.50, 0.65), (0.68, 0.69), (0.68, 0.77), (0.50, 0.73)]), '#e8dec4', bv=0.004, gl=0.2, sh=0.1)
        S(cv, poly([(0.54, 0.665), (0.64, 0.69), (0.64, 0.745), (0.54, 0.72)]), '#faf6ea', bv=0.003, gl=0.2, sh=0.15, ol=0.4)   # the small pamphlet
        cv.over('#3a2a1a', lines([((0.555, 0.68 + 0.012 * j), (0.63, 0.70 + 0.012 * j)) for j in range(3)], mw(0.006, 0.0025)) * 0.6)
        cv.over('#7a3a1a', line([(0.555, 0.725), (0.60, 0.737)], mw(0.008, 0.003)))                                          # a handwritten date (no figures)
        return
    _thomason_shop(cv)


def _thomason_shop(cv):
    cv.fill(vgrad('#6a4a30', '#3a2414', 0.0, 1.0))
    bookcase(cv, -0.26, 0.40, 0.04, 0.70)
    for x in (0.46, 0.58):                                                                       # piles of tracts and newsbooks
        sheets_stack(cv, x, 0.70, 0.10, n=10)
    P = figure(cv, 0.22, 0.96, 0.44, d=1, pose='write', coat='#2a2420', legs='#2a2420', hat='top', hatc='#1a1a1a')    # the bookseller behind his counter
    S(cv, ell(P['n'][0], P['n'][1] + 0.01, 0.045, 0.018), '#f4f2ec', bv=0.004, gl=0.3, sh=0, ol=0.4)
    S(cv, rect(-0.26, 0.70, 0.76, 0.76), '#5a3418', bv=0.008, gl=0.3, sh=0.4)                    # the counter
    S(cv, rect(-0.24, 0.76, 0.74, 1.0), vgrad('#6a4424', '#3a2412', 0.76, 1.0), bv=0.008, sh=0.3)
    quill(cv, P['a1'][1][0] + 0.03, 0.66, 0.10, ang=-40, ink=False)
    S(cv, rect(0.26, 0.68, 0.36, 0.70), '#faf6ea', bv=0.003, sh=0.2)
    # the doorway onto the churchyard: hawkers with bundles, the old cathedral's grey bulk
    S(cv, rect(0.80, 0.08, 1.30, 1.0), '#4a3020', bv=0.01, sh=0.3)
    cv.over(vgrad('#c8ccd0', '#9aa0a4', 0.12, 0.92), rect(0.86, 0.12, 1.24, 0.92))
    S(cv, union(rect(0.92, 0.30, 1.24, 0.80), rect(1.02, 0.14, 1.12, 0.32)), '#8a8a88', bv=0.01, gl=0.1, sh=0.2)
    D(cv, union(*[rect(x, 0.40, x + 0.02, 0.56) for x in np.arange(0.95, 1.22, 0.05)]), '#5a5a5a')
    for i, x in enumerate((0.92, 1.04, 1.16)):
        Pq = figure(cv, x, 0.96, 0.30, d=-1, pose='carry', coat=('#5a4a3a', '#3a4a5a', '#7a3a2a')[i], legs='#2a2a30', hat=('cap', 'hair', 'bowler')[i] if i != 2 else 'hair')
        hx, hy = Pq['a1'][1]
        S(cv, rect(hx - 0.06, hy - 0.04, hx + 0.02, hy + 0.02), '#f2ead6', bv=0.004, gl=0.2, sh=0.3)
        D(cv, rect(hx - 0.06, hy - 0.012, hx + 0.02, hy - 0.004), '#7a5a3a')


def _thomason_splash(cv):
    pass


# ===================================================================================== Political Parties (Renaissance)
@building('renaissance', 'interior')
def hz_political_club(cv):
    cv.fill(vgrad('#5a3a22', '#2e1c10', 0.0, 0.76))
    for x in np.arange(0.0, 1.05, 0.2):
        D(cv, rect(x + 0.02, 0.06, x + 0.18, 0.40), '#4a2e18', depth=-1)
    # the fireplace with its fire, the party ribbon pinned above it
    S(cv, rect(0.30, 0.40, 0.70, 0.74), '#7a6a5a', bv=0.01, gl=0.2, sh=0.35)
    S(cv, rect(0.26, 0.38, 0.74, 0.43), '#8a7a6a', bv=0.006, sh=0.3)
    D(cv, union(rect(0.38, 0.52, 0.62, 0.74), ell(0.50, 0.52, 0.12, 0.05)), '#140a04', depth=-1)
    cv.glow(ell(0.50, 0.70, 0.10, 0.05), '#ff8a2a', 0.06, 0.9)
    for x in (0.44, 0.50, 0.56):
        S(cv, poly([(x - 0.03, 0.74), (x, 0.62 - 0.03 * (x == 0.50)), (x + 0.03, 0.74)]), '#ffb040', bv=0.003, gl=0.5, sh=0, ol=0.3)
    rosette(cv, 0.50, 0.24, 0.07, col='#2a8a4a')
    cv.over(vgrad('#5a3a22', '#2a180c', 0.76, 1.0), band(0.76, 1.02))
    # the long table with tankards
    S(cv, poly([(0.0, 0.98), (0.10, 0.80), (0.90, 0.80), (1.0, 0.98)]), vgrad('#8a5a30', '#4a2e14', 0.8, 0.98), bv=0.01, gl=0.3, sh=0.45)
    for (x, y, s) in ((0.20, 0.86, 0.10), (0.40, 0.84, 0.09), (0.66, 0.86, 0.10), (0.84, 0.90, 0.11)):
        S(cv, union(rect(x - s * 0.35, y - s, x + s * 0.35, y), ell(x, y - s, s * 0.35, s * 0.1)), hgrad('#c8ccd2', '#6a727a', x - s * 0.35, x + s * 0.35), bv=0.008, gl=0.8, sh=0.35)
        S(cv, arc(x + s * 0.42, y - s * 0.5, s * 0.16, s * 0.28, 270, 450, mw(0.012, 0.005)), '#8a929a', bv=0.003, gl=0.7, sh=0.2)
        cv.over('#fff8e8', ell(x, y - s - 0.004, s * 0.32, s * 0.08) * 0.9)


# ===================================================================================== Mass Petitions (Renaissance)
@building('renaissance', 'interior')
def hz_campaign_committee_room(cv):
    cv.fill(vgrad('#f2efe6', '#c8c2b0', 0.0, 0.70))
    S(cv, rect(0.60, 0.08, 0.86, 0.44), '#f4ecd0', bv=0.006, gl=0.2, sh=0.35)                               # a poster on the wall: an image, no words
    S(cv, ell(0.73, 0.22, 0.07, 0.08), '#2a3a6a', bv=0.006, gl=0.3, sh=0)
    S(cv, poly([(0.66, 0.40), (0.73, 0.30), (0.80, 0.40)]), '#2a3a6a', bv=0.004, gl=0.3, sh=0)
    cv.over('#a8281e', rect(0.62, 0.10, 0.84, 0.12))
    cv.over(vgrad('#a8946a', '#6a5a40', 0.70, 1.0), band(0.70, 1.02))
    # the trestle table heaped with long sheets of signatures, one roll spilling to the floor
    for x in (0.12, 0.70):
        thin(cv, lines([((x, 0.64), (x + 0.10, 0.90)), ((x + 0.10, 0.64), (x, 0.90))], mw(0.016, 0.006)), '#6a4a2a', sh=0.3)
    S(cv, rect(0.04, 0.60, 0.86, 0.66), '#8a6a42', bv=0.006, gl=0.3, sh=0.4)
    for i in range(5):
        x0 = 0.08 + i * 0.12
        S(cv, rect(x0, 0.50 - i * 0.012, x0 + 0.26, 0.61), vgrad('#faf8f0', '#d8d2c0', 0.5, 0.61), bv=0.004, gl=0.2, sh=0.3)
        cv.over('#2a3a6a', lines([((x0 + 0.02 + 0.06 * c, 0.52 - i * 0.012 + 0.02 * r), (x0 + 0.06 + 0.06 * c, 0.52 - i * 0.012 + 0.02 * r)) for c in range(4) for r in range(4)], mw(0.006, 0.0025)) * 0.5)
    sheet = poly([(0.66, 0.62), (0.80, 0.62), (0.92, 0.98), (0.70, 0.98)])
    S(cv, sheet, vgrad('#faf8f0', '#d8d2c0', 0.62, 0.98), bv=0.006, gl=0.2, sh=0.35)
    cv.over('#2a3a6a', lines([((0.70 + 0.008 * j, 0.66 + 0.04 * j), (0.80 + 0.03 * j, 0.66 + 0.04 * j)) for j in range(8)], mw(0.006, 0.0025)) * sheet * 0.55)
    S(cv, ell(0.94, 0.97, 0.04, 0.03), '#e8e2d0', bv=0.008, gl=0.3, sh=0.3)
    S(cv, union(rect(0.36, 0.52, 0.44, 0.60), ell(0.40, 0.52, 0.04, 0.012)), '#2a2a3a', bv=0.006, gl=0.6, sh=0.3)        # the ink pot and quill
    quill(cv, 0.44, 0.44, 0.18, ang=-30, ink=False)


@wonder('renaissance', 'interior', national=True, people='none', splash=lambda cv: _george_yard_splash(cv))
def hz_capstone_forum(cv):
    if not ICON:
        _george_yard(cv)
        return
    cv.fill(rgrad(0.5, 0.45, 0.8, '#3a4a6a', '#141a26'))
    # the jasperware medallion: white relief on pale blue, an oval with a thin gold rim
    S(cv, ell(0.50, 0.50, 0.36, 0.42), rgrad(0.45, 0.42, 0.6, '#ffe8a0', '#a8781a'), bv=0.02, gl=0.9, sh=0.5)
    S(cv, ell(0.50, 0.50, 0.33, 0.39), rgrad(0.45, 0.42, 0.5, '#b8d0ec', '#7a9ac8'), bv=0.03, gl=0.3, sh=0, ol=0.4)
    w = '#f8f8f4'
    # a kneeling man in chains, his joined hands raised (the 1787 medallion of the Society), in profile facing left
    lw = 0.055
    S(cv, taper([(0.56, 0.62), (0.58, 0.76), (0.70, 0.775)], lw * 1.1, lw * 0.8), w, bv=0.012, gl=0.3, sh=0.25)          # the kneeling leg, shin along the ground
    S(cv, taper([(0.54, 0.62), (0.42, 0.60), (0.41, 0.76)], lw * 1.1, lw * 0.8), w, bv=0.012, gl=0.3, sh=0.25)           # the raised knee, foot planted
    S(cv, ell(0.39, 0.77, 0.035, 0.015), w, bv=0.006, gl=0.3, sh=0.2)
    S(cv, torso_m((0.50, 0.40), (0.55, 0.62), 0.10, 0.09), w, bv=0.02, gl=0.3, sh=0.25)                                    # the body, upright
    S(cv, ell(0.475, 0.33, 0.042, 0.048), w, bv=0.012, gl=0.3, sh=0.25)
    for k in (0.0, 0.012):                                                                                                  # both arms reaching up, hands joined
        S(cv, taper([(0.50 + k, 0.42), (0.40 + k * 0.5, 0.40), (0.34, 0.29)], 0.034, 0.028), w, bv=0.008, gl=0.3, sh=0.2)
    S(cv, ell(0.335, 0.28, 0.026, 0.03), w, bv=0.006, gl=0.3, sh=0.2)
    cv.over('#5a6a88', union(ring(0.345, 0.305, 0.022, 0.012, mw(0.008, 0.003)), line(bez((0.35, 0.31), (0.44, 0.56), (0.66, 0.76), 12), mw(0.008, 0.003)),
                             ring(0.665, 0.765, 0.02, 0.012, mw(0.008, 0.003))) * 0.9)
    S(cv, poly([(0.28, 0.79), (0.72, 0.79), (0.70, 0.81), (0.30, 0.81)]), w, bv=0.004, gl=0.3, sh=0.2)

def _george_yard(cv):
    """Splash: James Phillips's printing shop in George Yard, 22 May 1787: the committee round a table."""
    cv.fill(vgrad('#6a4a30', '#2e1e12', 0.0, 1.0))
    thin(cv, line([(XMIN, 0.12), (XMAX, 0.12)], 0.003), '#3a2a1a', sh=0)
    for x in np.arange(XMIN + 0.05, XMAX, 0.09):                                                # tracts drying on lines overhead
        S(cv, rect(x - 0.03, 0.12, x + 0.03, 0.22), '#f2ead6', bv=0.003, gl=0.2, sh=0.25)
        cv.over('#4a3a2a', lines([((x - 0.02, 0.145 + 0.018 * j), (x + 0.02, 0.145 + 0.018 * j)) for j in range(4)], 0.003) * 0.4)
    S(cv, rect(0.88, 0.28, 1.12, 0.66), '#3a2a1a', bv=0.006, sh=0.3)                            # the window onto the narrow yard
    cv.over(vgrad('#a8b0b8', '#7a8288', 0.30, 0.64), rect(0.90, 0.30, 1.10, 0.64))
    cv.over('#5a5a5a', union(rect(0.90, 0.30, 0.96, 0.64), rect(1.04, 0.36, 1.10, 0.64)) * 0.6)
    cv.over('#3a2a1a', lines([((1.0, 0.30), (1.0, 0.64)), ((0.90, 0.47), (1.10, 0.47))], 0.004))
    hand_press(cv, -0.12, 0.84, 0.50)
    for x in (1.16, 1.24):                                                                      # type cases
        S(cv, rect(x - 0.035, 0.52, x + 0.035, 0.84), '#5a3a20', bv=0.006, sh=0.3)
        cv.over('#2a1a0a', lines([((x - 0.03, y), (x + 0.03, y)) for y in np.arange(0.55, 0.84, 0.03)], 0.003) * 0.7)
    # the table and the men round it: plain Quaker coats and broad hats, a few in wigs
    seated = [(0.18, 'q'), (0.30, 'w'), (0.42, 'q'), (0.58, 'q'), (0.70, 'w'), (0.82, 'q')]
    for i, (x, kind) in enumerate(seated):
        d = 1 if x < 0.5 else -1
        coat = ('#4a4a48', '#5a5650', '#3a3a3c', '#6a645a')[i % 4]
        hat = 'wig' if kind == 'w' else (lambda P, s=0.30: (S(cv, ell(P['h'][0], P['h'][1] - s * 0.04, s * 0.15, s * 0.02), '#1e1e20', bv=0.003, gl=0.3, sh=0, ol=0.45),
                                                            S(cv, ell(P['h'][0], P['h'][1] - s * 0.07, s * 0.07, s * 0.045) * band(-9, P['h'][1] - s * 0.04), '#1e1e20', bv=0.004, gl=0.3, sh=0, ol=0.45)))
        figure(cv, x, 0.94, 0.30, d=d, pose='sit', coat=coat, legs=coat, hat=hat)
    S(cv, rect(0.10, 0.74, 0.90, 0.79), '#7a5030', bv=0.008, gl=0.3, sh=0.4)
    for x in (0.12, 0.88):
        S(cv, rect(x - 0.012, 0.79, x + 0.012, 0.95), '#5a3418', bv=0.004, sh=0.3)
    S(cv, rect(0.44, 0.70, 0.56, 0.74), '#2a1e14', bv=0.004, gl=0.3, sh=0.3)                     # the minute book
    S(cv, rect(0.45, 0.705, 0.55, 0.73), '#f2ead6', bv=0.003, sh=0)
    glowdot(cv, 0.66, 0.66, 0.012, '#fff0b0', 1.0)
    S(cv, rect(0.655, 0.68, 0.665, 0.74), '#f4ecd8', bv=0.002, sh=0.1)
    cv.glow(ell(0.62, 0.70, 0.25, 0.12), '#ffcc66', 0.08, 0.35)


def _george_yard_splash(cv):
    pass


# ===================================================================================== Opinion Polling (Atomic) - from the r11kit sample
@building('atomic', 'interior')
def hz_polling_institute(cv):
    S(cv, rect(0.12, 0.10, 0.88, 0.52), '#f2f0e8', bv=0.01, sh=0.4)          # wall board: a pie chart and bars
    S(cv, ell(0.32, 0.31, 0.15), '#3a6ab0', bv=0.02, gl=0.4, sh=0.2)
    S(cv, pie(0.32, 0.31, 0.15, -90, 30), '#d84a3a', bv=0.02, gl=0.4, sh=0)
    S(cv, pie(0.32, 0.31, 0.15, 30, 110), '#e8b83a', bv=0.02, gl=0.4, sh=0)
    for i, h in enumerate((0.18, 0.26, 0.12, 0.30)):
        S(cv, rect(0.56 + i * 0.07, 0.46 - h, 0.61 + i * 0.07, 0.46), ('#3a6ab0', '#d84a3a', '#e8b83a', '#4a9a5a')[i], bv=0.008, sh=0.2)
    S(cv, rect(0.06, 0.66, 0.94, 0.72), '#7a5a3a', bv=0.01, sh=0.4)             # desk with a telephone and a clipboard questionnaire
    S(cv, union(rrect(0.19, 0.60, 0.33, 0.66, 0.02), ell(0.26, 0.585, 0.08, 0.025)), '#1e1e22', bv=0.01, gl=0.6, sh=0.3)
    S(cv, rect(0.52, 0.52, 0.72, 0.68), '#8a6a42', bv=0.006, gl=0.3, sh=0.35)
    S(cv, rect(0.54, 0.55, 0.70, 0.67), '#f4f2ea', bv=0.004, gl=0.2, sh=0.1)
    D(cv, rect(0.59, 0.51, 0.65, 0.545), '#c8ccd2')
    for j in range(4):
        y = 0.575 + 0.024 * j
        D(cv, rect(0.56, y, 0.575, y + 0.014), '#ffffff')
        if j != 2:
            cv.over('#2a4a8a', line([(0.558, y + 0.006), (0.566, y + 0.013), (0.58, y - 0.003)], mw(0.006, 0.0025)))
        cv.over('#5a5a5a', line([(0.59, y + 0.007), (0.68, y + 0.007)], mw(0.006, 0.0025)) * 0.6)


# ===================================================================================== Citizens' Assemblies (Information)
@building('information', 'interior')
def hz_deliberation_hall(cv):
    cv.fill(vgrad('#f4f4f0', '#d8d8d0', 0.0, 0.50))
    S(cv, rect(0.24, 0.06, 0.76, 0.34), '#1e2a3a', bv=0.008, gl=0.4, sh=0.35)                              # the large screen
    S(cv, rect(0.26, 0.08, 0.74, 0.32), vgrad('#5ab0d8', '#2a6a9a', 0.08, 0.32), bv=0.003, gl=0.5, sh=0, ol=0.3)
    for i, h in enumerate((0.12, 0.18, 0.08)):
        cv.over('#f4f8fc', rect(0.34 + i * 0.12, 0.30 - h, 0.40 + i * 0.12, 0.30) * 0.85)
    cv.over(vgrad('#d8c098', '#a88a5a', 0.50, 1.0), band(0.50, 1.02))                                          # pale wood floor
    lectern(cv, 0.86, 0.66, 0.20, wood='#c8a878')
    # round tables, each with a circle of people in green chairs
    for (x, y, s) in ((0.24, 0.62, 0.16), (0.56, 0.60, 0.15), (0.38, 0.84, 0.20), (0.74, 0.84, 0.18)):
        for a in np.linspace(0, 2 * math.pi, 6, endpoint=False):
            px, py = x + s * 0.95 * math.cos(a), y + s * 0.45 * math.sin(a)
            S(cv, ell(px, py + s * 0.08, s * 0.16, s * 0.10), '#3a9a5a', bv=0.006, gl=0.3, sh=0.25)
            S(cv, ell(px, py - s * 0.06, s * 0.13, s * 0.11), ('#c84a3a', '#3a5a9a', '#e8b83a', '#5a4a6a', '#e8e4dc', '#2a7a7a')[int(a * 2) % 6], bv=0.006, gl=0.3, sh=0.2)
            S(cv, ell(px, py - s * 0.20, s * 0.08), SKINS[int(a * 3) % 5], bv=0.005, gl=0.3, sh=0.1)
        S(cv, ell(x, y, s * 0.62, s * 0.26), '#f4f2ec', bv=0.01, gl=0.4, sh=0.35)
        for k in (-1, 1):
            D(cv, rect(x + k * s * 0.2 - s * 0.08, y - s * 0.05, x + k * s * 0.2 + s * 0.08, y + s * 0.04), '#ffffff')


@wonder('information', 'city', flank=['trees'], tod='day', people='none', ground='#c8c0a8', splash=lambda cv: _iena_splash(cv))
def hz_palais_diena(cv):
    conc = '#d8ccb0'
    # the rotunda behind, its tall windows
    S(cv, rect(0.56, 0.14, 0.96 if ICON else 1.10, 0.66), vgrad(lighten(conc, 0.08), darken(conc, 0.2), 0.14, 0.66), bv=0.03, gl=0.3, sh=0.4)
    S(cv, rect(0.54, 0.11, 0.98 if ICON else 1.12, 0.15), lighten(conc, 0.1), bv=0.006, sh=0.3)
    D(cv, union(*[rect(x - 0.012, 0.20, x + 0.012, 0.58) for x in np.arange(0.62, 0.96 if ICON else 1.08, 0.06)]), '#5a6a7a', depth=-1)
    # the curved colonnade: slender columns that widen toward the top, a thin flat cornice
    xs = np.linspace(0.06, 0.70, 10) if ICON else np.linspace(-0.22, 0.80, 15)
    cv.over('#5a6672', poly([(xs[0], 0.31), (xs[-1], 0.36), (xs[-1], 0.78), (xs[0], 0.76)]) * 0.55)
    S(cv, poly([(xs[0] - 0.04, 0.24), (xs[-1] + 0.04, 0.30), (xs[-1] + 0.04, 0.33), (xs[0] - 0.04, 0.28)]), lighten(conc, 0.06), bv=0.008, gl=0.2, sh=0.4)
    for x in xs:
        t = (x - xs[0]) / (xs[-1] - xs[0])
        top = 0.28 + 0.05 * t + 0.012 * math.sin(t * math.pi)
        bot = 0.76 + 0.03 * t
        w0, w1 = 0.008 + 0.004 * t, 0.022 + 0.006 * t
        S(cv, poly([(x - w1, top), (x + w1, top), (x + w0, bot), (x - w0, bot)]), hgrad(lighten(conc, 0.15), darken(conc, 0.2), x - w1, x + w1), bv=0.004, gl=0.3, sh=0.3)
    # the broad steps
    S(cv, rect(lx(), 0.78, rx_(), 0.86), lighten(conc, 0.05), bv=0.006, sh=0.35)
    cv.over(darken(conc, 0.25), lines([((lx(), y), (rx_(), y)) for y in (0.80, 0.82, 0.84)], mw(0.005, 0.002)) * 0.6)


def _iena_splash(cv):
    # people of all ages with name badges climbing the steps; chestnut trees in flower
    for i, x in enumerate((-0.18, -0.08, 0.10, 0.26, 0.40, 0.58, 0.92, 1.06, 1.18)):
        P = figure(cv, x, 0.86 + 0.02 * (i % 2), 0.17, d=1 if i % 3 else -1, pose='climb' if i % 2 else 'walk',
                   coat=('#c84a3a', '#3a5a9a', '#e8b83a', '#5a4a6a', '#2a7a7a', '#8a6a4a', '#e8e4dc', '#4a8a4a', '#3a3a40')[i], legs='#2a2a30',
                   hat=('hair', 'bun', 'hair', 'long', 'hair', 'cap', 'hair', 'bun', 'hair')[i], hatc=('#2a1e16', '#c8c4b8', '#6a4a2a')[i % 3])
        D(cv, rect(P['n'][0] - 0.008, P['n'][1] + 0.025, P['n'][0] + 0.008, P['n'][1] + 0.035), '#ffffff')
    for x in (-0.24, 1.22):
        K.tree(cv, x, 0.86, 0.36, kind='round', leaf='#3a7a34')
        cv.over('#f8f0f0', union(*[ell(x + 0.08 * math.cos(a), 0.66 + 0.06 * math.sin(a), 0.008, 0.016) for a in np.linspace(0, 6.2, 12)]) * 0.9)


# ===================================================================================== Intergenerational Representation (Transhuman)
@building('transhuman', 'habitat')
def hz_future_design_council(cv):
    cv.over(vgrad('#e8ecf0', '#b8c0c8', 0.0, 0.60), band(-1, 0.60) * 0.85)                              # the curved white hall
    cv.over('#a8b0b8', union(*[arc(0.5, 1.4, 0.9 * k, 1.1 * k, 200, 340, mw(0.008, 0.003)) for k in (0.95, 1.1)]) * 0.6)
    cv.over(vgrad('#c8a070', '#8a6a42', 0.56, 1.0), band(0.56, 1.02))                                     # warm wood floor
    # a ring of seats; half of them glow pale blue, taken by figures of those not yet born
    for i, a in enumerate(np.linspace(0, 2 * math.pi, 10, endpoint=False)):
        x, y = 0.5 + 0.36 * math.cos(a + 0.3), 0.76 + 0.15 * math.sin(a + 0.3)
        ghost = (i % 2 == 0)
        col = '#8ad0ff' if ghost else '#7a5a3a'
        S(cv, rrect(x - 0.05, y - 0.10, x + 0.05, y + 0.01, 0.015), col if not ghost else '#bfe8ff', bv=0.008, gl=0.5, sh=0.3)
        S(cv, ell(x, y + 0.01, 0.06, 0.025), col, bv=0.006, gl=0.4, sh=0.25)
        if ghost:
            m = union(ell(x, y - 0.14, 0.03, 0.035), ell(x, y - 0.06, 0.045, 0.06) * band(-9, y - 0.02))
            cv.add('#9ad8ff', blur(m, 0.006) * 0.7)
            cv.glow(m, '#7ac8ff', 0.04, 0.6)
        else:
            S(cv, ell(x, y - 0.14, 0.028, 0.032), SKINS[i % 5], bv=0.006, gl=0.3, sh=0.1)
            S(cv, ell(x, y - 0.06, 0.042, 0.055) * band(-9, y - 0.02), ('#c84a3a', '#3a5a9a', '#e8b83a', '#2a7a7a', '#5a4a6a')[i % 5], bv=0.008, gl=0.3, sh=0.15)
    S(cv, ell(0.5, 0.76, 0.12, 0.05), '#f4f2ec', bv=0.01, gl=0.4, sh=0.3)


@building('transhuman', 'space')
def hz_generations_chamber(cv):
    win = ell(0.5, 0.62, 0.62, 0.56) * band(-9, 0.60)
    cv.over(vgrad('#1a2236', '#0a0e18', 0.0, 1.0), sub(rect(-0.1, -0.1, 1.1, 1.1), win))
    S(cv, sub(ell(0.5, 0.62, 0.64, 0.58), ell(0.5, 0.62, 0.60, 0.54)) * band(-9, 0.60), '#8a929c', bv=0.01, gl=0.6, sh=0.3)
    cv.over(vgrad('#1e2a44', '#0e1424', 0.60, 1.0), band(0.60, 1.02))
    S(cv, ell(0.5, 0.94, 0.48, 0.12) * band(-9, 0.94), '#2a3656', bv=0.01, gl=0.3, sh=0.2)                    # the semicircular dais
    # a row of empty high-backed seats, each lit from above
    for i, x in enumerate(np.linspace(0.16, 0.84, 5)):
        y = 0.80 - 0.03 * (1 - abs(x - 0.5) * 2)
        cv.add('#e8f0ff', blur(poly([(x - 0.02, 0.0), (x + 0.02, 0.0), (x + 0.08, y + 0.02), (x - 0.08, y + 0.02)]), 0.02) * 0.22)
        S(cv, union(rrect(x - 0.05, y - 0.26, x + 0.05, y - 0.06, 0.04), rect(x - 0.06, y - 0.07, x + 0.06, y - 0.03)), vgrad('#3a5aa8', '#1a2a5a', y - 0.26, y), bv=0.014, gl=0.6, sh=0.35)
        D(cv, rrect(x - 0.035, y - 0.24, x + 0.035, y - 0.09, 0.03), '#c8d4f0')
        S(cv, rect(x - 0.045, y - 0.03, x + 0.045, y), '#8a929c', bv=0.004, gl=0.6, sh=0.3)


if __name__ == '__main__':
    run('icons_r11_rf', ICONS, 'r11_rf', procs=4)
