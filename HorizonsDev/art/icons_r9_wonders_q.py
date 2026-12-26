"""Horizons round 9 "Firmament", batch BQ: 21 World Wonders of the Stellar era (icon + splash from ONE scene function,
fin(cv, 'gold', 'gold')).

Sheet order (neighbours differ in shape and main colour) - shape / two colours:
 1 fifteen_hour_week    round wall clock, garden face          gold / green
 2 caplan_thruster      huge Sun + ring machine + jet           yellow / electric blue
 3 chamber_of_hulls     two facing banks under a ring roof      bronze / deep blue
 4 polar_statite        square sail over the white pole         silver / deep blue
 5 great_assembler      gear-shaped atom lattice in a frame     cyan / orange on steel
 6 last_mine            round hatch in grey rock, lamp, wreath  grey / amber
 7 venus_spin_works     pale globe, spin arrow, pellet stream   pale yellow / blue
 8 solar_postal_union   sealed envelope on an orbit line        red / cream
 9 hypertelescope       bowl of round mirrors, beams to focus   silver / gold on black
10 tribunal_of_commons  chairs before a pointed stone arch      stone / brown
11 psyche_works         metal potato asteroid, glowing cut      steel / orange
12 folded_city          Miura-folded sheet with windows         white / pale gold on sky
13 earth_shepherds      Earth + asteroid on a golden loop       blue / gold
14 atomic_library       black crystal cube, cyan dot rows       black / cyan
15 capital_hull         white cylinder, domed cap, banners      white / gold
16 snow_line_aqueduct   chain of foil ice blocks to the Sun     silver-white / blue
17 supramundane_shell   banded giant, green land arc above      orange / green
18 asilomar_compact     glass sphere with a gear machine        glass green / steel
19 kuiper_lantern       small sun in a ring of dark hulls       white-gold / deep blue
20 great_whipple_shield cylinder in a particle veil, sparks     silver-blue / orange
21 shkadov_thruster     Sun beside a huge bowl mirror           gold / silver

Render (from HZ\\art):  python icons_r9_wonders_q.py [ids]           -> icons, sheets out/r9_wonders_q_icon_N.png
                       PAINT_MODE=splash python icons_r9_wonders_q.py -> splashes, out/r9_wonders_q_splash_N.png
                       ... --sheets  only rebuild sheets.  Two worker processes (PAINT_PROCS).
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw
from paint import *
import paint as _P
import kit as K
import kit_extra as X
from icons_r6_outbound import starfield, milkyway, sunstar, orb, rock_field, rotf, _sun_disc, jove_deck, bowl
from icons_r3_oh import cyl_hab, wheel, flare, smooth, shrink, local
from icons_r3_ow_b import cyl_cast, cyl_interior, rell, rock as rock3, mini_cyl, mini_wheel, mini_sphere, sph, ball
from icons_r3_ow_a import drum
from icons_r2_fw_a import glowdot
import kit_people as KP

ICON = (MODE == 'icon')
ICONS = {}
OW = 0.010 if ICON else 0.0035


def reg(fn):
    ICONS[fn.__name__] = fn
    return fn


def mw(i, o):
    return i if ICON else o


# ============================================================== mask helpers
def mpolys(pl, soft=0.6):
    im, d = _P._new()
    for pts in pl:
        d.polygon(_P._p(list(pts)), fill=255)
    return _P._arr(im, soft)


def mdots(ds, soft=0.8):
    im, d = _P._new()
    for (x, y, r) in ds:
        d.ellipse([_P._px(x - r), (y - r) * U, _P._px(x + r), (y + r) * U], fill=255)
    return _P._arr(im, soft)


def mells(es, soft=0.8):
    im, d = _P._new()
    for (x, y, rx, ry) in es:
        d.ellipse([_P._px(x - rx), (y - ry) * U, _P._px(x + rx), (y + ry) * U], fill=255)
    return _P._arr(im, soft)


def msegs(pl, w, soft=0.6):
    """Polylines of width w with round caps and joints."""
    im, d = _P._new()
    ww = max(1, int(round(w * U)))
    r = w * U / 2.0
    for pts in pl:
        P = _P._p(list(pts))
        d.line(P, fill=255, width=ww, joint='curve')
        for (x, y) in (P[0], P[-1]):
            d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    return _P._arr(im, soft)


def qbez(p0, p1, p2, n=40):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in np.linspace(0, 1, n)]


def cbez(p0, p1, p2, p3, n=48):
    out = []
    for t in np.linspace(0, 1, n):
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def at(path, t):
    i = min(len(path) - 1, max(0, int(round(t * (len(path) - 1)))))
    return path[i]


def spacebg(cv, top='#010208', bot='#060a18', n=None, bright=0.9, big=None):
    cv.fill(vgrad(top, bot))
    starfield(cv, mw(26, 130) if n is None else n, bright, big=mw(0, 3) if big is None else big)


def addrgb(cv, field):
    """Screen-add an RGB light field."""
    cv.img = 1 - (1 - cv.img) * (1 - np.clip(field, 0, 1))


def rimlight(cv, m, dx, dy, col, k=0.8):
    """Light the edge of mask m that faces the screen direction (dx, dy)."""
    cv.add(col, np.clip(m - shift(m, -dx, -dy), 0, 1) * k)


def facets(cv, faces, soft=0.7, edge=0.0, ew=1):
    """faces = [(pts, colour), ...] painted back to front on one layer, then composited (painter's order)."""
    rgb = Image.new('RGB', (W, H), (0, 0, 0))
    al = Image.new('L', (W, H), 0)
    dr, da = ImageDraw.Draw(rgb), ImageDraw.Draw(al)
    for pts, col in faces:
        P = _P._p(list(pts))
        c = C(col)
        dr.polygon(P, fill=tuple(int(np.clip(v, 0, 1) * 255 + 0.5) for v in c))
        da.polygon(P, fill=255)
        if edge:
            e = darken(c, edge)
            dr.line(P + [P[0]], fill=tuple(int(np.clip(v, 0, 1) * 255 + 0.5) for v in e), width=ew)
    a = np.asarray(al, np.float32) / 255.0
    c = np.asarray(rgb, np.float32) / 255.0
    if soft:
        s = soft * U / 384.0
        a = ndi.gaussian_filter(a, s)
        c = ndi.gaussian_filter(c, (s, s, 0))
    c = c / np.maximum(a, 1e-4)[..., None]
    cv.over(np.clip(c, 0, 1), a)
    return a


# ============================================================== people
_POSE = {
    'stand': dict(head=(0, -0.89), torso=[(-0.13, -0.79), (0.13, -0.79), (0.10, -0.42), (-0.10, -0.42)],
                  limbs=[([(-0.05, -0.45), (-0.07, 0.0)], 0.085), ([(0.05, -0.45), (0.07, 0.0)], 0.085),
                         ([(-0.12, -0.75), (-0.17, -0.41)], 0.065), ([(0.12, -0.75), (0.17, -0.41)], 0.065)]),
    'talk': dict(head=(0.02, -0.89), torso=[(-0.13, -0.79), (0.13, -0.79), (0.10, -0.42), (-0.10, -0.42)],
                 limbs=[([(-0.05, -0.45), (-0.10, 0.0)], 0.085), ([(0.05, -0.45), (0.12, 0.0)], 0.085),
                        ([(-0.12, -0.75), (-0.17, -0.41)], 0.065), ([(0.12, -0.75), (0.30, -0.72), (0.40, -0.92)], 0.065)]),
    'reach': dict(head=(0.03, -0.88), torso=[(-0.12, -0.79), (0.14, -0.79), (0.10, -0.42), (-0.10, -0.42)],
                  limbs=[([(-0.05, -0.45), (-0.07, 0.0)], 0.085), ([(0.05, -0.45), (0.07, 0.0)], 0.085),
                         ([(-0.12, -0.75), (-0.17, -0.41)], 0.065), ([(0.12, -0.75), (0.42, -0.62)], 0.065)]),
    'cheer': dict(head=(0, -0.89), torso=[(-0.13, -0.79), (0.13, -0.79), (0.10, -0.42), (-0.10, -0.42)],
                  limbs=[([(-0.05, -0.45), (-0.07, 0.0)], 0.085), ([(0.05, -0.45), (0.07, 0.0)], 0.085),
                         ([(-0.12, -0.75), (-0.24, -1.05)], 0.065), ([(0.12, -0.75), (0.24, -1.05)], 0.065)]),
    'sit': dict(head=(0, -0.62), torso=[(-0.12, -0.53), (0.12, -0.53), (0.10, -0.17), (-0.10, -0.17)],
                limbs=[([(-0.02, -0.15), (0.28, -0.14), (0.32, 0.0)], 0.085), ([(0.04, -0.15), (0.30, -0.12), (0.36, 0.0)], 0.085),
                       ([(0.10, -0.48), (0.22, -0.24)], 0.065), ([(-0.10, -0.48), (-0.16, -0.06)], 0.065)]),
    'chair': dict(head=(0, -0.74), torso=[(-0.14, -0.65), (0.14, -0.65), (0.12, -0.30), (-0.12, -0.30)],
                  limbs=[([(-0.06, -0.30), (-0.07, 0.0)], 0.10), ([(0.06, -0.30), (0.07, 0.0)], 0.10),
                         ([(-0.13, -0.61), (-0.11, -0.32)], 0.065), ([(0.13, -0.61), (0.11, -0.32)], 0.065)]),
    'float': dict(head=(0, -0.89), torso=[(-0.13, -0.79), (0.13, -0.79), (0.10, -0.42), (-0.10, -0.42)],
                  limbs=[([(-0.05, -0.45), (-0.16, -0.02)], 0.085), ([(0.05, -0.45), (0.10, -0.12), (0.20, 0.02)], 0.085),
                         ([(-0.12, -0.75), (-0.36, -0.90)], 0.065), ([(0.12, -0.75), (0.36, -0.64)], 0.065)]),
}
SKINS = ('#e2b48e', '#a8744c', '#6a4630', '#f0caa4', '#c08c62')


def _place(it):
    """An entry (x, base, s[, pose[, ang[, flip]]]) as place and arguments for kit_people.stand()."""
    x, b, s = it[0], it[1], it[2]
    pose = it[3] if len(it) > 3 else 'stand'
    ang = it[4] if len(it) > 4 else 0.0
    A = dict({'talk': dict(ra=((0.30, 0.70), (0.39, 0.91)), feet=(-0.085, 0.10)), 'reach': dict(ra=(0.42, 0.63)),
              'cheer': dict(la=((-0.235, 0.86), (-0.22, 1.05)), ra=((0.235, 0.86), (0.22, 1.05))),
              'float': dict(la=((-0.255, 0.82), (-0.37, 0.91)), ra=((0.255, 0.70), (0.37, 0.64)), feet=((-0.16, 0.02), (0.19, -0.02)))}.get(pose, {}))
    if len(it) > 5 and it[5]:
        m = lambda q: None if q is None else tuple((-u, v) for u, v in q) if isinstance(q[0], tuple) else (-q[0], q[1])
        A['la'], A['ra'] = m(A.get('ra')), m(A.get('la'))
        if 'feet' in A:
            f = A['feet']
            A['feet'] = tuple((-q[0], q[1]) if isinstance(q, tuple) else -q for q in f[::-1])
    return x, b, s, pose, ang, bool(len(it) > 5 and it[5]), A


def figs(items, soft=0.7):
    """items: (x, base, s[, pose[, ang[, flip]]]). Returns (body mask, head mask)."""
    b, h = Z(), Z()
    for k, it in enumerate(items):
        x, y, s, pose, ang, fl, A = _place(it)
        bm, hm = KP.stand_m(x, y, s, k, ang=ang, **A)
        b, h = union(b, bm), union(h, hm)
    return b, h


def people(cv, items, cols, skins=SKINS, shadow=0.2, ol=0.5, gloss=0.2, heads=True, hair=None):
    """People one by one, with hair and faces; colour i gets items[i::n].  hair = 'back' or a colour: seen from behind, 'mix': some of them."""
    n = len(cols)
    for i, it in enumerate(items):
        x, y, s, pose, ang, fl, A = _place(it)
        _, hc, wear = KP.who(x + 2.3 * y, i)
        sk = skins[(i * 3 + i // n) % len(skins)]
        if KP.lum(sk) < 0.42:
            hc = '#1c1512'
        front = hair is None or (hair == 'mix' and i % 3 != 0)
        c = KP.vary(cols[i % n], i + 1, 0.05)
        if pose == 'chair':
            KP.chair(cv, x, y, 1.08 * s, c, sk, hc if i % 3 else '#d8d4cc', wear, sh=shadow, ol=ol, trim='#c8a040')
        elif pose == 'sit':                                       # on the ground, from the side
            d = -1 if fl else 1
            q = lambda u, v: (x + d * u * s, y - v * s)
            P = dict(h=q(0.01, 0.60), n=q(0.0, 0.485), p=q(-0.01, 0.09), a1=[q(0.12, 0.31), q(0.25, 0.25)], a2=[q(-0.10, 0.27), q(-0.17, 0.05)], l1=[q(0.25, 0.20), q(0.33, 0.03)],
                     l2=[q(0.24, 0.16), q(0.39, 0.03)], dir=d)
            KP.fig(cv, P, 0.92 * s, c, legc=darken(c, 0.40), skin=sk, ol=ol)
            KP.hair(cv, P['h'][0], P['h'][1], 0.92 * s, d, hc)
        else:
            KP.stand(cv, x, y, s, c, skin=sk, hairc=hc, kind=wear, front=front, ang=ang, sh=max(shadow, 0.10), ol=ol, gloss=0.7 * gloss, ground=shadow > 0, **A)


# ============================================================== bodies
def earth_field(rng, cx, cy, r, cloud=0.55, caps=0.0, landc=('#4f8a3a', '#a08a58'), ocean='#1d5aa8'):
    n = noise(rng, 1.6 / r, 4)
    land = smooth(n, 0.53, 0.575)
    n2 = noise(rng, 3.0 / r, 3)
    col = full3(ocean) * (0.85 + 0.3 * noise(rng, 4.0 / r, 2))[..., None]
    lcol = C(landc[0]) * (1 - n2[..., None]) + C(landc[1]) * n2[..., None]
    col = col * (1 - land[..., None]) + lcol * land[..., None]
    if caps:
        dy = (YN - cy) / r
        cm = smooth(np.abs(dy) + (n2 - 0.5) * 0.2, 1 - caps, 1 - caps + 0.06)
        col = col * (1 - cm[..., None]) + C('#f4f8fc') * cm[..., None]
    cl = smooth(noise(rng, 3.5 / r, 4), 0.56, 0.72) * cloud
    col = col * (1 - cl[..., None]) + C('#ffffff') * cl[..., None]
    return np.clip(col, 0, 1)


def iso_cube(x, y, s, ang=0.0):
    """Masks-points of an isometric block: (top, left, right) polygons, hexagon of radius s."""
    def v(d):
        a = math.radians(d + ang)
        return (x + s * math.cos(a), y - s * math.sin(a))
    c = (x, y)
    return ([v(90), v(150), c, v(30)], [v(150), v(210), v(270), c], [c, v(270), v(330), v(30)])


# ============================================================== 1. The Fifteen-Hour Week
def _clock_face(cv, cx, cy, r, garden=True, tick_w=0.02, hand_w=(0.034, 0.024)):
    face = ell(cx, cy, r)
    if garden:
        cv.over(vgrad('#6cc0f0', '#e2f4fb', cy - r, cy + r * 0.1), face)
        sx, sy = cx - r * 0.45, cy - r * 0.32
        cv.add('#fff4b0', np.clip(1 - np.sqrt((XN - sx) ** 2 + (YN - sy) ** 2) / (r * 0.4), 0, 1) ** 2 * face * 0.9)
        cv.over('#fff6c0', ell(sx, sy, r * 0.11) * face)
        h1 = face * np.clip((YN - (cy + r * 0.08 + r * 0.10 * np.sin((XN - cx) / r * 3.0 + 0.5))) * U / 1.5, 0, 1)
        cv.over(vgrad('#94d464', '#3f8a34', cy, cy + r), h1)
        h2 = face * np.clip((YN - (cy + r * 0.42 + r * 0.08 * np.sin((XN - cx) / r * 4.2 + 2.0))) * U / 1.5, 0, 1)
        cv.over(vgrad('#62b048', '#2a6a28', cy + r * 0.3, cy + r), h2)
        trees = mdots([(cx + r * u, cy + r * v, r * rr) for (u, v, rr) in
                       ((-0.62, 0.12, 0.13), (-0.42, 0.06, 0.10), (0.50, 0.14, 0.12), (0.68, 0.24, 0.10), (-0.1, 0.18, 0.07))])
        cv.shape(trees * face, '#2f7a2c', bevel=r * 0.05, gloss=0.2, shadow=0, outline=0.4, ow=OW * 0.6, grad=0)
        rg = np.random.default_rng(7)
        for colr in ('#ff5a4a', '#ffe04a', '#ffffff', '#ff8ad0'):
            ds = []
            for _ in range(10):
                a, d = rg.random() * 6.283, math.sqrt(rg.random()) * r * 0.85
                x, y = cx + d * math.cos(a), cy + d * math.sin(a)
                if y > cy + r * 0.35:
                    ds.append((x, y, r * 0.035))
            if ds:
                cv.over(colr, mdots(ds) * face)
    else:
        cv.shape(face, rgrad(cx - r * 0.3, cy - r * 0.3, r * 1.6, '#fffdf6', '#d8d0bc'), bevel=r * 0.08, depth=-1,
                 gloss=0.1, shadow=0, outline=0.3, ow=OW, grad=0)
    wedge = pie(cx, cy, r, 270, 302) * face
    cv.shape(wedge, '#4a5462', bevel=r * 0.04, gloss=0.2, shadow=0, outline=0.6, ow=OW * 0.6, grad=0)
    cv.add('#9aa8b8', np.clip(wedge - shift(wedge, 0.003, 0.003), 0, 1) * 0.6)
    tk = []
    for i in range(12):
        a = math.radians(i * 30)
        tk.append([(cx + r * 0.84 * math.cos(a), cy + r * 0.84 * math.sin(a)), (cx + r * 0.96 * math.cos(a), cy + r * 0.96 * math.sin(a))])
    cv.over('#262a34', msegs(tk, tick_w) * 0.85)
    hands = []
    for (ang, L, w) in ((270, 0.80, hand_w[1]), (302, 0.55, hand_w[0])):
        a = math.radians(ang)
        hands.append(msegs([[(cx - r * 0.12 * math.cos(a), cy - r * 0.12 * math.sin(a)), (cx + r * L * math.cos(a), cy + r * L * math.sin(a))]], w))
    cv.shape(union(*hands), '#1e2430', bevel=0.004, gloss=0.5, shadow=0.35, outline=0.5, ow=OW * 0.6, grad=0)
    cv.shape(ell(cx, cy, r * 0.07), '#f0c050', bevel=r * 0.04, gloss=0.7, shadow=0, outline=0.6, ow=OW * 0.6)
    cv.add('#ffffff', rot(ell(cx - r * 0.35, cy - r * 0.48, r * 0.40, r * 0.14, soft=4), 25, cx - r * 0.35, cy - r * 0.48) * face * 0.35)


@reg
def hz_fifteen_hour_week():
    cv = Canvas(90101)
    if ICON:
        K.interior(cv, '#3a2a1c', '#d8b078', 0.42, 0.40)
        cv.mul(np.clip(np.sin(XN * 70) * 0.5 + 0.5, 0, 1) * 0.07, 1)
        cx, cy, r = 0.545, 0.555, 0.31
        cv.mul(blur(ell(cx + 0.03, cy + 0.04, r + 0.05), 0.02), 0.55)
        rim = sub(ell(cx, cy, r + 0.06), ell(cx, cy, r - 0.004))
        cv.shape(rim, agrad('#fff0a8', '#9a6414', 50), bevel=0.035, gloss=0.7, shadow=0, outline=0.75, ow=OW)
        _clock_face(cv, cx, cy, r)
        return fin(cv, 'gold', 'gold')
    vy = 0.47
    g = cyl_cast(cam=(0.0, -0.60), f=0.42, vx=0.5, vy=vy, L=2.6)
    cyl_interior(cv, g, land=('#3a8030', '#8cc04c', '#e2cc6a'), win='#eaf6fc', haze_c='#f4f0e2', hk=2.6, hmax=0.55,
                 lands=((-145, -35), (-5, 85), (115, 205)))
    cv.add('#fff0c0', band(-1, 2) * 0.06)
    # the far end cap: a stone wall with the great clock
    ccx, ccy, cr = 0.5, vy - 0.60 * 0.42 / 2.6, 0.42 / 2.6
    capm = ell(ccx, ccy, cr * 0.99)
    cv.over(rgrad(ccx, ccy, cr, '#f4ead4', '#cbbd9e'), capm)
    wins = [(ccx + cr * 0.86 * math.cos(math.radians(a)), ccy + cr * 0.86 * math.sin(math.radians(a)), cr * 0.045) for a in range(0, 360, 20)]
    cv.over('#8ab8d8', mdots(wins) * 0.8)
    cv.shape(sub(ell(ccx, ccy, cr * 0.74), ell(ccx, ccy, cr * 0.66)), agrad('#fff0a8', '#a87018', 50), bevel=0.008,
             gloss=0.6, shadow=0.3, outline=0.6, ow=OW)
    _clock_face(cv, ccx, ccy, cr * 0.66, garden=False, tick_w=0.006, hand_w=(0.011, 0.008))
    cv.over('#f4f0e2', capm * 0.15)
    # kites and children flying in the light gravity near the axis
    kids = [(0.24, 0.20, 0.055, 'float', 20), (0.78, 0.13, 0.05, 'float', -30), (0.84, 0.33, 0.06, 'float', 10),
            (0.14, 0.38, 0.05, 'float', -15), (1.06, 0.22, 0.045, 'float', 35), (-0.08, 0.18, 0.05, 'float', 5)]
    kites = [(0.31, 0.08, '#e83a2a'), (0.70, 0.05, '#f0c020'), (0.95, 0.24, '#2a7ae8'), (0.06, 0.28, '#30b060'),
             (1.15, 0.10, '#c040d0'), (-0.02, 0.07, '#ff8a20')]
    strs = []
    for (k, (x, y, s, p, a)) in zip(kites, kids):
        strs.append([(x + 0.01, y - s * 0.7), (k[0], k[1] + 0.03)])
    cv.over('#4a4a4a', msegs(strs, 0.0016) * 0.6)
    people(cv, kids, ['#e85a3a', '#3a8ae8', '#f0c040'], shadow=0)
    for (kx, ky, kc) in kites:
        km = mpolys([[(kx, ky - 0.03), (kx + 0.02, ky), (kx, ky + 0.035), (kx - 0.02, ky)]])
        cv.shape(km, kc, bevel=0.004, gloss=0.4, shadow=0.2, outline=0.5, ow=OW)
        tail = [(kx + 0.008 * math.sin(i * 1.3), ky + 0.035 + i * 0.012) for i in range(7)]
        cv.over(kc, msegs([tail], 0.002) * 0.9)
    # terraced lawns in the foreground
    xs = np.linspace(XMIN - 0.05, XMAX + 0.05, 64)
    for (y0, hw, lawn) in ((0.74, 0.022, ('#7cc048', '#4a9a34')), (0.875, 0.03, ('#88c84e', '#3f8a30'))):
        top = [(x, y0 - 0.14 * ((x - 0.5) / 0.8) ** 2) for x in xs]
        bot = [(x, y + hw) for (x, y) in top]
        lawnm = mpolys([bot + [(XMAX + 0.1, 1.05), (XMIN - 0.1, 1.05)]])
        gn = noise(cv.rng, 40, 2)
        cv.over(np.clip(vgrad(lawn[0], lawn[1], y0, 1.0) * (0.9 + 0.2 * gn[..., None]), 0, 1), lawnm)
        wallm = mpolys([top + bot[::-1]])
        cv.shape(wallm, '#d8c49a', bevel=0.006, gloss=0.2, shadow=0.35, outline=0.5, ow=OW, grad=0)
        cv.over('#9a8a6a', wallm * np.clip(np.sin(XN * 140) * 4 - 3.4, 0, 1) * 0.5)
    # musicians on the middle terrace, picnics below
    blankets = [(0.62, 0.815, 0.07, '#e04a3a'), (0.98, 0.81, 0.06, '#3a6ad8'), (-0.12, 0.82, 0.06, '#f0c040'),
                (0.36, 0.955, 0.10, '#f2f2ea'), (0.86, 0.96, 0.09, '#d84aa0'), (-0.02, 0.965, 0.09, '#40a0b0'), (1.18, 0.95, 0.07, '#e07a2a')]
    for (x, y, s, c) in blankets:
        bm = ell(x, y, s, s * 0.28)
        cv.shape(bm, c, bevel=0.004, gloss=0.1, shadow=0.25, outline=0.4, ow=OW, grad=0)
        cv.over('#ffffff', bm * np.clip(np.sin(XN * 260) * np.sin(YN * 260) * 3, 0, 1) * 0.25)
    sitters = [(0.58, 0.82, 0.07, 'sit'), (0.66, 0.815, 0.06, 'sit', 0, True), (0.95, 0.81, 0.065, 'sit'), (-0.14, 0.825, 0.06, 'sit'),
               (0.31, 0.96, 0.10, 'sit'), (0.41, 0.955, 0.085, 'sit', 0, True), (0.82, 0.965, 0.10, 'sit'),
               (0.91, 0.96, 0.07, 'cheer'), (-0.06, 0.97, 0.09, 'sit'), (0.03, 0.97, 0.10, 'stand'), (1.16, 0.955, 0.09, 'sit', 0, True)]
    people(cv, sitters, ['#3a6aa8', '#e8e0c8', '#c84a3a', '#5a8a3a', '#8a5aa8'])
    band_ = [(0.14, 0.77, 0.085, 'stand'), (0.20, 0.765, 0.09, 'reach'), (0.27, 0.77, 0.085, 'stand', 0, True), (0.08, 0.78, 0.08, 'cheer')]
    people(cv, band_, ['#6a3a8a', '#d0a040', '#2a5a7a', '#c04a4a'])
    cv.shape(ell(0.24, 0.715, 0.012, 0.018), '#8a5226', bevel=0.004, gloss=0.5, shadow=0, outline=0.5, ow=OW)
    cv.shape(ell(0.135, 0.725, 0.014, 0.02), '#a86a2a', bevel=0.004, gloss=0.5, shadow=0, outline=0.5, ow=OW)
    return fin(cv, 'gold', 'gold')


# ============================================================== 2. Caplan Thruster
def _ring_machine(cv, cx, cy, rx, ry, ang, col='#33343c', under='#ff9a3a', inner='#a8d8ff'):
    outer = rot(ell(cx, cy, rx, ry), ang, cx, cy)
    hole = rot(ell(cx, cy + ry * 0.08, rx * 0.62, ry * 0.46), ang, cx, cy)
    rm = sub(outer, hole)
    cv.glow(hole, inner, rx * 0.35, 0.7)
    cv.add(inner, hole * 0.35)
    cv.shape(rm, vgrad(lighten(col, 0.25), darken(col, 0.3), cy - ry, cy + ry), bevel=ry * 0.35, depth=1.3, gloss=0.4,
             shadow=0, outline=0.6, ow=OW)
    rimlight(cv, rm, 0.0, mw(0.012, 0.006), under, 0.9)
    # segment lines of the collector
    lu, lv = local(cx, cy, ang)
    th = np.degrees(np.arctan2(lv / ry, lu / rx))
    seg = np.clip(1 - np.abs(((th + 7.5) % 15) - 7.5) / mw(1.5, 0.7), 0, 1)
    cv.mul(seg * rm, 0.35)
    return rm


@reg
def hz_caplan_thruster():
    cv = Canvas(90102)
    spacebg(cv, '#010104', '#06040a')
    if ICON:
        _sun_disc(cv, 0.10, 0.96, 0.50, corona=1.0, reach=0.45)
        mx, my = 0.64, 0.36
        # the gas stream lifted from the Sun into the collector
        st = cbez((0.42, 0.62), (0.48, 0.52), (0.58, 0.48), (mx - 0.02, my + 0.04), 40)
        sm = msegs([st], 0.05)
        cv.glow(sm, '#ff9a30', 0.03, 0.8)
        cv.add('#ffd27a', blur(sm, 0.01) * 0.7)
        cv.add('#ffffff', msegs([st], 0.012) * 0.6)
        # the jet
        flare(cv, mx + 0.03, my - 0.03, -42, 0.60, 0.05, '#5aa8ff', '#ffffff', 1.0)
        _ring_machine(cv, mx, my, 0.20, 0.085, 42)
        cv.add('#ffffff', ell(mx, my, 0.03) * 0.9)
        return fin(cv, 'gold', 'gold')
    # the blazing surface of the Sun across the bottom
    _sun_disc(cv, 0.5, 2.25, 1.62, corona=1.0, reach=0.10)
    rg = np.random.default_rng(5)
    gr = noise(cv.rng, 60, 2)
    surf = ell(0.5, 2.25, 1.62)
    cv.mul(surf * np.clip((gr - 0.55) * 3, 0, 1), 0.18)
    cv.add('#ffb040', np.clip(1 - np.abs(YN - (2.25 - np.sqrt(np.clip(1.62 ** 2 - (XN - 0.5) ** 2, 0, None)))) / 0.05, 0, 1) * 0.5)
    mx, my = 0.56, 0.30
    spots = [(0.16, 0.74), (0.40, 0.69), (0.78, 0.70), (1.02, 0.75)]
    mirrors = [(0.06, 0.52, 25), (0.33, 0.50, -10), (0.86, 0.50, 15), (1.12, 0.55, -25)]
    beams = Z()
    for (sx, sy), (qx, qy, a) in zip(spots, mirrors):
        beams = union(beams, poly([(qx - 0.03, qy), (qx + 0.03, qy), (sx + 0.006, sy), (sx - 0.006, sy)], soft=2))
    cv.add('#fff6e0', beams * 0.35)
    for (sx, sy) in spots:
        cv.glow(ell(sx, sy, 0.03, 0.012), '#ffffff', 0.03, 1.0)
        cv.add('#ffffff', ell(sx, sy, 0.025, 0.009, soft=3))
    for (qx, qy, a) in mirrors:
        mm = rot(rrect(qx - 0.04, qy - 0.008, qx + 0.04, qy + 0.008, 0.003), a, qx, qy)
        cv.shape(mm, agrad('#ffffff', '#9a9aa8', 60), bevel=0.004, gloss=0.9, shadow=0, outline=0.6, ow=OW)
    # plasma streams rising into the collector
    for (sx, sy) in spots:
        st = cbez((sx, sy), (sx, sy - 0.18), (mx + (sx - mx) * 0.3, my + 0.22), (mx + (sx - mx) * 0.12, my + 0.05), 50)
        sm = msegs([st], 0.022)
        cv.glow(sm, '#ff8a20', 0.03, 0.7)
        cv.add('#ffd890', blur(sm, 0.004) * 0.8)
        cv.add('#ffffff', msegs([st], 0.004) * 0.5)
    flare(cv, mx + 0.03, my - 0.04, -38, 1.2, 0.03, '#5aa8ff', '#ffffff', 1.0)
    _ring_machine(cv, mx, my, 0.24, 0.085, 6)
    cv.add('#ffffff', ell(mx, my - 0.01, 0.03, 0.015) * 0.9)
    # habitats far off for scale
    for (x, y, L, a) in ((-0.12, 0.12, 0.03, 20), (0.02, 0.20, 0.022, 35), (1.12, 0.14, 0.026, -10)):
        mini_cyl(cv, x, y, L, L * 0.32, a, col='#c8ccd4', win='#ffd890')
    return fin(cv, 'gold', 'gold')


# ============================================================== 3. The Chamber of Hulls
@reg
def hz_chamber_of_hulls():
    cv = Canvas(90103)
    if ICON:
        K.interior(cv, '#050a20', '#24407a', 0.52, 0.44)
        cv.add('#c8d8ff', poly([(0.46, 0.26), (0.66, 0.26), (0.76, 0.88), (0.36, 0.88)], soft=8) * 0.12)
        cv.shape(ell(0.54, 0.82, 0.40, 0.09), '#1a2a54', bevel=0.02, gloss=0.2, shadow=0, outline=0.5, ow=OW)
        cv.add('#7fb0ff', ring(0.54, 0.82, 0.16, 0.035, 0.008) * 0.7)
        roof = sub(ell(0.59, 0.21, 0.32, 0.085), ell(0.59, 0.215, 0.24, 0.05))
        cv.shape(roof, agrad('#f6cc78', '#8a5a20', 60), bevel=0.025, gloss=0.6, shadow=0.3, outline=0.6, ow=OW)
        cx, cy = 0.70, 0.62
        for i, (rx, w) in enumerate(((0.54, 0.075), (0.44, 0.07), (0.34, 0.065))):
            ry = rx * 0.55
            bank = arc(cx, cy, rx, ry, 132, 228, w)
            cv.shape(bank, mix('#d89a48', '#7a4a1a', i * 0.25), bevel=0.02, gloss=0.4, shadow=0.35, outline=0.6, ow=OW)
            ds = [(cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)) - w * 0.6, 0.019)
                  for a in np.linspace(136, 224, 8 - i)]
            cv.shape(mdots(ds), '#f4e8cc', bevel=0.008, gloss=0.3, shadow=0.2, outline=0.5, ow=OW * 0.7)
        cx2, cy2, rx2, ry2, w2 = 0.40, 0.62, 0.40, 0.24, 0.085
        tier = arc(cx2, cy2, rx2, ry2, -36, 36, w2)
        cv.shape(tier, vgrad('#7aa8f0', '#2a4a9a', cy2 - ry2, cy2 + ry2), bevel=0.022, gloss=0.5, shadow=0.35, outline=0.6, ow=OW)
        hs = [(cx2 + rx2 * math.cos(math.radians(a)), cy2 + ry2 * math.sin(math.radians(a)) - w2 * 0.62) for a in (-27, -9, 9, 27)]
        cv.shape(mdots([(x, y, 0.028) for (x, y) in hs]), '#f4e8cc', bevel=0.01, gloss=0.4, shadow=0.25, outline=0.6, ow=OW * 0.8)
        cv.over('#f6cc60', mdots([(x, y + w2 * 0.62, 0.014) for (x, y) in hs]) * tier)
        return fin(cv, 'gold', 'gold')
    K.interior(cv, '#030716', '#1c3266', 0.55, 0.40)
    for k in range(-8, 9):
        cv.add('#2a4a8a', arc(0.5 + k * 0.17, 0.55, 0.06 + abs(k) * 0.01, 0.6, 200, 340, 0.004) * 0.35)
    roof = sub(ell(0.5, 0.02, 1.0, 0.16), ell(0.5, 0.0, 0.92, 0.11))
    cv.shape(roof, agrad('#f0c070', '#7a4a18', 70), bevel=0.02, gloss=0.6, shadow=0.3, outline=0.6, ow=OW)
    lamps = [(0.5 + 0.96 * math.cos(math.radians(a)), 0.02 + 0.135 * math.sin(math.radians(a)), 0.006) for a in range(20, 170, 10)]
    cv.glow(mdots(lamps), '#ffe0a0', 0.01, 0.9)
    # tally columns hanging from the roof: one weighted, one equal
    for (x, c, hs) in ((0.43, '#e0a050', (0.9, 0.6, 1.0, 0.4, 0.75, 0.3)), (0.57, '#6aa8ff', (0.6, 0.6, 0.6, 0.6, 0.6, 0.6))):
        pm = rrect(x - 0.05, 0.12, x + 0.05, 0.36, 0.01)
        cv.shape(pm, '#0c1428', bevel=0.006, gloss=0.3, shadow=0.3, outline=0.6, ow=OW)
        for j, hh in enumerate(hs):
            y = 0.15 + j * 0.035
            bm = rect(x - 0.04, y, x - 0.04 + 0.08 * hh, y + 0.022)
            cv.glow(bm, c, 0.01, 0.6)
            cv.over(c, bm)
        cv.over('#8a6a40', line([(x, 0.12), (x, 0.06)], 0.003))
    # the great amphitheatre (left), packed with delegates
    cx, cy = 0.66, 0.70
    rg = np.random.default_rng(31)
    tiers = np.arange(0.32, 1.02, 0.06)
    for i, rx in enumerate(tiers[::-1]):
        ry = rx * 0.52
        bank = arc(cx, cy, rx, ry, 112, 248, 0.03)
        cv.shape(bank, mix('#c88a3a', '#6a3e16', (i % 2) * 0.35 + 0.1), bevel=0.008, gloss=0.3, shadow=0.3, outline=0.5, ow=OW)
        bodies = {c: [] for c in range(4)}
        heads = []
        for a in np.arange(116, 244, 1.25 / rx):
            x, y = cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)) - 0.022
            if x > 0.36:
                continue
            k = int(rg.integers(0, 4))
            bodies[k].append((x, y + 0.006, 0.0085))
            heads.append((x, y - 0.008, 0.0055))
        for k, colr in enumerate(('#e8e0d0', '#3a4a7a', '#8a2a2a', '#2a6a5a')):
            if bodies[k]:
                cv.over(colr, mdots(bodies[k]) * 0.95)
        cv.over('#d8a880', mdots(heads) * 0.95)
    # the ring of equal seats (right): one for every hull
    rx0, ry0, rcx, rcy = 0.26, 0.09, 1.00, 0.62
    seatpos = [(rcx + rx0 * math.cos(math.radians(a)), rcy + ry0 * math.sin(math.radians(a)), a) for a in range(0, 360, 20)]
    back = [p for p in seatpos if math.sin(math.radians(p[2])) < 0]
    front = [p for p in seatpos if math.sin(math.radians(p[2])) >= 0]

    def seats(lst):
        for (x, y, a) in sorted(lst, key=lambda p: p[1]):
            s = 0.8 + 0.4 * (y - rcy + ry0) / (2 * ry0)
            sm = rrect(x - 0.016 * s, y - 0.06 * s, x + 0.016 * s, y + 0.008 * s, 0.006)
            cv.shape(sm, '#ece6d4', bevel=0.004, gloss=0.4, shadow=0.25, outline=0.6, ow=OW)
            cv.shape(ell(x, y - 0.04 * s, 0.007 * s), '#3a6ad8', bevel=0.003, gloss=0.5, shadow=0, outline=0.4, ow=OW)
            cv.over('#f0c060', ring(x, y - 0.04 * s, 0.0105 * s, 0.004 * s, 0.002) * 0.9)
    seats(back)
    cv.shape(ring(rcx, rcy, rx0, ry0, 0.012), agrad('#f0c070', '#7a4a18', 40), bevel=0.006, gloss=0.6, shadow=0.3, outline=0.6, ow=OW)
    cv.add('#6aa8ff', ell(rcx, rcy, rx0 * 0.8, ry0 * 0.6, soft=10) * 0.25)
    seats(front)
    # clerks floating between the chambers with glowing tally boards
    clerks = [(0.44, 0.56, 0.12, 'float', 15), (0.60, 0.42, 0.10, 'float', -20), (0.72, 0.62, 0.11, 'float', 30)]
    people(cv, clerks, ['#efe6d0', '#e2dac2', '#f2ead6'], shadow=0)
    for (x, y) in ((0.48, 0.47), (0.635, 0.35), (0.765, 0.52)):
        bm = rot(rrect(x - 0.018, y - 0.012, x + 0.018, y + 0.012, 0.003), 15, x, y)
        cv.glow(bm, '#5ae0ff', 0.015, 0.8)
        cv.shape(bm, '#8af0ff', bevel=0.003, gloss=0.5, shadow=0, outline=0.4, ow=OW)
    return fin(cv, 'gold', 'gold')


# ============================================================== 4. The Polar Statite
def _sail(cv, pts, col='#e6eef6', pod='#d8b050', boom='#8a96a8', sheen=(0.3, 0.3)):
    m = mpolys([pts])
    g = agrad(lighten(col, 0.3), darken(col, 0.3), 30)
    n = noise(cv.rng, mw(20, 40), 2)
    cv.glow(m, '#cfe4ff', mw(0.03, 0.02), 0.5)
    cv.shape(m, np.clip(g * (0.92 + 0.16 * n[..., None]), 0, 1), bevel=0, gloss=0, shadow=0, outline=0.5, ow=OW)
    cx = sum(p[0] for p in pts) / 4
    cy = sum(p[1] for p in pts) / 4
    cv.add('#ffffff', m * np.clip(1 - np.sqrt((XN - cx + sheen[0] * 0.3) ** 2 + (YN - cy + sheen[1] * 0.1) ** 2) / 0.35, 0, 1) ** 2 * 0.6)
    bm = msegs([[pts[0], pts[2]], [pts[1], pts[3]]], mw(0.008, 0.003))
    cv.over(boom, bm * m * 0.8)
    pm = rrect(cx - mw(0.03, 0.014), cy - mw(0.02, 0.01), cx + mw(0.03, 0.014), cy + mw(0.02, 0.01), 0.004)
    cv.shape(pm, pod, bevel=0.006, gloss=0.6, shadow=0, outline=0.6, ow=OW)
    return m, (cx, cy)


@reg
def hz_polar_statite():
    cv = Canvas(90104)
    spacebg(cv, '#01030c', '#06163a')
    rng = np.random.default_rng(44)
    if ICON:
        ex, ey, er = 0.52, 0.90, 0.42
        px, py = 0.52, 0.72
    else:
        ex, ey, er = 0.5, 1.40, 1.02
        px, py = 0.5, 0.78
    if ICON:
        field = earth_field(rng, ex, ey, er, cloud=0.45)
        capd = np.sqrt(((XN - px) / (er * 0.42)) ** 2 + ((YN - py) / (er * 0.17)) ** 2) + (noise(rng, 2.5 / er, 3) - 0.5) * 0.5
        capm = smooth(1.0 - capd, -0.05, 0.08)
        field = field * (1 - capm[..., None]) + C('#f2f8fc') * capm[..., None]
    else:
        field = earth_field(rng, ex, ey, er, cloud=0.0)
        capd = np.sqrt(((XN - px) / (er * 0.34)) ** 2 + ((YN - py) / (er * 0.12)) ** 2)
        capd = capd + (noise(rng, 16, 3) - 0.5) * 0.22 + (noise(rng, 60, 2) - 0.5) * 0.06
        sea = smooth(1.55 - capd, -0.02, 0.02)
        ocean = C('#123c78') * (0.85 + 0.3 * noise(rng, 20, 2))[..., None]
        field = field * (1 - sea[..., None]) + ocean * sea[..., None]
        floes = smooth(noise(rng, 90, 2), 0.62, 0.66) * smooth(1.25 - capd, -0.1, 0.1) * sea
        field = field * (1 - floes[..., None]) + C('#cfe2f0') * floes[..., None]
        capm = smooth(1.0 - capd, -0.006, 0.006)
        ice = C('#eef6fc') * (0.86 + 0.18 * noise(rng, 30, 3))[..., None]
        ice = ice * (1 - 0.18 * np.clip(1 - np.abs(noise(rng, 14, 3) - 0.5) / 0.03, 0, 1))[..., None]
        ice = ice * (1 - 0.25 * smooth(capd, 0.75, 1.0))[..., None] + C('#a8c8e0') * (0.25 * smooth(capd, 0.75, 1.0))[..., None]
        field = field * (1 - capm[..., None]) + ice * capm[..., None]
        cl = smooth(noise(rng, 8, 4), 0.60, 0.74) * 0.55 * smooth(capd, 1.7, 2.1)
        field = field * (1 - cl[..., None]) + C('#ffffff') * cl[..., None]
    disc, lam = orb(cv, ex, ey, er, field, light=(-0.25, -0.55, 0.8), amb=0.05, gamma=0.8, atmo='#8fc8ff', atmo_s=0.7)
    if not ICON:
        night = smooth(XN, 0.92, 1.18) * disc
        cv.mul(night, 0.8)
        towns = []
        for _ in range(70):
            x = 0.95 + rng.random() * 0.3
            y = ey - math.sqrt(max(0.0, er * er - (x - ex) ** 2)) + 0.02 + rng.random() * 0.5
            towns.append((x, y, 0.002 + 0.002 * rng.random()))
        tm = mdots(towns) * disc * night
        cv.glow(tm, '#ffb050', 0.006, 0.9)
        cv.add('#ffd890', tm)
        mini_wheel(cv, -0.12, 0.14, 0.05, tilt=-15, col='#e4e8ee')
        sail = [(0.04, 0.29), (0.50, 0.08), (0.98, 0.25), (0.53, 0.47)]
        tgt = [(1.00, 0.50), (1.08, 0.58), (1.16, 0.66), (-0.12, 0.14)]
    else:
        sail = [(0.27, 0.31), (0.58, 0.14), (0.89, 0.30), (0.57, 0.45)]
        tgt = []
    pc = (sum(p[0] for p in sail) / 4, sum(p[1] for p in sail) / 4)
    bm = msegs([[pc, (px, py)]], mw(0.010, 0.003))
    cv.glow(bm, '#7fd0ff', mw(0.02, 0.01), 0.8)
    cv.add('#e6f6ff', bm * 0.8)
    if tgt:
        tb = msegs([[pc, t] for t in tgt], 0.0015)
        cv.add('#9fd8ff', tb * 0.35)
    _sail(cv, sail)
    return fin(cv, 'gold', 'gold')


# ============================================================== 5. The Great Assembler
def _particles(cv, cx, cy, sx, sy, n, r, col, seed, k=0.9, mask=None):
    rg = np.random.default_rng(seed)
    xs = cx + rg.normal(0, sx, n)
    ys = cy + rg.normal(0, sy, n)
    m = mdots([(x, y, r * (0.5 + rg.random())) for x, y in zip(xs, ys)], soft=1.0)
    if mask is not None:
        m = m * mask
    cv.glow(m, col, r * 3, 0.6)
    cv.add(lighten(col, 0.5), m * k)


@reg
def hz_great_assembler():
    cv = Canvas(90105)
    if ICON:
        K.interior(cv, '#0a0d12', '#3a4654', 0.55, 0.55)
        cx, cy = 0.55, 0.56
        hexo = regpoly(cx, cy, 0.39, 6, 0.0)
        hexi = regpoly(cx, cy, 0.33, 6, 0.0)
        fr = sub(hexo, hexi) * (1 - rect(cx + 0.25, cy - 0.08, 1.0, cy + 0.08))
        cv.shape(fr, agrad('#c8d0d8', '#4a525c', 50), bevel=0.02, gloss=0.6, shadow=0.35, outline=0.65, ow=OW)
        cv.glow(ell(cx, cy, 0.10), '#ff9a30', 0.10, 0.9)
        # atoms strung along the outline of a gear, a ring of atoms round its hub and spokes between
        Ro, Ri, nt = 0.30, 0.225, 8
        outline = []
        for k in range(nt):
            a0 = 2 * math.pi * k / nt
            for (rr, da) in ((Ri, -0.50), (Ri, -0.22), (Ro, -0.15), (Ro, 0.15), (Ri, 0.22)):
                a = a0 + da * (2 * math.pi / nt)
                outline.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        outline.append(outline[0])
        nodes = []
        for i in range(len(outline) - 1):
            (x0_, y0_), (x1_, y1_) = outline[i], outline[i + 1]
            n = max(1, int(round(math.hypot(x1_ - x0_, y1_ - y0_) / 0.046)))
            for t in range(n):
                nodes.append((x0_ + (x1_ - x0_) * t / n, y0_ + (y1_ - y0_) * t / n))
        bonds = [[nodes[i], nodes[(i + 1) % len(nodes)]] for i in range(len(nodes))]
        hub = [(cx + 0.10 * math.cos(2 * math.pi * k / 12), cy + 0.10 * math.sin(2 * math.pi * k / 12)) for k in range(12)]
        bonds += [[hub[i], hub[(i + 1) % 12]] for i in range(12)]
        for k in range(0, 12, 3):
            a = 2 * math.pi * k / 12
            sp_ = [(cx + r_ * math.cos(a), cy + r_ * math.sin(a)) for r_ in (0.10, 0.142, 0.184, 0.225)]
            bonds += [[sp_[i], sp_[i + 1]] for i in range(3)]
            nodes += sp_[1:3]
        nodes += hub
        bm = msegs(bonds, 0.013)
        cv.glow(bm, '#30c8ff', 0.02, 0.8)
        cv.add('#7fe8ff', bm * 0.9)
        rg = np.random.default_rng(3)
        hot = [n for n in nodes if rg.random() < 0.18]
        nm = mdots([(x, y, 0.020) for (x, y) in nodes])
        cv.shape(nm, '#bff4ff', bevel=0.008, gloss=0.7, shadow=0, outline=0.5, ow=OW * 0.7)
        hm = mdots([(x, y, 0.021) for (x, y) in hot])
        cv.glow(hm, '#ff9a30', 0.02, 0.9)
        cv.over('#ffb050', hm)
        return fin(cv, 'gold', 'gold')
    cv.fill(vgrad('#06080c', '#1a2028'))
    # ribs and gantries of the hall
    for k in range(-6, 12):
        x = -0.25 + k * 0.1
        rb = rect(x - 0.008, 0.0, x + 0.008, 0.86)
        cv.shape(rb, '#2a323c', bevel=0.004, gloss=0.3, shadow=0, outline=0.4, ow=OW)
    for y in (0.08, 0.22):
        cv.shape(band(y - 0.012, y + 0.012), '#36404c', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.5, ow=OW)
    addrgb(cv, rgrad(0.5, 0.45, 0.9, '#203850', '#000000') * 0.5)
    # three works growing out of the feedstock
    gal = 0.86
    feeds = [((-0.08, gal), (0.02, 0.52)), ((0.50, gal), (0.50, 0.42)), ((1.06, gal), (1.00, 0.50))]
    for (a, b) in feeds:
        st = cbez(a, (a[0], a[1] - 0.15), (b[0] + (a[0] - b[0]) * 0.2, b[1] + 0.15), b, 40)
        sm = msegs([st], 0.016)
        cv.glow(sm, '#ff8a20', 0.03, 0.8)
        cv.add('#ffd090', sm)
    # hull section (left)
    hcx, hcy = 0.02, 0.80
    hull = sub(ell(hcx, hcy, 0.30, 0.42), ell(hcx + 0.03, hcy + 0.02, 0.26, 0.38)) * rect(-0.4, 0.30, 0.4, 0.78)
    grow = smooth(YN, 0.50, 0.53)
    cv.shape(hull * grow, vgrad('#b8c0c8', '#5a626c', 0.4, 0.8), bevel=0.01, gloss=0.5, shadow=0.3, outline=0.6, ow=OW)
    cv.mul(hull * grow * np.clip(1 - np.abs(((YN * 30) % 1) - 0.5) / 0.06, 0, 1), 0.3)
    cv.add('#7fe8ff', hull * (1 - grow) * 0.25)
    cv.glow(hull * np.clip(1 - np.abs(YN - 0.515) / 0.01, 0, 1), '#ffb050', 0.01, 1.0)
    _particles(cv, 0.0, 0.42, 0.12, 0.06, 500, 0.0022, '#40d0ff', 11, mask=None)
    # engine bell (centre)
    bx = 0.50
    bell = mpolys([[(bx - 0.05, 0.30), (bx + 0.05, 0.30), (bx + 0.06, 0.40), (bx + 0.11, 0.56), (bx + 0.19, 0.74),
                    (bx - 0.19, 0.74), (bx - 0.11, 0.56), (bx - 0.06, 0.40)]])
    grow = smooth(YN, 0.40, 0.43)
    cv.shape(bell * grow, hgrad('#e8a870', '#6a3a1c', bx - 0.2, bx + 0.2), bevel=0.02, gloss=0.6, shadow=0.3, outline=0.6, ow=OW)
    cv.add('#7fe8ff', bell * (1 - grow) * 0.3)
    cv.glow(bell * np.clip(1 - np.abs(YN - 0.415) / 0.01, 0, 1), '#ffb050', 0.01, 1.0)
    cv.over('#2a1a10', ell(bx, 0.74, 0.19, 0.03) * 0.9)
    _particles(cv, bx, 0.33, 0.09, 0.06, 500, 0.0022, '#40d0ff', 12)
    # telescope mirror (right): hexagonal segments, half grown
    mx, my = 1.00, 0.46
    segs = []
    for j in range(-3, 4):
        for i in range(-4, 5):
            x = mx + (i + 0.5 * (j % 2)) * 0.05
            y = my + j * 0.05 * 0.866 * 0.75
            if ((x - mx) / 0.2) ** 2 + ((y - my) / 0.15) ** 2 < 1:
                segs.append((x, y))
    done = [s for s in segs if (s[0] - mx) + (s[1] - my) * 1.2 > -0.02]
    todo = [s for s in segs if s not in done]
    dm = mpolys([[(x + 0.024 * math.cos(math.radians(60 * k + 30)), y + 0.024 * 0.75 * math.sin(math.radians(60 * k + 30))) for k in range(6)] for (x, y) in done])
    cv.shape(ell(mx, my + 0.01, 0.22, 0.17) * 0 + dm, agrad('#fff0b0', '#a87a20', 40), bevel=0.006, gloss=0.8, shadow=0.3, outline=0.6, ow=OW)
    for (x, y) in todo:
        _particles(cv, x, y, 0.012, 0.009, 18, 0.002, '#40d0ff', int(x * 1000 + y * 100))
    # gallery with engineers
    cv.shape(band(gal, 1.05), vgrad('#2a2420', '#0c0a08', gal, 1.0), bevel=0.006, gloss=0.2, shadow=0.4, outline=0.6, ow=OW)
    cv.add('#ffb060', band(gal, gal + 0.006) * 0.6)
    rail = union(band(gal - 0.05, gal - 0.044), *[rect(x - 0.003, gal - 0.05, x + 0.003, gal) for x in np.arange(-0.24, 1.26, 0.1)])
    cv.over('#5a626c', rail)
    eng = [(x, gal + 0.12, 0.17, 'stand' if i % 3 else 'reach', 0, i % 2 == 0) for i, x in enumerate((-0.16, 0.10, 0.18, 0.66, 0.78, 1.14))]
    people(cv, eng, ['#e8e0d0', '#d0a050', '#5a8ab8'], shadow=0, hair='back')
    return fin(cv, 'gold', 'gold')


# ============================================================== 6. The Last Mine
def _rockwall(cv, base='#5c5852', scale=7, light=1.0):
    n = noise(cv.rng, scale, 5)
    n2 = noise(cv.rng, scale * 3.5, 3)
    col = C(base) * ((0.55 + 0.7 * n) * (0.85 + 0.3 * n2))[..., None] * light
    crack = np.clip(1 - np.abs(n - 0.5) / 0.012, 0, 1) * 0.5
    cv.fill(np.clip(col * (1 - crack[..., None]), 0, 1))


def _hatch(cv, cx, cy, r):
    cv.mul(blur(ell(cx + 0.02, cy + 0.03, r * 1.16), 0.02), 0.7)
    cv.shape(ell(cx, cy, r * 1.08), agrad('#7a8088', '#2e3238', 50), bevel=r * 0.15, gloss=0.4, shadow=0, outline=0.7, ow=OW)
    plate = ell(cx, cy, r * 0.88)
    cv.shape(plate, rgrad(cx - r * 0.3, cy - r * 0.3, r * 1.4, '#a8aeb4', '#4c5258'), bevel=r * 0.10, gloss=0.5, shadow=0.4, outline=0.6, ow=OW)
    cv.shape(ring(cx, cy, r * 0.66, r * 0.66, r * 0.035), '#5a6066', bevel=r * 0.02, depth=-1, gloss=0.2, shadow=0, outline=0, ow=OW)
    bolts = [(cx + r * 0.97 * math.cos(math.radians(a)), cy + r * 0.97 * math.sin(math.radians(a)), r * 0.045) for a in range(0, 360, 30)]
    cv.shape(mdots(bolts), '#c0c6cc', bevel=r * 0.03, gloss=0.6, shadow=0, outline=0.5, ow=OW * 0.6)
    hw = union(ring(cx, cy, r * 0.25, r * 0.25, r * 0.06),
               msegs([[(cx - r * 0.25, cy), (cx + r * 0.25, cy)], [(cx, cy - r * 0.25), (cx, cy + r * 0.25)]], r * 0.05))
    cv.shape(hw, '#2e3238', bevel=r * 0.03, gloss=0.5, shadow=0.4, outline=0.6, ow=OW)


def _lamp(cv, x, y, s):
    cv.over('#2a2a2a', msegs([[(x, y - s * 1.8), (x, y - s * 0.9)]], max(0.003, s * 0.12)) * 0.9)
    cv.glow(ell(x, y, s), '#ffb040', s * 4, 0.9)
    cv.add('#ff9a30', ell(x, y, s * 6, soft=20) * 0.15)
    cv.shape(rrect(x - s * 0.6, y - s * 1.0, x + s * 0.6, y - s * 0.55, s * 0.2), '#b88a3a', bevel=s * 0.2, gloss=0.6, shadow=0.3, outline=0.6, ow=OW)
    cv.shape(ell(x, y, s * 0.55, s * 0.62), '#ffe4a0', bevel=s * 0.2, gloss=0.9, shadow=0, outline=0.5, ow=OW)
    cv.shape(rrect(x - s * 0.65, y + s * 0.5, x + s * 0.65, y + s * 0.85, s * 0.2), '#8a6428', bevel=s * 0.2, gloss=0.5, shadow=0.3, outline=0.6, ow=OW)


def _wreath(cv, cx, cy, s):
    leaves = Z()
    for side in (-1, 1):
        for k in range(7):
            t = k / 6.0
            a = math.radians(90 + side * (20 + t * 120))
            x, y = cx + s * math.cos(a), cy - s * 0.55 + s * math.sin(a) * 0.9
            leaves = union(leaves, X.leaf(x, y, s * 0.38, math.degrees(a) + side * 70 + 180))
    stem = union(arc(cx, cy - s * 0.55, s * 0.95, s * 0.85, 110, 250, s * 0.05), arc(cx, cy - s * 0.55, s * 0.95, s * 0.85, -70, 70, s * 0.05)) * band(cy - s * 1.2, cy + s)
    cv.shape(stem, '#3a5a20', bevel=0.003, gloss=0.2, shadow=0.2, outline=0.4, ow=OW)
    cv.shape(leaves, '#5aa840', bevel=s * 0.06, gloss=0.4, shadow=0.3, outline=0.6, ow=OW)
    cv.shape(ell(cx, cy + s * 0.32, s * 0.12, s * 0.09), '#c8a040', bevel=s * 0.05, gloss=0.6, shadow=0, outline=0.5, ow=OW)


@reg
def hz_last_mine():
    cv = Canvas(90106)
    if ICON:
        _rockwall(cv, '#62605a', 7)
        addrgb(cv, rgrad(0.52, 0.30, 0.6, '#3a2008', '#000000') * 0.9)
        _hatch(cv, 0.53, 0.50, 0.30)
        _lamp(cv, 0.53, 0.31, 0.08)
        _wreath(cv, 0.53, 0.86, 0.11)
        return fin(cv, 'gold', 'gold')
    _rockwall(cv, '#4a4844', 5, 0.8)
    # the cavern: darker towards the sides and the near rock
    cv.mul(np.clip(np.abs(XN - 0.5) / 0.9, 0, 1) ** 1.5, 0.7)
    face = ell(0.5, 0.45, 0.55, 0.42, soft=30)
    cv.add('#ffb060', face * 0.10)
    _hatch(cv, 0.5, 0.42, 0.19)
    _lamp(cv, 0.5, 0.27, 0.028)
    _wreath(cv, 0.5, 0.67, 0.06)
    # old cutting machines, cleaned and still
    for (x, d) in ((0.04, 1), (0.96, -1)):
        base, s = 0.80, 0.42
        cv.mul(blur(ell(x, base, s * 0.6, 0.03), 0.02), 0.6)
        tr = rrect(x - s * 0.5, base - s * 0.15, x + s * 0.5, base, s * 0.07)
        cv.shape(tr, '#2a2826', bevel=0.008, gloss=0.3, shadow=0.3, outline=0.6, ow=OW)
        cv.shape(mdots([(x + s * k, base - s * 0.075, s * 0.05) for k in np.linspace(-0.4, 0.4, 6)]), '#4a4642', bevel=0.004, gloss=0.4, shadow=0, outline=0.4, ow=OW)
        body = rrect(x - s * 0.42, base - s * 0.42, x + s * 0.38, base - s * 0.14, 0.01)
        cv.shape(body, vgrad('#c8a850', '#7a6228', base - s * 0.42, base - s * 0.14), bevel=0.01, gloss=0.4, shadow=0.3, outline=0.6, ow=OW)
        cab = rrect(min(x - d * s * 0.36, x - d * s * 0.08), base - s * 0.62, max(x - d * s * 0.36, x - d * s * 0.08), base - s * 0.40, 0.006)
        cv.shape(cab, '#b89a48', bevel=0.008, gloss=0.4, shadow=0.2, outline=0.6, ow=OW)
        cv.over('#30404a', rrect(min(x - d * s * 0.32, x - d * s * 0.12) + 0.01, base - s * 0.58, max(x - d * s * 0.32, x - d * s * 0.12) - 0.01, base - s * 0.47, 0.004) * 0.85)
        p0, p1 = (x + d * s * 0.25, base - s * 0.32), (x + d * s * 0.78, base - s * 0.80)
        cv.shape(msegs([[p0, p1]], s * 0.13), '#a88a40', bevel=0.01, gloss=0.4, shadow=0.3, outline=0.6, ow=OW)
        hd = ell(p1[0], p1[1], s * 0.15)
        picks = mdots([(p1[0] + s * 0.16 * math.cos(math.radians(a)), p1[1] + s * 0.16 * math.sin(math.radians(a)), s * 0.025) for a in range(0, 360, 24)])
        cv.shape(union(hd, picks), '#5a5c60', bevel=0.012, gloss=0.6, shadow=0.3, outline=0.6, ow=OW)
    # amber lamps along the gallery walls
    for (x, y) in ((-0.15, 0.20), (0.18, 0.12), (0.82, 0.12), (1.15, 0.20)):
        _lamp(cv, x, y, 0.02)
    # the railing and the quiet visitors drifting along it
    ry = 0.82
    cv.shape(band(ry - 0.008, ry + 0.008), '#8a8478', bevel=0.005, gloss=0.6, shadow=0.4, outline=0.6, ow=OW)
    posts = union(*[rect(x - 0.006, ry, x + 0.006, 1.02) for x in np.arange(-0.2, 1.3, 0.2)])
    cv.shape(posts, '#6a645a', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.6, ow=OW)
    vis = [(-0.10, 0.98, 0.26, 'reach', -10), (0.22, 1.02, 0.30, 'float', 15, True), (0.74, 0.99, 0.27, 'reach', 5, True),
           (1.08, 1.0, 0.25, 'float', -20)]
    people(cv, vis, ['#4a5664', '#7a5e40', '#3a5a6a', '#6a4450'], shadow=0, hair='back')
    vm, _h = figs(vis)
    rimlight(cv, vm, 0.0, -0.006, '#ffb050', 0.6)
    return fin(cv, 'gold', 'gold')


# ============================================================== 7. The Venus Spin Works
def _venus_field(rng, cx, cy, r):
    dy = (YN - cy) / r
    dx = (XN - cx) / r
    n = noise(rng, 2.0 / r, 4)
    v = np.abs(dy) * 1.2 - np.abs(dx) * 0.5 + n * 0.8
    stripes = 0.5 + 0.5 * np.sin(v * 9.0)
    col = C('#f0dca0') * (1 - stripes[..., None] * 0.3) + C('#c8a050') * (stripes[..., None] * 0.3)
    return np.clip(col * (0.9 + 0.2 * noise(rng, 6.0 / r, 3))[..., None], 0, 1)


def _pellets(cv, p0, p1, n, r, col='#e8f4ff', glow='#8ac8ff'):
    ds = [(p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, r) for t in np.linspace(0, 1, n)]
    m = mdots(ds, soft=1.0)
    cv.glow(msegs([[p0, p1]], r * 1.5), glow, r * 3, 0.5)
    cv.glow(m, glow, r * 2, 0.8)
    cv.add(col, m)


@reg
def hz_venus_spin_works():
    cv = Canvas(90107)
    rng = np.random.default_rng(77)
    spacebg(cv, '#020818', '#0a1a44')
    if ICON:
        cx, cy, r = 0.50, 0.56, 0.29
        arcm = arc(cx, cy, r * 1.40, r * 0.42, 0, 360, 0.022)
        cv.over('#9ab8d8', arcm * band(-1, cy) * 0.7)
        orb(cv, cx, cy, r, _venus_field(rng, cx, cy, r), light=(-0.6, -0.5, 0.6), amb=0.06, gamma=0.8, atmo='#fff0b8', atmo_s=1.0)
        cv.add('#ffffff', np.clip(1 - np.abs(YN - cy) / 0.01, 0, 1) * ell(cx + r * 0.75, cy, r * 0.28, 0.02) * 0.8)
        front = arcm * band(cy, 2)
        cv.shape(front, '#e8f4ff', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.6, ow=OW)
        hx, hy = cx - r * 1.40 * math.cos(math.radians(60)), cy + r * 0.42 * math.sin(math.radians(60))
        head = mpolys([[(hx - 0.075, hy - 0.005), (hx + 0.01, hy - 0.05), (hx + 0.005, hy + 0.045)]])
        cv.shape(head, '#e8f4ff', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.6, ow=OW)
        _pellets(cv, (cx + r + 0.03, 0.10), (cx + r + 0.01, cy + 0.03), 9, 0.012)
        cv.glow(ell(cx + r - 0.01, cy + 0.01, 0.02), '#ffffff', 0.03, 0.9)
        return fin(cv, 'gold', 'gold')
    cx, cy, r = 0.40, 0.66, 0.44
    orb(cv, cx, cy, r, _venus_field(rng, cx, cy, r), light=(-0.55, -0.55, 0.6), amb=0.05, gamma=0.8, atmo='#fff0b8', atmo_s=0.8)
    disc = ell(cx, cy, r)
    # bright streaks the pellets leave near the equator
    for (x0, x1, y) in ((cx + r * 0.55, cx + r * 0.98, cy - 0.01), (cx - r * 0.98, cx - r * 0.62, cy + 0.02)):
        st = rect(x0, y - 0.003, x1, y + 0.003, soft=2) * disc
        cv.glow(st, '#ffffff', 0.008, 0.6)
        cv.add('#ffffff', st * 0.7)
    # two orbital mass-driver tracks and their pellet streams
    for (a, b) in (((0.60, 0.05), (0.98, -0.05)), ((-0.06, 0.12), (-0.26, 0.02))):
        rail = msegs([[a, b]], 0.008)
        cv.shape(rail, '#9aa4b0', bevel=0.003, gloss=0.6, shadow=0, outline=0.5, ow=OW)
        coils = [ (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in np.linspace(0.05, 0.95, 12)]
        cv.shape(mells([(x, y, 0.004, 0.012) for (x, y) in coils]), '#c89a50', bevel=0.002, gloss=0.6, shadow=0, outline=0.5, ow=OW)
        cv.glow(ell(a[0], a[1], 0.008), '#8ac8ff', 0.02, 0.9)
    _pellets(cv, (0.60, 0.05), (cx + r + 0.005, cy - 0.01), 30, 0.003)
    _pellets(cv, (-0.06, 0.12), (cx - r - 0.005, cy + 0.02), 30, 0.003)
    # control station with radiator wings in the foreground
    sx, sy = 1.02, 0.74
    for dy_ in (-0.13, 0.13):
        wing = mpolys([[(sx - 0.20, sy + dy_ * 0.3), (sx + 0.22, sy + dy_ * 0.3 - 0.03), (sx + 0.24, sy + dy_ - 0.03), (sx - 0.18, sy + dy_)]])
        cv.shape(wing, hgrad('#8a9098', '#4a4e56', sx - 0.2, sx + 0.24), bevel=0.003, gloss=0.3, shadow=0, outline=0.6, ow=OW)
        cv.mul(wing * np.clip(1 - np.abs(((XN * 40) % 1) - 0.5) / 0.08, 0, 1), 0.4)
    cv.shape(rrect(sx - 0.10, sy - 0.035, sx + 0.10, sy + 0.035, 0.03), vgrad('#e8ecf0', '#7a8088', sy - 0.035, sy + 0.035), bevel=0.012, gloss=0.6, shadow=0, outline=0.6, ow=OW)
    cv.over('#ffd890', rect(sx - 0.07, sy - 0.006, sx + 0.07, sy + 0.004) * 0.9)
    bowl(cv, sx - 0.13, sy - 0.08, 0.04, k=0.55, ang=-30, col='#eceef0', back='#7a8088', axis=(0.5, 0.4), lw=0.003)
    return fin(cv, 'gold', 'gold')


# ============================================================== 8. The Solar Postal Union
def _envelope(cv, cx, cy, w, h, ang):
    P = rotf(cx, cy, ang)
    body = mpolys([[P(-w / 2, -h / 2), P(w / 2, -h / 2), P(w / 2, h / 2), P(-w / 2, h / 2)]])
    cv.shape(body, '#f6ecd4', bevel=mw(0.012, 0.006), gloss=0.2, shadow=0.45, outline=0.7, ow=OW)
    u, v = local(cx, cy, ang)
    edge = np.maximum(np.abs(u) / (w / 2), np.abs(v) / (h / 2))
    bw = mw(0.085, 0.07) / (h / 2) * 0.5
    border = body * smooth(edge, 1 - bw - 0.01, 1 - bw + 0.01) * smooth(-edge, -0.985, -0.97)
    ph = ((u + v) / mw(0.07, 0.04)) % 1.0
    cv.over('#d8302a', border * (ph < 0.25))
    cv.over('#2a4ab8', border * ((ph >= 0.5) & (ph < 0.75)))
    flap = msegs([[P(-w / 2 + 0.01, -h / 2 + 0.01), P(0, h * 0.12), P(w / 2 - 0.01, -h / 2 + 0.01)]], mw(0.008, 0.003))
    cv.over('#a89870', flap * body * 0.8)
    sx, sy = P(0, h * 0.12)
    cv.shape(union(ell(sx, sy, w * 0.085), *[ell(sx + w * 0.085 * math.cos(a), sy + w * 0.085 * math.sin(a), w * 0.03) for a in np.linspace(0, 6.28, 7)[:-1]]),
             '#c0281e', bevel=w * 0.03, gloss=0.6, shadow=0.3, outline=0.6, ow=OW)
    tx, ty = P(w / 2 - w * 0.16, -h / 2 + h * 0.24)
    st = rot(rect(tx - w * 0.09, ty - w * 0.10, tx + w * 0.09, ty + w * 0.10), ang, tx, ty)
    cv.shape(st, '#fffdf6', bevel=0.003, gloss=0.2, shadow=0.25, outline=0.5, ow=OW)
    inner = rot(rect(tx - w * 0.07, ty - w * 0.08, tx + w * 0.07, ty + w * 0.08), ang, tx, ty)
    cv.over('#2a5ab8', inner)
    cv.glow(ell(tx, ty, w * 0.035) * 1.0, '#ffd040', w * 0.04, 0.9)
    cv.over('#ffd040', ell(tx, ty, w * 0.035) * inner)
    return body


@reg
def hz_solar_postal_union():
    cv = Canvas(90108)
    if ICON:
        spacebg(cv, '#03081e', '#0c2456')
        orbit = arc(0.50, 0.66, 0.50, 0.30, 192, 352, 0.010)
        cv.add('#f0e4c8', orbit * 0.7)
        mini_wheel(cv, 0.14, 0.72, 0.065, tilt=-10, col='#e4e8ee')
        mini_cyl(cv, 0.89, 0.48, 0.10, 0.04, 40, col='#e0e4ea')
        sp = msegs([[(0.08, 0.40 + k * 0.05), (0.26, 0.42 + k * 0.05)] for k in range(3)], 0.010)
        cv.add('#f0e4c8', sp * 0.5)
        _envelope(cv, 0.53, 0.47, 0.46, 0.30, 14)
        return fin(cv, 'gold', 'gold')
    vx, vy, f, L = 0.5, 0.45, 0.50, 2.4
    g = cyl_cast(cam=(0.0, 0.0), f=f, vx=vx, vy=vy, L=L)
    phi, z = g['phi'], g['z']
    seam = np.maximum(np.clip(1 - np.abs((((phi + 180) / 15.0) % 1) - 0.5) / 0.04, 0, 1) * 0 +
                      np.clip((np.abs((((phi + 180) / 15.0) % 1) - 0.5) - 0.46) * 25, 0, 1),
                      np.clip((np.abs(((z * 3.0) % 1) - 0.5) - 0.45) * 20, 0, 1))
    col = full3('#e6dcc4') * (1 - 0.35 * seam[..., None])
    red = (((z > 0.62) & (z < 0.72)) | ((z > 1.45) & (z < 1.52))).astype(np.float32)
    col = col * (1 - red[..., None]) + C('#c0302a') * red[..., None]
    shade = 0.45 + 0.55 * np.clip(1.0 / (g['dist'] * 0.9 + 0.2), 0, 1)
    col = col * shade[..., None]
    lights = np.clip(1 - np.abs(np.abs(phi) - 90) / 3, 0, 1)
    col = col + C('#fff4d8') * lights[..., None] * 0.5
    cv.fill(np.clip(col, 0, 1))
    # the far end: docking tubes in a ring round a great window
    cr = f / L
    cap = ell(vx, vy, cr * 1.0)
    cv.over(rgrad(vx, vy, cr, '#1a2a4a', '#2c3c5c'), cap)
    tubes = []
    for k in range(8):
        a = math.radians(k * 45 + 22.5)
        tubes.append((vx + cr * 0.70 * math.cos(a), vy + cr * 0.70 * math.sin(a)))
    for (x, y) in tubes:
        cv.shape(ell(x, y, cr * 0.16), '#c8ccd4', bevel=0.006, gloss=0.5, shadow=0, outline=0.6, ow=OW)
        cv.over('#05070c', ell(x, y, cr * 0.115))
        cv.glow(ring(x, y, cr * 0.13, cr * 0.13, 0.003), '#ffd890', 0.008, 0.7)
    # pictograms of bodies beside each tube (no letters)
    sym = [('#e0c890', 'ring'), ('#d0603a', 'disc'), ('#3a8ae0', 'disc'), ('#e8e4d8', 'cres'), ('#c8ccd4', 'wheel'),
           ('#ffd040', 'sun'), ('#d8a870', 'band'), ('#9fe6ea', 'ring')]
    for (x, y), (c, kind) in zip(tubes, sym):
        dx, dy = (x - vx), (y - vy)
        n_ = math.hypot(dx, dy)
        sx_, sy_ = x + dx / n_ * cr * 0.27, y + dy / n_ * cr * 0.27
        rr = cr * 0.07
        if kind == 'ring':
            cv.over(c, ell(sx_, sy_, rr))
            cv.over(c, ring(sx_, sy_, rr * 1.8, rr * 0.5, 0.002))
        elif kind == 'cres':
            cv.over(c, sub(ell(sx_, sy_, rr), ell(sx_ + rr * 0.5, sy_ - rr * 0.3, rr)))
        elif kind == 'wheel':
            cv.over(c, ring(sx_, sy_, rr, rr, 0.003))
            cv.over(c, msegs([[(sx_ - rr, sy_), (sx_ + rr, sy_)], [(sx_, sy_ - rr), (sx_, sy_ + rr)]], 0.002))
        elif kind == 'sun':
            cv.glow(ell(sx_, sy_, rr), c, 0.01, 0.9)
            cv.over(c, ell(sx_, sy_, rr))
        elif kind == 'band':
            cv.over(c, ell(sx_, sy_, rr))
            cv.over('#8a5a30', ell(sx_, sy_, rr) * band(sy_ - rr * 0.2, sy_ + rr * 0.2))
        else:
            cv.over(c, ell(sx_, sy_, rr))
    # the window and a mail ship leaving for the outer planets
    wm = ell(vx, vy, cr * 0.40)
    cv.shape(ring(vx, vy, cr * 0.42, cr * 0.42, 0.008), '#c8ccd4', bevel=0.004, gloss=0.6, shadow=0, outline=0.6, ow=OW)
    cv.over('#02040c', wm)
    rg = np.random.default_rng(4)
    cv.add('#ffffff', mdots([(vx + (rg.random() - 0.5) * cr * 0.7, vy + (rg.random() - 0.5) * cr * 0.7, 0.0015) for _ in range(30)]) * wm)
    sat_m = ell(vx + cr * 0.18, vy - cr * 0.15, cr * 0.06)
    cv.over('#e3cb8f', sat_m)
    cv.over('#d9c9a0', ring(vx + cr * 0.18, vy - cr * 0.15, cr * 0.12, cr * 0.03, 0.002) * wm)
    shp = rot(rrect(vx - cr * 0.12, vy + cr * 0.05, vx + cr * 0.02, vy + cr * 0.10, 0.004), 20, vx - cr * 0.05, vy + cr * 0.075)
    cv.shape(shp, '#f0e4c8', bevel=0.003, gloss=0.5, shadow=0, outline=0.5, ow=OW)
    cv.over('#c0302a', shp * band(vy + cr * 0.06, vy + cr * 0.075))
    cv.glow(ell(vx - cr * 0.15, vy + cr * 0.12, 0.006), '#7fb8ff', 0.012, 1.0)
    # guide rails and the stream of capsules
    rails = [-150, -110, -70, -30, 30, 70, 110, 150]
    rmask = Z()
    for a in rails:
        rmask = np.maximum(rmask, np.clip(1 - np.abs(((phi - a + 180) % 360) - 180) / 0.8, 0, 1) * (z < L * 0.999))
    cv.shape(rmask, '#9aa2ac', bevel=0.002, gloss=0.6, shadow=0.3, outline=0.4, ow=OW)
    caps = {0: [], 1: []}
    for i, a in enumerate(rails):
        ar = math.radians(a)
        du, dv = 0.86 * math.cos(ar), 0.86 * math.sin(ar)
        for j, zz in enumerate(np.arange(0.55 + 0.11 * (i % 3), L * 0.95, 0.30)):
            p0 = (vx + du * f / zz, vy - dv * f / zz)
            p1 = (vx + du * f / (zz + 0.12), vy - dv * f / (zz + 0.12))
            caps[(i + j) % 2].append(([p0, p1], 0.10 * f / zz))
    for k, colr in ((0, '#c8302a'), (1, '#f4e8cc')):
        im, d = _P._new()
        for pts, w in caps[k]:
            P2 = _P._p(pts)
            d.line(P2, fill=255, width=max(1, int(w * U)))
            r_ = w * U / 2
            for (x, y) in P2:
                d.ellipse([x - r_, y - r_, x + r_, y + r_], fill=255)
        cm = _P._arr(im, 0.8)
        cv.shape(cm, colr, bevel=0.006, gloss=0.6, shadow=0.3, outline=0.6, ow=OW)
    workers = [(0.12, 0.74, 0.22, 'float', 25), (0.86, 0.36, 0.18, 'reach', -35, True), (0.78, 0.86, 0.24, 'float', -15, True),
               (0.22, 0.24, 0.15, 'reach', 30), (1.12, 0.62, 0.20, 'float', 10, True), (-0.12, 0.40, 0.18, 'float', -10)]
    people(cv, workers, ['#c8302a', '#b82a24', '#d43a30'], shadow=0)
    lm = Z()
    for (x, b, s) in [(w[0], w[1], w[2]) for w in workers]:
        lm = union(lm, rect(x - s * 0.11, b - s * 0.42, x + s * 0.11, b - s * 0.05))
    return fin(cv, 'gold', 'gold')


# ============================================================== 9. The Hypertelescope
def _mirror_bowl(K_, cx, cy, Rb, ky, hb, m, seed=0, jitter=0.0):
    rg = np.random.default_rng(seed)
    out = []
    for k in range(K_ + 1):
        rho = k / float(K_)
        n = max(1, 6 * k)
        for i in range(n):
            ph = 2 * math.pi * i / n + (0.3 * k)
            Xw, Zw = rho * math.cos(ph), rho * math.sin(ph)
            Xw += (rg.random() - 0.5) * jitter
            Zw += (rg.random() - 0.5) * jitter
            x = cx + Xw * Rb
            y = cy + Zw * ky - hb * (Xw * Xw + Zw * Zw)
            s = m * (1 + 0.35 * Zw)
            out.append((x, y, s, Zw))
    out.sort(key=lambda p: p[3])
    return out


@reg
def hz_hypertelescope():
    cv = Canvas(90109)
    spacebg(cv, '#000002', '#04060e', n=mw(30, 160))
    if ICON:
        fx, fy = 0.57, 0.20
        mirrors = _mirror_bowl(3, 0.52, 0.70, 0.38, 0.14, 0.12, 0.034)
    else:
        milkyway(cv, 0.5, 0.30, ang=-15, width=0.20, strength=0.16)
        fx, fy = 0.50, 0.10
        mirrors = _mirror_bowl(22, 0.5, 0.80, 0.98, 0.17, 0.20, 0.010, seed=5, jitter=0.012)
    rg = np.random.default_rng(9)
    pick = mirrors if ICON else [mirrors[i] for i in rg.choice(len(mirrors), 70, replace=False)]
    bm = msegs([[(x, y), (fx, fy)] for (x, y, s, z) in pick], mw(0.004, 0.0012))
    cv.add('#ffcf6a', bm * mw(0.35, 0.18))
    back = mells([(x, y + s * 0.18, s, s * 0.55) for (x, y, s, z) in mirrors])
    face = mells([(x, y, s, s * 0.55) for (x, y, s, z) in mirrors])
    cv.over('#30343c', back)
    cv.over(vgrad('#f4f6fa', '#8a909a', 0.4, 1.0), face)
    gl = mdots([(x - s * 0.3, y - s * 0.12, s * 0.22) for (x, y, s, z) in mirrors])
    cv.glow(gl, '#ffe8a0', mw(0.006, 0.003), 0.8)
    cv.add('#ffffff', gl)
    # the focus and its gathering craft
    cv.glow(ell(fx, fy, mw(0.03, 0.012)), '#ffcf6a', mw(0.08, 0.05), 1.0)
    if ICON:
        cv.add('#ffffff', ell(fx, fy, 0.022, soft=2))
        cv.add('#fff4c0', union(line([(fx - 0.07, fy), (fx + 0.07, fy)], 0.006, soft=2), line([(fx, fy - 0.07), (fx, fy + 0.07)], 0.006, soft=2)) * 0.8)
        return fin(cv, 'gold', 'gold')
    craft = rrect(fx - 0.025, fy - 0.012, fx + 0.025, fy + 0.012, 0.006)
    cv.shape(craft, '#d8b050', bevel=0.006, gloss=0.6, shadow=0, outline=0.6, ow=OW)
    cv.shape(ring(fx, fy + 0.012, 0.04, 0.012, 0.004), '#c8ccd4', bevel=0.002, gloss=0.6, shadow=0, outline=0.5, ow=OW)
    cv.add('#ffffff', ell(fx, fy + 0.016, 0.008) * 0.9)
    # what it sees: a small blue-and-white world with a dark continent
    px0, py0, px1, py1 = 0.86, 0.06, 1.18, 0.36
    cv.add('#ffcf6a', msegs([[(fx + 0.03, fy), (px0, (py0 + py1) / 2)]], 0.0015) * 0.4)
    pan = rrect(px0, py0, px1, py1, 0.012)
    cv.shape(pan, '#05080e', bevel=0.004, gloss=0.2, shadow=0.3, outline=0.6, ow=OW)
    cv.shape(sub(pan, rrect(px0 + 0.006, py0 + 0.006, px1 - 0.006, py1 - 0.006, 0.01)), '#d8b050', bevel=0.003, gloss=0.6, shadow=0, outline=0, ow=OW)
    pcx, pcy, pr = (px0 + px1) / 2, (py0 + py1) / 2, 0.10
    fld = earth_field(np.random.default_rng(12), pcx, pcy, pr, cloud=0.6, landc=('#2a2a24', '#3a3428'), ocean='#2a64c0')
    orb(cv, pcx, pcy, pr, fld, light=(-0.7, -0.4, 0.5), amb=0.02, gamma=0.8, atmo='#9fd0ff', atmo_s=0.6)
    cv.add('#9fb8ff', pan * np.clip(np.sin(YN * 600) * 0.5 + 0.5, 0, 1) * 0.04)
    return fin(cv, 'gold', 'gold')


# ============================================================== 10. The Tribunal of the Commons
def _arch_pts(cx, base, ys, w0, k, extra=0.0, n=30):
    R = k * w0 + extra
    cl = cx - w0 / 2 + k * w0                  # centre of the LEFT arc (on the right of the axis)
    xl = cl - R                                 # springing point of the left arc
    th = math.acos(np.clip((cx - cl) / R, -1, 1))
    pts = [(xl, base), (xl, ys)]
    for t in np.linspace(math.pi, th, n):
        pts.append((cl + R * math.cos(t), ys - R * math.sin(t)))
    cr = cx + w0 / 2 - k * w0
    for t in np.linspace(math.pi - th, 0, n):
        pts.append((cr + R * math.cos(t), ys - R * math.sin(t)))
    pts += [(2 * cx - xl, ys), (2 * cx - xl, base)]
    return pts


def _portal(cv, cx, base, ys, w0, k, bands, d, stone=('#d8c4a0', '#a88a64')):
    rg = noise(cv.rng, mw(18, 30), 3)
    wall = band(-1, 2)
    opening = mpolys([_arch_pts(cx, base + 0.2, ys, w0, k)])
    tex = np.clip(vgrad(stone[0], stone[1], 0.0, 1.0) * (0.85 + 0.3 * rg[..., None]), 0, 1)
    courses = np.clip((np.abs(((YN * mw(14, 22)) % 1) - 0.5) - 0.46) * 20, 0, 1)
    tex = tex * (1 - 0.25 * courses[..., None])
    outer = mpolys([_arch_pts(cx, base + 0.2, ys, w0, k, bands * d)])
    cv.shape(sub(wall, outer), tex, bevel=0, gloss=0, shadow=0, outline=0, ow=OW)
    for i in range(bands, 0, -1):
        m = sub(mpolys([_arch_pts(cx, base + 0.2, ys, w0, k, i * d)]), mpolys([_arch_pts(cx, base + 0.2, ys, w0, k, (i - 1) * d)]))
        c = mix(stone[0], stone[1], 0.15 + 0.2 * (i % 2))
        cv.shape(m, c, bevel=d * 0.45, depth=1.3, gloss=0.3, shadow=0.35, outline=0.55, ow=OW)
    return opening


@reg
def hz_tribunal_of_the_commons():
    cv = Canvas(90110)
    # what is seen through the arch: the habitat sky with mirrors and neighbouring hulls
    if ICON:
        cx, base, ys, w0, k, nb, d = 0.54, 0.86, 0.64, 0.34, 0.85, 3, 0.045
    else:
        cx, base, ys, w0, k, nb, d = 0.50, 0.84, 0.58, 0.62, 0.80, 4, 0.055
    cv.fill(vgrad('#081838', '#3a6a9a', 0.0, base))
    starfield(cv, mw(10, 40), 0.6, big=0)
    if ICON:
        cyl_hab(cv, 0.60, 0.50, 0.20, 0.06, 18, col='#e0e4ea', petals=False, nwin=1, sh=0)
        cv.shape(rot(rect(0.40, 0.36, 0.52, 0.38), -25, 0.46, 0.37), '#fffbe8', bevel=0.004, gloss=0.9, shadow=0, outline=0.4, ow=OW)
        cv.glow(ell(0.46, 0.37, 0.03), '#fff4c0', 0.04, 0.8)
    else:
        for (x, y, L, D, a) in ((0.36, 0.48, 0.16, 0.045, 12), (0.68, 0.36, 0.11, 0.03, -20), (0.58, 0.60, 0.08, 0.022, 25)):
            cyl_hab(cv, x, y, L, D, a, col='#e0e4ea', petals=False, nwin=2, sh=0)
        for (x, y, a) in ((0.44, 0.24, -25), (0.60, 0.20, 20), (0.30, 0.34, 35)):
            mm = rot(rect(x - 0.03, y - 0.005, x + 0.03, y + 0.005), a, x, y)
            cv.shape(mm, '#fffbe8', bevel=0.003, gloss=0.9, shadow=0, outline=0.4, ow=OW)
            cv.glow(ell(x, y, 0.012), '#fff4c0', 0.03, 0.8)
    _portal(cv, cx, base, ys, w0, k, nb, d)
    # the gilded sun above the apex
    R = k * w0 + nb * d
    cl = cx - w0 / 2 + k * w0
    apex = ys - math.sqrt(max(0.0, R * R - (cx - cl) ** 2))
    sx, sy, sr = cx, max(mw(0.13, 0.07), apex - mw(0.08, 0.06)), mw(0.045, 0.035)
    cv.glow(ell(sx, sy, sr), '#ffd040', sr * 1.5, 0.8)
    rays_ = msegs([[(sx + sr * 1.2 * math.cos(a), sy + sr * 1.2 * math.sin(a)), (sx + sr * 1.7 * math.cos(a), sy + sr * 1.7 * math.sin(a))] for a in np.linspace(0, 6.283, 13)[:-1]], mw(0.012, 0.005))
    cv.shape(union(ell(sx, sy, sr), rays_), agrad('#fff0a0', '#b07a18', 50), bevel=sr * 0.4, gloss=0.7, shadow=0.3, outline=0.6, ow=OW)
    # floor
    fl = band(base, 1.05)
    cv.shape(fl, vgrad('#c8a878', '#7a5a38', base, 1.0), bevel=0, gloss=0, shadow=0, outline=0.4, ow=OW)
    lines_ = [[(cx + (x - cx) * 0.25, base), (x, 1.05)] for x in np.linspace(-0.6, 1.6, 15)]
    cv.mul(msegs(lines_, mw(0.004, 0.002)) * fl, 0.25)
    # eight chairs in a half circle
    ecx, ecy, erx, ery = cx, base + mw(-0.02, 0.0), mw(0.30, 0.42), mw(0.07, 0.07)
    chairs = []
    for a in np.linspace(195, 345, 8):
        chairs.append((ecx + erx * math.cos(math.radians(a)), ecy + ery * math.sin(math.radians(a))))
    cs = mw(0.065, 0.075)
    for (x, y) in sorted(chairs, key=lambda p: p[1]):
        chm = union(rect(x - cs * 0.45, y - cs * 1.25, x + cs * 0.45, y - cs * 0.15), rect(x - cs * 0.55, y - cs * 0.30, x + cs * 0.55, y - cs * 0.12),
                    rect(x - cs * 0.48, y - cs * 0.2, x - cs * 0.36, y + cs * 0.15), rect(x + cs * 0.36, y - cs * 0.2, x + cs * 0.48, y + cs * 0.15))
        cv.shape(chm, '#8a5428', bevel=mw(0.008, 0.004), gloss=0.4, shadow=0.35, outline=0.6, ow=OW)
    if not ICON:
        judges = [(x, y + 0.002, 0.15, 'chair') for (x, y) in chairs]
        people(cv, judges, ['#1a1a1e', '#222226'], shadow=0.2, gloss=0.3)
        dels = [(0.40, 0.985, 0.30, 'talk'), (0.62, 0.99, 0.30, 'talk', 0, True)]
        people(cv, dels, ['#2a6aa8', '#a85a2a'], skins=('#c89a74', '#8a5a3a'))
        crowd = [(x, 0.92 + 0.02 * ((i * 7) % 3), 0.20) for i, x in enumerate((-0.20, -0.13, -0.05, 1.04, 1.11, 1.19))]
        people(cv, crowd, ['#6a4a3a', '#3a5a4a', '#7a6a4a'], shadow=0.2)
    return fin(cv, 'gold', 'gold')


# ============================================================== 11. The Psyche Works
def _metal_rock(cv, cx, cy, r, seed, sx=1.3, light=(-0.7, -0.5)):
    m = rock3(cv, cx, cy, r, seed, col='#8a8c92', light=light, k=0.16, sx=sx, craters=5, amb=0.10)
    n = noise(np.random.default_rng(seed), 30 / max(r, 0.1) * 0.1 + 8, 3)
    cv.add('#e8f0ff', m * smooth(n, 0.62, 0.75) * 0.25)
    cv.add('#ffffff', m * ell(cx + light[0] * r * 0.45 * sx, cy + light[1] * r * 0.45, r * 0.45 * sx, r * 0.3, soft=12) * 0.25)
    return m


def _seam(cv, pts, w, m):
    sm = msegs([pts], w) * m
    cv.glow(sm, '#ff6a10', w * 2.5, 0.9)
    cv.add('#ff9a30', blur(sm, w * 0.3))
    cv.add('#fff4c0', msegs([pts], w * 0.35) * m)


@reg
def hz_psyche_works():
    cv = Canvas(90111)
    spacebg(cv, '#010101', '#060608')
    if ICON:
        m = _metal_rock(cv, 0.45, 0.60, 0.25, 16, sx=1.35)
        tgt = (0.47, 0.60)
        _seam(cv, cbez((0.22, 0.48), (0.38, 0.52), (0.50, 0.66), (0.64, 0.80), 30), 0.022, m)
        mx, my = 0.80, 0.22
        beam = poly([(mx - 0.10, my + 0.084), (mx + 0.10, my - 0.084), (tgt[0] + 0.01, tgt[1] - 0.01), (tgt[0] - 0.01, tgt[1] + 0.01)], soft=6)
        cv.add('#fffbe8', beam * 0.22)
        cv.add('#ffffff', line([(mx, my), tgt], 0.008, soft=4) * 0.5)
        cv.glow(ell(tgt[0], tgt[1], 0.03), '#ffffff', 0.04, 1.0)
        dm = rot(ell(mx, my, 0.13, 0.06), 40, mx, my)
        cv.shape(shift(dm, 0.015, -0.012), '#5a6068', bevel=0.01, gloss=0.3, shadow=0, outline=0.6, ow=OW)
        cv.shape(dm, rgrad(mx + 0.04, my + 0.03, 0.16, '#ffffff', '#8a909a'), bevel=0.012, depth=-1, gloss=0.6, shadow=0, outline=0.6, ow=OW)
        return fin(cv, 'gold', 'gold')
    addrgb(cv, rgrad(-0.4, 0.3, 0.9, '#3a3020', '#000000') * 0.8)
    for (x, y, r, s) in ((-0.15, 0.80, 0.05, 3), (1.10, 0.85, 0.04, 4), (0.95, 0.12, 0.025, 5), (-0.05, 0.12, 0.03, 6), (1.20, 0.60, 0.02, 7)):
        rock3(cv, x, y, r, s, col='#6a6660', light=(-0.8, -0.4))
    m = _metal_rock(cv, 0.40, 0.58, 0.34, 16, sx=1.35)
    seams = [cbez((0.02, 0.44), (0.20, 0.50), (0.32, 0.66), (0.40, 0.90), 40),
             cbez((0.30, 0.28), (0.42, 0.40), (0.55, 0.52), (0.72, 0.62), 40),
             cbez((0.55, 0.26), (0.62, 0.38), (0.66, 0.48), (0.84, 0.50), 40)]
    tg = [(0.26, 0.62), (0.50, 0.47), (0.66, 0.45)]
    mirrors = [(0.05, 0.08, 0.10, -20), (0.42, 0.05, 0.11, 0), (0.86, 0.10, 0.09, 25)]
    for (mx, my, mr, a), (tx, ty) in zip(mirrors, tg):
        beam = poly([(mx - mr * 0.8, my + 0.02), (mx + mr * 0.8, my + 0.02), (tx + 0.008, ty), (tx - 0.008, ty)], soft=3)
        cv.add('#fffbe8', beam * 0.25)
    for s in seams:
        _seam(cv, s, 0.012, m)
    for (tx, ty) in tg:
        cv.glow(ell(tx, ty, 0.02), '#ffffff', 0.03, 1.0)
    for (mx, my, mr, a) in mirrors:
        back_ = rot(ell(mx, my - 0.012, mr, mr * 0.20), a, mx, my)
        face_ = rot(ell(mx, my, mr, mr * 0.20), a, mx, my)
        cv.shape(back_, '#4a4e56', bevel=0.004, gloss=0.3, shadow=0, outline=0.6, ow=OW)
        cv.shape(face_, hgrad('#ffffff', '#b8c0cc', mx - mr, mx + mr), bevel=0.006, gloss=0.9, shadow=0, outline=0.6, ow=OW)
        cv.glow(face_ * 0.6, '#fff8e0', 0.02, 0.6)
        cv.over('#6a707a', rot(msegs([[(mx + k_ * mr * 0.5, my - mr * 0.2), (mx + k_ * mr * 0.5, my + mr * 0.2)] for k_ in (-1, 0, 1)], 0.002), a, mx, my) * face_ * 0.5)
    # the mass driver flinging ingots towards a habitat
    a0, a1 = (0.86, 0.66), (1.30, 0.50)
    cv.shape(msegs([[a0, a1]], 0.010), '#8a8e96', bevel=0.003, gloss=0.6, shadow=0, outline=0.6, ow=OW)
    coils = [(a0[0] + (a1[0] - a0[0]) * t, a0[1] + (a1[1] - a0[1]) * t) for t in np.linspace(0.05, 0.95, 10)]
    cv.shape(mells([(x, y, 0.005, 0.016) for (x, y) in coils]), '#c89a50', bevel=0.002, gloss=0.6, shadow=0, outline=0.5, ow=OW)
    ing = [(1.0 + 0.06 * k, 0.53 - 0.045 * k) for k in range(5)]
    im = msegs([[(x - 0.012, y + 0.004), (x + 0.012, y - 0.004)] for (x, y) in ing], 0.007)
    cv.glow(im, '#ff8a30', 0.012, 0.8)
    cv.add('#ffd090', im)
    cyl_hab(cv, 1.17, 0.16, 0.10, 0.03, 25, col='#d0d4dc', petals=False, nwin=1, sh=0)
    return fin(cv, 'gold', 'gold')


# ============================================================== 12. The Folded City
def miura_faces(ni, nj, L, Hh, S, V, M, light=(-0.5, 0.6, 0.6), lit='#fbf8ee', dark='#cdb27a', amb=0.35):
    """Miura-ori sheet: rows are zigzags in x-z, alternate rows shifted by S. M(x, y, z) -> screen point.
    Returns faces [(pts, colour, centre, depth)] (depth = mean z of the face for sorting by the caller)."""
    def vtx(i, j):
        return (i * L + S * (j % 2), j * V, Hh * (i % 2))
    lx, ly, lz = light
    ln = math.sqrt(lx * lx + ly * ly + lz * lz)
    faces = []
    for j in range(nj):
        for i in range(ni):
            p = [vtx(i, j), vtx(i + 1, j), vtx(i + 1, j + 1), vtx(i, j + 1)]
            e1 = np.subtract(p[1], p[0])
            e2 = np.subtract(p[3], p[0])
            n = np.cross(e1, e2)
            n = n / (np.linalg.norm(n) + 1e-9)
            if n[2] < 0:
                n = -n
            lam = max(0.0, (n[0] * lx + n[1] * ly + n[2] * lz) / ln)
            col = mix(dark, lit, min(1.0, amb + (1 - amb) * lam))
            faces.append(([M(*q) for q in p], col, M(*np.mean(p, axis=0)), (i, j)))
    return faces


@reg
def hz_folded_city():
    cv = Canvas(90112)
    if ICON:
        cv.fill(vgrad('#5aa0d8', '#d8eef8', 0.0, 0.9))
        # a hint of the habitat: the far land curving up overhead
        cv.over('#7aa858', np.clip(1 - np.abs(YN - (0.10 + 0.25 * ((XN - 0.5) / 0.6) ** 2)) / 0.035, 0, 1) * 0.6)
        M = lambda x, y, z: (0.12 + x + z * 0.55, 0.86 - y - z * 0.25)
        faces = miura_faces(8, 5, 0.085, 0.07, 0.03, 0.105, M, light=(-0.6, 0.5, 0.7))
        facets(cv, [(f[0], f[1]) for f in faces], edge=0.4, ew=2)
        rg = np.random.default_rng(3)
        ds = [(c[0] + (rg.random() - 0.5) * 0.02, c[1] + (rg.random() - 0.5) * 0.02, 0.011) for (_, _, c, _) in faces if rg.random() < 0.45]
        wm = mdots(ds)
        cv.glow(wm, '#ffc040', 0.015, 0.7)
        cv.over('#ffe08a', wm)
        return fin(cv, 'gold', 'gold')
    vx, vy, f = 0.5, 0.42, 0.9
    g = cyl_cast(cam=(0.0, -0.62), f=0.45, vx=vx, vy=vy, L=6.0)
    cyl_interior(cv, g, land=('#3e7a34', '#8ab84a', '#e0d4a0'), win='#e8f4fc', haze_c='#eef0e8', hk=2.4, hmax=0.75)
    P = lambda X_, Y_, Z_: (vx + X_ * f / Z_, vy - Y_ * f / Z_)
    # the plaza
    plaza = mpolys([[P(-6, -1, 1.0), P(6, -1, 1.0), P(6, -1, 9), P(-6, -1, 9)]])
    cv.over(vgrad('#d8d0bc', '#b8ac94', vy, 1.0), plaza)
    tl = msegs([[P(x, -1, 1.0), P(x, -1, 9)] for x in np.arange(-5, 6, 0.5)] + [[P(-6, -1, z), P(6, -1, z)] for z in (1.5, 2, 2.6, 3.4, 4.5, 6, 8)], 0.0015)
    cv.mul(tl * plaza, 0.25)
    # left: a quiet street of closed folds (pleats almost shut, few lights)
    for (x0, z0) in ((-1.8, 1.6), (-1.5, 5.5)):
        M = lambda x, y, z, x0=x0, z0=z0: P(x0 - z, -1 + y, z0 + x)
        faces = miura_faces(16, 6, 0.22, 0.30, 0.07, 0.42, M, light=(-0.3, 0.4, 0.5), lit='#c8c2b4', dark='#6a6458', amb=0.25)
        faces.sort(key=lambda fc: -fc[3][0])
        facets(cv, [(fc[0], fc[1]) for fc in faces], edge=0.35, ew=2)
        rg = np.random.default_rng(int(z0 * 10))
        ds = [(c[0], c[1], 0.005 * 3 / (z0 + 1.6 * i_[0] * 0.15 + 1)) for (_, _, c, i_) in faces if rg.random() < 0.08]
        wm = mdots(ds)
        cv.glow(wm, '#ffb040', 0.01, 0.8)
        cv.over('#ffd890', wm)
    # right: the sunlit square, its great folded fans opened wide
    for (x0, z0, ni, Lx, Hh) in ((0.6, 6.0, 10, 0.42, 0.10), (2.4, 3.4, 8, 0.40, 0.12)):
        M = lambda x, y, z, x0=x0, z0=z0: P(x0 + x, -1 + y, z0 - z)
        faces = miura_faces(ni, 4, Lx, Hh * 2, 0.16, 0.62, M, light=(-0.4, 0.6, 0.8), lit='#fffcf2', dark='#d8bc80', amb=0.4)
        faces.sort(key=lambda fc: fc[3][1])
        facets(cv, [(fc[0], fc[1]) for fc in faces], edge=0.25, ew=2)
        cr = msegs([fc[0][:2] for fc in faces], 0.0016)
        cv.glow(cr, '#ffd060', 0.006, 0.6)
        cv.add('#fff0b0', cr * 0.6)
    # stalls and the crowd in the square
    for (x, z, c) in ((0.9, 3.0, '#d83a2a'), (1.9, 2.6, '#2a8ad8'), (0.5, 4.2, '#30a050'), (2.8, 2.2, '#e0a020')):
        a, b, c2, d = P(x - 0.35, -0.35, z), P(x + 0.35, -0.35, z), P(x + 0.35, -1, z), P(x - 0.35, -1, z)
        cv.shape(mpolys([[a, b, c2, d]]), '#8a6a48', bevel=0.003, gloss=0.2, shadow=0.3, outline=0.5, ow=OW)
        aw = mpolys([[P(x - 0.42, -0.30, z - 0.1), P(x + 0.42, -0.30, z - 0.1), P(x + 0.35, -0.12, z + 0.2), P(x - 0.35, -0.12, z + 0.2)]])
        cv.shape(aw, c, bevel=0.003, gloss=0.4, shadow=0.3, outline=0.5, ow=OW)
        cv.over('#ffffff', aw * np.clip(np.sin(XN * 300) * 3, 0, 1) * 0.6)
    rg = np.random.default_rng(21)
    crowd = []
    for _ in range(60):
        x, z = 0.3 + rg.random() * 3.0, 2.6 + rg.random() * 3.6
        sx_, sy_ = P(x, -1, z)
        crowd.append((sx_, sy_, 0.55 * f / z, ['stand', 'talk', 'cheer', 'stand'][int(rg.integers(0, 4))], 0, bool(rg.random() < 0.5)))
    crowd.sort(key=lambda c_: c_[2])
    people(cv, crowd, ['#c0483a', '#3a62a4', '#d8b048', '#4a8a56', '#8a5a9a', '#e8e2d2', '#7a5a40', '#4a6a72'], shadow=0.15, hair='mix')
    walkers = [(P(-0.6, -1, z)[0], P(-0.6, -1, z)[1], 0.55 * f / z, 'stand') for z in (3.0, 4.6)]
    people(cv, walkers, ['#4a4a5a', '#7a4a3a'], hair='back')
    return fin(cv, 'gold', 'gold')


# ============================================================== 13. The Earth Shepherds
@reg
def hz_earth_shepherds():
    cv = Canvas(90113)
    spacebg(cv, '#010208', '#050b1c')
    rng = np.random.default_rng(13)
    if ICON:
        ex, ey, er = 0.34, 0.66, 0.22
        orb(cv, ex, ey, er, earth_field(rng, ex, ey, er, caps=0.15), light=(-0.6, -0.5, 0.6), amb=0.03, gamma=0.8, atmo='#8fc8ff', atmo_s=0.7)
        pts = rell(0.76, 0.34, 0.31, 0.11, 32, 120)
        ds = [(x, y, 0.010) for (x, y) in pts[::2]]
        dm = mdots(ds)
        cv.glow(dm, '#ffc040', 0.012, 0.7)
        cv.over('#ffd060', dm)
        rock3(cv, 0.73, 0.22, 0.095, 8, col='#7a746c', light=(-0.7, -0.4), craters=3)
        arr = union(msegs([[(0.50, 0.86), (0.68, 0.86)]], 0.03), mpolys([[(0.67, 0.81), (0.76, 0.86), (0.67, 0.91)]]))
        cv.shape(arr, agrad('#fff0a0', '#b07a18', 50), bevel=0.01, gloss=0.6, shadow=0.3, outline=0.7, ow=OW)
        return fin(cv, 'gold', 'gold')
    ex, ey, er = 0.10, 0.60, 0.32
    orb(cv, ex, ey, er, earth_field(rng, ex, ey, er, caps=0.15), light=(-0.6, -0.45, 0.6), amb=0.03, gamma=0.8, atmo='#8fc8ff', atmo_s=0.7)
    planet_x, planet_y = 1.16, 0.12
    K.planet(cv, planet_x, planet_y, 0.035, 'jupiter', light=(-0.7, -0.4))
    path = cbez((0.44, 0.55), (0.62, 0.86), (1.30, 0.40), (planet_x - 0.04, planet_y + 0.03), 80)
    path2 = cbez((planet_x - 0.04, planet_y + 0.02), (0.90, 0.02), (0.40, 0.10), (0.44, 0.55), 80)
    pm = msegs([path, path2], 0.0025)
    cv.glow(pm, '#ffb030', 0.006, 0.6)
    cv.add('#ffe08a', pm * 0.8)
    bx, by = 0.56, 0.40
    rock3(cv, bx, by, 0.13, 9, col='#4a4440', light=(-0.75, -0.35), k=0.12, craters=7)
    for (x, y, a) in ((0.70, 0.34, 200), (0.66, 0.52, 190), (0.44, 0.28, 160)):
        flare(cv, x, y, a, 0.08, 0.008, '#7fb8ff', '#ffffff', 0.9)
        cv.shape(rot(rrect(x - 0.018, y - 0.008, x + 0.018, y + 0.008, 0.004), 0, x, y), '#d8dce4', bevel=0.004, gloss=0.6, shadow=0, outline=0.6, ow=OW)
        cv.glow(ell(x - 0.02, y, 0.004), '#ffffff', 0.008, 0.9)
    # the control ring of the Shepherds in the foreground
    wheel(cv, 1.05, 0.92, 0.36, k=0.30, tilt=8, tube=0.045, col='#e8eaee', spokes=8, hub=0.05, win='#ffd890', nwin=12)
    return fin(cv, 'gold', 'gold')


# ============================================================== 14. The Atomic Library
def _cube(x0, y0, s, dx, dy):
    fr = [(x0, y0), (x0 + s, y0), (x0 + s, y0 + s), (x0, y0 + s)]
    tp = [(x0, y0), (x0 + dx, y0 + dy), (x0 + s + dx, y0 + dy), (x0 + s, y0)]
    sd = [(x0 + s, y0), (x0 + s + dx, y0 + dy), (x0 + s + dx, y0 + s + dy), (x0 + s, y0 + s)]
    return fr, tp, sd


DOTROWS = ['01101110', '10010010', '11110100', '10010111', '00000000', '11101011', '10101001', '11101101']


@reg
def hz_atomic_library():
    cv = Canvas(90114)
    if ICON:
        K.interior(cv, '#010307', '#0c3446', 0.55, 0.50)
        x0, y0, s, dx, dy = 0.24, 0.38, 0.44, 0.17, -0.15
        fr, tp, sd = _cube(x0, y0, s, dx, dy)
        cv.mul(blur(mpolys([[(p[0] + 0.03, p[1] + 0.04) for p in fr + sd]]), 0.03), 0.6)
        facets(cv, [(tp, '#24303c'), (sd, '#06080c'), (fr, '#0c1018')], edge=0.0)
        cv.add('#7fe8ff', msegs([fr + [fr[0]], tp, sd], 0.008) * 0.6)
        cv.add('#ffffff', mpolys([tp]) * vgrad('#000000', '#303840', y0 + dy, y0)[..., 2] * 0.6)
        ds = []
        for j, row in enumerate(DOTROWS):
            for i, ch in enumerate(row):
                if ch == '1':
                    ds.append((x0 + 0.045 + i * 0.05, y0 + 0.045 + j * 0.05, 0.013))
        dm = mdots(ds)
        cv.glow(dm, '#30d0ff', 0.02, 0.9)
        cv.add('#cffaff', dm)
        return fin(cv, 'gold', 'gold')
    vx, vy, f = 0.56, 0.40, 0.55
    P = lambda X_, Y_, Z_: (vx + X_ * f / Z_, vy - Y_ * f / Z_)
    cv.fill(vgrad('#04080e', '#0a1620'))
    Wl, Fy, Cy, Z0, Z1 = 1.4, -0.9, 1.0, 0.9, 16
    floor = mpolys([[P(-Wl, Fy, Z0), P(Wl, Fy, Z0), P(Wl, Fy, Z1), P(-Wl, Fy, Z1)]])
    cv.over(vgrad('#101c26', '#2a3a48', vy, 1.0), floor)
    ceil = mpolys([[P(-Wl, Cy, Z0), P(Wl, Cy, Z0), P(Wl, Cy, Z1), P(-Wl, Cy, Z1)]])
    cv.over(vgrad('#1a2a36', '#0a121a', 0.0, vy), ceil)
    lm = msegs([[P(x, Cy, Z0), P(x, Cy, Z1)] for x in (-0.5, 0.5)], 0.006)
    cv.glow(lm, '#5ae0ff', 0.02, 0.8)
    cv.add('#d8faff', lm)
    for sgn in (-1, 1):
        wall = mpolys([[P(sgn * Wl, Fy, Z0), P(sgn * Wl, Cy, Z0), P(sgn * Wl, Cy, Z1), P(sgn * Wl, Fy, Z1)]])
        cv.over(vgrad('#121c24', '#0a1016', 0.0, 1.0), wall)
        blocks, shelves, glit = [], [], []
        rg = np.random.default_rng(40 + sgn)
        for Y_ in (-0.7, -0.35, 0.0, 0.35, 0.7):
            shelves.append([P(sgn * Wl, Y_ - 0.02, Z0), P(sgn * Wl, Y_ - 0.02, Z1)])
            for Z_ in np.arange(1.0, 15.5, 0.22):
                b = 0.16
                blocks.append([P(sgn * Wl, Y_, Z_), P(sgn * Wl, Y_ + b, Z_), P(sgn * Wl, Y_ + b, Z_ + b), P(sgn * Wl, Y_, Z_ + b)])
                for _ in range(2):
                    if rg.random() < 0.6:
                        gx, gy = P(sgn * Wl, Y_ + rg.random() * b, Z_ + rg.random() * b)
                        glit.append((gx, gy, 0.0035 / Z_ * 2 + 0.0008))
        cv.over('#5a6a78', msegs(shelves, 0.004) * 0.8)
        bm = mpolys(blocks)
        cv.over('#020406', bm)
        cv.add('#2a6a88', np.clip(bm - shrink(bm, 0.003), 0, 1) * 0.6)
        gm = mdots(glit, soft=1.0)
        cv.glow(gm, '#30d0ff', 0.004, 0.6)
        cv.add('#bff4ff', gm * 0.9)
    cv.mul(np.clip(1 - ((XN - vx) ** 2 + (YN - vy) ** 2) / 0.02, 0, 1), 0.6)
    # the open block on its stand, the microscope arm over it
    bx, by = 0.50, 0.74
    cv.shape(rrect(bx - 0.04, by, bx + 0.04, 0.98, 0.006), '#3a4652', bevel=0.008, gloss=0.4, shadow=0.4, outline=0.6, ow=OW)
    fr, tp, sd = _cube(bx - 0.045, by - 0.07, 0.07, 0.03, -0.025)
    facets(cv, [(tp, '#2a3a48'), (sd, '#05070a'), (fr, '#0c1018')])
    lid = rot(rect(bx - 0.05, by - 0.13, bx + 0.035, by - 0.115), -35, bx + 0.035, by - 0.12)
    cv.shape(lid, '#1a2430', bevel=0.003, gloss=0.6, shadow=0.3, outline=0.6, ow=OW)
    cv.glow(mpolys([tp]), '#30d0ff', 0.02, 0.6)
    arm = [(0.86, -0.02), (0.74, 0.20), (0.56, 0.42), (0.515, 0.60)]
    cv.shape(msegs([arm[:3]], 0.026), '#c8ced6', bevel=0.008, gloss=0.6, shadow=0.35, outline=0.6, ow=OW)
    cv.shape(msegs([arm[2:]], 0.016), '#d8dee6', bevel=0.006, gloss=0.6, shadow=0.35, outline=0.6, ow=OW)
    cv.shape(mdots([(x, y, 0.022) for (x, y) in arm[1:3]]), '#7a8490', bevel=0.008, gloss=0.6, shadow=0, outline=0.6, ow=OW)
    cv.glow(ell(0.515, 0.62, 0.006), '#7fefff', 0.02, 1.0)
    cv.add('#7fefff', line([(0.515, 0.61), (0.515, 0.66)], 0.003, soft=2) * 0.8)
    # the librarian in a white suit, floating beside it
    lib = [(0.28, 0.80, 0.42, 'reach', -12)]
    x, b, s, pose, a, fl, A_ = _place(lib[0])
    KP.stand(cv, x, b, s, '#eef1f4', helm='#e8ecf0', visor='#1a5a70', front=True, ang=a, trim='#30b8e0', gloves='#8a949e', **A_)
    # the screen: single atoms in neat rows, a few missing (the bits)
    sx0, sy0, sx1, sy1 = 0.68, 0.30, 1.16, 0.70
    pan = rrect(sx0, sy0, sx1, sy1, 0.012)
    cv.shape(pan, '#c8ced6', bevel=0.008, gloss=0.6, shadow=0.4, outline=0.6, ow=OW)
    scr = rrect(sx0 + 0.012, sy0 + 0.012, sx1 - 0.012, sy1 - 0.012, 0.008)
    cv.over(vgrad('#031428', '#062a44', sy0, sy1), scr)
    atoms = []
    for j, row in enumerate(DOTROWS[:7]):
        for i in range(12):
            if row[i % 8] == '1' or (i + j) % 5 == 0:
                atoms.append((sx0 + 0.04 + i * 0.037, sy0 + 0.045 + j * 0.05, 0.014))
    am = mdots(atoms)
    cv.glow(am, '#30d0ff', 0.01, 0.6)
    cv.over('#7fd8f0', am)
    cv.add('#ffffff', mdots([(x - 0.004, y - 0.004, 0.005) for (x, y, r) in atoms]) * 0.8)
    return fin(cv, 'gold', 'gold')


# ============================================================== 15. The Capital Hull
def _capital(cv, cx, cy, R, L, e, ang, banners=10, light=(0.5, -0.5, 0.8), cut=False):
    d = drum(cv, cx, cy, R, L, e, ang, '#f2f4f6', capcol='#e8ecf0', light=light, amb=0.22)
    lx, ly = d['lx'], d['ly']
    x0, x1 = d['x0'], d['x1']
    wm = d['side'] * smooth(lx, x0 + 0.03, x0 + 0.05) * smooth(-lx, -(x1 - 0.06), -(x1 - 0.08)) * smooth((0.5 if cut else 0.16) * R - np.abs(ly - cy + 0.25 * R), 0.0, 0.01)
    if cut:
        n = noise(cv.rng, 60, 2)
        grid = np.clip((np.abs(((lx * 60) % 1) - 0.5) - 0.42) * 12, 0, 1) + np.clip((np.abs(((ly * 50) % 1) - 0.5) - 0.42) * 12, 0, 1)
        inside = C('#6aa848') * (0.8 + 0.4 * n[..., None])
        inside = inside * (1 - np.clip(grid, 0, 1)[..., None]) + C('#f4f0e4') * np.clip(grid, 0, 1)[..., None]
        sq = smooth(n, 0.62, 0.66)
        inside = inside * (1 - sq[..., None]) + C('#e8dcc0') * sq[..., None]
        cv.over(np.clip(inside, 0, 1), wm)
        cv.add('#ffe8b0', wm * 0.15)
    else:
        cv.over('#2a4a6a', wm * 0.9)
        cv.add('#ffd890', wm * np.clip(np.sin(lx * 160) * 2 - 1, 0, 1) * 0.9)
    P = rotf(cx, cy, ang)
    ccx, ccy = P(L / 2, 0)
    # dome on a white drum standing on the end cap
    Rd = R * 0.55
    dm_base = rot(ell(cx + L / 2, cy, e * 0.42, Rd), ang, cx, cy)
    cv.shape(dm_base, '#f8f6ee', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.6, ow=OW)
    col_ = rot(rect(cx + L / 2, cy - Rd * 0.95, cx + L / 2 + Rd * 0.35, cy + Rd * 0.95), ang, cx, cy)
    cv.shape(col_, '#f4f2ea', bevel=0.004, gloss=0.4, shadow=0, outline=0.6, ow=OW)
    cv.mul(col_ * rot(np.clip(np.abs(((YN - cy) / (Rd * 0.38) % 1) - 0.5) * 6 - 2.4, 0, 1), ang, cx, cy), 0.4)
    dome = rot(union(ell(cx + L / 2 + Rd * 0.35, cy, e * 0.40, Rd * 0.95), ell(cx + L / 2 + Rd * 0.35, cy, Rd * 0.9, Rd * 0.95) * rect(cx + L / 2 + Rd * 0.35, -1, 3, 3)), ang, cx, cy)
    dx_, dy_ = P(L / 2 + Rd * 0.7, 0)
    cv.shape(dome, sph('#f2c84a', dx_, dy_, Rd * 1.1, (0.5, -0.7), 0.25, 0.7, 12), bevel=0, gloss=0.4, shadow=0.3, outline=0.6, ow=OW, grad=0)
    tip0, tip1 = P(L / 2 + Rd * 1.25, 0), P(L / 2 + Rd * 1.6, 0)
    cv.shape(msegs([[tip0, tip1]], mw(0.010, 0.004)), '#f2c84a', bevel=0.002, gloss=0.6, shadow=0, outline=0.5, ow=OW)
    # the ring of banners of the member habitats
    cols = ['#d83a2a', '#2a6ad8', '#30a050', '#f0c020', '#a050d0', '#f0f0f0', '#e07a20', '#20a8b8']
    for k in range(banners):
        t = 2 * math.pi * k / banners
        pu, pv = L / 2 + e * 0.78 * math.cos(t), R * 0.78 * math.sin(t)
        q = mw(1.5, 1.0)
        a, b = P(pu, pv), P(pu + R * 0.32 * q, pv)
        c = cols[k % len(cols)]
        cv.shape(msegs([[a, b]], mw(0.007, 0.003)), '#6a6a6a', bevel=0, shadow=0, outline=0.4, ow=OW)
        fl = mpolys([[b, P(pu + R * 0.30 * q, pv + R * 0.18 * q), P(pu + R * 0.18 * q, pv + R * 0.09 * q)]])
        cv.shape(fl, c, bevel=0.002, gloss=0.4, shadow=0, outline=0.5, ow=OW)
    return d


@reg
def hz_capital_hull():
    cv = Canvas(90115)
    spacebg(cv, '#01030c', '#081a40')
    if ICON:
        mini_cyl(cv, 0.86, 0.18, 0.08, 0.025, 20, col='#9aa4b4')
        mini_wheel(cv, 0.18, 0.86, 0.05, tilt=10, col='#9aa4b4')
        _capital(cv, 0.42, 0.60, 0.19, 0.40, 0.09, 26, banners=8)
        return fin(cv, 'gold', 'gold')
    addrgb(cv, rgrad(1.4, 0.4, 0.8, '#403018', '#000000'))
    rg = np.random.default_rng(15)
    for _ in range(12):
        x, y = -0.24 + rg.random() * 0.48, 0.08 + rg.random() * 0.8
        k = int(rg.integers(0, 3))
        if k == 0:
            mini_cyl(cv, x, y, 0.06 + rg.random() * 0.05, 0.02, rg.random() * 60 - 30, col='#a8b0bc')
        elif k == 1:
            mini_wheel(cv, x, y, 0.03 + rg.random() * 0.02, tilt=rg.random() * 30, col='#a8b0bc')
        else:
            mini_sphere(cv, x, y, 0.02 + rg.random() * 0.015, col='#a8b0bc')
    cv.over('#081a40', rect(-0.3, 0, 0.3, 1, soft=30) * 0.25)
    _capital(cv, 0.58, 0.50, 0.19, 0.78, 0.075, 10, banners=12, cut=True)
    # envoy ships queueing at the docks
    q = cbez((1.30, 0.92), (1.20, 0.78), (1.18, 0.62), (1.06, 0.46), 9)
    for i, (x, y) in enumerate(q[1:]):
        s = 0.012 + 0.012 * (8 - i) / 8
        mini_cyl(cv, x, y, s * 2.2, s * 0.8, 50, col='#d8dce4', win='#9fd8ff')
        cv.glow(ell(x - s, y + s * 0.8, 0.003), '#ff5a4a' if i % 2 else '#5aff8a', 0.008, 0.9)
    return fin(cv, 'gold', 'gold')


# ============================================================== 16. The Snow Line Aqueduct
def _blocks(cv, lst, foil):
    """lst: [(x, y, s, ang)] far to near; foil-wrapped ice blocks lit from the upper right."""
    faces = []
    for (x, y, s, a) in lst:
        tp, lf, rt = iso_cube(x, y, s, a)
        faces += [(tp, '#f4f8fc'), (lf, '#8a9cb4'), (rt, '#d0dcea')]
    m = facets(cv, faces, edge=0.45, ew=max(1, int(U / 300)))
    cv.over('#ffffff', m * smooth(foil, 0.66, 0.80) * 0.8)
    cv.mul(m * smooth(foil, 0.30, 0.18), 0.25)
    return m


@reg
def hz_snow_line_aqueduct():
    cv = Canvas(90116)
    foil = noise(cv.rng, mw(60, 140), 2)
    if ICON:
        spacebg(cv, '#010309', '#071434')
        _sun_disc(cv, 0.86, 0.17, 0.07, corona=1.0, reach=1.4)
        path = qbez((0.22, 0.76), (0.34, 0.30), (0.80, 0.22), 60)
        cv.add('#c8d8ff', msegs([path], 0.006) * 0.25)
        m = rock3(cv, 0.15, 0.85, 0.17, 21, col='#566270', light=(0.7, -0.6), k=0.22, craters=3)
        cv.add('#e8f6ff', m * smooth(noise(cv.rng, 30, 3), 0.6, 0.7) * 0.6)
        ts = [(0.08, 0.075), (0.27, 0.064), (0.45, 0.053), (0.61, 0.043), (0.75, 0.034), (0.87, 0.026)]
        _blocks(cv, [(at(path, t)[0], at(path, t)[1], s, 10 * i) for i, (t, s) in reversed(list(enumerate(ts)))], foil)
        return fin(cv, 'gold', 'gold')
    spacebg(cv, '#01030a', '#06102a', n=150)
    addrgb(cv, rgrad(1.25, 0.10, 1.0, '#3a2810', '#000000'))
    _sun_disc(cv, 1.20, 0.10, 0.045, corona=1.0, reach=2.5)
    for (x, y, r, s) in ((-0.18, 0.20, 0.05, 1), (-0.05, 0.10, 0.025, 2), (0.10, 0.28, 0.035, 3), (0.22, 0.12, 0.02, 4), (-0.20, 0.45, 0.03, 5), (0.35, 0.30, 0.018, 6)):
        m = rock3(cv, x, y, r, s, col='#5a6878', light=(0.8, -0.5))
        cv.add('#e8f6ff', m * 0.12)
    m = rock3(cv, -0.02, 1.10, 0.48, 31, col='#4a5866', light=(0.8, -0.5), k=0.12, craters=6)
    cv.add('#e8f6ff', m * smooth(noise(cv.rng, 25, 3), 0.6, 0.7) * 0.5)
    # the mass-driver track glinting on the asteroid
    A, B = (-0.24, 0.90), (0.30, 0.66)
    for off in (-0.012, 0.012):
        rail = msegs([[(A[0], A[1] + off), (B[0], B[1] + off)]], 0.006)
        cv.shape(rail, '#c8ccd4', bevel=0.002, gloss=0.8, shadow=0.4, outline=0.5, ow=OW)
        cv.add('#fff0c0', rail * hgrad('#000000', '#ffffff', A[0], B[0]) [..., 0] * 0.6)
    tl = math.hypot(B[0] - A[0], B[1] - A[1])
    ux, uy = (B[0] - A[0]) / tl, (B[1] - A[1]) / tl
    nx_, ny_ = -uy, ux
    coils = []
    for t in np.linspace(0.06, 0.94, 11):
        x, y = A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t
        hw = 0.028
        coils.append([(x - nx_ * hw - ux * 0.008, y - ny_ * hw - uy * 0.008), (x + nx_ * hw - ux * 0.008, y + ny_ * hw - uy * 0.008),
                      (x + nx_ * hw + ux * 0.008, y + ny_ * hw + uy * 0.008), (x - nx_ * hw + ux * 0.008, y - ny_ * hw + uy * 0.008)])
    cm_ = mpolys(coils)
    cv.shape(cm_, hgrad('#e8a860', '#8a5a2a', A[0], B[0]), bevel=0.006, gloss=0.7, shadow=0.4, outline=0.6, ow=OW)
    cv.mul(cm_ * np.clip(np.abs(np.sin((XN * ux + YN * uy) * 900)) - 0.6, 0, 1), 0.6)
    # the procession of ice, house-sized blocks strung like beads towards the inner system
    path = cbez(B, (0.55, 0.50), (0.82, 0.26), (1.05, 0.30), 120)
    cv.add('#c8d8ff', msegs([path], 0.002) * 0.2)
    ts = np.linspace(0.04, 0.95, 16)
    lst = []
    for i, t in enumerate(ts[::-1]):
        x, y = at(path, t)
        lst.append((x, y, 0.062 * (1 - t) ** 1.3 + 0.008, 13 * i))
    _blocks(cv, lst, foil)
    # catcher ring beside a cylinder habitat
    cv.shape(sub(rot(ell(1.08, 0.30, 0.035, 0.075), -15, 1.08, 0.30), rot(ell(1.08, 0.30, 0.024, 0.06), -15, 1.08, 0.30)),
             '#c8ccd4', bevel=0.006, gloss=0.6, shadow=0, outline=0.6, ow=OW)
    cv.glow(rot(ell(1.08, 0.30, 0.024, 0.06), -15, 1.08, 0.30), '#9fd0ff', 0.02, 0.4)
    cyl_hab(cv, 1.17, 0.42, 0.17, 0.05, 20, col='#dfe4ea', petals=True, nwin=2, sh=0)
    return fin(cv, 'gold', 'gold')


# ============================================================== 17. The Supramundane Shell
def _land_tex(rng, scale=30):
    n = noise(rng, scale, 4)
    n2 = noise(rng, scale * 2.5, 3)
    col = full3('#3f8a34') * (1 - n2[..., None]) + C('#7ab848') * n2[..., None]
    col = col * (0.75 + 0.5 * n[..., None])
    lake = smooth(n, 0.62, 0.66)
    col = col * (1 - lake[..., None]) + C('#4aa8e0') * lake[..., None]
    return np.clip(col, 0, 1)


@reg
def hz_supramundane_shell():
    cv = Canvas(90117)
    rng = np.random.default_rng(17)
    spacebg(cv, '#010208', '#08081a')
    if ICON:
        cx, cy, r = 0.50, 0.92, 0.50
        K.planet(cv, cx, cy, r, 'jupiter', light=(-0.4, -0.8))
        shell = arc(cx, cy, r * 1.22, r * 1.22, 205, 300, 0.055)
        streams = arc(cx, cy, r * 1.12, r * 1.12, 200, 305, 0.008)
        cv.glow(streams, '#5ae0ff', 0.02, 0.8)
        cv.add('#d0faff', streams)
        cv.shape(shell, _land_tex(rng, 40), bevel=0.02, gloss=0.3, shadow=0.4, outline=0.7, ow=OW)
        cv.add('#d8ffd0', np.clip(shell - shift(shell, 0.0, 0.008), 0, 1) * 0.5)
        for a in (225, 255, 285):
            x, y = cx + r * 1.48 * math.cos(math.radians(a)), cy + r * 1.48 * math.sin(math.radians(a))
            mm = rot(rect(x - 0.035, y - 0.007, x + 0.035, y + 0.007), -(a + 90), x, y)
            cv.shape(mm, '#fffbe8', bevel=0.003, gloss=0.9, shadow=0, outline=0.4, ow=OW)
            cv.glow(ell(x, y, 0.012), '#fff4c0', 0.03, 0.8)
        return fin(cv, 'gold', 'gold')
    sunstar(cv, 1.12, 0.06, 0.008, spikes=4, halo=4)
    limb, deck = jove_deck(cv, horizon=0.66, curve=0.10, light_x=-0.6)
    cv.over('#a04a2a', ell(0.20, 0.86, 0.12, 0.035) * deck * 0.6)
    cv.add('#f8e8d8', ring(0.20, 0.86, 0.10, 0.028, 0.008) * 0.3)
    # the shell: near edge lower left, arcing away across the sky to the right
    cl = cbez((-0.32, 0.78), (0.20, 0.30), (0.85, 0.24), (1.40, 0.44), 100)
    top, bot, rim = [], [], []
    for i, (x, y) in enumerate(cl):
        t = i / 99.0
        w = 0.46 * (1 - t) ** 1.1 + 0.03
        j = min(99, i + 1)
        dx, dy = cl[j][0] - cl[max(0, j - 1)][0], cl[j][1] - cl[max(0, j - 1)][1]
        n_ = math.hypot(dx, dy) + 1e-9
        nx, ny = -dy / n_, dx / n_
        top.append((x - nx * w * 0.5, y - ny * w * 0.5))
        bot.append((x + nx * w * 0.5, y + ny * w * 0.5))
        rim.append((x + nx * w * 0.5, y + ny * w * 0.5 + 0.035 * (1 - t) + 0.004))
    under = mpolys([bot + rim[::-1]])
    cv.shape(under, '#3a3230', bevel=0.006, gloss=0.2, shadow=0, outline=0.6, ow=OW)
    st = msegs([[(x, y + 0.004 + k * 0.012 * (1 - i / 99.0)) for i, (x, y) in enumerate(rim)] for k in range(3)], 0.003)
    cv.glow(st, '#5ae0ff', 0.012, 0.8)
    cv.add('#d0faff', st)
    surf = mpolys([top + bot[::-1]])
    cv.shape(surf, _land_tex(rng, 26), bevel=0.01, gloss=0.2, shadow=0, outline=0.6, ow=OW)
    cv.add('#ffffff', surf * smooth(noise(rng, 30, 3), 0.68, 0.78) * 0.4)
    cv.add('#fff0c0', surf * 0.12)
    for (x, y, a) in ((0.10, 0.14, -20), (0.45, 0.06, 0), (0.78, 0.06, 15), (1.08, 0.18, 25)):
        mm = rot(rect(x - 0.05, y - 0.008, x + 0.05, y + 0.008), a, x, y)
        cv.shape(mm, '#fffbe8', bevel=0.003, gloss=0.9, shadow=0, outline=0.4, ow=OW)
        cv.glow(ell(x, y, 0.015), '#fff4c0', 0.03, 0.8)
        cv.add('#fff0c0', poly([(x - 0.04, y), (x + 0.04, y), (x + 0.10, y + 0.45), (x - 0.10, y + 0.45)], soft=12) * surf * 0.25)
    return fin(cv, 'gold', 'gold')


# ============================================================== 18. The Asilomar Compact
def _scribble(cx, cy, rx, ry, ang, w, k=1.0):
    u, v = local(cx, cy, ang)
    th = np.arctan2(v / ry, u / rx)
    rho = np.sqrt((u / rx) ** 2 + (v / ry) ** 2) - 1.0
    wig = 0.25 * w / ry * np.sin(th * 38 * k + 3 * np.sin(th * 11 * k)) + 0.1 * w / ry * np.sin(th * 90 * k)
    m = np.clip(1 - np.abs(rho - wig) / (0.06 * w / ry * mw(1.0, 0.5)), 0, 1)
    gaps = (np.sin(th * 7 * k + 0.7) < 0.55).astype(np.float32)
    return m * gaps


def _band(cx, cy, rx, ry, ang, w):
    return rot(sub(ell(cx, cy, rx + w / 2, ry + w / 2), ell(cx, cy, rx - w / 2, ry - w / 2)), ang, cx, cy)


def _glass_machine(cv, cx, cy, r, bandw=0.06, ang=-12, base=True):
    if base:
        pl = mpolys([[(cx - r * 0.55, cy + r * 0.86), (cx + r * 0.55, cy + r * 0.86), (cx + r * 0.75, cy + r * 1.25), (cx - r * 0.75, cy + r * 1.25)]])
        cv.shape(pl, vgrad('#c8d0d8', '#4a525c', cy + r * 0.8, cy + r * 1.25), bevel=r * 0.08, gloss=0.6, shadow=0.4, outline=0.6, ow=OW)
    rx, ry = r * 1.25, r * 0.33
    bm = _band(cx, cy, rx, ry, ang, bandw)
    front = rot(rect(XMIN - 1, cy, XMAX + 1, 3, soft=1.0), ang, cx, cy)
    cv.shape(bm * (1 - front), '#b8ae94', bevel=bandw * 0.3, gloss=0.2, shadow=0, outline=0.5, ow=OW)
    disc = ell(cx, cy, r)
    cv.over('#0e2a22', disc * 0.55)
    cv.glow(ell(cx, cy + r * 0.05, r * 0.4), '#5aff9a', r * 0.4, 0.5)
    gm = K.gear(cx - r * 0.12, cy + r * 0.05, r * 0.42, teeth=8, hole=0.35)
    legs = msegs([[(cx - r * 0.30, cy + r * 0.35), (cx - r * 0.45, cy + r * 0.72)], [(cx + r * 0.05, cy + r * 0.38), (cx + r * 0.12, cy + r * 0.74)]], r * 0.07)
    cv.shape(union(gm, legs), agrad('#c8f0d8', '#3a7a5a', 50), bevel=r * 0.08, gloss=0.6, shadow=0.3, outline=0.6, ow=OW)
    g2 = K.gear(cx + r * 0.42, cy + r * 0.30, r * 0.20, teeth=6, hole=0.35)
    cv.shape(g2 * 0.6, '#7ad8a8', bevel=r * 0.04, gloss=0.4, shadow=0, outline=0.4, ow=OW)
    cv.over('#7fd8c0', disc * 0.10)
    cv.add('#cffff0', np.clip(disc - ell(cx, cy, r * 0.90, soft=6), 0, 1) * 0.55)
    cv.add('#ffffff', rot(ell(cx - r * 0.38, cy - r * 0.50, r * 0.28, r * 0.11, soft=3), 30, cx - r * 0.38, cy - r * 0.5) * 0.75)
    cv.add('#ffffff', ell(cx + r * 0.45, cy + r * 0.40, r * 0.05, soft=2) * 0.6)
    cv.shape(bm * front, '#f2e8cc', bevel=bandw * 0.3, gloss=0.3, shadow=0.3, outline=0.6, ow=OW)
    cv.over('#2a2420', _scribble(cx, cy, rx, ry, ang, bandw) * bm * front * 0.85)


@reg
def hz_asilomar_compact():
    cv = Canvas(90118)
    if ICON:
        K.interior(cv, '#081a14', '#3a7a5a', 0.5, 0.42)
        _glass_machine(cv, 0.53, 0.49, 0.28, bandw=0.075)
        return fin(cv, 'gold', 'gold')
    cv.fill(vgrad('#2a3036', '#14181c'))
    # the round chamber: back wall with sealed glass cases, a window on the Earth
    wx0, wx1, wy0, wy1 = 0.26, 0.74, 0.04, 0.30
    win = rrect(wx0, wy0, wx1, wy1, 0.10)
    cv.over('#02050c', win)
    starfield(cv, 60, 0.6, mask=win, big=0)
    old = cv.img.copy()
    orb(cv, 0.5, 0.95, 0.80, earth_field(np.random.default_rng(2), 0.5, 0.95, 0.80, cloud=0.5, ocean='#1a6ac8'), light=(-0.3, -0.8, 0.5), amb=0.0, gamma=0.8, atmo='#8fd0ff', atmo_s=0.4)
    cv.img = old * (1 - win[..., None]) + cv.img * win[..., None]
    cv.shape(sub(rrect(wx0 - 0.015, wy0 - 0.015, wx1 + 0.015, wy1 + 0.015, 0.11), win), '#8a929a', bevel=0.008, gloss=0.6, shadow=0.3, outline=0.6, ow=OW)
    floor = ell(0.5, 0.74, 1.05, 0.30)
    cv.over(vgrad('#4a4e52', '#2a2c30', 0.45, 1.0), floor)
    cv.over('#5a5e64', ring(0.5, 0.74, 0.95, 0.26, 0.008) * 0.6)
    # glass cases along the curved wall
    cases = []
    for a in np.linspace(200, 340, 11):
        t = math.radians(a)
        x, y = 0.5 + 0.98 * math.cos(t), 0.66 + 0.30 * math.sin(t)
        s = 0.07 + 0.06 * abs(math.cos(t))
        cases.append((x, y, s))
    for (x, y, s) in sorted(cases, key=lambda c: c[1]):
        cv.shape(rrect(x - s * 0.55, y + s * 0.05, x + s * 0.55, y + s * 0.40, 0.004), '#5a6066', bevel=0.004, gloss=0.4, shadow=0.35, outline=0.6, ow=OW)
        _glass_machine(cv, x, y - s * 0.35, s * 0.42, bandw=s * 0.08, base=False)
    # the round table of warm wood with the long scroll being signed
    tcx, tcy, trx, try_ = 0.5, 0.72, 0.38, 0.10
    cv.mul(blur(ell(tcx, tcy + 0.06, trx, try_), 0.03), 0.6)
    cv.shape(ell(tcx, tcy + 0.025, trx, try_), '#5a3418', bevel=0.01, gloss=0.3, shadow=0, outline=0.6, ow=OW)
    cv.shape(ell(tcx, tcy, trx, try_), rgrad(tcx - 0.1, tcy - 0.04, 0.5, '#c88a50', '#7a4a22'), bevel=0.012, gloss=0.4, shadow=0, outline=0.6, ow=OW)
    scroll = mpolys([[(tcx - 0.30, tcy - 0.015), (tcx + 0.30, tcy - 0.03), (tcx + 0.31, tcy + 0.03), (tcx - 0.29, tcy + 0.045)]])
    cv.shape(scroll, '#f2e6c4', bevel=0.004, gloss=0.2, shadow=0.3, outline=0.5, ow=OW)
    for x_ in (tcx - 0.30, tcx + 0.31):
        cv.shape(ell(x_, tcy + 0.008, 0.012, 0.035), '#e0d0a8', bevel=0.004, gloss=0.3, shadow=0.2, outline=0.5, ow=OW)
    sc = msegs([[(x, tcy - 0.005 + 0.012 * k + 0.003 * math.sin(x * 220)) for x in np.linspace(tcx - 0.26 + 0.07 * j, tcx - 0.21 + 0.07 * j, 6)] for j in range(8) for k in range(3) if (j + k) % 3], 0.0018)
    cv.over('#3a2a20', sc * scroll * 0.8)
    # delegates in plain clothes round the table, inspectors in grey by the cases
    back = [(0.20, 0.66, 0.24, 'stand'), (0.30, 0.65, 0.24, 'reach'), (0.42, 0.64, 0.23, 'stand', 0, True), (0.58, 0.64, 0.23, 'reach', 0, True),
            (0.70, 0.65, 0.24, 'stand'), (0.80, 0.66, 0.24, 'talk', 0, True)]
    people(cv, back, ['#6a7a5a', '#8a6a4a', '#4a5a7a', '#a89070', '#5a4a4a', '#7a8a8a'])
    front = [(0.24, 1.05, 0.36, 'reach', 0, False), (0.76, 1.06, 0.36, 'stand', 0, True)]
    people(cv, front, ['#3e5a42', '#7a5438'], hair='back')
    insp = [(-0.12, 0.90, 0.34, 'stand'), (-0.02, 0.88, 0.32, 'talk'), (1.10, 0.90, 0.34, 'stand', 0, True)]
    people(cv, insp, ['#8a8e94', '#7a7e84', '#8a8e94'])
    return fin(cv, 'gold', 'gold')


# ============================================================== 19. The Kuiper Lantern
def _lit_capsule(cv, x, y, L, D, ang, lx, ly, frost=None, col='#3a4252', win='#ffd890'):
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    m = line([(x - L / 2 * ca, y + L / 2 * sa), (x + L / 2 * ca, y - L / 2 * sa)], D)
    cv.shape(m, col, bevel=D * 0.4, depth=1.2, gloss=0.2, shadow=0, outline=0.6, ow=OW)
    dx, dy = lx - x, ly - y
    n = math.hypot(dx, dy) + 1e-9
    k = D * 0.30
    lit = np.clip(m - shift(m, -dx / n * k, -dy / n * k), 0, 1)
    cv.add('#ffd890', blur(lit, D * 0.08) * 0.9)
    if frost is not None:
        cv.add('#e8f4ff', m * smooth(frost, 0.62, 0.72) * 0.45)
    wm = line([(x - L * 0.36 * ca, y + L * 0.36 * sa), (x + L * 0.36 * ca, y - L * 0.36 * sa)], D * 0.16)
    cv.glow(wm, win, D * 0.4, 0.6)
    cv.over(win, wm * 0.9)
    return m


@reg
def hz_kuiper_lantern():
    cv = Canvas(90119)
    spacebg(cv, '#000208', '#040c26')
    frost = noise(cv.rng, mw(40, 90), 2)
    if ICON:
        sunstar(cv, 0.86, 0.14, 0.010, spikes=4, halo=3, strength=0.8)
        lx, ly = 0.54, 0.53
        addrgb(cv, rgrad(lx, ly, 0.45, '#5a3a10', '#000000'))
        cv.glow(ell(lx, ly, 0.07), '#ffd890', 0.12, 1.0)
        cv.over(rgrad(lx - 0.02, ly - 0.02, 0.08, '#ffffff', '#ffd070'), ell(lx, ly, 0.075))
        for (x, y, a, L) in ((0.30, 0.33, -35, 0.20), (0.82, 0.36, 30, 0.20), (0.24, 0.76, 30, 0.22), (0.83, 0.78, -30, 0.22)):
            dx, dy = lx - x, ly - y
            n = math.hypot(dx, dy)
            d = drum(cv, x, y, 0.050, L, 0.022, a, '#d8ccb4', capcol=None, light=(dx / n, dy / n, 0.35), amb=0.10)
            cv.add('#e8f4ff', d['side'] * smooth(frost, 0.62, 0.72) * 0.35)
            lu, lv = d['lx'], d['ly']
            wm = d['side'] * smooth(0.010 - np.abs(lv - y), 0.0, 0.004) * smooth(L * 0.40 - np.abs(lu - x), 0.0, 0.01)
            cv.glow(wm, '#ffc860', 0.02, 0.8)
            cv.over('#ffe8a0', wm)
        return fin(cv, 'gold', 'gold')
    milkyway(cv, 0.5, 0.35, ang=20, width=0.25, strength=0.12)
    sunstar(cv, -0.14, 0.12, 0.006, spikes=4, halo=4, strength=0.9)
    lx, ly = 0.55, 0.45
    addrgb(cv, rgrad(lx, ly, 0.9, '#4a3210', '#000000'))
    rocks = [(-0.10, 0.75, 0.10, 3), (1.12, 0.25, 0.07, 4), (0.20, 0.12, 0.04, 5), (0.95, 0.82, 0.05, 6)]
    for (x, y, r, s) in rocks:
        dx, dy = lx - x, ly - y
        n = math.hypot(dx, dy)
        m = rock3(cv, x, y, r, s, col='#6a6e78', light=(dx / n, dy / n), k=0.2)
        cv.add('#eef6ff', m * smooth(frost, 0.55, 0.7) * 0.5)
    habs = [(0.18, 0.40, 0.30, 0.09, 70), (0.88, 0.30, 0.26, 0.08, 110), (0.38, 0.78, 0.36, 0.11, 15), (0.84, 0.66, 0.28, 0.09, -30),
            (0.56, 0.16, 0.16, 0.05, 5), (1.12, 0.52, 0.14, 0.045, 80)]
    for (x, y, L, D, a) in habs[4:]:
        _lit_capsule(cv, x, y, L, D, a, lx, ly, frost)
    cv.glow(ell(lx, ly, 0.05), '#ffd890', 0.18, 1.0)
    cv.glow(ell(lx, ly, 0.04), '#ffffff', 0.05, 1.0)
    cv.over(rgrad(lx - 0.01, ly - 0.01, 0.05, '#ffffff', '#ffe0a0'), ell(lx, ly, 0.045))
    for (x, y, L, D, a) in habs[:4]:
        _lit_capsule(cv, x, y, L, D, a, lx, ly, frost)
    return fin(cv, 'gold', 'gold')


# ============================================================== 20. The Great Whipple Shield
def _veil(cx, cy, rx, ry, ang, n, r, seed, hole=None, hole_r=0.0, flock=6.0):
    rg = np.random.default_rng(seed)
    z = rg.uniform(-1, 1, n * 3)
    t = rg.uniform(0, 2 * math.pi, n * 3)
    s = np.sqrt(1 - z * z)
    x3, y3 = s * np.cos(t), s * np.sin(t)
    dens = 0.5 + 0.5 * np.sin(flock * (x3 * 0.8 + y3 * 0.6) + 2.5 * np.sin(3 * y3 + z))
    keep = rg.random(n * 3) < (0.15 + 0.85 * dens ** 2)
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    back, front = [], []
    for xi, yi, zi, k in zip(x3, y3, z, keep):
        if not k:
            continue
        u, v = xi * rx, yi * ry
        px, py = cx + u * ca + v * sa, cy - u * sa + v * ca
        if hole is not None and zi > 0 and math.hypot(px - hole[0], py - hole[1]) < hole_r * (0.6 + 0.6 * rg.random()):
            continue
        (front if zi > 0 else back).append((px, py, r * (0.6 + 0.8 * rg.random())))
        if len(back) + len(front) >= n:
            break
    return back, front


@reg
def hz_great_whipple_shield():
    cv = Canvas(90120)
    spacebg(cv, '#01030a', '#0a1428')
    if ICON:
        cx, cy, rx, ry, ang = 0.52, 0.56, 0.36, 0.28, 15
        imp = (0.74, 0.30)
        back, front = _veil(cx, cy, rx, ry, ang, 900, 0.0045, 3, hole=imp, hole_r=0.05)
        bm = mdots(back, 1.0)
        cv.add('#8aa8d0', bm * 0.55)
        cyl_hab(cv, cx, cy, 0.38, 0.13, ang, col='#9fb8d8', win='#ffd890', petals=False, nwin=2, sh=0)
        fm = mdots(front, 1.0)
        cv.glow(fm, '#9fc0ff', 0.01, 0.4)
        cv.add('#e8f0ff', fm * 0.85)
        st = poly([(0.97, 0.06), (0.99, 0.09), imp], soft=2)
        cv.glow(st, '#ff9a40', 0.02, 0.8)
        cv.add('#fff0d0', st)
        sp = msegs([[imp, (imp[0] + 0.10 * math.cos(math.radians(a)), imp[1] + 0.10 * math.sin(math.radians(a)))] for a in range(100, 260, 18)], 0.008)
        cv.glow(sp, '#ff7a20', 0.02, 0.9)
        cv.add('#ffc070', sp)
        cv.glow(ell(imp[0], imp[1], 0.025), '#ffffff', 0.03, 1.0)
        return fin(cv, 'gold', 'gold')
    K.planet(cv, -0.10, 1.05, 0.30, 'earth', light=(0.5, -0.8))
    cx, cy, rx, ry, ang = 0.52, 0.52, 0.72, 0.40, 10
    imp = (1.02, 0.28)
    back, front = _veil(cx, cy, rx, ry, ang, 9000, 0.0018, 3, hole=imp, hole_r=0.09, flock=8.0)
    bm = mdots(back, 1.0)
    cv.add('#7a98c8', bm * 0.55)
    cyl_hab(cv, cx, cy, 0.78, 0.22, ang, col='#a8c0dc', win='#ffd890', petals=True, nwin=2, sh=0)
    fm = mdots(front, 1.0)
    cv.glow(fm, '#9fc0ff', 0.006, 0.4)
    cv.add('#eef4ff', fm * 0.85)
    # the cloud flowing back to close the gap
    rg = np.random.default_rng(8)
    flow = []
    for k in range(14):
        a0 = rg.uniform(0, 2 * math.pi)
        R0 = 0.22 + rg.random() * 0.08
        for j in range(10):
            t = j / 9.0
            rr = R0 * (1 - 0.7 * t)
            aa = a0 + t * 0.9
            flow.append((imp[0] + rr * math.cos(aa), imp[1] + rr * math.sin(aa) * 0.7, 0.0022))
    cv.add('#eef4ff', mdots(flow, 1.0) * 0.8)
    st = poly([(1.30, -0.06), (1.31, -0.04), imp], soft=2)
    cv.glow(st, '#ff9a40', 0.02, 0.8)
    cv.add('#fff0d0', st)
    sparks = []
    for a in np.linspace(80, 290, 22):
        L = 0.05 + rg.random() * 0.12
        sparks.append([(imp[0] + 0.01 * math.cos(math.radians(a)), imp[1] + 0.01 * math.sin(math.radians(a))),
                       (imp[0] + L * math.cos(math.radians(a)), imp[1] + L * math.sin(math.radians(a)))])
    sp = msegs(sparks, 0.003)
    cv.glow(sp, '#ff7a20', 0.015, 0.9)
    cv.add('#ffc070', sp)
    cv.glow(ell(imp[0], imp[1], 0.02), '#ffffff', 0.04, 1.0)
    return fin(cv, 'gold', 'gold')


# ============================================================== 21. Shkadov Thruster
def _shkadov(cv, sx, sy, sr, Rm, half=75, beta=22, stations=0):
    rimx = sx + Rm * math.cos(math.radians(half)) * math.cos(math.radians(beta))
    ery = Rm * math.sin(math.radians(half))
    erx = ery * math.sin(math.radians(beta))
    outer = ell(sx, sy, Rm) * smooth(XN, rimx - 0.002, rimx + 0.002)
    rimm = ell(rimx, sy, erx, ery)
    backm = sub(outer, rimm)
    cv.shape(backm, hgrad('#5a6070', '#c8ccd8', rimx, sx + Rm), bevel=mw(0.02, 0.01), gloss=0.5, shadow=0, outline=0.6, ow=OW)
    face = rgrad(rimx - erx * 0.6, sy, ery * 1.3, '#fff8d8', '#d8a030')
    cv.shape(rimm, face, bevel=0, gloss=0, shadow=0, outline=0.6, ow=OW)
    cv.add('#ffffff', ell(rimx - erx * 0.4, sy - ery * 0.15, erx * 0.35, ery * 0.6, soft=10) * 0.5)
    cv.add('#e8ecf4', ring(rimx, sy, erx, ery, mw(0.008, 0.003)) * 0.8)
    if stations:
        for k in range(stations):
            t = math.radians(-80 + 160 * k / (stations - 1))
            x, y = rimx + erx * math.cos(t) + 0.004, sy + ery * math.sin(t)
            mini_cyl(cv, x + 0.012, y, 0.025, 0.008, 70, col='#d8dce4')
            cv.glow(ell(x + 0.012, y, 0.003), '#ffd890', 0.008, 0.9)
    return rimx, erx, ery


@reg
def hz_shkadov_thruster():
    cv = Canvas(90121)
    spacebg(cv, '#000002', '#040408')
    if ICON:
        sx, sy, sr = 0.25, 0.52, 0.10
        _sun_disc(cv, sx, sy, sr, corona=1.0, reach=0.9)
        rimx, erx, ery = _shkadov(cv, sx, sy, sr, 0.50, half=52, beta=14)
        arr = union(msegs([[(sx - 0.06, sy + 0.25), (sx + 0.06, sy + 0.25)]], 0.024), mpolys([[(sx + 0.05, sy + 0.205), (sx + 0.13, sy + 0.25), (sx + 0.05, sy + 0.295)]]))
        cv.shape(arr, agrad('#fff0a0', '#b07a18', 50), bevel=0.008, gloss=0.6, shadow=0.3, outline=0.7, ow=OW)
        return fin(cv, 'gold', 'gold')
    milkyway(cv, 0.5, 0.75, ang=-12, width=0.20, strength=0.20)
    sx, sy, sr = 0.18, 0.50, 0.065
    rays_ = msegs([[(sx, sy), (0.56 + 0.02 * math.cos(t), sy + 0.40 * math.sin(t))] for t in np.linspace(-1.2, 1.2, 13)], 0.002)
    cv.add('#ffe0a0', rays_ * 0.18)
    _sun_disc(cv, sx, sy, sr, corona=1.0, reach=1.6)
    _shkadov(cv, sx, sy, sr, 0.58, half=48, beta=14, stations=9)
    for (x, y, a) in ((1.10, 0.14, 30), (1.16, 0.84, -20)):
        mini_cyl(cv, x, y, 0.04, 0.012, a, col='#c8ccd4')
    return fin(cv, 'gold', 'gold')


# ============================================================== order, sheets, main
ORDER = ['hz_fifteen_hour_week', 'hz_caplan_thruster', 'hz_chamber_of_hulls', 'hz_polar_statite', 'hz_great_assembler',
         'hz_last_mine', 'hz_venus_spin_works', 'hz_solar_postal_union', 'hz_hypertelescope', 'hz_tribunal_of_the_commons',
         'hz_psyche_works', 'hz_folded_city', 'hz_earth_shepherds', 'hz_atomic_library', 'hz_capital_hull',
         'hz_snow_line_aqueduct', 'hz_supramundane_shell', 'hz_asilomar_compact', 'hz_kuiper_lantern',
         'hz_great_whipple_shield', 'hz_shkadov_thruster']
ICONS = {k: ICONS[k] for k in ORDER}


def make_sheets(keys, outdir, name):
    outs = []
    if MODE == 'splash':
        per, cols, tw, th = 9, 3, 480, 320
        ok = [k for k in keys if os.path.exists(os.path.join(outdir, 'splash', k + '.png'))]
        for si in range(0, len(ok), per):
            chunk = ok[si:si + per]
            rows = math.ceil(len(chunk) / cols)
            sh = Image.new('RGB', (cols * (tw + 8) + 8, rows * (th + 20) + 8), (40, 40, 44))
            d = ImageDraw.Draw(sh)
            for i, k in enumerate(chunk):
                im = Image.open(os.path.join(outdir, 'splash', k + '.png')).convert('RGB').resize((tw, th), Image.LANCZOS)
                x, y = 8 + (i % cols) * (tw + 8), 8 + (i // cols) * (th + 20)
                sh.paste(im, (x, y))
                d.text((x, y + th + 3), k, fill=(220, 220, 220))
            p = os.path.join(outdir, 'r9_wonders_q_%s_%d.png' % (name, si // per + 1))
            sh.save(p)
            outs.append(p)
        return outs
    per, cols, cw, chh = 15, 5, 208, 292
    ok = [k for k in keys if os.path.exists(os.path.join(outdir, 'big', k + '.png'))]
    for si in range(0, len(ok), per):
        chunk = ok[si:si + per]
        rows = math.ceil(len(chunk) / cols)
        sh = Image.new('RGB', (cols * cw + 8, rows * chh + 8), (40, 40, 44))
        d = ImageDraw.Draw(sh)
        for i, k in enumerate(chunk):
            x, y = 8 + (i % cols) * cw, 8 + (i // cols) * chh
            sh.paste(Image.open(os.path.join(outdir, 'big', k + '.png')).convert('RGB'), (x, y))
            sm = Image.open(os.path.join(outdir, 'png', k + '.png')).convert('RGB')
            sh.paste(sm, (x, y + 198))
            sh.paste(sm.resize((48, 48), Image.LANCZOS), (x + 72, y + 198))
            sh.paste(sm.resize((32, 32), Image.LANCZOS), (x + 128, y + 198))
            d.text((x, y + 266), k[:32], fill=(220, 220, 220))
        p = os.path.join(outdir, 'r9_wonders_q_%s_%d.png' % (name, si // per + 1))
        sh.save(p)
        outs.append(p)
    return outs


if __name__ == '__main__':
    from multiprocessing import Pool
    from sheet import _work
    HERE = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(HERE, 'out')
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    keys = [k for k in args if k in ICONS] or list(ICONS.keys())
    if '--sheets' not in sys.argv:
        procs = int(os.environ.get('PAINT_PROCS', '2'))
        with Pool(min(procs, len(keys))) as p:
            res = p.map(_work, [('icons_r9_wonders_q', k, out) for k in keys], chunksize=1)
        for k, e in res:
            if e:
                print('ERROR in', k, '\n', e)
        print('rendered %d, errors %d' % (sum(1 for k, e in res if not e), sum(1 for k, e in res if e)))
    for p in make_sheets(list(ICONS.keys()), out, MODE):
        print(p)
    if args:
        for p in make_sheets(keys, out, MODE + '_fix'):
            print(p)
    print('DONE', MODE)

