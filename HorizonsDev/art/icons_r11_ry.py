"""Round 11 "Grandeur" - thread RY "the Street": buildings, World Wonders, capstone and unit (staging/RY/art_RY.tsv,
technology icons excluded).  Painter r11-art-b4, 2026-11-28.

    python icons_r11_ry.py [ids] [--procs 4]                              -> art/out/r11_ry/icon, big, sheets, lint
    $env:PAINT_MODE='splash'; python icons_r11_ry.py; Remove-Item Env:PAINT_MODE   -> the wonder / capstone splashes
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_threads_a import hat_m, HATC, cam, face   # tested round-8 pieces
from icons_r8_units_a import fig as _fig
import kit_people as KP

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)


# ===================================================================================== own helpers (thread RY)
def ends():
    return (-0.05, 1.05) if ICON else (XMIN - 0.05, XMAX + 0.05)


MORE_POSES = {
    'point': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                  a1=[(0.16, 0.76), (0.32, 0.84)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
    'sit': dict(h=(0.02, 0.76), n=(0.0, 0.64), p=(-0.02, 0.32), l1=[(0.20, 0.32), (0.20, 0.0)], l2=[(0.17, 0.31), (0.15, 0.0)],
                a1=[(0.08, 0.46), (0.22, 0.46)], a2=[(0.06, 0.46), (0.18, 0.47)]),
    'lean': dict(h=(0.05, 0.90), n=(0.03, 0.78), p=(0.0, 0.46), l1=[(0.05, 0.24), (0.08, 0.0)], l2=[(-0.04, 0.24), (-0.08, 0.0)],
                 a1=[(0.12, 0.64), (0.20, 0.70)], a2=[(0.10, 0.60), (0.20, 0.62)]),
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


def folk(cv, xs, base, s, coats, hats=('hair',), d=1, legs='#3a3430', poses=('stand', 'walk'), robes=False):
    for i, x in enumerate(xs):
        figure(cv, x, base + 0.012 * (i % 2), s * (0.92 + 0.08 * (i % 3)), d=d if i % 3 else -d, pose=poses[i % len(poses)],
               coat=coats[i % len(coats)], legs=legs, hat=hats[i % len(hats)], skin=SKINS[(i * 3 + 1) % 5],
               robe=(coats[(i + 1) % len(coats)] if robes and i % 2 else None))


def arcaded_house(cv, x0, x1, base, arc_h, up_h, wall, roofc=TILE, n=2, pointed=False, wins=2, rh=0.05, hole='#3a2618'):
    """A bastide house: a ground storey of open arches (the 'cornieres'), a stone storey above, a low tiled roof."""
    top = base - arc_h - up_h
    S(cv, rect(x0, top, x1, base), vgrad(lighten(wall, 0.1), darken(wall, 0.15), top, base), bv=0.006, gl=0.15, sh=0.35)
    g = (x1 - x0) / n
    holes = Z()
    for i in range(n):
        cx = x0 + g * (i + 0.5)
        w = g * 0.70
        spring = base - arc_h + w * 0.5
        if pointed:
            holes = union(holes, rect(cx - w / 2, spring, cx + w / 2, base), inter(ell(cx - w * 0.2, spring, w * 0.7), ell(cx + w * 0.2, spring, w * 0.7)) * band(-9, spring + 0.002))
        else:
            holes = union(holes, rect(cx - w / 2, spring, cx + w / 2, base), ell(cx, spring, w / 2) * band(-9, spring + 0.002))
    D(cv, holes, hole, depth=-1)
    cv.mul(holes * blur(band(base - arc_h, base - arc_h + 0.04), 0.01), 0.5)
    if wins:
        ww = (x1 - x0) / (wins * 2.6)
        for i in range(wins):
            cx = x0 + (x1 - x0) * (i + 0.5) / wins
            D(cv, rect(cx - ww / 2, top + up_h * 0.3, cx + ww / 2, top + up_h * 0.78), '#4a3424', depth=-1)
    S(cv, poly([(x0 - 0.015, top + 0.006), (x0 + (x1 - x0) * 0.15, top - rh), (x1 - (x1 - x0) * 0.15, top - rh), (x1 + 0.015, top + 0.006)]),
      vgrad(lighten(roofc, 0.12), darken(roofc, 0.25), top - rh, top), bv=0.008, gl=0.2, sh=0.3)
    cv.over(darken(roofc, 0.35), lines([((x, top - rh + 0.004), (x, top)) for x in np.arange(x0, x1, 0.016)], mw(0.004, 0.0016)) *
            poly([(x0, top), (x0 + (x1 - x0) * 0.15, top - rh), (x1 - (x1 - x0) * 0.15, top - rh), (x1, top)]) * 0.35)
    return top


def halle(cv, cx, eave, w, rh, post_base, roofc='#8a5a3e', wood='#6a4a2c', posts=5, measures=True):
    """A bastide market hall: a huge steep hipped roof of old tiles on rows of heavy oak posts, open on all sides."""
    x0, x1 = cx - w / 2, cx + w / 2
    D(cv, rect(x0 + 0.01, eave, x1 - 0.01, post_base), '#3a2616', depth=-1)        # the dark inside of the hall
    for i in range(posts):
        x = x0 + 0.02 + (w - 0.04) * i / (posts - 1)
        S(cv, rect(x - 0.012, eave, x + 0.012, post_base), vgrad(lighten(wood, 0.15), darken(wood, 0.2), eave, post_base), bv=0.006, gl=0.2, sh=0.3)
        S(cv, poly([(x - 0.03, eave + 0.004), (x + 0.03, eave + 0.004), (x + 0.012, eave + 0.03), (x - 0.012, eave + 0.03)]), wood, bv=0.004, sh=0.1)   # braces
    if measures:
        S(cv, rect(cx - w * 0.28, post_base - 0.05, cx + w * 0.28, post_base), '#c8b088', bv=0.006, sh=0.3)
        for k in (-1, 0, 1):
            D(cv, ell(cx + k * w * 0.17, post_base - 0.05, w * 0.06, 0.014), '#4a3a2a', depth=-1)
    m = poly([(x0 - 0.035, eave + 0.01), (cx - w * 0.18, eave - rh), (cx + w * 0.18, eave - rh), (x1 + 0.035, eave + 0.01)])
    S(cv, m, vgrad(lighten(roofc, 0.12), darken(roofc, 0.28), eave - rh, eave), bv=0.012, gl=0.15, sh=0.4)
    cv.over(darken(roofc, 0.35), lines([((x0 - 0.03, y), (x1 + 0.03, y)) for y in np.arange(eave - rh + 0.02, eave, 0.022)], mw(0.005, 0.002)) * m * 0.45)
    D(cv, line([(cx - w * 0.18, eave - rh), (cx + w * 0.18, eave - rh)], mw(0.012, 0.005)), darken(roofc, 0.3))


def plane_tree(cv, x, base, h, leaf='#5a9a3a'):
    """A young plane tree: pale mottled trunk, rounded crown."""
    S(cv, rect(x - h * 0.03, base - h * 0.55, x + h * 0.03, base), '#c8bca0', bv=0.004, gl=0.2, sh=0.25)
    m = union(ell(x, base - h * 0.72, h * 0.26, h * 0.24), ell(x - h * 0.14, base - h * 0.62, h * 0.16, h * 0.13), ell(x + h * 0.15, base - h * 0.63, h * 0.16, h * 0.13))
    S(cv, m, vgrad(lighten(leaf, 0.2), darken(leaf, 0.25), base - h, base - h * 0.5), bv=h * 0.06, gl=0.15, sh=0.3)


def gas_lamp(cv, x, base, h, lit=False):
    S(cv, union(rect(x - 0.008, base - h, x + 0.008, base), rect(x - 0.02, base - 0.04, x + 0.02, base)), '#1e2024', bv=0.004, gl=0.5, sh=0.3)
    S(cv, line([(x - 0.04, base - h * 0.86), (x + 0.04, base - h * 0.86)], mw(0.01, 0.004)), '#1e2024', bv=0.003, sh=0.2)
    S(cv, poly([(x - 0.035, base - h - 0.07), (x + 0.035, base - h - 0.07), (x + 0.025, base - h), (x - 0.025, base - h)]), '#fff0b8' if lit else '#e8eef0', bv=0.006, gl=0.7, sh=0.2)
    S(cv, poly([(x - 0.045, base - h - 0.07), (x, base - h - 0.11), (x + 0.045, base - h - 0.07)]), '#1e2024', bv=0.004, gl=0.4, sh=0.2)
    if lit:
        cv.glow(ell(x, base - h - 0.035, 0.02), '#ffd070', 0.05, 0.8)


def iso_box(cv, x, y, w, d, h, col, top=None):
    """A small block of an architect's model seen from above at an angle: front face w x h, top face receding d."""
    S(cv, poly([(x, y - h), (x + w, y - h), (x + w + d * 0.6, y - h - d * 0.5), (x + d * 0.6, y - h - d * 0.5)]), top or lighten(col, 0.1), bv=0.003, gl=0.3, sh=0.25, ol=0.4)
    S(cv, rect(x, y - h, x + w, y), darken(col, 0.06), bv=0.003, gl=0.2, sh=0.25, ol=0.4)
    S(cv, poly([(x + w, y), (x + w, y - h), (x + w + d * 0.6, y - h - d * 0.5), (x + w + d * 0.6, y - d * 0.5)]), darken(col, 0.22), bv=0.003, gl=0.1, sh=0, ol=0.4)


def favela(cv, pts, rng, cols=('#c8643a', '#b85a34', '#d8784a', '#a85030', '#e0d0b8', '#9ab0c0'), s=0.07):
    """A packed hillside of small flat-roofed brick and rendered houses, back to front along the given ground points."""
    for (x, y) in pts:
        w = s * (0.8 + 0.6 * rng.random())
        h = s * (0.6 + 0.8 * rng.random())
        c = cols[int(rng.integers(len(cols)))]
        S(cv, rect(x - w / 2, y - h, x + w / 2, y + s * 0.4), vgrad(lighten(c, 0.08), darken(c, 0.2), y - h, y + s * 0.4), bv=0.004, gl=0.1, sh=0.3, ol=0.45)
        D(cv, rect(x - w / 2 - 0.003, y - h - 0.006, x + w / 2 + 0.003, y - h + 0.003), darken(c, 0.25))
        if w > s * 0.9:
            D(cv, rect(x - w * 0.2, y - h * 0.6, x - w * 0.02, y - h * 0.3), '#2a2a34', depth=-1)
            D(cv, rect(x + w * 0.08, y - h * 0.6, x + w * 0.26, y - h * 0.3), '#2a2a34', depth=-1)


def cabin(cv, cx, cy, s, col='#c8282a', cable_y=None):
    """A cable-car cabin: hanger arm from the cable, a rounded red box with a band of windows."""
    if cable_y is not None:
        thin(cv, line([(cx, cable_y), (cx, cy - s * 0.42)], mw(0.012, 0.005)), '#3a3a40')
        S(cv, rrect(cx - s * 0.08, cable_y - s * 0.03, cx + s * 0.08, cable_y + s * 0.03, s * 0.02), '#4a4e56', bv=0.004, gl=0.5, sh=0.2)
    S(cv, rrect(cx - s * 0.30, cy - s * 0.42, cx + s * 0.30, cy + s * 0.40, s * 0.12), vgrad(lighten(col, 0.15), darken(col, 0.25), cy - s * 0.4, cy + s * 0.4), bv=s * 0.08, gl=0.6, sh=0.4)
    D(cv, rrect(cx - s * 0.25, cy - s * 0.26, cx + s * 0.25, cy + s * 0.04, s * 0.04), '#cfe4f0', gl=0.8)
    cv.over('#7a9ab0', rect(cx - s * 0.25, cy - s * 0.1, cx + s * 0.25, cy + s * 0.04) * 0.4)
    D(cv, rect(cx - 0.004, cy - s * 0.26, cx + 0.004, cy + s * 0.04), darken(col, 0.2))
    D(cv, rect(cx - s * 0.30, cy + s * 0.18, cx + s * 0.30, cy + s * 0.22), '#f2f0ea')


# ===================================================================================== Medieval: Planned Towns
@building('medieval', 'town', tod='dusk')
def hz_bastide_square(cv):
    lime = '#e6d6b0'
    # a corner of a bastide square at evening: one big house on three round arches, close up, the market roof beyond
    halle(cv, 0.86, 0.60, 0.40, 0.13, 0.80, roofc='#a0603e', posts=3, measures=False)
    arcaded_house(cv, -0.06, 0.66, 0.88, 0.36, 0.30, lime, roofc='#b8573a', n=3, wins=3, rh=0.06, hole='#2a1a10')
    cv.over(vgrad('#c8b08a', '#a89070', 0.88, 1.0), band(0.885, 1.02))                      # the paved square
    cv.add('#ffb070', blur(rect(0.66, 0.0, 1.1, 0.9), 0.05) * 0.10)
    for x in (0.09, 0.33):                                                               # baskets of walnuts under the arches
        S(cv, ell(x, 0.80, 0.06, 0.022) * band(-9, 0.80), '#6a4a2a', bv=0.006, sh=0.2)
        S(cv, poly([(x - 0.06, 0.80), (x + 0.06, 0.80), (x + 0.05, 0.88), (x - 0.05, 0.88)]), '#b89050', bv=0.006, sh=0.35)
    S(cv, rect(0.48, 0.80, 0.58, 0.88), '#d8d0c0', bv=0.004, sh=0.3)                       # bolts of cloth
    S(cv, rect(0.49, 0.75, 0.57, 0.80), '#a8283a', bv=0.004, sh=0.3)


def _monpazier_splash(cv):
    # merchants under the arcades, a peasant leading a mule, the official at the stone measures
    for x in (-0.20, -0.10, 1.12, 1.20):
        S(cv, rect(x - 0.03, 0.80, x + 0.03, 0.84), '#d8d0c0', bv=0.004, sh=0.2)                     # bolts of cloth
        S(cv, rect(x - 0.025, 0.76, x + 0.025, 0.80), ('#a8283a', '#2a4a8a', '#3a7a3a', '#c89a3a')[int((x + 1) * 7) % 4], bv=0.004, sh=0.2)
    horse(cv, 0.78, 0.97, 0.15, d=-1, col='#6a5a4a', legs='walk', head='high', tail='hang')
    figure(cv, 0.66, 0.97, 0.20, d=-1, pose='walk', coat='#8a7a5a', legs='#5a4a3a', hat='coif')
    figure(cv, 0.42, 0.90, 0.17, d=1, pose='point', coat='#3a3a6a', robe='#3a3a6a', hat='bonnet', hatc='#2a2a40')
    folk(cv, [0.14, 0.24, 0.90], 0.97, 0.18, ['#7a3a2a', '#4a6a3a', '#8a6a3a'], hats=('coif', 'hair', 'bonnet'))


@wonder('medieval', 'town', flank='town', tod='day', people='crowd', splash=_monpazier_splash)
def hz_monpazier(cv):
    honey = '#e0be7e'
    # the church of Saint-Dominique behind the square: a broad gable front and a square tower
    S(cv, rect(0.24, 0.16, 0.36, 0.50), darken(honey, 0.08), bv=0.008, sh=0.3)
    S(cv, poly([(0.235, 0.17), (0.30, 0.11), (0.365, 0.17)]), '#9a5a3a', bv=0.006, sh=0.2)
    D(cv, union(rect(0.28, 0.22, 0.32, 0.30), ell(0.30, 0.22, 0.02)), '#3a2a1c', depth=-1)
    # the back row of arcaded houses, pointed and round arches
    a0, a1 = ends()
    xs = list(np.arange(a0 + 0.02, a1, 0.16)) if not ICON else [0.0, 0.18, 0.40, 0.62, 0.82]
    for i, x in enumerate(xs):
        arcaded_house(cv, x, x + (0.17 if ICON else 0.16), 0.60, 0.12, 0.10 + 0.03 * (i % 3), lighten(honey, 0.05 * (i % 2)), roofc=('#b0603a', '#9a5236')[i % 2],
                      n=1 if ICON else 2, pointed=bool(i % 2), wins=1, rh=0.035)
    cv.over(vgrad('#d0b488', '#a89070', 0.60, 1.0), band(0.605, 1.02))
    # the great market hall in the middle of the square: steep old-tiled roof on oak posts, the stone grain measures
    halle(cv, 0.50, 0.64, 0.52, 0.22, 0.88, roofc='#8a5236', posts=5, measures=True)
    # the corner houses on arches framing the square
    if ICON:
        arcaded_house(cv, -0.04, 0.17, 0.97, 0.30, 0.28, honey, n=1, wins=1, rh=0.03)
        arcaded_house(cv, 0.83, 1.04, 0.97, 0.30, 0.28, darken(honey, 0.05), n=1, wins=1, rh=0.03, pointed=True)
    else:
        for x0 in (XMIN - 0.04, 1.02):
            arcaded_house(cv, x0, x0 + 0.24, 0.97, 0.30, 0.28, honey, n=2, wins=2, rh=0.03)


# ===================================================================================== Industrial: Boulevard Planning
@building('industrial', 'city', tod='day')
def hz_grand_boulevard(cv):
    vx, vy = 0.5, 0.52
    cream, slate = '#e8dcc0', '#5a6270'
    for k in (-1, 1):                                                  # the two rows of stone apartment fronts
        xo = 0.5 + k * 0.56
        fr = poly([(xo, 0.10), (vx + k * 0.06, vy - 0.07), (vx + k * 0.06, vy + 0.03), (xo, 0.80)])
        S(cv, fr, vgrad(lighten(cream, 0.06), darken(cream, 0.12), 0.1, 0.8), bv=0.006, gl=0.1, sh=0.2)
        roof = poly([(xo, 0.02), (vx + k * 0.06, vy - 0.10), (vx + k * 0.06, vy - 0.07), (xo, 0.10)])
        S(cv, roof, slate, bv=0.006, gl=0.3, sh=0.1)
        for t in (0.25, 0.45, 0.65):                                     # iron balcony lines converging
            y0 = 0.10 + 0.70 * t
            cv.over('#1a1c20', line([(xo, y0), (vx + k * 0.06, vy - 0.07 + 0.10 * t)], mw(0.012, 0.005)) * fr * 0.85)
        for u in np.linspace(0.08, 0.85, 7):                             # window columns
            x = xo + (vx + k * 0.06 - xo) * u
            yt, yb = 0.10 + (vy - 0.07 - 0.10) * u, 0.80 + (vy + 0.03 - 0.80) * u
            cv.over('#4a4e5a', line([(x, yt + (yb - yt) * 0.06), (x, yt + (yb - yt) * 0.70)], mw(0.016, 0.006) * (1 - u * 0.7)) * fr * 0.6)
    S(cv, poly([(0.12, 1.02), (0.88, 1.02), (vx + 0.05, vy + 0.03), (vx - 0.05, vy + 0.03)]), vgrad('#8a8680', '#5a5854', vy, 1.0), bv=0.004, sh=0)   # the avenue
    cv.over('#c8c4b8', poly([(0.495, 1.02), (0.505, 1.02), (0.5005, vy + 0.03), (0.4995, vy + 0.03)]) * 0.7)
    for k in (-1, 1):                                                  # pavement and the rows of young plane trees
        S(cv, poly([(0.5 + k * 0.38, 1.02), (0.5 + k * 0.62, 1.02), (vx + k * 0.06, vy + 0.03), (vx + k * 0.05, vy + 0.03)]), '#bdb4a2', bv=0.002, sh=0, ol=0.2)
        for t in (0.9, 0.62, 0.42, 0.28, 0.18):
            x = vx + k * (0.04 + 0.42 * t)
            plane_tree(cv, x, vy + 0.03 + 0.42 * t, 0.10 + 0.42 * t)
    gas_lamp(cv, 0.86, 0.97, 0.42)


def _ring_splash(cv):
    # a horse tram and an open carriage on the Ring, strollers on the broad pavements
    S(cv, rrect(0.20, 0.80, 0.42, 0.88, 0.012), '#c8342a', bv=0.006, gl=0.4, sh=0.3)
    D(cv, rect(0.22, 0.815, 0.40, 0.845), '#f0e4b8')
    S(cv, rect(0.19, 0.795, 0.43, 0.805), '#f2ece0', bv=0.003, sh=0.2)
    for x in (0.25, 0.37):
        wheel(cv, x, 0.895, 0.016, col='#2a2a2a', spokes=0)
    horse(cv, 0.52, 0.92, 0.10, d=1, col='#5a3a24', legs='walk')
    horse(cv, 0.84, 0.94, 0.09, d=-1, col='#2a2420', legs='trot')
    folk(cv, [-0.18, -0.08, 0.02, 1.02, 1.12], 0.99, 0.14, ['#2a2a3a', '#8a3a5a', '#3a4a6a', '#e8dcc8', '#5a3a4a'], hats=('top', 'bonnet', 'bowler', 'long'))


@wonder('industrial', 'city', flank='trees', tod='dusk', people='none', splash=_ring_splash)
def hz_ringstrasse(cv):
    stone, gold = '#e2dccc', '#e8b830'
    # the Parliament: a Greek temple front on a high base, the gilded Athena in front
    S(cv, rect(0.56, 0.52, 1.04, 0.74), darken(stone, 0.05), bv=0.006, sh=0.3)
    for x in np.linspace(0.62, 0.98, 6):
        S(cv, rect(x - 0.016, 0.38, x + 0.016, 0.52), vgrad(lighten(stone, 0.1), darken(stone, 0.15), 0.38, 0.52), bv=0.008, gl=0.3, sh=0.25)
    S(cv, rect(0.58, 0.35, 1.02, 0.39), stone, bv=0.006, sh=0.25)
    S(cv, poly([(0.58, 0.35), (0.80, 0.27), (1.02, 0.35)]), stone, bv=0.008, sh=0.25)
    for x in (0.60, 1.00):
        S(cv, poly([(x - 0.012, 0.35), (x, 0.31), (x + 0.012, 0.35)]), gold, bv=0.003, gl=0.7, sh=0.1)
    # the City Hall: neo-Gothic block with a tall central tower and spire, the iron Rathausmann on top
    S(cv, rect(0.04, 0.40, 0.56, 0.74), stone, bv=0.006, sh=0.3)
    D(cv, union(*[union(rect(x - 0.012, 0.46, x + 0.012, 0.56), ell(x, 0.46, 0.012)) for x in np.arange(0.08, 0.54, 0.05)] +
                [union(rect(x - 0.012, 0.60, x + 0.012, 0.70), ell(x, 0.60, 0.012)) for x in np.arange(0.08, 0.54, 0.05)]), '#4a4a5a', depth=-1)
    for x in (0.06, 0.18, 0.42, 0.54):
        S(cv, poly([(x - 0.014, 0.40), (x, 0.33), (x + 0.014, 0.40)]), stone, bv=0.004, sh=0.15)
    S(cv, rect(0.24, 0.14, 0.36, 0.42), lighten(stone, 0.04), bv=0.008, gl=0.2, sh=0.35)
    D(cv, union(rect(0.285, 0.18, 0.315, 0.34), ell(0.30, 0.18, 0.015)), '#4a4a5a', depth=-1)
    for x in (0.235, 0.365):
        S(cv, poly([(x - 0.016, 0.15), (x, 0.08), (x + 0.016, 0.15)]), stone, bv=0.004, sh=0.15)
    S(cv, poly([(0.255, 0.15), (0.30, 0.02), (0.345, 0.15)]), '#8a9aa0', bv=0.006, gl=0.3, sh=0.2)
    S(cv, union(ell(0.30, 0.015, 0.008, 0.014), rect(0.297, 0.025, 0.303, 0.04)), gold, bv=0.003, gl=0.8, sh=0.1)
    # the Ring itself: a broad curving avenue with its double row of trees
    a0, a1 = ends()
    road = poly(bez((a0, 0.80), (0.5, 0.70), (a1, 0.86), 20) + bez((a1, 1.02), (0.5, 0.90), (a0, 1.02), 20))
    S(cv, road, vgrad('#9a948a', '#6a665e', 0.74, 1.0), bv=0.004, sh=0.0, ol=0.3)
    xs = np.arange(a0, a1, 0.12) if not ICON else (0.04, 0.16, 0.50, 0.62)
    for x in xs:
        t = (x - a0) / (a1 - a0)
        y = (1 - t) ** 2 * 0.80 + 2 * t * (1 - t) * 0.70 + t ** 2 * 0.86
        if ICON and 0.3 < x < 0.45:
            continue
        plane_tree(cv, x, y + 0.005, 0.22, leaf='#6aaa48')
    S(cv, rect(0.73, 0.68, 0.83, 0.78), '#bdb4a2', bv=0.004, sh=0.3)                # Pallas Athena on her fountain
    P = figure(cv, 0.78, 0.68, 0.17, d=-1, pose='stand', coat=gold, robe=gold, skin=gold, hat='hair', hatc=gold)
    thin(cv, line([(0.75, 0.70), (0.745, 0.49)], mw(0.01, 0.004)), gold, sh=0.1)


# ===================================================================================== Industrial: Garden Cities
@building('industrial', 'meadow', tod='day')
def hz_cottage_estate(cv):
    white, tile = '#f4f0e6', '#b8452e'
    for x in (0.30, 0.70):
        b = house(cv, x, 0.70, 0.34, 0.20, wall=white, roof='gable', roofc=tile, rh=0.24, windows='rows', storeys=1, eaves=0.03)
        chimney(cv, x + 0.10, b['top'] - 0.10, 0.12, 0.035, col='#a84a34', smoke=False)
        D(cv, poly([(x - 0.05, b['top'] - 0.02), (x, b['top'] - 0.10), (x + 0.05, b['top'] - 0.02)]), lighten(white, 0.02))     # gable window
        D(cv, rect(x - 0.02, b['top'] - 0.06, x + 0.02, b['top'] - 0.025), '#2a2a36', depth=-1)
    cv.over(vgrad('#d8c8a0', '#b8a880', 0.70, 1.0), poly([(0.27, 0.70), (0.33, 0.70), (0.40, 1.02), (0.20, 1.02)]))   # garden paths
    cv.over(vgrad('#d8c8a0', '#b8a880', 0.70, 1.0), poly([(0.67, 0.70), (0.73, 0.70), (0.80, 1.02), (0.60, 1.02)]))
    for (x0, x1) in ((-0.02, 0.24), (0.38, 0.62), (0.80, 1.02)):          # the clipped hedges
        S(cv, rrect(x0, 0.80, x1, 0.88, 0.02), vgrad('#4a8a38', '#2a5a24', 0.80, 0.88), bv=0.02, gl=0.15, sh=0.35)
        cv.over('#7ab858', ells([(x, 0.815, 0.012, 0.008) for x in np.arange(x0 + 0.02, x1, 0.04)]) * 0.5)
    for x in (0.12, 0.88):
        S(cv, ells([(x - 0.03, 0.76, 0.018, 0.018), (x, 0.75, 0.02, 0.02), (x + 0.03, 0.765, 0.016, 0.016)]), '#e86a8a', bv=0.006, gl=0.3, sh=0.2)   # roses


@wonder('industrial', 'hall', national=True, people='none')
def hz_capstone_street(cv):
    if ICON:
        cv.fill(rgrad(0.45, 0.40, 0.75, '#2e6a44', '#0e2a1a'))
        wreath(cv, 0.5, 0.44, 0.33, leaf='#d8b040', n=8, gap=70, sh=0.35)
        # the town plan: a round square, ring streets, radial avenues - the garden-city diagram
        S(cv, ell(0.5, 0.40, 0.22), rgrad(0.45, 0.35, 0.3, '#fff6d8', '#d8c890'), bv=0.02, gl=0.4, sh=0.4)
        cv.over('#2e6a44', ring(0.5, 0.40, 0.22, 0.22, 0.03) * 0.9)
        S(cv, ring(0.5, 0.40, 0.145, 0.145, mw(0.018, 0.007)), GOLD, bv=0.004, gl=0.6, sh=0)
        S(cv, union(*[line([(0.5 + 0.05 * math.cos(a), 0.40 + 0.05 * math.sin(a)), (0.5 + 0.20 * math.cos(a), 0.40 + 0.20 * math.sin(a))], mw(0.016, 0.006))
                      for a in np.linspace(0, 2 * math.pi, 7)[:-1] + 0.26]), GOLD, bv=0.003, gl=0.6, sh=0)
        S(cv, ell(0.5, 0.40, 0.05), '#4a8a4a', bv=0.01, gl=0.4, sh=0)
        # the dividers below
        hx, hy = 0.5, 0.62
        for k in (-1, 1):
            S(cv, taper([(hx, hy), (hx + k * 0.12, 0.88)], 0.03, 0.008), hgrad('#fff0b0', '#a8801a', 0.38, 0.62), bv=0.006, gl=0.8, sh=0.4)
        S(cv, ell(hx, hy, 0.03), GOLD, bv=0.008, gl=0.8, sh=0.3)
        return
    # splash: the Institute's meeting, London about 1914 - a long table of coloured town plans, a speaker at the map
    cv.fill(vgrad('#6a4a2c', '#3a2616', 0.0, 0.70))
    for x in np.arange(XMIN, XMAX, 0.16):                                    # oak panelling
        S(cv, rect(x + 0.01, 0.42, x + 0.15, 0.66), '#5a3c22', bv=0.006, gl=0.15, sh=0.1, ol=0.3)
    for x0 in (XMIN + 0.02, 1.0):                                             # bookcases
        S(cv, rect(x0, 0.06, x0 + 0.22, 0.66), '#3a2414', bv=0.006, sh=0.2)
        for r in range(5):
            for i in range(9):
                D(cv, rect(x0 + 0.01 + i * 0.023, 0.08 + r * 0.115, x0 + 0.03 + i * 0.023, 0.17 + r * 0.115),
                  ('#8a2a2a', '#2a4a6a', '#6a5a2a', '#3a5a3a')[(i + r) % 4])
    cv.over(vgrad('#7a5a3a', '#4a3020', 0.66, 1.0), band(0.66, 1.02))
    S(cv, rect(0.20, 0.08, 0.80, 0.48), '#3a2414', bv=0.008, sh=0.4)          # the large map of a garden city
    S(cv, rect(0.22, 0.10, 0.78, 0.46), '#ecdcb0', bv=0.004, sh=0)
    S(cv, ell(0.50, 0.28, 0.24, 0.16), '#6aa050', bv=0.01, gl=0.2, sh=0)      # the green belt
    S(cv, ell(0.50, 0.28, 0.16, 0.11), '#e8d8b0', bv=0.006, sh=0)
    cv.over('#8a5a3a', union(ring(0.5, 0.28, 0.10, 0.07, 0.006), *[line([(0.5, 0.28), (0.5 + 0.16 * math.cos(a), 0.28 + 0.11 * math.sin(a))], 0.005) for a in np.linspace(0, 6.28, 7)[:-1]]) * 0.8)
    S(cv, ell(0.5, 0.28, 0.025, 0.018), '#c8a040', bv=0.004, sh=0)
    S(cv, rect(XMIN + 0.2, 0.74, XMAX - 0.2, 0.80), '#5a3a20', bv=0.008, gl=0.3, sh=0.4)    # the long table with plans
    for i, x in enumerate(np.arange(XMIN + 0.26, XMAX - 0.3, 0.13)):
        S(cv, poly([(x, 0.745), (x + 0.10, 0.74), (x + 0.11, 0.77), (x - 0.01, 0.775)]), ('#e8dcb8', '#c8dca8', '#e0c8a0', '#d0e0e8')[i % 4], bv=0.003, sh=0.1, ol=0.3)
    crowd(cv, XMIN + 0.3, 0.28, 0.86, 0.11, ['#1e1e24', '#2a2a30', '#3a3434', '#4a2a3a'], hats=('hair', 'hair', 'bun'))
    crowd(cv, 0.74, XMAX - 0.3, 0.86, 0.11, ['#1e1e24', '#2a2a30', '#5a4a6a'], hats=('hair', 'bun', 'hair'))
    P = figure(cv, 0.84, 0.96, 0.40, d=-1, pose='point', coat='#1e1e24', legs='#1a1a1e', hat='hair')
    hx, hy = P['a1'][1]
    for k in (-1, 1):
        thin(cv, line([(hx, hy), (hx - 0.03 + k * 0.012, hy - 0.06)], 0.005), GOLD, sh=0.1)


def crowd(cv, x0, x1, y, s, coats, hats=('hair',), n=None):
    n = n or max(2, int((x1 - x0) / (s * 0.8)))
    return busts(cv, list(np.linspace(x0, x1, n)), y, s, coats, hats=hats)


# ===================================================================================== Atomic: New Towns
@building('atomic', 'interior')
def hz_development_corporation(cv):
    S(cv, poly([(0.02, 0.62), (0.98, 0.62), (1.04, 0.96), (-0.04, 0.96)]), '#8a6a48', bv=0.008, sh=0.3)       # the table
    S(cv, poly([(0.10, 0.50), (0.80, 0.50), (0.90, 0.86), (0.04, 0.86)]), '#cfe0c0', bv=0.008, gl=0.2, sh=0.45)   # the model's base board
    cv.over('#a8aca8', union(line([(0.08, 0.72), (0.86, 0.66)], mw(0.022, 0.008)), line([(0.44, 0.50), (0.46, 0.86)], mw(0.02, 0.008))) * 0.9)
    for (x, y, w, h) in ((0.14, 0.64, 0.08, 0.06), (0.26, 0.62, 0.12, 0.04), (0.14, 0.82, 0.10, 0.05), (0.28, 0.82, 0.08, 0.10),
                         (0.52, 0.62, 0.06, 0.18), (0.62, 0.62, 0.12, 0.05), (0.52, 0.82, 0.14, 0.04), (0.70, 0.82, 0.08, 0.07)):
        iso_box(cv, x, y, w, 0.05, h, '#f4f4f0')
    for (x, y) in ((0.40, 0.58), (0.37, 0.78), (0.80, 0.58), (0.80, 0.76), (0.22, 0.56)):
        S(cv, ell(x, y, 0.022), '#5a9a4a', bv=0.008, gl=0.3, sh=0.3)
    S(cv, rot(union(rect(0.62, 0.86, 0.98, 0.91), ell(0.62, 0.885, 0.012, 0.025)), 8, 0.8, 0.88), vgrad('#5a8ac8', '#2a4a8a', 0.86, 0.91), bv=0.01, gl=0.5, sh=0.4)   # drawing roll


def _brasilia_ground(cv, x0, x1):
    cv.fill(vgrad('#c8724a', '#a85a3a', 0.0, 1.0))
    n = noise(cv.rng, 9, 3)
    cv.img = np.clip(cv.img * (0.92 + 0.16 * n[..., None]), 0, 1)


@wonder('atomic', 'field', people='none')
def hz_brasilia_pilot_plan(cv):
    """The Pilot Plan seen from high above: the straight Monumental Axis crossed by the curved Residential Axis (the
    'aeroplane'), the superblocks along its wings, Lake Paranoa round the east end, the Three Powers at its tip."""
    if ICON:
        # art fix pass (the plan read as a bow and arrow at 32 px): the icon shows the plan's head, Niemeyer's National
        # Congress - the twin office towers joined by a bridge, the Senate's dome and the Chamber's upturned bowl on
        # the long platform, the reflecting pool before it, under the wide sky of the central plateau
        cv.fill(vgrad('#3a7ac8', '#bfe0f5', 0.0, 0.66))
        cv.over(vgrad('#c8783a', '#8a4a22', 0.66, 1.0), band(0.66, 1.02))                    # the red earth of the cerrado
        cv.over('#7aa048', band(0.66, 0.70) * 0.8)
        S(cv, rect(-0.02, 0.60, 1.02, 0.68), vgrad('#f4f4f0', '#b8b8b0', 0.60, 0.68), bv=0.008, gl=0.3, sh=0.4)   # the platform
        cv.over('#5a6a7a', rect(0.08, 0.645, 0.92, 0.66) * 0.6)
        for x in (0.455, 0.545):                                                             # the twin towers
            S(cv, rect(x - 0.042, 0.10, x + 0.042, 0.60), hgrad('#ffffff', '#b8bcc0', x - 0.042, x + 0.042), bv=0.008, gl=0.5, sh=0.45)
            cv.over('#8a9aa8', lines([((x - 0.036, y), (x + 0.036, y)) for y in np.arange(0.13, 0.59, 0.025)], mw(0.004, 0.0015)) * 0.55)
        S(cv, rect(0.497, 0.30, 0.503, 0.40), '#e8ecf0', bv=0.002, sh=0.2)
        S(cv, rect(0.497, 0.33, 0.503, 0.37), '#3a4a5a', bv=0.002, sh=0)
        S(cv, rect(0.495, 0.33, 0.505, 0.37), '#d8dce0', bv=0.003, gl=0.4, sh=0.3)          # the bridge between them
        S(cv, ell(0.22, 0.60, 0.13, 0.11) * band(-1, 0.60), vgrad('#ffffff', '#c8ccd0', 0.49, 0.60), bv=0.012, gl=0.6, sh=0.4)   # the Senate dome
        bowl = sub(ell(0.78, 0.52, 0.17, 0.09) * band(0.52, 0.62), ell(0.78, 0.50, 0.15, 0.04))
        S(cv, union(bowl, poly([(0.62, 0.52), (0.94, 0.52), (0.80, 0.61), (0.76, 0.61)]) * ell(0.78, 0.52, 0.17, 0.09)), vgrad('#ffffff', '#b0b4b8', 0.50, 0.62), bv=0.012, gl=0.6, sh=0.4)   # the Chamber bowl
        S(cv, ell(0.78, 0.52, 0.17, 0.035), vgrad('#e8ecf0', '#c8ccd0', 0.49, 0.555), bv=0.006, gl=0.4, sh=0.2)
        cv.over(vgrad('#6aa0d0', '#2a5a8a', 0.70, 0.86), poly([(0.06, 0.72), (0.94, 0.72), (0.98, 0.86), (0.02, 0.86)]))   # the pool
        cv.add('#ffffff', lines([((0.40, 0.76), (0.60, 0.76)), ((0.30, 0.80), (0.48, 0.80))], mw(0.005, 0.002)) * 0.35)
        cv.over('#e8ecf0', rect(0.44, 0.735, 0.56, 0.84) * 0.25)                            # the towers' reflection
        return
    a0, a1 = ends()
    _brasilia_ground(cv, a0, a1)
    lake = poly(bez((a1, 0.02), (0.70, 0.10), (0.92, 0.40), 12) + bez((0.92, 0.40), (1.04, 0.62), (0.80, 0.98), 12) + [(0.80, 1.05), (a1, 1.05)])
    if not ICON:
        lake = union(lake, poly(bez((1.18, -0.05), (1.0, 0.3), (1.25, 0.5), 10) + [(XMAX + 0.1, 0.5), (XMAX + 0.1, -0.05)]))
    S(cv, lake, vgrad('#4a9ac8', '#2a6a9a', 0.0, 1.0), bv=0.01, gl=0.5, sh=0.2, ol=0.3)
    # the Residential Axis: a long gentle arc (the wings) with superblocks on both sides
    ax = bez((0.20, 0.06), (0.60, 0.50), (0.20, 0.94), 30)
    for i, (x, y) in enumerate(ax[2:-2:2]):
        for k in (-1, 1):
            bx = x + k * 0.07
            S(cv, rect(bx - 0.035, y - 0.022, bx + 0.035, y + 0.022), '#6aa04a', bv=0.004, gl=0.1, sh=0.2, ol=0.35)
            D(cv, union(rect(bx - 0.025, y - 0.012, bx + 0.005, y - 0.004), rect(bx - 0.005, y + 0.004, bx + 0.025, y + 0.012)), '#f4f4ee')
    S(cv, line(ax, mw(0.030, 0.012)), '#e8e4dc', bv=0.006, gl=0.3, sh=0.3)
    # the Monumental Axis: a straight green mall, ministries in rows, the twin towers and the Three Powers at its east end
    S(cv, rect(a0 if not ICON else -0.04, 0.47, 0.84, 0.53), '#7ab858', bv=0.006, gl=0.2, sh=0.3)
    for y in (0.465, 0.535):
        S(cv, line([(a0 if not ICON else -0.04, y), (0.84, y)], mw(0.012, 0.005)), '#e8e4dc', bv=0.003, sh=0.2)
    for x in np.arange(0.58, 0.78, 0.035):
        for y in (0.43, 0.57):
            S(cv, rect(x - 0.008, y - 0.022, x + 0.008, y + 0.022), '#f8f8f4', bv=0.003, gl=0.3, sh=0.4)
    S(cv, poly([(0.80, 0.45), (0.89, 0.50), (0.80, 0.55)]), '#e8e4dc', bv=0.006, sh=0.3)
    S(cv, union(rect(0.822, 0.47, 0.84, 0.53), rect(0.848, 0.47, 0.866, 0.53)), '#ffffff', bv=0.004, gl=0.5, sh=0.6)
    S(cv, ell(0.80, 0.45, 0.018), '#ffffff', bv=0.006, gl=0.6, sh=0.4)
    S(cv, ell(0.80, 0.55, 0.018), '#e8e8e4', bv=0.006, gl=0.3, sh=0.4)
    S(cv, ell(0.40, 0.50, 0.035), '#e8e4dc', bv=0.006, gl=0.3, sh=0.3)                 # the crossing (the bus station)
    if not ICON:
        for x in np.arange(-0.22, 0.16, 0.055):                                       # the western sectors along the axis
            for y in (0.42, 0.58):
                S(cv, rect(x - 0.016, y - 0.02, x + 0.016, y + 0.02), '#ece8e0', bv=0.003, gl=0.3, sh=0.4)
        S(cv, ell(-0.02, 0.50, 0.022), '#c8ccd2', bv=0.006, gl=0.6, sh=0.5)           # the TV tower
        for x in np.arange(-0.24, 0.20, 0.06):                                        # the dawn shadows of trees along the mall
            S(cv, ell(x, 0.49, 0.012), '#3a7a3a', bv=0.003, gl=0.2, sh=0.3)
        cv.add('#ffd0b8', blur(ell(XMIN, 0.0, 0.9, 0.5), 0.2) * 0.35)                  # dawn light


# ===================================================================================== Information: Slum Upgrading
@building('information', 'city', tod='day')
def hz_settlement_upgrading_office(cv):
    rng = cv.rng
    for k in (-1, 1):                                                  # brick houses climbing both sides of the lane
        for i in range(5):
            t = i / 4.0
            x = 0.5 + k * (0.42 - 0.30 * t)
            yb = 1.02 - 0.62 * t
            w, h = 0.30 - 0.18 * t, 0.26 - 0.12 * t
            col = ('#c8643a', '#b85a34', '#d8784a', '#e0d0b8', '#a85030')[(i + (k > 0) * 2) % 5]
            S(cv, rect(x - w / 2, yb - h, x + w / 2, yb), vgrad(lighten(col, 0.08), darken(col, 0.2), yb - h, yb), bv=0.004, gl=0.1, sh=0.35)
            D(cv, rect(x - w / 2 - 0.004, yb - h - 0.008, x + w / 2 + 0.004, yb - h + 0.004), darken(col, 0.3))
            D(cv, rect(x - w * 0.15, yb - h * 0.75, x + w * 0.15, yb - h * 0.45), '#2a2a34', depth=-1)
    lane = poly([(0.30, 1.02), (0.70, 1.02), (0.54, 0.38), (0.46, 0.38)])
    S(cv, lane, vgrad('#b8b8b4', '#8a8a86', 0.38, 1.0), bv=0.004, sh=0.2)              # the new concrete lane with steps
    cv.over('#6a6a66', lines([((0.5 - (0.2 - 0.16 * t), 1.0 - 0.62 * t), (0.5 + (0.2 - 0.16 * t), 1.0 - 0.62 * t)) for t in np.linspace(0.06, 0.95, 10)], mw(0.008, 0.003)) * lane * 0.7)
    cv.over(vgrad('#6ac0e8', '#2a7ab0', 0.38, 1.0), poly([(0.66, 1.02), (0.70, 1.02), (0.545, 0.38), (0.535, 0.38)]))   # the drain with running water
    S(cv, union(rect(0.84, 0.66, 0.86, 0.94), rect(0.84, 0.66, 0.90, 0.68)), '#5a6a7a', bv=0.004, gl=0.6, sh=0.3)       # the standpipe
    S(cv, X.drop(0.895, 0.74, 0.025), '#4ab0f0', bv=0.008, gl=0.9, sh=0.2)
    S(cv, rect(0.81, 0.93, 0.92, 0.95), '#8a8a86', bv=0.003, sh=0.3)


def _metro_splash(cv):
    for x, y in ((0.06, 0.14), (1.10, 0.07)):
        cabin(cv, x, y + 0.10, 0.10, cable_y=y)
    S(cv, rect(-0.02, 0.86, 0.16, 0.88), '#9a9a96', bv=0.003, sh=0.2)                           # children waving from a flat roof
    for x, c in ((0.03, '#e8c040'), (0.10, '#d84a4a')):
        figure(cv, x, 0.86, 0.09, d=1, pose='point', coat=c, legs='#3a4a7a', skin=SKINS[3])


@wonder('information', 'country', flank=None, tod='dusk', people='none', splash=_metro_splash, ground='#5a8a48')
def hz_metrocable_medellin(cv):
    rng = cv.rng
    a0, a1 = ends()
    if not ICON:
        cv.over('#fff4e8', blur(union(ell(-0.05, 0.30, 0.22, 0.16), ell(0.15, 0.22, 0.18, 0.18), ell(0.32, 0.32, 0.16, 0.12)), 0.03) * 0.55)   # towering clouds
        K.hills(cv, 0.56, '#5a8a6a', 0.07)                                                     # green mountains beyond
        far_town(cv, 0.70, '#b89a88', 7, modern=True)                                          # the city in the valley
    slope = poly([(a0, 0.98), (a0, 0.90), (1.10, 0.36), (a1, 0.30), (a1, 1.05), (a0, 1.05)]) if not ICON else poly([(-0.05, 0.96), (1.05, 0.40), (1.05, 1.05), (-0.05, 1.05)])
    S(cv, slope, vgrad('#7a9a58', '#4a6a38', 0.4, 1.0), bv=0.01, sh=0.2)
    pts = []
    slope_y = (lambda x: 0.96 - (x + 0.05) * 0.509) if ICON else (lambda x: 0.90 - (x - a0) * (0.54 / (1.10 - a0)) if x < 1.10 else 0.36 - (x - 1.10) * 0.4)
    for j in range(5):
        for i in range(12 if ICON else 18):
            x = (a0 if not ICON else -0.04) + i * 0.095 + 0.04 * (j % 2)
            yb = slope_y(x) + (0.0 if ICON else 0.04) + j * 0.075 + 0.02 * rng.random()
            if yb < 1.04:
                pts.append((x, yb))
    favela(cv, sorted(pts, key=lambda p: p[1]), rng)
    # the pylon and the cable
    px, pb = 0.78, 0.56
    S(cv, poly([(px - 0.03, pb), (px - 0.008, 0.10), (px + 0.008, 0.10), (px + 0.03, pb)]), '#c8ccd2', bv=0.006, gl=0.5, sh=0.3)
    S(cv, rect(px - 0.07, 0.09, px + 0.07, 0.115), '#9aa0a8', bv=0.004, gl=0.5, sh=0.3)
    thin(cv, line([(a0, 0.16), (px, 0.10), (a1, 0.05)], mw(0.008, 0.003)), '#2a2a30', sh=0.1)
    cabin(cv, 0.36, 0.30, 0.26, cable_y=0.13)


# ===================================================================================== Nanotech: Arcology Theory (habitat)
@building('nanotech', 'habitat')
def hz_arcology_block(cv):
    tiers = [(0.86, 0.80), (0.72, 0.66), (0.58, 0.52), (0.44, 0.38), (0.30, 0.24)]
    for i, (yb, w) in enumerate(tiers):
        h = 0.14
        x0, x1 = 0.5 - w / 2, 0.5 + w / 2
        S(cv, rect(x0, yb - h, x1, yb), vgrad('#f4f2ee', '#c8ccd0', yb - h, yb), bv=0.006, gl=0.3, sh=0.35)
        D(cv, rect(x0 + 0.02, yb - h * 0.70, x1 - 0.02, yb - h * 0.35), '#ffd27a', gl=0.6)
        cv.over('#9a8a5a', lines([((x, yb - h * 0.70), (x, yb - h * 0.35)) for x in np.arange(x0 + 0.04, x1 - 0.02, 0.035)], mw(0.006, 0.0025)) * 0.6)
        if i < len(tiers) - 1:
            for x in np.arange(x0 + 0.03, x1, 0.05):                  # gardens on the ledge above
                if abs(x - 0.5) > tiers[i + 1][1] / 2:
                    S(cv, ell(x, yb - h - 0.01, 0.025, 0.02), '#5aa04a', bv=0.006, gl=0.2, sh=0.2)
    S(cv, ell(0.5, 0.15, 0.06, 0.03) * band(-9, 0.165), '#7ab858', bv=0.008, sh=0.2)


@building('nanotech', 'habitat', frame='steel')
def hz_arcology_utility_spine(cv):
    cv.fill(vgrad('#1a2230', '#0a0e16', 0.0, 1.0))
    for y in (0.22, 0.50, 0.78):                                       # stacked decks seen edge-on
        S(cv, union(ell(0.5, y, 0.62, 0.07), rect(-0.12, y, 1.12, y + 0.03)), vgrad('#5a6270', '#2a303a', y - 0.07, y + 0.05), bv=0.01, gl=0.3, sh=0.3)
        cv.over('#ffd88a', ells([(x, y + 0.016, 0.008, 0.005) for x in np.arange(-0.05, 1.05, 0.07)]) * 0.7)
    cols = ['#7a828e', '#9aa2ac', '#5a626e', '#8a929c', '#6a727e', '#a8b0b8']
    for i, x in enumerate(np.linspace(0.36, 0.64, 7)):                 # the bundle of pipes and cable trunks
        S(cv, rect(x - 0.022, -0.05, x + 0.022, 1.05), hgrad(lighten(cols[i % 6], 0.2), darken(cols[i % 6], 0.3), x - 0.022, x + 0.022), bv=0.01, gl=0.6, sh=0.25)
    for x, c in ((0.405, '#3ae0ff'), (0.50, '#5aff8a'), (0.595, '#3ae0ff')):
        cv.glow(rect(x - 0.004, -0.05, x + 0.004, 1.05), c, 0.02, 0.9)
        cv.over(lighten(c, 0.5), rect(x - 0.003, -0.05, x + 0.003, 1.05))
    for y in (0.22, 0.50, 0.78):                                       # collars where the spine passes each deck
        S(cv, rect(0.32, y - 0.03, 0.68, y + 0.03), '#c8ccd2', bv=0.008, gl=0.6, sh=0.3)
        D(cv, rect(0.34, y - 0.006, 0.66, y + 0.006), '#e8a030')


# ===================================================================================== Transhuman: Space Settlement Design
@building('transhuman', 'interior', frame='steel')
def hz_habitat_planning_office(cv):
    S(cv, poly([(0.06, 0.20), (0.74, 0.14), (0.80, 0.70), (0.02, 0.74)]), '#e8ecf0', bv=0.01, sh=0.45)        # the tilted drafting board
    board = poly([(0.09, 0.23), (0.71, 0.18), (0.76, 0.67), (0.05, 0.70)])
    S(cv, board, vgrad('#2a5aa8', '#1a3a7a', 0.18, 0.70), bv=0.004, gl=0.2, sh=0)
    cx, cy = 0.40, 0.44
    S(cv, ring(cx, cy, 0.22, 0.20, mw(0.05, 0.02)), '#e8f0f8', bv=0.004, gl=0.2, sh=0, ol=0.3)                   # the ring-shaped town plan
    cv.over('#1a3a7a', lines([((cx + 0.22 * math.cos(a), cy + 0.20 * math.sin(a)), (cx + 0.18 * math.cos(a), cy + 0.165 * math.sin(a))) for a in np.linspace(0, 6.28, 25)], mw(0.006, 0.0025)) * 0.8)
    cv.over('#9ad89a', ring(cx, cy, 0.20, 0.18, mw(0.012, 0.005)) * 0.8)
    cv.over('#e8f0f8', union(*[line([(cx, cy), (cx + 0.18 * math.cos(a), cy + 0.165 * math.sin(a))], mw(0.008, 0.003)) for a in (0.5, 2.6, 4.7)]) * 0.8)
    for a in np.linspace(0, 2 * math.pi, 13)[:-1]:                           # blocks of houses along the ring
        bx, by = cx + 0.22 * math.cos(a), cy + 0.20 * math.sin(a)
        D(cv, rot(rect(bx - 0.018, by - 0.01, bx + 0.018, by + 0.01), -math.degrees(a) + 90, bx, by), '#ffd88a')
    D(cv, ell(cx, cy, 0.04, 0.036), '#e8f0f8')
    for (x, y) in ((0.10, 0.25), (0.69, 0.21), (0.73, 0.64), (0.08, 0.66)):
        S(cv, ell(x, y, 0.012), '#d83a2a', bv=0.004, gl=0.6, sh=0.2)
    S(cv, rect(-0.05, 0.80, 1.05, 0.84), '#9aa0a8', bv=0.006, sh=0.4)                              # the desk and the wheel model
    mx, my = 0.80, 0.70
    S(cv, ring(mx, my, 0.14, 0.05, mw(0.04, 0.016)), '#f4f6f8', bv=0.01, gl=0.6, sh=0.4)
    for a in (0, 1.57, 3.14, 4.71):
        D(cv, line([(mx, my), (mx + 0.13 * math.cos(a), my + 0.045 * math.sin(a))], mw(0.012, 0.005)), '#d8dce2')
    S(cv, ell(mx, my, 0.03, 0.02), '#c8ccd2', bv=0.006, gl=0.6, sh=0.2)
    S(cv, rect(mx - 0.008, my + 0.02, mx + 0.008, 0.80), '#6a6e76', bv=0.003, sh=0.2)


# ===================================================================================== unit
@unit('country', 'atomic', tod='day', ground='#b86a3a')
def hz_candangos(cv):
    # a half-built white concrete tower in scaffolding behind
    for i, y in enumerate((0.70, 0.58, 0.46, 0.34)):                   # the concrete frame of a ministry slab going up
        S(cv, rect(0.62, y - 0.012, 0.98, y + 0.012), '#f2f2ee', bv=0.004, gl=0.2, sh=0.3)
    for x in (0.64, 0.75, 0.86, 0.97):
        S(cv, rect(x - 0.012, 0.22 if x < 0.9 else 0.34, x + 0.012, 0.74), '#ecece6', bv=0.004, gl=0.2, sh=0.3)
        thin(cv, line([(x, 0.22 if x < 0.9 else 0.34), (x, 0.16 if x < 0.9 else 0.28)], mw(0.006, 0.0025)), '#5a4a3a', sh=0)   # rebar
    thin(cv, lines([((0.60, 0.10), (0.60, 0.74)), ((0.60, 0.40), (0.70, 0.40))], mw(0.008, 0.003)), '#7a5a3a', sh=0.1)
    S(cv, rect(0.62, 0.47, 0.98, 0.70), '#f4f4f0', bv=0.004, gl=0.2, sh=0.2)            # the finished lower floors
    D(cv, union(*[rect(x, y, x + 0.06, y + 0.06) for x in (0.65, 0.76, 0.87) for y in (0.50, 0.61)]), '#5a7a9a', depth=-1)
    # the wheelbarrow, loaded with red earth
    S(cv, poly([(0.04, 0.70), (0.36, 0.70), (0.31, 0.84), (0.10, 0.84)]), vgrad('#6aaa7a', '#2a6a4a', 0.70, 0.84), bv=0.012, gl=0.5, sh=0.4)
    S(cv, ell(0.20, 0.70, 0.16, 0.035) * band(-9, 0.705), '#c8744a', bv=0.006, sh=0)
    thin(cv, line([(0.10, 0.84), (0.08, 0.86)], mw(0.014, 0.005)), '#3a3a3a', sh=0.1)
    wheel(cv, 0.07, 0.88, 0.05, col='#2a2a2a', spokes=6, hub='#c8ccd2')
    thin(cv, line([(0.32, 0.76), (0.44, 0.80)], mw(0.016, 0.006)), '#9a7044', sh=0.1)
    # the worker: straw hat, work shirt, leaning on a shovel
    P = figure(cv, 0.52, 0.94, 0.66, d=1, pose='hold', coat='#3a5a8a', legs='#2a3a5a', skin=SKINS[3], hat='boater', hatc='#e0c880')
    hx, hy = P['a1'][1]
    thin(cv, line([(hx, hy - 0.06), (hx + 0.04, 0.88)], mw(0.016, 0.006)), '#9a7044', sh=0.2)
    S(cv, poly([(hx + 0.01, 0.86), (hx + 0.07, 0.86), (hx + 0.065, 0.95), (hx + 0.04, 0.97), (hx + 0.015, 0.95)]), '#8a9098', bv=0.006, gl=0.7, sh=0.3)
    cv.shape(ell(hx, hy, 0.66 * 0.068 * 0.62), SKINS[3], bevel=0.01, shadow=0.1, outline=0.5, ow=0.005)


if __name__ == '__main__':
    run(__name__, ICONS, 'r11_ry')
