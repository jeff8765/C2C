"""Round 11 "Grandeur" - thread RN "the Net": buildings, World Wonders, capstone and units (staging/RN/art_RN.tsv,
technology icons excluded).  Painter r11-art-b4, 2026-11-28.

    python icons_r11_rn.py [ids] [--procs 4]                              -> art/out/r11_rn/icon, big, sheets, lint
    $env:PAINT_MODE='splash'; python icons_r11_rn.py; Remove-Item Env:PAINT_MODE   -> the wonder / capstone splashes
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
import kit_scenery as KS
from icons_r8_threads_a import hat_m, HATC
from icons_r8_units_a import fig as _fig
from icons_r8_world_b import blade
import kit_people as KP

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)


# ===================================================================================== own helpers (thread RN)
def ends():
    return (-0.05, 1.05) if ICON else (XMIN - 0.05, XMAX + 0.05)


MORE_POSES = {
    'work': dict(h=(0.10, 0.80), n=(0.07, 0.70), p=(-0.02, 0.44), l1=[(0.10, 0.24), (0.14, 0.0)], l2=[(-0.04, 0.23), (-0.08, 0.0)],
                 a1=[(0.16, 0.54), (0.28, 0.46)], a2=[(0.12, 0.54), (0.24, 0.42)]),
    'haul': dict(h=(-0.06, 0.86), n=(-0.05, 0.75), p=(0.0, 0.44), l1=[(0.10, 0.24), (0.18, 0.0)], l2=[(-0.06, 0.22), (-0.12, 0.0)],
                 a1=[(0.10, 0.62), (0.24, 0.56)], a2=[(0.08, 0.60), (0.22, 0.52)]),
    'hammer': dict(h=(0.04, 0.90), n=(0.02, 0.78), p=(0.0, 0.46), l1=[(0.06, 0.24), (0.10, 0.0)], l2=[(-0.04, 0.24), (-0.08, 0.0)],
                   a1=[(0.10, 0.88), (0.16, 1.00)], a2=[(0.14, 0.62), (0.24, 0.56)]),
    'hold': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.03, 0.24), (0.05, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                 a1=[(0.12, 0.64), (0.22, 0.62)], a2=[(0.10, 0.62), (0.20, 0.58)]),
}
HATM_KINDS = ('top', 'boater', 'bowler', 'wig', 'toque', 'basin', 'bonnet', 'long', 'bun', 'coif', 'veil', 'skull')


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
    if robe is not None:
        P.pop('l1', None)
        P.pop('l2', None)

    def before():
        if back is not None:
            S(cv, back, hc, bv=hr * 0.4, gl=0.25, sh=0.1, ol=0.45)
        if robe is not None:
            n_, p_ = P['n'], P['p']
            S(cv, poly([(n_[0] - s * 0.09, n_[1] + s * 0.02), (n_[0] + s * 0.09, n_[1] + s * 0.02), (p_[0] + s * 0.15, base), (p_[0] - s * 0.15, base)]),
              vgrad(lighten(robe, 0.08), darken(robe, 0.2), n_[1], base), bv=s * 0.04, gl=0.2, sh=0.2, ol=0.5)

    def mid():
        if hat in HEADGEAR and hat not in ('none',):
            headgear(cv, hat, hx, hy, s, d, hatc)
        elif top is not None:
            KP.put_on(cv, hat, top, hc, hx, hy, hr, d, skin)
    _fig(cv, P, s, coat, legc=legs, skin=skin, feet='#2a2018', mid=mid, before=before)
    return P


def barrel(cv, cx, base, w, h, col='#9a6a3a', hoop='#4a4a50', lying=False):
    if lying:
        S(cv, union(rect(cx - h / 2, base - w, cx + h / 2, base), ell(cx - h / 2, base - w / 2, w * 0.18, w / 2)), vgrad(lighten(col, 0.15), darken(col, 0.3), base - w, base), bv=w * 0.2, gl=0.4, sh=0.35)
        S(cv, ell(cx + h / 2, base - w / 2, w * 0.2, w / 2), lighten(col, 0.1), bv=w * 0.08, gl=0.3, sh=0.1)
        D(cv, union(rect(cx - h * 0.3, base - w, cx - h * 0.24, base), rect(cx + h * 0.22, base - w, cx + h * 0.28, base)), hoop)
        return
    m = poly([(cx - w * 0.42, base), (cx - w * 0.5, base - h * 0.5), (cx - w * 0.42, base - h), (cx + w * 0.42, base - h), (cx + w * 0.5, base - h * 0.5), (cx + w * 0.42, base)])
    S(cv, m, hgrad(lighten(col, 0.2), darken(col, 0.3), cx - w / 2, cx + w / 2), bv=w * 0.12, gl=0.4, sh=0.35)
    cv.over(darken(col, 0.3), lines([((cx + k * w * 0.2, base - h * 0.02), (cx + k * w * 0.22, base - h * 0.98)) for k in (-1.5, -0.5, 0.5, 1.5)], mw(0.005, 0.002)) * m * 0.5)
    for t in (0.14, 0.86):
        D(cv, rect(cx - w * 0.47, base - h * t - h * 0.04, cx + w * 0.47, base - h * t + h * 0.04) * m, hoop)
    S(cv, ell(cx, base - h, w * 0.42, w * 0.10), darken(col, 0.05), bv=0.004, gl=0.3, sh=0)


def barrel_stack(cv, cx, base, w, rows=3):
    for r in range(rows):
        n = rows - r
        for i in range(n):
            barrel(cv, cx + (i - (n - 1) / 2) * w * 0.95, base - r * w * 0.82, w * 0.9, w * 0.9, lying=True)


def amphora(cv, cx, base, s, col='#c0703e', ang=0):
    m = union(ell(cx, base - s * 0.48, s * 0.17, s * 0.28), poly([(cx - s * 0.06, base - s * 0.25), (cx + s * 0.06, base - s * 0.25), (cx, base)]),
              rect(cx - s * 0.04, base - s * 0.9, cx + s * 0.04, base - s * 0.7))
    m = union(m, arc(cx - s * 0.08, base - s * 0.80, s * 0.06, s * 0.08, 90, 270, mw(0.012, 0.005)), arc(cx + s * 0.08, base - s * 0.80, s * 0.06, s * 0.08, -90, 90, mw(0.012, 0.005)))
    if ang:
        m = rot(m, ang, cx, base)
    S(cv, m, hgrad(lighten(col, 0.2), darken(col, 0.3), cx - s * 0.17, cx + s * 0.17), bv=s * 0.05, gl=0.4, sh=0.35)


def vat(cv, x0, y0, x1, y1, rim='#d8ccb0', fill=None):
    """A square salting vat sunk in the ground, seen from above at an angle: a rim, the dark inside, optional contents."""
    S(cv, rect(x0, y0, x1, y1), rim, bv=0.008, gl=0.2, sh=0.3)
    inner = rect(x0 + 0.02, y0 + 0.015, x1 - 0.02, y1 - 0.01)
    D(cv, inner, '#4a4438' if not fill else fill, depth=-1)
    return inner


def herring_layer(cv, x0, x1, y, n, L=0.07, salt=True):
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        fish(cv, x, y, L, col='#7a90a0', belly='#eef4f6', d=1 if i % 2 else -1, kind='herring')
    if salt:
        cv.over('#ffffff', ells([(x0 + (x1 - x0) * ((i * 37) % 23) / 23, y + 0.02 * ((i * 13) % 5 - 2) / 2, 0.006, 0.004) for i in range(20)]) * 0.9)


def palm_tree(cv, x, base, h, lean=0.0, col='#4a8a3a', trunk='#7a6248'):
    """A coconut palm (copied from icons_r11_wm.palm_tree)."""
    top = (x + lean * h, base - h)
    S(cv, taper([(x, base), (x + lean * h * 0.5, base - h * 0.5), top], h * 0.06, h * 0.035), trunk, bv=0.006, sh=0.25)
    for a in (-160, -125, -90, -55, -20, 15, 195):
        ex, ey = top[0] + h * 0.36 * math.cos(math.radians(a)), top[1] + h * 0.36 * math.sin(math.radians(a)) + h * 0.12
        mx, my = top[0] + h * 0.22 * math.cos(math.radians(a)), top[1] + h * 0.22 * math.sin(math.radians(a)) - h * 0.04
        S(cv, blade(bez(top, (mx, my), (ex, ey), 12), h * 0.09, 0.0), col, bv=0.006, gl=0.2, sh=0.25, ol=0.45)


def net_mesh(cv, m, col='#c8b88a', step=0.025, a=0.8):
    g = lines([((x, -0.1), (x + 0.6, 1.1)) for x in np.arange(-1.0, 1.6, step)] + [((x, -0.1), (x - 0.6, 1.1)) for x in np.arange(-0.6, 2.0, step)], mw(0.005, 0.002))
    cv.over(col, g * m * a)


def waves(cv, y0, y1, col='#e8f0f4', n=14, a=0.6):
    a0, a1 = ends()
    rng = cv.rng
    for _ in range(int(n * (a1 - a0))):
        x, y = a0 + (a1 - a0) * rng.random(), y0 + (y1 - y0) * rng.random()
        w = 0.04 + 0.05 * (y - y0) / max(0.01, y1 - y0)
        cv.over(col, arc(x, y + w * 0.3, w, w * 0.35, 200, 340, mw(0.008, 0.003)) * a)


# ===================================================================================== Ancient: Fish Salting
@building('ancient', 'coast', tod='noon', horizon=0.40)
def hz_fish_salting_vats(cv):
    S(cv, rect(-0.05, 0.50, 1.05, 1.05), vgrad('#e0c890', '#c8a870', 0.5, 1.0), bv=0.004, sh=0)           # the floor of beaten earth
    inner = vat(cv, 0.06, 0.54, 0.50, 0.90)
    for i, y in enumerate((0.63, 0.71, 0.79)):                                                             # layers of fish and salt
        cv.over('#f6f4ee', rect(0.08, y - 0.04, 0.48, y - 0.025) * inner)
        herring_layer(cv, 0.09, 0.47, y, 4, L=0.10, salt=False)
    cv.over('#f6f4ee', rect(0.08, 0.83, 0.48, 0.88) * inner * 0.9)
    vat(cv, 0.54, 0.58, 0.90, 0.88, fill='#3a5a5a')
    cv.add('#9ad0d0', rect(0.57, 0.60, 0.87, 0.64) * 0.25)
    amphora(cv, 0.86, 0.98, 0.42, ang=18)


def _baelo_splash(cv):
    for x, c in ((-0.16, '#e8dcc0'), (-0.04, '#c86a4a')):
        figure(cv, x, 0.97, 0.18, d=1, pose='haul', coat=c, legs=SKINS[3], skin=SKINS[3])
    fish(cv, 0.06, 0.93, 0.14, col='#5a6a8a', belly='#e8eef4', d=-1)
    galley_boat(cv, -0.12, 0.535, 0.16)
    for x in np.arange(1.04, 1.22, 0.05):
        amphora(cv, x, 0.86, 0.14)
    figure(cv, 0.98, 0.95, 0.18, d=-1, pose='work', coat='#e8dcc0', legs=SKINS[2], skin=SKINS[2])


def galley_boat(cv, cx, wl, L, d=1, sail=True):
    """A small Phoenician fishing boat: round hull, a carved horse's head on the stem, one square sail."""
    Q = lambda a, b: (cx + d * a * L, wl + b * L)
    S(cv, poly([Q(-0.50, -0.14), Q(-0.40, 0.06), Q(0.38, 0.06), Q(0.48, -0.10), Q(0.44, -0.10), Q(0.36, -0.04), Q(-0.40, -0.04), Q(-0.46, -0.14)]), vgrad('#8a5a30', '#4a2c14', wl - L * 0.14, wl + L * 0.06), bv=0.008, gl=0.3, sh=0.25)
    S(cv, poly([Q(0.44, -0.10), Q(0.50, -0.28), Q(0.60, -0.30), Q(0.62, -0.24), Q(0.54, -0.22), Q(0.50, -0.10)]), '#7a4a26', bv=0.006, gl=0.3, sh=0.2)   # the horse head
    D(cv, ell(*Q(0.56, -0.26), L * 0.012), '#1a1410')
    if sail:
        thin(cv, line([Q(0.0, -0.04), Q(0.0, -0.62)], mw(0.01, 0.004)), '#4a3020')
        S(cv, poly([Q(-0.20, -0.58), Q(0.20, -0.58), Q(0.22, -0.18), Q(-0.22, -0.18)]), vgrad('#f0e2c0', '#c8b088', wl - L * 0.6, wl), bv=0.008, gl=0.2, sh=0.2)
        cv.over('#a8402a', rect(cx - L * 0.22, wl - L * 0.42, cx + L * 0.22, wl - L * 0.36) * poly([Q(-0.20, -0.58), Q(0.20, -0.58), Q(0.22, -0.18), Q(-0.22, -0.18)]) * 0.8)
        thin(cv, line([Q(-0.24, -0.59), Q(0.24, -0.59)], mw(0.01, 0.004)), '#4a3020')
    cv.add('#ffffff', blur(rect(cx - L * 0.5, wl + L * 0.05, cx + L * 0.5, wl + L * 0.08), 0.006) * 0.35)


@wonder('ancient', 'coast', flank=None, tod='noon', people='none', splash=_baelo_splash, horizon=0.46, water='#1e6aa8')
def hz_salteries_of_baelo_claudia(cv):
    a0, a1 = ends()
    if not ICON:
        K.hills(cv, 0.45, '#8aa0b8', 0.02)                                        # the hills of Africa across the strait
    S(cv, poly([(a0, 0.56), (a1, 0.50), (a1, 1.05), (a0, 1.05)]), vgrad('#ecd6a0', '#d0b47a', 0.5, 1.0), bv=0.004, sh=0)   # the beach
    # the town behind: the columns of the forum's temples, a theatre's curve
    for cx, n in ((0.24, 4), (0.62, 4)) + (((1.02, 4),) if not ICON else ()):
        S(cv, rect(cx - 0.13, 0.48, cx + 0.13, 0.52), '#e8dcc0', bv=0.004, sh=0.3)
        for x in np.linspace(cx - 0.11, cx + 0.11, n):
            S(cv, rect(x - 0.012, 0.32, x + 0.012, 0.48), vgrad('#f4ecd8', '#c8b898', 0.32, 0.48), bv=0.005, gl=0.3, sh=0.25)
        S(cv, rect(cx - 0.13, 0.29, cx + 0.13, 0.32), '#e8dcc0', bv=0.004, sh=0.25)
        S(cv, poly([(cx - 0.13, 0.29), (cx, 0.24), (cx + 0.13, 0.29)]), '#e0d4b8', bv=0.004, sh=0.25)
    S(cv, ell(0.86, 0.52, 0.10, 0.06) * band(-9, 0.52), '#d8c8a8', bv=0.008, sh=0.3)
    cv.over('#a89878', ring(0.86, 0.52, 0.07, 0.04, mw(0.006, 0.0025)) * band(-9, 0.52) * 0.6)
    # rows of square salting vats in the sand
    xs = np.arange(a0 + 0.04, a1 - 0.1, 0.17) if not ICON else np.arange(0.06, 0.95, 0.225)
    for r, (y0, h) in enumerate(((0.60, 0.10), (0.74, 0.12))):
        for i, x in enumerate(xs):
            inner = vat(cv, x, y0, x + 0.19 - 0.02 * r, y0 + h, rim='#e4d6b4', fill=('#3a5a6a' if (i + r) % 3 == 0 else '#6a7a80'))
            if (i + r) % 3:
                herring_layer(cv, x + 0.03, x + 0.16, y0 + h * 0.55, 2, L=0.07)
    amphora(cv, 0.90, 0.99, 0.18)
    amphora(cv, 0.80, 0.99, 0.16, ang=-10)


# ===================================================================================== Medieval: Herring Fishery, Salt Cod Trade
@building('medieval', 'workshop')
def hz_herring_packing_house(cv):
    S(cv, rect(0.46, 0.62, 1.04, 0.68), '#7a5a3a', bv=0.008, gl=0.3, sh=0.4)                # the gutting table
    for x in (0.52, 0.98):
        S(cv, rect(x - 0.012, 0.68, x + 0.012, 0.90), '#5a3a22', bv=0.004, sh=0.3)
    S(cv, ell(0.75, 0.62, 0.26, 0.10) * band(-9, 0.625), '#f2f2ee', bv=0.01, gl=0.2, sh=0)   # coarse salt
    for i, (x, y) in enumerate(((0.58, 0.58), (0.68, 0.55), (0.80, 0.56), (0.92, 0.59), (0.64, 0.61), (0.76, 0.60), (0.88, 0.62))):
        fish(cv, x, y, 0.12, col='#6a8494', belly='#f0f6f8', d=1 if i % 2 else -1, kind='herring')
    barrel(cv, 0.30, 0.92, 0.30, 0.34, col='#a8743e')                                        # the barrel being hooped
    P = figure(cv, 0.14, 0.94, 0.62, d=1, pose='hammer', coat='#8a6a4a', legs='#4a3a2a', hat='coif', hatc='#e8dcc0')
    hx, hy = P['a1'][1]
    thin(cv, line([(hx, hy + 0.02), (hx + 0.05, hy - 0.10)], mw(0.016, 0.006)), '#7a5a34', sh=0.2)
    S(cv, rot(rect(hx + 0.01, hy - 0.14, hx + 0.11, hy - 0.10), -25, hx + 0.06, hy - 0.12), '#5a5e66', bv=0.006, gl=0.7, sh=0.3)
    S(cv, rect(0.17, 0.60, 0.43, 0.63), '#5a5e66', bv=0.004, gl=0.6, sh=0.2)                 # the hoop going on


def cog(cv, cx, wl, L, d=1, hull='#6a4a2c', sail='#e8dcc0'):
    """A Hanseatic cog: a high round clinker hull, straight sternpost, castles fore and aft, one square sail."""
    Q = lambda a, b: (cx + d * a * L, wl + b * L)
    S(cv, poly([Q(-0.42, -0.24), Q(-0.40, 0.06), Q(0.36, 0.06), Q(0.50, -0.26), Q(0.40, -0.18), Q(-0.36, -0.16)]), vgrad(lighten(hull, 0.15), darken(hull, 0.3), wl - L * 0.25, wl + L * 0.06), bv=0.008, gl=0.3, sh=0.25)
    cv.over(darken(hull, 0.35), lines([(Q(-0.40, -0.10 + 0.05 * k), Q(0.44, -0.12 + 0.05 * k)) for k in range(3)], mw(0.005, 0.002)) * 0.6)
    S(cv, poly([Q(-0.44, -0.36), Q(-0.24, -0.36), Q(-0.24, -0.18), Q(-0.42, -0.18)]), lighten(hull, 0.08), bv=0.006, sh=0.2)
    S(cv, poly([Q(0.30, -0.34), Q(0.48, -0.34), Q(0.46, -0.22), Q(0.32, -0.20)]), lighten(hull, 0.08), bv=0.006, sh=0.2)
    thin(cv, line([Q(0.0, -0.16), Q(0.0, -0.95)], mw(0.012, 0.005)), '#4a3020')
    S(cv, poly([Q(-0.22, -0.88), Q(0.22, -0.88), Q(0.25, -0.30), Q(-0.25, -0.30)]), vgrad(sail, darken(sail, 0.15), wl - L * 0.9, wl - L * 0.3), bv=0.01, gl=0.2, sh=0.2)
    thin(cv, line([Q(-0.25, -0.89), Q(0.25, -0.89)], mw(0.01, 0.004)), '#4a3020')
    cv.add('#ffffff', blur(rect(cx - L * 0.45, wl + L * 0.05, cx + L * 0.45, wl + L * 0.08), 0.006) * 0.35)


def booth(cv, cx, base, w, h, col='#8a6a48', roof='#5a4a3a'):
    S(cv, rect(cx - w / 2, base - h, cx + w / 2, base), vgrad(lighten(col, 0.1), darken(col, 0.2), base - h, base), bv=0.004, gl=0.15, sh=0.35)
    cv.over(darken(col, 0.3), lines([((x, base - h), (x, base)) for x in np.arange(cx - w / 2 + 0.015, cx + w / 2, 0.02)], mw(0.004, 0.0016)) * 0.4)
    S(cv, poly([(cx - w / 2 - 0.012, base - h + 0.004), (cx, base - h - w * 0.45), (cx + w / 2 + 0.012, base - h + 0.004)]), roof, bv=0.006, gl=0.2, sh=0.3)
    D(cv, rect(cx - w * 0.15, base - h * 0.6, cx + w * 0.15, base), '#2a1a10', depth=-1)


def _scania_splash(cv):
    for x in (-0.20, -0.05, 1.08):
        S(cv, rect(x - 0.06, 0.88, x + 0.06, 0.90), '#7a5a3a', bv=0.004, sh=0.3)
        figure(cv, x, 0.98, 0.16, d=1, pose='work', coat='#8a7a5a', legs='#4a3a2a', hat='coif')
    galley_free = [(1.18, 0.62)]
    for x, y in galley_free:
        cog(cv, x, y, 0.16, d=-1)


@wonder('medieval', 'coast', flank=None, tod='day', people='none', splash=_scania_splash, horizon=0.48, water='#4a7a98')
def hz_scania_market(cv):
    a0, a1 = ends()
    cog(cv, 0.72, 0.52, 0.26, d=-1)
    if not ICON:
        cog(cv, -0.14, 0.50, 0.18, d=1)
        cog(cv, 1.12, 0.51, 0.14, d=-1)
    S(cv, poly([(a0, 0.62), (0.30, 0.58), (a1, 0.66), (a1, 1.05), (a0, 1.05)]), vgrad('#e8d8b0', '#c8b080', 0.58, 1.0), bv=0.006, gl=0.1, sh=0.2)   # the sandy spit
    cv.add('#ffffff', blur(line(bez((a0, 0.62), (0.3, 0.575), (a1, 0.66), 20), 0.01), 0.008) * 0.6)
    xs = np.arange(a0 + 0.05, a1, 0.16) if not ICON else (0.10, 0.30, 0.50)
    for i, x in enumerate(xs):                                                              # the rows of wooden booths
        booth(cv, x, 0.74 + 0.02 * (i % 2), 0.14, 0.12, col=('#8a6a48', '#7a5a3a', '#9a7a52')[i % 3])
    barrel_stack(cv, 0.72, 0.94, 0.11, rows=3)
    barrel_stack(cv, 0.26, 0.96, 0.08, rows=2)
    for i, x in enumerate((0.42, 0.50)):
        barrel(cv, x, 0.94, 0.08, 0.10, col='#a8743e')


@building('medieval', 'coast', tod='day', horizon=0.36, water='#3a7090')
def hz_flake_yard(cv):
    S(cv, poly([(-0.05, 0.44), (0.40, 0.40), (1.05, 0.46), (1.05, 1.05), (-0.05, 1.05)]), vgrad('#8a8a86', '#5a5a58', 0.40, 1.0), bv=0.01, gl=0.1, sh=0.2)   # the rocky shore
    for (x, y, r) in ((0.10, 0.96, 0.07), (0.90, 0.95, 0.08)):
        S(cv, ell(x, y, r, r * 0.6), '#6a6a68', bv=0.02, gl=0.2, sh=0.3)
    for x in (0.08, 0.50, 0.92):                                                            # the legs of the low rack
        thin(cv, line([(x, 0.90), (x, 0.70)], mw(0.022, 0.009)), '#7a7468', sh=0.3)
    rack = poly([(0.02, 0.46), (0.98, 0.44), (1.04, 0.74), (-0.04, 0.76)])                  # the sloping bed of poles and spruce boughs
    S(cv, rack, vgrad('#7a6c5a', '#4a4034', 0.44, 0.76), bv=0.008, gl=0.1, sh=0.45)
    cv.over('#3a5a34', lines([((x, 0.45), (x + 0.04 + (x - 0.5) * 0.08, 0.75)) for x in np.arange(0.0, 1.0, 0.035)], mw(0.006, 0.0025)) * rack * 0.6)
    for r, (y, s) in enumerate(((0.50, 0.13), (0.59, 0.15), (0.69, 0.17))):                # split cod laid open, white flesh up, in rows
        for i in range(4 if r < 2 else 3):
            x = 0.14 + i * (0.24 if r < 2 else 0.31) + 0.06 * (r % 2)
            cod = poly([(x - s * 0.55, y), (x - s * 0.25, y - s * 0.26), (x + s * 0.30, y - s * 0.22), (x + s * 0.42, y - s * 0.06), (x + s * 0.62, y - s * 0.16),
                        (x + s * 0.58, y), (x + s * 0.62, y + s * 0.16), (x + s * 0.42, y + s * 0.06), (x + s * 0.30, y + s * 0.22), (x - s * 0.25, y + s * 0.26)])
            S(cv, cod, vgrad('#fbf6e8', '#d8ccb0', y - s * 0.26, y + s * 0.26), bv=s * 0.08, gl=0.3, sh=0.3)
            D(cv, line([(x - s * 0.5, y), (x + s * 0.4, y)], mw(0.008, 0.003)), '#c8a878')


def _redbay_splash(cv):
    for x in np.arange(1.02, 1.22, 0.06):
        barrel(cv, x, 0.92, 0.06, 0.07, col='#8a6a3a')
    S(cv, poly([(-0.22, 0.86), (0.0, 0.84), (-0.02, 0.88), (-0.20, 0.90)]), '#7a5a3a', bv=0.006, sh=0.3)      # a whaleboat drawn up
    figure(cv, 0.06, 0.94, 0.17, d=1, pose='work', coat='#4a3a3a', legs='#3a3430', hat='beret', hatc='#2a2a3a')
    figure(cv, -0.10, 0.95, 0.16, d=1, pose='stand', coat='#6a4a3a', legs='#3a3430', hat='beret', hatc='#3a2a2a')


@wonder('medieval', 'coast', flank=None, tod='storm', people='none', splash=_redbay_splash, horizon=0.50, water='#4a6a7a', clouds=0.6)
def hz_red_bay_whaling_station(cv):
    a0, a1 = ends()
    if not ICON:
        K.hills(cv, 0.49, '#6a7468', 0.04)
    ship(cv, 0.74, 0.56, 0.36, kind='sail', d=-1, hull='#3a2a20', trim='#8a3a2a', sail='#d8d0c0')      # the Basque galleon at anchor
    S(cv, poly([(a0, 0.66), (0.40, 0.62), (a1, 0.72), (a1, 1.05), (a0, 1.05)]), vgrad('#7a7a76', '#4a4a48', 0.62, 1.0), bv=0.01, gl=0.15, sh=0.2)   # the rocky shore
    # the stone tryworks: a low furnace wall with fire arches, copper cauldrons on top, under a red-tiled shelter
    S(cv, rect(0.06, 0.66, 0.56, 0.90), vgrad('#9a948a', '#5a5650', 0.66, 0.9), bv=0.008, gl=0.15, sh=0.4)
    cv.over('#4a4640', lines([((0.06, y), (0.56, y)) for y in np.arange(0.70, 0.90, 0.04)] + [((x + 0.03 * (int(y * 25) % 2), y), (x + 0.03 * (int(y * 25) % 2), y + 0.04)) for y in np.arange(0.66, 0.90, 0.04) for x in np.arange(0.06, 0.56, 0.06)], mw(0.005, 0.002)) * rect(0.06, 0.66, 0.56, 0.90) * 0.4)
    for x in (0.16, 0.31, 0.46):
        arch_m = union(rect(x - 0.04, 0.80, x + 0.04, 0.90), ell(x, 0.80, 0.04))
        D(cv, arch_m, '#2a1006', depth=-1)
        cv.glow(ell(x, 0.86, 0.03, 0.025), '#ff8a2a', 0.04, 0.9)
        S(cv, ell(x, 0.65, 0.065, 0.03) * band(0.64, 9), '#b86a3a', bv=0.008, gl=0.6, sh=0.2)
        S(cv, ell(x, 0.645, 0.06, 0.014), '#2a1a10', bv=0.004, sh=0)
    for x in (0.08, 0.54):
        S(cv, rect(x - 0.01, 0.44, x + 0.01, 0.66), '#5a4030', bv=0.003, sh=0.2)
    S(cv, poly([(0.02, 0.46), (0.31, 0.36), (0.60, 0.46)]), vgrad('#c8503a', '#7a2a1e', 0.36, 0.46), bv=0.008, gl=0.2, sh=0.35)
    cv.over('#5a1a10', lines([((x, 0.36 + abs(x - 0.31) * 0.34), (x, 0.46)) for x in np.arange(0.04, 0.60, 0.025)], mw(0.004, 0.0016)) * poly([(0.02, 0.46), (0.31, 0.36), (0.60, 0.46)]) * 0.4)
    K.puff(cv, 0.40, 0.30, 0.07, 5, col='#c8c4bc', drift=(0.05, -0.04), a=0.7)
    barrel(cv, 0.66, 0.94, 0.09, 0.11, col='#8a6a3a')
    barrel(cv, 0.78, 0.96, 0.09, 0.11, col='#7a5a32')


# ===================================================================================== Industrial: Fish Hatcheries, Fisheries Science
@building('industrial', 'lab')
def hz_fish_hatchery(cv):
    S(cv, rect(-0.05, 0.20, 1.05, 0.24), '#8a9098', bv=0.006, gl=0.5, sh=0.3)               # the water main
    S(cv, rect(-0.05, 0.80, 1.05, 0.86), '#6a5a48', bv=0.008, sh=0.4)                      # the trough bench
    for i, x in enumerate((0.16, 0.39, 0.62, 0.85)):
        thin(cv, line([(x, 0.24), (x, 0.36)], mw(0.014, 0.005)), '#7a8088', sh=0.1)
        jar = union(rect(x - 0.08, 0.38, x + 0.08, 0.72), ell(x, 0.72, 0.08, 0.06), ell(x, 0.38, 0.08, 0.025))
        S(cv, jar, vgrad('#e8f6fa', '#9ac8d8', 0.36, 0.78), bv=0.02, gl=0.9, sh=0.3, ol=0.4)
        eggs = rect(x - 0.065, 0.54 - 0.03 * (i % 2), x + 0.065, 0.74) * ell(x, 0.64, 0.075, 0.14)
        cv.over('#f08a2a', eggs * 0.9)
        cv.over('#ffc070', ells([(x - 0.05 + 0.1 * ((k * 37) % 11) / 11, 0.56 + 0.16 * ((k * 17) % 13) / 13, 0.008, 0.008) for k in range(16)]) * eggs * 0.9)
        cv.add('#ffffff', ells([(x - 0.02 + 0.03 * (k % 2), 0.44 + 0.04 * k, 0.008, 0.008) for k in range(3)]) * 0.6)   # rising bubbles
        cv.add('#ffffff', rect(x - 0.06, 0.40, x - 0.045, 0.70) * 0.35)
        S(cv, rect(x - 0.02, 0.78, x + 0.02, 0.80), '#7a8088', bv=0.003, sh=0.2)


def _heeia_splash(cv):
    for x in (-0.18, -0.06, 1.08, 1.20):                                                           # coconut palms on the shore
        palm_tree(cv, x, 0.455, 0.24, lean=0.08 if x > 0.5 else -0.06)
    S(cv, poly([(0.02, 0.44), (0.07, 0.38), (0.12, 0.44)]), '#b89a5a', bv=0.008, sh=0.3)          # a thatched house
    S(cv, rect(0.035, 0.44, 0.105, 0.46), '#8a6a4a', bv=0.004, sh=0.3)
    for x in (0.86, 0.96):                                                                         # outrigger canoes drawn up
        S(cv, poly([(x - 0.05, 0.445), (x + 0.05, 0.445), (x + 0.04, 0.458), (x - 0.04, 0.458)]), '#6a3a1e', bv=0.003, sh=0.2)
        S(cv, rect(x - 0.035, 0.435, x + 0.035, 0.44), '#7a4a26', bv=0.002, sh=0.1)
    figure(cv, 0.72, 0.90, 0.11, d=-1, pose='stand', coat='#c8a878', legs=SKINS[3], skin=SKINS[3])     # the caretaker at the sluice gate


@wonder('industrial', 'coast', flank=None, tod='noon', people='none', splash=_heeia_splash, horizon=0.36, water='#2ab0c0')
def hz_heeia_fishpond(cv):
    a0, a1 = ends()
    xs_ = np.linspace(a0, a1, 90)                                                                # the steep, fluted green wall of the Ko'olau
    crest = np.interp(xs_, [-0.30, -0.16, -0.05, 0.06, 0.14, 0.24, 0.34, 0.42, 0.52, 0.62, 0.72, 0.80, 0.90, 1.00, 1.12, 1.30], [0.27, 0.185, 0.225, 0.165, 0.185, 0.130, 0.080, 0.150, 0.175, 0.125, 0.180, 0.145, 0.100, 0.170, 0.150, 0.235])
    jag = np.interp(np.arange(90), np.arange(0, 90, 3), np.random.default_rng(5).normal(0, 0.007, 30))
    wall_ = poly([(a0, 0.41)] + [(float(x), float(y)) for x, y in zip(xs_, crest + jag)] + [(a1, 0.41)])
    S(cv, wall_, vgrad('#5cae52', '#2f7a3c', 0.08, 0.40), bv=0.010, gl=0.1, sh=0.2)
    KS.rock_face(cv, wall_, 12, a=0.85, ribs=1.35)
    fl_ = KS.samp(KS.tile(1.5, 66, sx=0.35, sy=3.0), XN * 1.6, YN * 0.55)                          # flutes worn by the rain, from the crest to the foot
    cv.over('#123a22', wall_ * np.clip(-fl_ * 0.40, 0, 0.55))
    cv.over('#b4e27a', wall_ * np.clip(fl_ * 0.26, 0, 0.34))
    foot = poly([(a0, 0.41)] + [(float(x), float(0.365 + 0.018 * math.sin(9 * x) + 0.010 * math.sin(23 * x))) for x in xs_] + [(a1, 0.41)])
    cv.over(vgrad('#4d9a40', '#2c6a30', 0.35, 0.41), blur(foot, 0.004) * 0.9)                      # forest at its foot
    for x_, y_, s_ in ((0.33, 0.115, 0.050), (0.88, 0.135, 0.056)) + (((-0.12, 0.215, 0.050), (1.12, 0.185, 0.045)) if not ICON else ()):
        K.puff(cv, x_, y_, s_, 4, col='#f2f6f8', drift=(0.055, 0.006), a=0.55)                     # trade-wind cloud on the summits
    S(cv, rect(a0, 0.40, a1, 0.46), vgrad('#c8b888', '#7a9a58', 0.40, 0.46), bv=0.004, sh=0)              # the shore
    pond = ell(0.40, 0.66, 0.50, 0.24) * band(0.45, 9)
    cv.over(vgrad('#3a8a6a', '#1e5a48', 0.45, 0.9), pond)                                              # the calm green pond
    cv.add('#c8f0d8', ell(0.30, 0.56, 0.18, 0.02) * 0.2)
    # the long curving wall of black lava and white coral stones, a wooden sluice gate in it
    wall = sub(ell(0.40, 0.66, 0.53, 0.27), ell(0.40, 0.66, 0.49, 0.235)) * band(0.45, 9)
    S(cv, wall, '#2a2a2e', bv=0.012, gl=0.3, sh=0.35)
    rng = cv.rng
    for a in np.linspace(5, 175, 34):
        x, y = 0.40 + 0.51 * math.cos(math.radians(a)), 0.66 + 0.253 * math.sin(math.radians(a))
        if y > 0.46:
            cv.over('#4a4a50' if rng.random() < 0.8 else '#e8e4d8', ell(x + 0.005 * rng.random(), y, 0.012, 0.009) * 0.8)
    gx, gy = 0.40 + 0.51 * math.cos(math.radians(60)), 0.66 + 0.253 * math.sin(math.radians(60))
    S(cv, rect(gx - 0.05, gy - 0.05, gx + 0.05, gy + 0.03), '#8a6a42', bv=0.006, gl=0.3, sh=0.35)
    cv.over('#4a3420', lines([((gx - 0.05 + 0.02 * k, gy - 0.05), (gx - 0.05 + 0.02 * k, gy + 0.03)) for k in range(1, 5)] + [((gx - 0.05, gy - 0.01), (gx + 0.05, gy - 0.01))], mw(0.006, 0.0025)) * 0.8)
    for (x, y) in ((0.30, 0.64), (0.46, 0.70), (0.38, 0.60)):
        fish(cv, x, y, 0.07, col='#6a8a88', belly='#c8d8d0', d=1)


@wonder('industrial', 'interior', national=True, people='none')
def hz_capstone_net(cv):
    if ICON:
        cv.fill(rgrad(0.5, 0.45, 0.75, '#2a3a6a', '#0a1028'))
        S(cv, ell(0.5, 0.5, 0.38), rgrad(0.40, 0.38, 0.55, '#f0c070', '#7a4a1a'), bv=0.05, gl=0.8, sh=0.5)       # the bronze seal
        S(cv, ell(0.5, 0.5, 0.30), rgrad(0.44, 0.42, 0.42, '#d89a50', '#8a5a24'), bv=0.02, gl=0.5, sh=0, depth=-0.6)
        for a in np.linspace(0, 2 * math.pi, 15)[:-1]:
            S(cv, star(0.5 + 0.34 * math.cos(a), 0.5 + 0.34 * math.sin(a), 0.022, 5, 0.45), '#e8eef4', bv=0.003, gl=0.8, sh=0.2, ol=0.4)
        for k in range(3):                                                                    # waves
            S(cv, arc(0.38 + 0.12 * k, 0.66, 0.06, 0.03, 180, 360, mw(0.026, 0.01)), '#2a3a6a', bv=0.004, gl=0.4, sh=0, ol=0.4)
        S(cv, rot(union(ell(0.50, 0.46, 0.16, 0.06), poly([(0.34, 0.46), (0.26, 0.40), (0.28, 0.46), (0.26, 0.52)])), -30, 0.5, 0.48),
          vgrad('#e8eef4', '#8a98a8', 0.38, 0.56), bv=0.02, gl=0.9, sh=0.4)                  # the leaping fish, silver
        D(cv, ell(0.62, 0.38, 0.012), '#1a1a1a')
        return
    # splash: the Commission's laboratory at Woods Hole in the 1880s
    a0, a1 = XMIN - 0.05, XMAX + 0.05
    K.sky(cv, 'day', horizon=0.62, clouds=0.25)
    K.sea(cv, '#2a5a8a', horizon=0.62)
    S(cv, poly([(a0, 0.62), (a0, 0.56), (-0.10, 0.58), (0.30, 0.60), (0.30, 0.62)]), '#5a8a48', bv=0.006, sh=0.2)
    for x in (0.80, 1.10):
        ship(cv, x, 0.66, 0.16, kind='schooner', d=-1, hull='#2a2a30', sail='#f4f0e4')
    S(cv, rect(a0, 0.80, 0.70, 1.05), vgrad('#9a948a', '#6a665e', 0.8, 1.0), bv=0.008, sh=0.3)     # the stone wharf
    b = house(cv, 0.20, 0.80, 0.44, 0.26, wall='#f2f0ea', roof='hip', roofc='#5a6068', rh=0.08, windows='rows', storeys=2, courses=None)
    S(cv, union(rect(0.17, b['roof_top'] - 0.06, 0.23, b['roof_top'] + 0.01), poly([(0.16, b['roof_top'] - 0.06), (0.20, b['roof_top'] - 0.10), (0.24, b['roof_top'] - 0.06)])), '#f2f0ea', bv=0.004, sh=0.3)
    ship(cv, 0.86, 0.78, 0.42, kind='steamer', d=-1, hull='#f2f0ea', trim='#2a3a6a', upper='#f4f2ec', funnel='#2a2a2e')
    for x in (-0.18, 0.52):                                                                    # tanks and jars on the wharf
        S(cv, rect(x - 0.05, 0.84, x + 0.05, 0.90), '#7a5a3a', bv=0.006, sh=0.3)
        for k in (-1, 0, 1):
            S(cv, rect(x + k * 0.03 - 0.01, 0.80, x + k * 0.03 + 0.01, 0.84), '#cfe8f0', bv=0.004, gl=0.8, sh=0.2)
    for i, x in enumerate((-0.08, 0.44, 0.60)):
        figure(cv, x, 0.97, 0.20, d=1 if i % 2 else -1, pose='work', coat='#f2f0e8', legs='#2a2a3a', hat='hair')


@building('industrial', 'interior')
def hz_landings_statistics_office(cv):
    S(cv, rect(-0.05, 0.62, 1.05, 0.70), '#3a5a44', bv=0.008, gl=0.3, sh=0.4)               # the counter, dark green
    for k in (-1, 1):                                                                          # the ledger, ruled lines only
        pg = poly([(0.30, 0.50), (0.30 + k * 0.24, 0.52), (0.30 + k * 0.24, 0.68), (0.30, 0.66)])
        S(cv, pg, '#f6f0e0', bv=0.006, gl=0.2, sh=0.3)
        cv.over('#7a8a9a', lines([((0.30 + k * 0.03, 0.54 + 0.018 * i), (0.30 + k * 0.21, 0.555 + 0.018 * i)) for i in range(7)], mw(0.005, 0.002)) * 0.6)
        cv.over('#b83a2a', line([(0.30 + k * 0.08, 0.52), (0.30 + k * 0.08, 0.67)], mw(0.005, 0.002)) * 0.6)
    thin(cv, line([(0.40, 0.60), (0.56, 0.48)], mw(0.014, 0.005)), '#2a2a2e', sh=0.3)          # the pen
    # the brass scales with a single fish on one pan
    S(cv, rect(0.75, 0.24, 0.77, 0.62), '#c8a048', bv=0.004, gl=0.8, sh=0.3)
    S(cv, rect(0.70, 0.60, 0.82, 0.63), '#a8802a', bv=0.004, gl=0.6, sh=0.3)
    S(cv, line([(0.60, 0.28), (0.92, 0.24)], mw(0.016, 0.006)), '#d8b050', bv=0.004, gl=0.8, sh=0.3)
    for (x, y) in ((0.62, 0.28), (0.90, 0.24)):
        thin(cv, lines([((x, y), (x - 0.05, y + 0.18)), ((x, y), (x + 0.05, y + 0.18))], mw(0.006, 0.0025)), '#8a6a2a', sh=0)
    S(cv, ell(0.62, 0.48, 0.08, 0.02), '#d8b050', bv=0.006, gl=0.8, sh=0.3)
    S(cv, ell(0.90, 0.44, 0.08, 0.02), '#d8b050', bv=0.006, gl=0.8, sh=0.3)
    fish(cv, 0.62, 0.43, 0.20, col='#5a7a8a', belly='#e8f0f2', d=-1)


# ===================================================================================== Atomic: Fisheries Management
@building('atomic', 'harbour', tod='day', horizon=0.48)
def hz_fisheries_quota_board(cv):
    S(cv, rect(-0.05, 0.70, 1.05, 1.05), vgrad('#a08a6a', '#6a5a44', 0.7, 1.0), bv=0.006, sh=0.2)        # the wooden quay
    cv.over('#4a3a2a', lines([((-0.05, y), (1.05, y)) for y in np.arange(0.74, 1.0, 0.05)], mw(0.006, 0.0025)) * 0.5)
    for r in range(3):                                                                          # the stack of fish crates
        for i in range(3 - r):
            x0 = 0.04 + i * 0.16 + r * 0.08
            y1 = 0.92 - r * 0.10
            S(cv, rect(x0, y1 - 0.10, x0 + 0.15, y1), '#c8a878', bv=0.006, gl=0.2, sh=0.35)
            cv.over('#7a5a3a', lines([((x0, y1 - 0.067), (x0 + 0.15, y1 - 0.067)), ((x0, y1 - 0.033), (x0 + 0.15, y1 - 0.033))], mw(0.005, 0.002)) * 0.6)
            if r == 2 - i or r == 2:
                cv.over('#c8d4dc', ells([(x0 + 0.04 + 0.035 * k, y1 - 0.10, 0.025, 0.012) for k in range(3)]) * band(-9, y1 - 0.098))
    # the measuring board with a fish on it, and the inspector with his clipboard
    S(cv, rect(0.48, 0.84, 0.80, 0.90), '#e8d8b0', bv=0.006, gl=0.2, sh=0.35)
    cv.over('#3a3a3a', lines([((x, 0.84), (x, 0.86 + 0.012 * (int(x * 100) % 5 == 0))) for x in np.arange(0.50, 0.80, 0.02)], mw(0.005, 0.002)) * 0.8)
    fish(cv, 0.62, 0.84, 0.22, col='#6a7a88', belly='#eef2f4', d=1)
    P = figure(cv, 0.84, 0.97, 0.60, d=-1, pose='hold', coat='#1e2a4a', legs='#2a2a34', hat='none')
    hx, hy = P['h']
    headgear(cv, 'cap', hx, hy, 0.60, -1, '#1e2a4a')
    ax, ay = P['a1'][1]
    S(cv, rect(ax - 0.07, ay - 0.08, ax + 0.0, ay + 0.02), '#d8c8a0', bv=0.004, gl=0.3, sh=0.3)
    D(cv, rect(ax - 0.06, ay - 0.065, ax - 0.01, ay + 0.01), '#f6f4ee')
    cv.over('#5a5a6a', lines([((ax - 0.055, ay - 0.05 + 0.014 * i), (ax - 0.015, ay - 0.05 + 0.014 * i)) for i in range(4)], mw(0.004, 0.0016)) * 0.7)


# ===================================================================================== Transhuman: Habitat Aquaculture (habitat)
@building('transhuman', 'habitat')
def hz_habitat_fish_deck(cv):
    cv.fill(vgrad('#5a6470', '#2a3038', 0.0, 1.0))
    deck = poly(bez((-0.1, 0.70), (0.5, 0.58), (1.1, 0.70), 16) + [(1.1, 1.05), (-0.1, 1.05)])                # the curved deck rising to the sides
    S(cv, deck, vgrad('#8a929c', '#4a525c', 0.6, 1.0), bv=0.006, gl=0.3, sh=0.2)
    cv.over('#3a424c', lines([((x, 0.62 + 0.4 * (x - 0.5) ** 2), (x + (x - 0.5) * 0.3, 1.05)) for x in np.arange(-0.1, 1.1, 0.12)], mw(0.005, 0.002)) * deck * 0.5)
    for x, y, r in ((0.16, 0.66, 0.11), (0.50, 0.62, 0.12), (0.84, 0.66, 0.11)):                              # lamps over the tanks
        S(cv, rect(x - 0.06, 0.10, x + 0.06, 0.13), '#3a3e46', bv=0.004, sh=0.2)
        cv.add('#fff6d8', blur(poly([(x - 0.05, 0.13), (x + 0.05, 0.13), (x + r * 1.2, y - 0.1), (x - r * 1.2, y - 0.1)]), 0.03) * 0.25)
        S(cv, union(rect(x - r, y - 0.28, x + r, y), ell(x, y, r, r * 0.3)), vgrad('#7ad8f0', '#1a6a9a', y - 0.3, y + 0.03), bv=0.02, gl=0.9, sh=0.35, ol=0.45)   # the round tank
        S(cv, ring(x, y - 0.28, r, r * 0.3, mw(0.014, 0.005)), '#c8ccd2', bv=0.004, gl=0.6, sh=0)
        cv.over('#bfeaff', ell(x, y - 0.28, r * 0.92, r * 0.25) * 0.6)
        for k in range(3):
            fish(cv, x - r * 0.45 + r * 0.45 * k, y - 0.18 + 0.05 * (k % 2), r * 0.6, col='#c8d4dc', belly='#f4f8fa', d=1 if k % 2 else -1, kind='herring')
        S(cv, ring(x, y, r, r * 0.3, mw(0.014, 0.005)) * band(y, 9), '#9aa0a8', bv=0.004, gl=0.5, sh=0)


@building('transhuman', 'habitat')
def hz_algae_shrimp_loop(cv):
    cv.fill(vgrad('#14202a', '#060a10', 0.0, 1.0))
    cv.add('#7aff8a', blur(ell(0.5, 0.92, 0.5, 0.18), 0.08) * 0.35)                          # lit from below
    cx = 0.5
    for i, y in enumerate(np.linspace(0.20, 0.80, 7)):                                        # the coiled glass tubes, back halves first
        back = arc(cx, y, 0.36, 0.07, 180, 360, mw(0.05, 0.02))
        S(cv, back, vgrad('#3a9a3a', '#1a5a1a', y - 0.07, y), bv=0.01, gl=0.5, sh=0.1, ol=0.4)
    S(cv, union(rect(cx - 0.14, 0.34, cx + 0.14, 0.72), ell(cx, 0.72, 0.14, 0.04)), vgrad('#f0d8e0', '#c87a9a', 0.34, 0.76), bv=0.02, gl=0.9, sh=0.3, ol=0.4)   # the shrimp tank
    for (x, y, d) in ((cx - 0.06, 0.46, 1), (cx + 0.05, 0.56, -1), (cx - 0.03, 0.64, 1)):
        S(cv, arc(x, y, 0.04, 0.03, 200 if d > 0 else -20, 380 if d > 0 else 160, mw(0.022, 0.009)), '#ff7a9a', bv=0.006, gl=0.6, sh=0.2)
    for i, y in enumerate(np.linspace(0.20, 0.80, 7)):
        front = arc(cx, y, 0.36, 0.07, 0, 180, mw(0.05, 0.02))
        S(cv, front, vgrad('#9aff7a', '#3aaa3a', y, y + 0.07), bv=0.012, gl=0.8, sh=0.25, ol=0.4)
    cv.glow(ell(cx, 0.90, 0.3, 0.05), '#aaffaa', 0.05, 0.4)


# ===================================================================================== units
@unit('sea', 'ancient', tod='day', horizon=0.52, water='#2a7ab8')
def hz_gaditan_hippos(cv):
    galley_boat(cv, 0.46, 0.70, 0.74)
    for x, c in ((0.36, '#e8dcc0'), (0.60, '#b8603a')):                                      # two fishermen hauling the net
        figure(cv, x, 0.66, 0.26, d=-1, pose='haul', coat=c, legs=SKINS[3], skin=SKINS[3])
    netm = poly([(0.66, 0.68), (0.94, 0.70), (0.90, 0.92), (0.70, 0.90)])
    cv.over('#2a6a9a', netm * 0.3)
    for (x, y) in ((0.76, 0.80), (0.84, 0.84), (0.80, 0.88), (0.86, 0.76)):
        fish(cv, x, y, 0.09, col='#9aaabb', belly='#f2f6f8', d=1 if x > 0.8 else -1, kind='herring')
    net_mesh(cv, netm, '#e8dcb0', 0.03, 0.9)
    thin(cv, lines([((0.48, 0.58), (0.68, 0.68)), ((0.70, 0.56), (0.92, 0.70))], mw(0.008, 0.003)), '#e8dcb0', sh=0.1)


@unit('sea', 'industrial', tod='storm', horizon=0.50, water='#3a5a5a', clouds=0.6)
def hz_steam_trawler(cv):
    waves(cv, 0.55, 0.95, '#d8e4e4', n=12, a=0.6)
    cx, wl, L = 0.46, 0.74, 0.80
    hull = poly([(cx - L * 0.48, wl - 0.10), (cx + L * 0.50, wl - 0.13), (cx + L * 0.42, wl + 0.05), (cx - L * 0.42, wl + 0.05)])
    S(cv, hull, vgrad('#2a2a2e', '#121214', wl - 0.13, wl + 0.05), bv=0.01, gl=0.4, sh=0.3)
    D(cv, rect(cx - L * 0.5, wl, cx + L * 0.5, wl + 0.05) * hull, '#8a3a24')                 # rust-red bottom
    S(cv, rect(cx - 0.10, wl - 0.22, cx + 0.06, wl - 0.10), '#e8e0d0', bv=0.006, gl=0.3, sh=0.3)   # wheelhouse
    D(cv, rect(cx - 0.08, wl - 0.20, cx + 0.04, wl - 0.16), '#2a3a4a')
    S(cv, poly([(cx - 0.20, wl - 0.11), (cx - 0.13, wl - 0.11), (cx - 0.14, wl - 0.40), (cx - 0.19, wl - 0.40)]), '#2a2a2e', bv=0.006, gl=0.4, sh=0.3)   # the tall funnel
    D(cv, rect(cx - 0.195, wl - 0.36, cx - 0.135, wl - 0.33), '#c8a030')
    K.puff(cv, cx - 0.24, wl - 0.46, 0.07, 6, col='#5a5a5a', drift=(-0.06, -0.02), a=0.8)
    thin(cv, lines([((cx + 0.22, wl - 0.12), (cx + 0.22, wl - 0.52)), ((cx - 0.34, wl - 0.10), (cx - 0.34, wl - 0.40))], mw(0.012, 0.005)), '#4a3a2a')
    thin(cv, line([(cx + 0.30, wl - 0.13), (cx + 0.34, wl - 0.24), (cx + 0.38, wl - 0.20)], mw(0.016, 0.006)), '#8a3a24')   # the gallows
    netm = poly([(cx + 0.32, wl - 0.22), (cx + 0.46, wl - 0.10), (cx + 0.40, wl + 0.08), (cx + 0.28, wl - 0.04)])   # the net over the side
    cv.over('#4a5a50', netm * 0.6)
    for (x, y) in ((cx + 0.35, wl - 0.08), (cx + 0.40, wl - 0.02), (cx + 0.34, wl + 0.02)):
        fish(cv, x, y, 0.07, col='#a8b8c0', belly='#f2f6f8', kind='herring')
    net_mesh(cv, netm, '#c8b88a', 0.02, 0.9)
    cv.add('#ffffff', blur(poly([(cx + L * 0.4, wl - 0.06), (cx + L * 0.6, wl - 0.02), (cx + L * 0.5, wl + 0.04)]), 0.02) * 0.6)


if __name__ == '__main__':
    run(__name__, ICONS, 'r11_rn')
