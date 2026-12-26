"""Round 11 "Grandeur" - thread RT, the Tomb: buildings, World Wonders and the capstone of batch RT.

    python icons_r11_rt.py [ids] [--procs 4]                                   -> art/out/r11_rt/
    $env:PAINT_MODE='splash'; python icons_r11_rt.py; Remove-Item Env:PAINT_MODE

Painter r11-art-b3.  Self-contained: figure() / MORE_POSES copied from icons_r11_wm.py.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_threads_a import hat_m, HATC          # noqa: E402  (round-8 hats, as the kit imports them)
from icons_r8_units_a import fig as _fig            # noqa: E402
import kit_people as KP

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)


# ===================================================================================== people (copied from icons_r11_wm)
MORE_POSES = {
    'sit': dict(h=(0.02, 0.76), n=(0.0, 0.64), p=(-0.02, 0.32), l1=[(0.20, 0.32), (0.20, 0.0)], l2=[(0.17, 0.31), (0.15, 0.0)],
                a1=[(0.08, 0.46), (0.22, 0.46)], a2=[(0.06, 0.46), (0.18, 0.47)]),
    'kneel': dict(h=(0.04, 0.72), n=(0.02, 0.60), p=(-0.02, 0.30), l1=[(0.16, 0.30), (0.17, 0.0)], l2=[(-0.04, 0.02), (-0.22, 0.02)],
                  a1=[(0.10, 0.44), (0.22, 0.40)], a2=[(0.06, 0.44), (0.16, 0.40)]),
    'work': dict(h=(0.10, 0.80), n=(0.07, 0.70), p=(-0.02, 0.44), l1=[(0.10, 0.24), (0.14, 0.0)], l2=[(-0.04, 0.23), (-0.08, 0.0)],
                 a1=[(0.16, 0.54), (0.28, 0.46)], a2=[(0.12, 0.54), (0.24, 0.42)]),
    'push': dict(h=(0.14, 0.82), n=(0.10, 0.72), p=(-0.04, 0.44), l1=[(0.06, 0.24), (0.12, 0.0)], l2=[(-0.10, 0.22), (-0.22, 0.0)],
                 a1=[(0.22, 0.66), (0.34, 0.62)], a2=[(0.18, 0.64), (0.30, 0.60)]),
    'point': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                  a1=[(0.16, 0.76), (0.32, 0.84)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
    'look': dict(h=(0.06, 0.88), n=(0.03, 0.78), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                 a1=[(0.12, 0.76), (0.16, 0.88)], a2=[(0.10, 0.70), (0.14, 0.84)]),
    'offer': dict(h=(0.02, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                  a1=[(0.16, 0.64), (0.30, 0.66)], a2=[(0.12, 0.64), (0.26, 0.62)]),
    'raise1': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                   a1=[(0.12, 0.84), (0.20, 0.98)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
}
HATM_KINDS = ('top', 'boater', 'bowler', 'wig', 'toque', 'basin', 'bonnet', 'long', 'bun', 'coif', 'veil', 'skull',
              'futou', 'tonsure', 'feather')


def figure(cv, cx, base, s, d=1, pose='stand', coat='#7a3a2a', legs=None, robe=None, skin=None, hat='hair', hatc=None,
           weapon_=None, wang=None, armc=None, sh=0.2, apron=None):
    """A person as r11kit.person, plus round-8 hats (HATM_KINDS), extra poses (MORE_POSES), robe=colour (a long robe or
    skirt instead of legs) and apron=colour."""
    J = dict(MORE_POSES.get(pose) or POSES.get(pose)) if isinstance(pose, str) else dict(pose)
    P, T = pz(cx, base, s, d, **J)
    P['_pose'] = pose if isinstance(pose, str) else 'custom'
    P['_wang'] = wang if wang is not None else 82
    skin = SKINS[1] if skin is None else skin
    hx, hy = P['h']
    hr = s * 0.077
    back, top = (hat_m(hx, hy, hr, hat, d) if hat in HATM_KINDS else (None, None))
    hc = HATC.get(hat, '#2a1e16') if hatc is None else hatc
    seat = isinstance(pose, str) and pose in ('sit', 'kneel')
    if robe is not None:
        for k in ('l1', 'l2'):
            if not seat:
                P.pop(k, None)

    def before():
        if back is not None:
            S(cv, back, hc, bv=hr * 0.4, gl=0.25, sh=0.1, ol=0.45)
        if robe is not None:
            n_, p_ = P['n'], P['p']
            hem = base if not seat else p_[1] + s * 0.06
            S(cv, poly([(n_[0] - s * 0.09, n_[1] + s * 0.02), (n_[0] + s * 0.09, n_[1] + s * 0.02), (p_[0] + s * 0.15, hem), (p_[0] - s * 0.15, hem)]),
              vgrad(lighten(robe, 0.08), darken(robe, 0.2), n_[1], hem), bv=s * 0.04, gl=0.2, sh=sh, ol=0.5)

    def mid():
        if hat in HEADGEAR and hat not in ('hair', 'none'):
            headgear(cv, hat, hx, hy, s, d, hatc)
        elif hat == 'hair':
            headgear(cv, 'hair', hx, hy, s, d, hatc)
        elif top is not None:
            KP.put_on(cv, hat, top, hc, hx, hy, hr, d, skin)
        if apron:
            n_, p_ = P['n'], P['p']
            D(cv, poly([(n_[0] - s * 0.05, n_[1] + s * 0.08), (n_[0] + s * 0.06, n_[1] + s * 0.08), (p_[0] + s * 0.10, p_[1] + s * 0.16),
                        (p_[0] - s * 0.08, p_[1] + s * 0.16)]), apron)
    _fig(cv, P, s, coat, legc=legs, armc=armc, skin=skin, feet='#2a2018', mid=mid, before=before)
    if robe is not None and not seat:
        for k in (-1, 1):
            S(cv, ell(P['p'][0] + k * s * 0.06 + d * s * 0.03, base - s * 0.01, s * 0.05, s * 0.025), '#2a2018', bv=0.004, sh=0.1, ol=0.4)
    if weapon_:
        weapon(cv, weapon_, P, s, d)
        wx, wy = P['a1'][1]
        cv.shape(ell(wx, wy, s * 0.068 * 0.62), skin, bevel=s * 0.02, shadow=0.1, outline=0.5, ow=0.005)
    return P


def xl(pad=0.0):
    return (0.0 if ICON else XMIN) - pad


def xr(pad=0.0):
    return (1.0 if ICON else XMAX) + pad


def arch_windows(cv, x0, x1, top, bot, n, col, glow=None, w=0.5):
    """n round-headed windows evenly spaced between x0 and x1 (w = fraction of the bay)."""
    bay = (x1 - x0) / n
    m = Z()
    for i in range(n):
        xc = x0 + (i + 0.5) * bay
        hw = bay * w / 2
        m = union(m, rect(xc - hw, top + hw, xc + hw, bot), ell(xc, top + hw, hw))
    D(cv, m, col, depth=-1)
    if glow:
        cv.glow(m, glow, 0.02, 0.7)
    return m


def rainbow(cv, p, q0, q1, a=0.85):
    """a spectrum fan from point p spreading between the end points q0 (red side) and q1 (violet side)"""
    cols = ('#ff3a2a', '#ff9a2a', '#ffe23a', '#4ad04a', '#3a8aff', '#8a4aff')
    n = len(cols)
    for i, c in enumerate(cols):
        t0, t1 = i / n, (i + 1) / n
        a0 = (q0[0] + (q1[0] - q0[0]) * t0, q0[1] + (q1[1] - q0[1]) * t0)
        a1 = (q0[0] + (q1[0] - q0[0]) * t1, q0[1] + (q1[1] - q0[1]) * t1)
        cv.over(c, poly([p, a0, a1]) * a)


def cone_pyro(cv, cx, cy, s, col='#e8d0a0', bent=0.0):
    """a pyrometric (Seger / Orton) cone: a slender three-sided pyramid on a pad, the tip bent over by `bent`"""
    tip = (cx + bent * s * 0.35, cy - s * 0.5 + abs(bent) * s * 0.12)
    S(cv, poly([(cx - s * 0.12, cy + s * 0.42), (cx + s * 0.12, cy + s * 0.42), (cx + s * 0.03, cy - s * 0.25), tip, (cx - s * 0.02, cy - s * 0.25)]),
      vgrad(lighten(col, 0.1), darken(col, 0.2), cy - s * 0.5, cy + s * 0.42), bv=0.006, gl=0.4, sh=0.25)
    D(cv, line([(cx, cy + s * 0.40), (cx + s * 0.015, cy - s * 0.22)], mw(0.006, 0.0025)), darken(col, 0.25))


def bottle_kiln(cv, cx, base, w, h, col=BRICK):
    """a bottle-shaped kiln (hovel) with a short neck"""
    pts = []
    for t in np.linspace(0, 1, 18):
        y = base - h * t
        r = w / 2 * (1.0 - 0.15 * t) if t < 0.55 else w / 2 * (0.92 - 1.25 * (t - 0.55))
        pts.append((cx + max(r, w * 0.11), y))
    m = poly(pts + [(2 * cx - x, y) for x, y in pts[::-1]])
    S(cv, m, vgrad(lighten(col, 0.12), darken(col, 0.25), base - h, base), bv=0.02, gl=0.25, sh=0.35)
    cv.over(darken(col, 0.3), lines([((cx - w, y), (cx + w, y)) for y in np.arange(base - h + 0.03, base, 0.035)], mw(0.005, 0.002)) * m * 0.3)
    return base - h


# ===================================================================================== RT: the Tomb (drawn soberly: architecture and landscape)
def cypress(cv, x, base, h, w=None, col='#2a4a2a'):
    """a tall Italian cypress: a slim flame-shaped column of dark green"""
    w = w or h * 0.16
    pts = [(x + w * math.sin(math.pi * t) ** 0.7 * (1 - 0.25 * t), base - h * t) for t in np.linspace(0, 1, 14)]
    S(cv, poly(pts + [(2 * x - px, py) for px, py in pts[::-1]]), vgrad(lighten(col, 0.12), darken(col, 0.2), base - h, base), bv=w * 0.5, gl=0.2, sh=0.3)


def umbrella_pine(cv, x, base, h, col='#3a6a34'):
    thin(cv, line([(x, base), (x + h * 0.04, base - h * 0.7)], max(0.008, h * 0.05)), '#6a4a30', sh=0.3)
    S(cv, union(ell(x + h * 0.04, base - h * 0.78, h * 0.42, h * 0.14), ell(x - h * 0.15, base - h * 0.74, h * 0.22, h * 0.10),
                ell(x + h * 0.24, base - h * 0.74, h * 0.22, h * 0.10)), col, bv=0.02, gl=0.2, sh=0.3)


def autumn_tree(cv, x, base, s, col='#c8502a'):
    S(cv, rect(x - s * 0.05, base - s * 0.45, x + s * 0.05, base), '#4a3424', bv=0.004, sh=0.2)
    S(cv, union(ell(x, base - s * 0.70, s * 0.30, s * 0.28), ell(x - s * 0.2, base - s * 0.52, s * 0.22), ell(x + s * 0.2, base - s * 0.55, s * 0.22)),
      col, bv=0.03, gl=0.2, sh=0.25)


def headstone(cv, cx, base, w, h, col='#f2f0ea', cross=False, sh=0.35):
    m = union(rect(cx - w / 2, base - h + w / 2, cx + w / 2, base), ell(cx, base - h + w / 2, w / 2, w / 2 * 0.8) * band(-9, base - h + w / 2))
    S(cv, m, vgrad(lighten(col, 0.04), darken(col, 0.14), base - h, base), bv=min(0.012, w * 0.15), gl=0.3, sh=sh)
    if cross:
        cw, ch = w * 0.08, h * 0.38
        cy = base - h * 0.62
        D(cv, union(rect(cx - cw, cy - ch / 2, cx + cw, cy + ch / 2), rect(cx - ch * 0.32, cy - ch * 0.22, cx + ch * 0.32, cy - ch * 0.22 + cw * 2)), darken(col, 0.18), depth=-1)
    return m


@building('classical', 'country', tod='dusk')
def hz_necropolis(cv):
    # the town wall on the hill behind, the paved road running between the tombs
    S(cv, rect(xl(0.1), 0.56, xr(0.1), 0.66), '#b8986a', bv=0.006, sh=0.3)
    S(cv, union(*[rect(x, 0.53, x + 0.035, 0.57) for x in np.arange(xl(), xr(), 0.07)]), '#b8986a', bv=0.004, sh=0.2)
    S(cv, poly([(0.44, 0.70), (0.56, 0.70), (0.86, 1.02), (0.14, 1.02)]), vgrad('#a8946a', '#7a6a4a', 0.7, 1.0), bv=0.0, sh=0, ol=0.3)
    cv.over('#5a4a32', lines([((0.5 + (y - 0.70) * k, y), (0.5 + (y - 0.70) * k + 0.04, y)) for y in np.arange(0.74, 1.0, 0.05) for k in (-0.9, 0.0, 0.9)],
                             mw(0.006, 0.0025)) * poly([(0.44, 0.70), (0.56, 0.70), (0.86, 1.02), (0.14, 1.02)]) * 0.4)
    # round tombs: a cut-stone drum under a grassy mound, a dark doorway facing the road
    for (x, base, w, d) in ((0.34, 0.74, 0.24, 1), (0.70, 0.76, 0.28, -1), (0.16, 0.90, 0.44, 1), (0.88, 0.96, 0.44, -1)):
        S(cv, rect(x - w / 2, base - w * 0.28, x + w / 2, base), vgrad('#d8b880', '#9a7a4a', base - w * 0.28, base), bv=0.01, gl=0.2, sh=0.4)
        cv.over('#8a6a3a', lines([((x - w / 2, base - w * 0.28 + w * 0.09 * i), (x + w / 2, base - w * 0.28 + w * 0.09 * i)) for i in (1, 2)], mw(0.006, 0.0025)) * rect(x - w / 2, base - w * 0.3, x + w / 2, base) * 0.6)
        S(cv, ell(x, base - w * 0.28, w * 0.52, w * 0.24) * band(-9, base - w * 0.27), vgrad('#7aa04a', '#4a6a2a', base - w * 0.52, base - w * 0.28), bv=0.02, gl=0.15, sh=0.2)
        dx = x + d * w * 0.22
        D(cv, union(rect(dx - w * 0.06, base - w * 0.18, dx + w * 0.06, base), ell(dx, base - w * 0.18, w * 0.06, w * 0.04)), '#1e140c', depth=-1)
    cypress(cv, 0.54, 0.70, 0.22)


def _augustus_splash(cv):
    """splash: the Tiber, the two bronze pillars at the entrance, senators in white togas approaching"""
    cv.over(vgrad('#6aa0c0', '#3a6a8a', 0.86, 1.0), poly([(XMIN - 0.1, 0.92), (XMAX + 0.1, 0.90), (XMAX + 0.1, 1.02), (XMIN - 0.1, 1.02)]))
    for x in (0.40, 0.60):
        S(cv, rect(x - 0.014, 0.66, x + 0.014, 0.86), '#a8803a', bv=0.006, gl=0.6, sh=0.35)
    for i, x in enumerate(np.linspace(-0.20, 0.30, 8)):
        figure(cv, x, 0.90 + 0.01 * (i % 2), 0.14, d=1, pose='walk' if i % 3 else 'stand', coat='#f2eee2', robe='#f2eee2', hat='hair', hatc='#4a3a2a', skin=SKINS[i % 3])
    for x in (1.06, 1.18):
        cypress(cv, x, 0.86, 0.36)


@wonder('classical', 'country', tod='day', people='none', splash=_augustus_splash)
def hz_mausoleum_of_augustus(cv):
    trav = '#ece2c8'
    # the great drum of travertine, a second ring, the earth mound with cypresses, the gilded statue on top
    S(cv, rect(0.06, 0.60, 0.94, 0.86), vgrad(lighten(trav, 0.05), darken(trav, 0.18), 0.60, 0.86), bv=0.012, gl=0.2, sh=0.45)
    S(cv, ell(0.50, 0.86, 0.44, 0.04) * band(0.86, 9), darken(trav, 0.2), bv=0.006, sh=0.2)
    D(cv, rect(0.06, 0.60, 0.94, 0.625), lighten(trav, 0.08))
    cv.over(darken(trav, 0.3), lines([((0.06, y), (0.94, y)) for y in np.arange(0.66, 0.86, 0.04)], mw(0.005, 0.002)) * 0.4)
    D(cv, union(rect(0.46, 0.70, 0.54, 0.86), ell(0.50, 0.70, 0.04)), '#3a2a1e', depth=-1)
    S(cv, rect(0.18, 0.46, 0.82, 0.60), vgrad(trav, darken(trav, 0.18), 0.46, 0.60), bv=0.01, gl=0.2, sh=0.4)
    S(cv, ell(0.50, 0.46, 0.30, 0.12) * band(-9, 0.47), vgrad('#7a9a4a', '#4a6a2a', 0.34, 0.46), bv=0.02, gl=0.15, sh=0.2)
    S(cv, rect(0.46, 0.26, 0.54, 0.36), trav, bv=0.006, sh=0.3)
    for x in (0.08, 0.20, 0.32, 0.68, 0.80, 0.92):                                   # cypresses ringing the drum
        cypress(cv, x, 0.62, 0.16)
    for x in (0.26, 0.38, 0.62, 0.74):
        cypress(cv, x, 0.48, 0.12)
    figure(cv, 0.50, 0.27, 0.15, d=1, pose='raise1', coat='#c89a3a', robe='#c89a3a', hat='hair', hatc='#a8802a', skin='#c89a3a')


@building('classical', 'interior')
def hz_columbarium(cv):
    brick = '#9a5236'
    # a brick barrel vault over a wall of small arched niches, each with a round urn
    cv.fill(vgrad('#6a3a28', '#3a1e14', 0.0, 1.0))
    S(cv, sub(rect(-0.02, -0.02, 1.02, 0.30), ell(0.5, 0.32, 0.46, 0.26)), vgrad('#7a4230', '#4a2a1c', 0.0, 0.3), bv=0.02, gl=0.15, sh=0, ol=0.6)
    wall = rect(0.06, 0.26, 0.94, 0.92)
    S(cv, wall, vgrad(lighten(brick, 0.08), darken(brick, 0.2), 0.26, 0.92), bv=0.01, gl=0.15, sh=0.3)
    cv.over(darken(brick, 0.35), lines([((0.06, y), (0.94, y)) for y in np.arange(0.28, 0.92, 0.02)], mw(0.005, 0.002)) * wall * 0.3)
    for r, y in enumerate((0.30, 0.46, 0.62, 0.78)):
        for c, x in enumerate(np.arange(0.13, 0.90, 0.125)):
            D(cv, union(rect(x - 0.04, y + 0.04, x + 0.04, y + 0.13), ell(x, y + 0.04, 0.04)), '#24140c', depth=-1)
            S(cv, union(ell(x, y + 0.098, 0.034, 0.03), rect(x - 0.012, y + 0.058, x + 0.012, y + 0.075), ell(x, y + 0.058, 0.02, 0.008)),
              ('#f0ece2', '#c8784a', '#d8c8a8')[(r + c) % 3], bv=0.008, gl=0.5, sh=0.2, ol=0.4)
    cv.add('#ffe0a0', blur(ell(0.5, 0.20, 0.3, 0.2), 0.08) * 0.25)


def _catacomb_wide(cv):
    """splash: the galleries extend both ways, loculi in the tufa; steps up to the Appian Way under umbrella pines"""
    tufa = '#8a6a48'
    cv.over(vgrad('#9ad0e8', '#d8e8d0', 0.0, 0.24), rect(XMIN - 0.1, -0.1, -0.02, 0.24))
    cv.over('#7a9a4a', rect(XMIN - 0.1, 0.20, -0.02, 0.26))
    umbrella_pine(cv, -0.20, 0.24, 0.26)
    S(cv, rect(-0.12, 0.10, -0.04, 0.24), '#a8583a', bv=0.006, sh=0.3)
    D(cv, union(rect(-0.10, 0.15, -0.06, 0.24), ell(-0.08, 0.15, 0.02)), '#2a1a10', depth=-1)
    for i in range(8):                                                                # the steps down
        S(cv, rect(-0.20 + i * 0.022, 0.30 + i * 0.07, -0.02, 0.37 + i * 0.07), darken(tufa, 0.1 + 0.03 * i), bv=0.004, sh=0.2)
    for x0 in (1.02,):
        for r, y in enumerate((0.30, 0.46, 0.62)):
            for x in np.arange(x0, XMAX, 0.09):
                D(cv, rect(x, y, x + 0.07, y + 0.08), '#2a1e14', depth=-1)
                D(cv, rect(x + 0.004, y + 0.01, x + 0.066, y + 0.07), '#e8e2d4')
    for i, x in enumerate((1.08, 1.18)):
        figure(cv, x, 0.94, 0.30, d=-1, pose='offer' if i else 'stand', coat='#8a7a6a', robe='#7a6a5a', hat='veil' if i else 'hair', hatc='#5a5050')


@wonder('classical', 'interior', people='none', splash=_catacomb_wide)
def hz_catacomb_of_callixtus(cv):
    tufa = '#8a6a48'
    cv.fill(vgrad(darken(tufa, 0.25), darken(tufa, 0.55), 0.0, 1.0))
    cv.img = np.clip(cv.img * (0.9 + 0.2 * noise(cv.rng, 9, 3)[..., None]), 0, 1)
    # the arched niche (arcosolium) cut into the tufa, its marble slab with carved lines
    ni = union(rect(0.16, 0.30, 0.84, 0.70), ell(0.50, 0.30, 0.34, 0.20))
    D(cv, ni, darken(tufa, 0.6), depth=-1)
    S(cv, rect(0.18, 0.56, 0.82, 0.70), vgrad('#f2eee4', '#c8c2b4', 0.56, 0.70), bv=0.008, gl=0.4, sh=0.3)
    cv.over('#7a7468', lines([((0.24, 0.60), (0.56, 0.60)), ((0.24, 0.64), (0.48, 0.64)), ((0.60, 0.60), (0.76, 0.60))], mw(0.008, 0.003)) * 0.8)
    for (x0, y0) in ((0.04, 0.74), (0.52, 0.74)):                                     # smaller slabs below
        S(cv, rect(x0, y0, x0 + 0.40, y0 + 0.12), vgrad('#ece6d8', '#b8b2a4', y0, y0 + 0.12), bv=0.008, gl=0.4, sh=0.3)
        cv.over('#7a7468', lines([((x0 + 0.05, y0 + 0.04), (x0 + 0.30, y0 + 0.04)), ((x0 + 0.05, y0 + 0.08), (x0 + 0.22, y0 + 0.08))], mw(0.008, 0.003)) * 0.8)
    # the clay oil lamp burning on the ledge
    S(cv, union(ell(0.50, 0.535, 0.09, 0.03), poly([(0.55, 0.53), (0.64, 0.515), (0.64, 0.535), (0.55, 0.55)])), '#b0683a', bv=0.01, gl=0.3, sh=0.3)
    K.flame(cv, 0.635, 0.515, 0.08)
    cv.add('#ffb050', blur(ell(0.62, 0.50, 0.35, 0.30), 0.08) * 0.45)
    D(cv, union(arc(0.50, 0.30, 0.34, 0.20, 180, 360, mw(0.012, 0.005))), darken(tufa, 0.1))


@building('renaissance', 'interior')
def hz_parish_chest(cv):
    cv.mul(band(-1, 2), 0.6)
    oak = '#5a3a20'
    # a heavy oak chest, three-quarter view, iron straps, two big padlocks
    front = rect(0.10, 0.48, 0.74, 0.86)
    side = poly([(0.74, 0.48), (0.90, 0.40), (0.90, 0.76), (0.74, 0.86)])
    top_ = poly([(0.10, 0.48), (0.26, 0.40), (0.90, 0.40), (0.74, 0.48)])
    S(cv, side, darken(oak, 0.25), bv=0.01, gl=0.2, sh=0.4)
    S(cv, front, vgrad(lighten(oak, 0.08), darken(oak, 0.2), 0.48, 0.86), bv=0.012, gl=0.25, sh=0.45)
    S(cv, top_, lighten(oak, 0.12), bv=0.008, gl=0.3, sh=0)
    cv.over(darken(oak, 0.4), lines([((0.10, y), (0.74, y)) for y in (0.60, 0.72)], mw(0.006, 0.0025)) * front * 0.5)
    for x in (0.16, 0.42, 0.68):                                                     # iron straps
        D(cv, rect(x - 0.025, 0.48, x + 0.025, 0.86), '#2a2a2e')
        D(cv, poly([(x - 0.025, 0.48), (x + 0.025, 0.48), (x + 0.185, 0.40), (x + 0.135, 0.40)]), '#2a2a2e')
    D(cv, rect(0.10, 0.48, 0.74, 0.51), '#2a2a2e')
    for x in (0.29, 0.55):
        S(cv, arc(x, 0.58, 0.035, 0.045, 180, 360, mw(0.018, 0.007)), '#7a7e86', bv=0.004, gl=0.7, sh=0.3)
        S(cv, rrect(x - 0.05, 0.58, x + 0.05, 0.68, 0.015), rgrad(x - 0.02, 0.60, 0.08, '#6a6e76', '#1a1a1e'), bv=0.012, gl=0.7, sh=0.4)
        D(cv, ell(x, 0.625, 0.01), '#0a0a0a')
    # the candle on the chest lid, the register beside it
    S(cv, rect(0.36, 0.30, 0.40, 0.44), '#f2ead0', bv=0.006, gl=0.4, sh=0.3)
    K.flame(cv, 0.38, 0.30, 0.07)
    cv.add('#ffc060', blur(ell(0.40, 0.36, 0.40, 0.3), 0.08) * 0.4)
    S(cv, poly([(0.54, 0.43), (0.76, 0.41), (0.80, 0.45), (0.58, 0.47)]), '#7a2a1e', bv=0.006, gl=0.3, sh=0.3)


@building('renaissance', 'country', tod='day')
def hz_rural_cemetery(cv):
    # tall trees, a winding path, a wrought-iron gate between two stone piers
    for x, s, c in ((0.16, 0.48, '#3a6a34'), (0.86, 0.52, '#2f5a2c'), (0.50, 0.30, '#4a7a3a')):
        K.tree(cv, x, 0.70, s, kind='round', leaf=c)
    cv.over('#d8c8a0', taper(bez((0.50, 0.70), (0.30, 0.82), (0.52, 1.02), 16), 0.03, 0.18))
    for x in (0.16, 0.84):
        S(cv, rect(x - 0.06, 0.40, x + 0.06, 0.92), vgrad('#c8c4bc', '#8a8680', 0.40, 0.92), bv=0.012, gl=0.2, sh=0.45)
        S(cv, rect(x - 0.075, 0.36, x + 0.075, 0.41), '#d8d4cc', bv=0.008, sh=0.3)
        S(cv, ell(x, 0.32, 0.04), '#d8d4cc', bv=0.01, gl=0.3, sh=0.3)
    gate = Z()
    for x in np.arange(0.24, 0.77, 0.035):
        top = 0.52 - 0.06 * math.cos((x - 0.5) / 0.26 * math.pi / 2)
        gate = union(gate, line([(x, 0.90), (x, top)], mw(0.012, 0.005)), poly([(x - 0.01, top), (x, top - 0.03), (x + 0.01, top)]))
    gate = union(gate, line([(0.22, 0.60), (0.78, 0.60)], mw(0.016, 0.006)), line([(0.22, 0.86), (0.78, 0.86)], mw(0.016, 0.006)),
                 line([(0.50, 0.46), (0.50, 0.90)], mw(0.016, 0.006)))
    gate = union(gate, arc(0.50, 0.60, 0.26, 0.12, 180, 360, mw(0.014, 0.006)))
    S(cv, gate, '#1e1e22', bv=0.004, gl=0.5, sh=0.35, ol=0.4)


def _auburn_splash(cv):
    """splash: a pond reflecting the sky, families strolling along a curving avenue"""
    cv.over(vgrad('#9ac8e8', '#5a8ab0', 0.88, 1.0), ell(-0.08, 0.94, 0.16, 0.04))
    for i, (x, hat, robe) in enumerate(((-0.22, 'top', None), (-0.17, 'bonnet', '#4a2a3a'), (1.06, 'bonnet', '#2a3a5a'), (1.12, 'top', None), (1.18, 'hair', '#6a3a2a'))):
        figure(cv, x, 0.97, 0.16 if robe is None or i != 4 else 0.10, d=1 if x < 0.5 else -1, pose='walk', coat='#1e1e22' if robe is None else robe,
               robe=robe, legs='#2a2a30', hat=hat, skin=SKINS[i % 3])


@wonder('renaissance', 'forest', tod='day', people='none', splash=_auburn_splash, ground='#6a8a3a')
def hz_mount_auburn_cemetery(cv):
    # the wooded hill, autumn crowns, white monuments, the slender granite tower on the top
    S(cv, poly([(xl(0.1), 0.92), (0.10, 0.70), (0.36, 0.48), (0.64, 0.48), (0.90, 0.70), (xr(0.1), 0.92), (xr(0.1), 1.02), (xl(0.1), 1.02)]),
      vgrad('#7a9a4a', '#4a6a2a', 0.48, 1.0), bv=0.02, gl=0.1, sh=0.2, ol=0.3)
    gr = '#9a9a9a'
    tx = 0.50
    S(cv, rect(tx - 0.07, 0.14, tx + 0.07, 0.52), vgrad(lighten(gr, 0.15), darken(gr, 0.25), 0.14, 0.52), bv=0.02, gl=0.3, sh=0.4)
    S(cv, union(*[rect(x, 0.09, x + 0.03, 0.15) for x in np.arange(tx - 0.085, tx + 0.07, 0.045)], rect(tx - 0.085, 0.13, tx + 0.085, 0.16)), lighten(gr, 0.05), bv=0.006, sh=0.3)
    D(cv, union(rect(tx - 0.015, 0.22, tx + 0.015, 0.30), ell(tx, 0.22, 0.015), rect(tx - 0.015, 0.36, tx + 0.015, 0.44), ell(tx, 0.36, 0.015)), '#2a2a30', depth=-1)
    for (x, b, s, c) in ((0.20, 0.66, 0.30, '#c8502a'), (0.80, 0.66, 0.32, '#e0a030'), (0.34, 0.56, 0.20, '#d8782a'), (0.68, 0.56, 0.22, '#b8402a'),
                         (0.06, 0.84, 0.34, '#e0a030'), (0.94, 0.86, 0.36, '#c8502a')):
        autumn_tree(cv, x, b, s, c)
    for (x, b, kind) in ((0.30, 0.82, 'obelisk'), (0.50, 0.86, 'urn'), (0.68, 0.80, 'stone'), (0.42, 0.74, 'stone'), (0.60, 0.72, 'obelisk')):
        if kind == 'obelisk':
            S(cv, union(poly([(x - 0.02, b - 0.02), (x - 0.012, b - 0.16), (x, b - 0.18), (x + 0.012, b - 0.16), (x + 0.02, b - 0.02)]), rect(x - 0.03, b - 0.03, x + 0.03, b)),
              '#f4f2ec', bv=0.006, gl=0.4, sh=0.35)
        elif kind == 'urn':
            S(cv, union(rect(x - 0.03, b - 0.08, x + 0.03, b), ell(x, b - 0.11, 0.025, 0.03)), '#f4f2ec', bv=0.006, gl=0.4, sh=0.35)
        else:
            headstone(cv, x, b, 0.04, 0.06)


@building('renaissance', 'country', tod='day')
def hz_war_memorial(cv):
    stone = '#d8d4cc'
    for i, (w, y0, y1) in enumerate(((0.64, 0.80, 0.88), (0.48, 0.72, 0.80), (0.34, 0.62, 0.72))):   # the stepped base
        S(cv, rect(0.5 - w / 2, y0, 0.5 + w / 2, y1), vgrad(lighten(stone, 0.06), darken(stone, 0.18), y0, y1), bv=0.008, gl=0.25, sh=0.4)
    cv.over('#7a766e', lines([((0.37, y), (0.47, y)) for y in np.arange(0.645, 0.71, 0.014)] + [((0.53, y), (0.63, y)) for y in np.arange(0.645, 0.71, 0.014)],
                             mw(0.005, 0.002)) * 0.8)                                 # columns of names, as lines
    S(cv, poly([(0.43, 0.62), (0.455, 0.14), (0.50, 0.08), (0.545, 0.14), (0.57, 0.62)]), hgrad(lighten(stone, 0.1), darken(stone, 0.22), 0.43, 0.57), bv=0.012, gl=0.3, sh=0.45)
    # the wreath at its foot
    S(cv, ring(0.50, 0.84, 0.07, 0.06, mw(0.034, 0.014)), '#2a5a2a', bv=0.01, gl=0.3, sh=0.4)
    for a in np.arange(0, 360, 40):
        S(cv, ell(0.50 + 0.07 * math.cos(math.radians(a)), 0.84 + 0.06 * math.sin(math.radians(a)), 0.016), '#c82a2a', bv=0.006, gl=0.4, sh=0.1)


def _gettysburg(cv):
    """splash: a crowd in dark coats and bonnets before a wooden platform; a tall bearded man in black stands to speak"""
    S(cv, rect(1.00, 0.70, 1.24, 0.76), '#8a6a42', bv=0.006, sh=0.4)
    for x in (1.02, 1.12, 1.22):
        thin(cv, line([(x, 0.76), (x, 0.90)], 0.008), '#6a4a2a')
    S(cv, union(rect(1.00, 0.68, 1.24, 0.70), poly([(1.00, 0.70), (1.24, 0.70), (1.24, 0.73), (1.00, 0.73)])), '#5a4a6a', bv=0.004, sh=0.2)   # draped bunting
    figure(cv, 1.08, 0.70, 0.22, d=-1, pose='stand', coat='#141416', legs='#141416', hat='hair', hatc='#1a1410', skin=SKINS[1])
    for i, x in enumerate((1.16, 1.21)):
        figure(cv, x, 0.70, 0.19, d=-1, pose='stand', coat='#2a2a30', legs='#2a2a30', hat='top', hatc='#141416', skin=SKINS[i])
    busts(cv, list(np.linspace(XMIN + 0.03, 0.96, 26)), 0.97, 0.09, ['#1e1e22', '#2a2a30', '#3a3030', '#2a2a3a', '#4a3a3a'], hats=('top', 'bonnet', 'hair', 'bowler'))


@wonder('renaissance', 'country', tod='day', people='none', splash=_gettysburg, ground='#6a8a4a')
def hz_soldiers_national_cemetery(cv):
    cv.over('#8a949c', band(-0.1, 0.70) * 0.55)                                      # a grey November sky
    cv.over('#7a7a4a', band(0.70, 1.02) * 0.30)                                       # faded autumn grass
    # curved rows of small white headstones in half-circles around the monument
    mx, my = 0.50, 0.56
    for k, r in enumerate((0.22, 0.32, 0.42, 0.54) if ICON else (0.22, 0.32, 0.42, 0.54, 0.66, 0.78)):
        for a in np.arange(12, 169, 160 / (6 + 3 * k)):
            x, y = mx + r * math.cos(math.radians(a)) * 1.3, my + r * math.sin(math.radians(a)) * 0.58
            if 0.62 < y < 1.0:
                headstone(cv, x, y, 0.024 + 0.008 * k, 0.034 + 0.01 * k, sh=0.25)
    # the tall white column topped by a statue, on its pedestal
    stone = '#f2f0ea'
    S(cv, rect(mx - 0.09, 0.54, mx + 0.09, 0.62), vgrad(stone, darken(stone, 0.15), 0.54, 0.62), bv=0.008, gl=0.3, sh=0.45)
    S(cv, rect(mx - 0.065, 0.42, mx + 0.065, 0.55), vgrad(stone, darken(stone, 0.15), 0.42, 0.55), bv=0.008, gl=0.3, sh=0.4)
    S(cv, rect(mx - 0.035, 0.18, mx + 0.035, 0.43), hgrad(lighten(stone, 0.05), darken(stone, 0.2), mx - 0.035, mx + 0.035), bv=0.012, gl=0.4, sh=0.4)
    S(cv, rect(mx - 0.05, 0.16, mx + 0.05, 0.19), stone, bv=0.006, sh=0.3)
    figure(cv, mx, 0.165, 0.12, d=1, pose='stand', coat='#e8e4dc', robe='#e8e4dc', hat='hair', hatc='#d8d4cc', skin='#e8e4dc')
    for x in (mx - 0.12, mx + 0.12):
        figure(cv, x, 0.62, 0.08, d=1 if x < mx else -1, pose='stand', coat='#e8e4dc', legs='#e8e4dc', hat='hair', hatc='#d8d4cc', skin='#e8e4dc')


def _flanders(cv):
    """splash: long straight rows to the Cross of Sacrifice and the Stone of Remembrance, poplars, visitors with poppies"""
    for x in np.arange(XMIN + 0.02, XMAX, 0.07):
        S(cv, ell(x, 0.50, 0.025, 0.10), '#3a6a34', bv=0.01, gl=0.2, sh=0.2)        # a line of poplars
    S(cv, rect(0.70, 0.50, 0.96, 0.60), '#f4f2ec', bv=0.01, gl=0.3, sh=0.4)          # the Stone of Remembrance
    S(cv, rect(0.68, 0.60, 0.98, 0.62), '#e8e4dc', bv=0.006, sh=0.3)
    cx = 0.12
    S(cv, union(rect(cx - 0.014, 0.18, cx + 0.014, 0.60), rect(cx - 0.06, 0.28, cx + 0.06, 0.31)), '#f4f2ec', bv=0.008, gl=0.3, sh=0.4)
    S(cv, rect(cx - 0.05, 0.58, cx + 0.05, 0.62), '#e8e4dc', bv=0.006, sh=0.3)
    for i, x in enumerate((1.04, 1.12)):
        P = figure(cv, x, 0.97, 0.20, d=-1, pose='offer', coat='#1e1e22', legs='#2a2a30', robe='#1e1e22' if i else None, hat='bowler' if not i else 'bonnet')
        S(cv, ell(P['a1'][1][0] - 0.012, P['a1'][1][1], 0.012), '#c82a2a', bv=0.004, sh=0.1)


@wonder('renaissance', 'country', tod='day', national=True, people='none', splash=_flanders, ground='#6a9a4a', horizon=0.62)
def hz_capstone_tomb(cv):
    port = '#f4f2ea'
    if ICON:                                                                          # the Cross of Sacrifice behind, left
        S(cv, union(rect(0.17, 0.26, 0.20, 0.62), rect(0.12, 0.34, 0.25, 0.37)), port, bv=0.006, gl=0.3, sh=0.35)
        S(cv, rect(0.14, 0.60, 0.23, 0.64), '#e0dcd2', bv=0.004, sh=0.3)
        for x in (0.70, 0.78, 0.86):
            S(cv, ell(x, 0.52, 0.025, 0.10), '#3a6a34', bv=0.01, gl=0.2, sh=0.2)   # poplars
    # rows of identical rounded headstones on clipped lawn receding behind, the near one large with its carved cross
    for k, (y, s) in enumerate(((0.64, 0.035), (0.68, 0.045), (0.73, 0.058), (0.79, 0.075))):
        xs = np.arange(xl() + 0.04, xr(), s * 2.6)
        for x in xs:
            headstone(cv, x, y, s, s * 1.5, col=port, cross=True, sh=0.25)
        cv.over('#4a7a3a', band(y, y + 0.01) * 0.3)
    headstone(cv, 0.50, 0.94, 0.30, 0.46, col=port, cross=True, sh=0.45)
    S(cv, rect(0.30, 0.92, 0.70, 0.96), '#5a8a3a', bv=0.004, sh=0, ol=0.2)
    for x in (0.32, 0.68):                                                           # a few red flowers at its foot
        S(cv, ell(x, 0.93, 0.02), '#c82a2a', bv=0.006, gl=0.3, sh=0.2)


@building('nanotech', 'lab')
def hz_forensic_identification_lab(cv):
    # the bench, a lamp over a small bone fragment, a sequencer screen with bands, a gloved hand holding up a vial
    S(cv, rect(0.02, 0.70, 0.98, 0.78), '#d8dce2', bv=0.008, gl=0.4, sh=0.4)
    S(cv, rect(0.56, 0.14, 0.94, 0.44), '#2a3440', bv=0.01, gl=0.5, sh=0.35)
    for i, x in enumerate(np.arange(0.60, 0.92, 0.04)):
        for j, y in enumerate(np.arange(0.18, 0.42, 0.03)):
            if (i * 7 + j * 3) % 5 < 3:
                cv.over(('#4ad0ff', '#4aff9a', '#ffd04a', '#ff6a5a')[(i + j) % 4], rect(x, y, x + 0.026, y + 0.012) * 0.85)
    thin(cv, line([(0.20, 0.70), (0.20, 0.36), (0.34, 0.30)], mw(0.016, 0.006)), '#8a9098', sh=0.3)
    S(cv, poly([(0.28, 0.30), (0.42, 0.28), (0.44, 0.36), (0.30, 0.38)]), '#9aa2ac', bv=0.008, gl=0.6, sh=0.3)
    cv.add('#fff8e0', blur(poly([(0.32, 0.36), (0.42, 0.34), (0.50, 0.70), (0.26, 0.70)]), 0.02) * 0.4)
    S(cv, union(ell(0.34, 0.67, 0.05, 0.022), ell(0.42, 0.665, 0.03, 0.02), rect(0.34, 0.655, 0.42, 0.68)), '#e8dcc0', bv=0.006, gl=0.4, sh=0.3)
    S(cv, rect(0.30, 0.68, 0.48, 0.70), '#f4f6f8', bv=0.004, sh=0.2)
    # the gloved hand (blue nitrile) and the vial
    glove = '#4a7ad8'
    S(cv, union(rrect(0.62, 0.62, 0.80, 0.80, 0.04), rect(0.68, 0.78, 0.80, 0.98)), vgrad(lighten(glove, 0.1), darken(glove, 0.2), 0.6, 0.98), bv=0.02, gl=0.4, sh=0.4)
    S(cv, rrect(0.58, 0.60, 0.65, 0.72, 0.02), glove, bv=0.012, gl=0.4, sh=0.3)       # thumb
    S(cv, union(rect(0.645, 0.40, 0.705, 0.66), ell(0.675, 0.66, 0.03, 0.02)), vgrad('#f4fbff', '#b8d0e0', 0.4, 0.68), bv=0.008, gl=0.9, sh=0.3, ol=0.45)
    S(cv, rect(0.64, 0.37, 0.71, 0.41), '#e85a3a', bv=0.006, gl=0.5, sh=0.2)
    cv.over('#7ac8f0', rect(0.65, 0.56, 0.70, 0.66) * 0.7)
    for i, y in enumerate((0.58, 0.625, 0.67)):                                      # fingers curled round the vial
        S(cv, rrect(0.66, y, 0.78 - 0.01 * i, y + 0.04, 0.018), lighten(glove, 0.05), bv=0.01, gl=0.4, sh=0.25, ol=0.5)


@building('nanotech', 'space')
def hz_habitat_memorial_archive(cv):
    # a quiet curved hall: the floor curving up at the far end (the ring), soft glowing glass panels along the wall
    cv.fill(vgrad('#0e1a3a', '#1a2a58', 0.0, 1.0))
    floor = poly([(xl(0.1), 1.02), (xl(0.1), 0.80), (0.40, 0.72), (0.70, 0.66), (0.92, 0.56), (xr(0.1), 0.50), (xr(0.1), 1.02)])
    S(cv, floor, vgrad('#c8ccd8', '#6a7088', 0.5, 1.0), bv=0.0, gl=0.3, sh=0, ol=0.3)
    for i, (x0, w, y0, y1) in enumerate(((0.02, 0.14, 0.18, 0.76), (0.20, 0.13, 0.20, 0.72), (0.37, 0.12, 0.22, 0.69), (0.53, 0.11, 0.23, 0.65),
                                         (0.68, 0.10, 0.22, 0.60), (0.82, 0.09, 0.20, 0.55))):
        m = poly([(x0, y0 + 0.02 * i), (x0 + w, y0 + 0.02 * i - 0.02), (x0 + w, y1 - 0.01), (x0, y1)])
        S(cv, m, vgrad('#e8f2ff', '#7a9ad8', y0, y1), bv=0.006, gl=0.6, sh=0.2, ol=0.4)
        cv.glow(m, '#9ac0ff', 0.03, 0.5)
        cv.over('#ffffff', lines([((x0 + w * 0.2, y0 + 0.1 + k * 0.08), (x0 + w * 0.8, y0 + 0.1 + k * 0.08)) for k in range(4)], mw(0.006, 0.0025)) * m * 0.35)
    cv.over('#06080e', band(-0.1, 0.10))
    K.stars(cv, 25, region=lambda x, y: y < 0.09)
    # a bench and a single white flower laid before the panels
    S(cv, rect(0.16, 0.82, 0.62, 0.85), '#d8dce4', bv=0.006, gl=0.5, sh=0.4)
    for x in (0.20, 0.58):
        S(cv, rect(x - 0.012, 0.85, x + 0.012, 0.92), '#9aa2ac', bv=0.004, sh=0.3)
    thin(cv, line([(0.72, 0.86), (0.82, 0.80)], mw(0.008, 0.003)), '#3a8a3a', sh=0.2)
    S(cv, union(*[ell(0.83 + 0.018 * math.cos(math.radians(a)), 0.79 + 0.018 * math.sin(math.radians(a)), 0.014) for a in range(0, 360, 72)]), '#fbfbf8', bv=0.006, gl=0.4, sh=0.2)
    S(cv, ell(0.83, 0.79, 0.008), '#f0d040', bv=0.003, sh=0)


@building('nanotech', 'habitat')
def hz_recomposition_hall(cv):
    # the hall wall with a long window onto the habitat garden; a row of smooth white vessels on a warm wood floor
    win = rect(0.08, 0.10, 0.92, 0.50)
    wall = sub(rect(xl(0.1), -0.1, xr(0.1), 0.70), win)
    S(cv, wall, vgrad('#e8f0e4', '#b8c8b0', 0.0, 0.7), bv=0.01, gl=0.2, sh=0, ol=0.5)
    cv.over('#5a6a58', lines([((x, 0.10), (x, 0.50)) for x in (0.36, 0.64)], mw(0.012, 0.005)))
    for x, s in ((0.20, 0.30), (0.50, 0.24), (0.80, 0.32)):
        K.tree(cv, x, 0.52, s, kind='round', leaf='#4a9a4a')
    cv.add('#c8ffd0', win * 0.12)
    S(cv, rect(xl(0.1), 0.70, xr(0.1), 1.02), vgrad('#c89a6a', '#8a6038', 0.70, 1.0), bv=0.0, sh=0, ol=0.3)
    cv.over('#7a5030', lines([((x, 0.70), (x * 1.3 - 0.15, 1.0)) for x in np.arange(0.0, 1.05, 0.1)], mw(0.005, 0.002)) * 0.4)
    cv.add('#7ae0a0', blur(band(0.50, 0.75), 0.06) * 0.15)
    for x in (0.20, 0.50, 0.80):                                                      # smooth egg-shaped vessels on low plinths
        S(cv, rect(x - 0.07, 0.80, x + 0.07, 0.86), '#a87a4a', bv=0.006, gl=0.3, sh=0.35)
        S(cv, ell(x, 0.66, 0.10, 0.15), rgrad(x - 0.04, 0.60, 0.18, '#ffffff', '#b8c4c0'), bv=0.05, gl=0.8, sh=0.4)
        D(cv, ell(x, 0.66, 0.10, 0.012), '#9ad8b0')
        glowdot(cv, x + 0.05, 0.58, 0.008, '#7affb0', 0.8)
    leaf(cv, 0.92, 0.84, 0.10, col='#4a9a3a', ang=-30)


if __name__ == '__main__':
    run('icons_r11_rt', ICONS, 'r11_rt', procs=4)
