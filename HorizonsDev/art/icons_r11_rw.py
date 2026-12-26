"""Round 11 "Grandeur" - thread RW, the Sword: military schools and staffs from the Campus Martius to an orbital
command (14 buildings, 5 of them World / National Wonders with splashes, + 2 spare unit buttons restored from the
review's dropped list: Condottieri, Mechanized Corps).

    python icons_r11_rw.py [ids] [--procs 4]                                -> art/out/r11_rw/icon, big, sheets, lint
    $env:PAINT_MODE='splash'; python icons_r11_rw.py; Remove-Item Env:PAINT_MODE     -> the 5 splashes

Painter r11-art-b1, 2026-11-28. Wonders hand-drawn as themselves. figure() is copied from icons_r11_wm (never
imported); rider() seats a figure on the saddle line (the kit's riding pose stands too high, ART_FIXLIST 2).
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
    'work': dict(h=(0.10, 0.80), n=(0.07, 0.70), p=(-0.02, 0.44), l1=[(0.10, 0.24), (0.14, 0.0)], l2=[(-0.04, 0.23), (-0.08, 0.0)],
                 a1=[(0.16, 0.54), (0.28, 0.46)], a2=[(0.12, 0.54), (0.24, 0.42)]),
    'point': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                  a1=[(0.16, 0.76), (0.32, 0.84)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
    'look': dict(h=(-0.02, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                 a1=[(0.06, 0.62), (0.08, 0.47)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
    'fence': dict(h=(0.06, 0.88), n=(0.04, 0.77), p=(-0.02, 0.45), l1=[(0.12, 0.24), (0.20, 0.0)], l2=[(-0.08, 0.22), (-0.17, 0.0)],
                  a1=[(0.14, 0.62), (0.26, 0.68)], a2=[(0.12, 0.64), (0.18, 0.56)]),
    'gallop': dict(h=(0.06, 0.88), n=(0.04, 0.77), p=(-0.02, 0.45), l1=[(0.12, 0.24), (0.20, 0.0)], l2=[(-0.08, 0.22), (-0.17, 0.0)],
                   a1=[(0.14, 0.62), (0.26, 0.68)], a2=[(0.12, 0.64), (0.18, 0.56)]),
}
HATM_KINDS = ('top', 'boater', 'bowler', 'wig', 'toque', 'basin', 'bonnet', 'long', 'bun', 'coif', 'veil', 'skull', 'futou', 'tonsure', 'feather')


def figure(cv, cx, base, s, d=1, pose='stand', coat='#7a3a2a', legs=None, robe=None, skin=None, hat='hair', hatc=None, armc=None, sh=0.2):
    """A person (copied from icons_r11_wm.figure): round-8 hats, extra poses, robe = a long robe / greatcoat to the feet."""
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
        if callable(hat):
            hat(P)
        elif hat in HEADGEAR and hat not in ('none',):
            headgear(cv, hat, hx, hy, s, d, hatc)
        elif top is not None:
            KP.put_on(cv, hat, top, hc, hx, hy, hr, d, skin)
    _fig(cv, P, s, coat, legc=legs, armc=armc, skin=skin, feet='#2a2018', mid=mid, before=before)
    return P


RIDE = dict(p=(0.0, 0.0), n=(0.03, 0.36), h=(0.05, 0.48), l1=[(0.14, -0.13), (0.09, -0.34)],
            a1=[(0.10, 0.18), (0.21, 0.21)], a2=[(0.10, 0.20), (0.21, 0.18)])


def rider(cv, A, s, d=1, coat='#7a3a2a', legs=None, hat='hair', hatc=None, armour=None, skin=None, a1=None, a2=None, cape=None,
          saddle='#4a2a14', extra=None):
    """A rider SEATED on the saddle line of a horse drawn with horse() (A = its anchors): pelvis on the back, thigh
    along the flank, lower leg hanging. s = standing height of the rider (about 0.85 x the horse unit)."""
    bx, by = A['back']
    if saddle is not None:
        S(cv, poly([(bx - s * 0.16, by - s * 0.02), (bx + s * 0.16, by - s * 0.02), (bx + s * 0.13, by + s * 0.10), (bx - s * 0.13, by + s * 0.10)]),
          saddle, bv=0.008, gl=0.3, sh=0.15, ol=0.45)
    J = dict(RIDE)
    if a1:
        J['a1'] = a1
    if a2:
        J['a2'] = a2
    P, T = pz(bx - d * s * 0.02, by + s * 0.02, s, d, **J)
    skin = SKINS[1] if skin is None else skin
    hx, hy = P['h']

    def before():
        if cape is not None:
            n_ = P['n']
            S(cv, poly([(n_[0], n_[1]), (n_[0] - d * s * 0.26, n_[1] + s * 0.42), (n_[0] - d * s * 0.04, n_[1] + s * 0.40)]), cape, bv=0.01, gl=0.2, sh=0.2)

    def mid():
        if callable(hat):
            hat(P)
        elif hat in HATM_KINDS:
            b_, t_ = hat_m(hx, hy, s * 0.077, hat, d)
            S(cv, t_, hatc or HATC.get(hat, '#2a1e16'), bv=0.006, gl=0.3, sh=0, ol=0.45)
        elif hat and hat != 'none':
            headgear(cv, hat, hx, hy, s, d, hatc)
        if armour is not None:
            S(cv, torso_m((P['n'][0], P['n'][1] + s * 0.03), (P['p'][0], P['p'][1] - s * 0.06), s * 0.2, s * 0.16), armour, bv=s * 0.05, gl=0.8, sh=0, ol=0.5)
        if extra:
            extra(P)
    _fig(cv, P, s, coat, legc=legs, skin=skin, feet='#2a2018', mid=mid, before=before)
    return P


# ===================================================================================== thread motifs
def corinthian_helmet(cv, cx, cy, s, col='#c8963a', crest='#a8281e', d=1):
    """A Greek bronze Corinthian helmet in three-quarter side view, horse-hair crest on top (s = height)."""
    if crest:
        S(cv, union(ell(cx - d * s * 0.05, cy - s * 0.40, s * 0.36, s * 0.16) * band(-9, cy - s * 0.36), rect(cx - d * s * 0.06 - s * 0.04, cy - s * 0.44, cx - d * s * 0.06 + s * 0.04, cy - s * 0.28)),
          vgrad(lighten(crest, 0.15), darken(crest, 0.25), cy - s * 0.56, cy - s * 0.3), bv=s * 0.05, gl=0.3, sh=0.3)
        cv.over(darken(crest, 0.35), lines([((cx - d * s * (0.05 - 0.3 * t), cy - s * 0.5), (cx - d * s * (0.05 - 0.32 * t), cy - s * 0.38)) for t in np.linspace(-0.9, 0.9, 9)], mw(0.006, 0.002)) * 0.5)
    m = union(ell(cx, cy - s * 0.08, s * 0.30, s * 0.30) * band(-9, cy + s * 0.02),
              poly([(cx - d * s * 0.30, cy - s * 0.08), (cx - d * s * 0.34, cy + s * 0.34), (cx - d * s * 0.12, cy + s * 0.42), (cx - d * s * 0.04, cy + s * 0.12),
                    (cx + d * s * 0.10, cy + s * 0.14), (cx + d * s * 0.16, cy + s * 0.44), (cx + d * s * 0.30, cy + s * 0.40), (cx + d * s * 0.31, cy - s * 0.04)]))
    S(cv, m, rgrad(cx - s * 0.12, cy - s * 0.2, s * 0.7, lighten(col, 0.35), darken(col, 0.4)), bv=s * 0.08, gl=0.85, sh=0.45)
    eye = poly([(cx - d * s * 0.02, cy + s * 0.02), (cx + d * s * 0.22, cy - s * 0.02), (cx + d * s * 0.30, cy + s * 0.04), (cx + d * s * 0.20, cy + s * 0.10), (cx + d * s * 0.04, cy + s * 0.10)])
    D(cv, eye, '#1a120a', depth=-1)
    D(cv, rect(cx + d * s * 0.17 - s * 0.03, cy + s * 0.08, cx + d * s * 0.17 + s * 0.03, cy + s * 0.36), darken(col, 0.15))      # nose guard
    cv.over(darken(col, 0.45), arc(cx, cy - s * 0.06, s * 0.27, s * 0.27, 200, 340, mw(0.008, 0.003)) * 0.5)


def compasses(cv, cx, cy, s, ang=0.0, spread=26, col=BRASS):
    """A pair of brass dividers: hinge at the top, two pointed legs (s = length), rotated by ang (deg, CCW)."""
    hx, hy = cx, cy - s * 0.5
    a = math.radians(spread / 2)
    legs_ = [poly(tp([(0, -0.5), (k * 0.03, -0.46), (k * math.sin(a), 0.5 * math.cos(a) * 2 - 0.5), (k * (math.sin(a) - 0.015), 0.5 * math.cos(a) * 2 - 0.52)], cx, cy, s, ang)) for k in (-1, 1)]
    for m in legs_:
        S(cv, m, col, bv=0.004, gl=0.8, sh=0.35, ol=0.6)
    hp = tp([(0, -0.5)], cx, cy, s, ang)[0]
    S(cv, ell(hp[0], hp[1], s * 0.05), lighten(col, 0.1), bv=0.006, gl=0.9, sh=0.2)


def star_fort(cv, cx, cy, r, ink='#2a2420', fill=None, n=5, w=None, rot0=-90):
    """A bastioned trace (star fort) seen in plan: n pointed bastions around a polygon, a moat line outside."""
    w = w or mw(0.012, 0.005)
    pts = []
    for i in range(n):
        a0 = math.radians(rot0 + 360 * i / n)
        a1 = math.radians(rot0 + 360 * (i + 0.5) / n)
        b0 = math.radians(rot0 + 360 * i / n - 360 / n * 0.17)
        b1 = math.radians(rot0 + 360 * i / n + 360 / n * 0.17)
        pts += [(cx + r * 0.66 * math.cos(b0), cy + r * 0.66 * math.sin(b0)), (cx + r * 0.62 * math.cos(b0 - 0.08), cy + r * 0.62 * math.sin(b0 - 0.08)),
                (cx + r * math.cos(a0), cy + r * math.sin(a0)),
                (cx + r * 0.62 * math.cos(b1 + 0.08), cy + r * 0.62 * math.sin(b1 + 0.08)), (cx + r * 0.66 * math.cos(b1), cy + r * 0.66 * math.sin(b1)),
                (cx + r * 0.60 * math.cos(a1), cy + r * 0.60 * math.sin(a1))]
    if fill:
        cv.over(fill, poly(pts) * 0.9)
    cv.over(ink, line(pts + [pts[0]], w))
    cv.over(ink, ring(cx, cy, r * 1.12, r * 1.12, w * 0.6) * 0.6)
    cv.over(ink, regpoly(cx, cy, r * 0.3, n, math.radians(rot0)) * 0.35)


def eagle(cv, cx, cy, s, col='#2a2a2e', beak=GOLD):
    """An architectural eagle with spread wings (s = wingspan)."""
    wing = []
    for k in (-1, 1):
        pts = [(cx + k * s * 0.06, cy - s * 0.06), (cx + k * s * 0.22, cy - s * 0.24), (cx + k * s * 0.50, cy - s * 0.30), (cx + k * s * 0.44, cy - s * 0.14),
               (cx + k * s * 0.48, cy - s * 0.10), (cx + k * s * 0.38, cy - s * 0.0), (cx + k * s * 0.40, cy + s * 0.05), (cx + k * s * 0.26, cy + s * 0.06), (cx + k * s * 0.10, cy + s * 0.10)]
        wing.append(poly(pts))
    body = union(ell(cx, cy + s * 0.04, s * 0.08, s * 0.16), ell(cx, cy - s * 0.15, s * 0.06), poly([(cx - s * 0.08, cy + s * 0.14), (cx, cy + s * 0.30), (cx + s * 0.08, cy + s * 0.14)]))
    S(cv, union(wing[0], wing[1], body), vgrad(lighten(col, 0.25), darken(col, 0.2), cy - s * 0.3, cy + s * 0.3), bv=s * 0.03, gl=0.5, sh=0.35)
    S(cv, poly([(cx + s * 0.04, cy - s * 0.17), (cx + s * 0.13, cy - s * 0.14), (cx + s * 0.05, cy - s * 0.11)]), beak, bv=0.003, gl=0.6, sh=0)


def portico(cv, cx, base, w, h, n=4, col='#c8c4b8', ped=True, steps=0.03):
    """A classical portico: steps, n columns, entablature and a pediment. Returns the pediment's top y."""
    x0, x1 = cx - w / 2, cx + w / 2
    top = base - h
    if steps:
        S(cv, rect(x0 - 0.03, base - steps, x1 + 0.03, base + 0.004), lighten(col, 0.06), bv=0.006, sh=0.3)
        cv.over(darken(col, 0.3), lines([((x0 - 0.03, base - steps * t), (x1 + 0.03, base - steps * t)) for t in (0.33, 0.66)], mw(0.005, 0.002)) * 0.6)
    D(cv, rect(x0, top + 0.03, x1, base - steps), darken(col, 0.45), depth=-1)        # the shade behind the columns
    cw = w / (n * 2.2)
    for i in range(n):
        x = x0 + cw * 0.8 + i * (w - cw * 1.6) / max(1, n - 1)
        S(cv, rect(x - cw / 2, top + 0.03, x + cw / 2, base - steps), hgrad(lighten(col, 0.18), darken(col, 0.15), x - cw / 2, x + cw / 2), bv=0.004, gl=0.3, sh=0.25)
        D(cv, rect(x - cw * 0.7, top + 0.025, x + cw * 0.7, top + 0.04), lighten(col, 0.1))
    S(cv, rect(x0 - 0.01, top, x1 + 0.01, top + 0.03), col, bv=0.005, sh=0.3)
    pt = top
    if ped:
        pt = top - w * 0.2
        S(cv, poly([(x0 - 0.015, top + 0.002), (cx, pt), (x1 + 0.015, top + 0.002)]), vgrad(lighten(col, 0.12), darken(col, 0.1), pt, top), bv=0.008, sh=0.3)
        D(cv, poly([(x0 + 0.03, top - 0.006), (cx, pt + 0.025), (x1 - 0.03, top - 0.006)]), darken(col, 0.12), depth=-1)
    return pt


def shield_oval(cv, cx, cy, w, h, col='#a8281e', rim='#c8a050', d=1):
    m = ell(cx, cy, w / 2, h / 2)
    S(cv, m, hgrad(lighten(col, 0.2) if d > 0 else darken(col, 0.3), darken(col, 0.3) if d > 0 else lighten(col, 0.2), cx - w / 2, cx + w / 2), bv=w * 0.2, gl=0.5, sh=0.4)
    S(cv, ring(cx, cy, w / 2 - w * 0.05, h / 2 - w * 0.05, w * 0.1), rim, bv=0.003, gl=0.6, sh=0)
    D(cv, rect(cx - w * 0.06, cy - h * 0.42, cx + w * 0.06, cy + h * 0.42), darken(rim, 0.1))
    S(cv, ell(cx, cy, w * 0.16), lighten(rim, 0.15), bv=w * 0.05, gl=0.9, sh=0.15)


def trainee(cv, x, base, s, d=1, tunic='#e8dcc0', shield='#a8281e', skin=None):
    """A Roman recruit at sword drill: wooden sword forward, oval shield on the far arm."""
    P = figure(cv, x, base, s, d=d, pose='fence', coat=tunic, legs=skin or SKINS[2], skin=skin or SKINS[2], hat='hair')
    hx, hy = P['a1'][1]
    thin(cv, line([(hx, hy), (hx + d * s * 0.26, hy - s * 0.14)], mw(0.02, 0.008)), '#a07a4a', sh=0.25)
    sx, sy = P['a2'][1]
    shield_oval(cv, sx + d * s * 0.05, sy - s * 0.02, s * 0.22, s * 0.40, col=shield, d=d)
    return P


def tholos(cv, cx, base, w, col=MARBLE, roof='#b0533a'):
    """A small round temple: podium, ring of columns, a conical tiled roof."""
    h = w * 0.9
    S(cv, rect(cx - w * 0.55, base - w * 0.12, cx + w * 0.55, base), darken(col, 0.05), bv=0.006, sh=0.3)
    D(cv, rect(cx - w * 0.38, base - w * 0.12 - h * 0.62, cx + w * 0.38, base - w * 0.12), darken(col, 0.3), depth=-1)
    for t in np.linspace(-0.44, 0.44, 5):
        x = cx + t * w
        S(cv, rect(x - w * 0.045, base - w * 0.12 - h * 0.62, x + w * 0.045, base - w * 0.12), hgrad(lighten(col, 0.1), darken(col, 0.18), x - w * 0.045, x + w * 0.045), bv=0.003, sh=0.2)
    y = base - w * 0.12 - h * 0.62
    S(cv, rect(cx - w * 0.52, y - w * 0.07, cx + w * 0.52, y + 0.004), col, bv=0.004, sh=0.25)
    S(cv, ell(cx, y - w * 0.07, w * 0.55, h * 0.45) * band(-9, y - w * 0.07), vgrad(lighten(roof, 0.12), darken(roof, 0.25), y - h * 0.5, y), bv=0.01, gl=0.3, sh=0.3)


def map_board(cv, m, col='#c8c49a', ink='#5a5a3a'):
    """Paper map texture on a mask: pale paper, a few contour and river lines."""
    S(cv, m, col, bv=0.006, gl=0.2, sh=0.35)
    rng = cv.rng
    segs = []
    for _ in range(6):
        x, y = 0.1 + 0.8 * rng.random(), 0.1 + 0.8 * rng.random()
        r = 0.04 + 0.06 * rng.random()
        segs.append(ring(x, y, r * 1.3, r, mw(0.004, 0.0016)))
    cv.over(ink, union(*segs) * m * 0.35)


def arrow(cv, pts, w, col):
    """A thick map arrow along pts, arrowhead at the end."""
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    L = math.hypot(x1 - x0, y1 - y0) or 1
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy, ux
    tip = (x1 + ux * w * 1.4, y1 + uy * w * 1.4)
    head = poly([tip, (x1 + nx * w * 1.2, y1 + ny * w * 1.2), (x1 - nx * w * 1.2, y1 - ny * w * 1.2)])
    S(cv, union(taper(pts, w * 0.7, w), head), col, bv=w * 0.25, gl=0.3, sh=0.25, ol=0.5)


# ===================================================================================== Military Treatises (Classical)
@building('classical', 'interior')
def hz_hall_of_strategists(cv):
    S(cv, rect(-0.1, 0.0, 1.1, 0.64), vgrad('#b8583a', '#7a3020', 0.0, 0.64), bv=0, sh=0, ol=0)                # terracotta wall
    for y in (0.08, 0.56):                                                                                   # meander bands
        D(cv, rect(-0.1, y, 1.1, y + 0.05), '#1e140e')
        cv.over('#d8b07a', lines([((x, y + 0.04), (x, y + 0.012)) for x in np.arange(0.0, 1.0, 0.05)] +
                                 [((x, y + 0.012), (x + 0.03, y + 0.012)) for x in np.arange(0.0, 1.0, 0.05)], mw(0.008, 0.003)) * 0.9)
    S(cv, rect(0.02, 0.64, 0.98, 0.74), vgrad('#e2dccb', '#a8a090', 0.64, 0.74), bv=0.01, gl=0.3, sh=0.4)      # stone table
    S(cv, rect(0.06, 0.74, 0.94, 0.96), vgrad('#b8b0a0', '#7a7266', 0.74, 0.96), bv=0.01, sh=0.3)
    corinthian_helmet(cv, 0.50, 0.40, 0.46, col='#c8963a', crest='#a8281e')
    for ang, x in ((-16, 0.40), (16, 0.60)):                                                                 # two crossed rolled scrolls
        cy = 0.78
        m = rot(rect(x - 0.26, cy - 0.05, x + 0.26, cy + 0.05), ang, x, cy)
        S(cv, m, vgrad('#f6ecd0', '#b89a64', cy - 0.06, cy + 0.06), bv=0.03, gl=0.5, sh=0.45)
        for k in (-1, 1):
            ex, ey = x + k * 0.26 * math.cos(math.radians(ang)), cy - k * 0.26 * math.sin(math.radians(ang))
            S(cv, rot(ell(ex, ey, 0.022, 0.05), ang, ex, ey), '#d8c08a', bv=0.006, gl=0.3, sh=0.1)
            D(cv, rot(ring(ex, ey, 0.012, 0.03, mw(0.006, 0.002)), ang, ex, ey), '#8a6a3a')
        D(cv, rot(rect(x - 0.02, cy - 0.052, x + 0.02, cy + 0.052), ang, x, cy), '#a8281e')
        S(cv, ell(x, cy + 0.07, 0.02, 0.03), '#a8281e', bv=0.004, sh=0.1)


@wonder('classical', 'meadow', flank=['cypress'], tod='day', people='none', horizon=0.56,
        splash=lambda cv: _campus_splash(cv))
def hz_campus_martius(cv):
    hz = 0.56
    # the city on its hills behind: the Capitol's temple, walls, roofs
    S(cv, poly([(lx(), hz + 0.01), (0.10, hz - 0.08), (0.34, hz - 0.12), (0.52, hz - 0.05), (0.70, hz - 0.10), (rx_(), hz - 0.04), (rx_(), hz + 0.01)]), '#8aa070', bv=0.02, sh=0.1, ol=0.25)
    S(cv, rect(lx(), hz - 0.04, rx_(), hz + 0.01), '#c8b48a', bv=0.006, sh=0.15, ol=0.3)                         # the Servian wall
    cv.over('#8a7a5a', lines([((x, hz - 0.04), (x, hz - 0.055)) for x in np.arange(lx(), rx_(), 0.03)], mw(0.012, 0.005)) * 0.8)
    house(cv, 0.30, hz - 0.10, 0.14, 0.06, wall='#efe6d2', roof='gable', roofc='#b0533a', windows='none', door=False)
    for x in (0.25, 0.28, 0.31, 0.34):
        D(cv, rect(x - 0.006, hz - 0.155, x + 0.006, hz - 0.105), '#c8c0a8')
    # the Tiber curving through the plain
    river = poly(bez((lx() - 0.1, 0.66), (0.40, 0.58), (0.98 if ICON else 0.9, 0.64), 18) + bez((0.98 if ICON else 0.9, 0.70), (0.44, 0.66), (lx() - 0.1, 0.74), 18)[::1])
    if not ICON:
        river = union(river, poly([(0.9, 0.64), (XMAX + 0.1, 0.60), (XMAX + 0.1, 0.66), (0.9, 0.70)]))
    cv.over(vgrad('#9ad0f0', '#3a7ab0', 0.58, 0.74), river * 0.95)
    cv.add('#ffffff', lines([((0.12, 0.69), (0.22, 0.675)), ((0.52, 0.645), (0.64, 0.65))], mw(0.006, 0.002)) * 0.35)
    tholos(cv, 0.80, 0.62, 0.15)                                                                   # a round temple on the plain
    # the altar with its smoke
    S(cv, rect(0.52, 0.60, 0.58, 0.64), '#e8e0cc', bv=0.004, sh=0.25)
    cv.over('#e8e4dc', blur(union(ell(0.555, 0.56, 0.02), ell(0.565, 0.52, 0.025), ell(0.58, 0.47, 0.03)), 0.01) * 0.7)
    # two recruits at sword drill, each against his own wooden post (the palus) - art fix pass: they no longer face
    # each other, so no weapon is turned on a person
    for px in (0.42, 0.58):
        S(cv, union(rect(px - 0.026, 0.60, px + 0.026, 0.93), ell(px, 0.60, 0.026, 0.009)), vgrad('#b08a52', '#5a3a1e', 0.60, 0.93), bv=0.006, gl=0.3, sh=0.4)
        cv.over('#4a2e14', lines([((px - 0.024, y), (px + 0.024, y + 0.004)) for y in (0.66, 0.70, 0.79)], mw(0.005, 0.002)) * 0.6)
        S(cv, ell(px, 0.935, 0.055, 0.012), '#6a5a3a', bv=0.003, sh=0)
    trainee(cv, 0.22, 0.93, 0.40, d=1, tunic='#e8dcc0', shield='#a8281e')
    trainee(cv, 0.78, 0.93, 0.40, d=-1, tunic='#c8a070', shield='#3a5a8a')
    grass(cv, 0.86, 0.98, '#4a7a34', n=30, h=0.03, x0=lx(), x1=rx_())


def _campus_splash(cv):
    # horsemen at the gallop on the left, swimmers in the river, ranks of recruits on the right
    for i, x in enumerate((-0.18, 0.02)):
        A = horse(cv, x, 0.80, 0.16, d=1, col=('#6a4428', '#2a2220')[i], legs='gallop', head='fwd', tail='flow')
        rider(cv, A, 0.14, d=1, coat='#e8dcc0', legs=SKINS[2], skin=SKINS[2], a1=[(0.14, 0.24), (0.26, 0.30)])
    for x in (0.10, 0.16, 0.62):
        S(cv, ell(x, 0.665 + (x - 0.1) * 0.05, 0.012), SKINS[2], bv=0.004, sh=0, ol=0.4)
        cv.add('#ffffff', ring(x, 0.672 + (x - 0.1) * 0.05, 0.02, 0.006, 0.002) * 0.5)
    for j, x in enumerate(np.arange(1.04, 1.24, 0.05)):
        for r in range(2):
            trainee(cv, x + r * 0.02, 0.80 + r * 0.06, 0.15 + r * 0.02, d=-1, tunic=('#e8dcc0', '#c8a070')[(j + r) % 2], shield=('#a8281e', '#3a5a8a')[(j + r) % 2])


# ===================================================================================== Free Companies (Medieval)
@building('medieval', 'interior')
def hz_condotta_office(cv):
    S(cv, rect(0.56, 0.06, 0.90, 0.46), '#3a2a1a', bv=0.01, sh=0.3)                                       # a window onto the town
    S(cv, rect(0.59, 0.09, 0.87, 0.43), vgrad('#a8d0ec', '#e8e0c8', 0.09, 0.43), bv=0, sh=0, ol=0.3)
    house(cv, 0.68, 0.43, 0.12, 0.14, wall='#d89a6a', roof='gable', roofc=TILE, windows='rows', door=False)
    S(cv, rect(0.77, 0.16, 0.81, 0.43), '#c88a5a', bv=0.004, sh=0.2)                                         # a tower
    D(cv, rect(0.725, 0.06, 0.735, 0.46), '#3a2a1a')
    S(cv, rect(-0.1, 0.60, 1.1, 1.1), vgrad('#7a4a26', '#3a2010', 0.60, 1.0), bv=0.01, gl=0.3, sh=0.3)        # the desk
    m = poly([(0.08, 0.66), (0.62, 0.62), (0.68, 0.90), (0.12, 0.94)])                                         # the contract
    S(cv, m, vgrad('#f4e8c8', '#d8c498', 0.62, 0.94), bv=0.008, gl=0.2, sh=0.4)
    cv.over('#6a4a2a', lines([((0.14 + 0.01 * i, 0.70 + 0.035 * i), (0.56 + 0.01 * i, 0.67 + 0.035 * i)) for i in range(5)], mw(0.007, 0.003)) * m * 0.55)
    S(cv, union(poly([(0.40, 0.86), (0.36, 0.98), (0.40, 0.96), (0.42, 0.99), (0.44, 0.86)])), '#a8281e', bv=0.004, sh=0.2)   # ribbon
    S(cv, ell(0.42, 0.85, 0.06), rgrad(0.40, 0.83, 0.08, '#e04a3a', '#7a1010'), bv=0.02, gl=0.6, sh=0.35)                   # wax seal
    D(cv, ring(0.42, 0.85, 0.035, 0.035, mw(0.008, 0.003)), '#7a1414')
    quill(cv, 0.22, 0.52, 0.34, ang=-62)
    S(cv, union(rect(0.10, 0.60, 0.20, 0.66), ell(0.15, 0.60, 0.05, 0.015)), '#2a2a30', bv=0.008, gl=0.6, sh=0.3)          # inkwell
    # the money pouch, coins spilling
    S(cv, union(ell(0.84, 0.74, 0.11, 0.10), poly([(0.79, 0.62), (0.89, 0.62), (0.86, 0.68), (0.82, 0.68)])), vgrad('#a8743a', '#5a3818', 0.6, 0.84), bv=0.03, gl=0.3, sh=0.4)
    D(cv, rect(0.80, 0.66, 0.88, 0.68), '#3a2010')
    coins(cv, 0.76, 0.88, 0.10)
    # a steel gauntlet laid on the contract's corner
    S(cv, union(rrect(0.52, 0.72, 0.70, 0.82, 0.03), poly([(0.66, 0.70), (0.80, 0.72), (0.80, 0.80), (0.66, 0.84)])), vgrad('#e4e8ee', '#7a828c', 0.7, 0.84), bv=0.02, gl=0.9, sh=0.4)
    for i in range(4):
        S(cv, rrect(0.47 - 0.006 * i, 0.725 + i * 0.022, 0.54, 0.743 + i * 0.022, 0.008), '#c8ccd4', bv=0.006, gl=0.9, sh=0.2)
    cv.over('#5a626c', lines([((0.60, 0.72), (0.60, 0.82)), ((0.64, 0.715), (0.64, 0.825))], mw(0.006, 0.0025)) * 0.6)


def bronze_statue(cv, cx, base, u, d=1, col='#56684c'):
    """Gattamelata: an armoured, bare-headed captain on a heavy war-horse whose raised forefoot rests on a ball."""
    A = horse(cv, cx, base, u, d=d, col=col, shade=darken(col, 0.45), mane=darken(col, 0.35), legs='walk', head='high', tail='hang', bridle='#26301e')
    fx, fy = cx + d * 0.31 * u, base - 0.13 * u
    S(cv, ell(fx + d * 0.01 * u, base - 0.062 * u, 0.065 * u), rgrad(fx - 0.02 * u, base - 0.09 * u, 0.12 * u, lighten(col, 0.3), darken(col, 0.4)), bv=0.01, gl=0.7, sh=0.3)
    P = rider(cv, A, u * 0.86, d=d, coat=col, legs=col, skin='#62745a', hat='hair', hatc='#3a4632', armour='#6a7c5e',
              saddle='#45523c', a1=[(0.14, 0.20), (0.24, 0.12)], a2=[(0.10, 0.20), (0.20, 0.20)])
    hx, hy = P['a1'][1]
    thin(cv, line([(hx, hy), (hx + d * u * 0.20, hy + u * 0.10)], mw(0.016, 0.006)), lighten(col, 0.1), sh=0.2)                  # the baton
    cv.add('#e8f0d0', blur(union(ell(*A['withers'], 0.04 * u * 2), ell(*A['rump'], 0.05 * u * 2)), 0.01) * 0.12)
    return A


@wonder('medieval', 'town', flank=['town'], tod='day', people='none', ground='#c8b490', splash=lambda cv: _gattamelata_splash(cv))
def hz_gattamelata(cv):
    if not ICON:
        # the Basilica of Saint Anthony behind: brick front, a row of domes, two slender bell towers
        S(cv, rect(-0.30, 0.34, 0.30, 0.74), vgrad('#c87a5a', '#8a4a32', 0.34, 0.74), bv=0.01, sh=0.25)
        S(cv, poly([(-0.32, 0.345), (0.0, 0.22), (0.32, 0.345)]), '#b0603e', bv=0.01, sh=0.25)
        for x, r in ((-0.20, 0.07), (-0.02, 0.09), (0.16, 0.07), (-0.10, 0.06), (0.08, 0.06)):
            S(cv, ell(x, 0.30, r, r * 0.9) * band(-9, 0.30), vgrad('#a8b0b0', '#5a6a6a', 0.2, 0.3), bv=0.01, gl=0.5, sh=0.2)
            S(cv, rect(x - 0.008, 0.30 - r * 0.9 - 0.04, x + 0.008, 0.30 - r * 0.9), '#e8e0d0', bv=0.003, sh=0.1)
        for x in (-0.30, 0.30):
            S(cv, rect(x - 0.02, 0.10, x + 0.02, 0.74), '#c87a5a', bv=0.006, sh=0.25)
            S(cv, poly([(x - 0.025, 0.10), (x, 0.03), (x + 0.025, 0.10)]), '#7a8a8a', bv=0.004, sh=0.2)
        for x in (-0.12, 0.0, 0.12):
            D(cv, union(rect(x - 0.035, 0.56, x + 0.035, 0.74), ell(x, 0.56, 0.035)), '#3a2018', depth=-1)
        D(cv, ell(0.0, 0.44, 0.05), '#e8d8b0')
    else:
        for x, r in ((0.10, 0.10), (0.30, 0.12), (0.92, 0.10)):              # domes of the Santo, hazy
            cv.over('#b0a8a0', ell(x, 0.56, r, r * 0.9) * band(-9, 0.56) * 0.6)
        cv.over('#c09078', rect(0.0, 0.52, 1.0, 0.74) * 0.55)
    # the tall pedestal: plinth, shaft with blind doors, cornice
    stone = '#e2dcc8'
    S(cv, rect(0.26, 0.585, 0.74, 0.625), stone, bv=0.006, sh=0.3)
    S(cv, rect(0.30, 0.625, 0.70, 0.90), vgrad(lighten(stone, 0.05), darken(stone, 0.15), 0.625, 0.90), bv=0.01, gl=0.2, sh=0.35)
    S(cv, rect(0.25, 0.90, 0.75, 0.97), darken(stone, 0.05), bv=0.008, sh=0.3)
    for x in (0.40, 0.60):
        D(cv, union(rect(x - 0.045, 0.69, x + 0.045, 0.88), ell(x, 0.69, 0.045, 0.03)), darken(stone, 0.2), depth=-1)
    bronze_statue(cv, 0.46, 0.585, 0.45, d=1)


def _gattamelata_splash(cv):
    figure(cv, -0.12, 0.98, 0.20, d=1, pose='look', coat='#5a4a3a', robe='#5a4a3a', hat='hair')                      # a friar
    figure(cv, -0.04, 0.98, 0.21, d=1, pose='point', coat='#a8281e', legs='#2a3a6a', hat='beret', hatc='#2a2a3a')
    figure(cv, 1.06, 0.98, 0.20, d=-1, pose='look', coat='#2a5a3a', robe='#2a5a3a', hat='coif', hatc='#e8e0d0')
    for x in (1.15, 1.21):                                                                                         # two soldiers
        P = figure(cv, x, 0.98, 0.21, d=-1, pose='stand', coat='#8a2a2a', legs='#c8ccd4', hat='kettle', hatc='#a0a8b0')
        thin(cv, line([(P['a1'][1][0], P['a1'][1][1] + 0.05), (P['a1'][1][0] - 0.01, P['a1'][1][1] - 0.22)], 0.005), '#6a4a2a', sh=0.2)


# ===================================================================================== Pike Squares (Medieval)
@building('medieval', 'town', tod='day', ground='#b8a070')
def hz_pike_yard(cv):
    S(cv, rect(-0.1, 0.40, 1.1, 0.80), vgrad('#9a7a52', '#5a422a', 0.40, 0.80), bv=0.006, sh=0.3)            # timber fence
    cv.over('#3a2a1a', lines([((x, 0.40), (x, 0.80)) for x in np.arange(0.0, 1.05, 0.085)], mw(0.008, 0.003)) * 0.6)
    for x in (0.04, 0.50, 0.96):
        S(cv, rect(x - 0.025, 0.34, x + 0.025, 0.82), '#6a4a2a', bv=0.006, sh=0.3)
    # the rack: two rails and fifteen pikes standing in it, leaning a little
    pikes = []
    for i, x in enumerate(np.linspace(0.14, 0.86, 13)):
        lean = 0.012 * ((i % 3) - 1)
        top = 0.08 + 0.03 * ((i * 7) % 3)
        pikes.append((x, top, lean))
    for x, top, lean in pikes:
        thin(cv, line([(x, 0.86), (x + lean, top + 0.05)], mw(0.016, 0.006)), '#b08a58', sh=0.25)
        S(cv, poly([(x + lean - 0.012, top + 0.06), (x + lean, top - 0.02), (x + lean + 0.012, top + 0.06)]), '#d8dde4', bv=0.004, gl=0.9, sh=0.2)
        D(cv, rect(x + lean - 0.008, top + 0.06, x + lean + 0.008, top + 0.10), '#5a5e66')
    for y in (0.56, 0.80):
        S(cv, rect(0.08, y, 0.92, y + 0.035), '#7a5432', bv=0.006, gl=0.3, sh=0.35)
    for x in (0.10, 0.90):
        S(cv, rect(x - 0.02, 0.54, x + 0.02, 0.90), '#5a3c22', bv=0.006, sh=0.3)
    S(cv, rrect(0.62, 0.84, 0.96, 0.96, 0.02), vgrad('#f0d878', '#b8963a', 0.84, 0.96), bv=0.014, gl=0.3, sh=0.4)    # a straw bale
    cv.over('#8a6a2a', lines([((0.62, 0.88), (0.96, 0.88)), ((0.62, 0.92), (0.96, 0.92))], mw(0.006, 0.0025)) * 0.5)


# ===================================================================================== Military Drill (Renaissance)
@building('renaissance', 'country', tod='day', ground='#d8c08a')
def hz_drill_ground(cv):
    house(cv, 0.50, 0.62, 1.2, 0.12, wall='#e8dcc0', roof='hip', roofc='#7a5a4a', rh=0.07, windows='rows', door=False, storeys=1)   # the barracks
    for row, (base, s, n) in enumerate(((0.74, 0.27, 7), (0.84, 0.31, 6))):
        xs = np.linspace(0.14, 0.86, n) + (0.0 if row else 0.0)
        for x in xs:
            figure(cv, x, base, s, d=1 if False else -1, pose='shoulder', coat='#22386a', legs='#f0ece0', hat='tricorn')
            P = POSES['shoulder']
            hx, hy = x - s * 0.06, base - s * 0.76
            S(cv, taper([(hx + s * 0.02, hy + s * 0.16), (hx + s * 0.12, hy - s * 0.42)], s * 0.035, s * 0.022), '#3a3a40', bv=0.003, gl=0.6, sh=0.2)
    P = figure(cv, 0.80, 0.97, 0.40, d=-1, pose='point', coat='#22386a', legs='#f0ece0', hat='tricorn')        # the sergeant
    D(cv, rect(P['p'][0] - 0.03, P['p'][1] - 0.02, P['p'][0] + 0.03, P['p'][1] - 0.005), '#f0ece0')
    thin(cv, line([(0.86, 0.97), (0.86, 0.52)], mw(0.014, 0.005)), '#6a4a2a', sh=0.25)                           # his spontoon
    S(cv, poly([(0.85, 0.53), (0.86, 0.46), (0.87, 0.53)]), '#d8dde4', bv=0.003, gl=0.8, sh=0.2)


def leaded_window(cv, x0, y0, x1, y1, arch=True, frame='#e8e0d0'):
    m = union(rect(x0, y0 + (x1 - x0) / 2, x1, y1), ell((x0 + x1) / 2, y0 + (x1 - x0) / 2, (x1 - x0) / 2)) if arch else rect(x0, y0, x1, y1)
    S(cv, m, vgrad('#f4f8f0', '#b8ccd4', y0, y1), bv=0.006, gl=0.6, sh=0.2, ol=0.5)
    st = (x1 - x0) / 5
    segs = [((x, y0), (x + (y1 - y0), y1)) for x in np.arange(x0 - (y1 - y0), x1, st)] + [((x, y0), (x - (y1 - y0), y1)) for x in np.arange(x0, x1 + (y1 - y0), st)]
    cv.over('#5a5a60', lines(segs, mw(0.004, 0.0015)) * m * 0.55)
    D(cv, rect((x0 + x1) / 2 - 0.006, y0, (x0 + x1) / 2 + 0.006, y1), frame)
    cv.add('#fff8e0', blur(m, 0.03) * 0.25)


@wonder('renaissance', 'interior', people='none', splash=lambda cv: _duytsche_splash(cv))
def hz_duytsche_mathematique(cv):
    if ICON:
        leaded_window(cv, 0.12, 0.06, 0.36, 0.50)
        leaded_window(cv, 0.64, 0.06, 0.88, 0.50)
        S(cv, rect(-0.1, 0.62, 1.1, 1.1), vgrad('#6a4424', '#3a2412', 0.62, 1.0), bv=0.008, sh=0.3)            # the desk
        # the open book: two curved pages
        lp = poly([(0.06, 0.58), (0.30, 0.54), (0.50, 0.60), (0.50, 0.92), (0.30, 0.86), (0.08, 0.90)])
        rp = poly([(0.50, 0.60), (0.70, 0.54), (0.94, 0.58), (0.92, 0.90), (0.70, 0.86), (0.50, 0.92)])
        S(cv, union(poly([(0.04, 0.60), (0.50, 0.63), (0.96, 0.60), (0.94, 0.94), (0.50, 0.96), (0.06, 0.94)])), '#1e1a1a', bv=0.008, sh=0.4)
        S(cv, lp, hgrad('#f4ecd8', '#d8ccb0', 0.06, 0.50), bv=0.01, gl=0.2, sh=0.1)
        S(cv, rp, hgrad('#d8ccb0', '#f4ecd8', 0.50, 0.94), bv=0.01, gl=0.2, sh=0.1)
        cv.over('#6a5a4a', lines([((0.12, 0.64 + 0.04 * i), (0.44, 0.66 + 0.04 * i)) for i in range(6)], mw(0.006, 0.0025)) * lp * 0.5)
        star_fort(cv, 0.72, 0.73, 0.13, ink='#2a2420', fill='#c8d8a8')
        compasses(cv, 0.56, 0.62, 0.40, ang=-58, spread=30)
        S(cv, poly([(0.48, 0.92), (0.52, 0.92), (0.53, 0.99), (0.50, 0.97), (0.47, 0.99)]), '#e8742a', bv=0.003, sh=0.2)     # an orange ribbon
        return
    _duytsche_room(cv)


def _duytsche_room(cv):
    for x in (-0.18, 0.06, 0.94, 1.18):
        leaded_window(cv, x - 0.08, 0.06, x + 0.08, 0.52)
    S(cv, rect(0.22, 0.10, 0.78, 0.52), '#efe6d0', bv=0.008, gl=0.2, sh=0.4)                              # the big wall drawing
    star_fort(cv, 0.50, 0.31, 0.17, ink='#2a2420', fill='#c8d8a8', w=0.004)
    thin(cv, line([(0.28, 0.48), (0.72, 0.48)], 0.003), '#2a2420', sh=0)
    P = figure(cv, 0.84, 0.88, 0.40, d=-1, pose='point', coat='#141418', robe='#141418', hat='skull', hatc='#141418')    # the teacher, gown and ruff
    S(cv, ell(P['n'][0], P['n'][1] + 0.008, 0.035, 0.016), '#f4f2ec', bv=0.004, gl=0.3, sh=0, ol=0.4)
    compasses(cv, P['a1'][1][0] - 0.03, P['a1'][1][1] - 0.02, 0.10, ang=40, spread=34)


def _duytsche_splash(cv):
    for row, (y, s) in enumerate(((0.80, 0.26), (0.92, 0.30))):                                    # students at benches
        table_y = y - s * 0.30
        S(cv, rect(-0.26, table_y, 0.70, table_y + 0.025), '#6a4424', bv=0.004, sh=0.3)
        for i, x in enumerate(np.arange(-0.18 + row * 0.04, 0.66, 0.15)):
            coat = ('#5a3a2a', '#2a2a3a', '#7a5a2a', '#e07a2a', '#3a4a3a')[(i + row) % 5]
            Pq = figure(cv, x, y, s, d=1, pose='sit', coat=coat, legs='#2a2a30', hat=('hair', 'top', 'hair', 'beret')[(i + row * 2) % 4], hatc='#1a1a1e')
            S(cv, ell(Pq['n'][0], Pq['n'][1] + s * 0.01, s * 0.07, s * 0.03), '#f4f2ec', bv=0.003, sh=0, ol=0.3)
            S(cv, rect(x + s * 0.10, table_y - 0.01, x + s * 0.34, table_y + 0.002), '#f2ead6', bv=0.002, sh=0.1, ol=0.3)
    P = figure(cv, 1.12, 0.94, 0.30, d=-1, pose='look', coat='#a83a2a', legs='#2a2a30', hat='kettle', hatc='#a0a8b0')       # a soldier listening
    thin(cv, line([(1.08, 0.94), (1.08, 0.52)], 0.004), '#6a4a2a', sh=0.2)


# ===================================================================================== General Staff (Industrial)
@building('industrial', 'interior')
def hz_kriegsspiel_room(cv):
    cv.over('#4a2e1a', band(-1, 0.62))                                                                     # oak panelling
    cv.over('#2a180c', lines([((x, 0.0), (x, 0.62)) for x in np.arange(0.0, 1.05, 0.16)] + [((0.0, 0.32), (1.0, 0.32))], mw(0.01, 0.004)) * 0.7)
    thin(cv, line([(0.5, 0.0), (0.5, 0.14)], mw(0.008, 0.003)), '#2a2a2a', sh=0)                           # a green-shaded lamp
    S(cv, poly([(0.38, 0.24), (0.44, 0.14), (0.56, 0.14), (0.62, 0.24)]), '#2a6a3a', bv=0.01, gl=0.6, sh=0.3)
    cv.add('#fff0c0', blur(poly([(0.40, 0.24), (0.60, 0.24), (0.86, 0.66), (0.14, 0.66)]), 0.03) * 0.25)
    S(cv, poly([(0.02, 0.92), (0.16, 0.50), (0.84, 0.50), (0.98, 0.92)]), '#5a3a20', bv=0.012, gl=0.3, sh=0.45)            # the table
    mm = poly([(0.08, 0.89), (0.20, 0.53), (0.80, 0.53), (0.92, 0.89)])
    S(cv, mm, vgrad('#a8bc7a', '#6a8a4a', 0.53, 0.89), bv=0.006, gl=0.2, sh=0.1)                                       # the map
    cv.over('#4a6a3a', union(ring(0.36, 0.64, 0.10, 0.04, mw(0.005, 0.002)), ring(0.36, 0.64, 0.05, 0.02, mw(0.005, 0.002)), ring(0.70, 0.76, 0.09, 0.035, mw(0.005, 0.002))) * mm * 0.7)
    cv.over('#3a7ac8', line(bez((0.24, 0.55), (0.50, 0.72), (0.62, 0.89), 14), mw(0.012, 0.005)) * mm)               # a river
    for (x, y, c) in ((0.30, 0.74, '#c8281e'), (0.40, 0.80, '#c8281e'), (0.26, 0.62, '#c8281e'), (0.62, 0.62, '#2a4aa8'), (0.72, 0.68, '#2a4aa8'), (0.66, 0.82, '#2a4aa8')):
        w = 0.05 * (0.8 + 0.4 * (y - 0.5))
        S(cv, rect(x - w, y - w * 0.55, x + w, y + w * 0.3), c, bv=0.008, gl=0.5, sh=0.4)
        D(cv, rect(x - w, y - w * 0.55, x + w, y - w * 0.3), lighten(c, 0.3))
    for (x, y) in ((0.50, 0.86), (0.58, 0.88)):                                                                        # two dice
        S(cv, rrect(x - 0.03, y - 0.03, x + 0.03, y + 0.03, 0.008), '#f4f0e4', bv=0.008, gl=0.6, sh=0.4)
        D(cv, ells([(x - 0.012, y - 0.012, 0.006, 0.006), (x + 0.012, y + 0.012, 0.006, 0.006)]), '#1a1a1a')


@wonder('industrial', 'town', national=True, people='none', tod='day', splash=lambda cv: None)
def hz_capstone_sword(cv):
    if not ICON:
        _kriegsakademie_hall(cv)
        return
    grey = '#a8a8a2'
    house(cv, 0.50, 0.84, 0.92, 0.42, wall=grey, roof='flat', windows='arched', winc='#2a2e36', door=False, courses='stone', storeys=2)
    D(cv, rect(0.04, 0.60, 0.96, 0.62), lighten(grey, 0.15))
    pt = portico(cv, 0.50, 0.84, 0.36, 0.36, n=4, col='#c4c4bc')
    D(cv, union(rect(0.46, 0.66, 0.54, 0.81), ell(0.50, 0.66, 0.04)), '#2a2018', depth=-1)
    eagle(cv, 0.50, 0.405, 0.16, col='#2a2a2e')
    S(cv, rect(0.10, 0.36, 0.20, 0.42), '#8a8a84', bv=0.004, sh=0.2)
    # an open book in front
    S(cv, poly([(0.58, 0.90), (0.76, 0.86), (0.94, 0.90), (0.94, 0.97), (0.76, 0.94), (0.58, 0.97)]), '#1a1a1e', bv=0.006, sh=0.4)
    S(cv, poly([(0.60, 0.89), (0.76, 0.85), (0.76, 0.93), (0.60, 0.95)]), '#f4ecd8', bv=0.006, gl=0.2, sh=0.1)
    S(cv, poly([(0.76, 0.85), (0.92, 0.89), (0.92, 0.95), (0.76, 0.93)]), '#e4dcc4', bv=0.006, gl=0.2, sh=0.1)
    D(cv, rect(0.75, 0.85, 0.77, 0.94), GOLD)


def _kriegsakademie_hall(cv):
    """Splash: the lecture hall of the Allgemeine Kriegsschule, Berlin, 1820s."""
    cv.fill(vgrad('#d8d4c8', '#a8a49a', 0.0, 0.70))
    cv.over(vgrad('#8a6a4a', '#4a3424', 0.70, 1.0), band(0.70, 1.02))
    for x in (-0.16, 0.06, 0.94, 1.16):                                                     # tall windows, snow on the roofs outside
        S(cv, rect(x - 0.07, 0.06, x + 0.07, 0.52), '#f4f2ec', bv=0.008, sh=0.2)
        S(cv, rect(x - 0.06, 0.07, x + 0.06, 0.51), vgrad('#c8d0d8', '#e8ecf0', 0.07, 0.51), bv=0, sh=0, ol=0.3)
        cv.over('#9aa0a8', poly([(x - 0.06, 0.38), (x - 0.02, 0.32), (x + 0.03, 0.36), (x + 0.06, 0.33), (x + 0.06, 0.51), (x - 0.06, 0.51)]))
        cv.over('#ffffff', poly([(x - 0.06, 0.38), (x - 0.02, 0.32), (x + 0.03, 0.36), (x + 0.06, 0.33), (x + 0.06, 0.35), (x - 0.06, 0.40)]))
        D(cv, union(rect(x - 0.004, 0.07, x + 0.004, 0.51), rect(x - 0.06, 0.26, x + 0.06, 0.27)), '#f4f2ec')
    S(cv, rect(0.20, 0.08, 0.80, 0.52), '#e8e0c4', bv=0.008, gl=0.2, sh=0.45)                              # the wall map of central Europe
    S(cv, poly([(0.24, 0.30), (0.30, 0.16), (0.44, 0.12), (0.56, 0.18), (0.70, 0.14), (0.76, 0.26), (0.72, 0.44), (0.56, 0.48), (0.40, 0.44), (0.28, 0.46)]), '#c8d4a8', bv=0.004, sh=0, ol=0.4)
    cv.over('#4a7ab0', union(line(bez((0.34, 0.14), (0.40, 0.30), (0.36, 0.46), 12), 0.004), line(bez((0.52, 0.16), (0.58, 0.32), (0.66, 0.46), 12), 0.004)))
    cv.over('#7a5a3a', lines([((0.30, 0.30), (0.46, 0.26)), ((0.46, 0.26), (0.60, 0.34)), ((0.46, 0.26), (0.50, 0.40))], 0.003) * 0.7)
    P = figure(cv, 0.86, 0.80, 0.42, d=-1, pose='point', coat='#1e2a4a', legs='#1e2a4a', hat='hair', hatc='#3a2a1e')   # the lecturer
    D(cv, rect(P['n'][0] - 0.03, P['n'][1] - 0.005, P['n'][0] + 0.03, P['n'][1] + 0.02), '#a8281e')          # high red collar
    for row, (y, s) in enumerate(((0.84, 0.28), (0.98, 0.34))):
        S(cv, rect(-0.30, y - s * 0.32, 0.72 + row * 0.1, y - s * 0.32 + 0.03), '#6a4a2a', bv=0.004, sh=0.3)
        for i, x in enumerate(np.arange(-0.20 + row * 0.05, 0.70 + row * 0.1, 0.14)):
            Pq = figure(cv, x, y, s, d=1, pose='sit', coat='#1e2a4a', legs='#2a2a30', hat='hair', hatc=('#2a1e16', '#6a4a2a', '#1a1410')[i % 3])
            D(cv, rect(Pq['n'][0] - s * 0.06, Pq['n'][1] - s * 0.01, Pq['n'][0] + s * 0.06, Pq['n'][1] + s * 0.04), '#a8281e')
            S(cv, rect(x + s * 0.12, y - s * 0.32 - 0.012, x + s * 0.40, y - s * 0.32 + 0.002), '#f2ead6', bv=0.002, sh=0.1, ol=0.3)


@building('industrial', 'interior')
def hz_army_group_hq(cv):
    map_board(cv, rect(0.08, 0.06, 0.92, 0.58), col='#c8c49a', ink='#6a6a3a')                          # the wall map
    front = bez((0.50, 0.08), (0.40, 0.32), (0.52, 0.56), 14)
    cv.over('#2a2a20', line(front, mw(0.012, 0.004)) * 0.8)
    arrow(cv, [(0.16, 0.18), (0.30, 0.22), (0.40, 0.24)], 0.05, '#c8281e')
    arrow(cv, [(0.14, 0.46), (0.30, 0.42), (0.42, 0.38)], 0.05, '#c8281e')
    arrow(cv, [(0.86, 0.30), (0.70, 0.30), (0.58, 0.34)], 0.055, '#2a4aa8')
    for (x, y) in ((0.70, 0.12), (0.76, 0.48), (0.24, 0.32)):
        S(cv, ell(x, y, 0.014), '#e8c040', bv=0.004, gl=0.6, sh=0.3)
    S(cv, rect(-0.1, 0.70, 1.1, 1.1), vgrad('#5a6a3a', '#2a3418', 0.70, 1.0), bv=0.008, gl=0.2, sh=0.4)      # the desk, olive
    # the field telephone: a wooden box with a crank and the handset on top
    S(cv, rrect(0.34, 0.62, 0.66, 0.86, 0.02), vgrad('#8a6a3a', '#4a3418', 0.62, 0.86), bv=0.012, gl=0.3, sh=0.45)
    D(cv, rect(0.37, 0.66, 0.63, 0.70), '#3a2a14')
    S(cv, union(ell(0.36, 0.58, 0.05, 0.035), ell(0.64, 0.58, 0.05, 0.035), rrect(0.36, 0.555, 0.64, 0.585, 0.012)), '#1e1e22', bv=0.01, gl=0.6, sh=0.35)
    S(cv, ell(0.72, 0.74, 0.03), '#2a2a2e', bv=0.006, gl=0.5, sh=0.3)
    thin(cv, line([(0.72, 0.74), (0.80, 0.70), (0.82, 0.76)], mw(0.014, 0.005)), '#2a2a2e', sh=0.2)
    thin(cv, line(bez((0.40, 0.86), (0.30, 0.98), (0.12, 0.90), 10), mw(0.012, 0.004)), '#1a1a1a', sh=0.2)


@wonder('industrial', 'city', flank=['skyline'], tod='night', people='none', ground='#e4ecf2', splash=lambda cv: _frunze_splash(cv))
def hz_frunze_academy(cv):
    cream = '#e8dcbc'
    b = house(cv, 0.50, 0.82, 0.96 if ICON else 1.6, 0.36, wall=cream, roof='flat', windows='rows', lit=True, door=False, storeys=3)
    S(cv, rect(b['x0'] - 0.01, b['top'] - 0.03, b['x1'] + 0.01, b['top'] + 0.005), '#f4f8fc', bv=0.004, sh=0.2)       # snow on the roof
    pt = portico(cv, 0.50, 0.86, 0.44, 0.40, n=6, col='#efe6cc', steps=0.05)
    S(cv, poly([(0.28, 0.865), (0.50, 0.85), (0.72, 0.865), (0.74, 0.88), (0.26, 0.88)]), '#f4f8fc', bv=0.004, sh=0.15)
    cv.over('#ffd890', rect(0.31, 0.50, 0.69, 0.81) * 0.25)
    cv.glow(rect(0.40, 0.58, 0.60, 0.80), '#ffcc66', 0.04, 0.5)
    S(cv, star(0.50, pt - 0.07, 0.07, 5, 0.42), '#d8241e', bv=0.012, gl=0.6, sh=0.3)
    cv.glow(star(0.50, pt - 0.07, 0.07, 5, 0.42), '#ff5040', 0.04, 0.6)
    S(cv, rect(lx(), 0.88, rx_(), 0.96), '#c8d4e0', bv=0.004, sh=0.15, ol=0.2)


def _frunze_splash(cv):
    for i, x in enumerate((-0.20, -0.10, 0.02, 0.96, 1.08, 1.18)):            # officers in long grey greatcoats crossing the square
        figure(cv, x, 0.985, 0.22, d=1 if x < 0.5 else -1, pose='walk', coat='#6a6c62', robe='#6a6c62', hat='cap', hatc='#5a6050')
    for x in (-0.24, 1.22):
        thin(cv, line([(x, 0.98), (x, 0.66)], 0.004), '#2a2a30', sh=0.2)
        glowdot(cv, x, 0.65, 0.01, '#ffe0a0', 0.9)


# ===================================================================================== Network-Centric Warfare (Information)
@building('information', 'interior')
def hz_joint_operations_centre(cv):
    cv.fill(vgrad('#0e1626', '#05080e', 0.0, 1.0))
    scr = rect(0.06, 0.08, 0.94, 0.50)
    S(cv, scr, vgrad('#0e3a5a', '#08223a', 0.08, 0.5), bv=0.006, gl=0.3, sh=0.3, ol=0.6)
    cv.over('#2a6a8a', lines([((x, 0.08), (x, 0.50)) for x in np.arange(0.10, 0.94, 0.08)] + [((0.06, y), (0.94, y)) for y in np.arange(0.12, 0.50, 0.08)], mw(0.004, 0.0015)) * 0.5)
    cv.over('#2a8a6a', poly([(0.06, 0.20), (0.22, 0.16), (0.34, 0.24), (0.40, 0.36), (0.30, 0.50), (0.06, 0.50)]) * 0.5)           # a coastline
    for pts, c in (([(0.18, 0.40), (0.40, 0.30), (0.62, 0.26), (0.80, 0.16)], '#7fe0ff'), ([(0.86, 0.42), (0.66, 0.40), (0.50, 0.44)], '#ffb040'),
                   ([(0.30, 0.14), (0.52, 0.18), (0.72, 0.30)], '#7fe0ff')):
        cv.over(c, lines([(pts[i], pts[i + 1]) for i in range(len(pts) - 1)], mw(0.008, 0.003)) * 0.9)
        glowdot(cv, pts[-1][0], pts[-1][1], 0.016, c, 0.9)
    cv.glow(scr, '#3ab0e0', 0.05, 0.4)
    for row, (y, h, s) in enumerate(((0.62, 0.06, 0.16), (0.74, 0.08, 0.20), (0.88, 0.10, 0.26))):      # three rows of consoles
        S(cv, poly([(0.02 - row * 0.04, y + h), (0.04 - row * 0.03, y), (0.96 + row * 0.03, y), (0.98 + row * 0.04, y + h)]), '#1a2230', bv=0.006, gl=0.4, sh=0.3)
        n = 4 + row
        for i in range(n):
            x = 0.10 + i * 0.80 / (n - 1)
            S(cv, ell(x, y - s * 0.12, s * 0.12, s * 0.14), '#0a0e14', bv=0.004, sh=0, ol=0.3)         # an operator's head
            c = '#3ac8ff' if (i + row) % 3 else '#ffb040'
            D(cv, rect(x + 0.02, y + 0.008, x + 0.02 + s * 0.3, y + h * 0.6), c)
            cv.glow(rect(x + 0.02, y + 0.008, x + 0.02 + s * 0.3, y + h * 0.6), c, 0.015, 0.5)


# ===================================================================================== Spacepower Doctrine (Transhuman)
@building('transhuman', 'orbit', limb_y=1.02)
def hz_orbital_command(cv):
    for rx, ry, a in ((0.46, 0.14, -14), (0.40, 0.20, 22)):                                             # orbit tracks
        cv.add('#5ae0ff', rot(ring(0.5, 0.48, rx, ry, mw(0.007, 0.0025)), a, 0.5, 0.48) * 0.55)
    for (x, y) in ((0.10, 0.50), (0.88, 0.40), (0.80, 0.70), (0.20, 0.28)):
        S(cv, poly([(x, y - 0.025), (x + 0.02, y + 0.015), (x - 0.02, y + 0.015)]), '#7fe8ff', bv=0.002, gl=0.5, sh=0, ol=0.4)
        cv.glow(ell(x, y, 0.015), '#5ae0ff', 0.02, 0.6)
    # the ring station: a torus seen at an angle, spokes to the hub
    S(cv, sub(ell(0.5, 0.50, 0.32, 0.14), ell(0.5, 0.50, 0.24, 0.09)), vgrad('#f0f2f4', '#7a8088', 0.36, 0.64), bv=0.03, gl=0.8, sh=0.4)
    cv.over('#4a5058', lines([((0.5 + 0.28 * math.cos(a), 0.5 + 0.115 * math.sin(a)), (0.5 + 0.30 * math.cos(a), 0.5 + 0.125 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)], mw(0.008, 0.003)) * 0.7)
    for a in (0.4, 2.0, 3.6, 5.2):
        thin(cv, line([(0.5, 0.50), (0.5 + 0.25 * math.cos(a), 0.5 + 0.095 * math.sin(a))], mw(0.012, 0.004)), '#a8b0b8', sh=0.1)
    S(cv, union(rect(0.46, 0.38, 0.54, 0.60), ell(0.5, 0.38, 0.04, 0.015)), vgrad('#e8ecf0', '#6a727a', 0.38, 0.60), bv=0.012, gl=0.8, sh=0.35)
    for x, h in ((0.48, 0.18), (0.53, 0.12)):                                                         # antenna masts
        thin(cv, line([(x, 0.38), (x, 0.38 - h)], mw(0.008, 0.003)), '#c8ccd2', sh=0.1)
    S(cv, ell(0.53, 0.25, 0.04, 0.015), '#e8ecf0', bv=0.004, gl=0.7, sh=0.1)
    glowdot(cv, 0.48, 0.20, 0.012, '#ff5a4a', 0.9)
    for k in (-1, 1):
        solar_wing(cv, 0.5 + k * 0.20, 0.70, 0.18, 0.05, 0)
    thin(cv, line([(0.32, 0.70), (0.68, 0.70)], mw(0.008, 0.003)), '#a8b0b8', sh=0.1)
    thin(cv, line([(0.5, 0.60), (0.5, 0.70)], mw(0.01, 0.004)), '#a8b0b8', sh=0.1)


@building('transhuman', 'space')
def hz_orbital_tactics_school(cv):
    room = sub(rect(-0.1, -0.1, 1.1, 1.1), ell(0.5, 0.36, 0.30))
    cv.over(vgrad('#2a3442', '#0e141c', 0.0, 1.0), room)
    S(cv, ring(0.5, 0.36, 0.31, 0.31, 0.05), vgrad('#c8ccd2', '#5a626c', 0.05, 0.67), bv=0.02, gl=0.7, sh=0.3)
    K.planet(cv, 0.62, 0.62, 0.36, 'earth')
    cv.over(vgrad('#2a3442', '#0e141c', 0.0, 1.0), room)
    S(cv, ring(0.5, 0.36, 0.31, 0.31, 0.05), vgrad('#c8ccd2', '#5a626c', 0.05, 0.67), bv=0.02, gl=0.7, sh=0.3)
    for t in range(8):
        a = 2 * math.pi * t / 8
        D(cv, ell(0.5 + 0.31 * math.cos(a), 0.36 + 0.31 * math.sin(a), 0.01), '#3a3e46')
    # the curved console in front and its screen of crossing orbits
    S(cv, poly(bez((0.02, 0.76), (0.5, 0.64), (0.98, 0.76), 16) + [(1.0, 1.0), (0.0, 1.0)]), vgrad('#3a4250', '#141820', 0.66, 1.0), bv=0.012, gl=0.5, sh=0.4)
    scr = poly(bez((0.14, 0.78), (0.5, 0.70), (0.86, 0.78), 16) + bez((0.86, 0.96), (0.5, 0.88), (0.14, 0.96), 16))
    S(cv, scr, vgrad('#0a2a3a', '#041420', 0.7, 0.96), bv=0.006, gl=0.4, sh=0, ol=0.5)
    cv.add('#5ae0ff', union(rot(ring(0.48, 0.84, 0.22, 0.05, mw(0.007, 0.0025)), 6, 0.48, 0.84), rot(ring(0.52, 0.84, 0.18, 0.06, mw(0.007, 0.0025)), -12, 0.52, 0.84)) * scr * 0.9)
    S(cv, ell(0.5, 0.84, 0.03), '#3a8ad8', bv=0.006, gl=0.6, sh=0, ol=0.4)
    glowdot(cv, 0.68, 0.81, 0.012, '#ffb040', 0.9)
    glowdot(cv, 0.32, 0.86, 0.012, '#7fe8ff', 0.9)
    cv.glow(scr, '#3ab0e0', 0.03, 0.4)


# ===================================================================================== spare units (dropped in review, restored on request)
@unit('country', 'medieval', tod='day')
def hz_condottieri(cv):
    A = horse(cv, 0.47, 0.92, 0.50, d=1, col='#d8d4cc', legs='walk', head='high', tail='hang')
    Q = A['Q']
    cap = poly([Q(0.34, 0.86), Q(0.30, 0.48), Q(-0.44, 0.46), Q(-0.46, 0.86)])           # the barding's striped caparison
    S(cv, cap, '#a8202a', bv=0.012, gl=0.25, sh=0.25)
    xs = np.linspace(min(Q(-0.46, 0)[0], Q(0.34, 0)[0]), max(Q(-0.46, 0)[0], Q(0.34, 0)[0]), 9)
    cv.over(GOLD, union(*[rect(x, 0.0, x + 0.025, 1.0) for x in xs[::2]]) * cap * 0.9)
    D(cv, poly([Q(0.36, 0.96), Q(0.44, 1.02), Q(0.52, 0.94), Q(0.40, 0.86)]), '#c8ccd4')                  # chanfron
    P = rider(cv, A, 0.42, d=1, coat='#8a1e2a', legs='#c8ccd4', hat='sallet', hatc='#d0d4dc', armour='#d0d4dc', saddle='#3a2a1a',
              a1=[(0.12, 0.18), (0.18, 0.26)], a2=[(0.12, 0.20), (0.22, 0.18)])
    hx, hy = P['h']
    S(cv, union(*[ell(hx - 0.02 - 0.022 * i, hy - 0.05 - 0.012 * i, 0.022, 0.016) for i in range(3)]), '#f0d040', bv=0.004, gl=0.3, sh=0)    # plume
    ax, ay = P['a1'][1]
    spear(cv, ax + 0.06, ay - 0.30, 0.86, ang=-12, kind='lance', head='#e8ecf0')                          # lance raised
    S(cv, ell(ax, ay, 0.02), '#c8ccd4', bv=0.005, gl=0.8, sh=0.1)


def t26(cv, cx, base, L, d=1, col='#5a6a3a'):
    """A Soviet light tank of the 1930s in side view: long track run, slab hull, round turret with a red star."""
    def X(t):
        return cx + d * t * L
    S(cv, rrect(min(X(-0.48), X(0.50)), base - L * 0.15, max(X(-0.48), X(0.50)), base, L * 0.07), '#2e2c26', bv=0.008, gl=0.4, sh=0.45)
    for t in np.linspace(-0.40, 0.40, 8):
        wheel(cv, X(t), base - L * 0.055, L * 0.045, col='#4a4a3e', spokes=0, hub='#1a1a1a')
    for t in (-0.44, 0.46):
        wheel(cv, X(t), base - L * 0.09, L * 0.05, col='#4a4a3e', spokes=6, hub='#1a1a1a')
    S(cv, poly([(X(-0.50), base - L * 0.13), (X(-0.48), base - L * 0.27), (X(0.36), base - L * 0.27), (X(0.52), base - L * 0.17), (X(0.50), base - L * 0.13)]),
      vgrad(lighten(col, 0.18), darken(col, 0.3), base - L * 0.27, base - L * 0.13), bv=0.012, gl=0.4, sh=0.35)
    D(cv, rect(min(X(-0.48), X(0.40)), base - L * 0.17, max(X(-0.48), X(0.40)), base - L * 0.155), darken(col, 0.3))
    tx = X(0.02)
    S(cv, union(rect(tx - L * 0.15, base - L * 0.41, tx + L * 0.15, base - L * 0.27), ell(tx, base - L * 0.41, L * 0.15, L * 0.035)), vgrad(lighten(col, 0.22), darken(col, 0.22), base - L * 0.44, base - L * 0.27), bv=0.014, gl=0.5, sh=0.35)
    S(cv, rect(min(tx + d * L * 0.12, X(0.62)), base - L * 0.355, max(tx + d * L * 0.12, X(0.62)), base - L * 0.33), darken(col, 0.3), bv=0.004, gl=0.5, sh=0.3)
    S(cv, star(tx - d * L * 0.02, base - L * 0.34, L * 0.045, 5, 0.42), '#d8241e', bv=0.003, gl=0.5, sh=0, ol=0.4)
    return X


@unit('steppe', 'atomic', tod='day')
def hz_mechanized_corps(cv):
    cv.over('#c8a878', poly([(-0.1, 0.80), (1.1, 0.74), (1.1, 1.1), (-0.1, 1.1)]) * 0.7)                      # the dusty road
    house(cv, 0.12, 0.74, 0.12, 0.06, wall='#5a6a3a', roof='flat', windows='none', door=False)              # a truck towing a gun, far behind
    wheel(cv, 0.08, 0.745, 0.016, col='#2a2a2a', spokes=0)
    wheel(cv, 0.16, 0.745, 0.016, col='#2a2a2a', spokes=0)
    thin(cv, line([(0.19, 0.735), (0.26, 0.74), (0.30, 0.71)], mw(0.008, 0.003)), '#3a3a30', sh=0.1)
    X = t26(cv, 0.52, 0.90, 0.80, d=1)
    for t, c in ((-0.36, '#6a6a4a'), (-0.24, '#7a6a4a')):                                                  # infantry riding on the hull
        figure(cv, X(t), 0.90 - 0.80 * 0.27 + 0.004, 0.20, d=1, pose='sit', coat=c, legs='#4a4a34', hat='helmet', hatc='#4a5a34')
    cv.over('#d8c8a0', blur(union(ell(0.06, 0.86, 0.10, 0.05), ell(0.0, 0.80, 0.08, 0.06)), 0.02) * 0.75)


if __name__ == '__main__':
    run('icons_r11_rw', ICONS, 'r11_rw', procs=4)
