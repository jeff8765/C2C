"""Round 11 "Grandeur" - thread RR "the Gear": 16 ids (9 buildings, 4 World Wonders, 1 capstone National Wonder,
2 unit buttons), icon + splash from one scene each.  Painter r11-art-b5, 2026-11-28.  Requests: staging/RR/art_RR.tsv.

    python icons_r11_rr.py [ids] [--procs 4]                        -> art/out/r11_rr/ icons, sheets, lint
    $env:PAINT_MODE='splash'; python icons_r11_rr.py; Remove-Item Env:PAINT_MODE

From Philo's singing bird and al-Jazari's elephant to numerical control and robot swarms: every picture shows the
mechanism itself.  Screens carry bars and dots, never digits."""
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
    'write': dict(h=(0.06, 0.74), n=(0.02, 0.63), p=(-0.02, 0.32), l1=[(0.20, 0.32), (0.20, 0.0)], l2=[(0.17, 0.31), (0.15, 0.0)],
                  a1=[(0.10, 0.50), (0.22, 0.56)], a2=[(0.08, 0.48), (0.20, 0.44)]),
    'work': dict(h=(0.10, 0.80), n=(0.07, 0.70), p=(-0.02, 0.44), l1=[(0.10, 0.24), (0.14, 0.0)], l2=[(-0.04, 0.23), (-0.08, 0.0)],
                 a1=[(0.16, 0.54), (0.28, 0.46)], a2=[(0.12, 0.54), (0.24, 0.42)]),
    'point': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                  a1=[(0.16, 0.76), (0.32, 0.84)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
    'drum': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.06, 0.24), (0.10, 0.0)], l2=[(-0.04, 0.24), (-0.08, 0.0)],
                 a1=[(0.12, 0.84), (0.10, 1.00)], a2=[(0.08, 0.62), (0.16, 0.56)]),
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
    seat = isinstance(pose, str) and pose in ('sit', 'write')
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


def truss(cv, p0, p1, w, col='#9aa2ac', lw=None, n=None):
    """an open lattice girder from p0 to p1, width w (from icons_r11_ph)"""
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0) or 1.0
    nx, ny = -(y1 - y0) / L * w / 2, (x1 - x0) / L * w / 2
    n = n or max(2, int(L / max(w, 0.01)))
    segs = [((x0 + nx, y0 + ny), (x1 + nx, y1 + ny)), ((x0 - nx, y0 - ny), (x1 - nx, y1 - ny))]
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        a = (x0 + (x1 - x0) * t0 + (nx if i % 2 else -nx), y0 + (y1 - y0) * t0 + (ny if i % 2 else -ny))
        b = (x0 + (x1 - x0) * t1 + (-nx if i % 2 else nx), y0 + (y1 - y0) * t1 + (-ny if i % 2 else ny))
        segs.append((a, b))
    thin(cv, lines(segs, lw or mw(0.012, 0.004)), col, sh=0.25, ol=0.5)


def spiderbot(cv, x, y, s, ang=0, body='#e0b040', leg='#c8ccd2', carry=None):
    """a small six-legged space robot (gold-foil body, thin silver legs); carry = colour of a strut it holds"""
    for k in range(6):
        a = math.radians(ang + 30 + k * 60)
        kx, ky = x + math.cos(a) * s * 0.5, y + math.sin(a) * s * 0.36
        fx, fy = x + math.cos(a) * s * 0.85, y + math.sin(a) * s * 0.62 + s * 0.12
        thin(cv, line([(x, y), (kx, ky - s * 0.12), (fx, fy)], max(s * 0.06, mw(0.007, 0.0025))), leg, sh=0.1, ol=0.4)
    if carry:
        a = math.radians(ang)
        thin(cv, line([(x - math.cos(a) * s * 0.9, y - math.sin(a) * s * 0.9 - s * 0.2), (x + math.cos(a) * s * 0.9, y + math.sin(a) * s * 0.9 - s * 0.2)],
                      max(s * 0.12, mw(0.01, 0.004))), carry, sh=0.15)
    S(cv, ell(x, y, s * 0.32, s * 0.24), rgrad(x - s * 0.1, y - s * 0.1, s * 0.4, '#fff0a0', body), bv=s * 0.1, gl=0.8, sh=0.25)
    glowdot(cv, x + s * 0.12, y - s * 0.04, max(s * 0.05, 0.004), '#7affd0', 0.8)


def kilobot(cv, x, y, s, light='#4aff7a', top=True):
    """a coin-sized round robot from above: a pale disc, its battery, one coloured light"""
    S(cv, ell(x, y, s), '#e8d88a' if top else '#d8d8d0', bv=s * 0.35, gl=0.5, sh=0.3, ol=0.5)
    cv.over(darken(light, 0.2), ell(x + s * 0.25, y - s * 0.2, s * 0.32))
    cv.add(light, ell(x + s * 0.25, y - s * 0.2, s * 0.22) * 0.9)
    if ICON:
        cv.glow(ell(x + s * 0.25, y - s * 0.2, s * 0.25), light, s * 1.6, 0.5)


def bird(cv, x, y, s, col=GOLD, d=1, beak_open=True):
    """a small songbird in profile (perched); s = body length"""
    S(cv, poly([(x - d * s * 0.30, y), (x - d * s * 0.62, y + s * 0.10), (x - d * s * 0.58, y + s * 0.20), (x - d * s * 0.22, y + s * 0.12)]), darken(col, 0.15), bv=s * 0.05, gl=0.5, sh=0.2)
    S(cv, ell(x, y, s * 0.34, s * 0.20), col, bv=s * 0.08, gl=0.8, sh=0.3)
    S(cv, ell(x + d * s * 0.30, y - s * 0.16, s * 0.15), col, bv=s * 0.06, gl=0.8, sh=0.2)
    S(cv, poly([(x + d * s * 0.42, y - s * 0.19), (x + d * s * 0.62, y - s * 0.21 - (s * 0.06 if beak_open else 0)), (x + d * s * 0.44, y - s * 0.14)]), darken(col, 0.3), bv=0.003, sh=0)
    if beak_open:
        S(cv, poly([(x + d * s * 0.42, y - s * 0.14), (x + d * s * 0.60, y - s * 0.10), (x + d * s * 0.44, y - s * 0.11)]), darken(col, 0.3), bv=0.003, sh=0)
    D(cv, ell(x + d * s * 0.34, y - s * 0.19, s * 0.03), '#1a1a1a')
    D(cv, ell(x - d * s * 0.04, y - s * 0.02, s * 0.2, s * 0.1), darken(col, 0.2))
    thin(cv, lines([((x - s * 0.04, y + s * 0.16), (x - s * 0.06, y + s * 0.32)), ((x + s * 0.06, y + s * 0.16), (x + s * 0.06, y + s * 0.32))], max(s * 0.04, mw(0.006, 0.002))), darken(col, 0.4), sh=0)


def dividers(cv, cx, cy, s, ang=0, col='#d8dce2'):
    """a pair of engineer's dividers, hinge at the top"""
    for k in (-1, 1):
        a = math.radians(-90 + ang + k * 16)
        tip = (cx + math.cos(a + math.pi) * s * 0.5 * 0 + k * s * 0.14 * math.cos(math.radians(ang)), cy + s * 0.5)
        S(cv, taper([(cx, cy - s * 0.42), (cx + k * s * 0.17, cy + s * 0.48)], s * 0.07, s * 0.02), col, bv=0.006, gl=0.8, sh=0.3)
    S(cv, ell(cx, cy - s * 0.42, s * 0.07), BRASS, bv=0.008, gl=0.8, sh=0.2)
    S(cv, union(rect(cx - s * 0.02, cy - s * 0.58, cx + s * 0.02, cy - s * 0.46)), BRASS, bv=0.004, gl=0.6, sh=0.1)


def tubes_cabinet(cv, x0, y0, x1, y1, rows=5, cols=6):
    """a grey relay rack full of glowing vacuum tubes"""
    S(cv, rect(x0, y0, x1, y1), vgrad('#7a7e86', '#4a4e56', y0, y1), bv=0.012, gl=0.4, sh=0.45)
    for r in range(rows):
        yy = y0 + (y1 - y0) * (r + 0.6) / (rows + 0.2)
        D(cv, rect(x0 + 0.01, yy + 0.004, x1 - 0.01, yy + 0.014), '#3a3e46')
        for c in range(cols):
            xx = x0 + (x1 - x0) * (c + 0.5) / cols
            tm = union(rect(xx - 0.009, yy - 0.040, xx + 0.009, yy), ell(xx, yy - 0.040, 0.009, 0.008))
            cv.over('#c8b8a0', tm * 0.7)
            cv.add('#ff8a2a', ell(xx, yy - 0.012, 0.007, 0.012) * 0.95)
            cv.glow(ell(xx, yy - 0.012, 0.006), '#ff7a20', 0.02, 0.55)


def tape_loop(cv, pts, w=0.03):
    """a strip of cream punched paper tape with its holes"""
    S(cv, line(pts, w), '#f2e8c8', bv=0.004, gl=0.3, sh=0.3, ol=0.4)
    rng = cv.rng
    for (xa, ya), (xb, yb) in zip(pts[:-1], pts[1:]):
        for t in np.linspace(0.1, 0.9, 3):
            if rng.random() < 0.7:
                cv.over('#5a4a3a', ell(xa + (xb - xa) * t, ya + (yb - ya) * t, w * 0.14) * 0.9)


def mill(cv, x, base, s, col='#7a8088'):
    """a vertical knee milling machine: column, overarm head with spindle, table and knee"""
    S(cv, rect(x - s * 0.16, base - s * 0.90, x + s * 0.06, base), vgrad(lighten(col, 0.15), darken(col, 0.3), base - s, base), bv=0.012, gl=0.4, sh=0.45)
    S(cv, rect(x - s * 0.20, base - s * 0.06, x + s * 0.42, base), darken(col, 0.2), bv=0.008, sh=0.4)
    S(cv, rect(x - s * 0.10, base - s * 1.02, x + s * 0.40, base - s * 0.86), lighten(col, 0.05), bv=0.012, gl=0.5, sh=0.4)
    S(cv, rect(x + s * 0.24, base - s * 0.88, x + s * 0.36, base - s * 0.62), darken(col, 0.1), bv=0.01, gl=0.5, sh=0.35)
    S(cv, rect(x + s * 0.28, base - s * 0.62, x + s * 0.32, base - s * 0.54), '#c8ccd4', bv=0.004, gl=0.8, sh=0.2)
    S(cv, rect(x + s * 0.02, base - s * 0.40, x + s * 0.30, base - s * 0.06), darken(col, 0.05), bv=0.01, gl=0.3, sh=0.35)   # knee
    S(cv, rect(x - s * 0.06, base - s * 0.50, x + s * 0.52, base - s * 0.42), lighten(col, 0.1), bv=0.008, gl=0.5, sh=0.4)    # table


# ===================================================================================== Classical, Medieval (3)
@building('classical', 'interior')
def hz_automaton_workshop(cv):
    gear(cv, 0.70, 0.30, 0.46, col='#a8803a', teeth=14, hole=0.18)                                           # the toothed wheel behind
    S(cv, ell(0.16, 0.34, 0.12, 0.05), '#8a7a62', bv=0.01, gl=0.3, sh=0.35)                               # cistern
    S(cv, rect(0.04, 0.34, 0.28, 0.48), vgrad('#a89878', '#6a5a42', 0.34, 0.48), bv=0.01, sh=0.35)
    cv.over('#4aa8d8', ell(0.16, 0.34, 0.10, 0.035))
    thin(cv, line([(0.26, 0.44), (0.40, 0.44), (0.40, 0.58)], mw(0.022, 0.009)), '#b8863a', sh=0.25)            # water pipe
    for y in (0.62, 0.68):
        cv.over('#7ac8f0', ell(0.40, y, 0.010, 0.016))
    S(cv, union(rect(0.30, 0.72, 0.50, 0.86), ell(0.40, 0.72, 0.10, 0.025)), '#8a6a42', bv=0.012, gl=0.3, sh=0.4)   # the vessel
    cv.over('#4aa8d8', ell(0.40, 0.72, 0.085, 0.018))
    S(cv, union(rect(0.53, 0.52, 0.71, 0.86), ell(0.62, 0.52, 0.09, 0.03), ell(0.62, 0.86, 0.09, 0.03)), hgrad('#e8dcc4', '#9a8a6a', 0.53, 0.71), bv=0.03, gl=0.3, sh=0.4)   # round pedestal
    D(cv, union(rect(0.53, 0.58, 0.71, 0.60), rect(0.53, 0.78, 0.71, 0.80)), '#b8863a')
    thin(cv, line([(0.62, 0.50), (0.60, 0.36)], mw(0.016, 0.006)), '#7a5a2a', sh=0.2)
    bird(cv, 0.60, 0.33, 0.24, col='#d8a040', d=-1)
    for k, r in enumerate((0.05, 0.08)):
        cv.over('#fff2c0', arc(0.42, 0.24, r, r, 200, 250, mw(0.008, 0.003)) * 0.8)


@building('medieval', 'workshop')
def hz_device_makers_workshop(cv):
    tile = rect(XL, 0.08, XR, 0.40)
    cv.over('#2a8a8a', tile)                                                                            # turquoise tile band
    cv.over('#f2ead6', union(*[star(x + (0.06 if r % 2 else 0), 0.14 + r * 0.12, 0.035, 8, 0.6) for r in range(3) for x in np.arange(XL, XR, 0.12)]) * tile * 0.85)
    cv.over('#1e5a5a', lines([((XL, y), (XR, y)) for y in (0.08, 0.40)], mw(0.012, 0.005)) * 0.9)
    S(cv, rect(XL, 0.66, XR, 0.74), vgrad('#7a5030', '#4a2e1a', 0.66, 0.74), bv=0.01, sh=0.45)                  # the bench
    S(cv, rect(0.06, 0.74, 0.12, 1.0), '#4a2e1a', bv=0.006, sh=0.3)
    S(cv, rect(0.88, 0.74, 0.94, 1.0), '#4a2e1a', bv=0.006, sh=0.3)
    gear(cv, 0.30, 0.47, 0.40, col='#d8a83a', teeth=12, hole=0.22)                                           # brass gear wheel
    S(cv, union(rect(0.52, 0.52, 0.80, 0.62), ell(0.52, 0.57, 0.025, 0.05), ell(0.80, 0.57, 0.025, 0.05)), vgrad('#f0c860', '#9a7020', 0.52, 0.62), bv=0.02, gl=0.8, sh=0.4)   # pump cylinder
    thin(cv, line([(0.80, 0.57), (0.92, 0.57)], mw(0.014, 0.006)), '#c8a040', sh=0.2)
    D(cv, union(*[rect(x - 0.006, 0.52, x + 0.006, 0.62) for x in (0.60, 0.72)]), '#8a6020')
    S(cv, rect(0.52, 0.62, 0.62, 0.66), '#9a7020', bv=0.004, sh=0.2)
    S(cv, rect(0.70, 0.62, 0.80, 0.66), '#9a7020', bv=0.004, sh=0.2)
    S(cv, rect(0.62, 0.67, 0.86, 0.73), '#c8b088', bv=0.008, gl=0.2, sh=0.3)                                 # a sand casting mould
    D(cv, union(ell(0.70, 0.70, 0.03, 0.015), rect(0.70, 0.695, 0.82, 0.705)), '#4a3a2a', depth=-1)
    for i, a in enumerate((-8, 4)):                                                                         # files
        S(cv, rot(rect(0.10, 0.685 + i * 0.022, 0.40, 0.697 + i * 0.022), a, 0.25, 0.69), '#8a8e96', bv=0.003, gl=0.7, sh=0.2)
        S(cv, rot(rect(0.36, 0.682 + i * 0.022, 0.46, 0.70 + i * 0.022), a, 0.25, 0.69), '#6a4a2a', bv=0.003, sh=0.2)


def _elephant_clock(cv, cx, base, u):
    A = elephant(cv, cx, base, u, d=1, col='#ece6d8')
    bx, by = A['back']
    w = u * 0.9
    S(cv, rect(bx - w * 0.55, by - u * 0.06, bx + w * 0.55, by + u * 0.04), '#c8342a', bv=0.006, gl=0.3, sh=0.3)   # saddle cloth
    S(cv, rect(bx - w * 0.42, by - u * 0.12, bx + w * 0.42, by - u * 0.05), GOLD, bv=0.006, gl=0.6, sh=0.3)
    S(cv, rect(bx - w * 0.34, by - u * 0.62, bx + w * 0.34, by - u * 0.12), vgrad('#3aa8b0', '#1e6a72', by - u * 0.62, by - u * 0.12), bv=0.012, gl=0.4, sh=0.35)   # the castle
    D(cv, union(rect(bx - w * 0.10, by - u * 0.50, bx + w * 0.10, by - u * 0.20), ell(bx, by - u * 0.50, w * 0.10, w * 0.10)), '#f2e2b0', depth=-1)
    D(cv, union(*[rect(x - w * 0.025, by - u * 0.58, x + w * 0.025, by - u * 0.14) for x in (bx - w * 0.28, bx + w * 0.28)]), GOLD)
    S(cv, rect(bx - w * 0.42, by - u * 0.68, bx + w * 0.42, by - u * 0.62), GOLD, bv=0.006, gl=0.6, sh=0.3)
    S(cv, union(ell(bx, by - u * 0.68, w * 0.28, u * 0.30) * band(-9, by - u * 0.68), ell(bx, by - u * 0.98, w * 0.05, u * 0.05)),
      rgrad(bx - w * 0.1, by - u * 0.85, w * 0.4, '#fff0a0', '#b8862a'), bv=0.02, gl=0.8, sh=0.3)   # the golden dome
    bird(cv, bx + w * 0.02, by - u * 1.10, u * 0.20, col=GOLD, d=1, beak_open=False)                       # the phoenix
    for k in (-1, 1):                                                                                     # the two serpents
        sx = bx + k * w * 0.52
        S(cv, taper(bez((sx, by - u * 0.56), (sx + k * w * 0.18, by - u * 0.36), (sx, by - u * 0.12), 10), u * 0.06, u * 0.03), '#3a8a3a', bv=0.006, gl=0.5, sh=0.2)
        S(cv, ell(sx, by - u * 0.58, u * 0.045), '#3a8a3a', bv=0.006, gl=0.5, sh=0.2)
    return A


@wonder('medieval', 'hall', people='none', horizon=0.76)
def hz_elephant_clock(cv):
    """Al-Jazari's water clock (Diyarbakir, about 1206): an elephant carrying a castle with a golden dome and a phoenix."""
    wall = '#e2c890'
    S(cv, rect(XL, 0.02, XR, 0.76), vgrad(lighten(wall, 0.05), darken(wall, 0.12), 0.0, 0.76), bv=0.004, sh=0, ol=0.2)   # courtyard arcade
    for x in np.arange(XL + 0.06, XR, 0.22):
        D(cv, union(rect(x - 0.07, 0.30, x + 0.07, 0.76), poly([(x - 0.07, 0.30), (x - 0.05, 0.22), (x, 0.17), (x + 0.05, 0.22), (x + 0.07, 0.30)])),
          '#5a7a8a' if ICON else '#7aa0b0', depth=-1)
    cv.over('#c8a060', band(0.76, 1.05))
    cv.over('#a8804a', lines([((x, 0.76), (x * 1.6 - 0.3, 1.05)) for x in np.arange(XL, XR, 0.12)], mw(0.006, 0.002)) * band(0.76, 1.05) * 0.4)
    A = _elephant_clock(cv, 0.52, 0.97, 0.44)
    nx, ny = A['neck']
    figure(cv, nx + 0.01, ny + 0.04, 0.17, d=1, pose='drum', coat='#2a5a8a', legs='#2a5a8a', hat='turban', hatc='#f2ead6')
    if not ICON:
        for x, d_, c in ((-0.18, 1, '#8a2a2a'), (-0.08, 1, '#2a6a4a'), (1.02, -1, '#6a3a7a'), (1.14, -1, '#2a4a7a')):
            figure(cv, x, 0.98, 0.34, d=d_, pose='stand', coat=c, robe=c, hat='turban', hatc='#f2ead6')
        S(cv, ell(0.60, 0.50, 0.012), GOLD, bv=0.004, gl=0.8, sh=0.1)                                     # the ball dropping


# ===================================================================================== Renaissance (2)
@building('renaissance', 'interior')
def hz_karakuri_workshop(cv):
    cv.over('#f2ead0', rect(XL, 0.04, XR, 0.66))                                                       # shoji screen
    cv.over('#5a3a22', lines([((x, 0.04), (x, 0.66)) for x in np.arange(XL, XR, 0.10)] + [((XL, y), (XR, y)) for y in np.arange(0.04, 0.67, 0.11)], mw(0.008, 0.003)) * 0.8)
    cv.over('#c8b070', band(0.66, 1.05))
    cv.over('#8a7040', lines([((XL, y), (XR, y)) for y in (0.76, 0.88)], mw(0.008, 0.003)) * 0.5)
    cx, base = 0.46, 0.90
    robe = poly([(cx - 0.10, 0.40), (cx + 0.10, 0.40), (cx + 0.20, base), (cx - 0.20, base)])
    S(cv, robe, vgrad('#e04a3a', '#8a1a14', 0.40, base), bv=0.02, gl=0.4, sh=0.45)
    D(cv, rect(cx - 0.11, 0.52, cx + 0.12, 0.56), '#1a1a1e')                                           # obi
    cut = ell(cx + 0.02, 0.74, 0.11, 0.10)                                                              # the cut-away robe: spring and gear
    S(cv, cut, '#e8d8b0', bv=0.006, gl=0.2, sh=0, ol=0.5, depth=-1)
    gear(cv, cx + 0.05, 0.75, 0.13, col='#c89a3a', teeth=10, hole=0.25)
    thin(cv, union(*[ring(cx - 0.035, 0.73, r, r * 0.9, mw(0.006, 0.0025)) for r in (0.012, 0.024, 0.036)]), '#6a6a72', sh=0)
    S(cv, ell(cx, 0.31, 0.075, 0.085), '#f8f2ea', bv=0.03, gl=0.4, sh=0.35)                           # white face
    S(cv, union(ell(cx, 0.27, 0.08, 0.06) * band(-9, 0.29), ell(cx, 0.21, 0.04, 0.03)), '#141418', bv=0.02, gl=0.5, sh=0.1)
    D(cv, ells([(cx - 0.025, 0.31, 0.006, 0.004), (cx + 0.025, 0.31, 0.006, 0.004)]), '#1a1a1a')
    D(cv, ell(cx, 0.35, 0.01, 0.005), '#c8283a')
    for k in (-1, 1):
        S(cv, taper([(cx + k * 0.10, 0.42), (cx + k * 0.10, 0.50), (cx + k * 0.04, 0.50)], 0.05, 0.04), '#c8342a', bv=0.01, gl=0.3, sh=0.2)
    S(cv, rect(cx - 0.10, 0.48, cx + 0.12, 0.505), '#2a1a12', bv=0.004, gl=0.5, sh=0.3)                   # the tray
    S(cv, union(ell(cx + 0.02, 0.45, 0.045, 0.012), rect(cx - 0.02, 0.45, cx + 0.06, 0.48), ell(cx + 0.02, 0.48, 0.03, 0.01)), '#f4f2ec', bv=0.006, gl=0.6, sh=0.2)   # teacup
    cv.over('#4a7a3a', ell(cx + 0.02, 0.45, 0.035, 0.008))


def _writer(cv, cx, base, s):
    """the Writer: the boy automaton at his small desk, quill raised over the paper"""
    S(cv, rect(cx + s * 0.18, base - s * 0.52, cx + s * 0.70, base - s * 0.46), '#6a2a1a', bv=0.008, gl=0.6, sh=0.4)   # mahogany desk
    for x in (cx + s * 0.22, cx + s * 0.66):
        S(cv, rect(x - s * 0.02, base - s * 0.46, x + s * 0.02, base), '#5a2216', bv=0.004, sh=0.3)
    S(cv, poly([(cx + s * 0.28, base - s * 0.53), (cx + s * 0.58, base - s * 0.53), (cx + s * 0.56, base - s * 0.55), (cx + s * 0.30, base - s * 0.55)]), '#f8f4ea', bv=0.002, sh=0, ol=0.3)
    S(cv, union(rect(cx + s * 0.60, base - s * 0.60, cx + s * 0.66, base - s * 0.53), ell(cx + s * 0.63, base - s * 0.60, s * 0.03, s * 0.01)), '#1a1a1e', bv=0.004, gl=0.7, sh=0.2)
    S(cv, rect(cx - s * 0.16, base - s * 0.34, cx + s * 0.10, base - s * 0.30), '#4a1e14', bv=0.004, sh=0.3)       # stool
    P = figure(cv, cx, base, s, d=1, pose='write', coat='#1e3a7a', legs='#f2ece0', skin='#f2dcc8', hat='wig', hatc='#f2f0ea')
    hx, hy = P['a1'][1]
    quill(cv, hx + s * 0.06, hy - s * 0.12, s * 0.30, ang=-25, ink=False)
    return P


@wonder('renaissance', 'hall', people='none', horizon=0.78)
def hz_jaquet_droz_automata(cv):
    """The Writer, the Draughtsman and the Musician of Pierre and Henri-Louis Jaquet-Droz (1768-1774)."""
    cv.mul(band(-1, 2), 0.35 if ICON else 0.62)
    cv.add('#ffb860', blur(ell(0.5, 0.45, 0.5, 0.45), 0.1) * 0.35)
    if not ICON:
        for x in (-0.10, 0.20, 0.80, 1.10):                                                               # candelabra
            thin(cv, line([(x, 0.30), (x, 0.50)], 0.006), GOLD, sh=0.1)
            for k in (-1, 0, 1):
                S(cv, rect(x + k * 0.03 - 0.005, 0.24, x + k * 0.03 + 0.005, 0.30), '#f4ecd8', bv=0.002, sh=0)
                cv.glow(ell(x + k * 0.03, 0.225, 0.008), '#ffc860', 0.04, 0.9)
        S(cv, rect(0.70, 0.52, 0.96, 0.80), '#5a2216', bv=0.008, gl=0.4, sh=0.4)                          # the Musician at her organ
        D(cv, rect(0.72, 0.54, 0.94, 0.62), '#c8a050')
        figure(cv, 0.68, 0.98, 0.42, d=1, pose='sit', coat='#c84a6a', robe='#c84a6a', skin='#f2dcc8', hat='bun', hatc='#8a5a3a')
        for x, d_, c in ((-0.20, 1, '#6a8ac8'), (-0.08, 1, '#c8a0b0'), (1.06, -1, '#3a5a3a'), (1.18, -1, '#a8784a')):
            figure(cv, x, 0.99, 0.50, d=d_, pose='stand', coat=c, robe=c if x in (-0.08, 1.18) else None, legs='#f2ece0', hat='wig', hatc='#f2f0ea')
        _writer(cv, 0.22, 0.90, 0.56)
        return
    _writer(cv, 0.24, 0.92, 0.82)


# ===================================================================================== Industrial (2)
@building('industrial', 'workshop')
def hz_governor_works(cv):
    S(cv, poly([(0.18, 0.92), (0.82, 0.92), (0.74, 0.70), (0.26, 0.70)]), vgrad('#3a3a40', '#1a1a1e', 0.70, 0.92), bv=0.012, gl=0.4, sh=0.45)   # valve chest
    S(cv, rect(0.36, 0.62, 0.64, 0.72), '#2a2a30', bv=0.01, gl=0.4, sh=0.4)
    K.puff(cv, 0.80, 0.70, 0.07, 4)
    K.puff(cv, 0.18, 0.74, 0.05, 3)
    S(cv, rect(0.485, 0.10, 0.515, 0.64), vgrad('#e8c870', '#9a7020', 0.1, 0.64), bv=0.006, gl=0.8, sh=0.3)   # spindle
    top = (0.5, 0.16)
    collar_y = 0.46
    for k in (-1, 1):                                                                                     # the flyballs swung out
        bx, by = 0.5 + k * 0.30, 0.40
        S(cv, line([top, (bx, by)], mw(0.022, 0.009)), BRASS, bv=0.006, gl=0.7, sh=0.3)
        S(cv, line([(0.5 + k * 0.03, collar_y), (0.5 + k * 0.17, 0.29)], mw(0.016, 0.006)), BRASS, bv=0.005, gl=0.7, sh=0.25)
        S(cv, ell(bx, by, 0.10), rgrad(bx - 0.03, by - 0.03, 0.14, '#7a7e86', '#16161a'), bv=0.04, gl=0.8, sh=0.4)
    S(cv, rect(0.46, collar_y - 0.02, 0.54, collar_y + 0.03), '#d8a83a', bv=0.006, gl=0.8, sh=0.3)          # sliding collar
    S(cv, ell(0.5, 0.15, 0.04, 0.03), '#d8a83a', bv=0.006, gl=0.8, sh=0.3)
    thin(cv, line([(0.54, collar_y + 0.01), (0.70, 0.56), (0.70, 0.66)], mw(0.014, 0.006)), '#6a6e76', sh=0.2)   # linkage to the throttle valve
    for k in (-1, 1):
        cv.over('#fff2c0', arc(0.5, 0.40, 0.36, 0.08, 20 if k > 0 else 160, 60 if k > 0 else 200, mw(0.008, 0.003)) * 0.6)


@wonder('industrial', 'hall', national=True, people='none', horizon=0.74)
def hz_capstone_gear(cv):
    """The Institution of Mechanical Engineers (Birmingham 1847): gear, dividers and laurel (icon), a lecture (splash)."""
    if ICON:
        K.interior(cv, '#0e1e44', '#2a4a8a', 0.5, 0.46)
        laurel(cv, 0.5, 0.52, 0.82, col='#c8a040')
        gear(cv, 0.5, 0.46, 0.50, col='#e0b84a', teeth=14, hole=0.30)
        S(cv, ell(0.5, 0.46, 0.075), '#1e3a7a', bv=0.01, gl=0.5, sh=0.2)
        dividers(cv, 0.5, 0.50, 0.60, col='#f2f4f6')
        return
    cv.mul(band(-1, 2), 0.25)
    cv.add('#ffc870', blur(ell(0.5, 0.35, 0.6, 0.35), 0.1) * 0.3)
    S(cv, rect(0.18, 0.10, 0.82, 0.44), '#1e3a2e', bv=0.008, sh=0.3)                                     # the drawings on the wall
    for x0 in (0.22, 0.52):
        S(cv, rect(x0, 0.14, x0 + 0.26, 0.38), '#e8e0c8', bv=0.004, gl=0.2, sh=0.3)
        cv.over('#3a4a7a', lines([((x0 + 0.03, 0.30), (x0 + 0.23, 0.30)), ((x0 + 0.05, 0.22), (x0 + 0.17, 0.22)), ((x0 + 0.05, 0.22), (x0 + 0.05, 0.30)), ((x0 + 0.17, 0.22), (x0 + 0.20, 0.30))], 0.004) * 0.8)
        cv.over('#3a4a7a', union(*[ring(x0 + 0.06 + 0.05 * i, 0.32, 0.02, 0.02, 0.003) for i in range(4)]) * 0.8)
    for x in (0.06, 0.94):                                                                                 # gas brackets
        thin(cv, line([(x, 0.20), (x, 0.28)], 0.005), BRASS, sh=0.1)
        cv.glow(ell(x, 0.19, 0.012), '#ffd080', 0.06, 0.9)
    S(cv, rect(0.36, 0.60, 0.64, 0.66), '#5a3a22', bv=0.006, sh=0.4)                                     # the model on its table
    S(cv, union(rect(0.40, 0.50, 0.56, 0.60), ell(0.40, 0.55, 0.02, 0.05)), '#8a6a3a', bv=0.01, gl=0.6, sh=0.3)
    wheel(cv, 0.60, 0.52, 0.06, col='#2a2a30', spokes=6)
    thin(cv, line([(0.48, 0.50), (0.48, 0.38)], 0.005), BRASS, sh=0.1)
    for k in (-1, 1):
        S(cv, ell(0.48 + k * 0.035, 0.42, 0.012), '#3a3a40', bv=0.004, gl=0.6, sh=0.1)
    figure(cv, 0.72, 0.74, 0.34, d=-1, pose='point', coat='#1a1a22', legs='#1a1a22', hat='hair', hatc='#5a4a3a')
    for row, (y, s_) in enumerate(((0.86, 0.13), (0.97, 0.15))):                                         # the curved benches
        S(cv, ell(0.5, y + 0.30, 1.0, 0.30) * band(y - 0.02, y + 0.02), '#6a4224', bv=0.006, sh=0.3)
        crowd_xs = list(np.linspace(XL + 0.08, XR - 0.08, 13 + row * 2))
        busts(cv, crowd_xs, y - 0.02, s_, ['#1a1a22', '#2a2a30', '#3a2a22', '#1e2430'], hats=('hair', 'top', 'hair'))


# ===================================================================================== Atomic (3)
@building('atomic', 'lab')
def hz_cnc_machine_shop(cv):
    S(cv, rect(0.12, 0.16, 0.80, 0.88), vgrad('#c8ccd2', '#8a9098', 0.16, 0.88), bv=0.016, gl=0.4, sh=0.45)    # the machining centre
    S(cv, rect(0.12, 0.16, 0.80, 0.24), '#e2b72a', bv=0.008, gl=0.4, sh=0.2)
    win = rect(0.18, 0.30, 0.60, 0.70)
    cv.over('#2a3440', win)
    S(cv, rect(0.34, 0.30, 0.44, 0.44), '#6a7078', bv=0.006, gl=0.5, sh=0.3)                              # spindle head
    S(cv, rect(0.375, 0.44, 0.405, 0.52), '#c8ccd2', bv=0.004, gl=0.9, sh=0.2)
    cv.over('#ffffff', arc(0.39, 0.52, 0.04, 0.012, 0, 360, mw(0.008, 0.003)) * 0.6)                     # the spinning cutter
    S(cv, rect(0.24, 0.56, 0.56, 0.62), '#8a9098', bv=0.006, sh=0.3)
    S(cv, rect(0.30, 0.52, 0.48, 0.56), '#c8ccd4', bv=0.004, gl=0.7, sh=0.2)                              # the workpiece
    rng = cv.rng
    for _ in range(10):
        a = rng.uniform(0, 3.14)
        cv.add('#ffd080', ell(0.39 + 0.08 * math.cos(a), 0.53 - 0.04 * math.sin(a), 0.004) * 0.9)
    cv.add('#ffffff', win * blur(poly([(0.18, 0.30), (0.30, 0.30), (0.18, 0.50)]), 0.01) * 0.25)
    D(cv, sub(rect(0.17, 0.29, 0.61, 0.71), win), '#4a4e56')
    S(cv, rect(0.64, 0.30, 0.76, 0.40), '#1a1e22', bv=0.006, gl=0.6, sh=0.3)                             # control screen: bars, no digits
    for i in range(4):
        cv.over('#4aff7a', rect(0.655, 0.315 + i * 0.02, 0.655 + 0.02 * (2 + (i * 3) % 4), 0.327 + i * 0.02))
    cv.glow(rect(0.64, 0.30, 0.76, 0.40), '#4aff7a', 0.02, 0.4)
    for r in range(3):
        D(cv, ells([(0.66 + c * 0.03, 0.47 + r * 0.04, 0.010, 0.010) for c in range(3)]), '#2a2a2e')
    D(cv, rect(0.12, 0.78, 0.80, 0.80), '#2a2a2e')


@wonder('atomic', 'lab', people='none', horizon=0.80)
def hz_servomechanisms_laboratory(cv):
    """MIT Servomechanisms Laboratory, 1952: the first numerically controlled milling machine and its tube cabinets."""
    if not ICON:
        tubes_cabinet(cv, -0.24, 0.10, 0.04, 0.80, rows=7, cols=5)
    tubes_cabinet(cv, 0.06, 0.12, 0.40, 0.80, rows=6, cols=5)
    tape_loop(cv, [(0.40, 0.30), (0.50, 0.24), (0.54, 0.34), (0.48, 0.44), (0.40, 0.46)], w=mw(0.036, 0.022))
    S(cv, rect(0.38, 0.28, 0.44, 0.48), '#3a3e46', bv=0.006, gl=0.5, sh=0.3)                             # tape reader
    mill(cv, 0.62, 0.88, 0.62, col='#8a9098')
    S(cv, poly([(0.62, 0.55), (0.80, 0.55), (0.84, 0.58), (0.76, 0.60), (0.66, 0.60)]), '#e4e8ee', bv=0.006, gl=0.9, sh=0.2)   # curved aluminium part
    cv.over('#ffffff', ell(0.80, 0.53, 0.008))
    cv.glow(ell(0.80, 0.53, 0.01), '#ffffff', 0.03, 0.6)
    if not ICON:
        for x, d_, pose in ((0.48, 1, 'point'), (0.98, -1, 'stand'), (1.10, -1, 'hold')):
            P = figure(cv, x, 0.96, 0.40, d=d_, pose=pose, coat='#f4f4f0', legs='#3a3a44', hat='hair')
            n_ = P['n']
            D(cv, poly([(n_[0] - 0.006, n_[1] + 0.005), (n_[0] + 0.006, n_[1] + 0.005), (n_[0] + 0.004, n_[1] + 0.08), (n_[0] - 0.004, n_[1] + 0.08)]), '#3a3a6a')


# ===================================================================================== Information (3)
@building('information', 'lab')
def hz_mems_foundry(cv):
    cv.mul(band(-1, 2), 0.25)
    w = ell(0.42, 0.56, 0.34)
    S(cv, w, rgrad(0.34, 0.46, 0.5, '#d8c8f0', '#5a4a7a'), bv=0.03, gl=0.9, sh=0.45)                   # the silicon wafer
    cv.add('#7affd0', w * blur(poly([(0.12, 0.40), (0.30, 0.30), (0.60, 0.84), (0.42, 0.90)]), 0.03) * 0.18)
    cv.over('#2a2040', lines([((x, 0.2), (x, 0.92)) for x in np.arange(0.12, 0.76, 0.045)] + [((0.06, y), (0.78, y)) for y in np.arange(0.24, 0.90, 0.045)], mw(0.006, 0.002)) * w * 0.6)
    D(cv, poly([(0.30, 0.88), (0.54, 0.88), (0.52, 0.905), (0.32, 0.905)]) * w, '#2a2040')   # the wafer's flat
    S(cv, rect(0.465, 0.42, 0.51, 0.465), '#ffd060', bv=0.004, gl=0.8, sh=0, ol=0.6)
    thin(cv, lines([((0.51, 0.42), (0.62, 0.30)), ((0.51, 0.465), (0.70, 0.46))], mw(0.008, 0.003)), '#ffd060', sh=0, ol=0.3)
    mx, my, mr = 0.72, 0.30, 0.22                                                                       # the magnified device
    S(cv, ell(mx, my, mr), '#1a1430', bv=0.02, gl=0.4, sh=0.45)
    def comb(c):
        c.over('#2a2040', band(-1, 2))
        S(c, rect(mx - 0.18, my - 0.15, mx - 0.12, my + 0.15), GOLD, bv=0.006, gl=0.8, sh=0.2)
        S(c, rect(mx + 0.12, my - 0.15, mx + 0.18, my + 0.15), '#c8ccd4', bv=0.006, gl=0.8, sh=0.2)
        for i in range(6):
            y = my - 0.125 + i * 0.05
            S(c, rect(mx - 0.12, y - 0.008, mx + 0.04, y + 0.008), GOLD, bv=0.003, gl=0.8, sh=0.1, ol=0.4)
            S(c, rect(mx - 0.04, y + 0.017, mx + 0.12, y + 0.033), '#c8ccd4', bv=0.003, gl=0.8, sh=0.1, ol=0.4)
        thin(c, line([(mx + 0.15, my - 0.20), (mx + 0.20, my - 0.17), (mx + 0.13, my - 0.15), (mx + 0.20, my - 0.13), (mx + 0.15, my - 0.11)], mw(0.008, 0.003)), '#c8ccd4', sh=0)
    inside(cv, ell(mx, my, mr - 0.02), comb)
    S(cv, ring(mx, my, mr - 0.01, mr - 0.01, mw(0.02, 0.008)), '#c8ccd4', bv=0.006, gl=0.8, sh=0)


@building('information', 'lab')
def hz_swarm_robotics_laboratory(cv):
    floor = poly([(XL, 0.98), (XR, 0.98), (0.84, 0.40), (0.16, 0.40)])
    S(cv, floor, vgrad('#e8ecf0', '#ffffff', 0.40, 0.98), bv=0.004, gl=0.2, sh=0.3, ol=0.3)
    cv.over('#c8d0d8', lines([((0.16 + 0.68 * t, 0.40), (XL + (XR - XL) * t, 0.98)) for t in np.linspace(0, 1, 9)] + [((0.10, y), (0.90, y)) for y in (0.52, 0.66, 0.82)], mw(0.004, 0.0015)) * floor * 0.7)
    rng = cv.rng
    pts = []
    for _ in range(40):
        y = 0.44 + 0.50 * rng.random() ** 0.8
        half = 0.34 + (y - 0.40) / 0.58 * 0.5
        pts.append((0.5 + (rng.random() * 2 - 1) * half * 0.92, y))
    for (x, y) in sorted(pts, key=lambda p: p[1]):
        s = 0.012 + (y - 0.40) * 0.04
        S(cv, ell(x, y, s, s * 0.6), '#1a1a1e', bv=s * 0.3, gl=0.6, sh=0.3, ol=0.5)
        cv.add('#4aff7a', ell(x + s * 0.3, y - s * 0.15, s * 0.35, s * 0.22) * 0.9)
        cv.glow(ell(x + s * 0.3, y - s * 0.15, s * 0.2), '#4aff7a', s * 1.5, 0.5)
    thin(cv, line([(0.94, 0.04), (0.94, 0.20), (0.50, 0.20)], mw(0.022, 0.009)), '#4a4e56', sh=0.25)           # camera on its boom
    S(cv, rrect(0.44, 0.18, 0.56, 0.26, 0.02), '#2a2a30', bv=0.008, gl=0.6, sh=0.3)
    S(cv, ell(0.50, 0.27, 0.03, 0.015), '#3a6a9a', bv=0.004, gl=0.9, sh=0)


@wonder('information', 'lab', people='none')
def hz_kilobot_swarm(cv):
    """Harvard's Kilobots (2014): a thousand coin-sized robots that assemble themselves into a shape - here a starfish."""
    cv.fill(vgrad('#e4eaf0', '#aab6c4', 0.0, 1.0))
    if not ICON:
        cv.over('#3a3e46', sub(band(-1, 2), rrect(-0.02, 0.02, 1.02, 0.98, 0.04)))
        for (x, y, k, coat, hair) in ((-0.13, 0.24, 1, '#3a5a8a', '#3a2a1a'), (-0.14, 0.66, 1, '#f2f2ee', '#c8a060'),
                                      (1.13, 0.34, -1, '#4a7a4a', '#1a1a1a'), (1.14, 0.74, -1, '#f2f2ee', '#6a3a22')):
            # researchers seen from above at the table's edge: shoulders, arms resting on the table, the top of the head
            for dy in (-0.07, 0.07):
                S(cv, line([(x, y + dy * 0.8), (x + k * 0.13, y + dy * 0.6)], 0.035), coat, bv=0.01, gl=0.3, sh=0.3)
                S(cv, ell(x + k * 0.14, y + dy * 0.6, 0.02), SKINS[1], bv=0.008, gl=0.3, sh=0.2)
            S(cv, rrect(x - 0.05, y - 0.10, x + 0.05, y + 0.10, 0.04), coat, bv=0.03, gl=0.3, sh=0.35)
            S(cv, ell(x + k * 0.035, y, 0.042, 0.045), hair, bv=0.02, gl=0.4, sh=0.2)
    rng = cv.rng
    lights = ['#4aff7a', '#ff4a4a', '#4aa8ff']
    cx, cy = 0.5, 0.50
    pts = []
    for i in range(1400):
        a = rng.random() * 2 * math.pi
        rmax = 0.13 + 0.26 * (0.5 + 0.5 * math.cos(5 * (a + 0.3))) ** 2.5
        r = rmax * math.sqrt(rng.random())
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        if all((x - px) ** 2 + (y - py) ** 2 > 0.026 ** 2 for px, py in pts[-60:]):
            pts.append((x, y))
        if len(pts) > (130 if ICON else 220):
            break
    for i, (x, y) in enumerate(pts):
        kilobot(cv, x, y, 0.0145, light=lights[i % 3] if ICON else lights[(i * 7) % 3])


# ===================================================================================== Transhuman, space (2)
@building('transhuman', 'orbit', limb_y=0.80)
def hz_construction_swarm_yard(cv):
    truss(cv, (0.04, 0.70), (0.96, 0.34), 0.14, col='#d8dce2', lw=mw(0.016, 0.006))
    truss(cv, (0.62, 0.46), (0.72, 0.10), 0.10, col='#b8bcc4', lw=mw(0.014, 0.005))                       # a branch half built
    for (x, y, a, c) in ((0.22, 0.58, -22, '#e8ecf0'), (0.48, 0.47, -22, None), (0.74, 0.37, -22, '#e8ecf0'), (0.66, 0.24, -70, None)):
        spiderbot(cv, x, y, 0.12, ang=a, carry=c)


@building('transhuman', 'orbit', limb_y=0.96)
def hz_servicing_depot(cv):
    cx, cy = 0.5, 0.48
    S(cv, sub(ell(cx, cy, 0.42, 0.30), ell(cx, cy, 0.28, 0.18)), vgrad('#ffffff', '#7a808a', cy - 0.3, cy + 0.3), bv=0.05, gl=0.7, sh=0.4)   # the ring hangar
    cv.over('#2a3040', ell(cx, cy, 0.28, 0.18) * 0.3)
    D(cv, union(*[rot(rect(cx + 0.35 - 0.008, cy - 0.04, cx + 0.35 + 0.008, cy + 0.04), a, cx, cy) for a in range(0, 360, 30)]) * sub(ell(cx, cy, 0.42, 0.30), ell(cx, cy, 0.28, 0.18)), '#8a909a')
    cv.add('#7ae8ff', ring(cx, cy, 0.28, 0.18, mw(0.012, 0.005)) * 0.9)
    cv.glow(ring(cx, cy, 0.28, 0.18, 0.01), '#7ae8ff', 0.04, 0.6)
    thin(cv, line([(cx - 0.26, cy + 0.08), (cx - 0.14, cy - 0.06), (cx - 0.04, cy + 0.0)], mw(0.026, 0.01)), '#e8ecf0', sh=0.3)   # the robot arm
    S(cv, ell(cx - 0.14, cy - 0.06, 0.02), '#4a4e56', bv=0.004, sh=0.1)
    S(cv, rect(cx - 0.03, cy - 0.06, cx + 0.07, cy + 0.04), rgrad(cx, cy - 0.03, 0.08, '#ffe08a', '#a8741a'), bv=0.012, gl=0.9, sh=0.3)   # the satellite
    for k in (-1, 1):
        solar_wing(cv, cx + 0.02 + k * 0.14, cy - 0.01, 0.16, 0.05, 0)
    S(cv, sub(ell(cx, cy, 0.42, 0.30), ell(cx, cy, 0.28, 0.18)) * band(cy + 0.02, 1), vgrad('#e8ecf0', '#6a707a', cy, cy + 0.3), bv=0.04, gl=0.6, sh=0, ol=0.5)   # near side of the ring over the arm


# ===================================================================================== units (2)
@unit('country', 'atomic', tod='dusk')
def hz_mobile_machine_shop(cv):
    od = '#5a6a3a'
    S(cv, rect(0.04, 0.42, 0.62, 0.78), vgrad(lighten(od, 0.1), darken(od, 0.25), 0.42, 0.78), bv=0.012, gl=0.3, sh=0.45)   # box body
    S(cv, union(rect(0.03, 0.34, 0.63, 0.44), ell(0.33, 0.36, 0.31, 0.06) * band(-9, 0.38)), '#8a8a62', bv=0.016, gl=0.2, sh=0.3)   # canvas roof
    side = rect(0.08, 0.46, 0.58, 0.72)
    cv.over('#2a2418', side)
    cv.add('#ffb050', side * blur(ell(0.42, 0.50, 0.14, 0.10), 0.04) * 0.6)
    glowdot(cv, 0.42, 0.48, 0.012, '#ffd890', 1.0)
    S(cv, rect(0.12, 0.60, 0.32, 0.66), '#8a9098', bv=0.004, gl=0.6, sh=0.2)                             # lathe
    S(cv, rect(0.12, 0.56, 0.17, 0.62), '#6a7078', bv=0.004, sh=0.2)
    S(cv, rect(0.44, 0.52, 0.50, 0.68), '#6a7078', bv=0.004, gl=0.5, sh=0.2)                             # milling machine
    S(cv, rect(0.42, 0.50, 0.56, 0.54), '#8a9098', bv=0.004, gl=0.5, sh=0.2)
    figure(cv, 0.30, 0.72, 0.18, d=1, pose='work', coat='#4a5a32', legs='#3a4228', hat='cap', hatc='#4a5a32')
    S(cv, poly([(0.62, 0.48), (0.80, 0.48), (0.92, 0.60), (0.94, 0.78), (0.62, 0.78)]), vgrad(lighten(od, 0.12), darken(od, 0.25), 0.48, 0.78), bv=0.014, gl=0.3, sh=0.45)   # cab
    S(cv, poly([(0.66, 0.51), (0.78, 0.51), (0.86, 0.60), (0.66, 0.60)]), '#3a4a5a', bv=0.006, gl=0.8, sh=0)
    S(cv, rect(0.02, 0.76, 0.96, 0.81), '#2a2a26', bv=0.006, sh=0.3)
    for x in (0.18, 0.36, 0.80):
        wheel(cv, x, 0.82, 0.07, col='#1a1a1a', spokes=0)
        S(cv, ell(x, 0.82, 0.03), '#5a6a3a', bv=0.006, sh=0)
    S(cv, star(0.76, 0.69, 0.035, 5, 0.42), '#f2f0e8', bv=0.004, sh=0, ol=0.3)


@unit('orbit', 'transhuman', limb_y=0.86, body='moon')
def hz_orbital_assembly_swarm(cv):
    truss(cv, (0.06, 0.78), (0.40, 0.70), 0.07, col='#a8acb4', lw=mw(0.012, 0.004))                       # the half-built truss, small below
    S(cv, union(rect(0.40, 0.20, 0.72, 0.36), ell(0.40, 0.28, 0.03, 0.08), ell(0.72, 0.28, 0.03, 0.08)), vgrad('#ffffff', '#8a909a', 0.20, 0.36), bv=0.03, gl=0.7, sh=0.4)   # the carrier
    D(cv, union(*[rect(x - 0.006, 0.20, x + 0.006, 0.36) for x in (0.48, 0.56, 0.64)]), '#c8a050')
    S(cv, rect(0.48, 0.36, 0.64, 0.40), '#3a3e46', bv=0.004, sh=0.2)                                     # its open bay
    for k in (-1, 1):
        solar_wing(cv, 0.56 + k * 0.30, 0.28, 0.24, 0.07, 0)
    rng = cv.rng
    for i in range(14):                                                                                  # the swarm fanning out of the bay
        a = math.radians(rng.uniform(25, 155))
        r = 0.12 + 0.42 * (i / 13.0) ** 0.8
        x, y = 0.56 + r * math.cos(a) * 1.1, 0.40 + r * math.sin(a) * 0.9
        spiderbot(cv, x, y, 0.075 - 0.03 * (i / 13.0), ang=rng.uniform(0, 360), body='#e8b840', leg='#e8eaee')


if __name__ == '__main__':
    run('icons_r11_rr', ICONS, 'r11_rr', procs=4)
