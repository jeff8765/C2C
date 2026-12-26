"""Horizons round 4 "Curiosities" - random-event pictures (256 px, `event` mode) for batch QH: hoaxes, manias and
bloodless wars.  Each picture tells one joke at a glance: the sheepish copper merchant under a shelf of complaints,
the emperor crowned beside his overturned chariot, soldiers filling their helmets with seashells, a pig trotting into
the potato patch between two glaring armies, spaghetti hanging from the trees ...

People are cartoon figures drawn by `toon()` (big head, readable face); `noggin()` draws a head with headwear and
`face()` one of the expressions in EXPR (grin, laugh, giggle, sheepish, worried, stern, frown, glare, shock, amazed,
smug, proud, bored, sleep, tight, puzzled, innocent, grim, weary, cheer, incredulous ...).  No text or numerals
anywhere: writing is drawn as rows of tiny wedges or abstract squiggles.

Render:  PAINT_MODE=event python build_art.py render <ids>
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_people as KP

ICONS = {}


# ============================================================== mask helpers (as in icons_r2_ev)
def rects(rs, soft=0.6):
    im, d = _P._new()
    for (x0, y0, x1, y1) in rs:
        d.rectangle([_P._px(min(x0, x1)), min(y0, y1) * U, _P._px(max(x0, x1)), max(y0, y1) * U], fill=255)
    return _P._arr(im, soft)


def lines(ls, w, soft=0.6):
    im, d = _P._new()
    ww = max(1, int(round(w * U)))
    for seg in ls:
        d.line(_P._p(list(seg)), fill=255, width=ww, joint='curve')
    return _P._arr(im, soft)


def ells(es, soft=0.6):
    im, d = _P._new()
    for (cx, cy, rx, ry) in es:
        d.ellipse([_P._px(cx - rx), (cy - ry) * U, _P._px(cx + rx), (cy + ry) * U], fill=255)
    return _P._arr(im, soft)


def polys(ps, soft=0.6):
    im, d = _P._new()
    for pts in ps:
        d.polygon(_P._p(pts), fill=255)
    return _P._arr(im, soft)


def hmask(x0, x1):
    return np.clip((XN - x0) / (x1 - x0), 0, 1)


def vmask(y0, y1):
    return np.clip((YN - y0) / (y1 - y0), 0, 1)


def rmask(cx, cy, r):
    return np.clip(1 - np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2) / r, 0, 1)


def rim(cv, m, col, lx, ly, a=0.6, w=0.006):
    """Light the edge of mask m that faces direction (lx, ly)."""
    cv.add(col, np.clip(sub(m, shift(m, -lx * w, -ly * w)), 0, 1) * a)


def bez(p0, p1, p2, n=24):
    out = []
    for i in range(n + 1):
        t = i / float(n)
        out.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                    (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]))
    return out


def ribbon(pts, w0, w1, soft=0.8):
    """Polygon of a band along pts whose width runs from w0 to w1."""
    L, R_ = [], []
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        a, b = pts[min(i + 1, n - 1)], pts[max(i - 1, 0)]
        dx, dy = a[0] - b[0], a[1] - b[1]
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        w = (w0 + (w1 - w0) * i / float(n - 1)) / 2
        L.append((x + nx * w, y + ny * w))
        R_.append((x - nx * w, y - ny * w))
    return poly(L + R_[::-1], soft)


def sag(x0, y0, x1, y1, s, n=18):
    return [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n + s * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)]


def sparkles(cv, n, x0, y0, x1, y1, col='#ffffff', rmin=0.002, rmax=0.006, a=1.0, glow=0.5):
    es = []
    for _ in range(n):
        r = rmin + (rmax - rmin) * cv.rng.random() ** 2
        es.append((x0 + (x1 - x0) * cv.rng.random(), y0 + (y1 - y0) * cv.rng.random(), r, r))
    m = ells(es, soft=1.0)
    if glow:
        cv.glow(m, col, 0.01, glow)
    cv.add(col, m * a)


def S(cv, m, col, bv=0.008, sh=0.25, ol=0.5, ow=0.006, gl=0.2, depth=1.0, grad=0.18):
    """Lit shape with the usual thin figure outline."""
    cv.shape(m, col, bevel=bv, depth=depth, gloss=gl, shadow=sh, outline=ol, ow=ow, grad=grad)


def back_of(hx, r, d, k=0.2):
    """Soft half-plane mask behind a head that faces d (the side away from the face)."""
    if not d:
        return np.zeros_like(XN)
    return np.clip((-(XN - hx) * d - r * k) / (r * 0.12) + 0.5, 0, 1)


def wavy(x0, x1, y, amp, n, k=4):
    return [(x0 + (x1 - x0) * i / float(n * k), y + amp * math.sin(i * math.pi / k * 2)) for i in range(n * k + 1)]


def scribble(rng, x0, y0, x1, y1, rows=3, amp=None, seg=0.012):
    """Abstract handwriting: rows of wiggly strokes with gaps (reads as writing, never as letters)."""
    out = []
    h = (y1 - y0) / max(1, rows)
    amp = amp or h * 0.22
    for r_ in range(rows):
        y = y0 + h * (r_ + 0.5)
        x = x0 + rng.random() * seg
        while x < x1 - seg:
            L = seg * (2 + rng.integers(0, 4))
            x2 = min(x1, x + L)
            n = max(3, int((x2 - x) / (seg * 0.35)))
            pts = [(x + (x2 - x) * i / float(n), y + amp * math.sin(i * 2.2 + rng.random()) * (0.6 + 0.4 * rng.random())) for i in range(n + 1)]
            out.append(pts)
            x = x2 + seg * (0.7 + rng.random())
    return out


# ============================================================== cartoon people
SKIN = ('#f2cba6', '#e2ad86', '#cc9068', '#ad7048', '#8c5536', '#6c4028')
INK = '#2a160e'


def rp(p, c, a):
    """Rotate point p about c by a degrees counter-clockwise on screen."""
    if not a:
        return p
    r = math.radians(a)
    ca, sa = math.cos(r), math.sin(r)
    dx, dy = p[0] - c[0], p[1] - c[1]
    return (c[0] + dx * ca + dy * sa, c[1] - dx * sa + dy * ca)


def chain(p0, segs, s, d):
    """Limb points from p0: segs = [(angle, length)], angle 0 = down, 90 = forward (toward d), 180 = up."""
    pts = [p0]
    p = p0
    for (a, L) in segs:
        r = math.radians(a)
        p = (p[0] + d * math.sin(r) * s * L, p[1] + math.cos(r) * s * L)
        pts.append(p)
    return pts


def ik(p0, t, L1, L2, bend='d', d=1):
    """Two-segment limb from p0 reaching for t.  bend picks the elbow / knee side: d(own), u(p), f(orward), b(ack)."""
    dx, dy = t[0] - p0[0], t[1] - p0[1]
    D = math.hypot(dx, dy)
    Dc = max(1e-6, min(D, (L1 + L2) * 0.995))
    ux, uy = dx / max(D, 1e-9), dy / max(D, 1e-9)
    ca = (L1 * L1 + Dc * Dc - L2 * L2) / (2 * L1 * Dc)
    ca = max(-1.0, min(1.0, ca))
    h = math.sqrt(1 - ca * ca) * L1
    px, py = p0[0] + ux * L1 * ca, p0[1] + uy * L1 * ca
    e1 = (px - uy * h, py + ux * h)
    e2 = (px + uy * h, py - ux * h)
    dd = d if d else 1
    key = {'d': lambda e: e[1], 'u': lambda e: -e[1], 'f': lambda e: dd * e[0], 'b': lambda e: -dd * e[0],
           'l': lambda e: -e[0], 'r': lambda e: e[0]}[bend]
    e = e1 if key(e1) >= key(e2) else e2
    return [p0, e, (p0[0] + ux * Dc, p0[1] + uy * Dc)]


def limb(p0, spec, s, d, kind):
    """spec: angle | (upper, lower) angles | ('@', x, y[, bend]) target."""
    if spec is None:
        return None
    L1, L2 = (0.175, 0.165) if kind == 'arm' else (0.205, 0.2)
    if isinstance(spec, tuple) and spec and spec[0] == '@':
        bend = spec[3] if len(spec) > 3 else ('d' if kind == 'arm' else 'f')
        return ik(p0, (spec[1], spec[2]), L1 * s, L2 * s, bend, d)
    dd = d if d else 1
    if isinstance(spec, tuple):
        return chain(p0, [(spec[0], L1), (spec[1], L2)], s, dd)
    return chain(p0, [(spec, L1 + L2 - 0.005)], s, dd)


class Fig(object):
    pass


def geo(x, base, s, d=1, lean=0.0, sit=None, hr=0.115):
    """Hip, rotation and head position of a toon (so a scene can aim hands at a head before drawing)."""
    if sit == 'stool':
        hip = (x, base - 0.215 * s)
    elif sit == 'cross':
        hip = (x, base - 0.075 * s)
    else:
        hip = (x, base - 0.40 * s)
    la = -d * lean if d else 0.0
    hc = rp((x + d * 0.012 * s, hip[1] - 0.465 * s), hip, la)
    return hip, la, (hc[0], hc[1], hr * s)


def toon(cv, x, base, s, body, skin=SKIN[1], d=1, arm=0, arm2=0, leg=0, leg2=0, lean=0.0, girth=1.0, slim=1.0,
         robe=None, robec=None, waist=False, legc=None, shoe='#3a2618', hat='hair', hatc='#3a2416', beard=None,
         beardc=None, expr='neutral', look=0, sit=None, sh=0.25, ol=0.55, lit=None, hands=True, hr=0.115,
         armc=None, sleeve=True, belt=None, fringe=False, bare_legs=False, cape=None, glow=None, hair=None, apron=None):
    """Cartoon person standing on `base` (feet), height about s, facing d (1 right, -1 left, 0 front).
    arm / arm2 (front / back arm) and leg / leg2: angle, (upper, lower) angles, or ('@', x, y[, bend]) target.
    lean tilts the upper body forward (degrees).  robe = hem height as a fraction of s (waist=True: skirt / kilt).
    sit = 'stool' (feet on base, hip on a seat) or 'cross' (cross-legged on the ground).
    Returns a Fig with hand, hand2, head (x, y, r), hip and mask."""
    F = Fig()
    dd = d if d else 1
    hip, la, (hx, hy, hrr) = geo(x, base, s, d, lean, sit, hr)
    R = lambda p: rp(p, hip, la)
    hx0, hy0 = hip
    g = girth
    tw, hw = 0.112 * s * g * slim, 0.092 * s * g * slim
    shy = hy0 - 0.30 * s
    sF = R((x + dd * tw * 0.8, shy + 0.04 * s))
    sB = R((x - dd * tw * 0.8, shy + 0.04 * s))
    if not d:
        sF, sB = R((x + tw * 0.8, shy + 0.04 * s)), R((x - tw * 0.8, shy + 0.04 * s))
    armc = armc or (body if sleeve else skin)
    aw = 0.066 * s * slim
    lw = 0.078 * s * slim * (g ** 0.4)
    bv = max(0.004, s * 0.03)
    legc = legc or (skin if bare_legs else darken(body, 0.28))
    allm = []
    # ---- legs
    if sit == 'cross':
        lm = union(ell(x, base - 0.05 * s, 0.25 * s, 0.065 * s), ell(x - 0.17 * s, base - 0.035 * s, 0.08 * s, 0.045 * s),
                   ell(x + 0.17 * s, base - 0.035 * s, 0.08 * s, 0.045 * s))
        S(cv, lm, legc, bv=bv, sh=sh, ol=ol)
        allm.append(lm)
        feet = []
    else:
        if sit == 'stool':
            if d:
                leg = ('@', x + d * 0.25 * s, base, 'u') if leg == 0 else leg
                leg2 = ('@', x + d * 0.19 * s, base, 'u') if leg2 == 0 else leg2
            else:
                leg = ('@', x + 0.07 * s, base) if leg == 0 else leg
                leg2 = ('@', x - 0.07 * s, base) if leg2 == 0 else leg2
        pF = (x + dd * 0.05 * s * g, hy0) if d else (x + 0.05 * s * g, hy0)
        pB = (x - dd * 0.05 * s * g, hy0) if d else (x - 0.05 * s * g, hy0)
        LF, LB = limb(pF, leg, s, d, 'leg'), limb(pB, leg2, s, d, 'leg')
        lm = union(*[line(L, lw) for L in (LB, LF) if L])
        feet = [L[-1] for L in (LB, LF) if L]
        if LB:
            S(cv, KP.limb_m(LB, lw, 1.20, 1.0, 0.80), darken(legc, 0.12), bv=bv, sh=sh, ol=ol)
        if LF:
            S(cv, KP.limb_m(LF, lw, 1.20, 1.0, 0.80), legc, bv=bv, sh=sh, ol=ol)
        allm.append(lm)
        if shoe:
            fm = union(*[KP.shoe_m(fx, fy - 0.020 * s, 0.076 * s, d) for (fx, fy) in feet]) if d else ells([(fx, fy - 0.014 * s, 0.04 * s, 0.03 * s) for (fx, fy) in feet])
            S(cv, fm, shoe if not bare_legs or shoe != '#3a2618' else legc, bv=bv * 0.8, sh=0.15, ol=ol)
            allm.append(fm)
    # ---- back arm
    AB = limb(sB, arm2, s, d, 'arm') if d else limb(sB, arm2, s, -1, 'arm')
    if AB:
        S(cv, KP.limb_m(AB, aw, 1.18, 1.0, 0.82), darken(armc, 0.14), bv=bv, sh=sh * 0.6, ol=ol)
        allm.append(line(AB, aw))
    # ---- cape behind the body
    if cape:
        cm = poly([R((x - tw * 1.1, shy)), R((x + tw * 1.1, shy)), (x + tw * 1.3 - dd * 0.06 * s, base - 0.12 * s),
                   (x - dd * 0.2 * s, base - 0.1 * s)])
        S(cv, cm, cape, bv=bv * 1.5, sh=sh, ol=ol)
        allm.append(cm)
    # ---- neck, torso, belly
    S(cv, line([R((x + dd * 0.01 * s, shy + 0.04 * s)), R((x + dd * 0.012 * s, shy - 0.08 * s))], 0.075 * s), skin, bv=bv, sh=0, ol=ol)
    tm = union(poly([R((x - tw, shy + 0.025 * s)), R((x + tw, shy + 0.025 * s)), R((x + hw, hy0 + 0.035 * s)), R((x - hw, hy0 + 0.035 * s))]),
               ells([R((x - tw * 0.72, shy + 0.045 * s)) + (0.052 * s * g ** 0.5, 0.045 * s),
                     R((x + tw * 0.72, shy + 0.045 * s)) + (0.052 * s * g ** 0.5, 0.045 * s)]))
    if g > 1.1:
        bc = R((x + d * 0.03 * s * g, hy0 - 0.1 * s))
        tm = union(tm, ell(bc[0], bc[1], 0.118 * s * g, 0.15 * s))
    rb = corners = None
    if robe is not None:
        by = base - robe * s
        if waist:
            top_y, ttw = hy0 - 0.07 * s, hw * 1.05
        else:
            top_y, ttw = shy + 0.025 * s, tw
        bw = max(hw * 1.45, tw * 1.08) + 0.03 * s
        if sit == 'stool' and d:
            rb = poly([R((x - dd * ttw, top_y)), R((x + dd * ttw, top_y)), (x + dd * (hw + 0.05 * s), hy0 - 0.05 * s),
                       (x + dd * 0.29 * s, hy0 - 0.045 * s), (x + dd * 0.3 * s, max(by, hy0 + 0.04 * s)), (x - dd * 0.06 * s, max(by, hy0 + 0.04 * s)),
                       (x - dd * hw * 1.25, hy0 + 0.02 * s)])
        elif sit == 'stool':
            rb = poly([R((x - ttw, top_y)), R((x + ttw, top_y)), (x + bw * 1.3, hy0), (x + bw * 1.2, by), (x - bw * 1.2, by), (x - bw * 1.3, hy0)])
        else:
            rb = KP.robe_m([R((x - ttw, top_y)), R((x + ttw, top_y)), (x + bw, by), (x - bw, by)])
            corners = [R((x - ttw, top_y)), R((x + ttw, top_y)), (x + bw, by), (x - bw, by)]
    if rb is not None and (robec is None or (isinstance(robec, str) and isinstance(body, str) and robec == body)):
        tm = union(tm, rb)
        rb_sep = None
    else:
        rb_sep = rb
    S(cv, tm, body, bv=bv * 1.3, sh=sh, ol=ol)
    allm.append(tm)
    if rb_sep is not None:
        S(cv, rb_sep, robec, bv=bv * 1.2, sh=sh * 0.5, ol=ol)
        allm.append(rb_sep)
    if corners and not fringe:
        KP.drape(cv, rb, corners, 0.22)
    if fringe:
        rm = rb if rb is not None else tm
        ys = np.arange(shy + 0.12 * s, base, 0.075 * s)
        tufts = []
        for yy in ys:
            xx = x - 0.4 * s
            while xx < x + 0.4 * s:
                tufts.append(((xx, yy), (xx + 0.006 * s, yy + 0.05 * s)))
                xx += 0.022 * s
        cv.mul(lines(tufts, max(0.0025, 0.008 * s)) * rm, 0.22)
        cv.mul(lines([wavy(x - 0.4 * s, x + 0.4 * s, yy + 0.052 * s, 0.006 * s, 14) for yy in ys], max(0.0025, 0.01 * s)) * rm, 0.35)
    if apron:
        am = poly([R((x - hw * 0.9, hy0 - 0.2 * s)), R((x + hw * 0.9, hy0 - 0.2 * s)), (x + hw * 1.25, base - 0.12 * s), (x - hw * 1.25, base - 0.12 * s)])
        if d:
            am = am * np.clip((d * (XN - x) + hw * 0.6) / 0.004, 0, 1)
        cv.shape(am, apron, bevel=bv, gloss=0.15, shadow=0, outline=0.4, ow=0.005)
    if belt:
        bm = band(hy0 - 0.075 * s, hy0 - 0.035 * s) * (tm if rb is None else union(tm, rb))
        cv.shape(bm, belt, bevel=0.003, gloss=0.3, shadow=0, outline=0.35, ow=0.004)
    # ---- head
    F.head = (hx, hy, hrr)
    noggin(cv, hx, hy, hrr, skin, d, hat, hatc, expr, beard, beardc, look, ol=ol, lit=lit, hair=hair)
    allm.append(ell(hx, hy, hrr * 1.05))
    # ---- front arm on top
    AF = limb(sF, arm, s, d, 'arm') if d else limb(sF, arm, s, 1, 'arm')
    if AF:
        S(cv, KP.limb_m(AF, aw, 1.18, 1.0, 0.82), armc, bv=bv, sh=sh * 0.6, ol=ol)
        allm.append(line(AF, aw))
    F.hand = AF[-1] if AF else None
    F.hand2 = AB[-1] if AB else None
    F.elbow = AF[1] if AF and len(AF) > 2 else None
    if hands:
        es = [(p[0], p[1], 0.04 * s, 0.04 * s) for p in (F.hand, F.hand2) if p is not None]
        if es:
            for q in (AB, AF):
                if q and not (d and q is AB and KP.covered(tm if rb is None else union(tm, rb), q[-1])):
                    KP.palm(cv, q, 0.074 * s, skin, d, shadow=0.1, outline=ol)
    F.hip, F.mask, F.feet, F.sF, F.sB = hip, union(*allm), feet, sF, sB
    F.s, F.d, F.skin = s, d, skin
    if lit is not None:
        rim(cv, F.mask, lit[0], lit[1], lit[2], lit[3], 0.007)
    if glow is not None:
        cv.add(glow[0], F.mask * glow[1])
    return F


def point(cv, hand, d, s, skin, ang=0.0, L=0.07):
    """Index finger sticking out of a hand toward angle ang (0 = forward along d, 90 = up)."""
    r = math.radians(ang)
    tip = (hand[0] + d * math.cos(r) * s * L, hand[1] - math.sin(r) * s * L)
    S(cv, line([hand, tip], 0.022 * s), skin, bv=0.003, sh=0, ol=0.5, ow=0.005)
    return tip


# ---- faces
EXPR = {
    #               eyes      brow  raise  mouth     extras
    'neutral':     ('dot',      0, 0.0,  'line',  ''),
    'smile':       ('dot',      0, 0.0,  'smile', ''),
    'grin':        ('dot',     -6, 0.02, 'grin',  ''),
    'laugh':       ('happy',   18, 0.06, 'laugh', 'blush tears'),
    'giggle':      ('happy',   12, 0.04, 'grin',  'blush'),
    'happy':       ('happy',    0, 0.04, 'smile', 'blush'),
    'cheer':       ('happy',    6, 0.06, 'laugh', ''),
    'sheepish':    ('dot',     30, 0.06, 'wavy',  'blush sweat'),
    'worried':     ('dot',     30, 0.06, 'frown', 'sweat'),
    'stern':       ('dot',    -28, -0.02, 'line', ''),
    'frown':       ('dot',    -22, 0.0,  'frown', ''),
    'glare':       ('lid',    -32, -0.02, 'frown', ''),
    'shock':       ('wide',    14, 0.14, 'O',     ''),
    'amazed':      ('wide',     8, 0.12, 'o',     ''),
    'smug':        ('lid',     -6, 0.02, 'smirk', ''),
    'proud':       ('happy',   -4, 0.06, 'grin',  ''),
    'bored':       ('lid',      6, 0.0,  'line',  ''),
    'sleep':       ('sleep',    0, 0.0,  'o',     ''),
    'tight':       ('squint',  28, 0.05, 'wavy',  'blush tears'),
    'puzzled':     ('dot',      4, 0.02, 'smirk', 'brow1'),
    'innocent':    ('up',      16, 0.1,  'o',     ''),
    'grim':        ('dot',    -26, 0.0,  'line',  ''),
    'weary':       ('lid',     22, 0.0,  'wavy',  'sweat'),
    'wild':        ('wide',     4, 0.1,  'grin',  ''),
    'incredulous': ('wide',    22, 0.12, 'O',     'brow1'),
    'dreamy':      ('happy',    8, 0.04, 'smile', ''),
}


def face(cv, hx, hy, hr, d=1, expr='neutral', look=0, beard=False):
    ek, ba, br, mk, ex = EXPR[expr]
    fc = hx + d * hr * 0.3
    ey = hy - hr * 0.06
    sp = hr * (0.27 if d else 0.33)
    E = [(fc - sp, ey), (fc + sp, ey)]
    w = max(0.0032, hr * 0.085)
    ink, white = [], []
    lk = look * hr * 0.05
    for (ex_, ey_) in E:
        if ek == 'dot':
            ink.append((ex_ + lk, ey_, hr * 0.095, hr * 0.13))
        elif ek == 'wide':
            white.append((ex_, ey_ - hr * 0.02, hr * 0.15, hr * 0.2))
            ink.append((ex_ + (d * hr * 0.03 if d else 0) + lk, ey_, hr * 0.075, hr * 0.09))
        elif ek == 'up':
            white.append((ex_, ey_ - hr * 0.02, hr * 0.14, hr * 0.18))
            ink.append((ex_ + (d * hr * 0.05 if d else hr * 0.04), ey_ - hr * 0.1, hr * 0.07, hr * 0.075))
    im = ells(ink) if ink else Z()
    if ek == 'happy':
        im = union(im, *[arc(ex_, ey_ + hr * 0.08, hr * 0.13, hr * 0.12, 200, 340, w) for (ex_, ey_) in E])
    elif ek == 'sleep':
        im = union(im, *[arc(ex_, ey_ - hr * 0.04, hr * 0.13, hr * 0.09, 20, 160, w) for (ex_, ey_) in E])
    elif ek == 'squint':
        im = union(im, lines([((ex_ - hr * 0.14, ey_ + hr * 0.02), (ex_ + hr * 0.14, ey_ - hr * 0.01)) for (ex_, ey_) in E], w * 1.1))
    elif ek == 'lid':
        im = union(im, ells([(ex_ + lk, ey_ + hr * 0.03, hr * 0.1, hr * 0.1) for (ex_, ey_) in E]) * band(ey + hr * 0.005, 9),
                   lines([((ex_ - hr * 0.16, ey_), (ex_ + hr * 0.16, ey_ - hr * 0.01)) for (ex_, ey_) in E], w))
    # brows
    L = hr * 0.3
    bl = []
    for i, (ex_, ey_) in enumerate(E):
        inner = 1 if ex_ < fc else -1
        t = math.tan(math.radians(ba)) * L * 0.5
        by = ey_ - hr * 0.3 - br * hr * 2.0 - (hr * 0.14 if ('brow1' in ex and i == 1) else 0)
        bl.append(((ex_ - inner * L * 0.5, by + t), (ex_ + inner * L * 0.5, by - t)))
    im = union(im, lines(bl, w * 1.15))
    if white:
        cv.shape(ells(white), '#fbf8f0', bevel=0, shadow=0, outline=0.6, ow=0.003, grad=0)
    cv.over(INK, im)
    # mouth
    mx, my = fc + d * hr * 0.05, hy + hr * 0.47
    mw = hr * 0.26
    mc = '#c87a68' if beard else INK
    if mk in ('grin', 'laugh', 'O'):
        if mk == 'grin':
            m = ell(mx, my - hr * 0.07, mw * 1.3, hr * 0.27) * band(my - hr * 0.07, 9)
            teeth = m * band(my - hr * 0.08, my + hr * 0.04)
            tongue = None
        elif mk == 'laugh':
            m = ell(mx, my - hr * 0.1, mw * 1.35, hr * 0.38) * band(my - hr * 0.1, 9)
            teeth = m * band(my - hr * 0.11, my - hr * 0.01)
            tongue = m * ell(mx, my + hr * 0.24, mw * 0.8, hr * 0.12)
        else:
            m = ell(mx, my + hr * 0.06, hr * 0.15, hr * 0.21)
            teeth = None
            tongue = m * ell(mx, my + hr * 0.24, hr * 0.12, hr * 0.08)
        cv.shape(m, '#5a1610', bevel=0, shadow=0, outline=0.7, ow=0.003, grad=0)
        if teeth is not None:
            cv.over('#fbf6ea', teeth)
        if tongue is not None:
            cv.over('#e0606a', tongue)
    else:
        if mk == 'line':
            m = line([(mx - mw * 0.8, my), (mx + mw * 0.8, my)], w)
        elif mk == 'smile':
            m = arc(mx, my - hr * 0.13, mw, hr * 0.17, 20, 160, w)
        elif mk == 'frown':
            m = arc(mx, my + hr * 0.15, mw * 0.9, hr * 0.14, 200, 340, w)
        elif mk == 'wavy':
            m = line(wavy(mx - mw, mx + mw, my, hr * 0.045, 2, 4), w)
        elif mk == 'smirk':
            m = line([(mx - (d or 1) * mw * 0.8, my + hr * 0.02), (mx + (d or 1) * mw * 0.2, my + hr * 0.05), (mx + (d or 1) * mw * 0.95, my - hr * 0.08)], w)
        else:  # 'o'
            m = ell(mx, my + hr * 0.02, hr * 0.085, hr * 0.105)
        cv.over(mc, m)
    if 'blush' in ex:
        cv.over('#ff6a6a', blur(ells([(fc - sp * 1.15, ey + hr * 0.3, hr * 0.17, hr * 0.1), (fc + sp * 1.15, ey + hr * 0.3, hr * 0.17, hr * 0.1)]), hr * 0.04) * 0.4)
    if 'sweat' in ex:
        sx, sy, r = hx + (d or 1) * hr * 1.12, hy - hr * 0.5, hr * 0.14
        dm = union(ell(sx, sy, r), poly([(sx - r * 0.85, sy - r * 0.35), (sx, sy - r * 2.3), (sx + r * 0.85, sy - r * 0.35)]))
        cv.shape(dm, '#bfe8ff', bevel=r * 0.5, gloss=0.6, shadow=0, outline=0.5, ow=0.003)
    if 'tears' in ex:
        es = [(E[0][0] - hr * 0.2, ey + hr * 0.18, hr * 0.065, hr * 0.09), (E[1][0] + hr * 0.2, ey + hr * 0.18, hr * 0.065, hr * 0.09)]
        cv.shape(ells(es), '#cfefff', bevel=0.002, gloss=0.6, shadow=0, outline=0.4, ow=0.003)


def _hat(cv, k, c, hx, hy, hr, d, phase):
    dd = d if d else 1
    sd = 1 if d else 0

    def put(m, col=c, bv=hr * 0.3, gl=0.25, ol=0.45):
        cv.shape(m, col, bevel=bv, gloss=gl, shadow=0, outline=ol, ow=0.005)

    if phase == 'back':
        if k == 'long':
            put(ell(hx - dd * hr * 0.3 * sd, hy + hr * 0.45, hr * 0.9, hr * 1.25) * band(-1, hy + hr * 1.6))
        elif k in ('scarf', 'bonnet'):
            put(ell(hx - dd * hr * 0.2 * sd, hy - hr * 0.06, hr * 1.22, hr * 1.18))
        elif k == 'wig':
            put(rrect(hx - hr * 1.14 - dd * hr * 0.12 * sd, hy - hr * 1.06, hx + hr * 1.14 - dd * hr * 0.12 * sd, hy + hr * 0.78, hr * 0.5))
        return
    top = ell(hx - dd * hr * 0.12 * sd, hy - hr * 0.36, hr * 1.05, hr * 0.72) * band(-1, hy - hr * 0.4)
    if k in ('hair', 'curly', 'bun', 'long', 'fillet', 'wig'):
        m = top
        if d:
            m = union(m, ell(hx, hy, hr * 1.04, hr * 1.08) * back_of(hx, hr, d, 0.22) * band(-1, hy + hr * (0.8 if k in ('long', 'wig') else 0.35)))
        else:
            m = union(m, ell(hx, hy - hr * 0.1, hr * 1.06, hr * 0.98) * band(-1, hy + hr * 0.1) * np.clip((np.abs(XN - hx) - hr * 0.72) / 0.003, 0, 1))
        if k == 'curly':
            es = []
            for a in np.linspace(190, 350, 8):
                r_ = math.radians(a)
                es.append((hx - dd * hr * 0.08 * sd + hr * 0.95 * math.cos(r_), hy - hr * 0.2 + hr * 0.9 * math.sin(r_), hr * 0.24, hr * 0.24))
            m = union(m, ells(es))
        if k == 'bun':
            m = union(m, ell(hx - dd * hr * 0.85 * sd, hy - hr * 0.62 - (0 if d else hr * 0.35), hr * 0.38))
        put(m, bv=hr * 0.25, gl=0.3)
        if k == 'fillet':
            put(ell(hx, hy, hr * 1.06, hr * 1.1) * band(hy - hr * 0.64, hy - hr * 0.47), '#e8c050', bv=hr * 0.06, gl=0.6, ol=0.4)
    elif k == 'bald':
        if d:
            put(ell(hx, hy, hr * 1.04, hr * 1.08) * back_of(hx, hr, d, 0.5) * band(hy - hr * 0.25, hy + hr * 0.3), bv=hr * 0.12)
        else:
            put(ells([(hx - hr * 0.95, hy - hr * 0.05, hr * 0.2, hr * 0.32), (hx + hr * 0.95, hy - hr * 0.05, hr * 0.2, hr * 0.32)]), bv=hr * 0.1)
    elif k in ('scarf', 'bonnet'):
        m = union(ell(hx - dd * hr * 0.1 * sd, hy - hr * 0.42, hr * 1.14, hr * 0.72) * band(-1, hy - hr * 0.44),
                  poly([(hx + dd * hr * 0.05 * sd - hr * 0.12, hy + hr * 0.92), (hx + dd * hr * 0.3 * sd + hr * 0.12, hy + hr * 0.95), (hx + dd * hr * 0.15 * sd, hy + hr * 1.32)]))
        put(m, bv=hr * 0.2)
        if k == 'bonnet':
            put(poly([(hx - hr * 0.2, hy + hr * 1.0), (hx + hr * 0.25, hy + hr * 1.0), (hx + hr * 0.05, hy + hr * 1.5)]), lighten(c, 0.4), bv=hr * 0.1)
    elif k in ('cap', 'flatcap'):
        if k == 'cap':
            m = union(ell(hx - dd * hr * 0.08 * sd, hy - hr * 0.56, hr * 1.16, hr * 0.56) * band(-1, hy - hr * 0.36),
                      ell(hx + dd * hr * 0.7 * sd, hy - hr * 0.4, hr * (0.6 if d else 0.9), hr * 0.15))
        else:
            m = union(ell(hx - dd * hr * 0.04 * sd, hy - hr * 0.58, hr * 1.12, hr * 0.42) * band(-1, hy - hr * 0.4),
                      ell(hx + dd * hr * 0.72 * sd, hy - hr * 0.44, hr * (0.52 if d else 0.85), hr * 0.13))
        put(m, bv=hr * 0.2, gl=0.2)
    elif k == 'tophat':
        put(union(rect(hx - hr * 0.72, hy - hr * 2.1, hx + hr * 0.72, hy - hr * 0.62), ell(hx, hy - hr * 0.62, hr * 1.3, hr * 0.2)), bv=hr * 0.2, gl=0.4)
        cv.shape(rect(hx - hr * 0.72, hy - hr * 0.95, hx + hr * 0.72, hy - hr * 0.72), lighten(c, 0.3), bevel=0, shadow=0, outline=0.3, ow=0.003)
    elif k == 'bowler':
        put(union(ell(hx, hy - hr * 0.62, hr * 0.92, hr * 0.8) * band(-1, hy - hr * 0.5), ell(hx, hy - hr * 0.52, hr * 1.3, hr * 0.18)), bv=hr * 0.25, gl=0.45)
    elif k == 'helmet':
        dome = ell(hx - dd * hr * 0.06 * sd, hy - hr * 0.3, hr * 1.16, hr * 0.95) * band(-1, hy - hr * 0.26)
        guard = poly([(hx - dd * hr * 1.12, hy - hr * 0.3), (hx - dd * hr * 0.3, hy - hr * 0.3), (hx - dd * hr * 0.35, hy + hr * 0.55), (hx - dd * hr * 0.75, hy + hr * 0.5),
                      (hx - dd * hr * 1.25, hy + hr * 0.15)]) if d else Z()
        put(union(dome, guard), '#c8ccd4', bv=hr * 0.3, gl=0.6)
        put(ell(hx, hy - hr * 0.32, hr * 1.18, hr * 1.0) * band(hy - hr * 0.42, hy - hr * 0.26), '#e0b850', bv=hr * 0.06, gl=0.6, ol=0.35)
        put(ell(hx - dd * hr * 0.12 * sd, hy - hr * 1.28, hr * (0.72 if d else 0.3), hr * 0.3), c, bv=hr * 0.15, gl=0.2)
    elif k == 'greek':
        dome = ell(hx - dd * hr * 0.05 * sd, hy - hr * 0.38, hr * 1.14, hr * 0.88) * band(-1, hy - hr * 0.3)
        put(dome, '#c8964a', bv=hr * 0.3, gl=0.6)
        crest = ell(hx - dd * hr * 0.25 * sd, hy - hr * 1.32, hr * (1.0 if d else 0.32), hr * 0.42) * band(-1, hy - hr * 1.05)
        put(union(crest, rect(hx - hr * 0.08, hy - hr * 1.15, hx + hr * 0.08, hy - hr * 0.9)), c, bv=hr * 0.15, gl=0.15)
    elif k == 'wreath':
        ps = []
        for a in np.linspace(195, 345, 9):
            r_ = math.radians(a)
            px, py = hx + hr * 1.0 * math.cos(r_), hy - hr * 0.05 + hr * 0.7 * math.sin(r_)
            tx, ty = -math.sin(r_), math.cos(r_) * 0.7
            nx, ny = math.cos(r_), math.sin(r_)
            L_, W_ = hr * 0.28, hr * 0.12
            for sgn in (-1, 1):
                cx_, cy_ = px + nx * W_ * 0.9 * sgn, py + ny * W_ * 0.9 * sgn
                ps.append([(cx_ - tx * L_, cy_ - ty * L_), (cx_ + nx * W_, cy_ + ny * W_), (cx_ + tx * L_, cy_ + ty * L_), (cx_ - nx * W_, cy_ - ny * W_)])
        put(polys(ps), c, bv=hr * 0.06, gl=0.35, ol=0.4)
    elif k == 'crown':
        bandm = rect(hx - hr * 0.86, hy - hr * 0.98, hx + hr * 0.86, hy - hr * 0.56)
        pts = polys([[(hx + o * hr - hr * 0.2, hy - hr * 0.95), (hx + o * hr, hy - hr * 1.45), (hx + o * hr + hr * 0.2, hy - hr * 0.95)] for o in (-0.62, 0.0, 0.62)])
        put(union(bandm, pts), c, bv=hr * 0.12, gl=0.7)
    elif k == 'tall':
        m = union(poly([(hx - hr * 0.8, hy - hr * 0.5), (hx - hr * 0.58, hy - hr * 2.25), (hx + hr * 0.58, hy - hr * 2.25), (hx + hr * 0.8, hy - hr * 0.5)]),
                  ell(hx, hy - hr * 2.25, hr * 0.58, hr * 0.15))
        put(m, bv=hr * 0.25, gl=0.3)
        cv.mul(lines([((hx - hr, hy - hr * y_), (hx + hr, hy - hr * y_)) for y_ in (0.9, 1.4, 1.9)], hr * 0.08) * m, 0.25)
        put(ell(hx, hy - hr * 0.52, hr * 1.12, hr * 0.2), darken(c, 0.25), bv=hr * 0.1)
    elif k == 'kingcap':
        put(ell(hx, hy - hr * 0.62, hr * 1.08, hr * 0.62) * band(-1, hy - hr * 0.42), bv=hr * 0.25, gl=0.3)
        put(ell(hx, hy - hr * 0.5, hr * 1.18, hr * 0.22), '#f0c850', bv=hr * 0.12, gl=0.7)
    elif k == 'kepi':
        m = poly([(hx - dd * hr * 0.92, hy - hr * 0.42), (hx - dd * hr * 0.8, hy - hr * 1.55), (hx + dd * hr * 0.62, hy - hr * 1.38), (hx + dd * hr * 0.9, hy - hr * 0.42)])
        put(m, bv=hr * 0.2)
        put(ell(hx + dd * hr * 0.75 * sd, hy - hr * 0.42, hr * (0.5 if d else 0.85), hr * 0.12), '#1a1a20', bv=hr * 0.06, gl=0.5)
        cv.shape(m * band(hy - hr * 0.62, hy - hr * 0.46), darken(c, 0.35), bevel=0, shadow=0, outline=0, grad=0)
    elif k == 'shako':
        m = poly([(hx - hr * 0.82, hy - hr * 0.42), (hx - hr * 0.9, hy - hr * 1.75), (hx + hr * 0.9, hy - hr * 1.75), (hx + hr * 0.82, hy - hr * 0.42)])
        put(m, bv=hr * 0.2, gl=0.35)
        put(ell(hx + dd * hr * 0.7 * sd, hy - hr * 0.45, hr * (0.5 if d else 0.85), hr * 0.12), '#141418', bv=hr * 0.06, gl=0.5)
        put(ell(hx, hy - hr * 1.95, hr * 0.24), '#f2f2ea', bv=hr * 0.1, gl=0.4)
    elif k == 'blackhat':
        put(union(poly([(hx - hr * 0.72, hy - hr * 0.62), (hx - hr * 0.92, hy - hr * 2.0), (hx + hr * 0.92, hy - hr * 2.0), (hx + hr * 0.72, hy - hr * 0.62)]),
                  ell(hx, hy - hr * 0.62, hr * 1.35, hr * 0.22)), bv=hr * 0.2, gl=0.3)
    elif k == 'tricorn':
        put(poly([(hx - hr * 1.5, hy - hr * 0.42), (hx, hy - hr * 1.5), (hx + hr * 1.5, hy - hr * 0.42), (hx, hy - hr * 0.72)]), bv=hr * 0.2)
    elif k == 'kerchief':
        put(union(ell(hx - dd * hr * 0.1 * sd, hy - hr * 0.48, hr * 1.14, hr * 0.66) * band(-1, hy - hr * 0.36),
                  poly([(hx - dd * hr * 0.9, hy - hr * 0.5), (hx - dd * hr * 1.5, hy - hr * 0.2), (hx - dd * hr * 1.3, hy + hr * 0.05), (hx - dd * hr * 0.8, hy - hr * 0.25)]) if d else Z()), bv=hr * 0.2)
    elif k == 'straw':
        put(union(rrect(hx - hr * 0.72, hy - hr * 1.45, hx + hr * 0.72, hy - hr * 0.5, hr * 0.3), ell(hx, hy - hr * 0.56, hr * 1.7, hr * 0.26)), bv=hr * 0.18, gl=0.2)
        cv.shape(rect(hx - hr * 0.72, hy - hr * 0.85, hx + hr * 0.72, hy - hr * 0.68), '#6a3a20', bevel=0, shadow=0, outline=0.3, ow=0.003)
    elif k == 'tyrol':
        put(union(poly([(hx - hr * 0.8, hy - hr * 0.55), (hx - hr * 0.55, hy - hr * 1.5), (hx + hr * 0.5, hy - hr * 1.55), (hx + hr * 0.8, hy - hr * 0.55)]),
                  ell(hx, hy - hr * 0.58, hr * 1.35, hr * 0.2)), bv=hr * 0.2, gl=0.25)
        cv.shape(rect(hx - hr * 0.8, hy - hr * 0.85, hx + hr * 0.8, hy - hr * 0.68), '#c03a2a', bevel=0, shadow=0, outline=0.3, ow=0.003)
        put(line([(hx - dd * hr * 0.5, hy - hr * 0.8), (hx - dd * hr * 1.0, hy - hr * 1.8), (hx - dd * hr * 1.5, hy - hr * 2.2)], hr * 0.16), '#f4f4ec', bv=hr * 0.05, gl=0.3, ol=0.4)
    elif k == 'chef':
        put(union(rect(hx - hr * 0.85, hy - hr * 0.95, hx + hr * 0.85, hy - hr * 0.5), ell(hx - dd * hr * 0.1 * sd, hy - hr * 1.3, hr * 1.05, hr * 0.62),
                  ells([(hx - hr * 0.55, hy - hr * 1.15, hr * 0.5, hr * 0.45), (hx + hr * 0.55, hy - hr * 1.15, hr * 0.5, hr * 0.45)])), bv=hr * 0.3, gl=0.3)
    elif k == 'hood':
        put(union(ell(hx - dd * hr * 0.15 * sd, hy - hr * 0.35, hr * 1.18, hr * 0.85) * band(-1, hy - hr * 0.38),
                  poly([(hx - dd * hr * 0.9, hy - hr * 0.6), (hx - dd * hr * 1.9, hy - hr * 0.2), (hx - dd * hr * 1.7, hy + hr * 0.25), (hx - dd * hr * 0.85, hy + hr * 0.1)]) if d else Z()), bv=hr * 0.25)


def _beard(cv, kind, col, hx, hy, hr, d):
    dd = d if d else 1
    sd = 1 if d else 0
    if kind == 'square':
        m = union(rrect(hx - hr * 0.66 + dd * hr * 0.2 * sd, hy + hr * 0.28, hx + hr * 0.66 + dd * hr * 0.2 * sd, hy + hr * 1.5, hr * 0.28),
                  ell(hx + dd * hr * 0.18 * sd, hy + hr * 0.34, hr * 0.86, hr * 0.42) * band(hy + hr * 0.1, 9))
        cv.shape(m, col, bevel=hr * 0.25, gloss=0.25, shadow=0, outline=0.45, ow=0.005)
        cv.mul(lines([wavy(hx - hr * 0.7 + dd * hr * 0.2 * sd, hx + hr * 0.7 + dd * hr * 0.2 * sd, hy + hr * y_, hr * 0.05, 3, 4) for y_ in (0.78, 1.02, 1.26)], hr * 0.07) * m, 0.4)
        cv.add('#ffffff', lines([wavy(hx - hr * 0.7 + dd * hr * 0.2 * sd, hx + hr * 0.7 + dd * hr * 0.2 * sd, hy + hr * y_, hr * 0.05, 3, 4) for y_ in (0.7, 0.94, 1.18)], hr * 0.05) * m * 0.12)
    elif kind == 'short':
        m = ell(hx + dd * hr * 0.15 * sd, hy + hr * 0.42, hr * 0.92, hr * 0.74) * band(hy + hr * 0.12, 9) * ell(hx + dd * hr * 0.1 * sd, hy + hr * 0.1, hr * 1.12, hr * 1.2)
        cv.shape(m, col, bevel=hr * 0.2, gloss=0.2, shadow=0, outline=0.4, ow=0.004)
    elif kind == 'long':
        m = union(ell(hx + dd * hr * 0.15 * sd, hy + hr * 0.42, hr * 0.9, hr * 0.7) * band(hy + hr * 0.12, 9),
                  poly([(hx - hr * 0.6 + dd * hr * 0.15 * sd, hy + hr * 0.6), (hx + hr * 0.75 + dd * hr * 0.15 * sd, hy + hr * 0.6), (hx + dd * hr * 0.3 * sd, hy + hr * 2.0)]))
        cv.shape(m, col, bevel=hr * 0.2, gloss=0.2, shadow=0, outline=0.4, ow=0.004)
    elif kind == 'mustache':
        pass
    # moustache over every beard, leaves the mouth line free
    cx_ = hx + dd * hr * 0.33 * sd
    cv.shape(ells([(cx_ - hr * 0.17, hy + hr * 0.35, hr * 0.22, hr * 0.09), (cx_ + hr * 0.17, hy + hr * 0.35, hr * 0.22, hr * 0.09)]), col,
             bevel=hr * 0.05, gloss=0.2, shadow=0, outline=0.4, ow=0.003)


def noggin(cv, hx, hy, hr, skin=SKIN[1], d=1, hat='hair', hatc='#3a2416', expr='neutral', beard=None, beardc=None,
           look=0, ol=0.55, lit=None, hair=None):
    """Head with nose, face and headwear (hat = kind or list of (kind, colour)).  expr='back': seen from behind."""
    hats = hat if isinstance(hat, list) else ([(hat, hatc)] if hat else [])
    if expr == 'back':
        cv.shape(ell(hx, hy, hr, hr * 1.04), skin, bevel=hr * 0.5, gloss=0.18, shadow=0, outline=ol, ow=0.006, grad=0.1)
        cv.shape(ell(hx, hy - hr * 0.08, hr * 1.02, hr * 0.98) * band(-1, hy + hr * 0.62), hair or hatc, bevel=hr * 0.35, gloss=0.25, shadow=0, outline=0.45, ow=0.005)
        for (k, c) in hats:
            if k not in ('hair', 'curly', 'bun', 'long', 'bald', 'wig'):
                _hat(cv, k, c, hx, hy, hr, d, 'front')
        return
    for (k, c) in hats:
        _hat(cv, k, c, hx, hy, hr, d, 'back')
    hm = KP.toon_m(hx, hy, hr, d)
    cv.shape(hm, skin, bevel=hr * 0.5, gloss=0.18, shadow=0, outline=ol, ow=0.006, grad=0.1)
    KP.toon_shade(cv, lambda u, v, ru, rv, a=0.0: ell(hx + (d or 1) * u * hr, hy + v * hr, ru * hr, rv * hr), hm, skin, hr, d, bool(beard))
    if d:
        cv.shape(ell(hx + d * hr * 0.92, hy + hr * 0.13, hr * 0.17, hr * 0.15), skin, bevel=hr * 0.1, gloss=0.3, shadow=0, outline=0.35, ow=0.004)
    else:
        cv.shape(ell(hx, hy + hr * 0.14, hr * 0.12, hr * 0.11), darken(skin, 0.04), bevel=hr * 0.08, gloss=0.3, shadow=0, outline=0.2, ow=0.003)
    if beard:
        _beard(cv, beard, beardc or hatc, hx, hy, hr, d)
    if expr:
        face(cv, hx, hy, hr, d, expr, look, beard=bool(beard))
    for (k, c) in hats:
        _hat(cv, k, c, hx, hy, hr, d, 'front')
    if lit is not None:
        rim(cv, hm, lit[0], lit[1], lit[2], lit[3], 0.006)


def crowd(cv, specs, rng, sh=0.15, ol=0.5):
    """Small background people, cheap: specs = [(x, base, s, body, skin, d, arm, hat, hatc, expr)].  Bodies are merged
    per colour; faces only get eyes and a mouth."""
    groups, heads = {}, []
    for (x, base, s, body, skin, d, arm, hat, hatc, expr) in specs:
        hip, la, (hx, hy, hr) = geo(x, base, s, d, 0.0)
        tw = 0.11 * s
        shy = hip[1] - 0.3 * s
        m = union(poly([(x - tw, shy + 0.02 * s), (x + tw, shy + 0.02 * s), (x + tw * 0.85, base - 0.12 * s), (x - tw * 0.85, base - 0.12 * s)]),
                  ells([(x - tw * 0.7, shy + 0.045 * s, 0.05 * s, 0.045 * s), (x + tw * 0.7, shy + 0.045 * s, 0.05 * s, 0.045 * s)]))
        if arm is not None:
            for sg, a in ((1, arm), (-1, 160 if arm > 120 else 15)):
                p0 = (x + sg * tw * 0.8, shy + 0.04 * s)
                pts = chain(p0, [(a, 0.33)], s, sg)
                m = union(m, line(pts, 0.065 * s))
        groups[body] = union(groups[body], m) if body in groups else m
        heads.append((hx, hy, hr, skin, d, hat, hatc, expr))
    for c, m in groups.items():
        S(cv, m, c, bv=0.004, sh=sh, ol=ol)
    for (hx, hy, hr, skin, d, hat, hatc, expr) in heads:
        cv.shape(ell(hx, hy, hr, hr * 1.04), skin, bevel=hr * 0.5, gloss=0.18, shadow=0, outline=ol, ow=0.005)
        if hat:
            _hat(cv, hat, hatc, hx, hy, hr, d, 'front')
        if expr:
            face(cv, hx, hy, hr, d, expr)


# ============================================================== props
TABC = ('#c99c64', '#b88a56', '#d6ae78', '#a87a4c', '#c4925c')


def tablet(cv, cx, cy, w, h, col='#c99c64', ang=0.0, sh=0.25, ol=0.5, marks=True):
    """Clay tablet: a cushion-shaped slab with rows of tiny wedge marks (never letters)."""
    m = rrect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, min(w, h) * 0.3)
    if ang:
        m = rot(m, ang, cx, cy)
    cv.shape(m, col, bevel=min(w, h) * 0.25, gloss=0.15, shadow=sh, outline=ol, ow=0.005)
    if marks:
        segs = []
        rows = max(2, int(round(h / 0.011)))
        for i in range(rows):
            yy = cy - h * 0.34 + h * 0.68 * i / max(1, rows - 1)
            xx = cx - w * 0.34
            k = 0
            while xx < cx + w * 0.3:
                L_ = w * (0.05 + 0.03 * ((i * 3 + k) % 3))
                segs.append([rp((xx, yy), (cx, cy), ang), rp((xx + L_, yy), (cx, cy), ang)])
                xx += L_ + w * 0.06
                k += 1
        cv.mul(lines(segs, max(0.0022, h * 0.045)) * m, 0.4)
    return m


def ingot(cv, cx, cy, r, rng, col='#8a5a3c'):
    """Lumpy, dull plano-convex copper ingot with green patina."""
    es = [(cx, cy, r, r * 0.55)]
    for _ in range(4):
        a = rng.random() * 6.283
        es.append((cx + math.cos(a) * r * 0.45, cy + math.sin(a) * r * 0.22, r * (0.45 + 0.3 * rng.random()), r * (0.32 + 0.2 * rng.random())))
    m = ells(es)
    cv.shape(m, col, bevel=r * 0.5, gloss=0.05, shadow=0.35, outline=0.5, ow=0.005)
    n = noise(rng, 60, 2)
    cv.over('#6a8a62', m * np.clip((n - 0.55) * 4, 0, 1) * 0.6)
    cv.mul(m * np.clip((noise(rng, 90, 1) - 0.6) * 4, 0, 1), 0.3)
    return m


# ============================================================== more props and pieces
def fingers(cv, hand, n, s, skin, ang=90.0, spread=16.0):
    """A fist with n fingers raised toward ang (degrees, 90 = up): counting."""
    hx, hy = hand
    r = 0.045 * s
    m = ell(hx, hy, r, r * 1.05)
    for i in range(n):
        a = math.radians(ang + (i - (n - 1) / 2.0) * spread)
        m = union(m, line([(hx + math.cos(a) * r * 0.5, hy - math.sin(a) * r * 0.5), (hx + math.cos(a) * r * 2.3, hy - math.sin(a) * r * 2.3)], r * 0.62))
    S(cv, m, skin, bv=r * 0.4, sh=0.15, ol=0.55, ow=0.005)


def palm(cv, hand, s, skin, ang=0.0, d=1):
    """Open hand, fingers up (stop! or a wave), tilted by ang degrees."""
    hx, hy = hand
    r = 0.048 * s
    m = rrect(hx - r, hy - r * 1.1, hx + r, hy + r * 0.9, r * 0.5)
    for i in range(4):
        fx = hx - r * 0.75 + r * 0.5 * i
        m = union(m, line([(fx, hy - r * 0.6), (fx, hy - r * (2.0 - 0.2 * abs(i - 1.5)))], r * 0.5))
    m = union(m, line([(hx - d * r * 0.9, hy + r * 0.2), (hx - d * r * 1.65, hy - r * 0.55)], r * 0.5))
    if ang:
        m = rot(m, ang, hx, hy)
    S(cv, m, skin, bv=r * 0.4, sh=0.15, ol=0.55, ow=0.005)


def horse_mask(cx, base, s, d=1, run=0.0):
    """Side-view horse facing d: (body mask, tail mask)."""
    f = lambda dx: cx + d * dx * s
    parts = [ell(f(0.0), base - s * 0.55, s * 0.32, s * 0.15), ell(f(-0.24), base - s * 0.57, s * 0.14, s * 0.15),
             ell(f(0.2), base - s * 0.59, s * 0.13, s * 0.15),
             ribbon([(f(0.24), base - s * 0.6), (f(0.33), base - s * 0.8), (f(0.38), base - s * 0.93)], s * 0.17, s * 0.11),
             ribbon([(f(0.36), base - s * 0.96), (f(0.47), base - s * 0.88), (f(0.56), base - s * 0.79)], s * 0.12, s * 0.085),
             poly([(f(0.33), base - s * 0.98), (f(0.35), base - s * 1.08), (f(0.4), base - s * 0.97)])]
    for (o, sg) in ((-0.28, 1), (-0.18, -1), (0.15, 1), (0.24, -1)):
        parts.append(line([(f(o), base - s * 0.48), (f(o + sg * run * 0.13), base - s * 0.02)], s * 0.055))
    tail = line([(f(-0.36), base - s * 0.63), (f(-0.47), base - s * 0.5), (f(-0.49), base - s * 0.3)], s * 0.065)
    return union(*parts), tail


def timber_house(cv, x0, x1, top, base, wall='#f4ecd8', beam='#5a3420', roof='#b5482e', floors=3, win='#3a4a5c', door=True):
    """Tall gabled half-timbered house front."""
    w = x1 - x0
    cx = (x0 + x1) / 2
    gh = w * 0.72
    fac = poly([(x0, base), (x0, top), (cx, top - gh), (x1, top), (x1, base)])
    S(cv, fac, wall, bv=0.006, sh=0.3, ol=0.5)
    fh = (base - top) / floors
    bl = []
    for i in range(floors + 1):
        bl.append(((x0, top + i * fh), (x1, top + i * fh)))
    posts = np.linspace(x0 + 0.006, x1 - 0.006, 4)
    for xx in posts:
        bl.append(((xx, top), (xx, base)))
    for i in range(floors):
        y0, y1 = top + i * fh, top + (i + 1) * fh
        for j in range(3):
            a, b = posts[j], posts[j + 1]
            if (i + j) % 2 == 0:
                bl += [((a, y1), (a + (b - a) * 0.3, y1 - fh * 0.45)), ((b, y1), (b - (b - a) * 0.3, y1 - fh * 0.45))]
    bl += [((cx, top - gh), (cx, top)), ((cx - w * 0.25, top), (cx, top - gh * 0.5)), ((cx + w * 0.25, top), (cx, top - gh * 0.5))]
    cv.shape(lines(bl, 0.009) * fac, beam, bevel=0.002, gloss=0.1, shadow=0, outline=0.35, ow=0.003)
    wins = []
    for i in range(floors - (1 if door else 0)):
        y0 = top + i * fh
        for j in range(3):
            a, b = posts[j], posts[j + 1]
            wx = (a + b) / 2
            wins.append((wx - (b - a) * 0.18, y0 + fh * 0.22, wx + (b - a) * 0.18, y0 + fh * 0.62))
    wins.append((cx - w * 0.07, top - gh * 0.42, cx + w * 0.07, top - gh * 0.16))
    wm = rects(wins)
    cv.shape(wm, win, bevel=0.003, depth=-1, gloss=0.4, shadow=0, outline=0.5, ow=0.004)
    cv.add('#ffffff', wm * 0.12)
    if door:
        dm = union(rect(cx - w * 0.1, base - fh * 0.7, cx + w * 0.1, base), ell(cx, base - fh * 0.7, w * 0.1, w * 0.06))
        cv.shape(dm, '#4a2a18', bevel=0.004, depth=-1, gloss=0.1, shadow=0, outline=0.5, ow=0.004)
    rf = union(line([(x0 - 0.025, top + 0.025), (cx, top - gh - 0.018)], 0.03), line([(cx, top - gh - 0.018), (x1 + 0.025, top + 0.025)], 0.03))
    S(cv, rf, roof, bv=0.008, sh=0.3, ol=0.5)
    return fac


def chalet(cv, x0, x1, eave, base, wall='#f4f0e6', wood='#8a5430', roof='#5a4c46', shut='#3a7a4a'):
    """Alpine house: white stone ground floor, timber upper floor, wide low roof, shutters and geraniums."""
    w = x1 - x0
    cx = (x0 + x1) / 2
    mid = eave + (base - eave) * 0.5
    rh = w * 0.3
    up = poly([(x0, mid), (x0, eave), (cx, eave - rh * 0.85), (x1, eave), (x1, mid)])
    S(cv, up, wood, bv=0.006, sh=0.3, ol=0.5)
    cv.mul(lines([((x0, y), (x1, y)) for y in np.arange(eave - rh, mid, 0.016)], 0.0025) * up, 0.2)
    S(cv, rect(x0, mid, x1, base), wall, bv=0.006, sh=0.3, ol=0.5)
    rf = poly([(x0 - 0.07, eave + 0.035), (cx, eave - rh - 0.01), (x1 + 0.07, eave + 0.035), (x1 + 0.07, eave + 0.06), (cx, eave - rh + 0.018), (x0 - 0.07, eave + 0.06)])
    S(cv, rf, roof, bv=0.008, sh=0.4, ol=0.5)
    wins = []
    for (y0, y1) in ((eave + 0.02, mid - 0.025), (mid + 0.035, mid + 0.035 + (mid - eave) * 0.55)):
        for wx in np.linspace(x0 + w * 0.25, x1 - w * 0.25, 2):
            wins.append((wx, y0, y1))
    for (wx, y0, y1) in wins:
        ww = w * 0.075
        cv.shape(rect(wx - ww, y0, wx + ww, y1), '#3a4a5a', bevel=0.003, depth=-1, gloss=0.4, shadow=0, outline=0.5, ow=0.004)
        S(cv, rects([(wx - ww * 2.0, y0, wx - ww * 1.05, y1), (wx + ww * 1.05, y0, wx + ww * 2.0, y1)]), shut, bv=0.003, sh=0.15, ol=0.45)
        S(cv, rect(wx - ww * 1.4, y1, wx + ww * 1.4, y1 + 0.016), '#6a4a2a', bv=0.003, sh=0.2, ol=0.45)
        cv.shape(ells([(wx + ww * k, y1 - 0.004, 0.009, 0.008) for k in (-1.0, -0.3, 0.4, 1.1)]), '#e8343a', bevel=0.003, gloss=0.5, shadow=0, outline=0.4, ow=0.003)
    cv.shape(lines([((x0, mid), (x1, mid))], 0.008), '#6a4228', bevel=0.002, shadow=0.2, outline=0.4, ow=0.003)


def bunting(cv, x0, y0, x1, y1, sg, cols, size=0.03, n=None):
    pts = sag(x0, y0, x1, y1, sg, 40)
    cv.shape(line(pts, 0.003), '#3a3a3a', bevel=0, shadow=0.1, outline=0.2, ow=0.003)
    n = n or int(abs(x1 - x0) / (size * 1.25))
    groups = {}
    for i in range(n):
        t = (i + 0.5) / n
        k = t * 40
        a, b = pts[int(k)], pts[min(40, int(k) + 1)]
        f_ = k - int(k)
        px, py = a[0] + (b[0] - a[0]) * f_, a[1] + (b[1] - a[1]) * f_
        tri = [(px - size * 0.45, py), (px + size * 0.45, py), (px, py + size * 1.05)]
        groups.setdefault(cols[i % len(cols)], []).append(tri)
    for c, ps in groups.items():
        S(cv, polys(ps), c, bv=0.003, sh=0.2, ol=0.4, ow=0.004, gl=0.3)


def shells(cv, pts, rng, cols=('#f4ece0', '#f0c8b8', '#e8dcc8', '#f6dcc0')):
    """Little scallop shells (fan shapes with ribs) at (x, y, r)."""
    groups = {}
    ribs = []
    for i, (x, y, r) in enumerate(pts):
        a0 = rng.random() * 40 - 20
        fan = [(x, y + r * 0.5)]
        for k in range(9):
            a = math.radians(-160 + 140 * k / 8.0 + a0)
            fan.append((x + math.cos(a) * r, y + r * 0.5 + math.sin(a) * r * 1.1))
        groups.setdefault(cols[i % len(cols)], []).append(fan)
        for k in range(1, 5):
            a = math.radians(-160 + 140 * k / 5.0 + a0)
            ribs.append(((x, y + r * 0.5), (x + math.cos(a) * r * 0.9, y + r * 0.5 + math.sin(a) * r)))
    for c, ps in groups.items():
        S(cv, polys(ps), c, bv=0.003, sh=0.2, ol=0.45, ow=0.004, gl=0.4)
    cv.mul(lines(ribs, 0.0022), 0.25)


def crouch_figure(cv, x, base, s, body, skin, d, hat, hatc, expr, rng):
    """Soldier squatting on his heels, solemnly dropping a seashell into the helmet he holds upside down."""
    bx, by = x + d * 0.24 * s, base - 0.27 * s
    f = toon(cv, x, base, s, body, skin, d=d, sit='stool', lean=16, arm=('@', bx + d * 0.03 * s, by - 0.16 * s), arm2=('@', bx - d * 0.1 * s, by + 0.02 * s),
             hat=hat, hatc=hatc, expr=expr, robe=0.3, waist=True, robec=darken(body, 0.05), bare_legs=True, sleeve=False, legc=skin, shoe='#5a3a20', belt='#c8a050')
    S(cv, union(ell(bx - d * 0.04 * s, by + 0.13 * s, 0.05 * s, 0.1 * s), line([(bx, by + 0.04 * s), (bx - d * 0.04 * s, by + 0.08 * s)], 0.03 * s)), '#c8302a', bv=0.01 * s, sh=0.2, ol=0.5)
    S(cv, ell(bx, by, 0.16 * s, 0.13 * s) * band(by - 0.002, 9), '#c8ccd4', bv=0.035 * s, sh=0.3, ol=0.6, gl=0.7)
    cv.shape(ell(bx, by, 0.16 * s, 0.035 * s), '#5a5c64', bevel=0, shadow=0, outline=0.45, ow=0.003)
    shells(cv, [(bx - 0.08 * s, by - 0.05 * s, 0.045 * s), (bx + 0.01 * s, by - 0.07 * s, 0.05 * s), (bx + 0.09 * s, by - 0.045 * s, 0.042 * s)], rng)
    S(cv, ell(f.hand2[0], f.hand2[1], 0.042 * s), skin, bv=0.012 * s, sh=0, ol=0.55)
    shells(cv, [(f.hand[0] + d * 0.02 * s, f.hand[1] + 0.03 * s, 0.045 * s)], rng)
    S(cv, ell(f.hand[0], f.hand[1], 0.04 * s), skin, bv=0.012 * s, sh=0, ol=0.55)
    return f


def sepia_grade(cv, keep, k=0.85):
    """Old-print sepia over the picture except where `keep` (0..1) says to keep the colour."""
    img = cv.img
    L = img[..., 0] * 0.3 + img[..., 1] * 0.59 + img[..., 2] * 0.11
    sep = np.stack([L * 1.08 + 0.04, L * 0.9 + 0.02, L * 0.68], -1)
    kk = np.clip(keep, 0, 1)[..., None]
    cv.img = np.clip(img * kk + (img * (1 - k) + sep * k) * (1 - kk), 0, 1)


# ============================================================== 1. The complaint tablet (Ur, about 1750 BC)
def hz_qh_copper_complaint():
    cv = Canvas(4101)
    rng = cv.rng
    # strip of sky over the courtyard and the house wall of sun-warmed mud brick
    cv.fill(vgrad('#5f8fc4', '#f0d0a0', 0.0, 0.13))
    cv.over(vgrad('#dca468', '#b9773e', 0.12, 0.8), band(0.12, 1.1, 0.8))
    rows = np.arange(0.15, 0.8, 0.034)
    cv.mul(lines([((XMIN, y), (XMAX, y)) for y in rows], 0.003), 0.14)
    vj = []
    for i, y in enumerate(rows[:-1]):
        for xx in np.arange(XMIN + (0.045 if i % 2 else 0.0), XMAX, 0.09):
            vj.append(((xx, y), (xx, y + 0.034)))
    cv.mul(lines(vj, 0.003), 0.12)
    cv.img = np.clip(cv.img * (0.92 + 0.16 * noise(rng, 20, 2)[..., None]), 0, 1)
    # roof edge with palm-log beam ends, and the cool shadow it throws on the wall
    S(cv, rect(XMIN, 0.1, XMAX, 0.135), '#c88a50', bv=0.006, sh=0.0, ol=0.45)
    cv.mul(poly([(XMIN, 0.135), (XMAX, 0.135), (XMAX, 0.17), (XMIN, 0.22)], soft=3.0), 0.3)
    S(cv, ells([(x, 0.15, 0.016, 0.014) for x in np.arange(0.0, 1.05, 0.11)]), '#7a5030', bv=0.006, sh=0.3, ol=0.5)
    # floor of beaten earth
    cv.over(vgrad('#c88e58', '#9a6436', 0.78, 1.0), band(0.78, 1.1, 1.0))
    cv.mul(band(0.775, 0.79, 1.5), 0.3)
    # ---- the shelf: two long planks between end posts, bowed deep in the middle under rows of tablets
    for xp in (0.105, 0.895):
        S(cv, rect(xp - 0.017, 0.14, xp + 0.017, 0.8), '#6e4222', bv=0.008, sh=0.3)
    for (y, sg, n0) in ((0.25, 0.07, 0), (0.43, 0.1, 1)):
        groups = {}
        marks = []
        xx = 0.13
        k = 0
        while xx < 0.86:
            w = 0.03 + 0.008 * rng.random()
            h = 0.052 + 0.016 * rng.random()
            xm = xx + w / 2
            t = (xm - 0.09) / 0.82
            yb = y + sg * (1 - (2 * t - 1) ** 2) + 0.002
            slope = sg * (-4 * (2 * t - 1)) / 0.82
            ang = -math.degrees(math.atan(slope)) + (rng.random() - 0.5) * 8
            ch = min(w, h) * 0.25
            pts = [(xm - w / 2 + ch, yb - h), (xm + w / 2 - ch, yb - h), (xm + w / 2, yb - h + ch), (xm + w / 2, yb - ch),
                   (xm + w / 2 - ch, yb), (xm - w / 2 + ch, yb), (xm - w / 2, yb - ch), (xm - w / 2, yb - h + ch)]
            col = TABC[(k * 3 + n0) % len(TABC)]
            groups.setdefault(col, []).append([rp(p, (xm, yb), ang) for p in pts])
            for r_ in range(4):
                yy = yb - h * 0.8 + h * 0.2 * r_
                marks.append([rp((xm - w * 0.3, yy), (xm, yb), ang), rp((xm + w * 0.05, yy), (xm, yb), ang)])
                marks.append([rp((xm + w * 0.12, yy), (xm, yb), ang), rp((xm + w * 0.3, yy), (xm, yb), ang)])
            xx += w + 0.002
            k += 1
        allt = Z()
        for col, ps in groups.items():
            m = polys(ps)
            S(cv, m, col, bv=0.008, sh=0.3, ol=0.55, gl=0.12)
            allt = union(allt, m)
        cv.mul(lines(marks, 0.0026) * allt, 0.35)
        plank = ribbon([(x_, y_ + 0.011) for (x_, y_) in sag(0.085, y, 0.915, y, sg, 30)], 0.024, 0.024)
        S(cv, plank, '#8a5430', bv=0.007, sh=0.4, ol=0.55)
    # a crack in the lower plank, tablets slid off onto the floor
    cv.over('#2a160c', line([(0.47, 0.54), (0.49, 0.552), (0.5, 0.546), (0.52, 0.558)], 0.004))
    tablet(cv, 0.13, 0.875, 0.06, 0.04, TABC[2], ang=12)
    tablet(cv, 0.2, 0.9, 0.06, 0.042, TABC[0], ang=-8)
    tablet(cv, 0.16, 0.835, 0.055, 0.038, TABC[3], ang=4)
    # ---- the neighbours, crowding in behind his shoulders
    hip, la, (gx, gy, gr) = geo(0.1, 0.8, 0.42, 1, 6)
    toon(cv, 0.1, 0.8, 0.42, '#4f7aa6', SKIN[2], d=1, lean=6, arm=('@', gx + gr * 0.55, gy + gr * 0.7), arm2=10,
         hat='bun', hatc='#1e140e', expr='giggle', robe=0.06, sleeve=False)
    nl = toon(cv, 0.24, 0.85, 0.52, '#6e7c3a', SKIN[3], d=1, lean=22, arm=None, arm2=12,
              hat='curly', hatc='#1e140e', beard='short', beardc='#1e140e', expr='grin', robe=0.06, sleeve=False)
    toon(cv, 0.77, 0.85, 0.52, '#b0482e', SKIN[2], d=-1, lean=24, arm=(40, 95), arm2=(35, 100),
         hat='fillet', hatc='#1e140e', expr='laugh', robe=0.06, sleeve=False)
    # ---- the merchant: plump, sheepish, on a stool, in a fringed wool robe, holding the complaint
    mx, fl = 0.5, 0.93
    S(cv, rects([(mx - 0.13, 0.8, mx - 0.11, fl), (mx + 0.11, 0.8, mx + 0.13, fl)]), '#6a4024', bv=0.004, sh=0.3)
    S(cv, ells([(mx - 0.06, fl - 0.012, 0.04, 0.018), (mx + 0.06, fl - 0.012, 0.04, 0.018)]), '#5a3820', bv=0.006, sh=0.2)
    robe = union(poly([(mx - 0.1, 0.56), (mx + 0.1, 0.56), (mx + 0.2, 0.8), (mx + 0.18, 0.905), (mx - 0.18, 0.905), (mx - 0.2, 0.8)]),
                 ell(mx, 0.735, 0.19, 0.15), ells([(mx - 0.085, 0.578, 0.055, 0.04), (mx + 0.085, 0.578, 0.055, 0.04)]))
    S(cv, robe, '#eadbb8', bv=0.03, sh=0.4, ol=0.55)
    tiers = np.arange(0.635, 0.9, 0.054)
    tufts = []
    for y in tiers:
        for x in np.arange(mx - 0.21, mx + 0.21, 0.0125):
            tufts.append(((x, y), (x + 0.003, y + 0.034)))
    cv.mul(lines(tufts, 0.0035) * robe, 0.2)
    cv.mul(lines([wavy(mx - 0.22, mx + 0.22, y + 0.036, 0.004, 16) for y in tiers], 0.005) * robe, 0.32)
    cv.add('#ffffff', lines([wavy(mx - 0.22, mx + 0.22, y + 0.03, 0.004, 16) for y in tiers], 0.003) * robe * 0.25)
    sk = SKIN[2]
    armL = ik((mx - 0.1, 0.585), (mx - 0.062, 0.672), 0.105, 0.1, 'd')
    armR = ik((mx + 0.1, 0.585), (mx + 0.062, 0.672), 0.105, 0.1, 'd')
    S(cv, union(line(armL, 0.044), line(armR, 0.044)), sk, bv=0.012, sh=0.3, ol=0.55)
    noggin(cv, mx, 0.455, 0.085, sk, d=0, hat='bald', hatc='#1e140e', expr='sheepish', beard='square', beardc='#1e140e')
    tablet(cv, mx, 0.66, 0.12, 0.135, '#dcb47c', sh=0.45)
    S(cv, ells([(mx - 0.062, 0.675, 0.021, 0.024), (mx + 0.062, 0.675, 0.021, 0.024)]), sk, bv=0.008, sh=0.2, ol=0.55)
    # the left neighbour reaches over his shoulder and points at the tablet
    pa = ik(nl.sF, (0.455, 0.6), 0.52 * 0.175, 0.52 * 0.165, 'd', 1)
    S(cv, line(pa, 0.034), SKIN[3], bv=0.01, sh=0.3, ol=0.55)
    S(cv, ell(pa[-1][0], pa[-1][1], 0.02), SKIN[3], bv=0.008, sh=0, ol=0.55)
    point(cv, pa[-1], 1, 0.52, SKIN[3], ang=-40, L=0.075)
    # ---- reed mat with the dull, lumpy ingots of bad copper
    mat = poly([(0.66, 0.855), (0.93, 0.855), (0.95, 0.95), (0.63, 0.95)])
    S(cv, mat, '#d8bc78', bv=0.005, sh=0.35, ol=0.45)
    cv.mul(lines([((x, 0.855), (x - 0.02, 0.95)) for x in np.arange(0.66, 0.96, 0.012)], 0.003) * mat, 0.18)
    cv.mul(lines([((0.6, y), (1.0, y)) for y in np.arange(0.865, 0.95, 0.016)], 0.0025) * mat, 0.15)
    for (x, y, r) in ((0.71, 0.89, 0.04), (0.8, 0.875, 0.036), (0.87, 0.905, 0.042), (0.76, 0.925, 0.038)):
        ingot(cv, x, y, r, rng)
    # warm afternoon light from the upper left
    cv.add('#ffd8a0', rmask(0.05, 0.05, 1.1) ** 2 * 0.22)
    return fin(cv)


ICONS['hz_qh_copper_complaint'] = hz_qh_copper_complaint


# ============================================================== 2. The oldest joke (Sumer, about 1900 BC)
def pupil(cv, x, base, s, body, skin, pose, expr, hat, k=0):
    d = -1
    hip, la, (hx, hy, hr) = geo(x, base, s, d, 0, 'cross')
    if pose == 'belly':
        arm, arm2 = ('@', x - 0.02 * s, base - 0.22 * s), ('@', x + 0.07 * s, base - 0.2 * s)
    elif pose == 'knee':
        arm, arm2 = ('@', x - 0.23 * s, base - 0.08 * s, 'u'), (160, 172)
    elif pose == 'point':
        arm, arm2 = (100, 100), ('@', x + 0.05 * s, base - 0.2 * s)
    elif pose == 'up':
        arm, arm2 = (165, 175), (160, 170)
    else:
        arm, arm2 = ('@', hx - hr * 0.55, hy + hr * 0.05), ('@', x + 0.07 * s, base - 0.2 * s)
    f = toon(cv, x, base, s, body, skin, d=d, sit='cross', arm=arm, arm2=arm2, hat=hat, hatc='#1e140e', expr=expr, sleeve=False, legc=body)
    tablet(cv, x - 0.13 * s, base - 0.09 * s, 0.17 * s, 0.11 * s, TABC[k % len(TABC)], ang=8, sh=0.2)
    if pose == 'point':
        point(cv, f.hand, d, s, skin, ang=8, L=0.08)
    if pose in ('up', 'knee'):
        hx_, hy_ = f.hand2 if pose == 'knee' else f.hand
        S(cv, line([(hx_ - 0.004, hy_ + 0.02), (hx_ + 0.02, hy_ - 0.05)], 0.006), '#c8b070', bv=0.002, sh=0.1, ol=0.45)
    return f


def hz_qh_oldest_joke():
    cv = Canvas(4102)
    rng = cv.rng
    cv.fill(vgrad('#2f66c4', '#a4cff0', 0.0, 0.17))
    cv.over(vgrad('#f4e2b6', '#dcbf8a', 0.14, 0.75), band(0.14, 1.1, 0.8))
    rows = np.arange(0.25, 0.75, 0.034)
    cv.mul(lines([((XMIN, y), (XMAX, y)) for y in rows], 0.003), 0.09)
    vj = []
    for i, y in enumerate(rows[:-1]):
        for xx in np.arange(XMIN + (0.05 if i % 2 else 0.0), XMAX, 0.1):
            vj.append(((xx, y), (xx, y + 0.034)))
    cv.mul(lines(vj, 0.003), 0.07)
    cv.img = np.clip(cv.img * (0.94 + 0.12 * noise(rng, 18, 2)[..., None]), 0, 1)
    # coping, and a lapis-blue frieze with gold rosettes
    S(cv, rect(XMIN, 0.13, XMAX, 0.16), '#f6e6c0', bv=0.006, sh=0.0, ol=0.4)
    S(cv, rect(XMIN, 0.168, XMAX, 0.225), '#2a4ea6', bv=0.005, sh=0.3, ol=0.45)
    S(cv, ells([(x, 0.1965, 0.013, 0.013) for x in np.arange(0.03, 1.0, 0.075)]), '#f0c850', bv=0.005, sh=0, ol=0.4, gl=0.6)
    # doorway with a lapis frame, the priest frozen in it
    S(cv, rect(0.645, 0.27, 0.885, 0.75), '#2a4ea6', bv=0.008, sh=0.3, ol=0.5)
    cv.shape(rect(0.672, 0.3, 0.858, 0.75), vgrad('#1a120e', '#3a2618', 0.3, 0.75), bevel=0.006, depth=-1.0, gloss=0, shadow=0, outline=0.5)
    hip, la, (px_, py_, pr_) = geo(0.765, 0.75, 0.42, -1, 0)
    toon(cv, 0.765, 0.75, 0.42, '#f4eedc', SKIN[1], d=-1, arm=('@', px_ - pr_ * 1.05, py_ + pr_ * 0.45), arm2=('@', px_ + pr_ * 1.05, py_ + pr_ * 0.55),
         hat='tall', hatc='#f6f0dc', expr='shock', robe=0.02, sleeve=True)
    # sunlit floor
    cv.over(vgrad('#e6c890', '#c89e64', 0.75, 1.0), band(0.75, 1.1, 1.0))
    cv.mul(band(0.745, 0.76, 1.5), 0.25)
    # the teacher, holding up the tablet, trying very hard not to laugh
    tx = 0.19
    t = toon(cv, tx, 0.945, 0.62, '#3456a8', SKIN[2], d=1, arm=('@', 0.33, 0.345), arm2=('@', tx + 0.02, 0.68, 'b'),
             hat='bald', hatc='#f0f0ea', beard='long', beardc='#f4f4ee', expr='tight', robe=0.03, fringe=True, sleeve=False)
    tablet(cv, 0.35, 0.305, 0.095, 0.11, '#c89a62', ang=-8, sh=0.35)
    S(cv, ell(t.hand[0] + 0.004, t.hand[1] - 0.006, 0.022, 0.024), SKIN[2], bv=0.008, sh=0, ol=0.55)
    # the pupils, helpless with laughter
    pp = [(0.45, 0.78, 0.29, '#e6dcc4', SKIN[3], 'up', 'cheer', 'hair'),
          (0.575, 0.78, 0.29, '#d8c8a4', SKIN[2], 'belly', 'laugh', None),
          (0.70, 0.78, 0.29, '#cfdbe6', SKIN[4], 'tear', 'laugh', 'hair'),
          (0.40, 0.935, 0.36, '#e8dcc0', SKIN[2], 'knee', 'laugh', None),
          (0.585, 0.94, 0.36, '#dccfb0', SKIN[3], 'point', 'giggle', 'hair')]
    for k, (x, b, s, body, sk, pose, ex, hat) in enumerate(pp):
        pupil(cv, x, b, s, body, sk, pose, ex, hat, k)
    # and one has toppled over backwards: legs kicking in the air, tablet flying
    bx, by_ = 0.765, 0.9
    sk = SKIN[1]
    legs = union(line([(bx - 0.035, by_ - 0.03), (bx - 0.1, by_ - 0.12), (bx - 0.065, by_ - 0.2)], 0.03),
                 line([(bx - 0.02, by_ - 0.03), (bx - 0.03, by_ - 0.145), (bx - 0.1, by_ - 0.19)], 0.03))
    S(cv, legs, sk, bv=0.009, sh=0.3, ol=0.55)
    S(cv, ells([(bx - 0.06, by_ - 0.215, 0.022, 0.014), (bx - 0.112, by_ - 0.2, 0.022, 0.014)]), sk, bv=0.006, sh=0.1, ol=0.55)
    torso = poly([(bx - 0.06, by_ - 0.06), (bx + 0.0, by_ - 0.065), (bx + 0.1, by_ - 0.015), (bx + 0.09, by_ + 0.025), (bx - 0.055, by_ + 0.02)])
    S(cv, torso, '#e4d6b8', bv=0.012, sh=0.35, ol=0.55)
    S(cv, union(line([(bx + 0.06, by_ - 0.03), (bx + 0.035, by_ - 0.11)], 0.024), line([(bx + 0.08, by_ - 0.02), (bx + 0.15, by_ - 0.085)], 0.024)), sk, bv=0.007, sh=0.2, ol=0.55)
    S(cv, ells([(bx + 0.035, by_ - 0.115, 0.016, 0.016), (bx + 0.153, by_ - 0.09, 0.016, 0.016)]), sk, bv=0.005, sh=0, ol=0.55)
    noggin(cv, bx + 0.12, by_ - 0.002, 0.045, sk, d=0, hat=None, expr='laugh')
    tablet(cv, bx - 0.12, by_ - 0.29, 0.055, 0.04, TABC[1], ang=28, sh=0.25)
    cv.over('#7a5a3a', lines([((bx - 0.17, by_ - 0.24), (bx - 0.15, by_ - 0.26)), ((bx - 0.07, by_ - 0.33), (bx - 0.05, by_ - 0.34)),
                              ((bx - 0.13, by_ - 0.12), (bx - 0.16, by_ - 0.13)), ((bx + 0.0, by_ - 0.21), (bx + 0.02, by_ - 0.24))], 0.004) * 0.7)
    cv.add('#fff4d0', rmask(0.3, 0.1, 0.9) ** 2 * 0.15)
    return fin(cv)


ICONS['hz_qh_oldest_joke'] = hz_qh_oldest_joke


# ============================================================== 3. The list of kings (Sumer, about 2000 BC)
def mural_king(cv, x, base, s, robe, cap, skin='#c98a58'):
    """Flat painted king in profile facing right, eye looking down; returns his chin."""
    flat = dict(bevel=0, gloss=0, shadow=0, outline=0.65, ow=0.005, grad=0)
    body = poly([(x - 0.13 * s, base), (x - 0.1 * s, base - 0.6 * s), (x + 0.09 * s, base - 0.6 * s), (x + 0.15 * s, base)])
    cv.shape(body, robe, **flat)
    cv.mul(lines([wavy(x - 0.14 * s, x + 0.16 * s, base - s * k, 0.006 * s, 4) for k in (0.12, 0.24, 0.36, 0.48)], 0.004) * body, 0.3)
    cv.shape(line([(x + 0.06 * s, base - 0.5 * s), (x + 0.2 * s, base - 0.44 * s), (x + 0.24 * s, base - 0.56 * s)], 0.05 * s), skin, **flat)
    cv.shape(union(ell(x + 0.01 * s, base - 0.73 * s, 0.095 * s, 0.115 * s), poly([(x + 0.09 * s, base - 0.76 * s), (x + 0.135 * s, base - 0.71 * s), (x + 0.09 * s, base - 0.69 * s)])), skin, **flat)
    cv.shape(union(ell(x, base - 0.83 * s, 0.11 * s, 0.07 * s) * band(-1, base - 0.8 * s), rect(x - 0.11 * s, base - 0.83 * s, x + 0.105 * s, base - 0.79 * s)), cap, **flat)
    cv.shape(rect(x - 0.112 * s, base - 0.81 * s, x + 0.107 * s, base - 0.795 * s), '#f0c850', **flat)
    ex, ey = x + 0.055 * s, base - 0.745 * s
    cv.shape(ell(ex, ey, 0.032 * s, 0.017 * s), '#f4f0e4', **flat)
    cv.over(INK, ell(ex + 0.006 * s, ey + 0.007 * s, 0.012 * s, 0.01 * s))
    cv.over(INK, line([(ex - 0.03 * s, ey - 0.03 * s), (ex + 0.035 * s, ey - 0.025 * s)], 0.008 * s))
    return (x + 0.055 * s, base - 0.655 * s)


def smooth_path(pts, n=8):
    """Catmull-Rom through pts."""
    out = []
    P = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / float(n)
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    out.append(pts[-1])
    return out


def prism(cv, x0, top, w, h, col='#c8965c'):
    """Tall four-sided clay prism seen corner-on, every face covered in tiny wedge marks."""
    dp = w * 0.55
    front = poly([(x0, top + w * 0.18), (x0 + w, top + w * 0.18), (x0 + w, top + h), (x0, top + h)])
    side = poly([(x0 + w, top + w * 0.18), (x0 + w + dp, top), (x0 + w + dp, top + h - w * 0.18), (x0 + w, top + h)])
    topf = poly([(x0, top + w * 0.18), (x0 + dp, top), (x0 + w + dp, top), (x0 + w, top + w * 0.18)])
    S(cv, union(front, side, topf), col, bv=0.004, sh=0.45, ol=0.55)
    cv.shape(side, darken(col, 0.25), bevel=0.004, gloss=0.1, shadow=0, outline=0.4, ow=0.004)
    cv.shape(topf, lighten(col, 0.18), bevel=0.003, gloss=0.2, shadow=0, outline=0.4, ow=0.004)
    segs = []
    yy = top + w * 0.3
    while yy < top + h - 0.008:
        xx = x0 + 0.006
        while xx < x0 + w - 0.008:
            segs.append(((xx, yy), (xx + 0.006, yy)))
            xx += 0.0105
        xs = x0 + w + 0.004
        while xs < x0 + w + dp - 0.006:
            f_ = (xs - x0 - w) / dp
            yo = yy - w * 0.18 * f_
            segs.append(((xs, yo), (xs + 0.004, yo - 0.002)))
            xs += 0.008
        yy += 0.0105
    cv.mul(lines(segs, 0.0024) * union(front, side), 0.42)
    cv.mul(lines([((x0, y), (x0 + w + dp, y - w * 0.18)) for y in np.arange(top + 0.08, top + h, 0.09)], 0.0025) * front, 0.25)


def hz_qh_king_list():
    cv = Canvas(4103)
    rng = cv.rng
    # mud-brick hall; a lapis-blue painted panel on the back wall, woven rugs hanging at the sides
    cv.fill(vgrad('#c48a58', '#a06a40', 0.0, 0.64))
    cv.mul(lines([((XMIN, y), (XMAX, y)) for y in np.arange(0.03, 0.64, 0.032)], 0.003), 0.12)
    panel = rect(0.15, 0.07, 0.85, 0.555)
    S(cv, rect(0.135, 0.055, 0.865, 0.57), '#e2b84a', bv=0.006, sh=0.35, ol=0.5, gl=0.5)
    cv.shape(panel, vgrad('#2c4c9e', '#1c3274', 0.07, 0.555), bevel=0.004, depth=-1, gloss=0, shadow=0, outline=0.5)
    cv.img = np.clip(cv.img * (1 - 0.1 * panel[..., None] + 0.2 * panel[..., None] * noise(rng, 26, 2)[..., None]), 0, 1)
    for (x0, x1) in ((0.02, 0.12), (0.88, 0.98)):
        rug = rect(x0, 0.08, x1, 0.6)
        S(cv, rug, '#a8302a', bv=0.006, sh=0.35, ol=0.5)
        cv.shape(rug * sub(rect(x0 + 0.01, 0.09, x1 - 0.01, 0.59), rect(x0 + 0.02, 0.1, x1 - 0.02, 0.58)), '#e8c050', bevel=0, shadow=0, outline=0, grad=0)
        lz = polys([[((x0 + x1) / 2, y - 0.04), (x1 - 0.025, y), ((x0 + x1) / 2, y + 0.04), (x0 + 0.025, y)] for y in np.arange(0.15, 0.56, 0.09)])
        cv.shape(lz * rug, '#2a4ea6', bevel=0.002, shadow=0, outline=0.3, ow=0.003)
        S(cv, rect(x0 - 0.008, 0.07, x1 + 0.008, 0.085), '#6a4428', bv=0.004, sh=0.2, ol=0.4)
    # floor of fired brick with a woven rug
    cv.over(vgrad('#a8503a', '#6a2c1e', 0.64, 1.0), band(0.64, 1.1, 1.0))
    cv.mul(lines([((0.5 + (x - 0.5) * 0.35, 0.64), (x, 1.05)) for x in np.arange(-0.6, 1.7, 0.1)], 0.003) * band(0.64, 1.1), 0.18)
    cv.mul(lines([((XMIN, y), (XMAX, y)) for y in (0.67, 0.71, 0.76, 0.82, 0.89, 0.97)], 0.003), 0.18)
    S(cv, band(0.56, 0.645), '#8a3a26', bv=0.004, sh=0.3, ol=0.45)
    rug = poly([(0.22, 0.7), (0.78, 0.7), (0.9, 0.98), (0.1, 0.98)])
    S(cv, rug, '#b83a2c', bv=0.004, sh=0.25, ol=0.45)
    inner = poly([(0.26, 0.72), (0.74, 0.72), (0.84, 0.955), (0.16, 0.955)])
    cv.shape(sub(rug, inner), '#e8c050', bevel=0, shadow=0, outline=0.3, ow=0.003)
    lz = polys([[(x, 0.8), (x + 0.04, 0.84), (x, 0.88), (x - 0.04, 0.84)] for x in np.arange(0.24, 0.8, 0.11)])
    cv.shape(lz * inner, '#2a4ea6', bevel=0.002, shadow=0, outline=0.3, ow=0.003)
    # the painted kings of old
    chins = []
    for (x, robe_c, cap_c) in ((0.3, '#d8a03c', '#3a2a6a'), (0.5, '#e0b04a', '#6a2a2a'), (0.7, '#d09038', '#2a4a3a')):
        chins.append(mural_king(cv, x, 0.545, 0.36, robe_c, cap_c))
    # ... whose painted beards run down the wall and on across the floor, piling up in curls at our feet
    routes = [[(0.0, 0.0), (0.02, 0.1), (0.05, 0.2), (0.06, 0.32), (0.085, 0.42), (0.07, 0.53), (0.055, 0.64)],
              [(0.0, 0.0), (0.004, 0.1), (-0.015, 0.2), (0.005, 0.32), (-0.02, 0.42), (0.01, 0.53), (-0.01, 0.65)],
              [(0.0, 0.0), (-0.02, 0.1), (-0.05, 0.2), (-0.075, 0.32), (-0.095, 0.42), (-0.075, 0.53), (-0.1, 0.64)]]
    for (cx_, cy_), rt in zip(chins, routes):
        pts = smooth_path([(cx_ + dx, cy_ + dy) for (dx, dy) in rt], 6)
        bm = ribbon(pts, 0.036, 0.095)
        S(cv, bm, '#f6f4ec', bv=0.016, sh=0.4, ol=0.55, gl=0.25)
        hairs = []
        for o in (-0.3, 0.0, 0.3):
            hairs.append([(x_ + o * (0.012 + 0.03 * i / len(pts)), y_) for i, (x_, y_) in enumerate(pts)])
        cv.mul(lines(hairs, 0.0028) * bm, 0.2)
        tx_, ty_ = pts[-1]
        curls = union(ring(tx_ - 0.035, ty_ + 0.005, 0.025, 0.018, 0.016), ring(tx_ + 0.035, ty_ + 0.01, 0.025, 0.018, 0.016), ell(tx_, ty_, 0.04, 0.02))
        S(cv, curls, '#f6f4ec', bv=0.008, sh=0.3, ol=0.55, gl=0.25)
    # the young king on his throne, counting on his fingers, worried
    S(cv, rrect(0.845, 0.4, 0.97, 0.93, 0.02), '#c89a3a', bv=0.014, sh=0.4, ol=0.5, gl=0.4)
    S(cv, ell(0.9, 0.4, 0.07, 0.03), '#e8c050', bv=0.01, sh=0.0, ol=0.5, gl=0.6)
    S(cv, rects([(0.69, 0.79, 0.71, 0.92), (0.92, 0.79, 0.94, 0.92)]), '#a87a2a', bv=0.005, sh=0.3, ol=0.5)
    S(cv, rect(0.68, 0.765, 0.95, 0.8), '#d8a840', bv=0.008, sh=0.3, ol=0.5, gl=0.5)
    kg = toon(cv, 0.81, 0.92, 0.54, '#2c4aa0', SKIN[1], d=-1, sit='stool', arm=('@', 0.705, 0.58), arm2=('@', 0.745, 0.615),
              hat=[('hair', '#2a1a10'), ('crown', '#f0c850')], expr='worried', robe=0.08, fringe=True, sleeve=False)
    fingers(cv, kg.hand, 3, 0.54, SKIN[1], ang=95)
    point(cv, kg.hand2, -1, 0.54, SKIN[1], ang=40, L=0.06)
    # the proud scribe presents the tall prism
    sc = toon(cv, 0.15, 0.935, 0.56, '#ece0c4', SKIN[2], d=1, arm=('@', 0.255, 0.52), arm2=('@', 0.25, 0.69),
              hat='bald', hatc='#1e140e', beard='square', beardc='#1e140e', expr='proud', robe=0.03, fringe=True, sleeve=False)
    prism(cv, 0.24, 0.33, 0.065, 0.47, '#c99660')
    S(cv, ells([(0.25, 0.52, 0.02, 0.022), (0.245, 0.69, 0.02, 0.022)]), SKIN[2], bv=0.008, sh=0.15, ol=0.55)
    cv.add('#ffe8b0', rmask(0.5, 0.3, 0.8) ** 2 * 0.15)
    return fin(cv)


ICONS['hz_qh_king_list'] = hz_qh_king_list


# ============================================================== 4. The register of absences (Deir el-Medina, about 1250 BC)
def beer_jar(cv, cx, base, h, w, col='#b8643a'):
    m = union(ell(cx, base - h * 0.48, w * 0.5, h * 0.4), rect(cx - w * 0.2, base - h * 0.96, cx + w * 0.2, base - h * 0.72),
              poly([(cx - w * 0.3, base - h * 0.2), (cx + w * 0.3, base - h * 0.2), (cx + w * 0.1, base), (cx - w * 0.1, base)]))
    S(cv, m, col, bv=w * 0.18, sh=0.35, ol=0.55, gl=0.3)
    cv.mul(lines([((cx - w * 0.5, base - h * y_), (cx + w * 0.5, base - h * y_)) for y_ in (0.55, 0.6)], 0.004) * m, 0.3)
    S(cv, ell(cx, base - h * 0.96, w * 0.27, w * 0.08), darken(col, 0.15), bv=0.004, sh=0, ol=0.5)
    S(cv, ells([(cx + o * w, base - h * 0.98 - abs(o) * 0.0, w * 0.1, w * 0.07) for o in (-0.16, -0.06, 0.05, 0.15)] + [(cx - 0.01, base - h * 1.02, w * 0.12, w * 0.08)]), '#f6ecd0', bv=0.006, sh=0, ol=0.45, gl=0.4)


def scorpion(cv, x, y, s, d=-1, col='#4a2a14'):
    f = lambda dx: x + d * dx * s
    body = union(ell(f(0.0), y, s * 0.16, s * 0.07), ells([(f(-0.16 - 0.07 * k), y - 0.01 * s * k, s * 0.045, s * 0.04) for k in range(4)]),
                 line([(f(-0.38), y - 0.03 * s), (f(-0.44), y - 0.16 * s), (f(-0.36), y - 0.26 * s), (f(-0.26), y - 0.24 * s)], s * 0.05),
                 line([(f(0.12), y - 0.01 * s), (f(0.24), y - 0.06 * s), (f(0.3), y - 0.02 * s)], s * 0.035),
                 line([(f(0.12), y + 0.02 * s), (f(0.24), y + 0.05 * s), (f(0.31), y + 0.03 * s)], s * 0.035),
                 ells([(f(0.32), y - 0.03 * s, s * 0.05, s * 0.03), (f(0.33), y + 0.035 * s, s * 0.05, s * 0.03)]))
    legs = lines([((f(o), y), (f(o - 0.05), y + 0.09 * s)) for o in (-0.08, -0.02, 0.04, 0.1)] + [((f(o), y), (f(o + 0.04), y + 0.1 * s)) for o in (-0.05, 0.07)], s * 0.022)
    S(cv, union(body, legs), col, bv=s * 0.02, sh=0.3, ol=0.55, gl=0.4)
    S(cv, poly([(f(-0.26), y - 0.24 * s), (f(-0.2), y - 0.28 * s), (f(-0.22), y - 0.2 * s)]), '#2a1408', bv=0.002, sh=0, ol=0.5)
    cv.over('#7a5a3a', lines([((f(-0.5), y + 0.06 * s), (f(-0.62), y + 0.06 * s)), ((f(-0.46), y + 0.1 * s), (f(-0.6), y + 0.11 * s))], 0.003) * 0.6)


def hz_qh_tomb_register():
    cv = Canvas(4104)
    rng = cv.rng
    cv.fill(vgrad('#3c7cc4', '#eadcb4', 0.0, 0.24))
    # the cliffs of the valley, banded and glaring in the sun
    cliff = poly([(XMIN - 0.1, 0.56), (XMIN, 0.17), (0.1, 0.12), (0.24, 0.1), (0.4, 0.11), (0.56, 0.075), (0.74, 0.1), (0.92, 0.08), (XMAX + 0.1, 0.13), (XMAX + 0.1, 0.56)], soft=1.5)
    S(cv, cliff, vgrad('#e8b070', '#c27a46', 0.08, 0.56), bv=0.02, sh=0.0, ol=0.45)
    cv.mul(lines([wavy(XMIN, XMAX, y, 0.006, 9) for y in np.arange(0.16, 0.56, 0.045)], 0.004) * cliff, 0.18)
    cv.mul(lines([((x, 0.1), (x + 0.02, 0.56)) for x in (0.08, 0.3, 0.47, 0.66, 0.86)], 0.012) * cliff, 0.25)
    cv.img = np.clip(cv.img * (1 + 0.14 * (noise(rng, 12, 3)[..., None] - 0.5) * cliff[..., None]), 0, 1)
    # the tomb door up in the cliff - empty - with a path climbing to it
    cv.over('#f0d8a8', ribbon([(0.12, 0.56), (0.25, 0.45), (0.38, 0.38), (0.48, 0.33)], 0.03, 0.015) * 0.7)
    S(cv, rect(0.47, 0.17, 0.59, 0.19), '#d8a060', bv=0.004, sh=0.3, ol=0.5)
    cv.shape(rect(0.485, 0.19, 0.575, 0.33), '#1c100a', bevel=0.006, depth=-1, gloss=0, shadow=0, outline=0.55)
    S(cv, union(line([(0.5, 0.325), (0.545, 0.31)], 0.006), ell(0.555, 0.322, 0.012, 0.007)), '#8a6a4a', bv=0.002, sh=0.1, ol=0.45)
    # whitewashed huts of the workmen's village at the foot of the cliffs
    for (x0, x1, top) in ((XMIN, 0.1, 0.44), (0.08, 0.28, 0.47), (0.3, 0.46, 0.45), (0.62, 0.8, 0.46), (0.78, XMAX, 0.43)):
        S(cv, rect(x0, top, x1, 0.6), '#f4f0e6', bv=0.008, sh=0.3, ol=0.5)
        S(cv, rect(x0 - 0.008, top - 0.012, x1 + 0.008, top + 0.008), '#e0d8c8', bv=0.004, sh=0.15, ol=0.45)
        cv.shape(rects([((x0 + x1) / 2 - 0.02, top + 0.06, (x0 + x1) / 2 + 0.02, 0.6)]), '#3a2418', bevel=0.003, depth=-1, shadow=0, outline=0.45)
    # sand of the lane
    cv.over(vgrad('#eed4a2', '#d2a466', 0.58, 1.0), band(0.58, 1.1, 1.0))
    cv.img = np.clip(cv.img * (1 + 0.08 * (noise(rng, 30, 2)[..., None] - 0.5) * band(0.58, 1.1)[..., None]), 0, 1)
    # excuse 1: brewing beer - stirring a huge jar, blissfully happy
    beer_jar(cv, 0.235, 0.87, 0.28, 0.19)
    toon(cv, 0.095, 0.86, 0.46, SKIN[3], SKIN[3], d=1, arm=('@', 0.205, 0.61), arm2=('@', 0.185, 0.665), robe=0.25, waist=True,
         robec='#f2eee2', hat='wig', hatc='#141010', expr='happy', bare_legs=True, sleeve=False)
    S(cv, line([(0.185, 0.55), (0.245, 0.75)], 0.01), '#8a6038', bv=0.003, sh=0.2, ol=0.5)
    S(cv, ells([(0.205, 0.61, 0.018, 0.018), (0.185, 0.665, 0.018, 0.018)]), SKIN[3], bv=0.006, sh=0, ol=0.55)
    S(cv, ells([(0.27, 0.575, 0.008, 0.008), (0.21, 0.56, 0.006, 0.006), (0.255, 0.545, 0.005, 0.005)]), '#f8f0d8', bv=0.002, sh=0, ol=0.4, gl=0.6)
    # excuse 3: a bad eye, bandaged
    bd = toon(cv, 0.71, 0.765, 0.38, SKIN[4], SKIN[4], d=-1, arm=('@', 0.665, 0.6), arm2=12, robe=0.25, waist=True, robec='#f2eee2',
              hat='wig', hatc='#141010', expr='sheepish', bare_legs=True, sleeve=False)
    hx, hy, hr = bd.head
    S(cv, line([(hx - hr * 1.0, hy - hr * 0.55), (hx + hr * 1.0, hy + hr * 0.15)], hr * 0.32), '#f8f6f0', bv=0.003, sh=0.1, ol=0.45)
    S(cv, ell(hx - hr * 0.55, hy - hr * 0.08, hr * 0.3, hr * 0.27), '#fbfaf4', bv=0.005, sh=0.1, ol=0.45)
    # the scribe, reading out the long list from his pottery shard
    toon(cv, 0.375, 0.9, 0.42, SKIN[2], SKIN[2], d=1, sit='cross', arm=('@', 0.445, 0.745), arm2=('@', 0.425, 0.775), hat='wig', hatc='#141010',
         expr='neutral', legc='#f2eee2', sleeve=False)
    shard = poly([(0.425, 0.7), (0.505, 0.69), (0.525, 0.73), (0.505, 0.8), (0.435, 0.81), (0.415, 0.76)])
    S(cv, shard, '#d89a6a', bv=0.006, sh=0.3, ol=0.55)
    cv.over('#5a2a14', lines(scribble(rng, 0.43, 0.705, 0.515, 0.795, rows=5, seg=0.008), 0.0026) * shard * 0.85)
    S(cv, ells([(0.432, 0.755, 0.016, 0.017), (0.51, 0.76, 0.016, 0.017)]), SKIN[2], bv=0.005, sh=0, ol=0.55)
    # the overseer: white kilt, hands on hips, frowning
    toon(cv, 0.545, 0.91, 0.56, SKIN[4], SKIN[4], d=-1, arm=('@', 0.505, 0.665, 'f'), arm2=('@', 0.578, 0.665, 'b'), robe=0.27, waist=True,
         robec='#f6f2e8', hat='wig', hatc='#141010', expr='frown', bare_legs=True, sleeve=False, belt='#c8a040')
    # excuse 2: a scorpion sting - a swollen hand, and the culprit scuttling off
    toon(cv, 0.875, 0.925, 0.42, SKIN[3], SKIN[3], d=-1, sit='stool', arm=('@', 0.795, 0.75), arm2=('@', 0.822, 0.778), robe=0.12,
         waist=True, robec='#f2eee2', hat='wig', hatc='#141010', expr='weary', bare_legs=True, sleeve=False)
    S(cv, rect(0.82, 0.835, 0.935, 0.93), '#c8b49a', bv=0.006, sh=0.3, ol=0.5)
    S(cv, ells([(0.753, 0.725, 0.017, 0.014), (0.748, 0.755, 0.017, 0.014), (0.763, 0.775, 0.015, 0.012)]), '#e8584a', bv=0.006, sh=0, ol=0.55)
    S(cv, ell(0.79, 0.748, 0.048, 0.043), '#e8584a', bv=0.024, sh=0.25, ol=0.6, gl=0.7)
    cv.add('#ff9a90', blur(ell(0.79, 0.748, 0.05, 0.045), 0.014) * 0.45)
    cv.over('#a8281e', union(arc(0.79, 0.748, 0.075, 0.068, 190, 230, 0.005), arc(0.79, 0.748, 0.075, 0.068, 250, 290, 0.005), arc(0.79, 0.748, 0.075, 0.068, 140, 175, 0.005)))
    S(cv, ell(0.822, 0.778, 0.018, 0.017), SKIN[3], bv=0.005, sh=0, ol=0.55)
    scorpion(cv, 0.665, 0.885, 0.17, d=-1, col='#3a1e0e')
    cv.add('#fff0c8', rmask(0.5, 0.0, 1.0) ** 2 * 0.15)
    return fin(cv)


ICONS['hz_qh_tomb_register'] = hz_qh_tomb_register


# ============================================================== 5. The man with no name (Ephesus, 356 BC)
def hz_qh_nameless_arsonist():
    cv = Canvas(4105)
    rng = cv.rng
    cv.fill(vgrad('#05081a', '#1c2858', 0.0, 0.62))
    K.stars(cv, 45, region=lambda x, y: y < 0.36)
    cv.over(vgrad('#2c2a3a', '#14121c', 0.6, 1.0), band(0.6, 1.1, 1.0))
    # the cella behind the columns, still glowing inside
    cella = rect(0.22, 0.3, 0.78, 0.52)
    cv.shape(cella, '#2a1c22', bevel=0, shadow=0, outline=0.3)
    cv.add('#ff6a1a', cella * rmask(0.5, 0.48, 0.3) * 0.7)
    cv.shape(rect(0.45, 0.38, 0.55, 0.52), '#ffb050', bevel=0.004, depth=-1, gloss=0, shadow=0, outline=0.4)
    K.temple(cv, cx=0.5, base=0.605, w=0.66, h=0.44, n=6, col='#aeb2c6', tym='#7c7a92')
    # the scorched roof: soot, embers, a thin column of smoke
    roof = poly([(0.14, 0.297), (0.5, 0.165), (0.86, 0.297)])
    cv.mul(roof * np.clip(noise(rng, 14, 2) * 1.4 - 0.2, 0, 1), 0.75)
    emb = []
    for _ in range(26):
        t = rng.random()
        x = 0.18 + 0.64 * t
        y = 0.297 - (0.132 * (1 - abs(2 * t - 1))) + 0.01 + rng.random() * 0.05
        r_ = 0.004 + 0.006 * rng.random()
        emb.append((x, y, r_, r_ * 0.8))
    em = ells(emb, soft=1.0) * roof
    cv.glow(em, '#ff7a20', 0.02, 0.9)
    cv.add('#ffc060', em)
    sm = [(0.5 + 0.03 * math.sin(i * 0.5) + 0.004 * i, 0.17 - i * 0.012) for i in range(16)]
    smk = ribbon(sm, 0.018, 0.05, soft=2.0)
    cv.over('#6a6878', blur(smk, 0.008) * 0.7)
    cv.add('#ff8a40', blur(smk, 0.01) * vmask(0.05, 0.17) * 0.35)
    # the bucket chain: silhouettes on the roof slopes dousing the last embers, one more climbing the ladder
    bl = ('#ff9a50', 0.0, 1.0, 0.6)
    for (x, d, arm) in ((0.31, 1, (120, 150)), (0.69, -1, (120, 150))):
        t = (x - 0.14) / 0.72
        yb = 0.297 - 0.132 * (1 - abs(2 * t - 1)) + 0.004
        f = toon(cv, x, yb, 0.15, '#2a2430', '#5a4038', d=d, arm=arm, arm2=(100, 140), hat='hair', hatc='#141016', expr='', lit=bl, sh=0.0, hands=False)
        hx_, hy_ = f.hand
        S(cv, rot(poly([(hx_ - 0.014, hy_ - 0.012), (hx_ + 0.014, hy_ - 0.012), (hx_ + 0.01, hy_ + 0.016), (hx_ - 0.01, hy_ + 0.016)]), -d * 120, hx_, hy_), '#7a6048', bv=0.003, sh=0, ol=0.5)
        wx = hx_ + d * 0.02
        wat = union(line(bez((wx, hy_), (wx + d * 0.06, hy_ - 0.02), (wx + d * 0.07, hy_ + 0.06), 10), 0.01),
                    ells([(wx + d * (0.05 + 0.02 * k), hy_ + 0.02 + 0.015 * k, 0.005, 0.006) for k in range(3)]))
        cv.over('#bfe0ff', wat * 0.8)
        K.puff(cv, wx + d * 0.08, hy_ + 0.05, 0.03, n=3, col='#d8dce8', drift=(d * 0.01, -0.02), a=0.7)
    lad = [((0.885, 0.6), (0.835, 0.29)), ((0.915, 0.6), (0.865, 0.29))]
    rungs = [((0.885 - 0.05 * t, 0.6 - 0.31 * t), (0.915 - 0.05 * t, 0.6 - 0.31 * t)) for t in np.linspace(0.05, 0.95, 9)]
    S(cv, lines(lad + rungs, 0.006), '#5a3a22', bv=0.002, sh=0.2, ol=0.4)
    f = toon(cv, 0.87, 0.4, 0.15, '#2a2430', '#5a4038', d=-1, arm=170, arm2=(60, 150), hat='hair', hatc='#141016', expr='', lit=('#ff9a50', -1.0, 0.0, 0.6), sh=0.0, hands=False)
    hx_, hy_ = f.hand
    S(cv, poly([(hx_ - 0.013, hy_ - 0.02), (hx_ + 0.013, hy_ - 0.02), (hx_ + 0.01, hy_ + 0.005), (hx_ - 0.01, hy_ + 0.005)]), '#7a6048', bv=0.003, sh=0, ol=0.5)
    # night: dim the whole background, keep the ember glow
    cv.mul(band(-1, 2), 0.25)
    cv.add('#ff6a20', rmask(0.5, 0.33, 0.5) ** 2 * 0.25)
    # ---- the foreground group, lit by the guard's torch
    tx, ty = 0.33, 0.43
    g1 = toon(cv, 0.2, 0.93, 0.5, '#8a3026', SKIN[2], d=1, arm=('@', tx - 0.01, ty + 0.08), arm2=('@', 0.14, 0.7),
              hat='greek', hatc='#1e1416', expr='bored', robe=0.3, bare_legs=True, sleeve=False, shoe='#4a3020')
    S(cv, line([(0.13, 0.95), (0.145, 0.32)], 0.01), '#6a4a2a', bv=0.003, sh=0.2)
    S(cv, poly([(0.135, 0.33), (0.145, 0.27), (0.155, 0.33)]), '#d8b070', bv=0.004, sh=0, gl=0.6)
    g2 = toon(cv, 0.625, 0.915, 0.48, '#8a3026', SKIN[3], d=-1, arm=('@', 0.57, 0.66), arm2=5,
              hat='greek', hatc='#1e1416', expr='bored', robe=0.3, bare_legs=True, sleeve=False, shoe='#4a3020')
    S(cv, line([(0.57, 0.95), (0.565, 0.3)], 0.01), '#6a4a2a', bv=0.003, sh=0.2)
    S(cv, poly([(0.555, 0.31), (0.565, 0.25), (0.575, 0.31)]), '#d8b070', bv=0.004, sh=0, gl=0.6)
    S(cv, ell(0.57, 0.66, 0.02), SKIN[3], bv=0.006, sh=0)
    # the smug one, thumb to his chest
    me = toon(cv, 0.43, 0.97, 0.52, '#cbb68c', SKIN[1], d=1, arm=('@', 0.455, 0.66, 'd'), arm2=('@', 0.355, 0.75, 'b'),
              hat='hair', hatc='#4a2a14', expr='proud', robe=0.33, bare_legs=True, sleeve=False, shoe='#5a3a22', belt='#6a4a2a')
    point(cv, me.hand, -1, 0.52, SKIN[1], ang=60, L=0.07)
    # the magistrate: stern, palm up - stop talking
    mg = toon(cv, 0.85, 0.97, 0.54, '#ece4d0', SKIN[1], d=-1, arm=(140, 178), arm2=8, robe=0.04,
              hat='bald', hatc='#b0b0b0', expr='stern', sleeve=True)
    cv.shape(ribbon([(0.89, 0.6), (0.85, 0.68), (0.8, 0.78)], 0.035, 0.035) * mg.mask, '#7a2a5a', bevel=0.004, shadow=0, outline=0.3, ow=0.003)
    palm(cv, (mg.hand[0], mg.hand[1] - 0.01), 0.54, SKIN[1], ang=8, d=-1)
    # torchlight: warm on the group, the rest falls into the night
    fg = union(g1.mask, g2.mask, me.mask, mg.mask)
    L = rmask(tx, ty, 0.62)
    cv.mul(fg * (1 - L) ** 1.5, 0.55)
    cv.add('#ff9a48', fg * L ** 2 * 0.35)
    rim(cv, fg, '#ffc070', -1, -0.4, 0.5, 0.006)
    # the torch itself
    S(cv, line([(tx - 0.012, ty + 0.12), (tx, ty + 0.01)], 0.012), '#5a3a1e', bv=0.003, sh=0)
    S(cv, ell(tx - 0.012, ty + 0.085, 0.02), SKIN[2], bv=0.006, sh=0)
    K.flame(cv, tx, ty + 0.015, 0.1)
    cv.add('#ffb050', rmask(tx, ty - 0.03, 0.3) ** 2 * 0.4)
    sparkles(cv, 12, tx - 0.04, ty - 0.14, tx + 0.04, ty - 0.04, '#ffc060', 0.002, 0.004, glow=0.5)
    return fin(cv, vig=0.4)


ICONS['hz_qh_nameless_arsonist'] = hz_qh_nameless_arsonist


# ============================================================== 6. The talking walls (Pompeii, before AD 79)
def heart(x, y, r):
    return union(ell(x - r * 0.5, y, r * 0.56), ell(x + r * 0.5, y, r * 0.56), poly([(x - r * 1.04, y + r * 0.12), (x + r * 1.04, y + r * 0.12), (x, y + r * 1.3)]))


def gladiator(x, y, s, d):
    """Scratched stick gladiator: (line segments, head ring, shield)."""
    segs = [((x, y - 0.55 * s), (x, y - 0.18 * s)), ((x, y - 0.18 * s), (x - 0.13 * s, y)), ((x, y - 0.18 * s), (x + 0.14 * s, y - 0.02 * s)),
            ((x, y - 0.45 * s), (x + d * 0.2 * s, y - 0.58 * s)), ((x + d * 0.2 * s, y - 0.58 * s), (x + d * 0.42 * s, y - 0.74 * s)),
            ((x - 0.07 * s, y - 0.82 * s), (x + 0.08 * s, y - 0.86 * s))]
    return segs, (x, y - 0.67 * s, 0.09 * s), (x - d * 0.13 * s, y - 0.38 * s, 0.11 * s, 0.15 * s)


def hz_qh_wall_writers():
    cv = Canvas(4106)
    rng = cv.rng
    cv.fill(vgrad('#3a78c8', '#a8d4f4', 0.0, 0.12))
    # house fronts: sunny plaster above, Pompeian red below
    cv.over(vgrad('#f4dfae', '#e6c48e', 0.12, 0.62), band(0.12, 1.1))
    cv.img = np.clip(cv.img * (0.93 + 0.12 * noise(rng, 14, 3)[..., None]), 0, 1)
    cv.over(vgrad('#b4442e', '#8e2e20', 0.62, 0.8), band(0.62, 0.8))
    S(cv, band(0.612, 0.628), '#dcc49c', bv=0.004, sh=0.3, ol=0.4)
    S(cv, rect(XMIN, 0.09, XMAX, 0.135), '#b8583a', bv=0.006, sh=0.4, ol=0.45)
    S(cv, ells([(x, 0.135, 0.022, 0.012) for x in np.arange(-0.02, 1.04, 0.045)]), '#c86848', bv=0.006, sh=0.2, ol=0.45)
    # the tavern doorway at the right, with its masonry counter and jars
    S(cv, rect(0.675, 0.335, 0.955, 0.37), '#6a4428', bv=0.005, sh=0.35, ol=0.5)
    cv.shape(rect(0.695, 0.37, 0.935, 0.8), vgrad('#2a1a12', '#140c08', 0.37, 0.8), bevel=0.006, depth=-1, gloss=0, shadow=0, outline=0.5)
    S(cv, ells([(0.75 + 0.06 * k, 0.5, 0.022, 0.05) for k in range(3)]), '#5a3424', bv=0.01, sh=0.2, ol=0.4)
    S(cv, rect(0.695, 0.64, 0.82, 0.8), '#e6dccc', bv=0.006, sh=0.35, ol=0.5)
    cv.shape(ells([(0.725, 0.645, 0.016, 0.006), (0.77, 0.645, 0.016, 0.006)]), '#2a1a12', bevel=0, shadow=0, outline=0.3)
    # election notices painted in big red letters-that-are-not-letters, scribbles scratched in between
    red = '#b62a1e'
    for (x0, y0, x1, y1, n) in ((0.08, 0.165, 0.3, 0.29, 3), (0.34, 0.155, 0.62, 0.245, 2), (0.07, 0.35, 0.27, 0.45, 2),
                                (0.3, 0.47, 0.44, 0.57, 2), (0.72, 0.155, 0.93, 0.28, 2)):
        cv.over(red, lines(scribble(rng, x0, y0, x1, y1, rows=n, amp=(y1 - y0) / n * 0.22, seg=0.016), 0.0085) * 0.88)
    fx0, fy0, fx1, fy1 = 0.42, 0.28, 0.67, 0.44
    cv.over(red, sub(rect(fx0, fy0, fx1, fy1), rect(fx0 + 0.008, fy0 + 0.008, fx1 - 0.008, fy1 - 0.008)) * 0.9)
    cv.over(red, lines(scribble(rng, fx0 + 0.02, fy0 + 0.02, fx1 - 0.02, fy1 - 0.02, rows=3, amp=0.012, seg=0.018), 0.01) * 0.92)
    for (x0, y0, x1, y1) in ((0.31, 0.27, 0.41, 0.33), (0.1, 0.3, 0.26, 0.34), (0.47, 0.47, 0.64, 0.52), (0.08, 0.47, 0.18, 0.52),
                             (0.48, 0.54, 0.63, 0.59), (0.29, 0.38, 0.4, 0.44), (0.72, 0.29, 0.92, 0.32)):
        cv.over('#4a3a32', lines(scribble(rng, x0, y0, x1, y1, rows=2, seg=0.008), 0.0028) * 0.7)
    segs, rings_, shields = [], [], []
    for (x, y, s, d) in ((0.155, 0.6, 0.11, 1), (0.255, 0.6, 0.11, -1), (0.58, 0.215, 0.07, 1)):
        sg, hd, shd = gladiator(x, y, s, d)
        segs += sg
        rings_.append(ring(hd[0], hd[1], hd[2], hd[2], 0.0035))
        rings_.append(ring(shd[0], shd[1], shd[2], shd[3], 0.0035))
    cv.over('#3a2e28', union(lines(segs, 0.0038), *rings_) * 0.8)
    cv.over('#c8241c', union(heart(0.315, 0.345, 0.016), heart(0.665, 0.5, 0.014), heart(0.4, 0.585, 0.012), heart(0.93, 0.33, 0.012)) * 0.9)
    # and a long crack down the most crowded wall
    ck = [(0.38, 0.14), (0.392, 0.2), (0.383, 0.25), (0.398, 0.31), (0.39, 0.36), (0.405, 0.43), (0.398, 0.5), (0.412, 0.56), (0.405, 0.62)]
    cv.over('#3a2418', union(line(ck, 0.006), line([(0.398, 0.31), (0.42, 0.34), (0.43, 0.33)], 0.004), line([(0.39, 0.36), (0.37, 0.4)], 0.004)))
    cv.add('#fff4dc', line([(x + 0.005, y) for (x, y) in ck], 0.003) * 0.5)
    # street of basalt slabs
    cv.over(vgrad('#6a6a72', '#3c3c44', 0.8, 1.0), band(0.8, 1.1, 1.0))
    jl = []
    for i, y in enumerate(np.arange(0.83, 1.0, 0.045)):
        jl.append(((XMIN, y + 0.01 * math.sin(i * 2.1)), (XMAX, y + 0.01 * math.sin(i * 2.1 + 1))))
        for x in np.arange(XMIN + (i % 2) * 0.05, XMAX, 0.1 + 0.02 * (i % 3)):
            jl.append(((x, y), (x + 0.01, y + 0.045)))
    cv.mul(lines(jl, 0.004) * band(0.81, 1.1), 0.35)
    S(cv, band(0.79, 0.818), '#cec6b4', bv=0.004, sh=0.35, ol=0.45)
    # the tired whitewasher, brush and bucket, unsure where to start
    S(cv, poly([(0.08, 0.81), (0.17, 0.81), (0.16, 0.9), (0.09, 0.9)]), '#8a5a32', bv=0.006, sh=0.35, ol=0.55)
    S(cv, ell(0.125, 0.812, 0.045, 0.012), '#f4f4ee', bv=0.004, sh=0, ol=0.45)
    cv.over('#f4f4ee', lines([((0.11, 0.81), (0.105, 0.84)), ((0.15, 0.815), (0.152, 0.85))], 0.006) * 0.9)
    wm = toon(cv, 0.235, 0.965, 0.64, '#f4f2ea', SKIN[2], d=1, arm=('@', 0.34, 0.665), arm2=('@', 0.155, 0.775, 'b'), robe=0.04,
              hat='hair', hatc='#4a2e1a', expr='weary', sleeve=True)
    cv.shape(ribbon([(0.18, 0.53), (0.235, 0.62), (0.29, 0.74)], 0.05, 0.06) * wm.mask, '#e2ddd0', bevel=0.006, gloss=0.2, shadow=0, outline=0.35, ow=0.004)
    cv.mul(lines([((0.2, 0.62), (0.26, 0.8)), ((0.245, 0.64), (0.3, 0.86))], 0.003) * wm.mask, 0.2)
    S(cv, line([(0.155, 0.775), (0.13, 0.805)], 0.005), '#5a3a22', bv=0.001, sh=0, ol=0.4)
    S(cv, line([(0.335, 0.69), (0.42, 0.5)], 0.011), '#9a6a3a', bv=0.003, sh=0.3, ol=0.55)
    S(cv, rot(rrect(0.4, 0.44, 0.45, 0.505, 0.01), -24, 0.425, 0.5), '#f6f6f0', bv=0.008, sh=0.3, ol=0.55)
    S(cv, ell(0.34, 0.665, 0.024, 0.026), SKIN[2], bv=0.008, sh=0, ol=0.55)
    cv.over('#f6f6f0', ells([(0.43, 0.53, 0.004, 0.005), (0.44, 0.56, 0.003, 0.004)]))
    # two cheerful drinkers, cups raised, pointing at the notice
    for (x, b, s, body, sk, hat, hc) in ((0.66, 0.955, 0.5, '#c8782a', SKIN[3], 'hair', '#2a1a10'), (0.85, 0.965, 0.52, '#4a7a9a', SKIN[1], 'curly', '#6a3a1a')):
        f = toon(cv, x, b, s, body, sk, d=-1, arm=(148, 160), arm2=(-140, -168), hat=hat, hatc=hc, expr='cheer', robe=0.3, bare_legs=True, sleeve=False)
        point(cv, f.hand, -1, s, sk, ang=55, L=0.075)
        hx_, hy_ = f.hand2
        S(cv, poly([(hx_ - 0.025, hy_ - 0.065), (hx_ + 0.025, hy_ - 0.065), (hx_ + 0.015, hy_ + 0.004), (hx_ - 0.015, hy_ + 0.004)]), '#d8a050', bv=0.007, sh=0.25, ol=0.6, gl=0.5)
        cv.shape(ell(hx_, hy_ - 0.065, 0.025, 0.008), '#6a1a2a', bevel=0, shadow=0, outline=0.45, ow=0.003)
        S(cv, ell(hx_, hy_ - 0.01, 0.02), sk, bv=0.006, sh=0, ol=0.55)
        cv.over('#7a1a2a', ells([(hx_ + 0.02, hy_ - 0.07, 0.004, 0.006), (hx_ - 0.015, hy_ - 0.075, 0.003, 0.005)]) * 0.9)
    cv.add('#fff0c8', rmask(0.1, 0.0, 1.1) ** 2 * 0.18)
    return fin(cv)


ICONS['hz_qh_wall_writers'] = hz_qh_wall_writers


# ============================================================== 7. The ten-horse race (Olympia, AD 67)
def stands(cv, y, s, xs, rng, cols, cheer=0.5):
    """A row of spectators on a stand: heads and shoulders, half cheering, half holding their heads."""
    groups, heads, hair = {}, [], []
    for i, x in enumerate(xs):
        x = x + (rng.random() - 0.5) * 0.01
        c = cols[i % len(cols)]
        m = poly([(x - 0.3 * s, y + 0.45 * s), (x + 0.3 * s, y + 0.45 * s), (x + 0.24 * s, y - 0.12 * s), (x - 0.24 * s, y - 0.12 * s)])
        hy = y - 0.3 * s
        if rng.random() < cheer:
            for sg in (-1, 1):
                m = union(m, line([(x + sg * 0.2 * s, y - 0.06 * s), (x + sg * 0.36 * s, y - 0.4 * s), (x + sg * 0.32 * s, y - 0.68 * s)], 0.1 * s))
        else:
            for sg in (-1, 1):
                m = union(m, line([(x + sg * 0.2 * s, y - 0.06 * s), (x + sg * 0.42 * s, y - 0.28 * s), (x + sg * 0.1 * s, y - 0.48 * s)], 0.1 * s))
        groups[c] = union(groups[c], m) if c in groups else m
        heads.append((x, hy, 0.15 * s, 0.16 * s))
        hair.append((x, hy - 0.06 * s, 0.155 * s, 0.11 * s))
    for c, m in groups.items():
        S(cv, m, c, bv=0.004, sh=0.2, ol=0.5, ow=0.005)
    S(cv, ells(heads), SKIN[2], bv=0.006, sh=0, ol=0.5, ow=0.005)
    S(cv, ells(hair) * band(-1, y - 0.33 * s), '#3a2416', bv=0.003, sh=0, ol=0.3, ow=0.003)


def hz_qh_emperor_wins_race():
    cv = Canvas(4107)
    rng = cv.rng
    cv.fill(vgrad('#3e82cc', '#e6dcbc', 0.0, 0.2))
    # the stands, three tiers of spectators
    cols = ['#e04a3a', '#f0f0e8', '#3a7ad0', '#e8b030', '#4aa860', '#c858a8', '#f08a30']
    for i, (y, c) in enumerate(((0.155, '#d8ccb0'), (0.245, '#cbbe9e'), (0.335, '#bfb08e'))):
        S(cv, band(y - 0.005, y + 0.09), c, bv=0.004, sh=0.3, ol=0.45)
        stands(cv, y, 0.1 + 0.012 * i, np.arange(0.06 + 0.02 * (i % 2), 0.98, 0.052 - 0.002 * i), rng, cols[i:] + cols[:i], cheer=0.5)
    S(cv, band(0.39, 0.43), '#e8dcc0', bv=0.004, sh=0.35, ol=0.45)
    cv.shape(band(0.395, 0.405), '#b8302a', bevel=0, shadow=0, outline=0.2)
    # the sand of the track
    cv.over(vgrad('#ead09a', '#c9a264', 0.43, 1.0), band(0.43, 1.1, 1.0))
    cv.mul(lines([bez((XMIN, 0.6 + k * 0.08), (0.5, 0.52 + k * 0.08), (XMAX, 0.64 + k * 0.08)) for k in range(4)], 0.004), 0.15)
    # dust cloud and the wreck: a gilded chariot on its side and ten horses in a heap
    dust = ells([(0.04 + 0.065 * k + 0.02 * rng.random(), 0.47 + 0.03 * rng.random(), 0.09, 0.07) for k in range(7)] + [(0.22, 0.43, 0.15, 0.08)], soft=6.0)
    cv.over('#efe0bc', dust * 0.8)
    car = rot(union(rrect(0.11, 0.46, 0.29, 0.57, 0.03), ell(0.29, 0.515, 0.035, 0.055)), 70, 0.2, 0.515)
    S(cv, car, '#e2b440', bv=0.016, sh=0.35, ol=0.55, gl=0.6)
    cv.shape(rot(rect(0.12, 0.485, 0.28, 0.5), 70, 0.2, 0.515), '#a8302a', bevel=0.002, shadow=0, outline=0.3)
    wx, wy, wr = 0.17, 0.39, 0.072
    S(cv, union(ring(wx, wy, wr, wr, 0.013), lines([((wx + wr * math.cos(a), wy + wr * math.sin(a)), (wx - wr * math.cos(a), wy - wr * math.sin(a))) for a in np.linspace(0, math.pi, 4, endpoint=False)], 0.006),
                ell(wx, wy, 0.015)), '#f0c850', bv=0.006, sh=0.35, ol=0.55, gl=0.6)
    cv.over('#7a5a3a', union(arc(wx, wy, wr * 1.3, wr * 1.3, 200, 250, 0.004), arc(wx, wy, wr * 1.3, wr * 1.3, 20, 70, 0.004)) * 0.7)
    horses = [(0.06, 0.68, 0.22, -1, -170, '#8a8a92'), (0.23, 0.72, 0.25, 1, 96, '#3a2c26'),
              (0.15, 0.83, 0.3, -1, 180, '#f2eee6'), (0.37, 0.81, 0.3, -1, -26, '#9a5a32')]
    for (x, b, s, d, ang, col) in horses:
        m, tail = horse_mask(x, b, s, d)
        c = (x, b - s * 0.5)
        m, tail = rot(m, ang, c[0], c[1]), rot(tail, ang, c[0], c[1])
        S(cv, tail, darken(col, 0.45), bv=0.004, sh=0.2, ol=0.5)
        S(cv, m, col, bv=0.014, sh=0.35, ol=0.6, gl=0.3)
        mane = rot(line([(x + d * 0.24 * s, b - s * 0.66), (x + d * 0.31 * s, b - s * 0.86), (x + d * 0.36 * s, b - s * 0.98)], s * 0.05), ang, c[0], c[1])
        cv.shape(mane, darken(col, 0.5), bevel=0.003, gloss=0.2, shadow=0, outline=0.4, ow=0.004)
        ex, ey = rp((x + d * 0.43 * s, b - s * 0.9), c, ang)
        cv.shape(ell(ex, ey, s * 0.04, s * 0.04), '#fbf8f0', bevel=0, shadow=0, outline=0.6, ow=0.003)
        cv.over(INK, ell(ex + 0.004 * (1 if ang % 360 < 180 else -1), ey + 0.003, s * 0.018))
        hooves = []
        for (o, sg) in ((-0.28, 1), (-0.18, -1), (0.15, 1), (0.24, -1)):
            hooves.append(rp((x + d * o * s, b - s * 0.03), c, ang) + (s * 0.035, s * 0.03))
        S(cv, ells(hooves), '#2a2420', bv=0.003, sh=0, ol=0.4)
    S(cv, lines([bez((0.02, 0.6), (0.22, 0.5), (0.44, 0.7)), bez((0.06, 0.78), (0.24, 0.6), (0.42, 0.62)), bez((0.1, 0.55), (0.3, 0.86), (0.46, 0.76))], 0.006), '#6a3a1e', bv=0.002, sh=0.2, ol=0.45)
    S(cv, union(*[star(0.3 + 0.04 * math.cos(a), 0.43 + 0.013 * math.sin(a), 0.011) for a in (0.3, 2.4, 4.4)]), '#ffe060', bv=0.003, sh=0, ol=0.45, gl=0.5)
    cv.over('#efe0bc', ells([(0.06, 0.88, 0.09, 0.035), (0.22, 0.9, 0.11, 0.03), (0.4, 0.92, 0.08, 0.03)], soft=5.0) * 0.6)
    # the judges in white crown the plump, dusty emperor
    hip, la, (ehx, ehy, ehr) = geo(0.635, 0.955, 0.56, 0, 0)
    toon(cv, 0.715, 0.865, 0.58, '#f4f2ea', SKIN[1], d=-1, arm=('@', ehx - 0.042, ehy - ehr * 1.0), arm2=('@', ehx + 0.042, ehy - ehr * 1.05),
         robe=0.03, hat='bald', hatc='#c8c8c8', beard='short', beardc='#d8d8d8', expr='neutral')
    toon(cv, 0.505, 0.89, 0.46, '#f4f2ea', SKIN[2], d=1, arm=('@', 0.55, 0.68), arm2=8, robe=0.03, hat='bald', hatc='#9a9a9a', expr='stern')
    S(cv, line([(0.55, 0.8), (0.56, 0.47)], 0.008), '#5a8a3a', bv=0.002, sh=0.2, ol=0.45)
    S(cv, polys([[(0.56, 0.49 + 0.032 * k), (0.56 - 0.045, 0.46 + 0.032 * k), (0.56 - 0.036, 0.49 + 0.032 * k)] for k in range(5)] +
                [[(0.56, 0.49 + 0.032 * k), (0.56 + 0.045, 0.46 + 0.032 * k), (0.56 + 0.036, 0.49 + 0.032 * k)] for k in range(5)]), '#6aa040', bv=0.003, sh=0.15, ol=0.45)
    S(cv, ell(0.55, 0.68, 0.019), SKIN[2], bv=0.006, sh=0, ol=0.55)
    dv = toon(cv, 0.895, 0.8, 0.46, '#3a9a5a', SKIN[3], d=-1, slim=0.78, arm=('@', 0.845, 0.6), arm2=('@', 0.87, 0.62), hat='cap', hatc='#7a4a28',
              expr='incredulous', robe=0.32, bare_legs=True, sleeve=False)
    toon(cv, 0.82, 0.945, 0.5, '#f4f2ea', SKIN[1], d=-1, arm=('@', 0.775, 0.73), arm2=('@', 0.79, 0.74), robe=0.03, hat='hair', hatc='#d0d0d0', beard='long', beardc='#e0e0e0', expr='neutral')
    em = toon(cv, 0.635, 0.955, 0.56, '#6a2a8a', SKIN[1], d=0, arm=('@', 0.735, 0.44, 'u'), arm2=('@', 0.6, 0.78), girth=1.75, robe=0.04,
              hat='hair', hatc='#3a2416', expr='proud', belt='#e8c050')
    cv.over('#b89a70', em.mask * np.clip((noise(rng, 30, 2) - 0.55) * 4, 0, 1) * 0.55)
    cv.over('#c8a878', ells([(ehx - ehr * 0.5, ehy + ehr * 0.5, ehr * 0.25, ehr * 0.15), (ehx + ehr * 0.6, ehy - ehr * 0.3, ehr * 0.2, ehr * 0.12)]) * 0.6)
    S(cv, ell(0.735, 0.44, 0.024), SKIN[1], bv=0.008, sh=0, ol=0.55)
    wr_ = []
    for a in np.linspace(0, 2 * math.pi, 14, endpoint=False):
        px, py = ehx + ehr * 1.0 * math.cos(a), ehy - ehr * 1.05 + ehr * 0.32 * math.sin(a)
        wr_.append(rot(ell(px, py, ehr * 0.22, ehr * 0.09), -math.degrees(a) + 90, px, py))
    S(cv, union(*wr_), '#5a9a3a', bv=0.004, sh=0.25, ol=0.5, gl=0.4)
    S(cv, ells([(ehx - 0.042, ehy - ehr * 1.0, 0.019, 0.019), (ehx + 0.042, ehy - ehr * 1.05, 0.019, 0.019)]), SKIN[1], bv=0.006, sh=0, ol=0.55)
    S(cv, lines([bez((0.845, 0.6), (0.91, 0.7), (0.99, 0.66)), bez((0.87, 0.62), (0.93, 0.74), (0.99, 0.72))], 0.005), '#5a3018', bv=0.001, sh=0.15, ol=0.4)
    cv.add('#fff6d8', rmask(0.5, 0.0, 1.0) ** 2 * 0.2)
    return fin(cv)


ICONS['hz_qh_emperor_wins_race'] = hz_qh_emperor_wins_race


# ============================================================== 8. The war on the sea (the Channel coast, AD 40)
def legionary(cv, x, base, s, skin, horn=False, spear=True, expr='neutral'):
    f = toon(cv, x, base, s, '#b8342a', skin, d=1, arm=('@', x + 0.19 * s, base - 0.5 * s) if not horn else ('@', x + 0.12 * s, base - 0.86 * s), arm2=4,
             hat='helmet', hatc='#c8302a', expr=expr, robe=0.36, waist=True, robec='#a82e26', bare_legs=True, sleeve=False, shoe='#5a3a20',
             belt='#c8a050', sh=0.2)
    if spear:
        S(cv, line([(x + 0.2 * s, base - 0.02 * s), (x + 0.21 * s, base - 1.28 * s)], max(0.004, 0.022 * s)), '#7a5a3a', bv=0.002, sh=0.15, ol=0.45)
        S(cv, poly([(x + 0.195 * s, base - 1.26 * s), (x + 0.21 * s, base - 1.4 * s), (x + 0.225 * s, base - 1.26 * s)]), '#d8dce4', bv=0.002, sh=0, ol=0.45, gl=0.6)
    sm = rrect(x + 0.07 * s, base - 0.74 * s, x + 0.25 * s, base - 0.2 * s, 0.04 * s)
    S(cv, sm, '#c0302a', bv=0.02 * s, sh=0.25, ol=0.55, gl=0.3)
    cv.shape(sub(sm, rrect(x + 0.09 * s, base - 0.72 * s, x + 0.23 * s, base - 0.22 * s, 0.03 * s)), '#e8c050', bevel=0.002, shadow=0, outline=0.3, ow=0.003)
    S(cv, ell(x + 0.16 * s, base - 0.47 * s, 0.035 * s), '#f0d060', bv=0.01 * s, sh=0, ol=0.45, gl=0.6)
    if horn:
        hx_, hy_ = x + 0.1 * s, base - 0.66 * s
        S(cv, union(ring(hx_, hy_, 0.2 * s, 0.2 * s, 0.035 * s), line([(hx_ - 0.18 * s, hy_ - 0.05 * s), (hx_ + 0.2 * s, hy_ - 0.05 * s)], 0.025 * s)), '#e8b848', bv=0.01 * s, sh=0.2, ol=0.5, gl=0.6)
        S(cv, ell(hx_ + 0.19 * s, hy_ - 0.24 * s, 0.07 * s, 0.05 * s), '#f0c858', bv=0.01 * s, sh=0, ol=0.5, gl=0.6)
    return f


def hz_qh_seashell_war():
    cv = Canvas(4108)
    rng = cv.rng
    cv.fill(vgrad('#8a949c', '#d4d8d8', 0.0, 0.42))
    n = noise(rng, 4, 3)
    cv.over('#eef0f0', np.clip((n - 0.5) * 3, 0, 1) * vmask(0.45, 0.0) * 0.5)
    cv.over('#6a747c', np.clip((0.45 - n) * 3, 0, 1) * vmask(0.4, 0.0) * 0.35)
    hz_ = 0.4
    # the headland with the tall stone lighthouse, at the left
    head = poly([(XMIN - 0.1, 0.44), (XMIN - 0.1, 0.33), (0.02, 0.31), (0.12, 0.335), (0.24, 0.34), (0.33, 0.42), (0.36, 0.44)], soft=1.2)
    S(cv, head, vgrad('#6a7068', '#4a5048', 0.3, 0.44), bv=0.012, sh=0.2, ol=0.45)
    cv.over('#7a8a5a', head * band(0.3, 0.345) * 0.7)
    for k, (w, hh) in enumerate(((0.072, 0.05), (0.064, 0.047), (0.056, 0.044), (0.048, 0.041), (0.04, 0.038))):
        y1 = 0.335 - sum(h_ for (_, h_) in ((0.072, 0.05), (0.064, 0.047), (0.056, 0.044), (0.048, 0.041), (0.04, 0.038))[:k])
        y0 = y1 - hh
        S(cv, rect(0.15 - w / 2, y0, 0.15 + w / 2, y1), '#cac2b2', bv=0.006, sh=0.3, ol=0.5)
        S(cv, rect(0.15 - w / 2 - 0.004, y0 - 0.004, 0.15 + w / 2 + 0.004, y0 + 0.004), '#b4ac9c', bv=0.002, sh=0.1, ol=0.4)
        cv.shape(rects([(0.15 + o * w * 0.25 - 0.004, y0 + hh * 0.35, 0.15 + o * w * 0.25 + 0.004, y0 + hh * 0.75) for o in (-1, 0, 1)]), '#3a3a3a', bevel=0, shadow=0, outline=0.3)
    K.flame(cv, 0.15, 0.12, 0.055)
    K.puff(cv, 0.17, 0.08, 0.03, n=4, col='#a8a8a8', drift=(0.02, -0.02), a=0.6)
    # the grey sea rolling in along a diagonal shore
    shore = [(0.3, 0.44), (0.5, 0.5), (0.66, 0.57), (0.82, 0.66), (0.98, 0.79), (XMAX + 0.1, 0.86)]
    sea = poly([(0.3, hz_), (XMAX + 0.1, hz_)] + shore[::-1], soft=1.0)
    sea = union(sea, band(hz_, 0.44) * hmask(0.28, 0.32))
    cv.over(vgrad('#8aa4a0', '#55706c', hz_, 0.85), sea)
    for k in range(1, 6):
        off = k * 0.045
        wl = [(x - off * 0.6, y - off) for (x, y) in shore]
        cv.add('#eef4f2', line(wl, 0.006 - k * 0.0006) * sea * (0.55 - 0.07 * k))
    cv.over('#f4f8f6', line(shore, 0.012) * 0.85)
    # the beach
    beach = sub(band(0.43, 1.1, 1.0), sea)
    cv.over(vgrad('#c8c2b0', '#8e8878', 0.44, 1.0), beach)
    cv.img = np.clip(cv.img * (1 + 0.1 * (noise(rng, 40, 2)[..., None] - 0.5) * beach[..., None]), 0, 1)
    # standards and a catapult behind the battle lines
    for x in (0.16, 0.37):
        S(cv, line([(x, 0.56), (x, 0.24)], 0.006), '#6a4a2a', bv=0.002, sh=0.2, ol=0.45)
        S(cv, line([(x - 0.035, 0.27), (x + 0.035, 0.27)], 0.005), '#6a4a2a', bv=0.001, sh=0.1, ol=0.4)
        S(cv, rect(x - 0.032, 0.272, x + 0.032, 0.33), '#c8302a', bv=0.006, sh=0.2, ol=0.5)
        cv.shape(band(0.322, 0.33) * rect(x - 0.032, 0.272, x + 0.032, 0.33), '#e8c050', bevel=0, shadow=0, outline=0)
        S(cv, ell(x, 0.235, 0.012), '#e8c050', bv=0.004, sh=0, ol=0.45, gl=0.6)
    S(cv, union(lines([((0.0, 0.53), (0.04, 0.44)), ((0.08, 0.53), (0.04, 0.44)), ((-0.01, 0.53), (0.09, 0.53))], 0.008), line([(0.02, 0.51), (0.09, 0.4)], 0.007)), '#7a5530', bv=0.002, sh=0.2, ol=0.45)
    S(cv, ell(0.09, 0.395, 0.014, 0.01), '#6a4a2a', bv=0.003, sh=0, ol=0.45)
    # the army in perfect lines, facing the waves
    for i, x in enumerate(np.arange(0.05, 0.47, 0.055)):
        legionary(cv, x, 0.565, 0.2, SKIN[i % 4], expr='neutral')
    for i, x in enumerate(np.arange(0.035, 0.45, 0.075)):
        legionary(cv, x, 0.665, 0.25, SKIN[(i + 2) % 4], horn=(i == 3), spear=(i != 3), expr='neutral')
    # the front rank bends down and fills its helmets with seashells
    sh_pts = []
    for (x, y) in [(0.08 + 0.85 * rng.random(), 0.8 + 0.14 * rng.random()) for _ in range(16)] + [(0.25, 0.86), (0.44, 0.87), (0.6, 0.9)]:
        if not (0.62 < x < 0.85 and y > 0.84):
            sh_pts.append((x, y, 0.012 + 0.006 * rng.random()))
    shells(cv, sh_pts, rng)
    for i, x in enumerate((0.09, 0.27, 0.45)):
        crouch_figure(cv, x, 0.885, 0.38, '#b8342a', SKIN[(i + 1) % 4], 1, 'hair', ['#3a2416', '#6a3a1a', '#1e140e'][i], 'neutral', rng)
    # the ruler in purple points triumphantly at the sea
    rl = toon(cv, 0.73, 0.9, 0.62, '#d8b050', SKIN[1], d=1, arm=(118, 112), arm2=('@', 0.69, 0.66, 'b'), hat=[('hair', '#3a2416'), ('wreath', '#5a8a3a')],
              expr='proud', robe=0.33, waist=True, robec='#b8302a', bare_legs=True, sleeve=False, cape='#6a2a8a', belt='#8a5a2a', shoe='#5a3a20')
    point(cv, rl.hand, 1, 0.62, SKIN[1], ang=28, L=0.08)
    return fin(cv)


ICONS['hz_qh_seashell_war'] = hz_qh_seashell_war


# ============================================================== 9. The letter of the priest-king (about 1165)
def mappa(cv, cx, cy, r, ang):
    """Round medieval world map: the ocean ring, three lands split by a T of water; tilted by ang."""
    R_ = (lambda m: rot(m, ang, cx, cy)) if ang else (lambda m: m)
    disc = ell(cx, cy, r)
    S(cv, disc, '#efe2bc', bv=0.012, sh=0.45, ol=0.6)
    inner = ell(cx, cy, r * 0.8)
    cv.shape(sub(ell(cx, cy, r * 0.9), inner), '#4a7ac0', bevel=0.004, shadow=0, outline=0.35, ow=0.003)
    cv.shape(R_(pie(cx, cy, r * 0.8, 180, 360)) * inner, '#8ab060', bevel=0.004, gloss=0.2, shadow=0, outline=0.3, ow=0.003)
    cv.shape(R_(pie(cx, cy, r * 0.8, 90, 180)) * inner, '#d8b866', bevel=0.004, gloss=0.2, shadow=0, outline=0.3, ow=0.003)
    cv.shape(R_(pie(cx, cy, r * 0.8, 0, 90)) * inner, '#cc8a62', bevel=0.004, gloss=0.2, shadow=0, outline=0.3, ow=0.003)
    cv.shape(R_(union(rect(cx - r * 0.8, cy - r * 0.04, cx + r * 0.8, cy + r * 0.04), rect(cx - r * 0.04, cy, cx + r * 0.04, cy + r * 0.8))) * inner, '#4a7ac0', bevel=0, shadow=0, outline=0.3, ow=0.003)
    mk = [R_(poly([(cx + dx * r - r * 0.06, cy + dy * r), (cx + dx * r, cy + dy * r - r * 0.12), (cx + dx * r + r * 0.06, cy + dy * r)])) for (dx, dy) in ((-0.3, -0.35), (0.25, -0.45), (-0.4, 0.4), (0.4, 0.35))]
    cv.over('#5a4030', union(*mk) * 0.8)
    cv.over('#c8302a', R_(ell(cx, cy - r * 0.15, r * 0.05)))


def hz_qh_prester_john():
    cv = Canvas(4109)
    rng = cv.rng
    cv.fill(vgrad('#6c6274', '#4c4456', 0.0, 0.5))
    cv.mul(lines([((XMIN, y), (XMAX, y)) for y in np.arange(0.05, 0.5, 0.05)], 0.003), 0.2)
    cv.mul(lines([((x + (0.04 if int(y * 20) % 2 else 0), y), (x + (0.04 if int(y * 20) % 2 else 0), y + 0.05)) for y in np.arange(0.0, 0.5, 0.05) for x in np.arange(XMIN, XMAX, 0.08)], 0.003), 0.15)
    # three tapestries, red and blue, with gold borders and gold motifs
    for (x0, x1, col) in ((0.06, 0.3, '#9a2430'), (0.37, 0.63, '#24408e'), (0.7, 0.94, '#9a2430')):
        tp = rect(x0, 0.06, x1, 0.43)
        S(cv, tp, col, bv=0.006, sh=0.45, ol=0.5)
        cv.shape(sub(tp, rect(x0 + 0.012, 0.072, x1 - 0.012, 0.418)), '#e2b84a', bevel=0.002, gloss=0.4, shadow=0, outline=0.2)
        cx_ = (x0 + x1) / 2
        inner = rect(x0 + 0.02, 0.085, x1 - 0.02, 0.405)
        lat = lines([((x0 - 0.4 + 0.045 * k, 0.04), (x0 + 0.045 * k, 0.44)) for k in range(20)] + [((x0 + 0.045 * k, 0.04), (x0 - 0.4 + 0.045 * k, 0.44)) for k in range(20)], 0.0035)
        cv.shape(lat * inner, '#d8a840', bevel=0, gloss=0.3, shadow=0, outline=0.15, ow=0.002)
        S(cv, ell(cx_, 0.245, 0.058, 0.066), '#e2b84a', bv=0.01, sh=0.25, ol=0.5, gl=0.5)
        S(cv, ell(cx_, 0.245, 0.04, 0.047), '#24408e' if col == '#9a2430' else '#9a2430', bv=0.008, sh=0, ol=0.4, gl=0.4)
        S(cv, star(cx_, 0.245, 0.032, 8, 0.5), '#e2b84a', bv=0.004, sh=0, ol=0.35, gl=0.6)
        cv.shape(ells([(x, y, 0.008, 0.008) for x in (x0 + 0.03, x1 - 0.03) for y in (0.1, 0.39)]), '#e2b84a', bevel=0.003, gloss=0.5, shadow=0, outline=0.3)
        S(cv, line([(x0 - 0.01, 0.055), (x1 + 0.01, 0.055)], 0.008), '#7a5a30', bv=0.002, sh=0.25, ol=0.45)
        S(cv, polys([[(x, 0.43), (x - 0.006, 0.445), (x, 0.46), (x + 0.006, 0.445)] for x in np.linspace(x0 + 0.02, x1 - 0.02, 6)]), '#e2b84a', bv=0.002, sh=0.1, ol=0.4)
    # tiled floor in perspective
    yy = np.maximum(YN - 0.36, 0.02)
    chk = ((np.floor((XN - 0.5) / yy * 1.6) + np.floor(1.0 / yy * 0.7)) % 2)[..., None]
    floor = np.where(chk > 0.5, C('#c8b48a'), C('#7a2e2c')) * (0.75 + 0.35 * np.clip((YN - 0.5) / 0.5, 0, 1))[..., None]
    cv.over(floor, band(0.5, 1.1, 0.8))
    cv.mul(band(0.495, 0.51, 1.0), 0.4)
    # the empty throne at the back
    S(cv, rrect(0.455, 0.3, 0.545, 0.5, 0.01), '#d8a840', bv=0.008, sh=0.35, ol=0.5, gl=0.5)
    S(cv, rect(0.465, 0.42, 0.535, 0.45), '#9a2430', bv=0.004, sh=0, ol=0.45)
    # the enormously long letter, unrolled across the floor toward us
    L_ = lambda y: 0.07 + (y - 0.52) * 0.62
    letter = poly([(0.5 - L_(0.52), 0.52), (0.5 + L_(0.52), 0.52), (0.5 + L_(1.04), 1.04), (0.5 - L_(1.04), 1.04)])
    S(cv, letter, vgrad('#e8d6aa', '#f6eac8', 0.52, 1.0), bv=0.006, sh=0.35, ol=0.45)
    for f_ in (0.86, -0.86):
        cv.over('#b8302a', line([(0.5 + f_ * L_(0.52), 0.52), (0.5 + f_ * L_(1.04), 1.04)], 0.006) * letter * 0.8)
        cv.over('#2a4a9a', line([(0.5 + f_ * 0.78 * L_(0.52), 0.52), (0.5 + f_ * 0.78 * L_(1.04), 1.04)], 0.004) * letter * 0.7)
    S(cv, rrect(0.42, 0.505, 0.58, 0.535, 0.012), '#ecdcb0', bv=0.008, sh=0.3, ol=0.5)
    txt = []
    for (y0, y1) in ((0.6, 0.625), (0.715, 0.735), (0.85, 0.87)):
        w_ = L_(y1) * 0.7
        txt += scribble(rng, 0.5 - w_, y0, 0.5 + w_, y1, rows=2, seg=0.008 + 0.01 * (y0 - 0.5))
    cv.over('#6a4a30', lines(txt, 0.0028) * 0.7)
    # marvels painted in the letter: a palace of crystal, a fountain, a lizard happy in flames, a river of jewels
    pal = union(*[poly([(0.5 + dx - 0.008, 0.59), (0.5 + dx - 0.008, 0.59 - h), (0.5 + dx, 0.59 - h - 0.018), (0.5 + dx + 0.008, 0.59 - h), (0.5 + dx + 0.008, 0.59)]) for (dx, h) in ((-0.03, 0.02), (-0.012, 0.035), (0.008, 0.045), (0.028, 0.025))])
    S(cv, pal, '#d8f0ff', bv=0.004, sh=0.15, ol=0.45, gl=0.8)
    cv.add('#ffffff', pal * hmask(0.47, 0.52) * 0.3)
    S(cv, ell(0.5, 0.685, 0.05, 0.014), '#8aa0b8', bv=0.004, sh=0.2, ol=0.45)
    cv.shape(ell(0.5, 0.682, 0.042, 0.009), '#6ab0e8', bevel=0.002, gloss=0.6, shadow=0, outline=0.3)
    S(cv, union(line([(0.5, 0.68), (0.5, 0.64)], 0.006), arc(0.485, 0.65, 0.015, 0.015, 180, 270, 0.004), arc(0.515, 0.65, 0.015, 0.015, 270, 360, 0.004)), '#a8d8ff', bv=0.002, sh=0, ol=0.35, gl=0.6)
    K.flame(cv, 0.5, 0.81, 0.07, glow=True)
    lz = union(ell(0.5, 0.775, 0.026, 0.011), line([(0.475, 0.778), (0.455, 0.79), (0.445, 0.78)], 0.007), ell(0.525, 0.768, 0.012, 0.01),
               lines([((0.49, 0.78), (0.485, 0.792)), ((0.51, 0.78), (0.515, 0.792))], 0.005))
    S(cv, lz, '#4ab84a', bv=0.005, sh=0.15, ol=0.55, gl=0.4)
    cv.over(INK, union(ell(0.527, 0.765, 0.0025), arc(0.528, 0.77, 0.006, 0.004, 20, 160, 0.0025)))
    rv = ribbon([(0.5 - L_(0.915) * 0.8, 0.92), (0.45, 0.905), (0.5, 0.925), (0.55, 0.905), (0.5 + L_(0.915) * 0.8, 0.92)], 0.04, 0.04)
    S(cv, rv, '#3a7ac8', bv=0.008, sh=0.15, ol=0.45, gl=0.4)
    gem_cols = ('#ff4a5a', '#5aff7a', '#ffffff', '#c870ff', '#ffd040')
    for i in range(18):
        gx = 0.5 - L_(0.915) * 0.75 + L_(0.915) * 1.5 * rng.random()
        gy = 0.912 + 0.018 * rng.random()
        cv.shape(regpoly(gx, gy, 0.007, 5, rng.random()), gem_cols[i % 5], bevel=0.003, gloss=0.9, shadow=0, outline=0.4, ow=0.003)
    sparkles(cv, 10, 0.5 - L_(0.9) * 0.7, 0.9, 0.5 + L_(0.9) * 0.7, 0.935, '#ffffff', 0.002, 0.004, glow=0.6)
    # courtiers crowd round on both sides, and the king himself, amazed
    for (x, b, s, d, body, hat, hc, ex) in ((0.33, 0.66, 0.3, 1, '#3a7a4a', 'hood', '#9a2430', 'amazed'), (0.67, 0.66, 0.3, -1, '#7a3a8a', 'cap', '#2a2a3a', 'amazed'),
                                           (0.235, 0.71, 0.33, 1, '#c8a040', 'bonnet', '#f4f0e6', 'amazed'), (0.78, 0.71, 0.33, -1, '#2a4a8a', 'hair', '#a0a0a0', 'grin'),
                                           (0.89, 0.76, 0.36, -1, '#a83030', [('hair', '#5a3a20'), ('crown', '#f0c850')], None, 'amazed')):
        toon(cv, x, b, s, body, SKIN[int(x * 10) % 3], d=d, lean=16, arm=(70, 110), arm2=20, hat=hat, hatc=hc, expr=ex, robe=0.03, look=-1)
    # in front, a scholar turns his world map this way and that: the kingdom is nowhere on it
    sc = toon(cv, 0.15, 1.02, 0.66, '#2a2a4a', SKIN[1], d=1, arm=('@', 0.215, 0.62), arm2=('@', 0.235, 0.8), robe=0.03, hat='hood', hatc='#6a2a2a',
              expr='puzzled', look=1)
    mappa(cv, 0.335, 0.705, 0.13, 28)
    S(cv, ells([(0.215, 0.62, 0.024, 0.026), (0.235, 0.8, 0.024, 0.026)]), SKIN[1], bv=0.008, sh=0.15, ol=0.55)
    cv.over('#f4e8c8', union(arc(0.335, 0.705, 0.165, 0.165, 290, 340, 0.005), arc(0.335, 0.705, 0.165, 0.165, 110, 160, 0.005)) * 0.8)
    return fin(cv)


ICONS['hz_qh_prester_john'] = hz_qh_prester_john


# ============================================================== 10. The dancing summer (Strasbourg, 1518)
def hz_qh_dancing_plague():
    cv = Canvas(4110)
    rng = cv.rng
    cv.fill(vgrad('#f6e2a0', '#fff6d8', 0.0, 0.3))
    cv.add('#ffffff', rmask(0.9, 0.0, 0.45) ** 2 * 0.7)
    # tall half-timbered houses around the square
    timber_house(cv, -0.08, 0.2, 0.26, 0.64, wall='#f2e6cc', roof='#a8442c')
    timber_house(cv, 0.2, 0.46, 0.2, 0.62, wall='#f4ecd6', roof='#b85030')
    timber_house(cv, 0.46, 0.66, 0.28, 0.62, wall='#ead8bc', roof='#9a3c28')
    timber_house(cv, 0.66, 1.06, 0.18, 0.64, wall='#f6eedc', roof='#b04a2e', door=False)
    # the councillor and two physicians on a balcony, nodding approvingly
    for (x, body, hat, hc, ex) in ((0.735, '#1e1c22', 'kerchief', '#141218', 'smug'), (0.835, '#24222a', 'cap', '#141218', 'happy'), (0.925, '#a8302a', 'cap', '#2a2228', 'smug')):
        f = toon(cv, x, 0.42, 0.3, body, SKIN[1], d=-1, lean=8, arm=(55, 110) if x < 0.8 else 20, arm2=15, hat=hat, hatc=hc, expr=ex, robe=0.02)
        if x > 0.9:
            cv.shape(arc(x - 0.008, 0.215, 0.032, 0.03, 20, 160, 0.006), '#e8c050', bevel=0.002, gloss=0.6, shadow=0, outline=0.3, ow=0.003)
        if x < 0.8:
            point(cv, f.hand, -1, 0.3, SKIN[1], ang=70, L=0.06)
    S(cv, rect(0.68, 0.405, 0.99, 0.425), '#6a4228', bv=0.004, sh=0.4, ol=0.5)
    S(cv, union(rect(0.68, 0.345, 0.99, 0.358), rects([(x - 0.005, 0.355, x + 0.005, 0.41) for x in np.arange(0.69, 0.99, 0.025)])), '#7a5030', bv=0.003, sh=0.3, ol=0.45)
    # the cobbled square
    cv.over(vgrad('#b8a888', '#8a7a60', 0.62, 1.0), band(0.62, 1.1, 1.0))
    cob = []
    y = 0.63
    while y < 1.02:
        r = 0.006 + (y - 0.62) * 0.03
        for x in np.arange(XMIN + rng.random() * r * 2, XMAX, r * 2.3):
            cob.append((x + (rng.random() - 0.5) * r * 0.5, y, r, r * 0.6))
        y += r * 1.35
    S(cv, ells(cob), '#c2b294', bv=0.004, sh=0.15, ol=0.35, ow=0.004, gl=0.25)
    # the hastily built stage, the hired pipers and drummer playing with grim determination
    S(cv, rects([(0.06, 0.6, 0.08, 0.72), (0.33, 0.6, 0.35, 0.72), (0.06, 0.66, 0.35, 0.67)]), '#7a5432', bv=0.003, sh=0.3, ol=0.45)
    S(cv, rect(0.04, 0.55, 0.37, 0.61), '#a8784a', bv=0.006, sh=0.4, ol=0.5)
    cv.mul(lines([((x, 0.56), (x, 0.61)) for x in np.arange(0.06, 0.37, 0.03)], 0.003) * rect(0.04, 0.55, 0.37, 0.61), 0.25)
    pp = toon(cv, 0.13, 0.555, 0.32, '#3a6a3a', SKIN[2], d=1, arm=('@', 0.205, 0.43), arm2=('@', 0.185, 0.41), hat='cap', hatc='#a8302a', expr='grim', legc='#d8c8a0')
    hx_, hy_, hr_ = pp.head
    S(cv, ribbon([(hx_ + hr_ * 0.6, hy_ + hr_ * 0.5), (0.21, 0.44), (0.235, 0.5)], 0.008, 0.022), '#6a4022', bv=0.003, sh=0.2, ol=0.5)
    S(cv, ells([(0.205, 0.43, 0.012, 0.012), (0.185, 0.41, 0.012, 0.012)]), SKIN[2], bv=0.004, sh=0, ol=0.5)
    dm = toon(cv, 0.28, 0.555, 0.32, '#7a3a2a', SKIN[3], d=1, arm=(150, 165), arm2=('@', 0.32, 0.47), hat='flatcap', hatc='#3a3a4a', expr='grim', legc='#3a3a4a')
    S(cv, union(rect(0.29, 0.43, 0.345, 0.5), ell(0.3175, 0.5, 0.0275, 0.01)), '#c8463a', bv=0.006, sh=0.25, ol=0.5)
    S(cv, ell(0.3175, 0.43, 0.0275, 0.01), '#f0e8d0', bv=0.003, sh=0, ol=0.45)
    cv.shape(lines([((0.29, 0.44), (0.345, 0.49)), ((0.345, 0.44), (0.29, 0.49))], 0.003), '#f0e0b0', bevel=0, shadow=0, outline=0.2)
    S(cv, line([dm.hand, (dm.hand[0] + 0.03, dm.hand[1] - 0.04)], 0.005), '#5a3a20', bv=0.001, sh=0.1, ol=0.4)
    # the dancers, wild and weary: arms up, legs kicking, one fast asleep on his feet
    toon(cv, 0.12, 0.95, 0.48, '#c83a32', SKIN[1], d=1, arm=165, arm2=148, leg=(70, 10), robe=0.12, hat='scarf', hatc='#f2eee2', expr='wild', bare_legs=True)
    toon(cv, 0.33, 0.87, 0.42, '#7a5a3a', SKIN[2], d=-1, arm=(120, 160), arm2=(60, 20), leg=(60, -10), lean=-6, hat='bald', hatc='#e8e8e8',
         beard='short', beardc='#ececec', expr='weary', legc='#4a4a3a')
    toon(cv, 0.475, 0.975, 0.3, '#e8c040', SKIN[0], d=1, arm=172, arm2=165, leg=(50, -30), leg2=(-30, 20), hat='hair', hatc='#c89040', expr='cheer', bare_legs=True)
    sl = toon(cv, 0.615, 0.915, 0.46, '#5a6a8a', SKIN[1], d=-1, arm=6, arm2=4, lean=-6, hat='cap', hatc='#2a3a5a', expr='sleep', legc='#3a3a4a')
    hx_, hy_, hr_ = sl.head
    S(cv, ell(hx_ - hr_ * 1.25, hy_ + hr_ * 0.2, hr_ * 0.48), '#dcf2ff', bv=0.006, sh=0, ol=0.45, gl=0.9)
    cv.add('#ffffff', ell(hx_ - hr_ * 1.38, hy_ + hr_ * 0.05, hr_ * 0.12) * 0.8)
    toon(cv, 0.8, 0.97, 0.5, '#4a8a3a', SKIN[3], d=-1, arm=(168, 178), arm2=(-160, -176), leg=(75, 5), girth=1.5, hat='hair', hatc='#2a1a10', expr='wild', legc='#6a4a2a')
    toon(cv, 0.915, 0.84, 0.38, '#3a5aa8', SKIN[1], d=-1, arm=(95, 80), arm2=(85, 100), robe=0.1, hat='bun', hatc='#8a4a1a', expr='weary', bare_legs=True)
    cv.add('#fff0c0', rmask(0.9, 0.05, 1.2) ** 2 * 0.2)
    return fin(cv)


ICONS['hz_qh_dancing_plague'] = hz_qh_dancing_plague


# ============================================================== 11. The soup kettle (the Scheldt, 1784)
def kettle(cv, cx, cy, r, ang):
    """Big brass soup kettle (round belly, rim, bail handle) tilted by ang; returns (mouth point, body mask)."""
    R_ = lambda m: rot(m, ang, cx, cy)
    S(cv, R_(arc(cx, cy - r * 0.5, r * 0.95, r * 0.95, 195, 345, r * 0.07)), '#7a5a28', bv=0.003, sh=0.3, ol=0.55)
    body = R_(union(ell(cx, cy + r * 0.05, r, r * 0.88) * band(cy - r * 0.2, 9), rect(cx - r * 0.99, cy - r * 0.5, cx + r * 0.99, cy + r * 0.06)))
    S(cv, body, '#dca43a', bv=r * 0.45, sh=0.4, ol=0.6, gl=0.9)
    cv.add('#fff4c0', R_(ell(cx - r * 0.45, cy - r * 0.05, r * 0.18, r * 0.42)) * 0.55)
    S(cv, R_(ell(cx, cy - r * 0.5, r * 1.02, r * 0.2)), '#f2c860', bv=r * 0.08, sh=0, ol=0.55, gl=0.7)
    cv.shape(R_(ell(cx, cy - r * 0.5, r * 0.88, r * 0.13)), '#a85a1c', bevel=0.004, depth=-1, gloss=0.3, shadow=0, outline=0.4)
    hp = rp((cx - r * 0.42, cy + r * 0.32), (cx, cy), ang)
    cv.shape(ell(hp[0], hp[1], r * 0.1, r * 0.11), '#2a1408', bevel=0.003, depth=-1, shadow=0, outline=0.5)
    return rp((cx, cy - r * 0.5), (cx, cy), ang), hp, body


def hz_qh_kettle_war():
    cv = Canvas(4111)
    rng = cv.rng
    cv.fill(vgrad('#7a8488', '#c4ccc8', 0.0, 0.42))
    n = noise(rng, 5, 3)
    cv.over('#e4e8e6', np.clip((n - 0.52) * 3, 0, 1) * vmask(0.45, 0.0) * 0.45)
    cv.over('#5a6468', np.clip((0.42 - n) * 3, 0, 1) * vmask(0.42, 0.0) * 0.3)
    K.sea(cv, '#5e7c70', horizon=0.42, glint='#dfe8e0', waves=0.35)
    # the low far bank with a windmill
    bank = poly([(XMIN - 0.1, 0.425), (0.3, 0.418), (0.7, 0.414), (XMAX + 0.1, 0.42), (XMAX + 0.1, 0.43), (XMIN - 0.1, 0.432)], soft=1.0)
    cv.over('#5a6a50', bank)
    S(cv, union(poly([(0.84, 0.418), (0.85, 0.385), (0.86, 0.385), (0.87, 0.418)]), lines([((0.82, 0.37), (0.89, 0.4)), ((0.82, 0.4), (0.89, 0.37))], 0.004)), '#4a4440', bv=0.001, sh=0, ol=0.3)
    # the stout warship, a single small puff of smoke at one gun port
    wx, wy, ws = 0.26, 0.5, 0.28
    hull = poly([(wx - ws * 0.52, wy - ws * 0.22), (wx + ws * 0.58, wy - ws * 0.2), (wx + ws * 0.46, wy), (wx - ws * 0.44, wy)])
    for (o, h) in ((-0.28, 0.95), (0.04, 1.12), (0.32, 0.9)):
        S(cv, rect(wx + o * ws - 0.003, wy - ws * h - ws * 0.2, wx + o * ws + 0.003, wy - ws * 0.2), '#3a2c24', bv=0.0, sh=0, ol=0.35, ow=0.003)
        S(cv, rects([(wx + o * ws - ws * w_, wy - ws * (h * f_) - ws * 0.21, wx + o * ws + ws * w_, wy - ws * (h * f_) - ws * 0.19) for f_, w_ in ((0.95, 0.1), (0.72, 0.14), (0.48, 0.17))]), '#dcd6c4', bv=0, sh=0, ol=0.3, ow=0.003)
    cv.over('#4a3c34', lines([((wx - ws * 0.5, wy - ws * 0.22), (wx - ws * 0.28, wy - ws * 1.15)), ((wx + ws * 0.58, wy - ws * 0.2), (wx + ws * 0.32, wy - ws * 1.1))], 0.0025) * 0.8)
    S(cv, hull, '#3a2a22', bv=0.006, sh=0.1, ol=0.5)
    cv.over('#d8b860', band(wy - ws * 0.15, wy - ws * 0.125) * hull)
    cv.over('#d8b860', band(wy - ws * 0.07, wy - ws * 0.05) * hull)
    cv.over('#1a1410', rects([(wx + o * ws, wy - ws * 0.118, wx + o * ws + ws * 0.035, wy - ws * 0.085) for o in np.arange(-0.38, 0.45, 0.1)] +
                             [(wx + o * ws, wy - ws * 0.045, wx + o * ws + ws * 0.035, wy - ws * 0.015) for o in np.arange(-0.33, 0.4, 0.1)]) * hull)
    cv.add('#ffffff', ell(wx, wy + 0.004, ws * 0.55, 0.004, soft=2.0) * 0.3)
    S(cv, ells([(wx - ws * 0.12, wy - ws * 0.105, 0.017, 0.014), (wx - ws * 0.17, wy - ws * 0.125, 0.014, 0.012), (wx - ws * 0.14, wy - ws * 0.15, 0.011, 0.01)], soft=1.5), '#f8f8f4', bv=0.006, sh=0, ol=0.3, gl=0.2)
    # the merchant ship's deck: the far rail, the planks, the mast with the flag coming down
    S(cv, band(0.6, 0.73), '#7a5434', bv=0.006, sh=0.3, ol=0.5)
    cv.mul(lines([((XMIN, y), (XMAX, y)) for y in (0.635, 0.67, 0.705)], 0.003) * band(0.6, 0.73), 0.3)
    S(cv, band(0.59, 0.612), '#a87a4a', bv=0.005, sh=0.35, ol=0.5)
    cv.over(vgrad('#b08858', '#8a6440', 0.73, 1.0), band(0.73, 1.1))
    cv.mul(lines([((0.5 + (x - 0.5) * 0.3, 0.73), (x, 1.05)) for x in np.arange(-0.8, 1.9, 0.09)], 0.003) * band(0.73, 1.1), 0.3)
    S(cv, rect(0.065, 0.0, 0.095, 0.8), '#8a5a30', bv=0.01, sh=0.35, ol=0.55)
    S(cv, lines([((0.08, 0.05), (0.2, 0.6)), ((0.08, 0.12), (0.0, 0.6))], 0.004), '#4a3a2a', bv=0.001, sh=0.1, ol=0.35)
    S(cv, line([(0.1, 0.1), (0.1, 0.72)], 0.003), '#e8e0c8', bv=0, sh=0, ol=0.3)
    flag = poly([(0.1, 0.27), (0.17, 0.285), (0.2, 0.31), (0.175, 0.33), (0.14, 0.345), (0.1, 0.335)])
    S(cv, flag, '#f2eee2', bv=0.008, sh=0.3, ol=0.5)
    cv.mul(lines([((0.12, 0.28), (0.115, 0.335)), ((0.15, 0.29), (0.145, 0.34))], 0.003) * flag, 0.15)
    sl = toon(cv, 0.135, 0.79, 0.3, '#5a6a8a', SKIN[2], d=-1, arm=('@', 0.105, 0.56), arm2=('@', 0.108, 0.6), hat='kerchief', hatc='#c8302a', expr='sheepish')
    # the cook, frozen, ladle in the air ...
    ck = toon(cv, 0.79, 0.975, 0.62, '#6a7a8c', SKIN[1], d=-1, arm=(148, 168), arm2=(70, 120), hat='chef', hatc='#f8f6f0', expr='shock',
              legc='#4a3a2a', apron='#f4f2ea', girth=1.25)
    hx_, hy_ = ck.hand
    S(cv, line([(hx_ + 0.01, hy_ + 0.03), (hx_ - 0.03, hy_ - 0.12)], 0.009), '#6a4a2a', bv=0.002, sh=0.2, ol=0.5)
    S(cv, ell(hx_ - 0.035, hy_ - 0.135, 0.028, 0.02), '#9a9aa0', bv=0.008, sh=0.2, ol=0.55, gl=0.6)
    S(cv, ell(hx_, hy_, 0.025), SKIN[1], bv=0.008, sh=0, ol=0.55)
    cv.over('#c8782a', ells([(hx_ - 0.03, hy_ - 0.1, 0.005, 0.008), (hx_ - 0.04, hy_ - 0.07, 0.004, 0.007)]))
    # ... while the big brass kettle flies, soup going everywhere
    mouth, hole, kb = kettle(cv, 0.47, 0.35, 0.105, -38)
    soup = '#c8742a'
    arcp = bez(mouth, (mouth[0] + 0.14, mouth[1] - 0.14), (mouth[0] + 0.21, mouth[1] + 0.03), 16)
    S(cv, ribbon(arcp, 0.05, 0.012), soup, bv=0.01, sh=0.25, ol=0.5, gl=0.5)
    jet = bez(hole, (hole[0] - 0.05, hole[1] + 0.0), (hole[0] - 0.07, hole[1] + 0.08), 10)
    S(cv, ribbon(jet, 0.018, 0.006), soup, bv=0.004, sh=0.2, ol=0.5, gl=0.5)
    drops = [(mouth[0] + 0.03 + 0.25 * rng.random(), mouth[1] - 0.14 + 0.3 * rng.random(), 0.006 + 0.01 * rng.random()) for _ in range(20)]
    drops += [(mouth[0] - 0.12 + 0.15 * rng.random(), mouth[1] - 0.12 + 0.08 * rng.random(), 0.005 + 0.006 * rng.random()) for _ in range(6)]
    drops += [(hole[0] - 0.12 + 0.08 * rng.random(), hole[1] + 0.02 + 0.12 * rng.random(), 0.005 + 0.006 * rng.random()) for _ in range(5)]
    S(cv, ells([(x, y, r, r * 1.15) for (x, y, r) in drops]), soup, bv=0.004, sh=0.2, ol=0.5, gl=0.6)
    car = [(mouth[0] + 0.12, mouth[1] - 0.09), (mouth[0] + 0.22, mouth[1] + 0.07), (mouth[0] + 0.06, mouth[1] + 0.05), (hole[0] - 0.1, hole[1] + 0.1)]
    S(cv, ells([(x, y, 0.016, 0.016) for (x, y) in car]), '#f08a2a', bv=0.005, sh=0.2, ol=0.5, gl=0.5)
    cv.shape(ells([(x, y, 0.008, 0.008) for (x, y) in car]), '#f8c070', bevel=0, shadow=0, outline=0)
    S(cv, ells([(mouth[0] + 0.18, mouth[1] - 0.04, 0.008, 0.008), (mouth[0] + 0.09, mouth[1] - 0.13, 0.008, 0.008), (mouth[0] + 0.26, mouth[1] + 0.12, 0.007, 0.007),
                (hole[0] - 0.05, hole[1] + 0.14, 0.007, 0.007)]), '#6ab040', bv=0.003, sh=0.15, ol=0.5, gl=0.6)
    cv.over('#5a3a20', lines([((0.4, 0.24), (0.37, 0.21)), ((0.44, 0.2), (0.43, 0.16)), ((0.35, 0.33), (0.31, 0.33))], 0.004) * 0.7)
    # a soup puddle on the deck
    S(cv, ells([(0.35, 0.86, 0.09, 0.022), (0.45, 0.88, 0.05, 0.015), (0.27, 0.9, 0.04, 0.012)]), '#b8692a', bv=0.003, sh=0, ol=0.35, gl=0.7)
    return fin(cv)


ICONS['hz_qh_kettle_war'] = hz_qh_kettle_war


# ============================================================== 12. Life on the Moon (New York, 1835)
def batman(cv, x, y, s, d=1, fur='#7a5a44', wing='#4a3228', skin='#d8a882'):
    """A winged bat-person of the 1835 Moon hoax, in flight."""
    wl = []
    for sg in (-1, 1):
        pts = [(x + sg * 0.05 * s, y - 0.18 * s), (x + sg * 0.3 * s, y - 0.42 * s), (x + sg * 0.62 * s, y - 0.3 * s)]
        for k in range(4):
            t = (k + 0.5) / 4.0
            pts.append((x + sg * (0.62 - 0.55 * t) * s, y - (0.3 - 0.36 * t) * s + 0.06 * s))
            pts.append((x + sg * (0.62 - 0.55 * (k + 1) / 4.0) * s, y - (0.3 - 0.36 * (k + 1) / 4.0) * s))
        wl.append(pts)
    wm = polys(wl)
    S(cv, wm, wing, bv=0.006, sh=0.25, ol=0.55)
    cv.mul(lines([((x + sg * 0.06 * s, y - 0.18 * s), (x + sg * 0.5 * s * f_, y - (0.3 + 0.1 * f_) * s)) for sg in (-1, 1) for f_ in (0.6, 0.9)], 0.003) * wm, 0.35)
    body = union(ell(x, y - 0.05 * s, 0.09 * s, 0.17 * s), lines([((x - 0.03 * s, y + 0.1 * s), (x - 0.06 * s, y + 0.3 * s)), ((x + 0.03 * s, y + 0.1 * s), (x + 0.07 * s, y + 0.28 * s))], 0.05 * s))
    S(cv, body, fur, bv=0.01 * s, sh=0.15, ol=0.55)
    noggin(cv, x, y - 0.3 * s, 0.1 * s, skin, d=d, hat='hair', hatc='#5a3a28', expr='smile')


def goat(cv, x, base, s, d=1, col='#5a8ad8'):
    f = lambda dx: x + d * dx * s
    m = union(ell(f(0.0), base - 0.48 * s, 0.32 * s, 0.16 * s), ribbon([(f(0.24), base - 0.55 * s), (f(0.32), base - 0.72 * s)], 0.14 * s, 0.1 * s),
              ell(f(0.38), base - 0.76 * s, 0.11 * s, 0.075 * s), poly([(f(0.4), base - 0.7 * s), (f(0.44), base - 0.58 * s), (f(0.46), base - 0.7 * s)]),
              lines([((f(o), base - 0.38 * s), (f(o + 0.02), base)) for o in (-0.24, -0.14, 0.14, 0.22)], 0.05 * s),
              poly([(f(-0.3), base - 0.55 * s), (f(-0.4), base - 0.66 * s), (f(-0.3), base - 0.5 * s)]))
    S(cv, m, col, bv=0.012 * s, sh=0.25, ol=0.55, gl=0.4)
    S(cv, line([(f(0.38), base - 0.83 * s), (f(0.46), base - 1.05 * s), (f(0.5), base - 1.12 * s)], 0.03 * s), '#f4eec8', bv=0.004, sh=0, ol=0.5, gl=0.6)
    cv.over(INK, ell(f(0.4), base - 0.79 * s, 0.018 * s))


def beaver(cv, x, base, s, d=1, col='#8a5a32'):
    S(cv, rot(ell(x - d * 0.2 * s, base - 0.04 * s, 0.17 * s, 0.05 * s), -d * 10, x - d * 0.2 * s, base - 0.04 * s), '#4a3020', bv=0.008 * s, sh=0.2, ol=0.5)
    m = union(ell(x, base - 0.38 * s, 0.17 * s, 0.3 * s), ell(x + d * 0.03 * s, base - 0.78 * s, 0.13 * s, 0.12 * s),
              line([(x + d * 0.08 * s, base - 0.55 * s), (x + d * 0.24 * s, base - 0.5 * s)], 0.05 * s))
    S(cv, m, col, bv=0.02 * s, sh=0.25, ol=0.55)
    S(cv, ell(x, base - 0.36 * s, 0.1 * s, 0.2 * s), lighten(col, 0.25), bv=0.01 * s, sh=0, ol=0.2)
    S(cv, ells([(x - 0.06 * s, base - 0.02 * s, 0.07 * s, 0.03 * s), (x + 0.07 * s, base - 0.02 * s, 0.07 * s, 0.03 * s)]), '#3a2418', bv=0.004, sh=0, ol=0.45)
    S(cv, rect(x + d * 0.1 * s - 0.012 * s, base - 0.74 * s, x + d * 0.1 * s + 0.03 * s, base - 0.68 * s), '#f8f4e8', bv=0.002, sh=0, ol=0.45)
    cv.over(INK, ells([(x + d * 0.08 * s, base - 0.82 * s, 0.018 * s, 0.022 * s), (x + d * 0.155 * s, base - 0.775 * s, 0.022 * s, 0.018 * s)]))


def hz_qh_moon_hoax():
    cv = Canvas(4112)
    rng = cv.rng
    # the newspaper office: brick, a stone cornice and a blank gilt signboard
    cv.fill(vgrad('#8a5438', '#6a3e2a', 0.0, 0.7))
    rows = np.arange(0.0, 0.66, 0.028)
    cv.mul(lines([((XMIN, y), (XMAX, y)) for y in rows], 0.003), 0.25)
    cv.mul(lines([((x + (0.03 if i % 2 else 0), y), (x + (0.03 if i % 2 else 0), y + 0.028)) for i, y in enumerate(rows) for x in np.arange(XMIN, XMAX, 0.06)], 0.003), 0.2)
    S(cv, rect(XMIN, 0.03, XMAX, 0.065), '#dcd0b4', bv=0.006, sh=0.4, ol=0.45)
    S(cv, rrect(0.2, 0.078, 0.8, 0.142, 0.012), '#1e3a2c', bv=0.006, sh=0.4, ol=0.5)
    cv.shape(sub(rrect(0.205, 0.083, 0.795, 0.137, 0.01), rrect(0.212, 0.09, 0.788, 0.13, 0.008)), '#e2b84a', bevel=0.002, gloss=0.5, shadow=0, outline=0.2)
    S(cv, union(*[ring(0.5 + o, 0.11, 0.012, 0.012, 0.004) for o in (-0.23, 0.23)], line([(0.3, 0.11), (0.7, 0.11)], 0.004)), '#e2b84a', bv=0.001, sh=0, ol=0.3, gl=0.5)
    # the great window and its painted poster
    S(cv, rect(0.1, 0.16, 0.9, 0.62), '#3a2618', bv=0.01, sh=0.45, ol=0.55)
    po = rect(0.13, 0.19, 0.87, 0.59)
    cv.over(vgrad('#101a4c', '#2c3e8a', 0.19, 0.5), po)
    stm = np.clip((noise(rng, 90, 1) - 0.82) * 8, 0, 1) * po * vmask(0.5, 0.2)
    cv.add('#ffffff', stm * 0.9)
    K.planet(cv, 0.8, 0.245, 0.04, 'earth')
    hills = poly([(0.13, 0.39), (0.2, 0.35), (0.3, 0.38), (0.45, 0.36), (0.58, 0.39), (0.7, 0.355), (0.8, 0.34), (0.87, 0.37), (0.87, 0.59), (0.13, 0.59)])
    S(cv, hills * po, vgrad('#b4c0d4', '#6a7690', 0.35, 0.59), bv=0.01, sh=0.2, ol=0.4)
    cv.mul(union(ring(0.2, 0.43, 0.04, 0.012, 0.005), ring(0.6, 0.5, 0.05, 0.014, 0.005), ring(0.8, 0.42, 0.03, 0.01, 0.004)) * po, 0.35)
    K.flame(cv, 0.415, 0.455, 0.055)
    S(cv, lines([((0.39, 0.458), (0.44, 0.45)), ((0.39, 0.45), (0.44, 0.458))], 0.007), '#5a3a20', bv=0.001, sh=0, ol=0.4)
    beaver(cv, 0.33, 0.48, 0.15, d=1)
    beaver(cv, 0.5, 0.48, 0.15, d=-1, col='#7a4a2a')
    goat(cv, 0.71, 0.47, 0.17, d=-1)
    batman(cv, 0.28, 0.305, 0.2, d=1)
    batman(cv, 0.565, 0.275, 0.15, d=-1, fur='#8a6a50')
    cv.shape(sub(po, rect(0.14, 0.2, 0.86, 0.58)), '#e8dcc0', bevel=0.002, shadow=0, outline=0.3)
    cv.add('#ffffff', polys([[(0.18, 0.19), (0.24, 0.19), (0.13, 0.33), (0.13, 0.26)], [(0.7, 0.59), (0.76, 0.59), (0.87, 0.45), (0.87, 0.52)]]) * po * 0.08)
    # pavement
    cv.over(vgrad('#8a7c68', '#5a5044', 0.62, 1.0), band(0.62, 1.1, 1.0))
    cob = []
    y = 0.64
    while y < 1.02:
        r = 0.008 + (y - 0.62) * 0.03
        for x in np.arange(XMIN + rng.random() * r * 2, XMAX, r * 2.3):
            cob.append((x + (rng.random() - 0.5) * r * 0.5, y, r, r * 0.55))
        y += r * 1.3
    S(cv, ells(cob), '#9a8c76', bv=0.004, sh=0.15, ol=0.35, ow=0.004, gl=0.2)
    # gas lamp at the left
    S(cv, rect(0.095, 0.44, 0.111, 0.97), '#2a2a2e', bv=0.004, sh=0.35, ol=0.5)
    S(cv, poly([(0.075, 0.38), (0.131, 0.38), (0.123, 0.45), (0.083, 0.45)]), '#ffe0a0', bv=0.006, sh=0.2, ol=0.6, gl=0.6)
    S(cv, poly([(0.07, 0.385), (0.103, 0.35), (0.136, 0.385)]), '#2a2a2e', bv=0.003, sh=0, ol=0.5)
    # the crowd, staring amazed at the poster
    toon(cv, 0.29, 0.985, 0.43, '#c8c4b8', SKIN[1], d=1, arm=(60, 120), arm2=10, hat='tophat', hatc='#1e1e24', expr='amazed', look=1, legc='#4a4a50')
    toon(cv, 0.44, 1.0, 0.41, '#ecdcc8', SKIN[1], d=1, arm=10, arm2=10, robe=0.03, hat='bonnet', hatc='#e8c8c0', expr='back', hair='#6a3a20')
    toon(cv, 0.6, 0.99, 0.42, '#7a8ac0', SKIN[0], d=-1, arm=('@', 0.565, 0.63), arm2=12, robe=0.03, hat='bonnet', hatc='#f4ece0', expr='shock', hair='#8a5a30')
    toon(cv, 0.75, 0.995, 0.44, '#2e2620', SKIN[2], d=-1, arm=(30, 60), arm2=15, hat='tophat', hatc='#1a1614', expr='amazed', beard='short', beardc='#5a3a20', legc='#3a3430')
    # newsboys waving the fresh papers
    nb = toon(cv, 0.17, 0.99, 0.38, '#a89878', SKIN[1], d=1, arm=(165, 170), arm2=(40, 80), hat='cap', hatc='#4a4a4a', expr='cheer', legc='#4a4040')
    hx_, hy_ = nb.hand
    pp = poly([(hx_ - 0.05, hy_ - 0.09), (hx_ + 0.05, hy_ - 0.1), (hx_ + 0.055, hy_ + 0.02), (hx_ - 0.045, hy_ + 0.03)])
    S(cv, pp, '#f2ecdc', bv=0.004, sh=0.3, ol=0.55)
    cv.over('#6a6a6a', lines(scribble(rng, hx_ - 0.04, hy_ - 0.085, hx_ + 0.045, hy_ + 0.015, rows=5, seg=0.007), 0.0026) * pp * 0.8)
    S(cv, ell(hx_, hy_, 0.018), SKIN[1], bv=0.006, sh=0, ol=0.55)
    S(cv, rect(0.12, 0.83, 0.22, 0.88), '#e8e0cc', bv=0.004, sh=0.3, ol=0.5)
    nb2 = toon(cv, 0.89, 0.985, 0.36, '#5a4a3a', SKIN[3], d=-1, arm=(95, 90), arm2=(30, 60), hat='cap', hatc='#6a5040', expr='cheer', legc='#3a3a3a')
    hx_, hy_ = nb2.hand
    pp = poly([(hx_ - 0.06, hy_ - 0.05), (hx_ + 0.005, hy_ - 0.06), (hx_ + 0.01, hy_ + 0.03), (hx_ - 0.055, hy_ + 0.035)])
    S(cv, pp, '#f2ecdc', bv=0.004, sh=0.3, ol=0.55)
    cv.over('#6a6a6a', lines(scribble(rng, hx_ - 0.05, hy_ - 0.045, hx_ + 0.0, hy_ + 0.025, rows=4, seg=0.006), 0.0026) * pp * 0.8)
    S(cv, ell(hx_, hy_, 0.017), SKIN[3], bv=0.006, sh=0, ol=0.55)
    # old engraving: sepia everywhere but the poster, fine hatching, and the warm gaslight
    sepia_grade(cv, po * 0.82, 0.85)
    cv.mul(lines([((x, 0.0), (x + 0.4, 1.0)) for x in np.arange(-0.4, 1.0, 0.012)], 0.0016) * (1 - po), 0.07)
    cv.add('#ffd890', rmask(0.103, 0.41, 0.45) ** 2 * 0.45)
    cv.glow(ell(0.103, 0.415, 0.025), '#ffcc70', 0.03, 0.8)
    return fin(cv, vig=0.42)


ICONS['hz_qh_moon_hoax'] = hz_qh_moon_hoax


# ============================================================== 13. The potato patch (San Juan Island, 1859)
def pig(cv, x, base, s, d=1, col='#f4ada6', trot=1.0, expr='happy'):
    """Fat cheerful pig in side view, trotting toward d."""
    f = lambda dx: x + d * dx * s
    legs_b = lines([((f(-0.25), base - 0.25 * s), (f(-0.3 - 0.06 * trot), base - 0.02 * s)), ((f(0.2), base - 0.25 * s), (f(0.27 + 0.06 * trot), base - 0.04 * s))], 0.075 * s)
    S(cv, legs_b, darken(col, 0.18), bv=0.006, sh=0.2, ol=0.55)
    S(cv, ells([(f(-0.3 - 0.06 * trot), base - 0.02 * s, 0.04 * s, 0.022 * s), (f(0.27 + 0.06 * trot), base - 0.04 * s, 0.04 * s, 0.022 * s)]), '#5a3a3a', bv=0.003, sh=0.1)
    tx, ty = f(-0.43), base - 0.45 * s
    S(cv, union(arc(tx - d * 0.04 * s, ty - 0.03 * s, 0.035 * s, 0.035 * s, 0, 360, 0.018 * s), line([(f(-0.38), base - 0.42 * s), (tx, ty)], 0.02 * s)), col, bv=0.003, sh=0.1, ol=0.55)
    body = union(ell(f(-0.04), base - 0.36 * s, 0.4 * s, 0.27 * s), ell(f(0.3), base - 0.42 * s, 0.2 * s, 0.2 * s),
                 lines([((f(-0.16), base - 0.25 * s), (f(-0.12 + 0.07 * trot), base - 0.02 * s)), ((f(0.1), base - 0.25 * s), (f(0.07 - 0.06 * trot), base - 0.02 * s))], 0.08 * s))
    S(cv, body, col, bv=0.04 * s, sh=0.35, ol=0.6, gl=0.3)
    S(cv, ells([(f(-0.12 + 0.07 * trot), base - 0.02 * s, 0.042 * s, 0.022 * s), (f(0.07 - 0.06 * trot), base - 0.02 * s, 0.042 * s, 0.022 * s)]), '#5a3a3a', bv=0.003, sh=0.1)
    S(cv, ell(f(0.5), base - 0.39 * s, 0.065 * s, 0.08 * s), lighten(col, 0.15), bv=0.02 * s, sh=0, ol=0.55, gl=0.4)
    cv.over('#7a3a3a', ells([(f(0.505), base - 0.415 * s, 0.012 * s, 0.018 * s), (f(0.505), base - 0.365 * s, 0.012 * s, 0.018 * s)]))
    S(cv, poly([(f(0.2), base - 0.56 * s), (f(0.38), base - 0.68 * s), (f(0.37), base - 0.52 * s)]), darken(col, 0.08), bv=0.012 * s, sh=0.15, ol=0.55)
    ex, ey = f(0.36), base - 0.5 * s
    if expr == 'happy':
        cv.over(INK, arc(ex, ey + 0.012 * s, 0.03 * s, 0.026 * s, 200, 340, 0.012 * s))
    else:
        cv.over(INK, ell(ex, ey, 0.016 * s, 0.022 * s))
    cv.over(INK, arc(f(0.42), base - 0.36 * s, 0.06 * s, 0.045 * s, (75 if d > 0 else 15), (165 if d > 0 else 105), 0.013 * s))
    cv.over('#ff6a7a', blur(ell(f(0.32), base - 0.4 * s, 0.04 * s, 0.025 * s), 0.003) * 0.45)
    cv.add('#ffffff', ell(f(-0.12), base - 0.5 * s, 0.18 * s, 0.07 * s, soft=4.0) * 0.18)


def hz_qh_pig_war():
    cv = Canvas(4113)
    rng = cv.rng
    K.sky(cv, 'day', horizon=0.42, clouds=0.4)
    K.sea(cv, '#2f7fae', horizon=0.42, waves=0.4)
    # warship at anchor offshore, sails furled
    wx, wy, ws = 0.2, 0.445, 0.16
    hull = poly([(wx - ws * 0.55, wy - ws * 0.2), (wx + ws * 0.6, wy - ws * 0.18), (wx + ws * 0.45, wy), (wx - ws * 0.45, wy)])
    S(cv, hull, '#3a2a22', bv=0.004, sh=0.0, ol=0.5)
    cv.over('#e8d8a0', band(wy - ws * 0.13, wy - ws * 0.09) * hull)
    cv.over('#2a1a14', rects([(wx + o * ws, wy - ws * 0.125, wx + o * ws + ws * 0.04, wy - ws * 0.095) for o in np.arange(-0.4, 0.45, 0.11)]) * hull)
    for o, h in ((-0.25, 0.85), (0.05, 1.0), (0.32, 0.8)):
        S(cv, rect(wx + o * ws - 0.002, wy - ws * h - ws * 0.18, wx + o * ws + 0.002, wy - ws * 0.18), '#3a2a22', bv=0.0, sh=0, ol=0.3, ow=0.003)
        S(cv, rects([(wx + o * ws - ws * w_, wy - ws * (h * f_) - ws * 0.2, wx + o * ws + ws * w_, wy - ws * (h * f_) - ws * 0.18) for f_, w_ in ((0.9, 0.12), (0.6, 0.17))]), '#e8e2d0', bv=0, sh=0, ol=0.3, ow=0.003)
    cv.add('#ffffff', ell(wx, wy + 0.003, ws * 0.6, 0.004, soft=2.0) * 0.4)
    # the island: firs on the far right rise, then the meadow
    meadow = poly([(XMIN - 0.1, 0.47), (0.3, 0.462), (0.6, 0.468), (0.8, 0.45), (XMAX + 0.1, 0.44), (XMAX + 0.1, 1.1), (XMIN - 0.1, 1.1)], soft=1.5)
    cv.over('#e8dca8', shift(meadow, 0, -0.006) * (1 - meadow))
    fir = []
    for i, x in enumerate(np.arange(0.66, 1.08, 0.032)):
        h = 0.07 + 0.05 * abs(math.sin(i * 2.3))
        fir.append([(x - 0.022, 0.462), (x, 0.462 - h), (x + 0.022, 0.462)])
    S(cv, polys(fir), '#28502e', bv=0.005, sh=0.1, ol=0.35)
    cv.over(vgrad('#8cc456', '#4a8c34', 0.46, 1.0), meadow)
    cv.img = np.clip(cv.img * (1 - 0.08 * meadow[..., None] + 0.16 * meadow[..., None] * noise(rng, 16, 2)[..., None]), 0, 1)
    cv.add('#ffffff', ells([(0.06 + 0.88 * rng.random(), 0.8 + 0.14 * rng.random(), 0.004, 0.003) for _ in range(30)]) * 0.8)
    # ---- the potato patch, fenced, with the farmer leaning on his old rifle
    soil = poly([(0.36, 0.53), (0.66, 0.53), (0.7, 0.655), (0.32, 0.655)])
    S(cv, soil, '#7a5232', bv=0.006, sh=0.2, ol=0.4)
    cv.mul(lines([((0.34, 0.53 + 0.125 * t), (0.68, 0.53 + 0.125 * t)) for t in np.linspace(0.12, 0.92, 5)], 0.004) * soil, 0.3)
    plants = []
    for i, y in enumerate(np.linspace(0.548, 0.64, 5)):
        x0 = 0.36 - (y - 0.53) * 0.32
        x1 = 0.66 + (y - 0.53) * 0.32
        for x in np.arange(x0 + 0.02, x1 - 0.01, 0.034):
            r = 0.012 + 0.003 * (y - 0.53) / 0.12
            plants.append((x + (rng.random() - 0.5) * 0.008, y - r * 0.4, r * 1.3, r))
    S(cv, ells(plants), '#3e8a36', bv=0.006, sh=0.25, ol=0.45, gl=0.3)
    cv.add('#f0e8ff', ells([(p[0] + 0.004, p[1] - p[3] * 0.6, 0.0035, 0.0035) for p in plants[::3]]) * 0.9)
    S(cv, line([(0.545, 0.55), (0.545, 0.37)], 0.007), '#3a3a40', bv=0.002, sh=0.2, ol=0.5)
    S(cv, poly([(0.538, 0.55), (0.552, 0.55), (0.556, 0.49), (0.54, 0.49)]), '#6a4022', bv=0.003, sh=0.2, ol=0.5)
    toon(cv, 0.6, 0.555, 0.25, '#8a5a32', SKIN[1], d=-1, arm=('@', 0.548, 0.385), arm2=('@', 0.63, 0.47, 'b'), lean=6,
         hat='straw', hatc='#e0c070', beard='short', beardc='#6a4a2a', expr='stern', legc='#4a4a5a', sh=0.2)
    posts = [(0.32, 0.655), (0.44, 0.655), (0.57, 0.655), (0.7, 0.655), (0.36, 0.53), (0.66, 0.53)]
    S(cv, rects([(x - 0.006, y - 0.05, x + 0.006, y + 0.006) for (x, y) in posts]), '#8a6a44', bv=0.003, sh=0.25, ol=0.45)
    S(cv, lines([((0.31, 0.625), (0.71, 0.625)), ((0.31, 0.645), (0.71, 0.645)), ((0.32, 0.625), (0.36, 0.5)), ((0.7, 0.625), (0.66, 0.5))], 0.006), '#9a7a50', bv=0.002, sh=0.25, ol=0.45)
    # ---- the two lines of soldiers, glaring across the patch
    for i, x in enumerate((0.105, 0.19, 0.275)):
        b = 0.75 + 0.012 * (i % 2)
        f = toon(cv, x, b, 0.3, '#2c4a8c', SKIN[i % 3], d=1, arm=('@', x + 0.045, b - 0.16), arm2=4, hat='kepi', hatc='#22305c',
                 expr='glare', legc='#5c6c94', belt='#e8e0c8', sh=0.2)
        hx_, hy_ = f.hand
        S(cv, line([(hx_ + 0.002, b - 0.004), (hx_ + 0.004, b - 0.33)], 0.008), '#5a3a22', bv=0.002, sh=0.15, ol=0.5)
        S(cv, line([(hx_ + 0.004, b - 0.33), (hx_ + 0.005, b - 0.38)], 0.004), '#d8dce4', bv=0.001, sh=0, ol=0.4)
        S(cv, ell(hx_, hy_, 0.012), SKIN[i % 3], bv=0.004, sh=0)
    for i, x in enumerate((0.725, 0.81, 0.895)):
        b = 0.75 + 0.012 * (i % 2)
        f = toon(cv, x, b, 0.3, '#c0362c', SKIN[(i + 1) % 3], d=-1, arm=('@', x - 0.045, b - 0.16), arm2=4, hat='shako', hatc='#1c1c26',
                 expr='glare', legc='#2c2c3a', belt='#f0ece0', sh=0.2)
        hx_, hy_ = f.hand
        S(cv, line([(hx_ - 0.002, b - 0.004), (hx_ - 0.004, b - 0.33)], 0.008), '#5a3a22', bv=0.002, sh=0.15, ol=0.5)
        S(cv, line([(hx_ - 0.004, b - 0.33), (hx_ - 0.005, b - 0.38)], 0.004), '#d8dce4', bv=0.001, sh=0, ol=0.4)
        S(cv, ell(hx_, hy_, 0.012), SKIN[(i + 1) % 3], bv=0.004, sh=0)
    # ---- and the star of it all, very much alive, trotting for the potatoes
    cv.mul(blur(ell(0.47, 0.9, 0.2, 0.02), 0.01), 0.35)
    pig(cv, 0.47, 0.895, 0.42, d=1)
    return fin(cv)


ICONS['hz_qh_pig_war'] = hz_qh_pig_war


# ============================================================== 14. Eighty-one (Liechtenstein, 1866)
def hz_qh_one_more_soldier():
    cv = Canvas(4114)
    rng = cv.rng
    K.sky(cv, 'day', horizon=0.45, clouds=0.2)
    K.mountains(cv, 0.43, '#8a98b8', n=4, height=0.3, snow=True)
    K.hills(cv, 0.45, '#5a9a4a', 0.02, seed_scale=4)
    K.tower(cv, 0.5, 0.56, 0.26, 0.06, col='#f2eee4', roof='onion', roofcol='#4a7a5a', windows=1)
    chalet(cv, -0.08, 0.28, 0.33, 0.68)
    chalet(cv, 0.72, 1.08, 0.31, 0.68, wall='#f6f0e2', wood='#7a4a2a')
    # the square
    cv.over(vgrad('#cfc2a4', '#a29274', 0.66, 1.0), band(0.66, 1.1, 1.0))
    cob = []
    y = 0.67
    while y < 1.02:
        r = 0.006 + (y - 0.66) * 0.028
        for x in np.arange(XMIN + rng.random() * r * 2, XMAX, r * 2.4):
            cob.append((x + (rng.random() - 0.5) * r * 0.5, y, r, r * 0.55))
        y += r * 1.35
    S(cv, ells(cob), '#d4c8ac', bv=0.004, sh=0.12, ol=0.3, ow=0.004, gl=0.2)
    # bunting across the square
    bc = ['#e83a3a', '#f8f4ea', '#3a6ae0', '#f8c830', '#3aa85a']
    bunting(cv, 0.1, 0.36, 0.9, 0.35, 0.07, bc, size=0.032)
    bunting(cv, 0.04, 0.2, 0.96, 0.22, 0.05, bc[2:] + bc[:2], size=0.03)
    # townsfolk cheering
    crowd(cv, [(x, 0.7, 0.22, c, SKIN[i % 4], 1 if i % 2 else -1, 165 if i % 3 else 120, 'hair', ['#3a2416', '#8a5a2a', '#e0c070'][i % 3], None)
               for i, (x, c) in enumerate(zip(np.arange(0.3, 0.72, 0.05), ['#c8463a', '#3a6aa8', '#e8d8b8', '#5a9a4a', '#9a4a8a', '#e07a30', '#3a8a9a', '#c8a040', '#7a5aa0']))], rng)
    # the column marching home behind the band, right to left
    gy, gl = '#7a8088', '#5a5e68'
    for i, x in enumerate((0.36, 0.45, 0.54, 0.63)):
        b = 0.8
        st = 22 if i % 2 else -22
        f = toon(cv, x, b, 0.3, gy, SKIN[i % 4], d=-1, arm=('@', x - 0.02, b - 0.15), arm2=(-25 if i % 2 else 25), leg=st, leg2=-st,
                 hat='kepi', hatc=gl, expr='smile' if i % 2 else 'happy', legc=gl, belt='#2a2a2a')
        S(cv, line([(x - 0.025, b - 0.13), (x + 0.07, b - 0.4)], 0.008), '#5a3a22', bv=0.002, sh=0.2, ol=0.5)
        S(cv, ell(x - 0.02, b - 0.15, 0.011), SKIN[i % 4], bv=0.004, sh=0, ol=0.5)
    tb = toon(cv, 0.15, 0.8, 0.31, gy, SKIN[1], d=-1, arm=('@', 0.12, 0.62), arm2=('@', 0.19, 0.64), leg=20, leg2=-20, hat='kepi', hatc=gl, expr='happy', legc=gl, girth=1.3)
    S(cv, union(ring(0.15, 0.62, 0.055, 0.055, 0.016), line([(0.11, 0.6), (0.13, 0.5), (0.17, 0.46)], 0.012)), '#e8b848', bv=0.006, sh=0.25, ol=0.55, gl=0.7)
    S(cv, ell(0.18, 0.455, 0.035, 0.022), '#f0c858', bv=0.006, sh=0, ol=0.55, gl=0.7)
    tr = toon(cv, 0.26, 0.8, 0.3, gy, SKIN[2], d=-1, arm=(95, 100), arm2=(90, 95), leg=-20, leg2=20, hat='kepi', hatc=gl, expr='', legc=gl)
    hx_, hy_, hr_ = tr.head
    S(cv, union(line([(hx_ - hr_ * 0.6, hy_ + hr_ * 0.4), (hx_ - hr_ * 3.0, hy_ + hr_ * 0.6)], 0.008), ell(hx_ - hr_ * 3.2, hy_ + hr_ * 0.6, 0.012, 0.022)), '#f0c858', bv=0.004, sh=0.2, ol=0.5, gl=0.7)
    cv.over(INK, ells([(hx_ - hr_ * 0.4, hy_ - hr_ * 0.1, hr_ * 0.1, hr_ * 0.13), (hx_ + hr_ * 0.1, hy_ - hr_ * 0.1, hr_ * 0.1, hr_ * 0.13)]))
    cv.shape(ells([(hx_ - hr_ * 0.75, hy_ + hr_ * 0.35, hr_ * 0.2, hr_ * 0.16)]), '#ff9a8a', bevel=0, shadow=0, outline=0.3, ow=0.003)
    # at the very end of the column, one extra soldier in a different uniform, waving happily
    ex = toon(cv, 0.7, 0.8, 0.31, '#2a5a3a', SKIN[1], d=0, arm=('@', 0.74, 0.47, 'r'), arm2=8, leg=0, leg2=0, hat='tyrol', hatc='#3a4a2a',
              expr='happy', legc='#ece8dc', belt='#c8a040')
    palm(cv, ex.hand, 0.31, SKIN[1], ang=-12, d=-1)
    cv.over('#5a4a3a', union(arc(ex.hand[0], ex.hand[1] - 0.01, 0.04, 0.035, 290, 330, 0.004), arc(ex.hand[0], ex.hand[1] - 0.01, 0.04, 0.035, 210, 250, 0.004)) * 0.8)
    # the quartermaster counts them on his fingers, and counts again
    qm = toon(cv, 0.845, 0.995, 0.5, '#686e78', SKIN[2], d=0, arm=('@', 0.895, 0.77), arm2=('@', 0.755, 0.625, 'd'), hat='kepi', hatc='#4a4e58',
              expr='puzzled', look=-1, legc='#4a4e58', belt='#2a2a2a', beard='short', beardc='#7a5a3a')
    cb = rot(rect(0.855, 0.7, 0.93, 0.815), -8, 0.89, 0.76)
    S(cv, cb, '#8a5a32', bv=0.004, sh=0.3, ol=0.55)
    pap = rot(rect(0.861, 0.71, 0.924, 0.808), -8, 0.89, 0.76)
    cv.shape(pap, '#f4f0e4', bevel=0.002, shadow=0, outline=0.3, ow=0.003)
    cv.over('#7a7a80', rot(lines(scribble(rng, 0.865, 0.72, 0.92, 0.8, rows=6, seg=0.006), 0.0025), -8, 0.89, 0.76) * pap * 0.8)
    S(cv, ell(0.895, 0.77, 0.02), SKIN[2], bv=0.006, sh=0, ol=0.55)
    fingers(cv, qm.hand2, 4, 0.5, SKIN[2], ang=100)
    cv.add('#fffaf0', rmask(0.2, 0.0, 1.0) ** 2 * 0.12)
    return fin(cv)


ICONS['hz_qh_one_more_soldier'] = hz_qh_one_more_soldier


# ============================================================== 15. The spaghetti harvest (1 April 1957)
def spaghetti_tree(cv, x, base, s, rng, leaf='#78b868', noodle='#f6d68a'):
    S(cv, union(line([(x, base), (x + 0.01 * s, base - 0.45 * s)], 0.06 * s), line([(x, base - 0.35 * s), (x - 0.18 * s, base - 0.55 * s)], 0.035 * s),
                line([(x + 0.005 * s, base - 0.4 * s), (x + 0.2 * s, base - 0.58 * s)], 0.035 * s)), '#8a6040', bv=0.006, sh=0.3, ol=0.5)
    cr = union(ell(x, base - 0.68 * s, 0.32 * s, 0.25 * s), ell(x - 0.2 * s, base - 0.58 * s, 0.18 * s, 0.14 * s), ell(x + 0.2 * s, base - 0.58 * s, 0.18 * s, 0.14 * s))
    S(cv, cr, leaf, bv=0.05 * s, sh=0.3, ol=0.5, gl=0.25)
    st = []
    for k in range(18):
        sx = x - 0.32 * s + 0.64 * s * (k + rng.random() * 0.6) / 18.0
        top = base - 0.6 * s + abs(sx - x) * 0.35
        L = (0.3 + 0.22 * rng.random()) * s
        ph = rng.random() * 6.28
        st.append([(sx + 0.012 * s * math.sin(ph + j * 1.4), top + L * j / 7.0) for j in range(8)])
    nm = lines(st, max(0.0045, 0.013 * s))
    cv.shape(nm, noodle, bevel=0.002, gloss=0.45, shadow=0.2, outline=0.45, ow=0.003)
    return cr


def hz_qh_spaghetti_harvest():
    cv = Canvas(4115)
    rng = cv.rng
    cv.fill(vgrad('#8ab8e0', '#e4f0f0', 0.0, 0.42))
    n = noise(rng, 5, 3)
    cv.over('#ffffff', np.clip((n - 0.55) * 2.4, 0, 1) * vmask(0.45, 0.0) * 0.4)
    K.mountains(cv, 0.42, '#a8b8cc', n=4, height=0.22, snow=True)
    cv.over('#e4f0f0', band(0.2, 0.45) * 0.25)
    K.hills(cv, 0.44, '#98c888', 0.03, seed_scale=3)
    cv.over(vgrad('#a8d48c', '#78b060', 0.47, 1.0), band(0.47, 1.1, 1.0))
    # the little orchard, every tree hung with spaghetti
    spaghetti_tree(cv, 0.8, 0.5, 0.36, rng, leaf='#82bc70')
    spaghetti_tree(cv, 0.17, 0.56, 0.4, rng, leaf='#7ab868')
    spaghetti_tree(cv, 0.5, 0.56, 0.46, rng, leaf='#70b060')
    # drying rack, spaghetti draped over the pole
    S(cv, lines([((0.04, 0.86), (0.08, 0.66)), ((0.12, 0.86), (0.08, 0.66)), ((0.25, 0.86), (0.29, 0.66)), ((0.33, 0.86), (0.29, 0.66))], 0.009), '#9a7048', bv=0.003, sh=0.3, ol=0.5)
    st = []
    for k in range(24):
        sx = 0.07 + 0.23 * k / 23.0
        L1, L2 = 0.08 + 0.06 * rng.random(), 0.08 + 0.06 * rng.random()
        st.append([(sx - 0.004, 0.665 + L1), (sx - 0.006, 0.665 + L1 * 0.5), (sx, 0.664), (sx + 0.006, 0.665 + L2 * 0.5), (sx + 0.004, 0.665 + L2)])
    S(cv, line([(0.06, 0.665), (0.31, 0.665)], 0.009), '#9a7048', bv=0.003, sh=0.3, ol=0.5)
    cv.shape(lines(st, 0.0045), '#f6d68a', bevel=0.002, gloss=0.45, shadow=0.15, outline=0.45, ow=0.003)
    # the family at work, perfectly serious
    gp = toon(cv, 0.105, 0.9, 0.46, '#6a6a5a', SKIN[1], d=1, arm=('@', 0.19, 0.655), arm2=('@', 0.17, 0.685), hat='flatcap', hatc='#5a5040',
              expr='neutral', apron='#f2f0e6', legc='#4a4a44', beard='short', beardc='#d8d8d0')
    cv.shape(lines([[(0.18 + 0.007 * k, 0.665), (0.18 + 0.007 * k + 0.004 * math.sin(k), 0.81)] for k in range(5)], 0.0045), '#f6d68a', bevel=0.002, gloss=0.45, shadow=0.1, outline=0.45, ow=0.003)
    S(cv, ells([(0.19, 0.655, 0.017, 0.017), (0.17, 0.685, 0.017, 0.017)]), SKIN[1], bv=0.005, sh=0, ol=0.55)
    mo = toon(cv, 0.4, 0.9, 0.5, '#6a8ac8', SKIN[0], d=1, arm=('@', 0.475, 0.385), arm2=('@', 0.45, 0.41), robe=0.12, hat='scarf', hatc='#ee8a9c',
              expr='smile', apron='#f6f4ee')
    hx_, hy_ = mo.hand
    cv.shape(lines([[(hx_ - 0.008 + 0.006 * k, hy_), (hx_ - 0.006 + 0.006 * k + 0.004 * math.sin(k * 2), hy_ + 0.12 + 0.01 * k)] for k in range(4)], 0.0045), '#f6d68a', bevel=0.002, gloss=0.45, shadow=0.1, outline=0.45, ow=0.003)
    S(cv, ells([(hx_, hy_, 0.018, 0.018), (mo.hand2[0], mo.hand2[1], 0.018, 0.018)]), SKIN[0], bv=0.005, sh=0, ol=0.55)
    gi = toon(cv, 0.27, 0.975, 0.33, '#f0c8d0', SKIN[0], d=1, arm=('@', 0.31, 0.82), arm2=('@', 0.33, 0.84), robe=0.25, hat='scarf', hatc='#fff0a0',
              expr='happy', bare_legs=True, shoe='#c8463a')
    bk = union(ell(0.335, 0.84, 0.05, 0.035) * band(0.83, 9), rect(0.285, 0.81, 0.385, 0.84))
    S(cv, bk, '#c8945a', bv=0.006, sh=0.3, ol=0.55)
    cv.mul(lines([((x, 0.81), (x + 0.01, 0.87)) for x in np.arange(0.29, 0.39, 0.012)], 0.003) * bk, 0.2)
    cv.shape(lines([bez((0.29 + 0.012 * k, 0.81), (0.3 + 0.012 * k, 0.78 - 0.01 * (k % 3)), (0.31 + 0.012 * k, 0.81), 6) for k in range(8)], 0.005), '#f6d68a', bevel=0.002, gloss=0.45, shadow=0.1, outline=0.45, ow=0.003)
    # in the corner: a cosy living room, the same report on the television, an amazed couple, the telephone
    x0, y0, x1, y1 = 0.55, 0.55, 0.935, 0.935
    cv.mul(blur(rrect(x0 + 0.01, y0 + 0.015, x1 + 0.01, y1 + 0.015, 0.03), 0.01), 0.45)
    S(cv, rrect(x0, y0, x1, y1, 0.03), '#f6efd8', bv=0.008, sh=0.0, ol=0.6)
    room = rrect(x0 + 0.014, y0 + 0.014, x1 - 0.014, y1 - 0.014, 0.022)
    cv.over(vgrad('#f4d8a8', '#e8c490', y0, y1), room)
    cv.over('#e0b884', lines([((x, y0), (x, y1)) for x in np.arange(x0 + 0.03, x1, 0.03)], 0.006) * room * 0.5)
    cv.over(vgrad('#a8784a', '#8a5a34', 0.86, y1), room * band(0.86, 1.1))
    S(cv, rrect(0.575, 0.665, 0.695, 0.83, 0.012), '#8a5a32', bv=0.008, sh=0.3, ol=0.55)
    S(cv, lines([((0.59, 0.83), (0.585, 0.865)), ((0.68, 0.83), (0.685, 0.865))], 0.006), '#5a3a20', bv=0.002, sh=0.2, ol=0.45)
    scr = rrect(0.588, 0.678, 0.668, 0.77, 0.018)
    cv.shape(scr, vgrad('#d8e4e4', '#9aaab0', 0.678, 0.77), bevel=0.006, depth=-1, gloss=0.4, shadow=0, outline=0.6, ow=0.005)
    cv.over('#6a7a72', ell(0.628, 0.71, 0.022, 0.016) * scr)
    cv.over('#e8ecd8', lines([[(0.612 + 0.005 * k, 0.715), (0.612 + 0.005 * k, 0.74 + 0.004 * (k % 3))] for k in range(8)], 0.0025) * scr)
    cv.over('#5a6a62', line([(0.628, 0.72), (0.628, 0.76)], 0.004) * scr)
    S(cv, ells([(0.682, 0.69, 0.006, 0.006), (0.682, 0.715, 0.006, 0.006)]), '#e8c050', bv=0.002, sh=0, ol=0.4, gl=0.6)
    S(cv, lines([((0.635, 0.665), (0.61, 0.615)), ((0.64, 0.665), (0.67, 0.62))], 0.003), '#3a3a3a', bv=0, sh=0.1, ol=0.3)
    cv.glow(scr, '#e8f4ff', 0.02, 0.35)
    S(cv, rrect(0.705, 0.715, 0.92, 0.82, 0.02), '#6ab8a0', bv=0.012, sh=0.3, ol=0.55)
    hb = toon(cv, 0.76, 0.86, 0.25, '#7a6a5a', SKIN[1], d=-1, sit='stool', arm=('@', 0.72, 0.72), arm2=15, hat='hair', hatc='#4a3a2a', expr='amazed', legc='#4a4a5a')
    S(cv, rrect(0.735, 0.725, 0.785, 0.735, 0.004), '#2a2a2a', bv=0.001, sh=0, ol=0.3)
    wf = toon(cv, 0.865, 0.86, 0.24, '#e87a8a', SKIN[0], d=-1, sit='stool', arm=('@', 0.83, 0.77), arm2=('@', 0.895, 0.685, 'u'), robe=0.1, hat='bun', hatc='#c8903a', expr='amazed')
    hx_, hy_, hr_ = wf.head
    S(cv, union(line([(hx_ + hr_ * 0.8, hy_ - hr_ * 0.6), (hx_ + hr_ * 1.1, hy_ + hr_ * 0.9)], 0.009), ells([(hx_ + hr_ * 0.8, hy_ - hr_ * 0.7, 0.008, 0.008), (hx_ + hr_ * 1.15, hy_ + hr_ * 1.0, 0.008, 0.008)])), '#1e1e22', bv=0.003, sh=0.1, ol=0.45, gl=0.6)
    S(cv, union(rrect(0.8, 0.775, 0.85, 0.805, 0.008), ell(0.825, 0.775, 0.022, 0.008)), '#1e1e22', bv=0.004, sh=0.25, ol=0.5, gl=0.6)
    cv.shape(ring(0.825, 0.79, 0.009, 0.009, 0.003), '#e8e8e0', bevel=0, shadow=0, outline=0.2)
    S(cv, ell(0.83, 0.77, 0.012), SKIN[0], bv=0.004, sh=0, ol=0.5)
    S(cv, rect(0.705, 0.8, 0.92, 0.85), '#5aa890', bv=0.008, sh=0.25, ol=0.55)
    S(cv, rrect(0.7, 0.77, 0.72, 0.85, 0.008), '#5aa890', bv=0.006, sh=0.2, ol=0.5)
    S(cv, rrect(0.905, 0.77, 0.925, 0.85, 0.008), '#5aa890', bv=0.006, sh=0.2, ol=0.5)
    cv.add('#fff8e0', rmask(0.15, 0.05, 1.0) ** 2 * 0.15)
    return fin(cv)


ICONS['hz_qh_spaghetti_harvest'] = hz_qh_spaghetti_harvest


# ============================================================== 16. The circle in the wheat (southern England, 1976-1991)
def hz_qh_crop_circles():
    cv = Canvas(4116)
    rng = cv.rng
    cv.fill(vgrad('#4a5a9c', '#f8c88c', 0.0, 0.34))
    cv.add('#fff0c0', rmask(0.12, 0.34, 0.55) ** 2 * 0.7)
    cv.over('#fffbe8', ell(0.12, 0.338, 0.032, soft=1.5) * band(-1, 0.338))
    cv.glow(ell(0.12, 0.338, 0.03) * band(-1, 0.338), '#ffe8a0', 0.04, 0.8)
    cv.over('#c87a8a', np.clip((noise(rng, 4, 2) - 0.55) * 3, 0, 1) * band(0.12, 0.28) * 0.35)
    hedge = union(band(0.33, 0.35), ells([(x, 0.332, 0.03 + 0.02 * rng.random(), 0.012 + 0.012 * rng.random()) for x in np.arange(XMIN, XMAX, 0.05)]))
    cv.over('#3a4238', hedge)
    # the golden field, rows running away from us
    fld = band(0.345, 1.1, 1.0)
    cv.over(vgrad('#e8b860', '#c48a34', 0.345, 1.0), fld)
    streak = np.clip((noise(rng, 60, 2) - 0.3), 0, 1)
    cv.img = np.clip(cv.img * (1 + (0.14 * streak[..., None] - 0.07) * fld[..., None]), 0, 1)
    cv.mul(lines([((XMIN, y), (XMAX, y)) for y in 0.345 + 0.65 * (np.linspace(0.02, 1, 22) ** 1.8)], 0.0025) * fld, 0.12)
    # the formation: a great ring with a disc and a standing ring, satellites and a path, pressed flat into the crop
    def flat(cx, cy, rx):
        return rx * (0.16 + (cy - 0.34) * 0.75)
    pressed = Z()
    standing = Z()
    cx, cy, rx = 0.6, 0.47, 0.27
    ry = flat(cx, cy, rx)
    pressed = union(pressed, ring(cx, cy, rx, ry, 0.016), ell(cx, cy, rx * 0.72, ry * 0.72))
    standing = union(standing, ring(cx, cy, rx * 0.46, ry * 0.46, 0.014), ell(cx, cy, rx * 0.08, ry * 0.08))
    for (sx, sy, sr) in ((0.2, 0.44, 0.07), (0.08, 0.415, 0.036), (0.98, 0.5, 0.075)):
        sry = flat(sx, sy, sr)
        pressed = union(pressed, ell(sx, sy, sr, sry))
        standing = union(standing, ell(sx, sy, sr * 0.2, sry * 0.2))
    pressed = union(pressed, line([(0.27, 0.448), (cx - rx, cy - 0.008)], 0.008), line([(0.116, 0.42), (0.13, 0.425)], 0.006), line([(cx + rx, cy + 0.008), (0.905, 0.497)], 0.008))
    pressed = sub(pressed, standing)
    cv.over('#f4e2a8', pressed)
    sw = []
    for k in range(1, 8):
        sw.append(arc(cx, cy, rx * 0.1 * k, ry * 0.1 * k, 0, 360, 0.002))
    cv.mul(union(*sw) * pressed, 0.18)
    cv.mul(sub(pressed, shift(pressed, 0.025, 0.0)), 0.35)
    # tourists with cameras and a serious scientist, at the far edge
    tour = [(0.43, 0.392, 0.085, '#e04a3a'), (0.49, 0.389, 0.08, '#3a7ad0'), (0.555, 0.387, 0.085, '#f0c040'), (0.62, 0.388, 0.08, '#4aa860'), (0.685, 0.39, 0.085, '#c858a8'), (0.37, 0.396, 0.08, '#f08a30')]
    crowd(cv, [(x, b, s, c, SKIN[i % 4], -1 if x > 0.5 else 1, 120, 'hair', '#3a2416', None) for i, (x, b, s, c) in enumerate(tour)], rng, sh=0.1, ol=0.45)
    for (x, b, s, c) in tour[::2]:
        hy_ = b - s * 0.86
        d_ = -1 if x > 0.5 else 1
        kx = x + d_ * s * 0.14
        cv.shape(rect(kx - 0.009, hy_ - 0.002, kx + 0.009, hy_ + 0.011), '#1e1e22', bevel=0, shadow=0, outline=0.3, ow=0.003)
        cv.glow(ell(kx + d_ * 0.01, hy_ + 0.004, 0.003), '#ffffff', 0.01, 1.0)
        cv.add('#ffffff', star(kx + d_ * 0.01, hy_ + 0.004, 0.011, 4, 0.25))
    crowd(cv, [(0.84, 0.41, 0.09, '#f4f4f0', SKIN[1], -1, 70, 'hair', '#9a9a9a', None)], rng, sh=0.1, ol=0.45)
    S(cv, union(lines([((0.8, 0.41), (0.815, 0.36)), ((0.83, 0.41), (0.815, 0.36)), ((0.815, 0.41), (0.815, 0.36))], 0.003), rect(0.805, 0.35, 0.828, 0.362)), '#4a4a50', bv=0.001, sh=0.1, ol=0.35)
    # the two elderly men stroll away, very innocently: one with a long plank, the other with a coil of rope
    for (x, b, L) in ((0.24, 0.97, 0.42), (0.5, 0.985, 0.4)):
        cv.mul(blur(poly([(x - 0.05, b), (x + 0.05, b), (x + L + 0.1, b - 0.035), (x + L + 0.08, b - 0.05)]), 0.006), 0.32)
    lt = ('#ffd890', -1, -0.3, 0.55)
    om = toon(cv, 0.24, 0.97, 0.5, '#7a6650', SKIN[1], d=-1, arm=('@', 0.19, 0.605), arm2=(-20, 10), leg=18, leg2=-18, hat='flatcap', hatc='#5a4a3a',
              expr='innocent', legc='#4a4a48', lit=lt)
    pl = ribbon([(0.03, 0.57), (0.5, 0.645)], 0.022, 0.022)
    S(cv, pl, '#d8b47a', bv=0.006, sh=0.35, ol=0.55, gl=0.3)
    cv.mul(lines([((0.03, 0.572), (0.5, 0.647))], 0.002) * pl, 0.25)
    S(cv, union(ring(0.06, 0.585, 0.013, 0.019, 0.004), ring(0.48, 0.657, 0.013, 0.019, 0.004)), '#a8844a', bv=0.001, sh=0.1, ol=0.4)
    S(cv, ell(0.19, 0.605, 0.02), SKIN[1], bv=0.007, sh=0, ol=0.55)
    rm = toon(cv, 0.5, 0.985, 0.5, '#4e5a48', SKIN[2], d=-1, arm=('@', 0.46, 0.69), arm2=(20, 0), leg=-16, leg2=16, hat='flatcap', hatc='#3a4438',
              expr='innocent', legc='#3a3a3c', lit=lt)
    ccx, ccy = 0.472, 0.668
    coil = union(ring(ccx, ccy, 0.046, 0.056, 0.012), ring(ccx, ccy + 0.002, 0.037, 0.046, 0.01), ring(ccx, ccy + 0.004, 0.028, 0.036, 0.008))
    S(cv, coil, '#c8a060', bv=0.004, sh=0.3, ol=0.5, gl=0.3)
    cv.mul(lines([((ccx + 0.046 * math.cos(a), ccy + 0.056 * math.sin(a)), (ccx + 0.032 * math.cos(a + 0.2), ccy + 0.042 * math.sin(a + 0.2))) for a in np.linspace(0, 6.2, 18)], 0.002) * coil, 0.3)
    S(cv, ell(0.46, 0.69, 0.02), SKIN[2], bv=0.007, sh=0, ol=0.55)
    # wheat ears along the bottom edge
    ears = []
    stalks = []
    for x in np.arange(0.0, 1.02, 0.018):
        h = 0.06 + 0.04 * rng.random()
        tx = x + (rng.random() - 0.5) * 0.02
        stalks.append(((x, 1.0), (tx, 1.0 - h)))
        ears.append((tx, 1.0 - h - 0.012, 0.006, 0.016))
    S(cv, lines(stalks, 0.004), '#c89a48', bv=0.001, sh=0.1, ol=0.35)
    S(cv, ells(ears), '#e8c060', bv=0.003, sh=0.15, ol=0.4, gl=0.3)
    cv.add('#ffe0a0', rmask(0.1, 0.35, 1.0) ** 2 * 0.2)
    return fin(cv)


ICONS['hz_qh_crop_circles'] = hz_qh_crop_circles
