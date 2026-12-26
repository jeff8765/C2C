"""Horizons event pictures (EV): 256 px random-event popup art.

One scene per event trigger; scene id = first column of staging/EV/event_art.tsv.
Render:  PAINT_MODE=event python icons_ev.py [ids]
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


# ============================================================== local helpers
def rects(rs, soft=0.6):
    """One mask from many rectangles [(x0, y0, x1, y1), ...]."""
    im, d = _P._new()
    for (x0, y0, x1, y1) in rs:
        d.rectangle([_P._px(x0), y0 * U, _P._px(x1), y1 * U], fill=255)
    return _P._arr(im, soft)


def lines(ls, w, soft=0.6):
    """One mask from many straight segments [((x0, y0), (x1, y1)), ...] of width w."""
    im, d = _P._new()
    ww = max(1, int(round(w * U)))
    for seg in ls:
        d.line(_P._p(list(seg)), fill=255, width=ww)
    return _P._arr(im, soft)


def ells(es, soft=0.6):
    """One mask from many ellipses [(cx, cy, rx, ry), ...]."""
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


def sky2(cv, top, bottom, horizon=0.76, cl='#ffffff', clouds=0.35):
    """Free-colour gradient sky with soft clouds."""
    cv.fill(vgrad(top, bottom, 0.0, horizon))
    if clouds:
        n = noise(cv.rng, 5, 3)
        cv.over(cl, np.clip((n - 0.55) * 2.4, 0, 1) * clouds * np.clip(1.15 - YN / max(horizon, 0.01), 0, 1))


def sky2(cv, top, bottom, horizon=0.76, cl='#ffffff', clouds=0.35):  # noqa: F811  (December 2026: the older one above stays as reference)
    KS.free_sky(cv, top, bottom, horizon=horizon, cl=cl, clouds=clouds)


def thin(cv, m, col, sh=0.2, ol=0.45, ow=0.007):
    cv.shape(m, col, bevel=0.004, shadow=sh, outline=ol, ow=ow)


def fig(cx, base, s, d=1, arm=0, arm2=0, suit=False, stride=0.0, lean=0.0, slim=1.0):
    """Mask of a person facing d (+1 right / -1 left).  arm / arm2 = front / back arm angle in degrees,
    0 = hanging down, 90 = straight forward, 160 = raised; a tuple (upper, fore) bends the elbow; None omits it.
    stride splays the legs, slim < 1 narrows the body.  Returns (mask, front hand)."""
    k = slim
    hr = s * (0.12 if suit else 0.08)
    hy = base - s * (0.87 if suit else 0.9)
    tw = s * (0.18 if suit else 0.125) * k
    lw = s * (0.12 if suit else 0.07) * k
    aw = s * (0.1 if suit else 0.06) * k
    ox = d * lean * s * 0.12
    m = union(ell(cx + d * lean * s * 0.2, hy, hr),
              poly([(cx - tw + ox, base - s * 0.76), (cx + tw + ox, base - s * 0.76),
                    (cx + tw * 0.75, base - s * 0.42), (cx - tw * 0.75, base - s * 0.42)]),
              ell(cx - tw * 0.72 + ox, base - s * 0.745, tw * 0.3, s * 0.03), ell(cx + tw * 0.72 + ox, base - s * 0.745, tw * 0.3, s * 0.03),
              rect(cx - s * 0.03 + ox, base - s * 0.84, cx + s * 0.03 + ox, base - s * 0.74))
    sx = stride * s
    hx = s * (0.06 if suit else 0.05) * k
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
        hand = p
    return m, hand


_fig_suit = fig


def fig(cx, base, s, d=1, arm=0, arm2=0, suit=False, stride=0.0, lean=0.0, slim=1.0):  # noqa: F811  (December 2026: the older one above stays as reference)
    if suit:
        return _fig_suit(cx, base, s, d, arm, arm2, suit, stride, lean, slim)
    m, h1, h2, h, hr = KP.mask_fig(cx, base, s, d, arm, arm2, stride, lean, slim, 0.08, 0.125, 0.07, 0.06)
    return m, h1 if h1 is not None else h2


def astro(cv, cx, base, s, d=1, arm=0, arm2=0, col='#ecebe6', visor='#e0a040', stride=0.0, sh=0.35):
    """Suited figure with backpack and gold visor. Returns the front hand position."""
    tw = s * 0.18
    xa, xb = cx - d * s * 0.13, cx - d * s * 0.27
    cv.shape(rrect(min(xa, xb), base - s * 0.8, max(xa, xb), base - s * 0.45, s * 0.04), darken(col, 0.3), bevel=0.008, shadow=sh)
    m, hand = fig(cx, base, s, d, arm, arm2, suit=True, stride=stride)
    cv.shape(m, col, bevel=max(0.008, s * 0.05), gloss=0.35, shadow=sh)
    hy = base - s * 0.87
    cv.shape(ell(cx + d * s * 0.04, hy + s * 0.005, s * 0.08, s * 0.065), visor, bevel=s * 0.03, gloss=0.9, shadow=0, outline=0.4, ow=0.005)
    return hand


def folk(cv, x, base, s, body, skin='#d8a882', d=1, hat='hair', hatc='#3a2a1c', **kw):
    """December 2026: a clothed person with a face (the figure of round 2) in place of the one-colour mannequin.
    Returns (front hand, mask, head (x, y, r)).  hat 'hard' = a builder's helmet, 'goggles' = safety goggles over short hair."""
    import icons_r2_ev as E2
    hand, m, (hx, hy, hr) = E2.person(cv, x, base, s, body, skin, d, hat='hair' if hat in ('hard', 'goggles') else hat,
                                      hatc='#2a1e16' if hat == 'hard' else hatc, **kw)
    if hat == 'hard':
        t = union(ell(hx - d * hr * 0.04, hy - hr * 0.42, hr * 1.12, hr * 1.02) * band(-1, hy - hr * 0.36), ell(hx + d * hr * 0.30, hy - hr * 0.38, hr * 1.36, hr * 0.17))
        cv.shape(t, hatc, bevel=hr * 0.3, gloss=0.6, shadow=0.1, outline=0.45, ow=0.004)
        cv.shape(tube_([(hx + d * hr * 0.2, hy - hr * 1.40), (hx - d * hr * 0.5, hy - hr * 1.18), (hx - d * hr * 0.98, hy - hr * 0.5)], hr * 0.2), lighten(hatc, 0.25), bevel=hr * 0.08, gloss=0.5, shadow=0, outline=0.2)
    elif hat == 'goggles':
        cv.shape(rrect(hx - hr * 1.02, hy - hr * 0.40, hx + hr * 1.02, hy - hr * 0.18, hr * 0.08), '#2c3440', bevel=hr * 0.06, shadow=0, outline=0.3, ow=0.003)
        cv.shape(rrect(min(hx + d * hr * 0.18, hx + d * hr * 1.10), hy - hr * 0.52, max(hx + d * hr * 0.18, hx + d * hr * 1.10), hy + hr * 0.04, hr * 0.2), '#48e0d0', bevel=hr * 0.14, gloss=0.9, shadow=0.1, outline=0.5, ow=0.004)
    return hand, m, (hx, hy, hr)


def tube_(pts, w):
    return KP.tube(pts, [w * 0.5] + [w] * (len(pts) - 2) + [w * 0.5])


def buffalo(cv, cx, base, h, d=1, dark='#33200f', brown='#6e4526'):
    """A bison seen from the side, h = height of the hump: small hind quarters, shaggy shoulders, low head."""
    q = lambda x, y: (cx + d * x * h, base - y * h)
    Q = lambda pts: [q(x, y) for x, y in pts]
    leg = lambda pts, w: KP.tube(Q(pts), [w[0] * h, w[1] * h, w[2] * h, w[3] * h])
    cv.mul(blur(ell(cx + 0.02 * h, base, 0.78 * h, 0.05 * h), 0.03 * h), 0.45)
    far = darken(dark, 0.25)
    for pts in ([(-0.40, 0.50), (-0.36, 0.28), (-0.44, 0.13), (-0.41, 0.01)], [(0.20, 0.42), (0.17, 0.24), (0.18, 0.12), (0.17, 0.01)]):
        cv.shape(leg(pts, (0.22, 0.13, 0.085, 0.10)), far, bevel=0.03 * h, gloss=0.05, shadow=0.1, outline=0.5, ow=0.006)
    cv.shape(KP.tube(Q([(-0.70, 0.63), (-0.83, 0.52), (-0.82, 0.32)]), [0.045 * h, 0.035 * h, 0.03 * h]), dark, bevel=0.01 * h, shadow=0.1, outline=0.5, ow=0.005)
    cv.shape(KP.tube(Q([(-0.82, 0.36), (-0.83, 0.26), (-0.80, 0.16)]), [0.04 * h, 0.075 * h, 0.02 * h]), dark, bevel=0.02 * h, shadow=0.1, outline=0.5, ow=0.005)
    body = KP.curve_m(Q([(-0.73, 0.56), (-0.66, 0.69), (-0.46, 0.75), (-0.18, 0.80), (0.08, 0.95), (0.28, 1.0), (0.48, 0.91), (0.60, 0.72), (0.60, 0.46), (0.44, 0.27),
                          (0.10, 0.29), (-0.22, 0.35), (-0.50, 0.33), (-0.70, 0.42)]), 6)
    cv.shape(body, brown, bevel=0.15 * h, depth=1.2, gloss=0.08, shadow=0.35, outline=0.55, ow=0.008)
    for pts in ([(-0.58, 0.50), (-0.53, 0.29), (-0.62, 0.14), (-0.585, 0.01)], [(0.36, 0.42), (0.36, 0.25), (0.35, 0.12), (0.345, 0.01)]):
        cv.shape(leg(pts, (0.26, 0.145, 0.095, 0.115)), darken(brown, 0.25) if pts[0][0] < 0 else dark, bevel=0.04 * h, gloss=0.05, shadow=0.15, outline=0.5, ow=0.006)
    mane = KP.curve_m(Q([(-0.02, 0.90), (0.12, 0.97), (0.28, 1.015), (0.50, 0.92), (0.64, 0.74), (0.64, 0.44), (0.52, 0.17), (0.43, 0.24), (0.36, 0.13), (0.26, 0.24), (0.16, 0.20),
                          (0.10, 0.36), (0.00, 0.40), (0.02, 0.56), (-0.07, 0.66), (0.00, 0.78)]), 5)
    cv.shape(mane, mix(dark, brown, 0.35), bevel=0.09 * h, depth=1.1, gloss=0.08, shadow=0.15, outline=0.4, ow=0.006)
    KP.folds(cv, mane, [Q(p) for p in ([(0.10, 0.88), (0.04, 0.70), (0.10, 0.52)], [(0.24, 0.94), (0.18, 0.70), (0.24, 0.42)], [(0.38, 0.92), (0.33, 0.66), (0.38, 0.34)],
                                       [(0.50, 0.84), (0.46, 0.62), (0.50, 0.38)], [(0.17, 0.80), (0.12, 0.60), (0.17, 0.32)], [(0.31, 0.80), (0.27, 0.56), (0.31, 0.26)])], 0.05 * h, 0.42)
    head = KP.curve_m(Q([(0.52, 0.76), (0.66, 0.80), (0.79, 0.70), (0.87, 0.50), (0.90, 0.33), (0.84, 0.24), (0.74, 0.26), (0.62, 0.38), (0.53, 0.55)]), 6)
    cv.shape(KP.tube(Q([(0.68, 0.36), (0.70, 0.20), (0.66, 0.06)]), [0.16 * h, 0.12 * h, 0.03 * h]), dark, bevel=0.03 * h, shadow=0.1, outline=0.45, ow=0.006)
    cv.shape(head, dark, bevel=0.08 * h, depth=1.2, gloss=0.15, shadow=0.25, outline=0.55, ow=0.007)
    cv.shape(KP.curve_m(Q([(0.52, 0.82), (0.62, 0.89), (0.74, 0.84), (0.79, 0.71), (0.70, 0.66), (0.58, 0.68)]), 5), mix(dark, brown, 0.2), bevel=0.04 * h, gloss=0.08, shadow=0.1, outline=0.4, ow=0.005)
    cv.shape(KP.tube(Q([(0.60, 0.74), (0.55, 0.88), (0.63, 0.99)]), [0.085 * h, 0.06 * h, 0.015 * h]), '#e8dcc0', bevel=0.02 * h, gloss=0.5, shadow=0.15, outline=0.5, ow=0.005)
    cv.shape(ell(*q(0.745, 0.585), 0.020 * h, 0.022 * h), '#0c0806', bevel=0.004, gloss=1.0, shadow=0, outline=0)
    cv.add('#ffffff', ell(*q(0.738, 0.594), 0.007 * h) * 0.9)
    cv.over('#120a06', ell(*q(0.865, 0.345), 0.022 * h, 0.018 * h) * 0.9)


def player(cv, cx, cy, s, ang, col, d=1, glove='#f4f0e4'):
    """An athlete in free fall: stretched body, padded helmet with a visor.  ang = tilt of the whole body, counter-clockwise.  Returns the near hand."""
    a = math.radians(ang)
    q = lambda x, y: (cx + s * (d * x * math.cos(a) + y * math.sin(a)), cy + s * (-d * x * math.sin(a) + y * math.cos(a)))
    P = {'h': q(0.03, -0.37), 'n': q(0.0, -0.27), 'p': q(-0.01, 0.03), 'dir': d,
         'a1': [q(0.17, -0.36), q(0.30, -0.50)], 'a2': [q(-0.17, -0.30), q(-0.31, -0.42)],
         'l1': [q(0.13, 0.17), q(0.02, 0.36)], 'l2': [q(-0.09, 0.24), q(-0.17, 0.46)]}
    KP.fig(cv, P, s, col, legc=darken(col, 0.12), skin=glove, glove=glove, feet='#f4f0e4', head=False, tw=0.23, aw=0.082, lw=0.105)
    hx, hy = P['h']
    r = s * 0.098
    cv.shape(ell(hx, hy, r), lighten(col, 0.12), bevel=r * 0.6, gloss=0.8, shadow=0.15, outline=0.5, ow=0.006)
    v = rot(ell(hx + d * r * 0.42, hy + r * 0.06, r * 0.52, r * 0.44), ang, hx, hy) * ell(hx, hy, r * 0.94)
    cv.shape(v, '#1c2430', bevel=r * 0.25, gloss=1.0, shadow=0, outline=0.3, ow=0.004)
    cv.shape(rot(rect(hx - r * 0.12, hy - r, hx + r * 0.12, hy - r * 0.52), ang, hx, hy) * ell(hx, hy, r), '#f4f0e4', bevel=r * 0.05, shadow=0, outline=0.2)
    return P['a1'][-1]


def glowdot(cv, x, y, r, col, g=3.0, strength=0.9):
    cv.glow(ell(x, y, r), col, r * g, strength)
    cv.add(lighten(col, 0.6), ell(x, y, r, soft=1.0))


def flare(cv, x, y, r, col='#fff6d8', arms=4, length=0.18, rotd=0):
    """Brilliant point star with a soft glow and thin diffraction spikes."""
    cv.glow(ell(x, y, r), col, r * 5, 1.0)
    sp = Z()
    for i in range(arms):
        a = math.radians(rotd + 180.0 * i / arms)
        dx, dy = math.cos(a) * length, math.sin(a) * length
        sp = union(sp, line([(x - dx, y - dy), (x + dx, y + dy)], 0.004, soft=1.5))
    cv.add(col, blur(sp, 0.004) * 1.2)
    cv.add('#ffffff', ell(x, y, r, soft=1.2))


def sparkles(cv, n, cx, cy, rx, ry, col='#ffffff', rmin=0.003, rmax=0.009, power=1.0):
    es = []
    for _ in range(n):
        a = cv.rng.random() * 6.283
        t = cv.rng.random() ** power
        r = rmin + (rmax - rmin) * cv.rng.random() ** 2
        es.append((cx + math.cos(a) * rx * t, cy + math.sin(a) * ry * t, r, r))
    m = ells(es, soft=1.0)
    cv.glow(m, col, 0.01, 0.6)
    cv.add(col, m)


def lumpy(cv, cx, cy, r, rough=0.18, n=14, rx=1.0):
    """Irregular rock outline mask."""
    pts = []
    ph = cv.rng.random(3) * 6.283
    for i in range(n):
        a = 6.283 * i / n
        k = 1 + rough * (0.6 * math.sin(2 * a + ph[0]) + 0.4 * math.sin(3 * a + ph[1]) + 0.3 * (cv.rng.random() - 0.5))
        pts.append((cx + math.cos(a) * r * k * rx, cy + math.sin(a) * r * k))
    return poly(pts, soft=1.2)


# ============================================================== Solar System scenes
def hz_first_cislunar_habitat():
    cv = Canvas(3501)
    K.space(cv, '#0a1638', neb='#1f3a6a', nstars=60)
    K.planet(cv, 0.83, 0.16, 0.05, 'moon')
    K.limb(cv, 'earth', y=0.60, r=1.0)
    cv.add('#ffcf80', arc(0.5, 1.6, 1.0, 1.0, 228, 262, 0.012, soft=2.0) * 0.9)
    cv.glow(ell(0.2, 0.645, 0.012), '#ffe6a8', 0.05, 1.4)
    K.rays(cv, 0.2, 0.645, '#ffe8b0', n=10, strength=0.22, length=0.5)
    cx, cy, s, tl = 0.54, 0.33, 0.68, -10
    K.ring_station(cv, cx, cy, s, tilt=tl, lights='#ffd27a', glowc='#ffd8a0')
    rx, ry = s / 2, s / 4.2
    tor = rot(sub(ell(cx, cy, rx, ry), ell(cx, cy, rx * 0.68, ry * 0.55)), tl, cx, cy)
    cv.add('#ffc070', tor * (1 - hmask(cx - rx, cx + rx * 0.2)) * 0.35)
    win = []
    for a in range(0, 360, 15):
        x = cx + rx * 0.84 * math.cos(math.radians(a)); y = cy + ry * 0.78 * math.sin(math.radians(a))
        ca, sa = math.cos(math.radians(tl)), math.sin(math.radians(tl))
        win.append((cx + (x - cx) * ca - (y - cy) * sa, cy + (x - cx) * sa + (y - cy) * ca, 0.006, 0.006))
    cv.add('#ffd890', ells(win, 1.0) * 0.9)
    return fin(cv)


ICONS['hz_first_cislunar_habitat'] = hz_first_cislunar_habitat


def hz_first_lunar_base():
    cv = Canvas(3502)
    K.surface(cv, 'moon', 0.60, sky_body='earth', sky_pos=(0.72, 0.45, 0.10))
    for (x0, x1, y0, y1) in ((0.10, 0.44, 0.58, 0.69), (0.40, 0.62, 0.60, 0.67)):
        mod = rrect(x0, y0, x1, y1, (y1 - y0) * 0.5)
        cv.shape(mod, K.HULL, bevel=0.03, depth=1.4, gloss=0.5)
        cv.add('#ffe6a0', rects([(x0 + 0.04 + i * 0.05, y0 + 0.025, x0 + 0.06 + i * 0.05, y0 + 0.04) for i in range(int((x1 - x0) / 0.05) - 1)], 0.6) * 0.9)
        berm = ell((x0 + x1) / 2, y1 + 0.004, (x1 - x0) * 0.62, 0.035)
        cv.shape(berm, '#8f8f8a', bevel=0.02, shadow=0.2, outline=0.3)
    cv.mul(poly([(0.44, 0.69), (0.64, 0.68), (0.98, 0.72), (0.98, 0.75), (0.5, 0.74)], soft=1.0), 0.5)
    # long hard shadow of the figure + flag
    cv.mul(poly([(0.53, 0.955), (0.72, 0.955), (1.0, 0.86), (1.0, 0.83), (0.66, 0.93)], soft=1.0), 0.55)
    cv.shape(line([(0.47, 0.965), (0.43, 0.42)], 0.012), '#d8dce2', bevel=0.004, shadow=0.3)
    flag = poly([(0.43, 0.43), (0.22, 0.44), (0.225, 0.56), (0.44, 0.55)], soft=1.0)
    cv.shape(flag, '#2f6fd0', bevel=0.012, gloss=0.3, shadow=0.3)
    cv.flat(ring(0.325, 0.49, 0.04, 0.035, 0.012) * flag, '#f2f2f2', 0.95)
    cv.shape(line([(0.43, 0.43), (0.22, 0.44)], 0.008), '#d8dce2', bevel=0.003, shadow=0)
    astro(cv, 0.6, 0.97, 0.42, d=-1, arm=120, arm2=70, sh=0.25)
    return fin(cv)


ICONS['hz_first_lunar_base'] = hz_first_lunar_base


def hz_first_mars_colony():
    cv = Canvas(3503)
    sky2(cv, '#7a4a3a', '#f2c27a', horizon=0.66, cl='#ffd9a8', clouds=0.2)
    cv.add('#ffd8a0', rmask(0.18, 0.66, 0.45) * 0.6)
    K.hills(cv, 0.63, '#8a4a34', 0.02)
    K.land(cv, '#a8502e', 0.66, haze_col='#f2c27a', haze=0.4)
    K.dome_hab(cv, 0.33, 0.71, 0.30, inner='#4f8a4a')
    K.dome_hab(cv, 0.58, 0.69, 0.18, inner='#4f8a4a')
    for (x, w) in ((0.78, 0.13), (0.92, 0.09)):
        cv.shape(ell(x, 0.705, w, 0.045) * band(-1, 0.705), '#9a4a2c', bevel=0.02, shadow=0.25)
        cv.shape(rect(x - 0.022, 0.67, x + 0.022, 0.705), '#3a2a24', bevel=0.004, shadow=0, gloss=0)
        cv.add('#ffd890', rect(x - 0.012, 0.68, x + 0.012, 0.703, soft=1.0) * 0.7)
    flare(cv, 0.70, 0.18, 0.008, '#a8d0ff', length=0.05)
    for (x, b, s, arm) in ((0.22, 0.97, 0.36, 10), (0.43, 0.98, 0.42, 150), (0.66, 0.96, 0.34, 20)):
        astro(cv, x, b, s, d=1, arm=arm, col='#d8c8b8', visor='#c88a40', sh=0.25)
    return fin(cv)


ICONS['hz_first_mars_colony'] = hz_first_mars_colony


def hz_first_venus_colony():
    cv = Canvas(3504)
    sky2(cv, '#f0b830', '#fff4c8', horizon=0.62, cl='#fffbe8', clouds=0.3)
    cv.add('#ffffff', rmask(0.82, 0.12, 0.3) * 0.8)
    for (y, c, s) in ((0.62, '#fbeec0', 3), (0.70, '#f6dc96', 4), (0.80, '#fbecc0', 5), (0.90, '#f0d088', 6)):
        K.hills(cv, y, c, 0.025, seed_scale=s, soft=3.0)
    K.aerostat(cv, 0.12, 0.58, 0.12); K.aerostat(cv, 0.88, 0.64, 0.10)
    cx = 0.5
    rig = lines([((cx + k * 0.3, 0.38), (cx + k * 0.22, 0.52)) for k in (-1, -0.5, 0, 0.5, 1)], 0.006)
    thin(cv, rig, '#7a7a80', sh=0.1, ol=0.3, ow=0.004)
    env = ell(cx, 0.28, 0.38, 0.15)
    cv.shape(env, vgrad('#ffffff', '#a8b0bc', 0.13, 0.43), bevel=0.08, depth=1.5, gloss=0.7)
    cv.mul(union(arc(cx, 0.28, 0.38, 0.06, 0, 180, 0.005), arc(cx, 0.28, 0.38, 0.11, 0, 180, 0.005)) * env, 0.18)
    # hanging-garden tiers under the deck
    cv.shape(poly([(0.24, 0.535), (0.76, 0.535), (0.66, 0.62), (0.34, 0.62)]), '#c8ccd2', bevel=0.012)
    cv.shape(poly([(0.36, 0.62), (0.64, 0.62), (0.57, 0.69), (0.43, 0.69)]), '#b8bcc4', bevel=0.012)
    vines = lines([((x, 0.545 + 0.004 * (i % 3)), (x + 0.004, 0.6 + 0.03 * ((i * 7) % 3))) for i, x in enumerate(np.linspace(0.27, 0.73, 16))], 0.012)
    vines = union(vines, ells([(x, 0.56, 0.03, 0.02) for x in np.linspace(0.28, 0.72, 8)]))
    cv.shape(vines, '#4f9a3c', bevel=0.006, shadow=0.15, outline=0.3, ow=0.005)
    cv.shape(rect(0.22, 0.505, 0.78, 0.54), K.STEEL, bevel=0.01)
    for (x, h) in ((0.31, 0.06), (0.4, 0.09), (0.6, 0.075), (0.69, 0.05)):
        cv.shape(rect(x - 0.03, 0.505 - h, x + 0.03, 0.507), '#eceef2', bevel=0.008, shadow=0.15)
    cv.shape(ells([(0.5, 0.49, 0.045, 0.04), (0.26, 0.495, 0.025, 0.02), (0.75, 0.495, 0.025, 0.02)]), '#5aa84a', bevel=0.015, shadow=0.15)
    return fin(cv)


ICONS['hz_first_venus_colony'] = hz_first_venus_colony


def hz_first_deep_space_colony():
    cv = Canvas(3505)
    cv.fill(vgrad('#020308', '#06091a'))
    d = np.abs((YN - 0.95) + (XN - 0.0) * 0.9) / 1.35
    band_m = np.exp(-(d / 0.14) ** 2)
    n = noise(cv.rng, 6, 4)
    cv.add('#8a90c0', band_m * np.clip(n * 1.3 - 0.3, 0, 1) * 0.45)
    cv.add('#d8b890', band_m ** 3 * np.clip(n - 0.4, 0, 1) * 0.5)
    K.stars(cv, 60)
    K.stars(cv, 120, region=lambda x, y: abs((y - 0.95) + x * 0.9) / 1.35 < 0.12)
    flare(cv, 0.84, 0.17, 0.012, '#fff4d8', length=0.12, rotd=20)
    ast = lumpy(cv, 0.34, 0.66, 0.29, rough=0.16)
    cv.shape(ast, '#4a4540', bevel=0.12, depth=1.3, gloss=0.1)
    n2 = noise(cv.rng, 18, 2)
    cv.mul(ast * np.clip((n2 - 0.5) * 3, 0, 1), 0.35)
    for (x, y, r) in ((0.22, 0.6, 0.04), (0.38, 0.78, 0.05), (0.3, 0.5, 0.025)):
        cv.mul(ell(x, y, r, r * 0.8, soft=1.5) * ast, 0.4)
    thin(cv, lines([((0.56, 0.6), (0.68, 0.5)), ((0.54, 0.66), (0.68, 0.5))], 0.012), '#8a8a90')
    cv.glow(ell(0.68, 0.48, 0.14, 0.07), '#ffa850', 0.06, 0.45)
    K.ring_station(cv, 0.68, 0.48, 0.32, tilt=22, col='#c8ccd2', lights='#ffc060', glowc='#ffb060')
    cv.add('#ffc870', ell(0.68, 0.48, 0.03, soft=2.0) * 0.6)
    return fin(cv)


ICONS['hz_first_deep_space_colony'] = hz_first_deep_space_colony


def hz_first_titan_colony():
    cv = Canvas(3506)
    sky2(cv, '#5a3410', '#e0902c', horizon=0.62, cl='#f0a848', clouds=0.3)
    K.planet(cv, 0.70, 0.22, 0.09, 'saturn')
    cv.over(vgrad('#7a4814', '#e0902c', 0.0, 0.62), band(-0.1, 0.62) * 0.7)
    cv.over(vgrad('#d08a30', '#2a1606', 0.62, 1.0), band(0.62, 1.1, 1.0))
    cv.add('#c08a50', ell(0.70, 0.74, 0.05, 0.1, soft=10.0) * 0.25)
    cv.add('#ffc070', lines([((x, y), (x + 0.12, y)) for x, y in zip(cv.rng.random(30) * 1.6 - 0.3, 0.64 + cv.rng.random(30) ** 1.5 * 0.34)], 0.003) * 0.25)
    shore = poly([(XMIN - 0.1, 0.66), (0.1, 0.68), (0.38, 0.75), (0.6, 0.86), (0.72, 1.02), (XMIN - 0.1, 1.02)], soft=1.5)
    cv.shape(shore, vgrad('#3a2410', '#140c06', 0.66, 1.0), bevel=0.02, shadow=0.2, outline=0.3)
    cv.shape(lines([((0.1, 0.82), (0.28, 0.8)), ((0.28, 0.8), (0.46, 0.85))], 0.02), '#8a7a68', bevel=0.006, shadow=0.2)
    for (x, b, r) in ((0.28, 0.81, 0.15), (0.1, 0.83, 0.1), (0.47, 0.86, 0.1)):
        K.dome(cv, x, b, r, r * 0.75, '#ece0c4', finial=None, gloss=0.4, ribs=4)
        cv.shape(rect(x - r - 0.01, b - 0.008, x + r + 0.01, b + 0.02), '#6a6058', bevel=0.006, shadow=0.2)
        cv.add('#ffd27a', rects([(x - r * 0.6 + i * r * 0.32, b - 0.03, x - r * 0.48 + i * r * 0.32, b - 0.01) for i in range(4)], 0.8) * 0.9)
        cv.glow(ell(x, b - 0.02, r * 0.6, 0.02), '#ffb050', 0.03, 0.4)
    cx, cy, a = 0.44, 0.32, 10
    R_ = lambda m: rot(m, a, cx, cy)
    wing = poly([(cx - 0.26, cy - 0.06), (cx - 0.04, cy - 0.06), (cx + 0.04, cy - 0.06), (cx + 0.26, cy - 0.06), (cx + 0.22, cy - 0.01), (cx + 0.16, cy + 0.0),
                 (cx + 0.1, cy + 0.03), (cx + 0.04, cy + 0.03), (cx - 0.04, cy + 0.03), (cx - 0.1, cy + 0.03), (cx - 0.16, cy + 0.0), (cx - 0.22, cy - 0.01)], soft=1.2)
    cv.shape(R_(wing), '#f8d090', bevel=0.012, gloss=0.4, shadow=0.15, outline=0.45)
    cv.mul(R_(lines([((cx, cy - 0.06), (cx + k * 0.26, cy - 0.06)) for k in (-1, 1)] + [((cx, cy - 0.055), (cx + k * 0.16, cy)) for k in (-1, 1)], 0.006)) * R_(wing), 0.4)
    body = union(ell(cx, cy - 0.085, 0.022), poly([(cx - 0.03, cy - 0.065), (cx + 0.03, cy - 0.065), (cx + 0.02, cy + 0.02), (cx - 0.02, cy + 0.02)]),
                 lines([((cx - 0.01, cy + 0.01), (cx - 0.025, cy + 0.1)), ((cx + 0.01, cy + 0.01), (cx + 0.025, cy + 0.1))], 0.018))
    cv.shape(R_(body), '#3a2414', bevel=0.008, shadow=0, outline=0.4)
    return fin(cv)


ICONS['hz_first_titan_colony'] = hz_first_titan_colony


def hz_first_jupiter_facility():
    cv = Canvas(3507)
    K.space(cv, '#05060e', nstars=50)
    K.planet(cv, 0.60, 0.34, 0.44, 'jupiter')
    cv.mul(rmask(0.95, 0.7, 0.6) * ell(0.6, 0.34, 0.44), 0.35)
    K.land(cv, '#b8ccd8', 0.74, rough=0.4)
    cv.mul(lines([((XMIN, 0.84), (0.3, 0.8)), ((0.3, 0.8), (0.55, 0.9)), ((0.55, 0.9), (XMAX, 0.82)), ((0.62, 0.78), (0.8, 0.98))], 0.005), 0.4)
    cv.shape(rect(0.14, 0.62, 0.40, 0.78), '#6a7078', bevel=0.014)
    cv.shape(rect(0.14, 0.60, 0.40, 0.625), '#4a5058', bevel=0.008, shadow=0)
    cv.add('#ffcf6a', rects([(0.16 + i * 0.05, 0.66, 0.19 + i * 0.05, 0.69) for i in range(5)], 0.6) * 0.95)
    cv.shape(rect(0.17, 0.48, 0.21, 0.62), '#5a6068', bevel=0.01)
    K.puff(cv, 0.2, 0.45, 0.04, n=4, col='#d8e4ee', drift=(0.03, -0.03), a=0.6)
    K.tank(cv, 0.48, 0.80, 0.16, col='#c8d0d8', stripe='#e0a030')
    K.tank(cv, 0.6, 0.81, 0.13, col='#c8d0d8', stripe='#e0a030')
    K.mast(cv, 0.78, 0.82, 0.44, beacon='#ff4a3a')
    thin(cv, lines([((0.36, 0.62), (0.56, 0.5)), ((0.56, 0.5), (0.58, 0.62))], 0.01), '#e0a030')
    cv.shape(rect(0.1, 0.77, 0.66, 0.79), '#5a6068', bevel=0.006, shadow=0.2)
    return fin(cv)


ICONS['hz_first_jupiter_facility'] = hz_first_jupiter_facility


def hz_first_terraformed_world():
    cv = Canvas(3508)
    K.sky(cv, 'day', horizon=0.66, clouds=0.45)
    rb = ['#ff5a5a', '#ffa040', '#ffe050', '#5ad05a', '#4a8aff', '#8a5aff']
    for i, c in enumerate(rb):
        cv.add(c, arc(0.62, 0.8, 0.42 - i * 0.018, 0.42 - i * 0.018, 185, 355, 0.02, soft=2.0) * band(-1, 0.66) * 0.28)
    K.hills(cv, 0.62, '#5f9a5a', 0.03)
    K.land(cv, '#5aa848', 0.68, haze_col='#bfe0f5', haze=0.3)
    for (x, rx) in ((0.72, 0.17), (0.98, 0.12)):
        ribs = union(*[arc(x, 0.69, rx * k, rx * 0.9, 190, 340 if k > 0.5 else 300, 0.01) for k in (0.3, 0.65, 1.0)])
        ribs = union(ribs, arc(x, 0.69, rx, rx * 0.45, 190, 300, 0.01))
        thin(cv, ribs, '#c8d0d8', sh=0.15)
    # airlock wall and open hatch
    wallm = poly([(XMIN - 0.1, 0.22), (0.30, 0.28), (0.30, 1.02), (XMIN - 0.1, 1.02)])
    door = rrect(0.10, 0.44, 0.25, 0.92, 0.05)
    cv.shape(sub(wallm, door), '#b8c0c8', bevel=0.03, gloss=0.4)
    cv.shape(door, '#ffe8b0', bevel=0.02, depth=-1.0, shadow=0, gloss=0)
    cv.shape(poly([(0.25, 0.44), (0.40, 0.40), (0.40, 0.98), (0.25, 0.92)]), '#9aa4ae', bevel=0.02, gloss=0.4)
    cv.shape(rect(0.33, 0.62, 0.36, 0.72), '#e0a030', bevel=0.006, shadow=0)
    folk(cv, 0.178, 0.925, 0.40, '#d84a44', '#8a5a3c', 1, 'hair', '#1c1410', arm=(30, 75), arm2=12, stride=0.05, lean=0.1, legs='#4a3a44')
    folk(cv, 0.80, 0.93, 0.36, '#3f7ae0', '#c08a60', 1, 'hair', '#2a1c14', arm=(150, 172), arm2=(140, 165), stride=0.10, legs='#e8e0cc')
    folk(cv, 0.555, 0.985, 0.50, '#f0b828', '#e8b890', 1, 'pony', '#7a3e1c', arm=(120, 160), arm2=(95, 140), stride=0.13, lean=0.2, legs='#3a4a6a')
    cv.shape(ell(0.432, 0.915, 0.046, 0.043), '#ecebe6', bevel=0.03, gloss=0.6, shadow=0.4, outline=0.5)
    cv.shape(ell(0.446, 0.918, 0.027, 0.025), '#e0a040', bevel=0.014, gloss=1.0, shadow=0, outline=0.4, ow=0.005)
    return fin(cv)


ICONS['hz_first_terraformed_world'] = hz_first_terraformed_world


def hz_first_swarm_collector():
    cv = Canvas(3509)
    K.space(cv, '#0a0818', neb='#2a1a3a', nstars=50)
    K.planet(cv, 0.88, 0.13, 0.08, 'sun')
    K.rays(cv, 0.88, 0.13, '#fff0c0', n=12, strength=0.25, length=0.6)
    cx, cy, rx, ry, tl = 0.44, 0.46, 0.38, 0.22, -22
    ca, sa = math.cos(math.radians(tl)), math.sin(math.radians(tl))

    def ep(t, k=1.0):
        x, y = rx * k * math.cos(t), ry * k * math.sin(t)
        return (cx + x * ca - y * sa, cy + x * sa + y * ca)

    secs = []
    for i in range(14):
        t0 = 6.283 * i / 14 + 0.6
        w = 6.283 / 14
        if i >= 12:      # still folding petals
            t0, w = 6.283 * 12 / 14 + 0.6 + (i - 12) * 0.08, 0.07
        secs.append([(cx, cy)] + [ep(t0 + w * j / 6) for j in range(7)])
    disc = polys(secs, soft=1.0)
    cv.glow(disc, '#ffe8a0', 0.05, 0.6)
    cv.shape(disc, rgrad(0.56, 0.36, 0.45, '#fffbe8', '#e8b858'), bevel=0.01, gloss=0.6, shadow=0, outline=0.4, ow=0.006)
    seams = lines([((cx, cy), ep(6.283 * i / 14 + 0.6)) for i in range(13)], 0.004)
    seams = union(seams, *[arc(cx, cy, rx * k, ry * k, 0, 360, 0.003) for k in (0.35, 0.7)])
    cv.mul(seams * disc, 0.22)
    cv.add('#ffffff', ell(0.55, 0.38, 0.1, 0.05, soft=6.0) * disc * 0.8)
    thin(cv, line([(0.22, 0.78), (cx, cy)], 0.008), '#9aa0a8')
    K.cylinder_hab(cv, 0.2, 0.8, 0.22, tilt=-20)
    cv.shape(rot(rect(0.06, 0.86, 0.34, 0.885), -20, 0.2, 0.86), '#2a4fb3', bevel=0.006, gloss=0.5)
    return fin(cv)


ICONS['hz_first_swarm_collector'] = hz_first_swarm_collector


def hz_solar_dyson_sphere():
    cv = Canvas(3510)
    K.space(cv, '#08040a', nstars=40)
    cx, cy, R = 0.5, 0.46, 0.3
    cv.glow(ell(cx, cy, R), '#ff9a30', 0.12, 0.9)
    K.planet(cv, cx, cy, R, 'sun', base='#f08a28')
    sun = ell(cx, cy, R)
    cv.mul(sun * rmask(cx, cy, R * 1.6), 0.25)
    for (tl, k, rr) in ((-28, 0.32, 0.44), (12, 0.2, 0.4), (48, 0.42, 0.46), (-62, 0.14, 0.42), (80, 0.3, 0.38), (-8, 0.55, 0.43)):
        es = []
        ca, sa = math.cos(math.radians(tl)), math.sin(math.radians(tl))
        for i in range(520):
            t = cv.rng.random() * 6.283
            j = 1 + (cv.rng.random() - 0.5) * 0.1
            x, y = rr * j * math.cos(t), rr * k * j * math.sin(t)
            r = 0.002 + 0.003 * cv.rng.random()
            es.append((cx + x * ca - y * sa, cy + x * sa + y * ca, r, r))
        m = ells(es, soft=0.8)
        lace = rot(ring(cx, cy, rr, rr * k, 0.002), -tl, cx, cy)
        cv.mul(shift(m, 0.003, 0.004) * sun, 0.5)
        cv.add('#fff6d0', m * sun * 0.9)
        cv.add('#fff0b0', lace * sun * 0.4)
        cv.add('#ffd070', m * (1 - sun))
        cv.glow(m * (1 - sun), '#ffb040', 0.008, 0.5)
        cv.add('#ffc860', lace * (1 - sun) * 0.3)
    R_ = lambda mm: rot(mm, 14, 0.2, 0.86)
    hab = R_(union(rrect(-0.3, 0.8, 0.46, 0.94, 0.07), rect(0.12, 0.66, 0.135, 0.8), ell(0.4, 0.87, 0.04, 0.075)))
    cv.shape(hab, '#140e0a', bevel=0.02, gloss=0.05, shadow=0.4, outline=0.6)
    cv.add('#ffb050', sub(hab, shift(hab, 0.005, 0.01)) * 0.9)
    cv.add('#ffd890', R_(rects([(x, 0.86, x + 0.02, 0.875) for x in np.arange(-0.1, 0.42, 0.05)])) * 0.6)
    return fin(cv)


ICONS['hz_solar_dyson_sphere'] = hz_solar_dyson_sphere


def hz_matrioshka_brain():
    cv = Canvas(3511)
    cv.fill(rgrad(0.5, 0.5, 0.75, '#1a0c14', '#040208'))
    K.stars(cv, 40)
    cx, cy = 0.5, 0.5
    shells = [(0.41, '#a83020'), (0.33, '#d0582a'), (0.25, '#f09a3a'), (0.17, '#ffd880')]
    for (r, c) in shells:
        cv.over(c, ell(cx, cy, r, soft=1.5) * 0.22)
        cv.add(lighten(c, 0.3), ring(cx, cy, r, r, 0.006, soft=1.2) * 0.8)
    for si, (r, c) in enumerate(shells):
        r_in = r - 0.075 if si < 3 else 0.09
        tr = []
        for _ in range(9):
            a0 = cv.rng.random() * 360
            r1 = r_in + (r - r_in) * (0.25 + 0.5 * cv.rng.random())
            a1 = a0 + (cv.rng.random() - 0.5) * 50
            p0 = (cx + r_in * 0.98 * math.cos(math.radians(a0)), cy + r_in * 0.98 * math.sin(math.radians(a0)))
            p1 = (cx + r1 * math.cos(math.radians(a0)), cy + r1 * math.sin(math.radians(a0)))
            tr.append(line([p0, p1], 0.004))
            tr.append(arc(cx, cy, r1, r1, min(a0, a1), max(a0, a1), 0.004))
            p2 = (cx + r1 * math.cos(math.radians(a1)), cy + r1 * math.sin(math.radians(a1)))
            tr.append(ell(p2[0], p2[1], 0.008))
        m = union(*tr)
        cv.glow(m, c, 0.012, 0.8)
        cv.add(lighten(c, 0.5), m * 0.9)
    cv.glow(ell(cx, cy, 0.07), '#ffffff', 0.05, 1.0)
    cv.shape(ell(cx, cy, 0.06), '#fffbe8', bevel=0.02, gloss=0.6, shadow=0, outline=0)
    return fin(cv)


ICONS['hz_matrioshka_brain'] = hz_matrioshka_brain


def hz_dyson_swarm_coordinator():
    cv = Canvas(3512)
    cv.fill(vgrad('#14161e', '#08080c'))
    win = union(rect(0.1, 0.2, 0.9, 0.64), ell(0.5, 0.2, 0.4, 0.12) * band(-1, 0.2))
    cv.over(vgrad('#05040c', '#120a18', 0.08, 0.64), win)
    K.stars(cv, 50, region=lambda x, y: 0.1 < x < 0.9 and 0.1 < y < 0.64)
    sx, sy = 0.5, 0.36
    ends = [(0.16, 0.18), (0.84, 0.16), (0.2, 0.56), (0.82, 0.54), (0.36, 0.12), (0.66, 0.11)]
    for (ex, ey) in ends:
        X.beam(cv, sx, sy, ex, ey, '#ffd890', 0.006, 0.6)
        glowdot(cv, ex, ey, 0.007, '#ffe6b0')
    cv.glow(ell(sx, sy, 0.14), '#ff8a30', 0.06, 0.7)
    cv.shape(ell(sx, sy, 0.13), rgrad(sx - 0.03, sy - 0.03, 0.15, '#ffd070', '#d0501c'), bevel=0.02, gloss=0.2, shadow=0, outline=0)
    es = [(sx + x, sy + y, 0.005, 0.005) for x in np.arange(-0.14, 0.15, 0.022) for y in np.arange(-0.14, 0.15, 0.022) if x * x + y * y < 0.018]
    cv.mul(ells(es, 0.8), 0.5)
    cv.mul(union(ring(sx, sy, 0.1, 0.1, 0.006), ring(sx, sy, 0.06, 0.06, 0.006)), 0.4)
    mull = union(lines([((x, 0.08), (x, 0.64)) for x in (0.3, 0.5, 0.7)], 0.014), lines([((0.1, y), (0.9, y)) for y in (0.42,)], 0.014))
    cv.shape(sub(rect(0.04, 0.0, 0.96, 0.68), win), '#2a2e3a', bevel=0.02, gloss=0.2, shadow=0)
    cv.shape(mull * win, '#2a2e3a', bevel=0.006, shadow=0.2, gloss=0.2)
    cv.shape(rect(XMIN - 0.1, 0.64, XMAX + 0.1, 0.7), '#3a3e4a', bevel=0.01, shadow=0.3)
    cv.add('#ff9a40', ell(0.5, 0.82, 0.3, 0.08, soft=10.0) * 0.25)
    for (x, b, s, arm) in ((0.22, 0.95, 0.3, 0), (0.38, 0.92, 0.26, 150), (0.64, 0.94, 0.28, 0), (0.78, 0.96, 0.32, 20)):
        m, _ = fig(x, b, s, d=1 if x < 0.5 else -1, arm=arm)
        cv.shape(m, '#0e0e14', bevel=0.006, gloss=0.1, shadow=0.2)
        cv.add('#ffb060', sub(m, shift(m, 0.0, 0.008)) * 0.6)
    return fin(cv)


ICONS['hz_dyson_swarm_coordinator'] = hz_dyson_swarm_coordinator


def hz_solar_storm():
    cv = Canvas(3513)
    K.space(cv, '#0a0612', nstars=40)
    n = noise(cv.rng, 4, 2)
    st = (np.sin(XN * 70 + n * 10) * 0.5 + 0.5) ** 3
    top = 0.12 + 0.12 * noise(cv.rng, 3, 2)[0, :][None, :]
    env = np.clip((YN - top) / 0.12, 0, 1) * np.clip((0.78 - YN) / 0.25, 0, 1) * np.clip((0.72 - XN) / 0.3, 0, 1)
    au = ndi.gaussian_filter(st * env, (6 * U / 384.0, 1.0)) * (0.6 + 0.6 * n)
    cv.add(vgrad('#b060ff', '#40ff90', 0.15, 0.6), np.clip(au, 0, 1) * 0.75)
    K.planet(cv, 1.1, 0.6, 0.5, 'sun')
    lp = arc(0.72, 0.56, 0.26, 0.22, 90, 270, 0.055, soft=3.0)
    cv.glow(lp, '#ff6a10', 0.06, 1.2)
    cv.add('#ffa030', lp * 0.95)
    cv.add('#fff4c0', arc(0.72, 0.56, 0.26, 0.22, 95, 265, 0.018, soft=2.0))
    cx, cy, L = 0.3, 0.62, 0.46
    K.cylinder_hab(cv, cx, cy, L, tilt=-15, col='#b8bcc8')
    c15, s15 = math.cos(math.radians(15)), math.sin(math.radians(15))
    cv.add('#60ff90', rot(rect(cx - L / 2, cy - L * 0.17, cx + L / 2, cy - L * 0.1), -15, cx, cy) * 0.3)
    for t in (-0.16, -0.06, 0.04, 0.14):
        hw = L * 0.17
        glowdot(cv, cx + t * c15 + hw * s15, cy + t * s15 - hw * c15, 0.009, '#ff3020', 3.5, 1.0)
    return fin(cv)


ICONS['hz_solar_storm'] = hz_solar_storm


def hz_micrometeoroid_breach():
    cv = Canvas(3514)
    K.space(cv, '#04050c', nstars=60)
    hull = poly([(XMIN - 0.1, -0.1), (0.5, -0.1), (1.0, 0.62), (XMAX + 0.1, 0.75), (XMAX + 0.1, 1.1), (XMIN - 0.1, 1.1)], soft=1.0)
    cv.shape(hull, vgrad('#e2e6ec', '#8a929c', 0.0, 1.0), bevel=0.02, gloss=0.3, outline=0.6)
    seams = union(lines([((x, -0.1), (x + 0.3, 1.1)) for x in (-0.2, 0.08, 0.36)], 0.006),
                  lines([((XMIN, y), (1.2, y - 0.12)) for y in (0.32, 0.66, 0.98)], 0.006))
    cv.mul(seams * hull, 0.35)
    hx, hy = 0.63, 0.5
    jet = poly([(hx, hy), (1.02, 0.02), (1.08, 0.3)], soft=6.0)
    cv.over('#f4f8ff', blur(jet, 0.02) * 0.55)
    pts = []
    for _ in range(90):
        t = cv.rng.random() ** 0.7
        x = hx + t * 0.42 + (cv.rng.random() - 0.5) * t * 0.14
        y = hy - t * 0.36 + (cv.rng.random() - 0.5) * t * 0.14
        r = 0.003 + 0.006 * cv.rng.random() ** 2
        pts.append((x, y, r, r))
    sp = ells(pts, 1.0)
    cv.glow(sp, '#bfe8ff', 0.01, 0.8)
    cv.add('#ffffff', sp)
    torn = star(hx, hy, 0.065, n=9, inner=0.55, rot=0.3)
    cv.shape(torn, '#c8ccd4', bevel=0.012, gloss=0.6, shadow=0.3)
    cv.shape(star(hx, hy, 0.042, n=7, inner=0.6, rot=0.1), '#050508', bevel=0.01, depth=-1.0, shadow=0, gloss=0)
    hand = astro(cv, 0.24, 1.02, 0.66, d=1, arm=112, arm2=40, col='#f2f0ea', visor='#d89a3a')
    px, py = hand
    cv.shape(rot(rrect(px - 0.02, py - 0.05, px + 0.06, py + 0.04, 0.012), -10, px, py), '#f08a2a', bevel=0.01, gloss=0.5, shadow=0.3)
    return fin(cv)


ICONS['hz_micrometeoroid_breach'] = hz_micrometeoroid_breach


def hz_hydroponics_blight():
    cv = Canvas(3515)
    cv.fill(vgrad('#1a1028', '#0a0610'))
    for y in (0.2, 0.44, 0.68):
        cv.shape(rect(XMIN - 0.1, y - 0.12, XMAX + 0.1, y - 0.1), '#6a5a8a', bevel=0.004, shadow=0)
        cv.glow(rect(XMIN - 0.1, y - 0.12, XMAX + 0.1, y - 0.1), '#c060ff', 0.03, 0.9)
        cv.add('#b050ff', (1 - vmask(y - 0.1, y)) * band(y - 0.1, y) * 0.3)
        cv.shape(ells([(x, y - 0.03, 0.035, 0.03) for x in np.arange(XMIN + 0.02, XMAX, 0.07)]), '#4aa84a', bevel=0.012, gloss=0.3, shadow=0.2)
        cv.shape(rect(XMIN - 0.1, y - 0.01, XMAX + 0.1, y + 0.02), '#8a8aa0', bevel=0.006)
    thin(cv, line([(0.3, 1.05), (0.27, 0.86), (0.22, 0.72)], 0.02), '#6a8a30', sh=0.3)
    for (x, y, s, a) in ((0.12, 0.78, 0.44, -150), (0.36, 0.84, 0.42, -100), (0.07, 0.96, 0.36, -170), (0.52, 0.97, 0.32, -65)):
        lm = X.leaf(x, y, s, ang=a)
        cv.shape(lm, '#8aa040', bevel=0.03, gloss=0.2, shadow=0.4)
        cv.mul(lines([((x - s * 0.3 * math.cos(math.radians(a)), y + s * 0.3 * math.sin(math.radians(a))),
                       (x + s * 0.3 * math.cos(math.radians(a)), y - s * 0.3 * math.sin(math.radians(a))))], 0.005) * lm, 0.35)
        sp = [(x + (cv.rng.random() - 0.5) * s * 0.45, y + (cv.rng.random() - 0.5) * s * 0.45, s * 0.07, s * 0.06) for _ in range(8)]
        cv.over('#d8d8d0', ells(sp, soft=3.0) * lm * 0.9)
        cv.over('#4a4030', ells([(a_, b_, r * 0.4, q * 0.4) for (a_, b_, r, q) in sp], soft=1.5) * lm * 0.8)
        cv.over('#7a5020', sub(lm, (blur(lm, 0.012) > 0.85).astype(np.float32)) * 0.6)
    hand, m, _ = folk(cv, 0.77, 1.10, 0.84, '#e8e4ee', '#b87a54', -1, 'goggles', '#2a1a12', arm=(62, 112), arm2=(25, 70), robe=0.18, legs='#4a5a6a', gloss=0.25)
    lm = X.leaf(hand[0] - 0.05, hand[1] + 0.005, 0.17, ang=-160)
    cv.shape(lm, '#8aa040', bevel=0.016, gloss=0.2, shadow=0.3)
    cv.over('#d8d8d0', ells([(hand[0] - 0.09, hand[1] + 0.01, 0.014, 0.012), (hand[0] - 0.05, hand[1] + 0.03, 0.012, 0.010), (hand[0] - 0.03, hand[1] - 0.012, 0.010, 0.009)], soft=2.0) * lm * 0.95)
    return fin(cv)


ICONS['hz_hydroponics_blight'] = hz_hydroponics_blight


def hz_regolith_dust():
    cv = Canvas(3516)
    cv.fill(vgrad('#5a5c62', '#2a2c30'))
    cv.shape(ring(0.5, 0.36, 0.17, 0.17, 0.04), '#8a8c92', bevel=0.02)
    cv.shape(ell(0.5, 0.36, 0.15), '#3a3c42', bevel=0.02, depth=-1.0, shadow=0)
    cv.shape(rect(0.47, 0.22, 0.53, 0.5), '#6a6c72', bevel=0.01, shadow=0.2)
    cv.shape(rect(XMIN - 0.1, 0.78, XMAX + 0.1, 1.05), '#3a3a3e', bevel=0.01)
    cv.mul(lines([((x, 0.78), (x - 0.05, 1.05)) for x in np.arange(XMIN, XMAX + 0.1, 0.06)], 0.006) * band(0.78, 1.05), 0.4)
    beam = poly([(0.0, 0.0), (0.18, 0.0), (0.8, 1.02), (0.42, 1.02)], soft=8.0)
    cv.add('#e8e4d8', blur(beam, 0.02) * 0.22)
    sparkles(cv, 120, 0.4, 0.5, 0.45, 0.5, '#d8d4c8', 0.002, 0.005)
    hand = astro(cv, 0.3, 1.0, 0.56, d=1, arm=100, arm2=30, col='#b8b4aa', visor='#a8865a')
    cv.shape(line([hand, (hand[0] + 0.07, hand[1] - 0.06)], 0.014), '#5a4030', bevel=0.004, shadow=0.2)
    cv.shape(rot(rrect(hand[0] + 0.05, hand[1] - 0.1, hand[0] + 0.1, hand[1] - 0.06, 0.006), 40, hand[0] + 0.07, hand[1] - 0.08), '#d0a050', bevel=0.006, shadow=0.1)
    m, _ = fig(0.74, 1.0, 0.56, d=-1, arm=(25, 195), arm2=20, suit=True, lean=0.3)
    cv.shape(m, '#aaa69c', bevel=0.03, gloss=0.3)
    cv.shape(ell(0.74 - 0.56 * 0.06, 1.0 - 0.56 * 0.87, 0.045, 0.05), '#d8a882', bevel=0.012, gloss=0.2, shadow=0)
    cv.shape(ell(0.74 - 0.56 * 0.06, 1.0 - 0.56 * 0.92, 0.047, 0.022) * band(-1, 1.0 - 0.56 * 0.9), '#5a4030', bevel=0.006, shadow=0)
    K.puff(cv, 0.6, 0.5, 0.03, n=4, col='#c8c4b8', drift=(-0.03, -0.02), a=0.7)
    cv.shape(ell(0.84, 0.78, 0.065), '#d8d8d4', bevel=0.02, gloss=0.6)
    cv.shape(ell(0.83, 0.78, 0.045, 0.035), '#a8865a', bevel=0.01, gloss=0.8, shadow=0)
    n = noise(cv.rng, 12, 3)
    cv.over('#8a8680', np.clip((n - 0.4) * 1.2, 0, 1) * 0.25)
    sparkles(cv, 60, 0.7, 0.36, 0.08, 0.06, '#c8c4b8', 0.002, 0.006)
    return fin(cv)


ICONS['hz_regolith_dust'] = hz_regolith_dust


def hz_marsquake():
    cv = Canvas(3517)
    K.sky(cv, 'mars', horizon=0.62, clouds=0.25)
    K.land(cv, '#a8502e', 0.66, haze_col='#e6b07a', haze=0.4)
    rift_x = 0.36 + 0.03 * np.sin(YN * 40) + 0.015 * np.sin(YN * 97)
    yy = YN + np.where(XN > rift_x, 0.045, 0.0)
    strata = ['#b8562e', '#d88a4a', '#8a3a22', '#e0a868', '#a04428', '#c87040']
    idx = (np.floor((yy + 0.01 * np.sin(XN * 13)) / 0.055).astype(int)) % len(strata)
    col = np.stack([C(c) for c in strata])[idx]
    cliff = poly([(XMIN - 0.1, 0.06), (0.2, 0.08), (0.46, 0.12), (0.58, 0.3), (0.64, 0.58), (0.7, 0.8), (XMIN - 0.1, 0.84)], soft=1.5)
    cv.shape(cliff, col, bevel=0.04, gloss=0.1)
    crack = poly([(0.32, 0.08), (0.37, 0.18), (0.35, 0.3), (0.4, 0.44), (0.37, 0.58), (0.42, 0.72), (0.38, 0.84),
                   (0.35, 0.84), (0.37, 0.72), (0.33, 0.58), (0.36, 0.44), (0.31, 0.3), (0.34, 0.18)], soft=1.0)
    cv.shape(crack * cliff, '#1c0a06', bevel=0.006, depth=-1.0, shadow=0, gloss=0)
    K.dome_hab(cv, 0.8, 0.71, 0.24, inner='#4f7a4a')
    thin(cv, lines([((0.76, 0.62), (0.79, 0.66)), ((0.79, 0.66), (0.77, 0.7))], 0.006), '#202020', sh=0, ol=0)
    pl = line([(0.77, 0.62), (0.75, 0.5), (0.8, 0.38), (0.77, 0.24)], 0.028, soft=5.0)
    cv.over('#f4ece4', blur(pl, 0.012) * 0.85)
    for (x, y, s) in ((0.48, 0.86, 0.09), (0.2, 0.9, 0.1), (0.62, 0.92, 0.07)):
        K.puff(cv, x, y, s, n=5, col='#d8a070', drift=(0.04, -0.02), a=0.65)
    cv.shape(ells([(0.5, 0.9, 0.025, 0.018), (0.44, 0.95, 0.018, 0.012), (0.58, 0.88, 0.015, 0.01)]), '#5a2a18', bevel=0.008)
    return fin(cv)


ICONS['hz_marsquake'] = hz_marsquake


def hsv(h, s, v):
    """Per-pixel HSV (arrays or scalars, 0..1) -> H x W x 3 rgb."""
    h = np.asarray(h)[..., None] % 1.0
    k = np.array([0.0, 4.0, 2.0], np.float32)
    c = np.clip(np.abs((h * 6 + k) % 6 - 3) - 1, 0, 1)
    return (np.asarray(v)[..., None] * (1 - np.asarray(s)[..., None] * (1 - c))).astype(np.float32)


def hz_plume_samples():
    cv = Canvas(3518)
    K.space(cv, '#040814', nstars=60)
    K.planet(cv, 0.18, 0.66, 0.2, 'saturn', tilt=-8)
    K.land(cv, '#d8ecf8', 0.70, rough=0.3)
    cr = lines([((XMIN, 0.78), (0.3, 0.74)), ((0.3, 0.74), (0.6, 0.8)), ((0.6, 0.8), (XMAX, 0.76)), ((0.2, 0.9), (0.5, 0.84)),
                ((0.5, 0.84), (0.9, 0.96)), ((0.45, 0.76), (0.4, 1.0))], 0.008)
    cv.glow(cr, '#4ab0ff', 0.012, 0.8)
    cv.over('#2a6ab0', cr * 0.8)
    st = ndi.gaussian_filter(noise(cv.rng, 40, 2), (14 * U / 384.0, 0.8 * U / 384.0))
    st = np.clip((st - st.min()) / (st.max() - st.min() + 1e-6), 0, 1)
    for (x, b, h, w) in ((0.34, 0.78, 0.42, 0.035), (0.54, 0.76, 0.7, 0.05), (0.8, 0.8, 0.52, 0.04)):
        cone = poly([(x - w * 0.4, b), (x - w * 2.4, b - h), (x + w * 2.4, b - h), (x + w * 0.4, b)], soft=3.0)
        fade = np.clip((YN - (b - h)) / (h * 0.6), 0, 1)
        cv.glow(cone * fade, '#bfe4ff', 0.03, 0.5)
        cv.over('#f2f9ff', blur(cone, 0.006) * fade * (0.35 + 0.65 * st))
        cv.over('#f2f9ff', ell(x, b - h * 0.95, w * 3, h * 0.12, soft=12.0) * 0.4)
        cv.glow(ell(x, b - 0.01, w * 0.8, 0.012), '#ffffff', 0.02, 0.9)
    sparkles(cv, 80, 0.58, 0.36, 0.2, 0.3, '#ffffff', 0.002, 0.006)
    dx, dy = 0.64, 0.34
    arms = lines([((dx - 0.07, dy - 0.03), (dx + 0.07, dy + 0.03)), ((dx - 0.07, dy + 0.03), (dx + 0.07, dy - 0.03))], 0.01)
    thin(cv, arms, '#3a3e48', sh=0.2)
    cv.shape(ells([(dx + sx * 0.07, dy + sy * 0.03, 0.035, 0.01) for sx in (-1, 1) for sy in (-1, 1)]), '#9aa4b0', bevel=0.004, shadow=0.2)
    cv.shape(rrect(dx - 0.035, dy - 0.02, dx + 0.035, dy + 0.02, 0.01), '#f0a030', bevel=0.012, gloss=0.6)
    glowdot(cv, dx + 0.02, dy + 0.025, 0.006, '#60ff80')
    return fin(cv)


ICONS['hz_plume_samples'] = hz_plume_samples


def hz_helium3_spike():
    cv = Canvas(3519)
    K.surface(cv, 'moon', 0.5)
    cv.add('#ffb040', rmask(0.9, 0.5, 0.9) * 0.35)
    X.freighter(cv, 0.6, 0.18, 0.56, ang=-6, trim='#f0b030')
    X.beam(cv, 0.6, 0.24, 0.6, 0.42, '#ffd070', 0.01, 0.5)
    for row, (y, s) in enumerate(((0.47, 0.11), (0.56, 0.14))):
        for i in range(4 - row):
            x = 0.1 + row * 0.04 + i * (0.26 if row else 0.22)
            tk = rrect(x, y, x + s * 1.6, y + s * 0.55, s * 0.27)
            cv.shape(tk, vgrad('#fff0c0', '#c08a30', y, y + s * 0.55), bevel=s * 0.2, depth=1.5, gloss=0.8)
            cv.flat(rect(x + s * 0.3, y, x + s * 0.4, y + s * 0.55) * tk, '#8a5a20', 0.6)
    pnl = rrect(0.12, 0.66, 0.88, 0.95, 0.03)
    cv.shape(pnl, '#3a3a40', bevel=0.02, gloss=0.3, shadow=0.4)
    scr = rrect(0.16, 0.69, 0.84, 0.92, 0.015)
    cv.shape(scr, '#0a1a14', bevel=0.01, depth=-1.0, shadow=0, gloss=0)
    grid = union(lines([((0.16, y), (0.84, y)) for y in (0.75, 0.81, 0.87)], 0.003), lines([((x, 0.69), (x, 0.92)) for x in (0.3, 0.44, 0.58, 0.72)], 0.003))
    cv.add('#2a6a4a', grid * scr * 0.6)
    pts = [(0.19, 0.88), (0.3, 0.87), (0.38, 0.88), (0.48, 0.85), (0.56, 0.84), (0.64, 0.79), (0.72, 0.75), (0.79, 0.71)]
    pl = line(pts, 0.012)
    cv.glow(pl, '#ffd040', 0.02, 0.9)
    cv.add('#fff0a0', pl)
    cv.shape(poly([(0.8, 0.69), (0.83, 0.735), (0.77, 0.72)]), '#ffd040', bevel=0.004, shadow=0, outline=0.2)
    return fin(cv)


ICONS['hz_helium3_spike'] = hz_helium3_spike


def hz_spaceborn_charter():
    cv = Canvas(3520)
    cv.fill(vgrad('#3a4258', '#1c202c'))
    wr = 0.24
    cv.shape(ell(0.5, 0.32, wr + 0.03), '#6a7288', bevel=0.02)
    winm = ell(0.5, 0.32, wr)
    cv.over(vgrad('#02040c', '#0a1430', 0.08, 0.56), winm)
    K.stars(cv, 70, region=lambda x, y: (x - 0.5) ** 2 + (y - 0.32) ** 2 < wr * wr)
    K.planet(cv, 0.58, 0.26, 0.055, 'earth')
    cv.shape(lines([((0.26, 0.32), (0.74, 0.32)), ((0.5, 0.08), (0.5, 0.56))], 0.008) * winm, '#6a7288', bevel=0.004, shadow=0.2)
    cv.add('#a8c8ff', ell(0.5, 0.88, 0.4, 0.06, soft=8.0) * 0.2)
    cv.shape(rect(XMIN - 0.1, 0.84, XMAX + 0.1, 1.1), '#2a2e3a', bevel=0.01)
    folk(cv, 0.925, 1.02, 0.86, '#a8b4c8', '#8a5e42', -1, 'bun', '#1a1210', arm=8, arm2=10, slim=0.66, legs='#7a88a0')
    h2, m2, _ = folk(cv, 0.765, 1.02, 0.92, '#eef1f6', '#ecd0b4', -1, 'hair', '#c8a878', arm=(6, 62), arm2=8, slim=0.66, legs='#c4ccda')
    h1, om, _ = folk(cv, 0.215, 1.02, 0.66, '#2e4078', '#b87a50', 1, 'hair', '#241812', arm=(12, 84), arm2=10, robe=0.02, gloss=0.3)
    cv.shape(line([(0.165, 0.535), (0.285, 0.76)], 0.034) * om, '#e8b840', bevel=0.008, gloss=0.4, shadow=0, outline=0.25)
    cv.shape(KP.tube([h1, h2], [0.050, 0.050]), '#f6ecd0', bevel=0.02, gloss=0.4, shadow=0.35)
    mx, my = (h1[0] + h2[0]) / 2, (h1[1] + h2[1]) / 2
    cv.shape(rot(rect(mx - 0.012, my - 0.030, mx + 0.012, my + 0.030), -math.degrees(math.atan2(h2[1] - h1[1], h2[0] - h1[0])), mx, my), '#c83030', bevel=0.006, shadow=0, outline=0.4)
    for (hx, hy), sk in ((h1, '#b87a50'), (h2, '#ecd0b4')):
        cv.shape(ell(hx, hy + 0.012, 0.020, 0.017), sk, bevel=0.008, gloss=0.1, shadow=0.1, outline=0.45, ow=0.005)
    return fin(cv)


ICONS['hz_spaceborn_charter'] = hz_spaceborn_charter


def hz_low_gravity_games():
    cv = Canvas(3521)
    cv.fill('#10141c')
    cx, cy, R = 0.5, 0.5, 0.46
    sph = ell(cx, cy, R)
    cv.over(rgrad(cx - 0.08, cy - 0.1, R * 1.1, '#5a8ac8', '#1a2a4a'), sph)
    quilt = union(*[arc(cx, cy, R * k, R, 0, 360, 0.005) for k in (0.2, 0.45, 0.7, 0.9)],
                  *[arc(cx, cy, R, R * k, 0, 360, 0.005) for k in (0.2, 0.45, 0.7, 0.9)])
    cv.mul(quilt * sph, 0.35)
    crowd = inter(sph, band(0.74, 0.9))
    cv.over('#0a0c14', crowd * 0.9)
    es = [(x, y, 0.009, 0.01) for y in (0.78, 0.82, 0.86) for x in np.arange(0.1, 0.92, 0.024)]
    cols = ['#f05050', '#f0d050', '#50a0f0', '#f0f0f0']
    for i, c in enumerate(cols):
        cv.add(c, ells(es[i::4], 0.8) * crowd * 0.7)
    cv.add('#ffffff', crowd * vmask(0.9, 0.74) * 0.18)
    cv.shape(ring(cx, cy, R, R, 0.02), '#8a96a8', bevel=0.008, gloss=0.4)
    cv.glow(ell(0.5, 0.44, 0.04), '#fff080', 0.08, 1.2)
    cv.shape(ell(0.5, 0.44, 0.035), '#fff6b0', bevel=0.015, gloss=0.8, shadow=0, outline=0.2)
    for (x, y, s, ang, c, d) in ((0.3, 0.5, 0.3, -60, '#e83a3a', 1), (0.42, 0.72, 0.26, 20, '#e83a3a', 1),
                                 (0.7, 0.42, 0.3, 70, '#3a7ae8', -1), (0.62, 0.68, 0.26, -30, '#3a7ae8', -1)):
        player(cv, x, y, s * 1.12, ang, c, d)
    return fin(cv)


ICONS['hz_low_gravity_games'] = hz_low_gravity_games


def hz_comet_capture():
    cv = Canvas(3522)
    K.space(cv, '#040612', neb='#10284a', nstars=70)
    nx, ny = 0.6, 0.6
    tail = poly([(nx, ny - 0.05), (XMIN - 0.1, -0.3), (XMIN - 0.1, 0.3), (nx, ny + 0.05)], soft=4.0)
    n = noise(cv.rng, 10, 2)
    cv.add('#a8d0ff', blur(tail, 0.05) * 0.7)
    cv.add('#ffffff', blur(tail * np.clip((n - 0.45) * 3, 0, 1), 0.01) * 0.4)
    cv.add('#e0f0ff', blur(poly([(nx, ny - 0.02), (-0.3, 0.06), (-0.3, 0.16), (nx, ny + 0.02)]), 0.012) * 0.8)
    cv.add('#c8e0ff', blur(poly([(nx, ny - 0.01), (-0.3, 0.34), (-0.3, 0.4), (nx, ny + 0.01)]), 0.01) * 0.35)
    cv.glow(ell(nx, ny, 0.09), '#e0f0ff', 0.09, 1.4)
    cv.shape(lumpy(cv, nx, ny, 0.055, 0.2), '#3a3430', bevel=0.016, gloss=0.2, shadow=0)
    cv.add('#7ab0ff', ring(nx, ny, 0.27, 0.14, 0.003) * 0.35)
    for i in range(7):
        a = 6.283 * i / 7 + 0.3
        tx, ty = nx + 0.27 * math.cos(a), ny + 0.14 * math.sin(a)
        ex, ey = nx + 0.35 * math.cos(a), ny + 0.185 * math.sin(a)
        X.beam(cv, tx, ty, ex, ey, '#ff9a40', 0.016, 0.9)
        b = rot(rrect(tx - 0.03, ty - 0.017, tx + 0.03, ty + 0.017, 0.008), -math.degrees(math.atan2(ty - ny, (tx - nx) * 0.5)), tx, ty)
        cv.shape(b, '#d8dce4', bevel=0.01, gloss=0.6, shadow=0.2)
        cv.add('#ffe0a0', ell(tx, ty, 0.005) * 0.9)
    return fin(cv)


ICONS['hz_comet_capture'] = hz_comet_capture


def hz_habitat_ai():
    cv = Canvas(3523)
    vx, vy = 0.5, 0.46
    ang = np.arctan2(YN - vy, XN - vx)
    d = np.sqrt((XN - vx) ** 2 + (YN - vy) ** 2)
    n = noise(cv.rng, 4, 3)
    hue = ang / 6.283 * 2 + n * 1.6 + np.log(d + 0.05) * 0.5
    cv.fill(hsv(hue, 0.55 + 0.0 * d, np.clip(0.35 + d * 0.6, 0, 0.85)))
    rings = (np.sin(np.log(d + 0.02) * 18) > 0.7).astype(np.float32)
    rings = ndi.gaussian_filter(rings, 1.0) * np.clip(1 - np.abs(np.abs(XN - vx) - np.abs(YN - vy) * 0.9) / 0.03, 0, 1)
    cv.mul(rings, 0.35)
    edges = lines([((vx - 0.1, vy - 0.08), (XMIN - 0.2, -0.6)), ((vx + 0.1, vy - 0.08), (XMAX + 0.2, -0.6)),
                   ((vx - 0.1, vy + 0.08), (XMIN - 0.2, 1.6)), ((vx + 0.1, vy + 0.08), (XMAX + 0.2, 1.6))], 0.01)
    cv.mul(edges, 0.5)
    end = rect(vx - 0.1, vy - 0.08, vx + 0.1, vy + 0.08)
    cv.shape(end, '#0c0c14', bevel=0.006, shadow=0, gloss=0)
    cv.glow(ell(vx, vy, 0.06), '#ffb040', 0.06, 0.9)
    cv.shape(ell(vx, vy, 0.06, 0.05), '#ffcf60', bevel=0.012, gloss=0.6, shadow=0)
    cv.shape(ell(vx, vy, 0.028), '#20a0c0', bevel=0.008, gloss=0.7, shadow=0, outline=0.3)
    cv.add('#ffffff', ell(vx - 0.01, vy - 0.012, 0.008) * 0.9)
    for (x, s, d_, arm) in ((0.24, 0.62, 1, (140, 220)), (0.8, 0.58, -1, (40, 120))):
        m, _ = fig(x, 1.02, s, d=d_, arm=arm, arm2=10)
        cv.shape(m, '#16141c', bevel=0.012, gloss=0.1, shadow=0.3)
        cv.add('#ff80c0' if x < 0.5 else '#60e0ff', sub(m, shift(m, -d_ * 0.006, 0.004)) * 0.7)
    return fin(cv)


ICONS['hz_habitat_ai'] = hz_habitat_ai


def hz_tether_resonance():
    cv = Canvas(3524)
    sky2(cv, '#2a2c48', '#d0987a', horizon=0.84, cl='#8a7a90', clouds=0.5)
    K.mountains(cv, 0.84, '#4a4a5a', n=4, height=0.1, snow=False)
    K.land(cv, '#3a3a34', 0.84, haze_col='#d0987a', haze=0.3)
    pts = []
    for i in range(61):
        t = i / 60.0
        pts.append((0.56 - 0.04 * t + 0.19 * math.sin(6.283 * t * 1.1) * min(1.0, t * 2.5), 0.8 - t * 0.9))
    cv.glow(line(pts, 0.01), '#ffd8b0', 0.02, 0.35)
    thin(cv, line(pts, 0.012), '#2a2a30', sh=0.15)
    cv.add('#ffe0c0', shift(line(pts, 0.004), -0.004, 0) * 0.5)
    px, py = pts[27]
    a = math.degrees(math.atan2(pts[28][0] - pts[26][0], pts[26][1] - pts[28][1]))
    car = rot(rrect(px - 0.04, py - 0.055, px + 0.04, py + 0.055, 0.012), -a, px, py)
    cv.shape(car, '#d8dce4', bevel=0.012, gloss=0.6)
    cv.add('#ffd070', rot(rect(px - 0.025, py - 0.03, px + 0.025, py - 0.012), -a, px, py) * 0.9)
    glowdot(cv, px, py + 0.06, 0.007, '#ff4030')
    cv.shape(poly([(0.44, 0.86), (0.52, 0.78), (0.6, 0.78), (0.68, 0.86)]), '#6a6e78', bevel=0.012)
    cv.shape(rrect(0.06, 0.76, 0.46, 0.98, 0.02), '#4a4e58', bevel=0.016, gloss=0.3, shadow=0.4)
    scr = rect(0.1, 0.79, 0.42, 0.9)
    cv.shape(scr, '#101418', bevel=0.006, depth=-1.0, shadow=0, gloss=0)
    wv = line([(0.11 + 0.3 * i / 40, 0.845 + 0.045 * math.sin(i / 40 * 12.5) * (0.3 + i / 40)) for i in range(41)], 0.006)
    cv.glow(wv * scr, '#ff6040', 0.01, 0.8)
    cv.add('#ffb080', wv * scr)
    for (x, s, arm, c, sk) in ((0.685, 0.50, (140, 165), '#e87a2c', '#8a5a3c'), (0.875, 0.55, (20, 60), '#e8b030', '#d8a47c')):
        folk(cv, x, 1.06, s, c, sk, -1, 'hard', '#f6d040' if x < 0.8 else '#f2f2ee', arm=arm, arm2=10, legs='#2c3448', gloss=0.25)
    return fin(cv)


ICONS['hz_tether_resonance'] = hz_tether_resonance


def hz_debris_cascade():
    cv = Canvas(3525)
    K.space(cv, '#060a1c', nstars=60)
    K.limb(cv, 'earth', y=0.74, r=1.0)
    K.ring_station(cv, 0.2, 0.26, 0.2, tilt=8)
    X.freighter(cv, 0.84, 0.62, 0.2, ang=10)
    cx, cy = 0.5, 0.46
    sh = []
    for _ in range(80):
        a = cv.rng.random() * 6.283
        r = 0.05 + 0.38 * cv.rng.random() ** 0.8
        x, y = cx + r * math.cos(a), cy + r * math.sin(a) * 0.8
        z = 0.004 + 0.012 * cv.rng.random()
        b = cv.rng.random() * 6.283
        sh.append([(x + z * math.cos(b + k * 2.1) * (1.6 if k == 0 else 1), y + z * math.sin(b + k * 2.1)) for k in range(3)])
        cv.add('#b8d0ff', line([(cx + (x - cx) * 0.6, cy + (y - cy) * 0.6), (x, y)], 0.002, soft=1.5) * 0.25)
    shm = polys(sh, 0.8)
    cv.glow(shm, '#ffe0b0', 0.008, 0.6)
    cv.shape(shm, '#e8e0d0', bevel=0.003, gloss=0.6, shadow=0, outline=0.3, ow=0.004)
    cv.glow(ell(cx, cy, 0.03), '#fff0d0', 0.06, 1.2)
    K.satellite(cv, 0.4, 0.4, 0.3, ang=-35)
    K.satellite(cv, 0.62, 0.54, 0.26, ang=50, body='#c8ccd4', panel='#3a2a8a')
    cv.add('#ffffff', star(0.5, 0.46, 0.07, n=7, inner=0.35, soft=2.0) * 0.9)
    return fin(cv)


ICONS['hz_debris_cascade'] = hz_debris_cascade


def hz_asteroid_glut():
    cv = Canvas(3526)
    cv.fill(vgrad('#2a2620', '#100e0c'))
    door = rect(0.38, 0.3, 0.62, 0.74)
    cv.over('#03040a', door)
    K.stars(cv, 120, region=lambda x, y: 0.38 < x < 0.62 and 0.3 < y < 0.74)
    ast = sub(lumpy(cv, 0.5, 0.5, 0.075, 0.25), ell(0.53, 0.48, 0.04, 0.03))
    cv.shape(ast, '#6a6058', bevel=0.02, gloss=0.1)
    cv.shape(sub(rect(0.35, 0.27, 0.65, 0.74), door), '#4a4640', bevel=0.012)
    cv.shape(rect(XMIN - 0.1, 0.74, XMAX + 0.1, 1.1), vgrad('#5a5248', '#2a2620', 0.74, 1.0), bevel=0.01)
    cv.add('#ffe0a0', poly([(0.38, 0.74), (0.62, 0.74), (0.72, 1.0), (0.28, 1.0)], soft=6.0) * 0.12)
    for side in (-1, 1):
        gold, silv = [], []
        for row in range(11):
            y1 = 0.74 - row * 0.062
            n = 4 - (row // 4)
            for i in range(n):
                xa = 0.5 + side * (0.15 + i * 0.075 + (row % 2) * 0.03)
                xb = xa + side * 0.068
                x0, x1 = min(xa, xb), max(xa, xb)
                p = [(x0, y1), (x1, y1), (x1 - 0.01, y1 - 0.052), (x0 + 0.01, y1 - 0.052)]
                (gold if (row + i) % 3 else silv).append(p)
        cv.shape(polys(gold, 0.8), '#f0c050', bevel=0.012, gloss=0.8, shadow=0.3, outline=0.5, ow=0.006)
        cv.shape(polys(silv, 0.8), '#d8dce4', bevel=0.012, gloss=0.8, shadow=0.3, outline=0.5, ow=0.006)
    folk(cv, 0.5, 0.965, 0.36, '#3c5a94', '#d8a47c', 1, 'hair', '#4a3020', arm=(118, 165), arm2=(-118, -165), legs='#2a2c3c', stride=0.03)
    return fin(cv)


ICONS['hz_asteroid_glut'] = hz_asteroid_glut


def hz_venus_storm():
    cv = Canvas(3527)
    sky2(cv, '#5a4826', '#c8a050', horizon=0.8, cl='#8a7040', clouds=0.4)
    for (y, c) in ((0.8, '#a88a50'), (0.88, '#8a7040')):
        K.hills(cv, y, c, 0.03, soft=3.0)
    wallm = union(*[ell(x, y, r) for (x, y, r) in ((0.78, 0.2, 0.2), (0.62, 0.36, 0.16), (0.7, 0.55, 0.2), (0.58, 0.7, 0.14),
                                                    (0.95, 0.4, 0.3), (1.15, 0.2, 0.3), (0.9, 0.75, 0.3), (1.15, 0.7, 0.3))])
    cv.shape(wallm, vgrad('#4a4030', '#1a160e', 0.0, 1.0), bevel=0.08, depth=1.2, gloss=0.05, shadow=0.5)
    for pts in (((0.8, 0.15), (0.76, 0.3), (0.82, 0.36), (0.74, 0.55), (0.78, 0.6), (0.7, 0.8)), ((0.95, 0.3), (0.9, 0.45), (0.94, 0.5), (0.88, 0.66))):
        b = line(list(pts), 0.008)
        cv.add('#8a90b0', blur(b, 0.06) * wallm * 1.2)
        cv.glow(b, '#c8d8ff', 0.03, 1.0)
        cv.add('#ffffff', b)
    cv.add('#e8d8b0', lines([((x, y), (x + 0.14, y + 0.03)) for x, y in zip(cv.rng.random(40) * 0.8 - 0.3, cv.rng.random(40) * 0.85)], 0.003) * 0.3)
    cx, cy, a = 0.36, 0.4, 14
    R_ = lambda m: rot(m, a, cx, cy)
    thin(cv, R_(lines([((cx + k * 0.19, cy + 0.04), (cx + k * 0.14, cy + 0.17)) for k in (-1, -0.5, 0, 0.5, 1)], 0.006)), '#5a5a60', sh=0.1, ol=0.3)
    cv.shape(R_(ell(cx, cy - 0.03, 0.25, 0.11)), vgrad('#e8ecf0', '#8a909a', 0.26, 0.48), bevel=0.06, depth=1.5, gloss=0.6)
    cv.shape(R_(rect(cx - 0.18, cy + 0.17, cx + 0.18, cy + 0.2)), K.STEEL, bevel=0.008)
    cv.shape(R_(rects([(cx - 0.15, cy + 0.12, cx - 0.09, cy + 0.17), (cx - 0.05, cy + 0.1, cx + 0.03, cy + 0.17), (cx + 0.07, cy + 0.13, cx + 0.14, cy + 0.17)])), '#d8dce2', bevel=0.008)
    cv.add('#ffd070', R_(rects([(cx - 0.04 + i * 0.022, cy + 0.12, cx - 0.03 + i * 0.022, cy + 0.135) for i in range(3)])) * 0.9)
    cv.shape(R_(rect(cx - 0.29, cy + 0.185, cx + 0.29, cy + 0.197)), '#4a4a50', bevel=0.003, shadow=0.1)
    for (sx_, arm) in ((-0.25, (150, 195)), (0.25, (150, 195))):
        m, hd = fig(cx + sx_, cy + 0.19, 0.12, d=1 if sx_ < 0 else -1, arm=arm, arm2=(160, 190), lean=0.3)
        cv.shape(R_(m), '#2a2420', bevel=0.004, shadow=0.1, outline=0.4, ow=0.005)
        cv.shape(R_(line([hd, (cx + sx_ * 0.6, cy - 0.04)], 0.005)), '#2a2420', bevel=0, shadow=0, outline=0.3, ow=0.004)
    return fin(cv)


ICONS['hz_venus_storm'] = hz_venus_storm


def hz_titan_monsoon():
    cv = Canvas(3528)
    sky2(cv, '#2a1606', '#9a5a1c', horizon=0.6, cl='#6a4014', clouds=0.5)
    K.sea(cv, '#3a2410', 0.62, glint='#d08a40', waves=0.35)
    cv.shape(ells([(0.3, 0.7, 0.24, 0.035), (0.72, 0.68, 0.2, 0.03)]), '#5a5048', bevel=0.01, shadow=0.15)
    for (x, s) in ((0.72, 0.13), (0.84, 0.11), (0.94, 0.1)):
        K.tank(cv, x, 0.66, s, col='#a89a88', stripe='#d06a20')
    p = (0.28, 0.63)
    cv.shape(poly([(p[0] + 0.02, p[1] + 0.005), (p[0] - 0.1, p[1] + 0.05), (p[0] - 0.05, p[1] + 0.055), (p[0] + 0.08, p[1] + 0.01)]), '#8a8070', bevel=0.008)
    cv.shape(union(rrect(p[0] - 0.15, p[1] - 0.025, p[0] + 0.13, p[1] + 0.02, 0.022),
                   poly([(p[0] + 0.08, p[1] - 0.02), (p[0] + 0.15, p[1] - 0.09), (p[0] + 0.18, p[1] - 0.09), (p[0] + 0.13, p[1] - 0.0)])), '#d8ccb4', bevel=0.012, gloss=0.5)
    cv.shape(ell(p[0] - 0.12, p[1] - 0.01, 0.03, 0.014), '#2a3a4a', bevel=0.005, gloss=0.8, shadow=0)
    cv.shape(poly([(p[0] - 0.02, p[1]), (p[0] + 0.03, p[1] - 0.06), (p[0] + 0.07, p[1] - 0.06), (p[0] + 0.05, p[1])]), '#b0a490', bevel=0.008)
    thin(cv, lines([((p[0] - 0.11, p[1] + 0.02), (p[0] - 0.11, p[1] + 0.05)), ((p[0] + 0.06, p[1] + 0.02), (p[0] + 0.06, p[1] + 0.05))], 0.008), '#4a4038', sh=0)
    cv.add('#e0a060', lines([((x, y), (x - 0.02, y + 0.1)) for x, y in zip(cv.rng.random(90) * 1.6 - 0.3, cv.rng.random(90) * 0.9)], 0.003) * 0.3)
    for (x, b, s) in ((0.44, 0.97, 0.36), (0.66, 0.93, 0.3)):
        astro(cv, x, b, s, d=-1, arm=40, arm2=20, col='#c8a878', visor='#806040', stride=0.05, sh=0.2)
        kn = b - s * 0.24
        cv.over(vgrad('#4a2e14', '#20140a', kn, b), band(kn, 1.2) * rect(x - s * 0.4, kn, x + s * 0.4, 1.2))
        cv.add('#d08a40', ring(x, kn, s * 0.3, s * 0.05, 0.004) * 0.6)
    drops = []
    for _ in range(14):
        x, y, s = randx(cv.rng), cv.rng.random() * 0.8, 0.03 + 0.04 * cv.rng.random()
        drops.append(X.drop(x, y, s))
    dm = union(*drops)
    cv.over('#e0a050', dm * 0.35)
    cv.add('#fff0d0', dm * 0.2)
    for _ in range(8):
        x, y = randx(cv.rng), 0.66 + cv.rng.random() * 0.3
        cv.add('#d08a40', ring(x, y, 0.03, 0.008, 0.003) * 0.5)
    return fin(cv)


ICONS['hz_titan_monsoon'] = hz_titan_monsoon


def hz_jovian_radiation():
    cv = Canvas(3529)
    K.space(cv, '#0c0418', neb='#3a1050', nstars=50)
    cx, cy, R, tl = 0.52, 0.42, 0.25, -10
    rm = rot(ring(cx, cy + 0.02, 0.44, 0.12, 0.05, soft=6.0), tl, cx, cy)
    back = rm * rot(band(-1, cy + 0.02), tl, cx, cy)
    cv.add('#ff50c0', blur(back, 0.02) * 0.7)
    K.planet(cv, cx, cy, R, 'jupiter')
    for (y, s) in ((cy - R * 0.86, 1), (cy + R * 0.86, -1)):
        au = ring(cx, y, R * 0.4, R * 0.1, 0.012, soft=2.0)
        cv.glow(au, '#60ffe0', 0.03, 1.0)
        cv.add('#c0fff0', au)
    front = rm * rot(band(cy + 0.02, 2), tl, cx, cy)
    cv.add('#ff60c0', blur(front, 0.02) * 0.8)
    cv.add('#ffb0e0', blur(rot(ring(cx, cy + 0.02, 0.44, 0.12, 0.012), tl, cx, cy) * rot(band(cy + 0.02, 2), tl, cx, cy), 0.004) * 0.6)
    K.planet(cv, 0.1, 0.57, 0.035, 'io')
    K.land(cv, '#3a3440', 0.82, rough=0.4)
    cv.shape(ell(0.3, 0.84, 0.1, 0.06) * band(-1, 0.84), '#8a8a94', bevel=0.02, gloss=0.4)
    cv.shape(rect(0.36, 0.8, 0.52, 0.86), '#6a6a74', bevel=0.01)
    K.mast(cv, 0.66, 0.86, 0.22, beacon='#ff2a1a')
    for x in (0.2, 0.4, 0.52):
        glowdot(cv, x, 0.79 if x != 0.2 else 0.79, 0.008, '#ff3020', 4.0, 1.0)
    return fin(cv)


ICONS['hz_jovian_radiation'] = hz_jovian_radiation


# ============================================================== Earth scenes
def curtains(cv, x0, x1, y0=-0.1, y1=0.86, col='#8a1a1a', folds=9):
    m = rect(x0, y0, x1, y1)
    f = (np.sin((XN - x0) / (x1 - x0) * folds * 6.283) * 0.5 + 0.5)
    cv.shape(m, np.clip(C(col) * (0.55 + 0.7 * f[..., None]), 0, 1), bevel=0.01, gloss=0.1, shadow=0.4)


def wreath(cv, cx, cy, r, col='#5a8a3a', n=9):
    lm = Z()
    for sgn in (-1, 1):
        for i in range(n):
            a = math.radians(100 + i * 150 / n)
            x, y = cx + sgn * r * math.cos(a) * -1, cy + r * math.sin(a)
            lm = union(lm, X.leaf(x, y, r * 0.42, ang=(-math.degrees(a) + 90) * sgn - 90 + 50 * sgn))
    cv.shape(lm, col, bevel=0.01, gloss=0.4, shadow=0.3, outline=0.45, ow=0.006)


def hz_nobel_laureate():
    cv = Canvas(3530)
    cv.fill(vgrad('#3a2414', '#1a0e08'))
    cv.shape(rect(0.16, 0.0, 0.84, 0.8), vgrad('#5a3a20', '#2a1a0e', 0.0, 0.8), bevel=0.01, shadow=0)
    cv.add('#f0c060', rects([(x, 0.0, x + 0.012, 0.8) for x in (0.3, 0.5, 0.7)]) * 0.25)
    curtains(cv, XMIN - 0.1, 0.18); curtains(cv, 0.82, XMAX + 0.1)
    cv.shape(rect(XMIN - 0.1, 0.0, XMAX + 0.1, 0.07), '#8a1a1a', bevel=0.02)
    cv.shape(rect(XMIN - 0.1, 0.8, XMAX + 0.1, 1.1), vgrad('#7a4a28', '#3a2010', 0.8, 1.0), bevel=0.01)
    cv.add('#fff0c0', poly([(0.4, -0.1), (0.6, -0.1), (0.8, 0.9), (0.2, 0.9)], soft=10.0) * 0.15)
    cv.shape(poly([(0.42, 0.06), (0.5, 0.2), (0.58, 0.06), (0.54, 0.06), (0.5, 0.14), (0.46, 0.06)]), '#2a4a9a', bevel=0.008, shadow=0.3)
    wreath(cv, 0.5, 0.4, 0.2)
    cv.glow(ell(0.5, 0.4, 0.15), '#ffd060', 0.05, 0.6)
    cv.shape(ell(0.5, 0.4, 0.15), agrad('#fff0a0', '#b07a1c', 55), bevel=0.04, depth=1.4, gloss=0.8)
    cv.shape(ell(0.5, 0.4, 0.11), agrad('#f8d870', '#a06a10', 55), bevel=0.02, depth=-0.9, shadow=0, gloss=0.3)
    cv.shape(star(0.5, 0.405, 0.07, n=5, inner=0.45), '#f8dc70', bevel=0.014, gloss=0.7, shadow=0.2, outline=0.25)
    hk, mk, (kx, ky, kr) = folk(cv, 0.665, 1.0, 0.46, '#1c1c28', '#e8c0a0', -1, 'hair', '#b8b0a4', arm=(38, 88), arm2=8, legs='#16161e', gloss=0.3)
    cv.shape(poly([(0.628, 0.665), (0.668, 0.655), (0.640, 0.775)]) * mk, '#ffffff', bevel=0.004, shadow=0, outline=0.2)
    cv.shape(line([(0.700, 0.655), (0.625, 0.80)], 0.020) * mk, '#3a78d8', bevel=0.005, shadow=0, outline=0.3)
    hl, ml, _ = folk(cv, 0.345, 1.0, 0.44, '#1f7a68', '#8a5a3c', 1, 'bun', '#1a120e', arm=(38, 88), arm2=8, robe=0.02, gloss=0.45)
    cv.shape(ell((hk[0] + hl[0]) / 2, (hk[1] + hl[1]) / 2 + 0.002, 0.020, 0.014), '#c8946c', bevel=0.006, shadow=0.1, outline=0.45, ow=0.005)
    return fin(cv)


ICONS['hz_nobel_laureate'] = hz_nobel_laureate


def hz_tour_stage():
    cv = Canvas(3531)
    K.sky(cv, 'storm', horizon=0.62, clouds=0.5)
    K.mountains(cv, 0.6, '#5a6470', n=3, height=0.36)
    cv.over('#c0c6cc', np.clip(noise(cv.rng, 4, 3) * 1.6 - 0.7, 0, 1) * band(0.2, 0.6, 4.0) * 0.7)
    K.land(cv, '#4a6a3a', 0.6, haze_col='#9aa2aa', haze=0.5)
    cv.shape(line([(0.58, 0.63), (0.3, 0.56), (0.42, 0.5), (0.7, 0.46)], 0.025), '#5a5a62', bevel=0.006, shadow=0.15)
    road = poly([(-0.1, 1.1), (1.1, 1.1), (0.64, 0.62), (0.52, 0.62)], soft=1.0)
    cv.shape(road, vgrad('#3a3a42', '#5a5a64', 0.62, 1.0), bevel=0.01, gloss=0.5, shadow=0.2)
    cv.add('#c8d0dc', rects([(0.56, 0.62 + i * 0.07, 0.6, 0.65 + i * 0.07) for i in range(5)]) * road * 0.35)
    crowd = [(0.5 - 0.06 * i - 0.02 * i * i, 0.66 + 0.05 * i + 0.012 * i * i, c, 0.1 + 0.05 * i) for i, c in enumerate(['#f04040', '#f0e040', '#40a0f0', '#f0f0f0', '#40c060'])]
    crowd += [(0.67 + 0.06 * i + 0.02 * i * i, 0.66 + 0.05 * i + 0.012 * i * i, c, 0.1 + 0.05 * i) for i, c in enumerate(['#f0e040', '#f04040', '#f0f0f0', '#40a0f0', '#f08030'])]
    for (x, b, c, s) in crowd[::-1]:
        k = int(b * 100)
        folk(cv, x, b, s * 1.25, c, ('#e0b090', '#b87a50', '#8a5a3c')[k % 3], -1 if x > 0.6 else 1, ('hair', 'cap', 'bun')[k % 3 if s > 0.14 else 0],
             ('#3a2a1c', '#f4f0e4', '#1c1410')[k % 3], arm=(140, 170), arm2=(125, 160), legs=('#3a4a6a', '#4a4048', '#5a5a50')[(k // 3) % 3], sh=0.15)
    cv.shape(ells([(0.56 + 0.018 * i, 0.64 - 0.003 * (i % 3), 0.01, 0.014) for i in range(5)]), '#3a5aa0', bevel=0.004, shadow=0.15)
    cx, cy, a = 0.5, 0.76, 8
    R_ = lambda m: rot(m, a, cx, cy)
    wy, wr = cy + 0.1, 0.085
    cv.shape(R_(union(ring(cx - 0.15, wy, wr, wr, 0.014), ring(cx + 0.15, wy, wr, wr, 0.014))), '#141418', bevel=0.004, gloss=0.3)
    bb, seat, head = (cx - 0.02, wy), (cx - 0.06, cy - 0.03), (cx + 0.1, cy - 0.02)
    frame = lines([((cx - 0.15, wy), bb), (bb, head), (seat, head), ((cx - 0.15, wy), seat), (seat, bb), (head, (cx + 0.15, wy)),
                   (head, (cx + 0.12, cy - 0.05)), ((cx + 0.12, cy - 0.05), (cx + 0.14, cy - 0.02))], 0.013)
    cv.shape(R_(frame), '#d03030', bevel=0.004, gloss=0.6, shadow=0.2)
    hip, sh = (cx - 0.05, cy - 0.06), (cx + 0.06, cy - 0.15)
    legs = union(line([hip, (cx + 0.03, cy + 0.0), (cx + 0.01, wy + 0.04)], 0.032), line([hip, (cx - 0.0, cy + 0.03), (cx - 0.05, wy - 0.03)], 0.03))
    cv.shape(R_(legs), '#1a1a20', bevel=0.01, gloss=0.4)
    cv.shape(R_(line([hip, sh], 0.07)), '#f6d020', bevel=0.025, gloss=0.5)
    cv.shape(R_(line([sh, (cx + 0.12, cy - 0.09), (cx + 0.13, cy - 0.05)], 0.024)), '#f6d020', bevel=0.008, gloss=0.4)
    fx, fy = cx + 0.085, cy - 0.203
    cv.shape(KP.peg_m(fx, fy, 0.040, 1), '#d8a47c', bevel=0.018, gloss=0.15, shadow=0.1, outline=0.45, ow=0.005)
    KP.peg_face(cv, fx, fy, 0.040, 1, '#d8a47c', '#3a2a1c')
    cv.shape(KP.curve_m([(fx - 0.050, fy - 0.004), (fx - 0.058, fy - 0.030), (fx - 0.020, fy - 0.056), (fx + 0.022, fy - 0.050), (fx + 0.046, fy - 0.022), (fx + 0.030, fy - 0.014), (fx - 0.012, fy - 0.016)]), '#f4f4fa', bevel=0.014, gloss=0.8, shadow=0.1, outline=0.45, ow=0.005)
    cv.shape(lines([((fx - 0.034, fy - 0.026), (fx - 0.006, fy - 0.048)), ((fx - 0.012, fy - 0.022), (fx + 0.016, fy - 0.042))], 0.006), '#c83030', bevel=0.002, shadow=0, outline=0)
    rain = lines([((x, y), (x - 0.03, y + 0.09)) for x, y in zip(cv.rng.random(140) * 1.6 - 0.3, cv.rng.random(140) * 1.0 - 0.05)], 0.003)
    cv.add('#dce4ec', rain * 0.35)
    return fin(cv)


ICONS['hz_tour_stage'] = hz_tour_stage


def hz_geyser_season():
    cv = Canvas(3532)
    sky2(cv, '#2a68c0', '#d8ecf8', horizon=0.7, clouds=0.25)
    K.hills(cv, 0.64, '#5a7a8a', 0.03)
    for i, x in enumerate(np.arange(XMIN, XMAX + 0.05, 0.055)):
        if abs(x - 0.5) > 0.1:
            K.tree(cv, x, 0.73 + 0.01 * (i % 3), 0.16 + 0.04 * ((i * 7) % 3) / 2, 'pine', leaf='#2f5a3a')
    K.land(cv, '#cfc4a8', 0.72, haze_col='#d8ecf8', haze=0.3)
    cv.add('#7ad0e0', ell(0.5, 0.75, 0.12, 0.02, soft=3.0) * 0.6)
    n = ndi.gaussian_filter(noise(cv.rng, 40, 2), (14 * U / 384.0, 0.8 * U / 384.0))
    n = (n - n.min()) / (n.max() - n.min() + 1e-6)
    x, b, h, w = 0.48, 0.74, 0.6, 0.05
    K.puff(cv, 0.5, 0.2, 0.12, n=6, col='#f4f8fc', drift=(0.07, 0.0), a=0.95)
    cone = poly([(x - w * 0.6, b), (x - w * 2.0, b - h), (x + w * 2.0, b - h), (x + w * 0.6, b)], soft=3.0)
    cv.over('#ffffff', blur(cone, 0.01) * (0.6 + 0.4 * n) * np.clip((YN - (b - h)) / 0.15, 0, 1))
    cv.add('#ffffff', blur(poly([(x - w * 0.3, b), (x - w * 0.8, b - h * 0.8), (x + w * 0.8, b - h * 0.8), (x + w * 0.3, b)]), 0.008) * 0.5)
    K.puff(cv, 0.38, 0.62, 0.07, n=4, col='#eef4fa', drift=(-0.06, 0.01), a=0.7)
    K.puff(cv, 0.58, 0.64, 0.07, n=5, col='#eef4fa', drift=(0.07, 0.0), a=0.75)
    bw = rect(XMIN - 0.1, 0.8, XMAX + 0.1, 0.83)
    cv.shape(bw, '#8a6a44', bevel=0.006)
    cv.shape(rects([(xx, 0.83, xx + 0.012, 0.86) for xx in np.arange(XMIN, XMAX, 0.1)]), '#6a4a2a', bevel=0.003, shadow=0.1)
    for (xx, c) in ((0.66, '#d04040'), (0.72, '#3a6ad0'), (0.77, '#e0b030'), (0.84, '#40a060')):
        folk(cv, xx + (xx - 0.75) * 0.5, 0.808, 0.19 if xx != 0.77 else 0.14, c, ('#e0b090', '#8a5a3c')[xx in (0.72, 0.84)], -1, 'hair', ('#3a2a1c', '#1c1410', '#a86a30', '#5a3a20')[int(xx * 100) % 4],
             arm=(130, 160) if xx == 0.72 else (20, 50), arm2=8, legs='#3a4a6a', sh=0.12)
    buffalo(cv, 0.285, 0.955, 0.32)
    return fin(cv)
    bx, by = 0.26, 0.84
    legs = rects([(bx - 0.13, by, bx - 0.105, by + 0.11), (bx - 0.07, by, bx - 0.045, by + 0.11),
                  (bx + 0.06, by, bx + 0.088, by + 0.11), (bx + 0.12, by, bx + 0.148, by + 0.11)])
    bis = union(ell(bx - 0.06, by, 0.1, 0.065), ell(bx + 0.08, by - 0.02, 0.1, 0.1), legs,
                ell(bx + 0.19, by + 0.07, 0.05, 0.06), poly([(bx + 0.17, by + 0.1), (bx + 0.2, by + 0.15), (bx + 0.23, by + 0.1)]),
                line([(bx - 0.155, by - 0.03), (bx - 0.175, by + 0.05)], 0.012))
    cv.shape(bis, '#3a2414', bevel=0.025, gloss=0.15, shadow=0.4)
    cv.shape(ell(bx + 0.1, by - 0.04, 0.08, 0.075), '#7a5030', bevel=0.03, gloss=0.1, shadow=0)
    cv.shape(arc(bx + 0.2, by + 0.03, 0.025, 0.02, 180, 330, 0.01), '#e8e0d0', bevel=0.003, shadow=0)
    return fin(cv)


ICONS['hz_geyser_season'] = hz_geyser_season


def hz_celebrated_edition():
    cv = Canvas(3533)
    cv.fill(vgrad('#3a2616', '#140c06'))
    cv.shape(rect(0.62, 0.04, 0.9, 0.36), '#c8d8e0', bevel=0.01, gloss=0.3)
    cv.shape(lines([((0.76, 0.04), (0.76, 0.36)), ((0.62, 0.2), (0.9, 0.2))], 0.012), '#3a2616', bevel=0.003, shadow=0)
    cv.add('#fff0c8', poly([(0.62, 0.06), (0.9, 0.04), (0.6, 0.95), (0.1, 0.9)], soft=12.0) * 0.18)
    wd = '#6a4424'
    cv.shape(rects([(0.12, 0.0, 0.2, 0.62), (0.44, 0.0, 0.52, 0.62)]), wd, bevel=0.02)
    cv.shape(rect(0.08, 0.1, 0.56, 0.17), darken(wd, 0.1), bevel=0.02)
    cv.shape(rect(0.3, 0.17, 0.34, 0.36), '#8a8a90', bevel=0.012, gloss=0.6)
    cv.shape(line([(0.2, 0.24), (0.44, 0.24)], 0.014), '#7a5a34', bevel=0.005)
    cv.shape(rect(0.22, 0.36, 0.42, 0.4), darken(wd, 0.2), bevel=0.01)
    folk(cv, 0.15, 1.16, 0.90, '#8a3428', '#d8a47c', 1, 'cap', '#2c2834', arm=(24, 62), arm2=(35, 70), gloss=0.15)
    folk(cv, 0.875, 1.17, 0.90, '#2c5a5e', '#e8c0a0', -1, 'hair', '#a87a3c', arm=(26, 66), arm2=(35, 72), gloss=0.2)
    cv.shape(rect(XMIN - 0.1, 0.6, XMAX + 0.1, 1.1), vgrad('#8a5a30', '#3a2412', 0.6, 1.0), bevel=0.02)
    pg = [poly([(0.5, 0.6), (0.14, 0.58), (0.06, 0.9), (0.5, 0.94)]), poly([(0.5, 0.6), (0.86, 0.58), (0.94, 0.9), (0.5, 0.94)])]
    cv.shape(poly([(0.5, 0.62), (0.12, 0.6), (0.03, 0.93), (0.5, 0.97), (0.97, 0.93), (0.88, 0.6)]), '#5a1a14', bevel=0.01)
    for p in pg:
        cv.shape(p, '#f4ead0', bevel=0.02, depth=0.8, gloss=0.1, shadow=0.2)
    rs = []
    for sgn in (-1, 1):
        for r in range(7):
            t = r / 6.0
            y = 0.64 + t * 0.24
            xa, xb = 0.5 + sgn * 0.05, 0.5 + sgn * (0.33 + 0.06 * t)
            if sgn < 0 and r < 2:
                xb = 0.5 - (0.25 + 0.06 * t)
            for k in range(9):
                u0, u1 = k / 9, k / 9 + 0.08
                rs.append((min(xa + (xb - xa) * u0, xa + (xb - xa) * u1), y, max(xa + (xb - xa) * u0, xa + (xb - xa) * u1), y + 0.018))
    cv.over('#141010', rects(rs, 0.5) * 0.85)
    cv.shape(rect(0.33, 0.635, 0.4, 0.69), '#c02020', bevel=0.006, gloss=0.4, shadow=0, outline=0.3)
    cv.add('#f0c040', rect(0.35, 0.65, 0.38, 0.675) * 0.6)
    cv.mul(rect(0.495, 0.6, 0.505, 0.94), 0.4)
    return fin(cv)


ICONS['hz_celebrated_edition'] = hz_celebrated_edition


def hz_famous_lecture():
    cv = Canvas(3534)
    cv.fill(rgrad(0.5, 0.45, 0.8, '#5a3818', '#140a04'))
    cv.shape(rects([(0.06, 0.1, 0.1, 0.62), (0.9, 0.1, 0.94, 0.62)]), '#4a2c14', bevel=0.012, shadow=0.2)
    hd, m, (hx, hy, hr) = folk(cv, 0.31, 1.0, 0.80, '#8a2c34', '#e0b090', 1, None, arm=(128, 158), arm2=(30, 80), gloss=0.25)
    KP.wear(cv, 'wig', hx, hy, hr, 1, '#efeae0')
    cv.shape(poly([(hx - 0.006, hy + hr * 1.25), (hx + 0.052, hy + hr * 1.15), (hx + 0.044, hy + hr * 2.5), (hx + 0.018, hy + hr * 2.9)]), '#f8f4ec', bevel=0.006, shadow=0, outline=0.35, ow=0.005)
    cv.shape(line([(hd[0] - 0.012, hd[1] + 0.02), (hd[0] + 0.06, hd[1] - 0.12)], 0.010), '#c8a060', bevel=0.004, gloss=0.4, shadow=0.15)
    cv.shape(ell(hd[0], hd[1], 0.021, 0.019), '#e0b090', bevel=0.008, gloss=0.1, shadow=0.1, outline=0.45, ow=0.005)
    cv.shape(rect(0.12, 0.62, 0.88, 0.7), '#5a2a1a', bevel=0.012, gloss=0.3)
    cv.shape(rect(0.14, 0.7, 0.86, 1.1), vgrad('#4a2214', '#241008', 0.7, 1.0), bevel=0.01, shadow=0.2)
    cv.shape(rects([(x, 0.735, x + 0.19, 0.93) for x in (0.18, 0.405, 0.63)]), '#54281a', bevel=0.008, depth=-0.8, shadow=0, outline=0.3)
    cv.shape(rect(0.5, 0.56, 0.66, 0.62), '#c89a3a', bevel=0.01, gloss=0.7)
    jar = union(ell(0.58, 0.44, 0.075, 0.1) * band(-1, 0.44), rect(0.505, 0.44, 0.655, 0.56))
    cv.over('#c8e0e8', jar * 0.25)
    cv.shape(sub(jar, union(ell(0.58, 0.44, 0.065, 0.09) * band(-1, 0.44), rect(0.515, 0.44, 0.645, 0.56))), '#e0f0f4', bevel=0.004, shadow=0, gloss=0.6, outline=0.3)
    cv.add('#ffffff', ell(0.55, 0.42, 0.012, 0.04, soft=2.0) * 0.6)
    cv.shape(rect(0.7, 0.4, 0.73, 0.62), '#c89a3a', bevel=0.008, gloss=0.7)
    cv.shape(line([(0.66, 0.38), (0.78, 0.4)], 0.014), '#8a6a3a', bevel=0.004)
    X.flask(cv, 0.2, 0.62, 0.14, liquid='#d04a3a')
    X.flask(cv, 0.8, 0.62, 0.12, liquid='#4ad0a0')
    for x in (0.42, 0.86):
        cv.shape(rect(x - 0.008, 0.55, x + 0.008, 0.62), '#f0e8d0', bevel=0.004, shadow=0.15)
        K.flame(cv, x, 0.55, 0.05)
        cv.glow(ell(x, 0.53, 0.02), '#ffb050', 0.1, 0.7)
    aud = []
    for i, x in enumerate(np.arange(XMIN + 0.04, XMAX, 0.12)):
        s = 0.42 if i % 4 == 1 else 0.32
        b = 1.08 if i % 4 != 1 else 1.02
        aud.append((x + 0.03 * (i % 2), b, s, 160 if i % 4 == 1 else None))
    for (x, b, s, arm) in aud:
        c = ('#3a4a72', '#5a3a2a', '#2c5a4a', '#6a2c3c', '#4a4a56')[int(x * 50) % 5]
        y = b - 0.225 - (0.03 if arm is not None else 0)
        if arm is not None:                          # a question from the audience
            cv.shape(KP.tube([(x + 0.055, y + 0.085), (x + 0.082, y - 0.01), (x + 0.066, y - 0.11)], [0.046, 0.040, 0.030]), c, bevel=0.014, gloss=0.15, shadow=0.25, outline=0.5, ow=0.006)
            cv.shape(KP.palm_m([(x + 0.082, y - 0.01), (x + 0.066, y - 0.11)], 0.034, 1), '#d8a882', bevel=0.008, gloss=0.1, shadow=0.1, outline=0.45, ow=0.005)
        KP.bust(cv, x, y + 0.088, 0.26, 0.098, x, y, 0.046, c, '#d8a882', '#b8b0a4', kind='wig', hatc=('#d8d2c4', '#c4bcae')[int(x * 30) % 2])
    return fin(cv)


ICONS['hz_famous_lecture'] = hz_famous_lecture


def hz_three_stars():
    cv = Canvas(3535)
    cv.fill(vgrad('#1f3a2c', '#0e1c14'))
    cv.shape(rects([(x, 0.08, x + 0.16, 0.5) for x in np.arange(XMIN + 0.02, XMAX, 0.24)]), '#24443a', bevel=0.01, depth=-0.8, shadow=0, outline=0.3)
    cv.add('#e0b050', rects([(x + 0.002, 0.08, x + 0.006, 0.5) for x in np.arange(XMIN + 0.02, XMAX, 0.24)]) * 0.4)
    cv.add('#ffd890', rmask(0.14, 0.4, 0.5) * 0.25)
    cv.shape(rect(XMIN - 0.1, 0.56, XMAX + 0.1, 1.1), vgrad('#fbf8f0', '#c8c0b0', 0.56, 1.0), bevel=0.01, gloss=0.2)
    cv.shape(rect(0.1, 0.36, 0.13, 0.62), '#f4eee0', bevel=0.006)
    K.flame(cv, 0.115, 0.36, 0.06)
    cv.glow(ell(0.115, 0.33, 0.03), '#ffb050', 0.12, 0.6)
    cv.mul(ell(0.47, 0.78, 0.25, 0.07, soft=6.0), 0.25)
    cv.shape(ell(0.46, 0.75, 0.25, 0.085), '#f8f8f6', bevel=0.02, gloss=0.5)
    cv.shape(ell(0.46, 0.75, 0.17, 0.055), '#ecece8', bevel=0.012, depth=-0.8, shadow=0, gloss=0.2)
    cv.shape(ell(0.46, 0.72, 0.06, 0.06) * band(-1, 0.75) + ell(0.46, 0.75, 0.06, 0.02), '#c86a3a', bevel=0.02, gloss=0.5, shadow=0.3)
    cv.shape(ells([(0.44, 0.67, 0.025, 0.012), (0.48, 0.665, 0.02, 0.01)]), '#5aa040', bevel=0.006, shadow=0.1)
    cv.shape(ells([(0.36, 0.76, 0.012, 0.007), (0.56, 0.76, 0.012, 0.007), (0.34, 0.74, 0.008, 0.005), (0.58, 0.735, 0.008, 0.005)]), '#8a1a2a', bevel=0.004, shadow=0)
    for i in range(3):
        cv.over('#ffffff', blur(line([(0.44 + i * 0.02, 0.62), (0.42 + i * 0.03, 0.52), (0.45 + i * 0.02, 0.44)], 0.01), 0.008) * 0.35)
    cx, cy = 0.5, 0.3
    cl = rot(union(ell(cx, cy, 0.22, 0.17) * band(-1, cy), ell(cx, cy, 0.23, 0.025)), 18, cx, cy)
    cv.shape(cl, agrad('#ffffff', '#7a8490', 40), bevel=0.06, depth=1.5, gloss=0.9)
    cv.shape(rot(ell(cx, cy - 0.18, 0.03, 0.022), 18, cx, cy), '#c8d0d8', bevel=0.012, gloss=0.8)
    bk = poly([(0.68, 0.84), (0.95, 0.8), (1.02, 0.96), (0.72, 1.02)])
    cv.shape(bk, '#b01c1c', bevel=0.016, gloss=0.4)
    for (x, y) in ((0.76, 0.88), (0.83, 0.87), (0.9, 0.86)):
        cv.shape(star(x, y + 0.01, 0.026), '#f6d050', bevel=0.008, gloss=0.8, shadow=0.2, outline=0.3)
    return fin(cv)


ICONS['hz_three_stars'] = hz_three_stars


if __name__ == '__main__':
    from sheet import run
    run('icons_ev', 'ev', procs=6)
