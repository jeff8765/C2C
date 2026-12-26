"""Horizons round 7 "Tapestry", batch TU - the Lamp (learning and its institutions).

10 technology emblems (fin(cv, 'azure')), 12 ordinary buildings (bronze before the Industrial era, steel from it on)
and 7 wonders drawn as icon + splash from ONE scene function (World Wonders gold, the Institut de France silver).

Render (from this folder):
    python icons_r7_tu.py                         -> 64 px icons
    PAINT_MODE=splash python icons_r7_tu.py <wonder ids>
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
from icons_r2_fw_a import rects, lines, ells, polys, glowdot, fig, bez
import kit_people as KP

ICON = (MODE == 'icon')
ICONS = {}


def reg(f):
    ICONS[f.__name__] = f
    return f


def mw(icon, other):
    """Mode-dependent size: thin things must stay visible after the 6x reduction of an icon."""
    return icon if ICON else other


# ============================================================== helpers
def _or(*vals):
    for v in vals:
        if v is not None:
            return v
    return None


def clip01(a):
    return np.clip(a, 0, 1)


def bg(cv, inner, outer, cx=0.5, cy=0.42, r=0.8, tex=0.14, fibre=0.0):
    """Calm emblem ground: radial glow, soft cloudy texture, optional paper fibre (pre-industrial)."""
    cv.fill(rgrad(cx, cy, r, inner, outer, 1.1))
    n = noise(cv.rng, 5, 3)
    cv.img = clip01(cv.img * (1 - tex / 2 + tex * n[..., None]))
    if fibre:
        f = noise(cv.rng, 40, 2)
        cv.img = clip01(cv.img * (1 - fibre / 2 + fibre * f[..., None]))


def rp(pts, deg, c):
    """Rotate points clockwise on screen by deg about c."""
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    return [(c[0] + (x - c[0]) * ca - (y - c[1]) * sa, c[1] + (x - c[0]) * sa + (y - c[1]) * ca) for (x, y) in pts]


def edge(m, w=0.01):
    """Thin ring just inside the outline of mask m."""
    k = max(1, int(round(w * U)))
    er = ndi.binary_erosion(m > 0.5, iterations=k).astype(np.float32)
    er = ndi.gaussian_filter(er, 0.6 * U / 384.0)
    return clip01(m - er)


def outline_out(m, w=0.006):
    return clip01(clip01(blur(m, w) * 2.4) - m)


def glass(cv, m, tint='#e2f4ff', a=0.16, rim=0.55, ol=0.6, lw=None):
    """Clear glass: faint tint, a light rim inside the outline, a thin dark line outside."""
    lw = lw or mw(0.012, 0.006)
    cv.over(tint, m * a)
    cv.over(lighten(tint, 0.6), edge(m, lw) * rim)
    cv.over('#081016', outline_out(m, mw(0.006, 0.003)) * ol)


def bricks(x0, y0, bw, bh, w=0.004):
    """Mortar-joint mask of a running-bond brick wall over the whole canvas."""
    yy = (YN - y0) / bh
    row = np.floor(yy)
    fy = yy - row
    xx = (XN - x0) / bw + 0.5 * (row % 2)
    fx = xx - np.floor(xx)
    m = ((fy < w / bh) | (fx < w / bw)).astype(np.float32)
    return ndi.gaussian_filter(m, 0.5 * U / 384.0)


def grain_v(cv, sy=0.03, sx=0.002):
    """Vertical wood-grain streaks 0..1."""
    g = ndi.gaussian_filter(cv.rng.random((H, W)).astype(np.float32), (U * sy, U * sx))
    g = (g - g.min()) / max(1e-6, g.max() - g.min())
    return g


def grain_h(cv, sx=0.03, sy=0.002):
    g = ndi.gaussian_filter(cv.rng.random((H, W)).astype(np.float32), (U * sy, U * sx))
    g = (g - g.min()) / max(1e-6, g.max() - g.min())
    return g


def leafp(x, y, L, ang, w=0.3, n=10):
    """Polygon of a pointed leaf from its stem end (x, y), length L, pointing ang degrees clockwise from +x."""
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = -uy, ux
    left, right = [], []
    for i in range(n + 1):
        t = i / n
        hw = w * L * 0.5 * math.sin(math.pi * t) ** 0.8
        px, py = x + ux * L * t, y + uy * L * t
        left.append((px + nx * hw, py + ny * hw))
        right.append((px - nx * hw, py - ny * hw))
    return left + right[::-1]


def flame2(cv, x, y, h, ang=0.0, glow=1.0, col='#ff9a2a'):
    """Candle / lamp flame: base at (x, y), height h, leaning ang degrees clockwise."""
    w = h * 0.38

    def tear(k, dy=0.0):
        ww, hh = w * k, h * k
        m = union(ell(x, y - ww * 0.55 + dy, ww * 0.5, ww * 0.6, soft=1.5),
                  poly([(x - ww * 0.47, y - ww * 0.7 + dy), (x, y - hh + dy), (x + ww * 0.47, y - ww * 0.7 + dy)], soft=1.5))
        return blur(rot(m, -ang, x, y), 0.002) if ang else blur(m, 0.002)
    if glow:
        cv.glow(tear(1.0), col, h * 0.9, 0.9 * glow)
        cv.add('#ffcf80', clip01(1 - np.sqrt((XN - x) ** 2 + (YN - y + h * 0.4) ** 2) / (h * 2.6)) ** 2 * 0.45 * glow)
    cv.over(col, tear(1.0) * 0.95)
    cv.over('#ffd860', tear(0.74, -h * 0.02) * 0.95)
    cv.over('#fffbea', tear(0.42, -h * 0.03))
    cv.over('#3a64ff', ell(x, y - w * 0.18, w * 0.2, w * 0.14, soft=1.5) * 0.55)


def person(cv, cx, base, s, d=1, coat='#3a4a6a', legs=None, skin='#d8a07a', hair='#3a2a1c', arm=0, arm2=0,
           stride=0.0, lean=0.0, robe=None, sleeve=None, hat=None, hatc='#1e1e24', beard=None, wig=False,
           sh=0.25, apron=None, rim=None, ol=0.55):
    """Standing person (paint-kit figure) with coat, legs or a long robe, sleeves, hair / wig / hat / beard.
    Returns (front hand, head centre, head radius)."""
    full, hand, (hx, hy), hr = fig(cx, base, s, d, arm, arm2, stride, lean)
    nob = fig(cx, base, s, d, None, None, stride, lean)[0]
    head = KP.peg_m(hx, hy, hr, d)
    armm = clip01(full - nob)
    bodym = clip01(nob - head)
    bv = max(0.003, s * 0.03)
    ow = mw(0.006, 0.004)
    legc = _or(legs, darken(coat, 0.4))
    cv.shape(bodym, legc, bevel=bv, gloss=0.15, shadow=sh, outline=ol, ow=ow)
    cv.shape(bodym * (YN < base - s * 0.43), coat, bevel=bv, gloss=0.2, shadow=0, outline=0)
    ox = d * lean * s * 0.12
    if robe:
        rm = poly([(cx - s * 0.125 + ox, base - s * 0.745), (cx + s * 0.125 + ox, base - s * 0.745),
                   (cx + s * 0.2, base - s * 0.012), (cx - s * 0.2, base - s * 0.012)])
        cv.shape(rm, robe, bevel=bv, gloss=0.15, shadow=sh * 0.6, outline=ol * 0.9, ow=ow)
    if apron:
        am = poly([(cx - s * 0.085 + ox + d * s * 0.03, base - s * 0.68), (cx + s * 0.085 + ox + d * s * 0.03, base - s * 0.68),
                   (cx + s * 0.13 + d * s * 0.03, base - s * 0.16), (cx - s * 0.13 + d * s * 0.03, base - s * 0.16)])
        cv.shape(am, apron, bevel=bv * 0.6, gloss=0.1, shadow=0, outline=0.35, ow=ow * 0.8)
    sc = _or(sleeve, robe, coat)
    if armm.max() > 0.05:
        cv.shape(armm, sc, bevel=bv, gloss=0.2, shadow=sh * 0.5, outline=ol * 0.9, ow=ow)
    if hand is not None:
        cv.shape(KP.hand_at(hand[0], hand[1], s * 0.038), skin, bevel=0.003, shadow=0, outline=0.35, ow=ow * 0.7)
    cv.shape(head, skin, bevel=max(0.003, hr * 0.4), gloss=0.2, shadow=0, outline=0.45, ow=ow * 0.8)
    KP.peg_face(cv, hx, hy, hr, d, skin, hair)
    _headwear(cv, hx, hy, hr, d, hair, hat, hatc, beard, wig, skin)
    if rim:
        allm = union(full, head)
        cv.add(rim, clip01(allm - shift(allm, 0.004 * d, 0.0)) * 0.55)
    return hand, (hx, hy), hr


def _headwear(cv, hx, hy, hr, d, hair, hat, hatc, beard, wig, skin):
    ow = mw(0.005, 0.0035)
    if beard:
        bm = ell(hx + d * hr * 0.2, hy + hr * 0.55, hr * 0.62, hr * 0.68) * (YN > hy + hr * 0.02)
        cv.shape(bm, beard, bevel=0.003, shadow=0, outline=0.35, ow=ow)
    if wig and d:
        KP.wear(cv, 'wig', hx, hy, hr, d, '#eeece6', 0.4)
    elif wig:
        wm = union(ell(hx - d * hr * 0.15, hy - hr * 0.35, hr * 1.02, hr * 0.72) * (YN < hy - hr * 0.05),
                   ell(hx - d * hr * 0.72, hy + hr * 0.1, hr * 0.48, hr * 0.62))
        cv.shape(wm, '#eeece6', bevel=0.004, gloss=0.3, shadow=0, outline=0.4, ow=ow)
    elif hair:
        cv.shape(KP.peg_hair(hx, hy, hr, d), hair, bevel=0.003,
                 shadow=0, outline=0.3, ow=ow)
    if hat in ('hood', 'bonnet') and d:
        KP.wear(cv, hat, hx, hy, hr, d, hatc, 0.45)
    elif hat == 'tricorn':
        m = union(ell(hx, hy - hr * 0.7, hr * 1.55, hr * 0.42), ell(hx, hy - hr * 0.95, hr * 0.95, hr * 0.55) * (YN < hy - hr * 0.7))
        cv.shape(m, hatc, bevel=0.004, gloss=0.3, shadow=0, outline=0.5, ow=ow)
    elif hat == 'bicorne':
        m = ell(hx - d * hr * 0.1, hy - hr * 0.75, hr * 1.7, hr * 0.62) * (YN < hy - hr * 0.62)
        cv.shape(m, hatc, bevel=0.004, gloss=0.3, shadow=0, outline=0.5, ow=ow)
    elif hat == 'tallcap':
        m = poly([(hx - hr * 0.55, hy - hr * 0.55), (hx - hr * 0.42, hy - hr * 2.1), (hx + hr * 0.42, hy - hr * 2.1), (hx + hr * 0.55, hy - hr * 0.55)])
        cv.shape(union(m, ell(hx, hy - hr * 0.55, hr * 0.85, hr * 0.3)), hatc, bevel=0.003, gloss=0.3, shadow=0, outline=0.5, ow=ow)
    elif hat == 'cap':
        m = union(ell(hx, hy - hr * 0.4, hr * 1.02, hr * 0.75) * (YN < hy - hr * 0.3),
                  rect(min(hx, hx + d * hr * 1.5), hy - hr * 0.45, max(hx, hx + d * hr * 1.5), hy - hr * 0.25))
        cv.shape(m, hatc, bevel=0.003, gloss=0.3, shadow=0, outline=0.4, ow=ow)
    elif hat == 'hood':
        m = clip01(ell(hx - d * hr * 0.15, hy - hr * 0.05, hr * 1.25, hr * 1.25) - ell(hx + d * hr * 0.3, hy + hr * 0.1, hr * 0.85, hr * 0.95))
        cv.shape(m, hatc, bevel=0.003, gloss=0.2, shadow=0, outline=0.45, ow=ow)
    elif hat == 'bonnet':
        m = ell(hx - d * hr * 0.25, hy - hr * 0.2, hr * 1.15, hr * 1.0) * (XN * d < (hx + d * hr * 0.35) * d)
        cv.shape(m, hatc, bevel=0.003, gloss=0.2, shadow=0, outline=0.45, ow=ow)


def seated(cv, x, seat, s, d=1, coat='#7a5a3a', skin='#c8916a', hair='#2a1a10', legs=None, robe=None, lean=0.0,
           hand=None, beard=None, hat=None, hatc='#1e1e24', wig=False, sh=0.25, ol=0.55, shin=True):
    """Person sitting on a seat whose top is `seat`, facing d, s = standing height. Returns (hand, head centre, r)."""
    bv = max(0.003, s * 0.03)
    ow = mw(0.006, 0.004)
    hip = (x, seat - s * 0.07)
    shx = x + d * (0.03 + lean * 0.3) * s
    shy = seat - s * (0.43 - lean * 0.06)
    knee = (x + d * s * 0.22, seat - s * 0.075)
    foot = (x + d * s * 0.25, seat + s * 0.21)
    legc = _or(robe, legs, darken(coat, 0.35))
    lm = line([hip, knee, foot] if shin else [hip, knee], s * 0.095)
    cv.shape(lm, legc, bevel=bv, gloss=0.15, shadow=sh, outline=ol, ow=ow)
    tor = union(poly([(x - s * 0.085, seat - s * 0.03), (x + s * 0.085, seat - s * 0.03), (shx + s * 0.075, shy), (shx - s * 0.075, shy)]),
                ell(shx, shy + s * 0.01, s * 0.08, s * 0.03), ell(x, seat - s * 0.05, s * 0.09, s * 0.045))
    cv.shape(tor, _or(robe, coat), bevel=bv, gloss=0.2, shadow=sh, outline=ol, ow=ow)
    hr = s * 0.085
    hx, hy = shx + d * s * (0.02 + lean * 0.1), shy - s * 0.085
    sp = (shx + d * s * 0.02, shy + s * 0.025)
    hand = hand or (shx + d * s * 0.2, shy + s * 0.22)
    el = (sp[0] + d * s * 0.03 + (hand[0] - sp[0]) * 0.25, max(sp[1], hand[1]) + s * 0.02 if hand[1] > sp[1] else (sp[1] + hand[1]) / 2 + s * 0.08)
    am = line([sp, el, hand], s * 0.07)
    cv.shape(am, _or(robe, coat), bevel=bv, gloss=0.2, shadow=sh * 0.5, outline=ol * 0.9, ow=ow)
    cv.shape(KP.hand_at(hand[0], hand[1], s * 0.038), skin, bevel=0.003, shadow=0, outline=0.35, ow=ow * 0.7)
    cv.shape(KP.peg_m(hx, hy, hr, d), skin, bevel=max(0.003, hr * 0.4), gloss=0.2, shadow=0, outline=0.45, ow=ow * 0.8)
    KP.peg_face(cv, hx, hy, hr, d, skin, hair)
    _headwear(cv, hx, hy, hr, d, hair, hat, hatc, beard, wig, skin)
    return hand, (hx, hy), hr


def kneel(cv, cx, base, s, d=1, coat='#7a5a3a', skin='#c89a74', hair='#3a2a1c', legs=None, arm=(60, 60), hat=None,
          hatc='#1e1e24', robe=None, sh=0.25):
    """A person kneeling on one knee, facing d. Returns the hand."""
    bv = max(0.003, s * 0.03)
    ow = mw(0.006, 0.004)
    hip = (cx, base - 0.30 * s)
    lc = _or(robe, legs, darken(coat, 0.35))
    m = union(line([(cx - d * 0.02 * s, base - 0.03 * s), (cx - d * 0.26 * s, base - 0.03 * s)], 0.08 * s),
              line([hip, (cx - d * 0.02 * s, base - 0.04 * s)], 0.09 * s),
              line([hip, (cx + d * 0.22 * s, base - 0.30 * s), (cx + d * 0.22 * s, base - 0.03 * s)], 0.085 * s))
    cv.shape(m, lc, bevel=bv, gloss=0.2, shadow=sh, outline=0.55, ow=ow)
    torso = poly([(cx - 0.075 * s, base - 0.27 * s), (cx + 0.075 * s, base - 0.27 * s), (cx + d * 0.03 * s + 0.075 * s, base - 0.66 * s),
                  (cx + d * 0.03 * s - 0.075 * s, base - 0.66 * s)])
    shp = (cx + d * 0.05 * s, base - 0.63 * s)
    r1 = math.radians(arm[0])
    el = (shp[0] + d * math.sin(r1) * 0.18 * s, shp[1] + math.cos(r1) * 0.18 * s)
    r2 = math.radians(arm[1])
    hand = (el[0] + d * math.sin(r2) * 0.16 * s, el[1] + math.cos(r2) * 0.16 * s)
    cv.shape(torso, _or(robe, coat), bevel=bv, gloss=0.2, shadow=0.2, outline=0.55, ow=ow)
    cv.shape(line([shp, el, hand], 0.065 * s), _or(robe, coat), bevel=bv, gloss=0.2, shadow=0.1, outline=0.5, ow=ow)
    hx, hy = cx + d * 0.06 * s, base - 0.75 * s
    hr = 0.085 * s
    cv.shape(KP.hand_at(hand[0], hand[1], 0.038 * s), skin, bevel=0.003, shadow=0, outline=0.35)
    KP.far_hand(cv, m, skin)
    cv.shape(KP.peg_m(hx, hy, hr, d), skin, bevel=max(0.003, hr * 0.4), gloss=0.2, shadow=0, outline=0.45, ow=ow * 0.8)
    KP.peg_face(cv, hx, hy, hr, d, skin, hair)
    _headwear(cv, hx, hy, hr, d, hair, hat, hatc, None, False, skin)
    return hand


def open_book(cv, cx, yt, yb, w, cover='#5a2418', pages='#f2e6c8', thick=0.05, rows=7, ink='#3a2a20', ink_a=0.55,
              ruled=None, margin=(0.12, 0.08), hump=0.04, lw=None):
    """Open book seen from the front and a little above. Returns dict with helpers to place things on the pages."""
    lw = lw or mw(0.011, 0.006)
    out = {}
    pg = []
    for sg in (-1, 1):
        P0, P1, P2 = (cx, yt + 0.03), (cx + sg * w * 0.18, yt - hump), (cx + sg * w / 2, yt)
        Q0, Q1, Q2 = (cx, yb + 0.02), (cx + sg * w * 0.18, yb - hump * 0.8), (cx + sg * w / 2, yb)
        top, bot = bez(P0, P1, P2, 24), bez(Q0, Q1, Q2, 24)
        pg.append((top, bot))
    # cover and page block
    cvm = Z()
    blk = Z()
    for (top, bot) in pg:
        sg = 1 if top[-1][0] > cx else -1
        n_ = len(top) - 1
        te = [(x + sg * 0.022 * i / n_, y + 0.02) for i, (x, y) in enumerate(top)]
        be = [(x + sg * 0.022 * i / n_, y + thick + 0.022) for i, (x, y) in enumerate(bot)]
        cvm = union(cvm, poly(te + be[::-1]))
        blk = union(blk, poly(bot + [(x, y + thick) for (x, y) in bot[::-1]]))
    cv.shape(cvm, cover, bevel=0.016, gloss=0.25, shadow=0.45, outline=0.6)
    cv.shape(blk, darken(pages, 0.12), bevel=0.006, gloss=0.1, shadow=0, outline=0.5)
    ls = []
    for (top, bot) in pg:
        for k in range(1, 5):
            ls.append([(x, y + thick * k / 5.0) for (x, y) in bot])
    cv.mul(lines(ls, mw(0.004, 0.002)) * blk, 0.25)
    for (top, bot) in pg:
        pm = poly(top + bot[::-1])
        cv.shape(pm, pages, bevel=0.025, depth=0.8, gloss=0.15, shadow=0.12, outline=0.5)
    cv.mul(blur(rect(cx - 0.012, yt, cx + 0.012, yb + 0.03), 0.01), 0.45)

    def at(sg, t, f):
        top, bot = pg[0] if sg < 0 else pg[1]
        i = int(round(t * 24))
        return (top[i][0] * (1 - f) + bot[i][0] * f, top[i][1] * (1 - f) + bot[i][1] * f)
    out['at'] = at
    tl = []
    rl = []
    for sg in (-1, 1):
        for r in range(rows):
            f = margin[0] + (1 - margin[0] - margin[1]) * (r + 0.5) / rows
            t1 = 0.9 - (0.25 if (r == rows - 1) else 0.0)
            tl.append([at(sg, t, f) for t in np.linspace(0.12, t1, 8)])
            if ruled:
                rl.append([at(sg, t, f + 0.045) for t in np.linspace(0.06, 0.96, 8)])
    if ruled:
        cv.over(ruled, lines(rl, mw(0.005, 0.003)) * 0.6)
    if rows:
        cv.over(ink, lines(tl, lw) * ink_a)
    out['pages'] = pg
    return out


# ============================================================== TECHNOLOGIES
@reg
def hz_tech_scribal_schools():
    cv = Canvas(71001)
    bg(cv, '#3e60b8', '#0a163e', fibre=0.05)
    c = (0.47, 0.46)
    A = -7

    def R(m):
        return rot(m, A, *c)
    tab = R(rrect(0.17, 0.14, 0.79, 0.80, 0.11))
    cv.shape(tab, vgrad('#e0a06c', '#94502a', 0.14, 0.8), bevel=0.085, depth=1.1, gloss=0.18, shadow=0.55, outline=0.65,
             sh_off=(0.02, 0.03), sh_blur=0.03)
    n = noise(cv.rng, 26, 2)
    cv.img = clip01(cv.img * (1 + (n[..., None] - 0.5) * 0.16 * tab[..., None]))
    rng = cv.rng
    wp, wl, rul = [], [], []
    for r in range(5):
        y = 0.215 + r * 0.108
        rul.append((0.23, y + 0.078, 0.73, y + 0.086))
        x = 0.255
        while x < 0.70:
            k = rng.random()
            if k < 0.45:
                wp.append([(x - 0.019, y + 0.012), (x + 0.019, y + 0.012), (x, y + 0.036)])
                wl.append(((x, y + 0.025), (x, y + 0.066)))
                x += 0.036
            elif k < 0.85:
                wp.append([(x - 0.012, y + 0.02), (x - 0.012, y + 0.058), (x + 0.014, y + 0.039)])
                wl.append(((x, y + 0.039), (x + 0.042, y + 0.039)))
                x += 0.062
            else:
                wp.append([(x - 0.014, y + 0.03), (x + 0.012, y + 0.018), (x + 0.004, y + 0.05)])
                x += 0.032
            if rng.random() < 0.22:
                x += 0.03
    cv.shape(R(rects(rul)), '#a05a32', bevel=0.004, depth=-1.0, gloss=0, shadow=0, outline=0, grad=0)
    wm = clip01(union(polys(wp), lines(wl, 0.011))) * tab
    cv.shape(R(wm), '#6a3214', bevel=0.007, depth=-1.3, gloss=0, shadow=0, outline=0, grad=0)
    # the cut reed stylus across the lower right corner
    p0, p1 = np.array([0.42, 0.885]), np.array([0.90, 0.50])
    t = (p1 - p0) / np.linalg.norm(p1 - p0)
    nrm = np.array([-t[1], t[0]])
    hw = 0.03
    a, b = p0 + t * 0.07, p1
    body = poly([tuple(a + nrm * hw), tuple(b + nrm * hw), tuple(b - nrm * hw), tuple(a - nrm * hw)])
    tip = poly([tuple(a + nrm * hw), tuple(p0 - nrm * hw * 0.3), tuple(a - nrm * hw)])
    st = union(body, tip)
    cv.shape(st, hgrad('#f4e4a0', '#c8a85a', 0.42, 0.9), bevel=0.02, gloss=0.45, shadow=0.55, outline=0.65, sh_off=(0.015, 0.025))
    for f in (0.42, 0.78):
        q = p0 + t * f * np.linalg.norm(p1 - p0)
        cv.shape(line([tuple(q + nrm * hw * 1.05), tuple(q - nrm * hw * 1.05)], 0.014), '#a8883e', bevel=0.005, shadow=0, outline=0.3, gloss=0.3)
    cv.add('#ffffff', line([tuple(a + nrm * hw * 0.45 + t * 0.03), tuple(b + nrm * hw * 0.45 - t * 0.02)], 0.008) * 0.45)
    return fin(cv, 'azure')


@reg
def hz_tech_academies():
    cv = Canvas(71002)
    bg(cv, '#b8563c', '#3c1208', fibre=0.05)
    M = '#f4eee2'
    cv.shape(rect(0.35, 0.29, 0.65, 0.97), hgrad('#fffaf0', '#a29a8e', 0.35, 0.65), bevel=0.02, gloss=0.2, shadow=0.45, outline=0.55)
    cv.mul(rects([(0.35 + 0.3 * (k + 0.5) / 6 - 0.006, 0.31, 0.35 + 0.3 * (k + 0.5) / 6 + 0.006, 0.97) for k in range(6)]), 0.16)
    cv.shape(rrect(0.29, 0.25, 0.71, 0.325, 0.03), M, bevel=0.022, shadow=0.35)
    cv.shape(rrect(0.15, 0.165, 0.85, 0.275, 0.045), M, bevel=0.028, shadow=0.4)
    for vx, sg in ((0.205, 1), (0.795, -1)):
        vy = 0.262
        cv.shape(ell(vx, vy, 0.088), M, bevel=0.032, gloss=0.3, shadow=0.4, outline=0.55)
        sp = []
        for i in range(90):
            th = i / 89.0 * 2.3 * 2 * math.pi
            r = 0.078 * (1 - i / 89.0 * 0.86)
            sp.append((vx + sg * r * math.cos(th + math.pi), vy + r * math.sin(th + math.pi)))
        cv.shape(line(sp, 0.013), '#b4a892', bevel=0.004, depth=-1, shadow=0, outline=0, gloss=0)
        cv.shape(ell(vx, vy, 0.016), '#e2dacb', bevel=0.007, shadow=0, outline=0.35)
    cv.shape(rect(0.15, 0.11, 0.85, 0.172), M, bevel=0.012, shadow=0.35)
    # olive branch (behind the scroll)
    stem = bez((0.13, 0.86), (0.46, 0.74), (0.88, 0.40))
    cv.shape(line(stem, 0.016), '#6a5a3a', bevel=0.005, shadow=0.35, outline=0.55)
    lv_back, lv_front = [], []
    for i, tt in enumerate(np.linspace(0.08, 0.98, 11)):
        j = int(tt * 24)
        x, y = stem[j]
        dx, dy = stem[min(24, j + 1)][0] - stem[max(0, j - 1)][0], stem[min(24, j + 1)][1] - stem[max(0, j - 1)][1]
        base_ang = math.degrees(math.atan2(dy, dx))
        ang = base_ang + (-48 if i % 2 == 0 else 48)
        L = 0.15 if i < 10 else 0.12
        (lv_front if (i in (0, 1, 9, 10)) else lv_back).append(leafp(x, y, L, ang, 0.32))
    cv.shape(polys(lv_back), vgrad('#a0b860', '#5a7a2a', 0.4, 0.9), bevel=0.012, gloss=0.25, shadow=0.35, outline=0.6)
    cv.shape(ells([(0.62, 0.50, 0.026, 0.021), (0.70, 0.46, 0.024, 0.019)]), '#3e2440', bevel=0.012, gloss=0.7, shadow=0.3, outline=0.6)
    # the scroll, half unrolled
    cc = (0.5, 0.63)
    A = -9
    sheet = poly(rp([(0.24, 0.535), (0.74, 0.535), (0.74, 0.725), (0.24, 0.725)], A, cc))
    cv.shape(sheet, '#f0e2ba', bevel=0.01, gloss=0.1, shadow=0.45, outline=0.55)
    tl = [rp([(0.31, y), (0.69 - (0.12 if k == 4 else 0.0), y)], A, cc) for k, y in enumerate(np.linspace(0.57, 0.69, 5))]
    cv.mul(lines(tl, 0.012) * sheet, 0.42)
    for (x0, x1, y0, y1) in ((0.13, 0.26, 0.50, 0.76), (0.72, 0.80, 0.52, 0.74)):
        rm = poly(rp([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], A, cc))
        cv.shape(rm, hgrad('#fff4d8', '#b8a072', x0 - 0.02, x1 + 0.02), bevel=(x1 - x0) * 0.45, depth=1.4, gloss=0.35, shadow=0.4, outline=0.6)
        for yy in (y0 - 0.025, y1 + 0.025):
            (kx, ky), = rp([((x0 + x1) / 2, yy)], A, cc)
            cv.shape(ell(kx, ky, 0.022, 0.02), '#7a4a26', bevel=0.01, gloss=0.4, shadow=0.2, outline=0.55)
    cv.shape(polys(lv_front), vgrad('#a8c068', '#5a7a2a', 0.4, 0.9), bevel=0.012, gloss=0.25, shadow=0.3, outline=0.6)
    return fin(cv, 'azure')


@reg
def hz_tech_monasticism():
    cv = Canvas(71003)
    bg(cv, '#74767c', '#202226', cy=0.3, fibre=0.03)
    cv.mul(lines([((0.0, y), (1.0, y)) for y in (0.17, 0.33, 0.49)] +
                 [((x, y0), (x, y0 + 0.16)) for (x, y0) in ((0.3, 0.01), (0.7, 0.01), (0.12, 0.17), (0.52, 0.17), (0.9, 0.17), (0.32, 0.33), (0.74, 0.33))], 0.008), 0.18)
    # bronze oil lamp behind the book
    B = '#c8923a'
    cv.shape(ring(0.36, 0.305, 0.05, 0.042, 0.022), B, bevel=0.009, gloss=0.5, shadow=0.35, outline=0.6)
    lamp = union(ell(0.56, 0.34, 0.19, 0.08), poly([(0.66, 0.295), (0.84, 0.285), (0.88, 0.305), (0.84, 0.33), (0.68, 0.385)]),
                 ell(0.85, 0.307, 0.038, 0.028), ell(0.56, 0.415, 0.075, 0.024))
    cv.shape(lamp, vgrad('#f4c868', '#7a4a18', 0.26, 0.43), bevel=0.035, gloss=0.6, shadow=0.45, outline=0.65)
    cv.shape(ell(0.56, 0.297, 0.045, 0.015), '#3a2410', bevel=0.004, depth=-1, shadow=0, outline=0.3)
    flame2(cv, 0.865, 0.285, 0.2, ang=6, glow=1.2)
    # the manuscript
    bk = open_book(cv, 0.48, 0.505, 0.775, 0.78, cover='#5a1c14', pages='#f2e4c0', thick=0.055, rows=6, ink='#2a1810', margin=(0.14, 0.1))
    at = bk['at']
    q = [at(-1, 0.56, 0.14), at(-1, 0.84, 0.14), at(-1, 0.84, 0.46), at(-1, 0.56, 0.46)]
    im = poly(q)
    cv.shape(im, '#b81e24', bevel=0.008, gloss=0.3, shadow=0, outline=0.4)
    cv.over('#f0c040', edge(im, 0.012) * 0.95)
    cx_, cy_ = np.mean([p[0] for p in q]), np.mean([p[1] for p in q])
    cv.over('#f6d060', arc(cx_, cy_, 0.04, 0.045, 200, 520, 0.013) * im)
    cv.over('#4a7a3a', ell(cx_ + 0.008, cy_ - 0.005, 0.012) * im)
    # warm light on the pages
    d = np.sqrt((XN - 0.85) ** 2 + (YN - 0.25) ** 2)
    cv.add('#ffb050', clip01(1 - d / 0.75) ** 2 * 0.28)
    return fin(cv, 'azure')


@reg
def hz_tech_reformation():
    cv = Canvas(71004)
    bg(cv, '#d0ac56', '#5a4210', fibre=0.05)
    g = grain_v(cv)
    for i, (x0, x1, c) in enumerate(((0.19, 0.40, '#5e3c22'), (0.40, 0.60, '#4e321c'), (0.60, 0.81, '#5a3a20'))):
        m = rect(x0 + 0.003, -0.02, x1 - 0.003, 1.02)
        col = full3(c) * (0.72 + 0.5 * g[..., None])
        cv.shape(m, col, bevel=0.012, gloss=0.12, shadow=0.5, outline=0.6)
    cv.mul(ells([(0.29, 0.44, 0.018, 0.03), (0.71, 0.80, 0.02, 0.028)]), 0.5)
    # iron strap with rivets
    cv.shape(rect(0.17, 0.075, 0.83, 0.125), '#4a4c52', bevel=0.012, gloss=0.4, shadow=0.45, outline=0.6)
    cv.shape(ells([(x, 0.10, 0.012, 0.012) for x in (0.24, 0.5, 0.76)]), '#7a7e86', bevel=0.007, gloss=0.6, shadow=0.2, outline=0.4)
    # the printed sheet
    cc = (0.51, 0.45)
    A = -4
    sh = poly(rp([(0.28, 0.20), (0.74, 0.20), (0.75, 0.73), (0.27, 0.72)], A, cc))
    cv.shape(sh, vgrad('#fbf6ea', '#e6dcc4', 0.2, 0.73), bevel=0.012, gloss=0.08, shadow=0.55, outline=0.55, sh_off=(0.015, 0.02))
    tl = []
    tl.append(rp([(0.34, 0.285), (0.68, 0.285)], A, cc))
    for k, y in enumerate(np.arange(0.345, 0.69, 0.031)):
        x1 = 0.69 - (0.0 if k % 4 != 3 else 0.14)
        tl.append(rp([(0.33, y), (x1, y)], A, cc))
    cv.over('#141010', lines(tl[1:], mw(0.014, 0.008)) * sh * 0.85)
    cv.over('#141010', lines(tl[:1], mw(0.026, 0.016)) * sh * 0.9)
    # the nail
    cv.mul(blur(ell(0.522, 0.252, 0.04), 0.012), 0.35)
    cv.shape(ell(0.51, 0.24, 0.036), rgrad(0.495, 0.225, 0.05, '#c8ccd2', '#44484e'), bevel=0.02, gloss=0.7, shadow=0.3, outline=0.7)
    # the hammer beneath
    hc = (0.66, 0.80)
    hdl = line([(0.16, 0.90), (0.64, 0.82)], 0.055)
    cv.shape(hdl, hgrad('#e0b070', '#8a5a2c', 0.16, 0.64), bevel=0.022, gloss=0.4, shadow=0.55, outline=0.7)
    hc = (0.665, 0.815)
    hm = union(poly(rp([(0.625, 0.725), (0.705, 0.725), (0.705, 0.86), (0.625, 0.86)], -10, hc)),
               poly(rp([(0.615, 0.855), (0.715, 0.855), (0.712, 0.905), (0.618, 0.905)], -10, hc)),
               poly(rp([(0.635, 0.73), (0.695, 0.73), (0.71, 0.665), (0.665, 0.69), (0.62, 0.665)], -10, hc)))
    cv.shape(hm, hgrad('#d0d4dc', '#4a4e56', 0.6, 0.73), bevel=0.02, gloss=0.6, shadow=0.5, outline=0.75)
    return fin(cv, 'azure')


@reg
def hz_tech_scientific_societies():
    cv = Canvas(71005)
    bg(cv, '#2e8452', '#082416', fibre=0.03)
    BR = '#d8a840'
    # walnut base
    cv.shape(rrect(0.09, 0.78, 0.91, 0.90, 0.02), vgrad('#7a4a26', '#3a1e0c', 0.78, 0.9), bevel=0.02, gloss=0.35, shadow=0.55, outline=0.65)
    # pipe from the cylinder to the plate
    cv.shape(rect(0.36, 0.735, 0.70, 0.765), hgrad('#f0cc70', '#a07020', 0.36, 0.7), bevel=0.012, gloss=0.6, shadow=0.35, outline=0.6)
    # pump cylinder with rack and crank
    cv.shape(rect(0.675, 0.13, 0.705, 0.30), '#8a8e96', bevel=0.008, gloss=0.5, shadow=0.35, outline=0.6)
    cv.mul(rects([(0.69, y, 0.705, y + 0.008) for y in np.arange(0.14, 0.29, 0.02)]), 0.4)
    cyl = rect(0.62, 0.27, 0.76, 0.78)
    cv.shape(cyl, hgrad('#ffe08a', '#8a5a14', 0.6, 0.78), bevel=0.04, depth=1.4, gloss=0.7, shadow=0.5, outline=0.65, grad=0)
    for y in (0.27, 0.52, 0.76):
        cv.shape(rect(0.605, y - 0.02, 0.775, y + 0.02), hgrad('#fff0b0', '#9a6a1c', 0.6, 0.78), bevel=0.012, gloss=0.7, shadow=0.2, outline=0.55, grad=0)
    cv.shape(ell(0.69, 0.235, 0.05), '#b88a30', bevel=0.02, gloss=0.6, shadow=0.35, outline=0.6)
    cv.shape(line([(0.69, 0.235), (0.86, 0.165)], 0.022), '#a8aeb8', bevel=0.008, gloss=0.6, shadow=0.35, outline=0.6)
    cv.shape(rrect(0.845, 0.12, 0.885, 0.20, 0.018), '#3a2414', bevel=0.012, gloss=0.4, shadow=0.3, outline=0.6)
    cv.shape(ell(0.69, 0.235, 0.016), '#5a3a14', bevel=0.006, shadow=0, outline=0.4)
    # brass plate on its pedestal
    cv.shape(rect(0.31, 0.71, 0.41, 0.79), hgrad('#f0cc70', '#8a5a14', 0.31, 0.41), bevel=0.014, gloss=0.5, shadow=0.4, outline=0.6)
    cv.shape(ell(0.36, 0.705, 0.25, 0.05), vgrad('#ffe8a0', '#a07020', 0.66, 0.75), bevel=0.02, gloss=0.7, shadow=0.45, outline=0.65)
    # the glass bell jar
    jar = union(ell(0.36, 0.43, 0.175, 0.20) * band(-1, 0.43), rect(0.185, 0.425, 0.535, 0.695), ell(0.36, 0.215, 0.032, 0.03))
    cv.over('#aee8c8', jar * 0.14)
    cv.add('#ffffff', rrect(0.215, 0.33, 0.25, 0.64, 0.016) * 0.55)
    cv.add('#ffffff', arc(0.36, 0.43, 0.14, 0.165, 205, 255, 0.016) * 0.6)
    cv.add('#ffffff', rect(0.47, 0.42, 0.485, 0.66) * 0.22)
    glass(cv, jar, '#e8fff4', a=0.06, rim=0.7, ol=0.75, lw=0.014)
    cv.shape(ell(0.36, 0.215, 0.032, 0.03), '#d8f4ff', bevel=0.012, gloss=0.9, shadow=0, outline=0.6)
    cv.shape(ring(0.36, 0.693, 0.175, 0.016, 0.012), '#f2fff8', bevel=0.004, shadow=0, outline=0.35, gloss=0.5)
    return fin(cv, 'azure')


@reg
def hz_tech_encyclopedism():
    cv = Canvas(71006)
    bg(cv, '#3e58c4', '#0a1244', fibre=0.03)
    G = '#f4c850'
    # spine
    sp = poly([(0.19, 0.135), (0.31, 0.10), (0.31, 0.90), (0.19, 0.865)])
    cv.shape(sp, hgrad('#5a3418', '#3a1e0c', 0.19, 0.31), bevel=0.03, depth=1.3, gloss=0.4, shadow=0.55, outline=0.65)
    for y in (0.27, 0.42, 0.57, 0.72):
        cv.shape(poly([(0.19, y + 0.01), (0.31, y - 0.005), (0.31, y + 0.022), (0.19, y + 0.035)]), G, bevel=0.008, gloss=0.7, shadow=0.15, outline=0.45)
    # cover (a little narrower at the far edge: seen from the spine side)
    cov = poly([(0.31, 0.10), (0.82, 0.12), (0.82, 0.88), (0.31, 0.90)])
    cv.shape(cov, vgrad('#7a4626', '#3e200e', 0.1, 0.9), bevel=0.025, gloss=0.3, shadow=0.55, outline=0.65)
    lt = noise(cv.rng, 30, 2)
    cv.img = clip01(cv.img * (1 + (lt[..., None] - 0.5) * 0.18 * cov[..., None]))
    cv.shape(poly([(0.82, 0.125), (0.845, 0.135), (0.845, 0.865), (0.82, 0.875)]), '#efe2c0', bevel=0.004, gloss=0.1, shadow=0.2, outline=0.5)
    # gold tooling: a double border
    fr = sub(poly([(0.37, 0.155), (0.77, 0.168), (0.77, 0.832), (0.37, 0.845)]), poly([(0.385, 0.17), (0.755, 0.182), (0.755, 0.818), (0.385, 0.83)]))
    cv.shape(fr, G, bevel=0.004, gloss=0.6, shadow=0, outline=0.3)
    # the tree of knowledge: trunk, three branches, three crowns, roots
    tx = 0.57
    tr = union(poly([(tx - 0.03, 0.73), (tx - 0.018, 0.52), (tx + 0.018, 0.52), (tx + 0.03, 0.73)]),
               line(bez((tx - 0.01, 0.55), (tx - 0.08, 0.50), (tx - 0.12, 0.40)), 0.024),
               line([(tx, 0.55), (tx, 0.33)], 0.026),
               line(bez((tx + 0.01, 0.55), (tx + 0.08, 0.50), (tx + 0.12, 0.40)), 0.024),
               line(bez((tx - 0.02, 0.72), (tx - 0.06, 0.75), (tx - 0.11, 0.77)), 0.016),
               line(bez((tx + 0.02, 0.72), (tx + 0.06, 0.75), (tx + 0.11, 0.77)), 0.016),
               ell(tx - 0.125, 0.355, 0.07), ell(tx, 0.285, 0.08), ell(tx + 0.125, 0.355, 0.07))
    cv.shape(tr, rgrad(0.5, 0.3, 0.5, '#fff0a0', '#c08a20'), bevel=0.014, depth=1.2, gloss=0.8, shadow=0.35, outline=0.5)
    cv.shape(rect(0.42, 0.775, 0.72, 0.79), G, bevel=0.004, gloss=0.6, shadow=0, outline=0.3)
    return fin(cv, 'azure')


@reg
def hz_tech_research_universities():
    cv = Canvas(71007)
    bg(cv, '#b02a40', '#300610', fibre=0.0)
    open_book(cv, 0.5, 0.60, 0.80, 0.84, cover='#1e2a44', pages='#f6eedc', thick=0.035, rows=0, ruled='#5a8ad0',
              margin=(0.05, 0.05), hump=0.035)
    bk_lines = []
    # flask
    fx, fy, fr = 0.5, 0.455, 0.17
    sph = ell(fx, fy, fr)
    neck = rect(fx - 0.04, 0.12, fx + 0.04, fy - fr + 0.03)
    fl = union(sph, neck)
    cv.mul(blur(shift(ell(fx, 0.635, 0.13, 0.025), 0.01, 0.0), 0.012), 0.4)
    liq = sph * band(fy + 0.01, 2)
    cv.over('#1e7cf0', liq * 0.92)
    cv.over('#8ad0ff', ell(fx, fy + 0.012, fr * 0.985, 0.022) * 0.85)
    cv.add('#ffffff', blur(ell(fx + 0.05, fy + 0.10, 0.04, 0.02), 0.01) * 0.25)
    glass(cv, fl, '#f0f8ff', a=0.1, rim=0.75, ol=0.8, lw=0.016)
    cv.shape(rrect(fx - 0.052, 0.105, fx + 0.052, 0.14, 0.012), '#f2f8ff', bevel=0.01, gloss=0.7, shadow=0, outline=0.6)
    cv.add('#ffffff', arc(fx, fy, fr * 0.78, fr * 0.78, 200, 250, 0.02) * 0.75)
    cv.add('#ffffff', rect(fx - 0.028, 0.16, fx - 0.016, 0.28) * 0.5)
    for (bx, by, br) in ((0.46, 0.55, 0.012), (0.53, 0.52, 0.009), (0.50, 0.58, 0.007)):
        cv.add('#ffffff', ring(bx, by, br, br, 0.005) * 0.6)
    return fin(cv, 'azure')


@reg
def hz_tech_pedagogy():
    cv = Canvas(71008)
    bg(cv, '#86c060', '#2a5a1e', cy=0.4)
    g = grain_h(cv, 0.05, 0.003)
    wood = lambda c: full3(c) * (0.9 + 0.2 * g[..., None])
    # the cube
    front = poly([(0.24, 0.56), (0.58, 0.56), (0.58, 0.89), (0.24, 0.89)])
    top = poly([(0.24, 0.56), (0.37, 0.475), (0.71, 0.475), (0.58, 0.56)])
    side = poly([(0.58, 0.56), (0.71, 0.475), (0.71, 0.805), (0.58, 0.89)])
    cv.mul(blur(shift(union(front, side), 0.025, 0.02), 0.03), 0.5)
    cv.shape(side, wood('#b07c44'), bevel=0.012, gloss=0.2, shadow=0, outline=0.6)
    cv.shape(top, wood('#f0cc8c'), bevel=0.012, gloss=0.3, shadow=0, outline=0.6, grad=0)
    cv.shape(front, wood('#dcaa6a'), bevel=0.014, gloss=0.25, shadow=0, outline=0.6)
    # the cylinder standing on it
    cx, rx, ry = 0.475, 0.115, 0.04
    yb, yt = 0.525, 0.31
    cv.mul(blur(ell(cx + 0.02, yb + 0.005, rx * 1.05, ry), 0.012), 0.45)
    body = union(rect(cx - rx, yt, cx + rx, yb), ell(cx, yb, rx, ry))
    cv.shape(body, hgrad('#f6d49a', '#a07038', cx - rx, cx + rx), bevel=0.02, gloss=0.3, shadow=0, outline=0.6, grad=0)
    cv.shape(ell(cx, yt, rx, ry), '#f8dcaa', bevel=0.012, gloss=0.35, shadow=0, outline=0.6)
    # the red ball on top
    by = yt - 0.105
    cv.mul(blur(ell(cx + 0.015, yt, 0.08, 0.025), 0.01), 0.5)
    cv.shape(ell(cx, by, 0.11), rgrad(cx - 0.04, by - 0.045, 0.16, '#ff7060', '#a80c10'), bevel=0.06, depth=1.3, gloss=0.6, shadow=0, outline=0.6, grad=0)
    return fin(cv, 'azure')


@reg
def hz_tech_big_science():
    cv = Canvas(71009)
    bg(cv, '#262040', '#050408', cy=0.5)
    cx, cy = 0.5, 0.5
    cv.shape(ell(cx, cy, 0.41), rgrad(0.42, 0.40, 0.6, '#b4bcc8', '#4a505a'), bevel=0.04, gloss=0.6, shadow=0.55, outline=0.7, grad=0)
    cv.shape(ells([(cx + 0.37 * math.cos(a), cy + 0.37 * math.sin(a), 0.014, 0.014) for a in np.linspace(0, 2 * math.pi, 17)[:-1]]),
             '#d8dde4', bevel=0.007, gloss=0.6, shadow=0.2, outline=0.5)
    cv.shape(ell(cx, cy, 0.33), '#18141e', bevel=0.02, depth=-1.2, gloss=0, shadow=0, outline=0.5)
    gap = 0.018
    dl = pie(cx - gap, cy, 0.30, 90, 270)
    dr = pie(cx + gap, cy, 0.30, 270, 450)
    for m in (dl, dr):
        cv.shape(m, rgrad(0.4, 0.4, 0.45, '#9aa2b0', '#4a4e5a'), bevel=0.02, gloss=0.45, shadow=0.3, outline=0.6, grad=0)
    cv.glow(rect(cx - gap, cy - 0.30, cx + gap, cy + 0.30), '#b060ff', 0.03, 1.0)
    cv.add('#d8a8ff', rect(cx - gap * 0.6, cy - 0.29, cx + gap * 0.6, cy + 0.29) * 0.7)
    # spiral beam path
    pts = []
    turns = 3.2
    for i in range(240):
        th = i / 239.0 * turns * 2 * math.pi
        r = 0.012 + 0.255 * (i / 239.0)
        pts.append((cx + r * math.cos(th), cy + r * math.sin(th)))
    ex, ey = pts[-1]
    a = turns * 2 * math.pi
    tx, ty = -math.sin(a), math.cos(a)
    # leave tangentially, then out through the port
    pts += [(ex + tx * 0.05, ey + ty * 0.05)]
    beam = line(pts, 0.012)
    out = line([pts[-1], (0.91, 0.70)], 0.014)
    cv.glow(union(beam, out), '#a050ff', 0.025, 1.2)
    cv.add('#e8d0ff', union(beam, out) * 0.9)
    cv.add('#ffffff', line(pts, 0.005) * 0.8)
    glowdot(cv, cx, cy, 0.022, '#e0b0ff', g=3.0)
    return fin(cv, 'azure')


@reg
def hz_tech_open_knowledge():
    cv = Canvas(71010)
    bg(cv, '#2a3e86', '#060a22', cy=0.3)
    W_ = '#f6eedc'
    tops = []
    for (bx, ang, sg) in ((0.31, -11, 1), (0.69, 11, -1)):
        m = rot(rrect(bx - 0.065, 0.36, bx + 0.065, 0.95, 0.02), ang, bx, 0.92)
        cv.shape(m, hgrad(lighten(W_, 0.3), '#c8b898', bx - 0.07 + sg * 0.0, bx + 0.07), bevel=0.04, depth=1.2, gloss=0.4, shadow=0.45, outline=0.6, grad=0)
        (tx, ty), = rp([(bx, 0.36)], -ang, (bx, 0.92))
        tops.append((tx, ty, ang))
        # wax drips at the rim
        dm = union(*[rot(rrect(bx + dx - 0.012, 0.355, bx + dx + 0.012, 0.36 + L, 0.012), ang, bx, 0.92) for (dx, L) in ((-0.045, 0.07), (0.02, 0.11), (0.05, 0.05))])
        cv.shape(dm, W_, bevel=0.01, gloss=0.5, shadow=0.15, outline=0.45)
        cv.shape(rot(ell(bx, 0.36, 0.064, 0.018), ang, bx, 0.92), '#fffaf0', bevel=0.008, gloss=0.3, shadow=0, outline=0.4)
    # brass holders
    for (bx, sg) in ((0.31, 1), (0.69, -1)):
        cv.shape(union(ell(bx, 0.905, 0.12, 0.03), rect(bx - 0.06, 0.86, bx + 0.06, 0.905)), vgrad('#f4d070', '#8a5a14', 0.85, 0.94),
                 bevel=0.014, gloss=0.6, shadow=0.45, outline=0.6)
    # wicks leaning together and two flames meeting
    (lx, ly, la), (rx, ry, ra) = tops
    cv.shape(line([(lx, ly - 0.005), (lx + 0.03, ly - 0.05)], 0.012), '#2a1a10', bevel=0, shadow=0, outline=0)
    cv.shape(line([(rx, ry - 0.005), (rx - 0.03, ry - 0.05)], 0.012), '#2a1a10', bevel=0, shadow=0, outline=0)
    flame2(cv, lx + 0.035, ly - 0.035, 0.27, ang=16, glow=1.2)
    flame2(cv, rx - 0.035, ry - 0.035, 0.27, ang=-16, glow=1.2)
    cv.add('#fff4c8', ell(0.5, 0.17, 0.045, 0.08, soft=6) * 0.6)
    # warm light on the wax
    d = np.sqrt((XN - 0.5) ** 2 + (YN - 0.26) ** 2)
    cv.add('#ffb860', clip01(1 - d / 0.7) ** 2 * 0.3)
    return fin(cv, 'azure')


# ============================================================== BUILDINGS
@reg
def hz_tablet_archive():
    cv = Canvas(71101)
    cv.fill(vgrad('#5e3e26', '#24160c'))
    cv.mul(bricks(0.0, 0.0, 0.16, 0.06, 0.006), 0.3)
    d = np.sqrt((XN - 0.2) ** 2 + (YN - 0.2) ** 2)
    cv.add('#ffa850', clip01(1 - d / 0.95) ** 2 * 0.4)
    rng = cv.rng
    tabc = ['#9a6a40', '#8a5a34', '#a87a4a', '#7a4e2c', '#b0844e']
    rows = (0.36, 0.62, 0.885)
    for x0 in (0.07, 0.88):
        cv.shape(rect(x0, 0.08, x0 + 0.05, 0.96), vgrad('#7a5030', '#4a2e18', 0.1, 0.95), bevel=0.014, gloss=0.25, shadow=0.45, outline=0.6)
    out_tab = None
    for ri, y in enumerate(rows):
        x = 0.135
        k = 0
        while x < 0.84:
            w = 0.07 + 0.025 * rng.random()
            h = 0.15 + 0.035 * rng.random()
            if ri == 0 and k == 0:
                # the lamp stands at the start of the top shelf
                lamp = union(ell(0.19, y - 0.03, 0.05, 0.028), poly([(0.21, y - 0.05), (0.27, y - 0.06), (0.27, y - 0.04), (0.22, y - 0.015)]))
                cv.shape(lamp, '#b07040', bevel=0.012, gloss=0.4, shadow=0.4, outline=0.6)
                flame2(cv, 0.268, y - 0.06, 0.1, ang=6, glow=1.2)
                x = 0.30
                k += 1
                continue
            if ri == 1 and k == 3:
                out_tab = (x + w / 2, y, w, h)
                cv.mul(rect(x, y - h, x + w, y), 0.5)
                x += w + 0.012
                k += 1
                continue
            m = rot(rrect(x, y - h, x + w, y, 0.018), (rng.random() - 0.5) * 6, x + w / 2, y)
            cv.shape(m, tabc[int(rng.integers(0, len(tabc)))], bevel=0.022, gloss=0.2, shadow=0.35, outline=0.6)
            cv.mul(lines([((x + 0.015, y - h + 0.03 + j * 0.03), (x + w - 0.015, y - h + 0.03 + j * 0.03)) for j in range(4)], 0.006) * m, 0.3)
            x += w + 0.01
            k += 1
        cv.shape(rect(0.05, y, 0.95, y + 0.045), vgrad('#9a6a3e', '#5a3a1e', y, y + 0.045), bevel=0.012, gloss=0.35, shadow=0.5, outline=0.6)
    # the tablet sliding out towards us
    tx, ty, tw, th = out_tab
    m = rot(rrect(tx - tw * 0.68, ty - th * 0.95, tx + tw * 0.68, ty + th * 0.32, 0.024), -10, tx, ty)
    cv.mul(blur(shift(m, 0.02, 0.035), 0.02), 0.55)
    cv.shape(m, vgrad('#e8b070', '#a86a38', ty - th, ty + th * 0.3), bevel=0.03, gloss=0.35, shadow=0.3, outline=0.7)
    cv.mul(rot(lines([((tx - tw * 0.48, ty - th * 0.75 + j * 0.035), (tx + tw * 0.48, ty - th * 0.75 + j * 0.035)) for j in range(5)], 0.008), -10, tx, ty) * m, 0.4)
    return fin(cv, 'bronze')


@reg
def hz_stoa():
    cv = Canvas(71102)
    K.sky(cv, 'day', horizon=0.72, clouds=0.25)
    cv.shape(poly([(0.55, 0.72), (0.70, 0.60), (0.80, 0.585), (0.92, 0.62), (1.3, 0.66), (1.3, 0.75), (0.55, 0.75)], soft=1.0),
             '#8a9ab0', bevel=0, shadow=0, outline=0, grad=0)
    cv.over(vgrad('#e6d6b0', '#b89a6a', 0.68, 1.0), band(0.70, 1.1))

    def yT(x):
        return 0.30 + 0.12 * x

    def yF(x):
        return 0.80 - 0.09 * x
    xa, xb = XMIN - 0.05, 1.12
    # roof (terracotta), entablature, back wall in shade
    roof = poly([(xa, yT(xa) - 0.16 + 0.05 * xa), (xb, yT(xb) - 0.075), (xb, yT(xb) - 0.04), (xa, yT(xa) - 0.06)])
    cv.shape(roof, vgrad('#d0704a', '#8a3a22', 0.1, 0.4), bevel=0.012, gloss=0.25, shadow=0.3, outline=0.6)
    cv.mul(lines([((x, yT(x) - 0.15 + 0.05 * x + 0.008), (x + 0.012, yT(x) - 0.065)) for x in np.arange(xa, xb, 0.045)], 0.006) * roof, 0.3)
    ent = poly([(xa, yT(xa) - 0.06), (xb, yT(xb) - 0.04), (xb, yT(xb)), (xa, yT(xa))])
    cv.shape(ent, '#f2ece0', bevel=0.008, gloss=0.2, shadow=0.35, outline=0.55)
    cv.mul(rects([(x, yT(x) - 0.045 + 0.02 * x * 0.5, x + 0.012, yT(x) - 0.018) for x in np.arange(xa + 0.02, xb, 0.055)]) * ent, 0.35)
    if WIDE:
        cv.shape(poly([(1.08, yT(1.08) - 0.06), (1.16, yT(1.16) - 0.05), (1.16, yF(1.16) + 0.01), (1.08, yF(1.08) + 0.01)]), '#e6dccb', bevel=0.01, shadow=0.3, outline=0.5)
    back = poly([(xa, yT(xa)), (1.10, yT(1.10)), (1.10, yF(1.10)), (xa, yF(xa))])
    cv.over(vgrad('#4e4640', '#7a6e62', 0.3, 0.8), back)
    cv.mul(rects([(x, yF(x) - 0.2 + 0.07 * x, x + 0.05 - 0.02 * x, yF(x) - 0.005) for x in np.arange(xa + 0.05, 1.05, 0.2)]), 0.45)
    # floor and steps in sunlight
    for k, (o, c) in enumerate(((0.0, '#efe6d4'), (0.03, '#f6efe2'), (0.06, '#e6dccb'))):
        cv.shape(poly([(xa, yF(xa) + o), (1.12, yF(1.12) + o), (1.12, yF(1.12) + o + 0.032), (xa, yF(xa) + o + 0.032)]), c, bevel=0.006, gloss=0.2, shadow=0.25, outline=0.45)
    # the colonnade
    xs = [-0.34, -0.12, 0.07, 0.25, 0.40, 0.53, 0.645, 0.745, 0.835, 0.915, 0.99, 1.06]
    for x in xs:
        w = 0.062 - 0.026 * x
        t, b = yT(x), yF(x)
        cv.shape(rect(x - w / 2, t + 0.012, x + w / 2, b), hgrad('#fffaf0', '#b8b0a2', x - w / 2, x + w / 2), bevel=w * 0.35, gloss=0.3, shadow=0.35, outline=0.5)
        cv.mul(rects([(x - w * 0.25 + k * w * 0.25 - w * 0.04, t + 0.02, x - w * 0.25 + k * w * 0.25 + w * 0.04, b - 0.005) for k in range(3)]), 0.08)
        cv.shape(rect(x - w * 0.75, t - 0.004, x + w * 0.75, t + 0.016), '#f6f0e4', bevel=0.005, gloss=0.2, shadow=0.2, outline=0.45)
    # the shade the stoa throws on the pavement, and the philosopher talking to two listeners in it
    cv.mul(poly([(XMIN - 0.1, yF(XMIN) + 0.09), (1.3, yF(1.3) + 0.09), (1.3, 0.93), (XMIN - 0.1, 0.99)], soft=4), 0.35)
    ppl = [(0.36, 1, '#f4eee2', '#a8a296', (75, 115), 0.44, 'beard'), (0.60, -1, '#c0583a', '#2a1a10', 0, 0.40, None),
           (0.73, -1, '#4a6aa8', '#3a2a1c', (30, 70), 0.38, None)]
    if WIDE:
        ppl += [(-0.05, 1, '#d8c070', '#2a1a10', 0, 0.42, None), (1.08, -1, '#7a8a5a', '#5a4a3a', (40, 80), 0.40, None)]
    for (x, d, rc, hc, arm, s, b) in ppl:
        person(cv, x, 0.93, s, d=d, coat=rc, robe=rc, skin='#d0986c', hair=hc, arm=arm, beard='#c8c4bc' if b else None)
    return fin(cv, 'bronze')


@reg
def hz_monastery_school():
    cv = Canvas(71103)
    cv.fill(vgrad('#8ab6dc', '#e2eef2', 0.0, 0.2))
    S = '#bdb8ad'
    # tiled lean-to roof over the walk
    roof = poly([(XMIN - 0.1, 0.07), (XMAX + 0.1, 0.07), (XMAX + 0.1, 0.205), (XMIN - 0.1, 0.205)])
    cv.shape(roof, vgrad('#8a6a58', '#5a4234', 0.07, 0.2), bevel=0.01, gloss=0.2, shadow=0.3, outline=0.55)
    cv.mul(lines([((x, 0.075), (x, 0.2)) for x in np.arange(XMIN, XMAX, 0.03)], 0.006) * roof, 0.25)
    # arcade wall
    wall = band(0.20, 0.62)
    cv.shape(wall, vgrad('#cfcac0', '#a8a398', 0.2, 0.62), bevel=0.0, gloss=0.0, shadow=0.0, outline=0.0, grad=0)
    cv.mul(bricks(0.0, 0.2, 0.12, 0.05, 0.004) * wall, 0.16)
    ops = Z()
    for x in np.arange(-0.34, 1.4, 0.17):
        ops = union(ops, rect(x - 0.06, 0.33, x + 0.06, 0.575), ell(x, 0.33, 0.06, 0.06))
    cv.shape(ops, vgrad('#2e2a26', '#4a443c', 0.27, 0.58), bevel=0.012, depth=-1.2, gloss=0, shadow=0, outline=0.5, grad=0)
    cv.over('#6a6258', ops * band(0.48, 0.58) * 0.45)
    for x in np.arange(-0.34 + 0.085, 1.4, 0.17):
        cv.shape(rect(x - 0.018, 0.33, x + 0.018, 0.575), hgrad('#e8e4da', '#a29e94', x - 0.02, x + 0.02), bevel=0.01, gloss=0.3, shadow=0.3, outline=0.5)
        cv.shape(rect(x - 0.03, 0.315, x + 0.03, 0.335), '#e2ddd2', bevel=0.004, shadow=0.2, outline=0.4)
    cv.shape(band(0.565, 0.62), '#c8c3b8', bevel=0.008, gloss=0.2, shadow=0.35, outline=0.5)
    # the garth
    cv.over(vgrad('#7ab85a', '#3a7a2e', 0.62, 1.0), band(0.62, 1.1))
    gn = noise(cv.rng, 40, 2)
    cv.img = clip01(cv.img * (1 + (gn[..., None] - 0.5) * 0.2 * band(0.62, 1.1)[..., None]))
    if WIDE:
        K.tree(cv, 1.12, 0.74, 0.3, 'round', leaf='#4a8a3a')
        cv.shape(union(ell(-0.12, 0.70, 0.07, 0.025), rect(-0.18, 0.62, -0.06, 0.70)), '#b8b4aa', bevel=0.01, shadow=0.3, outline=0.5)
    # the teacher on a stone bench, reading
    cv.shape(rect(0.60, 0.735, 0.90, 0.80), vgrad('#d8d4ca', '#9a968c', 0.73, 0.8), bevel=0.01, gloss=0.2, shadow=0.45, outline=0.55)
    hnd, hc, hr = seated(cv, 0.75, 0.735, 0.42, d=-1, robe='#6a4628', skin='#d8a47c', hair='#5a4a3a', lean=0.2, hand=(0.62, 0.58))
    bk = union(poly([(0.555, 0.565), (0.615, 0.555), (0.62, 0.60), (0.56, 0.61)]), poly([(0.615, 0.555), (0.675, 0.565), (0.67, 0.61), (0.62, 0.60)]))
    cv.shape(bk, '#f4ead0', bevel=0.006, gloss=0.2, shadow=0.3, outline=0.6)
    cv.shape(ell(0.665, 0.60, 0.016), '#d8a47c', bevel=0.003, shadow=0, outline=0.35)
    # three children on the grass
    for (x, c, hcol, s) in ((0.15, '#4a6aa8', '#3a2414', 0.30), (0.30, '#b84a3a', '#c89a50', 0.28), (0.44, '#d0a040', '#2a1a10', 0.29)):
        seated(cv, x, 0.885, s, d=1, coat=c, legs=darken(c, 0.3), skin='#e0aa82', hair=hcol, shin=False, hand=(x + s * 0.24, 0.885 - s * 0.16))
    return fin(cv, 'bronze')


@reg
def hz_parish_school():
    cv = Canvas(71104)
    cv.fill(vgrad('#8aa2bc', '#e4e8ea', 0.0, 0.62))
    n = noise(cv.rng, 4, 3)
    cv.over('#f4f6f8', clip01((n - 0.5) * 2.2) * 0.35 * band(-0.1, 0.45))
    K.hills(cv, 0.60, '#7a927a', 0.03)
    cv.over(vgrad('#7aa45a', '#3e6a32', 0.70, 1.0), band(0.72, 1.1))
    if WIDE:
        K.tree(cv, -0.12, 0.78, 0.4, 'round', leaf='#3a6a3a')
        cv.shape(union(rect(1.02, 0.30, 1.12, 0.76), poly([(1.0, 0.31), (1.07, 0.18), (1.14, 0.31)])), '#b0aca4', bevel=0.012, shadow=0.35, outline=0.55)
        cv.shape(poly([(1.02, 0.30), (1.07, 0.06), (1.12, 0.30)]), '#4a5058', bevel=0.012, shadow=0.2, outline=0.55)
    # the yew
    cv.shape(union(ell(0.10, 0.60, 0.075, 0.15), ell(0.12, 0.52, 0.055, 0.1)), vgrad('#3a5a34', '#1e3a1e', 0.4, 0.75), bevel=0.03, gloss=0.15, shadow=0.3, outline=0.55)
    cv.shape(rect(0.095, 0.70, 0.115, 0.77), '#4a3424', bevel=0.004, shadow=0.2, outline=0.4)
    # gravestones
    for (x, y, s) in ((0.22, 0.86, 0.05), (0.34, 0.90, 0.045), (0.88, 0.88, 0.045)):
        cv.shape(union(rect(x - s * 0.5, y - s * 1.1, x + s * 0.5, y), ell(x, y - s * 1.1, s * 0.5, s * 0.4)), '#a8aaa8', bevel=0.008, gloss=0.2, shadow=0.4, outline=0.55)
    W_ = '#f2f0ea'
    # long wall, gable end, slate roof, bellcote
    lw = rect(0.15, 0.48, 0.60, 0.80)
    cv.shape(lw, vgrad('#f6f4ee', '#cfccc2', 0.48, 0.8), bevel=0.01, gloss=0.15, shadow=0.45, outline=0.6)
    ge = poly([(0.60, 0.48), (0.74, 0.33), (0.88, 0.48), (0.88, 0.80), (0.60, 0.80)])
    cv.shape(ge, vgrad('#e2e0d8', '#b8b4aa', 0.33, 0.8), bevel=0.01, gloss=0.1, shadow=0.45, outline=0.6)
    roofm = poly([(0.12, 0.49), (0.605, 0.49), (0.74, 0.325), (0.26, 0.325)])
    cv.shape(roofm, vgrad('#5a6270', '#323844', 0.32, 0.5), bevel=0.012, gloss=0.3, shadow=0.35, outline=0.65)
    cv.mul(lines([((0.12 + 0.14 * f, 0.49 - 0.165 * f), (0.605 + 0.135 * f, 0.49 - 0.165 * f)) for f in np.linspace(0.12, 0.9, 6)], 0.005) * roofm, 0.35)
    cv.shape(line([(0.595, 0.495), (0.74, 0.325), (0.885, 0.495)], 0.02), '#e8e6de', bevel=0.006, gloss=0.2, shadow=0.2, outline=0.55)
    bc = union(rect(0.705, 0.20, 0.775, 0.34), poly([(0.695, 0.21), (0.74, 0.16), (0.785, 0.21)]))
    cv.shape(bc, '#ebe8e0', bevel=0.01, gloss=0.2, shadow=0.35, outline=0.6)
    cv.shape(union(rect(0.722, 0.235, 0.758, 0.30), ell(0.74, 0.235, 0.018)), '#2a2a30', bevel=0.004, depth=-1, shadow=0, outline=0.3)
    cv.shape(union(ell(0.74, 0.275, 0.016, 0.018) * band(-1, 0.28), rect(0.724, 0.275, 0.756, 0.292)), '#c89a3a', bevel=0.006, gloss=0.7, shadow=0, outline=0.4)
    # windows and door
    for x in (0.25, 0.44):
        wm = union(rect(x - 0.04, 0.56, x + 0.04, 0.70), ell(x, 0.56, 0.04, 0.03))
        cv.shape(wm, '#3a4656', bevel=0.006, depth=-1, gloss=0.2, shadow=0, outline=0.5)
        cv.over('#e8ecf0', lines([((x, 0.535), (x, 0.70)), ((x - 0.04, 0.63), (x + 0.04, 0.63))], 0.007) * wm * 0.9)
    dm = union(rect(0.70, 0.62, 0.78, 0.80), ell(0.74, 0.62, 0.04, 0.03))
    cv.shape(dm, '#4a3020', bevel=0.008, depth=-1, gloss=0.1, shadow=0, outline=0.6)
    cv.shape(rect(0.58, 0.80, 0.90, 0.83), '#bcb8ae', bevel=0.005, shadow=0.3, outline=0.45)
    # children with books at the door
    for (x, c, hc, s, d, arm) in ((0.66, '#4a5a8a', '#6a4424', 0.24, 1, (40, 80)), (0.83, '#8a3a2a', '#d0a050', 0.22, -1, (40, 90)), (0.93, '#4a7a4a', '#2a1a10', 0.23, -1, (40, 80))):
        hnd, _, _ = person(cv, x, 0.86, s, d=d, coat=c, legs='#3a3430', skin='#e8b48c', hair=hc, arm=arm)
        if hnd is not None:
            cv.shape(rect(hnd[0] - 0.014, hnd[1] - 0.022, hnd[0] + 0.014, hnd[1] + 0.008), '#7a2a1e', bevel=0.004, gloss=0.3, shadow=0.2, outline=0.5)
    return fin(cv, 'bronze')


def air_pump(cv, cx, base, s):
    """Small 17th-century air pump on a table: bell jar on a brass plate, brass cylinder and crank to its right."""
    BR = '#d8a840'
    cv.shape(rect(cx - s * 0.05, base - s * 0.08, cx + s * 0.05, base), hgrad('#f0cc70', '#8a5a14', cx - s * 0.05, cx + s * 0.05), bevel=s * 0.02,
             gloss=0.5, shadow=0.4, outline=0.6)
    cv.shape(rect(cx + s * 0.3, base - s * 0.62, cx + s * 0.42, base), hgrad('#ffe08a', '#8a5a14', cx + s * 0.3, cx + s * 0.42), bevel=s * 0.04,
             gloss=0.7, shadow=0.4, outline=0.6, grad=0)
    cv.shape(line([(cx + s * 0.36, base - s * 0.66), (cx + s * 0.52, base - s * 0.76)], s * 0.03), '#a8aeb8', bevel=0.004, gloss=0.6, shadow=0.3, outline=0.6)
    cv.shape(ell(cx + s * 0.36, base - s * 0.66, s * 0.05), '#b88a30', bevel=0.006, gloss=0.6, shadow=0.3, outline=0.6)
    cv.shape(rect(cx, base - s * 0.06, cx + s * 0.32, base - s * 0.03), '#c89a3a', bevel=0.004, gloss=0.5, shadow=0.2, outline=0.5)
    cv.shape(ell(cx, base - s * 0.08, s * 0.25, s * 0.05), vgrad('#ffe8a0', '#a07020', base - s * 0.13, base - s * 0.03), bevel=s * 0.02, gloss=0.7,
             shadow=0.35, outline=0.6)
    jar = union(ell(cx, base - s * 0.42, s * 0.18, s * 0.2) * band(-1, base - s * 0.42), rect(cx - s * 0.18, base - s * 0.425, cx + s * 0.18, base - s * 0.09),
                ell(cx, base - s * 0.64, s * 0.035))
    cv.over('#d8f0ff', jar * 0.12)
    cv.add('#ffffff', rect(cx - s * 0.15, base - s * 0.5, cx - s * 0.11, base - s * 0.14) * 0.5)
    glass(cv, jar, '#f0fbff', a=0.06, rim=0.7, ol=0.7)
    return jar


def globe_obj(cv, cx, cy, r, base):
    """Library globe on a turned stand with a brass meridian."""
    cv.shape(union(rect(cx - r * 0.12, cy + r, cx + r * 0.12, base - r * 0.15), ell(cx, base - r * 0.08, r * 0.6, r * 0.18)), '#6a3e1e', bevel=r * 0.1,
             gloss=0.4, shadow=0.4, outline=0.6)
    gm = ell(cx, cy, r)
    col = full3('#3a7aa8')
    lm = clip01((noise(cv.rng, 1.0 / r * 0.9, 3) - 0.5) * 8)
    col = col * (1 - lm[..., None]) + C('#c8b070') * lm[..., None]
    cv.shape(gm, col, bevel=r * 0.5, depth=1.3, gloss=0.5, shadow=0.35, outline=0.6, grad=0)
    cv.shape(arc(cx, cy, r * 1.15, r * 1.15, 120, 400, r * 0.12), '#d8a840', bevel=r * 0.05, gloss=0.7, shadow=0.2, outline=0.5)


@reg
def hz_philosophical_society():
    cv = Canvas(71105)
    cv.fill(vgrad('#3e2616', '#180c04'))
    pr = []
    for x in np.arange(-0.3, 1.3, 0.2):
        pr += [(x + 0.02, 0.06, x + 0.18, 0.30), (x + 0.02, 0.34, x + 0.18, 0.58)]
    cv.shape(rects(pr), '#4e3018', bevel=0.012, depth=0.7, gloss=0.2, shadow=0, outline=0.3)
    d = np.sqrt((XN - 0.17) ** 2 + (YN - 0.36) ** 2)
    cv.add('#ffa040', clip01(1 - d / 1.0) ** 2 * 0.45)
    # the gentlemen behind the table
    gents = [(0.31, 1, '#7a1a24', (60, 110)), (0.70, -1, '#2a3e70', (50, 100)), (0.88, -1, '#6a4a2a', 0)]
    if WIDE:
        gents += [(-0.08, 1, '#3a5a3a', (40, 90)), (1.10, -1, '#5a2a4a', (50, 90))]
    for (x, d_, c, arm) in gents:
        h, (hx, hy), hr = person(cv, x, 0.98, 0.64, d=d_, coat=c, legs=darken(c, 0.4), skin='#e4b08c', hair=None, wig=True, arm=arm)
        cv.shape(poly([(hx - hr * 0.6, hy + hr * 1.25), (hx + hr * 0.6, hy + hr * 1.25), (hx + d_ * hr * 0.2, hy + hr * 2.2)]), '#f6f2ea', bevel=0.003,
                 shadow=0, outline=0.35)
    # the long table
    cv.shape(poly([(XMIN - 0.1, 0.615), (XMAX + 0.1, 0.615), (XMAX + 0.1, 0.70), (XMIN - 0.1, 0.70)]), vgrad('#7a3e1e', '#4a2410', 0.6, 0.7), bevel=0.01,
             gloss=0.5, shadow=0.4, outline=0.6)
    cv.shape(band(0.70, 0.80), vgrad('#4a2410', '#2a1406', 0.7, 0.8), bevel=0.01, gloss=0.2, shadow=0.3, outline=0.55)
    cv.add('#ffb860', band(0.615, 0.64) * hgrad('#ffffff', '#000000', 0.0, 0.9)[..., 0] * 0.25)
    # instruments
    air_pump(cv, 0.47, 0.645, 0.42)
    globe_obj(cv, 0.80, 0.505, 0.07, 0.645)
    # the candelabrum
    cx = 0.15
    cv.shape(union(rect(cx - 0.012, 0.44, cx + 0.012, 0.64), ell(cx, 0.64, 0.05, 0.015), arc(cx, 0.44, 0.07, 0.04, 0, 180, 0.014)), '#e0b050',
             bevel=0.006, gloss=0.7, shadow=0.35, outline=0.6)
    for (x, y) in ((cx - 0.07, 0.44), (cx, 0.40), (cx + 0.07, 0.44)):
        cv.shape(rect(x - 0.013, y - 0.07, x + 0.013, y), '#f6f0e0', bevel=0.006, gloss=0.3, shadow=0.2, outline=0.5)
        flame2(cv, x, y - 0.07, 0.07, glow=1.2)
    return fin(cv, 'bronze')


@reg
def hz_subscription_library():
    cv = Canvas(71106)
    cv.fill('#2a160a')
    rng = cv.rng
    spc = ['#8a1e1a', '#9a2a1e', '#7a1a16', '#6a3a1a', '#2a4a2a', '#8a1e1a', '#7a5a2a', '#a02820']
    rows = [(0.06, 0.215), (0.245, 0.40), (0.43, 0.585), (0.615, 0.77)]
    bm = Z()
    for (y0, y1) in rows:
        x = XMIN - 0.02
        while x < XMAX:
            w = 0.026 + 0.022 * rng.random()
            h = (y1 - y0) * (0.72 + 0.26 * rng.random())
            m = rect(x, y1 - h, x + w - 0.003, y1)
            c = spc[int(rng.integers(0, len(spc)))]
            cv.shape(m, hgrad(lighten(c, 0.2), darken(c, 0.35), x, x + w), bevel=0.006, gloss=0.25, shadow=0, outline=0.45, grad=0)
            cv.over('#e8c060', (rect(x + 0.003, y1 - h + 0.012, x + w - 0.006, y1 - h + 0.018) + rect(x + 0.003, y1 - 0.02, x + w - 0.006, y1 - 0.014)) * 0.75)
            x += w
        cv.shape(band(y1, y1 + 0.03), vgrad('#7a3a1c', '#4a200c', y1, y1 + 0.03), bevel=0.008, gloss=0.4, shadow=0.45, outline=0.55)
    for x in np.arange(-0.4, 1.5, 0.36):
        cv.shape(rect(x - 0.016, 0.03, x + 0.016, 0.80), hgrad('#8a4a24', '#4a220c', x - 0.016, x + 0.016), bevel=0.01, gloss=0.4, shadow=0.4, outline=0.55)
    cv.shape(band(0.0, 0.045), '#6a3418', bevel=0.01, gloss=0.3, shadow=0.4, outline=0.5)
    cv.shape(band(0.80, 0.88), vgrad('#6a3418', '#3a1c08', 0.8, 0.88), bevel=0.01, gloss=0.3, shadow=0.35, outline=0.55)
    cv.over(vgrad('#8a5a32', '#4a2a14', 0.88, 1.0), band(0.88, 1.1))
    # the tall sash window and its light
    wx0, wx1 = 0.08, 0.30
    cv.shape(rect(wx0 - 0.03, 0.04, wx1 + 0.03, 0.84), '#e8e0cc', bevel=0.014, gloss=0.25, shadow=0.45, outline=0.6)
    win = rect(wx0, 0.07, wx1, 0.80)
    cv.over(vgrad('#8ec0e8', '#e8f2f4', 0.07, 0.62), win)
    cv.over('#7aa06a', win * poly([(wx0, 0.60), (wx0 + 0.08, 0.55), (wx1, 0.58), (wx1, 0.80), (wx0, 0.80)]))
    cv.over('#6a5a48', lines([((x, 0.07), (x, 0.80)) for x in np.linspace(wx0, wx1, 4)[1:-1]] +
                             [((wx0, y), (wx1, y)) for y in np.linspace(0.07, 0.80, 7)[1:-1]], mw(0.012, 0.007)) * win)
    cv.over('#f6f2e8', rect(wx0 - 0.01, 0.435, wx1 + 0.01, 0.455) * 0.95)
    shaft = poly([(wx1, 0.10), (wx1, 0.78), (0.95, 1.0), (0.80, 1.0), (0.62, 0.70)], soft=8)
    cv.add('#fff0c8', shaft * 0.18)
    # the reader in a tricorn reaching for a volume
    rx = 0.60
    hnd, hc, hr = person(cv, rx, 0.94, 0.66, d=1, coat='#2a3e6a', legs='#e8e2d2', skin='#e4b08c', hair=None, wig=True, arm=(160, 175),
                         arm2=0, hat='tricorn', hatc='#1a1a1e', rim='#fff0c8')
    if hnd is not None:
        cv.shape(rot(rect(hnd[0] - 0.02, hnd[1] - 0.075, hnd[0] + 0.022, hnd[1] + 0.03), -18, hnd[0], hnd[1]), '#b02a20', bevel=0.008, gloss=0.4, shadow=0.35, outline=0.6)
        cv.over('#e8c060', rot(rect(hnd[0] - 0.016, hnd[1] - 0.06, hnd[0] + 0.018, hnd[1] - 0.052), -18, hnd[0], hnd[1]))
        cv.shape(ell(hnd[0], hnd[1], 0.66 * 0.038), '#e4b08c', bevel=0.003, shadow=0, outline=0.35)
    return fin(cv, 'bronze')


@reg
def hz_teaching_laboratory():
    cv = Canvas(71107)
    cv.fill(vgrad('#a8523a', '#5a2a1c', 0.1, 0.9))
    cv.over('#d8b8a0', bricks(0.0, 0.0, 0.11, 0.04, 0.005) * 0.35)
    # skylight and its light
    cv.shape(band(-0.05, 0.075), vgrad('#f4fbff', '#cfe4f2', 0.0, 0.07), bevel=0.0, shadow=0.0, outline=0.0, grad=0)
    cv.over('#4a4e56', lines([((x, -0.05), (x, 0.075)) for x in np.arange(XMIN, XMAX, 0.12)] + [((XMIN, 0.075), (XMAX, 0.075))], 0.012))
    cv.add('#fff8e8', poly([(0.05, 0.075), (0.55, 0.075), (0.85, 0.65), (0.25, 0.65)], soft=10) * 0.2)
    # reagent shelf
    cv.shape(band(0.29, 0.31), '#6a4628', bevel=0.006, gloss=0.3, shadow=0.4, outline=0.5)
    for i, x in enumerate(np.arange(XMIN + 0.04, XMAX, 0.075)):
        c = ['#5a8a3a', '#8a5a1a', '#3a5a8a', '#7a2a2a', '#d0c060'][i % 5]
        cv.shape(union(rrect(x - 0.022, 0.215, x + 0.022, 0.29, 0.01), rect(x - 0.01, 0.195, x + 0.01, 0.22)), c, bevel=0.01, gloss=0.6, shadow=0.3, outline=0.55)
    # students in aprons behind the bench
    studs = [(0.33, 1, '#4a3a2a', '#3a2414', (70, 100)), (0.66, -1, '#2e3a4e', '#c89a50', (60, 110))]
    if WIDE:
        studs += [(-0.05, 1, '#3a3a3a', '#5a3a1a', (60, 100)), (1.06, -1, '#5a4030', '#2a1a10', (60, 100))]
    for (x, d, c, hc, arm) in studs:
        person(cv, x, 0.94, 0.66, d=d, coat=c, skin='#e0aa82', hair=hc, arm=arm, apron='#eeeae0')
    # the bench
    cv.shape(band(0.625, 0.675), vgrad('#9a6a3e', '#5a3a1e', 0.62, 0.68), bevel=0.01, gloss=0.4, shadow=0.45, outline=0.6)
    cv.shape(band(0.675, 1.05), vgrad('#5a3a20', '#2e1c0e', 0.67, 1.0), bevel=0.0, gloss=0.0, shadow=0.0, outline=0.0, grad=0)
    cv.shape(rects([(x + 0.02, 0.70, x + 0.17, 0.80) for x in np.arange(-0.3, 1.3, 0.2)]), '#6a4426', bevel=0.01, depth=0.8, gloss=0.2, shadow=0, outline=0.4)
    # the retort on its ring stand and the receiver
    cv.shape(union(rect(0.155, 0.40, 0.165, 0.63), rect(0.12, 0.615, 0.24, 0.63)), '#3a3a40', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.5)
    cv.shape(ring(0.215, 0.555, 0.06, 0.018, 0.01), '#3a3a40', bevel=0.003, shadow=0.2, outline=0.4)
    ret = union(ell(0.215, 0.50, 0.07, 0.065), line(bez((0.25, 0.45), (0.33, 0.40), (0.42, 0.57)), 0.024))
    cv.over('#c87a20', ell(0.215, 0.515, 0.062, 0.045) * band(0.49, 1) * 0.85)
    glass(cv, ret, '#e8f4ff', a=0.12, rim=0.7, ol=0.75)
    cv.add('#ffffff', ell(0.19, 0.475, 0.016, 0.022) * 0.6)
    rcv = ell(0.44, 0.585, 0.045, 0.042)
    glass(cv, rcv, '#e8f4ff', a=0.12, rim=0.7, ol=0.75)
    # burner with a blue flame under a round flask
    cv.shape(union(rect(0.535, 0.56, 0.555, 0.63), ell(0.545, 0.625, 0.03, 0.01)), '#c89040', bevel=0.005, gloss=0.6, shadow=0.3, outline=0.55)
    bf = union(ell(0.545, 0.535, 0.016, 0.03), poly([(0.53, 0.53), (0.545, 0.475), (0.56, 0.53)]))
    cv.glow(bf, '#3a7aff', 0.02, 1.0)
    cv.add('#7ab0ff', bf * 0.9)
    cv.add('#e0f0ff', ell(0.545, 0.53, 0.007, 0.016) * 0.8)
    cv.shape(lines([((0.50, 0.63), (0.515, 0.47)), ((0.59, 0.63), (0.575, 0.47)), ((0.505, 0.47), (0.585, 0.47))], 0.008), '#3a3a40', bevel=0.003, shadow=0.2, outline=0.4)
    fl = union(ell(0.545, 0.40, 0.06), rect(0.53, 0.30, 0.56, 0.36))
    cv.over('#3ac070', ell(0.545, 0.40, 0.057) * band(0.40, 1) * 0.85)
    glass(cv, fl, '#e8f4ff', a=0.12, rim=0.7, ol=0.75)
    cv.add('#ffffff', ell(0.525, 0.38, 0.012, 0.02) * 0.6)
    # little brick furnace with a copper flue
    cv.shape(rect(0.80, 0.08, 0.84, 0.46), hgrad('#f0a870', '#8a4a1c', 0.8, 0.84), bevel=0.012, gloss=0.6, shadow=0.35, outline=0.55)
    fm = rect(0.68, 0.43, 0.90, 0.63)
    cv.shape(fm, '#9a4a30', bevel=0.012, gloss=0.2, shadow=0.45, outline=0.6)
    cv.over('#d8b8a0', bricks(0.68, 0.43, 0.055, 0.025, 0.004) * fm * 0.4)
    mouth = union(rect(0.735, 0.53, 0.835, 0.61), ell(0.785, 0.53, 0.05, 0.035))
    cv.shape(mouth, rgrad(0.785, 0.58, 0.07, '#fff0a0', '#e04a10'), bevel=0.006, depth=-1, gloss=0, shadow=0, outline=0.5, grad=0)
    cv.glow(mouth, '#ff8a20', 0.05, 0.8)
    return fin(cv, 'steel')


@reg
def hz_research_seminar():
    cv = Canvas(71108)
    cv.fill('#1e140c')
    rng = cv.rng
    spc = ['#3a4a2a', '#5a3a1e', '#d8ccb0', '#4a2a1a', '#2a3a3a', '#6a5a3a']
    for (y0, y1) in ((0.02, 0.17), (0.20, 0.35), (0.38, 0.53), (0.56, 0.71)):
        x = XMIN - 0.02
        while x < XMAX:
            w = 0.022 + 0.02 * rng.random()
            h = (y1 - y0) * (0.7 + 0.28 * rng.random())
            c = spc[int(rng.integers(0, len(spc)))]
            cv.shape(rect(x, y1 - h, x + w - 0.003, y1), hgrad(c, darken(c, 0.4), x, x + w), bevel=0.005, gloss=0.2, shadow=0, outline=0.4, grad=0)
            x += w
        cv.shape(band(y1, y1 + 0.025), '#3a2412', bevel=0.006, gloss=0.3, shadow=0.4, outline=0.5)
    cv.mul(np.ones((H, W), np.float32), 0.35)
    # gaslight
    cv.shape(line([(0.5, -0.05), (0.5, 0.12)], 0.012), '#2a2420', bevel=0.003, shadow=0, outline=0.3)
    lampm = union(ell(0.5, 0.16, 0.06, 0.05) * band(-1, 0.17), poly([(0.44, 0.165), (0.56, 0.165), (0.53, 0.20), (0.47, 0.20)]))
    cv.glow(lampm, '#ffd060', 0.12, 1.2)
    cv.shape(lampm, '#fff2b8', bevel=0.02, gloss=0.5, shadow=0, outline=0.5)
    d = np.sqrt((XN - 0.5) ** 2 + (YN - 0.2) ** 2)
    cv.add('#ffc860', clip01(1 - d / 0.9) ** 1.6 * 0.42)
    # the professor at the far end and students along the sides
    person(cv, 0.5, 0.98, 0.70, d=1, coat='#1e1e24', legs='#1e1e24', skin='#e0aa82', hair='#c8c4bc', beard='#c8c4bc', arm=(80, 100), arm2=(30, 40), lean=0.05)
    sides = [(0.22, 0.42, 1, '#4a3a2a', '#3a2414'), (0.78, 0.42, -1, '#2a3a4a', '#6a4424'), (0.15, 0.62, 1, '#3a3a30', '#c8a060'), (0.85, 0.62, -1, '#4a2a2a', '#2a1a10')]
    if WIDE:
        sides += [(-0.06, 0.55, 1, '#2a2a34', '#4a3020'), (1.06, 0.55, -1, '#3a3020', '#2a1a10')]
    for (x, y, d_, c, hc) in sides:
        seated(cv, x, y + 0.20, 0.52, d=d_, coat=c, skin='#e4b08c', hair=hc, lean=0.25, hand=(x + d_ * 0.12, y + 0.16))
    # the green-baize table
    tb = poly([(0.10, 0.92), (0.90, 0.92), (0.72, 0.555), (0.28, 0.555)])
    cv.shape(union(tb, rect(0.10, 0.92, 0.90, 0.96)), vgrad('#2a6a3a', '#1a4a26', 0.55, 0.96), bevel=0.012, gloss=0.15, shadow=0.45, outline=0.6)
    cv.over('#0e2a16', rect(0.10, 0.92, 0.90, 0.96) * 0.6)
    papers = [(0.38, 0.64, 12), (0.58, 0.62, -8), (0.47, 0.73, 4), (0.30, 0.80, -14), (0.66, 0.79, 10), (0.52, 0.85, -3)]
    for (x, y, a) in papers:
        pm = rot(rect(x - 0.05, y - 0.035, x + 0.05, y + 0.035), a, x, y)
        cv.shape(pm, '#f2e8cc', bevel=0.004, gloss=0.1, shadow=0.35, outline=0.45)
        cv.mul(rot(lines([((x - 0.035, y - 0.02 + k * 0.013), (x + 0.035, y - 0.02 + k * 0.013)) for k in range(4)], 0.004), a, x, y) * pm, 0.35)
    # an open folio and a pile of manuscripts
    open_book(cv, 0.5, 0.665, 0.735, 0.22, cover='#5a2a14', pages='#f4ead0', thick=0.015, rows=4, margin=(0.15, 0.15), hump=0.02)
    for k in range(4):
        cv.shape(rot(rect(0.70, 0.66 - k * 0.018, 0.80, 0.68 - k * 0.018), 3 * (k % 2) - 1, 0.75, 0.67), ['#e8dcb8', '#d8c8a0'][k % 2], bevel=0.004,
                 gloss=0.1, shadow=0.3, outline=0.5)
    return fin(cv, 'steel')


@reg
def hz_kindergarten():
    cv = Canvas(71109)
    cv.fill(vgrad('#f4ead0', '#e2d2b0', 0.0, 0.7))
    # big garden windows
    for (x0, x1) in ((XMIN + 0.02, -0.02), (0.06, 0.46), (0.54, 0.94), (1.02, XMAX - 0.02)):
        if x1 <= x0 + 0.05:
            continue
        wm = rect(x0, 0.08, x1, 0.50)
        cv.shape(rect(x0 - 0.02, 0.06, x1 + 0.02, 0.52), '#f8f6f0', bevel=0.012, gloss=0.2, shadow=0.35, outline=0.5)
        cv.over(vgrad('#8ac0e8', '#d8ecf4', 0.08, 0.3), wm)
        cv.shape(wm * band(0.30, 0.6), vgrad('#7ac85a', '#3a8a3a', 0.3, 0.5), bevel=0, shadow=0, outline=0, grad=0)
        for (tx, ty, tr, c) in ((x0 + 0.08, 0.30, 0.07, '#4a9a3e'), (x1 - 0.1, 0.27, 0.09, '#5aaa48'), ((x0 + x1) / 2, 0.36, 0.04, '#e8d040')):
            cv.shape(ell(tx, ty, tr, tr * 0.85) * wm, c, bevel=0.02, gloss=0.2, shadow=0, outline=0.35)
        cv.over('#ffffff', lines([(((x0 + x1) / 2, 0.08), ((x0 + x1) / 2, 0.50)), ((x0, 0.29), (x1, 0.29))], 0.012) * wm)
    cv.over(vgrad('#d8b07a', '#a87a46', 0.66, 1.0), band(0.68, 1.1))
    cv.mul(lines([((XMIN, y), (XMAX, y)) for y in (0.74, 0.82, 0.92)], 0.004), 0.2)
    # the teacher kneeling (right)
    kneel(cv, 0.80, 0.93, 0.52, d=-1, coat='#4a5a92', robe='#4a5a92', skin='#e8b48c', hair='#6a3a1a', arm=(70, 90))
    # low table
    cv.shape(union(rect(0.22, 0.66, 0.72, 0.70), rect(0.25, 0.70, 0.28, 0.86), rect(0.66, 0.70, 0.69, 0.86)), '#c8965a', bevel=0.01, gloss=0.3, shadow=0.45, outline=0.6)
    # block towers
    blk = [(0.33, 0.66, '#e03a2a'), (0.33, 0.605, '#f0c030'), (0.33, 0.55, '#d8a868'), (0.40, 0.66, '#3a7ad0'), (0.52, 0.66, '#d8a868'),
           (0.52, 0.605, '#e03a2a'), (0.52, 0.55, '#3a7ad0'), (0.52, 0.495, '#f0c030'), (0.61, 0.66, '#f0c030')]
    for (x, y, c) in blk:
        cv.shape(rect(x - 0.028, y - 0.054, x + 0.028, y), c, bevel=0.012, gloss=0.4, shadow=0.3, outline=0.6)
    # children
    person(cv, 0.15, 0.90, 0.36, d=1, coat='#e05a3a', legs='#3a4a6a', skin='#f0c09a', hair='#c89040', arm=(110, 130))
    seated(cv, 0.44, 0.94, 0.30, d=1, coat='#f0c030', skin='#c8906a', hair='#2a1a10', shin=False, hand=(0.50, 0.80))
    person(cv, 0.62, 0.90, 0.34, d=-1, coat='#3aa05a', legs='#5a3a2a', skin='#e8b48c', hair='#4a2a14', arm=(120, 150))
    return fin(cv, 'steel')


@reg
def hz_normal_school():
    cv = Canvas(71110)
    K.sky(cv, 'day', horizon=0.8, clouds=0.25)
    cv.over(vgrad('#7a9a4a', '#4a6a2a', 0.78, 1.0), band(0.80, 1.1))
    fall = ['#e0782a', '#c83a1e', '#e8b030', '#b85a1e']
    trees = [(0.07, 0.86, 0.46, 0), (0.93, 0.86, 0.44, 1)]
    if WIDE:
        trees += [(-0.18, 0.88, 0.5, 2), (1.17, 0.88, 0.5, 3)]
    for (x, b, s, k) in trees:
        cv.shape(rect(x - 0.015, b - s * 0.5, x + 0.015, b), '#4a3020', bevel=0.006, shadow=0.3, outline=0.5)
        cv.shape(union(ell(x, b - s * 0.7, s * 0.25), ell(x - s * 0.17, b - s * 0.55, s * 0.18), ell(x + s * 0.17, b - s * 0.55, s * 0.18)),
                 fall[k % 4], bevel=0.03, gloss=0.2, shadow=0.3, outline=0.55)
    BR = '#a8442e'
    bx0, bx1 = 0.17, 0.83
    wall = rect(bx0, 0.38, bx1, 0.82)
    cv.shape(wall, vgrad('#b84e34', '#84301e', 0.38, 0.82), bevel=0.01, gloss=0.15, shadow=0.45, outline=0.6)
    cv.over('#e8c0a8', bricks(bx0, 0.38, 0.05, 0.02, 0.003) * wall * 0.3)
    roof = poly([(bx0 - 0.02, 0.385), (bx1 + 0.02, 0.385), (bx1 - 0.08, 0.30), (bx0 + 0.08, 0.30)])
    cv.shape(roof, vgrad('#5a6068', '#383c44', 0.3, 0.39), bevel=0.01, gloss=0.3, shadow=0.35, outline=0.6)
    cv.shape(rect(bx0 - 0.02, 0.37, bx1 + 0.02, 0.395), '#f4f2ec', bevel=0.006, gloss=0.2, shadow=0.3, outline=0.5)
    # cupola
    cv.shape(rect(0.455, 0.22, 0.545, 0.31), '#f4f2ec', bevel=0.01, gloss=0.2, shadow=0.35, outline=0.55)
    cv.shape(rects([(0.47, 0.235, 0.49, 0.29), (0.51, 0.235, 0.53, 0.29)]), '#3a3e48', bevel=0.003, depth=-1, shadow=0, outline=0.3)
    cv.shape(union(ell(0.5, 0.22, 0.055, 0.045) * band(-1, 0.222), rect(0.445, 0.21, 0.555, 0.225)), '#5a6068', bevel=0.012, gloss=0.4, shadow=0.3, outline=0.55)
    cv.shape(union(rect(0.497, 0.12, 0.503, 0.18), ell(0.5, 0.165, 0.01)), '#d8b040', bevel=0.003, gloss=0.6, shadow=0, outline=0.4)
    # windows
    for y in (0.43, 0.60):
        for x in (0.23, 0.33, 0.67, 0.77):
            cv.shape(rect(x - 0.033, y - 0.008, x + 0.033, y + 0.105), '#f4f2ec', bevel=0.005, gloss=0.2, shadow=0.25, outline=0.5)
            cv.shape(rect(x - 0.025, y, x + 0.025, y + 0.097), vgrad('#5a6a7a', '#2a3440', y, y + 0.1), bevel=0.003, gloss=0.3, shadow=0, outline=0.3)
            cv.over('#f4f2ec', lines([((x, y), (x, y + 0.097)), ((x - 0.025, y + 0.048), (x + 0.025, y + 0.048))], 0.006))
    cv.shape(rect(0.45, 0.42, 0.55, 0.52), '#f4f2ec', bevel=0.005, gloss=0.2, shadow=0.25, outline=0.5)
    cv.shape(rect(0.46, 0.43, 0.54, 0.51), '#3a4450', bevel=0.003, shadow=0, outline=0.3)
    # door with fanlight
    cv.shape(union(rect(0.43, 0.60, 0.57, 0.82), ell(0.5, 0.60, 0.07, 0.05)), '#f4f2ec', bevel=0.008, gloss=0.2, shadow=0.35, outline=0.55)
    cv.shape(union(rect(0.45, 0.61, 0.55, 0.82), ell(0.5, 0.61, 0.05, 0.035)), '#2a3a2a', bevel=0.004, gloss=0.2, shadow=0, outline=0.45)
    # steps
    for k in range(3):
        cv.shape(rect(0.36 - k * 0.03, 0.82 + k * 0.028, 0.64 + k * 0.03, 0.85 + k * 0.028), '#cfcac0', bevel=0.005, gloss=0.2, shadow=0.35, outline=0.5)
    # young women with books climbing
    for (x, b, c, hc, s) in ((0.42, 0.85, '#2a3a6a', '#4a2a14', 0.25), (0.53, 0.88, '#6a2a4a', '#c89050', 0.25), (0.64, 0.91, '#5a4a32', '#2a1a10', 0.25)):
        hnd, _, _ = person(cv, x, b, s, d=-1, coat=c, robe=c, skin='#eab890', hair=hc, arm=(50, 90), hat='bonnet', hatc='#efe6d0')
        if hnd is not None:
            cv.shape(rect(hnd[0] - 0.016, hnd[1] - 0.012, hnd[0] + 0.012, hnd[1] + 0.014), '#3a2a1a', bevel=0.004, gloss=0.3, shadow=0.2, outline=0.5)
    # fallen leaves
    lv = [(randx(cv.rng), 0.86 + 0.13 * cv.rng.random()) for _ in range(int(40 * (XMAX - XMIN)))]
    cv.shape(ells([(x, y, 0.007, 0.004) for (x, y) in lv]), '#e08a2a', bevel=0.002, shadow=0.1, outline=0.2)
    return fin(cv, 'steel')


@reg
def hz_science_park():
    cv = Canvas(71111)
    K.sky(cv, 'day', horizon=0.56, clouds=0.12)
    cv.shape(poly([(XMIN - 0.1, 0.56), (0.1, 0.47), (0.35, 0.50), (0.6, 0.44), (0.9, 0.49), (XMAX + 0.1, 0.46), (XMAX + 0.1, 0.62), (XMIN - 0.1, 0.62)], soft=1.0),
             vgrad('#c8a868', '#a88a50', 0.44, 0.6), bevel=0.0, shadow=0, outline=0.0, grad=0)
    cv.over(vgrad('#6ab84a', '#3a7a2e', 0.56, 1.0), band(0.58, 1.1))
    # the university tower in the background
    tx = 0.70
    cv.shape(rect(tx - 0.035, 0.18, tx + 0.035, 0.60), hgrad('#f4e6c4', '#b8a47a', tx - 0.035, tx + 0.035), bevel=0.012, gloss=0.2, shadow=0.3, outline=0.55)
    cv.shape(rect(tx - 0.045, 0.16, tx + 0.045, 0.24), '#efe0bc', bevel=0.008, gloss=0.2, shadow=0.3, outline=0.55)
    cv.shape(rects([(tx - 0.03, 0.18, tx - 0.008, 0.225), (tx + 0.008, 0.18, tx + 0.03, 0.225)]), '#3a3020', bevel=0.003, depth=-1, shadow=0, outline=0.3)
    cv.shape(union(ell(tx, 0.16, 0.045, 0.05) * band(-1, 0.162)), '#c8603a', bevel=0.014, gloss=0.4, shadow=0.2, outline=0.55)
    cv.shape(ell(tx, 0.103, 0.008), '#c8603a', bevel=0.004, shadow=0, outline=0.4)
    # palms and trees
    for (x, b, s, k) in ((0.86, 0.60, 0.26, 'palm'), (0.92, 0.62, 0.2, 'palm'), (0.40, 0.56, 0.12, 'round')):
        K.tree(cv, x, b, s, k, leaf='#3a7a3a')
    if WIDE:
        for (x, b, s, k) in ((-0.15, 0.62, 0.28, 'palm'), (1.12, 0.64, 0.22, 'round')):
            K.tree(cv, x, b, s, k, leaf='#3a7a3a')

    def lab(x0, x1, y0, y1, floors=2):
        cv.mul(blur(shift(rect(x0, y0, x1, y1), 0.015, 0.012), 0.012), 0.4)
        cv.shape(rect(x0, y0, x1, y1), vgrad('#f2f0ea', '#c8c4ba', y0, y1), bevel=0.008, gloss=0.2, shadow=0.0, outline=0.55)
        h = (y1 - y0) / floors
        for f in range(floors):
            g0 = y0 + h * f + h * 0.22
            g1 = y0 + h * (f + 1) - h * 0.12
            gm = rect(x0 + 0.015, g0, x1 - 0.015, g1)
            cv.over(vgrad('#8acaf0', '#2a6aa8', g0, g1), gm)
            cv.add('#ffffff', gm * hgrad('#000000', '#ffffff', x0, x1)[..., 0] * 0.18)
            cv.mul(lines([((x, g0), (x, g1)) for x in np.arange(x0 + 0.04, x1 - 0.02, 0.035)], 0.004) * gm, 0.35)
        cv.shape(rect(x0 - 0.01, y0 - 0.012, x1 + 0.01, y0 + 0.004), '#e8e6e0', bevel=0.004, gloss=0.2, shadow=0.2, outline=0.5)
    lab(0.07, 0.62, 0.44, 0.64, 2)
    if WIDE:
        lab(-0.24, 0.0, 0.50, 0.66, 2)
        lab(1.0, 1.24, 0.52, 0.68, 2)
    lab(0.40, 0.92, 0.60, 0.80, 2)
    K.tree(cv, 0.20, 0.82, 0.24, 'round', leaf='#4a8a3a')
    K.tree(cv, 0.10, 0.88, 0.18, 'round', leaf='#3a7a30')
    # path across the lawn
    cv.over('#e6dcc4', poly([(XMIN, 0.92), (0.3, 0.88), (0.6, 0.86), (XMAX, 0.84), (XMAX, 0.87), (0.6, 0.89), (0.3, 0.91), (XMIN, 0.96)], soft=1.0) * 0.9)
    return fin(cv, 'steel')


@reg
def hz_preprint_server():
    cv = Canvas(71113)
    cv.fill(vgrad('#2a3038', '#0e1014'))
    d = np.sqrt((XN - 0.35) ** 2 + (YN - 0.75) ** 2)
    cv.add('#fff4e0', clip01(1 - d / 0.6) ** 2 * 0.18)
    # the server rack
    rk = rect(0.30, 0.07, 0.80, 0.82)
    cv.shape(rk, hgrad('#5a606a', '#2a2e34', 0.3, 0.8), bevel=0.02, gloss=0.35, shadow=0.55, outline=0.7)
    us, leds = [], []
    for k in range(7):
        y0 = 0.105 + k * 0.098
        us.append((0.345, y0, 0.755, y0 + 0.078))
        leds += [(0.385, y0 + 0.039, 0.011, 0.011), (0.42, y0 + 0.039, 0.011, 0.011)]
        if k % 3 != 1:
            leds.append((0.455, y0 + 0.039, 0.011, 0.011))
    um = rects(us)
    cv.shape(um, vgrad('#4a505a', '#262a30', 0.1, 0.8), bevel=0.008, gloss=0.4, shadow=0.2, outline=0.55)
    cv.mul(lines([((0.50, y0 + 0.02 + j * 0.019), (0.73, y0 + 0.02 + j * 0.019)) for (_, y0, _, _) in us for j in range(3)], 0.007) * um, 0.45)
    lm = ells(leds)
    cv.glow(lm, '#40ff70', 0.018, 0.9)
    cv.add('#b8ffc8', lm)
    # the sheaf of loose pages fanned out in front
    px, py = 0.36, 0.92
    for k, ang in enumerate((-34, -20, -6, 8)):
        pts = rp([(px - 0.12, py - 0.36), (px + 0.12, py - 0.36), (px + 0.12, py), (px - 0.12, py)], ang, (px, py))
        pm = poly(pts)
        cv.shape(pm, vgrad('#ffffff', '#dcdad4', py - 0.36, py), bevel=0.008, gloss=0.1, shadow=0.45, outline=0.6)
        wl = []
        for j in range(7):
            yy = py - 0.31 + j * 0.04
            wl.append(rp([(px - 0.085 + i * 0.017, yy + 0.006 * math.sin(i * 1.7 + j)) for i in range(11)], ang, (px, py)))
        cv.mul(lines(wl, 0.009) * pm, 0.4)
    # the open brass padlock
    lx, ly = 0.73, 0.80
    sh = arc(lx - 0.01, ly - 0.15, 0.055, 0.07, 180, 360, 0.032)
    sh = union(sh, line([(lx + 0.045, ly - 0.15), (lx + 0.045, ly - 0.05)], 0.032), line([(lx - 0.065, ly - 0.15), (lx - 0.065, ly - 0.12)], 0.032))
    cv.shape(sh, hgrad('#e8ecf0', '#7a808a', lx - 0.1, lx + 0.03), bevel=0.012, gloss=0.6, shadow=0.45, outline=0.7)
    body = rrect(lx - 0.10, ly - 0.07, lx + 0.10, ly + 0.09, 0.025)
    cv.shape(body, rgrad(lx - 0.05, ly - 0.04, 0.2, '#ffe08a', '#9a6a18'), bevel=0.035, gloss=0.7, shadow=0.5, outline=0.75, grad=0)
    cv.shape(union(ell(lx, ly, 0.018), rect(lx - 0.008, ly, lx + 0.008, ly + 0.045)), '#3a2408', bevel=0.004, depth=-1, shadow=0, outline=0.3)
    return fin(cv, 'steel')


# ============================================================== WONDERS (icon + splash)
def flat_roof_house(cv, x0, x1, top, base, col='#c89a62', door=None, rng=None):
    """Plain mud-brick house front with a flat roof, a parapet line and log ends."""
    m = rect(x0, top, x1, base)
    cv.shape(m, vgrad(lighten(col, 0.08), darken(col, 0.25), top, base), bevel=0.01, gloss=0.1, shadow=0.4, outline=0.55)
    cv.mul(bricks(x0, top, 0.07, 0.03, 0.003) * m, 0.12)
    cv.shape(rect(x0 - 0.01, top - 0.02, x1 + 0.01, top + 0.012), lighten(col, 0.05), bevel=0.006, gloss=0.1, shadow=0.3, outline=0.5)
    cv.shape(ells([(x, top + 0.03, 0.007, 0.007) for x in np.arange(x0 + 0.03, x1 - 0.02, 0.05)]), '#6a4a2a', bevel=0.003, shadow=0.1, outline=0.4)
    if door is not None:
        cv.shape(rect(door - 0.03, base - 0.12, door + 0.03, base), '#3a2414', bevel=0.004, depth=-1, shadow=0, outline=0.5)


@reg
def hz_edubba_of_nippur():
    cv = Canvas(71201)
    cv.fill(vgrad('#2a6ec8', '#f2dcaa', 0.0, 0.74))
    d = np.sqrt((XN + 0.1) ** 2 + (YN - 0.15) ** 2)
    cv.add('#fff0c0', clip01(1 - d / 1.0) ** 2 * 0.3)
    cv.over(vgrad('#dcb87e', '#a87a48', 0.78, 1.0), band(0.80, 1.1))
    MB = '#c89a62'
    # the stepped temple tower of Enlil beyond the roofs
    if WIDE:
        K.pyramid(cv, 1.04, 0.62, 0.46, 0.34, '#c08a56', steps=4)
        cv.shape(rect(1.0, 0.25, 1.08, 0.30), '#d8a870', bevel=0.008, shadow=0.3, outline=0.5)
    else:
        K.pyramid(cv, 0.79, 0.37, 0.27, 0.15, '#c08a56', steps=3)
        cv.shape(rect(0.77, 0.205, 0.81, 0.225), '#d8a870', bevel=0.006, shadow=0.3, outline=0.5)
    if WIDE:
        flat_roof_house(cv, XMIN - 0.05, 0.08, 0.46, 0.84, MB, door=-0.02)
        flat_roof_house(cv, 0.93, XMAX + 0.05, 0.54, 0.84, '#b8885a', door=1.08)
        K.tree(cv, -0.10, 0.50, 0.3, 'palm', leaf='#5a8a3a')
        cv.shape(ells([(-0.16 + 0.03 * k, 0.88 + 0.01 * (k % 2), 0.02, 0.012) for k in range(4)]), '#8a6a48', bevel=0.006, shadow=0.3, outline=0.5)
    x0, x1, rt, rb, fl = 0.12, 0.88, 0.355, 0.41, 0.82
    # interior: back wall in shade, sunlit courtyard door, floor
    back = rect(x0 + 0.05, rb, x1 - 0.05, fl)
    cv.over(vgrad('#3e2614', '#6e4a2c', rb, fl), back)
    cv.mul(bricks(0.0, rb, 0.07, 0.03, 0.003) * back, 0.18)
    cv.shape(rect(0.67, 0.50, 0.76, 0.70), vgrad('#ffe8b0', '#e0b070', 0.5, 0.7), bevel=0.004, gloss=0.1, shadow=0, outline=0.5)
    cv.add('#ffd890', poly([(0.62, 0.50), (0.68, 0.50), (0.74, 0.765), (0.58, 0.765)], soft=5) * 0.25)
    cv.over(vgrad('#b8875a', '#9a6a40', 0.76, fl), rect(x0 + 0.05, 0.765, x1 - 0.05, fl))
    # discarded tablets and the water bin
    cv.shape(ells([(0.20, 0.805, 0.022, 0.01), (0.235, 0.80, 0.018, 0.009), (0.215, 0.79, 0.02, 0.009)]), '#8a6a4a', bevel=0.004, gloss=0.2, shadow=0.3, outline=0.5)
    cv.shape(rect(0.765, 0.715, 0.825, 0.805), '#a87448', bevel=0.008, gloss=0.2, shadow=0.35, outline=0.55)
    cv.shape(ell(0.795, 0.715, 0.03, 0.008), '#5a9ac8', bevel=0.003, gloss=0.6, shadow=0, outline=0.4)
    # brick bench and three boys copying signs
    cv.shape(rect(0.20, 0.665, 0.60, 0.765), vgrad('#c8956a', '#9a6a40', 0.66, 0.77), bevel=0.01, gloss=0.15, shadow=0.4, outline=0.55)
    cv.mul(bricks(0.20, 0.665, 0.06, 0.025, 0.003) * rect(0.20, 0.665, 0.60, 0.765), 0.18)
    s_b = mw(0.30, 0.28)
    for (x, c) in ((0.26, '#efe4c8'), (0.38, '#dcc8a0'), (0.50, '#e6d8b4')):
        hnd, hc, hr = seated(cv, x, 0.665, s_b, d=1, coat=c, skin='#b07850', hair='#1a1008', lean=0.3, hand=(x + s_b * 0.25, 0.665 - s_b * 0.18))
        tm = rot(rrect(hnd[0] - 0.026, hnd[1] - 0.034, hnd[0] + 0.022, hnd[1] + 0.012, 0.008), -20, hnd[0], hnd[1])
        cv.shape(tm, '#9a7a58', bevel=0.008, gloss=0.2, shadow=0.25, outline=0.6)
        cv.shape(line([(hnd[0] - 0.005, hnd[1] - 0.004), (hnd[0] + 0.035, hnd[1] - 0.05)], mw(0.008, 0.005)), '#e8d48a', bevel=0, shadow=0, outline=0.4)
    # the teacher with his cane, checking a tablet
    tx = 0.685
    hnd, (hx, hy), hr = person(cv, tx, 0.80, 0.37, d=-1, coat='#b8603a', robe='#b8603a', skin='#b07850', hair='#1a1008', beard='#1a1008',
                               arm=(70, 80), arm2=(20, 30))
    cv.over('#f0dcb0', lines([((tx - 0.07 + k * 0.014, 0.775 - k * 0.006), (tx - 0.072 + k * 0.014, 0.80 - k * 0.006)) for k in range(10)], mw(0.007, 0.004)) * 0.85)
    cv.over('#f0dcb0', line([(tx - 0.04, 0.55), (tx + 0.06, 0.70)], mw(0.012, 0.008)) * 0.8)
    cv.shape(line([(tx + 0.045, 0.80), (tx + 0.065, 0.56)], mw(0.012, 0.007)), '#5a3a1e', bevel=0.003, shadow=0.2, outline=0.5)
    if hnd is not None:
        cv.shape(rrect(hnd[0] - 0.03, hnd[1] - 0.045, hnd[0] + 0.01, hnd[1] + 0.005, 0.008), '#9a7a58', bevel=0.008, gloss=0.2, shadow=0.3, outline=0.6)
        cv.shape(ell(hnd[0], hnd[1], 0.36 * 0.038), '#b07850', bevel=0.003, shadow=0, outline=0.35)
    # what is left of the cut-away front wall: jagged stubs at both ends and a low sill
    stubs = [[(x0, fl + 0.025), (x0, 0.47), (0.17, 0.50), (0.185, 0.57), (0.175, 0.62), (0.205, 0.68), (0.20, 0.73), (0.235, 0.78), (0.24, fl + 0.025)],
             [(x1, fl + 0.025), (x1, 0.45), (0.84, 0.49), (0.85, 0.55), (0.825, 0.60), (0.835, 0.66), (0.81, 0.71), (0.815, 0.77), (0.79, fl + 0.025)],
             [(0.2, fl - 0.012), (0.8, fl - 0.012), (0.8, fl + 0.025), (0.2, fl + 0.025)]]
    sm = polys(stubs)
    cv.shape(sm, vgrad('#e2b880', '#a87a4a', 0.45, fl), bevel=0.012, gloss=0.15, shadow=0.5, outline=0.65)
    cv.mul(bricks(0.0, 0.40, 0.035, 0.028, 0.003) * sm, 0.25)
    # cut walls and the roof slab with its palm-log beams
    for (a, b) in ((x0, x0 + 0.05), (x1 - 0.05, x1)):
        wm = rect(a, rb - 0.005, b, fl + 0.02)
        cv.shape(wm, vgrad('#dcb07a', '#a87a4a', rb, fl), bevel=0.01, gloss=0.15, shadow=0.45, outline=0.6)
        cv.mul(bricks(a, rb, 0.025, 0.028, 0.003) * wm, 0.25)
    slab = rect(x0 - 0.025, rt, x1 + 0.025, rb)
    cv.shape(slab, vgrad('#c89a62', '#8a6038', rt, rb), bevel=0.01, gloss=0.15, shadow=0.5, outline=0.6)
    cv.shape(ells([(x, (rt + rb) / 2, 0.011, 0.011) for x in np.arange(x0, x1 + 0.01, 0.065)]), '#7a5432', bevel=0.004, depth=-0.8, shadow=0, outline=0.4)
    cv.shape(rect(x0 - 0.035, rt - 0.025, x1 + 0.035, rt + 0.004), '#d0a66e', bevel=0.006, gloss=0.15, shadow=0.3, outline=0.5)
    return fin(cv, 'gold', 'gold')


def chinese_roof(cv, x0, x1, eave, ridge, col='#5a6068', inset=0.12, tip=0.05):
    """Hipped roof with sweeping upturned eaves between x0 and x1."""
    w = x1 - x0
    pts = ([(x0 - 0.01, eave - tip)] + bez((x0 + 0.02, eave - tip * 0.3), (x0 + w * 0.15, eave + 0.004), (x0 + w * 0.3, eave + 0.004), 6) +
           bez((x1 - w * 0.3, eave + 0.004), (x1 - w * 0.15, eave + 0.004), (x1 - 0.02, eave - tip * 0.3), 6) + [(x1 + 0.01, eave - tip)] +
           bez((x1 - w * 0.06, eave - tip * 1.3), (x1 - w * inset * 1.2, ridge + (eave - ridge) * 0.35), (x1 - w * inset * 1.6, ridge), 6) +
           bez((x0 + w * inset * 1.6, ridge), (x0 + w * inset * 1.2, ridge + (eave - ridge) * 0.35), (x0 + w * 0.06, eave - tip * 1.3), 6))
    rm = poly(pts)
    cv.shape(rm, vgrad(lighten(col, 0.12), darken(col, 0.2), ridge, eave), bevel=0.012, gloss=0.3, shadow=0.45, outline=0.65)
    cv.mul(lines([((x, ridge + 0.006), (x + (x - (x0 + x1) / 2) * 0.15, eave)) for x in np.arange(x0 + w * 0.1, x1 - w * 0.08, mw(0.022, 0.014))], mw(0.005, 0.003)) * rm, 0.3)
    rid = union(rect(x0 + w * inset * 1.6 - 0.01, ridge - 0.018, x1 - w * inset * 1.6 + 0.01, ridge + 0.006),
                poly([(x0 + w * inset * 1.6 - 0.012, ridge + 0.006), (x0 + w * inset * 1.6 - 0.03, ridge - 0.035), (x0 + w * inset * 1.6 + 0.01, ridge - 0.012)]),
                poly([(x1 - w * inset * 1.6 + 0.012, ridge + 0.006), (x1 - w * inset * 1.6 + 0.03, ridge - 0.035), (x1 - w * inset * 1.6 - 0.01, ridge - 0.012)]))
    cv.shape(rid, darken(col, 0.3), bevel=0.006, gloss=0.3, shadow=0.2, outline=0.6)
    return rm


def timber_hall(cv, x0, x1, top, base, npil=6, eave=None, ridge=None, roofc='#5a6068'):
    cv.shape(rect(x0, top, x1, base), vgrad('#2a1a12', '#4a3020', top, base), bevel=0.006, gloss=0, shadow=0.4, outline=0.6)
    for x in np.linspace(x0 + 0.015, x1 - 0.015, npil):
        cv.shape(rect(x - 0.012, top + 0.01, x + 0.012, base), hgrad('#e0503a', '#962418', x - 0.012, x + 0.012), bevel=0.008, gloss=0.4, shadow=0.25, outline=0.55)
    cv.shape(rect(x0 - 0.02, top - 0.025, x1 + 0.02, top + 0.012), '#1e1a18', bevel=0.006, gloss=0.3, shadow=0.3, outline=0.55)
    cv.over('#3a8a7a', rect(x0 - 0.02, top - 0.012, x1 + 0.02, top - 0.004) * 0.6)
    chinese_roof(cv, x0 - 0.07, x1 + 0.07, eave if eave is not None else top - 0.02, ridge if ridge is not None else top - 0.16, roofc)


@reg
def hz_jixia_academy():
    cv = Canvas(71202)
    cv.fill(vgrad('#78a8d0', '#f2e6c8', 0.0, 0.62))
    n = noise(cv.rng, 4, 3)
    cv.over('#ffffff', clip01((n - 0.55) * 2.4) * 0.3 * band(-0.1, 0.4))
    K.hills(cv, 0.55, '#8aa0a0', 0.03)
    cv.over(vgrad('#cdb486', '#9a8050', 0.72, 1.0), band(0.74, 1.1))
    RE = '#c4a676'
    # the rammed-earth city wall and its gate (right)
    wl = 0.63
    wall = poly([(wl, 0.37), (XMAX + 0.1, 0.37), (XMAX + 0.1, 0.80), (wl - 0.03, 0.80)])
    cv.shape(wall, vgrad('#d4b888', '#9a7e52', 0.37, 0.8), bevel=0.012, gloss=0.1, shadow=0.45, outline=0.6)
    cv.mul(lines([((wl - 0.03, y), (XMAX + 0.1, y)) for y in np.arange(0.40, 0.80, 0.03)], mw(0.006, 0.003)) * wall, 0.18)
    gx = 0.83 if not WIDE else 0.86
    cv.shape(rect(gx - 0.075, 0.56, gx + 0.075, 0.80), vgrad('#1e1610', '#3a2a1c', 0.56, 0.8), bevel=0.006, depth=-1, shadow=0, outline=0.55)
    cv.shape(rect(gx - 0.09, 0.535, gx + 0.09, 0.565), '#4a2e1a', bevel=0.006, gloss=0.3, shadow=0.35, outline=0.55)
    cv.shape(rect(gx - 0.075, 0.565, gx - 0.065, 0.80), '#4a2e1a', bevel=0.003, shadow=0.2, outline=0.4)
    cv.shape(rect(gx + 0.065, 0.565, gx + 0.075, 0.80), '#4a2e1a', bevel=0.003, shadow=0.2, outline=0.4)
    timber_hall(cv, gx - 0.07, gx + 0.07, 0.30, 0.37, npil=4, eave=0.285, ridge=0.215, roofc='#5a6068')
    if WIDE:
        timber_hall(cv, -0.20, -0.02, 0.50, 0.64, npil=5, eave=0.48, ridge=0.38, roofc='#626870')
        cv.shape(rect(-0.26, 0.64, 0.0, 0.70), '#b8a888', bevel=0.008, shadow=0.4, outline=0.55)
    # the terrace and its steps
    ter = rect(0.03, 0.60, 0.66, 0.76)
    cv.shape(ter, vgrad('#c8b898', '#8a7a5a', 0.6, 0.76), bevel=0.01, gloss=0.15, shadow=0.45, outline=0.6)
    cv.mul(lines([((0.03, y), (0.66, y)) for y in (0.64, 0.68, 0.72)], mw(0.005, 0.003)) * ter, 0.2)
    st = rect(0.27, 0.60, 0.41, 0.81)
    cv.shape(st, '#d4c4a4', bevel=0.006, gloss=0.2, shadow=0.4, outline=0.55)
    cv.mul(lines([((0.27, y), (0.41, y)) for y in np.arange(0.62, 0.81, 0.025)], mw(0.006, 0.003)) * st, 0.35)
    # the main hall
    timber_hall(cv, 0.10, 0.59, 0.43, 0.60, npil=6, eave=0.415, ridge=0.25)
    # the scholars debating on the terrace
    s = mw(0.19, 0.18)
    sch = [(0.15, 1, '#efe4c8', (70, 100)), (0.25, 1, '#a8c0d0', 0), (0.45, -1, '#c8a878', (60, 110)), (0.545, -1, '#9ab098', 0)]
    for (x, d, c, arm) in sch:
        hnd, _, _ = person(cv, x, 0.605, s, d=d, coat=c, robe=c, skin='#e0b088', hair='#1a1410', arm=arm, hat='tallcap', hatc='#141414',
                           beard='#1a1410' if x in (0.15, 0.45) else None)
        if hnd is not None and arm:
            bs = rect(hnd[0] - 0.02, hnd[1] - 0.03, hnd[0] + 0.02, hnd[1] + 0.005)
            cv.shape(bs, '#e8d8a0', bevel=0.004, gloss=0.2, shadow=0.25, outline=0.55)
            cv.mul(lines([((x_, hnd[1] - 0.03), (x_, hnd[1] + 0.005)) for x_ in np.arange(hnd[0] - 0.015, hnd[0] + 0.02, 0.008)], mw(0.004, 0.002)) * bs, 0.35)
    if WIDE:
        # listeners on mats, low tables with slips and brushes, the royal envoy on the steps
        for (x, c) in ((0.06, '#d8ccb0'), (0.31, '#b8c8b8'), (0.62, '#d0c0a0')):
            cv.shape(rect(x - 0.05, 0.598, x + 0.05, 0.61), '#c8b078', bevel=0.003, shadow=0.2, outline=0.4)
        seated(cv, 0.31, 0.60, 0.16, d=-1, coat='#b8c8b8', robe='#b8c8b8', skin='#e0b088', hair='#1a1410', shin=False, hat='tallcap', hatc='#141414')
        seated(cv, 0.62, 0.60, 0.16, d=-1, coat='#d0c0a0', robe='#d0c0a0', skin='#e0b088', hair='#1a1410', shin=False, hat='tallcap', hatc='#141414')
        for x in (0.06, 0.40):
            cv.shape(union(rect(x - 0.04, 0.575, x + 0.04, 0.585), rect(x - 0.035, 0.585, x - 0.03, 0.60), rect(x + 0.03, 0.585, x + 0.035, 0.60)), '#1e1a18',
                     bevel=0.003, gloss=0.4, shadow=0.3, outline=0.5)
            cv.shape(rect(x - 0.025, 0.565, x + 0.01, 0.576), '#e8d8a0', bevel=0.002, shadow=0.1, outline=0.4)
        person(cv, 0.34, 0.74, 0.22, d=-1, coat='#141414', robe='#141414', skin='#e0b088', hair='#141414', arm=(30, 60), hat='tallcap', hatc='#a82018')
        cv.over('#b82418', rect(0.32, 0.64, 0.36, 0.65) * 0.9)
        K.tree(cv, 1.14, 0.80, 0.3, 'round', leaf='#5a8a4a')
    return fin(cv, 'gold', 'gold')


@reg
def hz_nalanda_mahavihara():
    cv = Canvas(71203)
    cv.fill(vgrad('#a8bcc4', '#f4dcae', 0.0, 0.62))
    d = np.sqrt((XN - 0.9) ** 2 + (YN - 0.45) ** 2)
    cv.add('#fff0d0', clip01(1 - d / 0.8) ** 2 * 0.35)
    # distant tree line
    tl = Z()
    for x in np.arange(XMIN - 0.05, XMAX + 0.05, 0.05):
        tl = union(tl, ell(x, 0.585 - 0.02 * cv.rng.random(), 0.04, 0.04))
    tl = union(tl, band(0.585, 0.66))
    cv.shape(tl, vgrad('#7a9a6a', '#4a7a44', 0.53, 0.66), bevel=0.01, gloss=0.1, shadow=0, outline=0.3)
    cv.over('#f0dcb4', tl * 0.3)
    cv.over(vgrad('#7aa858', '#4a7a34', 0.66, 1.0), band(0.68, 1.1))
    BR = '#b4583a'
    # the great stepped temple
    cx, base = 0.66, 0.74
    tiers = [(0.52, 0.10), (0.43, 0.095), (0.34, 0.09), (0.26, 0.085), (0.18, 0.08)]
    y = base
    for i, (w, h) in enumerate(tiers):
        m = rect(cx - w / 2, y - h, cx + w / 2, y)
        cv.shape(m, hgrad(lighten(BR, 0.12), darken(BR, 0.25), cx - w / 2, cx + w / 2), bevel=0.01, gloss=0.15, shadow=0.45, outline=0.6, grad=0)
        cv.mul(bricks(0.0, y - h, 0.03, 0.012, 0.0025) * m, 0.12)
        nr, bud = [], []
        for x in np.arange(cx - w / 2 + 0.03, cx + w / 2 - 0.02, mw(0.045, 0.032)):
            if abs(x - cx) < 0.05:
                continue
            nr.append((x - 0.011, y - h * 0.72, x + 0.011, y - h * 0.18))
            nr.append((x - 0.011, y - h * 0.72 - 0.01, x + 0.011, y - h * 0.72 + 0.01))
            bud += [(x, y - h * 0.55, 0.0035, 0.004), (x, y - h * 0.36, 0.0065, 0.01)]
        nm = clip01(rects(nr) + ells([(b[0], b[1] - 0.0, 0.011, 0.011) for b in bud[::2]]))
        cv.shape(nm, '#4a2016', bevel=0.003, depth=-1, shadow=0, outline=0.3)
        if not ICON:
            cv.shape(ells(bud), '#d8bc94', bevel=0.003, gloss=0.2, shadow=0, outline=0.2)
        for sx in (-1, 1):
            tx = cx + sx * (w / 2 - 0.018)
            cv.shape(union(rect(tx - 0.018, y - h - 0.035, tx + 0.018, y - h + 0.01), ell(tx, y - h - 0.035, 0.018, 0.014)), lighten(BR, 0.06), bevel=0.008,
                     gloss=0.2, shadow=0.3, outline=0.55)
        y -= h
    cv.shape(union(rect(cx - 0.04, y - 0.07, cx + 0.04, y + 0.005), ell(cx, y - 0.07, 0.04, 0.035)), '#c06a48', bevel=0.012, gloss=0.25, shadow=0.35, outline=0.6)
    cv.shape(ell(cx, y - 0.115, 0.012), '#e8c060', bevel=0.005, gloss=0.6, shadow=0, outline=0.4)
    stair = poly([(cx - 0.055, base + 0.01), (cx + 0.055, base + 0.01), (cx + 0.03, y + 0.005), (cx - 0.03, y + 0.005)])
    cv.shape(stair, vgrad('#d88a64', '#b06040', y, base), bevel=0.008, gloss=0.2, shadow=0.3, outline=0.55)
    cv.mul(lines([((cx - 0.06, yy), (cx + 0.06, yy)) for yy in np.arange(y + 0.015, base, mw(0.02, 0.012))], mw(0.005, 0.003)) * stair, 0.3)
    # monastery ranges with rows of cells
    def rng_block(x0, x1, top, bot, floors=3):
        m = rect(x0, top, x1, bot)
        cv.shape(m, vgrad('#c06446', '#8a3e28', top, bot), bevel=0.01, gloss=0.12, shadow=0.45, outline=0.6)
        cv.mul(bricks(0.0, top, 0.03, 0.012, 0.0025) * m, 0.1)
        fh = (bot - top - 0.02) / floors
        win = []
        for f in range(floors):
            for x in np.arange(x0 + 0.025, x1 - 0.02, mw(0.04, 0.03)):
                win.append((x - 0.008, top + 0.02 + f * fh + fh * 0.25, x + 0.008, top + 0.02 + f * fh + fh * 0.8))
        cv.shape(rects(win), '#3a1810', bevel=0.003, depth=-1, shadow=0, outline=0.25)
        cv.shape(rect(x0 - 0.008, top - 0.015, x1 + 0.008, top + 0.004), '#d47a58', bevel=0.005, gloss=0.2, shadow=0.3, outline=0.5)
    if WIDE:
        rng_block(XMIN - 0.05, -0.02, 0.44, 0.70)
        rng_block(0.98, XMAX + 0.05, 0.46, 0.72)
        K.tree(cv, 0.94, 0.78, 0.3, 'round', leaf='#3a7a3a')
    rng_block(0.06, 0.36, 0.48, 0.68)
    rng_block(0.03, 0.44, 0.58, 0.82)
    K.tree(cv, 0.47, 0.84, 0.24, 'round', leaf='#3a8a3a')
    K.tree(cv, 0.91, 0.82, 0.26, 'palm', leaf='#4a8a3a')
    # brick path and the monks
    cv.over('#c87a58', poly([(XMIN, 0.90), (XMAX, 0.86), (XMAX, 0.91), (XMIN, 0.96)], soft=1.0) * 0.75)
    monks = [(0.24, 0.935, '#e89a2a', 1), (0.33, 0.93, '#8a2a2a', 1), (0.62, 0.905, '#e8962a', -1)]
    if WIDE:
        monks += [(1.0, 0.88, '#8a2a2a', -1), (-0.08, 0.95, '#e89a2a', 1)]
    for (x, b, c, d) in monks:
        hnd, _, _ = person(cv, x, b, mw(0.2, 0.16), d=d, coat=c, robe=c, skin='#a8724e', hair=None, arm=(60, 90), stride=0.15)
        if hnd is not None:
            cv.shape(rect(hnd[0] - 0.025, hnd[1] - 0.008, hnd[0] + 0.025, hnd[1] + 0.006), '#c8a860', bevel=0.003, gloss=0.2, shadow=0.2, outline=0.5)
    if WIDE:
        # a debate in the open court before a crowd of students, and a pilgrim arriving with a pack frame of scrolls
        for (x, d) in ((-0.20, 1), (-0.10, -1)):
            person(cv, x, 0.80, 0.17, d=d, coat='#8a2a2a', robe='#8a2a2a', skin='#a8724e', hair=None, arm=(100, 140))
        for x in (-0.24, -0.20, -0.16, -0.12, -0.08, -0.04):
            seated(cv, x, 0.84, 0.11, d=1 if x < -0.15 else -1, coat='#e89a2a', robe='#e89a2a', skin='#a8724e', hair=None, shin=False)
        px = 1.13
        cv.shape(rect(px + 0.02, 0.64, px + 0.07, 0.80), '#6a4a2a', bevel=0.004, shadow=0.3, outline=0.55)
        cv.shape(ells([(px + 0.045, 0.65 + k * 0.03, 0.03, 0.011) for k in range(4)]), '#e0c888', bevel=0.004, gloss=0.2, shadow=0.2, outline=0.5)
        person(cv, px, 0.88, 0.2, d=-1, coat='#7a6a4a', robe='#7a6a4a', skin='#d8a878', hair='#2a1a10', arm=(30, 60), stride=0.2)
    return fin(cv, 'gold', 'gold')


@reg
def hz_institut_de_france():
    cv = Canvas(71204)
    cv.fill(vgrad('#5a8ed0', '#e6eef4', 0.0, 0.62))
    n = noise(cv.rng, 4, 3)
    cv.over('#ffffff', clip01((n - 0.55) * 2.4) * 0.3 * band(-0.1, 0.4))
    LS = '#ece2c6'
    SL = '#4e5a6e'
    GO = '#f2c850'
    if WIDE:
        for (x0, x1, t) in ((XMIN - 0.05, -0.02, 0.40), (1.02, XMAX + 0.05, 0.42)):
            m = rect(x0, t, x1, 0.68)
            cv.shape(m, vgrad('#efe6d0', '#c8bea8', t, 0.68), bevel=0.01, gloss=0.1, shadow=0.35, outline=0.55)
            cv.shape(rect(x0 - 0.01, t - 0.06, x1 + 0.01, t + 0.005), '#5a6880', bevel=0.012, gloss=0.3, shadow=0.3, outline=0.55)
            cv.shape(rects([(x, y, x + 0.02, y + 0.04) for x in np.arange(x0 + 0.03, x1 - 0.02, 0.05) for y in (t + 0.04, t + 0.12, t + 0.20)]), '#4a5060',
                     bevel=0.003, depth=-1, shadow=0, outline=0.3)
    # the curved wings with their end pavilions
    for sg in (-1, 1):
        a = 0.5 + sg * 0.12
        b = 0.5 + sg * 0.37
        top = bez((a, 0.47), (0.5 + sg * 0.26, 0.47), (b, 0.52), 12)
        bot = bez((a, 0.665), (0.5 + sg * 0.26, 0.67), (b, 0.70), 12)
        wm = poly(top + bot[::-1])
        cv.shape(wm, vgrad(LS, '#c4b8a0', 0.47, 0.7) if sg < 0 else vgrad('#dcd2b8', '#b4a890', 0.47, 0.7), bevel=0.01, gloss=0.12, shadow=0.4, outline=0.6)
        cv.shape(poly([(x, y - 0.035) for (x, y) in top] + [(x, y + 0.004) for (x, y) in top[::-1]]), SL, bevel=0.008, gloss=0.3, shadow=0.25, outline=0.55)
        pl, wn = [], []
        for i in range(1, 12, 2):
            (xt, yt_), (xb, yb_) = top[i], bot[i]
            pl.append(((xt, yt_ + 0.005), (xb, yb_)))
            if i < 11:
                (xt2, yt2), (xb2, yb2) = top[i + 1], bot[i + 1]
                wn.append((xt2 - 0.01, yt2 + 0.04, xt2 + 0.01, yt2 + 0.085))
                wn.append((xt2 - 0.01, yt2 + 0.115, xt2 + 0.01, yt2 + 0.16))
        cv.shape(rects(wn), '#46505e', bevel=0.003, depth=-1, shadow=0, outline=0.3)
        cv.over('#fffaf0', lines(pl, mw(0.008, 0.005)) * wm * 0.6)
        px = 0.5 + sg * 0.41
        pm = rect(px - 0.06, 0.48, px + 0.06, 0.70)
        cv.shape(pm, vgrad(LS, '#c4b8a0', 0.48, 0.7), bevel=0.01, gloss=0.12, shadow=0.45, outline=0.6)
        cv.shape(poly([(px - 0.065, 0.485), (px - 0.045, 0.43), (px + 0.045, 0.43), (px + 0.065, 0.485)]), SL, bevel=0.01, gloss=0.3, shadow=0.3, outline=0.6)
        cv.shape(rects([(px - 0.035, 0.52, px - 0.015, 0.57), (px + 0.015, 0.52, px + 0.035, 0.57), (px - 0.035, 0.60, px - 0.015, 0.65),
                        (px + 0.015, 0.60, px + 0.035, 0.65)]), '#46505e', bevel=0.003, depth=-1, shadow=0, outline=0.3)
    # the drum and the gilded-rib dome with its lantern
    cv.shape(rect(0.405, 0.30, 0.595, 0.42), vgrad('#f4ead2', '#c8bca2', 0.3, 0.42), bevel=0.012, gloss=0.2, shadow=0.35, outline=0.6)
    cv.over('#fffaf0', lines([((x, 0.305), (x, 0.42)) for x in np.linspace(0.42, 0.58, 6)], mw(0.008, 0.004)) * 0.6)
    cv.shape(rects([(x - 0.008, 0.33, x + 0.008, 0.38) for x in np.linspace(0.436, 0.564, 5)]), '#46505e', bevel=0.003, depth=-1, shadow=0, outline=0.3)
    cv.shape(rect(0.395, 0.29, 0.605, 0.305), '#f6eedc', bevel=0.004, gloss=0.2, shadow=0.3, outline=0.5)
    dm = ell(0.5, 0.29, 0.10, 0.135) * band(-1, 0.292)
    cv.shape(dm, rgrad(0.46, 0.2, 0.15, '#7a88a0', '#323a4a'), bevel=0.04, depth=1.4, gloss=0.5, shadow=0.35, outline=0.65, grad=0)
    rib = Z()
    for t in (-0.75, -0.4, 0.0, 0.4, 0.75):
        rib = union(rib, arc(0.5, 0.29, abs(t) * 0.1 + 0.002, 0.135, 270 - 90 * (1 if t < 0 else 0), 270 + 90 * (1 if t > 0 else 0), mw(0.012, 0.006)) if t != 0 else line([(0.5, 0.155), (0.5, 0.29)], mw(0.012, 0.006)))
    cv.over(GO, rib * dm * 0.95)
    cv.shape(rect(0.483, 0.115, 0.517, 0.165), LS, bevel=0.006, gloss=0.2, shadow=0.2, outline=0.55)
    cv.shape(ell(0.5, 0.115, 0.02, 0.016) * band(-1, 0.117), GO, bevel=0.006, gloss=0.7, shadow=0, outline=0.5)
    cv.shape(union(rect(0.497, 0.075, 0.503, 0.10), ell(0.5, 0.072, 0.007)), GO, bevel=0.003, gloss=0.7, shadow=0, outline=0.4)
    # the portico
    cv.shape(rect(0.37, 0.42, 0.63, 0.67), vgrad('#e8dec4', '#bcb098', 0.42, 0.67), bevel=0.01, gloss=0.12, shadow=0.45, outline=0.6)
    cv.shape(rect(0.38, 0.47, 0.62, 0.64), '#6a6a6a', bevel=0.004, depth=-1, shadow=0, outline=0.3)
    cv.shape(rects([(0.465, 0.56, 0.535, 0.64)]), '#3a3a40', bevel=0.004, depth=-1, shadow=0, outline=0.3)
    for x in np.linspace(0.395, 0.605, 4):
        cv.shape(rect(x - 0.016, 0.465, x + 0.016, 0.64), hgrad('#fffaf0', '#bfb59e', x - 0.016, x + 0.016), bevel=0.01, gloss=0.3, shadow=0.35, outline=0.55)
    cv.shape(rect(0.36, 0.435, 0.64, 0.47), '#f2e8d0', bevel=0.006, gloss=0.2, shadow=0.35, outline=0.55)
    cv.shape(poly([(0.355, 0.44), (0.5, 0.385), (0.645, 0.44)]), vgrad('#f6eedc', '#d8ccb2', 0.385, 0.44), bevel=0.012, gloss=0.2, shadow=0.35, outline=0.6)
    cv.shape(rect(0.35, 0.64, 0.65, 0.665), '#ddd2b8', bevel=0.004, gloss=0.2, shadow=0.3, outline=0.5)
    # academicians in green on the steps
    for (x, s) in ((0.45, mw(0.13, 0.09)), (0.53, mw(0.13, 0.09)), (0.585, mw(0.12, 0.085))):
        person(cv, x, 0.665, s, d=-1 if x > 0.5 else 1, coat='#2a5a3a', legs='#1e2a20', skin='#e4b08c', hair='#5a4a3a', hat='bicorne', hatc='#141414', arm=0)
    # the quay, the booksellers' boxes, the river
    q = band(0.675, 0.80)
    cv.shape(q, vgrad('#d4c8aa', '#9a8e74', 0.675, 0.8), bevel=0.0, gloss=0, shadow=0, outline=0, grad=0)
    cv.mul(lines([((XMIN, y), (XMAX, y)) for y in (0.72, 0.76)] + [((x, 0.69), (x, 0.80)) for x in np.arange(XMIN, XMAX, 0.07)], mw(0.005, 0.003)) * q, 0.2)
    cv.shape(band(0.67, 0.69), '#e4d8bc', bevel=0.005, gloss=0.2, shadow=0.35, outline=0.5)
    boxes = [x for x in np.arange(XMIN + 0.03, XMAX - 0.05, 0.085) if abs(x + 0.03 - 0.5) > 0.12]
    cv.shape(rects([(x, 0.635, x + 0.06, 0.672) for x in boxes]), '#2e6a40', bevel=0.006, gloss=0.3, shadow=0.35, outline=0.6)
    K.sea(cv, '#6a8aa8', horizon=0.80, waves=0.35)
    cv.add('#ffffff', blur(rect(0.42, 0.82, 0.58, 0.83), 0.01) * 0.3)
    for x in ((0.04, 0.96) if not WIDE else (0.04, 0.96, -0.16, 1.16)):
        K.tree(cv, x, 0.67, 0.3, 'round', leaf='#5a8a4a')
    if WIDE:
        # the iron arches of the footbridge on the left
        deck = 0.835
        cv.shape(rect(XMIN - 0.05, deck - 0.015, 0.02, deck + 0.008), '#3a4048', bevel=0.004, gloss=0.3, shadow=0.35, outline=0.6)
        ar = Z()
        for x in np.arange(XMIN - 0.05, 0.02, 0.09):
            ar = union(ar, arc(x + 0.045, deck + 0.06, 0.045, 0.05, 180, 360, 0.006))
        cv.shape(ar, '#3a4048', bevel=0.002, shadow=0.2, outline=0.4)
        cv.shape(rects([(x, 0.86, x + 0.025, 1.05) for x in np.arange(XMIN - 0.005, 0.02, 0.09)]), '#c8bca0', bevel=0.006, shadow=0.3, outline=0.5)
        cv.over('#2a3038', lines([((XMIN - 0.05, deck - 0.04), (0.02, deck - 0.04))] + [((x, deck - 0.04), (x, deck - 0.015)) for x in np.arange(XMIN, 0.02, 0.012)], 0.003) * 0.9)
    return fin(cv, 'silver', 'silver')


def seated_statue(cv, x, top, h, col='#f2f0ea'):
    """Frontal seated marble statue whose seat bottom rests at `top + h`."""
    s = h
    cv.shape(rrect(x - s * 0.2, top + s * 0.2, x + s * 0.2, top + s * 0.6, s * 0.05), darken(col, 0.12), bevel=s * 0.06, gloss=0.3, shadow=0.35, outline=0.6)
    m = union(ell(x, top + s * 0.12, s * 0.1, s * 0.115),                                             # head
              rect(x - s * 0.045, top + s * 0.2, x + s * 0.045, top + s * 0.28),                       # neck
              poly([(x - s * 0.24, top + s * 0.3), (x + s * 0.24, top + s * 0.3), (x + s * 0.2, top + s * 0.62), (x - s * 0.2, top + s * 0.62)]),
              ell(x - s * 0.24, top + s * 0.33, s * 0.07, s * 0.06), ell(x + s * 0.24, top + s * 0.33, s * 0.07, s * 0.06),
              line([(x - s * 0.27, top + s * 0.34), (x - s * 0.3, top + s * 0.55), (x - s * 0.18, top + s * 0.64)], s * 0.1),   # arms on the knees
              line([(x + s * 0.27, top + s * 0.34), (x + s * 0.3, top + s * 0.55), (x + s * 0.18, top + s * 0.64)], s * 0.1),
              ell(x - s * 0.15, top + s * 0.67, s * 0.13, s * 0.08), ell(x + s * 0.15, top + s * 0.67, s * 0.13, s * 0.08),  # knees
              poly([(x - s * 0.27, top + s * 0.68), (x + s * 0.27, top + s * 0.68), (x + s * 0.3, top + s), (x - s * 0.3, top + s)]))  # drapery
    cv.shape(m, vgrad(lighten(col, 0.3), darken(col, 0.18), top, top + s), bevel=s * 0.06, gloss=0.4, shadow=0.45, outline=0.6)
    cv.mul(lines([((x, top + s * 0.72), (x - s * 0.03, top + s)), ((x - s * 0.15, top + s * 0.75), (x - s * 0.2, top + s)), ((x + s * 0.15, top + s * 0.75), (x + s * 0.2, top + s))],
                 mw(0.006, 0.003)) * m, 0.25)


@reg
def hz_humboldt_university():
    cv = Canvas(71205)
    cv.fill(vgrad('#6e90b4', '#e0e6ea', 0.0, 0.62))
    n = noise(cv.rng, 4, 3)
    cv.over('#ffffff', clip01((n - 0.5) * 2.2) * 0.45 * band(-0.1, 0.45))
    cv.over(vgrad('#d8d2c4', '#a29c8e', 0.68, 1.0), band(0.70, 1.1))
    CR = '#efe2c2'
    SL = '#5a6270'
    # the long main front
    bx0, bx1 = 0.21, 0.79
    cv.shape(rect(bx0, 0.345, bx1, 0.645), vgrad('#f4e8cc', '#cdbf9e', 0.34, 0.65), bevel=0.01, gloss=0.12, shadow=0.45, outline=0.6)
    cv.shape(poly([(bx0 - 0.01, 0.35), (bx1 + 0.01, 0.35), (bx1 - 0.04, 0.285), (bx0 + 0.04, 0.285)]), vgrad('#6a7280', '#454b56', 0.28, 0.35), bevel=0.01,
             gloss=0.3, shadow=0.3, outline=0.6)
    cv.shape(rect(bx0, 0.555, bx1, 0.645), '#e2d4b2', bevel=0.004, gloss=0.1, shadow=0, outline=0.3)
    cv.mul(lines([((bx0, y), (bx1, y)) for y in (0.575, 0.60, 0.625)], mw(0.004, 0.002)) * rect(bx0, 0.555, bx1, 0.645), 0.15)
    wn = []
    for x in np.arange(bx0 + 0.035, bx1 - 0.02, 0.05):
        if 0.39 < x < 0.61:
            continue
        wn += [(x - 0.012, 0.375, x + 0.012, 0.425), (x - 0.012, 0.465, x + 0.012, 0.52), (x - 0.012, 0.575, x + 0.012, 0.625)]
    cv.shape(rects(wn), vgrad('#5a6878', '#2a323c', 0.37, 0.63), bevel=0.003, depth=-1, shadow=0, outline=0.3)
    # the columned centre
    cv.shape(rect(0.39, 0.31, 0.61, 0.645), vgrad('#f8eed4', '#d4c6a6', 0.31, 0.65), bevel=0.01, gloss=0.15, shadow=0.4, outline=0.6)
    cv.shape(rect(0.385, 0.295, 0.615, 0.33), '#f6ecd4', bevel=0.006, gloss=0.2, shadow=0.3, outline=0.55)
    for x in np.linspace(0.415, 0.585, 4):
        cv.shape(rect(x - 0.013, 0.345, x + 0.013, 0.545), hgrad('#fffaf0', '#c8bc9e', x - 0.013, x + 0.013), bevel=0.008, gloss=0.3, shadow=0.35, outline=0.55)
    cv.shape(rects([(x - 0.011, 0.38, x + 0.011, 0.43) for x in (0.455, 0.545)] + [(x - 0.011, 0.47, x + 0.011, 0.52) for x in (0.455, 0.545)]), '#3a4450',
             bevel=0.003, depth=-1, shadow=0, outline=0.3)
    cv.shape(union(rect(0.475, 0.585, 0.525, 0.645), ell(0.5, 0.585, 0.025, 0.02)), '#3a3028', bevel=0.004, depth=-1, shadow=0, outline=0.4)
    # the forward wings framing the forecourt
    for sg in (-1, 1):
        x0, x1 = (0.03, 0.21) if sg < 0 else (0.79, 0.97)
        cv.shape(poly([(0.21 if sg < 0 else 0.79, 0.345), (0.21 if sg < 0 else 0.79, 0.645), (x1 if sg < 0 else x0, 0.72), (x1 if sg < 0 else x0, 0.39)]),
                 '#d8caa8' if sg < 0 else '#c8b896', bevel=0.004, gloss=0.1, shadow=0.3, outline=0.5)
        wm = rect(x0, 0.39, x1, 0.74)
        cv.shape(wm, vgrad('#f4e8cc', '#c8ba98', 0.39, 0.74), bevel=0.01, gloss=0.12, shadow=0.45, outline=0.6)
        cv.shape(poly([(x0 - 0.01, 0.395), (x1 + 0.01, 0.395), (x1 - 0.03, 0.335), (x0 + 0.03, 0.335)]), vgrad('#6a7280', '#454b56', 0.33, 0.4), bevel=0.01,
                 gloss=0.3, shadow=0.3, outline=0.6)
        cv.shape(rects([(x - 0.013, y, x + 0.013, y + 0.06) for x in np.arange(x0 + 0.035, x1 - 0.02, 0.055) for y in (0.43, 0.53, 0.64)]),
                 vgrad('#5a6878', '#2a323c', 0.43, 0.7), bevel=0.003, depth=-1, shadow=0, outline=0.3)
    if WIDE:
        for x in (-0.20, -0.08, 1.08, 1.20):
            K.tree(cv, x, 0.86, 0.46, 'round', leaf='#4a8a3e')
    # railing and gate piers
    cv.over('#2a2e34', lines([((x, 0.715), (x, 0.79)) for x in np.arange(0.21, 0.79, mw(0.018, 0.011))] + [((0.21, 0.725), (0.79, 0.725)), ((0.21, 0.785), (0.79, 0.785))],
                             mw(0.006, 0.003)) * 0.85)
    for x in (0.42, 0.58):
        cv.shape(rect(x - 0.018, 0.68, x + 0.018, 0.80), '#c8c0ae', bevel=0.008, gloss=0.2, shadow=0.35, outline=0.55)
        cv.shape(ell(x, 0.675, 0.02, 0.012), '#d8d0be', bevel=0.006, shadow=0.2, outline=0.5)
    # the two seated marble statues on their pedestals
    for x in (0.30, 0.70):
        cv.shape(rect(x - 0.055, 0.665, x + 0.055, 0.86), vgrad('#a8a8a8', '#6a6a6e', 0.66, 0.86), bevel=0.012, gloss=0.25, shadow=0.45, outline=0.6)
        cv.shape(rect(x - 0.065, 0.65, x + 0.065, 0.675), '#b8b8b8', bevel=0.006, gloss=0.3, shadow=0.3, outline=0.55)
        seated_statue(cv, x, 0.49, 0.16)
    # lime trees at the corners
    K.tree(cv, 0.06, 0.92, 0.36, 'round', leaf='#4a8a3e')
    K.tree(cv, 0.94, 0.92, 0.34, 'round', leaf='#4a8a3e')
    if WIDE:
        # a carriage under the limes and people streaming in and out
        cx = 0.99
        cv.shape(rrect(cx - 0.10, 0.75, cx + 0.03, 0.865, 0.02), '#2a2a30', bevel=0.014, gloss=0.4, shadow=0.4, outline=0.6)
        cv.shape(rect(cx - 0.08, 0.77, cx - 0.04, 0.82), '#6a7a8a', bevel=0.004, gloss=0.5, shadow=0, outline=0.4)
        cv.shape(ells([(cx - 0.07, 0.885, 0.035, 0.035), (cx + 0.01, 0.885, 0.035, 0.035)]), '#4a3a2a', bevel=0.008, gloss=0.2, shadow=0.3, outline=0.6)
        cv.shape(line([(cx + 0.03, 0.83), (cx + 0.10, 0.815)], 0.006), '#3a2a1a', bevel=0.002, shadow=0.2, outline=0.4)
        hx_ = cx + 0.15
        horse = union(ell(hx_, 0.80, 0.065, 0.032),
                      lines([((hx_ - 0.045, 0.81), (hx_ - 0.05, 0.915)), ((hx_ - 0.025, 0.81), (hx_ - 0.02, 0.915)),
                             ((hx_ + 0.03, 0.81), (hx_ + 0.035, 0.915)), ((hx_ + 0.05, 0.81), (hx_ + 0.06, 0.915))], 0.013),
                      line([(hx_ + 0.05, 0.795), (hx_ + 0.075, 0.74)], 0.03),
                      rot(ell(hx_ + 0.095, 0.745, 0.03, 0.014), -35, hx_ + 0.095, 0.745),
                      line([(hx_ - 0.06, 0.79), (hx_ - 0.08, 0.85)], 0.012))
        cv.shape(horse, '#6a4a30', bevel=0.01, gloss=0.3, shadow=0.35, outline=0.6)
        cv.shape(line([(hx_ + 0.055, 0.77), (hx_ + 0.07, 0.735)], 0.01), '#2a1a10', bevel=0.003, shadow=0, outline=0.3)
        for (x, b, c, d) in ((0.36, 0.84, '#2a2a30', 1), (0.44, 0.86, '#3a3020', -1), (0.62, 0.85, '#2a3040', 1), (-0.04, 0.90, '#3a2a2a', 1), (0.86, 0.90, '#2a2a30', -1)):
            person(cv, x, b, 0.13, d=d, coat=c, skin='#e4b08c', hair='#4a3020', hat='cap' if c != '#2a2a30' else None, hatc='#2a2a30', arm=(30, 60))
    return fin(cv, 'gold', 'gold')


@reg
def hz_berkeley_radiation_laboratory():
    cv = Canvas(71206)
    cv.fill(vgrad('#d8c4a0', '#9a8466', 0.0, 0.85))
    # high windows on the campus hills and the bay
    for x in np.arange(XMIN - 0.04, XMAX, 0.24):
        wm = rect(x + 0.02, 0.05, x + 0.20, 0.28)
        cv.shape(rect(x + 0.01, 0.04, x + 0.21, 0.29), '#7a6a50', bevel=0.006, shadow=0.3, outline=0.5)
        cv.over(vgrad('#9cc8ec', '#e4f0f8', 0.05, 0.18), wm)
        cv.over('#4a8ac0', wm * band(0.17, 0.205))
        hl = poly([(x + 0.02, 0.20), (x + 0.07, 0.165), (x + 0.13, 0.18), (x + 0.20, 0.155), (x + 0.20, 0.29), (x + 0.02, 0.29)])
        cv.over('#a8a060', wm * hl)
        cv.over('#5a6048', lines([((x + 0.08, 0.05), (x + 0.08, 0.28)), ((x + 0.14, 0.05), (x + 0.14, 0.28)), ((x + 0.02, 0.165), (x + 0.20, 0.165))],
                                 mw(0.008, 0.004)) * wm)
    cv.add('#fff0c8', poly([(0.0, 0.28), (0.4, 0.28), (0.9, 0.85), (0.4, 0.85)], soft=10) * 0.16)
    cv.over(vgrad('#b0aa9e', '#78746a', 0.80, 1.0), band(0.80, 1.1))
    ST = '#6a7686'
    stg = lambda a, b: hgrad('#9aa6b4', '#4a5462', a, b)
    # the magnet yoke
    cv.shape(rect(0.12, 0.30, 0.88, 0.40), vgrad('#a8b2be', '#56606c', 0.3, 0.4), bevel=0.02, gloss=0.4, shadow=0.5, outline=0.65)
    cv.shape(rect(0.12, 0.70, 0.88, 0.80), vgrad('#98a2ae', '#4a5460', 0.7, 0.8), bevel=0.02, gloss=0.4, shadow=0.5, outline=0.65)
    for (a, b) in ((0.12, 0.23), (0.77, 0.88)):
        cv.shape(rect(a, 0.39, b, 0.71), stg(a, b), bevel=0.02, gloss=0.4, shadow=0.45, outline=0.65)
    cv.shape(ells([(x, y, 0.009, 0.009) for x in np.arange(0.16, 0.86, 0.06) for y in (0.32, 0.38, 0.72, 0.78)]), '#c8d0da', bevel=0.004, gloss=0.6, shadow=0.15, outline=0.4)
    # copper coil tanks and the thin vacuum chamber between them
    for (y0, y1) in ((0.40, 0.495), (0.585, 0.68)):
        cm = rect(0.27, y0, 0.73, y1)
        cv.shape(cm, hgrad('#f0a868', '#8a4a1c', 0.27, 0.73), bevel=0.02, gloss=0.6, shadow=0.35, outline=0.6, grad=0)
        cv.mul(lines([((0.27, y), (0.73, y)) for y in np.arange(y0 + 0.015, y1, mw(0.022, 0.012))], mw(0.005, 0.0025)) * cm, 0.25)
    cv.shape(rect(0.25, 0.495, 0.75, 0.585), vgrad('#c8d0d8', '#6a7480', 0.495, 0.585), bevel=0.014, gloss=0.5, shadow=0.35, outline=0.6)
    cv.glow(rect(0.27, 0.53, 0.73, 0.55), '#a050ff', 0.03, 0.6)
    # beam port with its violet glow
    cv.shape(rect(0.75, 0.52, 0.95, 0.56), hgrad('#c8d0d8', '#7a8490', 0.75, 0.95), bevel=0.01, gloss=0.5, shadow=0.35, outline=0.6)
    cv.shape(rect(0.90, 0.505, 0.93, 0.575), '#8a94a0', bevel=0.006, gloss=0.5, shadow=0.2, outline=0.55)
    glowdot(cv, 0.94, 0.54, 0.016, '#c080ff', g=4.0)
    cv.glow(ell(0.94, 0.54, 0.03), '#a050ff', 0.06, 0.8)
    # physicists in shirtsleeves on the top of the yoke
    crew = [(0.36, 1, '#f2f0ea', 0), (0.47, 1, '#dfe6f0', (40, 60)), (0.59, -1, '#f4ece0', 0), (0.71, -1, '#e8e8ec', (100, 130))]
    s = mw(0.19, 0.17)
    for (x, d, c, arm) in crew:
        person(cv, x, 0.305, s, d=d, coat=c, legs='#3a3e48', skin='#e4b08c', hair='#3a2a1c', arm=arm)
    if WIDE:
        for (x, b, c, d, arm) in ((-0.15, 0.95, '#f6f6f6', 1, (60, 90)), (-0.05, 0.94, '#e8eef4', 1, (80, 100)), (0.04, 0.96, '#f2f0ea', 1, 0),
                                  (1.02, 0.95, '#c8b490', -1, (70, 110)), (1.12, 0.94, '#f6f6f6', -1, (60, 90))):
            hnd, _, _ = person(cv, x, b, 0.32, d=d, coat=c, legs='#3a3e48', skin='#e4b08c', hair='#3a2a1c', arm=arm)
            if hnd is not None and arm:
                cv.shape(rect(hnd[0] - 0.018, hnd[1] - 0.025, hnd[0] + 0.018, hnd[1] + 0.02), '#8a6a3a', bevel=0.004, gloss=0.2, shadow=0.25, outline=0.55)
        for x in (-0.24, 1.22):
            cv.shape(rect(x - 0.02, 0.0, x + 0.02, 0.82), stg(x - 0.02, x + 0.02), bevel=0.01, gloss=0.4, shadow=0.4, outline=0.6)
    return fin(cv, 'gold', 'gold')


def page_globe(cv, cx, cy, r, n=40, tilt=22, tile=None, lw=None, k=3, front_tiles=True):
    """Translucent globe of small open pages joined by lines of light."""
    tile = tile or mw(0.022, 0.014)
    lw = lw or mw(0.008, 0.0035)
    golden = math.pi * (3 - math.sqrt(5))
    a = math.radians(tilt)
    P = []
    for i in range(n):
        yv = 1 - 2 * (i + 0.5) / n
        rr = math.sqrt(1 - yv * yv)
        th = golden * i
        X_, Y_, Z_ = math.cos(th) * rr, yv, math.sin(th) * rr
        P.append((X_, Y_ * math.cos(a) - Z_ * math.sin(a), Y_ * math.sin(a) + Z_ * math.cos(a)))
    P = np.array(P)
    links = set()
    for i in range(n):
        dd = np.sum((P - P[i]) ** 2, axis=1)
        for j in np.argsort(dd)[1:k + 1]:
            links.add((min(i, j), max(i, j)))
    sx = lambda p: (cx + r * p[0], cy - r * p[1])
    cv.over('#7a9aff', ell(cx, cy, r) * 0.07)
    cv.glow(ring(cx, cy, r, r, 0.01), '#6a8aff', 0.03, 0.4)
    back = [(sx(P[i]), sx(P[j])) for (i, j) in links if P[i][2] + P[j][2] < 0]
    front = [(sx(P[i]), sx(P[j])) for (i, j) in links if P[i][2] + P[j][2] >= 0]
    cv.add('#8aa8ff', lines(back, lw) * 0.35)
    cv.add('#a8c0ff', ells([(sx(p)[0], sx(p)[1], tile * 0.3, tile * 0.3) for p in P if p[2] < 0]) * 0.5)
    fm = lines(front, lw)
    cv.glow(fm, '#ffd890', 0.012, 0.6)
    cv.add('#fff0c8', fm * 0.75)
    tiles = []
    for p in P:
        if p[2] < 0:
            continue
        x, y = sx(p)
        w = tile * (0.7 + 0.5 * p[2])
        ang = math.degrees(math.atan2(p[1], p[0])) * 0.3
        q = rp([(x - w, y - w * 0.7), (x + w, y - w * 0.7), (x + w, y + w * 0.7), (x - w, y + w * 0.7)], ang, (x, y))
        tiles.append(q)
    if front_tiles:
        tm = polys(tiles)
        cv.glow(tm, '#ffe8b0', tile * 1.5, 0.7)
        cv.shape(tm, '#fff8e8', bevel=0.003, gloss=0.3, shadow=0, outline=0.35, ow=mw(0.005, 0.003))
        cv.mul(lines([((q[0][0] * 0.5 + q[1][0] * 0.5, q[0][1] * 0.5 + q[1][1] * 0.5), (q[3][0] * 0.5 + q[2][0] * 0.5, q[3][1] * 0.5 + q[2][1] * 0.5)) for q in tiles],
                     mw(0.004, 0.002)) * tm, 0.35)
    return P


@reg
def hz_open_encyclopedia():
    cv = Canvas(71207)
    cv.fill(vgrad('#081034', '#1a2a66', 0.0, 0.9))
    # tall arched windows on the night
    for x in np.arange(XMIN + 0.08, XMAX, 0.24 if WIDE else 0.3):
        wm = union(rect(x - 0.05, 0.12, x + 0.05, 0.62), ell(x, 0.12, 0.05, 0.05))
        cv.over('#24346e', wm * 0.8)
        cv.over('#0c143a', lines([((x, 0.07), (x, 0.62)), ((x - 0.05, 0.30), (x + 0.05, 0.30)), ((x - 0.05, 0.46), (x + 0.05, 0.46))], mw(0.008, 0.005)) * wm)
    if WIDE:
        rng = cv.rng
        for (x0, x1) in ((XMIN, 0.05), (0.95, XMAX)):
            for (y0, y1) in ((0.40, 0.50), (0.52, 0.62)):
                x = x0
                while x < x1:
                    w = 0.012 + 0.012 * rng.random()
                    cv.shape(rect(x, y0 + 0.02 * rng.random(), x + w - 0.002, y1), ['#3a2a4a', '#2a3a5a', '#5a3a2a', '#2a4a3a'][int(rng.integers(0, 4))],
                             bevel=0.003, shadow=0, outline=0.3, grad=0)
                    x += w
                cv.shape(rect(x0, y1, x1, y1 + 0.012), '#2a1e14', bevel=0.003, shadow=0.3, outline=0.4)
    cv.over(vgrad('#1a1e3a', '#0a0c1a', 0.68, 1.0), band(0.70, 1.1))
    # soft gold reading lamps
    lamps = [(0.10, 0.70), (0.90, 0.70)] + ([(-0.16, 0.80), (1.16, 0.80), (-0.05, 0.74), (1.05, 0.74)] if WIDE else [])
    for (x, y) in lamps:
        d = np.sqrt((XN - x) ** 2 + (YN - y) ** 2)
        cv.add('#ffc860', clip01(1 - d / 0.3) ** 2 * 0.5)
        cv.shape(union(ell(x, y - 0.03, 0.035, 0.022) * band(-1, y - 0.028), rect(x - 0.004, y - 0.03, x + 0.004, y + 0.03)), '#c89a3a', bevel=0.006, gloss=0.6,
                 shadow=0.2, outline=0.5)
    if WIDE:
        # long tables in perspective with people at glowing laptops
        skins = ['#e4b08c', '#8a5a3a', '#c8916a', '#f0c8a8', '#a8724e', '#e0aa82']
        hairs = ['#2a1a10', '#1a1410', '#8a5a2a', '#c8c4bc', '#1a1410', '#d0a050']
        coats = ['#7a3a3a', '#3a6a5a', '#5a4a7a', '#8a6a3a', '#3a4a7a', '#6a6a3a']
        for sg in (-1, 1):
            # far table: readers seen across it, laptops facing them
            for (ty, s, xs) in ((0.70, 0.22, (0.58, 0.67)), (0.86, 0.30, (0.51, 0.61, 0.71))):
                for i, xo in enumerate(xs):
                    x = 0.5 + sg * xo
                    k = (i + (3 if ty > 0.8 else 0) + (1 if sg > 0 else 0)) % 6
                    seated(cv, x, ty + s * 0.05, s, d=1 if (i % 2) else -1, coat=coats[k], skin=skins[k], hair=hairs[k], lean=0.15,
                           hand=(x + (0.05 if (i % 2) else -0.05) * s / 0.3, ty - s * 0.1))
                x0, x1 = 0.5 + sg * (xs[0] - 0.07), 0.5 + sg * (xs[-1] + 0.07)
                x0, x1 = min(x0, x1), max(x0, x1)
                cv.shape(rect(x0, ty - s * 0.12, x1, ty - s * 0.03), vgrad('#6a4428', '#3a2414', ty - s * 0.12, ty), bevel=0.006, gloss=0.4, shadow=0.45, outline=0.6)
                cv.shape(rect(x0, ty - s * 0.03, x1, ty + s * 0.1), '#24160c', bevel=0.004, gloss=0.2, shadow=0.2, outline=0.5)
                for xo in xs:
                    lx = 0.5 + sg * xo
                    lid = poly([(lx - s * 0.12, ty - s * 0.12), (lx + s * 0.12, ty - s * 0.12), (lx + s * 0.1, ty - s * 0.32), (lx - s * 0.1, ty - s * 0.32)])
                    cv.shape(lid, '#3a3e4a', bevel=0.004, gloss=0.5, shadow=0.3, outline=0.55)
                    cv.add('#9ad0ff', ell(lx, ty - s * 0.22, s * 0.3, s * 0.2, soft=8) * 0.18)
                    cv.add('#d8e8f0', ell(lx, ty - s * 0.22, s * 0.02) * 0.6)
                lmx = 0.5 + sg * (xs[-1] + 0.045)
                d = np.sqrt((XN - lmx) ** 2 + (YN - ty + s * 0.3) ** 2)
                cv.add('#ffc860', clip01(1 - d / 0.18) ** 2 * 0.45)
                cv.shape(union(ell(lmx, ty - s * 0.32, s * 0.12, s * 0.07) * band(-1, ty - s * 0.31), rect(lmx - 0.003, ty - s * 0.32, lmx + 0.003, ty - s * 0.12)),
                         '#c89a3a', bevel=0.004, gloss=0.6, shadow=0.2, outline=0.5)
            # volunteers on ladders adding pages to the globe
            lx0 = 0.5 + sg * 0.47
            cv.shape(lines([((lx0, 0.86), (lx0 - sg * 0.12, 0.28)), ((lx0 + 0.035, 0.86), (lx0 - sg * 0.12 + 0.035, 0.28))], 0.008) , '#8a6a3a', bevel=0.003, shadow=0.2,
                     outline=0.4)
            cv.shape(lines([((lx0 - sg * 0.12 * f, 0.86 - 0.58 * f), (lx0 - sg * 0.12 * f + 0.035, 0.86 - 0.58 * f)) for f in np.linspace(0.05, 0.95, 10)], 0.006),
                     '#8a6a3a', bevel=0.002, shadow=0.1, outline=0.3)
            hx = lx0 - sg * 0.09 + 0.017
            hnd, _, _ = person(cv, hx, 0.54, 0.24, d=-sg, coat=['#3a6a9a', '#9a4a3a'][sg > 0], skin='#e0aa82', hair='#2a1a10', arm=(140, 160))
            if hnd is not None:
                cv.glow(rect(hnd[0] - 0.015, hnd[1] - 0.02, hnd[0] + 0.015, hnd[1] + 0.005), '#ffe8b0', 0.02, 0.6)
                cv.shape(rect(hnd[0] - 0.015, hnd[1] - 0.02, hnd[0] + 0.015, hnd[1] + 0.005), '#fff8e8', bevel=0.003, shadow=0, outline=0.35)
    # the great book and its pages rising into the globe
    gc = (0.51, 0.335, 0.25)
    bk = open_book(cv, 0.5, 0.665, 0.845, 0.80, cover='#2a1e3a', pages='#fff6e0', thick=0.03, rows=5, ink='#9a8a7a', ink_a=0.35, margin=(0.18, 0.12))
    pm = union(*[poly(t + b[::-1]) for (t, b) in bk['pages']])
    cv.glow(pm, '#fff0c0', 0.06, 0.7)
    cv.add('#fff4d8', pm * 0.25)
    rng = np.random.default_rng(7120)
    tiles = []
    dots = []
    for i in range(16 if ICON else 26):
        t = rng.random()
        sgx = rng.choice([-1, 1])
        x = 0.5 + sgx * (0.03 + 0.18 * rng.random()) * (1 - t * 0.5)
        y = 0.64 - t * 0.12
        if t < 0.65:
            w = mw(0.03, 0.02) * (1 - t * 0.6)
            tiles.append(rp([(x - w, y - w * 0.65), (x + w, y - w * 0.65), (x + w, y + w * 0.65), (x - w, y + w * 0.65)], rng.uniform(-35, 35), (x, y)))
        else:
            dots.append((x, y, mw(0.008, 0.005), mw(0.008, 0.005)))
    tm = polys(tiles)
    cv.glow(tm, '#ffe8b0', 0.02, 0.8)
    cv.shape(tm, '#fff8ea', bevel=0.003, gloss=0.3, shadow=0, outline=0.35)
    if dots:
        cv.add('#fff0c8', ells(dots))
    page_globe(cv, gc[0], gc[1], gc[2], n=34 if ICON else 70, tile=mw(0.024, 0.013), k=3)
    return fin(cv, 'gold', 'gold')


if __name__ == '__main__':
    from sheet import run
    run('icons_r7_tu', 'r7_tu', procs=int(os.environ.get('PAINT_PROCS', '2' if MODE == 'splash' else '6')))
