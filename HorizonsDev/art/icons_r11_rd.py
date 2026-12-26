"""Round 11 "Grandeur" - thread RD, the Cradle: buildings, World Wonders and the capstone of batch RD.

    python icons_r11_rd.py [ids] [--procs 4]                                   -> art/out/r11_rd/
    $env:PAINT_MODE='splash'; python icons_r11_rd.py; Remove-Item Env:PAINT_MODE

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


# ===================================================================================== RD: the Cradle (no red cross or crescent anywhere)
def swaddled(cv, cx, cy, s, ang=0, cloth='#f6f2ea', band_='#7aa8d8', face=SKINS[0]):
    """a swaddled baby: a wrapped bundle with crossing bands and a round face at one end (box s wide)"""
    body = rot(union(ell(cx - s * 0.08, cy, s * 0.38, s * 0.17), ell(cx + s * 0.26, cy, s * 0.17, s * 0.19)), ang, cx, cy)
    S(cv, body, vgrad(lighten(cloth, 0.04), darken(cloth, 0.14), cy - s * 0.2, cy + s * 0.2), bv=s * 0.08, gl=0.3, sh=0.35)
    segs = [((cx + s * k, cy - s * 0.16), (cx + s * (k + 0.12), cy + s * 0.16)) for k in (-0.36, -0.18, 0.0)]
    cv.over(band_, rot(lines(segs, max(mw(0.008, 0.003), s * 0.035)), ang, cx, cy) * body * 0.9)
    fx, fy = cx + s * 0.27 * math.cos(math.radians(ang)), cy - s * 0.27 * math.sin(math.radians(ang))
    S(cv, ell(fx, fy, s * 0.11), face, bv=s * 0.04, gl=0.3, sh=0.1, ol=0.45)
    D(cv, ell(fx - s * 0.03, fy - s * 0.01, s * 0.012), '#3a2a20')


def handbell(cv, cx, cy, s, col=BRASS):
    """a small hanging brass bell (drawn here: the kit's bell() breaks at small sizes)"""
    S(cv, union(poly([(cx - s * 0.18, cy - s * 0.30), (cx + s * 0.18, cy - s * 0.30), (cx + s * 0.40, cy + s * 0.25), (cx - s * 0.40, cy + s * 0.25)]),
                ell(cx, cy - s * 0.30, s * 0.18, s * 0.12), ell(cx, cy + s * 0.25, s * 0.40, s * 0.08)),
      rgrad(cx - s * 0.12, cy - s * 0.15, s * 0.6, lighten(col, 0.3), darken(col, 0.35)), bv=s * 0.1, gl=0.8, sh=0.35)
    S(cv, ell(cx, cy + s * 0.36, s * 0.08), darken(col, 0.3), bv=s * 0.03, gl=0.5, sh=0.1)


def palm(cv, x, base, s):
    K.tree(cv, x, base, s, kind='palm', leaf='#4a8a3a', trunk='#7a5a3a')


@building('classical', 'river', tod='day', ground='#c8a870')
def hz_birthing_house(cv):
    palm(cv, 0.86, 0.72, 0.36)
    # a small whitewashed mud-brick house with a reed awning on poles
    S(cv, poly([(0.10, 0.84), (0.12, 0.40), (0.72, 0.40), (0.74, 0.84)]), vgrad('#fbf8ee', '#d8d0bc', 0.4, 0.84), bv=0.016, gl=0.15, sh=0.45)
    S(cv, rect(0.10, 0.37, 0.74, 0.41), '#e8e0cc', bv=0.006, sh=0.3)
    D(cv, union(rect(0.36, 0.58, 0.48, 0.84)), '#3a2a1e', depth=-1)
    D(cv, rect(0.18, 0.50, 0.26, 0.56), '#3a2a1e', depth=-1)
    S(cv, poly([(0.26, 0.52), (0.62, 0.52), (0.70, 0.60), (0.20, 0.60)]), '#c8a85a', bv=0.006, gl=0.2, sh=0.35)
    cv.over('#8a6a2a', lines([((x, 0.52), (x - 0.04 + (x - 0.44) * 0.2, 0.60)) for x in np.arange(0.28, 0.64, 0.025)], mw(0.005, 0.002)) * 0.6)
    for x in (0.22, 0.68):
        thin(cv, line([(x, 0.60), (x, 0.86)], mw(0.012, 0.005)), '#6a4a2a')
    # at the door: a tall clay water jar and a pile of folded white linen
    S(cv, union(ell(0.56, 0.80, 0.07, 0.07), rect(0.53, 0.66, 0.59, 0.76), ell(0.56, 0.66, 0.04, 0.012)), rgrad(0.53, 0.74, 0.1, '#c8784a', '#7a3a1e'), bv=0.02, gl=0.3, sh=0.4)
    for i in range(3):
        S(cv, rrect(0.24, 0.80 - i * 0.03, 0.34, 0.83 - i * 0.03, 0.01), '#fbfbf6', bv=0.006, gl=0.3, sh=0.3)


def bes_column(cv, x, top, base, w, stone='#e0b878'):
    """an Egyptian column with a composite capital and a squat Bes block above it"""
    S(cv, rect(x - w / 2, top + w * 1.8, x + w / 2, base), vgrad(lighten(stone, 0.08), darken(stone, 0.2), top, base), bv=0.008, gl=0.2, sh=0.35)
    S(cv, poly([(x - w / 2, top + w * 1.8), (x - w * 0.95, top + w * 1.15), (x + w * 0.95, top + w * 1.15), (x + w / 2, top + w * 1.8)]), lighten(stone, 0.05), bv=0.006, sh=0.2)
    blk = rect(x - w * 0.8, top - w * 0.4, x + w * 0.8, top + w * 1.15)
    S(cv, blk, darken(stone, 0.05), bv=0.006, gl=0.2, sh=0.2)
    # the squat god Bes, carved on the block: a broad round face with a feather crown, short bowed body
    D(cv, union(poly([(x - w * 0.45, top - w * 0.25), (x + w * 0.45, top - w * 0.25), (x + w * 0.35, top + w * 0.05), (x - w * 0.35, top + w * 0.05)]),
                ell(x, top + w * 0.32, w * 0.42, w * 0.32), ell(x, top + w * 0.88, w * 0.55, w * 0.30)), darken(stone, 0.42))
    D(cv, ell(x, top + w * 0.32, w * 0.30, w * 0.24), lighten(stone, 0.05))
    D(cv, union(ell(x - w * 0.12, top + w * 0.28, w * 0.06), ell(x + w * 0.12, top + w * 0.28, w * 0.06)), '#2a1a10')


def _dendera_splash(cv):
    """splash: the larger temple of Hathor behind, priests in white linen carrying offerings, palms and the river"""
    S(cv, rect(1.00, 0.36, XMAX + 0.1, 0.86), vgrad('#e8c890', '#b08850', 0.36, 0.86), bv=0.01, sh=0.35)
    S(cv, rect(0.98, 0.32, XMAX + 0.1, 0.37), '#d8b070', bv=0.006, sh=0.3)
    for x in np.arange(1.04, XMAX, 0.07):
        bes_column(cv, x, 0.42, 0.86, 0.035, '#d8b070')
    cv.over(vgrad('#8ab8d0', '#3a6a8a', 0.90, 1.0), band(0.92, 1.02))
    for x in (-0.22, -0.12):
        palm(cv, x, 0.84, 0.36)
    for i, x in enumerate((-0.04, 0.02, 0.92)):
        P = figure(cv, x, 0.93, 0.18, d=1 if x < 0.5 else -1, pose='offer', coat='#f6f2e6', robe='#f6f2e6', hat='skull', hatc='#3a2a1a', skin=SKINS[3])
        hx, hy = P['a1'][1]
        S(cv, ell(hx, hy - 0.015, 0.025, 0.012), '#e8a83a', bv=0.004, gl=0.4, sh=0.1)


@wonder('classical', 'desert', tod='dawn', people='none', splash=_dendera_splash)
def hz_mammisi_of_dendera(cv):
    stone = '#e4bc7c'
    S(cv, rect(xl(0.1), 0.86, xr(0.1), 0.92), '#c8a060', bv=0.004, sh=0.2)
    if ICON:
        palm(cv, 0.06, 0.86, 0.40)
        palm(cv, 0.95, 0.86, 0.34)
    # the small birth house: a raised platform, the ambulatory of columns with Bes figures, screen walls, cavetto cornice
    S(cv, rect(0.08, 0.80, 0.92, 0.88), darken(stone, 0.1), bv=0.008, sh=0.4)
    S(cv, rect(0.12, 0.40, 0.88, 0.80), vgrad('#3a2414', '#1e140a', 0.4, 0.8), bv=0.004, sh=0)
    xs = np.linspace(0.18, 0.82, 4)
    for i in range(3):                                                                 # half-height screen walls between columns
        S(cv, rect(xs[i], 0.66, xs[i + 1], 0.80), vgrad(stone, darken(stone, 0.18), 0.66, 0.80), bv=0.006, gl=0.2, sh=0.25)
        D(cv, rect(xs[i] + 0.03, 0.69, xs[i + 1] - 0.03, 0.77), darken(stone, 0.12))
    for x in xs:
        bes_column(cv, x, 0.44, 0.80, 0.07, stone)
    S(cv, rect(0.10, 0.34, 0.90, 0.42), vgrad(lighten(stone, 0.1), darken(stone, 0.1), 0.34, 0.42), bv=0.008, gl=0.2, sh=0.4)
    S(cv, poly([(0.08, 0.34), (0.92, 0.34), (0.90, 0.29), (0.10, 0.29)]), lighten(stone, 0.12), bv=0.008, gl=0.3, sh=0.3)
    D(cv, union(ell(0.50, 0.38, 0.04, 0.022), rect(0.40, 0.375, 0.60, 0.385)), '#c89a3a')   # the winged sun disc


@building('medieval', 'town', tod='dusk')
def hz_foundling_wheel(cv):
    stone = '#a8a294'
    S(cv, rect(xl(0.1), 0.08, xr(0.1), 0.92), vgrad(lighten(stone, 0.06), darken(stone, 0.22), 0.0, 0.92), bv=0.006, sh=0, ol=0.3)
    cv.over(darken(stone, 0.3), lines([((0, y), (1, y)) for y in np.arange(0.12, 0.92, 0.08)] +
                                      [((x + (0.06 if int(y * 12.5) % 2 else 0), y), (x + (0.06 if int(y * 12.5) % 2 else 0), y + 0.08)) for y in np.arange(0.12, 0.92, 0.08) for x in np.arange(0.0, 1.0, 0.12)],
                                      mw(0.006, 0.0025)) * 0.35)
    # the arched niche and the wooden turning drum with its open side
    ni = union(rect(0.18, 0.38, 0.70, 0.84), ell(0.44, 0.38, 0.26, 0.18))
    S(cv, ring(0.44, 0.38, 0.28, 0.20, mw(0.04, 0.016)) * band(-9, 0.40), lighten(stone, 0.12), bv=0.01, gl=0.3, sh=0.3)
    D(cv, ni, '#1a1612', depth=-1)
    S(cv, union(rect(0.24, 0.36, 0.64, 0.80), ell(0.44, 0.36, 0.20, 0.05), ell(0.44, 0.80, 0.20, 0.05)), hgrad('#9a6a3a', '#4a2a14', 0.24, 0.64), bv=0.02, gl=0.4, sh=0.4)
    cv.over('#3a2010', lines([((x, 0.36), (x, 0.82)) for x in (0.30, 0.38, 0.50, 0.58)], mw(0.006, 0.0025)) * 0.5)
    D(cv, union(rect(0.32, 0.48, 0.56, 0.72), ell(0.44, 0.48, 0.12, 0.04)), '#140c06', depth=-1)
    S(cv, rect(0.32, 0.68, 0.56, 0.72), '#e8e0cc', bv=0.004, gl=0.3, sh=0.1)          # a folded blanket on the shelf
    S(cv, rect(0.12, 0.84, 0.76, 0.88), lighten(stone, 0.1), bv=0.006, sh=0.3)
    # the small brass bell on its bracket, a pull cord
    thin(cv, union(line([(0.92, 0.36), (0.82, 0.36)], mw(0.014, 0.006)), line([(0.92, 0.46), (0.84, 0.36)], mw(0.01, 0.004))), IRON, sh=0.3)
    handbell(cv, 0.82, 0.44, 0.13)
    thin(cv, line([(0.82, 0.50), (0.82, 0.70)], mw(0.008, 0.003)), '#c8a060', sh=0.1)
    S(cv, ell(0.82, 0.71, 0.014), '#a8281e', bv=0.004, sh=0.1)


def _innocenti_splash(cv):
    """splash: the piazza; nurses in white headcloths carrying swaddled babies, a hooded woman at the basin, guild merchants"""
    for i, (x, d) in enumerate(((-0.20, 1), (-0.10, 1))):
        P = figure(cv, x, 0.97, 0.20, d=d, pose='carry', coat='#3a4a6a', robe='#3a4a6a', hat='coif', hatc='#f6f2ea', skin=SKINS[i])
        swaddled(cv, P['a1'][1][0], P['a1'][1][1] - 0.01, 0.07)
    figure(cv, 0.04, 0.97, 0.20, d=1, pose='stand', coat='#4a3a3a', robe='#4a3a3a', hat='hair', skin=SKINS[1])
    S(cv, ell(0.04, 0.80, 0.025, 0.035), '#4a3a3a', bv=0.006, sh=0.1)                  # the hood
    for i, x in enumerate((1.06, 1.14, 1.21)):
        figure(cv, x, 0.97, 0.20, d=-1, pose='stand' if i else 'offer', coat=('#8a1e2a', '#2a4a2a', '#6a2a5a')[i], robe=('#8a1e2a', '#2a4a2a', '#6a2a5a')[i],
               hat='hair', hatc='#2a1e16', skin=SKINS[i % 3])


@wonder('medieval', 'town', tod='day', people='none', splash=_innocenti_splash, ground='#c8b490')
def hz_ospedale_degli_innocenti(cv):
    serena, plaster = '#8a8e92', '#efe6d4'
    x0, x1 = (0.02, 0.98) if ICON else (XMIN - 0.05, XMAX + 0.05)
    n = 5 if ICON else 13
    bay = (0.96 / 5)
    xs = [0.5 + (i - (n - 1) / 2) * bay for i in range(n)]
    # the upper storey: warm plaster, small pedimented windows over each bay
    S(cv, rect(x0, 0.10, x1, 0.42), vgrad(plaster, darken(plaster, 0.12), 0.10, 0.42), bv=0.008, sh=0.3)
    S(cv, rect(x0, 0.06, x1, 0.11), '#b85a3a', bv=0.006, sh=0.3)
    for x in xs:
        D(cv, rect(x - 0.03, 0.18, x + 0.03, 0.30), '#4a4a50', depth=-1)
        D(cv, poly([(x - 0.045, 0.18), (x, 0.14), (x + 0.045, 0.18)]), serena)
    S(cv, rect(x0, 0.40, x1, 0.44), serena, bv=0.006, gl=0.3, sh=0.3)
    # the loggia: dark depth, round arches on slender grey columns, blue roundels with swaddled infants
    S(cv, rect(x0, 0.44, x1, 0.86), vgrad('#5a5450', '#3a3430', 0.44, 0.86), bv=0.0, sh=0, ol=0.3)
    arc_m = Z()
    for x in xs:
        arc_m = union(arc_m, arc(x, 0.60, bay / 2 - 0.012, bay / 2 - 0.012, 180, 360, mw(0.022, 0.009)))
    wall = sub(rect(x0, 0.44, x1, 0.60), union(*[ell(x, 0.60, bay / 2 - 0.02, bay / 2 - 0.02) for x in xs]))
    S(cv, wall, plaster, bv=0.006, gl=0.15, sh=0.2)
    S(cv, arc_m, serena, bv=0.006, gl=0.3, sh=0.2)
    for x in xs + [xs[-1] + bay]:
        cx_ = x - bay / 2
        S(cv, rect(cx_ - 0.012, 0.60, cx_ + 0.012, 0.86), hgrad(lighten(serena, 0.15), darken(serena, 0.2), cx_ - 0.012, cx_ + 0.012), bv=0.006, gl=0.4, sh=0.3)
        S(cv, rect(cx_ - 0.02, 0.585, cx_ + 0.02, 0.605), serena, bv=0.004, sh=0.2)
        if x0 < cx_ < x1:
            S(cv, ell(cx_, 0.49, 0.032), '#2a5aa8', bv=0.008, gl=0.5, sh=0.2)        # della Robbia roundel
            swaddled(cv, cx_, 0.49, 0.05, ang=90, band_='#2a5aa8', face='#f6f2ea')
    S(cv, rect(x0, 0.86, x1, 0.92), '#b8b0a0', bv=0.006, sh=0.3)                       # the steps
    D(cv, rect(x0, 0.89, x1, 0.895), '#8a8478')


@building('medieval', 'town', tod='day')
def hz_lying_in_hospital(cv):
    brick = '#a84a34'
    b = house(cv, 0.50, 0.88, 0.90, 0.44, wall=brick, roof='hip', roofc='#5a5e66', rh=0.07, courses='brick', windows='none', door=False)
    for r, y in enumerate((0.50, 0.66)):
        for x in np.arange(0.10, 0.92, 0.10):
            if abs(x - 0.50) < 0.06:
                continue
            D(cv, rect(x - 0.025, y, x + 0.025, y + 0.11), '#f4f0e6')
            D(cv, union(rect(x - 0.019, y + 0.006, x + 0.019, y + 0.05), rect(x - 0.019, y + 0.058, x + 0.019, y + 0.104)), '#2a3040')
    # the stone door case with a pediment, a carved cradle in the tympanum
    S(cv, rect(0.42, 0.56, 0.58, 0.88), '#ece6d8', bv=0.008, gl=0.3, sh=0.35)
    D(cv, union(rect(0.46, 0.66, 0.54, 0.88), ell(0.50, 0.66, 0.04)), '#2a2a34', depth=-1)
    S(cv, poly([(0.38, 0.57), (0.50, 0.44), (0.62, 0.57)]), '#f4f0e6', bv=0.008, gl=0.3, sh=0.35)
    D(cv, union(ell(0.50, 0.535, 0.04, 0.018) * band(0.53, 9), rect(0.46, 0.515, 0.47, 0.54), ell(0.475, 0.51, 0.015, 0.012)), '#a89a80')   # the cradle
    D(cv, union(arc(0.50, 0.555, 0.04, 0.012, 0, 180, mw(0.006, 0.0025))), '#a89a80')


def _rotunda_splash(cv):
    """splash: pleasure gardens at dusk with lanterns among trees, ladies and gentlemen strolling"""
    for x in (-0.20, -0.08, 1.10, 1.22):
        K.tree(cv, x, 0.86, 0.28, kind='round', leaf='#2a4a2a')
    for (x, y) in ((-0.22, 0.62), (-0.12, 0.66), (-0.04, 0.60), (1.04, 0.62), (1.16, 0.66)):
        glowdot(cv, x, y, 0.010, '#ffcc66', 1.0)
    for i, (x, hat, robe) in enumerate(((-0.18, 'tricorn', None), (-0.12, 'bonnet', '#8a3a5a'), (1.06, 'wig', None), (1.12, 'bonnet', '#3a5a7a'))):
        figure(cv, x, 0.96, 0.17, d=1 if x < 0.5 else -1, pose='walk', coat='#2a2a3a' if robe is None else robe, robe=robe, legs='#2a2a30', hat=hat,
               hatc='#e8e4dc' if hat == 'wig' else None, skin=SKINS[i % 2])


@wonder('medieval', 'town', tod='dusk', people='none', splash=_rotunda_splash)
def hz_rotunda_hospital(cv):
    grey, cream = '#a8a49c', '#e8dcc0'
    # the round domed assembly hall on the right, its windows lit for a concert
    S(cv, rect(0.66, 0.52, 0.98, 0.86), vgrad(cream, darken(cream, 0.2), 0.52, 0.86), bv=0.012, gl=0.2, sh=0.4)
    S(cv, ell(0.82, 0.52, 0.17, 0.09) * band(-9, 0.53), rgrad(0.78, 0.46, 0.2, '#8ac8a8', '#3a7a64'), bv=0.02, gl=0.5, sh=0.3)
    arch_windows(cv, 0.68, 0.96, 0.58, 0.80, 3, '#ffd070', glow='#ffaa40', w=0.5)
    # the long Palladian front: a pedimented centre on columns, a small cupola tower
    S(cv, rect(0.02, 0.48, 0.66, 0.86), vgrad(lighten(grey, 0.06), darken(grey, 0.2), 0.48, 0.86), bv=0.01, gl=0.2, sh=0.45)
    for x in np.arange(0.06, 0.64, 0.07):
        if 0.24 < x < 0.44:
            continue
        D(cv, rect(x, 0.56, x + 0.03, 0.66), '#ffd890' if (int(x * 100) % 3 == 0) else '#2a3040', depth=-1)
        D(cv, rect(x, 0.72, x + 0.03, 0.80), '#2a3040', depth=-1)
    S(cv, rect(0.22, 0.44, 0.46, 0.86), vgrad(cream, darken(cream, 0.15), 0.44, 0.86), bv=0.01, gl=0.2, sh=0.35)
    for x in (0.25, 0.30, 0.38, 0.43):
        S(cv, rect(x - 0.012, 0.50, x + 0.012, 0.86), lighten(cream, 0.08), bv=0.006, gl=0.4, sh=0.25)
    S(cv, poly([(0.20, 0.45), (0.34, 0.36), (0.48, 0.45)]), lighten(cream, 0.05), bv=0.008, gl=0.3, sh=0.35)
    S(cv, rect(0.30, 0.22, 0.38, 0.37), cream, bv=0.008, gl=0.2, sh=0.35)
    D(cv, union(rect(0.325, 0.26, 0.355, 0.33), ell(0.34, 0.26, 0.015)), '#2a3040', depth=-1)
    S(cv, ell(0.34, 0.22, 0.05, 0.05) * band(-9, 0.225), '#4a8a70', bv=0.012, gl=0.5, sh=0.3)
    S(cv, line([(0.34, 0.17), (0.34, 0.12)], mw(0.01, 0.004)), GOLD, bv=0.003, gl=0.7, sh=0.1)
    D(cv, union(rect(0.315, 0.74, 0.365, 0.86), ell(0.34, 0.74, 0.025)), '#2a2420', depth=-1)
    if not ICON:                                                                       # a nurse at a lit ward window
        D(cv, rect(0.13, 0.555, 0.17, 0.665), '#ffd890', depth=-1)
        cv.over('#f2eee4', union(ell(0.15, 0.60, 0.010, 0.012), rect(0.138, 0.615, 0.162, 0.665)))


@building('industrial', 'interior')
def hz_juvenile_court(cv):
    oak = '#7a5030'
    cv.over('#2a4a3a', rect(0.30, 0.04, 0.70, 0.40) * 0.8)                              # a green cloth hanging behind the bench
    # the small judge's bench, a panelled front
    S(cv, rect(0.10, 0.36, 0.90, 0.64), vgrad(lighten(oak, 0.1), darken(oak, 0.2), 0.36, 0.64), bv=0.012, gl=0.25, sh=0.45)
    S(cv, rect(0.08, 0.33, 0.92, 0.37), lighten(oak, 0.15), bv=0.006, gl=0.3, sh=0.3)
    for x in (0.16, 0.42, 0.68):
        D(cv, rect(x, 0.42, x + 0.16, 0.58), darken(oak, 0.12), depth=-0.5)
    S(cv, rect(0.70, 0.26, 0.74, 0.33), BRASS, bv=0.004, gl=0.7, sh=0.2)              # a brass inkstand
    S(cv, ell(0.72, 0.25, 0.03, 0.012), BRASS, bv=0.004, gl=0.7, sh=0.1)
    # the low chair before it, and a child's pair of shoes beside the chair
    S(cv, rect(0.34, 0.60, 0.40, 0.76), darken(oak, 0.1), bv=0.006, sh=0.3)
    S(cv, rect(0.32, 0.74, 0.58, 0.78), oak, bv=0.008, gl=0.3, sh=0.35)
    for x in (0.34, 0.56):
        S(cv, rect(x - 0.012, 0.78, x + 0.012, 0.90), darken(oak, 0.15), bv=0.004, sh=0.3)
    for x in (0.70, 0.80):
        S(cv, union(ell(x, 0.89, 0.045, 0.022), rect(x - 0.045, 0.86, x + 0.0, 0.89), ell(x - 0.02, 0.86, 0.025, 0.02)), '#3a2418', bv=0.008, gl=0.5, sh=0.35)
        D(cv, ell(x - 0.02, 0.86, 0.015, 0.008), '#1a0e08')


def _korczak_court(cv):
    """splash: in the courtyard children sit in a circle on benches holding their meeting, one standing to speak;
    the doctor (bald, spectacles, plain coat) and a teacher listen at the side"""
    S(cv, rect(XMIN - 0.1, 0.80, XMAX + 0.1, 1.02), vgrad('#b8a888', '#8a7a5a', 0.8, 1.0), bv=0.0, sh=0, ol=0)
    for x in (-0.22, 1.20):
        K.tree(cv, x, 0.86, 0.34, kind='round', leaf='#3a7a3a')
    coats = ('#3a5a8a', '#8a3a3a', '#4a7a4a', '#c89a3a', '#5a4a6a', '#2a4a6a')
    for i, x in enumerate((-0.18, -0.10, -0.02, 0.96, 1.03)):
        figure(cv, x, 0.96, 0.13, d=1 if x < 0.5 else -1, pose='sit', coat=coats[i], legs='#2a2a30', hat='hair', hatc=('#6a4a2a', '#2a1e16', '#c8a060')[i % 3], skin=SKINS[i % 3])
    figure(cv, 0.08, 0.98, 0.16, d=1, pose='raise1', coat=coats[5], legs='#2a2a30', hat='hair', hatc='#8a6a3a')
    P = figure(cv, 1.12, 0.96, 0.22, d=-1, pose='stand', coat='#5a5a52', legs='#3a3a36', hat='none', skin=SKINS[0])
    hx, hy = P['h']
    cv.over('#2a2a2a', union(ring(hx - 0.008, hy, 0.006, 0.006, 0.0025), ring(hx - 0.022, hy, 0.006, 0.006, 0.0025)))
    figure(cv, 1.18, 0.96, 0.20, d=-1, pose='stand', coat='#3a3a4a', robe='#3a3a4a', hat='bun', skin=SKINS[0])


@wonder('industrial', 'town', tod='day', people='none', splash=_korczak_court)
def hz_dom_sierot(cv):
    white = '#f4f2ec'
    S(cv, rect(0.12, 0.12, 0.88, 0.86), vgrad(white, darken(white, 0.12), 0.12, 0.86), bv=0.012, gl=0.2, sh=0.45)
    S(cv, rect(0.10, 0.08, 0.90, 0.13), '#b85a3a', bv=0.006, sh=0.3)
    drawings = {(0, 1): '#e8c040', (1, 3): '#e86a4a', (2, 0): '#4aa0e8', (2, 2): '#e8c040', (3, 3): '#6ac04a'}
    for r, y in enumerate((0.16, 0.34, 0.52, 0.68)):
        for c, x in enumerate((0.20, 0.36, 0.52, 0.68)):
            D(cv, rect(x, y, x + 0.10, y + 0.13), '#3a4a5a', depth=-1)
            D(cv, rect(x + 0.048, y, x + 0.052, y + 0.13), white)
            if (r, c) in drawings:                                                     # a child's drawing in the window: a sun, a house
                cv.over('#fbfaf2', rect(x + 0.01, y + 0.02, x + 0.045, y + 0.08))
                S(cv, ell(x + 0.0275, y + 0.045, 0.012), drawings[(r, c)], bv=0.003, gl=0.2, sh=0, ol=0.3)
    D(cv, rect(0.44, 0.74, 0.56, 0.86), '#5a3a2a', depth=-1)
    S(cv, rect(0.40, 0.84, 0.60, 0.88), '#c8c4bc', bv=0.004, sh=0.3)
    for x in (0.06, 0.94):
        K.tree(cv, x, 0.88, 0.28, kind='round', leaf='#4a8a3a')


def child_relief_emblem(cv, cx, cy, r):
    """a mother bending over a child inside a ring of small linked hands: white figures on deep blue, the ring red
    (never a cross: no protected emblem)"""
    S(cv, ell(cx, cy, r), rgrad(cx - r * 0.3, cy - r * 0.3, r * 1.6, '#3a5ab8', '#142a6a'), bv=r * 0.08, gl=0.4, sh=0.45)
    for a in np.arange(0, 360, 30):                                                     # the ring of linked hands
        hx, hy = cx + r * 0.80 * math.cos(math.radians(a)), cy + r * 0.80 * math.sin(math.radians(a))
        S(cv, ell(hx, hy, r * 0.11, r * 0.08), '#c8302e', bv=r * 0.03, gl=0.4, sh=0.1, ol=0.4)
    S(cv, ring(cx, cy, r * 0.80, r * 0.80, r * 0.05), '#c8302e', bv=r * 0.02, gl=0.3, sh=0, ol=0.3)
    # the mother: a curved robed figure bending over; the child: a small round figure reaching up
    w = '#fbfaf4'
    robe = poly([(cx - r * 0.46, cy + r * 0.52), (cx - r * 0.36, cy + r * 0.0), (cx - r * 0.22, cy - r * 0.24), (cx - r * 0.02, cy - r * 0.30),
                 (cx + r * 0.10, cy - r * 0.16), (cx - r * 0.02, cy + r * 0.10), (cx - r * 0.04, cy + r * 0.52)])
    S(cv, union(robe, ell(cx + r * 0.08, cy - r * 0.40, r * 0.13)), w, bv=r * 0.06, gl=0.3, sh=0.25)
    S(cv, taper([(cx + r * 0.04, cy - r * 0.18), (cx + r * 0.18, cy - r * 0.02), (cx + r * 0.22, cy + r * 0.10)], r * 0.09, r * 0.07), w, bv=r * 0.03, gl=0.3, sh=0.15)
    S(cv, union(ell(cx + r * 0.26, cy + r * 0.12, r * 0.10), poly([(cx + r * 0.14, cy + r * 0.52), (cx + r * 0.18, cy + r * 0.22), (cx + r * 0.34, cy + r * 0.22), (cx + r * 0.38, cy + r * 0.52)])),
      w, bv=r * 0.05, gl=0.3, sh=0.25)


def _geneva_quay(cv):
    """splash (painted over the whole picture): Geneva 1924 - the lake, snowy peaks, a stone hall, delegates with printed
    sheets on its steps, relief workers loading crates of milk tins and blankets onto a lake steamer"""
    cv.fill(vgrad('#a8c8e8', '#e8eef4', 0.0, 0.46))
    K.mountains(cv, 0.48, '#a8b4c8', n=6, height=0.18)
    cv.over(vgrad('#5a8ab8', '#2a5a8a', 0.46, 0.80), band(0.46, 0.80))
    S(cv, rect(XMIN - 0.1, 0.78, XMAX + 0.1, 1.02), vgrad('#b8b0a0', '#8a8478', 0.78, 1.0), bv=0.006, sh=0.3)
    ship(cv, 0.86, 0.76, 0.46, kind='steamer', d=-1, hull='#1e1e24', trim='#c8302a', upper='#f2efe8', funnel='#e8c040')
    for i, x in enumerate((0.66, 0.72, 0.70)):
        S(cv, rect(x - 0.03, 0.84 - 0.05 * (i // 2), x + 0.03, 0.89 - 0.05 * (i // 2)), '#b08a5a', bv=0.006, gl=0.2, sh=0.35)
    for i, x in enumerate((0.56, 0.78)):
        figure(cv, x, 0.96, 0.20, d=1 if i else -1, pose='carry', coat='#5a5a4a', legs='#3a3430', hat='cap')
    # the lakeside hall on the left with delegates on its steps
    S(cv, rect(XMIN - 0.05, 0.30, 0.40, 0.84), vgrad('#e0d8c8', '#a8a090', 0.30, 0.84), bv=0.01, gl=0.2, sh=0.4)
    S(cv, poly([(XMIN - 0.06, 0.31), (0.08, 0.22), (0.41, 0.31)]), '#d0c8b8', bv=0.008, sh=0.3)
    for x in np.arange(XMIN + 0.02, 0.40, 0.07):
        S(cv, rect(x, 0.36, x + 0.025, 0.80), '#f0e8d8', bv=0.006, gl=0.3, sh=0.25)
    for i, x in enumerate((0.0, 0.08, 0.16, 0.26, 0.34)):
        P = figure(cv, x, 0.96, 0.20, d=1, pose='hold' if i % 2 == 0 else 'walk', coat='#1e1e24' if i != 3 else '#4a2a3a', robe='#4a2a3a' if i == 3 else None,
                   legs='#2a2a30', hat='bowler' if i % 2 else ('bonnet' if i == 3 else 'hair'), skin=SKINS[i % 2])
        if i % 2 == 0:
            S(cv, rect(P['a1'][1][0], P['a1'][1][1] - 0.03, P['a1'][1][0] + 0.025, P['a1'][1][1]), '#fbfaf2', bv=0.002, sh=0.1)
    child_relief_emblem(cv, 0.08, 0.27, 0.035)


@wonder('industrial', 'interior', national=True, people='none', splash=None)
def hz_capstone_cradle(cv):
    if ICON:
        cv.fill(rgrad(0.5, 0.45, 0.75, '#e8eef8', '#9aaac8'))
        child_relief_emblem(cv, 0.50, 0.50, 0.38)
    else:
        _geneva_quay(cv)


@building('atomic', 'town', tod='day')
def hz_family_planning_clinic(cv):
    mint = '#bfe4d0'
    S(cv, rect(xl(0.1), 0.06, xr(0.1), 0.86), vgrad('#f2f4f0', '#c8ccc6', 0.06, 0.86), bv=0.006, sh=0, ol=0.3)
    S(cv, rect(0.06, 0.12, 0.94, 0.30), mint, bv=0.01, gl=0.3, sh=0.3)                   # the fascia
    S(cv, rrect(0.42, 0.14, 0.58, 0.28, 0.03), '#2a8a5a', bv=0.008, gl=0.4, sh=0.2)        # the sign: a family, not a cross
    for (x, y, s) in ((0.47, 0.21, 0.028), (0.53, 0.225, 0.02)):
        S(cv, union(ell(x, y - s * 0.9, s * 0.45), poly([(x - s * 0.6, y + s * 1.6), (x - s * 0.5, y - s * 0.3), (x + s * 0.5, y - s * 0.3), (x + s * 0.6, y + s * 1.6)])), '#ffffff', bv=0.003, gl=0.2, sh=0, ol=0.2)
    S(cv, rect(0.30, 0.34, 0.70, 0.86), '#7a5a3a', bv=0.01, gl=0.3, sh=0.3)
    D(cv, rect(0.34, 0.38, 0.66, 0.84), vgrad('#cfe8f0', '#7aa8b8', 0.38, 0.84), gl=0.8)
    D(cv, rect(0.495, 0.38, 0.505, 0.84), '#7a5a3a')
    for x in (0.08, 0.78):
        D(cv, rect(x, 0.38, x + 0.14, 0.62), '#9ac8d8', gl=0.8)
    S(cv, rect(0.20, 0.86, 0.80, 0.92), '#d8d4cc', bv=0.006, sh=0.3)                       # the step
    # a mother on the step holding a toddler by the hand
    P = figure(cv, 0.40, 0.90, 0.46, d=1, pose='hold', coat='#c86a4a', robe='#c86a4a', hat='hair', hatc='#4a2a1a', skin=SKINS[2])
    figure(cv, 0.60, 0.90, 0.24, d=-1, pose='raise1', coat='#e8c040', legs='#3a5a8a', hat='hair', hatc='#4a2a1a', skin=SKINS[2])


@building('information', 'lab')
def hz_geriatric_ward(cv):
    cv.add('#fff4c0', blur(rect(0.60, 0.04, 0.96, 0.50), 0.03) * 0.5)
    S(cv, rect(0.62, 0.06, 0.94, 0.46), '#f4f8fc', bv=0.008, sh=0.2)                     # a bright window
    cv.over('#cfe6f8', rect(0.64, 0.08, 0.92, 0.44))
    cv.over('#ffffff', lines([((0.78, 0.08), (0.78, 0.44)), ((0.64, 0.26), (0.92, 0.26))], mw(0.01, 0.004)))
    # the parallel bars
    for y in (0.56, 0.60):
        S(cv, line([(0.06, y), (0.94, y + 0.03)], mw(0.016, 0.006)), '#c8ccd2', bv=0.004, gl=0.8, sh=0.3)
    for x in (0.10, 0.50, 0.90):
        S(cv, rect(x - 0.01, 0.58, x + 0.01, 0.90), '#9aa0aa', bv=0.004, gl=0.6, sh=0.3)
    # an old woman walking between the bars, a nurse beside her
    figure(cv, 0.40, 0.92, 0.50, d=1, pose='hold', coat='#e8a8b8', robe='#8aa8d8', hat='bun', hatc='#e8e8e4', skin=SKINS[0])
    figure(cv, 0.66, 0.92, 0.52, d=-1, pose='offer', coat='#4a8ac8', legs='#4a8ac8', hat='hair', hatc='#3a2a1e', skin=SKINS[3])


@building('transhuman', 'space')
def hz_spaceborn_creche(cv):
    # a curved bright playroom: the floor rises at both ends (the rim), a long window full of stars
    cv.fill(vgrad('#fbf2e4', '#e8d8c0', 0.0, 1.0))
    win = poly([(0.0, 0.10), (1.0, 0.10), (1.0, 0.36), (0.5, 0.40), (0.0, 0.36)])
    cv.over('#0a1030', win)
    K.stars(cv, 30, region=lambda x, y: 0.10 < y < 0.36)
    K.planet(cv, 0.84, 0.24, 0.06, 'earth')
    cv.over('#c8b8a0', lines([((x, 0.10), (x, 0.40)) for x in (0.25, 0.5, 0.75)], mw(0.01, 0.004)))
    floor = sub(band(0.60, 1.1), ell(0.5, 0.40, 0.75, 0.30))
    S(cv, floor, vgrad('#f0a860', '#c87a3a', 0.6, 1.0), bv=0.01, gl=0.2, sh=0, ol=0.3)
    # the soft climbing frame: padded rounded bars in orange and white
    fr = union(arc(0.50, 0.86, 0.30, 0.30, 180, 360, mw(0.04, 0.016)), arc(0.50, 0.86, 0.18, 0.18, 180, 360, mw(0.04, 0.016)),
               line([(0.22, 0.68), (0.78, 0.68)], mw(0.03, 0.012)))
    S(cv, fr, '#ffffff', bv=0.016, gl=0.4, sh=0.4)
    for i, (x, y, pose, c) in enumerate(((0.32, 0.68, 'raise1', '#3a8ac8'), (0.62, 0.68, 'stand', '#e84a4a'), (0.50, 0.92, 'walk', '#5ab04a'))):
        figure(cv, x, y, 0.20, d=1 if i % 2 == 0 else -1, pose=pose, coat=c, legs='#3a3a5a', hat='hair', hatc=('#2a1e16', '#c8a060', '#6a4a2a')[i], skin=SKINS[i * 2 % 5])


@building('transhuman', 'lab')
def hz_habitat_gamete_bank(cv):
    cv.mul(band(-1, 2), 0.7)
    # a shielded steel rack, a row of frosted cylindrical cryogenic vials, cold vapour rising
    S(cv, rect(0.06, 0.20, 0.94, 0.86), vgrad('#7a828c', '#3a4048', 0.20, 0.86), bv=0.016, gl=0.5, sh=0.45)
    D(cv, rect(0.10, 0.26, 0.90, 0.80), '#1a2028', depth=-1)
    for i, x in enumerate(np.linspace(0.18, 0.82, 5)):
        S(cv, union(rect(x - 0.05, 0.36, x + 0.05, 0.78), ell(x, 0.36, 0.05, 0.016), ell(x, 0.78, 0.05, 0.016)), hgrad('#f4fbff', '#8ab8d8', x - 0.05, x + 0.05),
          bv=0.02, gl=0.8, sh=0.3, ol=0.45)
        cv.over('#ffffff', rect(x - 0.04, 0.40, x + 0.04, 0.74) * noise(cv.rng, 30, 2) * 0.4)
        S(cv, union(rect(x - 0.055, 0.30, x + 0.055, 0.36), ell(x, 0.30, 0.055, 0.016)), '#4ab0e8' if i % 2 else '#e8e8ec', bv=0.008, gl=0.6, sh=0.2)
    cv.add('#bfe8ff', blur(union(*[ell(0.3 + 0.2 * k, 0.16 - 0.04 * (k % 2), 0.12, 0.06) for k in range(3)]), 0.04) * 0.5)
    cv.add('#bfe8ff', blur(band(0.24, 0.32), 0.03) * 0.25)


@unit('night', 'renaissance', tod='night')
def hz_accoucheurs(cv):
    # the doorstep of a poor brick house at night
    S(cv, rect(0.56, 0.10, 1.02, 0.92), vgrad('#5a2a20', '#2a140e', 0.1, 0.92), bv=0.006, sh=0.3)
    cv.over('#1a0a06', lines([((0.56, y), (1.02, y)) for y in np.arange(0.12, 0.92, 0.03)], mw(0.006, 0.0025)) * 0.4)
    D(cv, rect(0.66, 0.34, 0.86, 0.80), '#1a120c', depth=-1)
    cv.add('#ffb050', blur(rect(0.70, 0.38, 0.84, 0.80), 0.04) * 0.25)
    for i in range(3):
        S(cv, rect(0.46 + i * 0.06, 0.80 + i * 0.04, 1.02, 0.84 + i * 0.04), '#6a645a', bv=0.004, sh=0.3)
    # the accoucheur: powdered wig, dark coat, a leather instrument bag, a lantern held out
    P = figure(cv, 0.36, 0.94, 0.66, d=1, pose='walk', coat='#1e2a4a', legs='#1a1a22', hat='wig', hatc='#e8e4dc', skin=SKINS[0])
    hx, hy = P['a2'][1]
    S(cv, union(rrect(hx - 0.06, hy, hx + 0.06, hy + 0.08, 0.015), arc(hx, hy, 0.03, 0.025, 180, 360, mw(0.012, 0.005))), '#5a3418', bv=0.01, gl=0.4, sh=0.35)
    lx, ly = P['a1'][1]
    thin(cv, line([(lx, ly), (lx, ly + 0.03)], mw(0.008, 0.003)), '#2a2a2a')
    S(cv, rrect(lx - 0.03, ly + 0.03, lx + 0.03, ly + 0.10, 0.01), '#ffd070', bv=0.008, gl=0.6, sh=0.2, ol=0.6)
    cv.glow(ell(lx, ly + 0.065, 0.03), '#ffb040', 0.08, 1.0)
    cv.add('#ffb050', blur(ell(lx, ly + 0.1, 0.25, 0.2), 0.06) * 0.25)


@unit('interior', 'industrial')
def hz_health_visitors(cv):
    cv.add('#ff9a3a', blur(ell(0.90, 0.60, 0.3, 0.4), 0.08) * 0.35)                     # firelight from the range
    S(cv, rect(0.80, 0.30, 1.02, 0.80), '#2a2420', bv=0.008, sh=0.3)
    cv.over('#ff9a3a', rect(0.84, 0.56, 0.98, 0.70))
    # the small scale on the floor, a swaddled baby in its pan
    S(cv, rect(0.48, 0.78, 0.74, 0.86), '#4a4a52', bv=0.008, gl=0.5, sh=0.4)
    S(cv, union(ell(0.61, 0.76, 0.16, 0.04), rect(0.47, 0.72, 0.75, 0.76)), '#c8ccd2', bv=0.012, gl=0.7, sh=0.3)
    swaddled(cv, 0.61, 0.70, 0.24, cloth='#fbfaf4', band_='#e8b0b8')
    S(cv, ell(0.72, 0.82, 0.03), '#f4f2ea', bv=0.006, gl=0.5, sh=0.1)
    # the health visitor kneeling: long dark coat, plain hat, her black bag beside her
    figure(cv, 0.30, 0.92, 0.70, d=1, pose='kneel', coat='#1e2438', legs='#1e2438', hat='bonnet', hatc='#1a1a22', skin=SKINS[0])
    S(cv, union(rrect(0.04, 0.80, 0.18, 0.90, 0.02), arc(0.11, 0.80, 0.04, 0.03, 180, 360, mw(0.012, 0.005))), '#141418', bv=0.01, gl=0.5, sh=0.35)
    # the mother watching from the right edge
    busts(cv, [0.92], 0.60, 0.20, ['#8a5a4a'], hats=('coif',))


if __name__ == '__main__':
    run('icons_r11_rd', ICONS, 'r11_rd', procs=4)
