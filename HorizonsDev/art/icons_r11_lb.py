"""Round 11 "Grandeur" - thread LB "the Beacon": 13 ids (8 buildings, 4 World Wonders, 1 capstone National Wonder),
icon + splash from one scene each.  Painter r11-art-b5, 2026-11-28.  Requests: staging/LB/art_LB.tsv.

    python icons_r11_lb.py [ids] [--procs 4]                        -> art/out/r11_lb/ icons, sheets, lint
    $env:PAINT_MODE='splash'; python icons_r11_lb.py; Remove-Item Env:PAINT_MODE

Light is the subject of every picture: candle gold, arc-lamp white, neon, LED, and sunlight thrown by mirrors.
The neon sign carries NO letters (an abstract loop and an arrow)."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_threads_a import hat_m, HATC
from icons_r8_units_a import fig as _fig, bez3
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
    'climb': dict(h=(0.06, 0.92), n=(0.04, 0.80), p=(0.0, 0.46), l1=[(0.10, 0.34), (0.06, 0.16)], l2=[(0.02, 0.22), (0.04, 0.0)],
                  a1=[(0.14, 0.86), (0.20, 1.00)], a2=[(0.10, 0.70), (0.16, 0.74)]),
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


def glowline(cv, pts, w, col, core='#ffffff', strength=0.9, size=None, core_a=0.85):
    """a luminous line: soft halo in col, white-hot core (from icons_r11_ph)"""
    m = line(pts, w)
    cv.glow(m, col, size or w * 3.0, strength)
    cv.add(col, m * 0.8)
    cv.add(core, line(pts, w * 0.45) * core_a)
    return m


def pool(cv, x, y, rx, ry, col, a=0.35):
    """a soft pool of light on the ground"""
    d_ = np.sqrt(((XN - x) / rx) ** 2 + ((YN - y) / ry) ** 2)
    cv.add(col, np.clip(1 - d_, 0, 1) ** 1.5 * a)


def window_lit(cv, x0, y0, x1, y1, col='#ffd88a', frame='#3a2a1c', bars=True):
    m = rect(x0, y0, x1, y1)
    cv.over(vgrad(lighten(col, 0.2), col, y0, y1), m)
    cv.glow(m, col, 0.03, 0.4)
    if bars:
        D(cv, lines([(((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)), ((x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2))], mw(0.01, 0.005)), frame)
    D(cv, sub(rect(x0 - 0.01, y0 - 0.01, x1 + 0.01, y1 + 0.01), m), frame)


def cobbles(cv, y0, col='#4a4652', y1=1.03, a=0.8):
    """a cobbled lane from y0 down, rows of rounded setts growing toward the viewer"""
    rng = cv.rng
    cv.over(darken(col, 0.35), band(y0, y1))
    y, k = y0, 0
    es = []
    while y < y1:
        h = 0.012 + (y - y0) * 0.09
        x = XL + (rng.random() * h * 2 if k % 2 else 0)
        while x < XR:
            es.append((x, y + h / 2, h * 1.1, h * 0.42))
            x += h * 2.4
        y += h * 0.95
        k += 1
    D(cv, ells(es) * band(y0, y1), col, bv=0.004, gl=0.35, ol=0.25)
    cv.over('#000000', band(y0, y0 + 0.02) * 0.2)


def glazed_lantern(cv, cx, cy, s, iron='#1e1e24', glass='#ffd27a', lit=True, halo=0.9):
    """a hexagonal glazed street lantern (candle inside) of height s, centred (cx, cy), hanging from its top ring"""
    if lit:
        cv.glow(ell(cx, cy + s * 0.02, s * 0.24, s * 0.28), '#ffb347', s * 1.1, halo)
    body = poly([(cx - s * 0.30, cy - s * 0.24), (cx + s * 0.30, cy - s * 0.24), (cx + s * 0.20, cy + s * 0.30), (cx - s * 0.20, cy + s * 0.30)])
    S(cv, body, rgrad(cx, cy + s * 0.04, s * 0.42, '#fff6cc', glass) if lit else '#5a6270', bv=0.01, gl=0.7, sh=0.35, ol=0.6)
    if lit:
        D(cv, rect(cx - s * 0.04, cy + s * 0.06, cx + s * 0.04, cy + s * 0.26), '#f6eedc', ol=0.25)
        cv.over('#ffffff', ell(cx, cy - s * 0.01, s * 0.035, s * 0.075))
        cv.glow(ell(cx, cy, s * 0.05, s * 0.08), '#fff0a0', s * 0.2, 1.0)
    thin(cv, lines([((cx - s * 0.30, cy - s * 0.24), (cx - s * 0.20, cy + s * 0.30)), ((cx + s * 0.30, cy - s * 0.24), (cx + s * 0.20, cy + s * 0.30)),
                    ((cx - s * 0.10, cy - s * 0.24), (cx - s * 0.068, cy + s * 0.30)), ((cx + s * 0.10, cy - s * 0.24), (cx + s * 0.068, cy + s * 0.30))],
                   max(s * 0.035, mw(0.008, 0.003))), iron, sh=0.1)
    S(cv, poly([(cx - s * 0.40, cy - s * 0.21), (cx, cy - s * 0.44), (cx + s * 0.40, cy - s * 0.21)]), iron, bv=s * 0.04, gl=0.45, sh=0.3)
    if s > 0.12:
        S(cv, ring(cx, cy - s * 0.49, s * 0.05, s * 0.05, max(s * 0.025, mw(0.008, 0.003))), iron, bv=0.003, sh=0.1)
    S(cv, poly([(cx - s * 0.24, cy + s * 0.28), (cx + s * 0.24, cy + s * 0.28), (cx + s * 0.07, cy + s * 0.42), (cx - s * 0.07, cy + s * 0.42)]), iron, bv=s * 0.03, gl=0.45, sh=0.3)
    S(cv, ell(cx, cy + s * 0.45, s * 0.035), iron, bv=s * 0.015, gl=0.5, sh=0.2)


def lattice_tower(cv, x, base, top, w0, w1, col='#3a3e46', lw=None, n=None):
    """a tapering iron lattice mast (two legs, horizontal rings and a zig-zag web)"""
    n = n or max(4, int((base - top) / max(w0 * 0.9, 0.02)))
    lw = lw or mw(0.012, 0.004)
    segs = [((x - w0 / 2, base), (x - w1 / 2, top)), ((x + w0 / 2, base), (x + w1 / 2, top))]
    for i in range(n + 1):
        t = i / n
        y = base + (top - base) * t
        w = w0 + (w1 - w0) * t
        segs.append(((x - w / 2, y), (x + w / 2, y)))
        if i < n:
            t2 = (i + 1) / n
            y2 = base + (top - base) * t2
            w2 = w0 + (w1 - w0) * t2
            a, b = ((x - w / 2, y), (x + w2 / 2, y2)) if i % 2 else ((x + w / 2, y), (x - w2 / 2, y2))
            segs.append((a, b))
    thin(cv, lines(segs, lw), col, sh=0.25, ol=0.5)


def fresnel(cv, cx, cy, s, glow=True, brass='#c8a24a'):
    """a first-order Fresnel lens ('beehive'): prism rings above and below a bull's-eye belt, in a brass frame"""
    w = s * 0.34
    pts = [(cx + w * (0.62 + 0.38 * math.cos(t * math.pi / 2) ** 0.7), cy + s * 0.5 * t) for t in np.linspace(-1, 1, 21)]
    pts = [(cx + (x - cx), y) for x, y in pts]
    body = poly(pts + [(2 * cx - x, y) for x, y in pts[::-1]])
    S(cv, body, rgrad(cx - w * 0.3, cy - s * 0.2, s * 0.7, '#f4fcff', '#7ab0c8'), bv=s * 0.05, gl=0.9, sh=0.4, ol=0.6)
    segs = []
    for t in list(np.linspace(-0.92, -0.2, 7)) + list(np.linspace(0.2, 0.92, 7)):
        hw = w * (0.62 + 0.38 * math.cos(t * math.pi / 2) ** 0.7)
        segs.append(((cx - hw, cy + s * 0.5 * t), (cx + hw, cy + s * 0.5 * t + s * 0.012 * (1 if t > 0 else -1))))
    cv.over(darken(brass, 0.25), lines(segs, max(s * 0.012, mw(0.006, 0.002))) * body * 0.85)
    belt = rect(cx - w, cy - s * 0.13, cx + w, cy + s * 0.13)
    S(cv, belt * body, rgrad(cx, cy, w, '#ffffff', '#a8d8ec'), bv=0.006, gl=0.9, sh=0, ol=0.4)
    for r_ in (0.10, 0.065, 0.032):
        cv.over('#6a9ab0', ring(cx, cy, s * r_ * 1.15, s * r_, max(s * 0.008, mw(0.005, 0.002))) * 0.7)
    if glow:
        cv.glow(ell(cx, cy, s * 0.06), '#fff4c0', s * 0.25, 1.0)
        cv.over('#ffffff', ell(cx, cy, s * 0.03))
    for k in (-1, 0, 1):                                   # the brass frame: posts and rings
        thin(cv, line([(cx + k * w * 0.98, cy - s * 0.5 + abs(k) * s * 0.12), (cx + k * w * 0.98, cy + s * 0.5 - abs(k) * s * 0.12)] if k else
                      [(cx, cy - s * 0.5), (cx, cy - s * 0.15)], max(s * 0.02, mw(0.008, 0.003))), brass, sh=0.1)
    S(cv, union(rect(cx - w * 0.66, cy - s * 0.56, cx + w * 0.66, cy - s * 0.49), ell(cx, cy - s * 0.58, w * 0.3, s * 0.04)), brass, bv=0.008, gl=0.7, sh=0.3)
    S(cv, union(rect(cx - w * 0.7, cy + s * 0.49, cx + w * 0.7, cy + s * 0.56), rect(cx - w * 0.45, cy + s * 0.56, cx + w * 0.45, cy + s * 0.66)),
      vgrad(lighten(brass, 0.2), darken(brass, 0.35), cy + s * 0.49, cy + s * 0.66), bv=0.01, gl=0.6, sh=0.4)


def mirror_panel(cv, x, y, r, ang=0, lit=0.5):
    """a thin round space mirror seen edge-on-ish (an ellipse), silver with a glint"""
    m = rot(ell(x, y, r, r * 0.42), ang, x, y)
    S(cv, m, rgrad(x - r * 0.3, y - r * 0.2, r * 1.6, '#ffffff', '#8a96a8'), bv=r * 0.25, gl=0.9, sh=0.2, ol=0.5)
    if lit:
        cv.glow(ell(x - r * 0.2, y - r * 0.08, r * 0.2), '#fff6dc', r * 0.8, lit)


# ===================================================================================== Renaissance (4)
@building('renaissance', 'town', tod='night')
def hz_street_lanterns(cv):
    wall = rect(XL, -0.1, 0.25, 0.84)
    S(cv, wall, vgrad('#6a6676', '#3e3b4a', 0.0, 0.84), bv=0.01, sh=0.45)
    cv.over('#2e2c38', lines([((XL, y), (0.25, y)) for y in np.arange(0.05, 0.84, 0.065)] +
                             [((x + (0.04 if i % 2 else 0), y), (x + (0.04 if i % 2 else 0), y + 0.065)) for i, y in enumerate(np.arange(-0.015, 0.84, 0.065))
                              for x in np.arange(XL, 0.25, 0.09)], mw(0.006, 0.002)) * wall * 0.55)
    window_lit(cv, 0.06, 0.50, 0.17, 0.66, '#ffc25a', frame='#2a2026')
    cobbles(cv, 0.84)
    pool(cv, 0.62, 0.92, 0.42, 0.10, '#ffb347', 0.45)
    iron = '#18181e'
    thin(cv, line([(0.25, 0.15), (0.64, 0.15)], mw(0.028, 0.011)), iron, sh=0.35)                 # the wall bracket
    thin(cv, line([(0.25, 0.33), (0.50, 0.16)], mw(0.02, 0.008)), iron, sh=0.3)
    thin(cv, arc(0.37, 0.21, 0.045, 0.045, 100, 380, mw(0.014, 0.006)), iron, sh=0.2)
    S(cv, ell(0.66, 0.15, 0.022), iron, bv=0.006, gl=0.5, sh=0.2)
    thin(cv, line([(0.60, 0.15), (0.60, 0.22)], mw(0.014, 0.006)), iron)
    glazed_lantern(cv, 0.60, 0.45, 0.46, iron=iron)


@wonder('renaissance', 'town', tod='dusk', people='none')
def hz_lanterns_of_la_reynie(cv):
    """Paris, winter 1667: lanterns on ropes over the middle of a narrow street of tall stone houses."""
    vx, vy = 0.5, 0.50
    nt, nb, ft, fb = -0.25, 1.10, 0.14, 0.70          # wall heights: near top / bottom, far top / bottom
    cv.over(vgrad('#0e1a40', '#5a5a8a', -0.1, 0.6), band(-1, 0.75))                  # deep blue winter dusk
    cv.add('#ffb070', blur(ell(0.5, 0.62, 0.12, 0.06), 0.04) * 0.5)
    for side in (-1, 1):
        ex = XL if side < 0 else XR
        fx = vx + side * 0.10
        wall = poly([(ex, nt), (fx, ft), (fx, fb), (ex, nb)])
        col = '#d4c8b2' if side < 0 else '#a89c88'
        S(cv, wall, hgrad(lighten(col, 0.05), darken(col, 0.25), ex, fx) if side < 0 else hgrad(darken(col, 0.25), col, fx, ex), bv=0.004, gl=0.1, sh=0.2, ol=0.35)

        def P(u, v):          # u along the wall (0 near .. 1 far), v up the wall (0 bottom .. 1 top)
            x = ex + (fx - ex) * u
            yt, yb = nt + (ft - nt) * u, nb + (fb - nb) * u
            return (x, yb + (yt - yb) * v)
        us = [0.0, 0.22, 0.40, 0.54, 0.65, 0.74, 0.81, 0.87, 0.92, 1.0]
        segs = [(P(u, 0), P(u, 1)) for u in us[1:-1]]                      # house divisions
        cv.over(darken(col, 0.4), lines(segs, mw(0.008, 0.003)) * wall * 0.7)
        cv.over(darken(col, 0.3), lines([(P(0, v), P(1, v)) for v in (0.30, 0.52, 0.72)], mw(0.006, 0.0025)) * wall * 0.5)
        for i in range(len(us) - 1):
            u0, u1 = us[i], us[i + 1]
            for v0 in (0.36, 0.57, 0.77):
                q = poly([P(u0 + (u1 - u0) * 0.3, v0), P(u0 + (u1 - u0) * 0.7, v0), P(u0 + (u1 - u0) * 0.7, v0 + 0.12), P(u0 + (u1 - u0) * 0.3, v0 + 0.12)])
                lit = (i * 3 + int(v0 * 10) + (side > 0)) % 4 == 0
                cv.over('#ffc870' if lit else '#3a3a4a', q * (0.95 if lit else 0.8))
                if lit:
                    cv.glow(q, '#ffb860', 0.01, 0.4)
            q = poly([P(u0 + (u1 - u0) * 0.35, 0.0), P(u0 + (u1 - u0) * 0.65, 0.0), P(u0 + (u1 - u0) * 0.65, 0.2), P(u0 + (u1 - u0) * 0.35, 0.2)])
            cv.over('#2a221e', q * 0.85)
    street = poly([(XL, nb), (vx - 0.10, fb), (vx + 0.10, fb), (XR, nb)])
    cv.over(vgrad('#3a3640', '#6a6066', fb, 1.0), street)
    cv.over('#2a2630', lines([((vx + t * 0.10, fb), (vx + t * 1.2, 1.05)) for t in (-0.6, -0.2, 0.2, 0.6)], mw(0.006, 0.002)) * street * 0.5)
    # the lanterns on their ropes, nearest first painted last
    for u, sc in ((0.88, 0.036), (0.76, 0.055), (0.58, 0.08), (0.30, 0.125), (0.0, 0.20)):
        lx = XL + (vx - 0.10 - XL) * u if u > 0 else -0.6
        rx_ = XR + (vx + 0.10 - XR) * u if u > 0 else 1.6
        yt = nt + (ft - nt) * u
        yb = nb + (fb - nb) * u
        ry = yt + (yb - yt) * 0.30
        cy = ry + sc * 0.9
        px = vx + 0.26 * (1 - u)                     # we stand left of the street's middle: the row runs to the vanishing point
        sag = bez((lx, ry), (px, ry + sc * 0.8), (rx_, ry), 16)
        thin(cv, line(sag, max(sc * 0.06, mw(0.007, 0.0025))), '#2a2420', sh=0.05, ol=0.3)
        mid_y = ry + sc * 0.4
        thin(cv, line([(px, mid_y), (px, cy - sc * 0.5)], max(sc * 0.04, mw(0.006, 0.002))), '#2a2420', sh=0.05, ol=0.2)
        glazed_lantern(cv, px, cy, sc, iron="#22202a", halo=0.45 if sc > 0.15 else 0.9)
    pool(cv, 0.5, 0.86, 0.5, 0.12, '#ffb860', 0.25)
    if not ICON:
        # a lamplighter on his ladder at the near left wall, a carriage, walkers and the officer of the watch
        thin(cv, union(line([(-0.02, 0.98), (0.06, 0.44)], 0.007), line([(0.04, 0.99), (0.12, 0.45)], 0.007)), '#6a4a2a', sh=0.2)
        thin(cv, lines([((-0.02 + 0.08 * t, 0.98 - 0.54 * t), (0.04 + 0.08 * t, 0.99 - 0.54 * t)) for t in np.linspace(0.08, 0.95, 9)], 0.005), '#6a4a2a', sh=0.1)
        figure(cv, 0.08, 0.66, 0.24, d=1, pose='climb', coat='#5a4030', legs='#3a3028', hat='basin', hatc='#3a3030')
        glazed_lantern(cv, 0.30, 0.38, 0.09, iron='#22202a')
        horse(cv, 0.66, 0.84, 0.12, d=-1, col='#3a2a20', legs='walk')
        S(cv, rrect(0.70, 0.66, 0.86, 0.80, 0.02), '#2a2228', bv=0.01, gl=0.4, sh=0.3)
        D(cv, rect(0.73, 0.68, 0.79, 0.73), '#ffc870')
        for x in (0.72, 0.84):
            wheel(cv, x, 0.82, 0.035, col='#5a3a22', spokes=8)
        figure(cv, 0.38, 0.95, 0.20, d=1, pose='walk', coat='#2a2a3a', legs='#2a2420', hat='wig', robe=None)
        figure(cv, 0.46, 0.96, 0.19, d=1, pose='walk', coat='#6a2a2a', robe='#4a2a3a', hat='coif', hatc='#e8e0d0')
        mounted(cv, 1.08, 0.98, 0.42, mount='horse', d=-1, mcol='#5a3a24', coat='#2a3a6a', head='tricorn', legs='#e8e0d0', gait='stand', saddlecloth='#7a1e2a')


@building('renaissance', 'sea', horizon=0.50, tod='day')
def hz_lighthouse_depot(cv):
    S(cv, poly([(XL, 0.66), (0.66, 0.66), (0.70, 0.72), (0.70, 1.05), (XL, 1.05)]), vgrad('#b8b0a0', '#7a7468', 0.66, 1.0), bv=0.01, sh=0.4)   # the quay
    cv.over('#6a645a', lines([((x, 0.72), (x, 1.05)) for x in np.arange(0.06, 0.70, 0.10)] + [((XL, 0.80), (0.70, 0.80)), ((XL, 0.90), (0.70, 0.90))], mw(0.006, 0.002)) * rect(XL, 0.72, 0.70, 1.05) * 0.45)
    b = house(cv, 0.32, 0.70, 0.52, 0.30, wall=BRICK, roof='gable', roofc='#4e4e58', rh=0.13, courses='brick', windows='arched', door=False)
    D(cv, union(rect(0.25, 0.53, 0.39, 0.70), ell(0.32, 0.53, 0.07, 0.04)), '#2a1a12', depth=-1)                       # loading door
    S(cv, rect(0.30, b['roof_top'] + 0.03, 0.34, b['roof_top'] + 0.10), '#f2efe6', bv=0.004, sh=0.2)                     # a little lamp turret on the ridge
    S(cv, poly([(0.295, b['roof_top'] + 0.035), (0.32, b['roof_top'] + 0.0), (0.345, b['roof_top'] + 0.035)]), '#c8342a', bv=0.004, sh=0.1)
    for x, base in ((0.14, 0.95), (0.30, 0.97), (0.47, 0.95)):                                                            # red can buoys on the pier
        m = poly([(x - 0.06, base), (x + 0.06, base), (x + 0.045, base - 0.13), (x - 0.045, base - 0.13)])
        S(cv, m, vgrad('#e8503a', '#9a2418', base - 0.13, base), bv=0.012, gl=0.5, sh=0.4)
        D(cv, rect(x - 0.06, base - 0.075, x + 0.06, base - 0.05) * m, '#1a1a1e')
        S(cv, ring(x, base - 0.15, 0.022, 0.022, mw(0.012, 0.005)), '#3a3a40', bv=0.004, sh=0.1)
    ship(cv, 0.86, 0.80, 0.30, kind='schooner', d=-1, hull='#1e1e24', trim='#e8e4da', sail='#f0ead8')
    thin(cv, line([(0.68, 0.70), (0.76, 0.79)], mw(0.008, 0.003)), '#c8b48a', sh=0.1)
    S(cv, union(rect(0.655, 0.665, 0.68, 0.70), ell(0.668, 0.665, 0.016, 0.008)), '#2a2a30', bv=0.004, sh=0.2)


def _cordouan(cv, glow=1.0):
    stone, shade = '#f2eadb', '#c8b89a'
    S(cv, ell(0.5, 0.875, 0.42, 0.06), '#5a5650', bv=0.02, sh=0.4)                                         # the rock
    cv.add('#ffffff', ring(0.5, 0.885, 0.44, 0.07, mw(0.02, 0.008)) * 0.55)                               # surf
    S(cv, union(rect(0.17, 0.79, 0.83, 0.87), ell(0.5, 0.79, 0.33, 0.035)), vgrad(stone, shade, 0.76, 0.87), bv=0.01, sh=0.35)   # the round enclosure
    cv.over(darken(shade, 0.25), lines([((x, 0.80), (x, 0.87)) for x in np.arange(0.20, 0.82, 0.05)], mw(0.006, 0.002)) * 0.4)
    # tier 1 (the King's apartment) with pilasters and a balustraded gallery
    S(cv, rect(0.33, 0.58, 0.67, 0.80), hgrad(stone, shade, 0.33, 0.67), bv=0.01, sh=0.35)
    D(cv, union(*[rect(x - 0.008, 0.60, x + 0.008, 0.79) for x in (0.36, 0.43, 0.57, 0.64)]), lighten(stone, 0.4))
    D(cv, union(rect(0.47, 0.66, 0.53, 0.79), ell(0.5, 0.66, 0.03)), '#5a4a3a', depth=-1)
    S(cv, rect(0.30, 0.555, 0.70, 0.585), stone, bv=0.006, sh=0.3)
    cv.over(darken(shade, 0.3), lines([((x, 0.535), (x, 0.557)) for x in np.arange(0.31, 0.70, 0.022)], mw(0.006, 0.002)) * 0.8)
    thin(cv, line([(0.30, 0.533), (0.70, 0.533)], mw(0.008, 0.003)), stone, sh=0.1)
    # tier 2 (the chapel) with paired columns, a round-arched window and a small dome inside the gallery
    S(cv, rect(0.37, 0.42, 0.63, 0.535), hgrad(stone, shade, 0.37, 0.63), bv=0.01, sh=0.35)
    D(cv, union(*[rect(x - 0.007, 0.43, x + 0.007, 0.53) for x in (0.39, 0.415, 0.585, 0.61)]), lighten(stone, 0.4))
    D(cv, union(rect(0.475, 0.45, 0.525, 0.525), ell(0.5, 0.45, 0.025)), '#4a5a6a', depth=-1)
    S(cv, rect(0.35, 0.40, 0.65, 0.425), stone, bv=0.006, sh=0.3)
    cv.over(darken(shade, 0.3), lines([((x, 0.382), (x, 0.402)) for x in np.arange(0.36, 0.65, 0.022)], mw(0.006, 0.002)) * 0.8)
    # tier 3: Teulere's tall cone of the 1780s, string courses, small windows, gallery and lantern
    cone = poly([(0.395, 0.385), (0.605, 0.385), (0.565, 0.165), (0.435, 0.165)])
    S(cv, cone, hgrad(stone, shade, 0.40, 0.60), bv=0.01, sh=0.35)
    cv.over(darken(shade, 0.2), lines([((0.39, y), (0.61, y)) for y in (0.33, 0.27, 0.215)], mw(0.008, 0.003)) * cone * 0.7)
    D(cv, union(*[rect(0.492, y, 0.508, y + 0.03) for y in (0.29, 0.235, 0.18)]), '#4a4a52', depth=-1)
    S(cv, rect(0.41, 0.145, 0.59, 0.168), stone, bv=0.005, sh=0.3)
    cv.over('#3a3a40', lines([((x, 0.128), (x, 0.146)) for x in np.arange(0.42, 0.59, 0.02)] + [((0.41, 0.128), (0.59, 0.128))], mw(0.006, 0.002)) * 0.8)
    S(cv, rect(0.455, 0.085, 0.545, 0.146), '#fff4c8', bv=0.006, gl=0.9, sh=0.2)
    S(cv, union(ell(0.5, 0.085, 0.05, 0.03) * band(-9, 0.086), rect(0.495, 0.03, 0.505, 0.06)), '#3a3a40', bv=0.006, gl=0.5, sh=0.2)
    cv.glow(ell(0.5, 0.115, 0.03), '#fff2b0', 0.07, glow)


@wonder('renaissance', 'sea', tod='dusk', flank='ships', people='none')
def hz_cordouan_lighthouse(cv):
    _cordouan(cv)
    if not ICON:
        for k, a in ((1, 0.85), (-1, 0.45)):                       # the new lens's first beam over the Atlantic
            cv.add('#fff6d0', blur(poly([(0.5, 0.115), (0.5 + k * 0.85, 0.03), (0.5 + k * 0.85, 0.20)]), 0.012) * a)
            cv.add('#ffffff', blur(poly([(0.5, 0.115), (0.5 + k * 0.85, 0.09), (0.5 + k * 0.85, 0.14)]), 0.008) * a * 0.8)
        cv.glow(ell(0.5, 0.115, 0.04), '#fff6c0', 0.10, 1.0)
        ship(cv, 0.98, 0.76, 0.24, kind='sail', d=-1, hull='#3a2a20', sail='#f4e8d0')
        for x in (-0.12, 0.10, 0.90, 1.16):
            cv.add('#ffffff', blur(ell(x, 0.86 + 0.02 * (x > 0.5), 0.06, 0.008), 0.006) * 0.5)


# ===================================================================================== Industrial (3)
@building('industrial', 'town', tod='dusk')
def hz_arc_light_station(cv):
    S(cv, rect(0.10, 0.14, 0.18, 0.86), vgrad('#b0604a', '#7a3a2c', 0.14, 0.86), bv=0.01, sh=0.35)                  # chimney
    D(cv, rect(0.095, 0.14, 0.185, 0.165), '#5a2a20')
    K.puff(cv, 0.15, 0.10, 0.07, 4)
    house(cv, 0.40, 0.86, 0.46, 0.30, wall=BRICK, roof='gable', roofc='#4a4a52', rh=0.12, courses='brick', windows='arched', lit=True)
    thin(cv, union(line(bez((0.58, 0.60), (0.68, 0.66), (0.77, 0.56), 12), mw(0.006, 0.002)),
                   line(bez((0.58, 0.64), (0.68, 0.70), (0.77, 0.60), 12), mw(0.006, 0.002))), '#1a1a1e', sh=0.05)
    lattice_tower(cv, 0.78, 0.88, 0.16, 0.09, 0.025, col='#2a2c32')
    thin(cv, line([(0.78, 0.17), (0.64, 0.17)], mw(0.016, 0.006)), '#2a2c32')
    thin(cv, line([(0.64, 0.17), (0.64, 0.22)], mw(0.008, 0.003)), '#2a2c32')
    cv.glow(ell(0.64, 0.27, 0.05), '#c8e0ff', 0.16, 1.0)
    S(cv, ell(0.64, 0.27, 0.045, 0.05), rgrad(0.63, 0.26, 0.06, '#ffffff', '#c8d8f0'), bv=0.012, gl=0.9, sh=0.2, ol=0.5)
    S(cv, poly([(0.60, 0.235), (0.68, 0.235), (0.66, 0.215), (0.62, 0.215)]), '#2a2c32', bv=0.004, sh=0.1)
    pool(cv, 0.64, 0.90, 0.36, 0.08, '#d8e8ff', 0.35)


def _moon_tower(cv, x, base, top, w0, glow=1.0):
    lattice_tower(cv, x, base, top, w0, w0 * 0.32, col='#4a4e58', n=int((base - top) / 0.035))
    thin(cv, lines([((x, top + (base - top) * 0.35), (x - 0.24, base)), ((x, top + (base - top) * 0.35), (x + 0.24, base))], mw(0.004, 0.0015)), '#5a6070', sh=0, ol=0.2)
    S(cv, ring(x, top - 0.005, 0.11, 0.028, mw(0.016, 0.006)), '#4a4e58', bv=0.004, sh=0.2)
    S(cv, poly([(x - 0.05, top - 0.04), (x, top - 0.075), (x + 0.05, top - 0.04)]), '#3a3e46', bv=0.006, sh=0.2)
    thin(cv, line([(x, top - 0.04), (x, top)], mw(0.01, 0.004)), '#3a3e46')
    cv.add('#c8d8ff', blur(poly([(x - 0.08, top), (x + 0.08, top), (x + 0.75, 1.05), (x - 0.75, 1.05)]), 0.05) * 0.16 * glow)
    for a in range(0, 360, 60):
        lx, ly = x + 0.11 * math.cos(math.radians(a)), top - 0.005 + 0.028 * math.sin(math.radians(a))
        S(cv, rect(lx - 0.006, ly - 0.004, lx + 0.006, ly + 0.012), '#3a3e46', bv=0.002, sh=0, ol=0.3)
        glowdot(cv, lx, ly + 0.018, mw(0.02, 0.009), '#e8f0ff', glow)
    cv.glow(ell(x, top + 0.01, 0.12, 0.035), '#d8e4ff', 0.14, 0.8 * glow)


@wonder('industrial', 'night', tod='night', people='none')
def hz_moonlight_towers(cv):
    """Austin, 1895: a 165-foot triangular iron lattice tower crowned with six carbon arc lamps."""
    rng = cv.rng
    m = Z()
    x = XL
    while x < XR:                                                        # low frontier-town roofs
        w, h = 0.07 + 0.06 * rng.random(), 0.05 + 0.06 * rng.random()
        m = union(m, rect(x, 0.86 - h, x + w, 0.90), poly([(x - 0.005, 0.86 - h), (x + w / 2, 0.86 - h - 0.03 * (rng.random() < 0.6)), (x + w + 0.005, 0.86 - h)]))
        x += w + 0.01
    S(cv, m, '#1c2236', bv=0.004, sh=0.2, ol=0.4)
    for _ in range(int(14 * (XMAX - XMIN))):
        wx, wy = randx(rng), 0.80 + 0.06 * rng.random()
        cv.over('#ffc870', rect(wx, wy, wx + 0.014, wy + 0.018) * m)
    if not ICON:
        # the domed capitol on its rise (left), a church spire (right), a horse tram and strollers
        S(cv, rect(-0.26, 0.70, -0.02, 0.86), '#3a3e52', bv=0.006, sh=0.3)
        S(cv, rect(-0.18, 0.60, -0.10, 0.70), '#3a3e52', bv=0.006, sh=0.3)
        S(cv, ell(-0.14, 0.60, 0.05, 0.07) * band(-9, 0.60), '#4a5068', bv=0.012, gl=0.4, sh=0.2)
        S(cv, rect(-0.144, 0.50, -0.136, 0.535), '#4a5068', bv=0.002, sh=0.1)
        house(cv, 1.12, 0.86, 0.08, 0.16, wall='#2e3448', roof='spire', roofc='#262a3a', rh=0.18, windows='arched', winc='#ffc870', door=False)
        S(cv, rrect(0.68, 0.84, 0.86, 0.93, 0.01), '#6a3a2a', bv=0.006, gl=0.3, sh=0.3)
        D(cv, union(*[rect(0.70 + i * 0.04, 0.855, 0.73 + i * 0.04, 0.88) for i in range(4)]), '#ffd88a')
        horse(cv, 0.94, 0.95, 0.09, d=1, col='#5a4030', legs='walk')
        for i, (xx, c) in enumerate(((0.10, '#3a3a4a'), (0.17, '#6a3a4a'), (0.30, '#2a3a2a'), (1.0, '#4a3a2a'), (-0.05, '#3a2a3a'))):
            figure(cv, xx, 0.98, 0.15, d=1 if i % 2 else -1, pose='walk', coat=c, legs='#2a2420', hat='bowler' if i % 2 else 'top',
                   robe='#5a3a4a' if i == 1 else None)
    _moon_tower(cv, 0.5, 0.92, 0.12, 0.10)


@wonder('industrial', 'harbour', national=True, tod='dusk', horizon=0.56, people='none')
def hz_capstone_beacon(cv):
    """The Lighthouse Board: its Fresnel lens (icon), its Staten Island depot quay in the 1880s (splash)."""
    if ICON:
        K.interior(cv, '#0e1a3a', '#2a4a8a', 0.5, 0.44)
        K.rays(cv, 0.5, 0.42, '#fff2c0', n=16, strength=0.25)
        for i in range(36):                                                          # a ring of rope
            a = i * 10
            x, y = 0.5 + 0.40 * math.cos(math.radians(a)), 0.5 + 0.40 * math.sin(math.radians(a))
            S(cv, rot(ell(x, y, 0.03, 0.016), -a - 50, x, y), '#c8a46a', bv=0.006, gl=0.4, sh=0.1, ol=0.4)
        cv.over('#1e4a7a', band(0.74, 0.86) * ell(0.5, 0.5, 0.37))
        cv.add('#ffffff', lines([((x, 0.76 + 0.02 * (i % 2)), (x + 0.06, 0.76 + 0.02 * (i % 2))) for i, x in enumerate(np.arange(0.14, 0.86, 0.09))], 0.012) * ell(0.5, 0.5, 0.37) * 0.6)
        fresnel(cv, 0.5, 0.44, 0.50)
        return
    # splash: the depot quay, the lens on a trolley, officers and engineers, a tender, Liberty's torch across the bay
    S(cv, rect(XL, 0.78, XR, 1.05), vgrad('#a8a090', '#6a645a', 0.78, 1.0), bv=0.008, sh=0.3)
    S(cv, union(rect(-0.18, 0.47, -0.16, 0.555), rect(-0.19, 0.53, -0.15, 0.56)), '#5a8a7a', bv=0.003, sh=0.1)       # the statue, far off
    S(cv, poly([(-0.20, 0.56), (-0.14, 0.56), (-0.13, 0.575), (-0.21, 0.575)]), '#6a6458', bv=0.003, sh=0.1)
    thin(cv, line([(-0.165, 0.48), (-0.155, 0.45)], 0.003), '#5a8a7a')
    glowdot(cv, -0.155, 0.447, 0.004, '#ffd880', 0.9)
    house(cv, 1.08, 0.80, 0.34, 0.26, wall=BRICK, roof='hip', roofc='#4a4a52', courses='brick', windows='arched', lit=True, door=True)
    ship(cv, -0.08, 0.72, 0.30, kind='tug', d=1, hull='#1a1a1e', trim='#c8342a', upper='#f0ece0', funnel='#1a1a1e')
    S(cv, rect(0.30, 0.76, 0.70, 0.80), '#5a3a22', bv=0.006, sh=0.35)
    fresnel(cv, 0.5, 0.52, 0.42)
    for (x, d_, pose, c) in ((0.22, 1, 'point', '#1e2230'), (0.30, 1, 'stand', '#2a2a36'), (0.76, -1, 'stand', '#1e2a3a'), (0.85, -1, 'hold', '#2a2420')):
        figure(cv, x, 0.96, 0.30, d=d_, pose=pose, coat=c, legs='#1e1e24', hat='top' if x < 0.5 else 'bowler')
    figure(cv, 0.12, 0.97, 0.29, d=1, pose='stand', coat='#1a2440', legs='#1a1e2a', hat='kepi', hatc='#1a2440')


# ===================================================================================== Atomic and Information (3)
@building('atomic', 'workshop')
def hz_neon_sign_works(cv):
    cv.mul(band(-1, 2), 0.55)
    S(cv, rrect(0.10, 0.08, 0.90, 0.56, 0.02), '#1a1418', bv=0.008, gl=0.2, sh=0.4)                        # the black test board
    sp = [(0.40 + 0.20 * (1 if i % 2 == 0 else 0.42) * math.cos(math.radians(-90 + 36 * i)),
           0.31 + 0.20 * (1 if i % 2 == 0 else 0.42) * math.sin(math.radians(-90 + 36 * i))) for i in range(11)]
    glowline(cv, sp, mw(0.026, 0.011), '#ff4ab0', core='#ffe8f6')                       # an abstract sign: a star ...
    arcp = [(0.40 + 0.32 * math.cos(math.radians(a)), 0.31 + 0.21 * math.sin(math.radians(a))) for a in range(150, 391, 10)]
    glowline(cv, arcp, mw(0.022, 0.01), '#3ab8ff', core='#e8f8ff')                      # ... swept by an arrow
    ax, ay = arcp[-1]
    glowline(cv, [(ax - 0.06, ay - 0.02), (ax, ay), (ax - 0.01, ay + 0.06)], mw(0.022, 0.01), '#3ab8ff', core='#e8f8ff')
    S(cv, rect(0.02, 0.70, 0.98, 0.78), vgrad('#6a4a30', '#3a2818', 0.70, 0.78), bv=0.01, sh=0.4)          # the bench
    thin(cv, line([(0.30, 0.66), (0.58, 0.66)], mw(0.022, 0.009)), '#e8eef4', sh=0.2, gloss=0.8)              # a tube over the ribbon burner
    S(cv, rect(0.38, 0.67, 0.50, 0.70), '#5a5a62', bv=0.004, sh=0.2)
    for x in np.arange(0.39, 0.50, 0.02):
        cv.over('#7ac8ff', ell(x, 0.665, 0.006, 0.014))
    cv.glow(rect(0.38, 0.65, 0.50, 0.67), '#4aa8ff', 0.03, 0.8)
    S(cv, union(rect(0.70, 0.62, 0.90, 0.70), ell(0.80, 0.62, 0.10, 0.02)), '#b8bcc4', bv=0.008, gl=0.6, sh=0.3)   # a transformer box
    for x in (0.75, 0.85):
        S(cv, ell(x, 0.60, 0.012), '#d8a030', bv=0.003, sh=0.1)
    cv.add('#ff4ab0', blur(band(0.62, 1.1), 0.05) * 0.08)


@building('atomic', 'interior')
def hz_laser_cutting_shop(cv):
    S(cv, poly([(0.06, 0.88), (0.94, 0.88), (0.84, 0.58), (0.16, 0.58)]), '#e2b72a', bv=0.012, gl=0.4, sh=0.45)        # machine bed
    sheet = poly([(0.12, 0.85), (0.88, 0.85), (0.80, 0.61), (0.20, 0.61)])
    S(cv, sheet, vgrad('#c8ccd2', '#8a9098', 0.61, 0.85), bv=0.004, gl=0.7, sh=0, ol=0.4)
    cv.over('#5a6068', lines([((0.20 + 0.6 * t, 0.61), (0.12 + 0.76 * t, 0.85)) for t in np.linspace(0.1, 0.9, 7)], mw(0.004, 0.0015)) * sheet * 0.35)
    st = [(0.50 + 0.15 * math.cos(math.radians(a)) * (1 if i % 2 == 0 else 0.45), 0.73 + 0.075 * math.sin(math.radians(a)) * (1 if i % 2 == 0 else 0.45)) for i, a in enumerate(range(-90, 271, 36))]
    D(cv, line(st[:8], mw(0.012, 0.005)), '#2a2a2a', depth=-1)                                  # the kerf cut so far
    glowline(cv, st[6:8], mw(0.012, 0.005), '#ff8a2a', core='#fff0c0', strength=0.7)
    px, py = st[7]
    S(cv, rect(0.04, 0.38, 0.96, 0.46), '#e2b72a', bv=0.012, gl=0.5, sh=0.4)                                      # gantry
    for x in (0.08, 0.92):
        S(cv, rect(x - 0.035, 0.38, x + 0.035, 0.68), '#c89a1a', bv=0.01, gl=0.4, sh=0.35)
    S(cv, rrect(px - 0.06, 0.36, px + 0.06, 0.56, 0.015), '#3a3e46', bv=0.012, gl=0.5, sh=0.35)                   # the cutting head
    S(cv, poly([(px - 0.025, 0.56), (px + 0.025, 0.56), (px + 0.008, 0.62), (px - 0.008, 0.62)]), '#9aa0a8', bv=0.004, gl=0.6, sh=0.2)
    glowline(cv, [(px, 0.62), (px, py)], mw(0.012, 0.004), '#ff2a2a', core='#ffd0d0')
    cv.glow(ell(px, py, 0.02), '#ffffff', 0.08, 1.0)
    cv.over('#ffffff', ell(px, py, 0.016))
    rng = cv.rng
    for _ in range(14):
        a = rng.uniform(200, 340)
        L = rng.uniform(0.04, 0.12)
        cv.add('#ffc860', line([(px, py), (px + L * math.cos(math.radians(a)), py + L * 0.6 * math.sin(math.radians(a)) + 0.02)], mw(0.006, 0.002)) * 0.8)
    D(cv, rect(0.70, 0.40, 0.88, 0.44), '#1a1a1a')
    D(cv, union(*[rect(0.71 + i * 0.03, 0.408, 0.73 + i * 0.03, 0.432) for i in range(5)]), '#1a1a1a')


@building('information', 'city', tod='night')
def hz_led_street_lighting(cv):
    S(cv, rect(XL, 0.84, XR, 1.05), vgrad('#2a2c34', '#1a1c22', 0.84, 1.0), bv=0.004, sh=0.2)                    # road
    cv.over('#e8e8e0', union(*[rect(x, 0.925, x + 0.08, 0.94) for x in np.arange(XL, XR, 0.16)]) * 0.8)
    cone = poly([(0.44, 0.24), (0.80, 0.24), (1.00, 0.90), (0.20, 0.90)])
    cv.add('#f4f8ff', blur(cone, 0.03) * np.clip(1.15 - (YN - 0.24) / 0.8, 0, 1) * 0.32)
    pool(cv, 0.60, 0.90, 0.42, 0.07, '#ffffff', 0.55)
    S(cv, rect(0.17, 0.30, 0.205, 0.90), vgrad('#5a5e66', '#2a2c32', 0.3, 0.9), bv=0.01, gl=0.6, sh=0.35)        # the pole and its arm
    S(cv, taper(bez((0.187, 0.31), (0.19, 0.18), (0.40, 0.19), 14), mw(0.034, 0.014), mw(0.022, 0.009)), '#4a4e56', bv=0.008, gl=0.6, sh=0.3)
    S(cv, rect(0.15, 0.86, 0.225, 0.90), '#3a3c42', bv=0.006, sh=0.3)
    S(cv, poly([(0.36, 0.17), (0.86, 0.185), (0.84, 0.235), (0.40, 0.24)]), vgrad('#6a6e78', '#2a2c34', 0.17, 0.24), bv=0.01, gl=0.7, sh=0.4)   # the slim head
    for r_, y in ((0, 0.223), (1, 0.232)):
        for i in range(9):
            x = 0.43 + i * 0.045 + r_ * 0.02
            glowdot(cv, x, y, mw(0.009, 0.004), '#ffffff', 0.9)
    cv.glow(rect(0.42, 0.22, 0.84, 0.24), '#ffffff', 0.05, 0.7)


# ===================================================================================== Transhuman, space (3)
@building('transhuman', 'lab', frame='steel')
def hz_habitat_grow_light_decks(cv):
    cv.fill(vgrad('#3a3a4e', '#20202c', 0.0, 1.0))
    for r_ in (1.10, 0.98, 0.86):                                                   # the curving ribs of the habitat ring
        thin(cv, arc(0.5, 1.45, r_ * 1.05, r_, 200, 340, mw(0.02, 0.008)), '#9aa2b0', sh=0.2)
    for x in (0.08, 0.92):
        S(cv, rect(x - 0.025, 0.10, x + 0.025, 0.96), '#c8ccd4', bv=0.01, gl=0.5, sh=0.35)
    for i, y in enumerate((0.36, 0.60, 0.84)):
        S(cv, rect(0.06, y - 0.235, 0.94, y - 0.21), '#d8dce4', bv=0.004, gl=0.5, sh=0.3)                      # the magenta LED bar
        lit = rect(0.10, y - 0.212, 0.90, y - 0.198)
        cv.over('#ff5ad8', lit)
        cv.glow(lit, '#ff40c8', 0.05, 0.9)
        cv.add('#ff3ac0', blur(poly([(0.10, y - 0.2), (0.90, y - 0.2), (0.94, y), (0.06, y)]), 0.02) * 0.18)
        es = []
        for k in range(9):
            x = 0.13 + k * 0.093
            es += [(x, y - 0.045, 0.045, 0.035), (x - 0.025, y - 0.07, 0.025, 0.03), (x + 0.025, y - 0.07, 0.025, 0.03), (x, y - 0.085, 0.02, 0.03)]
        S(cv, ells(es), vgrad('#a8f070', '#3a9a2a', y - 0.12, y - 0.01), bv=0.01, gl=0.4, sh=0.3)
        S(cv, rect(0.06, y - 0.02, 0.94, y + 0.012), '#f2f4f6', bv=0.004, gl=0.6, sh=0.4)


@building('transhuman', 'orbit', limb_y=1.5)
def hz_reflector_control_center(cv):
    S(cv, ell(0.5, 1.30, 0.95, 0.80), rgrad(0.55, 0.62, 0.8, '#1a2a4a', '#060a18'), bv=0.03, gl=0.2, sh=0, ol=0.4)   # the dark planet
    cv.add('#4a8aff', ring(0.5, 1.30, 0.95, 0.80, mw(0.012, 0.006)) * 0.6)
    rng = cv.rng
    for _ in range(26):
        x, y = 0.15 + 0.7 * rng.random(), 0.56 + 0.06 * rng.random()
        cv.add('#ffc860', ell(x, y, 0.004) * 0.9)
    for j, (y, r_, n) in enumerate(((0.14, 0.020, 9), (0.26, 0.028, 7), (0.40, 0.038, 5))):              # the mirror field
        for i in range(n):
            x = 0.5 + (i - (n - 1) / 2) * (0.75 / n) + (0.02 if j % 2 else 0)
            S(cv, regpoly(x, y, r_, 6, 0.3), rgrad(x - r_ * 0.3, y - r_ * 0.3, r_ * 1.8, '#ffffff', '#8a98b0'), bv=r_ * 0.3, gl=0.9, sh=0.2, ol=0.5)
            if (i + j) % 3 == 0:
                cv.glow(ell(x - r_ * 0.2, y - r_ * 0.2, r_ * 0.3), '#fff6dc', r_ * 1.5, 0.8)
    win = ell(0.5, 0.64, 0.49, 0.62) * band(-1, 0.58)
    frame_m = 1 - win
    cv.over(vgrad('#4a5060', '#1a1c24', 0.0, 1.0), frame_m)
    cv.shape(sub(ell(0.5, 0.64, 0.51, 0.64), win) * band(-1, 0.60), '#8a909c', bevel=0.012, gloss=0.6, shadow=0.3, outline=0.5, ow=mw(0.01, 0.004))
    thin(cv, lines([((0.5, 0.0), (0.5, 0.58)), ((0.22, 0.10), (0.27, 0.58)), ((0.78, 0.10), (0.73, 0.58))], mw(0.012, 0.005)), '#6a707c', sh=0.1)
    S(cv, poly([(0.0, 0.66), (1.0, 0.66), (1.0, 0.76), (0.0, 0.76)]), vgrad('#b8bcc6', '#6a6e78', 0.66, 0.76), bv=0.01, gl=0.5, sh=0.4)   # console
    for x0 in (0.08, 0.56):
        def scr(cv_, x0=x0):
            cv_.over('#0a1830', band(-1, 2))
            cv_.over('#18284a', ell(x0 + 0.18, 0.86, 0.12))
            for k in (-1, 0, 1):
                cv_.add('#ffb040', line([(x0 + 0.18 + k * 0.14, 0.62), (x0 + 0.18 + k * 0.02, 0.80)], mw(0.008, 0.003)) * 0.9)
            cv_.add('#ffc860', ell(x0 + 0.18, 0.81, 0.02) * 0.9)
        m = rect(x0, 0.60, x0 + 0.36, 0.73)
        S(cv, rrect(x0 - 0.015, 0.585, x0 + 0.375, 0.745, 0.01), '#2a2e36', bv=0.006, gl=0.4, sh=0.35)
        inside(cv, m, scr)
        cv.glow(m, '#ffb040', 0.03, 0.2)
    S(cv, rect(0.0, 0.76, 1.0, 1.05), vgrad('#3a3e48', '#1a1c22', 0.76, 1.0), bv=0.004, sh=0.2)


@wonder('transhuman', 'space', people='none')
def hz_lunetta(cv):
    """Krafft Ehricke's Lunetta: orbital mirrors lighting a coast of the night side."""
    ex, ey, er = 0.5, 1.42, 0.86
    S(cv, ell(ex, ey, er * (1.6 if not ICON else 1.0), er), rgrad(0.5, 0.62, 0.9, '#13213e', '#050a18'), bv=0.03, gl=0.15, sh=0, ol=0.4)   # night-side Earth
    cv.add('#5a9aff', ring(ex, ey, er * (1.6 if not ICON else 1.0), er, mw(0.014, 0.006)) * 0.7)
    cv.add('#ffcf70', blur(ell(0.04 if ICON else -0.20, 0.57, 0.10, 0.03), 0.03) * 0.9)                    # the Sun just beyond the edge
    land = poly([(XL, 0.74), (0.20, 0.70), (0.36, 0.72), (0.50, 0.78), (0.62, 0.74), (0.78, 0.80), (XR, 0.78), (XR, 1.1), (XL, 1.1)])
    cv.over('#1a2a3a', land * ell(ex, ey, er * (1.6 if not ICON else 1.0), er) * 0.9)
    rng = cv.rng
    for _ in range(40):
        x, y = 0.40 + 0.30 * rng.random(), 0.75 + 0.05 * rng.random()
        cv.add('#ffc860', ell(x, y, 0.004 + 0.004 * rng.random()) * 0.9)
    cv.glow(ell(0.56, 0.77, 0.10, 0.025), '#ffb040', 0.08, 0.9)
    rx_, ry_, cy = 0.36, 0.10, 0.28
    pts = [(0.5 + rx_ * math.cos(math.radians(a)), cy + ry_ * math.sin(math.radians(a))) for a in range(0, 360, 30)]
    for (x, y) in pts:                                                              # beams from the near half of the ring
        if y > cy - 0.01:
            cv.add('#fff0c8', blur(poly([(x - 0.025, y), (x + 0.025, y), (0.60, 0.77), (0.52, 0.77)]), 0.03) * 0.13)
    thin(cv, ring(0.5, cy, rx_, ry_, mw(0.008, 0.003)), '#9aa2b0', sh=0, ol=0.3)
    for (x, y) in sorted(pts, key=lambda p: p[1]):
        mirror_panel(cv, x, y, 0.065 if y > cy else 0.05, ang=10, lit=0.6)
    if not ICON:
        module_cyl(cv, -0.08, 0.30, 0.22, 0.05, 0, col='#d8dce2', band_='#c8a050')
        S(cv, rect(-0.10, 0.17, -0.06, 0.26), '#c8ccd4', bv=0.008, gl=0.6, sh=0.3)
        S(cv, rect(-0.12, 0.15, -0.04, 0.18), '#9ab8d0', bv=0.006, gl=0.9, sh=0.2)
        cv.glow(rect(-0.12, 0.15, -0.04, 0.18), '#9ad8ff', 0.02, 0.5)
        solar_wing(cv, -0.08, 0.40, 0.20, 0.05, 0)


if __name__ == '__main__':
    run('icons_r11_lb', ICONS, 'r11_lb', procs=4)
