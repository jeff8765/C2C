"""Horizons round 5 "Epics", sagas SA (the Library, the Stars, Flight) and SB (the Silk Road, the Map, Healing):
the 18 relics and the 6 crowns (64 px icons only).

Relics (granted by a saga chapter) finish with fin(cv, 'bronze'): one iconic object, glowing, on a backdrop of its age.
Crowns (the "... of Sol" buildings that end each saga) finish with fin(cv, 'gold', 'gold') and share one composition:
deep starry space, the same radiant gold sunburst behind the centre (crown_bg), and the saga's object centred on it.

Render:  PAINT_MODE=icon python build_art.py render <ids>
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X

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


def tf(pts, cx, cy, s, ang=0.0, sx=1.0):
    """Scale (x mirrored by sx), rotate (deg, CCW on screen) and move a list of unit points."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    out = []
    for (x, y) in pts:
        x, y = x * s * sx, y * s
        out.append((cx + x * ca + y * sa, cy - x * sa + y * ca))
    return out


def vmask(y0, y1):
    return np.clip((YN - y0) / (y1 - y0), 0, 1)


def hmask(x0, x1):
    return np.clip((XN - x0) / (x1 - x0), 0, 1)


def dist(cx, cy):
    return np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2)


def halo(cv, cx, cy, r, col, strength=0.8, power=2.0):
    cv.add(col, np.clip(1 - dist(cx, cy) / r, 0, 1) ** power * strength)


def textured(cv, col, scale=8, amt=0.25, octaves=3):
    """A full-canvas colour field with value noise."""
    n = noise(cv.rng, scale, octaves)
    return np.clip(full3(col) * (1 - amt / 2 + amt * n[..., None]), 0, 1)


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


def grow(m, r):
    """Mask grown outward by r (normalised units)."""
    d = ndi.distance_transform_edt(m < 0.5)
    return ndi.gaussian_filter((d <= r * U).astype(np.float32), _P._SOFT)


def thin(cv, m, col, sh=0.2, ol=0.45, ow=0.007, gloss=0.2):
    cv.shape(m, col, bevel=0.004, shadow=sh, outline=ol, ow=ow, gloss=gloss)


def flat(cv, m, col, a=1.0):
    cv.over(col, m * a)


def knob(cv, x, y, r, col, gloss=0.7, sh=0.2):
    cv.shape(ell(x, y, r), col, bevel=r * 0.7, gloss=gloss, shadow=sh, outline=0.45, ow=0.005)


def scribble(rng, x0, y, x1, amp, n=None):
    """A wavy handwriting-like polyline from x0 to x1 around y (no letters)."""
    n = n or max(6, int(abs(x1 - x0) / max(amp, 1e-3) * 1.6))
    return [(x0 + (x1 - x0) * i / float(n), y + amp * math.sin(i * 2.3 + rng.random() * 1.5) * (0.6 + 0.4 * rng.random()))
            for i in range(n + 1)]


# ============================================================== books
def page_map(OT, ST, SB, OB, bulge):
    """(u, v) on a page -> screen point. u: 0 outer edge .. 1 spine, v: 0 top .. 1 bottom; the page bows up by bulge."""
    def M(u, v):
        x = (1 - v) * ((1 - u) * OT[0] + u * ST[0]) + v * ((1 - u) * OB[0] + u * SB[0])
        y = (1 - v) * ((1 - u) * OT[1] + u * ST[1]) + v * ((1 - u) * OB[1] + u * SB[1])
        return (x, y - bulge * math.sin(math.pi * u))
    return M


def page_poly(M, n=18):
    return [M(i / float(n), 0.0) for i in range(n + 1)] + [M(1 - i / float(n), 1.0) for i in range(n + 1)]


def open_book(cv, cx, top, bot, hw, dip=0.03, bulge=0.03, slant=0.0, page='#f1e4c4', cover='#5a2e1a', block=0.028,
              pad=0.018, sh=0.45, page_bevel=0.02, gutter=0.45):
    """Open book seen from the front and a little above: outer page corners at cx -/+ hw (the bottom ones spread by
    slant), top edge at `top`, bottom edge at `bot`, the spine dipping by `dip`.
    Returns (ML, MR, left page mask, right page mask); ML / MR map page (u, v) to the screen."""
    ML = page_map((cx - hw, top), (cx, top + dip), (cx, bot + dip), (cx - hw - slant, bot), bulge)
    MR = page_map((cx + hw, top), (cx, top + dip), (cx, bot + dip), (cx + hw + slant, bot), bulge)
    pl, pr = poly(page_poly(ML)), poly(page_poly(MR))
    pages = union(pl, pr)
    if cover is not None:
        cv.shape(shift(grow(pages, pad), 0.0, block + pad * 0.4), cover, bevel=0.012, gloss=0.3, shadow=sh, outline=0.55)
    if block:
        bm = union(shift(pages, 0.0, block * 0.5), shift(pages, 0.0, block))
        cv.shape(bm, darken(page, 0.18), bevel=0.004, gloss=0.0, shadow=0, outline=0.4, ow=0.005)
        ls = []
        for k in (0.3, 0.55, 0.8):
            ls.append([(x, y + block * k) for (x, y) in [ML(i / 12.0, 1.0) for i in range(13)]])
            ls.append([(x, y + block * k) for (x, y) in [MR(i / 12.0, 1.0) for i in range(13)]])
        cv.mul(lines(ls, 0.003) * bm * (1 - pages), 0.3)
    for pm in (pl, pr):
        cv.shape(pm, page, bevel=page_bevel, depth=0.7, gloss=0.08, shadow=0.12, outline=0.45, ow=0.006)
    if gutter:
        cv.mul(pages * np.clip(1 - np.abs(XN - cx) / (hw * 0.22), 0, 1) ** 1.5, gutter)
    return ML, MR, pl, pr


def page_lines(rng, M, u0, u1, v0, v1, n, amp=0.004, skip=()):
    """Wavy script lines (no letters) on a page between u0..u1, v0..v1."""
    ls = []
    for i in range(n):
        if i in skip:
            continue
        v = v0 + (v1 - v0) * i / max(1, n - 1)
        e = u1 - (0.12 * rng.random() if i % 3 == 2 else 0.0)
        pts = scribble(rng, u0, v, e, amp)
        ls.append([M(u, vv) for (u, vv) in pts])
    return ls


# ============================================================== suns and the shared crown backdrop
def blaze(cv, x, y, r, spikes=8, core='#fffdf2', rim_='#ffc838'):
    """A blazing Sun: wide orange bloom, white-gold glare, star spikes and a bright disc."""
    d = dist(x, y)
    cv.add('#ff9a20', np.clip(1 - d / (r * 3.4), 0, 1) ** 2.2 * 0.85)
    cv.add('#ffe6a0', np.clip(1 - d / (r * 1.9), 0, 1) ** 1.6 * 0.9)
    if spikes:
        ang = np.arctan2(YN - y, XN - x)
        sp = (0.5 + 0.5 * np.cos(ang * spikes)) ** 10 * np.clip(1 - d / (r * 2.8), 0, 1) ** 1.4
        cv.add('#fff4c8', sp * 0.85)
    cv.over(rgrad(x - r * 0.25, y - r * 0.25, r * 1.25, core, rim_), ell(x, y, r, soft=1.2))
    cv.add('#ffffff', ell(x - r * 0.12, y - r * 0.12, r * 0.6, soft=3.0) * 0.6)


CX, CY = 0.53, 0.52      # centre of every crown's sunburst


def crown_bg(cv, tint='#0c1640', power=1.0, nstars=70):
    """Shared backdrop of the six crowns: deep starry space and one radiant gold sunburst behind the centre."""
    cv.fill(rgrad(CX, CY, 0.95, tint, '#020308'))
    K.stars(cv, nstars)
    d = dist(CX, CY)
    ang = np.arctan2(YN - CY, XN - CX)
    long_ = (0.5 + 0.5 * np.cos(ang * 8 + 0.2)) ** 12
    short = (0.5 + 0.5 * np.cos(ang * 8 + 0.2 + math.pi)) ** 16
    cv.add('#ffc94a', (long_ * np.clip(1 - d / 0.78, 0, 1) ** 1.2 * 0.6 + short * np.clip(1 - d / 0.5, 0, 1) ** 1.4 * 0.42) * power)
    cv.add('#ffd27a', np.clip(1 - d / 0.48, 0, 1) ** 2.0 * 0.75 * power)
    cv.add('#fff6dc', np.clip(1 - d / 0.24, 0, 1) ** 2.0 * 0.5 * power)


# ============================================================== CROWN 1. The Library of Sol (saga of the Library)
SPINES = ['#b8342a', '#e8b84a', '#2f5fa8', '#f2e2b4', '#3a8a5a', '#8a4a9a', '#d8782c', '#c84a5a']


def shelf_half(cv, cx, cy, rx, ry, h, part, rng, n=30):
    """Half of a drum-shaped ring of book shelves around (cx, cy): part 'back' (inner wall) or 'front'."""
    ct = cy - h / 2
    dx = (XN - cx) / rx
    s = np.sqrt(np.clip(1 - dx * dx, 0, 1))
    sg = -1.0 if part == 'back' else 1.0
    ytop = ct + sg * ry * s
    f = (YN - ytop) / h
    m = (np.clip((1 - np.abs(dx)) * rx * U / 1.2, 0, 1) * np.clip(f * h * U / 1.2 + 0.5, 0, 1)
         * np.clip((1 - f) * h * U / 1.2 + 0.5, 0, 1)).astype(np.float32)
    t = np.arccos(np.clip(dx, -1, 1)) / math.pi * n
    k = np.clip(np.floor(t).astype(int), 0, n)
    row = (f > 0.5).astype(int)
    tbl = rng.integers(0, len(SPINES), size=(2, n + 1))
    pal = np.array([C(c) for c in SPINES])
    col = pal[tbl[row, k]]
    frac = t - np.floor(t)
    col = col * (1 - 0.55 * (frac < 0.16)[..., None])
    board = ((f < 0.12) | (np.abs(f - 0.5) < 0.07) | (f > 0.88)).astype(np.float32)
    col = col * (1 - board[..., None]) + C('#f0c860') * board[..., None]
    shade = (0.7 + 0.45 * s) if part == 'back' else (0.55 + 0.35 * s)
    col = np.clip(col * shade[..., None], 0, 1)
    cv.glow(m, '#ffcf6a', 0.035, 0.55 if part == 'back' else 0.3)
    cv.shape(m, col, bevel=0.006, depth=0.8, gloss=0.25, shadow=0.3 if part == 'front' else 0, outline=0.55, ow=0.006, grad=0)
    a0, a1 = (180, 360) if part == 'back' else (0, 180)
    thin(cv, union(arc(cx, ct, rx, ry, a0, a1, 0.011), arc(cx, ct + h, rx, ry, a0, a1, 0.011)), '#ffe08a', sh=0, ol=0.4, gloss=0.6)
    return m


def hz_library_of_sol():
    cv = Canvas(50501)
    crown_bg(cv)
    K.planet(cv, 0.81, 0.2, 0.062, 'earth')
    K.planet(cv, 0.69, 0.13, 0.027, 'moon')
    sx, sy = CX, 0.46
    rx, ry, h = 0.35, 0.1, 0.095
    cv.add('#fff0c0', blur(poly([(0.3, 0.8), (0.76, 0.8), (0.84, 0.5), (0.22, 0.5)]), 0.035) * 0.3)
    shelf_half(cv, sx, sy, rx, ry, h, 'back', cv.rng)
    blaze(cv, sx, sy, 0.085)
    shelf_half(cv, sx, sy, rx, ry, h, 'front', cv.rng)
    # leaves of light lifting from the book into the ring
    for (x, y, a, s) in ((0.405, 0.655, 24, 0.03), (0.535, 0.64, -6, 0.032), (0.66, 0.66, -26, 0.03)):
        pg = poly(tf([(-1, -0.72), (1, -0.72), (1, 0.72), (-1, 0.72)], x, y, s, a))
        cv.glow(pg, '#fff2c0', 0.02, 0.7)
        cv.shape(pg, '#fff8e0', bevel=0.006, gloss=0.3, shadow=0, outline=0.3, ow=0.004)
    ML, MR, pl, pr = open_book(cv, sx, 0.7, 0.84, 0.3, dip=0.025, bulge=0.025, slant=0.025, page='#fff3cc', cover='#c08a28',
                               block=0.018, pad=0.014, gutter=0.25)
    pages = union(pl, pr)
    cv.add('#fff8e0', pages * 0.35)
    ls = page_lines(cv.rng, ML, 0.12, 0.85, 0.2, 0.8, 4, 0.004) + page_lines(cv.rng, MR, 0.12, 0.85, 0.2, 0.8, 4, 0.004)
    cv.over('#c8902a', lines(ls, 0.007) * pages * 0.55)
    cv.glow(pages, '#ffe8a0', 0.03, 0.5)
    sparkles(cv, 14, 0.25, 0.55, 0.82, 0.72, '#fff6d0', 0.003, 0.007, a=0.9, glow=0.4)
    return fin(cv, 'gold', 'gold')


ICONS['hz_library_of_sol'] = hz_library_of_sol


# ============================================================== CROWN 2. The Eye of Sol (saga of the Stars)
def hz_eye_of_sol():
    cv = Canvas(50502)
    crown_bg(cv, tint='#0a0e22')
    cx, cy, R = CX, CY + 0.02, 0.29
    ey = cy - R
    angs = [-54 + 36 * i for i in range(9)]
    mp = [(cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a))) for a in angs]
    cv.add('#fff0c0', lines([[p, (cx, ey)] for p in mp], 0.006, soft=1.5) * 0.22)
    blaze(cv, cx, cy, 0.1)
    inner = R - 0.05
    st = []
    for i in range(24):
        a0, a1, a2 = (math.radians(i * 15 + d) for d in (0, 7.5, 15))
        st.append([(cx + R * math.cos(a0), cy + R * math.sin(a0)), (cx + inner * math.cos(a1), cy + inner * math.sin(a1)),
                   (cx + R * math.cos(a2), cy + R * math.sin(a2))])
    truss = union(ring(cx, cy, R, R, 0.028), ring(cx, cy, inner, inner, 0.009), lines(st, 0.006))
    cv.shape(truss, '#e9b949', bevel=0.008, gloss=0.6, shadow=0.35, outline=0.55, ow=0.007)
    for (a, (x, y)) in zip(angs, mp):
        cv.shape(regpoly(x, y, 0.068, 6, math.radians(a)), '#f2c85a', bevel=0.012, gloss=0.7, shadow=0.4, outline=0.6, ow=0.007)
        fx, fy = x + (cx - x) * 0.12, y + (cy - y) * 0.12
        cv.shape(regpoly(x, y, 0.05, 6, math.radians(a)), rgrad(fx, fy, 0.08, '#fffbe8', '#3a5a8a'), bevel=0.01, depth=-0.8,
                 gloss=0.4, shadow=0, outline=0.4, ow=0.005, grad=0)
        cv.add('#ffffff', ell(x + (cx - x) * 0.1, y + (cy - y) * 0.1, 0.013, soft=2.0) * 0.8)
    # the eye-shaped lens at the top of the ring
    rr, d0 = 0.1219, 0.0619
    eye = inter(ell(cx, ey + d0, rr), ell(cx, ey - d0, rr))
    halo(cv, cx, ey, 0.2, '#fff4c8', 0.8)
    cv.glow(eye, '#fff0b0', 0.05, 1.0)
    cv.shape(grow(eye, 0.016), '#f6cf62', bevel=0.012, gloss=0.8, shadow=0.45, outline=0.7, ow=0.008)
    cv.shape(eye, rgrad(cx - 0.03, ey - 0.02, 0.13, '#ffffff', '#ffe2a0'), bevel=0.014, gloss=0.5, shadow=0, outline=0.5, ow=0.006, grad=0)
    cv.shape(ell(cx, ey, 0.046) * eye, rgrad(cx - 0.012, ey - 0.015, 0.06, '#a8f4ff', '#1a4ea8'), bevel=0.012, gloss=0.5, shadow=0,
             outline=0.55, ow=0.006, grad=0)
    cv.shape(ell(cx, ey, 0.021), '#081020', bevel=0.004, shadow=0, outline=0, gloss=0.3)
    gx, gy = cx - 0.016, ey - 0.016
    cv.add('#ffffff', ell(gx, gy, 0.008, soft=1.2))
    cv.add('#ffffff', blur(lines([[(gx - 0.09, gy), (gx + 0.09, gy)], [(gx, gy - 0.07), (gx, gy + 0.07)]], 0.004), 0.003) * 0.7)
    return fin(cv, 'gold', 'gold')


ICONS['hz_eye_of_sol'] = hz_eye_of_sol


# ============================================================== CROWN 3. The Wings of Sol (saga of Flight)
def feather_pts(x, y, L, w, ang):
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    pts = [(0, -w * 0.3), (L * 0.2, -w * 0.5), (L * 0.7, -w * 0.48), (L, 0.0), (L * 0.7, w * 0.48), (L * 0.2, w * 0.5), (0, w * 0.3)]
    return [(x + px * ca - py * sa, y + px * sa + py * ca) for (px, py) in pts]


def angel_wing(cv, mcx, S, Cc, Wr, sx, prim, sec, ncov, pal, covL=0.12, covW=0.06, edge_w=0.03):
    """A wing whose leading edge runs from shoulder S over Cc to wrist Wr (right-hand coordinates), primaries `prim` and
    secondaries `sec` hanging from it as (t along the edge, angle, length, width), then ncov coverts; mirrored about
    x = mcx when sx < 0. pal: colour pairs 'prim', 'sec', 'cov', optional 'tip' (feather tips), 'edge', 'rach', 'gloss'.
    Returns (P, mx): edge point at t and the mirroring of a point list."""
    edge = bez(S, Cc, Wr, 20)

    def P(t):
        i = t * 20
        i0 = int(min(19, math.floor(i)))
        f = i - i0
        return (edge[i0][0] * (1 - f) + edge[i0 + 1][0] * f, edge[i0][1] * (1 - f) + edge[i0 + 1][1] * f)

    def mx(pts):
        return [(2 * mcx - x, y) if sx < 0 else (x, y) for (x, y) in pts]

    def F(t, ang, L, w, col, tipc):
        x, y = P(t)
        a = math.radians(ang)
        ca, sa = math.cos(a), math.sin(a)
        m = poly(mx(feather_pts(x, y, L, w, ang)))
        cv.shape(m, col, bevel=0.012, gloss=pal.get('gloss', 0.25), shadow=0.3, outline=0.55, ow=0.006)
        if tipc:
            tip = [(L * 0.64, -w * 0.49), (L * 0.7, -w * 0.48), (L, 0.0), (L * 0.7, w * 0.48), (L * 0.64, w * 0.49)]
            cv.over(tipc, poly(mx([(x + px * ca - py * sa, y + px * sa + py * ca) for (px, py) in tip])) * m * 0.95)
        cv.add(pal.get('rach', '#fff4c0'), line(mx([(x, y), (x + ca * L * 0.8, y + sa * L * 0.8)]), 0.004) * m * 0.45)

    for i, (t, ang, L, w) in enumerate(prim):
        F(t, ang, L, w, pal['prim'][i % 2], pal.get('tip'))
    for i, (t, ang, L, w) in enumerate(sec):
        F(t, ang, L, w, pal['sec'][i % 2], pal.get('stip', pal.get('tip')))
    for i in range(ncov):
        F(0.08 + 0.875 / max(1, ncov - 1) * i, 84 + 2 * i, covL, covW, pal['cov'][i % 2], None)
    cv.shape(poly(mx(page_poly_edge(edge, edge_w))), pal['edge'], bevel=0.01, gloss=0.7, shadow=0.25, outline=0.5, ow=0.006)
    return P, mx


def gold_wing(cv, sx):
    """One great golden wing on the right of the centre (sx = 1) or mirrored to the left (sx = -1)."""
    prim = [(1.0, 80, 0.36, 0.078), (0.9, 85, 0.35, 0.078), (0.8, 90, 0.34, 0.075), (0.7, 94, 0.325, 0.072), (0.6, 97, 0.31, 0.07)]
    sec = [(0.5, 99, 0.29, 0.068), (0.4, 101, 0.27, 0.066), (0.3, 103, 0.25, 0.064), (0.2, 105, 0.23, 0.062), (0.1, 108, 0.2, 0.06)]
    pal = dict(prim=('#e6aa3a', '#d99a2e'), sec=('#f2c458', '#ecb848'), cov=('#fbe08c', '#f8d878'), edge='#ffe49a', gloss=0.5)
    angel_wing(cv, CX, (CX + 0.05, CY + 0.02), (CX + 0.13, CY - 0.22), (CX + 0.28, CY - 0.17), sx, prim, sec, 8, pal)


def page_poly_edge(pts, w):
    """Outline points of a band of width w along pts (for wing arms)."""
    L, R_ = [], []
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        a, b = pts[min(i + 1, n - 1)], pts[max(i - 1, 0)]
        dx, dy = a[0] - b[0], a[1] - b[1]
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        ww = w * (0.6 + 0.4 * i / float(n - 1)) / 2
        L.append((x + nx * ww, y + ny * ww)); R_.append((x - nx * ww, y - ny * ww))
    return L + R_[::-1]


def hz_wings_of_sol():
    cv = Canvas(50503)
    crown_bg(cv, tint='#0e1a52')
    orbits = ((0.4, 0.085), (0.27, 0.06))
    for (rx, ry) in orbits:
        m = arc(CX, CY, rx, ry, 180, 360, 0.007)
        cv.glow(m, '#ffe8a0', 0.01, 0.5)
        cv.add('#fff6d8', m * 0.8)
    gold_wing(cv, -1)
    gold_wing(cv, 1)
    blaze(cv, CX, CY, 0.072)
    for (rx, ry) in orbits:
        m = arc(CX, CY, rx, ry, 0, 180, 0.008)
        cv.glow(m, '#ffe8a0', 0.012, 0.6)
        cv.add('#fff6d8', m * 0.95)
    for (a, (rx, ry), r, body) in ((55, orbits[0], 0.03, 'earth'), (125, orbits[1], 0.022, 'mars'), (195, orbits[0], 0.03, 'jupiter')):
        x, y = CX + rx * math.cos(math.radians(a)), CY + ry * math.sin(math.radians(a))
        cv.glow(ell(x, y, r), '#fff2c0', 0.015, 0.5)
        K.planet(cv, x, y, r, body)
    return fin(cv, 'gold', 'gold')


ICONS['hz_wings_of_sol'] = hz_wings_of_sol


# ============================================================== CROWN 4. The Caravanserai of Sol (saga of the Silk Road)
def face_arch(o, ev, s0, hw, zs, zb, n=10):
    """Arch opening on a vertical wall face: o = screen point of the face's top corner at s = 0, ev = screen vector along
    the face for s = 0..1; s0 centre, hw half-width (in s), zs spring and zb foot (screen y offsets below the top)."""
    k = hw * math.hypot(*ev)
    pts = []
    for i in range(n + 1):
        th = math.pi + math.pi * i / n
        s = s0 + hw * math.cos(th)
        pts.append((o[0] + ev[0] * s, o[1] + ev[1] * s + zs + k * math.sin(th)))
    pts += [(o[0] + ev[0] * (s0 + hw), o[1] + ev[1] * (s0 + hw) + zb), (o[0] + ev[0] * (s0 - hw), o[1] + ev[1] * (s0 - hw) + zb)]
    return pts


def tower_iso(cv, x, ytop, ybase, r, col, cap):
    body = union(rect(x - r, ytop, x + r, ybase), ell(x, ybase, r, r * 0.5))
    cv.shape(body, col, bevel=r * 0.7, depth=1.3, gloss=0.3, shadow=0.3, outline=0.55, ow=0.006)
    cv.shape(ell(x, ytop, r * 1.15, r * 0.55), cap, bevel=0.006, gloss=0.5, shadow=0, outline=0.5, ow=0.005)
    cv.shape(ell(x, ytop - 0.012, r * 0.42), '#ffd860', bevel=0.005, gloss=0.8, shadow=0, outline=0.4, ow=0.004)


def cargo_ship(cv, x, y, s, ang):
    cv.glow(poly(tf([(-0.8, -0.12), (-0.5, -0.14), (-0.5, 0.14), (-0.8, 0.12)], x, y, s, ang)), '#9fe8ff', 0.012, 1.0)
    cv.shape(poly(tf([(-0.5, -0.22), (0.3, -0.22), (0.5, 0.0), (0.3, 0.22), (-0.5, 0.22)], x, y, s, ang)), '#dfe5ec', bevel=0.008,
             gloss=0.6, shadow=0.3, outline=0.6, ow=0.006)
    cv.shape(poly(tf([(-0.42, -0.17), (0.12, -0.17), (0.12, 0.17), (-0.42, 0.17)], x, y, s, ang)), '#c8782c', bevel=0.004, shadow=0,
             outline=0.4, ow=0.004)
    px, py = tf([(0.4, 0.0)], x, y, s, ang)[0]
    cv.add('#ffe9a0', ell(px, py, 0.007, soft=1.0))


def hz_caravanserai_of_sol():
    cv = Canvas(50504)
    crown_bg(cv, tint='#0a1438')
    K.limb(cv, 'earth', y=0.8, r=0.95)
    cx, cy, a, b, H = CX, 0.43, 0.15, 0.075, 0.13

    def P(u, v, z=0.0):
        return (cx + (u - v) * a, cy + (u + v) * b + z)

    lit, mid, dark, top_c = '#efdcb0', '#c9ad7c', '#8e7652', '#fbedc8'
    tower_iso(cv, *P(-1, -1, -0.045), cy - 2 * b + 0.02, 0.03, mid, top_c)      # far corner, mostly hidden
    fl = poly([P(-1, 1), P(1, 1), P(1, 1, H), P(-1, 1, H)])
    fr = poly([P(1, 1), P(1, -1), P(1, -1, H), P(1, 1, H)])
    cv.shape(fl, vgrad(lit, mid, cy, cy + 2 * b + H), bevel=0.008, gloss=0.2, shadow=0.45, outline=0.6, ow=0.007, grad=0)
    cv.shape(fr, vgrad(mid, dark, cy, cy + 2 * b + H), bevel=0.008, gloss=0.1, shadow=0.45, outline=0.6, ow=0.007, grad=0)
    # frieze under the parapet
    cv.mul(union(poly([P(-1, 1, 0.025), P(1, 1, 0.025), P(1, 1, 0.04), P(-1, 1, 0.04)]),
                 poly([P(1, 1, 0.025), P(1, -1, 0.025), P(1, -1, 0.04), P(1, 1, 0.04)])), 0.35)
    # arched niches on both faces, glowing faintly gold within
    nl = polys([face_arch(P(-1, 1), (2 * a, 2 * b), s, 0.075, 0.55 * H, 0.9 * H) for s in (0.15, 0.38, 0.62, 0.85)])
    nr = polys([face_arch(P(1, 1), (2 * a, -2 * b), s, 0.06, 0.55 * H, 0.9 * H) for s in (0.12, 0.88)])
    for m in (nl, nr):
        cv.shape(m, '#3a2414', bevel=0.004, depth=-1.0, gloss=0, shadow=0, outline=0.4, ow=0.004)
        cv.add('#ffb440', m * vmask(cy - 0.05, cy + 2 * b + H) * 0.45)
    gate = poly(face_arch(P(1, 1), (2 * a, -2 * b), 0.5, 0.17, 0.45 * H, 1.0 * H, 14))
    cv.glow(gate, '#ffd060', 0.03, 0.8)
    cv.shape(gate, rgrad(*P(1, 0, 0.75 * H), 0.09, '#fff6c8', '#e09a2a'), bevel=0.006, depth=-1.0, gloss=0.2, shadow=0, outline=0.6,
             ow=0.006, grad=0)
    cv.shape(sub(grow(gate, 0.01), gate) * (1 - band(P(1, 0, H)[1] - 0.002, 2)), '#f6d27a', bevel=0.004, gloss=0.6, shadow=0, outline=0.45, ow=0.004)
    # wall tops around the open courtyard, the courtyard floor glowing gold
    q = 0.72
    outer = poly([P(-1, -1), P(1, -1), P(1, 1), P(-1, 1)])
    opening = poly([P(-q, -q), P(q, -q), P(q, q), P(-q, q)])
    cv.shape(sub(outer, opening), top_c, bevel=0.006, gloss=0.3, shadow=0, outline=0.55, ow=0.006)
    cv.flat(opening, '#7a5a30')
    floor = poly([P(-q, -q, 0.6 * H), P(q, -q, 0.6 * H), P(q, q, 0.6 * H), P(-q, q, 0.6 * H)]) * opening
    cv.over(rgrad(cx, cy + 0.6 * H, 0.16, '#fffbe0', '#e8a634'), floor)
    cv.add('#ffcf60', opening * 0.25)
    cv.glow(opening, '#ffd870', 0.04, 0.7)
    cv.shape(ell(cx, cy + 0.6 * H - 0.004, 0.028, 0.014), '#fff4c8', bevel=0.006, gloss=0.6, shadow=0.2, outline=0.4, ow=0.004)
    for (u, v) in ((-1, 1), (1, -1), (1, 1)):
        x, y = P(u, v)
        tower_iso(cv, x, y - 0.035, y + H, 0.032, lit if (u, v) == (-1, 1) else mid, top_c)
    for (x, y, s) in ((0.757, 0.655, 0.07), (0.81, 0.72, 0.062), (0.855, 0.785, 0.055)):
        cargo_ship(cv, x, y, s, 139)
    return fin(cv, 'gold', 'gold')


ICONS['hz_caravanserai_of_sol'] = hz_caravanserai_of_sol


# ============================================================== CROWN 5. The Great Atlas of Sol (saga of the Map)
def hz_great_atlas_of_sol():
    cv = Canvas(50505)
    crown_bg(cv, tint='#0a1a4a')
    sx, sy = CX, 0.645
    orbs = [(0.13, 0.085), (0.2, 0.135), (0.275, 0.19), (0.355, 0.25)]
    cv.add('#cfe8ff', blur(poly([(0.2, 0.68), (0.86, 0.68), (0.92, 0.3), (0.14, 0.3)]), 0.05) * 0.16)
    for (rx, ry) in orbs:
        m = arc(sx, sy, rx, ry, 180, 360, 0.0065)
        cv.glow(m, '#bfe0ff', 0.01, 0.5)
        cv.add('#eaf4ff', m * 0.75)
    bodies = ((0, 235, 0.019, 'mercury'), (1, 320, 0.027, 'venus'), (2, 238, 0.036, 'earth'), (2, 302, 0.028, 'mars'),
              (3, 262, 0.052, 'jupiter'), (3, 324, 0.032, 'saturn'), (3, 198, 0.026, 'neptune'))
    for (i, ang, r, body) in bodies:
        rx, ry = orbs[i]
        x, y = sx + rx * math.cos(math.radians(ang)), sy + ry * math.sin(math.radians(ang))
        cv.glow(ell(x, y, r), '#dff0ff', 0.015, 0.45)
        K.planet(cv, x, y, r, body)
        if body == 'earth':
            K.planet(cv, x + 0.042, y - 0.022, 0.01, 'moon')
    ML, MR, pl, pr = open_book(cv, sx, 0.61, 0.85, 0.35, dip=0.035, bulge=0.04, slant=0.02, page='#e6f2ff', cover='#c8962c',
                               block=0.022, pad=0.016, gutter=0.25)
    pages = union(pl, pr)
    cv.add('#ffffff', pages * 0.25)
    grid = []
    for M in (ML, MR):
        for u in (0.12, 0.3, 0.48, 0.66, 0.84):
            grid.append([M(u, v / 10.0) for v in range(1, 10)])
        for v in (0.2, 0.4, 0.6, 0.8):
            grid.append([M(u / 12.0, v) for u in range(1, 12)])
    cv.over('#2a76d0', lines(grid, 0.0075) * pages * 0.7)
    land = []
    for M, blobs in ((ML, ((0.35, 0.35, 0.12), (0.55, 0.65, 0.1))), (MR, ((0.45, 0.3, 0.14), (0.3, 0.62, 0.09), (0.7, 0.7, 0.07)))):
        for (u, v, r) in blobs:
            land.append([M(u + r * math.cos(t) * (0.8 + 0.3 * math.sin(3 * t)), v + r * 1.6 * math.sin(t)) for t in np.linspace(0, 6.28, 14)])
    cv.over('#7ab0d8', polys(land) * pages * 0.45)
    cv.glow(pages, '#cfe8ff', 0.035, 0.5)
    blaze(cv, sx, sy, 0.05)
    return fin(cv, 'gold', 'gold')


ICONS['hz_great_atlas_of_sol'] = hz_great_atlas_of_sol


# ============================================================== CROWN 6. The Asclepieion of Sol (saga of Healing)
def hz_asclepieion_of_sol():
    cv = Canvas(50506)
    crown_bg(cv, tint='#0a1a3c')
    cx, cy = CX, CY
    rx, ry, w, tilt = 0.34, 0.27, 0.07, -12
    for a in (45, 135, 225, 315):
        e = (cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)))
        cv.shape(rot(line([(cx, cy), e], 0.014), tilt, cx, cy), '#9aa8b4', bevel=0.004, shadow=0.2, outline=0.5, ow=0.005)
    knob(cv, cx, cy, 0.04, '#d8e2ea')
    tor = rot(sub(ell(cx, cy, rx + w / 2, ry + w / 2), ell(cx, cy, rx - w / 2, ry - w / 2)), tilt, cx, cy)
    cv.glow(tor, '#bff8d0', 0.04, 0.55)
    cv.shape(tor, '#e2eaf0', bevel=w * 0.45, depth=1.5, gloss=0.6, shadow=0.35, outline=0.6, ow=0.007)
    win = rot(ring(cx, cy, rx, ry, 0.012), tilt, cx, cy) * tor
    cv.glow(win, '#a8ffc8', 0.012, 0.8)
    cv.over('#d8ffe4', win * 0.9)
    # the rod of Asclepius: the serpent's far coils, the staff, the near coils
    A, turns, y0, y1 = 0.072, 2.25, 0.84, 0.25
    N = 120
    path = []
    for i in range(N + 1):
        t = i / float(N)
        th = 2 * math.pi * turns * t
        path.append((cx + A * math.sin(th), y0 + (y1 - y0) * t, math.cos(th), 0.012 + 0.026 * min(1.0, t / 0.85)))

    def coils(front):
        runs, cur = [], []
        for p in path:
            if (p[2] > 0) == front:
                cur.append(p)
            elif cur:
                runs.append(cur); cur = []
        if cur:
            runs.append(cur)
        for r_ in runs:
            if len(r_) < 2:
                continue
            m = ribbon([(p[0], p[1]) for p in r_], r_[0][3], r_[-1][3])
            cv.shape(m, '#2f9a4e' if front else '#1f6a36', bevel=0.012, gloss=0.5, shadow=0.3 if front else 0.1, outline=0.6, ow=0.006)
            if front:
                cv.add('#c8ffb0', ribbon([(p[0] - 0.006, p[1] - 0.004) for p in r_], r_[0][3] * 0.25, r_[-1][3] * 0.25) * m * 0.45)

    coils(False)
    staff = rrect(cx - 0.021, 0.14, cx + 0.021, 0.9, 0.012)
    cv.glow(staff, '#fff4d0', 0.03, 0.6)
    cv.shape(staff, hgrad('#fff4d8', '#c8a050', cx - 0.021, cx + 0.021), bevel=0.014, gloss=0.6, shadow=0.35, outline=0.6, ow=0.007, grad=0)
    knob(cv, cx, 0.14, 0.03, '#f2c850')
    coils(True)
    hx, hy = cx + A + 0.024, y1 - 0.014
    head = rot(ell(hx, hy, 0.034, 0.022), 18, hx, hy)
    cv.shape(head, '#3aa85a', bevel=0.012, gloss=0.6, shadow=0.3, outline=0.6, ow=0.006)
    cv.shape(ell(hx + 0.006, hy - 0.007, 0.007), '#101810', bevel=0, shadow=0, outline=0)
    cv.add('#ffffff', ell(hx + 0.004, hy - 0.009, 0.0025, soft=1.0))
    return fin(cv, 'gold', 'gold')


ICONS['hz_asclepieion_of_sol'] = hz_asclepieion_of_sol


# ============================================================== RELIC. The Flood Tablet (Library)
def wedges(rng, x0, x1, y, s):
    """One row of cuneiform-like wedges (decorative only) between x0 and x1 at height y."""
    ps, ls = [], []
    x = x0 + rng.random() * s * 0.4
    while x < x1 - s:
        k = rng.random()
        if k < 0.6:      # horizontal wedge: head + tail to the right
            ps.append([(x, y - s * 0.45), (x, y + s * 0.45), (x + s * 0.6, y)])
            ls.append([(x + s * 0.4, y), (x + s * (1.1 + 0.5 * rng.random()), y)])
            x += s * (1.9 + 0.5 * rng.random())
        elif k < 0.85:   # vertical wedge
            ps.append([(x - s * 0.4, y - s * 0.55), (x + s * 0.4, y - s * 0.55), (x, y - s * 0.05)])
            ls.append([(x, y - s * 0.2), (x, y + s * 0.55)])
            x += s * 1.2
        else:            # corner wedge
            ps.append([(x + s * 0.6, y - s * 0.5), (x, y), (x + s * 0.6, y + s * 0.5), (x + s * 0.3, y)])
            x += s * 1.2
    return ps, ls


def hz_flood_tablet():
    cv = Canvas(50511)
    cv.fill(rgrad(0.42, 0.42, 0.78, '#6a3e1c', '#100805'))
    cv.img = np.clip(cv.img * (0.88 + 0.24 * noise(cv.rng, 6, 3)[..., None]), 0, 1)
    halo(cv, 0.5, 0.45, 0.44, '#ffb860', 0.4)
    cv.shape(rect(0.17, 0.78, 0.83, 0.93), textured(cv, '#6e5e4c', 12, 0.3), bevel=0.016, gloss=0.2, shadow=0.5)
    cv.shape(rect(0.13, 0.735, 0.87, 0.795), textured(cv, '#9a8670', 14, 0.25), bevel=0.012, gloss=0.3, shadow=0.3)
    tab = rrect(0.29, 0.12, 0.71, 0.75, 0.055)
    cv.glow(tab, '#ffb050', 0.05, 0.55)
    clay = rgrad(0.38, 0.28, 0.62, '#e2ac70', '#7a4624')
    clay = np.clip(clay * (0.88 + 0.24 * noise(cv.rng, 18, 3)[..., None]), 0, 1)
    cv.shape(tab, clay, bevel=0.06, depth=1.2, gloss=0.15, shadow=0.55, outline=0.6, ow=0.008, grad=0)
    # carved band of waves along the top, a ruled line beneath it
    wav = []
    for y in (0.185, 0.235):
        wav.append([(0.33 + i * 0.34 / 40, y + 0.011 * math.sin(i * 0.34 / 40 * 42)) for i in range(41)])
    wav.append([(0.32, 0.275), (0.68, 0.275)])
    wm = lines(wav, 0.011) * tab
    cv.mul(wm, 0.55)
    cv.add('#ffe0b0', shift(wm, 0.003, 0.004) * (1 - wm) * tab * 0.3)
    ps, ls = [], []
    for i in range(7):
        a, b = wedges(cv.rng, 0.33, 0.68, 0.325 + i * 0.058, 0.024)
        ps += a; ls += b
    wd = union(polys(ps), lines(ls, 0.0065)) * tab
    cv.mul(wd, 0.6)
    cv.add('#ffd8a8', shift(wd, 0.0025, 0.003) * (1 - wd) * tab * 0.3)
    # the crack across the top right corner
    crack = [(0.585, 0.11), (0.61, 0.16), (0.635, 0.18), (0.655, 0.235), (0.685, 0.255), (0.725, 0.31)]
    corner = poly(crack + [(0.75, 0.1)]) * tab
    cv.mul(corner, 0.12)
    cm = line(crack, 0.009) * tab
    cv.mul(cm, 0.75)
    cv.add('#ffcf98', shift(line(crack, 0.004), 0.004, 0.003) * (1 - cm) * tab * 0.4)
    # warm lamplight from the left
    cv.add('#ffc070', tab * hmask(0.47, 0.29) * 0.3)
    lamp = union(ell(0.2, 0.712, 0.058, 0.026), poly([(0.15, 0.7), (0.105, 0.69), (0.11, 0.705), (0.16, 0.72)]))
    cv.shape(lamp, '#a8683a', bevel=0.014, gloss=0.3, shadow=0.4, outline=0.55, ow=0.006)
    cv.shape(ell(0.205, 0.698, 0.022, 0.008), '#3a1e10', bevel=0, shadow=0, outline=0.3, ow=0.004)
    halo(cv, 0.11, 0.64, 0.22, '#ffb040', 0.6)
    K.flame(cv, 0.108, 0.69, 0.075)
    return fin(cv, 'bronze')


ICONS['hz_flood_tablet'] = hz_flood_tablet


# ============================================================== RELIC. The Book of al-Jabr (Library)
def astrolabe(cv, x, y, r, ang=28):
    cv.shape(ring(x, y - r * 1.2, r * 0.22, r * 0.22, r * 0.09), '#d8ac4c', bevel=0.004, gloss=0.6, shadow=0.3, outline=0.5, ow=0.005)
    cv.shape(poly([(x - r * 0.3, y - r * 0.9), (x, y - r * 1.12), (x + r * 0.3, y - r * 0.9), (x, y - r * 0.8)]), '#d8ac4c', bevel=0.006,
             gloss=0.5, shadow=0.3, outline=0.5, ow=0.005)
    cv.shape(ell(x, y, r), '#cf9e42', bevel=r * 0.18, depth=1.3, gloss=0.6, shadow=0.45, outline=0.6, ow=0.007)
    cv.shape(ell(x, y, r * 0.78), '#a8782c', bevel=r * 0.08, depth=-0.8, gloss=0.2, shadow=0, outline=0.45, ow=0.005)
    cv.mul(union(ring(x, y, r * 0.55, r * 0.55, 0.004), ring(x, y + r * 0.12, r * 0.4, r * 0.38, 0.004)), 0.35)
    rete = union(ring(x, y - r * 0.08, r * 0.5, r * 0.5, r * 0.07),
                 lines([[(x, y), (x + r * 0.62 * math.cos(math.radians(a)), y + r * 0.62 * math.sin(math.radians(a)))]
                        for a in (200, 250, 300, 340, 30, 120)], r * 0.06))
    cv.shape(rete, '#f2cc66', bevel=0.004, gloss=0.7, shadow=0.25, outline=0.45, ow=0.005)
    rule = rot(rect(x - r * 0.92, y - r * 0.05, x + r * 0.92, y + r * 0.05), ang, x, y)
    cv.shape(rule, '#e2b452', bevel=0.004, gloss=0.6, shadow=0.3, outline=0.5, ow=0.005)
    knob(cv, x, y, r * 0.1, '#f6d880')


def hz_book_of_aljabr():
    cv = Canvas(50512)
    cv.fill(hgrad('#5a3a1e', '#0b1626', 0.0, 0.95))
    cv.img = np.clip(cv.img * (0.9 + 0.2 * noise(cv.rng, 7, 3)[..., None]), 0, 1)
    # a pointed lattice window on the left lets in the warm light
    win = union(rect(0.04, 0.2, 0.2, 0.62), ell(0.12, 0.2, 0.08, 0.1) * band(-1, 0.2))
    cv.over(rgrad(0.1, 0.3, 0.3, '#fff0c0', '#e09a40'), win)
    lat = []
    for i in range(-6, 8):
        lat.append([(0.0 + i * 0.05, 0.05), (0.3 + i * 0.05, 0.7)])
        lat.append([(0.3 + i * 0.05, 0.05), (0.0 + i * 0.05, 0.7)])
    cv.over('#5a3418', lines(lat, 0.008) * win)
    halo(cv, 0.12, 0.38, 0.75, '#ffc070', 0.35)
    # the folding X-shaped lectern
    b1 = poly([(0.2, 0.93), (0.31, 0.93), (0.76, 0.5), (0.65, 0.5)])
    b2 = poly([(0.8, 0.93), (0.69, 0.93), (0.24, 0.5), (0.35, 0.5)])
    wood = textured(cv, '#7a4626', 10, 0.3)
    cv.shape(b2, wood * 0.8, bevel=0.012, gloss=0.25, shadow=0.45, outline=0.6, ow=0.007)
    cv.shape(b1, wood, bevel=0.012, gloss=0.3, shadow=0.45, outline=0.6, ow=0.007)
    cv.shape(union(regpoly(0.33, 0.84, 0.022, 4), regpoly(0.67, 0.84, 0.022, 4)), '#1e100a', bevel=0, shadow=0, outline=0.3, ow=0.004)
    knob(cv, 0.5, 0.715, 0.022, '#e2b452')
    ML, MR, pl, pr = open_book(cv, 0.5, 0.17, 0.6, 0.36, dip=0.03, bulge=0.035, slant=0.03, page='#f2e4c2', cover='#6a2a18', block=0.025)
    pages = union(pl, pr)
    ink = '#2a1a10'
    cv.over(ink, lines(page_lines(cv.rng, ML, 0.1, 0.86, 0.1, 0.9, 8, 0.0055), 0.0075) * pl * 0.85)
    cv.over(ink, lines(page_lines(cv.rng, MR, 0.12, 0.86, 0.08, 0.16, 2, 0.005) + page_lines(cv.rng, MR, 0.12, 0.86, 0.86, 0.94, 2, 0.005),
                       0.0075) * pr * 0.85)
    # the geometric figure: a square built on a line, divided into a square, a small square and two rectangles
    sq = [[MR(0.22, 0.28), MR(0.8, 0.28), MR(0.8, 0.74), MR(0.22, 0.74), MR(0.22, 0.28)],
          [MR(0.62, 0.28), MR(0.62, 0.74)], [MR(0.22, 0.6), MR(0.8, 0.6)], [MR(0.1, 0.78), MR(0.92, 0.78)]]
    cv.over('#b8402a', poly([MR(0.62, 0.6), MR(0.8, 0.6), MR(0.8, 0.74), MR(0.62, 0.74)]) * 0.55)
    cv.over(ink, lines(sq, 0.01) * pr)
    cv.add('#ffd8a0', pages * hmask(0.62, 0.14) * 0.22)
    astrolabe(cv, 0.79, 0.775, 0.105)
    return fin(cv, 'bronze')


ICONS['hz_book_of_aljabr'] = hz_book_of_aljabr


# ============================================================== RELIC. The First Electronic Book (Library)
def hz_first_ebook():
    cv = Canvas(50513)
    cv.fill(vgrad('#1c1c28', '#08080c', 0.0, 1.0))
    cone = poly([(0.36, -0.05), (0.66, -0.05), (0.92, 0.99), (0.12, 0.99)], soft=14.0)
    cv.add('#fff0c8', cone * 0.15)
    halo(cv, 0.5, 0.42, 0.45, '#fff0c8', 0.2)
    ped = rect(0.3, 0.73, 0.7, 1.0)
    cv.shape(ped, hgrad('#e0dcd2', '#5e5a52', 0.3, 0.7), bevel=0.015, gloss=0.2, shadow=0.4, grad=0)
    cv.shape(rect(0.25, 0.7, 0.75, 0.755), '#ece8de', bevel=0.01, gloss=0.3, shadow=0.35)
    # fan-folded printer paper spilling from the slot and down the side of the pedestal
    zz = [(0.72, 0.43), (0.85, 0.47), (0.77, 0.56), (0.88, 0.64), (0.78, 0.73), (0.89, 0.81), (0.79, 0.89), (0.88, 0.97)]
    for i in range(len(zz) - 1):
        seg = ribbon([zz[i], zz[i + 1]], 0.06, 0.06, soft=0.6)
        cv.shape(seg, '#f4f2e8' if i % 2 else '#c8c6bc', bevel=0.004, gloss=0.2, shadow=0.3, outline=0.5, ow=0.005)
        cv.over('#9ad8a0', ribbon([zz[i], zz[i + 1]], 0.022, 0.022, soft=0.6) * seg * 0.35)
    body = rrect(0.26, 0.19, 0.74, 0.62, 0.04)
    cv.shape(body, vgrad('#e8dcb8', '#b8a882', 0.19, 0.62), bevel=0.02, gloss=0.35, shadow=0.5, outline=0.6, ow=0.008, grad=0)
    cv.shape(rect(0.735, 0.4, 0.75, 0.47), '#2a2620', bevel=0, shadow=0, outline=0.3, ow=0.004)
    cv.shape(rrect(0.3, 0.23, 0.7, 0.54, 0.05), '#3a3228', bevel=0.012, depth=-1.0, gloss=0.2, shadow=0, outline=0.5, ow=0.006)
    scr = rrect(0.33, 0.255, 0.67, 0.515, 0.065)
    cv.glow(scr, '#5aff8a', 0.06, 0.55)
    cv.shape(scr, rgrad(0.47, 0.36, 0.26, '#6af090', '#0c3a1c'), bevel=0.03, depth=1.4, gloss=0.5, shadow=0, outline=0.6, ow=0.006, grad=0)
    bars = []
    for i, ln in enumerate((0.26, 0.2, 0.24, 0.12, 0.22, 0.16)):
        y = 0.29 + i * 0.035
        bars.append([(0.37, y), (0.37 + ln, y)])
    cv.add('#c8ffd0', lines(bars, 0.012, caps=False) * scr * 0.55)
    cv.add('#e8ffe8', rect(0.53, 0.457, 0.555, 0.477) * 0.9)
    kb = poly([(0.23, 0.6), (0.77, 0.6), (0.8, 0.705), (0.2, 0.705)])
    cv.shape(kb, '#d8caa4', bevel=0.012, gloss=0.3, shadow=0.45, outline=0.6, ow=0.007)
    keys = []
    for r_ in range(3):
        y = 0.62 + r_ * 0.026
        sp = 0.5 + r_ * 0.02
        for k in range(12):
            x = 0.5 - sp * 0.5 + (k + 0.5) * sp / 12
            keys.append((x - 0.012, y, x + 0.012, y + 0.016))
    cv.shape(rects(keys) * kb, '#8a7e64', bevel=0.003, gloss=0.3, shadow=0, outline=0.35, ow=0.003)
    return fin(cv, 'bronze')


ICONS['hz_first_ebook'] = hz_first_ebook


# ============================================================== RELIC. The Catalogue of Hipparchus (Stars)
def armillary(cv, x, y, R, br='#c88a3a'):
    """Bronze armillary sphere: tilted rings split into back and front halves around a small globe."""
    rings_ = [(R * 0.98, R * 0.32, 20, 0.017), (R * 0.98, R * 0.36, -28, 0.017), (R * 0.36, R * 0.98, 0, 0.014)]
    hor = (R * 1.14, R * 0.3, 0, 0.022)
    for (rx, ry, a, w) in [hor] + rings_:
        cv.shape(rot(ring(x, y, rx, ry, w) * band(-1, y), a, x, y), darken(br, 0.35), bevel=0.004, gloss=0.2, shadow=0, outline=0.5, ow=0.005)
    knob(cv, x, y, R * 0.16, '#5a7aa8', gloss=0.5)
    cv.shape(rect(x - 0.006, y - R * 1.05, x + 0.006, y + R * 1.05), darken(br, 0.2), bevel=0.003, shadow=0, outline=0.4, ow=0.004)
    cv.shape(ring(x, y, R, R, 0.024), br, bevel=0.008, gloss=0.6, shadow=0.3, outline=0.6, ow=0.007)
    for (rx, ry, a, w) in rings_ + [hor]:
        cv.shape(rot(ring(x, y, rx, ry, w) * band(y, 2), a, x, y), lighten(br, 0.12), bevel=0.005, gloss=0.6, shadow=0.25, outline=0.55, ow=0.006)
    knob(cv, x, y - R - 0.012, 0.014, '#f0c060')


def hz_hipparchus_catalogue():
    cv = Canvas(50521)
    cv.fill(vgrad('#040820', '#1c2e64', 0.0, 0.62))
    nn = noise(cv.rng, 3, 4)
    cv.add('#9ab0e8', np.clip((nn - 0.4) * 1.6, 0, 1) * np.clip(1 - np.abs((YN - 0.28) + (XN - 0.5) * 0.5) / 0.16, 0, 1) * 0.22)
    K.stars(cv, 110)
    sparkles(cv, 6, 0.1, 0.08, 0.9, 0.5, '#ffffff', 0.004, 0.007, a=0.9, glow=0.5)
    halo(cv, 0.5, 0.36, 0.4, '#c8a060', 0.25)
    # stone table
    cv.shape(band(0.6, 0.83), textured(cv, '#8a8478', 14, 0.25) * vgrad('#ffffff', '#b0b0b0', 0.6, 0.83), bevel=0.01, gloss=0.2, shadow=0.4)
    cv.shape(band(0.82, 1.1), textured(cv, '#4e4a44', 10, 0.3), bevel=0.01, gloss=0.1, shadow=0)
    cv.shape(rect(0.465, 0.53, 0.535, 0.66), '#9a6a2c', bevel=0.01, gloss=0.4, shadow=0.3, outline=0.55, ow=0.006)
    cv.shape(ell(0.5, 0.665, 0.09, 0.022), '#b07a34', bevel=0.008, gloss=0.4, shadow=0.35, outline=0.55, ow=0.006)
    armillary(cv, 0.5, 0.33, 0.215)
    # the scroll, unrolled from a roll on the right, the free end curling on the left
    sheet = poly([(0.13, 0.635), (0.71, 0.635), (0.72, 0.8), (0.1, 0.8)])
    cv.glow(sheet, '#ffe0a0', 0.04, 0.45)
    cv.shape(sheet, vgrad('#f6e8c2', '#d8c08c', 0.63, 0.8), bevel=0.01, gloss=0.1, shadow=0.45, outline=0.55, ow=0.006, grad=0)
    dots, dl = [], []
    for c in range(4):
        for r_ in range(4):
            x = 0.17 + c * 0.13 + r_ * -0.006
            y = 0.665 + r_ * 0.035
            dots.append((x, y, 0.0075, 0.0065))
            dl.append([(x + 0.018, y), (x + 0.018 + 0.05 * (0.5 + 0.5 * cv.rng.random()), y)])
    cv.over('#3a2a1c', union(ells(dots), lines(dl, 0.006)) * sheet * 0.85)
    cv.shape(union(rect(0.095, 0.625, 0.135, 0.8), ell(0.115, 0.8, 0.02, 0.012)), '#e8d4a0', bevel=0.012, gloss=0.3, shadow=0.3, outline=0.55, ow=0.006)
    roll = union(rect(0.7, 0.6, 0.79, 0.82), ell(0.745, 0.6, 0.045, 0.02))
    cv.shape(roll, hgrad('#fff0cc', '#b89a64', 0.7, 0.79), bevel=0.02, depth=1.3, gloss=0.4, shadow=0.45, outline=0.6, ow=0.007, grad=0)
    cv.shape(ell(0.745, 0.82, 0.045, 0.022), '#d8c08c', bevel=0.006, gloss=0.2, shadow=0, outline=0.5, ow=0.005)
    cv.shape(ell(0.745, 0.82, 0.016, 0.009), '#6a4a24', bevel=0, shadow=0, outline=0.3, ow=0.004)
    return fin(cv, 'bronze')


ICONS['hz_hipparchus_catalogue'] = hz_hipparchus_catalogue


# ============================================================== RELIC. The Starry Messenger (Stars)
def velvet(cv, col='#7a0e18'):
    n = noise(cv.rng, 3, 3)
    folds = 0.5 + 0.5 * np.sin(XN * 17 + YN * 5 + n * 4.5)
    cv.fill(np.clip(C(col) * (0.5 + 0.65 * folds[..., None] ** 1.5), 0, 1))
    cv.img = np.clip(cv.img * (0.92 + 0.16 * noise(cv.rng, 40, 2)[..., None]), 0, 1)


def hz_starry_messenger():
    cv = Canvas(50522)
    velvet(cv)
    halo(cv, 0.5, 0.38, 0.5, '#ffb070', 0.3)
    ML, MR, pl, pr = open_book(cv, 0.5, 0.13, 0.6, 0.37, dip=0.02, bulge=0.02, slant=0.02, page='#f0e2bc', cover='#5a3218', block=0.014, pad=0.016)
    ink = '#3a2412'
    # left page: the Moon drawn in sepia wash, lit on the right, craters along the shadow line
    mx, my = ML(0.48, 0.42)
    mr = 0.105
    moon = ell(mx, my, mr)
    cv.over('#7a5a3a', moon * hmask(mx + 0.02, mx - 0.03) * 0.85)
    cv.over('#e8d4a8', moon * hmask(mx - 0.03, mx + 0.03) * 0.6)
    cv.over(ink, ring(mx, my, mr, mr, 0.007))
    cr = [(mx + 0.008, my - 0.05, 0.013), (mx - 0.004, my + 0.012, 0.018), (mx + 0.03, my + 0.05, 0.012), (mx + 0.05, my - 0.02, 0.009)]
    cv.over(ink, union(*[ring(x, y, r, r, 0.004) for (x, y, r) in cr]) * 0.8)
    cv.over(ink, lines(page_lines(cv.rng, ML, 0.14, 0.86, 0.8, 0.9, 2, 0.004), 0.0065) * pl * 0.8)
    # right page: three nights of Jupiter and its four little stars
    rows = ((0.24, (-0.11, -0.06, 0.05, 0.1)), (0.5, (-0.08, 0.04, 0.07, 0.12)), (0.76, (-0.12, -0.04, 0.06)))
    for (v, ms) in rows:
        jx, jy = MR(0.5, v)
        cv.over(ink, ring(jx, jy, 0.019, 0.019, 0.007))
        cv.over(ink, ells([(jx + d, jy, 0.0075, 0.0075) for d in ms]))
    cv.over(ink, lines(page_lines(cv.rng, MR, 0.14, 0.86, 0.06, 0.1, 1, 0.004) + page_lines(cv.rng, MR, 0.14, 0.86, 0.92, 0.95, 1, 0.004),
                       0.0065) * pr * 0.8)
    # the slender brass and leather telescope
    a, b = (0.11, 0.875), (0.9, 0.715)
    tube = ribbon([a, b], 0.04, 0.062)
    cv.shape(tube, '#7a3018', bevel=0.016, depth=1.3, gloss=0.35, shadow=0.5, outline=0.6, ow=0.007)
    cv.add('#ffd0a0', ribbon([(a[0], a[1] - 0.008), (b[0], b[1] - 0.012)], 0.008, 0.012) * tube * 0.3)
    for t, w in ((0.0, 0.05), (0.42, 0.058), (0.97, 0.074)):
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        cv.shape(rot(rect(x - 0.016, y - w / 2, x + 0.016, y + w / 2), 11.5, x, y), '#e0b04a', bevel=0.008, gloss=0.7, shadow=0.2, outline=0.55, ow=0.006)
    cv.shape(rot(rect(0.05, 0.875 - 0.016, 0.1, 0.875 + 0.016), 11.5, 0.1, 0.875), '#d4a444', bevel=0.006, gloss=0.6, shadow=0.3, outline=0.55, ow=0.006)
    return fin(cv, 'bronze')


ICONS['hz_starry_messenger'] = hz_starry_messenger


# ============================================================== RELIC. The Andromeda Plate (Stars)
def hz_andromeda_plate():
    cv = Canvas(50523)
    cv.fill(rgrad(0.5, 0.45, 0.85, '#2a3444', '#05070a'))
    box = poly([(0.1, 0.13), (0.9, 0.13), (0.93, 0.79), (0.07, 0.79)])
    cv.shape(rect(0.07, 0.78, 0.93, 0.9), '#3a3028', bevel=0.012, gloss=0.3, shadow=0.5, outline=0.6, ow=0.007)
    cv.glow(box, '#e8f2ff', 0.07, 0.75)
    cv.shape(box, rgrad(0.5, 0.45, 0.62, '#ffffff', '#9ab8d8'), bevel=0.01, gloss=0.2, shadow=0.3, outline=0.6, ow=0.007, grad=0)
    px, py, hs, ang = 0.5, 0.455, 0.27, 6
    plate = rot(rect(px - hs, py - hs, px + hs, py + hs), ang, px, py)
    cv.shape(plate, '#5a6068', bevel=0.008, gloss=0.5, shadow=0.45, outline=0.8, ow=0.007)
    inner = rot(rect(px - hs + 0.024, py - hs + 0.024, px + hs - 0.024, py + hs - 0.024), ang, px, py)
    cv.over(rgrad(0.45, 0.4, 0.4, '#f6f6f0', '#c4c8c0'), inner)
    # the negative: a dark spiral galaxy and dark stars on the clear glass
    gx, gy = 0.47, 0.47
    arms = []
    for k in (0, math.pi):
        pts = []
        for i in range(40):
            t = i / 39.0
            r = 0.025 + 0.23 * t
            th = k + t * 3.4
            lx, ly = r * math.cos(th), r * math.sin(th) * 0.4
            a = math.radians(35)
            pts.append((gx + lx * math.cos(a) + ly * math.sin(a), gy - lx * math.sin(a) + ly * math.cos(a)))
        arms.append(pts)
    disc = rot(ell(gx, gy, 0.23, 0.085, soft=6.0), 35, gx, gy)
    cv.mul(disc * inner, 0.45)
    cv.mul(blur(lines(arms, 0.034), 0.01) * inner, 0.7)
    cv.mul(rot(ell(gx, gy, 0.065, 0.035, soft=3.0), 35, gx, gy), 0.9)
    st = []
    for _ in range(30):
        x, y = px + (cv.rng.random() - 0.5) * 0.48, py + (cv.rng.random() - 0.5) * 0.48
        r = 0.0035 + 0.005 * cv.rng.random() ** 2
        st.append((x, y, r, r))
    cv.mul(ells(st) * inner, 0.85)
    sx_, sy_ = 0.635, 0.335
    cv.mul(ell(sx_, sy_, 0.007), 0.9)
    loop = [(sx_ + 0.044 * math.cos(t) + 0.005 * math.sin(3 * t), sy_ + 0.04 * math.sin(t)) for t in np.linspace(0.3, 6.9, 30)]
    cv.over('#0a0a0a', line(loop, 0.011) * 0.95)
    cv.add('#ffffff', rot(rect(px - 0.3, py - 0.2, px + 0.3, py - 0.16), -30, px, py) * plate * 0.25)
    # brass magnifying eyepiece lying on the lightbox
    a, b = (0.66, 0.835), (0.86, 0.755)
    tube = ribbon([a, b], 0.072, 0.064)
    cv.shape(tube, '#c89a46', bevel=0.018, depth=1.3, gloss=0.6, shadow=0.5, outline=0.6, ow=0.007)
    kn = []
    for t in (0.12, 0.2, 0.28):
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        kn.append([(x - 0.012, y - 0.032), (x + 0.012, y + 0.032)])
    cv.mul(lines(kn, 0.006) * tube, 0.4)
    cv.shape(rot(ell(b[0], b[1], 0.016, 0.032), 22, b[0], b[1]), '#2a3a4a', bevel=0.008, gloss=0.9, shadow=0, outline=0.6, ow=0.006)
    return fin(cv, 'bronze')


ICONS['hz_andromeda_plate'] = hz_andromeda_plate


# ============================================================== RELIC. The Wings of Ibn Firnas (Flight)
def firnas_wing(cv, sx, patch=False):
    """A raised wing of brown, white-tipped flight feathers under a band of white coverts, on a light wooden spar and rib
    (sx = 1 right of the bracket, -1 left); the right one carries a neat stitched patch."""
    prim = [(1.0, 78, 0.32, 0.072), (0.9, 84, 0.31, 0.072), (0.8, 89, 0.3, 0.07), (0.7, 93, 0.285, 0.068), (0.6, 96, 0.27, 0.066)]
    sec = [(0.5, 99, 0.25, 0.064), (0.4, 102, 0.23, 0.062), (0.3, 105, 0.21, 0.06), (0.2, 108, 0.18, 0.058), (0.1, 111, 0.15, 0.056)]
    pal = dict(prim=('#7a5232', '#664428'), sec=('#86603c', '#74502e'), cov=('#f2eadc', '#e2d6c0'), tip='#f2eadc', stip=None,
               edge='#dcb47c', rach='#ffffff', gloss=0.25)
    P, mx = angel_wing(cv, 0.5, (0.545, 0.52), (0.62, 0.22), (0.8, 0.25), sx, prim, sec, 8, pal, covL=0.1, covW=0.056, edge_w=0.028)
    cv.shape(line(mx([P(0.12), (0.82, 0.44)]), 0.011), '#d2a872', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.55, ow=0.005)
    if patch:
        x, y = 0.68, 0.45
        pm = poly(tf([(-1, -1), (1, -1), (1, 1), (-1, 1)], x, y, 0.036, -8))
        cv.shape(pm, '#d4bc8c', bevel=0.008, gloss=0.2, shadow=0.35, outline=0.6, ow=0.006)
        st = tf([(-0.82, -0.82), (0.82, -0.82), (0.82, 0.82), (-0.82, 0.82), (-0.82, -0.82)], x, y, 0.036, -8)
        dash = []
        for j in range(4):
            p, q = st[j], st[j + 1]
            for k in range(3):
                u0, u1 = k / 3.0 + 0.06, k / 3.0 + 0.24
                dash.append([(p[0] + (q[0] - p[0]) * u0, p[1] + (q[1] - p[1]) * u0), (p[0] + (q[0] - p[0]) * u1, p[1] + (q[1] - p[1]) * u1)])
        cv.over('#3a2010', lines(dash, 0.005) * 0.9)
    cv.over('#5a3418', lines([mx([(P(t)[0] - 0.008, P(t)[1] - 0.006), (P(t)[0] + 0.008, P(t)[1] + 0.008)]) for t in (0.3, 0.55, 0.8)], 0.008) * 0.8)


def hz_wings_of_ibn_firnas():
    cv = Canvas(50531)
    cv.fill(textured(cv, '#c8ae88', 10, 0.2) * vgrad('#ffffff', '#9a9a9a', 0.0, 1.0))
    ax, ay, Ro, Ri = 0.5, 0.42, 0.43, 0.31
    opening = union(ell(ax, ay, Ri), rect(ax - Ri * 0.866, ay + Ri * 0.4, ax + Ri * 0.866, 1.1))
    cv.over(rgrad(0.5, 0.4, 0.46, '#ffe8a0', '#b8501c'), opening)
    cv.glow(opening, '#ffc860', 0.05, 0.5)
    n = 15
    for i in range(n):
        a0 = math.radians(150 + 240.0 * i / n)
        a1 = math.radians(150 + 240.0 * (i + 1) / n)
        arc_o = [(ax + Ro * math.cos(a0 + (a1 - a0) * k / 6.0), ay + Ro * math.sin(a0 + (a1 - a0) * k / 6.0)) for k in range(7)]
        arc_i = [(ax + Ri * math.cos(a1 - (a1 - a0) * k / 6.0), ay + Ri * math.sin(a1 - (a1 - a0) * k / 6.0)) for k in range(7)]
        m = poly(arc_o + arc_i)
        cv.shape(m, '#b4382a' if i % 2 else '#f2e4c6', bevel=0.012, gloss=0.25, shadow=0.3, outline=0.5, ow=0.006)
    cv.shape(union(rect(0.04, 0.0, 0.07, 1.0), rect(0.93, 0.0, 0.96, 1.0)), '#a8865a', bevel=0.006, gloss=0.2, shadow=0.2, outline=0.45, ow=0.005)
    firnas_wing(cv, -1)
    firnas_wing(cv, 1, patch=True)
    br = poly([(0.4, 0.56), (0.6, 0.56), (0.575, 0.63), (0.55, 0.69), (0.53, 0.79), (0.47, 0.79), (0.45, 0.69), (0.425, 0.63)])
    cv.shape(br, '#6a4022', bevel=0.012, gloss=0.35, shadow=0.45, outline=0.6, ow=0.007)
    cv.mul(lines([[(0.425, 0.625), (0.575, 0.625)], [(0.45, 0.685), (0.55, 0.685)]], 0.006) * br, 0.45)
    knob(cv, 0.5, 0.56, 0.028, '#e2b452')
    return fin(cv, 'bronze')


ICONS['hz_wings_of_ibn_firnas'] = hz_wings_of_ibn_firnas


# ============================================================== RELIC. The Codex on the Flight of Birds (Flight)
def wood_table(cv, col='#7a4a26', seams=(0.3, 0.62, 0.92)):
    nz = noise(cv.rng, 3, 3)
    g = np.sin(YN * 70 + nz * 8) * 0.5 + 0.5
    cv.fill(np.clip(C(col) * (0.72 + 0.38 * g[..., None]), 0, 1))
    cv.mul(lines([[(XMIN - 0.1, y), (XMAX + 0.1, y)] for y in seams], 0.007, caps=False), 0.5)


def hz_codex_on_flight():
    cv = Canvas(50532)
    wood_table(cv)
    halo(cv, 0.45, 0.42, 0.62, '#ffd090', 0.35)
    ML, MR, pl, pr = open_book(cv, 0.47, 0.13, 0.64, 0.34, dip=0.012, bulge=0.012, slant=0.015, page='#ecdcb2', cover='#4a2c18',
                               block=0.012, pad=0.014, sh=0.5, gutter=0.3)
    sep = '#6a3a1a'
    # left page: study of a bird's wing
    wx, wy = ML(0.45, 0.3)
    edge = bez((wx - 0.12, wy + 0.06), (wx - 0.02, wy - 0.07), (wx + 0.13, wy - 0.02), 14)
    ls = [edge]
    for i in range(7):
        p = edge[2 + i * 2]
        a = math.radians(110 - i * 8)
        ls.append([p, (p[0] + math.cos(a) * 0.035, p[1] + math.sin(a) * (0.1 + i * 0.012))])
    ls.append([(wx - 0.11, wy + 0.08), (wx - 0.03, wy + 0.15), (wx + 0.06, wy + 0.17), (wx + 0.13, wy + 0.13)])
    cv.over(sep, lines(ls, 0.0085) * pl * 0.9)
    # right page: the winged machine, ribs fanning to a scalloped edge
    mx, my = MR(0.5, 0.34)
    ribs, scal = [], []
    for sgn in (-1, 1):
        prev = None
        for k in range(5):
            a = math.radians(-90 + sgn * (25 + k * 22))
            e = (mx + math.cos(a) * 0.12 * (1.0 if k < 4 else 0.8), my + math.sin(a) * 0.1 + 0.03)
            ribs.append([(mx, my + 0.02), e])
            if prev:
                scal.append(bez(prev, ((prev[0] + e[0]) / 2, (prev[1] + e[1]) / 2 - 0.02), e, 6))
            prev = e
    scal.append(bez((mx - 0.12 * math.cos(math.radians(65)), my - 0.06), (mx, my - 0.13), (mx + 0.12 * math.cos(math.radians(65)), my - 0.06), 10))
    cv.over(sep, lines(ribs + scal, 0.0085) * pr * 0.9)
    cv.over(sep, rect(mx - 0.012, my + 0.02, mx + 0.012, my + 0.07) * 0.8)
    script = page_lines(cv.rng, ML, 0.12, 0.88, 0.72, 0.9, 3, 0.004) + page_lines(cv.rng, MR, 0.12, 0.88, 0.72, 0.9, 3, 0.004)
    cv.over(sep, lines(script, 0.006) * union(pl, pr) * 0.8)
    # a single grey feather on the table
    fp = bez((0.09, 0.88), (0.28, 0.8), (0.5, 0.785), 20)
    Lf, Rf = [], []
    n = len(fp)
    for i, (x, y) in enumerate(fp):
        a, b = fp[min(i + 1, n - 1)], fp[max(i - 1, 0)]
        dx, dy = a[0] - b[0], a[1] - b[1]
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        t = i / float(n - 1)
        w = 0.0 if t < 0.2 else 0.05 * math.sin(math.pi * min(1.0, (t - 0.2) / 0.8) ** 0.65)
        Lf.append((x + nx * w * 0.75, y + ny * w * 0.75)); Rf.append((x - nx * w * 1.1, y - ny * w * 1.1))
    vane = poly(Lf + Rf[::-1])
    vane = sub(vane, polys([[Rf[11], fp[12], Rf[13]], [Lf[14], fp[15], Lf[16]]]))
    cv.shape(vane, '#8e96a0', bevel=0.012, gloss=0.3, shadow=0.45, outline=0.6, ow=0.006)
    cv.mul(lines([[fp[i], Rf[min(i + 2, n - 1)]] for i in range(5, n - 2)] + [[fp[i], Lf[min(i + 2, n - 1)]] for i in range(5, n - 2)], 0.003) * vane, 0.3)
    cv.shape(line(fp[:18], 0.007), '#eef0f2', bevel=0.002, gloss=0.4, shadow=0.2, outline=0.4, ow=0.004)
    # the quill pen, its nib dark with ink
    qa, qb = (0.6, 0.9), (0.9, 0.58)
    qv = ribbon(bez((0.7, 0.8), (0.79, 0.7), qb, 10), 0.03, 0.05)
    cv.shape(line([qa, qb], 0.012), '#f2ead8', bevel=0.004, gloss=0.4, shadow=0.45, outline=0.55, ow=0.005)
    cv.shape(qv, '#f4eee0', bevel=0.01, gloss=0.3, shadow=0.35, outline=0.55, ow=0.006)
    cv.shape(poly([(0.585, 0.915), (0.6, 0.875), (0.625, 0.885)]), '#1a120c', bevel=0.003, shadow=0, outline=0.3, ow=0.004)
    return fin(cv, 'bronze')


ICONS['hz_codex_on_flight'] = hz_codex_on_flight


# ============================================================== RELIC. The Flyer's Wing Cloth (Flight)
def hz_flyer_wing_cloth():
    cv = Canvas(50533)
    cv.fill(rgrad(0.45, 0.4, 0.9, '#1e161a', '#040304'))
    K.stars(cv, 30)
    halo(cv, 0.8, 0.74, 0.7, '#ff6030', 0.6)
    K.planet(cv, 0.8, 0.74, 0.3, 'mars')
    outer, inner = rect(0.17, 0.12, 0.71, 0.8), rect(0.205, 0.155, 0.675, 0.765)
    cv.mul(blur(shift(outer, 0.015, 0.02), 0.02), 0.6)
    cv.over(vgrad('#1e2638', '#0e121c', 0.16, 0.76), inner)
    cv.glow(sub(outer, inner), '#ffcc60', 0.03, 0.35)
    cv.shape(sub(outer, inner), agrad('#ffe48a', '#a8741c', 55), bevel=0.012, depth=1.3, gloss=0.6, shadow=0, outline=0.6, ow=0.006, grad=0)
    # the scrap of muslin, frayed, with a faint weave
    rng = cv.rng
    pts = []
    for (x0, y0, x1, y1) in ((0.31, 0.42, 0.57, 0.42), (0.57, 0.42, 0.57, 0.7), (0.57, 0.7, 0.31, 0.7), (0.31, 0.7, 0.31, 0.42)):
        for i in range(8):
            t = i / 8.0
            pts.append((x0 + (x1 - x0) * t + (rng.random() - 0.5) * 0.012, y0 + (y1 - y0) * t + (rng.random() - 0.5) * 0.012))
    cloth = poly(pts)
    cv.mul(blur(shift(cloth, 0.008, 0.012), 0.01), 0.6)
    cv.shape(cloth, rgrad(0.41, 0.5, 0.3, '#f4ead2', '#c8b48c'), bevel=0.008, gloss=0.1, shadow=0, outline=0.45, ow=0.005, grad=0)
    weave = lines([[(0.29, 0.4 + k * 0.012), (0.59, 0.4 + k * 0.012)] for k in range(27)]
                  + [[(0.29 + k * 0.012, 0.4), (0.29 + k * 0.012, 0.72)] for k in range(26)], 0.0025, caps=False)
    cv.mul(weave * cloth, 0.12)
    # the first aeroplane, etched into the glass above
    bx, by = 0.43, 0.29
    wings = lines([[(bx - 0.12, by - 0.052), (bx + 0.035, by - 0.052)], [(bx - 0.11, by + 0.026), (bx + 0.035, by + 0.026)]], 0.018)
    struts = lines([[(bx - 0.13, by - 0.004), (bx + 0.17, by - 0.012)], [(bx - 0.09, by - 0.052), (bx - 0.085, by + 0.026)],
                    [(bx + 0.0, by - 0.052), (bx + 0.005, by + 0.026)], [(bx - 0.15, by - 0.045), (bx - 0.15, by + 0.035)],
                    [(bx - 0.08, by + 0.026), (bx - 0.075, by + 0.056)]], 0.009)
    tail = poly([(bx + 0.12, by - 0.01), (bx + 0.165, by - 0.068), (bx + 0.192, by - 0.062), (bx + 0.182, by - 0.006)])
    pm = union(wings, struts, tail, ring(bx - 0.075, by + 0.068, 0.013, 0.013, 0.007))
    cv.glow(pm, '#ffe8c8', 0.008, 0.7)
    cv.add('#fff4e4', pm * 0.9)
    cv.add('#ffffff', rot(rect(0.25, 0.3, 0.85, 0.34), 35, 0.44, 0.46) * inner * 0.1)
    cv.add('#ffffff', ell(0.25, 0.2, 0.025, 0.012, soft=2.0) * 0.5)
    return fin(cv, 'bronze')


ICONS['hz_flyer_wing_cloth'] = hz_flyer_wing_cloth


# ============================================================== RELIC. The Envoy's Tally (Silk Road)
def yak_tuft(cv, x, y, w, L, rng):
    """A tier of black yak hair bound to the staff with red cord: flaring tassel with a ragged hem."""
    pts = [(x - w * 0.22, y)]
    n = 9
    for i in range(n + 1):
        t = i / float(n)
        pts.append((x - w / 2 + w * t, y + L * (0.86 + 0.14 * (i % 2)) + (rng.random() - 0.5) * L * 0.08))
    pts.append((x + w * 0.22, y))
    m = poly(pts, soft=1.0)
    cv.shape(m, '#16130f', bevel=0.02, gloss=0.35, shadow=0.45, outline=0.5, ow=0.006)
    hs = []
    for i in range(9):
        t = (i + 0.5) / 9.0
        hs.append([(x - w * 0.18 + w * 0.36 * t, y + L * 0.1), (x - w * 0.5 + w * t, y + L * 0.85)])
    cv.add('#7a7468', lines(hs, 0.004) * m * 0.45)
    cv.shape(rrect(x - w * 0.24, y - 0.012, x + w * 0.24, y + 0.014, 0.006), '#c8281e', bevel=0.006, gloss=0.6, shadow=0.2, outline=0.55, ow=0.005)


def hz_envoys_tally():
    cv = Canvas(50541)
    cv.fill(vgrad('#8fb8da', '#f4e6c4', 0.0, 0.74))
    halo(cv, 0.57, 0.2, 0.42, '#fff8e0', 0.75)
    K.hills(cv, 0.72, '#e2c48e', amp=0.015, seed_scale=2)
    # the far watchtower of rammed earth
    tw = poly([(0.15, 0.75), (0.165, 0.55), (0.255, 0.55), (0.27, 0.75)])
    cv.shape(tw, '#c89c68', bevel=0.008, gloss=0.1, shadow=0.15, outline=0.4, ow=0.005)
    cv.over('#8a6440', poly([(0.215, 0.55), (0.255, 0.55), (0.27, 0.75), (0.225, 0.75)]) * 0.6)
    cv.shape(rects([(0.16, 0.53, 0.18, 0.555), (0.2, 0.53, 0.22, 0.555), (0.24, 0.53, 0.26, 0.555)]), '#c89c68', bevel=0.004, shadow=0,
             outline=0.4, ow=0.004)
    cv.over('#4a3020', rect(0.2, 0.6, 0.218, 0.625) * 0.8)
    land = band(0.76, 1.1)
    cv.over(textured(cv, '#e0bc80', 16, 0.2) * vgrad('#ffffff', '#b8a080', 0.76, 1.0), land)
    K.hills(cv, 0.8, '#d8b074', amp=0.02, seed_scale=3)
    # the staff: bamboo with nodes, planted in the sand
    x0 = 0.56
    cv.shape(ell(x0, 0.95, 0.07, 0.022), '#c8a068', bevel=0.01, gloss=0.1, shadow=0.2, outline=0.35, ow=0.004)
    st = rect(x0 - 0.016, 0.1, x0 + 0.016, 0.96)
    cv.shape(st, hgrad('#e8d48a', '#8a7a3a', x0 - 0.016, x0 + 0.016), bevel=0.012, gloss=0.5, shadow=0.45, outline=0.6, ow=0.007, grad=0)
    for y in (0.56, 0.68, 0.8, 0.9):
        cv.shape(rect(x0 - 0.019, y, x0 + 0.019, y + 0.012), '#a8964a', bevel=0.005, gloss=0.4, shadow=0, outline=0.45, ow=0.004)
    knob(cv, x0, 0.1, 0.022, '#c8a040')
    for (y, w, L) in ((0.15, 0.17, 0.135), (0.295, 0.16, 0.125), (0.43, 0.15, 0.115)):
        yak_tuft(cv, x0, y, w, L, cv.rng)
    cord = bez((x0 - 0.02, 0.152), (0.4, 0.3), (0.43, 0.58), 16)
    cv.shape(line(cord, 0.011), '#d4302a', bevel=0.004, gloss=0.6, shadow=0.3, outline=0.5, ow=0.005)
    cv.shape(poly([(0.425, 0.575), (0.44, 0.575), (0.455, 0.66), (0.41, 0.66)]), '#c8281e', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.5, ow=0.005)
    knob(cv, 0.432, 0.575, 0.012, '#e8b84a', sh=0)
    return fin(cv, 'bronze')


ICONS['hz_envoys_tally'] = hz_envoys_tally


# ============================================================== RELIC. The Rihla (Silk Road)
def lantern(cv, x, base, s):
    """A pierced brass lantern, glowing."""
    body = poly([(x - s * 0.3, base - s * 0.18), (x - s * 0.36, base - s * 0.6), (x - s * 0.24, base - s * 0.82), (x + s * 0.24, base - s * 0.82),
                 (x + s * 0.36, base - s * 0.6), (x + s * 0.3, base - s * 0.18)])
    halo(cv, x, base - s * 0.5, s * 1.6, '#ffb040', 0.7)
    cv.shape(body, '#ffcf60', bevel=s * 0.12, gloss=0.4, shadow=0.4, outline=0.6, ow=0.007)
    holes = []
    for r_ in range(3):
        for k in range(3):
            holes.append((x + (k - 1) * s * 0.16, base - s * (0.32 + r_ * 0.16), s * 0.035, s * 0.045))
    cv.over('#fff6c8', ells(holes) * body)
    lat = lines([[(x - s * 0.36, base - s * (0.24 + 0.16 * r_)), (x + s * 0.36, base - s * (0.24 + 0.16 * r_))] for r_ in range(4)]
                + [[(x + d * s, base - s * 0.2), (x + d * s * 0.8, base - s * 0.8)] for d in (-0.24, -0.08, 0.08, 0.24)], s * 0.025)
    cv.shape(lat * body, '#b8862c', bevel=0.003, gloss=0.5, shadow=0, outline=0.3, ow=0.003)
    dome = ell(x, base - s * 0.82, s * 0.27, s * 0.2) * band(-1, base - s * 0.82)
    cv.shape(union(dome, poly([(x - s * 0.05, base - s * 0.98), (x, base - s * 1.12), (x + s * 0.05, base - s * 0.98)])), '#d8a440',
             bevel=s * 0.08, gloss=0.6, shadow=0.3, outline=0.6, ow=0.006)
    cv.shape(ring(x, base - s * 1.16, s * 0.05, s * 0.05, s * 0.025), '#d8a440', bevel=0.003, shadow=0, outline=0.45, ow=0.004)
    cv.shape(rect(x - s * 0.34, base - s * 0.2, x + s * 0.34, base), '#b8862c', bevel=0.008, gloss=0.5, shadow=0.35, outline=0.6, ow=0.006)


def hz_rihla():
    cv = Canvas(50542)
    cv.fill(vgrad('#24306a', '#f2a24c', 0.0, 0.62))
    halo(cv, 0.62, 0.6, 0.55, '#ffc070', 0.5)
    sil = '#3a2434'
    minar = union(rect(0.17, 0.16, 0.29, 0.66), rect(0.155, 0.15, 0.305, 0.18), rect(0.2, 0.09, 0.26, 0.15),
                  ell(0.23, 0.09, 0.03, 0.025) * band(-1, 0.09), rects([(0.165, 0.13, 0.18, 0.15), (0.195, 0.13, 0.21, 0.15), (0.25, 0.13, 0.265, 0.15),
                                                                         (0.28, 0.13, 0.295, 0.15)]))
    cv.over(sil, minar)
    cv.over(sil, ells([(0.23, 0.06, 0.008, 0.008)]))
    roofs = union(rect(XMIN, 0.56, XMAX, 0.7), ell(0.72, 0.56, 0.1, 0.075) * band(-1, 0.56), rect(0.42, 0.52, 0.56, 0.58), rect(0.84, 0.5, 0.97, 0.58))
    cv.over('#2e1c2a', roofs)
    cv.add('#ffb860', rects([(0.23, 0.3, 0.245, 0.33), (0.47, 0.545, 0.485, 0.565)]) * 0.8)
    cv.over(vgrad('#5a2a1c', '#2a140c', 0.66, 1.0), band(0.66, 1.1))
    lantern(cv, 0.13, 0.86, 0.22)
    # the traveller's staff leaning on the right
    cv.shape(line([(0.88, 0.94), (0.75, 0.13)], 0.024), '#8a5a30', bevel=0.008, gloss=0.4, shadow=0.45, outline=0.6, ow=0.007)
    cv.shape(line([(0.795, 0.4), (0.775, 0.29)], 0.03), '#5a3a20', bevel=0.008, gloss=0.3, shadow=0.1, outline=0.5, ow=0.005)
    knob(cv, 0.75, 0.13, 0.022, '#a8783c')
    # the red cushion with gold piping and tassels
    cush = rrect(0.23, 0.63, 0.83, 0.88, 0.07)
    cv.shape(cush, vgrad('#e04a40', '#8a1418', 0.63, 0.88), bevel=0.06, depth=1.3, gloss=0.4, shadow=0.5, outline=0.6, ow=0.007, grad=0)
    cv.shape(sub(rrect(0.23, 0.63, 0.83, 0.88, 0.07), rrect(0.24, 0.64, 0.82, 0.87, 0.065)), '#f2c450', bevel=0.003, gloss=0.6, shadow=0,
             outline=0.3, ow=0.003)
    for (x, y) in ((0.24, 0.875), (0.82, 0.875)):
        cv.shape(poly([(x - 0.012, y), (x + 0.012, y), (x + 0.02, y + 0.05), (x - 0.02, y + 0.05)]), '#f2c450', bevel=0.004, gloss=0.5,
                 shadow=0.3, outline=0.5, ow=0.005)
    ML, MR, pl, pr = open_book(cv, 0.53, 0.47, 0.74, 0.27, dip=0.02, bulge=0.025, slant=0.02, page='#f4e6c2', cover='#1e3a6a', block=0.016, pad=0.014)
    pages = union(pl, pr)
    for M, pm in ((ML, pl), (MR, pr)):
        fr = [[M(0.08, 0.08), M(0.92, 0.08), M(0.92, 0.92), M(0.08, 0.92), M(0.08, 0.08)]]
        cv.over('#d8a030', lines(fr, 0.016) * pm)
        cv.over('#2a5aa8', lines([[M(0.15, 0.16), M(0.85, 0.16), M(0.85, 0.84), M(0.15, 0.84), M(0.15, 0.16)]], 0.006) * pm * 0.8)
        cv.over('#2a1a10', lines(page_lines(cv.rng, M, 0.22, 0.8, 0.26, 0.76, 5, 0.004), 0.0065) * pm * 0.85)
    cv.add('#ffd890', pages * hmask(0.78, 0.26) * 0.18)
    return fin(cv, 'bronze')


ICONS['hz_rihla'] = hz_rihla


# ============================================================== RELIC. The Ideal X (Silk Road)
def hz_ideal_x():
    cv = Canvas(50543)
    cv.fill(vgrad('#5a8ec0', '#e2ecf2', 0.0, 0.64))
    sh = []
    for (x0, x1, h) in ((XMIN, 0.1, 0.03), (0.1, 0.3, 0.05), (0.62, 0.8, 0.04), (0.8, XMAX, 0.025)):
        sh.append((x0, 0.64 - h, x1, 0.65))
    cv.over('#8a96a4', rects(sh) * 0.8)
    K.sea(cv, '#2a6a9a', horizon=0.65, waves=0.45)
    # the dock crane behind the ship, lifting one more box aboard
    cr = '#c8642c'
    leg = [[(0.34, 0.58), (0.38, 0.16)], [(0.44, 0.58), (0.4, 0.16)]]
    br_ = [[(0.345, 0.5), (0.43, 0.4)], [(0.435, 0.5), (0.355, 0.4)], [(0.355, 0.4), (0.425, 0.3)], [(0.425, 0.4), (0.365, 0.3)],
           [(0.365, 0.3), (0.415, 0.2)], [(0.415, 0.3), (0.372, 0.2)]]
    cv.shape(union(lines(leg, 0.014), lines(br_, 0.007)), cr, bevel=0.004, gloss=0.3, shadow=0.2, outline=0.55, ow=0.006)
    jib = lines([[(0.3, 0.15), (0.84, 0.15)], [(0.39, 0.1), (0.84, 0.15)], [(0.39, 0.1), (0.3, 0.15)]], 0.011)
    cv.shape(jib, cr, bevel=0.004, gloss=0.3, shadow=0.2, outline=0.55, ow=0.006)
    cv.shape(rect(0.35, 0.15, 0.43, 0.2), '#a84a20', bevel=0.006, gloss=0.3, shadow=0.2, outline=0.55, ow=0.006)
    cv.shape(rect(0.28, 0.135, 0.33, 0.175), '#4a4a4a', bevel=0.006, gloss=0.2, shadow=0.2, outline=0.5, ow=0.005)
    cv.over('#2a2a2a', lines([[(0.8, 0.16), (0.8, 0.33)]], 0.005))
    box1 = rect(0.75, 0.33, 0.85, 0.41)
    cv.shape(box1, '#a8b2ba', bevel=0.006, gloss=0.3, shadow=0.35, outline=0.6, ow=0.006)
    cv.mul(lines([[(0.76 + k * 0.012, 0.335), (0.76 + k * 0.012, 0.405)] for k in range(8)], 0.003, caps=False) * box1, 0.25)
    # the tanker, bow to the right, her spar deck of boxes
    hull = poly([(0.06, 0.56), (0.86, 0.565), (0.935, 0.53), (0.9, 0.7), (0.12, 0.705), (0.07, 0.63)])
    refl = shift(hull, 0.0, 0.16) * band(0.7, 0.9) * 0.35
    cv.mul(blur(refl, 0.008), 0.6)
    cv.shape(hull, vgrad('#4a5058', '#26292e', 0.53, 0.7), bevel=0.012, gloss=0.3, shadow=0.3, outline=0.65, ow=0.008, grad=0)
    cv.over('#9a3a24', hull * band(0.665, 0.72))
    cv.add('#ffffff', line([(0.07, 0.565), (0.86, 0.57), (0.93, 0.535)], 0.004) * 0.5)
    cv.shape(rect(0.24, 0.548, 0.87, 0.565), '#6a7076', bevel=0.004, gloss=0.2, shadow=0.2, outline=0.5, ow=0.005)
    boxes = rects([(0.25 + k * 0.077, 0.462, 0.25 + k * 0.077 + 0.07, 0.55) for k in range(8)])
    cv.shape(boxes, vgrad('#b8c2ca', '#7e8890', 0.46, 0.55), bevel=0.006, gloss=0.35, shadow=0.35, outline=0.6, ow=0.006, grad=0)
    cv.mul(lines([[(0.256 + k * 0.0128, 0.468), (0.256 + k * 0.0128, 0.545)] for k in range(48)], 0.003, caps=False) * boxes, 0.18)
    house = union(rect(0.08, 0.45, 0.22, 0.565), rect(0.1, 0.39, 0.2, 0.455))
    cv.shape(house, '#ecece4', bevel=0.008, gloss=0.3, shadow=0.35, outline=0.6, ow=0.007)
    cv.over('#2a3440', rects([(0.105 + k * 0.024, 0.405, 0.12 + k * 0.024, 0.425) for k in range(4)]
                         + [(0.095 + k * 0.026, 0.48, 0.11 + k * 0.026, 0.5) for k in range(5)]) * 0.9)
    cv.shape(rect(0.125, 0.3, 0.17, 0.395), '#2a2a2e', bevel=0.008, gloss=0.3, shadow=0.3, outline=0.6, ow=0.006)
    cv.over('#c0302a', rect(0.125, 0.325, 0.17, 0.345))
    cv.shape(line([(0.9, 0.53), (0.9, 0.4)], 0.008), '#3a3a3a', bevel=0.002, shadow=0.2, outline=0.4, ow=0.004)
    return fin(cv, 'bronze')


ICONS['hz_ideal_x'] = hz_ideal_x


# ============================================================== RELIC. The Well of Syene (Map)
def hz_well_of_syene():
    cv = Canvas(50551)
    cv.fill(vgrad('#12307c', '#5a8ac8', 0.0, 0.2))
    K.hills(cv, 0.19, '#c89a5a', amp=0.012, seed_scale=4)
    paving = band(0.2, 1.1)
    cv.over(textured(cv, '#e2be82', 14, 0.22) * vgrad('#c8c8c8', '#ffffff', 0.2, 1.0), paving)
    fl = [[(XMIN, y), (XMAX, y)] for y in (0.3, 0.42, 0.56, 0.72, 0.9)] + [[(x, 0.2), (x * 1.5 - 0.25, 1.0)] for x in (0.05, 0.25, 0.5, 0.75, 0.95)]
    cv.mul(lines(fl, 0.005, caps=False) * paving, 0.25)
    cx, cy, rx, ry, ix, iy = 0.47, 0.58, 0.34, 0.2, 0.245, 0.135
    # the sunbeam straight down from the noon sun
    beam = blur(poly([(0.39, -0.05), (0.55, -0.05), (0.57, cy + 0.02), (0.37, cy + 0.02)]), 0.03)
    cv.add('#fff4c8', beam * 0.3)
    halo(cv, cx, -0.02, 0.32, '#fffbe8', 0.95)
    # the curb: front wall and the ring of stones on top
    curb = union(ell(cx, cy + 0.055, rx, ry), rect(cx - rx, cy, cx + rx, cy + 0.055))
    cv.shape(curb, textured(cv, '#b88c52', 12, 0.3), bevel=0.012, gloss=0.2, shadow=0.55, outline=0.6, ow=0.007)
    top = sub(ell(cx, cy, rx, ry), ell(cx, cy, ix, iy))
    cv.shape(top, textured(cv, '#f0d098', 12, 0.25), bevel=0.02, gloss=0.3, shadow=0, outline=0.55, ow=0.006)
    jt = []
    for k in range(14):
        a = math.radians(k * 360 / 14.0 + 8)
        jt.append([(cx + ix * math.cos(a), cy + iy * math.sin(a)), (cx + rx * math.cos(a), cy + ry * math.sin(a))])
    cv.mul(lines(jt, 0.006) * top, 0.35)
    cv.mul(lines([[(cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)) + 0.004),
                   (cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)) + 0.05)] for a in (25, 60, 95, 130, 160)], 0.005)
           * curb * band(cy, 2), 0.35)
    # the shaft: the far wall falling away into shadow, bright water at the bottom
    hole = ell(cx, cy, ix, iy)
    cv.over(vgrad('#c89a5a', '#1e140c', cy - iy, cy + 0.03), hole)
    courses = [[(cx - ix, cy - iy * k), (cx + ix, cy - iy * k)] for k in (0.75, 0.5, 0.25)]
    cv.mul(lines(courses, 0.005, caps=False) * hole, 0.3)
    wx, wy = cx, cy + 0.045
    water = ell(wx, wy, 0.11, 0.062) * hole
    cv.glow(water, '#fff0b0', 0.03, 0.9)
    cv.over(rgrad(wx, wy, 0.11, '#ffffff', '#ffd860'), water)
    cv.add('#ffffff', ell(wx, wy - 0.004, 0.035, 0.022, soft=2.0) * 0.9)
    cv.add('#fff4c8', beam * hole * 0.4)
    # the measuring rod beside the rim: upright, without a shadow
    rx_ = 0.86
    cv.shape(rect(rx_ - 0.035, 0.745, rx_ + 0.035, 0.775), '#a88a5a', bevel=0.006, gloss=0.2, shadow=0, outline=0.5, ow=0.005)
    cv.shape(rect(rx_ - 0.011, 0.2, rx_ + 0.011, 0.75), hgrad('#f2d48a', '#8a6a2a', rx_ - 0.011, rx_ + 0.011), bevel=0.008, gloss=0.6, shadow=0,
             outline=0.6, ow=0.006, grad=0)
    cv.shape(poly([(rx_ - 0.011, 0.2), (rx_, 0.16), (rx_ + 0.011, 0.2)]), '#ffd860', bevel=0.004, gloss=0.8, shadow=0, outline=0.5, ow=0.005)
    cv.over('#3a2a1a', lines([[(rx_ - 0.011, 0.3 + k * 0.1), (rx_ + 0.011, 0.3 + k * 0.1)] for k in range(5)], 0.004, caps=False) * 0.6)
    return fin(cv, 'bronze')


ICONS['hz_well_of_syene'] = hz_well_of_syene


# ============================================================== RELIC. Mercator's Atlas (Map)
def hz_mercators_atlas():
    cv = Canvas(50552)
    wood_table(cv, col='#5a341c', seams=(0.1, 0.93))
    halo(cv, 0.5, 0.42, 0.62, '#ffd090', 0.32)
    ML, MR, pl, pr = open_book(cv, 0.5, 0.15, 0.74, 0.37, dip=0.02, bulge=0.022, slant=0.02, page='#efe0b8', cover='#6a3418', block=0.05, pad=0.016)
    sea = '#a6c8c0'
    for M, pm in ((ML, pl), (MR, pr)):
        fr = poly([M(0.06, 0.06), M(0.94, 0.06), M(0.94, 0.94), M(0.06, 0.94)])
        cv.over(sea, fr * pm * 0.9)

    def blob(M, pts):
        return poly([M(u, v) for (u, v) in pts])

    land = union(
        blob(ML, [(0.2, 0.14), (0.55, 0.1), (0.8, 0.16), (0.75, 0.3), (0.6, 0.42), (0.5, 0.4), (0.35, 0.3), (0.22, 0.24)]),
        blob(ML, [(0.55, 0.48), (0.7, 0.5), (0.72, 0.62), (0.62, 0.78), (0.56, 0.86), (0.52, 0.7), (0.48, 0.56)]),
        blob(ML, [(0.12, 0.08), (0.3, 0.07), (0.28, 0.13), (0.14, 0.13)]),
        blob(MR, [(0.08, 0.12), (0.5, 0.08), (0.88, 0.12), (0.9, 0.28), (0.7, 0.36), (0.45, 0.3), (0.3, 0.38), (0.12, 0.3)]),
        blob(MR, [(0.55, 0.38), (0.78, 0.38), (0.8, 0.5), (0.7, 0.72), (0.62, 0.74), (0.55, 0.55)]),
        blob(MR, [(0.12, 0.6), (0.3, 0.6), (0.3, 0.72), (0.14, 0.72)]),
        blob(ML, [(0.06, 0.9), (0.94, 0.88), (0.94, 0.94), (0.06, 0.94)]), blob(MR, [(0.06, 0.88), (0.94, 0.9), (0.94, 0.94), (0.06, 0.94)]))
    cv.shape(land * union(pl, pr), '#d8b47a', bevel=0.004, gloss=0.1, shadow=0, outline=0.45, ow=0.004)
    grid = []
    for M in (ML, MR):
        for u in (0.06, 0.2, 0.34, 0.48, 0.62, 0.76, 0.9):
            grid.append([M(u, 0.06), M(u, 0.94)])
        for v in (0.06, 0.16, 0.3, 0.41, 0.5, 0.59, 0.7, 0.84, 0.94):
            grid.append([M(u / 10.0, v) for u in range(0, 11)])
    cv.over('#7a3a22', lines(grid, 0.0055, caps=False) * union(pl, pr) * 0.6)
    cv.over('#a8401e', lines([[ML(u / 10.0, 0.5) for u in range(11)], [MR(u / 10.0, 0.5) for u in range(11)]], 0.009, caps=False) * union(pl, pr) * 0.7)
    # brass dividers resting across the right page
    hx, hy = 0.6, 0.27
    cv.mul(blur(shift(lines([[(hx, hy), (0.86, 0.64)], [(hx, hy), (0.77, 0.69)]], 0.02), 0.012, 0.02), 0.012), 0.45)
    for e in ((0.77, 0.69), (0.86, 0.64)):
        leg = ribbon([(hx, hy), e], 0.022, 0.006)
        cv.shape(leg, '#d8a844', bevel=0.006, gloss=0.7, shadow=0, outline=0.6, ow=0.006)
    cv.shape(ell(hx, hy, 0.027), '#e8bc54', bevel=0.012, gloss=0.8, shadow=0.3, outline=0.6, ow=0.006)
    knob(cv, hx, hy, 0.01, '#fff0b0', sh=0)
    return fin(cv, 'bronze')


ICONS['hz_mercators_atlas'] = hz_mercators_atlas


# ============================================================== RELIC. The Great Theodolite (Map)
def hz_great_theodolite():
    cv = Canvas(50553)
    K.sky(cv, 'day', clouds=0.3, horizon=0.68)
    K.hills(cv, 0.6, '#8aa6d0', amp=0.035, seed_scale=3)
    K.hills(cv, 0.67, '#5f80b0', amp=0.03, seed_scale=4)
    hill = poly([(XMIN, 0.86), (0.2, 0.8), (0.5, 0.775), (0.8, 0.8), (XMAX, 0.86), (XMAX, 1.1), (XMIN, 1.1)], soft=1.5)
    cv.shape(hill, textured(cv, '#6e8a46', 14, 0.3), bevel=0.01, gloss=0.1, shadow=0)
    halo(cv, 0.5, 0.35, 0.45, '#fff2c8', 0.35)
    # the stone pillar
    pil = rect(0.4, 0.63, 0.6, 0.93)
    cv.shape(pil, textured(cv, '#aaa69c', 10, 0.25), bevel=0.012, gloss=0.2, shadow=0.45, outline=0.6, ow=0.007)
    cv.mul(lines([[(0.4, 0.7), (0.6, 0.7)], [(0.4, 0.78), (0.6, 0.78)], [(0.4, 0.86), (0.6, 0.86)], [(0.5, 0.7), (0.5, 0.78)],
                  [(0.45, 0.78), (0.45, 0.86)], [(0.55, 0.86), (0.55, 0.93)]], 0.005, caps=False) * pil, 0.35)
    cv.shape(rect(0.36, 0.6, 0.64, 0.645), '#c4c0b4', bevel=0.008, gloss=0.3, shadow=0.35, outline=0.6, ow=0.006)
    brass = '#d8a840'
    cv.shape(rect(0.465, 0.53, 0.535, 0.61), brass, bevel=0.01, gloss=0.6, shadow=0.3, outline=0.6, ow=0.006)
    for x in (0.42, 0.58):
        knob(cv, x, 0.6, 0.014, '#c89a3a')
    # the great horizontal circle, engraved round its rim, with two reading microscopes
    hx, hy, hrx, hry = 0.5, 0.52, 0.35, 0.075
    cv.shape(ell(hx, hy + 0.016, hrx, hry), darken(brass, 0.35), bevel=0.008, gloss=0.3, shadow=0.45, outline=0.6, ow=0.007)
    cv.shape(ell(hx, hy, hrx, hry), hgrad('#ffe8a0', '#b8862c', hx - hrx, hx + hrx), bevel=0.012, gloss=0.6, shadow=0, outline=0.6, ow=0.006, grad=0)
    band_ = sub(ell(hx, hy, hrx * 0.95, hry * 0.9), ell(hx, hy, hrx * 0.8, hry * 0.72))
    tk = []
    for k in range(60):
        a = math.radians(k * 6)
        tk.append([(hx + hrx * 0.82 * math.cos(a), hy + hry * 0.75 * math.sin(a)), (hx + hrx * 0.94 * math.cos(a), hy + hry * 0.88 * math.sin(a))])
    cv.mul(lines(tk, 0.0035, caps=False) * band_, 0.45)
    cv.shape(ell(hx, hy, hrx * 0.62, hry * 0.55), '#b8862c', bevel=0.008, depth=-0.8, gloss=0.3, shadow=0, outline=0.45, ow=0.005)
    for x in (0.19, 0.81):
        cv.shape(rect(x - 0.012, hy - 0.08, x + 0.012, hy - 0.005), brass, bevel=0.006, gloss=0.6, shadow=0.3, outline=0.6, ow=0.005)
        knob(cv, x, hy - 0.085, 0.014, '#e8bc54')
    # the standards, the vertical circle and the long telescope
    std = union(poly([(0.37, 0.52), (0.41, 0.52), (0.48, 0.3), (0.455, 0.3)]), poly([(0.59, 0.52), (0.63, 0.52), (0.545, 0.3), (0.52, 0.3)]))
    cv.shape(std, brass, bevel=0.008, gloss=0.6, shadow=0.35, outline=0.6, ow=0.006)
    vx, vy, vr = 0.5, 0.3, 0.125
    spokes = lines([[(vx + vr * math.cos(math.radians(a)), vy + vr * math.sin(math.radians(a))),
                     (vx - vr * math.cos(math.radians(a)), vy - vr * math.sin(math.radians(a)))] for a in (0, 45, 90, 135)], 0.008)
    cv.shape(union(ring(vx, vy, vr, vr, 0.028), spokes), brass, bevel=0.008, gloss=0.65, shadow=0.35, outline=0.6, ow=0.007)
    cv.mul(lines([[(vx + vr * 1.06 * math.cos(math.radians(a)), vy + vr * 1.06 * math.sin(math.radians(a))),
                   (vx + vr * 0.94 * math.cos(math.radians(a)), vy + vr * 0.94 * math.sin(math.radians(a)))] for a in range(0, 360, 10)], 0.003,
                 caps=False) * ring(vx, vy, vr, vr, 0.028), 0.4)
    tube = ribbon([(0.12, 0.335), (0.88, 0.265)], 0.034, 0.054)
    cv.shape(tube, hgrad('#e8c060', '#c8922e', 0.12, 0.88), bevel=0.016, depth=1.3, gloss=0.7, shadow=0.4, outline=0.6, ow=0.007, grad=0)
    for t in (0.06, 0.3, 0.7, 0.97):
        x, y = 0.12 + 0.76 * t, 0.335 - 0.07 * t
        w = 0.042 + 0.026 * t
        cv.shape(rot(rect(x - 0.011, y - w / 2, x + 0.011, y + w / 2), 5.3, x, y), '#f2cc68', bevel=0.005, gloss=0.7, shadow=0.15, outline=0.55, ow=0.005)
    cv.shape(rot(ell(0.885, 0.265, 0.012, 0.028), 5.3, 0.885, 0.265), '#2a3a50', bevel=0.006, gloss=0.9, shadow=0, outline=0.6, ow=0.005)
    knob(cv, vx, vy, 0.02, '#f6d880')
    return fin(cv, 'bronze')


ICONS['hz_great_theodolite'] = hz_great_theodolite


# ============================================================== RELIC. The House of Life (Healing)
def ankh(x, y, h, w):
    """Ankh sign mask: loop on top, crossbar, stem (height h, stroke w)."""
    lr = h * 0.17
    loop = ring(x, y - h * 0.5 + lr * 1.3, lr * 0.85, lr * 1.25, w)
    return union(loop, rect(x - h * 0.27, y - h * 0.5 + lr * 2.5 - w / 2, x + h * 0.27, y - h * 0.5 + lr * 2.5 + w / 2),
                 poly([(x - w * 0.5, y - h * 0.5 + lr * 2.5), (x + w * 0.5, y - h * 0.5 + lr * 2.5), (x + w * 0.75, y + h * 0.5),
                       (x - w * 0.75, y + h * 0.5)]))


def hz_house_of_life():
    cv = Canvas(50561)
    cv.fill(textured(cv, '#e6c88e', 10, 0.2) * vgrad('#ffffff', '#a89878', 0.0, 1.0))
    cv.mul(lines([[(XMIN, y), (XMAX, y)] for y in (0.2, 0.36, 0.52, 0.68, 0.84)], 0.004, caps=False), 0.18)
    # dark doorway with a warm light deep inside
    door = rect(0.34, 0.33, 0.66, 0.86)
    cv.over(vgrad('#0e1a3a', '#1a2a5a', 0.33, 0.86), door)
    cv.add('#ffb850', ell(0.5, 0.62, 0.12, 0.2, soft=18.0) * door * 0.55)
    cv.add('#ffe0a0', rect(0.465, 0.48, 0.535, 0.8, soft=6.0) * 0.35)
    jam = union(rect(0.2, 0.31, 0.34, 0.87), rect(0.66, 0.31, 0.8, 0.87))
    cv.shape(jam, textured(cv, '#f0d49c', 12, 0.2), bevel=0.012, gloss=0.25, shadow=0.45, outline=0.6, ow=0.007)
    cv.mul(lines([[(0.2, 0.47), (0.34, 0.47)], [(0.2, 0.63), (0.34, 0.63)], [(0.66, 0.55), (0.8, 0.55)], [(0.66, 0.72), (0.8, 0.72)]], 0.004) * jam, 0.3)
    cv.shape(rect(0.16, 0.25, 0.84, 0.33), textured(cv, '#f2d8a2', 12, 0.2), bevel=0.012, gloss=0.3, shadow=0.45, outline=0.6, ow=0.007)
    # cavetto cornice with painted flutes and a torus moulding
    cor = poly([(0.15, 0.25), (0.85, 0.25), (0.9, 0.08), (0.1, 0.08)])
    cv.shape(cor, '#e8c890', bevel=0.012, gloss=0.25, shadow=0.4, outline=0.6, ow=0.007)
    fl = []
    for k in range(17):
        t = (k + 0.5) / 17.0
        fl.append([(0.15 + 0.7 * t, 0.245), (0.1 + 0.8 * t, 0.09)])
    cv.over('#2a5aa8', lines(fl[::2], 0.016, caps=False) * cor * 0.75)
    cv.over('#c8a040', lines(fl[1::2], 0.012, caps=False) * cor * 0.5)
    panel = rrect(0.4, 0.085, 0.6, 0.245, 0.01)
    cv.shape(panel, '#14306a', bevel=0.008, depth=-1.0, gloss=0.2, shadow=0, outline=0.5, ow=0.005)
    ak = ankh(0.5, 0.165, 0.15, 0.022)
    cv.glow(ak, '#ffd870', 0.02, 0.6)
    cv.shape(ak, '#f6cc58', bevel=0.008, gloss=0.8, shadow=0.3, outline=0.55, ow=0.005)
    cv.shape(rrect(0.14, 0.245, 0.86, 0.265, 0.01), '#d8b47a', bevel=0.008, gloss=0.4, shadow=0.3, outline=0.55, ow=0.005)
    # threshold with the papyrus roll and a bowl of herbs
    cv.shape(rect(0.16, 0.86, 0.84, 0.94), textured(cv, '#f4dca8', 12, 0.2), bevel=0.01, gloss=0.25, shadow=0.4, outline=0.6, ow=0.007)
    rl = rrect(0.31, 0.785, 0.55, 0.86, 0.035)
    cv.shape(rl, vgrad('#fff4d4', '#c8b080', 0.785, 0.86), bevel=0.03, depth=1.3, gloss=0.4, shadow=0.5, outline=0.6, ow=0.007, grad=0)
    cv.shape(ell(0.55, 0.8225, 0.016, 0.036), '#e8d4a4', bevel=0.006, gloss=0.2, shadow=0, outline=0.5, ow=0.005)
    cv.over('#8a6a3a', ring(0.55, 0.8225, 0.008, 0.02, 0.004) * 0.8)
    cv.shape(rect(0.42, 0.783, 0.435, 0.862), '#b8302a', bevel=0.004, gloss=0.4, shadow=0, outline=0.4, ow=0.004)
    hb = []
    for k in range(9):
        a = math.radians(-150 + k * 15)
        hb.append([(0.7, 0.81), (0.7 + math.cos(a) * 0.075, 0.81 + math.sin(a) * 0.09)])
    hm = lines(hb, 0.014)
    cv.shape(hm, '#5a9a3a', bevel=0.005, gloss=0.3, shadow=0.3, outline=0.55, ow=0.005)
    cv.shape(ells([(0.7 + math.cos(math.radians(-150 + k * 15)) * 0.075, 0.81 + math.sin(math.radians(-150 + k * 15)) * 0.09, 0.012, 0.012)
                   for k in range(0, 9, 2)]), '#7ac04a', bevel=0.005, gloss=0.4, shadow=0, outline=0.45, ow=0.004)
    bowl = ell(0.7, 0.815, 0.075, 0.05) * band(0.815, 2)
    cv.shape(union(bowl, ell(0.7, 0.815, 0.075, 0.014)), '#2a8ac8', bevel=0.014, gloss=0.6, shadow=0.45, outline=0.6, ow=0.007)
    cv.shape(ell(0.7, 0.815, 0.062, 0.01), '#4a7a2a', bevel=0.004, gloss=0.2, shadow=0, outline=0.4, ow=0.004)
    return fin(cv, 'bronze')


ICONS['hz_house_of_life'] = hz_house_of_life


# ============================================================== RELIC. The Canon of Medicine (Healing)
def hz_canon_of_medicine():
    cv = Canvas(50562)
    cv.fill(vgrad('#1f9090', '#0c4650', 0.0, 0.74))
    sps = []
    for i in range(-1, 10):
        for j in range(0, 7):
            x, y = 0.06 + i * 0.12, 0.0 + j * 0.12
            sps.append([(x + (0.045 if k % 2 == 0 else 0.028) * math.cos(math.pi * k / 8 - math.pi / 2),
                         y + (0.045 if k % 2 == 0 else 0.028) * math.sin(math.pi * k / 8 - math.pi / 2)) for k in range(16)])
    stars_m = polys(sps)
    cv.add('#8ae6d8', sub(grow(stars_m, 0.006), stars_m) * band(-1, 0.74) * 0.35)
    cv.over('#f2e6c0', stars_m * band(-1, 0.74) * 0.12)
    halo(cv, 0.42, 0.5, 0.5, '#ffe0a0', 0.3)
    # the carved wooden stand
    cv.shape(rect(0.05, 0.735, 0.95, 0.785), '#8a4e26', bevel=0.01, gloss=0.35, shadow=0.45, outline=0.6, ow=0.007)
    ap = sub(rect(0.08, 0.785, 0.92, 0.93), polys([[(x - 0.045, 0.93), (x - 0.045, 0.85), (x, 0.81), (x + 0.045, 0.85), (x + 0.045, 0.93)]
                                                   for x in (0.2, 0.35, 0.5, 0.65, 0.8)]))
    cv.shape(ap, '#6a3a1c', bevel=0.008, gloss=0.25, shadow=0.35, outline=0.6, ow=0.007)
    # the closed book: tooled leather cover with a gold eight-pointed star
    TL, TR, BR, BL = (0.15, 0.4), (0.65, 0.4), (0.7, 0.66), (0.1, 0.66)
    cv.shape(poly([(0.095, 0.66), (0.705, 0.66), (0.71, 0.725), (0.09, 0.725)]), '#5a2a14', bevel=0.006, gloss=0.3, shadow=0.5, outline=0.6, ow=0.007)
    cv.shape(poly([(0.11, 0.655), (0.69, 0.655), (0.695, 0.705), (0.105, 0.705)]), '#f2e4c0', bevel=0.004, gloss=0.1, shadow=0, outline=0.5, ow=0.005)
    cv.mul(lines([[(0.11, 0.668 + k * 0.01), (0.69, 0.668 + k * 0.01)] for k in range(4)], 0.0025, caps=False)
           * poly([(0.11, 0.655), (0.69, 0.655), (0.695, 0.705), (0.105, 0.705)]), 0.25)
    cov = poly([TL, TR, BR, BL])
    cv.shape(cov, textured(cv, '#8a3e1c', 20, 0.25), bevel=0.016, gloss=0.35, shadow=0.3, outline=0.6, ow=0.007)
    M = page_map(TL, TR, BR, BL, 0.0)
    fr = [[M(0.08, 0.1), M(0.92, 0.1), M(0.92, 0.9), M(0.08, 0.9), M(0.08, 0.1)], [M(0.14, 0.18), M(0.86, 0.18), M(0.86, 0.82), M(0.14, 0.82), M(0.14, 0.18)]]
    cv.shape(lines(fr, 0.007), '#f2c450', bevel=0.003, gloss=0.6, shadow=0, outline=0.3, ow=0.003)
    sp = []
    for k in range(16):
        a = math.radians(k * 22.5 - 90)
        r = 1.0 if k % 2 == 0 else 0.7
        sp.append(M(0.5 + 0.24 * r * math.cos(a), 0.5 + 0.3 * r * math.sin(a)))
    sm = poly(sp)
    cv.glow(sm, '#ffd870', 0.015, 0.5)
    cv.shape(sm, '#f6cc58', bevel=0.008, gloss=0.8, shadow=0.25, outline=0.55, ow=0.005)
    ip = []
    for k in range(16):
        a = math.radians(k * 22.5 - 90)
        r = 0.42 if k % 2 == 0 else 0.3
        ip.append(M(0.5 + 0.24 * r * math.cos(a), 0.5 + 0.3 * r * math.sin(a)))
    cv.shape(poly(ip), '#2ab0a8', bevel=0.005, gloss=0.6, shadow=0, outline=0.5, ow=0.004)
    cv.shape(polys([[M(0.08, 0.1), M(0.22, 0.1), M(0.08, 0.28)], [M(0.92, 0.1), M(0.78, 0.1), M(0.92, 0.28)],
                    [M(0.08, 0.9), M(0.22, 0.9), M(0.08, 0.72)], [M(0.92, 0.9), M(0.78, 0.9), M(0.92, 0.72)]]), '#e8b84a', bevel=0.004,
             gloss=0.6, shadow=0, outline=0.45, ow=0.004)
    # glass flask with a golden remedy
    fx, fy, fr_ = 0.8, 0.635, 0.1
    cv.glow(ell(fx, fy, fr_), '#ffd070', 0.03, 0.4)
    flask = union(ell(fx, fy, fr_), rect(fx - 0.022, 0.37, fx + 0.022, fy - 0.06))
    cv.shape(flask, '#cfe8ea', bevel=0.02, gloss=0.6, shadow=0.45, outline=0.6, ow=0.007)
    cv.over(vgrad('#ffd060', '#c87a20', fy - 0.03, fy + fr_), ell(fx, fy, fr_ * 0.9) * band(fy - 0.025, 2) * 0.9)
    cv.add('#ffffff', ell(fx - 0.04, fy - 0.03, 0.02, 0.035, soft=2.0) * 0.7)
    cv.add('#ffffff', rect(fx - 0.014, 0.39, fx - 0.006, fy - 0.08) * 0.5)
    cv.shape(rrect(fx - 0.03, 0.355, fx + 0.03, 0.378, 0.008), '#e2f2f2', bevel=0.005, gloss=0.6, shadow=0.2, outline=0.55, ow=0.005)
    # a bundle of dried herbs tied with a cord
    hs = []
    for k in range(6):
        hs.append([(0.07 + k * 0.004, 0.79 - k * 0.006), (0.42, 0.7 + (k - 2.5) * 0.012)])
    cv.shape(lines(hs, 0.009), '#c0a456', bevel=0.003, gloss=0.3, shadow=0.45, outline=0.55, ow=0.005)
    lv = []
    for k in range(9):
        t = 0.35 + k * 0.07
        x, y = 0.07 + (0.42 - 0.07) * t, 0.785 + (0.7 - 0.785) * t
        lv.append((x + 0.012 * (1 if k % 2 else -1), y + (0.02 if k % 2 else -0.018), 0.026, 0.013))
    cv.shape(ells(lv), '#9cb45a', bevel=0.005, gloss=0.3, shadow=0.3, outline=0.55, ow=0.004)
    cv.shape(rot(rect(0.2, 0.735, 0.22, 0.785), 14, 0.21, 0.76), '#a8402a', bevel=0.004, gloss=0.4, shadow=0, outline=0.5, ow=0.004)
    return fin(cv, 'bronze')


ICONS['hz_canon_of_medicine'] = hz_canon_of_medicine


# ============================================================== RELIC. The Temple of Vaccinia (Healing)
def hz_temple_of_vaccinia():
    cv = Canvas(50563)
    K.sky(cv, 'day', clouds=0.45, horizon=0.56)
    halo(cv, 0.2, 0.22, 0.55, '#fff4d0', 0.45)
    cv.over(vgrad('#a0c070', '#7aa850', 0.5, 0.6), band(0.5, 1.1))
    # the cow grazing beyond the hedge
    legs = rects([(x - 0.007, 0.48, x + 0.007, 0.565) for x in (0.805, 0.825, 0.87, 0.89)])
    cv.shape(legs, '#e8e2d6', bevel=0.004, gloss=0.2, shadow=0.2, outline=0.6, ow=0.005)
    cow = union(ell(0.848, 0.462, 0.064, 0.037), poly([(0.805, 0.44), (0.79, 0.485), (0.772, 0.515), (0.758, 0.505), (0.785, 0.45)]),
                rot(ell(0.765, 0.508, 0.02, 0.014), -35, 0.765, 0.508))
    cv.shape(cow, '#f6f2ea', bevel=0.014, gloss=0.25, shadow=0.25, outline=0.7, ow=0.007)
    cv.over('#2a2420', ells([(0.835, 0.452, 0.024, 0.019), (0.885, 0.468, 0.016, 0.02), (0.8, 0.462, 0.012, 0.014)]) * cow)
    cv.over('#e8a0a0', ell(0.752, 0.514, 0.009, 0.007) * cow)
    cv.shape(line([(0.776, 0.493), (0.785, 0.48)], 0.005), '#e8dcc0', bevel=0.002, shadow=0, outline=0.4, ow=0.003)
    # the hedge
    hd = union(rect(XMIN, 0.55, XMAX, 0.64), ells([(XMIN + k * 0.07, 0.552 + 0.006 * math.sin(k * 1.7), 0.05, 0.03) for k in range(int((XMAX - XMIN) / 0.07) + 2)]))
    cv.shape(hd, textured(cv, '#3e6e32', 22, 0.35), bevel=0.016, gloss=0.15, shadow=0.25, outline=0.5, ow=0.006)
    lawn = band(0.63, 1.1)
    cv.over(textured(cv, '#6aa448', 18, 0.2) * vgrad('#ffffff', '#c0c0c0', 0.63, 1.0), lawn)
    cv.over('#e8dcb8', poly([(0.44, 0.82), (0.56, 0.82), (0.7, 1.05), (0.3, 1.05)], soft=1.5) * 0.85)
    # the rustic hut: pointed thatch, rough posts, a little door
    cv.shape(rect(0.29, 0.78, 0.71, 0.835), '#b8ae98', bevel=0.008, gloss=0.2, shadow=0.45, outline=0.6, ow=0.007)
    cv.shape(rect(0.32, 0.44, 0.68, 0.785), '#2e2016', bevel=0.004, gloss=0.0, shadow=0.3, outline=0.5, ow=0.006)
    cv.shape(rect(0.455, 0.56, 0.545, 0.78), '#7a5232', bevel=0.006, gloss=0.2, shadow=0, outline=0.5, ow=0.005)
    for x in (0.335, 0.435, 0.565, 0.665):
        pts = [(x + 0.006 * math.sin(k * 2.1 + x * 9), 0.44 + k * 0.035) for k in range(11)]
        post = ribbon(pts, 0.03, 0.036)
        cv.shape(post, '#6e4c2c', bevel=0.01, gloss=0.2, shadow=0.35, outline=0.6, ow=0.006)
        cv.mul(lines([[(x - 0.01, 0.5 + k * 0.08), (x + 0.008, 0.53 + k * 0.08)] for k in range(4)], 0.004) * post, 0.4)
    roof = poly([(0.24, 0.47), (0.5, 0.11), (0.76, 0.47), (0.5, 0.5)])
    cv.shape(roof, vgrad('#d4ac62', '#8a6a34', 0.11, 0.5), bevel=0.02, gloss=0.25, shadow=0.45, outline=0.6, ow=0.007, grad=0)
    th = []
    for k in range(15):
        t = (k + 0.5) / 15.0
        th.append([(0.5, 0.13), (0.25 + 0.5 * t, 0.47 + 0.03 * (1 - abs(2 * t - 1)))])
    cv.mul(lines(th, 0.004) * roof, 0.3)
    cv.add('#fff0c0', roof * hmask(0.6, 0.25) * 0.15)
    knob(cv, 0.5, 0.11, 0.018, '#8a6a34')
    # flowering shrubs either side
    for (bx, by, s) in ((0.15, 0.87, 0.16), (0.86, 0.87, 0.15)):
        bm = union(ell(bx, by - s * 0.45, s * 0.55, s * 0.42), ell(bx - s * 0.35, by - s * 0.25, s * 0.35, s * 0.3), ell(bx + s * 0.35, by - s * 0.25, s * 0.35, s * 0.3))
        cv.shape(bm, textured(cv, '#4a8a3a', 26, 0.35), bevel=0.02, gloss=0.2, shadow=0.4, outline=0.55, ow=0.006)
        fls = []
        for _ in range(14):
            a, r = cv.rng.random() * 6.283, cv.rng.random() ** 0.6
            fls.append((bx + math.cos(a) * s * 0.5 * r, by - s * 0.4 + math.sin(a) * s * 0.35 * r, 0.009, 0.009))
        cv.shape(ells(fls) * bm, '#f48aa8' if bx < 0.5 else '#fff4f0', bevel=0.004, gloss=0.4, shadow=0, outline=0.35, ow=0.003)
    return fin(cv, 'bronze')


ICONS['hz_temple_of_vaccinia'] = hz_temple_of_vaccinia


# ============================================================== END OF SCENES

if __name__ == '__main__':
    print('render with:  PAINT_MODE=icon python build_art.py render ' + ' '.join(ICONS))
