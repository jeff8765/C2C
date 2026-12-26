"""Horizons round 4 "Curiosities", batch QC (cabinets of curiosity): 8 World Wonders, 1 National Wonder (set),
3 ordinary buildings.

One scene function per id. Wonders render both the 64 px button (icon mode) and the 720 x 480 splash from the same
function; the function branches on WIDE where the splash tells a bigger story than the button.
World Wonders finish with fin(cv, 'gold', 'gold'), the National Wonder with fin(cv, 'silver', 'silver'),
ordinary buildings with fin(cv, 'bronze').

Render:  PAINT_MODE=icon python build_art.py render <ids>     /    PAINT_MODE=splash python build_art.py render <ids>
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
import kit_people as KP
import kit_scenery as KS

ICONS = {}


# ============================================================== batched mask helpers
def rects(rs, soft=0.6):
    im, d = _P._new()
    for (x0, y0, x1, y1) in rs:
        d.rectangle([_P._px(min(x0, x1)), min(y0, y1) * U, _P._px(max(x0, x1)), max(y0, y1) * U], fill=255)
    return _P._arr(im, soft)


def lines(ls, w, soft=0.6, caps=True):
    """Many polylines of one width in one mask (round caps and joints)."""
    im, d = _P._new()
    ww = max(1, int(round(w * U)))
    r = w * U / 2.0
    for seg in ls:
        P = _P._p(list(seg))
        d.line(P, fill=255, width=ww, joint='curve')
        if caps:
            for (x, y) in (P[0], P[-1]):
                d.ellipse([x - r, y - r, x + r, y + r], fill=255)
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


def thin(cv, m, col, sh=0.2, ol=0.45, ow=0.007, gloss=0.2):
    cv.shape(m, col, bevel=0.004, shadow=sh, outline=ol, ow=ow, gloss=gloss)


def flatline(cv, m, col, a=1.0):
    cv.over(col, m * a)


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


def sparkles(cv, n, x0, y0, x1, y1, col='#ffffff', rmin=0.002, rmax=0.006, a=1.0, glow=0.5, region=None):
    es = []
    for _ in range(n):
        r = rmin + (rmax - rmin) * cv.rng.random() ** 2
        es.append((x0 + (x1 - x0) * cv.rng.random(), y0 + (y1 - y0) * cv.rng.random(), r, r))
    m = ells(es, soft=1.0)
    if region is not None:
        m = m * region
    if glow:
        cv.glow(m, col, 0.01, glow)
    cv.add(col, m * a)


def tf(pts, cx, cy, s, ang=0.0, sx=1.0):
    """Scale (s, x mirrored by sx), rotate (deg, CCW on screen) and move a list of unit points."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    out = []
    for (x, y) in pts:
        x, y = x * s * sx, y * s
        out.append((cx + x * ca + y * sa, cy - x * sa + y * ca))
    return out


def scribble(rng, x0, y, x1, amp, n=None, slant=0.0):
    """A wavy handwriting-like polyline from x0 to x1 around y (no letters)."""
    n = n or max(6, int(abs(x1 - x0) / max(amp, 1e-3) * 1.6))
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        x = x0 + (x1 - x0) * t + slant * amp * ((i % 2) - 0.5)
        pts.append((x, y + amp * math.sin(i * 2.3 + rng.random() * 1.5) * (0.6 + 0.4 * rng.random())))
    return pts


# ============================================================== figures
def fig(cx, base, s, d=1, arm=0, arm2=0, stride=0.0, lean=0.0, slim=1.0):
    """Person mask facing d. arm / arm2: front / back arm angle (0 down, 90 forward, 160 up); a tuple bends the elbow.
    Returns (mask, front hand, back hand)."""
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
    hands = {}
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
        hands[sg] = p
    return m, hands.get(1), hands.get(-1)


def fig(cx, base, s, d=1, arm=0, arm2=0, stride=0.0, lean=0.0, slim=1.0):  # noqa: F811  (December 2026: the older one above stays as reference)
    m, h1, h2, h, hr = KP.mask_fig(cx, base, s, d, arm, arm2, stride, lean, slim, 0.08, 0.125, 0.07, 0.06)
    return m, h1, h2


def head(cv, hx, hy, hr, skin, d=1, hat=None, hatc='#3a2a20', lit=None, face=None):
    """Head with optional headwear (cap, hood, hair, bun, bowler, tall, bonnet, tricorn, wig, cloth, turban, band).
    face: None, 'dot' (eye), 'smile', 'gasp', 'sleep', 'bored'."""
    if hat in ('hood', 'cloth') and face is None and d:
        cv.shape(KP.peg_m(hx, hy, hr, d), skin, bevel=hr * 0.5, gloss=0.15, shadow=0, outline=0.45, ow=0.005)
        KP.peg_face(cv, hx, hy, hr, d, skin)
        KP.wear(cv, hat, hx, hy, hr, d, hatc)
    elif hat in ('hood', 'cloth'):
        cv.shape(ell(hx - d * hr * 0.15, hy - hr * 0.05, hr * 1.3, hr * 1.25), hatc, bevel=hr * 0.5, gloss=0.15, shadow=0, outline=0.45, ow=0.005)
        cv.shape(ell(hx + d * hr * 0.3, hy + hr * 0.12, hr * 0.72, hr * 0.82), skin, bevel=hr * 0.4, gloss=0.2, shadow=0, outline=0.3, ow=0.004)
        if face is None:
            KP.peg_face(cv, hx + d * hr * 0.10, hy + hr * 0.14, hr * 0.92, d, skin, ear=False)
        hx = hx + d * hr * 0.3
    else:
        cv.shape(KP.peg_m(hx, hy, hr, d), skin, bevel=hr * 0.5, gloss=0.15, shadow=0, outline=0.45, ow=0.005)
        if face is None:
            KP.peg_face(cv, hx, hy, hr, d, skin, hatc if hat in ('hair', 'bun', 'pony', 'long') else None)
    KP.under(cv, hx, hy, hr, d, skin, hat)
    if hat in ('wig', 'bonnet', 'turban'):
        KP.wear(cv, hat, hx, hy, hr, d, hatc)
    elif hat in ('hair', 'bun', 'pony', 'long'):
        m = KP.peg_hair(hx, hy, hr, d)
        if hat == 'bun':
            m = union(m, ell(hx - d * hr * 0.9, hy - hr * 0.5, hr * 0.42))
        if hat == 'pony':
            m = union(m, line([(hx - d * hr * 0.9, hy - hr * 0.2), (hx - d * hr * 1.4, hy + hr * 0.5), (hx - d * hr * 1.2, hy + hr * 1.3)], hr * 0.45))
        if hat == 'long':
            m = union(m, poly([(hx - d * hr * 1.0, hy - hr * 0.3), (hx - d * hr * 0.2, hy - hr * 0.2), (hx - d * hr * 0.3, hy + hr * 2.0), (hx - d * hr * 1.15, hy + hr * 1.9)]))
        cv.shape(m, hatc, bevel=hr * 0.3, gloss=0.3, shadow=0, outline=0.4, ow=0.004)
    elif hat == 'cap':
        m = union(ell(hx - d * hr * 0.05, hy - hr * 0.45, hr * 1.12, hr * 0.62) * band(-1, hy - hr * 0.2),
                  ell(hx + d * hr * 0.75, hy - hr * 0.3, hr * 0.6, hr * 0.18))
        cv.shape(m, hatc, bevel=hr * 0.25, gloss=0.2, shadow=0, outline=0.45, ow=0.004)
    elif hat == 'skullcap':
        cv.shape(ell(hx - d * hr * 0.05, hy - hr * 0.42, hr * 1.02, hr * 0.66) * band(-1, hy - hr * 0.3), hatc, bevel=hr * 0.25, gloss=0.25, shadow=0, outline=0.45, ow=0.004)
    elif hat == 'bowler':
        m = union(ell(hx, hy - hr * 0.55, hr * 0.92, hr * 0.85) * band(-1, hy - hr * 0.45), ell(hx, hy - hr * 0.45, hr * 1.35, hr * 0.2))
        cv.shape(m, hatc, bevel=hr * 0.25, gloss=0.4, shadow=0, outline=0.45, ow=0.004)
    elif hat == 'tall':
        cv.shape(union(rect(hx - hr * 0.8, hy - hr * 2.2, hx + hr * 0.8, hy - hr * 0.5), ell(hx, hy - hr * 0.5, hr * 1.4, hr * 0.22)),
                 hatc, bevel=hr * 0.25, gloss=0.4, shadow=0, outline=0.45, ow=0.004)
    elif False:                                          # (the bonnet of the first version)
        m = ell(hx - d * hr * 0.3, hy - hr * 0.3, hr * 1.2, hr * 1.12) * band(-1, hy + hr * 0.25)
        m = sub(m, ell(hx + d * hr * 0.45, hy + hr * 0.15, hr * 0.75, hr * 0.85))
        cv.shape(m, hatc, bevel=hr * 0.35, gloss=0.3, shadow=0, outline=0.45, ow=0.004)
        cv.shape(line([(hx - d * hr * 0.2, hy + hr * 0.6), (hx + d * hr * 0.3, hy + hr * 1.05)], hr * 0.22), lighten(hatc, 0.3), bevel=0.002, shadow=0, outline=0.3, ow=0.003)
    elif hat == 'tricorn':
        m = poly([(hx - hr * 1.55, hy - hr * 0.35), (hx, hy - hr * 1.45), (hx + hr * 1.55, hy - hr * 0.35), (hx, hy - hr * 0.65)])
        cv.shape(m, hatc, bevel=hr * 0.25, gloss=0.2, shadow=0, outline=0.45, ow=0.004)
    elif False:                                          # (the wig of the first version)
        m = union(ell(hx - d * hr * 0.15, hy - hr * 0.4, hr * 1.05, hr * 0.72) * band(-1, hy - hr * 0.1),
                  ell(hx - d * hr * 0.75, hy + hr * 0.05, hr * 0.35, hr * 0.32), ell(hx - d * hr * 0.95, hy + hr * 0.45, hr * 0.28))
        cv.shape(m, hatc, bevel=hr * 0.3, gloss=0.3, shadow=0, outline=0.4, ow=0.004)
    elif hat == 'band':
        m = ell(hx - d * hr * 0.2, hy - hr * 0.42, hr * 1.0, hr * 0.66) * band(-1, hy - hr * 0.05)
        m = union(m, poly([(hx - d * hr * 0.95, hy - hr * 0.2), (hx - d * hr * 0.3, hy - hr * 0.2), (hx - d * hr * 0.45, hy + hr * 1.6), (hx - d * hr * 1.1, hy + hr * 1.5)]))
        cv.shape(m, hatc, bevel=hr * 0.3, gloss=0.3, shadow=0, outline=0.4, ow=0.004)
        cv.shape(arc(hx, hy - hr * 0.1, hr * 1.0, hr * 0.62, 190, 350, hr * 0.22), '#d8b040', bevel=0.002, shadow=0, outline=0.35, ow=0.003, gloss=0.5)
    if face:
        ex, ey = hx + d * hr * 0.45, hy - hr * 0.08
        if face == 'sleep':
            cv.shape(arc(ex, ey, hr * 0.2, hr * 0.12, 20, 160, max(0.0025, hr * 0.1)), '#2a1a12', bevel=0, shadow=0, outline=0)
        elif face == 'bored':
            cv.shape(rect(ex - hr * 0.2, ey - hr * 0.02, ex + hr * 0.2, ey + hr * 0.08), '#2a1a12', bevel=0, shadow=0, outline=0)
            cv.shape(rect(ex - hr * 0.22, ey - hr * 0.18, ex + hr * 0.22, ey - hr * 0.02), darken(skin, 0.15), bevel=0, shadow=0, outline=0)
        else:
            cv.shape(ell(ex, ey, hr * 0.13, hr * 0.16), '#1e140e', bevel=0, shadow=0, outline=0)
        mx, my = hx + d * hr * 0.55, hy + hr * 0.45
        if face == 'smile':
            cv.shape(arc(mx - d * hr * 0.1, my - hr * 0.15, hr * 0.32, hr * 0.22, 20, 160, max(0.0025, hr * 0.12)), '#5a1e14', bevel=0, shadow=0, outline=0)
        elif face == 'gasp':
            cv.shape(ell(mx, my, hr * 0.16, hr * 0.22), '#3a0e0a', bevel=0, shadow=0, outline=0)
    if lit is not None:
        cv.add(lit[0], ell(hx, hy, hr * 1.02) * np.clip(((XN - hx) * lit[1] + (YN - hy) * lit[2]) / hr + 0.2, 0, 1) * lit[3])


def person(cv, x, base, s, body, skin='#c8906a', d=1, arm=0, arm2=0, stride=0.0, lean=0.0, legs=None,
           robe=None, robec=None, hat=None, hatc='#3a2a20', sh=0.25, ol=0.5, slim=1.0, lit=None, gloss=0.2, face=None):
    """Draw a clothed person. robe = height (fraction of s above the feet) where a robe / skirt ends (0 = full length).
    Returns (front hand, body mask, head (x, y, r), back hand)."""
    m, hand, hand2 = fig(x, base, s, d, arm, arm2, stride=stride, lean=lean, slim=slim)
    bv = max(0.004, s * 0.035)
    rb = None
    if robe is not None:
        w = s * 0.13 * slim
        rb = poly([(x - w, base - s * 0.62), (x + w, base - s * 0.62), (x + w * 1.45, base - s * robe), (x - w * 1.45, base - s * robe)])
        m = union(m, rb)
    cv.shape(m, body, bevel=bv, gloss=gloss, shadow=sh, outline=ol, ow=0.007)
    if legs is not None:
        top = base - s * (robe if robe is not None else 0.44)
        cv.shape(m * vmask(top, top + 0.004), legs, bevel=bv * 0.6, gloss=0.1, shadow=0, outline=0)
    if robec is not None and rb is not None:
        cv.shape(rb, robec, bevel=bv, gloss=0.15, shadow=0, outline=0.35, ow=0.005)
    hx, hy, hr = x + d * lean * s * 0.2, base - s * 0.9, s * 0.08
    head(cv, hx, hy, hr, skin, d, hat, hatc, lit, face)
    return hand, m, (hx, hy, hr), hand2


def person(cv, x, base, s, body, skin='#c8906a', d=1, arm=0, arm2=0, stride=0.0, lean=0.0, legs=None, robe=None, robec=None, hat=None,
           hatc='#3a2a20', sh=0.25, ol=0.5, slim=1.0, lit=None, gloss=0.2, face=None):  # noqa: F811  (December 2026: the older one above stays as reference)
    hand, hand2, m = KP.ev_person(cv, x, base, s, body, skin, d, arm, arm2, stride, lean, legs, robe, robec, sh, ol, slim, gloss)
    hx, hy, hr = x + d * lean * s * 0.2, base - s * 0.9, s * 0.08
    head(cv, hx, hy, hr, skin, d, hat, hatc, lit, face)
    return hand, m, (hx, hy, hr), hand2


def hand_blob(cv, x, y, r, skin):
    cv.shape(ell(x, y, r), skin, bevel=r * 0.5, gloss=0.2, shadow=0.1, outline=0.4, ow=0.004)


# ============================================================== stone, clay, wood surfaces
def textured(cv, base_col, scale=8, amt=0.25, octaves=3):
    """A full-canvas colour field with value noise (for walls, cork, rock)."""
    n = noise(cv.rng, scale, octaves)
    return np.clip(full3(base_col) * (1 - amt / 2 + amt * n[..., None]), 0, 1)


def brick_wall(cv, y0, y1, col='#b8864e', mortar='#7a5530', bh=0.045, bw=0.11, a=0.5):
    """Mud-brick coursing over the band y0..y1 (whole picture width)."""
    cv.over(textured(cv, col, 7, 0.22), band(y0, y1, 0.8))
    ls = []
    y = y0
    row = 0
    while y < y1:
        ls.append(((XMIN - 0.1, y), (XMAX + 0.1, y)))
        off = (bw / 2) if row % 2 else 0.0
        x = XMIN - 0.1 + off
        while x < XMAX + 0.1:
            ls.append(((x, y), (x, min(y1, y + bh))))
            x += bw
        y += bh
        row += 1
    m = lines(ls, 0.0035, soft=0.8, caps=False) * band(y0, y1, 0.5)
    cv.mul(m, a * 0.6)
    cv.add('#ffe8c0', shift(m, 0.0, 0.003) * (1 - m) * band(y0, y1) * 0.12)


def wood_planks(cv, mask, col='#6a4226', n=6, vertical=True, x0=0.0, x1=1.0, y0=0.0, y1=1.0, grain=0.35):
    """Fill mask with a planked wood texture."""
    nz = noise(cv.rng, 3, 3)
    if vertical:
        g = np.sin((XN * 90 + nz * 9.0)) * 0.5 + 0.5
    else:
        g = np.sin((YN * 90 + nz * 9.0)) * 0.5 + 0.5
    tex = np.clip(full3(col) * (1 - grain / 2 + grain * g[..., None]), 0, 1)
    cv.over(tex, mask)
    ls = []
    for i in range(1, n):
        if vertical:
            x = x0 + (x1 - x0) * i / n
            ls.append(((x, y0), (x, y1)))
        else:
            y = y0 + (y1 - y0) * i / n
            ls.append(((x0, y), (x1, y)))
    if ls:
        cv.mul(lines(ls, 0.004, caps=False) * mask, 0.5)


# ============================================================== 1. Makapansgat Pebble (World)
def pebble(cv, cx, cy, rx, ry, look=0.0, brows=0.3):
    """The Makapansgat cobble: lumpy rust-red jasperite with two deep eye pits and a small pursed mouth.
    look shifts the face sideways (fraction of rx) so that it can look at a neighbour."""
    blob = union(ell(cx, cy, rx, ry),
                 ell(cx - rx * 0.2, cy - ry * 0.16, rx * 0.84, ry * 0.88),
                 ell(cx + rx * 0.18, cy + ry * 0.1, rx * 0.88, ry * 0.86))
    col = rgrad(cx - rx * 0.45, cy - ry * 0.55, max(rx, ry) * 2.1, '#d98250', '#5e2010')
    n = noise(cv.rng, 2.5 / max(rx, 0.04), 3)
    col = np.clip(col * (0.84 + 0.3 * n[..., None]), 0, 1)
    k = rx / 0.3
    cv.shape(blob, col, bevel=min(rx, ry) * 0.6, depth=1.3, gloss=0.32, shadow=0.5, sh_off=(0.018 * k, 0.028 * k), sh_blur=0.03 * k)
    n2 = noise(cv.rng, 3.0 / max(rx, 0.04), 2)
    cv.over('#7c2a14', blob * np.clip((n2 - 0.6) * 4, 0, 1) * 0.45)
    es = []
    for _ in range(26):
        a = cv.rng.random() * 6.283
        r = cv.rng.random() ** 0.6 * 0.85
        es.append((cx + math.cos(a) * rx * r, cy + math.sin(a) * ry * r, rx * 0.018, rx * 0.018))
    cv.over('#e8c49a', ells(es, soft=1.0) * blob * 0.5)
    fx = cx + look * rx
    eyes = [(fx - rx * 0.30, cy - ry * 0.15, rx * 0.155, ry * 0.2), (fx + rx * 0.27, cy - ry * 0.19, rx * 0.145, ry * 0.19)]
    em = ells(eyes)
    cv.shape(em, '#4a160a', bevel=rx * 0.12, depth=-1.5, gloss=0.0, shadow=0, outline=0.4, ow=0.006 * k)
    cv.mul(ells([(x + rx * 0.02, y + ry * 0.03, a * 0.55, b * 0.55) for (x, y, a, b) in eyes], soft=2.0), 0.6)
    if brows:
        bm = lines([[(x - a * 0.9, y - b * 1.25), (x, y - b * 1.6), (x + a * 0.9, y - b * 1.3)] for (x, y, a, b) in eyes], 0.012 * k)
        cv.mul(bm * blob, brows)
        cv.add('#ffd0a0', shift(bm, 0.003 * k, 0.004 * k) * (1 - bm) * blob * brows * 0.6)
    mx, my = fx + rx * 0.0, cy + ry * 0.42
    cv.over('#e0a070', ell(mx + rx * 0.03, my + ry * 0.05, rx * 0.17, ry * 0.12, soft=2.0) * 0.35)
    cv.shape(ell(mx, my, rx * 0.095, ry * 0.085), '#3a1006', bevel=rx * 0.05, depth=-1.3, shadow=0, outline=0.35, ow=0.005 * k)
    cv.add('#fff4e0', ell(cx - rx * 0.42, cy - ry * 0.56, rx * 0.2, ry * 0.1, soft=3.0) * 0.45)
    return blob


def hominin(cv, x, base, s, d=1, fur='#5a3822', skin='#a87452', lit='#ffc070'):
    """A small hairy australopithecine squatting on its heels, leaning forward with great seriousness (facing d)."""
    f = lambda dx: x + d * dx * s
    furd = darken(fur, 0.3)
    # far leg and far arm (behind the body)
    far = union(lines([[(f(-0.05), base - s * 0.18), (f(0.13), base - s * 0.34), (f(0.11), base - s * 0.03)]], s * 0.11),
                ell(f(0.15), base - s * 0.025, s * 0.075, s * 0.026),
                lines([[(f(0.04), base - s * 0.5), (f(0.14), base - s * 0.34), (f(0.3), base - s * 0.22)]], s * 0.065),
                ell(f(0.31), base - s * 0.215, s * 0.035, s * 0.028))
    cv.shape(far, furd, bevel=s * 0.03, gloss=0.1, shadow=0.3, outline=0.5, ow=0.006)
    # body: hunched torso leaning forward, low hips
    torso = union(ribbon(bez((f(-0.1), base - s * 0.14), (f(-0.08), base - s * 0.44), (f(0.13), base - s * 0.55), 16), s * 0.26, s * 0.2),
                  ell(f(-0.04), base - s * 0.3, s * 0.16, s * 0.17),
                  ell(f(0.06), base - s * 0.48, s * 0.13, s * 0.09))
    leg = union(lines([[(f(-0.06), base - s * 0.16), (f(0.19), base - s * 0.31), (f(0.17), base - s * 0.03)]], s * 0.125),
                ell(f(0.21), base - s * 0.025, s * 0.08, s * 0.028))
    body = union(torso, leg)
    cv.shape(body, fur, bevel=s * 0.06, gloss=0.12, shadow=0.35, outline=0.55, ow=0.007)
    # fur strokes
    ls = []
    for i in range(46):
        px = f(-0.18 + 0.38 * cv.rng.random())
        py = base - s * (0.08 + 0.48 * cv.rng.random())
        ls.append(((px, py), (px - d * s * 0.015, py + s * 0.035)))
    cv.mul(lines(ls, max(0.002, s * 0.008)) * body, 0.35)
    # head: small cranium, heavy brow, jutting muzzle
    hx, hy = f(0.25), base - s * 0.58
    crn = union(ell(hx - d * s * 0.025, hy - s * 0.03, s * 0.09, s * 0.085), ell(f(0.14), base - s * 0.55, s * 0.07, s * 0.06))
    cv.shape(crn, fur, bevel=s * 0.04, gloss=0.15, shadow=0.2, outline=0.55, ow=0.006)
    face = union(ell(hx + d * s * 0.04, hy + s * 0.012, s * 0.068, s * 0.066), ell(hx + d * s * 0.085, hy + s * 0.04, s * 0.068, s * 0.05))
    cv.shape(face, skin, bevel=s * 0.03, gloss=0.25, shadow=0, outline=0.5, ow=0.005)
    cv.shape(ell(hx + d * s * 0.055, hy - s * 0.032, s * 0.07, s * 0.022), darken(skin, 0.35), bevel=s * 0.012, gloss=0.2, shadow=0, outline=0.4, ow=0.004)
    ex, ey = hx + d * s * 0.07, hy - s * 0.006
    cv.shape(ell(ex, ey, s * 0.017, s * 0.014), '#160c08', bevel=0, shadow=0, outline=0)
    cv.add('#ffffff', ell(ex + d * s * 0.006, ey - s * 0.004, s * 0.005, soft=1.0) * 0.9)
    cv.shape(ell(hx + d * s * 0.142, hy + s * 0.022, s * 0.012, s * 0.009), darken(skin, 0.5), bevel=0, shadow=0, outline=0)
    cv.shape(line([(hx + d * s * 0.09, hy + s * 0.066), (hx + d * s * 0.135, hy + s * 0.06)], s * 0.009), darken(skin, 0.55), bevel=0, shadow=0, outline=0)
    cv.shape(ell(hx - d * s * 0.04, hy + s * 0.005, s * 0.022, s * 0.03), darken(skin, 0.1), bevel=s * 0.008, shadow=0, outline=0.4, ow=0.004)
    # near arm: long, the knuckles resting on the stone in front
    arm = union(lines([[(f(0.1), base - s * 0.5), (f(0.21), base - s * 0.36), (f(0.36), base - s * 0.27)]], s * 0.075),
                ell(f(0.375), base - s * 0.268, s * 0.042, s * 0.032))
    cv.shape(arm, fur, bevel=s * 0.03, gloss=0.15, shadow=0.25, outline=0.55, ow=0.006)
    cv.shape(ell(f(0.385), base - s * 0.262, s * 0.03, s * 0.022), skin, bevel=s * 0.01, gloss=0.2, shadow=0, outline=0.35, ow=0.004)
    allm = union(far, body, crn, face, arm)
    if lit:
        rim(cv, allm, lit, -d * 0.3, -1.0, 0.7, 0.007)
    return allm


def acacia(cv, x, base, s, leaf='#6a6a30', trunk='#4a3420'):
    """An umbrella thorn tree (kit_scenery.acacia)."""
    KS.acacia(cv, x, base, s, leaf, trunk, half=0.42, top=0.62, thick=0.10)


def _makapansgat_splash(cv):
    # outside: golden late-afternoon savanna seen through the cave mouth
    cv.fill(vgrad('#e8a84e', '#fde8b2', 0.0, 0.5))
    d = np.sqrt((XN - 0.86) ** 2 + (YN - 0.36) ** 2)
    cv.add('#fff0c0', np.clip(1 - d / 0.5, 0, 1) ** 2 * 0.8)
    cv.over('#fffbe8', ell(0.86, 0.36, 0.035, soft=2.0))
    K.hills(cv, 0.455, '#b98c62', amp=0.025, seed_scale=3, soft=2.0)
    cv.over('#f6d79a', np.clip(1 - np.abs(YN - 0.46) / 0.03, 0, 1) * 0.5)
    cv.over(textured(cv, '#d9a84c', 18, 0.25) * vgrad('#ffffff', '#b8b8b8', 0.47, 0.64), band(0.47, 1.1, 1.0))
    for (x, b, s) in ((0.2, 0.52, 0.2), (0.33, 0.5, 0.11), (0.72, 0.53, 0.24), (0.58, 0.49, 0.09)):
        acacia(cv, x, b, s, leaf='#7a7036', trunk='#5a3e22')
    gm = union(ell(0.47, 0.475, 0.022, 0.012), line([(0.485, 0.47), (0.5, 0.43)], 0.007), ell(0.503, 0.428, 0.008, 0.005),
               lines([[(0.457, 0.48), (0.455, 0.505)], [(0.465, 0.48), (0.466, 0.505)], [(0.478, 0.48), (0.48, 0.505)], [(0.486, 0.478), (0.489, 0.505)]], 0.004))
    cv.shape(gm, '#8a5a28', bevel=0.002, shadow=0, outline=0.35, ow=0.003)
    # the cave: dim dolomite all round the bright mouth
    mouth = poly([(-0.02, 0.66), (-0.04, 0.46), (0.03, 0.29), (0.14, 0.17), (0.3, 0.1), (0.5, 0.075), (0.68, 0.1), (0.85, 0.18),
                  (0.96, 0.31), (1.03, 0.47), (1.02, 0.66)], soft=3.0)
    stal = polys([[(x - w, 0.05), (x + w, 0.05), (x + 0.004, 0.05 + h)] for (x, w, h) in
                  ((0.24, 0.03, 0.12), (0.37, 0.02, 0.07), (0.52, 0.035, 0.1), (0.64, 0.018, 0.06), (0.8, 0.03, 0.13), (0.12, 0.025, 0.1))], soft=1.5)
    rock = np.clip(sub(band(-0.2, 1.2), mouth) + stal, 0, 1)
    rc = textured(cv, '#5a3c28', 6, 0.45) * vgrad('#d8d8d8', '#ffffff', 0.0, 0.6)
    cv.shape(rock, rc, bevel=0.05, depth=1.1, gloss=0.08, shadow=0, outline=0.5)
    cv.add('#ffb860', np.clip(blur(mouth, 0.06) * 1.6, 0, 1) * rock * 0.45)
    cv.mul(rock * np.clip(np.abs(XN - 0.5) / 0.8, 0, 1), 0.5)
    # dusty cave floor with a pool of light
    fl = poly([(XMIN - 0.1, 0.64), (0.0, 0.63), (0.3, 0.615), (0.6, 0.615), (0.9, 0.63), (XMAX + 0.1, 0.64), (XMAX + 0.1, 1.1), (XMIN - 0.1, 1.1)], soft=1.5)
    cv.over(textured(cv, '#9a6c40', 14, 0.3) * vgrad('#ffffff', '#8a8a8a', 0.62, 1.0), fl)
    cv.add('#ffd898', ell(0.58, 0.76, 0.5, 0.17, soft=30.0) * fl * 0.55)
    cv.mul(fl * np.clip((np.abs(XN - 0.55) - 0.45) / 0.4, 0, 1), 0.6)
    beam = poly([(0.15, 0.62), (0.9, 0.62), (1.1, 1.05), (0.0, 1.05)], soft=20.0)
    cv.add('#ffe0a0', beam * 0.12)
    cv.shape(ells([(-0.12, 0.9, 0.03, 0.016), (0.08, 0.95, 0.022, 0.012), (1.08, 0.88, 0.035, 0.018), (1.16, 0.96, 0.02, 0.012), (0.95, 0.97, 0.018, 0.01)]),
             '#7a5a40', bevel=0.01, gloss=0.2, shadow=0.35)
    thin(cv, lines([[(-0.2, 0.8), (-0.05, 0.77), (0.02, 0.74)], [(-0.1, 0.785), (-0.08, 0.75)]], 0.008), '#6a4a2c')
    # the flat-topped boulder in the light, the pebble on it
    slab = union(ell(0.735, 0.76, 0.2, 0.075), rrect(0.54, 0.7, 0.93, 0.79, 0.05), ell(0.735, 0.71, 0.19, 0.03))
    cv.shape(slab, textured(cv, '#a8845e', 10, 0.3), bevel=0.03, gloss=0.15, shadow=0.45)
    top_ = ell(0.735, 0.71, 0.18, 0.026)
    cv.add('#ffe2a8', top_ * 0.4)
    cv.mul(slab * vmask(0.73, 0.84), 0.35)
    pebble(cv, 0.675, 0.648, 0.072, 0.061, look=-0.38, brows=0.25)
    cv.add('#ffe8b8', ell(0.675, 0.64, 0.12, 0.09, soft=10.0) * 0.18)
    hominin(cv, 0.405, 0.885, 0.46, d=1)
    sparkles(cv, 70, 0.05, 0.12, 1.0, 0.7, '#ffe6b0', 0.0015, 0.004, a=0.8, glow=0.4)


def hz_makapansgat_pebble():
    cv = Canvas(40101)
    if WIDE:
        _makapansgat_splash(cv)
        return fin(cv, 'gold', 'gold')
    # a dim cave, a warm pool of light, pale cave dust
    cv.fill(rgrad(0.58, 0.5, 0.82, '#b8783e', '#1e0f08', 0.9))
    cv.img = np.clip(cv.img * (0.85 + 0.3 * noise(cv.rng, 7, 3)[..., None]), 0, 1)
    cv.add('#ffd8a0', blur(poly([(0.7, -0.05), (0.98, -0.05), (0.78, 0.9), (0.42, 0.9)]), 0.05) * 0.16)
    fl = poly([(-0.05, 0.69), (0.3, 0.67), (0.7, 0.67), (1.05, 0.69), (1.05, 1.05), (-0.05, 1.05)], soft=3.0)
    cv.over(textured(cv, '#d8c29a', 16, 0.32) * vgrad('#ffffff', '#7a6a58', 0.67, 1.0), fl)
    cv.add('#ffe0b0', ell(0.55, 0.82, 0.42, 0.13, soft=20.0) * fl * 0.4)
    cv.shape(ells([(0.17, 0.8, 0.035, 0.016), (0.84, 0.86, 0.028, 0.013)]), '#8a6a4a', bevel=0.01, gloss=0.3, shadow=0.3)
    pebble(cv, 0.55, 0.555, 0.31, 0.265)
    sparkles(cv, 14, 0.35, 0.05, 0.95, 0.3, '#ffe6b0', 0.003, 0.006, a=0.7, glow=0.3)
    return fin(cv, 'gold', 'gold')


ICONS['hz_makapansgat_pebble'] = hz_makapansgat_pebble


# ============================================================== 2. Phaistos Disc (World)
def clipped(cv, mask, fn):
    """Run fn() (which draws on cv) and keep its result only inside mask."""
    old = cv.img.copy()
    fn()
    m = np.clip(mask, 0, 1)[..., None]
    cv.img = old * (1 - m) + cv.img * m


# stamped signs in unit coordinates (height ~1, "up" = -y): ('L', pts, w) stroke, ('C', x, y, r) dot, ('P', pts) solid,
# ('R', x, y, r, w) ring
GLYPHS = {
    'man': [('C', 0.0, -0.34, 0.12), ('L', [(0.0, -0.22), (0.03, 0.08)], 0.12), ('L', [(0.03, 0.06), (-0.17, 0.42)], 0.1),
            ('L', [(0.03, 0.06), (0.22, 0.4)], 0.1), ('L', [(-0.01, -0.14), (0.22, 0.04)], 0.08), ('L', [(-0.01, -0.14), (-0.2, 0.0)], 0.08)],
    'crest': [('P', [(-0.2, 0.0), (-0.16, -0.16), (0.06, -0.22), (0.22, -0.08), (0.26, 0.1), (0.14, 0.3), (-0.12, 0.3), (-0.22, 0.16)]),
              ('L', [(-0.15, -0.16), (-0.3, -0.42)], 0.07), ('L', [(-0.05, -0.21), (-0.11, -0.48)], 0.07), ('L', [(0.06, -0.22), (0.08, -0.5)], 0.07),
              ('L', [(0.16, -0.15), (0.27, -0.42)], 0.07)],
    'fish': [('P', [(-0.36, 0.0), (-0.2, -0.15), (0.05, -0.17), (0.24, -0.05), (0.24, 0.05), (0.05, 0.17), (-0.2, 0.15)]),
             ('P', [(0.18, 0.0), (0.42, -0.2), (0.36, 0.0), (0.42, 0.2)])],
    'ship': [('P', [(-0.44, -0.04), (-0.3, 0.17), (0.32, 0.17), (0.46, -0.08), (0.3, 0.05), (-0.3, 0.05)]), ('L', [(0.0, 0.07), (0.0, -0.42)], 0.08),
             ('L', [(0.0, -0.4), (-0.26, 0.02)], 0.05), ('L', [(0.0, -0.4), (0.27, 0.02)], 0.05)],
    'rosette': [('R', 0.0, 0.0, 0.28, 0.08), ('C', 0.0, 0.0, 0.08), ('C', 0.0, -0.18, 0.045), ('C', 0.17, 0.06, 0.045), ('C', -0.17, 0.06, 0.045),
                ('C', 0.1, 0.15, 0.045), ('C', -0.1, 0.15, 0.045)],
    'shield': [('R', 0.0, 0.0, 0.3, 0.09), ('C', 0.0, 0.0, 0.06), ('C', 0.13, -0.08, 0.05), ('C', -0.13, -0.08, 0.05), ('C', 0.0, 0.15, 0.05)],
    'plant': [('L', [(0.0, 0.42), (0.0, -0.36)], 0.08), ('P', [(0.0, -0.05), (-0.3, -0.22), (-0.06, -0.14)]), ('P', [(0.0, -0.05), (0.3, -0.22), (0.06, -0.14)]),
              ('P', [(0.0, 0.18), (-0.28, 0.02), (-0.05, 0.1)]), ('P', [(0.0, 0.18), (0.28, 0.02), (0.05, 0.1)])],
    'hide': [('P', [(-0.26, -0.36), (-0.06, -0.26), (0.06, -0.26), (0.26, -0.36), (0.18, -0.04), (0.28, 0.34), (0.06, 0.26), (-0.06, 0.26),
                    (-0.28, 0.34), (-0.18, -0.04)])],
    'bow': [('L', [(-0.3, 0.3), (-0.22, -0.05), (0.0, -0.3), (0.22, -0.05), (0.3, 0.3)], 0.08), ('L', [(-0.3, 0.3), (0.3, 0.3)], 0.04)],
    'bird': [('P', [(-0.4, -0.02), (-0.12, -0.12), (0.18, -0.1), (0.36, -0.22), (0.3, -0.04), (0.12, 0.1), (-0.2, 0.1)]),
             ('P', [(-0.08, -0.08), (0.02, -0.38), (0.12, -0.1)]), ('C', 0.3, -0.2, 0.06)],
    'comb': [('L', [(-0.3, -0.12), (0.3, -0.12)], 0.1), ('L', [(-0.24, -0.1), (-0.24, 0.3)], 0.06), ('L', [(-0.08, -0.1), (-0.08, 0.3)], 0.06),
             ('L', [(0.08, -0.1), (0.08, 0.3)], 0.06), ('L', [(0.24, -0.1), (0.24, 0.3)], 0.06)],
}
GLYPH_ORDER = ['crest', 'man', 'ship', 'fish', 'rosette', 'plant', 'crest', 'hide', 'bird', 'shield', 'man', 'bow', 'comb', 'fish']


def glyph_mask(insts, soft=0.6):
    """insts: (name, cx, cy, size, ang_deg) -> one mask with all the signs."""
    im, d = _P._new()
    for (name, gx, gy, s, ang) in insts:
        a = math.radians(ang)
        ca, sa = math.cos(a), math.sin(a)
        T = lambda u, v: (_P._px(gx + s * (u * ca + v * sa)), (gy + s * (-u * sa + v * ca)) * U)
        for it in GLYPHS[name]:
            if it[0] == 'L':
                P = [T(u, v) for (u, v) in it[1]]
                ww = max(1, int(round(it[2] * s * U)))
                d.line(P, fill=255, width=ww, joint='curve')
                r = it[2] * s * U / 2
                for (x, y) in (P[0], P[-1]):
                    d.ellipse([x - r, y - r, x + r, y + r], fill=255)
            elif it[0] == 'C':
                x, y = T(it[1], it[2])
                r = it[3] * s * U
                d.ellipse([x - r, y - r, x + r, y + r], fill=255)
            elif it[0] == 'R':
                x, y = T(it[1], it[2])
                r = it[3] * s * U
                d.ellipse([x - r, y - r, x + r, y + r], outline=255, width=max(1, int(round(it[4] * s * U))))
            else:
                d.polygon([T(u, v) for (u, v) in it[1]], fill=255)
    return _P._arr(im, soft)


def phaistos(cv, cx, cy, r, seed=0, turns=2.3, clay='#dfa886', dim=0.0, shadow=0.45, stamp=0.55):
    """The clay disc seen face-on: an incised spiral from the rim to the centre, split into compartments, full of
    stamped signs (bigger towards the rim)."""
    rng = np.random.default_rng(seed)
    disc = union(ell(cx, cy, r, r * 0.975), ell(cx + r * 0.02, cy + r * 0.01, r * 0.98, r))
    base = rgrad(cx - r * 0.35, cy - r * 0.4, r * 1.9, lighten(clay, 0.2), darken(clay, 0.3))
    n = noise(cv.rng, 3.0 / r, 3)
    base = np.clip(base * (0.88 + 0.22 * n[..., None]), 0, 1)
    cv.shape(disc, base, bevel=r * 0.14, depth=1.2, gloss=0.18, shadow=shadow, sh_off=(0.03 * r / 0.37, 0.04 * r / 0.37), sh_blur=0.03 * r / 0.37)
    cv.over('#a8683e', disc * np.clip((noise(cv.rng, 2.2 / r, 2) - 0.6) * 3.0, 0, 1) * 0.35)
    r_rim, r_in = r * 0.9, r * 0.13
    T = turns
    rho = lambda t: r_rim * (r_in / r_rim) ** (max(t, 0.0) / T)
    phi0 = -0.6
    P = lambda t, rr: (cx + rr * math.cos(phi0 + 2 * math.pi * t), cy + rr * math.sin(phi0 + 2 * math.pi * t))
    spiral = [P(t, rho(t)) for t in np.linspace(0, T, int(T * 90))]
    groove = [spiral]
    rim_c = [P(t, r_rim) for t in np.linspace(0, 1, 120)]
    groove.append(rim_c)
    insts = []
    t = -0.92
    k = 0
    cnt = 0
    while t < T - 1.0:
        outer = min(r_rim, rho(t)) if t >= 0 else r_rim
        inner = rho(t + 1)
        w = outer - inner
        rc = (outer + inner) / 2
        if w > r * 0.07:
            gs = w * 0.74
            phi = phi0 + 2 * math.pi * t
            gx, gy = cx + rc * math.cos(phi), cy + rc * math.sin(phi)
            ang = math.degrees(math.atan2(-math.cos(phi), -math.sin(phi)))
            insts.append((GLYPH_ORDER[k % len(GLYPH_ORDER)], gx, gy, gs, ang))
            k += 1
            cnt += 1
            step = w * 1.0
            if cnt >= 2 + int(rng.random() * 2.2):
                cnt = 0
                tb = t + (step * 0.55) / (2 * math.pi * rc)
                pb = phi0 + 2 * math.pi * tb
                ob, ib = (min(r_rim, rho(tb)) if tb >= 0 else r_rim), rho(tb + 1)
                groove.append([(cx + ib * math.cos(pb), cy + ib * math.sin(pb)), (cx + ob * math.cos(pb), cy + ob * math.sin(pb))])
                step *= 1.15
        else:
            step = r * 0.05
        t += step / (2 * math.pi * max(rc, 1e-3))
    gw = max(0.0025, r * 0.022)
    gm = lines(groove, gw)
    cv.mul(gm * disc, 0.5)
    cv.add('#fff0d8', sub(shift(gm, gw * 0.5, gw * 0.6), gm) * disc * 0.35)
    sm = glyph_mask(insts)
    cv.shape(sm * disc, darken(clay, stamp), bevel=max(0.002, r * 0.012), depth=-1.3, gloss=0.0, shadow=0, outline=0.3, ow=max(0.003, r * 0.01))
    cv.add('#ffe8c8', sub(shift(sm, r * 0.008, r * 0.01), sm) * disc * 0.35)
    cv.shape(ell(cx, cy, r_in * 0.55), darken(clay, 0.4), bevel=r * 0.02, depth=-1.2, shadow=0, outline=0.3)
    if dim:
        cv.mul(disc, dim)
    return disc


def sheet(cv, cx, cy, w, h, ang, paper, ink, rng, nl=5, amp=0.006, pin='#d0302a', slant=0.0, draw=None):
    """A pinned note: a rotated paper rectangle covered in scribbles (no letters). Returns the pin position."""
    pts = tf([(-0.5 * w, -0.5 * h), (0.5 * w, -0.5 * h), (0.5 * w, 0.5 * h), (-0.5 * w, 0.5 * h)], cx, cy, 1.0, ang)
    pm = poly(pts)
    cv.shape(pm, paper, bevel=0.004, gloss=0.1, shadow=0.35, outline=0.3, ow=0.004, sh_off=(0.006, 0.01), sh_blur=0.01)
    ls = []
    for i in range(nl):
        y = -0.5 * h + h * (0.22 + 0.66 * i / max(1, nl - 1))
        x1 = 0.5 * w * (0.75 - 0.4 * rng.random() * (i == nl - 1))
        ls.append(tf(scribble(rng, -0.38 * w, y, x1, amp, slant=slant), cx, cy, 1.0, ang))
    if draw == 'circle':
        ls.append(tf([(0.22 * w * math.cos(a), 0.15 * h + 0.18 * h * math.sin(a)) for a in np.linspace(0, 6.4, 30)], cx, cy, 1.0, ang))
    cv.over(ink, lines(ls, max(0.0018, amp * 0.42)) * pm * 0.85)
    px, py = tf([(0.0, -0.4 * h)], cx, cy, 1.0, ang)[0]
    cv.shape(ell(px, py, 0.009), pin, bevel=0.005, gloss=0.7, shadow=0.4, outline=0.4, ow=0.003)
    return (px, py)


def magnifier(cv, x, y, r, ang=-40, handle='#3a2416'):
    a = math.radians(ang)
    hx, hy = x + math.cos(a) * r * 1.0, y - math.sin(a) * r * 1.0
    ex, ey = x + math.cos(a) * r * 2.4, y - math.sin(a) * r * 2.4
    cv.shape(line([(hx, hy), (ex, ey)], r * 0.32), handle, bevel=r * 0.1, gloss=0.4, shadow=0.35)
    cv.shape(ring(x, y, r, r, r * 0.16), '#d8b860', bevel=r * 0.06, gloss=0.6, shadow=0.35)
    cv.add('#cfe6ff', ell(x, y, r * 0.92) * 0.12)
    cv.add('#ffffff', ell(x - r * 0.35, y - r * 0.35, r * 0.25, r * 0.15, soft=2.0) * 0.5)


def coffee_cup(cv, x, base, s, col='#f2efe8'):
    cv.shape(ell(x, base, s * 0.85, s * 0.2), lighten(col, 0.1), bevel=s * 0.08, gloss=0.4, shadow=0.35)
    cv.shape(ring(x + s * 0.48, base - s * 0.48, s * 0.17, s * 0.2, s * 0.08), col, bevel=s * 0.03, gloss=0.4, shadow=0.2)
    body = union(rect(x - s * 0.45, base - s * 0.8, x + s * 0.45, base - s * 0.12), ell(x, base - s * 0.12, s * 0.45, s * 0.1))
    cv.shape(body, col, bevel=s * 0.1, gloss=0.5, shadow=0.3)
    cv.shape(ell(x, base - s * 0.8, s * 0.45, s * 0.11), '#e6e0d4', bevel=s * 0.02, shadow=0, outline=0.35)
    cv.shape(ell(x, base - s * 0.79, s * 0.37, s * 0.08), '#2a170c', bevel=s * 0.02, depth=-1, shadow=0, outline=0)
    cv.add('#7a5030', ring(x, base - s * 0.79, s * 0.3, s * 0.06, s * 0.03) * 0.5)


def chair(cv, x, base, s, col='#5a3420', d=1):
    """A plain wooden chair seen from the front, a little turned: four legs, seat, slatted back."""
    dk = darken(col, 0.25)
    cv.shape(rects([(x - s * 0.17, base - s * 0.5, x - s * 0.13, base - s * 0.03), (x + s * 0.13, base - s * 0.5, x + s * 0.17, base - s * 0.03)]), dk, bevel=s * 0.01, gloss=0.3, shadow=0.3)
    back = union(rects([(x - s * 0.2, base - s * 1.05, x - s * 0.16, base - s * 0.5), (x + s * 0.16, base - s * 1.05, x + s * 0.2, base - s * 0.5)]),
                 rect(x - s * 0.21, base - s * 1.08, x + s * 0.21, base - s * 0.97), rect(x - s * 0.2, base - s * 0.78, x + s * 0.2, base - s * 0.74),
                 rects([(x + u * s - s * 0.015, base - s * 0.97, x + u * s + s * 0.015, base - s * 0.78) for u in (-0.08, 0.0, 0.08)]))
    cv.shape(back, col, bevel=s * 0.015, gloss=0.4, shadow=0.35)
    seat = poly([(x - s * 0.25, base - s * 0.46), (x + s * 0.25, base - s * 0.46), (x + s * 0.21, base - s * 0.55), (x - s * 0.21, base - s * 0.55)])
    cv.shape(union(seat, rect(x - s * 0.25, base - s * 0.47, x + s * 0.25, base - s * 0.42)), lighten(col, 0.12), bevel=s * 0.015, gloss=0.4, shadow=0.35)
    cv.shape(rects([(x - s * 0.24, base - s * 0.43, x - s * 0.19, base), (x + s * 0.19, base - s * 0.43, x + s * 0.24, base)]), col, bevel=s * 0.012, gloss=0.4, shadow=0.35)


def crumple(cv, x, y, r, col='#ece6d6'):
    m = union(ell(x, y, r, r * 0.85), ell(x + r * 0.4, y - r * 0.3, r * 0.6), ell(x - r * 0.45, y + r * 0.1, r * 0.55))
    cv.shape(m, col, bevel=r * 0.5, gloss=0.2, shadow=0.35)
    cv.mul(lines([[(x - r * 0.6, y - r * 0.2), (x, y + r * 0.1), (x + r * 0.5, y - r * 0.4)], [(x - r * 0.2, y + r * 0.6), (x + r * 0.1, y)]], r * 0.12) * m, 0.35)


def _phaistos_splash(cv):
    # a museum gallery at night, deep blue
    cv.fill(vgrad('#0a1230', '#1a2850', 0.0, 0.78))
    cv.img = np.clip(cv.img * (0.9 + 0.15 * noise(cv.rng, 5, 3)[..., None]), 0, 1)
    cv.over(vgrad('#1c2236', '#070a14', 0.78, 1.0), band(0.78, 1.1, 1.0))
    cv.mul(lines([((x, 0.78), (0.5 + (x - 0.5) * 2.4, 1.05)) for x in np.arange(-0.6, 1.7, 0.1)], 0.003) * band(0.78, 1.1), 0.4)
    cv.add('#ffc870', ell(0.5, 0.86, 0.5, 0.12, soft=40.0) * 0.3)
    # the cork board of guesses, left
    bx0, by0, bx1, by1 = -0.22, 0.1, 0.22, 0.62
    cv.shape(rect(bx0 - 0.02, by0 - 0.02, bx1 + 0.02, by1 + 0.02), '#4a2c18', bevel=0.015, gloss=0.3, shadow=0.5)
    cork = textured(cv, '#b0804a', 40, 0.45)
    cv.shape(rect(bx0, by0, bx1, by1), cork, bevel=0.008, depth=-0.8, gloss=0.0, shadow=0, outline=0.3)
    rng = np.random.default_rng(402)
    notes = [(-0.15, 0.2, 0.1, 0.12, 6, '#f4f0e2', '#20306a'), (-0.02, 0.18, 0.09, 0.1, -8, '#f6e27a', '#3a3a3a'),
             (0.12, 0.21, 0.1, 0.12, 4, '#dfe8f6', '#8a1a1a'), (-0.17, 0.4, 0.09, 0.11, -5, '#f4d0d8', '#1a5a2a'),
             (-0.03, 0.38, 0.11, 0.13, 7, '#f4f0e2', '#5a3a1a'), (0.13, 0.42, 0.09, 0.12, -10, '#e8f4d0', '#20306a'),
             (-0.12, 0.55, 0.1, 0.07, 3, '#f6e27a', '#8a1a1a'), (0.06, 0.56, 0.12, 0.07, -3, '#f4f0e2', '#3a3a3a')]
    pins = []
    for i, (x, y, w, h, a, p, ink) in enumerate(notes):
        pins.append(sheet(cv, x, y, w, h, a, p, ink, rng, nl=5 if h > 0.09 else 3, amp=0.005 + 0.003 * (i % 3), slant=(i % 3) - 1,
                          draw='circle' if i in (1, 4) else None, pin=['#d0302a', '#2a6ad0', '#e0b020'][i % 3]))
    links = [(0, 1), (1, 4), (4, 2), (0, 3), (3, 4), (4, 7), (5, 2), (6, 4), (6, 7), (5, 7)]
    st = lines([sag(pins[a][0], pins[a][1], pins[b][0], pins[b][1], 0.012) for (a, b) in links], 0.0035)
    cv.shape(st, '#d42a20', bevel=0, shadow=0.25, outline=0.25, ow=0.002, sh_off=(0.003, 0.005))
    for (x, y) in pins:
        cv.shape(ell(x, y, 0.009), '#d0302a', bevel=0.005, gloss=0.7, shadow=0, outline=0.4, ow=0.003)
    # a framed map of Crete above the desk, Phaistos pinned
    cv.shape(rect(0.84, 0.12, 1.18, 0.38), '#5a3a1e', bevel=0.01, gloss=0.4, shadow=0.5)
    cv.shape(rect(0.86, 0.14, 1.16, 0.36), '#d8c8a0', bevel=0.004, depth=-0.6, gloss=0.1, shadow=0, outline=0.4)
    cv.over('#8ab0c0', rect(0.86, 0.14, 1.16, 0.36) * 0.35)
    crete = poly([(0.88, 0.25), (0.9, 0.22), (0.94, 0.23), (0.97, 0.21), (1.01, 0.22), (1.04, 0.2), (1.08, 0.22), (1.12, 0.21), (1.145, 0.23),
                  (1.13, 0.26), (1.09, 0.27), (1.05, 0.29), (1.0, 0.28), (0.96, 0.3), (0.92, 0.28), (0.89, 0.28)])
    cv.shape(crete, '#c8b080', bevel=0.004, gloss=0.2, shadow=0.15, outline=0.5, ow=0.003)
    cv.shape(ell(1.0, 0.27, 0.008), '#d0302a', bevel=0.004, gloss=0.7, shadow=0.3, outline=0.4, ow=0.002)
    cv.over('#8a2a20', lines([[(1.0, 0.27), (1.03, 0.32), (1.08, 0.33)]], 0.002) * 0.7)
    # the showcase on its pedestal
    cv.shape(rect(0.3, 0.72, 0.7, 1.08), vgrad('#3a2a20', '#120c08', 0.72, 1.0), bevel=0.015, gloss=0.3, shadow=0.5)
    cv.shape(rect(0.28, 0.705, 0.72, 0.74), '#b08a40', bevel=0.008, gloss=0.6, shadow=0.3)
    case = rect(0.32, 0.12, 0.68, 0.71)
    cv.over('#16244a', case * 0.6)
    cv.add(vgrad('#000000', '#ffb85a', 0.15, 0.71), case * 0.6)
    mirror = rrect(0.4, 0.17, 0.64, 0.64, 0.02)
    cv.shape(sub(rrect(0.39, 0.16, 0.65, 0.65, 0.025), mirror), '#9a8a5a', bevel=0.006, gloss=0.5, shadow=0.3)
    cv.over(vgrad('#26304a', '#4a4a50', 0.17, 0.64), mirror)
    clipped(cv, mirror, lambda: phaistos(cv, 0.575, 0.41, 0.135, seed=7, turns=2.0, clay='#c49a78', dim=0.4, shadow=0.0))
    cv.add('#ffffff', poly([(0.42, 0.18), (0.47, 0.18), (0.42, 0.3)]) * mirror * 0.08)
    # the disc on a brass stand, lit from below
    cv.shape(union(rect(0.488, 0.6, 0.512, 0.69), rect(0.44, 0.68, 0.56, 0.705)), '#c8a050', bevel=0.006, gloss=0.6, shadow=0.4)
    cv.shape(lines([[(0.43, 0.6), (0.45, 0.63), (0.55, 0.63), (0.57, 0.6)]], 0.012), '#c8a050', bevel=0.004, gloss=0.6, shadow=0.3)
    phaistos(cv, 0.5, 0.43, 0.175, seed=3, turns=2.2)
    cv.add('#ffcc80', ell(0.5, 0.56, 0.2, 0.14, soft=20.0) * 0.22)
    cv.glow(rect(0.36, 0.69, 0.64, 0.705), '#ffd080', 0.03, 0.6)
    # glass: bright edges and two reflections
    cv.shape(sub(case, rect(0.326, 0.126, 0.674, 0.704)), '#c8d8f0', bevel=0.002, gloss=0.6, shadow=0, outline=0.3)
    cv.add('#d8e8ff', poly([(0.6, 0.12), (0.64, 0.12), (0.4, 0.71), (0.36, 0.71)], soft=3.0) * case * 0.08)
    cv.add('#d8e8ff', poly([(0.66, 0.12), (0.675, 0.12), (0.47, 0.71), (0.455, 0.71)], soft=2.0) * case * 0.06)
    # the desk of the despairing scholar, right, and his empty chair
    chair(cv, 0.99, 0.97, 0.33, '#6a3e22')
    cv.shape(rect(0.76, 0.58, 1.34, 0.625), '#6a4428', bevel=0.01, gloss=0.4, shadow=0.5)
    cv.shape(rects([(0.78, 0.625, 0.81, 0.98), (1.27, 0.625, 1.3, 0.98)]), '#4a2c18', bevel=0.008, gloss=0.3, shadow=0.4)
    for (x, a, pc) in ((0.86, -6, '#f2ecdc'), (1.04, 4, '#ece6d2')):
        pts = tf([(-0.08, 0.0), (0.0, 0.012), (0.08, 0.0), (0.08, 0.04), (0.0, 0.052), (-0.08, 0.04)], x, 0.545, 1.0, a)
        cv.shape(poly(pts), pc, bevel=0.004, gloss=0.1, shadow=0.35, outline=0.35)
        ls = []
        for j in range(3):
            y0 = 0.555 + j * 0.011 - 0.545
            ls.append(tf(scribble(rng, -0.07, y0, -0.01, 0.003), x, 0.545, 1.0, a))
            ls.append(tf(scribble(rng, 0.01, y0, 0.07, 0.003), x, 0.545, 1.0, a))
        cv.over('#30307a', lines(ls, 0.0018) * 0.8)
    magnifier(cv, 0.96, 0.54, 0.035, ang=-20)
    magnifier(cv, 1.16, 0.555, 0.026, ang=-150)
    coffee_cup(cv, 1.24, 0.585, 0.055)
    crumple(cv, 1.12, 0.57, 0.014)
    for (x, y, r) in ((0.74, 0.93, 0.018), (0.88, 0.97, 0.014), (0.26, 0.95, 0.016), (-0.05, 0.9, 0.015), (1.18, 0.97, 0.016), (1.1, 0.9, 0.013)):
        crumple(cv, x, y, r)
    # a pile of reference books on the floor, left
    for i, (c, w) in enumerate((('#6a2a2a', 0.2), ('#2a4a6a', 0.18), ('#5a5a2a', 0.21), ('#3a2a4a', 0.17))):
        y = 0.96 - i * 0.03
        cv.shape(rect(0.06 - w / 2 + 0.01 * (i % 2), y - 0.028, 0.06 + w / 2 + 0.01 * (i % 2), y), c, bevel=0.008, gloss=0.3, shadow=0.35)
        cv.over('#e8dcc0', rect(0.06 + w / 2 - 0.006 + 0.01 * (i % 2), y - 0.024, 0.06 + w / 2 + 0.008 + 0.01 * (i % 2), y - 0.004) * 0.9)
    cv.add('#ffd080', ell(0.5, 0.45, 0.3, 0.38, soft=40.0) * 0.12)


def hz_phaistos_disc():
    cv = Canvas(40102)
    if WIDE:
        _phaistos_splash(cv)
        return fin(cv, 'gold', 'gold')
    cv.fill(rgrad(0.56, 0.58, 0.78, '#3a3456', '#070b1c', 1.0))
    cv.add('#ffc070', ell(0.58, 0.62, 0.42, 0.4, soft=40.0) * 0.4)
    phaistos(cv, 0.545, 0.535, 0.375, seed=3, turns=2.1)
    return fin(cv, 'gold', 'gold')


ICONS['hz_phaistos_disc'] = hz_phaistos_disc


# ============================================================== 3. Ennigaldi-Nanna's Museum (World)
def L2(cx, cy, s, d):
    """Local (u forward, v down) unit coordinates -> picture, for profile drawings facing d."""
    return lambda u, v: (cx + d * u * s, cy + v * s)


def king_head(cv, cx, cy, s, d=-1, stone='#2c2c34'):
    """Broken black-stone head of a bearded Mesopotamian king, seen from the front: brimmed royal cap, inlaid
    shell-and-lapis eyes, a long squared beard of curl rows, one corner of the beard broken away."""
    P = lambda u, v: (cx + u * s, cy + v * s)
    hi = lighten(stone, 0.22)
    # beard first (it frames the face), broken at its lower right corner
    beard = poly([P(-0.2, -0.06), P(-0.235, 0.12), P(-0.25, 0.44), P(0.05, 0.44), P(0.1, 0.4), P(0.13, 0.44), P(0.17, 0.37),
                  P(0.24, 0.33), P(0.235, 0.12), P(0.2, -0.06)])
    cv.shape(beard, rgrad(cx - s * 0.12, cy, s * 0.6, '#555562', stone), bevel=s * 0.06, depth=1.2, gloss=0.5, shadow=0.5)
    ps = []
    for j, v in enumerate(np.arange(0.12, 0.45, 0.07)):
        for u in np.arange(-0.24 + 0.03 * (j % 2), 0.25, 0.06):
            ps.append([P(u + 0.03 * math.cos(math.radians(a)), v + 0.035 * math.sin(math.radians(a))) for a in range(0, 181, 20)])
    cm = lines(ps, s * 0.012, caps=False) * beard
    cv.mul(cm, 0.6)
    cv.add('#d0d0e8', sub(shift(cm, -s * 0.006, -s * 0.008), cm) * beard * 0.45)
    brk = poly([P(0.05, 0.44), P(0.1, 0.4), P(0.13, 0.44), P(0.17, 0.37), P(0.24, 0.33), P(0.235, 0.3), P(0.16, 0.34), P(0.12, 0.37), P(0.08, 0.36)])
    cv.over(textured(cv, '#77777e', 40.0, 0.5), brk * 0.9)
    # ears and face
    for sg in (-1, 1):
        cv.shape(ell(*P(sg * 0.215, -0.1), s * 0.045, s * 0.075), lighten(stone, 0.1), bevel=s * 0.02, gloss=0.5, shadow=0.3)
        cv.mul(ring(*P(sg * 0.215, -0.1), s * 0.022, s * 0.042, s * 0.012), 0.5)
    face = ell(*P(0.0, -0.11), s * 0.19, s * 0.175)
    cv.shape(face, rgrad(cx - s * 0.08, cy - s * 0.2, s * 0.35, '#62626e', stone), bevel=s * 0.07, depth=1.3, gloss=0.55, shadow=0.25)
    # brows, inlaid eyes, nose
    for sg in (-1, 1):
        cv.shape(ribbon([P(sg * 0.15, -0.155), P(sg * 0.09, -0.19), P(sg * 0.02, -0.175)], s * 0.03, s * 0.02), hi, bevel=s * 0.01, gloss=0.6, shadow=0.15, outline=0.4, ow=0.004)
        ex, ey = P(sg * 0.085, -0.12)
        cv.shape(poly([P(sg * 0.145, -0.118), P(sg * 0.085, -0.152), P(sg * 0.03, -0.122), P(sg * 0.085, -0.094)]), '#efe8d8', bevel=s * 0.008,
                 gloss=0.4, shadow=0, outline=0.6, ow=0.004)
        cv.shape(ell(ex, ey, s * 0.026), '#2a56c8', bevel=s * 0.01, gloss=0.8, shadow=0, outline=0.4, ow=0.003)
        cv.shape(ell(ex, ey, s * 0.011), '#06060c', bevel=0, shadow=0, outline=0)
    cv.shape(poly([P(-0.022, -0.13), P(0.022, -0.13), P(0.05, -0.01), P(0.0, 0.01), P(-0.05, -0.01)]), '#55555f', bevel=s * 0.02, gloss=0.6, shadow=0.25, outline=0.35, ow=0.004)
    # moustache and lips
    cv.shape(ribbon([P(-0.15, 0.06), P(-0.08, 0.02), P(0.0, 0.03), P(0.08, 0.02), P(0.15, 0.06)], s * 0.045, s * 0.03), hi, bevel=s * 0.015, gloss=0.5,
             shadow=0.3, outline=0.45, ow=0.004)
    cv.shape(ell(*P(0.0, 0.075), s * 0.04, s * 0.016), '#141418', bevel=0, shadow=0, outline=0)
    # the brimmed cap, chipped
    dome = ell(*P(0.0, -0.33), s * 0.25, s * 0.15) * band(-1, cy - s * 0.27)
    cv.shape(dome, rgrad(cx - s * 0.1, cy - s * 0.45, s * 0.4, '#60606c', stone), bevel=s * 0.06, gloss=0.5, shadow=0.3)
    brim = rrect(cx - s * 0.3, cy - s * 0.32, cx + s * 0.3, cy - s * 0.21, s * 0.05)
    cv.shape(brim, rgrad(cx - s * 0.1, cy - s * 0.3, s * 0.4, '#6a6a76', stone), bevel=s * 0.04, gloss=0.55, shadow=0.3)
    cv.mul(ells([(cx + u * s, cy - s * 0.265, s * 0.019, s * 0.022) for u in np.arange(-0.26, 0.27, 0.052)]) * brim, 0.45)
    chip = poly([P(0.12, -0.5), P(0.3, -0.42), P(0.31, -0.3), P(0.24, -0.33), P(0.2, -0.4)])
    cv.over(textured(cv, '#7a7a82', 40.0, 0.5), chip * union(dome, brim) * 0.95)
    cv.mul(line([P(-0.1, -0.45), P(-0.06, -0.38), P(-0.09, -0.31)], s * 0.008) * dome, 0.6)
    return union(beard, face, dome, brim)


def _lo(p, q):
    return (min(p[0], q[0]), min(p[1], q[1]), max(p[0], q[0]), max(p[1], q[1]))


def clay_drum(cv, x, base, w, h, clay='#c8955a', marks=True):
    """A small barrel-shaped clay drum covered in rows of wedge marks: the first museum label."""
    pts_l, pts_r = [], []
    for t in np.linspace(0, 1, 15):
        y = base - h * t
        hw = w / 2 * (0.8 + 0.2 * math.sin(math.pi * t))
        pts_l.append((x - hw, y)); pts_r.append((x + hw, y))
    body = union(poly(pts_l + pts_r[::-1]), ell(x, base, w * 0.4, w * 0.09))
    cv.shape(body, hgrad(lighten(clay, 0.2), darken(clay, 0.35), x - w / 2, x + w / 2), bevel=w * 0.18, gloss=0.25, shadow=0.45, grad=0.1)
    cv.shape(ell(x, base - h, w * 0.4, w * 0.11), lighten(clay, 0.12), bevel=w * 0.05, gloss=0.2, shadow=0, outline=0.4, ow=0.004)
    if marks:
        ps = []
        rows = max(3, int(h / (w * 0.16)))
        for j in range(rows):
            y = base - h * (0.16 + 0.7 * j / max(1, rows - 1))
            for i in range(6):
                u = -0.75 + 1.5 * (i + 0.5 * (j % 2)) / 6
                if abs(u) > 0.8:
                    continue
                hw = w / 2 * 0.95 * math.sin(math.acos(max(-1, min(1, u * 0.95))))
                mx = x + w / 2 * 0.86 * math.sin(u * 1.2)
                k = w * 0.07 * (1 - 0.5 * abs(u))
                ps.append([(mx - k, y - k * 0.7), (mx + k * 0.3, y - k * 0.7), (mx - k * 0.35, y + k * 0.1)])
                ps.append([(mx - k * 0.1, y - k * 0.2), (mx + k * 0.9, y - k * 0.25), (mx + k * 0.9, y - k * 0.05), (mx - k * 0.1, y)])
        mm = polys(ps, soft=0.4) * body
        cv.mul(mm, 0.6)
        cv.add('#ffe8c0', sub(shift(mm, w * 0.012, w * 0.014), mm) * body * 0.35)
    return body


def kudurru(cv, x, base, w, h, stone='#b8b0a0'):
    """Rounded boundary stone carved with a snake and divine symbols."""
    m = union(rect(x - w / 2, base - h + w / 2, x + w / 2, base), ell(x, base - h + w / 2, w / 2, w / 2))
    cv.shape(m, rgrad(x - w * 0.3, base - h * 0.8, h * 1.2, lighten(stone, 0.15), darken(stone, 0.3)), bevel=w * 0.2, gloss=0.25, shadow=0.45)
    snake = [(x + w * 0.38 * math.sin(t * 2.2) - w * 0.05, base - h * 0.05 - (h * 0.62) * t) for t in np.linspace(0, 1, 30)]
    sn = line(snake, w * 0.09)
    cv.shape(sn * m, darken(stone, 0.12), bevel=w * 0.03, gloss=0.3, shadow=0.25, outline=0.4, ow=0.003)
    hx, hy = snake[-1]
    cv.shape(ell(hx + w * 0.02, hy - w * 0.04, w * 0.08, w * 0.06), darken(stone, 0.12), bevel=w * 0.02, gloss=0.3, shadow=0.2, outline=0.4, ow=0.003)
    cy = base - h + w * 0.42
    cv.shape(sub(ell(x - w * 0.22, cy, w * 0.12), ell(x - w * 0.17, cy - w * 0.04, w * 0.11)), darken(stone, 0.15), bevel=w * 0.02, depth=-1, shadow=0, outline=0.3, ow=0.003)
    cv.shape(star(x + w * 0.2, cy, w * 0.12, 8, 0.45), darken(stone, 0.15), bevel=w * 0.015, depth=-1, shadow=0, outline=0.3, ow=0.003)
    cv.shape(ell(x, cy - w * 0.22, w * 0.08), darken(stone, 0.15), bevel=w * 0.02, depth=-1, shadow=0, outline=0.3, ow=0.003)
    cv.mul(lines([[(x - w * 0.42, base - h * 0.38), (x + w * 0.42, base - h * 0.38)], [(x - w * 0.42, base - h * 0.22), (x + w * 0.42, base - h * 0.22)]], w * 0.02) * m, 0.4)
    return m


def seated_statue_lower(cv, x, base, w, stone='#2c2c34'):
    """The lower half of a black stone statue of a seated king (side view, facing right): a plain stool, the long
    robe over the knees and shins, bare feet side by side on a footboard, broken off at the waist."""
    h = w * 1.05
    col = rgrad(x - w * 0.3, base - h, w * 1.4, '#6a6a78', stone)
    cv.shape(rect(x - w * 0.5, base - h * 0.62, x - w * 0.1, base), '#6a5a4a', bevel=w * 0.04, gloss=0.2, shadow=0.45)
    cv.mul(lines([[(x - w * 0.46, base - h * 0.3), (x - w * 0.14, base - h * 0.3)]], w * 0.02), 0.4)
    cv.shape(rect(x + w * 0.02, base - h * 0.07, x + w * 0.58, base), '#6a5a4a', bevel=w * 0.03, gloss=0.2, shadow=0.35)
    stump = poly([(x - w * 0.44, base - h * 0.6), (x - w * 0.44, base - h * 0.9), (x - w * 0.36, base - h * 0.97), (x - w * 0.28, base - h * 0.9),
                  (x - w * 0.18, base - h * 0.96), (x - w * 0.1, base - h * 0.88), (x - w * 0.02, base - h * 0.6)])
    lap = rrect(x - w * 0.44, base - h * 0.74, x + w * 0.44, base - h * 0.54, w * 0.08)
    shin = rrect(x + w * 0.2, base - h * 0.66, x + w * 0.44, base - h * 0.08, w * 0.04)
    feet = union(ell(x + w * 0.42, base - h * 0.09, w * 0.15, w * 0.055), ell(x + w * 0.36, base - h * 0.09, w * 0.13, w * 0.05))
    body = union(stump, lap, shin, feet)
    cv.shape(body, col, bevel=w * 0.08, gloss=0.6, shadow=0.45)
    cv.mul(lines([[(x + w * 0.25 + k * w * 0.05, base - h * 0.58), (x + w * 0.26 + k * w * 0.05, base - h * 0.14)] for k in range(4)], w * 0.012) * shin, 0.45)
    cv.mul(lines([[(x - w * 0.4, base - h * 0.6 + k * h * 0.06), (x + w * 0.4, base - h * 0.62 + k * h * 0.06)] for k in range(2)], w * 0.012) * lap, 0.35)
    cv.over(textured(cv, '#8a8a92', 40.0, 0.5), poly([(x - w * 0.44, base - h * 0.9), (x - w * 0.36, base - h * 0.97), (x - w * 0.28, base - h * 0.9),
                                                     (x - w * 0.18, base - h * 0.96), (x - w * 0.1, base - h * 0.88), (x - w * 0.06, base - h * 0.83),
                                                     (x - w * 0.44, base - h * 0.84)]) * 0.95)
    cv.shape(union(ell(x + w * 0.08, base - h * 0.76, w * 0.11, w * 0.05), ell(x + w * 0.2, base - h * 0.75, w * 0.08, w * 0.045)), lighten(stone, 0.25),
             bevel=w * 0.03, gloss=0.6, shadow=0.25)


def clay_cone(cv, x, base, h, clay='#c4905a'):
    """A clay foundation cone standing point-down in a little stand, its round flat head up."""
    cv.shape(rect(x - h * 0.22, base - h * 0.12, x + h * 0.22, base), '#8a6a48', bevel=h * 0.04, gloss=0.2, shadow=0.4)
    body = poly([(x - h * 0.17, base - h * 0.86), (x + h * 0.17, base - h * 0.86), (x + h * 0.03, base - h * 0.1), (x - h * 0.03, base - h * 0.1)])
    cv.shape(body, hgrad(lighten(clay, 0.2), darken(clay, 0.3), x - h * 0.17, x + h * 0.17), bevel=h * 0.05, gloss=0.25, shadow=0.35)
    cv.mul(lines([[(x - h * 0.13 + k * h * 0.01, base - h * (0.75 - 0.12 * k)), (x + h * 0.13 - k * h * 0.02, base - h * (0.75 - 0.12 * k))] for k in range(5)],
                 h * 0.02, caps=False) * body, 0.5)
    cv.shape(ell(x, base - h * 0.88, h * 0.28, h * 0.09), lighten(clay, 0.1), bevel=h * 0.04, gloss=0.3, shadow=0.3)
    cv.shape(ell(x, base - h * 0.9, h * 0.22, h * 0.06), lighten(clay, 0.2), bevel=h * 0.02, gloss=0.2, shadow=0, outline=0.3)


def babylon_frieze(cv, y0, y1, blue='#2a4aa0'):
    """Glazed lapis-blue brick band with yellow-white rosettes."""
    cv.shape(band(y0, y1), vgrad(lighten(blue, 0.15), darken(blue, 0.2), y0, y1), bevel=0.006, gloss=0.4, shadow=0.3, outline=0.4)
    cv.over('#f0e6c0', union(band(y0 + 0.004, y0 + 0.009), band(y1 - 0.009, y1 - 0.004)) * 0.85)
    h = y1 - y0
    rs = []
    x = XMIN - 0.05
    while x < XMAX + 0.05:
        rs.append(x)
        x += h * 1.6
    cy = (y0 + y1) / 2
    rm = union(*[star(rx, cy, h * 0.3, 8, 0.6) for rx in rs]) if len(rs) < 60 else Z()
    cv.shape(rm, '#f0d070', bevel=0.003, gloss=0.4, shadow=0, outline=0.4, ow=0.003)
    cv.shape(ells([(rx, cy, h * 0.1, h * 0.1) for rx in rs]), '#d06a2a', bevel=0.002, shadow=0, outline=0.3, ow=0.002)


def _ennigaldi_splash(cv):
    brick_wall(cv, -0.05, 0.72, '#b8864e', '#7a5530', bh=0.04, bw=0.1)
    cv.mul(vmask(0.25, -0.05), 0.35)
    babylon_frieze(cv, 0.2, 0.26)
    # high windows and slanting sunbeams
    wins = (-0.02, 0.42, 0.86)
    for wx in wins:
        cv.shape(rect(wx - 0.035, 0.06, wx + 0.035, 0.15), vgrad('#bfe0ff', '#fff2cc', 0.06, 0.15), bevel=0.006, depth=-1, gloss=0.1, shadow=0, outline=0.6)
    for wx in wins:
        beam = poly([(wx - 0.035, 0.1), (wx + 0.035, 0.1), (wx + 0.33, 0.97), (wx + 0.18, 0.97)], soft=8.0)
        cv.add('#ffe2a0', beam * 0.2)
    # floor
    cv.over(textured(cv, '#c8a070', 16, 0.25) * vgrad('#ffffff', '#9a9a9a', 0.72, 1.0), band(0.72, 1.1, 1.0))
    for wx in wins:
        cv.add('#fff0c0', ell(wx + 0.26, 0.93, 0.1, 0.03, soft=10.0) * 0.5)
    # the doorway to a sunny courtyard (right)
    cv.shape(sub(rect(1.0, 0.18, 1.24, 0.73), rect(1.03, 0.22, 1.21, 0.73)), '#9a6a3a', bevel=0.01, gloss=0.2, shadow=0.4)
    cv.over(vgrad('#fff4d0', '#f0c890', 0.22, 0.73), rect(1.03, 0.22, 1.21, 0.73))
    cv.shape(rect(1.08, 0.36, 1.21, 0.73), '#e0b070', bevel=0.004, gloss=0.1, shadow=0, outline=0.3)
    cv.add('#fff0c0', poly([(1.03, 0.73), (1.21, 0.73), (1.25, 0.98), (0.92, 0.98)], soft=10.0) * 0.35)
    # the long low bench with its exhibits
    bench_top = rect(-0.3, 0.585, 0.98, 0.625)
    cv.shape(rect(-0.3, 0.6, 0.98, 0.73), '#a8784a', bevel=0.012, gloss=0.15, shadow=0.45)
    cv.shape(bench_top, '#d0a470', bevel=0.006, gloss=0.2, shadow=0, outline=0.4)
    kudurru(cv, -0.1, 0.6, 0.12, 0.34)
    seated_statue_lower(cv, 0.25, 0.6, 0.22)
    cv.shape(rect(0.62, 0.53, 0.8, 0.6), '#8a6a48', bevel=0.008, gloss=0.2, shadow=0.4)
    king_head(cv, 0.71, 0.4, 0.26)
    clay_cone(cv, 0.91, 0.6, 0.13)
    for (x, sc) in ((-0.1, 1.0), (0.235, 1.0), (0.6, 1.0), (0.84, 0.9)):
        clay_drum(cv, x, 0.625, 0.05 * sc, 0.055 * sc)
    # the princess-curator straightening a label with great care
    px, pb, s = 0.455, 0.94, 0.42
    hand, m, hh, hand2 = person(cv, px, pb, s, '#e6dcc2', skin='#b07850', d=-1, arm=(125, 60), arm2=(115, 55), lean=1.0, robe=0.0,
                                hat='band', hatc='#1a120c', face='dot')
    fr = lines([[(px - s * 0.2, pb - s * k), (px + s * 0.22, pb - s * k)] for k in (0.05, 0.22, 0.4)], s * 0.025, caps=False)
    cv.over('#2a4aa0', fr * m * 0.9)
    cv.mul(lines([[(px - s * 0.2 + i * s * 0.02, pb - s * k), (px - s * 0.2 + i * s * 0.02, pb - s * (k - 0.035))] for k in (0.05, 0.22, 0.4) for i in range(22)], s * 0.006, caps=False) * m, 0.3)
    for hp in (hand, hand2):
        if hp is not None:
            hand_blob(cv, hp[0], hp[1], 0.012, '#b07850')
    # a bored visitor in the doorway, reading a label that stands in front of nothing at all
    clay_drum(cv, 1.0, 0.9, 0.045, 0.05)
    hand, m, hh, _ = person(cv, 1.13, 0.9, 0.36, '#8a5a3a', skin='#a87050', d=-1, arm=(50, 175), arm2=(30, 110), lean=0.5, robe=0.05,
                            hat='skullcap', hatc='#5a3a22', face='bored')
    sparkles(cv, 50, -0.1, 0.12, 1.2, 0.9, '#fff0c0', 0.0015, 0.0035, a=0.7, glow=0.3)


def hz_ennigaldi_nannas_museum():
    cv = Canvas(40103)
    if WIDE:
        _ennigaldi_splash(cv)
        return fin(cv, 'gold', 'gold')
    brick_wall(cv, -0.05, 0.76, '#b8864e', '#7a5530', bh=0.06, bw=0.15)
    babylon_frieze(cv, 0.3, 0.38)
    cv.add('#ffe0a0', poly([(0.62, -0.05), (0.92, -0.05), (0.62, 1.0), (0.3, 1.0)], soft=10.0) * 0.22)
    cv.over(textured(cv, '#c8a070', 16, 0.25) * vgrad('#ffffff', '#8a8a8a', 0.76, 1.0), band(0.76, 1.1, 1.0))
    cv.shape(rect(0.36, 0.76, 0.97, 0.84), '#9a7048', bevel=0.012, gloss=0.2, shadow=0.45)
    cv.shape(rect(0.36, 0.75, 0.97, 0.775), '#c89a68', bevel=0.006, gloss=0.2, shadow=0, outline=0.4)
    king_head(cv, 0.645, 0.45, 0.66)
    clay_drum(cv, 0.25, 0.9, 0.22, 0.25)
    return fin(cv, 'gold', 'gold')


ICONS['hz_ennigaldi_nannas_museum'] = hz_ennigaldi_nannas_museum


# ============================================================== 4. Hero's Automaton Theatre (World)
BRONZE = '#c08a3e'


def wheel(cv, x, y, r, rim_c=BRONZE, spoke='#7a4a26', dark=0.0):
    sp = lines([[(x, y), (x + r * 0.9 * math.cos(math.radians(a)), y + r * 0.9 * math.sin(math.radians(a)))] for a in range(15, 360, 60)], r * 0.12)
    cv.shape(sp, spoke, bevel=r * 0.04, gloss=0.3, shadow=0.2, outline=0.45, ow=0.004)
    cv.shape(ring(x, y, r * 0.9, r * 0.9, r * 0.2), rim_c, bevel=r * 0.08, gloss=0.6, shadow=0.35)
    cv.shape(ell(x, y, r * 0.2), lighten(rim_c, 0.15), bevel=r * 0.08, gloss=0.7, shadow=0.2)
    if dark:
        cv.mul(ell(x, y, r * 1.02), dark)


def dancer(cv, x, base, s, col=BRONZE, d=1, phase=0):
    """A tiny bronze bacchante whirling with a drum or cymbals."""
    arm = (150, 120) if phase % 2 == 0 else 160
    arm2 = (130, 170) if phase % 2 == 0 else (60, 120)
    m, h1, h2 = fig(x, base, s, d, arm=arm, arm2=arm2, stride=0.15, slim=0.9)
    skirt = poly([(x - s * 0.12, base - s * 0.5), (x + s * 0.12, base - s * 0.5), (x + s * 0.3 * d, base - s * 0.12), (x - s * 0.2 * d, base - s * 0.08)])
    m = union(m, skirt)
    cv.shape(m, col, bevel=max(0.003, s * 0.05), gloss=0.7, shadow=0.3, outline=0.5, ow=0.004)
    if h1 is not None:
        cv.shape(ell(h1[0], h1[1], s * 0.08, s * 0.06), lighten(col, 0.25), bevel=s * 0.03, gloss=0.8, shadow=0.1, outline=0.4, ow=0.003)
    if h2 is not None:
        cv.shape(ell(h2[0], h2[1], s * 0.07), '#e8c070', bevel=s * 0.03, gloss=0.8, shadow=0.1, outline=0.4, ow=0.003)
    return m


def hero_cart(cv, cx, base, s, wide=False, lit='#ffb050'):
    """Hero's self-moving theatre: a four-wheeled wooden cart with a little columned temple, Dionysus with his cup,
    a flame on an altar in front, cords running down to a spool on the axle."""
    wr = 0.12 * s
    # far wheels (behind)
    for sg in (-1, 1):
        wheel(cv, cx + sg * 0.3 * s + 0.05 * s, base - wr - 0.03 * s, wr, dark=0.45)
    # axle with the cord spool, cords running up into the box
    ay = base - wr
    cv.shape(rect(cx - 0.32 * s, ay - 0.012 * s, cx + 0.32 * s, ay + 0.012 * s), '#5a3a20', bevel=0.004, gloss=0.3, shadow=0.2)
    cv.shape(rrect(cx - 0.07 * s, ay - 0.035 * s, cx + 0.07 * s, ay + 0.035 * s, 0.01 * s), '#d8c49a', bevel=0.01 * s, gloss=0.3, shadow=0.2)
    cv.mul(lines([[(cx - 0.065 * s + k * 0.016 * s, ay - 0.034 * s), (cx - 0.06 * s + k * 0.016 * s, ay + 0.034 * s)] for k in range(9)], 0.003 * s, caps=False), 0.4)
    cords = lines([[(cx - 0.04 * s, ay - 0.03 * s), (cx - 0.1 * s, base - 0.27 * s)], [(cx + 0.03 * s, ay - 0.03 * s), (cx + 0.12 * s, base - 0.27 * s)]], 0.007 * s)
    cv.shape(cords, '#efe2c0', bevel=0, shadow=0.15, outline=0.35, ow=0.003)
    # the box
    box = rect(cx - 0.42 * s, base - 0.4 * s, cx + 0.42 * s, base - 0.2 * s)
    wood = textured(cv, '#8a4a26', 30, 0.18)
    cv.shape(box, wood, bevel=0.025 * s, gloss=0.55, shadow=0.45)
    for (y0, y1) in ((base - 0.4 * s, base - 0.37 * s), (base - 0.23 * s, base - 0.2 * s)):
        cv.shape(rect(cx - 0.43 * s, y0, cx + 0.43 * s, y1), BRONZE, bevel=0.01 * s, gloss=0.7, shadow=0.2)
    meander = []
    for i in range(10):
        x0 = cx - 0.38 * s + i * 0.077 * s
        meander.append([(x0, base - 0.25 * s), (x0, base - 0.34 * s), (x0 + 0.05 * s, base - 0.34 * s), (x0 + 0.05 * s, base - 0.29 * s), (x0 + 0.025 * s, base - 0.29 * s)])
    cv.shape(lines(meander, 0.008 * s, caps=False), '#e0b860', bevel=0.003, gloss=0.6, shadow=0.15, outline=0.3, ow=0.003)
    # near wheels
    for sg in (-1, 1):
        wheel(cv, cx + sg * 0.3 * s, base - wr, wr)
    # the temple
    tb = base - 0.4 * s
    cv.shape(rect(cx - 0.31 * s, tb - 0.045 * s, cx + 0.31 * s, tb + 0.005), '#e8dcc0', bevel=0.012 * s, gloss=0.3, shadow=0.35)
    top = tb - 0.38 * s
    cv.shape(rect(cx - 0.27 * s, top, cx + 0.27 * s, tb - 0.04 * s), '#2a1408', bevel=0.004, shadow=0, outline=0.4)
    cv.add(lit, ell(cx, tb - 0.15 * s, 0.2 * s, 0.2 * s, soft=8.0) * rect(cx - 0.27 * s, top, cx + 0.27 * s, tb - 0.04 * s) * 0.4)
    # Dionysus with his cup
    fs = 0.3 * s
    fx, fb = cx, tb - 0.045 * s
    sm = X.figure(fx, fb, fs, arm='out')
    cv.shape(sm, rgrad(fx - 0.05 * s, fb - fs, fs, '#ffe6a0', '#b07a2a'), bevel=fs * 0.06, gloss=0.8, shadow=0.3, outline=0.5, ow=0.004)
    hx, hy = fx + fs * 0.42, fb - fs * 0.74
    cup = union(ell(hx + fs * 0.02, hy - fs * 0.06, fs * 0.13, fs * 0.04), rect(hx + fs * 0.0, hy - fs * 0.05, hx + fs * 0.04, hy + fs * 0.03))
    cv.shape(cup, '#ffd070', bevel=fs * 0.02, gloss=0.8, shadow=0.2, outline=0.5, ow=0.003)
    if wide:
        wine = line(bez((hx + fs * 0.13, hy - fs * 0.07), (hx + fs * 0.3, hy - fs * 0.02), (hx + fs * 0.32, tb - 0.05 * s), 16), fs * 0.03)
        cv.shape(wine, '#8a1424', bevel=0.002, gloss=0.6, shadow=0.1, outline=0.3, ow=0.002)
    cv.shape(ell(fx, fb - fs * 0.99, fs * 0.1, fs * 0.04), '#5a8a2a', bevel=fs * 0.02, gloss=0.4, shadow=0, outline=0.4, ow=0.003)
    cols_x = (-0.24, -0.12, 0.12, 0.24)
    colm = rects([(cx + u * s - 0.028 * s, top + 0.03 * s, cx + u * s + 0.028 * s, tb - 0.045 * s) for u in cols_x])
    cv.shape(colm, hgrad('#fff8e8', '#c8b898', cx - 0.3 * s, cx + 0.3 * s), bevel=0.02 * s, depth=1.3, gloss=0.4, shadow=0.3)
    cv.mul(lines([[(cx + u * s + k * 0.014 * s, top + 0.04 * s), (cx + u * s + k * 0.014 * s, tb - 0.05 * s)] for u in cols_x for k in (-1, 0, 1)], 0.003 * s, caps=False) * colm, 0.25)
    cv.shape(rect(cx - 0.3 * s, top - 0.03 * s, cx + 0.3 * s, top + 0.035 * s), '#efe4c8', bevel=0.012 * s, gloss=0.3, shadow=0.3)
    ped = poly([(cx - 0.34 * s, top - 0.025 * s), (cx, top - 0.17 * s), (cx + 0.34 * s, top - 0.025 * s)])
    cv.shape(ped, '#f4ead2', bevel=0.02 * s, gloss=0.3, shadow=0.3)
    cv.shape(poly([(cx - 0.24 * s, top - 0.04 * s), (cx, top - 0.13 * s), (cx + 0.24 * s, top - 0.04 * s)]), '#b84a2a', bevel=0.006 * s, depth=-1, gloss=0.1, shadow=0, outline=0.3)
    for (ax, ay2) in ((cx - 0.34 * s, top - 0.03 * s), (cx + 0.34 * s, top - 0.03 * s), (cx, top - 0.17 * s)):
        cv.shape(ell(ax, ay2 - 0.02 * s, 0.025 * s), '#e8b850', bevel=0.01 * s, gloss=0.8, shadow=0.2)
    # the altar and its little flame, at the front edge of the cart
    cv.shape(rect(cx - 0.05 * s, tb - 0.02 * s, cx + 0.05 * s, tb + 0.045 * s), '#efe2c8', bevel=0.01 * s, gloss=0.3, shadow=0.35)
    cv.shape(rect(cx - 0.06 * s, tb - 0.03 * s, cx + 0.06 * s, tb - 0.012 * s), '#d8c8a8', bevel=0.005 * s, gloss=0.3, shadow=0.2)
    K.flame(cv, cx, tb - 0.025 * s, (0.16 if wide else 0.13) * s)
    return box


def recliner(cv, x, y, s, body, skin, d=1, couch='#6a3a1e', cloth='#c8a050', arm_up=True, face='smile', hat='hair', hatc='#2a1a10'):
    """A banquet guest reclining on a couch, propped on one elbow, head toward d. (x, y) = hips on the mattress."""
    # couch
    cv.shape(lines([[(x - d * 0.55 * s, y + 0.06 * s), (x - d * 0.55 * s, y + 0.3 * s)], [(x + d * 0.32 * s, y + 0.06 * s), (x + d * 0.32 * s, y + 0.3 * s)]], 0.035 * s),
             couch, bevel=0.01 * s, gloss=0.4, shadow=0.35)
    cv.shape(rrect(min(x - d * 0.62 * s, x + d * 0.38 * s), y - 0.0 * s, max(x - d * 0.62 * s, x + d * 0.38 * s), y + 0.08 * s, 0.03 * s), couch, bevel=0.015 * s, gloss=0.4, shadow=0.4)
    cv.shape(rrect(min(x - d * 0.6 * s, x + d * 0.36 * s), y - 0.05 * s, max(x - d * 0.6 * s, x + d * 0.36 * s), y + 0.02 * s, 0.03 * s), '#e8dcc0', bevel=0.02 * s, gloss=0.2, shadow=0.2)
    cv.shape(ell(x + d * 0.26 * s, y - 0.09 * s, 0.1 * s, 0.07 * s), '#a83a2a', bevel=0.03 * s, gloss=0.3, shadow=0.25)
    # legs under a draped cloth, torso propped on the elbow
    legs = ribbon([(x, y - 0.06 * s), (x - d * 0.25 * s, y - 0.07 * s), (x - d * 0.52 * s, y - 0.06 * s)], 0.13 * s, 0.08 * s)
    torso = ribbon([(x, y - 0.06 * s), (x + d * 0.08 * s, y - 0.2 * s), (x + d * 0.12 * s, y - 0.33 * s)], 0.17 * s, 0.15 * s)
    prop = lines([[(x + d * 0.14 * s, y - 0.3 * s), (x + d * 0.24 * s, y - 0.12 * s)]], 0.055 * s)
    cv.shape(union(torso, prop), body, bevel=0.02 * s, gloss=0.25, shadow=0.3, outline=0.5, ow=0.005)
    cv.shape(legs, cloth, bevel=0.03 * s, gloss=0.2, shadow=0.3, outline=0.5, ow=0.005)
    hx, hy = x + d * 0.15 * s, y - 0.44 * s
    if arm_up:
        a = lines([[(x + d * 0.1 * s, y - 0.31 * s), (x + d * 0.2 * s, y - 0.48 * s), (x + d * 0.3 * s, y - 0.6 * s)]], 0.05 * s)
        cv.shape(a, body, bevel=0.015 * s, gloss=0.25, shadow=0.25, outline=0.5, ow=0.004)
        hand_blob(cv, x + d * 0.31 * s, y - 0.62 * s, 0.025 * s, skin)
    head(cv, hx, hy, 0.075 * s, skin, d, hat=hat, hatc=hatc, face=face)


def _hero_splash(cv):
    # a banquet hall in Alexandria: Pompeian red walls, lotus columns, oil lamps
    cv.fill(vgrad('#3a1a14', '#7a2a1e', 0.0, 0.62))
    cv.img = np.clip(cv.img * (0.85 + 0.25 * noise(cv.rng, 6, 3)[..., None]), 0, 1)
    cv.over('#c89a50', band(0.1, 0.125))
    cv.over('#1a2a3a', band(0.13, 0.19) * 0.85)
    mz = []
    for i in range(40):
        x0 = XMIN + i * 0.05
        mz.append([(x0, 0.18), (x0, 0.14), (x0 + 0.035, 0.14), (x0 + 0.035, 0.17), (x0 + 0.018, 0.17)])
    cv.over('#e8c070', lines(mz, 0.006, caps=False) * 0.9)
    for x in (-0.12, 0.2, 0.8, 1.12):
        cv.shape(rect(x - 0.035, 0.22, x + 0.035, 0.66), hgrad('#efe2c4', '#a89878', x - 0.035, x + 0.035), bevel=0.02, depth=1.3, gloss=0.3, shadow=0.4)
        cap_ = union(poly([(x - 0.06, 0.2), (x + 0.06, 0.2), (x + 0.035, 0.26), (x - 0.035, 0.26)]), ell(x, 0.2, 0.06, 0.02))
        cv.shape(cap_, '#3a8a7a', bevel=0.01, gloss=0.4, shadow=0.3)
        cv.mul(lines([[(x + k * 0.02, 0.21), (x + k * 0.014, 0.26)] for k in (-2, -1, 0, 1, 2)], 0.004) * cap_, 0.4)
    # mosaic floor
    fl = band(0.64, 1.1, 1.0)
    cv.over(vgrad('#c8b08a', '#7a6a50', 0.64, 1.0), fl)
    tes = []
    for j in range(14):
        y = 0.645 + j * 0.026 * (1 + j * 0.06)
        if y > 1.0:
            break
        sz = 0.008 + j * 0.0015
        for i in range(int((XMAX - XMIN) / (sz * 2.2)) + 2):
            x = XMIN + i * sz * 2.2 + (j % 2) * sz
            if cv.rng.random() < 0.5:
                tes.append((x, y, x + sz * 1.6, y + sz * 1.2))
    cv.mul(rects(tes) * fl, 0.12)
    for (y, h) in ((0.7, 0.025), (0.95, 0.035)):
        cv.over('#2a1a14', band(y, y + h) * 0.75)
        cv.over('#d8b060', band(y + h * 0.35, y + h * 0.65) * 0.8)
    cv.add('#ffb050', ell(0.5, 0.8, 0.5, 0.15, soft=30.0) * 0.25)
    # oil lamp stands
    for x in (0.0, 0.94):
        cv.shape(union(rect(x - 0.006, 0.4, x + 0.006, 0.8), poly([(x - 0.04, 0.8), (x + 0.04, 0.8), (x, 0.76)])), BRONZE, bevel=0.004, gloss=0.6, shadow=0.35)
        cv.shape(ell(x, 0.4, 0.03, 0.012), BRONZE, bevel=0.006, gloss=0.6, shadow=0.2)
        cv.glow(ell(x, 0.37, 0.03), '#ffa040', 0.08, 0.8)
        K.flame(cv, x, 0.395, 0.06)
    # guests on couches, left, staring in delight
    recliner(cv, -0.05, 0.74, 0.34, '#3a6a9a', '#c8906a', d=1, cloth='#e0c070', arm_up=True, face='smile')
    cv.shape(rrect(0.1, 0.82, 0.18, 0.84, 0.005), '#5a3a20', bevel=0.004, gloss=0.3, shadow=0.35)
    cv.shape(ells([(0.12, 0.81, 0.012, 0.012), (0.14, 0.805, 0.012, 0.012), (0.16, 0.81, 0.012, 0.012)]), '#7a3a8a', bevel=0.006, gloss=0.6, shadow=0.1)
    recliner(cv, 0.12, 0.92, 0.36, '#a8442a', '#b8805a', d=1, cloth='#f0e6d0', arm_up=True, face='gasp', hat='band', hatc='#1a120c')
    # the self-moving cart on the mosaic
    hero_cart(cv, 0.55, 0.9, 0.56, wide=True)
    tx = 0.55 + 0.36 * 0.56
    tube = rect(tx - 0.025, 0.36, tx + 0.025, 0.9 - 0.4 * 0.56)
    cv.shape(tube, hgrad('#a87a3a', '#4a2a10', tx - 0.025, tx + 0.025), bevel=0.012, gloss=0.5, shadow=0.35)
    win = rect(tx - 0.015, 0.42, tx + 0.015, 0.6)
    cv.over('#140a06', win)
    cv.shape(line([(tx, 0.42), (tx, 0.53)], 0.003), '#efe2c0', bevel=0, shadow=0, outline=0.2)
    cv.shape(rect(tx - 0.012, 0.53, tx + 0.012, 0.58), '#5a5a62', bevel=0.005, gloss=0.5, shadow=0, outline=0.4)
    for (x, ph) in ((0.55 - 0.36 * 0.56, 0), (0.55 - 0.31 * 0.56, 1), (0.55 + 0.31 * 0.56, 0)):
        dancer(cv, x, 0.9 - 0.4 * 0.56, 0.1, d=1 if ph else -1, phase=ph)
    # the suspicious guest lifts the curtain to find who pulls the strings: nobody
    cv.over('#0a0604', rect(0.96, 0.05, XMAX + 0.1, 0.96))
    gap = poly([(0.96, 0.4), (1.16, 0.96), (0.96, 0.96)])
    cur = sub(rect(0.96, -0.05, XMAX + 0.1, 0.96), gap)
    fold = np.sin((XN - 0.96) * 70) * 0.5 + 0.5
    cv.shape(cur, np.clip(full3('#9a1a1a') * (0.65 + 0.5 * fold[..., None]), 0, 1), bevel=0.02, gloss=0.3, shadow=0.5)
    cv.add('#3a3028', gap * vmask(0.96, 0.5) * 0.25)
    flap = poly([(0.96, 0.4), (1.16, 0.96), (1.08, 0.82), (1.0, 0.62)])
    cv.shape(flap, '#c84a3a', bevel=0.015, gloss=0.3, shadow=0.4)
    cv.shape(rect(0.94, -0.05, XMAX + 0.1, 0.02), '#c89a50', bevel=0.008, gloss=0.6, shadow=0.4)
    hand, m, hh, _ = person(cv, 0.9, 0.95, 0.42, '#5a7a3a', skin='#c08a62', d=1, arm=(155, 120), arm2=(40, 80), lean=1.4, robe=0.05,
                            hat='hair', hatc='#2a1a10', face='dot')
    if hand is not None:
        hand_blob(cv, hand[0], hand[1], 0.014, '#c08a62')
    hx, hy, hr = hh
    cv.shape(line([(hx + hr * 0.1, hy - hr * 0.5), (hx + hr * 0.8, hy - hr * 0.7)], hr * 0.18), '#2a1a10', bevel=0, shadow=0, outline=0)
    sparkles(cv, 20, 0.42, 0.5, 0.72, 0.66, '#ffd070', 0.002, 0.004, a=0.8, glow=0.5)


def hz_heros_automaton_theatre():
    cv = Canvas(40104)
    if WIDE:
        _hero_splash(cv)
        return fin(cv, 'gold', 'gold')
    # an ochre Greek-Egyptian wall with a lotus frieze, oil-lamp glow
    cv.fill(rgrad(0.55, 0.45, 0.85, '#b8843e', '#2a1608', 1.0))
    cv.img = np.clip(cv.img * (0.88 + 0.22 * noise(cv.rng, 6, 3)[..., None]), 0, 1)
    cv.shape(band(0.16, 0.24), '#1e5a5a', bevel=0.006, gloss=0.3, shadow=0.35)
    lot = union(*[poly([(x - 0.03, 0.225), (x - 0.035, 0.185), (x - 0.012, 0.2), (x, 0.172), (x + 0.012, 0.2), (x + 0.035, 0.185), (x + 0.03, 0.225)])
                  for x in np.arange(-0.02, 1.1, 0.09)])
    cv.over('#efe2c0', lot * 0.9)
    fl = band(0.8, 1.1, 1.0)
    cv.over(vgrad('#d8c09a', '#6a5638', 0.8, 1.0), fl)
    cv.mul(rects([(x, 0.82 + 0.05 * j, x + 0.05, 0.84 + 0.05 * j) for j in range(4) for x in np.arange(-0.02 + 0.05 * (j % 2), 1.0, 0.1)]) * fl, 0.25)
    cv.add('#ffc060', ell(0.55, 0.55, 0.45, 0.4, soft=30.0) * 0.3)
    hero_cart(cv, 0.55, 0.93, 0.8, wide=False)
    return fin(cv, 'gold', 'gold')


ICONS['hz_heros_automaton_theatre'] = hz_heros_automaton_theatre


# ============================================================== 5. Voynich Manuscript (World)
def quadmap(q):
    """Bilinear map of the unit square onto quad q = (top-left, top-right, bottom-right, bottom-left)."""
    (ax, ay), (bx, by), (cx_, cy_), (dx, dy) = q

    def f(u, v):
        tx, ty = ax + (bx - ax) * u, ay + (by - ay) * u
        wx, wy = dx + (cx_ - dx) * u, dy + (cy_ - dy) * u
        return (tx + (wx - tx) * v, ty + (wy - ty) * v)
    return f


def vglyph(kind, u, v, g):
    """Strokes of one made-up looping sign, in page units (u right, v down), baseline v, size g. Not real letters."""
    circ = lambda cu, cv_, r, a0=0, a1=360: [(cu + r * math.cos(math.radians(a)), cv_ + r * 0.9 * math.sin(math.radians(a))) for a in range(a0, a1 + 1, 30)]
    if kind == 0:
        return [circ(u + 0.35 * g, v - 0.35 * g, 0.3 * g) + [(u + 0.75 * g, v - 0.9 * g)]]
    if kind == 1:
        return [circ(u + 0.35 * g, v - 0.35 * g, 0.3 * g, 300, 660) + [(u + 0.5 * g, v + 0.45 * g), (u + 0.1 * g, v + 0.55 * g)]]
    if kind == 2:
        return [circ(u + 0.35 * g, v - 0.35 * g, 0.32 * g, 40, 320), [(u + 0.38 * g, v - 0.36 * g), (u + 0.4 * g, v - 0.32 * g)]]
    if kind == 3:
        return [[(u + 0.15 * g, v), (u + 0.15 * g, v - 1.3 * g)], [(u + 0.7 * g, v), (u + 0.7 * g, v - 1.1 * g)],
                circ(u + 0.42 * g, v - 0.75 * g, 0.28 * g, 180, 360) + [(u + 0.15 * g, v - 0.75 * g)]]
    return [[(u + 0.6 * g * math.cos(a) * (1 - a / 12) + 0.35 * g, v - 0.4 * g + 0.5 * g * math.sin(a) * (1 - a / 12)) for a in np.linspace(0, 9, 14)]]


def script_lines(rng, q, rows, u0=0.1, u1=0.9, v0=0.12, v1=0.88, g=None):
    """Lines of neat looping handwriting in no real alphabet, mapped into the page quad q."""
    f = quadmap(q)
    out = []
    g = g or (v1 - v0) / rows * 0.42
    for j in range(rows):
        v = v0 + (v1 - v0) * (j + 0.75) / rows
        u = u0 + (0.04 if j % 3 == 0 else 0.0)
        while u < u1 - g:
            n = 2 + int(rng.random() * 4)
            for k in range(n):
                if u > u1 - g:
                    break
                kind = int(rng.random() * 5) if k else (3 if rng.random() < 0.18 else int(rng.random() * 3))
                for st in vglyph(kind, u, v, g):
                    out.append([f(a, b) for (a, b) in st])
                u += g * 0.85
            u += g * 0.7
    return out


def vplant(cv, q, rng, kind=0, scale=1.0):
    """An impossible herbal plant painted on page quad q: knotted roots, mismatched leaves and flowers."""
    f = quadmap(q)
    ink = '#3a2614'
    k = scale
    # knotted roots
    cv.shape(ells([(*f(0.5, 0.8), 0.06 * k, 0.04 * k), (*f(0.4, 0.84), 0.035 * k, 0.025 * k), (*f(0.6, 0.83), 0.03 * k, 0.025 * k)]),
             '#9a6a3a', bevel=0.012 * k, gloss=0.2, shadow=0.1, outline=0.6, ow=0.004)
    roots = [[f(0.45, 0.85), f(0.38, 0.9), f(0.32, 0.92)], [f(0.55, 0.86), f(0.62, 0.92), f(0.7, 0.9)], [f(0.5, 0.86), f(0.52, 0.93)]]
    cv.shape(lines(roots, 0.008 * k), '#8a5a30', bevel=0.002, shadow=0, outline=0.5, ow=0.003)
    # stem
    stem = [f(0.5, 0.78), f(0.48, 0.6), f(0.52, 0.42), f(0.5, 0.2)]
    cv.shape(line(stem, 0.012 * k), '#6a8a3a', bevel=0.003, shadow=0, outline=0.55, ow=0.003)
    # mismatched leaves
    L1 = poly([f(0.48, 0.58), f(0.3, 0.5), f(0.12, 0.56), f(0.2, 0.66), f(0.4, 0.66)])
    cv.shape(L1, '#7aa05a', bevel=0.01 * k, gloss=0.2, shadow=0.1, outline=0.6, ow=0.004)
    L2 = ell(*f(0.72, 0.5), 0.06 * k, 0.05 * k)
    cv.shape(L2, '#5a8a6a', bevel=0.012 * k, gloss=0.2, shadow=0.1, outline=0.6, ow=0.004)
    saw = [f(0.52, 0.4)] + [f(0.6 + 0.04 * i, 0.32 - 0.03 * (i % 2)) for i in range(6)] + [f(0.84, 0.36), f(0.6, 0.42)]
    cv.shape(poly(saw), '#8aa04a', bevel=0.008 * k, gloss=0.2, shadow=0.1, outline=0.6, ow=0.004)
    L4 = poly([f(0.5, 0.36), f(0.36, 0.26), f(0.22, 0.3), f(0.34, 0.38)])
    cv.shape(L4, '#9ab86a', bevel=0.008 * k, gloss=0.2, shadow=0.1, outline=0.6, ow=0.004)
    # a blue flower and a red one, on the same stem
    fx, fy = f(0.5, 0.17)
    pet = union(*[ell(fx + 0.03 * k * math.cos(math.radians(a)), fy + 0.026 * k * math.sin(math.radians(a)), 0.022 * k, 0.018 * k) for a in range(0, 360, 60)])
    cv.shape(pet, '#5a7ac8', bevel=0.008 * k, gloss=0.3, shadow=0.1, outline=0.6, ow=0.004)
    cv.shape(ell(fx, fy, 0.012 * k), '#e8c060', bevel=0.004, gloss=0.4, shadow=0, outline=0.5, ow=0.003)
    rx_, ry_ = f(0.3, 0.42)
    cv.shape(line([f(0.49, 0.47), (rx_, ry_)], 0.007 * k), '#6a8a3a', bevel=0.002, shadow=0, outline=0.5, ow=0.003)
    cv.shape(ell(rx_, ry_, 0.022 * k, 0.026 * k), '#c84a3a', bevel=0.008 * k, gloss=0.3, shadow=0.1, outline=0.6, ow=0.004)


def vpools(cv, q, rng, scale=1.0):
    """Round green pools joined by little pipes (the 'bathing' pages)."""
    f = quadmap(q)
    k = scale
    cs = [(0.3, 0.3), (0.7, 0.28), (0.5, 0.58), (0.28, 0.8), (0.72, 0.8)]
    pipes = [[f(*cs[0]), f(0.5, 0.2), f(*cs[1])], [f(*cs[1]), f(0.68, 0.45), f(*cs[2])], [f(*cs[2]), f(0.35, 0.68), f(*cs[3])], [f(*cs[2]), f(0.66, 0.7), f(*cs[4])]]
    cv.shape(lines(pipes, 0.016 * k), '#7a9a5a', bevel=0.006 * k, gloss=0.3, shadow=0.1, outline=0.6, ow=0.003)
    for (u, v) in cs:
        x, y = f(u, v)
        cv.shape(ell(x, y, 0.07 * k, 0.05 * k), '#8ab06a', bevel=0.012 * k, gloss=0.2, shadow=0.1, outline=0.6, ow=0.004)
        cv.shape(ell(x, y + 0.004 * k, 0.05 * k, 0.032 * k), '#5ab0b8', bevel=0.008 * k, depth=-1, gloss=0.3, shadow=0, outline=0.3)


def vbook(cv, cx, cy, w, h, rng, right='script', glow=0.0, scale=1.0, cover='#c8a878'):
    """The manuscript lying open, seen a little from above."""
    sk = 0.06 * h
    lq = ((cx - w * 0.5, cy - h * 0.5 + sk), (cx - w * 0.012, cy - h * 0.5), (cx - w * 0.012, cy + h * 0.5), (cx - w * 0.5, cy + h * 0.5 - sk * 0.4))
    rq = ((cx + w * 0.012, cy - h * 0.5), (cx + w * 0.5, cy - h * 0.5 + sk), (cx + w * 0.5, cy + h * 0.5 - sk * 0.4), (cx + w * 0.012, cy + h * 0.5))
    if glow:
        cv.glow(rect(cx - w * 0.5, cy - h * 0.5, cx + w * 0.5, cy + h * 0.5), '#ffe08a', 0.06, glow)
    cvr = poly([(cx - w * 0.53, cy - h * 0.5 + sk), (cx, cy - h * 0.53), (cx + w * 0.53, cy - h * 0.5 + sk), (cx + w * 0.53, cy + h * 0.53),
                (cx, cy + h * 0.56), (cx - w * 0.53, cy + h * 0.53)])
    cv.shape(cvr, cover, bevel=0.012 * scale, gloss=0.2, shadow=0.5)
    for q in (lq, rq):
        pm = poly(list(q))
        cv.shape(pm, '#efe0bc', bevel=0.02 * scale, depth=0.7, gloss=0.08, shadow=0.15, outline=0.45, ow=0.004)
        cv.over('#c8a46a', pm * np.clip((noise(cv.rng, 10, 2) - 0.6) * 2.5, 0, 1) * 0.35)
    cv.mul(rect(cx - w * 0.07, cy - h * 0.5, cx + w * 0.07, cy + h * 0.5) * np.clip(1 - np.abs(XN - cx) / (w * 0.07), 0, 1), 0.35)
    vplant(cv, lq, rng, scale=scale)
    if right == 'script':
        cv.over('#2e1e10', lines(script_lines(rng, rq, 7), max(0.0025, 0.006 * scale)) * 0.88)
    else:
        vpools(cv, rq, rng, scale=scale)
        cv.over('#2e1e10', lines(script_lines(rng, rq, 2, v0=0.0, v1=0.14), max(0.002, 0.004 * scale)) * 0.8)
    return cvr


def sleeper(cv, x, ty, s, body, skin, hair, monk=False, d=1):
    """Someone asleep on the far side of the table: back hunched, arms folded, head down on them."""
    back = ell(x - d * 0.02 * s, ty - 0.1 * s, 0.24 * s, 0.2 * s) * band(-1, ty)
    cv.shape(back, body, bevel=0.05 * s, gloss=0.25, shadow=0.35, outline=0.55, ow=0.005)
    if monk:
        hood = ell(x - d * 0.06 * s, ty - 0.2 * s, 0.13 * s, 0.07 * s)
        cv.shape(hood, lighten(body, 0.12), bevel=0.03 * s, gloss=0.2, shadow=0.2, outline=0.5, ow=0.004)
    arms = rrect(x - 0.3 * s, ty - 0.07 * s, x + 0.3 * s, ty + 0.03 * s, 0.04 * s)
    cv.shape(arms, lighten(body, 0.08), bevel=0.03 * s, gloss=0.25, shadow=0.3, outline=0.55, ow=0.005)
    for sg in (-1, 1):
        cv.shape(ell(x + sg * 0.3 * s, ty - 0.02 * s, 0.045 * s, 0.035 * s), skin, bevel=0.015 * s, gloss=0.3, shadow=0.2, outline=0.45, ow=0.004)
    hx, hy = x + d * 0.04 * s, ty - 0.12 * s
    cv.shape(ell(hx, hy, 0.11 * s, 0.1 * s), skin, bevel=0.04 * s, gloss=0.25, shadow=0.25, outline=0.5, ow=0.005)
    if monk:
        cv.shape(sub(ell(hx, hy - 0.01 * s, 0.115 * s, 0.105 * s), ell(hx + d * 0.01 * s, hy - 0.035 * s, 0.075 * s, 0.065 * s)) * band(-1, hy + 0.06 * s), hair,
                 bevel=0.02 * s, gloss=0.2, shadow=0, outline=0.45, ow=0.004)
        cv.add('#ffffff', ell(hx - 0.02 * s, hy - 0.05 * s, 0.03 * s, 0.02 * s, soft=2.0) * 0.35)
    else:
        cv.shape(ell(hx, hy - 0.035 * s, 0.11 * s, 0.075 * s), hair, bevel=0.03 * s, gloss=0.5, shadow=0, outline=0.45, ow=0.004)
    cv.shape(arc(hx + d * 0.06 * s, hy + 0.035 * s, 0.025 * s, 0.012 * s, 20, 160, 0.006 * s), '#3a2014', bevel=0, shadow=0, outline=0)
    return back


def _voynich_splash(cv):
    rng = np.random.default_rng(405)
    # the reading room at night: shelves of old books, two tall moonlit windows
    cv.fill(vgrad('#1a120c', '#2a1c12', 0.0, 0.6))
    for j, y in enumerate(np.arange(0.02, 0.56, 0.13)):
        cv.shape(band(y + 0.1, y + 0.12), '#4a2e1a', bevel=0.006, gloss=0.3, shadow=0.4)
        rs, cs_ = [], []
        x = XMIN
        while x < XMAX:
            bw = 0.018 + 0.016 * rng.random()
            bh = 0.07 + 0.025 * rng.random()
            rs.append((x, y + 0.1 - bh, x + bw - 0.003, y + 0.1))
            cs_.append(['#5a2420', '#2a3a28', '#4a3a1a', '#3a2a40', '#6a4a24', '#2a2a3a'][int(rng.random() * 6)])
            x += bw
        for c in set(cs_):
            cv.shape(rects([r for r, cc in zip(rs, cs_) if cc == c]), c, bevel=0.004, gloss=0.25, shadow=0, outline=0.4, ow=0.003)
    for wx in (-0.12, 1.12):
        win = union(rect(wx - 0.08, 0.12, wx + 0.08, 0.6), ell(wx, 0.12, 0.08, 0.08))
        cv.shape(win, vgrad('#2a3a6a', '#4a5a8a', 0.03, 0.6), bevel=0.01, depth=-1, gloss=0.1, shadow=0, outline=0.6)
        cv.over('#141018', lines([[(wx, 0.03), (wx, 0.6)], [(wx - 0.08, 0.28), (wx + 0.08, 0.28)], [(wx - 0.08, 0.44), (wx + 0.08, 0.44)]], 0.008, caps=False) * win)
        cv.add('#e8f0ff', ell(wx + 0.03, 0.2, 0.025, soft=2.0) * win * 0.8)
    # the modern student, leaning back in his chair behind the table, mouth open
    hand, m, hh, _ = person(cv, 1.1, 0.86, 0.6, '#d0782a', skin='#c88a62', d=-1, arm=12, arm2=6, lean=-0.7, hat='hair', hatc='#2a1a12', face=None)
    hx, hy, hr = hh
    cv.shape(ell(hx - hr * 0.15, hy + hr * 0.45, hr * 0.28, hr * 0.32), '#3a1010', bevel=0, shadow=0, outline=0)
    cv.shape(arc(hx - hr * 0.4, hy - hr * 0.12, hr * 0.2, hr * 0.1, 200, 340, 0.004), '#2a1a12', bevel=0, shadow=0, outline=0)
    cv.shape(arc(hx, hy + hr * 0.2, hr * 1.15, hr * 1.2, 160, 380, hr * 0.25), '#2a2a2a', bevel=0.003, gloss=0.5, shadow=0, outline=0.4)
    # the long table, seen from above
    top = poly([(XMIN - 0.1, 0.6), (XMAX + 0.1, 0.6), (XMAX + 0.1, 0.9), (XMIN - 0.1, 0.9)])
    cv.shape(top, vgrad('#4a2c1a', '#7a4a2a', 0.6, 0.9), bevel=0.006, gloss=0.4, shadow=0.4)
    cv.mul(lines([[(XMIN - 0.1, y), (XMAX + 0.1, y)] for y in (0.67, 0.75, 0.83)], 0.002, caps=False) * top, 0.25)
    cv.shape(band(0.9, 0.94), '#3a2214', bevel=0.006, gloss=0.3, shadow=0.3)
    cv.over('#0a0604', band(0.94, 1.1))
    cv.add('#ffe8a0', ell(0.5, 0.72, 0.42, 0.14, soft=20.0) * 0.45)
    # the laptop, its lid towards us, glowing on the student's face
    cv.shape(poly([(1.0, 0.68), (1.2, 0.68), (1.22, 0.55), (1.02, 0.55)]), '#9aa0a8', bevel=0.006, gloss=0.5, shadow=0.35)
    cv.glow(ell(1.12, 0.5, 0.1, 0.07), '#a8d0ff', 0.06, 0.55)
    cv.shape(union(rect(0.95, 0.63, 0.975, 0.69), ell(0.9625, 0.63, 0.0125, 0.005)), '#2a8a3a', bevel=0.004, gloss=0.6, shadow=0.3)
    # the monk, asleep over his quill (left)
    cv.shape(poly(tf([(-0.09, -0.03), (0.09, -0.03), (0.09, 0.03), (-0.09, 0.03)], 0.3, 0.78, 1.0, 5)), '#e8dcbc', bevel=0.004, gloss=0.1, shadow=0.3, outline=0.3)
    cv.over('#30200f', lines([scribble(rng, 0.23, 0.765 + 0.012 * i, 0.37, 0.004) for i in range(4)], 0.0022) * 0.8)
    sleeper(cv, 0.08, 0.72, 0.52, '#3e3430', '#e0a882', '#7a5a3a', monk=True, d=1)
    cv.shape(union(ell(-0.13, 0.74, 0.035, 0.015), rect(-0.16, 0.7, -0.1, 0.74)), '#2a2a30', bevel=0.008, gloss=0.6, shadow=0.35)
    cv.shape(union(rect(-0.22, 0.66, -0.195, 0.72), ell(-0.2075, 0.72, 0.025, 0.009)), '#efe6c8', bevel=0.005, gloss=0.3, shadow=0.3)
    cv.over('#8a8a8a', blur(line([(-0.207, 0.655), (-0.22, 0.6), (-0.2, 0.55), (-0.22, 0.5)], 0.008), 0.01) * 0.4)
    # the 1940s codebreaker, cheek on his punched cards (right)
    for (x, y, n) in ((0.8, 0.74, 8), (0.66, 0.8, 4), (0.95, 0.82, 5), (0.7, 0.68, 3)):
        for i in range(n):
            yy = y - i * 0.009
            cv.shape(rect(x - 0.06, yy - 0.009, x + 0.06, yy), '#ece0b4', bevel=0.002, gloss=0.1, shadow=0.2, outline=0.35, ow=0.002)
        cv.mul(rects([(x - 0.05 + 0.014 * k, y - n * 0.009 - 0.007 + 0.002, x - 0.044 + 0.014 * k, y - n * 0.009 - 0.002) for k in range(8)]), 0.45)
    sleeper(cv, 0.84, 0.69, 0.5, '#f4f2ec', '#e0b090', '#1a1410', d=-1)
    cv.shape(lines([[(0.77, 0.56), (0.765, 0.66)], [(0.91, 0.56), (0.915, 0.66)]], 0.009), '#7a2a2a', bevel=0, shadow=0, outline=0.3)
    cv.shape(line([(0.98, 0.7), (1.0, 0.78)], 0.006), '#e8c040', bevel=0.002, shadow=0.2, outline=0.3)
    # the manuscript on its cushioned cradle under the green lamp, glowing a little, very pleased with itself
    for sg in (-1, 1):
        cv.shape(poly([(0.5 + sg * 0.02, 0.77), (0.5 + sg * 0.25, 0.75), (0.5 + sg * 0.24, 0.79), (0.5 + sg * 0.02, 0.81)]), '#4a5048', bevel=0.01, gloss=0.2, shadow=0.45)
    lb = 0.5
    cv.shape(union(rect(lb - 0.007, 0.41, lb + 0.007, 0.6), ell(lb, 0.6, 0.05, 0.014)), '#c8a050', bevel=0.004, gloss=0.6, shadow=0.3)
    vbook(cv, 0.5, 0.68, 0.48, 0.2, rng, right='pools', glow=0.4, scale=0.55)
    sparkles(cv, 18, 0.26, 0.52, 0.74, 0.62, '#ffe8a0', 0.002, 0.005, a=0.9, glow=0.6)
    cv.shape(ribbon([(0.23, 0.715), (0.2, 0.62), (0.215, 0.53)], 0.005, 0.034), '#f6f2e6', bevel=0.005, gloss=0.2, shadow=0.25, outline=0.5, ow=0.003)
    hand_blob(cv, 0.236, 0.708, 0.022, '#e0a882')
    shade = union(rect(lb - 0.14, 0.37, lb + 0.14, 0.43), ell(lb, 0.43, 0.14, 0.016))
    cv.shape(shade, vgrad('#3aa05a', '#0e4a22', 0.36, 0.44), bevel=0.012, gloss=0.8, shadow=0.35)
    cv.add('#fff0b0', ell(lb, 0.44, 0.13, 0.011, soft=3.0) * 0.8)
    cv.add('#ffe8a0', poly([(lb - 0.13, 0.44), (lb + 0.13, 0.44), (lb + 0.32, 0.8), (lb - 0.32, 0.8)], soft=12.0) * 0.16)


def hz_voynich_manuscript():
    cv = Canvas(40105)
    rng = np.random.default_rng(4105)
    if WIDE:
        _voynich_splash(cv)
        return fin(cv, 'gold', 'gold')
    cv.fill(rgrad(0.7, 0.2, 1.0, '#8a5a2e', '#1e1008', 1.0))
    cv.img = np.clip(cv.img * (0.85 + 0.25 * noise(cv.rng, 4, 3)[..., None]), 0, 1)
    cv.add('#ffcf80', ell(0.6, 0.55, 0.5, 0.42, soft=40.0) * 0.35)
    # inkwell and quill, top right
    cv.shape(union(ell(0.83, 0.25, 0.06, 0.022), rect(0.775, 0.17, 0.885, 0.25), ell(0.83, 0.17, 0.055, 0.02)), '#2a2a34', bevel=0.02, gloss=0.6, shadow=0.45)
    cv.shape(ribbon([(0.83, 0.17), (0.78, 0.08), (0.72, 0.02)], 0.006, 0.05), '#f0ece0', bevel=0.008, gloss=0.2, shadow=0.3, outline=0.45, ow=0.004)
    vbook(cv, 0.5, 0.585, 0.86, 0.5, rng, right='script', glow=0.25, scale=1.0)
    return fin(cv, 'gold', 'gold')


ICONS['hz_voynich_manuscript'] = hz_voynich_manuscript


# ============================================================== 6. Museum Wormianum (World)
IVORY = '#efe6cf'


def tusk(cv, x0, y0, x1, y1, w0, col=IVORY, pitch=None, mount=None, taper=0.85, groove=0.4):
    """A narwhal tusk (or a 'unicorn horn'): long, straight, tapering, with left-hand spiral grooves."""
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy, ux
    n = 40
    left, right = [], []
    for i in range(n + 1):
        t = i / n
        w = w0 * (1 - taper * t ** 1.2) / 2
        px, py = x0 + ux * L * t, y0 + uy * L * t
        left.append((px + nx * w, py + ny * w)); right.append((px - nx * w, py - ny * w))
    m = poly(left + right[::-1], soft=0.8)
    # shading across the tusk (lit on the side facing up-left)
    side = np.clip(((XN - x0) * nx + (YN - y0) * ny) / (w0 * 0.5) * (1 if ny < 0 else -1), -1, 1)
    shade = np.clip(0.75 + 0.35 * side, 0.3, 1.2)[..., None]
    cv.shape(m, np.clip(full3(col) * shade, 0, 1), bevel=w0 * 0.25, gloss=0.35, shadow=0.45)
    pitch = pitch or w0 * 1.3
    gs = []
    t = 0.0
    while t < 0.97:
        w = w0 * (1 - taper * t ** 1.2) / 2
        dt = pitch * (1 - 0.6 * t) / L
        a = (x0 + ux * L * t + nx * w, y0 + uy * L * t + ny * w)
        b = (x0 + ux * L * (t + dt * 0.8) - nx * w, y0 + uy * L * (t + dt * 0.8) - ny * w)
        gs.append([a, b])
        t += dt
    gm = lines(gs, max(0.002, w0 * 0.09), caps=False) * m
    cv.mul(gm, groove)
    cv.add('#ffffff', sub(shift(gm, -w0 * 0.05, -w0 * 0.06), gm) * m * 0.3)
    if mount:
        cv.shape(rrect(x0 - w0 * 0.75, y0 - w0 * 0.3, x0 + w0 * 0.75, y0 + w0 * 0.5, w0 * 0.2), mount, bevel=w0 * 0.2, gloss=0.7, shadow=0.3)
    return m


def narwhal_skull(cv, x, y, s, ang=0.0, bone='#e6d8b8'):
    """Narwhal skull in side view, snout toward ang (deg CCW from +x). Returns the tusk socket position."""
    T = lambda pts: tf(pts, x, y, s, ang)
    jaw = poly(T([(-0.3, 0.12), (0.38, 0.1), (0.42, 0.14), (-0.2, 0.24), (-0.32, 0.2)]))
    cv.shape(jaw, darken(bone, 0.1), bevel=s * 0.04, gloss=0.25, shadow=0.45)
    brain = poly(T([(-0.42, 0.0), (-0.36, -0.2), (-0.16, -0.27), (0.06, -0.22), (0.16, -0.1), (0.46, -0.06), (0.5, 0.0), (0.46, 0.08),
                    (0.12, 0.12), (-0.2, 0.16), (-0.38, 0.12)]))
    cv.shape(brain, rgrad(x - s * 0.15, y - s * 0.2, s * 0.7, lighten(bone, 0.2), darken(bone, 0.25)), bevel=s * 0.09, gloss=0.3, shadow=0.45)
    ox, oy = T([(0.04, -0.03)])[0]
    cv.shape(ell(ox, oy, s * 0.07, s * 0.06), '#3a2a1a', bevel=s * 0.03, depth=-1.2, shadow=0, outline=0.4, ow=0.004)
    bx, by = T([(-0.06, -0.19)])[0]
    cv.shape(ell(bx, by, s * 0.05, s * 0.03), '#4a3a28', bevel=s * 0.02, depth=-1, shadow=0, outline=0.3, ow=0.003)
    cv.mul(line(T([(-0.3, -0.05), (-0.15, 0.02), (0.0, 0.06)]), s * 0.012), 0.5)
    cv.mul(lines([T([(0.2, -0.05), (0.42, -0.02)]), T([(0.2, 0.05), (0.42, 0.04)])], s * 0.008), 0.6)
    return T([(0.44, -0.01)])[0]


def ruff(cv, x, y, r):
    m = ell(x, y, r, r * 0.42)
    cv.shape(m, '#f6f4ee', bevel=r * 0.25, gloss=0.3, shadow=0.3)
    cv.mul(lines([[(x + r * 0.9 * math.cos(a), y + r * 0.38 * math.sin(a)), (x + r * 0.45 * math.cos(a), y + r * 0.18 * math.sin(a))] for a in np.linspace(0, 6.28, 18)], r * 0.06) * m, 0.25)


def plumed_hat(cv, hx, hy, hr, d=1, col='#1a1418', plume='#f4f0ea'):
    cv.shape(ribbon(bez((hx - d * hr * 0.3, hy - hr * 1.0), (hx - d * hr * 1.8, hy - hr * 1.9), (hx - d * hr * 2.2, hy - hr * 0.6), 14), hr * 0.5, hr * 0.15),
             plume, bevel=hr * 0.15, gloss=0.3, shadow=0.2, outline=0.4, ow=0.003)
    cv.shape(union(ell(hx, hy - hr * 0.62, hr * 1.5, hr * 0.32), ell(hx, hy - hr * 0.95, hr * 0.85, hr * 0.5) * band(-1, hy - hr * 0.62)), col,
             bevel=hr * 0.2, gloss=0.4, shadow=0.2, outline=0.45, ow=0.004)


def boxes_rows(cv, x0, x1, ys, rng, h=0.075, cols=('#7a5a3a', '#5a4030', '#8a6a44', '#6a4a2e'), label='#e8dcc0'):
    """Shelves of small labelled boxes (labels are marks only)."""
    groups = {c: [] for c in cols}
    labs, marks = [], []
    for y in ys:
        x = x0
        while x < x1:
            w = h * (0.7 + 0.6 * rng.random())
            hh = h * (0.55 + 0.4 * rng.random())
            c = cols[int(rng.random() * len(cols))]
            groups[c].append((x + 0.002, y - hh, x + w - 0.002, y))
            lx, ly = x + w * 0.25, y - hh * 0.62
            labs.append((lx, ly, lx + w * 0.5, ly + hh * 0.28))
            marks.append(((lx + w * 0.06, ly + hh * 0.14), (lx + w * 0.42, ly + hh * 0.14)))
            x += w
    for c, rs in groups.items():
        if rs:
            cv.shape(rects(rs), c, bevel=0.006, gloss=0.25, shadow=0.25, outline=0.45, ow=0.003)
    cv.over(label, rects(labs) * 0.9)
    cv.mul(lines(marks, 0.0025), 0.5)


def hanging_bear(cv, x, y, s):
    cv.shape(lines([[(x - s * 0.2, -0.05), (x - s * 0.2, y - s * 0.1)], [(x + s * 0.2, -0.05), (x + s * 0.2, y - s * 0.1)]], 0.004), '#4a3a2a', bevel=0, shadow=0, outline=0.3)
    m = union(ell(x, y, s * 0.42, s * 0.2), ell(x + s * 0.45, y - s * 0.04, s * 0.15, s * 0.13), ell(x + s * 0.6, y + 0.0, s * 0.08, s * 0.06),
              lines([[(x - s * 0.25, y + s * 0.1), (x - s * 0.35, y + s * 0.32)], [(x - s * 0.05, y + s * 0.12), (x - s * 0.02, y + s * 0.34)],
                     [(x + s * 0.2, y + s * 0.12), (x + s * 0.28, y + s * 0.32)], [(x + s * 0.32, y + s * 0.08), (x + s * 0.46, y + s * 0.26)]], s * 0.1),
              ell(x + s * 0.4, y - s * 0.16, s * 0.04), ell(x + s * 0.5, y - s * 0.16, s * 0.04))
    cv.shape(m, '#f2f0e8', bevel=s * 0.08, gloss=0.2, shadow=0.35)
    cv.shape(ell(x + s * 0.67, y - s * 0.01, s * 0.025), '#141414', bevel=0, shadow=0, outline=0)
    cv.shape(ell(x + s * 0.5, y - s * 0.06, s * 0.018), '#141414', bevel=0, shadow=0, outline=0)


def hanging_fish(cv, x, y, s, col='#7a8a80'):
    cv.shape(line([(x, -0.05), (x, y - s * 0.12)], 0.004), '#4a3a2a', bevel=0, shadow=0, outline=0.3)
    m = union(ell(x, y, s * 0.5, s * 0.12), poly([(x - s * 0.45, y), (x - s * 0.7, y - s * 0.16), (x - s * 0.66, y), (x - s * 0.7, y + s * 0.16)]),
              poly([(x - s * 0.05, y - s * 0.1), (x + s * 0.1, y - s * 0.22), (x + s * 0.18, y - s * 0.1)]))
    cv.shape(m, vgrad(lighten(col, 0.2), darken(col, 0.3), y - s * 0.2, y + s * 0.15), bevel=s * 0.05, gloss=0.4, shadow=0.35)
    cv.shape(ell(x + s * 0.38, y - s * 0.03, s * 0.02), '#141414', bevel=0, shadow=0, outline=0)


def hanging_bird(cv, x, y, s, col='#3a3a3a', belly='#f0ece0'):
    cv.shape(line([(x, -0.05), (x, y - s * 0.1)], 0.004), '#4a3a2a', bevel=0, shadow=0, outline=0.3)
    wings = union(poly([(x - s * 0.05, y), (x - s * 0.55, y - s * 0.25), (x - s * 0.5, y - s * 0.12), (x - s * 0.1, y + s * 0.08)]),
                  poly([(x + s * 0.05, y), (x + s * 0.55, y - s * 0.25), (x + s * 0.5, y - s * 0.12), (x + s * 0.1, y + s * 0.08)]))
    cv.shape(wings, col, bevel=s * 0.04, gloss=0.3, shadow=0.3)
    cv.shape(ell(x, y + s * 0.04, s * 0.09, s * 0.16), belly, bevel=s * 0.05, gloss=0.3, shadow=0.2)
    cv.shape(ell(x, y - s * 0.14, s * 0.06), col, bevel=s * 0.03, gloss=0.3, shadow=0.2)
    cv.shape(poly([(x - s * 0.02, y - s * 0.12), (x + s * 0.02, y - s * 0.12), (x, y - s * 0.04)]), '#e0a030', bevel=0.002, shadow=0, outline=0.3)


def shells_minerals(cv, items):
    for (kind, x, y, s, c) in items:
        if kind == 'shell':
            m = union(ell(x, y, s, s * 0.8), poly([(x + s * 0.6, y - s * 0.3), (x + s * 1.3, y + s * 0.1), (x + s * 0.6, y + s * 0.6)]))
            cv.shape(m, c, bevel=s * 0.4, gloss=0.5, shadow=0.35)
            cv.mul(arc(x, y, s * 0.55, s * 0.45, 0, 300, s * 0.12) * m, 0.4)
        elif kind == 'rock':
            cv.shape(poly([(x - s, y), (x - s * 0.6, y - s * 1.1), (x + s * 0.2, y - s * 1.5), (x + s * 0.9, y - s * 0.7), (x + s, y)]), c, bevel=s * 0.3, gloss=0.6, shadow=0.35)
        elif kind == 'antler':
            cv.shape(lines([[(x, y), (x - s * 0.6, y - s * 0.9), (x - s * 1.1, y - s * 1.2)], [(x - s * 0.35, y - s * 0.5), (x - s * 0.7, y - s * 0.4)],
                            [(x - s * 0.7, y - s * 1.0), (x - s * 0.6, y - s * 1.5)], [(x, y), (x + s * 0.6, y - s * 0.9), (x + s * 1.1, y - s * 1.2)],
                            [(x + s * 0.35, y - s * 0.5), (x + s * 0.7, y - s * 0.4)], [(x + s * 0.7, y - s * 1.0), (x + s * 0.6, y - s * 1.5)]], s * 0.14),
                     c, bevel=s * 0.05, gloss=0.3, shadow=0.35)


def _wormianum_splash(cv):
    rng = np.random.default_rng(406)
    # Worm's cabinet: shelves of little labelled boxes to the ceiling, warm window light from the right
    cv.fill(textured(cv, '#3a2414', 12, 0.3))
    ys = (0.2, 0.33, 0.46, 0.59)
    for y in ys:
        cv.shape(rect(XMIN - 0.1, y, XMAX + 0.1, y + 0.016), '#5a3a1e', bevel=0.005, gloss=0.3, shadow=0.45)
    boxes_rows(cv, XMIN, XMAX, ys, rng, h=0.075)
    shells_minerals(cv, [('shell', -0.2, 0.18, 0.025, '#f0d8c0'), ('rock', 0.62, 0.2, 0.03, '#8a6ac8'), ('shell', 1.08, 0.31, 0.03, '#f8e0d0'),
                         ('rock', -0.05, 0.46, 0.028, '#5ab08a'), ('shell', 0.9, 0.57, 0.028, '#f0c8a0'), ('rock', 1.18, 0.59, 0.025, '#c8a050')])
    shells_minerals(cv, [('antler', 0.5, 0.11, 0.06, '#d8c8a8'), ('antler', 1.05, 0.12, 0.05, '#c8b898'), ('antler', -0.12, 0.12, 0.05, '#c8b898')])
    cv.add('#ffd890', hmask(0.2, 1.3) * 0.18)
    # the floor
    fl = band(0.72, 1.1, 1.0)
    cv.over(vgrad('#6a4428', '#2a1a0c', 0.72, 1.0), fl)
    cv.mul(lines([((x, 0.72), (0.5 + (x - 0.5) * 2.2, 1.05)) for x in np.arange(-0.6, 1.7, 0.08)], 0.003) * fl, 0.4)
    # hanging from the ceiling: a polar bear cub, a big fish, birds
    hanging_fish(cv, 0.12, 0.09, 0.22)
    hanging_bear(cv, 0.52, 0.12, 0.2)
    hanging_bird(cv, 0.86, 0.09, 0.14)
    hanging_bird(cv, -0.16, 0.08, 0.12, col='#5a4a3a', belly='#e8dcc0')
    hanging_fish(cv, 1.14, 0.1, 0.16, col='#8a7a6a')
    # the gilded case with the precious 'unicorn horn' (left)
    cv.shape(rects([(-0.05, 0.78, -0.035, 0.93), (0.095, 0.78, 0.11, 0.93)]), '#b08a30', bevel=0.004, gloss=0.6, shadow=0.4)
    case = rect(-0.06, 0.24, 0.12, 0.79)
    cv.shape(sub(case, rect(-0.045, 0.255, 0.105, 0.775)), '#e0b840', bevel=0.008, gloss=0.8, shadow=0.45)
    cv.over('#3a4a5a', rect(-0.045, 0.255, 0.105, 0.775) * 0.35)
    tusk(cv, 0.03, 0.75, 0.03, 0.29, 0.045, mount='#e0b840')
    cv.add('#ffffff', poly([(-0.04, 0.26), (-0.01, 0.26), (-0.04, 0.4)]) * 0.12)
    cv.shape(poly([(-0.07, 0.24), (0.03, 0.17), (0.13, 0.24)]), '#e0b840', bevel=0.01, gloss=0.8, shadow=0.35)
    # the table with the narwhal skull and its tusk
    cv.shape(rects([(0.35, 0.72, 0.37, 0.95), (0.75, 0.72, 0.77, 0.95)]), '#3a2010', bevel=0.006, gloss=0.3, shadow=0.4)
    cv.shape(rect(0.31, 0.66, 0.81, 0.78), '#4a6a4a', bevel=0.01, gloss=0.2, shadow=0.45)
    cv.mul(lines([[(0.33 + 0.03 * k, 0.69), (0.33 + 0.03 * k, 0.78)] for k in range(16)], 0.004, caps=False) * rect(0.31, 0.69, 0.81, 0.78), 0.25)
    sx, sy = narwhal_skull(cv, 0.4, 0.62, 0.17, ang=0)
    tusk(cv, sx, sy, 0.99, 0.6, 0.026)
    # Ole Worm, pointing triumphantly from the case to the skull
    hand, m, hh, hand2 = person(cv, 0.22, 0.95, 0.5, '#1a1a20', skin='#e0b090', d=1, arm=102, arm2=-122, robe=0.0, hat='skullcap', hatc='#141418', face='smile')
    hx, hy, hr = hh
    cv.shape(poly([(hx - hr * 0.6, hy + hr * 0.45), (hx + hr * 0.75, hy + hr * 0.45), (hx + hr * 0.25, hy + hr * 1.6)]), '#6a5a4a', bevel=hr * 0.2, gloss=0.2, shadow=0, outline=0.45, ow=0.004)
    ruff(cv, 0.22, 0.95 - 0.5 * 0.79, 0.07)
    for hp in (hand, hand2):
        hand_blob(cv, hp[0], hp[1], 0.016, '#e0b090')
    # a rich nobleman clutching his own expensive unicorn horn in dismay (right)
    hand, m, hh, hand2 = person(cv, 0.97, 0.95, 0.5, '#a8202a', skin='#e8b898', d=-1, arm=(30, 150), arm2=(20, 140), lean=-0.7, robe=0.32, robec='#7a1a20',
                                legs='#f0e0c0', hat=None, face='gasp')
    cv.over('#e8c040', lines([[(0.93 + 0.02 * k, 0.6), (0.93 + 0.02 * k, 0.72)] for k in range(5)], 0.004) * m * 0.8)
    hx, hy, hr = hh
    ruff(cv, 0.97 + 0.04, 0.95 - 0.5 * 0.79, 0.06)
    plumed_hat(cv, hx, hy, hr, d=-1)
    tusk(cv, 0.9, 0.84, 1.13, 0.4, 0.035, mount='#e0b840')
    hand_blob(cv, 0.96, 0.69, 0.016, '#e8b898')
    hand_blob(cv, 1.02, 0.6, 0.016, '#e8b898')
    # window light from the right
    cv.add('#ffe6b0', poly([(1.3, 0.05), (1.3, 0.55), (0.3, 1.0), (0.6, 0.2)], soft=30.0) * 0.12)


def narwhal_skull_top(cv, x, y, s, ang=0.0, bone='#ddcca4'):
    """Narwhal skull seen from above, snout toward ang: a broad bony shield with deep eye sockets and the blowhole
    hollow; the tusk grows from the left of the snout. Returns the tusk root."""
    T = lambda pts: tf(pts, x, y, s, ang)
    shield = poly(T([(-0.44, 0.0), (-0.4, -0.2), (-0.26, -0.33), (-0.04, -0.37), (0.1, -0.3), (0.22, -0.17), (0.42, -0.1), (0.5, -0.04), (0.5, 0.04),
                     (0.42, 0.1), (0.22, 0.17), (0.1, 0.3), (-0.04, 0.37), (-0.26, 0.33), (-0.4, 0.2)]))
    cv.shape(shield, rgrad(x - s * 0.1, y - s * 0.15, s * 0.6, lighten(bone, 0.18), darken(bone, 0.3)), bevel=s * 0.1, gloss=0.3, shadow=0.5, outline=0.7)
    for sg in (-1, 1):
        ox, oy = T([(-0.02, sg * 0.27)])[0]
        cv.shape(ell(ox, oy, s * 0.085, s * 0.075), '#2a1a0c', bevel=s * 0.03, depth=-1.3, shadow=0, outline=0.5, ow=0.004)
    bx, by = T([(-0.14, 0.0)])[0]
    cv.shape(ell(bx, by, s * 0.1, s * 0.09), '#4a3418', bevel=s * 0.04, depth=-1.2, shadow=0, outline=0.4, ow=0.004)
    cv.shape(ell(*T([(-0.13, -0.035)])[0], s * 0.03, s * 0.03), '#1a0e06', bevel=0, shadow=0, outline=0)
    cv.shape(ell(*T([(-0.13, 0.035)])[0], s * 0.03, s * 0.03), '#1a0e06', bevel=0, shadow=0, outline=0)
    cv.mul(lines([T([(-0.4, 0.0), (-0.25, 0.0)]), T([(0.05, 0.0), (0.45, 0.0)]), T([(-0.3, -0.25), (-0.18, -0.12), (0.0, -0.12)]),
                  T([(-0.3, 0.25), (-0.18, 0.12), (0.0, 0.12)])], s * 0.012) * shield, 0.45)
    return T([(0.36, -0.1)])[0]


def hz_museum_wormianum():
    cv = Canvas(40106)
    rng = np.random.default_rng(4106)
    if WIDE:
        _wormianum_splash(cv)
        return fin(cv, 'gold', 'gold')
    cv.fill(textured(cv, '#4a2e18', 10, 0.3))
    for y in (0.3, 0.56):
        cv.shape(rect(-0.05, y, 1.05, y + 0.03), '#6a4422', bevel=0.008, gloss=0.3, shadow=0.45)
    boxes_rows(cv, -0.05, 1.05, (0.3, 0.56), rng, h=0.13, cols=('#7a5a3a', '#4a6a4a', '#8a6a44', '#5a7a5a'))
    cv.mul(rect(-0.05, -0.05, 1.05, 1.05), 0.4)
    cv.add('#ffd890', hmask(0.1, 1.2) * 0.3)
    # the little shelf, the skull lying on it, the tusk across the whole button
    cv.shape(rect(0.04, 0.84, 0.66, 0.885), '#8a5a2e', bevel=0.012, gloss=0.4, shadow=0.5)
    cv.shape(poly([(0.12, 0.885), (0.2, 0.885), (0.12, 0.97)]), '#5a3a1e', bevel=0.008, gloss=0.3, shadow=0.35)
    tx, ty = narwhal_skull_top(cv, 0.29, 0.69, 0.5, ang=40)
    tusk(cv, tx, ty, 0.885, 0.1, 0.095, taper=0.7, groove=0.55)
    return fin(cv, 'gold', 'gold')


ICONS['hz_museum_wormianum'] = hz_museum_wormianum


# ============================================================== 7. Kempelen's Chess Turk (World)
def chess_piece(cx, base, h, kind='pawn', ang=0.0):
    """Mask of a chess piece (pawn, king, queen, rook), optionally rotated (flying)."""
    w = h * 0.5
    m = union(ell(cx, base - h * 0.05, w * 0.5, h * 0.08), rect(cx - w * 0.5, base - h * 0.08, cx + w * 0.5, base - h * 0.02),
              poly([(cx - w * 0.38, base - h * 0.1), (cx + w * 0.38, base - h * 0.1), (cx + w * 0.16, base - h * 0.62), (cx - w * 0.16, base - h * 0.62)]))
    if kind == 'pawn':
        m = union(m, ell(cx, base - h * 0.62, w * 0.3, h * 0.05), ell(cx, base - h * 0.78, w * 0.26))
    elif kind == 'rook':
        m = union(m, rect(cx - w * 0.32, base - h * 0.95, cx + w * 0.32, base - h * 0.6))
    elif kind == 'queen':
        m = union(m, poly([(cx - w * 0.3, base - h * 0.6), (cx + w * 0.3, base - h * 0.6), (cx + w * 0.38, base - h * 0.9), (cx, base - h * 0.8), (cx - w * 0.38, base - h * 0.9)]),
                  ell(cx, base - h * 0.95, w * 0.1))
    else:
        m = union(m, poly([(cx - w * 0.28, base - h * 0.6), (cx + w * 0.28, base - h * 0.6), (cx + w * 0.22, base - h * 0.85), (cx - w * 0.22, base - h * 0.85)]),
                  rect(cx - w * 0.05, base - h * 1.08, cx + w * 0.05, base - h * 0.84), rect(cx - w * 0.16, base - h * 1.0, cx + w * 0.16, base - h * 0.95))
    if ang:
        m = rot(m, ang, cx, base - h * 0.5)
    return m


def chessboard(cv, q, n=8, light='#efe0c0', dark='#4a2a14', frame='#5a2e14', fw=0.012):
    (a, b, c, d) = q
    outer = poly([(a[0] - fw, a[1] - fw * 0.6), (b[0] + fw, b[1] - fw * 0.6), (c[0] + fw * 1.2, c[1] + fw), (d[0] - fw * 1.2, d[1] + fw)])
    cv.shape(outer, frame, bevel=fw * 0.5, gloss=0.5, shadow=0.4)
    cv.over(light, poly(list(q)))
    f = quadmap(q)
    ps = []
    for i in range(n):
        for j in range(n):
            if (i + j) % 2:
                u0, u1, v0, v1 = i / n, (i + 1) / n, j / n, (j + 1) / n
                ps.append([f(u0, v0), f(u1, v0), f(u1, v1), f(u0, v1)])
    cv.over(dark, polys(ps, soft=0.4))
    cv.add('#ffffff', poly(list(q)) * vmask(c[1], a[1]) * 0.08)


def cabinet(cv, x0, y0, x1, y1, wood='#6a2e14', brass='#d8a840', open_door=False, crack=None):
    """Kempelen's cabinet: three front doors and a long drawer, brass fittings, short legs; the board goes on top."""
    k = min(1.0, (y1 - y0) / 0.28)
    cv.shape(rects([(x0 + 0.02 * k, y1 - 0.01 * k, x0 + 0.05 * k, y1 + 0.04 * k), (x1 - 0.05 * k, y1 - 0.01 * k, x1 - 0.02 * k, y1 + 0.04 * k)]), brass,
             bevel=0.006 * k, gloss=0.6, shadow=0.4)
    top = poly([(x0 - 0.01 * k, y0 - 0.035 * k), (x1 + 0.01 * k, y0 - 0.035 * k), (x1 + 0.02 * k, y0 + 0.005 * k), (x0 - 0.02 * k, y0 + 0.005 * k)])
    body = rect(x0, y0, x1, y1)
    wtex = textured(cv, wood, 20, 0.2)
    cv.shape(body, wtex, bevel=0.012 * k, gloss=0.5, shadow=0.5)
    cv.shape(top, lighten(wood, 0.12), bevel=0.008 * k, gloss=0.6, shadow=0.3)
    xm = x0 + (x1 - x0) * 0.62
    dy = y0 + (y1 - y0) * 0.72
    e = 0.015 * k
    panels = [(x0 + e, y0 + 0.02 * k, (x0 + xm) / 2 - 0.006 * k, dy - 0.01 * k), ((x0 + xm) / 2 + 0.006 * k, y0 + 0.02 * k, xm - 0.01 * k, dy - 0.01 * k),
              (xm + 0.01 * k, y0 + 0.02 * k, x1 - e, dy - 0.01 * k), (x0 + e, dy + 0.01 * k, x1 - e, y1 - e)]
    for (a, b, c, d) in panels:
        cv.shape(rect(a, b, c, d), lighten(wood, 0.06), bevel=0.008 * k, depth=-0.8, gloss=0.3, shadow=0, outline=0.5)
        i1, i2 = 0.008 * k, 0.013 * k
        if c - a > 2.5 * i2 and d - b > 2.5 * i2:
            cv.shape(sub(rect(a + i1, b + i1, c - i1, d - i1), rect(a + i2, b + i2, c - i2, d - i2)), brass, bevel=0.002, gloss=0.6, shadow=0, outline=0.3)
    for (a, b, c, d) in panels:
        kx, ky = (a + c) / 2 + (0.02 * k if c < xm else 0), (b + d) / 2
        cv.shape(ell(kx, ky, 0.008 * k, 0.01 * k), brass, bevel=0.004 * k, gloss=0.7, shadow=0.2)
    if crack:
        gx, gy0, gy1, gw = crack
        cv.over('#060302', poly([(gx - gw * 0.5, gy0), (gx + gw * 0.5, gy0), (gx + gw * 0.4, gy1), (gx - gw * 0.4, gy1)], soft=0.8))
        ey = gy0 + (gy1 - gy0) * 0.3
        for sg in (-1, 1):
            cv.shape(ell(gx + sg * gw * 0.22, ey, gw * 0.2, gw * 0.15), '#f8f6f0', bevel=0.002, gloss=0.5, shadow=0, outline=0.3, ow=0.002)
            cv.over('#1a1008', ell(gx + sg * gw * 0.22 - gw * 0.05, ey - gw * 0.02, gw * 0.09))
    return xm, dy


def turk(cv, cx, base, s, pose='lift'):
    """The automaton: a stately carved figure in turban and fur-trimmed crimson robe, seated behind the cabinet.
    base = the cabinet top (his waist is hidden). pose 'lift' (lifting a piece) or 'sweep' (arm flung out, pipe)."""
    robe, gold, fur, skin = '#a8202a', '#e8c060', '#d8c4a4', '#c89468'
    # arm behind (resting on the cushion / holding the pipe)
    if pose == 'lift':
        cv.shape(ell(cx + 0.36 * s, base - 0.03 * s, 0.1 * s, 0.045 * s), '#2a6a4a', bevel=0.02 * s, gloss=0.4, shadow=0.35)
        back_arm = [(cx + 0.18 * s, base - 0.36 * s), (cx + 0.3 * s, base - 0.18 * s), (cx + 0.36 * s, base - 0.08 * s)]
    else:
        back_arm = [(cx - 0.18 * s, base - 0.36 * s), (cx - 0.3 * s, base - 0.2 * s), (cx - 0.24 * s, base - 0.12 * s)]
    torso = poly([(cx - 0.21 * s, base + 0.03 * s), (cx - 0.25 * s, base - 0.28 * s), (cx - 0.17 * s, base - 0.42 * s), (cx + 0.17 * s, base - 0.42 * s),
                  (cx + 0.25 * s, base - 0.28 * s), (cx + 0.21 * s, base + 0.03 * s)])
    cv.shape(torso, rgrad(cx - 0.1 * s, base - 0.4 * s, 0.6 * s, '#d83a40', '#6a1018'), bevel=0.05 * s, gloss=0.35, shadow=0.45)
    cv.shape(poly([(cx - 0.07 * s, base - 0.42 * s), (cx + 0.07 * s, base - 0.42 * s), (cx + 0.035 * s, base + 0.03 * s), (cx - 0.035 * s, base + 0.03 * s)]), gold,
             bevel=0.02 * s, gloss=0.5, shadow=0, outline=0.4)
    cv.mul(lines([[(cx - 0.05 * s, base - 0.35 * s + k * 0.06 * s), (cx + 0.05 * s, base - 0.35 * s + k * 0.06 * s)] for k in range(6)], 0.006 * s, caps=False) *
           poly([(cx - 0.07 * s, base - 0.42 * s), (cx + 0.07 * s, base - 0.42 * s), (cx + 0.035 * s, base + 0.03 * s), (cx - 0.035 * s, base + 0.03 * s)]), 0.35)
    for sg in (-1, 1):
        cv.shape(ribbon([(cx + sg * 0.1 * s, base - 0.43 * s), (cx + sg * 0.07 * s, base - 0.2 * s), (cx + sg * 0.05 * s, base + 0.03 * s)], 0.07 * s, 0.05 * s), fur,
                 bevel=0.025 * s, gloss=0.1, shadow=0.25, outline=0.45, ow=0.004)
    cv.shape(ribbon([(cx - 0.2 * s, base - 0.4 * s), (cx, base - 0.45 * s), (cx + 0.2 * s, base - 0.4 * s)], 0.08 * s, 0.08 * s), fur, bevel=0.03 * s, gloss=0.1, shadow=0.3, outline=0.45, ow=0.004)
    # head: carved and painted wood, calm, black moustache and short beard
    hx, hy, hr = cx, base - 0.56 * s, 0.085 * s
    cv.shape(rect(hx - hr * 0.45, hy + hr * 0.6, hx + hr * 0.45, base - 0.42 * s), darken(skin, 0.1), bevel=0.01 * s, gloss=0.3, shadow=0.2)
    cv.shape(ell(hx, hy, hr, hr * 1.15), rgrad(hx - hr * 0.4, hy - hr * 0.5, hr * 2.2, '#e8b888', '#9a6438'), bevel=hr * 0.5, gloss=0.5, shadow=0.3)
    cv.shape(poly([(hx - hr * 0.75, hy + hr * 0.35), (hx + hr * 0.75, hy + hr * 0.35), (hx + hr * 0.35, hy + hr * 1.35), (hx - hr * 0.35, hy + hr * 1.35)]), '#1a120c',
             bevel=hr * 0.2, gloss=0.3, shadow=0, outline=0.4, ow=0.003)
    cv.shape(ell(hx, hy + hr * 0.15, hr * 0.42, hr * 0.5), rgrad(hx - hr * 0.2, hy, hr, '#e8b888', '#a87040'), bevel=hr * 0.2, gloss=0.4, shadow=0, outline=0)
    cv.shape(ribbon([(hx - hr * 0.7, hy + hr * 0.55), (hx - hr * 0.3, hy + hr * 0.32), (hx, hy + hr * 0.4), (hx + hr * 0.3, hy + hr * 0.32), (hx + hr * 0.7, hy + hr * 0.55)],
                    hr * 0.22, hr * 0.12), '#1a120c', bevel=hr * 0.08, gloss=0.4, shadow=0, outline=0.3, ow=0.003)
    for sg in (-1, 1):
        cv.shape(ell(hx + sg * hr * 0.38, hy - hr * 0.08, hr * 0.17, hr * 0.1), '#f2ece0', bevel=0, shadow=0, outline=0.5, ow=0.003)
        cv.shape(ell(hx + sg * hr * 0.38, hy - hr * 0.08, hr * 0.08), '#1a120c', bevel=0, shadow=0, outline=0)
        cv.shape(line([(hx + sg * hr * 0.6, hy - hr * 0.3), (hx + sg * hr * 0.15, hy - hr * 0.34)], hr * 0.1), '#2a1a10', bevel=0, shadow=0, outline=0)
    cv.shape(poly([(hx - hr * 0.08, hy - hr * 0.1), (hx + hr * 0.1, hy + hr * 0.25), (hx - hr * 0.08, hy + hr * 0.25)]), '#b07848', bevel=hr * 0.05, gloss=0.3, shadow=0, outline=0.3, ow=0.002)
    # turban with a jewel and a white plume
    tb = union(ell(hx, hy - hr * 1.35, hr * 1.55, hr * 1.0), ell(hx - hr * 0.6, hy - hr * 1.15, hr * 0.8, hr * 0.6), ell(hx + hr * 0.6, hy - hr * 1.15, hr * 0.8, hr * 0.6))
    cv.shape(tb, rgrad(hx - hr * 0.6, hy - hr * 1.8, hr * 3.0, '#ffffff', '#c8bca8'), bevel=hr * 0.5, gloss=0.3, shadow=0.35)
    cv.mul(lines([[(hx - hr * 1.4, hy - hr * (1.0 + 0.3 * k)), (hx, hy - hr * (1.4 + 0.3 * k)), (hx + hr * 1.4, hy - hr * (1.0 + 0.3 * k))] for k in range(3)], hr * 0.08) * tb, 0.25)
    cv.shape(ribbon(bez((hx + hr * 0.05, hy - hr * 2.0), (hx + hr * 0.4, hy - hr * 3.2), (hx + hr * 1.2, hy - hr * 3.4), 12), hr * 0.35, hr * 0.12), '#f8f4ec',
             bevel=hr * 0.12, gloss=0.3, shadow=0.25, outline=0.45, ow=0.003)
    cv.shape(ell(hx, hy - hr * 1.75, hr * 0.28, hr * 0.32), '#2a8a5a', bevel=hr * 0.12, gloss=0.9, shadow=0.2)
    cv.shape(ell(hx, hy - hr * 1.75, hr * 0.12), '#e8c060', bevel=hr * 0.05, gloss=0.9, shadow=0)
    # arms
    sleeve = lambda pts: cv.shape(line(pts, 0.085 * s), robe, bevel=0.03 * s, gloss=0.35, shadow=0.35, outline=0.5, ow=0.004)
    sleeve(back_arm)
    cv.shape(ell(back_arm[-1][0], back_arm[-1][1], 0.035 * s, 0.03 * s), skin, bevel=0.015 * s, gloss=0.4, shadow=0.2)
    if pose == 'lift':
        fa = [(cx - 0.18 * s, base - 0.36 * s), (cx - 0.33 * s, base - 0.24 * s), (cx - 0.34 * s, base - 0.12 * s)]
    else:
        fa = [(cx + 0.18 * s, base - 0.36 * s), (cx + 0.42 * s, base - 0.3 * s), (cx + 0.62 * s, base - 0.36 * s)]
    sleeve(fa)
    cv.shape(ell(fa[1][0], fa[1][1], 0.05 * s, 0.035 * s), fur, bevel=0.015 * s, gloss=0.1, shadow=0, outline=0.4, ow=0.003)
    hx2, hy2 = fa[-1]
    cv.shape(ell(hx2, hy2, 0.04 * s, 0.035 * s), skin, bevel=0.015 * s, gloss=0.4, shadow=0.2)
    return (hx2, hy2), back_arm[-1]


def hidden_master(cv, x, base, s):
    """The cramped chess master inside the cabinet, knees to chin, candle in hand, grinning."""
    cv.add('#ffb050', ell(x + 0.1 * s, base - 0.4 * s, 0.5 * s, 0.4 * s, soft=10.0) * 0.5)
    legs = lines([[(x - 0.12 * s, base - 0.1 * s), (x + 0.18 * s, base - 0.42 * s), (x + 0.2 * s, base - 0.04 * s)]], 0.12 * s)
    body = ribbon([(x - 0.14 * s, base - 0.06 * s), (x - 0.12 * s, base - 0.35 * s), (x - 0.04 * s, base - 0.55 * s)], 0.22 * s, 0.18 * s)
    cv.shape(body, '#f0ece0', bevel=0.04 * s, gloss=0.2, shadow=0.3)
    cv.shape(legs, '#3a3040', bevel=0.04 * s, gloss=0.2, shadow=0.3)
    hx, hy = x + 0.04 * s, base - 0.62 * s
    cv.shape(ell(hx, hy, 0.1 * s, 0.11 * s), '#e0aa80', bevel=0.04 * s, gloss=0.3, shadow=0.2)
    cv.shape(ell(hx - 0.02 * s, hy - 0.06 * s, 0.1 * s, 0.06 * s) * band(-1, hy - 0.04 * s), '#5a3a20', bevel=0.02 * s, gloss=0.3, shadow=0, outline=0.4)
    cv.shape(pie(hx + 0.02 * s, hy + 0.03 * s, 0.065 * s, 0, 180), '#f8f8f0', bevel=0.005, gloss=0.3, shadow=0, outline=0.6, ow=0.003)
    cv.mul(line([(hx - 0.035 * s, hy + 0.03 * s), (hx + 0.08 * s, hy + 0.03 * s)], 0.004 * s), 0.6)
    for sg in (-1, 1):
        cv.shape(ell(hx + 0.02 * s + sg * 0.035 * s, hy - 0.02 * s, 0.012 * s, 0.016 * s), '#1a120c', bevel=0, shadow=0, outline=0)
    cx2, cy2 = x + 0.26 * s, base - 0.5 * s
    cv.shape(lines([[(x - 0.06 * s, base - 0.45 * s), (x + 0.12 * s, base - 0.4 * s), (cx2, cy2 + 0.06 * s)]], 0.07 * s), '#f0ece0', bevel=0.02 * s, gloss=0.2, shadow=0.2)
    cv.shape(rect(cx2 - 0.02 * s, cy2 - 0.12 * s, cx2 + 0.02 * s, cy2 + 0.04 * s), '#f4ecd0', bevel=0.01 * s, gloss=0.4, shadow=0.2)
    cv.glow(ell(cx2, cy2 - 0.17 * s, 0.05 * s), '#ffb040', 0.1 * s, 0.9)
    K.flame(cv, cx2, cy2 - 0.12 * s, 0.1 * s, glow=False)


def bicorne_profile(cv, hx, hy, hr, col='#141418'):
    m = poly([(hx - hr * 2.0, hy - hr * 0.35), (hx - hr * 1.2, hy - hr * 1.1), (hx, hy - hr * 1.6), (hx + hr * 1.2, hy - hr * 1.1), (hx + hr * 2.0, hy - hr * 0.35),
              (hx + hr * 1.0, hy - hr * 0.75), (hx, hy - hr * 0.85), (hx - hr * 1.0, hy - hr * 0.75)])
    cv.shape(m, col, bevel=hr * 0.25, gloss=0.4, shadow=0.3)
    cv.shape(ell(hx - hr * 0.2, hy - hr * 1.0, hr * 0.28), '#2a4ab0', bevel=hr * 0.05, gloss=0.4, shadow=0, outline=0.3)
    cv.shape(ell(hx - hr * 0.2, hy - hr * 1.0, hr * 0.18), '#f4f4f4', bevel=0, shadow=0, outline=0)
    cv.shape(ell(hx - hr * 0.2, hy - hr * 1.0, hr * 0.09), '#c02a2a', bevel=0, shadow=0, outline=0)


def napoleon(cv, x, base, s):
    """Seated in profile facing left, leaning back in astonishment: grey coat, white breeches, boots, bicorne."""
    cv.shape(union(rect(x + 0.1 * s, base - 0.95 * s, x + 0.16 * s, base), rect(x - 0.22 * s, base - 0.5 * s, x + 0.16 * s, base - 0.44 * s),
                   rect(x - 0.22 * s, base - 0.46 * s, x - 0.18 * s, base)), '#c89a40', bevel=0.012 * s, gloss=0.7, shadow=0.4)
    cv.shape(rrect(x - 0.24 * s, base - 0.55 * s, x + 0.14 * s, base - 0.47 * s, 0.03 * s), '#2a4a8a', bevel=0.02 * s, gloss=0.3, shadow=0.3)
    cv.shape(rrect(x + 0.08 * s, base - 0.95 * s, x + 0.16 * s, base - 0.55 * s, 0.03 * s), '#2a4a8a', bevel=0.02 * s, gloss=0.3, shadow=0.3)
    thigh = lines([[(x + 0.02 * s, base - 0.56 * s), (x - 0.26 * s, base - 0.6 * s)]], 0.12 * s)
    cv.shape(thigh, '#f2efe6', bevel=0.04 * s, gloss=0.3, shadow=0.3)
    boot = lines([[(x - 0.27 * s, base - 0.58 * s), (x - 0.3 * s, base - 0.06 * s)]], 0.11 * s)
    cv.shape(union(boot, ell(x - 0.35 * s, base - 0.04 * s, 0.1 * s, 0.045 * s)), '#141418', bevel=0.03 * s, gloss=0.6, shadow=0.35)
    torso = ribbon([(x + 0.03 * s, base - 0.56 * s), (x + 0.07 * s, base - 0.75 * s), (x + 0.12 * s, base - 0.95 * s)], 0.24 * s, 0.2 * s)
    tails = poly([(x + 0.0 * s, base - 0.62 * s), (x + 0.14 * s, base - 0.6 * s), (x + 0.12 * s, base - 0.4 * s), (x + 0.04 * s, base - 0.42 * s)])
    cv.shape(union(torso, tails), '#7a7e84', bevel=0.04 * s, gloss=0.3, shadow=0.35)
    cv.shape(ribbon([(x + 0.0 * s, base - 0.6 * s), (x + 0.04 * s, base - 0.78 * s), (x + 0.07 * s, base - 0.93 * s)], 0.07 * s, 0.06 * s), '#f2efe6', bevel=0.02 * s, gloss=0.3, shadow=0, outline=0.3)
    hx, hy, hr = x + 0.09 * s, base - 1.06 * s, 0.075 * s
    cv.shape(ell(hx, hy, hr, hr * 1.05), '#ecc0a0', bevel=hr * 0.5, gloss=0.3, shadow=0.25)
    cv.shape(poly([(hx - hr * 0.85, hy - hr * 0.2), (hx - hr * 1.25, hy + hr * 0.15), (hx - hr * 0.85, hy + hr * 0.25)]), '#ecc0a0', bevel=hr * 0.1, gloss=0.3, shadow=0, outline=0.4, ow=0.003)
    cv.shape(ell(hx - hr * 0.5, hy - hr * 0.15, hr * 0.14, hr * 0.17), '#1a120c', bevel=0, shadow=0, outline=0)
    cv.shape(ell(hx - hr * 0.62, hy + hr * 0.55, hr * 0.14, hr * 0.2), '#5a1a14', bevel=0, shadow=0, outline=0)
    cv.shape(ell(hx + hr * 0.25, hy - hr * 0.35, hr * 0.8, hr * 0.5) * band(-1, hy - hr * 0.2), '#2a1a10', bevel=hr * 0.2, gloss=0.4, shadow=0, outline=0.4)
    bicorne_profile(cv, hx + hr * 0.15, hy, hr)
    for (dx, dy) in ((-0.06, 0.0), (0.02, -0.03)):
        arm = [(x + 0.1 * s, base - 0.9 * s), (x - 0.02 * s + dx * s, base - 1.0 * s + dy * s), (x - 0.1 * s + dx * s, base - 1.16 * s + dy * s)]
        cv.shape(line(arm, 0.065 * s), '#7a7e84', bevel=0.02 * s, gloss=0.3, shadow=0.3)
        cv.shape(ell(arm[-1][0], arm[-1][1], 0.03 * s, 0.035 * s), '#ecc0a0', bevel=0.012 * s, gloss=0.3, shadow=0.2)


def _turk_splash(cv):
    rng = np.random.default_rng(407)
    # a gilded hall at Schoenbrunn: cream walls, gold pilasters, tall mirrors, a chandelier
    cv.fill(vgrad('#e8d6aa', '#b8986a', 0.0, 0.72))
    for x in np.arange(-0.25, 1.4, 0.3):
        cv.shape(rrect(x + 0.05, 0.12, x + 0.25, 0.62, 0.02), vgrad('#c8d0d8', '#8a96a4', 0.12, 0.62), bevel=0.01, depth=-0.8, gloss=0.4, shadow=0, outline=0.5)
        cv.shape(sub(rrect(x + 0.04, 0.11, x + 0.26, 0.63, 0.025), rrect(x + 0.05, 0.12, x + 0.25, 0.62, 0.02)), '#d8a840', bevel=0.004, gloss=0.7, shadow=0.3)
        cv.shape(rect(x - 0.02, 0.0, x + 0.02, 0.72), vgrad('#f0d070', '#a87a28', 0.0, 0.72), bevel=0.01, gloss=0.7, shadow=0.35)
    cv.shape(band(0.0, 0.04), '#d8a840', bevel=0.008, gloss=0.6, shadow=0.4)
    cv.over(vgrad('#8a4a2a', '#3a1a0c', 0.72, 1.0), band(0.72, 1.1, 1.0))
    cv.mul(lines([((x, 0.72), (x - 0.15, 1.05)) for x in np.arange(-0.4, 1.6, 0.06)] + [((x, 0.72), (x + 0.15, 1.05)) for x in np.arange(-0.4, 1.6, 0.06)], 0.002) * band(0.72, 1.1), 0.25)
    # chandelier
    cv.shape(line([(0.5, -0.05), (0.5, 0.08)], 0.006), '#c8a040', bevel=0.002, shadow=0, outline=0.3)
    cv.shape(union(arc(0.5, 0.1, 0.12, 0.04, 0, 180, 0.01), ell(0.5, 0.1, 0.025, 0.04)), '#d8b050', bevel=0.004, gloss=0.7, shadow=0.3)
    for k in range(5):
        x = 0.38 + k * 0.06
        y = 0.1 + 0.04 * math.sin(math.pi * k / 4)
        cv.glow(ell(x, y - 0.02, 0.02), '#ffd070', 0.04, 0.6)
        K.flame(cv, x, y - 0.01, 0.03, glow=False)
    sparkles(cv, 30, 0.38, 0.1, 0.62, 0.2, '#ffffff', 0.002, 0.004, a=0.9, glow=0.5)
    # courtiers gasping (behind)
    for (x, c, hat, hc, d, arm) in ((-0.18, '#5a7ab0', 'bun', '#3a2a1a', 1, (150, 200)), (-0.06, '#f0d0d8', 'long', '#6a4a2a', 1, (140, 190)),
                                    (1.06, '#3a5a3a', 'wig', '#f0ece4', -1, (160, 160)), (1.18, '#e8d8a0', 'bun', '#2a1a10', -1, (150, 200))):
        hand, m, hh, _ = person(cv, x, 0.86, 0.5, c, skin='#ecc0a0', d=d, arm=arm, arm2=10, robe=0.0 if hat in ('bun', 'long') else 0.3, legs='#f0ece4',
                                hat=hat, hatc=hc, face='gasp')
        if hand is not None:
            hand_blob(cv, hand[0], hand[1], 0.014, '#ecc0a0')
    # the cabinet, doors open on brass gears, a cut-away of the secret
    x0, x1, y0, y1 = 0.12, 0.74, 0.6, 0.88
    xm, dy = cabinet(cv, x0, y0, x1, y1)
    cv.shape(rect(x0 + 0.015, y0 + 0.02, xm - 0.01, dy - 0.01), '#1a0c06', bevel=0.004, depth=-1, shadow=0, outline=0.5)
    gx = [(x0 + 0.08, y0 + 0.08, 0.05), (x0 + 0.18, y0 + 0.11, 0.04), (x0 + 0.27, y0 + 0.07, 0.035), (x0 + 0.33, y0 + 0.14, 0.03), (x0 + 0.1, y0 + 0.16, 0.025)]
    for (a, b, r) in gx:
        cv.shape(K.gear(a, b, r, teeth=10, hole=0.3), '#e0b040', bevel=0.006, gloss=0.7, shadow=0.3)
    cv.shape(poly([(x0 + 0.015, y0 + 0.02), (x0 - 0.12, y0 - 0.0), (x0 - 0.12, dy + 0.02), (x0 + 0.015, dy - 0.01)]), '#7a3a1a', bevel=0.01, gloss=0.4, shadow=0.45)
    cut = poly([(xm + 0.01, y0 + 0.02), (x1 - 0.015, y0 + 0.02), (x1 - 0.015, y1 - 0.015), (xm + 0.01, y1 - 0.015)])
    cv.shape(cut, '#2a160a', bevel=0.004, depth=-1, shadow=0, outline=0.6)
    clipped(cv, cut, lambda: hidden_master(cv, xm + 0.08, y1 - 0.02, 0.36))
    cv.mul(lines([[(xm + 0.012, y0 + 0.02), (xm + 0.02, y0 + 0.06), (xm + 0.01, y0 + 0.1), (xm + 0.022, y0 + 0.16), (xm + 0.01, y1 - 0.02)]], 0.008), 0.0)
    # the automaton, every piece swept off the board and flying
    q = ((0.3, 0.535), (0.58, 0.535), (0.62, 0.59), (0.26, 0.59))
    turk(cv, 0.44, 0.585, 0.62, pose='sweep')
    chessboard(cv, q, n=8)
    cv.shape(chess_piece(0.31, 0.58, 0.045, 'pawn'), '#f4ece0', bevel=0.006, gloss=0.6, shadow=0.35)
    fl = [((0.68, 0.42, 'pawn', 30, 'w')), (0.74, 0.32, 'king', -40, 'b'), (0.8, 0.4, 'rook', 70, 'w'), (0.86, 0.26, 'pawn', -20, 'b'), (0.7, 0.24, 'queen', 50, 'w'),
          (0.92, 0.36, 'pawn', 100, 'w'), (0.78, 0.18, 'pawn', -70, 'b'), (0.95, 0.22, 'rook', 20, 'b'), (0.64, 0.33, 'pawn', -110, 'b'), (0.88, 0.48, 'king', 160, 'w')]
    for (x, y, k, a, c) in fl:
        cv.shape(chess_piece(x, y, 0.05, k, a), '#f4ece0' if c == 'w' else '#2a1a12', bevel=0.007, gloss=0.6, shadow=0.35)
    cv.add('#ffffff', lines([[(0.6, 0.5), (0.66, 0.44)], [(0.62, 0.53), (0.7, 0.5)], [(0.6, 0.47), (0.64, 0.38)]], 0.003) * 0.6)
    # Napoleon, leaning back in astonishment
    napoleon(cv, 0.95, 0.94, 0.5)


def hz_kempelens_chess_turk():
    cv = Canvas(40107)
    if WIDE:
        _turk_splash(cv)
        return fin(cv, 'gold', 'gold')
    # theatre curtain and candlelight
    fold = np.sin(XN * 40) * 0.5 + 0.5
    cv.fill(np.clip(full3('#7a1418') * (0.55 + 0.5 * fold[..., None]), 0, 1))
    cv.mul(np.clip(1 - rmask(0.55, 0.45, 0.8), 0, 1), 0.6)
    cv.add('#ffc060', ell(0.55, 0.4, 0.4, 0.4, soft=40.0) * 0.35)
    q = ((0.22, 0.545), (0.8, 0.545), (0.88, 0.64), (0.14, 0.64))
    turk(cv, 0.55, 0.6, 0.72, pose='lift')
    cabinet(cv, 0.08, 0.665, 0.92, 0.93, crack=(0.335, 0.69, 0.88, 0.11))
    chessboard(cv, q, n=6, light='#f6e6c4', dark='#3a2010', fw=0.016)
    for (x, y, k, c) in ((0.42, 0.6, 'pawn', 'b'), (0.62, 0.59, 'rook', 'b'), (0.7, 0.635, 'pawn', 'w'), (0.52, 0.64, 'king', 'w')):
        cv.shape(chess_piece(x, y, 0.09, k), '#f4ece0' if c == 'w' else '#2a1a12', bevel=0.01, gloss=0.6, shadow=0.35)
    hx, hy = 0.55 - 0.34 * 0.72, 0.6 - 0.12 * 0.72
    cv.shape(chess_piece(hx, hy + 0.06, 0.1, 'queen'), '#f8f2e6', bevel=0.01, gloss=0.6, shadow=0.4)
    cv.shape(ell(hx + 0.005, hy + 0.0, 0.032, 0.026), '#c89468', bevel=0.012, gloss=0.4, shadow=0.2)
    return fin(cv, 'gold', 'gold')


ICONS['hz_kempelens_chess_turk'] = hz_kempelens_chess_turk


# ============================================================== 8. Barnum's American Museum (World)
def framed(cv, x0, y0, x1, y1, border='#b8282a', trim='#e8c050', field='#f2e6c8', bw=None):
    bw = bw or (x1 - x0) * 0.07
    cv.shape(rect(x0, y0, x1, y1), border, bevel=bw * 0.4, gloss=0.4, shadow=0.45)
    cv.shape(sub(rect(x0 + bw * 0.4, y0 + bw * 0.4, x1 - bw * 0.4, y1 - bw * 0.4), rect(x0 + bw * 0.6, y0 + bw * 0.6, x1 - bw * 0.6, y1 - bw * 0.6)), trim,
             bevel=bw * 0.1, gloss=0.6, shadow=0, outline=0.3)
    inner = rect(x0 + bw, y0 + bw, x1 - bw, y1 - bw)
    cv.over(field if not isinstance(field, str) else C(field), inner) if isinstance(field, str) else cv.over(field, inner)
    return inner, (x0 + bw, y0 + bw, x1 - bw, y1 - bw)


def mermaid(cv, x0, y0, x1, y1):
    """The 'Feejee mermaid' as a showman painted it: a grinning monkey's head and arms on a green fish tail."""
    w, h = x1 - x0, y1 - y0
    cx = (x0 + x1) / 2
    P = lambda u, v: (x0 + u * w, y0 + v * h)
    k = min(w, h * 0.6)
    cv.over(vgrad('#bfe0e8', '#3a8aa8', y0 + h * 0.55, y1), rect(x0, y0 + h * 0.6, x1, y1))
    cv.add('#ffffff', lines([[P(0.05 + 0.3 * i, 0.72 + 0.08 * j), P(0.2 + 0.3 * i, 0.7 + 0.08 * j)] for i in range(3) for j in range(3)], k * 0.02) * rect(x0, y0 + h * 0.6, x1, y1) * 0.5)
    tail = ribbon(bez(P(0.52, 0.48), P(0.75, 0.68), P(0.4, 0.86), 18), k * 0.42, k * 0.12)
    cv.shape(tail, rgrad(cx - k * 0.2, y0 + h * 0.55, k * 1.2, '#7ad0a0', '#1a6a5a'), bevel=k * 0.08, gloss=0.5, shadow=0.35)
    sc = []
    for (u, v) in bez((0.55, 0.52), (0.72, 0.68), (0.45, 0.82), 8)[1:-1]:
        sc.append(arc(*P(u, v), k * 0.07, k * 0.05, 0, 180, k * 0.015))
    cv.mul(union(*sc) * tail, 0.35)
    fin_ = poly([P(0.4, 0.86), P(0.22, 0.95), P(0.3, 0.86), P(0.24, 0.76)])
    cv.shape(fin_, '#3aa080', bevel=k * 0.04, gloss=0.5, shadow=0.3)
    body = ribbon([P(0.5, 0.3), P(0.52, 0.4), P(0.52, 0.5)], k * 0.3, k * 0.36)
    cv.shape(body, '#a87048', bevel=k * 0.08, gloss=0.3, shadow=0.3)
    cv.shape(lines([[P(0.42, 0.33), P(0.3, 0.26), P(0.22, 0.14)], [P(0.6, 0.33), P(0.72, 0.28), P(0.8, 0.18)]], k * 0.08), '#a87048', bevel=k * 0.03, gloss=0.3, shadow=0.3)
    for (u, v) in ((0.22, 0.13), (0.8, 0.17)):
        cv.shape(ell(*P(u, v), k * 0.06), '#a87048', bevel=k * 0.03, gloss=0.3, shadow=0.2)
    hx, hy = P(0.5, 0.2)
    hr = k * 0.2
    cv.shape(union(ell(hx - hr * 0.95, hy, hr * 0.3), ell(hx + hr * 0.95, hy, hr * 0.3)), '#6a3a1e', bevel=hr * 0.1, gloss=0.3, shadow=0.2)
    cv.shape(ell(hx, hy, hr, hr * 0.95), '#6a3a1e', bevel=hr * 0.3, gloss=0.3, shadow=0.3)
    cv.shape(union(ell(hx, hy + hr * 0.3, hr * 0.68, hr * 0.5), ell(hx - hr * 0.33, hy - hr * 0.15, hr * 0.32), ell(hx + hr * 0.33, hy - hr * 0.15, hr * 0.32)),
             '#e0b088', bevel=hr * 0.2, gloss=0.3, shadow=0, outline=0.4)
    for sg in (-1, 1):
        cv.shape(ell(hx + sg * hr * 0.33, hy - hr * 0.15, hr * 0.2), '#ffffff', bevel=0, shadow=0, outline=0.5)
        cv.shape(ell(hx + sg * hr * 0.3, hy - hr * 0.12, hr * 0.1), '#1a0e08', bevel=0, shadow=0, outline=0)
    grin = sub(ell(hx, hy + hr * 0.32, hr * 0.5, hr * 0.3), ell(hx, hy + hr * 0.1, hr * 0.6, hr * 0.3)) * band(hy + hr * 0.2, 2)
    cv.shape(grin, '#f8f6ee', bevel=0, shadow=0, outline=0.6, ow=0.003)
    cv.mul(lines([[(hx + u * hr * 0.12, hy + hr * 0.3), (hx + u * hr * 0.12, hy + hr * 0.6)] for u in range(-3, 4)], hr * 0.04) * grin, 0.5)
    cv.shape(ell(hx, hy + hr * 0.13, hr * 0.12, hr * 0.06), '#3a1a0e', bevel=0, shadow=0, outline=0)
    cv.shape(union(*[ell(hx + u * hr * 0.3, hy - hr * (0.85 + 0.1 * (u % 2)), hr * 0.22, hr * 0.18) for u in (-2, -1, 0, 1, 2)]), '#3a2010', bevel=hr * 0.08, gloss=0.2, shadow=0, outline=0.4)


def pointing_hand(cv, x, y, s, ang=0.0, glove='#f8f6f0', cuff='#b8282a'):
    """A showman's giant pointing hand: white glove, index finger out toward ang (deg, CCW from +x)."""
    T = lambda pts: tf(pts, x, y, s, ang)
    cv.shape(poly(T([(-0.62, -0.2), (-0.36, -0.22), (-0.36, 0.22), (-0.62, 0.2)])), cuff, bevel=s * 0.06, gloss=0.4, shadow=0.45)
    palm = union(poly(T([(-0.4, -0.2), (0.05, -0.22), (0.12, -0.08), (0.08, 0.2), (-0.4, 0.2)])), ell(*T([(0.02, 0.08)])[0], s * 0.13, s * 0.13))
    finger = poly(T([(0.0, -0.22), (0.55, -0.2), (0.6, -0.14), (0.55, -0.08), (0.0, -0.06)]))
    curls = ells([(*T([(0.13, -0.02 + 0.09 * k)])[0], s * 0.1, s * 0.055) for k in range(3)])
    thumb = poly(T([(-0.1, -0.2), (0.06, -0.34), (0.16, -0.3), (0.0, -0.16)]))
    m = union(palm, finger, curls, thumb)
    cv.shape(m, glove, bevel=s * 0.07, gloss=0.4, shadow=0.45)
    cv.mul(lines([T([(0.02, -0.07), (0.2, -0.07)]), T([(0.05, 0.03), (0.2, 0.03)]), T([(0.05, 0.12), (0.18, 0.12)])], s * 0.02) * m, 0.4)
    cv.mul(lines([T([(-0.3, -0.12), (-0.05, -0.12)]), T([(-0.3, 0.0), (-0.05, 0.0)]), T([(-0.3, 0.1), (-0.05, 0.1)])], s * 0.015) * m, 0.2)


def animal_banner(cv, x0, y0, x1, y1, kind):
    inner, (a, b, c, d) = framed(cv, x0, y0, x1, y1, border='#2a5a3a', trim='#e8c050', field='#f2e2b8')
    w, h = c - a, d - b
    cx, cy = (a + c) / 2, (b + d) / 2
    k = min(w, h)
    if kind == 'elephant':
        m = union(ell(cx, cy + h * 0.08, w * 0.32, h * 0.2), ell(cx + w * 0.25, cy - h * 0.05, w * 0.15, h * 0.15),
                  line([(cx + w * 0.36, cy), (cx + w * 0.38, cy + h * 0.25), (cx + w * 0.3, cy + h * 0.32)], k * 0.08),
                  rects([(cx + u * w - w * 0.05, cy + h * 0.15, cx + u * w + w * 0.05, cy + h * 0.38) for u in (-0.22, -0.08, 0.1, 0.2)]))
        cv.shape(m * inner, '#8a8a92', bevel=k * 0.05, gloss=0.3, shadow=0.2)
        cv.shape(ell(cx + w * 0.17, cy - h * 0.02, w * 0.1, h * 0.12) * inner, '#9a9aa2', bevel=k * 0.03, gloss=0.3, shadow=0.1)
    elif kind == 'giraffe':
        m = union(ell(cx - w * 0.05, cy + h * 0.12, w * 0.25, h * 0.12), line([(cx + w * 0.12, cy + h * 0.08), (cx + w * 0.25, cy - h * 0.3)], k * 0.1),
                  ell(cx + w * 0.3, cy - h * 0.32, w * 0.09, h * 0.05), rects([(cx + u * w - w * 0.03, cy + h * 0.15, cx + u * w + w * 0.03, cy + h * 0.4) for u in (-0.22, -0.12, 0.05, 0.13)]))
        cv.shape(m * inner, '#e8b040', bevel=k * 0.04, gloss=0.3, shadow=0.2)
        cv.mul(ells([(cx + (cv.rng.random() - 0.5) * w * 0.5, cy + h * (0.05 + 0.15 * cv.rng.random()), k * 0.04, k * 0.035) for _ in range(9)]) * m * inner, 0.45)
    elif kind == 'lion':
        m = union(ell(cx - w * 0.06, cy + h * 0.1, w * 0.28, h * 0.14), rects([(cx + u * w - w * 0.04, cy + h * 0.15, cx + u * w + w * 0.04, cy + h * 0.38) for u in (-0.25, -0.12, 0.08, 0.18)]),
                  line([(cx - w * 0.3, cy + h * 0.06), (cx - w * 0.42, cy - h * 0.1)], k * 0.03))
        cv.shape(m * inner, '#d89a40', bevel=k * 0.04, gloss=0.3, shadow=0.2)
        cv.shape(ell(cx + w * 0.22, cy - h * 0.02, w * 0.17, h * 0.19) * inner, '#8a4a1a', bevel=k * 0.05, gloss=0.3, shadow=0.2)
        cv.shape(ell(cx + w * 0.25, cy, w * 0.09, h * 0.1) * inner, '#e8aa50', bevel=k * 0.03, gloss=0.3, shadow=0)
    else:  # tiger
        m = union(ell(cx - w * 0.04, cy + h * 0.1, w * 0.3, h * 0.13), ell(cx + w * 0.28, cy - h * 0.02, w * 0.1, h * 0.1),
                  rects([(cx + u * w - w * 0.035, cy + h * 0.15, cx + u * w + w * 0.035, cy + h * 0.38) for u in (-0.25, -0.12, 0.08, 0.18)]),
                  line([(cx - w * 0.32, cy + h * 0.08), (cx - w * 0.44, cy + h * 0.25)], k * 0.03))
        cv.shape(m * inner, '#e8803a', bevel=k * 0.04, gloss=0.3, shadow=0.2)
        cv.mul(lines([[(cx + u * w, cy - h * 0.02), (cx + u * w + w * 0.04, cy + h * 0.2)] for u in np.arange(-0.28, 0.25, 0.08)], k * 0.025) * m * inner, 0.7)


def _barnum_splash(cv):
    rng = np.random.default_rng(408)
    cv.fill(vgrad('#24305a', '#f0a868', 0.0, 0.75))
    K.stars(cv, 15, region=lambda x, y: y < 0.2)
    # neighbouring buildings
    for (a, b, top, c) in ((XMIN - 0.05, -0.04, 0.22, '#6a4a3a'), (1.04, XMAX + 0.05, 0.26, '#5a4038')):
        cv.shape(rect(a, top, b, 0.82), c, bevel=0.01, gloss=0.2, shadow=0.4)
        cv.over('#ffd890', rects([(x, y, x + 0.03, y + 0.05) for x in np.arange(a + 0.02, b - 0.03, 0.06) for y in np.arange(top + 0.05, 0.7, 0.1)]) * 0.85)
    # the five-storey museum
    x0, x1, top = -0.02, 1.02, 0.12
    cv.shape(rect(x0, top, x1, 0.82), vgrad('#f2e8d4', '#d8c8a8', top, 0.82), bevel=0.012, gloss=0.2, shadow=0.5)
    cv.shape(rect(x0 - 0.02, top - 0.025, x1 + 0.02, top + 0.01), '#c8b48a', bevel=0.008, gloss=0.3, shadow=0.4)
    fh = 0.13
    for i in range(1, 5):
        cv.shape(rect(x0, top + fh * i - 0.006, x1, top + fh * i + 0.006), '#c8b48a', bevel=0.003, gloss=0.3, shadow=0.3)
    wins = [(x, top + fh * i + 0.03, x + 0.04, top + fh * i + 0.1) for i in range(5) for x in np.arange(x0 + 0.03, x1 - 0.04, 0.1)]
    cv.shape(rects(wins), '#ffd890', bevel=0.004, gloss=0.4, shadow=0, outline=0.5)
    kinds = ['elephant', 'lion', 'giraffe', 'tiger']
    k = 0
    for i in range(4):
        for j, x in enumerate(np.arange(x0 + 0.075, x1 - 0.05, 0.1)):
            if 0.33 < x < 0.67 and i in (0, 1, 2):
                continue
            if (i + j) % 2 == 0:
                animal_banner(cv, x - 0.002, top + fh * i + 0.012, x + 0.072, top + fh * i + fh - 0.012, kinds[k % 4])
                k += 1
    inner, (a, b, c, d) = framed(cv, 0.35, top + 0.01, 0.65, top + fh * 3 - 0.01, border='#b8282a', trim='#e8c050', field='#f6eccc')
    mermaid(cv, a, b, c, d)
    # roof flags
    for (x, h) in ((0.05, 0.1), (0.3, 0.08), (0.5, 0.12), (0.7, 0.08), (0.95, 0.1)):
        cv.shape(line([(x, top - 0.02), (x, top - 0.02 - h)], 0.005), '#5a5a5a', bevel=0.002, shadow=0.2, outline=0.3)
        fy = top - 0.02 - h
        fm = poly([(x, fy), (x + 0.07, fy + 0.008), (x + 0.07, fy + 0.048), (x, fy + 0.04)])
        cv.shape(fm, '#f4f0ea', bevel=0.003, gloss=0.3, shadow=0.25)
        cv.over('#c0282a', lines([[(x, fy + 0.006 + 0.012 * t), (x + 0.07, fy + 0.012 + 0.012 * t)] for t in range(3)], 0.006, caps=False) * fm)
        cv.over('#2a3a8a', poly([(x, fy), (x + 0.03, fy + 0.004), (x + 0.03, fy + 0.022), (x, fy + 0.02)]))
    # balcony with the brass band
    by = top + fh * 3 + 0.01
    cv.shape(rect(0.3, by + 0.07, 0.7, by + 0.085), '#5a4a3a', bevel=0.004, gloss=0.3, shadow=0.4)
    for i, x in enumerate(np.arange(0.33, 0.69, 0.06)):
        hand, m, hh, _ = person(cv, x, by + 0.075, 0.11, '#2a2a5a', skin='#e8b898', d=1 if i % 2 else -1, arm=(90, 60), arm2=0, hat='cap', hatc='#2a2a5a')
        cv.shape(union(ell(hand[0] + 0.012 * (1 if i % 2 else -1), hand[1] - 0.006, 0.012), line([hand, (hand[0], hand[1] + 0.02)], 0.004)), '#f0c040', bevel=0.003, gloss=0.8, shadow=0.1)
    cv.shape(rect(0.3, by + 0.045, 0.7, by + 0.052), '#3a2a1a', bevel=0, shadow=0, outline=0.3)
    cv.shape(lines([[(x, by + 0.05), (x, by + 0.072)] for x in np.arange(0.31, 0.7, 0.02)], 0.003), '#3a2a1a', bevel=0, shadow=0, outline=0.2)
    # ground floor: the main door, the street
    cv.shape(rect(0.42, 0.66, 0.58, 0.82), '#ffc870', bevel=0.006, gloss=0.3, shadow=0, outline=0.6)
    cv.over(vgrad('#3a3040', '#14101a', 0.8, 1.0), band(0.82, 1.1, 1.0))
    cv.add('#ffc870', ell(0.5, 0.86, 0.25, 0.06, soft=20.0) * 0.4)
    # the side door marked by the giant pointing hand ('this way to the egress')
    cv.shape(rect(0.76, 0.62, 0.86, 0.82), vgrad('#2a3a5a', '#4a5a78', 0.62, 0.82), bevel=0.006, gloss=0.2, shadow=0, outline=0.6)
    cv.shape(poly([(0.76, 0.62), (0.72, 0.6), (0.72, 0.84), (0.76, 0.82)]), '#6a3a1e', bevel=0.006, gloss=0.3, shadow=0.35)
    pointing_hand(cv, 0.74, 0.53, 0.15, ang=-40)
    # the crowd in top hats and bonnets pushing in at the front door
    cols = ['#2a2a34', '#4a2a2a', '#2a3a4a', '#3a2a3a', '#2a2a2a']
    for i in range(15):
        x = 0.24 + 0.42 * rng.random()
        s = 0.2 + 0.05 * rng.random()
        lady = rng.random() < 0.4
        person(cv, x, 0.92 + 0.05 * rng.random(), s, ['#8a3a5a', '#3a6a8a', '#7a6a2a'][i % 3] if lady else cols[i % 5], skin='#e8b898', d=-1 if x > 0.5 else 1,
               arm=(70, 60), arm2=20, robe=0.0 if lady else None, hat='bonnet' if lady else 'tall', hatc='#e8d8b0' if lady else '#141418', sh=0.2)
    # a cheerful family has stepped out of the side door onto the street ...
    for (x, s, c, hat, hc, arm, lady) in ((0.83, 0.3, '#2a2a3a', 'tall', '#141418', (150, 170), False), (0.92, 0.28, '#8a3a5a', 'bonnet', '#e8d8b0', (40, 100), True),
                                          (0.97, 0.18, '#3a7a5a', 'cap', '#2a3a5a', (160, 170), False)):
        hand, m, hh, _ = person(cv, x, 0.96, s, c, skin='#f0c0a0', d=1, arm=arm, arm2=(30, 60), stride=0.14, robe=0.0 if lady else None, legs='#4a4a50', hat=hat, hatc=hc, face='smile')
        if hand is not None:
            hand_blob(cv, hand[0], hand[1], 0.011, '#f0c0a0')
    # ... and the ticket seller already holds out his hand again
    cv.shape(rect(1.05, 0.6, 1.21, 0.9), '#8a2a2a', bevel=0.01, gloss=0.3, shadow=0.45)
    cv.shape(poly([(1.03, 0.6), (1.13, 0.53), (1.23, 0.6)]), '#e8c050', bevel=0.008, gloss=0.6, shadow=0.35)
    cv.over('#ffd890', rect(1.07, 0.63, 1.19, 0.72))
    hand, m, hh, _ = person(cv, 1.13, 0.86, 0.3, '#2a4a2a', skin='#e8b898', d=-1, arm=(75, 95), arm2=10, hat='bowler', hatc='#2a2a2a', face='smile')
    cv.shape(rect(1.05, 0.72, 1.21, 0.9), '#8a2a2a', bevel=0.01, gloss=0.3, shadow=0.3)
    if hand is not None:
        cv.shape(ell(hand[0] - 0.005, hand[1], 0.02, 0.011), '#e8b898', bevel=0.006, gloss=0.3, shadow=0.2)
    # gas lamps
    for x in (-0.15, 0.17, 1.0):
        cv.shape(rect(x - 0.006, 0.6, x + 0.006, 0.95), '#1a1a20', bevel=0.003, gloss=0.4, shadow=0.35)
        cv.glow(ell(x, 0.58, 0.02), '#ffd070', 0.06, 0.9)
        cv.shape(poly([(x - 0.02, 0.56), (x + 0.02, 0.56), (x + 0.015, 0.61), (x - 0.015, 0.61)]), '#ffe8a0', bevel=0.004, gloss=0.6, shadow=0, outline=0.5)


def hz_barnums_american_museum():
    cv = Canvas(40108)
    if WIDE:
        _barnum_splash(cv)
        return fin(cv, 'gold', 'gold')
    # a Victorian green-painted wooden front at dusk, gaslight
    pm = rect(-0.05, -0.05, 1.05, 1.05)
    wood_planks(cv, pm, col='#2e5a3e', n=8, vertical=True, x0=-0.05, x1=1.05, y0=-0.05, y1=1.05, grain=0.25)
    cv.shape(rect(-0.05, 0.2, 1.05, 0.225), '#d8b048', bevel=0.006, gloss=0.6, shadow=0.35)
    cv.mul(vmask(0.0, 1.0), 0.3)
    cv.add('#ffc060', ell(0.5, 0.5, 0.5, 0.5, soft=40.0) * 0.3)
    # the open door, warm light inside
    cv.shape(rect(0.62, 0.5, 0.92, 0.95), '#e8c050', bevel=0.012, gloss=0.6, shadow=0.45)
    cv.shape(rect(0.65, 0.53, 0.89, 0.95), vgrad('#ffe6a0', '#d8902a', 0.53, 0.95), bevel=0.006, depth=-1, gloss=0.2, shadow=0, outline=0.6)
    cv.shape(poly([(0.65, 0.53), (0.71, 0.56), (0.71, 0.92), (0.65, 0.95)]), '#5a2a14', bevel=0.008, gloss=0.3, shadow=0.3)
    # the giant pointing hand aimed at the door
    pointing_hand(cv, 0.74, 0.31, 0.3, ang=-58)
    # the tall banner with the grinning mermaid
    cv.shape(rect(0.13, 0.285, 0.57, 0.305), '#3a2a1a', bevel=0.006, gloss=0.4, shadow=0.4)
    cv.shape(ells([(0.13, 0.295, 0.02, 0.02), (0.57, 0.295, 0.02, 0.02)]), '#e8c050', bevel=0.008, gloss=0.7, shadow=0.3)
    inner, (a, b, c, d) = framed(cv, 0.16, 0.3, 0.54, 0.94, border='#b8282a', trim='#e8c050', field='#f6eccc', bw=0.035)
    mermaid(cv, a, b, c, d)
    return fin(cv, 'gold', 'gold')


ICONS['hz_barnums_american_museum'] = hz_barnums_american_museum


# ============================================================== curiosities shared by the cabinets
def coral(cv, x, base, s, col='#e0402a'):
    """A branch of red coral."""
    br = [[(x, base), (x - s * 0.02, base - s * 0.4), (x - s * 0.2, base - s * 0.75)], [(x - s * 0.02, base - s * 0.4), (x + s * 0.18, base - s * 0.7), (x + s * 0.22, base - s * 0.95)],
          [(x - s * 0.1, base - s * 0.58), (x - s * 0.3, base - s * 0.6)], [(x + s * 0.08, base - s * 0.55), (x + s * 0.3, base - s * 0.52)],
          [(x - s * 0.15, base - s * 0.68), (x - s * 0.1, base - s * 0.95)], [(x + s * 0.18, base - s * 0.72), (x + s * 0.05, base - s * 0.92)]]
    cv.shape(lines(br, s * 0.07), col, bevel=s * 0.025, gloss=0.5, shadow=0.35)
    cv.shape(rect(x - s * 0.12, base - s * 0.02, x + s * 0.12, base + s * 0.06), '#e8c050', bevel=s * 0.03, gloss=0.7, shadow=0.3)


def ostrich_egg(cv, x, base, s):
    """An ostrich egg mounted as a silver cup."""
    cv.shape(union(ell(x, base - s * 0.03, s * 0.2, s * 0.05), rect(x - s * 0.04, base - s * 0.25, x + s * 0.04, base - s * 0.03)), '#d8dce4', bevel=s * 0.03, gloss=0.8, shadow=0.35)
    cv.shape(ell(x, base - s * 0.55, s * 0.24, s * 0.32), rgrad(x - s * 0.08, base - s * 0.7, s * 0.4, '#fffaf0', '#c8bca0'), bevel=s * 0.12, gloss=0.5, shadow=0.3)
    cv.shape(ring(x, base - s * 0.55, s * 0.245, s * 0.06, s * 0.04), '#d8dce4', bevel=s * 0.015, gloss=0.8, shadow=0.1)
    cv.shape(union(ell(x, base - s * 0.86, s * 0.07, s * 0.04), ell(x, base - s * 0.93, s * 0.03)), '#d8dce4', bevel=s * 0.02, gloss=0.8, shadow=0.2)


def nautilus(cv, x, cy, r, col='#f4e6d0', stripe='#a8582a'):
    m = union(ell(x, cy, r, r * 0.92), ell(x + r * 0.55, cy - r * 0.35, r * 0.45, r * 0.5))
    cv.shape(m, rgrad(x - r * 0.4, cy - r * 0.4, r * 1.6, '#fffaf0', col), bevel=r * 0.35, gloss=0.6, shadow=0.35)
    cv.mul(lines([[(x + r * 0.3 * k - r * 0.6, cy + r * 0.7), (x + r * 0.4 * k - r * 0.4, cy - r * 0.6)] for k in range(5)], r * 0.12) * m, 0.0)
    cv.over(stripe, lines([bez((x - r * 0.9 + k * r * 0.35, cy + r * 0.5), (x - r * 0.6 + k * r * 0.35, cy - r * 0.2), (x - r * 0.3 + k * r * 0.4, cy - r * 0.8), 10)
                           for k in range(4)], r * 0.13) * m * 0.7)
    cv.shape(arc(x - r * 0.15, cy + r * 0.05, r * 0.4, r * 0.38, 90, 400, r * 0.12), darken(col, 0.3), bevel=r * 0.04, gloss=0.4, shadow=0, outline=0.4)


def coconut_cup(cv, x, base, s):
    cv.shape(union(ell(x, base - s * 0.04, s * 0.22, s * 0.06), rect(x - s * 0.05, base - s * 0.35, x + s * 0.05, base - s * 0.04)), '#dfe3ea', bevel=s * 0.04, gloss=0.8, shadow=0.35)
    cv.shape(ell(x, base - s * 0.58, s * 0.26, s * 0.25), rgrad(x - s * 0.1, base - s * 0.7, s * 0.4, '#a87040', '#4a2810'), bevel=s * 0.12, gloss=0.5, shadow=0.3)
    cv.shape(union(ring(x, base - s * 0.58, s * 0.26, s * 0.07, s * 0.05), rect(x - s * 0.02, base - s * 0.83, x + s * 0.02, base - s * 0.35)), '#dfe3ea', bevel=s * 0.02, gloss=0.8, shadow=0.1)
    cv.shape(union(ell(x, base - s * 0.82, s * 0.16, s * 0.05), ell(x, base - s * 0.9, s * 0.05)), '#dfe3ea', bevel=s * 0.03, gloss=0.8, shadow=0.2)


def crocodile(cv, x, y, L, d=1, col='#5a6a3a', ang=0.0):
    """A small stuffed crocodile, side view, snout toward d."""
    P = lambda u, v: (x + d * u * L, y + v * L)
    body = poly([P(-0.5, 0.0), P(-0.25, -0.05), P(0.05, -0.08), P(0.22, -0.06), P(0.36, -0.04), P(0.5, -0.02), P(0.5, 0.01), P(0.36, 0.02),
                 P(0.2, 0.04), P(0.0, 0.05), P(-0.25, 0.03)])
    legs = lines([[P(-0.12, 0.03), P(-0.16, 0.09)], [P(0.12, 0.03), P(0.16, 0.09)], [P(-0.02, 0.03), P(-0.05, 0.08)], [P(0.2, 0.03), P(0.22, 0.08)]], L * 0.03)
    m = union(body, legs)
    if ang:
        m = rot(m, ang, x, y)
    cv.shape(m, vgrad(lighten(col, 0.15), darken(col, 0.3), y - L * 0.08, y + L * 0.06), bevel=L * 0.025, gloss=0.4, shadow=0.4)
    ridge = ells([(P(u, -0.06 + 0.02 * abs(u))[0], P(u, -0.06 + 0.03 * abs(u))[1], L * 0.012, L * 0.01) for u in np.arange(-0.4, 0.15, 0.05)])
    if ang:
        ridge = rot(ridge, ang, x, y)
    cv.mul(ridge * m, 0.4)
    ex, ey = P(0.27, -0.06)
    if not ang:
        cv.shape(ell(ex, ey, L * 0.015), '#e8c040', bevel=0, shadow=0, outline=0.5, ow=0.002)


def bird_of_paradise(cv, x, y, s):
    """A bird-of-paradise skin as traders sold it: no feet, a cascade of golden plumes and two long wire tail feathers."""
    pl = []
    for k in range(7):
        a = math.radians(200 + k * 12)
        pl.append(bez((x, y), (x + math.cos(a) * s * 0.5, y + s * 0.25), (x + math.cos(a) * s * 0.9, y + s * (0.55 + 0.04 * k)), 10))
    cv.shape(union(*[ribbon(p, s * 0.1, s * 0.02) for p in pl]), '#f8c838', bevel=s * 0.03, gloss=0.5, shadow=0.3)
    cv.shape(lines([bez((x + s * 0.05, y), (x + s * 0.5, y + s * 0.3), (x + s * 0.3, y + s * 0.75), 12), bez((x + s * 0.05, y), (x + s * 0.6, y + s * 0.1), (x + s * 0.55, y + s * 0.6), 12)],
                   s * 0.015), '#2a1a10', bevel=0, shadow=0.2, outline=0.3)
    cv.shape(ell(x + s * 0.02, y - s * 0.02, s * 0.16, s * 0.1), '#6a2a1a', bevel=s * 0.05, gloss=0.4, shadow=0.3)
    cv.shape(ell(x + s * 0.17, y - s * 0.06, s * 0.08, s * 0.07), '#2a8a5a', bevel=s * 0.03, gloss=0.7, shadow=0.2)
    cv.shape(poly([(x + s * 0.23, y - s * 0.07), (x + s * 0.32, y - s * 0.04), (x + s * 0.23, y - s * 0.03)]), '#c8c8b0', bevel=0.002, shadow=0, outline=0.3)
    cv.shape(ell(x + s * 0.06, y - s * 0.07, s * 0.07, s * 0.05), '#f0e040', bevel=s * 0.02, gloss=0.6, shadow=0)


# ============================================================== 9. Cabinet of Curiosities (ordinary)
def hz_cabinet_of_curiosities():
    cv = Canvas(40109)
    cv.fill(rgrad(0.5, 0.4, 0.85, '#6a4a32', '#1a120c', 1.0))
    cv.img = np.clip(cv.img * (0.88 + 0.24 * noise(cv.rng, 6, 3)[..., None]), 0, 1)
    cv.over(vgrad('#4a3020', '#1e140c', 0.88, 1.0), band(0.88, 1.1, 1.0))
    x0, x1, y0, y1 = 0.26, 0.74, 0.12, 0.92
    wood = textured(cv, '#7a4a24', 20, 0.2)
    # doors flung open
    for sg in (-1, 1):
        hx = x0 if sg < 0 else x1
        door = poly([(hx, y0 + 0.02), (hx + sg * 0.19, y0 + 0.07), (hx + sg * 0.19, y1 - 0.06), (hx, y1 - 0.01)])
        cv.shape(door, wood, bevel=0.012, gloss=0.4, shadow=0.45)
        cv.shape(poly([(hx + sg * 0.03, y0 + 0.07), (hx + sg * 0.16, y0 + 0.11), (hx + sg * 0.16, y1 - 0.1), (hx + sg * 0.03, y1 - 0.07)]), '#8a5a2e', bevel=0.008, depth=-0.8,
                 gloss=0.3, shadow=0, outline=0.45)
        cv.shape(ell(hx + sg * 0.165, (y0 + y1) / 2, 0.012, 0.016), '#e8c050', bevel=0.006, gloss=0.8, shadow=0.2)
    cv.shape(rect(x0, y0, x1, y1), wood, bevel=0.014, gloss=0.4, shadow=0.5)
    back = rect(x0 + 0.022, y0 + 0.05, x1 - 0.022, y1 - 0.03)
    cv.shape(back, vgrad('#6a4428', '#3a2414', y0, y1), bevel=0.008, depth=-1, gloss=0.1, shadow=0, outline=0.5)
    cv.add('#ffd890', back * rmask(0.45, 0.35, 0.6) * 0.35)
    cv.shape(poly([(x0 - 0.03, y0 + 0.01), (x0 + 0.02, y0 - 0.05), (0.5, y0 - 0.08), (x1 - 0.02, y0 - 0.05), (x1 + 0.03, y0 + 0.01), (x1 + 0.03, y0 + 0.045),
                   (x0 - 0.03, y0 + 0.045)]), '#8a5a2e', bevel=0.012, gloss=0.5, shadow=0.4)
    cv.shape(ell(0.5, y0 - 0.06, 0.03, 0.025), '#e8c050', bevel=0.01, gloss=0.8, shadow=0.3)
    for y in (0.38, 0.62, 0.87):
        cv.shape(rect(x0 + 0.02, y, x1 - 0.02, y + 0.022), '#a8743e', bevel=0.006, gloss=0.4, shadow=0.45)
    # top shelf: bird of paradise and red coral
    bird_of_paradise(cv, 0.35, 0.2, 0.24)
    coral(cv, 0.6, 0.38, 0.25)
    # middle shelf: a small stuffed crocodile
    crocodile(cv, 0.49, 0.575, 0.44, d=1, col='#6a7a3a')
    # bottom shelf: spiral shell and coconut cup on a silver stand
    nautilus(cv, 0.37, 0.8, 0.085)
    coconut_cup(cv, 0.55, 0.87, 0.26)
    # the long narwhal tusk leaning inside, right
    tusk(cv, 0.675, 0.87, 0.695, 0.15, 0.05, taper=0.7, groove=0.5)
    return fin(cv, 'bronze')


ICONS['hz_cabinet_of_curiosities'] = hz_cabinet_of_curiosities


# ============================================================== 10. Dime Museum (ordinary)
def dime(cv, x, y, r):
    """A single silver dime: raised rim, a Liberty head in profile in low relief, no lettering."""
    cv.shape(ell(x, y, r), rgrad(x - r * 0.4, y - r * 0.4, r * 1.8, '#ffffff', '#8a929e'), bevel=r * 0.12, gloss=0.8, shadow=0.5)
    cv.shape(ell(x, y, r * 0.84), rgrad(x - r * 0.3, y - r * 0.3, r * 1.5, '#eef2f6', '#a8b0bc'), bevel=r * 0.05, depth=-1, gloss=0.3, shadow=0, outline=0.2)
    hd = union(ell(x + r * 0.02, y - r * 0.05, r * 0.36, r * 0.42), poly([(x + r * 0.3, y - r * 0.15), (x + r * 0.48, y + r * 0.05), (x + r * 0.3, y + r * 0.1)]),
               rect(x - r * 0.15, y + r * 0.2, x + r * 0.2, y + r * 0.5))
    cv.shape(hd, '#d8dee6', bevel=r * 0.08, gloss=0.6, shadow=0.15, outline=0.15, ow=0.003)
    cv.mul(arc(x - r * 0.05, y - r * 0.15, r * 0.3, r * 0.3, 180, 300, r * 0.05) * hd, 0.3)
    cv.mul(ring(x, y, r * 0.72, r * 0.72, r * 0.03), 0.25)
    cv.add('#ffffff', ell(x - r * 0.45, y - r * 0.45, r * 0.2, r * 0.12, soft=2.0) * 0.6)


def hz_dime_museum():
    cv = Canvas(40110)
    # night-blue street
    cv.fill(vgrad('#0e1838', '#2a3a6a', 0.0, 1.0))
    K.stars(cv, 25, region=lambda x, y: y < 0.12)
    cv.over(vgrad('#2a2a3a', '#14141e', 0.88, 1.0), band(0.88, 1.1, 1.0))
    # the narrow storefront
    cv.shape(rect(0.16, 0.06, 0.84, 0.9), textured(cv, '#2a5a4a', 18, 0.15), bevel=0.012, gloss=0.3, shadow=0.5)
    cv.shape(rect(0.22, 0.1, 0.78, 0.2), '#1a2a24', bevel=0.008, depth=-1, gloss=0.2, shadow=0, outline=0.5)
    cv.shape(sub(rect(0.23, 0.11, 0.77, 0.19), rect(0.24, 0.12, 0.76, 0.18)), '#e8c050', bevel=0.003, gloss=0.6, shadow=0, outline=0.3)
    cv.shape(ells([(0.3 + 0.08 * k, 0.15, 0.018, 0.018) for k in range(6)]), '#ffd870', bevel=0.006, gloss=0.8, shadow=0, outline=0.4)
    # the lit window: a stuffed bear on its hind legs and a wax gentleman in a top hat
    win = rect(0.22, 0.42, 0.78, 0.84)
    cv.shape(win, vgrad('#ffe6a0', '#d88a2a', 0.42, 0.84), bevel=0.008, depth=-1, gloss=0.2, shadow=0, outline=0.6)
    bear = union(ell(0.37, 0.66, 0.085, 0.13), ell(0.37, 0.5, 0.06, 0.055), ell(0.33, 0.455, 0.022), ell(0.41, 0.455, 0.022),
                 lines([[(0.31, 0.6), (0.26, 0.5)], [(0.43, 0.6), (0.48, 0.5)], [(0.33, 0.76), (0.32, 0.83)], [(0.41, 0.76), (0.42, 0.83)]], 0.04),
                 ell(0.37, 0.52, 0.03, 0.022))
    cv.shape(bear * win, '#6a3a1a', bevel=0.02, gloss=0.3, shadow=0.35)
    cv.shape(ell(0.37, 0.525, 0.025, 0.018), '#a87a4a', bevel=0.008, gloss=0.3, shadow=0, outline=0.4)
    cv.shape(ells([(0.35, 0.49, 0.008, 0.008), (0.39, 0.49, 0.008, 0.008), (0.37, 0.515, 0.009, 0.007)]), '#141010', bevel=0, shadow=0, outline=0)
    hand, m, hh, _ = person(cv, 0.63, 0.84, 0.36, '#1a1a22', skin='#f6e0d0', d=-1, arm=(40, 100), arm2=5, hat='tall', hatc='#101014', face='smile')
    cv.shape(ell(hh[0] - 0.005, hh[1] + hh[2] * 0.75, hh[2] * 0.45, hh[2] * 0.15) * band(0, 2), '#3a2a20', bevel=0, shadow=0, outline=0)
    cv.over('#f4f4f0', poly([(0.61, 0.58), (0.65, 0.58), (0.63, 0.66)]) * m)
    cv.shape(sub(win, rect(0.235, 0.435, 0.765, 0.825)), '#e8c050', bevel=0.004, gloss=0.6, shadow=0, outline=0.4)
    cv.shape(rect(0.495, 0.42, 0.505, 0.84), '#e8c050', bevel=0.003, gloss=0.6, shadow=0, outline=0.3)
    # the striped awning
    aw = poly([(0.12, 0.24), (0.88, 0.24), (0.92, 0.37), (0.08, 0.37)])
    cv.shape(aw, '#f2ead8', bevel=0.01, gloss=0.3, shadow=0.5)
    cv.over('#c0282a', polys([[(0.12 + 0.076 * k, 0.24), (0.12 + 0.076 * (k + 0.5), 0.24), (0.08 + 0.084 * (k + 0.5), 0.37), (0.08 + 0.084 * k, 0.37)]
                              for k in range(0, 10, 2)] + [[(0.12 + 0.076 * 10, 0.24), (0.88, 0.24), (0.92, 0.37), (0.08 + 0.084 * 10, 0.37)]]) * aw)
    sc = union(*[ell(0.08 + 0.084 * (k + 0.5), 0.37, 0.042, 0.03) * band(0.37, 1) for k in range(10)])
    cv.shape(sc, '#c0282a', bevel=0.006, gloss=0.3, shadow=0.35)
    cv.over('#f2ead8', union(*[ell(0.08 + 0.084 * (k + 0.5), 0.37, 0.042, 0.03) * band(0.37, 1) for k in range(1, 10, 2)]))
    # the glowing gas lamp
    cv.shape(rect(0.075, 0.24, 0.095, 0.95), '#141418', bevel=0.006, gloss=0.5, shadow=0.4)
    cv.glow(ell(0.085, 0.18, 0.04), '#ffc860', 0.12, 1.0)
    cv.shape(poly([(0.05, 0.13), (0.12, 0.13), (0.105, 0.23), (0.065, 0.23)]), '#fff0b0', bevel=0.01, gloss=0.6, shadow=0, outline=0.6)
    cv.shape(poly([(0.04, 0.135), (0.085, 0.09), (0.13, 0.135)]), '#141418', bevel=0.006, gloss=0.5, shadow=0.3)
    cv.add('#ffc860', ell(0.3, 0.6, 0.6, 0.5, soft=40.0) * 0.15)
    # a single silver dime in the foreground
    dime(cv, 0.76, 0.81, 0.13)
    return fin(cv, 'bronze')


ICONS['hz_dime_museum'] = hz_dime_museum


# ============================================================== 11. Escape Room (ordinary)
def padlock(cv, x, y, s, col='#e0b040'):
    cv.shape(arc(x, y - s * 0.32, s * 0.3, s * 0.36, 180, 360, s * 0.12), '#c8ccd4', bevel=s * 0.04, gloss=0.8, shadow=0.4)
    cv.shape(rect(x - s * 0.3 - s * 0.06, y - s * 0.34, x - s * 0.3 + s * 0.06, y - s * 0.2), '#c8ccd4', bevel=s * 0.03, gloss=0.8, shadow=0)
    cv.shape(rect(x + s * 0.3 - s * 0.06, y - s * 0.34, x + s * 0.3 + s * 0.06, y - s * 0.2), '#c8ccd4', bevel=s * 0.03, gloss=0.8, shadow=0)
    body = rrect(x - s * 0.48, y - s * 0.24, x + s * 0.48, y + s * 0.5, s * 0.1)
    cv.shape(body, rgrad(x - s * 0.2, y - s * 0.1, s * 0.9, '#ffe080', '#a06a10'), bevel=s * 0.12, gloss=0.8, shadow=0.5)
    cv.shape(union(ell(x, y + s * 0.08, s * 0.08), poly([(x - s * 0.045, y + s * 0.08), (x + s * 0.045, y + s * 0.08), (x + s * 0.06, y + s * 0.3), (x - s * 0.06, y + s * 0.3)])),
             '#2a1a08', bevel=s * 0.02, depth=-1, shadow=0, outline=0.4)


def key_shape(cv, x, y, s, col='#e0b040'):
    """A big old key hanging from its bow at (x, y), bit at the bottom."""
    cv.shape(ring(x, y + s * 0.12, s * 0.11, s * 0.11, s * 0.06), col, bevel=s * 0.03, gloss=0.8, shadow=0.4)
    cv.shape(rect(x - s * 0.025, y + s * 0.22, x + s * 0.025, y + s * 0.85), col, bevel=s * 0.02, gloss=0.8, shadow=0.4)
    cv.shape(rects([(x + s * 0.02, y + s * 0.68, x + s * 0.15, y + s * 0.74), (x + s * 0.02, y + s * 0.78, x + s * 0.12, y + s * 0.85)]), col, bevel=s * 0.015, gloss=0.8, shadow=0.35)


def hourglass(cv, x, base, s):
    cv.shape(rects([(x - s * 0.3, base - s * 0.06, x + s * 0.3, base), (x - s * 0.3, base - s, x + s * 0.3, base - s * 0.94)]), '#6a3a1a', bevel=s * 0.03, gloss=0.4, shadow=0.45)
    cv.shape(lines([[(x - s * 0.24, base - s * 0.06), (x - s * 0.24, base - s * 0.94)], [(x + s * 0.24, base - s * 0.06), (x + s * 0.24, base - s * 0.94)]], s * 0.05),
             '#5a3018', bevel=s * 0.015, gloss=0.4, shadow=0.3)
    glass = union(ell(x, base - s * 0.3, s * 0.18, s * 0.22), ell(x, base - s * 0.7, s * 0.18, s * 0.22), rect(x - s * 0.03, base - s * 0.55, x + s * 0.03, base - s * 0.45))
    cv.over('#d8e8f0', glass * 0.25)
    sand = union(ell(x, base - s * 0.2, s * 0.15, s * 0.12) * band(base - s * 0.3, 2), poly([(x - s * 0.1, base - s * 0.62), (x + s * 0.1, base - s * 0.62), (x, base - s * 0.5)]))
    cv.shape(sand, '#ffb83a', bevel=s * 0.03, gloss=0.4, shadow=0, outline=0.3)
    cv.shape(line([(x, base - s * 0.5), (x, base - s * 0.28)], s * 0.015), '#ffd070', bevel=0, shadow=0, outline=0)
    cv.glow(glass, '#ffb040', 0.04, 0.6)
    cv.add('#ffffff', ell(x - s * 0.08, base - s * 0.75, s * 0.03, s * 0.08, soft=2.0) * 0.6)
    cv.mul(sub(dilate_mask(glass, 0.006), glass), 0.5)


def dilate_mask(m, r):
    return np.clip(blur(m, r) * 3.0, 0, 1)


def hz_escape_room():
    cv = Canvas(40111)
    cv.fill(rgrad(0.5, 0.45, 0.85, '#5a3a7a', '#140a22', 1.0))
    cv.img = np.clip(cv.img * (0.88 + 0.24 * noise(cv.rng, 8, 3)[..., None]), 0, 1)
    cv.over(vgrad('#3a2440', '#120a18', 0.88, 1.0), band(0.88, 1.1, 1.0))
    # chalked cipher wheel on the wall
    cw = union(ring(0.85, 0.46, 0.1, 0.1, 0.008), ring(0.85, 0.46, 0.065, 0.065, 0.007),
               lines([[(0.85 + 0.065 * math.cos(a), 0.46 + 0.065 * math.sin(a)), (0.85 + 0.1 * math.cos(a), 0.46 + 0.1 * math.sin(a))] for a in np.linspace(0, 6.283, 13)[:-1]], 0.005),
               line([(0.85, 0.46), (0.89, 0.41)], 0.006), ell(0.85, 0.46, 0.01))
    cv.over('#f0ecf4', cw * 0.85)
    cv.over('#f0ecf4', lines([[(0.79, 0.6), (0.84, 0.64), (0.91, 0.62)], [(0.89, 0.59), (0.91, 0.62), (0.88, 0.65)]], 0.006) * 0.6)
    # the heavy door
    door = union(rect(0.31, 0.4, 0.69, 0.9), ell(0.5, 0.4, 0.19, 0.12))
    cv.shape(sub(union(rect(0.28, 0.38, 0.72, 0.9), ell(0.5, 0.38, 0.22, 0.15)), door), '#6a5a6e', bevel=0.015, gloss=0.3, shadow=0.5)
    wood = textured(cv, '#7a4a28', 20, 0.25)
    cv.shape(door, wood, bevel=0.014, gloss=0.4, shadow=0.4)
    cv.mul(lines([[(0.31 + 0.076 * k, 0.26), (0.31 + 0.076 * k, 0.9)] for k in range(1, 5)], 0.005, caps=False) * door, 0.5)
    for y in (0.5, 0.8):
        cv.shape(rect(0.31, y - 0.02, 0.69, y + 0.02) * door, '#2a2a30', bevel=0.008, gloss=0.5, shadow=0.3)
        cv.shape(ells([(0.34 + 0.064 * k, y, 0.008, 0.008) for k in range(6)]), '#8a8a94', bevel=0.004, gloss=0.8, shadow=0)
    # hasp and the big brass padlock
    cv.shape(rect(0.44, 0.58, 0.56, 0.62), '#2a2a30', bevel=0.006, gloss=0.5, shadow=0.35)
    padlock(cv, 0.5, 0.7, 0.2)
    # the key on its hook, just out of reach above the door
    cv.shape(line([(0.5, 0.06), (0.5, 0.075)], 0.01), '#b8bcc4', bevel=0.003, gloss=0.7, shadow=0.3)
    cv.glow(ell(0.5, 0.15, 0.04, 0.08), '#ffd060', 0.04, 0.5)
    key_shape(cv, 0.5, 0.06, 0.17)
    # the hourglass on the floor, amber light
    hourglass(cv, 0.16, 0.94, 0.26)
    cv.add('#ffb040', ell(0.16, 0.82, 0.25, 0.2, soft=20.0) * 0.25)
    return fin(cv, 'bronze')


ICONS['hz_escape_room'] = hz_escape_room


# ============================================================== 12. The Kunstkammer (National, set)
EBONY = '#1c1612'
GILT = '#e8bc4a'


def drawer_cabinet(cv, x0, y0, x1, y1, cols=4, rows=3, knob='#e0503a'):
    """Ebony and gilt cabinet with many little drawers (coral-red knobs), gilt columns and cornice."""
    cv.shape(rects([(x0 + 0.03, y1 - 0.01, x0 + 0.07, y1 + 0.035), (x1 - 0.07, y1 - 0.01, x1 - 0.03, y1 + 0.035)]), GILT, bevel=0.008, gloss=0.8, shadow=0.4)
    cv.shape(rect(x0, y0, x1, y1), rgrad((x0 + x1) / 2 - 0.1, y0, x1 - x0, '#3a302a', EBONY), bevel=0.012, gloss=0.6, shadow=0.5)
    cw = 0.035
    ix0, ix1 = x0 + cw + 0.01, x1 - cw - 0.01
    dw, dh = (ix1 - ix0) / cols, (y1 - y0 - 0.03) / rows
    rs = [(ix0 + i * dw + 0.006, y0 + 0.015 + j * dh + 0.006, ix0 + (i + 1) * dw - 0.006, y0 + 0.015 + (j + 1) * dh - 0.006) for i in range(cols) for j in range(rows)]
    cv.shape(rects(rs), '#2e2620', bevel=0.008, gloss=0.6, shadow=0.15, outline=0.5)
    cv.over(GILT, sub(rects([(a + 0.004, b + 0.004, c - 0.004, d - 0.004) for (a, b, c, d) in rs]), rects([(a + 0.008, b + 0.008, c - 0.008, d - 0.008) for (a, b, c, d) in rs])) * 0.8)
    cv.shape(ells([((a + c) / 2, (b + d) / 2, 0.013, 0.013) for (a, b, c, d) in rs]), GILT, bevel=0.006, gloss=0.9, shadow=0.25)
    cv.shape(ells([((a + c) / 2, (b + d) / 2, 0.008, 0.008) for (a, b, c, d) in rs]), knob, bevel=0.004, gloss=0.9, shadow=0)
    for xx in (x0 + 0.005, x1 - cw - 0.005):
        cv.shape(rect(xx, y0, xx + cw, y1), vgrad('#f8d870', '#a87820', y0, y1), bevel=0.01, gloss=0.8, shadow=0.3)
        cv.mul(lines([[(xx + cw * k / 4, y0 + 0.01), (xx + cw * k / 4, y1 - 0.01)] for k in (1, 2, 3)], 0.003, caps=False), 0.3)
    cv.shape(rect(x0 - 0.025, y0 - 0.035, x1 + 0.025, y0 + 0.005), vgrad('#f8d870', '#a87820', y0 - 0.035, y0 + 0.005), bevel=0.01, gloss=0.8, shadow=0.4)
    cv.shape(rect(x0 - 0.015, y1 - 0.02, x1 + 0.015, y1 + 0.008), GILT, bevel=0.006, gloss=0.8, shadow=0.3)


def mini_turk(cv, cx, base, s):
    """A tiny turbaned chess automaton at its little cabinet (an ornament)."""
    turk(cv, cx, base - 0.11 * s * 2.6, s, pose='lift')
    y0 = base - 0.11 * s * 2.6
    cv.shape(rect(cx - 0.4 * s, y0, cx + 0.4 * s, base), '#6a2e14', bevel=0.01 * s * 3, gloss=0.5, shadow=0.4)
    cv.shape(rect(cx - 0.42 * s, y0 - 0.03 * s, cx + 0.42 * s, y0 + 0.02 * s), '#8a4a24', bevel=0.004, gloss=0.6, shadow=0.2)
    chessboard(cv, ((cx - 0.26 * s, y0 - 0.06 * s), (cx + 0.26 * s, y0 - 0.06 * s), (cx + 0.32 * s, y0 + 0.01 * s), (cx - 0.32 * s, y0 + 0.01 * s)), n=4, fw=0.006 * s * 3)


def _kunst_splash(cv):
    rng = np.random.default_rng(412)
    WL = ((XMIN - 0.05, -0.02), (0.38, 0.26), (0.38, 0.6), (XMIN - 0.05, 1.06))
    WR = ((0.62, 0.26), (XMAX + 0.05, -0.02), (XMAX + 0.05, 1.06), (0.62, 0.6))
    # vaulted, painted ceiling with gilt ribs
    cv.fill(vgrad('#3a3048', '#6a5a5a', 0.0, 0.3))
    for (cy_, rx, ry) in ((0.26, 0.12, 0.09), (0.2, 0.24, 0.16), (0.12, 0.42, 0.26), (0.02, 0.64, 0.38)):
        cv.shape(arc(0.5, cy_, rx, ry, 180, 360, 0.01 + rx * 0.02), GILT, bevel=0.004, gloss=0.7, shadow=0.3)
    cv.over('#8aa0c0', ells([(0.5, 0.14, 0.05, 0.035), (0.33, 0.1, 0.04, 0.03), (0.67, 0.1, 0.04, 0.03)]) * 0.5)
    # back wall with a tall window
    cv.shape(rect(0.38, 0.24, 0.62, 0.6), '#5a2a22', bevel=0.004, gloss=0.2, shadow=0, outline=0.4)
    cv.shape(union(rect(0.455, 0.32, 0.545, 0.54), ell(0.5, 0.32, 0.045, 0.045)), vgrad('#fff4d0', '#f0c890', 0.27, 0.54), bevel=0.004, depth=-1, gloss=0.2, shadow=0, outline=0.5)
    # floor of black and white marble
    FL = ((0.38, 0.6), (0.62, 0.6), (XMAX + 0.05, 1.06), (XMIN - 0.05, 1.06))
    cv.over('#d8d0c0', poly(list(FL)))
    f = quadmap(FL)
    ps = []
    nu, nv = 12, 9
    for i in range(nu):
        for j in range(nv):
            if (i + j) % 2:
                v0, v1 = (j / nv) ** 1.7, ((j + 1) / nv) ** 1.7
                ps.append([f(i / nu, v0), f((i + 1) / nu, v0), f((i + 1) / nu, v1), f(i / nu, v1)])
    cv.over('#2a2426', polys(ps, soft=0.5) * 0.9)
    cv.add('#fff0c8', poly([(0.45, 0.6), (0.55, 0.6), (0.75, 1.05), (0.25, 1.05)], soft=20.0) * 0.12)
    # side walls lined with ebony cabinets, painted panels above, treasures on top
    for (Q, side) in ((WL, -1), (WR, 1)):
        g = quadmap(Q)
        cv.over('#5a2a22', poly(list(Q)))
        cabm = poly([g(0, 0.55), g(1, 0.55), g(1, 1), g(0, 1)])
        cv.shape(cabm, '#241c18', bevel=0.006, gloss=0.4, shadow=0, outline=0.4)
        ls = [[g(u, 0.58), g(u, 0.98)] for u in np.linspace(0.02, 0.98, 14)] + [[g(0, v), g(1, v)] for v in (0.68, 0.78, 0.88)]
        cv.over(GILT, lines(ls, 0.003, caps=False) * cabm * 0.8)
        cv.shape(line([g(0, 0.55), g(1, 0.55)], 0.012), GILT, bevel=0.004, gloss=0.8, shadow=0.3)
        for u in (0.2, 0.5, 0.78):
            pm = poly([g(u - 0.09, 0.12), g(u + 0.09, 0.12), g(u + 0.09, 0.42), g(u - 0.09, 0.42)])
            cv.shape(pm, GILT, bevel=0.006, gloss=0.7, shadow=0.35)
            inner = poly([g(u - 0.075, 0.15), g(u + 0.075, 0.15), g(u + 0.075, 0.39), g(u - 0.075, 0.39)])
            cv.over(vgrad('#6a8aa0', '#4a6a3a', 0.0, 0.6), inner)
        for (u, kind) in ((0.12, 'coral'), (0.3, 'egg'), (0.48, 'clock'), (0.66, 'coral'), (0.84, 'egg')):
            x, y = g(u, 0.55)
            hgt = g(u, 1)[1] - g(u, 0)[1]
            s = hgt * 0.32
            if kind == 'coral':
                coral(cv, x, y - 0.005, s * 1.1)
            elif kind == 'egg':
                ostrich_egg(cv, x, y - 0.005, s)
            else:
                cv.shape(rect(x - s * 0.22, y - s * 0.9, x + s * 0.22, y - 0.005), GILT, bevel=s * 0.05, gloss=0.8, shadow=0.35)
                cv.shape(ell(x, y - s * 0.6, s * 0.15), '#f4ecd8', bevel=s * 0.03, gloss=0.4, shadow=0, outline=0.5)
                cv.shape(lines([[(x, y - s * 0.6), (x, y - s * 0.7)], [(x, y - s * 0.6), (x + s * 0.07, y - s * 0.58)]], s * 0.02), '#1a1410', bevel=0, shadow=0, outline=0)
                cv.shape(ell(x, y - s * 0.95, s * 0.08), GILT, bevel=s * 0.03, gloss=0.8, shadow=0.2)
    # the crocodile hanging from the vault
    cv.shape(lines([[(0.38, -0.05), (0.4, 0.13)], [(0.62, -0.05), (0.6, 0.13)]], 0.004), '#3a3028', bevel=0, shadow=0, outline=0.3)
    crocodile(cv, 0.5, 0.15, 0.36, d=1, col='#5a6a40')
    # the chess automaton in the middle of the room
    cv.add('#ffd890', ell(0.5, 0.72, 0.2, 0.05, soft=10.0) * 0.4)
    cabinet(cv, 0.4, 0.62, 0.6, 0.78)
    turk(cv, 0.5, 0.605, 0.3, pose='lift')
    chessboard(cv, ((0.43, 0.575), (0.57, 0.575), (0.59, 0.605), (0.41, 0.605)), n=6, fw=0.006)
    # a narwhal tusk in a gilded stand (left) and an old vellum book under glass (right)
    cv.shape(union(rect(0.07, 0.9, 0.17, 0.95), rect(0.105, 0.8, 0.135, 0.9), ell(0.12, 0.8, 0.04, 0.012)), GILT, bevel=0.008, gloss=0.8, shadow=0.45)
    tusk(cv, 0.12, 0.8, 0.12, 0.3, 0.035, mount=GILT)
    cv.shape(rect(0.82, 0.76, 0.96, 0.95), '#3a2a20', bevel=0.01, gloss=0.4, shadow=0.45)
    cv.shape(rect(0.8, 0.745, 0.98, 0.765), GILT, bevel=0.005, gloss=0.8, shadow=0.3)
    vbook(cv, 0.89, 0.72, 0.13, 0.05, rng, right='script', scale=0.3)
    dome_ = ell(0.89, 0.745, 0.085, 0.13) * band(-1, 0.745)
    cv.add('#d8e8ff', dome_ * 0.12)
    cv.add('#ffffff', sub(dome_, shift(dome_, 0.006, 0.006)) * 0.5)
    cv.add('#ffffff', ell(0.86, 0.67, 0.012, 0.03, soft=2.0) * 0.4)
    # the small boy staring at everything at once, the footman offering coffee
    hand, m, hh, _ = person(cv, 0.3, 0.98, 0.32, '#3a6ab0', skin='#f2c8a8', d=1, arm=(60, 110), arm2=(40, 60), legs='#f4f0e8', hat='hair', hatc='#e8dcc0', face='gasp')
    cv.shape(sub(fig(0.3, 0.98, 0.32, 1, None, None)[0] * vmask(0.98 - 0.32 * 0.46, 0.98 - 0.32 * 0.44), Z()), '#f4f0e8', bevel=0.004, gloss=0.2, shadow=0, outline=0)
    hand, m, hh, _ = person(cv, 0.68, 0.98, 0.5, '#b8202a', skin='#f0c8a8', d=-1, arm=(70, 95), arm2=10, legs='#f4f0e8', hat='wig', hatc='#f2f0ea', face='smile')
    cv.over(GILT, lines([[(0.68 - 0.06, 0.98 - 0.5 * k), (0.68 + 0.06, 0.98 - 0.5 * k)] for k in (0.6, 0.7)], 0.006) * m * 0.9)
    tx, ty = hand
    cv.shape(ell(tx - 0.02, ty, 0.07, 0.014), '#dfe3ea', bevel=0.006, gloss=0.9, shadow=0.35)
    coffee_cup(cv, tx - 0.03, ty - 0.008, 0.03)
    hand_blob(cv, tx, ty + 0.008, 0.014, '#f0c8a8')
    cv.add('#ffd890', ell(0.5, 0.5, 0.7, 0.5, soft=40.0) * 0.12)


def hz_kunstkammer():
    cv = Canvas(40112)
    rng = np.random.default_rng(4112)
    if WIDE:
        _kunst_splash(cv)
        return fin(cv, 'silver', 'silver')
    # dark green damask wall in candle glow
    cv.fill(rgrad(0.55, 0.4, 0.85, '#2a4a40', '#081410', 1.0))
    dm = ells([(x + 0.06 * (j % 2), 0.08 + 0.12 * j, 0.025, 0.035) for j in range(5) for x in np.arange(0.0, 1.1, 0.12)])
    cv.add('#7ab09a', dm * 0.1)
    cv.add('#ffc870', ell(0.55, 0.35, 0.45, 0.35, soft=30.0) * 0.35)
    drawer_cabinet(cv, 0.08, 0.56, 0.92, 0.92, cols=5, rows=4)
    # on top: a small open book of strange writing, a tiny turbaned chess automaton, a narwhal tusk in a gilt stand
    vbook(cv, 0.27, 0.47, 0.34, 0.12, rng, right='script', scale=0.6, cover='#b89868')
    mini_turk(cv, 0.58, 0.525, 0.27)
    cv.shape(union(rect(0.76, 0.48, 0.9, 0.525), rect(0.815, 0.43, 0.845, 0.48)), GILT, bevel=0.008, gloss=0.8, shadow=0.4)
    tusk(cv, 0.83, 0.44, 0.83, 0.07, 0.075, mount=GILT, taper=0.72, groove=0.55)
    return fin(cv, 'silver', 'silver')


ICONS['hz_kunstkammer'] = hz_kunstkammer
