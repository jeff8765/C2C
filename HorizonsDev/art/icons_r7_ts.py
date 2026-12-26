"""Horizons round 7 "Tapestry", batch TS - the thread "the Song" (music and performance).

Seven technology emblems (fin 'azure'), nine buildings (bronze before the Industrial era, steel from it on) and six
wonders drawn as icon + splash from ONE scene function (World Wonders gold, the Musikverein silver).

Music pages carry red staves and square black note heads only - never letters; the big "initial" of a choirbook is
a decorated block with a quatrefoil, not a letter. Signs, labels and sleeves are blank shapes.

Render:   python icons_r7_ts.py [ids]                    -> out/png, out/big, out/r7_ts_sheet.png, out/r7_ts_big.png
          PAINT_MODE=splash python icons_r7_ts.py [ids]  -> out/splash, out/r7_ts_splash_N.png
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
from icons_r2_fw_a import rects, lines, ells, polys, fig, bez, glowdot
from icons_r4_qa import body, hd, sline, cr, arcpts, ellp, steam, arm_draw
import kit_people as KP

ICON = (MODE == 'icon')


# ============================================================== helpers
def mw(icon, other):
    """Mode-dependent size: thin things must stay visible after the 6x reduction of an icon."""
    return icon if ICON else other


def TR(cx, cy, k=1.0, ang=0.0):
    """Local (u, v) -> screen: scale k, rotate ang degrees COUNTER-clockwise, move the origin to (cx, cy)."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)

    def T(u, v):
        return (cx + k * (u * ca + v * sa), cy + k * (-u * sa + v * ca))
    T.k = k
    T.ang = ang
    return T


def tell(T, u, v, ru, rv, n=36):
    """Ellipse in local coordinates, mapped through T (any rotation)."""
    return poly([T(u + ru * math.cos(t), v + rv * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)])


def tpoly(T, pts, smooth=0):
    P = cr(pts, smooth, True) if smooth else pts
    return poly([T(u, v) for (u, v) in P])


def tline(T, pts, w, smooth=0):
    P = cr(pts, smooth) if (smooth and len(pts) > 2) else pts
    return line([T(u, v) for (u, v) in P], w * T.k)


def field(cv, top, bottom, glow=None, gx=0.5, gy=0.45, gr=0.75, ga=0.55, tex=0.12):
    """Calm graded backdrop with an optional soft glow."""
    cv.fill(vgrad(top, bottom))
    if glow is not None:
        d = np.sqrt((XN - gx) ** 2 + (YN - gy) ** 2)
        cv.add(glow, np.clip(1 - d / gr, 0, 1) ** 2 * ga)
    if tex:
        n = noise(cv.rng, 6, 3)
        cv.img = np.clip(cv.img * (1 - tex / 2 + tex * n[..., None]), 0, 1)


def stops(t, st):
    """Colour field from a scalar field t (0..1) and colour stops [(t, colour), ...]."""
    t = np.clip(t, 0, 1)
    out = np.zeros(t.shape + (3,), np.float32)
    for i in range(len(st) - 1):
        t0, c0 = st[i]
        t1, c1 = st[i + 1]
        k = np.clip((t - t0) / max(1e-6, t1 - t0), 0, 1)[..., None]
        seg = ((t >= t0) & (t <= t1))[..., None] if i < len(st) - 2 else (t >= t0)[..., None]
        out = np.where(seg, C(c0) * (1 - k) + C(c1) * k, out)
    out = np.where((t < st[0][0])[..., None], C(st[0][1]), out)
    return out


def quad(tl, tr, br, bl):
    """Bilinear map of the unit square onto a quadrilateral (u to the right, v down)."""
    def Q(u, v):
        return ((1 - v) * ((1 - u) * tl[0] + u * tr[0]) + v * ((1 - u) * bl[0] + u * br[0]),
                (1 - v) * ((1 - u) * tl[1] + u * tr[1]) + v * ((1 - u) * bl[1] + u * br[1]))
    return Q


def qpoly(Q, u0, v0, u1, v1):
    return [Q(u0, v0), Q(u1, v0), Q(u1, v1), Q(u0, v1)]


def initial_block(cv, Q, u0, v0, u1, v1, frame='#c22a1e', inner='#2c4fa8', flower='#e9bb3c', gilt=False):
    """The decorated 'initial' of a choirbook - a framed block with a quatrefoil, never a letter."""
    if gilt:
        cv.shape(polys([qpoly(Q, u0, v0, u1, v1)]), frame, bevel=mw(0.008, 0.004), gloss=0.7, shadow=0.15, outline=0.4, ow=0.004)
    else:
        cv.over(frame, polys([qpoly(Q, u0, v0, u1, v1)]))
    du, dv = (u1 - u0) * 0.17, (v1 - v0) * 0.17
    cv.over(inner, polys([qpoly(Q, u0 + du, v0 + dv, u1 - du, v1 - dv)]))
    cx, cy = Q((u0 + u1) / 2, (v0 + v1) / 2)
    a, b = Q(u0 + du, v0 + dv), Q(u1 - du, v1 - dv)
    r = min(abs(b[0] - a[0]), abs(b[1] - a[1])) * 0.2
    pet = ells([(cx + r * math.cos(t), cy + r * math.sin(t), r * 0.78, r * 0.78) for t in (0, math.pi / 2, math.pi, 1.5 * math.pi)])
    cv.over(flower, pet)
    cv.over(frame if not gilt else '#c22a1e', ell(cx, cy, r * 0.5))


def music_page(cv, Q, rng, staves=3, lw=0.008, red='#c22a1e', ink='#1c1410', nw=0.06, nh=0.95, mu=0.09, mv=0.09,
               initial=False, n_notes=6, ini_w=0.30, ini_cols=None, gilt=False):
    """Red four-line staves with square black note heads on the page mapped by Q (u, v in 0..1)."""
    top, bot = mv, 1 - mv
    pitch = (bot - top) / staves
    gap = pitch * 0.17
    L, N = [], []
    for i in range(staves):
        y0 = top + pitch * i + (pitch - 3 * gap) * 0.5
        ux0 = mu + (ini_w if (initial and i == 0) else 0.0)
        for k in range(4):
            L.append((Q(ux0, y0 + k * gap), Q(1 - mu, y0 + k * gap)))
        span = 1 - mu - ux0
        prev = int(rng.integers(1, 6))
        for j in range(n_notes):
            u = ux0 + span * (j + 0.5) / n_notes + (rng.random() - 0.5) * span * 0.05
            pos = int(np.clip(prev + rng.integers(-2, 3), 0, 6))
            prev = pos
            v = y0 + pos * gap / 2.0
            du, dv = nw / 2, gap * nh / 2
            N.append(qpoly(Q, u - du, v - dv, u + du, v + dv))
            if rng.random() < 0.3 and pos >= 2:
                N.append(qpoly(Q, u - du, v - gap - dv, u + du, v - gap + dv))
    cv.over(red, lines(L, lw))
    cv.over(ink, polys(N))
    if initial:
        y0 = top + (pitch - 3 * gap) * 0.5 - gap * 0.7
        cols = ini_cols or {}
        initial_block(cv, Q, mu, y0, mu + ini_w - 0.05, y0 + pitch * 0.95, gilt=gilt, **cols)


def page_mask(tl, tr, br, bl, lift=0.03, sag=0.02):
    """Page outline with a gently curved top (lifted towards the outer edge) and bottom."""
    top = bez(tl, ((tl[0] + tr[0]) / 2, min(tl[1], tr[1]) - lift), tr, 14)
    bot = bez(br, ((br[0] + bl[0]) / 2, max(br[1], bl[1]) - sag), bl, 14)
    return poly(top + bot)


def lancet(x0, x1, y0, y1):
    """Pointed Gothic window: sides x0..x1, apex at y0, bottom y1."""
    w = x1 - x0
    spring = y0 + 0.866 * w
    a = inter(ell(x1, spring, w, w), ell(x0, spring, w, w)) * (YN <= spring + 0.002)
    return union(a, rect(x0, spring, x1, y1))


def glass(cv, m, cell=0.03, seed=0, glow=0.6, pal=None):
    """Stained glass inside mask m: diamond quarries of mostly ruby and blue, lead lines, glow."""
    pal = pal or ['#2a46b8', '#c8202a', '#2a46b8', '#e8b030', '#c8202a', '#1f7a4a', '#2a46b8', '#7a2aa0']
    a = (XN + YN) / cell
    b = (XN - YN) / cell
    i, j = np.floor(a), np.floor(b)
    hsh = np.abs(np.sin(i * 12.9898 + j * 78.233 + seed) * 43758.5453) % 1.0
    idx = np.clip((hsh * len(pal)).astype(int), 0, len(pal) - 1)
    col = np.zeros((H, W, 3), np.float32)
    for k, c in enumerate(pal):
        col = np.where((idx == k)[..., None], C(c), col)
    col = col * (0.75 + 0.5 * hsh[..., None])
    lead = np.clip(1 - np.minimum(np.minimum(a - i, 1 - (a - i)), np.minimum(b - j, 1 - (b - j))) / 0.1, 0, 1)
    cv.over(np.clip(col, 0, 1), m)
    cv.mul(m * lead, 0.75)
    if glow:
        cv.glow(m, '#ffe0c0', 0.05, glow * 0.5)


# -------------------------------------------------------------- instruments
def cornet(cv, T, brass='#f0c050', ang_ell=None):
    """Cornet in profile in a local frame (u 0.1..0.9 from mouthpiece to bell, v around 0.48); T maps it."""
    k = T.k
    ol = mw(0.01, 0.005)
    bc = agrad(lighten(brass, 0.35), darken(brass, 0.35), 65)
    a_e = -T.ang if ang_ell is None else ang_ell

    def S(m, col=bc, bv=0.012, gl=0.75):
        cv.shape(m, col, bevel=max(0.003, bv * k), gloss=gl, shadow=0.25, outline=0.6, ow=ol)

    # main tuning loop and valve slides (behind)
    S(tline(T, [(0.42, 0.58), (0.27, 0.61), (0.19, 0.54), (0.25, 0.47), (0.40, 0.495)], 0.034, smooth=5))
    S(union(tline(T, [(0.42, 0.62), (0.42, 0.71), (0.50, 0.71), (0.50, 0.62)], 0.024),
            tline(T, [(0.50, 0.62), (0.50, 0.675), (0.58, 0.675), (0.58, 0.62)], 0.022)))
    # leadpipe and mouthpiece
    S(tline(T, [(0.15, 0.43), (0.40, 0.45)], 0.026))
    S(union(tpoly(T, [(0.09, 0.412), (0.155, 0.424), (0.155, 0.436), (0.09, 0.448)]), tell(T, 0.095, 0.43, 0.012, 0.024)),
      col='#e8e4dc')
    # bell pipe with its flare
    def r_(u):
        return 0.02 + 0.165 * max(0.0, (u - 0.60) / 0.26) ** 2.6
    us = np.linspace(0.58, 0.86, 22)
    S(tpoly(T, [(u, 0.48 - r_(u)) for u in us] + [(u, 0.48 + r_(u)) for u in us[::-1]]), bv=0.02)
    # valve casings, caps, finger buttons
    for xc in (0.42, 0.50, 0.58):
        S(tpoly(T, [(xc - 0.028, 0.35), (xc + 0.028, 0.35), (xc + 0.028, 0.63), (xc - 0.028, 0.63)]), bv=0.016)
        S(tpoly(T, [(xc - 0.034, 0.33), (xc + 0.034, 0.33), (xc + 0.034, 0.36), (xc - 0.034, 0.36)]), bv=0.008)
        S(tpoly(T, [(xc - 0.034, 0.62), (xc + 0.034, 0.62), (xc + 0.034, 0.65), (xc - 0.034, 0.65)]), bv=0.008)
        S(tline(T, [(xc, 0.33), (xc, 0.285)], 0.013), col='#d8d4cc', bv=0.004)
        bx, by = T(xc, 0.272)
        cv.shape(ellp(bx, by, 0.032 * k, 0.014 * k, a_e), '#f6f0e4', bevel=max(0.003, 0.008 * k), gloss=0.8, shadow=0.2,
                 outline=0.6, ow=ol)
    # the bell rim and its dark throat
    bx, by = T(0.86, 0.48)
    rim = ellp(bx, by, 0.036 * k, r_(0.86) * k, a_e)
    cv.shape(rim, lighten(brass, 0.2), bevel=max(0.003, 0.012 * k), gloss=0.8, shadow=0.2, outline=0.6, ow=ol)
    ix, iy = T(0.865, 0.48)
    cv.over(rgrad(ix, iy, r_(0.86) * k, '#3a2208', '#c08a30'), ellp(ix, iy, 0.024 * k, r_(0.86) * k * 0.82, a_e))


def guitar(cv, T, kind='electric', burst=None, guard='#f4f2ea', neckc='#1a1410', head=True):
    """Guitar in a local frame: body centre near (0, 0.22), neck up to v = -0.33, headstock to -0.47."""
    k = T.k
    ol = mw(0.011, 0.005)
    bc = T(0.0, 0.24)
    if kind == 'electric':
        pts = [(0, 0.42), (0.13, 0.39), (0.165, 0.30), (0.14, 0.21), (0.11, 0.16), (0.13, 0.10), (0.125, 0.025), (0.08, 0.045),
               (0.05, 0.10), (-0.05, 0.10), (-0.085, 0.06), (-0.12, 0.065), (-0.125, 0.13), (-0.11, 0.18), (-0.15, 0.25),
               (-0.16, 0.34), (-0.12, 0.40)]
        bm = tpoly(T, pts, smooth=5)
        d = np.sqrt((XN - bc[0]) ** 2 + (YN - bc[1]) ** 2) / (0.21 * k)
        burst = burst or [(0.0, '#ffb43a'), (0.40, '#f2601a'), (0.72, '#b81616'), (1.0, '#3a0606')]
        cv.shape(bm, stops(d, burst), bevel=max(0.004, 0.03 * k), gloss=0.6, shadow=0.4, outline=0.65, ow=ol)
        gm = tpoly(T, [(-0.035, 0.085), (0.05, 0.11), (0.095, 0.19), (0.115, 0.29), (0.075, 0.355), (-0.02, 0.345),
                       (-0.10, 0.31), (-0.12, 0.23), (-0.085, 0.15)], smooth=4)
        cv.shape(gm * bm, guard, bevel=max(0.003, 0.01 * k), gloss=0.4, shadow=0.15, outline=0.4, ow=ol * 0.7)
        for v in (0.14, 0.215):
            cv.shape(tpoly(T, [(-0.05, v), (0.05, v), (0.05, v + 0.032), (-0.05, v + 0.032)]), '#16161a',
                     bevel=max(0.002, 0.006 * k), gloss=0.5, shadow=0.1, outline=0.4, ow=ol * 0.6)
        cv.shape(tpoly(T, [(-0.045, 0.295), (0.045, 0.295), (0.045, 0.318), (-0.045, 0.318)]), '#d0d4da',
                 bevel=max(0.002, 0.006 * k), gloss=0.8, shadow=0.1, outline=0.4, ow=ol * 0.6)
        for (u, v) in ((0.085, 0.305), (0.10, 0.255)):
            x, y = T(u, v)
            cv.shape(ell(x, y, 0.016 * k), '#e8e8ec', bevel=max(0.002, 0.006 * k), gloss=0.8, shadow=0.15, outline=0.5, ow=ol * 0.6)
    else:
        bm = union(tell(T, 0, 0.28, 0.155, 0.135), tell(T, 0, 0.08, 0.12, 0.105),
                   tpoly(T, [(-0.11, 0.12), (0.11, 0.12), (0.12, 0.22), (-0.12, 0.22)]))
        cv.shape(bm, burst or agrad('#f6d08a', '#b0702c', 70), bevel=max(0.004, 0.03 * k), gloss=0.5, shadow=0.4, outline=0.65, ow=ol)
        cv.over('#5a2a10', np.clip(bm - np.clip(ndi.grey_erosion(bm, size=(5, 5)), 0, 1), 0, 1) * 0.8)
        hx, hy = T(0, 0.13)
        cv.over('#1a0e06', ell(hx, hy, 0.048 * k))
        cv.shape(tpoly(T, [(-0.06, 0.30), (0.06, 0.30), (0.06, 0.325), (-0.06, 0.325)]), '#3a2010', bevel=max(0.002, 0.005 * k),
                 gloss=0.3, shadow=0.1, outline=0.4, ow=ol * 0.6)
    # neck, frets, headstock, strings
    nm = tpoly(T, [(-0.024, -0.33), (0.024, -0.33), (0.028, 0.11 if kind == 'electric' else 0.02), (-0.028, 0.11 if kind == 'electric' else 0.02)])
    cv.shape(nm, neckc, bevel=max(0.003, 0.01 * k), gloss=0.4, shadow=0.3, outline=0.6, ow=ol)
    fr = []
    v = -0.31
    step = 0.05
    while v < (0.08 if kind == 'electric' else 0.0):
        fr.append((T(-0.024, v), T(0.024, v)))
        v += step
        step *= 0.94
    cv.over('#c8ccd2', lines(fr, max(0.0018, 0.005 * k)) * nm * 0.85)
    if head:
        hm = tpoly(T, [(-0.03, -0.33), (0.03, -0.33), (0.055, -0.455), (0.0, -0.475), (-0.03, -0.46)])
        cv.shape(hm, neckc if kind == 'electric' else '#5a3418', bevel=max(0.003, 0.01 * k), gloss=0.5, shadow=0.3, outline=0.6, ow=ol)
        tun = [T(-0.034, -0.36 - 0.03 * i) for i in range(3)] + [T(0.046 - 0.006 * i, -0.36 - 0.03 * i) for i in range(3)]
        cv.shape(ells([(x, y, 0.011 * k, 0.011 * k) for (x, y) in tun]), '#d8dce2', bevel=max(0.002, 0.004 * k), gloss=0.8,
                 shadow=0.1, outline=0.45, ow=ol * 0.5)
    st = [(T(u, -0.33), T(u, 0.305 if kind == 'electric' else 0.31)) for u in (-0.012, 0.0, 0.012)]
    cv.add('#f0f0f0', lines(st, max(0.0015, 0.0035 * k)) * 0.55)
    return bm


# ============================================================== TECHNOLOGIES
def hz_tech_polyphony():
    cv = Canvas(70701)
    K.parchment(cv, '#c9a870')
    rng = cv.rng
    Lc = [(0.11, 0.25), (0.50, 0.285), (0.50, 0.81), (0.10, 0.785)]
    Rc = [(0.50, 0.285), (0.89, 0.25), (0.90, 0.785), (0.50, 0.81)]
    pl = page_mask(Lc[0], Lc[1], Lc[2], Lc[3])
    pr = page_mask(Rc[0], Rc[1], Rc[2], Rc[3])
    both = union(pl, pr)
    cover = np.clip(blur(both, 0.012) * 2.4, 0, 1)
    cover = union(cover, shift(cover, 0.0, 0.02))
    cv.shape(cover, '#6a2418', bevel=0.014, gloss=0.25, shadow=0.5, outline=0.6)
    # page edges of the thick book under the open pages
    cv.shape(shift(both, 0.0, 0.012), '#d8c290', bevel=0.01, gloss=0.05, shadow=0, outline=0.5)
    cv.shape(both, vgrad('#fbf0d2', '#ead8ae', 0.25, 0.8), bevel=0.03, depth=0.6, gloss=0.08, shadow=0, outline=0.55)
    cv.mul(np.clip(1 - np.abs(XN - 0.5) / 0.09, 0, 1) ** 1.6 * both, 0.42)
    music_page(cv, quad(*Lc), rng, staves=3, lw=0.011, nw=0.075, mu=0.10, mv=0.08, initial=True, n_notes=5, ini_w=0.34)
    music_page(cv, quad(*Rc), rng, staves=3, lw=0.011, nw=0.075, mu=0.10, mv=0.08, n_notes=6)
    # silk bookmark
    cv.shape(poly([(0.49, 0.80), (0.515, 0.80), (0.53, 0.93), (0.515, 0.915), (0.50, 0.935)]), '#b81c24', bevel=0.006, gloss=0.4,
             shadow=0.3, outline=0.5)
    return fin(cv, 'azure')


def hz_tech_opera():
    cv = Canvas(70702)
    K.parchment(cv, '#c4a26c')
    outer = union(rect(0.12, 0.31, 0.88, 0.90), ell(0.5, 0.32, 0.38, 0.20))
    opening = union(rect(0.255, 0.37, 0.745, 0.83), ell(0.5, 0.38, 0.245, 0.135))
    cv.shape(outer, agrad('#ffe7a0', '#a06a1a', 60), bevel=0.035, gloss=0.55, shadow=0.5, outline=0.65)
    # gilded crest shell on top
    sh = pie(0.5, 0.17, 0.09, 180, 360)
    cv.shape(sh, '#f6d474', bevel=0.02, gloss=0.6, shadow=0.25, outline=0.55)
    cv.mul(lines([((0.5, 0.17), (0.5 + 0.085 * math.cos(math.radians(a)), 0.17 + 0.085 * math.sin(math.radians(a))))
                  for a in range(195, 350, 22)], 0.007) * sh, 0.45)
    # pilasters
    for x in (0.18, 0.82):
        cv.shape(rect(x - 0.03, 0.42, x + 0.03, 0.87), '#e2b24c', bevel=0.014, gloss=0.5, shadow=0.15, outline=0.45)
        cv.shape(rect(x - 0.04, 0.39, x + 0.04, 0.43), '#f6cf68', bevel=0.012, gloss=0.6, shadow=0.15, outline=0.45)
    # the stage behind the curtain line
    cv.over(vgrad('#08040a', '#2a1218', 0.25, 0.83), opening)
    cv.shape(rect(0.255, 0.75, 0.745, 0.83), '#9a6a34', bevel=0, shadow=0, outline=0)
    cv.add('#ffe0a0', ell(0.5, 0.775, 0.16, 0.035, soft=8) * 0.55)
    cv.add('#ffc860', blur(rect(0.27, 0.815, 0.73, 0.83), 0.025) * 0.8)
    clip = np.clip(blur(opening, 0.004) * 1.4, 0, 1)
    # curtains drawn half open and tied back
    for sg in (-1, 1):
        def X_(x):
            return 0.5 + sg * (x - 0.5)
        tx, ty = X_(0.315), 0.60
        pts = [(X_(0.23), 0.22), (X_(0.47), 0.22), (X_(0.445), 0.38), (X_(0.38), 0.50), (tx, ty), (X_(0.335), 0.70), (X_(0.375), 0.84),
               (X_(0.23), 0.84)]
        cm = poly(cr(pts, 5, True)) * clip
        th = np.arctan2(XN - tx, YN - ty)
        folds = 0.62 + 0.5 * (0.5 + 0.5 * np.sin(th * 34))
        cv.shape(cm, C('#b0142a') * folds[..., None], bevel=0.018, gloss=0.35, shadow=0.45, outline=0.6)
        cv.shape(ell(tx + sg * 0.005, ty, 0.03, 0.022), '#f6cf5a', bevel=0.01, gloss=0.7, shadow=0.2, outline=0.5)
        cv.shape(poly([(tx - 0.012, ty + 0.015), (tx + 0.012, ty + 0.015), (tx + 0.02, ty + 0.08), (tx - 0.02, ty + 0.08)]), '#e8b840',
                 bevel=0.006, gloss=0.6, shadow=0.2, outline=0.45)
    # scalloped valance with gold fringe
    sc = ells([(x, 0.395, 0.05, 0.04) for x in np.linspace(0.29, 0.71, 5)])
    val = union(rect(0.2, 0.2, 0.8, 0.395), sc) * clip
    cv.shape(val, '#8a0c1e', bevel=0.016, gloss=0.3, shadow=0.45, outline=0.6)
    fr = union(*[arc(x, 0.395, 0.05, 0.04, 15, 165, 0.012) for x in np.linspace(0.29, 0.71, 5)]) * clip
    cv.shape(fr, '#f2c450', bevel=0.004, gloss=0.6, shadow=0, outline=0.3)
    cv.shape(rect(0.255, 0.255, 0.745, 0.272) * clip, '#f2c450', bevel=0.005, gloss=0.6, shadow=0.2, outline=0.35)
    return fin(cv, 'azure')


def hz_tech_sound_recording():
    cv = Canvas(70703)
    field(cv, '#1e1c22', '#4e402e', glow='#a88a5a', gy=0.42, ga=0.5)
    iron = '#2e2e34'
    # cast-iron base on four feet
    cv.shape(union(rrect(0.08, 0.71, 0.86, 0.79, 0.015), rects([(0.10, 0.78, 0.18, 0.85), (0.76, 0.78, 0.84, 0.85)])), iron,
             bevel=0.02, gloss=0.35, shadow=0.5)
    # standards
    for x in (0.21, 0.69):
        st = union(poly([(x - 0.055, 0.72), (x + 0.055, 0.72), (x + 0.024, 0.46), (x - 0.024, 0.46)]), ell(x, 0.465, 0.036))
        cv.shape(st, '#3a3a42', bevel=0.016, gloss=0.45, shadow=0.35)
    # the long screw shaft
    shm = rect(0.06, 0.452, 0.84, 0.486)
    cv.shape(shm, '#a8aeb6', bevel=0.012, gloss=0.7, shadow=0.3)
    cv.mul(lines([((x, 0.452), (x + 0.018, 0.486)) for x in np.arange(0.06, 0.84, 0.021)], 0.006) * shm, 0.5)
    # the drum wrapped in tin foil, grooved
    x0, x1, y0, y1 = 0.29, 0.61, 0.325, 0.615
    cyl = rrect(x0, y0, x1, y1, 0.02)
    t = np.clip((YN - y0) / (y1 - y0), 0, 1)
    shade = 0.45 + 0.75 * np.clip(np.sin(np.pi * np.clip(t * 1.1 + 0.05, 0, 1)), 0, 1) ** 0.8 - 0.25 * t
    cv.shape(cyl, np.clip(C('#d6dae0') * shade[..., None], 0, 1), bevel=0.01, gloss=0.5, shadow=0.45, outline=0.6)
    cv.mul(lines([((x, y0 + 0.008), (x, y1 - 0.008)) for x in np.arange(x0 + 0.03, x1 - 0.02, 0.022)], 0.005) * cyl, 0.32)
    cv.add('#ffffff', rect(x0 + 0.01, y0 + 0.05, x1 - 0.01, y0 + 0.075, soft=3) * 0.45)
    for (a, b) in ((x0 - 0.008, x0 + 0.018), (x1 - 0.018, x1 + 0.008)):
        cv.shape(rrect(a, y0 - 0.008, b, y1 + 0.008, 0.008), agrad('#ffe08a', '#a8701c', 80), bevel=0.008, gloss=0.7, shadow=0.2)
    # hand crank at the right end
    cv.shape(union(rect(0.825, 0.45, 0.855, 0.64), ell(0.84, 0.47, 0.03)), iron, bevel=0.012, gloss=0.5, shadow=0.35)
    cv.shape(rrect(0.80, 0.62, 0.90, 0.665, 0.02), '#5a3a22', bevel=0.014, gloss=0.5, shadow=0.35)
    # mouthpiece and diaphragm on an arm above the drum
    cv.shape(sline([(0.69, 0.46), (0.71, 0.27), (0.56, 0.235)], 0.026), iron, bevel=0.01, gloss=0.5, shadow=0.35)
    cv.shape(line([(0.45, 0.25), (0.45, 0.33)], 0.012), '#c8ccd2', bevel=0.004, gloss=0.6, shadow=0.1)
    dia = ell(0.45, 0.235, 0.085, 0.034)
    cv.shape(dia, agrad('#ffe28a', '#9a6418', 70), bevel=0.014, gloss=0.75, shadow=0.35)
    funnel = poly([(0.41, 0.225), (0.49, 0.225), (0.53, 0.10), (0.37, 0.10)])
    cv.shape(union(funnel, ell(0.45, 0.10, 0.08, 0.026)), agrad('#ffe28a', '#9a6418', 70), bevel=0.016, gloss=0.75, shadow=0.3)
    cv.over('#2a1806', ell(0.45, 0.10, 0.06, 0.017))
    return fin(cv, 'azure')


def hz_tech_jazz():
    cv = Canvas(70704)
    field(cv, '#0c0a10', '#2a2016', tex=0.1)
    disc = ell(0.5, 0.5, 0.405)
    cv.glow(disc, '#3a5ab0', 0.04, 0.5)
    cv.shape(disc, rgrad(0.42, 0.40, 0.5, '#2a4a98', '#0a1638'), bevel=0.02, depth=-0.6, gloss=0.1, shadow=0.4, outline=0.6)
    K.stars(cv, 18, region=lambda x, y: (x - 0.5) ** 2 + (y - 0.5) ** 2 < 0.33 ** 2)
    cornet(cv, TR(0.0, 0.0, 1.0, 0.0))
    return fin(cv, 'azure')


def hz_tech_rock_and_roll():
    cv = Canvas(70705)
    field(cv, '#14121c', '#2e2440', glow='#7a4a8a', gx=0.5, gy=0.5, gr=0.6, ga=0.4)
    guitar(cv, TR(0.52, 0.50, 1.0, -38))
    return fin(cv, 'azure')


def hz_tech_electronic_music():
    cv = Canvas(70706)
    field(cv, '#181a20', '#30343e', glow='#3a4a5a', ga=0.4)
    cv.shape(rrect(0.08, 0.17, 0.92, 0.85, 0.03), '#1c1c22', bevel=0.025, gloss=0.35, shadow=0.55)
    panel = rrect(0.12, 0.21, 0.88, 0.53, 0.012)
    brushed = 0.9 + 0.1 * noise(cv.rng, 3, 2)[..., None]
    cv.shape(panel, np.clip(vgrad('#e4e8ee', '#a8aeb8', 0.21, 0.53) * brushed, 0, 1), bevel=0.01, gloss=0.4, shadow=0.2)
    knobs = [(0.20 + 0.15 * i, y) for y in (0.29, 0.43) for i in range(5)]
    for (x, y) in knobs:
        cv.shape(ell(x, y, 0.036), '#202024', bevel=0.016, gloss=0.6, shadow=0.35, outline=0.6)
        a = math.radians(200 + 37 * ((x * 13 + y * 7) % 4))
        cv.over('#f4f4f4', line([(x, y), (x + 0.028 * math.cos(a), y + 0.028 * math.sin(a))], 0.009))
    jacks = [(0.275, 0.36), (0.575, 0.36), (0.425, 0.50), (0.725, 0.50), (0.125 + 0.05, 0.50), (0.875 - 0.05, 0.36)]
    cv.over('#0a0a0c', ells([(x, y, 0.014, 0.014) for (x, y) in jacks]))
    # orange patch cords
    for (p, q, s_) in (((0.275, 0.36), (0.725, 0.50), 0.10), ((0.575, 0.36), (0.175, 0.50), 0.13), ((0.425, 0.50), (0.825, 0.36), -0.12)):
        mid = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + s_)
        cm = line(bez(p, mid, q, 30), 0.022)
        cv.shape(cm, '#ff8a1c', bevel=0.008, gloss=0.6, shadow=0.45, outline=0.6)
        for e in (p, q):
            cv.shape(ell(e[0], e[1], 0.019), '#d8dce2', bevel=0.007, gloss=0.8, shadow=0.2, outline=0.6)
    # keyboard
    kx0, kx1, ky0, ky1 = 0.12, 0.88, 0.57, 0.81
    cv.shape(rect(kx0, ky0, kx1, ky1), '#0c0c0e', bevel=0, shadow=0.2, outline=0.5)
    n = 10
    kw = (kx1 - kx0) / n
    cv.shape(rects([(kx0 + i * kw + 0.004, ky0 + 0.004, kx0 + (i + 1) * kw - 0.004, ky1 - 0.004) for i in range(n)]), '#f6f6f2',
             bevel=0.008, gloss=0.3, shadow=0, outline=0.3)
    bk = [i for i in range(n - 1) if (i % 7) not in (2, 6)]
    cv.shape(rects([(kx0 + (i + 1) * kw - 0.022, ky0, kx0 + (i + 1) * kw + 0.022, ky0 + 0.14) for i in bk]), '#141416', bevel=0.008,
             gloss=0.5, shadow=0.3, outline=0.5)
    return fin(cv, 'azure')


def hz_tech_streaming_media():
    cv = Canvas(70707)
    cv.fill(rgrad(0.5, 0.48, 0.75, '#12306a', '#040c22'))
    n = noise(cv.rng, 5, 3)
    cv.img = np.clip(cv.img * (0.9 + 0.2 * n[..., None]), 0, 1)
    acc = Z()
    for (R_, amp, kk, ph, w, a) in ((0.335, 0.034, 9, 0.0, 0.020, 1.0), (0.335, 0.026, 9, 1.9, 0.012, 0.75),
                                    (0.335, 0.042, 6, 3.4, 0.010, 0.55), (0.395, 0.0, 1, 0, 0.007, 0.35)):
        pts = []
        for t in np.linspace(0, 2 * math.pi, 241):
            env = 0.55 + 0.45 * math.sin(t * 2 + ph)
            r = R_ + amp * env * math.sin(kk * t + ph)
            pts.append((0.5 + r * math.cos(t), 0.5 + r * math.sin(t)))
        m = line(pts, w)
        acc = union(acc, m * a)
    cv.glow(acc, '#20e0d0', 0.035, 0.9)
    cv.over('#36ecd8', acc)
    cv.add('#e0fffa', acc * 0.25)
    tri = poly([(0.415, 0.33), (0.415, 0.67), (0.69, 0.50)], soft=1.2)
    tri = np.clip(blur(tri, 0.01) * 1.6 - 0.3, 0, 1)
    cv.glow(tri, '#80fff0', 0.04, 0.5)
    cv.shape(tri, '#ffffff', bevel=0.025, gloss=0.4, shadow=0.4, outline=0.45)
    return fin(cv, 'azure')


# ============================================================== BUILDINGS
def hz_choir_school():
    cv = Canvas(70711)
    field(cv, '#4a3c2e', '#1a140e', tex=0.2)
    rows = np.arange(0.07, 1.0, 0.105)
    jo = lines([((XMIN, y), (XMAX, y)) for y in rows], 0.006)
    jv = lines([((x + 0.08 * (i % 2), y), (x + 0.08 * (i % 2), y + 0.105)) for i, y in enumerate(rows) for x in np.arange(-0.3, 1.3, 0.16)], 0.005)
    cv.mul(union(jo, jv), 0.35)
    # arched recess behind the singer
    outer = union(rect(0.19, 0.30, 0.81, 1.05), ell(0.5, 0.30, 0.31, 0.25))
    inner = union(rect(0.26, 0.31, 0.74, 1.05), ell(0.5, 0.31, 0.24, 0.19))
    cv.shape(sub(outer, inner), '#a8957a', bevel=0.02, gloss=0.2, shadow=0.35)
    cv.mul(lines([((0.5 + 0.24 * math.cos(math.radians(a)), 0.31 + 0.19 * math.sin(math.radians(a))),
                   (0.5 + 0.31 * math.cos(math.radians(a)), 0.30 + 0.25 * math.sin(math.radians(a)))) for a in range(200, 345, 24)], 0.006)
           * sub(outer, inner), 0.45)
    cv.over('#100a06', inner * 0.55)
    # candle on the left
    cv.shape(rect(0.115, 0.50, 0.15, 0.70), '#f2e8d0', bevel=0.01, gloss=0.3, shadow=0.3)
    cv.shape(union(ell(0.1325, 0.71, 0.05, 0.015), rect(0.12, 0.70, 0.145, 0.78), ell(0.1325, 0.78, 0.04, 0.012)), '#d8a840',
             bevel=0.008, gloss=0.7, shadow=0.3)
    d = np.sqrt((XN - 0.13) ** 2 + (YN - 0.46) ** 2)
    cv.add('#ffa040', np.clip(1 - d / 0.75, 0, 1) ** 2 * 0.5)
    K.flame(cv, 0.1325, 0.505, 0.075)
    sk = '#f2c8a0'
    # surplice
    sur = poly(cr([(0.42, 0.465), (0.58, 0.465), (0.74, 0.54), (0.83, 0.68), (0.89, 1.05), (0.11, 1.05), (0.17, 0.68), (0.26, 0.54)], 5, True))
    cv.shape(sur, '#f6f2e8', bevel=0.035, gloss=0.2, shadow=0.45)
    cv.mul(blur(lines([((0.36, 0.60), (0.31, 1.0)), ((0.64, 0.60), (0.69, 1.0)), ((0.5, 0.62), (0.5, 1.0))], 0.012), 0.006) * sur, 0.15)
    cv.shape(rect(0.465, 0.38, 0.535, 0.47), sk, bevel=0.01, shadow=0, outline=0.4)
    cv.shape(rrect(0.425, 0.44, 0.575, 0.495, 0.02), '#b81c28', bevel=0.012, gloss=0.35, shadow=0.25)
    hd(cv, 0.5, 0.305, 0.108, sk, d=0, expr='sleep', hair='short', hairc='#7a4a22', blush=0.25)
    # wide sleeves coming down to the book
    for sg in (-1, 1):
        def X_(x):
            return 0.5 + sg * (x - 0.5)
        sl = poly(cr([(X_(0.27), 0.545), (X_(0.19), 0.66), (X_(0.19), 0.79), (X_(0.30), 0.81), (X_(0.33), 0.67), (X_(0.36), 0.57)], 5, True))
        cv.shape(sl, '#f2eee2', bevel=0.03, gloss=0.2, shadow=0.35)
        cv.shape(ell(X_(0.255), 0.775, 0.045, 0.03), '#b81c28', bevel=0.01, gloss=0.3, shadow=0.2)
    # the open choirbook
    Lc = [(0.27, 0.615), (0.50, 0.645), (0.50, 0.845), (0.28, 0.83)]
    Rc = [(0.50, 0.645), (0.73, 0.615), (0.72, 0.83), (0.50, 0.845)]
    pm = union(page_mask(*Lc, lift=0.02, sag=0.01), page_mask(Rc[1], Rc[0], Rc[3], Rc[2], lift=0.02, sag=0.01))
    cv.shape(np.clip(blur(pm, 0.01) * 2.5, 0, 1), '#5a1a12', bevel=0.01, gloss=0.2, shadow=0.45)
    cv.shape(pm, '#f6ebcc', bevel=0.02, depth=0.6, gloss=0.1, shadow=0, outline=0.55)
    cv.mul(np.clip(1 - np.abs(XN - 0.5) / 0.05, 0, 1) * pm, 0.4)
    music_page(cv, quad(*Lc), cv.rng, staves=2, lw=0.01, nw=0.08, mu=0.1, mv=0.1, initial=True, n_notes=3, ini_w=0.36)
    music_page(cv, quad(*Rc), cv.rng, staves=2, lw=0.01, nw=0.08, mu=0.1, mv=0.1, n_notes=4)
    for sg in (-1, 1):
        cv.shape(ell(0.5 + sg * 0.225, 0.725, 0.032, 0.04), sk, bevel=0.012, gloss=0.25, shadow=0.25, outline=0.5)
    cv.add('#ffb060', np.clip(1 - np.abs(XN - 0.0) / 0.9, 0, 1) ** 2 * union(sur, pm) * 0.12)
    return fin(cv, 'bronze')


def hz_court_theatre():
    cv = Canvas(70712)
    cv.fill(vgrad('#2a1a10', '#120a06'))
    # painted garden backdrop
    bx0, bx1, by0, by1 = 0.36, 0.64, 0.29, 0.63
    bd = rect(bx0, by0, bx1, by1)
    cv.over(vgrad('#6aaee6', '#e0f0f6', by0, 0.55), bd)
    cv.over('#ffffff', ells([(0.42, 0.36, 0.04, 0.015), (0.45, 0.35, 0.03, 0.02), (0.58, 0.33, 0.035, 0.014)]) * bd * 0.85)
    cv.over('#6f9a4a', rect(bx0, 0.535, bx1, by1) * bd)
    cv.over('#efe0b8', poly([(0.47, by1), (0.53, by1), (0.503, 0.535), (0.497, 0.535)]) * bd)
    tr = []
    for side in (-1, 1):
        for i in range(4):
            t = i / 4.0
            x = 0.5 + side * (0.12 - 0.095 * t)
            h = 0.15 * (1 - 0.72 * t)
            b = 0.60 - 0.06 * t
            tr.append((x, b - h * 0.55, h * 0.24, h * 0.55))
    cv.shape(ells(tr), '#3f7a3a', bevel=0.008, gloss=0.2, shadow=0.15, outline=0.35)
    cv.shape(union(rect(0.495, 0.47, 0.505, 0.54), ell(0.5, 0.465, 0.008)), '#f2ecdc', bevel=0.003, shadow=0, outline=0.3)
    # stage floor
    fl = poly([(0.17, 0.86), (0.83, 0.86), (0.64, 0.63), (0.36, 0.63)])
    cv.shape(fl, vgrad('#7a4a24', '#c08a4a', 0.63, 0.86), bevel=0, shadow=0, outline=0.4)
    cv.mul(lines([((0.36 + 0.28 * t, 0.63), (0.17 + 0.66 * t, 0.86)) for t in np.linspace(0, 1, 9)], 0.005) * fl, 0.35)
    # wings (painted flats) and sky borders, back to front
    for i in (2, 1, 0):
        t = i / 3.0
        for side in (-1, 1):
            xe = 0.17 + (0.36 - 0.17) * t
            w = 0.10 * (1 - 0.45 * t)
            yb = 0.86 + (0.63 - 0.86) * t
            yt = 0.21 + 0.06 * t
            xa, xb = xe, xe + w
            if side == 1:
                xa, xb = 1 - xe - w, 1 - xe
            wm = poly([(xa, yt), (xb, yt + 0.01), (xb, yb), (xa, yb)])
            cv.shape(wm, '#f0e4c6', bevel=0.006, gloss=0.15, shadow=0.35, outline=0.5)
            fol = ells([((xa + xb) / 2 + side * 0.01, yt + 0.06 + 0.07 * j, w * 0.55, 0.05 * (1 - 0.3 * t)) for j in range(4)])
            cv.over(mix('#4f8a46', '#8ab868', 0.3 * t), fol * wm * 0.9)
            cv.over('#7a5030', rect((xa + xb) / 2 - 0.006, yb - 0.12 * (1 - 0.4 * t), (xa + xb) / 2 + 0.006, yb) * wm)
            cv.mul(rect(xa if side == 1 else xb - 0.012, yt, xa + 0.012 if side == 1 else xb, yb) * wm, 0.35)
        bm = rect(0.17 + 0.19 * t, 0.20 + 0.06 * t, 0.83 - 0.19 * t, 0.245 + 0.065 * t)
        cv.shape(bm, vgrad('#8cc4ee', '#c8e6f6', 0.2, 0.31), bevel=0.006, gloss=0.2, shadow=0.3, outline=0.45)
        cv.over('#ffffff', ells([(x, 0.232 + 0.065 * t, 0.03 * (1 - 0.4 * t), 0.012) for x in np.linspace(0.24 + 0.15 * t, 0.76 - 0.15 * t, 4)]) * bm * 0.8)
    # footlights
    for x in np.linspace(0.23, 0.77, 7):
        cv.glow(ell(x, 0.845, 0.01), '#ffb040', 0.04, 0.55)
        cv.shape(poly([(x - 0.008, 0.85), (x, 0.82), (x + 0.008, 0.85)], soft=1.5), '#ffe080', bevel=0.003, gloss=0.4, shadow=0, outline=0.2)
    cv.add('#ffc070', fl * np.clip((YN - 0.70) / 0.16, 0, 1) * 0.25)
    # blue swag valance
    sw = union(rect(0.17, 0.19, 0.83, 0.235), ells([(x, 0.232, 0.066, 0.035) for x in np.linspace(0.235, 0.765, 5)]) * band(0.23, 1))
    cv.shape(sw, '#3a6ab8', bevel=0.012, gloss=0.3, shadow=0.4, outline=0.55)
    cv.shape(union(*[arc(x, 0.232, 0.066, 0.035, 10, 170, 0.01) for x in np.linspace(0.235, 0.765, 5)]), '#f2c450', bevel=0.003,
             gloss=0.6, shadow=0, outline=0.3)
    # gilded proscenium
    frame_m = sub(rect(-0.1, -0.1, 1.1, 1.1), rect(0.17, 0.19, 0.83, 0.86))
    cv.shape(frame_m, agrad('#ffe39a', '#9a6418', 55), bevel=0.03, gloss=0.55, shadow=0.45, outline=0.6)
    cv.shape(sub(rect(0.145, 0.165, 0.855, 0.885), rect(0.17, 0.19, 0.83, 0.86)), '#f8d878', bevel=0.008, gloss=0.6, shadow=0, outline=0.4)
    cv.shape(ell(0.5, 0.10, 0.07, 0.055), '#f6d474', bevel=0.014, gloss=0.7, shadow=0.3, outline=0.5)
    cv.shape(ell(0.5, 0.10, 0.045, 0.034), '#7ab8e8', bevel=0.01, depth=-0.6, gloss=0.3, shadow=0, outline=0.4)
    cv.shape(rect(0.17, 0.86, 0.83, 0.93), '#4a2a16', bevel=0.01, gloss=0.2, shadow=0.2, outline=0.5)
    return fin(cv, 'bronze')


def hz_ballet_school():
    cv = Canvas(70713)
    cv.fill(vgrad('#f4ebe2', '#e2cfc4', 0, 0.66))
    # tall arched window, bright
    win = union(rect(0.08, 0.17, 0.34, 0.62), ell(0.21, 0.17, 0.13, 0.11))
    cv.shape(np.clip(blur(win, 0.01) * 2.5, 0, 1), '#fbf8f4', bevel=0.012, gloss=0.2, shadow=0.25, outline=0.4)
    cv.over(vgrad('#ffffff', '#cfe6f6', 0.08, 0.62), win)
    cv.shape(union(rect(0.203, 0.08, 0.217, 0.62), rect(0.08, 0.33, 0.34, 0.343), rect(0.08, 0.475, 0.34, 0.488)) * win, '#f6f2ee',
             bevel=0.004, shadow=0.15, outline=0.35)
    cv.glow(win, '#ffffff', 0.06, 0.6)
    cv.add('#fffaf0', poly([(0.08, 0.62), (0.34, 0.62), (0.75, 1.02), (0.25, 1.02)], soft=8) * 0.25)
    # pilaster on the right
    cv.shape(rect(0.86, 0.0, 0.94, 0.66), '#f2e6dc', bevel=0.012, gloss=0.2, shadow=0.25, outline=0.35)
    # honey wood floor
    fl = band(0.655, 1.01)
    cv.over(vgrad('#e6b26a', '#b07636', 0.655, 1.0), fl)
    vx, vy = 0.5, 0.30
    pl = [((x, 0.655), (vx + (x - vx) * (1.0 - vy) / (0.655 - vy) * 1.02, 1.02)) for x in np.arange(XMIN - 0.3, XMAX + 0.3, 0.05)]
    cv.mul(lines(pl, 0.005) * fl, 0.3)
    cv.add('#fff4e0', ell(0.38, 0.80, 0.22, 0.06, soft=10) * 0.35)
    cv.shape(band(0.645, 0.668), '#d8c4b4', bevel=0.004, shadow=0.2, outline=0.4)
    # barre on brackets
    cv.mul(blur(band(0.515, 0.53), 0.008), 0.25)
    for x in (0.06, 0.40, 0.78, -0.2, 1.1):
        cv.shape(poly([(x - 0.008, 0.505), (x + 0.008, 0.505), (x + 0.006, 0.56), (x - 0.006, 0.56)]), '#b8b0a8', bevel=0.004, shadow=0.2,
                 outline=0.4)
    cv.shape(rect(XMIN - 0.1, 0.49, XMAX + 0.1, 0.51), agrad('#e8b06a', '#9a6028', 80), bevel=0.008, gloss=0.6, shadow=0.35, outline=0.5)
    # the dancer in arabesque, one hand on the barre
    sk = '#f4d2bc'
    f = 1.13

    def S(p):
        return (0.55 + (p[0] - 0.55) * f, 0.60 + (p[1] - 0.60) * f)
    s = 0.6 * f
    neck, hip = S((0.585, 0.405)), S((0.55, 0.61))
    arms = ([S((0.52, 0.46)), (0.462, 0.494)], [S((0.67, 0.36)), S((0.775, 0.305))])
    legs = ([S((0.41, 0.575)), S((0.255, 0.53))], [S((0.555, 0.75)), S((0.56, 0.885))])
    body(cv, neck, hip, s, 1, arms=arms, legs=legs, cloth='#f6c6d0', skin=sk, legc='#f6c8cc', shoe='#f0a6b6', sleeve=0.0,
         sw=0.2, hw=0.19, aw=0.06, lw=0.08, head=S((0.595, 0.345)), sh=0.35)
    sk_m = poly(cr([S(p) for p in [(0.505, 0.575), (0.60, 0.585), (0.665, 0.655), (0.58, 0.665), (0.47, 0.655), (0.42, 0.62)]], 5, True))
    cv.shape(sk_m, '#fadce2', bevel=0.012, gloss=0.3, shadow=0.25, outline=0.4)
    cv.over('#ffffff', sk_m * 0.25)
    hx, hy = S((0.598, 0.342))
    hd(cv, hx, hy, 0.043 * f, sk, d=1, expr='serene', hair='bun', hairc='#4a2a18')
    return fin(cv, 'bronze')


def hz_sound_archive():
    cv = Canvas(70714)
    field(cv, '#3c434c', '#1a1e24', tex=0.1)
    rng = cv.rng
    steel = '#8e98a4'
    shelves = [0.27, 0.47, 0.67]
    cv.shape(rects([(XMIN, y, XMAX, y + 0.022) for y in [0.07] + shelves]), steel, bevel=0.006, gloss=0.4, shadow=0.4, outline=0.5)
    ups = [0.08, 0.50, 0.92] if ICON else [-0.34, 0.08, 0.50, 0.92, 1.34]
    for y0, y1 in zip([0.07] + shelves[:-1], shelves):
        for xa, xb in zip(sorted(ups)[:-1], sorted(ups)[1:]):
            x = xa + 0.03
            while x < xb - 0.06:
                if rng.random() < 0.45:
                    w, h = 0.05, 0.13 + 0.03 * rng.random()
                    tub = union(rect(x, y1 - h, x + w, y1), ell(x + w / 2, y1 - h, w / 2, 0.012))
                    cv.shape(tub, mix('#a8743e', '#7a5028', rng.random()), bevel=0.008, gloss=0.3, shadow=0.3, outline=0.5)
                    cv.shape(ell(x + w / 2, y1 - h, w / 2, 0.012), '#c89a60', bevel=0.003, shadow=0, outline=0.3)
                    cv.over('#f2ead6', rect(x + 0.01, y1 - h * 0.6, x + w - 0.01, y1 - h * 0.4))
                    x += w + 0.008
                else:
                    nn = int(rng.integers(4, 8))
                    for i in range(nn):
                        h = 0.15 + 0.02 * rng.random()
                        c = ['#5a4a3a', '#8a7a64', '#3a3a40', '#b0a080', '#6a3a2a', '#c8b898'][int(rng.integers(0, 6))]
                        cv.shape(rect(x, y1 - h, x + 0.013, y1), c, bevel=0.003, gloss=0.2, shadow=0.15, outline=0.45, ow=0.006)
                        x += 0.0145
                    x += 0.01
    cv.shape(rects([(x - 0.018, 0.04, x + 0.018, 1.0) for x in ups]), steel, bevel=0.008, gloss=0.45, shadow=0.45, outline=0.55)
    for x in ups:
        cv.over('#2a3038', ells([(x, y, 0.005, 0.005) for y in np.arange(0.12, 0.95, 0.035)]) * 0.8)
    # reading table
    cv.shape(band(0.79, 0.835), '#5a3820', bevel=0.01, gloss=0.3, shadow=0.5, outline=0.55)
    cv.over(vgrad('#3a2414', '#1a100a', 0.835, 1.0), band(0.835, 1.01))
    # phonograph: wooden case, turntable, big brass horn
    cv.shape(rrect(0.13, 0.66, 0.43, 0.795, 0.01), '#8a5a30', bevel=0.012, gloss=0.35, shadow=0.45)
    cv.shape(rect(0.15, 0.68, 0.41, 0.775), '#7a4c28', bevel=0.006, depth=-0.6, gloss=0.2, shadow=0, outline=0.4)
    cv.shape(ell(0.25, 0.66, 0.10, 0.022), '#1a1a1c', bevel=0.006, gloss=0.6, shadow=0.2)
    cv.shape(rect(0.43, 0.71, 0.46, 0.73), '#b8bcc4', bevel=0.004, gloss=0.6, shadow=0.2)
    p0, p1, p2 = (0.36, 0.655), (0.40, 0.42), (0.635, 0.34)
    path = bez(p0, p1, p2, 28)
    left, right = [], []
    for i, (x, y) in enumerate(path):
        t = i / (len(path) - 1)
        a, b = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L, dx / L
        w = 0.013 + 0.115 * t ** 2.4
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    horn = poly(left + right[::-1])
    hc = agrad('#ffe594', '#9a6418', 60)
    cv.shape(horn, hc, bevel=0.03, gloss=0.75, shadow=0.5, outline=0.6)
    cv.mul(lines([[(x + (l[0] - x) * f, y + (l[1] - y) * f) for (x, y), l in zip(path[6:], left[6:])] for f in (0.5,)] +
                 [[(x + (r[0] - x) * f, y + (r[1] - y) * f) for (x, y), r in zip(path[6:], right[6:])] for f in (0.5,)], 0.005) * horn, 0.25)
    ang = math.degrees(math.atan2(p2[1] - p1[1], p2[0] - p1[0]))
    bell = ellp(p2[0] + 0.006, p2[1] - 0.002, 0.05, 0.13, ang)
    cv.shape(bell, '#ffd870', bevel=0.016, gloss=0.8, shadow=0.3, outline=0.6)
    cv.over(rgrad(p2[0] + 0.01, p2[1] + 0.02, 0.12, '#2a1606', '#a8701c'), ellp(p2[0] + 0.01, p2[1] - 0.002, 0.034, 0.108, ang))
    return fin(cv, 'steel')


def hz_swing_ballroom():
    cv = Canvas(70715)
    field(cv, '#2a0e22', '#120610', glow='#c04a88', gy=0.38, gr=0.8, ga=0.5, tex=0.1)
    # art-deco bandshell
    cx, cy = 0.5, 0.53
    for i, (r, c) in enumerate(((0.44, '#e8b84a'), (0.385, '#f08ab8'), (0.33, '#e8b84a'), (0.275, '#f08ab8'), (0.22, '#7a2a52'))):
        cv.shape(pie(cx, cy, r, 180, 360) * band(-1, cy), c, bevel=0.012, gloss=0.4, shadow=0.3 if i == 0 else 0.1, outline=0.45)
    cv.mul(lines([((cx, cy), (cx + 0.44 * math.cos(math.radians(a)), cy + 0.44 * math.sin(math.radians(a)))) for a in range(195, 350, 18)],
                 0.006) * pie(cx, cy, 0.44, 180, 360) * sub(Z() + 1, pie(cx, cy, 0.22, 180, 360)), 0.35)
    if not ICON:
        for x in (-0.12, 1.12):
            cv.shape(rect(x - 0.03, 0.08, x + 0.03, 0.53), '#e8b84a', bevel=0.012, gloss=0.5, shadow=0.3)
    # the band: stands, players, brass
    for i, x in enumerate(np.linspace(0.22, 0.78, 6)):
        cv.shape(rrect(x - 0.035, 0.405, x + 0.035, 0.46, 0.012), '#141018', bevel=0.01, gloss=0.3, shadow=0.2, outline=0.45)
        cv.shape(ell(x, 0.39, 0.021), ['#6a4430', '#e8b890', '#8a5a3c'][i % 3], bevel=0.008, gloss=0.3, shadow=0.1, outline=0.45)
        cv.shape(poly([(x + 0.012, 0.40), (x + 0.05, 0.37), (x + 0.056, 0.39), (x + 0.02, 0.41)]), '#ffd860', bevel=0.004, gloss=0.8,
                 shadow=0.1, outline=0.4)
        cv.shape(ell(x + 0.055, 0.38, 0.011, 0.016), '#ffe080', bevel=0.004, gloss=0.8, shadow=0, outline=0.4)
        cv.shape(rect(x - 0.042, 0.43, x + 0.042, 0.50), '#f6eae6', bevel=0.006, gloss=0.3, shadow=0.3, outline=0.5)
        cv.over('#e86aa0', poly([(x - 0.042, 0.47), (x, 0.445), (x + 0.042, 0.47), (x + 0.042, 0.48), (x, 0.455), (x - 0.042, 0.48)]))
    cv.glow(ells([(x + 0.055, 0.38, 0.01, 0.012) for x in np.linspace(0.22, 0.78, 6)]), '#ffe080', 0.02, 0.6)
    # bandstand front
    cv.shape(band(0.50, 0.585), '#1a1018', bevel=0.01, gloss=0.3, shadow=0.45, outline=0.55)
    cv.over('#e8b84a', union(band(0.515, 0.523), band(0.565, 0.572)))
    # polished black-and-white floor
    vy = 0.33
    fl = band(0.585, 1.01)
    Xw = (XN - 0.5) / np.maximum(YN - vy, 0.02)
    Zw = 1.0 / np.maximum(YN - vy, 0.02)
    chk = (np.floor(Xw * 2.2) + np.floor(Zw * 1.1)) % 2
    floor_c = np.where(chk[..., None] > 0.5, C('#ece2e6'), C('#16101a'))
    cv.over(floor_c * (0.75 + 0.35 * np.clip((YN - 0.585) / 0.4, 0, 1))[..., None], fl)
    cv.add('#ffd0e8', fl * np.clip(1 - np.abs(XN - 0.5) / 0.25, 0, 1) * np.clip(1 - (YN - 0.585) / 0.25, 0, 1) * 0.3)
    # chandelier
    cv.shape(line([(0.5, -0.02), (0.5, 0.07)], 0.008), '#c8a040', bevel=0, shadow=0, outline=0.3)
    ch = union(ell(0.5, 0.10, 0.09, 0.03), poly([(0.43, 0.10), (0.57, 0.10), (0.52, 0.17), (0.48, 0.17)]))
    cv.glow(ch, '#fff0c0', 0.06, 0.8)
    cv.shape(ch, '#ffe8a0', bevel=0.01, gloss=0.8, shadow=0.2, outline=0.4)
    cv.add('#ffffff', ells([(0.5 + 0.08 * math.cos(t), 0.10 + 0.026 * math.sin(t), 0.008, 0.008) for t in np.linspace(0, 6.28, 9)]))
    # dancing couples
    def couple(xm, xw, s, dress, man='#16141c', skin_m='#e8b890', skin_w='#c8906a'):
        m, hand, (hx, hy), hr = fig(xm, 0.96, s, 1, arm=80, arm2=20, stride=0.12)
        cv.shape(m, man, bevel=0.008, gloss=0.3, shadow=0.35, outline=0.55)
        cv.over('#f6f2f0', poly([(xm - 0.01, 0.96 - s * 0.76), (xm + 0.022, 0.96 - s * 0.76), (xm + 0.012, 0.96 - s * 0.58), (xm, 0.96 - s * 0.58)]))
        cv.shape(KP.peg_m(hx, hy, hr, 1), skin_m, bevel=0.006, gloss=0.25, shadow=0, outline=0.45)
        KP.peg_face(cv, hx, hy, hr, 1, skin_m, None)
        cv.shape(ell(hx - hr * 0.2, hy - hr * 0.4, hr * 0.95, hr * 0.65) * band(-1, hy - hr * 0.1), '#1a1210', bevel=0.004, shadow=0, outline=0.3)
        w, hand2, (wx, wy), wr = fig(xw, 0.96, s * 0.94, -1, arm=80, arm2=150, stride=0.16, lean=0.15)
        cv.shape(w, skin_w, bevel=0.008, gloss=0.25, shadow=0.35, outline=0.55)
        top = w * (YN < 0.96 - s * 0.94 * 0.44)
        cv.shape(top, dress, bevel=0.008, gloss=0.3, shadow=0, outline=0)
        hy0 = 0.96 - s * 0.94 * 0.46
        sk_ = poly([(xw - 0.04, hy0), (xw + 0.035, hy0), (xw + 0.13 * s / 0.34, hy0 + 0.12 * s / 0.34), (xw - 0.11 * s / 0.34, hy0 + 0.14 * s / 0.34)])
        cv.shape(sk_, dress, bevel=0.01, gloss=0.35, shadow=0.25, outline=0.55)
        cv.shape(ell(wx, wy, wr), skin_w, bevel=0.006, gloss=0.25, shadow=0, outline=0.45)
        cv.shape(ell(wx + wr * 0.25, wy - wr * 0.3, wr * 1.05, wr * 0.8) * band(-1, wy + wr * 0.2), '#2a1610', bevel=0.004, shadow=0, outline=0.3)
    couple(0.25, 0.39, 0.34, '#f070a8')
    couple(0.61, 0.75, 0.34, '#f0c040', man='#f2f0ea', skin_m='#a86a48', skin_w='#f0c8a0')
    if not ICON:
        couple(-0.12, 0.02, 0.30, '#c050e0')
        couple(0.98, 1.12, 0.30, '#f07070')
    return fin(cv, 'steel')


def hz_record_pressing_plant():
    cv = Canvas(70716)
    field(cv, '#4a5560', '#20262c', glow='#8aa0b4', gy=0.35, ga=0.35, tex=0.12)
    steel = '#9aa6b2'
    # columns and crown
    for x in (0.18, 0.66):
        cv.shape(rect(x, 0.13, x + 0.08, 0.86), agrad('#c8d0d8', '#5a6470', 0), bevel=0.02, gloss=0.6, shadow=0.45)
    cv.shape(rrect(0.12, 0.08, 0.80, 0.24, 0.02), steel, bevel=0.025, gloss=0.5, shadow=0.5)
    cv.over('#e8b420', rect(0.12, 0.20, 0.80, 0.215))
    # hydraulic ram and upper platen
    cv.shape(rect(0.39, 0.24, 0.53, 0.30), '#6a7480', bevel=0.012, gloss=0.4, shadow=0.35)
    cv.shape(rect(0.425, 0.29, 0.495, 0.35), agrad('#ffffff', '#8a96a2', 0), bevel=0.012, gloss=0.9, shadow=0.3)
    cv.shape(rrect(0.24, 0.35, 0.68, 0.41, 0.01), steel, bevel=0.016, gloss=0.5, shadow=0.45)
    # lower platen and base
    cv.shape(rrect(0.14, 0.64, 0.78, 0.92, 0.015), '#5e6873', bevel=0.02, gloss=0.4, shadow=0.5)
    cv.over('#e8b420', union(*[poly([(x, 0.86), (x + 0.04, 0.86), (x + 0.08, 0.92), (x + 0.04, 0.92)]) for x in np.arange(0.14, 0.78, 0.08)]) *
            rect(0.14, 0.86, 0.78, 0.92))
    cv.shape(rrect(0.22, 0.585, 0.70, 0.645, 0.01), steel, bevel=0.016, gloss=0.5, shadow=0.4)
    # the fresh record, steaming
    cx, cy = 0.46, 0.575
    rec = ell(cx, cy, 0.20, 0.055)
    cv.shape(rec, '#121214', bevel=0.012, gloss=0.4, shadow=0.35, outline=0.6)
    for r in (0.17, 0.14, 0.11):
        cv.add('#6a6a78', ring(cx, cy, r, r * 0.275, 0.004) * 0.35)
    cv.add('#ffffff', ellp(cx - 0.06, cy - 0.022, 0.05, 0.008, 12) * 0.35)
    cv.shape(ell(cx, cy, 0.065, 0.018), '#d81e1e', bevel=0.006, gloss=0.4, shadow=0, outline=0.4)
    cv.over('#0a0a0a', ell(cx, cy, 0.008, 0.004))
    steam(cv, cx - 0.06, cy - 0.01, 0.17, n=3, w=0.014, a=0.6, spread=0.05, phase=0.5)
    steam(cv, cx + 0.08, cy - 0.01, 0.15, n=2, w=0.012, a=0.5, spread=0.04, phase=2.0)
    # stack of finished records
    sx = 0.865
    for i in range(9):
        y = 0.88 - i * 0.022
        cv.shape(ell(sx, y, 0.085, 0.024), '#141416', bevel=0.004, gloss=0.4, shadow=0.15 if i == 0 else 0, outline=0.55, ow=0.008)
    cv.shape(ell(sx, 0.88 - 8 * 0.022, 0.03, 0.009), '#d81e1e', bevel=0.003, gloss=0.4, shadow=0, outline=0.3)
    cv.shape(rect(0.77, 0.89, 0.96, 0.93), '#4a545e', bevel=0.006, gloss=0.3, shadow=0.3)
    return fin(cv, 'steel')


def hz_discotheque():
    cv = Canvas(70717)
    field(cv, '#120618', '#06020a', glow='#5a1a7a', gy=0.3, ga=0.4, tex=0.08)
    # light beams crossing the dark
    for (p, q0, q1, c, a) in (((0.06, 0.02), (0.60, 1.02), (0.80, 1.02), '#ff2ab8', 0.35), ((0.94, 0.02), (0.20, 1.02), (0.40, 1.02), '#8a4aff', 0.35),
                              ((0.5, 0.25), (-0.1, 0.62), (0.02, 0.80), '#2ad8ff', 0.25), ((0.5, 0.25), (1.1, 0.70), (0.98, 0.86), '#ff6ad8', 0.25)):
        cv.add(c, blur(poly([p, q0, q1]), 0.012) * a)
    # floor of lit squares
    vy = 0.40
    fl = band(0.64, 1.01)
    Xw = (XN - 0.5) / np.maximum(YN - vy, 0.02)
    Zw = 1.0 / np.maximum(YN - vy, 0.02)
    gi, gj = np.floor(Xw * 2.0), np.floor(Zw * 1.15)
    hsh = np.abs(np.sin(gi * 12.9898 + gj * 78.233) * 43758.5453) % 1.0
    pal = ['#ff2ab8', '#8a3aff', '#28d8ff', '#ff7ad8', '#3a1450', '#ffd040']
    col = np.zeros((H, W, 3), np.float32)
    for k, c in enumerate(pal):
        col = np.where((np.clip((hsh * len(pal)).astype(int), 0, len(pal) - 1) == k)[..., None], C(c), col)
    fu, fv = Xw * 2.0 - gi, Zw * 1.15 - gj
    grout = np.clip(1 - np.minimum(np.minimum(fu, 1 - fu), np.minimum(fv, 1 - fv)) / 0.07, 0, 1)
    cv.over(np.clip(col * (0.6 + 0.6 * np.clip((YN - 0.64) / 0.36, 0, 1))[..., None], 0, 1), fl)
    cv.mul(fl * grout, 0.8)
    cv.add('#ff60d0', blur(fl * (1 - grout), 0.02) * 0.25)
    cv.mul(blur(band(0.62, 0.66), 0.01), 0.6)
    # dancers in silhouette
    for (x, b, s, a1, a2, d) in ((0.17, 0.99, 0.30, 160, 120, 1), (0.84, 0.99, 0.30, 150, 30, -1), (0.62, 0.86, 0.20, 140, 160, -1),
                                 (0.36, 0.87, 0.20, 100, 170, 1)) + (((-0.08, 0.98, 0.30, 165, 140, 1), (1.08, 0.97, 0.28, 120, 160, -1)) if not ICON else ()):
        m, hand, (hx, hy), hr = fig(x, b, s, d, arm=a1, arm2=a2, stride=0.12)
        cv.shape(union(m, ell(hx, hy, hr)), '#0a0410', bevel=0.004, gloss=0.2, shadow=0, outline=0.3)
        cv.add('#ff60d0', np.clip(union(m, ell(hx, hy, hr)) - shift(union(m, ell(hx, hy, hr)), 0.006, 0.0), 0, 1) * 0.6)
    # the mirror ball
    cv.shape(line([(0.5, -0.02), (0.5, 0.10)], 0.008), '#9a9aa8', bevel=0, shadow=0, outline=0.3)
    bx, by, r = 0.5, 0.25, 0.155
    dx, dy = (XN - bx) / r, (YN - by) / r
    rr2 = dx * dx + dy * dy
    dz = np.sqrt(np.clip(1 - rr2, 0, 1))
    lat = np.arcsin(np.clip(dy, -1, 1))
    lon = np.arctan2(dx, np.maximum(dz, 1e-3))
    Nf = 9
    a_ = (lat + math.pi / 2) / (math.pi / Nf)
    b_ = lon * np.cos(lat) / (math.pi / Nf) + 20
    fi, fj = np.floor(a_), np.floor(b_)
    hs = np.abs(np.sin(fi * 7.13 + fj * 3.71) * 43758.5) % 1.0
    tint = np.where((hs < 0.2)[..., None], C('#ff60d0'), np.where((hs < 0.35)[..., None], C('#9a7aff'), np.where((hs < 0.45)[..., None], C('#60e8ff'), C('#d8dce8'))))
    lam = np.clip(-dx * 0.55 - dy * 0.6 + dz * 0.6, 0, 1)
    shade = 0.25 + 0.8 * lam + 0.5 * (hs > 0.9)
    gl = np.clip(1 - np.minimum(np.minimum(a_ - fi, 1 - (a_ - fi)), np.minimum(b_ - fj, 1 - (b_ - fj))) / 0.12, 0, 1)
    ball = ell(bx, by, r, soft=1.0)
    cv.over(np.clip(tint * shade[..., None] * (1 - 0.7 * gl[..., None]), 0, 1), ball)
    cv.over((0.03, 0.03, 0.05), np.clip(blur(ball, 0.006) * 2.5, 0, 1) - ball)
    for (sx, sy, sr) in ((0.43, 0.19, 0.045), (0.56, 0.31, 0.03), (0.47, 0.32, 0.022)):
        sp = union(line([(sx - sr, sy), (sx + sr, sy)], 0.006), line([(sx, sy - sr), (sx, sy + sr)], 0.006))
        cv.add('#ffffff', sp * 0.9)
        cv.glow(ell(sx, sy, 0.008), '#ffffff', 0.02, 0.8)
    # spots of reflected light
    for _ in range(int(26 * (XMAX - XMIN))):
        x, y = randx(cv.rng), cv.rng.random() * 0.6
        if (x - bx) ** 2 + (y - by) ** 2 < (r + 0.03) ** 2:
            continue
        cv.add(['#ff8ae0', '#b09aff', '#8af0ff', '#ffffff'][int(cv.rng.integers(0, 4))], ell(x, y, 0.006, soft=2.0) * 0.8)
    return fin(cv, 'steel')


def hz_synthesizer_workshop():
    cv = Canvas(70718)
    field(cv, '#4a3c30', '#241c16', tex=0.15)
    cv.mul(ells([(x, y, 0.005, 0.005) for x in np.arange(XMIN, XMAX, 0.045) for y in np.arange(0.03, 0.66, 0.045)]), 0.5)
    # bench
    cv.shape(poly([(XMIN - 0.1, 0.70), (XMAX + 0.1, 0.70), (XMAX + 0.1, 0.87), (XMIN - 0.1, 0.87)]), vgrad('#7a4a28', '#5a3418', 0.70, 0.87),
             bevel=0.008, gloss=0.3, shadow=0.4, outline=0.5)
    cv.mul(lines([((XMIN, y), (XMAX, y + 0.01)) for y in (0.74, 0.79, 0.83)], 0.004), 0.25)
    cv.shape(band(0.87, 0.93), '#3a2210', bevel=0.008, gloss=0.2, shadow=0.2, outline=0.5)
    cv.over('#140c08', band(0.93, 1.01))
    # synthesizer cabinet with its lid open
    lid = poly([(0.07, 0.30), (0.53, 0.30), (0.49, 0.10), (0.11, 0.10)])
    cv.shape(lid, '#6a3e20', bevel=0.012, gloss=0.3, shadow=0.4, outline=0.55)
    pcb = poly([(0.10, 0.285), (0.50, 0.285), (0.47, 0.125), (0.13, 0.125)])
    cv.shape(pcb, '#2a7040', bevel=0.004, gloss=0.3, shadow=0, outline=0.4)
    cv.over('#d8b040', lines([((0.15 + 0.05 * i, 0.15), (0.15 + 0.05 * i, 0.27)) for i in range(7)], 0.004) * pcb * 0.7)
    cv.shape(rects([(0.16, 0.17, 0.23, 0.21), (0.27, 0.22, 0.36, 0.26), (0.39, 0.16, 0.45, 0.20), (0.17, 0.235, 0.22, 0.265)]), '#141414',
             bevel=0.003, gloss=0.5, shadow=0.2, outline=0.4)
    case = rrect(0.06, 0.29, 0.54, 0.76, 0.015)
    cv.shape(case, '#7a4824', bevel=0.016, gloss=0.35, shadow=0.5)
    panel = rect(0.09, 0.32, 0.51, 0.73)
    cv.shape(panel, '#16161a', bevel=0.006, gloss=0.3, shadow=0, outline=0.5)
    for y in (0.385, 0.48):
        for x in np.linspace(0.14, 0.46, 5):
            cv.shape(ell(x, y, 0.022), '#e0e2e6', bevel=0.008, gloss=0.7, shadow=0.3, outline=0.55)
            cv.over('#1a1a1a', ell(x, y - 0.006, 0.006))
    jk = [(x, 0.585) for x in np.linspace(0.13, 0.47, 6)] + [(x, 0.66) for x in np.linspace(0.13, 0.47, 6)]
    cv.over('#000000', ells([(x, y, 0.009, 0.009) for (x, y) in jk]))
    for (i, j, s_, c) in ((0, 9, 0.12, '#ff8a1c'), (2, 7, 0.16, '#e83030'), (4, 6, 0.10, '#f0d020'), (1, 11, 0.20, '#3070f0'), (5, 8, 0.08, '#ff8a1c')):
        p, q = jk[i], jk[j]
        mid = ((p[0] + q[0]) / 2, max(p[1], q[1]) + s_)
        cv.shape(line(bez(p, mid, q, 30), 0.014), c, bevel=0.005, gloss=0.6, shadow=0.4, outline=0.55)
    # oscilloscope with a green sine trace
    cv.shape(rrect(0.60, 0.31, 0.91, 0.75, 0.02), '#8c949e', bevel=0.02, gloss=0.45, shadow=0.5)
    cv.shape(arc(0.755, 0.31, 0.10, 0.06, 185, 355, 0.014), '#5a626c', bevel=0.004, shadow=0.2, outline=0.4)
    scr = rrect(0.635, 0.35, 0.875, 0.60, 0.035)
    cv.shape(scr, '#06200e', bevel=0.012, depth=-0.8, gloss=0.3, shadow=0, outline=0.6)
    cv.over('#2a8a4a', union(lines([((0.635, y), (0.875, y)) for y in np.linspace(0.39, 0.56, 4)], 0.003),
                             lines([((x, 0.35), (x, 0.60)) for x in np.linspace(0.675, 0.835, 5)], 0.003)) * scr * 0.6)
    wv = line([(0.65 + 0.21 * t, 0.475 - 0.075 * math.sin(t * 4 * math.pi)) for t in np.linspace(0, 1, 60)], 0.011)
    cv.glow(wv, '#40ff70', 0.02, 0.9)
    cv.add('#c8ffd0', wv)
    for x in (0.67, 0.755, 0.84):
        cv.shape(ell(x, 0.665, 0.022), '#202226', bevel=0.008, gloss=0.6, shadow=0.3, outline=0.5)
    # soldering iron in its stand, tip hot
    cv.shape(sline([(0.03, 0.97), (0.10, 0.90), (0.18, 0.885), (0.24, 0.86)], 0.008), '#1a1a1c', bevel=0, shadow=0.2, outline=0.3)
    cv.shape(line([(0.24, 0.86), (0.40, 0.80)], 0.034), '#2a50a0', bevel=0.012, gloss=0.5, shadow=0.45, outline=0.55)
    cv.shape(line([(0.40, 0.80), (0.53, 0.755)], 0.013), '#c8ccd2', bevel=0.004, gloss=0.8, shadow=0.3, outline=0.5)
    cv.glow(ell(0.535, 0.752, 0.008), '#ff7020', 0.02, 0.9)
    cv.shape(sline([(0.52, 0.80), (0.56, 0.76), (0.60, 0.80)], 0.01), '#9aa0a8', bevel=0.003, shadow=0.2, outline=0.4)
    return fin(cv, 'steel')


def hz_content_delivery_hub():
    cv = Canvas(70719)
    rng = cv.rng
    vx, vy = 0.5, 0.45
    cv.fill(vgrad('#05070c', '#0e1420', 0, 0.45))
    fl = band(0.45, 1.01)
    cv.over(vgrad('#2a3240', '#6a7484', 0.45, 1.0), fl)
    Xw = (XN - vx) / np.maximum(YN - vy, 0.01)
    Zw = 1.0 / np.maximum(YN - vy, 0.01)
    gu, gv = (Xw * 1.6) % 1.0, (Zw * 0.9) % 1.0
    cv.mul(fl * np.clip(1 - np.minimum(np.minimum(gu, 1 - gu), np.minimum(gv, 1 - gv)) / 0.05, 0, 1), 0.35)
    cv.add('#3a8aff', fl * np.clip(1 - np.abs(XN - vx) / 0.35, 0, 1) * 0.15)
    # back wall glow
    zb = 9.0
    cv.add('#2a6aff', blur(rect(vx - 0.44 / zb, vy - 0.40 / zb, vx + 0.44 / zb, vy + 0.48 / zb), 0.02) * 0.9)
    leds = []
    for side in (-1, 1):
        Xr = side * 0.42
        zs = list(np.arange(1.0, zb, 0.55))
        for z0, z1 in zip(zs[:-1], zs[1:]):
            pts = [(vx + Xr / z0, vy - 0.42 / z0), (vx + Xr / z1, vy - 0.42 / z1), (vx + Xr / z1, vy + 0.47 / z1), (vx + Xr / z0, vy + 0.47 / z0)]
            if side == 1:
                pts = [pts[1], pts[0], pts[3], pts[2]]
            m = poly(pts)
            f = min(1.0, 1.4 / z0)
            cv.over(mix('#05060a', '#1a1e26', f), m)
            cv.over('#3a404c', lines([(pts[0], pts[3])], max(0.002, 0.008 / z0)) * 0.9)
            cv.over('#2a2e38', poly([(vx + Xr / z0, vy - 0.42 / z0), (vx + Xr / z1, vy - 0.42 / z1), (vx + Xr / z1, vy - 0.36 / z1), (vx + Xr / z0, vy - 0.36 / z0)]))
            for Y in np.arange(-0.30, 0.40, 0.075):
                for fz in (0.25, 0.55, 0.8):
                    if rng.random() < 0.75:
                        z = z0 + (z1 - z0) * fz
                        leds.append((vx + Xr / z, vy + Y / z, max(0.0025, 0.011 / z), rng.random()))
    blue = ells([(x, y, r, r) for (x, y, r, q) in leds if q < 0.8])
    wht = ells([(x, y, r, r) for (x, y, r, q) in leds if q >= 0.8])
    cv.glow(blue, '#2a8aff', 0.012, 0.9)
    cv.add('#5ab8ff', blue)
    cv.add('#e0f4ff', wht)
    cv.add('#2a6aff', blur(blue, 0.01) * fl * 0.5)
    # overhead yellow cable tray with bright fibres
    zN, zF = 1.0, zb
    tray_m = poly([(vx - 0.13 / zN, vy - 0.30 / zN), (vx + 0.13 / zN, vy - 0.30 / zN), (vx + 0.13 / zF, vy - 0.30 / zF), (vx - 0.13 / zF, vy - 0.30 / zF)])
    side_m = poly([(vx - 0.13 / zN, vy - 0.30 / zN), (vx + 0.13 / zN, vy - 0.30 / zN), (vx + 0.13 / zN, vy - 0.25 / zN), (vx - 0.13 / zN, vy - 0.25 / zN)])
    lip = poly([(vx - 0.13 / zN, vy - 0.30 / zN), (vx - 0.13 / zF, vy - 0.30 / zF), (vx - 0.13 / zF, vy - 0.27 / zF), (vx - 0.13 / zN, vy - 0.25 / zN)])
    lip2 = poly([(vx + 0.13 / zN, vy - 0.30 / zN), (vx + 0.13 / zF, vy - 0.30 / zF), (vx + 0.13 / zF, vy - 0.27 / zF), (vx + 0.13 / zN, vy - 0.25 / zN)])
    cv.shape(union(tray_m), '#c89a10', bevel=0, shadow=0.3, outline=0.5)
    fib = lines([((vx + u / zN, vy - 0.285 / zN), (vx + u / zF, vy - 0.285 / zF)) for u in np.linspace(-0.10, 0.10, 6)], 0.008)
    cv.glow(fib, '#fff6c0', 0.02, 0.7)
    cv.add('#ffffff', fib * 0.8)
    cv.shape(union(lip, lip2), '#f2c420', bevel=0.004, gloss=0.5, shadow=0.2, outline=0.5)
    cv.shape(side_m, '#ffd030', bevel=0.006, gloss=0.5, shadow=0.3, outline=0.55)
    cv.over('#a87a08', lines([((vx + u / zN, vy - 0.30 / zN), (vx + u / zN, vy - 0.25 / zN)) for u in np.linspace(-0.11, 0.11, 6)], 0.006) * side_m)
    hang = lines([((vx + sg * 0.13 / z, vy - 0.30 / z), (vx + sg * 0.13 / z, vy - 0.46 / z)) for z in (1.6, 2.6, 4.0) for sg in (-1, 1)], 0.006)
    cv.over('#3a3e48', hang)
    return fin(cv, 'steel')


# ============================================================== people (wonder splashes)
def TRc(cx, cy, k, ang, ou=0.5, ov=0.48):
    """TR for a drawing made in a 0..1 frame centred on (ou, ov)."""
    T0 = TR(cx, cy, k, ang)

    def T(u, v):
        return T0(u - ou, v - ov)
    T.k = k
    T.ang = ang
    return T


def person(cv, x, base, s, d=1, cloth='#f4f0e6', skin='#e8b890', robe=None, cassock=None, arms=None, legs=None,
           expr='calm', hair='short', hairc='#3a2a1a', legc='#2a2a30', shoe='#1a1410', beard=None, beardc='#d8d4cc',
           hat=None, hatc='#2a2a30', sleeve=1.0, sh=0.3, blush=0.0, lean=0.0):
    """Standing person. robe = height (fraction of s above the feet) where a robe / surplice ends; cassock = colour
    of a garment showing below it down to the floor."""
    neck = (x + d * lean * s, base - s * 0.80)
    hip = (x, base - s * 0.45)
    hx, hy = neck[0] + d * s * 0.012, base - s * 0.885
    if arms is None:
        arms = ([(x + d * s * 0.05, base - s * 0.58), (x + d * s * 0.11, base - s * 0.62)],
                [(x + d * s * 0.09, base - s * 0.57), (x + d * s * 0.145, base - s * 0.63)])
    rb = None
    if robe is not None:
        if cassock:
            cv.shape(poly([(x - s * 0.15, base - s * 0.55), (x + s * 0.15, base - s * 0.55), (x + s * 0.18, base), (x - s * 0.18, base)]),
                     cassock, bevel=max(0.003, s * 0.03), gloss=0.2, shadow=sh, outline=0.5, ow=0.006)
        yb = base - s * robe
        rb = [(x - s * 0.15, base - s * 0.70), (x + s * 0.15, base - s * 0.70), (x + s * 0.24, yb), (x - s * 0.24, yb)]
        legs = (None, None)
    elif legs is None:
        dd = d if d else 1
        legs = ([(x - dd * s * 0.03, base - s * 0.23), (x - dd * s * 0.05, base)], [(x + dd * s * 0.04, base - s * 0.23), (x + dd * s * 0.07, base)])
    b = body(cv, neck, hip, s, d, arms=arms, legs=legs, cloth=cloth, skin=skin, legc=legc, shoe=shoe, robe=rb, sleeve=sleeve,
             head=(hx, hy), sh=sh)
    hd(cv, hx, hy, s * 0.078, skin, d=d, expr=expr, hair=hair, hairc=hairc, beard=beard, beardc=beardc, hat=hat, hatc=hatc, blush=blush)
    return b, (hx, hy)


def seated(cv, x, seat, floor, s, cloth, skin, arms, d=0, legc='#2a2a30', shoe='#141010', chair='#6a4a2c', **hk):
    """Person sitting on a chair, facing the viewer (d = 0) or turned (d = +-1)."""
    if chair:
        cv.shape(union(rect(x - s * 0.18, seat - s * 0.44, x - s * 0.15, seat), rect(x + s * 0.15, seat - s * 0.44, x + s * 0.18, seat),
                       rect(x - s * 0.18, seat - s * 0.44, x + s * 0.18, seat - s * 0.39)), chair, bevel=0.004, gloss=0.3, shadow=0.3, outline=0.5)
        cv.shape(union(rect(x - s * 0.19, seat - s * 0.01, x + s * 0.19, seat + s * 0.03), rect(x - s * 0.18, seat, x - s * 0.155, floor),
                       rect(x + s * 0.155, seat, x + s * 0.18, floor)), chair, bevel=0.004, gloss=0.3, shadow=0.3, outline=0.5)
    hip = (x, seat - s * 0.03)
    neck = (x + d * s * 0.03, seat - s * 0.40)
    hx, hy = neck[0] + d * s * 0.015, seat - s * 0.49
    legs = ([(x - s * 0.09, seat + s * 0.06), (x - s * 0.10, floor)], [(x + s * 0.09, seat + s * 0.06), (x + s * 0.11, floor)])
    b = body(cv, neck, hip, s, d, arms=arms, legs=legs, cloth=cloth, skin=skin, legc=legc, shoe=shoe, head=(hx, hy), sh=0.3)
    hd(cv, hx, hy, s * 0.08, skin, d=d, **hk)
    return b, (hx, hy)


def back_view(cv, x, y, s, hairc, cloth, skin=None):
    """A listener seen from behind: shoulders and the back of the head."""
    cv.shape(ellp(x, y + s * 0.30, s * 0.26, s * 0.20), cloth, bevel=max(0.003, s * 0.06), gloss=0.2, shadow=0.35, outline=0.5)
    if skin:
        cv.shape(rect(x - s * 0.05, y + s * 0.02, x + s * 0.05, y + s * 0.14), skin, bevel=0.003, shadow=0, outline=0.4)
    cv.shape(ell(x, y, s * 0.10, s * 0.115), hairc, bevel=max(0.003, s * 0.04), gloss=0.3, shadow=0.15, outline=0.5)


# ============================================================== WONDER 1 - Magnus Liber Organi
def lectern_book(cv, cx, top, s, rng, staves=2):
    """A Gothic lectern with a huge open choirbook: red staves, square notes, a gilded initial."""
    W, Hh = 0.40 * s, 0.30 * s
    wood = '#6a4026'
    ol = mw(0.012, 0.005)
    feet = poly([(cx - 0.26 * s, top + 0.90 * s), (cx - 0.06 * s, top + 0.76 * s), (cx + 0.06 * s, top + 0.76 * s), (cx + 0.26 * s, top + 0.90 * s),
                 (cx + 0.20 * s, top + 0.92 * s), (cx, top + 0.85 * s), (cx - 0.20 * s, top + 0.92 * s)])
    cv.shape(feet, wood, bevel=0.02 * s, gloss=0.3, shadow=0.5, outline=0.6, ow=ol)
    cv.shape(rect(cx - 0.042 * s, top + 0.36 * s, cx + 0.042 * s, top + 0.80 * s), agrad('#8a5a34', '#3a2010', 0), bevel=0.02 * s,
             gloss=0.35, shadow=0.4, outline=0.6, ow=ol)
    cv.shape(ells([(cx, top + 0.52 * s, 0.07 * s, 0.03 * s), (cx, top + 0.68 * s, 0.075 * s, 0.032 * s)]), '#7a4a2c', bevel=0.015 * s,
             gloss=0.4, shadow=0.3, outline=0.6, ow=ol)
    desk = poly([(cx - W * 1.08, top + Hh * 0.98), (cx + W * 1.08, top + Hh * 0.98), (cx + W * 0.90, top + Hh * 1.32), (cx - W * 0.90, top + Hh * 1.32)])
    cv.shape(desk, wood, bevel=0.015 * s, gloss=0.3, shadow=0.45, outline=0.6, ow=ol)
    arcade = union(*[lancet(x - 0.032 * s, x + 0.032 * s, top + Hh * 1.06, top + Hh * 1.27) for x in np.linspace(cx - W * 0.66, cx + W * 0.66, 5)])
    cv.mul(arcade * desk, 0.55)
    Lc = [(cx - W, top + 0.01 * s), (cx, top + 0.045 * s), (cx, top + Hh + 0.02 * s), (cx - W * 1.03, top + Hh)]
    Rc = [(cx, top + 0.045 * s), (cx + W, top + 0.01 * s), (cx + W * 1.03, top + Hh), (cx, top + Hh + 0.02 * s)]
    pm = union(page_mask(*Lc, lift=0.035 * s, sag=0.015 * s), page_mask(*Rc, lift=0.035 * s, sag=0.015 * s))
    cover = np.clip(blur(pm, 0.012 * s) * 2.4, 0, 1)
    cover = union(cover, shift(cover, 0.0, 0.02 * s))
    cv.shape(cover, '#5a1c12', bevel=0.012 * s, gloss=0.25, shadow=0.5, outline=0.6, ow=ol)
    cv.shape(ells([(cx - W * 1.04, top + 0.0, 0.025 * s, 0.025 * s), (cx + W * 1.04, top + 0.0, 0.025 * s, 0.025 * s),
                   (cx - W * 1.07, top + Hh + 0.02 * s, 0.025 * s, 0.025 * s), (cx + W * 1.07, top + Hh + 0.02 * s, 0.025 * s, 0.025 * s)]),
             '#e8b840', bevel=0.01 * s, gloss=0.8, shadow=0.25, outline=0.5, ow=ol)
    cv.shape(shift(pm, 0.0, 0.012 * s), '#d8c290', bevel=0.008 * s, gloss=0.05, shadow=0, outline=0.5, ow=ol)
    cv.shape(pm, vgrad('#fbf0d2', '#e6d2a6', top, top + Hh), bevel=0.03 * s, depth=0.6, gloss=0.08, shadow=0, outline=0.55, ow=ol)
    cv.mul(np.clip(1 - np.abs(XN - cx) / (0.07 * s), 0, 1) ** 1.6 * pm, 0.45)
    lw = mw(0.011, max(0.003, 0.009 * s))
    ini = dict(frame='#f0c040', inner='#2a46a8', flower='#f2d27a')
    music_page(cv, quad(*Lc), rng, staves=staves, lw=lw, nw=0.075, mu=0.09, mv=0.09, initial=True, n_notes=4 if staves == 2 else 6,
               ini_w=0.34, ini_cols=ini, gilt=True)
    music_page(cv, quad(*Rc), rng, staves=staves, lw=lw, nw=0.075, mu=0.09, mv=0.09, n_notes=5 if staves == 2 else 7)
    return pm


def pier(cv, x, y0, y1, w, col='#8a8278'):
    """Clustered Gothic pier: three shafts, the middle one forward."""
    cv.shape(rects([(x - w, y0, x - w * 0.34, y1), (x + w * 0.34, y0, x + w, y1)]), darken(col, 0.18), bevel=w * 0.3, gloss=0.25, shadow=0.45, outline=0.55)
    cv.shape(rect(x - w * 0.36, y0, x + w * 0.36, y1), col, bevel=w * 0.3, gloss=0.3, shadow=0.35, outline=0.55)


def hz_magnus_liber_organi():
    cv = Canvas(70721)
    rng = cv.rng
    if ICON:
        cv.fill(vgrad('#2a2630', '#121016'))
        n = noise(rng, 8, 3)
        cv.img = np.clip(cv.img * (0.85 + 0.3 * n[..., None]), 0, 1)
        wm = lancet(0.33, 0.67, 0.035, 0.64)
        cv.shape(sub(lancet(0.30, 0.70, 0.0, 0.66), wm), '#7a7068', bevel=0.015, gloss=0.2, shadow=0.4)
        glass(cv, wm, cell=0.05, seed=3, glow=0.9)
        cv.shape(rect(0.493, 0.25, 0.507, 0.64), '#7a7068', bevel=0.004, shadow=0.2, outline=0.4)
        for x in (0.07, 0.93):
            pier(cv, x, 0.0, 1.0, 0.055)
        cv.add('#ffe8c8', blur(poly([(0.35, 0.45), (0.65, 0.45), (0.86, 1.0), (0.20, 1.0)]), 0.03) * 0.12)
        cv.over(vgrad('#3a3430', '#1a1614', 0.90, 1.0), band(0.90, 1.01))
        lectern_book(cv, 0.5, 0.33, 0.92, rng, staves=2)
        cv.add('#ffd8a0', ell(0.5, 0.47, 0.4, 0.2, soft=20) * 0.08)
    else:
        _liber_splash(cv)
    return fin(cv, 'gold', 'gold')


def _liber_splash(cv):
    rng = cv.rng
    cv.fill(vgrad('#2a2630', '#100e14'))
    n = noise(rng, 10, 3)
    cv.img = np.clip(cv.img * (0.85 + 0.3 * n[..., None]), 0, 1)
    # vault ribs over the bays
    piers = [-0.24, 0.035, 0.34, 0.66, 0.965, 1.24]
    ribs = Z()
    for a, b in zip(piers[:-1], piers[1:]):
        m, w = (a + b) / 2, (b - a) / 2
        ribs = union(ribs, line(bez((a, 0.10), (a + w * 0.15, -0.06), (m, -0.10)), 0.014), line(bez((b, 0.10), (b - w * 0.15, -0.06), (m, -0.10)), 0.014))
    cv.shape(ribs, '#7a7068', bevel=0.006, gloss=0.2, shadow=0.4, outline=0.5)
    # tall lancet windows of coloured glass
    for i, x in enumerate([-0.10, 0.18, 0.50, 0.82, 1.10]):
        w = 0.10 if x == 0.5 else 0.075
        t0 = 0.03 if x == 0.5 else 0.09
        wm = lancet(x - w, x + w, t0, 0.60)
        cv.shape(sub(lancet(x - w - 0.022, x + w + 0.022, t0 - 0.03, 0.62), wm), '#6e665e', bevel=0.01, gloss=0.2, shadow=0.35)
        glass(cv, wm, cell=0.03, seed=i * 7 + 1, glow=0.8)
        cv.shape(rect(x - 0.005, t0 + 1.0 * w, x + 0.005, 0.60), '#6e665e', bevel=0.003, shadow=0.2, outline=0.4)
        cv.shape(ring(x, t0 + 0.85 * w, w * 0.45, w * 0.45, 0.008), '#6e665e', bevel=0.003, shadow=0.2, outline=0.4)
    for x in piers:
        pier(cv, x, -0.05, 0.84, 0.04)
        cv.shape(rect(x - 0.05, 0.10, x + 0.05, 0.13), '#9a9088', bevel=0.006, gloss=0.3, shadow=0.3, outline=0.5)
    # floor of worn stone slabs
    fl = band(0.80, 1.01)
    cv.over(vgrad('#4a423c', '#221e1a', 0.80, 1.0), fl)
    Zw = 1.0 / np.maximum(YN - 0.40, 0.02)
    Xw = (XN - 0.5) * Zw
    gu, gv = (Xw * 1.2) % 1.0, (Zw * 0.8) % 1.0
    cv.mul(fl * np.clip(1 - np.minimum(np.minimum(gu, 1 - gu), np.minimum(gv, 1 - gv)) / 0.04, 0, 1), 0.35)
    # coloured light falling from the windows
    for x, c in ((-0.10, '#6a80ff'), (0.18, '#ff6a5a'), (0.50, '#7a8aff'), (0.82, '#ffcc66')):
        cv.add(c, blur(poly([(x - 0.06, 0.50), (x + 0.06, 0.50), (x + 0.30, 1.02), (x + 0.06, 1.02)]), 0.035) * 0.13)
        cv.add(c, blur(ell(x + 0.18, 0.92, 0.14, 0.04), 0.02) * 0.18)
    # the choir: back row, lectern, front row
    surp, cas = '#f4f0e6', '#1c181c'
    skins = ['#f0c8a4', '#e0b08a', '#f4d0b0', '#d8a07a']
    back = [(0.205, 0.89, 0.50, 1, 'awe', 'bald', '#5a4232'), (0.795, 0.89, 0.50, -1, 'sleep', 'short', '#5a3a1a'),
            (-0.17, 0.90, 0.52, 1, 'sleep', 'short', '#3a2614'), (1.17, 0.90, 0.52, -1, 'awe', 'bald', '#4a3a2c')]
    for i, (x, b, s, d, ex, hr_, hc) in enumerate(back):
        person(cv, x, b, s, d, cloth=surp, skin=skins[i % 4], robe=0.30, cassock=cas, expr=ex, hair=hr_, hairc=hc, sh=0.3)
    cv.glow(ell(0.5, 0.48, 0.20, 0.08), '#ffd8a0', 0.08, 0.25)
    lectern_book(cv, 0.5, 0.40, 0.56, rng, staves=3)
    # candles either side of the book
    for x in (0.235, 0.765):
        cv.shape(rect(x - 0.008, 0.40, x + 0.008, 0.47), '#f2e8d0', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.5)
        K.flame(cv, x, 0.402, 0.03)
    front = [(0.07, 0.975, 0.62, 1, 'sleep', 'short', '#4a2c16'), (0.215, 0.99, 0.58, 1, 'awe', 'bald', '#5a4232'),
             (0.93, 0.975, 0.62, -1, 'sleep', 'bald', '#4a3a2c'), (-0.06, 0.96, 0.58, 1, 'awe', 'short', '#2a1a10'),
             (1.06, 0.96, 0.60, -1, 'sleep', 'short', '#6a4020')]
    for i, (x, b, s, d, ex, hr_, hc) in enumerate(front):
        person(cv, x, b, s, d, cloth=surp, skin=skins[(i + 1) % 4], robe=0.30, cassock=cas, expr=ex, hair=hr_, hairc=hc, sh=0.35)
    # the cantor pointing at the notes
    x, b, s = 0.80, 0.985, 0.64
    arms = ([(x - s * 0.04, b - s * 0.58), (x - s * 0.10, b - s * 0.62)], [(x - s * 0.15, b - s * 0.70), (0.668, 0.485)])
    person(cv, x, b, s, -1, cloth=surp, skin='#e8b892', robe=0.30, cassock=cas, expr='calm', hair='bald', hairc='#5a4a3c', arms=arms, sh=0.35)
    cv.shape(line([(0.668, 0.485), (0.655, 0.478)], 0.008), '#e8b892', bevel=0.002, shadow=0, outline=0.4)
    # two choirboys in front, looking up at the book
    for (x, d, hc) in ((0.355, 1, '#8a5a2a'), (0.645, -1, '#3a2414')):
        person(cv, x, 1.0, 0.40, d, cloth=surp, skin='#f4d0b0', robe=0.30, cassock='#a01c24', expr='awe', hair='short', hairc=hc, sh=0.35,
               blush=0.25)


# ============================================================== WONDER 2 - Teatro San Cassiano
def _cassiano_interior(cv, T, rng, andromeda=False, pit=True, ZS=2.4):
    """The horseshoe of candle-lit boxes facing a lit stage with a painted sea, in a local 0..1 frame mapped by T."""
    k = T.k
    vx, vy = 0.5, 0.47

    def P(X, Y, z):
        return T(vx + X / z, vy + Y / z)

    cv.fill(vgrad('#120a06', '#060302'))
    # ceiling, painted and dim
    cv.over('#2a1a0e', poly([P(-0.5, -0.42, 0.62), P(0.5, -0.42, 0.62), P(0.5, -0.42, ZS), P(-0.5, -0.42, ZS)]))
    # the stage beyond the proscenium: a painted sea at dawn
    ox0, oy0 = P(-0.40, -0.36, ZS)
    ox1, oy1 = P(0.40, 0.30, ZS)
    op = rect(ox0, oy0, ox1, oy1)
    sky_m = op * (YN < oy0 + (oy1 - oy0) * 0.45)
    cv.over(vgrad('#f8dca0', '#8ab8e0', oy0, oy0 + (oy1 - oy0) * 0.45), op)
    cv.over('#ffffff', ells([(ox0 + (ox1 - ox0) * f, oy0 + (oy1 - oy0) * g, (ox1 - ox0) * 0.12, (oy1 - oy0) * 0.05) for f, g in ((0.3, 0.15), (0.7, 0.22), (0.55, 0.1))]) * sky_m * 0.7)
    sea_y = oy0 + (oy1 - oy0) * 0.45
    cv.over(vgrad('#3a7ac0', '#123a70', sea_y, oy1), rect(ox0, sea_y, ox1, oy1) * op)
    wv = Z()
    for j in range(5):
        yy = sea_y + (oy1 - sea_y) * (0.15 + 0.18 * j)
        amp = (oy1 - oy0) * 0.025
        wv = union(wv, line([(ox0 + (ox1 - ox0) * t, yy - amp * abs(math.sin(t * 9 + j))) for t in np.linspace(0, 1, 40)], mw(0.008, max(0.002, 0.006 * k))))
    cv.over('#e8f4ff', wv * op * 0.8)
    for sg in (-1, 1):
        rx = ox0 if sg < 0 else ox1
        cl = poly([(rx, oy0 + (oy1 - oy0) * 0.2), (rx - sg * (ox1 - ox0) * 0.18, oy0 + (oy1 - oy0) * 0.45), (rx - sg * (ox1 - ox0) * 0.22, oy1),
                   (rx, oy1)]) * op
        cv.shape(cl, '#5a4a3a', bevel=mw(0.008, 0.004), gloss=0.2, shadow=0.3, outline=0.5, ow=mw(0.01, 0.004))
    if andromeda:
        ax, ab = ox1 - (ox1 - ox0) * 0.14, oy1 - (oy1 - oy0) * 0.30
        fs = (oy1 - oy0) * 0.42
        m, hand, (hx, hy), hr = fig(ax, ab, fs, -1, arm=(-30, -20), arm2=(-30, -20))
        cv.shape(union(m, ell(hx, hy, hr)), '#f6e8dc', bevel=0.002, gloss=0.3, shadow=0.2, outline=0.5, ow=0.003)
        cv.over('#5a3a1e', ell(hx + hr * 0.2, hy - hr * 0.2, hr * 0.9, hr * 0.8) * (YN < hy))
        cv.over('#3a3a40', line([(ax + fs * 0.08, ab - fs * 0.55), (ax + fs * 0.25, ab - fs * 0.62), (ax + fs * 0.3, ab - fs * 0.45)], 0.003))
    # stage lip and footlights
    lx0, ly0 = P(-0.40, 0.30, ZS)
    lx1, ly1 = P(0.40, 0.44, ZS)
    cv.shape(rect(lx0, ly0, lx1, ly1), '#5a3218', bevel=0, shadow=0, outline=0.4, ow=mw(0.01, 0.004))
    cv.glow(rect(lx0, ly0 - 0.004 * k, lx1, ly0 + 0.004 * k), '#ffc060', 0.03 * k, 0.9)
    cv.add('#ffe0a0', op * np.clip(1 - (oy1 - YN) / (0.12 * k), 0, 1) * 0.35)
    # gilded proscenium frame
    fx0, fy0 = P(-0.5, -0.42, ZS)
    fx1, fy1 = P(0.5, 0.44, ZS)
    pros = sub(rect(fx0, fy0, fx1, ly0), op)
    cv.shape(pros, agrad('#ffe39a', '#9a6418', 60), bevel=mw(0.012, 0.006 * k), gloss=0.5, shadow=0.4, outline=0.55, ow=mw(0.01, 0.004))
    # the five tiers of boxes on both sides
    zs = [0.62, 0.85, 1.15, 1.5, 1.95, ZS]
    tiers = [(-0.42 + i * 0.172, -0.42 + (i + 1) * 0.172) for i in range(5)]
    for side in (-1, 1):
        X = side * 0.5
        opn, bal, pil, rail, lights, heads = [], [], [], [], [], []
        for (Y0, Y1) in tiers:
            for z0, z1 in zip(zs[:-1], zs[1:]):
                dz = (z1 - z0) * 0.13
                opn.append([P(X, Y0 + 0.012, z0 + dz), P(X, Y0 + 0.012, z1 - dz), P(X, Y1 - 0.065, z1 - dz), P(X, Y1 - 0.065, z0 + dz)])
                bal.append([P(X, Y1 - 0.065, z0), P(X, Y1 - 0.065, z1), P(X, Y1, z1), P(X, Y1, z0)])
                pil.append([P(X, Y0, z0), P(X, Y0, z0 + dz), P(X, Y1, z0 + dz), P(X, Y1, z0)])
                rail.append((P(X, Y1 - 0.065, z0), P(X, Y1 - 0.065, z1)))
                zm = (z0 + z1) / 2
                lx, ly = P(X, Y0 + 0.05, z0 + dz * 0.5)
                lights.append((lx, ly, 0.008 / z0 * k, 0.008 / z0 * k))
                if rng.random() < 0.6:
                    hx_, hy_ = P(X, Y1 - 0.09, zm + (rng.random() - 0.5) * (z1 - z0) * 0.4)
                    heads.append((hx_, hy_, 0.022 / zm * k, 0.026 / zm * k))
        wall = poly([P(X, -0.42, 0.62), P(X, -0.42, ZS), P(X, 0.44, ZS), P(X, 0.44, 0.62)])
        cv.over('#4a2414', wall)
        om = polys(opn)
        cv.over('#3a1808', om)
        cv.add(vgrad('#ffb050', '#a85010', T(0, 0.1)[1], T(0, 0.9)[1]), om * 0.45)
        cv.over('#140804', ells(heads) * om)
        cv.add('#ffc060', np.clip(ells(heads) - shift(ells(heads), -side * 0.004 * k, 0.003 * k), 0, 1) * 0.6)
        cv.shape(polys(bal), '#8a1c18', bevel=mw(0.005, 0.003), gloss=0.35, shadow=0, outline=0.45, ow=mw(0.006, 0.003))
        cv.shape(polys(pil), '#e0b048', bevel=mw(0.004, 0.002), gloss=0.55, shadow=0, outline=0.35, ow=mw(0.005, 0.002))
        cv.over('#f6cc58', lines(rail, mw(0.012, max(0.0018, 0.005 * k))))
        lm = ells(lights)
        cv.glow(lm, '#ffb040', 0.025 * k, 0.9)
        cv.add('#fff0c0', lm)
        cv.add('#ffcc80', wall * np.clip(1 - np.abs(XN - T(0.5, 0)[0]) / (0.45 * k), 0, 1) * 0.12)
    # chandeliers and the pit
    for z in (1.3, 2.1):
        cx_, cy_ = P(0.0, -0.26, z)
        cv.over('#4a3a20', line([P(0.0, -0.42, z), (cx_, cy_)], mw(0.006, max(0.0015, 0.003 * k))))
        cv.glow(ell(cx_, cy_, 0.02 / z * k), '#ffc060', 0.05 * k / z, 0.9)
        cv.add('#fff4d0', ells([(cx_ + 0.045 / z * k * math.cos(t), cy_ + 0.01 / z * k * math.sin(t), 0.008 / z * k, 0.008 / z * k) for t in np.linspace(0, 6.28, 7)]))
    fl = poly([P(-0.5, 0.44, 0.62), P(0.5, 0.44, 0.62), P(0.5, 0.44, ZS), P(-0.5, 0.44, ZS)])
    cv.over(vgrad('#2a1408', '#5a3418', T(0, 0.6)[1], T(0, 1.0)[1]), fl)
    if pit:
        hs = []
        for z in np.linspace(1.55, ZS - 0.15, 3):
            for X in np.linspace(-0.40, 0.40, 8):
                if rng.random() < 0.85:
                    x_, y_ = P(X + (rng.random() - 0.5) * 0.06, 0.36, z)
                    hs.append((x_, y_, 0.03 / z * k, 0.034 / z * k))
        hm = ells(hs)
        cv.over('#0a0604', hm)
        cv.add('#ffb860', np.clip(hm - shift(hm, 0, 0.004 * k), 0, 1) * 0.5)


def masker(cv, x, base, s, d, cloak, lantern=False, hatc='#141018'):
    """A carnival-goer in a cloak and tricorn with a white bauta mask; optionally carrying a lantern."""
    m, hand, (hx, hy), hr = fig(x, base, s, d, arm=(70, 100) if lantern else 15, arm2=10, stride=0.10)
    cv.shape(m, darken(cloak, 0.45), bevel=0.003, gloss=0.2, shadow=0.35, outline=0.55, ow=0.004)
    cape = poly([(hx - s * 0.13, hy + hr * 1.3), (hx + s * 0.13, hy + hr * 1.3), (x + s * 0.20, base - s * 0.18), (x - s * 0.20, base - s * 0.18)])
    cv.shape(cape, cloak, bevel=0.004, gloss=0.3, shadow=0.2, outline=0.55, ow=0.004)
    cv.shape(ell(hx, hy, hr), hatc, bevel=0.003, shadow=0, outline=0.5, ow=0.004)
    cv.shape(poly([(hx + d * hr * 0.05, hy - hr * 0.6), (hx + d * hr * 1.05, hy - hr * 0.2), (hx + d * hr * 1.15, hy + hr * 0.55),
                   (hx + d * hr * 0.9, hy + hr * 1.25), (hx + d * hr * 0.1, hy + hr * 1.0)]), '#f6f2ea', bevel=0.003, gloss=0.5, shadow=0, outline=0.5, ow=0.004)
    cv.over('#141014', ell(hx + d * hr * 0.7, hy - hr * 0.05, hr * 0.14, hr * 0.1))
    cv.shape(poly([(hx - hr * 2.0, hy - hr * 0.5), (hx, hy - hr * 1.7), (hx + hr * 2.0, hy - hr * 0.5), (hx, hy - hr * 0.9)]), hatc, bevel=0.003,
             gloss=0.3, shadow=0, outline=0.5, ow=0.004)
    if lantern and hand is not None:
        lx, ly = hand[0], hand[1] + s * 0.06
        cv.over('#2a2018', line([hand, (lx, ly)], 0.002))
        cv.glow(ell(lx, ly + s * 0.03, s * 0.03), '#ffb040', s * 0.25, 0.9)
        cv.shape(rrect(lx - s * 0.025, ly, lx + s * 0.025, ly + s * 0.07, s * 0.01), '#ffd070', bevel=0.003, gloss=0.6, shadow=0, outline=0.5, ow=0.003)


def facade_windows(cv, x0, x1, rows, w, h, col='#ffb050', lit=0.7, rng=None, gothic=True):
    for (yt, n) in rows:
        for x in np.linspace(x0, x1, n):
            wm = lancet(x - w / 2, x + w / 2, yt, yt + h) if gothic else rect(x - w / 2, yt, x + w / 2, yt + h)
            on = (rng.random() < lit) if rng is not None else True
            cv.shape(wm, '#120a08', bevel=0.003, depth=-0.6, shadow=0, outline=0.5, ow=0.004)
            if on:
                cv.over(vgrad(col, darken(col, 0.4), yt, yt + h), wm * 0.9)
                cv.glow(wm, col, 0.02, 0.4)


def hz_teatro_san_cassiano():
    cv = Canvas(70722)
    rng = cv.rng
    if ICON:
        _cassiano_interior(cv, TR(0.0, 0.0, 1.0, 0.0), rng)
        return fin(cv, 'gold', 'gold')
    # Carnival night in Venice, 1637
    cv.fill(vgrad('#03061a', '#1c2456', 0.0, 0.62))
    K.stars(cv, 40, region=lambda x, y: y < 0.3)
    cv.glow(ell(0.66, 0.055, 0.03), '#c8d8ff', 0.06, 0.5)
    cv.add('#fff6e0', ell(0.66, 0.055, 0.03, soft=1.5))
    # the rio between the palazzo and the theatre, with a far house
    cv.shape(rect(0.0, 0.22, 0.26, 0.70), '#3a2c34', bevel=0.004, shadow=0.2, outline=0.4)
    facade_windows(cv, 0.05, 0.21, [(0.30, 3), (0.45, 3)], 0.035, 0.08, lit=0.6, rng=rng)
    # left palazzo
    lp = rect(XMIN - 0.05, 0.05, 0.02, 0.74)
    cv.shape(lp, vgrad('#8a5848', '#4a2c26', 0.05, 0.74), bevel=0.01, gloss=0.2, shadow=0.4)
    facade_windows(cv, -0.20, -0.04, [(0.12, 3), (0.32, 3), (0.50, 3)], 0.05, 0.12, rng=rng)
    cv.shape(rect(-0.22, 0.44, -0.02, 0.46), '#c8b8a0', bevel=0.004, shadow=0.3, outline=0.4)
    # right palazzo
    rp_ = rect(0.80, 0.09, XMAX + 0.05, 0.74)
    cv.shape(rp_, vgrad('#6a5a70', '#2e2634', 0.09, 0.74), bevel=0.01, gloss=0.2, shadow=0.4)
    facade_windows(cv, 0.88, 1.18, [(0.15, 4), (0.34, 4), (0.52, 4)], 0.045, 0.11, rng=rng)
    # the theatre
    th = rect(0.25, 0.14, 0.80, 0.70)
    cv.shape(th, vgrad('#c8b494', '#7a6850', 0.14, 0.70), bevel=0.01, gloss=0.2, shadow=0.45)
    cv.shape(rect(0.23, 0.12, 0.82, 0.16), '#e0d0b0', bevel=0.006, gloss=0.3, shadow=0.35, outline=0.5)
    cv.shape(rects([(x - 0.012, 0.16, x + 0.012, 0.70) for x in (0.29, 0.40, 0.64, 0.76)]), '#d8c8a8', bevel=0.005, gloss=0.3, shadow=0.3, outline=0.45)
    facade_windows(cv, 0.345, 0.70, [(0.19, 4)], 0.04, 0.09, gothic=False, lit=0.9, rng=rng)
    door = union(rect(0.43, 0.38, 0.61, 0.665), ell(0.52, 0.38, 0.09, 0.07))
    sub_cv = Canvas(70799)
    _cassiano_interior(sub_cv, TR(0.355, 0.25, 0.33, 0.0), np.random.default_rng(5), andromeda=True, pit=False)
    cv.over(sub_cv.img, door)
    cv.glow(door, '#ffb050', 0.05, 0.5)
    cv.shape(sub(union(rect(0.415, 0.37, 0.625, 0.665), ell(0.52, 0.37, 0.105, 0.085)), door), '#e8d8b8', bevel=0.006, gloss=0.3, shadow=0.3, outline=0.5)
    for sg in (-1, 1):
        lf = poly([(0.52 + sg * 0.105, 0.36), (0.52 + sg * 0.15, 0.33), (0.52 + sg * 0.15, 0.69), (0.52 + sg * 0.105, 0.665)])
        cv.shape(lf, '#4a2a16', bevel=0.005, gloss=0.3, shadow=0.35, outline=0.55)
    for x in (0.355, 0.685):
        cv.shape(rect(x - 0.005, 0.40, x + 0.005, 0.44), '#2a2018', bevel=0, shadow=0, outline=0.3)
        cv.glow(ell(x, 0.45, 0.012), '#ffa030', 0.06, 0.9)
        cv.shape(rrect(x - 0.012, 0.44, x + 0.012, 0.475, 0.004), '#ffd070', bevel=0.003, gloss=0.6, shadow=0.2, outline=0.5)
    # quay
    cv.shape(band(0.665, 0.755), vgrad('#6a5a4c', '#3a3028', 0.665, 0.755), bevel=0.004, shadow=0.3, outline=0.45)
    cv.add('#ffb050', poly([(0.43, 0.665), (0.61, 0.665), (0.76, 0.755), (0.28, 0.755)], soft=10) * 0.4)
    # the rio water under the bridge and the bridge itself
    cv.over(vgrad('#14203a', '#0a1020', 0.66, 0.76), rect(0.02, 0.665, 0.25, 0.755))
    deck = bez((-0.06, 0.70), (0.13, 0.52), (0.32, 0.70), 30)
    br = sub(poly(deck + [(0.32, 0.76), (-0.06, 0.76)]), ell(0.135, 0.765, 0.105, 0.085) * band(-1, 0.76))
    cv.shape(br, vgrad('#d8ccb4', '#8a7c68', 0.6, 0.76), bevel=0.008, gloss=0.25, shadow=0.45, outline=0.55)
    cv.shape(line(bez((-0.06, 0.69), (0.13, 0.51), (0.32, 0.69), 30), 0.01), '#efe4cc', bevel=0.003, gloss=0.4, shadow=0.2, outline=0.4)
    # the canal
    cv.over(vgrad('#101c34', '#04080e', 0.755, 1.0), band(0.755, 1.01))
    rip = np.clip((np.sin(YN * 260 + noise(rng, 12, 2) * 9) - 0.6) * 3, 0, 1) * band(0.76, 1.01)
    refl = np.zeros((H, W), np.float32)
    for (x, c) in ((0.52, 1.0), (0.355, 0.7), (0.685, 0.7), (-0.12, 0.5), (0.98, 0.5), (1.08, 0.5)):
        refl += np.clip(1 - np.abs(XN - x) / 0.035, 0, 1) * c
    cv.add('#ffb050', rip * np.clip(refl, 0, 1) * 0.8)
    cv.add('#8aa0d0', rip * 0.08)
    # a gondola with its lantern
    gx, gy = 1.02, 0.88
    hull = poly(bez((gx - 0.20, gy - 0.05), (gx, gy + 0.06), (gx + 0.20, gy - 0.07), 24) + bez((gx + 0.17, gy - 0.05), (gx, gy + 0.02), (gx - 0.17, gy - 0.035), 24))
    cv.add('#ffb050', blur(ell(gx - 0.14, gy + 0.02, 0.05, 0.012), 0.01) * 0.5)
    cv.shape(hull, '#1a1a24', bevel=0.006, gloss=0.6, shadow=0.2, outline=0.5)
    cv.add('#ffc870', np.clip(hull - shift(hull, 0.0, 0.006), 0, 1) * 0.9)
    cv.over('#8a2a20', hull * band(-1, gy - 0.045) * 0.6)
    cv.shape(poly([(gx - 0.21, gy - 0.07), (gx - 0.19, gy - 0.05), (gx - 0.215, gy - 0.03)]), '#d8dce2', bevel=0.002, gloss=0.8, shadow=0, outline=0.4)
    masker(cv, gx + 0.10, gy - 0.05, 0.17, -1, '#141018')
    cv.over('#3a2a1a', line([(gx + 0.06, gy - 0.20), (gx + 0.0, gy + 0.03)], 0.004))
    cv.glow(ell(gx - 0.14, gy - 0.11, 0.008), '#ffb040', 0.05, 0.9)
    cv.shape(rrect(gx - 0.15, gy - 0.12, gx - 0.13, gy - 0.095, 0.004), '#ffd070', bevel=0.002, gloss=0.6, shadow=0, outline=0.4)
    # masked crowds
    for (x, b, s, d, c, ln) in ((0.04, 0.635, 0.15, 1, '#141018', False), (0.10, 0.595, 0.15, 1, '#8a1420', True), (0.19, 0.615, 0.15, 1, '#4a2060', False),
                                (0.47, 0.70, 0.13, 1, '#141018', False), (0.57, 0.70, 0.13, -1, '#b08a30', False),
                                (-0.16, 0.74, 0.20, 1, '#20305a', True), (-0.05, 0.745, 0.20, 1, '#141018', False),
                                (0.30, 0.745, 0.19, 1, '#8a1420', True), (0.37, 0.75, 0.20, 1, '#141018', False),
                                (0.68, 0.745, 0.19, -1, '#4a2060', True), (0.75, 0.75, 0.20, -1, '#141018', False),
                                (0.86, 0.745, 0.19, -1, '#b08a30', False), (0.94, 0.75, 0.20, -1, '#8a1420', True),
                                (1.18, 0.745, 0.20, -1, '#141018', True)):
        masker(cv, x, b, s, d, c, lantern=ln)
    return fin(cv, 'gold', 'gold')


# ============================================================== WONDER 3 - Preservation Hall
def peeling_wall(cv, top, bottom, base='#9a7650', y0=0.0, y1=1.0, rng=None):
    m = band(y0, y1)
    cv.over(vgrad(top, bottom, y0, y1), m)
    n = noise(rng, 10, 4)
    pat = np.clip((n - 0.60) * 7, 0, 1) * m
    cv.over('#8a4a34', pat * 0.85)
    cv.mul(lines([((XMIN, y), (XMAX, y)) for y in np.arange(y0, y1, 0.035)], 0.004) * pat, 0.5)
    cv.add('#f0dcb4', np.clip(pat - shift(pat, 0.004, 0.006), 0, 1) * 0.5)
    g = noise(rng, 4, 3)
    cv.mul(m * np.clip((g - 0.4) * 1.5, 0, 1), 0.25)


def hz_preservation_hall():
    cv = Canvas(70723)
    rng = cv.rng
    if ICON:
        peeling_wall(cv, '#9a7a54', '#5a4430', rng=rng)
        d = np.sqrt((XN - 0.17) ** 2 + (YN - 0.36) ** 2)
        cv.add('#ffc860', np.clip(1 - d / 0.8, 0, 1) ** 2 * 0.55)
        # the old door with its casing and the faded sign above
        cv.shape(rect(0.25, 0.20, 0.66, 0.93), '#3a2416', bevel=0.012, gloss=0.2, shadow=0.5)
        dm = rect(0.28, 0.23, 0.63, 0.93)
        cv.shape(dm, vgrad('#8a6a48', '#5a4028', 0.23, 0.93), bevel=0.008, gloss=0.15, shadow=0, outline=0.5)
        cv.mul(lines([((x, 0.23), (x, 0.93)) for x in np.arange(0.305, 0.63, 0.035)], 0.005) * dm, 0.4)
        cv.mul(rect(0.452, 0.23, 0.458, 0.93), 0.7)
        fade = np.clip((noise(rng, 14, 3) - 0.45) * 2, 0, 1)
        cv.add('#d8c8a8', dm * fade * 0.18)
        for (a, b) in ((0.30, 0.44), (0.47, 0.61)):
            cv.shape(rect(a, 0.30, b, 0.52), '#7a5a3a', bevel=0.008, depth=-0.7, gloss=0.1, shadow=0, outline=0.45)
            cv.shape(rect(a, 0.60, b, 0.86), '#7a5a3a', bevel=0.008, depth=-0.7, gloss=0.1, shadow=0, outline=0.45)
        cv.shape(rects([(0.28, 0.33, 0.33, 0.35), (0.28, 0.76, 0.33, 0.78)]), '#2a2420', bevel=0.003, gloss=0.4, shadow=0.2, outline=0.4)
        cv.shape(ell(0.44, 0.58, 0.012), '#c89a40', bevel=0.004, gloss=0.8, shadow=0.3, outline=0.5)
        sg_ = rrect(0.27, 0.09, 0.64, 0.185, 0.008)
        cv.shape(sg_, '#d8c8a0', bevel=0.008, gloss=0.15, shadow=0.45, outline=0.55)
        cv.over('#6a4a2a', sub(sg_, rrect(0.285, 0.10, 0.625, 0.175, 0.006)) * 0.8)
        smud = np.clip((noise(rng, 30, 2) - 0.55) * 4, 0, 1) * rect(0.31, 0.12, 0.60, 0.155, soft=3)
        cv.over('#8a6a4a', smud * 0.35)
        cv.add('#ffffff', sg_ * np.clip((noise(rng, 20, 2) - 0.6) * 3, 0, 1) * 0.2)
        # gas lantern on its bracket
        cv.shape(line([(0.06, 0.30), (0.17, 0.30), (0.17, 0.33)], 0.012), '#1a1612', bevel=0.003, shadow=0.3, outline=0.4)
        cv.glow(ell(0.17, 0.39, 0.04), '#ffd060', 0.08, 0.9)
        cv.shape(poly([(0.14, 0.34), (0.20, 0.34), (0.215, 0.38), (0.195, 0.45), (0.145, 0.45), (0.125, 0.38)]), '#ffe080', bevel=0.008, gloss=0.6,
                 shadow=0.3, outline=0.6)
        cv.over('#1a1612', union(line([(0.17, 0.34), (0.17, 0.45)], 0.006), rect(0.13, 0.325, 0.21, 0.345), rect(0.14, 0.45, 0.20, 0.465)))
        # an old brass horn hanging on a nail
        cv.shape(ell(0.80, 0.30, 0.008), '#3a3028', bevel=0.003, gloss=0.5, shadow=0.3, outline=0.5)
        cv.over('#2a2018', line([(0.80, 0.30), (0.77, 0.37), (0.80, 0.39)], 0.006))
        cv.over('#2a2018', line([(0.80, 0.30), (0.835, 0.37)], 0.006))
        cornet(cv, TRc(0.80, 0.58, 0.50, -90), brass='#d8a840')
        cv.mul(np.clip((noise(rng, 40, 2) - 0.55) * 3, 0, 1) * rect(0.68, 0.36, 0.93, 0.80), 0.12)
        # sidewalk
        cv.shape(band(0.93, 1.01), '#8a847a', bevel=0.004, shadow=0.3, outline=0.4)
        return fin(cv, 'gold', 'gold')
    _hall_room(cv)
    return fin(cv, 'gold', 'gold')


def _hall_room(cv):
    rng = cv.rng
    peeling_wall(cv, '#a07c56', '#6a5034', y0=0.0, y1=0.78, rng=rng)
    # old faded pictures on the wall
    for (x, y, w, h) in ((-0.15, 0.14, 0.10, 0.12), (0.08, 0.10, 0.08, 0.10), (0.90, 0.12, 0.09, 0.11), (1.12, 0.18, 0.08, 0.10), (0.62, 0.08, 0.07, 0.08)):
        cv.shape(rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2), '#2a1c12', bevel=0.006, gloss=0.3, shadow=0.45, outline=0.5)
        inner = rect(x - w / 2 + 0.01, y - h / 2 + 0.01, x + w / 2 - 0.01, y + h / 2 - 0.01)
        cv.over('#b8a07a', inner)
        cv.over('#6a5038', blur(ell(x, y + h * 0.15, w * 0.18, h * 0.3), 0.01) * inner * 0.7)
    # floor
    fl = band(0.78, 1.01)
    cv.over(vgrad('#6a4428', '#2a1a10', 0.78, 1.0), fl)
    cv.mul(lines([((x, 0.78), (0.5 + (x - 0.5) * 2.2, 1.02)) for x in np.arange(-0.6, 1.6, 0.06)], 0.004) * fl, 0.4)
    # the one hanging lamp
    cv.over('#1a1410', line([(0.5, -0.02), (0.5, 0.08)], 0.004))
    cv.add('#ffd890', blur(poly([(0.47, 0.11), (0.53, 0.11), (1.0, 0.95), (0.0, 0.95)]), 0.06) * 0.10)
    d = np.sqrt((XN - 0.5) ** 2 + (YN - 0.12) ** 2)
    cv.add('#ffcc70', np.clip(1 - d / 0.9, 0, 1) ** 2 * 0.35)
    cv.shape(poly([(0.48, 0.075), (0.52, 0.075), (0.545, 0.11), (0.455, 0.11)]), '#3a4a3a', bevel=0.004, gloss=0.4, shadow=0.2, outline=0.5)
    cv.glow(ell(0.5, 0.115, 0.012), '#fff0b0', 0.04, 1.0)
    cv.add('#fffbe8', ell(0.5, 0.115, 0.012))
    floor_y = 0.80
    seat = 0.665
    S = 0.48
    shirt = ['#f2eee6', '#d8d0c4', '#c8d4e0', '#f2eee6', '#e6dccc', '#d4c8b8']
    skins = ['#6a4430', '#8a5a3c', '#5a3a28', '#c8946c', '#7a4c34', '#4e3224']
    # piano and the pianist
    cv.shape(rect(-0.02, 0.40, 0.17, 0.78), '#3a2214', bevel=0.012, gloss=0.35, shadow=0.5)
    cv.shape(rect(-0.03, 0.39, 0.18, 0.42), '#4a2c1a', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.5)
    cv.shape(rect(-0.02, 0.56, 0.17, 0.60), '#4a2c1a', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.5)
    cv.over('#f2eee4', rect(-0.01, 0.56, 0.16, 0.575))
    cv.over('#141010', rects([(x, 0.56, x + 0.008, 0.568) for x in np.arange(0.0, 0.16, 0.022)]))
    cv.shape(rect(0.18, 0.66, 0.26, 0.68), '#3a2214', bevel=0.004, shadow=0.3, outline=0.5)
    cv.shape(rects([(0.19, 0.68, 0.20, floor_y), (0.24, 0.68, 0.25, floor_y)]), '#3a2214', bevel=0.002, shadow=0.2, outline=0.4)
    b = body(cv, (0.205, 0.445), (0.22, 0.655), S, -1, arms=([(0.17, 0.53), (0.13, 0.565)], [(0.165, 0.54), (0.12, 0.57)]),
             legs=([(0.14, 0.66), (0.15, floor_y)], [(0.135, 0.665), (0.14, floor_y)]), cloth=shirt[0], skin=skins[0], legc='#2a2a30',
             shoe='#141010', head=(0.198, 0.40), sh=0.3)
    hd(cv, 0.198, 0.395, S * 0.08, skins[0], d=-1, expr='bliss', hair='short', hairc='#e8e8e4')
    # drums
    seated(cv, 0.355, seat, floor_y, S, shirt[1], skins[1], arms=([(0.31, 0.57), (0.29, 0.60)], [(0.40, 0.57), (0.43, 0.56)]), d=0,
           expr='grin', hair='short', hairc='#d8d8d4')
    cv.shape(line([(0.29, 0.60), (0.26, 0.58)], 0.005), '#e8d8b0', bevel=0, shadow=0, outline=0.4)
    cv.shape(line([(0.43, 0.56), (0.47, 0.50)], 0.005), '#e8d8b0', bevel=0, shadow=0, outline=0.4)
    cv.shape(line([(0.47, 0.50), (0.47, floor_y)], 0.004), '#9aa0a8', bevel=0, shadow=0.2, outline=0.4)
    cv.shape(ellp(0.47, 0.495, 0.05, 0.012, -8), '#e8b840', bevel=0.004, gloss=0.8, shadow=0.2, outline=0.5)
    cv.shape(union(rect(0.235, 0.60, 0.30, 0.64), ell(0.2675, 0.60, 0.0325, 0.01)), '#c8ccd2', bevel=0.004, gloss=0.6, shadow=0.3, outline=0.5)
    cv.over('#f4f0e6', ell(0.2675, 0.60, 0.028, 0.008))
    cv.shape(ell(0.355, 0.715, 0.075), '#a01c20', bevel=0.012, gloss=0.4, shadow=0.45, outline=0.6)
    cv.shape(ell(0.355, 0.715, 0.062), '#ece4d0', bevel=0.01, depth=-0.6, gloss=0.2, shadow=0, outline=0.4)
    # banjo
    seated(cv, 0.50, seat + 0.005, floor_y, S, shirt[2], skins[2], arms=([(0.45, 0.58), (0.44, 0.555)], [(0.53, 0.60), (0.515, 0.63)]),
           d=0, expr='calm', hair='short', hairc='#9a9a96', beard='short', beardc='#e8e8e4')
    cv.shape(line([(0.50, 0.63), (0.40, 0.50)], 0.012), '#5a3418', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.5)
    cv.shape(ell(0.51, 0.635, 0.048), '#c8ccd2', bevel=0.008, gloss=0.7, shadow=0.35, outline=0.55)
    cv.shape(ell(0.51, 0.635, 0.04), '#f2ede0', bevel=0.006, gloss=0.3, shadow=0, outline=0.3)
    cv.shape(ell(0.53, 0.62, 0.012), skins[2], bevel=0.004, gloss=0.3, shadow=0.2, outline=0.4)
    cv.shape(ell(0.43, 0.545, 0.012), skins[2], bevel=0.004, gloss=0.3, shadow=0.2, outline=0.4)
    # trumpet
    x = 0.79
    seated(cv, x, seat, floor_y, S, shirt[3], skins[3], arms=([(x - 0.05, 0.56), (x - 0.01, 0.49)], [(x + 0.03, 0.56), (x + 0.04, 0.50)]),
           d=0, expr='calm', hair='short', hairc='#f0f0ec')
    cornet(cv, TRc(x + 0.06, 0.51, 0.20, -28), brass='#f0c050')
    # clarinet
    x = 0.93
    seated(cv, x, seat, floor_y, S, shirt[4], skins[4], arms=([(x - 0.045, 0.55), (x - 0.008, 0.50)], [(x + 0.04, 0.57), (x + 0.01, 0.56)]),
           d=0, expr='calm', hair='short', hairc='#d8d8d0')
    cv.shape(line([(x, 0.44), (x + 0.012, 0.60)], 0.012), '#141214', bevel=0.004, gloss=0.6, shadow=0.3, outline=0.5)
    cv.shape(poly([(x + 0.004, 0.595), (x + 0.02, 0.595), (x + 0.03, 0.635), (x - 0.006, 0.635)]), '#141214', bevel=0.004, gloss=0.6, shadow=0.2, outline=0.5)
    cv.add('#e8ecf0', ells([(x + 0.002 + 0.0075 * t, 0.47 + 0.11 * t, 0.003, 0.003) for t in np.linspace(0, 1, 6)]) * 0.9)
    # trombone, standing in front
    x, base, s = 0.645, 0.86, 0.60
    person(cv, x, base, s, 0, cloth=shirt[5], skin=skins[5], legc='#30303a', shoe='#141010', expr='calm', hair='short', hairc='#e0e0dc',
           arms=([(x - 0.04, base - s * 0.55), (x + 0.0, base - s * 0.66)], [(x + 0.06, base - s * 0.55), (x + 0.12, base - s * 0.56)]),
           legs=([(x - 0.03, base - s * 0.22), (x - 0.04, base)], [(x + 0.03, base - s * 0.22), (x + 0.045, base)]))
    mx, my = x, base - s * 0.82
    slide = union(line([(mx, my), (mx + 0.17, my + 0.25)], 0.008), line([(mx + 0.02, my - 0.006), (mx + 0.19, my + 0.244)], 0.008),
                  line([(mx + 0.17, my + 0.25), (mx + 0.19, my + 0.244)], 0.01))
    cv.shape(slide, '#f0c450', bevel=0.003, gloss=0.8, shadow=0.3, outline=0.55)
    cv.shape(line([(mx - 0.01, my + 0.01), (mx - 0.05, my + 0.07), (mx - 0.02, my + 0.10)], 0.012), '#f0c450', bevel=0.004, gloss=0.8, shadow=0.3, outline=0.55)
    bell = ellp(mx + 0.085, my + 0.05, 0.045, 0.02, -55)
    cv.shape(union(poly([(mx + 0.01, my + 0.0), (mx + 0.065, my + 0.02), (mx + 0.10, my + 0.08), (mx + 0.02, my + 0.03)]), bell), '#f0c450', bevel=0.006,
             gloss=0.8, shadow=0.3, outline=0.55)
    cv.over('#5a3a10', ellp(mx + 0.088, my + 0.055, 0.03, 0.012, -55))
    # listeners: standing at the back, on benches and on the floor in front
    for (x, s, d, c, sk_, hc) in ((-0.20, 0.62, 1, '#4a5a6a', '#e0b090', '#6a4a2a'), (-0.09, 0.60, 1, '#8a3a2a', '#7a4c34', '#1a1210'),
                                  (1.09, 0.60, -1, '#3a4a3a', '#f0c8a0', '#c8a060'), (1.20, 0.62, -1, '#6a5a8a', '#5a3a28', '#141010')):
        person(cv, x, 0.86, s, d, cloth=c, skin=sk_, legc='#2a2a34', expr='happy', hair='short', hairc=hc,
               arms=([(x + d * 0.03, 0.86 - s * 0.52), (x + d * 0.01, 0.86 - s * 0.42)], [(x + d * 0.04, 0.86 - s * 0.52), (x + d * 0.03, 0.86 - s * 0.42)]))
    cv.shape(rect(XMIN - 0.1, 0.885, XMAX + 0.1, 0.905), '#5a3a20', bevel=0.004, gloss=0.3, shadow=0.4, outline=0.5)
    cols = ['#4a5a7a', '#8a4a3a', '#3a5a4a', '#c8b89a', '#6a4a7a', '#2a2a34', '#9a7a4a']
    hairs = ['#141010', '#5a3a1a', '#c8a060', '#2a1a10', '#8a8a8a', '#3a2414']
    for i, x in enumerate(np.arange(-0.20, 1.25, 0.10)):
        back_view(cv, x + (rng.random() - 0.5) * 0.02, 0.80, 0.30, hairs[i % 6], cols[i % 7], skin=['#e0b090', '#7a4c34', '#c8946c'][i % 3])
    for i, x in enumerate(np.arange(-0.25, 1.30, 0.13)):
        back_view(cv, x + 0.05 + (rng.random() - 0.5) * 0.03, 0.93, 0.36, hairs[(i + 3) % 6], cols[(i + 2) % 7], skin=['#c8946c', '#e0b090', '#6a4430'][i % 3])


# ============================================================== WONDER 4 - Sun Studio
def brick_quad(cv, Q, col, rows=16, mortar='#d8c8b0', shade=1.0):
    m = polys([[Q(0, 0), Q(1, 0), Q(1, 1), Q(0, 1)]])
    rng = cv.rng
    cv.shape(m, C(col) * shade, bevel=0.004, gloss=0.1, shadow=0.35, outline=0.5)
    for i in range(rows):
        t0 = i / rows
        f = 0.85 + 0.3 * rng.random()
        cv.over(np.clip(C(col) * shade * f, 0, 1), polys([[Q(0, t0), Q(1, t0), Q(1, t0 + 1.0 / rows), Q(0, t0 + 1.0 / rows)]]) * m * 0.35)
    cv.over(mortar, lines([(Q(0, i / rows), Q(1, i / rows)) for i in range(1, rows)], mw(0.004, 0.0018)) * m * 0.6)
    return m


def hz_sun_studio():
    cv = Canvas(70724)
    rng = cv.rng
    if ICON:
        K.sky(cv, 'day', horizon=0.84, clouds=0.25)
        cv.over(vgrad('#c8c4bc', '#8a8680', 0.83, 1.0), band(0.83, 1.01))
        cv.over('#6a6660', band(0.83, 0.845))
        Lq = quad((0.07, 0.40), (0.50, 0.33), (0.50, 0.87), (0.07, 0.83))
        Rq = quad((0.50, 0.33), (0.93, 0.40), (0.93, 0.83), (0.50, 0.87))
        brick_quad(cv, Lq, '#b8482e', rows=14)
        brick_quad(cv, Rq, '#b8482e', rows=14, shade=0.78)
        cv.shape(polys([[Lq(0, 0), Lq(1, 0), Lq(1, 0.06), Lq(0, 0.06)], [Rq(0, 0), Rq(1, 0), Rq(1, 0.06), Rq(0, 0.06)]]), '#efe6d2', bevel=0.006,
                 gloss=0.3, shadow=0.3, outline=0.5)
        # the curved corner shop window
        top = bez(Lq(0.42, 0.30), (0.50, 0.47), Rq(0.58, 0.30), 20)
        bot = bez(Rq(0.58, 0.80), (0.50, 0.835), Lq(0.42, 0.80), 20)
        win = poly(top + bot)
        cv.shape(np.clip(blur(win, 0.008) * 2.5, 0, 1), '#efe6d2', bevel=0.008, gloss=0.3, shadow=0.35, outline=0.55)
        cv.over(vgrad('#bfe0f6', '#5a4a3a', 0.48, 0.80), win)
        cv.add('#ffe0a0', win * np.clip((YN - 0.62) / 0.2, 0, 1) * 0.4)
        cv.add('#ffffff', poly([(0.36, 0.50), (0.41, 0.49), (0.33, 0.79), (0.28, 0.78)]) * win * 0.35)
        mul_ = []
        for t in np.linspace(-1, 1, 7):
            xx = 0.5 + 0.16 * math.sin(t * math.pi / 2.2)
            mul_.append(((xx, 0.40), (xx, 0.86)))
        cv.over('#e8e0cc', lines(mul_, 0.008) * win)
        cv.shape(poly(bez(Lq(0.40, 0.25), (0.50, 0.40), Rq(0.60, 0.25), 20) + bez(Rq(0.62, 0.32), (0.50, 0.475), Lq(0.38, 0.32), 20)), '#2a5aa0',
                 bevel=0.006, gloss=0.3, shadow=0.35, outline=0.5)
        # door and an upper window on the side face
        cv.shape(polys([[Rq(0.78, 0.38), Rq(0.92, 0.38), Rq(0.92, 1.0), Rq(0.78, 1.0)]]), '#3a3a40', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.5)
        cv.shape(polys([[Lq(0.12, 0.30), Lq(0.30, 0.30), Lq(0.30, 0.62), Lq(0.12, 0.62)]]), '#2a3a4a', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.5)
        # the yellow sun sign with its rays
        cv.shape(rect(0.49, 0.25, 0.51, 0.34), '#4a4a50', bevel=0.003, shadow=0.3, outline=0.5)
        sx, sy, sr = 0.50, 0.175, 0.07
        rays = union(*[poly([(sx + sr * 1.15 * math.cos(a - 0.12), sy + sr * 1.15 * math.sin(a - 0.12)), (sx + sr * 1.85 * math.cos(a), sy + sr * 1.85 * math.sin(a)),
                             (sx + sr * 1.15 * math.cos(a + 0.12), sy + sr * 1.15 * math.sin(a + 0.12))]) for a in np.linspace(0, 2 * math.pi, 13)[:-1]])
        cv.glow(union(rays, ell(sx, sy, sr)), '#fff0a0', 0.03, 0.6)
        cv.shape(rays, '#ffd21a', bevel=0.006, gloss=0.5, shadow=0.35, outline=0.6)
        cv.shape(ell(sx, sy, sr), '#ffd21a', bevel=0.02, gloss=0.6, shadow=0.35, outline=0.6)
        cv.shape(ring(sx, sy, sr * 0.80, sr * 0.80, 0.012), '#e8701a', bevel=0.004, gloss=0.4, shadow=0, outline=0.3)
        return fin(cv, 'gold', 'gold')
    _sun_room(cv)
    return fin(cv, 'gold', 'gold')


def _sun_room(cv):
    rng = cv.rng
    vx, vy = 0.5, 0.42
    # perforated acoustic tiles on the ceiling and walls
    cv.fill(vgrad('#e8e2d2', '#bab2a0'))
    ce = (YN < 0.17).astype(np.float32)
    Zc = 1.0 / np.maximum(vy - YN, 0.02)
    Xc = (XN - vx) * Zc
    tu, tv = (Xc * 2.5) % 1.0, (Zc * 1.6) % 1.0
    cv.over('#f0ece0', ce)
    cv.mul(ce * np.clip(1 - np.minimum(np.minimum(tu, 1 - tu), np.minimum(tv, 1 - tv)) / 0.05, 0, 1), 0.35)
    cv.mul(ce * np.clip((np.sin(Xc * 2.5 * 2 * math.pi * 6) * np.sin(Zc * 1.6 * 2 * math.pi * 6) - 0.75) * 4, 0, 1), 0.18)
    cv.mul(blur(band(0.165, 0.175), 0.004), 0.5)
    wall = band(0.17, 0.76)
    gu = ((XN + 2) * 12.5) % 1.0
    gv = (YN * 12.5) % 1.0
    cv.mul(wall * np.clip(1 - np.minimum(np.minimum(gu, 1 - gu), np.minimum(gv, 1 - gv)) / 0.06, 0, 1), 0.18)
    cv.mul(wall * np.clip((np.sin(XN * 2 * math.pi * 75) * np.sin(YN * 2 * math.pi * 75) - 0.8) * 5, 0, 1), 0.12)
    cv.shape(band(0.60, 0.76), vgrad('#6a5038', '#4a3424', 0.60, 0.76), bevel=0.006, gloss=0.2, shadow=0.3, outline=0.5)
    # the control room behind glass
    wx0, wy0, wx1, wy1 = 0.56, 0.24, 1.08, 0.52
    cv.shape(rect(wx0 - 0.02, wy0 - 0.02, wx1 + 0.02, wy1 + 0.02), '#5a4030', bevel=0.008, gloss=0.3, shadow=0.45, outline=0.55)
    glass_m = rect(wx0, wy0, wx1, wy1)
    cv.over(vgrad('#3a4a40', '#1a2420', wy0, wy1), glass_m)
    cv.add('#ffd890', glass_m * blur(ell(0.82, 0.30, 0.25, 0.10), 0.05) * 0.4)
    cv.shape(rect(0.62, 0.40, 0.98, wy1 + 0.01) * glass_m, '#7a7e78', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.5)
    for rx in (0.70, 0.80):
        cv.shape(ell(rx, 0.37, 0.035), '#c8ccd0', bevel=0.006, gloss=0.6, shadow=0.3, outline=0.5)
        cv.over('#5a3418', ell(rx, 0.37, 0.026))
        cv.over('#d8dce0', ell(rx, 0.37, 0.007))
    cv.over('#5a3418', line([(0.70, 0.405), (0.75, 0.415), (0.80, 0.405)], 0.003))
    cv.add('#7aff9a', ells([(x, 0.47, 0.004, 0.004) for x in np.linspace(0.86, 0.95, 4)]) * 0.9)
    eng = body(cv, (0.92, 0.33), (0.99, 0.45), 0.40, -1, arms=([(0.86, 0.40), (0.83, 0.43)], [(0.88, 0.41), (0.85, 0.44)]),
               legs=(None, None), cloth='#e8e4dc', skin='#e8b890', head=(0.905, 0.29), sh=0.2)
    hd(cv, 0.902, 0.285, 0.032, '#e8b890', d=-1, expr='calm', hair='short', hairc='#2a1a10')
    cv.add('#ffffff', poly([(wx0 + 0.05, wy0), (wx0 + 0.10, wy0), (wx0 + 0.02, wy1), (wx0 - 0.03, wy1)]) * glass_m * 0.12)
    cv.add('#ffffff', poly([(0.86, wy0), (0.88, wy0), (0.80, wy1), (0.78, wy1)]) * glass_m * 0.10)
    # floor
    fl = band(0.76, 1.01)
    Zf = 1.0 / np.maximum(YN - vy, 0.02)
    Xf = (XN - vx) * Zf
    chk = (np.floor(Xf * 1.6) + np.floor(Zf * 1.0)) % 2
    cv.over(np.where(chk[..., None] > 0.5, C('#5a4a3a'), C('#3a2e24')) * (0.8 + 0.3 * np.clip((YN - 0.76) / 0.24, 0, 1))[..., None], fl)
    cv.over('#141010', sline([(0.56, 0.93), (0.60, 0.97), (0.40, 0.99), (0.20, 0.95), (-0.05, 0.98)], 0.007))
    # guitar amplifier and a baffle at the far left
    cv.shape(rrect(-0.24, 0.62, -0.06, 0.86, 0.01), '#c8a870', bevel=0.01, gloss=0.3, shadow=0.45)
    cv.shape(rect(-0.22, 0.65, -0.08, 0.80), '#5a4a36', bevel=0.004, depth=-0.6, gloss=0.1, shadow=0, outline=0.5)
    s = 0.66

    def arm(sh_, el, hand, cloth, skin):
        arm_draw(cv, [sh_, el, hand], s, skin, cloth, sleeve=0.55, aw=0.075, sh=0.2)

    # guitarist (left, electric), singer (centre, acoustic), bass player (right, upright bass)
    x, base = 0.16, 0.97
    person(cv, x, base, s, 1, cloth='#2a2a30', skin='#f0c8a4', legc='#2a2a34', expr='calm', hair='short', hairc='#3a2414', arms=([], []))
    gT = TR(x + 0.10, base - s * 0.58, 0.44, -60)
    guitar(cv, gT, burst=[(0, '#f8e0a0'), (0.6, '#e8b860'), (1.0, '#8a5a20')], guard='#2a2a2a', neckc='#3a2210')
    arm((x - 0.02, base - s * 0.76), (x - 0.01, base - s * 0.56), gT(0.02, 0.17), '#2a2a30', '#f0c8a4')
    arm((x + 0.03, base - s * 0.76), (x + 0.12, base - s * 0.64), gT(0.0, -0.22), '#2a2a30', '#f0c8a4')
    x, base = 0.42, 0.985
    person(cv, x, base, s, 0, cloth='#e8508a', skin='#f2caa6', legc='#1a1a20', expr='sleep', hair='tousled', hairc='#1a1210', arms=([], []),
           legs=([(x - 0.035, base - s * 0.22), (x - 0.05, base)], [(x + 0.035, base - s * 0.22), (x + 0.05, base)]))
    aT = TR(x + 0.075, base - s * 0.52, 0.56, -52)
    guitar(cv, aT, kind='acoustic')
    arm((x - 0.07, base - s * 0.76), (x - 0.10, base - s * 0.56), aT(0.03, 0.16), '#e8508a', '#f2caa6')
    arm((x + 0.07, base - s * 0.76), (x + 0.13, base - s * 0.64), aT(0.0, -0.26), '#e8508a', '#f2caa6')
    # the microphone, in front of the singer
    mx = 0.585
    cv.shape(line([(mx, 0.40), (mx, 0.92)], 0.008), '#9aa0a8', bevel=0.003, gloss=0.6, shadow=0.3, outline=0.5)
    cv.shape(poly([(mx - 0.055, 0.93), (mx + 0.055, 0.93), (mx + 0.03, 0.915), (mx - 0.03, 0.915)]), '#3a3a40', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.5)
    mm_ = rrect(mx - 0.02, 0.33, mx + 0.02, 0.41, 0.015)
    cv.shape(mm_, '#c8ccd2', bevel=0.008, gloss=0.8, shadow=0.35, outline=0.6)
    cv.mul(lines([((mx - 0.017, y), (mx + 0.017, y)) for y in np.arange(0.345, 0.40, 0.008)], 0.002) * mm_, 0.35)
    x, base = 0.86, 0.985
    person(cv, x, base, s, -1, cloth='#f0ece4', skin='#e8b890', legc='#3a3a44', expr='grin', hair='short', hairc='#4a2c18', arms=([], []))
    bT = TR(x - 0.15, base - s * 0.36, 0.62, 10)
    bm = union(tell(bT, 0, 0.17, 0.16, 0.15), tell(bT, 0, -0.06, 0.12, 0.12), tpoly(bT, [(-0.10, -0.02), (0.10, -0.02), (0.11, 0.10), (-0.11, 0.10)]))
    cv.shape(bm, agrad('#c87a3a', '#5a2a10', 70), bevel=0.012, gloss=0.5, shadow=0.45, outline=0.6)
    cv.over('#1a0a04', union(tpoly(bT, [(-0.07, 0.0), (-0.055, 0.0), (-0.06, 0.10), (-0.075, 0.10)]), tpoly(bT, [(0.07, 0.0), (0.055, 0.0), (0.06, 0.10), (0.075, 0.10)])))
    cv.shape(tline(bT, [(0, 0.25), (0, -0.62)], 0.03), '#1a1410', bevel=0.004, gloss=0.4, shadow=0.35, outline=0.6)
    cv.shape(tpoly(bT, [(-0.025, -0.62), (0.025, -0.62), (0.02, -0.72), (-0.02, -0.72)]), '#3a2010', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.6)
    cv.shape(tline(bT, [(0, 0.31), (0, 0.42)], 0.012), '#9aa0a8', bevel=0.002, shadow=0.2, outline=0.5)
    cv.add('#f0f0f0', lines([(bT(u, -0.6), bT(u, 0.26)) for u in (-0.01, 0.0, 0.01)], 0.0015) * 0.5)
    arm((x + 0.03, base - s * 0.76), (x - 0.10, base - s * 0.80), bT(0.0, -0.40), '#f0ece4', '#e8b890')
    arm((x - 0.03, base - s * 0.76), (x - 0.06, base - s * 0.52), bT(0.02, 0.06), '#f0ece4', '#e8b890')


# ============================================================== WONDER 5 - Cologne Studio for Electronic Music
def generator(cv, x0, y0, x1, y1, rng, dial_x=None, col='#a8aeb0'):
    """A grey enamel laboratory instrument: big black dial with a skirt, a meter, toggle switches."""
    m = rrect(x0, y0, x1, y1, 0.01)
    cv.shape(m, col, bevel=mw(0.012, 0.006), gloss=0.35, shadow=0.4, outline=0.55)
    h = y1 - y0
    w = x1 - x0
    cv.over('#3a3e40', ells([(x0 + 0.012, y0 + 0.012, 0.004, 0.004), (x1 - 0.012, y0 + 0.012, 0.004, 0.004), (x0 + 0.012, y1 - 0.012, 0.004, 0.004),
                             (x1 - 0.012, y1 - 0.012, 0.004, 0.004)]) * 0.8)
    dx = x0 + w * (dial_x if dial_x is not None else 0.28)
    dy = y0 + h * 0.52
    r = min(h * 0.36, w * 0.2)
    cv.shape(ell(dx, dy, r * 1.25), '#e8e4d8', bevel=r * 0.15, gloss=0.3, shadow=0.25, outline=0.5)
    cv.over('#1a1a1a', lines([((dx + r * 1.05 * math.cos(a), dy + r * 1.05 * math.sin(a)), (dx + r * 1.22 * math.cos(a), dy + r * 1.22 * math.sin(a)))
                              for a in np.linspace(math.radians(135), math.radians(405), 11)], mw(0.006, 0.002)))
    cv.shape(ell(dx, dy, r * 0.85), '#141414', bevel=r * 0.3, gloss=0.6, shadow=0.35, outline=0.6)
    a = math.radians(150 + 240 * rng.random())
    cv.over('#f4f4f0', line([(dx, dy), (dx + r * 0.75 * math.cos(a), dy + r * 0.75 * math.sin(a))], mw(0.008, 0.003)))
    mx = x0 + w * (0.68 if (dial_x is None or dial_x < 0.5) else 0.30)
    if rng.random() < 0.6:
        mm = rect(mx - w * 0.14, y0 + h * 0.22, mx + w * 0.14, y0 + h * 0.56)
        cv.shape(mm, '#f2ead6', bevel=0.003, depth=-0.6, gloss=0.3, shadow=0, outline=0.6)
        a2 = math.radians(-120 + 60 * rng.random())
        cv.over('#141414', line([(mx, y0 + h * 0.54), (mx + h * 0.28 * math.cos(a2), y0 + h * 0.54 + h * 0.28 * math.sin(a2))], mw(0.006, 0.0022)))
        ty = y0 + h * 0.78
    else:
        ty = y0 + h * 0.45
    for k_ in range(3):
        tx = mx - w * 0.12 + k_ * w * 0.12
        cv.shape(ell(tx, ty, mw(0.012, 0.007)), '#c8ccd0', bevel=0.003, gloss=0.6, shadow=0.2, outline=0.5)
        cv.shape(line([(tx, ty), (tx + 0.004, ty - h * 0.14 * (1 if rng.random() < 0.5 else -0.6))], mw(0.009, 0.004)), '#e0e4e8', bevel=0.002,
                 gloss=0.7, shadow=0.2, outline=0.5)


def tape_reel(cv, cx, cy, r, pack, ang=0.0, spin=True):
    cv.shape(ell(cx, cy, r), '#c8ccd0', bevel=r * 0.08, gloss=0.6, shadow=0.4, outline=0.6)
    cv.shape(ell(cx, cy, r * pack), '#6a3a1e', bevel=r * 0.05, gloss=0.4, shadow=0, outline=0.4)
    holes = union(*[pie(cx, cy, r * 0.88, a, a + 70) for a in (ang, ang + 120, ang + 240)])
    holes = sub(holes, ell(cx, cy, r * 0.32))
    cv.over('#d0d4d8', sub(ell(cx, cy, r * 0.92), union(holes, ell(cx, cy, r * pack))) * 0.0)
    cv.mul(sub(holes, ell(cx, cy, r * pack)), 0.55)
    cv.shape(ell(cx, cy, r * 0.28), '#d8dce0', bevel=r * 0.08, gloss=0.7, shadow=0.2, outline=0.5)
    cv.over('#2a2a2a', ell(cx, cy, r * 0.08))
    if spin:
        cv.add('#ffffff', union(arc(cx, cy, r * 0.75, r * 0.75, ang + 200, ang + 250, mw(0.006, 0.002)),
                                arc(cx, cy, r * 0.6, r * 0.6, ang + 20, ang + 60, mw(0.006, 0.002))) * 0.5)


def hz_cologne_electronic_studio():
    cv = Canvas(70725)
    rng = cv.rng
    if ICON:
        field(cv, '#4a504e', '#1e2222', tex=0.12)
        for (x0, x1, dxs) in ((0.08, 0.49, (0.72, 0.28, 0.28)), (0.51, 0.92, (0.30, 0.70, 0.30))):
            for (y0, y1), dx in zip(((0.08, 0.235), (0.245, 0.40), (0.41, 0.565)), dxs):
                generator(cv, x0, y0, x1, y1, rng, dial_x=dx)
        cv.shape(rrect(0.06, 0.60, 0.94, 0.96, 0.015), '#5e6664', bevel=0.016, gloss=0.35, shadow=0.5)
        cv.shape(rect(0.09, 0.63, 0.91, 0.93), '#4a5250', bevel=0.006, depth=-0.6, gloss=0.2, shadow=0, outline=0.5)
        tape_reel(cv, 0.29, 0.765, 0.125, 0.78, ang=20)
        tape_reel(cv, 0.71, 0.765, 0.125, 0.55, ang=75)
        cv.shape(rrect(0.45, 0.85, 0.55, 0.91, 0.01), '#c8ccd0', bevel=0.006, gloss=0.6, shadow=0.3, outline=0.5)
        cv.over('#4a2410', union(line([(0.20, 0.86), (0.45, 0.885)], 0.007), line([(0.55, 0.885), (0.75, 0.84)], 0.007)))
        return fin(cv, 'gold', 'gold')
    _cologne_room(cv)
    return fin(cv, 'gold', 'gold')


def _cologne_room(cv):
    rng = cv.rng
    cv.fill(vgrad('#5a605c', '#3a403c'))
    cv.over('#2a2e2c', band(-0.1, 0.08))
    # a wall of generators and filters
    xs = np.arange(XMIN + 0.02, XMAX, 0.15)
    for i, x in enumerate(xs):
        if -0.05 < x < 0.10:
            continue
        top = 0.12 + 0.03 * (i % 2)
        cv.shape(rect(x, top - 0.02, x + 0.14, 0.72), '#6e7674', bevel=0.008, gloss=0.3, shadow=0.45, outline=0.55)
        for j, (y0, y1) in enumerate(((top, top + 0.14), (top + 0.15, top + 0.29), (top + 0.30, top + 0.44))):
            generator(cv, x + 0.008, y0, x + 0.132, y1, rng, dial_x=0.3 if (i + j) % 2 else 0.7, col=['#a8aeb0', '#9ca4a2', '#b0b4b0'][(i + j) % 3])
    # floor
    fl = band(0.72, 1.01)
    cv.over(vgrad('#6a6458', '#3a362e', 0.72, 1.0), fl)
    cv.mul(lines([((x, 0.72), (0.5 + (x - 0.5) * 2.5, 1.02)) for x in np.arange(-0.6, 1.6, 0.07)], 0.003) * fl, 0.3)
    # tape loops hanging from a rack at the left
    cv.shape(union(rect(-0.07, 0.18, 0.115, 0.20), rect(-0.06, 0.18, -0.05, 0.76), rect(0.10, 0.18, 0.11, 0.76)), '#7a5a3a', bevel=0.004, gloss=0.3,
             shadow=0.4, outline=0.5)
    for i, x in enumerate(np.linspace(-0.035, 0.085, 6)):
        L = 0.18 + 0.12 * ((i * 7) % 5) / 4.0
        cv.shape(ring(x, 0.20 + L / 2, 0.012, L / 2, 0.004) * band(0.205, 1), '#5a2e14', bevel=0, shadow=0.2, outline=0.3)
        cv.shape(ell(x, 0.195, 0.006), '#c8ccd0', bevel=0.002, gloss=0.6, shadow=0.2, outline=0.4)
    for x in (-0.03, 0.03, 0.08):
        tape_reel(cv, x, 0.70, 0.03, 0.7, ang=x * 400, spin=False)
    # a loudspeaker on a tripod
    sx = 1.12
    cv.shape(lines([((sx, 0.55), (sx - 0.07, 0.86)), ((sx, 0.55), (sx + 0.07, 0.86)), ((sx, 0.55), (sx + 0.01, 0.88))], 0.008), '#2a2a2c', bevel=0.003,
             gloss=0.4, shadow=0.3, outline=0.5)
    cv.shape(rrect(sx - 0.08, 0.30, sx + 0.08, 0.56, 0.015), '#3a3c3e', bevel=0.012, gloss=0.4, shadow=0.45)
    cv.shape(ell(sx, 0.43, 0.06), '#1a1a1c', bevel=0.01, depth=-0.8, gloss=0.3, shadow=0, outline=0.5)
    cv.shape(ell(sx, 0.43, 0.018), '#5a5c5e', bevel=0.006, gloss=0.5, shadow=0, outline=0.4)
    # the table with a tape machine; the composer splicing tape
    x = 0.34
    seated(cv, x, 0.70, 0.90, 0.62, '#f2f0ea', '#e8b890', arms=([(x - 0.07, 0.58), (x - 0.04, 0.62)], [(x + 0.07, 0.58), (x + 0.05, 0.62)]),
           d=0, chair='#4a3a2a', expr='calm', hair='short', hairc='#5a4030', legc='#3a3a44')
    cv.shape(poly([(x - 0.012, 0.47), (x + 0.012, 0.47), (x + 0.008, 0.54), (x, 0.555), (x - 0.008, 0.54)]), '#2a3a5a', bevel=0.002, gloss=0.3,
             shadow=0, outline=0.4)
    cv.shape(rect(0.14, 0.625, 0.74, 0.655), '#7a5a3a', bevel=0.006, gloss=0.35, shadow=0.45, outline=0.55)
    cv.shape(rects([(0.16, 0.655, 0.18, 0.90), (0.70, 0.655, 0.72, 0.90)]), '#5a4028', bevel=0.003, shadow=0.3, outline=0.5)
    cv.shape(rect(0.15, 0.655, 0.73, 0.70), '#6a4c30', bevel=0.004, gloss=0.2, shadow=0.2, outline=0.5)
    cv.shape(rrect(0.29, 0.60, 0.39, 0.625, 0.004), '#9aa0a8', bevel=0.004, gloss=0.6, shadow=0.3, outline=0.5)
    cv.shape(sline([(x - 0.045, 0.615), (x - 0.02, 0.605), (x + 0.02, 0.608), (x + 0.045, 0.616)], 0.005), '#6a3a1e', bevel=0, shadow=0.1, outline=0.3)
    cv.shape(ell(x - 0.04, 0.615, 0.014), '#e8b890', bevel=0.004, gloss=0.3, shadow=0.2, outline=0.5)
    cv.shape(ell(x + 0.045, 0.615, 0.014), '#e8b890', bevel=0.004, gloss=0.3, shadow=0.2, outline=0.5)
    cv.shape(rrect(0.48, 0.47, 0.72, 0.63, 0.01), '#5e6664', bevel=0.01, gloss=0.35, shadow=0.45)
    tape_reel(cv, 0.54, 0.535, 0.045, 0.75, ang=10)
    tape_reel(cv, 0.66, 0.535, 0.045, 0.5, ang=60)
    cv.over('#4a2410', line([(0.52, 0.58), (0.60, 0.60), (0.68, 0.58)], 0.003))
    # the technician turning a dial
    x, base, s = 0.84, 0.97, 0.64
    person(cv, x, base, s, 1, cloth='#c8d0d8', skin='#f0c8a0', legc='#3a3a44', expr='calm', hair='short', hairc='#2a1a10',
           arms=([(x + 0.04, base - s * 0.58), (x + 0.07, base - s * 0.50)], [(x + 0.08, base - s * 0.80), (0.965, 0.415)]))
    glasses_ = ring(x + s * 0.06, base - s * 0.895, s * 0.018, s * 0.016, 0.003)
    cv.over('#1a1a1a', glasses_)


# ============================================================== WONDER 6 - Musikverein (National Wonder)
def caryatid(cv, x, ytop, ybot, w, col='#e0b048'):
    """A gilded caryatid: pedestal, a draped woman with both arms raised to the capital on her head."""
    h = ybot - ytop
    g = agrad(lighten(col, 0.35), darken(col, 0.4), 70)
    bv = mw(max(0.003, w * 0.25), max(0.002, w * 0.18))
    ol = mw(0.008, 0.003)
    cv.shape(rect(x - w * 0.62, ybot - h * 0.12, x + w * 0.62, ybot), g, bevel=bv, gloss=0.5, shadow=0.35, outline=0.5, ow=ol)
    arms = lines([((x - w * 0.30, ytop + h * 0.29), (x - w * 0.46, ytop + h * 0.19), (x - w * 0.36, ytop + h * 0.07)),
                  ((x + w * 0.30, ytop + h * 0.29), (x + w * 0.46, ytop + h * 0.19), (x + w * 0.36, ytop + h * 0.07))], max(0.0018, w * 0.15))
    bod = poly(cr([(x - w * 0.33, ytop + h * 0.27), (x + w * 0.33, ytop + h * 0.27), (x + w * 0.20, ytop + h * 0.44), (x + w * 0.33, ytop + h * 0.60),
                   (x + w * 0.42, ybot - h * 0.12), (x - w * 0.42, ybot - h * 0.12), (x - w * 0.33, ytop + h * 0.60), (x - w * 0.20, ytop + h * 0.44)], 4, True))
    cv.shape(union(arms, bod), g, bevel=bv, gloss=0.6, shadow=0.35, outline=0.5, ow=ol)
    cv.mul(lines([((x + f * w * 0.18, ytop + h * 0.62), (x + f * w * 0.36, ybot - h * 0.13)) for f in (-1.0, 0.0, 1.0)], max(0.0015, w * 0.07)) * bod, 0.3)
    cv.shape(ell(x, ytop + h * 0.175, w * 0.17, h * 0.06), g, bevel=bv, gloss=0.6, shadow=0.2, outline=0.5, ow=ol)
    cv.shape(rect(x - w * 0.55, ytop, x + w * 0.55, ytop + h * 0.075), g, bevel=bv, gloss=0.5, shadow=0.25, outline=0.5, ow=ol)


def hz_musikverein():
    cv = Canvas(70726)
    rng = cv.rng
    vx, vy = 0.5, 0.44
    ZB = 3.3
    z0 = 0.58

    def P(X, Y, z):
        return (vx + X / z, vy + Y / z)

    cv.fill(vgrad('#3a2410', '#1a1008'))
    # coffered gilded ceiling
    ceil = poly([P(-0.5, -0.42, z0), P(0.5, -0.42, z0), P(0.5, -0.42, ZB), P(-0.5, -0.42, ZB)])
    cv.over(vgrad('#8a6020', '#c89a40', 0.0, vy - 0.42 / ZB), ceil)
    pans = []
    zz = [z0, 0.75, 0.95, 1.2, 1.5, 1.9, 2.5, ZB]
    for za, zb_ in zip(zz[:-1], zz[1:]):
        for Xa, Xb in ((-0.42, -0.16), (-0.12, 0.12), (0.16, 0.42)):
            pans.append([P(Xa, -0.42, za + 0.03), P(Xb, -0.42, za + 0.03), P(Xb, -0.42, zb_ - 0.03), P(Xa, -0.42, zb_ - 0.03)])
    pm = polys(pans)
    cv.over(vgrad('#5a6a8a', '#9a8a6a', 0.0, 0.3), pm * 0.75)
    cv.add('#ffe6a0', np.clip(blur(pm, 0.004) - pm, 0, 1) * 1.5)
    cv.add('#fff0c0', ceil * 0.06)
    # side walls: windows above the balcony, caryatids below
    zc = [0.70, 0.86, 1.05, 1.30, 1.62, 2.02, 2.55, 3.15]
    for side in (-1, 1):
        X = side * 0.5
        wall = poly([P(X, -0.42, z0), P(X, -0.42, ZB), P(X, 0.40, ZB), P(X, 0.40, z0)])
        cv.over(agrad('#c8963a', '#7a5418', 90), wall)
        wins = []
        for za, zb_ in zip(zc[:-1], zc[1:]):
            m1, m2 = za + (zb_ - za) * 0.25, zb_ - (zb_ - za) * 0.25
            wins.append([P(X, -0.33, m1), P(X, -0.33, m2), P(X, -0.10, m2), P(X, -0.10, m1)])
        wm = polys(wins)
        cv.over('#f6e8c0', wm)
        cv.add('#ffffff', wm * 0.3)
        cv.over('#8a6020', lines([(P(X, -0.215, z0), P(X, -0.215, ZB))], mw(0.005, 0.002)) * wm)
        # balcony with red velvet front and listeners above it
        bal = poly([P(X, -0.06, z0), P(X, -0.06, ZB), P(X - side * 0.06, 0.0, ZB), P(X - side * 0.06, 0.0, z0)])
        cv.shape(bal, '#9a1c24', bevel=mw(0.006, 0.003), gloss=0.3, shadow=0.45, outline=0.55, ow=mw(0.008, 0.003))
        cv.over('#f2c450', lines([(P(X, -0.06, z0), P(X, -0.06, ZB)), (P(X - side * 0.06, 0.0, z0), P(X - side * 0.06, 0.0, ZB))], mw(0.007, 0.0025)))
        if not ICON:
            hp = ['#2a1c14', '#4a3222', '#6a645c', '#3a2a20', '#7a5a34']
            zh = np.arange(0.66, ZB, 0.075)
            sh_ = [(P(X - side * 0.03, -0.075, z)[0], P(X - side * 0.03, -0.075, z)[1], 0.024 / z, 0.012 / z) for z in zh]
            cv.shape(ells(sh_), '#1c1a20', bevel=0.002, gloss=0.25, shadow=0.1, outline=0.4, ow=0.002)
            for ci, c in enumerate(hp):
                hs = [(P(X - side * 0.03, -0.10, z)[0], P(X - side * 0.03, -0.10, z)[1], 0.012 / z, 0.014 / z)
                      for j, z in enumerate(zh) if j % len(hp) == ci]
                cv.shape(ells(hs), c, bevel=0.002, gloss=0.3, shadow=0.1, outline=0.4, ow=0.002)
        # caryatids along the lower wall
        for z in zc:
            x_, yt = P(X - side * 0.02, 0.02, z)
            _, yb = P(X - side * 0.02, 0.36, z)
            caryatid(cv, x_, yt, yb, 0.05 / z)
    # back wall with the organ
    bw = rect(*P(-0.5, -0.42, ZB), *P(0.5, 0.40, ZB))
    cv.over(vgrad('#d0a040', '#8a6020', vy - 0.42 / ZB, vy + 0.4 / ZB), bw)
    ox0, oy0 = P(-0.36, -0.40, ZB)
    ox1, oy1 = P(0.36, -0.02, ZB)
    cv.shape(rect(ox0, oy0 + 0.01, ox1, oy1), '#b88a30', bevel=mw(0.006, 0.003), gloss=0.4, shadow=0.4, outline=0.5)
    pipes = []
    n = 17
    for i in range(n):
        t = i / (n - 1)
        x_ = ox0 + 0.008 + (ox1 - ox0 - 0.016) * t
        top = oy0 + 0.02 + (oy1 - oy0) * 0.35 * (0.5 - 0.5 * math.cos(t * math.pi * 4)) * (1.0 if abs(t - 0.5) > 0.1 else 0.0)
        pipes.append((x_ - (ox1 - ox0) / n * 0.38, top, x_ + (ox1 - ox0) / n * 0.38, oy1 - 0.01))
    pr_ = rects(pipes)
    cv.shape(pr_, hgrad('#f2eee4', '#a8a090', ox0, ox1), bevel=mw(0.003, 0.0015), gloss=0.7, shadow=0.2, outline=0.45, ow=mw(0.005, 0.002))
    cv.over('#2a2018', rects([(a, b + (oy1 - b) * 0.72, c, b + (oy1 - b) * 0.76) for (a, b, c, d) in pipes]) * 0.7)
    # stage with the orchestra and flowers
    sx0, sy0 = P(-0.5, 0.14, 2.6)
    sx1, sy1 = P(0.5, 0.40, 2.6)
    cv.shape(rect(sx0, sy0, sx1, sy1), '#5a3418', bevel=0, shadow=0.2, outline=0.5, ow=mw(0.008, 0.003))
    orch = []
    for z in np.linspace(2.75, 3.2, 4):
        for Xo in np.linspace(-0.42, 0.42, 9 if ICON else 15):
            ox, oy = P(Xo + (rng.random() - 0.5) * 0.04, 0.08 + (z - 2.75) * -0.1, z)
            orch.append((ox, oy, 0.022 / z, 0.03 / z))
    om = ells(orch)
    cv.shape(om, '#121014', bevel=0.003, gloss=0.3, shadow=0.15, outline=0.4)
    cv.over('#f2eee6', ells([(x_, y_ - ry * 0.3, rx * 0.35, ry * 0.4) for (x_, y_, rx, ry) in orch]))
    cv.over('#f0c8a0', ells([(x_, y_ - ry * 1.3, rx * 0.55, rx * 0.6) for (x_, y_, rx, ry) in orch]))
    fl_ = []
    for Xf in np.linspace(-0.48, 0.48, 18 if ICON else 34):
        fx, fy = P(Xf, 0.14, 2.6)
        fl_.append((fx, fy, 0.03 / 2.6, 0.022 / 2.6, ['#e83a4a', '#f6f0f0', '#f08a2a', '#f06aa0'][int(rng.integers(0, 4))]))
    for c in ('#e83a4a', '#f6f0f0', '#f08a2a', '#f06aa0'):
        cv.shape(ells([(a, b, r1, r2) for (a, b, r1, r2, cc) in fl_ if cc == c]), c, bevel=0.003, gloss=0.4, shadow=0.15, outline=0.4)
    # parterre: rows of red seats (and the audience in the wide picture)
    floor_m = poly([P(-0.5, 0.40, z0), P(0.5, 0.40, z0), P(0.5, 0.40, 2.6), P(-0.5, 0.40, 2.6)])
    cv.over('#3a1a10', floor_m)
    rows = []
    heads = []
    for z in np.arange(0.62, 2.55, 0.11):
        for (Xa, Xb) in ((-0.47, -0.04), (0.04, 0.47)):
            a0 = P(Xa, 0.30, z)
            a1 = P(Xb, 0.40, z)
            rows.append((a0[0], a0[1], a1[0], a1[1] - 0.04 / z * 0.6))
            if not ICON:
                for Xh in np.arange(Xa + 0.025, Xb - 0.01, 0.045):
                    hx_, hy_ = P(Xh + (rng.random() - 0.5) * 0.015, 0.285, z)
                    heads.append((hx_, hy_, 0.015 / z, 0.018 / z, int(rng.integers(0, 6))))
    cv.shape(rects(rows), '#b01c26', bevel=mw(0.004, 0.0015), gloss=0.35, shadow=0.3, outline=0.45, ow=mw(0.006, 0.002))
    if heads:
        shoulders = ells([(a, b + ry * 1.9, rx * 2.0, ry * 1.1) for (a, b, rx, ry, c) in heads])
        cv.shape(shoulders, '#1c1a20', bevel=0.002, gloss=0.25, shadow=0.15, outline=0.4, ow=0.002)
        hp = ['#2a1c14', '#4a3222', '#6a645c', '#3a2a20', '#7a5a34', '#58504a']
        for ci, c in enumerate(hp):
            hm = ells([(a, b, rx, ry) for (a, b, rx, ry, cc) in heads if cc == ci])
            cv.shape(hm, c, bevel=0.002, gloss=0.3, shadow=0.1, outline=0.4, ow=0.002)
        hm = ells([(a, b, rx, ry) for (a, b, rx, ry, cc) in heads])
        cv.add('#ffe0a0', np.clip(hm - shift(hm, 0, 0.003), 0, 1) * 0.4)
    # crystal chandeliers
    for z in (0.9, 1.35, 2.0):
        cx_, cy_ = P(0.0, -0.22, z)
        tx, ty = P(0.0, -0.42, z)
        cv.over('#6a5020', line([(tx, ty), (cx_, cy_)], mw(0.006, 0.002)))
        r = 0.09 / z
        cv.glow(ell(cx_, cy_ + r * 0.3, r * 0.8), '#fff2c8', r * 1.0, 0.7)
        frame_ = Z()
        dots = []
        for ti, (rr, yy) in enumerate(((1.0, 0.0), (0.72, 0.35), (0.42, 0.68))):
            frame_ = union(frame_, ring(cx_, cy_ + r * yy, r * rr, r * rr * 0.28, mw(0.008, max(0.0015, r * 0.06))))
            nd = 12 - 3 * ti
            for t in np.linspace(0, 2 * math.pi, nd, endpoint=False):
                dots.append((cx_ + r * rr * math.cos(t), cy_ + r * yy + r * rr * 0.28 * math.sin(t) - r * 0.06, r * 0.075, r * 0.075))
        frame_ = union(frame_, line([(cx_, cy_ - r * 0.1), (cx_, cy_ + r * 0.95)], mw(0.008, max(0.0015, r * 0.06))))
        cv.shape(frame_, '#e8c060', bevel=0.002, gloss=0.6, shadow=0, outline=0.35, ow=mw(0.005, 0.002))
        dm = ells(dots)
        cv.glow(dm, '#fff0c0', r * 0.25, 0.9)
        cv.add('#ffffff', dm)
        cv.add('#e8f4ff', ells([(cx_ + r * 0.5 * math.cos(t), cy_ + r * 0.5 + r * 0.25 * math.sin(t), r * 0.05, r * 0.12) for t in np.linspace(0, 6.28, 8)]) * 0.8)
    cv.add('#ffe8b0', np.clip(1 - np.abs(YN - 0.3) / 0.5, 0, 1) * 0.06)
    return fin(cv, 'silver', 'silver')


ICONS = {
    'hz_tech_polyphony': hz_tech_polyphony,
    'hz_tech_opera': hz_tech_opera,
    'hz_tech_sound_recording': hz_tech_sound_recording,
    'hz_tech_jazz': hz_tech_jazz,
    'hz_tech_rock_and_roll': hz_tech_rock_and_roll,
    'hz_tech_electronic_music': hz_tech_electronic_music,
    'hz_tech_streaming_media': hz_tech_streaming_media,
    'hz_choir_school': hz_choir_school,
    'hz_court_theatre': hz_court_theatre,
    'hz_ballet_school': hz_ballet_school,
    'hz_sound_archive': hz_sound_archive,
    'hz_swing_ballroom': hz_swing_ballroom,
    'hz_record_pressing_plant': hz_record_pressing_plant,
    'hz_discotheque': hz_discotheque,
    'hz_synthesizer_workshop': hz_synthesizer_workshop,
    'hz_content_delivery_hub': hz_content_delivery_hub,
    'hz_magnus_liber_organi': hz_magnus_liber_organi,
    'hz_teatro_san_cassiano': hz_teatro_san_cassiano,
    'hz_preservation_hall': hz_preservation_hall,
    'hz_sun_studio': hz_sun_studio,
    'hz_cologne_electronic_studio': hz_cologne_electronic_studio,
    'hz_musikverein': hz_musikverein,
}

if __name__ == '__main__':
    from sheet import run
    run('icons_r7_ts', 'r7_ts', procs=3)
