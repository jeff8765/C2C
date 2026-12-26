"""Round 11 "Grandeur" - thread RU, the Courier: merchant couriers, Palazzo Datini, the public post, postal reform, the
UPU, operations research, Bawdsey Manor, supply chains and orbital refuelling (14 icons, 4 World / National Wonders
with splashes, 2 units).

    python icons_r11_ru.py [ids] [--procs 4]                                -> art/out/r11_ru/icon, big, sheets, lint
    $env:PAINT_MODE='splash'; python icons_r11_ru.py; Remove-Item Env:PAINT_MODE     -> the 4 splashes

Painter r11-art-b2, 2026-11-28. Wonders hand-drawn as themselves; the courier sits IN the saddle (own riding pose:
the kit's seats riders too high); own motifs at the top (figure copied from icons_r11_wm, never imported).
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
    'sit': dict(h=(0.02, 0.76), n=(0.0, 0.64), p=(-0.02, 0.32), l1=[(0.20, 0.32), (0.20, 0.0)], l2=[(0.17, 0.31), (0.15, 0.0)],
                a1=[(0.08, 0.46), (0.22, 0.46)], a2=[(0.06, 0.46), (0.18, 0.47)]),
    'write': dict(h=(0.08, 0.74), n=(0.04, 0.63), p=(-0.02, 0.32), l1=[(0.20, 0.32), (0.20, 0.0)], l2=[(0.17, 0.31), (0.15, 0.0)],
                  a1=[(0.14, 0.44), (0.26, 0.44)], a2=[(0.10, 0.45), (0.22, 0.45)]),
    'point': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                  a1=[(0.16, 0.76), (0.32, 0.84)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
    'lift': dict(h=(0.04, 0.92), n=(0.02, 0.80), p=(0.0, 0.46), l1=[(0.08, 0.24), (0.12, 0.0)], l2=[(-0.04, 0.24), (-0.08, 0.0)],
                 a1=[(0.12, 0.88), (0.16, 1.00)], a2=[(0.08, 0.88), (0.12, 1.00)]),
    'bend': dict(h=(0.22, 0.66), n=(0.16, 0.60), p=(-0.02, 0.44), l1=[(0.06, 0.22), (0.06, 0.0)], l2=[(-0.04, 0.22), (-0.06, 0.0)],
                 a1=[(0.24, 0.46), (0.30, 0.34)], a2=[(0.20, 0.46), (0.26, 0.34)]),
}
RIDE = dict(h=(0.04, 0.92), n=(0.01, 0.80), p=(0.0, 0.44), l1=[(0.14, 0.28), (0.10, 0.04)],
            a1=[(0.12, 0.62), (0.22, 0.60)], a2=[(0.10, 0.63), (0.20, 0.61)])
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
    seat = isinstance(pose, str) and pose in ('sit', 'kneel', 'write')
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


def column(cv, x, top, base, w, col=MARBLE):
    S(cv, rect(x - w / 2, top, x + w / 2, base), hgrad(lighten(col, 0.15), darken(col, 0.25), x - w / 2, x + w / 2), bv=w * 0.3, gl=0.3, sh=0.3)
    S(cv, rect(x - w * 0.8, top - w * 0.4, x + w * 0.8, top), lighten(col, 0.05), bv=0.004, sh=0.2)


def fresco(cv, x0, y0, x1, y1, n=2):
    """a faded wall painting: pale ground, a strip of green hill, n robed figures with haloed heads"""
    D(cv, rect(x0, y0, x1, y1), '#dcc49a', gl=0.1)
    D(cv, poly([(x0, y1), (x0, y1 - (y1 - y0) * 0.25), ((x0 + x1) / 2, y1 - (y1 - y0) * 0.35), (x1, y1 - (y1 - y0) * 0.22), (x1, y1)]), '#a8b08a', gl=0.05)
    w, h = x1 - x0, y1 - y0
    for k in range(n):
        cx = x0 + w * (k + 0.5) / n
        c = ('#b8604a', '#6a7a9a', '#9a6a3a')[(k + int(x0 * 10)) % 3]
        D(cv, poly([(cx - w * 0.10 / n * 2, y0 + h * 0.36), (cx + w * 0.10 / n * 2, y0 + h * 0.36), (cx + w * 0.16 / n * 2, y1 - h * 0.06), (cx - w * 0.16 / n * 2, y1 - h * 0.06)]), c, gl=0.05, ol=0.2)
        D(cv, ring(cx, y0 + h * 0.24, h * 0.09, h * 0.09, h * 0.025), '#e0b860', gl=0.1, ol=0.1)
        D(cv, ell(cx, y0 + h * 0.24, h * 0.06), '#e8c8a0', gl=0.05, ol=0.2)


def lattice_mast(cv, x, base, h, w, col='#8a929c'):
    """a tall tapering steel lattice mast"""
    pts_l = [(x - w / 2, base), (x - w * 0.12, base - h)]
    pts_r = [(x + w / 2, base), (x + w * 0.12, base - h)]
    segs = [pts_l, pts_r]
    n = max(4, int(h / 0.05))
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        a = (pts_l[0][0] + (pts_l[1][0] - pts_l[0][0]) * t0, base - h * t0)
        b = (pts_r[0][0] + (pts_r[1][0] - pts_r[0][0]) * t1, base - h * t1)
        c = (pts_r[0][0] + (pts_r[1][0] - pts_r[0][0]) * t0, base - h * t0)
        e = (pts_l[0][0] + (pts_l[1][0] - pts_l[0][0]) * t1, base - h * t1)
        segs += [(a, b), (c, e), (a, c)]
    thin(cv, lines(segs, mw(0.008, 0.0028)), col, sh=0.15, ol=0.4)


def truss(cv, p0, p1, w, col='#9aa2ac', lw=None, n=None):
    """an open lattice girder from p0 to p1 (copied from icons_r11_ph)"""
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


def tank_ball(cv, x, y, r, col='#f2f2ee', frost=False):
    S(cv, ell(x, y, r), rgrad(x - r * 0.4, y - r * 0.4, r * 2.0, '#ffffff', darken(col, 0.4)), bv=r * 0.4, gl=0.8, sh=0.35)
    if frost:
        cv.add('#cfe8ff', ell(x, y, r * 1.1, soft=4) * 0.25)


def foil(x0, y0, x1, y1):
    return hgrad('#ffe48a', '#a8741a', x0, x1)


def mail_coach(cv, cx, base, s, d=1, body='#7a1a22', horses=2):
    """a Royal Mail coach: maroon body with black upper panels, red wheels, guard's seat at the back, horses ahead"""
    for k in range(horses):
        horse(cv, cx + d * (s * 0.62 + k * s * 0.10), base, s * 0.34, d=d, col=('#3a2a20', '#5a3a22')[k % 2], legs='trot', head='fwd')
    S(cv, rrect(cx - s * 0.30, base - s * 0.52, cx + s * 0.30, base - s * 0.20, s * 0.05), vgrad(lighten(body, 0.15), darken(body, 0.25), base - s * 0.52, base - s * 0.2), bv=0.01, gl=0.4, sh=0.4)
    D(cv, rect(cx - s * 0.26, base - s * 0.50, cx + s * 0.26, base - s * 0.40), '#1a1a1e')
    D(cv, rect(cx - s * 0.08, base - s * 0.48, cx + s * 0.08, base - s * 0.36), '#3a3a46')
    S(cv, rect(cx - s * 0.34, base - s * 0.56, cx + s * 0.34, base - s * 0.52), '#1a1a1e', bv=0.004, sh=0.2)
    D(cv, ell(cx, base - s * 0.30, s * 0.04, s * 0.03), GOLD, gl=0.9)
    for x in (cx - s * 0.22, cx + s * 0.22):
        wheel(cv, x, base - s * 0.13, s * 0.13, col='#c8282a', spokes=10)


# ===================================================================================== buildings
@building('medieval', 'town', tod='dusk')
def hz_courier_house(cv):
    # a warm stone doorway with an iron lantern; the courier's leather pouch and sealed letters on the bench
    stone = '#d8b888'
    S(cv, rect(-0.02, 0.0, 1.02, 0.84), vgrad(lighten(stone, 0.05), darken(stone, 0.2), 0.0, 0.84), bv=0.006, gl=0.1, sh=0.2)
    cv.over(darken(stone, 0.35), lines([((0.0, y), (1.0, y)) for y in np.arange(0.08, 0.84, 0.09)] +
                                       [((x + (0.07 if int(y / 0.09) % 2 else 0), y), (x + (0.07 if int(y / 0.09) % 2 else 0), y + 0.09)) for y in np.arange(-0.01, 0.84, 0.09) for x in np.arange(0.0, 1.0, 0.14)],
                                      mw(0.006, 0.0025)) * 0.35)
    S(cv, union(rect(0.12, 0.30, 0.52, 0.86), ell(0.32, 0.30, 0.20, 0.18) * band(-9, 0.31)), '#efd8a8', bv=0.012, gl=0.2, sh=0.35)   # the arch
    door = union(rect(0.16, 0.32, 0.48, 0.86), ell(0.32, 0.32, 0.16, 0.14) * band(-9, 0.33))
    D(cv, door, vgrad('#6a4424', '#3a2414', 0.2, 0.86), depth=-1)
    cv.over('#2a1a10', lines([((x, 0.20), (x, 0.86)) for x in (0.24, 0.32, 0.40)], mw(0.006, 0.0025)) * door)
    D(cv, ell(0.43, 0.60, 0.014), '#c8a24a')
    thin(cv, lines([((0.56, 0.24), (0.70, 0.24)), ((0.56, 0.32), (0.66, 0.24)), ((0.68, 0.24), (0.68, 0.30))], mw(0.012, 0.005)), IRON)   # lantern bracket
    S(cv, union(poly([(0.64, 0.30), (0.72, 0.30), (0.74, 0.44), (0.62, 0.44)]), poly([(0.63, 0.30), (0.68, 0.26), (0.73, 0.30)])), '#2a2a30', bv=0.006, sh=0.3)
    D(cv, rect(0.645, 0.32, 0.715, 0.42), '#ffd070', gl=0.6)
    cv.glow(ell(0.68, 0.37, 0.05), '#ffc050', 0.08, 0.9)
    S(cv, rect(0.54, 0.70, 0.98, 0.74), '#7a5030', bv=0.006, gl=0.3, sh=0.4)          # the bench
    for x in (0.58, 0.94):
        S(cv, rect(x - 0.015, 0.74, x + 0.015, 0.86), '#5a3a22', bv=0.004, sh=0.3)
    S(cv, union(rrect(0.58, 0.56, 0.76, 0.70, 0.03), ell(0.67, 0.56, 0.09, 0.03) * band(-9, 0.57)), vgrad('#a8703a', '#6a4020', 0.53, 0.70), bv=0.016, gl=0.4, sh=0.4)   # pouch
    S(cv, poly([(0.58, 0.57), (0.76, 0.57), (0.74, 0.63), (0.60, 0.63)]), '#8a5a2a', bv=0.008, gl=0.3, sh=0.2)
    D(cv, ell(0.67, 0.625, 0.014), GOLD)
    thin(cv, line(bez((0.58, 0.58), (0.54, 0.42), (0.62, 0.50), 8), mw(0.012, 0.005)), '#6a4020')
    for i in range(3):                                                                 # a tied bundle of sealed letters
        letter(cv, 0.86, 0.66 - 0.022 * i, 0.12, ang=4 - 4 * i)
    D(cv, rect(0.855, 0.58, 0.865, 0.69), '#c8a070')


@building('medieval', 'interior')
def hz_letter_office(cv):
    green, cream = '#2a5a3a', '#efe6cc'
    cv.fill(vgrad(lighten(green, 0.08), darken(green, 0.25), 0.0, 1.0))
    cv.over(darken(green, 0.3), lines([((x, 0.0), (x, 1.0)) for x in np.arange(0.0, 1.0, 0.10)], mw(0.006, 0.0025)) * 0.5)
    posthorn(cv, 0.50, 0.17, 0.24, col='#e8c040', cord='#a8281e')                    # the painted post horn
    S(cv, rect(0.20, 0.32, 0.80, 0.70), '#4a2e1a', bv=0.012, gl=0.3, sh=0.4)         # the counter window
    win = rect(0.24, 0.36, 0.76, 0.66)
    cv.over(vgrad('#fff0c8', '#c8a878', 0.36, 0.66), win)
    busts(cv, [0.50], 0.66, 0.20, ['#3a3a4a'], hats=('hair',))
    cv.over(BRASS, lines([((x, 0.36), (x, 0.66)) for x in np.arange(0.27, 0.75, 0.045)], mw(0.012, 0.005)))
    D(cv, lines([((0.24, 0.45), (0.76, 0.45))], mw(0.01, 0.004)), BRASS)
    S(cv, rect(0.12, 0.70, 0.88, 0.76), '#6a4424', bv=0.008, gl=0.3, sh=0.4)         # the ledge
    S(cv, poly([(0.30, 0.80), (0.70, 0.80), (0.74, 0.92), (0.26, 0.92)]), '#4a2e1a', bv=0.008, sh=0.3)
    S(cv, poly([(0.38, 0.82), (0.62, 0.82), (0.64, 0.88), (0.36, 0.88)]), vgrad('#f0d060', '#a8801a', 0.82, 0.88), bv=0.006, gl=0.9, sh=0.2)   # the sloping slot
    D(cv, rect(0.40, 0.845, 0.60, 0.86), '#1a1008')
    S(cv, rect(0.04, 0.76, 0.96, 0.80), cream, bv=0.004, sh=0.2)
    letter(cv, 0.80, 0.70, 0.14, ang=-8)


@building('industrial', 'interior')
def hz_sorting_office(cv):
    S(cv, rect(0.08, 0.08, 0.92, 0.66), '#7a4c28', bv=0.012, gl=0.3, sh=0.45)        # the pigeonhole frame
    for r in range(5):
        for c in range(8):
            x0, y0 = 0.11 + c * 0.1, 0.11 + r * 0.108
            D(cv, rect(x0, y0, x0 + 0.085, y0 + 0.092), '#2a1a0e', depth=-1)
            if (r * 3 + c * 5) % 4:
                D(cv, rect(x0 + 0.008, y0 + 0.03, x0 + 0.077, y0 + 0.092), '#f6efe0')
                if (r + c) % 5 == 0:
                    D(cv, rect(x0 + 0.03, y0 + 0.045, x0 + 0.05, y0 + 0.06), '#c8282a')
    S(cv, union(ell(0.36, 0.84, 0.16, 0.10), poly([(0.24, 0.64), (0.48, 0.64), (0.52, 0.84), (0.20, 0.84)])), vgrad('#d8c8a0', '#9a8a6a', 0.64, 0.94), bv=0.03, gl=0.2, sh=0.45)   # the canvas sack
    D(cv, rect(0.28, 0.68, 0.44, 0.72), '#b8282a')
    D(cv, rect(0.33, 0.62, 0.39, 0.66), '#5a3a22')
    for i, x in enumerate((0.62, 0.72, 0.82)):
        letter(cv, x, 0.86 - 0.02 * i, 0.15, ang=10 - 10 * i)


@building('atomic', 'interior')
def hz_pallet_depot(cv):
    cv.fill(vgrad('#d0d0cc', '#9a9a96', 0.0, 0.6))
    cv.over(vgrad('#9a9890', '#6a6860', 0.6, 1.0), poly([(0.0, 1.02), (1.0, 1.02), (0.62, 0.60), (0.38, 0.60)]))
    for side in (-1, 1):                                                               # orange racks converging down the aisle
        for k in range(4):
            y = 0.06 + k * 0.17
            S(cv, poly([(0.5 + side * 0.52, y), (0.5 + side * 0.13, 0.30 + k * 0.08), (0.5 + side * 0.13, 0.32 + k * 0.08), (0.5 + side * 0.52, y + 0.03)]), '#f07a1a', bv=0.004, gl=0.4, sh=0.3)
            for j in range(3):                                                         # wrapped pallets on each level
                t0, t1 = j / 3 + 0.04, (j + 1) / 3 - 0.02
                xs0, xs1 = 0.5 + side * (0.52 - 0.39 * t0), 0.5 + side * (0.52 - 0.39 * t1)
                h0, h1 = 0.15 * (1 - 0.7 * t0), 0.15 * (1 - 0.7 * t1)
                y0 = y + (0.30 + k * 0.08 - y) * t0
                y1 = y + (0.30 + k * 0.08 - y) * t1
                if k < 3:
                    S(cv, poly([(xs0, y0 + 0.002), (xs1, y1 + 0.002), (xs1, y1 + h1 * 0.95), (xs0, y0 + h0 * 0.95)]), vgrad('#e8eef2', '#9aa8b4', y0, y0 + h0), bv=0.006, gl=0.6, sh=0.2)
        for k, t_ in enumerate((0.0, 0.45, 0.8)):                                    # orange uprights down the aisle
            xu = 0.5 + side * (0.50 - 0.37 * t_)
            S(cv, rect(xu - 0.022 * (1 - 0.6 * t_), 0.04 + 0.26 * t_, xu + 0.022 * (1 - 0.6 * t_), 1.0 - 0.36 * t_), '#f07a1a', bv=0.004, gl=0.4, sh=0.3)
    # the yellow fork-lift truck in the aisle
    S(cv, rrect(0.36, 0.62, 0.62, 0.84, 0.03), vgrad('#ffd030', '#c8960a', 0.62, 0.84), bv=0.016, gl=0.6, sh=0.45)
    thin(cv, lines([((0.40, 0.62), (0.40, 0.44)), ((0.58, 0.62), (0.58, 0.44)), ((0.40, 0.44), (0.58, 0.44))], mw(0.016, 0.006)), '#2a2a2a', sh=0.3)
    D(cv, rect(0.42, 0.66, 0.56, 0.74), '#2a2a30')
    S(cv, rect(0.30, 0.80, 0.68, 0.84), '#3a3a40', bv=0.004, sh=0.2)
    for x in (0.38, 0.60):
        wheel(cv, x, 0.86, 0.04, col='#1a1a1a', spokes=0)
    S(cv, union(rect(0.33, 0.76, 0.36, 0.86), rect(0.62, 0.76, 0.65, 0.86)), '#5a5e66', bv=0.003, sh=0.2)
    S(cv, rect(0.30, 0.56, 0.68, 0.62), vgrad('#f0f4f8', '#a8b4c0', 0.56, 0.62), bv=0.006, gl=0.6, sh=0.3)   # a pallet on the forks


@building('atomic', 'interior', tod='night')
def hz_operational_research_section(cv):
    cv.fill(vgrad('#6a6a50', '#3a3a2a', 0.0, 1.0))
    S(cv, rect(0.06, 0.04, 0.70, 0.44), '#d8e4e4', bv=0.008, sh=0.4)                 # the convoy map pinned behind
    cv.over('#3a8a8a', rect(0.08, 0.06, 0.68, 0.42) * 0.55)
    cv.over('#c8b880', poly([(0.08, 0.06), (0.30, 0.06), (0.26, 0.20), (0.08, 0.26)]))
    for i in range(3):
        for j in range(4):
            D(cv, rect(0.36 + j * 0.06, 0.14 + i * 0.06, 0.39 + j * 0.06, 0.16 + i * 0.06), '#1a2a2a')
    cv.over('#c8282a', line([(0.20, 0.36), (0.60, 0.18)], mw(0.008, 0.003)))
    for x, y in ((0.07, 0.05), (0.69, 0.05)):
        D(cv, ell(x, y, 0.012), '#c8282a')
    S(cv, rect(0.0, 0.60, 1.0, 1.02), vgrad('#7a6a4a', '#4a3e2a', 0.6, 1.0), bv=0.004, sh=0.3)      # the desk
    gp = poly([(0.12, 0.92), (0.72, 0.92), (0.66, 0.62), (0.20, 0.62)])
    S(cv, gp, '#f6f6ee', bv=0.004, sh=0.35)                                            # the graph paper
    segs = [((0.12 + 0.6 * t + (0.20 - 0.12) * 0, 0.92), (0.20 + 0.46 * t, 0.62)) for t in np.linspace(0.05, 0.95, 12)]
    segs += [((0.12 + 0.08 * u, 0.92 - 0.30 * u), (0.72 - 0.06 * u, 0.92 - 0.30 * u)) for u in np.linspace(0.05, 0.95, 9)]
    cv.over('#5ab0b0', lines(segs, mw(0.004, 0.0016)) * gp * 0.8)
    pts = [(0.22, 0.86), (0.30, 0.80), (0.38, 0.78), (0.46, 0.72), (0.54, 0.70), (0.62, 0.66)]
    cv.over('#1a3a6a', line(pts, mw(0.008, 0.003)))
    for x, y in pts:
        D(cv, ell(x, y, 0.014), '#1a3a6a')
    S(cv, rot(rect(0.10, 0.94, 0.82, 0.985), 3, 0.46, 0.96), '#f2ead0', bv=0.006, gl=0.5, sh=0.35)   # the slide rule
    S(cv, rot(rect(0.30, 0.948, 0.50, 0.976), 3, 0.46, 0.96), '#e8dcc0', bv=0.003, gl=0.5, sh=0.1)
    cv.over('#2a2a2a', rot(lines([((x, 0.94), (x, 0.952)) for x in np.arange(0.12, 0.82, 0.02)], mw(0.004, 0.0016)), 3, 0.46, 0.96) * 0.7)
    # the desk lamp
    S(cv, ell(0.86, 0.66, 0.08, 0.025), '#2a2a2a', bv=0.006, sh=0.3)
    thin(cv, lines([((0.86, 0.66), (0.80, 0.48)), ((0.80, 0.48), (0.70, 0.40))], mw(0.016, 0.006)), '#2a2a2a', sh=0.3)
    S(cv, rot(union(ell(0.66, 0.42, 0.08, 0.05) * band(-9, 0.43), rect(0.58, 0.41, 0.74, 0.43)), -20, 0.66, 0.42), '#2a6a5a', bv=0.012, gl=0.6, sh=0.35)
    cv.add('#fff4c8', blur(poly([(0.60, 0.46), (0.74, 0.44), (0.80, 0.92), (0.20, 0.92)]), 0.03) * 0.3)


@building('information', 'industrial', tod='day')
def hz_distribution_centre(cv):
    # a vast flat white shed, a long row of loading docks, lorries backed up to them with their cabs towards us
    S(cv, rect(-0.02, 0.26, 1.02, 0.66), vgrad('#f4f6f8', '#b8c0c8', 0.26, 0.66), bv=0.008, gl=0.2, sh=0.4)
    S(cv, rect(-0.02, 0.24, 1.02, 0.28), '#2a5aa8', bv=0.004, sh=0.3)
    cv.over('#c8ced6', lines([((x, 0.28), (x, 0.66)) for x in np.arange(0.0, 1.0, 0.04)], mw(0.004, 0.0016)) * 0.5)
    for x in np.arange(0.06, 1.0, 0.125):
        D(cv, rect(x - 0.04, 0.42, x + 0.04, 0.62), '#4a5462', depth=-1)
        D(cv, rect(x - 0.05, 0.62, x + 0.05, 0.66), '#2a2a2a')
    S(cv, rect(-0.02, 0.66, 1.02, 0.70), '#8a8e96', bv=0.004, sh=0.3)
    for x in (0.185, 0.435, 0.685, 0.935):                                              # four lorries, cabs out
        S(cv, poly([(x - 0.05, 0.50), (x + 0.05, 0.50), (x + 0.075, 0.68), (x - 0.075, 0.68)]), vgrad('#ffffff', '#c8ccd2', 0.44, 0.64), bv=0.01, gl=0.3, sh=0.35)   # trailer roof running back
        S(cv, rrect(x - 0.075, 0.68, x + 0.075, 0.88, 0.02), vgrad('#3a6ac8', '#1a3a7a', 0.68, 0.88), bv=0.014, gl=0.6, sh=0.45)                            # cab
        D(cv, rrect(x - 0.06, 0.70, x + 0.06, 0.77, 0.01), '#bfe0f5', gl=0.8)
        D(cv, rect(x - 0.045, 0.80, x + 0.045, 0.82), '#c8ccd2')
        for k in (-1, 1):
            D(cv, ell(x + k * 0.055, 0.835, 0.013, 0.010), '#fff6c0')
        S(cv, union(rect(x - 0.075, 0.88, x - 0.045, 0.93), rect(x + 0.045, 0.88, x + 0.075, 0.93)), '#1a1a1a', bv=0.004, sh=0.3)
    cv.over('#6a6a68', band(0.92, 1.02) * 0.5)


@building('nanotech', 'orbit', limb_y=0.98)
def hz_propellant_transfer_bay(cv):
    cx, cy = 0.42, 0.46
    for a in (90, 210, 330):                                                           # three docking arms
        x1, y1 = cx + 0.36 * math.cos(math.radians(a)), cy - 0.32 * math.sin(math.radians(a))
        truss(cv, (cx, cy), (x1, y1), 0.04, col='#c8ccd2')
        S(cv, ell(x1, y1, 0.035), '#d8dce2', bv=0.01, gl=0.6, sh=0.3)
    S(cv, ring(cx, cy, 0.20, 0.16, 0.07), vgrad('#ffffff', '#8a929c', cy - 0.2, cy + 0.2), bv=0.03, gl=0.8, sh=0.4)    # the ring module
    D(cv, ring(cx, cy, 0.20, 0.16, 0.02), '#d8a84a', gl=0.9)
    S(cv, ell(cx, cy, 0.07), foil(cx - 0.07, 0, cx + 0.07, 0), bv=0.02, gl=0.9, sh=0.3)
    # the tanker docked at the lower-right arm, frosted hoses running to it
    tx, ty = cx + 0.36 * math.cos(math.radians(330)) + 0.12, cy - 0.32 * math.sin(math.radians(330)) + 0.10
    module_cyl(cv, tx, ty, 0.30, 0.07, ang=-30, col='#f2f2ee', band_='#d8a84a', windows=False)
    for k, c in ((0, '#e8f4ff'), (1, '#cfe8ff')):
        thin(cv, line(bez((cx + 0.10, cy + 0.10 + 0.03 * k), (cx + 0.30, cy + 0.36 + 0.03 * k), (tx - 0.06, ty + 0.0 + 0.03 * k), 14), mw(0.018, 0.007)), c, sh=0.2)
        cv.add('#ffffff', line(bez((cx + 0.10, cy + 0.10 + 0.03 * k), (cx + 0.30, cy + 0.36 + 0.03 * k), (tx - 0.06, ty + 0.03 * k), 14), mw(0.03, 0.012), soft=3) * 0.2)
    solar_wing(cv, 0.12, 0.14, 0.18, 0.08, ang=10)


@building('nanotech', 'orbit', limb_y=0.98)
def hz_orbital_transfer_vehicle_hangar(cv):
    # an open truss box: four corner girders and cross members; inside, a squat tug with a big engine bell and four tanks
    x0, x1, y0, y1, dx, dy = 0.10, 0.74, 0.18, 0.80, 0.14, -0.10
    for (a, b) in (((x0, y0), (x1, y0)), ((x0, y1), (x1, y1)), ((x0, y0), (x0, y1)), ((x1, y0), (x1, y1))):
        truss(cv, (a[0] + dx, a[1] + dy), (b[0] + dx, b[1] + dy), 0.03, col='#7a828c')
    for (px, py) in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        truss(cv, (px, py), (px + dx, py + dy), 0.03, col='#8a929c')
    cx, cy = 0.50, 0.46
    for (ox, oy) in ((-0.10, -0.08), (0.10, -0.08), (-0.10, 0.08), (0.10, 0.08)):    # four propellant tanks
        tank_ball(cv, cx + ox, cy + oy, 0.085)
    S(cv, rrect(cx - 0.07, cy - 0.12, cx + 0.07, cy + 0.12, 0.02), foil(cx - 0.07, 0, cx + 0.07, 0), bv=0.012, gl=0.9, sh=0.3)
    bell = poly([(cx - 0.05, cy + 0.14), (cx + 0.05, cy + 0.14), (cx + 0.13, cy + 0.34), (cx - 0.13, cy + 0.34)])
    S(cv, bell, vgrad('#c8ccd4', '#4a505a', cy + 0.14, cy + 0.34), bv=0.012, gl=0.8, sh=0.3)
    cv.glow(ell(cx, cy + 0.34, 0.12, 0.03), '#ff8a30', 0.06, 0.9)
    cv.over('#ffb060', ell(cx, cy + 0.34, 0.11, 0.022))
    for (a, b) in (((x0, y0), (x1, y0)), ((x0, y1), (x1, y1)), ((x0, y0), (x0, y1)), ((x1, y0), (x1, y1))):
        truss(cv, a, b, 0.035, col='#b8c0c8')


# ===================================================================================== wonders
@wonder('medieval', 'town', people='none', tod='day')
def hz_palazzo_datini(cv):
    if not ICON:
        # the splash: the painted upper room; Francesco Datini in a red hood dictates, the clerk writes, the courier waits
        cv.fill(vgrad('#e8d0a0', '#b89a6a', 0.0, 0.76))
        for x in np.arange(L0, L1, 0.3):                                             # faded wall paintings in panels
            D(cv, rect(x + 0.02, 0.08, x + 0.27, 0.40), '#d8b888', gl=0.1)
            fresco(cv, x + 0.02, 0.08, x + 0.27, 0.40)
        cv.over('#a85a3a', band(0.42, 0.45))
        cv.over(vgrad('#8a5a34', '#4a2e1a', 0.76, 1.0), band(0.76, 1.02))
        S(cv, rect(0.86, 0.10, 1.24, 0.76), '#6a4424', bv=0.008, sh=0.35)              # shelves of ledgers
        for r in range(4):
            for k in range(7):
                D(cv, rect(0.88 + k * 0.05, 0.14 + r * 0.155, 0.92 + k * 0.05, 0.27 + r * 0.155), ('#8a2a1a', '#3a4a2a', '#c8a060', '#5a3a2a')[(r + k) % 4])
        S(cv, union(rect(-0.26, 0.10, -0.06, 0.88), ell(-0.16, 0.10, 0.10, 0.06)), '#3a2414', bv=0.008, sh=0.3)       # the doorway
        figure(cv, -0.14, 0.92, 0.32, d=1, pose='stand', coat='#8a7a5a', legs='#5a4a3a', hat='hood', hatc='#6a5a3a')
        S(cv, rrect(-0.15, 0.66, -0.07, 0.74, 0.02), '#7a4a24', bv=0.006, sh=0.2)
        S(cv, rect(0.20, 0.64, 0.80, 0.70), '#7a5030', bv=0.008, gl=0.3, sh=0.4)          # the desk heaped with letters
        S(cv, rect(0.22, 0.70, 0.78, 0.92), '#5a3a22', bv=0.006, sh=0.3)
        for i, (x, y) in enumerate(((0.30, 0.635), (0.36, 0.632), (0.33, 0.615), (0.42, 0.636), (0.48, 0.634), (0.45, 0.616), (0.39, 0.598), (0.54, 0.636))):
            letter(cv, x, y, 0.07, ang=8 * ((i % 3) - 1))
        figure(cv, 0.12, 0.94, 0.40, d=1, pose='point', coat='#a8281e', robe='#8a1e18', hat='hood', hatc='#b8301e', skin=SKINS[0])
        figure(cv, 0.72, 0.94, 0.34, d=-1, pose='write', coat='#3a4a6a', legs='#3a3430', hat='skull', hatc='#2a2a2a')
        quill(cv, 0.62, 0.58, 0.10, ang=-30, ink=False)
        return
    # the icon: the Tuscan house of pale stone, faded painted figures on its front, arched doors below, deep eaves
    stone = '#e4d4b0'
    S(cv, rect(0.10, 0.20, 0.90, 0.88), vgrad(lighten(stone, 0.05), darken(stone, 0.18), 0.20, 0.88), bv=0.008, gl=0.1, sh=0.45)
    S(cv, poly([(0.04, 0.22), (0.10, 0.14), (0.90, 0.14), (0.96, 0.22)]), vgrad('#c8603a', '#8a3a24', 0.14, 0.22), bv=0.008, sh=0.35)
    cv.over('#5a3a22', lines([((x, 0.22), (x, 0.25)) for x in np.arange(0.12, 0.90, 0.04)], mw(0.008, 0.003)) * 0.7)
    for x in (0.26, 0.50, 0.74):                                                       # faded fresco figures between the windows
        fresco(cv, x - 0.07, 0.28, x + 0.07, 0.48, n=1)
    for x in (0.14, 0.38, 0.62, 0.86):
        D(cv, union(rect(x - 0.025, 0.30, x + 0.025, 0.44), ell(x, 0.30, 0.025)), '#3a2e26', depth=-1)
    cv.over('#c89a6a', band(0.52, 0.535) * rect(0.10, 0, 0.90, 1))
    for x in (0.24, 0.50, 0.76):                                                       # arched ground-floor doors in stone
        S(cv, union(rect(x - 0.09, 0.62, x + 0.09, 0.88), ell(x, 0.62, 0.09, 0.08) * band(-9, 0.625)), '#cdb88e', bv=0.008, sh=0.2)
        D(cv, union(rect(x - 0.065, 0.64, x + 0.065, 0.88), ell(x, 0.64, 0.065, 0.06) * band(-9, 0.645)), '#3a2618', depth=-1)
    cv.over('#a89a7a', band(0.88, 1.02))


def _gpo_evening(cv):
    for x in (-0.12, 1.12):                                                            # gas lamps
        thin(cv, line([(x, 0.92), (x, 0.56)], mw(0.012, 0.005)), '#2a2a2a')
        S(cv, poly([(x - 0.02, 0.56), (x + 0.02, 0.56), (x + 0.015, 0.50), (x - 0.015, 0.50)]), '#ffe0a0', bv=0.004, sh=0)
        cv.glow(ell(x, 0.53, 0.03), '#ffc860', 0.08, 0.9)
    mail_coach(cv, -0.08, 0.95, 0.30, d=-1)
    mail_coach(cv, 1.10, 0.95, 0.30, d=1)
    for x in (0.08, 0.92):
        figure(cv, x, 0.97, 0.22, d=1 if x > 0.5 else -1, pose='lift', coat='#c8202a', legs='#2a2a2e', hat='top')
    busts(cv, list(np.arange(-0.24, -0.12, 0.04)) + list(np.arange(1.14, 1.25, 0.04)), 0.98, 0.10, ['#2a2a3a', '#5a3a2a', '#3a4a3a'], hats=('top', 'bonnet', 'hair'))


@wonder('industrial', 'city', national=True, people='none', splash=_gpo_evening, tod='dusk')
def hz_capstone_courier(cv):
    stone = '#efeadc'
    S(cv, rect(lx(0.04), 0.36, rx_(0.04), 0.80), vgrad(lighten(stone, 0.04), darken(stone, 0.2), 0.36, 0.80), bv=0.008, gl=0.15, sh=0.45)   # the long front
    D(cv, union(*[rect(x - 0.015, 0.44, x + 0.015, 0.54) for x in np.arange(lx(0.08), rx_(0.04), 0.06) if not 0.24 < x < 0.76]), '#ffd890', depth=-1)
    D(cv, union(*[rect(x - 0.015, 0.62, x + 0.015, 0.72) for x in np.arange(lx(0.08), rx_(0.04), 0.06) if not 0.24 < x < 0.76]), '#ffd890', depth=-1)
    S(cv, poly([(0.22, 0.30), (0.50, 0.16), (0.78, 0.30)]), vgrad('#f4f0e6', '#c8c0ae', 0.16, 0.30), bv=0.01, gl=0.2, sh=0.4)    # pediment
    D(cv, poly([(0.28, 0.29), (0.50, 0.19), (0.72, 0.29)]), '#ddd6c6')
    S(cv, rect(0.22, 0.29, 0.78, 0.33), stone, bv=0.004, sh=0.3)
    D(cv, rect(0.26, 0.36, 0.74, 0.76), '#4a4038', depth=-1)
    cv.add('#ffc860', rect(0.28, 0.40, 0.72, 0.76) * 0.25)
    for x in np.linspace(0.26, 0.74, 6):                                               # the hexastyle Ionic portico
        column(cv, x, 0.35, 0.76, 0.04, col=stone)
    for k in range(3):                                                                 # the flight of steps
        S(cv, rect(0.20 - 0.03 * k, 0.76 + 0.025 * k, 0.80 + 0.03 * k, 0.79 + 0.025 * k), '#d8d2c2', bv=0.003, sh=0.25)
    if ICON:
        mail_coach(cv, 0.40, 0.97, 0.36, d=1, horses=1)


def _upu_terrace(cv):
    for x in (-0.18, -0.08, 1.08, 1.18):                                               # tall poles of the many nations (bare poles, no flags)
        thin(cv, line([(x, 0.90), (x, 0.30)], mw(0.01, 0.004)), '#d8d8d0')
        S(cv, ell(x, 0.30, 0.008), GOLD, bv=0.003, sh=0)
    busts(cv, list(np.arange(-0.24, -0.02, 0.05)) + list(np.arange(1.04, 1.25, 0.05)), 0.98, 0.11, ['#f2ece0', '#2a2a3a', '#7a3a3a', '#e8e0d0'], hats=('boater', 'bonnet', 'hair'))


@wonder('industrial', 'mountain', people='none', splash=_upu_terrace, tod='day', ground='#6a9a48')
def hz_upu_monument(cv):
    bronze = '#4a7a5e'
    cv.over('#f4f8fc', poly([(lx(-0.02), 0.62), (0.20, 0.58), (0.40, 0.62), (0.60, 0.57), (0.80, 0.61), (rx_(-0.02), 0.58), (rx_(-0.02), 0.64), (lx(-0.02), 0.64)]) * 0.7)  # alpine snow
    S(cv, union(ell(0.5, 0.92, 0.40, 0.05), rect(0.10, 0.86, 0.90, 0.92)), '#9a9890', bv=0.008, sh=0.4)          # the basin
    cv.over('#6aa8c8', ell(0.5, 0.88, 0.36, 0.035))
    rock = poly([(0.30, 0.88), (0.34, 0.70), (0.40, 0.62), (0.44, 0.48), (0.56, 0.48), (0.60, 0.62), (0.68, 0.72), (0.70, 0.88)])
    S(cv, rock, vgrad('#a8a49a', '#5a5850', 0.48, 0.88), bv=0.02, gl=0.2, sh=0.4)    # the granite rock
    cv.over('#4a4840', lines([((0.40, 0.66), (0.46, 0.80)), ((0.58, 0.60), (0.54, 0.80)), ((0.48, 0.52), (0.50, 0.70))], mw(0.008, 0.003)) * rock * 0.6)
    S(cv, union(ell(0.5, 0.46, 0.08, 0.05), poly([(0.44, 0.50), (0.56, 0.50), (0.53, 0.38), (0.47, 0.38)])), bronze, bv=0.012, gl=0.4, sh=0.3)   # the column of clouds
    S(cv, ell(0.5, 0.26, 0.13), rgrad(0.46, 0.22, 0.2, '#7aaa8a', '#2a4a3a'), bv=0.03, gl=0.6, sh=0.4)          # the globe
    cv.over('#2a4a3a', union(ring(0.5, 0.26, 0.13, 0.04, mw(0.008, 0.003)), ring(0.5, 0.26, 0.05, 0.13, mw(0.008, 0.003))) * 0.6)
    for x, d in ((0.30, 1), (0.50, 1), (0.70, -1)):                                     # the five continents (three seen) pass letters round it
        y = 0.40 if x != 0.50 else 0.44
        P = figure(cv, x, y + 0.10, 0.20, d=d, pose='lift' if x != 0.5 else 'stand', coat=bronze, robe=bronze, skin=bronze, hat='long', hatc='#3a6048')
        hx, hy = P['a1'][1]
        letter(cv, hx, hy - 0.01, 0.05, ang=10 * d)
    for x in (0.38, 0.62):
        figure(cv, x, 0.42, 0.14, d=1 if x < 0.5 else -1, pose='lift', coat='#3e6850', robe='#3e6850', skin='#3e6850', hat='long', hatc='#2e4e3c')


def _bawdsey_lawn(cv):
    S(cv, rect(1.00, 0.70, 1.18, 0.86), '#8a6a44', bv=0.008, sh=0.35)                  # the wooden receiver hut, a screen inside
    S(cv, poly([(0.98, 0.71), (1.09, 0.64), (1.20, 0.71)]), '#5a4a3a', bv=0.006, sh=0.3)
    D(cv, rect(1.03, 0.74, 1.11, 0.82), '#1a2a1a', depth=-1)
    cv.over('#7aff8a', line([(1.04, 0.79), (1.06, 0.79), (1.065, 0.765), (1.07, 0.79), (1.10, 0.79)], mw(0.006, 0.003)))
    cv.glow(rect(1.03, 0.74, 1.11, 0.82), '#5aff6a', 0.02, 0.4)
    figure(cv, 0.96, 0.92, 0.22, d=1, pose='bend', coat='#7a6a4a', legs='#4a4a4a', hat='hair')
    figure(cv, 1.22, 0.93, 0.23, d=-1, pose='stand', coat='#4a5a7a', legs='#4a5a7a', hat='cap', hatc='#3a4a6a')
    figure(cv, -0.08, 0.93, 0.22, d=1, pose='point', coat='#6a5a3a', legs='#3a3a3a', hat='hair')


@wonder('atomic', 'coast', people='none', splash=_bawdsey_lawn, tod='day', horizon=0.66)
def hz_bawdsey_manor(cv):
    brick = '#b05038'
    for x, h in ((0.14, 0.62), (0.30, 0.70), (0.84, 0.66)) + (() if ICON else ((-0.14, 0.62), (1.10, 0.68))):   # the masts behind
        lattice_mast(cv, x, 0.70, h, 0.07)
    S(cv, poly([(lx(-0.02), 0.70), (rx_(-0.02), 0.68), (rx_(-0.02), 0.80), (lx(-0.02), 0.82)]), '#6a9a48', bv=0.01, sh=0.2)   # the lawn on the cliff top
    S(cv, poly([(lx(-0.02), 0.82), (rx_(-0.02), 0.80), (rx_(-0.02), 0.86), (lx(-0.02), 0.90)]), '#c8a87a', bv=0.01, sh=0.3)   # the low cliff
    b = house(cv, 0.52, 0.72, 0.50, 0.24, wall=brick, roof='gable', roofc='#5a4a42', rh=0.06, courses='brick', windows='rows', storeys=2, door=True)
    for x, h, w in ((0.26, 0.38, 0.11), (0.78, 0.34, 0.10), (0.54, 0.30, 0.08)):       # turrets
        S(cv, rect(x - w / 2, 0.72 - h, x + w / 2, 0.72), vgrad(lighten(brick, 0.1), darken(brick, 0.22), 0.72 - h, 0.72), bv=0.008, sh=0.4)
        S(cv, union(*[rect(x - w / 2 + k * w / 3, 0.72 - h - 0.025, x - w / 2 + k * w / 3 + w / 6, 0.72 - h + 0.002) for k in range(3)]), brick, bv=0.004, sh=0.2)
        D(cv, union(rect(x - 0.012, 0.72 - h + 0.05, x + 0.012, 0.72 - h + 0.10), rect(x - 0.012, 0.72 - h * 0.45, x + 0.012, 0.72 - h * 0.45 + 0.05)), '#2a2a36', depth=-1)
    S(cv, union(poly([(0.71, 0.38), (0.78, 0.30), (0.85, 0.38)])), '#4a4a52', bv=0.006, sh=0.3)


# ===================================================================================== units
@unit('country', 'medieval', tod='day')
def hz_company_courier(cv):
    # a merchant company's rider at a quick trot: short travelling cloak, felt hat, a pouch slung across the chest
    A = horse(cv, 0.48, 0.92, 0.46, d=1, col='#6a4428', legs='trot', head='fwd', tail='flow')
    sx, sy = A['back']
    S(cv, poly([(sx - 0.06, sy - 0.01), (sx + 0.06, sy - 0.01), (sx + 0.05, sy + 0.07), (sx - 0.05, sy + 0.07)]), '#2a4a2a', bv=0.008, sh=0.2)
    rs = 0.46
    P = person(cv, sx + 0.01, sy + rs * 0.40, rs, d=1, pose=RIDE, coat='#7a2a24', legs='#4a3a2a', head='none', cape='#5a3a2a', wang=60)
    hx, hy = P['h']
    S(cv, union(ell(hx, hy - rs * 0.05, rs * 0.12, rs * 0.025), ell(hx, hy - rs * 0.08, rs * 0.07, rs * 0.05) * band(-9, hy - rs * 0.05)), '#4a3a2a', bv=0.006, gl=0.3, sh=0)   # felt hat
    n_, p_ = P['n'], P['p']
    thin(cv, line([(n_[0] - 0.02, n_[1] + 0.005), (p_[0] + 0.03, p_[1] - 0.03)], mw(0.012, 0.005)), '#3a2414', sh=0.1)       # the strap across the chest
    S(cv, rrect(p_[0] - 0.005, p_[1] - 0.05, p_[0] + 0.07, p_[1] + 0.01, 0.012), '#a8703a', bv=0.008, gl=0.4, sh=0.3)      # the pouch
    D(cv, ell(p_[0] + 0.032, p_[1] - 0.03, 0.008), GOLD)


@unit('space', 'nanotech')
def hz_propellant_tender(cv):
    # a stubby tender round a long spine: four round tanks, a gold-foil bus, a folded robot arm, small thrusters
    ang = -14
    pts = tp([(-0.42, 0.0), (0.40, 0.0)], 0.5, 0.52, 1.0, ang)
    truss(cv, pts[0], pts[1], 0.05, col='#c8ccd2')
    for t in (-0.26, -0.10, 0.06, 0.22):
        x, y = tp([(t, 0.0)], 0.5, 0.52, 1.0, ang)[0]
        tank_ball(cv, x, y, 0.082)
    bx, by = tp([(0.38, 0.0)], 0.5, 0.52, 1.0, ang)[0]
    S(cv, rot(rrect(bx - 0.07, by - 0.08, bx + 0.07, by + 0.08, 0.015), ang, bx, by), foil(bx - 0.07, 0, bx + 0.07, 0), bv=0.012, gl=0.9, sh=0.35)
    D(cv, rot(rect(bx + 0.02, by - 0.05, bx + 0.05, by - 0.02), ang, bx, by), '#1a2a4a')
    for k in (-1, 1):
        solar_wing(cv, bx - 0.02, by + k * 0.16, 0.08, 0.16, ang=ang + 90, col='#2a4fb3')
    ax, ay = tp([(-0.02, -0.10)], 0.5, 0.52, 1.0, ang)[0]                            # the folded arm
    thin(cv, lines([((ax - 0.10, ay + 0.03), (ax + 0.06, ay - 0.06)), ((ax + 0.06, ay - 0.06), (ax + 0.18, ay - 0.02))], mw(0.022, 0.009)), '#f2f2ee', sh=0.3)
    for (x, y) in ((ax - 0.10, ay + 0.03), (ax + 0.06, ay - 0.06)):
        S(cv, ell(x, y, 0.018), '#3a3e46', bv=0.004, gl=0.6, sh=0.2)
    rx0, ry0 = tp([(-0.44, 0.0)], 0.5, 0.52, 1.0, ang)[0]
    S(cv, rot(poly([(rx0, ry0 - 0.03), (rx0, ry0 + 0.03), (rx0 - 0.06, ry0 + 0.05), (rx0 - 0.06, ry0 - 0.05)]), ang, rx0, ry0), '#8a929c', bv=0.006, gl=0.6, sh=0.3)
    cv.glow(ell(rx0 - 0.07, ry0 + 0.015, 0.02), '#7ab8ff', 0.04, 0.8)
    K.planet(cv, 0.84, 0.18, 0.08, 'moon')


if __name__ == '__main__':
    run(__name__, ICONS, 'r11_ru')
