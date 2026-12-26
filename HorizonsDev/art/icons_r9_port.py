"""Horizons round 9 "Firmament", painter "port": batches BE (Harbours: trade, freight, travel, tourism) and
BH (Commons: daily life - clinics, kitchens, schools, playing fields, gardens).

66 icons (33 + 33) and 10 National Wonder splashes. Ordinary buildings of orbital cities finish with
fin(cv, 'steel'); National Wonders with fin(cv, 'silver', 'silver') (icon + splash from ONE scene function).
Harbours are docks, ships and offices with crowds of travellers; the Commons are interiors of a lived-in habitat:
warm light, people at human scale, and one sign that this is not Earth (up-curving ground, a window of stars,
the far side overhead).
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
from icons_r2_fw_a import rects, lines, ells, polys, fig, blade, glowdot
from icons_r2_fw_a import bez as qbez
from icons_r3_oh import (T, local, lpoly, lell, dots, smooth, glint, flare, sun, sph, ball, cyl_hab, wheel, lumpy,
                         mini_hab, cyl_cast, ptex, phiband, haze, axis_pt, sunline, shrink)
from icons_r3_oh import bez as cbez
from icons_r3_ow_a import drum, crescent
import kit_people as KP

ICON = (MODE == 'icon')
ICONS = {}
SPLASH_IDS = []
SHEET_ICONS, SHEET_SPLASH = 15, 9


def reg(fn):
    ICONS[fn.__name__] = fn
    return fn


def reg_splash(fn):
    ICONS[fn.__name__] = fn
    SPLASH_IDS.append(fn.__name__)
    return fn


# ============================================================== helpers
def mw(icon, other):
    """Mode-dependent size: thin things must survive the 6x reduction of an icon."""
    return icon if ICON else other


def pfig(cv, cx, base, s, d=1, body='#3a5a8a', legs=None, skin='#c89a74', hair='#2a1e16', arm=0, arm2=0,
         stride=0.0, lean=0.0, ang=0.0, sh=0.25, back=False, ol=0.5, rim=None, slim=1.0, extra=(), bv=None):
    """Coloured person (paint-kit figure); ang rotates the whole person (floating in free fall) about the waist.
    extra = [(mask, colour)] drawn with the person and rotated with it (bags, tablets, ...)."""
    if back and not extra:
        m, hand, _, _ = KP.from_behind(cv, cx, base, s, d, arm, arm2, body, legs, skin, hair, ang=ang, sh=sh, ol=ol)
        if rim:
            cv.add(rim, np.clip(m - shift(m, 0.006, 0.004), 0, 1) * 0.6)
        return hand
    m, hand, (hx, hy), hr = fig(cx, base, s, d, arm, arm2, stride, lean, slim)
    head = KP.peg_m(hx, hy, hr, d)
    top = KP.upper(m, base - s * 0.43)
    hm = KP.peg_hair(hx, hy, hr, d)
    hand_m = KP.hand_at(hand[0], hand[1], s * 0.04) if hand is not None else None
    parts = [m, top, head, hm, hand_m] + [e[0] for e in extra]
    if ang:
        pc = (cx, base - s * 0.5)
        parts = [rot(p, ang, *pc) if p is not None else None for p in parts]
        if hand is not None:
            a = math.radians(ang)
            dx, dy = hand[0] - pc[0], hand[1] - pc[1]
            hand = (pc[0] + dx * math.cos(a) + dy * math.sin(a), pc[1] - dx * math.sin(a) + dy * math.cos(a))
    m, top, head, hm, hand_m = parts[:5]
    bvv = bv if bv is not None else max(0.003, s * 0.03)
    ow = mw(0.008, 0.004)
    cv.shape(m, legs if legs is not None else darken(body, 0.3), bevel=bvv, gloss=0.15, shadow=sh, outline=ol, ow=ow)
    cv.shape(top, body, bevel=bvv, gloss=0.2, shadow=0, outline=0)
    if back:
        cv.shape(head, hair or skin, bevel=bvv * 0.6, shadow=0, outline=ol * 0.8, ow=ow)
    else:
        cv.shape(head, skin, bevel=bvv * 0.6, shadow=0, outline=ol * 0.8, ow=ow)
        if not ang:
            KP.peg_face(cv, hx, hy, hr, d, skin, hair)
        if hair:
            cv.shape(hm, hair, bevel=bvv * 0.5, shadow=0, outline=0.25, ow=ow)
        if hand_m is not None:
            cv.shape(hand_m, skin, bevel=0.003, shadow=0, outline=0.3, ow=ow)
    for (em, ec) in zip(parts[5:], [e[1] for e in extra]):
        cv.shape(em, ec, bevel=bvv, gloss=0.4, shadow=0.15, outline=0.5, ow=ow)
    if rim:
        allm = union(m, head)
        cv.add(rim, np.clip(allm - shift(allm, 0.006, 0.004), 0, 1) * 0.7)
    return hand


def bust(cv, cx, base, s, body='#3a5a8a', skin='#c89a74', hair='#2a1e16', d=1, back=False, arm=None, ol=0.5):
    """Upper body of a seated person (the table / desk is drawn over the lower half afterwards)."""
    return pfig(cv, cx, base, s, d=d, body=body, legs=body, skin=skin, hair=hair, arm=arm if arm is not None else 25,
                arm2=10, sh=0.2, back=back, ol=ol)


def smile(x, base, curve):
    return base - curve * (x - 0.5) ** 2


def stars_in(cv, m, n=40, rmin=None, rmax=None, col='#ffffff', bright=1.0):
    """Stars only inside mask m (window of space)."""
    rmin = rmin or mw(0.004, 0.0016)
    rmax = rmax or mw(0.009, 0.0042)
    ds = []
    N = int(n * (XMAX - XMIN))
    for _ in range(N):
        x, y = randx(cv.rng), cv.rng.random()
        r = rmin + (rmax - rmin) * cv.rng.random() ** 3
        ds.append((x, y, r))
    sm = dots(ds, 0.8)
    cv.add(col, sm * m * bright * 0.95)


def win_space(cv, m, top='#02040e', bot='#101c40', n=50, bright=1.0):
    cv.over(vgrad(top, bot), m)
    stars_in(cv, m, n, bright=bright)


def win_hab(cv, m, cx, cy, r, land='#5aa848', sky=('#fff2d0', '#a8d0f0'), far=True, k=1.25, town='#f0e2c0'):
    """The view through a window into a habitat: the valley floor curving up on both sides, the far side overhead."""
    cv.over(vgrad(sky[0], sky[1], cy - r, cy + r), m)
    if far:
        fm = (YN < cy - r * 0.62 + (XN - cx) ** 2 * (0.7 / r)).astype(np.float32)
        fm = blur(fm, 0.004)
        cv.over(mix(land, sky[0], 0.55), fm * m)
    vm = (YN > cy + r * 0.2 - (XN - cx) ** 2 * (k / r)).astype(np.float32)
    vm = blur(vm, 0.003)
    n = noise(cv.rng, 18, 2)
    g = np.clip(vgrad(mix(land, sky[1], 0.35), darken(land, 0.25), cy - r, cy + r) * (0.85 + 0.3 * n[..., None]), 0, 1)
    cv.over(g, vm * m)
    tm = (np.abs(YN - (cy + r * 0.32 - (XN - cx) ** 2 * (k / r))) < r * 0.05).astype(np.float32) * (np.sin(XN * 140) > 0.2)
    cv.over(town, blur(tm, 0.002) * vm * m * 0.6)
    cv.add('#fff6d8', blur((np.abs(YN - (cy - r * 0.18)) < r * 0.02).astype(np.float32), 0.01) * m * 0.5)


def hall_frames(n=8, vx=0.5, vy=0.50, Wd=0.62, Hf=0.46, Hc=0.46, k=0.55, rise=0.22):
    """Perspective portals of a long hall whose floor bends upward into the distance (the inside of a ring)."""
    fr = []
    for i in range(n + 1):
        s = 1.0 / (1.0 + k * i)
        cy = vy - rise * (1 - s) ** 2
        fr.append(dict(s=s, xl=vx - Wd * s, xr=vx + Wd * s, yf=cy + Hf * s, yc=cy - Hc * s, cy=cy, x=vx))
    return fr


def draw_hall(cv, fr, floor, wall, ceil, hazec, rib=None, endcol=None, vault=0.0, ribw=None):
    """Paint the hall of hall_frames back to front; returns the mask of the far end wall."""
    n = len(fr) - 1
    b = fr[n]
    endm = rect(b['xl'], b['yc'] - vault * b['s'], b['xr'], b['yf'])
    if vault:
        endm = union(rect(b['xl'], b['yc'], b['xr'], b['yf']), ell(b['x'], b['yc'], (b['xr'] - b['xl']) / 2, vault * b['s']) * band(-1, b['yc']))
    cv.over(endcol or hazec, endm)
    for i in range(n - 1, -1, -1):
        a, b = fr[i], fr[i + 1]
        h = 1 - a['s']
        fl = poly([(a['xl'], a['yf']), (a['xr'], a['yf']), (b['xr'], b['yf']), (b['xl'], b['yf'])])
        cv.over(mix(floor, hazec, h * 0.75), fl)
        for side in ('xl', 'xr'):
            wm = poly([(a[side], a['yf']), (a[side], a['yc']), (b[side], b['yc']), (b[side], b['yf'])])
            cv.over(mix(darken(wall, 0.12 if side == 'xr' else 0.0), hazec, h * 0.75), wm)
        if vault:
            cm = union(poly([(a['xl'], a['yc']), (a['xr'], a['yc']), (b['xr'], b['yc']), (b['xl'], b['yc'])]),
                       sub(ell(a['x'], a['yc'], (a['xr'] - a['xl']) / 2, vault * a['s']) * band(-1, a['yc']),
                           ell(b['x'], b['yc'], (b['xr'] - b['xl']) / 2, vault * b['s']) * band(-1, b['yc']) * 0))
            cv.over(mix(ceil, hazec, h * 0.6), sub(cm, endm if i == n - 1 else Z()))
        else:
            cm = poly([(a['xl'], a['yc']), (a['xr'], a['yc']), (b['xr'], b['yc']), (b['xl'], b['yc'])])
            cv.over(mix(ceil, hazec, h * 0.6), cm)
        if rib is not None:
            w = (ribw or mw(0.02, 0.012)) * a['s']
            if vault:
                rm = union(arc(a['x'], a['yc'], (a['xr'] - a['xl']) / 2, vault * a['s'], 180, 360, w),
                           line([(a['xl'], a['yc']), (a['xl'], a['yf'])], w), line([(a['xr'], a['yc']), (a['xr'], a['yf'])], w))
            else:
                rm = lines([((a['xl'], a['yf']), (a['xl'], a['yc']), (a['xr'], a['yc']), (a['xr'], a['yf']))], w)
            cv.over(mix(rib, hazec, h * 0.5), rm * 0.95)
    return endm


def suitcase(x, y, s):
    return union(rrect(x - s * 0.5, y, x + s * 0.5, y + s * 0.7, s * 0.08), arc(x, y, s * 0.16, s * 0.12, 180, 360, s * 0.06))


def bell_mask(cx, top, s):
    """A bell (Lutine-style ship's bell), crown at top, mouth at top + s."""
    pts = []
    for i in range(21):
        t = i / 20.0
        y = top + s * 0.12 + t * s * 0.82
        w = s * (0.17 + 0.07 * t + 0.20 * t ** 4)
        pts.append((cx - w, y))
    pts2 = [(2 * cx - x, y) for (x, y) in pts[::-1]]
    body = union(poly(pts + pts2), ell(cx, top + s * 0.14, s * 0.18, s * 0.08), ell(cx, top + s * 0.94, s * 0.44, s * 0.06))
    crown = ring(cx, top + s * 0.05, s * 0.07, s * 0.06, s * 0.035)
    return union(body, crown)


def sat_small(cv, x, y, s, ang=0, body='#e8c060', panel='#2a4a9a'):
    a = rot(rect(x - s * 0.9, y - s * 0.07, x + s * 0.9, y + s * 0.07), ang, x, y)
    p = rot(union(rect(x - s * 1.4, y - s * 0.3, x - s * 0.55, y + s * 0.3), rect(x + s * 0.55, y - s * 0.3, x + s * 1.4, y + s * 0.3)), ang, x, y)
    cv.shape(a, '#8a96a4', bevel=0.003, shadow=0, outline=0.4, ow=mw(0.006, 0.003))
    cv.shape(p, panel, bevel=0.004, gloss=0.6, shadow=0.1, outline=0.5, ow=mw(0.006, 0.003))
    cv.shape(rot(rect(x - s * 0.35, y - s * 0.35, x + s * 0.35, y + s * 0.35), ang, x, y), body, bevel=s * 0.15, gloss=0.6, shadow=0.15, outline=0.5, ow=mw(0.006, 0.003))


def liner(cv, cx, cy, L, ang, col='#f2f4f6', trim='#c83a2a', win='#ffe2a0', glowc=None, D=None):
    """A sleek passenger liner: long needle hull, a ring of habitat drum near the front, radiator fins aft."""
    D = D or L * 0.14
    f = T(cx, cy, ang)
    fins = union(lpoly(f, [(-L * 0.18, -D * 0.4), (-L * 0.02, -D * 0.4), (-L * 0.08, -D * 1.9), (-L * 0.26, -D * 1.9)]),
                 lpoly(f, [(-L * 0.18, D * 0.4), (-L * 0.02, D * 0.4), (-L * 0.08, D * 1.9), (-L * 0.26, D * 1.9)]))
    cv.shape(fins, '#8a94a2', bevel=0.004, gloss=0.5, shadow=0.15, outline=0.5, ow=mw(0.006, 0.003))
    if glowc:
        cv.add(glowc, fins * 0.35)
    hull = lpoly(f, [(L * 0.5, 0), (L * 0.36, -D * 0.5), (-L * 0.42, -D * 0.5), (-L * 0.5, -D * 0.3), (-L * 0.5, D * 0.3),
                     (-L * 0.42, D * 0.5), (L * 0.36, D * 0.5)])
    cv.shape(hull, col, bevel=D * 0.45, depth=1.3, gloss=0.6, shadow=0.3, outline=0.55, ow=mw(0.008, 0.004))
    drm = lpoly(f, [(L * 0.10, -D * 0.95), (L * 0.26, -D * 0.95), (L * 0.26, D * 0.95), (L * 0.10, D * 0.95)])
    cv.shape(drm, lighten(col, 0.05), bevel=D * 0.4, depth=1.4, gloss=0.7, shadow=0.25, outline=0.55, ow=mw(0.008, 0.004))
    wm = lpoly(f, [(L * 0.12, -D * 0.12), (L * 0.24, -D * 0.12), (L * 0.24, D * 0.12), (L * 0.12, D * 0.12)])
    cv.over(win, wm * 0.9)
    stripe = lpoly(f, [(-L * 0.40, -D * 0.08), (L * 0.06, -D * 0.08), (L * 0.06, D * 0.10), (-L * 0.40, D * 0.10)])
    cv.over(trim, stripe * hull * 0.9)
    return f


# ============================================================== BE: HARBOURS
@reg
def hz_spaceplane_arrivals_hall():
    cv = Canvas(9101)
    K.space(cv, '#0a1430', nstars=55)
    K.limb(cv, 'earth', y=0.56, r=1.2, cx=0.70)
    # the spaceplane: white top, black belly, gliding in to dock
    f = T(0.47, 0.30, -9)
    L = 0.27
    fins = lpoly(f, [(-L * 0.62, -0.03), (-L * 0.88, -0.03), (-L * 1.0, -0.13), (-L * 0.80, -0.13)])
    cv.shape(fins, '#f2f4f6', bevel=0.008, gloss=0.5, shadow=0.2, outline=0.55, ow=mw(0.008, 0.004))
    wing = lpoly(f, [(L * 0.25, 0.025), (-L * 0.80, 0.03), (-L * 0.94, 0.11), (-L * 0.40, 0.11)])
    cv.shape(wing, '#16181c', bevel=0.008, gloss=0.3, shadow=0.3, outline=0.6, ow=mw(0.008, 0.004))
    cv.over('#e8ecf0', lpoly(f, [(L * 0.25, 0.025), (-L * 0.40, 0.11), (-L * 0.30, 0.11), (L * 0.18, 0.04)]) * 0.9)
    body = lpoly(f, [(L * 1.0, 0.015), (L * 0.80, -0.025), (L * 0.45, -0.042), (-L * 0.92, -0.042), (-L * 0.98, -0.01),
                     (-L * 0.92, 0.035), (L * 0.50, 0.035), (L * 0.85, 0.03)])
    cv.shape(body, '#f4f6f8', bevel=0.02, depth=1.2, gloss=0.7, shadow=0.3, outline=0.6, ow=mw(0.009, 0.004))
    lu, lv = local(0.47, 0.30, -9)
    cv.over('#121418', body * smooth(lv, 0.004, 0.012) * 0.95)
    cv.over('#1a2a40', lpoly(f, [(L * 0.80, -0.02), (L * 0.62, -0.032), (L * 0.55, -0.012), (L * 0.78, -0.008)]) * 0.95)
    flare(cv, *f(-L * 0.98, 0.0), 171, 0.05, 0.012, '#9fd8ff', strength=0.6)
    # the long curved window wall of the hub
    top = 0.06 + 0.28 * (XN - 0.5) ** 2
    bot = 0.66 + 0.10 * (XN - 0.5) ** 2
    winm = blur(((YN > top) & (YN < bot)).astype(np.float32), 0.002)
    wallm = 1 - winm
    cv.over(np.clip(vgrad('#24344c', '#3a4c66', 0.0, 0.3) * (YN < 0.4)[..., None] +
                    vgrad('#7a5432', '#2a1a10', 0.6, 1.0) * (YN >= 0.4)[..., None], 0, 1), wallm)
    cv.add('#ffb860', blur(rect(XMIN, 0.70, XMAX, 0.76), 0.03) * 0.25)
    mull = Z()
    for k in range(-4, 5):
        x = 0.5 + k * 0.24
        mull = union(mull, line([(x, 0.06 + 0.28 * (x - 0.5) ** 2), (x * 0.92 + 0.04, 0.66 + 0.10 * (x - 0.5) ** 2)], mw(0.018, 0.010)))
    sill = union(line([(x, 0.06 + 0.28 * (x - 0.5) ** 2) for x in np.linspace(XMIN - 0.1, XMAX + 0.1, 40)], mw(0.03, 0.016)),
                 line([(x, 0.66 + 0.10 * (x - 0.5) ** 2) for x in np.linspace(XMIN - 0.1, XMAX + 0.1, 40)], mw(0.035, 0.02)))
    cv.shape(union(mull, sill), '#5a6e88', bevel=0.006, gloss=0.5, shadow=0.2, outline=0.5, ow=mw(0.008, 0.004))
    # travellers floating toward the glass, bags in hand
    for (x, b, s, a, body, d) in ((0.22, 1.02, 0.40, 14, '#c86a3a', 1), (0.66, 0.98, 0.34, -10, '#3a6a9a', -1),
                                  (0.90, 1.08, 0.42, 8, '#7a4a8a', -1)):
        bagm = suitcase(x + d * s * 0.20, b - s * 0.40, s * 0.22)
        pfig(cv, x, b, s, d=d, body=body, skin='#d8a882', hair='#3a2418', arm=(150, 160), arm2=40, lean=0.2, ang=a,
             sh=0.2, extra=[(bagm, '#e8c070' if d > 0 else '#2a2a30')], rim='#ffd890')
    if WIDE:
        for (x, b, s, a) in ((-0.12, 1.04, 0.36, 18), (1.16, 1.0, 0.32, -14)):
            pfig(cv, x, b, s, body='#4a7a5a', arm=(160, 170), ang=a, sh=0.2, rim='#ffd890')
    return fin(cv, 'steel')


def clockface(cv, x, y, r, rim, face, hand, h1=300, h2=60, ticks=True):
    cv.shape(ell(x, y, r), rim, bevel=r * 0.3, depth=1.3, gloss=0.7, shadow=0.3, outline=0.55, ow=mw(0.008, 0.004))
    cv.shape(ell(x, y, r * 0.78), face, bevel=r * 0.12, depth=-0.6, gloss=0.2, shadow=0, outline=0.3, ow=mw(0.006, 0.003))
    if ticks:
        tm = Z()
        for k in range(12):
            a = math.radians(k * 30)
            tm = union(tm, line([(x + r * 0.58 * math.cos(a), y + r * 0.58 * math.sin(a)),
                                 (x + r * 0.70 * math.cos(a), y + r * 0.70 * math.sin(a))], mw(0.007, 0.003)))
        cv.over(hand, tm * 0.8)
    hm = union(line([(x, y), (x + r * 0.42 * math.cos(math.radians(h1)), y + r * 0.42 * math.sin(math.radians(h1)))], mw(0.014, 0.006)),
               line([(x, y), (x + r * 0.62 * math.cos(math.radians(h2)), y + r * 0.62 * math.sin(math.radians(h2)))], mw(0.010, 0.004)))
    cv.over(hand, hm)
    cv.over(hand, ell(x, y, r * 0.09))


@reg
def hz_time_frequency_exchange():
    cv = Canvas(9102)
    K.interior(cv, '#03061a', '#132256', 0.5, 0.5)
    cx, cy, R = 0.5, 0.5, 0.31
    styles = [('#d8dee6', '#f6f0e0', '#1a1a20'), ('#e0b850', '#10141c', '#f0d070'), ('#b87a40', '#f0e6cc', '#3a2010'),
              ('#c8d0da', '#1a3a6a', '#e8f0ff'), ('#e0b850', '#f8f4ea', '#2a2a30'), ('#9aa4b0', '#0e1a20', '#7fe8ff'),
              ('#d8dee6', '#e8e0f8', '#3a2a5a')]
    n = len(styles)
    pts = [(cx + R * math.cos(math.radians(-90 + 360 * i / n)), cy + R * math.sin(math.radians(-90 + 360 * i / n))) for i in range(n)]
    segs = []
    for i in range(n):
        segs.append((pts[i], pts[(i + 1) % n]))
        segs.append((pts[i], pts[(i + 2) % n]))
        segs.append((pts[i], (cx, cy)))
    lm = lines(segs, mw(0.008, 0.003))
    cv.glow(lm, '#3ad8ff', 0.012, 0.7)
    cv.add('#bff4ff', lm * 0.6)
    cv.glow(ell(cx, cy, 0.14), '#5ae8ff', 0.08, 0.9)
    X.atom(cv, cx, cy, 0.36, col='#7fe8ff', core='#ffffff')
    for i, (p, st) in enumerate(zip(pts, styles)):
        clockface(cv, p[0], p[1], 0.088, st[0], st[1], st[2], h1=200 + 47 * i, h2=310 + 83 * i)
        cv.glow(ell(p[0], p[1], 0.09), '#3ad8ff', 0.02, 0.25)
    return fin(cv, 'steel')


@reg_splash
def hz_underwriters_room():
    cv = Canvas(9103)
    if ICON:
        cv.fill(rgrad(0.5, 0.3, 0.8, '#5a2c16', '#1c0a06'))
        cv.mul(lines([((x, 0.0), (x, 0.56)) for x in (0.14, 0.38, 0.62, 0.86)], 0.008), 0.35)
        desk = poly([(XMIN - 0.1, 0.54), (XMAX + 0.1, 0.54), (XMAX + 0.1, 1.05), (XMIN - 0.1, 1.05)])
        n = noise(cv.rng, 22, 2)
        cv.shape(desk, np.clip(vgrad('#7a3a1c', '#3a160a', 0.54, 1.0) * (0.85 + 0.3 * n[..., None]), 0, 1), bevel=0.01, shadow=0.3, outline=0.6)
        # bell stand (the underwriters' bell) on the right
        st = union(rect(0.70, 0.14, 0.73, 0.62), rect(0.90, 0.14, 0.93, 0.62), rrect(0.67, 0.11, 0.96, 0.16, 0.01))
        cv.shape(st, '#4a2010', bevel=0.012, gloss=0.4, shadow=0.35, outline=0.6)
        cv.shape(rect(0.81, 0.15, 0.82, 0.20), '#2a1a10', bevel=0, shadow=0, outline=0.4)
        bm = bell_mask(0.815, 0.18, 0.28)
        cv.shape(bm, agrad('#ffe8a0', '#8a5a14', 30), bevel=0.04, depth=1.4, gloss=0.9, shadow=0.35, outline=0.6)
        # the ledger
        cover = poly([(0.03, 0.60), (0.40, 0.555), (0.76, 0.60), (0.80, 0.95), (0.40, 0.92), (0.0, 0.96)])
        cv.shape(cover, '#5a1c10', bevel=0.012, gloss=0.3, shadow=0.45, outline=0.6)
        lp = poly([(0.06, 0.61), (0.39, 0.57), (0.40, 0.90), (0.04, 0.93)])
        rp = poly([(0.41, 0.57), (0.73, 0.61), (0.77, 0.92), (0.40, 0.90)])
        for pm, g in ((lp, hgrad('#f4ead0', '#cdbb90', 0.04, 0.40)), (rp, hgrad('#c8b68a', '#f6eed8', 0.40, 0.77))):
            cv.shape(pm, g, bevel=0.02, depth=0.7, gloss=0.1, shadow=0.1, outline=0.5)
        ink = '#3a2410'
        hab = union(ring(0.22, 0.74, 0.12, 0.075, mw(0.018, 0.008)), ell(0.22, 0.74, 0.025, 0.018),
                    lines([((0.22, 0.74), (0.22 + 0.12 * math.cos(a), 0.74 + 0.075 * math.sin(a))) for a in np.linspace(0, 6.28, 6, endpoint=False) + 0.5],
                          mw(0.010, 0.004)))
        cv.over(ink, hab * 0.85)
        sig = []
        for k in range(5):
            y = 0.66 + k * 0.05
            x0 = 0.47 + 0.004 * k
            sig.append(tuple((x0 + 0.24 * t, y + 0.012 * math.sin(t * 25 + k * 2) - 0.01 * t) for t in np.linspace(0, 1, 20)))
        cv.over('#2a2a6a', lines(sig, mw(0.010, 0.004)) * 0.85)
        cv.mul(rect(0.395, 0.57, 0.415, 0.91), 0.4)
        return fin(cv, 'silver', 'silver')
    # splash: the two-storey floor of the room
    cv.fill(vgrad('#3a1c0e', '#5a2e16', 0.0, 0.5))
    wtop = 0.02 + 0.05 * (XN - 0.5) ** 2
    wbot = 0.25 - 0.06 * (XN - 0.5) ** 2
    wm = blur(((YN > wtop) & (YN < wbot)).astype(np.float32), 0.002)
    win_space(cv, wm, '#02030a', '#0a1430', 60)
    K.planet(cv, 1.08, 0.24, 0.16, 'earth')
    dock = lines([((0.10, 0.25), (0.20, 0.13), (0.80, 0.13), (0.90, 0.25))], 0.012)
    cv.shape(dock, '#7a8a9a', bevel=0.003, shadow=0, outline=0.5, ow=0.004)
    for (x, y, s, a) in ((0.25, 0.10, 0.10, -8), (0.50, 0.08, 0.13, 4), (0.74, 0.11, 0.09, 10), (-0.12, 0.14, 0.11, -14), (1.12, 0.13, 0.10, 12)):
        X.freighter(cv, x, y, s, ang=a, hull='#dfe4ea', trim='#e0a030', engine='#9fe8ff')
    for (x, y) in ((0.36, 0.17), (0.62, 0.16), (0.05, 0.19), (0.97, 0.19)):
        glowdot(cv, x, y, 0.004, '#ffb050')
    mull = lines([((x, 0.0), (x, 0.27)) for x in np.arange(-0.2, 1.3, 0.18)], 0.008)
    cv.shape(mull * wm + union(line([(x, 0.02 + 0.05 * (x - 0.5) ** 2) for x in np.linspace(-0.3, 1.3, 30)], 0.012),
                                line([(x, 0.25 - 0.06 * (x - 0.5) ** 2) for x in np.linspace(-0.3, 1.3, 30)], 0.014)),
             '#5a3a20', bevel=0.004, gloss=0.4, shadow=0.2, outline=0.5, ow=0.004)
    # the great board of ships and hulls
    cv.shape(rect(-0.22, 0.28, 1.22, 0.40), '#101410', bevel=0.006, gloss=0.2, shadow=0.3, outline=0.6)
    bars = []
    for row in range(5):
        y = 0.295 + row * 0.021
        x = -0.2
        while x < 1.18:
            w = 0.05 + 0.12 * cv.rng.random()
            bars.append((x, y, x + w, y + 0.010))
            x += w + 0.03
    bm = rects(bars)
    cv.glow(bm, '#ffb040', 0.006, 0.5)
    cv.over('#ffc860', bm * 0.85)
    # gallery
    cv.over('#2a140a', rect(XMIN, 0.40, XMAX, 0.47))
    gm = union(rect(XMIN, 0.40, XMAX, 0.415), rect(XMIN, 0.455, XMAX, 0.47), lines([((x, 0.415), (x, 0.455)) for x in np.arange(-0.3, 1.3, 0.025)], 0.005))
    cv.shape(gm, '#8a5a30', bevel=0.003, gloss=0.4, shadow=0.2, outline=0.5, ow=0.004)
    for x in np.arange(-0.18, 1.2, 0.11):
        bust(cv, x + 0.03 * cv.rng.random(), 0.44, 0.10, body=['#2a2a3a', '#3a2a20', '#4a4a50'][int(x * 10) % 3], ol=0.4)
    cv.shape(rect(XMIN, 0.40, XMAX, 0.415), '#8a5a30', bevel=0.003, gloss=0.4, shadow=0, outline=0.5, ow=0.004)
    floor = rect(XMIN - 0.1, 0.47, XMAX + 0.1, 1.05)
    cv.over(vgrad('#6a3a1c', '#2a1408', 0.47, 1.0), floor)
    cv.add('#ffc070', blur(rect(-0.1, 0.47, 1.1, 0.52), 0.03) * 0.3)
    # the bell rostrum
    rx = 0.5
    cv.shape(union(rect(rx - 0.10, 0.30, rx - 0.085, 0.70), rect(rx + 0.085, 0.30, rx + 0.10, 0.70)), '#5a2a12', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.6)
    cv.shape(poly([(rx - 0.14, 0.30), (rx, 0.24), (rx + 0.14, 0.30), (rx + 0.12, 0.32), (rx - 0.12, 0.32)]), '#6a3418', bevel=0.008, gloss=0.4, shadow=0.3, outline=0.6)
    cv.shape(bell_mask(rx, 0.32, 0.17), agrad('#ffe8a0', '#8a5a14', 30), bevel=0.02, depth=1.4, gloss=0.9, shadow=0.3, outline=0.6)
    cv.shape(rrect(rx - 0.12, 0.64, rx + 0.12, 0.74, 0.01), '#6a3418', bevel=0.01, gloss=0.4, shadow=0.35, outline=0.6)
    # rows of desks with underwriters signing slips
    for (y, s, n, x0, x1) in ((0.58, 0.16, 9, -0.20, 1.20), (0.74, 0.22, 7, -0.24, 1.24), (0.95, 0.30, 5, -0.26, 1.26)):
        xs = np.linspace(x0, x1, n)
        for i, x in enumerate(xs):
            if abs(x - rx) < 0.16 and y < 0.8:
                continue
            bust(cv, x - s * 0.12, y - s * 0.12, s * 0.9, body=['#2a2a3a', '#3a3a44', '#4a2a20', '#2a3a3a'][i % 4],
                 skin=['#d8a882', '#a8744a', '#e8c0a0', '#6a4a30'][i % 4], hair=['#2a1a10', '#b8b0a8', '#1a1010'][i % 3], ol=0.45)
            cv.shape(rect(x - s * 0.40, y - s * 0.16, x + s * 0.40, y + s * 0.06), '#6a3418', bevel=0.006, gloss=0.4, shadow=0.35, outline=0.6)
            cv.shape(rect(x - s * 0.40, y - s * 0.18, x + s * 0.40, y - s * 0.15), '#9a5a2a', bevel=0.003, gloss=0.5, shadow=0, outline=0.4, ow=0.003)
            cv.shape(rot(rect(x - s * 0.12, y - s * 0.20, x + s * 0.10, y - s * 0.17), 8, x, y), '#f4ecd8', bevel=0.002, shadow=0.1, outline=0.3, ow=0.003)
    return fin(cv, 'silver', 'silver')


@reg
def hz_automated_bonded_store():
    cv = Canvas(9104)
    cv.fill(vgrad('#07090d', '#1a2028'))
    vx, vy = 0.5, 0.40

    def P(x, y, s):
        return (vx + (x - vx) * s, vy + (y - vy) * s)
    fl = poly([P(-0.2, 1.0, 1), P(1.2, 1.0, 1), P(1.2, 1.0, 0.3), P(-0.2, 1.0, 0.3)])
    cv.over(vgrad('#14181e', '#2a3038', 0.5, 1.0), fl)
    rails = lines([(P(x, 1.0, 1.0), P(x, 1.0, 0.25)) for x in (0.36, 0.44, 0.56, 0.64)], mw(0.012, 0.005))
    cv.over('#4a5662', rails * 0.8)
    cols = ['#3a4450', '#4a3a30', '#2e3c44', '#44403a', '#384650']
    for side in (-1, 1):
        xn = 0.5 + side * 0.60
        for j, (y0, y1) in enumerate(((0.62, 0.95), (0.30, 0.62), (-0.02, 0.30))):
            segs = [1.0, 0.78, 0.62, 0.50, 0.41, 0.34]
            for k in range(len(segs) - 1):
                sa, sb = segs[k], segs[k + 1]
                q = [P(xn, y0, sa), P(xn, y1, sa), P(xn, y1, sb), P(xn, y0, sb)]
                c = cols[(j * 2 + k + (side > 0)) % len(cols)]
                cv.shape(poly(q), mix(c, '#07090d', 0.6 * (1 - sb)), bevel=0.006, gloss=0.25, shadow=0, outline=0.6, ow=mw(0.008, 0.004))
                rib = lines([(P(xn, y0 + (y1 - y0) * t, sa), P(xn, y0 + (y1 - y0) * t, sb)) for t in (0.2, 0.5, 0.8)], mw(0.006, 0.003))
                cv.mul(rib * poly(q), 0.35)
            lx, ly = P(xn, y0 + 0.03, 0.78)
            glowdot(cv, lx, ly, mw(0.008, 0.004), '#ffa020', g=4, strength=0.8)
    # gantry beam with hazard stripes
    gb = rect(XMIN, 0.10, XMAX, 0.17)
    st = (np.sin((XN + YN) * 60) > 0).astype(np.float32)
    cv.shape(gb, full3('#2a2a2a') * (1 - st[..., None]) + C('#e0a020') * st[..., None], bevel=0.01, gloss=0.4, shadow=0.4, outline=0.6)
    cv.shape(rrect(0.40, 0.15, 0.60, 0.23, 0.01), '#5a646e', bevel=0.012, gloss=0.5, shadow=0.3, outline=0.6)
    cv.shape(lines([((0.44, 0.23), (0.40, 0.31)), ((0.56, 0.23), (0.60, 0.31))], mw(0.012, 0.005)), '#9aa4ae', bevel=0, shadow=0, outline=0.4)
    # the lifted container, door end towards us, with its glowing customs seal
    cm = rect(0.30, 0.30, 0.70, 0.60)
    cv.shape(cm, '#4a5866', bevel=0.02, gloss=0.4, shadow=0.45, outline=0.65)
    bars = rects([(x - 0.008, 0.33, x + 0.008, 0.57) for x in (0.37, 0.45, 0.55, 0.63)])
    cv.shape(bars, '#7a8894', bevel=0.004, gloss=0.6, shadow=0.2, outline=0.4, ow=mw(0.006, 0.003))
    cv.mul(rect(0.497, 0.31, 0.503, 0.59), 0.6)
    cv.glow(ell(0.5, 0.45, 0.07), '#ffa020', 0.06, 0.9)
    cv.shape(ell(0.5, 0.45, 0.065), '#ffb030', bevel=0.02, gloss=0.6, shadow=0, outline=0.5)
    cv.over('#5a2a00', union(ring(0.5, 0.45, 0.040, 0.040, mw(0.012, 0.005)), regpoly(0.5, 0.45, 0.018, 6)))
    for x in (0.12, 0.88):
        glowdot(cv, x, 0.135, mw(0.016, 0.008), '#ff8a20', g=3, strength=1.0)
    return fin(cv, 'steel')


@reg
def hz_magsail_freight_office():
    cv = Canvas(9105)
    cv.fill(vgrad('#6a727c', '#3a4048'))
    wm = rrect(0.10, 0.07, 0.90, 0.54, 0.08)
    win_space(cv, wm, '#06041a', '#1a0e40', 60)
    rx, ry, rcx, rcy = 0.27, 0.10, 0.60, 0.25
    pod = (0.30, 0.43)
    tp = [(rcx + rx * math.cos(a), rcy + ry * math.sin(a)) for a in (math.radians(160), math.radians(210), math.radians(20), math.radians(100))]
    tl = lines([(p, pod) for p in tp], mw(0.006, 0.0025))
    cv.add('#c8b8ff', tl * wm * 0.6)
    rm = rot(ring(rcx, rcy, rx, ry, mw(0.016, 0.007)), 8, rcx, rcy)
    cv.glow(rm * wm, '#a070ff', 0.04, 1.0)
    cv.glow(rot(ell(rcx, rcy, rx, ry), 8, rcx, rcy) * wm, '#6a40d0', 0.03, 0.25)
    cv.add('#e8dcff', rm * wm * 0.9)
    cv.shape(rot(rrect(pod[0] - 0.05, pod[1] - 0.025, pod[0] + 0.05, pod[1] + 0.025, 0.02), 25, *pod) * wm, '#e8e4dc', bevel=0.01, gloss=0.6, shadow=0, outline=0.5)
    cv.shape(sub(rrect(0.08, 0.05, 0.92, 0.56, 0.09), wm), '#8a929c', bevel=0.02, gloss=0.6, shadow=0.35, outline=0.6)
    # counter and the bill of lading
    top = poly([(XMIN - 0.1, 0.60), (XMAX + 0.1, 0.60), (XMAX + 0.1, 0.78), (XMIN - 0.1, 0.78)])
    cv.shape(top, vgrad('#9aa0a8', '#6a7078', 0.6, 0.78), bevel=0.01, gloss=0.4, shadow=0.4, outline=0.6)
    cv.shape(rect(XMIN - 0.1, 0.78, XMAX + 0.1, 1.05), '#2e3238', bevel=0.01, gloss=0.2, shadow=0, outline=0.6)
    paper = poly([(0.22, 0.615), (0.70, 0.595), (0.80, 0.765), (0.16, 0.79)])
    cv.shape(paper, '#fbfaf4', bevel=0.008, gloss=0.2, shadow=0.45, outline=0.55)
    tl2 = []
    for k in range(5):
        t = 0.15 + k * 0.15
        a = (0.22 + (0.16 - 0.22) * t + 0.05, 0.615 + (0.79 - 0.615) * t)
        b = (0.70 + (0.80 - 0.70) * t - 0.20 - (0.08 if k == 4 else 0), 0.595 + (0.765 - 0.595) * t)
        tl2.append((a, b))
    cv.over('#5a5a6a', lines(tl2, mw(0.010, 0.004)) * 0.6)
    stamp = rot(ring(0.64, 0.70, 0.06, 0.035, mw(0.014, 0.006)), 8, 0.64, 0.70)
    cv.over('#7a3ad0', union(stamp, rot(ell(0.64, 0.70, 0.02, 0.012), 8, 0.64, 0.70)) * 0.85)
    pen = line([(0.84, 0.70), (0.66, 0.79)], mw(0.022, 0.012))
    cv.shape(pen, '#2a2a34', bevel=0.006, gloss=0.7, shadow=0.35, outline=0.5)
    return fin(cv, 'steel')


@reg
def hz_beamed_charging_quay():
    cv = Canvas(9106)
    K.space(cv, '#03060e', nstars=55)
    K.limb(cv, 'moon', y=0.80, r=1.1, cx=0.40)
    # the beam from a distant emitter
    bmsk = poly([(1.08, -0.08), (1.18, -0.02), (0.75, 0.47), (0.58, 0.46)], soft=2.0)
    cv.glow(bmsk, '#30e0d0', 0.04, 0.5)
    cv.add('#a8fff4', blur(bmsk, 0.01) * 0.55)
    # quay arm (truss) from the left
    y0, y1 = 0.50, 0.57
    xs = np.linspace(XMIN - 0.05, 0.40, 12)
    segs = [tuple((x, y0) for x in xs), tuple((x, y1) for x in xs)]
    for i in range(len(xs) - 1):
        segs.append(((xs[i], y1 if i % 2 else y0), (xs[i + 1], y0 if i % 2 else y1)))
    cv.shape(lines(segs, mw(0.014, 0.006)), '#aeb8c4', bevel=0.004, gloss=0.5, shadow=0.35, outline=0.55)
    cv.shape(rrect(0.36, 0.46, 0.46, 0.62, 0.01), '#7a8692', bevel=0.012, gloss=0.5, shadow=0.35, outline=0.6)
    # power meter on the arm
    mtr = rrect(0.21, 0.24, 0.31, 0.48, 0.012)
    cv.shape(mtr, '#1a2228', bevel=0.01, gloss=0.4, shadow=0.35, outline=0.6)
    cv.shape(rect(0.25, 0.48, 0.27, 0.51), '#7a8692', bevel=0, shadow=0, outline=0.4)
    for k in range(5):
        y = 0.445 - k * 0.042
        m = rect(0.228, y - 0.028, 0.292, y)
        if k < 4:
            cv.glow(m, '#40ffb0', 0.012, 0.6)
            cv.over(mix('#40ffb0', '#d0ff60', k / 4.0), m)
        else:
            cv.over('#24343a', m)
    # the craft, its receiving panel lit by the beam
    f = T(0.66, 0.56, 4)
    hull = lpoly(f, [(-0.20, -0.07), (0.14, -0.07), (0.22, -0.03), (0.24, 0.0), (0.22, 0.04), (0.14, 0.075), (-0.20, 0.075)])
    cv.shape(hull, '#f2f4f6', bevel=0.03, depth=1.3, gloss=0.6, shadow=0.35, outline=0.6)
    cv.shape(lpoly(f, [(-0.26, -0.05), (-0.20, -0.06), (-0.20, 0.065), (-0.26, 0.055)]), '#5a6470', bevel=0.008, gloss=0.4, shadow=0, outline=0.5)
    cv.over('#1a2a3a', lpoly(f, [(0.12, -0.055), (0.18, -0.045), (0.20, -0.02), (0.13, -0.02)]) * 0.9)
    pan = lpoly(f, [(-0.14, -0.115), (0.08, -0.115), (0.08, -0.075), (-0.14, -0.075)])
    cv.shape(pan, '#1f3a5a', bevel=0.006, gloss=0.6, shadow=0.2, outline=0.55)
    cv.add('#60fff0', pan * 0.55)
    cv.glow(pan, '#30e0d0', 0.03, 0.9)
    return fin(cv, 'steel')


@reg
def hz_carbon_wharf():
    cv = Canvas(9107)
    K.space(cv, '#04060e', nstars=45)
    K.planet(cv, 0.83, 0.17, 0.15, 'earth')
    f = T(0.30, 0.36, -4)
    flare(cv, *f(-0.40, 0.0), 184, 0.10, 0.02, '#9fd8ff', strength=0.5)
    cv.shape(lpoly(f, [(-0.42, -0.05), (-0.36, -0.06), (-0.36, 0.06), (-0.42, 0.05)]), '#4a525c', bevel=0.008, gloss=0.4, shadow=0.2, outline=0.55)
    hull = lpoly(f, [(-0.36, -0.08), (0.20, -0.08), (0.32, -0.035), (0.35, 0.0), (0.32, 0.04), (0.20, 0.08), (-0.36, 0.08)])
    cv.shape(hull, '#eef1f4', bevel=0.025, depth=1.3, gloss=0.6, shadow=0.35, outline=0.6)
    cv.mul(lines([(f(u, -0.075), f(u, 0.075)) for u in (-0.24, -0.12, 0.0, 0.12)], mw(0.008, 0.003)) * hull, 0.35)
    cv.over('#3aa83a', lpoly(f, [(-0.36, 0.035), (0.18, 0.035), (0.18, 0.05), (-0.36, 0.05)]) * hull * 0.9)
    cv.over('#1a2a3a', lpoly(f, [(0.22, -0.055), (0.29, -0.03), (0.29, -0.005), (0.22, -0.02)]) * 0.9)
    deck = poly([(XMIN - 0.1, 0.60), (XMAX + 0.1, 0.56), (XMAX + 0.1, 1.05), (XMIN - 0.1, 1.05)])
    cv.shape(deck, vgrad('#8a929c', '#4a525c', 0.56, 1.0), bevel=0.012, gloss=0.3, shadow=0.4, outline=0.6)
    cv.mul(lines([((x, 0.58), (x - 0.1, 1.05)) for x in np.arange(-0.3, 1.4, 0.16)], mw(0.006, 0.003)), 0.3)
    # two black pressure tanks on a cradle
    for (cy, cx, L, R) in ((0.47, 0.70, 0.40, 0.075), (0.62, 0.66, 0.50, 0.10)):
        cv.shape(rects([(cx - L * 0.35, cy + R * 0.6, cx - L * 0.25, cy + R * 1.4), (cx + L * 0.25, cy + R * 0.6, cx + L * 0.35, cy + R * 1.4)]),
                 '#5a626c', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.5)
        drum(cv, cx, cy, R, L, R * 0.45, 0, '#2c2e32', capcol='#3a3d42', spec=0.6)
    lf = union(X.leaf(0.60, 0.585, 0.12, ang=-55), X.leaf(0.715, 0.575, 0.10, ang=-125))
    stem = line([(0.66, 0.70), (0.66, 0.62), (0.655, 0.585)], mw(0.016, 0.007))
    cv.shape(union(lf, stem), '#5ad04a', bevel=0.012, gloss=0.5, shadow=0.15, outline=0.45)
    # sacks of carbonate
    for (x, y, r) in ((0.14, 0.86, 0.12), (0.34, 0.88, 0.12), (0.24, 0.74, 0.11), (0.06, 0.70, 0.09), (0.44, 0.76, 0.09)):
        m = lumpy(x, y, r, int(x * 100), k=0.12, sx=1.15)
        cv.shape(m, '#26282c', bevel=r * 0.6, depth=1.3, gloss=0.35, shadow=0.35, outline=0.6)
        cv.shape(rect(x - 0.02, y - r * 0.95, x + 0.02, y - r * 0.75), '#f0f0e8', bevel=0.003, shadow=0, outline=0.4, ow=mw(0.006, 0.003))
    return fin(cv, 'steel')


@reg
def hz_spacefarers_rest():
    cv = Canvas(9108)
    K.space(cv, '#081638', neb='#0e2050', nstars=60)
    crescent(cv, 0.86, 0.14, 0.10, base='#9a9a96', lit='#f0f0ea', dx=-0.6, dy=-0.3)
    X.freighter(cv, 0.26, 0.82, 0.42, ang=12, hull='#d8dee6', trim='#e0a030', engine='#9fe8ff')
    a, b = (0.27, 0.30), (0.73, 0.64)
    cx, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    cv.add('#c8d4ff', ring(cx, cy, 0.34, 0.34, mw(0.008, 0.003)) * 0.25)
    for ang0 in (40, 220):
        am = arc(cx, cy, 0.40, 0.40, ang0, ang0 + 40, mw(0.012, 0.005))
        tip = math.radians(ang0 + 40)
        tx, ty = cx + 0.40 * math.cos(tip), cy + 0.40 * math.sin(tip)
        dxx, dyy = -math.sin(tip), math.cos(tip)
        head = poly([(tx + dxx * 0.03, ty + dyy * 0.03), (tx - dyy * 0.025, ty + dxx * 0.025), (tx + dyy * 0.025, ty - dxx * 0.025)])
        cv.add('#e8eeff', union(am, head) * 0.55)
    tm = line([a, b], mw(0.012, 0.004))
    cv.glow(tm, '#e8f0ff', 0.01, 0.5)
    cv.shape(tm, '#e8eef4', bevel=0.003, gloss=0.8, shadow=0, outline=0.4)
    ang = -math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    for (p, s) in ((a, 1.0), (b, 1.0)):
        d = drum(cv, p[0], p[1], 0.075 * s, 0.20 * s, 0.03, ang + 90, '#2c3e72', capcol='#3a4e86', spec=0.5)
        for t in (0.3, 0.55, 0.8):
            wmk = d['strip'](t - 0.06, t + 0.04) * (np.abs(d['ly'] - p[1]) < 0.035)
            cv.glow(wmk, '#ffc850', 0.015, 0.9)
            cv.over('#ffe08a', wmk)
    return fin(cv, 'steel')


@reg
def hz_hull_ferry_terminal():
    cv = Canvas(9109)
    K.space(cv, '#061036', neb='#0c2a6a', nstars=55)
    cx, cy, rx, ry = 0.64, 0.42, 0.27, 0.31
    far = (cx + 0.55, cy - 0.40)
    body = poly([(cx - rx * 0.2, cy - ry), (far[0], far[1] - ry * 0.7), (far[0] + 0.1, far[1] + ry * 0.7), (cx + rx * 0.4, cy + ry * 0.95)])
    cv.shape(body, hgrad('#c8d0dc', '#3a4458', cx, far[0]), bevel=0.02, gloss=0.4, shadow=0.3, outline=0.6)
    cv.over('#ffe0a0', poly([(cx + 0.05, cy - ry * 0.8), (far[0], far[1] - ry * 0.45), (far[0], far[1] - ry * 0.3), (cx + 0.05, cy - ry * 0.55)]) * body * 0.7)
    cap = ell(cx, cy, rx, ry)
    cv.shape(cap, rgrad(cx - 0.08, cy - 0.1, 0.4, '#f0f4f8', '#8a96a8'), bevel=0.03, depth=1.3, gloss=0.5, shadow=0.35, outline=0.6)
    for k in (0.78, 0.55):
        cv.mul(ring(cx, cy, rx * k, ry * k, mw(0.010, 0.004)), 0.4)
    cv.shape(ell(cx, cy, rx * 0.30, ry * 0.30), '#1a2236', bevel=0.02, depth=-1.2, gloss=0.3, shadow=0, outline=0.6)
    for i in range(10):
        a = math.radians(36 * i)
        glowdot(cv, cx + rx * 0.30 * math.cos(a), cy + ry * 0.30 * math.sin(a), mw(0.008, 0.004), '#9fe8ff', g=2.5, strength=0.7)
    for a0 in (200, 20):
        am = arc(cx, cy, rx * 1.12, ry * 1.12, a0, a0 + 50, mw(0.014, 0.006))
        tip = math.radians(a0 + 50)
        tx, ty = cx + rx * 1.12 * math.cos(tip), cy + ry * 1.12 * math.sin(tip)
        dxx, dyy = -math.sin(tip), math.cos(tip)
        head = poly([(tx + dxx * 0.035, ty + dyy * 0.035), (tx - dyy * 0.03, ty + dxx * 0.03), (tx + dyy * 0.03, ty - dxx * 0.03)])
        cv.add('#d8e8ff', union(am, head) * 0.7)
    # beacon lane
    for i, t in enumerate(np.linspace(0.0, 1.0, 7)):
        x, y = 0.30 + (cx - 0.12 - 0.30) * t, 0.68 + (cy + 0.08 - 0.68) * t
        glowdot(cv, x, y, mw(0.011, 0.005), '#ffffff', g=3, strength=0.9)
    # the yellow ferry
    f = T(0.22, 0.75, 32)
    fb = lpoly(f, [(-0.14, -0.07), (0.08, -0.07), (0.14, -0.04), (0.15, 0.0), (0.14, 0.04), (0.08, 0.07), (-0.14, 0.07)])
    flare(cv, *f(-0.15, 0), 180 - 32 + 0, 0.08, 0.02, '#9fd8ff', strength=0.6)
    cv.shape(fb, '#f4c430', bevel=0.03, depth=1.3, gloss=0.6, shadow=0.35, outline=0.6)
    cv.over('#1a2a3a', lpoly(f, [(0.06, -0.05), (0.12, -0.03), (0.12, 0.02), (0.06, 0.0)]) * 0.9)
    cv.over('#2a2a2a', lpoly(f, [(-0.10, 0.03), (0.04, 0.03), (0.04, 0.045), (-0.10, 0.045)]) * 0.7)
    return fin(cv, 'steel')


@reg
def hz_orbital_use_fee_office():
    cv = Canvas(9110)
    K.space(cv, '#040a1c', nstars=50)
    K.limb(cv, 'earth', y=0.80, r=1.1, cx=0.6)
    cx, cy, rx, ry = 0.56, 0.46, 0.20, 0.30
    back = sub(ell(cx, cy, rx + 0.04, ry + 0.04), ell(cx, cy, rx - 0.04, ry - 0.04)) * (XN > cx)
    front = sub(ell(cx, cy, rx + 0.04, ry + 0.04), ell(cx, cy, rx - 0.04, ry - 0.04)) * (XN <= cx)
    cv.shape(back, '#3a5272', bevel=0.02, gloss=0.4, shadow=0.2, outline=0.6)
    # queue of satellites passing through the gate
    for (x, y, s) in ((0.12, 0.70, 0.030), (0.27, 0.61, 0.032), (0.43, 0.52, 0.034)):
        sat_small(cv, x, y, s, ang=25)
    cv.glow(ell(cx, cy, rx - 0.04, ry - 0.04), '#ffb040', 0.03, 0.15)
    cv.shape(front, '#7a9ac0', bevel=0.025, depth=1.3, gloss=0.6, shadow=0.3, outline=0.6)
    for i in range(14):
        a = math.radians(i * 360 / 14)
        glowdot(cv, cx + (rx) * math.cos(a), cy + ry * math.sin(a), mw(0.009, 0.004), '#ffb030', g=2.5, strength=0.9)
    sat_small(cv, 0.70, 0.36, 0.030, ang=25)
    # the coin of the fee, and debris crossed out
    cv.shape(ell(0.82, 0.18, 0.085), agrad('#ffe890', '#b07a18', 40), bevel=0.03, depth=1.3, gloss=0.8, shadow=0.35, outline=0.6)
    cv.mul(ring(0.82, 0.18, 0.058, 0.058, mw(0.010, 0.004)), 0.35)
    cv.over('#8a5a10', regpoly(0.82, 0.18, 0.025, 4, math.pi / 4))
    dm = lumpy(0.17, 0.20, 0.05, 7, k=0.35, sx=1.3)
    cv.shape(dm, '#8a8078', bevel=0.012, gloss=0.3, shadow=0.2, outline=0.55)
    no = union(ring(0.17, 0.20, 0.085, 0.085, mw(0.020, 0.008)), rot(rect(0.09, 0.19, 0.25, 0.21), 45, 0.17, 0.20))
    cv.shape(no, '#e8402a', bevel=0.006, gloss=0.5, shadow=0.2, outline=0.5)
    return fin(cv, 'steel')


@reg
def hz_orbital_assay_office():
    cv = Canvas(9111)
    cv.fill(rgrad(0.4, 0.5, 0.9, '#2a1e16', '#08060a'))
    stars_in(cv, np.ones((H, W), np.float32), 30, bright=0.6)
    rk = lumpy(0.74, 0.30, 0.26, 11, k=0.22, sx=1.1)
    n = noise(cv.rng, 10, 3)
    cv.shape(rk, np.clip(full3('#5a3e2a') * (0.7 + 0.6 * n[..., None]), 0, 1), bevel=0.06, depth=1.2, gloss=0.15, shadow=0, outline=0.5)
    cv.add('#e8b880', np.clip(rk - shift(rk, 0.02, 0.025), 0, 1) * 0.6)
    cv.mul(rk * np.clip((n - 0.55) * 4, 0, 1), 0.35)
    # balance: post, tilted beam, two pans
    px, ty = 0.42, 0.30
    brass = agrad('#ffe39a', '#a8741c', 40)
    cv.shape(union(rect(px - 0.018, ty, px + 0.018, 0.86), rrect(px - 0.16, 0.85, px + 0.16, 0.91, 0.02)), brass, bevel=0.012, gloss=0.6, shadow=0.35, outline=0.6)
    tilt = 8
    a = math.radians(tilt)
    L = 0.30
    pl = (px - L * math.cos(a), ty + L * math.sin(a))
    pr = (px + L * math.cos(a), ty - L * math.sin(a))
    cv.shape(line([pl, pr], mw(0.024, 0.012)), brass, bevel=0.008, gloss=0.7, shadow=0.3, outline=0.6)
    cv.shape(ell(px, ty, 0.03), brass, bevel=0.012, gloss=0.8, shadow=0, outline=0.5)
    for (p, drop) in ((pl, 0.30), (pr, 0.22)):
        by = p[1] + drop
        cv.shape(lines([(p, (p[0] - 0.09, by)), (p, (p[0] + 0.09, by))], mw(0.008, 0.003)), '#c8a050', bevel=0, shadow=0, outline=0.35, ow=0.005)
        cv.shape(ell(p[0], by, 0.12, 0.045) * band(by - 0.005, 2), brass, bevel=0.015, gloss=0.6, shadow=0.3, outline=0.6)
        if p is pl:
            ing = poly([(p[0] - 0.09, by - 0.002), (p[0] + 0.09, by - 0.002), (p[0] + 0.06, by - 0.07), (p[0] - 0.06, by - 0.07)])
            cv.shape(ing, agrad('#ffffff', '#6a7480', 35), bevel=0.016, depth=1.2, gloss=0.9, shadow=0.3, outline=0.6)
            glint(cv, p[0] - 0.03, by - 0.06, 0.05)
        else:
            for (dx, h) in ((-0.04, 0.05), (0.03, 0.035)):
                cv.shape(rrect(p[0] + dx - 0.022, by - h, p[0] + dx + 0.022, by, 0.008), brass, bevel=0.01, gloss=0.7, shadow=0.2, outline=0.5)
    # the hallmark: a stamped steel plate with its mark
    pm = rrect(0.66, 0.70, 0.90, 0.88, 0.02)
    cv.shape(pm, '#b8c2cc', bevel=0.015, gloss=0.6, shadow=0.35, outline=0.6)
    sh = poly([(0.72, 0.735), (0.84, 0.735), (0.84, 0.79), (0.78, 0.845), (0.72, 0.79)])
    cv.shape(sh, '#9aa4ae', bevel=0.01, depth=-1.3, gloss=0.3, shadow=0, outline=0.4)
    cv.shape(star(0.78, 0.785, 0.035, 5, 0.45), '#d8e0e8', bevel=0.006, depth=-1.0, gloss=0.5, shadow=0, outline=0.3)
    return fin(cv, 'steel')


@reg_splash
def hz_register_of_space_vessels():
    cv = Canvas(9112)
    if ICON:
        K.interior(cv, '#0a120c', '#2a3e2c', 0.55, 0.45)
        cov = [(0.28, 0.13), (0.76, 0.09), (0.81, 0.68), (0.31, 0.74)]
        off = (0.06, 0.06)
        bk = [(x + off[0], y + off[1]) for (x, y) in cov]
        cv.shape(poly(bk), '#163a22', bevel=0.012, gloss=0.3, shadow=0.45, outline=0.6)
        pages = poly([cov[1], bk[1], bk[2], bk[3], cov[3], cov[2]])
        cv.shape(pages, '#efe4c4', bevel=0.006, gloss=0.2, shadow=0, outline=0.5)
        pl = lines([((cov[1][0] + off[0] * t, cov[1][1] + off[1] * t), (cov[2][0] + off[0] * t, cov[2][1] + off[1] * t)) for t in (0.3, 0.6)] +
                   [((cov[2][0] + off[0] * t, cov[2][1] + off[1] * t), (cov[3][0] + off[0] * t, cov[3][1] + off[1] * t)) for t in (0.3, 0.6)], mw(0.005, 0.002))
        cv.mul(pl * pages, 0.3)
        cm = poly(cov)
        n = noise(cv.rng, 30, 2)
        cv.shape(cm, np.clip(agrad('#3a7a4a', '#14361e', 50) * (0.9 + 0.2 * n[..., None]), 0, 1), bevel=0.025, gloss=0.35, shadow=0.2, outline=0.6)
        cv.shape(rect(0.28, 0.13, 0.33, 0.74) * cm, '#1a3a22', bevel=0.01, gloss=0.4, shadow=0, outline=0)
        gold = agrad('#fff0a0', '#b8861c', 40)
        bord = sub(poly([(0.37, 0.18), (0.72, 0.15), (0.76, 0.63), (0.40, 0.68)]), poly([(0.395, 0.20), (0.70, 0.175), (0.735, 0.61), (0.42, 0.655)]))
        cv.shape(bord, gold, bevel=0.004, gloss=0.6, shadow=0, outline=0.3, ow=mw(0.005, 0.003))
        rx_, ry_ = 0.565, 0.40
        orb_ = rot(ring(rx_, ry_ + 0.03, 0.15, 0.05, mw(0.016, 0.007)), 18, rx_, ry_ + 0.03)
        cv.shape(orb_ * (YN < ry_ + 0.03), gold, bevel=0.004, gloss=0.6, shadow=0, outline=0.3)
        ship = union(ell(rx_, ry_, 0.045, 0.15), poly([(rx_ - 0.04, ry_ + 0.04), (rx_ - 0.10, ry_ + 0.17), (rx_ - 0.035, ry_ + 0.13)]),
                     poly([(rx_ + 0.04, ry_ + 0.04), (rx_ + 0.10, ry_ + 0.17), (rx_ + 0.035, ry_ + 0.13)]), rect(rx_ - 0.012, ry_ + 0.12, rx_ + 0.012, ry_ + 0.17))
        ship = rot(ship, -6, rx_, ry_)
        cv.shape(ship, gold, bevel=0.012, depth=1.4, gloss=0.8, shadow=0.15, outline=0.45)
        cv.shape(ell(rx_ + 0.004, ry_ - 0.04, 0.018), '#1a4a2a', bevel=0.006, depth=-1.0, gloss=0.4, shadow=0, outline=0.3)
        cv.shape(orb_ * (YN >= ry_ + 0.03), gold, bevel=0.004, gloss=0.6, shadow=0.1, outline=0.3)
        cv.shape(line([(0.44, 0.72), (0.40, 0.80), (0.43, 0.84)], mw(0.03, 0.014)), '#b8202a', bevel=0.008, gloss=0.4, shadow=0.3, outline=0.5)
        cv.shape(line([(0.48, 0.71), (0.50, 0.80), (0.46, 0.84)], mw(0.03, 0.014)), '#a01820', bevel=0.008, gloss=0.4, shadow=0.3, outline=0.5)
        sm = lumpy(0.45, 0.83, 0.075, 4, k=0.08)
        cv.shape(sm, '#c8202a', bevel=0.03, depth=1.4, gloss=0.6, shadow=0.4, outline=0.6)
        cv.shape(ell(0.45, 0.83, 0.042), '#a01418', bevel=0.012, depth=-1.0, gloss=0.4, shadow=0, outline=0.3)
        cv.shape(star(0.45, 0.83, 0.03, 6, 0.5), '#d8343a', bevel=0.005, gloss=0.5, shadow=0, outline=0.3)
        return fin(cv, 'silver', 'silver')
    # splash: the hall of archives; its floor runs away and then climbs up into the sky (the inside of the ring)
    cv.fill(vgrad('#120a04', '#2e1a0c', 0.0, 0.7))
    kink = 0.62

    def Wd(t):
        return 0.10 + 0.72 * (1 - t / 0.5) ** 1.6 if t <= 0.5 else 0.10 - 0.045 * (t - 0.5) / 0.5

    def Yf(t):
        return kink + (1.10 - kink) * (1 - t / 0.5) ** 1.6 if t <= 0.5 else kink - (kink - 0.05) * ((t - 0.5) / 0.5)

    def Hw(t):
        return Wd(t) * 1.35

    def pts(t, side):
        q = max(0.0, (t - 0.5) / 0.5)
        be = math.radians(78 * q ** 0.8)
        bx, by = 0.5 + side * Wd(t), Yf(t)
        return (bx, by), (bx + side * Hw(t) * math.sin(be), by - Hw(t) * math.cos(be))
    haz = '#e8c890'
    ts = list(np.linspace(0, 0.5, 20)) + list(np.linspace(0.52, 1.0, 22))
    spine_cols = ['#2a5a3a', '#7a2a1a', '#2a3a6a', '#6a5a2a']
    for i in range(len(ts) - 2, -1, -1):
        ta, tb = ts[i], ts[i + 1]
        h = 0.75 * ta
        fq = poly([(0.5 - Wd(ta), Yf(ta)), (0.5 + Wd(ta), Yf(ta)), (0.5 + Wd(tb), Yf(tb)), (0.5 - Wd(tb), Yf(tb))])
        cv.over(mix('#9a7448' if i % 2 else '#866440', haz, h), fq)
        for side in (-1, 1):
            (ba, ta_), (bb, tb_) = pts(ta, side), pts(tb, side)
            cv.over(mix('#4a2a14', haz, h), poly([ba, ta_, tb_, bb]))
            for r_ in range(4):
                f0, f1 = 0.10 + 0.21 * r_, 0.10 + 0.21 * r_ + 0.15
                P = lambda p0, p1, f: (p0[0] + (p1[0] - p0[0]) * f, p0[1] + (p1[1] - p0[1]) * f)
                bk = poly([P(ba, ta_, f0), P(ba, ta_, f1), P(bb, tb_, f1), P(bb, tb_, f0)])
                cv.over(mix(spine_cols[(i + r_ + (side > 0)) % 4], haz, h), bk)
        cv.mul(lines([((0.5 - Wd(ta), Yf(ta)), (0.5 + Wd(ta), Yf(ta)))], 0.002), 0.25 * (1 - h))
    # the vast illuminated table of ships on the end wall, high above where the floor ends
    ex0, ex1 = 0.5 - Wd(1.0) - 0.07, 0.5 + Wd(1.0) + 0.07
    endm = rect(ex0, -0.05, ex1, Yf(1.0))
    cv.over('#1a1408', endm)
    cells = []
    for r_ in range(4):
        for c_ in range(5):
            x0 = ex0 + (ex1 - ex0) * (0.06 + c_ * 0.19)
            y0 = 0.004 + r_ * 0.012
            cells.append((x0, y0, x0 + (ex1 - ex0) * (0.06 + 0.10 * cv.rng.random()), y0 + 0.006))
    cm = rects(cells, soft=0.4) * endm
    cv.glow(endm, '#ffd890', 0.03, 0.4)
    cv.add('#fff0c0', cm)
    # lamps hung along the hall, following the curve
    for t in (0.12, 0.30, 0.45, 0.62, 0.78, 0.92):
        (bl, tl), (br, tr) = pts(t, -1), pts(t, 1)
        x, y = 0.5, (tl[1] + tr[1]) / 2 + (Yf(t) - (tl[1] + tr[1]) / 2) * 0.35
        r = 0.006 + 0.03 * Wd(t)
        cv.glow(ell(x, y, r), '#ffc060', r * 3, 0.9)
        cv.add('#fff4d0', ell(x, y, r * 0.6))
    # a window in the right wall: a hull being lettered with its name
    wx, wy, wr = 1.06, 0.30, 0.13
    wmk = ell(wx, wy, wr)
    win_space(cv, wmk, '#02030a', '#0a1026', 120)
    hull = poly([(wx - 0.16, wy + 0.02), (wx + 0.16, wy - 0.05), (wx + 0.16, wy + 0.08), (wx - 0.16, wy + 0.12)])
    cv.over('#e8ecf0', hull * wmk)
    cv.over('#c83a2a', rects([(wx - 0.10 + i * 0.03, wy + 0.035 - i * 0.005, wx - 0.085 + i * 0.03, wy + 0.07 - i * 0.005) for i in range(5)]) * wmk)
    for (x, y) in ((wx + 0.07, wy - 0.02), (wx + 0.10, wy + 0.10)):
        cv.over('#f4f4f4', ell(x, y, 0.012) * wmk)
    cv.shape(ring(wx, wy, wr, wr, 0.02), '#8a6038', bevel=0.008, gloss=0.5, shadow=0.3, outline=0.6)
    # clerks at tall desks
    for (x, s, d, base) in ((0.16, 0.40, 1, 0.98), (0.84, 0.42, -1, 0.98), (-0.14, 0.46, 1, 1.0), (0.40, 0.17, 1, 0.80), (0.60, 0.15, -1, 0.77)):
        pfig(cv, x, base, s, d=d, body=['#3a3a4a', '#4a2a2a', '#2a4a3a'][int(abs(x) * 10) % 3], arm=(80, 110), sh=0.3)
        dk = poly([(x + d * s * 0.10, base - s * 0.62), (x + d * s * 0.42, base - s * 0.70), (x + d * s * 0.42, base - s * 0.64), (x + d * s * 0.10, base - s * 0.56)])
        cv.shape(union(dk, rect(min(x + d * s * 0.28, x + d * s * 0.32), base - s * 0.62, max(x + d * s * 0.28, x + d * s * 0.32), base)),
                 '#6a3a1a', bevel=0.006, gloss=0.4, shadow=0.35, outline=0.6)
        cv.add('#ffd890', blur(ell(x + d * s * 0.3, base - s * 0.75, s * 0.12), 0.02) * 0.4)
    return fin(cv, 'silver', 'silver')


@reg
def hz_visitors_bureau():
    cv = Canvas(9113)
    cv.fill(vgrad('#f0a050', '#a8501c'))
    sign = rrect(0.10, 0.07, 0.90, 0.36, 0.04)
    cv.shape(sign, vgrad('#8ad0ff', '#4a9ae0', 0.07, 0.36), bevel=0.02, gloss=0.5, shadow=0.35, outline=0.6)
    bub = [(0.26, 0.19, 0.12, 0.075, -1), (0.52, 0.16, 0.11, 0.07, 1), (0.75, 0.22, 0.11, 0.07, 1)]
    for i, (x, y, rx, ry, tdir) in enumerate(bub):
        m = union(ell(x, y, rx, ry), poly([(x + tdir * rx * 0.2, y + ry * 0.6), (x + tdir * rx * 0.75, y + ry * 1.6), (x + tdir * rx * 0.6, y + ry * 0.5)]))
        cv.shape(m, '#fff8ec', bevel=0.012, gloss=0.3, shadow=0.25, outline=0.55)
        if i == 0:
            mk = union(*[ell(x - rx * 0.55 + k * rx * 0.37, y, mw(0.014, 0.006)) for k in range(4)])
        elif i == 1:
            mk = lines([tuple((x - rx * 0.7 + rx * 1.4 * t, y + ry * 0.25 * math.sin(t * 14)) for t in np.linspace(0, 1, 24))], mw(0.012, 0.005))
        else:
            mk = lines([((x - rx * 0.6 + k * rx * 0.3, y - ry * 0.45), (x - rx * 0.6 + k * rx * 0.3, y + ry * 0.45)) for k in range(5)] +
                       [((x - rx * 0.62, y - ry * 0.05), (x + rx * 0.62, y - ry * 0.05))], mw(0.010, 0.004))
        cv.over('#2a4a8a', mk * 0.9)
    pfig(cv, 0.28, 1.04, 0.62, d=1, body='#3a8ad0', skin='#a8744a', hair='#1a1010', arm=(70, 95), sh=0.3)
    desk = rect(XMIN - 0.1, 0.70, XMAX + 0.1, 1.05)
    cv.shape(desk, vgrad('#fff4dc', '#d8c8a8', 0.70, 1.0), bevel=0.015, gloss=0.3, shadow=0.45, outline=0.6)
    cv.shape(rect(XMIN - 0.1, 0.70, XMAX + 0.1, 0.735), '#e07a2a', bevel=0.006, gloss=0.5, shadow=0, outline=0.5)
    pfig(cv, 0.76, 1.10, 0.66, d=-1, body='#e8783a', skin='#e8c0a0', hair='#8a5a2a', arm=(60, 85), arm2=10, sh=0.3,
         extra=[(suitcase(0.88, 0.78, 0.14), '#2a6a8a')])
    ex, ey = 0.515, 0.555
    cv.glow(ell(ex, ey, 0.03), '#bff0ff', 0.04, 0.9)
    cv.shape(union(arc(ex, ey, 0.03, 0.035, 160, 380, mw(0.016, 0.007)), ell(ex + 0.005, ey + 0.03, 0.016)), '#f4fbff', bevel=0.008, gloss=0.8, shadow=0.2, outline=0.5)
    return fin(cv, 'steel')


@reg
def hz_lunar_materials_exchange():
    cv = Canvas(9114)
    K.space(cv, '#04050c', nstars=45)
    K.planet(cv, 0.5, 0.36, 0.34, 'moon')
    cv.shape(rrect(0.07, 0.48, 0.93, 0.94, 0.03), agrad('#e8ecf0', '#7a828c', 50), bevel=0.02, gloss=0.6, shadow=0.45, outline=0.6)
    tiles = [(0.11, 0.52, 0.48, 0.71), (0.52, 0.52, 0.89, 0.71), (0.11, 0.73, 0.48, 0.91), (0.52, 0.73, 0.89, 0.91)]
    for i, (x0, y0, x1, y1) in enumerate(tiles):
        tm = rrect(x0, y0, x1, y1, 0.015)
        cv.shape(tm, '#121820', bevel=0.008, depth=-1.0, gloss=0.2, shadow=0, outline=0.5)
        cv.glow(sub(tm, shrink(tm, 0.01)), '#e8f4ff', 0.01, 0.5)
        sx, sy = x0 + (x1 - x0) * 0.33, (y0 + y1) / 2
        if i == 0:
            for dx in (-0.035, 0.035):
                ball(cv, sx + dx, sy, 0.045, '#7ac8ff')
        elif i == 1:
            g = poly([(sx - 0.05, sy + 0.06), (sx - 0.03, sy - 0.06), (sx + 0.05, sy - 0.06), (sx + 0.03, sy + 0.06)])
            cv.shape(g, '#c8f4ff', bevel=0.012, gloss=0.9, shadow=0.15, outline=0.45)
            cv.add('#ffffff', line([(sx - 0.02, sy + 0.04), (sx, sy - 0.04)], mw(0.008, 0.004)) * 0.8)
        elif i == 2:
            ing = poly([(sx - 0.07, sy + 0.045), (sx + 0.07, sy + 0.045), (sx + 0.045, sy - 0.035), (sx - 0.045, sy - 0.035)])
            cv.shape(ing, agrad('#b8a49a', '#5a4038', 40), bevel=0.012, gloss=0.6, shadow=0.15, outline=0.45)
        else:
            cv.shape(regpoly(sx, sy, 0.055, 6, 0.0), agrad('#ffffff', '#8a9aac', 40), bevel=0.015, gloss=0.9, shadow=0.15, outline=0.45)
        up = i in (0, 3)
        ax = x0 + (x1 - x0) * 0.75
        tri = poly([(ax - 0.035, sy + (0.015 if up else -0.015)), (ax + 0.035, sy + (0.015 if up else -0.015)), (ax, sy + (-0.05 if up else 0.05))])
        cv.glow(tri, '#ffc840', 0.015, 0.6)
        cv.over('#ffd860' if up else '#e8a030', tri)
        cv.over('#ffd860', rects([(ax - 0.035 + k * 0.026, sy + 0.035 + (0.012 if not up else 0), ax - 0.02 + k * 0.026, sy + 0.05) for k in range(3)]) * 0.8)
    return fin(cv, 'steel')


@reg
def hz_harbour_commons_board():
    cv = Canvas(9115)
    cv.fill(rgrad(0.5, 0.3, 0.8, '#3a9a86', '#0e3a34'))
    dc = (0.5, 0.29)
    rm = union(ring(dc[0], dc[1], 0.22, 0.22, mw(0.018, 0.008)), ring(dc[0], dc[1], 0.06, 0.06, mw(0.014, 0.006)))
    spk = lines([(dc, (dc[0] + 0.22 * math.cos(a), dc[1] + 0.22 * math.sin(a))) for a in np.linspace(0, 6.283, 4, endpoint=False) + 0.4], mw(0.010, 0.004))
    berths = Z()
    for i in range(10):
        a = 2 * math.pi * i / 10
        bx, by = dc[0] + 0.255 * math.cos(a), dc[1] + 0.255 * math.sin(a)
        berths = union(berths, rot(rect(bx - 0.022, by - 0.014, bx + 0.022, by + 0.014), -math.degrees(a), bx, by))
    cv.over('#f0fff8', union(rm, spk) * 0.8)
    cv.over('#f0fff8', berths * 0.35)
    cv.over('#f0fff8', ring(dc[0], dc[1], 0.255, 0.255, mw(0.006, 0.003)) * 0.6)
    # round table, bowl of tokens, several hands
    tb = ell(0.5, 0.80, 0.56, 0.22)
    cv.shape(shift(tb, 0, 0.03), '#4a2a14', bevel=0.01, gloss=0.2, shadow=0.45, outline=0.6)
    n = noise(cv.rng, 20, 2)
    cv.shape(tb, np.clip(rgrad(0.45, 0.75, 0.6, '#b07a46', '#6a401e') * (0.88 + 0.24 * n[..., None]), 0, 1), bevel=0.02, gloss=0.4, shadow=0, outline=0.6)
    cv.shape(ell(0.5, 0.74, 0.17, 0.08), '#2a5a52', bevel=0.02, gloss=0.6, shadow=0.35, outline=0.6)
    cv.shape(ell(0.5, 0.725, 0.14, 0.055), '#123a34', bevel=0.012, depth=-1.0, gloss=0.2, shadow=0, outline=0.4)
    toks = [(0.44, 0.72), (0.50, 0.71), (0.56, 0.725), (0.47, 0.74), (0.54, 0.745), (0.41, 0.735), (0.59, 0.735)]
    for (x, y) in toks:
        cv.shape(ell(x, y, 0.028, 0.014), '#f8f8f0', bevel=0.006, gloss=0.6, shadow=0.2, outline=0.4, ow=mw(0.006, 0.003))
    for (p0, p1, sl, sk) in (((0.02, 1.02), (0.36, 0.70), '#c86a3a', '#d8a882'), ((0.98, 1.00), (0.63, 0.66), '#3a5a9a', '#7a4a2a'),
                             ((0.70, 1.08), (0.56, 0.80), '#e8d8b0', '#e8c0a0')):
        mx, my = p0[0] + (p1[0] - p0[0]) * 0.70, p0[1] + (p1[1] - p0[1]) * 0.70
        cv.shape(line([p0, (mx, my)], mw(0.09, 0.07)), sl, bevel=0.02, gloss=0.3, shadow=0.4, outline=0.6)
        cv.shape(line([(mx, my), p1], mw(0.055, 0.045)), sk, bevel=0.015, gloss=0.3, shadow=0.2, outline=0.55)
        cv.shape(ell(p1[0], p1[1], 0.045, 0.035), sk, bevel=0.015, gloss=0.3, shadow=0.2, outline=0.55)
    cv.shape(ell(0.63, 0.625, 0.032, 0.022), '#ffffff', bevel=0.008, gloss=0.8, shadow=0.25, outline=0.5)
    cv.glow(ell(0.63, 0.625, 0.03), '#ffffff', 0.02, 0.4)
    return fin(cv, 'steel')


def ghost(cv, fn, a):
    """Run fn (which paints on cv) and keep its result only at alpha a (reflections, glass)."""
    old = cv.img.copy()
    fn()
    a3 = np.clip(a, 0, 1)[..., None]
    cv.img = old * (1 - a3) + cv.img * a3


def kilo(cv, cx, top, bot, r):
    """The polished platinum cylinder of a mass standard."""
    body = union(rect(cx - r, top, cx + r, bot), ell(cx, bot, r, r * 0.25))
    g = hgrad('#e8eef4', '#4a545e', cx - r, cx + r)
    cv.shape(body, g, bevel=r * 0.15, gloss=0.6, shadow=0.35, outline=0.55, grad=0)
    cv.add('#ffffff', rect(cx - r * 0.55, top + 0.01, cx - r * 0.30, bot) * 0.55)
    cv.shape(ell(cx, top, r, r * 0.25), '#f4f8fc', bevel=r * 0.08, gloss=0.6, shadow=0, outline=0.45)


@reg_splash
def hz_interplanetary_standards_office():
    cv = Canvas(9116)
    if ICON:
        K.interior(cv, '#040a22', '#1a3272', 0.5, 0.5)
        cv.shape(rrect(0.18, 0.80, 0.82, 0.91, 0.02), agrad('#ffe39a', '#8a5a14', 40), bevel=0.015, gloss=0.7, shadow=0.4, outline=0.6)
        cv.shape(rrect(0.25, 0.765, 0.75, 0.81, 0.012), '#2a2a3a', bevel=0.008, gloss=0.4, shadow=0.2, outline=0.5)
        kilo(cv, 0.5, 0.50, 0.765, 0.10)
        jar = union(rect(0.28, 0.40, 0.72, 0.775), ell(0.5, 0.40, 0.22, 0.22) * band(-1, 0.40))
        cv.add('#9ab8ff', jar * 0.08)
        ghost(cv, lambda: K.planet(cv, 0.635, 0.44, 0.045, 'saturn', tilt=-20), jar * 0.55)
        cv.add('#d8e8ff', np.clip(jar - shrink(jar, 0.014), 0, 1) * 0.75)
        cv.add('#ffffff', ell(0.335, 0.47, 0.022, 0.14, soft=3.0) * 0.55)
        cv.add('#ffffff', arc(0.5, 0.40, 0.17, 0.17, 205, 250, mw(0.016, 0.008)) * 0.6)
        cv.shape(ell(0.5, 0.165, 0.035, 0.025), '#cfe0ff', bevel=0.01, gloss=0.9, shadow=0.2, outline=0.5)
        return fin(cv, 'silver', 'silver')
    # splash: a bright vaulted laboratory
    cv.fill(vgrad('#dfe8f2', '#9aaac0', 0.0, 0.75))
    ribs = Z()
    for k in range(6):
        ribs = union(ribs, arc(0.5, 0.80, 0.30 + k * 0.17, 0.62 + k * 0.05, 180, 360, 0.012))
    cv.shape(ribs, '#f4f8fc', bevel=0.004, gloss=0.5, shadow=0.2, outline=0.3, ow=0.003)
    for (wx, kind) in ((0.02, 'saturn'), (0.98, 'moon')):
        wm = ell(wx, 0.33, 0.15)
        win_space(cv, wm, '#02030a', '#0a1430', 140)
        if kind == 'saturn':
            K.planet(cv, wx + 0.01, 0.34, 0.06, 'saturn', tilt=-18)
        else:
            crescent(cv, wx - 0.01, 0.33, 0.08, base='#9a9a96', lit='#f4f4ee', dx=0.7, dy=-0.2)
        cv.shape(ring(wx, 0.33, 0.15, 0.15, 0.022), '#c8d2de', bevel=0.008, gloss=0.6, shadow=0.3, outline=0.5)
    fl = rect(XMIN - 0.1, 0.74, XMAX + 0.1, 1.05)
    cv.over(vgrad('#eeeae0', '#a49a88', 0.74, 1.0), fl)
    cv.mul(lines([((x, 0.74), (0.5 + (x - 0.5) * 2.2, 1.05)) for x in np.arange(-0.3, 1.35, 0.1)], 0.003), 0.2)
    # the glass case of weights and the clock
    cv.shape(rrect(0.34, 0.60, 0.66, 0.84, 0.01), '#3a3040', bevel=0.012, gloss=0.4, shadow=0.45, outline=0.6)
    cv.shape(rect(0.33, 0.58, 0.67, 0.61), agrad('#ffe39a', '#8a5a14', 40), bevel=0.006, gloss=0.7, shadow=0.2, outline=0.5)
    for (x, r, h) in ((0.40, 0.030, 0.10), (0.455, 0.022, 0.075), (0.495, 0.016, 0.055), (0.525, 0.011, 0.04)):
        kilo(cv, x, 0.58 - h, 0.58, r)
    cv.glow(ell(0.60, 0.48, 0.05), '#7fe8ff', 0.05, 0.8)
    X.atom(cv, 0.60, 0.48, 0.12, col='#7fe8ff', core='#ffffff')
    case = rect(0.35, 0.34, 0.65, 0.585)
    cv.add('#c8e0ff', case * 0.10)
    cv.add('#ffffff', np.clip(case - shrink(case, 0.006), 0, 1) * 0.7)
    cv.add('#ffffff', poly([(0.37, 0.36), (0.40, 0.36), (0.36, 0.56), (0.35, 0.56)], soft=2.0) * 0.4)
    # inspectors with the scales of many habitats
    for (x, d, bx) in ((0.16, 1, 0.26), (0.84, -1, 0.74), (-0.10, 1, 0.0), (1.10, -1, 1.0)):
        cv.shape(rect(bx - 0.08, 0.66, bx + 0.08, 0.68), '#8a96a4', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.5)
        cv.shape(rects([(bx - 0.07, 0.68, bx - 0.06, 0.84), (bx + 0.06, 0.68, bx + 0.07, 0.84)]), '#6a7684', bevel=0.003, shadow=0.2, outline=0.4)
        X.scales(cv, bx, 0.58, 0.16, col='#e0b850')
        pfig(cv, x, 0.96, 0.40, d=d, body='#f4f6f8', legs='#3a4050', skin=['#d8a882', '#7a4a2a', '#e8c0a0', '#a8744a'][int(abs(x) * 10) % 4],
             hair=['#2a1a10', '#b8b0a8', '#4a2a10'][int(abs(x) * 10) % 3], arm=(70, 100), sh=0.3)
    return fin(cv, 'silver', 'silver')


@reg
def hz_cycler_chandlery():
    cv = Canvas(9117)
    cv.fill(vgrad('#22365e', '#0c1630'))
    cv.mul(lines([((XMIN, y), (XMAX, y)) for y in (0.12, 0.30, 0.48)], 0.006), 0.3)
    ch = rect(0.30, 0.06, 0.93, 0.47)
    n = noise(cv.rng, 12, 3)
    cv.shape(ch, np.clip(full3('#ead8ac') * (0.85 + 0.3 * n[..., None]), 0, 1), bevel=0.012, gloss=0.2, shadow=0.4, outline=0.6)
    ox, oy = 0.60, 0.265
    cv.over('#8a6a40', union(ring(ox, oy, 0.10, 0.10, mw(0.006, 0.003)), ring(ox, oy, 0.17, 0.17, mw(0.006, 0.003))) * 0.5 * ch)
    cyc = rot(ring(ox + 0.04, oy, 0.24, 0.13, mw(0.016, 0.007)), -12, ox + 0.04, oy)
    cv.over('#5a2a10', cyc * ch)
    cv.shape(ell(ox, oy, 0.025), '#f0b020', bevel=0.008, gloss=0.6, shadow=0, outline=0.4)
    cv.shape(ell(ox - 0.10, oy + 0.02, 0.028), '#2a7ae0', bevel=0.01, gloss=0.6, shadow=0.1, outline=0.5)
    cv.shape(ell(ox + 0.15, oy - 0.10, 0.026), '#d8482a', bevel=0.01, gloss=0.6, shadow=0.1, outline=0.5)
    # counter with brass edge
    cv.shape(rect(XMIN - 0.1, 0.62, XMAX + 0.1, 1.05), vgrad('#7a4a26', '#3a200e', 0.62, 1.0), bevel=0.01, gloss=0.3, shadow=0.4, outline=0.6)
    cv.mul(lines([((XMIN, y), (XMAX, y)) for y in (0.74, 0.86)], 0.006), 0.35)
    cv.shape(rect(XMIN - 0.1, 0.60, XMAX + 0.1, 0.645), agrad('#ffe39a', '#9a6a1c', 40), bevel=0.008, gloss=0.8, shadow=0.3, outline=0.55)
    # coiled cable
    for k in range(5):
        y = 0.585 - k * 0.032
        cv.shape(ring(0.17, y, 0.13, 0.045, mw(0.034, 0.02)), '#b89058' if k % 2 else '#a07a44', bevel=0.012, gloss=0.4, shadow=0.25, outline=0.55)
    cv.shape(ell(0.17, 0.455, 0.07, 0.022), '#1a1410', bevel=0.004, shadow=0, outline=0.3)
    # water canisters
    for x in (0.39, 0.51):
        cm = union(rect(x - 0.05, 0.40, x + 0.05, 0.60), ell(x, 0.60, 0.05, 0.015))
        cv.shape(cm, hgrad('#f4f8fc', '#8a98a8', x - 0.05, x + 0.05), bevel=0.01, gloss=0.6, shadow=0.35, outline=0.55, grad=0)
        cv.over('#2a6ad0', rect(x - 0.05, 0.47, x + 0.05, 0.51) * cm)
        cv.shape(ell(x, 0.40, 0.05, 0.015), '#dfe6ee', bevel=0.004, gloss=0.5, shadow=0, outline=0.4)
        cv.shape(rect(x - 0.015, 0.375, x + 0.015, 0.40), '#2a6ad0', bevel=0.004, gloss=0.5, shadow=0, outline=0.4)
    # crates of spare parts
    for (x0, y0, x1, y1) in ((0.60, 0.44, 0.92, 0.61), (0.64, 0.30, 0.88, 0.445)):
        cv.shape(rect(x0, y0, x1, y1), '#b8864a', bevel=0.01, gloss=0.3, shadow=0.35, outline=0.6)
        cv.mul(lines([((x0, y0 + (y1 - y0) * t), (x1, y0 + (y1 - y0) * t)) for t in (0.33, 0.66)], mw(0.006, 0.003)), 0.35)
        cv.shape(rect(x0 + 0.02, y0 + 0.02, x0 + 0.02 + (x1 - x0) * 0.38, y1 - 0.02), '#f0e6c8', bevel=0.004, shadow=0, outline=0.4, ow=mw(0.006, 0.003))
        cv.over('#2a3a5a', rects([(x0 + 0.035, y0 + 0.035 + k * 0.025, x0 + 0.02 + (x1 - x0) * 0.32, y0 + 0.045 + k * 0.025) for k in range(3)]) * 0.6)
    return fin(cv, 'steel')


@reg
def hz_free_fall_resort():
    cv = Canvas(9118)
    cv.fill(rgrad(0.52, 0.50, 0.85, '#ffe0c8', '#b8765a'))
    q = Z()
    for k in range(12):
        a = math.radians(k * 30 + 15)
        q = union(q, line([(0.52 + 0.06 * math.cos(a), 0.5 + 0.06 * math.sin(a)), (0.52 + 0.9 * math.cos(a), 0.5 + 0.9 * math.sin(a))], mw(0.010, 0.004)))
    for r in (0.14, 0.27, 0.42, 0.60):
        q = union(q, ring(0.52, 0.50, r, r, mw(0.010, 0.004)))
    cv.mul(blur(q, 0.004), 0.30)
    btn = []
    for r in (0.14, 0.27, 0.42, 0.60):
        for k in range(12):
            a = math.radians(k * 30 + 15)
            btn.append((0.52 + r * math.cos(a), 0.5 + r * math.sin(a), mw(0.010, 0.005)))
    cv.mul(dots(btn), 0.45)
    cv.add('#fff4e8', blur(ell(0.30, 0.25, 0.25, 0.15), 0.06) * 0.35)
    # the wobbling globe of water held in a net
    gx, gy, gr = 0.40, 0.42, 0.24
    gm = lumpy(gx, gy, gr, 5, k=0.07)
    cv.mul(blur(shift(gm, 0.03, 0.05), 0.03), 0.35)
    g = rgrad(gx - 0.06, gy - 0.07, gr * 1.3, '#9ff8f0', '#108ca0')
    cv.shape(gm, g, bevel=gr * 0.5, depth=1.3, gloss=0.9, shadow=0, outline=0.55, grad=0)
    cv.add('#e8fff8', ell(gx - 0.08, gy - 0.10, 0.06, 0.035, soft=4.0) * 0.8)
    cv.add('#ffffff', arc(gx, gy, gr * 0.75, gr * 0.75, 200, 250, mw(0.014, 0.006)) * 0.6)
    net = Z()
    for t in (25, 55):
        net = union(net, ring(gx, gy, gr * math.cos(math.radians(t)), gr, mw(0.008, 0.0035)), ring(gx, gy, gr, gr * math.cos(math.radians(t)), mw(0.008, 0.0035)))
    net = union(net, line([(gx, gy - gr), (gx, gy + gr)], mw(0.008, 0.0035)), line([(gx - gr, gy), (gx + gr, gy)], mw(0.008, 0.0035)))
    cv.over('#ffffff', net * gm * 0.75)
    for (x, y, r) in ((0.66, 0.26, 0.025), (0.72, 0.36, 0.016), (0.20, 0.72, 0.02)):
        cv.shape(ell(x, y, r), '#7ff0f0', bevel=r * 0.6, gloss=0.9, shadow=0.15, outline=0.5)
    # the guest, floating toward the water
    pfig(cv, 0.71, 0.86, 0.42, d=-1, body='#f4f8fc', legs='#e0aa84', skin='#e0aa84', hair='#6a3a1a', arm=(150, 165), arm2=120,
         stride=0.25, ang=38, sh=0.3)
    return fin(cv, 'steel')


@reg
def hz_trajectory_breeding_office():
    cv = Canvas(9119)
    K.space(cv, '#030406', nstars=45)
    root = (0.20, 0.86)
    green, gold = [], []

    def grow(p, h, L, depth, best):
        e = (p[0] + L * math.cos(math.radians(h)), p[1] - L * math.sin(math.radians(h)))
        m = ((p[0] + e[0]) / 2 - 0.16 * L * math.sin(math.radians(h)), (p[1] + e[1]) / 2 - 0.16 * L * math.cos(math.radians(h)))
        pts = qbez(p, m, e, 16)
        (gold if best else green).append((tuple(pts), depth))
        if depth < 3:
            for sg in (-1, 1):
                grow(e, h + sg * 28, L * 0.75, depth + 1, best and sg == (-1 if depth % 2 == 0 else 1))
        return e
    grow(root, 60, 0.30, 0, True)
    gm = Z()
    for (pts, d) in green:
        gm = union(gm, line(list(pts), mw(0.016 - d * 0.0025, 0.006 - d * 0.001)))
    cv.glow(gm, '#6ad890', 0.012, 0.4)
    cv.over('#a8f0b8', gm * 0.8)
    ends = []
    for (pts, d) in green:
        if d == 3:
            ends.append((pts[-1][0], pts[-1][1], mw(0.014, 0.006)))
    cv.over('#5a7a64', dots(ends))
    bm = Z()
    for (pts, d) in gold:
        bm = union(bm, line(list(pts), mw(0.026 - d * 0.003, 0.011 - d * 0.0012)))
    cv.glow(bm, '#ffc030', 0.025, 0.9)
    cv.shape(bm, '#ffd860', bevel=0.004, gloss=0.6, shadow=0, outline=0.35)
    tip = gold[-1][0][-1]
    K.planet(cv, tip[0] + 0.03, tip[1] - 0.03, 0.065, 'mars')
    cv.glow(ell(root[0], root[1], 0.03), '#ffffff', 0.04, 0.9)
    cv.shape(ell(root[0], root[1], 0.03), '#f4f8ff', bevel=0.01, gloss=0.8, shadow=0, outline=0.5)
    return fin(cv, 'steel')


@reg
def hz_beamed_visitors_hall():
    cv = Canvas(9120)
    cv.fill(vgrad('#140a26', '#2e1a48'))
    cv.over(vgrad('#3a2a50', '#120a1e', 0.86, 1.0), band(0.86, 1.05))
    bm = poly([(0.45, -0.05), (0.55, -0.05), (0.66, 0.86), (0.34, 0.86)], soft=3.0)
    cv.glow(bm, '#9a50ff', 0.06, 0.6)
    for x in (0.18, 0.82, 0.50):
        pod = rrect(x - 0.135, 0.13, x + 0.135, 0.86, 0.12)
        cv.shape(pod, hgrad('#fbf8ff', '#a8a0bc', x - 0.135, x + 0.135), bevel=0.04, depth=1.3, gloss=0.7, shadow=0.4, outline=0.6, grad=0)
        wn = rrect(x - 0.085, 0.22, x + 0.085, 0.78, 0.08)
        lit = (x == 0.50)
        cv.shape(wn, '#d0b8ff' if lit else '#b8b4d4', bevel=0.012, depth=-1.0, gloss=0.4, shadow=0, outline=0.5)
        body = X.figure(x, 0.77, 0.50, robe=False)
        if lit:
            cv.glow(wn, '#b070ff', 0.04, 0.8)
            cv.over('#f4ecff', body * 0.95)
            cv.glow(body, '#ffffff', 0.02, 0.5)
        else:
            cv.over('#8a84a6', body * wn * 0.9)
            cv.add('#ffffff', ell(x - 0.05, 0.32, 0.015, 0.08, soft=3.0) * 0.5)
    lid = rot(rrect(0.58, 0.20, 0.65, 0.80, 0.04), -8, 0.62, 0.50)
    cv.shape(lid, hgrad('#fbf8ff', '#c0b8d4', 0.58, 0.66), bevel=0.02, gloss=0.6, shadow=0.35, outline=0.55, grad=0)
    cv.add('#e8d8ff', blur(bm, 0.01) * 0.45)
    return fin(cv, 'steel')


@reg
def hz_field_lift_hire_depot():
    cv = Canvas(9121)
    cv.fill(vgrad('#4a525c', '#262c34', 0.0, 0.6))
    cv.shape(sub(rect(0.06, 0.04, 0.94, 0.58), rect(0.10, 0.08, 0.90, 0.58)), '#6a747e', bevel=0.012, gloss=0.4, shadow=0.3, outline=0.6)
    cv.mul(lines([((x, 0.08), (x, 0.58)) for x in np.arange(0.14, 0.9, 0.08)], mw(0.008, 0.003)), 0.25)
    cv.over(vgrad('#6a727c', '#3a4048', 0.58, 1.0), band(0.58, 1.05))
    cv.mul(lines([((0.5 + (x - 0.5) * 0.4, 0.58), (x, 1.05)) for x in np.arange(-0.6, 1.7, 0.2)], mw(0.006, 0.003)), 0.25)
    # parked lifting frames at the back
    for (x, y, s) in ((0.18, 0.63, 0.5), (0.88, 0.64, 0.5)):
        pad = poly([(x - 0.16 * s, y), (x + 0.16 * s, y), (x + 0.20 * s, y + 0.05 * s), (x - 0.20 * s, y + 0.05 * s)])
        cv.glow(pad, '#3a9aff', 0.02, 0.5)
        cv.shape(pad, '#8a96a4', bevel=0.006, gloss=0.5, shadow=0.3, outline=0.55)
        cv.over('#7fd0ff', poly([(x - 0.14 * s, y + 0.008), (x + 0.14 * s, y + 0.008), (x + 0.17 * s, y + 0.04 * s), (x - 0.17 * s, y + 0.04 * s)]) * 0.7)
        cv.shape(rect(x + 0.12 * s, y + 0.03 * s, x + 0.16 * s, y + 0.12 * s), '#ff7a1a', bevel=0.003, gloss=0.4, shadow=0.1, outline=0.5)
    # the working frame: a strong field column lifting a big crate clear of it
    pad = poly([(0.30, 0.80), (0.88, 0.80), (0.96, 0.90), (0.22, 0.90)])
    col_ = poly([(0.32, 0.44), (0.86, 0.44), (0.90, 0.84), (0.28, 0.84)], soft=3.0)
    cv.add('#3a8aff', blur(col_, 0.02) * 0.55)
    cv.glow(pad, '#3aa0ff', 0.06, 1.0)
    cv.shape(pad, '#9aa6b4', bevel=0.01, gloss=0.6, shadow=0.0, outline=0.6)
    cv.over('#d8f4ff', poly([(0.33, 0.81), (0.85, 0.81), (0.91, 0.885), (0.27, 0.885)]) * 0.9)
    rip = Z()
    for k, y in enumerate((0.62, 0.68, 0.74)):
        rip = union(rip, ring(0.59, y, 0.27 - 0.01 * k, 0.03, mw(0.012, 0.005)))
    cv.glow(rip, '#7fd8ff', 0.015, 0.7)
    cv.add('#e8faff', rip * 0.8)
    cv.mul(blur(ell(0.59, 0.86, 0.22, 0.03), 0.02), 0.25)
    # the crate (front, top, side) hovering above the field
    fx0, fx1, fy0, fy1 = 0.38, 0.76, 0.30, 0.56
    dx, dy = 0.07, -0.06
    top = poly([(fx0, fy0), (fx1, fy0), (fx1 + dx, fy0 + dy), (fx0 + dx, fy0 + dy)])
    side = poly([(fx1, fy0), (fx1 + dx, fy0 + dy), (fx1 + dx, fy1 + dy), (fx1, fy1)])
    front = rect(fx0, fy0, fx1, fy1)
    cv.shape(side, '#8a5a2a', bevel=0.006, gloss=0.2, shadow=0.0, outline=0.6)
    cv.shape(top, '#d8a060', bevel=0.006, gloss=0.3, shadow=0.0, outline=0.6)
    n = noise(cv.rng, 30, 2)
    cv.shape(front, np.clip(full3('#c08040') * (0.85 + 0.3 * n[..., None]), 0, 1), bevel=0.012, gloss=0.3, shadow=0.0, outline=0.65)
    cv.mul(lines([((fx0, fy0 + (fy1 - fy0) * t), (fx1, fy0 + (fy1 - fy0) * t)) for t in (0.33, 0.66)], mw(0.008, 0.003)), 0.35)
    brace = lines([((fx0 + 0.015, fy0 + 0.015), (fx0 + 0.015, fy1 - 0.015), (fx1 - 0.015, fy1 - 0.015), (fx1 - 0.015, fy0 + 0.015), (fx0 + 0.015, fy0 + 0.015)),
                   ((fx0 + 0.015, fy1 - 0.015), (fx1 - 0.015, fy0 + 0.015))], mw(0.022, 0.01))
    cv.shape(brace * front, '#8a5424', bevel=0.004, gloss=0.3, shadow=0.15, outline=0.45)
    cv.add('#7fd8ff', np.clip(front - shift(front, 0, -0.02), 0, 1) * 0.7)
    cv.shape(line([(fx1 - 0.04, fy1), (fx1 - 0.04, fy1 + 0.05)], mw(0.008, 0.004)), '#2a2a2a', bevel=0, shadow=0, outline=0.3)
    cv.shape(rect(fx1 - 0.065, fy1 + 0.05, fx1 - 0.015, fy1 + 0.10), '#ff7a1a', bevel=0.004, gloss=0.4, shadow=0.15, outline=0.5)
    # the clerk with the hire ledger
    bk = rrect(0.17, 0.66, 0.27, 0.74, 0.01)
    pfig(cv, 0.13, 1.02, 0.50, d=1, body='#e8782a', legs='#2a3040', skin='#a8744a', hair='#1a1010', arm=(70, 100), sh=0.3,
         extra=[(bk, '#2a3a6a')])
    return fin(cv, 'steel')


@reg
def hz_container_levitation_yard():
    cv = Canvas(9122)
    cv.fill(vgrad('#0e1a28', '#1a2a3a'))
    vx, vy = 0.5, 0.42
    for k in range(7):
        s = 1.0 / (1 + 0.55 * k)
        cv.shape(arc(vx, vy + 0.62 * s, 0.85 * s, 0.75 * s, 180, 360, mw(0.025, 0.012) * s + 0.003), mix('#8a9aaa', '#1a2a3a', 1 - s),
                 bevel=0.004, gloss=0.4, shadow=0, outline=0.4, ow=mw(0.006, 0.003))
    cv.over(vgrad('#22303e', '#3a4a5a', vy, 1.0), poly([(XMIN - 0.3, 1.05), (XMAX + 0.3, 1.05), (vx + 0.05, vy + 0.05), (vx - 0.05, vy + 0.05)]))

    def P(x, y, s):
        return (vx + (x - vx) * s, vy + (y - vy) * s)
    rl = []
    for x in (0.08, 0.30, 0.70, 0.92):
        rl.append((P(x, 1.0, 1.4), P(x, 1.0, 0.12)))
    rm = lines(rl, mw(0.012, 0.005))
    cv.glow(rm, '#2af0ff', 0.015, 0.8)
    cv.add('#c8ffff', rm)
    cols = ['#d8402a', '#2a6ad0', '#f08a20', '#c83a3a', '#3a8ae0', '#e8a030']
    depths = [1.0, 0.72, 0.53, 0.40, 0.31, 0.24, 0.19]
    for side, (xa, xb) in ((-1, (0.06, 0.32)), (1, (0.68, 0.94))):
        for i in range(len(depths) - 1, -1, -1):
            s0 = depths[i]
            s1 = depths[i] * 0.80
            y0, y1 = 0.56, 0.82
            c = cols[(i + (side > 0) * 3) % len(cols)]
            inner = xb if side < 0 else xa
            sd = poly([P(inner, y0, s0), P(inner, y1, s0), P(inner, y1, s1), P(inner, y0, s1)])
            tp = poly([P(xa, y0, s0), P(xb, y0, s0), P(xb, y0, s1), P(xa, y0, s1)])
            fr = poly([P(xa, y0, s0), P(xb, y0, s0), P(xb, y1, s0), P(xa, y1, s0)])
            gl = poly([P(xa, y1 + 0.03, s0), P(xb, y1 + 0.03, s0), P(xb, y1 + 0.09, s0), P(xa, y1 + 0.09, s0)], soft=3)
            cv.add('#2af0ff', blur(gl, 0.01) * 0.5 * s0)
            cv.shape(sd, darken(c, 0.35), bevel=0.003, gloss=0.2, shadow=0, outline=0.5, ow=mw(0.006, 0.003))
            cv.shape(tp, lighten(c, 0.15), bevel=0.003, gloss=0.3, shadow=0, outline=0.5, ow=mw(0.006, 0.003))
            cv.shape(fr, c, bevel=0.008 * s0, gloss=0.4, shadow=0.2, outline=0.55, ow=mw(0.008, 0.003))
            rib = lines([(P(xa + (xb - xa) * t, y0 + 0.02, s0), P(xa + (xb - xa) * t, y1 - 0.02, s0)) for t in (0.25, 0.5, 0.75)], mw(0.008, 0.003) * s0 + 0.001)
            cv.mul(rib, 0.35)
    return fin(cv, 'steel')


@reg
def hz_expertise_export_office():
    cv = Canvas(9123)
    cv.fill(vgrad('#1c2c58', '#0c1430', 0.0, 0.6))
    n = noise(cv.rng, 20, 2)
    cv.over(np.clip(vgrad('#5a3418', '#2a1408', 0.6, 1.0) * (0.85 + 0.3 * n[..., None]), 0, 1), band(0.62, 1.05))
    # licence on the desk, partly under the case
    lic = rot(rect(0.58, 0.78, 0.96, 0.98), 8, 0.77, 0.88)
    cv.shape(lic, '#f0e2b8', bevel=0.008, gloss=0.2, shadow=0.35, outline=0.55)
    # lid of the case
    lid = poly([(0.14, 0.17), (0.84, 0.13), (0.88, 0.58), (0.12, 0.60)])
    cv.shape(lid, '#1a2a5a', bevel=0.025, gloss=0.4, shadow=0.4, outline=0.6)
    lin = poly([(0.18, 0.21), (0.80, 0.18), (0.83, 0.55), (0.16, 0.57)])
    cv.shape(lin, '#2a3e7a', bevel=0.012, depth=-1.0, gloss=0.2, shadow=0, outline=0.4)
    bp = poly([(0.24, 0.24), (0.66, 0.22), (0.68, 0.50), (0.22, 0.52)])
    cv.glow(bp, '#4ab8ff', 0.04, 0.8)
    cv.shape(bp, '#1f6ad0', bevel=0.006, gloss=0.4, shadow=0.2, outline=0.4)
    dr = union(ring(0.38, 0.37, 0.07, 0.07, mw(0.010, 0.004)), ring(0.38, 0.37, 0.03, 0.03, mw(0.010, 0.004)),
               lines([((0.48, 0.28), (0.62, 0.28), (0.62, 0.46), (0.48, 0.46), (0.48, 0.28)), ((0.48, 0.37), (0.62, 0.37)), ((0.30, 0.48), (0.64, 0.48))], mw(0.009, 0.004)))
    cv.add('#e8f8ff', dr * bp * 0.9)
    # tray of the case
    tray = poly([(0.10, 0.60), (0.90, 0.58), (0.94, 0.86), (0.06, 0.88)])
    cv.shape(tray, '#1a2a5a', bevel=0.02, gloss=0.4, shadow=0.45, outline=0.6)
    tin = poly([(0.15, 0.62), (0.85, 0.605), (0.88, 0.80), (0.12, 0.82)])
    cv.shape(tin, '#2a3e7a', bevel=0.012, depth=-1.0, gloss=0.2, shadow=0, outline=0.4)
    sh2 = rot(rect(0.17, 0.63, 0.55, 0.79), -3, 0.36, 0.71)
    cv.glow(sh2, '#4ab8ff', 0.03, 0.7)
    cv.shape(sh2, '#2a7ae0', bevel=0.006, gloss=0.4, shadow=0.2, outline=0.4)
    cv.add('#e8f8ff', lines([((0.20, 0.67), (0.50, 0.66)), ((0.20, 0.71), (0.44, 0.70)), ((0.20, 0.75), (0.48, 0.74))], mw(0.009, 0.004)) * sh2 * 0.8)
    hs = union(arc(0.70, 0.73, 0.08, 0.07, 180, 360, mw(0.022, 0.01)), ell(0.62, 0.74, 0.03, 0.04), ell(0.78, 0.74, 0.03, 0.04))
    cv.shape(hs, '#e8c050', bevel=0.012, gloss=0.8, shadow=0.3, outline=0.55)
    for (x, y) in ((0.12, 0.60), (0.88, 0.585), (0.14, 0.18), (0.82, 0.14)):
        cv.shape(rrect(x - 0.03, y - 0.02, x + 0.03, y + 0.02, 0.008), '#f0c850', bevel=0.008, gloss=0.8, shadow=0.2, outline=0.5)
    cv.shape(rrect(0.44, 0.86, 0.56, 0.90, 0.01), '#f0c850', bevel=0.008, gloss=0.8, shadow=0.2, outline=0.5)
    sm = star(0.86, 0.93, 0.055, 12, 0.75)
    cv.shape(sm, '#c8302a', bevel=0.012, gloss=0.5, shadow=0.3, outline=0.55)
    cv.shape(ell(0.86, 0.93, 0.028), '#f0c850', bevel=0.008, gloss=0.8, shadow=0, outline=0.4)
    return fin(cv, 'steel')


@reg
def hz_lightsail_regatta_club():
    cv = Canvas(9124)
    K.space(cv, '#060f3a', neb='#1a1a5a', nstars=60)
    wheel(cv, 0.22, 0.24, 0.16, k=0.40, tilt=-10, tube=0.024, col='#e8ecf0', spokes=6, hub=0.03)
    boats = [(0.40, 0.58, 0.20, -12, '#ff6a4a'), (0.66, 0.42, 0.17, -8, '#ffd040'), (0.80, 0.72, 0.14, -16, '#40e0d0')]
    for (x, y, s, a, bc) in boats:
        bl = line([(XMIN - 0.1, 1.15 if WIDE else 1.05), (x - s * 0.1, y + s * 0.1)], mw(0.010, 0.004))
        cv.glow(bl, bc, 0.012, 0.7)
        cv.add(lighten(bc, 0.5), bl * 0.8)
    for (x, y, s, a, bc) in boats:
        sail = rot(rect(x - s * 0.5, y - s * 0.5, x + s * 0.5, y + s * 0.5), a + 45 * 0, x, y)
        sail = rot(poly([(x - s * 0.55, y - s * 0.45), (x + s * 0.45, y - s * 0.55), (x + s * 0.55, y + s * 0.45), (x - s * 0.45, y + s * 0.55)]), a, x, y)
        hx, hy = x + s * 0.55, y + s * 0.85
        rg = lines([((x - s * 0.45, y + s * 0.55), (hx, hy)), ((x + s * 0.55, y + s * 0.45), (hx, hy))], mw(0.006, 0.0025))
        cv.add('#c8d0e0', rg * 0.8)
        cv.shape(sail, agrad('#ffffff', '#7a8494', 40), bevel=0.008, gloss=0.9, shadow=0.15, outline=0.5)
        cv.add(bc, sail * blur(ell(x - s * 0.2, y + s * 0.2, s * 0.25), 0.02) * 0.6)
        cv.shape(rot(rrect(hx - s * 0.12, hy - s * 0.05, hx + s * 0.12, hy + s * 0.05, s * 0.05), a - 20, hx, hy), '#e85a4a', bevel=0.008, gloss=0.6, shadow=0.15, outline=0.55)
    bx, by = 0.88, 0.22
    cv.glow(ell(bx, by, 0.04), '#ff7a3a', 0.06, 1.0)
    ball(cv, bx, by, 0.035, '#ff8a4a')
    cv.add('#ffd0a0', ring(bx, by, 0.07, 0.07, mw(0.008, 0.003)) * 0.6)
    return fin(cv, 'steel')


@reg
def hz_pulse_freighter_roadstead():
    cv = Canvas(9125)
    K.space(cv, '#030308', nstars=50)
    K.planet(cv, 0.04, 1.02, 0.42, 'jupiter', light=(-0.2, -0.9))
    mini_hab(cv, 0.86, 0.14, 0.05, 'wheel', col='#e8ecf0')
    cv.glow(ell(0.86, 0.14, 0.06), '#ffe0a0', 0.03, 0.3)
    tx, ty = 0.70, 0.27
    flare(cv, tx - 0.04, ty + 0.02, 160, 0.06, 0.012, '#9fd8ff', strength=0.6)
    cv.shape(rot(rrect(tx - 0.04, ty - 0.018, tx + 0.04, ty + 0.018, 0.01), 20, tx, ty), '#e8e4dc', bevel=0.008, gloss=0.6, shadow=0.2, outline=0.55)
    cx, cy, ang = 0.50, 0.58, 22
    f = T(cx, cy, ang)
    ow = mw(0.008, 0.004)
    # the long open truss spine
    u0, u1 = -0.28, 0.27
    us = np.linspace(u0, u1, 9)
    segs = [(f(u0, -0.03), f(u1, -0.03)), (f(u0, 0.03), f(u1, 0.03))]
    for i in range(len(us) - 1):
        segs.append((f(us[i], -0.03 if i % 2 else 0.03), f(us[i + 1], 0.03 if i % 2 else -0.03)))
    cv.shape(lines(segs, mw(0.014, 0.006)), '#9aa4ae', bevel=0.004, gloss=0.5, shadow=0.3, outline=0.55, ow=ow)
    # cargo clamped along the truss
    cols = ['#d86a2a', '#7a828c', '#a8482a', '#3a7a8a', '#c8a040', '#6a6e78']
    k = 0
    for u in np.arange(-0.25, 0.20, 0.075):
        for (v0, v1) in ((-0.115, -0.035), (0.035, 0.115)):
            bm = lpoly(f, [(u, v0), (u + 0.065, v0), (u + 0.065, v1), (u, v1)])
            cv.shape(bm, cols[k % len(cols)], bevel=0.008, gloss=0.4, shadow=0.3, outline=0.6, ow=ow)
            k += 1
    # crew module at the bow
    cm = lpoly(f, [(0.27, -0.06), (0.36, -0.06), (0.41, -0.03), (0.42, 0.0), (0.41, 0.03), (0.36, 0.06), (0.27, 0.06)])
    cv.shape(cm, '#eef0f2', bevel=0.02, depth=1.3, gloss=0.6, shadow=0.3, outline=0.6, ow=ow)
    cv.over('#ffd890', lpoly(f, [(0.29, -0.012), (0.37, -0.012), (0.37, 0.012), (0.29, 0.012)]) * 0.9)
    st = (np.sin((XN + YN) * 90) > 0).astype(np.float32)
    cv.over('#ff8a1a', lpoly(f, [(0.27, -0.06), (0.30, -0.06), (0.30, 0.06), (0.27, 0.06)]) * st * 0.9)
    # shock absorbers and the round pusher plate at the stern
    sa = lines([(f(-0.28, v), f(-0.37, v * 1.6)) for v in (-0.05, 0.0, 0.05)], mw(0.022, 0.01))
    plate = lell(f, -0.39, 0.0, 0.03, 0.21)
    cv.shape(plate, agrad('#a8aeb6', '#2a2c30', 30), bevel=0.02, depth=1.3, gloss=0.5, shadow=0.35, outline=0.6, ow=ow)
    cv.shape(lell(f, -0.377, 0.0, 0.016, 0.17), '#3a3c40', bevel=0.01, depth=-1.0, gloss=0.3, shadow=0, outline=0.4, ow=ow)
    rimst = np.clip(plate - lell(f, -0.39, 0.0, 0.03, 0.18), 0, 1)
    cv.over('#ff8a1a', rimst * st * 0.85)
    cv.shape(sa, '#c8d0d8', bevel=0.006, gloss=0.7, shadow=0.2, outline=0.55, ow=ow)
    return fin(cv, 'steel')


@reg
def hz_loop_freight_wharf():
    cv = Canvas(9126)
    K.space(cv, '#03050e', nstars=50)
    K.planet(cv, 0.08, 0.98, 0.44, 'earth', light=(0.3, -0.9))
    path = qbez((0.30, 0.66), (0.36, 0.08), (0.72, 0.34), 40)
    dm = dots([(x, y, mw(0.007, 0.0032)) for (x, y) in path[::2]])
    cv.add('#ffffff', dm * 0.7)
    # catcher net on the habitat dock
    cv.shape(rect(0.86, 0.10, XMAX + 0.1, 0.62), hgrad('#b8c2cc', '#5a6470', 0.86, 1.0), bevel=0.02, gloss=0.4, shadow=0.35, outline=0.6)
    cv.over('#ffe0a0', rects([(0.89, y, XMAX + 0.1, y + 0.03) for y in (0.16, 0.30, 0.44)]) * 0.5)
    mx, my = 0.72, 0.34
    cone = poly([(mx, my - 0.15), (0.88, my - 0.04), (0.88, my + 0.04), (mx, my + 0.15)])
    netm = Z()
    for t in np.linspace(0, 1, 6):
        netm = union(netm, line([(mx + (0.88 - mx) * t, my - 0.15 + 0.11 * t), (mx + (0.88 - mx) * t, my + 0.15 - 0.11 * t)], mw(0.007, 0.003)))
    for v in np.linspace(-1, 1, 7):
        netm = union(netm, line([(mx, my + 0.15 * v), (0.88, my + 0.04 * v)], mw(0.007, 0.003)))
    cv.add('#e8f0ff', cone * 0.12)
    cv.over('#f4f8ff', netm * cone * 0.9)
    cv.shape(ring(mx, my, 0.035, 0.15, mw(0.02, 0.009)), '#f4f8fc', bevel=0.006, gloss=0.6, shadow=0.3, outline=0.55)
    for i, t in enumerate((0.30, 0.52, 0.72, 0.90)):
        k = int(t * 40)
        x, y = path[k]
        x2, y2 = path[min(40, k + 1)]
        ang = -math.degrees(math.atan2(y2 - y, x2 - x))
        cm = rot(rrect(x - 0.045, y - 0.022, x + 0.045, y + 0.022, 0.02), ang, x, y)
        cv.glow(cm, '#ff9a30', 0.02, 0.5)
        cv.shape(cm, '#ff8a20', bevel=0.012, gloss=0.7, shadow=0.25, outline=0.55)
    return fin(cv, 'steel')


@reg
def hz_passenger_exchange_concourse():
    cv = Canvas(9127)
    cv.fill(vgrad('#3a2a18', '#1a1208'))
    fr = hall_frames(n=6, vx=0.5, vy=0.46, Wd=0.66, Hf=0.46, Hc=0.24, k=0.35, rise=0.24)
    endm = draw_hall(cv, fr, '#efe2c4', '#d8c49a', '#c0a070', '#fff2cc', rib='#f6dc90', endcol='#e8d4a8', vault=0.30)
    b = fr[-1]
    # the great round window of stars, high on the end wall
    wx, wy, rr = b['x'], b['yc'] - 0.065, 0.105
    wm = ell(wx, wy, rr)
    win_space(cv, wm, '#02040e', '#0a1838', 160, bright=1.0)
    cv.add('#9ab8ff', blur(wm, 0.01) * 0.15)
    cv.shape(ring(wx, wy, rr, rr, mw(0.024, 0.012)), '#f6dc90', bevel=0.006, gloss=0.7, shadow=0.2, outline=0.5)
    cv.shape(lines([((wx - rr, wy), (wx + rr, wy)), ((wx, wy - rr), (wx, wy + rr))], mw(0.010, 0.005)) * wm, '#f6dc90', bevel=0, shadow=0, outline=0.3)
    # the departures board below it
    by0, by1 = b['yc'] + 0.035, b['yc'] + 0.115
    bd = rect(wx - 0.17, by0, wx + 0.17, by1)
    cv.shape(bd, '#14181e', bevel=0.006, gloss=0.3, shadow=0.3, outline=0.6)
    bars = rects([(wx - 0.15, by0 + 0.012 + r_ * 0.018, wx - 0.15 + 0.08 + 0.18 * ((r_ * 37) % 5) / 5.0, by0 + 0.020 + r_ * 0.018) for r_ in range(4)])
    cv.glow(bars * bd, '#ffc040', 0.008, 0.6)
    cv.over('#ffd060', bars * bd)
    cv.shape(lines([((wx - 0.12, b['yc'] - 0.0), (wx - 0.12, by0)), ((wx + 0.12, b['yc'] - 0.0), (wx + 0.12, by0))], mw(0.006, 0.003)), '#5a4a30', bevel=0, shadow=0, outline=0.3)
    cs = ['#c84a3a', '#3a6aa8', '#e0a030', '#4a8a5a', '#8a4aa0', '#2a2a3a', '#e8e0d0']
    rg = cv.rng
    for (i, nn) in ((3, 6), (2, 5), (1, 4), (0, 3)):
        f_ = fr[i]
        for k in range(nn):
            if i < 2 and abs(k + 0.5 - nn / 2.0) < 0.6:
                continue
            x = f_['xl'] + (f_['xr'] - f_['xl']) * (k + 0.2 + 0.6 * rg.random()) / nn
            s = 0.32 * f_['s']
            pfig(cv, x, f_['yf'] - 0.01, s, d=1 if rg.random() > 0.5 else -1, body=cs[int(rg.integers(0, len(cs)))],
                 skin=['#d8a882', '#7a4a2a', '#e8c0a0', '#a8744a'][int(rg.integers(0, 4))], hair='#2a1a10', arm=10, arm2=-10,
                 stride=0.15 * rg.random(), sh=0.2, ol=0.45,
                 extra=[(suitcase(x + 0.12 * s, f_['yf'] - 0.01 - 0.30 * s, 0.22 * s), '#6a4a2a')] if k % 2 else ())
    return fin(cv, 'steel')


@reg_splash
def hz_office_of_the_planetary_tour():
    cv = Canvas(9128)
    if ICON:
        cv.fill(vgrad('#ff9a4a', '#0e4a5a', 0.05, 0.95))
        cv.add('#ffe0a0', blur(ell(0.78, 0.22, 0.10), 0.04) * 0.6)
        K.planet(cv, 0.42, 0.46, 0.19, 'saturn', tilt=-22, base='#e8c890', ringc='#f0e0c0')
        sw = []
        for t in np.linspace(0, 1, 30):
            sw.append((0.10 + 0.70 * t, 0.70 - 0.48 * t + 0.20 * math.sin(t * math.pi) * -0.6))
        cv.shape(line(sw, mw(0.03, 0.014)), '#fff0d0', bevel=0.008, gloss=0.4, shadow=0.15, outline=0.4)
        liner(cv, 0.80, 0.25, 0.34, 28, col='#f6f8fa', trim='#e06a2a', win='#ffd890')
        rb = [(0.10 + 0.80 * t, 0.84 - 0.06 * math.sin(t * math.pi)) for t in np.linspace(0, 1, 30)]
        cv.shape(line(rb, mw(0.10, 0.06)), '#f4e8d0', bevel=0.02, gloss=0.3, shadow=0.35, outline=0.55)
        for (t, c) in ((0.12, '#9a8f86'), (0.27, '#e8c877'), (0.42, '#2f7fd0'), (0.58, '#c8643a'), (0.73, '#d9b48a'), (0.88, '#3f66e8')):
            x, y = 0.10 + 0.80 * t, 0.84 - 0.06 * math.sin(t * math.pi)
            cv.shape(ell(x, y, 0.028), c, bevel=0.012, gloss=0.6, shadow=0.15, outline=0.5)
        cv.over('#f4e8d0', sub(rect(0.06, 0.06, 0.94, 0.94), rect(0.08, 0.08, 0.92, 0.92)) * 0.8)
        return fin(cv, 'silver', 'silver')
    # splash: the window lounge of a fusion liner sliding past Saturn
    K.space(cv, '#04050e', nstars=60)
    K.planet(cv, 0.66, 0.42, 0.24, 'saturn', tilt=-24)
    K.planet(cv, 0.12, 0.20, 0.022, 'ice')
    fins = union(poly([(XMIN - 0.1, 0.05), (0.30, 0.10), (0.26, 0.14), (XMIN - 0.1, 0.12)]), poly([(0.80, 0.66), (XMAX + 0.1, 0.60), (XMAX + 0.1, 0.67), (0.84, 0.70)]))
    cv.shape(fins, '#4a4440', bevel=0.006, gloss=0.3, shadow=0, outline=0.5)
    cv.add('#c84a20', fins * 0.35)
    wm = rect(XMIN - 0.1, 0.03, XMAX + 0.1, 0.72)
    cv.over(vgrad('#2a1e16', '#140e0a'), 1 - wm)
    mull = lines([((x, 0.03), (x, 0.72)) for x in (-0.12, 1.12)], 0.010)
    cv.shape(union(mull, rect(XMIN - 0.1, 0.70, XMAX + 0.1, 0.735), rect(XMIN - 0.1, 0.0, XMAX + 0.1, 0.035)), '#3a2c22', bevel=0.004, gloss=0.4, shadow=0.2, outline=0.5)
    cv.over(vgrad('#3a1c1c', '#140808', 0.73, 1.0), band(0.735, 1.05))
    cv.add('#ffb070', blur(rect(-0.3, 0.73, 1.3, 0.80), 0.03) * 0.25)
    people = [(-0.14, 0.40, 1, 0), (0.02, 0.44, 1, 0), (0.30, 0.48, -1, 0), (0.46, 0.42, 1, 0), (0.74, 0.46, -1, 0), (0.94, 0.42, -1, 0), (1.16, 0.46, -1, 0)]
    for i, (x, s, d, _) in enumerate(people):
        arm = (150, 160) if i == 2 else 10
        pfig(cv, x, 0.73 + s * 0.55, s, d=d, body=['#1a1420', '#2a1a1a', '#181820'][i % 3], legs='#0e0a10', skin='#4a3428', hair='#0e0a0a',
             arm=arm, arm2=-15, sh=0.0, ol=0.4, rim='#ffd8a0')
    return fin(cv, 'silver', 'silver')


@reg
def hz_reclaimed_goods_exchange():
    cv = Canvas(9128 + 1)
    cv.fill(vgrad('#3a3e3a', '#1a1c1a', 0.0, 0.6))
    cv.over(vgrad('#4a4a44', '#2a2a26', 0.6, 1.0), band(0.62, 1.05))
    am = arc(0.5, 0.25, 0.17, 0.13, 210, 510, mw(0.045, 0.022))
    tip = math.radians(150)
    tx, ty = 0.5 + 0.17 * math.cos(tip), 0.25 + 0.13 * math.sin(tip)
    head = poly([(tx - 0.07, ty - 0.02), (tx + 0.035, ty - 0.06), (tx + 0.01, ty + 0.06)])
    cv.glow(union(am, head), '#40e060', 0.03, 0.6)
    cv.shape(union(am, head), '#40c858', bevel=0.012, gloss=0.6, shadow=0.3, outline=0.55)
    bins = [(0.05, 0.33, 'gear'), (0.36, 0.64, 'plate'), (0.67, 0.95, 'cable')]
    for (x0, x1, kind) in bins:
        xc = (x0 + x1) / 2
        if kind == 'gear':
            for (gx, gy, r, c) in ((xc - 0.06, 0.56, 0.08, '#d0884a'), (xc + 0.07, 0.58, 0.06, '#b87040'), (xc, 0.50, 0.05, '#e09a5a')):
                cv.shape(K.gear(gx, gy, r, 8), c, bevel=0.01, gloss=0.6, shadow=0.3, outline=0.55)
        elif kind == 'plate':
            for (dx, dy, a, c) in ((-0.05, 0.54, 20, '#9aa4ae'), (0.05, 0.53, -15, '#b8c2cc'), (0.0, 0.58, 5, '#7a848e')):
                cv.shape(rot(rect(xc + dx - 0.07, dy - 0.05, xc + dx + 0.07, dy + 0.05), a, xc + dx, dy), c, bevel=0.008, gloss=0.6, shadow=0.3, outline=0.55)
        else:
            for (dx, dy, r) in ((-0.05, 0.56, 0.06), (0.05, 0.55, 0.055), (0.0, 0.52, 0.05)):
                cv.shape(ring(xc + dx, dy, r, r * 0.7, mw(0.024, 0.011)), '#d87a3a', bevel=0.008, gloss=0.7, shadow=0.3, outline=0.55)
        cv.shape(rect(x0, 0.60, x1, 0.92), '#6a5a44', bevel=0.012, gloss=0.3, shadow=0.4, outline=0.6)
        cv.mul(lines([((x0, 0.70), (x1, 0.70)), ((x0, 0.81), (x1, 0.81))], mw(0.006, 0.003)), 0.35)
        tg = rot(poly([(xc - 0.06, 0.68), (xc + 0.05, 0.68), (xc + 0.07, 0.72), (xc + 0.05, 0.76), (xc - 0.06, 0.76)]), -6, xc, 0.72)
        cv.shape(tg, '#f8f4e8', bevel=0.004, gloss=0.3, shadow=0.25, outline=0.5)
        cv.over('#3a3a3a', rects([(xc - 0.045, 0.70, xc + 0.02, 0.71), (xc - 0.045, 0.725, xc + 0.04, 0.735)]) * tg)
    return fin(cv, 'steel')


@reg
def hz_quantum_money_mint():
    cv = Canvas(9130)
    cv.fill(rgrad(0.5, 0.5, 0.8, '#1c1030', '#020104'))
    st = '#3a3e46'
    cv.shape(rects([(0.08, 0.04, 0.18, 0.96), (0.82, 0.04, 0.92, 0.96)]), hgrad('#5a606a', '#1a1c20', 0.08, 0.18), bevel=0.02, gloss=0.4, shadow=0.4, outline=0.6)
    cv.shape(rrect(0.06, 0.04, 0.94, 0.20, 0.02), st, bevel=0.025, gloss=0.4, shadow=0.4, outline=0.6)
    cv.shape(rect(0.36, 0.20, 0.64, 0.30), '#4a4e58', bevel=0.015, gloss=0.5, shadow=0.35, outline=0.6)
    cv.shape(rrect(0.06, 0.74, 0.94, 0.96, 0.02), st, bevel=0.025, gloss=0.4, shadow=0.4, outline=0.6)
    cv.shape(rect(0.34, 0.68, 0.66, 0.75), '#4a4e58', bevel=0.015, gloss=0.5, shadow=0.35, outline=0.6)
    cx, cy, r = 0.48, 0.49, 0.15
    cv.glow(ell(cx, cy, r), '#a050ff', 0.12, 1.0)
    cv.glow(ell(cx, cy, r), '#ffd060', 0.04, 0.6)
    cv.shape(ell(cx, cy, r), agrad('#fff4b0', '#c8901c', 40), bevel=0.03, depth=1.3, gloss=0.9, shadow=0.3, outline=0.6)
    cv.shape(ell(cx, cy, r * 0.72), rgrad(cx, cy, r * 0.72, '#f0e0ff', '#8a40e0'), bevel=0.02, depth=-1.0, gloss=0.5, shadow=0, outline=0.4)
    wv = [(cx - r * 0.5 + r * t, cy + r * 0.22 * math.sin(t * 2 * math.pi / 1.0 * 1.5)) for t in np.linspace(0, 1.0, 30)]
    cv.over('#ffffff', line(wv, mw(0.016, 0.007)) * 0.95)
    for (y0, y1) in ((0.80, 0.54), (0.64, 0.45)):
        arm = line([(1.05, y0 + 0.12), (0.76, y0), (cx + r * 0.92, y1)], mw(0.035, 0.016))
        cv.shape(arm, '#7a8088', bevel=0.01, gloss=0.6, shadow=0.35, outline=0.6)
    cv.shape(ell(0.76, 0.72, 0.025), '#9aa0a8', bevel=0.01, gloss=0.7, shadow=0, outline=0.5)
    return fin(cv, 'steel')


@reg
def hz_express_liner_berth():
    cv = Canvas(9131)
    K.space(cv, '#010104', nstars=40)
    bx, by, rx, ry = 0.70, 0.50, 0.09, 0.28
    cv.shape(rect(0.76, 0.12, XMAX + 0.1, 0.88), hgrad('#2a2e36', '#14161a', 0.76, 1.0), bevel=0.02, gloss=0.3, shadow=0.3, outline=0.6)
    cv.mul(lines([((0.76, y), (XMAX, y)) for y in (0.25, 0.40, 0.60, 0.75)], mw(0.008, 0.003)), 0.4)
    rm = sub(ell(bx, by, rx, ry), ell(bx, by, rx - 0.035, ry - 0.045))
    cv.shape(rm * (XN > bx), '#3a3e46', bevel=0.012, gloss=0.4, shadow=0.2, outline=0.6)
    f = liner(cv, 0.40, 0.52, 0.66, 3, col='#f6f8fa', trim='#d02a2a', win='#ffe0a0')
    tx, ty = f(-0.10, -0.01)
    cv.glow(ring(tx, ty, 0.03, 0.03, mw(0.012, 0.005)), '#ff5a5a', 0.02, 0.8)
    cv.over('#ffd0d0', ring(tx, ty, 0.03, 0.03, mw(0.010, 0.004)))
    cv.over('#ffd0d0', ell(tx, ty, 0.008))
    cv.shape(rm * (XN <= bx), '#5a5e66', bevel=0.012, gloss=0.5, shadow=0.3, outline=0.6)
    for i in range(16):
        a = math.radians(i * 360 / 16)
        glowdot(cv, bx + (rx - 0.017) * math.cos(a), by + (ry - 0.022) * math.sin(a), mw(0.009, 0.004), '#ff2a1a', g=3, strength=1.0)
    for (x, y) in ((0.82, 0.14), (0.82, 0.86), (0.95, 0.14), (0.95, 0.86)):
        glowdot(cv, x, y, mw(0.010, 0.005), '#ff2a1a', g=3, strength=0.9)
    return fin(cv, 'steel')


@reg
def hz_variable_gravity_resort():
    cv = Canvas(9132)
    K.space(cv, '#020208', nstars=50)
    cx = 0.5
    rings_ = [(0.74, 0.40, 0.12, '#4a7ae0', 0.055), (0.50, 0.28, 0.085, '#f0a030', 0.045), (0.27, 0.16, 0.05, '#f06a8a', 0.035)]
    for (y, rx, ry, c, tb) in rings_:
        m = sub(ell(cx, y, rx + tb / 2, ry + tb / 2), ell(cx, y, rx - tb / 2, ry - tb / 2 * 0.7))
        cv.shape(m * (YN < y), darken(c, 0.35), bevel=tb * 0.5, depth=1.3, gloss=0.4, shadow=0.1, outline=0.6)
    axm = line([(cx, 0.06), (cx, 0.94)], mw(0.024, 0.01))
    cv.shape(axm, '#c8d0dc', bevel=0.006, gloss=0.7, shadow=0.2, outline=0.55)
    for (y, rx, ry, c, tb) in rings_:
        sp = lines([((cx - rx, y), (cx + rx, y))], mw(0.010, 0.004))
        cv.shape(sp, '#8a96a4', bevel=0.003, shadow=0, outline=0.4)
        cv.shape(ell(cx, y, 0.03, 0.02), '#e8ecf0', bevel=0.01, gloss=0.6, shadow=0, outline=0.5)
    for (y, rx, ry, c, tb) in rings_:
        m = sub(ell(cx, y, rx + tb / 2, ry + tb / 2), ell(cx, y, rx - tb / 2, ry - tb / 2 * 0.7))
        cv.glow(m * (YN >= y), c, 0.02, 0.4)
        cv.shape(m * (YN >= y), c, bevel=tb * 0.5, depth=1.4, gloss=0.7, shadow=0.3, outline=0.6)
        nfig = 5
        for k in range(nfig):
            a = math.radians(30 + 120 * k / (nfig - 1))
            fx, fy = cx + rx * math.cos(a), y + ry * math.sin(a) - tb * 0.25
            fm = K.figure(fx, fy, tb * 1.6)
            cv.over('#1a1420', fm * 0.9)
    return fin(cv, 'steel')


@reg_splash
def hz_guild_of_harbour_pilots():
    cv = Canvas(9133)
    if ICON:
        K.interior(cv, '#060e2a', '#1e3270', 0.5, 0.52)
        for (p0, p1, fx) in (((0.30, 0.92), (0.80, 0.32), 1), ((0.70, 0.92), (0.20, 0.32), -1)):
            cv.shape(line([p0, p1], mw(0.026, 0.012)), '#c8a050', bevel=0.008, gloss=0.6, shadow=0.35, outline=0.6)
            x, y = p1
            fl = poly([(x, y), (x + fx * 0.17, y + 0.01), (x + fx * 0.16, y + 0.12), (x, y + 0.11)])
            half = poly([(x + fx * 0.085, y), (x + fx * 0.17, y + 0.01), (x + fx * 0.16, y + 0.12), (x + fx * 0.08, y + 0.115)])
            cv.shape(fl, '#f4f6f8', bevel=0.01, gloss=0.4, shadow=0.3, outline=0.55)
            cv.over('#c8302a', half * fl * 0.95)
        cx, cy = 0.5, 0.55
        gold = agrad('#fff0a0', '#b0801c', 40)
        sp = Z()
        for k in range(8):
            a = math.radians(k * 45 + 22.5)
            sp = union(sp, line([(cx + 0.08 * math.cos(a), cy + 0.08 * math.sin(a)), (cx + 0.36 * math.cos(a), cy + 0.36 * math.sin(a))], mw(0.03, 0.014)))
        knobs = Z()
        for k in range(8):
            a = math.radians(k * 45 + 22.5)
            knobs = union(knobs, ell(cx + 0.355 * math.cos(a), cy + 0.355 * math.sin(a), 0.035))
        cv.shape(union(sp, knobs), gold, bevel=0.012, gloss=0.7, shadow=0.35, outline=0.6)
        cv.shape(ring(cx, cy, 0.25, 0.25, mw(0.05, 0.025)), gold, bevel=0.018, depth=1.3, gloss=0.8, shadow=0.35, outline=0.6)
        cv.shape(ell(cx, cy, 0.12), '#0e1a40', bevel=0.02, depth=-1.0, gloss=0.3, shadow=0, outline=0.5)
        cv.glow(star(cx, cy, 0.10, 8, 0.4), '#ffffff', 0.04, 1.0)
        cv.shape(star(cx, cy, 0.10, 8, 0.4), '#ffffff', bevel=0.01, gloss=0.6, shadow=0, outline=0.3)
        return fin(cv, 'silver', 'silver')
    # splash: the pilot boat leads a liner along the lane of buoys to the harbour
    K.space(cv, '#02030a', neb='#0a1838', nstars=70)
    sun(cv, 1.12, 0.16, 0.012, size=0.05, k=0.8)
    wheel(cv, 0.04, 0.38, 0.27, k=0.42, tilt=-8, tube=0.035, col='#e8ecf0', spokes=6, hub=0.06, win='#ffe0a0')
    cv.glow(ell(0.04, 0.38, 0.05), '#ffe0a0', 0.05, 0.6)
    for i, t in enumerate(np.linspace(0, 1, 9)):
        for side in (-1, 1):
            x = 0.16 + (1.24 - 0.16) * t
            y = 0.38 + (0.70 - 0.38) * t + side * (0.04 + 0.13 * t)
            glowdot(cv, x, y, 0.004 + 0.006 * t, '#ffb040' if side < 0 else '#40ff90', g=4, strength=1.0)
    liner(cv, 0.98, 0.62, 0.62, 168, col='#eef0f4', trim='#2a4a8a', win='#ffe0a0', glowc='#ff7040')
    flare(cv, 1.30, 0.68, 10, 0.12, 0.03, '#a8c8ff', strength=0.6)
    bx, by = 0.48, 0.46
    f = T(bx, by, 166)
    cv.shape(lpoly(f, [(0.07, 0.0), (0.04, -0.02), (-0.06, -0.02), (-0.07, 0.0), (-0.06, 0.02), (0.04, 0.02)]), '#f4c430', bevel=0.01, gloss=0.6, shadow=0.3, outline=0.6)
    dm = ell(bx + 0.005, by - 0.025, 0.022, 0.018) * band(-1, by - 0.018)
    cv.shape(dm, '#a8d8ff', bevel=0.008, gloss=0.9, shadow=0, outline=0.5)
    cv.over('#1a1410', ell(bx + 0.005, by - 0.03, 0.007))
    cv.shape(line([(bx - 0.03, by - 0.015), (bx - 0.035, by - 0.075)], 0.004), '#c8d0da', bevel=0, shadow=0, outline=0.4)
    cv.glow(ell(bx - 0.035, by - 0.08, 0.006), '#ffffff', 0.04, 1.0)
    cv.glow(ell(bx - 0.035, by - 0.08, 0.006), '#ffe080', 0.12, 0.5)
    flare(cv, bx + 0.07, by + 0.02, 5, 0.05, 0.008, '#9fd8ff', strength=0.6)
    return fin(cv, 'silver', 'silver')


# ============================================================== BH: COMMONS - helpers
def goat(cv, x, base, s, d=1, col='#f4f0e6', dark='#b8ac98', horns='#8a7a60', sh=0.3):
    by = base - s * 0.55
    ow = mw(0.008, 0.004)
    legs = rects([(x + d * s * dx - s * 0.035, by + s * 0.05, x + d * s * dx + s * 0.035, base) for dx in (0.30, 0.20, -0.22, -0.32)])
    cv.shape(legs, dark, bevel=0.004, gloss=0.2, shadow=sh, outline=0.55, ow=ow)
    body = ell(x, by, s * 0.42, s * 0.21)
    neck = poly([(x + d * s * 0.22, by - s * 0.14), (x + d * s * 0.42, by - s * 0.46), (x + d * s * 0.56, by - s * 0.40), (x + d * s * 0.40, by - s * 0.0)])
    head = rot(ell(x + d * s * 0.56, by - s * 0.45, s * 0.15, s * 0.085), -d * 35, x + d * s * 0.56, by - s * 0.45)
    tail = poly([(x - d * s * 0.38, by - s * 0.12), (x - d * s * 0.50, by - s * 0.30), (x - d * s * 0.44, by - s * 0.08)])
    cv.shape(union(body, neck, head, tail), col, bevel=s * 0.08, gloss=0.3, shadow=sh, outline=0.55, ow=ow)
    ear = rot(ell(x + d * s * 0.46, by - s * 0.50, s * 0.09, s * 0.035), d * 20, x + d * s * 0.46, by - s * 0.50)
    cv.shape(ear, darken(col, 0.12), bevel=0.004, gloss=0.2, shadow=0, outline=0.45, ow=ow)
    if horns:
        hm = line([(x + d * s * 0.50, by - s * 0.55), (x + d * s * 0.42, by - s * 0.70), (x + d * s * 0.32, by - s * 0.72)], mw(0.018, 0.008) * s / 0.35)
        cv.shape(hm, horns, bevel=0.004, gloss=0.4, shadow=0, outline=0.45, ow=ow)
    beard = poly([(x + d * s * 0.62, by - s * 0.36), (x + d * s * 0.70, by - s * 0.36), (x + d * s * 0.66, by - s * 0.22)])
    cv.shape(beard, darken(col, 0.2), bevel=0.003, shadow=0, outline=0.4, ow=ow)
    cv.over('#1a1410', ell(x + d * s * 0.58, by - s * 0.48, s * 0.022))


def hen(cv, x, base, s, d=1, col='#f4ece0', sh=0.25):
    ow = mw(0.008, 0.004)
    cv.shape(lines([((x - s * 0.06, base - s * 0.2), (x - s * 0.08, base)), ((x + s * 0.06, base - s * 0.2), (x + s * 0.08, base))], mw(0.012, 0.005) * s / 0.2),
             '#e0a030', bevel=0.003, shadow=sh, outline=0.4, ow=ow)
    m = union(ell(x, base - s * 0.42, s * 0.34, s * 0.25), poly([(x - d * s * 0.2, base - s * 0.5), (x - d * s * 0.44, base - s * 0.88), (x - d * s * 0.36, base - s * 0.42)]),
              ell(x + d * s * 0.27, base - s * 0.72, s * 0.13))
    cv.shape(m, col, bevel=s * 0.1, gloss=0.3, shadow=sh, outline=0.55, ow=ow)
    cv.shape(ell(x + d * s * 0.27, base - s * 0.87, s * 0.08, s * 0.05), '#e02a2a', bevel=0.004, gloss=0.4, shadow=0, outline=0.4, ow=ow)
    cv.shape(poly([(x + d * s * 0.38, base - s * 0.74), (x + d * s * 0.50, base - s * 0.70), (x + d * s * 0.38, base - s * 0.66)]), '#f0a020', bevel=0.003, shadow=0, outline=0.4, ow=ow)
    cv.over('#1a1410', ell(x + d * s * 0.30, base - s * 0.75, s * 0.025))


def rabbit(cv, x, base, s, d=1, col='#c8bcb0', sh=0.25):
    ow = mw(0.008, 0.004)
    ears = union(rot(ell(x + d * s * 0.22, base - s * 0.82, s * 0.06, s * 0.20), d * 15, x + d * s * 0.22, base - s * 0.7),
                 rot(ell(x + d * s * 0.32, base - s * 0.84, s * 0.06, s * 0.20), -d * 5, x + d * s * 0.32, base - s * 0.7))
    m = union(ell(x, base - s * 0.30, s * 0.36, s * 0.28), ell(x + d * s * 0.32, base - s * 0.52, s * 0.18, s * 0.16), ears)
    cv.shape(m, col, bevel=s * 0.1, gloss=0.3, shadow=sh, outline=0.55, ow=ow)
    cv.shape(ell(x - d * s * 0.36, base - s * 0.34, s * 0.09), '#ffffff', bevel=0.004, shadow=0, outline=0.3, ow=ow)
    cv.over('#1a1410', ell(x + d * s * 0.38, base - s * 0.56, s * 0.03))


def flowers(cv, pts, cols, r, sh=0.15):
    """Clusters of round blossoms: pts [(x, y)], one colour per point (cycled)."""
    for i, (x, y) in enumerate(pts):
        c = cols[i % len(cols)]
        cv.shape(ell(x, y, r), c, bevel=r * 0.5, gloss=0.5, shadow=sh, outline=0.45, ow=mw(0.006, 0.003))
        cv.over(lighten(c, 0.5), ell(x - r * 0.25, y - r * 0.25, r * 0.3) * 0.7)


def floor_fill(cv, base, curve, col, dark, n=0.3):
    fl = blur((YN > smile(XN, base, curve)).astype(np.float32), 0.002)
    nz = noise(cv.rng, 16, 2)
    cv.over(np.clip(vgrad(col, dark, base - curve * 0.36, 1.0) * (1 - n / 2 + n * nz[..., None]), 0, 1), fl)
    return fl


def on_floor(x, base, curve):
    """(y, angle) of a point on a smile floor: things stand perpendicular to it."""
    y = smile(x, base, curve)
    slope = -2 * curve * (x - 0.5)
    return y, -math.degrees(math.atan(slope))


# ============================================================== BH: COMMONS
@reg
def hz_ring_playing_fields():
    cv = Canvas(9201)
    cv.fill(vgrad('#fff4d8', '#cfe6f8', 0.0, 0.8))
    roof = blur((YN < 0.15 - 1.1 * (XN - 0.5) ** 2).astype(np.float32), 0.002)
    cv.over(vgrad('#8a96a4', '#5a6672', 0.0, 0.15), roof)
    ws = blur((np.abs(YN - (0.075 - 1.1 * (XN - 0.5) ** 2)) < 0.022).astype(np.float32), 0.002) * roof
    cv.glow(ws, '#fff0c0', 0.02, 0.6)
    cv.over('#fffae8', ws)
    cv.mul(lines([((x, 0.0), (x, 0.16 - 1.1 * (x - 0.5) ** 2)) for x in np.arange(-0.3, 1.35, 0.12)], mw(0.008, 0.004)) * roof, 0.4)
    base, curve = 0.76, 1.35
    fl = blur((YN > smile(XN, base, curve)).astype(np.float32), 0.002)
    stripes = (np.sin(XN * 34) > 0).astype(np.float32)
    g = vgrad('#7ad85a', '#2f8a2a', 0.3, 1.0) * (0.9 + 0.12 * stripes[..., None])
    cv.over(np.clip(g, 0, 1), fl)
    lw = mw(0.012, 0.005)
    pm = union(line([(x, smile(x, base + 0.06, curve)) for x in np.linspace(XMIN - 0.1, XMAX + 0.1, 40)], lw),
               line([(0.5, base + 0.01), (0.5, 1.05)], lw), ring(0.5, base + 0.13, 0.12, 0.05, lw))
    cv.over('#ffffff', pm * fl * 0.9)
    for gx in (0.11, 0.89):
        gy, ga = on_floor(gx, base + 0.03, curve)
        gm = rot(sub(rect(gx - 0.07, gy - 0.10, gx + 0.07, gy), rect(gx - 0.055, gy - 0.087, gx + 0.055, gy + 0.01)), ga, gx, gy)
        cv.shape(gm, '#ffffff', bevel=0.004, gloss=0.4, shadow=0.25, outline=0.5)
    for (x, d, c) in ((0.30, 1, '#e83a2a'), (0.70, -1, '#2a5ae0'), (0.18, 1, '#e83a2a')):
        y, a = on_floor(x, base + 0.08, curve)
        pfig(cv, x, y, 0.20, d=d, body=c, legs='#ffffff', arm=60, arm2=-40, stride=0.35, lean=0.2, ang=a, sh=0.2)
    path = cbez((0.33, 0.66), (0.38, 0.20), (0.60, 0.16), (0.64, 0.36), 26)
    cv.add('#ffffff', dots([(x, y, mw(0.010, 0.004)) for (x, y) in path[1:-3:2]]) * 0.95)
    ball(cv, 0.64, 0.36, 0.045, '#ffffff')
    cv.over('#1a1a1a', union(regpoly(0.65, 0.36, 0.015, 5), ell(0.615, 0.335, 0.008), ell(0.67, 0.39, 0.008)) * 0.8)
    return fin(cv, 'steel')


@reg
def hz_spin_bathhouse():
    cv = Canvas(9202)
    cv.fill(vgrad('#7a3e26', '#3a1a10'))
    vm = blur((YN < 0.42 - 0.9 * (XN - 0.5) ** 2).astype(np.float32), 0.002)
    cv.over(vgrad('#4a2416', '#6a3420', 0.0, 0.4), vm)
    wins = Z()
    for k in range(-4, 5):
        x = 0.5 + k * 0.17
        y = 0.20 - 0.9 * (x - 0.5) ** 2 + 0.02
        wins = union(wins, union(rect(x - 0.05, y - 0.03, x + 0.05, y + 0.07), ell(x, y - 0.03, 0.05, 0.05) * band(-1, y - 0.03)))
    win_space(cv, wins, '#02030a', '#0c1838', 90)
    cv.shape(np.clip(blur(wins, 0.003) * 1.6 - wins, 0, 1), '#c8784a', bevel=0.004, gloss=0.4, shadow=0, outline=0.3)
    cv.shape(rects([(0.0, 0.30, 0.07, 1.0), (0.93, 0.30, 1.0, 1.0)]) if not WIDE else rects([(-0.2, 0.30, -0.13, 1.0), (1.13, 0.30, 1.2, 1.0)]),
             '#e0a070', bevel=0.02, gloss=0.4, shadow=0.35, outline=0.55)
    # tiled steps round the pool
    for (rx, ry, c) in ((0.56, 0.22, '#b85a32'), (0.50, 0.19, '#d07a48'), (0.44, 0.16, '#e09a62')):
        cv.shape(ell(0.5, 0.74, rx, ry), c, bevel=0.012, gloss=0.4, shadow=0.35, outline=0.55)
    tm = Z()
    for k in range(24):
        a = math.radians(k * 15)
        tm = union(tm, line([(0.5 + 0.44 * math.cos(a), 0.74 + 0.16 * math.sin(a)), (0.5 + 0.56 * math.cos(a), 0.74 + 0.22 * math.sin(a))], mw(0.006, 0.003)))
    cv.mul(tm, 0.3)
    pool = ell(0.5, 0.75, 0.38, 0.12)
    cv.shape(pool, rgrad(0.5, 0.72, 0.4, '#7af0e8', '#0a8a9a'), bevel=0.02, depth=-1.2, gloss=0.6, shadow=0, outline=0.6)
    rip = Z()
    for (x, y) in ((0.36, 0.74), (0.62, 0.77)):
        rip = union(rip, ring(x, y, 0.06, 0.02, mw(0.008, 0.003)))
    cv.add('#ffffff', rip * pool * 0.6)
    for (x, y, sk, hr) in ((0.36, 0.735, '#c89a74', '#2a1a10'), (0.62, 0.765, '#7a4a2a', '#1a1010')):
        cv.shape(ell(x, y - 0.025, 0.028, 0.032), sk, bevel=0.01, gloss=0.3, shadow=0, outline=0.5)
        cv.shape(ell(x, y - 0.04, 0.028, 0.02) * band(-1, y - 0.035), hr, bevel=0.006, shadow=0, outline=0.3)
    stm = Z()
    for (x, y, r) in ((0.30, 0.58, 0.07), (0.42, 0.52, 0.09), (0.58, 0.55, 0.08), (0.70, 0.60, 0.06), (0.50, 0.42, 0.07), (0.36, 0.40, 0.05)):
        stm = union(stm, ell(x, y, r))
    cv.add('#fff8f0', blur(stm, 0.03) * 0.45)
    return fin(cv, 'steel')


@reg
def hz_commons_kitchen():
    cv = Canvas(9203)
    cv.fill(vgrad('#4a2a14', '#1a0c06'))
    for k in range(5):
        cv.shape(arc(0.5, 0.62, 0.62 - k * 0.07, 0.62 - k * 0.06, 180, 360, mw(0.018, 0.008)), '#6a4022', bevel=0.004, gloss=0.4, shadow=0, outline=0.4)
    cv.shape(rect(0.08, 0.34, 0.92, 0.50), '#2a2a30', bevel=0.012, gloss=0.4, shadow=0.35, outline=0.6)
    cv.shape(rect(0.06, 0.32, 0.94, 0.35), '#5a5a62', bevel=0.006, gloss=0.6, shadow=0, outline=0.5)
    cv.add('#ff7a20', rects([(0.14 + k * 0.2, 0.44, 0.24 + k * 0.2, 0.47) for k in range(4)]) * 0.6)
    for (x, r) in ((0.22, 0.07), (0.44, 0.06), (0.66, 0.075), (0.84, 0.05)):
        pm = union(rect(x - r, 0.33 - r * 1.1, x + r, 0.33), ell(x, 0.33, r, r * 0.25))
        cv.shape(pm, hgrad('#ffb070', '#8a4018', x - r, x + r), bevel=0.01, gloss=0.8, shadow=0.3, outline=0.55, grad=0)
        cv.shape(ell(x, 0.33 - r * 1.1, r, r * 0.25), '#c86a2a', bevel=0.006, gloss=0.6, shadow=0, outline=0.45)
        cv.add('#fff4ea', blur(union(ell(x - 0.01, 0.20 - r, r * 0.6, r), ell(x + 0.02, 0.12 - r, r * 0.5, r * 0.9)), 0.02) * 0.4)
    tb = poly([(0.10, 1.05), (0.90, 1.05), (0.62, 0.54), (0.38, 0.54)])
    n = noise(cv.rng, 18, 2)
    cv.shape(tb, np.clip(vgrad('#c88a4a', '#7a4a20', 0.54, 1.0) * (0.85 + 0.3 * n[..., None]), 0, 1), bevel=0.012, gloss=0.4, shadow=0.45, outline=0.6)
    for t in (0.05, 0.25, 0.45, 0.65, 0.85):
        y = 0.56 + (1.0 - 0.56) * t ** 1.4
        w = 0.24 + (0.80 - 0.24) * t ** 1.4
        for sg in (-1, 1):
            x = 0.5 + sg * w * 0.30
            r = 0.022 + 0.05 * t ** 1.4
            cv.shape(ell(x, y, r, r * 0.45), '#f8f4ec', bevel=r * 0.3, gloss=0.6, shadow=0.25, outline=0.5, ow=mw(0.006, 0.003))
            cv.over('#c8784a', ell(x, y, r * 0.5, r * 0.22) * 0.8)
    for x in (0.26, 0.5, 0.74):
        cv.shape(line([(x, -0.02), (x, 0.12)], mw(0.008, 0.003)), '#1a1a1a', bevel=0, shadow=0, outline=0.3)
        sh = poly([(x - 0.06, 0.18), (x - 0.025, 0.11), (x + 0.025, 0.11), (x + 0.06, 0.18)])
        cv.add('#ffb050', blur(poly([(x - 0.05, 0.18), (x + 0.05, 0.18), (x + 0.16, 0.62), (x - 0.16, 0.62)]), 0.03) * 0.25)
        cv.glow(ell(x, 0.18, 0.04, 0.015), '#ffc060', 0.06, 0.9)
        cv.shape(sh, '#d8783a', bevel=0.008, gloss=0.7, shadow=0.2, outline=0.55)
        cv.over('#fff0b0', ell(x, 0.18, 0.04, 0.012))
    return fin(cv, 'steel')


@reg
def hz_arrivals_hostel():
    cv = Canvas(9204)
    cv.fill(vgrad('#a8c4e0', '#6a8ab0'))
    cush = []
    for i in range(-2, 9):
        for j in range(8):
            x0 = i * 0.13 + (0.065 if j % 2 else 0)
            cush.append((x0 + 0.008, j * 0.13 + 0.008, x0 + 0.122, j * 0.13 + 0.122))
    cm = Z()
    for r_ in cush:
        cm = union(cm, rrect(*r_, 0.03))
    cv.shape(cm, '#b8d0e8', bevel=0.03, depth=1.2, gloss=0.3, shadow=0, outline=0.25, ow=mw(0.008, 0.004))
    wm = ell(0.68, 0.30, 0.20)
    win_hab(cv, wm, 0.68, 0.30, 0.20)
    cv.shape(ring(0.68, 0.30, 0.20, 0.20, mw(0.04, 0.02)), '#f4f0e6', bevel=0.012, gloss=0.6, shadow=0.35, outline=0.55)
    for (x0, y0, x1, y1) in ((0.08, 0.18, 0.30, 0.22), (0.86, 0.60, 0.90, 0.86), (0.10, 0.48, 0.14, 0.62)):
        cv.shape(rrect(x0, y0, x1, y1, 0.02), '#f0c040', bevel=0.012, gloss=0.6, shadow=0.35, outline=0.55)
    bunk = rrect(0.02, 0.62, 0.80, 0.94, 0.04)
    cv.shape(bunk, '#7a96b8', bevel=0.02, gloss=0.3, shadow=0.45, outline=0.6)
    cv.shape(rrect(0.05, 0.64, 0.77, 0.74, 0.03), '#f4ecd8', bevel=0.02, gloss=0.3, shadow=0.2, outline=0.5)
    for k, c in enumerate(('#f4ecd8', '#e8dcc0', '#f8f2e4')):
        y = 0.62 - k * 0.045
        bl = rrect(0.40 + k * 0.01, y - 0.05, 0.70 - k * 0.01, y, 0.015)
        cv.shape(bl, c, bevel=0.012, gloss=0.3, shadow=0.3, outline=0.55)
        cv.over('#4a7ab8', rect(0.40, y - 0.032, 0.70, y - 0.020) * bl * 0.85)
    cv.shape(rrect(0.08, 0.56, 0.30, 0.64, 0.03), '#ffffff', bevel=0.02, gloss=0.3, shadow=0.25, outline=0.5)
    cv.shape(rect(0.16, 0.74, 0.70, 0.76) * bunk, '#5a7aa0', bevel=0, shadow=0, outline=0.3)
    return fin(cv, 'steel')


@reg
def hz_reconditioning_gymnasium():
    cv = Canvas(9205)
    cv.fill(vgrad('#5a636e', '#2e343c', 0.0, 0.7))
    rib = Z()
    for k in range(-3, 4):
        rib = union(rib, line([(0.5 + k * 0.18, -0.05), (0.5 + k * 0.22, smile(0.5 + k * 0.22, 0.80, 1.5))], mw(0.012, 0.006)))
    cv.mul(rib, 0.25)
    cv.add('#fff0d0', blur(rect(XMIN, 0.0, XMAX, 0.06), 0.03) * 0.4)
    base, curve = 0.82, 1.5
    floor_fill(cv, base, curve, '#9aa2ac', '#4a525c', 0.2)
    for (x, d) in ((0.12, 1), (0.88, -1)):
        y, a = on_floor(x, base, curve)
        mach = union(rect(x - 0.035, y - 0.30, x - 0.005, y), rect(x - 0.10, y - 0.04, x + 0.08, y), rect(x - 0.035, y - 0.30, x + 0.07, y - 0.27))
        cv.shape(rot(mach, a, x, y), '#f0782a', bevel=0.008, gloss=0.5, shadow=0.35, outline=0.6)
        cv.shape(rot(rects([(x + 0.04, y - 0.22, x + 0.07, y - 0.10)]), a, x, y), '#3a3e46', bevel=0.006, gloss=0.5, shadow=0.2, outline=0.5)
    ty = smile(0.48, base, curve)
    cv.shape(rects([(0.28, ty - 0.27, 0.31, ty - 0.02), (0.65, ty - 0.27, 0.68, ty - 0.02)]), '#f0782a', bevel=0.006, gloss=0.5, shadow=0.35, outline=0.6)
    cv.shape(poly([(0.26, ty - 0.06), (0.70, ty - 0.06), (0.72, ty + 0.0), (0.24, ty + 0.0)]), '#2a2e34', bevel=0.008, gloss=0.4, shadow=0.4, outline=0.6)
    cv.shape(rect(0.62, ty - 0.20, 0.68, ty - 0.06), '#3a3e46', bevel=0.006, gloss=0.4, shadow=0.2, outline=0.5)
    cv.glow(rect(0.625, ty - 0.19, 0.675, ty - 0.15), '#40ff90', 0.01, 0.6)
    pfig(cv, 0.47, ty - 0.055, 0.40, d=1, body='#3a6ad0', legs='#2a2a3a', skin='#c89a74', hair='#3a2010', arm=60, arm2=-50, stride=0.35, lean=0.15, sh=0.2)
    straps = lines([((0.30, ty - 0.24), (0.45, ty - 0.27)), ((0.665, ty - 0.24), (0.50, ty - 0.27))], mw(0.016, 0.007))
    cv.shape(straps, '#ffb030', bevel=0.003, gloss=0.5, shadow=0.15, outline=0.45)
    tab = rot(rrect(0.70, 0.52, 0.78, 0.60, 0.01), 10, 0.74, 0.56)
    cv.glow(tab, '#5ae8ff', 0.02, 0.6)
    pfig(cv, 0.82, 1.02, 0.50, d=-1, body='#f4f6f8', legs='#e8eaee', skin='#7a4a2a', hair='#1a1010', arm=(60, 100), sh=0.3, extra=[(tab, '#2a4a6a')])
    cv.over('#8af0ff', rot(rrect(0.71, 0.53, 0.77, 0.59, 0.008), 10, 0.74, 0.56) * 0.9)
    return fin(cv, 'steel')


@reg
def hz_elders_hall():
    cv = Canvas(9206)
    n = noise(cv.rng, 30, 2)
    cv.fill(np.clip(vgrad('#8a5a32', '#4a2a14') * (0.9 + 0.2 * n[..., None]), 0, 1))
    cv.mul(lines([((x, 0.0), (x, 1.0)) for x in np.arange(-0.3, 1.3, 0.1)], mw(0.006, 0.003)), 0.25)
    wm = ell(0.5, 0.27, 0.19)
    win_space(cv, wm, '#03051a', '#16224a', 120)
    K.planet(cv, 0.58, 0.20, 0.045, 'earth')
    cv.shape(ring(0.5, 0.27, 0.19, 0.19, mw(0.04, 0.02)), '#c8905a', bevel=0.012, gloss=0.5, shadow=0.35, outline=0.6)
    cv.add('#ffb860', blur(ell(0.5, 0.70, 0.5, 0.25), 0.05) * 0.25)
    bust(cv, 0.50, 0.70, 0.36, body='#e8c040', skin='#e8c0a0', hair='#8a4a1a', arm=60)
    bust(cv, 0.16, 0.92, 0.62, body='#6a3a7a', skin='#c89a74', hair='#e8e8e8', d=1, arm=(70, 100))
    bust(cv, 0.84, 0.92, 0.62, body='#2a6a6a', skin='#7a4a2a', hair='#d8d8d8', d=-1, arm=(70, 100))
    tb = ell(0.5, 0.78, 0.36, 0.10)
    cv.shape(shift(tb, 0, 0.04), '#3a1e0a', bevel=0.01, gloss=0.2, shadow=0.45, outline=0.6)
    cv.shape(tb, '#a86a36', bevel=0.015, gloss=0.4, shadow=0, outline=0.6)
    bd = poly([(0.34, 0.77), (0.48, 0.705), (0.66, 0.74), (0.52, 0.81)])
    lu = (XN - 0.34)
    chk = ((np.floor((XN - 0.34) * 40 + (YN - 0.77) * 30) + np.floor((XN - 0.34) * 18 - (YN - 0.77) * 60)) % 2)
    cv.shape(bd, '#f0e0c0', bevel=0.006, gloss=0.3, shadow=0.3, outline=0.55)
    cv.over('#5a3418', bd * chk * 0.85)
    for (x, y, c) in ((0.43, 0.745, '#f8f8f0'), (0.47, 0.77, '#f8f8f0'), (0.55, 0.735, '#1a1a1a'), (0.58, 0.765, '#1a1a1a'), (0.50, 0.755, '#1a1a1a')):
        cv.shape(ell(x, y, 0.016, 0.01), c, bevel=0.005, gloss=0.6, shadow=0.2, outline=0.4, ow=mw(0.006, 0.003))
    return fin(cv, 'steel')


@reg
def hz_allotment_terraces():
    cv = Canvas(9207)
    cv.fill(vgrad('#f4f8ff', '#d8e8f0', 0.0, 0.5))
    cx, cy = 0.5, -0.35
    d = np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2)
    radii = [0.55, 0.66, 0.77, 0.88, 0.99, 1.10, 1.22]
    for i in range(len(radii) - 1):
        r0, r1 = radii[i], radii[i + 1]
        m = ((d > r0) & (d < r1)).astype(np.float32)
        t = i / (len(radii) - 1)
        soil = ((d > r0 + (r1 - r0) * 0.25) & (d < r1 - 0.012)).astype(np.float32)
        ang = np.degrees(np.arctan2(YN - cy, XN - cx))
        rows = (np.sin(d * 2 * math.pi / 0.024) > 0.0).astype(np.float32) * (np.abs(np.sin(np.radians(ang) * (28 + i * 4))) > 0.12)
        cv.over(mix('#b8ae9a', '#e8e4dc', 0.3 * (1 - t)), blur(m, 0.002))
        cv.over(mix('#5a3418', '#9a8064', 0.2 * (1 - t)), blur(soil, 0.002))
        cv.over(mix('#3aa82a', '#9ad88a', 0.2 * (1 - t)), blur(soil * rows * ((d > r0 + (r1 - r0) * 0.35)).astype(np.float32), 0.003) * 0.95)
        cv.mul(blur(((d > r1 - 0.012) & (d < r1)).astype(np.float32), 0.002), 0.35)
    for (a, i) in ((-62, 3), (-110, 2), (-82, 1), (-125, 4), (-48, 5)):
        r = (radii[i] + radii[i + 1]) / 2
        x, y = cx + r * math.cos(math.radians(-a)), cy + r * math.sin(math.radians(-a))
        s = 0.07 + 0.014 * i
        rot_a = 90 + a
        th = math.degrees(math.atan2(-(cx - x), -(cy - y)))
        wall_ = rect(x - s * 0.5, y - s * 0.6, x + s * 0.5, y)
        roof_ = poly([(x - s * 0.66, y - s * 0.58), (x, y - s * 1.0), (x + s * 0.66, y - s * 0.58)])
        cv.shape(rot(wall_, th, x, y), ['#e8d0a0', '#d8e0e8', '#f0e0c0', '#e0c8a8', '#d8d8c8'][i % 5], bevel=0.006, gloss=0.3, shadow=0.35, outline=0.6)
        cv.shape(rot(roof_, th, x, y), ['#c84a2a', '#3a6aa8', '#2a7a4a', '#a83a3a', '#5a5aa8'][i % 5], bevel=0.006, gloss=0.4, shadow=0.2, outline=0.6)
        cv.over('#3a2410', rot(rect(x - s * 0.12, y - s * 0.38, x + s * 0.12, y), th, x, y) * 0.9)
    cv.add('#ffffff', blur(rect(XMIN, -0.1, XMAX, 0.05), 0.06) * 0.3)
    can = union(rrect(0.36, 0.80, 0.46, 0.88, 0.01), line([(0.46, 0.82), (0.54, 0.76)], mw(0.016, 0.007)), arc(0.41, 0.80, 0.04, 0.04, 180, 360, mw(0.014, 0.006)))
    pfig(cv, 0.22, 1.06, 0.62, d=1, body='#3a7a3a', legs='#5a4a3a', skin='#e8c0a0', hair='#a86a2a', arm=(60, 70), sh=0.3, extra=[(can, '#9aa4ae')])
    cv.add('#a8d8ff', dots([(0.56 + 0.012 * k, 0.78 + 0.025 * k, mw(0.008, 0.004)) for k in range(4)]) * 0.9)
    return fin(cv, 'steel')


@reg
def hz_flower_market():
    cv = Canvas(9208)
    cv.fill(vgrad('#e8eef4', '#a8b4c0', 0.0, 0.6))
    for k in range(6):
        cv.shape(arc(0.5, 0.75, 0.90 - k * 0.10, 0.70 - k * 0.07, 180, 360, mw(0.014, 0.006)), '#f4f8fc', bevel=0.004, gloss=0.5, shadow=0.15, outline=0.35)
    cv.mul(lines([((0.5, 0.75), (0.5 + 1.2 * math.cos(math.radians(a)), 0.75 + 1.0 * math.sin(math.radians(a)))) for a in range(190, 360, 20)], mw(0.008, 0.003)) * (YN < 0.6), 0.15)
    cv.over(vgrad('#8a929a', '#5a6068', 0.6, 1.0), band(0.62, 1.05))
    cols = ['#e8302a', '#ffd020', '#f070b0', '#8a4ad0', '#ff8a20', '#ffffff', '#e04a6a', '#40a0e0']
    rg = cv.rng
    for (y, s, xs) in ((0.62, 0.7, np.arange(-0.22, 1.25, 0.15)), (0.86, 1.0, np.arange(-0.18, 1.25, 0.22))):
        for i, x in enumerate(xs):
            bw = 0.055 * s
            stems = lines([((x + bw * (rg.random() - 0.5), y - 0.06 * s), (x + bw * 1.6 * (rg.random() - 0.5), y - 0.16 * s)) for _ in range(6)], mw(0.008, 0.004))
            cv.shape(stems, '#3a8a3a', bevel=0, shadow=0, outline=0.3)
            pts = [(x + bw * 2.4 * (rg.random() - 0.5), y - 0.11 * s - 0.10 * s * rg.random()) for _ in range(10)]
            flowers(cv, pts, [cols[(i * 3 + k) % len(cols)] for k in range(2)] * 5, 0.034 * s)
            bk = poly([(x - bw, y - 0.08 * s), (x + bw, y - 0.08 * s), (x + bw * 0.8, y + 0.02), (x - bw * 0.8, y + 0.02)])
            cv.shape(bk, hgrad('#dfe6ec', '#7a848e', x - bw, x + bw), bevel=0.008, gloss=0.6, shadow=0.35, outline=0.55, grad=0)
    return fin(cv, 'steel')


@reg
def hz_tutorial_hall():
    cv = Canvas(9209)
    cv.fill(vgrad('#1c2a5a', '#0e1630'))
    wm = ell(0.26, 0.28, 0.17)
    win_hab(cv, wm, 0.26, 0.28, 0.17)
    cv.shape(ring(0.26, 0.28, 0.17, 0.17, mw(0.035, 0.018)), '#a87a4a', bevel=0.01, gloss=0.5, shadow=0.35, outline=0.6)
    cv.shape(line([(0.62, -0.02), (0.62, 0.20)], mw(0.008, 0.003)), '#0a0a0a', bevel=0, shadow=0, outline=0.3)
    cv.add('#ffc870', blur(poly([(0.56, 0.24), (0.68, 0.24), (0.86, 0.72), (0.38, 0.72)]), 0.04) * 0.30)
    cv.glow(ell(0.62, 0.25, 0.06, 0.02), '#ffc060', 0.08, 0.9)
    cv.shape(poly([(0.55, 0.26), (0.59, 0.19), (0.65, 0.19), (0.69, 0.26)]), '#e8b040', bevel=0.008, gloss=0.7, shadow=0.2, outline=0.55)
    bust(cv, 0.80, 0.80, 0.56, body='#6a2a2a', skin='#c89a74', hair='#c8c8c8', d=-1, arm=(110, 140))
    bust(cv, 0.18, 0.86, 0.50, body='#2a7a5a', skin='#7a4a2a', hair='#1a1010', d=1, arm=(70, 100))
    bust(cv, 0.44, 0.80, 0.42, body='#e0a030', skin='#e8c0a0', hair='#8a4a1a', d=1, arm=(70, 100))
    tb = rect(XMIN - 0.1, 0.70, XMAX + 0.1, 1.05)
    cv.shape(tb, vgrad('#a86a36', '#5a3418', 0.7, 1.0), bevel=0.012, gloss=0.4, shadow=0.45, outline=0.6)
    X.book(cv, 0.26, 0.78, 0.26, cover='#8a2a2a')
    X.book(cv, 0.72, 0.79, 0.24, cover='#2a4a8a')
    tab = rot(rrect(0.44, 0.74, 0.56, 0.82, 0.01), 8, 0.5, 0.78)
    cv.glow(tab, '#5ad8ff', 0.03, 0.8)
    cv.shape(tab, '#9af0ff', bevel=0.006, gloss=0.8, shadow=0.3, outline=0.55)
    return fin(cv, 'steel')


@reg
def hz_quiet_sleep_quarters():
    cv = Canvas(9210)
    cv.fill(vgrad('#121c3a', '#070c1c'))
    cells = [(0.20, 0.14, 0.80, 0.66), (-0.48, 0.14, 0.12, 0.66), (0.88, 0.14, 1.48, 0.66), (0.20, 0.74, 0.80, 1.26), (-0.48, 0.74, 0.12, 1.26), (0.88, 0.74, 1.48, 1.26)]
    for i, (x0, y0, x1, y1) in enumerate(cells):
        fr = rrect(x0 - 0.04, y0 - 0.04, x1 + 0.04, y1 + 0.04, 0.06)
        cv.shape(fr, '#5a6680', bevel=0.03, depth=1.2, gloss=0.3, shadow=0.3, outline=0.55)
        inn = rrect(x0, y0, x1, y1, 0.04)
        cv.shape(inn, '#1a2440', bevel=0.02, depth=-1.0, gloss=0.2, shadow=0, outline=0.4)
        gx, gy = x1 - 0.07, y0 + 0.07
        cv.glow(ell(gx, gy, 0.03), '#6ae8ff', 0.03, 0.6)
        cv.shape(ell(gx, gy, 0.03), '#2a4a5a', bevel=0.006, gloss=0.4, shadow=0, outline=0.4)
        cv.add('#a8f4ff', rects([(gx - 0.022, gy - 0.016 + k * 0.012, gx + 0.022, gy - 0.010 + k * 0.012) for k in range(3)]) * ell(gx, gy, 0.026) * 0.8)
        if i == 0:
            cv.add('#ffd8a0', blur(ell(0.42, 0.30, 0.18, 0.10), 0.04) * 0.15)
            bag = union(rrect(0.28, 0.36, 0.70, 0.56, 0.10), ell(0.66, 0.46, 0.08, 0.10))
            cv.shape(bag, '#3a5aa8', bevel=0.04, depth=1.2, gloss=0.4, shadow=0.35, outline=0.55)
            cv.mul(lines([((x, 0.37), (x, 0.55)) for x in (0.38, 0.47, 0.56)], mw(0.008, 0.003)) * bag, 0.3)
            cv.shape(ell(0.27, 0.45, 0.065, 0.07), '#c89a74', bevel=0.02, gloss=0.3, shadow=0.2, outline=0.55)
            cv.shape(ell(0.25, 0.43, 0.065, 0.055) * band(-1, 0.43), '#3a2010', bevel=0.01, gloss=0.2, shadow=0, outline=0.3)
            cv.over('#3a2010', lines([((0.25, 0.465), (0.285, 0.47))], mw(0.008, 0.003)))
            cur = poly([(0.62, 0.14), (0.80, 0.14), (0.80, 0.66), (0.70, 0.66), (0.66, 0.40)])
        else:
            cur = poly([(x0, y0), (x0 + (x1 - x0) * 0.6, y0), (x0 + (x1 - x0) * 0.55, y1), (x0, y1)])
        folds = (np.sin(XN * 120) * 0.5 + 0.5)[..., None]
        cv.shape(cur, np.clip(full3('#9aa4b8') * (0.75 + 0.35 * folds), 0, 1), bevel=0.01, gloss=0.2, shadow=0.35, outline=0.55, grad=0)
    return fin(cv, 'steel')


@reg_splash
def hz_college_of_habitat_physicians():
    cv = Canvas(9211)
    if ICON:
        K.space(cv, '#060816', nstars=50)
        wheel(cv, 0.52, 0.50, 0.40, k=0.40, tilt=-8, tube=0.05, col='#c8d0da', spokes=6, hub=0.0, win='#ffe0a0')
        sh = poly([(0.30, 0.20), (0.74, 0.20), (0.74, 0.54), (0.52, 0.90), (0.30, 0.54)])
        sh = union(sh, ell(0.52, 0.56, 0.22, 0.30) * band(0.5, 2) * poly([(0.30, 0.50), (0.74, 0.50), (0.52, 0.90)]))
        cv.shape(sh, agrad('#e0302a', '#6a0a10', 50), bevel=0.03, depth=1.3, gloss=0.5, shadow=0.45, outline=0.65)
        cv.shape(sub(sh, shrink(sh, 0.025)), agrad('#fff0a0', '#a87018', 40), bevel=0.008, gloss=0.8, shadow=0, outline=0.3)
        gold = agrad('#fff0a0', '#a87018', 40)
        cv.shape(line([(0.52, 0.26), (0.52, 0.80)], mw(0.032, 0.014)), gold, bevel=0.01, gloss=0.8, shadow=0.3, outline=0.55)
        snake = [(0.52 + 0.075 * math.sin(t * 2.6 * math.pi), 0.74 - 0.44 * t) for t in np.linspace(0, 1, 40)]
        cv.shape(line(snake, mw(0.028, 0.012)), '#f8e8a0', bevel=0.008, gloss=0.8, shadow=0.3, outline=0.6)
        cv.shape(ell(0.52 + 0.075 * math.sin(2.6 * math.pi) + 0.012, 0.29, 0.03, 0.02), '#f8e8a0', bevel=0.008, gloss=0.8, shadow=0.2, outline=0.6)
        return fin(cv, 'silver', 'silver')
    # splash: the graduation in the colonnaded hall, the floor curving up behind
    cv.fill(vgrad('#04061a', '#14204a', 0.0, 0.5))
    stars_in(cv, (YN < 0.5).astype(np.float32), 120)
    win_hab(cv, rect(XMIN - 0.1, 0.30, XMAX + 0.1, 0.80), 0.5, 0.52, 0.55, land='#6aa04a', sky=('#e8eef8', '#c8d8e8'), far=False, k=0.5)
    cv.over('#efe8dc', rect(XMIN - 0.1, 0.0, XMAX + 0.1, 0.07))
    vlt = Z()
    for x in np.arange(-0.25, 1.30, 0.25):
        vlt = union(vlt, sub(ell(x, 0.32, 0.125, 0.25), ell(x, 0.32, 0.105, 0.23)) * band(-1, 0.32))
    cv.shape(union(vlt, rect(XMIN - 0.1, 0.0, XMAX + 0.1, 0.06)), '#f4f0e8', bevel=0.01, gloss=0.4, shadow=0.3, outline=0.55)
    cols_ = rects([(x - 0.025, 0.30, x + 0.025, 0.82) for x in np.arange(-0.125, 1.30, 0.25)])
    cv.shape(cols_, hgrad('#ffffff', '#c8c0b0', -0.2, 1.2), bevel=0.012, gloss=0.5, shadow=0.4, outline=0.6)
    for x in np.arange(0.0, 1.30, 0.5):
        bn = poly([(x - 0.06, 0.08), (x + 0.06, 0.08), (x + 0.06, 0.30), (x, 0.26), (x - 0.06, 0.30)])
        cv.shape(bn, '#a01a20', bevel=0.008, gloss=0.4, shadow=0.35, outline=0.55)
        cv.shape(line([(x, 0.12), (x, 0.24)], 0.006), '#f0c850', bevel=0.003, gloss=0.6, shadow=0, outline=0.3)
    cv.over(vgrad('#efe6d6', '#a89a84', 0.80, 1.0), band(0.82, 1.05))
    row = list(enumerate(np.arange(-0.20, 1.25, 0.12)))
    for i, x in row[1::2] + row[0::2]:                                     # the taller ones behind
        s, b_ = (0.40, 0.925) if i % 2 else (0.36, 0.985)
        sk, hc, wear = KP.who(x, 7)
        chief = i == 6
        r = KP.stand(cv, x, b_, s, KP.vary('#ebe6dc', i, 0.03) if not chief else '#a02028', robe=True, front=True, skin=sk, hairc=hc, kind=wear, trim='#2a7a6a' if not chief else '#e8c050',
                     sh=0.32, d=1 if i % 4 < 2 else -1, ra=((0.19, 0.60), (0.10, 0.665)) if chief else None)
        (hx, hy), hr = r[4], r[5]
        cv.shape(poly([(hx - 0.86 * hr, hy - 0.50 * hr), (hx + 0.86 * hr, hy - 0.50 * hr), (hx + 0.80 * hr, hy - 1.05 * hr), (hx - 0.80 * hr, hy - 1.05 * hr)]), '#1c1c24', bevel=0.10 * hr, gloss=0.2, shadow=0,
                 outline=0.5, ow=0.003)
        cv.shape(poly([(hx - 1.62 * hr, hy - 1.08 * hr), (hx, hy - 0.80 * hr), (hx + 1.62 * hr, hy - 1.08 * hr), (hx, hy - 1.40 * hr)]), '#26262f', bevel=0.12 * hr, gloss=0.35, shadow=0.2, outline=0.5, ow=0.003)
        cv.shape(KP.tube([(hx, hy - 1.10 * hr), (hx + 1.10 * hr, hy - 1.00 * hr), (hx + 1.16 * hr, hy - 0.42 * hr)], [0.08 * hr, 0.08 * hr, 0.20 * hr]), '#e0b040', bevel=0.05 * hr, gloss=0.4, shadow=0, outline=0.3, ow=0.002)
        if chief:                                                          # the oath
            pl = rrect(x - 0.02 * s, b_ - 0.79 * s, x + 0.13 * s, b_ - 0.60 * s, 0.006 * s)
            cv.shape(pl, '#f6eed6', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.5, ow=0.003)
            cv.mul(lines([[(x + 0.005 * s, b_ - (0.76 - 0.03 * k) * s), (x + 0.105 * s, b_ - (0.76 - 0.03 * k) * s)] for k in range(5)], 0.002) * pl, 0.4)
    return fin(cv, 'silver', 'silver')


@reg
def hz_habitat_daylight_office():
    cv = Canvas(9212)
    cv.fill(vgrad('#2a3070', '#e88a8a', 0.0, 1.0))
    mir = poly([(0.40, 0.04), (0.98, 0.10), (0.92, 0.66), (0.34, 0.52)])
    cv.shape(mir, agrad('#fff0d8', '#d86a7a', 70), bevel=0.012, gloss=0.9, shadow=0.4, outline=0.6)
    cv.add('#ffe8c0', mir * blur(ell(0.78, 0.30, 0.18, 0.10), 0.05) * 0.8)
    cv.shape(sub(mir, shrink(mir, 0.02)), '#8a96a8', bevel=0.006, gloss=0.6, shadow=0, outline=0.4)
    cv.add('#ffffff', poly([(0.50, 0.08), (0.56, 0.085), (0.46, 0.50), (0.42, 0.49)], soft=2) * 0.3)
    cx, cy, R = 0.42, 0.58, 0.30
    cv.shape(ell(cx, cy, R), agrad('#fff0a0', '#a87018', 40), bevel=0.03, depth=1.3, gloss=0.8, shadow=0.45, outline=0.65)
    cv.shape(ell(cx, cy, R * 0.84), vgrad('#3a3a8a', '#1a1a40', cy - R, cy + R), bevel=0.02, depth=-1.0, gloss=0.3, shadow=0, outline=0.4)
    for k in range(12):
        a = math.radians(k * 30 - 90)
        x, y = cx + R * 0.66 * math.cos(a), cy + R * 0.66 * math.sin(a)
        if math.sin(a) < 0.01 or k in (3, 9):
            cv.glow(ell(x, y, 0.022), '#ffd040', 0.02, 0.6)
            cv.add('#ffe080', lines([((x - 0.035, y), (x + 0.035, y)), ((x, y - 0.035), (x, y + 0.035))], mw(0.008, 0.003)) * 0.8)
            cv.shape(ell(x, y, 0.02), '#ffd040', bevel=0.008, gloss=0.6, shadow=0, outline=0.4)
        else:
            cr = sub(ell(x, y, 0.024), ell(x + 0.012, y - 0.008, 0.022))
            cv.shape(cr, '#e8ecf4', bevel=0.006, gloss=0.6, shadow=0, outline=0.4)
    cv.shape(union(line([(cx, cy), (cx + 0.15, cy - 0.06)], mw(0.026, 0.011)), line([(cx, cy), (cx - 0.04, cy - 0.21)], mw(0.018, 0.008))),
             '#ffe080', bevel=0.006, gloss=0.8, shadow=0.3, outline=0.55)
    cv.shape(ell(cx, cy, 0.03), '#ffe080', bevel=0.01, gloss=0.8, shadow=0, outline=0.5)
    return fin(cv, 'steel')


@reg
def hz_hearing_clinic():
    cv = Canvas(9213)
    K.interior(cv, '#041c1e', '#0e4a4c', 0.44, 0.48)
    cx, cy = 0.42, 0.48
    pts, cells = [], []
    for t in np.linspace(0, 1, 120):
        a = t * 2.6 * 2 * math.pi
        r = 0.32 * (1 - t * 0.82)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a) * 0.95))
    sp = Z()
    for i in range(len(pts) - 1):
        t = i / len(pts)
        sp = union(sp, line([pts[i], pts[i + 1]], mw(0.075, 0.06) * (1 - t * 0.7) + 0.008))
    cv.glow(sp, '#3af0d8', 0.04, 0.6)
    cv.shape(sp, agrad('#fffaf0', '#7ad0c0', 40), bevel=0.025, depth=1.3, gloss=0.6, shadow=0.35, outline=0.6)
    for i in range(4, len(pts) - 6, 4):
        t = i / len(pts)
        x, y = pts[i]
        dx, dy = cx - x, cy - y
        dn = math.hypot(dx, dy) or 1
        cells.append((x + dx / dn * 0.014, y + dy / dn * 0.014, mw(0.016, 0.007) * (1 - t * 0.5)))
    cm = dots(cells)
    cv.glow(cm, '#ffd060', 0.012, 0.9)
    cv.add('#fff0a0', cm)
    hx, hy = 0.78, 0.72
    band_ = arc(hx, hy, 0.13, 0.13, 180, 360, mw(0.032, 0.014))
    cv.shape(band_, '#e8e0cc', bevel=0.01, gloss=0.6, shadow=0.35, outline=0.6)
    for sx in (-1, 1):
        cv.shape(rrect(hx + sx * 0.13 - 0.04, hy - 0.04, hx + sx * 0.13 + 0.04, hy + 0.08, 0.035), '#f4ecd8', bevel=0.02, gloss=0.6, shadow=0.35, outline=0.6)
        cv.shape(rrect(hx + sx * 0.13 - 0.03, hy - 0.025, hx + sx * 0.13 + 0.03, hy + 0.065, 0.025), '#d8b050', bevel=0.01, gloss=0.7, shadow=0, outline=0.4)
    return fin(cv, 'steel')


@reg_splash
def hz_habitat_athletics_federation():
    cv = Canvas(9214)
    if ICON:
        K.interior(cv, '#060c34', '#1a2a7a', 0.52, 0.56)
        cx, cy, R = 0.53, 0.56, 0.31
        gold = agrad('#fff0a0', '#a87018', 40)
        lv = Z()
        for sg in (-1, 1):
            for th in np.linspace(14, 156, 13):
                t = math.radians(th)
                xx, yy = cx + sg * R * math.sin(t), cy + R * math.cos(t)
                ang = math.degrees(math.atan2(math.sin(t), sg * math.cos(t))) - sg * 22
                lv = union(lv, X.leaf(xx, yy, 0.13, ang=ang))
        stem = union(arc(cx, cy, R, R, -60, 80, mw(0.016, 0.007)), arc(cx, cy, R, R, 100, 240, mw(0.016, 0.007)))
        cv.shape(union(lv, stem), gold, bevel=0.01, gloss=0.7, shadow=0.35, outline=0.55)
        wheel(cv, cx, cy - 0.02, 0.16, k=0.42, tilt=0, tube=0.03, col='#c8d4e4', spokes=0, hub=0.0, win='#ffe0a0')
        pfig(cv, cx, cy + 0.15, 0.32, d=1, body='#ffd860', legs='#ffd860', skin='#ffd860', hair=None, arm=80, arm2=-60, stride=0.45, lean=0.3, sh=0.2)
        return fin(cv, 'silver', 'silver')
    # splash: a stadium wrapped round the inside of a cylinder
    g = cyl_cast(cam=(0.0, -0.55), f=0.42, vx=0.5, vy=0.40, L=6.0)
    phi, z = g['phi'], g['z']
    t1 = ptex(cv.rng, g, 120, 60, 10.0, 0.6)
    grass = (full3('#4aa83a') * (1 - ((np.floor(z * 3) % 2)[..., None]) * 0.12))
    col = grass
    for (a0, a1) in ((-120, -60), (60, 120)):
        trk = phiband(phi, a0, a1, 1.0)
        lanes = (np.sin((phi - a0) * math.pi / 7.5) > 0.85).astype(np.float32)
        tc = full3('#c8603a') * (1 - lanes[..., None]) + C('#ffffff') * lanes[..., None]
        col = col * (1 - trk[..., None]) + tc * trk[..., None]
    stands = union(phiband(phi, -165, -130, 1.0), phiband(phi, -50, -15, 1.0), phiband(phi, 15, 50, 1.0), phiband(phi, 130, 165, 1.0))
    crowd = np.stack([t1, ptex(cv.rng, g, 120, 60, 10.0, 0.6), ptex(cv.rng, g, 120, 60, 10.0, 0.6)], -1)
    col = col * (1 - stands[..., None]) + (0.3 + 0.7 * crowd) * stands[..., None]
    col = haze(col, g, '#dfe8f4', 2.2, 0.85)
    col = col * (1 - g['cap'][..., None]) + C('#e8eef8') * g['cap'][..., None]
    cv.fill(np.clip(col, 0, 1))
    sunline(cv, g, 0.008, vp_glow=0.6)
    bc = ['#e83a2a', '#2a6ae0', '#f0c020', '#2ab04a', '#a03ad0', '#ffffff']
    for i, x in enumerate(np.arange(-0.2, 1.25, 0.12)):
        cv.shape(poly([(x - 0.02, 0.0), (x + 0.02, 0.0), (x + 0.02, 0.10), (x, 0.085), (x - 0.02, 0.10)]), bc[i % len(bc)], bevel=0.004, gloss=0.4, shadow=0.2, outline=0.5)
    for (x, y, s, a, c) in ((0.38, 0.30, 0.10, 40, '#e83a2a'), (0.62, 0.26, 0.09, -60, '#2a6ae0'), (0.50, 0.50, 0.12, 150, '#f0c020'), (0.24, 0.52, 0.08, 80, '#2ab04a')):
        pfig(cv, x, y + s / 2, s, d=1, body=c, legs='#ffffff', arm=150, arm2=-150, stride=0.5, ang=a, sh=0.15)
    return fin(cv, 'silver', 'silver')


@reg
def hz_childrens_farm():
    cv = Canvas(9215)
    cv.fill(vgrad('#fff0c8', '#cfe2c0', 0.0, 0.6))
    hb = blur((YN > smile(XN, 0.62, 1.4)).astype(np.float32), 0.003)
    cv.over(vgrad('#8ac85a', '#3a7a2a', 0.3, 0.7), hb)
    fb = blur((YN < 0.08 + 0.8 * (XN - 0.5) ** 2).astype(np.float32), 0.004)
    cv.over('#c0d8a8', fb * 0.6)
    base, curve = 0.72, 1.0
    floor_fill(cv, base, curve, '#f0d070', '#b8902a', 0.5)
    straw = lines([((x, smile(x, base, curve) + 0.03 + 0.25 * cv.rng.random()), (x + 0.03, smile(x, base, curve) + 0.02 + 0.25 * cv.rng.random())) for x in np.arange(-0.25, 1.25, 0.02)], mw(0.006, 0.003))
    cv.add('#fff8c0', straw * 0.4)
    rails = Z()
    for dy in (0.10, 0.17):
        rails = union(rails, line([(x, smile(x, base - dy, curve)) for x in np.linspace(XMIN - 0.1, XMAX + 0.1, 30)], mw(0.016, 0.008)))
    for x in np.arange(-0.25, 1.3, 0.16):
        y = smile(x, base, curve)
        rails = union(rails, line([(x, y + 0.01), (x, y - 0.20)], mw(0.02, 0.01)))
    cv.shape(rails, '#8a5a2a', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.55)
    goat(cv, 0.64, 0.86, 0.40, d=-1, col='#f4ece0', dark='#a89880')
    for (x, b, d, c) in ((0.16, 0.76, 1, '#c86a2a'), (0.28, 0.80, -1, '#f4ece0')):
        hen(cv, x, b, 0.13, d=d, col=c)
    pfig(cv, 0.40, 0.96, 0.36, d=1, body='#e83a5a', legs='#2a4a8a', skin='#c89a74', hair='#3a2010', arm=(70, 80), sh=0.3)
    pfig(cv, 0.88, 0.92, 0.32, d=-1, body='#3a8ae0', legs='#e0b030', skin='#7a4a2a', hair='#1a1010', arm=(60, 60), sh=0.3)
    cv.add('#f8e080', dots([(0.24 + 0.02 * k, 0.82 + 0.01 * (k % 2), mw(0.007, 0.003)) for k in range(4)]) * 0.9)
    rabbit(cv, 0.20, 0.97, 0.16, d=1, col='#f4f0ea')
    return fin(cv, 'steel')


@reg
def hz_second_career_college():
    cv = Canvas(9216)
    cv.fill(vgrad('#c89a64', '#7a5430'))
    top = 0.05 + 0.3 * (XN - 0.5) ** 2
    bot = 0.46 - 0.10 * (XN - 0.5) ** 2
    wm = blur(((YN > top) & (YN < bot)).astype(np.float32), 0.002)
    win_space(cv, wm, '#061030', '#1a3a7a', 50)
    K.limb(cv, 'earth', y=0.36, r=1.3, cx=0.4)
    cv.over('#c89a64', (1 - wm) * (YN < 0.5))
    cv.mul(lines([((x, 0.0), (x, 0.5)) for x in np.arange(-0.3, 1.3, 0.25)], mw(0.016, 0.008)) * wm, 0.6)
    cv.over(vgrad('#a87a48', '#5a3a1a', 0.5, 1.0), band(0.50, 1.05))
    for (x, base, s, body, hair, arm) in ((0.16, 0.66, 0.30, '#3a6aa8', '#2a1a10', None), (0.84, 0.66, 0.30, '#6a8a3a', '#a86a2a', None),
                                         (0.50, 0.68, 0.28, '#8a3a5a', '#1a1010', None)):
        pfig(cv, x, base, s, back=True, body=body, hair=hair, arm=20, arm2=-20, sh=0.2)
        cv.shape(rect(x - 0.14, base - s * 0.40, x + 0.14, base - s * 0.34), '#d8a868', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.5)
    pfig(cv, 0.30, 1.04, 0.56, back=True, body='#c84a2a', hair='#d8d8d8', arm=(175, 175), arm2=20, sh=0.3)
    pfig(cv, 0.72, 1.06, 0.54, back=True, body='#2a7a7a', hair='#4a2a10', arm=20, arm2=-20, sh=0.3)
    for x in (0.30, 0.72):
        cv.shape(rect(x - 0.22, 0.84, x + 0.22, 0.88), '#e0b070', bevel=0.006, gloss=0.5, shadow=0.35, outline=0.55)
        cv.shape(rects([(x - 0.20, 0.88, x - 0.18, 1.05), (x + 0.18, 0.88, x + 0.20, 1.05)]), '#7a5028', bevel=0.004, shadow=0.2, outline=0.5)
    return fin(cv, 'steel')


@reg
def hz_common_bakehouse():
    cv = Canvas(9217)
    br = Z()
    for j in range(16):
        y = j * 0.066
        off = 0.06 if j % 2 else 0.0
        for i in range(-4, 20):
            x = i * 0.12 + off
            br = union(br, rect(x + 0.006, y + 0.006, x + 0.114, y + 0.060))
    cv.fill('#4a2214')
    nz = noise(cv.rng, 20, 2)
    cv.over(np.clip(full3('#a8482a') * (0.75 + 0.4 * nz[..., None]), 0, 1), br)
    cx, cy, R = 0.5, 0.62, 0.40
    vou = Z()
    for k in range(13):
        a = math.radians(180 + k * 15)
        vou = union(vou, line([(cx + R * 0.72 * math.cos(a), cy + R * 0.72 * math.sin(a)), (cx + R * math.cos(a), cy + R * math.sin(a))], mw(0.010, 0.005)))
    archm = union(sub(ell(cx, cy, R, R), ell(cx, cy, R * 0.72, R * 0.72)) * band(-1, cy), rects([(cx - R, cy, cx - R * 0.72, 0.80), (cx + R * 0.72, cy, cx + R, 0.80)]))
    cv.shape(archm, '#c8643a', bevel=0.02, gloss=0.4, shadow=0.4, outline=0.6)
    cv.mul(vou * archm, 0.45)
    mouth = union(ell(cx, cy, R * 0.72, R * 0.72) * band(-1, cy), rect(cx - R * 0.72, cy, cx + R * 0.72, 0.80))
    cv.over(rgrad(cx, 0.70, 0.35, '#ffe080', '#5a1a08'), mouth)
    cv.glow(ell(cx, 0.72, 0.16, 0.06), '#ff7a20', 0.06, 0.9)
    emb = dots([(cx + (cv.rng.random() - 0.5) * 0.4, 0.74 + cv.rng.random() * 0.05, mw(0.012, 0.006)) for _ in range(16)])
    cv.add('#ffb040', emb)
    cv.shape(rect(XMIN - 0.1, 0.80, XMAX + 0.1, 1.05), '#7a3a1e', bevel=0.012, gloss=0.3, shadow=0.4, outline=0.6)
    handle = line([(1.08, 1.10), (0.66, 0.84)], mw(0.035, 0.016))
    blade_ = rot(ell(0.42, 0.80, 0.26, 0.07), 0, 0.42, 0.80)
    cv.shape(union(handle, blade_), '#c8945a', bevel=0.015, gloss=0.4, shadow=0.45, outline=0.6)
    for (x, r) in ((0.28, 0.08), (0.44, 0.085), (0.59, 0.075)):
        lm = ell(x, 0.765, r, r * 0.62)
        cv.shape(lm, rgrad(x - r * 0.3, 0.74, r * 1.3, '#f8c060', '#8a4a14'), bevel=r * 0.6, depth=1.3, gloss=0.5, shadow=0.35, outline=0.6)
        cv.add('#ffe8a0', lines([((x - r * 0.5, 0.745 + d_), (x + r * 0.5, 0.735 + d_)) for d_ in (-0.015, 0.012)], mw(0.008, 0.003)) * lm * 0.7)
    return fin(cv, 'steel')


@reg
def hz_freeborn_primary_school():
    cv = Canvas(9218)
    cv.fill(rgrad(0.5, 0.5, 0.8, '#ffffff', '#c8d8e8'))
    cv.mul(union(ring(0.5, 0.5, 0.46, 0.46, mw(0.012, 0.005)), ring(0.5, 0.5, 0.62, 0.62, mw(0.012, 0.005))), 0.12)
    cx, cy = 0.5, 0.5
    pfig(cv, cx, cy + 0.20, 0.40, d=1, body='#4a5a6a', legs='#3a4250', skin='#a8744a', hair='#1a1010', arm=(110, 120), arm2=(110, 120), sh=0.25)
    cols = ['#e83a2a', '#2a6ae0', '#f0c020', '#2ab04a', '#ff8a20', '#a03ad0']
    skins = ['#e8c0a0', '#7a4a2a', '#c89a74', '#a8744a', '#e8c0a0', '#5a3420']
    for i in range(6):
        a = math.radians(-90 + 30 + i * 60)
        R = 0.32
        x, y = cx + R * math.cos(a), cy + R * math.sin(a)
        ang = math.degrees(math.atan2(-math.cos(a), -math.sin(a)))
        s = 0.22
        extra = []
        if i == 1:
            extra = [(ell(x + s * 0.2, y - s * 0.55, s * 0.17), '#3ab0ff')]
        pfig(cv, x, y + s * 0.5, s, d=1, body=cols[i], legs=cols[i], skin=skins[i], hair='#2a1a10', arm=(120, 140), arm2=(-30, 0), stride=0.25, ang=ang, sh=0.2, extra=extra)
    return fin(cv, 'steel')


@reg
def hz_spin_dairy():
    cv = Canvas(9219)
    cv.fill(vgrad('#9aa4b0', '#5a646e', 0.0, 0.6))
    cv.mul(lines([((x, 0.0), (x, 0.6)) for x in np.arange(-0.3, 1.3, 0.2)], mw(0.008, 0.004)), 0.3)
    cv.add('#ffffff', dots([(x, 0.04, mw(0.008, 0.004)) for x in np.arange(-0.25, 1.3, 0.05)]) * 0.3)
    wm = ell(0.80, 0.24, 0.13)
    win_space(cv, wm, '#02030a', '#0a1430', 140)
    K.planet(cv, 0.84, 0.28, 0.05, 'earth')
    cv.shape(ring(0.80, 0.24, 0.13, 0.13, mw(0.04, 0.02)), '#c8d0da', bevel=0.012, gloss=0.6, shadow=0.35, outline=0.6)
    for k in range(8):
        a = math.radians(k * 45)
        cv.shape(ell(0.80 + 0.13 * math.cos(a), 0.24 + 0.13 * math.sin(a), 0.008), '#8a96a4', bevel=0.004, gloss=0.6, shadow=0, outline=0.3)
    base, curve = 0.70, 1.1
    floor_fill(cv, base, curve, '#f4d468', '#b08a2a', 0.5)
    straw = lines([((x, smile(x, base, curve) + 0.03 + 0.25 * cv.rng.random()), (x + 0.03, smile(x, base, curve) + 0.02 + 0.25 * cv.rng.random())) for x in np.arange(-0.25, 1.25, 0.015)], mw(0.006, 0.003))
    cv.add('#fff8c0', straw * 0.45)
    goat(cv, 0.58, 0.72, 0.36, d=-1, col='#ece2d0', dark='#a89880', horns='#7a6a50')
    goat(cv, 0.34, 0.92, 0.46, d=1, col='#fbf6ec', dark='#b8ac98', horns='#8a7a60')
    cm = union(rrect(0.76, 0.66, 0.92, 0.92, 0.02), ell(0.84, 0.66, 0.08, 0.02), rect(0.79, 0.58, 0.89, 0.66), ell(0.84, 0.58, 0.06, 0.02))
    cv.shape(cm, hgrad('#f4f8fc', '#6a747e', 0.76, 0.92), bevel=0.015, gloss=0.7, shadow=0.4, outline=0.6, grad=0)
    cv.mul(rect(0.76, 0.72, 0.92, 0.735) * cm, 0.3)
    cv.shape(ell(0.84, 0.575, 0.065, 0.022), '#dfe6ec', bevel=0.006, gloss=0.7, shadow=0, outline=0.4)
    return fin(cv, 'steel')


@reg
def hz_garden_of_return():
    cv = Canvas(9220)
    cv.fill(vgrad('#1a3a4a', '#4a6a5a', 0.0, 0.6))
    fb = blur((YN < 0.10 + 0.9 * (XN - 0.5) ** 2).astype(np.float32), 0.005)
    cv.over('#2a4a3a', fb * 0.7)
    cv.add('#ffe0a0', dots([(randx(cv.rng), 0.03 + 0.12 * cv.rng.random(), mw(0.006, 0.003)) for _ in range(30)]) * fb * 0.6)
    hb = blur((YN > smile(XN, 0.60, 0.9) + (noise(cv.rng, 8, 2) - 0.5) * 0.06).astype(np.float32), 0.003)
    cv.over(vgrad('#1f5a2a', '#0e2a14', 0.3, 0.9), hb)
    base, curve = 0.76, 0.5
    floor_fill(cv, base, curve, '#3a7a3a', '#143a18', 0.3)
    cv.shape(ell(0.5, 0.82, 0.34, 0.10), '#8a8a80', bevel=0.012, gloss=0.4, shadow=0.35, outline=0.55)
    cv.shape(ell(0.5, 0.82, 0.30, 0.08), '#2a1a10', bevel=0.012, depth=-1.0, gloss=0.2, shadow=0, outline=0.4)
    cv.shape(line([(0.5, 0.83), (0.5, 0.50), (0.48, 0.40)], mw(0.03, 0.013)), '#6a4a2a', bevel=0.006, gloss=0.3, shadow=0.3, outline=0.55)
    cv.shape(line([(0.5, 0.60), (0.58, 0.48)], mw(0.016, 0.007)), '#6a4a2a', bevel=0.004, gloss=0.3, shadow=0.2, outline=0.5)
    can = union(ell(0.48, 0.34, 0.15, 0.13), ell(0.40, 0.42, 0.09, 0.08), ell(0.58, 0.42, 0.10, 0.08), ell(0.54, 0.30, 0.09, 0.08))
    cv.shape(can, rgrad(0.45, 0.30, 0.2, '#8ae070', '#2a8a3a'), bevel=0.04, depth=1.2, gloss=0.3, shadow=0.35, outline=0.6)
    flowers(cv, [(0.38, 0.82), (0.43, 0.84), (0.57, 0.84), (0.62, 0.82), (0.47, 0.86), (0.53, 0.855)], ['#ffffff', '#f4f4f0'], mw(0.022, 0.012))
    for x in (0.12, 0.88):
        y = smile(x, base, curve) + 0.12
        cv.shape(rect(x - 0.012, y - 0.30, x + 0.012, y), '#2a2a2a', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.5)
        lm = rrect(x - 0.04, y - 0.38, x + 0.04, y - 0.28, 0.015)
        cv.glow(lm, '#ffb040', 0.08, 1.0)
        cv.shape(lm, '#ffd890', bevel=0.012, gloss=0.6, shadow=0, outline=0.55)
        cv.shape(poly([(x - 0.05, y - 0.38), (x + 0.05, y - 0.38), (x, y - 0.43)]), '#2a2a2a', bevel=0.004, shadow=0, outline=0.5)
    return fin(cv, 'steel')


@reg
def hz_aquaponic_fish_market():
    cv = Canvas(9221)
    cv.fill(vgrad('#1a3a40', '#0a1a1e'))
    for (x0, x1) in ((-0.40, -0.06), (0.04, 0.32), (0.36, 0.64), (0.68, 0.96), (1.06, 1.40)):
        tk = rect(x0, 0.14, x1, 0.70)
        cv.shape(tk, vgrad('#5ae0e0', '#0a7a8a', 0.14, 0.7), bevel=0.012, gloss=0.6, shadow=0.35, outline=0.6)
        cv.add('#ffffff', rect(x0 + 0.02, 0.16, x0 + 0.04, 0.68) * 0.25)
        for k in range(4):
            fx = x0 + 0.05 + (x1 - x0 - 0.10) * cv.rng.random()
            fy = 0.26 + 0.38 * cv.rng.random()
            d = 1 if cv.rng.random() > 0.5 else -1
            fm = union(ell(fx, fy, 0.035, 0.016), poly([(fx - d * 0.03, fy), (fx - d * 0.055, fy - 0.018), (fx - d * 0.055, fy + 0.018)]))
            cv.over('#e8a050' if k % 2 else '#c8d8e0', fm * 0.85)
        cv.shape(rect(x0 - 0.01, 0.10, x1 + 0.01, 0.15), '#8a96a4', bevel=0.006, gloss=0.5, shadow=0.2, outline=0.5)
        lv = Z()
        for k in range(6):
            lx = x0 + (x1 - x0) * (k + 0.5) / 6
            lv = union(lv, ell(lx, 0.07, 0.035, 0.05), ell(lx + 0.02, 0.04, 0.025, 0.035))
        cv.shape(lv, '#4ab83a', bevel=0.01, gloss=0.4, shadow=0.25, outline=0.55)
    st = rect(XMIN - 0.1, 0.62, XMAX + 0.1, 1.05)
    cv.shape(st, '#4a5a64', bevel=0.012, gloss=0.4, shadow=0.45, outline=0.6)
    ice = poly([(XMIN - 0.1, 0.66), (XMAX + 0.1, 0.66), (XMAX + 0.1, 0.84), (XMIN - 0.1, 0.84)])
    nz = noise(cv.rng, 40, 2)
    cv.shape(ice, np.clip(full3('#e8f4f8') * (0.85 + 0.25 * nz[..., None]), 0, 1), bevel=0.01, gloss=0.6, shadow=0, outline=0.5)
    for (x, y, a, s) in ((0.20, 0.74, 12, 1.0), (0.50, 0.76, -8, 1.1), (0.80, 0.73, 15, 1.0), (0.34, 0.80, -4, 0.9), (0.66, 0.81, 6, 0.9)):
        fm = rot(union(ell(x, y, 0.12 * s, 0.045 * s), poly([(x + 0.10 * s, y), (x + 0.17 * s, y - 0.045 * s), (x + 0.17 * s, y + 0.045 * s)])), a, x, y)
        cv.shape(fm, agrad('#ffffff', '#6a8494', 60), bevel=0.02 * s, gloss=0.9, shadow=0.3, outline=0.55)
        ex, ey = x - 0.075 * s * math.cos(math.radians(a)), y + 0.075 * s * math.sin(math.radians(a))
        cv.over('#1a2a30', ell(ex, ey - 0.01, 0.010 * s))
    return fin(cv, 'steel')


@reg_splash
def hz_public_health_directorate():
    cv = Canvas(9222)
    if ICON:
        K.interior(cv, '#041a10', '#14502e', 0.52, 0.54)
        cx, cy = 0.53, 0.55
        brass = agrad('#ffe8a0', '#9a6a1c', 40)
        cv.shape(ring(cx, cy, 0.34, 0.34, mw(0.05, 0.025)), brass, bevel=0.018, depth=1.3, gloss=0.8, shadow=0.4, outline=0.6)
        pump = union(rrect(cx - 0.05, 0.34, cx + 0.05, 0.80, 0.02), rrect(cx - 0.07, 0.30, cx + 0.07, 0.36, 0.015), rrect(cx - 0.08, 0.76, cx + 0.08, 0.82, 0.015),
                     line([(cx + 0.04, 0.48), (cx + 0.14, 0.50)], mw(0.035, 0.016)))
        hd = line([(cx - 0.02, 0.36), (cx - 0.16, 0.28), (cx - 0.21, 0.32)], mw(0.03, 0.014))
        cv.shape(union(pump, hd), agrad('#5a7a6a', '#1a2a24', 40), bevel=0.014, gloss=0.5, shadow=0.35, outline=0.6)
        cv.shape(X.drop(cx + 0.15, 0.58, 0.07), '#7ad8ff', bevel=0.012, gloss=0.8, shadow=0.15, outline=0.5)
        f = T(cx, cy, 52)
        cv.shape(line([f(-0.30, 0), f(0.30, 0)], mw(0.026, 0.012)), brass, bevel=0.008, gloss=0.8, shadow=0.35, outline=0.6)
        wg = union(lpoly(f, [(0.18, 0.0), (0.12, -0.16), (0.24, -0.10)]), lpoly(f, [(0.18, 0.0), (0.12, 0.16), (0.24, 0.10)]))
        cv.shape(wg, '#f4ecd0', bevel=0.01, gloss=0.6, shadow=0.3, outline=0.55)
        for ph in (0.0, math.pi):
            sn = [f(-0.24 + 0.40 * t, 0.06 * math.sin(t * 3.2 * math.pi + ph)) for t in np.linspace(0, 1, 40)]
            cv.shape(line(sn, mw(0.022, 0.009)), '#e8c860' if ph == 0 else '#c8a040', bevel=0.006, gloss=0.8, shadow=0.25, outline=0.6)
        cv.shape(ell(*f(0.20, 0.0), 0.025), brass, bevel=0.01, gloss=0.8, shadow=0.2, outline=0.5)
        return fin(cv, 'silver', 'silver')
    # splash: the watch room of public health
    cv.fill(vgrad('#0a2a2e', '#04121a'))
    wm = rect(XMIN - 0.1, 0.04, XMAX + 0.1, 0.20)
    win_space(cv, wm, '#02030a', '#0a1430', 80)
    for k in range(9):
        x = -0.30 + k * 0.20
        cyl_hab(cv, x, 0.12 + 0.02 * math.sin(k), 0.14, 0.05, 6, col='#dfe4ea', win='#ffe2a0', petals=False, nwin=1, sh=0.1)
    cv.shape(union(rect(XMIN - 0.1, 0.0, XMAX + 0.1, 0.04), rect(XMIN - 0.1, 0.20, XMAX + 0.1, 0.235)), '#2a4a4e', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.5)
    dsp = blur(((YN > 0.27 - 0.08 * (XN - 0.5) ** 2) & (YN < 0.62 - 0.08 * (XN - 0.5) ** 2) & (XN > -0.18) & (XN < 1.18)).astype(np.float32), 0.002)
    cv.over(vgrad('#062a30', '#0a3a40', 0.27, 0.62), dsp)
    cv.glow(dsp, '#2ad8c8', 0.02, 0.3)
    rg = np.random.default_rng(7)
    nodes = [(-0.12 + 1.24 * rg.random(), 0.32 + 0.24 * rg.random()) for _ in range(26)]
    segs = []
    for i, p in enumerate(nodes):
        ds = sorted(range(len(nodes)), key=lambda j: (nodes[j][0] - p[0]) ** 2 + (nodes[j][1] - p[1]) ** 2)
        for j in ds[1:3]:
            segs.append((p, nodes[j]))
    lm = lines(segs, 0.003) * dsp
    cv.add('#7ffff0', lm * 0.6)
    for i, (x, y) in enumerate(nodes):
        amber = i in (3, 11, 19)
        c = '#ffb030' if amber else '#9ffff4'
        cv.glow(ell(x, y, 0.012), c, 0.02 if not amber else 0.04, 0.9)
        cv.add('#ffffff', ell(x, y, 0.006) * 0.9)
        if amber:
            cv.add(c, ring(x, y, 0.03, 0.03, 0.004) * 0.9)
    cv.shape(sub(dsp, shrink(dsp, 0.008)), '#5a7a7e', bevel=0.004, gloss=0.5, shadow=0, outline=0.4)
    cv.over(vgrad('#14282c', '#0a1416', 0.7, 1.0), band(0.70, 1.05))
    for (x, d) in ((-0.10, 1), (0.18, 1), (0.50, -1), (0.80, 1), (1.10, -1)):
        pfig(cv, x, 0.98, 0.36, d=d, back=True, body=['#e8eef0', '#2a6a6a', '#e8eef0'][int(abs(x) * 10) % 3], hair=['#2a1a10', '#c8c8c8', '#6a3a1a'][int(abs(x) * 10) % 3], arm=30, arm2=20, sh=0.2)
        cn = poly([(x - 0.14, 0.82), (x + 0.14, 0.82), (x + 0.16, 0.90), (x - 0.16, 0.90)])
        cv.shape(union(cn, rect(x - 0.15, 0.90, x + 0.15, 1.05)), '#2a3a3e', bevel=0.008, gloss=0.4, shadow=0.35, outline=0.6)
        sc = poly([(x - 0.10, 0.70), (x + 0.10, 0.70), (x + 0.11, 0.80), (x - 0.11, 0.80)])
        cv.shape(sc, '#0e3a40', bevel=0.004, gloss=0.5, shadow=0.3, outline=0.55)
        cv.add('#5ae8d8', sc * 0.35)
        if int(abs(x) * 10) % 2:
            cv.add('#ffb030', ell(x + 0.03, 0.75, 0.012) * 0.9)
    return fin(cv, 'silver', 'silver')


@reg
def hz_apiary_gardens():
    cv = Canvas(9223)
    cv.fill(vgrad('#ffe8a0', '#f8c870', 0.0, 0.6))
    hb = blur((YN > smile(XN, 0.50, 1.3)).astype(np.float32), 0.003)
    cv.over('#b8c870', hb * 0.6)
    base, curve = 0.74, 1.3
    floor_fill(cv, base, curve, '#6ab84a', '#2a6a2a', 0.3)
    rg = cv.rng
    for (x, dy) in ((0.06, 0.02), (0.30, 0.06), (0.54, 0.07), (0.78, 0.05), (0.98, 0.02), (-0.18, 0.02), (1.20, 0.02)):
        y, a = on_floor(x, base + dy, curve)
        pts = [(x - 0.10 + 0.20 * rg.random(), y - 0.04 - 0.12 * rg.random()) for _ in range(9)]
        sm = ells([(px, py, 0.05, 0.04) for (px, py) in pts])
        cv.shape(sm, '#4a8a3a', bevel=0.02, gloss=0.3, shadow=0.3, outline=0.55)
        flowers(cv, [(px + 0.01, py - 0.01) for (px, py) in pts], ['#f06aa0', '#ffb0d0', '#e04a8a'], mw(0.018, 0.010), sh=0.05)
    for (x, s) in ((0.18, 0.9), (0.42, 1.0), (0.66, 1.0), (0.88, 0.9)):
        y, a = on_floor(x, base + 0.14, curve)
        w, h = 0.09 * s, 0.17 * s
        hv = union(rect(x - w, y - h, x + w, y), poly([(x - w * 1.25, y - h), (x + w * 1.25, y - h), (x + w * 1.1, y - h - 0.035 * s), (x - w * 1.1, y - h - 0.035 * s)]))
        a = a * 0.3
        hv = rot(hv, a, x, y)
        cv.shape(hv, '#fbf8f0', bevel=0.012, gloss=0.4, shadow=0.4, outline=0.6)
        cv.mul(rot(rects([(x - w, y - h * 0.66, x + w, y - h * 0.63), (x - w, y - h * 0.33, x + w, y - h * 0.30)]), a, x, y), 0.3)
        cv.over('#3a2a10', rot(rect(x - w * 0.4, y - 0.02, x + w * 0.4, y - 0.005), a, x, y) * 0.8)
    for (x, y) in ((0.30, 0.30), (0.40, 0.22), (0.55, 0.34), (0.68, 0.24), (0.78, 0.36), (0.22, 0.42), (0.50, 0.18)):
        cv.add('#ffffff', union(ell(x - 0.02, y - 0.022, 0.022, 0.014), ell(x + 0.02, y - 0.022, 0.022, 0.014)) * 0.85)
        cv.shape(ell(x, y, 0.028, 0.018), '#e8a820', bevel=0.008, gloss=0.6, shadow=0.15, outline=0.55, ow=mw(0.006, 0.003))
        cv.over('#2a1a08', rects([(x - 0.008, y - 0.017, x - 0.002, y + 0.017), (x + 0.008, y - 0.017, x + 0.014, y + 0.017)]) * 0.7)
    return fin(cv, 'steel')


@reg
def hz_weathermakers_pavilion():
    cv = Canvas(9224)
    cv.fill(vgrad('#8a9ab4', '#c8d4e4', 0.0, 0.8))
    roof = poly([(XMIN - 0.1, 0.12), (0.5, -0.02), (XMAX + 0.1, 0.12), (XMAX + 0.1, -0.1), (XMIN - 0.1, -0.1)])
    cv.over('#5a6a84', roof)
    mul = lines([((x, 0.0 + abs(x - 0.5) * 0.28), (x, 1.0)) for x in np.arange(-0.25, 1.3, 0.14)], mw(0.012, 0.005))
    cv.shape(union(mul, lines([((XMIN, y), (XMAX, y)) for y in (0.40, 0.66)], mw(0.008, 0.004))), '#eef2f8', bevel=0.003, gloss=0.5, shadow=0.1, outline=0.3)
    cl = ells([(0.50, 0.20, 0.20, 0.09), (0.36, 0.24, 0.12, 0.07), (0.64, 0.24, 0.13, 0.07), (0.44, 0.15, 0.10, 0.07), (0.58, 0.15, 0.09, 0.06)])
    if WIDE:
        cl = union(cl, ells([(0.0, 0.22, 0.16, 0.07), (1.0, 0.22, 0.16, 0.07)]))
    cv.shape(cl, vgrad('#ffffff', '#b8c4d4', 0.08, 0.32), bevel=0.05, depth=1.2, gloss=0.3, shadow=0.25, outline=0.4)
    sn = [(randx(cv.rng), 0.28 + 0.62 * cv.rng.random(), mw(0.008, 0.0035) * (0.6 + 0.8 * cv.rng.random())) for _ in range(int(60 * (XMAX - XMIN)))]
    cv.add('#ffffff', dots(sn) * 0.95)
    cv.over(vgrad('#ffffff', '#c8d4e4', 0.84, 1.0), blur((YN > 0.86 + 0.02 * np.sin(XN * 9)).astype(np.float32), 0.003))
    for x in (0.06, 0.94):
        cv.glow(ell(x, 0.62, 0.03), '#ffb050', 0.1, 0.9)
        cv.shape(ell(x, 0.62, 0.025), '#ffe0a0', bevel=0.01, gloss=0.6, shadow=0, outline=0.4)
    cv.add('#ffc070', blur(rect(XMIN, 0.70, XMAX, 1.0), 0.06) * 0.25)
    for (x, s, c, arm) in ((0.22, 0.34, '#e8483a', (170, 165)), (0.42, 0.30, '#3a7ae0', (160, 170)), (0.62, 0.36, '#f0b020', (175, 170)), (0.82, 0.30, '#3ab05a', (165, 160))):
        pfig(cv, x, 0.98, s, d=1 if x < 0.5 else -1, body=c, legs='#2a2a3a', skin='#c89a74', hair='#3a2010', arm=arm, arm2=(150, 160), sh=0.2, rim='#ffd890')
    return fin(cv, 'steel')


def whisk(cv, x0, y0, x1, y1, w):
    """A balloon whisk from handle end (x0, y0) to loop end (x1, y1)."""
    ang = math.degrees(math.atan2(-(y1 - y0), x1 - x0))
    L = math.hypot(x1 - x0, y1 - y0)
    f = T(x0, y0, ang)
    hm = lpoly(f, [(0, -w * 0.18), (L * 0.42, -w * 0.13), (L * 0.42, w * 0.13), (0, w * 0.18)])
    wires = Z()
    for k in (-1.0, -0.5, 0.0, 0.5, 1.0):
        pts = [f(L * 0.42 + L * 0.58 * t, w * k * math.sin(t * math.pi) * (0.9 + 0.1 * t)) for t in np.linspace(0, 1, 20)]
        wires = union(wires, line(pts, mw(0.012, 0.005)))
    cv.shape(wires, '#e8eef4', bevel=0.003, gloss=0.8, shadow=0.3, outline=0.5)
    cv.shape(hm, agrad('#ffc890', '#8a4018', 40), bevel=0.012, gloss=0.8, shadow=0.35, outline=0.6)


@reg_splash
def hz_academy_of_orbital_cookery():
    cv = Canvas(9225)
    if ICON:
        K.interior(cv, '#040a2a', '#14286a', 0.52, 0.52)
        wheel(cv, 0.53, 0.55, 0.33, k=0.40, tilt=-12, tube=0.045, col='#c8d4e4', spokes=6, hub=0.04, win='#ffe0a0')
        whisk(cv, 0.18, 0.88, 0.80, 0.24, 0.13)
        f = T(0.53, 0.55, -45)
        tb = lpoly(f, [(-0.34, -0.03), (0.16, -0.075), (0.22, -0.07), (0.22, 0.07), (0.16, 0.075), (-0.34, 0.03)])
        cv.shape(tb, agrad('#ffffff', '#a8b4c0', 50), bevel=0.02, depth=1.2, gloss=0.6, shadow=0.35, outline=0.6)
        cv.mul(lpoly(f, [(-0.34, -0.03), (-0.28, -0.035), (-0.28, 0.035), (-0.34, 0.03)]), 0.25)
        cap = lpoly(f, [(0.22, -0.045), (0.31, -0.045), (0.31, 0.045), (0.22, 0.045)])
        cv.shape(cap, agrad('#ffc890', '#8a4018', 40), bevel=0.012, gloss=0.8, shadow=0.2, outline=0.55)
        cv.over('#d84a2a', lpoly(f, [(0.0, -0.06), (0.10, -0.065), (0.10, 0.065), (0.0, 0.06)]) * tb * 0.85)
        return fin(cv, 'silver', 'silver')
    # splash: the grand kitchen
    cv.fill(vgrad('#3a2414', '#140a04'))
    hb = ell(0.5, -0.20, 0.60, 0.40)
    cv.shape(hb, rgrad(0.5, -0.1, 0.5, '#fff0c8', '#8a6a4a'), bevel=0.02, gloss=0.4, shadow=0.3, outline=0.5)
    cv.glow(ell(0.5, 0.10, 0.10, 0.05), '#fff0c0', 0.08, 0.8)
    for k in range(-5, 6):
        cv.shape(line([(0.5 + k * 0.05, 0.12), (0.5 + k * 0.30, 0.55)], 0.006), '#7a5030', bevel=0, shadow=0, outline=0.3)
    fl = [('tomato', 0.30, 0.16), ('egg', 0.60, 0.22), ('fish', 0.74, 0.12), ('herb', 0.40, 0.26), ('egg', 0.24, 0.30), ('tomato', 0.80, 0.30)]
    for (kind, x, y) in fl:
        if kind == 'tomato':
            ball(cv, x, y, 0.022, '#e8302a')
            cv.over('#3a9a3a', star(x, y - 0.018, 0.012, 5, 0.4))
        elif kind == 'egg':
            cv.shape(ell(x, y, 0.016, 0.022), '#fbf4e4', bevel=0.01, gloss=0.6, shadow=0.15, outline=0.5)
        elif kind == 'fish':
            cv.shape(rot(union(ell(x, y, 0.04, 0.015), poly([(x + 0.035, y), (x + 0.06, y - 0.016), (x + 0.06, y + 0.016)])), 20, x, y), agrad('#ffffff', '#6a8494', 60), bevel=0.008, gloss=0.8, shadow=0.15, outline=0.5)
        else:
            cv.shape(X.leaf(x, y, 0.05, ang=30), '#4ac83a', bevel=0.006, gloss=0.5, shadow=0.15, outline=0.5)
    for (y0, s) in ((0.52, 0.7), (0.66, 1.0)):
        cv.shape(rect(XMIN - 0.1, y0, XMAX + 0.1, y0 + 0.08 * s), '#4a4a52', bevel=0.008, gloss=0.4, shadow=0.35, outline=0.6)
        cv.shape(rect(XMIN - 0.1, y0 - 0.012 * s, XMAX + 0.1, y0 + 0.004), '#c8783a', bevel=0.004, gloss=0.8, shadow=0, outline=0.4)
        for x in np.arange(-0.22, 1.25, 0.16 * s):
            cv.shape(rect(x - 0.04 * s, y0 - 0.06 * s, x + 0.04 * s, y0 - 0.005), hgrad('#ffb070', '#8a4018', x - 0.04 * s, x + 0.04 * s), bevel=0.006, gloss=0.8, shadow=0.25, outline=0.5, grad=0)
        for i, x in enumerate(np.arange(-0.14, 1.2, 0.22 * s)):
            pfig(cv, x, y0 + 0.08 * s, 0.30 * s, d=1 if i % 2 else -1, back=False, body='#fbfbf8', legs='#2a2a30', skin=['#d8a882', '#7a4a2a', '#e8c0a0', '#a8744a'][i % 4],
                 hair=None, arm=(80, 100), arm2=(60, 90), sh=0.2)
            hx = x
            hy = y0 + 0.08 * s - 0.30 * s * 0.9
            cv.shape(union(ell(hx, hy - 0.04 * s, 0.03 * s, 0.03 * s), rect(hx - 0.022 * s, hy - 0.04 * s, hx + 0.022 * s, hy - 0.012 * s)), '#ffffff', bevel=0.004, gloss=0.4, shadow=0, outline=0.4)
    tb = rect(XMIN - 0.1, 0.84, XMAX + 0.1, 1.05)
    cv.shape(tb, vgrad('#b07a46', '#5a3418', 0.84, 1.0), bevel=0.012, gloss=0.4, shadow=0.45, outline=0.6)
    for i, x in enumerate(np.arange(-0.18, 1.25, 0.14)):
        cv.shape(ell(x, 0.90, 0.055, 0.022), '#fbf8f0', bevel=0.008, gloss=0.6, shadow=0.3, outline=0.5)
        cv.shape(ell(x, 0.89, 0.03, 0.012), ['#e8702a', '#4ab83a', '#c8302a', '#f0c040'][i % 4], bevel=0.006, gloss=0.6, shadow=0, outline=0.4)
    return fin(cv, 'silver', 'silver')


@reg
def hz_swimming_sphere():
    cv = Canvas(9226)
    cv.fill(rgrad(0.5, 0.5, 0.8, '#ffffff', '#a8d8f0'))
    cx, cy, r = 0.5, 0.5, 0.36
    nt = Z()
    for t in (20, 50, 75):
        nt = union(nt, ring(cx, cy, (r + 0.03) * math.cos(math.radians(t)), r + 0.03, mw(0.008, 0.003)), ring(cx, cy, r + 0.03, (r + 0.03) * math.cos(math.radians(t)), mw(0.008, 0.003)))
    nt = union(nt, ring(cx, cy, r + 0.03, r + 0.03, mw(0.010, 0.004)))
    cv.mul(blur(shift(ell(cx, cy, r), 0.03, 0.05), 0.04), 0.25)
    sp = ell(cx, cy, r)
    cv.over(rgrad(cx - 0.08, cy - 0.10, r * 1.4, '#7ae0ff', '#0a50b8'), sp)
    for (x, y, s, a, c) in ((0.38, 0.58, 0.36, -60, '#ff3a2a'), (0.64, 0.42, 0.32, 110, '#ffd020')):
        old = cv.img.copy()
        pfig(cv, x, y + s / 2, s, d=1, body=c, legs='#c89a74', skin='#c89a74', hair='#2a1a10', arm=170, arm2=150, stride=0.35, ang=a, sh=0.0)
        a3 = 0.92 * sp[..., None]
        cv.img = old * (1 - a3) + (cv.img * 0.88 + C('#1a5ab8') * 0.12) * a3
    bub = [(cx + (cv.rng.random() - 0.5) * 0.5, cy + (cv.rng.random() - 0.5) * 0.5, mw(0.012, 0.005) * (0.5 + cv.rng.random())) for _ in range(14)]
    bm = Z()
    for (x, y, rr) in bub:
        bm = union(bm, ring(x, y, rr, rr, mw(0.006, 0.0025)))
    cv.add('#ffffff', bm * sp * 0.8)
    cv.add('#ffffff', ell(cx - 0.12, cy - 0.16, 0.10, 0.06, soft=6.0) * 0.7)
    cv.add('#ffffff', np.clip(sp - shrink(sp, 0.015), 0, 1) * 0.6)
    cv.shape(nt, '#f4f8fc', bevel=0.003, gloss=0.6, shadow=0.15, outline=0.35)
    return fin(cv, 'steel')


@reg
def hz_habitat_botanic_garden():
    cv = Canvas(9227)
    win_hab(cv, np.ones((H, W), np.float32), 0.5, 0.52, 0.55, land='#5aa848', sky=('#fff6e0', '#bcdcf0'), k=0.9)
    cv.over('#5aa848', blur((YN > 0.86).astype(np.float32), 0.003))
    x0, x1, yt, yb = 0.08, 0.92, 0.42, 0.80
    roof = ell(0.5, yt, (x1 - x0) / 2, 0.12) * band(-1, yt)
    house = union(rect(x0, yt, x1, yb), roof)
    # the plants inside, pressing against the panes
    cv.over(vgrad('#1f5a26', '#2a6a2a', 0.3, 0.8), house)
    rg = np.random.default_rng(31)
    blobs = []
    for _ in range(46):
        x = x0 + (x1 - x0) * rg.random()
        y = yt - 0.08 + (yb - yt + 0.08) * rg.random()
        blobs.append((x, y, 0.035 + 0.04 * rg.random(), 0.03 + 0.03 * rg.random()))
    cv.shape(ells(blobs) * house, '#3a9a3a', bevel=0.02, gloss=0.3, shadow=0.25, outline=0.45)
    lv = Z()
    for (px, py) in ((0.26, 0.50), (0.56, 0.44), (0.80, 0.54)):
        for a in (-150, -120, -90, -60, -30, 0, 180):
            ex, ey = px + 0.18 * math.cos(math.radians(a)), py + 0.18 * math.sin(math.radians(a)) + 0.04
            lv = union(lv, line([(px, py), ((px + ex) / 2, (py + ey) / 2 - 0.03), (ex, ey)], mw(0.035, 0.016)))
    cv.shape(lv * house, '#5ac84a', bevel=0.01, gloss=0.4, shadow=0.25, outline=0.5)
    flowers(cv, [(0.18, 0.70), (0.44, 0.66), (0.68, 0.72), (0.86, 0.64), (0.34, 0.58)], ['#f05a6a', '#ffd040', '#f080c0'], mw(0.026, 0.012))
    # leaves squashed flat against the glass
    cv.add('#c8f0b0', ells([(0.16, 0.56, 0.05, 0.03), (0.62, 0.62, 0.06, 0.03), (0.86, 0.74, 0.04, 0.03)]) * house * 0.25)
    # glass: faint tint and reflections
    cv.over('#d8f2ff', house * 0.14)
    cv.add('#ffffff', house * blur(poly([(0.20, yt - 0.10), (0.30, yt - 0.10), (0.20, yb), (0.12, yb)]), 0.015) * 0.30)
    cv.add('#ffffff', house * blur(poly([(0.66, yt - 0.11), (0.72, yt - 0.11), (0.62, yb), (0.58, yb)]), 0.012) * 0.20)
    # broad white ribs and a low segmental roof
    rw = mw(0.032, 0.014)
    rib = union(np.clip(house - shrink(house, rw), 0, 1),
                lines([((x, yt - 0.12 * math.sqrt(max(0.0, 1 - ((x - 0.5) / 0.42) ** 2))), (x, yb)) for x in (0.29, 0.50, 0.71)], rw),
                line([(x0, yt), (x1, yt)], rw), line([(x0, 0.61), (x1, 0.61)], rw * 0.7))
    cv.shape(rib, '#fbfbf6', bevel=0.006, gloss=0.6, shadow=0.25, outline=0.5)
    cv.shape(rect(0.5 - 0.04, yt - 0.165, 0.5 + 0.04, yt - 0.11), '#fbfbf6', bevel=0.008, gloss=0.6, shadow=0.25, outline=0.5)
    cv.shape(rect(0.05, yb, 0.95, 0.90), '#d8d0c0', bevel=0.012, gloss=0.4, shadow=0.35, outline=0.6)
    cv.mul(lines([((0.05, 0.85), (0.95, 0.85))], mw(0.006, 0.003)), 0.3)
    return fin(cv, 'steel')


@reg
def hz_heritage_kitchen():
    cv = Canvas(9228)
    cv.fill(vgrad('#e0a040', '#8a4a1a'))
    roof = poly([(XMIN - 0.1, 0.30), (XMIN - 0.1, 0.20), (0.5, 0.04), (XMAX + 0.1, 0.20), (XMAX + 0.1, 0.30), (0.5, 0.15)])
    cv.shape(roof, '#a8402a', bevel=0.015, gloss=0.4, shadow=0.45, outline=0.6)
    cv.mul(lines([((x, 0.0), (x, 0.32)) for x in np.arange(-0.3, 1.35, 0.045)], mw(0.006, 0.003)) * roof, 0.3)
    cv.shape(rects([(-0.02, 0.28, 0.04, 0.70), (0.96, 0.28, 1.02, 0.70)]), '#6a3a1a', bevel=0.006, gloss=0.3, shadow=0.3, outline=0.5)
    hearths = [(0.14, 'pot'), (0.38, 'tagine'), (0.62, 'wok'), (0.86, 'jar')]
    if WIDE:
        hearths = [(-0.10, 'jar'), ] + hearths + [(1.10, 'pot')]
    for (x, kind) in hearths:
        hm = union(rect(x - 0.10, 0.48, x + 0.10, 0.70), ell(x, 0.48, 0.10, 0.06) * band(-1, 0.48))
        cv.shape(rect(x - 0.11, 0.44, x + 0.11, 0.72), '#b85a32', bevel=0.012, gloss=0.3, shadow=0.35, outline=0.6)
        cv.over(rgrad(x, 0.66, 0.12, '#ffd070', '#3a0a04'), hm)
        cv.glow(ell(x, 0.66, 0.06, 0.03), '#ff7020', 0.04, 0.8)
        if kind == 'pot':
            cv.shape(union(ell(x, 0.40, 0.08, 0.06), rect(x - 0.08, 0.34, x + 0.08, 0.40)), '#2a2a2a', bevel=0.012, gloss=0.5, shadow=0.3, outline=0.55)
        elif kind == 'tagine':
            cv.shape(union(ell(x, 0.43, 0.09, 0.025), poly([(x - 0.07, 0.42), (x, 0.28), (x + 0.07, 0.42)])), '#d8703a', bevel=0.012, gloss=0.5, shadow=0.3, outline=0.55)
        elif kind == 'wok':
            cv.shape(union(ell(x, 0.40, 0.10, 0.05) * band(0.40, 2), rect(x - 0.10, 0.395, x + 0.10, 0.41), line([(x + 0.10, 0.40), (x + 0.17, 0.37)], mw(0.016, 0.007))), '#3a3a40', bevel=0.01, gloss=0.6, shadow=0.3, outline=0.55)
        else:
            cv.shape(union(ell(x, 0.38, 0.06, 0.07), rect(x - 0.03, 0.29, x + 0.03, 0.33)), '#c86a3a', bevel=0.012, gloss=0.5, shadow=0.3, outline=0.55)
        cv.add('#fff4e8', blur(ell(x, 0.24, 0.03, 0.06), 0.02) * 0.4)
    cv.shape(rect(XMIN - 0.1, 0.72, XMAX + 0.1, 1.05), '#6a3418', bevel=0.012, gloss=0.3, shadow=0.4, outline=0.6)
    for (x, s, body, sk, hr, d) in ((0.24, 0.42, '#d8302a', '#a8744a', '#1a1010', 1), (0.52, 0.34, '#f0b020', '#e8c0a0', '#6a3a1a', -1), (0.78, 0.44, '#2a6a8a', '#7a4a2a', '#d8d8d8', -1)):
        pfig(cv, x, 1.0, s, d=d, body=body, legs=darken(body, 0.4), skin=sk, hair=hr, arm=(80, 120), arm2=(40, 80), sh=0.3)
    return fin(cv, 'steel')


def armchair(cv, x, base, s, d=1, col='#d8b884'):
    back = rot(rrect(x - d * s * 0.42 - s * 0.11, base - s * 1.25, x - d * s * 0.42 + s * 0.11, base - s * 0.25, s * 0.09), d * 8, x - d * s * 0.42, base - s * 0.3)
    seat = rrect(x - s * 0.46, base - s * 0.42, x + s * 0.40, base - s * 0.22, s * 0.06)
    arm = rrect(x - s * 0.40, base - s * 0.62, x + s * 0.36, base - s * 0.46, s * 0.06)
    legs = rects([(x - s * 0.40, base - s * 0.24, x - s * 0.34, base), (x + s * 0.30, base - s * 0.24, x + s * 0.36, base)])
    cv.shape(legs, '#5a3a1a', bevel=0.004, gloss=0.3, shadow=0.35, outline=0.55)
    cv.shape(union(back, seat), col, bevel=s * 0.08, gloss=0.3, shadow=0.4, outline=0.6)
    cv.shape(arm, darken(col, 0.1), bevel=s * 0.06, gloss=0.3, shadow=0.2, outline=0.55)


@reg
def hz_counsellors_house():
    cv = Canvas(9229)
    cv.fill(vgrad('#e8d0a0', '#a88a5a'))
    wm = ell(0.5, 0.36, 0.22)
    win_hab(cv, wm, 0.5, 0.36, 0.22, land='#6a8a6a', sky=('#ffd8a8', '#6a7ab0'))
    cv.shape(ring(0.5, 0.36, 0.22, 0.22, mw(0.04, 0.02)), '#f4ead4', bevel=0.012, gloss=0.5, shadow=0.35, outline=0.6)
    cv.over(vgrad('#b89a6a', '#7a5a34', 0.72, 1.0), band(0.74, 1.05))
    cv.add('#ffd890', blur(ell(0.88, 0.30, 0.10), 0.06) * 0.6)
    cv.shape(line([(0.88, 0.40), (0.88, 0.92)], mw(0.014, 0.006)), '#3a2a1a', bevel=0.003, shadow=0.2, outline=0.4)
    cv.shape(poly([(0.82, 0.40), (0.85, 0.30), (0.91, 0.30), (0.94, 0.40)]), '#f4e4c0', bevel=0.008, gloss=0.4, shadow=0.2, outline=0.5)
    cv.glow(ell(0.88, 0.40, 0.04, 0.012), '#ffc860', 0.05, 0.9)
    armchair(cv, 0.27, 0.96, 0.40, d=1, col='#7a9a6a')
    armchair(cv, 0.73, 0.96, 0.40, d=-1, col='#4a5a8a')
    pot = poly([(0.43, 0.74), (0.57, 0.74), (0.55, 0.90), (0.45, 0.90)])
    lv = Z()
    for a in (-55, -25, 0, 25, 55, -80, 80):
        lv = union(lv, rot(ell(0.5, 0.62, 0.025, 0.10), a, 0.5, 0.72))
    cv.shape(lv, '#6a9a5a', bevel=0.01, gloss=0.4, shadow=0.3, outline=0.55)
    cv.shape(pot, '#c8784a', bevel=0.01, gloss=0.4, shadow=0.35, outline=0.6)
    return fin(cv, 'steel')


@reg
def hz_arboretum_of_generations():
    cv = Canvas(9230)
    g = cyl_cast(cam=(0.0, -0.68), f=0.46, vx=0.5, vy=0.38, L=10.0)
    phi, z = g['phi'], g['z']
    t1 = ptex(cv.rng, g, 60, 40, 5.0, 0.8)
    old = smooth(z, 1.0, 3.0)[..., None]
    col = full3('#8ad860') * (1 - old) + C('#1a5a22') * old
    col = col * (0.75 + 0.5 * t1[..., None])
    wins = union(phiband(phi, 30, 60), phiband(phi, 150, 180))
    col = col * (1 - wins[..., None]) + C('#cfe6ff') * wins[..., None]
    col = haze(col, g, '#cfe4d8', 3.0, 0.8)
    col = col * (1 - g['cap'][..., None]) + C('#d8ecdc') * g['cap'][..., None]
    cv.fill(np.clip(col, 0, 1))
    sunline(cv, g, 0.010, vp_glow=0.5)
    for (x, base, s, leaf) in ((0.08, 0.98, 0.95, '#1a5a22'), (0.92, 0.98, 0.90, '#226a2a'), (-0.18, 1.0, 1.0, '#1a5022'), (1.18, 1.0, 0.95, '#1a5a22')):
        cv.shape(rect(x - 0.035, base - s * 0.55, x + 0.035, base), '#5a3a1e', bevel=0.01, gloss=0.3, shadow=0.35, outline=0.55)
        cv.shape(ells([(x, base - s * 0.72, s * 0.20, s * 0.24), (x - s * 0.12, base - s * 0.56, s * 0.14, s * 0.12), (x + s * 0.12, base - s * 0.58, s * 0.14, s * 0.13)]),
                 leaf, bevel=0.04, depth=1.2, gloss=0.25, shadow=0.35, outline=0.6)
    cv.over(vgrad('#6ab040', '#3a7a22', 0.80, 1.0), blur((YN > 0.82 + 0.02 * np.sin(XN * 7)).astype(np.float32), 0.003))
    for (x, s) in ((0.30, 0.20), (0.70, 0.22), (0.55, 0.16)):
        K.tree(cv, x, 0.86, s, 'round', leaf='#7ad850')
        cv.shape(line([(x + 0.03, 0.86), (x + 0.03, 0.86 - s * 0.6)], mw(0.008, 0.004)), '#c8a070', bevel=0, shadow=0.1, outline=0.3)
    pfig(cv, 0.42, 0.98, 0.26, d=1, body='#f0a020', legs='#3a5a9a', skin='#c89a74', hair='#3a2010', arm=(130, 150), arm2=(110, 140), lean=0.6, sh=0.25)
    K.tree(cv, 0.47, 0.95, 0.10, 'round', leaf='#9af060')
    cv.shape(ell(0.47, 0.95, 0.05, 0.015), '#4a2a14', bevel=0.004, shadow=0, outline=0.4)
    return fin(cv, 'steel')


@reg_splash
def hz_open_university_of_the_hulls():
    cv = Canvas(9231)
    if ICON:
        K.space(cv, '#040a2a', neb='#0e1a50', nstars=50)
        habs = [(0.50, 0.17, 0.05, 'wheel'), (0.80, 0.22, 0.045, 'sphere'), (0.88, 0.48, 0.04, 'cyl'), (0.30, 0.30, 0.04, 'cyl'), (0.14, 0.52, 0.04, 'sphere')]
        src = (0.5, 0.66)
        bms = Z()
        for (x, y, s, k) in habs:
            bms = union(bms, poly([(src[0] - 0.05, src[1]), (src[0] + 0.05, src[1]), (x + s * 0.4, y), (x - s * 0.4, y)], soft=2.0))
        cv.add('#ffe8a0', blur(bms, 0.01) * 0.30)
        cv.glow(bms, '#ffd060', 0.02, 0.25)
        for (x, y, s, k) in habs:
            cv.glow(ell(x, y, s), '#ffe0a0', 0.03, 0.5)
            mini_hab(cv, x, y, s, k, col='#dfe6ee', ang=20)
        cx, cy, s = 0.5, 0.76, 0.66
        cv.shape(poly([(cx - s * 0.54, cy - s * 0.18), (cx, cy - s * 0.10), (cx + s * 0.54, cy - s * 0.18), (cx + s * 0.54, cy + s * 0.22), (cx, cy + s * 0.28), (cx - s * 0.54, cy + s * 0.22)]),
                 agrad('#fff0a0', '#a87018', 40), bevel=0.014, gloss=0.7, shadow=0.4, outline=0.6)
        for sg in (-1, 1):
            pg = poly([(cx, cy - s * 0.12), (cx + sg * s * 0.50, cy - s * 0.20), (cx + sg * s * 0.50, cy + s * 0.17), (cx, cy + s * 0.23)])
            cv.shape(pg, '#fbf8ee', bevel=0.02, depth=0.8, gloss=0.2, shadow=0.15, outline=0.5)
            cv.glow(pg, '#fff0b0', 0.03, 0.4)
        cv.mul(rect(cx - 0.006, cy - s * 0.12, cx + 0.006, cy + s * 0.24), 0.4)
        return fin(cv, 'silver', 'silver')
    # splash: one lecture watched from the windows of a whole chain of hulls
    K.space(cv, '#020514', neb='#081438', nstars=70)
    lx, ly = 0.50, 0.40
    scr = rect(lx - 0.16, ly - 0.12, lx + 0.16, ly + 0.10)
    cv.glow(scr, '#ffe0a0', 0.08, 0.8)
    cv.over(vgrad('#fff4d8', '#ffd890', ly - 0.12, ly + 0.10), scr * 0.85)
    pfig(cv, lx - 0.06, ly + 0.10, 0.18, d=1, body='#2a3a6a', legs='#1a2030', skin='#a8744a', hair='#1a1010', arm=(150, 150), sh=0.0)
    cv.over('#3a2a1a', rects([(lx + 0.02, ly - 0.08, lx + 0.13, ly - 0.07), (lx + 0.02, ly - 0.05, lx + 0.11, ly - 0.04), (lx + 0.02, ly - 0.02, lx + 0.12, ly - 0.01)]) * 0.6)
    hulls = [(-0.10, 0.22, 0.24, -10), (0.16, 0.78, 0.28, 8), (0.86, 0.20, 0.24, 12), (1.12, 0.74, 0.30, -6), (0.52, 0.86, 0.22, 3), (-0.16, 0.66, 0.20, 20), (1.18, 0.30, 0.18, -15)]
    for (x, y, L, a) in hulls:
        f = T(x, y, a)
        cv.add('#ffe0a0', blur(line([f(0, 0), (lx, ly)], 0.004), 0.004) * 0.25)
        body = cyl_hab(cv, x, y, L, L * 0.30, a, col='#c8d0da', win='#ffd890', petals=False, nwin=0, sh=0.2)
        for k in range(5):
            u = -L * 0.36 + k * L * 0.18
            wp = lpoly(f, [(u - L * 0.06, -L * 0.07), (u + L * 0.06, -L * 0.07), (u + L * 0.06, L * 0.05), (u - L * 0.06, L * 0.05)])
            cv.glow(wp, '#ffc860', 0.01, 0.6)
            cv.over('#ffe8b0', wp)
            hx, hy = f(u, 0.0)
            cv.over('#2a1a10', union(ell(hx, hy - L * 0.01, L * 0.018), ell(hx, hy + L * 0.035, L * 0.03, L * 0.02)) * 0.8)
    return fin(cv, 'silver', 'silver')


@reg
def hz_comparative_medicine_hospital():
    cv = Canvas(9232)
    cv.fill(vgrad('#0e4a50', '#06242a'))
    cv.over(vgrad('#c8d8dc', '#7a9298', 0.80, 1.0), band(0.80, 1.05))
    cv.shape(ell(0.5, 0.86, 0.44, 0.07), '#e8f0f2', bevel=0.012, gloss=0.6, shadow=0.35, outline=0.55)
    am = sub(ell(0.5, 0.86, 0.46, 0.76), ell(0.5, 0.86, 0.38, 0.68)) * band(-1, 0.86)
    cv.shape(am, agrad('#ffffff', '#9aaab0', 40), bevel=0.025, depth=1.3, gloss=0.6, shadow=0.45, outline=0.6)
    inner = sub(ell(0.5, 0.86, 0.39, 0.69), ell(0.5, 0.86, 0.375, 0.675)) * band(-1, 0.86)
    cv.glow(inner, '#3af0e0', 0.03, 0.9)
    cv.add('#c8fff8', inner)
    for (x, s, slim) in ((0.31, 0.62, 0.78), (0.50, 0.50, 1.35), (0.69, 0.58, 1.0)):
        m, hand, (hx, hy), hr = fig(x, 0.86, s, 1, 15, -15, 0.12, 0.0, slim)
        cv.glow(m, '#3af0e0', 0.02, 0.5)
        cv.shape(m, vgrad('#e8fffc', '#7ad8d0', 0.86 - s, 0.86), bevel=0.01, gloss=0.4, shadow=0.2, outline=0.55)
    sl = rect(0.12, 0.47, 0.88, 0.485)
    cv.glow(sl, '#3af0e0', 0.03, 0.9)
    cv.add('#e8fffc', sl)
    return fin(cv, 'steel')


@reg
def hz_reef_lagoon():
    cv = Canvas(9233)
    g = cyl_cast(cam=(0.0, -0.62), f=0.44, vx=0.5, vy=0.34, L=10.0)
    phi, z = g['phi'], g['z']
    t1 = ptex(cv.rng, g, 50, 40, 4.0, 0.8)
    water = phiband(phi, -125, -55, 3.0)
    sand = phiband(phi, -145, -35, 3.0)
    col = full3('#4a9a3a') * (0.8 + 0.4 * t1[..., None])
    col = col * (1 - sand[..., None]) + C('#f0dca0') * sand[..., None]
    wc = full3('#1ab8c8') * (1 - t1[..., None] * 0.3) + C('#7af0e0') * (t1[..., None] * 0.3)
    col = col * (1 - water[..., None]) + wc * water[..., None]
    wins = union(phiband(phi, 40, 70), phiband(phi, 110, 140))
    col = col * (1 - wins[..., None]) + C('#d8ecff') * wins[..., None]
    col = haze(col, g, '#cfeef4', 3.0, 0.8)
    col = col * (1 - g['cap'][..., None]) + C('#d8f0f4') * g['cap'][..., None]
    cv.fill(np.clip(col, 0, 1))
    sunline(cv, g, 0.010, vp_glow=0.5)
    fg = blur((YN > 0.70 + 0.015 * np.sin(XN * 10)).astype(np.float32), 0.003)
    cv.over(vgrad('#3ad8d8', '#0a7a9a', 0.70, 1.0), fg)
    cv.add('#ffffff', (np.sin(XN * 60 + np.sin(YN * 40) * 2) > 0.92).astype(np.float32) * fg * 0.25)
    rg = cv.rng
    for (x, s, c) in ((0.16, 0.16, '#ff7a8a'), (0.32, 0.12, '#ffa070'), (0.70, 0.15, '#f06aa0'), (0.86, 0.12, '#ff8a6a'), (-0.12, 0.14, '#ff7a8a'), (1.14, 0.14, '#f06aa0')):
        br = Z()
        for k in range(5):
            a = math.radians(-150 + k * 30)
            br = union(br, line([(x, 0.96), (x + s * 0.5 * math.cos(a), 0.96 - s * 0.6), (x + s * math.cos(a), 0.96 - s * 0.95 + 0.02 * k % 3)], mw(0.024, 0.01)))
        cv.shape(br, c, bevel=0.008, gloss=0.4, shadow=0.15, outline=0.5)
    for (x, y, d) in ((0.46, 0.86, 1), (0.56, 0.90, -1), (0.40, 0.92, 1)):
        fm = union(ell(x, y, 0.025, 0.012), poly([(x - d * 0.02, y), (x - d * 0.04, y - 0.012), (x - d * 0.04, y + 0.012)]))
        cv.shape(fm, '#ffd020', bevel=0.004, gloss=0.6, shadow=0, outline=0.45)
    bx, by = 0.58, 0.62
    cv.shape(poly([(bx - 0.06, by), (bx + 0.07, by), (bx + 0.05, by + 0.03), (bx - 0.05, by + 0.03)]), '#c86a3a', bevel=0.006, gloss=0.4, shadow=0.2, outline=0.55)
    cv.shape(poly([(bx, by - 0.005), (bx, by - 0.17), (bx + 0.08, by - 0.01)]), '#fbfbf8', bevel=0.008, gloss=0.4, shadow=0.2, outline=0.55)
    cv.shape(poly([(bx - 0.008, by - 0.01), (bx - 0.008, by - 0.13), (bx - 0.06, by - 0.01)]), '#f0e8d8', bevel=0.006, gloss=0.4, shadow=0.15, outline=0.5)
    return fin(cv, 'steel')


# ============================================================== END OF SCENES
def make_sheets(keys, outdir, mode, tag=''):
    """Contact sheets: icons 15 per sheet (192 px render, true 64, 48 and 32 px), splashes 9 per sheet."""
    from PIL import Image, ImageDraw
    outs = []
    if mode == 'splash':
        ok = [k for k in keys if os.path.exists(os.path.join(outdir, 'splash', k + '.png'))]
        tw, th, cols = 432, 288, 3
        for si in range(0, len(ok), SHEET_SPLASH):
            chunk = ok[si:si + SHEET_SPLASH]
            rows = int(math.ceil(len(chunk) / float(cols)))
            sh = Image.new('RGB', (cols * (tw + 8) + 8, rows * (th + 22) + 8), (40, 40, 44))
            d = ImageDraw.Draw(sh)
            for i, k in enumerate(chunk):
                im = Image.open(os.path.join(outdir, 'splash', k + '.png')).convert('RGB').resize((tw, th), Image.LANCZOS)
                x, y = 8 + (i % cols) * (tw + 8), 8 + (i // cols) * (th + 22)
                sh.paste(im, (x, y))
                d.text((x, y + th + 4), k, fill=(220, 220, 220))
            p = os.path.join(outdir, 'r9_port_splash%s_%d.png' % (tag, si // SHEET_SPLASH + 1))
            sh.save(p)
            outs.append(p)
        return outs
    ok = [k for k in keys if os.path.exists(os.path.join(outdir, 'big', k + '.png'))]
    cols, cw, chh = 5, 208, 290
    for si in range(0, len(ok), SHEET_ICONS):
        chunk = ok[si:si + SHEET_ICONS]
        rows = int(math.ceil(len(chunk) / float(cols)))
        sh = Image.new('RGB', (cols * cw + 8, rows * chh + 8), (40, 40, 44))
        d = ImageDraw.Draw(sh)
        for i, k in enumerate(chunk):
            x, y = 8 + (i % cols) * cw, 8 + (i // cols) * chh
            sh.paste(Image.open(os.path.join(outdir, 'big', k + '.png')).convert('RGB'), (x, y))
            sm = Image.open(os.path.join(outdir, 'png', k + '.png')).convert('RGB')
            sh.paste(sm, (x, y + 198))
            sh.paste(sm.resize((48, 48), Image.LANCZOS), (x + 72, y + 214))
            sh.paste(sm.resize((32, 32), Image.LANCZOS), (x + 128, y + 230))
            d.text((x, y + 268), k[:34], fill=(220, 220, 220))
        p = os.path.join(outdir, 'r9_port_icon%s_%d.png' % (tag, si // SHEET_ICONS + 1))
        sh.save(p)
        outs.append(p)
    return outs


if __name__ == '__main__':
    from multiprocessing import Pool
    from sheet import _work
    HERE = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(HERE, 'out')
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    tag = ''
    for a in sys.argv[1:]:
        if a.startswith('--tag='):
            tag = '_' + a.split('=', 1)[1]
    allkeys = list(ICONS.keys()) if MODE != 'splash' else list(SPLASH_IDS)
    keys = [k for k in args if k in allkeys] or allkeys
    if '--sheets' not in sys.argv:
        procs = int(os.environ.get('PAINT_PROCS', '2'))
        with Pool(min(procs, len(keys))) as p:
            res = p.map(_work, [('icons_r9_port', k, out) for k in keys], chunksize=1)
        for k, e in res:
            if e:
                print('ERROR in', k, '\n', e)
        print('mode %s: rendered %d, errors %d' % (MODE, sum(1 for k, e in res if not e), sum(1 for k, e in res if e)))
    for p in make_sheets(keys if (args or tag) else allkeys, out, MODE, tag):
        print(p)
    print('DONE')
