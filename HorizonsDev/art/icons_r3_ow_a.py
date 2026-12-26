"""Horizons round 3 "Orbitals", batch OW (wonders), painter A: 10 World / National Wonders.

One scene function per wonder renders both the 64 px button (icon mode) and the 720 x 480 splash.
World Wonders finish with fin(cv, 'gold', 'gold'), National Wonders with fin(cv, 'silver', 'silver').
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
from icons_r2_fw_a import rects, lines, ells, polys, glowdot, fig, globe, bez, blade


# ============================================================== local helpers
def _norm(v):
    n = math.sqrt(sum(a * a for a in v))
    return tuple(a / n for a in v)


def local_xy(cx, cy, ang):
    """Screen pixel grid -> local (unrotated) coordinates of a shape built at angle 0 and rotated by ang (CCW)."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    lx = cx - sa * (YN - cy) + ca * (XN - cx)
    ly = cy + ca * (YN - cy) + sa * (XN - cx)
    return lx, ly


def drum(cv, cx, cy, R, L, e, ang, col, capcol=None, light=(-0.55, -0.7, 0.75), outline=0.5, amb=0.18, spec=0.35,
         cap=True, draw=True):
    """Cylinder of radius R and length L, axis along local +x rotated by ang (CCW); the end cap at +x faces the viewer
    and is drawn as an ellipse of half-width e. Returns a dict of masks and a strip(t0, t1) helper (t in 0..1 along
    the axis from the back cap to the front cap) for window bands / colour rings."""
    x0, x1 = cx - L / 2, cx + L / 2
    r_ = lambda m: rot(m, ang, cx, cy) if ang else m
    sil = r_(union(ell(x0, cy, e, R), rect(x0, cy - R, x1, cy + R), ell(x1, cy, e, R)))
    capm = r_(ell(x1, cy, e, R))
    side = sub(sil, capm)
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    lx, ly = local_xy(cx, cy, ang)
    v = np.clip((ly - cy) / R, -1, 1)
    w = np.sqrt(np.clip(1 - v * v, 0, 1))
    Lv = _norm(light)
    lam = v * sa * Lv[0] + v * ca * Lv[1] + w * Lv[2]
    shade = amb + (1.05 - amb) * np.clip(lam, 0, 1.2)
    hl = np.clip(lam - 0.86, 0, 1) * 6 * spec

    def strip(t0, t1):
        ta, tb = x0 + L * t0, x0 + L * t1

        def A(t):
            return sub(rect(x0 - e - 0.05, cy - R, t, cy + R), ell(t, cy, e, R))
        return r_(sub(A(tb), A(ta))) * side

    def hoop(t, wd=0.006):
        t_ = x0 + L * t
        return r_(arc(t_, cy, e, R, 90, 270, wd)) * side

    if draw:
        base = col if isinstance(col, np.ndarray) else full3(col)
        colr = np.clip(base * shade[..., None] + hl[..., None], 0, 1)
        if outline:
            cv.over((0.02, 0.02, 0.04), np.clip(blur(sil, 0.004) * 2.4, 0, 1) * outline)
        cv.over(colr, side)
        if cap:
            cc = capcol if capcol is not None else mix(col, '#ffffff', 0.0) * (amb + 0.7 * max(0.0, ca * Lv[0] - sa * Lv[1] + 0.5 * Lv[2]))
            cv.over(np.clip(C(cc) if not isinstance(cc, np.ndarray) else cc, 0, 1), capm)
            cv.add('#ffffff', sub(capm, shift(capm, 0.004, 0.005)) * 0.35)
    return dict(sil=sil, side=side, cap=capm, strip=strip, hoop=hoop, lx=lx, ly=ly, shade=shade, x0=x0, x1=x1)


def sphere(cx, cy, r, light=(-0.55, -0.7, 0.75)):
    """Per-pixel geometry of a sphere: disc mask, normal components and Lambert term."""
    disc = ell(cx, cy, r, soft=1.2)
    nx, ny = (XN - cx) / r, (YN - cy) / r
    nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
    Lv = _norm(light)
    lam = nx * Lv[0] + ny * Lv[1] + nz * Lv[2]
    return disc, nx, ny, nz, lam


def crescent(cv, cx, cy, r, base='#1f6fc8', lit='#bfe4ff', dx=-0.1, dy=-0.12, land=None):
    """Planet in near-total shadow, lit along the edge facing (dx, dy)."""
    disc = ell(cx, cy, r, soft=1.5)
    cv.over(darken(base, 0.82), disc)
    inner = ell(cx - dx * r, cy - dy * r, r * 1.02, soft=4.0)
    lm = np.clip(disc - inner, 0, 1)
    g = rgrad(cx + dx * r * 2, cy + dy * r * 2, r * 2.4, lit, base)
    if land is not None:
        n = np.clip((noise(cv.rng, 4.0 / max(r, 0.1), 3) - 0.55) * 6, 0, 1)[..., None]
        g = g * (1 - 0.5 * n) + C(land) * 0.5 * n
    cv.over(g, blur(lm, 0.004))
    cv.add('#6fb6ff', np.clip(blur(lm, 0.02) - disc * 0.6, 0, 1) * 0.8)
    return disc


def sunglow(cv, x, y, r, col='#fff3d0', halo=4.0, strength=0.9):
    d = np.sqrt((XN - x) ** 2 + (YN - y) ** 2)
    cv.add('#ffd27a', np.clip(1 - d / (r * halo * 2.2), 0, 1) ** 2.2 * 0.5 * strength)
    cv.add(col, np.clip(1 - d / (r * halo), 0, 1) ** 2 * strength)
    cv.over('#fffdf4', ell(x, y, r, soft=2.0))


def blackspace(cv, tint='#04060c', n=80, milky=None):
    K.space(cv, tint, nstars=n)
    if milky:
        nn = noise(cv.rng, 3, 4)
        bandm = np.clip(1 - np.abs((YN - 0.3) + (XN - 0.5) * 0.35) / 0.18, 0, 1)
        cv.add(milky, np.clip((nn - 0.4) * 1.6, 0, 1) * bandm * 0.18)


def floater(cv, cx, cy, s, ang, suit, d=1, arm=120, arm2=40, helmet=None):
    """A person floating in free fall: jumpsuit figure rotated by ang about its centre."""
    m, hand, (hx, hy), hr = fig(cx, cy + s * 0.5, s, d, arm=arm, arm2=arm2, stride=0.25)
    m = rot(m, ang, cx, cy)
    cv.shape(m, suit, bevel=max(0.003, s * 0.03), gloss=0.3, shadow=0.15, outline=0.5, ow=0.006)
    head = rot(ell(hx, hy, hr * 1.05), ang, cx, cy)
    cv.shape(head, helmet or '#d8a882', bevel=0.004, shadow=0, outline=0.4, ow=0.005, gloss=0.4)
    return m


def standing(cv, cx, base, s, col, d=1, arm=0, arm2=0, head='#d8a882', stride=0.1, sh=0.25):
    m, hand, (hx, hy), hr = fig(cx, base, s, d, arm=arm, arm2=arm2, stride=stride)
    cv.shape(m, col, bevel=max(0.003, s * 0.03), gloss=0.2, shadow=sh, outline=0.5, ow=0.006)
    cv.shape(ell(hx, hy, hr), head, bevel=0.004, shadow=0, outline=0.4, ow=0.005)
    return m, hand


# ============================================================== 1. Noordung's Wheel (World)
def hz_noordungs_wheel():
    cv = Canvas(30101)
    LT = (0.7, -0.5, 0.6)
    cv.LIGHT = (0.62, -0.62)
    blackspace(cv, '#05070e', 85)
    # the Sun is beyond the right edge: a soft glare
    d = np.sqrt((XN - (XMAX + 0.25)) ** 2 + (YN - 0.12) ** 2)
    cv.add('#fff0d0', np.clip(1 - d / 1.1, 0, 1) ** 2.5 * 0.45)
    # Earth below-left, lit from the right
    if WIDE:
        globe(cv, 0.0, 0.80, 0.30, '#1d5fb0', land='#6a8f4a', light=(0.8, -0.35), night=0.04, scale=3.2, thr=0.55)
    else:
        globe(cv, 0.32, 1.52, 0.66, '#1d5fb0', land='#6a8f4a', light=(0.55, -0.8), night=0.06, scale=1.6, thr=0.55)
    cx, cy, rx, ry, tl = 0.44, 0.50, 0.30, 0.19, -10
    tw = 0.072
    # cables and hoses to the observatory (and in the splash to the power module), behind the wheel
    ox, oy = 0.84, 0.25
    cab = lines([bez((cx + 0.02, cy - 0.06), (0.66, 0.24), (ox - 0.05, oy + 0.01)),
                 bez((0.70, 0.40), (0.78, 0.36), (ox - 0.03, oy + 0.04))], 0.006)
    if WIDE:
        cab = union(cab, lines([bez((0.74, 0.50), (0.92, 0.60), (1.04, 0.56)),
                                bez((ox + 0.04, oy + 0.03), (1.0, 0.36), (1.08, 0.44))], 0.007))
    cv.shape(cab, '#8a8f96', bevel=0, shadow=0, outline=0.35, ow=0.004)
    cv.add('#fff4dc', shift(cab, -0.002, -0.002) * 0.25)
    # back half of the rim
    rim = ring(cx, cy, rx, ry, tw)
    back = rot(rim * rect(-1, -1, 2, cy), tl, cx, cy)
    front = rot(rim * rect(-1, cy, 2, 2), tl, cx, cy)
    cv.shape(back, '#b4b8bc', bevel=tw * 0.45, depth=1.3, gloss=0.3, shadow=0, outline=0.5)
    # back windows (seen on the inner face of the far rim)
    a_ = math.radians(tl)
    def P(ang, k=1.0):
        x, y = rx * k * math.cos(math.radians(ang)), ry * k * math.sin(math.radians(ang))
        return cx + x * math.cos(a_) + y * math.sin(a_), cy - x * math.sin(a_) + y * math.cos(a_)
    wb = ells([(P(a)[0], P(a)[1] + 0.008, 0.007, 0.006) for a in range(195, 350, 18)])
    cv.over('#2a3a52', wb * back)
    # six spokes and the hub axle
    sp = lines([((cx, cy), P(a, 0.86)) for a in range(30, 360, 60)], 0.020)
    cv.shape(sp, '#dcdcd6', bevel=0.007, shadow=0, outline=0.5, ow=0.006)
    hub = rot(union(rect(cx - 0.034, cy - 0.10, cx + 0.034, cy + 0.02), ell(cx, cy + 0.02, 0.034, 0.016)), tl, cx, cy)
    cv.shape(hub, '#ecebe4', bevel=0.016, gloss=0.5, shadow=0, outline=0.55)
    cv.shape(rot(ell(cx, cy - 0.10, 0.034, 0.015), tl, cx, cy), '#c9c8c0', bevel=0.006, shadow=0, outline=0.5)
    cv.shape(rot(ell(cx, cy + 0.02, 0.07, 0.03) * rect(-1, cy, 2, 2), tl, cx, cy), '#d4d2ca', bevel=0.01, shadow=0, outline=0.5)
    # front half of the rim with its row of square windows
    cv.shape(front, '#f4f2ea', bevel=tw * 0.45, depth=1.4, gloss=0.45, shadow=0, outline=0.6)
    win = Z()
    for a in range(12, 172, 16):
        x, y = P(a)
        win = union(win, rot(rect(x - 0.008, y - 0.008, x + 0.008, y + 0.008), tl, x, y))
    cv.shape(win * front, '#2f4f78', bevel=0.003, shadow=0, outline=0.4, ow=0.004)
    cv.add('#ffe7a8', shift(win, 0.003, -0.003) * win * front * 0.6)
    # ochre band (the 1929 drawings colour the rim seams)
    cv.flat(rot(ring(cx, cy, rx + tw * 0.38, ry + tw * 0.38, 0.006) * rect(-1, cy, 2, 2), tl, cx, cy), '#c89a3a', 0.6)
    # the separate observatory: a small cylinder with a dome port
    dd = drum(cv, ox, oy, 0.042, 0.11, 0.017, -10, '#eceae2', light=LT, capcol='#d8d4c8')
    cv.over('#2f4f78', dd['strip'](0.55, 0.68) * 0.9)
    cv.shape(ell(ox + 0.055, oy - 0.008, 0.012, 0.022), '#3a5a86', bevel=0.004, gloss=0.8, shadow=0, outline=0.4)
    if WIDE:
        # power module with the great concave mirror catching the Sun
        mx, my = 1.10, 0.52
        drum(cv, mx - 0.02, my + 0.10, 0.04, 0.14, 0.016, -10, '#e4e2da', light=LT, capcol='#cdc9bc')
        mir = rot(ell(mx, my, 0.085, 0.15), 8, mx, my)
        cv.shape(rot(ell(mx + 0.012, my, 0.085, 0.15), 8, mx, my), '#8a8a86', bevel=0.01, shadow=0, outline=0.6)
        cv.shape(mir, rgrad(mx + 0.03, my - 0.04, 0.17, '#fff1b8', '#9a6a22'), bevel=0.02, depth=-1.2, gloss=0.2, shadow=0, outline=0.6)
        cv.glow(ell(mx + 0.03, my - 0.05, 0.03), '#ffe6a0', 0.05, 0.8)
        # a hose reel and a drifting supply canister at the left, sunlit from the right
        dd2 = drum(cv, -0.10, 0.26, 0.030, 0.09, 0.012, 25, '#e6e2d6', light=LT, capcol='#cfc8b4')
        cv.over('#c0392b', dd2['strip'](0.4, 0.55) * 0.9)
        cv.shape(lines([bez((-0.06, 0.24), (0.06, 0.30), (cx - rx + 0.02, cy - 0.04))], 0.004), '#8a8f96', bevel=0, shadow=0, outline=0.3, ow=0.003)
    return fin(cv, 'gold', 'gold')


# ============================================================== 2. Orbital Heritage Trust (National)
def hz_orbital_heritage_trust():
    cv = Canvas(30102)
    cv.fill(rgrad(0.5, 0.42, 0.95, '#1a2a50', '#04070f'))
    K.stars(cv, 45)
    # the glass hall: dome ribs
    grx = 0.95 if WIDE else 0.56
    ribs = Z()
    for k in (1.0, 0.72, 0.42):
        ribs = union(ribs, arc(0.5, 1.02, grx * k, 0.92, 180, 360, 0.005))
    for k in (0.5, 0.78):
        ribs = union(ribs, arc(0.5, 1.02, grx, 0.92 * k, 180, 360, 0.004))
    cv.add('#7fa8e0', ribs * 0.35)
    cv.add('#3a5a9a', sub(ell(0.5, 1.02, grx, 0.92, soft=6.0), ell(0.5, 1.02, grx - 0.05, 0.87, soft=10.0)) * 0.35)
    # far window with the Moon
    if WIDE:
        K.planet(cv, 1.04, 0.24, 0.10, 'moon', light=(-0.7, -0.4))
    else:
        K.planet(cv, 0.83, 0.17, 0.05, 'moon', light=(-0.7, -0.4))
    # warm spotlight from above
    cone = poly([(0.44, -0.05), (0.56, -0.05), (0.98, 0.95), (0.02, 0.95)], soft=14.0)
    cv.add('#ffcf80', cone * 0.16)
    cv.add('#ffc870', ell(0.5, 0.56, 0.46, 0.32, soft=30.0) * 0.30)
    if WIDE:
        # the visitors' gallery: a curved, warmly lit deck with a rail and standing onlookers
        gy = lambda x: 0.88 - 0.10 * (x - 0.5) ** 2
        deck = np.clip((YN - (0.88 - 0.10 * (XN - 0.5) ** 2)) * 300, 0, 1)
        cv.over(vgrad('#5a4026', '#1a120c', 0.80, 1.0), deck)
        rail = line([(x, gy(x) - 0.05) for x in np.linspace(XMIN - 0.1, XMAX + 0.1, 30)], 0.008)
        cv.shape(rail, '#e0b860', bevel=0.003, gloss=0.6, shadow=0, outline=0.4)
        posts = lines([((x, gy(x) - 0.05), (x, gy(x))) for x in np.linspace(XMIN, XMAX, 19)], 0.004)
        cv.over('#b08a40', posts)
        cv.add('#ffd890', line([(x, gy(x)) for x in np.linspace(XMIN - 0.1, XMAX + 0.1, 30)], 0.006) * 0.6)
        for (x, d, s) in ((-0.16, 1, 0.13), (-0.06, 1, 0.11), (0.24, 1, 0.10), (0.80, -1, 0.11), (1.10, -1, 0.13), (1.19, -1, 0.10)):
            m, hand, (hx, hy), hr = fig(x, gy(x) + 0.06, s, d, arm=(150, 140) if x in (-0.06, 1.10) else 5, arm2=0)
            cv.shape(m, '#1a1410', bevel=0.003, shadow=0, outline=0.3)
            cv.add('#ffcf80', sub(m, shift(m, 0.0, 0.004)) * 0.5)
    LT = (-0.2, -0.85, 0.6)
    # ---- Skylab, left
    sx, sy, sa = 0.33, 0.52, 22
    a = math.radians(sa)
    def SP(u, v):
        return sx + u * math.cos(a) + v * math.sin(a), sy - u * math.sin(a) + v * math.cos(a)
    # the one long wing
    wing = rot(rect(sx - 0.02, sy + 0.06, sx + 0.10, sy + 0.24), sa, sx, sy)
    cv.shape(wing, '#2a3a5c', bevel=0.006, gloss=0.5, shadow=0, outline=0.6)
    cv.over('#8fa2c8', rot(rects([(sx - 0.02, sy + 0.06 + j * 0.03, sx + 0.10, sy + 0.062 + j * 0.03) for j in range(1, 6)] +
                                 [(sx + 0.039, sy + 0.06, sx + 0.041, sy + 0.24)]), sa, sx, sy) * wing * 0.6)
    cv.shape(rot(rect(sx + 0.03, sy + 0.04, sx + 0.05, sy + 0.07), sa, sx, sy), '#9a9a90', bevel=0.003, shadow=0, outline=0.4)
    # workshop body (gold foil and white)
    b = drum(cv, sx, sy, 0.062, 0.30, 0.022, sa, '#efe9d8', light=LT, capcol='#d9cfae')
    cv.over(np.clip(full3('#e0b44a') * b['shade'][..., None] * 1.15, 0, 1), b['strip'](0.0, 0.45) * 0.95)
    cv.over('#4a3a20', union(b['hoop'](0.45, 0.004), b['hoop'](0.75, 0.004)) * 0.6)
    # docking adapter + telescope mount at the back end, with the windmill array
    px, py = SP(-0.20, 0.0)
    drum(cv, px, py, 0.03, 0.10, 0.011, sa, '#d8d6cc', light=LT, capcol='#bbb7a8')
    wx, wy = SP(-0.24, 0.0)
    for k in range(4):
        aa = 45 + 90 * k
        bl = rot(rect(wx + 0.02, wy - 0.022, wx + 0.115, wy + 0.022), aa, wx, wy)
        cv.shape(bl, '#33456a', bevel=0.006, gloss=0.5, shadow=0, outline=0.6)
        cv.over('#9fb2d6', rot(rects([(wx + 0.02 + j * 0.019, wy - 0.022, wx + 0.022 + j * 0.019, wy + 0.022) for j in range(1, 5)]), aa, wx, wy) * bl * 0.5)
    cv.shape(regpoly(wx, wy, 0.03, 8, 0.4), '#e6c060', bevel=0.01, gloss=0.6, shadow=0, outline=0.6)
    # ---- Mir, right: a ball node with modules in a cross, dark blue panels
    mx, my = 0.70, 0.56
    LT2 = (-0.4, -0.75, 0.6)
    def mod(ang, L, R, col='#eeeeea'):
        ar = math.radians(ang)
        c_ = (mx + math.cos(ar) * (L / 2 + 0.02), my - math.sin(ar) * (L / 2 + 0.02))
        return drum(cv, c_[0], c_[1], R, L, R * 0.36, ang, col, light=LT2, capcol='#c9c9c2')
    def panels(x, y, ang, w=0.10, h=0.035):
        pm = rot(union(rect(x - w - 0.012, y - h, x - 0.012, y + h), rect(x + 0.012, y - h, x + w + 0.012, y + h)), ang, x, y)
        cv.shape(pm, '#1d2c64', bevel=0.005, gloss=0.6, shadow=0, outline=0.6)
        cv.over('#6a7fc0', rot(rects([(x - w - 0.012 + j * 0.022, y - h, x - w - 0.010 + j * 0.022, y + h) for j in range(1, 10)]), ang, x, y) * pm * 0.5)
        cv.shape(rot(rect(x - w, y - 0.003, x + w, y + 0.003), ang, x, y), '#b0b0a8', bevel=0, shadow=0, outline=0.3)
    mod(90, 0.15, 0.028)              # Kvant-2 up
    panels(mx, my - 0.15, 0, 0.09, 0.03)
    mod(180, 0.13, 0.026)             # Kristall left
    mod(255, 0.14, 0.028)             # Spektr down
    panels(mx - 0.035, my + 0.15, 75, 0.08, 0.028)
    m_core = mod(-10, 0.22, 0.036)    # core module + Kvant-1 to the right
    panels(mx + 0.12, my - 0.03, 80, 0.10, 0.03)
    drum(cv, mx + 0.27, my - 0.045, 0.026, 0.09, 0.01, -10, '#e4e4de', light=LT2, capcol='#c0c0b8')
    cv.shape(ell(mx, my, 0.036), '#f0f0ea', bevel=0.02, depth=1.3, gloss=0.6, shadow=0, outline=0.6)
    # gold rim-light from the spotlight on both stations
    if WIDE:
        # floating visitors in coloured jumpsuits
        for (x, y, s, an, c, d) in ((-0.12, 0.44, 0.13, 25, '#d0452c', 1), (0.06, 0.24, 0.10, -30, '#2f8ac0', 1),
                                    (0.95, 0.34, 0.11, 35, '#e0a02a', -1), (1.13, 0.70, 0.13, -20, '#3a9a5a', -1),
                                    (0.52, 0.86, 0.09, 70, '#9a4ac0', 1), (-0.04, 0.80, 0.10, -55, '#e07a2a', 1)):
            floater(cv, x, y, s, an, c, d)
        # the curved deck rail of the hall
        cv.shape(arc(0.5, 1.6, 1.25, 0.66, 200, 340, 0.012), '#3a4a6a', bevel=0.004, shadow=0, outline=0.4)
    return fin(cv, 'silver', 'silver')


# ============================================================== 3. Kalpana One (World)
def hz_kalpana_one():
    cv = Canvas(30103)
    blackspace(cv, '#03050c', 55)
    # very close Earth: an equatorial ocean under clouds, thin bright atmosphere
    ecx, ecy, er = 0.5, 2.96, 2.2
    disc = globe(cv, ecx, ecy, er, '#155fae', land='#8a9a5a', cloud='#ffffff', light=(-0.15, -0.95), night=0.25, scale=1.4, thr=0.7)
    cv.add('#9fd4ff', np.clip(ring(ecx, ecy, er + 0.006, er + 0.006, 0.012, soft=3.0), 0, 1) * 0.9)
    cv.add('#5fa8ff', np.clip(blur(ring(ecx, ecy, er + 0.02, er + 0.02, 0.03), 0.02), 0, 1) * 0.8)
    LT = (-0.25, -0.35, 0.9)          # Sun behind the viewer
    cx, cy, R, Lh, e, an = 0.44, 0.44, 0.235, 0.17, 0.15, -22
    # spin streaks behind the drum
    st = Z()
    for k in (1.12, 1.22):
        st = union(st, rot(arc(cx + Lh / 2, cy, e * k, R * k, 100, 160, 0.004), an, cx, cy),
                   rot(arc(cx - Lh / 2, cy, e * k, R * k, 200, 260, 0.004), an, cx, cy))
    cv.add('#cfe6ff', st * 0.35)
    brushed = full3('#c9d0d8') * (0.92 + 0.12 * noise(cv.rng, 40, 2)[..., None])
    d = drum(cv, cx, cy, R, Lh, e, an, brushed, capcol=None, light=LT, spec=0.5, cap=False)
    # the band of long windows around the curved side
    wbm = d['strip'](0.30, 0.70)
    lx, ly = d['lx'], d['ly']
    cv.over(np.clip(vgrad('#3a6aa0', '#0f2440', cy - R, cy + R) * 1.0, 0, 1), wbm)
    lit = wbm * np.clip((noise(cv.rng, 30, 2) - 0.5) * 4, 0, 1)
    cv.add('#ffe2a0', lit * 0.35)
    cv.add('#e8f4ff', wbm * np.clip(1 - np.abs((ly - (cy - R * 0.55)) / (R * 0.12)), 0, 1) * 0.35)
    mull = Z()
    for k in np.linspace(-0.92, 0.92, 9):
        mull = union(mull, (np.abs(ly - (cy + R * k)) < 0.004).astype(np.float32))
    cv.over('#aab2bc', mull * wbm * 0.9)
    cv.over('#7a828c', union(d['hoop'](0.30, 0.005), d['hoop'](0.70, 0.005)) * 0.8)
    # flat end cap with the docking port at its centre
    a = math.radians(an)
    fx, fy = cx + (Lh / 2) * math.cos(a), cy - (Lh / 2) * math.sin(a)
    capc = rgrad(fx - 0.03, fy - 0.08, R * 1.3, '#eef2f6', '#8c96a2')
    cv.over(capc, d['cap'])
    rings_ = Z()
    for k in (0.35, 0.62, 0.86):
        rings_ = union(rings_, rot(ring(fx, fy, e * k, R * k, 0.004), an, fx, fy))
    cv.over('#7a838e', rings_ * d['cap'] * 0.7)
    spokes = Z()
    for k in range(8):
        t = math.radians(k * 45)
        spokes = union(spokes, rot(line([(fx, fy), (fx + e * 0.86 * math.cos(t), fy + R * 0.86 * math.sin(t))], 0.004), an, fx, fy))
    cv.over('#8a939e', spokes * d['cap'] * 0.5)
    port = rot(ell(fx, fy, e * 0.2, R * 0.2), an, fx, fy)
    cv.shape(port, '#d8dee6', bevel=0.012, gloss=0.6, shadow=0, outline=0.6)
    cv.shape(rot(ell(fx + 0.004, fy, e * 0.1, R * 0.1), an, fx, fy), '#2a3440', bevel=0.004, depth=-1, shadow=0, outline=0.4)
    glowdot(cv, fx + 0.002, fy - R * 0.2 - 0.012, 0.005, '#ff6a4a', g=3)
    # rim highlight of the cap
    cv.add('#ffffff', sub(d['cap'], shift(d['cap'], 0.005, 0.006)) * 0.6)
    if WIDE:
        # a shuttle coming up from the Earth, and a distant platform at the left
        K.satellite(cv, -0.10, 0.26, 0.16, ang=-15)
        sx, sy = 1.08, 0.66
        cv.glow(ell(sx - 0.05, sy + 0.02, 0.012), '#9fe8ff', 0.03, 0.9)
        X.freighter(cv, sx, sy, 0.16, ang=18)
    return fin(cv, 'gold', 'gold')


# ============================================================== 4. Tsiolkovsky's Greenhouse (World)
def _tangent(path, i):
    a, b = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy) or 1.0
    return dx / L, dy / L


def greenhouse_tube(cv, path, w, rng, light_beam=True, far=False):
    """A long glass-and-frame tube along a polyline, crops and fruit trees growing inward from its walls."""
    tube = blade(path, w, w)
    cv.over('#0a1f14', tube * (0.7 if far else 0.85))
    n = len(path)
    green = []
    lgreen = []
    trees = []
    fruit = []
    for i in range(n):
        x, y = path[i]
        tx, ty = _tangent(path, i)
        nx, ny = -ty, tx
        for sgn in (-1, 1):
            for k in range(2):
                f = rng.random()
                off = w * (0.46 - 0.13 * f)
                px, py = x + nx * sgn * off + tx * (rng.random() - 0.5) * 0.02, y + ny * sgn * off + ty * (rng.random() - 0.5) * 0.02
                rr = w * (0.10 + 0.07 * rng.random())
                (green if rng.random() < 0.55 else lgreen).append((px, py, rr, rr))
            if i % 3 == 1 and not far:
                px, py = x + nx * sgn * w * 0.24, y + ny * sgn * w * 0.24
                trees.append((px, py, w * 0.12, w * 0.12))
                for q in range(3):
                    fruit.append((px + (rng.random() - 0.5) * w * 0.15, py + (rng.random() - 0.5) * w * 0.15, w * 0.022, w * 0.022))
    cv.shape(ells(green) * tube, '#2f8a3a', bevel=w * 0.08, gloss=0.2, shadow=0, outline=0.3, ow=0.004)
    cv.shape(ells(lgreen) * tube, '#6fc04a', bevel=w * 0.08, gloss=0.3, shadow=0, outline=0.3, ow=0.004)
    if trees:
        cv.shape(ells(trees) * tube, '#3fa04a', bevel=w * 0.06, gloss=0.3, shadow=0, outline=0.4, ow=0.004)
        cv.flat(ells(fruit) * tube, '#f0a030', 0.9)
    if light_beam:
        core = blur(blade(path, w * 0.34, w * 0.34), 0.012)
        cv.add('#fff2a0', core * tube * 0.45)
    # frame hoops and longitudinal ribs
    hoops = []
    for i in range(1, n - 1, 2):
        x, y = path[i]
        tx, ty = _tangent(path, i)
        nx, ny = -ty, tx
        hoops.append(((x - nx * w * 0.5 + tx * 0.006, y - ny * w * 0.5 + ty * 0.006), (x + tx * 0.012, y + ty * 0.012),
                      (x + nx * w * 0.5 + tx * 0.006, y + ny * w * 0.5 + ty * 0.006)))
    hm = lines(hoops, 0.004 if not far else 0.003) * tube
    cv.over('#c8d4c4', hm * 0.55)
    edge = sub(tube, blade(path, w - 0.016, w - 0.016))
    cv.shape(edge, '#cfe3d6', bevel=0.004, gloss=0.6, shadow=0, outline=0.5, ow=0.006)
    # glass sheen along the sunward side
    top = []
    for i in range(n):
        x, y = path[i]
        tx, ty = _tangent(path, i)
        nx, ny = -ty, tx
        if ny > 0:
            nx, ny = -nx, -ny
        top.append((x + nx * w * 0.33, y + ny * w * 0.33))
    cv.add('#ffffff', blur(blade(top, w * 0.08, w * 0.08), 0.004) * tube * 0.35)
    return tube


def hz_tsiolkovskys_greenhouse():
    cv = Canvas(30104)
    blackspace(cv, '#020509', 80)
    # Earth as a blue crescent below, lit from the upper left
    crescent(cv, 0.62, 1.70, 0.92, base='#1d5fb0', lit='#d8f0ff', dx=-0.18, dy=-0.10, land='#6a9a5a')
    # the Sun, upper left (outside the button)
    sunglow(cv, -0.12 if WIDE else -0.16, 0.08 if WIDE else -0.02, 0.05, halo=5.0)
    rng = cv.rng
    if WIDE:
        # two more greenhouses in the distance, each with its own small mirror
        for (p0, p1, p2, ww) in (((-0.24, 0.44), (-0.12, 0.36), (0.02, 0.33), 0.05), ((0.96, 0.66), (1.08, 0.60), (1.22, 0.58), 0.055)):
            pth = bez(p0, p1, p2, 14)
            greenhouse_tube(cv, pth, ww, rng, far=True)
            ex, ey = pth[-1]
            cv.shape(rot(rect(ex + 0.01, ey - 0.06, ex + 0.02, ey + 0.02), 30, ex, ey), '#e8e2c8', bevel=0.003, gloss=0.8, shadow=0, outline=0.4)
        cv.mul(rect(XMIN - 0.1, 0.0, -0.0, 1.0, soft=40.0) * 0.0, 0)
    # the great beam: Sun -> flat mirror -> down the tube
    path = bez((0.12, 0.80), (0.42, 0.50), (0.84, 0.34), 30)
    w = 0.17
    ex, ey = path[-1]
    tx, ty = _tangent(path, len(path) - 1)
    nx, ny = -ty, tx
    mx, my = 1.06, 0.13
    beam_in = poly([(-0.12, 0.05), (-0.12, 0.11), (mx - 0.02, my + 0.06), (mx + 0.03, my - 0.05)], soft=10.0)
    if WIDE:
        cv.add('#fff1b0', beam_in * 0.18)
    cone_far = (ex + tx * 0.10, ey + ty * 0.10)
    beam_out = poly([(mx - 0.06, my - 0.02), (mx + 0.05, my + 0.10), (cone_far[0] + nx * 0.13, cone_far[1] + ny * 0.13),
                     (cone_far[0] - nx * 0.13, cone_far[1] - ny * 0.13)], soft=12.0)
    cv.add('#fff0a0', beam_out * 0.32)
    tube = greenhouse_tube(cv, path, w, rng)
    # sunlight running down the length of the tube
    fall = np.clip((XN - 0.1) / 0.75, 0, 1)
    cv.add('#fff6c0', tube * fall * 0.18)
    # the small conical mirror at the end, throwing the beam into the tube
    cone = poly([(ex + nx * w * 0.5, ey + ny * w * 0.5), (ex - nx * w * 0.5, ey - ny * w * 0.5),
                 (cone_far[0] - nx * 0.13, cone_far[1] - ny * 0.13), (cone_far[0] + nx * 0.13, cone_far[1] + ny * 0.13)])
    cv.shape(cone, agrad('#fff6d0', '#a88a3a', -60), bevel=0.02, gloss=0.8, shadow=0, outline=0.6)
    cv.glow(ell(ex + tx * 0.02, ey + ty * 0.02, 0.04), '#fff2a0', 0.05, 0.9)
    # the start end cap (lower left)
    sx, sy = path[0]
    t0x, t0y = _tangent(path, 0)
    cv.shape(rot(ell(sx, sy, 0.025, w * 0.5), -math.degrees(math.atan2(t0y, t0x)) * -1 * -1, sx, sy), '#9aa49a', bevel=0.01, gloss=0.4, shadow=0, outline=0.6)
    if WIDE:
        # the large flat mirror beside the tube, angled to the Sun
        mm = poly([(mx - 0.13, my - 0.03), (mx + 0.10, my - 0.10), (mx + 0.14, my + 0.06), (mx - 0.09, my + 0.13)])
        cv.shape(mm, agrad('#ffffff', '#c8d8e8', 30), bevel=0.006, gloss=0.9, shadow=0, outline=0.6)
        cv.flat(sub(mm, poly([(mx - 0.12, my - 0.025), (mx + 0.095, my - 0.088), (mx + 0.128, my + 0.055), (mx - 0.082, my + 0.118)])), '#7f8a96', 0.9)
        cv.add('#fff6c8', blur(mm, 0.03) * 0.5)
        glowdot(cv, mx - 0.03, my + 0.01, 0.012, '#ffffff', g=4)
        cv.shape(line([(mx - 0.02, my + 0.09), (ex + 0.04, ey - 0.06)], 0.006), '#9aa0a8', bevel=0, shadow=0, outline=0.4, ow=0.004)
    return fin(cv, 'gold', 'gold')


# ============================================================== 5. Island One (World)
def hz_island_one():
    cv = Canvas(30105)
    blackspace(cv, '#020308', 85)
    LT = (-0.85, -0.3, 0.45)
    if WIDE:
        K.planet(cv, -0.13, 0.19, 0.035, 'earth', light=(-0.8, -0.2))
        # the grey Moon, its long mass-driver track flinging packets of soil toward the sphere
        mcx, mcy, mr = 1.10, 1.08, 0.44
        K.planet(cv, mcx, mcy, mr, 'moon', light=(-0.85, -0.3))
        tr = line([(0.86, 0.92), (1.16, 0.70)], 0.010)
        cv.shape(tr * ell(mcx, mcy, mr), '#4a4a50', bevel=0.003, shadow=0, outline=0.4, ow=0.004)
        coils = ells([(0.86 + 0.30 * t, 0.92 - 0.22 * t, 0.006, 0.006) for t in np.linspace(0.04, 0.96, 14)], soft=1.0)
        cv.add('#ffd27a', coils * 0.7)
        pk = [(1.17 - 0.045 * k, 0.68 - 0.030 * k, 0.007, 0.007) for k in range(1, 11)]
        cv.glow(ells(pk, soft=1.0), '#ffe6a0', 0.012, 1.0)
        cv.add('#fff6d8', ells(pk, soft=1.0))
    else:
        K.planet(cv, 0.84, 0.85, 0.085, 'moon', light=(-0.85, -0.3))
    cx, cy, r = 0.42, 0.50, 0.27
    ax = _norm((0.30, -0.88, 0.36))
    ang = math.degrees(math.atan2(-ax[1], ax[0]))
    # far polar hub (behind the sphere)
    bx, by = cx - ax[0] * r * 0.98, cy - ax[1] * r * 0.98
    drum(cv, bx - ax[0] * 0.04, by - ax[1] * 0.04, 0.045, 0.09, 0.018, ang + 180, '#cfcfca', light=LT, capcol='#9a9a96')
    # the sphere
    disc, nx, ny, nz, lam = sphere(cx, cy, r, LT)
    dot = nx * ax[0] + ny * ax[1] + nz * ax[2]
    shade = 0.10 + 1.0 * np.clip(lam, 0, 1.1)
    col = full3('#f2f0e8') * shade[..., None]
    col = col + (np.clip(lam - 0.85, 0, 1) * 1.2)[..., None]
    cv.over(np.clip(col, 0, 1), disc)
    cv.add('#ffffff', np.clip(disc - ell(cx + 0.012, cy + 0.004, r * 0.985, soft=3.0), 0, 1) * 0.4)
    # glazed equatorial band with the sunlit green terraces inside
    bm = disc * np.clip((0.19 - np.abs(dot)) * 60, 0, 1) * (nz > 0)
    ter = 0.5 + 0.5 * np.sin(dot * 70)
    gcol = mix('#3f8a4a', '#9ad06a', 0.0) * (1 - ter[..., None] * 0.0)
    gcol = full3('#3f8a4a') * (1 - ter[..., None]) + C('#a8d878') * ter[..., None]
    gcol = gcol * (0.55 + 0.6 * np.clip(lam + 0.4, 0, 1))[..., None]
    cv.over(np.clip(gcol, 0, 1), bm)
    cv.add('#cfe8ff', bm * np.clip(lam - 0.3, 0, 1) * 0.35)
    mull = bm * (np.abs(np.sin(np.arctan2(ny, nx) * 18)) < 0.12)
    cv.over('#d8d8d0', mull * 0.6)
    rims = disc * np.clip(1 - np.abs(np.abs(dot) - 0.195) / 0.012, 0, 1) * (nz > 0)
    cv.over('#7a7a74', rims * 0.8)
    # near polar hub (docking)
    tx_, ty_ = cx + ax[0] * r * 0.92, cy + ax[1] * r * 0.92
    dk = drum(cv, tx_ + ax[0] * 0.04, ty_ + ax[1] * 0.04, 0.045, 0.10, 0.02, ang, '#e8e8e2', light=LT, capcol='#c8c8c0')
    cv.over('#5a5a58', dk['strip'](0.45, 0.55) * 0.8)
    glowdot(cv, tx_ + ax[0] * 0.095, ty_ + ax[1] * 0.095, 0.006, '#ff6a4a', g=3)
    # ring-shaped agricultural modules stacked like coins beside it
    sx0, sy0 = (0.80, 0.44) if not WIDE else (0.93, 0.46)
    nring = 4 if not WIDE else 6
    for k in range(nring):
        px, py = sx0 + ax[0] * 0.055 * k, sy0 + ax[1] * 0.055 * k
        cd = drum(cv, px, py, 0.085, 0.032, 0.03, ang, '#e6e4dc', light=LT, capcol='#d2d0c6')
        cv.over('#2f5a3a', rot(ring(px + 0.016, py, 0.018, 0.05, 0.016), ang, px, py) * cd['cap'] * 0.9)
        cv.add('#9ad06a', rot(ring(px + 0.016, py, 0.018, 0.05, 0.006), ang, px, py) * cd['cap'] * 0.5)
    # spine joining the stack to the sphere
    cv.shape(line([(cx + r * 0.92, cy - 0.03), (sx0 - 0.088, sy0)], 0.008), '#b0b0aa', bevel=0, shadow=0, outline=0.4, ow=0.004)
    if WIDE:
        # a large flat mirror at the left, catching the Sun and throwing it into the glazed band
        mp = [(-0.22, 0.50), (-0.05, 0.44), (-0.01, 0.70), (-0.18, 0.78)]
        pm = poly(mp)
        cv.add('#fff6d8', poly([(-0.05, 0.50), (-0.03, 0.66), (cx - r * 0.9, cy + 0.06), (cx - r * 0.9, cy - 0.02)], soft=10.0) * 0.12)
        cv.shape(pm, agrad('#ffffff', '#aebccc', 60), bevel=0.006, gloss=0.9, shadow=0, outline=0.6)
        inner = poly([(-0.205, 0.51), (-0.06, 0.457), (-0.025, 0.69), (-0.17, 0.765)])
        cv.flat(sub(pm, inner), '#7a8494', 0.9)
        cv.add('#ffffff', inter(pm, blur(line([(-0.20, 0.70), (-0.06, 0.48)], 0.03), 0.01)) * 0.5)
        cv.shape(line([(-0.03, 0.57), (cx - r * 0.98, cy + 0.02)], 0.006), '#9a9a94', bevel=0, shadow=0, outline=0.4, ow=0.004)
    return fin(cv, 'gold', 'gold')


# ============================================================== 6. The Aldrin Cyclers (World)
def hz_aldrin_cyclers():
    cv = Canvas(30106)
    blackspace(cv, '#04050c', 95, milky='#8a7ab0')
    d = np.sqrt((XN - 0.5) ** 2 + (YN + 0.35) ** 2)
    cv.add('#fff3d0', np.clip(1 - d / 0.9, 0, 1) ** 2.5 * 0.5)
    ocx, ocy, orx, ory, ot = 0.5, 0.60, (0.66 if WIDE else 0.39), 0.20, -6
    orbit = rot(ring(ocx, ocy, orx, ory, 0.006), ot, ocx, ocy)
    cv.glow(orbit, '#e8b84a', 0.006, 0.6)
    cv.add('#f6d27a', orbit * 0.75)
    # timetable ticks along the orbit
    a_ = math.radians(ot)
    tk = []
    for k in range(0, 360, 15):
        x, y = orx * math.cos(math.radians(k)), ory * math.sin(math.radians(k))
        tk.append((ocx + x * math.cos(a_) + y * math.sin(a_), ocy - x * math.sin(a_) + y * math.cos(a_), 0.008, 0.008))
    cv.add('#ffe08a', ells(tk) * 0.9)
    # Earth (left) and Mars (right), lit from above
    if WIDE:
        K.planet(cv, -0.10, 0.66, 0.13, 'earth', light=(0.0, -0.95))
        K.planet(cv, 1.11, 0.47, 0.085, 'mars', light=(0.0, -0.95))
        K.planet(cv, 0.98, 0.80, 0.018, 'moon', light=(0.0, -0.95))
    else:
        K.planet(cv, 0.15, 0.66, 0.065, 'earth', light=(0.0, -0.95))
        K.planet(cv, 0.86, 0.50, 0.05, 'mars', light=(0.0, -0.95))
    LT = (0.0, -0.9, 0.5)
    cx, cy = 0.5, 0.40
    # long solar wings
    for sgn in (-1, 1):
        wm = rect(min(cx + sgn * 0.12, cx + sgn * 0.33), cy - 0.028, max(cx + sgn * 0.12, cx + sgn * 0.33), cy + 0.028)
        wm = rot(wm, -6, cx, cy)
        cv.shape(wm, '#22306a', bevel=0.006, gloss=0.6, shadow=0, outline=0.6)
        cv.over('#8a9ad8', rot(rects([(cx + sgn * (0.12 + j * 0.03), cy - 0.028, cx + sgn * (0.12 + j * 0.03) + 0.003, cy + 0.028) for j in range(1, 7)]), -6, cx, cy) * wm * 0.6)
        cv.add('#fff0c0', wm * rot(rect(-1, cy - 0.03, 2, cy - 0.022), -6, cx, cy) * 0.5)
    cv.shape(rot(rect(cx - 0.33, cy - 0.004, cx + 0.33, cy + 0.004), -6, cx, cy), '#a0a4aa', bevel=0, shadow=0, outline=0.3)
    # the rotating habitat ring: back half, central cylinder, front half
    rr = ring(cx, cy, 0.075, 0.17, 0.034)
    back = rot(rr * rect(-1, -1, cx, 2), -6, cx, cy)
    front = rot(rr * rect(cx, -1, 2, 2), -6, cx, cy)
    cv.shape(back, '#b8b8b2', bevel=0.014, gloss=0.3, shadow=0, outline=0.55)
    sp = rot(lines([((cx, cy), (cx - 0.012, cy - 0.16)), ((cx, cy), (cx + 0.012, cy + 0.16))], 0.010), -6, cx, cy)
    cv.shape(sp, '#d8d8d0', bevel=0.003, shadow=0, outline=0.4, ow=0.005)
    body = drum(cv, cx, cy, 0.052, 0.24, 0.02, -6, '#f2f0ea', light=LT, capcol='#d0cdc4')
    cv.over('#c8a040', body['strip'](0.12, 0.20) * 0.85)
    cv.over('#2f4a72', body['strip'](0.70, 0.80) * 0.85)
    cv.shape(front, '#f6f4ee', bevel=0.016, depth=1.3, gloss=0.5, shadow=0, outline=0.6)
    wins = Z()
    for k in range(-60, 61, 20):
        y = cy + 0.17 * math.sin(math.radians(k))
        x = cx + 0.075 * math.cos(math.radians(k))
        wins = union(wins, ell(x, y, 0.006, 0.009))
    cv.add('#ffe7a0', rot(wins, -6, cx, cy) * 0.9)
    if WIDE:
        # a taxi craft with a bright engine flame closing to dock
        tx, ty = 0.84, 0.25
        fl = poly([(tx + 0.03, ty - 0.008), (tx + 0.22, ty + 0.03), (tx + 0.03, ty + 0.012)], soft=4.0)
        cv.glow(fl, '#7fd8ff', 0.03, 0.9)
        cv.add('#e8f8ff', fl * 0.9)
        cv.shape(rot(union(rrect(tx - 0.07, ty - 0.022, tx + 0.03, ty + 0.022, 0.02), poly([(tx - 0.07, ty - 0.022), (tx - 0.10, ty), (tx - 0.07, ty + 0.022)])), -8, tx, ty),
                 '#e8e6de', bevel=0.012, gloss=0.6, shadow=0, outline=0.6)
        cv.flat(rot(rect(tx - 0.06, ty - 0.008, tx - 0.02, ty + 0.002), -8, tx, ty), '#2f4a72', 0.9)
        # the second cycler, far down the orbit
        x2, y2 = 0.24, 0.77
        cv.shape(rot(ring(x2, y2, 0.014, 0.032, 0.008), -6, x2, y2), '#d8d8d0', bevel=0.003, shadow=0, outline=0.5)
        cv.shape(rot(rect(x2 - 0.06, y2 - 0.005, x2 + 0.06, y2 + 0.005), -6, x2, y2), '#3a4a8a', bevel=0, shadow=0, outline=0.5)
    return fin(cv, 'gold', 'gold')


# ============================================================== 7. Habitat Registry (National)
def hab_glyph(kind, x, y, s):
    """Tiny habitat silhouette list entries: returns (solid ellipses, solid rects, hole ellipses)."""
    if kind == 0:      # sphere
        return [(x, y, s * 0.5, s * 0.5)], [], []
    if kind == 1:      # cylinder
        return [(x - s * 0.55, y, s * 0.18, s * 0.28), (x + s * 0.55, y, s * 0.18, s * 0.28)], [(x - s * 0.55, y - s * 0.28, x + s * 0.55, y + s * 0.28)], []
    return [(x, y, s * 0.6, s * 0.6)], [], [(x, y, s * 0.36, s * 0.36)]   # wheel


def hz_habitat_registry():
    cv = Canvas(30107)
    cv.fill(vgrad('#040a18', '#0a1830', 0.0, 1.0))
    rng = cv.rng
    # the tiled walls of the circular chamber: rows bow away from eye level
    k = 0.9
    tiles, gs_e, gs_r, gh = [], [], [], []
    tcol = []
    rows = [0.04 + j * 0.068 for j in range(14)]
    for y0 in rows:
        f0 = y0 - 0.5
        x = XMIN - 0.02
        while x < XMAX + 0.02:
            g = 1 + k * (x - 0.5) ** 2
            y = 0.5 + f0 * g
            s = 0.026 * g
            tiles.append((x - s, y - s * 0.8, x + s, y + s * 0.8))
            kind = int(rng.integers(0, 3))
            e_, r_, h_ = hab_glyph(kind, x, y, s * 0.42)
            gs_e += e_; gs_r += r_; gh += h_
            x += 0.062 * g
    tm = rects(tiles)
    lum = 0.35 + 0.65 * noise(rng, 20, 2)
    cv.over(np.clip(full3('#1c4a86') * lum[..., None], 0, 1), tm)
    cv.add('#3f8ae0', tm * np.clip(lum - 0.6, 0, 1) * 1.2)
    glyph = sub(union(ells(gs_e), rects(gs_r)), ells(gh))
    cv.add('#d8ecff', glyph * tm * 0.75)
    # fade the walls toward the dark floor and a soft haze of light
    cv.mul(np.clip((YN - 0.80) / 0.2, 0, 1), 0.75)
    cv.add('#5fa8ff', ell(0.5, 0.52, 0.55, 0.40, soft=40.0) * 0.25)
    if WIDE:
        # gallery rails ringing the chamber
        for y0 in (0.30, 0.70):
            pts = [(x, 0.5 + (y0 - 0.5) * (1 + k * (x - 0.5) ** 2)) for x in np.linspace(XMIN - 0.05, XMAX + 0.05, 40)]
            cv.shape(line(pts, 0.010), '#9fb8d8', bevel=0.003, shadow=0.2, outline=0.4)
    # the ring of hexagonal tiles around the data sphere
    cx, cy, rx, ry, tl = 0.5, 0.55, 0.37, 0.15, -6
    gx, gy, gr = 0.5, 0.50, 0.17
    def hexes(front):
        a_ = math.radians(tl)
        for i in range(12):
            th = math.radians(i * 30 + 15)
            if (math.sin(th) > 0) != front:
                continue
            x, y = rx * math.cos(th), ry * math.sin(th)
            px, py = cx + x * math.cos(a_) + y * math.sin(a_), cy - x * math.sin(a_) + y * math.cos(a_)
            s = 0.050 + 0.016 * math.sin(th)
            hm = regpoly(px, py, s, 6, 0.0)
            cv.shape(hm, '#dbe8f6' if front else '#9fb2c8', bevel=0.01, gloss=0.6, shadow=0.2, outline=0.6)
            cv.shape(regpoly(px, py, s * 0.78, 6, 0.0), '#1f4f90' if front else '#183a68', bevel=0.006, depth=-1, shadow=0, outline=0.3)
            e_, r_, h_ = hab_glyph(i % 3, px, py, s * 0.36)
            gm = sub(union(ells(e_), rects(r_) if r_ else Z()), ells(h_) if h_ else Z())
            cv.add('#e8f6ff', gm * (0.95 if front else 0.6))
    ringm = rot(ring(cx, cy, rx, ry, 0.010), tl, cx, cy)
    cv.add('#7fc0ff', ringm * rect(-1, -1, 2, cy, soft=2) * 0.5)
    hexes(False)
    # the translucent globe of light
    cv.glow(ell(gx, gy, gr), '#7fd0ff', 0.08, 0.9)
    disc, nx, ny, nz, lam = sphere(gx, gy, gr, (-0.4, -0.6, 0.7))
    cv.over(rgrad(gx - 0.04, gy - 0.05, gr * 1.1, '#ffffff', '#3a8ad8'), disc * 0.70)
    grid = Z()
    for kk in (-0.6, -0.3, 0.0, 0.3, 0.6):
        grid = union(grid, arc(gx, gy + kk * gr, gr * math.sqrt(1 - kk * kk), gr * 0.16 * math.sqrt(1 - kk * kk), 0, 360, 0.003))
    for kk in (0.25, 0.65, 1.0):
        grid = union(grid, arc(gx, gy, gr * kk, gr, 0, 360, 0.003))
    cv.add('#e8f8ff', grid * disc * 0.45)
    cv.add('#ffffff', ell(gx, gy, gr * 0.3, soft=10.0) * 0.7)
    cv.add('#ffffff', ell(gx - gr * 0.38, gy - gr * 0.45, gr * 0.25, gr * 0.15, soft=6.0) * 0.5)
    cv.add('#bfe8ff', ringm * rect(-1, cy, 2, 2, soft=2) * 0.8)
    hexes(True)
    if WIDE:
        # clerks in grey uniforms drifting on tethers
        for (x, y, s, an, d, ax, ay) in ((-0.06, 0.40, 0.14, 20, 1, -0.10, 0.92), (0.18, 0.22, 0.11, -25, 1, 0.24, 0.92),
                                         (0.86, 0.26, 0.12, 30, -1, 0.80, 0.92), (1.10, 0.52, 0.14, -15, -1, 1.16, 0.95)):
            cv.shape(line([(x, y + s * 0.3), ((x + ax) / 2 + 0.02, (y + ay) / 2 + 0.05), (ax, ay)], 0.003), '#8aa0bc', bevel=0, shadow=0, outline=0.3, ow=0.003)
            floater(cv, x, y, s, an, '#7a828e', d, arm=100, arm2=60)
            cv.add('#9fd8ff', ell(x + d * s * 0.25, y - s * 0.05, s * 0.06, soft=2.0) * 0.8)
    return fin(cv, 'silver', 'silver')


# ============================================================== 8. Orbital Migration Authority (National)
def hz_orbital_migration_authority():
    cv = Canvas(30108)
    cv.fill(vgrad('#3a2a22', '#c89a6a', 0.0, 0.82))
    if WIDE:
        # overhead: the far side of the cylinder city, upside down, wrapping down at the sides
        cv.fill(vgrad('#8fb0c8', '#e0c8a0', 0.0, 0.85))
        yl = 0.10 + 0.42 * (XN - 0.5) ** 2
        landm = np.clip((yl - YN) * 300, 0, 1)
        n = noise(cv.rng, 10, 3)
        g = full3('#5f9a4a') * (0.8 + 0.4 * n[..., None])
        g = g * (1 - np.clip((n - 0.62) * 8, 0, 1)[..., None] * 0.6) + C('#7fa8c8') * np.clip((n - 0.62) * 8, 0, 1)[..., None] * 0.6
        cv.over(np.clip(g, 0, 1), landm)
        bl, roofs, trees = [], [], []
        for i in range(34):
            x = XMIN + (XMAX - XMIN) * (i + 0.5) / 34 + (cv.rng.random() - 0.5) * 0.02
            y = 0.10 + 0.42 * (x - 0.5) ** 2
            h = 0.015 + 0.035 * cv.rng.random()
            if cv.rng.random() < 0.35:
                trees.append((x, y + 0.012, 0.016, 0.014))
                continue
            bl.append((x - 0.013, y - 0.005, x + 0.013, y + h))
            roofs.append([(x - 0.016, y + h), (x + 0.016, y + h), (x, y + h + 0.016)])
        cv.shape(ells(trees), '#3f7a3a', bevel=0.006, shadow=0, outline=0.4, ow=0.004)
        cv.shape(rects(bl), '#f2efe6', bevel=0.004, shadow=0, outline=0.4, ow=0.004)
        cv.shape(polys(roofs), '#b0583a', bevel=0.003, shadow=0, outline=0.4, ow=0.004)
        cv.over('#c8dcec', np.clip(1 - np.abs(YN - yl) / 0.25, 0, 1) * 0.25)
        # the curved hall walls rising to meet it
        wall = np.clip((YN - (yl + 0.15)) * 200, 0, 1)
        cv.over(vgrad('#6a4a34', '#d8a874', 0.2, 0.82), wall)
        # lit window strips along the hall wall
        for y0 in (0.42, 0.52):
            pts = [(x, y0 + 0.30 * (x - 0.5) ** 2) for x in np.linspace(XMIN - 0.05, XMAX + 0.05, 30)]
            cv.add('#ffe6b0', line(pts, 0.012) * 0.6)
    # the great arch onto space
    ax_, at, ab, ar = 0.5, 0.25, 0.80, 0.22
    arch = union(ell(ax_, at + ar, ar, ar), rect(ax_ - ar, at + ar, ax_ + ar, ab))
    cv.shape(union(ell(ax_, at + ar, ar + 0.04, ar + 0.04), rect(ax_ - ar - 0.04, at + ar, ax_ + ar + 0.04, ab)), '#e8d2a8', bevel=0.02, gloss=0.4, shadow=0.4, outline=0.6)
    cv.over(vgrad('#02040c', '#0a1430', at, ab), arch)
    sm = Z()
    for i in range(30):
        x, y = ax_ + (cv.rng.random() - 0.5) * 2 * ar, at + cv.rng.random() * (ab - at)
        sm = union(sm, ell(x, y, 0.003 + 0.003 * cv.rng.random(), soft=1.0))
    cv.add('#ffffff', sm * arch)
    # the Earth they left
    ex, ey, er = 0.5, 0.80, 0.26
    em = Canvas(1)
    disc = ell(ex, ey, er, soft=1.5)
    col = full3('#1f66c0')
    lm = np.clip((noise(cv.rng, 7, 4) - 0.53) * 9, 0, 1)[..., None]
    col = col * (1 - lm) + C('#6f9a50') * lm
    cm = np.clip((noise(cv.rng, 12, 4) - 0.55) * 4, 0, 1)[..., None] * 0.85
    col = col * (1 - cm) + cm
    dx, dy = (XN - ex) / er, (YN - ey) / er
    dz = np.sqrt(np.clip(1 - dx * dx - dy * dy, 0, 1))
    sh = 0.25 + 0.9 * np.clip(-0.45 * dx - 0.5 * dy + 0.6 * dz, 0, 1.2)
    cv.add('#6fb6ff', blur(disc, 0.02) * arch * 0.7)
    cv.over(np.clip(col * sh[..., None], 0, 1), disc * arch)
    # arch frame glazing bars
    bars = union(arc(ax_, at + ar, ar, ar, 180, 360, 0.006), rect(ax_ - 0.003, at, ax_ + 0.003, ab), rect(ax_ - ar, at + ar - 0.003, ax_ + ar, at + ar + 0.003))
    cv.over('#c8b088', bars * arch * 0.8)
    # warm glass floor with the reflection of the arch
    fy = 0.80
    cv.over(vgrad('#a87a52', '#4a3020', fy, 1.0), band(fy, 1.02))
    refl = np.flipud(cv.img[:, :, :].copy())
    off = int(round((2 * fy - 1.0) * U))
    rimg = np.zeros_like(cv.img)
    if off > 0:
        rimg[off:] = refl[:H - off]
    cv.over(rimg, band(fy, 1.02) * np.clip(1 - (YN - fy) / 0.2, 0, 1) * 0.35)
    cv.add('#ffd8a0', rect(XMIN - 0.1, fy - 0.004, XMAX + 0.1, fy + 0.004) * 0.6)
    if WIDE:
        # the docking tunnel on the left that they stream out of
        tx, ty = -0.17, 0.62
        cv.shape(ring(tx, ty, 0.08, 0.17, 0.035), '#b8a080', bevel=0.012, gloss=0.4, shadow=0.3, outline=0.6)
        cv.over(rgrad(tx + 0.02, ty, 0.16, '#fff0c8', '#c89a60'), ell(tx, ty, 0.065, 0.15))
    # the crowd of arrivals walking toward the opening
    rng = cv.rng
    cols = ['#c0392b', '#2f6fa8', '#e0a030', '#3f8a4a', '#7a4ab0', '#d8d0c0', '#2a2a30', '#b05a2a']
    crowd = [(0.30, 0.95, 0.20, 1), (0.42, 0.92, 0.17, 1), (0.60, 0.94, 0.19, -1), (0.72, 0.97, 0.22, -1), (0.52, 0.89, 0.14, 1),
             (0.22, 0.90, 0.15, 1), (0.82, 0.91, 0.16, -1), (0.36, 0.86, 0.12, 1), (0.65, 0.86, 0.12, -1), (0.47, 0.84, 0.10, 1),
             (0.57, 0.835, 0.095, -1)]
    if WIDE:
        crowd += [(-0.05, 0.94, 0.20, 1), (0.06, 0.90, 0.17, 1), (0.12, 0.96, 0.22, 1), (-0.14, 0.88, 0.15, 1),
                  (0.98, 0.95, 0.20, -1), (1.08, 0.90, 0.16, -1), (1.16, 0.97, 0.21, -1), (0.92, 0.87, 0.13, -1)]
    crowd.sort(key=lambda c: c[1])
    for i, (x, b, s, d) in enumerate(crowd):
        c = cols[i % len(cols)]
        up = (i % 4 == 0) and WIDE
        m, hand = standing(cv, x, b, s, c, d, arm=(150 if up else 10), arm2=0, stride=0.15, sh=0.3,
                           head=['#d8a882', '#8a5a3a', '#e8c4a0', '#5a3a2a'][i % 4])
        # rim light from the opening
        cv.add('#ffe8c0', sub(m, shift(m, d * 0.006, 0.0)) * 0.6)
        if i % 3 == 1:
            lx = x - d * s * 0.22
            cv.shape(rrect(lx - s * 0.11, b - s * 0.30, lx + s * 0.11, b, s * 0.03), ['#6a3a2a', '#2a4a6a', '#5a5a2a'][i % 3], bevel=0.004, shadow=0.2, outline=0.5)
    return fin(cv, 'silver', 'silver')


# ============================================================== 9. Hull Standards Bureau (National)
def truss(y0, y1, x0, x1, step=0.07, w=0.008):
    segs = [((x0, y0), (x1, y0)), ((x0, y1), (x1, y1))]
    x = x0
    i = 0
    while x < x1:
        segs.append(((x, y0), (x + step, y1)) if i % 2 == 0 else ((x, y1), (x + step, y0)))
        segs.append(((x, y0), (x, y1)))
        x += step
        i += 1
    return lines(segs, w)


def hz_hull_standards_bureau():
    cv = Canvas(30109)
    blackspace(cv, '#05070c', 70)
    if WIDE:
        crescent(cv, 1.06, 0.22, 0.10, base='#1d5fb0', lit='#d0ecff', dx=-0.3, dy=0.1)
    else:
        crescent(cv, 0.83, 0.20, 0.07, base='#1d5fb0', lit='#d0ecff', dx=-0.3, dy=0.1)
    LT = (-0.55, -0.7, 0.6)
    # the long open gantry, above and below
    for (y0, y1) in ((0.08, 0.15), (0.88, 0.95)):
        tm = truss(y0, y1, XMIN - 0.1, XMAX + 0.1)
        cv.shape(tm, '#7a8696', bevel=0.003, shadow=0.2, outline=0.5, ow=0.006)
    if WIDE:
        # the row of identical sections and frame rings waiting their turn
        for (x, s) in ((-0.10, 0.75), (1.12, 0.75)):
            dd = drum(cv, x, 0.52, 0.22 * s, 0.22 * s, 0.08 * s, 0, '#9aa6b4', light=LT, capcol='#7d8896')
            cv.over('#e07a1c', dd['strip'](0.06, 0.16) * 0.9)
            cv.over('#2a7ac8', dd['strip'](0.84, 0.94) * 0.9)
            cv.over(rgrad(x + 0.11 * s, 0.50, 0.2 * s, '#2a323c', '#0a0e14'), ell(x + 0.11 * s, 0.52, 0.06 * s, 0.17 * s) * dd['cap'])
        for x in (0.14, 0.86, 1.36):
            fr = ring(x, 0.52, 0.06, 0.18, 0.022)
            cv.shape(fr, '#8a96a4', bevel=0.008, gloss=0.4, shadow=0, outline=0.6)
            cv.flat(fr * band(0.33, 0.37), '#e07a1c', 0.9)
        # struts tying them to the gantry
        st = lines([((x, 0.15), (x, 0.34)) for x in (-0.10, 0.14, 0.86, 1.12)] + [((x, 0.70), (x, 0.88)) for x in (-0.10, 0.14, 0.86, 1.12)], 0.008)
        cv.shape(st, '#6a7482', bevel=0, shadow=0, outline=0.4)
    # the axle and the two huge clamps
    cx, cy = 0.5, 0.52
    cv.shape(rect(0.14, cy - 0.025, 0.86, cy + 0.025), '#5a6470', bevel=0.012, gloss=0.4, shadow=0, outline=0.6)
    for sgn in (-1, 1):
        x = cx + sgn * 0.30
        jaw = union(rrect(x - 0.06, 0.15, x + 0.06, 0.88, 0.02),
                    rrect(min(x, x - sgn * 0.12), cy - 0.09, max(x, x - sgn * 0.12), cy + 0.09, 0.02))
        cv.shape(jaw, '#d8701c', bevel=0.02, gloss=0.4, shadow=0.35, outline=0.6)
        cv.flat(rects([(x - 0.06, 0.18 + j * 0.06, x + 0.06, 0.20 + j * 0.06) for j in range(0, 12, 2)]) * jaw, '#2a2a2a', 0.45)
    # spin streaks
    st = Z()
    for k in (1.10, 1.20):
        st = union(st, arc(cx + 0.12, cy, 0.09 * k, 0.24 * k, 95, 165, 0.004), arc(cx - 0.12, cy, 0.09 * k, 0.24 * k, 195, 265, 0.004))
    cv.add('#cfe0f0', st * 0.4)
    # the section under test: a curved hull section, colour-banded, with the bureau's stamped seal
    plate = full3('#aab6c4') * (0.9 + 0.15 * noise(cv.rng, 30, 2)[..., None])
    d = drum(cv, cx, cy, 0.24, 0.24, 0.09, 0, plate, light=LT, spec=0.4, cap=False)
    cv.over('#e07a1c', d['strip'](0.04, 0.14) * 0.92)
    cv.over('#2a7ac8', d['strip'](0.86, 0.96) * 0.92)
    for t in (0.33, 0.66):
        cv.over('#5a6676', d['hoop'](t, 0.004) * 0.7)
    rivets = []
    for t in (0.18, 0.82):
        for v in np.linspace(-0.85, 0.85, 9):
            rivets.append((cx - 0.12 + 0.24 * t - 0.09 * math.sqrt(1 - v * v), cy + 0.24 * v, 0.0045, 0.0045))
    cv.shape(ells(rivets) * d['side'], '#d0d8e0', bevel=0.003, gloss=0.6, shadow=0, outline=0.3, ow=0.003)
    capc = rgrad(cx + 0.10, cy - 0.06, 0.28, '#c8d2dc', '#5a6470')
    cv.over(capc, d['cap'])
    cv.over(rgrad(cx + 0.12, cy, 0.18, '#3a444e', '#12161c'), ell(cx + 0.12, cy, 0.06, 0.17))
    cv.shape(ell(cx + 0.12, cy, 0.025, 0.05), '#6a7480', bevel=0.008, gloss=0.5, shadow=0, outline=0.5)
    # the seal, stamped (inset) into the curved plate
    sx, sy = cx - 0.035, cy
    seal = union(ring(sx, sy, 0.085, 0.10, 0.014), sub(K.gear(sx, sy, 0.062, 12, 0.0), ell(sx, sy, 0.032, 0.036)),
                 regpoly(sx, sy, 0.018, 6, 0.0))
    seal = seal * np.clip(1 - np.abs(XN - sx) / 0.2, 0, 1)
    cv.shape(seal, '#e8862a', bevel=0.006, depth=-1.2, gloss=0.2, shadow=0, outline=0.35, ow=0.004)
    # failing seam: sparks and a cloud of frost at the top
    fx, fy = cx - 0.08, cy - 0.22
    fr = np.clip((noise(cv.rng, 18, 3) - 0.35) * 2, 0, 1) * ell(fx - 0.02, fy - 0.06, 0.16, 0.10, soft=20.0)
    cv.add('#e8f4ff', fr * 0.85)
    sp = []
    for i in range(22):
        a = math.radians(180 + 180 * cv.rng.random())
        L = 0.05 + 0.13 * cv.rng.random()
        sp.append(((fx, fy), (fx + L * math.cos(a), fy + L * math.sin(a) * 0.8)))
    sm = lines(sp, 0.004)
    cv.glow(sm, '#ff9a2c', 0.012, 0.9)
    cv.add('#fff0b0', sm * 0.9)
    cv.glow(ell(fx, fy, 0.02), '#ffffff', 0.03, 1.0)
    # a big hull bolt drifting in the foreground
    bx, by = 0.17, 0.80
    shaft = rot(rect(bx, by - 0.016, bx + 0.12, by + 0.016), 25, bx, by)
    cv.shape(shaft, '#b8c2cc', bevel=0.008, gloss=0.5, shadow=0.3, outline=0.6)
    thr_ = rot(rects([(bx + 0.03 + j * 0.016, by - 0.016, bx + 0.036 + j * 0.016, by + 0.016) for j in range(6)]), 25, bx, by)
    cv.mul(thr_ * shaft, 0.35)
    cv.shape(regpoly(bx, by, 0.045, 6, 0.3), '#c8d0d8', bevel=0.014, gloss=0.6, shadow=0.3, outline=0.6)
    cv.shape(ell(bx, by, 0.02), '#e07a1c', bevel=0.006, gloss=0.4, shadow=0, outline=0.4)
    if WIDE:
        # the control pod with engineers in orange suits watching
        px, py = 1.00, 0.74
        cv.shape(rrect(px - 0.13, py - 0.08, px + 0.13, py + 0.08, 0.07), '#dfe4ea', bevel=0.03, gloss=0.5, shadow=0.3, outline=0.6)
        win = rrect(px - 0.10, py - 0.055, px + 0.10, py + 0.03, 0.04)
        cv.over(vgrad('#2a4a6a', '#0c1828', py - 0.05, py + 0.03), win)
        for (x, c) in ((px - 0.05, '#e8701c'), (px + 0.03, '#f08a2a')):
            cv.shape((union(ell(x, py - 0.022, 0.016), rrect(x - 0.03, py - 0.004, x + 0.03, py + 0.06, 0.02))) * win, c, bevel=0.006, gloss=0.4, shadow=0, outline=0.4)
        cv.add('#9fe0ff', rect(px - 0.09, py + 0.012, px + 0.09, py + 0.026) * win * 0.7)
        cv.add('#ffffff', ell(px - 0.06, py - 0.04, 0.03, 0.01, soft=3.0) * 0.4)
        cv.shape(line([(px - 0.10, py - 0.06), (0.86, 0.88)], 0.012), '#6a7482', bevel=0.003, shadow=0, outline=0.4)
    return fin(cv, 'silver', 'silver')


# ============================================================== 10. The Coriolis Clinic (National)
def hz_coriolis_clinic():
    cv = Canvas(30110)
    kf, hh = 1.0, 0.46
    yf = lambda x: 0.68 - kf * (x - 0.5) ** 2
    yc = lambda x: yf(x) - hh
    YF = 0.68 - kf * (XN - 0.5) ** 2
    YC = YF - hh
    cv.fill(vgrad('#cfe8e4', '#a8d4ce', 0.0, 0.7))
    # soft wall panels between floor and ceiling
    pan = Z()
    for i in range(-8, 9):
        x = 0.5 + i * 0.09
        pan = union(pan, line([(x, yc(x) + 0.05), (x + 2 * kf * (x - 0.5) * 0.30, yf(x) - 0.25)], 0.004))
    cv.flat(pan, '#9cc8c2', 0.6)
    # ceiling with its light strips, following the curve of the ring
    ceil = np.clip((YC - YN) * 300, 0, 1)
    cv.over(vgrad('#eef6f6', '#d4e6e6', -0.4, 0.3), ceil)
    for off in (0.035, 0.11):
        pts = [(x, yc(x) - off) for x in np.linspace(XMIN - 0.1, XMAX + 0.1, 40)]
        lm = line(pts, 0.016 - off * 0.05)
        cv.glow(lm, '#ffffff', 0.03, 0.5)
        cv.add('#ffffff', lm)
    cv.flat(line([(x, yc(x)) for x in np.linspace(XMIN - 0.1, XMAX + 0.1, 40)], 0.008), '#7fb8b0', 0.8)
    # the back wall: soft windows, screens, beds along the curving floor
    def up_angle(x):
        return -math.degrees(math.atan(-2 * kf * (x - 0.5)))
    items = [0.05, 0.27, 0.73, 0.95] + ([-0.14, 1.14] if WIDE else [])
    for x in items:
        y = yf(x)
        a = up_angle(x)
        bed = rot(rrect(x - 0.075, y - 0.075, x + 0.075, y - 0.035, 0.012), a, x, y)
        cv.shape(bed, '#f6f8f8', bevel=0.008, gloss=0.4, shadow=0.25, outline=0.45)
        cv.flat(rot(rect(x - 0.03, y - 0.075, x + 0.075, y - 0.05), a, x, y) * bed, '#5fb8a8', 0.9)
        cv.shape(rot(rect(x - 0.07, y - 0.035, x - 0.06, y), a, x, y), '#9aa8a8', bevel=0, shadow=0, outline=0.3)
        cv.shape(rot(rect(x + 0.06, y - 0.035, x + 0.07, y), a, x, y), '#9aa8a8', bevel=0, shadow=0, outline=0.3)
    # wall panels with screens (teal glow)
    for x in ([0.16, 0.84] + ([-0.02, 1.02] if WIDE else [])):
        sl = -2 * kf * (x - 0.5)
        nn = math.hypot(sl, 1.0)
        x, y = x + sl * 0.20 / nn, yf(x) - 0.20 / nn
        a = up_angle(x)
        sc = rot(rrect(x - 0.05, y - 0.04, x + 0.05, y + 0.03, 0.01), a, x, y)
        cv.shape(sc, '#1f4a52', bevel=0.006, gloss=0.5, shadow=0.2, outline=0.5)
        cv.add('#7ff0e0', rot(lines([((x - 0.04, y), (x - 0.02, y), (x - 0.01, y - 0.025), (x + 0.005, y + 0.015), (x + 0.015, y), (x + 0.04, y))], 0.004), a, x, y) * 0.9)
    # the floor that curves up at both ends
    floor = np.clip((YN - YF) * 300, 0, 1)
    fg = vgrad('#eef4f2', '#c8d8d6', 0.4, 1.0)
    cv.over(fg, floor)
    fl = Z()
    for off in (0.03, 0.08, 0.15, 0.25):
        fl = union(fl, line([(x, yf(x) + off) for x in np.linspace(XMIN - 0.1, XMAX + 0.1, 40)], 0.004 + off * 0.02))
    cv.over('#7fbfb4', fl * floor * 0.6)
    cv.flat(line([(x, yf(x)) for x in np.linspace(XMIN - 0.1, XMAX + 0.1, 40)], 0.008), '#5fa89c', 0.9)
    # haze rising with distance up the curve
    cv.over('#e8f4f2', np.clip((0.66 - YN) / 0.5, 0, 1) * np.clip(np.abs(XN - 0.5) * 1.2, 0, 1) * 0.35)
    if WIDE:
        # windows set in the floor: stars streaming past as the ring turns
        for (wx, wy) in ((-0.06, 0.86), (1.06, 0.86)):
            wm = ell(wx, wy, 0.15, 0.065)
            cv.shape(ring(wx, wy, 0.15, 0.065, 0.014), '#b8c8c8', bevel=0.005, shadow=0, outline=0.5)
            cv.over(rgrad(wx, wy, 0.15, '#0c1a30', '#02040c'), wm)
            stm = Z()
            for i in range(14):
                yy = wy - 0.05 + 0.1 * cv.rng.random()
                x0 = wx - 0.13 + 0.2 * cv.rng.random()
                stm = union(stm, line([(x0, yy), (x0 + 0.06, yy + 0.004)], 0.003, soft=1.0))
            cv.add('#e8f0ff', stm * wm * 0.9)
            cv.add('#ffffff', ell(wx - 0.05, wy - 0.03, 0.05, 0.012, soft=4.0) * wm * 0.4)
    # the white circle with the red-and-white medical cross on the floor
    mx, my = 0.5, 0.84
    cv.shape(ell(mx, my, 0.26, 0.085), '#fbfdfd', bevel=0.01, gloss=0.3, shadow=0.15, outline=0.3)
    cv.flat(ring(mx, my, 0.235, 0.075, 0.012), '#e04848', 0.9)
    cross = union(rect(mx - 0.055, my - 0.026, mx + 0.055, my + 0.026), rect(mx - 0.019, my - 0.065, mx + 0.019, my + 0.065))
    cross = union(rect(mx - 0.11, my - 0.022, mx + 0.11, my + 0.022), rect(mx - 0.034, my - 0.062, mx + 0.034, my + 0.062))
    cv.shape(cross, '#e03a3a', bevel=0.008, gloss=0.4, shadow=0, outline=0.4)
    # children playing catch; the ball's path bends (dotted curve)
    k1x, k2x = 0.19, 0.81
    k1b, k2b = yf(k1x) + 0.25, yf(k2x) + 0.25
    for (x, b, d, c) in ((k1x, k1b, 1, '#f0a030'), (k2x, k2b, -1, '#4a90d0')):
        a = up_angle(x) * 0.6
        m, hand, (hx, hy), hr = fig(x, b, 0.20, d, arm=(150, 120), arm2=20, stride=0.2)
        m = rot(m, a, x, b)
        cv.shape(m, c, bevel=0.006, gloss=0.3, shadow=0.25, outline=0.5)
        cv.shape(rot(ell(hx, hy, hr), a, x, b), '#e0b08a', bevel=0.004, shadow=0, outline=0.4)
    path = bez((k1x + 0.06, k1b - 0.21), (0.44, 0.20), (k2x - 0.06, k2b - 0.21), 26)
    dots = [(x, y, 0.007, 0.007) for (x, y) in path[1:-3:2]]
    cv.shape(ells(dots), '#e04848', bevel=0, shadow=0.1, outline=0.3, ow=0.004)
    bx, by = path[-3]
    cv.shape(ell(bx, by, 0.022), '#f4f4f0', bevel=0.012, gloss=0.6, shadow=0.2, outline=0.5)
    cv.over('#e04848', ell(bx, by, 0.022) * band(by - 0.005, by + 0.005))
    if WIDE:
        # doctors in white watching at their screens
        for (x, d) in ((-0.07, 1), (1.07, -1)):
            b = yf(x) + 0.26
            a = up_angle(x) * 0.8
            m, hand, (hx, hy), hr = fig(x + d * 0.06, b, 0.22, -d, arm=(80, 40), arm2=0)
            m = rot(m, a, x, b)
            cv.shape(m, '#f8fafa', bevel=0.006, gloss=0.3, shadow=0.25, outline=0.5)
            cv.shape(rot(ell(hx, hy, hr), a, x, b), '#c89a74', bevel=0.004, shadow=0, outline=0.4)
            cv.shape(rot(rect(x + d * 0.06 - 0.01, b - 0.15, x + d * 0.06 + 0.01, b - 0.12), a, x, b), '#5fb8a8', bevel=0, shadow=0, outline=0.2)
    return fin(cv, 'silver', 'silver')


ICONS = {
    'hz_noordungs_wheel': hz_noordungs_wheel,
    'hz_orbital_heritage_trust': hz_orbital_heritage_trust,
    'hz_kalpana_one': hz_kalpana_one,
    'hz_tsiolkovskys_greenhouse': hz_tsiolkovskys_greenhouse,
    'hz_island_one': hz_island_one,
    'hz_aldrin_cyclers': hz_aldrin_cyclers,
    'hz_habitat_registry': hz_habitat_registry,
    'hz_orbital_migration_authority': hz_orbital_migration_authority,
    'hz_hull_standards_bureau': hz_hull_standards_bureau,
    'hz_coriolis_clinic': hz_coriolis_clinic,
}
