"""Round 11 "Grandeur" - thread RM, the Trek: daughter colonies, frontier settlement, diasporas, guest work and founder
populations (14 icons, 4 World / National Wonders with splashes, 2 units).

    python icons_r11_rm.py [ids] [--procs 4]                                -> art/out/r11_rm/icon, big, sheets, lint
    $env:PAINT_MODE='splash'; python icons_r11_rm.py; Remove-Item Env:PAINT_MODE     -> the 4 splashes

Painter r11-art-b2, 2026-11-28. Wonders hand-drawn as themselves. Houses of worship are shown as architecture only
(the synagogue's splash is its candle-lit hall, empty); no flags, no protected emblems (the reception centre has a
blue water tank, not a flag). Own motifs at the top (figure copied from icons_r11_wm, olive from icons_r11_um).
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


# ===================================================================================== own motifs
MORE_POSES = {
    'point': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                  a1=[(0.16, 0.76), (0.32, 0.84)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
    'offer': dict(h=(0.02, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                  a1=[(0.16, 0.64), (0.30, 0.66)], a2=[(0.12, 0.64), (0.26, 0.62)]),
    'bend': dict(h=(0.22, 0.66), n=(0.16, 0.60), p=(-0.02, 0.44), l1=[(0.06, 0.22), (0.06, 0.0)], l2=[(-0.04, 0.22), (-0.06, 0.0)],
                 a1=[(0.24, 0.46), (0.30, 0.34)], a2=[(0.20, 0.46), (0.26, 0.34)]),
    'case': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.03, 0.24), (0.05, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                 a1=[(0.06, 0.62), (0.08, 0.44)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
}
HATM_KINDS = ('top', 'boater', 'bowler', 'wig', 'toque', 'basin', 'bonnet', 'long', 'bun', 'coif', 'veil', 'skull', 'futou', 'tonsure', 'feather')


def figure(cv, cx, base, s, d=1, pose='stand', coat='#7a3a2a', legs=None, robe=None, skin=None, hat='hair', hatc=None, armc=None, sh=0.2):
    """A person (copied from icons_r11_wm.figure): round-8 hats, extra poses, robe = a long robe down to the feet."""
    J = dict(MORE_POSES.get(pose) or POSES.get(pose)) if isinstance(pose, str) else dict(pose)
    P, T = pz(cx, base, s, d, **J)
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
              vgrad(lighten(robe, 0.08), darken(robe, 0.2), n_[1], hem), bv=s * 0.04, gl=0.2, sh=sh, ol=0.5)

    def mid():
        if hat in HEADGEAR and hat not in ('none',):
            headgear(cv, hat, hx, hy, s, d, hatc)
        elif top is not None:
            KP.put_on(cv, hat, top, hc, hx, hy, hr, d, skin)
    _fig(cv, P, s, coat, legc=legs, armc=armc, skin=skin, feet='#2a2018', mid=mid, before=before)
    return P


def olive(cv, x, base, h, leaf='#8a9a6a'):
    """a gnarled olive: a twisted split trunk, a loose silver-green crown of many small clumps"""
    thin(cv, union(line([(x, base), (x - h * 0.10, base - h * 0.35), (x - h * 0.02, base - h * 0.55)], h * 0.09), line([(x, base), (x + h * 0.10, base - h * 0.30), (x + h * 0.16, base - h * 0.50)], h * 0.07)), '#6a5a4a', sh=0.2)
    blobs = [(-0.26, 0.58, 0.14), (-0.10, 0.70, 0.16), (0.08, 0.76, 0.15), (0.24, 0.64, 0.14), (0.02, 0.56, 0.13), (-0.18, 0.80, 0.11), (0.20, 0.84, 0.10)]
    S(cv, union(*[ell(x + dx * h, base - dy * h, r * h, r * h * 0.8) for dx, dy, r in blobs]), vgrad(lighten(leaf, 0.15), darken(leaf, 0.2), base - h, base - h * 0.4), bv=0.01, gl=0.2, sh=0.25)
    cv.add('#e8f0e0', union(*[ell(x + (dx - 0.04) * h, base - (dy + 0.04) * h, r * h * 0.4, r * h * 0.25) for dx, dy, r in blobs]) * 0.25)


def cypress(cv, x, base, h):
    S(cv, ell(x, base - h * 0.5, h * 0.09, h * 0.5), vgrad('#3a6a3a', '#1a3a20', base - h, base), bv=0.01, gl=0.2, sh=0.25)


def rarch(cx, spring, w, bottom):
    return union(rect(cx - w / 2, spring, cx + w / 2, bottom), ell(cx, spring, w / 2, w / 2) * band(-9, spring + 0.002))


def doric_temple(cv, x0, x1, base, h, col='#d8a85a', side=0.0, nside=0, painted=False):
    """a Doric temple front from x0 to x1 (six columns, entablature, intact pediment) standing on its crepis at base;
    side > 0 adds a receding flank of nside columns to the right"""
    w = x1 - x0
    top = base - h
    lt, dk = lighten(col, 0.12), darken(col, 0.28)
    if side:
        S(cv, poly([(x1, base), (x1 + side, base - h * 0.06), (x1 + side, top + h * 0.1), (x1, top)]), darken(col, 0.18), bv=0.006, sh=0.3)
        for k in range(nside):
            t = (k + 0.5) / nside
            xx = x1 + side * t
            S(cv, rect(xx - w * 0.022 * (1 - 0.3 * t), top + h * 0.17 + h * 0.06 * t, xx + w * 0.022 * (1 - 0.3 * t), base - h * 0.06 * t - h * 0.04), vgrad(col, dk, top, base), bv=0.004, gl=0.2, sh=0.2)
        S(cv, poly([(x1, top), (x1 + side, top + h * 0.1), (x1 + side, top + h * 0.2), (x1, top + h * 0.16)]), col, bv=0.004, sh=0.25)
        S(cv, poly([(x0 + w / 2, top - h * 0.24), (x1, top + h * 0.02), (x1 + side, top + h * 0.11), (x0 + w / 2 + side, top - h * 0.15)]), vgrad('#c87a52', '#8a4a30', top - h * 0.24, top + h * 0.1), bv=0.006, sh=0.25)
    for k in range(3):                                                         # crepis: three steps
        S(cv, rect(x0 - 0.012 * (3 - k), base - h * 0.04 * (k + 1), x1 + 0.012 * (3 - k), base - h * 0.04 * k), vgrad(lt, dk, base - h * 0.12, base), bv=0.003, sh=0.25)
    cb, ct = base - h * 0.12, top + h * 0.17
    D(cv, rect(x0 + w * 0.02, ct, x1 - w * 0.02, cb), darken(col, 0.45), depth=-1)
    for k in range(6):
        xx = x0 + w * (0.08 + 0.84 * k / 5)
        S(cv, poly([(xx - w * 0.048, cb), (xx + w * 0.048, cb), (xx + w * 0.038, ct), (xx - w * 0.038, ct)]), hgrad(lt, dk, xx - w * 0.05, xx + w * 0.05), bv=0.004, gl=0.25, sh=0.25)
        S(cv, rect(xx - w * 0.055, ct - h * 0.03, xx + w * 0.055, ct), lt, bv=0.003, sh=0.2)
    S(cv, rect(x0, top + h * 0.02, x1, ct - h * 0.03), vgrad(lt, col, top, ct), bv=0.004, gl=0.2, sh=0.3)       # entablature
    cv.over(dk, lines([((x0 + w * t, top + h * 0.075), (x0 + w * t, ct - h * 0.035)) for t in np.arange(0.03, 1.0, 0.06)], mw(0.006, 0.0025)) * 0.6)
    ped = poly([(x0 - 0.005, top + h * 0.025), (x0 + w / 2, top - h * 0.24), (x1 + 0.005, top + h * 0.025)])
    S(cv, ped, vgrad(lt, col, top - h * 0.24, top), bv=0.006, gl=0.2, sh=0.3)
    D(cv, poly([(x0 + w * 0.08, top + h * 0.01), (x0 + w / 2, top - h * 0.19), (x1 - w * 0.08, top + h * 0.01)]), '#3a5a9a' if painted else darken(col, 0.12))
    if painted:
        D(cv, union(*[ell(x0 + w * t, top - h * 0.04 - h * 0.14 * (1 - abs(t - 0.5) * 2) * 0.6, w * 0.025, h * 0.04) for t in (0.3, 0.42, 0.58, 0.7)]), '#c8603a')


def tent(cv, cx, base, w, h, col='#f2f2ee'):
    S(cv, poly([(cx - w / 2, base), (cx - w * 0.36, base - h * 0.7), (cx, base - h), (cx + w * 0.36, base - h * 0.7), (cx + w / 2, base)]),
      vgrad('#ffffff', darken(col, 0.18), base - h, base), bv=0.012, gl=0.3, sh=0.4)
    D(cv, poly([(cx - w * 0.1, base), (cx, base - h * 0.55), (cx + w * 0.1, base)]), '#5a6470', depth=-1)
    cv.over(darken(col, 0.25), lines([((cx, base - h), (cx - w * 0.36, base - h * 0.7)), ((cx, base - h), (cx + w * 0.36, base - h * 0.7))], mw(0.006, 0.0025)) * 0.6)


def suitcase(cv, cx, base, w, col='#a8805a'):
    h = w * 0.7
    S(cv, rrect(cx - w / 2, base - h, cx + w / 2, base, w * 0.08), vgrad(lighten(col, 0.1), darken(col, 0.2), base - h, base), bv=0.006, gl=0.3, sh=0.35)
    D(cv, arc(cx, base - h, w * 0.14, w * 0.1, 180, 360, mw(0.008, 0.003)), '#3a2a1a')
    D(cv, rect(cx - w / 2, base - h * 0.55, cx + w / 2, base - h * 0.45), darken(col, 0.25))


def goat(cv, cx, base, s, d=1, col='#e8e0d0'):
    for k in (-0.2, -0.1, 0.16, 0.24):
        thin(cv, line([(cx + d * k * s, base - s * 0.25), (cx + d * k * s, base)], mw(0.012, 0.005)), darken(col, 0.4))
    S(cv, union(ell(cx, base - s * 0.34, s * 0.30, s * 0.13), ell(cx + d * s * 0.34, base - s * 0.48, s * 0.08, s * 0.07),
                taper([(cx + d * s * 0.22, base - s * 0.36), (cx + d * s * 0.32, base - s * 0.46)], s * 0.10, s * 0.07)), col, bv=s * 0.05, gl=0.3, sh=0.35)
    thin(cv, line(bez((cx + d * s * 0.32, base - s * 0.54), (cx + d * s * 0.28, base - s * 0.66), (cx + d * s * 0.20, base - s * 0.64), 8), mw(0.01, 0.004)), '#6a5a4a', sh=0)
    D(cv, poly([(cx + d * s * 0.38, base - s * 0.42), (cx + d * s * 0.40, base - s * 0.34), (cx + d * s * 0.36, base - s * 0.40)]), darken(col, 0.3))


def chandelier(cv, cx, cy, s, col='#d8a84a'):
    thin(cv, line([(cx, cy - s * 2.0), (cx, cy)], mw(0.006, 0.0025)), darken(col, 0.3), sh=0)
    S(cv, union(ell(cx, cy + s * 0.15, s * 0.12, s * 0.18), ell(cx, cy - s * 0.15, s * 0.07, s * 0.1)), col, bv=0.006, gl=0.8, sh=0.2)
    for r, n, dy in ((s * 0.85, 9, 0.05), (s * 0.55, 7, -0.25)):
        cv.over(darken(col, 0.2), ell(cx, cy + s * dy, r, r * 0.18) * (1 - ell(cx, cy + s * dy, r - mw(0.01, 0.004), r * 0.18 - mw(0.01, 0.004))))
        for k in range(n):
            a = 2 * math.pi * k / n
            x, y = cx + r * math.cos(a), cy + s * dy + r * 0.18 * math.sin(a)
            cv.glow(ell(x, y - s * 0.12, s * 0.035, s * 0.06), '#ffcc66', s * 0.25, 0.8)
            cv.over('#fff4c8', ell(x, y - s * 0.12, s * 0.025, s * 0.05))


# ===================================================================================== buildings
@building('ancient', 'country', tod='day', ground='#a89a5a')
def hz_founders_heroon(cv):
    lime = '#ece2c8'
    cypress(cv, 0.12, 0.84, 0.50)
    cypress(cv, 0.88, 0.84, 0.46)
    S(cv, rect(0.20, 0.72, 0.80, 0.84), vgrad(lighten(lime, 0.05), darken(lime, 0.2), 0.72, 0.84), bv=0.008, sh=0.4)    # the podium
    S(cv, rect(0.26, 0.30, 0.74, 0.72), darken(lime, 0.35), bv=0.006, sh=0.3)
    D(cv, rect(0.36, 0.38, 0.64, 0.72), '#4a3e30', depth=-1)
    for x in (0.31, 0.69):
        S(cv, rect(x - 0.035, 0.36, x + 0.035, 0.72), hgrad(lighten(lime, 0.1), darken(lime, 0.22), x - 0.035, x + 0.035), bv=0.01, gl=0.25, sh=0.3)
        S(cv, rect(x - 0.05, 0.33, x + 0.05, 0.36), lime, bv=0.004, sh=0.2)
    S(cv, rect(0.22, 0.28, 0.78, 0.33), lime, bv=0.006, sh=0.3)
    S(cv, poly([(0.20, 0.285), (0.50, 0.14), (0.80, 0.285)]), vgrad(lighten(lime, 0.06), darken(lime, 0.15), 0.14, 0.29), bv=0.01, sh=0.35)
    D(cv, poly([(0.28, 0.27), (0.50, 0.17), (0.72, 0.27)]), darken(lime, 0.1))
    S(cv, poly([(0.18, 0.84), (0.82, 0.84), (0.90, 0.96), (0.10, 0.96)]), vgrad('#f4ecd8', '#b8ae98', 0.84, 0.96), bv=0.008, gl=0.2, sh=0.4)   # the grave slab
    wreath(cv, 0.50, 0.90, 0.10, leaf='#4f8a3a', ry=0.045, n=8)


@building('medieval', 'country', tod='day')
def hz_tuntian_garrison_farm(cv):
    earth, tile = '#b89a6a', '#5a6068'
    cv.over(vgrad('#8ac0a0', '#4a8a5a', 0.66, 1.0), band(0.66, 1.02))                 # rice paddies in front
    cv.over('#cfe8f0', lines([((-0.1, y), (1.1, y + 0.01)) for y in (0.74, 0.84, 0.94)], mw(0.012, 0.005)) * 0.5)
    cv.over('#3a7a3a', lines([((x, y), (x + 0.004, y - 0.025)) for y in (0.80, 0.90, 0.99) for x in np.arange(0.02, 1.0, 0.035)], mw(0.008, 0.003)) * 0.8)
    for x, w in ((0.36, 0.30), (0.62, 0.26)):                                          # roofs of the compound behind its wall
        S(cv, poly([(x - w / 2 - 0.02, 0.48), (x - w / 2 + 0.03, 0.40), (x + w / 2 - 0.03, 0.40), (x + w / 2 + 0.02, 0.48)]), vgrad('#7a8088', '#3a4048', 0.40, 0.48), bv=0.006, sh=0.3)
        cv.over('#2a2e34', lines([((xx, 0.405), (xx + 0.01, 0.48)) for xx in np.arange(x - w / 2, x + w / 2, 0.025)], mw(0.004, 0.0018)) * 0.5)
    S(cv, rect(0.08, 0.48, 0.78, 0.68), vgrad(lighten(earth, 0.08), darken(earth, 0.2), 0.48, 0.68), bv=0.008, gl=0.1, sh=0.35)   # rammed-earth wall
    cv.over(darken(earth, 0.3), lines([((0.08, y), (0.78, y)) for y in np.arange(0.52, 0.68, 0.035)], mw(0.004, 0.0018)) * 0.5)
    S(cv, poly([(0.06, 0.49), (0.80, 0.49), (0.78, 0.46), (0.08, 0.46)]), tile, bv=0.004, sh=0.25)
    D(cv, rect(0.34, 0.56, 0.44, 0.68), '#3a2a1a', depth=-1)                          # the gate
    S(cv, poly([(0.31, 0.56), (0.39, 0.52), (0.47, 0.56)]), tile, bv=0.004, sh=0.2)
    S(cv, rect(0.78, 0.22, 0.92, 0.68), vgrad(lighten(earth, 0.06), darken(earth, 0.22), 0.22, 0.68), bv=0.008, sh=0.4)   # the watchtower
    D(cv, rect(0.83, 0.32, 0.87, 0.40), '#2a2018', depth=-1)
    S(cv, poly([(0.74, 0.23), (0.85, 0.12), (0.96, 0.23)]), vgrad('#7a8088', '#3a4048', 0.12, 0.23), bv=0.008, sh=0.3)
    for k, a in enumerate((-14, -6, 4, 12)):                                           # a stack of spears by the gate
        spear(cv, 0.52 + 0.012 * k, 0.56, 0.24, ang=a, shaft='#7a5a34')


@building('medieval', 'town', tod='day')
def hz_diaspora_merchants_hall(cv):
    brick = '#a84a36'
    for x, c in ((0.12, '#c8a87a'), (0.88, '#8a5a4a')):                                # narrow neighbours
        house(cv, x, 0.88, 0.20, 0.50, wall=c, roof='gable', roofc='#5a4a42', windows='rows', storeys=3, door=False)
    steps = [(0.24, 0.38), (0.24, 0.32), (0.30, 0.32), (0.30, 0.25), (0.36, 0.25), (0.36, 0.18), (0.42, 0.18), (0.42, 0.11), (0.58, 0.11),
             (0.58, 0.18), (0.64, 0.18), (0.64, 0.25), (0.70, 0.25), (0.70, 0.32), (0.76, 0.32), (0.76, 0.38)]
    S(cv, union(rect(0.24, 0.38, 0.76, 0.88), poly(steps + [(0.76, 0.40), (0.24, 0.40)])), vgrad(lighten(brick, 0.08), darken(brick, 0.22), 0.11, 0.88), bv=0.008, gl=0.15, sh=0.45)
    cv.over(darken(brick, 0.35), lines([((0.24, y), (0.76, y)) for y in np.arange(0.14, 0.88, 0.025)], mw(0.004, 0.0018)) * union(rect(0.24, 0.38, 0.76, 0.88), poly(steps)) * 0.3)
    D(cv, union(*[rect(x0, y, x1, y + 0.012) for (x0, y), (x1, _) in zip(steps[1::2], steps[2::2])]), '#f2ede0')
    for r, y in enumerate((0.22, 0.34, 0.48, 0.62)):                                  # white-framed windows; the loading doors stacked in the middle
        for x in ((0.50,) if r == 0 else (0.33, 0.50, 0.67)):
            D(cv, rect(x - 0.045, y, x + 0.045, y + 0.08), '#f2ede0')
            D(cv, rect(x - 0.035, y + 0.01, x + 0.035, y + 0.07), '#2a1e1a' if x == 0.50 else '#3a4a5a', depth=-1)
    S(cv, rect(0.48, 0.10, 0.52, 0.14), '#5a3a22', bv=0.004, sh=0.2)                  # the hoist beam with rope and hook
    S(cv, rect(0.50, 0.105, 0.64, 0.13), '#6a4424', bv=0.004, sh=0.3)
    thin(cv, line([(0.62, 0.13), (0.62, 0.40)], mw(0.006, 0.0025)), '#c8b080', sh=0.1)
    thin(cv, arc(0.615, 0.41, 0.012, 0.014, 0, 200, mw(0.008, 0.003)), IRON, sh=0.1)
    D(cv, union(rect(0.44, 0.74, 0.56, 0.88), ell(0.50, 0.74, 0.06, 0.03)), '#3a2618', depth=-1)
    for x, y in ((0.26, 0.86), (0.36, 0.86), (0.31, 0.79)):                            # canvas bales and a small chest at the door
        S(cv, rrect(x - 0.05, y - 0.04, x + 0.05, y + 0.04, 0.012), '#e0d4b8', bv=0.008, gl=0.2, sh=0.35)
        D(cv, rect(x - 0.006, y - 0.04, x + 0.006, y + 0.04), '#8a6a3a')
    S(cv, rrect(0.64, 0.80, 0.76, 0.88, 0.01), '#6a3a1e', bv=0.008, gl=0.4, sh=0.4)
    D(cv, rect(0.64, 0.82, 0.76, 0.83), '#c8a24a')
    cv.over('#8a8478', band(0.88, 1.02))


@building('atomic', 'town', tod='day')
def hz_labour_recruitment_office(cv):
    conc = '#c4c0b8'
    S(cv, rect(0.04, 0.36, 0.74, 0.80), vgrad(lighten(conc, 0.06), darken(conc, 0.18), 0.36, 0.80), bv=0.006, gl=0.15, sh=0.45)   # the low office
    S(cv, rect(0.02, 0.33, 0.76, 0.37), darken(conc, 0.15), bv=0.004, sh=0.3)
    cv.over(darken(conc, 0.2), lines([((x, 0.37), (x, 0.80)) for x in np.arange(0.12, 0.74, 0.12)], mw(0.004, 0.0018)) * 0.4)
    D(cv, union(rect(0.08, 0.48, 0.22, 0.60), rect(0.54, 0.48, 0.70, 0.60)), '#3a4a5a', depth=-1)
    D(cv, rect(0.30, 0.54, 0.46, 0.80), '#2a2e34', depth=-1)
    S(cv, ell(0.38, 0.45, 0.055), '#f4f2ea', bv=0.01, gl=0.4, sh=0.3)                # the round clock
    D(cv, ring(0.38, 0.45, 0.055, 0.055, mw(0.01, 0.004)), '#2a2a2a')
    cv.over('#1a1a1a', lines([((0.38, 0.45), (0.38, 0.41)), ((0.38, 0.45), (0.41, 0.46))], mw(0.008, 0.003)))
    cv.over('#8a8a84', band(0.80, 1.02))
    coats = ('#3a3a42', '#5a4a3a', '#2a3a4a', '#4a4a3a', '#3a3a3a')
    for i, x in enumerate((0.50, 0.60, 0.70, 0.80, 0.90)):                            # the queue, each man with a cardboard suitcase
        s = 0.40 - 0.01 * i
        P = figure(cv, x, 0.94, s, d=-1, pose='case', coat=coats[i], legs='#2a2a2e', hat=('cap', 'hair', 'cap', 'beret', 'hair')[i], hatc='#3a3a3a')
        hx, hy = P['a1'][1]
        suitcase(cv, hx, 0.94, 0.09 - 0.004 * i, col='#b8946a')


@building('atomic', 'interior')
def hz_remittance_office(cv):
    S(cv, rect(-0.02, 0.56, 1.02, 1.02), vgrad('#6a5038', '#3a2a1e', 0.56, 1.0), bv=0.004, sh=0.3)   # the counter
    S(cv, rect(-0.02, 0.54, 1.02, 0.58), '#8a6a4a', bv=0.004, gl=0.3, sh=0.3)
    env = rot(rect(0.10, 0.30, 0.70, 0.70), 8, 0.40, 0.50)                            # the envelope, flap open
    S(cv, env, '#f2e8cc', bv=0.01, gl=0.2, sh=0.45)
    S(cv, rot(poly([(0.10, 0.30), (0.70, 0.30), (0.40, 0.12)]), 8, 0.40, 0.50), '#e6d8b8', bv=0.008, gl=0.2, sh=0.3)
    cv.over('#c8b890', rot(lines([((0.10, 0.70), (0.40, 0.48)), ((0.70, 0.70), (0.40, 0.48))], mw(0.006, 0.0025)), 8, 0.40, 0.50) * 0.7)
    for i, (x, y, c) in enumerate(((0.60, 0.56, '#c83a3a'), (0.52, 0.56, '#2a6ab0'))):  # two foreign stamps, perforated edges
        m = rot(rect(x - 0.035, y - 0.04, x + 0.035, y + 0.04), 8, 0.40, 0.50)
        S(cv, m, '#fffaf0', bv=0.003, sh=0.15, ol=0.3)
        D(cv, rot(rect(x - 0.025, y - 0.03, x + 0.025, y + 0.03), 8, 0.40, 0.50), c, gl=0.3)
        D(cv, rot(ell(x, y, 0.012), 8, 0.40, 0.50), '#f2e8cc')
    cv.over('#4a4a5a', rot(arc(0.64, 0.62, 0.07, 0.05, 160, 340, mw(0.008, 0.003)), 8, 0.40, 0.50) * 0.6)    # a postmark
    note = rot(poly([(0.16, 0.18), (0.50, 0.14), (0.54, 0.40), (0.20, 0.44)]), -6, 0.35, 0.29)                # the folded banknote coming out
    S(cv, note, vgrad('#9ad0a0', '#4a8a5a', 0.16, 0.44), bv=0.008, gl=0.3, sh=0.35)
    D(cv, rot(ell(0.35, 0.29, 0.05, 0.06), -6, 0.35, 0.29), '#c8e8c8', gl=0.3)
    D(cv, rot(rect(0.20, 0.20, 0.50, 0.38), -6, 0.35, 0.29) * (1 - rot(rect(0.22, 0.22, 0.48, 0.36), -6, 0.35, 0.29)), '#2a6a3a')
    for k, (x, y) in enumerate(((0.70, 0.80), (0.80, 0.84), (0.86, 0.76), (0.62, 0.88))):   # copper coins spilling out
        S(cv, ell(x, y, 0.06, 0.035), rgrad(x - 0.02, y - 0.01, 0.07, '#f0a870', '#8a4a24'), bv=0.01, gl=0.7, sh=0.4)
        D(cv, ell(x, y, 0.04, 0.022), '#c87a48', gl=0.6)


@building('atomic', 'country', tod='day', ground='#8a9a6a')
def hz_refugee_reception_centre(cv):
    for i, x in enumerate((0.14, 0.34, 0.54, 0.74)):                                    # a row of white tents
        tent(cv, x, 0.66 - 0.02 * (i % 2), 0.20, 0.20)
    S(cv, rect(0.80, 0.42, 0.96, 0.62), vgrad('#7ab8e8', '#2a6aa8', 0.42, 0.62), bv=0.016, gl=0.5, sh=0.4)   # a pale blue water tank on legs
    S(cv, ell(0.88, 0.42, 0.08, 0.02), '#9ad0f4', bv=0.006, gl=0.5, sh=0.1)
    for x in (0.82, 0.94):
        S(cv, rect(x - 0.008, 0.62, x + 0.008, 0.74), '#6a7480', bv=0.003, sh=0.2)
    S(cv, rect(0.06, 0.74, 0.50, 0.84), '#d8dce0', bv=0.008, sh=0.35)                 # the field kitchen: a counter, two kettles, steam
    for x in (0.16, 0.30):
        S(cv, union(ell(x, 0.72, 0.055, 0.04), rect(x - 0.05, 0.68, x + 0.05, 0.72)), '#6a7480', bv=0.01, gl=0.6, sh=0.3)
        K.puff(cv, x, 0.62, 0.035, 3)
    S(cv, rect(0.04, 0.70, 0.52, 0.72), '#3a6a9a', bv=0.003, sh=0.2)
    for x in np.arange(0.02, 1.0, 0.08):                                               # the low fence
        thin(cv, line([(x, 0.92), (x, 0.84)], mw(0.012, 0.005)), '#8a8e96', sh=0.2)
    thin(cv, lines([((0.0, 0.86), (1.0, 0.86)), ((0.0, 0.90), (1.0, 0.90))], mw(0.008, 0.003)), '#9aa0a8', sh=0.1)
    figure(cv, 0.62, 0.84, 0.18, d=-1, pose='offer', coat='#e8e8e4', legs='#3a4a6a', hat='hair')
    figure(cv, 0.70, 0.85, 0.15, d=1, coat='#7a5a4a', robe='#5a4a6a', hat='veil', hatc='#c8b8a0')


@building('transhuman', 'space')
def hz_settler_exchange(cv):
    def torus(cx, cy, rx, ry, col):
        S(cv, ring(cx, cy, rx, ry, rx * 0.30), vgrad('#ffffff', darken(col, 0.4), cy - ry, cy + ry), bv=rx * 0.12, gl=0.8, sh=0.4)
        D(cv, ring(cx, cy, rx, ry, rx * 0.06), '#3ab8b0', gl=0.8)
        cv.add('#7ae8e0', ring(cx, cy, rx, ry, rx * 0.04) * 0.5)
        S(cv, ell(cx, cy, rx * 0.16, ry * 0.2), '#c8ccd2', bv=0.008, gl=0.6, sh=0.2)
        thin(cv, lines([((cx - rx * 0.85, cy), (cx + rx * 0.85, cy)), ((cx, cy - ry * 0.85), (cx, cy + ry * 0.85))], mw(0.008, 0.003)), '#c8ccd2', sh=0.1)
    cv.add('#2a3a6a', ell(0.5, 0.5, 0.7, 0.6, soft=30) * 0.5)
    K.planet(cv, 0.84, 0.92, 0.22, 'earth')
    torus(0.27, 0.66, 0.23, 0.15, '#c8ccd2')
    torus(0.74, 0.30, 0.21, 0.14, '#c8ccd2')
    pts = bez((0.40, 0.56), (0.46, 0.18), (0.58, 0.28), 9)                             # the arc of capsules between them
    cv.add('#3ab8b0', line(bez((0.40, 0.56), (0.46, 0.18), (0.58, 0.28), 24), mw(0.008, 0.003)) * 0.5)
    for i, (x, y) in enumerate(pts[1:-1]):
        cv.glow(ell(x, y, 0.016), '#7ae8e0', 0.03, 0.8)
        S(cv, ell(x, y, 0.018, 0.014), '#f2f8f8', bv=0.004, gl=0.8, sh=0.1, ol=0.4)


@building('transhuman', 'habitat')
def hz_colony_demography_institute(cv):
    cv.fill(vgrad('#3a4048', '#1e2228', 0.0, 1.0))
    win = ell(0.5, -0.05, 0.62, 0.36)                                                    # the habitat window: green land curving up
    cv.over(vgrad('#8ab8d8', '#e8f0e4', 0.0, 0.3), win)
    cv.over('#6a9a52', ell(0.5, 0.9, 1.1, 0.72) * win)
    cv.over('#82a868', ell(0.5, 1.0, 1.0, 0.75) * win)
    S(cv, ring(0.5, -0.05, 0.62, 0.36, 0.03), '#5a646e', bv=0.008, gl=0.4, sh=0.3)
    scr = poly([(0.10, 0.40), (0.50, 0.36), (0.90, 0.40), (0.88, 0.80), (0.50, 0.77), (0.12, 0.80)])   # the curved console screen
    S(cv, scr, '#0a1418', bv=0.01, gl=0.6, sh=0.4)
    for k in range(8):                                                                  # a population pyramid of glowing bars
        y = 0.73 - k * 0.042
        w = 0.32 * (1 - k / 9) ** 0.8 + 0.02
        cv.over('#30c8c0', rect(0.49 - w, y - 0.016, 0.49, y + 0.016))
        cv.over('#ffb040', rect(0.51, y - 0.016, 0.51 + w * (0.95 if k < 6 else 1.1), y + 0.016))
    cv.glow(scr, '#3ac8c0', 0.03, 0.25)
    S(cv, rect(0.04, 0.82, 0.96, 0.90), '#4a525c', bv=0.008, gl=0.4, sh=0.4)


# ===================================================================================== wonders
def _concordia_ridge(cv):
    doric_temple(cv, -0.24, -0.06, 0.62, 0.20, col='#c89850')                          # the temple of Hera further along the ridge
    doric_temple(cv, 1.08, 1.22, 0.64, 0.16, col='#c09048')
    for x in (-0.02, 1.03, 1.24):                                                       # almond trees in blossom
        thin(cv, line([(x, 0.80), (x - 0.01, 0.70)], 0.012), '#5a4a3a', sh=0.2)
        S(cv, union(ell(x, 0.66, 0.06, 0.05), ell(x - 0.04, 0.70, 0.04, 0.03), ell(x + 0.04, 0.70, 0.04, 0.03)), '#f4ecf0', bv=0.01, gl=0.3, sh=0.2)
    for x, c in ((-0.12, '#f2ede0'), (-0.17, '#c8603a'), (1.14, '#e8e0cc')):
        figure(cv, x, 0.93, 0.18, d=1 if x < 0.5 else -1, pose='walk', coat=c, robe=c, hat='hair')


@wonder('ancient', 'coast', people='none', splash=_concordia_ridge, tod='day', horizon=0.52, ground='#c8a868')
def hz_valley_of_the_temples(cv):
    S(cv, poly([(lx(-0.02), 0.62), (0.30, 0.58), (0.70, 0.57), (rx_(-0.02), 0.60), (rx_(-0.02), 1.02), (lx(-0.02), 1.02)]), vgrad('#c8a868', '#8a7040', 0.57, 1.0), bv=0.01, sh=0.2)   # the ridge
    doric_temple(cv, 0.14, 0.62, 0.66, 0.42, col='#d8a85a', side=0.26, nside=8, painted=not ICON)
    for x, h in ((0.08, 0.30), (0.92, 0.26), (0.70, 0.20)):
        olive(cv, x, 0.86 + (0.04 if x == 0.70 else 0.0), h)
    cv.over('#a88a50', lines([((x, 0.74), (x + 0.03, 0.76)) for x in np.arange(lx(0.02), rx_(0.02), 0.07)], mw(0.006, 0.0025)) * 0.4)


def _biertan_village(cv):
    for k, x in enumerate(np.arange(L0, -0.04, 0.1)):
        house(cv, x, 0.94 - 0.02 * (k % 2), 0.10, 0.10, wall='#e8dcc0', roof='gable', roofc='#b85a3a', windows='rows', door=True)
    for k, x in enumerate(np.arange(1.04, L1, 0.1)):
        house(cv, x, 0.94 - 0.02 * (k % 2), 0.10, 0.10, wall='#f0e4c8', roof='gable', roofc='#a8503a', windows='rows', door=True)
    horse(cv, 1.10, 0.97, 0.10, d=-1, col='#6a4a2a', legs='walk')                      # an ox-cart of grain coming up
    S(cv, rect(1.14, 0.88, 1.24, 0.93), '#8a6034', bv=0.004, sh=0.3)
    S(cv, ell(1.19, 0.88, 0.05, 0.03) * band(-9, 0.885), '#e8c050', bv=0.006, gl=0.3, sh=0.2)
    wheel(cv, 1.19, 0.94, 0.025, col='#4a3020', spokes=6)


@wonder('medieval', 'country', people='none', splash=_biertan_village, tod='day', ground='#7a9a4a')
def hz_biertan_fortified_church(cv):
    stone, tile = '#b8b0a2', '#b85a3a'
    S(cv, union(ell(0.5, 0.92, 0.62 if ICON else 1.0, 0.40) * band(-9, 0.95), rect(lx(-0.02), 0.90, rx_(-0.02), 1.02)), vgrad('#8aaa52', '#4a6a2a', 0.52, 1.0), bv=0.02, gl=0.1, sh=0.2)   # the hill
    # the outer ring of walls with square towers, the inner ring, the hall church with its tall west tower
    def ring_wall(rx, ry, cy, h, n):
        S(cv, union(rect(0.5 - rx, cy - h, 0.5 + rx, cy), ell(0.5, cy, rx, ry) * band(cy, 9)) * band(-9, cy + ry), vgrad(lighten(stone, 0.08), darken(stone, 0.2), cy - h, cy + ry), bv=0.008, gl=0.1, sh=0.35)
        cv.over(darken(stone, 0.3), lines([((0.5 - rx, cy - h * 0.6), (0.5 + rx, cy - h * 0.6))], mw(0.004, 0.0018)) * 0.4)
        for k in range(n):
            t = -0.9 + 1.8 * k / max(1, n - 1)
            x = 0.5 + rx * math.sin(t)
            y = cy + ry * math.cos(t) * 0.55
            S(cv, rect(x - 0.035, y - h - 0.07, x + 0.035, y + 0.01), vgrad(lighten(stone, 0.1), darken(stone, 0.22), y - h - 0.08, y), bv=0.006, sh=0.35)
            S(cv, poly([(x - 0.045, y - h - 0.065), (x, y - h - 0.12), (x + 0.045, y - h - 0.065)]), tile, bv=0.004, sh=0.2)
    ring_wall(0.30, 0.10, 0.56, 0.07, 3)
    S(cv, poly([(0.32, 0.48), (0.38, 0.32), (0.66, 0.32), (0.72, 0.48)]), vgrad(lighten(tile, 0.1), darken(tile, 0.25), 0.32, 0.48), bv=0.012, gl=0.2, sh=0.35)   # the steep church roof
    S(cv, rect(0.34, 0.47, 0.70, 0.60), vgrad(lighten(stone, 0.06), darken(stone, 0.2), 0.47, 0.6), bv=0.006, sh=0.35)
    D(cv, union(*[union(rect(x - 0.012, 0.50, x + 0.012, 0.58), ell(x, 0.50, 0.012, 0.016)) for x in (0.42, 0.52, 0.62)]), '#3a3a46', depth=-1)
    S(cv, rect(0.24, 0.20, 0.34, 0.60), vgrad(lighten(stone, 0.1), darken(stone, 0.2), 0.2, 0.6), bv=0.008, sh=0.4)          # the west tower
    S(cv, poly([(0.225, 0.21), (0.29, 0.06), (0.355, 0.21)]), vgrad(lighten(tile, 0.1), darken(tile, 0.25), 0.06, 0.21), bv=0.008, sh=0.3)
    D(cv, union(rect(0.275, 0.26, 0.305, 0.32), rect(0.275, 0.40, 0.305, 0.44)), '#2a2a36', depth=-1)
    ring_wall(0.42, 0.14, 0.72, 0.08, 4)


@wonder('medieval', 'town', people='none', tod='day')
def hz_portuguese_synagogue(cv):
    brick = '#7a3426'
    if not ICON:
        # the splash: the great hall at evening, candle-lit by brass chandeliers; tall arched windows, wooden benches,
        # the raised reading platform, fine sand on the floor - architecture only, the hall empty
        cv.fill(vgrad('#5a3a26', '#2a1a10', 0.0, 0.72))
        for x in np.arange(L0 + 0.04, L1, 0.22):
            m = rarch(x + 0.07, 0.16, 0.10, 0.56)
            cv.over(vgrad('#5a6a8a', '#2a3048', 0.1, 0.56), m)
            D(cv, sub(rarch(x + 0.07, 0.16, 0.12, 0.57), m), '#e8e0d0')
            cv.over('#e8e0d0', lines([((x + 0.07, 0.12), (x + 0.07, 0.56)), ((x + 0.02, 0.36), (x + 0.12, 0.36))], mw(0.006, 0.003)) * m)
        for x in (-0.12, 0.18, 0.82, 1.12):                                               # great wooden columns (the real hall has four)
            S(cv, rect(x - 0.03, 0.0, x + 0.03, 0.80), vgrad('#a8784a', '#5a3a22', 0.0, 0.8), bv=0.02, gl=0.4, sh=0.4)
        cv.over(vgrad('#d8c098', '#9a845e', 0.72, 1.0), band(0.72, 1.02))                 # the sanded floor
        r = cv.rng
        for _ in range(160):
            x, y = XMIN + (XMAX - XMIN) * r.random(), 0.73 + 0.27 * r.random()
            cv.add('#fff4d0', ell(x, y, 0.002 + 0.002 * r.random()) * 0.6)
        S(cv, rect(0.30, 0.70, 0.70, 0.80), vgrad('#7a4a2a', '#4a2a16', 0.70, 0.80), bv=0.008, gl=0.3, sh=0.4)      # the tevah
        cv.over('#3a2010', lines([((x, 0.64), (x, 0.70)) for x in np.arange(0.31, 0.70, 0.025)], mw(0.006, 0.0025)))
        S(cv, rect(0.29, 0.63, 0.71, 0.65), '#5a3420', bv=0.004, sh=0.2)
        for y, s in ((0.84, 0.10), (0.92, 0.12)):                                         # rows of benches
            for x0, x1 in ((L0, 0.24), (0.76, L1)):
                S(cv, rect(x0, y - s * 0.25, x1, y), '#5a3420', bv=0.006, gl=0.3, sh=0.35)
                S(cv, rect(x0, y - s * 0.55, x1, y - s * 0.45), '#6a3e26', bv=0.004, sh=0.2)
        for x, y, s in ((0.06, 0.24, 0.07), (0.50, 0.20, 0.09), (0.94, 0.24, 0.07), (-0.16, 0.28, 0.06), (1.16, 0.28, 0.06), (0.28, 0.36, 0.05), (0.72, 0.36, 0.05)):
            chandelier(cv, x, y, s)
        cv.add('#ffc870', blur(ell(0.5, 0.35, 0.9, 0.4), 0.1) * 0.15)
        return
    # the icon: the massive square brick building with tall arched windows, seen across the cobbled courtyard
    for x, w in ((0.08, 0.16), (0.92, 0.16)):                                          # the low annexes round the court
        house(cv, x, 0.80, w, 0.18, wall='#8a4a36', roof='hip', roofc='#4a4448', rh=0.04, windows='rows', door=False)
    m = rect(0.18, 0.18, 0.82, 0.80)
    S(cv, m, vgrad(lighten(brick, 0.1), darken(brick, 0.25), 0.18, 0.80), bv=0.008, gl=0.1, sh=0.5)
    cv.over(darken(brick, 0.4), lines([((0.18, y), (0.82, y)) for y in np.arange(0.20, 0.80, 0.02)], mw(0.0035, 0.0016)) * m * 0.3)
    S(cv, rect(0.16, 0.15, 0.84, 0.19), '#5a5458', bv=0.004, sh=0.35)                 # the flat roof line with a balustrade
    cv.over('#e8e0d0', lines([((x, 0.15), (x, 0.13)) for x in np.arange(0.18, 0.83, 0.03)], mw(0.008, 0.003)))
    S(cv, rect(0.16, 0.125, 0.84, 0.135), '#e8e0d0', bv=0.002, sh=0.2)
    for x in (0.22, 0.78):                                                             # pilaster strips
        D(cv, rect(x - 0.015, 0.19, x + 0.015, 0.80), lighten(brick, 0.08))
    for x in (0.32, 0.44, 0.56, 0.68):                                                 # tall arched windows in white frames
        D(cv, rarch(x, 0.30, 0.075, 0.70), '#f2ede0')
        D(cv, rarch(x, 0.31, 0.055, 0.69), vgrad('#7a8a9a', '#3a4450', 0.25, 0.69), depth=-1)
        cv.over('#f2ede0', lines([((x, 0.28), (x, 0.69)), ((x - 0.028, 0.48), (x + 0.028, 0.48))], mw(0.006, 0.0025)))
    cv.over(vgrad('#a8a49c', '#6a6660', 0.80, 1.0), band(0.80, 1.02))                 # the cobbled courtyard
    cv.over('#5a5650', lines([((x, 0.80), (0.5 + (x - 0.5) * 2.2, 1.02)) for x in np.arange(0.0, 1.0, 0.06)] + [((-0.2, y), (1.2, y)) for y in (0.84, 0.89, 0.95)], mw(0.004, 0.0018)) * band(0.80, 1.02) * 0.5)


@wonder('atomic', 'harbour', national=True, people='none', tod='day')
def hz_capstone_trek(cv):
    brick, slate = '#a84a36', '#4a5058'
    if not ICON:
        # the splash: families with bundles and trunks wait in line in a long brick hall under iron trusses; a doctor in
        # white examines a child; through the tall windows the funnels of the steamship in the harbour
        cv.fill(vgrad('#b8604a', '#7a3a2a', 0.0, 0.74))
        cv.over(darken(brick, 0.35), lines([((-0.3, y), (1.3, y)) for y in np.arange(0.02, 0.74, 0.025)], mw(0.0035, 0.0016)) * 0.3)
        for x in np.arange(L0 + 0.06, L1, 0.24):
            m = rarch(x + 0.06, 0.20, 0.12, 0.58)
            cv.over(vgrad('#cfe0ec', '#a8c0d4', 0.1, 0.58), m)
            cv.over('#e8c890', inter(m, rect(x + 0.025, 0.30, x + 0.095, 0.50)))        # a liner's buff funnel and dark hull seen through the glass
            cv.over('#1a1a1e', inter(m, rect(x + 0.025, 0.30, x + 0.095, 0.34)))
            cv.over('#1e1e24', inter(m, rect(x - 0.01, 0.48, x + 0.14, 0.58)))
            cv.over('#f2f2ee', inter(m, rect(x - 0.01, 0.46, x + 0.14, 0.485)))
            cv.over('#3a3e46', lines([((x + 0.06, 0.14), (x + 0.06, 0.58)), ((x, 0.36), (x + 0.12, 0.36))], mw(0.006, 0.003)) * m)
        cv.over('#3a3e46', lines([((XMIN, 0.06), (XMAX, 0.06))] + [((x, 0.06), (x + 0.12, 0.0)) for x in np.arange(L0, L1, 0.12)] + [((x, 0.0), (x + 0.12, 0.06)) for x in np.arange(L0, L1, 0.12)], mw(0.008, 0.004)))
        cv.over(vgrad('#a8a090', '#6a6458', 0.74, 1.0), band(0.74, 1.02))
        coats = ('#3a3a4a', '#6a3a2a', '#4a5a3a', '#5a4a6a', '#7a5a3a', '#2a3a5a')
        for i, x in enumerate(np.arange(L0 + 0.10, 0.30, 0.09)):                         # the waiting line
            woman = i % 3 == 1
            child = i % 3 == 2
            s = 0.18 if child else 0.30
            figure(cv, x, 0.94 - 0.01 * (i % 2), s, d=1, coat=coats[i % 6], robe=coats[(i + 2) % 6] if woman else None, legs='#2a2a2e',
                   hat='veil' if woman else ('hair' if child else 'cap'), hatc='#c8b890' if woman else None)
            if not child:
                S(cv, rrect(x + 0.02, 0.86, x + 0.08, 0.94, 0.01), ('#6a4a2a', '#c8b48a', '#4a5a3a')[i % 3], bv=0.006, gl=0.3, sh=0.35)
        figure(cv, 0.56, 0.95, 0.32, d=-1, pose='bend', coat='#f4f4f0', legs='#2a2a2e', hat='hair', hatc='#8a8a8a')       # the doctor
        figure(cv, 0.44, 0.95, 0.17, d=1, coat='#8a6a4a', legs='#3a3430', hat='hair')                                     # the child
        figure(cv, 0.36, 0.95, 0.30, d=1, pose='offer', coat='#4a3a4a', robe='#3a3a4a', hat='veil', hatc='#e8dcc0')       # the mother
        for k, x in enumerate(np.arange(0.70, L1, 0.12)):
            S(cv, rrect(x, 0.86 - 0.05 * (k % 2), x + 0.10, 0.94 - 0.05 * (k % 2), 0.01), ('#6a4a2a', '#4a3a2a', '#8a6a3a')[k % 3], bv=0.008, gl=0.3, sh=0.4)
            D(cv, rect(x, 0.89 - 0.05 * (k % 2), x + 0.10, 0.9 - 0.05 * (k % 2)), '#2a1a10')
        return
    # the icon: long brick pavilions with steep slate roofs round a courtyard; a steamship's funnels behind
    for x, c in ((0.30, '#c8282a'), (0.46, '#c8282a')):                                # the funnels of the liner beyond
        S(cv, rect(x - 0.05, 0.16, x + 0.05, 0.46), vgrad('#2a2a2e', '#141416', 0.16, 0.46), bv=0.01, gl=0.4, sh=0.35)
        D(cv, rect(x - 0.05, 0.20, x + 0.05, 0.25), c)
    K.puff(cv, 0.28, 0.12, 0.06, 4)
    thin(cv, line([(0.70, 0.46), (0.70, 0.16)], mw(0.012, 0.005)), '#3a2a1a')
    S(cv, rect(0.04, 0.44, 0.96, 0.50), '#1e1e24', bv=0.006, sh=0.3)                  # the hull above the quay
    for (x0, x1, base, h) in ((0.04, 0.40, 0.70, 0.12), (0.60, 0.96, 0.70, 0.12)):     # two back pavilions
        house(cv, (x0 + x1) / 2, base, x1 - x0, h, wall=brick, roof='gable', roofc=slate, rh=0.10, courses='brick', windows='arched', door=False, eaves=0.0)
    b = house(cv, 0.50, 0.88, 0.84, 0.18, wall=brick, roof='gable', roofc=slate, rh=0.12, courses='brick', windows='arched', door=True, eaves=0.01)   # the long front hall
    for x in (0.16, 0.84):
        S(cv, poly([(x - 0.06, b['top'] + 0.004), (x, b['top'] - 0.12), (x + 0.06, b['top'] + 0.004)]), lighten(brick, 0.05), bv=0.006, sh=0.3)
        D(cv, ell(x, b['top'] - 0.04, 0.015), '#f2ede0')


@unit('coast', 'ancient', tod='day', ground='#b8a070')
def hz_oikistes(cv):
    # the founder in a white cloak with a laurel branch; settlers with amphorae and a goat behind on the rocky shore
    S(cv, poly([(0.0, 0.80), (0.20, 0.74), (0.50, 0.76), (0.80, 0.72), (1.0, 0.76), (1.0, 1.0), (0.0, 1.0)]), vgrad('#c8b080', '#8a7a58', 0.72, 1.0), bv=0.01, sh=0.2)
    S(cv, poly([(0.70, 0.80), (0.76, 0.70), (0.90, 0.68), (0.98, 0.80)]), '#8a8070', bv=0.02, sh=0.3)
    goat(cv, 0.80, 0.88, 0.22, d=-1)
    for x, c in ((0.62, '#c8603a'), (0.72, '#8a6a4a')):
        P = figure(cv, x, 0.86, 0.30, d=-1, pose='shoulder', coat=c, legs=SKINS[2], skin=SKINS[2], hat='hair')
        hx, hy = P['a1'][1]
        S(cv, rot(union(ell(hx, hy - 0.03, 0.03, 0.05), rect(hx - 0.01, hy - 0.10, hx + 0.01, hy - 0.07)), -20, hx, hy - 0.03), '#c8703a', bv=0.01, gl=0.3, sh=0.3)
    P = figure(cv, 0.36, 0.94, 0.68, d=1, pose='offer', coat='#f4f2ea', robe='#f4f2ea', hat='hair', hatc='#5a4a3a', skin=SKINS[2])
    n_ = P['n']
    S(cv, poly([(n_[0] - 0.05, n_[1] + 0.01), (n_[0] - 0.16, n_[1] + 0.40), (n_[0] + 0.02, n_[1] + 0.38)]), '#e8e4d8', bv=0.01, gl=0.2, sh=0.2)    # the cloak behind
    hx, hy = P['a1'][1]
    thin(cv, line([(hx, hy), (hx + 0.12, hy - 0.16)], mw(0.012, 0.005)), '#6a5a3a', sh=0.2)                     # the laurel branch
    for k in range(5):
        t = 0.2 + 0.18 * k
        x, y = hx + 0.12 * t, hy - 0.16 * t
        for sd in (-1, 1):
            S(cv, rot(ell(x + sd * 0.02, y, 0.024, 0.01), 30 + sd * 35, x + sd * 0.02, y), '#4f8a3a', bv=0.004, gl=0.3, sh=0.1)
    cv.shape(ell(hx, hy, 0.68 * 0.068 * 0.62), SKINS[2], bevel=0.68 * 0.02, shadow=0.1, outline=0.5, ow=0.005)


@unit('desert', 'medieval', tod='noon')
def hz_julfan_merchants(cv):
    # two Armenian merchants of New Julfa in long robes and tall caps leading a camel loaded with silk bales
    A = camel(cv, 0.72, 0.92, 0.42, d=-1, col='#c89658', legs='walk')
    sx, sy = A['seat']
    for k, c in ((-1, '#2a3a8a'), (1, '#b8283a')):                                   # silk bales slung either side of the hump
        S(cv, rrect(sx + k * 0.075 - 0.045, sy + 0.0, sx + k * 0.075 + 0.045, sy + 0.10, 0.015), vgrad(lighten(c, 0.15), darken(c, 0.2), sy, sy + 0.1), bv=0.01, gl=0.5, sh=0.35)
        D(cv, rect(sx + k * 0.075 - 0.045, sy + 0.04, sx + k * 0.075 + 0.045, sy + 0.052), '#e8c060')
    S(cv, rrect(sx - 0.05, sy - 0.07, sx + 0.05, sy + 0.0, 0.015), vgrad('#f0d070', '#a8801a', sy - 0.07, sy), bv=0.008, gl=0.6, sh=0.3)
    mx, my = A['mouth']
    for x, s, coat, robe in ((0.19, 0.56, '#2a2a5a', '#8a1e2a'), (0.31, 0.52, '#6a1e2a', '#2a3a6a')):
        P = figure(cv, x, 0.94, s, d=-1, pose='walk' if x < 0.25 else 'stand', coat=coat, robe=robe, hat='none', skin=SKINS[1])
        hx, hy = P['h']
        S(cv, union(ell(hx, hy - s * 0.15, s * 0.07, s * 0.11), rect(hx - s * 0.07, hy - s * 0.15, hx + s * 0.07, hy - s * 0.08)), robe, bv=s * 0.02, gl=0.3, sh=0)   # tall cap: cloth crown
        S(cv, rrect(hx - s * 0.085, hy - s * 0.10, hx + s * 0.085, hy - s * 0.04, s * 0.02), '#6a4a2a', bv=s * 0.02, gl=0.2, sh=0)                                   # fur brim
        S(cv, ell(hx - s * 0.04, hy + s * 0.05, s * 0.05, s * 0.06), '#2a1e16', bv=0.004, sh=0)                                                                     # beard
    rx, ry = P['a2'][1]
    thin(cv, line(bez((rx, ry), ((rx + mx) / 2, max(ry, my) + 0.05), (mx, my), 10), mw(0.008, 0.003)), '#5a3a22', sh=0.1)       # the lead rope


if __name__ == '__main__':
    run(__name__, ICONS, 'r11_rm')
