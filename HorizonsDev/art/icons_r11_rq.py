"""Round 11 "Grandeur" - thread RQ "the Quest": 14 ids (10 buildings, 2 World Wonders + 1 wonder with a sea-surface
splash, 1 capstone National Wonder, 2 unit buttons), icon + splash from one scene each.  Painter r11-art-b5,
2026-11-28.  Requests: staging/RQ/art_RQ.tsv.

    python icons_r11_rq.py [ids] [--procs 4]                        -> art/out/r11_rq/ icons, sheets, lint
    $env:PAINT_MODE='splash'; python icons_r11_rq.py; Remove-Item Env:PAINT_MODE

Extreme places, each told by its sky: thin dark-blue air on a summit, polar night with aurora, the blue of the deep,
red analogue desert, and Callisto's grey ice under Jupiter.  No flags (house style), so the summit hut flies none."""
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
    'work': dict(h=(0.10, 0.80), n=(0.07, 0.70), p=(-0.02, 0.44), l1=[(0.10, 0.24), (0.14, 0.0)], l2=[(-0.04, 0.23), (-0.08, 0.0)],
                 a1=[(0.16, 0.54), (0.28, 0.46)], a2=[(0.12, 0.54), (0.24, 0.42)]),
    'point': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                  a1=[(0.16, 0.76), (0.32, 0.84)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
    'lean': dict(h=(0.12, 0.84), n=(0.08, 0.74), p=(0.0, 0.44), l1=[(0.14, 0.24), (0.20, 0.0)], l2=[(-0.04, 0.22), (-0.10, 0.0)],
                 a1=[(0.18, 0.66), (0.26, 0.74)], a2=[(0.16, 0.62), (0.24, 0.66)]),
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


def pool(cv, x, y, rx, ry, col, a=0.35):
    d_ = np.sqrt(((XN - x) / rx) ** 2 + ((YN - y) / ry) ** 2)
    cv.add(col, np.clip(1 - d_, 0, 1) ** 1.5 * a)


def aurora(cv, y, col='#5aff9a', a=0.5):
    """curtains of aurora: soft vertical streaks along a wavy band, full width"""
    xs = np.arange(XL, XR, 0.012)
    m = Z()
    for i, x in enumerate(xs):
        yy = y + 0.06 * math.sin(x * 7.0) + 0.03 * math.sin(x * 17.0 + 1)
        m = np.maximum(m, line([(x, yy - 0.14 - 0.05 * math.sin(x * 11)), (x, yy + 0.03)], 0.012) * (0.5 + 0.5 * math.sin(x * 23) ** 2))
    cv.add(col, blur(m, 0.02) * a)


def pack_ice(cv, y0, rng, col='#e8f2f8', n=None):
    """jumbled pack ice: tilted slabs and pressure ridges from y0 down, full width"""
    cv.over(vgrad('#cfe0ec', '#9ab8cc', y0, 1.05), band(y0, 1.05))
    n = n or int(18 * (XMAX - XMIN))
    for _ in range(n):
        x, y = randx(rng), y0 + (1.0 - y0) * rng.random() ** 1.3
        w = 0.03 + 0.07 * rng.random() * (0.5 + (y - y0))
        h = w * (0.4 + 0.6 * rng.random())
        a = rng.uniform(-30, 30)
        S(cv, rot(poly([(x - w, y + h * 0.2), (x - w * 0.6, y - h), (x + w * 0.7, y - h * 0.8), (x + w, y + h * 0.2)]), a, x, y),
          vgrad(lighten(col, 0.1), darken(col, 0.22), y - h, y + h * 0.2), bv=0.008, gl=0.3, sh=0.3, ol=0.35)


def three_master(cv, cx, wl, L, d=1, hull='#16161a', mastc='#3a2a1c', rig='#2a2420', furled=True, window=False):
    """Fram: a short, very broad, round-bowed three-masted schooner (no sail set in the ice)"""
    Q = lambda a, b: (cx + d * a * L, wl + b * L)
    hullm = poly([Q(-0.50, -0.10), Q(-0.42, 0.02), Q(-0.30, 0.07), Q(0.30, 0.07), Q(0.46, 0.0), Q(0.52, -0.12), Q(0.48, -0.13), Q(-0.46, -0.12)])
    S(cv, hullm, vgrad('#3a3a40', hull, wl - L * 0.12, wl + L * 0.07), bv=0.012, gl=0.4, sh=0.3)
    D(cv, poly([Q(-0.48, -0.12), Q(0.50, -0.13), Q(0.50, -0.11), Q(-0.48, -0.10)]), '#c8b48a')
    S(cv, rect(*Q(-0.18, -0.20), *Q(0.08, -0.12)) if d > 0 else rect(Q(0.08, 0)[0], wl - L * 0.20, Q(-0.18, 0)[0], wl - L * 0.12), '#7a5a3a', bv=0.006, sh=0.2)   # deckhouse
    if window:
        wx = Q(-0.05, 0)[0]
        cv.over('#ffc860', rect(wx - L * 0.03, wl - L * 0.18, wx + L * 0.03, wl - L * 0.145))
        cv.glow(rect(wx - L * 0.03, wl - L * 0.18, wx + L * 0.03, wl - L * 0.145), '#ffb040', 0.02, 0.8)
    for a, h in ((-0.32, 0.70), (0.0, 0.82), (0.30, 0.66)):
        x0, y0 = Q(a, -0.13)
        thin(cv, line([(x0, y0), (x0, y0 - L * h)], mw(0.014, 0.005)), mastc, sh=0.2)
        for k in (0.4, 0.7):
            thin(cv, line([(x0 - L * 0.08, y0 - L * h * k), (x0 + L * 0.08, y0 - L * h * k)], mw(0.008, 0.003)), mastc, sh=0.1)
            if furled:
                S(cv, rrect(x0 - L * 0.075, y0 - L * h * k - 0.006, x0 + L * 0.075, y0 - L * h * k + 0.008, 0.005), '#d8d0c0', bv=0.003, sh=0, ol=0.3)
    thin(cv, lines([(Q(-0.32, -0.13 - 0.70), Q(-0.50, -0.11)), (Q(0.0, -0.13 - 0.82), Q(0.53, -0.14)), (Q(0.0, -0.95), Q(-0.32, -0.83)), (Q(0.0, -0.95), Q(0.30, -0.79))],
                   mw(0.005, 0.0018)), rig, sh=0, ol=0.2)
    thin(cv, line([Q(0.50, -0.13), Q(0.66, -0.20)], mw(0.012, 0.005)), mastc, sh=0.1)       # bowsprit


def jupiter_sky(cv, x, y, r):
    K.planet(cv, x, y, r, 'jupiter')


def dish_(cv, cx, cy, r, ang=-35, col='#eef2f6'):
    """a parabolic dish seen three-quarter (a filled ellipse with a rim and a feed), tilted ang deg"""
    S(cv, rot(ell(cx, cy, r, r * 0.45), ang, cx, cy), rgrad(cx - r * 0.3, cy - r * 0.2, r * 1.6, '#ffffff', darken(col, 0.3)), bv=r * 0.25, gl=0.7, sh=0.35)
    D(cv, rot(ell(cx + r * 0.05, cy + r * 0.04, r * 0.8, r * 0.33), ang, cx, cy), darken(col, 0.12))
    a = math.radians(ang)
    fx, fy = cx - math.sin(a) * r * 0.55, cy - math.cos(a) * r * 0.55
    thin(cv, line([(cx, cy), (fx, fy)], mw(0.01, 0.004)), '#8a9098', sh=0.1)
    S(cv, ell(fx, fy, r * 0.08), '#5a6068', bv=0.004, sh=0.1)


# ===================================================================================== Industrial (6)
@building('industrial', 'interior')
def hz_hyperbaric_chamber(cv):
    steel = '#9aa2ac'
    for x in (0.22, 0.62):                                                               # cradles
        S(cv, poly([(x - 0.10, 0.86), (x + 0.10, 0.86), (x + 0.07, 0.70), (x - 0.07, 0.70)]), '#4a4e56', bv=0.008, sh=0.4)
    body = union(rect(0.10, 0.38, 0.76, 0.76), ell(0.10, 0.57, 0.06, 0.19))
    S(cv, body, vgrad('#e2e6ec', '#5a626c', 0.38, 0.76), bv=0.06, gl=0.8, sh=0.45)
    cv.over(darken(steel, 0.35), lines([((x, 0.385), (x, 0.755)) for x in (0.30, 0.52)], mw(0.008, 0.003)) * body * 0.6)
    S(cv, ell(0.40, 0.52, 0.045), '#2a3a4a', bv=0.012, gl=0.9, sh=0, ol=0.7)                       # porthole
    S(cv, ring(0.40, 0.52, 0.05, 0.05, mw(0.014, 0.006)), BRASS, bv=0.004, gl=0.7, sh=0)
    S(cv, ell(0.78, 0.57, 0.10, 0.21), vgrad('#d0d4da', '#5a626c', 0.36, 0.78), bv=0.03, gl=0.7, sh=0.4)   # the heavy round door
    S(cv, ring(0.78, 0.57, 0.085, 0.18, mw(0.014, 0.006)), '#6a727c', bv=0.004, gl=0.4, sh=0)
    D(cv, ells([(0.78 + 0.09 * math.cos(math.radians(a)), 0.57 + 0.195 * math.sin(math.radians(a)), 0.008, 0.012) for a in range(0, 360, 30)]), '#3a3e46')
    thin(cv, union(ring(0.80, 0.57, 0.045, 0.08, mw(0.014, 0.006)), line([(0.755, 0.57), (0.845, 0.57)], mw(0.012, 0.005)), line([(0.80, 0.49), (0.80, 0.65)], mw(0.012, 0.005))), BRASS, sh=0.2)
    for x in (0.70, 0.87):
        S(cv, rect(x - 0.012, 0.44, x + 0.012, 0.50), '#4a4e56', bv=0.004, sh=0.2)
    thin(cv, line([(0.30, 0.38), (0.30, 0.24), (0.20, 0.24)], mw(0.016, 0.006)), '#7a7e86', sh=0.2)      # the gauge on its pipe
    S(cv, ell(0.18, 0.20, 0.075), '#f4f2ec', bv=0.012, gl=0.5, sh=0.35)
    S(cv, ring(0.18, 0.20, 0.075, 0.075, mw(0.014, 0.006)), BRASS, bv=0.004, gl=0.7, sh=0)
    cv.over('#2a2a2a', union(line([(0.18, 0.20), (0.22, 0.15)], mw(0.01, 0.004)), ell(0.18, 0.20, 0.008)))
    cv.over('#c8342a', arc(0.18, 0.20, 0.055, 0.055, 300, 350, mw(0.012, 0.005)) * 0.9)


@building('industrial', 'mountain', tod='day', horizon=0.80)
def hz_altitude_research_station(cv):
    cv.over(vgrad('#0e1e5a', '#5a8ac8', 0.0, 0.80), band(-1, 0.80) * 0.85)                    # thin air: dark blue sky
    ridge = poly([(XL, 0.92), (0.10, 0.80), (0.34, 0.62), (0.56, 0.58), (0.80, 0.46), (XR, 0.40), (XR, 1.05), (XL, 1.05)])
    S(cv, ridge, vgrad('#7a7268', '#3a3632', 0.4, 1.0), bv=0.02, gl=0.15, sh=0.3)
    cv.over('#16141a', lines([((0.20, 0.76), (0.28, 0.98)), ((0.48, 0.62), (0.52, 0.90)), ((0.70, 0.52), (0.80, 0.86))], mw(0.01, 0.004)) * ridge * 0.5)
    snow = poly([(XL, 0.94), (0.10, 0.82), (0.34, 0.64), (0.56, 0.60), (0.80, 0.48), (XR, 0.42), (XR, 0.50), (0.84, 0.56), (0.60, 0.68), (0.40, 0.70), (0.16, 0.88), (XL, 1.0)])
    S(cv, snow, '#f4f8fc', bv=0.02, gl=0.4, sh=0.15, ol=0.3)
    house(cv, 0.42, 0.62, 0.30, 0.16, wall='#8a8478', roof='gable', roofc='#5a3a2a', rh=0.07, courses='stone', windows='rows', door=True)
    S(cv, poly([(0.24, 0.475), (0.42, 0.395), (0.60, 0.475)]) * band(-9, 0.43), '#f4f8fc', bv=0.006, gl=0.4, sh=0)    # snow on the roof
    S(cv, union(rect(0.62, 0.50, 0.74, 0.60), ell(0.68, 0.50, 0.065, 0.06) * band(-9, 0.50)), '#e8eaee', bv=0.012, gl=0.6, sh=0.35)   # the little dome
    D(cv, rect(0.672, 0.44, 0.688, 0.50), '#2a2a32')
    thin(cv, line([(0.24, 0.62), (0.24, 0.22)], mw(0.014, 0.005)), '#4a4e56', sh=0.25)                    # instrument mast
    thin(cv, line([(0.19, 0.25), (0.29, 0.25)], mw(0.01, 0.004)), '#4a4e56', sh=0.1)
    for x in (0.19, 0.29):
        S(cv, ell(x, 0.24, 0.018, 0.012), '#e8eaee', bv=0.004, gl=0.5, sh=0.1)
    S(cv, poly([(0.24, 0.30), (0.33, 0.32), (0.24, 0.34)]), '#c8342a', bv=0.004, sh=0.1)                  # wind vane
    S(cv, rect(0.20, 0.42, 0.28, 0.50), '#f4f2ec', bv=0.004, sh=0.2)                                      # louvred instrument box
    cv.over('#8a8478', lines([((0.205, y), (0.275, y)) for y in np.arange(0.43, 0.50, 0.015)], mw(0.005, 0.002)) * 0.7)


def _margherita(cv, ICON_=True):
    # the summit cone of the Signalkuppe with its snow, the wooden hut of 1893 on the very top
    peak = poly([(XL, 1.05), (XL, 0.96), (0.04, 0.90), (0.20, 0.72), (0.34, 0.56), (0.44, 0.52), (0.60, 0.53), (0.72, 0.62), (0.86, 0.76), (XR, 0.92), (XR, 1.05)])
    S(cv, peak, vgrad('#6a625e', '#2a2626', 0.5, 1.0), bv=0.02, gl=0.15, sh=0.3)
    sn = poly([(0.04, 0.92), (0.20, 0.74), (0.34, 0.58), (0.44, 0.545), (0.60, 0.555), (0.72, 0.64), (0.86, 0.78), (0.96, 0.88), (0.80, 0.84), (0.66, 0.72), (0.56, 0.64), (0.40, 0.66), (0.28, 0.76), (0.14, 0.92)])
    S(cv, sn, vgrad('#fff4f4', '#e0d8e8', 0.5, 0.9), bv=0.02, gl=0.4, sh=0.1, ol=0.3)
    wood = '#7a2a22'
    house(cv, 0.52, 0.545, 0.28, 0.17, wall=wood, roof='gable', roofc='#2e2a2e', rh=0.09, courses='timber', windows='rows', winc='#2a1a14', door=False)
    D(cv, union(*[rect(x - 0.035, 0.42, x - 0.026, 0.46) for x in (0.45, 0.59)] + [rect(x + 0.026, 0.42, x + 0.035, 0.46) for x in (0.45, 0.59)]), '#4a5a3a')
    thin(cv, line([(0.70, 0.56), (0.70, 0.34)], mw(0.012, 0.005)), '#3a3a40', sh=0.2)                     # an anemometer mast
    thin(cv, line([(0.66, 0.35), (0.74, 0.35)], mw(0.008, 0.003)), '#3a3a40', sh=0.1)
    for x in (0.66, 0.74):
        S(cv, ell(x, 0.345, 0.014, 0.01), '#d8dce2', bv=0.004, sh=0.1)


@wonder('industrial', 'mountain', tod='dawn', horizon=0.74, people='none')
def hz_capanna_regina_margherita(cv):
    """Monte Rosa, 1893: the highest building in Europe, a wooden hut on the bare summit of the Signalkuppe."""
    cv.over(vgrad('#3a4a8a', '#f4a8a0', 0.0, 0.72), band(-1, 0.74) * 0.75)
    rng = cv.rng
    for i in range(int(16 * (XMAX - XMIN))):                                            # the sea of clouds below
        x = XL + (XR - XL) * rng.random()
        y = 0.70 + 0.08 * rng.random()
        cv.over('#fff0ee', ell(x, y, 0.06 + 0.06 * rng.random(), 0.025 + 0.02 * rng.random(), soft=4) * 0.9)
    cv.over(vgrad('#ffe8e8', '#d8c8d8', 0.72, 1.0), band(0.76, 1.05))
    if not ICON:
        K.mountains(cv, 0.74, '#8a8ab0', n=5, height=0.12)
    _margherita(cv)
    if not ICON:
        for i, x in enumerate((0.08, 0.15, 0.22)):                                       # roped climbers on the ridge
            y = 0.74 - (x - 0.04) * 1.0
            figure(cv, x, y + 0.03, 0.14, d=1, pose='walk', coat=('#3a3028', '#5a4a3a', '#2a2a3a')[i], legs='#3a3430', hat='bowler', weapon_='staff')
        thin(cv, line([(0.08, 0.68), (0.15, 0.61), (0.22, 0.54)], 0.003), '#c8a46a', sh=0)
        figure(cv, 0.36, 0.565, 0.13, d=1, pose='hold', coat='#1e1e26', legs='#2a2a2a', hat='bowler')
        S(cv, rect(0.395, 0.47, 0.402, 0.50), '#f4f2ec', bv=0.001, sh=0)


@building('industrial', 'town', tod='day')
def hz_polar_institute(cv):
    b = house(cv, 0.50, 0.86, 0.76, 0.34, wall=BRICK, roof='hip', roofc='#4e5058', rh=0.08, courses='brick', windows='arched', trim='#e8e0d0', storeys=2)
    S(cv, union(rect(0.42, 0.62, 0.58, 0.86), poly([(0.40, 0.62), (0.50, 0.56), (0.60, 0.62)])), '#e8e0d0', bv=0.008, sh=0.3)   # pedimented entrance
    D(cv, union(rect(0.465, 0.70, 0.535, 0.86), ell(0.5, 0.70, 0.035)), '#3a2a1c', depth=-1)
    S(cv, rect(0.46, b['roof_top'] - 0.02, 0.54, b['roof_top'] + 0.01), '#e8e0d0', bv=0.004, sh=0.3)
    gy = b['roof_top'] - 0.14
    S(cv, ell(0.5, gy, 0.12), rgrad(0.46, gy - 0.05, 0.18, '#7ab8e8', '#1e4a8a'), bv=0.04, gl=0.6, sh=0.35)   # the globe
    S(cv, ell(0.5, gy - 0.095, 0.07, 0.03), '#ffffff', bv=0.01, gl=0.5, sh=0, ol=0.3)                     # the white polar cap
    cv.over('#3a7a4a', union(ell(0.44, gy + 0.02, 0.04, 0.03), ell(0.56, gy - 0.02, 0.03, 0.025)) * ell(0.5, gy, 0.11) * 0.8)
    thin(cv, arc(0.5, gy, 0.135, 0.135, 120, 300, mw(0.012, 0.005)), BRASS, sh=0.2)                      # meridian ring
    thin(cv, line([(0.5, gy + 0.12), (0.5, b['roof_top'] - 0.02)], mw(0.014, 0.006)), BRASS, sh=0.2)


@wonder('industrial', 'snow', tod='night', horizon=0.62, flank='ice', people='none')
def hz_fram(cv):
    """Nansen's Fram, drifting locked in the pack ice of the Arctic Ocean, winter 1894."""
    cv.over(vgrad('#050a1e', '#1a2a50', 0.0, 0.62), band(-1, 0.64))
    K.stars(cv, 50, region=lambda x, y: y < 0.55)
    aurora(cv, 0.26, '#5affa0', 0.55)
    rng = cv.rng
    cv.over(vgrad('#3a4a6a', '#1e2a44', 0.6, 1.0), band(0.62, 1.05))
    three_master(cv, 0.50, 0.65, 0.66, d=1, window=not ICON)
    for _ in range(int(14 * (XMAX - XMIN))):                                             # ice jumbled against the hull, moonlit
        x, y = randx(rng), 0.74 + 0.28 * rng.random() ** 1.2
        w = 0.03 + 0.06 * rng.random() * (0.4 + y - 0.6)
        h = w * (0.5 + 0.6 * rng.random())
        a = rng.uniform(-35, 35)
        S(cv, rot(poly([(x - w, y + h * 0.2), (x - w * 0.5, y - h), (x + w * 0.6, y - h * 0.7), (x + w, y + h * 0.2)]), a, x, y),
          vgrad('#d8e4f4', '#6a7e9a', y - h, y + h * 0.2), bv=0.008, gl=0.4, sh=0.3, ol=0.4)
    S(cv, poly([(0.10, 0.72), (0.30, 0.685), (0.52, 0.71), (0.86, 0.68), (0.94, 0.74), (0.06, 0.76)]), vgrad('#e8f0fa', '#9ab0c8', 0.68, 0.78), bv=0.01, gl=0.4, sh=0.2, ol=0.35)
    if not ICON:
        for x, d_ in ((0.08, 1), (0.20, 1), (0.86, -1)):                                  # men in furs with lanterns
            P = figure(cv, x, 0.94, 0.20, d=d_, pose='hold', coat='#5a4a3a', legs='#3a3028', hat='hood', hatc='#6a5a46')
            hx, hy = P['a1'][1]
            S(cv, rect(hx - 0.01, hy, hx + 0.01, hy + 0.025), '#ffd880', bv=0.002, sh=0)
            cv.glow(ell(hx, hy + 0.012, 0.012), '#ffb040', 0.05, 0.9)
        S(cv, poly([(1.00, 0.95), (1.18, 0.95), (1.20, 0.93), (1.02, 0.93)]), '#7a5a3a', bv=0.004, sh=0.3)      # a sledge and its dogs
        for i in range(5):
            S(cv, union(ell(0.98 - i * 0.05 + 0.25, 0.92, 0.018, 0.01), ell(1.0 - i * 0.05 + 0.25, 0.905, 0.008, 0.008)), '#c8c0b0' if i % 2 else '#5a5048', bv=0.003, sh=0.2)


@wonder('industrial', 'interior', national=True, people='none', horizon=0.70)
def hz_capstone_quest(cv):
    """The International Polar Commission (Hamburg 1879): its compass rose over the pole (icon), its meeting (splash)."""
    if ICON:
        K.interior(cv, '#0a1430', '#2a4a8a', 0.5, 0.46)
        S(cv, ell(0.5, 0.5, 0.38), rgrad(0.45, 0.42, 0.5, '#2a4a8a', '#0e1a3a'), bv=0.03, gl=0.3, sh=0.4)
        S(cv, ell(0.5, 0.5, 0.17), rgrad(0.47, 0.46, 0.2, '#ffffff', '#b8d0e4'), bv=0.03, gl=0.4, sh=0.2)    # the polar cap
        for a in range(0, 360, 45):
            L = 0.36 if a % 90 == 0 else 0.22
            x, y = 0.5 + L * math.cos(math.radians(a - 90)), 0.5 + L * math.sin(math.radians(a - 90))
            px, py = 0.5 + 0.05 * math.cos(math.radians(a)), 0.5 + 0.05 * math.sin(math.radians(a))
            S(cv, poly([(0.5, 0.5), (px, py), (x, y), (2 * 0.5 - px, 2 * 0.5 - py)]), GOLD if a % 90 == 0 else '#b88a3a', bv=0.01, gl=0.7, sh=0.3)
        S(cv, ring(0.5, 0.5, 0.30, 0.30, 0.016), BRASS, bv=0.004, gl=0.7, sh=0.2)
        S(cv, star(0.5, 0.5, 0.075, 5, 0.42), '#fff4c8', bv=0.01, gl=0.8, sh=0.3)
        return
    # splash: Hamburg about 1880 - the long green table, the circumpolar chart, a gas lamp, the grey harbour outside
    window_ = rect(0.70, 0.08, 0.92, 0.56)
    cv.over(vgrad('#c8ccd0', '#8a9098', 0.08, 0.56), window_)
    cv.over('#5a626a', rect(0.70, 0.42, 0.92, 0.56) * 0.6)
    for x in (0.74, 0.80, 0.88):
        thin(cv, line([(x, 0.30), (x, 0.44)], 0.004), '#3a3e46', sh=0)
    D(cv, sub(rect(0.69, 0.07, 0.93, 0.57), window_) + lines([((0.81, 0.08), (0.81, 0.56)), ((0.70, 0.32), (0.92, 0.32))], 0.008), '#4a3020')
    thin(cv, line([(0.40, 0.0), (0.40, 0.14)], 0.006), BRASS, sh=0.1)                                     # the gas lamp
    S(cv, poly([(0.36, 0.14), (0.44, 0.14), (0.46, 0.20), (0.34, 0.20)]), '#f8f0d8', bv=0.006, gl=0.7, sh=0.2)
    cv.glow(ell(0.40, 0.18, 0.05), '#ffd890', 0.15, 0.8)
    for x, c in ((0.04, '#2a2a30'), (0.16, '#1e2230'), (0.64, '#2a2420'), (0.76, '#1a2440')):
        figure(cv, x + 0.04, 0.78, 0.40, d=1 if x < 0.4 else -1, pose='sit', coat=c, legs='#1e1e24', hat='hair', hatc='#5a5048')
    S(cv, rect(-0.10, 0.62, 1.10, 0.70), vgrad('#3a6a3a', '#1e3a22', 0.62, 0.70), bv=0.008, gl=0.2, sh=0.4)   # the green table
    S(cv, ell(0.40, 0.64, 0.20, 0.045), '#f2e8d0', bv=0.006, gl=0.3, sh=0.2)                                # the circumpolar chart
    cv.over('#7aa8c8', ell(0.40, 0.64, 0.08, 0.018))
    for a in range(0, 360, 30):
        cv.over('#c8342a', ell(0.40 + 0.15 * math.cos(math.radians(a)), 0.64 + 0.033 * math.sin(math.radians(a)), 0.006, 0.004))
    for x in (0.10, 0.70):
        S(cv, rect(x - 0.03, 0.60, x + 0.03, 0.63), '#2a2a2a', bv=0.003, sh=0.2)                          # ink stands
    S(cv, rect(0.82, 0.58, 0.96, 0.63), '#6a4a2a', bv=0.004, sh=0.2)                                      # an instrument case
    figure(cv, -0.18, 0.96, 0.44, d=1, pose='point', coat='#1a2440', legs='#1e1e24', hat='hair', hatc='#8a8478')
    figure(cv, 1.16, 0.96, 0.44, d=-1, pose='stand', coat='#2a2a30', legs='#1e1e24', hat='hair', hatc='#4a4038')


# ===================================================================================== Atomic (3 + the Bathysphere)
@building('atomic', 'workshop')
def hz_pressure_gondola_works(cv):
    S(cv, poly([(0.26, 0.86), (0.74, 0.86), (0.66, 0.76), (0.34, 0.76)]), '#4a4e56', bv=0.01, sh=0.45)               # the stand
    S(cv, ell(0.50, 0.46, 0.30), rgrad(0.40, 0.34, 0.42, '#ffffff', '#6a7a8e'), bv=0.08, gl=0.95, sh=0.45)            # aluminium sphere
    cv.over('#5a6a7e', arc(0.50, 0.46, 0.30, 0.08, 0, 180, mw(0.008, 0.003)) * 0.6)
    for x, y in ((0.62, 0.40), (0.74, 0.47), (0.50, 0.37)):
        S(cv, ell(x, y, 0.045), '#1a2a3a', bv=0.012, gl=0.9, sh=0, ol=0.7)
        S(cv, ring(x, y, 0.05, 0.05, mw(0.012, 0.005)), '#d8dce2', bv=0.004, gl=0.7, sh=0)
    S(cv, ell(0.50, 0.20, 0.06, 0.025), '#9aa0a8', bv=0.006, gl=0.6, sh=0.2)                                  # hatch
    px, py = 0.76, 0.56
    cv.glow(ell(px, py, 0.03), '#ffb040', 0.12, 1.0)
    cv.over('#ffffff', ell(px, py, 0.016))
    rng = cv.rng
    for _ in range(18):
        a = rng.uniform(0, 360)
        L = rng.uniform(0.03, 0.12)
        cv.add('#ffc040', line([(px, py), (px + L * math.cos(math.radians(a)), py + L * math.sin(math.radians(a)) + L * 0.3)], mw(0.006, 0.002)) * 0.9)
    figure(cv, 0.90, 0.92, 0.42, d=-1, pose='work', coat='#3a4a5a', legs='#2a2a30', hat='basin', hatc='#2a2a2e')
    S(cv, rect(0.82, 0.60, 0.86, 0.66), '#1a1a1e', bv=0.004, sh=0.1)


@building('atomic', 'sea', horizon=0.40, tod='dusk', water='#1a3a5a')
def hz_deep_submergence_laboratory(cv):
    S(cv, poly([(XL, 0.62), (0.56, 0.62), (0.60, 0.70), (0.54, 0.92), (XL, 0.92)]), vgrad('#e8e8e4', '#7a7e86', 0.62, 0.92), bv=0.01, gl=0.3, sh=0.4)   # ship's stern
    D(cv, rect(XL, 0.66, 0.58, 0.68), '#1e2a4a')
    S(cv, rect(XL, 0.58, 0.56, 0.625), '#8a8e96', bv=0.006, sh=0.3)                                          # deck
    S(cv, union(line([(0.30, 0.60), (0.62, 0.12)], mw(0.036, 0.014)), line([(0.46, 0.60), (0.66, 0.12)], mw(0.036, 0.014))), '#f2a020', bv=0.01, gl=0.5, sh=0.4)   # A-frame
    S(cv, rect(0.58, 0.10, 0.70, 0.14), '#f2a020', bv=0.006, gl=0.4, sh=0.3)
    thin(cv, line([(0.66, 0.14), (0.66, 0.30)], mw(0.01, 0.004)), '#2a2a2a')
    sx, sy = 0.68, 0.42
    S(cv, union(ell(sx, sy, 0.20, 0.10), rect(sx - 0.20, sy - 0.03, sx + 0.12, sy + 0.08)), vgrad('#ffffff', '#b8bcc4', sy - 0.1, sy + 0.1), bv=0.03, gl=0.6, sh=0.4)   # submersible
    S(cv, union(rect(sx - 0.05, sy - 0.17, sx + 0.04, sy - 0.07), ell(sx - 0.005, sy - 0.17, 0.045, 0.02)), '#d83a2a', bv=0.01, gl=0.5, sh=0.3)   # red sail
    S(cv, ell(sx + 0.16, sy + 0.02, 0.03), '#1a3a5a', bv=0.008, gl=0.9, sh=0, ol=0.6)
    thin(cv, line([(sx + 0.10, sy + 0.08), (sx + 0.18, sy + 0.14), (sx + 0.22, sy + 0.12)], mw(0.012, 0.005)), '#9aa0a8')
    for x in (sx - 0.14, sx - 0.04):
        S(cv, rect(x - 0.012, sy + 0.08, x + 0.012, sy + 0.12), '#f2a020', bv=0.003, sh=0.1)
    cv.add('#ffffff', blur(ell(0.62, 0.86, 0.20, 0.02), 0.01) * 0.4)


def _sphere(cv, cx, cy, r, hatch=True):
    S(cv, ell(cx, cy, r), rgrad(cx - r * 0.35, cy - r * 0.35, r * 1.7, '#c8d0d8', '#262c34'), bv=r * 0.3, gl=0.7, sh=0.4)
    for (dx, dy) in ((-0.30, 0.02), (0.06, -0.06), (0.40, 0.10)):                 # three quartz windows in their bosses
        x, y = cx + r * dx, cy + r * dy
        S(cv, ell(x, y, r * 0.17), '#5a626c', bv=r * 0.05, gl=0.5, sh=0.3)
        S(cv, ell(x, y, r * 0.09), '#9ae8ff', bv=0.004, gl=0.9, sh=0, ol=0.6)
    if hatch:
        S(cv, ell(cx - r * 0.05, cy + r * 0.50, r * 0.32, r * 0.22), '#4a525c', bv=r * 0.06, gl=0.5, sh=0.2)
        D(cv, ells([(cx - r * 0.05 + r * 0.28 * math.cos(math.radians(a)), cy + r * 0.50 + r * 0.19 * math.sin(math.radians(a)), r * 0.03, r * 0.03) for a in range(0, 360, 36)]), '#c8ccd2')
    S(cv, union(rect(cx - r * 0.12, cy - r * 1.08, cx + r * 0.12, cy - r * 0.92), ell(cx, cy - r * 1.1, r * 0.08)), '#4a525c', bv=0.006, gl=0.5, sh=0.2)


@wonder('atomic', 'underwater', people='none')
def hz_bathysphere(cv):
    """Beebe and Barton's Bathysphere: a cast-steel ball with quartz windows, half a mile down off Bermuda (1934)."""
    if ICON:
        cv.mul(band(-1, 2), 0.65)
        thin(cv, line([(0.48, -0.1), (0.48, 0.20)], mw(0.02, 0.008)), '#2a2a2a', sh=0.2)
        thin(cv, line(bez((0.53, -0.1), (0.60, 0.08), (0.53, 0.22), 10), mw(0.026, 0.01)), '#1a1a1a', sh=0.2)
        _sphere(cv, 0.48, 0.52, 0.30)
        for (x, y, s, c) in ((0.16, 0.30, 0.12, '#7affc8'), (0.84, 0.72, 0.14, '#7ad8ff'), (0.84, 0.28, 0.08, '#b8ff7a'), (0.18, 0.82, 0.09, '#7affe0')):
            cv.glow(ell(x, y, s * 0.4, s * 0.15), c, 0.05, 0.9)
            fish(cv, x, y, s, col=c, belly=lighten(c, 0.4), d=1 if x < 0.5 else -1)
            glowdot(cv, x + (0.5 if x < 0.5 else -0.5) * s * 0.7, y - s * 0.12, s * 0.06, '#ffffff', 0.9)
        return
    # splash: the surface off Bermuda - the barge, its big winch and boom, sailors steadying the ball, the divers waiting
    cv.fill(vgrad('#8ac8f0', '#e8f4fa', 0.0, 0.46))
    K.sea(cv, '#1e6aa8', horizon=0.46)
    cv.over(vgrad('#1e6aa8', '#0a2a5a', 0.46, 1.0), band(0.70, 1.05) * 0.6)
    S(cv, poly([(XL, 0.62), (0.40, 0.62), (0.44, 0.74), (XL, 0.74)]), vgrad('#5a4a3a', '#2a2420', 0.62, 0.74), bv=0.008, sh=0.3)   # the barge
    S(cv, rect(XL, 0.58, 0.40, 0.625), '#8a7a62', bv=0.006, sh=0.3)
    S(cv, ell(0.06, 0.52, 0.08, 0.06), '#3a3a40', bv=0.02, gl=0.5, sh=0.3)                                 # winch drum
    S(cv, rect(-0.02, 0.52, 0.14, 0.58), '#4a4a52', bv=0.006, sh=0.3)
    thin(cv, line([(0.10, 0.58), (0.52, 0.10)], 0.012), '#5a5a62', sh=0.3)                                 # the boom
    thin(cv, line([(0.06, 0.48), (0.52, 0.11), (0.52, 0.30)], 0.004), '#1a1a1a', sh=0.1)
    thin(cv, line(bez((0.56, 0.32), (0.40, 0.50), (0.14, 0.56), 12), 0.008), '#1a1a1a', sh=0.1)          # the hose
    _sphere(cv, 0.52, 0.42, 0.12)
    for x, d_, pose in ((0.30, 1, 'lean'), (0.70, -1, 'lean')):
        figure(cv, x, 0.62 if x < 0.4 else 0.64, 0.22, d=d_, pose=pose, coat='#f2f0ea', legs='#2a3a5a', hat='hair')
    S(cv, poly([(0.62, 0.64), (1.30, 0.64), (1.30, 0.76), (0.66, 0.76)]), vgrad('#5a4a3a', '#2a2420', 0.64, 0.76), bv=0.008, sh=0.3)   # the far side of the barge
    S(cv, rect(0.62, 0.60, 1.30, 0.645), '#8a7a62', bv=0.006, sh=0.3)
    for x in (0.86, 0.96):
        figure(cv, x, 0.62, 0.24, d=-1, pose='stand', coat='#f4f2ea', legs='#4a4038', hat='hair')
    for x in (1.10, -0.16):
        figure(cv, x, 0.61 if x > 0 else 0.60, 0.22, d=-1 if x > 0 else 1, pose='hold', coat='#2a3a6a', legs='#2a3a6a', hat='cap', hatc='#f4f2ea')


# ===================================================================================== Information (3)
@building('information', 'desert', ground='#b4603a', tod='day')
def hz_analog_habitat(cv):
    cv.over(vgrad('#9ac4e0', '#e8d8c8', 0.0, 0.72), band(-1, 0.72) * 0.6)
    rng = cv.rng
    for _ in range(12):
        x, y = randx(rng), 0.76 + 0.22 * rng.random()
        r = 0.01 + 0.03 * rng.random() * (y - 0.6)
        S(cv, ell(x, y, r * 1.4, r), '#7a3a22', bv=r * 0.5, gl=0.2, sh=0.4)
    S(cv, poly([(0.62, 0.74), (0.80, 0.60), (0.94, 0.66), (XR, 0.72), (XR, 0.76)]), '#9a4a2a', bv=0.01, sh=0.2)
    hb = union(rect(0.12, 0.48, 0.62, 0.84), ell(0.37, 0.48, 0.25, 0.05), ell(0.37, 0.84, 0.25, 0.05))
    S(cv, hb, hgrad('#ffffff', '#b8bcc4', 0.18, 0.58), bv=0.03, gl=0.5, sh=0.4)                          # the round two-storey habitat
    S(cv, ell(0.37, 0.48, 0.25, 0.13) * band(-9, 0.48), rgrad(0.32, 0.40, 0.26, '#ffffff', '#c8ccd4'), bv=0.03, gl=0.6, sh=0.25)
    D(cv, rect(0.12, 0.65, 0.62, 0.665), '#c8ccd4')
    D(cv, ells([(0.22, 0.57, 0.022, 0.022), (0.37, 0.57, 0.022, 0.022), (0.52, 0.57, 0.022, 0.022), (0.30, 0.75, 0.022, 0.022), (0.46, 0.75, 0.022, 0.022)]), '#2a3a4a', depth=-1)
    S(cv, union(rect(0.04, 0.70, 0.18, 0.80), ell(0.04, 0.75, 0.03, 0.05)), '#e8eaee', bv=0.012, gl=0.5, sh=0.3)    # airlock tunnel
    S(cv, rrect(0.64, 0.74, 0.88, 0.82, 0.02), '#e8e8ea', bv=0.012, gl=0.5, sh=0.35)                      # the rover
    S(cv, rrect(0.66, 0.68, 0.78, 0.745, 0.02), '#4a6a8a', bv=0.008, gl=0.8, sh=0.2)
    for x in (0.68, 0.76, 0.84):
        wheel(cv, x, 0.835, 0.03, col='#2a2a2e', spokes=0)
    thin(cv, line([(0.84, 0.74), (0.84, 0.64)], mw(0.008, 0.003)), '#5a5a62')


@building('information', 'callisto', sky_body='jupiter', sky_pos=(0.66, 0.28, 0.26), horizon=0.66)
def hz_callisto_base_camp(cv):
    rng = cv.rng
    for _ in range(7):
        x, y = randx(rng), 0.70 + 0.28 * rng.random()
        r = 0.02 + 0.05 * rng.random() * (y - 0.6)
        D(cv, ell(x, y, r * 1.6, r * 0.6), '#3a3c42', depth=-1, ol=0.2)
    for i, (x, y, L) in enumerate(((0.28, 0.80, 0.46), (0.68, 0.88, 0.42), (0.50, 0.68, 0.30))):
        if i == 2:
            continue
        S(cv, union(rect(x - L / 2, y - 0.10, x + L / 2, y), ell(x - L / 2, y - 0.05, 0.025, 0.05), ell(x + L / 2, y - 0.05, 0.025, 0.05)),
          vgrad('#ffffff', '#a8b0bc', y - 0.10, y), bv=0.03, gl=0.6, sh=0.4)
        D(cv, union(*[rect(x + t * L - 0.005, y - 0.10, x + t * L + 0.005, y) for t in (-0.25, 0, 0.25)]), '#c8a050')
        D(cv, ells([(x + t * L, y - 0.06, 0.012, 0.012) for t in (-0.12, 0.12)]), '#ffd88a')
        S(cv, poly([(x - L / 2 - 0.06, y + 0.01), (x - L / 2 + 0.02, y - 0.05), (x + L / 2 - 0.02, y - 0.04), (x + L / 2 + 0.06, y + 0.01)]), vgrad('#c8ccd4', '#7a7e88', y - 0.05, y + 0.01), bv=0.01, gl=0.3, sh=0.2)   # banked ice
    S(cv, rect(0.47, 0.70, 0.51, 0.79), '#d8dce2', bv=0.006, gl=0.5, sh=0.3)                                # connecting tunnel
    thin(cv, line([(0.82, 0.76), (0.82, 0.56)], mw(0.012, 0.005)), '#9aa0a8', sh=0.2)
    dish_(cv, 0.82, 0.54, 0.06, ang=-30)


@building('information', 'interior', frame='copper', horizon=0.80)
def hz_telepresence_station(cv):
    cv.fill(vgrad('#1a2440', '#0a0e1c', 0.0, 1.0))
    win = rect(0.60, 0.06, 0.94, 0.30)
    cv.over('#04060e', win)
    K.stars(cv, 12, region=lambda x, y: 0.62 < x < 0.92 and 0.07 < y < 0.29)
    from icons_r8_threads_a import inside as _in
    _in(cv, win, lambda c: K.planet(c, 0.80, 0.24, 0.12, 'jupiter'))
    D(cv, sub(rect(0.585, 0.045, 0.955, 0.315), win), '#5a6070')
    for k, (x0, x1) in enumerate(((0.06, 0.48), (0.50, 0.92))):                         # two curved screens: a robot on cracked ice
        def scr(c, x0=x0, x1=x1, k=k):
            c.over(vgrad('#c8dcec', '#f4f8fc', 0.36, 0.70), band(-1, 2))
            c.over('#8a5a3a', lines([((x0 + 0.04, 0.50), (x0 + 0.18, 0.58)), ((x0 + 0.18, 0.58), (x0 + 0.30, 0.52)), ((x0 + 0.12, 0.66), (x0 + 0.26, 0.60))], mw(0.008, 0.003)) * 0.8)
            c.over('#1a2a4a', band(-1, 0.44))
            if k == 1:
                S(c, rrect(x0 + 0.12, 0.52, x0 + 0.30, 0.60, 0.015), '#f2c230', bv=0.008, gl=0.5, sh=0.3)
                for xx in (x0 + 0.15, x0 + 0.27):
                    wheel(c, xx, 0.61, 0.025, col='#2a2a2e', spokes=0)
                thin(c, line([(x0 + 0.26, 0.52), (x0 + 0.28, 0.46)], mw(0.01, 0.004)), '#5a5a62')
                S(c, ell(x0 + 0.28, 0.455, 0.02), '#2a2a2e', bv=0.004, sh=0.1)
        m = rect(x0, 0.36, x1, 0.70)
        S(cv, rrect(x0 - 0.015, 0.345, x1 + 0.015, 0.715, 0.01), '#3a4050', bv=0.006, gl=0.4, sh=0.4)
        _in(cv, m, scr)
        cv.glow(m, '#7ad8ff', 0.04, 0.3)
    S(cv, rect(0.0, 0.74, 1.0, 0.80), '#5a6070', bv=0.008, gl=0.4, sh=0.4)                                  # console
    S(cv, union(ell(0.50, 0.76, 0.14, 0.12), rect(0.36, 0.76, 0.64, 1.0)), '#2a3a5a', bv=0.04, gl=0.3, sh=0.3)   # the operator from behind
    S(cv, ell(0.50, 0.58, 0.075, 0.09), '#3a2a20', bv=0.03, gl=0.3, sh=0.3)
    S(cv, arc(0.50, 0.56, 0.085, 0.085, 180, 360, mw(0.02, 0.008)), '#1a1a1e', bv=0.004, gl=0.5, sh=0.1)
    for x in (0.42, 0.58):
        S(cv, ell(x, 0.58, 0.025, 0.035), '#1a1a1e', bv=0.006, gl=0.5, sh=0.1)


# ===================================================================================== units (2)
@unit('orbit', 'atomic', limb_y=0.97)
def hz_stratospheric_balloon(cv):
    cv.over(vgrad('#020614', '#2a5aa8', 0.0, 0.95), band(-1, 0.94) * 0.7)
    pts = [(0.5 + 0.26 * math.sin(math.pi * t) ** 0.9 * (1.0 - 0.35 * t), 0.06 + 0.46 * t) for t in np.linspace(0, 1, 24)]
    m = poly(pts + [(1 - x, y) for x, y in pts[::-1]])
    S(cv, m, hgrad('#ffffff', '#8a96a8', 0.26, 0.74), bv=0.05, gl=0.95, sh=0.3)
    cv.over('#9aa4b4', lines([((0.5 + k * 0.08, 0.08), (0.5 + k * 0.03, 0.50)) for k in (-2, -1, 1, 2)], mw(0.006, 0.0025)) * m * 0.6)
    thin(cv, line([(0.5, 0.52), (0.5, 0.74)], mw(0.008, 0.003)), '#c8ccd2', sh=0)
    S(cv, poly([(0.47, 0.60), (0.53, 0.60), (0.535, 0.64), (0.465, 0.64)]), '#e86a2a', bv=0.004, sh=0.1)            # parachute pack
    thin(cv, lines([((0.5, 0.74), (0.44, 0.80)), ((0.5, 0.74), (0.56, 0.80))], mw(0.006, 0.002)), '#c8ccd2', sh=0)
    S(cv, rect(0.42, 0.80, 0.58, 0.88), '#f2f2ee', bv=0.01, gl=0.5, sh=0.3)                                  # instrument gondola
    S(cv, ell(0.55, 0.84, 0.018), '#1a1a1e', bv=0.004, gl=0.8, sh=0)
    solar_wing(cv, 0.36, 0.84, 0.08, 0.04, 0)


@unit('underwater', 'atomic')
def hz_research_submersible(cv):
    rng = cv.rng
    for _ in range(9):
        x = randx(rng)
        r = 0.03 + 0.04 * rng.random()
        S(cv, ell(x, 0.90 + 0.04 * rng.random(), r * 1.5, r), '#2a3a34', bv=0.01, gl=0.2, sh=0.3)
    cv.mul(band(-1, 2), 0.75)
    pool(cv, 0.80, 0.90, 0.30, 0.08, '#fff6c8', 0.4)
    submersible(cv, 0.46, 0.50, 0.78, kind='research')


if __name__ == '__main__':
    run('icons_r11_rq', ICONS, 'r11_rq', procs=4)
