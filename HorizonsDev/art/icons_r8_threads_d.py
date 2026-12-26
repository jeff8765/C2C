"""Horizons round 8 "Crescendo" - painter threads_d: four technology threads.

CH "the Shadow" (spycraft ... post-quantum cryptography), CR "the Wall" (fortification ... directed-energy deflection),
CU "the Bell" (famine relief ... civilizational refuges), CP "the Altar" (asceticism ... astroethics; places, objects
and symbols of thought - no prophet or holy person drawn as a figure).

Finishes: technology emblems fin(cv, 'azure'); ordinary buildings 'bronze' before the Industrial era, 'steel' from it
on (the space buildings of these threads stand in cislunar space or on every body: 'steel'); World Wonders icon + splash
from ONE scene function fin(cv, 'gold', 'gold'); National Wonders fin(cv, 'silver', 'silver').
No text, letters or digits anywhere: where a brief asked for one (Room 40's number, the green "C" of the Secret
Service Bureau, the warden's "W") the picture shows the object without it.

Render (from this folder, at most two processes):
    python icons_r8_threads_d.py [ids]                      -> 64 px icons, sheets out/r8_threads_d_icon_<n>.png
    PAINT_MODE=splash python icons_r8_threads_d.py [ids]    -> splashes (wonders only), out/r8_threads_d_splash_<n>.png
    python icons_r8_threads_d.py --sheets                   -> sheets only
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
from icons_r7_tu import bg, rp, edge, outline_out, bricks, grain_v, grain_h, leafp, flame2, person, seated, open_book, chinese_roof
from icons_r6_outbound import starfield, sunstar, orb, lump, bowl, rotf
import kit_scenery as KS
import kit_people as KP
import kit_animals as KA

ICON = (MODE == 'icon')
ICONS = {}
SPLASH = []


def reg(f):
    ICONS[f.__name__] = f
    return f


def wonder(f):
    """A wonder: icon + splash from this one function."""
    ICONS[f.__name__] = f
    SPLASH.append(f.__name__)
    return f


# ============================================================== helpers
def mw(icon, other):
    """Mode-dependent size: thin things must stay visible after the 6x reduction of an icon."""
    return icon if ICON else other


def clip01(a):
    return np.clip(a, 0, 1)


def shp(cv, m, col, bv=0.012, sh=0.35, ol=0.55, gloss=0.2, ow=None, **kw):
    cv.shape(m, col, bevel=bv, shadow=sh, outline=ol, gloss=gloss, ow=ow or mw(0.010, 0.0045), **kw)


def det(cv, m, col, bv=0.004, gloss=0.2, ol=0.0, **kw):
    """A detail sitting on another shape (no drop shadow)."""
    cv.shape(m, col, bevel=bv, shadow=0, outline=ol, gloss=gloss, ow=mw(0.008, 0.004), **kw)


def sky(cv, top, bot, hor=0.75, clouds=0.3, cl='#ffffff', sc=5):
    cv.fill(vgrad(top, bot, 0.0, hor))
    if clouds:
        n = noise(cv.rng, sc, 3)
        cv.over(cl, clip01((n - 0.55) * 2.4) * clouds * clip01(1.15 - YN / max(hor, 0.01)))


def ground(cv, y, top, bot, rough=0.25, y1=1.05, soft=1.0):
    m = band(y, y1, soft)
    g = vgrad(top, bot, y, 1.0)
    n = noise(cv.rng, 14, 3)
    cv.over(clip01(g * (1 - rough / 2 + rough * n[..., None])), m)
    return m


def ground(cv, y, top, bot, rough=0.25, y1=1.05, soft=1.0):  # noqa: F811  (December 2026: the older one above stays as reference)
    return KS.free_ground(cv, y, top, bot, rough, 14, band(y, y1, soft))


def water(cv, y0, top, bot, y1=1.05, glint='#ffffff', k=0.35, freq=60.0):
    m = band(y0, y1, 0.8)
    cv.over(vgrad(top, bot, y0, min(y1, 1.0)), m)
    n = noise(cv.rng, 24, 2)
    yy = clip01((YN - y0) / max(1e-3, (min(y1, 1.0) - y0)))
    st = (np.sin((yy ** 0.7) * freq + n * 6.0) > 0.75).astype(np.float32)
    st = ndi.gaussian_filter(st, (0.6 * U / 384.0, 4.0 * U / 384.0))
    cv.add(glint, st * m * k)
    return m


def water(cv, y0, top, bot, y1=1.05, glint='#ffffff', k=0.35, freq=60.0):  # noqa: F811  (December 2026: the older one above stays as reference)
    noise(cv.rng, 24, 2)
    return KS.free_water(cv, y0, top, bot, y1, glint, k, band(y0, y1, 0.8))


def halo(cv, x, y, r, col, k=0.5, p=2.0):
    d = np.sqrt((XN - x) ** 2 + (YN - y) ** 2)
    cv.add(col, clip01(1 - d / r) ** p * k)


def folds(freq, lo=0.55, hi=1.0, ph=0.0):
    """Vertical cloth folds: H x W brightness factor."""
    return lo + (hi - lo) * (0.5 + 0.5 * np.sin((XN * freq + ph) * 2 * math.pi))


def qpt(Q, u, v):
    """Bilinear point in quad Q = (top-left, top-right, bottom-right, bottom-left)."""
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = Q
    tx, ty = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
    bx, by = x3 + (x2 - x3) * u, y3 + (y2 - y3) * u
    return (tx + (bx - tx) * v, ty + (by - ty) * v)


def qcell(Q, u0, v0, u1, v1):
    return [qpt(Q, u0, v0), qpt(Q, u1, v0), qpt(Q, u1, v1), qpt(Q, u0, v1)]


def box(cv, x0, x1, y0, h, dx, dy, top, front, side=None, bv=0.01, sh=0.4, ol=0.55, gloss=0.2):
    """A block seen from the front and a little above: front face x0..x1 x y0..y0+h, the top recedes by (dx, -dy)."""
    tm = poly([(x0, y0), (x1, y0), (x1 + dx, y0 - dy), (x0 + dx, y0 - dy)])
    fm = rect(x0, y0, x1, y0 + h)
    allm = union(tm, fm)
    sm = None
    if dx > 0:
        sm = poly([(x1, y0), (x1 + dx, y0 - dy), (x1 + dx, y0 + h - dy), (x1, y0 + h)])
        allm = union(allm, sm)
    elif dx < 0:
        sm = poly([(x0, y0), (x0 + dx, y0 - dy), (x0 + dx, y0 + h - dy), (x0, y0 + h)])
        allm = union(allm, sm)
    if sh:
        cv.mul(blur(shift(allm, 0.014, 0.02), 0.02), sh)
    cv.shape(fm, front, bevel=bv, shadow=0, outline=ol, gloss=gloss, ow=mw(0.009, 0.004))
    if sm is not None:
        cv.shape(sm, side if side is not None else darken(front, 0.3), bevel=bv, shadow=0, outline=ol, gloss=gloss * 0.5, ow=mw(0.009, 0.004))
    cv.shape(tm, top, bevel=bv, shadow=0, outline=ol, gloss=gloss, ow=mw(0.009, 0.004))
    return tm, fm, sm


def hat(cv, hx, hy, hr, kind, col='#1a1a1e', d=1):
    if kind == 'bowler':
        m = union(ell(hx, hy - hr * 0.62, hr * 0.98, hr * 0.80) * (YN < hy - hr * 0.42), ell(hx, hy - hr * 0.45, hr * 1.45, hr * 0.27))
    elif kind == 'topper':
        m = union(rect(hx - hr * 0.8, hy - hr * 2.0, hx + hr * 0.8, hy - hr * 0.5), ell(hx, hy - hr * 0.5, hr * 1.35, hr * 0.25))
    elif kind == 'peaked':
        m = union(ell(hx, hy - hr * 0.85, hr * 1.25, hr * 0.40), rect(hx - hr * 0.95, hy - hr * 0.85, hx + hr * 0.95, hy - hr * 0.45),
                  ell(hx + d * hr * 0.6, hy - hr * 0.45, hr * 0.75, hr * 0.18))
    elif kind == 'turban':
        m = ell(hx, hy - hr * 0.48, hr * 1.2, hr * 0.85) * (YN < hy - hr * 0.02)
    elif kind == 'helmet':
        m = union(ell(hx, hy - hr * 0.55, hr * 0.95, hr * 0.72) * (YN < hy - hr * 0.5), ell(hx, hy - hr * 0.5, hr * 1.6, hr * 0.22))
    elif kind == 'cap':
        m = ell(hx, hy - hr * 0.45, hr * 1.0, hr * 0.62) * (YN < hy - hr * 0.3)
    elif kind == 'beret':
        m = ell(hx - d * hr * 0.2, hy - hr * 0.62, hr * 1.12, hr * 0.42)
    elif kind == 'tall':
        m = union(poly([(hx - hr * 0.8, hy - hr * 0.5), (hx - hr * 0.6, hy - hr * 1.9), (hx + hr * 0.6, hy - hr * 1.9), (hx + hr * 0.8, hy - hr * 0.5)]),
                  ell(hx, hy - hr * 0.5, hr * 1.0, hr * 0.25))
    else:
        return
    cv.shape(m, col, bevel=0.004, gloss=0.3, shadow=0, outline=0.5, ow=mw(0.005, 0.0035))


def heads_row(cv, specs, sh=0.15, ol=0.5):
    """Cheap small figures seen from the waist up (audiences, crews): specs = [(x, y_head, s, body, skin, hair)].
    Bodies are merged per colour."""
    groups, hs = {}, {}
    for (x, y, s, body, skin, hair) in specs:
        m = union(ell(x, y + s * 0.95, s * 0.95, s * 0.75), rect(x - s * 0.9, y + s * 0.95, x + s * 0.9, y + s * 2.4))
        groups[body] = union(groups[body], m) if body in groups else m
        hs.setdefault((skin, hair), []).append((x, y, s * 0.55, s * 0.6))
    for c, m in groups.items():
        cv.shape(m, c, bevel=0.004, gloss=0.15, shadow=sh, outline=ol, ow=mw(0.006, 0.003))
    for (sk, hr_), es in hs.items():
        m = ells(es)
        cv.shape(m, sk, bevel=0.003, gloss=0.15, shadow=0, outline=ol, ow=mw(0.006, 0.003))
        if hr_:
            cv.over(hr_, ells([(x, y - r * 0.35, r * 0.95, r * 0.7) for (x, y, r, r2) in es]) * (1 - ells([(x, y + r * 0.25, r * 0.9, r * 0.8) for (x, y, r, r2) in es])))


def heads_row(cv, specs, sh=0.15, ol=0.5):  # noqa: F811  (December 2026: the older one above stays as reference)
    r2 = KP._rng(cv, 982)
    for (x, y, s, body, skin, hair) in sorted(specs, key=lambda q: q[1]):
        front = y < 0.62
        KP.bust(cv, x, y + 0.98 * s, 2.7 * s, 0.98 * s, x, y, 0.54 * s, body, skin, hair or '#2a1e16', 'hair' if hair else 'bald', front=front, sh=sh, ol=ol, d=1 if r2.random() < 0.5 else -1)


def quill(cv, p0, p1, w, vane='#f2ece0', shaft='#d8c8a0', nib='#2a1a10'):
    """A feather quill from its feather tip p0 to its nib p1; w = half-width of the vane."""
    x0, y0 = p0
    x1, y1 = p1
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy, ux
    left, right = [], []
    for i in range(25):
        t = 0.74 * i / 24.0
        f = math.sin(math.pi * t / 0.74) ** 0.6
        px, py = x0 + ux * L * t, y0 + uy * L * t
        left.append((px + nx * w * f, py + ny * w * f))
        right.append((px - nx * w * 0.6 * f, py - ny * w * 0.6 * f))
    vm = poly(left + right[::-1])
    shp(cv, vm, vane, bv=w * 0.5, gloss=0.25, sh=0.4, ol=0.5)
    bl = []
    for i in range(3, 22, 2):
        t = 0.74 * i / 24.0
        px, py = x0 + ux * L * t, y0 + uy * L * t
        bl.append(((px, py), (px + nx * w * 0.9 - ux * w * 0.6, py + ny * w * 0.9 - uy * w * 0.6)))
    cv.mul(lines(bl, mw(0.005, 0.002)) * vm, 0.22)
    shp(cv, line([(x0 + ux * L * 0.02, y0 + uy * L * 0.02), (x0 + ux * L * 0.93, y0 + uy * L * 0.93)], max(0.006, w * 0.22)), shaft, bv=0.004, sh=0.2, ol=0.5)
    tip = poly([(x0 + ux * L * 0.9 + nx * w * 0.14, y0 + uy * L * 0.9 + ny * w * 0.14), (x1, y1), (x0 + ux * L * 0.9 - nx * w * 0.14, y0 + uy * L * 0.9 - ny * w * 0.14)])
    shp(cv, tip, nib, bv=0.003, sh=0.15, ol=0.5, gloss=0.5)


def dividers(cv, hinge, ang, L, spread, col='#e8c060'):
    """Brass dividers: hinge point, axis angle (degrees, clockwise from +x), leg length, half-opening in degrees."""
    hx, hy = hinge
    legs = []
    for sg in (-1, 1):
        a = math.radians(ang + sg * spread)
        tip = (hx + L * math.cos(a), hy + L * math.sin(a))
        legs.append(line([(hx, hy), tip], mw(0.022, 0.012)))
        legs.append(line([((hx + tip[0] * 3) / 4.0, (hy + tip[1] * 3) / 4.0), tip], mw(0.012, 0.006)))
    m = union(*legs)
    shp(cv, m, hgrad(lighten(col, 0.3), darken(col, 0.35), hx - L, hx + L), bv=0.006, gloss=0.7, sh=0.4, ol=0.6)
    shp(cv, ell(hx, hy, mw(0.028, 0.016)), lighten(col, 0.15), bv=0.01, gloss=0.8, sh=0.2, ol=0.6)


def key_shape(p_bow, p_tip, s):
    x0, y0 = p_bow
    x1, y1 = p_tip
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy, ux
    F = lambda u, v: (x0 + ux * u + nx * v, y0 + uy * u + ny * v)
    bow = ring(x0, y0, s * 0.72, s * 0.72, s * 0.40)
    shank = line([F(s * 0.8, 0), F(L, 0)], s * 0.30)
    bit = poly([F(L - s * 0.95, 0), F(L - s * 0.95, s * 0.85), F(L - s * 0.62, s * 0.85), F(L - s * 0.62, s * 0.45), F(L - s * 0.38, s * 0.45),
                F(L - s * 0.38, s * 0.85), F(L - s * 0.05, s * 0.85), F(L - s * 0.05, 0)])
    return union(bow, shank, bit)


def oil_lamp(cv, cx, base, s, col='#b8782c', fl=True):
    """A Roman-style clay / bronze oil lamp with its nozzle to the right."""
    handle = ring(cx - s * 0.37, base - s * 0.2, s * 0.085, s * 0.075, s * 0.045)
    shp(cv, handle, col, bv=s * 0.03, gloss=0.5, sh=0.3)
    body = union(ell(cx, base - s * 0.15, s * 0.34, s * 0.14),
                 poly([(cx + s * 0.18, base - s * 0.24), (cx + s * 0.52, base - s * 0.25), (cx + s * 0.58, base - s * 0.18),
                       (cx + s * 0.50, base - s * 0.11), (cx + s * 0.2, base - s * 0.07)]),
                 ell(cx, base - s * 0.02, s * 0.15, s * 0.035))
    shp(cv, body, vgrad(lighten(col, 0.35), darken(col, 0.45), base - s * 0.3, base), bv=s * 0.1, gloss=0.6, sh=0.45, ol=0.6)
    det(cv, ell(cx - s * 0.03, base - s * 0.24, s * 0.12, s * 0.035), darken(col, 0.55), depth=-1)
    if fl:
        flame2(cv, cx + s * 0.54, base - s * 0.24, s * 0.48, ang=4, glow=1.2)


def eye(cv, cx, cy, hw, iris='#8a5a1c'):
    hh = hw * 0.46
    R = (hw * hw + hh * hh) / (2 * hh)
    a = R - hh
    al = inter(ell(cx, cy + a, R), ell(cx, cy - a, R))
    cv.shape(al, '#efe6d6', bevel=hh * 0.6, depth=1.2, gloss=0.25, shadow=0, outline=0.85, ow=mw(0.012, 0.006))
    ix = cx + hw * 0.06
    cv.over(rgrad(ix, cy, hh * 0.95, '#f0c860', iris), ell(ix, cy, hh * 0.92) * al)
    cv.over('#0a0806', ell(ix, cy, hh * 0.42) * al)
    cv.add('#ffffff', ell(ix - hh * 0.32, cy - hh * 0.34, hh * 0.2, soft=1.0) * 0.9)
    cv.mul(clip01(al - shift(al, 0, hh * 0.3)), 0.55)


def blast_disc(cv, cx, cy, r, col='#9aa4ae', bolts=12, rx=None):
    """Round steel door face (rx < r foreshortens it into an ellipse)."""
    rx = rx or r
    m = ell(cx, cy, rx, r)
    shp(cv, m, rgrad(cx - rx * 0.3, cy - r * 0.3, r * 1.6, lighten(col, 0.25), darken(col, 0.45)), bv=r * 0.18, gloss=0.5, sh=0.5, ol=0.65)
    det(cv, ring(cx, cy, rx * 0.72, r * 0.72, r * 0.05), darken(col, 0.25), depth=-1)
    bm = ells([(cx + rx * 0.86 * math.cos(2 * math.pi * k / bolts), cy + r * 0.86 * math.sin(2 * math.pi * k / bolts), r * 0.05, r * 0.05) for k in range(bolts)])
    det(cv, bm, lighten(col, 0.2), bv=0.003, gloss=0.6, ol=0.4)
    return m


def fort_pts(cx, cy, R, n, rot0=-90.0, kc=0.76, ks=0.82, w1=0.16, w2=0.19, sy=1.0):
    """Outline of an n-bastion trace: salients at R, shoulders at R*ks, curtains at R*kc (angles as pitch fractions)."""
    pts = []
    pitch = 360.0 / n
    for i in range(n):
        a = rot0 + i * pitch
        for (da, rr) in ((-w2, kc), (-w1, ks), (0.0, 1.0), (w1, ks), (w2, kc)):
            t = math.radians(a + da * pitch)
            pts.append((cx + R * rr * math.cos(t), cy + R * rr * sy * math.sin(t)))
    return pts


def scaled(pts, cx, cy, k, ky=None):
    ky = k if ky is None else ky
    return [(cx + (x - cx) * k, cy + (y - cy) * ky) for (x, y) in pts]


def lattice_lock(cv, cx, top, bot, w, col='#5ff0ff', node=None, lw=None, fill='#1a2a7a', keyhole=True, pitch=None):
    """A padlock made of glowing lattice points: body from y = (top + bot) / 2 to bot, shackle above."""
    node = node or mw(0.020, 0.0085)
    lw = lw or mw(0.008, 0.0035)
    pitch = pitch or w / 8.0
    yb = top + (bot - top) * 0.42
    body = rrect(cx - w / 2, yb, cx + w / 2, bot, w * 0.08)
    cv.glow(body, col, 0.05, 0.25)
    cv.over(fill, body * 0.55)
    nodes, links = [], []
    nx_, ny_ = int(round(w / pitch)), int(round((bot - yb) / pitch))
    grid = {}
    khx, khy = cx, yb + (bot - yb) * 0.45
    kr = pitch * 0.9
    for i in range(nx_ + 1):
        for j in range(ny_ + 1):
            x = cx - w / 2 + w * i / nx_
            y = yb + (bot - yb) * j / ny_
            if keyhole and math.hypot(x - khx, (y - khy) * 0.8) < kr * 1.1:
                continue
            if keyhole and abs(x - khx) < kr * 0.5 and khy < y < khy + kr * 2.6:
                continue
            grid[(i, j)] = (x, y)
            nodes.append((x, y))
    for (i, j), p in grid.items():
        for (di, dj) in ((1, 0), (0, 1)) + (((1, 1),) if (i + j) % 2 == 0 else ((1, -1),)):
            q = grid.get((i + di, j + dj))
            if q is not None:
                links.append((p, q))
    # shackle: two concentric arcs joined like a ladder
    ro, ri = w * 0.36, w * 0.24
    sc_y = yb
    arcs = []
    nseg = 9
    for k in range(nseg + 1):
        a = math.radians(180 + 180.0 * k / nseg)
        po = (cx + ro * math.cos(a), sc_y + (yb - top) * math.sin(a) * 0.95)
        pi = (cx + ri * math.cos(a), sc_y + (yb - top) * 0.72 * math.sin(a) * 0.95)
        arcs.append((po, pi))
        nodes += [po, pi]
        links.append((po, pi))
        if k:
            links.append((arcs[k - 1][0], po))
            links.append((arcs[k - 1][1], pi))
            if k % 2:
                links.append((arcs[k - 1][0], pi))
    lm = lines(links, lw)
    cv.glow(lm, col, mw(0.02, 0.01), 0.7)
    cv.over(lighten(col, 0.35), lm * 0.9)
    nm = ells([(x, y, node, node) for (x, y) in nodes])
    cv.glow(nm, col, mw(0.03, 0.015), 0.8)
    cv.over(lighten(col, 0.7), nm)
    if keyhole:
        kh = union(ell(khx, khy, kr * 0.55), poly([(khx - kr * 0.32, khy), (khx + kr * 0.32, khy), (khx + kr * 0.5, khy + kr * 2.2), (khx - kr * 0.5, khy + kr * 2.2)]))
        cv.over('#05020f', kh * 0.9)
    return body


def tall_ship(cv, x, base, s, col, a=1.0, masts=3, d=1):
    """Silhouette of a square-rigged merchant ship (for mist and distance)."""
    m = poly([(x - d * s * 0.5, base - s * 0.17), (x + d * s * 0.52, base - s * 0.19), (x + d * s * 0.4, base), (x - d * s * 0.42, base)])
    xs = np.linspace(x - d * s * 0.28, x + d * s * 0.28, masts)
    rs, ls = [], []
    for i, mx in enumerate(xs):
        h = s * (0.98 if i == masts // 2 else 0.84)
        rs.append((mx - s * 0.009, base - s * 0.16 - h, mx + s * 0.009, base - s * 0.15))
        for k, yy in enumerate((0.36, 0.62, 0.85)):
            yw = s * (0.21 - 0.05 * k)
            rs.append((mx - yw, base - s * 0.16 - h * yy - s * 0.007, mx + yw, base - s * 0.16 - h * yy + s * 0.007))
    ls.append(((x - d * s * 0.5, base - s * 0.18), (xs[0], base - s * 0.16 - s * 0.84)))
    ls.append(((x + d * s * 0.52, base - s * 0.19), (xs[-1], base - s * 0.16 - s * 0.84)))
    ls.append(((x + d * s * 0.5, base - s * 0.2), (x + d * s * 0.78, base - s * 0.36)))
    m = union(m, rects(rs), lines(ls, max(0.002, s * 0.008)))
    cv.over(col, m * a)
    return m


def palm(cv, x, base, s, lean=0.0, leaf='#3f7a3a', trunk='#7a5a3a'):
    K.tree(cv, x, base, s, 'palm', leaf=leaf, trunk=trunk)


def pine(cv, x, base, s, col='#2f5a3a', trunk='#4a3424'):
    K.tree(cv, x, base, s, 'pine', leaf=col, trunk=trunk)


def poplar(cv, x, base, s, col='#4a7a3a', trunk='#5a4030'):
    shp(cv, rect(x - s * 0.03, base - s * 0.3, x + s * 0.03, base), trunk, bv=0.004, sh=0.2)
    shp(cv, ell(x, base - s * 0.62, s * 0.16, s * 0.42), col, bv=s * 0.08, gloss=0.15, sh=0.3)


def window_glow(cv, m, col='#ffd890', k=0.9):
    cv.over(col, m * k)
    cv.glow(m, col, 0.02, 0.3)


# ============================================================== CH - the Shadow
@reg
def hz_tech_spycraft():
    cv = Canvas(81101)
    bg(cv, '#3e3c92', '#0a0a26', cy=0.5, fibre=0.03)
    cv.over('#04040c', blur(rect(0.36, 0.09, 0.78, 0.82), 0.01))
    cv.add('#6a4430', ell(0.565, 0.42, 0.16, 0.15, soft=10) * 0.35)
    eye(cv, 0.565, 0.41, 0.115)
    for side in (-1, 1):
        if side < 0:
            pts = [(0.03, 0.08)] + bez((0.47, 0.08), (0.34, 0.42), (0.45, 0.80), 18) + [(0.03, 0.80)]
        else:
            pts = bez((0.66, 0.08), (0.80, 0.42), (0.67, 0.80), 18) + [(0.97, 0.80), (0.97, 0.08)]
        m = poly(pts)
        f = folds(8.0, 0.42, 1.0, 0.1 if side < 0 else 0.35)
        col = vgrad('#5452b8', '#1c1a52', 0.08, 0.80) * f[..., None]
        shp(cv, m, clip01(col), bv=0.02, gloss=0.15, sh=0.55, ol=0.65)
        hem = m * band(0.765, 0.80)
        cv.over('#d8a840', hem * 0.9)
    # the brass rod with its rings
    shp(cv, rrect(0.02, 0.055, 0.98, 0.085, 0.015), hgrad('#ffe08a', '#9a6a1c', 0.02, 0.98), bv=0.012, gloss=0.6, sh=0.45)
    shp(cv, union(*[ring(x, 0.083, 0.022, 0.016, 0.01) for x in (0.09, 0.2, 0.31, 0.42, 0.7, 0.82, 0.92)]), '#e8b84a', bv=0.004, gloss=0.6, sh=0.2)
    # the ledge and the lamp
    shp(cv, rect(0.04, 0.855, 0.96, 0.96), vgrad('#5a3e2a', '#24160c', 0.855, 0.96), bv=0.012, gloss=0.2, sh=0.4)
    halo(cv, 0.64, 0.78, 0.55, '#ffb050', 0.38)
    oil_lamp(cv, 0.50, 0.865, 0.30, '#c08a3a')
    return fin(cv, 'azure')


@reg
def hz_tech_cryptanalysis():
    cv = Canvas(81102)
    bg(cv, '#7a3c24', '#1c0a04', cy=0.45, fibre=0.04)
    rng = cv.rng
    c = (0.42, 0.5)
    A = -5
    sheet = poly(rp([(0.09, 0.11), (0.69, 0.11), (0.70, 0.89), (0.08, 0.88)], A, c))
    shp(cv, sheet, vgrad('#f8ecd2', '#d8c298', 0.11, 0.89), bv=0.012, gloss=0.08, sh=0.55, ol=0.55, sh_off=(0.015, 0.02))
    n = noise(rng, 9, 3)
    cv.mul(clip01((n - 0.62) * 2.5) * sheet, 0.25)
    segs, dots = [], []
    for r in range(8):
        y = 0.17 + r * 0.088
        x = 0.15
        while x < 0.62:
            k = int(rng.integers(0, 6))
            s = 0.017
            if k == 0:
                segs.append([(x - s, y - s), (x - s, y + s), (x + s, y + s), (x + s, y - s)])
            elif k == 1:
                segs.append([(x - s, y - s), (x + s, y - s), (x + s, y + s), (x - s, y + s)])
            elif k == 2:
                segs.append([(x - s, y - s), (x + s, y - s), (x + s, y + s), (x - s, y + s), (x - s, y - s)])
            elif k == 3:
                segs.append([(x - s, y + s), (x - s, y - s), (x + s, y - s), (x + s, y + s)])
            elif k == 4:
                segs.append([(x - s, y - s * 0.7), (x, y + s), (x + s, y - s * 0.7)])
            else:
                segs.append([(x + s * math.cos(t), y + s * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 12)])
            if k == 2 or k == 5 or rng.random() < 0.5:
                dots.append((x, y - (0.003 if k == 4 else 0.0)))
            x += 0.056 + (0.03 if rng.random() < 0.15 else 0.0)
    segs = [rp(sg, A, c) for sg in segs]
    dots = [rp([p], A, c)[0] for p in dots]
    cv.over('#4a2610', union(lines(segs, mw(0.010, 0.005)), ells([(x, y, mw(0.008, 0.004), mw(0.008, 0.004)) for (x, y) in dots])) * sheet * 0.9)
    # the counting slip with red tallies
    c2 = (0.8, 0.5)
    slip = poly(rp([(0.70, 0.15), (0.90, 0.16), (0.90, 0.84), (0.70, 0.83)], 4, c2))
    shp(cv, slip, vgrad('#f4e6c8', '#d2bc90', 0.15, 0.84), bv=0.01, gloss=0.08, sh=0.5, ol=0.55)
    tl = []
    counts = (9, 3, 7, 1, 6, 4, 8, 2)
    for r, cnt in enumerate(counts):
        y = 0.20 + r * 0.08
        for k in range(cnt):
            g, i = divmod(k, 5)
            x = 0.725 + g * 0.085 + i * 0.016
            if i < 4:
                tl.append([(x, y - 0.02), (x, y + 0.02)])
            else:
                tl.append([(x - 0.068, y + 0.016), (x - 0.008, y - 0.016)])
    tl = [rp(sg, 4, c2) for sg in tl]
    cv.over('#b8241a', lines(tl, mw(0.010, 0.005)) * slip * 0.95)
    quill(cv, (0.06, 0.60), (0.62, 0.90), 0.055, vane='#f0ece4', shaft='#e0d0a8')
    return fin(cv, 'azure')


@reg
def hz_tech_modern_policing():
    cv = Canvas(81103)
    bg(cv, '#c8b070', '#2a2010', cy=0.40)
    halo(cv, 0.32, 0.22, 0.6, '#fff0c0', 0.25)
    shp(cv, arc(0.5, 0.79, 0.235, 0.12, 15, 165, 0.03), '#121214', bv=0.008, gloss=0.5, sh=0.35)
    L = bez((0.265, 0.80), (0.27, 0.42), (0.36, 0.22), 14) + bez((0.36, 0.22), (0.42, 0.13), (0.5, 0.13), 8)
    prof = L + [(1.0 - x, y) for (x, y) in L[::-1]]
    dome = poly(prof)
    N = vgrad('#3a4c86', '#0e1630', 0.13, 0.80)
    shp(cv, dome, N, bv=0.07, depth=1.2, gloss=0.18, sh=0.55, ol=0.65)
    cv.mul(lines([bez((0.5, 0.14), (0.47, 0.45), (0.5, 0.78), 12)], mw(0.008, 0.004)) * dome, 0.35)
    for sg in (-1, 1):
        cv.mul(lines([bez((0.5 + sg * 0.02, 0.15), (0.5 + sg * 0.17, 0.40), (0.5 + sg * 0.20, 0.78), 12)], mw(0.008, 0.004)) * dome, 0.3)
    brim = sub(ell(0.5, 0.80, 0.32, 0.065), ell(0.5, 0.775, 0.235, 0.035))
    shp(cv, union(brim, rect(0.265, 0.77, 0.735, 0.80)), vgrad('#2c3c70', '#080e20', 0.74, 0.87), bv=0.018, gloss=0.35, sh=0.4, ol=0.6)
    shp(cv, rect(0.47, 0.095, 0.53, 0.14), '#c8ccd4', bv=0.008, gloss=0.6, sh=0.2)
    shp(cv, ell(0.5, 0.09, 0.035, 0.03), rgrad(0.49, 0.08, 0.04, '#ffffff', '#8a909a'), bv=0.012, gloss=0.8, sh=0.2)
    # the star badge
    bx, by = 0.5, 0.50
    shp(cv, star(bx, by, 0.135, 8, 0.66, rot=-math.pi / 2), rgrad(bx - 0.04, by - 0.05, 0.16, '#ffffff', '#8a929e'), bv=0.03, gloss=0.8, sh=0.45, ol=0.6)
    det(cv, ell(bx, by, 0.062), rgrad(bx - 0.02, by - 0.02, 0.07, '#4a6ad0', '#14245a'), bv=0.02, gloss=0.6, ol=0.5)
    det(cv, ring(bx, by, 0.062, 0.062, 0.012), '#e6eaf0', bv=0.004, gloss=0.7, ol=0.3)
    det(cv, ell(bx, by, 0.022), '#e6eaf0', bv=0.008, gloss=0.8, ol=0.3)
    det(cv, poly([(bx - 0.04, 0.395), (bx - 0.03, 0.355), (bx - 0.012, 0.378), (bx, 0.348), (bx + 0.012, 0.378), (bx + 0.03, 0.355), (bx + 0.04, 0.395)]),
        '#e6eaf0', bv=0.006, gloss=0.8, ol=0.45)
    return fin(cv, 'azure')


@reg
def hz_tech_secret_services():
    cv = Canvas(81104)
    bg(cv, '#2f5c46', '#06140c', cy=0.45, tex=0.18)
    c = (0.5, 0.5)
    A = 7
    back = poly(rp([(0.12, 0.21), (0.34, 0.21), (0.38, 0.15), (0.58, 0.15), (0.62, 0.21), (0.88, 0.21), (0.88, 0.85), (0.12, 0.85)], A, c))
    shp(cv, back, '#b88c50', bv=0.012, sh=0.55, ol=0.6)
    cv.over('#f4f0e6', poly(rp([(0.15, 0.22), (0.85, 0.22), (0.85, 0.26), (0.15, 0.26)], A + 1.5, c)) * 0.95)
    front = poly(rp([(0.11, 0.255), (0.89, 0.255), (0.89, 0.87), (0.11, 0.87)], A, c))
    shp(cv, front, vgrad('#f0d49a', '#c49c5a', 0.25, 0.87), bv=0.014, gloss=0.12, sh=0.35, ol=0.6)
    n = noise(cv.rng, 20, 2)
    cv.mul(front * (n - 0.5) * 0.25, 1.0)
    tape = poly(rp([(0.10, 0.50), (0.90, 0.50), (0.90, 0.565), (0.10, 0.565)], A, c))
    det(cv, tape, vgrad('#d0342a', '#8a1410', 0.5, 0.57), bv=0.006, gloss=0.3, ol=0.4)
    bx, by = rp([(0.64, 0.535)], A, c)[0]
    blob = union(ell(bx, by, 0.11, 0.10), ell(bx + 0.075, by + 0.06, 0.04), ell(bx - 0.08, by + 0.055, 0.035), ell(bx + 0.03, by - 0.085, 0.035),
                 ell(bx - 0.06, by - 0.06, 0.03))
    shp(cv, blob, rgrad(bx - 0.03, by - 0.04, 0.14, '#e0443a', '#7a0c08'), bv=0.05, gloss=0.65, sh=0.45, ol=0.6)
    det(cv, ring(bx, by, 0.062, 0.058, 0.014), '#7a0c0a', depth=-1.2, bv=0.006)
    det(cv, star(bx, by, 0.036, 5, 0.45), '#8a100c', depth=-1.2, bv=0.006)
    km = key_shape((0.17, 0.79), (0.52, 0.68), 0.055)
    shp(cv, km, rgrad(0.3, 0.7, 0.4, '#5a5a62', '#0e0e12'), bv=0.014, gloss=0.75, sh=0.55, ol=0.65)
    return fin(cv, 'azure')


@reg
def hz_tech_signals_intelligence():
    cv = Canvas(81105)
    bg(cv, '#1c4a2c', '#020804', cy=0.55)
    rng = cv.rng
    for (y, amp, a, w) in ((0.25, 0.06, 1.0, mw(0.016, 0.007)), (0.36, 0.035, 0.5, mw(0.011, 0.005))):
        pts = []
        x = -0.02
        k = 0
        while x < 1.04:
            pts.append((x, y + (amp if k % 2 else -amp) * (0.5 + 0.5 * rng.random())))
            x += 0.03 + 0.02 * rng.random()
            k += 1
        m = line(pts, w)
        cv.glow(m, '#40ff80', 0.03, 0.8 * a)
        cv.over('#d0ffd8', m * a)
    cx, cy, r = 0.5, 0.63, 0.26
    shp(cv, ell(cx, cy, r), hgrad('#ffe48a', '#7a4a10', cx - r, cx + r), bv=0.03, gloss=0.65, sh=0.55, ol=0.65)
    face = ell(cx, cy, r * 0.80)
    cv.shape(face, rgrad(cx - 0.04, cy - 0.05, r, '#24442c', '#081208'), bevel=0.02, depth=-1.0, gloss=0, shadow=0, outline=0.6)
    tk = []
    for i in range(25):
        a = math.radians(200 + 140 * i / 24.0)
        r0 = r * (0.56 if i % 4 == 0 else 0.63)
        tk.append(((cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + r * 0.72 * math.cos(a), cy + r * 0.72 * math.sin(a))))
    tm = lines(tk, mw(0.010, 0.005))
    cv.glow(tm, '#60ff90', 0.015, 0.6)
    cv.over('#c8ffd0', tm)
    a = math.radians(-58)
    shp(cv, line([(cx - 0.05 * math.cos(a), cy - 0.05 * math.sin(a)), (cx + r * 0.66 * math.cos(a), cy + r * 0.66 * math.sin(a))], mw(0.016, 0.008)),
        '#ff8a3a', bv=0.004, gloss=0.6, sh=0.3, ol=0.5)
    shp(cv, ell(cx, cy, 0.045), rgrad(cx - 0.01, cy - 0.015, 0.05, '#5a5a5a', '#101010'), bv=0.018, gloss=0.6, sh=0.3)
    # the headphones hung over the dial
    shp(cv, arc(0.5, 0.53, 0.31, 0.37, 192, 348, 0.038), vgrad('#3a3a3a', '#0a0a0a', 0.15, 0.5), bv=0.012, gloss=0.6, sh=0.5, ol=0.65)
    for sg in (-1, 1):
        x = 0.5 + sg * 0.315
        shp(cv, rect(x - 0.012, 0.42, x + 0.012, 0.50), '#8a8e96', bv=0.005, gloss=0.6, sh=0.2)
        shp(cv, ell(x, 0.585, 0.095, 0.115), rgrad(x - 0.03, 0.55, 0.13, '#4a4a4a', '#050505'), bv=0.04, gloss=0.6, sh=0.5, ol=0.65)
        det(cv, ell(x + sg * 0.02, 0.585, 0.05, 0.065), '#5a3a22', bv=0.02, gloss=0.2, ol=0.4)
    shp(cv, line(bez((0.185, 0.69), (0.20, 0.92), (0.40, 0.95), 16), mw(0.014, 0.006)), '#2a2a2a', bv=0.004, gloss=0.4, sh=0.3)
    return fin(cv, 'azure')


@reg
def hz_tech_space_domain_awareness():
    cv = Canvas(81106)
    cv.fill(vgrad('#020616', '#164490', 0.0, 1.0))
    starfield(cv, 140, 0.6, big=2)
    rng = cv.rng
    for (cx, cy, rx, ry, ang, n) in ((0.5, 1.22, 0.88, 0.95, 0, 7), (0.66, 1.08, 0.66, 0.70, 14, 5), (0.30, 1.05, 1.0, 0.62, -10, 6)):
        m = rot(ring(cx, cy, rx, ry, mw(0.009, 0.004)), ang, cx, cy)
        cv.add('#8ec0ff', m * 0.55)
        P = rotf(cx, cy, ang)
        for k in range(n):
            t = math.radians(200 + 140 * (k + 0.5) / n + rng.uniform(-6, 6))
            px, py = P(rx * math.cos(t), ry * math.sin(t))
            if not (0.08 < px < 0.92 and 0.08 < py < 0.66):
                continue
            if rng.random() < 0.55:
                glowdot(cv, px, py, mw(0.012, 0.005), '#ffffff', 2.5, 0.8)
                cv.over('#9ab8e8', rects([(px - mw(0.032, 0.014), py - mw(0.006, 0.003), px + mw(0.032, 0.014), py + mw(0.006, 0.003))]))
            else:
                cv.over('#b0b4bc', ell(px, py, mw(0.008, 0.004)))
    hill = poly([(-0.1, 0.80), (0.2, 0.76), (0.55, 0.80), (0.8, 0.82), (1.1, 0.84), (1.1, 1.1), (-0.1, 1.1)])
    shp(cv, hill, vgrad('#16243a', '#05080e', 0.76, 1.0), bv=0.01, sh=0, ol=0.5)
    shp(cv, poly([(0.30, 0.87), (0.34, 0.62), (0.40, 0.62), (0.44, 0.87)]), vgrad('#c8d0da', '#5a6470', 0.62, 0.87), bv=0.012, gloss=0.3, sh=0.4)
    shp(cv, rect(0.24, 0.86, 0.50, 0.90), '#4a5260', bv=0.008, sh=0.3)
    bowl(cv, 0.37, 0.52, 0.22, k=0.5, ang=-38, col='#eef2f6', back='#6a737e', axis=(-0.55, 0.55))
    return fin(cv, 'azure')


@reg
def hz_tech_post_quantum_cryptography():
    cv = Canvas(81107)
    bg(cv, '#4e2096', '#08021c', cy=0.5)
    n = noise(cv.rng, 3, 3)
    cv.add('#2a1060', clip01(n - 0.4) * 0.5)
    lattice_lock(cv, 0.5, 0.12, 0.88, 0.56, pitch=0.07)
    return fin(cv, 'azure')


@reg
def hz_informers_office():
    cv = Canvas(81108)
    sky(cv, '#5a8ac4', '#f2dcae', 0.6, clouds=0.25)
    shp(cv, rect(0.38, 0.26, XMAX + 0.1, 0.72), vgrad('#e4c48e', '#b08a58', 0.26, 0.72), bv=0.01, gloss=0.1, sh=0.3)
    cv.mul(bricks(0.38, 0.26, 0.09, 0.04, 0.003) * rect(0.38, 0.26, 1.2, 0.72), 0.15)
    cv.over('#3a2a1c', rects([(0.60, 0.30, 0.66, 0.38), (0.80, 0.30, 0.86, 0.38)]) * 0.85)
    ground(cv, 0.70, '#d0b080', '#8a6a44')
    # the market stall
    shp(cv, rects([(0.52, 0.44, 0.535, 0.72), (0.905, 0.44, 0.92, 0.72)]), '#6a4a2a', bv=0.004, sh=0.3)
    aw = poly([(0.49, 0.38), (0.96, 0.38), (0.99, 0.48), (0.46, 0.48)])
    st = (np.sin(XN * 2 * math.pi * 14) > 0).astype(np.float32)
    shp(cv, aw, '#e8a838', bv=0.01, gloss=0.15, sh=0.4)
    cv.over('#f6e8c4', aw * blur(st, 0.002) * 0.85)
    cv.over('#a8601c', aw * band(0.465, 0.49) * 0.8)
    for (x, c, d) in ((0.62, '#3a6aa0', 1), (0.80, '#9a3a2a', -1)):
        person(cv, x, 0.70, 0.30, d=d, coat=c, robe=c, skin='#b8845a', hair='#2a1a10', arm=(70, 80) if d > 0 else (40, 90), beard='#2a1a10' if d < 0 else None)
    shp(cv, rect(0.53, 0.60, 0.91, 0.72), vgrad('#a87a48', '#6a4a28', 0.6, 0.72), bv=0.008, gloss=0.15, sh=0.35)
    fr = ells([(0.57 + 0.035 * i + 0.012 * (j % 2), 0.585 - 0.025 * j, 0.022, 0.02) for j in range(2) for i in range(4 - j)])
    shp(cv, fr, '#e8862a', bv=0.01, gloss=0.5, sh=0.2)
    fr2 = ells([(0.76 + 0.035 * i + 0.012 * (j % 2), 0.585 - 0.025 * j, 0.022, 0.02) for j in range(2) for i in range(4 - j)])
    shp(cv, fr2, '#7aa83a', bv=0.01, gloss=0.5, sh=0.2)
    # the informer behind the column
    cl = '#4a3020'
    body = poly([(0.27, 0.43), (0.36, 0.39), (0.44, 0.41), (0.50, 0.55), (0.53, 0.96), (0.27, 0.96)])
    shp(cv, body, vgrad('#5a3a26', '#24160c', 0.4, 0.96), bv=0.02, gloss=0.15, sh=0.45, ol=0.6)
    cv.mul(lines([((0.42, 0.45), (0.47, 0.95)), ((0.46, 0.5), (0.505, 0.95))], mw(0.008, 0.004)) * body, 0.35)
    hood = ell(0.39, 0.32, 0.075, 0.085)
    shp(cv, hood, vgrad('#5e3e28', '#2a1a10', 0.24, 0.41), bv=0.025, gloss=0.15, sh=0.3, ol=0.6)
    face = ell(0.415, 0.335, 0.042, 0.052) * (XN > 0.395)
    det(cv, face, '#b07a54', bv=0.012, gloss=0.2, ol=0.4)
    cv.over('#1a0e08', ell(0.43, 0.322, 0.008, 0.006) * 0.9)
    hand = union(ell(0.375, 0.30, 0.026, 0.034), rect(0.355, 0.30, 0.372, 0.37))
    det(cv, hand, '#a8744e', bv=0.008, gloss=0.2, ol=0.5)
    det(cv, poly([(0.33, 0.37), (0.37, 0.36), (0.40, 0.46), (0.33, 0.47)]), cl, bv=0.008, ol=0.5)
    # the column
    colm = rect(0.10, 0.12, 0.30, 0.97)
    g = hgrad('#f4ecdc', '#8a8070', 0.10, 0.30)
    shp(cv, colm, g, bv=0.03, gloss=0.25, sh=0.5, ol=0.6, grad=0)
    cv.mul(rects([(0.10 + 0.2 * (k + 0.5) / 7 - 0.006, 0.14, 0.10 + 0.2 * (k + 0.5) / 7 + 0.006, 0.95) for k in range(7)]), 0.18)
    shp(cv, rect(0.07, 0.065, 0.33, 0.125), '#e8e0d0', bv=0.012, gloss=0.2, sh=0.4)
    shp(cv, ell(0.20, 0.13, 0.12, 0.025), '#ddd4c2', bv=0.01, gloss=0.2, sh=0.2)
    shp(cv, rect(0.08, 0.93, 0.32, 0.99), '#d8d0c0', bv=0.01, gloss=0.2, sh=0.3)
    return fin(cv, 'bronze')


def _palm_leaf_bundle(cv, cx, cy, w, A=-6):
    """A palm-leaf manuscript between carved boards, tied with a saffron cord. cy = middle of the bundle."""
    c = (cx, cy)
    x0, x1 = cx - w / 2, cx + w / 2
    th = w * 0.12

    def P(pts):
        return poly(rp(pts, A, c))
    shp(cv, P([(x0, cy + th * 0.55), (x1, cy + th * 0.55), (x1 + w * 0.03, cy + th * 1.15), (x0 + w * 0.03, cy + th * 1.15)]), '#4a2412', bv=0.01, sh=0.55, ol=0.6)
    stack = P([(x0 + w * 0.01, cy - th * 0.45), (x1 - w * 0.01, cy - th * 0.45), (x1 + w * 0.02, cy + th * 0.62), (x0 + w * 0.02, cy + th * 0.62)])
    shp(cv, stack, vgrad('#f0d690', '#b8924a', cy - th * 0.5, cy + th * 0.6), bv=0.006, gloss=0.2, sh=0, ol=0.55)
    ls = [rp([(x0 + w * 0.015, cy - th * 0.45 + th * 1.05 * k / 9.0), (x1 - w * 0.0, cy - th * 0.45 + th * 1.05 * k / 9.0)], A, c) for k in range(1, 9)]
    cv.mul(lines(ls, mw(0.005, 0.0025)) * stack, 0.35)
    top = P([(x0 - w * 0.01, cy - th * 1.35), (x1 + w * 0.0, cy - th * 1.35), (x1 + w * 0.02, cy - th * 0.45), (x0 + w * 0.0, cy - th * 0.45)])
    shp(cv, top, vgrad('#9a4a22', '#4a1c0a', cy - th * 1.4, cy - th * 0.4), bv=0.016, gloss=0.35, sh=0.3, ol=0.6)
    cm = Z()
    for k in range(9):
        u = x0 + w * (0.12 + 0.76 * k / 8.0)
        p = rp([(u, cy - th * 0.9)], A, c)[0]
        cm = union(cm, rot(regpoly(p[0], p[1], th * 0.28, 4, 0.0), -A, p[0], p[1]))
    det(cv, cm * top, '#d89a4a', bv=0.006, gloss=0.4, ol=0.35)
    cv.mul(lines([rp([(x0 + w * 0.04, cy - th * 1.22), (x1 - w * 0.03, cy - th * 1.22)], A, c), rp([(x0 + w * 0.04, cy - th * 0.58), (x1 - w * 0.03, cy - th * 0.58)], A, c)],
                 mw(0.006, 0.003)) * top, 0.4)
    cord = []
    for u in (0.3, 0.7):
        xx = x0 + w * u
        cord.append(rp([(xx, cy - th * 1.4), (xx + w * 0.01, cy + th * 1.2)], A, c))
    knot = rp([(x0 + w * 0.7, cy - th * 0.9)], A, c)[0]
    cord.append([knot, (knot[0] + w * 0.08, knot[1] + th * 1.6), (knot[0] + w * 0.12, knot[1] + th * 2.6)])
    cord.append([knot, (knot[0] + w * 0.15, knot[1] + th * 1.2), (knot[0] + w * 0.22, knot[1] + th * 2.0)])
    shp(cv, lines(cord, mw(0.016, 0.007)), '#f0a020', bv=0.004, gloss=0.4, sh=0.3, ol=0.55)
    shp(cv, ell(knot[0], knot[1], mw(0.022, 0.01)), '#f8b030', bv=0.008, gloss=0.5, sh=0.2)
    shp(cv, ells([(knot[0] + w * 0.12, knot[1] + th * 2.65, mw(0.02, 0.009), mw(0.026, 0.012)), (knot[0] + w * 0.22, knot[1] + th * 2.05, mw(0.02, 0.009), mw(0.026, 0.012))]),
        '#c8282a', bv=0.006, gloss=0.6, sh=0.2)
    # one loose leaf on the board
    lf = P([(x0 + w * 0.08, cy - th * 1.75), (x1 - w * 0.06, cy - th * 1.6), (x1 - w * 0.06, cy - th * 1.3), (x0 + w * 0.08, cy - th * 1.45)])
    shp(cv, lf, '#f2dc9c', bv=0.006, gloss=0.2, sh=0.4, ol=0.55)
    tl = [rp([(x0 + w * 0.14, cy - th * (1.66 - 0.1 * k) + 0.0), (x1 - w * 0.12, cy - th * (1.52 - 0.1 * k))], A, c) for k in range(3)]
    cv.over('#3a2410', lines(tl, mw(0.006, 0.003)) * lf * 0.7)


@wonder
def hz_arthashastra():
    cv = Canvas(81109)
    if ICON:
        cv.fill(rgrad(0.58, 0.40, 0.9, '#d08a3a', '#3a1406'))
        n = noise(cv.rng, 6, 3)
        cv.img = clip01(cv.img * (0.9 + 0.2 * n[..., None]))
        cloth = poly([(0.0, 0.66), (0.3, 0.60), (0.7, 0.62), (1.0, 0.58), (1.0, 1.0), (0.0, 1.0)])
        shp(cv, cloth, vgrad('#2e6a3a', '#0c2412', 0.58, 1.0), bv=0.02, gloss=0.2, sh=0.4)
        cv.over('#e8a830', cloth * band(0.86, 0.89) * 0.8)
        _palm_leaf_bundle(cv, 0.52, 0.60, 0.80, A=-7)
        halo(cv, 0.75, 0.25, 0.5, '#ffd890', 0.25)
        return fin(cv, 'gold', 'gold')
    # the royal hall: the minister reads to the king
    cv.fill(vgrad('#2a160a', '#6a4424', 0.0, 0.72))
    wall = rect(XMIN - 0.1, 0.08, XMAX + 0.1, 0.70)
    cv.over(vgrad('#8a5a32', '#5a3a1e', 0.08, 0.70), wall)
    cv.mul(bricks(0.0, 0.08, 0.16, 0.08, 0.003) * wall, 0.15)
    for x in (-0.06, 0.5, 1.06):
        cv.over('#24140a', union(rect(x - 0.08, 0.28, x + 0.08, 0.62), ell(x, 0.28, 0.08, 0.10)) * 0.8)
    hang = Z()
    for (a, b) in ((XMIN - 0.1, -0.16), (0.12, 0.30), (0.70, 0.88), (1.16, XMAX + 0.1)):
        hang = union(hang, poly([(a, 0.08), (b, 0.08), (b - 0.01, 0.56), ((a + b) / 2, 0.60), (a + 0.01, 0.56)]))
    shp(cv, hang, vgrad('#2f6a3a', '#0e2a14', 0.08, 0.6), bv=0.015, gloss=0.15, sh=0.4)
    cv.over('#e0a02a', hang * band(0.08, 0.11))
    floor = rect(XMIN - 0.1, 0.70, XMAX + 0.1, 1.05)
    cv.over(vgrad('#a87a4a', '#4a2a14', 0.70, 1.0), floor)
    cv.mul(lines([((XMIN, 0.70 + 0.3 * k / 6.0 + 0.002), (XMAX, 0.70 + 0.3 * k / 6.0)) for k in range(1, 7)], 0.002) * floor, 0.25)
    for x in (-0.20, 0.06, 0.94, 1.20):
        shp(cv, rect(x - 0.035, 0.12, x + 0.035, 0.74), hgrad('#f0c890', '#8a5a30', x - 0.035, x + 0.035), bv=0.012, gloss=0.4, sh=0.45, grad=0)
        shp(cv, union(ell(x, 0.12, 0.07, 0.04), rect(x - 0.06, 0.06, x + 0.06, 0.11)), '#e0b47a', bv=0.01, gloss=0.4, sh=0.3)
        shp(cv, rect(x - 0.055, 0.72, x + 0.055, 0.76), '#c8986a', bv=0.006, sh=0.3)
    for x in (0.17, 0.82):
        shp(cv, union(rect(x - 0.006, 0.42, x + 0.006, 0.76), ell(x, 0.76, 0.03, 0.01), ell(x, 0.42, 0.035, 0.012)), '#c8963a', bv=0.004, gloss=0.6, sh=0.3)
        flame2(cv, x, 0.41, 0.06, glow=1.4)
        halo(cv, x, 0.40, 0.45, '#ffb050', 0.3)
    # the king on his cushioned seat, under a fringed canopy
    shp(cv, rect(0.18, 0.60, 0.46, 0.74), vgrad('#c89a5a', '#7a5228', 0.6, 0.74), bv=0.01, gloss=0.2, sh=0.45)
    cv.mul(rects([(0.20 + 0.05 * k, 0.62, 0.22 + 0.05 * k, 0.72) for k in range(5)]), 0.15)
    shp(cv, rrect(0.20, 0.53, 0.44, 0.61, 0.03), '#b0302a', bv=0.02, gloss=0.3, sh=0.3)
    shp(cv, rrect(0.21, 0.42, 0.27, 0.60, 0.03), '#2a6a3a', bv=0.02, gloss=0.3, sh=0.3)
    hand, (hx, hy), hr = seated(cv, 0.31, 0.56, 0.30, d=1, coat='#e8a830', robe='#e8a830', skin='#a8744c', hair='#1a1008', beard='#1a1008', hand=(0.37, 0.48))
    hat(cv, hx, hy, hr, 'turban', '#f4ecd8')
    shp(cv, line([(0.22, 0.08), (0.22, 0.36)], 0.008), '#c8963a', bv=0.003, sh=0.2)
    can = poly([(0.14, 0.30), (0.46, 0.30), (0.42, 0.24), (0.18, 0.24)])
    shp(cv, can, '#b02a24', bv=0.012, gloss=0.3, sh=0.4)
    cv.over('#f0c040', rects([(0.14 + 0.32 * k / 16.0, 0.30, 0.14 + 0.32 * k / 16.0 + 0.008, 0.33) for k in range(17)]) * 0.9)
    # the minister reading from the palm-leaf pages
    hand, (hx, hy), hr = person(cv, 0.63, 0.80, 0.36, d=-1, coat='#f2eee4', robe='#f2eee4', skin='#a8744c', hair='#1a1008', beard='#3a2a1c', arm=(60, 75), arm2=(50, 70))
    lf = rot(rect(hand[0] - 0.09, hand[1] - 0.012, hand[0] + 0.02, hand[1] + 0.006), 8, hand[0], hand[1])
    shp(cv, lf, '#f0d68a', bv=0.004, gloss=0.3, sh=0.3, ol=0.6)
    # a scribe at a low desk
    shp(cv, rect(0.48, 0.78, 0.58, 0.81), '#6a4020', bv=0.004, sh=0.3)
    seated(cv, 0.53, 0.86, 0.22, d=-1, coat='#d8c8a0', robe='#d8c8a0', skin='#a8744c', hair='#1a1008', lean=0.4, hand=(0.49, 0.78))
    if WIDE:
        # the spies in disguise wait in the shadows at the edge of the hall
        for (x, c, extra) in ((1.02, '#c87a2a', 'staff'), (1.10, '#3a6a8a', 'bundle'), (1.18, '#f0ece0', 'leaf')):
            hand, (hx, hy), hr = person(cv, x, 0.84, 0.30, d=-1, coat=c, robe=c, skin='#a8744c', hair='#2a1a10',
                                       beard='#5a4a3a' if extra == 'staff' else None, arm=(20, 40))
            if extra == 'staff':
                shp(cv, line([(x - 0.045, 0.86), (x - 0.06, 0.52)], 0.008), '#7a5a30', bv=0.003, sh=0.2)
            elif extra == 'bundle':
                hat(cv, hx, hy, hr, 'turban', '#d8a83a')
                shp(cv, ell(x + 0.03, 0.62, 0.035, 0.03), '#9a7a4a', bv=0.008, sh=0.3)
            else:
                shp(cv, rect(x - 0.06, 0.60, x - 0.02, 0.61), '#f0d68a', bv=0.003, sh=0.2)
        cv.mul(clip01((XN - 0.96) / 0.12) * (YN < 0.9), 0.45)
        person(cv, -0.10, 0.84, 0.32, d=1, coat='#8a2a20', robe='#8a2a20', skin='#a8744c', hair='#1a1008', arm=(10, 10))
        shp(cv, line([(-0.06, 0.86), (-0.06, 0.40)], 0.008), '#5a4a3a', bv=0.003, sh=0.2)
        shp(cv, poly([(-0.075, 0.41), (-0.06, 0.35), (-0.045, 0.41)]), '#c8ccd4', bv=0.004, sh=0.2)
    halo(cv, 0.45, 0.45, 0.8, '#ffc070', 0.15)
    return fin(cv, 'gold', 'gold')


@reg
def hz_cipher_secretariat():
    cv = Canvas(81110)
    cv.fill(vgrad('#9a3222', '#4e140c', 0.0, 0.52))
    dm = Z()
    pts = []
    for j in range(5):
        for i in range(7):
            pts.append((0.0 + i * 0.16 + (0.08 if j % 2 else 0.0), 0.05 + j * 0.11))
    dm = polys([[(x, y - 0.035), (x + 0.025, y), (x, y + 0.035), (x - 0.025, y)] for (x, y) in pts])
    cv.add('#ff9a6a', dm * band(-0.1, 0.5) * 0.12)
    desk = rect(XMIN - 0.1, 0.48, XMAX + 0.1, 1.05)
    g = grain_h(cv)
    cv.over(clip01(vgrad('#6a3a1c', '#2a1408', 0.48, 1.0) * (0.75 + 0.45 * g[..., None])), desk)
    cv.over('#8a5428', band(0.48, 0.50) * 0.9)
    # the opened letter
    c = (0.26, 0.72)
    let = poly(rp([(0.07, 0.56), (0.45, 0.55), (0.47, 0.93), (0.08, 0.94)], -6, c))
    shp(cv, let, vgrad('#f8eedc', '#d8c8a8', 0.55, 0.94), bv=0.01, gloss=0.08, sh=0.5, ol=0.55)
    cv.mul(lines([rp([(0.075, 0.745), (0.465, 0.74)], -6, c)], mw(0.008, 0.004)) * let, 0.3)
    tl = [rp([(0.11, 0.60 + 0.032 * k), (0.42 - (0.1 if k % 5 == 4 else 0), 0.60 + 0.032 * k)], -6, c) for k in range(10)]
    cv.over('#4a2a18', lines(tl, mw(0.007, 0.0035)) * let * 0.6)
    sx, sy = rp([(0.27, 0.565)], -6, c)[0]
    shp(cv, union(ell(sx - 0.03, sy, 0.03, 0.025), ell(sx + 0.035, sy + 0.005, 0.026, 0.022)), '#b8201a', bv=0.012, gloss=0.6, sh=0.3)
    # the cipher wheel
    wx, wy, rx, ry = 0.66, 0.70, 0.26, 0.19
    shp(cv, ell(wx, wy + 0.012, rx, ry), '#6a4a1a', bv=0.01, sh=0.55, ol=0.6)
    outer = ell(wx, wy, rx, ry)
    shp(cv, outer, hgrad('#ffe28a', '#9a6a1a', wx - rx, wx + rx), bv=0.018, gloss=0.6, sh=0, ol=0.6)
    inner = ell(wx, wy, rx * 0.66, ry * 0.66)
    shp(cv, inner, rgrad(wx - 0.05, wy - 0.04, rx, '#fbf2dc', '#c8b48a'), bv=0.012, gloss=0.2, sh=0.35, ol=0.6)
    sp = []
    dots_o, dots_i = [], []
    for k in range(24):
        a = 2 * math.pi * k / 24
        ca, sa = math.cos(a), math.sin(a)
        sp.append(((wx + rx * 0.66 * ca, wy + ry * 0.66 * sa), (wx + rx * 0.97 * ca, wy + ry * 0.97 * sa)))
        sp.append(((wx + rx * 0.22 * ca, wy + ry * 0.22 * sa), (wx + rx * 0.64 * ca, wy + ry * 0.64 * sa)))
        b = a + math.pi / 24
        dots_o.append((wx + rx * 0.82 * math.cos(b), wy + ry * 0.82 * math.sin(b), mw(0.011, 0.006), mw(0.009, 0.005)))
        dots_i.append((wx + rx * 0.45 * math.cos(b + 0.2), wy + ry * 0.45 * math.sin(b + 0.2), mw(0.009, 0.005), mw(0.007, 0.004)))
    cv.mul(lines(sp, mw(0.006, 0.003)) * outer, 0.45)
    cv.over('#5a3a14', ells(dots_o) * 0.8)
    cv.over('#7a1e14', ells(dots_i) * 0.8)
    shp(cv, ell(wx, wy, 0.03, 0.022), '#c89a3a', bv=0.012, gloss=0.8, sh=0.3)
    dividers(cv, (0.20, 0.58), 62, 0.36, 9, '#e8c060')
    return fin(cv, 'bronze')


def _candle(cv, x, base, h, w=0.03, col='#f2e8cc', holder='#c8963a', glow=1.0):
    shp(cv, union(ell(x, base, w * 2.0, w * 0.6), rect(x - w * 0.5, base - w * 0.8, x + w * 0.5, base)), holder, bv=0.008, gloss=0.6, sh=0.35)
    shp(cv, rect(x - w / 2, base - h, x + w / 2, base - w * 0.5), hgrad(lighten(col, 0.2), darken(col, 0.25), x - w / 2, x + w / 2), bv=w * 0.3, gloss=0.3, sh=0.3, grad=0)
    flame2(cv, x, base - h + 0.004, h * 0.45 if h < 0.2 else 0.08, glow=glow)


@wonder
def hz_black_chamber():
    cv = Canvas(81111)
    if ICON:
        cv.fill(rgrad(0.68, 0.30, 0.9, '#2a4a30', '#050a06'))
        cv.mul(rects([(0.02, 0.06, 0.98, 0.075), (0.02, 0.40, 0.98, 0.415)]), 0.3)
        desk = rect(-0.1, 0.56, 1.1, 1.05)
        cv.over(vgrad('#3a2414', '#140a04', 0.56, 1.0), desk)
        halo(cv, 0.72, 0.24, 0.7, '#ffb050', 0.45)
        _candle(cv, 0.72, 0.56, 0.30, w=0.06)
        c = (0.38, 0.72)
        let = poly(rp([(0.08, 0.54), (0.66, 0.53), (0.68, 0.90), (0.09, 0.92)], -4, c))
        shp(cv, let, vgrad('#f8ecd2', '#c8b48e', 0.53, 0.92), bv=0.012, gloss=0.08, sh=0.5, ol=0.55)
        cv.mul(lines([rp([(0.09, 0.72), (0.67, 0.71)], -4, c), rp([(0.38, 0.54), (0.38, 0.91)], -4, c)], mw(0.008, 0.004)) * let, 0.28)
        cv.mul(blur(ell(0.39, 0.72, 0.10, 0.06), 0.015), 0.45)
        seal = rot(ell(0.37, 0.69, 0.095, 0.075), 12, 0.37, 0.69)
        shp(cv, seal, rgrad(0.34, 0.66, 0.12, '#f0544a', '#7a0c08'), bv=0.035, gloss=0.65, sh=0.3, ol=0.6)
        det(cv, rot(ring(0.37, 0.69, 0.05, 0.04, 0.012), 12, 0.37, 0.69), '#7a0c0a', depth=-1.2)
        blade = poly([(0.40, 0.725), (0.80, 0.80), (0.80, 0.83), (0.42, 0.745)])
        shp(cv, blade, hgrad('#ff7a2a', '#d8dee6', 0.40, 0.62), bv=0.006, gloss=0.8, sh=0.3, ol=0.6)
        cv.glow(blade * clip01((0.56 - XN) / 0.14), '#ff6a20', 0.02, 0.8)
        shp(cv, rrect(0.78, 0.78, 0.96, 0.85, 0.02), vgrad('#6a3a1c', '#2a1406', 0.78, 0.85), bv=0.012, gloss=0.4, sh=0.4)
        return fin(cv, 'silver', 'silver')
    # the windowless room of the cabinet noir
    cv.fill(vgrad('#163020', '#0a160e', 0.0, 0.62))
    for x in np.arange(-0.25, 1.30, 0.19):
        cv.over('#b89040', rect(x + 0.02, 0.10, x + 0.17, 0.11) * 0.5)
        cv.over('#b89040', rect(x + 0.02, 0.50, x + 0.17, 0.51) * 0.5)
        cv.over('#b89040', rect(x + 0.02, 0.10, x + 0.03, 0.51) * 0.5)
        cv.over('#b89040', rect(x + 0.16, 0.10, x + 0.17, 0.51) * 0.5)
    cv.over('#0c1a10', band(0.56, 0.62))
    cv.over(vgrad('#3a2414', '#120804', 0.62, 1.0), band(0.62, 1.1))
    # clerks behind the long table
    specs = ((0.20, '#3a3a5a', 'seal'), (0.48, '#4a2a2a', 'copy'), (0.76, '#2a3a4a', 'grid'))
    hands = {}
    for (x, c, job) in specs:
        h, (hx, hy), hr = person(cv, x, 0.86, 0.42, d=1 if job == 'seal' else -1, coat=c, skin='#e0b08a', hair=None, wig=True, arm=(80, 60), arm2=(70, 40), lean=0.3)
        hands[job] = h
    table = rect(-0.30, 0.64, 1.30, 0.665)
    shp(cv, table, '#6a4024', bv=0.008, gloss=0.4, sh=0.4)
    cv.over(vgrad('#4a2a14', '#1e1006', 0.665, 0.92), rect(-0.30, 0.665, 1.30, 0.92))
    cv.over('#7a5030', rects([(x, 0.70, x + 0.006, 0.90) for x in np.arange(-0.25, 1.3, 0.25)]) * 0.5)
    papers = []
    rng = cv.rng
    for i in range(14):
        x = -0.2 + i * 0.11 + rng.uniform(-0.02, 0.02)
        papers.append(rp([(x - 0.04, 0.635), (x + 0.04, 0.632), (x + 0.045, 0.655), (x - 0.04, 0.658)], rng.uniform(-8, 8), (x, 0.645)))
    shp(cv, polys(papers), '#ece2c8', bv=0.003, gloss=0.1, sh=0.2, ol=0.4)
    # the seal being softened over a candle (left clerk)
    _candle(cv, 0.29, 0.645, 0.08, w=0.016)
    shp(cv, rot(rect(0.25, 0.53, 0.33, 0.56), -10, 0.29, 0.545), '#f0e6cc', bv=0.003, sh=0.2, ol=0.5)
    shp(cv, ell(0.29, 0.565, 0.012, 0.009), '#c0201a', bv=0.004, gloss=0.6, sh=0)
    # copying at speed (centre)
    shp(cv, line([(0.43, 0.63), (0.45, 0.58)], 0.004), '#f0f0f0', bv=0.002, sh=0.1)
    # the grid of cipher letters (right)
    gm = rect(0.66, 0.628, 0.86, 0.66)
    shp(cv, gm, '#f2e8d0', bv=0.003, sh=0.2, ol=0.5)
    cv.mul(lines([((0.66 + 0.02 * k, 0.628), (0.66 + 0.02 * k, 0.66)) for k in range(1, 10)] + [((0.66, 0.638), (0.86, 0.638)), ((0.66, 0.648), (0.86, 0.648))], 0.0015) * gm, 0.6)
    for x in (0.08, 0.60, 0.98):
        for dx in (-0.025, 0.0, 0.025):
            _candle(cv, x + dx, 0.645, 0.10 if dx == 0 else 0.08, w=0.012)
        halo(cv, x, 0.53, 0.45, '#ffb050', 0.35)
    if WIDE:
        # the messenger at the door with his leather post bag
        cv.over('#05080a', rect(1.03, 0.20, 1.19, 0.86))
        cv.over(vgrad('#ffd890', '#a87030', 0.2, 0.86), rect(1.05, 0.22, 1.17, 0.86) * 0.35)
        shp(cv, union(rect(1.01, 0.18, 1.03, 0.86), rect(1.19, 0.18, 1.21, 0.86), rect(1.01, 0.17, 1.21, 0.20)), '#5a4020', bv=0.006, sh=0.3)
        h, (hx, hy), hr = person(cv, 1.11, 0.86, 0.40, d=-1, coat='#5a2a1a', skin='#d8a07a', hair='#3a2a1c', hat='tricorn', hatc='#1a1a1a', arm=(10, 20))
        shp(cv, rrect(1.11, 0.58, 1.17, 0.66, 0.01), '#7a4a22', bv=0.008, gloss=0.4, sh=0.3)
        shp(cv, line([(1.08, 0.46), (1.15, 0.58)], 0.006), '#4a2a14', bv=0.002, sh=0.1)
        sh_ = Z()
        for i in range(4):
            sh_ = union(sh_, rect(-0.24, 0.16 + i * 0.11, -0.04, 0.17 + i * 0.11))
        shp(cv, sh_, '#5a3a1c', bv=0.004, sh=0.3)
        bund = ells([(-0.22 + 0.04 * k + 0.005 * (i % 2), 0.145 + i * 0.11, 0.018, 0.013) for i in range(4) for k in range(5)])
        shp(cv, bund, '#e8dcc0', bv=0.004, sh=0.15, gloss=0.1)
    return fin(cv, 'silver', 'silver')


@reg
def hz_special_branch_office():
    cv = Canvas(81112)
    cv.fill(vgrad('#1a1a24', '#3a3440', 0.0, 0.8))
    wallm = rect(-0.1, 0.0, 1.1, 0.82)
    cv.over(vgrad('#6a3024', '#2a120c', 0.0, 0.82), wallm)
    cv.mul(bricks(0.0, 0.0, 0.10, 0.045, 0.004) * wallm, 0.35)
    cv.over('#1a1012', rect(0.06, 0.20, 0.20, 0.50) * 0.85)
    ground(cv, 0.82, '#3a3a40', '#121216', rough=0.15)
    halo(cv, 0.76, 0.24, 0.75, '#ffd070', 0.55)
    cv.add('#ffd070', ell(0.74, 0.90, 0.22, 0.04, soft=8) * 0.35)
    shp(cv, union(rect(0.755, 0.30, 0.775, 0.93), rect(0.735, 0.90, 0.795, 0.95), rect(0.70, 0.30, 0.83, 0.315)), '#1e2a22', bv=0.006, gloss=0.4, sh=0.35)
    lam = poly([(0.71, 0.17), (0.81, 0.17), (0.80, 0.29), (0.72, 0.29)])
    shp(cv, lam, '#ffe08a', bv=0.01, gloss=0.6, sh=0.2)
    cv.glow(lam, '#ffd070', 0.05, 0.9)
    cv.over('#1e2a22', rects([(0.758, 0.17, 0.772, 0.29), (0.70, 0.29, 0.82, 0.305)]))
    shp(cv, poly([(0.70, 0.17), (0.82, 0.17), (0.76, 0.11)]), '#1e2a22', bv=0.006, sh=0.2)
    fog = noise(cv.rng, 3, 3)
    cv.over('#8a8890', clip01(fog - 0.45) * 0.35)
    # the detective, seen from behind
    coat = poly([(0.30, 0.42), (0.36, 0.38), (0.50, 0.38), (0.56, 0.42), (0.60, 0.86), (0.26, 0.86)])
    shp(cv, coat, vgrad('#4a4a52', '#16161a', 0.38, 0.86), bv=0.03, gloss=0.2, sh=0.5, ol=0.65)
    cv.mul(lines([((0.43, 0.62), (0.43, 0.86))], mw(0.008, 0.004)) * coat, 0.5)
    shp(cv, rects([(0.33, 0.85, 0.40, 0.93), (0.46, 0.85, 0.53, 0.93)]), '#141418', bv=0.008, sh=0.3)
    shp(cv, rects([(0.32, 0.92, 0.41, 0.95), (0.45, 0.92, 0.54, 0.95)]), '#0a0a0a', bv=0.006, gloss=0.5, sh=0.2)
    shp(cv, rect(0.395, 0.33, 0.465, 0.39), '#5a3a2a', bv=0.006, sh=0)
    shp(cv, ell(0.43, 0.30, 0.055, 0.06), '#3a2618', bv=0.02, gloss=0.2, sh=0.2)
    hat(cv, 0.43, 0.29, 0.058, 'bowler', '#121214')
    cv.add('#ffd070', clip01(coat - shift(coat, -0.01, 0)) * 0.45)
    paper = rot(rect(0.235, 0.50, 0.30, 0.66), -12, 0.27, 0.58)
    shp(cv, paper, '#ecebe2', bv=0.006, gloss=0.1, sh=0.3, ol=0.6)
    cv.mul(rot(rects([(0.245, 0.53 + 0.02 * k, 0.29, 0.538 + 0.02 * k) for k in range(6)]), -12, 0.27, 0.58) * paper, 0.35)
    shp(cv, line([(0.31, 0.43), (0.28, 0.56), (0.31, 0.64)], mw(0.05, 0.03)), '#2c2c32', bv=0.012, gloss=0.2, sh=0.3)
    return fin(cv, 'steel')


def fountain_pen(cv, p0, p1, w, body='#1e7a4a'):
    """Fountain pen from its cap end p0 to its nib p1; w = half-width."""
    x0, y0 = p0
    x1, y1 = p1
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy, ux
    F = lambda u, v: (x0 + ux * u + nx * v, y0 + uy * u + ny * v)
    bar = union(poly([F(w * 0.6, -w * 0.85), F(L * 0.70, -w), F(L * 0.74, -w * 0.82), F(L * 0.74, w * 0.82), F(L * 0.70, w), F(w * 0.6, w * 0.85)]),
                ell(F(w * 0.6, 0)[0], F(w * 0.6, 0)[1], w * 0.85))
    n = noise(np.random.default_rng(7), 30, 2)
    col = full3(body) * (0.75 + 0.5 * n[..., None])
    shp(cv, bar, clip01(col), bv=w * 0.7, depth=1.4, gloss=0.7, sh=0.5, ol=0.65)
    det(cv, poly([F(L * 0.33, -w * 1.02), F(L * 0.36, -w * 1.02), F(L * 0.36, w * 1.02), F(L * 0.33, w * 1.02)]), '#f0c860', bv=0.004, gloss=0.8, ol=0.4)
    det(cv, line([F(w * 0.8, -w * 1.05), F(L * 0.30, -w * 1.05)], w * 0.32), '#f0c860', bv=0.004, gloss=0.8, ol=0.4)
    grip = poly([F(L * 0.74, -w * 0.78), F(L * 0.86, -w * 0.6), F(L * 0.86, w * 0.6), F(L * 0.74, w * 0.78)])
    shp(cv, grip, '#141414', bv=w * 0.4, gloss=0.6, sh=0.3, ol=0.6)
    nib = poly([F(L * 0.85, -w * 0.55), F(L, 0), F(L * 0.85, w * 0.55)])
    shp(cv, nib, hgrad('#fff0b0', '#b88a20', min(x0, x1), max(x0, x1)), bv=0.004, gloss=0.8, sh=0.3, ol=0.6)
    cv.over('#4a3008', line([F(L * 0.88, 0), F(L * 0.99, 0)], mw(0.006, 0.003)) * 0.8)


def flourish(cx, cy, s):
    """A looping signature stroke (no letter): a loop and a long underline swash."""
    pts = (bez((cx - s * 0.9, cy + s * 0.3), (cx - s * 0.6, cy - s * 1.1), (cx - s * 0.1, cy - s * 0.9), 10) +
           bez((cx - s * 0.1, cy - s * 0.9), (cx + s * 0.3, cy - s * 0.4), (cx - s * 0.5, cy + s * 0.5), 10) +
           bez((cx - s * 0.5, cy + s * 0.5), (cx + s * 0.6, cy + s * 0.2), (cx + s * 1.9, cy + s * 0.45), 12))
    return pts


@wonder
def hz_capstone_shadow():
    cv = Canvas(81113)
    if ICON:
        g = grain_h(cv, 0.05, 0.003)
        cv.fill(clip01(vgrad('#7a321a', '#2a0c04', 0.0, 1.0) * (0.72 + 0.45 * g[..., None])))
        halo(cv, 0.6, 0.3, 0.8, '#ffc890', 0.15)
        c = (0.48, 0.62)
        A = -6
        sheet = poly(rp([(0.13, 0.30), (0.81, 0.28), (0.84, 0.99), (0.15, 1.01)], A, c))
        shp(cv, sheet, vgrad('#fcfaf4', '#d8d4c8', 0.3, 1.0), bv=0.01, gloss=0.05, sh=0.55, ol=0.5)
        tl = [rp([(0.22, 0.37 + 0.045 * k), (0.72 - (0.2 if k == 4 else 0.0), 0.37 + 0.045 * k)], A, c) for k in range(5)]
        cv.over('#5a5a60', lines(tl, mw(0.010, 0.005)) * sheet * 0.55)
        sig = rp(flourish(0.40, 0.80, 0.075), A, c)
        m = line(sig, mw(0.024, 0.012))
        cv.over('#0e7a3a', m * sheet)
        cv.over('#0a5a28', m * sheet * 0.4)
        fountain_pen(cv, (0.92, 0.10), (0.585, 0.70), 0.05, '#1a7a46')
        return fin(cv, 'silver', 'silver')
    # Whitehall Court, 1909: the naval officer signs, the army captain studies the North Sea coast
    cv.fill(vgrad('#3a2616', '#1e1208', 0.0, 0.72))
    pan = lines([[(x + 0.02, 0.18), (x + 0.14, 0.18), (x + 0.14, 0.62), (x + 0.02, 0.62), (x + 0.02, 0.18)] for x in np.arange(-0.24, 1.26, 0.16)], 0.004)
    cv.add('#7a5030', pan * 0.4)
    cv.over('#2a1a0e', band(0.64, 0.72) * 0.6)
    cv.over(vgrad('#5a2418', '#2a0e08', 0.72, 1.0), band(0.72, 1.1))
    # the window on rainy rooftops
    wx0, wx1, wy0, wy1 = 0.02, 0.26, 0.10, 0.60
    win = rect(wx0, wy0, wx1, wy1)
    cv.over(vgrad('#8a9098', '#b8bcc0', wy0, wy1), win)
    roofs = polys([[(wx0, 0.50), (0.06, 0.42), (0.12, 0.44), (0.12, 0.38), (0.15, 0.38), (0.15, 0.45), (0.20, 0.40), (wx1, 0.46), (wx1, wy1), (wx0, wy1)]])
    cv.over('#5a6068', roofs * win)
    cv.over('#4a4e56', rects([(0.07, 0.34, 0.09, 0.42), (0.19, 0.33, 0.21, 0.41)]) * win)
    rain = lines([((x, y), (x - 0.02, y + 0.06)) for x in np.arange(0.03, 0.30, 0.025) for y in np.arange(0.10, 0.56, 0.09)], 0.0015)
    cv.add('#e0e6ee', rain * win * 0.5)
    shp(cv, sub(rect(wx0 - 0.015, wy0 - 0.015, wx1 + 0.015, wy1 + 0.015), win), '#e8e2d4', bv=0.006, gloss=0.2, sh=0.4)
    det(cv, rects([(0.137, wy0, 0.147, wy1), (wx0, 0.345, wx1, 0.355)]), '#e8e2d4', ol=0.4)
    # the wall map of the North Sea coast
    mx0, mx1, my0, my1 = 0.70, 1.02, 0.14, 0.50
    mp = rect(mx0, my0, mx1, my1)
    shp(cv, mp, '#7aa4c4', bv=0.004, gloss=0.1, sh=0.45, ol=0.6)
    land = polys([[(mx0, my0), (0.76, my0), (0.78, 0.24), (0.75, 0.33), (0.78, 0.42), (0.76, my1), (mx0, my1)],
                  [(0.90, my1), (0.92, 0.42), (0.95, 0.38), (0.94, 0.30), (0.97, 0.24), (0.96, my0), (mx1, my0), (mx1, my1)]])
    cv.over('#c8b888', land * mp)
    cv.mul(edge(land * mp, 0.004), 0.4)
    pins = [(0.80, 0.22, '#c02a20'), (0.84, 0.30, '#2a2a2a'), (0.82, 0.40, '#c02a20'), (0.88, 0.26, '#2a4a9a'), (0.93, 0.33, '#2a2a2a'), (0.86, 0.44, '#c02a20')]
    for (x, y, c) in pins:
        cv.over('#1a1a1a', line([(x, y), (x, y - 0.03)], 0.002))
        cv.over(c, poly([(x, y - 0.03), (x + 0.018, y - 0.024), (x, y - 0.018)]))
    shp(cv, sub(rect(mx0 - 0.01, my0 - 0.01, mx1 + 0.01, my1 + 0.01), mp), '#6a4020', bv=0.004, sh=0.3)
    # the army captain at the map
    h, (hx, hy), hr = person(cv, 0.83, 0.86, 0.46, d=1, coat='#7a7048', legs='#5a5236', skin='#e0b08a', hair='#4a3020', arm=(140, 160), arm2=(10, 20))
    hat(cv, hx, hy, hr, 'peaked', '#6a6040')
    shp(cv, line([(0.80, 0.50), (0.86, 0.62)], 0.006), '#5a3418', bv=0.002, sh=0)
    # the desk, the officer, the telephone
    h, (hx, hy), hr = seated(cv, 0.50, 0.76, 0.46, d=1, coat='#1a2440', legs='#141a30', skin='#e0b08a', hair='#6a6a6a', beard='#8a8a8a', lean=0.35,
                             hand=(0.56, 0.63))
    cv.over('#e0b040', rect(h[0] - 0.035, h[1] - 0.012, h[0] - 0.02, h[1] + 0.01) * 0.0)
    shp(cv, rect(0.28, 0.635, 0.76, 0.665), '#6a2a14', bv=0.008, gloss=0.45, sh=0.4)
    shp(cv, rect(0.30, 0.665, 0.74, 0.90), vgrad('#5a2210', '#2a0c04', 0.66, 0.9), bv=0.01, gloss=0.3, sh=0.4)
    det(cv, rects([(0.33, 0.70, 0.45, 0.76), (0.59, 0.70, 0.71, 0.76), (0.33, 0.79, 0.45, 0.86), (0.59, 0.79, 0.71, 0.86)]), '#4a1a0a', depth=-1, ol=0.3)
    det(cv, ells([(0.39, 0.73, 0.008, 0.006), (0.65, 0.73, 0.008, 0.006), (0.39, 0.825, 0.008, 0.006), (0.65, 0.825, 0.008, 0.006)]), '#e8c060', gloss=0.8)
    shp(cv, rot(rect(0.50, 0.615, 0.60, 0.635), 3, 0.55, 0.625), '#f4f2ea', bv=0.002, sh=0.2, ol=0.4)
    cv.over('#0e7a3a', line([(0.55, 0.625), (0.575, 0.62)], 0.003))
    shp(cv, line([(h[0], h[1]), (h[0] + 0.012, h[1] - 0.03)], 0.005), '#1a7a46', bv=0.002, sh=0.1)
    shp(cv, union(ell(0.68, 0.63, 0.03, 0.008), rect(0.676, 0.53, 0.684, 0.63), ell(0.68, 0.53, 0.016, 0.01)), '#1a1a1a', bv=0.004, gloss=0.6, sh=0.3)
    shp(cv, rrect(0.695, 0.55, 0.705, 0.59, 0.004), '#1a1a1a', bv=0.003, gloss=0.6, sh=0.2)
    shp(cv, union(rect(0.36, 0.56, 0.37, 0.63), ell(0.365, 0.63, 0.025, 0.007)), '#c8963a', bv=0.003, gloss=0.6, sh=0.2)
    shp(cv, poly([(0.335, 0.57), (0.395, 0.57), (0.385, 0.53), (0.345, 0.53)]), '#2a6a3a', bv=0.006, gloss=0.6, sh=0.2)
    halo(cv, 0.365, 0.60, 0.25, '#ffd890', 0.3)
    if WIDE:
        for x in (-0.22, -0.10):
            shp(cv, rect(x, 0.36, x + 0.11, 0.86), vgrad('#8a5a2a', '#4a2a10', 0.36, 0.86), bv=0.008, gloss=0.3, sh=0.4)
            det(cv, rects([(x + 0.01, 0.38 + 0.12 * k, x + 0.10, 0.48 + 0.12 * k) for k in range(4)]), '#6a4018', depth=-1, ol=0.3)
            det(cv, ells([(x + 0.055, 0.43 + 0.12 * k, 0.012, 0.006) for k in range(4)]), '#e8c060', gloss=0.8)
        shp(cv, rect(1.06, 0.12, 1.24, 0.86), '#4a2a14', bv=0.006, sh=0.4)
        rng = cv.rng
        for k in range(5):
            y = 0.16 + k * 0.14
            xs = 1.07
            while xs < 1.22:
                bw = 0.012 + 0.008 * rng.random()
                cv.over(['#6a1a14', '#1a3a5a', '#2a4a2a', '#5a4a2a'][int(rng.integers(0, 4))], rect(xs, y + 0.02 * rng.random(), xs + bw, y + 0.11))
                xs += bw + 0.003
    return fin(cv, 'silver', 'silver')


def old_car(cv, cx, base, s, col='#121214', lights=True):
    """1930s saloon car seen from the side, facing right."""
    body = union(rrect(cx - s * 0.5, base - s * 0.30, cx + s * 0.5, base - s * 0.1, s * 0.06),
                 rrect(cx - s * 0.32, base - s * 0.50, cx + s * 0.12, base - s * 0.26, s * 0.08),
                 ell(cx - s * 0.36, base - s * 0.14, s * 0.17, s * 0.12), ell(cx + s * 0.32, base - s * 0.14, s * 0.17, s * 0.12))
    shp(cv, body, col, bv=s * 0.06, gloss=0.5, sh=0.3, ol=0.6)
    cv.over('#8a9ab0', rrect(cx - s * 0.28, base - s * 0.46, cx + s * 0.08, base - s * 0.32, s * 0.03) * 0.6)
    for x in (cx - s * 0.33, cx + s * 0.33):
        shp(cv, ell(x, base - s * 0.08, s * 0.11), '#1a1a1a', bv=s * 0.04, gloss=0.4, sh=0.2)
        det(cv, ell(x, base - s * 0.08, s * 0.05), '#8a8e96', gloss=0.6)
    if lights:
        glowdot(cv, cx + s * 0.5, base - s * 0.26, s * 0.035, '#ffe8a0', 4.0, 0.9)


@reg
def hz_police_radio_room():
    cv = Canvas(81114)
    cv.fill(vgrad('#2c4c7e', '#142440', 0.0, 0.62))
    cv.mul(rects([(-0.1, 0.30, 1.1, 0.305)]), 0.3)
    # the window on the street, a patrol car under the lamp
    wx0, wx1, wy0, wy1 = 0.60, 0.94, 0.08, 0.52
    win = rect(wx0, wy0, wx1, wy1)
    cv.over(vgrad('#0e1a3a', '#4a4a6a', wy0, wy1), win)
    halo(cv, 0.86, 0.22, 0.25, '#ffb860', 0.5)
    cv.over('#2a2a34', rect(wx0, 0.44, wx1, wy1) * win)
    old_car(cv, 0.76, 0.47, 0.26)
    shp(cv, sub(rect(wx0 - 0.02, wy0 - 0.02, wx1 + 0.02, wy1 + 0.02), win), '#d8d0c0', bv=0.006, gloss=0.2, sh=0.4)
    det(cv, rects([(0.765, wy0, 0.775, wy1), (wx0, 0.29, wx1, 0.30)]), '#d8d0c0', ol=0.4)
    # the desk
    g = grain_h(cv)
    cv.over(clip01(vgrad('#7a4a24', '#3a1e0c', 0.60, 1.0) * (0.8 + 0.35 * g[..., None])), band(0.60, 1.1))
    cv.over('#9a6232', band(0.60, 0.62) * 0.8)
    # the radio set
    rad = rrect(0.08, 0.20, 0.56, 0.66, 0.05)
    shp(cv, rad, vgrad('#8a4a22', '#3a1a08', 0.2, 0.66), bv=0.04, gloss=0.55, sh=0.55, ol=0.65)
    dc = (0.24, 0.40)
    shp(cv, ell(dc[0], dc[1], 0.125), hgrad('#f0f0f0', '#7a7e86', 0.12, 0.36), bv=0.02, gloss=0.8, sh=0.3, ol=0.6)
    shp(cv, ell(dc[0], dc[1], 0.10), rgrad(dc[0] - 0.03, dc[1] - 0.03, 0.13, '#fff4d8', '#d8c08a'), bv=0.02, depth=-1, gloss=0.2, sh=0, ol=0.5)
    tk = [((dc[0] + 0.07 * math.cos(math.radians(a)), dc[1] + 0.07 * math.sin(math.radians(a))),
           (dc[0] + 0.09 * math.cos(math.radians(a)), dc[1] + 0.09 * math.sin(math.radians(a)))) for a in range(150, 391, 20)]
    cv.over('#3a2a14', lines(tk, mw(0.008, 0.004)) * 0.8)
    shp(cv, line([dc, (dc[0] + 0.075 * math.cos(math.radians(-50)), dc[1] + 0.075 * math.sin(math.radians(-50)))], mw(0.010, 0.005)), '#b8201a', bv=0.003, sh=0.2)
    det(cv, ell(dc[0], dc[1], 0.018), '#3a2a14', gloss=0.6)
    gr = rrect(0.39, 0.26, 0.52, 0.58, 0.02)
    det(cv, gr, '#2a1206', depth=-1, ol=0.4)
    cv.over('#c89a5a', rects([(0.40 + 0.02 * k, 0.28, 0.41 + 0.02 * k, 0.56) for k in range(6)]) * gr * 0.7)
    shp(cv, ells([(0.17, 0.585, 0.03, 0.03), (0.31, 0.585, 0.03, 0.03)]), rgrad(0.2, 0.57, 0.08, '#d0d4da', '#3a3e46'), bv=0.012, gloss=0.8, sh=0.35)
    # the desk microphone
    mx = 0.74
    shp(cv, ell(mx, 0.90, 0.10, 0.03), hgrad('#f0f4f8', '#5a606a', mx - 0.1, mx + 0.1), bv=0.012, gloss=0.8, sh=0.45)
    shp(cv, rect(mx - 0.008, 0.70, mx + 0.008, 0.90), hgrad('#f0f4f8', '#5a606a', mx - 0.01, mx + 0.01), bv=0.004, gloss=0.8, sh=0.3)
    shp(cv, ring(mx, 0.62, 0.085, 0.085, 0.018), hgrad('#ffffff', '#5a606a', mx - 0.1, mx + 0.1), bv=0.008, gloss=0.9, sh=0.45, ol=0.6)
    sp = lines([((mx + 0.07 * math.cos(math.radians(a)), 0.62 + 0.07 * math.sin(math.radians(a))),
                 (mx + 0.04 * math.cos(math.radians(a)), 0.62 + 0.04 * math.sin(math.radians(a)))) for a in (45, 135, 225, 315)], mw(0.005, 0.0025))
    cv.over('#d0d4da', sp)
    shp(cv, ell(mx, 0.62, 0.042), rgrad(mx - 0.012, 0.605, 0.05, '#e8ecf0', '#2a2e36'), bv=0.016, gloss=0.8, sh=0.3)
    cv.mul(rects([(mx - 0.03, 0.61 + 0.012 * k, mx + 0.03, 0.614 + 0.012 * k) for k in range(-1, 2)]) * ell(mx, 0.62, 0.04), 0.5)
    shp(cv, line(bez((mx + 0.02, 0.91), (0.86, 0.96), (0.96, 0.90), 12), mw(0.012, 0.006)), '#1a1a1a', bv=0.003, sh=0.3)
    return fin(cv, 'steel')


def galley(cv, cx, base, s, d=1, hull='#26324a', n=4, coat='#2a3a5c', lantern=True, cutlass=False):
    """A Georgian river-police rowing galley, side view, bow toward d; base = waterline."""
    bow = cx + d * s * 0.5
    st = cx - d * s * 0.5
    xs = [st + d * s * (0.34 + 0.13 * i) for i in range(n)]
    for i, x in enumerate(xs):
        lean = 0.02 * (1 if i % 2 else -1)
        tor = poly([(x - s * 0.036, base - s * 0.08), (x + s * 0.036, base - s * 0.08), (x + s * 0.03 - d * s * 0.03, base - s * 0.27), (x - s * 0.04 - d * s * 0.03, base - s * 0.27)])
        shp(cv, tor, coat, bv=s * 0.01, gloss=0.2, sh=0.25, ol=0.55)
        hx, hy = x - d * s * 0.035, base - s * 0.31
        det(cv, ell(hx, hy, s * 0.034), '#d8a07a', bv=s * 0.012, ol=0.5)
        det(cv, union(ell(hx, hy - s * 0.022, s * 0.04, s * 0.02), ell(hx, hy - s * 0.012, s * 0.055, s * 0.01)), '#1a1a20', ol=0.5)
    # the officer at the stern, in a cocked hat
    ox = st + d * s * 0.14
    tor = poly([(ox - s * 0.045, base - s * 0.10), (ox + s * 0.045, base - s * 0.10), (ox + s * 0.04, base - s * 0.33), (ox - s * 0.04, base - s * 0.33)])
    shp(cv, tor, '#1a2238', bv=s * 0.012, gloss=0.25, sh=0.25, ol=0.55)
    det(cv, rect(ox - s * 0.044, base - s * 0.33, ox + s * 0.044, base - s * 0.31), '#e8c060', ol=0.3)
    det(cv, ell(ox, base - s * 0.37, s * 0.036), '#d8a07a', bv=s * 0.012, ol=0.5)
    det(cv, ell(ox, base - s * 0.405, s * 0.075, s * 0.028) * (YN < base - s * 0.385), '#121218', gloss=0.4, ol=0.5)
    hm = poly([(st - d * s * 0.02, base - s * 0.13), (cx, base - s * 0.10), (bow + d * s * 0.06, base - s * 0.17), (bow - d * s * 0.03, base - s * 0.02),
               (cx, base + s * 0.012), (st + d * s * 0.03, base - s * 0.01)])
    shp(cv, hm, vgrad(lighten(hull, 0.18), darken(hull, 0.35), base - s * 0.17, base), bv=s * 0.03, gloss=0.35, sh=0.3, ol=0.6)
    det(cv, line([(st - d * s * 0.02, base - s * 0.125), (cx, base - s * 0.095), (bow + d * s * 0.06, base - s * 0.165)], s * 0.014), '#c8a050', gloss=0.5, ol=0.3)
    oars = [((x + d * s * 0.02, base - s * 0.17), (x - d * s * 0.20, base + s * 0.12)) for x in xs]
    shp(cv, lines(oars, max(0.003, s * 0.016)), '#c8a878', bv=0.003, gloss=0.3, sh=0.25, ol=0.5)
    cv.add('#ffffff', ells([(x - d * s * 0.20, base + s * 0.12, s * 0.05, s * 0.012) for x in xs], soft=2.0) * 0.5)
    if lantern:
        px = bow - d * s * 0.06
        shp(cv, line([(px, base - s * 0.14), (px, base - s * 0.38)], max(0.003, s * 0.012)), '#3a2a1a', bv=0.002, sh=0.2)
        lm = rect(px - s * 0.03, base - s * 0.44, px + s * 0.03, base - s * 0.37)
        cv.glow(lm, '#ffc860', s * 0.12, 0.9)
        shp(cv, lm, '#ffe090', bv=0.004, gloss=0.6, sh=0, ol=0.6)
        det(cv, rect(px - s * 0.036, base - s * 0.455, px + s * 0.036, base - s * 0.44), '#2a2a2a', ol=0.4)
        cv.add('#ffc860', ell(px, base + s * 0.06, s * 0.03, s * 0.10, soft=3.0) * 0.5)
    if cutlass:
        cv.add('#e8eef6', line([(ox + d * s * 0.03, base - s * 0.2), (ox + d * s * 0.09, base - s * 0.34)], max(0.002, s * 0.006)) * 0.8)


@wonder
def hz_thames_marine_police_office():
    cv = Canvas(81115)
    cv.fill(vgrad('#a898b8', '#f6caa8', 0.0, 0.56))
    halo(cv, 0.72, 0.50, 0.6, '#fff0d8', 0.45)
    mist = '#b8a8b8'
    rng = cv.rng
    if ICON:
        for (x, s) in ((0.16, 0.42), (0.80, 0.48), (0.50, 0.36)):
            tall_ship(cv, x, 0.57, s, mist, 0.75)
        water(cv, 0.56, '#9ab0aa', '#3a524c', k=0.3)
        cv.add('#ffe6d0', ell(0.72, 0.62, 0.14, 0.04, soft=6) * 0.35)
        galley(cv, 0.52, 0.80, 0.92, d=1)
        return fin(cv, 'gold', 'gold')
    # the river crowded with ships and barges
    for (x, s, a) in ((0.62, 0.40, 0.55), (0.92, 0.46, 0.6), (1.18, 0.40, 0.5), (0.40, 0.32, 0.45), (0.76, 0.30, 0.4)):
        tall_ship(cv, x, 0.57, s, mix(mist, '#7a6a80', 0.2), a)
    water(cv, 0.56, '#9ab0aa', '#3a524c', k=0.3)
    cv.add('#ffe6d0', ell(0.72, 0.62, 0.3, 0.05, soft=8) * 0.35)
    # the quay and the brick police office with its own river stairs
    quay = poly([(XMIN - 0.1, 0.58), (0.20, 0.58), (0.24, 0.70), (XMIN - 0.1, 0.70)])
    shp(cv, quay, vgrad('#8a7a6a', '#4a3e34', 0.58, 0.7), bv=0.006, sh=0.3)
    cv.mul(bricks(-0.3, 0.58, 0.05, 0.02, 0.002) * quay, 0.2)
    st = Z()
    for k in range(7):
        st = union(st, rect(0.10 + k * 0.018, 0.58 + k * 0.02, 0.20 + k * 0.012, 0.60 + k * 0.02))
    shp(cv, st, '#a8a098', bv=0.003, sh=0.25)
    ox0, ox1 = -0.20, 0.10
    office = rect(ox0, 0.30, ox1, 0.58)
    shp(cv, office, vgrad('#a4523a', '#6a2e1e', 0.3, 0.58), bv=0.006, gloss=0.1, sh=0.45)
    cv.mul(bricks(ox0, 0.30, 0.03, 0.012, 0.0015) * office, 0.25)
    shp(cv, poly([(ox0 - 0.01, 0.305), (ox1 + 0.01, 0.305), (ox1 - 0.03, 0.25), (ox0 + 0.03, 0.25)]), '#4a4a52', bv=0.006, sh=0.3)
    wm = rects([(ox0 + 0.025 + 0.07 * i, 0.34 + 0.10 * j, ox0 + 0.055 + 0.07 * i, 0.40 + 0.10 * j) for i in range(4) for j in range(2)])
    det(cv, wm, '#3a4450', ol=0.4)
    cv.add('#ffd890', rects([(ox0 + 0.025 + 0.07 * 2, 0.44, ox0 + 0.055 + 0.07 * 2, 0.50)]) * 0.6)
    det(cv, rect(ox1 - 0.06, 0.50, ox1 - 0.035, 0.58), '#2a1e18', ol=0.4)
    shp(cv, rect(0.10, 0.30, 0.11, 0.58), '#3a3030', bv=0.002, sh=0.2)
    # porters on the quay stop to watch
    for (x, c, sack) in ((-0.05, '#7a5a3a', True), (0.02, '#5a4a3a', False), (0.13, '#6a3a2a', True)):
        h, (hx, hy), hr = person(cv, x, 0.62, 0.15, d=1, coat=c, skin='#d8a07a', hair='#3a2a1c', arm=(20, 40))
        if sack:
            shp(cv, ell(hx - 0.01, hy + 0.025, 0.022, 0.016), '#d8c8a0', bv=0.005, sh=0.2)
    # the lighter, with the galley alongside
    lx0, lx1 = 0.58, 1.10
    shp(cv, poly([(lx0, 0.74), (lx1, 0.74), (lx1 - 0.03, 0.80), (lx0 + 0.03, 0.80)]), vgrad('#5a4434', '#2a1e16', 0.74, 0.8), bv=0.006, sh=0.3)
    cargo = ells([(lx0 + 0.06 + 0.06 * k, 0.725, 0.03, 0.022) for k in range(8)])
    shp(cv, cargo, '#8a6a42', bv=0.008, gloss=0.3, sh=0.25)
    shp(cv, rects([(lx0 + 0.09 + 0.12 * k, 0.69, lx0 + 0.15 + 0.12 * k, 0.72) for k in range(4)]), '#d8c8a0', bv=0.005, sh=0.2)
    person(cv, 0.98, 0.74, 0.17, d=-1, coat='#6a5a4a', skin='#d8a07a', hair='#3a2a1c', arm=(90, 100))
    galley(cv, 0.42, 0.88, 0.50, d=1, cutlass=True)
    if WIDE:
        for (x, s) in ((-0.12, 0.10), (1.20, 0.12)):
            shp(cv, poly([(x - s, 0.92), (x + s, 0.92), (x + s * 0.8, 0.96), (x - s * 0.8, 0.96)]), '#3a2e24', bv=0.004, sh=0.3)
    return fin(cv, 'gold', 'gold')


@reg
def hz_direction_finding_station():
    cv = Canvas(81116)
    sky(cv, '#5a7aa2', '#d0dae0', 0.74, clouds=0.35)
    cx, cy, r = 0.5, 0.44, 0.38
    rose = union(ring(cx, cy, r, r, 0.006), ring(cx, cy, r * 0.82, r * 0.82, 0.004))
    pts = []
    for k in range(8):
        a = math.radians(-90 + 45 * k)
        rr = r * (0.95 if k % 2 == 0 else 0.55)
        a1, a2 = a - math.radians(10 if k % 2 == 0 else 14), a + math.radians(10 if k % 2 == 0 else 14)
        pts.append([(cx, cy), (cx + r * 0.16 * math.cos(a1), cy + r * 0.16 * math.sin(a1)), (cx + rr * math.cos(a), cy + rr * math.sin(a)),
                    (cx + r * 0.16 * math.cos(a2), cy + r * 0.16 * math.sin(a2))])
    cv.over('#ffffff', rose * 0.35)
    cv.over('#ffffff', polys(pts[1:]) * 0.22)
    cv.over('#d8302a', polys(pts[:1]) * 0.5)
    ground(cv, 0.80, '#6a8a4a', '#3a5228')
    # the hut
    hx0, hx1 = 0.30, 0.72
    hutm = rect(hx0, 0.63, hx1, 0.88)
    g = grain_v(cv, 0.04, 0.002)
    shp(cv, hutm, clip01(vgrad('#9a8468', '#5a4632', 0.63, 0.88) * (0.8 + 0.35 * g[..., None])), bv=0.008, gloss=0.1, sh=0.45, ol=0.6, grad=0)
    cv.mul(rects([(hx0 + 0.035 * k, 0.63, hx0 + 0.035 * k + 0.004, 0.88) for k in range(1, 12)]) * hutm, 0.3)
    shp(cv, poly([(hx0 - 0.03, 0.645), (0.51, 0.54), (hx1 + 0.03, 0.645)]), vgrad('#3a3a3e', '#1a1a1c', 0.54, 0.65), bv=0.01, gloss=0.2, sh=0.4)
    det(cv, rect(0.36, 0.72, 0.43, 0.88), '#3a2a1a', depth=-1, ol=0.5)
    det(cv, rect(0.54, 0.69, 0.65, 0.77), '#ffe8a0', ol=0.5, gloss=0.4)
    det(cv, rects([(0.594, 0.69, 0.598, 0.77), (0.54, 0.728, 0.65, 0.732)]), '#5a4632', ol=0)
    # the mast with its stays
    cv.over('#5a5e66', lines([((0.51, 0.30), (0.20, 0.80)), ((0.51, 0.30), (0.82, 0.80))], mw(0.005, 0.002)) * 0.8)
    shp(cv, rect(0.502, 0.24, 0.518, 0.56), hgrad('#c8ccd4', '#5a606a', 0.50, 0.52), bv=0.004, gloss=0.6, sh=0.35)
    shp(cv, rect(0.49, 0.235, 0.53, 0.26), '#6a6e76', bv=0.006, gloss=0.5, sh=0.2)
    # the rotating loop aerial
    loop = ring(0.51, 0.155, 0.075, 0.105, mw(0.022, 0.012))
    shp(cv, loop, hgrad('#e8ecf0', '#5a606a', 0.43, 0.59), bv=0.008, gloss=0.7, sh=0.45, ol=0.6)
    shp(cv, rect(0.505, 0.05, 0.515, 0.26), '#8a8e96', bv=0.003, gloss=0.5, sh=0.2)
    cv.over('#d8302a', arc(0.51, 0.155, 0.13, 0.04, 200, 340, mw(0.008, 0.004)) * 0.8)
    return fin(cv, 'steel')


@wonder
def hz_room_40():
    cv = Canvas(81117)
    if ICON:
        g = grain_v(cv, 0.06, 0.002)
        cv.fill(clip01(vgrad('#5a3a22', '#24140a', 0.0, 1.0) * (0.75 + 0.4 * g[..., None])))
        cv.mul(rects([(0.0, 0.62, 1.0, 0.63)]), 0.4)
        # the pneumatic tube on the wall
        shp(cv, rect(0.12, 0.0, 0.17, 0.56), hgrad('#ffe08a', '#8a5a14', 0.12, 0.17), bv=0.014, gloss=0.7, sh=0.45, grad=0)
        shp(cv, rrect(0.09, 0.50, 0.20, 0.62, 0.02), hgrad('#f0d070', '#7a4a10', 0.09, 0.2), bv=0.02, gloss=0.6, sh=0.45)
        shp(cv, rrect(0.11, 0.66, 0.19, 0.74, 0.03), hgrad('#f0d070', '#7a4a10', 0.11, 0.19), bv=0.02, gloss=0.7, sh=0.45)
        # the door
        shp(cv, rect(0.27, 0.08, 0.83, 0.98), vgrad('#4a2c16', '#20120a', 0.08, 0.98), bv=0.02, gloss=0.3, sh=0.55, ol=0.65)
        door = rect(0.32, 0.13, 0.78, 0.98)
        shp(cv, door, clip01(vgrad('#7a4c28', '#3a2010', 0.13, 0.98) * (0.8 + 0.3 * g[..., None])), bv=0.012, gloss=0.3, sh=0, ol=0.6)
        gl = rect(0.37, 0.18, 0.73, 0.54)
        cv.over(vgrad('#fff4dc', '#e0d2b4', 0.18, 0.54), gl)
        sil = union(ell(0.47, 0.37, 0.035, 0.04), poly([(0.42, 0.54), (0.43, 0.43), (0.51, 0.43), (0.52, 0.54)]),
                    ell(0.62, 0.40, 0.03, 0.035), poly([(0.58, 0.54), (0.585, 0.45), (0.655, 0.45), (0.66, 0.54)]))
        cv.over('#8a7a68', blur(sil, 0.012) * gl * 0.55)
        cv.add('#ffffff', blur(ell(0.66, 0.24, 0.05), 0.02) * gl * 0.5)
        n = noise(cv.rng, 40, 2)
        cv.img = clip01(cv.img * (1 + (n[..., None] - 0.5) * 0.12 * gl[..., None]))
        cv.mul(edge(gl, 0.012), 0.5)
        det(cv, rects([(0.37, 0.60, 0.53, 0.92), (0.57, 0.60, 0.73, 0.92)]), '#6a4020', depth=-1, ol=0.45, bv=0.012)
        shp(cv, ell(0.74, 0.64, 0.025), rgrad(0.73, 0.63, 0.03, '#fff0a0', '#8a5a10'), bv=0.012, gloss=0.8, sh=0.4)
        shp(cv, rrect(0.735, 0.60, 0.755, 0.70, 0.008), '#c8963a', bv=0.006, gloss=0.7, sh=0.3)
        # an intercepted telegram slid under the door
        shp(cv, rot(rect(0.40, 0.925, 0.58, 0.975), 6, 0.49, 0.95), '#f0e8d0', bv=0.004, gloss=0.1, sh=0.4, ol=0.5)
        cv.mul(rot(rects([(0.42, 0.935, 0.56, 0.940), (0.42, 0.950, 0.52, 0.955)]), 6, 0.49, 0.95), 0.4)
        return fin(cv, 'gold', 'gold')
    # Room 40, 1917: the codebreakers at their long tables
    cv.fill(vgrad('#5a4a3a', '#3a2c20', 0.0, 0.66))
    wx0, wx1 = 0.36, 0.64
    win = rect(wx0, 0.08, wx1, 0.58)
    cv.over(vgrad('#a8b0b8', '#d0d4d4', 0.08, 0.58), win)
    fac = rect(wx0, 0.20, wx1, 0.58)
    cv.over('#9a9890', fac * win)
    cv.mul(rects([(wx0 + 0.035 * k, 0.24, wx0 + 0.035 * k + 0.012, 0.56) for k in range(9)]) * win, 0.35)
    cv.over('#7a7a74', rect(wx0, 0.18, wx1, 0.22) * win)
    shp(cv, sub(rect(wx0 - 0.02, 0.06, wx1 + 0.02, 0.60), win), '#e0d8c8', bv=0.006, sh=0.4)
    det(cv, rects([(0.495, 0.08, 0.505, 0.58), (wx0, 0.30, wx1, 0.31)]), '#e0d8c8', ol=0.4)
    # pneumatic tubes on the wall
    for x in (0.08, 0.13, 0.84, 0.89):
        shp(cv, rect(x - 0.012, 0.0, x + 0.012, 0.50), hgrad('#f0d080', '#8a5a14', x - 0.012, x + 0.012), bv=0.006, gloss=0.7, sh=0.35, grad=0)
    shp(cv, rrect(0.05, 0.46, 0.16, 0.54, 0.015), '#b8862a', bv=0.012, gloss=0.6, sh=0.4)
    shp(cv, rrect(0.81, 0.46, 0.92, 0.54, 0.015), '#b8862a', bv=0.012, gloss=0.6, sh=0.4)
    for x in (0.25, 0.75):
        shp(cv, line([(x, 0.0), (x, 0.16)], 0.004), '#2a2a2a', bv=0.002, sh=0.1)
        shp(cv, poly([(x - 0.05, 0.22), (x + 0.05, 0.22), (x + 0.025, 0.16), (x - 0.025, 0.16)]), '#2a6a3a', bv=0.008, gloss=0.6, sh=0.3)
        halo(cv, x, 0.24, 0.3, '#ffe0a0', 0.35)
    cv.over(vgrad('#4a3a2c', '#24180e', 0.66, 1.0), band(0.66, 1.1))
    rng = cv.rng
    # the men at the far table
    specs = [(-0.16, '#1a2440', 'peaked'), (-0.04, '#6a5a40', None), (0.10, '#1a2440', None), (0.22, '#7a6248', None),
             (0.78, '#5a4a36', None), (0.90, '#1a2440', None), (1.04, '#6a5a40', None), (1.16, '#1a2440', None)]
    for (x, c, h_) in specs:
        h, (hx, hy), hr = person(cv, x, 0.86, 0.36, d=1 if x < 0.5 else -1, coat=c, skin='#e0b08a', hair=['#3a2a1c', '#6a6a6a', '#8a5a3a'][int(rng.integers(0, 3))],
                                 arm=(80, 50), arm2=(70, 40), lean=0.3)
    shp(cv, rect(-0.30, 0.64, 1.30, 0.67), '#5a3a1e', bv=0.006, gloss=0.4, sh=0.4)
    cv.over(vgrad('#3a2414', '#1a0e06', 0.67, 0.78), rect(-0.30, 0.67, 1.30, 0.78))
    ps = []
    for i in range(26):
        x = -0.25 + i * 0.058 + rng.uniform(-0.01, 0.01)
        ps.append(rp([(x - 0.025, 0.630), (x + 0.025, 0.628), (x + 0.027, 0.648), (x - 0.024, 0.650)], rng.uniform(-14, 14), (x, 0.64)))
    shp(cv, polys(ps), '#f0e8d4', bv=0.003, gloss=0.1, sh=0.2, ol=0.4)
    books = rects([(0.30, 0.615, 0.36, 0.64), (0.62, 0.618, 0.69, 0.64)])
    shp(cv, books, '#6a1e18', bv=0.004, gloss=0.3, sh=0.2)
    # the man who has read the telegram, holding it up
    h, (hx, hy), hr = person(cv, 0.50, 0.92, 0.46, d=1, coat='#6a5440', legs='#4a3a2a', skin='#e0b08a', hair='#3a2a1c', arm=(160, 175), arm2=(30, 60))
    sheet = rot(rect(h[0] - 0.045, h[1] - 0.075, h[0] + 0.03, h[1] + 0.01), -8, h[0], h[1])
    shp(cv, sheet, '#fbf6ea', bv=0.004, gloss=0.1, sh=0.3, ol=0.55)
    cv.mul(rot(rects([(h[0] - 0.035, h[1] - 0.06 + 0.012 * k, h[0] + 0.02, h[1] - 0.056 + 0.012 * k) for k in range(5)]), -8, h[0], h[1]) * sheet, 0.4)
    det(cv, ell(h[0], h[1], 0.012), '#e0b08a', ol=0.4)
    h2, (hx2, hy2), hr2 = person(cv, 0.24, 0.96, 0.40, d=1, coat='#1a2440', legs='#141a30', skin='#e0b08a', hair='#4a3a2a', arm=(70, 90), arm2=(10, 20))
    hat(cv, hx2, hy2, hr2, 'peaked', '#141a30')
    shp(cv, rot(rect(h2[0] - 0.01, h2[1] - 0.03, h2[0] + 0.05, h2[1] + 0.005), -10, h2[0], h2[1]), '#f0e8d4', bv=0.003, sh=0.25, ol=0.5)
    person(cv, 0.78, 0.96, 0.40, d=-1, coat='#7a6248', legs='#4a3a2a', skin='#e0b08a', hair='#8a8a8a', arm=(40, 70), arm2=(10, 20))
    return fin(cv, 'gold', 'gold')


@reg
def hz_space_surveillance_radar():
    cv = Canvas(81118)
    sky(cv, '#2e64b0', '#d8e8f2', 0.76, clouds=0.25)
    ground(cv, 0.80, '#a8a478', '#5a5838')
    beam = poly([(0.40, 0.48), (0.10, 0.10), (0.16, 0.08), (0.46, 0.50)], soft=6)
    cv.add('#e8f4ff', beam * 0.35)
    glowdot(cv, 0.13, 0.09, mw(0.014, 0.006), '#ffffff', 3.0, 0.9)
    side = poly([(0.70, 0.86), (0.64, 0.26), (0.90, 0.40), (0.92, 0.86)])
    shp(cv, side, vgrad('#a8aaa8', '#6a6c6a', 0.26, 0.86), bv=0.01, gloss=0.1, sh=0.45, ol=0.6)
    cv.mul(rects([(0.70 + 0.04 * k, 0.40, 0.704 + 0.04 * k, 0.86) for k in range(6)]) * side, 0.2)
    face = poly([(0.06, 0.86), (0.70, 0.86), (0.64, 0.26), (0.14, 0.26)])
    shp(cv, face, vgrad('#e2e2dc', '#a8a8a0', 0.26, 0.86), bv=0.012, gloss=0.2, sh=0.45, ol=0.6)
    Q = [(0.14, 0.26), (0.64, 0.26), (0.70, 0.86), (0.06, 0.86)]
    arr = []
    for i in range(14):
        for j in range(12):
            u, v = (i + 0.5) / 14.0, (j + 0.5) / 12.0
            if (u - 0.5) ** 2 + ((v - 0.5) * 1.1) ** 2 < 0.2:
                x, y = qpt(Q, u, v)
                arr.append((x, y, mw(0.010, 0.0045), mw(0.010, 0.0045)))
    disc = poly([qpt(Q, 0.5 + 0.47 * math.cos(t), 0.5 + 0.43 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 40)])
    det(cv, disc, '#c8ccc8', depth=-1, ol=0.45, bv=0.012)
    cv.over('#ffffff', ells(arr) * 0.95)
    cv.mul(blur(shift(ells(arr), 0.004, 0.004), 0.003) * (1 - ells(arr)), 0.35)
    shp(cv, rect(0.04, 0.86, 0.94, 0.90), '#8a8a84', bv=0.006, sh=0.3)
    return fin(cv, 'steel')


@reg
def hz_habitat_approach_watch():
    cv = Canvas(81119)
    cv.fill(vgrad('#02030a', '#0a1430', 0.0, 1.0))
    starfield(cv, 160, 0.7, big=2)
    cv.add('#3a7ad8', ell(-0.1, 1.15, 0.6, 0.35, soft=20) * 0.5)
    cx, cy = 0.48, 0.38
    back = ring(cx, cy, 0.38, 0.085, mw(0.04, 0.02)) * (YN < cy)
    shp(cv, back, '#8a929e', bv=0.012, gloss=0.4, sh=0, ol=0.6)
    for a in (0, 180):
        cv.over('#9aa2ae', line([(cx, cy), (cx + 0.38 * math.cos(math.radians(a)), cy)], mw(0.012, 0.006)))
    shp(cv, line([(cx, cy - 0.06), (cx, cy + 0.06)], mw(0.014, 0.007)), '#9aa2ae', bv=0.004, sh=0)
    shp(cv, ell(cx, cy, 0.05, 0.045), rgrad(cx - 0.02, cy - 0.02, 0.06, '#ffffff', '#6a727e'), bv=0.02, gloss=0.7, sh=0.2)
    front = ring(cx, cy, 0.38, 0.085, mw(0.045, 0.022)) * (YN >= cy)
    shp(cv, front, vgrad('#f2f4f8', '#7a828e', cy, cy + 0.1), bv=0.014, gloss=0.6, sh=0.2, ol=0.6)
    cv.add('#ffd890', ells([(cx + 0.38 * math.cos(math.radians(a)), cy + 0.085 * math.sin(math.radians(a)), 0.006, 0.004) for a in range(20, 170, 25)]) * 0.9)
    # the approach corridor and the tracked craft
    path = bez((0.94, 0.95), (0.80, 0.62), (cx + 0.02, cy + 0.07), 18)
    dots = [(x, y, mw(0.010, 0.005) * (0.6 + 0.6 * i / 18.0), mw(0.010, 0.005) * (0.6 + 0.6 * i / 18.0)) for i, (x, y) in enumerate(path) if i % 2 == 0]
    dm = ells(dots)
    cv.glow(dm, '#ffb030', 0.02, 0.7)
    cv.over('#ffd080', dm)
    kx, ky = 0.73, 0.70
    craft = union(rrect(kx - 0.04, ky - 0.018, kx + 0.03, ky + 0.018, 0.012), poly([(kx - 0.04, ky - 0.012), (kx - 0.07, ky), (kx - 0.04, ky + 0.012)]))
    shp(cv, rot(craft, 35, kx, ky), '#e8ecf0', bv=0.01, gloss=0.6, sh=0, ol=0.6)
    cv.glow(ell(kx + 0.03, ky + 0.025, 0.015), '#7ad8ff', 0.02, 0.8)
    b = 0.085
    br = []
    for (sx, sy) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        x0, y0 = kx + sx * b, ky + sy * b
        br.append([(x0, y0 - sy * b * 0.45), (x0, y0), (x0 - sx * b * 0.45, y0)])
    bm = lines(br, mw(0.014, 0.006))
    cv.glow(bm, '#ffb030', 0.025, 0.9)
    cv.over('#ffe0a0', bm)
    return fin(cv, 'steel')


@wonder
def hz_space_fence():
    cv = Canvas(81120)
    hor = 0.62
    cv.fill(vgrad('#070a2a', '#4a2a6e', 0.0, hor * 0.85))
    cv.over(vgrad('#4a2a6e', '#e88a6a', hor * 0.7, hor), band(hor * 0.7, hor + 0.01))
    starfield(cv, 150, 0.8, mask=clip01((hor * 0.75 - YN) / 0.2), big=3)
    rng = cv.rng
    for k in range(int(10 * (XMAX - XMIN))):
        x, y = randx(rng), 0.05 + 0.35 * rng.random()
        a = math.radians(rng.uniform(-40, 40))
        L = mw(0.06, 0.03) + 0.03 * rng.random()
        cv.add('#ffffff', line([(x, y), (x + L * math.cos(a), y + L * math.sin(a))], mw(0.005, 0.002)) * 0.55)
    for k in range(int(25 * (XMAX - XMIN))):
        cv.add('#d8d0e0', ell(randx(rng), 0.05 + 0.4 * rng.random(), mw(0.004, 0.0018)) * 0.6)
    # the fan of beams
    bx, by = 0.50, 0.60
    for ang in (-56, -34, -14, 6, 26, 46):
        a = math.radians(-90 + ang)
        L = 0.9
        w = math.radians(3.5)
        m = poly([(bx, by), (bx + L * math.cos(a - w), by + L * math.sin(a - w)), (bx + L * math.cos(a + w), by + L * math.sin(a + w))], soft=4)
        cv.add('#a8e8ff', m * clip01(1 - np.sqrt((XN - bx) ** 2 + (YN - by) ** 2) / 0.8) * 0.35)
    water(cv, hor, '#2a4a6a', '#0a1424', k=0.25)
    lag = poly([(XMIN - 0.1, 0.80), (0.2, 0.78), (0.6, 0.79), (XMAX + 0.1, 0.77), (XMAX + 0.1, 1.1), (XMIN - 0.1, 1.1)])
    cv.over(vgrad('#3ab8b0', '#0e5a6a', 0.77, 1.0), lag)
    cv.add('#ffffff', lag * clip01((np.sin(YN * 140 + noise(rng, 12, 2) * 6) - 0.85) * 4) * 0.25)
    isle = poly([(XMIN - 0.1, 0.66), (0.1, 0.645), (0.5, 0.64), (0.9, 0.645), (XMAX + 0.1, 0.65), (XMAX + 0.1, 0.80), (0.6, 0.795), (0.2, 0.785), (XMIN - 0.1, 0.80)])
    shp(cv, isle, vgrad('#e8d8a8', '#a89060', 0.64, 0.80), bv=0.008, gloss=0.1, sh=0.2, ol=0.5)
    cv.over('#5a8a4a', isle * band(0.64, 0.70) * clip01((noise(rng, 20, 2) - 0.4) * 3) * 0.6)
    # the long low radar building with its flat antenna faces
    x0, x1 = 0.16, 0.84
    shp(cv, rect(x0, 0.62, x1, 0.71), vgrad('#f4f4f0', '#b8b8b0', 0.62, 0.71), bv=0.008, gloss=0.2, sh=0.4, ol=0.6)
    for k in range(4):
        a0 = x0 + 0.02 + k * (x1 - x0 - 0.04) / 4.0
        a1 = a0 + (x1 - x0 - 0.04) / 4.0 - 0.015
        fm = poly([(a0, 0.625), (a1, 0.625), (a1 - 0.02, 0.545), (a0 + 0.02, 0.545)])
        shp(cv, fm, vgrad('#ffffff', '#c8ccd0', 0.545, 0.625), bv=0.006, gloss=0.3, sh=0.3, ol=0.55)
        Q = [(a0 + 0.02, 0.545), (a1 - 0.02, 0.545), (a1, 0.625), (a0, 0.625)]
        gl = [[qpt(Q, u, 0.0), qpt(Q, u, 1.0)] for u in np.linspace(0.15, 0.85, 5)] + [[qpt(Q, 0, v), qpt(Q, 1, v)] for v in (0.33, 0.66)]
        cv.mul(lines(gl, mw(0.004, 0.0018)) * fm, 0.3)
    cv.over('#3a4450', rects([(x0 + 0.03 + 0.06 * k, 0.665, x0 + 0.05 + 0.06 * k, 0.69) for k in range(11)]) * 0.6)
    cv.add('#ffd890', rects([(x0 + 0.09, 0.665, x0 + 0.11, 0.69), (x0 + 0.39, 0.665, x0 + 0.41, 0.69)]) * 0.7)
    palms = [(0.08, 0.74, 0.36), (0.94, 0.75, 0.34), (0.90, 0.74, 0.26)]
    if WIDE:
        palms += [(-0.18, 0.75, 0.34), (-0.10, 0.74, 0.28), (1.04, 0.76, 0.36), (1.18, 0.74, 0.30), (-0.02, 0.73, 0.22)]
    for (x, b, s) in palms:
        palm(cv, x, b, s, leaf='#1e3a2a', trunk='#3a2a22')
    return fin(cv, 'gold', 'gold')


def world_dots(cv, x0, y0, x1, y1, col, pitch, r):
    """Dot-matrix world map inside the box."""
    W_, H_ = x1 - x0, y1 - y0
    blobs = [(0.20, 0.30, 0.12, 0.14), (0.27, 0.48, 0.05, 0.06), (0.33, 0.70, 0.06, 0.15), (0.38, 0.12, 0.04, 0.04), (0.50, 0.28, 0.05, 0.07),
             (0.53, 0.56, 0.08, 0.15), (0.70, 0.30, 0.18, 0.13), (0.74, 0.50, 0.05, 0.06), (0.84, 0.72, 0.06, 0.05), (0.62, 0.48, 0.03, 0.06)]
    ds = []
    for i in range(int(W_ / pitch)):
        for j in range(int(H_ / pitch)):
            u, v = (i + 0.5) * pitch / W_, (j + 0.5) * pitch / H_
            if any(((u - bx) / bw) ** 2 + ((v - by) / bh) ** 2 < 1 for (bx, by, bw, bh) in blobs):
                ds.append((x0 + u * W_, y0 + v * H_, r, r))
    m = ells(ds)
    cv.glow(m, col, pitch, 0.4)
    cv.over(lighten(col, 0.3), m)


@reg
def hz_security_operations_center():
    cv = Canvas(81121)
    cv.fill(vgrad('#05080f', '#0e1626', 0.0, 1.0))
    scr = [(0.30, 0.10, 0.70, 0.44, 'map'), (0.07, 0.10, 0.28, 0.27, 'line'), (0.72, 0.10, 0.93, 0.27, 'alert'),
           (0.07, 0.29, 0.28, 0.44, 'bars'), (0.72, 0.29, 0.93, 0.44, 'line2'), (0.07, 0.46, 0.33, 0.62, 'bars2'),
           (0.35, 0.46, 0.65, 0.62, 'line3'), (0.67, 0.46, 0.93, 0.62, 'bars')]
    shp(cv, rect(0.05, 0.08, 0.95, 0.64), '#1a2230', bv=0.008, gloss=0.2, sh=0.5, ol=0.6)
    rng = cv.rng
    for (x0, y0, x1, y1, kind) in scr:
        m = rect(x0, y0, x1, y1)
        cv.over(vgrad('#0a2a4a', '#06182c', y0, y1), m)
        cv.glow(m, '#2a8ad8', 0.02, 0.12)
        if kind == 'map':
            world_dots(cv, x0 + 0.01, y0 + 0.02, x1 - 0.01, y1 - 0.02, '#3ad8e8', mw(0.022, 0.009), mw(0.006, 0.0028))
            for (u, v) in ((0.25, 0.35), (0.55, 0.3), (0.72, 0.42)):
                glowdot(cv, x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, mw(0.008, 0.004), '#ffd060', 3, 0.8)
        elif kind.startswith('line'):
            pts = [(x0 + 0.01 + (x1 - x0 - 0.02) * t, y1 - 0.03 - (y1 - y0 - 0.06) * (0.4 + 0.35 * math.sin(t * 7 + rng.random() * 3) * rng.random())) for t in np.linspace(0, 1, 12)]
            lm = line(pts, mw(0.010, 0.004))
            cv.glow(lm, '#5ae8a0', 0.01, 0.6)
            cv.over('#b8ffd8', lm)
        elif kind.startswith('bars'):
            n = 6
            bw = (x1 - x0 - 0.03) / n
            br = [(x0 + 0.015 + i * bw + bw * 0.15, y1 - 0.02 - (y1 - y0 - 0.05) * (0.3 + 0.7 * rng.random()), x0 + 0.015 + (i + 1) * bw - bw * 0.15, y1 - 0.02) for i in range(n)]
            cv.over('#4ab8f0', rects(br) * 0.9)
        else:
            cv.over('#3a1010', m * 0.5)
            tri = poly([(0.825, 0.13), (0.88, 0.24), (0.77, 0.24)])
            cv.glow(tri, '#ff2a1a', 0.05, 1.0)
            shp(cv, tri, '#ff3a2a', bv=0.008, gloss=0.5, sh=0, ol=0.5)
            det(cv, union(rect(0.821, 0.165, 0.829, 0.205), ell(0.825, 0.222, 0.006)), '#ffffff', ol=0)
    cv.add('#2a6aa8', ell(0.5, 0.82, 0.6, 0.12, soft=12) * 0.25)
    shp(cv, poly([(-0.1, 0.80), (1.1, 0.80), (1.1, 1.1), (-0.1, 1.1)]), vgrad('#1a2232', '#05080c', 0.8, 1.0), bv=0.01, gloss=0.3, sh=0.3)
    for (x, c) in ((0.24, '#1e2838'), (0.70, '#1a2434')):
        shp(cv, union(ell(x, 0.72, 0.045, 0.05), ell(x, 0.84, 0.10, 0.06), rect(x - 0.10, 0.84, x + 0.10, 0.95)), c, bv=0.015, gloss=0.2, sh=0.3, ol=0.6)
        cv.add('#4ab8f0', clip01(ell(x, 0.72, 0.045, 0.05) - shift(ell(x, 0.72, 0.045, 0.05), 0, 0.008)) * 0.6)
    shp(cv, rrect(0.42, 0.76, 0.56, 0.84, 0.01), '#0a1a2a', bv=0.006, sh=0.3)
    cv.over('#3ad8e8', rect(0.43, 0.77, 0.55, 0.83) * 0.4)
    return fin(cv, 'steel')


@reg
def hz_quantum_safe_control_network():
    cv = Canvas(81122)
    bg(cv, '#2a1250', '#04020c', cy=0.5)
    starfield(cv, 80, 0.4, big=1)
    cx, cy, rx, ry = 0.5, 0.58, 0.40, 0.25
    rm = union(ring(cx, cy, rx, ry, mw(0.012, 0.005)), ring(cx, cy, rx * 0.86, ry * 0.84, mw(0.008, 0.004)))
    cv.glow(rm, '#4ad8ff', 0.02, 0.6)
    cv.over('#b8f4ff', rm * 0.85)
    sp = lines([((cx, cy), (cx + rx * 0.86 * math.cos(math.radians(a)), cy + ry * 0.84 * math.sin(math.radians(a)))) for a in (30, 150, 270)], mw(0.006, 0.003))
    cv.over('#5ab8e8', sp * 0.5)
    locks = []
    cmd = []
    for a in range(0, 360, 45):
        t = math.radians(a + 22.5)
        x, y = cx + rx * math.cos(t), cy + ry * math.sin(t)
        locks.append((x, y))
        mid = ((cx + x) / 2, (cy + y) / 2)
        cmd.append(((cx, cy + 0.02), (x, y)))
    lm = lines(cmd, mw(0.006, 0.0025))
    cv.glow(lm, '#e8a8ff', 0.015, 0.5)
    cv.over('#f0d0ff', lm * 0.7)
    tk = []
    for (x, y) in locks:
        for f in (0.45, 0.62, 0.78):
            px, py = cx + (x - cx) * f, cy + 0.02 + (y - cy - 0.02) * f
            L = math.hypot(x - cx, y - cy)
            nx_, ny_ = -(y - cy) / L, (x - cx) / L
            tk.append(((px - nx_ * 0.012, py - ny_ * 0.012), (px + nx_ * 0.012, py + ny_ * 0.012)))
    cv.over('#f0d0ff', lines(tk, mw(0.006, 0.0025)) * 0.8)
    am = rects([(x - 0.025, y - 0.02, x + 0.025, y + 0.02) for (x, y) in locks])
    shp(cv, am, '#e8ecf4', bv=0.008, gloss=0.6, sh=0.2, ol=0.6)
    cv.over('#ffb030', rects([(x - 0.012, y - 0.008, x + 0.012, y + 0.008) for (x, y) in locks]) * 0.85)
    lattice_lock(cv, 0.5, 0.17, 0.66, 0.30, col='#7ff4ff', pitch=0.05, node=mw(0.016, 0.007))
    return fin(cv, 'steel')


# ============================================================== CR - the Wall
def stepped_merlons(x0, x1, y, w, h, gap):
    """Mesopotamian stepped merlons along a wall top at y."""
    ps = []
    x = x0
    while x + w <= x1 + 1e-6:
        ps.append([(x, y), (x, y - h * 0.4), (x + w * 0.2, y - h * 0.4), (x + w * 0.2, y - h * 0.75), (x + w * 0.4, y - h * 0.75), (x + w * 0.4, y - h),
                   (x + w * 0.6, y - h), (x + w * 0.6, y - h * 0.75), (x + w * 0.8, y - h * 0.75), (x + w * 0.8, y - h * 0.4), (x + w, y - h * 0.4), (x + w, y)])
        x += w + gap
    return polys(ps)


def merlons(x0, x1, y, w, h, gap):
    rs = []
    x = x0
    while x + w <= x1 + 1e-6:
        rs.append((x, y - h, x + w, y + 0.002))
        x += w + gap
    return rects(rs)


@reg
def hz_tech_fortification():
    cv = Canvas(81201)
    cv.fill(vgrad('#3474c4', '#dceaf2', 0.0, 0.66))
    n = noise(cv.rng, 30, 2)
    cv.img = clip01(cv.img * (0.96 + 0.08 * n[..., None]))
    ground(cv, 0.86, '#c8a068', '#7a5630')
    MB = '#d8a462'
    wl = union(rect(0.04, 0.48, 0.96, 0.87), stepped_merlons(0.045, 0.96, 0.48, 0.062, 0.055, 0.02))
    shp(cv, wl, vgrad('#e8b878', '#9a6a3a', 0.42, 0.87), bv=0.014, gloss=0.12, sh=0.45, ol=0.6)
    cv.mul(bricks(0.0, 0.48, 0.07, 0.03, 0.003) * rect(0.04, 0.48, 0.96, 0.87), 0.22)
    tw = union(rect(0.32, 0.25, 0.68, 0.87), stepped_merlons(0.325, 0.68, 0.25, 0.064, 0.07, 0.01))
    shp(cv, tw, hgrad('#f2c482', '#a8743e', 0.32, 0.68), bv=0.02, gloss=0.15, sh=0.5, ol=0.65, grad=0)
    cv.mul(bricks(0.0, 0.25, 0.07, 0.03, 0.003) * rect(0.32, 0.25, 0.68, 0.87), 0.22)
    cv.mul(rects([(0.31, 0.25, 0.325, 0.87), (0.675, 0.25, 0.69, 0.87)]), 0.25)
    det(cv, rects([(0.38, 0.34, 0.41, 0.42), (0.59, 0.34, 0.62, 0.42)]), '#3a2010', depth=-1, ol=0.5)
    gate = union(rect(0.43, 0.62, 0.57, 0.87), ell(0.50, 0.62, 0.07, 0.07))
    shp(cv, gate, vgrad('#2a160a', '#120804', 0.55, 0.87), bv=0.012, depth=-1, gloss=0, sh=0, ol=0.7)
    det(cv, arc(0.50, 0.62, 0.085, 0.085, 180, 360, 0.022), '#c88a50', ol=0.5)
    return fin(cv, 'azure')


@reg
def hz_tech_castle_building():
    cv = Canvas(81202)
    cv.fill(vgrad('#4a86c8', '#e8eef0', 0.0, 0.8))
    n = noise(cv.rng, 5, 3)
    cv.over('#ffffff', clip01((n - 0.55) * 2.4) * 0.3 * (YN < 0.6))
    mound = poly(bez((0.0, 0.94), (0.20, 0.92), (0.26, 0.62), 10) + bez((0.26, 0.62), (0.30, 0.52), (0.50, 0.52), 8) +
                 bez((0.50, 0.52), (0.70, 0.52), (0.74, 0.62), 8) + bez((0.74, 0.62), (0.80, 0.92), (1.0, 0.94), 10) + [(1.0, 1.0), (0.0, 1.0)])
    shp(cv, mound, vgrad('#7ab84a', '#2e5a1e', 0.52, 0.98), bv=0.04, gloss=0.15, sh=0.4, ol=0.6)
    cv.mul(clip01((XN - 0.55) * 3) * mound * band(0.5, 0.95), 0.25)
    # the keep
    kp = union(rect(0.38, 0.26, 0.62, 0.555), merlons(0.375, 0.625, 0.265, 0.042, 0.04, 0.0235))
    shp(cv, kp, hgrad('#d8d8d2', '#7a7a76', 0.38, 0.62), bv=0.014, gloss=0.15, sh=0.5, ol=0.65, grad=0)
    cv.mul(lines([((0.38, y), (0.62, y)) for y in np.arange(0.30, 0.55, 0.04)], mw(0.004, 0.002)) * kp, 0.25)
    det(cv, rects([(0.44, 0.33, 0.455, 0.40), (0.545, 0.33, 0.56, 0.40)]), '#2a2a30', depth=-1, ol=0.4)
    det(cv, union(rect(0.475, 0.46, 0.525, 0.555), ell(0.50, 0.46, 0.025)), '#3a2614', depth=-1, ol=0.5)
    shp(cv, rect(0.497, 0.09, 0.505, 0.27), '#4a3a2a', bv=0.003, sh=0.25)
    pen = poly([(0.505, 0.09), (0.68, 0.115), (0.62, 0.13), (0.68, 0.145), (0.505, 0.165)])
    shp(cv, pen, vgrad('#e83a2a', '#9a1a12', 0.09, 0.17), bv=0.008, gloss=0.4, sh=0.35, ol=0.55)
    # the palisade round the foot of the mound
    st = []
    for i in range(30):
        x = -0.01 + i * 0.035
        t = (x - 0.5) / 0.5
        top = 0.80 + 0.04 * t * t
        st.append([(x - 0.014, 1.0), (x - 0.014, top), (x, top - 0.035), (x + 0.014, top), (x + 0.014, 1.0)])
    pm = polys(st)
    shp(cv, pm, hgrad('#c8925a', '#6a4220', 0.0, 1.0), bv=0.006, gloss=0.2, sh=0.45, ol=0.6, grad=0)
    cv.mul(rects([(-0.1, 0.88, 1.1, 0.895)]) * pm, 0.35)
    return fin(cv, 'azure')


@reg
def hz_tech_bastion_fortification():
    cv = Canvas(81203)
    bg(cv, '#efe0b4', '#9a7e4a', cy=0.5, fibre=0.07)
    cx, cy, R = 0.5, 0.53, 0.35
    pts = fort_pts(cx, cy, R, 5, kc=0.74, ks=0.80, w1=0.15, w2=0.18)
    shp(cv, poly(scaled(pts, cx, cy, 1.24)), '#a8c07a', bv=0.02, gloss=0.1, sh=0.4, ol=0.5)
    cv.over('#5a9ad0', poly(scaled(pts, cx, cy, 1.13)))
    cv.add('#ffffff', edge(poly(scaled(pts, cx, cy, 1.13)), 0.012) * 0.3)
    outer = poly(pts)
    shp(cv, outer, '#9a9488', bv=0.012, gloss=0.2, sh=0.5, ol=0.65)
    top = poly(scaled(pts, cx, cy, 0.93))
    shp(cv, top, vgrad('#7ab04a', '#3a6a24', cy - R, cy + R), bv=0.03, gloss=0.15, sh=0, ol=0.45)
    par = poly(scaled(pts, cx, cy, 0.70))
    shp(cv, par, '#d8c08a', bv=0.012, depth=-1, gloss=0.05, sh=0, ol=0.5)
    blds = []
    for k in range(5):
        a = math.radians(-90 + 72 * k + 36)
        bx_, by_ = cx + R * 0.40 * math.cos(a), cy + R * 0.40 * math.sin(a)
        blds.append(rot(rect(bx_ - 0.035, by_ - 0.018, bx_ + 0.035, by_ + 0.018), -(72 * k + 36) + 0, bx_, by_))
    shp(cv, union(*blds), '#b84a32', bv=0.008, gloss=0.2, sh=0.4, ol=0.5)
    shp(cv, ell(cx, cy, 0.022), '#7a8a9a', bv=0.008, gloss=0.4, sh=0.3, ol=0.5)
    return fin(cv, 'azure')


def jet_mask(cx, cy, s, ang):
    m = union(ell(cx, cy, s * 0.065, s * 0.5),
              poly([(cx - s * 0.05, cy - s * 0.05), (cx - s * 0.48, cy + s * 0.26), (cx - s * 0.48, cy + s * 0.34), (cx - s * 0.05, cy + s * 0.22)]),
              poly([(cx + s * 0.05, cy - s * 0.05), (cx + s * 0.48, cy + s * 0.26), (cx + s * 0.48, cy + s * 0.34), (cx + s * 0.05, cy + s * 0.22)]),
              poly([(cx - s * 0.04, cy + s * 0.34), (cx - s * 0.2, cy + s * 0.48), (cx - s * 0.2, cy + s * 0.53), (cx - s * 0.04, cy + s * 0.47)]),
              poly([(cx + s * 0.04, cy + s * 0.34), (cx + s * 0.2, cy + s * 0.48), (cx + s * 0.2, cy + s * 0.53), (cx + s * 0.04, cy + s * 0.47)]))
    return rot(m, ang, cx, cy)


@reg
def hz_tech_integrated_air_defense():
    cv = Canvas(81204)
    cv.fill(rgrad(0.5, 0.5, 0.75, '#0a2a14', '#010402'))
    cx, cy, r = 0.5, 0.5, 0.41
    scope = ell(cx, cy, r)
    shp(cv, ell(cx, cy, r + 0.035), hgrad('#6a7076', '#1a1e22', cx - r, cx + r), bv=0.02, gloss=0.5, sh=0.5, ol=0.65)
    cv.over(rgrad(cx, cy, r, '#0c3a1a', '#031208'), scope)
    gl = union(*[ring(cx, cy, r * k, r * k, mw(0.006, 0.003)) for k in (0.33, 0.66)],
               line([(cx - r, cy), (cx + r, cy)], mw(0.005, 0.0025)), line([(cx, cy - r), (cx, cy + r)], mw(0.005, 0.0025)))
    cv.over('#3ad870', gl * scope * 0.45)
    ang = np.degrees(np.arctan2(YN - cy, XN - cx))
    lead = -35.0
    t = ((lead - ang) % 360.0) / 70.0
    sw = clip01(1 - t) ** 1.5 * (t >= 0)
    cv.add('#3aff7a', sw * scope * 0.55)
    cv.over('#b8ffcc', line([(cx, cy), (cx + r * math.cos(math.radians(lead)), cy + r * math.sin(math.radians(lead)))], mw(0.010, 0.005)) * 0.9)
    for (x, y) in ((0.30, 0.34), (0.66, 0.66), (0.24, 0.60)):
        glowdot(cv, x, y, mw(0.012, 0.006), '#6aff9a', 2.5, 0.8)
    # the radar dish and its arcs
    dx, dy = 0.36, 0.70
    am = union(*[arc(dx, dy, rr, rr, -80, -10, mw(0.010, 0.005)) for rr in (0.10, 0.15, 0.20)])
    cv.glow(am, '#6aff9a', 0.015, 0.7)
    cv.over('#c8ffd8', am * 0.9)
    dm = union(poly([(dx - 0.03, dy + 0.10), (dx - 0.008, dy + 0.02), (dx + 0.008, dy + 0.02), (dx + 0.03, dy + 0.10)]),
               rot(sub(ell(dx, dy, 0.085, 0.085), shift(ell(dx, dy, 0.10, 0.10), -0.05, 0.05)), 0, dx, dy))
    shp(cv, dm, '#5ae08a', bv=0.008, gloss=0.4, sh=0, ol=0.6)
    jm = jet_mask(0.62, 0.36, 0.30, -40)
    shp(cv, jm, vgrad('#ffffff', '#c8d0d8', 0.2, 0.5), bv=0.012, gloss=0.6, sh=0.5, ol=0.7)
    cv.add('#ffffff', blur(edge(scope, 0.01), 0.004) * 0.15)
    return fin(cv, 'azure')


@reg
def hz_tech_missile_defense():
    cv = Canvas(81205)
    cv.fill(vgrad('#040a26', '#1e3e80', 0.0, 1.0))
    starfield(cv, 120, 0.6, mask=clip01((0.7 - YN) / 0.3), big=2)
    hill = poly([(-0.1, 0.88), (0.25, 0.84), (0.6, 0.88), (1.1, 0.86), (1.1, 1.1), (-0.1, 1.1)])
    shp(cv, hill, '#0a1022', bv=0.006, sh=0, ol=0.4)
    mx, my = 0.50, 0.40
    tr = bez((0.20, 0.90), (0.24, 0.58), (mx, my), 26)
    for i in range(len(tr) - 1):
        f = i / float(len(tr) - 1)
        cv.over('#f2f4f8', line([tr[i], tr[i + 1]], mw(0.022, 0.012) + 0.03 * (1 - f)) * (0.35 + 0.6 * f))
    dx_, dy_ = mx - tr[-3][0], my - tr[-3][1]
    a = math.degrees(math.atan2(dy_, dx_))
    body = rot(union(rrect(mx - 0.06, my - 0.012, mx + 0.03, my + 0.012, 0.008), poly([(mx + 0.03, my - 0.012), (mx + 0.06, my), (mx + 0.03, my + 0.012)])), -a, mx, my)
    flame2(cv, mx - 0.06 * math.cos(math.radians(a)), my - 0.06 * math.sin(math.radians(a)) + 0.0, 0.05, ang=-(a + 90) + 180, glow=1.2)
    shp(cv, body, '#f4f6fa', bv=0.008, gloss=0.6, sh=0.2, ol=0.6)
    wx, wy = 0.70, 0.22
    tr2 = line([(wx, wy), (0.95, -0.02)], mw(0.016, 0.008))
    cv.glow(tr2, '#ff8a3a', 0.03, 0.6)
    cv.over('#ffb070', tr2 * 0.7)
    rv = rot(union(poly([(wx - 0.05, wy - 0.022), (wx + 0.012, wy), (wx - 0.05, wy + 0.022)]), ell(wx - 0.05, wy, 0.012, 0.022)), -(math.degrees(math.atan2(-0.24, 0.25)) + 180), wx, wy)
    cv.glow(rv, '#ff7a2a', 0.04, 0.9)
    shp(cv, rv, '#3a3a44', bv=0.008, gloss=0.5, sh=0, ol=0.6)
    cv.over('#ff9a4a', rv * clip01(1 - np.abs(XN - wx + 0.02) / 0.04) * 0.6)
    bx, by = 0.60, 0.31
    cv.glow(star(bx, by, 0.07, 8, 0.35), '#ffb040', 0.04, 0.9)
    shp(cv, star(bx, by, 0.06, 8, 0.4), '#ffd070', bv=0.008, gloss=0.6, sh=0, ol=0.4)
    cv.add('#ffffff', ell(bx, by, 0.02, soft=2.0))
    return fin(cv, 'azure')


@reg
def hz_tech_asteroid_deflection():
    cv = Canvas(81206)
    cv.fill(vgrad('#020308', '#0c1230', 0.0, 1.0))
    starfield(cv, 160, 0.7, big=2)
    ax, ay, ar = 0.67, 0.52, 0.25
    m = lump(cv, ax, ay, ar, col='#8c8478', light=(-0.8, -0.35), seed=5, rim=0.4)
    rng = cv.rng
    for _ in range(7):
        a = rng.random() * 6.28
        d = rng.random() * ar * 0.7
        x, y = ax + d * math.cos(a), ay + d * math.sin(a) * 0.8
        rr = ar * (0.08 + 0.1 * rng.random())
        cv.mul(ell(x, y, rr, rr * 0.8) * m, 0.3)
        cv.add('#ffffff', clip01(shift(ell(x, y, rr, rr * 0.8), 0.004, 0.005) - ell(x, y, rr, rr * 0.8)) * m * 0.2)
    fx, fy = 0.44, 0.50
    cv.glow(ell(fx, fy, 0.07), '#fff0c0', 0.08, 1.0)
    sunstar(cv, fx, fy, mw(0.022, 0.01), col='#fffaf0', glow='#ffd070', spikes=4, slen=0.2, strength=1.0, rot0=20)
    # the impactor: a small gold box with two long roll-out wings
    bx, by = 0.36, 0.50
    for sg in (-1, 1):
        ya, yb = sorted((by + sg * 0.05, by + sg * 0.33))
        wm = rect(bx - 0.018, ya, bx + 0.018, yb)
        shp(cv, wm, '#20306a', bv=0.006, gloss=0.6, sh=0, ol=0.6)
        cv.over('#5a7ac8', rects([(bx - 0.018, by + sg * (0.05 + 0.035 * k), bx + 0.018, by + sg * (0.05 + 0.035 * k) + 0.004) for k in range(8)]) * wm * 0.6)
        shp(cv, rect(bx - 0.004, by + sg * 0.03, bx + 0.004, by + sg * 0.06) if sg > 0 else rect(bx - 0.004, by - 0.06, bx + 0.004, by - 0.03), '#9aa2ae', bv=0.002, sh=0)
    shp(cv, rect(bx - 0.045, by - 0.035, bx + 0.035, by + 0.035), hgrad('#ffe08a', '#a8701a', bx - 0.045, bx + 0.035), bv=0.012, gloss=0.8, sh=0, ol=0.6)
    cv.mul(lines([((bx - 0.03, by - 0.03), (bx + 0.02, by + 0.03)), ((bx - 0.04, by + 0.01), (bx + 0.03, by - 0.02))], mw(0.005, 0.002)), 0.25)
    shp(cv, ell(bx - 0.05, by, 0.012, 0.03), '#e8ecf0', bv=0.006, gloss=0.5, sh=0, ol=0.5)
    cv.add('#ffe8b0', clip01(shift(rect(bx - 0.045, by - 0.035, bx + 0.035, by + 0.035), 0.004, 0) - rect(bx - 0.045, by - 0.035, bx + 0.035, by + 0.035)) * 0.6)
    return fin(cv, 'azure')


def emitter_tiles(cv, Q, nu, nv, gap=0.12, frame='#6a7280', tile='#b8c0cc', lens='#ff3a2a', lens_r=None, glow=True):
    cells = []
    lenses = []
    for i in range(nu):
        for j in range(nv):
            u0, u1 = (i + gap / 2) / nu, (i + 1 - gap / 2) / nu
            v0, v1 = (j + gap / 2) / nv, (j + 1 - gap / 2) / nv
            cells.append(qcell(Q, u0, v0, u1, v1))
            lenses.append(qpt(Q, (i + 0.5) / nu, (j + 0.5) / nv))
    shp(cv, poly([qpt(Q, -0.02, -0.02), qpt(Q, 1.02, -0.02), qpt(Q, 1.02, 1.02), qpt(Q, -0.02, 1.02)]), frame, bv=0.008, gloss=0.3, sh=0.45, ol=0.6)
    cm = polys(cells)
    shp(cv, cm, tile, bv=0.006, gloss=0.5, sh=0, ol=0.5)
    lr = lens_r or mw(0.014, 0.006)
    lm = ells([(x, y, lr, lr) for (x, y) in lenses])
    if glow:
        cv.glow(lm, lens, 0.02, 0.8)
    cv.over(lens, lm)
    cv.add('#ffffff', ells([(x - lr * 0.3, y - lr * 0.3, lr * 0.35, lr * 0.35) for (x, y) in lenses]) * 0.7)
    return lenses


def red_beam(cv, p0, p1, w=None, k=1.0):
    w = w or mw(0.008, 0.003)
    m = line([p0, p1], w, soft=1.0)
    cv.glow(m, '#ff2a1a', w * 3, 0.8 * k)
    cv.add('#ffb0a0', m * 0.9 * k)


@reg
def hz_tech_directed_energy_deflection():
    cv = Canvas(81207)
    cv.fill(vgrad('#020414', '#0e1a44', 0.0, 1.0))
    starfield(cv, 150, 0.7, big=2)
    tx, ty = 0.82, 0.18
    m = lump(cv, tx, ty, 0.06, col='#8a7a6a', light=(0.6, 0.5), seed=9, rim=0.3)
    Q = [(0.08, 0.50), (0.42, 0.40), (0.52, 0.74), (0.16, 0.90)]
    lenses = emitter_tiles(cv, Q, 4, 4, frame='#5a6270', tile='#a8b2c0')
    for (x, y) in lenses:
        red_beam(cv, (x, y), (tx - 0.02, ty + 0.02), mw(0.006, 0.0025), 0.7)
    cv.glow(ell(tx - 0.03, ty + 0.025, 0.03), '#ffa040', 0.05, 1.0)
    cv.add('#fff0c0', ell(tx - 0.03, ty + 0.025, 0.018, soft=2.0))
    cv.add('#ffc080', poly([(tx - 0.04, ty + 0.01), (tx - 0.16, ty - 0.02), (tx - 0.14, ty + 0.06)], soft=6) * 0.45)
    return fin(cv, 'azure')


@reg
def hz_siege_granary():
    cv = Canvas(81208)
    sky(cv, '#4a80c2', '#ecdcc0', 0.36, clouds=0.25)
    wall = union(rect(XMIN - 0.1, 0.17, XMAX + 0.1, 0.80), merlons(-0.05, 1.05, 0.17, 0.06, 0.05, 0.035))
    shp(cv, wall, vgrad('#c8a87a', '#8a6a44', 0.12, 0.8), bv=0.01, gloss=0.1, sh=0.3, ol=0.55)
    cv.mul(bricks(0.0, 0.17, 0.08, 0.035, 0.003) * rect(-0.2, 0.17, 1.2, 0.8), 0.2)
    ground(cv, 0.84, '#b89a6a', '#6a5232')
    box(cv, 0.12, 0.88, 0.42, 0.42, 0.0, 0.0, '#a8a49a', vgrad('#b4b0a4', '#7a766c', 0.42, 0.84), bv=0.012)
    cv.mul(bricks(0.12, 0.42, 0.10, 0.06, 0.004) * rect(0.12, 0.42, 0.88, 0.84), 0.2)
    shp(cv, rect(0.09, 0.36, 0.91, 0.43), vgrad('#d0ccc0', '#8a867c', 0.36, 0.43), bv=0.01, gloss=0.2, sh=0.4)
    shp(cv, ells([(0.12 + 0.064 * k, 0.43, 0.012, 0.012) for k in range(13)]), '#6a4a2a', bv=0.004, sh=0.2)
    door = union(rect(0.42, 0.57, 0.58, 0.84), ell(0.50, 0.57, 0.08, 0.05))
    shp(cv, door, vgrad('#2a1e14', '#140c06', 0.52, 0.84), bv=0.01, depth=-1, gloss=0, sh=0, ol=0.65)
    # tied grain sacks at the door and a heap of golden wheat
    sacks = [(0.24, 0.84, 0.065), (0.355, 0.85, 0.065), (0.30, 0.74, 0.06), (0.47, 0.88, 0.055)]
    for (x, b, s) in sacks:
        sk = union(ell(x, b - s * 0.75, s * 0.85, s * 0.8), poly([(x - s * 0.3, b - s * 1.35), (x + s * 0.3, b - s * 1.35), (x + s * 0.12, b - s * 1.6), (x - s * 0.12, b - s * 1.6)]))
        shp(cv, sk, vgrad('#e8d8b0', '#a8946a', b - s * 1.6, b), bv=s * 0.35, gloss=0.15, sh=0.45, ol=0.6)
        det(cv, rect(x - s * 0.22, b - s * 1.45, x + s * 0.22, b - s * 1.38), '#8a4a20', ol=0.4)
    heap = ell(0.74, 0.90, 0.17, 0.11) * band(-1, 0.92)
    shp(cv, heap, vgrad('#ffe07a', '#b8862a', 0.78, 0.92), bv=0.05, gloss=0.4, sh=0.45, ol=0.6)
    rng = cv.rng
    ears = [(0.60 + 0.28 * rng.random(), 0.80 + 0.1 * rng.random()) for _ in range(26)]
    ears = [(x, y) for (x, y) in ears if ((x - 0.74) / 0.16) ** 2 + ((y - 0.90) / 0.10) ** 2 < 1]
    em = ells([(x, y, mw(0.012, 0.006), mw(0.022, 0.011)) for (x, y) in ears])
    shp(cv, em, '#f0c050', bv=0.004, gloss=0.4, sh=0.15, ol=0.4)
    cv.over('#c89030', lines([((x, y + 0.015), (x + 0.02, y + 0.045)) for (x, y) in ears[:12]], mw(0.006, 0.003)) * 0.8)
    return fin(cv, 'bronze')


def frond_poly(pts, wmax):
    """A tapered leaf along a path: widest a fifth of the way out, pointed at the tip."""
    n = len(pts)
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        x2, y2 = pts[min(n - 1, i + 1)]
        x1, y1 = pts[max(0, i - 1)]
        L = max(1e-6, math.hypot(x2 - x1, y2 - y1))
        nx, ny = -(y2 - y1) / L, (x2 - x1) / L
        t = i / float(n - 1)
        w = wmax * min(1.0, t * 5.0) * (1 - t) ** 0.7
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    return left + right[::-1]


def date_palm(cv, x, base, s, lean=0.0, leaf='#4e8a36', trunk='#8a6a42', dates=True):
    tx, ty = x + lean * s, base - 0.80 * s
    tr = line(bez((x, base), (x + lean * s * 0.2, base - 0.45 * s), (tx, ty), 12), 0.05 * s)
    shp(cv, tr, hgrad(lighten(trunk, 0.25), darken(trunk, 0.4), x - 0.03 * s, x + 0.03 * s), bv=0.015 * s + 0.001, gloss=0.2, sh=0.35, ol=0.55, grad=0)
    cv.mul(lines([((x + lean * s * f - 0.025 * s, base - 0.80 * s * f), (x + lean * s * f + 0.025 * s, base - 0.80 * s * f - 0.012 * s)) for f in np.arange(0.06, 0.98, 0.07)],
                 max(0.0015, 0.008 * s)) * tr, 0.35)
    back, front = [], []
    for k, a in enumerate((-172, -150, -128, -106, -84, -62, -40, -18, 4, -160, -116, -72, -28)):
        L = s * (0.42 + 0.06 * (k % 3))
        r_ = math.radians(a)
        p2 = (tx + L * math.cos(r_), ty + L * math.sin(r_) + L * 0.45)
        p1 = (tx + L * 0.55 * math.cos(r_), ty + L * 0.55 * math.sin(r_) - L * 0.12)
        poly_ = frond_poly(bez((tx, ty), p1, p2, 14), 0.055 * s)
        (back if k >= 9 else front).append(poly_)
    shp(cv, polys(back), darken(leaf, 0.3), bv=0.01 * s + 0.001, gloss=0.15, sh=0.25, ol=0.55)
    if dates:
        shp(cv, ells([(tx + 0.04 * s * math.cos(t), ty + 0.07 * s + 0.03 * s * math.sin(t), 0.035 * s, 0.03 * s) for t in (0.5, 2.0, 3.6)]), '#d8862a', bv=0.006 * s + 0.001, gloss=0.5, sh=0.2, ol=0.5)
    shp(cv, polys(front), vgrad(lighten(leaf, 0.25), darken(leaf, 0.2), ty - 0.3 * s, ty + 0.3 * s), bv=0.012 * s + 0.001, gloss=0.3, sh=0.35, ol=0.6)


@wonder
def hz_walls_of_uruk():
    cv = Canvas(81209)
    if ICON:
        cv.fill(vgrad('#e89a78', '#f8dcae', 0.0, 0.60))
    else:
        cv.fill(vgrad('#6a5a9a', '#f0a088', 0.0, 0.42))
        cv.over(vgrad('#f0a088', '#f8d8a8', 0.40, 0.62), band(0.40, 0.62))
        halo(cv, 0.10, 0.46, 0.5, '#fff0c0', 0.5)
        cv.over('#fff4d8', ell(0.10, 0.48, 0.05))
    # the white temple on its terrace behind the wall
    tx = 0.72 if ICON else 0.80
    shp(cv, poly([(tx - 0.20, 0.42), (tx - 0.15, 0.27), (tx + 0.15, 0.27), (tx + 0.20, 0.42)]), vgrad('#f4efe4', '#c8bea8', 0.27, 0.42), bv=0.012, gloss=0.15, sh=0.35)
    shp(cv, rect(tx - 0.09, 0.18, tx + 0.09, 0.275), vgrad('#ffffff', '#d8d0c0', 0.18, 0.27), bv=0.01, gloss=0.2, sh=0.35)
    det(cv, rects([(tx - 0.07 + 0.035 * k, 0.20, tx - 0.06 + 0.035 * k, 0.27) for k in range(5)]), '#c8bea8', depth=-1)
    # the long wall and its close-set towers
    wy0, wy1 = 0.36, 0.64
    MB = vgrad('#e2a86a', '#8a5a2e', 0.28, 0.66)
    shp(cv, union(rect(XMIN - 0.1, wy0, XMAX + 0.1, wy1), stepped_merlons(XMIN - 0.1, XMAX + 0.1, wy0, 0.04, 0.035, 0.012)), MB, bv=0.008, gloss=0.1, sh=0.4, ol=0.6)
    cv.mul(bricks(0.0, wy0, 0.05, 0.022, 0.0025) * rect(XMIN - 0.1, wy0, XMAX + 0.1, wy1), 0.22)
    tws = []
    x = XMIN - 0.02 if not ICON else 0.07
    while x < XMAX + 0.05:
        tws.append(x)
        x += 0.17 if ICON else 0.13
    for x in tws:
        tw_ = 0.05 if ICON else 0.035
        tm = union(rect(x - tw_, wy0 - 0.07, x + tw_, wy1 + 0.01), stepped_merlons(x - tw_ - 0.005, x + tw_ + 0.005, wy0 - 0.07, 0.035, 0.035, 0.01))
        shp(cv, tm, hgrad('#f0b878', '#9a6232', x - tw_, x + tw_), bv=0.01, gloss=0.12, sh=0.45, ol=0.6, grad=0)
        cv.mul(bricks(0.0, wy0, 0.05, 0.022, 0.0025) * rect(x - tw_, wy0 - 0.07, x + tw_, wy1), 0.2)
        det(cv, rect(x - 0.01, wy0 - 0.03, x + 0.01, wy0 + 0.01), '#4a2a14', depth=-1)
    if not ICON:
        # the king walks the wall with his scribe
        h, (hx, hy), hr = person(cv, 0.42, wy0 - 0.003, 0.13, d=1, coat='#e8d8b0', robe='#e8d8b0', skin='#a8744c', hair='#1a1008', beard='#1a1008', arm=(100, 110))
        cv.over('#c8a040', rects([(0.42 - 0.026 + 0.008 * k, wy0 - 0.05, 0.42 - 0.022 + 0.008 * k, wy0 - 0.004) for k in range(7)]) * 0.7)
        hat(cv, hx, hy, hr, 'cap', '#c89a3a')
        person(cv, 0.475, wy0 - 0.003, 0.11, d=-1, coat='#d8c8a0', robe='#d8c8a0', skin='#a8744c', hair=None, arm=(40, 60))
    # palm gardens in front, the river or canal at the foot
    ground(cv, 0.62, '#9a8a4a', '#5a5a2a')
    if ICON:
        palms = [(0.15, 0.82, 0.30), (0.50, 0.81, 0.27), (0.84, 0.82, 0.31)]
    else:
        palms = [(0.08, 0.80, 0.34), (0.34, 0.79, 0.30), (0.62, 0.80, 0.33), (0.90, 0.79, 0.32), (-0.18, 0.79, 0.32), (1.12, 0.80, 0.34)]
    for i, (x, b, s) in enumerate(palms):
        date_palm(cv, x, b, s, lean=(0.06 if i % 2 else -0.05))
    if ICON:
        water(cv, 0.80, '#7aa8c0', '#2a5068', k=0.3)
        cv.over('#2a4a3a', band(0.80, 0.83) * 0.4)
    else:
        bank = band(0.80, 1.1)
        cv.over(vgrad('#c8a870', '#8a6a40', 0.8, 1.0), bank)
        cv.over(vgrad('#8ab8d0', '#3a6a88', 0.90, 1.0), poly([(XMIN - 0.1, 0.90), (XMAX + 0.1, 0.89), (XMAX + 0.1, 1.05), (XMIN - 0.1, 1.05)]))
        for (x, d) in ((0.12, 1), (0.22, 1), (0.66, -1), (0.78, -1), (1.04, -1)):
            h, (hx, hy), hr = person(cv, x, 0.88, 0.17, d=d, coat='#d8c8a0', legs='#a87a54', skin='#a8744c', hair='#1a1008', arm=(150, 170), arm2=(150, 170))
            shp(cv, rects([(hx - hr * 2.2 + hr * 1.1 * k, hy - hr * 3.1, hx - hr * 1.2 + hr * 1.1 * k, hy - hr * 2.1) for k in range(4)]), '#c8703e', bv=0.002, gloss=0.2, sh=0.2, ol=0.5)
            bk = poly([(hx - hr * 2.6, hy - hr * 2.2), (hx + hr * 2.6, hy - hr * 2.2), (hx + hr * 1.8, hy - hr * 0.9), (hx - hr * 1.8, hy - hr * 0.9)])
            shp(cv, bk, vgrad('#c8a060', '#7a5a2a', hy - hr * 2.2, hy - hr * 0.9), bv=0.003, gloss=0.2, sh=0.25, ol=0.55)
            cv.mul(lines([((hx - hr * 2.4, hy - hr * 1.7), (hx + hr * 2.4, hy - hr * 1.7))], 0.0015) * bk, 0.4)
        stack = rects([(0.36 + 0.045 * i, 0.86 - 0.02 * j, 0.40 + 0.045 * i, 0.878 - 0.02 * j) for j in range(3) for i in range(5 - j)])
        shp(cv, stack, '#c87a4a', bv=0.003, gloss=0.1, sh=0.3, ol=0.45)
    return fin(cv, 'gold', 'gold')


@reg
def hz_castellany():
    cv = Canvas(81210)
    sky(cv, '#5a8ac4', '#e0e4e4', 0.6, clouds=0.3)
    ground(cv, 0.80, '#9a8a64', '#5a4a30')
    G = '#a8a8a2'
    for x in (0.18, 0.82):
        tm = union(rect(x - 0.11, 0.24, x + 0.11, 0.82), merlons(x - 0.12, x + 0.12, 0.24, 0.04, 0.045, 0.02))
        shp(cv, tm, hgrad('#d8d8d2', '#6a6a66', x - 0.11, x + 0.11), bv=0.03, gloss=0.15, sh=0.45, ol=0.6, grad=0)
        cv.mul(lines([((x - 0.11, y), (x + 0.11, y)) for y in np.arange(0.28, 0.82, 0.045)], mw(0.004, 0.002)) * tm, 0.2)
        det(cv, rect(x - 0.008, 0.36, x + 0.008, 0.46), '#2a2a2e', depth=-1)
    gm = union(rect(0.28, 0.30, 0.72, 0.82), merlons(0.28, 0.72, 0.30, 0.04, 0.04, 0.02))
    shp(cv, gm, vgrad('#c8c8c2', '#8a8a84', 0.26, 0.82), bv=0.012, gloss=0.12, sh=0.45, ol=0.6)
    cv.mul(lines([((0.28, y), (0.72, y)) for y in np.arange(0.34, 0.82, 0.045)], mw(0.004, 0.002)) * gm, 0.2)
    arch_ = union(rect(0.40, 0.56, 0.60, 0.82), poly([(0.40, 0.56), (0.50, 0.46), (0.60, 0.56)]))
    shp(cv, arch_, '#1e1612', bv=0.01, depth=-1, gloss=0, sh=0, ol=0.65)
    cv.over('#5a4a3a', lines([((0.42 + 0.03 * k, 0.50), (0.42 + 0.03 * k, 0.66)) for k in range(6)] + [((0.40, 0.58 + 0.035 * k), (0.60, 0.58 + 0.035 * k)) for k in range(3)], mw(0.008, 0.004)) * arch_ * 0.9)
    ban = poly([(0.43, 0.32), (0.57, 0.32), (0.57, 0.46), (0.50, 0.42), (0.43, 0.46)])
    shp(cv, ban, vgrad('#3a6ad8', '#183a8a', 0.32, 0.46), bv=0.01, gloss=0.3, sh=0.4, ol=0.6)
    det(cv, regpoly(0.50, 0.37, 0.025, 4, math.pi / 4), '#f0c850', gloss=0.6, ol=0.3)
    # the judge's chair
    oak = '#7a4a24'
    shp(cv, rect(0.20, 0.50, 0.24, 0.92), oak, bv=0.006, gloss=0.3, sh=0.4)
    shp(cv, rect(0.36, 0.50, 0.40, 0.92), oak, bv=0.006, gloss=0.3, sh=0.4)
    shp(cv, rect(0.205, 0.50, 0.395, 0.72), vgrad('#9a6232', '#5a3416', 0.5, 0.72), bv=0.01, gloss=0.3, sh=0.3, ol=0.6)
    det(cv, rect(0.23, 0.53, 0.37, 0.69), '#6a3e1c', depth=-1, ol=0.4)
    det(cv, ell(0.30, 0.61, 0.03), '#c89a4a', ol=0.4)
    box(cv, 0.18, 0.42, 0.74, 0.04, 0.02, 0.02, '#a86a34', '#6a4020', bv=0.006, sh=0.3)
    shp(cv, ells([(0.22, 0.49, 0.022, 0.022), (0.38, 0.49, 0.022, 0.022)]), '#c89a4a', bv=0.008, gloss=0.6, sh=0.2)
    # the money chest, open, with gold
    box(cv, 0.56, 0.86, 0.76, 0.15, 0.02, 0.02, '#6a3a1a', vgrad('#8a5a2a', '#4a2a10', 0.76, 0.91), bv=0.008, sh=0.45)
    det(cv, rects([(0.56, 0.79, 0.86, 0.805), (0.56, 0.87, 0.86, 0.885), (0.60, 0.76, 0.615, 0.91), (0.80, 0.76, 0.815, 0.91)]), '#3a3a40', gloss=0.5, ol=0.3)
    shp(cv, poly([(0.56, 0.76), (0.86, 0.76), (0.88, 0.64), (0.58, 0.64)]), vgrad('#5a3214', '#8a5a2a', 0.64, 0.76), bv=0.008, gloss=0.3, sh=0.3, ol=0.6)
    coins = ells([(0.60 + 0.03 * i + 0.012 * (j % 2), 0.755 - 0.016 * j, 0.022, 0.012) for j in range(3) for i in range(8 - 2 * j)])
    shp(cv, coins * band(0.0, 0.765), '#f6d050', bv=0.006, gloss=0.8, sh=0.2, ol=0.45)
    shp(cv, ells([(0.52, 0.93, 0.02, 0.008), (0.90, 0.94, 0.02, 0.008), (0.48, 0.95, 0.018, 0.007)]), '#f6d050', bv=0.004, gloss=0.8, sh=0.2, ol=0.4)
    return fin(cv, 'bronze')


def white_tower(cv, cx, base, s, banner=True):
    fw, sw, h = s * 0.50, s * 0.17, s * 0.44
    x0 = cx - (fw + sw) / 2
    x1 = x0 + fw
    x2 = x1 + sw
    top = base - h
    ST = '#efe8d6'
    side = poly([(x1, top), (x2, top + s * 0.025), (x2, base), (x1, base)])
    shp(cv, side, vgrad('#b8b0a0', '#7a7466', top, base), bv=0.006, gloss=0.1, sh=0.45, ol=0.6)
    front = rect(x0, top, x1, base)
    shp(cv, front, vgrad('#f8f2e4', '#c0b8a4', top, base), bv=0.008, gloss=0.12, sh=0.45, ol=0.6)
    cv.mul(rects([(x0 + fw * k / 4.0 - s * 0.006, top, x0 + fw * k / 4.0 + s * 0.006, base) for k in (1, 2, 3)]), 0.12)
    wins = []
    for row, yy in enumerate((0.30, 0.55)):
        for k in range(4):
            wx = x0 + fw * (k + 0.5) / 4.0
            wins.append(union(rect(wx - s * 0.018, top + h * yy, wx + s * 0.018, top + h * yy + s * 0.06), ell(wx, top + h * yy, s * 0.018)))
        wx = x1 + sw * 0.5
        wins.append(union(rect(wx - s * 0.012, top + h * yy + s * 0.01, wx + s * 0.012, top + h * yy + s * 0.065), ell(wx, top + h * yy + s * 0.01, s * 0.012)))
    det(cv, union(*wins), '#2a2a32', depth=-1, ol=0.35)
    det(cv, merlons(x0, x1, top + s * 0.002, s * 0.03, s * 0.03, s * 0.02), ST, ol=0.4)
    # corner turrets with their lead caps
    for (tx, tw_, rnd) in ((x0 + s * 0.02, s * 0.075, False), (x1, s * 0.075, False), (x2 - s * 0.02, s * 0.07, True)):
        tt = top - s * 0.10
        tm = ell(tx, tt + s * 0.05, tw_ / 2, s * 0.02) if rnd else None
        body = rect(tx - tw_ / 2, tt, tx + tw_ / 2, top + s * 0.02)
        shp(cv, body, hgrad('#fbf6ea', '#a8a090', tx - tw_ / 2, tx + tw_ / 2), bv=s * 0.012 if rnd else s * 0.006, gloss=0.15, sh=0.3, ol=0.6, grad=0)
        cap = union(ell(tx, tt - tw_ * 0.32, tw_ * 0.62, tw_ * 0.5), poly([(tx - tw_ * 0.22, tt - tw_ * 0.7), (tx, tt - tw_ * 1.45), (tx + tw_ * 0.22, tt - tw_ * 0.7)]))
        shp(cv, cap, hgrad('#8a929e', '#3a3e46', tx - tw_, tx + tw_), bv=tw_ * 0.25, gloss=0.5, sh=0.25, ol=0.6, grad=0)
        shp(cv, rect(tx - s * 0.003, tt - tw_ * 1.75, tx + s * 0.003, tt - tw_ * 1.4), '#d8a830', bv=0.002, gloss=0.6, sh=0)
    if banner:
        px = x1
        pt = top - s * 0.10 - s * 0.075 * 1.75
        shp(cv, rect(px - s * 0.003, pt - s * 0.10, px + s * 0.003, pt), '#3a3a3a', bv=0.002, sh=0.2)
        fl = poly([(px, pt - s * 0.10), (px + s * 0.14, pt - s * 0.09), (px + s * 0.13, pt - s * 0.05), (px, pt - s * 0.045)])
        shp(cv, fl, vgrad('#e8302a', '#8a120e', pt - s * 0.1, pt - s * 0.045), bv=0.006, gloss=0.3, sh=0.3, ol=0.55)
        det(cv, rect(px + s * 0.02, pt - s * 0.08, px + s * 0.11, pt - s * 0.072), '#f0c040', ol=0)


@wonder
def hz_tower_of_london():
    cv = Canvas(81211)
    if ICON:
        sky(cv, '#7a8698', '#d8dcdc', 0.8, clouds=0.45, cl='#eef0f0')
        ground(cv, 0.86, '#7a8a5a', '#3a4a2a')
        cv.over('#9a968a', rect(-0.1, 0.80, 1.1, 0.88))
        white_tower(cv, 0.53, 0.88, 1.12)
        return fin(cv, 'gold', 'gold')
    sky(cv, '#6a7a92', '#d8dcdc', 0.62, clouds=0.5, cl='#eef0f0')
    water(cv, 0.80, '#7a9a8a', '#2a4038', k=0.25)
    # inner ward wall and towers
    IW = '#c8c2b0'
    shp(cv, union(rect(XMIN - 0.1, 0.47, XMAX + 0.1, 0.62), merlons(XMIN - 0.1, XMAX + 0.1, 0.47, 0.025, 0.025, 0.015)), vgrad('#d0cab8', '#9a9484', 0.45, 0.62), bv=0.006, sh=0.35)
    for x in (-0.12, 0.12, 0.88, 1.12):
        shp(cv, union(rect(x - 0.045, 0.40, x + 0.045, 0.62), merlons(x - 0.05, x + 0.05, 0.40, 0.022, 0.025, 0.012)), hgrad('#e0dccc', '#8a8476', x - 0.045, x + 0.045), bv=0.008, sh=0.4, grad=0)
    white_tower(cv, 0.50, 0.50, 0.80)
    # outer curtain wall with round towers and the water gate
    shp(cv, union(rect(XMIN - 0.1, 0.60, XMAX + 0.1, 0.72), merlons(XMIN - 0.1, XMAX + 0.1, 0.60, 0.022, 0.022, 0.014)), vgrad('#c8c0ac', '#8a8270', 0.58, 0.72), bv=0.006, sh=0.4)
    for x in (-0.20, 0.02, 0.62, 0.84, 1.10):
        tm = union(rect(x - 0.05, 0.56, x + 0.05, 0.74), ell(x, 0.74, 0.05, 0.02))
        shp(cv, union(tm, merlons(x - 0.055, x + 0.055, 0.56, 0.02, 0.022, 0.012)), hgrad('#e6e0d0', '#8a8476', x - 0.05, x + 0.05), bv=0.012, sh=0.4, grad=0)
        det(cv, rect(x - 0.006, 0.60, x + 0.006, 0.65), '#2a2a32', depth=-1)
    gx = 0.30
    shp(cv, union(rect(gx - 0.12, 0.52, gx + 0.12, 0.76), merlons(gx - 0.125, gx + 0.125, 0.52, 0.025, 0.025, 0.015)), vgrad('#e0dac8', '#8a8476', 0.5, 0.76), bv=0.008, sh=0.45)
    for sx in (-1, 1):
        shp(cv, rect(gx + sx * 0.12 - 0.025, 0.47, gx + sx * 0.12 + 0.025, 0.76), hgrad('#eee8d8', '#8a8476', gx + sx * 0.12 - 0.025, gx + sx * 0.12 + 0.025), bv=0.008, sh=0.35, grad=0)
        shp(cv, poly([(gx + sx * 0.12 - 0.03, 0.475), (gx + sx * 0.12, 0.43), (gx + sx * 0.12 + 0.03, 0.475)]), '#5a5e66', bv=0.006, sh=0.2)
    wa = union(rect(gx - 0.07, 0.66, gx + 0.07, 0.80), ell(gx, 0.66, 0.07, 0.05))
    shp(cv, wa, vgrad('#1a1a1e', '#2a3a34', 0.6, 0.8), bv=0.008, depth=-1, gloss=0, sh=0, ol=0.6)
    det(cv, rects([(gx - 0.035 * k - 0.003, 0.62, gx - 0.035 * k + 0.003, 0.70) for k in (-1, 0, 1)]), '#3a3226', ol=0)
    # the wharf with guards in red
    shp(cv, rect(XMIN - 0.1, 0.735, XMAX + 0.1, 0.80), vgrad('#a8a090', '#6a645a', 0.735, 0.8), bv=0.006, sh=0.3)
    cv.mul(rects([(XMIN - 0.1, 0.76, XMAX + 0.1, 0.763)]), 0.3)
    for x in (0.08, 0.14, 0.52, 0.58, 0.96, 1.16, -0.14):
        h, (hx, hy), hr = person(cv, x, 0.745, 0.12, d=1 if x < 0.5 else -1, coat='#c0201a', legs='#2a2a30', skin='#e0b08a', hair='#3a2a1c', arm=(5, 10))
        cv.over('#3a3a3a', line([(x + 0.018, 0.75), (x + 0.018, 0.61)], 0.003))
        cv.over('#c8ccd4', poly([(x + 0.012, 0.615), (x + 0.018, 0.60), (x + 0.024, 0.615)]))
    # boats and the royal barge
    shp(cv, poly([(0.50, 0.86), (0.98, 0.86), (1.02, 0.83), (0.96, 0.90), (0.54, 0.90)]), vgrad('#8a2a1e', '#4a120c', 0.83, 0.9), bv=0.008, gloss=0.3, sh=0.3)
    shp(cv, poly([(0.62, 0.86), (0.66, 0.80), (0.84, 0.80), (0.88, 0.86)]), vgrad('#d8302a', '#8a1410', 0.8, 0.86), bv=0.006, gloss=0.3, sh=0.3)
    cv.over('#f0c040', rects([(0.62 + 0.02 * k, 0.80, 0.63 + 0.02 * k, 0.86) for k in range(0, 13, 2)]) * poly([(0.62, 0.86), (0.66, 0.80), (0.84, 0.80), (0.88, 0.86)]) * 0.7)
    cv.over('#c8a878', lines([((0.56 + 0.05 * k, 0.88), (0.53 + 0.05 * k, 0.95)) for k in range(9)], 0.004))
    for (x, s) in ((0.10, 0.18), (-0.15, 0.16), (1.14, 0.14)):
        shp(cv, poly([(x - s / 2, 0.90), (x + s / 2, 0.90), (x + s * 0.4, 0.93), (x - s * 0.4, 0.93)]), '#5a4434', bv=0.004, sh=0.3)
        heads_row(cv, [(x - s * 0.25 + s * 0.2 * k, 0.875, 0.012, '#6a5a4a', '#e0b08a', '#3a2a1c') for k in range(3)])
    cv.over('#141414', lines([((0.36, 0.14), (0.375, 0.13), (0.39, 0.14)), ((0.62, 0.10), (0.635, 0.09), (0.65, 0.10)), ((0.70, 0.20), (0.712, 0.19), (0.724, 0.20))], 0.005))
    return fin(cv, 'gold', 'gold')


def barrel_end(cv, x, y, r, oak='#9a6232'):
    shp(cv, ell(x, y, r), rgrad(x - r * 0.3, y - r * 0.3, r * 1.4, lighten(oak, 0.2), darken(oak, 0.4)), bv=r * 0.2, gloss=0.3, sh=0.45, ol=0.6)
    det(cv, ring(x, y, r * 0.86, r * 0.86, r * 0.1), '#3a3a40', gloss=0.5, ol=0.3)
    cv.mul(lines([((x - r * 0.75, y + r * k), (x + r * 0.75, y + r * k)) for k in (-0.4, 0.0, 0.4)], mw(0.004, 0.002)) * ell(x, y, r * 0.8), 0.3)
    det(cv, ell(x + r * 0.15, y + r * 0.35, r * 0.08), '#2a1a0e', depth=-1)


@reg
def hz_frontier_magazine():
    cv = Canvas(81212)
    cv.fill(vgrad('#3a1a12', '#5a2a1a', 0.0, 0.8))
    cv.mul(bricks(0.0, 0.0, 0.08, 0.035, 0.003), 0.35)
    door = union(rect(0.44, 0.36, 0.56, 0.74), ell(0.50, 0.36, 0.06))
    cv.over(vgrad('#fff0c8', '#e8c890', 0.3, 0.74), door)
    halo(cv, 0.5, 0.55, 0.55, '#ffd890', 0.35)
    vault = union(*[arc(0.5, 0.48, 0.55 - 0.08 * k, 0.40 - 0.06 * k, 180, 360, mw(0.03, 0.018)) for k in range(3)])
    shp(cv, vault, '#8a4430', bv=0.01, gloss=0.2, sh=0.4, ol=0.55)
    ground(cv, 0.74, '#8a7a68', '#3a3028', rough=0.2)
    cv.mul(lines([((-0.1, 0.80), (1.1, 0.80)), ((-0.1, 0.88), (1.1, 0.88))] + [((x, 0.74), (x - 0.05, 1.0)) for x in np.arange(0.0, 1.1, 0.14)], mw(0.004, 0.002)) * band(0.74, 1.1), 0.35)
    for (x, y) in ((0.15, 0.80), (0.37, 0.80), (0.59, 0.80)):
        barrel_end(cv, x, y, 0.11)
    for (x, y) in ((0.26, 0.60), (0.48, 0.60)):
        barrel_end(cv, x, y, 0.11)
    barrel_end(cv, 0.37, 0.40, 0.10)
    sacks = [(0.82, 0.88, 0.10), (0.94, 0.86, 0.09), (0.86, 0.72, 0.09), (0.76, 0.76, 0.08)]
    for (x, y, s) in sacks:
        shp(cv, ell(x, y, s, s * 0.75), vgrad('#f4f0e4', '#b8b0a0', y - s, y + s), bv=s * 0.4, gloss=0.15, sh=0.45, ol=0.6)
        cv.mul(lines([((x - s * 0.5, y - s * 0.2), (x + s * 0.4, y - s * 0.3))], mw(0.004, 0.002)), 0.2)
    # the musket propped against the sacks
    stock = poly([(0.66, 0.97), (0.70, 0.95), (0.735, 0.70), (0.725, 0.69)])
    shp(cv, stock, vgrad('#9a5a2a', '#5a2e12', 0.69, 0.97), bv=0.006, gloss=0.4, sh=0.45, ol=0.6)
    shp(cv, line([(0.728, 0.70), (0.80, 0.18)], mw(0.014, 0.007)), hgrad('#d0d4da', '#5a5e66', 0.72, 0.80), bv=0.004, gloss=0.8, sh=0.4, ol=0.6)
    shp(cv, rect(0.705, 0.74, 0.735, 0.77), '#8a8e96', bv=0.004, gloss=0.6, sh=0.2)
    return fin(cv, 'bronze')


def palmanova(cv, cx, cy, R, sy, rng, roofs=True, gate=False):
    pts = fort_pts(cx, cy, R, 9, kc=0.80, ks=0.86, w1=0.13, w2=0.16, sy=sy)
    pitch = 40.0
    shp(cv, poly(scaled(pts, cx, cy, 1.30)), '#8ab060', bv=0.01, gloss=0.05, sh=0.25, ol=0.35)
    moat = poly(scaled(pts, cx, cy, 1.17))
    cv.over(vgrad('#6aa0c8', '#3a6a94', cy - R * sy, cy + R * sy), moat)
    cv.add('#ffffff', edge(moat, mw(0.008, 0.003)) * 0.25)
    rav = []
    for i in range(9):
        a = math.radians(-90 + (i + 0.5) * pitch)
        al, ar = a - math.radians(7), a + math.radians(7)
        rav.append([(cx + R * 0.88 * math.cos(al), cy + R * 0.88 * sy * math.sin(al)), (cx + R * 1.12 * math.cos(a), cy + R * 1.12 * sy * math.sin(a)),
                    (cx + R * 0.88 * math.cos(ar), cy + R * 0.88 * sy * math.sin(ar))])
    shp(cv, polys(rav), '#7aa84a', bv=0.006, gloss=0.1, sh=0.3, ol=0.5)
    outer = poly(pts)
    shp(cv, outer, '#b05a3a', bv=0.008, gloss=0.15, sh=0.4, ol=0.6)
    top = poly(scaled(pts, cx, cy, 0.95))
    shp(cv, top, vgrad('#8ac05a', '#4a7a2a', cy - R * sy, cy + R * sy), bv=mw(0.02, 0.012), gloss=0.15, sh=0, ol=0.4)
    town = poly(scaled(pts, cx, cy, 0.78))
    cv.over('#d8c49a', town)
    hexr = R * 0.15
    hexp = [(cx + hexr * math.cos(math.radians(60 * k)), cy + hexr * sy * math.sin(math.radians(60 * k))) for k in range(6)]
    st = []
    for k in range(18):
        a = math.radians(-90 + 20 * k)
        st.append(((cx + hexr * math.cos(a), cy + hexr * sy * math.sin(a)), (cx + R * 0.80 * math.cos(a), cy + R * 0.80 * sy * math.sin(a))))
    rings_ = [[(cx + R * f * math.cos(math.radians(a)), cy + R * f * sy * math.sin(math.radians(a))) for a in range(0, 361, 10)] for f in (0.33, 0.52, 0.68)]
    sm = union(lines(st, mw(0.010, 0.005) if sy > 0.7 else mw(0.008, 0.0035)), lines(rings_, mw(0.008, 0.003)))
    if roofs:
        n = noise(rng, 30, 2)
        blocks = clip01(town - sm - poly(scaled(hexp, cx, cy, 1.25)))
        rc = clip01(full3('#b8503a') * (0.8 + 0.4 * n[..., None]))
        cv.over(rc, blocks * 0.95)
        cv.mul(clip01(shift(blocks, 0.003, 0.004) - blocks), 0.4)
    cv.over('#efe6d0', sm * town)
    shp(cv, poly(hexp), '#f2ead8', bv=0.004, gloss=0.1, sh=0, ol=0.4)
    glowdot(cv, cx, cy, mw(0.010, 0.004), '#ffffff', 1.5, 0.5)
    shp(cv, rect(cx - mw(0.004, 0.0015), cy - R * 0.10, cx + mw(0.004, 0.0015), cy), '#3a3a3a', bv=0.001, sh=0.2)
    return pts


@wonder
def hz_palmanova():
    cv = Canvas(81213)
    rng = cv.rng
    if ICON:
        cv.fill(vgrad('#6a9a4a', '#4a7a32', 0.0, 1.0))
        n = noise(rng, 6, 2)
        cv.over('#9aba5a', clip01((n - 0.5) * 3) * 0.5)
        cv.mul(lines([((x, 0.0), (x + 0.2, 1.0)) for x in np.arange(-0.2, 1.1, 0.13)], 0.004), 0.15)
        palmanova(cv, 0.53, 0.55, 0.37, 0.92, rng)
        return fin(cv, 'gold', 'gold')
    cv.fill(vgrad('#8aa8c8', '#e8eae0', 0.0, 0.12))
    for (x, h) in ((-0.15, 0.06), (0.1, 0.08), (0.35, 0.07), (0.6, 0.09), (0.85, 0.07), (1.1, 0.08)):
        cv.over('#a8b4c4', poly([(x - 0.2, 0.12), (x, 0.12 - h), (x + 0.2, 0.12)], soft=2) * 0.8)
        cv.over('#ffffff', poly([(x - 0.05, 0.12 - h * 0.75), (x, 0.12 - h), (x + 0.05, 0.12 - h * 0.75)], soft=2) * 0.6)
    plain = band(0.11, 1.1)
    cv.over(vgrad('#9ab86a', '#4a7a2e', 0.11, 1.0), plain)
    for k in range(40):
        x, y = randx(rng), 0.13 + 0.85 * rng.random()
        w_ = 0.05 + 0.1 * rng.random()
        cv.over(['#a8c070', '#7aa04a', '#c0b870'][k % 3], poly([(x, y), (x + w_, y + 0.005), (x + w_ - 0.03, y + w_ * 0.4), (x - 0.03, y + w_ * 0.4)]) * 0.4)
    cv.over('#c8c0a0', band(0.11, 0.14) * 0.4)
    cx, cy, R, sy = 0.5, 0.44, 0.60, 0.46
    palmanova(cv, cx, cy, R, sy, rng)
    gy = cy + R * 0.80 * sy
    road = poly([(cx - 0.025, gy + 0.02), (cx + 0.025, gy + 0.02), (cx + 0.08, 1.05), (cx - 0.08, 1.05)])
    cv.over('#d8c8a0', road)
    shp(cv, rect(cx - 0.03, gy + 0.03, cx + 0.03, gy + 0.10), '#c8b490', bv=0.004, sh=0.3)
    gt = union(rect(cx - 0.06, gy - 0.045, cx + 0.06, gy + 0.03), poly([(cx - 0.065, gy - 0.045), (cx, gy - 0.075), (cx + 0.065, gy - 0.045)]))
    shp(cv, gt, vgrad('#fbf6ea', '#c8c0aa', gy - 0.075, gy + 0.03), bv=0.006, gloss=0.2, sh=0.45, ol=0.6)
    det(cv, union(rect(cx - 0.02, gy - 0.01, cx + 0.02, gy + 0.03), ell(cx, gy - 0.01, 0.02)), '#2a2420', depth=-1, ol=0.4)
    det(cv, rects([(cx - 0.05, gy - 0.04, cx - 0.04, gy + 0.03), (cx + 0.04, gy - 0.04, cx + 0.05, gy + 0.03)]), '#e8e0cc', ol=0.3)
    # Venetian soldiers march in under the winged-lion banner
    for k in range(9):
        y = 0.97 - k * 0.028
        s = 0.075 - k * 0.0035
        for sx in (-1, 1):
            x = cx + sx * (0.022 + 0.004 * (9 - k) * 0.5)
            h, (hx, hy), hr = person(cv, x, y, s, d=-1 if sx > 0 else 1, coat='#a8201a', legs='#2a2a34', skin='#e0b08a', hair='#3a2a1c', arm=(5, 5), sh=0.15)
            cv.over('#c8ccd4', line([(x + sx * s * 0.12, y - s * 0.4), (x + sx * s * 0.12, y - s * 1.35)], max(0.002, s * 0.03)))
    shp(cv, rect(cx + 0.03, 0.70, cx + 0.034, 0.86), '#3a2a1a', bv=0.001, sh=0.2)
    fl = poly([(cx + 0.034, 0.70), (cx + 0.11, 0.705), (cx + 0.10, 0.74), (cx + 0.034, 0.745)])
    shp(cv, fl, vgrad('#c8201a', '#8a100c', 0.70, 0.745), bv=0.004, gloss=0.3, sh=0.3, ol=0.5)
    det(cv, ell(cx + 0.07, 0.722, 0.016, 0.012), '#f0c040', gloss=0.6)
    for (x, y) in ((-0.15, 0.80), (-0.05, 0.90), (1.08, 0.85), (1.18, 0.72), (0.12, 0.92), (0.86, 0.94), (-0.20, 0.55), (1.20, 0.50)):
        poplar(cv, x, y, 0.16, col='#3a6a2a')
    return fin(cv, 'gold', 'gold')


@wonder
def hz_capstone_wall():
    cv = Canvas(81214)
    if ICON:
        bg(cv, '#5a3a24', '#140a04', cy=0.45)
        c = (0.52, 0.52)
        A = 4
        board = poly(rp([(0.07, 0.10), (0.95, 0.10), (0.95, 0.94), (0.07, 0.94)], A, c))
        g = grain_h(cv, 0.06, 0.003)
        shp(cv, board, clip01(vgrad('#d8a868', '#9a6a34', 0.1, 0.94) * (0.85 + 0.25 * g[..., None])), bv=0.02, gloss=0.25, sh=0.55, ol=0.65)
        paper = poly(rp([(0.14, 0.16), (0.88, 0.16), (0.88, 0.88), (0.14, 0.88)], A - 2, c))
        shp(cv, paper, vgrad('#fbf3dc', '#e0d0a8', 0.16, 0.88), bv=0.008, gloss=0.05, sh=0.4, ol=0.5)
        fx, fy, R = 0.52, 0.53, 0.27
        pts = rp(fort_pts(fx, fy, R, 6, kc=0.74, ks=0.80, w1=0.15, w2=0.18), A - 2, c)
        cv.over('#7ab0d8', poly(scaled(pts, fx, fy, 1.18)) * paper * 0.55)
        ol_ = [pts + [pts[0]], scaled(pts, fx, fy, 1.18) + [scaled(pts, fx, fy, 1.18)[0]], scaled(pts, fx, fy, 0.8) + [scaled(pts, fx, fy, 0.8)[0]]]
        cv.over('#1a1410', lines(ol_, mw(0.010, 0.005)) * 0.85)
        cv.over('#6a5a40', lines([((fx, fy), p) for p in pts[2::5]], mw(0.004, 0.002)) * 0.5)
        cv.over('#b8402a', poly(scaled(pts, fx, fy, 0.8)) * 0.15)
        cv.over('#c8a040', ells([rp([(x, y)], 0, c)[0] + (0.014, 0.014) for (x, y) in ((0.17, 0.19), (0.85, 0.19), (0.17, 0.85), (0.85, 0.85))]) * 0.95)
        dividers(cv, (0.40, 0.30), 70, 0.40, 13, '#e8c060')
        quill(cv, (0.92, 0.50), (0.60, 0.92), 0.045, vane='#f4f0e8')
        return fin(cv, 'silver', 'silver')
    # the drawing hall of the Ecole du Genie at Mezieres
    cv.fill(vgrad('#efe6d2', '#c8b898', 0.0, 0.62))
    for (x0, x1) in ((-0.22, -0.06), (0.06, 0.24), (0.76, 0.94), (1.06, 1.22)):
        win = rect(x0, 0.08, x1, 0.56)
        cv.over(vgrad('#8ab4e0', '#e0ecf4', 0.08, 0.40), win)
        cv.over(vgrad('#7aa84a', '#4a7a2a', 0.36, 0.56), poly([(x0, 0.42), (x0 + (x1 - x0) * 0.5, 0.38), (x1, 0.42), (x1, 0.56), (x0, 0.56)]) * win)
        cv.over('#b05a3a', poly([(x0, 0.45), (x0 + (x1 - x0) * 0.6, 0.40), (x1, 0.44), (x1, 0.47), (x0 + (x1 - x0) * 0.6, 0.43), (x0, 0.48)]) * win)
        cv.over('#4a7ab0', rect(x0, 0.50, x1, 0.53) * win)
        shp(cv, sub(rect(x0 - 0.012, 0.07, x1 + 0.012, 0.57), win), '#f4eee0', bv=0.004, sh=0.35)
        det(cv, rects([((x0 + x1) / 2 - 0.004, 0.08, (x0 + x1) / 2 + 0.004, 0.56), (x0, 0.24, x1, 0.247), (x0, 0.40, x1, 0.407)]), '#f4eee0', ol=0.3)
    g = grain_v(cv, 0.06, 0.002)
    cv.over(clip01(vgrad('#8a5a30', '#4a2c14', 0.58, 0.72) * (0.85 + 0.3 * g[..., None])), band(0.58, 0.72))
    cv.over(vgrad('#7a5a3a', '#3a2814', 0.72, 1.0), band(0.72, 1.1))
    # the wall chart of the projection
    ch = rect(0.34, 0.10, 0.66, 0.44)
    shp(cv, ch, '#fbf6e6', bv=0.004, gloss=0.05, sh=0.4, ol=0.6)
    cl = [[(0.38, 0.38), (0.48, 0.38), (0.48, 0.28), (0.38, 0.28), (0.38, 0.38)], [(0.42, 0.24), (0.52, 0.24), (0.52, 0.14), (0.42, 0.14), (0.42, 0.24)],
          [(0.38, 0.28), (0.42, 0.24)], [(0.48, 0.28), (0.52, 0.24)], [(0.48, 0.38), (0.52, 0.34), (0.52, 0.24)],
          [(0.34, 0.26), (0.66, 0.26)], [(0.56, 0.38), (0.62, 0.16)], [(0.56, 0.16), (0.62, 0.38)]]
    cv.over('#2a2420', lines(cl, 0.003) * 0.85)
    cv.over('#b8402a', ring(0.59, 0.27, 0.035, 0.06, 0.003) * 0.8)
    # the professor points
    h, (hx, hy), hr = person(cv, 0.29, 0.70, 0.36, d=1, coat='#2a2a30', legs='#1a1a1e', skin='#e8b890', hair=None, wig=True, arm=(130, 140), arm2=(10, 20))
    shp(cv, line([h, (0.38, 0.30)], 0.004), '#3a2a1a', bv=0.001, sh=0.1)
    # drawing tables with officers in blue coats
    for (x, d) in ((0.12, 1), (0.50, -1), (0.86, -1), (-0.16, 1), (1.16, -1)):
        tx = x + d * 0.08
        person(cv, x, 0.80, 0.30, d=d, coat='#2a4a9a', legs='#e8e0cc', skin='#e8b890', hair=None, wig=True, arm=(70, 100), arm2=(60, 90), lean=0.5)
        tt = poly([(tx - 0.07, 0.66), (tx + 0.07, 0.64), (tx + 0.08, 0.68), (tx - 0.06, 0.70)])
        shp(cv, tt, '#f4ecd4', bv=0.004, gloss=0.1, sh=0.35, ol=0.55)
        cv.over('#3a3028', lines([fort_pts(tx, 0.67, 0.025, 5, sy=0.4) + [fort_pts(tx, 0.67, 0.025, 5, sy=0.4)[0]]], 0.002) * 0.8)
        shp(cv, rects([(tx - 0.055, 0.70, tx - 0.045, 0.80), (tx + 0.045, 0.69, tx + 0.055, 0.80)]), '#5a3a1e', bv=0.002, sh=0.3)
    # the model of a bastioned fort in the foreground
    shp(cv, rect(0.16, 0.86, 0.84, 0.90), '#6a4020', bv=0.006, gloss=0.4, sh=0.45)
    cv.over(vgrad('#4a2a12', '#1a0e04', 0.9, 1.0), rect(0.18, 0.90, 0.82, 1.05))
    mp = fort_pts(0.50, 0.835, 0.27, 6, kc=0.74, ks=0.80, w1=0.15, w2=0.18, sy=0.28)
    shp(cv, poly(scaled(mp, 0.50, 0.835, 1.15)), '#5a8ab0', bv=0.004, sh=0.3, ol=0.5)
    wallm = clip01(poly(mp) - shift(poly(mp), 0, 0.02))
    shp(cv, shift(poly(mp), 0, 0.012), '#8a8478', bv=0.004, sh=0.2, ol=0.5)
    shp(cv, poly(mp), '#7aa84a', bv=0.008, gloss=0.15, sh=0, ol=0.5)
    shp(cv, poly(scaled(mp, 0.50, 0.835, 0.72)), '#d8c49a', bv=0.004, depth=-1, sh=0, ol=0.4)
    shp(cv, rects([(0.46, 0.815, 0.49, 0.83), (0.51, 0.82, 0.54, 0.835)]), '#b84a32', bv=0.003, sh=0.2, ol=0.4)
    return fin(cv, 'silver', 'silver')


@reg
def hz_observer_corps_post():
    cv = Canvas(81215)
    sky(cv, '#3a7ccc', '#d8eaf6', 0.66, clouds=0.45)
    K.hills(cv, 0.66, '#7a9a6a', 0.03)
    crest = poly(bez((-0.1, 0.84), (0.5, 0.60), (1.1, 0.80), 16) + [(1.1, 1.1), (-0.1, 1.1)])
    shp(cv, crest, vgrad('#8aa05a', '#4a6030', 0.62, 1.0), bv=0.02, gloss=0.1, sh=0.3)
    plane = union(ell(0.76, 0.20, 0.07, 0.012), poly([(0.70, 0.19), (0.84, 0.185), (0.84, 0.205), (0.70, 0.21)]) * 0,
                  poly([(0.745, 0.20), (0.78, 0.13), (0.795, 0.13), (0.775, 0.20), (0.795, 0.27), (0.78, 0.27)]),
                  poly([(0.82, 0.195), (0.84, 0.17), (0.848, 0.17), (0.838, 0.20), (0.848, 0.23), (0.84, 0.23)]))
    shp(cv, plane, '#1a1c22', bv=0.004, gloss=0.3, sh=0, ol=0.4)
    rows = []
    for r, (y, n, x0, x1) in enumerate(((0.70, 7, 0.06, 0.94), (0.635, 7, 0.10, 0.90), (0.57, 6, 0.14, 0.86))):
        w = (x1 - x0) / n
        for i in range(n):
            x = x0 + (i + 0.5 * (r % 2)) * w
            if x + w * 0.5 > x1 + 0.03:
                continue
            rows.append((x + w / 2, y + 0.03, w * 0.52, 0.04))
    for k in range(0, len(rows)):
        x, y, rx, ry = rows[k]
        shp(cv, ell(x, y, rx, ry), vgrad('#d8c8a0', '#8a7a52', y - ry, y + ry), bv=0.02, gloss=0.15, sh=0.35, ol=0.55)
    # the binoculars on their stand, seen almost end-on, and the field telephone
    shp(cv, union(rect(0.425, 0.46, 0.445, 0.60), poly([(0.38, 0.62), (0.43, 0.58), (0.44, 0.58), (0.49, 0.62)])), '#3a3a3e', bv=0.004, gloss=0.4, sh=0.35)
    for x in (0.355, 0.515):
        shp(cv, union(rrect(x - 0.065, 0.30, x + 0.065, 0.44, 0.03), ell(x, 0.44, 0.075, 0.075)), vgrad('#4a4a52', '#0c0c10', 0.28, 0.52), bv=0.03, gloss=0.6, sh=0.45, ol=0.65)
        det(cv, ell(x, 0.44, 0.052, 0.052), rgrad(x - 0.015, 0.425, 0.07, '#8ac0e8', '#1a3a6a'), bv=0.015, gloss=0.9, ol=0.6)
        cv.add('#ffffff', ell(x - 0.018, 0.425, 0.014, 0.01, soft=1.5) * 0.8)
    shp(cv, rect(0.42, 0.36, 0.45, 0.42), '#2a2a2e', bv=0.006, gloss=0.5, sh=0.2)
    shp(cv, rrect(0.62, 0.44, 0.82, 0.58, 0.015), vgrad('#8a8a52', '#4a4a2a', 0.44, 0.58), bv=0.014, gloss=0.25, sh=0.45, ol=0.65)
    det(cv, rect(0.62, 0.44, 0.82, 0.47), '#3a3a20', ol=0.3)
    shp(cv, union(line([(0.82, 0.51), (0.86, 0.51), (0.86, 0.47)], mw(0.014, 0.007)), ell(0.86, 0.465, 0.014)), '#2a2a2e', bv=0.004, gloss=0.6, sh=0.25)
    hs = union(line([(0.645, 0.395), (0.66, 0.37), (0.78, 0.37), (0.795, 0.395)], mw(0.026, 0.013)), ell(0.645, 0.405, 0.03, 0.022), ell(0.795, 0.405, 0.03, 0.022))
    shp(cv, hs, vgrad('#3a3a40', '#08080a', 0.35, 0.43), bv=0.012, gloss=0.7, sh=0.45, ol=0.65)
    shp(cv, line(bez((0.64, 0.42), (0.58, 0.54), (0.63, 0.60), 10), mw(0.010, 0.005)), '#1a1a1e', bv=0.002, sh=0.2)
    return fin(cv, 'steel')


@reg
def hz_sector_operations_room():
    cv = Canvas(81216)
    g = grain_h(cv, 0.05, 0.003)
    cv.fill(clip01(vgrad('#7a4a24', '#3a1e0c', 0.0, 1.0) * (0.8 + 0.35 * g[..., None])))
    mp = rect(0.07, 0.07, 0.93, 0.93)
    cv.over('#7a9ab0', mp)
    land = poly([(0.07, 0.30), (0.25, 0.34), (0.38, 0.30), (0.46, 0.40), (0.60, 0.44), (0.66, 0.56), (0.80, 0.62), (0.93, 0.66), (0.93, 0.93), (0.07, 0.93)])
    cv.over(vgrad('#8ab060', '#6a9048', 0.3, 0.93), land * mp)
    cv.mul(edge(land * mp, 0.006), 0.4)
    cv.mul(lines([((x, 0.07), (x, 0.93)) for x in np.arange(0.07, 0.94, 0.0717)] + [((0.07, y), (0.93, y)) for y in np.arange(0.07, 0.94, 0.0717)], mw(0.004, 0.002)) * mp, 0.3)
    shp(cv, sub(rect(0.04, 0.04, 0.96, 0.96), mp), '#5a3418', bv=0.012, gloss=0.4, sh=0.4)
    rng = cv.rng
    marks = [(0.24, 0.18, '#c02a20'), (0.38, 0.14, '#1a1a1a'), (0.62, 0.22, '#c02a20'), (0.74, 0.34, '#e8c030'), (0.30, 0.56, '#1a1a1a'), (0.52, 0.66, '#c02a20')]
    for (x, y, c) in marks:
        box(cv, x - 0.045, x + 0.045, y, 0.035, 0.0, 0.0, '#c8a070', vgrad('#b8905a', '#7a5a30', y, y + 0.035), bv=0.006, sh=0.4)
        det(cv, rect(x - 0.04, y - 0.045, x + 0.04, y), c, bv=0.006, gloss=0.4, ol=0.5)
        det(cv, rects([(x - 0.03 + 0.022 * k, y - 0.035, x - 0.018 + 0.022 * k, y - 0.012) for k in range(3)]), '#f4f0e4', ol=0)
    # the croupier rake and the plotter's arm
    hx, hy = 0.47, 0.46
    shp(cv, line([(1.05, 1.05), (hx + 0.03, hy + 0.04)], mw(0.022, 0.012)), hgrad('#d8a868', '#8a5a2a', 0.4, 1.0), bv=0.006, gloss=0.4, sh=0.45, ol=0.6)
    head = rot(rect(hx - 0.09, hy - 0.012, hx + 0.09, hy + 0.012), -45, hx + 0.03, hy + 0.04)
    shp(cv, shift(head, 0.02, 0.02), '#a8783a', bv=0.006, gloss=0.4, sh=0.45, ol=0.6)
    box(cv, hx - 0.06, hx + 0.03, hy - 0.02, 0.035, 0.0, 0.0, '#c8a070', '#9a7040', bv=0.006, sh=0.4)
    det(cv, rect(hx - 0.055, hy - 0.065, hx + 0.025, hy - 0.02), '#c02a20', bv=0.006, gloss=0.4, ol=0.5)
    sleeve = poly([(0.80, 0.80), (0.86, 0.75), (1.1, 0.95), (1.1, 1.1), (0.98, 1.1)])
    shp(cv, sleeve, vgrad('#4a6aa0', '#24365a', 0.75, 1.0), bv=0.02, gloss=0.2, sh=0.5, ol=0.6)
    shp(cv, ell(0.81, 0.79, 0.035, 0.03), '#e8b890', bv=0.012, gloss=0.2, sh=0.3, ol=0.55)
    return fin(cv, 'steel')


@wonder
def hz_cheyenne_mountain_complex():
    cv = Canvas(81217)
    rng = cv.rng
    if ICON:
        sky(cv, '#4a7ab8', '#d8e4ee', 0.3, clouds=0.2)
        mtn = poly([(-0.1, 0.30), (0.2, 0.14), (0.45, 0.20), (0.7, 0.08), (1.1, 0.22), (1.1, 1.1), (-0.1, 1.1)])
        n = noise(rng, 14, 3)
        shp(cv, mtn, clip01(vgrad('#a09c98', '#5a5654', 0.08, 1.0) * (0.8 + 0.35 * n[..., None])), bv=0.03, gloss=0.1, sh=0.3, ol=0.55)
        cv.over('#f4f6f8', poly([(0.62, 0.12), (0.7, 0.08), (0.80, 0.12), (0.74, 0.14), (0.68, 0.13)]) * 0.9)
        cv.mul(lines([((x, 0.2), (x + 0.1, 0.9)) for x in np.arange(-0.1, 1.1, 0.11)], 0.006) * mtn, 0.12)
        port = union(rect(0.20, 0.42, 0.80, 0.94), ell(0.50, 0.42, 0.30, 0.18))
        shp(cv, sub(union(rect(0.16, 0.38, 0.84, 0.94), ell(0.50, 0.40, 0.34, 0.22)), port), vgrad('#d8d4cc', '#8a867e', 0.2, 0.94), bv=0.02, gloss=0.2, sh=0.5, ol=0.6)
        cv.over(vgrad('#2a2a2c', '#0c0c0e', 0.25, 0.94), port)
        tun = union(rect(0.30, 0.50, 0.70, 0.94), ell(0.50, 0.50, 0.20, 0.13))
        cv.over(vgrad('#3a3836', '#1a1918', 0.36, 0.94), tun)
        cv.mul(clip01((np.abs(XN - 0.5) - 0.12) * 4) * tun, 0.4)
        halo(cv, 0.47, 0.64, 0.30, '#ffd070', 0.6)
        op = union(ell(0.47, 0.64, 0.13, 0.15))
        cv.over(vgrad('#fff0b0', '#e0a040', 0.5, 0.8), op)
        cv.add('#ffe8a0', poly([(0.40, 0.75), (0.56, 0.75), (0.66, 0.94), (0.34, 0.94)], soft=6) * 0.35)
        blast_disc(cv, 0.62, 0.64, 0.15, col='#9aa2ac', rx=0.06)
        shp(cv, rect(0.18, 0.92, 0.82, 0.98), '#6a6a68', bv=0.004, sh=0.2)
        for (x, b, s) in ((0.08, 0.96, 0.28), (0.92, 0.95, 0.30), (0.14, 0.98, 0.20)):
            pine(cv, x, b, s, col='#2a4a32')
        return fin(cv, 'silver', 'silver')
    # inside the mountain: the steel building on springs, the walkway, the blast door
    n = noise(rng, 10, 4)
    cv.fill(clip01(vgrad('#3a3836', '#1a1918', 0.0, 1.0) * (0.75 + 0.5 * n[..., None])))
    cave = union(rect(XMIN - 0.1, 0.20, XMAX + 0.1, 1.1), ell(0.5, 0.22, 0.95, 0.20))
    cv.over(clip01(vgrad('#6a6662', '#2a2826', 0.02, 0.9) * (0.75 + 0.5 * n[..., None])), cave)
    cv.add('#ffffff', ells([(x, y, 0.004, 0.004) for x in np.arange(-0.2, 1.25, 0.09) for y in (0.08, 0.16)]) * cave * 0.4)
    for x in (0.14, 0.86):
        shp(cv, line([(x, 0.0), (x, 0.08)], 0.003), '#1a1a1a', bv=0.001, sh=0)
        shp(cv, ell(x, 0.09, 0.03, 0.012), '#2a2a2a', bv=0.004, sh=0)
        halo(cv, x, 0.12, 0.35, '#ffe8b0', 0.3)
    # the building on its springs
    bx0, bx1, bt, bb = 0.38, 1.02, 0.18, 0.70
    for k in range(6):
        sx = bx0 + 0.04 + k * (bx1 - bx0 - 0.08) / 5.0
        coil = []
        for i in range(40):
            t = i / 39.0
            coil.append((sx + 0.018 * math.sin(t * 2 * math.pi * 5), bb + t * 0.12))
        shp(cv, line(coil, mw(0.012, 0.006)), hgrad('#c8ccd4', '#5a5e66', sx - 0.02, sx + 0.02), bv=0.003, gloss=0.7, sh=0.3, ol=0.5)
    shp(cv, rect(XMIN - 0.1, 0.82, XMAX + 0.1, 0.86), '#5a5652', bv=0.004, sh=0.3)
    bm = rect(bx0, bt, bx1, bb)
    shp(cv, bm, vgrad('#9aa2aa', '#5a6068', bt, bb), bv=0.008, gloss=0.3, sh=0.5, ol=0.6)
    cv.mul(rects([(bx0, bt + (bb - bt) * k / 3.0 - 0.003, bx1, bt + (bb - bt) * k / 3.0 + 0.003) for k in (1, 2)]), 0.4)
    wins = rects([(bx0 + 0.03 + 0.07 * i, bt + 0.04 + 0.17 * j, bx0 + 0.07 + 0.07 * i, bt + 0.10 + 0.17 * j) for i in range(9) for j in range(3)])
    cv.over('#ffe0a0', wins * bm * 0.75)
    od = rect(0.56, 0.52, 0.72, 0.70)
    cv.over('#06101e', od)
    mapm = poly([(0.58, 0.56), (0.63, 0.545), (0.69, 0.55), (0.70, 0.60), (0.66, 0.66), (0.62, 0.68), (0.60, 0.63), (0.585, 0.60)])
    cv.glow(mapm, '#3a8ae8', 0.02, 0.7)
    cv.over('#5ab0ff', mapm * 0.8)
    cv.add('#ffffff', lines([((0.58, 0.58), (0.70, 0.58)), ((0.58, 0.62), (0.70, 0.62)), ((0.62, 0.53), (0.62, 0.69)), ((0.66, 0.53), (0.66, 0.69))], 0.0015) * od * 0.3)
    # the walkway and the officers
    wk = poly([(XMIN - 0.1, 0.74), (0.56, 0.70), (0.56, 0.72), (XMIN - 0.1, 0.78)])
    shp(cv, wk, vgrad('#8a8e96', '#4a4e56', 0.70, 0.78), bv=0.004, gloss=0.4, sh=0.4)
    cv.over('#c8ccd4', lines([((XMIN - 0.1, 0.70), (0.56, 0.665)), ((XMIN - 0.1, 0.70), (XMIN - 0.1, 0.74))] + [((x, 0.70 - (x - XMIN) * 0.05), (x, 0.745 - (x - XMIN) * 0.05)) for x in np.arange(-0.2, 0.56, 0.06)], 0.003))
    for (x, d) in ((0.18, 1), (0.30, 1), (0.42, -1)):
        yb = 0.76 - (x - XMIN) * 0.05
        h, (hx, hy), hr = person(cv, x, yb, 0.20, d=d, coat='#3a5a9a', legs='#2a3a6a', skin='#e0b08a', hair='#3a2a1c', arm=(10, 30), stride=0.15)
        hat(cv, hx, hy, hr, 'peaked', '#2a3a6a', d)
    # the round blast door, a man thick
    dx, dy, dr = 0.02, 0.48, 0.24
    shp(cv, ell(dx + 0.04, dy, dr * 1.12, dr * 1.12), vgrad('#7a7672', '#3a3836', dy - dr, dy + dr), bv=0.03, gloss=0.2, sh=0.4, ol=0.6)
    cv.over('#0e0e0e', ell(dx + 0.04, dy, dr * 0.96, dr * 0.96))
    blast_disc(cv, dx - 0.13, dy, dr, col='#a8aeb6', rx=dr * 0.35, bolts=10)
    shp(cv, rect(dx - 0.13, dy - dr * 0.96, dx - 0.04, dy - dr * 0.88), '#6a7078', bv=0.004, sh=0.2)
    if WIDE:
        shp(cv, poly([(1.04, 0.86), (1.08, 0.40), (1.25, 0.36), (1.25, 0.86)]), vgrad('#5a5652', '#2a2826', 0.36, 0.86), bv=0.02, sh=0.3)
    return fin(cv, 'silver', 'silver')


@reg
def hz_missile_warning_radar():
    cv = Canvas(81218)
    sky(cv, '#6a727c', '#c8ccd0', 0.66, clouds=0.55, cl='#e4e6e8')
    moor = poly(bez((-0.1, 0.70), (0.5, 0.62), (1.1, 0.68), 12) + [(1.1, 1.1), (-0.1, 1.1)])
    n = noise(cv.rng, 12, 3)
    shp(cv, moor, clip01(vgrad('#7a5a6a', '#3a2a30', 0.62, 1.0) * (0.75 + 0.5 * n[..., None])), bv=0.01, gloss=0.05, sh=0.2, ol=0.4)
    cv.over('#8a7a4a', moor * clip01((noise(cv.rng, 18, 2) - 0.55) * 4) * 0.5)
    for (x, y, r) in ((0.19, 0.58, 0.15), (0.81, 0.58, 0.15), (0.50, 0.50, 0.22)):
        shp(cv, rect(x - r * 0.55, y + r * 0.7, x + r * 0.55, y + r * 1.15), vgrad('#b8b8b4', '#7a7a76', y + r * 0.7, y + r * 1.15), bv=0.008, sh=0.4, ol=0.55)
        cv.mul(blur(shift(ell(x, y, r), 0.02, 0.025), 0.02), 0.35)
        disc, lam = orb(cv, x, y, r, '#f6f6f4', light=(-0.6, -0.55, 0.6), amb=0.35, gamma=0.8)
        segs = []
        for k in range(-3, 4):
            yy = y + r * k / 4.0
            ww = r * math.sqrt(max(0.0, 1 - (k / 4.0) ** 2))
            segs.append(((x - ww, yy), (x + ww, yy)))
        for k in range(-3, 4):
            segs.append(((x + r * k / 4.0 - r * 0.25, y - r), (x + r * k / 4.0 + r * 0.25, y + r)))
            segs.append(((x + r * k / 4.0 + r * 0.25, y - r), (x + r * k / 4.0 - r * 0.25, y + r)))
        cv.mul(lines(segs, mw(0.004, 0.0018)) * disc, 0.12)
        shp(cv, outline_out(disc, mw(0.006, 0.003)), '#2a2a2e', bv=0, gloss=0, sh=0, ol=0)
    shp(cv, rect(0.30, 0.74, 0.70, 0.80), vgrad('#a8a8a4', '#6a6a66', 0.74, 0.8), bv=0.006, sh=0.4)
    cv.over('#5a5a5a', lines([((x, 0.82), (x, 0.86)) for x in np.arange(0.02, 1.0, 0.05)] + [((0.0, 0.83), (1.0, 0.83))], mw(0.004, 0.002)) * 0.6)
    return fin(cv, 'steel')


@reg
def hz_impact_warning_office():
    cv = Canvas(81219)
    cv.fill(vgrad('#1a1e2a', '#0a0c12', 0.0, 1.0))
    shp(cv, rect(-0.1, 0.80, 1.1, 1.1), vgrad('#5a4a3a', '#2a2018', 0.8, 1.0), bv=0.01, gloss=0.3, sh=0.3)
    shp(cv, union(rect(0.45, 0.70, 0.55, 0.82), ell(0.50, 0.83, 0.14, 0.03)), '#2a2c32', bv=0.008, gloss=0.4, sh=0.4)
    shp(cv, rrect(0.06, 0.08, 0.94, 0.74, 0.03), vgrad('#3a3e48', '#14161c', 0.08, 0.74), bv=0.02, gloss=0.4, sh=0.55, ol=0.65)
    sc = rect(0.10, 0.12, 0.90, 0.70)
    cv.over(vgrad('#081a3a', '#04102a', 0.12, 0.7), sc)
    cv.add('#1a4a8a', lines([((x, 0.12), (x, 0.70)) for x in np.arange(0.10, 0.91, 0.08)] + [((0.10, y), (0.90, y)) for y in np.arange(0.12, 0.71, 0.08)], mw(0.003, 0.0015)) * sc * 0.4)
    sx, sy = 0.47, 0.42
    halo(cv, sx, sy, 0.08, '#ffd060', 0.8)
    cv.over('#fff4c0', ell(sx, sy, mw(0.022, 0.01)))
    eo = ring(sx, sy, 0.17, 0.15, mw(0.010, 0.004))
    cv.over('#e8f0ff', eo * 0.9)
    ea = math.radians(150)
    ex, ey = sx + 0.17 * math.cos(ea), sy + 0.15 * math.sin(ea)
    cv.over('#3a8aff', ell(ex, ey, mw(0.026, 0.012)))
    cv.add('#ffffff', ell(ex, ey, mw(0.026, 0.012)) * 0.2)
    ao = rot(ring(sx + 0.12, sy + 0.02, 0.30, 0.10, mw(0.010, 0.004)), 22, sx + 0.12, sy + 0.02)
    dash = (np.sin((XN + YN) * 140) > -0.2).astype(np.float32)
    cv.over('#ffa040', ao * dash * sc * 0.95)
    P = rotf(sx + 0.12, sy + 0.02, 22)
    ax, ay = P(0.30 * math.cos(math.radians(158)), 0.10 * math.sin(math.radians(158)))
    glowdot(cv, ax, ay, mw(0.014, 0.006), '#ffb060', 2.5, 0.9)
    tri =poly([(0.81, 0.16), (0.87, 0.27), (0.75, 0.27)])
    cv.glow(tri, '#ff2a1a', 0.04, 0.9)
    shp(cv, tri, '#ff3a2a', bv=0.008, gloss=0.5, sh=0, ol=0.5)
    det(cv, poly([(0.81, 0.195), (0.84, 0.255), (0.78, 0.255)]), '#5a0a06', ol=0)
    cv.add('#3a6aaa', ell(0.5, 0.42, 0.5, 0.35, soft=10) * 0.06)
    shp(cv, rrect(0.18, 0.86, 0.82, 0.95, 0.01), '#2a2c32', bv=0.008, gloss=0.4, sh=0.45)
    cv.over('#4a4e58', rects([(0.20 + 0.04 * i, 0.875 + 0.025 * j, 0.23 + 0.04 * i, 0.893 + 0.025 * j) for i in range(15) for j in range(3)]) * 0.9)
    return fin(cv, 'steel')


def impactor(cv, x, y, s, folded=True, ang=0.0):
    """A small kinetic impactor: a gold-foil box with two solar wings (folded flat or opening)."""
    body = rot(rect(x - s * 0.5, y - s * 0.5, x + s * 0.5, y + s * 0.5), ang, x, y)
    if folded:
        wm = rot(union(rect(x - s * 0.62, y - s * 0.45, x - s * 0.52, y + s * 0.45), rect(x + s * 0.52, y - s * 0.45, x + s * 0.62, y + s * 0.45)), ang, x, y)
    else:
        wm = rot(union(rect(x - s * 1.7, y - s * 0.3, x - s * 0.55, y + s * 0.3), rect(x + s * 0.55, y - s * 0.3, x + s * 1.7, y + s * 0.3)), ang, x, y)
    shp(cv, wm, '#22357a', bv=0.004, gloss=0.6, sh=0, ol=0.6)
    if not folded:
        cv.over('#6a8ad8', rot(rects([(x - s * 1.7 + s * 0.2 * k, y - s * 0.3, x - s * 1.7 + s * 0.2 * k + 0.003, y + s * 0.3) for k in range(1, 6)] +
                                   [(x + s * 0.55 + s * 0.2 * k, y - s * 0.3, x + s * 0.55 + s * 0.2 * k + 0.003, y + s * 0.3) for k in range(1, 6)]), ang, x, y) * wm * 0.6)
    shp(cv, body, hgrad('#ffe28a', '#a8701a', x - s * 0.5, x + s * 0.5), bv=s * 0.15, gloss=0.8, sh=0, ol=0.6)
    cv.mul(rot(lines([((x - s * 0.4, y - s * 0.3), (x + s * 0.3, y + s * 0.4)), ((x - s * 0.3, y + s * 0.3), (x + s * 0.4, y - s * 0.2))], mw(0.004, 0.002)), ang, x, y) * body, 0.3)
    shp(cv, rot(ell(x, y - s * 0.62, s * 0.22, s * 0.1), ang, x, y), '#eef2f6', bv=0.004, gloss=0.6, sh=0, ol=0.5)


@reg
def hz_kinetic_impactor_yard():
    cv = Canvas(81220)
    cv.fill(vgrad('#020308', '#0a1028', 0.0, 1.0))
    starfield(cv, 140, 0.7, big=2)
    K.limb(cv, 'earth', y=0.90, r=1.1, cx=0.15)
    y0, y1 = 0.30, 0.58
    tr = []
    for yy in (y0, y1):
        tr.append(((0.0, yy), (1.0, yy - 0.04)))
    xs = np.arange(0.02, 1.0, 0.08)
    for x in xs:
        tr.append(((x, y0 - x * 0.04), (x, y1 - x * 0.04)))
    for i, x in enumerate(xs[:-1]):
        if i % 2 == 0:
            tr.append(((x, y0 - x * 0.04), (x + 0.08, y1 - (x + 0.08) * 0.04)))
    tm = lines(tr, mw(0.012, 0.005))
    shp(cv, tm, '#9aa2ae', bv=0.004, gloss=0.5, sh=0.3, ol=0.5)
    for x in (0.18, 0.40, 0.62):
        impactor(cv, x, (y0 + y1) / 2 - x * 0.04, 0.12)
    cv.over('#ffb030', rects([(0.80, 0.33 - 0.034, 0.86, 0.33 - 0.03), (0.80, 0.55 - 0.034, 0.86, 0.55 - 0.03)]) * 0.9)
    impactor(cv, 0.76, 0.78, 0.11, folded=False, ang=-12)
    cv.glow(ell(0.70, 0.86, 0.02), '#9fe8ff', 0.03, 0.9)
    cv.add('#d0f4ff', poly([(0.71, 0.85), (0.62, 0.95), (0.66, 0.97)], soft=4) * 0.4)
    return fin(cv, 'steel')


@reg
def hz_laser_ablation_station():
    cv = Canvas(81221)
    cv.fill(vgrad('#020308', '#0c1024', 0.0, 1.0))
    starfield(cv, 140, 0.7, big=2)
    K.limb(cv, 'moon', y=0.92, r=1.0, cx=0.8)
    rx, ry = 0.82, 0.20
    m = lump(cv, rx, ry, 0.07, col='#8a7c6c', light=(-0.6, 0.6), seed=13, rim=0.3, ang=25)
    tr = [((0.0, 0.86), (0.46, 0.60)), ((0.0, 0.94), (0.50, 0.66))]
    for k in range(9):
        t = k / 8.0
        a = (0.0 + 0.46 * t, 0.86 - 0.26 * t)
        b = (0.0 + 0.50 * t, 0.94 - 0.28 * t)
        tr.append((a, b))
        if k < 8:
            tr.append((a, (0.0 + 0.50 * (t + 0.125), 0.94 - 0.28 * (t + 0.125))))
    shp(cv, lines(tr, mw(0.012, 0.005)), '#a8b0ba', bv=0.004, gloss=0.5, sh=0.3, ol=0.5)
    shp(cv, rot(rrect(0.10, 0.74, 0.30, 0.82, 0.04), 28, 0.20, 0.78), vgrad('#f0f2f6', '#8a929e', 0.72, 0.84), bv=0.03, gloss=0.6, sh=0.4, ol=0.6)
    for (x, y) in ((0.30, 0.66), (0.20, 0.74)):
        shp(cv, rot(rect(x - 0.012, y - 0.12, x + 0.012, y), 28, x, y), '#e8ecf0', bv=0.004, gloss=0.4, sh=0.3, ol=0.5)
    Q = [(0.42, 0.44), (0.62, 0.40), (0.66, 0.60), (0.46, 0.64)]
    lenses = emitter_tiles(cv, Q, 4, 4, frame='#5a6270', tile='#b8c2ce', lens_r=mw(0.012, 0.005))
    cx_, cy_ = qpt(Q, 0.5, 0.5)
    red_beam(cv, (cx_, cy_), (rx - 0.03, ry + 0.03), mw(0.010, 0.004), 1.0)
    cv.glow(ell(rx - 0.04, ry + 0.035, 0.025), '#ff9a40', 0.04, 1.0)
    cv.add('#ffd8a0', poly([(rx - 0.05, ry + 0.03), (rx - 0.16, ry + 0.10), (rx - 0.12, ry + 0.14)], soft=5) * 0.5)
    return fin(cv, 'steel')


def hex_tiles(Q, nu, nv, k=0.86):
    """Hexagonal tiles laid in quad Q (pointy-top hexes in u, v)."""
    ps = []
    du, dv = 1.0 / nu, 1.0 / nv
    for j in range(nv + 1):
        for i in range(nu + 1):
            u = (i + (0.5 if j % 2 else 0.0)) * du
            v = j * dv
            if u > 1.0 + 1e-6:
                continue
            hexp = []
            for a in range(6):
                t = math.radians(60 * a + 30)
                uu = min(1.0, max(0.0, u + du * 0.55 * k * math.cos(t)))
                vv = min(1.0, max(0.0, v + dv * 0.70 * k * math.sin(t)))
                hexp.append(qpt(Q, uu, vv))
            ps.append(hexp)
    return ps


@wonder
def hz_de_star_array():
    cv = Canvas(81222)
    cv.fill(vgrad('#010206', '#081028', 0.0, 1.0))
    starfield(cv, 150, 0.7, big=3)
    if ICON:
        K.limb(cv, 'earth', y=0.80, r=0.95, cx=0.5)
        Q = [(0.30, 0.20), (0.90, 0.25), (0.86, 0.64), (0.20, 0.58)]
        nu, nv = 9, 7
        tx, ty = 1.02, 0.02
    else:
        K.limb(cv, 'earth', y=0.84, r=1.6, cx=0.5)
        Q = [(0.06, 0.18), (0.86, 0.24), (0.82, 0.70), (0.00, 0.62)]
        nu, nv = 22, 16
        tx, ty = 1.12, 0.12
        m = lump(cv, tx, ty, 0.035, col='#8a7c6c', light=(-0.6, 0.6), seed=21, rim=0.3)
        cv.add('#ffd8a0', poly([(tx - 0.02, ty + 0.01), (tx + 0.12, ty - 0.10), (tx + 0.16, ty - 0.04)], soft=8) * 0.6)
        cv.glow(ell(tx - 0.012, ty + 0.012, 0.012), '#ffa040', 0.03, 1.0)
    back = poly([qpt(Q, -0.01, -0.01), qpt(Q, 1.01, -0.01), qpt(Q, 1.01, 1.01), qpt(Q, -0.01, 1.01)])
    shp(cv, back, vgrad('#1a1c24', '#08090c', 0.2, 0.7), bv=0.008, gloss=0.3, sh=0.4, ol=0.6)
    hm = polys(hex_tiles(Q, nu, nv))
    det(cv, hm * back, vgrad('#c8d0dc', '#6a7280', 0.18, 0.70), bv=mw(0.006, 0.002), gloss=0.7, ol=0.5)
    n = noise(cv.rng, 8, 2)
    cv.add('#ffffff', hm * back * clip01((n - 0.6) * 3) * 0.35)
    lm = Z()
    lens_pts = [qpt(Q, (i + 0.5) / nu, (j + 0.5) / nv) for i in range(nu) for j in range(nv)]
    lm = ells([(x, y, mw(0.010, 0.0035), mw(0.010, 0.0035)) for (x, y) in lens_pts])
    cv.glow(lm, '#ff3a2a', mw(0.01, 0.006), 0.6)
    cv.over('#ff6a50', lm)
    cv.over('#9aa2ae', lines([[qpt(Q, 0, 0), qpt(Q, 1, 0), qpt(Q, 1, 1), qpt(Q, 0, 1), qpt(Q, 0, 0)]], mw(0.012, 0.005)))
    cx_, cy_ = qpt(Q, 0.5, 0.5)
    red_beam(cv, (cx_, cy_), (tx, ty), mw(0.016, 0.007), 1.2)
    cv.glow(ell(cx_, cy_, 0.03), '#ff4a2a', 0.04, 0.8)
    if not ICON:
        for (u, v, a) in ((1.02, 0.3, 10), (-0.03, 0.8, -20), (0.5, 1.05, 0)):
            x, y = qpt(Q, u, v)
            shp(cv, rot(union(rrect(x - 0.02, y - 0.01, x + 0.02, y + 0.01, 0.005), rect(x - 0.04, y - 0.004, x + 0.04, y + 0.004)), a, x, y), '#e8ecf0', bv=0.004, gloss=0.6, sh=0, ol=0.5)
            cv.glow(ell(x + 0.022, y, 0.004), '#9fe8ff', 0.008, 0.8)
    return fin(cv, 'gold', 'gold')


# ============================================================== CU - the Bell
@reg
def hz_tech_famine_relief():
    cv = Canvas(81301)
    bg(cv, '#d0a258', '#4a2a0c', cy=0.40, fibre=0.06)
    box(cv, 0.05, 0.95, 0.80, 0.14, 0.0, 0.0, '#c0bcb2', vgrad('#a8a49a', '#625e56', 0.80, 0.94), bv=0.012, sh=0.45)
    shp(cv, rect(0.03, 0.775, 0.97, 0.81), vgrad('#d8d4ca', '#a8a49a', 0.775, 0.81), bv=0.008, gloss=0.2, sh=0.3)
    # ears of wheat and millet standing out of the open mouth
    X.wheat(cv, 0.47, 0.36, 0.30, '#f2c448')
    for (x0, ang) in ((0.58, 30), (0.38, -32)):
        a = math.radians(-90 + ang)
        tip = (x0 + 0.22 * math.cos(a), 0.34 + 0.22 * math.sin(a))
        shp(cv, line(bez((x0, 0.36), ((x0 + tip[0]) / 2, 0.16), tip, 10), mw(0.008, 0.004)), '#a8903a', bv=0.002, sh=0.15, ol=0.4)
        gr = [(tip[0] + 0.012 * math.cos(k * 1.3) + (0.006 * k if ang > 0 else -0.006 * k), tip[1] + 0.012 * k, mw(0.013, 0.006), mw(0.013, 0.006)) for k in range(8)]
        shp(cv, ells(gr), '#e8b040', bv=0.004, gloss=0.5, sh=0.15, ol=0.4)
    # the sack
    sack = poly(bez((0.29, 0.80), (0.12, 0.66), (0.27, 0.47), 12) + bez((0.27, 0.47), (0.34, 0.39), (0.42, 0.37), 6) + [(0.58, 0.37)] +
                bez((0.58, 0.37), (0.66, 0.39), (0.73, 0.47), 6) + bez((0.73, 0.47), (0.88, 0.66), (0.71, 0.80), 12))
    shp(cv, sack, vgrad('#d0a46a', '#7a5428', 0.37, 0.80), bv=0.06, depth=1.2, gloss=0.12, sh=0.5, ol=0.65)
    wv = lines([((x, 0.3), (x, 0.85)) for x in np.arange(0.12, 0.9, 0.022)] + [((0.1, y), (0.9, y)) for y in np.arange(0.36, 0.84, 0.022)], mw(0.004, 0.002))
    cv.mul(wv * sack, 0.18)
    mouth = poly([(0.42, 0.37), (0.35, 0.27), (0.65, 0.27), (0.58, 0.37)])
    shp(cv, mouth, vgrad('#c8985a', '#8a6232', 0.27, 0.37), bv=0.012, gloss=0.1, sh=0.25, ol=0.6)
    det(cv, ell(0.50, 0.275, 0.15, 0.035), '#3a2410', depth=-1, ol=0.5)
    cv.over('#e8b84a', ells([(0.44 + 0.02 * k, 0.272 + 0.006 * (k % 2), 0.012, 0.008) for k in range(7)]) * 0.9)
    cord = ring(0.50, 0.37, 0.085, 0.022, mw(0.022, 0.01))
    shp(cv, cord, '#c8281e', bv=0.006, gloss=0.4, sh=0.3, ol=0.55)
    shp(cv, line(bez((0.57, 0.38), (0.62, 0.46), (0.60, 0.54), 8), mw(0.016, 0.008)), '#c8281e', bv=0.004, gloss=0.4, sh=0.3, ol=0.55)
    shp(cv, line(bez((0.56, 0.38), (0.66, 0.42), (0.68, 0.50), 8), mw(0.016, 0.008)), '#b02018', bv=0.004, gloss=0.4, sh=0.3, ol=0.55)
    rng = cv.rng
    gr = [(0.70 + 0.2 * rng.random(), 0.785 + 0.015 * rng.random(), mw(0.012, 0.006), mw(0.008, 0.004)) for _ in range(10)]
    shp(cv, ells(gr), '#f0c050', bv=0.003, gloss=0.5, sh=0.2, ol=0.4)
    return fin(cv, 'azure')


@reg
def hz_tech_quarantine():
    cv = Canvas(81302)
    sky(cv, '#3e7cc4', '#dceaf2', 0.60, clouds=0.35)
    K.hills(cv, 0.60, '#7a9a8a', 0.025)
    water(cv, 0.62, '#3a80b8', '#0c2c50', k=0.4)
    # the ship at anchor, sails furled
    hull = poly([(0.17, 0.555), (0.30, 0.575), (0.74, 0.575), (0.85, 0.53), (0.78, 0.70), (0.26, 0.70)])
    shp(cv, rect(0.17, 0.48, 0.31, 0.58), vgrad('#8a6040', '#5a3a22', 0.48, 0.58), bv=0.008, gloss=0.2, sh=0.4)
    shp(cv, hull, vgrad('#9a6a44', '#4a2c16', 0.53, 0.70), bv=0.016, gloss=0.25, sh=0.4, ol=0.6)
    cv.mul(lines([((0.2, 0.60), (0.80, 0.60)), ((0.23, 0.645), (0.79, 0.645))], mw(0.006, 0.003)) * hull, 0.4)
    det(cv, ells([(0.38 + 0.08 * k, 0.615, 0.012, 0.012) for k in range(5)]), '#2a1a0e', depth=-1)
    shp(cv, rect(0.495, 0.12, 0.512, 0.58), '#5a3a22', bv=0.004, gloss=0.3, sh=0.3)
    shp(cv, rect(0.685, 0.24, 0.70, 0.56), '#5a3a22', bv=0.004, gloss=0.3, sh=0.3)
    shp(cv, line([(0.84, 0.54), (0.95, 0.44)], mw(0.012, 0.006)), '#5a3a22', bv=0.003, sh=0.25)
    for (x, y, w) in ((0.503, 0.26, 0.15), (0.503, 0.40, 0.18), (0.692, 0.34, 0.12)):
        shp(cv, rrect(x - w, y - 0.016, x + w, y + 0.016, 0.016), vgrad('#f4ead4', '#c8b896', y - 0.016, y + 0.016), bv=0.01, gloss=0.2, sh=0.35, ol=0.55)
    cv.over('#3a2a1c', lines([((0.18, 0.49), (0.503, 0.13)), ((0.503, 0.13), (0.95, 0.44)), ((0.70, 0.25), (0.84, 0.53))], mw(0.005, 0.0025)) * 0.7)
    fl = poly([(0.512, 0.115), (0.64, 0.12), (0.63, 0.15), (0.645, 0.18), (0.512, 0.185)])
    cv.glow(fl, '#ffe040', 0.02, 0.4)
    shp(cv, fl, vgrad('#fff04a', '#e0b010', 0.11, 0.19), bv=0.008, gloss=0.4, sh=0.35, ol=0.6)
    shp(cv, line([(0.82, 0.58), (0.88, 0.70), (0.90, 0.80)], mw(0.008, 0.004)), '#3a2a1a', bv=0.002, sh=0.1)
    cv.add('#ffffff', ell(0.50, 0.71, 0.33, 0.012, soft=3) * 0.35)
    return fin(cv, 'azure')


@reg
def hz_tech_building_codes():
    cv = Canvas(81303)
    bg(cv, '#56708e', '#141e2c', cy=0.45)
    c = (0.44, 0.56)
    A = -9
    sh_ = poly(rp([(0.08, 0.30), (0.70, 0.30), (0.70, 0.88), (0.08, 0.88)], A, c))
    shp(cv, sh_, vgrad('#fbf4e2', '#dccca8', 0.3, 0.88), bv=0.01, gloss=0.06, sh=0.55, ol=0.55)
    hx0, hx1, hy0, hy1 = 0.16, 0.56, 0.48, 0.80
    dl = [[(hx0, hy1), (hx0, hy0), (hx1, hy0), (hx1, hy1), (hx0, hy1)], [(hx0 - 0.02, hy0), ((hx0 + hx1) / 2, 0.36), (hx1 + 0.02, hy0)]]
    for i in range(3):
        for j in range(2):
            x = hx0 + 0.05 + i * 0.12
            y = hy0 + 0.05 + j * 0.13
            dl.append([(x, y), (x + 0.06, y), (x + 0.06, y + 0.08), (x, y + 0.08), (x, y)])
    dl.append([(0.33, hy1), (0.33, 0.71), (0.39, 0.71), (0.39, hy1)])
    dl.append([(hx0, 0.84), (hx1, 0.84)])
    dl.append([(hx0, 0.825), (hx0, 0.855)])
    dl.append([(hx1, 0.825), (hx1, 0.855)])
    dl = [rp(s_, A, c) for s_ in dl]
    cv.over('#2a4a9a', lines(dl, mw(0.008, 0.004)) * sh_ * 0.85)
    sx, sy = rp([(0.20, 0.38)], A, c)[0]
    st = union(ring(sx, sy, 0.065, 0.065, mw(0.014, 0.007)), ring(sx, sy, 0.042, 0.042, mw(0.008, 0.004)), star(sx, sy, 0.028, 5, 0.45))
    cv.over('#1a3a8a', st * 0.8)
    # the roll at the right edge, tied with a red ribbon
    rl = rot(rrect(0.66, 0.24, 0.80, 0.92, 0.07), 9, 0.73, 0.58)
    shp(cv, rl, hgrad('#fff8e8', '#c8b48a', 0.66, 0.80), bv=0.05, depth=1.3, gloss=0.25, sh=0.5, ol=0.6, grad=0)
    ex, ey = rp([(0.73, 0.255)], -9, (0.73, 0.58))[0]
    shp(cv, ell(ex, ey, 0.068, 0.03), '#e8dcc0', bv=0.008, sh=0, ol=0.5)
    cv.mul(ring(ex, ey, 0.04, 0.017, mw(0.006, 0.003)) + ring(ex, ey, 0.02, 0.009, mw(0.006, 0.003)), 0.35)
    rb = rot(rect(0.655, 0.55, 0.805, 0.60), 9, 0.73, 0.58)
    shp(cv, rb, vgrad('#e83a2a', '#9a1410', 0.55, 0.6), bv=0.008, gloss=0.4, sh=0.2, ol=0.55)
    bow = union(poly([(0.73, 0.58), (0.62, 0.53), (0.63, 0.63)]), poly([(0.73, 0.58), (0.84, 0.53), (0.83, 0.63)]),
                poly([(0.72, 0.59), (0.66, 0.72), (0.69, 0.73), (0.73, 0.61)]), poly([(0.74, 0.59), (0.80, 0.72), (0.77, 0.73), (0.73, 0.61)]))
    shp(cv, bow, vgrad('#f04a3a', '#a01812', 0.52, 0.74), bv=0.01, gloss=0.4, sh=0.35, ol=0.6)
    # the brick on the sheet
    box(cv, 0.24, 0.52, 0.66, 0.11, 0.05, 0.05, '#c86a48', vgrad('#b8563a', '#7a2e1a', 0.66, 0.77), side='#8a3a22', bv=0.012, sh=0.5)
    det(cv, poly([(0.31, 0.645), (0.48, 0.645), (0.50, 0.625), (0.33, 0.625)]), '#8a3a24', depth=-1, ol=0.3)
    n = noise(cv.rng, 30, 2)
    cv.img = clip01(cv.img * (1 + (n[..., None] - 0.5) * 0.2 * rect(0.24, 0.61, 0.57, 0.77)[..., None]))
    return fin(cv, 'azure')


@reg
def hz_tech_sea_rescue():
    cv = Canvas(81304)
    bg(cv, '#8a98a4', '#1a2228', cy=0.35)
    n = noise(cv.rng, 4, 3)
    cv.over('#c8d0d8', clip01((n - 0.5) * 2) * 0.3 * (YN < 0.6))
    wv = poly([(-0.1, 0.80)] + [(x, 0.80 + 0.03 * math.sin(x * 18)) for x in np.linspace(0, 1, 30)] + [(1.1, 0.80), (1.1, 1.1), (-0.1, 1.1)])
    cv.over(vgrad('#4a6a72', '#142228', 0.78, 1.0), wv)
    cv.over('#e8f0f2', wv * band(0.77, 0.81) * 0.6)
    cx, cy, r, w = 0.50, 0.47, 0.27, 0.15
    rm = ring(cx, cy, r, r, w)
    shp(cv, rm, rgrad(cx - 0.08, cy - 0.1, 0.45, '#ffb060', '#c04a08'), bv=0.07, depth=1.5, gloss=0.5, sh=0.55, ol=0.65)
    bands = Z()
    for a in (45, 135, 225, 315):
        bands = union(bands, rot(rect(cx - 0.022, cy - r - w, cx + 0.022, cy - r + w), a, cx, cy))
    det(cv, bands * rm, '#f4f4f0', bv=0.012, gloss=0.4, ol=0.45)
    rope = []
    for a in (45, 135, 225, 315):
        a0, a1 = math.radians(a - 90 + 0 * 90), math.radians(a)
        pa = (cx + (r + w * 0.5) * math.cos(math.radians(a - 90)), cy + (r + w * 0.5) * math.sin(math.radians(a - 90)))
        pb = (cx + (r + w * 0.5) * math.cos(a1), cy + (r + w * 0.5) * math.sin(a1))
        mid = math.radians(a - 45)
        pc = (cx + (r + w * 1.05) * math.cos(mid), cy + (r + w * 1.05) * math.sin(mid))
        rope.append(bez(pa, pc, pb, 14))
    rope = [[(x, y) for (x, y) in rp(seg, 45, (cx, cy))] for seg in rope]
    shp(cv, lines(rope, mw(0.016, 0.008)), '#f4f2ea', bv=0.005, gloss=0.4, sh=0.4, ol=0.6)
    rng = cv.rng
    for _ in range(9):
        x, y = 0.62 + 0.30 * rng.random(), 0.08 + 0.25 * rng.random()
        s = 0.012 + 0.018 * rng.random()
        dm = X.drop(x, y, s * 2)
        shp(cv, rot(dm, -40, x, y), '#eef6fa', bv=s * 0.5, gloss=0.7, sh=0.15, ol=0.4)
    return fin(cv, 'azure')


@reg
def hz_tech_civil_defense():
    cv = Canvas(81305)
    bg(cv, '#24386a', '#050914', cy=0.40)
    cx, cy = 0.5, 0.40
    for k, rr in enumerate((0.30, 0.37, 0.44)):
        m = arc(cx, cy, rr, rr, 200, 340, mw(0.016, 0.007))
        cv.glow(m, '#ffd030', 0.02, 0.5 - 0.1 * k)
        cv.over('#ffe060', m * (0.9 - 0.2 * k))
    side =[arc(cx, cy, rr, rr, 150, 210, mw(0.016, 0.007)) for rr in (0.31, 0.38)] + [arc(cx, cy, rr, rr, -30, 30, mw(0.016, 0.007)) for rr in (0.31, 0.38)]
    sm = union(*side)
    cv.glow(sm, '#ffd030', 0.02, 0.4)
    cv.over('#ffe060', sm * 0.7)
    shp(cv, union(rect(0.475, 0.58, 0.525, 0.97), rect(0.43, 0.93, 0.57, 0.97)), hgrad('#a8b0b8', '#3a4048', 0.47, 0.53), bv=0.008, gloss=0.5, sh=0.45, grad=0)
    shp(cv, ell(cx + 0.03, cy + 0.04, 0.20, 0.20), '#4a525c', bv=0.04, gloss=0.4, sh=0.5, ol=0.6)
    shp(cv, rect(0.44, 0.52, 0.56, 0.62), '#5a626c', bv=0.012, gloss=0.4, sh=0.3)
    rim = ell(cx, cy, 0.21)
    shp(cv, rim, rgrad(cx - 0.06, cy - 0.07, 0.3, '#e0e6ec', '#5a626c'), bv=0.03, gloss=0.7, sh=0.4, ol=0.65)
    mouth = ell(cx, cy, 0.165)
    cv.shape(mouth, '#1a1e24', bevel=0.02, depth=-1.2, gloss=0, shadow=0, outline=0.6)
    vm = Z()
    for k in range(10):
        vm = union(vm, pie(cx, cy, 0.15, k * 36 + 6, k * 36 + 24))
    cv.over('#6a727c', vm * mouth * 0.9)
    shp(cv, ell(cx, cy, 0.05), rgrad(cx - 0.015, cy - 0.015, 0.06, '#e8ecf0', '#4a525c'), bv=0.02, gloss=0.7, sh=0.3)
    det(cv, ring(cx, cy, 0.21, 0.21, 0.016) * band(cy + 0.12, 2), '#f0c020', gloss=0.4, ol=0.3)
    return fin(cv, 'azure')


@reg
def hz_tech_space_weather_forecasting():
    cv = Canvas(81306)
    cv.fill(vgrad('#060100', '#140500', 0.0, 1.0))
    sx, sy, sr = 0.42, 0.52, 0.33
    halo(cv, sx, sy, sr * 2.6, '#ff5a08', 0.75)
    halo(cv, sx, sy, sr * 1.45, '#ffa020', 0.7)
    n = noise(cv.rng, 24, 3)
    d = np.sqrt((XN - sx) ** 2 + (YN - sy) ** 2) / sr
    core = clip01(1 - d) ** 0.8
    col = full3('#ff6a0c') * (1 - core[..., None]) + C('#ffe46a') * core[..., None]
    col = clip01(col * (0.82 + 0.36 * n[..., None]))
    disc = ell(sx, sy, sr, soft=1.2)
    cv.over(col, disc)
    cv.add('#ff3a00', clip01(disc - ell(sx, sy, sr * 0.9, soft=4)) * 0.6)
    spots = ells([(sx - 0.09, sy - 0.03, 0.028, 0.02), (sx + 0.06, sy + 0.09, 0.02, 0.015)])
    cv.mul(spots * disc, 0.45)
    a0, a1 = math.radians(-58), math.radians(-14)
    p0 = (sx + sr * math.cos(a0), sy + sr * math.sin(a0))
    p1 = (sx + sr * math.cos(a1), sy + sr * math.sin(a1))
    loop = bez(p0, (sx + sr * 1.95, sy - sr * 1.2), p1, 30)
    lm = line(loop, mw(0.045, 0.02))
    cv.glow(lm, '#ff7a10', 0.06, 1.0)
    cv.over('#ffc040', lm)
    cv.add('#fff6c0', line(loop, mw(0.018, 0.008)) * 0.9)
    tx, ty, ts = 0.74, 0.77, 0.17
    tri = poly([(tx, ty - ts * 0.62), (tx + ts * 0.6, ty + ts * 0.42), (tx - ts * 0.6, ty + ts * 0.42)])
    shp(cv, tri, '#f8f8f4', bv=0.012, gloss=0.4, sh=0.55, ol=0.75)
    det(cv, poly([(tx, ty - ts * 0.30), (tx + ts * 0.34, ty + ts * 0.26), (tx - ts * 0.34, ty + ts * 0.26)]), '#141414', ol=0)
    det(cv, poly([(tx, ty - ts * 0.10), (tx + ts * 0.18, ty + ts * 0.18), (tx - ts * 0.18, ty + ts * 0.18)]), '#f8f8f4', ol=0)
    return fin(cv, 'azure')


@reg
def hz_tech_existential_risk_studies():
    cv = Canvas(81307)
    bg(cv, '#3e0c0a', '#040101', cy=0.45)
    cx, cy, r = 0.5, 0.52, 0.38
    shp(cv, ell(cx, cy, r + 0.03), hgrad('#9aa0a8', '#2a2e34', cx - r, cx + r), bv=0.03, gloss=0.6, sh=0.55, ol=0.65)
    face = ell(cx, cy, r)
    cv.over(rgrad(cx, cy, r, '#3a3a40', '#18181c'), face)
    lit = pie(cx, cy, r, 225, 315)
    cv.over(rgrad(cx, cy - r * 0.6, r * 0.9, '#fffaf0', '#c8c0b0'), lit)
    cv.glow(lit, '#ffe8c0', 0.03, 0.25)
    tk = []
    for k in range(60):
        a = math.radians(-90 + 6 * k)
        r0 = r * (0.78 if k % 5 == 0 else 0.88)
        tk.append(((cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + r * 0.95 * math.cos(a), cy + r * 0.95 * math.sin(a)), k % 5 == 0))
    big = lines([(a, b) for (a, b, t) in tk if t], mw(0.016, 0.008))
    small = lines([(a, b) for (a, b, t) in tk if not t], mw(0.006, 0.003))
    cv.over('#121214', union(big, small) * lit)
    cv.over('#8a8a90', union(big, small) * clip01(face - lit) * 0.8)
    ha = math.radians(-91.5)
    ma = math.radians(-108)
    shp(cv, line([(cx - 0.05 * math.cos(ha), cy - 0.05 * math.sin(ha)), (cx + r * 0.55 * math.cos(ha), cy + r * 0.55 * math.sin(ha))], mw(0.032, 0.016)), '#1a1a1e', bv=0.008, gloss=0.5, sh=0.4, ol=0.6)
    mm = line([(cx - 0.06 * math.cos(ma), cy - 0.06 * math.sin(ma)), (cx + r * 0.86 * math.cos(ma), cy + r * 0.86 * math.sin(ma))], mw(0.022, 0.011))
    cv.glow(mm, '#ff2a1a', 0.02, 0.6)
    shp(cv, mm, '#e8201a', bv=0.006, gloss=0.6, sh=0.4, ol=0.6)
    shp(cv, ell(cx, cy, 0.03), rgrad(cx - 0.01, cy - 0.01, 0.04, '#e8e8ec', '#3a3a40'), bv=0.012, gloss=0.8, sh=0.3)
    return fin(cv, 'azure')


@reg
def hz_tech_civilizational_refuges():
    cv = Canvas(81308)
    n = noise(cv.rng, 8, 4)
    cv.fill(clip01(vgrad('#8a8884', '#3a3836', 0.0, 1.0) * (0.7 + 0.55 * n[..., None])))
    cv.mul(lines([((x, -0.1), (x + 0.3, 1.1)) for x in np.arange(-0.4, 1.1, 0.17)], 0.004), 0.15)
    cx, cy, r = 0.42, 0.50, 0.29
    shp(cv, ell(cx, cy, r + 0.05), rgrad(cx - 0.1, cy - 0.1, 0.5, '#d0d6dc', '#4a5058'), bv=0.03, gloss=0.6, sh=0.6, ol=0.7)
    op = ell(cx, cy, r)
    cv.over(rgrad(cx, cy + 0.06, r * 1.1, '#fff2c0', '#c87a20'), op)
    cv.mul(clip01(op - shift(ell(cx, cy, r * 0.92), 0.02, 0.03)), 0.5)
    shp(cv, ell(cx, cy + 0.22, 0.12, 0.035) * band(cy + 0.2, 2), '#5a3a1e', bv=0.012, gloss=0.2, sh=0.2)
    shp(cv, line(bez((cx, cy + 0.21), (cx - 0.01, cy + 0.12), (cx + 0.005, cy + 0.04), 10), mw(0.014, 0.007)), '#4a9a3a', bv=0.003, gloss=0.4, sh=0.2)
    for (ang, L) in ((-150, 0.12), (-30, 0.13)):
        shp(cv, poly(leafp(cx + 0.002, cy + 0.06, L, ang, 0.5)), vgrad('#8ae060', '#2a7a2a', cy - 0.06, cy + 0.1), bv=0.02, gloss=0.4, sh=0.3, ol=0.55)
    halo(cv, cx, cy + 0.05, 0.35, '#ffd070', 0.25)
    dx = 0.84
    thick = poly([(dx - 0.05, cy - r * 1.02), (dx + 0.02, cy - r * 1.02), (dx + 0.02, cy + r * 1.02), (dx - 0.05, cy + r * 1.02)])
    shp(cv, union(ell(dx - 0.015, cy, 0.045, r * 1.02), thick * 0), '#5a6068', bv=0.012, gloss=0.4, sh=0.5, ol=0.65)
    blast_disc(cv, dx - 0.045, cy, r * 1.0, col='#b8c0c8', bolts=10, rx=0.085)
    shp(cv, rect(dx - 0.08, cy - 0.025, dx - 0.01, cy + 0.025), '#8a929a', bv=0.008, gloss=0.6, sh=0.3)
    return fin(cv, 'azure')


@reg
def hz_ever_normal_granary():
    cv = Canvas(81309)
    sky(cv, '#5a8ac2', '#f0e2c2', 0.62, clouds=0.3)
    K.hills(cv, 0.62, '#8a9a6a', 0.04)
    ground(cv, 0.80, '#b0905a', '#6a5030')
    box(cv, 0.04, 0.96, 0.70, 0.08, 0.0, 0.0, '#b8b0a0', vgrad('#a8a090', '#6a645a', 0.7, 0.78), bv=0.01, sh=0.45)
    shp(cv, rect(0.03, 0.675, 0.97, 0.705), '#c8c0b0', bv=0.006, gloss=0.2, sh=0.3)
    for x in (0.20, 0.50, 0.80):
        w = 0.12
        shp(cv, rect(x - w, 0.42, x + w, 0.69), hgrad('#d09a62', '#7a5030', x - w, x + w), bv=0.03, gloss=0.15, sh=0.45, ol=0.6, grad=0)
        cv.mul(lines([((x - w, 0.50), (x + w, 0.50)), ((x - w, 0.60), (x + w, 0.60))], mw(0.006, 0.003)), 0.25)
        det(cv, rect(x - 0.025, 0.56, x + 0.025, 0.66), '#3a2614', depth=-1, ol=0.45)
        rf = poly([(x - w - 0.04, 0.44), (x, 0.24), (x + w + 0.04, 0.44)])
        shp(cv, rf, vgrad('#f4d880', '#a8802a', 0.24, 0.44), bv=0.02, gloss=0.2, sh=0.45, ol=0.6)
        cv.mul(lines([((x, 0.25), (x + (w + 0.04) * t, 0.44)) for t in np.linspace(-1, 1, 11)], mw(0.005, 0.0025)) * rf, 0.25)
        det(cv, union(*[arc(x, 0.44, (w + 0.04) * 0.98, 0.012, 0, 180, mw(0.008, 0.004))]), '#c8a040', ol=0.3)
    # the steelyard on its frame, a sack on the hook
    shp(cv, rect(0.88, 0.22, 0.91, 0.94), hgrad('#9a6a3a', '#4a2a10', 0.88, 0.91), bv=0.008, gloss=0.3, sh=0.45, grad=0)
    shp(cv, rect(0.40, 0.20, 0.92, 0.235), vgrad('#9a6a3a', '#4a2a10', 0.2, 0.24), bv=0.008, gloss=0.3, sh=0.45)
    shp(cv, line([(0.86, 0.235), (0.80, 0.30)], mw(0.016, 0.008)), '#7a4a22', bv=0.004, sh=0.3)
    BZ = '#d8963a'
    shp(cv, line([(0.56, 0.235), (0.56, 0.47)], mw(0.008, 0.004)), '#5a4a32', bv=0.002, sh=0.2)
    beam = line([(0.44, 0.49), (0.80, 0.46)], mw(0.022, 0.011))
    shp(cv, beam, hgrad('#ffd890', '#8a5a18', 0.44, 0.8), bv=0.006, gloss=0.7, sh=0.4, ol=0.6)
    cv.over('#5a3a10', lines([((0.60 + 0.03 * k, 0.474 - 0.0025 * k), (0.60 + 0.03 * k, 0.486 - 0.0025 * k)) for k in range(7)], mw(0.005, 0.0025)) * 0.8)
    shp(cv, ell(0.56, 0.48, 0.016), BZ, bv=0.006, gloss=0.7, sh=0.2)
    shp(cv, line([(0.72, 0.47), (0.72, 0.53)], mw(0.006, 0.003)), '#5a4a32', bv=0.002, sh=0.1)
    shp(cv, ell(0.72, 0.56, 0.035, 0.04), rgrad(0.71, 0.55, 0.05, '#ffe0a0', '#8a5a18'), bv=0.015, gloss=0.8, sh=0.4)
    shp(cv, line([(0.45, 0.49), (0.45, 0.55)], mw(0.006, 0.003)), '#5a4a32', bv=0.002, sh=0.1)
    shp(cv, arc(0.45, 0.565, 0.015, 0.015, 0, 200, mw(0.008, 0.004)), BZ, bv=0.002, gloss=0.6, sh=0.2)
    sk = union(ell(0.45, 0.66, 0.075, 0.075), poly([(0.425, 0.60), (0.475, 0.60), (0.465, 0.575), (0.435, 0.575)]))
    shp(cv, sk, vgrad('#e8d8b0', '#a08a5a', 0.57, 0.74), bv=0.03, gloss=0.15, sh=0.45, ol=0.6)
    det(cv, rect(0.43, 0.585, 0.47, 0.595), '#8a4a20', ol=0.3)
    return fin(cv, 'bronze')


def horrea_front(cv, x0, x1, top, base, n, roof=True, tile='#b8583a'):
    """Arcaded brick front of a Roman warehouse: travertine arches, cornice, tiled roof, small upper windows."""
    w = x1 - x0
    h = base - top
    if roof:
        shp(cv, poly([(x0 - 0.02, top + 0.004), (x0 + 0.03, top - h * 0.18), (x1 - 0.03, top - h * 0.18), (x1 + 0.02, top + 0.004)]), vgrad(lighten(tile, 0.1), darken(tile, 0.3), top - h * 0.18, top),
            bv=0.008, gloss=0.2, sh=0.4, ol=0.55)
        cv.mul(lines([((x0 + w * t, top - h * 0.17), (x0 + w * t - 0.01, top)) for t in np.linspace(0.02, 0.98, 30)], mw(0.005, 0.002)), 0.2)
    fm = rect(x0, top, x1, base)
    shp(cv, fm, vgrad('#c06240', '#7a3420', top, base), bv=0.008, gloss=0.1, sh=0.45, ol=0.6)
    cv.mul(bricks(x0, top, mw(0.04, 0.022), mw(0.016, 0.009), mw(0.003, 0.0015)) * fm, 0.18)
    shp(cv, rect(x0 - 0.01, top, x1 + 0.01, top + h * 0.07), '#ece0c4', bv=0.006, gloss=0.2, sh=0.3)
    aw = w / n
    arches, vous, wins = [], [], []
    for i in range(n):
        ax = x0 + aw * (i + 0.5)
        ar = aw * 0.30
        arches.append(union(rect(ax - ar, base - h * 0.48, ax + ar, base), ell(ax, base - h * 0.48, ar, ar * 0.9)))
        vous.append(arc(ax, base - h * 0.48, ar * 1.25, ar * 1.15, 180, 360, mw(0.016, 0.007)))
        wins.append(rect(ax - aw * 0.08, top + h * 0.16, ax + aw * 0.08, top + h * 0.28))
    am = union(*arches)
    shp(cv, am, vgrad('#3a2014', '#160a04', base - h * 0.6, base), bv=0.008, depth=-1, gloss=0, sh=0, ol=0.6)
    det(cv, union(*vous), '#ece0c4', gloss=0.2, ol=0.4)
    det(cv, union(*wins), '#2a1810', depth=-1, ol=0.4)
    det(cv, rects([(x0 + aw * i - aw * 0.05, top + h * 0.07, x0 + aw * i + aw * 0.05, base) for i in range(1, n)]), '#d8b48a', gloss=0.1, ol=0.3)
    return aw


def sacks_pile(cv, x, base, s, col='#ece2c4', n=3):
    sp = [(x - s * 0.5, base - s * 0.25, s * 0.42, s * 0.28), (x + s * 0.4, base - s * 0.25, s * 0.42, s * 0.28), (x, base - s * 0.62, s * 0.42, s * 0.28)][:n]
    for (sx, sy, rx, ry) in sp:
        shp(cv, ell(sx, sy, rx, ry), vgrad(col, darken(col, 0.3), sy - ry, sy + ry), bv=ry * 0.6, gloss=0.15, sh=0.4, ol=0.55)


def amphora(cv, x, base, s, col='#c87a4a', ang=0):
    m = union(poly([(x - s * 0.18, base - s * 0.75), (x + s * 0.18, base - s * 0.75), (x + s * 0.16, base - s * 0.3), (x, base), (x - s * 0.16, base - s * 0.3)]),
              ell(x, base - s * 0.62, s * 0.2, s * 0.22), rect(x - s * 0.06, base - s * 0.98, x + s * 0.06, base - s * 0.75),
              arc(x, base - s * 0.86, s * 0.12, s * 0.08, 180, 360, s * 0.04))
    if ang:
        m = rot(m, ang, x, base)
    shp(cv, m, col, bv=s * 0.06, gloss=0.3, sh=0.35, ol=0.55)


@wonder
def hz_horrea_galbae():
    cv = Canvas(81310)
    rng = cv.rng
    if ICON:
        sky(cv, '#3e7ccc', '#f2e4c6', 0.44, clouds=0.3)
        ground(cv, 0.84, '#e0d2b0', '#9a8a68', rough=0.15)
        horrea_front(cv, 0.06, 0.94, 0.42, 0.86, 5)
        sacks_pile(cv, 0.29, 0.90, 0.14)
        amphora(cv, 0.42, 0.91, 0.11, ang=8)
        sacks_pile(cv, 0.72, 0.92, 0.10, n=2)
        return fin(cv, 'gold', 'gold')
    sky(cv, '#5a8ad0', '#f4dcae', 0.30, clouds=0.3)
    halo(cv, 1.1, 0.10, 0.6, '#fff0c0', 0.4)
    # the Aventine and Monte Testaccio behind
    cv.over('#8a9a6a', poly([(XMIN - 0.1, 0.30), (-0.05, 0.22), (0.25, 0.20), (0.40, 0.30)]) * 1.0)
    for (x, y) in ((-0.15, 0.22), (0.0, 0.20), (0.15, 0.21)):
        shp(cv, rect(x - 0.04, y - 0.05, x + 0.04, y + 0.02), '#e8d8b8', bv=0.004, sh=0.2)
        shp(cv, poly([(x - 0.05, y - 0.05), (x, y - 0.08), (x + 0.05, y - 0.05)]), '#b8583a', bv=0.004, sh=0.2)
    tm = poly(bez((0.70, 0.31), (0.92, 0.10), (1.20, 0.30), 20))
    n = noise(rng, 40, 2)
    shp(cv, tm, clip01(vgrad('#c88a5a', '#8a4a2a', 0.12, 0.31) * (0.8 + 0.4 * n[..., None])), bv=0.03, gloss=0.1, sh=0.3, ol=0.5)
    cv.over('#e8b080', ells([(0.78 + 0.38 * rng.random(), 0.18 + 0.12 * rng.random(), 0.006, 0.004) for _ in range(40)]) * tm * 0.7)
    cv.over(vgrad('#d8c8a0', '#b8a07a', 0.30, 0.6), band(0.30, 0.62))
    # the long courtyard seen from above, porters at work
    Lw = poly([(0.00, 0.62), (0.34, 0.31), (0.40, 0.31), (0.16, 0.62)])
    Rw = poly([(1.00, 0.62), (0.66, 0.31), (0.60, 0.31), (0.84, 0.62)])
    yard = poly([(0.16, 0.62), (0.40, 0.31), (0.60, 0.31), (0.84, 0.62)])
    cv.over(vgrad('#c8b890', '#e0d0a8', 0.31, 0.62), yard)
    shp(cv, rect(0.30, 0.27, 0.70, 0.32), '#a8502e', bv=0.004, sh=0.3)
    det(cv, rects([(0.32 + 0.03 * k, 0.29, 0.34 + 0.03 * k, 0.315) for k in range(13)]), '#2a1408', depth=-1)
    for (wing, sgn) in ((Lw, -1), (Rw, 1)):
        shp(cv, wing, vgrad('#b8583a', '#8a3a22', 0.31, 0.62), bv=0.006, gloss=0.2, sh=0.3, ol=0.55)
        ar = []
        for k in range(9):
            t = k / 9.0
            y = 0.33 + 0.27 * t ** 1.2
            x = 0.5 + sgn * (0.10 + 0.24 * t ** 1.2) * 1.0
            s = 0.012 + 0.03 * t
            ar.append(union(rect(x - s * 0.5, y - s * 0.4, x + s * 0.5, y + s * 1.1), ell(x, y - s * 0.4, s * 0.5)))
        det(cv, union(*ar), '#2a160a', depth=-1, ol=0.35)
    cv.over('#b8583a', rect(0.0, 0.60, 1.0, 0.64))
    for k in range(14):
        t = rng.random()
        y = 0.36 + 0.24 * t
        x = 0.5 + (rng.random() - 0.5) * (0.16 + 0.5 * t)
        s = 0.04 + 0.08 * t
        h, (hx, hy), hr = person(cv, x, y, s, d=1 if rng.random() < 0.5 else -1, coat=['#d8c8a0', '#a85a3a', '#8a7a5a'][k % 3], skin='#c8916a', hair='#2a1a10', arm=(160, 170), sh=0.15)
        shp(cv, ell(hx, hy - hr * 1.3, hr * 1.4, hr * 0.9), '#ece2c4', bv=0.003, sh=0.1, ol=0.4)
    # the street front and the Tiber with its barges
    horrea_front(cv, -0.05, 1.05, 0.62, 0.80, 8, roof=False)
    ground(cv, 0.80, '#d8c8a0', '#a89870', rough=0.1, y1=0.86)
    water(cv, 0.86, '#6a9aa8', '#2a4a58', k=0.3)
    for (x, s) in ((-0.10, 0.20), (0.22, 0.22), (0.62, 0.20), (1.0, 0.22)):
        shp(cv, poly([(x - s / 2, 0.88), (x + s / 2, 0.88), (x + s * 0.42, 0.94), (x - s * 0.42, 0.94)]), vgrad('#7a5a3a', '#3a2614', 0.88, 0.94), bv=0.006, sh=0.3)
        for k in range(4):
            amphora(cv, x - s * 0.3 + k * s * 0.18, 0.885, 0.05, ang=10 if k % 2 else -8)
    for (x, d) in ((0.08, 1), (0.44, -1), (0.80, 1), (1.14, -1)):
        h, (hx, hy), hr = person(cv, x, 0.84, 0.14, d=d, coat='#c8b890', skin='#c8916a', hair='#2a1a10', arm=(160, 170), stride=0.1)
        shp(cv, ell(hx, hy - hr * 1.3, hr * 1.4, hr * 0.9), '#ece2c4', bv=0.003, sh=0.1, ol=0.4)
    person(cv, 0.60, 0.84, 0.15, d=-1, coat='#f0ece0', robe='#f0ece0', skin='#c8916a', hair='#5a4a3a', arm=(70, 80))
    shp(cv, rect(0.545, 0.735, 0.565, 0.755), '#8a6a3a', bv=0.002, sh=0.1)
    return fin(cv, 'gold', 'gold')


@reg
def hz_lazaretto():
    cv = Canvas(81311)
    sky(cv, '#3a8ad6', '#e4f0f6', 0.46, clouds=0.3)
    K.hills(cv, 0.46, '#8aa49a', 0.02)
    water(cv, 0.47, '#3a8cc4', '#0a3462', k=0.4)
    isle = poly(bez((0.04, 0.74), (0.10, 0.50), (0.40, 0.52), 10) + bez((0.40, 0.52), (0.80, 0.50), (0.86, 0.72), 10) + [(0.70, 0.80), (0.20, 0.80)])
    shp(cv, isle, vgrad('#c8b898', '#7a6a50', 0.5, 0.8), bv=0.02, gloss=0.1, sh=0.35, ol=0.6)
    cv.add('#ffffff', ell(0.45, 0.80, 0.42, 0.02, soft=3) * 0.4)
    for (x0, x1, y) in ((0.24, 0.66, 0.44), (0.20, 0.50, 0.49)):
        shp(cv, poly([(x0, y + 0.03), (x0 + 0.02, y), (x1 - 0.02, y), (x1, y + 0.03)]), '#c8603a', bv=0.006, gloss=0.2, sh=0.3)
    shp(cv, rect(0.60, 0.36, 0.66, 0.50), '#ece6da', bv=0.006, sh=0.35)
    shp(cv, poly([(0.595, 0.36), (0.63, 0.32), (0.665, 0.36)]), '#c8603a', bv=0.004, sh=0.2)
    wl = rect(0.14, 0.52, 0.72, 0.68)
    shp(cv, wl, vgrad('#f6f2ea', '#bcb4a4', 0.52, 0.68), bv=0.008, gloss=0.15, sh=0.45, ol=0.6)
    cv.mul(lines([((0.14, y), (0.72, y)) for y in np.arange(0.55, 0.68, 0.03)], mw(0.004, 0.002)) * wl, 0.15)
    det(cv, union(rect(0.39, 0.60, 0.45, 0.68), ell(0.42, 0.60, 0.03)), '#3a3024', depth=-1, ol=0.5)
    shp(cv, rect(0.70, 0.66, 0.96, 0.69), '#8a6a44', bv=0.004, gloss=0.2, sh=0.35)
    shp(cv, rects([(0.76 + 0.06 * k, 0.69, 0.768 + 0.06 * k, 0.75) for k in range(4)]), '#5a4028', bv=0.002, sh=0.2)
    shp(cv, poly([(0.70, 0.74), (0.88, 0.74), (0.86, 0.78), (0.72, 0.78)]), vgrad('#6a4a2c', '#3a2414', 0.74, 0.78), bv=0.006, gloss=0.2, sh=0.3)
    shp(cv, rect(0.79, 0.26, 0.80, 0.67), '#4a3a2a', bv=0.002, sh=0.25)
    fl = poly([(0.80, 0.26), (0.90, 0.265), (0.895, 0.30), (0.905, 0.33), (0.80, 0.325)])
    cv.glow(fl, '#ffe040', 0.02, 0.4)
    shp(cv, fl, vgrad('#fff04a', '#e0b010', 0.26, 0.33), bv=0.008, gloss=0.4, sh=0.35, ol=0.6)
    return fin(cv, 'bronze')


def lazaret_halls(cv, x0, y0, n, dx, dy, w, h, rng=None, bales=False):
    """n long stone halls stepping down toward the lower right; returns the hall boxes (back to front)."""
    out = []
    for i in range(n):
        x = x0 + dx * i
        y = y0 + dy * i
        if bales and i > 0:
            yard = rect(x - dx * 0.2, y - h * 0.15, x + w, y + 0.002)
            cv.over('#d8ccb0', yard)
            if rng is not None:
                bs = [(x + w * (0.1 + 0.8 * rng.random()), y - h * 0.08, w * 0.03, h * 0.05) for _ in range(6)]
                shp(cv, ells(bs), ['#f0ece0', '#8a5a3a', '#e8dcc0'][i % 3], bv=0.002, sh=0.2, ol=0.35)
        box(cv, x, x + w, y, h, 0.0, 0.0, '#ece6d8', vgrad('#f8f4ec', '#b8b0a0', y, y + h), bv=0.006, sh=0.4)
        shp(cv, poly([(x - w * 0.02, y + 0.002), (x + w * 0.04, y - h * 0.45), (x + w * 0.96, y - h * 0.45), (x + w * 1.02, y + 0.002)]),
            vgrad('#d8744a', '#9a3e22', y - h * 0.45, y), bv=0.006, gloss=0.2, sh=0.3, ol=0.55)
        det(cv, rects([(x + w * (0.12 + 0.2 * k), y + h * 0.3, x + w * (0.17 + 0.2 * k), y + h * 0.75) for k in range(4)]), '#3a3228', depth=-1, ol=0.35)
        out.append((x, y))
    return out


@wonder
def hz_lazareti_dubrovnik():
    cv = Canvas(81312)
    rng = cv.rng
    sky(cv, '#2a7ad8', '#e0eef8', 0.40, clouds=0.25)
    K.hills(cv, 0.30, '#9aa88a', 0.05)
    cv.over(vgrad('#c8b890', '#9a8a68', 0.30, 0.6), poly([(XMIN - 0.1, 0.34), (XMAX + 0.1, 0.30), (XMAX + 0.1, 1.1), (XMIN - 0.1, 1.1)]))
    sea = poly([(XMIN - 0.1, 0.86), (0.30, 0.86), (0.70, 0.76), (XMAX + 0.1, 0.62), (XMAX + 0.1, 1.1), (XMIN - 0.1, 1.1)]) if not ICON else \
        poly([(-0.1, 0.92), (0.40, 0.90), (0.75, 0.72), (1.1, 0.62), (1.1, 1.1), (-0.1, 1.1)])
    cv.over(vgrad('#2a8ad0', '#0a3a74', 0.6, 1.0), sea)
    cv.add('#ffffff', sea * clip01((np.sin(YN * 160 + noise(rng, 14, 2) * 6) - 0.8) * 4) * 0.3)
    # the city wall with its tower and gate
    wx1 = 0.25 if ICON else 0.10
    W_ = vgrad('#ece2cc', '#a89c84', 0.28, 0.86)
    shp(cv, union(rect(XMIN - 0.1 if not ICON else -0.1, 0.36, wx1, 0.88), merlons(XMIN - 0.1 if not ICON else -0.1, wx1, 0.36, 0.025, 0.025, 0.015)), W_, bv=0.01, gloss=0.12, sh=0.45, ol=0.6)
    cv.mul(lines([((XMIN - 0.1, y), (wx1, y)) for y in np.arange(0.40, 0.88, 0.035)], mw(0.004, 0.002)), 0.0)
    tx = wx1 - 0.08
    shp(cv, union(rect(tx - 0.07, 0.30, tx + 0.07, 0.88), merlons(tx - 0.075, tx + 0.075, 0.30, 0.025, 0.025, 0.012)), hgrad('#f4ecd8', '#9a907a', tx - 0.07, tx + 0.07), bv=0.012, gloss=0.15, sh=0.45, ol=0.6, grad=0)
    det(cv, union(rect(wx1 - 0.05, 0.40, wx1 - 0.002, 0.52), ell(wx1 - 0.026, 0.40, 0.024)), '#3a3024', depth=-1, ol=0.45)
    if not ICON:
        hb = poly([(XMIN - 0.1, 0.60), (-0.05, 0.62), (-0.05, 0.86), (XMIN - 0.1, 0.86)])
        cv.over(vgrad('#2a8ad0', '#0a3a74', 0.6, 0.9), hb)
        for (x, y) in ((-0.20, 0.70), (-0.12, 0.78)):
            shp(cv, poly([(x - 0.06, y), (x + 0.07, y), (x + 0.05, y + 0.02), (x - 0.05, y + 0.02)]), '#5a3a22', bv=0.003, sh=0.2)
            shp(cv, rect(x, y - 0.08, x + 0.004, y), '#4a3a2a', bv=0.001, sh=0)
            cv.over('#e8e0cc', poly([(x - 0.04, y - 0.075), (x + 0.004, y - 0.08), (x + 0.004, y - 0.02)]) * 0.9)
            cv.over('#c8a878', lines([((x - 0.05 + 0.015 * k, y + 0.01), (x - 0.06 + 0.015 * k, y + 0.04)) for k in range(8)], 0.002))
    # the five halls stepping down to the sea
    if ICON:
        lazaret_halls(cv, 0.28, 0.42, 5, 0.105, 0.075, 0.28, 0.09)
    else:
        lazaret_halls(cv, 0.22, 0.38, 5, 0.17, 0.075, 0.36, 0.085, rng=rng, bales=True)
    # the mule caravan on the road at the gate
    road_y = 0.40 if ICON else 0.36
    mules = [(0.40, road_y), (0.52, road_y - 0.008), (0.64, road_y - 0.016)] if ICON else [(0.42, 0.34), (0.56, 0.335), (0.70, 0.33), (0.84, 0.325), (0.98, 0.32), (1.12, 0.315)]
    s = 0.075 if ICON else 0.06
    for (x, y) in mules:
        mm = union(ell(x, y - s * 0.55, s * 0.42, s * 0.22), rects([(x - s * 0.35, y - s * 0.45, x - s * 0.28, y), (x + s * 0.28, y - s * 0.45, x + s * 0.35, y)]),
                   poly([(x - s * 0.35, y - s * 0.62), (x - s * 0.55, y - s * 0.95), (x - s * 0.66, y - s * 0.88), (x - s * 0.45, y - s * 0.5)]))
        shp(cv, mm, '#6a4a32', bv=0.004, gloss=0.2, sh=0.25, ol=0.55)
        shp(cv, ell(x + s * 0.02, y - s * 0.78, s * 0.3, s * 0.16), '#d8c8a0', bv=0.004, gloss=0.2, sh=0.15, ol=0.5)
    if not ICON:
        person(cv, 0.12, 0.46, 0.14, d=1, coat='#1a1a22', robe='#1a1a22', skin='#d8a07a', hair='#2a1a10', hat='tallcap', hatc='#1a1a22', arm=(80, 90))
        shp(cv, rect(0.165, 0.37, 0.185, 0.39), '#f0e8d0', bv=0.002, sh=0.1, ol=0.4)
        person(cv, 0.24, 0.40, 0.13, d=-1, coat='#8a5a3a', skin='#c8916a', hair='#2a1a10', arm=(60, 80))
    return fin(cv, 'gold', 'gold')


@reg
def hz_district_surveyors_office():
    cv = Canvas(81313)
    g = grain_h(cv, 0.05, 0.003)
    cv.fill(clip01(vgrad('#6a4426', '#2a1608', 0.0, 1.0) * (0.78 + 0.4 * g[..., None])))
    halo(cv, 0.3, 0.2, 0.8, '#ffd8a0', 0.15)
    bk = open_book(cv, 0.40, 0.26, 0.82, 0.70, cover='#6a3a1c', pages='#f6eed8', thick=0.05, rows=0)
    at = bk['at']
    lt = [[at(-1, t, f) for t in np.linspace(0.15, 0.85, 6)] for f in np.linspace(0.18, 0.82, 7)]
    cv.over('#7a6a5a', lines(lt, mw(0.005, 0.0025)) * 0.5)
    hp = [[at(1, 0.22, 0.85), at(1, 0.22, 0.42), at(1, 0.80, 0.42), at(1, 0.80, 0.85), at(1, 0.22, 0.85)],
          [at(1, 0.18, 0.43), at(1, 0.51, 0.16), at(1, 0.84, 0.43)]]
    for (t0, f0) in ((0.30, 0.50), (0.60, 0.50), (0.30, 0.66), (0.60, 0.66)):
        hp.append([at(1, t0, f0), at(1, t0 + 0.12, f0), at(1, t0 + 0.12, f0 + 0.11), at(1, t0, f0 + 0.11), at(1, t0, f0)])
    hp.append([at(1, 0.46, 0.85), at(1, 0.46, 0.70), at(1, 0.56, 0.70), at(1, 0.56, 0.85)])
    cv.over('#3a3a44', lines(hp, mw(0.008, 0.004)) * 0.85)
    # brass measuring tape, plumb bob
    tx, ty = 0.78, 0.76
    tape = poly([(tx - 0.06, ty + 0.04), (0.30, 0.95), (0.31, 0.985), (tx - 0.05, ty + 0.075)])
    shp(cv, tape, '#f0e0a0', bv=0.003, gloss=0.3, sh=0.35, ol=0.55)
    cv.over('#3a2a14', lines([((tx - 0.06 - (tx - 0.36) * t, ty + 0.045 + (0.95 - ty - 0.045) * t * 0.98 + 0.0), (tx - 0.06 - (tx - 0.36) * t, ty + 0.06 + (0.95 - ty - 0.045) * t * 0.98)) for t in np.linspace(0.05, 0.95, 12)], mw(0.005, 0.0025)) * 0.8)
    shp(cv, ell(tx, ty, 0.10), rgrad(tx - 0.03, ty - 0.03, 0.13, '#ffe8a0', '#8a5a14'), bv=0.035, gloss=0.75, sh=0.55, ol=0.65)
    det(cv, ring(tx, ty, 0.07, 0.07, 0.01), '#a87a2a', depth=-1)
    shp(cv, line([(tx, ty), (tx + 0.05, ty - 0.05)], mw(0.014, 0.007)), '#c8963a', bv=0.004, gloss=0.6, sh=0.2)
    shp(cv, ell(tx + 0.05, ty - 0.05, 0.016), '#2a1a0e', bv=0.006, gloss=0.5, sh=0.2)
    shp(cv, line([(0.86, 0.0), (0.86, 0.33)], mw(0.006, 0.003)), '#e8e0cc', bv=0.001, sh=0.2)
    bob = union(poly([(0.86 - 0.035, 0.35), (0.86 + 0.035, 0.35), (0.86, 0.47)]), ell(0.86, 0.35, 0.035, 0.014), rect(0.853, 0.32, 0.867, 0.35))
    shp(cv, bob, hgrad('#ffe08a', '#8a5a14', 0.82, 0.90), bv=0.012, gloss=0.8, sh=0.45, ol=0.6)
    return fin(cv, 'steel')


@reg
def hz_fire_alarm_telegraph():
    cv = Canvas(81314)
    cv.fill(vgrad('#3a2a40', '#7a5a5a', 0.0, 0.8))
    wallm = rect(-0.1, 0.0, 1.1, 0.84)
    cv.over(vgrad('#8a4434', '#3a1a12', 0.0, 0.84), wallm)
    cv.mul(bricks(0.0, 0.0, 0.10, 0.045, 0.004) * wallm, 0.3)
    halo(cv, 0.85, 0.15, 0.4, '#ffd890', 0.3)
    ground(cv, 0.84, '#5a5a60', '#24242a', rough=0.15)
    R_ = '#d8261c'
    shp(cv, union(rect(0.465, 0.60, 0.535, 0.95), poly([(0.43, 0.97), (0.57, 0.97), (0.54, 0.90), (0.46, 0.90)])), hgrad('#3a3a40', '#0e0e12', 0.43, 0.57), bv=0.012, gloss=0.5, sh=0.45, grad=0)
    det(cv, rects([(0.455, 0.66, 0.545, 0.68), (0.455, 0.80, 0.545, 0.82)]), '#2a2a2e', gloss=0.5, ol=0.4)
    bxm = rect(0.34, 0.28, 0.64, 0.62)
    shp(cv, bxm, hgrad('#ff5a46', '#8a0e08', 0.34, 0.64), bv=0.02, gloss=0.55, sh=0.5, ol=0.65, grad=0)
    shp(cv, poly([(0.33, 0.29), (0.49, 0.18), (0.65, 0.29)]), vgrad('#ff6a50', '#9a1410', 0.18, 0.29), bv=0.015, gloss=0.55, sh=0.3, ol=0.65)
    shp(cv, rect(0.32, 0.60, 0.66, 0.64), '#b81810', bv=0.008, gloss=0.5, sh=0.3)
    inside = rect(0.39, 0.33, 0.60, 0.57)
    det(cv, inside, '#1a0a08', depth=-1, ol=0.5, bv=0.012)
    shp(cv, ell(0.455, 0.40, 0.025), '#6a6e76', bv=0.008, gloss=0.6, sh=0.3, ol=0.5)
    shp(cv, union(line([(0.455, 0.40), (0.535, 0.50)], mw(0.024, 0.012)), ell(0.54, 0.505, mw(0.03, 0.016))), hgrad('#ffe08a', '#8a5a14', 0.43, 0.57), bv=0.008, gloss=0.8, sh=0.4, ol=0.55)
    door = poly([(0.39, 0.33), (0.25, 0.30), (0.25, 0.60), (0.39, 0.57)])
    shp(cv, door, hgrad('#a8140e', '#ff4a36', 0.25, 0.39), bv=0.012, gloss=0.5, sh=0.4, ol=0.6, grad=0)
    det(cv, poly([(0.37, 0.36), (0.27, 0.34), (0.27, 0.56), (0.37, 0.54)]), '#c01c14', depth=-1, ol=0.4)
    shp(cv, rect(0.47, 0.13, 0.51, 0.19), '#3a3a40', bv=0.004, sh=0.2)
    bell = union(ell(0.49, 0.13, 0.075, 0.06) * band(-1, 0.13), rect(0.415, 0.125, 0.565, 0.14))
    shp(cv, bell, rgrad(0.47, 0.09, 0.09, '#fff0a0', '#8a5a14'), bv=0.02, gloss=0.8, sh=0.45, ol=0.65)
    shp(cv, ell(0.49, 0.065, 0.012), '#c8963a', bv=0.004, gloss=0.6, sh=0.2)
    return fin(cv, 'steel')


def monument(cv, cx, base, s):
    """The Monument to the Great Fire: pedestal, fluted Doric column, gallery and gilded flaming urn."""
    P = '#efe8d8'
    shp(cv, rect(cx - 0.14 * s, base - 0.17 * s, cx + 0.14 * s, base), vgrad('#f4eee0', '#b8b0a0', base - 0.17 * s, base), bv=0.01 * s + 0.003, gloss=0.2, sh=0.5, ol=0.6)
    det(cv, rect(cx - 0.09 * s, base - 0.14 * s, cx + 0.09 * s, base - 0.04 * s), '#d0c8b4', depth=-1, ol=0.35)
    shp(cv, rect(cx - 0.155 * s, base - 0.19 * s, cx + 0.155 * s, base - 0.165 * s), P, bv=0.004, gloss=0.2, sh=0.3)
    shp(cv, rect(cx - 0.075 * s, base - 0.22 * s, cx + 0.075 * s, base - 0.19 * s), P, bv=0.004, gloss=0.2, sh=0.3)
    sh_ = rect(cx - 0.055 * s, base - 0.80 * s, cx + 0.055 * s, base - 0.22 * s)
    shp(cv, sh_, hgrad('#fffaf0', '#a8a090', cx - 0.055 * s, cx + 0.055 * s), bv=0.03 * s, gloss=0.25, sh=0.5, ol=0.6, grad=0)
    cv.mul(rects([(cx + 0.055 * s * f - 0.004 * s, base - 0.79 * s, cx + 0.055 * s * f + 0.004 * s, base - 0.23 * s) for f in (-0.6, -0.2, 0.2, 0.6)]) * sh_, 0.2)
    shp(cv, rect(cx - 0.085 * s, base - 0.835 * s, cx + 0.085 * s, base - 0.80 * s), P, bv=0.004, gloss=0.2, sh=0.3)
    cage = union(rect(cx - 0.08 * s, base - 0.87 * s, cx + 0.08 * s, base - 0.86 * s), rects([(cx - 0.08 * s + 0.032 * s * k, base - 0.87 * s, cx - 0.075 * s + 0.032 * s * k, base - 0.835 * s) for k in range(6)]))
    shp(cv, cage, '#2a2a2e', bv=0.002, gloss=0.4, sh=0.2)
    shp(cv, rect(cx - 0.03 * s, base - 0.92 * s, cx + 0.03 * s, base - 0.86 * s), P, bv=0.004, gloss=0.2, sh=0.3)
    urn = union(ell(cx, base - 0.945 * s, 0.035 * s, 0.03 * s), rect(cx - 0.012 * s, base - 0.925 * s, cx + 0.012 * s, base - 0.915 * s))
    shp(cv, urn, rgrad(cx - 0.01 * s, base - 0.955 * s, 0.05 * s, '#fff0a0', '#a87010'), bv=0.012 * s + 0.002, gloss=0.8, sh=0.3, ol=0.6)
    fl = Z()
    for (dx, h) in ((-0.025, 0.06), (0.0, 0.085), (0.025, 0.06), (-0.012, 0.07), (0.012, 0.07)):
        x = cx + dx * s
        fl = union(fl, poly([(x - 0.012 * s, base - 0.965 * s), (x + dx * 0.4 * s, base - (0.965 + h) * s), (x + 0.012 * s, base - 0.965 * s)]))
    cv.glow(fl, '#ffc040', 0.02 * s, 0.6)
    shp(cv, fl, vgrad('#fff080', '#d8901a', base - 1.05 * s, base - 0.96 * s), bv=0.006 * s + 0.002, gloss=0.8, sh=0.2, ol=0.55)


def london_house(cv, x0, x1, top, base, col='#a8523a', stone=False, rng=None):
    m = rect(x0, top, x1, base)
    shp(cv, m, vgrad(lighten(col, 0.1), darken(col, 0.3), top, base), bv=0.006, gloss=0.1, sh=0.4, ol=0.55)
    if not stone:
        cv.mul(bricks(x0, top, mw(0.04, 0.02), mw(0.016, 0.008), mw(0.003, 0.0012)) * m, 0.18)
    w = x1 - x0
    nw = max(2, int(w / 0.06))
    ws = [(x0 + w * (i + 0.3) / nw, top + (base - top) * (0.12 + 0.28 * j), x0 + w * (i + 0.7) / nw, top + (base - top) * (0.28 + 0.28 * j)) for i in range(nw) for j in range(2)]
    det(cv, rects(ws), '#2a2a32', depth=-1, ol=0.3)
    shp(cv, poly([(x0 - 0.005, top), (x0 + w * 0.15, top - (base - top) * 0.22), (x1 - w * 0.15, top - (base - top) * 0.22), (x1 + 0.005, top)]), '#5a5a62', bv=0.004, sh=0.3)
    shp(cv, rect(x1 - w * 0.25, top - (base - top) * 0.32, x1 - w * 0.12, top - (base - top) * 0.1), col, bv=0.003, sh=0.2)


@wonder
def hz_great_fire_monument():
    cv = Canvas(81315)
    if ICON:
        sky(cv, '#7aa8d8', '#f0f4f4', 0.8, clouds=0.35)
        london_house(cv, 0.04, 0.30, 0.70, 0.98, '#a8523a')
        london_house(cv, 0.70, 0.96, 0.66, 0.98, '#9a4a34')
        shp(cv, poly([(0.80, 0.66), (0.83, 0.40), (0.86, 0.66)]), '#e8e2d4', bv=0.006, sh=0.3)
        monument(cv, 0.50, 0.96, 0.92)
        return fin(cv, 'gold', 'gold')
    sky(cv, '#6a9ad0', '#f2f0e8', 0.62, clouds=0.4)
    halo(cv, 0.2, 0.1, 0.7, '#fff8e0', 0.3)
    # St Paul's under scaffolding far off, a new Wren steeple
    dx, dy = 1.12, 0.30
    shp(cv, rect(dx - 0.10, dy, dx + 0.10, dy + 0.12), '#d8d2c4', bv=0.004, sh=0.2)
    shp(cv, ell(dx, dy, 0.07, 0.08) * band(-1, dy), '#c8c2b4', bv=0.01, sh=0.2)
    cv.over('#7a5a3a', lines([((dx - 0.08 + 0.02 * k, dy - 0.10), (dx - 0.08 + 0.02 * k, dy + 0.02)) for k in range(9)] + [((dx - 0.09, dy - 0.10 + 0.03 * k), (dx + 0.09, dy - 0.10 + 0.03 * k)) for k in range(5)], 0.002) * 0.7)
    cv.over('#f2f0e8', band(0.40, 0.66) * 0.25)
    sx = -0.12
    shp(cv, union(rect(sx - 0.03, 0.34, sx + 0.03, 0.62), poly([(sx - 0.02, 0.34), (sx, 0.12), (sx + 0.02, 0.34)])), hgrad('#f4eee0', '#a8a090', sx - 0.03, sx + 0.03), bv=0.006, sh=0.35, grad=0)
    det(cv, rects([(sx - 0.006, 0.40, sx + 0.006, 0.46)]), '#2a2a32', depth=-1)
    # the street of rebuilt houses
    ground(cv, 0.80, '#a89a80', '#6a5e4a', rough=0.15)
    road = poly([(0.42, 0.66), (0.58, 0.66), (0.95, 1.05), (0.05, 1.05)])
    cv.over(vgrad('#b8a888', '#7a6a50', 0.66, 1.0), road)
    rng = cv.rng
    xs_l = [(XMIN - 0.1, 0.0), (0.0, 0.14), (0.14, 0.26), (0.26, 0.36)]
    xs_r = [(0.64, 0.74), (0.74, 0.86), (0.86, 1.0), (1.0, XMAX + 0.1)]
    for i, (a, b) in enumerate(xs_l + xs_r):
        t = 0.36 + 0.06 * (i % 3)
        london_house(cv, a, b, t, 0.82 if (i in (0, 7)) else 0.78, ['#a8523a', '#b8603e', '#9a4a34', '#e0d8c4'][i % 4], stone=(i % 4 == 3))
    monument(cv, 0.50, 0.70, 0.66)
    # carts and passers-by; a gentleman points up at the gallery
    h, (hx, hy), hr = person(cv, 0.36, 0.94, 0.26, d=1, coat='#4a2a5a', legs='#2a2a30', skin='#e0b08a', hair=None, wig=True, hat='tricorn', hatc='#1a1a1e', arm=(160, 150), arm2=(10, 10))
    person(cv, 0.28, 0.95, 0.24, d=1, coat='#8a6a3a', robe='#8a6a3a', skin='#e0b08a', hair='#3a2a1c', hat='bonnet', hatc='#e8e0cc', arm=(30, 60))
    for (x, d, c) in ((0.66, -1, '#3a4a3a'), (0.74, -1, '#6a3a2a'), (0.10, 1, '#5a4a3a'), (1.08, -1, '#3a3a4a')):
        person(cv, x, 0.90, 0.20, d=d, coat=c, skin='#e0b08a', hair='#3a2a1c', hat='tricorn', hatc='#1a1a1e', arm=(10, 20), stride=0.12)
    cx_ = 0.84
    shp(cv, rect(cx_ - 0.10, 0.80, cx_ + 0.06, 0.86), '#7a5a32', bv=0.004, gloss=0.2, sh=0.4)
    shp(cv, ells([(cx_ - 0.06 + 0.035 * k, 0.79, 0.02, 0.016) for k in range(4)]), '#9a7a4a', bv=0.004, sh=0.2)
    for x in (cx_ - 0.07, cx_ + 0.04):
        shp(cv, ring(x, 0.88, 0.035, 0.035, 0.008), '#4a3420', bv=0.002, sh=0.3)
    hm = union(ell(cx_ + 0.14, 0.82, 0.06, 0.035), rects([(cx_ + 0.10, 0.83, cx_ + 0.11, 0.90), (cx_ + 0.17, 0.83, cx_ + 0.18, 0.90)]), poly([(cx_ + 0.19, 0.80), (cx_ + 0.23, 0.77), (cx_ + 0.24, 0.80), (cx_ + 0.20, 0.83)]))
    shp(cv, hm, '#6a4a2a', bv=0.006, gloss=0.2, sh=0.35)
    return fin(cv, 'gold', 'gold')


def lifeboat(cv, x, y, s, ang=0, hull='#1e3a8a', top='#f4f4f0'):
    """A motor lifeboat seen from the side, bow to the right; ang tilts it (degrees, + = CCW)."""
    hm = poly([(x - s * 0.5, y - s * 0.12), (x + s * 0.55, y - s * 0.16), (x + s * 0.40, y + s * 0.06), (x - s * 0.44, y + s * 0.05)])
    up = poly([(x - s * 0.5, y - s * 0.12), (x + s * 0.55, y - s * 0.16), (x + s * 0.50, y - s * 0.07), (x - s * 0.48, y - s * 0.05)])
    cab = union(rrect(x - s * 0.22, y - s * 0.30, x + s * 0.14, y - s * 0.11, s * 0.03), rect(x - s * 0.36, y - s * 0.20, x - s * 0.22, y - s * 0.11))
    if ang:
        hm, up, cab = rot(hm, ang, x, y), rot(up, ang, x, y), rot(cab, ang, x, y)
    shp(cv, hm, vgrad(lighten(hull, 0.2), darken(hull, 0.35), y - s * 0.2, y + s * 0.1), bv=s * 0.04, gloss=0.5, sh=0.45, ol=0.65)
    shp(cv, up, top, bv=s * 0.02, gloss=0.5, sh=0, ol=0.5)
    shp(cv, cab, top, bv=s * 0.03, gloss=0.5, sh=0.3, ol=0.6)
    wins = rects([(x - s * 0.18 + s * 0.09 * k, y - s * 0.26, x - s * 0.12 + s * 0.09 * k, y - s * 0.20) for k in range(3)])
    det(cv, rot(wins, ang, x, y) if ang else wins, '#2a3a4a', ol=0.3)
    det(cv, rot(rect(x - s * 0.5, y - s * 0.075, x + s * 0.52, y - s * 0.06), ang, x, y) if ang else rect(x - s * 0.5, y - s * 0.075, x + s * 0.52, y - s * 0.06), '#e8401a', ol=0)


@reg
def hz_lifeboat_station():
    cv = Canvas(81316)
    sky(cv, '#56667e', '#c4ccd2', 0.52, clouds=0.5, cl='#e0e4e8')
    water(cv, 0.56, '#5a7a80', '#1a2c32', k=0.35)
    rock = poly([(-0.1, 0.40), (0.30, 0.42), (0.46, 0.60), (0.38, 0.80), (0.20, 1.1), (-0.1, 1.1)])
    n = noise(cv.rng, 14, 3)
    shp(cv, rock, clip01(vgrad('#8a8680', '#3a3836', 0.4, 1.0) * (0.75 + 0.5 * n[..., None])), bv=0.03, gloss=0.1, sh=0.3, ol=0.55)
    # the boathouse with open doors
    box(cv, 0.04, 0.34, 0.26, 0.22, 0.0, 0.0, '#c8c0b0', vgrad('#d8d0c0', '#8a8478', 0.26, 0.48), bv=0.008, sh=0.4)
    shp(cv, poly([(0.02, 0.27), (0.19, 0.13), (0.36, 0.27)]), vgrad('#5a5e66', '#2a2e34', 0.13, 0.27), bv=0.012, gloss=0.3, sh=0.4)
    det(cv, union(rect(0.12, 0.32, 0.27, 0.48), ell(0.195, 0.32, 0.075, 0.04)), '#1a1612', depth=-1, ol=0.5)
    # the slipway down into the surf
    sl = poly([(0.20, 0.47), (0.30, 0.46), (0.98, 0.88), (0.80, 0.94)])
    shp(cv, sl, vgrad('#a07850', '#5a3e24', 0.46, 0.94), bv=0.006, gloss=0.2, sh=0.4, ol=0.55)
    cv.mul(lines([((0.20 + 0.60 * t, 0.47 + 0.47 * t), (0.30 + 0.68 * t, 0.46 + 0.42 * t)) for t in np.linspace(0.05, 0.95, 14)], mw(0.005, 0.002)) * sl, 0.35)
    cv.over('#8a8e96', lines([((0.23, 0.47), (0.86, 0.92)), ((0.28, 0.465), (0.94, 0.89))], mw(0.006, 0.003)) * 0.8)
    lifeboat(cv, 0.60, 0.66, 0.38, ang=-32)
    rng = cv.rng
    foam = [(0.74 + 0.25 * rng.random(), 0.80 + 0.12 * rng.random(), 0.03 + 0.04 * rng.random(), 0.015 + 0.02 * rng.random()) for _ in range(14)]
    cv.over('#f4f8fa', blur(ells(foam), 0.006) * 0.9)
    cv.add('#ffffff', ell(0.80, 0.82, 0.08, 0.04, soft=6) * 0.5)
    for k in range(5):
        x, y = 0.70 + 0.2 * rng.random(), 0.70 + 0.08 * rng.random()
        shp(cv, ell(x, y, 0.008), '#f4f8fa', bv=0.003, gloss=0.5, sh=0.1, ol=0.3)
    return fin(cv, 'steel')


def anchor_crown(cv, cx, cy, s, col='#f0c040'):
    am = union(rect(cx - s * 0.035, cy - s * 0.30, cx + s * 0.035, cy + s * 0.32), rect(cx - s * 0.20, cy - s * 0.20, cx + s * 0.20, cy - s * 0.14),
               ring(cx, cy - s * 0.36, s * 0.06, s * 0.06, s * 0.04), arc(cx, cy + s * 0.08, s * 0.30, s * 0.26, 20, 160, s * 0.07),
               poly([(cx - s * 0.33, cy + s * 0.10), (cx - s * 0.36, cy + s * 0.22), (cx - s * 0.24, cy + s * 0.17)]),
               poly([(cx + s * 0.33, cy + s * 0.10), (cx + s * 0.36, cy + s * 0.22), (cx + s * 0.24, cy + s * 0.17)]))
    shp(cv, am, vgrad('#fff0a0', '#b8860b', cy - s * 0.4, cy + s * 0.4), bv=s * 0.03, gloss=0.8, sh=0.35, ol=0.55)
    cr = union(rect(cx - s * 0.16, cy - s * 0.52, cx + s * 0.16, cy - s * 0.47),
               poly([(cx - s * 0.16, cy - s * 0.52), (cx - s * 0.17, cy - s * 0.64), (cx - s * 0.08, cy - s * 0.57), (cx, cy - s * 0.68), (cx + s * 0.08, cy - s * 0.57), (cx + s * 0.17, cy - s * 0.64), (cx + s * 0.16, cy - s * 0.52)]))
    shp(cv, cr, vgrad('#fff0a0', '#b8860b', cy - s * 0.7, cy - s * 0.46), bv=s * 0.02, gloss=0.8, sh=0.35, ol=0.55)


def stormy_sea(cv, y0, col='#4a6a68', dark='#14242a', rng=None, k=1.0):
    m = band(y0, 1.1)
    cv.over(vgrad(col, dark, y0, 1.0), m)
    rng = rng or cv.rng
    n = noise(rng, 6, 3)
    cv.add('#c8dcdc', clip01((np.sin(XN * 30 + n * 12 + YN * 8) - 0.7) * 3) * m * 0.25 * k)
    cv.over('#eef4f4', clip01((noise(rng, 18, 2) - 0.68) * 5) * m * 0.6 * k)


@wonder
def hz_rnli():
    cv = Canvas(81317)
    rng = cv.rng
    if ICON:
        cv.fill(vgrad('#2a4a6a', '#0a1a2a', 0.0, 1.0))
        stormy_sea(cv, 0.72, '#3a5a6a', '#0a1a24', rng, 0.8)
        cx, cy, r = 0.53, 0.53, 0.29
        fl = poly([(cx - 0.21, cy - 0.15)] + [(cx - 0.21 + 0.42 * t, cy - 0.15 + 0.025 * math.sin(t * 6.3)) for t in np.linspace(0, 1, 12)] +
                  [(cx + 0.21, cy + 0.15)] + [(cx + 0.21 - 0.42 * t, cy + 0.15 + 0.025 * math.sin((1 - t) * 6.3)) for t in np.linspace(0, 1, 12)])
        shp(cv, fl, vgrad('#e8302a', '#9a120e', cy - 0.16, cy + 0.16), bv=0.012, gloss=0.3, sh=0.4, ol=0.6)
        anchor_crown(cv, cx, cy + 0.03, 0.22)
        rm = ring(cx, cy, r, r, 0.12)
        shp(cv, rm, rgrad(cx - 0.08, cy - 0.1, 0.45, '#ffffff', '#a8b0b8'), bv=0.055, depth=1.5, gloss=0.55, sh=0.55, ol=0.65)
        bands = Z()
        for a in (45, 135, 225, 315):
            bands = union(bands, rot(rect(cx - 0.02, cy - r - 0.07, cx + 0.02, cy - r + 0.07), a, cx, cy))
        det(cv, bands * rm, '#d8281e', bv=0.01, gloss=0.4, ol=0.4)
        return fin(cv, 'silver', 'silver')
    # the storm: a lifeboat climbs the wave toward the steamer on the reef
    cv.fill(vgrad('#1e2a2c', '#5a6a68', 0.0, 0.55))
    n = noise(rng, 4, 4)
    cv.over('#8a9a98', clip01((n - 0.45) * 2) * 0.4 * (YN < 0.6))
    # the stranded paddle steamer on its reef
    sx = 0.86
    shp(cv, poly([(sx - 0.14, 0.62), (sx + 0.16, 0.64), (sx + 0.24, 0.72), (sx - 0.22, 0.72)]), '#2a2624', bv=0.02, sh=0.3, ol=0.5)
    ship = rot(union(poly([(sx - 0.20, 0.50), (sx + 0.22, 0.50), (sx + 0.17, 0.58), (sx - 0.17, 0.58)]), ell(sx, 0.50, 0.07, 0.06) * band(-1, 0.52)), -12, sx, 0.56)
    shp(cv, ship, vgrad('#2a2a2e', '#0a0a0c', 0.44, 0.6), bv=0.01, gloss=0.3, sh=0.35, ol=0.6)
    shp(cv, rot(rect(sx - 0.015, 0.34, sx + 0.015, 0.48), -12, sx, 0.56), '#1a1a1e', bv=0.004, sh=0.2)
    shp(cv, rot(rect(sx - 0.10, 0.36, sx - 0.094, 0.50), -12, sx, 0.56), '#3a2a1a', bv=0.002, sh=0.1)
    shp(cv, rot(rect(sx + 0.10, 0.38, sx + 0.106, 0.50), -12, sx, 0.56), '#3a2a1a', bv=0.002, sh=0.1)
    K.puff(cv, sx + 0.06, 0.28, 0.06, n=4, col='#6a6a6a', drift=(0.05, -0.02), a=0.7)
    # the sea, the reef, and the great swell
    m_sea = band(0.60, 1.1)
    cv.over(vgrad('#3e5856', '#0e1a1c', 0.60, 1.0), m_sea)
    cv.over('#e8f0f0', clip01((noise(rng, 16, 2) - 0.66) * 5) * m_sea * 0.6)
    shp(cv, ells([(0.80, 0.63, 0.07, 0.025), (0.92, 0.645, 0.08, 0.03), (1.04, 0.635, 0.06, 0.02)]), '#1a1816', bv=0.008, sh=0, ol=0.5)
    cv.over('#f2f6f6', blur(ells([(0.75, 0.645, 0.05, 0.012), (0.98, 0.665, 0.07, 0.012), (1.09, 0.65, 0.04, 0.01)]), 0.006) * 0.8)
    back = bez((XMIN - 0.1, 0.86), (0.20, 0.80), (0.46, 0.40), 20)
    front = bez((0.46, 0.40), (0.58, 0.46), (0.66, 0.78), 14)
    wave = poly(back + front[1:] + [(0.78, 0.86), (XMAX + 0.1, 0.88), (XMAX + 0.1, 1.1), (XMIN - 0.1, 1.1)])
    cv.over(vgrad('#5e807a', '#13242a', 0.40, 1.0), wave)
    cv.add('#9ac0b8', wave * clip01(1 - np.sqrt((XN - 0.44) ** 2 + (YN - 0.46) ** 2) / 0.25) * 0.35)
    for k in range(6):
        off = 0.03 + 0.05 * k
        st_ = bez((0.0 + 0.04 * k, 0.86 + 0.01 * k), (0.20 + 0.02 * k, 0.78 + off * 0.3), (0.42 - 0.03 * k, 0.46 + off), 14)
        cv.add('#d8ece8', line(st_, 0.003) * wave * 0.35)
    foam = poly(bez((0.36, 0.47), (0.44, 0.37), (0.52, 0.40), 10) + bez((0.52, 0.40), (0.62, 0.44), (0.64, 0.62), 10) + bez((0.64, 0.62), (0.56, 0.50), (0.50, 0.46), 8) + [(0.42, 0.47)])
    cv.over('#f4f8f8', blur(foam, 0.006) * 0.95)
    cv.over('#eef4f4', blur(ells([(0.46 + 0.14 * rng.random(), 0.34 + 0.06 * rng.random(), 0.02 + 0.02 * rng.random(), 0.012 + 0.012 * rng.random()) for _ in range(12)]), 0.01) * 0.8)
    cv.over('#e8f0f0', blur(ells([(0.64 + 0.1 * rng.random(), 0.66 + 0.15 * rng.random(), 0.04, 0.012) for _ in range(6)]), 0.01) * 0.6)
    # the lifeboat climbing the back of the swell, her crew in cork jackets at the oars
    bx, by, A = 0.26, 0.66, 30

    def B(pts):
        return rp(pts, -A, (bx, by))
    for k in range(6):
        px, py = B([(bx - 0.10 + 0.04 * k, by - 0.035)])[0]
        shp(cv, rrect(px - 0.012, py - 0.035, px + 0.012, py + 0.01, 0.006), '#d8b048', bv=0.004, gloss=0.3, sh=0.2, ol=0.5)
        det(cv, ell(px - 0.002, py - 0.048, 0.011), '#d8a07a', ol=0.4)
        det(cv, ell(px - 0.002, py - 0.056, 0.013, 0.007) * band(-1, py - 0.052), '#1a1a1e', ol=0.3)
    hull = poly(B([(bx - 0.15, by - 0.035), (bx + 0.17, by - 0.06), (bx + 0.15, by - 0.02), (bx + 0.10, by + 0.035), (bx - 0.12, by + 0.035), (bx - 0.16, by - 0.01)]))
    shp(cv, hull, vgrad('#3a6ad8', '#14306a', by - 0.12, by + 0.06), bv=0.012, gloss=0.4, sh=0.35, ol=0.65)
    det(cv, line(B([(bx - 0.15, by - 0.03), (bx + 0.17, by - 0.055)]), 0.006), '#f0f0e8', ol=0)
    oars = [B([(bx - 0.10 + 0.04 * k, by - 0.03), (bx - 0.16 + 0.04 * k, by + 0.08)]) for k in range(6)]
    cv.over('#c8a878', lines(oars, 0.0045))
    tips = [B([(bx - 0.16 + 0.04 * k, by + 0.08)])[0] for k in range(6)]
    cv.add('#ffffff', blur(ells([(x, y, 0.015, 0.006) for (x, y) in tips]), 0.004) * 0.6)
    bw = B([(bx + 0.18, by - 0.03)])[0]
    cv.over('#f4f8f8', blur(ell(bw[0], bw[1], 0.04, 0.02), 0.006) * 0.8)
    # the shore: harbour tower, townsfolk with lanterns hauling the ropes
    shore = poly([(XMIN - 0.1, 0.62), (-0.08, 0.62), (0.06, 0.74), (0.10, 0.82), (0.0, 1.1), (XMIN - 0.1, 1.1)])
    shp(cv, shore, vgrad('#4a4440', '#1a1816', 0.6, 1.0), bv=0.02, sh=0.3)
    tx = -0.16
    shp(cv, rect(tx - 0.045, 0.30, tx + 0.045, 0.64), hgrad('#c8c0b0', '#6a645a', tx - 0.045, tx + 0.045), bv=0.012, sh=0.4, grad=0)
    shp(cv, rect(tx - 0.055, 0.28, tx + 0.055, 0.31), '#8a847a', bv=0.004, sh=0.3)
    glowdot(cv, tx, 0.25, 0.02, '#ffd070', 3.0, 0.9)
    cv.over('#f4f8f8', blur(ells([(tx + 0.08, 0.50, 0.06, 0.08), (tx + 0.12, 0.42, 0.05, 0.06)]), 0.02) * 0.5)
    cv.over('#c8b090', lines([((0.0, 0.76), (0.20, 0.66)), ((-0.02, 0.80), (0.21, 0.67))], 0.003) * 0.8)
    for (x, y) in ((-0.20, 0.78), (-0.13, 0.80), (-0.06, 0.82), (0.02, 0.86)):
        h, (hx, hy), hr = person(cv, x, y, 0.13, d=1, coat=['#3a3a44', '#5a3a2a', '#2a3a4a'][int(x * 100) % 3], skin='#e0b08a', hair='#3a2a1c', arm=(100, 80), arm2=(110, 90), lean=0.3)
        glowdot(cv, x - 0.02, y - 0.06, 0.008, '#ffc860', 3.0, 0.9)
    return fin(cv, 'silver', 'silver')


@reg
def hz_wardens_post():
    cv = Canvas(81318)
    bg(cv, '#2c3c5c', '#080c16', cy=0.35)
    for a in (-30, 15):
        bm = rot(poly([(0.5, 1.2), (0.47, -0.3), (0.53, -0.3)], soft=8), a, 0.5, 1.2)
        cv.add('#c8d8f0', bm * 0.12)
    for (x, y, w, h) in ((0.20, 0.88, 0.30, 0.10), (0.50, 0.89, 0.30, 0.10), (0.80, 0.88, 0.30, 0.10), (0.35, 0.78, 0.30, 0.10), (0.65, 0.78, 0.30, 0.10)):
        bag = union(rrect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, h * 0.45), ell(x - w / 2, y, h * 0.22, h * 0.28), ell(x + w / 2, y, h * 0.22, h * 0.28))
        shp(cv, bag, vgrad('#d8c494', '#7a6840', y - h / 2, y + h / 2), bv=0.03, gloss=0.15, sh=0.45, ol=0.6)
        cv.mul(lines([((x - w * 0.4, y - h * 0.15), (x + w * 0.4, y - h * 0.2)), ((x - w * 0.3, y + h * 0.15), (x + w * 0.35, y + h * 0.12))], mw(0.005, 0.0025)) * bag, 0.3)
        det(cv, rects([(x - w / 2 + 0.01, y - h * 0.4, x - w / 2 + 0.022, y + h * 0.4), (x + w / 2 - 0.022, y - h * 0.4, x + w / 2 - 0.01, y + h * 0.4)]) * bag, '#8a6a3a', ol=0)
    hx, hy, A = 0.44, 0.60, 9
    OD = '#3a3e44'
    shp(cv, line(bez((hx - 0.24, hy + 0.04), (hx - 0.14, hy + 0.20), (hx + 0.04, hy + 0.15), 12), mw(0.018, 0.009)), '#7a4e26', bv=0.004, gloss=0.3, sh=0.35, ol=0.55)
    shp(cv, ell(hx + 0.04, hy + 0.15, 0.022, 0.016), '#c8b070', bv=0.004, gloss=0.6, sh=0.2)
    under = rot(ell(hx, hy + 0.012, 0.30, 0.072), A, hx, hy)
    brim = rot(ell(hx, hy, 0.315, 0.072), A, hx, hy)
    shp(cv, union(under, brim), '#101112', bv=0.01, gloss=0.2, sh=0.55, ol=0.65)
    shp(cv, brim, vgrad(lighten(OD, 0.15), darken(OD, 0.45), hy - 0.07, hy + 0.07), bv=0.02, gloss=0.55, sh=0, ol=0.6)
    det(cv, edge(brim, mw(0.018, 0.009)), '#f4f4f0', gloss=0.5, ol=0)
    bowl_ = rot(ell(hx, hy - 0.004, 0.19, 0.13) * band(-1, hy - 0.004), A, hx, hy)
    shp(cv, bowl_, rgrad(hx - 0.08, hy - 0.11, 0.28, '#9aa2ac', darken(OD, 0.5)), bv=0.07, depth=1.4, gloss=0.85, sh=0.3, ol=0.65)
    rx0, ry0 = rp([(hx, hy - 0.125)], -A, (hx, hy))[0]
    shp(cv, ell(rx0, ry0, 0.016, 0.011), lighten(OD, 0.3), bv=0.006, gloss=0.7, sh=0.2, ol=0.5)
    rx_, ry_ = 0.84, 0.42
    shp(cv, rrect(rx_ - 0.025, ry_ + 0.02, rx_ + 0.025, ry_ + 0.32, 0.012), vgrad('#b07840', '#5a3412', ry_, ry_ + 0.32), bv=0.012, gloss=0.4, sh=0.45, ol=0.6)
    fr = rot(rrect(rx_ - 0.035, ry_ - 0.24, rx_ + 0.035, ry_ + 0.03, 0.014), -14, rx_, ry_)
    shp(cv, fr, hgrad('#e0aa6a', '#7a4a1e', rx_ - 0.05, rx_ + 0.05), bv=0.014, gloss=0.4, sh=0.45, ol=0.6, grad=0)
    det(cv, rot(rect(rx_ - 0.014, ry_ - 0.20, rx_ + 0.014, ry_ - 0.02), -14, rx_, ry_), '#8a5426', depth=-1, ol=0.3)
    shp(cv, K.gear(rx_, ry_, 0.05, 10, 0.3), '#9aa0a8', bv=0.008, gloss=0.6, sh=0.35, ol=0.6)
    return fin(cv, 'steel')


@wonder
def hz_delta_works():
    cv = Canvas(81319)
    rng = cv.rng
    hor = 0.42
    cv.fill(vgrad('#28323e', '#aab2b6', 0.0, hor))
    n = noise(rng, 4, 4)
    cv.over('#dde2e4', clip01((n - 0.5) * 2.5) * 0.5 * (YN < hor))
    cv.mul(clip01((noise(rng, 3, 3) - 0.55) * 3) * (YN < hor - 0.06), 0.35)
    if ICON:
        P0, VP, N, H0, W0, q = (0.08, 0.98), (0.97, hor), 8, 0.46, 0.08, 0.74
    else:
        P0, VP, N, H0, W0, q = (-0.16, 1.0), (1.34, hor), 13, 0.48, 0.075, 0.80

    def at(s, f=0.0):
        """Point of the barrier at perspective scale s (1 = nearest pier, 0 = vanishing point), f pier heights above the water."""
        return (VP[0] + (P0[0] - VP[0]) * s, VP[1] + (P0[1] - VP[1]) * s - H0 * s * f)
    far = at(1.6)
    rough = poly([(XMIN - 0.8, hor), VP, far, (XMIN - 0.8, far[1])])
    calm = poly([VP, (XMAX + 0.3, hor), (XMAX + 0.3, 1.4), far])
    cv.over(vgrad('#3e5450', '#121c1c', hor, 1.0), rough)
    cv.add('#c8dcdc', clip01((np.sin(XN * 34 + noise(rng, 6, 3) * 12 + YN * 10) - 0.7) * 3) * rough * 0.3)
    cv.over('#eef4f4', clip01((noise(rng, 18, 2) - 0.66) * 5) * rough * 0.7)
    cv.over(vgrad('#9aaab2', '#4a5c66', hor, 1.0), calm)
    cv.add('#ffffff', calm * clip01((np.sin(YN * 120 + noise(rng, 30, 2) * 3) - 0.9) * 8) * 0.22)
    if WIDE:
        dike = poly([(0.96, 1.05), (1.02, 0.90), (XMAX + 0.1, 0.80), (XMAX + 0.1, 1.05)])
        cv.over(vgrad('#7aa04a', '#3a6a2a', 0.8, 1.0), dike)
        cv.over('#d8d0b8', poly([(1.01, 0.93), (XMAX + 0.1, 0.83), (XMAX + 0.1, 0.845), (1.01, 0.945)]))
        shp(cv, union(rect(1.165, 0.70, 1.185, 0.84), poly([(1.16, 0.70), (1.175, 0.63), (1.19, 0.70)])), '#8a6a52', bv=0.003, sh=0.25)
        shp(cv, rects([(1.09, 0.80, 1.15, 0.86), (1.20, 0.78, 1.25, 0.84)]), '#a85a3a', bv=0.003, sh=0.25)
        shp(cv, polys([[(1.085, 0.80), (1.12, 0.77), (1.155, 0.80)], [(1.195, 0.78), (1.225, 0.75), (1.255, 0.78)]]), '#4a4e56', bv=0.003, sh=0.2)
    # the barrier, from its far end to the nearest pier
    piers = [(q ** i, i) for i in range(N)]
    for (s, i) in piers[::-1]:
        x, yb = at(s)
        w = W0 * s
        h = H0 * s
        if i + 1 < N:
            s2 = q ** (i + 1)
            x2, yb2 = at(s2)
            w2 = W0 * s2
            h2 = H0 * s2
            gate = poly([(x + w / 2, yb - h * 0.58), (x2 - w2 / 2, yb2 - h2 * 0.58), (x2 - w2 / 2, yb2 - h2 * 0.04), (x + w / 2, yb - h * 0.04)])
            shp(cv, gate, '#4a5a6a', bv=0.004 * s + 0.001, gloss=0.4, sh=0, ol=0.55)
            cv.mul(lines([[(x + w / 2, yb - h * f), (x2 - w2 / 2, yb2 - h2 * f)] for f in (0.42, 0.26)], max(0.0015, mw(0.006, 0.003) * s)) * gate, 0.35)
            spr = ells([((x + x2) / 2 + rng.uniform(-0.3, 0.3) * (x2 - x), (yb + yb2) / 2 - (h + h2) / 2 * (0.62 + 0.14 * rng.random()),
                         (x2 - x) * (0.25 + 0.2 * rng.random()), (h + h2) / 2 * (0.08 + 0.06 * rng.random())) for _ in range(2)])
            cv.over('#f4f8f8', blur(spr, 0.006 * s + 0.002) * 0.9)
        pm = union(rect(x - w / 2, yb - h, x + w / 2, yb + 0.01 * s),
                   poly([(x - w * 0.75, yb - h * 0.1), (x + w * 0.75, yb - h * 0.1), (x + w * 0.9, yb + 0.012 * s), (x - w * 0.9, yb + 0.012 * s)]))
        shp(cv, pm, hgrad('#f0eee8', '#6a6862', x - w * 0.8, x + w * 0.8), bv=w * 0.25, gloss=0.2, sh=0.35, ol=0.6, grad=0)
        cv.add('#ffffff', ell(x, yb + 0.01 * s, w * 1.2, 0.012 * s + 0.002) * 0.4)
    # the deck over the piers and its lamps
    shp(cv, poly([at(1.3, 1.04), VP, at(1.3, 0.90)]), '#d8d6d0', bv=0.006, gloss=0.3, sh=0.4, ol=0.6)
    shp(cv, poly([at(1.3, 0.70), VP, at(1.3, 0.62)]), '#a8a6a0', bv=0.004, gloss=0.2, sh=0.3, ol=0.5)
    for (s, i) in piers:
        lx, ly = at(s, 1.04)
        cv.over('#3a3e44', line([(lx, ly), (lx, ly - 0.07 * s)], max(0.0015, 0.008 * s)))
        glowdot(cv, lx, ly - 0.07 * s, max(0.002, 0.008 * s), '#ffe8b0', 3.0, 0.8)
    if not ICON:
        for (s, c) in ((0.66, '#c02a20'), (0.42, '#e8e8e8'), (0.27, '#2a4a8a')):
            cx_, cy_ = at(s, 1.04)
            shp(cv, rrect(cx_ - 0.035 * s, cy_ - 0.035 * s, cx_ + 0.035 * s, cy_ - 0.002, 0.01 * s), c, bv=0.003, gloss=0.5, sh=0.2, ol=0.5)
    return fin(cv, 'gold', 'gold')


def laurel(cv, cx, cy, r, a_top=55, col='#c8b040'):
    """A laurel wreath: two branches rising from the bottom and stopping a_top degrees short of the top."""
    lv, st = [], []
    for sg in (-1, 1):
        pts = []
        for i in range(19):
            t = i / 18.0
            a = math.radians(90 + sg * (0 + (180 - a_top) * t))
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        st.append(pts)
        for i in range(1, 18, 2):
            x, y = pts[i]
            x2, y2 = pts[min(18, i + 1)]
            base_ang = math.degrees(math.atan2(y2 - y, x2 - x))
            for side in (-1, 1):
                lv.append(leafp(x, y, r * 0.30, base_ang + side * 38, 0.42))
    shp(cv, lines(st, mw(0.012, 0.006)), darken(col, 0.3), bv=0.003, sh=0.3, ol=0.5)
    shp(cv, polys(lv), vgrad(lighten(col, 0.3), darken(col, 0.3), cy - r, cy + r), bv=mw(0.012, 0.006), gloss=0.6, sh=0.35, ol=0.55)


def handbell(cv, cx, top, s, col='#c8862a'):
    prof = bez((cx - s * 0.12, top + s * 0.30), (cx - s * 0.14, top + s * 0.62), (cx - s * 0.30, top + s * 0.78), 10)
    pts = [(cx - s * 0.10, top + s * 0.24)] + prof + [(cx - s * 0.32, top + s * 0.84), (cx + s * 0.32, top + s * 0.84)] + [(cx + (cx - x), y) for (x, y) in prof[::-1]] + [(cx + s * 0.10, top + s * 0.24)]
    bm = union(poly(pts), ell(cx, top + s * 0.26, s * 0.12, s * 0.06))
    shp(cv, ell(cx, top + s * 0.86, s * 0.06), '#5a3a14', bv=0.006, gloss=0.5, sh=0.3)
    shp(cv, bm, hgrad(lighten(col, 0.4), darken(col, 0.45), cx - s * 0.32, cx + s * 0.32), bv=s * 0.08, depth=1.3, gloss=0.75, sh=0.55, ol=0.65, grad=0)
    det(cv, ell(cx, top + s * 0.84, s * 0.32, s * 0.035), darken(col, 0.3), ol=0.4)
    det(cv, rect(cx - s * 0.30, top + s * 0.74, cx + s * 0.30, top + s * 0.77) * poly(pts), lighten(col, 0.2), ol=0)
    hm = union(rrect(cx - s * 0.045, top, cx + s * 0.045, top + s * 0.24, s * 0.03), ell(cx, top, s * 0.065, s * 0.05))
    shp(cv, hm, hgrad('#5a3a22', '#1a0e06', cx - s * 0.06, cx + s * 0.06), bv=s * 0.03, gloss=0.6, sh=0.3, ol=0.6, grad=0)


@wonder
def hz_capstone_bell():
    cv = Canvas(81320)
    if ICON:
        bg(cv, '#9a2420', '#2a0604', cy=0.45)
        laurel(cv, 0.52, 0.55, 0.34, a_top=58, col='#d8b840')
        open_book(cv, 0.52, 0.70, 0.86, 0.46, cover='#4a1410', pages='#f6ecd2', thick=0.035, rows=4)
        handbell(cv, 0.52, 0.22, 0.48)
        return fin(cv, 'silver', 'silver')
    # the lecture room: the table map of a town and the services planning an exercise
    g = grain_v(cv, 0.06, 0.002)
    cv.fill(clip01(vgrad('#7a5030', '#3a2210', 0.0, 0.66) * (0.8 + 0.35 * g[..., None])))
    for (x0, x1) in ((-0.20, -0.04), (0.12, 0.30), (0.70, 0.88), (1.04, 1.20)):
        win = rect(x0, 0.06, x1, 0.50)
        cv.over(vgrad('#a8c8e8', '#e8f0f4', 0.06, 0.3), win)
        cv.over(vgrad('#6aa04a', '#3a7a2a', 0.36, 0.50), rect(x0, 0.36, x1, 0.50) * win)
        for k in range(2):
            tx = x0 + (x1 - x0) * (0.3 + 0.4 * k)
            cv.over('#2a5a2a', ell(tx, 0.31, 0.04, 0.06) * win)
        shp(cv, sub(rect(x0 - 0.012, 0.05, x1 + 0.012, 0.51), win), '#f0ece0', bv=0.004, sh=0.35)
        det(cv, rects([((x0 + x1) / 2 - 0.004, 0.06, (x0 + x1) / 2 + 0.004, 0.50), (x0, 0.20, x1, 0.206), (x0, 0.35, x1, 0.356)]), '#f0ece0', ol=0.3)
    cv.over(vgrad('#5a3a22', '#2a1a0c', 0.66, 1.0), band(0.66, 1.1))
    people = [(0.10, 0.82, '#1a2440', 'beret', 1), (0.24, 0.80, '#2a2a30', 'peaked', 1), (0.40, 0.78, '#6a5a44', None, 1),
              (0.62, 0.78, '#e8e8e4', 'cap', -1), (0.78, 0.80, '#1a2440', 'helmet', -1), (0.92, 0.82, '#1a2440', 'beret', -1),
              (-0.10, 0.84, '#5a4a3a', None, 1), (1.10, 0.84, '#2a3a2a', 'peaked', -1)]
    for (x, b, c, h_, d) in people:
        h, (hx, hy), hr = person(cv, x, b, 0.40, d=d, coat=c, skin='#e8b890', hair=['#3a2a1c', '#7a5a3a', '#8a8a8a'][int(x * 50) % 3], arm=(80, 110), arm2=(60, 90), lean=0.45)
        hat(cv, hx, hy, hr, h_, {'beret': '#1a2440', 'peaked': '#1a1e2a', 'cap': '#e8e8e4', 'helmet': '#d8d8d4'}.get(h_, '#1a1a1a'), d)
    tm = poly([(0.06, 0.66), (0.94, 0.66), (1.04, 0.86), (-0.04, 0.86)])
    shp(cv, tm, vgrad('#c8d0b8', '#9aa890', 0.66, 0.86), bv=0.008, gloss=0.15, sh=0.5, ol=0.6)
    rng = cv.rng
    st = [[(0.1 + 0.8 * rng.random(), 0.67), (0.0 + rng.random(), 0.85)] for _ in range(6)] + [[(0.0, 0.70 + 0.04 * k), (1.0, 0.70 + 0.04 * k)] for k in range(4)]
    cv.mul(lines(st, 0.004) * tm, 0.3)
    cv.over('#7a9ac0', poly([(0.62, 0.66), (0.70, 0.66), (0.80, 0.86), (0.66, 0.86)]) * tm * 0.7)
    blocks = [(0.2 + 0.6 * rng.random(), 0.69 + 0.15 * rng.random()) for _ in range(9)]
    for i, (x, y) in enumerate(blocks):
        box(cv, x - 0.015, x + 0.015, y, 0.012, 0.004, 0.006, '#c8a070', '#8a6a40', bv=0.002, sh=0.3)
    pins = [(0.1 + 0.8 * rng.random(), 0.68 + 0.17 * rng.random(), ['#e83a2a', '#2a6ae8', '#f0c020', '#2aa84a'][k % 4]) for k in range(18)]
    for (x, y, c) in pins:
        cv.over('#2a2a2a', line([(x, y), (x, y - 0.02)], 0.002))
        cv.over(c, ell(x, y - 0.022, 0.006))
    shp(cv, rect(-0.04, 0.86, 1.04, 0.90), '#5a3418', bv=0.006, gloss=0.4, sh=0.4)
    handbell(cv, 0.30, 0.60, 0.10)
    shp(cv, union(rrect(0.70, 0.635, 0.76, 0.655, 0.008), ell(0.73, 0.632, 0.03, 0.01)), '#1a1a1a', bv=0.004, gloss=0.6, sh=0.3)
    return fin(cv, 'silver', 'silver')


@reg
def hz_flare_watch_station():
    cv = Canvas(81321)
    cv.fill(vgrad('#020206', '#0a0a18', 0.0, 1.0))
    starfield(cv, 120, 0.6, big=2)
    sx, sy, sr = 0.98, 0.08, 0.30
    halo(cv, sx, sy, sr * 2.2, '#ff8a20', 0.6)
    n = noise(cv.rng, 20, 3)
    disc, lam = orb(cv, sx, sy, sr, clip01(full3('#ff9a2a') * (0.75 + 0.5 * n[..., None])), light=(0, 0, 1), amb=0.6)
    a0, a1 = math.radians(150), math.radians(120)
    p0 = (sx + sr * math.cos(a0), sy + sr * math.sin(a0))
    p1 = (sx + sr * math.cos(a1), sy + sr * math.sin(a1))
    loop = bez(p0, (sx - sr * 1.55, sy + sr * 1.6), p1, 30)
    lm = line(loop, mw(0.030, 0.014))
    cv.glow(lm, '#ffb030', 0.05, 1.0)
    cv.over('#fff2b0', lm)
    hull = ell(0.40, 1.40, 1.05, 0.70)
    shp(cv, hull, vgrad('#c8ccd2', '#4a5058', 0.7, 1.0), bv=0.03, gloss=0.4, sh=0, ol=0.6)
    cv.mul(lines([((x, 0.6), (x - 0.1, 1.1)) for x in np.arange(-0.2, 1.3, 0.12)] + [((-0.2, 0.86), (1.2, 0.80)), ((-0.2, 0.96), (1.2, 0.90))], mw(0.004, 0.002)) * hull, 0.3)
    cv.add('#ffb070', clip01(hull - shift(hull, -0.01, 0.01)) * 0.5)
    shp(cv, rect(0.25, 0.64, 0.29, 0.76), '#8a929e', bv=0.006, gloss=0.4, sh=0.3)
    bowl(cv, 0.28, 0.58, 0.11, k=0.5, ang=-40, col='#eef2f6', back='#6a737e', axis=(-0.55, 0.55))
    mx = 0.62
    shp(cv, rect(mx - 0.008, 0.30, mx + 0.008, 0.74), hgrad('#e0e4ea', '#6a727e', mx - 0.01, mx + 0.01), bv=0.004, gloss=0.6, sh=0.35)
    shp(cv, rect(mx - 0.004, 0.40, mx + 0.16, 0.41), '#9aa2ae', bv=0.002, gloss=0.5, sh=0.2)
    shp(cv, rrect(mx + 0.12, 0.38, mx + 0.18, 0.43, 0.006), '#e8c060', bv=0.006, gloss=0.7, sh=0.25)
    shp(cv, rrect(mx - 0.03, 0.30, mx + 0.03, 0.34, 0.008), '#e8ecf0', bv=0.006, gloss=0.6, sh=0.25)
    shp(cv, rrect(mx - 0.04, 0.52, mx + 0.04, 0.58, 0.008), '#d8dce2', bv=0.006, gloss=0.5, sh=0.25)
    glowdot(cv, mx, 0.29, mw(0.008, 0.004), '#ff5a4a', 3, 0.9)
    shp(cv, ell(mx, 0.75, 0.05, 0.015), '#6a727e', bv=0.004, sh=0.3)
    return fin(cv, 'steel')


def shield(cx, cy, s):
    return union(rect(cx - s * 0.5, cy - s * 0.55, cx + s * 0.5, cy), ell(cx, cy, s * 0.5, s * 0.55) * band(cy, 2),
                 poly([(cx - s * 0.5, cy), (cx, cy + s * 0.65), (cx + s * 0.5, cy)]) * 0)


@reg
def hz_local_resilience_forum():
    cv = Canvas(81322)
    cv.fill(rgrad(0.5, 0.5, 0.75, '#4a5a72', '#1a2232'))
    n = noise(cv.rng, 40, 2)
    cv.img = clip01(cv.img * (0.92 + 0.16 * n[..., None]))
    cx, cy, R = 0.5, 0.5, 0.31
    for k in range(5):
        a = math.radians(-90 + 72 * k + 36)
        x, y = cx + (R + 0.08) * math.cos(a), cy + (R + 0.08) * math.sin(a)
        shp(cv, rot(rrect(x - 0.065, y - 0.05, x + 0.065, y + 0.05, 0.02), -math.degrees(a) - 90, x, y), '#2a2e38', bv=0.015, gloss=0.3, sh=0.45, ol=0.6)
    shp(cv, ell(cx, cy, R), rgrad(cx - 0.1, cy - 0.12, R * 1.6, '#f4ece0', '#b8a888'), bv=0.03, gloss=0.35, sh=0.55, ol=0.65)
    reg_ = rect(cx - 0.09, cy - 0.11, cx + 0.09, cy + 0.11)
    shp(cv, reg_, '#fbfaf6', bv=0.006, gloss=0.1, sh=0.4, ol=0.6)
    det(cv, sub(reg_, rect(cx - 0.075, cy - 0.095, cx + 0.075, cy + 0.095)), '#d8281e', ol=0)
    cols = [['#3aa84a', '#f0c020', '#e8401a'], ['#3aa84a', '#f0c020', '#f0c020'], ['#3aa84a', '#3aa84a', '#f0c020']]
    for i in range(3):
        for j in range(3):
            x0, y0 = cx - 0.06 + 0.04 * i, cy - 0.075 + 0.04 * j
            cv.over(cols[2 - j][i], rect(x0 + 0.003, y0 + 0.003, x0 + 0.037, y0 + 0.037))
    cv.over('#5a5a60', rects([(cx - 0.06, cy + 0.05 + 0.012 * k, cx + 0.06, cy + 0.054 + 0.012 * k) for k in range(3)]) * 0.8)
    badges = [('#2a4ab8', 'star'), ('#d8281e', 'flame'), ('#1e8a3a', 'aster'), ('#e8b820', 'tower'), ('#2a9ab0', 'drop')]
    for k, (c, emb) in enumerate(badges):
        a = math.radians(-90 + 72 * k + 36)
        x, y = cx + R * 0.70 * math.cos(a), cy + R * 0.70 * math.sin(a)
        sm = union(rect(x - 0.045, y - 0.05, x + 0.045, y + 0.005), ell(x, y + 0.005, 0.045, 0.05) * band(y + 0.005, 2))
        shp(cv, sm, c, bv=0.012, gloss=0.5, sh=0.4, ol=0.6)
        if emb == 'star':
            det(cv, star(x, y - 0.005, 0.03, 5, 0.45), '#ffffff', ol=0.3)
        elif emb == 'flame':
            det(cv, union(ell(x, y + 0.01, 0.02, 0.018), poly([(x - 0.018, y + 0.008), (x, y - 0.04), (x + 0.018, y + 0.008)])), '#ffd040', ol=0.3)
        elif emb == 'aster':
            det(cv, union(*[rot(rect(x - 0.007, y - 0.03, x + 0.007, y + 0.03), a_, x, y - 0.002) for a_ in (0, 60, 120)]), '#ffffff', ol=0.3)
        elif emb == 'tower':
            det(cv, union(rect(x - 0.018, y - 0.02, x + 0.018, y + 0.025), merlons(x - 0.022, x + 0.022, y - 0.02, 0.01, 0.012, 0.006)), '#3a2a10', ol=0.3)
        else:
            det(cv, X.drop(x, y - 0.002, 0.06), '#ffffff', ol=0.3)
    return fin(cv, 'steel')


def quarter_clock(cv, cx, cy, r, face='#121212', dot='#ffffff', minute=-108.0, hour=-90.5, mcol='#d8201a', hcol='#ffffff', w=None):
    """The upper-left quadrant of a clock face (nine to twelve), centre at (cx, cy)."""
    q = pie(cx, cy, r, 180, 270)
    cv.over(face, q)
    ds = []
    for k in range(16):
        a = math.radians(180 + 6 * k)
        big = (k % 5 == 0)
        rr = r * (0.84 if big else 0.86)
        ds.append((cx + rr * math.cos(a), cy + rr * math.sin(a), r * (0.045 if big else 0.016), r * (0.045 if big else 0.016)))
    cv.over(dot, ells(ds))
    w = w or r * 0.045
    ha, ma = math.radians(hour), math.radians(minute)
    cv.over(hcol, line([(cx, cy), (cx + r * 0.52 * math.cos(ha), cy + r * 0.52 * math.sin(ha))], w * 1.3) * q)
    cv.over(mcol, line([(cx, cy), (cx + r * 0.78 * math.cos(ma), cy + r * 0.78 * math.sin(ma))], w) * q)
    return q


@wonder
def hz_doomsday_clock():
    cv = Canvas(81321 + 2)
    if ICON:
        cv.fill(rgrad(0.55, 0.55, 0.9, '#fbfaf6', '#d8d4ca'))
        q = quarter_clock(cv, 0.72, 0.74, 0.62, minute=-112.0, hour=-97.0, w=0.034)
        cv.mul(blur(shift(q, 0.012, 0.016), 0.012) * (1 - q), 0.35)
        return fin(cv, 'gold', 'gold')
    # Chicago, 1947: the cover on the drawing board
    cv.fill(vgrad('#5a4a3c', '#2a2018', 0.0, 0.7))
    wx0, wx1 = 0.56, 1.20
    win = rect(wx0, 0.06, wx1, 0.52)
    cv.over(vgrad('#3a3a6a', '#f0a070', 0.06, 0.52), win)
    rng = cv.rng
    for k in range(12):
        bx = wx0 + 0.05 * k + 0.02 * rng.random()
        bt = 0.22 + 0.2 * rng.random()
        cv.over('#2a2a34', rect(bx, bt, bx + 0.045, 0.52) * win)
        cv.add('#ffd890', rects([(bx + 0.008 + 0.012 * i, bt + 0.02 + 0.03 * j, bx + 0.014 + 0.012 * i, bt + 0.032 + 0.03 * j) for i in range(3) for j in range(8) if rng.random() < 0.4]) * win * 0.7)
    shp(cv, sub(rect(wx0 - 0.015, 0.05, wx1 + 0.015, 0.53), win), '#c8bca8', bv=0.004, sh=0.35)
    det(cv, rects([(0.88 - 0.004, 0.06, 0.88 + 0.004, 0.52), (wx0, 0.28, wx1, 0.287)]), '#c8bca8', ol=0.3)
    cv.over(vgrad('#4a3a2c', '#1e160e', 0.70, 1.0), band(0.70, 1.1))
    # journals on a side table (left)
    shp(cv, rect(-0.24, 0.62, 0.04, 0.66), '#5a3a1e', bv=0.004, sh=0.35)
    for k in range(6):
        shp(cv, rect(-0.20 + 0.003 * k, 0.60 - 0.018 * k, -0.04 + 0.003 * k, 0.618 - 0.018 * k), ['#e8e0cc', '#d0c8b4', '#f0a040'][k % 3], bv=0.002, sh=0.2, ol=0.4)
    # the people around the board
    h, (hx, hy), hr = person(cv, 0.20, 0.96, 0.46, d=1, coat='#8a6a4a', legs='#3a3028', skin='#e8b890', hair='#5a3a22', arm=(100, 120), arm2=(30, 50), lean=0.3)
    shp(cv, line([h, (h[0] + 0.06, h[1] - 0.04)], 0.006), '#3a2a1a', bv=0.002, sh=0.1)
    for (x, c, hair) in ((0.74, '#f0ece2', '#3a2a1c'), (0.86, '#e8e6e0', '#8a8a8a')):
        person(cv, x, 0.96, 0.46, d=-1, coat=c, legs='#4a4a50', skin='#e8b890', hair=hair, arm=(60, 90), arm2=(20, 40), lean=0.35)
    # the drawing board with the orange cover
    bd = poly([(0.28, 0.56), (0.70, 0.56), (0.74, 0.86), (0.24, 0.86)])
    shp(cv, bd, vgrad('#c89a62', '#8a6034', 0.56, 0.86), bv=0.01, gloss=0.25, sh=0.5, ol=0.6)
    shp(cv, rects([(0.30, 0.86, 0.32, 0.98), (0.66, 0.86, 0.68, 0.98)]), '#5a3a1e', bv=0.003, sh=0.3)
    Q = [(0.36, 0.585), (0.62, 0.585), (0.645, 0.835), (0.335, 0.835)]
    cover = poly(Q)
    shp(cv, cover, '#f08a20', bv=0.004, gloss=0.1, sh=0.4, ol=0.5)
    cqx, cqy = qpt(Q, 0.80, 0.80)
    qr = 0.17
    q = quarter_clock(cv, cqx, cqy, qr, face='#141210', dot='#f4f0e4', minute=-90 - 42, hour=-91, mcol='#f4f0e4', hcol='#f4f0e4', w=0.008)
    for x in (0.46, 0.52):
        shp(cv, rect(x - 0.02, 0.56, x + 0.02, 0.575), '#c8c0b0', bv=0.002, sh=0.2)
    halo(cv, 0.5, 0.45, 0.5, '#ffd890', 0.12)
    return fin(cv, 'gold', 'gold')


@reg
def hz_deep_refuge():
    cv = Canvas(81324)
    n = noise(cv.rng, 7, 4)
    cv.fill(clip01(vgrad('#8a8682', '#3a3836', 0.0, 1.0) * (0.72 + 0.5 * n[..., None])))
    fr = rect(0.10, 0.12, 0.66, 0.96)
    shp(cv, fr, hgrad('#b8c0c8', '#4a525a', 0.1, 0.66), bv=0.02, gloss=0.5, sh=0.6, ol=0.7, grad=0)
    op = rect(0.16, 0.18, 0.60, 0.96)
    cv.over(vgrad('#ffe8b0', '#c88a3a', 0.18, 0.96), op)
    halo(cv, 0.38, 0.30, 0.4, '#fff4d0', 0.35)
    cv.mul(clip01(op - shift(rect(0.16, 0.18, 0.60, 0.96), 0.03, 0.03)), 0.35)
    shp(cv, rect(0.17, 0.58, 0.59, 0.61), vgrad('#a8b0b8', '#5a626a', 0.58, 0.61), bv=0.006, gloss=0.5, sh=0.45)
    shp(cv, rect(0.17, 0.88, 0.59, 0.96), '#7a7068', bv=0.004, sh=0.2)
    box(cv, 0.21, 0.32, 0.43, 0.15, 0.0, 0.0, '#e8dcc0', vgrad('#f0e6cc', '#c8b890', 0.43, 0.58), bv=0.006, sh=0.4)
    det(cv, poly(leafp(0.265, 0.53, 0.07, -60, 0.5)), '#3a8a3a', ol=0.4)
    det(cv, rect(0.21, 0.43, 0.32, 0.46), '#c8a060', ol=0.3)
    shp(cv, rect(0.35, 0.40, 0.41, 0.58), vgrad('#2a4a8a', '#14284a', 0.4, 0.58), bv=0.006, gloss=0.4, sh=0.4, ol=0.6)
    det(cv, rects([(0.35, 0.43, 0.41, 0.44), (0.35, 0.54, 0.41, 0.55)]), '#d8b860', ol=0)
    shp(cv, union(rect(0.46, 0.50, 0.54, 0.58), rect(0.45, 0.49, 0.55, 0.51)), vgrad('#c8703a', '#8a4a20', 0.49, 0.58), bv=0.008, gloss=0.3, sh=0.4, ol=0.6)
    shp(cv, line([(0.50, 0.49), (0.50, 0.40)], mw(0.010, 0.005)), '#3a7a2a', bv=0.003, sh=0.2)
    for (ang, L) in ((-150, 0.07), (-35, 0.08), (-100, 0.06)):
        shp(cv, poly(leafp(0.50, 0.43, L, ang, 0.5)), '#4aa83a', bv=0.01, gloss=0.4, sh=0.25, ol=0.55)
    door = poly([(0.62, 0.14), (0.88, 0.04), (0.88, 1.04), (0.62, 0.94)])
    shp(cv, door, hgrad('#6a727a', '#c8d0d8', 0.62, 0.88), bv=0.02, gloss=0.5, sh=0.55, ol=0.7, grad=0)
    det(cv, poly([(0.66, 0.20), (0.84, 0.13), (0.84, 0.95), (0.66, 0.88)]), '#9aa2aa', depth=-1, ol=0.4)
    shp(cv, rect(0.60, 0.14, 0.645, 0.94), hgrad('#3a4046', '#8a929a', 0.6, 0.645), bv=0.006, gloss=0.4, sh=0.3, grad=0)
    whl = ring(0.76, 0.54, 0.06, 0.08, 0.016)
    shp(cv, union(whl, line([(0.70, 0.54), (0.82, 0.54)], 0.012), line([(0.76, 0.46), (0.76, 0.62)], 0.012)), '#d8a830', bv=0.006, gloss=0.7, sh=0.4, ol=0.6)
    return fin(cv, 'steel')


@reg
def hz_refuge_biome():
    cv = Canvas(81325)
    cv.fill(vgrad('#020308', '#0a0c18', 0.0, 1.0))
    starfield(cv, 100, 0.6, big=1)
    hull = ell(0.5, 0.62, 0.60, 0.40)
    shp(cv, hull, vgrad('#b8bec6', '#4a5058', 0.22, 1.0), bv=0.03, gloss=0.3, sh=0, ol=0.6)
    cv.mul(lines([((0.5 + 0.6 * math.cos(math.radians(a)), 0.62 + 0.4 * math.sin(math.radians(a))), (0.5, 0.62)) for a in range(0, 360, 20)], mw(0.004, 0.002)) * hull, 0.15)
    cx, cy, rx, ry = 0.5, 0.60, 0.40, 0.26
    rim = ell(cx, cy, rx, ry)
    shp(cv, rim, vgrad('#8a929c', '#3a4048', cy - ry, cy + ry), bv=0.02, gloss=0.4, sh=0.4, ol=0.6)
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        x, y = cx + rx * 0.82 * math.cos(a), cy + ry * 0.82 * math.sin(a)
        dm = rot(rrect(x - 0.05, y - 0.035, x + 0.05, y + 0.035, 0.01), -math.degrees(a), x, y)
        shp(cv, dm, '#c8ced6', bv=0.01, gloss=0.5, sh=0.3, ol=0.6)
        st = rot(rects([(x - 0.045 + 0.02 * j, y - 0.03, x - 0.035 + 0.02 * j, y + 0.03) for j in range(5)]), -math.degrees(a) + 30, x, y) * dm
        cv.over('#ffb020', st * 0.75)
        glowdot(cv, x, y, mw(0.008, 0.004), '#ffb020', 3, 0.8)
    dome = ell(cx, cy - 0.02, rx * 0.58, ry * 0.85) * band(-1, cy + ry * 0.4)
    cv.glow(dome, '#7aff8a', 0.05, 0.5)
    cv.over(vgrad('#6ad85a', '#1e6a2a', cy - ry, cy + ry * 0.4), dome)
    rng = cv.rng
    tr = [(cx + rx * 0.5 * (rng.random() - 0.5) * 2, cy - 0.02 + ry * 0.5 * (rng.random() - 0.3), 0.03 + 0.02 * rng.random(), 0.035 + 0.02 * rng.random()) for _ in range(12)]
    shp(cv, ells(tr) * dome, '#3aa84a', bv=0.015, gloss=0.3, sh=0.2, ol=0.4)
    cv.add('#ffffff', ell(cx - rx * 0.2, cy - ry * 0.55, rx * 0.2, ry * 0.15, soft=6) * dome * 0.5)
    gm = union(arc(cx, cy - 0.02, rx * 0.3, ry * 0.85, 180, 360, mw(0.006, 0.003)), arc(cx, cy - 0.02, rx * 0.58, ry * 0.42, 180, 360, mw(0.006, 0.003)))
    cv.add('#e8fff0', gm * dome * 0.4)
    cv.add('#ffb050', ell(cx, cy, rx * 0.9, ry * 0.9, soft=12) * 0.1)
    return fin(cv, 'steel')


# ============================================================== CP - the Altar
@reg
def hz_tech_asceticism():
    cv = Canvas(81401)
    bg(cv, '#de9e48', '#4a2a10', cy=0.38, fibre=0.06)
    box(cv, 0.04, 0.96, 0.82, 0.12, 0.0, 0.0, '#b8b4ac', vgrad('#a8a49c', '#5e5a54', 0.82, 0.94), bv=0.012, sh=0.45)
    shp(cv, rect(0.02, 0.795, 0.98, 0.83), vgrad('#d4d0c8', '#9a968e', 0.795, 0.83), bv=0.008, gloss=0.2, sh=0.3)
    st = line([(0.80, 0.82), (0.60, 0.07)], mw(0.040, 0.02))
    shp(cv, st, hgrad('#e8c088', '#8a5a2a', 0.6, 0.8), bv=0.014, gloss=0.35, sh=0.5, ol=0.65, grad=0)
    cv.mul(ells([(0.65, 0.26, 0.012, 0.006), (0.72, 0.55, 0.012, 0.006)]), 0.4)
    shp(cv, line([(0.77, 0.70), (0.76, 0.66)], mw(0.05, 0.025)), '#c8642a', bv=0.006, gloss=0.3, sh=0.2, ol=0.5)
    cx, rim, rx = 0.38, 0.58, 0.25
    body = union(ell(cx, rim + 0.035, rx, 0.20) * band(rim, 2), ell(cx, rim, rx, 0.06))
    body = body * band(-1, 0.80)
    shp(cv, body, rgrad(cx - 0.1, rim + 0.02, 0.35, '#6a4a34', '#1e120a'), bv=0.06, depth=1.3, gloss=0.35, sh=0.55, ol=0.65)
    shp(cv, ell(cx, rim, rx * 0.88, 0.045), vgrad('#120a06', '#3a281a', rim - 0.05, rim + 0.05), bv=0.01, depth=-1.2, gloss=0, sh=0, ol=0.5)
    cv.add('#ffe0b0', clip01(ell(cx - 0.12, rim + 0.07, 0.04, 0.08, soft=6)) * 0.25)
    return fin(cv, 'azure')


@reg
def hz_tech_scholasticism():
    cv = Canvas(81402)
    bg(cv, '#f2e4bc', '#a88c58', cy=0.42, fibre=0.07)
    tm, fm, sm = box(cv, 0.10, 0.78, 0.62, 0.09, 0.10, 0.34, vgrad('#c8302a', '#7a1410', 0.28, 0.62), vgrad('#f2e6c8', '#c8b48a', 0.62, 0.71),
                     side='#e0d0aa', bv=0.012, sh=0.55)
    cv.mul(lines([((0.11, 0.64 + 0.015 * k), (0.77, 0.64 + 0.015 * k)) for k in range(5)], mw(0.004, 0.002)) * fm, 0.3)
    cv.over('#8a1410', rect(0.10, 0.70, 0.78, 0.72))
    Q = [(0.20, 0.28), (0.88, 0.28), (0.78, 0.62), (0.10, 0.62)]
    fr = [[qpt(Q, 0.07, 0.1), qpt(Q, 0.93, 0.1), qpt(Q, 0.93, 0.9), qpt(Q, 0.07, 0.9), qpt(Q, 0.07, 0.1)]]
    cv.mul(lines(fr, mw(0.008, 0.004)) * tm, 0.4)
    for (u, v) in ((0, 0), (1, 0), (1, 1), (0, 1)):
        cp = [qpt(Q, u, v), qpt(Q, abs(u - 0.14), v), qpt(Q, u, abs(v - 0.2))]
        shp(cv, poly(cp), '#e8c060', bv=0.006, gloss=0.8, sh=0.25, ol=0.55)
    bx, by = qpt(Q, 0.5, 0.5)
    # the square scholar's cap lying on the book
    shp(cv, ell(bx - 0.02, by + 0.03, 0.15, 0.08), '#141418', bv=0.03, gloss=0.4, sh=0.45, ol=0.6)
    brd = poly([(bx - 0.25, by - 0.05), (bx + 0.02, by - 0.17), (bx + 0.26, by - 0.04), (bx - 0.01, by + 0.08)])
    shp(cv, brd, vgrad('#3a3a42', '#0a0a0e', by - 0.17, by + 0.08), bv=0.012, gloss=0.5, sh=0.5, ol=0.65)
    shp(cv, ell(bx + 0.005, by - 0.045, 0.02, 0.012), '#1a1a1e', bv=0.004, gloss=0.6, sh=0.2)
    tas = line(bez((bx + 0.005, by - 0.045), (bx + 0.20, by - 0.05), (bx + 0.24, by + 0.10), 10), mw(0.010, 0.005))
    shp(cv, tas, '#1a1a1e', bv=0.002, gloss=0.4, sh=0.2, ol=0.5)
    shp(cv, poly([(bx + 0.225, by + 0.09), (bx + 0.26, by + 0.09), (bx + 0.27, by + 0.17), (bx + 0.215, by + 0.17)]), '#1a1a1e', bv=0.004, gloss=0.3, sh=0.3, ol=0.55)
    return fin(cv, 'azure')


@reg
def hz_tech_toleration():
    cv = Canvas(81403)
    bg(cv, '#2a5468', '#05121a', cy=0.42)
    sx0, sx1, sy0, sy1 = 0.10, 0.90, 0.30, 0.48
    rl = rect(sx0, sy0, sx1, sy1)
    shp(cv, rl, vgrad('#fff8e6', '#c8b48a', sy0, sy1), bv=0.06, depth=1.3, gloss=0.3, sh=0.55, ol=0.65)
    for x in (sx0, sx1):
        shp(cv, ell(x, (sy0 + sy1) / 2, 0.035, (sy1 - sy0) / 2), '#ece0c4', bv=0.012, gloss=0.2, sh=0, ol=0.55)
        cv.mul(ring(x, (sy0 + sy1) / 2, 0.02, (sy1 - sy0) * 0.3, mw(0.006, 0.003)), 0.35)
    for (x0, c) in ((0.42, '#2a5ad8'), (0.50, '#d8302a')):
        det(cv, rect(x0, sy0 - 0.005, x0 + 0.08, sy1 + 0.005), vgrad(lighten(c, 0.2), darken(c, 0.25), sy0, sy1), bv=0.006, gloss=0.4, ol=0.5)
    for (x0, c, dx) in ((0.44, '#2a5ad8', -0.07), (0.50, '#d8302a', 0.07)):
        rb = poly([(x0, 0.56), (x0 + 0.06, 0.56), (x0 + 0.06 + dx, 0.88), (x0 + 0.03 + dx, 0.84), (x0 + dx, 0.88)])
        shp(cv, rb, vgrad(lighten(c, 0.15), darken(c, 0.3), 0.56, 0.88), bv=0.01, gloss=0.4, sh=0.45, ol=0.6)
    sx, sy, sr = 0.50, 0.57, 0.13
    blob = union(ell(sx, sy, sr), ell(sx + 0.09, sy + 0.07, 0.035), ell(sx - 0.10, sy + 0.04, 0.03))
    shp(cv, blob, rgrad(sx - 0.04, sy - 0.05, 0.18, '#ffe48a', '#9a6a10'), bv=0.05, gloss=0.75, sh=0.55, ol=0.65)
    det(cv, ring(sx, sy, sr * 0.72, sr * 0.72, mw(0.014, 0.007)), '#a8781a', depth=-1.2)
    det(cv, ells([(sx + sr * 0.58 * math.cos(2 * math.pi * k / 16), sy + sr * 0.58 * math.sin(2 * math.pi * k / 16), 0.007, 0.007) for k in range(16)]), '#c8961e', depth=-1)
    tree = union(rect(sx - 0.008, sy - 0.01, sx + 0.008, sy + 0.05), ell(sx, sy - 0.03, 0.04, 0.035))
    det(cv, tree, '#b8861a', depth=-1.2, bv=0.008)
    return fin(cv, 'azure')


@reg
def hz_tech_comparative_religion():
    cv = Canvas(81404)
    bg(cv, '#6a4426', '#160a04', cy=0.40)
    shp(cv, rect(-0.1, 0.80, 1.1, 0.88), vgrad('#a06a3a', '#5a3418', 0.8, 0.88), bv=0.01, gloss=0.3, sh=0.4)
    books = [(0.28, 0.80, 0.14, 0.62, -9, '#b02a24', 'bands'), (0.50, 0.80, 0.15, 0.66, 0, '#2a7a3e', 'bosses'), (0.72, 0.80, 0.14, 0.60, 9, '#c8902a', 'cords')]
    for (x, b, w, h, a, c, deco) in books:
        sp = rot(rrect(x - w / 2, b - h, x + w / 2, b, 0.02), a, x, b)
        shp(cv, sp, hgrad(lighten(c, 0.25), darken(c, 0.4), x - w / 2, x + w / 2), bv=0.03, gloss=0.4, sh=0.5, ol=0.65, grad=0)
        if deco == 'bands':
            m = rot(rects([(x - w / 2, b - h + h * f, x + w / 2, b - h + h * f + 0.022) for f in (0.12, 0.30, 0.70, 0.86)]), a, x, b)
            det(cv, m * sp, '#f0c850', gloss=0.7, ol=0.3)
        elif deco == 'bosses':
            m = rot(ells([(x, b - h + h * f, 0.026, 0.026) for f in (0.2, 0.5, 0.8)]), a, x, b)
            det(cv, m, '#e8c060', bv=0.01, gloss=0.8, ol=0.4)
            det(cv, rot(rects([(x - w / 2, b - h + 0.01, x + w / 2, b - h + 0.025), (x - w / 2, b - 0.025, x + w / 2, b - 0.01)]), a, x, b) * sp, '#e8c060', gloss=0.7, ol=0.3)
        else:
            m = rot(rects([(x - w / 2, b - h + h * f, x + w / 2, b - h + h * f + 0.03) for f in (0.15, 0.35, 0.55, 0.75)]), a, x, b)
            det(cv, m * sp, darken(c, 0.3), bv=0.01, gloss=0.4, ol=0.4)
    lx, ly, lr = 0.62, 0.66, 0.13
    shp(cv, line([(lx + lr * 0.7, ly + lr * 0.7), (0.92, 0.96)], mw(0.05, 0.025)), hgrad('#7a4a24', '#2a1608', 0.7, 0.95), bv=0.016, gloss=0.5, sh=0.5, ol=0.65)
    lens = ell(lx, ly, lr)
    cv.over('#d8f0ff', lens * 0.25)
    cv.add('#ffffff', ell(lx - lr * 0.35, ly - lr * 0.35, lr * 0.3, lr * 0.18, soft=4) * 0.6)
    shp(cv, ring(lx, ly, lr, lr, mw(0.03, 0.015)), hgrad('#ffe48a', '#8a5a14', lx - lr, lx + lr), bv=0.01, gloss=0.8, sh=0.5, ol=0.65)
    return fin(cv, 'azure')


def brass_rocket(cv, cx, base, h, col='#e0b050'):
    w = h * 0.16
    body = union(ell(cx, base - h * 0.48, w, h * 0.45), poly([(cx - w * 0.55, base - h * 0.80), (cx, base - h), (cx + w * 0.55, base - h * 0.80)]))
    fins = polys([[(cx - w * 0.6, base - h * 0.30), (cx - w * 1.6, base - h * 0.02), (cx - w * 1.4, base), (cx - w * 0.4, base - h * 0.12)],
                  [(cx + w * 0.6, base - h * 0.30), (cx + w * 1.6, base - h * 0.02), (cx + w * 1.4, base), (cx + w * 0.4, base - h * 0.12)],
                  [(cx - w * 0.15, base - h * 0.25), (cx + w * 0.15, base - h * 0.25), (cx + w * 0.1, base + h * 0.01), (cx - w * 0.1, base + h * 0.01)]])
    shp(cv, fins, hgrad('#ffe28a', '#8a5a14', cx - w * 1.6, cx + w * 1.6), bv=0.01, gloss=0.7, sh=0.45, ol=0.6, grad=0)
    shp(cv, body, hgrad('#fff0b0', '#8a5a14', cx - w, cx + w), bv=w * 0.7, depth=1.5, gloss=0.85, sh=0.5, ol=0.65, grad=0)
    det(cv, rects([(cx - w, base - h * 0.62, cx + w, base - h * 0.60), (cx - w, base - h * 0.30, cx + w, base - h * 0.28)]) * body, '#9a6a1a', ol=0)
    shp(cv, ell(cx, base - h * 0.66, w * 0.32), '#3a5a8a', bv=0.006, gloss=0.8, sh=0.1, ol=0.5)


@reg
def hz_tech_cosmism():
    cv = Canvas(81405)
    cv.fill(vgrad('#070c34', '#1c2a70', 0.0, 1.0))
    starfield(cv, 160, 0.9, big=4)
    rng = cv.rng
    for _ in range(9):
        x, y = 0.08 + 0.84 * rng.random(), 0.06 + 0.5 * rng.random()
        if abs(x - 0.5) < 0.12:
            continue
        cv.add('#ffffff', star(x, y, mw(0.024, 0.012), 4, 0.3) * 0.8)
    open_book(cv, 0.5, 0.70, 0.90, 0.84, cover='#14205a', pages='#f6eed6', thick=0.04, rows=5, ink='#5a5040')
    cv.mul(blur(ell(0.5, 0.74, 0.08, 0.02), 0.01), 0.5)
    brass_rocket(cv, 0.5, 0.735, 0.62)
    return fin(cv, 'azure')


@reg
def hz_tech_bioethics():
    cv = Canvas(81406)
    bg(cv, '#2c6040', '#04120a', cy=0.42)
    G = '#e8b840'
    shp(cv, union(rect(0.485, 0.20, 0.515, 0.86), ell(0.5, 0.88, 0.14, 0.035), rect(0.40, 0.84, 0.60, 0.88)), hgrad('#ffe48a', '#8a5a10', 0.38, 0.62), bv=0.01, gloss=0.7, sh=0.5, ol=0.6, grad=0)
    shp(cv, line([(0.12, 0.22), (0.88, 0.22)], mw(0.026, 0.012)), hgrad('#ffe48a', '#8a5a10', 0.1, 0.9), bv=0.008, gloss=0.75, sh=0.5, ol=0.6, grad=0)
    shp(cv, ell(0.5, 0.20, 0.035), '#ffe070', bv=0.014, gloss=0.85, sh=0.3)
    for x in (0.18, 0.82):
        shp(cv, lines([((x, 0.23), (x - 0.10, 0.56)), ((x, 0.23), (x + 0.10, 0.56)), ((x, 0.23), (x, 0.56))], mw(0.008, 0.004)), '#c8962a', bv=0.002, sh=0.3, ol=0.5)
        shp(cv, ell(x, 0.57, 0.14, 0.05) * band(0.55, 2), hgrad('#ffe48a', '#8a5a10', x - 0.14, x + 0.14), bv=0.02, gloss=0.8, sh=0.45, ol=0.6, grad=0)
        shp(cv, ell(x, 0.555, 0.14, 0.022), '#c8942a', bv=0.006, gloss=0.6, sh=0, ol=0.5)
    X.helix(cv, 0.5, 0.56, 0.60, c1='#3a7ae8', c2='#7ac8ff', rung='#f4f6fa', ang=0)
    return fin(cv, 'azure')


@reg
def hz_tech_astroethics():
    cv = Canvas(81407)
    cv.fill(vgrad('#020206', '#0a0a18', 0.0, 1.0))
    starfield(cv, 110, 0.8, big=4)
    K.planet(cv, 0.53, 0.50, 0.17, 'mars')
    SKIN = rgrad(0.42, 0.66, 0.5, '#f4caa0', '#9a6040')
    wrist = line(bez((0.14, 1.02), (0.24, 0.84), (0.44, 0.78), 12), mw(0.15, 0.075))
    palm_ = line(bez((0.40, 0.79), (0.58, 0.82), (0.72, 0.76), 12), mw(0.12, 0.06))
    shp(cv, union(wrist, palm_), SKIN, bv=0.05, gloss=0.25, sh=0.45, ol=0.65)
    fingers = line(bez((0.68, 0.78), (0.84, 0.76), (0.84, 0.56), 14), mw(0.10, 0.05))
    shp(cv, fingers, hgrad('#f0c49a', '#a86a44', 0.66, 0.9), bv=0.04, gloss=0.25, sh=0.4, ol=0.65, grad=0)
    fl = [bez((0.72 + 0.012 * k, 0.74 - 0.004 * k), (0.80 + 0.008 * k, 0.72), (0.80 + 0.012 * k, 0.60 + 0.03 * k), 8) for k in (-1, 1)]
    cv.mul(lines(fl, mw(0.008, 0.004)) * fingers, 0.35)
    thumb = line(bez((0.40, 0.77), (0.28, 0.72), (0.30, 0.58), 12), mw(0.075, 0.038))
    shp(cv, thumb, hgrad('#f4caa0', '#a86a44', 0.24, 0.42), bv=0.03, gloss=0.25, sh=0.4, ol=0.65, grad=0)
    det(cv, ell(0.305, 0.585, 0.02, 0.016), '#f8dcc0', gloss=0.5, ol=0.3)
    cv.add('#ff9a6a', clip01(palm_ - shift(palm_, 0.0, -0.015)) * 0.25)
    return fin(cv, 'azure')


@reg
def hz_ascetics_retreat():
    cv = Canvas(81408)
    n = noise(cv.rng, 9, 4)
    cv.fill(clip01(vgrad('#9a8270', '#4a3a2c', 0.0, 1.0) * (0.72 + 0.5 * n[..., None])))
    cv.over('#6a9a4a', clip01((noise(cv.rng, 7, 3) - 0.5) * 3) * (YN < 0.18) * 0.9)
    for (x, y, s) in ((0.10, 0.20, 0.10), (0.90, 0.16, 0.12), (0.80, 0.30, 0.08)):
        shp(cv, ells([(x, y, s, s * 0.7), (x - s * 0.6, y + s * 0.2, s * 0.6, s * 0.45), (x + s * 0.6, y + s * 0.25, s * 0.6, s * 0.45)]), '#4a7a32', bv=0.02, gloss=0.2, sh=0.35, ol=0.55)
    mouth = union(ell(0.56, 0.52, 0.30, 0.26), rect(0.26, 0.52, 0.86, 0.86))
    cv.shape(mouth, vgrad('#0e0806', '#2a1a10', 0.26, 0.86), bevel=0.03, depth=-1.2, gloss=0, shadow=0, outline=0.6)
    halo(cv, 0.46, 0.70, 0.35, '#ffb050', 0.4)
    ground(cv, 0.84, '#8a6a44', '#4a3420')
    hut = poly(bez((0.18, 0.88), (0.18, 0.52), (0.46, 0.46), 12) + bez((0.46, 0.46), (0.74, 0.52), (0.74, 0.88), 12))
    shp(cv, hut, vgrad('#7ab04a', '#3a6a24', 0.46, 0.88), bv=0.03, gloss=0.2, sh=0.5, ol=0.65)
    lv = []
    rng = cv.rng
    for k in range(40):
        x, y = 0.2 + 0.52 * rng.random(), 0.50 + 0.36 * rng.random()
        lv.append(leafp(x, y, 0.06, 60 + 60 * rng.random(), 0.4))
    cv.over('#5a9a3a', polys(lv) * hut * 0.7)
    cv.mul(lines([bez((0.20 + 0.06 * k, 0.88), (0.30 + 0.03 * k, 0.6), (0.46, 0.47), 8) for k in range(8)], mw(0.006, 0.003)) * hut, 0.35)
    door = union(rect(0.38, 0.68, 0.54, 0.88), ell(0.46, 0.68, 0.08, 0.07))
    cv.shape(door, vgrad('#2a1408', '#3a2210', 0.6, 0.88), bevel=0.01, depth=-1, gloss=0, shadow=0, outline=0.6)
    halo(cv, 0.45, 0.80, 0.14, '#ffc060', 0.6)
    oil_lamp(cv, 0.43, 0.86, 0.12, '#a86a3a')
    shp(cv, rect(0.17, 0.86, 0.75, 0.885), '#6a4a2a', bv=0.004, sh=0.3)
    return fin(cv, 'bronze')


def elephant(cx, cy, s, d=1):
    m = union(ell(cx, cy, s * 0.42, s * 0.28), ell(cx + d * s * 0.42, cy - s * 0.08, s * 0.2, s * 0.2),
              line([(cx + d * s * 0.56, cy - s * 0.05), (cx + d * s * 0.62, cy + s * 0.2), (cx + d * s * 0.56, cy + s * 0.34)], s * 0.09),
              rects([(cx - s * 0.32, cy, cx - s * 0.2, cy + s * 0.42), (cx + s * 0.16, cy, cx + s * 0.28, cy + s * 0.42)]))
    return m


def lomas_rishi(cv, cx, base, s, rock='#8a8682', dark='#120c08'):
    """The rock-cut portal of the Lomas Rishi cave: an ogee hut-gable arch with an elephant frieze, sloping door jambs."""
    w = 0.52 * s
    spring = base - 0.50 * s

    def outline(k):
        L = [(cx - w * k / 2, base), (cx - w * k / 2, spring)] + bez((cx - w * k / 2, spring), (cx - w * k * 0.70, spring - 0.34 * s * k), (cx, base - (0.50 + 0.46 * k) * s), 16)
        return L + [(2 * cx - x, y) for (x, y) in L[::-1]]
    o1, o2, o3 = poly(outline(1.0)), poly(outline(0.80)), poly(outline(0.62))
    shp(cv, o1, vgrad(lighten(rock, 0.15), darken(rock, 0.2), base - s, base), bv=0.02 * s + 0.004, gloss=0.25, sh=0.4, ol=0.6)
    det(cv, clip01(o1 - o2), lighten(rock, 0.05), bv=0.01 * s + 0.003, gloss=0.3, ol=0.45)
    det(cv, clip01(o2 - o3), darken(rock, 0.12), depth=-1, bv=0.008 * s + 0.002, ol=0.4)
    band_pts = outline(0.90)
    n = len(band_pts)
    els = Z()
    idx = [int(n * f) for f in (0.20, 0.27, 0.34, 0.41, 0.59, 0.66, 0.73, 0.80)]
    for j, i in enumerate(idx):
        x, y = band_pts[i]
        x2, y2 = band_pts[min(n - 1, i + 1)]
        ang = -math.degrees(math.atan2(y2 - y, x2 - x))
        d = 1 if j < 4 else -1
        els = union(els, rot(elephant(x, y, s * 0.06, d), ang + (0 if d > 0 else 180) * 0, x, y))
    det(cv, els * clip01(o1 - o2), darken(rock, 0.35), bv=0.003, ol=0.3)
    lat = lines([[(cx - w, spring - 0.2 * s + 0.03 * s * k), (cx + w, spring - 0.2 * s + 0.03 * s * k)] for k in range(8)] +
                [[(cx - w + 0.03 * s * k, spring - 0.45 * s), (cx - w + 0.03 * s * k, spring)] for k in range(40)], mw(0.004, 0.0015))
    cv.mul(lat * clip01(o2 - o3), 0.3)
    door = poly([(cx - w * 0.30, base), (cx - w * 0.24, spring - 0.06 * s), (cx + w * 0.24, spring - 0.06 * s), (cx + w * 0.30, base)])
    cv.shape(door, vgrad(dark, '#2a1c14', spring, base), bevel=0.01, depth=-1.2, gloss=0, shadow=0, outline=0.65)
    return o1


@wonder
def hz_barabar_caves():
    cv = Canvas(81409)
    rng = cv.rng
    cv.fill(vgrad('#c8b890', '#fff4d0', 0.0, 0.45))
    halo(cv, 0.85, 0.05, 0.6, '#ffffff', 0.5)
    G = '#8a8682'
    if ICON:
        hill = poly(bez((-0.1, 0.40), (0.4, 0.06), (1.1, 0.30), 16) + [(1.1, 1.1), (-0.1, 1.1)])
        n = noise(rng, 7, 4)
        shp(cv, hill, clip01(vgrad('#aaa49c', '#5a5650', 0.1, 1.0) * (0.8 + 0.35 * n[..., None])), bv=0.05, gloss=0.2, sh=0.3, ol=0.55)
        for (x, y, r) in ((0.10, 0.88, 0.12), (0.90, 0.86, 0.14), (0.82, 0.30, 0.08)):
            shp(cv, ell(x, y, r, r * 0.75), vgrad('#b0aaa2', '#5a5650', y - r, y + r), bv=r * 0.4, gloss=0.25, sh=0.45, ol=0.6)
        lomas_rishi(cv, 0.52, 0.94, 0.86)
        return fin(cv, 'gold', 'gold')
    hill = poly(bez((XMIN - 0.1, 0.40), (0.3, 0.05), (XMAX + 0.1, 0.24), 20) + [(XMAX + 0.1, 1.1), (XMIN - 0.1, 1.1)])
    n = noise(rng, 7, 4)
    shp(cv, hill, clip01(vgrad('#aaa49c', '#5a5650', 0.1, 1.0) * (0.8 + 0.35 * n[..., None])), bv=0.05, gloss=0.2, sh=0.3, ol=0.55)
    for (x, y, r) in ((-0.18, 0.86, 0.14), (0.10, 0.92, 0.10), (-0.08, 0.30, 0.10), (1.18, 0.88, 0.12)):
        shp(cv, ell(x, y, r, r * 0.75), vgrad('#b0aaa2', '#5a5650', y - r, y + r), bv=r * 0.4, gloss=0.25, sh=0.45, ol=0.6)
    ground(cv, 0.90, '#c8a878', '#8a6a44', rough=0.2)
    lomas_rishi(cv, 0.28, 0.90, 0.80)
    # the cut-away: the long polished chamber behind the rock face
    ch = rrect(0.56, 0.42, XMAX + 0.05, 0.88, 0.03)
    shp(cv, ch, vgrad('#2a2420', '#0a0806', 0.42, 0.88), bv=0.02, depth=-1.2, gloss=0, sh=0, ol=0.7)
    cv.add('#ffe8b0', poly([(0.58, 0.50), (XMAX, 0.46), (XMAX, 0.50), (0.58, 0.54)], soft=8) * ch * 0.25)
    cv.add('#ffd890', poly([(0.58, 0.82), (XMAX, 0.84), (XMAX, 0.86), (0.58, 0.85)], soft=6) * ch * 0.25)
    halo(cv, 0.62, 0.70, 0.3, '#ffb050', 0.3)
    for (x, c) in ((0.70, '#d8a050'), (0.82, '#e0c080'), (0.94, '#d8a050'), (1.06, '#c89040')):
        seated(cv, x, 0.86, 0.22, d=-1, coat=c, robe=c, skin='#a8744c', hair=None, hand=(x - 0.04, 0.80))
    for k in range(3):
        cv.add('#ffe8c0', arc(0.70, 0.66, 0.05 + 0.04 * k, 0.05 + 0.04 * k, 300, 420, 0.003) * ch * (0.5 - 0.12 * k))
    for (x, d) in ((0.02, 1), (0.12, -1)):
        h, (hx, hy), hr = seated(cv, x, 0.92, 0.22, d=d, coat='#e8dcc0', skin='#a8744c', hair='#1a1008', legs='#a8744c', hand=(x + d * 0.05, 0.88))
        cv.over('#6a6e76', line([(h[0], h[1]), (h[0] + d * 0.03, h[1] - 0.02)], 0.004))
    shp(cv, ell(0.18, 0.93, 0.03, 0.012), '#7a5a3a', bv=0.003, sh=0.2)
    return fin(cv, 'gold', 'gold')


@reg
def hz_disputation_hall():
    cv = Canvas(81410)
    cv.fill(vgrad('#8a8a8c', '#4a4a4e', 0.0, 0.7))
    lw = union(rect(0.44, 0.14, 0.56, 0.44), ell(0.50, 0.14, 0.06, 0.06) * band(-1, 0.14), poly([(0.44, 0.15), (0.50, 0.06), (0.56, 0.15)]))
    cv.over(vgrad('#e8f2ff', '#a8c8e8', 0.06, 0.44), lw)
    cv.add('#fff6e0', poly([(0.44, 0.44), (0.56, 0.44), (0.80, 0.90), (0.30, 0.90)], soft=8) * 0.18)
    det(cv, rect(0.495, 0.06, 0.505, 0.44), '#6a6a6e', ol=0)
    floor = poly([(XMIN - 0.1, 0.70), (XMAX + 0.1, 0.70), (XMAX + 0.1, 1.1), (XMIN - 0.1, 1.1)])
    cv.over(vgrad('#7a7670', '#3a3632', 0.7, 1.0), floor)
    cv.mul(lines([((x, 0.70), (0.5 + (x - 0.5) * 2.2, 1.0)) for x in np.arange(-0.2, 1.25, 0.1)] + [((-0.2, y), (1.2, y)) for y in (0.75, 0.82, 0.91)], mw(0.004, 0.002)) * floor, 0.3)
    for k, (y, x0, x1) in enumerate(((0.70, 0.12, 0.40), (0.78, 0.08, 0.40), (0.88, 0.04, 0.42))):
        box(cv, x0, x1, y - 0.06, 0.035, 0.0, 0.0, '#6a4428', vgrad('#5a3820', '#2e1c0e', y - 0.06, y - 0.025), bv=0.006, sh=0.45)
        shp(cv, rect(x0, y - 0.12, x1, y - 0.095), '#4a2e18', bv=0.004, gloss=0.3, sh=0.3)
        shp(cv, rects([(x0 + 0.01, y - 0.10, x0 + 0.025, y + 0.02), (x1 - 0.025, y - 0.10, x1 - 0.01, y + 0.02)]), '#3a2412', bv=0.003, sh=0.3)
    lx = 0.70
    shp(cv, union(rect(lx - 0.045, 0.56, lx + 0.045, 0.86), rect(lx - 0.08, 0.84, lx + 0.08, 0.90)), hgrad('#c8c4bc', '#6a6660', lx - 0.08, lx + 0.08), bv=0.012, gloss=0.2, sh=0.5, ol=0.6, grad=0)
    top = poly([(lx - 0.12, 0.56), (lx + 0.12, 0.56), (lx + 0.10, 0.50), (lx - 0.10, 0.46)])
    shp(cv, top, vgrad('#d0ccc4', '#8a867e', 0.46, 0.56), bv=0.008, gloss=0.2, sh=0.4, ol=0.6)
    bk = poly([(lx - 0.10, 0.50), (lx, 0.515), (lx + 0.10, 0.525), (lx + 0.09, 0.47), (lx, 0.462), (lx - 0.09, 0.44)])
    shp(cv, poly([(lx - 0.105, 0.505), (lx + 0.105, 0.53), (lx + 0.10, 0.54), (lx - 0.105, 0.515)]), '#9a1e18', bv=0.004, sh=0.2, ol=0.5)
    shp(cv, bk, '#f4ecd8', bv=0.008, gloss=0.15, sh=0.2, ol=0.55)
    cv.mul(line([(lx, 0.462), (lx, 0.515)], mw(0.006, 0.003)), 0.4)
    cv.mul(lines([((lx - 0.08 + 0.0, 0.46 + 0.012 * k), (lx - 0.015, 0.47 + 0.012 * k)) for k in range(3)] + [((lx + 0.015, 0.475 + 0.012 * k), (lx + 0.08, 0.48 + 0.012 * k)) for k in range(3)], mw(0.004, 0.002)), 0.4)
    shp(cv, line([(lx + 0.02, 0.52), (lx + 0.03, 0.60)], mw(0.008, 0.004)), '#c8201a', bv=0.002, sh=0.1)
    fr = sub(rect(XMIN - 0.1, -0.1, XMAX + 0.1, 1.1), union(rect(0.10, 0.36, 0.90, 1.1), poly(bez((0.10, 0.37), (0.10, 0.10), (0.50, 0.04), 14) + bez((0.50, 0.04), (0.90, 0.10), (0.90, 0.37), 14))))
    n = noise(cv.rng, 20, 3)
    shp(cv, fr, clip01(vgrad('#b8b4ac', '#6a6660', 0.0, 1.0) * (0.85 + 0.3 * n[..., None])), bv=0.04, gloss=0.2, sh=0.5, ol=0.65)
    cv.mul(lines([((x, -0.1), (x, 1.1)) for x in (0.06, 0.94)] + [((XMIN, y), (0.1, y)) for y in np.arange(0.1, 1.0, 0.12)] + [((0.9, y), (XMAX, y)) for y in np.arange(0.06, 1.0, 0.12)], mw(0.005, 0.0025)) * fr, 0.3)
    return fin(cv, 'bronze')


def dove(cx, cy, s):
    body = ell(cx, cy, s * 0.30, s * 0.14)
    head = ell(cx + s * 0.30, cy - s * 0.10, s * 0.10)
    beak = poly([(cx + s * 0.38, cy - s * 0.12), (cx + s * 0.48, cy - s * 0.08), (cx + s * 0.38, cy - s * 0.06)])
    tail = poly([(cx - s * 0.22, cy - s * 0.04), (cx - s * 0.55, cy - s * 0.14), (cx - s * 0.55, cy + s * 0.14), (cx - s * 0.22, cy + s * 0.06)])
    w1 = poly([(cx - s * 0.10, cy - s * 0.06), (cx - s * 0.30, cy - s * 0.55), (cx - s * 0.08, cy - s * 0.42), (cx + s * 0.05, cy - s * 0.62), (cx + s * 0.16, cy - s * 0.35), (cx + s * 0.16, cy - s * 0.04)])
    return union(body, head, tail, w1), beak


@reg
def hz_faculty_of_theology():
    cv = Canvas(81411)
    f = folds(5.0, 0.6, 1.0, 0.2)
    cv.fill(clip01(vgrad('#2a3a8a', '#0a1236', 0.0, 1.0) * f[..., None]))
    cx, cy, r = 0.5, 0.52, 0.36
    shp(cv, ell(cx, cy, r), rgrad(cx - 0.1, cy - 0.12, r * 1.4, '#ffe48a', '#9a6a14'), bv=0.04, gloss=0.6, sh=0.6, ol=0.7)
    det(cv, ells([(cx + r * 0.88 * math.cos(2 * math.pi * k / 28), cy + r * 0.88 * math.sin(2 * math.pi * k / 28), 0.012, 0.012) for k in range(28)]), '#fff0a0', bv=0.004, gloss=0.8, ol=0.3)
    field = ell(cx, cy, r * 0.78)
    shp(cv, field, rgrad(cx, cy - 0.05, r, '#3a52b0', '#16245a'), bv=0.02, depth=-1, gloss=0.1, sh=0, ol=0.6)
    bx, by = cx, cy + 0.12
    bk = polys([[(bx, by - 0.04), (bx - 0.17, by - 0.07), (bx - 0.17, by + 0.06), (bx, by + 0.09)], [(bx, by - 0.04), (bx + 0.17, by - 0.07), (bx + 0.17, by + 0.06), (bx, by + 0.09)]])
    shp(cv, bk, '#f8f6f0', bv=0.014, gloss=0.2, sh=0.35, ol=0.6)
    cv.mul(line([(bx, by - 0.04), (bx, by + 0.09)], mw(0.008, 0.004)), 0.4)
    cv.mul(lines([((bx - 0.14, by - 0.03 + 0.03 * k), (bx - 0.03, by - 0.01 + 0.03 * k)) for k in range(3)] + [((bx + 0.03, by - 0.01 + 0.03 * k), (bx + 0.14, by - 0.03 + 0.03 * k)) for k in range(3)], mw(0.005, 0.0025)), 0.35)
    dm, beak = dove(cx - 0.01, cy - 0.10, 0.36)
    cv.glow(dm, '#ffffff', 0.03, 0.3)
    shp(cv, dm, vgrad('#ffffff', '#c8d0e0', cy - 0.32, cy - 0.04), bv=0.02, gloss=0.4, sh=0.4, ol=0.6)
    shp(cv, beak, '#f0b040', bv=0.003, sh=0, ol=0.4)
    cv.over('#1a1a2a', ell(cx + 0.105, cy - 0.14, 0.008))
    return fin(cv, 'bronze')


def deer(cv, x, base, s, d=1, col='#f6f2ea', head='high'):
    """The white deer of the grotto (kit_animals.py)."""
    KA.deer(cv, x, base, 0.86 * s, d, col, head=head, belly='#ffffff')


def ink_mountains(cv, specs, col='#7a8a90', mist='#e8ecea'):
    for (x, y, w, h, a) in specs:
        m = poly(bez((x - w, y), (x - w * 0.3, y - h * 1.4), (x, y - h), 10) + bez((x, y - h), (x + w * 0.4, y - h * 1.2), (x + w, y), 10), soft=3)
        cv.over(vgrad(darken(col, 0.1), mist, y - h, y), m * a)


@wonder
def hz_white_deer_grotto_academy():
    cv = Canvas(81412)
    rng = cv.rng
    cv.fill(vgrad('#c8d4d8', '#f2f2ea', 0.0, 0.6))
    if ICON:
        ink_mountains(cv, [(0.70, 0.62, 0.42, 0.50, 0.85), (0.20, 0.62, 0.34, 0.30, 0.6)])
        cv.over('#f2f2ea', band(0.50, 0.62) * 0.7)
        ground(cv, 0.74, '#8a9a7a', '#4a5a42', rough=0.2)
        for (x, b, s) in ((0.10, 0.80, 0.42), (0.90, 0.80, 0.46), (0.82, 0.70, 0.30)):
            pine(cv, x, b, s, col='#2a4a3a', trunk='#4a3424')
        shp(cv, rect(0.24, 0.48, 0.76, 0.78), vgrad('#f2efe8', '#b8b4aa', 0.48, 0.78), bv=0.008, gloss=0.1, sh=0.45, ol=0.6)
        det(cv, rect(0.42, 0.58, 0.58, 0.78), '#5a2a1a', depth=-1, ol=0.5)
        det(cv, rect(0.495, 0.58, 0.505, 0.78), '#3a1a0e', ol=0)
        det(cv, ells([(0.47, 0.68, 0.008, 0.008), (0.53, 0.68, 0.008, 0.008)]), '#e8c060', gloss=0.7)
        chinese_roof(cv, 0.16, 0.84, 0.50, 0.33, '#6a7078')
        shp(cv, rect(0.36, 0.78, 0.64, 0.82), '#a8a49c', bv=0.004, sh=0.3)
        deer(cv, 0.40, 0.92, 0.20, d=1)
        return fin(cv, 'gold', 'gold')
    ink_mountains(cv, [(0.50, 0.50, 0.50, 0.46, 0.9), (0.0, 0.52, 0.40, 0.26, 0.6), (1.05, 0.50, 0.40, 0.32, 0.65)])
    cv.over('#f2f2ea', band(0.36, 0.56) * clip01((noise(rng, 3, 3) - 0.3) * 1.5) * 0.7)
    ground(cv, 0.56, '#8a9a7a', '#4a5a42', rough=0.2)
    # halls among the old pines
    for (x0, x1, top, base, ridge) in ((-0.22, 0.06, 0.48, 0.60, 0.40), (0.86, 1.18, 0.47, 0.60, 0.39)):
        shp(cv, rect(x0, top, x1, base), vgrad('#efece4', '#b8b4aa', top, base), bv=0.006, sh=0.4)
        det(cv, rects([(x0 + 0.02 + 0.06 * k, top + 0.03, x0 + 0.045 + 0.06 * k, base) for k in range(int((x1 - x0) / 0.06))]), '#5a2a1a', ol=0.3)
        chinese_roof(cv, x0 - 0.04, x1 + 0.04, top + 0.01, ridge, '#6a7078')
    # the lecture hall, open to the court: the master on his low platform, the students in blue
    hx0, hx1, ht, hb = 0.18, 0.82, 0.44, 0.70
    cv.over(vgrad('#3a2a20', '#5a4030', ht, hb), rect(hx0, ht, hx1, hb))
    shp(cv, rect(0.42, 0.60, 0.58, 0.64), '#7a5a3a', bv=0.004, sh=0.3)
    h, (hx, hy), hr = seated(cv, 0.50, 0.60, 0.16, d=1, coat='#2a2a30', robe='#2a2a30', skin='#e0b890', hair='#1a1a1a', beard='#3a3a3a', hand=(0.54, 0.56))
    hat(cv, hx, hy, hr, 'tall', '#1a1a1e')
    sts = []
    for row, y in enumerate((0.66, 0.70)):
        for k in range(7):
            x = 0.24 + 0.085 * k + (0.04 if row else 0.0)
            if 0.43 < x < 0.57 and row == 0:
                continue
            sts.append((x, y - 0.035, 0.012, '#2a5aa8', '#e0b890', '#1a1a1a'))
    heads_row(cv, sts, sh=0.1)
    for x in np.linspace(hx0, hx1, 7):
        shp(cv, rect(x - 0.01, ht, x + 0.01, hb), hgrad('#c8503a', '#7a2418', x - 0.01, x + 0.01), bv=0.004, gloss=0.3, sh=0.25)
    chinese_roof(cv, hx0 - 0.08, hx1 + 0.08, ht + 0.01, 0.30, '#626870')
    shp(cv, rect(hx0 - 0.04, hb, hx1 + 0.04, hb + 0.03), '#a8a49c', bv=0.004, sh=0.3)
    for (x, b, s) in ((-0.12, 0.70, 0.40), (0.10, 0.66, 0.34), (0.94, 0.68, 0.38), (1.16, 0.70, 0.42)):
        pine(cv, x, b, s, col='#2a4a3a', trunk='#4a3424')
    # the clear stream with its stone bridge, the white deer drinking
    st = poly([(XMIN - 0.1, 0.80), (0.3, 0.78), (0.7, 0.80), (XMAX + 0.1, 0.78), (XMAX + 0.1, 0.90), (0.6, 0.92), (0.2, 0.90), (XMIN - 0.1, 0.92)])
    cv.over(vgrad('#a8c8d0', '#5a8a98', 0.78, 0.92), st)
    cv.add('#ffffff', st * clip01((np.sin(YN * 330 + XN * 10 + noise(rng, 10, 2) * 16) - 0.72) * 4) * 0.26)
    ground(cv, 0.91, '#8a9a7a', '#4a5a42', rough=0.2)
    br = sub(poly(bez((0.02, 0.86), (0.18, 0.70), (0.34, 0.86), 16) + [(0.34, 0.90), (0.02, 0.90)]), poly(bez((0.08, 0.92), (0.18, 0.80), (0.28, 0.92), 12)))
    shp(cv, br, vgrad('#c8c4bc', '#7a766e', 0.72, 0.92), bv=0.008, gloss=0.2, sh=0.4, ol=0.6)
    deer(cv, 0.78, 0.925, 0.215, d=-1, head='low')
    return fin(cv, 'gold', 'gold')


def gable_house(cv, x0, x1, top, base, col='#a8523a', roof='#4a5058', rng=None, step=False):
    w = x1 - x0
    m = rect(x0, top, x1, base)
    if step:
        gab = polys([[(x0, top), (x0, top - w * 0.2), (x0 + w * 0.2, top - w * 0.2), (x0 + w * 0.2, top - w * 0.4), (x0 + w * 0.4, top - w * 0.4), (x0 + w * 0.4, top - w * 0.6),
                      (x1 - w * 0.4, top - w * 0.6), (x1 - w * 0.4, top - w * 0.4), (x1 - w * 0.2, top - w * 0.4), (x1 - w * 0.2, top - w * 0.2), (x1, top - w * 0.2), (x1, top)]])
    else:
        gab = poly([(x0, top + 0.002), ((x0 + x1) / 2, top - w * 0.6), (x1, top + 0.002)])
    shp(cv, union(m, gab), vgrad(lighten(col, 0.12), darken(col, 0.3), top - w * 0.6, base), bv=0.006, gloss=0.1, sh=0.4, ol=0.55)
    cv.mul(bricks(x0, top, mw(0.035, 0.018), mw(0.014, 0.007), mw(0.003, 0.0012)) * union(m, gab), 0.15)
    rows = int((base - top) / 0.08)
    ws = [(x0 + w * 0.22, top + 0.02 + 0.08 * j, x0 + w * 0.42, top + 0.06 + 0.08 * j) for j in range(rows)] + [(x0 + w * 0.58, top + 0.02 + 0.08 * j, x0 + w * 0.78, top + 0.06 + 0.08 * j) for j in range(rows)]
    det(cv, rects(ws), '#2a3040', depth=-1, ol=0.3)


@reg
def hz_refugees_quarter():
    cv = Canvas(81413)
    sky(cv, '#5a88c0', '#e4e8ec', 0.6, clouds=0.35)
    ground(cv, 0.82, '#8a8478', '#4a4640', rough=0.2)
    cv.mul(lines([((x, 0.82), (x - 0.1, 1.0)) for x in np.arange(0.0, 1.2, 0.06)] + [((-0.1, y), (1.1, y)) for y in (0.86, 0.91, 0.96)], mw(0.004, 0.002)) * band(0.82, 1.1), 0.3)
    houses = [(0.30, 0.42, 0.34, '#a8523a', True), (0.42, 0.52, 0.30, '#b8603e', False), (0.78, 0.88, 0.32, '#9a4a34', True), (0.88, 0.98, 0.36, '#a8583c', False)]
    for (x0, x1, top, c, st) in houses:
        gable_house(cv, x0, x1, top, 0.83, c, step=st)
    hall = rect(0.52, 0.48, 0.78, 0.83)
    shp(cv, hall, vgrad('#ece6da', '#b8b0a2', 0.48, 0.83), bv=0.008, gloss=0.1, sh=0.45, ol=0.6)
    shp(cv, poly([(0.50, 0.485), (0.56, 0.36), (0.74, 0.36), (0.80, 0.485)]), vgrad('#5a606a', '#2a2e36', 0.36, 0.49), bv=0.01, gloss=0.3, sh=0.4, ol=0.6)
    det(cv, union(*[union(rect(x - 0.02, 0.56, x + 0.02, 0.70), ell(x, 0.56, 0.02)) for x in (0.57, 0.65, 0.73)]), '#3a4458', depth=-1, ol=0.4)
    det(cv, union(rect(0.62, 0.74, 0.68, 0.83), ell(0.65, 0.74, 0.03)), '#4a3020', depth=-1, ol=0.45)
    # the gate and the newcomers with their bundles
    gm = sub(rect(0.02, 0.30, 0.28, 0.92), union(rect(0.08, 0.52, 0.22, 0.92), ell(0.15, 0.52, 0.07, 0.07)))
    shp(cv, union(gm, merlons(0.01, 0.29, 0.30, 0.04, 0.04, 0.02)), vgrad('#c8c0b0', '#7a746a', 0.26, 0.92), bv=0.012, gloss=0.15, sh=0.5, ol=0.65)
    for (x, c, bundle) in ((0.20, '#2a4a8a', 'head'), (0.30, '#3a5a9a', 'back'), (0.40, '#5a6a7a', 'hand')):
        h, (hx, hy), hr = person(cv, x, 0.93, 0.30, d=1, coat=c, robe=c if bundle == 'head' else None, skin='#e0b08a', hair='#3a2a1c', arm=(150, 160) if bundle == 'head' else (20, 40), stride=0.12)
        if bundle == 'head':
            shp(cv, ell(hx, hy - hr * 1.6, hr * 1.5, hr * 0.9), '#d8c8a0', bv=0.006, gloss=0.2, sh=0.25, ol=0.55)
        elif bundle == 'back':
            shp(cv, ell(hx - 0.04, hy + 0.08, 0.04, 0.05), '#8a6a42', bv=0.008, gloss=0.2, sh=0.3, ol=0.55)
            hat(cv, hx, hy, hr, 'cap', '#2a2a30')
        else:
            shp(cv, ell(h[0], h[1] + 0.02, 0.03, 0.025), '#a87a4a', bv=0.006, gloss=0.2, sh=0.3, ol=0.55)
            hat(cv, hx, hy, hr, 'bowler', '#1a1a1e')
    return fin(cv, 'bronze')


def mughal_pavilion(cv, cx, base, s, stone='#b8543a'):
    SL = lighten(stone, 0.15)
    for k in range(3):
        shp(cv, rect(cx - (0.46 - 0.02 * k) * s, base - (0.035 + 0.03 * k) * s, cx + (0.46 - 0.02 * k) * s, base - 0.03 * k * s), vgrad(SL, darken(stone, 0.25), base - 0.1 * s, base), bv=0.004, gloss=0.15, sh=0.4, ol=0.55)
    top, bot = base - 0.56 * s, base - 0.10 * s
    for sx in (-1, 1):
        _chhatri(cv, cx + sx * 0.20 * s, top - 0.02 * s, 0.17 * s, stone, back=True)
    body = rect(cx - 0.31 * s, top, cx + 0.31 * s, bot)
    shp(cv, body, vgrad(SL, darken(stone, 0.2), top, bot), bv=0.01 * s + 0.003, gloss=0.15, sh=0.5, ol=0.6)
    for (y0, y1) in ((top + 0.06 * s, top + 0.20 * s), (top + 0.28 * s, bot - 0.02 * s)):
        arches = union(*[union(rect(cx + f * s - 0.04 * s, y0 + 0.04 * s, cx + f * s + 0.04 * s, y1), ell(cx + f * s, y0 + 0.04 * s, 0.04 * s, 0.04 * s)) for f in (-0.21, -0.07, 0.07, 0.21)])
        det(cv, arches, darken(stone, 0.45), depth=-1, ol=0.4, bv=0.005)
    shp(cv, rect(cx - 0.36 * s, top + 0.21 * s, cx + 0.36 * s, top + 0.245 * s), darken(stone, 0.1), bv=0.004, gloss=0.2, sh=0.45, ol=0.55)
    shp(cv, rect(cx - 0.33 * s, top - 0.035 * s, cx + 0.33 * s, top + 0.005 * s), SL, bv=0.004, gloss=0.2, sh=0.35, ol=0.55)
    for sx in (-1, 1):
        _chhatri(cv, cx + sx * 0.28 * s, top - 0.03 * s, 0.20 * s, stone)


def _chhatri(cv, x, base, s, stone, back=False):
    SL = lighten(stone, 0.15)
    shp(cv, rects([(x - 0.36 * s, base - 0.55 * s, x - 0.26 * s, base), (x + 0.26 * s, base - 0.55 * s, x + 0.36 * s, base)]), SL, bv=0.003, gloss=0.2, sh=0.3, ol=0.55)
    if not back:
        det(cv, rect(x - 0.26 * s, base - 0.50 * s, x + 0.26 * s, base), darken(stone, 0.5), depth=-1, ol=0.3)
    shp(cv, poly([(x - 0.55 * s, base - 0.50 * s), (x + 0.55 * s, base - 0.50 * s), (x + 0.42 * s, base - 0.62 * s), (x - 0.42 * s, base - 0.62 * s)]), stone, bv=0.003, gloss=0.2, sh=0.35, ol=0.55)
    dm = union(ell(x, base - 0.62 * s, 0.36 * s, 0.34 * s) * band(-1, base - 0.62 * s), poly([(x - 0.1 * s, base - 0.92 * s), (x, base - 1.08 * s), (x + 0.1 * s, base - 0.92 * s)]))
    shp(cv, dm, hgrad('#fbf6ee', '#b8b0a4', x - 0.36 * s, x + 0.36 * s), bv=0.1 * s, gloss=0.4, sh=0.35, ol=0.55, grad=0)
    shp(cv, rect(x - 0.02 * s, base - 1.2 * s, x + 0.02 * s, base - 1.02 * s), '#e8c040', bv=0.002, gloss=0.7, sh=0)


@wonder
def hz_ibadat_khana():
    cv = Canvas(81414)
    if ICON:
        sky(cv, '#3a80d0', '#f2e4c8', 0.70, clouds=0.25)
        ground(cv, 0.84, '#c8a070', '#8a6038', rough=0.15)
        mughal_pavilion(cv, 0.53, 0.95, 0.86)
        return fin(cv, 'gold', 'gold')
    # the house of worship by lamplight: men of many faiths debate before the emperor
    cv.fill(vgrad('#2a0e08', '#5a2216', 0.0, 0.7))
    RS = '#a8442e'
    cv.over(vgrad('#8a3a26', '#5a2216', 0.1, 0.7), rect(XMIN - 0.1, 0.10, XMAX + 0.1, 0.70))
    jal = Z()
    for x in np.arange(-0.2, 1.25, 0.2):
        jal = union(jal, union(rect(x - 0.06, 0.24, x + 0.06, 0.50), ell(x, 0.24, 0.06, 0.06)))
    det(cv, jal, '#3a120a', depth=-1, ol=0.4)
    cv.add('#ffb060', jal * 0.12)
    floor = band(0.70, 1.1)
    cv.over(vgrad('#6a1e18', '#2a0806', 0.70, 1.0), floor)
    cv.over('#b8902a', rects([(XMIN - 0.1, 0.80, XMAX + 0.1, 0.81), (XMIN - 0.1, 0.95, XMAX + 0.1, 0.96)]) * 0.6)
    for x in (-0.20, 0.0, 1.0, 1.20):
        shp(cv, rect(x - 0.03, 0.10, x + 0.03, 0.74), hgrad('#d87a52', '#7a2a1a', x - 0.03, x + 0.03), bv=0.01, gloss=0.3, sh=0.45, grad=0)
        shp(cv, poly([(x - 0.03, 0.18), (x - 0.10, 0.14), (x - 0.10, 0.12), (x + 0.10, 0.12), (x + 0.10, 0.14), (x + 0.03, 0.18)]), '#c8603e', bv=0.006, gloss=0.3, sh=0.4)
    for x in (0.15, 0.85):
        shp(cv, line([(x, 0.0), (x, 0.18)], 0.003), '#c8963a', bv=0.001, sh=0)
        shp(cv, ell(x, 0.20, 0.035, 0.02), '#d8a040', bv=0.006, gloss=0.6, sh=0.2)
        flame2(cv, x, 0.19, 0.04, glow=1.5)
        halo(cv, x, 0.22, 0.5, '#ffb050', 0.35)
    # the emperor's raised seat
    shp(cv, rect(0.38, 0.52, 0.62, 0.66), vgrad('#c8603e', '#7a2a1a', 0.52, 0.66), bv=0.01, gloss=0.2, sh=0.45, ol=0.6)
    det(cv, rects([(0.40 + 0.04 * k, 0.55, 0.42 + 0.04 * k, 0.64) for k in range(6)]), '#5a1a0e', depth=-1)
    shp(cv, rrect(0.42, 0.40, 0.58, 0.53, 0.04), '#2a6a3a', bv=0.02, gloss=0.3, sh=0.3)
    h, (hx, hy), hr = seated(cv, 0.50, 0.52, 0.20, d=1, coat='#f2ece0', robe='#f2ece0', skin='#c8916a', hair='#1a1008', hand=(0.54, 0.47))
    hat(cv, hx, hy, hr, 'turban', '#f0c850')
    shp(cv, poly([(0.38, 0.28), (0.62, 0.28), (0.58, 0.22), (0.42, 0.22)]), '#c8302a', bv=0.006, gloss=0.3, sh=0.3)
    cv.over('#f0c040', rects([(0.38 + 0.24 * k / 12.0, 0.28, 0.384 + 0.24 * k / 12.0, 0.30) for k in range(13)]))
    # the debaters on the carpets
    folk = [(0.12, 0.88, '#141414', None, 'book', 1), (0.21, 0.88, '#141414', None, None, 1), (0.30, 0.86, '#f2f0ea', 'bare', None, 1),
            (0.70, 0.86, '#f4f2ec', 'cap', None, -1), (0.79, 0.88, '#f8f8f4', 'turbanw', None, -1), (0.88, 0.88, '#2a4a3a', 'turban', None, -1),
            (0.97, 0.89, '#5a3a2a', 'turban', None, -1)]
    for (x, b, c, hd, item, d) in folk:
        if hd == 'bare':
            h, (hx, hy), hr = person(cv, x, b, 0.30, d=d, coat='#b07850', legs='#f4f0e6', skin='#b07850', hair='#2a1a10', arm=(60, 90))
        else:
            h, (hx, hy), hr = person(cv, x, b, 0.30, d=d, coat=c, robe=c, skin='#c8916a',
                                     hair='#2a1a10', beard='#3a2a1c' if hd in ('turban', 'cap') else None, arm=(80, 100) if item else (60, 90))
        if hd == 'cap':
            hat(cv, hx, hy, hr, 'cap', '#f4f2ec')
        elif hd == 'turbanw':
            hat(cv, hx, hy, hr, 'turban', '#ffffff')
        elif hd == 'turban':
            hat(cv, hx, hy, hr, 'turban', '#e8e0cc' if x < 0.95 else '#2a6a3a')
        elif hd == 'bare':
            cv.over('#fbf8f0', line([(x - 0.03, b - 0.22), (x + 0.03, b - 0.13)], 0.004))
        if item == 'book':
            shp(cv, rect(h[0] - 0.01, h[1] - 0.02, h[0] + 0.03, h[1] + 0.01), '#6a1a14', bv=0.003, sh=0.2, ol=0.5)
    for (x, d) in ((0.40, 1), (0.60, -1)):
        shp(cv, rect(x - 0.04, 0.90, x + 0.04, 0.92), '#5a2a14', bv=0.003, sh=0.3)
        seated(cv, x - d * 0.02, 0.95, 0.20, d=d, coat='#e8dcc4', robe='#e8dcc4', skin='#c8916a', hair='#1a1008', hand=(x + d * 0.01, 0.90))
    return fin(cv, 'gold', 'gold')


def script_lines(cv, at, sg, kind, ink='#2a2420', rows=6, k=0.8):
    ls, ds = [], []
    if kind == 'deva':
        for r in range(rows):
            f = 0.14 + 0.72 * (r + 0.5) / rows
            ls.append([at(sg, t, f) for t in np.linspace(0.14, 0.86, 8)])
            for t in np.linspace(0.18, 0.82, 7):
                a, b = at(sg, t, f), at(sg, t, f + 0.06)
                ls.append([a, b])
    elif kind == 'cjk':
        for c_ in range(5):
            t = 0.18 + 0.64 * (c_ + 0.5) / 5
            for r in range(6):
                f = 0.14 + 0.72 * (r + 0.5) / 6
                p = at(sg, t, f)
                ds.append((p[0], p[1], mw(0.012, 0.005), mw(0.010, 0.0045)))
    else:
        for r in range(rows):
            f = 0.14 + 0.72 * (r + 0.5) / rows
            pts = [at(sg, t, f + 0.02 * math.sin(t * 40)) for t in np.linspace(0.86, 0.14, 14)]
            ls.append(pts)
            p = at(sg, 0.3 + 0.3 * (r % 2), f - 0.06)
            ds.append((p[0], p[1], mw(0.006, 0.0025), mw(0.006, 0.0025)))
    m = Z()
    if ls:
        m = union(m, lines(ls, mw(0.007, 0.003)))
    if ds:
        m = union(m, ells(ds))
    cv.over(ink, m * k)


@reg
def hz_faculty_of_religious_studies():
    cv = Canvas(81415)
    cv.fill(vgrad('#3a2414', '#1a0e06', 0.0, 0.6))
    rng = cv.rng
    for row in range(3):
        y = 0.04 + row * 0.16
        shp(cv, rect(-0.1, y + 0.14, 1.1, y + 0.155), '#6a4020', bv=0.003, sh=0.3)
        x = -0.02
        while x < 1.02:
            bw = 0.022 + 0.02 * rng.random()
            c = ['#7a1e18', '#1e3a5a', '#2a4a2a', '#6a5a2a', '#4a2a4a', '#8a6a3a'][int(rng.integers(0, 6))]
            bh = 0.10 + 0.035 * rng.random()
            shp(cv, rect(x, y + 0.14 - bh, x + bw, y + 0.14), c, bv=0.003, gloss=0.3, sh=0.2, ol=0.4)
            x += bw + 0.003
    g = grain_h(cv, 0.05, 0.003)
    tbl = poly([(-0.1, 0.52), (1.1, 0.52), (1.1, 1.1), (-0.1, 1.1)])
    cv.over(clip01(vgrad('#7a4a26', '#3a1e0c', 0.52, 1.0) * (0.8 + 0.3 * g[..., None])), tbl)
    halo(cv, 0.80, 0.52, 0.45, '#ffd080', 0.4)
    for (cx, yt, yb, w, kind, cov) in ((0.24, 0.50, 0.66, 0.36, 'cjk', '#6a1e18'), (0.62, 0.48, 0.63, 0.34, 'arab', '#1e3a5a'), (0.44, 0.68, 0.92, 0.56, 'deva', '#2a4a2a')):
        bk = open_book(cv, cx, yt, yb, w, cover=cov, pages='#f6eed8', thick=0.025, rows=0)
        for sg in (-1, 1):
            script_lines(cv, bk['at'], sg, kind)
    lx = 0.84
    shp(cv, union(ell(lx, 0.62, 0.08, 0.022), rect(lx - 0.012, 0.38, lx + 0.012, 0.62)), hgrad('#ffe08a', '#8a5a14', lx - 0.08, lx + 0.08), bv=0.008, gloss=0.75, sh=0.45, ol=0.6, grad=0)
    shp(cv, line([(lx, 0.39), (lx - 0.10, 0.33)], mw(0.016, 0.008)), '#c8963a', bv=0.004, gloss=0.6, sh=0.3)
    shade = poly([(lx - 0.20, 0.42), (lx - 0.02, 0.42), (lx - 0.05, 0.30), (lx - 0.17, 0.30)])
    shp(cv, shade, vgrad('#f0c860', '#8a5a14', 0.30, 0.42), bv=0.014, gloss=0.75, sh=0.4, ol=0.6)
    cv.add('#fff0c0', ell(lx - 0.11, 0.425, 0.08, 0.012, soft=3) * 0.8)
    return fin(cv, 'steel')


@wonder
def hz_capstone_altar():
    cv = Canvas(81416)
    rng = cv.rng
    if ICON:
        cv.fill(vgrad('#3a2a1a', '#1a1008', 0.0, 1.0))
        ar = sub(rect(-0.1, -0.1, 1.1, 0.70), union(rect(0.10, 0.34, 0.90, 0.70), ell(0.5, 0.36, 0.40, 0.30)))
        cv.over(vgrad('#6a5034', '#3a2a18', 0.3, 0.7), union(rect(0.10, 0.34, 0.90, 0.70), ell(0.5, 0.36, 0.40, 0.30)))
        cv.add('#ffe0a0', ell(0.5, 0.30, 0.30, 0.18, soft=10) * 0.3)
        cols = ['#d8302a', '#f4f2ea', '#2a5ad8', '#e8b020', '#2a9a4a', '#e88a20', '#7a3a9a']
        for k in range(7):
            x = 0.18 + k * 0.107
            fl = poly([(x - 0.04, 0.30 + 0.03 * abs(k - 3) * 0.3), (x + 0.04, 0.30 + 0.03 * abs(k - 3) * 0.3), (x + 0.04, 0.52), (x, 0.49), (x - 0.04, 0.52)])
            shp(cv, fl, vgrad(lighten(cols[k], 0.15), darken(cols[k], 0.3), 0.3, 0.52), bv=0.008, gloss=0.3, sh=0.35, ol=0.55)
        shp(cv, arc(0.5, 0.06, 0.48, 0.30, 25, 155, mw(0.012, 0.005)), '#d8a840', bv=0.003, sh=0.2)
        shp(cv, ar, vgrad('#e8c070', '#8a6a30', 0.0, 0.7), bv=0.03, gloss=0.45, sh=0.5, ol=0.65)
        det(cv, ar * clip01(ell(0.5, 0.36, 0.46, 0.36) - ell(0.5, 0.36, 0.41, 0.31)), '#fff0b0', gloss=0.6, ol=0.3)
        shp(cv, rect(0.04, 0.64, 0.96, 0.74), vgrad('#7a4a24', '#3a1e0a', 0.64, 0.74), bv=0.01, gloss=0.3, sh=0.5, ol=0.6)
        cv.over(vgrad('#8a1e18', '#4a0a08', 0.74, 1.0), rect(0.0, 0.74, 1.0, 1.0))
        cv.over('#e8b030', rects([(0.0, 0.76, 1.0, 0.775)]) * 0.8)
        ros = poly([(0.36, 0.86), (0.64, 0.86), (0.60, 0.58), (0.40, 0.58)])
        shp(cv, ros, vgrad('#a8723a', '#5a3214', 0.58, 0.86), bv=0.014, gloss=0.35, sh=0.55, ol=0.65)
        det(cv, rect(0.43, 0.63, 0.57, 0.80), '#7a4a20', depth=-1, ol=0.4)
        shp(cv, poly([(0.37, 0.58), (0.63, 0.58), (0.66, 0.54), (0.34, 0.54)]), '#c8925a', bv=0.006, gloss=0.4, sh=0.3, ol=0.6)
        gv = union(rot(rrect(0.45, 0.47, 0.59, 0.51, 0.012), -12, 0.52, 0.49), rot(rect(0.55, 0.49, 0.62, 0.505), -12, 0.52, 0.49))
        shp(cv, gv, vgrad('#8a5a2a', '#3a1e0a', 0.46, 0.52), bv=0.01, gloss=0.6, sh=0.45, ol=0.6)
        return fin(cv, 'silver', 'silver')
    # the Hall of Columbus, September 1893, seen from the back of the hall
    cv.fill(vgrad('#3a2a1a', '#6a4a2a', 0.0, 0.6))
    vault = union(*[arc(0.5, 0.62, 0.70 + 0.12 * k, 0.56, 180, 360, 0.018) for k in range(4)])
    shp(cv, vault, '#c8a060', bv=0.006, gloss=0.4, sh=0.3)
    for x in (0.18, 0.5, 0.82, -0.12, 1.12):
        shp(cv, line([(x, 0.0), (x, 0.10)], 0.003), '#3a2a1a', bv=0.001, sh=0)
        g_ = ells([(x + 0.03 * math.cos(a), 0.12, 0.008, 0.008) for a in np.linspace(0, math.pi, 5)])
        cv.glow(g_, '#ffd890', 0.03, 0.8)
        cv.add('#fff4d0', g_)
        halo(cv, x, 0.14, 0.3, '#ffd080', 0.3)
    shp(cv, rect(XMIN - 0.1, 0.20, XMAX + 0.1, 0.24), '#d8a840', bv=0.006, gloss=0.6, sh=0.3)
    cols = ['#d8302a', '#f4f2ea', '#2a5ad8', '#e8b020', '#2a9a4a', '#e88a20', '#7a3a9a', '#f4f2ea', '#c8302a', '#2a7ab0']
    for k in range(12):
        x = 0.06 + k * 0.08
        c = cols[k % len(cols)]
        shp(cv, poly([(x - 0.03, 0.25), (x + 0.03, 0.25), (x + 0.03, 0.40), (x, 0.38), (x - 0.03, 0.40)]), vgrad(lighten(c, 0.15), darken(c, 0.3), 0.25, 0.4), bv=0.004, gloss=0.3, sh=0.3, ol=0.5)
    cv.over('#5a3a1e', rect(XMIN - 0.1, 0.40, XMAX + 0.1, 0.58))
    shp(cv, rect(0.04, 0.54, 0.96, 0.60), vgrad('#8a5a2a', '#4a2a10', 0.54, 0.6), bv=0.006, gloss=0.3, sh=0.4)
    dels = [(0.10, '#141414', None), (0.17, '#f4f2ec', 'cap'), (0.24, '#141414', 'tall'), (0.31, '#8a5a2a', 'cap'), (0.38, '#f4f2ec', 'turbanw'),
            (0.62, '#141414', None), (0.69, '#f4f2ec', None), (0.76, '#2a2a2a', 'tall'), (0.83, '#7a5a3a', None), (0.90, '#141414', None)]
    for (x, c, hd) in dels:
        h, (hx, hy), hr = seated(cv, x, 0.545, 0.14, d=1 if x < 0.5 else -1, coat=c, robe=c, skin='#d8a87a', hair='#3a2a1c', hand=(x, 0.52))
        if hd == 'turbanw':
            hat(cv, hx, hy, hr, 'turban', '#ffffff')
        elif hd:
            hat(cv, hx, hy, hr, hd, '#1a1a1a' if hd == 'tall' else c)
    shp(cv, poly([(0.46, 0.60), (0.54, 0.60), (0.53, 0.52), (0.47, 0.52)]), '#7a4a24', bv=0.004, gloss=0.3, sh=0.4)
    h, (hx, hy), hr = person(cv, 0.53, 0.56, 0.16, d=-1, coat='#e8901a', robe='#e8901a', skin='#c8916a', hair='#1a1008', arm=(90, 100))
    hat(cv, hx, hy, hr, 'turban', '#f0a020')
    cv.glow(ell(0.53, 0.47, 0.03, 0.06), '#ffd060', 0.03, 0.4)
    specs = []
    for r in range(9):
        y = 0.64 + r * 0.045
        s = 0.012 + r * 0.0028
        n_ = int((XMAX - XMIN + 0.2) / (s * 2.1))
        for i in range(n_):
            x = XMIN - 0.05 + (i + 0.5 * (r % 2)) * s * 2.1 + rng.uniform(-0.004, 0.004)
            specs.append((x, y, s, ['#2a2a30', '#3a3028', '#4a3a2a', '#2a2a3a', '#5a4a3a'][int(rng.integers(0, 5))], '#d8a87a',
                          ['#2a1a10', '#5a4a3a', '#8a8a8a'][int(rng.integers(0, 3))]))
    heads_row(cv, specs, sh=0.1, ol=0.4)
    for x in (-0.18, 1.18):
        shp(cv, rect(x - 0.10, 0.30, x + 0.10, 0.34), '#c8a060', bv=0.004, gloss=0.4, sh=0.4)
        heads_row(cv, [(x - 0.08 + 0.03 * k, 0.29, 0.011, '#3a3028', '#d8a87a', '#3a2a1c') for k in range(6)], sh=0.1)
    return fin(cv, 'silver', 'silver')


@reg
def hz_cosmist_circle():
    cv = Canvas(81417)
    wp = folds(14.0, 0.85, 1.0)
    cv.fill(clip01(vgrad('#2a5a3e', '#14301e', 0.0, 0.66) * wp[..., None]))
    win = union(rect(0.28, 0.20, 0.72, 0.58), ell(0.5, 0.20, 0.22, 0.14) * band(-1, 0.20))
    cv.over(vgrad('#060c30', '#1a2a6a', 0.06, 0.58), win)
    starfield(cv, 160, 0.9, mask=win, big=3)
    shp(cv, sub(union(rect(0.26, 0.19, 0.74, 0.60), ell(0.5, 0.19, 0.24, 0.16) * band(-1, 0.19)), win), '#e0d8c8', bv=0.008, gloss=0.2, sh=0.4, ol=0.6)
    det(cv, rects([(0.495, 0.06, 0.505, 0.58), (0.28, 0.36, 0.72, 0.37)]), '#e0d8c8', ol=0.4)
    g = grain_h(cv, 0.05, 0.003)
    cv.over(clip01(vgrad('#6a4426', '#2a160a', 0.62, 1.0) * (0.8 + 0.3 * g[..., None])), band(0.62, 1.1))
    halo(cv, 0.5, 0.66, 0.45, '#ffc070', 0.2)
    chairs_back = [(0.20, 0.66), (0.34, 0.62), (0.66, 0.62), (0.80, 0.66)]
    for (x, y) in chairs_back:
        shp(cv, rrect(x - 0.06, y - 0.12, x + 0.06, y + 0.02, 0.03), vgrad('#3a7a4e', '#14381e', y - 0.12, y + 0.02), bv=0.02, gloss=0.3, sh=0.45, ol=0.6)
    shp(cv, rect(0.48, 0.74, 0.52, 0.88), '#5a3418', bv=0.006, gloss=0.3, sh=0.4)
    shp(cv, ell(0.5, 0.88, 0.08, 0.02), '#5a3418', bv=0.006, sh=0.3)
    shp(cv, ell(0.5, 0.72, 0.20, 0.06), vgrad('#a06a3a', '#5a3418', 0.66, 0.78), bv=0.014, gloss=0.4, sh=0.5, ol=0.6)
    bk = polys([[(0.40, 0.70), (0.47, 0.71), (0.47, 0.74), (0.40, 0.73)], [(0.47, 0.71), (0.54, 0.70), (0.54, 0.73), (0.47, 0.74)]])
    shp(cv, bk, '#f4ecd4', bv=0.004, gloss=0.1, sh=0.3, ol=0.55)
    shp(cv, lines([((0.58, 0.71), (0.555, 0.75)), ((0.58, 0.71), (0.605, 0.75)), ((0.58, 0.71), (0.58, 0.76))], mw(0.008, 0.004)), '#5a3a1e', bv=0.002, sh=0.2)
    shp(cv, rot(rrect(0.52, 0.665, 0.66, 0.69, 0.008), 28, 0.58, 0.68), hgrad('#ffe08a', '#8a5a14', 0.52, 0.66), bv=0.01, gloss=0.8, sh=0.35, ol=0.6)
    for (x, y) in ((0.22, 0.92), (0.78, 0.92), (0.50, 1.00)):
        shp(cv, rrect(x - 0.10, y - 0.16, x + 0.10, y, 0.04), vgrad('#3a7a4e', '#10301a', y - 0.16, y), bv=0.025, gloss=0.3, sh=0.5, ol=0.65)
        det(cv, rrect(x - 0.075, y - 0.13, x + 0.075, y - 0.02, 0.03), '#2a6a3e', depth=-1, ol=0.3)
    return fin(cv, 'steel')


def log_house(cv, x0, x1, top, base, s, rng=None, lit=True, mezz=True, rocket=True):
    """Tsiolkovsky's wooden house in Kaluga: log walls, carved white window frames, a mezzanine workroom, a porch."""
    W = vgrad('#9a8264', '#5a4630', top, base)
    w = x1 - x0
    body = rect(x0, top, x1, base)
    shp(cv, body, W, bv=0.006, gloss=0.15, sh=0.45, ol=0.6)
    cv.mul(lines([((x0, y), (x1, y)) for y in np.arange(top + 0.02 * s, base, 0.03 * s)], mw(0.005, 0.0022)) * body, 0.35)
    for k in range(3):
        wx = x0 + w * (0.2 + 0.3 * k)
        wm = rect(wx - 0.035 * s, top + 0.07 * s, wx + 0.035 * s, top + 0.17 * s)
        det(cv, union(rect(wx - 0.05 * s, top + 0.055 * s, wx + 0.05 * s, top + 0.19 * s), poly([(wx - 0.055 * s, top + 0.055 * s), (wx, top + 0.025 * s), (wx + 0.055 * s, top + 0.055 * s)])), '#f2ece0', ol=0.4)
        cv.over('#ffd890' if lit else '#3a4458', wm)
        det(cv, rects([(wx - 0.002 * s, top + 0.07 * s, wx + 0.002 * s, top + 0.17 * s), (wx - 0.035 * s, top + 0.115 * s, wx + 0.035 * s, top + 0.12 * s)]), '#f2ece0', ol=0)
    shp(cv, poly([(x0 - 0.03 * s, top + 0.005), (x0 + w * 0.08, top - 0.12 * s), (x1 - w * 0.08, top - 0.12 * s), (x1 + 0.03 * s, top + 0.005)]), vgrad('#7a8a7a', '#3a4a3e', top - 0.12 * s, top), bv=0.008, gloss=0.3, sh=0.4, ol=0.6)
    if mezz:
        mx0, mx1 = x0 + w * 0.30, x1 - w * 0.30
        mt = top - 0.30 * s
        shp(cv, rect(mx0, mt, mx1, top - 0.08 * s), vgrad('#9a8264', '#6a5238', mt, top), bv=0.006, gloss=0.15, sh=0.4, ol=0.6)
        cv.mul(lines([((mx0, y), (mx1, y)) for y in np.arange(mt + 0.02 * s, top - 0.08 * s, 0.03 * s)], mw(0.005, 0.0022)) * rect(mx0, mt, mx1, top - 0.08 * s), 0.35)
        mwx = (mx0 + mx1) / 2
        mwin = rect(mwx - 0.07 * s, mt + 0.05 * s, mwx + 0.07 * s, top - 0.11 * s)
        det(cv, rect(mwx - 0.085 * s, mt + 0.035 * s, mwx + 0.085 * s, top - 0.095 * s), '#f2ece0', ol=0.4)
        cv.over(vgrad('#ffe8a8', '#e8a850', mt, top), mwin)
        if not ICON:
            seated(cv, mwx + 0.02 * s, top - 0.13 * s, 0.10 * s, d=-1, coat='#3a3a40', skin='#e0b890', hair='#e8e8e8', beard='#e8e8e8', lean=0.5, hand=(mwx - 0.03 * s, top - 0.15 * s))
            cv.over('#fff8e8', rect(mwx - 0.06 * s, top - 0.14 * s, mwx - 0.01 * s, top - 0.13 * s))
        if rocket:
            rx_ = mwx + 0.045 * s
            ry_ = top - 0.11 * s
            brass_rocket(cv, rx_, ry_, 0.10 * s)
        det(cv, rect(mwx - 0.09 * s, top - 0.11 * s, mwx + 0.09 * s, top - 0.10 * s), '#f2ece0', ol=0.4)
        shp(cv, poly([(mx0 - 0.03 * s, mt + 0.005), ((mx0 + mx1) / 2, mt - 0.14 * s), (mx1 + 0.03 * s, mt + 0.005)]), vgrad('#7a8a7a', '#3a4a3e', mt - 0.14 * s, mt), bv=0.008, gloss=0.3, sh=0.4, ol=0.6)
    # the carved porch at the side
    px = x0 - 0.10 * s
    shp(cv, rects([(px, top + 0.06 * s, px + 0.012 * s, base), (x0 - 0.012 * s, top + 0.06 * s, x0, base)]), '#e8e0d0', bv=0.002, sh=0.3)
    shp(cv, poly([(px - 0.03 * s, top + 0.07 * s), (px + 0.05 * s, top - 0.02 * s), (x0 + 0.01 * s, top + 0.07 * s)]), '#5a6a5e', bv=0.004, sh=0.3)
    cv.over('#f2ece0', lines([((px, top + 0.08 * s), (px + 0.05 * s, top + 0.12 * s), (x0, top + 0.08 * s))], mw(0.006, 0.0025)))
    shp(cv, rects([(px - 0.01 * s, base - 0.03 * s * k - 0.02 * s, x0, base - 0.03 * s * k) for k in range(3)]), '#8a7a62', bv=0.002, sh=0.3)


def birch(cv, x, base, s, leaf='#e8b030'):
    tr = rect(x - 0.012 * s, base - 0.8 * s, x + 0.012 * s, base)
    shp(cv, tr, hgrad('#ffffff', '#b8b4ac', x - 0.012 * s, x + 0.012 * s), bv=0.004, gloss=0.3, sh=0.3, ol=0.5, grad=0)
    cv.over('#2a2a2a', rects([(x - 0.012 * s, base - s * f, x + 0.004 * s, base - s * f + 0.012 * s) for f in (0.2, 0.36, 0.5, 0.66)]) * tr)
    cm = ells([(x + dx * s, base - (0.62 + dy) * s, 0.12 * s, 0.14 * s) for (dx, dy) in ((0, 0.2), (-0.09, 0.08), (0.09, 0.06), (0.0, -0.02))])
    shp(cv, cm, vgrad(lighten(leaf, 0.2), darken(leaf, 0.3), base - s, base - 0.4 * s), bv=0.03 * s, gloss=0.2, sh=0.35, ol=0.55)


@wonder
def hz_tsiolkovsky_house():
    cv = Canvas(81418)
    rng = cv.rng
    cv.fill(vgrad('#0c1640', '#e88a6a', 0.0, 0.66))
    cv.over(vgrad('#3a3a7a', '#f0a07a', 0.30, 0.66), band(0.30, 0.66) * 0.5)
    starfield(cv, 60, 0.8, mask=clip01((0.35 - YN) / 0.2), big=3)
    hor = 0.66
    cv.over('#2a2a30', poly([(XMIN - 0.1, hor), (XMAX + 0.1, hor), (XMAX + 0.1, hor - 0.03), (0.8, hor - 0.05), (0.4, hor - 0.03), (XMIN - 0.1, hor - 0.05)]))
    ground(cv, 0.66, '#5a5a3a', '#2a2a1a', rough=0.2, y1=0.84)
    water(cv, 0.84 if ICON else 0.82, '#5a6a9a', '#141e3a', k=0.35)
    cv.add('#ffd890', ell(0.50, 0.90, 0.06, 0.06, soft=6) * 0.35)
    if ICON:
        birch(cv, 0.12, 0.84, 0.50)
        birch(cv, 0.90, 0.86, 0.46)
        log_house(cv, 0.26, 0.84, 0.52, 0.82, 0.92)
    else:
        for (x, b, s) in ((-0.18, 0.82, 0.55), (-0.06, 0.80, 0.42), (0.04, 0.83, 0.50), (0.94, 0.82, 0.52), (1.08, 0.80, 0.44), (1.20, 0.83, 0.56)):
            birch(cv, x, b, s)
        log_house(cv, 0.26, 0.80, 0.50, 0.80, 0.90)
    return fin(cv, 'gold', 'gold')


@reg
def hz_research_ethics_committee():
    cv = Canvas(81419)
    cv.fill(vgrad('#f4f4f2', '#cfd2d4', 0.0, 0.6))
    win = rect(0.06, 0.08, 0.94, 0.30)
    cv.over(vgrad('#bcd8ee', '#e6f0f6', 0.08, 0.3), win)
    det(cv, rects([(0.30, 0.08, 0.31, 0.30), (0.50, 0.08, 0.51, 0.30), (0.70, 0.08, 0.71, 0.30)]), '#f8f8f6', ol=0.3)
    shp(cv, sub(rect(0.05, 0.07, 0.95, 0.31), win), '#ffffff', bv=0.004, sh=0.3)
    cv.over(vgrad('#c8ccc8', '#9aa09c', 0.58, 1.0), band(0.58, 1.1))
    for k in range(5):
        x = 0.18 + 0.16 * k
        shp(cv, rrect(x - 0.055, 0.30, x + 0.055, 0.58, 0.03), vgrad('#c8dccc', '#7a9a84', 0.3, 0.58), bv=0.02, gloss=0.3, sh=0.45, ol=0.6)
    top = poly([(0.10, 0.52), (0.90, 0.52), (0.98, 0.70), (0.02, 0.70)])
    shp(cv, top, vgrad('#ead8b8', '#c8ae84', 0.52, 0.70), bv=0.01, gloss=0.4, sh=0.5, ol=0.6)
    shp(cv, rect(0.02, 0.70, 0.98, 0.74), '#a88a5e', bv=0.006, gloss=0.3, sh=0.3)
    shp(cv, rects([(0.06, 0.74, 0.09, 0.96), (0.91, 0.74, 0.94, 0.96)]), '#8a7050', bv=0.004, sh=0.4)
    box(cv, 0.34, 0.66, 0.60, 0.08, 0.04, 0.10, '#fbfbf8', vgrad('#f0f0ec', '#c8c8c0', 0.6, 0.68), side='#d8d8d0', bv=0.01, sh=0.5)
    cv.mul(lines([((0.35, 0.615 + 0.012 * k), (0.65, 0.615 + 0.012 * k)) for k in range(5)], mw(0.004, 0.002)), 0.25)
    det(cv, rects([(0.36 + 0.04 * k, 0.495, 0.37 + 0.04 * k, 0.60) for k in range(8)]) * poly([(0.34, 0.60), (0.66, 0.60), (0.70, 0.50), (0.38, 0.50)]), '#8a8e96', gloss=0.6, ol=0)
    sx, sy = 0.54, 0.55
    st = union(ring(sx, sy, 0.055, 0.032, mw(0.012, 0.006)), line([(sx - 0.03, sy), (sx - 0.008, sy + 0.015), (sx + 0.03, sy - 0.018)], mw(0.012, 0.006)))
    cv.over('#1e9a3e', st * 0.9)
    return fin(cv, 'steel')


def portico_house(cv, cx, base, s, col='#f4f2ec'):
    w = 0.62 * s
    shp(cv, rect(cx - w / 2, base - 0.40 * s, cx + w / 2, base), vgrad('#ffffff', '#c8c4bc', base - 0.4 * s, base), bv=0.006, gloss=0.15, sh=0.45, ol=0.6)
    shp(cv, poly([(cx - w / 2 - 0.02 * s, base - 0.395 * s), (cx - w * 0.3, base - 0.52 * s), (cx + w * 0.3, base - 0.52 * s), (cx + w / 2 + 0.02 * s, base - 0.395 * s)]), '#5a6068', bv=0.006, gloss=0.3, sh=0.35, ol=0.6)
    ws = [(cx + f * w - 0.025 * s, base - 0.33 * s + 0.16 * s * j, cx + f * w + 0.025 * s, base - 0.25 * s + 0.16 * s * j) for f in (-0.40, -0.28, 0.28, 0.40) for j in range(2)]
    det(cv, rects(ws), '#3a4458', depth=-1, ol=0.3)
    shp(cv, poly([(cx - 0.19 * s, base - 0.36 * s), (cx, base - 0.47 * s), (cx + 0.19 * s, base - 0.36 * s)]), vgrad('#ffffff', '#d8d4cc', base - 0.47 * s, base - 0.36 * s), bv=0.006, gloss=0.2, sh=0.35, ol=0.6)
    shp(cv, rect(cx - 0.20 * s, base - 0.365 * s, cx + 0.20 * s, base - 0.335 * s), '#f8f6f0', bv=0.004, sh=0.3)
    for f in (-0.16, -0.055, 0.055, 0.16):
        shp(cv, rect(cx + f * s - 0.014 * s, base - 0.335 * s, cx + f * s + 0.014 * s, base - 0.02 * s), hgrad('#ffffff', '#b8b4ac', cx + f * s - 0.014 * s, cx + f * s + 0.014 * s), bv=0.004, gloss=0.3, sh=0.35, ol=0.55, grad=0)
    det(cv, rect(cx - 0.03 * s, base - 0.15 * s, cx + 0.03 * s, base - 0.02 * s), '#3a2a1a', depth=-1, ol=0.4)
    shp(cv, rect(cx - 0.24 * s, base - 0.02 * s, cx + 0.24 * s, base + 0.01 * s), '#d8d4cc', bv=0.003, sh=0.3)


def maple(cv, x, base, s, col='#c8402a'):
    shp(cv, rect(x - 0.02 * s, base - 0.4 * s, x + 0.02 * s, base), '#4a3020', bv=0.004, sh=0.3)
    cm = ells([(x + dx * s, base - (0.62 + dy) * s, 0.2 * s, 0.17 * s) for (dx, dy) in ((0, 0.12), (-0.14, 0.0), (0.14, 0.02), (0.0, -0.06))])
    shp(cv, cm, vgrad(lighten(col, 0.25), darken(col, 0.3), base - s, base - 0.4 * s), bv=0.04 * s, gloss=0.2, sh=0.35, ol=0.55)


@wonder
def hz_hastings_center():
    cv = Canvas(81420)
    rng = cv.rng
    if ICON:
        sky(cv, '#6a9ad0', '#f0e8d8', 0.46, clouds=0.3)
        K.hills(cv, 0.44, '#7a8a9a', 0.04)
        water(cv, 0.50, '#8aa8c0', '#4a6a88', y1=0.62, k=0.3)
        hill = poly(bez((-0.1, 0.60), (0.5, 0.48), (1.1, 0.56), 12) + [(1.1, 1.1), (-0.1, 1.1)])
        shp(cv, hill, vgrad('#8a9a4a', '#4a5a2a', 0.5, 1.0), bv=0.02, gloss=0.1, sh=0.3)
        for (x, b, s, c) in ((0.10, 0.64, 0.28, '#c8402a'), (0.24, 0.62, 0.22, '#e8a030'), (0.92, 0.62, 0.26, '#d8582a')):
            maple(cv, x, b, s, c)
        portico_house(cv, 0.60, 0.62, 0.60)
        open_book(cv, 0.50, 0.76, 0.93, 0.62, cover='#7a1e18', pages='#f8f2e2', thick=0.03, rows=5)
        return fin(cv, 'silver', 'silver')
    # the seminar room: physicians, a judge, philosophers and a young scientist with a model of the helix
    g = grain_v(cv, 0.06, 0.002)
    cv.fill(clip01(vgrad('#6a4426', '#2e1a0c', 0.0, 0.68) * (0.8 + 0.3 * g[..., None])))
    for (x0, x1) in ((-0.22, -0.02), (0.20, 0.40), (0.60, 0.80), (1.02, 1.22)):
        win = rect(x0, 0.08, x1, 0.50)
        cv.over(vgrad('#8ab0d8', '#e8eef0', 0.08, 0.3), win)
        cv.over('#7a8aa0', poly([(x0, 0.34), (x1, 0.31), (x1, 0.50), (x0, 0.50)]) * win)
        cv.over('#9ab0c8', rect(x0, 0.38, x1, 0.42) * win)
        cv.over('#6a8a5a', rect(x0, 0.42, x1, 0.50) * win)
        for k in range(5):
            tx = x0 + (x1 - x0) * (0.1 + 0.2 * k)
            cv.over('#4a3020', rect(tx - 0.003, 0.455, tx + 0.003, 0.50) * win)
            cv.over(['#d8402a', '#e8a030', '#c8582a', '#b8302a', '#e0b040'][k], ells([(tx, 0.44, 0.022, 0.02), (tx - 0.012, 0.455, 0.015, 0.012), (tx + 0.012, 0.455, 0.015, 0.012)]) * win)
        shp(cv, sub(rect(x0 - 0.014, 0.07, x1 + 0.014, 0.51), win), '#f4f2ec', bv=0.004, sh=0.35)
        det(cv, rects([((x0 + x1) / 2 - 0.004, 0.08, (x0 + x1) / 2 + 0.004, 0.50), (x0, 0.28, x1, 0.287)]), '#f4f2ec', ol=0.3)
    for x0 in (0.0, 0.42, 0.82):
        for k in range(3):
            y = 0.14 + 0.13 * k
            shp(cv, rect(x0 + 0.0, y + 0.10, x0 + 0.16, y + 0.11), '#4a2a14', bv=0.002, sh=0.2)
            xx = x0 + 0.005
            while xx < x0 + 0.155:
                bw = 0.012 + 0.008 * rng.random()
                cv.over(['#7a1e18', '#1e3a5a', '#2a4a2a', '#6a5a2a', '#8a6a3a'][int(rng.integers(0, 5))], rect(xx, y + 0.02 + 0.02 * rng.random(), xx + bw, y + 0.10))
                xx += bw + 0.002
    cv.over(vgrad('#5a3a22', '#2a1a0c', 0.68, 1.0), band(0.68, 1.1))
    sitters = [(0.12, '#f4f4f2', 'white', 1), (0.26, '#1a1a1e', 'judge', 1), (0.40, '#7a6248', None, 1), (0.60, '#6a5a44', None, -1), (0.74, '#f4f4f2', 'white', -1), (0.88, '#3a4a6a', 'helix', -1)]
    for (x, c, role, d) in sitters:
        h, (hx, hy), hr = seated(cv, x, 0.78, 0.34, d=d, coat=c, robe=c if role == 'judge' else None, skin='#e0b890', hair=['#3a2a1c', '#8a8a8a', '#6a4a2a'][int(x * 30) % 3], lean=0.25,
                                 hand=(x + d * 0.07, 0.70))
    tbl = poly([(0.06, 0.70), (0.94, 0.70), (1.00, 0.80), (0.00, 0.80)])
    shp(cv, tbl, vgrad('#8a5430', '#5a3016', 0.7, 0.8), bv=0.008, gloss=0.4, sh=0.5, ol=0.6)
    ps = [rp([(x - 0.03, 0.725), (x + 0.03, 0.722), (x + 0.032, 0.75), (x - 0.028, 0.752)], rng.uniform(-10, 10), (x, 0.737)) for x in np.arange(0.12, 0.72, 0.11)]
    shp(cv, polys(ps), '#f6f2e8', bv=0.003, gloss=0.1, sh=0.25, ol=0.45)
    shp(cv, ell(0.80, 0.735, 0.03, 0.008), '#3a3a40', bv=0.003, sh=0.3)
    X.helix(cv, 0.80, 0.69, 0.09, c1='#3a7ae8', c2='#e85a3a', rung='#f4f4f4', ang=0)
    shp(cv, rect(0.0, 0.80, 1.0, 0.83), '#4a2810', bv=0.004, sh=0.3)
    return fin(cv, 'silver', 'silver')


@reg
def hz_settlement_ethics_council():
    cv = Canvas(81421)
    cv.fill(rgrad(0.5, 0.05, 1.0, '#2a4a8a', '#060c22'))
    ribs = [((0.5, -0.05), (0.5 + 1.2 * math.cos(math.radians(a)), -0.05 + 1.2 * math.sin(math.radians(a)))) for a in range(20, 170, 15)]
    cv.over('#8a9ab8', lines(ribs, mw(0.008, 0.004)) * clip01((0.65 - YN) / 0.3) * 0.5)
    cv.over('#8a9ab8', union(*[arc(0.5, -0.05, 0.4 + 0.18 * k, 0.4 + 0.18 * k, 10, 170, mw(0.006, 0.003)) for k in range(3)]) * 0.35)
    wx, wy, wr = 0.5, 0.36, 0.20
    shp(cv, ell(wx, wy, wr + 0.03), hgrad('#e8ecf2', '#6a727e', wx - wr, wx + wr), bv=0.02, gloss=0.6, sh=0.45, ol=0.65)
    win = ell(wx, wy, wr)
    cv.over('#020206', win)
    K.planet(cv, wx + 0.03, wy + 0.04, 0.125, 'mars')
    det(cv, ring(wx, wy, wr + 0.004, wr + 0.004, 0.014), '#9aa2ae', gloss=0.5, ol=0.4)
    cv.add('#ffffff', ell(wx - 0.08, wy - 0.10, 0.05, 0.03, soft=4) * win * 0.3)
    cv.over(vgrad('#2a3450', '#0e1428', 0.60, 1.0), band(0.62, 1.1))
    specs = [(0.24 + 0.087 * k, 0.60, 0.016, ['#c8ccd4', '#8a3a2a', '#3a4a6a', '#d8c8a8'][k % 4], '#d8a87a', '#3a2a1c') for k in range(7)]
    heads_row(cv, specs)
    rt = sub(ell(0.5, 0.72, 0.38, 0.11), ell(0.5, 0.715, 0.24, 0.06))
    shp(cv, ell(0.5, 0.735, 0.38, 0.11), '#4a5260', bv=0.006, sh=0.4, ol=0.6)
    shp(cv, rt, vgrad('#f0f4f8', '#8a929e', 0.62, 0.82), bv=0.016, gloss=0.6, sh=0.2, ol=0.6)
    for x in (0.34, 0.66):
        heads_row(cv, [(x, 0.80, 0.03, '#3a4a6a', '#d8a87a', '#3a2a1c')])
    return fin(cv, 'steel')


@reg
def hz_hall_of_quiet():
    cv = Canvas(81422)
    cv.fill(vgrad('#44464c', '#24252a', 0.0, 0.7))
    win = poly(bez((0.02, 0.36), (0.5, 0.28), (0.98, 0.36), 16) + bez((0.98, 0.14), (0.5, 0.06), (0.02, 0.14), 16))
    cv.over('#020206', win)
    starfield(cv, 220, 1.0, mask=win, big=3)
    shp(cv, sub(poly(bez((0.0, 0.38), (0.5, 0.30), (1.0, 0.38), 16) + bez((1.0, 0.12), (0.5, 0.04), (0.0, 0.12), 16)), win), '#4a4c52', bv=0.006, gloss=0.3, sh=0.3)
    cv.over(vgrad('#34363a', '#141416', 0.66, 1.0), band(0.66, 1.1))
    shaft = poly([(0.43, -0.05), (0.57, -0.05), (0.63, 0.62), (0.37, 0.62)], soft=8)
    cv.add('#ffd890', shaft * 0.34)
    cv.add('#ffe8b0', ell(0.5, 0.66, 0.18, 0.04, soft=8) * 0.5)
    for (x0, x1, y) in ((0.04, 0.30, 0.76), (0.70, 0.96, 0.76), (0.22, 0.78, 0.92)):
        box(cv, x0, x1, y, 0.035, 0.0, 0.0, '#8a8c92', vgrad('#4a4c52', '#24252a', y, y + 0.035), bv=0.006, sh=0.45)
        shp(cv, rects([(x0 + 0.02, y + 0.035, x0 + 0.035, y + 0.07), (x1 - 0.035, y + 0.035, x1 - 0.02, y + 0.07)]), '#2a2b2e', bv=0.003, sh=0.3)
    n = noise(cv.rng, 30, 3)
    tm, fm, sm = box(cv, 0.41, 0.59, 0.56, 0.12, 0.03, 0.04, clip01(full3('#5a5652') * (0.8 + 0.4 * n[..., None])),
                     clip01(vgrad('#2e2c2a', '#141312', 0.56, 0.68) * (0.8 + 0.4 * n[..., None])), side='#1e1d1c', bv=0.01, sh=0.5)
    cv.add('#ffd890', tm * 0.45)
    cv.add('#ffe0a0', clip01(fm - shift(fm, 0, 0.02)) * 0.2)
    return fin(cv, 'steel')


# ==== END OF SCENES ====


# ============================================================== render + contact sheets
SHEET_ICONS = 15
SHEET_SPLASH = 9
HERE = os.path.dirname(os.path.abspath(__file__))


def make_sheets(keys, outdir, mode, tag=''):
    from PIL import Image, ImageDraw
    outs = []
    if mode == 'splash':
        ok = [k for k in keys if os.path.exists(os.path.join(outdir, 'splash', k + '.png'))]
        for si in range(0, len(ok), SHEET_SPLASH):
            chunk = ok[si:si + SHEET_SPLASH]
            cols = 3
            rows = math.ceil(len(chunk) / cols)
            sh = Image.new('RGB', (cols * 488 + 8, rows * 340 + 8), (40, 40, 44))
            d = ImageDraw.Draw(sh)
            for i, k in enumerate(chunk):
                im = Image.open(os.path.join(outdir, 'splash', k + '.png')).convert('RGB').resize((480, 320), Image.LANCZOS)
                x, y = 8 + (i % cols) * 488, 8 + (i // cols) * 340
                sh.paste(im, (x, y))
                d.text((x, y + 322), k[:60], fill=(220, 220, 220))
            p = os.path.join(outdir, 'r8_threads_d%s_splash_%d.png' % (tag, si // SHEET_SPLASH + 1))
            sh.save(p)
            outs.append(p)
        return outs
    ok = [k for k in keys if os.path.exists(os.path.join(outdir, 'big', k + '.png'))]
    cols, cw, chh = 5, 208, 292
    for si in range(0, len(ok), SHEET_ICONS):
        chunk = ok[si:si + SHEET_ICONS]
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
        p = os.path.join(outdir, 'r8_threads_d%s_icon_%d.png' % (tag, si // SHEET_ICONS + 1))
        sh.save(p)
        outs.append(p)
    return outs


if __name__ == '__main__':
    from multiprocessing import Pool
    from sheet import _work
    out = os.path.join(HERE, 'out')
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    pool_keys = list(SPLASH) if MODE == 'splash' else list(ICONS.keys())
    keys = [k for k in args if k in ICONS] or pool_keys
    if MODE == 'splash':
        keys = [k for k in keys if k in SPLASH]
    tag = ''
    for a in sys.argv[1:]:
        if a.startswith('--tag='):
            tag = '_' + a.split('=', 1)[1]
    if '--sheets' not in sys.argv:
        procs = min(2, int(os.environ.get('PAINT_PROCS', '2')))
        with Pool(max(1, min(procs, len(keys)))) as p:
            res = p.map(_work, [('icons_r8_threads_d', k, out) for k in keys], chunksize=1)
        for k, e in res:
            if e:
                print('ERROR in', k, '\n', e)
        print('rendered %d, errors %d' % (sum(1 for k, e in res if not e), sum(1 for k, e in res if e)))
    for p in make_sheets(keys if tag else pool_keys, out, MODE, tag):
        print(p)
    print('DONE')
