"""Horizons round 4 "Curiosities" - random-event pictures (256 px, `event` mode) for batch QA: happy accidents.

Sixteen discoveries nobody was looking for, each told as one comic moment: sparks from a lump of fool's gold (and an
offended fire-keeper), a red-hot stone boiling water in a leather bag, curds in the herder's pouch, the cocoon unravelling in the cup, leaves in
the healer's pot, glass in the sand of the natron beach, the philosopher in his towel, the shepherd stuck to the
lodestone, the dancing goats, the alchemists' roofless workshop, the kicking frog legs, mauve, the melted chocolate
bar, the pigeons in the horn antenna, the glowing moss and the glass sphere in space.

People are drawn with `body()` (a jointed figure: neck, hip, elbows, hands, knees and feet given as points) and
`hd()` (a cartoon head with a readable expression: surprise, delight, laugh, strain, sniff, annoyed ...).

Render:   PAINT_MODE=event python build_art.py render <ids>
Preview:  PAINT_MODE=event python icons_r4_qa.py <ids>     (one process, no pool -> out/qa_prev_<id>.png)
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
from icons_r2_ev import rects, lines, ells, polys, hmask, vmask, rmask, thin, rim, bez, sag, sparkles
import kit_people as KP

ICONS = {}


def reg(f):
    ICONS[f.__name__] = f
    return f


INK = '#22140c'
EYEW = '#fbf8f0'
MOUTH = '#5a1814'
TONGUE = '#e8686a'


# ============================================================== geometry helpers
def rp(p, c, deg):
    """Rotate point p about c by deg degrees CLOCKWISE on screen."""
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    dx, dy = p[0] - c[0], p[1] - c[1]
    return (c[0] + dx * ca - dy * sa, c[1] + dx * sa + dy * ca)


def arcpts(cx, cy, rx, ry, a0, a1, n=20):
    """Points on an ellipse arc; angles in degrees clockwise on screen from +x (270 = top)."""
    out = []
    for i in range(n + 1):
        t = math.radians(a0 + (a1 - a0) * i / float(n))
        out.append((cx + rx * math.cos(t), cy + ry * math.sin(t)))
    return out


def ellp(cx, cy, rx, ry=None, ang=0.0, n=40, soft=0.6):
    """Ellipse mask rotated ang degrees clockwise."""
    ry = rx if ry is None else ry
    pts = [rp((cx + rx * math.cos(t), cy + ry * math.sin(t)), (cx, cy), ang) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    return poly(pts, soft)


def cr(pts, n=6, closed=False):
    """Catmull-Rom spline through the points."""
    P = list(pts)
    if len(P) < 3:
        return P
    P = ([P[-1]] + P + [P[0], P[1]]) if closed else ([P[0]] + P + [P[-1]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / float(n)
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    if not closed:
        out.append(P[-2])
    return out


def spoly(pts, n=6, soft=0.6):
    """Smooth closed shape through the points."""
    return poly(cr(pts, n, True), soft)


def sline(pts, w, n=6, soft=0.6):
    """Smooth round-capped stroke through the points."""
    return line(cr(pts, n) if len(pts) > 2 else list(pts), w, soft)


def partial(pts, frac):
    """The first `frac` of a polyline, by length."""
    segs = [math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)]
    tot = sum(segs) * frac
    out = [pts[0]]
    for i, L in enumerate(segs):
        if tot <= L:
            t = tot / L if L else 0.0
            out.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t))
            return out
        out.append(pts[i + 1])
        tot -= L
    return out


def _frame(p, q):
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = math.hypot(dx, dy) or 1e-6
    ux, uy = dx / L, dy / L
    return -uy, ux, ux, uy


def shp(cv, m, col, bv=0.01, gloss=0.2, sh=0.25, ol=0.5, ow=0.006, depth=1.0):
    cv.shape(m, col, bevel=bv, depth=depth, gloss=gloss, shadow=sh, outline=ol, ow=ow)


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def motion(cv, segs, col='#ffffff', w=0.006, a=0.75):
    """Speed / shake lines."""
    m = Z()
    for s_ in segs:
        m = union(m, sline(s_, w))
    cv.over(col, m * a)


def drop_m(x, y, r, ang=-90.0):
    """Teardrop whose tail points toward ang (degrees clockwise from +x)."""
    t = math.radians(ang)
    tip = (x + math.cos(t) * r * 2.4, y + math.sin(t) * r * 2.4)
    n_ = (-math.sin(t) * r * 0.9, math.cos(t) * r * 0.9)
    return union(ell(x, y, r), poly([(x + n_[0], y + n_[1]), tip, (x - n_[0], y - n_[1])]))


def burst_m(cx, cy, r0, r1, n, rng, rot=0.0):
    """Jagged comic 'pop' star."""
    pts = []
    for i in range(2 * n):
        a = rot + math.pi * i / n
        rr = r1 * (0.75 + 0.5 * rng.random()) if i % 2 == 0 else r0 * (0.85 + 0.3 * rng.random())
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return poly(pts)


def steam(cv, x, y, h, n=3, w=0.012, a=0.55, spread=0.03, phase=0.0, col='#ffffff', amp=0.014):
    m = Z()
    for k in range(n):
        x0 = x + (k - (n - 1) / 2.0) * spread
        pts = [(x0 + amp * math.sin(phase + 2.1 * k + t * 7.0) * (0.4 + t), y - h * t) for t in np.linspace(0, 1, 16)]
        m = union(m, line(pts, w))
    fade = np.clip((YN - (y - h)) / max(h, 1e-3), 0, 1) * np.clip((y - YN) / 0.03 + 0.3, 0, 1)
    cv.add(col, blur(m, 0.004) * fade * a)


def tfm(pts, x, y, s, ang=0.0, flip=1):
    """Local points (origin at 0, unit size) -> picture: mirror u by flip, scale s, rotate ang deg clockwise, move to (x, y)."""
    return [rp((x + flip * u * s, y + v * s), (x, y), ang) for (u, v) in pts]


def hsv_rgb(h):
    """Hue array (0..1) -> fully saturated rgb array (..., 3)."""
    h6 = (h % 1.0) * 6.0
    r_ = np.clip(np.abs(h6 - 3) - 1, 0, 1)
    g_ = np.clip(2 - np.abs(h6 - 2), 0, 1)
    b_ = np.clip(2 - np.abs(h6 - 4), 0, 1)
    return np.stack([r_, g_, b_], -1).astype(np.float32)


def edge_m(m, k=5):
    """Thin ring just inside the outline of mask m."""
    return np.clip(m - np.clip(ndi.grey_erosion(m, size=(k, k)), 0, 1), 0, 1)


# ============================================================== people
def arm_draw(cv, P, s, skin, cloth, sleeve=0.5, aw=0.075, sh=0.2, ol=0.5, gloss=0.2, hand_r=1.0, dark=0.0):
    """Arm along the joint points P (shoulder first): skin, a sleeve over the first `sleeve` of its length, a hand."""
    AW = aw * s
    bv = max(0.004, s * 0.03)
    cs = darken(skin, dark) if dark else skin
    cc = darken(cloth, dark) if dark else cloth
    am = KP.limb_m(P, AW, 1.16, 0.94, 0.72)
    cv.shape(am, cs, bevel=bv, gloss=gloss, shadow=sh, outline=ol, ow=0.006)
    m = am
    if sleeve > 0:
        q = partial(P, sleeve)
        sm = KP.tube(q, [AW * 1.36] + [AW * 1.16] * (len(q) - 2) + [AW * (1.16 if sleeve < 0.8 else 1.0)])
        cv.shape(sm, cc, bevel=bv, gloss=gloss, shadow=0, outline=ol, ow=0.006)
        m = union(m, sm)
    hx, hy = P[-1]
    hm = KP.palm(cv, P, AW * 1.10 * hand_r, cs, gloss=gloss * 0.6, shadow=0, outline=ol)
    return union(m, hm), (hx, hy)


def leg_draw(cv, P, s, col, shoe=None, d=1, lw=0.09, sh=0.25, ol=0.5, gloss=0.2, dark=0.0, foot_ang=0.0):
    LW = lw * s
    bv = max(0.004, s * 0.03)
    c = darken(col, dark) if dark else col
    lm = KP.limb_m(P, LW, 1.22, 0.98, 0.74)
    cv.shape(lm, c, bevel=bv, gloss=gloss, shadow=sh, outline=ol, ow=0.006)
    fx, fy = P[-1]
    if shoe:
        fm = KP.shoe_m(fx, fy - LW * 0.02, LW * 0.96, d, foot_ang * d) if d else ellp(fx, fy - LW * 0.08, LW * 0.62, LW * 0.45)
        cv.shape(fm, darken(shoe, dark) if dark else shoe, bevel=LW * 0.3, gloss=0.3, shadow=0, outline=ol, ow=0.005)
        lm = union(lm, fm)
    return lm


def body(cv, neck, hip, s, d=1, arms=(None, None), legs=(None, None), cloth='#c84848', skin='#d8a07a', legc=None,
         shoe=None, sleeve=0.5, robe=None, robec=None, sw=0.27, hw=0.22, aw=0.075, lw=0.09, spread=0.3, sh=0.3,
         ol=0.5, back_dark=0.15, leg_front=False, gloss=0.2, head=None, hand_r=1.0):
    """Jointed clothed body without the head.  neck, hip: points.  arms / legs: (back, front) lists of joint points
    after the shoulder / hip, e.g. [elbow, hand] and [knee, foot]; None = not drawn.  sleeve: fraction of the arm in
    cloth.  legc: trousers / bare legs (None = skin).  robe: extra points of a skirt / robe (smooth polygon) in robec
    (default cloth), drawn over the legs.  head: head centre, for the neck stub.  Returns dict(mask, hands, feet)."""
    d_ = d if d else 1
    nx, ny, ux, uy = _frame(neck, hip)
    SW, HW = sw * s, hw * s
    bv = max(0.004, s * 0.035)
    a = (neck[0] + ux * s * 0.04, neck[1] + uy * s * 0.04)
    ang = math.degrees(math.atan2(uy, ux)) - 90.0
    legc = legc or skin
    out = dict(hands=[None, None], feet=[None, None], mask=Z(), shoulder=a)
    allm = []
    sp = spread if d else 0.45

    def shoulder(i):
        sgn = -1 if i == 0 else 1
        return (a[0] - nx * SW * sp * d_ * sgn, a[1] - ny * SW * sp * d_ * sgn)

    def arm(i, dark):
        if not arms[i]:
            return
        m, hnd = arm_draw(cv, [shoulder(i)] + list(arms[i]), s, skin, cloth, sleeve, aw, sh * 0.6, ol, gloss, hand_r, dark)
        out['hands'][i] = hnd
        allm.append(m)

    def leg(i, dark):
        if not legs[i]:
            return
        sgn = -1 if i == 0 else 1
        j = (hip[0] - nx * HW * 0.26 * d_ * sgn, hip[1] - ny * HW * 0.26 * d_ * sgn)
        allm.append(leg_draw(cv, [j] + list(legs[i]), s, legc, shoe, d_, lw, sh * 0.6, ol, gloss, dark))
        out['feet'][i] = legs[i][-1]

    if head is not None:
        cv.shape(line([a, ((a[0] + head[0]) / 2, (a[1] + head[1]) / 2)], s * 0.085), skin, bevel=bv, gloss=gloss, shadow=sh * 0.5, outline=ol, ow=0.006)
    leg(0, back_dark)
    arm(0, back_dark)
    if not leg_front:
        leg(1, 0)
    tor = KP.trunk_m(a, hip, SW, HW)
    if robe and robec is None:
        tor = union(tor, KP.robe_m(robe))
    cv.shape(tor, cloth, bevel=bv * 1.3, gloss=gloss, shadow=sh, outline=ol, ow=0.007)
    if robe and robec is None:
        KP.drape(cv, tor, robe)
    else:
        KP.creases(cv, tor, a, hip, SW, d_)
    allm.append(tor)
    if robe and robec is not None:
        rm = KP.robe_m(robe)
        cv.shape(rm, robec, bevel=bv * 1.3, gloss=gloss, shadow=sh * 0.5, outline=ol, ow=0.007)
        KP.drape(cv, rm, robe)
        allm.append(rm)
    if leg_front:
        leg(1, 0)
    arm(1, 0)
    out['mask'] = union(*allm) if allm else Z()
    return out


EXPR = {
    #            eyes       brows        mouth
    'calm':     ('dot',     None,        'smile'),
    'happy':    ('dot',     'up',        'smile'),
    'grin':     ('happy',   'up',        'grin'),
    'laugh':    ('happy',   'high',      'laugh'),
    'surprise': ('wide',    'high',      'O'),
    'delight':  ('wide',    'high',      'grin'),
    'awe':      ('wide',    'up',        'o'),
    'stare':    ('stare',   'high',      'flat_open'),
    'bliss':    ('closed',  'up',        'smile'),
    'sniff':    ('closed',  'high',      'o'),
    'annoyed':  ('lid',     'angry',     'frown'),
    'strain':   ('squeeze', 'angry',     'teeth'),
    'dazed':    ('dazed',   None,        'wavy'),
    'puzzled':  ('dot',     'quirk',     'side'),
    'shout':    ('happy',   'high',      'shout'),
    'sleep':    ('closed',  None,        'o'),
    'serene':   ('lid',     None,        'flat'),
    'hope':     ('wide',    'worry',     'smile'),
    'wonder':   ('wide',    'high',      'smile'),
}


def hd(cv, hx, hy, hr, skin, d=0, expr='calm', hair=None, hairc='#2a1a10', beard=None, beardc='#e8e2d8',
       look=(0.0, 0.0), nose=0.0, blush=0.0, tilt=0.0, soot=0.0, hat=None, hatc='#2a2a30', ol=0.5, sh=0.0,
       lit=None, ink=INK, ear=True):
    """Cartoon head.  d: -1 / 0 / 1 = facing left / front / right.  expr: key of EXPR.  hair: short, bald, bun,
    topknot, tousled, long, wig, None.  beard: short, full, long, frizz.  hat: cook, scholar, hardhat, headband,
    hood.  look: pupil offset (-1..1).  tilt: degrees clockwise.  Returns the head mask."""
    sg = 1 if d >= 0 else -1
    c0 = (hx, hy)

    def T(u, v):
        return rp((hx + u * sg * hr, hy + v * hr), c0, tilt)

    def P(pts):
        return [T(u, v) for (u, v) in pts]

    def oval(u, v, ru, rv, a=0.0):
        x, y = T(u, v)
        return ellp(x, y, ru * hr, rv * hr, a * sg + tilt, n=28, soft=0.5)

    def stroke(pts, w):
        return line(P(pts), max(0.0026, w * hr), soft=0.5)

    def arcuv(u, v, ru, rv, a0, a1, w):
        return stroke(arcpts(u, v, ru, rv, a0, a1, 12), w)

    def fill(pts, smooth_=True):
        return poly(cr(P(pts), 5, True) if smooth_ else P(pts), soft=0.5)

    hb = hr * 0.3
    # ---- things behind the head
    if hat == 'hood':
        m = oval(-0.12, -0.08, 1.32, 1.3)
        cv.shape(m, hatc, bevel=hr * 0.45, gloss=0.15, shadow=sh, outline=ol, ow=0.005)
    if hair == 'long':
        m = fill([(-0.2, -0.95), (-0.95, -0.4), (-1.15, 0.6), (-1.05, 1.7), (-0.5, 1.9), (-0.2, 1.2), (0.1, 0.2)] if d else
                 [(-0.9, -0.6), (-1.15, 0.5), (-1.1, 1.6), (1.1, 1.6), (1.15, 0.5), (0.9, -0.6)])
        cv.shape(m, hairc, bevel=hb, gloss=0.3, shadow=sh, outline=ol, ow=0.005)
    if hair == 'wig':
        q = fill([(-0.8, 0.3), (-1.25, 0.55), (-1.45, 1.2), (-1.2, 1.25), (-1.05, 0.7)])
        cv.shape(q, hairc, bevel=hb, gloss=0.3, shadow=sh, outline=ol, ow=0.004)
        cv.shape(oval(-1.12, 0.62, 0.2, 0.16), '#2a2a2a', bevel=hr * 0.08, gloss=0.4, shadow=0, outline=ol, ow=0.004)
    # ---- the head
    hm = fill(KP.TOON if d else KP.TOON0)
    cv.shape(hm, skin, bevel=hr * 0.5, gloss=0.18, shadow=sh, outline=ol, ow=0.005)
    KP.toon_shade(cv, oval, hm, skin, hr, d, bool(beard))
    if lit is not None:
        cv.add(lit[0], hm * np.clip(((XN - hx) * lit[1] + (YN - hy) * lit[2]) / hr + 0.2, 0, 1) * lit[3])
    if ear and d and hair not in ('long', 'wig') and hat != 'hood':
        cv.shape(oval(-0.18, 0.1, 0.17, 0.24), skin, bevel=hr * 0.1, gloss=0.2, shadow=0, outline=ol * 0.8, ow=0.004)
        if not isinstance(skin, np.ndarray):
            cv.over(darken(skin, 0.5), blur(oval(-0.165, 0.10, 0.075, 0.13), 0.04 * hr) * 0.45)
    # ---- beard
    if beard:
        if d:
            base = [(-0.32, 0.02), (-0.05, 0.3), (0.25, 0.34), (0.55, 0.3), (0.86, 0.22), (0.92, 0.62)]
            tail = {'long': [(0.72, 1.45), (0.55, 2.2), (0.38, 2.8), (0.2, 2.3), (-0.05, 1.6), (-0.42, 0.8)],
                    'short': [(0.62, 1.0), (0.25, 1.15), (-0.2, 0.9), (-0.42, 0.5)]}.get(beard, [(0.72, 1.18), (0.36, 1.48), (-0.05, 1.32), (-0.42, 0.75)])
        else:
            base = [(-0.94, -0.05), (-0.7, 0.32), (-0.3, 0.34), (0.3, 0.34), (0.7, 0.32), (0.94, -0.05)]
            tail = {'long': [(0.86, 0.75), (0.58, 1.65), (0.22, 2.65), (-0.22, 2.65), (-0.58, 1.65), (-0.86, 0.75)],
                    'short': [(0.8, 0.62), (0.4, 1.05), (-0.4, 1.05), (-0.8, 0.62)]}.get(beard, [(0.86, 0.68), (0.45, 1.38), (-0.45, 1.38), (-0.86, 0.68)])
        bm = fill(base + tail)
        if beard == 'frizz':
            sp_ = []
            for k in range(9):
                t = k / 8.0
                u0, v0 = (-0.4 + 1.2 * t, 0.9 + 0.5 * math.sin(t * math.pi)) if d else (-0.85 + 1.7 * t, 0.75 + 0.65 * math.sin(t * math.pi))
                sp_.append(fill([(u0 - 0.12, v0 - 0.1), (u0 + 0.05 * (k % 3 - 1), v0 + 0.42), (u0 + 0.12, v0 - 0.1)], False))
            bm = union(bm, *sp_)
        cv.shape(bm, beardc, bevel=hr * 0.35, gloss=0.2, shadow=0, outline=ol * 0.9, ow=0.004)
        if beard == 'frizz':
            cv.over('#3a3430', bm * vmask(0.0, 1.0) * 0.0 + bm * np.clip((noise(cv.rng, 260, 1) - 0.62) * 4, 0, 1) * 0.55)
        mo = union(oval(0.2, 0.3, 0.28, 0.12, -12), oval(0.56, 0.3, 0.24, 0.11, 14)) if d else \
            union(oval(-0.22, 0.3, 0.28, 0.12, -12), oval(0.22, 0.3, 0.28, 0.12, 12))
        cv.shape(mo, beardc, bevel=hr * 0.1, gloss=0.2, shadow=0, outline=ol * 0.7, ow=0.004)
    # ---- hair
    if hair in ('short', 'bun', 'topknot', 'tousled', 'long'):
        if d:
            pts = arcpts(0, 0, 1.1, 1.13, 152, 300, 14) + [(0.5, -0.62), (0.1, -0.52), (-0.25, -0.3), (-0.36, 0.1), (-0.62, 0.48)]
        else:
            pts = arcpts(0, 0, 1.1, 1.14, 168, 372, 18) + [(0.9, -0.05), (0.62, -0.45), (0.0, -0.58), (-0.62, -0.45), (-0.9, -0.05)]
        m = fill(pts)
        if hair == 'tousled':
            sp_ = []
            for k, a_ in enumerate(np.linspace(195, 335, 7)):
                r_ = math.radians(a_)
                b0 = (1.0 * math.cos(r_ - 0.2), 1.02 * math.sin(r_ - 0.2))
                b1 = (1.0 * math.cos(r_ + 0.2), 1.02 * math.sin(r_ + 0.2))
                tip = (1.42 * math.cos(r_ + 0.12 * (k % 2)), 1.42 * math.sin(r_ + 0.12 * (k % 2)))
                sp_.append(fill([b0, tip, b1], False))
            m = union(m, *sp_)
        if hair == 'bun':
            m = union(m, oval(-0.62, -0.92, 0.42, 0.4) if d else oval(0.0, -1.18, 0.42, 0.38))
        if hair == 'topknot':
            m = union(m, oval(-0.08, -1.12, 0.3, 0.27))
        cv.shape(m, hairc, bevel=hb, gloss=0.35, shadow=0, outline=ol, ow=0.004)
    elif hair == 'bald':
        if d:
            m = fill([(-0.97, -0.28), (-1.07, 0.2), (-0.86, 0.6), (-0.52, 0.52), (-0.48, 0.02), (-0.68, -0.38)])
        else:
            m = union(oval(-0.92, 0.02, 0.22, 0.42), oval(0.92, 0.02, 0.22, 0.42))
        cv.shape(m, hairc, bevel=hb, gloss=0.3, shadow=0, outline=ol, ow=0.004)
    elif hair == 'wig':
        m = fill(arcpts(0, -0.05, 1.18, 1.18, 120, 300, 14) + [(0.45, -0.66), (0.0, -0.58), (-0.42, -0.2), (-0.62, 0.4)])
        cv.shape(m, hairc, bevel=hb, gloss=0.3, shadow=0, outline=ol, ow=0.004)
        rolls = union(oval(-0.42, 0.12, 0.34, 0.2, -8), oval(-0.42, 0.5, 0.34, 0.2, -8))
        cv.shape(rolls, hairc, bevel=hr * 0.15, gloss=0.35, shadow=0, outline=ol, ow=0.004)
    # ---- hats
    if hat == 'cook':
        m = union(fill([(-0.72, -0.5), (0.72, -0.5), (0.82, -1.25), (-0.82, -1.25)], False),
                  oval(-0.48, -1.38, 0.52, 0.42), oval(0.0, -1.55, 0.58, 0.48), oval(0.48, -1.38, 0.52, 0.42))
        cv.shape(m, '#f6f4ee', bevel=hr * 0.3, gloss=0.3, shadow=0, outline=ol, ow=0.004)
    elif hat == 'scholar':
        m = union(oval(-0.05, -0.62, 0.95, 0.5) * 1.0, oval(-0.08, -1.05, 0.4, 0.34))
        m = m * (1 - 0.0)
        cv.shape(fill(arcpts(0, -0.45, 0.98, 0.72, 180, 360, 14), False), hatc, bevel=hr * 0.2, gloss=0.3, shadow=0, outline=ol, ow=0.004)
        cv.shape(oval(-0.05, -1.1, 0.38, 0.32), hatc, bevel=hr * 0.15, gloss=0.35, shadow=0, outline=ol, ow=0.004)
    elif hat == 'hardhat':
        m = union(fill(arcpts(0, -0.42, 1.0, 0.78, 180, 360, 14), False), oval(0.1 * (1 if d else 0), -0.42, 1.28, 0.15))
        cv.shape(m, hatc, bevel=hr * 0.25, gloss=0.5, shadow=0, outline=ol, ow=0.004)
    elif hat == 'headband':
        cv.shape(stroke(arcpts(0, -0.1, 1.0, 0.5, 190, 350, 10), 0.2), hatc, bevel=hr * 0.08, gloss=0.3, shadow=0, outline=ol * 0.7, ow=0.003)
    # ---- face
    ex_, br_, mo_ = EXPR[expr]
    ev = -0.08
    if d:
        E = [(0.02, ev, 1.0), (0.54, ev, 0.82)]
        mu, mv = 0.42, 0.5
    else:
        E = [(-0.34, ev, 1.0), (0.34, ev, 1.0)]
        mu, mv = 0.0, 0.5
    if beard:
        mv += 0.02
    W_ = 0.1
    lx, ly = look
    if blush:
        bl = union(*[oval(eu + (0.04 if d else 0.0), 0.28, 0.17 * k, 0.11) for (eu, _, k) in E])
        cv.over('#ff5a4a', blur(bl, 0.003) * blush)
    inkm = Z()
    if ex_ in ('wide', 'stare', 'dazed'):
        wm = union(*[oval(eu, ev, 0.19 * k, 0.24) for (eu, _, k) in E])
        cv.over(EYEW, wm)
        cv.over(ink, np.clip(wm - np.clip(ndi.grey_erosion(wm, size=(5, 5)), 0, 1), 0, 1) * 0.9)
        if ex_ == 'dazed':
            offs = [(0.08, -0.08), (-0.07, 0.08)]
            inkm = union(inkm, *[oval(eu + offs[i][0], ev + offs[i][1], 0.06, 0.06) for i, (eu, _, k) in enumerate(E)])
        else:
            pr = 0.11 if ex_ == 'wide' else 0.065
            inkm = union(inkm, *[oval(eu + lx * 0.08 * k, ev + ly * 0.09, pr * k, pr) for (eu, _, k) in E])
    elif ex_ == 'dot':
        inkm = union(inkm, *[oval(eu + lx * 0.04, ev + ly * 0.04, 0.11 * k, 0.14) for (eu, _, k) in E])
    elif ex_ == 'happy':
        inkm = union(inkm, *[arcuv(eu, ev + 0.08, 0.16 * k, 0.14, 200, 340, W_) for (eu, _, k) in E])
    elif ex_ == 'closed':
        inkm = union(inkm, *[arcuv(eu, ev - 0.03, 0.15 * k, 0.1, 20, 160, W_) for (eu, _, k) in E])
    elif ex_ == 'lid':
        inkm = union(inkm, *[oval(eu, ev + 0.04, 0.11 * k, 0.08) for (eu, _, k) in E],
                     *[stroke([(eu - 0.17 * k, ev - 0.01), (eu + 0.17 * k, ev - 0.01)], W_) for (eu, _, k) in E])
    elif ex_ == 'squeeze':
        (e0, _, k0), (e1, _, k1) = E
        inkm = union(inkm, stroke([(e0 - 0.13, ev - 0.11), (e0 + 0.1, ev), (e0 - 0.13, ev + 0.11)], W_),
                     stroke([(e1 + 0.12, ev - 0.11), (e1 - 0.09, ev), (e1 + 0.12, ev + 0.11)], W_))
    # brows
    if br_:
        (e0, _, k0), (e1, _, k1) = E
        if br_ == 'up':
            inkm = union(inkm, *[arcuv(eu, ev - 0.27, 0.16 * k, 0.07, 205, 335, W_ * 0.9) for (eu, _, k) in E])
        elif br_ == 'high':
            inkm = union(inkm, *[arcuv(eu, ev - 0.42, 0.17 * k, 0.09, 205, 335, W_) for (eu, _, k) in E])
        elif br_ == 'angry':
            inkm = union(inkm, stroke([(e0 - 0.2, ev - 0.38), (e0 + 0.15, ev - 0.22)], W_ * 1.15),
                         stroke([(e1 + 0.18, ev - 0.38), (e1 - 0.14, ev - 0.22)], W_ * 1.15))
        elif br_ == 'worry':
            inkm = union(inkm, stroke([(e0 - 0.18, ev - 0.24), (e0 + 0.14, ev - 0.38)], W_),
                         stroke([(e1 + 0.16, ev - 0.24), (e1 - 0.12, ev - 0.38)], W_))
        elif br_ == 'quirk':
            inkm = union(inkm, arcuv(e0, ev - 0.44, 0.17, 0.1, 205, 335, W_), stroke([(e1 - 0.14, ev - 0.26), (e1 + 0.14, ev - 0.24)], W_))
    cv.over(ink, inkm)
    # mouth
    mm = None
    if mo_ == 'smile':
        cv.over(ink, arcuv(mu, mv - 0.12, 0.22, 0.15, 25, 155, W_))
    elif mo_ in ('grin', 'laugh'):
        r_ = 0.3 if mo_ == 'grin' else 0.36
        mm = fill([(mu - r_, mv - 0.1)] + arcpts(mu, mv - 0.1, r_, r_ * 0.95, 180, 0, 10), False)
        cv.over(MOUTH, mm)
        cv.over('#ffffff', mm * oval(mu, mv - 0.1, r_ * 0.8, 0.08))
        cv.over(TONGUE, mm * oval(mu, mv + r_ * 0.7, r_ * 0.55, 0.12))
    elif mo_ == 'O':
        mm = oval(mu, mv, 0.13, 0.18)
        cv.over(MOUTH, mm)
    elif mo_ == 'o':
        mm = oval(mu, mv - 0.02, 0.085, 0.1)
        cv.over(MOUTH, mm)
    elif mo_ == 'shout':
        mm = oval(mu, mv + 0.02, 0.21, 0.27)
        cv.over(MOUTH, mm)
        cv.over(TONGUE, mm * oval(mu, mv + 0.22, 0.14, 0.1))
    elif mo_ == 'flat_open':
        mm = oval(mu, mv, 0.17, 0.065)
        cv.over(MOUTH, mm)
    elif mo_ == 'flat':
        cv.over(ink, stroke([(mu - 0.16, mv), (mu + 0.16, mv)], W_))
    elif mo_ == 'frown':
        cv.over(ink, arcuv(mu, mv + 0.1, 0.2, 0.12, 205, 335, W_))
    elif mo_ == 'teeth':
        mm = fill([(mu - 0.27, mv - 0.09), (mu + 0.27, mv - 0.09), (mu + 0.27, mv + 0.11), (mu - 0.27, mv + 0.11)], False)
        cv.over(EYEW, mm)
        cv.over(ink, np.clip(mm - np.clip(ndi.grey_erosion(mm, size=(5, 5)), 0, 1), 0, 1) * 0.9)
        cv.over(ink, union(stroke([(mu - 0.25, mv + 0.01), (mu + 0.25, mv + 0.01)], W_ * 0.6),
                           *[stroke([(mu + o, mv - 0.08), (mu + o, mv + 0.1)], W_ * 0.5) for o in (-0.12, 0.0, 0.12)]) * mm)
    elif mo_ == 'wavy':
        cv.over(ink, stroke([(mu - 0.2 + 0.04 * i, mv + 0.035 * math.sin(i * 1.7)) for i in range(11)], W_))
    elif mo_ == 'side':
        cv.over(ink, stroke([(mu - 0.17, mv + 0.04), (mu + 0.17, mv - 0.05)], W_))
    # nose
    if d:
        n_ = 1 + 0.6 * nose
        nm = fill([(0.76, -0.13), (0.93, -0.06), (0.92 + 0.24 * n_, 0.10), (0.93 + 0.22 * n_, 0.22), (0.98, 0.30), (0.80, 0.29), (0.72, 0.16)])
        cv.shape(nm, skin, bevel=hr * 0.12, gloss=0.18, shadow=0, outline=ol * 0.7, ow=0.004)
        if not isinstance(skin, np.ndarray):
            cv.over(skin, blur(oval(0.77, 0.03, 0.09, 0.19), 0.05 * hr) * 0.85)
        if lit is not None:
            cv.add(lit[0], nm * np.clip(((XN - hx) * lit[1] + (YN - hy) * lit[2]) / hr + 0.2, 0, 1) * lit[3])
    elif nose:
        cv.over(darken(skin, 0.25), oval(0.0, 0.18, 0.1 * (1 + nose), 0.07) * 0.6)
    if soot:
        sm = Z()
        for (u, v, r_) in ((-0.5, 0.2, 0.3), (0.45, -0.45, 0.25), (0.1, 0.55, 0.22), (0.7, 0.3, 0.2), (-0.2, -0.6, 0.2)):
            sm = union(sm, oval(u, v, r_, r_ * 0.7))
        cv.mul(blur(sm, 0.004) * hm * np.clip(noise(cv.rng, 90, 1) * 1.6 - 0.2, 0, 1), soot)
    return hm


def glasses(cv, hx, hy, hr, d=0, tilt=0.0, kind='round', col='#1e1e22'):
    """Spectacles on a head drawn by hd() with the same centre, radius, facing and tilt."""
    sg = 1 if d >= 0 else -1
    T = lambda u, v: rp((hx + u * sg * hr, hy + v * hr), (hx, hy), tilt)
    E = [(0.02, -0.08, 1.0), (0.54, -0.08, 0.82)] if d else [(-0.34, -0.08, 1.0), (0.34, -0.08, 1.0)]
    w = max(0.0035, 0.075 * hr) * (1.6 if kind == 'horn' else 1.0)
    m = Z()
    for (eu, ev, k) in E:
        x, y = T(eu, ev)
        m = union(m, ring(x, y, 0.27 * hr * k, 0.25 * hr, w))
    (e0, ev0, k0), (e1, ev1, k1) = E
    m = union(m, line([T(e0 + 0.27 * k0, ev0 - 0.04), T(e1 - 0.27 * k1, ev1 - 0.04)], w * 0.8))
    if d:
        m = union(m, line([T(e0 - 0.27, ev0 - 0.02), T(-0.3, -0.02)], w * 0.8))
    cv.over(col, m)
    cv.add('#ffffff', union(*[ell(T(eu - 0.08, ev - 0.08)[0], T(eu - 0.08, ev - 0.08)[1], 0.06 * hr) for (eu, ev, k) in E]) * 0.6)


def sitting(cv, x, base, s, d, cloth, skin, arms='knees', legc=None, shoe=None, robe=None, hr=None, sh=0.3, **hk):
    """Person sitting on the ground (or on a seat whose top is `base`), knees up toward d.  Returns (body dict, head)."""
    hip = (x, base - s * 0.12)
    neck = (x + d * s * 0.02, base - s * 0.5)
    hc = (x + d * s * 0.035, base - s * 0.6)
    lg = ([(x + d * s * 0.24, base - s * 0.3), (x + d * s * 0.3, base - s * 0.02)],
          [(x + d * s * 0.27, base - s * 0.27), (x + d * s * 0.37, base - s * 0.01)])
    if arms == 'knees':
        A = ([(x + d * s * 0.12, base - s * 0.3), (x + d * s * 0.22, base - s * 0.33)], [(x + d * s * 0.15, base - s * 0.31), (x + d * s * 0.26, base - s * 0.34)])
    elif arms == 'clasp':
        A = ([(x + d * s * 0.1, base - s * 0.3), (x + d * s * 0.15, base - s * 0.4)], [(x + d * s * 0.14, base - s * 0.3), (x + d * s * 0.17, base - s * 0.41)])
    elif arms == 'up':
        A = ([(x - d * s * 0.06, base - s * 0.6), (x - d * s * 0.02, base - s * 0.76)], [(x + d * s * 0.16, base - s * 0.58), (x + d * s * 0.18, base - s * 0.75)])
    else:
        A = arms
    b = body(cv, neck, hip, s, d, arms=A, legs=lg, cloth=cloth, skin=skin, legc=legc, shoe=shoe, leg_front=True, head=hc,
             robe=robe, sh=sh)
    h_ = hd(cv, hc[0], hc[1], hr or s * 0.105, skin, d=d, **hk)
    return b, h_


def helmet(cv, hx, hy, r, d=1, lit=None):
    """Space-suit helmet with a gold visor turned toward d."""
    hm = ell(hx, hy, r)
    cv.shape(hm, '#f2f2ee', bevel=r * 0.4, gloss=0.5, shadow=0.15, outline=0.55, ow=0.005)
    vm = ellp(hx + d * r * 0.28, hy - r * 0.02, r * 0.62, r * 0.55, 0) * hm
    cv.shape(vm, rgrad(hx + d * r * 0.1, hy - r * 0.3, r * 1.2, '#ffe8a0', '#a8701c'), bevel=r * 0.15, gloss=0.8, shadow=0, outline=0.5, ow=0.004)
    cv.add('#ffffff', ellp(hx + d * r * 0.12, hy - r * 0.25, r * 0.18, r * 0.09, -30 * d, soft=1.0) * 0.8)
    if lit is not None:
        rim(cv, hm, lit[0], lit[1], lit[2], lit[3], 0.006)
    return hm


def astro(cv, neck, hip, s, d, arms, legs, lit=None):
    """Weightless astronaut posed by its joints (any torso direction)."""
    nx, ny, ux, uy = _frame(neck, hip)
    mx, my = (neck[0] + hip[0]) / 2, (neck[1] + hip[1]) / 2
    bx, by = mx + nx * s * 0.17 * d, my + ny * s * 0.17 * d
    ang = math.degrees(math.atan2(uy, ux)) - 90.0
    cv.shape(ellp(bx, by, s * 0.13, s * 0.2, ang), '#d8d8d2', bevel=s * 0.04, gloss=0.4, shadow=0.2, outline=0.55, ow=0.005)
    b = body(cv, neck, hip, s, d, arms=arms, legs=legs, cloth='#f2f2ee', skin='#e4e4de', legc='#eeeee8', shoe='#bcbcb6',
             sleeve=1.0, sh=0.2, back_dark=0.22, hand_r=1.15, sw=0.3, hw=0.26, aw=0.09, lw=0.1)
    hx, hy = neck[0] - ux * s * 0.11, neck[1] - uy * s * 0.11
    helmet(cv, hx, hy, s * 0.12, d, lit)
    if lit is not None:
        rim(cv, b['mask'], lit[0], lit[1], lit[2], lit[3], 0.006)
    return b


# ============================================================== animals
def dog_sit(cv, cx, base, s, d=1, col='#c8884a', patch='#f2e6d0', expr='hope', lit=None):
    f = lambda u: cx + d * u * s
    y = lambda v: base + v * s
    tail = sline([(f(-0.18), y(-0.04)), (f(-0.34), y(-0.06)), (f(-0.46), y(-0.14))], s * 0.06)
    cv.shape(tail, col, bevel=s * 0.02, gloss=0.2, shadow=0.25, outline=0.5, ow=0.005)
    motion(cv, [arcpts(f(-0.44), y(-0.1), s * 0.12, s * 0.12, 200 if d > 0 else -20, 260 if d > 0 else -80, 6),
                arcpts(f(-0.44), y(-0.1), s * 0.17, s * 0.17, 205 if d > 0 else -25, 255 if d > 0 else -75, 6)], '#ffffff', 0.004, 0.8)
    haunch = ellp(f(-0.06), y(-0.17), s * 0.2, s * 0.17)
    chest = ellp(f(0.08), y(-0.4), s * 0.13, s * 0.24, 12 * d)
    back_leg = sline([(f(0.02), y(-0.12)), (f(0.12), y(-0.02))], s * 0.08)
    fl = union(line([(f(0.06), y(-0.3)), (f(0.07), y(-0.01))], s * 0.075), line([(f(0.15), y(-0.3)), (f(0.16), y(-0.01))], s * 0.075))
    bm = union(haunch, chest, back_leg)
    cv.shape(bm, col, bevel=s * 0.06, gloss=0.2, shadow=0.3, outline=0.5, ow=0.006)
    cv.shape(fl, col, bevel=s * 0.03, gloss=0.2, shadow=0.15, outline=0.5, ow=0.005)
    cv.shape(union(ell(f(0.08), y(-0.01), s * 0.045, s * 0.025), ell(f(0.17), y(-0.01), s * 0.045, s * 0.025)), patch, bevel=0.003, shadow=0, outline=0.45, ow=0.004)
    cv.over(patch, ellp(f(0.12), y(-0.42), s * 0.06, s * 0.15, 12 * d) * chest)
    # head looking up
    hx, hy = f(0.14), y(-0.7)
    head = union(ellp(hx, hy, s * 0.14, s * 0.125, -15 * d), ellp(f(0.27), y(-0.76), s * 0.1, s * 0.065, -25 * d))
    cv.shape(head, col, bevel=s * 0.05, gloss=0.25, shadow=0.2, outline=0.5, ow=0.006)
    cv.over(patch, ellp(f(0.27), y(-0.73), s * 0.08, s * 0.04, -25 * d) * head)
    cv.shape(ell(f(0.355), y(-0.81), s * 0.03, s * 0.024), '#1a1210', bevel=0.003, gloss=0.6, shadow=0, outline=0.3, ow=0.003)
    if expr in ('hope', 'pant'):
        tg = ellp(f(0.3), y(-0.68), s * 0.035, s * 0.06, -10 * d)
        cv.shape(tg, TONGUE, bevel=0.003, gloss=0.5, shadow=0, outline=0.4, ow=0.003)
    ear = spoly([(f(0.06), y(-0.8)), (f(-0.04), y(-0.74)), (f(-0.06), y(-0.6)), (f(0.02), y(-0.62)), (f(0.08), y(-0.72))], 4)
    cv.shape(ear, darken(col, 0.3), bevel=s * 0.02, gloss=0.2, shadow=0.15, outline=0.5, ow=0.005)
    ex, ey = f(0.18), y(-0.77)
    cv.over(EYEW, ell(ex, ey, s * 0.03, s * 0.034))
    cv.over(INK, ell(ex + d * s * 0.006, ey - s * 0.006, s * 0.02, s * 0.022))
    cv.over(INK, line([(ex - d * s * 0.035, ey - s * 0.045), (ex + d * s * 0.02, ey - s * 0.06)], s * 0.012) if expr == 'hope' else Z())
    if lit:
        rim(cv, union(bm, head), lit[0], lit[1], lit[2], lit[3], 0.006)
    return union(bm, head)


def dog_run(cv, cx, base, s, d=1, col='#d0a060', patch='#f6eee0', lit=None):
    f = lambda u: cx + d * u * s
    y = lambda v: base + v * s
    legs_b = [[(f(-0.2), y(-0.3)), (f(-0.36), y(-0.16)), (f(-0.48), y(-0.1))], [(f(0.16), y(-0.3)), (f(0.3), y(-0.12)), (f(0.32), y(-0.02))]]
    legs_f = [[(f(-0.14), y(-0.3)), (f(-0.22), y(-0.12)), (f(-0.32), y(-0.04))], [(f(0.22), y(-0.3)), (f(0.4), y(-0.18)), (f(0.48), y(-0.12))]]
    cv.shape(union(*[sline(p, s * 0.07) for p in legs_b]), darken(col, 0.2), bevel=s * 0.02, gloss=0.2, shadow=0.25, outline=0.5, ow=0.005)
    tail = sline([(f(-0.26), y(-0.38)), (f(-0.38), y(-0.5)), (f(-0.36), y(-0.6))], s * 0.06)
    bm = union(ellp(f(0.0), y(-0.36), s * 0.28, s * 0.12, -4 * d), tail)
    cv.shape(bm, col, bevel=s * 0.05, gloss=0.25, shadow=0.3, outline=0.5, ow=0.006)
    cv.shape(union(*[sline(p, s * 0.07) for p in legs_f]), col, bevel=s * 0.02, gloss=0.2, shadow=0.1, outline=0.5, ow=0.005)
    head = union(ellp(f(0.3), y(-0.5), s * 0.12, s * 0.1), ellp(f(0.42), y(-0.47), s * 0.08, s * 0.055))
    cv.shape(head, col, bevel=s * 0.05, gloss=0.25, shadow=0.15, outline=0.5, ow=0.006)
    cv.over(patch, ellp(f(0.42), y(-0.45), s * 0.07, s * 0.035) * head)
    cv.shape(ell(f(0.5), y(-0.49), s * 0.025), '#1a1210', bevel=0.002, gloss=0.6, shadow=0, outline=0.3, ow=0.003)
    tg = ellp(f(0.42), y(-0.4), s * 0.03, s * 0.06, -20 * d)
    cv.shape(tg, TONGUE, bevel=0.003, gloss=0.5, shadow=0, outline=0.4, ow=0.003)
    ear = spoly([(f(0.26), y(-0.58)), (f(0.12), y(-0.66)), (f(0.06), y(-0.6)), (f(0.2), y(-0.52))], 4)
    cv.shape(ear, darken(col, 0.35), bevel=s * 0.02, gloss=0.2, shadow=0.1, outline=0.5, ow=0.005)
    cv.over(INK, line(arcpts(f(0.33), y(-0.53), s * 0.025, s * 0.02, 200, 340, 6), s * 0.012))
    motion(cv, [[(f(-0.52), y(-0.42)), (f(-0.72), y(-0.42))], [(f(-0.5), y(-0.3)), (f(-0.66), y(-0.3))]], '#ffffff', 0.004, 0.7)
    if lit:
        rim(cv, union(bm, head), lit[0], lit[1], lit[2], lit[3], 0.006)


def cattle(cv, cx, base, s, d=1, col='#8a5030', graze=True, horn='#efe4cc', haze=0.0, hazec='#cfe6f2'):
    f = lambda u: cx + d * u * s
    legs = lines([((f(u), base - s * 0.36), (f(u + 0.01), base - s * 0.02)) for u in (-0.3, -0.16, 0.17, 0.3)], s * 0.1)
    hooves = rects([(f(u) - s * 0.05, base - s * 0.05, f(u) + s * 0.06, base) for u in (-0.3, -0.16, 0.17, 0.3)])
    tail = sline([(f(-0.42), base - s * 0.62), (f(-0.47), base - s * 0.42), (f(-0.46), base - s * 0.26)], s * 0.03)
    bodym = union(spoly([(f(-0.42), base - s * 0.62), (f(-0.2), base - s * 0.68), (f(0.2), base - s * 0.72), (f(0.38), base - s * 0.64),
                         (f(0.4), base - s * 0.4), (f(0.1), base - s * 0.3), (f(-0.3), base - s * 0.32), (f(-0.44), base - s * 0.42)], 5),
                  ell(f(-0.42), base - s * 0.3, s * 0.035), tail)
    if graze:
        neck = sline([(f(0.3), base - s * 0.6), (f(0.42), base - s * 0.4), (f(0.48), base - s * 0.24)], s * 0.2)
        hx, hy, ha = f(0.52), base - s * 0.15, -35
    else:
        neck = sline([(f(0.3), base - s * 0.62), (f(0.44), base - s * 0.66)], s * 0.22)
        hx, hy, ha = f(0.54), base - s * 0.62, 25
    head = ellp(hx, hy, s * 0.13, s * 0.09, ha * d)
    muz = ellp(hx + d * s * 0.08 * math.cos(math.radians(ha)), hy + s * 0.08 * math.sin(math.radians(ha)), s * 0.065, s * 0.06, ha * d)
    hb = (hx - d * s * 0.05 * math.cos(math.radians(ha)), hy - s * 0.05 * math.sin(math.radians(ha)) - s * 0.05)
    horns = union(sline([hb, (hb[0] - d * s * 0.1, hb[1] - s * 0.02), (hb[0] - d * s * 0.12, hb[1] - s * 0.12)], s * 0.04),
                  sline([hb, (hb[0] + d * s * 0.04, hb[1] - s * 0.06), (hb[0] + d * s * 0.01, hb[1] - s * 0.14)], s * 0.035))
    for (m, c, b) in ((legs, darken(col, 0.2), s * 0.03), (hooves, '#2a2018', s * 0.01), (bodym, col, s * 0.07), (horns, horn, s * 0.012),
                      (neck, col, s * 0.06), (head, darken(col, 0.05), s * 0.04), (muz, '#e8c8b0', s * 0.025)):
        cv.shape(m, c, bevel=b, gloss=0.25, shadow=0.2, outline=0.5, ow=0.005)
    cv.over('#f4ece0', union(ellp(f(-0.1), base - s * 0.5, s * 0.12, s * 0.09), ellp(f(0.18), base - s * 0.42, s * 0.1, s * 0.06)) * bodym * 0.9)
    ex, ey = hx - d * s * 0.02, hy - s * 0.035
    cv.over(INK, ell(ex, ey, s * 0.022))
    if haze:
        cv.over(hazec, union(legs, hooves, bodym, neck, head, horns, muz) * haze)


# ============================================================== 7. EUREKA
def laurel(cv, cx, cy, rx, ry, col='#f0c030'):
    lv = Z()
    for k in range(18):
        t = 2 * math.pi * k / 18.0
        x, y = cx + rx * math.cos(t), cy + ry * math.sin(t)
        lv = union(lv, ellp(x, y, 0.014, 0.0075, math.degrees(t) + 90 + (25 if k % 2 else -25)))
    ringm = ring(cx, cy, rx, ry, 0.006)
    m = union(lv, ringm)
    cv.shape(m, col, bevel=0.004, gloss=0.8, shadow=0.25, outline=0.5, ow=0.004)
    cv.glow(m, '#fff0a0', 0.015, 0.5)
    return m


def awning(cv, x0, x1, y0, y1, c1, c2, rng, poles=True, slope=0.02):
    can = poly([(x0, y0), (x1, y0 + slope), (x1 + 0.02, y1), (x0 - 0.02, y1)])
    cv.shape(can, c1, bevel=0.008, gloss=0.25, shadow=0.35)
    stripes = (np.sin((XN - x0) * 2 * math.pi / 0.065) > 0).astype(np.float32)
    cv.over(c2, can * blur(stripes, 0.001))
    val = Z()
    for x in np.arange(x0 - 0.02, x1 + 0.02, 0.04):
        val = union(val, ell(x + 0.02, y1, 0.021, 0.018) * band(y1 - 0.001, 2))
    cv.shape(union(val, rect(x0 - 0.02, y1 - 0.012, x1 + 0.02, y1)), c1, bevel=0.005, gloss=0.25, shadow=0.25)
    if poles:
        cv.shape(rects([(x0 + 0.004, y1, x0 + 0.014, 0.66), (x1 - 0.014, y1, x1 - 0.004, 0.66)]), '#6a4a2a', bevel=0.003, shadow=0.2, outline=0.45)


@reg
def hz_qa_eureka():
    cv = Canvas(4107)
    cv.fill(vgrad('#3a86da', '#cde8f8', 0.0, 0.5))
    n = noise(cv.rng, 4, 3)
    cv.over('#ffffff', np.clip((n - 0.55) * 2.4, 0, 1) * 0.4 * vmask(0.3, 0.0))
    # hill with a temple far behind (left)
    hillm = spoly([(-0.1, 0.3), (0.05, 0.16), (0.2, 0.12), (0.34, 0.2), (0.42, 0.3)], 6)
    cv.shape(hillm, '#9ab070', bevel=0.02, gloss=0.1, shadow=0, outline=0.3)
    cv.shape(rect(0.1, 0.085, 0.27, 0.13), '#f4efe2', bevel=0.004, gloss=0.2, shadow=0.15, outline=0.35)
    cv.shape(poly([(0.095, 0.09), (0.185, 0.05), (0.275, 0.09)]), '#ece4d0', bevel=0.004, shadow=0.1, outline=0.35)
    cv.mul(rects([(x, 0.095, x + 0.008, 0.125) for x in np.arange(0.115, 0.26, 0.02)]), 0.25)
    # the stoa
    cv.shape(band(0.165, 0.2), '#bc5a3a', bevel=0.006, gloss=0.3, shadow=0.3)
    cv.shape(band(0.195, 0.262), '#f4eee2', bevel=0.008, gloss=0.25, shadow=0.35)
    cv.mul(band(0.235, 0.24), 0.12)
    cv.over(vgrad('#8c9cb0', '#c4beb0', 0.26, 0.56), band(0.262, 0.565))
    for x in np.arange(-0.02, 1.08, 0.125):
        shaft = rect(x - 0.02, 0.262, x + 0.02, 0.565)
        cv.shape(shaft, hgrad('#fffaf0', '#c8bea8', x - 0.02, x + 0.022), bevel=0.012, gloss=0.3, shadow=0.35)
        cv.mul(rects([(x - 0.009 + k * 0.009, 0.28, x - 0.006 + k * 0.009, 0.555) for k in range(3)]), 0.08)
        cv.shape(rect(x - 0.03, 0.256, x + 0.03, 0.274), '#f6f0e4', bevel=0.004, shadow=0.2)
    cv.shape(band(0.56, 0.6), '#ece2ce', bevel=0.006, gloss=0.2, shadow=0.3)
    # pavement
    cv.over(vgrad('#eadcbe', '#c2a882', 0.6, 1.0), band(0.6, 1.1))
    jl = [((XMIN, y), (XMAX, y)) for y in (0.64, 0.7, 0.78, 0.88)] + [((0.5 + (k - 6) * 0.06, 0.6), (0.5 + (k - 6) * 0.2, 1.0)) for k in range(13)]
    cv.mul(lines(jl, 0.003) * band(0.6, 1.1), 0.12)
    # left stall: oranges and grapes, the trader drops an apple
    awning(cv, -0.03, 0.32, 0.29, 0.36, '#f4f0e6', '#c8402e', cv.rng)
    tr = body(cv, (0.17, 0.52), (0.17, 0.7), 0.42, d=1, arms=([(0.11, 0.56), (0.09, 0.46)], [(0.25, 0.53), (0.29, 0.45)]),
              cloth='#5a8a5a', skin='#c8885c', head=(0.175, 0.47))
    hd(cv, 0.178, 0.468, 0.044, '#c8885c', d=1, expr='surprise', hair='short', hairc='#2a1a10', beard='short', beardc='#3a2414', look=(1, 0))
    cv.shape(ell(0.33, 0.5, 0.017), '#d83a2a', bevel=0.006, gloss=0.6, shadow=0.25, outline=0.5, ow=0.004)
    motion(cv, [[(0.31, 0.47), (0.305, 0.44)], [(0.335, 0.465), (0.335, 0.44)]], '#ffffff', 0.004, 0.8)
    cv.shape(rect(-0.03, 0.6, 0.33, 0.66), '#8a5a34', bevel=0.008, gloss=0.25, shadow=0.35)
    cv.shape(rect(-0.03, 0.66, 0.33, 0.72), '#a8442e', bevel=0.006, gloss=0.2, shadow=0.2)
    org = ells([(0.03 + 0.03 * i + 0.015 * (j % 2), 0.592 - 0.022 * j, 0.016, 0.016) for j in range(3) for i in range(4 - j)])
    cv.shape(org, '#f09020', bevel=0.007, gloss=0.5, shadow=0.2, outline=0.5, ow=0.004)
    grp = ells([(0.2 + 0.013 * (i - j * 0.5), 0.575 + 0.012 * j, 0.008, 0.008) for j in range(3) for i in range(4 - j)])
    cv.shape(grp, '#6a3a8a', bevel=0.004, gloss=0.6, shadow=0.2, outline=0.5, ow=0.003)
    # right stall: pottery
    awning(cv, 0.7, 1.05, 0.3, 0.37, '#f4f0e6', '#2a68b8', cv.rng)
    cv.shape(rect(0.68, 0.6, 1.05, 0.66), '#8a5a34', bevel=0.008, gloss=0.25, shadow=0.35)
    for (x, h, c) in ((0.76, 0.1, '#c0663a'), (0.84, 0.13, '#2a2a2a'), (0.92, 0.09, '#c0663a'), (0.99, 0.12, '#b85a30')):
        jm = union(ell(x, 0.6 - h * 0.45, h * 0.3, h * 0.36), rect(x - h * 0.1, 0.6 - h, x + h * 0.1, 0.6 - h * 0.7), ell(x, 0.6 - h, h * 0.15, h * 0.05))
        cv.shape(jm, c, bevel=0.01, gloss=0.4, shadow=0.3, outline=0.5, ow=0.004)
        cv.over('#e8a060' if c == '#2a2a2a' else '#2a1a10', ring(x, 0.6 - h * 0.45, h * 0.24, h * 0.06, 0.004) * jm * 0.8)
    # wet footprints behind the runner
    fp = ells([(0.24, 0.92, 0.02, 0.009), (0.13, 0.95, 0.02, 0.009), (0.3, 0.87, 0.018, 0.008), (0.06, 0.885, 0.018, 0.008)])
    cv.over('#8a9aa8', fp * 0.45)
    # the dog chasing him
    dog_run(cv, 0.2, 0.935, 0.22, d=1)
    # the philosopher: wet, towel slipping, crown held high
    sk = '#d8986c'
    ph = body(cv, (0.505, 0.515), (0.47, 0.715), 0.62, d=1, arms=([(0.43, 0.43), (0.385, 0.33)], [(0.6, 0.44), (0.645, 0.34)]),
              legs=([(0.39, 0.8), (0.3, 0.82)], [(0.575, 0.79), (0.585, 0.94)]), cloth=sk, skin=sk, sleeve=0, head=(0.52, 0.44),
              sw=0.28, hw=0.22)
    towel = spoly([(0.395, 0.665), (0.47, 0.645), (0.56, 0.635), (0.575, 0.7), (0.55, 0.77), (0.47, 0.8), (0.4, 0.795), (0.38, 0.73)], 4)
    flap = spoly([(0.4, 0.69), (0.33, 0.66), (0.27, 0.69), (0.3, 0.73), (0.395, 0.75)], 4)
    cv.shape(flap, '#e8e4da', bevel=0.012, gloss=0.2, shadow=0.25, outline=0.5)
    cv.shape(towel, '#f8f6f0', bevel=0.016, gloss=0.25, shadow=0.3, outline=0.5)
    cv.over('#3a78c8', towel * band(0.765, 0.785) * 0.9)
    cv.over('#3a78c8', flap * (np.abs(XN - 0.31) < 0.008) * 0.0)
    cv.mul(towel * lines([((0.43, 0.66), (0.44, 0.79)), ((0.5, 0.65), (0.5, 0.79))], 0.004), 0.12)
    hd(cv, 0.522, 0.44, 0.058, sk, d=1, expr='shout', hair='bald', hairc='#9a9690', beard='full', beardc='#a8a49c', tilt=-14, blush=0.25)
    laurel(cv, 0.655, 0.3, 0.05, 0.032)
    cv.shape(ell(0.645, 0.34, 0.017), sk, bevel=0.006, gloss=0.3, shadow=0, outline=0.5, ow=0.004)
    # wet sheen and flying drops
    rim(cv, ph['mask'], '#ffffff', -0.6, -1, 0.4, 0.006)
    dm = Z()
    for (x, y, a) in ((0.36, 0.42, -150), (0.33, 0.52, 180), (0.42, 0.6, 170), (0.62, 0.52, -10), (0.68, 0.44, -20), (0.3, 0.6, 175),
                      (0.58, 0.62, 10), (0.44, 0.36, -120), (0.6, 0.36, -60), (0.25, 0.77, 180), (0.36, 0.86, 160)):
        dm = union(dm, drop_m(x, y, 0.008, a + 180))
    cv.shape(dm, '#bfe4ff', bevel=0.004, gloss=0.8, shadow=0.1, outline=0.35, ow=0.003)
    splash = union(*[drop_m(0.585 + dx, 0.95 + dy, 0.006, a) for (dx, dy, a) in ((-0.05, -0.03, 200), (0.05, -0.035, -20), (0.0, -0.05, -90))])
    cv.shape(splash, '#cfeaff', bevel=0.003, gloss=0.7, shadow=0, outline=0.3, ow=0.003)
    # the woman covering the child's eyes (right)
    wsk = '#e0aa80'
    wm = body(cv, (0.86, 0.545), (0.86, 0.75), 0.56, d=-1, arms=([(0.925, 0.6), (0.94, 0.5)], None), legs=(None, None),
              cloth='#7a52a8', skin=wsk, sleeve=0.45, robe=[(0.8, 0.7), (0.92, 0.7), (0.97, 0.99), (0.76, 0.99)], head=(0.855, 0.485))
    hd(cv, 0.855, 0.483, 0.05, wsk, d=-1, expr='surprise', hair='bun', hairc='#2a1810', look=(1, 0))
    cm = body(cv, (0.765, 0.74), (0.765, 0.85), 0.3, d=-1, arms=([(0.8, 0.8), (0.8, 0.86)], [(0.73, 0.8), (0.72, 0.86)]),
              legs=([(0.775, 0.92), (0.78, 0.98)], [(0.75, 0.92), (0.745, 0.98)]), cloth='#4a9a50', skin='#d8a078', head=(0.76, 0.7),
              robe=[(0.73, 0.82), (0.8, 0.82), (0.81, 0.9), (0.72, 0.9)])
    hd(cv, 0.76, 0.695, 0.042, '#d8a078', d=-1, expr='grin', hair='short', hairc='#4a2a14')
    arm_draw(cv, [(0.835, 0.6), (0.81, 0.665), (0.775, 0.688)], 0.56, wsk, '#7a52a8', sleeve=0.45, hand_r=0.6)
    hand = union(ellp(0.748, 0.689, 0.032, 0.014, -6), *[ellp(0.722 + 0.004 * k, 0.682 + 0.006 * k, 0.012, 0.005, -10) for k in range(3)])
    cv.shape(hand, wsk, bevel=0.005, gloss=0.25, shadow=0.25, outline=0.5, ow=0.004)
    return fin(cv)


# ============================================================== 3. STOMACH BAG
@reg
def hz_qa_stomach_bag():
    cv = Canvas(4103)
    cv.fill(vgrad('#3a84d8', '#d4ecfa', 0.0, 0.5))
    n = noise(cv.rng, 3.5, 4)
    cv.over('#ffffff', np.clip((n - 0.55) * 3.0, 0, 1) * 0.5 * vmask(0.45, 0.05))
    cv.add('#fff6d0', rmask(0.85, 0.1, 0.4) ** 2 * 0.5)
    for (x, y, k) in ((0.2, 0.2, 1.0), (0.72, 0.28, 0.75)):
        cl = ells([(x + dx * k, y + dy * k, r * k, r * k) for (dx, dy, r) in ((-0.09, 0.0, 0.045), (-0.03, -0.035, 0.06), (0.04, -0.02, 0.055), (0.1, 0.005, 0.04), (0.0, 0.01, 0.05))])
        cl = cl * band(-1, y + 0.03 * k)
        cv.shape(cl, vgrad('#ffffff', '#c8d8ea', y - 0.09 * k, y + 0.03 * k), bevel=0.025 * k, gloss=0.1, shadow=0, outline=0.15)
    for (x, y) in ((0.45, 0.14), (0.5, 0.17), (0.56, 0.12)):
        cv.over('#2a3040', line(arcpts(x - 0.012, y, 0.012, 0.008, 200, 340, 6) + arcpts(x + 0.012, y, 0.012, 0.008, 200, 340, 6), 0.0035))
    K.hills(cv, 0.44, '#7aa8a0', 0.03, seed_scale=3, soft=1.5)
    K.hills(cv, 0.52, '#7cb850', 0.035, seed_scale=4, soft=1.2)
    gm = K.hills(cv, 0.62, '#8ccc54', 0.025, seed_scale=3, soft=1.0)
    cv.over(vgrad('#94d05a', '#4e9a36', 0.6, 1.0), gm)
    tufts = []
    for _ in range(140):
        x, y = cv.rng.random() * 1.1 - 0.05, 0.62 + cv.rng.random() * 0.38
        h = 0.008 + 0.02 * (y - 0.6)
        tufts.append(((x, y), (x + (cv.rng.random() - 0.5) * 0.01, y - h)))
    cv.over('#3c7a2a', lines(tufts, 0.003) * 0.6)
    flowers = ells([(cv.rng.random(), 0.64 + cv.rng.random() * 0.34, 0.004, 0.004) for _ in range(40)])
    cv.over('#fff6a0', flowers * 0.8)
    # grazing cattle on the slopes
    cattle(cv, 0.16, 0.6, 0.17, d=1, col='#8a4a28', haze=0.15)
    cattle(cv, 0.86, 0.58, 0.15, d=-1, col='#6a3e24', graze=False, haze=0.2)
    cattle(cv, 0.62, 0.66, 0.22, d=-1, col='#a0623a')
    # the rock and the herder sitting on it
    rockm = spoly([(0.14, 0.97), (0.16, 0.85), (0.26, 0.79), (0.42, 0.78), (0.52, 0.84), (0.55, 0.97)], 6)
    cv.shape(rockm, vgrad('#b4aea0', '#7a7468', 0.78, 0.97), bevel=0.03, gloss=0.2, shadow=0.4)
    cv.mul(rockm * np.clip((noise(cv.rng, 30, 2) - 0.5) * 3, 0, 1), 0.2)
    sk = '#e0845c'
    cl = '#e4d4ae'
    hb = body(cv, (0.34, 0.565), (0.355, 0.775), 0.64, d=1,
              arms=([(0.4, 0.69), (0.5, 0.715)], [(0.45, 0.63), (0.425, 0.545)]),
              legs=([(0.48, 0.79), (0.485, 0.94)], [(0.5, 0.8), (0.51, 0.955)]), cloth=cl, skin=sk, sleeve=0.4, head=(0.36, 0.48),
              leg_front=True, robe=[(0.29, 0.72), (0.42, 0.72), (0.47, 0.82), (0.3, 0.83)], shoe='#6a4426')
    cv.shape(band(0.715, 0.73) * hb['mask'] * hmask(0.27, 0.28) * hmask(0.44, 0.43), '#7a4a26', bevel=0.003, shadow=0, outline=0.3)
    # the leather pouch, open: curds in whey
    px, py = 0.555, 0.735
    pouch = spoly([(px - 0.062, py - 0.01), (px - 0.088, py + 0.04), (px - 0.06, py + 0.09), (px + 0.0, py + 0.1), (px + 0.065, py + 0.085),
                   (px + 0.09, py + 0.035), (px + 0.062, py - 0.01)], 5)
    cv.shape(pouch, rgrad(px - 0.03, py + 0.02, 0.12, '#b07038', '#6a3c1a'), bevel=0.025, gloss=0.35, shadow=0.35)
    cv.mul(pouch * lines([((px - 0.06, py + 0.02), (px - 0.035, py + 0.085)), ((px + 0.05, py + 0.02), (px + 0.03, py + 0.09)),
                          ((px - 0.01, py + 0.03), (px, py + 0.095))], 0.004), 0.3)
    lip = ring(px, py - 0.012, 0.07, 0.026, 0.014)
    cv.shape(lip, '#9a6234', bevel=0.006, gloss=0.4, shadow=0.15, outline=0.5, ow=0.004)
    cv.over('#eef0cc', ell(px, py - 0.012, 0.058, 0.017))
    curds = ells([(px - 0.03, py - 0.014, 0.014, 0.009), (px + 0.0, py - 0.008, 0.016, 0.01), (px + 0.03, py - 0.014, 0.013, 0.008),
                  (px - 0.012, py - 0.022, 0.011, 0.007), (px + 0.018, py - 0.024, 0.01, 0.007)])
    cv.shape(curds, '#ffffff', bevel=0.004, gloss=0.6, shadow=0.15, outline=0.35, ow=0.003)
    cv.shape(sline([(px + 0.06, py - 0.0), (px + 0.1, py + 0.03), (px + 0.095, py + 0.08)], 0.006), '#5a3418', bevel=0.002, gloss=0.3, shadow=0.2, outline=0.45, ow=0.003)
    cv.shape(ell(px + 0.095, py + 0.085, 0.008), '#5a3418', bevel=0.003, gloss=0.3, shadow=0.1, outline=0.45, ow=0.003)
    cv.shape(ell(0.497, 0.722, 0.019), sk, bevel=0.007, gloss=0.25, shadow=0.1, outline=0.5, ow=0.004)
    # the curd going into his mouth
    hd(cv, 0.362, 0.476, 0.062, sk, d=1, expr='delight', hair='tousled', hairc='#4a2a14', beard='short', beardc='#5a341a', look=(1, 0.6), blush=0.45, nose=0.2)
    cv.shape(ell(0.42, 0.53, 0.013, 0.01), '#ffffff', bevel=0.004, gloss=0.6, shadow=0.15, outline=0.45, ow=0.003)
    cv.shape(ell(0.43, 0.548, 0.021), sk, bevel=0.007, gloss=0.25, shadow=0.1, outline=0.5, ow=0.004)
    sparkles(cv, 6, 0.45, 0.66, 0.62, 0.72, '#ffffff', 0.003, 0.006, a=0.9, glow=0.5)
    # his dog, hoping
    dog_sit(cv, 0.8, 0.955, 0.34, d=-1, col='#c8843e')
    return fin(cv)


# ============================================================== 8. STICKY SANDALS
def sheep(cv, cx, base, s, d=1, wool='#f2eee4', face='#2a2422', expr='mild', haze=0.0, hazec='#cfe6f2'):
    f = lambda u: cx + d * u * s
    y = lambda v: base + v * s
    legs = lines([((f(u), y(-0.25)), (f(u), y(0.0))) for u in (-0.2, -0.1, 0.12, 0.22)], s * 0.05)
    cv.shape(legs, face, bevel=0.003, gloss=0.2, shadow=0.25, outline=0.5, ow=0.004)
    es = [(f(0.0), y(-0.4), s * 0.3, s * 0.18)]
    for k in range(11):
        t = 2 * math.pi * k / 11.0
        es.append((f(0.0) + s * 0.29 * math.cos(t), y(-0.4) + s * 0.17 * math.sin(t), s * 0.08, s * 0.08))
    wm = ells(es)
    cv.shape(wm, wool, bevel=s * 0.06, gloss=0.15, shadow=0.3, outline=0.5, ow=0.005)
    cv.mul(wm * np.clip((noise(cv.rng, 70, 1) - 0.5) * 3, 0, 1), 0.1)
    hx, hy = f(0.3), y(-0.5)
    ears = union(ellp(f(0.22), y(-0.58), s * 0.07, s * 0.03, -20 * d), ellp(f(0.38), y(-0.6), s * 0.06, s * 0.028, 25 * d))
    cv.shape(ears, face, bevel=0.003, gloss=0.2, shadow=0, outline=0.5, ow=0.004)
    hm = ellp(hx, hy, s * 0.085, s * 0.12, -15 * d)
    cv.shape(hm, face, bevel=s * 0.03, gloss=0.3, shadow=0.15, outline=0.5, ow=0.005)
    cv.shape(ell(f(0.28), y(-0.6), s * 0.06, s * 0.04), wool, bevel=0.004, gloss=0.2, shadow=0, outline=0.4, ow=0.004)
    for ex in (f(0.27), f(0.335)):
        cv.over(EYEW, ell(ex, y(-0.52), s * 0.024, s * 0.024))
        cv.over(INK, ell(ex - d * s * 0.004, y(-0.515), s * 0.014, s * 0.014))
        if expr == 'mild':
            cv.over(face, ell(ex, y(-0.535), s * 0.028, s * 0.016) * band(-1, y(-0.522)))
    m = union(wm, hm, ears)
    if haze:
        cv.over(hazec, m * haze)
    return m


@reg
def hz_qa_sticky_sandals():
    cv = Canvas(4108)
    cv.fill(vgrad('#3a84d6', '#d2e8f6', 0.0, 0.52))
    K.mountains(cv, 0.47, '#8a9ab4', n=3, height=0.16, snow=False)
    cv.over('#d2e8f6', band(0.3, 0.5) * vmask(0.3, 0.5) * 0.35)
    K.hills(cv, 0.5, '#c4a466', 0.04, seed_scale=3, soft=1.2)
    gm = K.hills(cv, 0.6, '#c8a868', 0.03, seed_scale=4, soft=1.0)
    cv.over(vgrad('#d0b070', '#9a7a48', 0.58, 1.0), gm)
    cv.img = np.clip(cv.img * (0.92 + 0.16 * noise(cv.rng, 20, 2)[..., None]), 0, 1)
    for (x, y, r_) in ((0.06, 0.55, 0.05), (0.62, 0.53, 0.035), (0.95, 0.56, 0.06), (0.78, 0.5, 0.03)):
        cv.shape(union(ell(x, y, r_, r_ * 0.7), ell(x + r_ * 0.6, y + r_ * 0.15, r_ * 0.6, r_ * 0.5)), '#5a6a34', bevel=0.012, gloss=0.2, shadow=0.3)
    for (x, y, r_) in ((0.62, 0.95, 0.03), (0.9, 0.7, 0.02), (0.56, 0.62, 0.015)):
        cv.shape(ell(x, y, r_, r_ * 0.6), '#bcb4a4', bevel=0.008, gloss=0.2, shadow=0.3)
    # the lodestone
    rx = [(0.03, 0.9), (0.02, 0.7), (0.09, 0.52), (0.22, 0.42), (0.38, 0.42), (0.5, 0.52), (0.55, 0.68), (0.52, 0.86), (0.4, 0.93), (0.15, 0.94)]
    rockm = spoly(rx, 6)
    cv.shape(rockm, rgrad(0.22, 0.5, 0.5, '#565a66', '#22242c'), bevel=0.05, gloss=0.55, shadow=0.45, outline=0.6)
    # facets: lit planes on the upper left, dark ones low right, metallic sheen and cracks
    for (pts, k) in (([(0.1, 0.52), (0.22, 0.43), (0.3, 0.5), (0.18, 0.6)], 0.22), ([(0.3, 0.44), (0.38, 0.43), (0.47, 0.5), (0.36, 0.55)], 0.16),
                     ([(0.05, 0.66), (0.16, 0.62), (0.2, 0.74), (0.06, 0.8)], 0.1)):
        cv.add('#a8b4cc', poly(pts, soft=2.0) * rockm * k)
    for (pts, k) in (([(0.36, 0.7), (0.53, 0.66), (0.52, 0.86), (0.38, 0.9)], 0.35), ([(0.12, 0.84), (0.3, 0.8), (0.36, 0.92), (0.14, 0.94)], 0.3)):
        cv.mul(poly(pts, soft=2.0) * rockm, k)
    tex = noise(cv.rng, 18, 3)
    cv.add('#8a9cc0', rockm * np.clip((tex - 0.5) * 2.5, 0, 1) * 0.18)
    cv.mul(lines([((0.24, 0.43), (0.27, 0.52), (0.25, 0.6)), ((0.45, 0.62), (0.4, 0.7))], 0.004) * rockm, 0.5)
    for (gx, gy, r_) in ((0.2, 0.47, 0.012), (0.36, 0.46, 0.008), (0.1, 0.62, 0.007), (0.44, 0.56, 0.006)):
        cv.add('#eef4ff', star(gx, gy, r_, 4, 0.22) * 0.85)
    # things stuck to its side: a knife, nails, a brooch
    kn = poly([(0.11, 0.6), (0.2, 0.565), (0.205, 0.58), (0.12, 0.612)])
    cv.shape(kn, '#c8ccd4', bevel=0.004, gloss=0.8, shadow=0.35, outline=0.5, ow=0.004)
    cv.shape(rrect(0.2, 0.56, 0.255, 0.578, 0.006) if False else spoly([(0.2, 0.567), (0.25, 0.548), (0.256, 0.562), (0.206, 0.582)], 3), '#7a4a26', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.5, ow=0.004)
    for (x, y, a) in ((0.17, 0.72, 20), (0.205, 0.76, -30), (0.14, 0.79, 60), (0.24, 0.7, -60)):
        nm = union(line([rp((x, y), (x, y), 0), rp((x + 0.045, y), (x, y), a)], 0.006), ell(x, y, 0.009, 0.009))
        cv.shape(nm, '#9aa0aa', bevel=0.003, gloss=0.6, shadow=0.35, outline=0.5, ow=0.004)
    cv.shape(ring(0.33, 0.5, 0.022, 0.022, 0.008), '#c88a3a', bevel=0.004, gloss=0.7, shadow=0.35, outline=0.5, ow=0.004)
    cv.shape(line([(0.31, 0.51), (0.355, 0.485)], 0.005), '#8a9098', bevel=0.002, gloss=0.6, shadow=0.2, outline=0.45, ow=0.003)
    # the shepherd pulling, foot and staff tip clamped to the rock
    sk = '#d89a68'
    staff = line([(0.52, 0.565), (0.8, 0.435)], 0.012)
    cv.shape(staff, '#8a6234', bevel=0.004, gloss=0.3, shadow=0.35, outline=0.5)
    cv.shape(line([(0.515, 0.567), (0.545, 0.553)], 0.016), '#5a5e66', bevel=0.004, gloss=0.6, shadow=0.1, outline=0.5)
    sb = body(cv, (0.78, 0.5), (0.71, 0.71), 0.62, d=-1,
              arms=([(0.71, 0.54), (0.665, 0.5)], [(0.68, 0.565), (0.61, 0.522)]),
              legs=([(0.79, 0.81), (0.86, 0.93)], [(0.62, 0.71), (0.545, 0.765)]), cloth='#c8603a', skin=sk, sleeve=0.3,
              head=(0.81, 0.43), robe=[(0.66, 0.66), (0.76, 0.68), (0.8, 0.79), (0.7, 0.8)], leg_front=True)
    # sandal on the ground, and the stuck one: toes up, hobnailed sole flat against the rock
    cv.shape(ellp(0.875, 0.93, 0.038, 0.013), '#6a3e1e', bevel=0.004, gloss=0.3, shadow=0.25, outline=0.5, ow=0.004)
    cv.shape(ellp(0.872, 0.922, 0.032, 0.012), sk, bevel=0.005, gloss=0.25, shadow=0, outline=0.5, ow=0.004)
    cv.over('#5a3418', lines([((0.855, 0.912), (0.86, 0.932)), ((0.875, 0.91), (0.88, 0.932))], 0.004))
    cv.shape(ellp(0.552, 0.748, 0.016, 0.036, 6), sk, bevel=0.006, gloss=0.25, shadow=0.2, outline=0.5, ow=0.004)
    cv.over('#5a3418', lines([((0.54, 0.735), (0.566, 0.738)), ((0.54, 0.758), (0.566, 0.762))], 0.004))
    sole = ellp(0.537, 0.75, 0.008, 0.042, 6)
    cv.shape(sole, '#5a3418', bevel=0.003, gloss=0.3, shadow=0.1, outline=0.55, ow=0.004)
    cv.add('#e8eef8', ells([(0.535, 0.722 + 0.013 * k, 0.0032, 0.0032) for k in range(5)]) * 0.95)
    hd(cv, 0.815, 0.425, 0.06, sk, d=-1, expr='strain', hair='tousled', hairc='#3a2210', blush=0.85, tilt=-12)
    dm = union(drop_m(0.9, 0.38, 0.007, -60), drop_m(0.87, 0.35, 0.006, -100), drop_m(0.92, 0.43, 0.006, -20))
    cv.shape(dm, '#cfeaff', bevel=0.003, gloss=0.7, shadow=0.1, outline=0.35, ow=0.003)
    # magnetic 'zing' around the stuck tip and sole
    zz = [arcpts(0.53, 0.56, r_, r_, 120, 240, 8) for r_ in (0.03, 0.045)] + [arcpts(0.54, 0.76, r_, r_, 110, 250, 8) for r_ in (0.035, 0.052)]
    motion(cv, zz, '#fff6c0', 0.004, 0.85)
    # the sheep, mildly interested
    sheep(cv, 0.93, 0.66, 0.16, d=-1, haze=0.12)
    sheep(cv, 0.2, 0.985, 0.3, d=1)
    sheep(cv, 0.68, 0.99, 0.26, d=-1)
    return fin(cv)


# ============================================================== 1. FOOL'S GOLD
def hide_tent(cv, x, b, s, col='#4a3020', tusks=False, lit=None):
    tm = spoly([(x - s * 0.58, b + 0.02), (x - s * 0.45, b - s * 0.45), (x - s * 0.12, b - s * 0.78), (x + s * 0.12, b - s * 0.78),
                (x + s * 0.45, b - s * 0.45), (x + s * 0.58, b + 0.02)], 6) * band(-1, b)
    cv.shape(tm, col, bevel=0.03, gloss=0.15, shadow=0.3, outline=0.5)
    cv.mul(tm * lines([((x - s * 0.2, b - s * 0.76), (x - s * 0.36, b)), ((x + s * 0.2, b - s * 0.76), (x + s * 0.36, b)), ((x - s * 0.5, b - s * 0.3), (x + s * 0.5, b - s * 0.3))], 0.004), 0.3)
    cv.shape(lines([((x - s * 0.05, b - s * 0.74), (x - s * 0.12, b - s * 0.96)), ((x + s * 0.05, b - s * 0.74), (x + s * 0.13, b - s * 0.94))], 0.007),
             '#2a1a10', bevel=0.002, shadow=0, outline=0.4, ow=0.004)
    door = spoly([(x - s * 0.14, b + 0.01), (x - s * 0.11, b - s * 0.32), (x, b - s * 0.42), (x + s * 0.11, b - s * 0.32), (x + s * 0.14, b + 0.01)], 4) * band(-1, b)
    cv.shape(door, '#100806', bevel=0, shadow=0, outline=0.3)
    if tusks:
        tk = union(sline([(x - s * 0.2, b), (x - s * 0.25, b - s * 0.3), (x - s * 0.1, b - s * 0.56), (x + s * 0.02, b - s * 0.54)], s * 0.05),
                   sline([(x + s * 0.2, b), (x + s * 0.25, b - s * 0.3), (x + s * 0.1, b - s * 0.56), (x - s * 0.02, b - s * 0.54)], s * 0.05))
        cv.shape(tk, '#e0d4b8', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.5, ow=0.005)
    if lit:
        rim(cv, tm, lit[0], lit[1], lit[2], lit[3], 0.008)


def pyrite(cv, x, y, c):
    """Glittering brassy lump of fool's gold: a cluster of little cubes (c = half size of the biggest)."""
    allm = Z()
    for (dx, dy, k) in sorted(((0.0, 0.0, 1.0), (-0.95, 0.55, 0.75), (0.85, 0.5, 0.8), (0.05, 1.05, 0.7), (-0.5, -0.55, 0.55)), key=lambda t: t[1]):
        cx, cy, cc = x + dx * c, y + dy * c, c * k
        top = [(cx, cy - cc), (cx + cc * 0.87, cy - cc * 0.5), (cx, cy), (cx - cc * 0.87, cy - cc * 0.5)]
        rt = [(cx, cy), (cx + cc * 0.87, cy - cc * 0.5), (cx + cc * 0.87, cy + cc * 0.5), (cx, cy + cc)]
        hexm = poly([(cx, cy - cc), (cx + cc * 0.87, cy - cc * 0.5), (cx + cc * 0.87, cy + cc * 0.5), (cx, cy + cc), (cx - cc * 0.87, cy + cc * 0.5), (cx - cc * 0.87, cy - cc * 0.5)])
        cv.shape(hexm, '#d4b040', bevel=0.003, gloss=0.5, shadow=0.15, outline=0.6, ow=0.003)
        cv.over('#fff2a0', poly(top) * 0.9)
        cv.over('#8a6618', poly(rt) * 0.75)
        allm = union(allm, hexm)
    cv.glow(allm, '#ffd860', 0.03, 0.85)
    for (gx, gy, r_) in ((x - c * 0.2, y - c * 0.9, c * 1.6), (x + c * 1.4, y + c * 0.1, c * 1.1), (x - c * 1.5, y + c * 0.5, c * 0.9)):
        cv.add('#ffffff', star(gx, gy, r_, 4, 0.16) * 0.95)
    return allm


def flint(cv, x, y, s, ang=0.0):
    """Flint nodule: chalky cortex outside, the struck face dark and glassy."""
    m = poly(tfm([(-1, 0.1), (-0.6, -0.7), (0.3, -0.9), (1.0, -0.3), (0.9, 0.5), (0.1, 0.8), (-0.7, 0.6)], x, y, s, ang))
    cv.shape(m, '#d8d0bc', bevel=s * 0.4, gloss=0.3, shadow=0.25, outline=0.6, ow=0.004)
    f = poly(tfm([(-0.75, 0.05), (-0.35, -0.55), (0.35, -0.65), (0.8, -0.2), (0.7, 0.35), (0.0, 0.55), (-0.5, 0.45)], x, y, s, ang))
    cv.shape(f, '#30303a', bevel=s * 0.3, gloss=0.9, shadow=0, outline=0.4, ow=0.003)
    return m


@reg
def hz_qa_fools_gold():
    cv = Canvas(4117)
    cv.fill(vgrad('#121a42', '#5c6ca4', 0.0, 0.6))
    cv.add('#f0a070', rmask(-0.05, 0.6, 0.55) ** 2 * 0.45)
    K.stars(cv, 45, region=lambda x, y: y < 0.3)
    cv.over('#262e58', spoly([(-0.15, 0.7), (-0.15, 0.52), (0.2, 0.5), (0.45, 0.54), (0.75, 0.49), (1.15, 0.52), (1.15, 0.7)], 6))
    cv.over(vgrad('#3a3448', '#1a1622', 0.58, 1.0), band(0.585, 1.1))
    # hide tents, the big hearth (left)
    hide_tent(cv, 0.06, 0.61, 0.4, '#43364a', lit=('#ff9a50', 1, -0.2, 0.4))
    hide_tent(cv, 0.86, 0.6, 0.44, '#3c3448', lit=('#ffb070', -1, -0.2, 0.25))
    hx_, hy_ = 0.14, 0.75
    cv.add('#ff9040', rmask(hx_, hy_ - 0.1, 0.6) ** 2 * 0.5)
    cv.add('#ffb060', rmask(0.63, 0.75, 0.35) ** 2 * 0.25)
    # the camp's people staring (back right)
    for (x, b_, s_, c, skc, ex, A) in ((0.83, 0.7, 0.34, '#5a4a5a', '#b88a66', 'surprise', ([(0.87, 0.58), (0.87, 0.63)], [(0.79, 0.555), (0.745, 0.535)])),
                                        (0.93, 0.715, 0.3, '#4a5a6a', '#c8946a', 'stare', ([(0.97, 0.6), (0.98, 0.54)], [(0.9, 0.6), (0.895, 0.545)]))):
        pb = body(cv, (x, b_ - s_ * 0.78), (x, b_ - s_ * 0.42), s_, d=-1, arms=A, legs=([(x + 0.01, b_ - s_ * 0.2), (x + 0.015, b_)], [(x - 0.01, b_ - s_ * 0.2), (x - 0.015, b_)]),
                  cloth=c, skin=skc, sleeve=0.6, shoe='#2a2024', head=(x, b_ - s_ * 0.92))
        rim(cv, pb['mask'], '#ffb070', -1, 0.2, 0.45, 0.006)
        hd(cv, x - 0.003, b_ - s_ * 0.92, s_ * 0.11, skc, d=-1, expr=ex, hair='long' if s_ < 0.32 else 'short', hairc='#1e140c', look=(1, 0.4))
    # the hearth
    st = [(hx_ + 0.13 * math.cos(a), hy_ + 0.032 * math.sin(a), 0.024, 0.016) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)]
    cv.shape(ells(st), '#5a4a48', bevel=0.01, gloss=0.2, shadow=0.25)
    cv.add('#ff9a40', ells(st) * 0.35)
    cv.shape(lines([((hx_ - 0.09, hy_ + 0.01), (hx_ + 0.07, hy_ - 0.03)), ((hx_ + 0.09, hy_ + 0.01), (hx_ - 0.06, hy_ - 0.03))], 0.02), '#2a1a10', bevel=0.006, shadow=0, outline=0.4)
    K.flame(cv, hx_, hy_, 0.24, glow=True)
    sparkles(cv, 14, hx_ - 0.06, hy_ - 0.42, hx_ + 0.08, hy_ - 0.25, '#ffc060', 0.002, 0.005, a=1.0, glow=0.6)
    # the old fire-keeper clutching her ember pot, deeply offended
    osk = '#b8866a'
    fk = body(cv, (0.335, 0.445), (0.335, 0.645), 0.56, d=1, arms=([(0.29, 0.54), (0.335, 0.6)], [(0.41, 0.55), (0.405, 0.6)]),
              cloth='#5a3e3a', skin=osk, sleeve=0.75, robe=[(0.27, 0.61), (0.4, 0.61), (0.43, 0.87), (0.24, 0.87)], head=(0.34, 0.385))
    rim(cv, fk['mask'], '#ffa050', -1, -0.1, 0.6, 0.008)
    cv.shape(spoly([(0.27, 0.445), (0.41, 0.445), (0.43, 0.52), (0.34, 0.555), (0.25, 0.52)], 4), '#9a8466', bevel=0.012, gloss=0.2, shadow=0.25, outline=0.5)
    px_, py_ = 0.37, 0.605
    pm = union(ell(px_, py_, 0.042, 0.036), ell(px_, py_ - 0.032, 0.03, 0.01))
    cv.shape(pm, '#8a5236', bevel=0.012, gloss=0.4, shadow=0.3)
    cv.over('#ff7a20', ell(px_, py_ - 0.032, 0.024, 0.0075))
    cv.glow(ell(px_, py_ - 0.035, 0.02, 0.008), '#ff8a30', 0.04, 0.9)
    cv.add('#ffd080', ells([(px_ - 0.008, py_ - 0.034, 0.004, 0.003), (px_ + 0.009, py_ - 0.031, 0.004, 0.003)]))
    steam(cv, px_ + 0.005, py_ - 0.04, 0.12, n=2, w=0.007, a=0.4, spread=0.02, col='#c8c0c8')
    cv.shape(union(ell(0.333, 0.6, 0.016), ell(0.407, 0.6, 0.016)), osk, bevel=0.005, gloss=0.25, shadow=0.15, outline=0.5, ow=0.004)
    hd(cv, 0.34, 0.383, 0.058, osk, d=1, expr='annoyed', hair='bun', hairc='#d4d0c8', tilt=-18, lit=('#ffa050', -1, 0.3, 0.45))
    motion(cv, [arcpts(0.43, 0.36, 0.02, 0.012, 260, 330, 5), arcpts(0.435, 0.385, 0.018, 0.012, 300, 360, 5)], '#e8e4f0', 0.0035, 0.8)
    # the startled flint knapper, cross-legged on his hide
    cv.shape(ellp(0.63, 0.9, 0.2, 0.035), '#6a5240', bevel=0.01, gloss=0.15, shadow=0.3, outline=0.45)
    fl = [poly(tfm([(-1, 0), (0, -0.5), (1, 0), (0, 0.5)], x, y, 0.013, a)) for (x, y, a) in ((0.42, 0.9, 20), (0.47, 0.93, -30), (0.82, 0.91, 60), (0.86, 0.94, -10), (0.78, 0.94, 35))]
    cv.shape(union(*fl), '#5a5a66', bevel=0.003, gloss=0.6, shadow=0.2, outline=0.5, ow=0.003)
    ksk = '#c88a62'
    kb = body(cv, (0.63, 0.555), (0.63, 0.81), 0.68, d=0, arms=([(0.5, 0.645), (0.57, 0.592)], [(0.77, 0.65), (0.695, 0.6)]),
              legs=([(0.5, 0.865), (0.66, 0.895)], [(0.76, 0.865), (0.6, 0.9)]), cloth='#7a5e4c', skin=ksk, sleeve=0.45, legc='#5e4636',
              leg_front=True, back_dark=0.0, head=(0.632, 0.48), sw=0.3, hw=0.26)
    cv.over('#b8a080', kb['mask'] * band(0.79, 0.81) * 0.8)
    hd(cv, 0.632, 0.475, 0.068, ksk, d=0, expr='surprise', hair='tousled', hairc='#24160c', beard='short', beardc='#24160c', look=(0, 1),
       lit=('#ffb060', 0, 1, 0.3))
    pyrite(cv, 0.56, 0.562, 0.022)
    flint(cv, 0.703, 0.578, 0.03, -20)
    cv.shape(union(ell(0.565, 0.597, 0.016), ell(0.697, 0.604, 0.016)), ksk, bevel=0.005, gloss=0.25, shadow=0.15, outline=0.5, ow=0.004)
    # the shower of sparks falling into the tinder at his feet
    tx_, ty_ = 0.63, 0.915
    tm = ells([(tx_ + dx, ty_ + dy, r_, r_ * 0.75) for (dx, dy, r_) in ((0.0, 0.0, 0.03), (-0.025, 0.006, 0.018), (0.026, 0.005, 0.02), (0.008, -0.012, 0.016))])
    cv.shape(tm, '#b07a44', bevel=0.008, gloss=0.2, shadow=0.3, outline=0.55, ow=0.004)
    cv.over('#d8a868', tm * np.clip((noise(cv.rng, 120, 1) - 0.5) * 3, 0, 1) * 0.6)
    cv.glow(ell(tx_ + 0.004, ty_ - 0.008, 0.008), '#ff5a10', 0.02, 1.0)
    cv.over('#ffb040', ell(tx_ + 0.004, ty_ - 0.008, 0.006, 0.004))
    steam(cv, tx_ + 0.004, ty_ - 0.012, 0.16, n=2, w=0.008, a=0.55, spread=0.015, col='#d0ccd8', amp=0.02)
    rng = cv.rng
    sx0, sy0 = 0.632, 0.585
    tails, heads = [], []
    for i in range(34):
        vx, vy = (rng.random() - 0.5) * 0.34, -0.12 + 0.14 * rng.random()
        t1 = 0.12 + 0.8 * rng.random()
        p = lambda t: (sx0 + vx * t, sy0 + vy * t + 0.4 * t * t)
        hx1, hy1 = p(t1)
        if hy1 > ty_ + 0.005 or hy1 < 0.47:
            continue
        tails.append([p(max(0.0, t1 - 0.07)), (hx1, hy1)])
        r_ = 0.0035 + 0.003 * rng.random()
        heads.append((hx1, hy1, r_, r_))
    tm_ = lines(tails, 0.003, soft=0.8)
    hm_ = ells(heads, soft=0.8)
    cv.glow(union(tm_, hm_), '#ff8a20', 0.014, 1.0)
    cv.add('#ffc860', tm_ * 0.8)
    cv.add('#fffbe0', hm_)
    rays = [[(sx0 + math.cos(math.radians(a)) * 0.01, sy0 + math.sin(math.radians(a)) * 0.01),
             (sx0 + math.cos(math.radians(a)) * (0.03 + 0.012 * (k % 2)), sy0 + math.sin(math.radians(a)) * (0.03 + 0.012 * (k % 2)))] for k, a in enumerate(range(0, 360, 45))]
    cv.add('#fff4c0', lines(rays, 0.004, soft=0.8))
    cv.glow(ell(sx0, sy0, 0.014), '#ffd060', 0.035, 1.0)
    cv.add('#ffffff', ell(sx0, sy0, 0.008, soft=1.2))
    sparkles(cv, 16, 0.57, 0.82, 0.7, 0.91, '#ffd070', 0.002, 0.005, a=1.0, glow=0.6)
    return fin(cv, vig=0.35)


# ============================================================== 2. HOT STONES
@reg
def hz_qa_hot_stones():
    cv = Canvas(4118)
    cv.fill(vgrad('#78b0dc', '#f2e2bc', 0.0, 0.46))
    n = noise(cv.rng, 4, 3)
    cv.over('#ffffff', np.clip((n - 0.55) * 2.5, 0, 1) * 0.45 * vmask(0.42, 0.05))
    # the far bank and the river
    trees = ells([(x, 0.45 - 0.03 * math.sin(x * 9), 0.065 + 0.02 * math.sin(x * 17), 0.055) for x in np.arange(-0.05, 1.1, 0.07)])
    cv.shape(trees * band(-1, 0.5), '#4e7e40', bevel=0.02, gloss=0.15, shadow=0, outline=0.3)
    cv.over('#e8e4c8', trees * band(-1, 0.5) * 0.25)
    rv = spoly([(-0.15, 0.49), (0.4, 0.5), (1.15, 0.49), (1.15, 0.62), (0.6, 0.6), (-0.15, 0.62)], 5)
    cv.over(vgrad('#6aa8a8', '#3a7a80', 0.49, 0.62), rv)
    gl = lines([((x, y), (x + 0.05 + 0.04 * ((k * 7) % 3), y)) for k, (x, y) in enumerate(zip(np.linspace(-0.05, 1.0, 14), 0.51 + 0.09 * ((np.arange(14) * 0.37) % 1.0)))], 0.004, soft=1.0)
    cv.add('#e8fff8', gl * rv * 0.6)
    reeds = [((x, 0.62), (x + 0.01 * math.sin(x * 40), 0.55 - 0.03 * ((x * 13) % 1.0))) for x in np.arange(-0.02, 1.05, 0.018)]
    cv.over('#4a7a3a', lines(reeds, 0.004) * 0.85)
    gm = spoly([(-0.15, 0.6), (0.3, 0.585), (0.7, 0.6), (1.15, 0.58), (1.15, 1.15), (-0.15, 1.15)], 5)
    cv.over(vgrad('#9a8a56', '#5a4a2c', 0.58, 1.0), gm)
    tufts = [((x, y), (x + 0.004, y - 0.012 - 0.015 * (y - 0.6))) for (x, y) in zip(cv.rng.random(70) * 1.1 - 0.05, 0.62 + cv.rng.random(70) * 0.36)]
    cv.over('#5a6a34', lines(tufts, 0.003) * 0.6)
    # the hearth with stones heating in it (bottom left), warm light
    hx_, hy_ = 0.14, 0.9
    cv.add('#ff9a40', rmask(hx_, hy_ - 0.1, 0.5) ** 2 * 0.4)
    st = [(hx_ + 0.1 * math.cos(a), hy_ + 0.026 * math.sin(a), 0.02, 0.014) for a in np.linspace(0, 2 * math.pi, 11, endpoint=False)]
    cv.shape(ells(st), '#6a5a50', bevel=0.008, gloss=0.2, shadow=0.25)
    K.flame(cv, hx_, hy_, 0.15, glow=True)
    hot = ells([(hx_ - 0.04, hy_ - 0.005, 0.02, 0.014), (hx_ + 0.035, hy_ - 0.002, 0.018, 0.013), (hx_ + 0.0, hy_ + 0.01, 0.02, 0.012)])
    cv.shape(hot, rgrad(hx_, hy_ - 0.01, 0.06, '#ffd060', '#c8301a'), bevel=0.006, gloss=0.5, shadow=0.1, outline=0.5, ow=0.004)
    cv.glow(hot, '#ff6020', 0.02, 0.7)
    # the tripod of poles and the sagging leather bag of water
    tx, ty = 0.52, 0.17
    pole = '#8a6a44'
    cv.shape(line([(0.56, 0.8), (tx - 0.01, ty - 0.05)], 0.014), darken(pole, 0.25), bevel=0.004, gloss=0.3, shadow=0.3, outline=0.5)
    ties = [(0.405, 0.492), (0.48, 0.472), (0.565, 0.472), (0.64, 0.492)]
    cv.shape(ell(0.522, 0.485, 0.112, 0.026), '#5a3a1e', bevel=0.004, gloss=0.2, shadow=0.2, outline=0.5)
    cv.over('#b8d6da', ell(0.522, 0.487, 0.1, 0.019))
    bub = Z()
    for (x, y, r_) in ((0.46, 0.486, 0.009), (0.5, 0.48, 0.011), (0.55, 0.484, 0.01), (0.59, 0.482, 0.008), (0.525, 0.474, 0.007), (0.44, 0.48, 0.006)):
        bub = union(bub, ring(x, y, r_, r_ * 0.6, 0.003))
    cv.over('#ffffff', bub * 0.9)
    front = [ties[0], (0.442, 0.51), ties[1], (0.522, 0.497), ties[2], (0.603, 0.51), ties[3]]
    lower = [(0.66, 0.55), (0.668, 0.64), (0.64, 0.72), (0.58, 0.765), (0.5, 0.774), (0.43, 0.752), (0.386, 0.69), (0.378, 0.6), (0.39, 0.53)]
    bagm = spoly(front + lower, 4)
    cv.shape(bagm, rgrad(0.48, 0.6, 0.25, '#cc9c6c', '#7a5030'), bevel=0.03, gloss=0.12, shadow=0.4)
    cv.mul(bagm * np.clip((noise(cv.rng, 30, 2) - 0.5) * 3, 0, 1), 0.18)
    cv.mul(bagm * lines([(ties[0], (0.42, 0.57)), (ties[1], (0.468, 0.56)), (ties[2], (0.578, 0.56)), (ties[3], (0.628, 0.57)), ((0.45, 0.7), (0.52, 0.725), (0.6, 0.705))], 0.004), 0.3)
    stitch = []
    for t in np.linspace(0.05, 0.95, 12):
        p0, p1, p2 = (0.405, 0.53), (0.4, 0.7), (0.5, 0.762)
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        stitch.append(((x - 0.006, y - 0.003), (x + 0.006, y + 0.003)))
    cv.mul(lines(stitch, 0.003) * bagm, 0.45)
    cv.shape(sline(front, 0.009), '#dcaa7a', bevel=0.003, gloss=0.3, shadow=0, outline=0.45, ow=0.003)
    cv.add('#ffffff', bagm * vmask(0.68, 0.77) * 0.1)
    cv.shape(union(drop_m(0.5, 0.8, 0.006, -90), drop_m(0.53, 0.835, 0.005, -90)), '#a8d0e0', bevel=0.003, gloss=0.8, shadow=0.1, outline=0.4, ow=0.003)
    cv.shape(lines([((tx, ty + 0.02), p) for p in ties], 0.005), '#5a3a20', bevel=0.002, gloss=0.2, shadow=0.2, outline=0.45, ow=0.003)
    cv.shape(ells([(x, y, 0.007, 0.006) for (x, y) in ties]), '#4a2e18', bevel=0.002, gloss=0.3, shadow=0, outline=0.45, ow=0.003)
    jumps = union(*[drop_m(x, y, 0.005, a) for (x, y, a) in ((0.47, 0.47, 100), (0.56, 0.465, 80), (0.6, 0.48, 60), (0.44, 0.475, 120), (0.52, 0.455, 90))])
    cv.shape(jumps, '#d8f0f8', bevel=0.002, gloss=0.8, shadow=0, outline=0.35, ow=0.003)
    cv.shape(lines([((0.32, 0.9), (tx + 0.035, ty - 0.05)), ((0.73, 0.9), (tx - 0.035, ty - 0.05))], 0.016), pole, bevel=0.005, gloss=0.3, shadow=0.35, outline=0.5)
    cv.shape(ellp(tx, ty, 0.022, 0.016), '#4a3018', bevel=0.004, gloss=0.3, shadow=0.15, outline=0.5)
    # the pile of cracked stones beside the bag
    stones = [(0.46, 0.905, 0.026, 0.018), (0.51, 0.91, 0.022, 0.016), (0.56, 0.9, 0.026, 0.019), (0.485, 0.885, 0.02, 0.015), (0.535, 0.882, 0.021, 0.015), (0.6, 0.915, 0.018, 0.013)]
    sm_ = ells(stones)
    cv.shape(sm_, '#8a8682', bevel=0.008, gloss=0.3, shadow=0.35, outline=0.55, ow=0.004)
    cv.over('#2a2420', lines([((x - rx * 0.6, y - ry * 0.3), (x - rx * 0.1, y + ry * 0.2), (x + rx * 0.2, y - ry * 0.4), (x + rx * 0.6, y + ry * 0.3)) for (x, y, rx, ry) in stones], 0.003) * sm_)
    # the steam pouring off the boiling bag
    es = []
    for k in range(20):
        t = k / 19.0
        x = 0.53 + 0.1 * t + 0.035 * math.sin(t * 7.0)
        y = 0.46 - t * 0.42
        r_ = 0.035 + 0.075 * t
        es.append((x + (cv.rng.random() - 0.5) * 0.04, y, r_, r_ * 0.8))
    es += [(0.44, 0.465, 0.035, 0.025), (0.6, 0.462, 0.04, 0.028)]
    sm = ells(es, soft=2.0)
    cv.over('#f4f6f8', blur(sm, 0.012) * 0.82)
    cv.add('#ffffff', blur(sm, 0.004) * vmask(0.0, 0.5) * 0.15)
    # the cook dropping a red-hot stone in with two forked sticks
    csk = '#c48a60'
    cb = body(cv, (0.24, 0.358), (0.24, 0.58), 0.62, d=1, arms=([(0.29, 0.44), (0.335, 0.425)], [(0.3, 0.475), (0.345, 0.47)]),
              legs=([(0.25, 0.71), (0.27, 0.84)], [(0.23, 0.71), (0.21, 0.84)]), cloth='#a8784a', skin=csk, sleeve=0.4,
              robe=[(0.19, 0.55), (0.29, 0.55), (0.31, 0.75), (0.17, 0.75)], head=(0.245, 0.29), shoe='#6a4426')
    cv.over('#7a5432', cb['mask'] * band(0.735, 0.75) * 0.9)
    rim(cv, cb['mask'], '#ffb060', -0.6, 1, 0.5, 0.007)
    hd(cv, 0.247, 0.29, 0.062, csk, d=1, expr='grin', hair='long', hairc='#24160c', hat='headband', hatc='#c84a2a', look=(1, 0.5), lit=('#ffb060', 0, 1, 0.3))
    sx_, sy_ = 0.47, 0.452
    sticks = union(sline([(0.325, 0.42), (0.4, 0.432), (0.452, 0.44)], 0.008), line([(0.452, 0.44), (0.472, 0.43)], 0.005), line([(0.452, 0.44), (0.47, 0.437)], 0.005),
                   sline([(0.335, 0.47), (0.41, 0.468), (0.452, 0.465)], 0.008), line([(0.452, 0.465), (0.474, 0.474)], 0.005), line([(0.452, 0.465), (0.472, 0.467)], 0.005))
    cv.glow(ell(sx_, sy_, 0.022, 0.018), '#ff6a20', 0.04, 1.0)
    cv.shape(ell(sx_, sy_, 0.022, 0.018), rgrad(sx_ - 0.006, sy_ - 0.006, 0.03, '#fff0a0', '#d83814'), bevel=0.008, gloss=0.6, shadow=0.15, outline=0.55, ow=0.004)
    cv.shape(sticks, '#7a5a36', bevel=0.003, gloss=0.3, shadow=0.2, outline=0.5, ow=0.004)
    cv.shape(union(ell(0.325, 0.422, 0.014), ell(0.335, 0.47, 0.014)), csk, bevel=0.005, gloss=0.25, shadow=0.1, outline=0.5, ow=0.004)
    motion(cv, [[(sx_ - 0.012, sy_ - 0.03), (sx_ - 0.016, sy_ - 0.05)], [(sx_ + 0.004, sy_ - 0.032), (sx_ + 0.006, sy_ - 0.055)], [(sx_ + 0.02, sy_ - 0.026), (sx_ + 0.028, sy_ - 0.045)]], '#fff0d0', 0.004, 0.8)
    # the children crowding round in amazement
    for (x, b_, s_, c, skc, ex, A) in ((0.69, 0.83, 0.36, '#c86a3a', '#d09a70', 'awe', ([(0.72, 0.62), (0.695, 0.575)], [(0.66, 0.62), (0.678, 0.578)])),
                                        (0.785, 0.82, 0.32, '#5a8a4a', '#b8805a', 'surprise', ([(0.825, 0.585), (0.835, 0.52)], [(0.755, 0.585), (0.75, 0.52)]))):
        kb = body(cv, (x, b_ - s_ * 0.78), (x, b_ - s_ * 0.42), s_, d=-1, arms=A, legs=([(x + 0.01, b_ - s_ * 0.2), (x + 0.015, b_)], [(x - 0.01, b_ - s_ * 0.2), (x - 0.015, b_)]),
                  cloth=c, skin=skc, sleeve=0.4, robe=[(x - 0.05, b_ - s_ * 0.48), (x + 0.05, b_ - s_ * 0.48), (x + 0.06, b_ - s_ * 0.22), (x - 0.06, b_ - s_ * 0.22)],
                  head=(x, b_ - s_ * 0.93), shoe='#5a3a20')
        hd(cv, x - 0.004, b_ - s_ * 0.93, s_ * 0.118, skc, d=-1, expr=ex, hair='short', hairc='#2a1a0e', look=(1, -0.2), blush=0.25)
    # the grandmother, happily chewing a piece of soft meat
    gsk = '#c89a76'
    gb, gh = sitting(cv, 0.88, 0.985, 0.5, -1, '#7a5a6a', gsk, arms=([(0.9, 0.86), (0.84, 0.88)], [(0.8, 0.82), (0.832, 0.748)]),
                     expr='bliss', hair='bun', hairc='#dcd8d0', blush=0.35)
    bone = union(line([(0.785, 0.785), (0.81, 0.752)], 0.008), ell(0.783, 0.79, 0.008), ell(0.776, 0.784, 0.007))
    cv.shape(bone, '#efe6d0', bevel=0.003, gloss=0.4, shadow=0.2, outline=0.55, ow=0.003)
    meat = spoly([(0.795, 0.738), (0.825, 0.712), (0.852, 0.722), (0.85, 0.755), (0.815, 0.768)], 4)
    cv.shape(meat, '#a8684a', bevel=0.008, gloss=0.35, shadow=0.25, outline=0.55, ow=0.004)
    cv.over('#d8a888', meat * vmask(0.73, 0.71) * 0.8)
    cv.shape(ell(0.83, 0.755, 0.016), gsk, bevel=0.005, gloss=0.25, shadow=0.1, outline=0.5, ow=0.004)
    cv.shape(ell(0.86, 0.712, 0.013, 0.011), gsk, bevel=0.004, gloss=0.25, shadow=0, outline=0.4, ow=0.003)
    motion(cv, [arcpts(0.875, 0.72, 0.02, 0.016, -30, 40, 5), arcpts(0.875, 0.72, 0.03, 0.024, -25, 35, 5)], '#ffffff', 0.0035, 0.8)
    steam(cv, 0.815, 0.71, 0.07, n=2, w=0.006, a=0.5, spread=0.014)
    return fin(cv)


# ============================================================== 4. COCOON IN THE CUP
def leaf_pts(x, y, L, ang, w=0.3):
    """Pointed oval leaf from its stem end (x, y), length L, pointing ang degrees clockwise from +x."""
    return tfm([(0, 0), (0.3, -w), (0.7, -w * 0.8), (1.0, 0.0), (0.7, w * 0.8), (0.3, w)], x, y, L, ang)


def worm(cv, pts, r, col='#f4f0e2', headc='#c8b49a'):
    """Fat segmented silkworm along a short curve; the head is at the last point."""
    pp = cr(pts, 5)
    n = len(pp)
    es = []
    for i, (x, y) in enumerate(pp[::2]):
        t = i / max(1.0, (n // 2))
        rr = r * (0.55 + 0.45 * math.sin(math.pi * min(1.0, 0.15 + t)))
        es.append((x, y, rr, rr))
    m = ells(es)
    cv.shape(m, col, bevel=r * 0.6, gloss=0.4, shadow=0.3, outline=0.5, ow=0.004)
    seg = Z()
    for (x, y, rr, _) in es[1:-1]:
        seg = union(seg, ring(x, y, rr * 0.95, rr * 0.95, 0.0025))
    cv.mul(seg * m, 0.12)
    hx, hy = pp[-1]
    cv.shape(ell(hx, hy, r * 0.62), headc, bevel=r * 0.3, gloss=0.4, shadow=0, outline=0.5, ow=0.004)
    cv.over(INK, ell(hx, hy - r * 0.2, r * 0.14))
    return m


@reg
def hz_qa_cocoon_in_the_cup():
    cv = Canvas(4104)
    cv.fill(vgrad('#1e3a26', '#4a7444', 0.0, 0.62))
    n = noise(cv.rng, 6, 3)
    cv.add('#c8e890', np.clip((n - 0.55) * 3, 0, 1) * 0.22 * vmask(0.75, 0.15))
    for (x, w, c) in ((0.04, 0.03, '#2a2e24'), (0.26, 0.022, '#323a2a'), (0.58, 0.026, '#2e3428'), (0.68, 0.018, '#38442e')):
        cv.shape(rect(x - w, -0.05, x + w, 0.64), hgrad(lighten(c, 0.18), darken(c, 0.25), x - w, x + w), bevel=0.008, gloss=0.1, shadow=0.2, outline=0.3)
    gm = spoly([(-0.15, 0.64), (0.3, 0.61), (0.7, 0.63), (1.15, 0.6), (1.15, 1.15), (-0.15, 1.15)], 5)
    cv.over(vgrad('#7aaa52', '#3a682e', 0.6, 1.0), gm)
    dap = noise(cv.rng, 9, 2)
    cv.add('#f0ffb0', gm * np.clip((dap - 0.58) * 4, 0, 1) * 0.25)
    blades = []
    for _ in range(110):
        x, y = cv.rng.random() * 1.1 - 0.05, 0.64 + cv.rng.random() * 0.36
        h_ = 0.01 + 0.02 * (y - 0.6)
        blades.append(((x, y), (x + (cv.rng.random() - 0.5) * 0.012, y - h_)))
    cv.over('#2e5a24', lines(blades, 0.003) * 0.55)
    cv.add('#f8ffd0', blur(poly([(0.02, -0.05), (0.16, -0.05), (0.62, 1.05), (0.42, 1.05)]), 0.03) * 0.12)
    # the big mulberry trunk (right)
    trunk = spoly([(0.77, -0.08), (0.88, -0.08), (0.87, 0.5), (0.89, 0.74), (0.97, 0.82), (0.73, 0.82), (0.79, 0.74), (0.79, 0.5)], 5)
    cv.shape(trunk, hgrad('#6a5a48', '#2e261e', 0.76, 0.9), bevel=0.03, gloss=0.15, shadow=0.4)
    cv.mul(trunk * lines([((0.8, 0.05), (0.81, 0.3)), ((0.84, 0.2), (0.85, 0.45)), ((0.82, 0.55), (0.83, 0.7))], 0.004), 0.35)
    # canopy and the branch with fat silkworms munching
    can = ells([(x, y, r_, r_ * 0.8) for (x, y, r_) in ((0.1, 0.0, 0.16), (0.32, -0.02, 0.14), (0.55, 0.0, 0.15), (0.78, -0.02, 0.17), (0.98, 0.02, 0.14))])
    cv.shape(can, '#24502a', bevel=0.04, gloss=0.15, shadow=0.35, outline=0.3)
    cv.shape(union(sline([(-0.04, 0.05), (0.2, 0.115), (0.45, 0.15), (0.72, 0.09)], 0.02), sline([(0.3, 0.14), (0.38, 0.215)], 0.009)),
             '#4a3a28', bevel=0.005, gloss=0.2, shadow=0.35, outline=0.5)
    lv = []
    for (x, y, a, L) in ((0.03, 0.075, 100, 0.1), (0.1, 0.1, 40, 0.11), (0.16, 0.11, 128, 0.12), (0.24, 0.125, 72, 0.11), (0.31, 0.14, 105, 0.13),
                         (0.38, 0.215, 80, 0.1), (0.42, 0.148, 135, 0.11), (0.5, 0.145, 50, 0.12), (0.57, 0.13, 112, 0.125), (0.64, 0.112, 70, 0.1),
                         (0.7, 0.095, 125, 0.09)):
        lv.append(leaf_pts(x, y, L, a, 0.46))
    leaves = polys(lv)
    bites = ells([(0.312, 0.248, 0.017, 0.017), (0.566, 0.232, 0.017, 0.017)])
    leaves = sub(leaves, bites)
    cv.shape(leaves, '#5aa040', bevel=0.012, gloss=0.35, shadow=0.35, outline=0.5, ow=0.005)
    cv.over('#86c860', leaves * np.clip((noise(cv.rng, 25, 2) - 0.5) * 3, 0, 1) * 0.35)
    cv.mul(leaves * lines([(p[0], p[3]) for p in lv], 0.003), 0.25)
    worm(cv, [(0.268, 0.185), (0.283, 0.212), (0.3, 0.236)], 0.015)
    worm(cv, [(0.525, 0.165), (0.54, 0.192), (0.555, 0.22)], 0.016)
    worm(cv, [(0.112, 0.128), (0.132, 0.143), (0.152, 0.158)], 0.012)
    # the maid, open-mouthed (left)
    msk = '#f0c8a2'
    mb = body(cv, (0.135, 0.52), (0.135, 0.7), 0.5, d=1, arms=([(0.1, 0.61), (0.15, 0.585)], [(0.18, 0.625), (0.165, 0.58)]),
              cloth='#7ab4a4', skin=msk, sleeve=0.8, robe=[(0.08, 0.66), (0.19, 0.66), (0.22, 0.9), (0.05, 0.9)], head=(0.14, 0.46))
    hd(cv, 0.142, 0.458, 0.05, msk, d=1, expr='surprise', hair='bun', hairc='#1a1214', look=(1, -0.4), blush=0.3)
    # the lady on her stool
    sk = '#f2cca6'
    rc = '#d4566a'
    cv.shape(rect(0.26, 0.855, 0.4, 0.88), '#6a4026', bevel=0.005, gloss=0.3, shadow=0.35)
    cv.shape(rects([(0.27, 0.88, 0.285, 0.935), (0.375, 0.88, 0.39, 0.935)]), '#5a3420', bevel=0.003, shadow=0.25)
    lb = body(cv, (0.35, 0.6), (0.345, 0.81), 0.6, d=1, arms=([(0.33, 0.715), (0.43, 0.75)], [(0.45, 0.52), (0.505, 0.405)]),
              cloth=rc, skin=sk, sleeve=0.75, aw=0.085, head=(0.36, 0.525),
              robe=[(0.29, 0.76), (0.41, 0.76), (0.5, 0.79), (0.535, 0.945), (0.41, 0.95), (0.385, 0.875), (0.285, 0.865)])
    cv.over('#f2e4c8', poly([(0.325, 0.6), (0.375, 0.6), (0.35, 0.655)]))
    cv.shape(band(0.75, 0.772) * lb['mask'] * hmask(0.27, 0.28) * hmask(0.44, 0.43), '#e8c060', bevel=0.004, gloss=0.4, shadow=0, outline=0.3)
    cv.mul(lb['mask'] * lines([((0.44, 0.8), (0.47, 0.93)), ((0.4, 0.8), (0.43, 0.94))], 0.004), 0.2)
    drape = spoly([(0.43, 0.49), (0.47, 0.52), (0.47, 0.62), (0.44, 0.65), (0.42, 0.58)], 4)
    cv.shape(drape, rc, bevel=0.01, gloss=0.25, shadow=0.25, outline=0.5)
    hd(cv, 0.362, 0.52, 0.054, sk, d=1, expr='awe', hair='bun', hairc='#120c10', look=(0.7, -1))
    cv.shape(line([(0.31, 0.445), (0.36, 0.46)], 0.005), '#e8c040', bevel=0.002, gloss=0.6, shadow=0, outline=0.4, ow=0.003)
    cv.shape(ell(0.305, 0.443, 0.008), '#e85a8a', bevel=0.003, gloss=0.5, shadow=0, outline=0.4, ow=0.003)
    # the cup with the floating cocoon
    cx_, cy_ = 0.455, 0.74
    cup = union(ell(cx_, cy_, 0.042, 0.032) * band(cy_, 2), ell(cx_, cy_, 0.042, 0.012), rect(cx_ - 0.015, cy_ + 0.025, cx_ + 0.015, cy_ + 0.04))
    cv.shape(cup, '#a8d0bc', bevel=0.01, gloss=0.6, shadow=0.3, outline=0.5, ow=0.005)
    cv.over('#c09848', ell(cx_, cy_, 0.035, 0.009))
    cv.shape(ellp(cx_ + 0.004, cy_ - 0.003, 0.014, 0.008, -10), '#fbf8ee', bevel=0.004, gloss=0.6, shadow=0.1, outline=0.4, ow=0.003)
    steam(cv, cx_ - 0.015, cy_ - 0.01, 0.12, n=2, w=0.008, a=0.45, spread=0.03)
    # the endless thread: cup -> her raised fingers -> loops over the grass -> round the trunk
    th1 = [(cx_ + 0.004, cy_ - 0.005), (0.47, 0.61), (0.49, 0.48), (0.505, 0.405)]
    th2 = [(0.505, 0.405), (0.58, 0.41), (0.64, 0.5), (0.6, 0.66), (0.55, 0.8), (0.6, 0.9), (0.7, 0.9), (0.73, 0.8), (0.67, 0.75), (0.7, 0.68), (0.79, 0.66)]
    wraps = [arcpts(0.83, y, 0.05, 0.014, 180, 0, 10) for y in (0.66, 0.6, 0.54)]
    tm = union(sline(th1, 0.0045), sline(th2, 0.0045), *[line(w_, 0.0045) for w_ in wraps], sline([(0.88, 0.54), (0.95, 0.5), (1.05, 0.52)], 0.0045))
    cv.glow(tm, '#e8f4ff', 0.012, 0.8)
    cv.add('#ffffff', tm)
    sparkles(cv, 12, 0.48, 0.38, 0.9, 0.9, '#ffffff', 0.002, 0.005, a=0.8, glow=0.4)
    cv.shape(ell(0.505, 0.405, 0.016), sk, bevel=0.005, gloss=0.25, shadow=0.1, outline=0.5, ow=0.004)
    return fin(cv)


# ============================================================== 5. LEAVES IN THE POT
def mushroom(cv, x, base, s, cap='#d8382a', dots=True, ang=0.0):
    st = poly(tfm([(-0.12, 0), (0.12, 0), (0.09, -0.5), (-0.09, -0.5)], x, base, s, ang))
    cp = poly(cr(tfm([(-0.42, -0.42), (-0.3, -0.72), (0.0, -0.84), (0.3, -0.72), (0.42, -0.42), (0.0, -0.48)], x, base, s, ang), 4, True))
    cv.shape(st, '#f2ead8', bevel=s * 0.06, gloss=0.3, shadow=0.25, outline=0.5, ow=0.004)
    cv.shape(cp, cap, bevel=s * 0.12, gloss=0.5, shadow=0.2, outline=0.5, ow=0.004)
    if dots:
        cv.over('#ffffff', ells([(px, py, s * 0.06, s * 0.05) for (px, py) in tfm([(-0.2, -0.62), (0.08, -0.72), (0.24, -0.56), (-0.02, -0.56)], x, base, s, ang)]) * cp)


@reg
def hz_qa_leaves_in_the_pot():
    cv = Canvas(4105)
    cv.fill(vgrad('#dfe9de', '#f4f2e2', 0.0, 0.5))
    cv.add('#fff4d0', rmask(0.72, 0.12, 0.5) ** 2 * 0.45)
    for (y, c) in ((0.34, '#b8d0b6'), (0.43, '#98bc92'), (0.52, '#78a872')):
        K.hills(cv, y, c, 0.05, seed_scale=3, soft=1.5)
        cv.over('#f2f4ea', band(y - 0.02, y + 0.1) * np.clip(1 - np.abs(YN - (y + 0.05)) / 0.05, 0, 1) * 0.55)
    cv.mul(lines([((XMIN, y + 0.012 * math.sin(y * 50)), (XMAX, y)) for y in (0.47, 0.49, 0.51)], 0.003) * band(0.45, 0.53), 0.12)
    slope = spoly([(-0.15, 0.62), (0.3, 0.6), (0.7, 0.62), (1.15, 0.58), (1.15, 1.15), (-0.15, 1.15)], 5)
    cv.over(vgrad('#76a862', '#46783a', 0.58, 1.0), slope)
    cv.over('#f2f4ea', band(0.56, 0.66) * np.clip(1 - np.abs(YN - 0.61) / 0.04, 0, 1) * 0.4)
    blades = [((x, y), (x + 0.004, y - 0.012 - 0.015 * (y - 0.6))) for (x, y) in zip(cv.rng.random(90) * 1.1 - 0.05, 0.64 + cv.rng.random(90) * 0.36)]
    cv.over('#3a6a30', lines(blades, 0.003) * 0.5)
    # the wild tea bush (upper left), leaves torn off by the gust
    cv.shape(union(sline([(0.02, 0.62), (0.06, 0.4), (0.14, 0.24)], 0.024), sline([(0.06, 0.44), (0.24, 0.3), (0.34, 0.26)], 0.014),
                   sline([(0.1, 0.32), (0.04, 0.16)], 0.012)), '#5a4630', bevel=0.006, gloss=0.2, shadow=0.3)
    lv = []
    rng = cv.rng
    for _ in range(46):
        a_ = rng.random() * 2 * math.pi
        rr = rng.random() ** 0.6
        x, y = 0.15 + math.cos(a_) * rr * 0.2, 0.28 + math.sin(a_) * rr * 0.15
        lv.append(leaf_pts(x, y, 0.045 + 0.02 * rng.random(), rng.random() * 360, 0.32))
    bush = polys(lv)
    cv.shape(bush, '#2e6a36', bevel=0.008, gloss=0.5, shadow=0.3, outline=0.45, ow=0.004)
    cv.add('#b8f0a0', bush * np.clip((noise(rng, 30, 1) - 0.55) * 3, 0, 1) * 0.25)
    cv.shape(ells([(x, y, 0.009, 0.009) for (x, y) in ((0.08, 0.2), (0.22, 0.24), (0.3, 0.33), (0.12, 0.36), (0.19, 0.16))]), '#fbf8ee', bevel=0.003, gloss=0.4, shadow=0.1, outline=0.4, ow=0.003)
    cv.over('#f0c030', ells([(x, y, 0.003, 0.003) for (x, y) in ((0.08, 0.2), (0.22, 0.24), (0.3, 0.33), (0.12, 0.36), (0.19, 0.16))]))
    # the gust carrying leaves into the pot
    gust = [bez((0.28, 0.2), (0.52, 0.22), (0.46, 0.46), 16), bez((0.32, 0.3), (0.5, 0.36), (0.47, 0.6), 16), arcpts(0.42, 0.22, 0.05, 0.035, 120, 400, 16)]
    motion(cv, gust, '#ffffff', 0.006, 0.65)
    fl = [leaf_pts(x, y, 0.04, a, 0.34) for (x, y, a) in ((0.36, 0.27, 20), (0.43, 0.34, 70), (0.49, 0.43, 150), (0.45, 0.52, 100), (0.5, 0.6, 210))]
    fm = polys(fl)
    cv.shape(fm, '#3e8a3a', bevel=0.006, gloss=0.5, shadow=0.3, outline=0.5, ow=0.004)
    cv.mul(fm * lines([(p[0], p[3]) for p in fl], 0.0025), 0.3)
    # bronze tripod pot over a little fire
    px, py = 0.47, 0.76
    cv.shape(lines([((px - 0.05, py + 0.04), (px - 0.07, py + 0.12)), ((px + 0.05, py + 0.04), (px + 0.07, py + 0.12)), ((px, py + 0.05), (px, py + 0.13))], 0.012),
             '#7a5a2a', bevel=0.003, gloss=0.4, shadow=0.3, outline=0.5)
    cv.shape(lines([((px - 0.06, py + 0.13), (px + 0.05, py + 0.105)), ((px + 0.06, py + 0.13), (px - 0.05, py + 0.105))], 0.012), '#4a3420', bevel=0.004, shadow=0.2, outline=0.45)
    K.flame(cv, px, py + 0.125, 0.07, glow=True)
    bowl = union(ell(px, py, 0.09, 0.065) * band(py - 0.004, 2), ell(px, py, 0.09, 0.024))
    cv.shape(bowl, hgrad('#c89a52', '#6a4a22', px - 0.09, px + 0.09), bevel=0.02, gloss=0.55, shadow=0.35)
    cv.over('#4a8a6a', bowl * np.clip((noise(rng, 40, 2) - 0.58) * 3, 0, 1) * 0.5)
    cv.shape(ring(px, py, 0.088, 0.024, 0.012), '#d8aa5a', bevel=0.004, gloss=0.6, shadow=0, outline=0.5, ow=0.004)
    cv.shape(union(ring(px - 0.06, py - 0.04, 0.014, 0.022, 0.008), ring(px + 0.06, py - 0.04, 0.014, 0.022, 0.008)) * band(-1, py - 0.012),
             '#b88a44', bevel=0.003, gloss=0.5, shadow=0.2, outline=0.5, ow=0.004)
    liq = ell(px, py, 0.077, 0.017)
    cv.over(rgrad(px - 0.02, py - 0.005, 0.08, '#ffcc60', '#b86a18'), liq)
    cv.glow(liq, '#ffb040', 0.03, 0.5)
    cv.shape(polys([leaf_pts(px - 0.03, py - 0.002, 0.035, 10, 0.3), leaf_pts(px + 0.035, py + 0.004, 0.03, 160, 0.3)]) * liq, '#4a9a3a', bevel=0.003, gloss=0.5, shadow=0, outline=0.4, ow=0.003)
    steam(cv, px + 0.03, py - 0.01, 0.2, n=3, w=0.012, a=0.55, spread=0.025, phase=1.0)
    # the basket overflowing with herbs, roots and mushrooms
    bx, bb = 0.2, 0.955
    cv.shape(sline([(0.05, 0.84), (0.0, 0.78), (0.08, 0.72)], 0.012), '#5a3a20', bevel=0.004, shadow=0.2, outline=0.45)
    cv.shape(ell(bx, 0.822, 0.16, 0.022), '#6a4a24', bevel=0.004, shadow=0, outline=0.5)
    heap = spoly([(0.05, 0.825), (0.06, 0.77), (0.12, 0.73), (0.2, 0.715), (0.28, 0.73), (0.34, 0.77), (0.35, 0.825)], 5)
    cv.shape(heap, '#4a8a3a', bevel=0.02, gloss=0.3, shadow=0.3, outline=0.5)
    hl = [leaf_pts(x, y, 0.045, a, 0.4) for (x, y, a) in ((0.07, 0.78, 210), (0.1, 0.75, -120), (0.15, 0.73, -80), (0.22, 0.725, -50), (0.27, 0.74, -30),
                                                           (0.31, 0.77, 10), (0.18, 0.77, -100), (0.25, 0.78, -20), (0.12, 0.8, 180))]
    cv.shape(polys(hl), '#6ab84e', bevel=0.005, gloss=0.4, shadow=0.2, outline=0.45, ow=0.003)
    sprigs = [sline([(x, 0.76), (x + dx * 0.5, 0.71), (x + dx, 0.66)], 0.006) for (x, dx) in ((0.12, -0.03), (0.2, 0.0), (0.27, 0.03))]
    cv.shape(union(*sprigs), '#3a7a2e', bevel=0.002, gloss=0.3, shadow=0.2, outline=0.45, ow=0.003)
    cv.shape(ells([(0.09 + 0.004 * k, 0.665 + 0.012 * k, 0.008, 0.006) for k in range(3)] + [(0.27 + 0.004 * k, 0.665 + 0.012 * k, 0.008, 0.006) for k in range(3)]),
             '#9a5ac8', bevel=0.003, gloss=0.4, shadow=0.1, outline=0.45, ow=0.003)
    mushroom(cv, 0.13, 0.79, 0.08)
    mushroom(cv, 0.29, 0.79, 0.07, cap='#a8743a', dots=False, ang=15)
    bk = spoly([(0.04, 0.82), (0.36, 0.82), (0.33, 0.96), (0.07, 0.965)], 3) * band(0.822, 2)
    cv.shape(bk, '#c49a58', bevel=0.02, gloss=0.25, shadow=0.4)
    weave = lines([((x, 0.82), (x + 0.05, 0.97)) for x in np.arange(0.0, 0.4, 0.025)] + [((x + 0.05, 0.82), (x, 0.97)) for x in np.arange(0.0, 0.4, 0.025)], 0.003)
    cv.mul(weave * bk, 0.25)
    cv.shape(ring(bx, 0.822, 0.16, 0.022, 0.014) * band(0.82, 2), '#a87a40', bevel=0.005, gloss=0.3, shadow=0.15, outline=0.5)
    roots = union(sline([(0.24, 0.83), (0.26, 0.87), (0.24, 0.91), (0.27, 0.95)], 0.009), sline([(0.25, 0.86), (0.29, 0.89)], 0.005),
                  sline([(0.33, 0.83), (0.37, 0.88), (0.42, 0.9), (0.46, 0.95)], 0.012), sline([(0.39, 0.89), (0.4, 0.94)], 0.006))
    cv.shape(roots, '#c89a62', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.5, ow=0.004)
    mushroom(cv, 0.42, 0.975, 0.06, ang=-25)
    # the old healer, sniffing with enormous interest
    sk = '#d8a47a'
    robe_c = '#a8844e'
    hb = body(cv, (0.665, 0.62), (0.75, 0.8), 0.64, d=-1, arms=([(0.72, 0.72), (0.66, 0.83)], [(0.6, 0.69), (0.545, 0.635)]),
              legs=([(0.63, 0.9), (0.9, 0.935)], [(0.61, 0.91), (0.89, 0.948)]), cloth=robe_c, skin=sk, sleeve=0.6,
              robe=[(0.7, 0.75), (0.61, 0.85), (0.59, 0.94), (0.87, 0.948), (0.86, 0.86), (0.8, 0.77)], head=(0.625, 0.565))
    cv.mul(hb['mask'] * lines([((0.66, 0.84), (0.63, 0.93)), ((0.75, 0.85), (0.76, 0.94))], 0.004), 0.25)
    cv.shape(sline([(0.7, 0.755), (0.76, 0.765), (0.8, 0.775)], 0.008), '#6a4a24', bevel=0.002, gloss=0.3, shadow=0, outline=0.45, ow=0.003)
    cape = polys([leaf_pts(x, y, 0.06, a, 0.3) for (x, y, a) in ((0.66, 0.62, 120), (0.69, 0.62, 80), (0.72, 0.64, 60), (0.64, 0.64, 150), (0.7, 0.66, 100))])
    cv.shape(cape, '#5a9a44', bevel=0.006, gloss=0.4, shadow=0.25, outline=0.5, ow=0.004)
    hd(cv, 0.622, 0.562, 0.064, sk, d=-1, expr='sniff', hair='bald', hairc='#f2f0ea', beard='long', beardc='#f4f2ec', nose=1.0, tilt=-8, blush=0.2)
    cv.shape(ell(0.648, 0.49, 0.022, 0.017), '#f2f0ea', bevel=0.006, gloss=0.3, shadow=0, outline=0.5, ow=0.004)
    motion(cv, [arcpts(0.565, 0.6, 0.02, 0.02, 120, 240, 6), arcpts(0.555, 0.6, 0.035, 0.035, 130, 230, 6)], '#ffffff', 0.004, 0.6)
    return fin(cv)


# ============================================================== 6. NATRON BEACH
def merchant_ship(cv, cx, base, s, tilt=0.0, hull='#6a4228', sail='#f2e8d4', stripe='#b83a2a', lit=None):
    T = lambda pts: tfm(pts, cx, base, s, tilt)
    rig = lines([T([(0.0, -1.0), (-0.46, -0.3)]), T([(0.0, -1.0), (0.5, -0.24)])], 0.003)
    cv.over('#3a2a20', rig * 0.8)
    cv.shape(line(T([(0.0, -0.2), (0.0, -1.02)]), s * 0.022), '#5a3a22', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.5)
    cv.shape(line(T([(-0.36, -0.95), (0.36, -0.95)]), s * 0.018), '#5a3a22', bevel=0.003, gloss=0.3, shadow=0.2, outline=0.5)
    sm = poly(cr(T([(-0.34, -0.94), (0.34, -0.94), (0.33, -0.7), (0.3, -0.48), (0.0, -0.44), (-0.3, -0.48), (-0.33, -0.7)]), 4, True))
    cv.shape(sm, sail, bevel=s * 0.05, gloss=0.15, shadow=0.3, outline=0.5)
    st = polys([T([(u0, -0.95), (u0 + 0.09, -0.95), (u0 + 0.09, -0.42), (u0, -0.42)]) for u0 in (-0.3, -0.12, 0.06, 0.24)])
    cv.over(stripe, st * sm * 0.9)
    cv.mul(sm * hmask(cx - s * 0.3, cx + s * 0.35), 0.15)
    hm = poly(T([(-0.46, -0.24), (-0.4, -0.12), (-0.24, -0.02), (0.1, 0.0), (0.34, -0.05), (0.48, -0.16), (0.52, -0.24), (0.3, -0.21), (-0.3, -0.21)]))
    posts = union(sline(T([(-0.44, -0.22), (-0.52, -0.38), (-0.5, -0.5), (-0.42, -0.5)]), s * 0.05), sline(T([(0.49, -0.2), (0.57, -0.33), (0.63, -0.35)]), s * 0.05))
    cv.shape(union(hm, posts), hull, bevel=0.012, gloss=0.3, shadow=0.35)
    cv.over(lighten(hull, 0.3), poly(T([(-0.42, -0.2), (0.48, -0.2), (0.47, -0.16), (-0.4, -0.16)])) * 0.8)
    ex, ey = T([(0.4, -0.13)])[0]
    cv.over('#f2ecdc', ell(ex, ey, s * 0.03, s * 0.02))
    cv.over(INK, ell(ex + s * 0.005, ey, s * 0.013))
    if lit:
        rim(cv, union(hm, posts, sm), lit[0], lit[1], lit[2], lit[3], 0.006)


@reg
def hz_qa_natron_beach():
    cv = Canvas(4106)
    cv.fill(vgrad('#3c3c84', '#f0a2a2', 0.0, 0.42))
    cv.over(vgrad('#f0a2a2', '#ffd88e', 0.36, 0.53), band(0.36, 0.6) * vmask(0.36, 0.43))
    sunx, suny, sunr = 0.63, 0.395, 0.048
    cv.add('#ffd890', rmask(sunx, suny, 0.7) ** 2 * 0.6)
    n = noise(cv.rng, 5, 3)
    cv.over('#ffc8b0', np.clip((n - 0.55) * 3, 0, 1) * 0.5 * vmask(0.4, 0.05) * band(0.0, 0.4))
    # far headland (right) with the sun just above it
    cv.glow(ell(sunx, suny, sunr), '#fff0b0', 0.08, 0.9)
    cv.over('#fffbe8', ell(sunx, suny, sunr, soft=1.5))
    head_ = spoly([(0.7, 0.53), (0.78, 0.47), (0.9, 0.45), (1.15, 0.46), (1.15, 0.6), (0.7, 0.6)], 5)
    cv.over('#7a5a8a', head_)
    sea = band(0.52, 1.1)
    cv.over(vgrad('#d89aa8', '#6a6aa4', 0.52, 0.66), sea)
    yy = np.clip((YN - 0.52) / 0.14, 0, 1)
    path = np.clip(1 - np.abs(XN - sunx) / (0.03 + yy * 0.1), 0, 1) * (np.sin(YN * 260 + noise(cv.rng, 20, 1) * 8) > 0.2)
    cv.add('#ffe8b0', blur(path.astype(np.float32), 0.0015) * sea * 0.8)
    beach = spoly([(-0.15, 0.63), (0.3, 0.6), (0.6, 0.635), (1.15, 0.61), (1.15, 1.15), (-0.15, 1.15)], 5)
    cv.over(vgrad('#eac4a4', '#c4906c', 0.6, 1.0), beach)
    cv.over('#a87c70', beach * np.clip(1 - np.abs(YN - 0.64) / 0.02, 0, 1) * 0.5)
    cv.add('#ffffff', line([(-0.1, 0.618), (0.3, 0.598), (0.6, 0.632), (1.1, 0.607)], 0.005) * 0.6)
    cv.img = np.clip(cv.img * (0.95 + 0.1 * noise(cv.rng, 60, 1)[..., None] * beach[..., None]), 0, 1)
    # the beached merchant ship
    merchant_ship(cv, 0.21, 0.665, 0.46, tilt=-6, lit=('#ffd8a0', 1, -0.3, 0.45))
    # the cold campfire: ash, smoke, the pot on lumps of natron, and green glass in the sand
    fx, fy = 0.45, 0.8
    glass = [spoly([(fx - 0.19, fy + 0.03), (fx - 0.13, fy + 0.0), (fx - 0.07, fy + 0.035), (fx - 0.14, fy + 0.065)], 4),
             spoly([(fx + 0.07, fy + 0.025), (fx + 0.15, fy - 0.005), (fx + 0.2, fy + 0.035), (fx + 0.11, fy + 0.06)], 4),
             spoly([(fx - 0.06, fy + 0.065), (fx + 0.06, fy + 0.06), (fx + 0.04, fy + 0.1), (fx - 0.07, fy + 0.095)], 4),
             spoly([(fx - 0.02, fy - 0.05), (fx + 0.07, fy - 0.055), (fx + 0.05, fy - 0.03), (fx - 0.03, fy - 0.03)], 4)]
    gm = union(*glass)
    cv.glow(gm, '#60e0a0', 0.03, 0.6)
    cv.shape(gm, vgrad('#9af0b8', '#16905a', fy - 0.05, fy + 0.1), bevel=0.01, gloss=0.9, shadow=0.15, outline=0.45, ow=0.004)
    cv.add('#ffffff', gm * np.clip((noise(cv.rng, 50, 1) - 0.6) * 4, 0, 1) * 0.5)
    ash = ellp(fx, fy + 0.015, 0.07, 0.028)
    cv.shape(ash, '#8a8480', bevel=0.012, gloss=0.1, shadow=0.25, outline=0.4)
    cv.add('#ff7a30', ells([(fx - 0.02, fy + 0.01, 0.006, 0.004), (fx + 0.025, fy + 0.02, 0.005, 0.004), (fx + 0.005, fy + 0.0, 0.004, 0.003)]) * 0.9)
    lumps = [poly(tfm([(-1, 0), (-0.7, -0.9), (0.4, -1.0), (1, -0.2), (0.6, 0.4), (-0.5, 0.4)], x, y, 0.02, a)) for (x, y, a) in ((fx - 0.05, fy - 0.0, 10), (fx + 0.05, fy - 0.002, -20), (fx + 0.0, fy + 0.02, 40))]
    cv.shape(union(*lumps), '#f6f4ec', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.5, ow=0.004)
    pot = union(ell(fx, fy - 0.05, 0.05, 0.04), ell(fx, fy - 0.085, 0.032, 0.008), rect(fx - 0.028, fy - 0.09, fx + 0.028, fy - 0.07))
    cv.shape(pot, '#7a4228', bevel=0.012, gloss=0.4, shadow=0.35)
    smoke = blur(union(*[ell(fx + 0.015 * math.sin(k * 1.3) + k * 0.004, fy - 0.1 - k * 0.03, 0.012 + k * 0.003) for k in range(9)]), 0.006)
    cv.over('#a8a0a8', smoke * vmask(fy - 0.4, fy - 0.1) * 0.55)
    sparkles(cv, 26, fx - 0.17, fy - 0.06, fx + 0.18, fy + 0.09, '#ffffff', 0.002, 0.006, a=1.0, glow=0.4)
    for (gx, gy) in ((fx - 0.13, fy + 0.03), (fx + 0.14, fy + 0.025), (fx + 0.0, fy + 0.08)):
        cv.add('#ffffff', star(gx, gy, 0.02, 4, 0.18) * 0.95)
    # the sailor poking the glass with a stick (left)
    sk = '#b8784c'
    pb = body(cv, (0.17, 0.665), (0.13, 0.82), 0.46, d=1, arms=([(0.15, 0.75), (0.21, 0.78)], [(0.24, 0.73), (0.27, 0.765)]),
              legs=([(0.22, 0.8), (0.19, 0.93)], [(0.24, 0.81), (0.22, 0.94)]), cloth='#d8c8a0', skin=sk, sleeve=0.3, leg_front=True,
              robe=[(0.09, 0.78), (0.18, 0.78), (0.21, 0.84), (0.08, 0.85)], head=(0.195, 0.61))
    cv.shape(line([(0.26, 0.755), (fx - 0.15, fy + 0.035)], 0.008), '#7a5a34', bevel=0.003, gloss=0.3, shadow=0.25, outline=0.5)
    cv.shape(ell(0.27, 0.765, 0.014), sk, bevel=0.005, gloss=0.25, shadow=0, outline=0.5, ow=0.004)
    hd(cv, 0.198, 0.607, 0.05, sk, d=1, expr='surprise', hair='short', hairc='#1e140c', hat='headband', hatc='#c83a2a', beard='short', beardc='#2a1a10', look=(1, 1))
    # the sleeper, still asleep (right foreground), under a striped blanket
    sk2 = '#a86e48'
    cv.shape(ellp(0.57, 0.915, 0.04, 0.02), '#5a6a9a', bevel=0.01, gloss=0.2, shadow=0.3)
    blanket = spoly([(0.62, 0.885), (0.75, 0.875), (0.86, 0.885), (0.93, 0.9), (0.93, 0.94), (0.62, 0.94)], 4)
    cv.shape(blanket, '#d8b070', bevel=0.014, gloss=0.25, shadow=0.35)
    cv.over('#a8402a', blanket * (np.sin((XN - 0.62) * 2 * math.pi / 0.05) > 0.4) * 0.8)
    cv.shape(union(ellp(0.94, 0.905, 0.012, 0.02, 0), ellp(0.94, 0.928, 0.012, 0.018, 0)), sk2, bevel=0.004, gloss=0.25, shadow=0.2, outline=0.5, ow=0.004)
    hd(cv, 0.59, 0.895, 0.046, sk2, d=1, expr='sleep', hair='short', hairc='#1a120c', beard='full', beardc='#1a120c', tilt=-80)
    # the sailor holding a glassy lump up to the rising sun
    sk3 = '#c8885a'
    lb = body(cv, (0.8, 0.425), (0.8, 0.61), 0.52, d=-1, arms=([(0.86, 0.52), (0.84, 0.6)], [(0.73, 0.43), (0.665, 0.37)]),
              legs=([(0.82, 0.72), (0.83, 0.83)], [(0.78, 0.72), (0.77, 0.83)]), cloth='#3a6aa8', skin=sk3, sleeve=0.3,
              robe=[(0.75, 0.58), (0.85, 0.58), (0.87, 0.69), (0.73, 0.69)], head=(0.795, 0.365), shoe='#5a3a20')
    rim(cv, lb['mask'], '#ffd8a0', -1, -0.5, 0.6, 0.007)
    hd(cv, 0.795, 0.368, 0.052, sk3, d=-1, expr='awe', hair='short', hairc='#1e140c', hat='headband', hatc='#f2ece0', beard='short', beardc='#2a1a10',
       look=(1, -1), tilt=14, lit=('#ffd8a0', -1, -0.5, 0.4))
    lump = poly(tfm([(-1, 0.2), (-0.6, -0.8), (0.3, -1.0), (1, -0.3), (0.8, 0.6), (-0.2, 0.9)], 0.648, 0.352, 0.026, 15))
    cv.glow(lump, '#a0ffb0', 0.05, 0.9)
    cv.shape(lump, rgrad(0.64, 0.345, 0.04, '#d8ffe0', '#2aa860'), bevel=0.008, gloss=0.9, shadow=0, outline=0.45, ow=0.004)
    for a in range(0, 360, 45):
        r0, r1 = 0.04, 0.075 if a % 90 == 0 else 0.058
        cv.add('#d0ffd8', line([(0.648 + math.cos(math.radians(a)) * r0, 0.352 + math.sin(math.radians(a)) * r0),
                                (0.648 + math.cos(math.radians(a)) * r1, 0.352 + math.sin(math.radians(a)) * r1)], 0.003) * 0.7)
    cv.shape(ell(0.665, 0.37, 0.016), sk3, bevel=0.005, gloss=0.25, shadow=0, outline=0.5, ow=0.004)
    return fin(cv)


# ============================================================== 9. DANCING GOATS
def goat(cv, hx, hy, s, d=1, tilt=0.0, legs=((0, 0), (0, 0), (0, 0), (0, 0)), col='#f2eee6', patch=None, horn='#8a7660',
         neck_rot=0.0, lit=None, hoof='#3a2a20'):
    """Goat built around its hip joint (hx, hy).  tilt: body angle (degrees, + = front end up).  legs: (upper, lower)
    angles from straight down, + = toward the head, for hind-far, front-far, hind-near, front-near."""
    def T(u, v, hp=False):
        if hp and neck_rot:
            bu, bv = 0.48, -0.12
            a = math.radians(-neck_rot)
            du, dv = u - bu, v - bv
            u, v = bu + du * math.cos(a) - dv * math.sin(a), bv + du * math.sin(a) + dv * math.cos(a)
        return rp((hx + d * u * s, hy + v * s), (hx, hy), -tilt * d)

    P = lambda pts, hp=False: [T(u, v, hp) for (u, v) in pts]
    L1, L2 = 0.21 * s, 0.2 * s

    def leg(j, a1, a2):
        k = (j[0] + d * math.sin(math.radians(a1)) * L1, j[1] + math.cos(math.radians(a1)) * L1)
        return [j, k, (k[0] + d * math.sin(math.radians(a2)) * L2, k[1] + math.cos(math.radians(a2)) * L2)]

    lg = [leg(T(0.05, -0.02), *legs[0]), leg(T(0.5, -0.02), *legs[1]), leg(T(0.0, 0.02), *legs[2]), leg(T(0.45, 0.02), *legs[3])]
    far = union(sline(lg[0], s * 0.075), sline(lg[1], s * 0.07))
    cv.shape(far, darken(col, 0.3), bevel=s * 0.02, gloss=0.2, shadow=0.2, outline=0.5, ow=0.005)
    cv.shape(ells([(p[-1][0], p[-1][1], s * 0.042, s * 0.042) for p in lg[:2]]), hoof, bevel=0.003, gloss=0.3, shadow=0, outline=0.5, ow=0.004)
    tail = poly(P([(-0.1, -0.12), (-0.24, -0.3), (-0.12, -0.2)]))
    bodym = union(poly(cr(P([(-0.12, -0.04), (-0.06, -0.2), (0.2, -0.25), (0.48, -0.22), (0.6, -0.08), (0.52, 0.07), (0.2, 0.1), (-0.06, 0.07)]), 5, True)), tail)
    cv.shape(bodym, col, bevel=s * 0.06, gloss=0.25, shadow=0.3, outline=0.55, ow=0.006)
    if patch:
        cv.over(patch, bodym * ells([(x, y, s * 0.1, s * 0.08) for (x, y) in P([(0.05, -0.1), (0.3, 0.0), (0.42, -0.16)])]) * 0.9)
    near = union(sline(lg[2], s * 0.08), sline(lg[3], s * 0.075))
    cv.shape(near, col, bevel=s * 0.025, gloss=0.2, shadow=0.15, outline=0.55, ow=0.005)
    cv.shape(ells([(p[-1][0], p[-1][1], s * 0.045, s * 0.045) for p in lg[2:]]), hoof, bevel=0.003, gloss=0.3, shadow=0, outline=0.5, ow=0.004)
    horns = sline(P([(0.56, -0.5), (0.5, -0.64), (0.4, -0.66), (0.34, -0.58)], True), s * 0.05)
    cv.shape(horns, horn, bevel=s * 0.015, gloss=0.4, shadow=0.15, outline=0.55, ow=0.004)
    neck = sline(P([(0.44, -0.1), (0.52, -0.28), (0.58, -0.4)], True), s * 0.16)
    head = poly(cr(P([(0.5, -0.46), (0.6, -0.53), (0.7, -0.48), (0.82, -0.36), (0.8, -0.29), (0.68, -0.3), (0.55, -0.37)], True), 4, True))
    cv.shape(union(neck, head), col, bevel=s * 0.04, gloss=0.3, shadow=0.2, outline=0.55, ow=0.005)
    beard = poly(P([(0.74, -0.31), (0.72, -0.17), (0.67, -0.3)], True))
    cv.shape(beard, darken(col, 0.15), bevel=0.003, gloss=0.2, shadow=0, outline=0.5, ow=0.004)
    ear = poly(cr(P([(0.55, -0.45), (0.42, -0.42), (0.38, -0.37), (0.5, -0.39)], True), 3, True))
    cv.shape(ear, darken(col, 0.1), bevel=0.004, gloss=0.2, shadow=0.1, outline=0.5, ow=0.004)
    cv.over(INK, line(P(arcpts(0.63, -0.42, 0.045, 0.035, 200, 340, 8), True), max(0.003, s * 0.016)))
    mo = poly(P([(0.8, -0.32), (0.74, -0.27), (0.69, -0.3)], True))
    cv.over(MOUTH, mo)
    cv.over(TONGUE, ell(*T(0.76, -0.27, True), s * 0.018, s * 0.022))
    cv.over('#ffb0a0', ell(*T(0.66, -0.35, True), s * 0.03, s * 0.022) * 0.5)
    m = union(bodym, near, far, neck, head)
    if lit:
        rim(cv, m, lit[0], lit[1], lit[2], lit[3], 0.006)
    return m


def coffee_bush(cv, cx, base, s, rng):
    lv = []
    for _ in range(int(40 * s / 0.2)):
        a_ = rng.random() * math.pi
        rr = rng.random() ** 0.5
        x, y = cx + math.cos(a_ + math.pi) * rr * s * 0.55, base - math.sin(a_) * rr * s * 0.75
        lv.append(leaf_pts(x, y, s * (0.16 + 0.06 * rng.random()), rng.random() * 360, 0.32))
    m = polys(lv)
    cv.shape(m, '#1e5a2a', bevel=0.006, gloss=0.7, shadow=0.3, outline=0.5, ow=0.004)
    cv.add('#a8f0a0', m * np.clip((noise(rng, 35, 1) - 0.55) * 3, 0, 1) * 0.2)
    ber = []
    for _ in range(int(30 * s / 0.2)):
        a_ = rng.random() * math.pi
        rr = 0.25 + 0.75 * rng.random()
        x, y = cx + math.cos(a_ + math.pi) * rr * s * 0.52, base - math.sin(a_) * rr * s * 0.68
        r_ = s * (0.03 + 0.018 * rng.random())
        ber.append((x, y, r_, r_))
    bm = ells(ber)
    cv.shape(bm, '#e0201c', bevel=s * 0.02, gloss=0.8, shadow=0.2, outline=0.5, ow=0.003)


@reg
def hz_qa_dancing_goats():
    cv = Canvas(4109)
    cv.fill(vgrad('#3c8ee0', '#d8f2ff', 0.0, 0.42))
    for (x, y, w_, h_) in ((0.12, 0.38, 0.16, 0.07), (0.45, 0.36, 0.2, 0.09), (0.82, 0.37, 0.18, 0.06)):
        cv.over('#7aa4a4', spoly([(x - w_, y + 0.06), (x - w_ * 0.7, y - h_), (x + w_ * 0.7, y - h_ * 1.05), (x + w_, y + 0.06)], 3))
    cv.over('#d8f2ff', band(0.3, 0.46) * vmask(0.32, 0.46) * 0.35)
    K.hills(cv, 0.44, '#6aaa58', 0.03, seed_scale=3, soft=1.2)
    slope = spoly([(-0.15, 0.52), (0.3, 0.47), (0.7, 0.5), (1.15, 0.46), (1.15, 1.15), (-0.15, 1.15)], 5)
    cv.over(vgrad('#94d05a', '#4a9232', 0.46, 1.0), slope)
    path = poly([(0.02, 0.47), (0.07, 0.47), (0.14, 0.56), (0.1, 0.66), (0.2, 0.8), (0.14, 1.05), (-0.05, 1.05), (0.02, 0.8), (-0.02, 0.66), (0.05, 0.56)], soft=2.0)
    cv.over('#d8c890', path * 0.75)
    # the monk climbing the path with his lantern (left, far)
    mk = body(cv, (0.085, 0.452), (0.083, 0.505), 0.17, d=1, arms=(None, [(0.105, 0.49), (0.12, 0.505)]), cloth='#c8702a', skin='#7a4a2a',
              robe=[(0.068, 0.49), (0.1, 0.49), (0.11, 0.575), (0.06, 0.575)], head=(0.086, 0.43), sw=0.34)
    hd(cv, 0.087, 0.43, 0.019, '#7a4a2a', d=1, expr='calm', hat='hood', hatc='#a85a20')
    cv.glow(ell(0.124, 0.522, 0.008), '#ffc040', 0.03, 1.0)
    cv.shape(union(rect(0.117, 0.512, 0.131, 0.532), line([(0.124, 0.505), (0.124, 0.512)], 0.003)), '#ffe080', bevel=0.002, gloss=0.6, shadow=0, outline=0.5, ow=0.003)
    # coffee shrubs heavy with red berries
    coffee_bush(cv, 0.95, 0.56, 0.2, cv.rng)
    coffee_bush(cv, 0.06, 0.84, 0.24, cv.rng)
    # the dancing goats
    cv.mul(blur(ellp(0.28, 0.82, 0.09, 0.018), 0.008), 0.35)
    goat(cv, 0.235, 0.6, 0.27, d=1, tilt=12, legs=((-70, -95), (60, 85), (-55, -80), (70, 95)), col='#3a2c26', horn='#a89880', lit=('#fff4d0', -0.5, -1, 0.5))
    motion(cv, [[(0.17, 0.72), (0.23, 0.75)], [(0.21, 0.76), (0.27, 0.78)], [(0.3, 0.72), (0.36, 0.74)]], '#ffffff', 0.004, 0.7)
    goat(cv, 0.44, 0.73, 0.32, d=1, tilt=72, legs=((15, -10), (130, 70), (-12, 18), (100, 40)), col='#f4f0e8', patch='#c89a6a', neck_rot=-45,
         lit=('#fff4d0', -0.5, -1, 0.5))
    motion(cv, [arcpts(0.44, 0.83, 0.07, 0.015, 20, 160, 10)], '#ffffff', 0.004, 0.6)
    goat(cv, 0.66, 0.72, 0.3, d=-1, tilt=58, legs=((5, 0), (80, 130), (-8, 12), (60, 20)), col='#c89060', patch='#f2e8d8', neck_rot=-30,
         lit=('#fff4d0', 0.5, -1, 0.5))
    motion(cv, [arcpts(0.62, 0.58, 0.16, 0.08, 200, 330, 14), arcpts(0.62, 0.62, 0.19, 0.1, 30, 150, 14)], '#ffffff', 0.005, 0.7)
    # the goatherd, staring, a red berry halfway to his mouth
    sk = '#7a4a2e'
    gb = body(cv, (0.86, 0.47), (0.86, 0.7), 0.62, d=-1, arms=([(0.93, 0.58), (0.94, 0.68)], [(0.8, 0.56), (0.78, 0.5)]),
              legs=([(0.875, 0.84), (0.88, 0.98)], [(0.845, 0.84), (0.835, 0.98)]), cloth='#f6f2e8', skin=sk, sleeve=0.0,
              robe=[(0.8, 0.62), (0.92, 0.62), (0.95, 0.86), (0.78, 0.86)], head=(0.855, 0.405))
    cv.over('#c83a2a', gb['mask'] * band(0.82, 0.84) * 0.9)
    cv.over('#e8b030', gb['mask'] * band(0.845, 0.855) * 0.9)
    cv.shape(sline([(0.95, 0.5), (0.94, 0.68), (0.935, 0.98)], 0.01), '#7a5a34', bevel=0.003, gloss=0.3, shadow=0.25, outline=0.5)
    cv.shape(ell(0.94, 0.68, 0.015), sk, bevel=0.005, gloss=0.25, shadow=0, outline=0.5, ow=0.004)
    hd(cv, 0.855, 0.405, 0.06, sk, d=-1, expr='stare', hair='short', hairc='#140c08', look=(1, 0.3))
    cv.shape(ell(0.772, 0.488, 0.012), '#e0201c', bevel=0.004, gloss=0.8, shadow=0.15, outline=0.5, ow=0.003)
    return fin(cv)


# ============================================================== 10. BOOK OF WARNINGS
def tile_m(x, y, s, ang):
    """Curved grey roof tile."""
    return poly(cr(tfm([(-1, -0.35), (0, -0.6), (1, -0.35), (1, 0.35), (0, 0.15), (-1, 0.35)], x, y, s, ang), 3, True))


@reg
def hz_qa_book_of_warnings():
    cv = Canvas(4110)
    cv.fill(vgrad('#6a4428', '#2a1a10', 0.25, 0.75))
    # roof underside with the blown-out hole
    cv.over('#2a1a10', band(-0.1, 0.3))
    for x in np.arange(-0.1, 1.15, 0.13):
        cv.shape(poly([(x - 0.02, -0.05), (x + 0.02, -0.05), (x + 0.06, 0.3), (x + 0.02, 0.3)]), '#4a2e1a', bevel=0.006, gloss=0.2, shadow=0.3, outline=0.5)
    cv.shape(band(0.28, 0.32), '#5a3820', bevel=0.008, gloss=0.25, shadow=0.4)
    hole = poly([(0.16, -0.1), (0.86, -0.1), (0.84, 0.06), (0.78, 0.1), (0.8, 0.18), (0.7, 0.2), (0.66, 0.27), (0.56, 0.22), (0.48, 0.28), (0.4, 0.21),
                 (0.3, 0.24), (0.27, 0.16), (0.2, 0.15), (0.22, 0.06)], soft=1.0)
    cv.over(vgrad('#101a50', '#34488e', 0.0, 0.3), hole)
    K.stars(cv, 110, region=lambda x, y: hole[int(min(0.999, max(0.0, y)) * (U - 1)), int(_P.X0 + min(0.999, max(0.0, x)) * (U - 1))] > 0.5)
    cv.add('#dfe6ff', ell(0.7, 0.05, 0.03, soft=1.0) * hole * 0.9)
    cv.over('#0a0e24', ell(0.712, 0.044, 0.026, soft=1.0) * hole)
    cv.shape(np.clip(edge_m(hole, 17) * 1.3, 0, 1) * band(-1, 0.31), '#545862', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.5, ow=0.004)
    cv.mul(np.clip(edge_m(hole, 17) * 1.3, 0, 1) * (np.sin(XN * 2 * math.pi / 0.03) > 0.6), 0.35)
    for (pts, w) in (([(0.22, 0.12), (0.3, 0.18)], 0.03), ([(0.62, 0.26), (0.7, 0.16)], 0.028), ([(0.8, 0.12), (0.74, 0.17)], 0.024)):
        cv.shape(line(pts, w), '#4a2e1a', bevel=0.006, gloss=0.2, shadow=0.3, outline=0.5)
    # walls: shelves of jars
    for (x0, x1) in ((0.0, 0.2), (0.8, 1.0)):
        for y in (0.42, 0.56):
            cv.shape(rect(x0, y, x1, y + 0.016), '#5a3a22', bevel=0.004, gloss=0.2, shadow=0.35)
            for k, x in enumerate(np.arange(x0 + 0.03, x1 - 0.02, 0.05)):
                cv.shape(union(ell(x, y - 0.03, 0.018, 0.026), rect(x - 0.008, y - 0.065, x + 0.008, y - 0.045)), ['#8a6a4a', '#5a6a5a', '#7a4a3a'][k % 3], bevel=0.006, gloss=0.4, shadow=0.25, outline=0.5, ow=0.004)
    floor = band(0.72, 1.1)
    cv.over(vgrad('#5a3a22', '#2a1a10', 0.72, 1.0), floor)
    cv.mul(lines([((XMIN, y), (XMAX, y)) for y in (0.76, 0.81, 0.87, 0.94)], 0.003) * floor, 0.3)
    # orange glow of the brazier
    bx, by = 0.5, 0.66
    cv.add('#ff8a30', rmask(bx, by - 0.04, 0.7) ** 2 * 0.5)
    # smoke billowing up through the hole (ink wash)
    es = []
    for k in range(26):
        t = k / 25.0
        x = bx + 0.06 * math.sin(t * 5.0) + (cv.rng.random() - 0.5) * 0.06 + t * 0.04
        y = 0.56 - t * 0.66
        r_ = 0.04 + 0.1 * t + 0.02 * cv.rng.random()
        es.append((x, y, r_, r_ * 0.85))
    for k in range(8):
        es.append((0.18 + 0.09 * k, 0.3 + 0.02 * math.sin(k * 2.0), 0.06, 0.04))
    sm = ells(es, soft=1.5)
    tex = noise(cv.rng, 14, 3)
    cv.over(vgrad('#c8c4c0', '#6a6460', 0.0, 0.6), sm * (0.55 + 0.4 * tex) * 0.92)
    cv.over('#2a2420', np.clip(edge_m(sm, 7) * 1.2, 0, 1) * 0.35)
    # roof tiles still falling
    tl = [tile_m(x, y, 0.028, a) for (x, y, a) in ((0.26, 0.3, 30), (0.7, 0.34, -40), (0.6, 0.12, 70), (0.36, 0.08, -20), (0.82, 0.24, 15), (0.14, 0.42, -60))]
    tm = union(*tl)
    cv.shape(tm, '#5a6068', bevel=0.006, gloss=0.4, shadow=0.35, outline=0.6, ow=0.005)
    motion(cv, [[(x - 0.01, y - 0.07), (x - 0.01, y - 0.04)] for (x, y) in ((0.26, 0.3), (0.7, 0.34), (0.6, 0.12), (0.36, 0.08), (0.82, 0.24), (0.14, 0.42))] +
           [[(x + 0.012, y - 0.065), (x + 0.012, y - 0.045)] for (x, y) in ((0.26, 0.3), (0.7, 0.34), (0.14, 0.42))], '#e8e0d8', 0.004, 0.7)
    # the brazier and the cracked pot
    cv.shape(lines([((bx - 0.05, by + 0.03), (bx - 0.08, by + 0.1)), ((bx + 0.05, by + 0.03), (bx + 0.08, by + 0.1)), ((bx, by + 0.04), (bx, by + 0.1))], 0.012),
             '#6a4a22', bevel=0.003, gloss=0.4, shadow=0.3, outline=0.5)
    br = union(ell(bx, by, 0.085, 0.045) * band(by - 0.004, 2), ell(bx, by, 0.085, 0.02))
    cv.shape(br, hgrad('#c08a42', '#5a3a1a', bx - 0.09, bx + 0.09), bevel=0.015, gloss=0.5, shadow=0.35)
    cv.over('#ff6a1a', ell(bx, by, 0.072, 0.015))
    cv.add('#ffd060', ells([(bx + dx, by + dy, 0.01, 0.006) for (dx, dy) in ((-0.04, 0.0), (0.0, -0.004), (0.035, 0.002), (-0.015, 0.006), (0.02, -0.006))]))
    pot = union(ell(bx, by - 0.06, 0.055, 0.048), rect(bx - 0.03, by - 0.12, bx + 0.03, by - 0.09))
    pot = sub(pot, poly([(bx + 0.005, by - 0.13), (bx + 0.04, by - 0.13), (bx + 0.03, by - 0.1), (bx + 0.015, by - 0.095)]))
    cv.shape(pot, '#a0583a', bevel=0.014, gloss=0.35, shadow=0.35)
    cv.over('#1a0e08', line([(bx + 0.012, by - 0.1), (bx - 0.005, by - 0.075), (bx + 0.015, by - 0.055), (bx - 0.01, by - 0.03)], 0.005))
    cv.glow(ell(bx + 0.02, by - 0.12, 0.02), '#ff9a30', 0.03, 0.8)
    sparkles(cv, 20, bx - 0.12, by - 0.3, bx + 0.14, by - 0.08, '#ffc060', 0.002, 0.005, a=1.0, glow=0.6)
    lit_l = ('#ffa040', 1, -0.3, 0.6)
    lit_r = ('#ffa040', -1, -0.3, 0.6)
    # left: dazed, singed beard, stars round his head
    b1 = body(cv, (0.18, 0.72), (0.21, 0.9), 0.5, d=1, arms=([(0.12, 0.82), (0.1, 0.9)], [(0.25, 0.82), (0.31, 0.86)]),
              legs=([(0.31, 0.89), (0.38, 0.96)], [(0.33, 0.9), (0.41, 0.95)]), cloth='#46566a', skin='#d8a47a', sleeve=0.8, leg_front=True,
              head=(0.17, 0.65), shoe='#2a2a2a', legc='#3a4654')
    rim(cv, b1['mask'], *lit_l[:1], 1, -0.3, 0.6, 0.007)
    hd(cv, 0.168, 0.645, 0.056, '#d8a47a', d=1, expr='dazed', beard='frizz', beardc='#a8a294', hat='scholar', hatc='#1a1a1e', soot=0.7, tilt=-14, lit=lit_l)
    for k in range(3):
        a = math.radians(200 + k * 70)
        cv.shape(star(0.17 + math.cos(a) * 0.065, 0.56 + math.sin(a) * 0.018, 0.014, 5, 0.45), '#ffd84a', bevel=0.003, gloss=0.5, shadow=0, outline=0.5, ow=0.003)
    steam(cv, 0.15, 0.7, 0.1, n=2, w=0.008, a=0.5, spread=0.03, col='#c8c0b8')
    # right: stunned, hair singed upright, hands up
    b2 = body(cv, (0.84, 0.72), (0.82, 0.9), 0.5, d=-1, arms=([(0.9, 0.72), (0.93, 0.645)], [(0.76, 0.74), (0.735, 0.665)]),
              legs=([(0.73, 0.89), (0.66, 0.95)], [(0.71, 0.9), (0.64, 0.96)]), cloth='#7a3a2a', skin='#c8946a', sleeve=0.8, leg_front=True,
              head=(0.845, 0.65), shoe='#2a2a2a', legc='#5a2e22')
    rim(cv, b2['mask'], '#ffa040', -1, -0.3, 0.6, 0.007)
    hd(cv, 0.845, 0.648, 0.056, '#c8946a', d=-1, expr='stare', hair='tousled', hairc='#2a2420', beard='frizz', beardc='#3a3430', soot=0.7, lit=lit_r)
    steam(cv, 0.84, 0.58, 0.12, n=3, w=0.008, a=0.5, spread=0.03, col='#c8c0b8')
    # centre front: calm as anything, already writing it down
    b3 = body(cv, (0.5, 0.82), (0.49, 0.955), 0.44, d=1, arms=([(0.44, 0.9), (0.56, 0.94)], [(0.58, 0.88), (0.64, 0.905)]),
              legs=([(0.39, 0.955), (0.53, 0.99)], [(0.6, 0.955), (0.46, 0.995)]), cloth='#5a6a3a', skin='#d0a074', sleeve=0.8, leg_front=True,
              head=(0.51, 0.76), legc='#4a5830')
    rim(cv, b3['mask'], '#ffa040', 0, -1, 0.5, 0.007)
    cv.shape(poly([(0.565, 0.925), (0.665, 0.91), (0.77, 0.92), (0.775, 0.975), (0.67, 0.965), (0.57, 0.98)]), '#7a2a22', bevel=0.004, gloss=0.3, shadow=0.4, outline=0.55, ow=0.005)
    bk = union(poly([(0.57, 0.915), (0.665, 0.9), (0.672, 0.955), (0.578, 0.968)]), poly([(0.665, 0.9), (0.765, 0.91), (0.768, 0.963), (0.672, 0.955)]))
    cv.shape(bk, '#fbf4e2', bevel=0.006, gloss=0.25, shadow=0.1, outline=0.55, ow=0.005)
    cv.add('#ffc070', bk * 0.15)
    cv.over('#8a6a40', line([(0.665, 0.9), (0.672, 0.955)], 0.003))
    cv.shape(line([(0.635, 0.895), (0.65, 0.935)], 0.007), '#5a3a20', bevel=0.002, gloss=0.3, shadow=0.1, outline=0.5, ow=0.003)
    cv.over('#1a120c', union(ell(0.651, 0.938, 0.005), line([(0.62, 0.945), (0.645, 0.94)], 0.003)))
    cv.shape(ell(0.64, 0.902, 0.014), '#d0a074', bevel=0.004, gloss=0.25, shadow=0, outline=0.5, ow=0.004)
    hd(cv, 0.512, 0.758, 0.052, '#d0a074', d=1, expr='serene', beard='frizz', beardc='#9a948a', hat='scholar', hatc='#1a1a1e', soot=0.6, look=(1, 1),
       lit=('#ffa040', 0, -1, 0.4))
    return fin(cv, vig=0.4)


# ============================================================== 11. TWITCHING FROGS
def froglegs(cv, x, y, s):
    """A pair of frog legs on a brass hook hanging from (x, y), one kicking high like a chorus-line dancer."""
    cv.shape(union(line([(x, y - 0.004), (x, y + 0.03 * s / 0.1)], 0.005), line(arcpts(x - 0.008, y + 0.03 * s / 0.1, 0.008, 0.008, 0, 160, 6), 0.005)),
             '#d8a840', bevel=0.002, gloss=0.7, shadow=0.25, outline=0.5, ow=0.003)
    top = (x, y + 0.04 * s / 0.1)
    k = s
    down = [top, (x - 0.12 * k, top[1] + 0.32 * k), (x - 0.05 * k, top[1] + 0.62 * k)]
    kick = [top, (x + 0.3 * k, top[1] + 0.12 * k), (x + 0.5 * k, top[1] - 0.12 * k)]
    lm = union(sline(down, 0.11 * k), sline(kick, 0.1 * k), ell(top[0], top[1] + 0.03 * k, 0.09 * k, 0.07 * k))
    cv.shape(lm, '#9cc464', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.55, ow=0.004)
    cv.over('#e0eeb0', sline([top, (x - 0.1 * k, top[1] + 0.3 * k)], 0.04 * k) * 0.6)
    feet = []
    for (ax, ay, a) in ((down[-1][0], down[-1][1], 100), (kick[-1][0], kick[-1][1], -40)):
        for da in (-28, 0, 28):
            t = math.radians(a + da)
            feet.append(line([(ax, ay), (ax + math.cos(t) * 0.17 * k, ay + math.sin(t) * 0.17 * k)], 0.035 * k))
    fm = union(*feet)
    cv.shape(fm, '#7aa84a', bevel=0.002, gloss=0.3, shadow=0.2, outline=0.55, ow=0.003)
    motion(cv, [arcpts(kick[-1][0] - 0.05 * k, kick[-1][1] + 0.05 * k, 0.2 * k, 0.2 * k, 260, 330, 6),
                arcpts(kick[-1][0] - 0.05 * k, kick[-1][1] + 0.05 * k, 0.28 * k, 0.28 * k, 265, 325, 6)], '#ffffff', 0.0035, 0.85)


@reg
def hz_qa_twitching_frogs():
    cv = Canvas(4111)
    cv.fill(vgrad('#e2d2ae', '#b8a07a', 0.0, 0.64))
    cv.over(vgrad('#7a5030', '#3e2614', 0.64, 1.0), band(0.64, 1.1))
    cv.shape(band(0.63, 0.66), '#8a5e38', bevel=0.006, gloss=0.3, shadow=0.35)
    cv.mul(rects([(x, 0.68, x + 0.006, 1.0) for x in np.arange(0.06, 1.0, 0.16)]), 0.25)
    # the tall window, thrown open: Bologna roofs, a tower, the iron balcony railing
    wx0, wx1, wtop, wbot = 0.33, 0.71, 0.08, 0.64
    wc = (wx0 + wx1) / 2
    win = union(rect(wx0, 0.2, wx1, wbot), ell(wc, 0.2, (wx1 - wx0) / 2, 0.13) * band(-1, 0.2))
    cv.shape(union(rect(wx0 - 0.025, 0.2, wx1 + 0.025, wbot + 0.02), ell(wc, 0.2, (wx1 - wx0) / 2 + 0.025, 0.155) * band(-1, 0.2)),
             '#6a4428', bevel=0.012, gloss=0.3, shadow=0.4)
    cv.over(vgrad('#7ab4e4', '#e4f0f2', wtop, wbot), win)
    cv.shape(rect(0.6, 0.18, 0.64, 0.6) * win, '#b0603a', bevel=0.004, gloss=0.2, shadow=0, outline=0.4)
    cv.shape(rect(0.595, 0.16, 0.645, 0.19) * win, '#9a5232', bevel=0.003, shadow=0, outline=0.4)
    roofs = polys([[(wx0, 0.56), (0.4, 0.52), (0.47, 0.55), (0.5, 0.53), (0.58, 0.56), (0.64, 0.52), (wx1, 0.55), (wx1, wbot), (wx0, wbot)]])
    cv.shape(roofs * win, '#c4683e', bevel=0.004, gloss=0.2, shadow=0, outline=0.3)
    cv.add('#fff4d8', win * 0.06)
    rail = union(rect(wx0, 0.395, wx1, 0.408), rect(wx0, 0.6, wx1, 0.61), *[rect(x - 0.003, 0.405, x + 0.003, 0.6) for x in np.arange(wx0 + 0.02, wx1, 0.035)])
    scrolls = Z()
    for x in np.arange(wx0 + 0.037, wx1 - 0.01, 0.07):
        scrolls = union(scrolls, line(arcpts(x, 0.51, 0.014, 0.03, 90, 450, 16), 0.004))
    cv.shape(union(rail, scrolls), '#1e1e22', bevel=0.002, gloss=0.5, shadow=0.3, outline=0.4, ow=0.003)
    for sx_ in (-1, 1):
        x0 = wx0 - 0.025 if sx_ < 0 else wx1 + 0.025
        sh_ = poly([(x0, 0.16), (x0 + sx_ * 0.07, 0.2), (x0 + sx_ * 0.07, 0.6), (x0, 0.64)])
        cv.shape(sh_, '#5a3a22', bevel=0.008, gloss=0.3, shadow=0.35)
        cv.over('#8ab0c8', poly([(x0 + sx_ * 0.012, 0.21), (x0 + sx_ * 0.058, 0.235), (x0 + sx_ * 0.058, 0.57), (x0 + sx_ * 0.012, 0.6)]) * 0.5)
    # the chorus line of frog legs, all kicking at once
    for x in (0.4, 0.505, 0.61):
        froglegs(cv, x, 0.397, 0.165)
    # the cook in the doorway with the empty soup pot
    cv.shape(rect(0.75, 0.16, 1.05, 1.0), '#5a3a22', bevel=0.01, gloss=0.25, shadow=0.4)
    cv.over(vgrad('#3a2414', '#1a0e08', 0.18, 1.0), rect(0.775, 0.19, 1.05, 1.0))
    csk = '#e8b08a'
    cb = body(cv, (0.865, 0.49), (0.865, 0.715), 0.64, d=-1, arms=([(0.93, 0.6), (0.9, 0.68)], [(0.8, 0.6), (0.755, 0.57)]),
              cloth='#5a6a8a', skin=csk, sleeve=0.55, robe=[(0.8, 0.68), (0.93, 0.68), (0.97, 0.99), (0.77, 0.99)], head=(0.86, 0.425))
    cv.shape(poly([(0.825, 0.55), (0.9, 0.55), (0.925, 0.97), (0.8, 0.97)]), '#f6f4ee', bevel=0.01, gloss=0.2, shadow=0.25, outline=0.5)
    hd(cv, 0.858, 0.425, 0.06, csk, d=-1, expr='annoyed', hair='short', hairc='#5a3420', hat='cook', blush=0.35)
    pt = union(ellp(0.71, 0.6, 0.05, 0.03, -20), poly(tfm([(-1, 0), (1, 0), (0.85, 1.3), (-0.85, 1.3)], 0.71, 0.6, 0.05, -20)))
    cv.shape(pt, '#b86a3a', bevel=0.012, gloss=0.6, shadow=0.35)
    cv.over('#2a1a10', ellp(0.71, 0.6, 0.042, 0.022, -20))
    cv.shape(ell(0.755, 0.572, 0.015), csk, bevel=0.005, gloss=0.25, shadow=0, outline=0.5, ow=0.004)
    # the table with the glass-disc machine and a candle
    cv.shape(rect(0.28, 0.78, 0.76, 0.81), '#7a4a26', bevel=0.006, gloss=0.4, shadow=0.4)
    cv.shape(rects([(0.31, 0.81, 0.33, 1.0), (0.71, 0.81, 0.73, 1.0)]), '#5a3418', bevel=0.004, gloss=0.3, shadow=0.3)
    mx, my, mr = 0.5, 0.685, 0.075
    cv.shape(rect(0.4, 0.755, 0.6, 0.78), '#8a5a30', bevel=0.005, gloss=0.4, shadow=0.35)
    cv.shape(rects([(0.43, 0.6, 0.445, 0.76), (0.555, 0.6, 0.57, 0.76)]), '#7a4a26', bevel=0.004, gloss=0.4, shadow=0.3)
    disc = ell(mx, my, mr)
    cv.over('#d8ecf4', disc * 0.45)
    cv.shape(ring(mx, my, mr, mr, 0.006), '#e8f4fa', bevel=0.002, gloss=0.8, shadow=0.2, outline=0.5, ow=0.003)
    cv.add('#ffffff', ellp(mx - 0.03, my - 0.035, 0.03, 0.01, -40, soft=1.5) * 0.8)
    cv.shape(ell(mx, my, 0.012), '#c8a040', bevel=0.004, gloss=0.6, shadow=0.2, outline=0.5, ow=0.003)
    cv.shape(union(line([(mx, my), (mx - 0.05, my + 0.02)], 0.006), ell(mx - 0.05, my + 0.02, 0.008)), '#c8a040', bevel=0.002, gloss=0.6, shadow=0.2, outline=0.5, ow=0.003)
    cv.shape(union(line([(0.57, 0.66), (0.63, 0.66)], 0.008), ell(0.645, 0.66, 0.018)), '#d8b048', bevel=0.005, gloss=0.8, shadow=0.3, outline=0.5, ow=0.004)
    zz = [(0.655, 0.645), (0.665, 0.62), (0.655, 0.6), (0.668, 0.575), (0.66, 0.555)]
    sp_ = line(zz, 0.004)
    cv.glow(sp_, '#80c0ff', 0.015, 0.9)
    cv.add('#f0f8ff', sp_)
    cv.shape(rect(0.69, 0.74, 0.705, 0.78), '#c8a040', bevel=0.003, gloss=0.6, shadow=0.3, outline=0.5)
    cv.shape(rect(0.692, 0.7, 0.703, 0.742), '#f4ecd8', bevel=0.003, gloss=0.3, shadow=0.1, outline=0.45)
    K.flame(cv, 0.6975, 0.702, 0.03, glow=True)
    cv.add('#ffc070', rmask(0.7, 0.69, 0.3) ** 2 * 0.3)
    # the bewigged professor with his magnifying glass, fascinated
    psk = '#ecc0a0'
    coat = '#8a2a3a'
    pb = body(cv, (0.255, 0.5), (0.2, 0.735), 0.68, d=1, arms=([(0.16, 0.61), (0.18, 0.69)], [(0.32, 0.56), (0.365, 0.505)]),
              legs=([(0.17, 0.86), (0.16, 0.975)], [(0.23, 0.86), (0.245, 0.975)]), cloth=coat, skin=psk, sleeve=0.85, legc='#f0ece0',
              shoe='#1a1a1e', robe=[(0.12, 0.69), (0.27, 0.68), (0.3, 0.87), (0.09, 0.88)], head=(0.29, 0.43))
    cv.over('#e8c050', pb['mask'] * poly([(0.235, 0.52), (0.275, 0.52), (0.245, 0.7), (0.215, 0.7)]) * 0.9)
    cv.shape(ells([(0.25 - 0.006 * k, 0.56 + 0.04 * k, 0.006, 0.006) for k in range(4)]), '#f0d060', bevel=0.002, gloss=0.8, shadow=0, outline=0.4, ow=0.003)
    hd(cv, 0.292, 0.428, 0.062, psk, d=1, expr='wonder', hair='wig', hairc='#eceae4', look=(1, 0.3), blush=0.3)
    lx, ly = 0.41, 0.455
    cv.shape(line([(0.365, 0.505), (lx - 0.03, ly + 0.03)], 0.01), '#5a3a20', bevel=0.003, gloss=0.4, shadow=0.25, outline=0.5)
    cv.over('#cfe8f8', ell(lx, ly, 0.043) * 0.45)
    cv.shape(ring(lx, ly, 0.045, 0.045, 0.01), '#d8a840', bevel=0.004, gloss=0.8, shadow=0.3, outline=0.5, ow=0.004)
    cv.add('#ffffff', ellp(lx - 0.015, ly - 0.018, 0.014, 0.006, -40, soft=1.0) * 0.9)
    cv.shape(ell(0.365, 0.505, 0.017), psk, bevel=0.005, gloss=0.25, shadow=0, outline=0.5, ow=0.004)
    return fin(cv)


# ============================================================== 12. MAUVE
def flask_m(x, base, r, neck_h=0.6, neck_w=0.3):
    return union(ell(x, base - r, r), rect(x - r * neck_w, base - r * (1.6 + neck_h), x + r * neck_w, base - r * 1.5), ell(x, base - r * (1.6 + neck_h), r * neck_w * 1.3, r * 0.12))


@reg
def hz_qa_mauve():
    cv = Canvas(4112)
    cv.fill(vgrad('#8a8274', '#5a544a', 0.0, 0.85))
    cv.mul(np.clip((noise(cv.rng, 7, 3) - 0.45) * 2, 0, 1) * 0.25, 1.0)
    # sloping ceiling and rafters (left)
    slope = poly([(-0.1, -0.1), (0.5, -0.1), (-0.1, 0.42)])
    cv.shape(slope, vgrad('#4a3a2c', '#2e241a', 0.0, 0.4), bevel=0.01, gloss=0.15, shadow=0.45)
    cv.shape(lines([((x, -0.1), (x - 0.25, 0.22)) for x in (0.12, 0.26, 0.4)], 0.016) * slope, '#5a4632', bevel=0.004, gloss=0.2, shadow=0.3, outline=0.45)
    # the window: sooty sky, gasworks chimney belching, a gasholder
    wx0, wx1, wy0, wy1 = 0.63, 0.9, 0.1, 0.42
    wm = rect(wx0, wy0, wx1, wy1)
    cv.shape(rect(wx0 - 0.02, wy0 - 0.02, wx1 + 0.02, wy1 + 0.03), '#6a6258', bevel=0.008, gloss=0.25, shadow=0.4)
    cv.over(vgrad('#9a9480', '#c8bc98', wy0, wy1), wm)
    gh = union(ell(0.7, 0.36, 0.06, 0.025), rect(0.64, 0.32, 0.76, 0.42))
    cv.over('#5a5650', gh * wm)
    cv.mul(rects([(x, 0.3, x + 0.004, 0.42) for x in np.arange(0.645, 0.76, 0.02)]) * wm, 0.4)
    ch = rect(0.8, 0.16, 0.835, 0.43)
    cv.over('#4a3a30', ch * wm)
    sm = blur(union(*[ell(0.815 - k * 0.025, 0.15 - k * 0.012, 0.02 + k * 0.006) for k in range(8)]), 0.006)
    cv.over('#1a1816', sm * wm * 0.85)
    cv.shape(union(rect(wx0, (wy0 + wy1) / 2 - 0.006, wx1, (wy0 + wy1) / 2 + 0.006), rect((wx0 + wx1) / 2 - 0.006, wy0, (wx0 + wx1) / 2 + 0.006, wy1)),
             '#6a6258', bevel=0.003, gloss=0.2, shadow=0.25, outline=0.4)
    # gas lamp on the wall
    cv.shape(union(line([(0.05, 0.38), (0.1, 0.36)], 0.01), rect(0.095, 0.3, 0.125, 0.36)), '#6a5a3a', bevel=0.003, gloss=0.5, shadow=0.3, outline=0.5)
    cv.glow(ell(0.11, 0.3, 0.02), '#ffd070', 0.08, 0.8)
    K.flame(cv, 0.11, 0.315, 0.04, glow=False)
    cv.add('#ffc060', rmask(0.11, 0.3, 0.45) ** 2 * 0.25)
    # shelves of glassware and tubing
    for y in (0.48, 0.64):
        cv.shape(rect(-0.05, y, 0.27, y + 0.016), '#4a3a2a', bevel=0.004, gloss=0.2, shadow=0.4)
    gl = [flask_m(0.04, 0.48, 0.022), flask_m(0.1, 0.48, 0.016, 1.0), rect(0.14, 0.42, 0.17, 0.48), flask_m(0.21, 0.48, 0.024), rect(0.02, 0.58, 0.05, 0.64),
          flask_m(0.1, 0.64, 0.026), flask_m(0.19, 0.64, 0.018, 1.2)]
    gm = union(*gl)
    cv.over('#b8c4c0', gm * 0.45)
    cv.over('#7a6a4a', gm * vmask(0.45, 0.47) * band(0.45, 0.5) * 0.6 + gm * vmask(0.6, 0.62) * band(0.6, 0.66) * 0.6)
    cv.over('#e8f0f0', np.clip(edge_m(gm, 5) * 1.3, 0, 1) * 0.7)
    tube = sline([(0.21, 0.42), (0.24, 0.36), (0.3, 0.38), (0.32, 0.5), (0.28, 0.58), (0.19, 0.6)], 0.006)
    cv.over('#d8e4e4', tube * 0.6)
    # the string of silk strips dyed brilliant mauve
    st_pts = sag(0.03, 0.17, 0.62, 0.21, 0.04, 20)
    cv.over('#2a2420', line(st_pts, 0.003))
    cols = ('#b84ad8', '#c45ae0', '#a03cc8', '#d070e8')
    for i, x in enumerate((0.14, 0.26, 0.38, 0.5)):
        t = (x - 0.03) / 0.59
        y0 = 0.17 + 0.04 * t + 0.04 * (1 - (2 * t - 1) ** 2)
        Ls = 0.2 + 0.04 * (i % 2)
        pts = [(x - 0.03, y0)] + [(x - 0.03 + 0.006 * math.sin(k * 1.4 + i), y0 + Ls * k / 6.0) for k in range(1, 7)] + \
              [(x + 0.03 + 0.006 * math.sin(k * 1.4 + i + 1), y0 + Ls * k / 6.0 + (0.012 if k == 6 else 0)) for k in range(6, 0, -1)] + [(x + 0.03, y0)]
        sk_ = poly(pts)
        cv.shape(sk_, cols[i], bevel=0.012, gloss=0.5, shadow=0.35, outline=0.5)
        cv.add('#ffd8ff', sk_ * hmask(x + 0.03, x - 0.03) * 0.2)
        cv.glow(sk_, '#c040ff', 0.02, 0.25)
        cv.shape(rect(x - 0.008, y0 - 0.014, x + 0.008, y0 + 0.01), '#8a6a44', bevel=0.002, gloss=0.3, shadow=0.15, outline=0.5, ow=0.003)
    # the young chemist, astonished
    sk = '#f0c8a8'
    shirt = '#eeeae2'
    cb = body(cv, (0.45, 0.535), (0.445, 0.82), 0.74, d=1, arms=([(0.34, 0.65), (0.3, 0.6)], [(0.57, 0.52), (0.6, 0.39)]),
              cloth=shirt, skin=sk, sleeve=0.55, head=(0.47, 0.455))
    vest = poly([(0.395, 0.56), (0.435, 0.56), (0.45, 0.62), (0.465, 0.56), (0.5, 0.56), (0.505, 0.82), (0.39, 0.82)])
    cv.shape(vest * cb['mask'], '#3a3a46', bevel=0.01, gloss=0.3, shadow=0, outline=0.45)
    cv.shape(poly([(0.44, 0.555), (0.465, 0.555), (0.458, 0.6), (0.448, 0.6)]), '#2a2a34', bevel=0.003, gloss=0.3, shadow=0, outline=0.4)
    rag = poly([(0.285, 0.6), (0.32, 0.6), (0.33, 0.68), (0.31, 0.74), (0.29, 0.7), (0.27, 0.75), (0.26, 0.66)], soft=1.0)
    cv.shape(rag, '#e8e0d4', bevel=0.008, gloss=0.2, shadow=0.3, outline=0.5)
    cv.over('#9a30c0', rag * np.clip((noise(cv.rng, 40, 2) - 0.4) * 3, 0, 1) * 0.9)
    cv.shape(ell(0.3, 0.6, 0.019), sk, bevel=0.006, gloss=0.25, shadow=0, outline=0.5, ow=0.004)
    # the flask of vivid purple, held high
    fx_, fy_ = 0.615, 0.37
    cv.add('#c050ff', rmask(fx_, fy_ - 0.04, 0.32) ** 2 * 0.35)
    fl = flask_m(fx_, fy_, 0.05, 0.8, 0.28)
    cv.over('#e8f0f4', fl * 0.35)
    liq = ell(fx_, fy_ - 0.05, 0.046) * band(fy_ - 0.072, 2)
    cv.over(rgrad(fx_ - 0.015, fy_ - 0.06, 0.06, '#e070ff', '#7a10b0'), liq)
    cv.glow(liq, '#c040ff', 0.04, 0.8)
    cv.over('#f4e8ff', np.clip(edge_m(fl, 5) * 1.4, 0, 1) * 0.8)
    cv.add('#ffffff', ellp(fx_ - 0.02, fy_ - 0.07, 0.012, 0.02, 30, soft=1.0) * 0.8)
    cv.shape(ell(0.6, 0.39, 0.02), sk, bevel=0.006, gloss=0.25, shadow=0, outline=0.5, ow=0.004)
    hd(cv, 0.472, 0.452, 0.064, sk, d=1, expr='surprise', hair='tousled', hairc='#5a3a22', look=(1, -1), blush=0.25, lit=('#d070ff', 1, -0.6, 0.35))
    # the bench in front: burner, beaker
    cv.shape(band(0.82, 1.1), vgrad('#5a4634', '#2e241a', 0.82, 1.0), bevel=0.012, gloss=0.25, shadow=0.5)
    cv.shape(rect(0.72, 0.76, 0.75, 0.82), '#6a6a72', bevel=0.004, gloss=0.6, shadow=0.3, outline=0.5)
    cv.glow(ell(0.735, 0.745, 0.012, 0.02), '#4a8aff', 0.02, 0.7)
    cv.over('#8ac0ff', poly([(0.727, 0.76), (0.735, 0.72), (0.743, 0.76)]) * 0.9)
    cv.over('#c8d4d8', union(rect(0.8, 0.74, 0.86, 0.82), ell(0.83, 0.74, 0.03, 0.008)) * 0.45)
    cv.over('#e8f0f0', np.clip(edge_m(rect(0.8, 0.74, 0.86, 0.82), 5) * 1.3, 0, 1) * 0.6)
    cv.over('#8a30b0', rect(0.803, 0.79, 0.857, 0.818) * 0.7)
    return fin(cv, vig=0.4)


# ============================================================== 13. MELTED CHOCOLATE
@reg
def hz_qa_melted_chocolate():
    cv = Canvas(4113)
    cv.fill(vgrad('#7a8a7c', '#4a564c', 0.0, 0.8))
    cv.over(vgrad('#4e5a50', '#2e3630', 0.8, 1.0), band(0.8, 1.1))
    cv.mul(band(0.795, 0.805), 0.3)
    # racks of glowing valves (left)
    rk = rect(0.02, 0.06, 0.3, 0.8)
    cv.shape(rk, hgrad('#4e5e54', '#36423a', 0.02, 0.3), bevel=0.01, gloss=0.25, shadow=0.4)
    cv.mul(rects([(0.02, y, 0.3, y + 0.006) for y in (0.24, 0.42, 0.6)]), 0.4)
    vm = Z()
    vg = Z()
    for row, y in enumerate((0.1, 0.28, 0.46)):
        for x in (0.07, 0.13, 0.19, 0.25):
            vm = union(vm, union(ell(x, y + 0.05, 0.02, 0.035), rect(x - 0.016, y + 0.08, x + 0.016, y + 0.11)))
            vg = union(vg, ell(x, y + 0.06, 0.008, 0.016))
    cv.over('#c8d0c8', vm * 0.35)
    cv.over('#e8f0e8', np.clip(edge_m(vm, 5) * 1.3, 0, 1) * 0.6)
    cv.shape(vm * band(0.0, 1.0) * 0 + rects([(x - 0.017, y + 0.08, x + 0.017, y + 0.11) for y in (0.1, 0.28, 0.46) for x in (0.07, 0.13, 0.19, 0.25)]), '#2a2a2a', bevel=0.003, gloss=0.4, shadow=0, outline=0.4)
    cv.glow(vg, '#ff9a30', 0.02, 0.9)
    cv.add('#ffd080', vg)
    for (x, y) in ((0.08, 0.68), (0.16, 0.68), (0.24, 0.68)):
        cv.shape(ell(x, y, 0.026), '#efeadc', bevel=0.006, gloss=0.4, shadow=0.2, outline=0.55, ow=0.004)
        cv.over(INK, line([(x, y), (x + 0.014, y - 0.014)], 0.004))
    cv.shape(union(sline([(0.3, 0.2), (0.36, 0.3), (0.34, 0.5), (0.38, 0.62)], 0.012), sline([(0.3, 0.32), (0.4, 0.4), (0.32, 0.56)], 0.01)), '#1a1a1c', bevel=0.003, gloss=0.4, shadow=0.3, outline=0.4)
    # magnetron box, waveguide and the horn aimed at the room
    cv.shape(rect(0.2, 0.35, 0.29, 0.49), '#6a6e72', bevel=0.008, gloss=0.5, shadow=0.4)
    cv.shape(ell(0.245, 0.42, 0.028), '#4a4e52', bevel=0.006, gloss=0.5, shadow=0.1, outline=0.5)
    cv.shape(rect(0.29, 0.395, 0.33, 0.445), '#8a8e92', bevel=0.005, gloss=0.6, shadow=0.3)
    horn = poly([(0.33, 0.39), (0.43, 0.27), (0.43, 0.57), (0.33, 0.445)])
    cv.shape(horn, hgrad('#c8ccd0', '#7a7e84', 0.33, 0.43), bevel=0.01, gloss=0.6, shadow=0.4)
    cv.mul(horn * lines([((0.33, 0.39), (0.43, 0.42)), ((0.33, 0.445), (0.43, 0.42))], 0.003), 0.2)
    cv.shape(rect(0.425, 0.265, 0.445, 0.575), '#a8acb2', bevel=0.005, gloss=0.6, shadow=0.2)
    cv.over('#3a3e42', ells([(0.435, y, 0.003, 0.003) for y in (0.29, 0.35, 0.42, 0.49, 0.55)]))
    waves = [arcpts(0.445, 0.42, r_, r_ * 1.1, -40, 40, 10) for r_ in (0.05, 0.1, 0.16, 0.23, 0.31, 0.4, 0.5)]
    cv.add('#d8ffe8', lines(waves, 0.004, soft=1.0) * 0.35)
    # the bench (right): popcorn bursting from its bag, an egg about to go
    cv.shape(rect(0.62, 0.655, 1.05, 0.685), '#8a9488', bevel=0.006, gloss=0.4, shadow=0.4)
    cv.shape(rect(0.63, 0.685, 1.05, 1.0), '#5e6a60', bevel=0.01, gloss=0.25, shadow=0.3)
    cv.mul(rect(0.63, 0.82, 1.05, 0.826), 0.3)
    bag = poly([(0.66, 0.66), (0.74, 0.66), (0.745, 0.58), (0.735, 0.565), (0.72, 0.58), (0.7, 0.565), (0.68, 0.58), (0.665, 0.57), (0.655, 0.58)])
    cv.shape(bag, '#c8a46c', bevel=0.008, gloss=0.25, shadow=0.35, outline=0.5)
    cv.mul(bag * lines([((0.67, 0.6), (0.672, 0.66)), ((0.72, 0.6), (0.718, 0.66))], 0.003), 0.3)
    pc = []
    tr = []
    for k in range(24):
        a = math.radians(-180 + 190 * cv.rng.random())
        rr = 0.05 + 0.2 * cv.rng.random()
        x, y = 0.7 + math.cos(a) * rr, 0.565 + math.sin(a) * rr * 0.9
        if y > 0.655:
            continue
        r_ = 0.008 + 0.005 * cv.rng.random()
        pc.append(union(ell(x, y, r_), ell(x + r_ * 0.7, y - r_ * 0.5, r_ * 0.7), ell(x - r_ * 0.6, y - r_ * 0.6, r_ * 0.65)))
        tr.append([(0.7 + math.cos(a) * rr * 0.55, 0.565 + math.sin(a) * rr * 0.5), (0.7 + math.cos(a) * (rr - 0.025), 0.565 + math.sin(a) * (rr - 0.025) * 0.9)])
    motion(cv, tr, '#fff8e0', 0.0035, 0.6)
    pm = union(*pc)
    cv.shape(pm, '#fff6e0', bevel=0.004, gloss=0.4, shadow=0.25, outline=0.5, ow=0.003)
    cv.over('#e8b850', pm * np.clip((noise(cv.rng, 120, 1) - 0.6) * 4, 0, 1) * 0.6)
    ex, ey = 0.83, 0.628
    cv.shape(ellp(ex, 0.652, 0.035, 0.008), '#d8dcd8', bevel=0.003, gloss=0.5, shadow=0.3, outline=0.45)
    egg = ellp(ex, ey, 0.021, 0.028)
    cv.shape(egg, '#fbf6ea', bevel=0.012, gloss=0.6, shadow=0.3, outline=0.55, ow=0.004)
    cv.over('#5a4a3a', line([(ex - 0.016, ey - 0.012), (ex - 0.006, ey - 0.004), (ex - 0.002, ey - 0.016), (ex + 0.008, ey - 0.006), (ex + 0.016, ey - 0.014)], 0.0035))
    cv.shape(ell(ex + 0.002, ey - 0.02, 0.008, 0.006), '#ffc828', bevel=0.003, gloss=0.6, shadow=0, outline=0.4, ow=0.003)
    motion(cv, [arcpts(ex, ey, 0.04, 0.045, 190, 240, 6), arcpts(ex, ey, 0.04, 0.045, 300, 350, 6)], '#ffffff', 0.004, 0.8)
    # the curious colleague in round glasses, nose almost on the egg
    csk = '#e8b896'
    cb = body(cv, (0.93, 0.56), (1.0, 0.78), 0.6, d=-1, arms=(None, [(0.87, 0.64), (0.82, 0.66)]), cloth='#a8c0d8', skin=csk, sleeve=0.55,
              head=(0.89, 0.505))
    cv.shape(poly([(0.925, 0.56), (0.945, 0.565), (0.975, 0.66), (0.96, 0.665)]), '#3a3a52', bevel=0.003, gloss=0.3, shadow=0, outline=0.4)
    hd(cv, 0.885, 0.505, 0.054, csk, d=-1, expr='awe', hair='short', hairc='#3a2a1a', look=(0.5, 1), tilt=-22)
    glasses(cv, 0.885, 0.505, 0.054, d=-1, tilt=-22)
    # the engineer staring at his trouser pocket, chocolate dripping
    sk = '#eac0a0'
    eb = body(cv, (0.505, 0.465), (0.5, 0.69), 0.68, d=0, arms=([(0.4, 0.57), (0.355, 0.5)], [(0.6, 0.57), (0.645, 0.5)]),
              legs=([(0.475, 0.84), (0.47, 0.975)], [(0.53, 0.84), (0.535, 0.975)]), cloth='#f4f4ee', skin=sk, sleeve=0.6,
              legc='#5a6070', shoe='#1a1a1c', head=(0.505, 0.39), sw=0.3, hw=0.24)
    cv.shape(poly([(0.495, 0.47), (0.515, 0.47), (0.52, 0.6), (0.505, 0.62), (0.49, 0.6)]), '#8a2a2a', bevel=0.004, gloss=0.4, shadow=0, outline=0.45)
    cv.shape(rect(0.44, 0.665, 0.56, 0.69), '#2a2a2e', bevel=0.004, gloss=0.4, shadow=0, outline=0.4)
    cv.shape(rect(0.44, 0.69, 0.555, 0.72), '#5a6070', bevel=0.006, gloss=0.25, shadow=0.15, outline=0.45)
    pk = (0.465, 0.715)
    cv.shape(poly([(pk[0] - 0.018, pk[1] - 0.012), (pk[0] + 0.006, pk[1] - 0.03), (pk[0] + 0.016, pk[1] - 0.012)]), '#8a2a20', bevel=0.004, gloss=0.5, shadow=0.2, outline=0.5, ow=0.003)
    cv.shape(poly([(pk[0] - 0.006, pk[1] - 0.025), (pk[0] + 0.006, pk[1] - 0.03), (pk[0] + 0.01, pk[1] - 0.022)]), '#d8dce0', bevel=0.002, gloss=0.8, shadow=0, outline=0.4, ow=0.003)
    choc = union(ellp(pk[0], pk[1] + 0.004, 0.03, 0.016), *[sline([(pk[0] + dx, pk[1]), (pk[0] + dx * 1.15, pk[1] + L_)], w_) for (dx, L_, w_) in ((-0.018, 0.06, 0.014), (0.002, 0.11, 0.017), (0.019, 0.045, 0.012))],
                 ell(pk[0] + 0.003, pk[1] + 0.115, 0.012, 0.014), ell(pk[0] - 0.02, pk[1] + 0.064, 0.009, 0.011))
    cv.shape(choc, '#5a3018', bevel=0.006, gloss=0.85, shadow=0.25, outline=0.55, ow=0.004)
    cv.shape(union(drop_m(0.468, 0.88, 0.009, -90), drop_m(0.47, 0.935, 0.008, -90)), '#5a3018', bevel=0.003, gloss=0.85, shadow=0.15, outline=0.5, ow=0.003)
    cv.shape(ellp(0.47, 0.982, 0.055, 0.013), '#4a2814', bevel=0.004, gloss=0.85, shadow=0.1, outline=0.5, ow=0.003)
    hd(cv, 0.505, 0.385, 0.064, sk, d=0, expr='surprise', hair='short', hairc='#3a2a1a', look=(-0.6, 1), blush=0.2)
    motion(cv, [[(0.43, 0.33), (0.41, 0.31)], [(0.58, 0.33), (0.6, 0.31)], [(0.505, 0.29), (0.505, 0.265)]], '#ffffff', 0.005, 0.85)
    return fin(cv)


# ============================================================== 14. PIGEONS IN THE HORN
def pigeon(cv, x, y, s, d=1, up=True, ang=0.0):
    """Indignant pigeon in flight, wings up (or down), facing d; ang tilts the whole bird (degrees clockwise)."""
    T = lambda pts: tfm(pts, x, y, s, ang * d, d)
    col, dk = '#8e9aac', '#5a6476'
    wing_far = poly(cr(T([(0.05, -0.05), (-0.1, -0.5), (-0.4, -0.75), (-0.25, -0.4), (-0.15, -0.05)] if up else
                         [(0.05, 0.0), (-0.1, 0.4), (-0.4, 0.65), (-0.3, 0.3), (-0.15, 0.02)]), 4, True))
    cv.shape(wing_far, darken(col, 0.25), bevel=s * 0.05, gloss=0.2, shadow=0.2, outline=0.55, ow=0.004)
    tail = poly(T([(-0.3, 0.0), (-0.62, -0.12), (-0.66, 0.1), (-0.3, 0.08)]))
    cv.shape(tail, dk, bevel=s * 0.03, gloss=0.2, shadow=0.2, outline=0.55, ow=0.004)
    bodym = union(poly(cr(T([(-0.36, 0.02), (-0.1, -0.12), (0.22, -0.12), (0.36, -0.02), (0.22, 0.12), (-0.1, 0.12)]), 4, True)),
                  ell(*T([(0.36, -0.12)])[0], s * 0.12))
    cv.shape(bodym, col, bevel=s * 0.08, gloss=0.3, shadow=0.3, outline=0.55, ow=0.005)
    neck = poly(cr(T([(0.2, -0.12), (0.34, -0.2), (0.4, -0.05), (0.26, 0.02)]), 3, True)) * bodym
    cv.over('#5aa070', neck * 0.75)
    cv.add('#c070d0', neck * hmask(*(sorted([T([(0.25, 0)])[0][0], T([(0.4, 0)])[0][0]]))) * 0.25)
    bk = poly(T([(0.46, -0.15), (0.6, -0.11), (0.46, -0.08)]))
    cv.shape(bk, '#e8d8b8', bevel=0.002, gloss=0.4, shadow=0, outline=0.55, ow=0.003)
    cv.over(MOUTH, poly(T([(0.47, -0.115), (0.56, -0.105), (0.47, -0.095)])))
    ex, ey = T([(0.38, -0.16)])[0]
    cv.over('#f08a2a', ell(ex, ey, s * 0.045))
    cv.over(INK, ell(ex, ey, s * 0.024))
    cv.over(INK, line(T([(0.3, -0.24), (0.44, -0.19)]), max(0.003, s * 0.025)))
    wing = poly(cr(T([(0.12, -0.04), (0.0, -0.55), (-0.2, -0.95), (-0.08, -0.85), (0.12, -0.5), (0.25, -0.05)] if up else
                     [(0.12, 0.02), (0.0, 0.5), (-0.25, 0.85), (-0.05, 0.8), (0.15, 0.45), (0.25, 0.04)]), 4, True))
    cv.shape(wing, col, bevel=s * 0.06, gloss=0.25, shadow=0.3, outline=0.55, ow=0.005)
    cv.over(dk, lines([T([(0.0, -0.3), (0.12, -0.25)]), T([(-0.05, -0.42), (0.08, -0.38)])] if up else [T([(0.0, 0.3), (0.12, 0.25)]), T([(-0.05, 0.42), (0.08, 0.38)])], max(0.003, s * 0.03)) * wing)
    cv.shape(union(*[line(T([(0.05, 0.1), (0.1, 0.2)]), s * 0.03), line(T([(-0.02, 0.1), (0.02, 0.2)]), s * 0.03)]), '#e07a7a', bevel=0.002, shadow=0, outline=0.5, ow=0.003)


@reg
def hz_qa_pigeons_in_the_horn():
    cv = Canvas(4114)
    cv.fill(vgrad('#3484dc', '#d0eafa', 0.0, 0.7))
    rr = np.sqrt((XN - 0.62) ** 2 + (YN + 0.15) ** 2)
    cv.add('#ffffff', ((0.5 + 0.5 * np.sin(rr * 70.0)) ** 6) * vmask(0.75, 0.3) * 0.22)
    cv.add('#fff8e0', rmask(0.62, -0.15, 0.6) ** 2 * 0.3)
    # field, tree line, the lab far off
    cv.over('#4a7a44', spoly([(-0.15, 0.71), (0.1, 0.66), (0.25, 0.68), (0.45, 0.65), (0.7, 0.67), (0.9, 0.64), (1.15, 0.66), (1.15, 0.75), (-0.15, 0.75)], 6))
    cv.shape(rect(0.86, 0.6, 0.98, 0.68), '#f0ece4', bevel=0.004, gloss=0.2, shadow=0.15, outline=0.35)
    cv.over('#5a6a7a', rects([(x, 0.62, x + 0.012, 0.64) for x in np.arange(0.875, 0.97, 0.024)]))
    field = band(0.7, 1.1)
    cv.over(vgrad('#86c858', '#3e8a30', 0.7, 1.0), field)
    cv.over('#5a9a40', lines([((x, 0.72 + 0.28 * t), (x + 0.004, 0.71 + 0.28 * t)) for (x, t) in zip(cv.rng.random(80), cv.rng.random(80))], 0.003) * 0.6)
    # the turntable rail and the mount
    cv.shape(ring(0.5, 0.86, 0.42, 0.065, 0.012), '#8a8a8e', bevel=0.003, gloss=0.6, shadow=0.3, outline=0.45)
    cv.shape(lines([((0.22, 0.86), (0.36, 0.66)), ((0.5, 0.92), (0.5, 0.62)), ((0.78, 0.86), (0.66, 0.56)), ((0.22, 0.86), (0.78, 0.86))], 0.014),
             '#7a8088', bevel=0.004, gloss=0.4, shadow=0.35, outline=0.5)
    cv.shape(ells([(x, y, 0.016, 0.012) for (x, y) in ((0.22, 0.865), (0.5, 0.925), (0.78, 0.865))]), '#3a3a3e', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.5)
    # the giant horn: square mouth facing left, tapering to the cabin on the right
    TL, TR, BR, BL = (0.05, 0.1), (0.5, 0.17), (0.5, 0.71), (0.05, 0.77)
    side = poly([TR, (0.84, 0.36), (0.84, 0.52), BR])
    cv.shape(side, vgrad('#e8eef4', '#8a96a4', 0.17, 0.71), bevel=0.02, gloss=0.6, shadow=0.45)
    cv.mul(side * lines([((x, 0.17 + (x - 0.5) * 0.56), (x, 0.71 - (x - 0.5) * 0.56)) for x in np.arange(0.55, 0.84, 0.05)], 0.004), 0.18)
    cv.over('#5a6470', side * ells([(x, 0.17 + (x - 0.5) * 0.56 + 0.014, 0.0025, 0.0025) for x in np.arange(0.52, 0.83, 0.022)]) * 0.7)
    mouth = poly([TL, TR, BR, BL])
    cv.shape(mouth, '#d4dce4', bevel=0.014, gloss=0.6, shadow=0.3, outline=0.6)
    iTL, iTR, iBR, iBL = (0.075, 0.13), (0.475, 0.192), (0.475, 0.688), (0.075, 0.742)
    thr = [(0.28, 0.3), (0.34, 0.31), (0.34, 0.38), (0.28, 0.39)]
    for (pts, c) in (([iTL, iTR, thr[1], thr[0]], '#6a7484'), ([iTL, thr[0], thr[3], iBL], '#454e5c'), ([iBL, thr[3], thr[2], iBR], '#2c323c'),
                     ([iTR, iBR, thr[2], thr[1]], '#20242c')):
        cv.over(c, poly(pts))
    inner = poly([iTL, iTR, iBR, iBL])
    cv.mul(inner * np.clip(1 - np.sqrt((XN - 0.31) ** 2 + (YN - 0.345) ** 2) / 0.38, 0, 1) ** 1.1, 0.92)
    cv.over('#e8eef4', np.clip(edge_m(inner, 7) * 1.3, 0, 1) * 0.5)
    seams = []
    for t in (0.25, 0.5, 0.75):
        q = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for (a, b) in ((iTL, thr[0]), (iTR, thr[1]), (iBR, thr[2]), (iBL, thr[3]))]
        seams.append(q + [q[0]])
    cv.mul(lines([[p] for p in []] + [s_[i:i + 2] for s_ in seams for i in range(4)], 0.003) * inner, 0.35)
    cv.over('#06080c', poly(thr))
    cv.over('#f4f4f0', ells([(0.16, 0.72, 0.01, 0.004), (0.21, 0.715, 0.007, 0.003), (0.3, 0.705, 0.006, 0.003)]) * inner)
    cv.shape(rect(0.8, 0.3, 0.97, 0.6), '#d8d4c8', bevel=0.01, gloss=0.3, shadow=0.4)
    cv.shape(poly([(0.79, 0.3), (0.885, 0.25), (0.98, 0.3)]), '#8a5040', bevel=0.008, gloss=0.3, shadow=0.3)
    cv.shape(rect(0.86, 0.46, 0.91, 0.6), '#5a6a7a', bevel=0.004, gloss=0.3, shadow=0, outline=0.45)
    cv.shape(rect(0.82, 0.36, 0.86, 0.4), '#9ac8e8', bevel=0.003, gloss=0.6, shadow=0, outline=0.45)
    # the two astronomers with broom and bucket
    sk1, sk2 = '#eabd98', '#c8946a'
    a1 = body(cv, (0.2, 0.55), (0.21, 0.73), 0.44, d=1, arms=([(0.15, 0.58), (0.13, 0.51)], [(0.27, 0.52), (0.235, 0.4)]),
              legs=([(0.19, 0.84), (0.17, 0.94)], [(0.23, 0.84), (0.25, 0.94)]), cloth='#f6f6f2', skin=sk1, sleeve=0.3,
              legc='#2a2e3a', shoe='#1a1a1c', head=(0.2, 0.49))
    cv.shape(poly([(0.195, 0.555), (0.208, 0.555), (0.212, 0.66), (0.2, 0.67), (0.19, 0.66)]), '#2a2e44', bevel=0.003, gloss=0.3, shadow=0, outline=0.4)
    cv.shape(line([(0.09, 0.56), (0.3, 0.3)], 0.011), '#c89a5a', bevel=0.003, gloss=0.3, shadow=0.3, outline=0.5)
    brm = poly([(0.29, 0.31), (0.31, 0.23), (0.37, 0.21), (0.33, 0.33)])
    cv.shape(brm, '#d8b860', bevel=0.006, gloss=0.2, shadow=0.3, outline=0.5)
    cv.mul(brm * lines([((0.3, 0.3), (0.33, 0.22)), ((0.31, 0.31), (0.35, 0.22))], 0.003), 0.3)
    cv.shape(union(ell(0.13, 0.51, 0.014), ell(0.235, 0.4, 0.014)), sk1, bevel=0.004, gloss=0.25, shadow=0, outline=0.5, ow=0.004)
    hd(cv, 0.2, 0.486, 0.05, sk1, d=1, expr='surprise', hair='short', hairc='#2a1a10', look=(0.3, -1), tilt=-10)
    glasses(cv, 0.2, 0.486, 0.05, d=1, tilt=-10, kind='horn')
    a2 = body(cv, (0.38, 0.565), (0.39, 0.745), 0.44, d=-1, arms=([(0.44, 0.63), (0.45, 0.7)], [(0.33, 0.62), (0.33, 0.68)]),
              legs=([(0.41, 0.85), (0.43, 0.95)], [(0.37, 0.85), (0.36, 0.95)]), cloth='#eef2f6', skin=sk2, sleeve=0.3,
              legc='#3a3e4a', shoe='#1a1a1c', head=(0.38, 0.505), back_dark=0.1)
    cv.shape(poly([(0.375, 0.57), (0.388, 0.57), (0.392, 0.68), (0.38, 0.69), (0.37, 0.68)]), '#7a2a2a', bevel=0.003, gloss=0.3, shadow=0, outline=0.4)
    bu = poly([(0.3, 0.69), (0.36, 0.69), (0.355, 0.75), (0.305, 0.75)])
    cv.shape(bu, '#8a9aa8', bevel=0.006, gloss=0.6, shadow=0.35, outline=0.5)
    cv.shape(line(arcpts(0.33, 0.69, 0.03, 0.03, 180, 360, 10), 0.004), '#5a6470', bevel=0.001, shadow=0, outline=0.4, ow=0.003)
    cv.shape(ell(0.33, 0.68, 0.014), sk2, bevel=0.004, gloss=0.25, shadow=0, outline=0.5, ow=0.004)
    hd(cv, 0.38, 0.502, 0.05, sk2, d=-1, expr='stare', hair='short', hairc='#1a120c', look=(0.6, -1), tilt=10)
    # the two indignant pigeons flapping out past them
    feathers = [poly(tfm([(-1, 0), (0, -0.35), (1, 0), (0, 0.35)], x, y, 0.016, a)) for (x, y, a) in ((0.16, 0.18, 30), (0.5, 0.42, -20), (0.08, 0.36, 70), (0.56, 0.12, 10))]
    cv.shape(union(*feathers), '#dfe6ee', bevel=0.002, gloss=0.3, shadow=0.15, outline=0.45, ow=0.003)
    pigeon(cv, 0.24, 0.27, 0.17, d=-1, up=True, ang=-12)
    pigeon(cv, 0.46, 0.3, 0.14, d=1, up=False, ang=-25)
    motion(cv, [[(0.33, 0.31), (0.37, 0.33)], [(0.32, 0.26), (0.36, 0.27)], [(0.36, 0.34), (0.39, 0.36)]], '#ffffff', 0.004, 0.7)
    return fin(cv)


# ============================================================== 15. GLOWING MOSS
def moss(cv, m, dens, rng, col='#7dffa0', body_c='#2a9a50', glow=0.5):
    """Luminous moss over mask m; dens = coverage (scalar or array 0..1)."""
    n = noise(rng, 30, 3)
    n2 = noise(rng, 150, 1)
    cover = np.clip((n - (1 - dens)) * 5, 0, 1) * m
    fur = cover * (0.55 + 0.45 * n2)
    cv.over(body_c, fur * 0.9)
    cv.add(col, fur * 0.55)
    cv.glow(fur, col, 0.025, glow)
    return fur


@reg
def hz_qa_glowing_moss():
    cv = Canvas(4115)
    cv.fill('#060a1a')
    sky = poly([(0.3, -0.1), (0.7, -0.1), (0.64, 0.25), (0.36, 0.25)])
    cv.over(vgrad('#0a1440', '#1a2a66', 0.0, 0.3), sky)
    K.stars(cv, 40, region=lambda x, y: 0.36 < x < 0.64 and y < 0.24)
    cv.add('#e8eeff', ell(0.58, 0.07, 0.022, soft=1.0) * 0.9)
    lw_ = poly([(-0.1, -0.1), (0.36, 0.25), (0.36, 0.66), (-0.1, 1.1)])
    rw_ = poly([(1.1, -0.1), (0.64, 0.25), (0.64, 0.66), (1.1, 1.1)])
    far = rect(0.36, 0.25, 0.64, 0.66)
    fl = poly([(-0.1, 1.1), (0.36, 0.66), (0.64, 0.66), (1.1, 1.1)])
    cv.over('#1a2034', lw_)
    cv.over('#161c2e', rw_)
    cv.over('#20283c', far)
    cv.over(vgrad('#1a2030', '#2a3044', 0.66, 1.0), fl)
    # stone courses in perspective
    cl = []
    for k in range(1, 9):
        t = k / 9.0
        cl.append(((-0.1, -0.1 + 1.2 * t), (0.36, 0.25 + 0.41 * t)))
        cl.append(((1.1, -0.1 + 1.2 * t), (0.64, 0.25 + 0.41 * t)))
    cv.mul(lines(cl, 0.004) * union(lw_, rw_), 0.4)
    # the archway at the far end, and two doors
    arch = union(rect(0.43, 0.42, 0.57, 0.66), ell(0.5, 0.42, 0.07, 0.07))
    cv.over('#0a0e18', arch)
    cv.over('#1e2a40', rect(0.47, 0.5, 0.53, 0.66) * 0.6)
    doorL = poly([(0.12, 0.42), (0.24, 0.47), (0.24, 0.8), (0.12, 0.86)])
    doorR = poly([(0.88, 0.4), (0.78, 0.45), (0.78, 0.76), (0.88, 0.82)])
    cv.over('#0c0f1a', union(doorL, doorR))
    cv.over('#ffb860', poly([(0.15, 0.2), (0.21, 0.23), (0.21, 0.3), (0.15, 0.28)]) * 0.75)
    cv.glow(poly([(0.15, 0.2), (0.21, 0.23), (0.21, 0.3), (0.15, 0.28)]), '#ffa040', 0.03, 0.4)
    # steps
    steps = Z()
    for (y0, y1, x0, x1) in ((0.7, 0.72, 0.33, 0.67), (0.75, 0.775, 0.29, 0.71), (0.81, 0.84, 0.24, 0.76)):
        st = poly([(x0, y0), (x1, y0), (x1 + 0.02, y1), (x0 - 0.02, y1)])
        cv.over('#2a3248', st)
        steps = union(steps, line([(x0 - 0.02, y1), (x1 + 0.02, y1)], 0.008))
    # the glowing moss: thick at the foot of the walls, on every step edge, round the arch and the doors
    dens = np.clip(0.42 + 0.45 * (YN - 0.3), 0.3, 0.85)
    edges = union(line([(-0.1, 1.1), (0.36, 0.66), (0.64, 0.66), (1.1, 1.1)], 0.05), ring(0.5, 0.42, 0.075, 0.075, 0.03),
                  line([(0.425, 0.66), (0.425, 0.42)], 0.025), line([(0.575, 0.66), (0.575, 0.42)], 0.025), steps * 2.0,
                  edge_m(doorL, 13), edge_m(doorR, 13), line([(0.36, 0.25), (0.36, 0.66)], 0.03), line([(0.64, 0.25), (0.64, 0.66)], 0.03))
    walls = union(lw_, rw_, far * (1 - arch))
    moss(cv, walls, dens, cv.rng, glow=0.45)
    moss(cv, np.clip(edges, 0, 1), 0.95, cv.rng, glow=0.6)
    cv.add('#40ff80', fl * vmask(0.66, 1.0) * 0.08)
    # the couple strolling hand in hand, faces lit green
    lit = ('#7dffa0', 0, 1, 0.45)
    m1 = body(cv, (0.43, 0.6), (0.43, 0.75), 0.4, d=1, arms=([(0.4, 0.68), (0.39, 0.74)], [(0.46, 0.68), (0.5, 0.72)]),
              legs=([(0.42, 0.83), (0.41, 0.9)], [(0.44, 0.83), (0.45, 0.9)]), cloth='#2a3a5c', skin='#e0b090', sleeve=0.9,
              legc='#1e2434', shoe='#141414', head=(0.435, 0.545))
    rim(cv, m1['mask'], '#7dffa0', 0, 1, 0.6, 0.007)
    hd(cv, 0.437, 0.542, 0.042, '#e0b090', d=1, expr='bliss', hair='short', hairc='#2a1a10', lit=lit)
    m2 = body(cv, (0.575, 0.615), (0.575, 0.755), 0.38, d=-1, arms=([(0.6, 0.69), (0.605, 0.74)], [(0.545, 0.69), (0.505, 0.72)]),
              legs=([(0.585, 0.83), (0.59, 0.9)], [(0.565, 0.83), (0.56, 0.9)]), cloth='#a85a7a', skin='#f0c4a4', sleeve=0.9,
              robe=[(0.54, 0.72), (0.61, 0.72), (0.63, 0.83), (0.52, 0.83)], shoe='#3a1a24', head=(0.574, 0.56))
    rim(cv, m2['mask'], '#7dffa0', 0, 1, 0.6, 0.007)
    hd(cv, 0.574, 0.558, 0.04, '#f0c4a4', d=-1, expr='wonder', hair='long', hairc='#5a2416', lit=lit, look=(-0.3, -1))
    cv.shape(ell(0.503, 0.722, 0.013), '#e8b898', bevel=0.004, gloss=0.25, shadow=0, outline=0.5, ow=0.004)
    sparkles(cv, 18, 0.05, 0.4, 0.95, 0.98, '#b0ffc8', 0.002, 0.005, a=0.9, glow=0.5)
    # the street lamp, switched off, and the puzzled worker with his blinking sensor
    cv.shape(union(rect(0.905, 0.2, 0.92, 1.0), rect(0.885, 0.96, 0.94, 1.0)), '#1a1e26', bevel=0.004, gloss=0.4, shadow=0.35)
    lamp = union(poly([(0.88, 0.14), (0.945, 0.14), (0.935, 0.21), (0.89, 0.21)]), poly([(0.875, 0.14), (0.9125, 0.11), (0.95, 0.14)]))
    cv.shape(lamp, '#22262e', bevel=0.005, gloss=0.4, shadow=0.3)
    cv.over('#3a4252', poly([(0.89, 0.15), (0.935, 0.15), (0.928, 0.2), (0.896, 0.2)]))
    rim(cv, lamp, '#7dffa0', 0, 1, 0.5, 0.006)
    wsk = '#c8906a'
    wb = body(cv, (0.77, 0.5), (0.77, 0.73), 0.64, d=-1, arms=([(0.86, 0.44), (0.8, 0.375)], [(0.73, 0.6), (0.69, 0.56)]),
              legs=([(0.785, 0.86), (0.79, 0.99)], [(0.755, 0.86), (0.75, 0.99)]), cloth='#e0741e', skin=wsk, sleeve=0.9,
              legc='#d06a1a', shoe='#2a2018', head=(0.77, 0.43))
    cv.over('#e8f0f0', wb['mask'] * (band(0.62, 0.635) + band(0.9, 0.915)) * 0.85)
    rim(cv, wb['mask'], '#7dffa0', -1, 0.4, 0.5, 0.007)
    hd(cv, 0.768, 0.428, 0.06, wsk, d=-1, expr='puzzled', hair='short', hairc='#2a1a10', hat='hardhat', hatc='#f0c020', lit=('#7dffa0', -1, 0.5, 0.35))
    cv.shape(ell(0.8, 0.375, 0.02), wsk, bevel=0.006, gloss=0.25, shadow=0.1, outline=0.5, ow=0.004)
    bx_ = rrect(0.655, 0.53, 0.705, 0.565, 0.006)
    cv.shape(bx_, '#8a929c', bevel=0.006, gloss=0.5, shadow=0.3, outline=0.5)
    cv.glow(ell(0.67, 0.542, 0.006), '#ff3030', 0.03, 1.0)
    cv.over('#ff6050', ell(0.67, 0.542, 0.006))
    cv.add('#ff8070', star(0.67, 0.542, 0.022, 4, 0.2) * 0.7)
    cv.shape(ell(0.69, 0.56, 0.018), wsk, bevel=0.005, gloss=0.25, shadow=0, outline=0.5, ow=0.004)
    return fin(cv, vig=0.35)


# ============================================================== 16. ACCIDENTAL LENS
@reg
def hz_qa_accidental_lens():
    cv = Canvas(4116)
    cv.fill(vgrad('#02030a', '#080b1c', 0.0, 1.0))
    dd_ = (YN - 0.55) + (XN - 0.5) * 0.55
    nb = np.clip(1 - np.abs(dd_) / 0.2, 0, 1)
    cv.add('#7a3aa8', nb * np.clip(noise(cv.rng, 3, 4) - 0.3, 0, 1) * 0.55)
    cv.add('#2a7ad0', nb * np.clip(noise(cv.rng, 5, 3) - 0.45, 0, 1) * 0.6)
    K.stars(cv, 150)
    for (x, y, r_) in ((0.62, 0.3, 0.006), (0.7, 0.6, 0.007), (0.46, 0.66, 0.005), (0.56, 0.42, 0.005), (0.42, 0.36, 0.004), (0.88, 0.5, 0.005)):
        cv.add('#ffffff', ell(x, y, r_, soft=1.0))
        cv.add('#cfe0ff', lines([((x - r_ * 4, y), (x + r_ * 4, y)), ((x, y - r_ * 4), (x, y + r_ * 4))], 0.002, soft=1.0) * 0.6)
    # the sun, upper left
    cv.add('#fff4d8', rmask(0.08, 0.08, 0.55) ** 3 * 0.8)
    cv.glow(ell(0.08, 0.08, 0.04), '#fff8e8', 0.06, 1.0)
    cv.over('#ffffff', ell(0.08, 0.08, 0.035, soft=1.5))
    # the focusing mirror array, receding behind the sphere (bottom left)
    for row in range(4):
        for k in range(7):
            t = k / 6.0
            x = -0.02 + t * 0.62 + row * 0.03
            y = 0.97 - t * 0.36 - row * 0.085
            sz = 0.075 * (1 - 0.5 * t) * (1 - 0.12 * row)
            pm = poly([(x - sz, y), (x + sz * 0.5, y - sz * 0.7), (x + sz * 1.2, y - sz * 0.25), (x - sz * 0.3, y + sz * 0.45)])
            cv.shape(pm, agrad('#f4f8ff', '#7a8cb0', 40), bevel=0.004, gloss=0.8, shadow=0.15, outline=0.5, ow=0.004)
            cv.add('#ffffff', pm * np.clip(1 - np.abs((XN - x) - (YN - y) * 0.6) / (sz * 0.25), 0, 1) * 0.4)
    cv.shape(line([(-0.05, 1.0), (0.58, 0.6)], 0.008), '#5a6070', bevel=0.002, gloss=0.4, shadow=0.2, outline=0.5)
    # the station with its telescope dome (upper right)
    cv.shape(line([(0.76, 0.2), (0.98, 0.12)], 0.01), '#7a8290', bevel=0.003, gloss=0.4, shadow=0.2, outline=0.5)
    cv.shape(rrect(0.8, 0.12, 0.92, 0.18, 0.02), '#d8dce2', bevel=0.012, gloss=0.5, shadow=0.3)
    dome = ell(0.86, 0.12, 0.045, 0.045) * band(-1, 0.125)
    cv.shape(dome, '#f2f4f6', bevel=0.012, gloss=0.6, shadow=0.2)
    cv.over('#2a3040', rect(0.85, 0.075, 0.866, 0.124) * dome)
    for x0 in (0.7, 0.93):
        cv.shape(rect(x0, 0.13, x0 + 0.06, 0.2), '#2a4a9a', bevel=0.004, gloss=0.6, shadow=0.2, outline=0.5)
        cv.mul(lines([((x0 + 0.02, 0.13), (x0 + 0.02, 0.2)), ((x0 + 0.04, 0.13), (x0 + 0.04, 0.2))], 0.002), 0.4)
    # ---- the flawless glass sphere: refract (invert and magnify) what lies behind it
    bg = cv.img.copy()
    cx, cy, r = 0.56, 0.5, 0.27
    dx, dy = XN - cx, YN - cy
    rho = np.sqrt(dx * dx + dy * dy) / r
    k = 0.4 + 0.55 * np.clip(rho, 0, 1) ** 2
    px = _P.X0 + (cx - dx * k) * (U - 1)
    py = (cy - dy * k) * (U - 1)
    ref = np.stack([ndi.map_coordinates(bg[..., c], [py, px], order=1, mode='nearest') for c in range(3)], -1)
    sm = ell(cx, cy, r, soft=1.0)
    ref = np.clip(ref * 1.1 + 0.025, 0, 1)
    cv.img = cv.img * (1 - sm[..., None]) + ref * sm[..., None]
    cv.add('#bcd8ff', sm * np.clip((rho - 0.8) / 0.2, 0, 1) ** 2 * 0.6)
    ang = np.arctan2(dy, dx)
    side = np.clip(np.cos(ang - math.radians(40)), 0, 1)
    fr = np.clip(1 - np.abs(rho - 0.93) / 0.06, 0, 1) * side * sm
    cv.add(hsv_rgb((rho - 0.87) / 0.12 * 0.8), fr * 0.75)
    cv.over('#ffffff', ellp(cx - r * 0.42, cy - r * 0.45, r * 0.17, r * 0.08, -42, soft=2.0) * 0.9)
    cv.add('#ffffff', ell(cx - r * 0.6, cy - r * 0.25, r * 0.04, soft=1.5) * 0.8)
    cv.glow(ell(cx + r * 0.5, cy + r * 0.5, r * 0.05), '#fff8e0', 0.05, 0.9)
    cv.add('#ffffff', ell(cx + r * 0.5, cy + r * 0.5, r * 0.03, soft=1.5))
    cv.over('#e8f2ff', np.clip(edge_m(sm, 5) * 1.2, 0, 1) * 0.7)
    # the astronauts measuring it, one pressing a glove against the glass in awe
    lit = ('#fff4e0', -0.7, -0.7, 0.55)
    astro(cv, (0.2, 0.37), (0.13, 0.5), 0.3, d=1, arms=([(0.22, 0.43), (0.27, 0.43)], [(0.27, 0.36), (0.315, 0.38)]),
          legs=([(0.08, 0.58), (0.03, 0.62)], [(0.12, 0.6), (0.1, 0.67)]), lit=lit)
    astro(cv, (0.84, 0.74), (0.9, 0.86), 0.26, d=-1, arms=([(0.86, 0.8), (0.84, 0.84)], [(0.78, 0.76), (0.74, 0.74)]),
          legs=([(0.95, 0.92), (0.98, 0.96)], [(0.92, 0.93), (0.9, 0.98)]), lit=lit)
    cv.shape(rect(0.715, 0.73, 0.75, 0.755), '#3a3e48', bevel=0.003, gloss=0.5, shadow=0.2, outline=0.5)
    cv.add('#ff5050', line([(0.715, 0.742), (0.66, 0.7)], 0.003) * 0.9)
    cv.glow(ell(0.66, 0.7, 0.004), '#ff4040', 0.01, 0.9)
    astro(cv, (0.62, 0.17), (0.7, 0.1), 0.22, d=-1, arms=([(0.6, 0.12), (0.57, 0.1)], [(0.58, 0.2), (0.55, 0.23)]),
          legs=([(0.76, 0.06), (0.8, 0.07)], [(0.75, 0.12), (0.8, 0.13)]), lit=lit)
    cv.shape(rrect(0.53, 0.22, 0.56, 0.245, 0.004), '#3a4a5a', bevel=0.003, gloss=0.5, shadow=0.2, outline=0.5)
    cv.add('#60d0ff', rect(0.535, 0.225, 0.555, 0.24) * 0.8)
    return fin(cv, vig=0.4)


if __name__ == '__main__':
    import time
    here = os.path.dirname(os.path.abspath(__file__))
    for k in (sys.argv[1:] or sorted(ICONS)):
        t0 = time.time()
        ICONS[k]().render().convert('RGB').save(os.path.join(here, 'out', 'qa_prev_%s.png' % k))
        print(k, '%.1fs' % (time.time() - t0))
