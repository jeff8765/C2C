"""Horizons round 2 - random-event pictures (256 px, `event` mode) for the EE (early ages) and EL (later ages) batches.

Each picture is shared by several events of one theme: it sets a scene and a mood.
Render:  PAINT_MODE=event python build_art.py render <ids>
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
import kit_scenery as KS
import kit_people as KP

ICONS = {}


# ============================================================== mask helpers
def rects(rs, soft=0.6):
    im, d = _P._new()
    for (x0, y0, x1, y1) in rs:
        d.rectangle([_P._px(min(x0, x1)), min(y0, y1) * U, _P._px(max(x0, x1)), max(y0, y1) * U], fill=255)
    return _P._arr(im, soft)


def lines(ls, w, soft=0.6):
    im, d = _P._new()
    ww = max(1, int(round(w * U)))
    for seg in ls:
        d.line(_P._p(list(seg)), fill=255, width=ww)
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


def sky2(cv, top, bottom, horizon=0.76, cl='#ffffff', clouds=0.35, scale=5):
    cv.fill(vgrad(top, bottom, 0.0, horizon))
    if clouds:
        n = noise(cv.rng, scale, 3)
        cv.over(cl, np.clip((n - 0.55) * 2.4, 0, 1) * clouds * np.clip(1.15 - YN / max(horizon, 0.01), 0, 1))


def sky2(cv, top, bottom, horizon=0.76, cl='#ffffff', clouds=0.35, scale=5):  # noqa: F811  (December 2026: the older one above stays as reference)
    KS.free_sky(cv, top, bottom, horizon=horizon, cl=cl, clouds=clouds, ns=scale)


def thin(cv, m, col, sh=0.2, ol=0.45, ow=0.007):
    cv.shape(m, col, bevel=0.004, shadow=sh, outline=ol, ow=ow)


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
        L.append((x + nx * w, y + ny * w)); R_.append((x - nx * w, y - ny * w))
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


# ============================================================== figures
def fig(cx, base, s, d=1, arm=0, arm2=0, stride=0.0, lean=0.0, slim=1.0):
    """Person mask facing d. arm / arm2: front / back arm angle (0 down, 90 forward, 160 up); a tuple bends the elbow.
    Returns (mask, front hand)."""
    k = slim
    hr = s * 0.08
    hy = base - s * 0.9
    tw = s * 0.125 * k
    lw = s * 0.07 * k
    aw = s * 0.06 * k
    ox = d * lean * s * 0.12
    m = union(ell(cx + d * lean * s * 0.2, hy, hr),
              poly([(cx - tw + ox, base - s * 0.76), (cx + tw + ox, base - s * 0.76),
                    (cx + tw * 0.75, base - s * 0.42), (cx - tw * 0.75, base - s * 0.42)]),
              ell(cx - tw * 0.72 + ox, base - s * 0.745, tw * 0.3, s * 0.03), ell(cx + tw * 0.72 + ox, base - s * 0.745, tw * 0.3, s * 0.03),
              rect(cx - s * 0.03 + ox * 1.4, base - s * 0.84, cx + s * 0.03 + ox * 1.4, base - s * 0.74))
    sx = stride * s
    hx = s * 0.05 * k
    m = union(m, lines([((cx - hx, base - s * 0.45), (cx - hx - sx, base - lw * 0.4)),
                        ((cx + hx, base - s * 0.45), (cx + hx + sx, base - lw * 0.4))], lw))
    hand = None
    for a, sg in ((arm2, -1), (arm, 1)):
        if a is None:
            continue
        p = (cx + sg * d * tw * 0.78 + ox, base - s * 0.72)
        pts = [p]
        segs = [(a, 0.36)] if not isinstance(a, tuple) else [(a[0], 0.19), (a[1], 0.17)]
        for (aa, L) in segs:
            r = math.radians(aa)
            p = (p[0] + d * math.sin(r) * s * L, p[1] + math.cos(r) * s * L)
            pts.append(p)
        m = union(m, line(pts, aw))
        if sg == 1:
            hand = p
    return m, hand


def fig(cx, base, s, d=1, arm=0, arm2=0, stride=0.0, lean=0.0, slim=1.0):  # noqa: F811  (December 2026: the older one above stays as reference)
    m, h1, h2, h, hr = KP.mask_fig(cx, base, s, d, arm, arm2, stride, lean, slim, 0.08, 0.125, 0.07, 0.06)
    return m, h1


def head(cv, hx, hy, hr, skin, d=1, hat=None, hatc='#3a2a20', lit=None, face=True):
    """Head with optional headwear: cap, hood, cloth, hair, bun, bowler, helmet, tricorn, mortar, headset, nurse, tall."""
    if hat in ('hood', 'cloth') and face and d:
        cv.shape(KP.peg_m(hx, hy, hr, d), skin, bevel=hr * 0.5, gloss=0.15, shadow=0, outline=0.45, ow=0.005)
        KP.peg_face(cv, hx, hy, hr, d, skin)
        KP.wear(cv, hat, hx, hy, hr, d, hatc)
        return
    if hat in ('hood', 'cloth'):
        cv.shape(ell(hx - d * hr * 0.15, hy - hr * 0.05, hr * 1.3, hr * 1.25), hatc, bevel=hr * 0.5, gloss=0.15, shadow=0, outline=0.45, ow=0.005)
        cv.shape(ell(hx + d * hr * 0.3, hy + hr * 0.12, hr * 0.72, hr * 0.82), skin, bevel=hr * 0.4, gloss=0.2, shadow=0, outline=0.3, ow=0.004)
        if face:
            KP.peg_face(cv, hx + d * hr * 0.10, hy + hr * 0.14, hr * 0.92, d, skin, ear=False)
        return
    cv.shape(KP.peg_m(hx, hy, hr, d), skin, bevel=hr * 0.5, gloss=0.15, shadow=0, outline=0.45, ow=0.005)
    if face:
        KP.peg_face(cv, hx, hy, hr, d, skin, hatc if hat in ('hair', 'bun', 'pony') else None)
    KP.under(cv, hx, hy, hr, d, skin, hat)
    if hat == 'hair' or hat == 'bun' or hat == 'pony':
        m = KP.peg_hair(hx, hy, hr, d)
        if hat == 'bun':
            m = union(m, ell(hx - d * hr * 0.9, hy - hr * 0.5, hr * 0.42))
        if hat == 'pony':
            m = union(m, line([(hx - d * hr * 0.9, hy - hr * 0.2), (hx - d * hr * 1.4, hy + hr * 0.5), (hx - d * hr * 1.2, hy + hr * 1.3)], hr * 0.45))
        cv.shape(m, hatc, bevel=hr * 0.3, gloss=0.3, shadow=0, outline=0.4, ow=0.004)
    elif hat == 'cap':
        m = union(ell(hx - d * hr * 0.05, hy - hr * 0.45, hr * 1.12, hr * 0.62) * band(-1, hy - hr * 0.2),
                  ell(hx + d * hr * 0.75, hy - hr * 0.3, hr * 0.6, hr * 0.18))
        cv.shape(m, hatc, bevel=hr * 0.25, gloss=0.2, shadow=0, outline=0.45, ow=0.004)
    elif hat == 'bowler':
        m = union(ell(hx, hy - hr * 0.55, hr * 0.92, hr * 0.85) * band(-1, hy - hr * 0.45), ell(hx, hy - hr * 0.45, hr * 1.35, hr * 0.2))
        cv.shape(m, hatc, bevel=hr * 0.25, gloss=0.4, shadow=0, outline=0.45, ow=0.004)
    elif hat == 'helmet':
        m = union(ell(hx, hy - hr * 0.6, hr * 0.95, hr * 1.35) * band(-1, hy - hr * 0.35), ell(hx, hy - hr * 0.35, hr * 1.25, hr * 0.2),
                  ell(hx, hy - hr * 1.9, hr * 0.22))
        cv.shape(m, hatc, bevel=hr * 0.35, gloss=0.5, shadow=0, outline=0.45, ow=0.004)
    elif hat == 'tricorn':
        m = poly([(hx - hr * 1.55, hy - hr * 0.35), (hx, hy - hr * 1.45), (hx + hr * 1.55, hy - hr * 0.35), (hx, hy - hr * 0.65)])
        cv.shape(m, hatc, bevel=hr * 0.25, gloss=0.2, shadow=0, outline=0.45, ow=0.004)
    elif hat == 'mortar':
        cv.shape(ell(hx, hy - hr * 0.55, hr * 1.0, hr * 0.55) * band(-1, hy - hr * 0.4), hatc, bevel=hr * 0.2, shadow=0, outline=0.4, ow=0.004)
        cv.shape(poly([(hx - hr * 1.5, hy - hr * 1.0), (hx, hy - hr * 1.3), (hx + hr * 1.5, hy - hr * 1.0), (hx, hy - hr * 0.75)]), hatc, bevel=hr * 0.15, shadow=0, outline=0.45, ow=0.004)
    elif hat == 'nurse':
        cv.shape(ell(hx - d * hr * 0.1, hy - hr * 0.55, hr * 1.1, hr * 0.6) * band(-1, hy - hr * 0.3), '#f4f4f0', bevel=hr * 0.2, gloss=0.3, shadow=0, outline=0.35, ow=0.004)
    elif hat == 'tall':
        cv.shape(union(ell(hx, hy - hr * 0.95, hr * 0.85, hr * 0.9), rect(hx - hr * 0.85, hy - hr * 0.95, hx + hr * 0.85, hy - hr * 0.4)),
                 hatc, bevel=hr * 0.3, gloss=0.3, shadow=0, outline=0.45, ow=0.004)
    elif hat == 'headset':
        cv.shape(union(arc(hx, hy - hr * 0.1, hr * 1.1, hr * 1.15, 185, 355, hr * 0.28), ell(hx - d * hr * 0.15, hy + hr * 0.05, hr * 0.42, hr * 0.5)),
                 hatc, bevel=hr * 0.15, gloss=0.4, shadow=0, outline=0.4, ow=0.004)
    if lit is not None:
        cv.add(lit[0], ell(hx, hy, hr * 1.02) * np.clip(((XN - hx) * lit[1] + (YN - hy) * lit[2]) / hr + 0.2, 0, 1) * lit[3])


def person(cv, x, base, s, body, skin='#c8906a', d=1, arm=0, arm2=0, stride=0.0, lean=0.0, legs=None,
           robe=None, robec=None, hat=None, hatc='#3a2a20', sh=0.25, ol=0.5, slim=1.0, lit=None, gloss=0.2):
    """Draw a clothed person. robe = height (fraction of s above the feet) where a robe / skirt / kilt ends
    (0 = full length). Returns (front hand, body mask, head (x, y, r))."""
    m, hand = fig(x, base, s, d, arm, arm2, stride=stride, lean=lean, slim=slim)
    bv = max(0.004, s * 0.035)
    rb = None
    if robe is not None:
        w = s * 0.13 * slim
        rb = poly([(x - w, base - s * 0.62), (x + w, base - s * 0.62), (x + w * 1.45, base - s * robe), (x - w * 1.45, base - s * robe)])
        m = union(m, rb)
    cv.shape(m, body, bevel=bv, gloss=gloss, shadow=sh, outline=ol, ow=0.007)
    if legs is not None:
        top = base - s * (robe if robe is not None else 0.44)
        cv.shape(m * vmask(top, top + 0.004) * (1 - (rb if rb is not None else 0) * 0), legs, bevel=bv * 0.6, gloss=0.1, shadow=0, outline=0)
    if robec is not None and rb is not None:
        cv.shape(rb, robec, bevel=bv, gloss=0.15, shadow=0, outline=0.35, ow=0.005)
    hx, hy, hr = x + d * lean * s * 0.2, base - s * 0.9, s * 0.08
    head(cv, hx, hy, hr, skin, d, hat, hatc, lit)
    return hand, m, (hx, hy, hr)


def person(cv, x, base, s, body, skin='#c8906a', d=1, arm=0, arm2=0, stride=0.0, lean=0.0, legs=None, robe=None, robec=None, hat=None,
           hatc='#3a2a20', sh=0.25, ol=0.5, slim=1.0, lit=None, gloss=0.2, face=True):  # noqa: F811  (December 2026: the older one above stays as reference)
    hand, _, m = KP.ev_person(cv, x, base, s, body, skin, d, arm, arm2, stride, lean, legs, robe, robec, sh, ol, slim, gloss)
    hx, hy, hr = x + d * lean * s * 0.2, base - s * 0.9, s * 0.08
    head(cv, hx, hy, hr, skin, d, hat, hatc, lit, face)
    return hand, m, (hx, hy, hr)


def sitter(cv, x, base, s, body, skin='#c8906a', d=1, arm='knee', hat=None, hatc='#3a2a20', sh=0.25, ol=0.5, face=True, lit=None):
    """Person sitting on the ground, knees toward d. Returns (hand, mask, head)."""
    m = union(poly([(x - s * 0.13, base - s * 0.68), (x + s * 0.13, base - s * 0.68), (x + s * 0.16, base - s * 0.2), (x - s * 0.16, base - s * 0.2)]),
              ell(x, base - s * 0.15, s * 0.18, s * 0.13),
              line([(x + d * s * 0.05, base - s * 0.2), (x + d * s * 0.33, base - s * 0.27), (x + d * s * 0.37, base - s * 0.03)], s * 0.13),
              rect(x - s * 0.03, base - s * 0.76, x + s * 0.03, base - s * 0.66))
    sh_pt = (x + d * s * 0.08, base - s * 0.62)
    if arm == 'knee':
        hand = (x + d * s * 0.33, base - s * 0.36)
        m = union(m, line([sh_pt, (x + d * s * 0.2, base - s * 0.42), hand], s * 0.07))
    elif arm == 'fwd':
        hand = (x + d * s * 0.44, base - s * 0.5)
        m = union(m, line([sh_pt, hand], s * 0.07))
    elif arm == 'up':
        hand = (x + d * s * 0.26, base - s * 0.98)
        m = union(m, line([sh_pt, hand], s * 0.07))
    else:
        hand = (x + d * s * 0.16, base - s * 0.3)
        m = union(m, line([sh_pt, (x + d * s * 0.2, base - s * 0.45), hand], s * 0.07))
    cv.shape(m, body, bevel=max(0.004, s * 0.035), gloss=0.15, shadow=sh, outline=ol, ow=0.007)
    hx, hy, hr = x + d * s * 0.03, base - s * 0.84, s * 0.085
    if face:
        head(cv, hx, hy, hr, skin, d, hat, hatc, lit)
    else:
        cv.shape(ell(hx, hy, hr), body, bevel=hr * 0.4, gloss=0.1, shadow=0, outline=ol, ow=0.006)
        m = union(m, ell(hx, hy, hr))
    return hand, m, (hx, hy, hr)


def quad(cx, base, s, d=1, kind='horse', run=0.0):
    """Four-legged animal mask: horse, donkey, bison, aurochs. run > 0 splays the legs."""
    f = lambda dx: cx + d * dx * s
    parts = []
    if kind == 'bison':
        parts += [ell(f(-0.08), base - s * 0.5, s * 0.36, s * 0.2), ell(f(0.12), base - s * 0.66, s * 0.26, s * 0.25),
                  ell(f(0.36), base - s * 0.46, s * 0.12, s * 0.15), ell(f(0.3), base - s * 0.4, s * 0.1, s * 0.12),
                  line([(f(0.34), base - s * 0.6), (f(0.4), base - s * 0.7), (f(0.46), base - s * 0.66)], s * 0.035),
                  line([(f(-0.42), base - s * 0.56), (f(-0.5), base - s * 0.42)], s * 0.03)]
        legs = [(-0.32, 0.38), (-0.18, 0.38), (0.12, 0.42), (0.24, 0.42)]
        lw = s * 0.07
    elif kind == 'aurochs':
        parts += [ell(f(-0.04), base - s * 0.52, s * 0.42, s * 0.17), ell(f(0.2), base - s * 0.56, s * 0.18, s * 0.17),
                  line([(f(0.3), base - s * 0.6), (f(0.46), base - s * 0.56)], s * 0.1),
                  line([(f(0.44), base - s * 0.62), (f(0.46), base - s * 0.8), (f(0.58), base - s * 0.9)], s * 0.04),
                  line([(f(0.4), base - s * 0.62), (f(0.34), base - s * 0.8), (f(0.4), base - s * 0.92)], s * 0.035),
                  line([(f(-0.44), base - s * 0.56), (f(-0.52), base - s * 0.36)], s * 0.03)]
        legs = [(-0.34, 0.38), (-0.2, 0.38), (0.14, 0.38), (0.26, 0.38)]
        lw = s * 0.065
    elif kind == 'donkey':
        parts += [ell(f(0.0), base - s * 0.54, s * 0.34, s * 0.16),
                  line([(f(0.24), base - s * 0.58), (f(0.36), base - s * 0.8)], s * 0.12),
                  line([(f(0.36), base - s * 0.8), (f(0.5), base - s * 0.7)], s * 0.1),
                  ell(f(0.47), base - s * 0.74, s * 0.09, s * 0.07),
                  line([(f(0.34), base - s * 0.86), (f(0.29), base - s * 0.98)], s * 0.05),
                  line([(f(0.38), base - s * 0.86), (f(0.37), base - s * 0.99)], s * 0.05),
                  line([(f(-0.32), base - s * 0.6), (f(-0.38), base - s * 0.38)], s * 0.035)]
        legs = [(-0.24, 0.42), (-0.14, 0.42), (0.14, 0.42), (0.24, 0.42)]
        lw = s * 0.06
    else:  # horse
        parts += [ell(f(0.0), base - s * 0.55, s * 0.36, s * 0.15),
                  line([(f(0.24), base - s * 0.6), (f(0.4), base - s * 0.86)], s * 0.12),
                  line([(f(0.4), base - s * 0.86), (f(0.56), base - s * 0.74)], s * 0.09),
                  line([(f(0.38), base - s * 0.9), (f(0.36), base - s * 0.98)], s * 0.035),
                  line([(f(-0.34), base - s * 0.62), (f(-0.46), base - s * 0.5), (f(-0.5), base - s * 0.3)], s * 0.06)]
        legs = [(-0.28, 0.44), (-0.16, 0.44), (0.16, 0.44), (0.27, 0.44)]
        lw = s * 0.055
    for i, (o, top) in enumerate(legs):
        spl = run * (1 if i in (1, 3) else -1) * 0.12
        parts.append(line([(f(o), base - s * top), (f(o + spl * (1 if o > 0 else -1)), base - s * 0.02)], lw))
    return union(*parts)


def mammoth(cv, cx, base, s, d=1, col='#5a3a26', tusk='#efe6d0', frost=0.5, lit=None):
    f = lambda dx: cx + d * dx * s
    body = union(ell(f(-0.06), base - s * 0.52, s * 0.42, s * 0.3), ell(f(0.14), base - s * 0.72, s * 0.27, s * 0.24),
                 ell(f(0.37), base - s * 0.64, s * 0.17, s * 0.2), ell(f(0.33), base - s * 0.85, s * 0.12, s * 0.1))
    legs = rects([(f(o) - s * 0.075, base - s * 0.42, f(o) + s * 0.075, base) for o in (-0.34, -0.16, 0.08, 0.24)])
    trunk = line([(f(0.47), base - s * 0.6), (f(0.55), base - s * 0.38), (f(0.52), base - s * 0.15), (f(0.45), base - s * 0.12)], s * 0.08)
    fringe = polys([[(f(o), base - s * 0.32), (f(o + 0.035), base - s * 0.16), (f(o + 0.07), base - s * 0.3)] for o in np.arange(-0.44, 0.3, 0.06)])
    m = union(body, legs, trunk, fringe)
    cv.shape(m, col, bevel=s * 0.12, gloss=0.12, shadow=0.3, outline=0.55, ow=0.008)
    hair = lines([((f(o), base - s * 0.7 + 0.02 * math.sin(o * 40)), (f(o - 0.03), base - s * 0.25)) for o in np.arange(-0.44, 0.36, 0.05)], 0.004)
    cv.mul(hair * m, 0.3)
    cv.over('#eef4fc', m * vmask(base - s * 0.62, base - s * 0.98) * frost)
    cv.shape(ell(f(0.41), base - s * 0.7, s * 0.022), '#140c08', bevel=0, shadow=0, outline=0)
    tm = line([(f(0.44), base - s * 0.5), (f(0.6), base - s * 0.34), (f(0.72), base - s * 0.42), (f(0.7), base - s * 0.56)], s * 0.045)
    cv.shape(tm, tusk, bevel=s * 0.02, gloss=0.5, shadow=0.2, outline=0.45, ow=0.005)
    if lit is not None:
        rim(cv, m, lit, d * 0.0 + 1, -0.4, 0.55, 0.008)
    return m


def jar(cx, base, h, w):
    return union(ell(cx, base - h * 0.45, w * 0.5, h * 0.36), rect(cx - w * 0.17, base - h * 0.92, cx + w * 0.17, base - h * 0.7),
                 rrect(cx - w * 0.26, base - h * 1.0, cx + w * 0.26, base - h * 0.9, w * 0.05),
                 poly([(cx - w * 0.3, base - h * 0.25), (cx + w * 0.3, base - h * 0.25), (cx + w * 0.08, base), (cx - w * 0.08, base)]))


def sqship(cv, cx, base, s, tilt=0.0, hull='#4a3020', sail='#e6dcc4', sails=True, masts=2, sh=0.3, dark=0.0):
    """Square-rigged wooden ship. tilt in degrees (rotation about the waterline)."""
    R_ = (lambda m: rot(m, tilt, cx, base)) if tilt else (lambda m: m)
    pos = {2: [(-0.06, 1.0), (0.26, 0.78)], 3: [(-0.24, 0.86), (0.02, 1.0), (0.26, 0.82)]}[masts]
    rig = []
    for (o, h) in pos:
        mx = cx + o * s
        rig += [((mx, base - s * h), (cx - s * 0.48, base - s * 0.26)), ((mx, base - s * h), (cx + s * 0.62, base - s * 0.32))]
    rig.append(((cx + s * 0.5, base - s * 0.22), (cx + s * 0.8, base - s * 0.42)))
    thin(cv, R_(lines(rig, 0.004)), darken(hull, 0.3), sh=0.0, ol=0.3, ow=0.004)
    hm = union(poly([(cx - s * 0.54, base - s * 0.3), (cx - s * 0.44, base - s * 0.17), (cx + s * 0.42, base - s * 0.17), (cx + s * 0.58, base - s * 0.26),
                     (cx + s * 0.4, base), (cx - s * 0.36, base)]),
               rect(cx - s * 0.54, base - s * 0.34, cx - s * 0.3, base - s * 0.17))
    cv.shape(R_(hm), hull, bevel=0.012, gloss=0.3, shadow=sh)
    cv.over(lighten(hull, 0.35), R_(rect(cx - s * 0.46, base - s * 0.13, cx + s * 0.46, base - s * 0.1)) * R_(hm) * 0.7)
    for (o, h) in pos:
        mx = cx + o * s
        cv.shape(R_(rect(mx - s * 0.012, base - s * h, mx + s * 0.012, base - s * 0.16)), darken(hull, 0.15), bevel=0.003, shadow=0, outline=0.4, ow=0.005)
        if sails:
            for (y0, y1, w) in ((h * 0.92, h * 0.62, 0.17), (h * 0.57, h * 0.26, 0.23)):
                a, b_ = base - s * y0, base - s * y1
                ym = (a + b_) / 2
                sm = union(poly([(mx - s * w, a), (mx + s * w, a), (mx + s * w * 1.1, ym), (mx + s * w * 0.9, b_), (mx - s * w * 0.9, b_), (mx - s * w * 1.1, ym)]),
                           ell(mx, b_, s * w * 0.9, s * 0.045))
                cv.shape(R_(sm), sail, bevel=s * 0.06, depth=1.1, gloss=0.1, shadow=0.15, outline=0.45, ow=0.005)
                cv.mul(R_(sm * hmask(mx - s * w, mx + s * w * 1.1)), 0.3)
                cv.shape(R_(line([(mx - s * w * 1.05, base - s * y0), (mx + s * w * 1.05, base - s * y0)], s * 0.014)), darken(hull, 0.1), bevel=0.002, shadow=0, outline=0.3, ow=0.003)
        else:
            for (y, w) in ((h * 0.88, 0.17), (h * 0.58, 0.24), (h * 0.3, 0.28)):
                cv.shape(R_(rrect(mx - s * w, base - s * y - s * 0.018, mx + s * w, base - s * y + s * 0.018, s * 0.015)), sail, bevel=0.004, shadow=0, outline=0.4, ow=0.004)
    if dark:
        allm = R_(union(hm, *[rect(cx + o * s - s * 0.3, base - s * h, cx + o * s + s * 0.3, base - s * 0.16) for (o, h) in pos]))
        cv.mul(allm, dark)
    return R_(hm)


# ============================================================== EE: early ages
def hz_ee_hard_winter():
    cv = Canvas(5101)
    sky2(cv, '#1c2644', '#eda78a', horizon=0.6, cl='#b4b8d6', clouds=0.35)
    sx, sy = 0.78, 0.5
    cv.add('#ffb27a', rmask(sx, sy, 0.6) ** 2 * 0.8)
    cv.glow(ell(sx, sy, 0.05), '#ffc890', 0.06, 1.0)
    cv.over('#fff2d4', ell(sx, sy, 0.042, soft=2.0))
    K.mountains(cv, 0.63, '#55627f', n=5, height=0.2, snow=True)
    cv.over('#d8a8b0', np.clip(1 - np.abs(YN - 0.61) / 0.06, 0, 1) * 0.5)
    cv.over(vgrad('#d0d9ea', '#7e8cae', 0.6, 1.0), band(0.615, 1.1, 1.5))
    K.hills(cv, 0.71, '#c8d3e8', 0.025, seed_scale=4, soft=2.0)
    cv.add('#ffaa88', rmask(sx, 0.64, 0.55) * band(0.6, 1.1) * 0.35)
    # mammoths trapped in the drifts
    for (x, b, s, d) in ((0.84, 0.8, 0.19, -1), (0.66, 0.92, 0.3, -1)):
        mammoth(cv, x, b, s, d, col='#5e3c28', frost=0.55, lit='#ffb890')
        drift = union(ell(x, b + 0.004, s * 0.72, s * 0.13), ell(x + s * 0.35, b - 0.004, s * 0.3, s * 0.1), ell(x - s * 0.4, b + 0.006, s * 0.35, s * 0.11))
        cv.shape(drift, '#e2eaf6', bevel=0.02, gloss=0.35, shadow=0.15, outline=0.2)
    # camp smoke behind the ridge
    sm = blur(line([(0.04, 0.5), (0.03, 0.4), (0.07, 0.3), (0.06, 0.2), (0.12, 0.1)], 0.04), 0.012)
    cv.over('#5a5a70', sm * 0.6)
    # ridge in the foreground
    ridge = poly([(XMIN - 0.1, 0.5), (0.05, 0.5), (0.17, 0.49), (0.29, 0.52), (0.37, 0.58), (0.42, 0.7), (0.45, 0.86), (0.43, 1.1), (XMIN - 0.1, 1.1)], soft=1.0)
    cv.shape(ridge, vgrad('#d4dcec', '#7684a6', 0.5, 1.0), bevel=0.03, gloss=0.3, shadow=0.35)
    cv.add('#ffc0a0', ridge * hmask(0.1, 0.45) * vmask(1.0, 0.5) * 0.3)
    # hunters on the crest, furs lit by the low sun
    for (x, b, s, arm, c) in ((0.09, 0.508, 0.26, 165, '#b8642a'), (0.18, 0.5, 0.29, 0, '#c87a34'), (0.27, 0.528, 0.25, 160, '#a85a26')):
        hand, m, _ = person(cv, x, b, s, c, skin='#7a4a30', d=1, arm=arm, arm2=15, robe=0.3, legs='#4a3020', hat='hood', hatc=darken(c, 0.12))
        if arm > 90:
            sp = line([(hand[0] - 0.01, hand[1] + 0.13), (hand[0] + 0.02, hand[1] - 0.17)], 0.008)
            tip = (hand[0] + 0.02, hand[1] - 0.17)
        else:
            sp = line([(hand[0] + 0.005, b), (hand[0] + 0.012, b - s * 1.3)], 0.008)
            tip = (hand[0] + 0.012, b - s * 1.3)
        thin(cv, sp, '#6a4a2a', sh=0.1, ol=0.45)
        cv.shape(poly([(tip[0] - 0.01, tip[1] + 0.012), (tip[0] + 0.004, tip[1] - 0.03), (tip[0] + 0.014, tip[1] + 0.01)]), '#d0d0d8', bevel=0.004, shadow=0, outline=0.4, ow=0.004)
        rim(cv, m, '#ffb070', 1, -0.3, 0.6, 0.006)
    hand, m, _ = person(cv, 0.355, 0.585, 0.22, '#8a5a3a', skin='#7a4a30', d=1, arm=(70, 30), arm2=10, lean=0.6, robe=0.05, hat='hood', hatc='#c8c0b4')
    thin(cv, line([(hand[0] - 0.01, hand[1] - 0.04), (hand[0] + 0.03, 0.59)], 0.008), '#5a3a20', sh=0.1, ol=0.45)
    rim(cv, m, '#ffb070', 1, -0.3, 0.6, 0.006)
    sparkles(cv, 170, -0.05, 0.0, 1.05, 1.0, '#ffffff', 0.002, 0.0055, a=0.85, glow=0.3)
    return fin(cv)


ICONS['hz_ee_hard_winter'] = hz_ee_hard_winter


def hz_ee_campfire():
    cv = Canvas(5102)
    cv.fill(vgrad('#02040a', '#0d1630', 0.0, 0.58))
    K.stars(cv, 50, region=lambda x, y: y < 0.42)
    tr = polys([[(x - 0.04, 0.6), (x, 0.6 - h), (x + 0.04, 0.6)] for x, h in zip(np.arange(-0.02, 1.06, 0.045), 0.1 + 0.08 * np.abs(np.sin(np.arange(25) * 1.7)))])
    cv.flat(tr, '#050a14')
    cv.over(vgrad('#1c140e', '#070505', 0.58, 1.0), band(0.585, 1.1, 1.5))
    fx, fy = 0.5, 0.82
    L = rmask(fx, fy - 0.06, 0.62)
    K.tent(cv, 0.19, 0.67, 0.38, col='#7a5634', dark='#140a06')
    K.tent(cv, 0.71, 0.635, 0.26, col='#6a4a2e', dark='#140a06')
    # drying frame with herb bundles
    thin(cv, lines([((0.29, 0.66), (0.31, 0.44)), ((0.43, 0.66), (0.41, 0.44)), ((0.27, 0.46), (0.45, 0.455))], 0.01), '#5a4028', sh=0.2)
    for i, x in enumerate(np.arange(0.31, 0.43, 0.024)):
        hb = union(line([(x, 0.455), (x, 0.48)], 0.003), poly([(x - 0.012, 0.48), (x + 0.012, 0.48), (x + 0.006, 0.53 + 0.01 * (i % 2)), (x - 0.006, 0.53 + 0.01 * (i % 2))]))
        cv.shape(hb, ['#6a7a3a', '#8a7a3a', '#5a6a30'][i % 3], bevel=0.004, shadow=0.1, outline=0.4, ow=0.004)
    # darkness and firelight on the camp
    cv.mul((1 - L) * band(0.0, 1.1), 0.6)
    cv.add('#ff8a30', L ** 2 * 0.4)
    cv.glow(ell(fx, fy - 0.08, 0.06), '#ff9030', 0.1, 0.45)
    # people around the hearth, lit from the fire
    sk = '#a86a40'

    def warm(x, b, s, d, arm, c, hat, hc):
        lx, ly = (fx - x), (fy - 0.12 - (b - s * 0.5))
        ln = math.hypot(lx, ly) or 1
        lx, ly = lx / ln, ly / ln
        hand, m, hh = sitter(cv, x, b, s, c, sk, d=d, arm=arm, hat=hat, hatc=hc, lit=('#ffb060', lx, ly, 0.6))
        rim(cv, m, '#ffa040', lx, ly, 0.95, 0.011)
        cv.add('#ff8a30', m * np.clip((XN - x) * lx * 8, 0, 1) * 0.12)
        return hand

    warm(0.37, 0.765, 0.22, 1, 'fwd', '#2e1a0c', 'hair', '#140c08')
    warm(0.63, 0.76, 0.22, -1, 'knee', '#3a200e', 'hair', '#1a100a')
    st = [(fx + 0.13 * math.cos(a), fy + 0.035 * math.sin(a), 0.024, 0.016) for a in np.linspace(0, 6.283, 11)[:-1]]
    cv.shape(ells(st), '#5a4a40', bevel=0.01, gloss=0.2, shadow=0.2)
    cv.add('#ff9a40', ells(st) * 0.35)
    cv.shape(lines([((fx - 0.08, fy + 0.01), (fx + 0.07, fy - 0.03)), ((fx + 0.08, fy + 0.01), (fx - 0.06, fy - 0.03))], 0.02), '#3a2414', bevel=0.006, shadow=0, outline=0.4)
    K.flame(cv, fx, fy, 0.24, glow=False)
    cv.add('#ffd080', ell(fx, fy - 0.06, 0.05, 0.07, soft=4.0) * 0.5)
    sparkles(cv, 26, fx - 0.08, fy - 0.42, fx + 0.1, fy - 0.2, '#ffc060', 0.002, 0.005, a=1.0, glow=0.6)
    warm(0.22, 0.88, 0.32, 1, 'knee', '#3a2410', 'hair', '#140c08')
    hand = warm(0.78, 0.88, 0.32, -1, 'fwd', '#2a2018', 'hood', '#7a7064')
    roots = lines([((hand[0] + 0.01, hand[1] - 0.01), (hand[0] - 0.045, hand[1] + 0.025 + 0.012 * k)) for k in range(4)], 0.008)
    cv.shape(union(roots, ell(hand[0] + 0.005, hand[1], 0.014)), '#c08850', bevel=0.003, shadow=0.15, outline=0.5, ow=0.004)
    # strangers arriving out of the dark
    for (x, b, s, arm) in ((0.85, 0.665, 0.25, 30), (0.905, 0.675, 0.21, 0)):
        hand, m, hh = person(cv, x, b, s, '#0e1018', '#0e1018', d=-1, arm=arm, arm2=10, robe=0.2, sh=0.1, ol=0.6, gloss=0.0)
        if arm:
            thin(cv, line([(hand[0], hand[1] + 0.08), (hand[0] - 0.01, hand[1] - 0.16)], 0.006), '#14141c', sh=0.0)
        rim(cv, union(m, ell(hh[0], hh[1], hh[2])), '#ff9a48', -1, -0.2, 0.55, 0.005)
    # child seen from behind in the foreground
    _, m, hh = sitter(cv, 0.36, 1.06, 0.4, '#140c08', '#140c08', d=1, arm='knee', face=False, sh=0.2)
    rim(cv, m, '#ffa050', 0.4, -1, 0.7, 0.006)
    return fin(cv)


ICONS['hz_ee_campfire'] = hz_ee_campfire


def hz_ee_cave_painting():
    cv = Canvas(5103)
    tx, ty = 0.84, 0.44
    n = noise(cv.rng, 6, 4)
    cv.fill(rgrad(tx - 0.2, ty + 0.05, 0.95, '#dca064', '#1a0c06', 0.85))
    cv.img = np.clip(cv.img * (0.72 + 0.55 * n[..., None]), 0, 1)
    n2 = noise(cv.rng, 3, 3)
    cv.mul(np.clip((n2 - 0.5) * 3.5, 0, 1), 0.3)
    cv.add('#ffd8a0', np.clip((noise(cv.rng, 12, 2) - 0.6) * 3, 0, 1) * rmask(tx, ty, 0.7) * 0.25)
    # the painted herd
    pn = noise(cv.rng, 30, 2)
    paint_tex = 0.62 + 0.38 * pn

    def painted(m, col, a=0.85, outline=None):
        mm = blur(m, 0.002)
        cv.over(col, mm * paint_tex * a)
        if outline:
            inner = np.clip((blur(m, 0.006) - 0.55) * 4, 0, 1)
            cv.over(outline, np.clip(mm - inner, 0, 1) * paint_tex * 0.85)

    painted(quad(0.44, 0.4, 0.46, 1, 'aurochs', run=0.3), '#8a2814', 0.8, '#1a0e08')
    painted(quad(0.62, 0.52, 0.3, -1, 'horse', run=0.6), '#1c120c', 0.85)
    painted(quad(0.33, 0.62, 0.3, 1, 'bison', run=0.2), '#a8401c', 0.85, '#1a0e08')
    painted(ell(0.37, 0.535, 0.06, 0.045), '#1a0e08', 0.55)
    painted(quad(0.7, 0.3, 0.2, 1, 'horse', run=0.4), '#7a2a14', 0.7)
    for (hx, hy, ang) in ((0.22, 0.24, -10), (0.28, 0.2, 15)):
        hm = union(ell(hx, hy, 0.022, 0.026), *[line([(hx + 0.006 * (k - 2), hy - 0.01), (hx + 0.012 * (k - 2), hy - 0.05 + 0.008 * abs(k - 2))], 0.008) for k in range(5)])
        painted(rot(hm, ang, hx, hy), '#a8301c', 0.6)
    # stalactites and floor
    stal = polys([[(x - w, -0.02), (x + w, -0.02), (x + 0.004, h)] for x, w, h in ((0.2, 0.05, 0.12), (0.34, 0.03, 0.08), (0.52, 0.06, 0.14), (0.66, 0.035, 0.09), (0.8, 0.05, 0.16))], soft=1.5)
    cv.shape(stal, '#4a2a16', bevel=0.02, gloss=0.2, shadow=0.3, outline=0.3)
    K.hills(cv, 0.86, '#3a2212', 0.025, seed_scale=6)
    # narrow opening with the children
    slit = poly([(0.1, 0.3), (0.17, 0.32), (0.2, 0.6), (0.19, 0.88), (0.08, 0.9), (0.09, 0.6)], soft=2.0)
    cv.over(vgrad('#7a8aa0', '#2a3040', 0.3, 0.9), slit)
    cv.add('#c8d8f0', slit * vmask(0.9, 0.3) * 0.3)
    for (x, b, s) in ((0.12, 0.88, 0.26), (0.17, 0.9, 0.3)):
        _, m, hh = person(cv, x, b, s, '#1a1410', '#1a1410', d=1, arm=None, arm2=None, sh=0.0, ol=0.5, gloss=0.0)
        rim(cv, union(m, ell(hh[0], hh[1], hh[2])), '#ffb070', 1, 0, 0.6, 0.006)
    cv.mul(sub(hmask(0.24, 0.06), slit), 0.45)
    # the painter, ochre on hands, a pot of colour
    kx, kb, s = 0.6, 0.92, 0.42
    km = union(ell(kx - s * 0.06, kb - s * 0.88, s * 0.085),
               poly([(kx - s * 0.16, kb - s * 0.76), (kx + s * 0.06, kb - s * 0.76), (kx + s * 0.1, kb - s * 0.32), (kx - s * 0.08, kb - s * 0.32)]),
               line([(kx, kb - s * 0.3), (kx - s * 0.18, kb - s * 0.06), (kx + s * 0.22, kb - s * 0.04)], s * 0.13),
               line([(kx + s * 0.05, kb - s * 0.32), (kx + s * 0.3, kb - s * 0.05)], s * 0.12))
    arm_pts = [(kx - s * 0.1, kb - s * 0.7), (kx - s * 0.28, kb - s * 0.78), (kx - s * 0.42, kb - s * 0.92)]
    km = union(km, line(arm_pts, s * 0.065))
    cv.shape(km, '#a06438', bevel=0.012, gloss=0.25, shadow=0.35)
    cv.shape(poly([(kx - s * 0.1, kb - s * 0.42), (kx + s * 0.12, kb - s * 0.42), (kx + s * 0.18, kb - s * 0.16), (kx - s * 0.12, kb - s * 0.16)]), '#5a3a1c', bevel=0.008, shadow=0, outline=0.4)
    cv.shape(ell(kx - s * 0.04, kb - s * 0.93, s * 0.09, s * 0.06) * band(-1, kb - s * 0.9), '#2a1a10', bevel=0.004, shadow=0, outline=0.3)
    cv.shape(ell(arm_pts[-1][0], arm_pts[-1][1], 0.016), '#c03a1a', bevel=0.006, shadow=0, outline=0.4, ow=0.004)
    rim(cv, km, '#ffc070', 1, -0.3, 0.55, 0.006)
    cv.shape(ell(0.83, 0.92, 0.05, 0.03), '#6a4a30', bevel=0.012, gloss=0.2, shadow=0.3)
    cv.shape(ell(0.83, 0.905, 0.038, 0.012), '#b0381a', bevel=0.004, shadow=0, outline=0.2)
    # torch wedged in the rock
    thin(cv, line([(0.9, 0.62), (tx, ty + 0.02)], 0.016), '#4a2a14', sh=0.2)
    cv.glow(ell(tx, ty - 0.03, 0.05), '#ffa040', 0.15, 0.8)
    K.flame(cv, tx, ty + 0.01, 0.12)
    sparkles(cv, 10, tx - 0.04, ty - 0.2, tx + 0.04, ty - 0.08, '#ffc060', 0.002, 0.004, glow=0.5)
    return fin(cv, vig=0.45)


ICONS['hz_ee_cave_painting'] = hz_ee_cave_painting


def hz_ee_craft_yard():
    cv = Canvas(5104)
    sky2(cv, '#2f6a8a', '#f6c08a', horizon=0.6, cl='#ffe8c8', clouds=0.15)
    cv.add('#ffd0a0', rmask(0.15, 0.62, 0.5) * 0.4)
    # mud-brick houses
    for (x0, x1, top, c) in ((XMIN, 0.2, 0.42, '#c08452'), (0.18, 0.44, 0.36, '#b8784a'), (0.42, 0.62, 0.45, '#c88c58'), (0.6, XMAX, 0.39, '#b47248')):
        cv.shape(rect(x0, top, x1, 0.66), c, bevel=0.012, gloss=0.1, shadow=0.25)
        cv.shape(rect(x0 - 0.005, top - 0.012, x1 + 0.005, top + 0.008), darken(c, 0.15), bevel=0.005, shadow=0)
        for xx in np.arange(x0 + 0.04, x1 - 0.04, 0.09):
            cv.shape(rect(xx, top + 0.06, xx + 0.03, top + 0.1), '#2a160c', bevel=0, shadow=0, outline=0, grad=0)
        bl = lines([((x0, top + 0.012 * 1 + k * 0.03), (x1, top + 0.012 + k * 0.03)) for k in range(1, 9)], 0.003)
        cv.mul(bl * rect(x0, top, x1, 0.66), 0.12)
    K.land(cv, '#9a5a34', 0.66, haze_col='#f0b880', haze=0.25)
    # reed awning with jars and vats in its shade
    aw = poly([(XMIN - 0.05, 0.42), (0.44, 0.48), (0.44, 0.51), (XMIN - 0.05, 0.45)])
    cv.mul(poly([(XMIN - 0.05, 0.66), (0.44, 0.66), (0.5, 0.9), (XMIN - 0.05, 0.9)], soft=4.0), 0.35)
    thin(cv, rects([(0.06, 0.47, 0.075, 0.86), (0.4, 0.5, 0.415, 0.86)]), '#6a4a28', sh=0.25)
    cv.shape(aw, '#d0a858', bevel=0.008, gloss=0.2, shadow=0.35)
    cv.mul(lines([((x, 0.42 + (x - XMIN) * 0.12), (x + 0.01, 0.45 + (x - XMIN) * 0.12)) for x in np.arange(XMIN, 0.44, 0.015)], 0.003) * aw, 0.35)
    for i, (x, b, h, w) in enumerate(((0.1, 0.8, 0.2, 0.09), (0.18, 0.81, 0.23, 0.1), (0.27, 0.8, 0.19, 0.085), (0.35, 0.81, 0.21, 0.09))):
        cv.shape(jar(x, b, h, w), ['#b05a30', '#a04e2a', '#bc6838', '#a85430'][i], bevel=0.02, gloss=0.35, shadow=0.3)
    for (x, b, w) in ((0.14, 0.92, 0.16), (0.32, 0.93, 0.15)):
        vm = union(rect(x - w / 2, b - w * 0.6, x + w / 2, b), ell(x, b, w / 2, w * 0.12))
        cv.shape(vm, '#8a4a28', bevel=0.02, gloss=0.25, shadow=0.35)
        cv.shape(ell(x, b - w * 0.6, w / 2, w * 0.12), '#6a3a1c', bevel=0.006, shadow=0, outline=0.4)
        cv.shape(ell(x, b - w * 0.6, w * 0.42, w * 0.08), '#c89040', bevel=0.004, shadow=0, gloss=0.6, outline=0)
    # the kiln and its smoke
    kx, kb = 0.76, 0.86
    K.puff(cv, kx + 0.02, 0.48, 0.09, n=6, col='#c8b8b0', drift=(-0.07, -0.05), a=0.7)
    km = ell(kx, kb, 0.19, 0.3) * band(-1, kb)
    cv.shape(km, '#a8502c', bevel=0.06, depth=1.3, gloss=0.2, shadow=0.35)
    cv.mul(lines([((kx - 0.19, kb - k * 0.05), (kx + 0.19, kb - k * 0.05)) for k in range(1, 6)], 0.004) * km, 0.18)
    cv.shape(ell(kx, kb - 0.29, 0.04, 0.015), '#3a1a0c', bevel=0.004, shadow=0, outline=0.4)
    mouth = union(rect(kx - 0.075, kb - 0.1, kx + 0.075, kb), ell(kx, kb - 0.1, 0.075, 0.06))
    cv.glow(mouth, '#ff8a20', 0.06, 0.9)
    cv.shape(mouth, rgrad(kx, kb - 0.04, 0.1, '#fff0a0', '#ff6a10'), bevel=0.02, depth=-1.0, gloss=0.0, shadow=0, outline=0.5)
    K.flame(cv, kx, kb - 0.005, 0.07, glow=False)
    # the potter lifting a black, glossy jar
    hand, m, hh = person(cv, 0.5, 0.97, 0.46, '#a86a40', skin='#a86a40', d=1, arm=(70, 95), arm2=(60, 100), lean=-0.15,
                         robe=0.34, robec='#e6dcc0', hat='hair', hatc='#1a100a')
    jx, jy = hand[0] + 0.07, hand[1] + 0.02
    thin(cv, lines([(hand, (jx - 0.02, jy - 0.02)), ((hand[0] - 0.01, hand[1] + 0.03), (jx - 0.02, jy + 0.03))], 0.008), '#3a3030', sh=0.1)
    jm = jar(jx + 0.03, jy + 0.08, 0.15, 0.1)
    cv.glow(jm, '#ff9a40', 0.03, 0.5)
    cv.shape(jm, '#141012', bevel=0.03, gloss=1.0, shadow=0.3)
    cv.add('#ffc080', jm * hmask(jx + 0.06, jx + 0.09) * 0.25)
    rim(cv, m, '#ffb060', 1, 0, 0.5, 0.006)
    return fin(cv)


ICONS['hz_ee_craft_yard'] = hz_ee_craft_yard


def hz_ee_river_flood():
    cv = Canvas(5105)
    sky2(cv, '#8aa2ba', '#e6eae4', horizon=0.3, cl='#a8b0b8', clouds=0.5, scale=7)
    cv.add('#fff8e0', rmask(0.75, 0.12, 0.3) * 0.4)
    K.hills(cv, 0.28, '#7a9aa0', 0.02, seed_scale=5)
    K.hills(cv, 0.31, '#7aa070', 0.015, seed_scale=8)
    # fields in perspective
    cv.over(vgrad('#8ab864', '#4a8a30', 0.31, 1.0), band(0.315, 1.1, 1.2))
    vx, vy = 0.55, 0.12
    stripes = Z()
    for i, xb in enumerate(np.arange(XMIN - 1.0, XMAX + 1.2, 0.09)):
        if i % 2:
            stripes = union(stripes, poly([(vx + (xb - vx) * 0.12, 0.315), (vx + (xb + 0.09 - vx) * 0.12, 0.315), (xb + 0.09, 1.1), (xb, 1.1)], soft=1.0))
    cv.over('#a8c870', stripes * band(0.315, 1.1) * 0.35)
    rows = lines([((vx + (xb - vx) * 0.12, 0.315), (xb, 1.1)) for xb in np.arange(XMIN - 1.0, XMAX + 1.2, 0.03)], 0.002)
    cv.mul(rows * band(0.4, 1.1), 0.18)
    cv.add('#ffffff', vmask(0.6, 0.31) * band(0.31, 0.6) * 0.15)
    # the old bed: empty and cracked
    up = bez((0.47, 0.31), (0.4, 0.4), (0.38, 0.5), 10)
    old = bez((0.38, 0.5), (0.2, 0.62), (0.22, 0.8), 14)[1:] + bez((0.22, 0.8), (0.24, 0.95), (0.4, 1.1), 10)[1:]
    om = ribbon(up[-1:] + old, 0.07, 0.26, 1.0)
    cv.shape(om, '#cbb48c', bevel=0.02, depth=-0.8, gloss=0.1, shadow=0, outline=0.25)
    cn = noise(cv.rng, 26, 2)
    cracks = np.clip(1 - np.abs(cn - 0.5) / 0.025, 0, 1)
    cv.mul(cracks * om, 0.45)
    cv.over('#a8c4d8', ells([(0.25, 0.74, 0.03, 0.008), (0.31, 0.96, 0.05, 0.01)]) * om * 0.7)
    boat = rot(union(ell(0.27, 0.83, 0.07, 0.02) * band(0.83, 1), poly([(0.2, 0.82), (0.19, 0.8), (0.215, 0.83)]), poly([(0.34, 0.82), (0.35, 0.8), (0.325, 0.83)])), 12, 0.27, 0.83)
    cv.shape(boat, '#a88a4a', bevel=0.008, gloss=0.2, shadow=0.35)
    cv.mul(rot(lines([((0.22, 0.832 + k * 0.006), (0.32, 0.832 + k * 0.006)) for k in range(3)], 0.002), 12, 0.27, 0.83) * boat, 0.35)
    # the new channel: muddy water across the barley
    newc = bez((0.38, 0.5), (0.52, 0.66), (0.8, 0.74), 14) + bez((0.8, 0.74), (1.0, 0.8), (1.25, 0.98), 10)[1:]
    spill = ells([(0.5 + 0.06 * k + 0.02 * math.sin(k * 2.1), 0.6 + 0.045 * k + 0.03 * math.cos(k * 1.3), 0.05, 0.016) for k in range(8)], 2.5)
    cv.over('#8a7a50', spill * 0.55)
    cv.mul(blur(sub(ribbon(newc, 0.1, 0.36, 1.0), ribbon(newc, 0.075, 0.3, 1.0)), 0.003), 0.35)
    nm = union(ribbon(up, 0.012, 0.075, 1.0), ribbon(newc, 0.075, 0.3, 1.0))
    cv.shape(nm, vgrad('#b8a888', '#6a5232', 0.3, 1.0), bevel=0.015, depth=-0.6, gloss=0.5, shadow=0, outline=0.35)
    wn = noise(cv.rng, 9, 3)
    cv.add('#dce4ea', nm * np.clip((wn - 0.5) * 3, 0, 1) * 0.35)
    rp = []
    for _ in range(46):
        t = cv.rng.random()
        i = int(t * (len(newc) - 1))
        x, y = newc[i]
        o = (cv.rng.random() - 0.5) * (0.05 + 0.2 * t)
        w = 0.015 + 0.03 * t
        rp.append(arc(x + o * 0.5, y - o, w, w * 0.35, 200, 330, 0.0035))
    cv.add('#f4ecd8', union(*rp) * nm * 0.75)
    # reed huts of the village by the dry bed
    for (x, b, s) in ((0.47, 0.88, 0.13), (0.57, 0.92, 0.15), (0.4, 0.97, 0.12), (0.12, 0.66, 0.09)):
        cv.shape(rect(x - s * 0.4, b - s * 0.45, x + s * 0.4, b), '#c8b07a', bevel=0.01, shadow=0.3)
        cv.shape(ell(x, b - s * 0.45, s * 0.52, s * 0.4) * band(-1, b - s * 0.42), '#a8904a', bevel=0.02, gloss=0.2, shadow=0.15)
        cv.shape(rect(x - s * 0.08, b - s * 0.3, x + s * 0.08, b), '#3a2a18', bevel=0, shadow=0, outline=0)
    # farmers with hoes on both banks
    for (x, b, s, d, c) in ((0.66, 0.84, 0.13, -1, '#e8e0d0'), (0.72, 0.86, 0.12, -1, '#b86a40'), (0.6, 0.6, 0.08, 1, '#e8e0d0'), (0.66, 0.62, 0.075, 1, '#8a6a48')):
        hand, _, _ = person(cv, x, b, s, c, skin='#9a6440', d=d, arm=120, arm2=60, robe=0.3, legs='#9a6440', sh=0.3, ol=0.5)
        thin(cv, line([(hand[0] + d * 0.03, hand[1] - 0.04), (hand[0] - d * 0.03, hand[1] + s * 0.5)], 0.005), '#6a4a2a', sh=0.2, ol=0.4, ow=0.004)
    return fin(cv)


ICONS['hz_ee_river_flood'] = hz_ee_river_flood


def hz_ee_caravan_gate():
    cv = Canvas(5106)
    sky2(cv, '#d07a3a', '#ffe2a2', horizon=0.62, cl='#ffd090', clouds=0.25)
    sx, sy = 0.12, 0.55
    cv.add('#fff0b0', rmask(sx, sy, 0.6) ** 2 * 0.9)
    cv.over('#fffbe8', ell(sx, sy, 0.05, soft=2.0))
    K.hills(cv, 0.6, '#b8784a', 0.02, seed_scale=4)
    K.land(cv, '#c89058', 0.64, haze_col='#ffd8a0', haze=0.5)
    # dusty road toward the gate
    road = poly([(0.64, 0.74), (0.8, 0.74), (0.74, 1.1), (-0.1, 1.1), (-0.1, 0.84)], soft=2.0)
    cv.over('#e6b878', road * 0.8)
    # town wall with gate tower
    wl = poly([(0.46, 0.4), (XMAX + 0.1, 0.33), (XMAX + 0.1, 0.76), (0.46, 0.72)])
    cv.shape(wl, '#c48a52', bevel=0.012, gloss=0.1, shadow=0.3)
    cv.shape(rects([(x, 0.38 - (x - 0.46) * 0.13, x + 0.03, 0.41 - (x - 0.46) * 0.13) for x in np.arange(0.47, 1.05, 0.06)]), '#c48a52', bevel=0.006, shadow=0.2)
    cv.mul(lines([((0.46, y), (1.1, y - 0.08)) for y in np.arange(0.44, 0.72, 0.035)], 0.003) * wl, 0.15)
    gt = rect(0.62, 0.26, 0.86, 0.75)
    cv.shape(gt, '#cc9458', bevel=0.016, gloss=0.15, shadow=0.35)
    cv.shape(rects([(0.6 + k * 0.06, 0.22, 0.63 + k * 0.06, 0.27) for k in range(5)]), '#cc9458', bevel=0.006, shadow=0.2)
    cv.mul(lines([((0.62, y), (0.86, y)) for y in np.arange(0.3, 0.75, 0.035)], 0.003) * gt, 0.15)
    door = union(rect(0.68, 0.5, 0.8, 0.75), ell(0.74, 0.5, 0.06, 0.06))
    cv.shape(door, vgrad('#2a160c', '#4a2a16', 0.44, 0.75), bevel=0.012, depth=-1.0, gloss=0, shadow=0, outline=0.5)
    cv.add('#ffc070', door * vmask(0.6, 0.75) * 0.2)
    cv.shape(rect(0.665, 0.49, 0.815, 0.515), '#6a4424', bevel=0.006, gloss=0.2, shadow=0.2)
    cv.add('#ffd090', hmask(0.86, 0.6) * gt * 0.15)
    # townspeople on the wall
    for (x, y) in ((0.52, 0.385), (0.57, 0.38), (0.94, 0.33), (0.66, 0.255), (0.71, 0.255), (0.82, 0.255)):
        cv.shape(union(ell(x, y - 0.03, 0.012), rrect(x - 0.016, y - 0.02, x + 0.016, y + 0.01, 0.008)), '#5a3a2a', bevel=0.003, shadow=0, outline=0.5, ow=0.004)
    # gatekeepers with tally sticks
    for (x, d) in ((0.65, 1), (0.84, -1)):
        hand, _, _ = person(cv, x, 0.765, 0.17, '#7a2a20' if d > 0 else '#3a4a6a', skin='#9a6440', d=d, arm=95, arm2=10, robe=0.12, hat='cloth', hatc='#e8dcc0')
        thin(cv, line([(hand[0], hand[1] + 0.02), (hand[0] + d * 0.02, hand[1] - 0.03)], 0.006), '#e8d8a8', sh=0.1, ol=0.4, ow=0.004)
    # the line of travellers and laden donkeys, long shadows
    line_up = [(0.63, 0.785, 0.13, 'p', '#5a6a8a'), (0.555, 0.795, 0.14, 'd', '#7a6e64'), (0.47, 0.805, 0.15, 'p', '#a83a2a'),
               (0.38, 0.815, 0.16, 'd', '#6a6058'), (0.27, 0.83, 0.18, 'p', '#d8c8a0'), (0.15, 0.845, 0.2, 'p', '#3a5a3a'),
               (0.24, 1.0, 0.36, 'd', '#76695e'), (0.5, 1.03, 0.42, 'p', '#c8a050')]
    for i, (x, b, s, k, col) in enumerate(line_up):
        cv.mul(blur(poly([(x - s * 0.15, b), (x + s * 0.15, b), (x + s * 1.3, b + s * 0.13), (x + s * 1.0, b + s * 0.16)]), 0.006), 0.35)
        if k == 'd':
            dm = quad(x, b, s, d=1, kind='donkey')
            cv.shape(dm, col, bevel=0.012, gloss=0.15, shadow=0.15, outline=0.55, ow=0.006)
            cv.over('#d8cfc4', ell(x + s * 0.52, b - s * 0.72, s * 0.05, s * 0.04) * dm * 0.6)
            cv.over('#2a2420', lines([((x + s * 0.32, b - s * 0.93), (x + s * 0.29, b - s * 0.99)), ((x + s * 0.38, b - s * 0.93), (x + s * 0.37, b - s * 1.0))], s * 0.045) * dm * 0.8)
            pack = union(ell(x - s * 0.06, b - s * 0.7, s * 0.17, s * 0.12), ell(x + s * 0.1, b - s * 0.68, s * 0.12, s * 0.11))
            cv.shape(pack, ['#d8c098', '#a8584a', '#5a7a9a'][i % 3], bevel=0.01, gloss=0.2, shadow=0.15)
            cv.shape(rect(x - s * 0.04, b - s * 0.66, x + s * 0.0, b - s * 0.42), '#5a3a20', bevel=0.003, shadow=0, outline=0.3)
            rim(cv, union(dm, pack), '#ffe0a0', -1, -0.3, 0.6, 0.005)
        else:
            lead = i == len(line_up) - 1
            hand, m, _ = person(cv, x, b, s, col, skin='#a87050', d=1, arm=(30, 60) if i % 2 else 20, arm2=(-30, -10) if lead else (-20, 0), stride=0.14,
                                robe=0.12, hat='cloth', hatc=['#e8dcc0', '#6a4a3a', '#c8b080'][i % 3])
            if i % 2 == 0 and not lead:
                thin(cv, line([(hand[0], hand[1] - s * 0.3), (hand[0] + s * 0.06, b)], max(0.005, s * 0.03)), '#6a4a2a', sh=0.1)
            elif not lead:
                cv.shape(ell(x - s * 0.12, b - s * 0.7, s * 0.12, s * 0.1), '#d8c8a0', bevel=0.008, shadow=0.1)
            else:
                thin(cv, line([(x - s * 0.17, b - s * 0.5), (0.24 + 0.36 * 0.47, 1.0 - 0.36 * 0.74)], 0.005), '#5a3a20', sh=0.1)
                thin(cv, line([(hand[0], hand[1] - s * 0.35), (hand[0] + s * 0.05, b)], 0.012), '#6a4a2a', sh=0.15)
            rim(cv, m, '#ffe0a0', -1, -0.3, 0.6, 0.005)
    cv.over('#ffe0a8', noise(cv.rng, 6, 2) * band(0.7, 1.1) * vmask(0.7, 1.0) * 0.2)
    return fin(cv)


ICONS['hz_ee_caravan_gate'] = hz_ee_caravan_gate


def hz_ee_harbor():
    cv = Canvas(5107)
    cv.fill(vgrad('#07080c', '#2a2e36', 0.0, 0.66))
    cn = noise(cv.rng, 4, 4)
    cv.over('#4a4e58', np.clip((cn - 0.45) * 2.5, 0, 1) * band(-1, 0.66) * 0.6)
    cv.mul(np.clip((noise(cv.rng, 6, 3) - 0.4) * 2.0, 0, 1) * band(-1, 0.6), 0.5)
    lx, ly = 0.23, 0.2
    cv.add('#ff8a30', rmask(lx, ly, 0.5) ** 2 * np.clip((cn - 0.3) * 2, 0, 1) * 0.6)
    # heaving sea
    cv.over(vgrad('#1c2a34', '#06090c', 0.62, 1.0), band(0.62, 1.1, 1.0))
    wn = noise(cv.rng, 18, 3)
    caps = np.clip((wn - 0.6) * 5, 0, 1) * band(0.62, 1.1)
    cv.add('#c8d4dc', blur(caps, 0.003) * 0.5)
    cv.add('#ff9a40', rmask(lx, 0.66, 0.4) * band(0.62, 1.1) * caps * 0.6)
    # headland, breakwater, lighthouse
    hl = poly([(XMIN - 0.1, 0.56), (0.12, 0.58), (0.36, 0.64), (0.42, 0.72), (0.46, 1.1), (XMIN - 0.1, 1.1)], soft=1.5)
    cv.shape(hl, vgrad('#2a2624', '#0a0808', 0.56, 1.0), bevel=0.03, gloss=0.1, shadow=0.3)
    bw = poly([(0.38, 0.7), (0.7, 0.705), (0.71, 0.73), (0.4, 0.75)])
    cv.shape(bw, '#3a3634', bevel=0.01, gloss=0.2, shadow=0.3)
    for (x, y, s) in ((0.69, 0.68, 0.05), (0.52, 0.69, 0.04), (0.42, 0.68, 0.035)):
        K.puff(cv, x, y, s, n=4, col='#d8e0e8', drift=(0.02, -0.03), a=0.7)
    tw = poly([(lx - 0.075, 0.6), (lx - 0.05, 0.36), (lx + 0.05, 0.36), (lx + 0.075, 0.6)])
    cv.shape(tw, '#8a7a68', bevel=0.02, gloss=0.2, shadow=0.35)
    t2 = poly([(lx - 0.045, 0.36), (lx - 0.035, 0.24), (lx + 0.035, 0.24), (lx + 0.045, 0.36)])
    cv.shape(t2, '#988670', bevel=0.014, gloss=0.2, shadow=0.3)
    cv.mul(lines([((lx - 0.08, y), (lx + 0.08, y)) for y in np.arange(0.27, 0.6, 0.03)], 0.003) * union(tw, t2), 0.3)
    cv.add('#ff9a40', union(tw, t2) * hmask(lx - 0.08, lx + 0.08) * 0.25)
    cv.shape(rect(lx - 0.055, 0.225, lx + 0.055, 0.245), '#5a4a3a', bevel=0.006, shadow=0.2)
    cv.shape(rect(lx - 0.012, 0.42, lx + 0.012, 0.47), '#ffb050', bevel=0.004, shadow=0, outline=0.4, ow=0.004)
    # the great fire, sparks streaming downwind
    cv.glow(ell(lx, ly, 0.06), '#ff8a20', 0.14, 1.0)
    fl = rot(poly([(lx - 0.05, 0.23), (lx - 0.04, 0.16), (lx, 0.1), (lx + 0.06, 0.13), (lx + 0.13, 0.11), (lx + 0.07, 0.18), (lx + 0.05, 0.23)], soft=2.0), 0, lx, ly)
    cv.shape(fl, '#f06a1c', bevel=0.02, gloss=0.2, shadow=0, outline=0.3)
    cv.shape(poly([(lx - 0.03, 0.23), (lx - 0.01, 0.16), (lx + 0.04, 0.15), (lx + 0.04, 0.23)], soft=2.0), '#ffd23a', bevel=0.012, shadow=0, outline=0)
    es = []
    for _ in range(60):
        t = cv.rng.random()
        es.append((lx + 0.04 + t * 0.6, ly - 0.02 - t * 0.12 + (cv.rng.random() - 0.5) * (0.04 + t * 0.12), 0.003 + 0.003 * cv.rng.random(), 0.002))
    sp = ells(es, 1.0)
    cv.glow(sp, '#ff9a30', 0.012, 0.8)
    cv.add('#ffd080', sp)
    cv.over('#3a3430', blur(poly([(lx, 0.12), (1.1, -0.05), (1.1, 0.12), (lx + 0.1, 0.17)]), 0.03) * 0.4)
    # ships: one fighting past the breakwater, one far out, one riding apart at anchor
    sqship(cv, 0.8, 0.6, 0.17, tilt=-8, hull='#2a1c14', sail='#7a7468', masts=2, sh=0.2, dark=0.35)
    sqship(cv, 0.6, 0.67, 0.36, tilt=12, hull='#3a2618', sail='#a89c84', masts=2)
    cv.add('#ff9a50', rect(0.4, 0.2, 0.62, 0.7, 2.0) * hmask(0.62, 0.4) * 0.2)
    cv.add('#ff9a50', rmask(lx, ly, 0.55) * rect(0.4, 0.3, 0.8, 0.7, 2.0) * 0.12)
    am = sqship(cv, 0.8, 0.86, 0.26, tilt=-4, hull='#2a1c14', sail='#9a9488', sails=False, masts=2)
    cv.shape(ells([(0.74 + k * 0.03, 0.81 - 0.004 * (k % 2), 0.018, 0.012) for k in range(5)]), '#8a8a7a', bevel=0.006, shadow=0.1, outline=0.45, ow=0.004)
    cv.shape(poly([(0.78, 0.6), (0.83, 0.61), (0.78, 0.63)]), '#e0c030', bevel=0.003, shadow=0, outline=0.4, ow=0.004)
    glowdot = ell(0.67, 0.79, 0.008)
    cv.glow(glowdot, '#ffc060', 0.02, 0.8)
    cv.add('#ffe0a0', glowdot)
    rain = lines([((x, y), (x + 0.05, y + 0.1)) for x, y in zip(cv.rng.random(150) * 1.4 - 0.3, cv.rng.random(150) * 1.05 - 0.05)], 0.003)
    cv.add('#a8b0bc', rain * 0.22)
    return fin(cv, vig=0.4)


ICONS['hz_ee_harbor'] = hz_ee_harbor


def hz_ee_council():
    cv = Canvas(5108)
    cv.fill(vgrad('#9aa0aa', '#5a5e68', 0.0, 0.75))
    cv.img = np.clip(cv.img * (0.92 + 0.16 * noise(cv.rng, 8, 3)[..., None]), 0, 1)
    cv.mul(lines([((XMIN, y), (XMAX, y)) for y in np.arange(0.06, 0.74, 0.06)], 0.003), 0.12)
    # high window and its shaft of daylight
    win = union(rect(0.42, 0.1, 0.58, 0.3), ell(0.5, 0.1, 0.08, 0.07) * band(-1, 0.1))
    cv.shape(win, '#3a3e48', bevel=0.01, depth=-1.0, shadow=0, outline=0.5)
    cv.over(vgrad('#f4f8ff', '#c8daf0', 0.04, 0.3), sub(win, union(rect(0.495, 0.0, 0.505, 0.32), rect(0.4, 0.195, 0.6, 0.205))) * 0.95)
    shaft = poly([(0.43, 0.15), (0.58, 0.15), (0.9, 0.95), (0.55, 0.95)], soft=10.0)
    cv.add('#fff4dc', blur(shaft, 0.03) * 0.22)
    # floor
    cv.over(vgrad('#7a7670', '#3a3836', 0.74, 1.0), band(0.745, 1.1, 1.0))
    cv.mul(lines([((x, 0.745), (0.5 + (x - 0.5) * 2.4, 1.1)) for x in np.arange(-0.3, 1.3, 0.08)] + [((XMIN, y), (XMAX, y)) for y in (0.78, 0.83, 0.9, 0.99)], 0.003), 0.25)
    cv.add('#fff4dc', poly([(0.62, 0.745), (0.82, 0.745), (0.95, 1.0), (0.66, 1.0)], soft=10.0) * 0.12)
    # columns
    for (x, w) in ((0.12, 0.09), (0.88, 0.09)):
        cv.shape(rect(x - w / 2, 0.0, x + w / 2, 0.76), '#c8c6c0', bevel=w * 0.45, depth=1.3, gloss=0.2, shadow=0.35)
        cv.shape(rect(x - w * 0.7, 0.72, x + w * 0.7, 0.78), '#b8b6b0', bevel=0.01, shadow=0.2)
        cv.mul(lines([((x + k * w * 0.18, 0.0), (x + k * w * 0.18, 0.72)) for k in (-2, -1, 0, 1, 2)], 0.003) * rect(x - w / 2, 0, x + w / 2, 0.72), 0.25)
    # magistrates behind the heavy table
    for (x, c, hat) in ((0.33, '#7a2a2a', 'hair'), (0.5, '#e8e0cc', 'tall'), (0.67, '#2a3a6a', 'hair')):
        person(cv, x, 0.72, 0.38, c, skin='#c89070', d=1 if x < 0.5 else -1, arm=0, arm2=0, hat=hat, hatc='#d0c8b8' if hat == 'hair' else '#7a2a2a', robe=0.0)
    cv.shape(rect(0.17, 0.5, 0.83, 0.535), '#6a4428', bevel=0.008, gloss=0.3, shadow=0.3)
    cv.shape(rect(0.19, 0.535, 0.81, 0.66), '#5a3820', bevel=0.014, gloss=0.2, shadow=0.35)
    cv.mul(rects([(0.24, 0.56, 0.4, 0.64), (0.6, 0.56, 0.76, 0.64)]), 0.2)
    for (x, w, a) in ((0.24, 0.05, 8), (0.3, 0.04, -6), (0.27, 0.045, 2)):
        cv.shape(rot(rrect(x - w / 2, 0.47, x + w / 2, 0.505, 0.006), a, x, 0.49), '#b08058', bevel=0.006, gloss=0.2, shadow=0.2, outline=0.4, ow=0.005)
    cv.shape(rrect(0.4, 0.475, 0.52, 0.505, 0.012), '#e8dcb8', bevel=0.01, gloss=0.2, shadow=0.2)
    cv.shape(rrect(0.42, 0.465, 0.55, 0.49, 0.01), '#dccfa8', bevel=0.01, gloss=0.2, shadow=0.2)
    X.scales(cv, 0.7, 0.42, 0.16, col='#d8a840')
    X.coins(cv, 0.6, 0.495, 0.06, n=3)
    # the clerk, writing on
    person(cv, 0.88, 0.88, 0.3, '#7a7058', skin='#c89070', d=-1, arm=(110, 120), arm2=None, lean=0.5, hat='hair', hatc='#2a1a10', robe=0.0)
    cv.shape(rect(0.72, 0.74, 0.86, 0.77), '#6a4428', bevel=0.006, shadow=0.2)
    cv.shape(rect(0.75, 0.72, 0.82, 0.745), '#e8dcb8', bevel=0.004, shadow=0.1)
    # the quarrel in front
    sk = ['#c08460', '#a87050', '#d09a74']
    for (x, b, s, d, c, arm, a2, hat) in ((0.12, 1.02, 0.4, 1, '#8a5a2a', 0, 30, 'hair'), (0.21, 1.0, 0.42, 1, '#3a6a5a', 100, 40, 'cloth'),
                                         (0.31, 1.03, 0.46, 1, '#b8642a', 165, 70, 'hair'),
                                         (0.68, 1.03, 0.46, -1, '#6a3a5a', 100, 20, 'hair'), (0.78, 1.0, 0.42, -1, '#9a8a3a', 150, 120, 'cloth'),
                                         (0.88, 1.02, 0.4, -1, '#5a4a6a', 20, 0, 'hair')):
        hand, m, _ = person(cv, x, b, s, c, skin=sk[int(x * 10) % 3], d=d, arm=arm, arm2=a2, robe=0.12, hat=hat,
                            hatc=['#2a1a10', '#d8ccb0'][hat == 'cloth'], lean=0.15)
        rim(cv, m, '#fff0d0', 1, -1, 0.35, 0.006)
        if arm == 165:
            cv.shape(rot(rect(hand[0] - 0.03, hand[1] - 0.07, hand[0] + 0.03, hand[1] + 0.005), -14, hand[0], hand[1]), '#f2ead4', bevel=0.006, gloss=0.2, shadow=0.25)
    return fin(cv)


ICONS['hz_ee_council'] = hz_ee_council


def hz_ee_omen_sky():
    cv = Canvas(5109)
    cv.fill(vgrad('#04061c', '#2c2464', 0.0, 0.62))
    cv.add('#c0609a', np.clip(1 - (0.76 - YN) / 0.24, 0, 1) * band(-1, 0.78) * 0.65)
    cv.add('#ffa080', np.clip(1 - (0.76 - YN) / 0.08, 0, 1) * band(-1, 0.78) * 0.35)
    K.stars(cv, 80, region=lambda x, y: y < 0.56)
    # the great comet
    hx, hy = 0.28, 0.3
    tail = poly([(hx, hy - 0.02), (1.1, -0.22), (1.22, 0.16), (hx, hy + 0.02)], soft=2.0)
    cv.add('#9ab0f0', blur(tail, 0.035) * rmask(hx, hy, 1.0) * 0.8)
    dust = poly([(hx, hy), (0.85, 0.12), (1.15, 0.4), (hx, hy + 0.025)], soft=2.0)
    cv.add('#f0dcc8', blur(dust, 0.04) * rmask(hx, hy, 0.9) * 0.45)
    st = lines([((hx, hy), (hx + 0.85 * math.cos(a), hy - 0.85 * math.sin(a))) for a in np.radians(np.linspace(8, 36, 13))], 0.004)
    cv.add('#eef4ff', blur(st, 0.004) * rmask(hx, hy, 0.85) * 0.7)
    cv.glow(ell(hx, hy, 0.04), '#c8d8ff', 0.1, 1.0)
    cv.glow(ell(hx, hy, 0.02), '#ffffff', 0.04, 1.0)
    cv.add('#ffffff', ell(hx, hy, 0.02, soft=2.0))
    # hilltop
    prof = 0.73 + 0.6 * (XN - 0.5) ** 2
    hill = np.clip((YN - prof) * U / 2.0, 0, 1)
    cv.over(vgrad('#140f2a', '#04040a', 0.72, 1.0), hill)
    cv.add('#7a68b0', np.clip(1 - np.abs(YN - prof) / 0.008, 0, 1) * 0.45)
    lit = '#9a90e0'
    cxr, cyr, rx, ry = 0.5, 0.79, 0.44, 0.065

    def stone(x, y, h, w, sh):
        m = poly([(x - w, y + 0.03), (x - w * 0.85, y - h * 0.96), (x - w * 0.3, y - h), (x + w * 0.75, y - h * 0.94), (x + w, y + 0.03)], soft=1.0)
        cv.shape(m, '#0a0918', bevel=0.012, gloss=0.1, shadow=sh, outline=0.5)
        rim(cv, m, lit, -0.6, -1, 0.6, 0.007)

    for a in (216, 252, 288, 324):
        r = math.radians(a)
        stone(cxr + rx * math.cos(r), cyr + ry * math.sin(r), 0.11, 0.032, 0.0)
    tri = union(rect(0.44, 0.6, 0.48, 0.74), rect(0.52, 0.6, 0.56, 0.74), rect(0.42, 0.575, 0.58, 0.61))
    cv.shape(tri, '#0a0918', bevel=0.01, shadow=0, outline=0.5)
    rim(cv, tri, lit, -0.6, -1, 0.6, 0.007)
    # the crowd among the stones
    for (x, b, s, d, arm, a2) in ((0.27, 0.82, 0.2, -1, 150, 120), (0.73, 0.82, 0.2, -1, 140, 20), (0.79, 0.83, 0.17, 1, 15, 0)):
        _, m, hh = person(cv, x, b, s, '#07060e', '#07060e', d=d, arm=arm, arm2=a2, robe=0.0, sh=0, ol=0.5, gloss=0.0, hat='hood', hatc='#07060e')
        rim(cv, union(m, ell(hh[0], hh[1], hh[2] * 1.3)), lit, -0.6, -1, 0.7, 0.006)
    for (x, b, s) in ((0.4, 0.86, 0.2), (0.6, 0.865, 0.19)):
        _, m, hh = sitter(cv, x, b, s, '#07060e', '#07060e', d=-1, arm='up', face=False, sh=0, ol=0.5)
        rim(cv, m, lit, -0.6, -1, 0.7, 0.006)
    hand, m, hh = person(cv, 0.5, 0.9, 0.28, '#07060e', '#07060e', d=-1, arm=165, arm2=10, robe=0.0, sh=0, ol=0.5, gloss=0.0, hat='hood', hatc='#07060e')
    stf = line([(hand[0] + 0.012, 0.9), (hand[0] - 0.03, hand[1] - 0.1)], 0.009)
    cv.shape(stf, '#07060e', bevel=0, shadow=0, outline=0.5)
    rim(cv, union(m, stf, ell(hh[0], hh[1], hh[2] * 1.3)), lit, -0.6, -1, 0.8, 0.006)
    for a in (0, 36, 72, 108, 144, 180):
        r = math.radians(a)
        y = cyr + ry * math.sin(r)
        stone(cxr + rx * math.cos(r), y + 0.03, 0.17 + 0.05 * math.sin(r), 0.04 + 0.012 * math.sin(r), 0.3)
    return fin(cv, vig=0.4)


ICONS['hz_ee_omen_sky'] = hz_ee_omen_sky


def hz_ee_festival():
    cv = Canvas(5110)
    sky2(cv, '#3a8ae0', '#ffeec0', horizon=0.6, cl='#ffffff', clouds=0.3)
    # tall stone tower with a clock face
    tx = 0.5
    cv.shape(rect(tx - 0.075, 0.16, tx + 0.075, 0.7), '#d8ccb0', bevel=0.03, depth=1.2, gloss=0.15, shadow=0.35)
    cv.shape(poly([(tx - 0.1, 0.17), (tx, 0.02), (tx + 0.1, 0.17)]), '#3a5a8a', bevel=0.02, gloss=0.3, shadow=0.3)
    cv.shape(rect(tx - 0.09, 0.15, tx + 0.09, 0.18), '#c8bca0', bevel=0.008, shadow=0.2)
    cv.shape(ell(tx, 0.27, 0.05), '#f4ecd8', bevel=0.015, gloss=0.3, shadow=0.2)
    cv.shape(ring(tx, 0.27, 0.05, 0.05, 0.01), '#c8a040', bevel=0.004, gloss=0.6, shadow=0)
    cv.shape(lines([((tx, 0.27), (tx, 0.235)), ((tx, 0.27), (tx + 0.026, 0.28))], 0.007), '#2a2a2a', bevel=0, shadow=0, outline=0)
    cv.shape(union(rect(tx - 0.02, 0.36, tx + 0.02, 0.44), ell(tx, 0.36, 0.02)), '#2a2220', bevel=0, shadow=0, outline=0.3)
    cv.add('#fff0c8', rect(tx - 0.075, 0.16, tx - 0.02, 0.7) * 0.15)
    # houses on both sides with balconies of onlookers
    hs = [(XMIN, 0.3, 0.26, '#f0e4c8', '#b0442c', True), (0.62, 0.92, 0.24, '#e8c890', '#8a3a28', False), (0.88, XMAX, 0.3, '#f4ead4', '#b0442c', True)]
    for (x0, x1, top, wallc, roofc, tim) in hs:
        cv.shape(rect(x0, top, x1, 0.72), wallc, bevel=0.012, gloss=0.1, shadow=0.35)
        cv.shape(poly([(x0 - 0.03, top + 0.01), ((x0 + x1) / 2, top - 0.12), (x1 + 0.03, top + 0.01)]), roofc, bevel=0.02, gloss=0.2, shadow=0.3)
        if tim:
            cv.shape(lines([((x0, top + 0.12), (x1, top + 0.12)), ((x0, top + 0.26), (x1, top + 0.26))] + [((xx, top), (xx, 0.72)) for xx in np.arange(x0 + 0.06, x1, 0.1)], 0.01), '#5a3a22', bevel=0.003, shadow=0, outline=0.3)
        for xx in np.arange(x0 + 0.03, x1 - 0.06, 0.1):
            cv.shape(rect(xx, top + 0.15, xx + 0.05, top + 0.23), '#3a2a28', bevel=0, shadow=0, outline=0.3)
            cv.shape(ell(xx + 0.025, top + 0.2, 0.012, 0.014), ['#c89070', '#a87050', '#e0b090'][int(xx * 30) % 3], bevel=0.004, shadow=0, outline=0.3)
        cv.shape(rect(x0 + 0.01, top + 0.23, x1 - 0.01, top + 0.25), '#6a4428', bevel=0.004, shadow=0.2)
    cv.add('#ffe8b0', hmask(0.62, 0.4) * band(0.2, 0.72) * 0.08)
    # square
    cv.over(vgrad('#d8b888', '#9a7450', 0.72, 1.0), band(0.72, 1.1, 1.0))
    cv.mul(lines([((XMIN, y), (XMAX, y)) for y in np.arange(0.76, 1.0, 0.03)], 0.002), 0.15)
    # garlands and pennants
    pc = ['#e03030', '#f0c020', '#2a80e0', '#30b050', '#f07020', '#c040c0']
    for (x0, y0, x1, y1, sg) in ((0.05, 0.38, 0.95, 0.36, 0.1), (0.04, 0.5, 0.96, 0.5, 0.07)):
        pts = sag(x0, y0, x1, y1, sg, 24)
        thin(cv, line(pts, 0.004), '#5a4a3a', sh=0.1, ol=0.3, ow=0.004)
        tri = []
        for i, (x, y) in enumerate(pts[1:-1]):
            tri.append((i, [(x - 0.015, y), (x + 0.015, y), (x, y + 0.04)]))
        for k in range(6):
            cv.shape(polys([t for (i, t) in tri if i % 6 == k]), pc[k], bevel=0.004, gloss=0.3, shadow=0.15, outline=0.4, ow=0.004)
    # stall
    cv.shape(rect(0.07, 0.62, 0.27, 0.76), '#8a5a30', bevel=0.01, shadow=0.3)
    aw = poly([(0.04, 0.58), (0.3, 0.58), (0.28, 0.63), (0.06, 0.63)])
    cv.shape(aw, '#f0f0e8', bevel=0.006, shadow=0.3)
    cv.over('#d03030', rects([(0.04 + k * 0.052, 0.58, 0.066 + k * 0.052, 0.63) for k in range(5)]) * aw)
    cv.shape(ells([(0.11, 0.615, 0.02, 0.014), (0.16, 0.61, 0.018, 0.016), (0.22, 0.615, 0.022, 0.012)]), '#e0a030', bevel=0.006, shadow=0.1)
    # the crowd: dancers, drum and pipe, the man with the big jar
    sk = ['#e0b08a', '#c08458', '#a06a44', '#d09a70']
    cols = ['#e03838', '#2a7ad8', '#f0c020', '#30a050', '#d060a0', '#f08020', '#7a4ad0', '#20b0b0']
    for i, (x, b, s) in enumerate(((0.3, 0.8, 0.2), (0.4, 0.79, 0.19), (0.62, 0.8, 0.2), (0.7, 0.79, 0.19), (0.52, 0.81, 0.2), (0.82, 0.8, 0.19))):
        person(cv, x, b, s, cols[i], skin=sk[i % 4], d=1 if i % 2 else -1, arm=160 - 20 * (i % 2), arm2=140, stride=0.12, robe=0.1 if i % 2 else 0.2,
               hat='hair', hatc='#3a2414', sh=0.2)
    for i, (x, d) in enumerate(((0.36, 1), (0.47, -1), (0.58, 1))):
        person(cv, x, 0.92, 0.3, cols[(i + 4) % 8], skin=sk[(i + 1) % 4], d=d, arm=165, arm2=150, stride=0.18, lean=0.1, robe=0.15, hat='hair', hatc='#2a1a10')
    hand, _, _ = person(cv, 0.16, 1.0, 0.42, '#3a6a3a', skin='#c08458', d=1, arm=(40, 80), arm2=(30, 100), robe=0.2, hat='cap', hatc='#c03030')
    dm = union(rect(0.17, 0.74, 0.29, 0.86), ell(0.23, 0.74, 0.06, 0.02), ell(0.23, 0.86, 0.06, 0.02))
    cv.shape(dm, '#c84a2a', bevel=0.01, gloss=0.3, shadow=0.3)
    cv.shape(ell(0.23, 0.74, 0.058, 0.018), '#f0e4c8', bevel=0.005, shadow=0, outline=0.4)
    cv.mul(lines([((0.17, 0.75), (0.23, 0.85)), ((0.23, 0.75), (0.29, 0.85)), ((0.23, 0.75), (0.17, 0.85)), ((0.29, 0.75), (0.23, 0.85))], 0.004) * dm, 0.4)
    hand, _, _ = person(cv, 0.84, 1.02, 0.44, '#8a3aa0', skin='#a06a44', d=-1, arm=(100, 140), arm2=(80, 100), robe=0.2, hat='hair', hatc='#1a100a')
    jx, jy = hand[0] - 0.03, hand[1] + 0.04
    jm = rot(jar(jx, jy + 0.08, 0.16, 0.12), 55, jx, jy)
    cv.shape(jm, '#b8603a', bevel=0.02, gloss=0.4, shadow=0.3)
    stream = line([(jx - 0.09, jy - 0.02), (jx - 0.13, jy + 0.04), (jx - 0.14, jy + 0.12)], 0.012)
    cv.shape(stream, '#a01830', bevel=0.004, gloss=0.6, shadow=0, outline=0.3)
    cv.shape(union(rect(0.62, 0.9, 0.68, 0.98), ell(0.65, 0.9, 0.03, 0.01)), '#c8a060', bevel=0.008, gloss=0.4, shadow=0.3)
    cv.add('#ffd890', hmask(0.9, 0.0) * 0.08)
    return fin(cv)


ICONS['hz_ee_festival'] = hz_ee_festival


# ============================================================== EL: later ages
def hz_el_print_shop():
    cv = Canvas(5111)
    cv.fill(vgrad('#1c120a', '#080504'))
    cx = 0.52
    L = rmask(cx, 0.64, 0.8)
    # beams and drying lines with fresh sheets
    cv.shape(rect(XMIN, 0.0, XMAX, 0.06), '#2a1a10', bevel=0.012, shadow=0.3)
    for (y, n, off) in ((0.1, 7, 0.0), (0.19, 6, 0.05)):
        pts = sag(XMIN, y, XMAX, y + 0.01, 0.025, 20)
        thin(cv, line(pts, 0.003), '#5a4a3a', sh=0.0, ol=0.3, ow=0.003)
        for i in range(n):
            x = 0.05 + off + i * 0.14
            yy = y + 0.025 * (1 - (2 * (x - XMIN) / (XMAX - XMIN) - 1) ** 2)
            sm = poly([(x - 0.045, yy), (x + 0.045, yy), (x + 0.042, yy + 0.11), (x - 0.048, yy + 0.105)])
            cv.shape(sm, '#e8dcc0', bevel=0.008, gloss=0.1, shadow=0.3, outline=0.35, ow=0.005)
            cv.mul(lines([((x - 0.035, yy + 0.02 + k * 0.014), (x + 0.03, yy + 0.02 + k * 0.014)) for k in range(6)], 0.003) * sm, 0.35)
            cv.shape(rect(x - 0.006, yy - 0.006, x + 0.006, yy + 0.01), '#7a5a3a', bevel=0, shadow=0, outline=0.3)
    # the screw press
    wd = '#5a3a20'
    cv.shape(rects([(0.06, 0.28, 0.11, 0.95), (0.27, 0.28, 0.32, 0.95)]), wd, bevel=0.015, gloss=0.2, shadow=0.35)
    cv.shape(rect(0.03, 0.28, 0.35, 0.36), darken(wd, 0.05), bevel=0.015, gloss=0.2, shadow=0.3)
    cv.shape(rect(0.17, 0.36, 0.21, 0.55), '#7a7a80', bevel=0.012, gloss=0.6, shadow=0.2)
    cv.mul(lines([((0.17, 0.38 + k * 0.025), (0.21, 0.39 + k * 0.025)) for k in range(7)], 0.004), 0.5)
    cv.shape(line([(0.1, 0.48), (0.36, 0.44)], 0.014), '#6a4a2a', bevel=0.005, shadow=0.25)
    cv.shape(rect(0.1, 0.55, 0.28, 0.6), darken(wd, 0.15), bevel=0.01, shadow=0.2)
    cv.shape(rect(0.03, 0.66, 0.35, 0.72), wd, bevel=0.012, shadow=0.3)
    # type cases on the right
    cv.shape(rect(0.74, 0.3, XMAX, 0.66), '#3a2414', bevel=0.012, gloss=0.2, shadow=0.35)
    for r_ in range(5):
        for c_ in range(5):
            x, y = 0.76 + c_ * 0.05, 0.32 + r_ * 0.065
            cv.shape(rect(x, y, x + 0.04, y + 0.05), '#1a100a', bevel=0.005, depth=-1.0, shadow=0, outline=0.3)
            cv.add('#a89878', rect(x + 0.004, y + 0.03, x + 0.036, y + 0.046, 1.0) * noise_dot(r_, c_) * 0.5)
    cv.mul((1 - L) * band(0.0, 1.1), 0.55)
    cv.add('#ff9a40', L ** 2 * 0.3)
    # the two printers bent over a sheet by candlelight
    for (x, d, c, apr, hat, hc) in ((0.3, 1, '#6a4a30', '#c8bca0', 'hair', '#1a100a'), (0.74, -1, '#4a3a44', '#b8ac90', 'cap', '#2a1a14')):
        hand, m, hh = person(cv, x, 1.14, 0.7, c, skin='#c8885a', d=d, arm=(60, 140), arm2=(40, 120), lean=0.35, hat=hat, hatc=hc,
                             lit=('#ffb060', d, 0.7, 0.85))
        ox = d * 0.35 * 0.7 * 0.12
        ap = poly([(x + ox - 0.055, 0.66), (x + ox + 0.055, 0.66), (x + 0.075, 1.1), (x - 0.075, 1.1)])
        cv.shape(ap, apr, bevel=0.01, gloss=0.1, shadow=0.1, outline=0.4)
        cv.over('#141018', ells([(x + d * 0.02, 0.8, 0.012, 0.01), (x - d * 0.01, 0.86, 0.01, 0.012)], 1.0) * ap * 0.6)
        rim(cv, union(m, ap), '#ffa040', d, 0.4, 0.8, 0.008)
        cv.add('#ff9a40', union(m, ap) * L ** 1.5 * 0.25)
    sm = rot(poly([(0.41, 0.55), (0.63, 0.55), (0.62, 0.67), (0.42, 0.68)]), 4, 0.52, 0.6)
    cv.shape(sm, '#f4ead4', bevel=0.01, gloss=0.2, shadow=0.35)
    cv.mul(rot(lines([((0.44, 0.585 + k * 0.016), (0.6, 0.585 + k * 0.016)) for k in range(5)], 0.004), 4, 0.52, 0.6) * sm, 0.4)
    cv.shape(rot(rect(0.45, 0.565, 0.59, 0.578), 4, 0.52, 0.6), '#2a2020', bevel=0, shadow=0, outline=0)
    cv.add('#ffc070', sm * vmask(0.55, 0.68) * 0.35)
    # table and candle
    cv.shape(rect(0.24, 0.74, 0.8, 0.78), '#5a3a20', bevel=0.01, gloss=0.3, shadow=0.35)
    cv.shape(rect(0.26, 0.78, 0.78, 1.1), '#3a2414', bevel=0.012, shadow=0.2)
    cv.add('#ff9a40', rect(0.24, 0.74, 0.8, 0.78) * rmask(cx, 0.75, 0.3) * 0.5)
    cv.shape(rect(cx - 0.012, 0.685, cx + 0.012, 0.745), '#f0e4c8', bevel=0.005, gloss=0.3, shadow=0.2)
    cv.shape(ell(cx, 0.745, 0.035, 0.01), '#8a7a6a', bevel=0.004, shadow=0.2)
    cv.glow(ell(cx, 0.64, 0.03), '#ffb050', 0.1, 0.9)
    K.flame(cv, cx, 0.69, 0.06, glow=False)
    return fin(cv, vig=0.45)


def noise_dot(r_, c_):
    return 0.4 + 0.6 * ((r_ * 7 + c_ * 3) % 5) / 4.0


ICONS['hz_el_print_shop'] = hz_el_print_shop


def hz_el_trading_floor():
    cv = Canvas(5112)
    cv.fill(vgrad('#7a5220', '#2a1808', 0.0, 0.7))
    # vaulted bays with lunette windows
    for x in (0.18, 0.5, 0.82):
        bay = union(rect(x - 0.13, 0.24, x + 0.13, 0.66), ell(x, 0.24, 0.13, 0.15) * band(-1, 0.24))
        cv.shape(bay, vgrad('#d8a858', '#a87430', 0.1, 0.66), bevel=0.02, depth=-1.0, gloss=0.0, shadow=0, outline=0.4)
        lun = ell(x, 0.22, 0.085, 0.09) * band(-1, 0.22)
        cv.glow(lun, '#ffe0a0', 0.05, 0.8)
        cv.shape(lun, '#fff2c8', bevel=0.01, depth=-1.0, gloss=0, shadow=0, outline=0.4)
        cv.mul(union(*[line([(x, 0.22), (x + 0.09 * math.cos(math.radians(a)), 0.22 - 0.095 * math.sin(math.radians(a)))], 0.004) for a in (30, 60, 90, 120, 150)]) * lun, 0.5)
    for x in (0.02, 0.34, 0.66, 0.98):
        cv.shape(rect(x - 0.03, 0.06, x + 0.03, 0.7), '#8a5a24', bevel=0.02, gloss=0.3, shadow=0.35)
    cv.shape(union(*[arc(x, 0.24, 0.16, 0.2, 180, 360, 0.02) for x in (0.18, 0.5, 0.82)]), '#9a6a2c', bevel=0.008, gloss=0.3, shadow=0.3)
    cv.add('#ffe8b0', poly([(0.42, 0.15), (0.58, 0.15), (0.75, 1.0), (0.3, 1.0)], soft=14.0) * 0.15)
    # chalked price board
    cv.shape(rect(0.29, 0.3, 0.71, 0.56), '#5a3a1c', bevel=0.012, gloss=0.3, shadow=0.35)
    bd = rect(0.31, 0.32, 0.69, 0.54)
    cv.shape(bd, '#1e2a24', bevel=0.006, depth=-0.8, gloss=0, shadow=0, outline=0.4)
    marks = []
    for r_ in range(6):
        y = 0.335 + r_ * 0.034
        for c_ in range(4):
            x = 0.325 + c_ * 0.09
            ln = 0.025 + 0.045 * cv.rng.random()
            marks.append((x, y + 0.01, x + ln, y + 0.018))
    cv.add('#e8ece0', rects(marks, 0.8) * 0.6)
    cv.add('#e8ece0', lines([((0.33 + 0.09 * c_, 0.33), (0.33 + 0.09 * c_, 0.535)) for c_ in range(1, 4)], 0.002) * 0.25)
    cv.add('#e86a5a', lines([((0.6, 0.47), (0.64, 0.43), (0.66, 0.45), (0.68, 0.36))], 0.004) * 0.7)
    # floor
    cv.over(vgrad('#8a5a26', '#2a1808', 0.68, 1.0), band(0.685, 1.1, 1.0))
    cv.add('#ffd890', ell(0.5, 0.72, 0.4, 0.03, soft=8.0) * 0.25)
    # the crowd
    coats = ['#1c1a22', '#2a2228', '#241c1a', '#1a2028', '#2c2420']
    sk = ['#e0b08a', '#c08458', '#a06a44', '#d09a70']
    rows = [(0.73, 0.18, np.arange(0.06, 0.98, 0.075)), (0.85, 0.28, np.arange(0.02, 1.02, 0.12)), (1.06, 0.46, (0.1, 0.36, 0.64, 0.9))]
    k = 0
    slips = []
    for (b, s, xs) in rows:
        for x in xs:
            x = x + (cv.rng.random() - 0.5) * 0.02
            d = 1 if cv.rng.random() < 0.5 else -1
            arm = 130 + 45 * cv.rng.random()
            hand, m, _ = person(cv, x, b, s, coats[k % 5], skin=sk[k % 4], d=d, arm=arm, arm2=(cv.rng.random() * 40) if k % 3 else 150,
                                lean=0.15, hat='hair', hatc='#1a120c', sh=0.25)
            rim(cv, m, '#ffcc70', -0.2, -1, 0.5, 0.006)
            ang = (cv.rng.random() - 0.5) * 60
            slips.append(rot(rect(hand[0] - s * 0.05, hand[1] - s * 0.1, hand[0] + s * 0.05, hand[1] + s * 0.01), ang, hand[0], hand[1]))
            k += 1
    cv.shape(union(*slips), '#f4ecd8', bevel=0.004, gloss=0.3, shadow=0.2, outline=0.4, ow=0.004)
    fl = []
    for _ in range(18):
        x, y = cv.rng.random() * 1.0, 0.1 + cv.rng.random() * 0.5
        fl.append(rot(rect(x - 0.012, y - 0.008, x + 0.012, y + 0.008), cv.rng.random() * 180, x, y))
    cv.shape(union(*fl), '#f8f0dc', bevel=0.003, gloss=0.3, shadow=0.25, outline=0.35, ow=0.004)
    return fin(cv)


ICONS['hz_el_trading_floor'] = hz_el_trading_floor


def hz_el_harbour_quay():
    cv = Canvas(5113)
    sky2(cv, '#4c6c9c', '#f6cdb0', horizon=0.6, cl='#f8dccc', clouds=0.35)
    cv.add('#ffe0c0', rmask(0.62, 0.6, 0.45) ** 1.5 * 0.7)
    K.hills(cv, 0.585, '#6a7896', 0.012, seed_scale=6)
    K.sea(cv, '#56728e', horizon=0.6, glint='#ffe8d8', waves=0.6)
    # tall ships moored along the quay
    sqship(cv, 0.97, 0.76, 0.42, hull='#3a2a20', sail='#a89a80', sails=False, masts=3, sh=0.25)
    sqship(cv, 0.68, 0.77, 0.6, hull='#2e2018', sail='#b8a888', sails=False, masts=3, sh=0.3)
    # quay
    cv.shape(rect(XMIN - 0.1, 0.765, XMAX + 0.1, 0.81), '#7a7672', bevel=0.008, gloss=0.2, shadow=0.3)
    cv.mul(lines([((x, 0.765), (x, 0.81)) for x in np.arange(XMIN, XMAX, 0.07)] + [((XMIN, 0.787), (XMAX, 0.787))], 0.003), 0.35)
    cv.over(vgrad('#b0aaa0', '#6a665e', 0.81, 1.0), band(0.81, 1.1, 1.0))
    cv.mul(lines([((XMIN, y), (XMAX, y)) for y in np.arange(0.83, 1.0, 0.035)], 0.002), 0.2)
    thin(cv, line([(0.56, 0.7), (0.6, 0.8)], 0.012), '#6a4a2a', sh=0.2)
    # cargo
    for (x, b) in ((0.66, 0.87), (0.72, 0.875), (0.69, 0.82)):
        bm = union(rrect(x - 0.03, b - 0.07, x + 0.03, b, 0.02))
        cv.shape(bm, '#8a5a30', bevel=0.014, gloss=0.3, shadow=0.3)
        cv.mul(rects([(x - 0.03, b - 0.06, x + 0.03, b - 0.052), (x - 0.03, b - 0.018, x + 0.03, b - 0.01)]) * bm, 0.4)
    for (x, b, w) in ((0.8, 0.88, 0.08), (0.88, 0.87, 0.07), (0.84, 0.81, 0.065)):
        cm = rect(x - w / 2, b - w, x + w / 2, b)
        cv.shape(cm, '#a07848', bevel=0.008, gloss=0.2, shadow=0.3)
        cv.mul(lines([((x - w / 2, b - w), (x + w / 2, b)), ((x + w / 2, b - w), (x - w / 2, b))], 0.004) * cm, 0.35)
    hand, _, _ = person(cv, 0.58, 0.86, 0.17, '#6a5a4a', skin='#b07850', d=1, arm=(150, 170), arm2=(150, 170), stride=0.1, hat='cap', hatc='#3a3030')
    cv.shape(rect(0.555, 0.68, 0.615, 0.725), '#a07848', bevel=0.006, gloss=0.2, shadow=0.2)
    # the scholar, doubtful
    _, m, _ = person(cv, 0.17, 1.06, 0.6, '#1c1a20', skin='#d8a888', d=1, arm=(30, 105), arm2=(20, 110), robe=0.0, hat='mortar', hatc='#141218', lean=-0.1)
    rim(cv, m, '#ffd8c0', 1, -0.5, 0.4, 0.006)
    cv.shape(ell(0.185, 0.56, 0.03, 0.03) * band(0.555, 1), '#d8d4cc', bevel=0.006, shadow=0, outline=0.3)
    # the navigator holding up the sea watch
    hand, m, _ = person(cv, 0.54, 1.07, 0.62, '#24365a', skin='#c89070', d=-1, arm=(40, 112), arm2=(20, 60), legs='#3e3630', robe=0.3, hat='tricorn', hatc='#1a1a22')
    rim(cv, m, '#ffd8c0', 1, -0.5, 0.4, 0.006)
    bx, by = hand[0] - 0.02, hand[1] - 0.005
    cv.shape(poly([(bx - 0.07, by - 0.05), (bx + 0.05, by - 0.05), (bx + 0.07, by - 0.13), (bx - 0.05, by - 0.13)]), '#6a3a1c', bevel=0.01, gloss=0.3, shadow=0.3)
    cv.shape(poly([(bx - 0.06, by - 0.06), (bx + 0.045, by - 0.06), (bx + 0.06, by - 0.12), (bx - 0.045, by - 0.12)]), '#2a4a3a', bevel=0.006, depth=-1.0, gloss=0, shadow=0, outline=0.3)
    cv.shape(rect(bx - 0.07, by - 0.05, bx + 0.07, by + 0.025), '#7a4422', bevel=0.012, gloss=0.4, shadow=0.35)
    cv.shape(rect(bx - 0.06, by - 0.045, bx + 0.06, by - 0.025), '#2a4a3a', bevel=0.004, shadow=0, outline=0.3)
    wx, wy = bx, by - 0.05
    cv.glow(ell(wx, wy, 0.045), '#ffc860', 0.04, 0.8)
    cv.shape(ell(wx, wy, 0.045), '#e0a840', bevel=0.015, gloss=0.9, shadow=0.25)
    cv.shape(ell(wx, wy, 0.034), '#f8f0dc', bevel=0.008, gloss=0.4, shadow=0, outline=0.3)
    cv.shape(lines([((wx, wy), (wx, wy - 0.022)), ((wx, wy), (wx + 0.016, wy + 0.008))], 0.004), '#1a1a1a', bevel=0, shadow=0, outline=0)
    cv.shape(ell(wx, wy - 0.05, 0.008), '#e0a840', bevel=0.004, gloss=0.8, shadow=0)
    return fin(cv)


ICONS['hz_el_harbour_quay'] = hz_el_harbour_quay


def hz_el_sick_ward():
    cv = Canvas(5114)
    vx, vy = 0.64, 0.44

    def P(Xw, Yw, z):
        return (vx + Xw / z, vy + Yw / z)

    XL, XR, YF, YC = -0.64, 0.6, 0.56, -0.48
    cv.fill('#d8d4c8')
    far = 6.0
    cv.over('#c8c4b6', poly([P(XL, YC, 1), P(XR, YC, 1), P(XR, YC, far), P(XL, YC, far)]))      # ceiling
    cv.over(vgrad('#d4d0c2', '#bcb8aa', 0.0, 1.0), poly([P(XL, YC, 0.6), P(XL, YC, far), P(XL, YF, far), P(XL, YF, 0.6)]))  # left wall
    cv.over('#c0bcae', poly([P(XR, YC, 0.6), P(XR, YC, far), P(XR, YF, far), P(XR, YF, 0.6)]))
    cv.over('#c8c4b4', poly([P(XL, YC, far), P(XR, YC, far), P(XR, YF, far), P(XL, YF, far)]))
    flo = poly([P(XL, YF, 0.6), P(XR, YF, 0.6), P(XR, YF, far), P(XL, YF, far)])
    cv.over(vgrad('#a8a090', '#7a7266', 0.5, 1.0), flo)
    cv.mul(lines([(P(x, YF, 0.6), P(x, YF, far)) for x in np.arange(XL, XR, 0.12)], 0.002) * flo, 0.2)
    cv.shape(rect(*P(-0.1, -0.05, far), *P(0.1, YF, far)), '#8a7a62', bevel=0.004, shadow=0, outline=0.3)
    # tall windows on the left wall and their light
    for z in (1.0, 1.8, 2.8, 4.2):
        z1 = z + 0.45
        wm = poly([P(XL, YC + 0.12, z), P(XL, YC + 0.12, z1), P(XL, 0.12, z1), P(XL, 0.12, z)])
        cv.shape(wm, vgrad('#ffffff', '#dfe8ee', 0.0, 0.6), bevel=0.006, gloss=0.2, shadow=0, outline=0.4)
        cv.mul(lines([(P(XL, -0.15, z), P(XL, -0.15, z1)), (P(XL, YC + 0.12, z + 0.225), P(XL, 0.12, z + 0.225))], 0.004) * wm, 0.3)
        lp = poly([P(XL, YF, z), P(XL, YF, z1), P(-0.05, YF, z1 + 0.3), P(-0.05, YF, z + 0.3)], soft=4.0)
        cv.add('#fffbe8', lp * 0.35)
    # beds along both walls
    for side in (-1, 1):
        for z in ((4.3, 3.0, 2.1, 1.35) if side > 0 else (4.8, 3.4, 2.3, 1.45)):
            z1 = z + 0.36
            if side > 0:
                xa, xb = 0.18, XR
            else:
                xa, xb = XL, -0.2
            foot = xa if side > 0 else xb
            top = poly([P(xa, 0.32, z), P(xb, 0.32, z), P(xb, 0.32, z1), P(xa, 0.32, z1)])
            front = poly([P(foot, 0.32, z), P(foot, 0.32, z1), P(foot, 0.42, z1), P(foot, 0.42, z)])
            cv.shape(union(top, front), '#f4f2ec', bevel=0.006, gloss=0.2, shadow=0.25, outline=0.4, ow=0.005)
            cv.mul(front, 0.12)
            hd = xb if side > 0 else xa
            bx0, bx1 = (xa, xb - 0.2) if side > 0 else (xa + 0.2, xb)
            blk = poly([P(bx0, 0.31, z - 0.01), P(bx1, 0.31, z - 0.01), P(bx1, 0.31, z1 + 0.01), P(bx0, 0.31, z1 + 0.01)])
            blf = poly([P(foot, 0.31, z - 0.01), P(foot, 0.31, z1 + 0.01), P(foot, 0.4, z1 + 0.01), P(foot, 0.4, z - 0.01)])
            lump = ell(*P((bx0 + bx1) / 2, 0.29, z + 0.18), abs(bx1 - bx0) / 2 / z * 0.85, 0.035 / z)
            cv.shape(union(blk, blf, lump), '#8a9cb4', bevel=0.006, gloss=0.2, shadow=0.15, outline=0.35, ow=0.004)
            cv.mul(blf, 0.15)
            pw = (xb - 0.1) if side > 0 else (xa + 0.1)
            cv.shape(ell(*P(pw, 0.29, z + 0.18), 0.05 / z, 0.03 / z), '#ffffff', bevel=0.004, shadow=0.1, outline=0.3, ow=0.004)
            cv.shape(ell(*P(pw - side * 0.05, 0.27, z + 0.18), 0.032 / z, 0.036 / z), '#d8a888', bevel=0.004, shadow=0, outline=0.4, ow=0.004)
            iron = lines([(P(foot, 0.25, z), P(foot, 0.25, z1)), (P(foot, 0.25, z), P(foot, YF, z)), (P(foot, 0.25, z1), P(foot, YF, z1)),
                          (P(hd, 0.12, z), P(hd, 0.12, z1)), (P(hd, 0.12, z), P(hd, YF, z)), (P(hd, 0.12, z1), P(hd, YF, z1))], max(0.003, 0.008 / z))
            cv.shape(iron, '#3a3e46', bevel=0, shadow=0.15, outline=0.3, ow=0.003)
    # physician bending over a patient
    x, b = P(0.06, YF, 2.28)
    s = 0.86 / 2.28
    _, m, _ = person(cv, x, b, s, '#1c2028', skin='#d8a888', d=1, arm=(55, 15), arm2=(25, 10), lean=0.55, hat='hair', hatc='#6a6a6a', legs='#141820')
    # nurse with a basin
    x, b = P(-0.15, YF, 3.0)
    s = 0.8 / 3.0
    hand, _, _ = person(cv, x, b, s, '#5a6878', skin='#e0b090', d=-1, arm=(30, 100), arm2=(30, 100), robe=0.0, hat='nurse', stride=0.05)
    cv.shape(poly([(x - s * 0.08, b - s * 0.62), (x + s * 0.08, b - s * 0.62), (x + s * 0.13, b - s * 0.1), (x - s * 0.13, b - s * 0.1)]), '#f4f2ec', bevel=0.004, gloss=0.2, shadow=0, outline=0.35, ow=0.004)
    cv.shape(ell(hand[0], hand[1] - 0.005, 0.03, 0.01), '#d8dce0', bevel=0.006, gloss=0.6, shadow=0.15)
    # foreground table with the marked street map
    cv.shape(poly([(XMIN - 0.1, 0.76), (0.58, 0.8), (0.66, 1.1), (XMIN - 0.1, 1.1)]), '#5a3a22', bevel=0.012, gloss=0.3, shadow=0.4)
    mp = poly([(0.04, 0.8), (0.48, 0.81), (0.54, 1.0), (0.0, 1.02)])
    cv.shape(mp, '#ece2c4', bevel=0.008, gloss=0.1, shadow=0.35)
    st = lines([((0.02 + k * 0.07, 0.8), (k * 0.085 - 0.01, 1.02)) for k in range(1, 7)] + [((0.03, y), (0.5 + (y - 0.8) * 0.3, y)) for y in (0.84, 0.885, 0.93, 0.975)], 0.004)
    cv.over('#8a7050', st * mp * 0.7)
    cv.over('#c0b8a0', rects([(0.13, 0.85, 0.2, 0.88), (0.32, 0.9, 0.4, 0.925)]) * mp * 0.6)
    es = []
    for _ in range(40):
        a, r = cv.rng.random() * 6.283, cv.rng.random() ** 1.5 * 0.07
        es.append((0.26 + math.cos(a) * r, 0.9 + math.sin(a) * r * 0.6, 0.006, 0.004))
    for _ in range(8):
        a, r = cv.rng.random() * 6.283, cv.rng.random() * 0.03
        es.append((0.12 + math.cos(a) * r, 0.96 + math.sin(a) * r * 0.5, 0.005, 0.0035))
    cv.over('#141010', ells(es, 0.8) * mp * 0.9)
    cv.shape(ell(0.26, 0.9, 0.008), '#2a4a7a', bevel=0.003, shadow=0, outline=0.4, ow=0.004)
    cv.shape(union(rect(0.6, 0.8, 0.66, 0.85), ell(0.63, 0.8, 0.03, 0.01)), '#20222a', bevel=0.008, gloss=0.6, shadow=0.3)
    thin(cv, line([(0.625, 0.81), (0.665, 0.745)], 0.006), '#e8e0d0', sh=0.1, ol=0.4)
    return fin(cv, vig=0.25)


ICONS['hz_el_sick_ward'] = hz_el_sick_ward


def hz_el_rail_yard():
    cv = Canvas(5115)
    sky2(cv, '#585e68', '#c4bcae', horizon=0.6, cl='#d8d4cc', clouds=0.4)
    cv.mul(np.clip((noise(cv.rng, 4, 3) - 0.45) * 2, 0, 1) * band(-1, 0.5), 0.3)
    vx, vy = 0.36, 0.58
    # brick station with clock gable
    cv.shape(rect(0.6, 0.36, XMAX, 0.66), '#9a4a30', bevel=0.012, gloss=0.15, shadow=0.35)
    cv.shape(poly([(0.66, 0.37), (0.8, 0.22), (0.94, 0.37)]), '#a85238', bevel=0.014, gloss=0.15, shadow=0.3)
    cv.shape(lines([((0.64, 0.375), (0.8, 0.205)), ((0.8, 0.205), (0.96, 0.375))], 0.016), '#4a4a52', bevel=0.004, shadow=0.2)
    cv.mul(lines([((0.6, y), (XMAX, y)) for y in np.arange(0.38, 0.66, 0.025)], 0.002), 0.18)
    cv.shape(ell(0.8, 0.31, 0.042), '#f4f0e4', bevel=0.012, gloss=0.3, shadow=0.25)
    cv.shape(lines([((0.8, 0.31), (0.8, 0.282)), ((0.8, 0.31), (0.82, 0.318))], 0.006), '#1a1a1a', bevel=0, shadow=0, outline=0)
    for x in (0.64, 0.73, 0.83, 0.92):
        cv.shape(union(rect(x, 0.44, x + 0.05, 0.56), ell(x + 0.025, 0.44, 0.025, 0.02)), '#e8d8a0', bevel=0.004, gloss=0.4, shadow=0, outline=0.45)
    K.land(cv, '#5a524a', 0.62, rough=0.4)
    cv.shape(rect(0.56, 0.64, XMAX, 0.7), '#8a8478', bevel=0.008, gloss=0.2, shadow=0.3)
    # two gauges converging on the platform
    def rail(xb):
        return line([(vx + (xb - vx) * 0.05, vy + (1.1 - vy) * 0.05), (xb, 1.1)], 0.012)

    sl = Z()
    for (a, b_) in ((-0.32, 0.36), (0.52, 0.84)):
        for t in (0.12, 0.18, 0.26, 0.37, 0.52, 0.74, 1.0):
            y = vy + (1.1 - vy) * t
            xa, xb = vx + (a - 0.06 - vx) * t, vx + (b_ + 0.06 - vx) * t
            sl = union(sl, line([(xa, y), (xb, y)], 0.012 * t + 0.003))
    cv.shape(sl, '#3a2a1e', bevel=0.003, shadow=0.15, outline=0.3, ow=0.004)
    cv.shape(union(rail(-0.32), rail(0.36), rail(0.52), rail(0.84)), '#9aa0a8', bevel=0.004, gloss=0.8, shadow=0.2, outline=0.45, ow=0.005)
    # wagons on the narrow line
    for (x, s) in ((0.47, 0.06), (0.53, 0.08)):
        cv.shape(rect(x - s / 2, 0.6 - s * 0.9, x + s / 2, 0.6), '#6a4a34', bevel=0.006, shadow=0.25)
    # the locomotive coming head-on, a great cloud of steam
    lx, lb = 0.24, 0.9
    K.puff(cv, lx + 0.04, 0.26, 0.16, n=6, col='#f4f4f0', drift=(0.09, -0.03), a=0.95)
    K.puff(cv, lx - 0.06, 0.14, 0.12, n=5, col='#e8e8e4', drift=(0.12, -0.01), a=0.85)
    K.puff(cv, lx + 0.2, 0.86, 0.06, n=5, col='#f0f0ec', drift=(0.06, -0.02), a=0.8)
    K.puff(cv, lx - 0.18, 0.86, 0.05, n=4, col='#f0f0ec', drift=(-0.05, -0.02), a=0.8)
    cv.shape(rect(lx - 0.17, 0.42, lx + 0.17, 0.46), '#1a1a1e', bevel=0.008, gloss=0.4, shadow=0.3)
    cv.shape(rect(lx - 0.15, 0.46, lx + 0.15, 0.8), '#202024', bevel=0.02, gloss=0.4, shadow=0.35)
    cv.shape(rects([(lx - 0.13, 0.5, lx - 0.09, 0.56), (lx + 0.09, 0.5, lx + 0.13, 0.56)]), '#e8c070', bevel=0.004, gloss=0.4, shadow=0, outline=0.4)
    fun = union(poly([(lx - 0.035, 0.53), (lx - 0.03, 0.4), (lx + 0.03, 0.4), (lx + 0.035, 0.53)]), rrect(lx - 0.055, 0.36, lx + 0.055, 0.41, 0.01))
    cv.shape(fun, '#141418', bevel=0.012, gloss=0.5, shadow=0.3)
    cv.shape(ell(lx, 0.66, 0.12), '#18181c', bevel=0.03, gloss=0.6, shadow=0.35)
    cv.shape(ring(lx, 0.66, 0.1, 0.1, 0.012), '#3a3a40', bevel=0.004, gloss=0.6, shadow=0, outline=0.3)
    cv.shape(ell(lx, 0.66, 0.018), '#8a8a90', bevel=0.006, gloss=0.8, shadow=0)
    cv.shape(line([(lx - 0.05, 0.66), (lx + 0.05, 0.66)], 0.008), '#8a8a90', bevel=0.003, gloss=0.8, shadow=0, outline=0.3)
    cv.shape(rect(lx - 0.2, 0.79, lx + 0.2, 0.85), '#b02a20', bevel=0.01, gloss=0.4, shadow=0.35)
    for sx in (-1, 1):
        cv.shape(rect(lx + sx * 0.14 - 0.012, 0.8, lx + sx * 0.14 + 0.012, 0.83), '#3a3a3e', bevel=0.004, shadow=0)
        cv.shape(ell(lx + sx * 0.14, 0.815, 0.03, 0.03), '#2a2a2e', bevel=0.012, gloss=0.6, shadow=0.2)
        cv.shape(rect(lx + sx * 0.1 - 0.02, 0.85, lx + sx * 0.1 + 0.02, lb), '#141414', bevel=0.006, shadow=0.2)
    cv.glow(ell(lx, 0.47, 0.018), '#fff0b0', 0.03, 0.9)
    cv.shape(ell(lx, 0.47, 0.016), '#fff4c0', bevel=0.006, gloss=0.9, shadow=0)
    # porters with sacks on the platform
    for (x, s, d) in ((0.66, 0.2, -1), (0.76, 0.19, 1), (0.88, 0.2, -1)):
        hand, _, hh = person(cv, x, 0.67, s, '#3a3a40', skin='#c89070', d=d, arm=(160, 175), arm2=(150, 170), lean=0.25, stride=0.1, hat='cap', hatc='#2a2a30')
        cv.shape(ell(hh[0] - d * s * 0.05, hh[1] - s * 0.08, s * 0.17, s * 0.1), '#c8b48a', bevel=0.01, gloss=0.2, shadow=0.15)
    cv.over('#d8d4cc', noise(cv.rng, 5, 2) * band(0.55, 0.75) * 0.2)
    return fin(cv)


ICONS['hz_el_rail_yard'] = hz_el_rail_yard


def hz_el_factory_gate():
    cv = Canvas(5116)
    sky2(cv, '#5e5e54', '#c8c0a0', horizon=0.55, cl='#8a8678', clouds=0.5)
    # chimneys and their smoke
    for (x, top, w) in ((0.14, 0.04, 0.05), (0.84, 0.08, 0.045), (0.62, 0.18, 0.035)):
        K.puff(cv, x + 0.03, top - 0.01, 0.07, n=6, col='#2a2622', drift=(0.08, -0.01), a=0.75)
        cv.shape(poly([(x - w * 0.7, 0.5), (x - w * 0.5, top), (x + w * 0.5, top), (x + w * 0.7, 0.5)]), '#8a3e2a', bevel=0.012, gloss=0.1, shadow=0.3)
        cv.shape(rect(x - w * 0.62, top - 0.012, x + w * 0.62, top + 0.012), '#3a3a3a', bevel=0.004, shadow=0)
    # factory block
    cv.shape(rect(XMIN, 0.34, XMAX, 0.66), '#9a4a32', bevel=0.012, gloss=0.1, shadow=0.35)
    cv.shape(polys([[(x, 0.34), (x + 0.07, 0.26), (x + 0.14, 0.34)] for x in np.arange(XMIN, XMAX, 0.14)]), '#5a5a62', bevel=0.008, shadow=0.2)
    cv.mul(lines([((XMIN, y), (XMAX, y)) for y in np.arange(0.36, 0.66, 0.022)], 0.002), 0.15)
    for x in np.arange(0.02, 1.0, 0.12):
        cv.shape(union(rect(x, 0.4, x + 0.06, 0.5), ell(x + 0.03, 0.4, 0.03, 0.022)), '#e0c870', bevel=0.004, gloss=0.3, shadow=0, outline=0.45)
        cv.mul(lines([((x + 0.03, 0.38), (x + 0.03, 0.5)), ((x, 0.45), (x + 0.06, 0.45))], 0.004), 0.5)
    # yard ground and wet cobbles
    cv.over(vgrad('#6a645a', '#2a2826', 0.66, 1.0), band(0.66, 1.1, 1.0))
    cv.add('#c8c0a0', np.clip((noise(cv.rng, 24, 2) - 0.6) * 3, 0, 1) * band(0.7, 1.1) * 0.15)
    # gate pillars and iron gates
    for x in (0.28, 0.72):
        cv.shape(rect(x - 0.045, 0.3, x + 0.045, 0.78), '#a85238', bevel=0.016, gloss=0.15, shadow=0.35)
        cv.shape(rect(x - 0.055, 0.28, x + 0.055, 0.31), '#8a8478', bevel=0.008, shadow=0.2)
        cv.shape(ell(x, 0.26, 0.03), '#8a8478', bevel=0.012, gloss=0.3, shadow=0.2)
    bars = Z()
    for x in np.arange(0.335, 0.67, 0.024):
        top = 0.38 - 0.08 * (1 - ((x - 0.5) / 0.17) ** 2)
        bars = union(bars, line([(x, 0.78), (x, top)], 0.008))
        bars = union(bars, poly([(x - 0.008, top + 0.004), (x, top - 0.02), (x + 0.008, top + 0.004)]))
    bars = union(bars, line([(0.33, 0.45), (0.67, 0.45)], 0.01), line([(0.33, 0.7), (0.67, 0.7)], 0.01), line([(0.5, 0.3), (0.5, 0.78)], 0.012),
                 arc(0.5, 0.42, 0.17, 0.1, 180, 360, 0.01))
    cv.shape(bars, '#1e2024', bevel=0.004, gloss=0.5, shadow=0.35, outline=0.4, ow=0.005)
    # gatehouse with the foreman at the window
    cv.shape(rect(0.78, 0.44, 0.96, 0.78), '#9a4a32', bevel=0.012, gloss=0.1, shadow=0.35)
    cv.shape(poly([(0.76, 0.45), (0.87, 0.37), (0.98, 0.45)]), '#4a4a52', bevel=0.012, shadow=0.25)
    wnd = rect(0.81, 0.5, 0.93, 0.6)
    cv.shape(wnd, '#e8d890', bevel=0.004, depth=-1.0, gloss=0, shadow=0, outline=0.45)
    cv.shape(union(ell(0.87, 0.545, 0.018), rect(0.845, 0.565, 0.895, 0.61)) * wnd, '#2a2420', bevel=0.004, shadow=0, outline=0)
    head(cv, 0.87, 0.545, 0.018, '#2a2420', 1, 'bowler', '#1a1614')
    cv.mul(line([(0.87, 0.5), (0.87, 0.6)], 0.004), 0.5)
    # crowd with banners
    cv.shape(lines([((0.36, 0.84), (0.37, 0.5)), ((0.56, 0.86), (0.55, 0.5))], 0.01), '#5a4028', bevel=0.004, shadow=0.2)
    bn = poly([(0.37, 0.52), (0.55, 0.51), (0.55, 0.62), (0.37, 0.63)])
    cv.shape(bn, '#b02a26', bevel=0.012, gloss=0.2, shadow=0.35)
    cv.over('#f0e4c8', rect(0.39, 0.55, 0.53, 0.58) * bn * 0.9)
    cv.shape(lines([((0.66, 0.86), (0.67, 0.56)), ((0.82, 0.88), (0.83, 0.56))], 0.01), '#5a4028', bevel=0.004, shadow=0.2)
    bn2 = poly([(0.67, 0.58), (0.83, 0.57), (0.83, 0.67), (0.67, 0.68)])
    cv.shape(bn2, '#ece0c4', bevel=0.012, gloss=0.2, shadow=0.35)
    cv.over('#2a4a7a', union(rect(0.67, 0.58, 0.83, 0.6), rect(0.67, 0.655, 0.83, 0.675)) * bn2 * 0.9)
    clothes = ['#2a2a30', '#3a3228', '#4a4038', '#2a3038', '#5a3a3a', '#3a3a2a']
    sk = ['#d8a888', '#c08a64', '#e0b494']
    for i, (x, b, s, hat) in enumerate(((0.3, 0.88, 0.3, 'cap'), (0.42, 0.87, 0.29, 'hood'), (0.5, 0.88, 0.3, 'cap'), (0.6, 0.87, 0.29, 'cap'),
                                        (0.72, 0.88, 0.3, 'hood'), (0.8, 0.89, 0.3, 'cap'), (0.24, 1.04, 0.42, 'cap'), (0.4, 1.06, 0.44, 'hood'),
                                        (0.56, 1.05, 0.44, 'cap'), (0.72, 1.06, 0.44, 'cap'), (0.88, 1.04, 0.42, 'hood'))):
        d = 1 if i % 2 else -1
        arm = 165 if i in (1, 5, 8) else 10
        _, m, _ = person(cv, x, b, s, clothes[i % 6], skin=sk[i % 3], d=d, arm=arm, arm2=10, hat=hat,
                         hatc='#7a6a5a' if hat == 'hood' else '#2a2620', robe=0.12 if hat == 'hood' else None, sh=0.3)
        rim(cv, m, '#d8d0b8', -0.3, -1, 0.35, 0.006)
    # the lone constable
    _, m, _ = person(cv, 0.11, 0.94, 0.42, '#1a2240', skin='#d8a888', d=1, arm=(10, 40), arm2=(10, 40), hat='helmet', hatc='#141a30')
    cv.shape(ells([(0.11, 0.6 + k * 0.05, 0.007, 0.007) for k in range(4)]), '#c8b060', bevel=0.003, gloss=0.8, shadow=0, outline=0.3, ow=0.003)
    rim(cv, m, '#d8d0b8', -0.3, -1, 0.35, 0.006)
    return fin(cv)


ICONS['hz_el_factory_gate'] = hz_el_factory_gate



def hz_el_dust_storm():
    cv = Canvas(5117)
    cv.fill(vgrad('#d8b070', '#f6e6b8', 0.0, 0.7))
    cv.add('#fffbe8', rmask(0.86, 0.14, 0.4) * 0.6)
    # the rolling wall of dust, billow on billow
    T = 0.06 + 0.24 * np.clip(XN, 0, 1.3) ** 1.3
    Tf = lambda x: 0.06 + 0.24 * max(0.0, min(1.3, x)) ** 1.3
    wall = Z()
    for ri, (dy, r, col, jit, ol) in enumerate(((0.0, 0.15, '#6c4826', 0.05, 0.3), (0.16, 0.13, '#4e341c', 0.03, 0.18),
                                                (0.32, 0.14, '#3a2614', 0.03, 0.15), (0.48, 0.16, '#2a1a0e', 0.02, 0.12))):
        es = []
        x = XMIN - 0.05 + 0.06 * (ri % 2)
        while x < 1.25:
            rr = r * (0.7 + 0.6 * cv.rng.random())
            es.append((x, Tf(x) + dy + rr * 0.75 + (cv.rng.random() - 0.5) * 2 * jit, rr, rr * 0.85))
            x += rr * 1.1
        m = ells(es, 1.5)
        below = ndi.gaussian_filter(((YN > T + dy + r * 0.9) & (YN < 0.74)).astype(np.float32), 1.5)
        m = union(m, below) * band(-1, 0.74)
        cv.shape(m, col, bevel=0.06, depth=0.9, gloss=0.0, shadow=0.25, outline=ol, ow=0.012, grad=0.3)
        wall = union(wall, m)
    cv.mul(np.clip((noise(cv.rng, 14, 3) - 0.5) * 3, 0, 1) * wall, 0.25)
    cv.add('#f0a850', np.clip(1 - np.abs(YN - T - 0.03) / 0.05, 0, 1) * wall * 0.45)
    cv.over('#7a5430', band(0.58, 0.74) * vmask(0.55, 0.74) * 0.5)
    skirt = np.clip((noise(cv.rng, 6, 3) - 0.3) * 2, 0, 1)
    # flat farmland
    K.land(cv, '#c09858', 0.72, haze_col='#6a4628', haze=0.7)
    cv.add('#ffe0a0', vmask(0.75, 1.0) * band(0.72, 1.1) * 0.15)
    fu = lines([((0.6 + (xb - 0.6) * 0.02, 0.72), (xb, 1.1)) for xb in np.arange(-1.6, 3.0, 0.08)], 0.004)
    cv.mul(fu * band(0.72, 1.1), 0.25)
    cv.over('#6a4a2a', band(0.7, 0.86, 3.0) * hmask(0.8, 0.05) * vmask(0.88, 0.7) * skirt * 0.75)
    # farmhouse, windmill, tractor
    hx = 0.78
    cv.shape(rect(hx - 0.08, 0.64, hx + 0.08, 0.74), '#d8ccb4', bevel=0.008, gloss=0.2, shadow=0.3)
    cv.shape(poly([(hx - 0.1, 0.645), (hx, 0.57), (hx + 0.1, 0.645)]), '#6a5040', bevel=0.008, shadow=0.25)
    cv.shape(rect(hx - 0.015, 0.68, hx + 0.015, 0.74), '#3a2a20', bevel=0, shadow=0, outline=0.3)
    cv.shape(rect(hx + 0.035, 0.665, hx + 0.06, 0.69), '#ffd890', bevel=0, shadow=0, outline=0.3)
    cv.shape(rect(hx - 0.06, 0.665, hx - 0.035, 0.69), '#ffd890', bevel=0, shadow=0, outline=0.3)
    wx = 0.9
    thin(cv, lines([((wx - 0.03, 0.74), (wx, 0.49)), ((wx + 0.03, 0.74), (wx, 0.49)), ((wx - 0.02, 0.64), (wx + 0.02, 0.64)), ((wx - 0.025, 0.69), (wx + 0.02, 0.6))], 0.005), '#3a3030', sh=0.15)
    fan = union(*[line([(wx, 0.48), (wx + 0.055 * math.cos(math.radians(a)), 0.48 + 0.055 * math.sin(math.radians(a)))], 0.008) for a in range(0, 360, 30)])
    cv.shape(fan, '#c8c0b0', bevel=0.003, shadow=0.15, outline=0.45, ow=0.004)
    cv.shape(poly([(wx, 0.48), (wx + 0.09, 0.47), (wx + 0.09, 0.49)]), '#c8c0b0', bevel=0.003, shadow=0, outline=0.45, ow=0.004)
    tx, tb = 0.4, 0.8
    cv.shape(rect(tx - 0.04, tb - 0.08, tx + 0.05, tb - 0.04), '#a83a24', bevel=0.008, gloss=0.3, shadow=0.3)
    cv.shape(rect(tx + 0.01, tb - 0.11, tx + 0.016, tb - 0.08), '#2a2a2a', bevel=0, shadow=0, outline=0.3)
    cv.shape(ell(tx - 0.035, tb - 0.04, 0.045), '#1e1a18', bevel=0.012, gloss=0.2, shadow=0.3)
    cv.shape(ell(tx + 0.055, tb - 0.02, 0.022), '#1e1a18', bevel=0.008, gloss=0.2, shadow=0.3)
    cv.shape(ell(tx - 0.035, tb - 0.04, 0.015), '#a83a24', bevel=0.004, shadow=0)
    # the family hurrying home
    for (x, b, s, c, hat, robe) in ((0.52, 0.85, 0.17, '#2a4a8a', 'cap', None), (0.585, 0.845, 0.16, '#a83a3a', 'bun', 0.15),
                                    (0.64, 0.84, 0.11, '#e0b040', 'hair', None), (0.68, 0.835, 0.1, '#4a8a4a', 'hair', 0.25)):
        _, m, _ = person(cv, x, b, s, c, skin='#c89070', d=1, arm=70, arm2=-50, stride=0.3, lean=0.5, hat=hat, hatc='#4a3020', robe=robe)
    # buried fence posts and drifts
    for (x, h) in ((0.06, 0.12), (0.17, 0.1), (0.27, 0.08)):
        b = 0.92 + 0.12 * (0.3 - x)
        cv.shape(rect(x - 0.012, b - h, x + 0.012, b), '#5a4430', bevel=0.004, gloss=0.1, shadow=0.3)
    thin(cv, line([(0.06, 0.85), (0.17, 0.875), (0.27, 0.88)], 0.004), '#3a3028', sh=0.1, ol=0.3)
    dr = union(ell(0.1, 1.02, 0.3, 0.09), ell(0.3, 0.97, 0.12, 0.04), ell(-0.04, 0.97, 0.12, 0.05))
    cv.shape(dr, '#d0a868', bevel=0.03, gloss=0.2, shadow=0.2, outline=0.2)
    streaks = lines([((x, y), (x + 0.12, y + 0.01)) for x, y in zip(cv.rng.random(120) * 1.4 - 0.4, cv.rng.random(120))], 0.003)
    cv.over('#c89a58', blur(streaks, 0.003) * hmask(0.9, 0.2) * 0.4)
    return fin(cv, vig=0.4)


ICONS['hz_el_dust_storm'] = hz_el_dust_storm


def hz_el_broadcast_studio():
    cv = Canvas(5118)
    cv.fill(vgrad('#3a2416', '#140a06'))
    cv.mul(lines([((x, 0.0), (x, 1.0)) for x in np.arange(0.0, 1.0, 0.1)], 0.004), 0.35)
    cv.add('#ffb060', rmask(0.45, 0.45, 0.6) ** 1.5 * 0.45)
    # control-room window behind
    wn = rect(0.46, 0.1, 0.94, 0.44)
    cv.shape(sub(rect(0.44, 0.08, 0.96, 0.46), wn), '#5a3a24', bevel=0.012, gloss=0.3, shadow=0.3)
    cv.over(vgrad('#2a4a44', '#122220', 0.1, 0.44), wn)
    cv.shape(rect(0.48, 0.32, 0.92, 0.44) * wn, '#3a3a36', bevel=0.006, shadow=0, outline=0.3)
    for (x, y) in ((0.53, 0.37), (0.6, 0.37), (0.84, 0.37), (0.89, 0.37)):
        cv.shape(ell(x, y, 0.022), '#f4ecd0', bevel=0.006, gloss=0.4, shadow=0, outline=0.4, ow=0.004)
        cv.shape(line([(x, y), (x + 0.012, y - 0.012)], 0.003), '#c02020', bevel=0, shadow=0, outline=0)
    cv.add('#ff8a40', ells([(0.67 + k * 0.03, 0.4, 0.006, 0.006) for k in range(4)], 1.0) * 0.9)
    for (x, d) in ((0.62, 1), (0.8, -1)):
        _, m, hh = person(cv, x, 0.5, 0.3, '#8a9c96', skin='#c8a088', d=d, arm=(60, 110), arm2=(40, 80), hat='headset', hatc='#2a2a2a', sh=0)
        cv.over('#16302c', union(m, ell(hh[0], hh[1], hh[2] * 1.3)) * wn * 0.4)
    cv.add('#c8f0e0', poly([(0.46, 0.1), (0.62, 0.1), (0.5, 0.44), (0.46, 0.44)]) * 0.12)
    # ON AIR lamp
    lamp = rrect(0.12, 0.12, 0.34, 0.2, 0.02)
    cv.glow(lamp, '#ff3020', 0.06, 0.9)
    cv.shape(lamp, '#ff4a30', bevel=0.012, gloss=0.6, shadow=0.3)
    cv.add('#ffe0c0', rrect(0.15, 0.145, 0.31, 0.175, 0.01) * 0.6)
    # host at the desk
    _, m, _ = person(cv, 0.68, 1.04, 0.66, '#2a2a3a', skin='#e0b08a', d=-1, arm=(120, 165), arm2=(40, 95), hat='hair', hatc='#2a1a10', lean=0.15)
    cv.shape(poly([(0.665, 0.57), (0.695, 0.57), (0.685, 0.68), (0.675, 0.68)]), '#a02a2a', bevel=0.004, shadow=0, outline=0.3)
    rim(cv, m, '#ffc880', -1, -0.5, 0.5, 0.006)
    cv.shape(rect(XMIN, 0.7, XMAX, 0.75), '#6a4020', bevel=0.01, gloss=0.5, shadow=0.4)
    cv.shape(rect(XMIN, 0.75, XMAX, 1.1), vgrad('#4a2a14', '#1a0e06', 0.75, 1.0), bevel=0.01, gloss=0.2, shadow=0.2)
    cv.shape(rect(0.52, 0.66, 0.66, 0.7), '#f0e8d4', bevel=0.004, gloss=0.2, shadow=0.25)
    # the big chrome microphone
    mx, my = 0.34, 0.44
    cv.shape(union(rect(mx - 0.008, my + 0.08, mx + 0.008, 0.7), ell(mx, 0.7, 0.06, 0.015)), '#b8bcc4', bevel=0.006, gloss=0.8, shadow=0.35)
    cv.shape(arc(mx, my, 0.11, 0.13, 20, 160, 0.014), '#a8acb4', bevel=0.005, gloss=0.8, shadow=0.3)
    cap = rrect(mx - 0.085, my - 0.14, mx + 0.085, my + 0.1, 0.07)
    chrome = agrad('#ffffff', '#5a5e68', 30)
    cv.shape(cap, chrome, bevel=0.05, depth=1.4, gloss=0.9, shadow=0.4)
    cv.mul(lines([((mx - 0.07, my - 0.1 + k * 0.022), (mx + 0.07, my - 0.1 + k * 0.022)) for k in range(9)], 0.006) * cap, 0.45)
    cv.add('#ffe0b0', ell(mx - 0.035, my - 0.08, 0.02, 0.04, soft=3.0) * 0.6)
    cv.shape(rect(mx - 0.09, my - 0.005, mx + 0.09, my + 0.015), '#2a2a30', bevel=0.004, gloss=0.5, shadow=0.1)
    return fin(cv)


ICONS['hz_el_broadcast_studio'] = hz_el_broadcast_studio


def hz_el_control_room():
    cv = Canvas(5119)
    cv.fill(vgrad('#0a1418', '#040808'))
    # big wall display
    dsp = rect(0.08, 0.07, 0.92, 0.44)
    cv.shape(rect(0.06, 0.05, 0.94, 0.46), '#1a2428', bevel=0.01, gloss=0.3, shadow=0.3)
    cv.over(vgrad('#0a2a2a', '#06181a', 0.07, 0.44), dsp)
    grid = lines([((x, 0.07), (x, 0.44)) for x in np.arange(0.1, 0.92, 0.04)] + [((0.08, y), (0.92, y)) for y in np.arange(0.09, 0.44, 0.04)], 0.002)
    cv.add('#2a6a5a', grid * dsp * 0.4)
    pipes = lines([((0.12, 0.18), (0.26, 0.18)), ((0.26, 0.18), (0.26, 0.34)), ((0.26, 0.34), (0.44, 0.34)), ((0.18, 0.18), (0.18, 0.4)),
                   ((0.18, 0.28), (0.36, 0.28)), ((0.36, 0.28), (0.36, 0.12)), ((0.36, 0.12), (0.46, 0.12)), ((0.44, 0.34), (0.44, 0.22))], 0.006)
    cv.glow(pipes, '#40f0a0', 0.01, 0.6)
    cv.add('#80ffc0', pipes * 0.9)
    for (x, y) in ((0.26, 0.26), (0.36, 0.2), (0.18, 0.34), (0.44, 0.28)):
        cv.add('#80ffc0', ring(x, y, 0.016, 0.016, 0.005) * 0.9)
    cv.add('#40c0ff', ring(0.72, 0.3, 0.06, 0.06, 0.004) * 0.7)
    cv.add('#40c0ff', ell(0.72, 0.3, 0.025, soft=1.5) * 0.5)
    tr = [(0.52 + t * 0.36, 0.42 - 0.9 * t * (1.05 - t) * 0.35) for t in np.linspace(0, 1, 30)]
    tm = line(tr, 0.006)
    cv.glow(tm, '#ffd060', 0.012, 0.6)
    cv.add('#ffe8a0', tm * 0.9)
    wx, wy = tr[21]
    cv.glow(ell(wx, wy, 0.015), '#ff2a20', 0.04, 1.0)
    cv.add('#ff6050', ell(wx, wy, 0.012, soft=1.0))
    cv.add('#a0f0ff', lines([((0.52, 0.42), (0.9, 0.42)), ((0.52, 0.42), (0.52, 0.1))], 0.004) * 0.5)
    cv.add('#40ffb0', dsp * 0.04)
    # rear console row
    cv.shape(poly([(XMIN, 0.56), (XMAX, 0.56), (XMAX, 0.62), (XMIN, 0.62)]), '#2a3438', bevel=0.008, gloss=0.3, shadow=0.3)
    for x in np.arange(0.04, 1.0, 0.13):
        cv.shape(rect(x, 0.5, x + 0.1, 0.56), '#1a2226', bevel=0.004, shadow=0.2)
        cv.add('#40e0c0', rect(x + 0.01, 0.508, x + 0.09, 0.552, 1.0) * 0.6)
    # operators
    for (x, b, s, d, arm, lean) in ((0.32, 0.86, 0.42, 1, (70, 100), 0.6), (0.52, 0.85, 0.44, 1, (60, 90), 0.4), (0.76, 0.86, 0.42, -1, (90, 120), 0.7)):
        _, m, _ = person(cv, x, b, s, '#e8eef0', skin='#d0a080', d=d, arm=arm, arm2=(30, 60), lean=lean, hat='hair', hatc=['#2a1a10', '#8a6a3a', '#1a1a1a'][int(x * 10) % 3], legs='#2a3040')
        cv.add('#40e0c0', m * 0.12)
        rim(cv, m, '#80ffe0', 0.2, -1, 0.4, 0.006)
    # front console with the warning lamp
    con = poly([(XMIN - 0.1, 0.74), (XMAX + 0.1, 0.74), (XMAX + 0.1, 1.1), (XMIN - 0.1, 1.1)])
    cv.shape(con, vgrad('#3a4448', '#141a1c', 0.74, 1.0), bevel=0.012, gloss=0.3, shadow=0.35)
    cv.shape(poly([(XMIN - 0.1, 0.72), (XMAX + 0.1, 0.72), (XMAX + 0.1, 0.78), (XMIN - 0.1, 0.78)]), '#4a5458', bevel=0.006, gloss=0.4, shadow=0.2)
    for i, x in enumerate(np.arange(0.06, 0.96, 0.16)):
        sc = rect(x, 0.8, x + 0.12, 0.9)
        cv.shape(sc, '#06100e', bevel=0.004, depth=-1.0, shadow=0, outline=0.4)
        cv.add('#30d0a0', sc * 0.25)
        cv.add('#60ffc0', lines([((x + 0.01, 0.88 - 0.06 * ((k * 7 + i) % 5) / 4), (x + 0.11, 0.86 - 0.05 * ((k * 3 + i) % 4) / 3)) for k in range(2)], 0.004) * sc * 0.8)
    btn = ells([(0.04 + k * 0.045, 0.94, 0.008, 0.006) for k in range(21)], 0.8)
    cv.add('#40c0ff', btn * 0.6)
    lx, ly = 0.66, 0.75
    cv.glow(ell(lx, ly, 0.03), '#ff2010', 0.12, 1.0)
    cv.shape(ell(lx, ly, 0.025, 0.018), '#ff3a20', bevel=0.01, gloss=0.9, shadow=0.2)
    cv.add('#ff2a1a', rmask(lx, ly, 0.35) ** 2 * 0.35)
    return fin(cv, vig=0.4)


ICONS['hz_el_control_room'] = hz_el_control_room


def hz_el_server_hall():
    cv = Canvas(5120)
    vx, vy = 0.5, 0.45

    def P(Xw, Yw, z):
        return (vx + Xw / z, vy + Yw / z)

    XL, XR, YF, YC = -0.42, 0.42, 0.55, -0.5
    cv.fill('#0a1018')
    far = 9.0
    flo = poly([P(-0.8, YF, 0.5), P(0.8, YF, 0.5), P(0.8, YF, far), P(-0.8, YF, far)])
    cv.over(vgrad('#1a2836', '#a8c4dc', 0.5, 1.0), flo)
    cv.mul(lines([(P(x, YF, 0.5), P(x, YF, far)) for x in np.arange(-0.8, 0.81, 0.2)] +
                 [(P(-0.8, YF, z), P(0.8, YF, z)) for z in (1.0, 1.4, 2.0, 2.8, 4.0, 6.0)], 0.003) * flo, 0.3)
    cv.add('#e8f4ff', poly([P(-0.08, YF, 0.5), P(0.08, YF, 0.5), P(0.08, YF, far), P(-0.08, YF, far)], soft=6.0) * 0.25)
    cv.over('#0c121a', poly([P(-0.8, YC, 0.5), P(0.8, YC, 0.5), P(0.8, YC, far), P(-0.8, YC, far)]))
    cv.glow(ell(vx, vy, 0.06, 0.08), '#d8ecff', 0.06, 0.9)
    cv.add('#e8f4ff', rect(*P(XL, YC, far), *P(XR, YF, far)) * 0.8)
    # ceiling light strips and cable trays
    for xl in (-0.06, 0.06):
        lm = line([P(xl, YC, 0.6), P(xl, YC, far)], 0.006)
        cv.glow(lm, '#c8e4ff', 0.01, 0.5)
        cv.add('#f0f8ff', lm)
    for (xt, col) in ((-0.3, '#d8b020'), (0.3, '#2a70d0'), (-0.24, '#3a3a40'), (0.24, '#d8b020')):
        tm = line([P(xt, YC + 0.08, 0.55), P(xt, YC + 0.08, far)], 0.03)
        cv.shape(tm, col, bevel=0.008, gloss=0.4, shadow=0.2, outline=0.4, ow=0.005)
        cv.mul(lines([(P(xt - 0.03, YC + 0.08, z), P(xt + 0.03, YC + 0.08, z)) for z in np.arange(0.7, 6, 0.35)], 0.003) * tm, 0.4)
    # rack rows on both sides
    leds = []
    for side in (-1, 1):
        xw = XL if side < 0 else XR
        zs = [0.55 + i * 0.55 for i in range(15)]
        for i, z in enumerate(zs):
            z1 = z + 0.5
            face = poly([P(xw, YC + 0.18, z), P(xw, YC + 0.18, z1), P(xw, YF, z1), P(xw, YF, z)], soft=0.8)
            cv.shape(face, '#141c28', bevel=0.004, gloss=0.3, shadow=0, outline=0.5, ow=0.004)
            cv.mul(lines([(P(xw, YC + 0.18 + k * 0.08, z), P(xw, YC + 0.18 + k * 0.08, z1)) for k in range(1, 13)], 0.002) * face, 0.3)
            for r_ in range(12):
                for c_ in range(3):
                    if cv.rng.random() < 0.55:
                        zz = z + 0.06 + c_ * 0.12
                        yy = YC + 0.23 + r_ * 0.08
                        px, py = P(xw, yy, zz)
                        rr = 0.009 / zz
                        leds.append((px, py, max(0.0025, rr), max(0.0025, rr * 0.8), int(cv.rng.integers(0, 3))))
    for k, col in enumerate(('#40ff80', '#40a0ff', '#a0e0ff')):
        m = ells([(a, b, c, d) for (a, b, c, d, t) in leds if t == k], 1.0)
        cv.glow(m, col, 0.008, 0.6)
        cv.add(col, m)
    # the technician on the floor with a laptop
    tx, tb, s = 0.68, 0.97, 0.44
    _, m, hh = sitter(cv, tx, tb, s, '#2a3a5a', skin='#d8a888', d=-1, arm='fwd', hat='pony', hatc='#2a1a12')
    lap_b = poly([(tx - 0.2, tb - s * 0.36), (tx - 0.06, tb - s * 0.38), (tx - 0.05, tb - s * 0.33), (tx - 0.19, tb - s * 0.31)])
    scr = poly([(tx - 0.2, tb - s * 0.36), (tx - 0.06, tb - s * 0.38), (tx - 0.09, tb - s * 0.62), (tx - 0.22, tb - s * 0.6)])
    cv.shape(lap_b, '#3a3e48', bevel=0.004, gloss=0.4, shadow=0.3)
    cv.glow(scr, '#a0d8ff', 0.04, 0.6)
    cv.shape(scr, '#b8e4ff', bevel=0.004, gloss=0.2, shadow=0.2, outline=0.5)
    cv.mul(lines([((tx - 0.205 + 0.008 * k / 6, tb - s * (0.57 - 0.035 * k)), (tx - 0.12 - 0.02 * (k % 3), tb - s * (0.58 - 0.035 * k))) for k in range(6)], 0.003) * scr, 0.45)
    cv.add('#a0d8ff', ell(hh[0], hh[1], hh[2] * 1.1) * hmask(hh[0] + hh[2], hh[0] - hh[2]) * 0.5)
    rim(cv, m, '#a0c8ff', -1, -0.3, 0.5, 0.006)
    return fin(cv, vig=0.35)


ICONS['hz_el_server_hall'] = hz_el_server_hall


if __name__ == '__main__':
    from sheet import run
    run('icons_r2_ev', 'r2_ev', procs=6)
