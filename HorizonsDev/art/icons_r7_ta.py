"""Horizons round 7 "Tapestry", batch TA - the thread "the Arch" (building and water engineering).

7 technology emblems (fin(cv, 'azure')), 9 ordinary buildings (bronze before the Industrial era, steel after),
5 World Wonders (gold) and 1 National Wonder (silver), the wonders as icon + splash from ONE scene function.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from paint import *
import kit as K
import kit_extra as X
from icons_r2_fw_a import rects, lines, ells, polys, glowdot, fig, bez, blade, lattice
import kit_scenery as KS
import kit_people as KP

ICON = (MODE == 'icon')


# ============================================================== helpers
def mw(icon, other):
    """Mode-dependent size: thin things must stay visible after the 6x reduction of an icon."""
    return icon if ICON else other


def proj(ox, oy, kx=0.42, ky=0.32):
    """Oblique projection: u to the right, v into the picture (up-right), h up."""
    return lambda u, v, h: (ox + u + kx * v, oy - ky * v - h)


def box(cv, P, u0, u1, v0, v1, h0, h1, col, top=None, side=None, bevel=0.010, shadow=0.3, gloss=0.2, ow=0.012):
    """A lit block in oblique view: front, top and right faces. Returns (front, top, side) masks."""
    fm = poly([P(u0, v0, h0), P(u1, v0, h0), P(u1, v0, h1), P(u0, v0, h1)])
    tm = poly([P(u0, v0, h1), P(u1, v0, h1), P(u1, v1, h1), P(u0, v1, h1)])
    sm = poly([P(u1, v0, h0), P(u1, v1, h0), P(u1, v1, h1), P(u1, v0, h1)])
    allm = union(fm, tm, sm)
    if shadow:
        cv.mul(blur(shift(allm, 0.012, 0.02), 0.02), shadow)
    cv.over((0.03, 0.03, 0.05), np.clip(blur(allm, ow * 0.6) * 2.6, 0, 1) * 0.55)
    cv.shape(tm, top if top is not None else lighten(col, 0.2), bevel=bevel, shadow=0, outline=0, gloss=gloss)
    cv.shape(fm, col, bevel=bevel, shadow=0, outline=0, gloss=gloss)
    cv.shape(sm, side if side is not None else darken(col, 0.3), bevel=bevel, shadow=0, outline=0, gloss=gloss * 0.5)
    edges = lines([(P(u0, v0, h1), P(u1, v0, h1)), (P(u1, v0, h0), P(u1, v0, h1))], mw(0.006, 0.002))
    cv.over((0.03, 0.03, 0.05), edges * 0.35)
    return fm, tm, sm


def texture(cv, m, k=0.15, scale=20):
    n = noise(cv.rng, scale, 3)
    f = 1 + k * (n - 0.5) * 2 * m
    cv.img = np.clip(cv.img * f[..., None], 0, 1)


def courses(x0, y0, x1, y1, ch, bw, w, rng=None, jitter=0.0):
    """Mortar joints of running-bond masonry in a rectangle."""
    segs = []
    y, row = y0, 0
    while y < y1 - 1e-6:
        y2 = min(y + ch, y1)
        if row:
            segs.append(((x0, y), (x1, y)))
        x = x0 + (bw * 0.5 if row % 2 else bw)
        while x < x1 - 1e-6:
            xx = x + (rng.uniform(-jitter, jitter) * bw if (rng is not None and jitter) else 0.0)
            segs.append(((xx, y), (xx, y2)))
            x += bw
        y, row = y2, row + 1
    return lines(segs, w)


def vous(cv, cx, cy, r0, r1, n, col, joint='#3a2e22', key=None, keyk=1.0, bevel=0.02, jw=0.008, shadow=0.3,
         var=0.08, a0=180, a1=360, outline=0.55, idx=None):
    """Ring of voussoirs between radii r0 and r1 (angles clockwise from +x; 180..360 = upper half).
    idx: only these stone indices are drawn (a half-built arch). Returns the mask drawn."""
    idx = list(range(n)) if idx is None else idx
    m = Z()
    for i in idx:
        b0, b1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        m = union(m, sub(pie(cx, cy, r1, b0, b1), ell(cx, cy, r0)))
    cv.shape(m, col, bevel=bevel, shadow=shadow, outline=outline, gloss=0.2)
    for i in idx:
        b0, b1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        t = cv.rng.uniform(-var, var)
        st = sub(pie(cx, cy, r1, b0, b1), ell(cx, cy, r0))
        cv.flat(st, '#ffffff' if t > 0 else '#000000', abs(t))
    segs = []
    for i in range(n + 1):
        if i not in idx and (i - 1) not in idx:
            continue
        a = math.radians(a0 + (a1 - a0) * i / n)
        segs.append(((cx + r0 * 0.98 * math.cos(a), cy + r0 * 0.98 * math.sin(a)),
                     (cx + r1 * 1.02 * math.cos(a), cy + r1 * 1.02 * math.sin(a))))
    if segs:
        cv.over(joint, lines(segs, jw) * blur(m, 0.002) * 0.85)
    if key is not None and (n // 2) in idx:
        i = n // 2
        b0, b1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        km = sub(pie(cx, cy, r1 * keyk, b0, b1), ell(cx, cy, r0))
        cv.shape(km, key, bevel=bevel * 0.8, shadow=0.25, outline=0.6, gloss=0.3)
    return m


def plume(cv, blobs, col='#f4f2ee', shade=0.25, alpha=1.0):
    """Billowing smoke / steam from (x, y, r) blobs."""
    m = Z()
    for (x, y, r) in blobs:
        m = union(m, ell(x, y, r, soft=1.5))
    m = m * alpha
    cv.shape(m, col, bevel=max(0.02, max(b[2] for b in blobs) * 0.6), depth=1.2, gloss=0.1, shadow=0.12, outline=shade)
    return m


def canopy(cv, cx, cy, r, col, n=7, k=0.15):
    """A rounded tree crown of several blobs with a mottled tint."""
    m = ell(cx, cy, r * 0.8, r * 0.7)
    for i in range(n):
        a = 2 * math.pi * i / n + cv.rng.uniform(-0.3, 0.3)
        d = r * cv.rng.uniform(0.35, 0.6)
        m = union(m, ell(cx + d * math.cos(a), cy + d * math.sin(a) * 0.8, r * cv.rng.uniform(0.38, 0.55)))
    cv.shape(m, col, bevel=r * 0.5, depth=1.2, gloss=0.1, shadow=0.25, outline=0.45)
    texture(cv, m, k, 30)
    return m


def ridge(cv, y, col, amp=0.08, scale=7, snow=None, phase=0.0, soft=1.0):
    """A jagged mountain range along the whole width; crests near y - amp. Optional snow on the high parts."""
    xs = np.linspace(XMIN - 0.1, XMAX + 0.1, W)
    prof = np.zeros_like(xs)
    for k, (f, a) in enumerate(((scale, 1.0), (scale * 2.3, 0.45), (scale * 5.1, 0.18))):
        prof += a * (1.0 - np.abs(np.sin(xs * f + phase * (k + 1) + k * 1.3))) ** 1.5
    prof = prof / 1.63
    top = y - amp * prof
    m = (YN >= top[None, :]).astype(np.float32)
    from scipy import ndimage as ndi
    m = ndi.gaussian_filter(m, soft)
    cv.over(vgrad(lighten(col, 0.12), darken(col, 0.3), y - amp, y + 0.02), m)
    sh = np.clip(np.gradient(top)[None, :] * W * 0.6, 0, 1) * m
    cv.mul(sh, 0.25)
    if snow:
        sm = m * np.clip(((y - amp * 0.62) - YN) / 0.01, 0, 1)
        cv.over(snow, sm * 0.85)
    return m


def water(cv, m, top, bottom, y0, y1, glint='#ffffff', k=0.35, freq=60):
    cv.over(vgrad(top, bottom, y0, y1), m)
    n = noise(cv.rng, 30, 2)
    st = (np.sin(YN * freq + n * 6.0) > 0.75).astype(np.float32)
    st = ndi_blur(st)
    cv.add(glint, st * m * k)


def water(cv, m, top, bottom, y0, y1, glint='#ffffff', k=0.35, freq=60):  # noqa: F811  (December 2026: the older one above stays as reference)
    noise(cv.rng, 30, 2)
    KS.free_water(cv, y0, top, bottom, y1, glint, k, m)


def ndi_blur(a):
    from scipy import ndimage as ndi
    return ndi.gaussian_filter(a, (0.8 * U / 384.0, 4.0 * U / 384.0))


def human(cv, cx, base, s, d=1, body='#3a4a6a', skin='#c89a74', hair='#2a1e16', arm=0, arm2=0, stride=0.0, lean=0.0,
          legs=None, sh=0.25, hat=None, wig=None, rim=None):
    """A person (paint-kit figure) with clothes, skin, hair, optional bowler hat or powdered wig."""
    m, hand, (hx, hy), hr = fig(cx, base, s, d, arm, arm2, stride, lean)
    bv = max(0.003, s * 0.03)
    cv.shape(m, legs or darken(body, 0.3), bevel=bv, gloss=0.15, shadow=sh, outline=0.55, ow=0.006)
    top = KP.upper(m, base - s * 0.43)
    cv.shape(top, body, bevel=bv, gloss=0.2, shadow=0, outline=0)
    KP.arm_over(cv, m, body, bv)
    cv.shape(KP.peg_m(hx, hy, hr, d), skin, bevel=0.004, shadow=0, outline=0.45, ow=0.005)
    KP.peg_face(cv, hx, hy, hr, d, skin, hair)
    if wig:
        wm = union(KP.peg_hair(hx, hy, hr, d),
                   ell(hx - d * hr * 0.75, hy + hr * 0.15, hr * 0.42, hr * 0.5))
        cv.shape(wm, wig, bevel=0.004, shadow=0, outline=0.35)
    elif hair:
        cv.shape(KP.peg_hair(hx, hy, hr, d), hair, bevel=0.004,
                 shadow=0, outline=0.3)
    if hat == 'bowler':
        hm = union(ell(hx, hy - hr * 0.55, hr * 0.92, hr * 0.8) * (YN < hy - hr * 0.45),
                   ell(hx, hy - hr * 0.45, hr * 1.45, hr * 0.2))
        cv.shape(hm, '#1c1c20', bevel=0.004, shadow=0, outline=0.4, gloss=0.4)
    if hand is not None:
        cv.shape(KP.hand_at(hand[0], hand[1], s * 0.035), skin, bevel=0.003, shadow=0, outline=0.3)
        KP.far_hand(cv, m, skin)
    if rim:
        cv.add(rim, np.clip(m - shift(m, 0.004, 0.0), 0, 1) * 0.6)
    return m, hand, (hx, hy), hr


# ============================================================== technology emblems (azure)
def hz_tech_brickmaking():
    cv = Canvas(7101)
    K.parchment(cv, '#e8d6a6')
    P = proj(0.255, 0.70, 0.38, 0.50)
    wood, woodd = '#6a4226', '#4a2c18'
    bu, bv, bh, t, mh = 0.40, 0.26, 0.20, 0.05, 0.075
    cv.mul(blur(poly([P(-0.14, -0.06, 0), P(0.56, -0.06, 0), P(0.56, 0.33, 0), P(-0.14, 0.33, 0)]), 0.03), 0.25)
    box(cv, P, -t, bu + t, bv, bv + t, 0, mh, wood)
    box(cv, P, -t, 0, 0, bv, 0, mh, wood)
    box(cv, P, -0.13, -t, 0.10, 0.16, 0.02, 0.05, woodd)
    fm, tm, sm = box(cv, P, 0, bu, 0, bv, 0, bh, '#c4843a', top='#e3aa58', side='#94602a', bevel=0.016)
    texture(cv, union(fm, tm, sm), 0.22, 26)
    # strike-off marks on the top face
    marks = [(P(0.05, 0.05 + 0.05 * i, bh), P(0.35, 0.03 + 0.05 * i, bh)) for i in range(4)]
    cv.over('#a8702e', lines(marks, mw(0.006, 0.003)) * tm * 0.45)
    # straws in the clay, some poking out of the edges
    rng = cv.rng
    segs = []
    for i in range(9):
        u, v = rng.uniform(0.03, 0.37), rng.uniform(0.03, 0.23)
        a = rng.uniform(0, math.pi)
        L = rng.uniform(0.05, 0.09)
        p = P(u, v, bh)
        segs.append((p, (p[0] + L * math.cos(a), p[1] + L * math.sin(a) * 0.5)))
    for (u, hh, a) in ((0.08, 0.10, 2.0), (0.22, 0.05, 1.3), (0.33, 0.14, 2.4)):
        p = P(u, 0, hh)
        segs.append((p, (p[0] + 0.06 * math.cos(a), p[1] + 0.06 * math.sin(a))))
    p = P(bu, 0.12, 0.12)
    segs.append((p, (p[0] + 0.07, p[1] - 0.02)))
    cv.shape(lines(segs, 0.014), '#f6e48e', bevel=0, shadow=0.15, outline=0.35, ow=0.006)
    box(cv, P, bu, bu + t, 0, bv, 0, mh, wood)
    box(cv, P, bu + t, bu + 0.13, 0.10, 0.16, 0.02, 0.05, woodd)
    box(cv, P, -t, bu + t, -t, 0, 0, mh, wood)
    return fin(cv, 'azure')


def hz_tech_lime_mortar():
    cv = Canvas(7102)
    K.parchment(cv, '#e2d8bc')
    stone = '#a29b8e'
    cx, top, base, rt, rb = 0.44, 0.42, 0.80, 0.15, 0.25
    body = union(poly([(cx - rt, top), (cx + rt, top), (cx + rb, base), (cx - rb, base)]), ell(cx, base, rb, 0.05),
                 ell(cx, top, rt, 0.035))
    cv.shape(body, stone, bevel=0.05, gloss=0.15, shadow=0.35)
    texture(cv, body, 0.2, 18)
    segs = []
    ys = np.linspace(top + 0.06, base - 0.01, 6)
    for j, y in enumerate(ys):
        r = rt + (rb - rt) * (y - top) / (base - top)
        segs.append([(cx + r * math.cos(math.radians(a)), y + 0.04 * math.sin(math.radians(a))) for a in range(0, 181, 10)])
        yprev = ys[j - 1] if j else top
        for k in range(-3, 4):
            a = math.radians(90 + k * 26 + (13 if j % 2 else 0))
            if 0 < a < math.pi:
                segs.append([(cx + r * math.cos(a), y + 0.04 * math.sin(a)), (cx + r * 0.97 * math.cos(a), yprev + 0.04 * math.sin(a))])
    cv.over('#4e4840', lines(segs, 0.009) * body * 0.7)
    cv.shape(ring(cx, top, rt * 0.92, 0.03, 0.03), '#bdb6a8', bevel=0.01, shadow=0, outline=0.4)
    cv.shape(ell(cx, top + 0.003, rt * 0.78, 0.022), '#2a221c', bevel=0, shadow=0, outline=0)
    cv.glow(ell(cx, top, rt * 0.6, 0.02), '#ff9a40', 0.03, 0.5)
    # the draw arch at the foot, glowing
    mouth = union(rect(cx - 0.075, base - 0.10, cx + 0.075, base + 0.035), ell(cx, base - 0.10, 0.075))
    cv.shape(mouth, '#1c0e08', bevel=0.01, depth=-1, shadow=0, outline=0.6)
    cv.glow(mouth, '#ff8a2a', 0.04, 0.9)
    K.flame(cv, cx, base + 0.03, 0.13)
    # steam and smoke rising from the top
    plume(cv, [(cx, top - 0.06, 0.07), (cx + 0.03, top - 0.15, 0.085), (cx + 0.10, top - 0.24, 0.09),
               (cx + 0.21, top - 0.28, 0.08), (cx + 0.30, top - 0.31, 0.065)], '#f6f4f0')
    # heap of white lime at the mouth
    heap = ell(0.74, 0.86, 0.15, 0.09) * (YN < 0.88)
    heap = union(heap, ell(0.74, 0.88, 0.17, 0.035))
    cv.shape(heap, '#f8f7f2', bevel=0.05, gloss=0.2, shadow=0.35, outline=0.5)
    cv.flat(ell(0.80, 0.86, 0.08, 0.05) * heap, '#b8c4d4', 0.35)
    return fin(cv, 'azure')


def hz_tech_the_arch():
    cv = Canvas(7103)
    K.parchment(cv, '#ead6aa')
    sand, key = '#d6a24e', '#f8ecc8'
    cx, cy, r0, r1, bot = 0.5, 0.52, 0.19, 0.33, 0.85
    opening = union(rect(cx - r0, cy - 0.005, cx + r0, bot), pie(cx, cy, r0, 180, 360))
    cv.shape(opening, vgrad('#2a3f86', '#0c1638', cy - r0, bot), bevel=0, shadow=0, outline=0.3)
    cv.add('#4a6ad0', blur(ell(cx, bot, 0.16, 0.05), 0.03) * 0.4)
    piers = union(rect(cx - r1, cy, cx - r0, bot), rect(cx + r0, cy, cx + r1, bot))
    cv.shape(piers, sand, bevel=0.02, gloss=0.2, shadow=0.35)
    cv.over('#7a5420', union(courses(cx - r1, cy + 0.04, cx - r0, bot, 0.07, 0.08, 0.008),
                             courses(cx + r0, cy + 0.04, cx + r1, bot, 0.07, 0.08, 0.008)) * piers * 0.7)
    cv.shape(union(rect(cx - r1 - 0.02, cy - 0.005, cx - r0 + 0.01, cy + 0.04), rect(cx + r0 - 0.01, cy - 0.005, cx + r1 + 0.02, cy + 0.04)),
             lighten(sand, 0.15), bevel=0.012, shadow=0.25)
    vous(cv, cx, cy, r0, r1, 9, sand, joint='#6a4618', key=key, keyk=1.09, bevel=0.022, jw=0.010)
    cv.flat(sub(pie(cx, cy, r0 + 0.02, 180, 360), ell(cx, cy, r0)) * (XN > cx), '#1a2a5a', 0.3)
    cv.shape(rect(cx - r1 - 0.05, bot, cx + r1 + 0.05, bot + 0.045), darken(sand, 0.1), bevel=0.012, shadow=0.3)
    return fin(cv, 'azure')


def hz_tech_qanats():
    cv = Canvas(7104)
    K.parchment(cv, '#e8d6a6')
    x0, x1, xo, ybot = 0.09, 0.91, 0.78, 0.87
    surf = lambda x: 0.30 + (min(x, xo) - x0) / (xo - x0) * 0.36 + (0.02 if x > xo else 0.0) * (x - xo) / (x1 - xo)
    tun = lambda x: 0.62 + (x - x0) / (xo - x0) * 0.06
    # distant mountains, where the water comes from
    rx_ = np.linspace(0.07, 0.62, 30)
    rpts = [(x, 0.33 - 0.12 * math.exp(-((x - 0.22) / 0.16) ** 2) - 0.025 * abs(math.sin(x * 38)) + 0.08 * max(0.0, x - 0.40) / 0.22) for x in rx_]
    cv.shape(poly([(0.07, 0.45)] + rpts + [(0.62, 0.45)]), vgrad('#c8b098', '#9a8068', 0.18, 0.42), bevel=0.012, shadow=0, outline=0.3, gloss=0.05)
    xs = np.linspace(x0, x1, 40)
    earth = poly([(x0, ybot)] + [(x, surf(x)) for x in xs] + [(x1, ybot)])
    cv.shape(earth, vgrad('#b07a4a', '#6a4426', 0.3, ybot), bevel=0.018, gloss=0.1, shadow=0.35)
    texture(cv, earth, 0.15, 14)
    strata = [[(x, surf(x) + 0.10 + 0.08 * j + 0.012 * math.sin(x * 23 + j)) for x in xs] for j in range(3)]
    cv.over('#2a160a', lines(strata, 0.008) * earth * 0.5)
    sandm = inter(earth, poly([(x, surf(x) - 0.01) for x in xs] + [(x, surf(x) + 0.045) for x in xs[::-1]]))
    cv.shape(sandm, '#e2b46a', bevel=0.01, shadow=0, outline=0, gloss=0.15)
    # the sloping tunnel and its thin line of water
    tpts = [(x0 - 0.02, tun(x0)), (xo, tun(xo))]
    cv.shape(line(tpts, 0.06, round_caps=False) * earth, '#0c0603', bevel=0.012, depth=-1, shadow=0, outline=0.4)
    cv.shape(line([(x0, tun(x0) + 0.013), (xo, tun(xo) + 0.013), (xo + 0.03, surf(xo) + 0.01), (x1 - 0.01, surf(x1) - 0.004)], 0.018),
             '#3cb4ff', bevel=0.006, gloss=0.8, shadow=0, outline=0.3, ow=0.006)
    # vertical shafts with spoil mounds round their mouths
    for x in (0.18, 0.33, 0.48, 0.63):
        ys = surf(x)
        cv.shape(rect(x - 0.021, ys, x + 0.021, tun(x)) * earth, '#0c0603', bevel=0.006, depth=-1, shadow=0, outline=0.4)
        mound = sub(ell(x, ys + 0.004, 0.06, 0.032) * (YN < ys + 0.006), rect(x - 0.021, ys - 0.05, x + 0.021, ys + 0.05))
        cv.shape(mound, '#ecc27a', bevel=0.012, gloss=0.2, shadow=0.25, outline=0.5)
    cv.shape(ell(0.86, surf(0.86) + 0.002, 0.05, 0.016), '#3cb4ff', bevel=0.006, gloss=0.6, shadow=0, outline=0.3)
    return fin(cv, 'azure')


def hz_tech_canal_locks():
    cv = Canvas(7105)
    K.parchment(cv, '#e0d4ac')
    wl, wr, ww = 0.33, 0.67, 0.11
    g1, g2 = 0.27, 0.73      # gate hinge lines (upstream at the top)
    apex = 0.07
    up = poly([(wl, 0.0), (wr, 0.0), (wr, g1), (0.5, g1 - apex), (wl, g1)])
    ch = poly([(wl, g1), (0.5, g1 - apex), (wr, g1), (wr, g2), (0.5, g2 - apex), (wl, g2)])
    lo = poly([(wl, g2), (0.5, g2 - apex), (wr, g2), (wr, 1.0), (wl, 1.0)])
    cv.over('#5ab0e8', up)
    cv.over('#2f84c8', ch)
    cv.over('#1c5a9a', lo)
    texture(cv, union(up, ch, lo), 0.12, 16)
    cv.add('#ffffff', lines([((0.38, y), (0.45, y + 0.01)) for y in (0.08, 0.40, 0.55, 0.86)] +
                            [((0.55, y + 0.03), (0.62, y + 0.035)) for y in (0.12, 0.47, 0.90)], 0.008) * 0.35)
    cv.add('#ffffff', blur(line([(wl, g2 + 0.01), (0.5, g2 - apex + 0.012), (wr, g2 + 0.01)], 0.012), 0.006) * 0.6)
    walls = union(rect(wl - ww, -0.02, wl, 1.02), rect(wr, -0.02, wr + ww, 1.02))
    cv.shape(walls, '#b4553a', bevel=0.014, gloss=0.15, shadow=0.3)
    cv.over('#5a2414', union(courses(wl - ww, 0.0, wl, 1.0, 0.04, 0.055, 0.007),
                             courses(wr, 0.0, wr + ww, 1.0, 0.04, 0.055, 0.007)) * walls * 0.55)
    cv.shape(union(rect(wl - 0.022, -0.02, wl, 1.02), rect(wr, -0.02, wr + 0.022, 1.02)), '#e6dcc4', bevel=0.008, shadow=0, outline=0.4)
    timber = '#3a2416'
    for g in (g1, g2):
        leaves = lines([((wl, g), (0.5, g - apex)), ((wr, g), (0.5, g - apex))], 0.034)
        beams = lines([((wl, g), (wl - 0.17, g + 0.068)), ((wr, g), (wr + 0.17, g + 0.068))], 0.026)
        cv.shape(leaves, timber, bevel=0.01, gloss=0.25, shadow=0.4)
        cv.shape(beams, '#5a3a22', bevel=0.008, gloss=0.25, shadow=0.4)
        cv.shape(ells([(wl, g, 0.018, 0.018), (wr, g, 0.018, 0.018)]), '#20140c', bevel=0.006, shadow=0, outline=0.4)
    return fin(cv, 'azure')


def hz_tech_elevators():
    cv = Canvas(7106)
    K.interior(cv, '#c4a878', '#f8ecca', 0.5, 0.42)
    iron, brass = '#26262c', '#d9a93c'
    teeth = Z()
    for y in np.arange(0.08, 0.93, 0.05):
        teeth = union(teeth, poly([(0.225, y), (0.262, y + 0.04), (0.225, y + 0.05)]),
                      poly([(0.775, y), (0.738, y + 0.04), (0.775, y + 0.05)]))
    rails = union(rect(0.15, 0.04, 0.23, 0.96), rect(0.77, 0.04, 0.85, 0.96), teeth)
    cv.shape(rails, iron, bevel=0.014, gloss=0.5, shadow=0.35)
    # pulley at the top and the hoisting rope
    cv.shape(rect(0.13, 0.115, 0.87, 0.155), iron, bevel=0.01, gloss=0.4, shadow=0.3)
    cv.shape(ell(0.5, 0.135, 0.075), brass, bevel=0.02, gloss=0.6, shadow=0.3)
    cv.over('#7a5a1c', union(ring(0.5, 0.135, 0.05, 0.05, 0.01), lines([((0.45, 0.135), (0.55, 0.135)), ((0.5, 0.085), (0.5, 0.185))], 0.009)) * 0.8)
    cv.shape(ell(0.5, 0.135, 0.018), iron, bevel=0.006, shadow=0, outline=0.4)
    cv.shape(line([(0.5, 0.21), (0.5, 0.33)], 0.026, round_caps=False), '#9a7440', bevel=0.008, shadow=0.2, outline=0.5)
    cv.over('#5a4020', lines([((0.49, y), (0.51, y + 0.012)) for y in np.arange(0.215, 0.33, 0.02)], 0.006) * 0.8)
    # Otis's wagon spring above the crosshead
    cv.shape(arc(0.5, 0.40, 0.21, 0.07, 195, 345, 0.02), brass, bevel=0.006, gloss=0.6, shadow=0.25, outline=0.5)
    # the open cage
    frame = union(rect(0.25, 0.36, 0.75, 0.41), rect(0.25, 0.78, 0.75, 0.84), rect(0.27, 0.36, 0.31, 0.84), rect(0.69, 0.36, 0.73, 0.84))
    cv.flat(rect(0.31, 0.41, 0.69, 0.78), '#6a5030', 0.25)
    bars = rects([(x - 0.009, 0.41, x + 0.009, 0.78) for x in (0.385, 0.46, 0.54, 0.615)])
    cv.shape(bars, iron, bevel=0.006, gloss=0.4, shadow=0.25, outline=0.4)
    cv.shape(lines([((0.31, 0.60), (0.69, 0.60))], 0.014), iron, bevel=0.005, gloss=0.4, shadow=0.2, outline=0.4)
    cv.shape(frame, iron, bevel=0.012, gloss=0.5, shadow=0.35)
    cv.shape(rects([(0.29, 0.355, 0.33, 0.415), (0.67, 0.355, 0.71, 0.415), (0.29, 0.775, 0.33, 0.845), (0.67, 0.775, 0.71, 0.845)]),
             brass, bevel=0.006, gloss=0.6, shadow=0, outline=0.4)
    # safety pawls reaching into the toothed rails
    pawls = union(poly([(0.25, 0.37), (0.20, 0.425), (0.215, 0.44), (0.27, 0.40)]),
                  poly([(0.75, 0.37), (0.80, 0.425), (0.785, 0.44), (0.73, 0.40)]))
    cv.shape(pawls, brass, bevel=0.006, gloss=0.7, shadow=0.3, outline=0.5)
    cv.shape(ell(0.5, 0.385, 0.022), brass, bevel=0.006, gloss=0.6, shadow=0, outline=0.5)
    return fin(cv, 'azure')


def hz_tech_earthquake_engineering():
    cv = Canvas(7107)
    cv.fill(vgrad('#eef3f6', '#a6b8c8'))
    cv.over('#8aa6c0', lines([((x, 0.0), (x, 1.0)) for x in np.arange(0.0, 1.01, 0.1)] +
                             [((0.0, y), (1.0, y)) for y in np.arange(0.0, 1.01, 0.1)], 0.004) * 0.35)
    # the seismograph trace behind the tower
    pts = []
    rng = cv.rng
    for i, x in enumerate(np.arange(0.07, 0.94, 0.022)):
        A = 0.012 + 0.17 * math.exp(-((x - 0.5) / 0.17) ** 2) * rng.uniform(0.6, 1.0)
        pts.append((x, 0.40 + A * (1 if i % 2 else -1)))
    cv.shape(lines([pts], 0.017), '#d8262a', bevel=0, shadow=0.12, outline=0.3, ow=0.006)
    # ground with waves
    xs = np.linspace(XMIN - 0.05, XMAX + 0.05, 60)
    gm = poly([(x, 0.825 + 0.012 * math.sin(x * 30)) for x in xs] + [(XMAX + 0.05, 1.05), (XMIN - 0.05, 1.05)])
    cv.shape(gm, '#7a6a58', bevel=0.012, gloss=0.1, shadow=0.2)
    cv.over('#3a2e22', lines([[(x, y0 + 0.012 * math.sin(x * 30 + ph)) for x in xs] for (y0, ph) in ((0.87, 1.2), (0.92, 2.4))], 0.012) * gm * 0.8)
    # foundation, bearing pads, base slab
    cv.shape(rect(0.27, 0.79, 0.73, 0.83), '#9aa0a8', bevel=0.008, shadow=0.3)
    for x in (0.355, 0.5, 0.645):
        pad = rrect(x - 0.052, 0.735, x + 0.052, 0.792, 0.016)
        cv.shape(pad, '#1a1a1e', bevel=0.012, gloss=0.4, shadow=0.3)
        cv.over('#7a8490', lines([((x - 0.045, y), (x + 0.045, y)) for y in (0.752, 0.766, 0.78)], 0.005) * pad * 0.8)
    cv.shape(rect(0.29, 0.69, 0.71, 0.737), '#b8c0c8', bevel=0.01, gloss=0.3, shadow=0.3)
    # the slim tower
    tw = rect(0.40, 0.12, 0.58, 0.69)
    sd = poly([(0.58, 0.12), (0.635, 0.095), (0.635, 0.67), (0.58, 0.69)])
    cv.shape(union(tw, sd), '#4a7cae', bevel=0.004, gloss=0.2, shadow=0.35)
    cv.shape(sd, '#2f5680', bevel=0.004, shadow=0, outline=0, gloss=0.1)
    cv.shape(poly([(0.40, 0.12), (0.58, 0.12), (0.635, 0.095), (0.455, 0.095)]), '#8ab4dc', bevel=0.004, shadow=0, outline=0.3)
    floors = [((0.40, y), (0.58, y)) for y in np.arange(0.17, 0.69, 0.057)]
    cv.over('#1e3a5a', lines(floors, 0.009) * tw * 0.8)
    cv.over('#9ccaf0', lines([((0.40, 0.17), (0.58, 0.40)), ((0.58, 0.17), (0.40, 0.40)), ((0.40, 0.40), (0.58, 0.63)), ((0.58, 0.40), (0.40, 0.63))], 0.010) * tw * 0.6)
    return fin(cv, 'azure')


# ============================================================== ordinary buildings
def hz_covered_drains():
    cv = Canvas(7108)
    hz = 0.36
    cv.fill(vgrad('#6fa6d8', '#dbe8ee', 0.0, 0.2))
    # a row of plain brick houses closing the street
    for (a, b, t, c) in ((XMIN - 0.05, 0.26, 0.12, '#b86a44'), (0.26, 0.58, 0.16, '#c47a50'), (0.58, 0.80, 0.10, '#aa6040'),
                         (0.80, XMAX + 0.05, 0.14, '#bd7048')):
        m = rect(a, t, b, hz + 0.01)
        cv.shape(m, c, bevel=0.01, shadow=0.2, gloss=0.1)
        cv.over(darken(c, 0.35), courses(a, t + 0.02, b, hz, 0.03, 0.07, 0.004) * m * 0.35)
    cv.shape(rects([(0.12, 0.25, 0.17, hz), (0.40, 0.27, 0.45, hz), (0.68, 0.22, 0.72, 0.28)]), '#3a2418', bevel=0, shadow=0, outline=0.3)
    # the sandy street
    cv.over(vgrad('#e6cc92', '#c49a5e', hz, 1.0), band(hz, 1.02))
    texture(cv, band(hz, 1.02), 0.18, 16)
    vp = 0.5
    lerp = lambda a, b, y: a + (b - a) * (y - hz) / (1.0 - hz)
    xo_l = lambda y: lerp(vp - 0.03, 0.18, y)
    xi_l = lambda y: lerp(vp - 0.012, 0.33, y)
    xi_r = lambda y: lerp(vp + 0.012, 0.67, y)
    xo_r = lambda y: lerp(vp + 0.03, 0.82, y)
    y0, yc, y1 = hz + 0.01, 0.60, 1.02
    curbs = union(poly([(xo_l(y0), y0), (xi_l(y0), y0), (xi_l(y1), y1), (xo_l(y1), y1)]),
                  poly([(xi_r(y0), y0), (xo_r(y0), y0), (xo_r(y1), y1), (xi_r(y1), y1)]))
    cv.shape(curbs, '#b65a3a', bevel=0.008, gloss=0.15, shadow=0.25)
    ys = [hz + 0.64 / z for z in np.arange(1.0, 30.0, 0.22)]
    cv.over('#5a2414', lines([((xo_l(y), y), (xi_l(y), y)) for y in ys] + [((xi_r(y), y), (xo_r(y), y)) for y in ys], 0.006) * curbs * 0.6)
    # the open stretch: inner walls and slate-blue water
    inner = poly([(xi_l(yc), yc), (xi_r(yc), yc), (xi_r(y1), y1), (xi_l(y1), y1)])
    cv.shape(inner, '#5a2a1c', bevel=0, shadow=0, outline=0.5)
    wat = poly([(xi_l(yc) + 0.03, yc + 0.03), (xi_r(yc) - 0.03, yc + 0.03), (xi_r(y1) - 0.05, y1), (xi_l(y1) + 0.05, y1)])
    water(cv, wat, '#6a8aa8', '#2c4660', yc, 1.0, k=0.45, freq=70)
    # the covered stretch: flat brick covers lying across the channel
    covers = poly([(xo_l(y0) + 0.005, y0), (xo_r(y0) - 0.005, y0), (xo_r(yc) - 0.02, yc), (xo_l(yc) + 0.02, yc)])
    cv.shape(covers, '#d07a52', bevel=0.008, gloss=0.2, shadow=0.35)
    cv.over('#5a2414', lines([((xo_l(y) + 0.01, y), (xo_r(y) - 0.01, y)) for y in ys if y < yc] +
                             [((vp, y0), (vp, yc))], 0.006) * covers * 0.7)
    cv.shape(rect(xo_l(yc), yc - 0.004, xo_r(yc), yc + 0.012), '#7a3220', bevel=0, shadow=0, outline=0.3)
    # covers lifted away: one propped on the curb, one lying on the sand
    s1 = rot(rect(0.70, 0.62, 0.92, 0.70), -24, 0.81, 0.66)
    cv.shape(s1, '#d07a52', bevel=0.012, gloss=0.2, shadow=0.45)
    cv.over('#5a2414', rot(lines([((0.81, 0.62), (0.81, 0.70))], 0.006), -24, 0.81, 0.66) * 0.6)
    s2 = rot(rect(0.08, 0.78, 0.30, 0.86), 14, 0.19, 0.82)
    cv.shape(s2, '#c86e48', bevel=0.012, gloss=0.2, shadow=0.45)
    cv.over('#5a2414', rot(lines([((0.19, 0.78), (0.19, 0.86))], 0.006), 14, 0.19, 0.82) * 0.6)
    return fin(cv, 'bronze')


def hz_lime_kiln():
    cv = Canvas(7109)
    K.sky(cv, 'day', horizon=0.62, clouds=0.3)
    K.hills(cv, 0.56, '#7f9a6a', 0.03)
    hill = poly([(XMIN - 0.05, 0.86), (0.10, 0.70), (0.30, 0.52), (0.62, 0.40), (0.85, 0.34), (XMAX + 0.05, 0.30), (XMAX + 0.05, 1.05), (XMIN - 0.05, 1.05)])
    cv.shape(hill, vgrad('#7aa04a', '#3e6a2a', 0.3, 1.0), bevel=0.02, gloss=0.05, shadow=0.2)
    texture(cv, hill, 0.2, 14)
    stone = '#a8a298'
    face = poly([(0.14, 0.92), (0.74, 0.92), (0.68, 0.42), (0.20, 0.42)])
    cv.shape(face, stone, bevel=0.02, gloss=0.15, shadow=0.4)
    texture(cv, face, 0.25, 22)
    cv.over('#4a443c', courses(0.12, 0.42, 0.76, 0.92, 0.06, 0.09, 0.008, cv.rng, 0.25) * face * 0.6)
    cv.shape(rect(0.17, 0.38, 0.71, 0.43), lighten(stone, 0.15), bevel=0.01, shadow=0.3)
    # the charging mouth on top, smoking
    cv.shape(ell(0.44, 0.385, 0.13, 0.03), '#2a2420', bevel=0, shadow=0, outline=0.5)
    cv.glow(ell(0.44, 0.385, 0.08, 0.02), '#ff9a40', 0.03, 0.6)
    plume(cv, [(0.43, 0.32, 0.075), (0.38, 0.23, 0.09), (0.30, 0.15, 0.095), (0.20, 0.11, 0.08), (0.52, 0.27, 0.06)], '#f6f6f2')
    # the draw arch with its fire
    mouth = union(rect(0.355, 0.70, 0.525, 0.92), ell(0.44, 0.70, 0.085))
    cv.shape(sub(ell(0.44, 0.70, 0.125), rect(0, 0.70, 1, 1)), lighten(stone, 0.12), bevel=0.012, shadow=0.2)
    cv.shape(mouth, '#160a06', bevel=0.012, depth=-1, shadow=0, outline=0.6)
    cv.glow(mouth, '#ff7a1a', 0.05, 1.0)
    K.flame(cv, 0.44, 0.92, 0.17)
    # path and a stack of firewood
    cv.shape(poly([(XMIN - 0.05, 0.92), (XMAX + 0.05, 0.92), (XMAX + 0.05, 1.05), (XMIN - 0.05, 1.05)]), '#8a6a44', bevel=0.01, shadow=0.2)
    cv.shape(ells([(0.80 + 0.045 * i, 0.89 - 0.04 * j, 0.024, 0.024) for j in range(2) for i in range(3 - j)]), '#8a5a30', bevel=0.01, shadow=0.3)
    cv.over('#d8b080', ells([(0.80 + 0.045 * i, 0.89 - 0.04 * j, 0.01, 0.01) for j in range(2) for i in range(3 - j)]) * 0.8)
    return fin(cv, 'bronze')


def hz_plasterers_workshop():
    cv = Canvas(7110)
    cv.fill(full3('#b0573a'))
    texture(cv, rect(-1, -1, 2, 2), 0.18, 20)
    cv.over('#e8c8a8', courses(XMIN, 0.0, XMAX, 1.0, 0.065, 0.14, 0.012) * 0.55)
    # the plastered half, its edge ragged
    n = noise(cv.rng, 10, 3)
    edge = 0.38 + YN * 0.25 + (n - 0.5) * 0.10
    pm = np.clip((XN - edge) * 80, 0, 1).astype(np.float32)
    cv.shape(pm, '#f2eee4', bevel=0.012, gloss=0.1, shadow=0.35, outline=0.4)
    texture(cv, pm, 0.08, 30)
    cv.add('#ffffff', pm * np.clip(1 - (XN - edge) * 3, 0, 1) * 0.15)
    # the hawk: square board seen from above, with its handle below
    cv.shape(line([(0.34, 0.70), (0.31, 0.95)], 0.07), '#8a5a30', bevel=0.02, gloss=0.3, shadow=0.4)
    board = poly([(0.08, 0.60), (0.40, 0.48), (0.60, 0.62), (0.28, 0.76)])
    cv.shape(shift(board, 0.0, 0.016), '#5a6068', bevel=0.004, shadow=0.45, outline=0.6)
    cv.shape(board, '#b8c0c8', bevel=0.016, gloss=0.5, shadow=0, outline=0.6)
    blob = union(ell(0.33, 0.58, 0.13, 0.065), ell(0.29, 0.555, 0.07, 0.05), ell(0.38, 0.56, 0.06, 0.045))
    cv.shape(blob, '#fbfaf4', bevel=0.04, depth=1.4, gloss=0.35, shadow=0.35, outline=0.5)
    # the trowel: flat steel blade, wooden handle on a post
    blade_m = rot(rrect(0.50, 0.70, 0.92, 0.84, 0.03), 18, 0.71, 0.77)
    cv.shape(blade_m, '#9aa4ae', bevel=0.014, gloss=0.7, shadow=0.45, outline=0.6)
    cv.flat(rot(rect(0.50, 0.80, 0.70, 0.84), 18, 0.71, 0.77) * blade_m, '#fbfaf4', 0.9)
    cv.shape(line([(0.74, 0.74), (0.74, 0.66)], 0.02), '#5a6068', bevel=0.004, shadow=0.2, outline=0.5)
    cv.shape(line([(0.60, 0.69), (0.86, 0.60)], 0.05), '#a8743c', bevel=0.016, gloss=0.4, shadow=0.35)
    return fin(cv, 'bronze')


def hz_vault_builders_yard():
    cv = Canvas(7111)
    K.sky(cv, 'dawn', ground='#c0a272', horizon=0.84, clouds=0.25)
    pale, honey = '#e8dfc8', '#d9a04e'
    cx, cy, r0, r1, bot = 0.5, 0.58, 0.21, 0.32, 0.86
    piers = union(rect(cx - r1, cy, cx - r0, bot), rect(cx + r0, cy, cx + r1, bot))
    cv.shape(piers, pale, bevel=0.016, gloss=0.2, shadow=0.35)
    cv.over('#6a5a40', union(courses(cx - r1, cy, cx - r0, bot, 0.065, 0.075, 0.008),
                             courses(cx + r0, cy, cx + r1, bot, 0.065, 0.075, 0.008)) * piers * 0.6)
    # the timber centering
    tim = Z()
    tim = union(tim, arc(cx, cy, r0 - 0.018, r0 - 0.018, 180, 360, 0.034))
    tim = union(tim, rect(cx - r0 + 0.005, cy - 0.01, cx + r0 - 0.005, cy + 0.025))
    tim = union(tim, lines([((cx, cy), (cx + (r0 - 0.03) * math.cos(math.radians(a)), cy + (r0 - 0.03) * math.sin(math.radians(a))))
                            for a in (215, 250, 290, 325)] + [((cx, cy), (cx, cy - r0 + 0.03))], 0.02))
    props = lines([((cx - 0.13, cy + 0.02), (cx - 0.13, bot)), ((cx + 0.13, cy + 0.02), (cx + 0.13, bot)),
                   ((cx - 0.13, bot - 0.08), (cx + 0.13, cy + 0.08))], 0.024)
    cv.shape(props, darken(honey, 0.15), bevel=0.006, gloss=0.2, shadow=0.3)
    cv.shape(tim, honey, bevel=0.01, gloss=0.35, shadow=0.35)
    cv.shape(rects([(cx - 0.155, bot - 0.02, cx - 0.105, bot), (cx + 0.105, bot - 0.02, cx + 0.155, bot)]), '#8a5a2a', bevel=0.004, shadow=0.2)
    # half-built ring of voussoirs
    vous(cv, cx, cy, r0, r1, 11, pale, joint='#5a4a34', key='#f8f2e2', keyk=1.0, bevel=0.018, jw=0.009, idx=[0, 1, 2, 3, 4, 8, 9, 10])
    # mason's mallet resting on the tie beam
    cv.shape(line([(cx - 0.08, cy - 0.04), (cx + 0.12, cy - 0.10)], 0.028), '#ecc080', bevel=0.008, gloss=0.4, shadow=0.4)
    head = rrect(cx - 0.18, cy - 0.085, cx - 0.06, cy - 0.01, 0.012)
    cv.shape(head, '#4a5058', bevel=0.016, gloss=0.7, shadow=0.45)
    # cut stones waiting in the yard
    if WIDE:
        for x in (-0.15, 1.05):
            cv.shape(rect(x, bot - 0.06, x + 0.12, bot), pale, bevel=0.01, shadow=0.35)
    cv.shape(rect(0.80, bot - 0.06, 0.90, bot), pale, bevel=0.01, shadow=0.35)
    cv.shape(rect(0.10, bot - 0.05, 0.18, bot), darken(pale, 0.06), bevel=0.01, shadow=0.35)
    return fin(cv, 'bronze')


def hz_qanat_channel():
    cv = Canvas(7112)
    K.sky(cv, 'noon', horizon=0.44, clouds=0.15)
    ridge(cv, 0.45, '#a8887a', amp=0.10, scale=6, phase=0.4)
    K.land(cv, '#dcb06a', 0.44, haze_col='#f3d9a0', haze=0.4)
    # green fields fed by the water, bottom right
    fields = poly([(0.36, 1.05), (0.60, 0.80), (XMAX + 0.05, 0.74), (XMAX + 0.05, 1.05)])
    cv.shape(fields, vgrad('#7ab84a', '#3e7a2a', 0.74, 1.0), bevel=0.01, shadow=0.15, gloss=0.05)
    cv.over('#2e5a1e', lines([((0.62 + 0.08 * i, 0.80), (0.42 + 0.16 * i, 1.04)) for i in range(6)], 0.008) * fields * 0.5)
    for (x, y, r) in ((0.80, 0.74, 0.04), (0.90, 0.73, 0.035), (0.70, 0.76, 0.03)):
        canopy(cv, x, y, r, '#3e7a32', n=5)
    # the line of shaft mounds receding to the hills
    for i in range(8):
        t = i / 7.0
        x = 0.14 + 0.30 * t ** 1.2
        y = 0.465 + 0.20 * t ** 1.7
        s = 0.012 + 0.045 * t ** 1.4
        _mound(cv, x, y, s, col='#b88452')
    # the arched outlet and the bright stream
    cv.shape(ell(0.52, 0.80, 0.16, 0.08) * (YN < 0.82), '#c8955a', bevel=0.02, shadow=0.3)
    st = rect(0.43, 0.70, 0.61, 0.81)
    cv.shape(st, '#b8a890', bevel=0.012, gloss=0.2, shadow=0.3)
    cv.over('#5a4a3a', courses(0.43, 0.70, 0.61, 0.81, 0.035, 0.06, 0.006) * st * 0.6)
    hole = union(rect(0.49, 0.75, 0.55, 0.81), ell(0.52, 0.75, 0.03))
    cv.shape(hole, '#120a06', bevel=0.006, depth=-1, shadow=0, outline=0.5)
    sm = blade([(0.52, 0.80), (0.55, 0.87), (0.62, 0.93), (0.72, 1.0), (0.78, 1.06)], 0.05, 0.12)
    cv.shape(sm, '#3a9ee6', bevel=0.012, gloss=0.6, shadow=0.15, outline=0.45)
    cv.add('#ffffff', lines([((0.54, 0.85), (0.56, 0.88)), ((0.62, 0.93), (0.66, 0.95)), ((0.70, 0.99), (0.74, 1.0))], 0.008) * sm * 0.8)
    return fin(cv, 'bronze')


def hz_stepwell():
    cv = Canvas(7113)
    pink = '#d8a088'
    cv.fill(full3(lighten(pink, 0.2)))
    texture(cv, rect(-1, -1, 2, 2), 0.1, 30)
    a = [0.44, 0.37, 0.30, 0.235, 0.17, 0.11]
    c = 0.5
    for k in range(len(a) - 1):
        ao, ai = a[k], a[k + 1]
        dk = 1.0 - 0.13 * k
        col = darken(pink, 0.1 * k)
        sides = {
            'top': poly([(c - ao, c - ao), (c + ao, c - ao), (c + ai, c - ai), (c - ai, c - ai)]),
            'left': poly([(c - ao, c - ao), (c - ai, c - ai), (c - ai, c + ai), (c - ao, c + ao)]),
            'bottom': poly([(c - ai, c + ai), (c + ai, c + ai), (c + ao, c + ao), (c - ao, c + ao)]),
            'right': poly([(c + ai, c - ai), (c + ao, c - ao), (c + ao, c + ao), (c + ai, c + ai)]),
        }
        for nm, m in sides.items():
            lit = nm in ('bottom', 'right')
            cv.shape(m, lighten(col, 0.15) if lit else darken(col, 0.3), bevel=0.006, gloss=0.1, shadow=0, outline=0.5, ow=0.008)
        # zig-zag flights: triangles along each side, alternately lit
        mtri = int(round(2 * ao / 0.085))
        tri_l, tri_d = Z(), Z()
        for side in ('top', 'bottom', 'left', 'right'):
            for i in range(mtri):
                f0, f1 = i / mtri, (i + 1) / mtri
                fm = (f0 + f1) / 2
                if side in ('top', 'bottom'):
                    yo = c - ao if side == 'top' else c + ao
                    yi = c - ai if side == 'top' else c + ai
                    p0 = (c - ao + 2 * ao * f0, yo)
                    p1 = (c - ao + 2 * ao * f1, yo)
                    pm_ = (c - ai + 2 * ai * fm, yi)
                else:
                    xo_ = c - ao if side == 'left' else c + ao
                    xi_ = c - ai if side == 'left' else c + ai
                    p0 = (xo_, c - ao + 2 * ao * f0)
                    p1 = (xo_, c - ao + 2 * ao * f1)
                    pm_ = (xi_, c - ai + 2 * ai * fm)
                t = poly([p0, p1, pm_])
                if i % 2:
                    tri_l = union(tri_l, t)
                else:
                    tri_d = union(tri_d, t)
        cv.mul(tri_d * 0.9, 0.35)
        cv.add('#fff0e0', tri_l * 0.18)
        cv.mul(rect(c - ao, c - ao, c + ao, c + ao) * (1 - rect(c - ai, c - ai, c + ai, c + ai)), 0.06 * k)
    # the green water at the bottom
    wm = rect(c - a[-1], c - a[-1], c + a[-1], c + a[-1])
    cv.shape(wm, vgrad('#1e4a36', '#2f7a58', c - a[-1], c + a[-1]), bevel=0.01, depth=-1, shadow=0, outline=0.6)
    cv.add('#bfffe0', lines([((c - 0.06, c - 0.02), (c + 0.02, c - 0.03)), ((c - 0.02, c + 0.04), (c + 0.07, c + 0.03))], 0.01) * 0.35)
    # the rim's shadow falling into the pit from the top-left
    sh = union(rect(c - a[0], c - a[0], c + a[0], c - a[0] + 0.05), rect(c - a[0], c - a[0], c - a[0] + 0.05, c + a[0]))
    cv.mul(blur(sh * rect(c - a[0], c - a[0], c + a[0], c + a[0]), 0.01), 0.35)
    return fin(cv, 'bronze')


def hz_canal_basin():
    cv = Canvas(7114)
    K.sky(cv, 'day', horizon=0.66, clouds=0.3)
    K.hills(cv, 0.60, '#7aa070', 0.03)
    for (x, r) in ((0.08, 0.06), (0.20, 0.05), (0.30, 0.055)):
        canopy(cv, x, 0.58, r, '#4a7a3a', n=5)
    if WIDE:
        for (x, r) in ((-0.15, 0.06), (-0.05, 0.05)):
            canopy(cv, x, 0.58, r, '#4a7a3a', n=5)
    # the warehouse
    brick = '#a44e36'
    fx0, fx1, top, qb = 0.40, 0.86, 0.20, 0.69
    cv.shape(poly([(fx0 - 0.01, top + 0.005), (fx0 + 0.04, top - 0.07), (fx1 - 0.04, top - 0.07), (fx1 + 0.01, top + 0.005)]), '#4a5058', bevel=0.012, shadow=0.3)
    fac = rect(fx0, top, fx1, qb)
    cv.shape(fac, brick, bevel=0.012, gloss=0.15, shadow=0.35)
    cv.over('#5a2414', courses(fx0, top, fx1, qb, 0.03, 0.06, 0.004) * fac * 0.3)
    sd = poly([(fx1, top), (fx1 + 0.06, top - 0.02), (fx1 + 0.06, qb - 0.01), (fx1, qb)])
    cv.shape(sd, darken(brick, 0.3), bevel=0.006, shadow=0, outline=0.4)
    wins = []
    for row in range(4):
        y = top + 0.04 + row * 0.115
        for x in (fx0 + 0.04, fx0 + 0.12, fx1 - 0.16, fx1 - 0.08):
            wins.append((x, y, x + 0.05, y + 0.065))
    wm = rects(wins)
    cv.shape(wm, '#28303a', bevel=0.004, shadow=0, outline=0.3)
    cv.over('#f0e6d0', union(*[ring(x0_ / 2 + x1_ / 2, y0_ + 0.004, 0.026, 0.012, 0.008) * (YN < y0_ + 0.004) for (x0_, y0_, x1_, y1_) in wins]) * 0.9)
    # hoist doors stacked in the middle bay and the projecting hoist beam
    hx = (fx0 + fx1) / 2
    cv.shape(rects([(hx - 0.035, top + 0.03 + r * 0.115, hx + 0.035, top + 0.115 + r * 0.115) for r in range(4)]), '#6a4a2a', bevel=0.006, shadow=0, outline=0.5)
    cv.shape(line([(hx, top - 0.01), (hx + 0.11, top - 0.02)], 0.022), '#3a2a1a', bevel=0.004, shadow=0.3)
    cv.shape(line([(hx + 0.10, top - 0.01), (hx + 0.10, top + 0.16)], 0.007), '#d8c8a0', bevel=0, shadow=0.1, outline=0.4)
    cv.shape(ell(hx + 0.10, top + 0.19, 0.03, 0.035), '#d8c49a', bevel=0.012, gloss=0.2, shadow=0.3)
    # quay and water
    cv.shape(band(qb - 0.005, 0.725), '#b8b0a0', bevel=0.008, shadow=0.3)
    wat = band(0.725, 0.92)
    water(cv, wat, '#3a6a4a', '#16301e', 0.72, 0.92, k=0.25, freq=80)
    # the narrow boat
    hull = poly([(0.08, 0.735), (0.86, 0.735), (0.92, 0.75), (0.86, 0.80), (0.10, 0.80), (0.07, 0.77)])
    cv.mul(blur(shift(hull, 0, 0.07), 0.02) * wat, 0.35)
    cv.shape(hull, '#1e1e24', bevel=0.01, gloss=0.4, shadow=0.3)
    cv.shape(rect(0.09, 0.738, 0.88, 0.758) * hull, '#c8302a', bevel=0.004, shadow=0, outline=0, gloss=0.3)
    cv.shape(rect(0.09, 0.758, 0.88, 0.772) * hull, '#2a52a8', bevel=0.004, shadow=0, outline=0, gloss=0.3)
    cab = rect(0.10, 0.66, 0.30, 0.74)
    cv.shape(cab, '#c8302a', bevel=0.01, gloss=0.3, shadow=0.3)
    cv.shape(rect(0.09, 0.65, 0.31, 0.67), '#2a52a8', bevel=0.004, shadow=0, outline=0.4)
    cv.shape(rects([(0.13, 0.685, 0.17, 0.72), (0.21, 0.685, 0.27, 0.72)]), '#2a52a8', bevel=0.004, shadow=0, outline=0.4)
    cv.add('#ffe040', ring(0.24, 0.703, 0.015, 0.012, 0.006) * 0.8)
    cargo = union(ell(0.42, 0.74, 0.11, 0.04), ell(0.62, 0.74, 0.10, 0.04), ell(0.78, 0.745, 0.07, 0.03)) * (YN < 0.745)
    cv.shape(cargo, '#2a2a2e', bevel=0.016, gloss=0.3, shadow=0.25)
    cv.shape(line([(0.09, 0.73), (0.05, 0.68)], 0.012), '#3a2a1a', bevel=0, shadow=0.2, outline=0.4)
    # towpath in the foreground with a mooring bollard
    tp = band(0.92, 1.05)
    cv.shape(tp, vgrad('#9a8a6a', '#6a5a40', 0.92, 1.0), bevel=0.01, shadow=0.3)
    cv.shape(band(0.915, 0.94), '#c8c0b0', bevel=0.006, shadow=0, outline=0.4)
    cv.shape(union(rect(0.66, 0.88, 0.70, 0.94), ell(0.68, 0.88, 0.025, 0.012)), '#2a2a2e', bevel=0.008, gloss=0.4, shadow=0.3)
    return fin(cv, 'bronze')


def hz_grain_elevator():
    cv = Canvas(7115)
    K.sky(cv, 'day', horizon=0.74, clouds=0.3)
    K.land(cv, '#e2b448', 0.74, haze_col='#f6e6b0', haze=0.3)
    cv.over('#b8862a', lines([((x, 0.74), (x + (x - 0.5) * 0.6, 1.02)) for x in np.arange(-0.3, 1.4, 0.06)], 0.006) * band(0.75, 1.1) * 0.5)
    red = '#a8322a'
    # lean-to annex, main bin house, side face
    cv.shape(poly([(0.10, 0.60), (0.27, 0.54), (0.27, 0.84), (0.10, 0.84)]), red, bevel=0.01, shadow=0.3, gloss=0.15)
    cv.shape(line([(0.08, 0.605), (0.28, 0.535)], 0.022), '#5a5a62', bevel=0.004, shadow=0.2)
    body = rect(0.27, 0.34, 0.60, 0.84)
    cv.shape(body, red, bevel=0.012, gloss=0.15, shadow=0.35)
    cv.over('#5a1a12', lines([((x, 0.34), (x, 0.84)) for x in np.arange(0.30, 0.60, 0.03)], 0.004) * body * 0.4)
    side = poly([(0.60, 0.34), (0.68, 0.31), (0.68, 0.82), (0.60, 0.84)])
    cv.shape(side, darken(red, 0.35), bevel=0.006, shadow=0, outline=0.4)
    cv.shape(poly([(0.26, 0.345), (0.60, 0.345), (0.68, 0.315), (0.34, 0.315)]), '#5a5a62', bevel=0.004, shadow=0.2)
    # headhouse with its gable
    hh = rect(0.36, 0.15, 0.53, 0.33)
    cv.shape(hh, red, bevel=0.01, gloss=0.15, shadow=0.35)
    cv.shape(poly([(0.53, 0.15), (0.58, 0.13), (0.58, 0.32), (0.53, 0.33)]), darken(red, 0.35), bevel=0.004, shadow=0, outline=0.4)
    cv.shape(poly([(0.335, 0.155), (0.445, 0.075), (0.555, 0.155)]), '#5a5a62', bevel=0.01, shadow=0.3)
    cv.shape(poly([(0.445, 0.075), (0.49, 0.06), (0.60, 0.135), (0.555, 0.155)]), '#44444c', bevel=0.004, shadow=0, outline=0.4)
    cv.shape(rects([(0.42, 0.20, 0.47, 0.26), (0.31, 0.42, 0.35, 0.48), (0.51, 0.42, 0.55, 0.48), (0.31, 0.60, 0.35, 0.66), (0.51, 0.60, 0.55, 0.66)]),
             '#f2ead8', bevel=0.004, shadow=0, outline=0.4)
    cv.shape(rect(0.39, 0.70, 0.48, 0.84), '#3a1a12', bevel=0.004, shadow=0, outline=0.5)
    # railway track and the wagon under the spout
    cv.shape(band(0.86, 0.885), '#6a5a4a', bevel=0.004, shadow=0.2)
    cv.shape(rects([(x, 0.855, x + 0.035, 0.89) for x in np.arange(XMIN, XMAX, 0.07)]), '#4a3020', bevel=0.003, shadow=0.2)
    cv.shape(union(band(0.858, 0.866), band(0.876, 0.884)), '#b8bcc4', bevel=0.003, gloss=0.6, shadow=0.2)
    car = rect(0.66, 0.64, 0.91, 0.82)
    cv.shape(car, '#5a4a40', bevel=0.012, gloss=0.2, shadow=0.35)
    cv.over('#2a201a', lines([((x, 0.64), (x, 0.82)) for x in np.arange(0.68, 0.91, 0.03)], 0.004) * car * 0.5)
    cv.shape(rect(0.65, 0.625, 0.92, 0.645), '#3a3030', bevel=0.004, shadow=0.2)
    cv.shape(ells([(0.70, 0.835, 0.024, 0.024), (0.75, 0.835, 0.024, 0.024), (0.83, 0.835, 0.024, 0.024), (0.88, 0.835, 0.024, 0.024)]), '#1a1a1e', bevel=0.008, gloss=0.4, shadow=0.2)
    # the sloping spout and grain pouring
    cv.shape(line([(0.64, 0.40), (0.79, 0.60)], 0.032), '#8a9098', bevel=0.01, gloss=0.5, shadow=0.35)
    cv.shape(blade([(0.79, 0.605), (0.80, 0.63)], 0.02, 0.035), '#f2c850', bevel=0.004, shadow=0, outline=0.3)
    return fin(cv, 'steel')


def hz_shake_table_laboratory():
    cv = Canvas(7116)
    K.interior(cv, '#182840', '#40648c', 0.5, 0.40)
    cv.over('#1a2a3e', band(0.0, 0.08))
    cv.shape(band(0.74, 1.05), vgrad('#6a7480', '#3a424c', 0.74, 1.0), bevel=0.006, shadow=0.2)
    cv.over('#2a323c', lines([((0.5 + (x - 0.5) * 0.35, 0.74), (x, 1.02)) for x in np.arange(-0.4, 1.5, 0.12)], 0.004) * band(0.74, 1.05) * 0.5)
    # reaction blocks
    box(cv, proj(0.07, 0.86, 0.3, 0.25), 0, 0.10, 0, 0.12, 0, 0.18, '#7a8490')
    box(cv, proj(0.81, 0.86, 0.3, 0.25), 0, 0.10, 0, 0.12, 0, 0.18, '#7a8490')
    # the platform
    P = proj(0.26, 0.86, 0.30, 0.25)
    fm, tm, sm = box(cv, P, 0, 0.42, 0, 0.30, 0, 0.07, '#8a96a4', top='#b4bec8')
    stripes = lines([((x, 0.79), (x + 0.03, 0.86)) for x in np.arange(0.22, 0.72, 0.045)], 0.016)
    cv.over('#f0c020', fm * 0.9)
    cv.over('#1a1a1e', stripes * fm * 0.9)
    # hydraulic rams
    for (xa, xb) in ((0.17, 0.27), (0.69, 0.81)):
        cv.shape(rrect(xa, 0.775, xb, 0.825, 0.02), '#f0c020', bevel=0.014, gloss=0.6, shadow=0.35)
        cv.shape(rect(xa + 0.01, 0.792, xb - 0.01, 0.808), '#dfe4ea', bevel=0.004, gloss=0.8, shadow=0, outline=0.4)
    cv.shape(rrect(0.40, 0.86, 0.56, 0.90, 0.015), '#f0c020', bevel=0.01, gloss=0.6, shadow=0.3)
    # the model building, sheared a little by the shaking
    sk = 0.035
    bx0, bx1, by0, by1 = 0.36, 0.64, 0.23, 0.765
    floors = 4
    col = '#3f6fa8'
    slabs, cols = Z(), Z()
    for f in range(floors + 1):
        t = f / floors
        y = by1 - (by1 - by0) * t
        dx = sk * math.sin(t * math.pi / 2)
        slabs = union(slabs, rect(bx0 - 0.02 + dx, y - 0.018, bx1 + 0.02 + dx, y + 0.004))
    for x in (bx0, (bx0 + bx1) / 2, bx1):
        pts = [(x + sk * math.sin(t * math.pi / 2), by1 - (by1 - by0) * t) for t in np.linspace(0, 1, 9)]
        cols = union(cols, line(pts, 0.03, round_caps=False))
    cv.flat(poly([(bx0, by1), (bx1, by1), (bx1 + sk, by0), (bx0 + sk, by0)]), '#9ac0e8', 0.25)
    cv.shape(cols, col, bevel=0.008, gloss=0.4, shadow=0.35)
    cv.shape(slabs, '#dfe6ee', bevel=0.008, gloss=0.4, shadow=0.3)
    # motion lines
    ml = Z()
    for k in (0, 1, 2):
        ml = union(ml, arc(0.24 - k * 0.045, 0.40, 0.06, 0.13, 150, 210, 0.012), arc(0.79 + k * 0.045, 0.40, 0.06, 0.13, -30, 30, 0.012))
    cv.shape(ml, '#bfe8ff', bevel=0, shadow=0, outline=0.25, ow=0.006)
    return fin(cv, 'steel')


# ============================================================== wonders
def _temple_front(cv, cx, base, w, h, col, n=4, glow=None):
    """A small lit temple front: steps, columns, pediment."""
    cv.shape(rect(cx - w * 0.55, base - h * 0.12, cx + w * 0.55, base), darken(col, 0.1), bevel=0.004, shadow=0.2, outline=0.4)
    xs = np.linspace(cx - w * 0.42, cx + w * 0.42, n)
    cw = w * 0.07
    cv.flat(rect(cx - w * 0.45, base - h * 0.72, cx + w * 0.45, base - h * 0.12), darken(col, 0.55), 0.9)
    cv.shape(rects([(x - cw, base - h * 0.72, x + cw, base - h * 0.12) for x in xs]), col, bevel=0.003, shadow=0, outline=0.4)
    cv.shape(rect(cx - w * 0.52, base - h * 0.80, cx + w * 0.52, base - h * 0.71), col, bevel=0.003, shadow=0, outline=0.4)
    cv.shape(poly([(cx - w * 0.55, base - h * 0.80), (cx, base - h), (cx + w * 0.55, base - h * 0.80)]), lighten(col, 0.08), bevel=0.004, shadow=0, outline=0.4)
    if glow:
        cv.glow(rect(cx - w * 0.5, base - h, cx + w * 0.5, base), glow, w * 0.4, 0.3)


def hz_cloaca_maxima():
    cv = Canvas(7201)
    if ICON:
        wt, wl, cy, rr = 0.30, 0.80, 0.64, (0.15, 0.20, 0.25, 0.30)
    else:
        wt, wl, cy, rr = 0.47, 0.85, 0.735, (0.115, 0.15, 0.185, 0.22)
    cv.fill(vgrad('#2e2452', '#e08a64', 0.0, wt + 0.02))
    n = noise(cv.rng, 4, 3)
    cv.over('#f0a888', np.clip((n - 0.55) * 2.4, 0, 1) * 0.35 * (YN < wt))
    if ICON:
        cv.shape(poly([(0.50, wt + 0.01), (0.60, 0.23), (0.95, 0.20), (0.95, wt + 0.01)]), '#4a3a4a', bevel=0.01, shadow=0, outline=0.3)
        _temple_front(cv, 0.75, 0.235, 0.26, 0.15, '#f2c890', n=4, glow='#ffb060')
    else:
        K.stars(cv, 30, region=lambda x, y: y < 0.15)
        hill = poly([(XMIN - 0.05, wt + 0.01), (XMIN - 0.05, 0.36), (-0.05, 0.33), (0.20, 0.30), (0.45, 0.31), (0.70, 0.27), (0.95, 0.30),
                     (1.15, 0.34), (XMAX + 0.05, 0.36), (XMAX + 0.05, wt + 0.01)])
        cv.shape(hill, vgrad('#4a3a4e', '#2a2230', 0.27, wt), bevel=0.01, shadow=0, outline=0.3)
        for (x, b, w, h) in ((-0.10, 0.345, 0.16, 0.10), (0.30, 0.315, 0.20, 0.12), (0.72, 0.28, 0.26, 0.16), (1.10, 0.345, 0.16, 0.10)):
            _temple_front(cv, x, b, w, h, '#f2c890', n=4 if w < 0.2 else 6, glow='#ffb060')
        # basilica of the Forum and houses glowing warm
        cv.shape(rect(0.05, 0.36, 0.22, 0.42), '#e8b884', bevel=0.004, shadow=0.2, outline=0.4)
        cv.add('#ffd890', rects([(0.07 + 0.03 * i, 0.375, 0.085 + 0.03 * i, 0.405) for i in range(5)]) * 0.8)
        cv.shape(rect(0.86, 0.38, 1.02, 0.43), '#d8a070', bevel=0.004, shadow=0.2, outline=0.4)
        for (x, y) in ((0.48, 0.33), (0.54, 0.33), (1.02, 0.34), (-0.20, 0.36)):
            cv.shape(ell(x, y - 0.04, 0.012, 0.05), '#1e2a1e', bevel=0.004, shadow=0, outline=0.4)
        cv.shape(union(ell(0.62, 0.285, 0.05, 0.018), rect(0.617, 0.285, 0.623, 0.32)), '#1e2a1e', bevel=0.004, shadow=0, outline=0.4)
    # the Tiber embankment wall of grey tufa
    tufa = '#8e8a78'
    wall = rect(XMIN - 0.05, wt, XMAX + 0.05, wl + 0.02)
    cv.shape(wall, vgrad('#a8a28c', '#6a6656', wt, wl), bevel=0.01, gloss=0.1, shadow=0.3)
    texture(cv, wall, 0.25, 18)
    cv.over('#3a3830', courses(XMIN - 0.05, wt + 0.02, XMAX + 0.05, wl + 0.02, mw(0.06, 0.045), mw(0.13, 0.09), mw(0.008, 0.003), cv.rng, 0.2) * wall * 0.55)
    cv.shape(rect(XMIN - 0.05, wt - 0.012, XMAX + 0.05, wt + 0.012), '#b0aa94', bevel=0.006, shadow=0.25)
    # the opening and the three rings of voussoirs
    r_in = rr[0]
    hole = union(pie(0.5, cy, r_in, 180, 360), rect(0.5 - r_in, cy - 0.003, 0.5 + r_in, wl + 0.03))
    cv.shape(hole, vgrad('#1a2420', '#030605', cy - r_in, wl), bevel=0, shadow=0, outline=0.5)
    cv.mul(sub(ell(0.5, cy, r_in), ell(0.5, cy + 0.03, r_in * 0.85)) * (YN < cy), 0.3)
    for k, (a_, b_) in enumerate(zip(rr[:-1], rr[1:])):
        vous(cv, 0.5, cy, a_, b_, (15, 19, 23)[k], ('#a8a48e', '#9a9682', '#a4a08a')[k], joint='#3a382e',
             bevel=mw(0.016, 0.008), jw=mw(0.007, 0.0025), shadow=0.25, var=0.07)
    # moss on the wall and the rings
    mn = noise(cv.rng, 14, 3)
    moss = np.clip((mn - 0.5) * 4, 0, 1) * np.clip((YN - (wl - 0.22)) / 0.2, 0, 1) * wall
    cv.over('#4a6a2a', moss * 0.65)
    # river and the dark outflow
    riv = band(wl, 1.05)
    water(cv, riv, '#3e6a4a', '#1a3022', wl, 1.0, glint='#ffc8a0', k=0.3, freq=mw(60, 120))
    flow = blade([(0.5, wl - 0.01), (0.5, wl + 0.06), (0.5, 1.05)], r_in * 2.0, r_in * 3.2)
    cv.flat(blur(flow, 0.02), '#0c1a12', 0.6)
    cv.add('#88b898', lines([((0.5 - r_in * 0.6, wl + 0.04), (0.5 - r_in * 0.2, wl + 0.05)), ((0.5 + r_in * 0.2, wl + 0.08), (0.5 + r_in * 0.7, wl + 0.09))], mw(0.008, 0.003)) * 0.4)
    if not ICON:
        # torch-bearing workers in a small boat at the mouth of the tunnel
        bx, by = 0.53, 0.905
        cv.add('#ffb050', blur(ell(bx, wl + 0.02, 0.2, 0.04), 0.03) * 0.25)
        boat = poly([(bx - 0.13, by - 0.03), (bx + 0.13, by - 0.03), (bx + 0.10, by + 0.005), (bx - 0.10, by + 0.005)])
        hands = []
        for (x, d, arm, body) in ((bx - 0.07, 1, 150, '#6a4a3a'), (bx + 0.0, -1, 20, '#4a4a5a'), (bx + 0.07, -1, 150, '#7a5a3a')):
            _, hand, _, _ = human(cv, x, by - 0.02, 0.14, d=d, body=body, skin='#b88a64', hair='#2a1e16', arm=arm, arm2=10, sh=0)
            if arm > 90:
                hands.append(hand)
        cv.shape(boat, '#4a3020', bevel=0.008, gloss=0.3, shadow=0.3)
        for h in hands:
            cv.shape(line([(h[0], h[1] + 0.01), (h[0], h[1] - 0.04)], 0.006), '#3a2416', bevel=0, shadow=0, outline=0.3)
            K.flame(cv, h[0], h[1] - 0.035, 0.035)
            cv.glow(ell(h[0], h[1] - 0.05, 0.02), '#ffb050', 0.08, 0.6)
            cv.add('#ffb050', blur(rect(h[0] - 0.006, wl + 0.06, h[0] + 0.006, 1.0), 0.01) * 0.35)
    return fin(cv, 'gold', 'gold')


def _windlass(cv, x0, x1, ytop, base, rope_to, wood='#8a5a30'):
    """Two forked posts with a roller between them; a rope runs down to rope_to."""
    xm = (x0 + x1) / 2
    cv.shape(lines([((x0, base), (x0, ytop + 0.01)), ((x1, base), (x1, ytop + 0.01))], mw(0.035, 0.016)), wood, bevel=mw(0.012, 0.005), gloss=0.3, shadow=0.35)
    cv.shape(lines([((x0, ytop + 0.01), (x0 - 0.02, ytop - 0.03)), ((x0, ytop + 0.01), (x0 + 0.02, ytop - 0.03)),
                    ((x1, ytop + 0.01), (x1 - 0.02, ytop - 0.03)), ((x1, ytop + 0.01), (x1 + 0.02, ytop - 0.03))], mw(0.02, 0.009)), wood, bevel=0.004, shadow=0.2)
    cv.shape(line([rope_to, (xm, ytop + 0.01)], mw(0.012, 0.004)), '#d8c49a', bevel=0, shadow=0.15, outline=0.4, ow=0.004)
    roller = rrect(x0 - 0.01, ytop - 0.022, x1 + 0.01, ytop + 0.022, 0.02) if ICON else rrect(x0 - 0.005, ytop - 0.012, x1 + 0.005, ytop + 0.012, 0.01)
    cv.shape(roller, lighten(wood, 0.15), bevel=mw(0.016, 0.008), gloss=0.4, shadow=0.3)
    cv.over('#d8c49a', rects([(xm - 0.06 + 0.02 * i, ytop - 0.02, xm - 0.05 + 0.02 * i, ytop + 0.02) for i in range(6)]) * roller * 0.8)
    cv.shape(lines([((x1 + 0.01, ytop), (x1 + 0.04, ytop + 0.05)), ((x1 + 0.04, ytop + 0.05), (x1 + 0.07, ytop + 0.05))], mw(0.016, 0.007)), '#4a3a2a', bevel=0.004, shadow=0.2)


def _mound(cv, x, y, s, col='#d8a86a', hole='#1a0e06'):
    """A ring of spoil round a shaft mouth, seen from a low angle."""
    cv.shape(ell(x, y, s * 1.6, s * 0.6) * (YN < y + s * 0.2), col, bevel=s * 0.6, gloss=0.25, shadow=0.3, outline=0.5)
    cv.flat(ell(x, y - s * 0.12, s * 0.62, s * 0.22), darken(col, 0.35), 0.9)
    cv.flat(ell(x, y - s * 0.08, s * 0.48, s * 0.15), hole, 0.95)


def hz_qanat_of_gonabad():
    cv = Canvas(7202)
    if ICON:
        cv.fill(vgrad('#5a88c4', '#f4d4a6', 0.0, 0.48))
        ridge(cv, 0.485, '#a07a70', amp=0.11, scale=6, phase=1.1)
        K.land(cv, '#c8905a', 0.48, haze_col='#f4d4a6', haze=0.4)
        for (x, y, s) in ((0.12, 0.505, 0.012), (0.88, 0.51, 0.014), (0.70, 0.50, 0.01)):
            _mound(cv, x, y, s)
        cx, cy = 0.5, 0.74
        cv.shape(ell(cx, cy + 0.01, 0.40, 0.17), '#d4a06a', bevel=0.05, gloss=0.15, shadow=0.35)
        texture(cv, ell(cx, cy + 0.01, 0.40, 0.17), 0.2, 20)
        cv.shape(ring(cx, cy, 0.27, 0.115, 0.03), '#a88a6a', bevel=0.012, gloss=0.2, shadow=0.2)
        hole = ell(cx, cy, 0.255, 0.105)
        cv.shape(hole, vgrad('#6a4428', '#020100', cy - 0.10, cy + 0.04), bevel=0, shadow=0, outline=0.6)
        cv.mul(sub(hole, ell(cx, cy - 0.035, 0.24, 0.09)), 0.6)
        cv.add('#5ab8ff', blur(ell(cx + 0.01, cy + 0.035, 0.03, 0.01), 0.008) * 0.9)
        glowdot(cv, cx + 0.01, cy + 0.035, 0.008, '#8ad0ff', g=3, strength=0.7)
        _windlass(cv, 0.20, 0.80, 0.40, 0.84, (0.5, cy + 0.02))
        cv.shape(ell(0.5, 0.60, 0.035, 0.03) * (YN > 0.585), '#6a3a1c', bevel=0.012, gloss=0.3, shadow=0.3)
        cv.shape(ring(0.5, 0.585, 0.035, 0.01, 0.008), '#4a2a14', bevel=0, shadow=0, outline=0.3)
        return fin(cv, 'gold', 'gold')
    # --- splash: the plain below the mountains of Khorasan at morning
    hz = 0.50
    cv.fill(vgrad('#5a86c4', '#f6d6b0', 0.0, hz))
    n = noise(cv.rng, 4, 3)
    cv.over('#fff2e0', np.clip((n - 0.58) * 2.4, 0, 1) * 0.35 * (YN < 0.3))
    ridge(cv, hz + 0.005, '#9a7a80', amp=0.24, scale=3.2, snow='#f4eef0', phase=0.3)
    ridge(cv, hz + 0.01, '#b08a78', amp=0.07, scale=7, phase=2.0)
    K.land(cv, '#cc9a66', hz, haze_col='#f6d6b0', haze=0.45)
    cv.over('#e0a090', np.clip((noise(cv.rng, 6, 3) - 0.4), 0, 1) * band(hz, 1.0) * 0.35)
    # oasis town on the right: gardens, mud-brick fortress, domes
    for i in range(16):
        x = 0.82 + 0.45 * cv.rng.random()
        y = 0.53 + 0.03 * cv.rng.random()
        canopy(cv, x, y, 0.025 + 0.02 * cv.rng.random(), '#4a9a3a', n=5)
    adobe = '#c4895a'
    cv.shape(rect(0.95, 0.44, 1.20, 0.52), adobe, bevel=0.006, shadow=0.25)
    cv.shape(rects([(0.95 + 0.025 * i, 0.425, 0.962 + 0.025 * i, 0.445) for i in range(10)]), adobe, bevel=0.003, shadow=0.1)
    for x in (0.95, 1.08, 1.20):
        cv.shape(union(rect(x - 0.022, 0.40, x + 0.022, 0.52), ell(x, 0.40, 0.022, 0.008)), lighten(adobe, 0.08), bevel=0.006, shadow=0.2)
    for x in (0.88, 1.02):
        cv.shape(union(rect(x - 0.03, 0.50, x + 0.03, 0.545), ell(x, 0.50, 0.03, 0.03) * (YN < 0.50)), '#d8a878', bevel=0.008, shadow=0.2)
    for (x, h) in ((0.90, 0.10), (0.99, 0.12), (1.13, 0.09), (0.85, 0.08)):
        cv.shape(ell(x, 0.555 - h / 2, 0.01, h / 2), '#2e6a2a', bevel=0.004, shadow=0.15, outline=0.4)
    for i in range(12):
        x = 0.84 + 0.4 * cv.rng.random()
        canopy(cv, x, 0.57 + 0.02 * cv.rng.random(), 0.028, '#5aaa42', n=5)
    # the long line of shaft mounds
    # (a straight line in perspective from the foreground well to the oasis; spacing shrinks with distance)
    for i in range(2, 16):
        z = 1.0 + 0.45 * i
        x = 0.30 + (0.93 - 0.30) * (1 - 1 / z) / (1 - 1 / 7.3)
        y = hz + (0.85 - hz) / z
        _mound(cv, x, y, 0.07 / z)
    # the stone outlet and its pool, foreground right
    pool = ell(0.76, 0.90, 0.22, 0.06)
    cv.shape(ell(0.76, 0.905, 0.25, 0.075), '#b8a890', bevel=0.012, shadow=0.3)
    water(cv, pool, '#5ab8e8', '#2a6a9a', 0.84, 0.96, k=0.4, freq=140)
    cv.add('#ffffff', blur(ell(0.70, 0.88, 0.06, 0.008), 0.004) * 0.5)
    ow_ = rect(0.80, 0.74, 0.98, 0.86)
    cv.shape(ow_, '#b8a890', bevel=0.008, gloss=0.2, shadow=0.35)
    cv.over('#5a4a3a', courses(0.80, 0.74, 0.98, 0.86, 0.03, 0.05, 0.003) * ow_ * 0.6)
    cv.shape(union(rect(0.86, 0.79, 0.92, 0.86), ell(0.89, 0.79, 0.03)), '#120a06', bevel=0.004, depth=-1, shadow=0, outline=0.5)
    cv.shape(blade([(0.89, 0.85), (0.86, 0.88), (0.82, 0.90)], 0.05, 0.07), '#6ac4f0', bevel=0.006, gloss=0.6, shadow=0, outline=0.3)
    cv.shape(blade([(0.97, 0.90), (1.08, 0.86), (1.25, 0.80)], 0.05, 0.03), '#5ab0e0', bevel=0.004, gloss=0.5, shadow=0.1, outline=0.3)
    # the mother-well mound, the windlass and the muqanni hauling a leather bucket
    cv.shape(ell(0.30, 0.86, 0.22, 0.07), '#c48e58', bevel=0.03, gloss=0.15, shadow=0.35)
    cv.shape(ell(0.30, 0.85, 0.10, 0.03), '#140a04', bevel=0, shadow=0, outline=0.5)
    _windlass(cv, 0.21, 0.39, 0.66, 0.86, (0.30, 0.78))
    cv.shape(union(rect(0.28, 0.76, 0.32, 0.80), ell(0.30, 0.80, 0.02, 0.008)), '#6a3a1c', bevel=0.006, gloss=0.3, shadow=0.3)
    cv.shape(arc(0.30, 0.76, 0.02, 0.015, 180, 360, 0.003), '#3a2010', bevel=0, shadow=0, outline=0.3)
    _, _, (hx, hy), hr = human(cv, 0.52, 0.90, 0.21, d=-1, body='#9a6e48', legs='#5a4a38', skin='#a87850', hair='#1a1210',
                               arm=(60, 30), arm2=(50, 50), lean=0.2)
    cv.shape(ell(hx, hy - hr * 0.55, hr * 1.15, hr * 0.6), '#f0ece0', bevel=0.004, shadow=0, outline=0.35)
    return fin(cv, 'gold', 'gold')


def _plane_trunk(cv, x, base, h, w):
    m = poly([(x - w * 0.6, base), (x - w * 0.45, base - h), (x + w * 0.45, base - h), (x + w * 0.6, base)])
    cv.shape(m, '#b4b096', bevel=w * 0.4, gloss=0.2, shadow=0.3, outline=0.5)
    n = noise(cv.rng, 40, 2)
    cv.over('#7a7a5e', np.clip((n - 0.5) * 5, 0, 1) * m * 0.7)
    cv.over('#e0dcc4', np.clip((0.4 - n) * 5, 0, 1) * m * 0.6)


def _lock_gate(cv, x0, x1, ytop, ybot, beams=True, bl=0.10):
    g = rect(x0, ytop, x1, ybot)
    cv.shape(g, '#3a2a1c', bevel=mw(0.008, 0.004), gloss=0.3, shadow=0.35)
    cv.over('#1a120a', lines([((x0, (ytop + ybot) / 2), (x1, (ytop + ybot) / 2)), (((x0 + x1) / 2, ytop), ((x0 + x1) / 2, ybot))], mw(0.006, 0.0025)) * g * 0.7)
    if beams:
        cv.shape(lines([((x0, ytop + 0.004), (x0 - bl, ytop + bl * 0.25)), ((x1, ytop + 0.004), (x1 + bl, ytop + bl * 0.25))], mw(0.02, 0.008)),
                 '#5a3a22', bevel=0.004, gloss=0.3, shadow=0.3)


def hz_canal_du_midi():
    cv = Canvas(7203)
    if ICON:
        hz = 0.46
        cv.fill(vgrad('#3f86d0', '#cfe6f2', 0.0, hz))
        K.hills(cv, hz - 0.01, '#7a9ab8', 0.015)
        cv.over(vgrad('#9aba5a', '#5a8a32', hz, 1.0), band(hz, 1.05))
        texture(cv, band(hz, 1.05), 0.15, 14)
        lerp = lambda a, b, y: a + (b - a) * (y - hz) / (1.0 - hz)
        cl = lambda y: lerp(0.485, 0.20, y)
        cr = lambda y: lerp(0.515, 0.80, y)
        path = union(poly([(lerp(0.47, 0.06, hz), hz), (cl(hz), hz), (cl(1.0), 1.0), (0.04, 1.0)]),
                     poly([(cr(hz), hz), (lerp(0.53, 0.94, hz), hz), (0.96, 1.0), (cr(1.0), 1.0)]))
        cv.over('#d8c08a', path * 0.75)
        can = poly([(cl(hz), hz), (cr(hz), hz), (cr(1.02), 1.02), (cl(1.02), 1.02)])
        water(cv, can, '#5a9a7a', '#24503a', hz, 1.0, k=0.3, freq=90)
        # the oval chamber with its stone walls
        oy, orx, ory = 0.70, 0.34, 0.11
        cv.shape(ell(0.5, oy, orx + 0.025, ory + 0.012), '#e2cc96', bevel=0.012, gloss=0.2, shadow=0.3)
        cv.shape(ell(0.5, oy, orx, ory), '#a08a5a', bevel=0, shadow=0, outline=0.5)
        wm = ell(0.5, oy + 0.03, orx - 0.01, ory - 0.02)
        water(cv, wm, '#4a8a6a', '#1e4a34', oy - 0.1, oy + 0.1, k=0.3, freq=90)
        _lock_gate(cv, cl(0.59) - 0.005, cr(0.59) + 0.005, 0.565, 0.62, bl=0.07)
        _lock_gate(cv, cl(0.83), cr(0.83), 0.79, 0.86, bl=0.12)
        cv.shape(rect(cl(0.82) - 0.02, 0.775, cr(0.82) + 0.02, 0.795), '#e2cc96', bevel=0.004, shadow=0.2)
        # plane trees in two converging rows, crowns meeting overhead
        for (x, b, h, w) in ((0.42, 0.50, 0.12, 0.012), (0.58, 0.50, 0.12, 0.012), (0.36, 0.56, 0.20, 0.02), (0.64, 0.56, 0.20, 0.02),
                             (0.26, 0.66, 0.36, 0.032), (0.74, 0.66, 0.36, 0.032), (0.11, 0.86, 0.66, 0.05), (0.89, 0.86, 0.66, 0.05)):
            _plane_trunk(cv, x, b, h, w)
        for (x, y, r) in ((0.40, 0.33, 0.06), (0.60, 0.33, 0.06), (0.30, 0.25, 0.11), (0.70, 0.25, 0.11), (0.13, 0.15, 0.17), (0.87, 0.15, 0.17)):
            canopy(cv, x, y, r, '#3a7a2a', n=7)
        return fin(cv, 'gold', 'gold')
    # --- splash: the staircase of oval locks stepping down a hillside
    hz = 0.40
    cv.fill(vgrad('#3a80cc', '#d6eaf4', 0.0, hz))
    n = noise(cv.rng, 4, 3)
    cv.over('#ffffff', np.clip((n - 0.55) * 2.4, 0, 1) * 0.4 * (YN < 0.3))
    K.hills(cv, 0.36, '#6a8ab8', 0.03)
    # the walled town on its hill, far left
    cv.shape(ell(-0.04, 0.42, 0.26, 0.07) * (YN < 0.42), '#8aa070', bevel=0.01, shadow=0, outline=0.3)
    cv.shape(rect(-0.20, 0.34, 0.12, 0.40), '#d8c8a0', bevel=0.004, shadow=0.2, outline=0.4)
    cv.shape(rects([(-0.20 + 0.03 * i, 0.33, -0.188 + 0.03 * i, 0.345) for i in range(11)]), '#d8c8a0', bevel=0.002, shadow=0)
    for x in (-0.18, -0.05, 0.10):
        cv.shape(union(rect(x - 0.015, 0.31, x + 0.015, 0.40), poly([(x - 0.02, 0.31), (x, 0.28), (x + 0.02, 0.31)])), '#c8b890', bevel=0.004, shadow=0.15)
    cv.shape(rect(-0.03, 0.27, 0.05, 0.34), '#e0d0a8', bevel=0.004, shadow=0.2)
    cv.shape(rect(0.0, 0.22, 0.03, 0.27), '#e0d0a8', bevel=0.004, shadow=0.2)
    cv.shape(poly([(-0.035, 0.27), (0.01, 0.245), (0.055, 0.27)]), '#a85a3a', bevel=0.003, shadow=0)
    cv.shape(rects([(0.12 + 0.05 * i, 0.37, 0.16 + 0.05 * i, 0.40) for i in range(3)]), '#e6d6b0', bevel=0.003, shadow=0.15)
    # the hillside, high on the right
    hill = poly([(XMIN - 0.05, 0.96), (0.0, 0.88), (0.40, 0.68), (0.80, 0.52), (1.05, 0.44), (XMAX + 0.05, 0.40), (XMAX + 0.05, 1.05), (XMIN - 0.05, 1.05)])
    cv.over(vgrad('#a8c070', '#5a8a3a', 0.4, 1.0), union(hill, band(0.41, 1.05)))
    texture(cv, band(0.4, 1.05), 0.18, 14)
    # plane trees behind the staircase, crowns running together
    for i in range(12):
        t = i / 11.0
        x = 1.20 - 1.32 * t
        y = 0.43 + 0.30 * t
        _plane_trunk(cv, x, y, 0.06 + 0.05 * t, 0.010 + 0.008 * t)
    for i in range(12):
        t = i / 11.0
        x = 1.20 - 1.32 * t
        y = 0.43 + 0.30 * t
        canopy(cv, x, y - 0.08 - 0.06 * t, 0.065 + 0.045 * t, mix('#3e7a2e', '#5a8a36', cv.rng.random()), n=7)
    stone, wall = '#e8d6a6', '#b49a68'
    ang = 19.0
    dx, dy = -math.cos(math.radians(ang)), math.sin(math.radians(ang))
    N = 5
    ks = [0.80 + 0.12 * i for i in range(N)]
    Ls = [0.105 * k for k in ks]
    cs = [(1.00, 0.48)]
    for i in range(N - 1):
        st = Ls[i] + Ls[i + 1] + 0.014
        cs.append((cs[-1][0] + dx * st, cs[-1][1] + dy * st))
    # the canal above the top lock, coming down from the right
    x0_, y0_ = cs[0][0] - dx * Ls[0], cs[0][1] - dy * Ls[0]
    up = blade([(x0_ - 0.01, y0_ + 0.005), (XMAX + 0.08, y0_ - 0.09)], 0.05, 0.035)
    cv.shape(up, '#e8d6a6', bevel=0.004, shadow=0.2, outline=0.4)
    water(cv, blade([(x0_ - 0.01, y0_ + 0.005), (XMAX + 0.08, y0_ - 0.09)], 0.036, 0.024), '#5aa08a', '#3a7a6a', y0_ - 0.1, y0_ + 0.02, k=0.2, freq=200)
    # the oval chambers, from the top (far) to the bottom (near)
    for i in range(N):
        (x, y), L, k = cs[i], Ls[i], ks[i]
        ry, dp = 0.040 * k, 0.034 * k
        outer = lambda yy, e=0.0: rot(ell(x, yy, L + 0.012 + e, ry + 0.010 + e * 0.4), ang, x, yy)
        blk = union(*[outer(y + dp * f) for f in (0.0, 0.25, 0.5, 0.75, 1.0)])
        cv.shape(blk, wall, bevel=0.006, gloss=0.15, shadow=0.4)
        cv.over('#6a5a3a', courses(x - L - 0.03, y - 0.06, x + L + 0.03, y + dp + 0.08, 0.011, 0.028, 0.0018) * sub(blk, outer(y)) * 0.55)
        cv.shape(outer(y), stone, bevel=0.006, gloss=0.25, shadow=0, outline=0.5)
        inner = rot(ell(x, y, L - 0.002, ry - 0.002), ang, x, y)
        cv.shape(inner, '#8a7a56', bevel=0, shadow=0, outline=0.5)
        wm = rot(ell(x, y + 0.008, L - 0.008, ry - 0.008), ang, x, y + 0.008)
        water(cv, wm, '#6ab09a', '#2a6a5a', y - ry, y + ry, k=0.3, freq=220)
    # gates between the chambers, with a white spill on the lower side and balance beams on the walls
    for i in range(N):
        (x, y), L, k = cs[i], Ls[i], ks[i]
        gx, gy = x + dx * (L + 0.007), y + dy * (L + 0.007)
        ry = 0.040 * k
        g = line([(gx + 0.012, gy - ry * 0.95), (gx - 0.012, gy + ry * 0.95)], 0.014 * k)
        if i < N - 1:
            cv.add('#ffffff', blur(line([(gx - 0.02, gy - ry * 0.6), (gx - 0.03, gy + ry * 0.7)], 0.012 * k), 0.006) * 0.75)
        cv.shape(g, '#3a2a1c', bevel=0.003, gloss=0.3, shadow=0.3, outline=0.55)
        bl = 0.07 * k
        cv.shape(lines([((gx + 0.012, gy - ry * 0.95), (gx + 0.012 - dx * bl, gy - ry * 0.95 - dy * bl)),
                        ((gx - 0.012, gy + ry * 0.95), (gx - 0.012 - dx * bl, gy + ry * 0.95 - dy * bl))], 0.008 * k),
                 '#5a3a22', bevel=0, gloss=0.3, shadow=0.3, outline=0.5)
    # the canal leaving the bottom lock
    (x, y), L = cs[-1], Ls[-1]
    ex, ey = x + dx * (L + 0.02), y + dy * (L + 0.02)
    cv.shape(blade([(ex + 0.01, ey - 0.003), (XMIN - 0.08, ey + 0.10)], 0.07, 0.10), '#e8d6a6', bevel=0.004, shadow=0.3, outline=0.4)
    water(cv, blade([(ex + 0.01, ey - 0.003), (XMIN - 0.08, ey + 0.10)], 0.05, 0.075), '#6ab09a', '#2a6a5a', ey - 0.05, ey + 0.12, k=0.3, freq=200)
    # barge entering the top lock, drawn by a horse along the towpath
    (x, y), L = cs[0], Ls[0]
    bx, by = x - dx * (L + 0.11), y - dy * (L + 0.11)
    hull = rot(rrect(bx - 0.10, by - 0.016, bx + 0.10, by + 0.016, 0.014), ang, bx, by)
    cv.shape(hull, '#5a3a22', bevel=0.006, gloss=0.3, shadow=0.35)
    cv.shape(rot(rrect(bx - 0.06, by - 0.024, bx + 0.04, by - 0.004, 0.006), ang, bx, by), '#c8b080', bevel=0.004, shadow=0, outline=0.45)
    cv.shape(rot(rect(bx + 0.05, by - 0.034, bx + 0.085, by - 0.004), ang, bx, by), '#8a3a2a', bevel=0.004, shadow=0, outline=0.45)
    hx, hy = x + 0.02, y + 0.075
    s_ = 0.06
    horse = union(ell(hx, hy, s_ * 0.55, s_ * 0.24),
                  lines([((hx - s_ * 0.40, hy), (hx - s_ * 0.44, hy + s_ * 0.55)), ((hx - s_ * 0.22, hy), (hx - s_ * 0.18, hy + s_ * 0.55)),
                         ((hx + s_ * 0.25, hy), (hx + s_ * 0.22, hy + s_ * 0.55)), ((hx + s_ * 0.42, hy), (hx + s_ * 0.46, hy + s_ * 0.55))], s_ * 0.11),
                  line([(hx - s_ * 0.45, hy - s_ * 0.08), (hx - s_ * 0.72, hy - s_ * 0.42)], s_ * 0.22),
                  rot(ell(hx - s_ * 0.80, hy - s_ * 0.42, s_ * 0.18, s_ * 0.09), -30, hx - s_ * 0.80, hy - s_ * 0.42))
    cv.shape(horse, '#7a4a2a', bevel=0.006, gloss=0.35, shadow=0.35, outline=0.55)
    cv.shape(line([(hx + s_ * 0.5, hy - s_ * 0.05), (hx + s_ * 0.62, hy + s_ * 0.2)], s_ * 0.06), '#3a2416', bevel=0, shadow=0, outline=0.3)
    cv.shape(line([(hx + s_ * 0.3, hy - s_ * 0.15), (bx - 0.07 * dx, by - 0.07 * dy - 0.02)], 0.0025), '#2a2a2a', bevel=0, shadow=0, outline=0.2)
    # the lock keeper leaning on the balance beam of the middle gate
    (x, y), L, k = cs[2], Ls[2], ks[2]
    gx, gy = x + dx * (L + 0.007), y + dy * (L + 0.007)
    ry = 0.040 * k
    human(cv, gx + 0.03, gy + ry * 0.95 + 0.105, 0.14, d=-1, body='#3a5a8a', legs='#4a3a2a', skin='#c89a74', hair='#2a1e16',
          arm=(80, 110), arm2=(60, 100), lean=0.45)
    return fin(cv, 'gold', 'gold')


def _hib(cv, x0, base, fw, sw, h, sk=0.025, cut=False):
    """The Home Insurance Building: granite base, red-brown brick, ten storeys, heavy cornice. Front x0..x0+fw, side face sw."""
    x1 = x0 + fw
    top = base - h
    fh = h / 10.0
    granite, brick = '#7a4236', '#9a5a42'
    front = rect(x0, top, x1, base)
    side = poly([(x1, top), (x1 + sw, top - sk), (x1 + sw, base - sk), (x1, base)])
    cv.mul(blur(shift(union(front, side), 0.015, 0.02), 0.02), 0.35)
    cv.shape(front, brick, bevel=0.006, gloss=0.15, shadow=0, outline=0.55)
    cv.shape(side, darken(brick, 0.32), bevel=0.004, gloss=0.1, shadow=0, outline=0.55)
    cv.flat(rect(x0, base - fh * 2, x1, base), granite, 0.95)
    cv.flat(poly([(x1, base - fh * 2), (x1 + sw, base - fh * 2 - sk), (x1 + sw, base - sk), (x1, base)]), darken(granite, 0.3), 0.95)
    texture(cv, union(front, side), 0.12, 30)
    nf = 6 if ICON else 7
    ns = 3
    win, frame = [], []
    for f in range(10):
        yb = base - f * fh
        wy0, wy1 = yb - fh * 0.82, yb - fh * 0.18
        for i in range(nf):
            cw = fw / nf
            wx0 = x0 + cw * (i + 0.24)
            wx1 = x0 + cw * (i + 0.76)
            win.append([(wx0, wy0), (wx1, wy0), (wx1, wy1), (wx0, wy1)])
        for i in range(ns):
            cw = sw / ns
            u0, u1 = cw * (i + 0.28), cw * (i + 0.72)
            win.append([(x1 + u0, wy0 - sk * u0 / sw), (x1 + u1, wy0 - sk * u1 / sw), (x1 + u1, wy1 - sk * u1 / sw), (x1 + u0, wy1 - sk * u0 / sw)])
    wm = polys(win)
    cv.over('#efe0c0', blur(wm, 0.003) * 0.95)
    cv.over('#2a2c34', polys([[(p[0] + (0.004 if j in (0, 3) else -0.004), p[1] + (0.004 if j < 2 else -0.004)) for j, p in enumerate(w)] for w in win]) * 0.9)
    # string courses and pilasters
    sc = []
    for f in (2, 5, 9):
        y = base - f * fh
        sc.append(((x0, y), (x1, y)))
        sc.append(((x1, y), (x1 + sw, y - sk)))
    cv.shape(lines(sc, mw(0.012, 0.006)), '#c89a7a', bevel=0, shadow=0.15, outline=0.3)
    cv.shape(rects([(x0, top, x0 + fw * 0.035, base), (x1 - fw * 0.035, top, x1, base)]), darken(brick, 0.1), bevel=0.004, shadow=0, outline=0.3)
    if cut:
        # cut-away of the corner: the iron and steel skeleton and an elevator car
        cm = poly([(x1, base - fh * 2.2), (x1 + sw * 0.9, base - fh * 2.2 - sk * 0.9), (x1 + sw * 0.7, base - fh * 5.5), (x1 + sw * 0.95, base - fh * 7.4),
                   (x1 + sw * 0.5, top + fh * 1.3), (x1, top + fh * 1.6)])
        cv.over('#1e1a1a', cm)
        cv.add('#ffb060', blur(cm, 0.01) * cm * 0.15)
        grid = []
        for f in range(2, 10):
            y = base - f * fh
            grid.append(((x1, y), (x1 + sw, y - sk)))
        for u in np.linspace(0, sw, 4):
            grid.append(((x1 + u, base - sk * u / sw), (x1 + u, top - sk * u / sw)))
        cv.shape(lines(grid, 0.006) * blur(cm, 0.002), '#7a8aa0', bevel=0, shadow=0, outline=0.3)
        ex = x1 + sw * 0.35
        cv.over('#d8c8a0', lines([((ex - 0.008, base - fh * 2.2), (ex - 0.008, top)), ((ex + 0.03, base - fh * 2.2), (ex + 0.03, top))], 0.002) * cm * 0.7)
        cv.shape(rect(ex - 0.006, base - fh * 5.8, ex + 0.028, base - fh * 4.9) * cm, '#e0b050', bevel=0.003, gloss=0.5, shadow=0, outline=0.5)
        cv.add('#ffd890', rect(ex - 0.002, base - fh * 5.6, ex + 0.024, base - fh * 5.1) * 0.8)
        cv.shape(line([(ex + 0.011, base - fh * 5.8), (ex + 0.011, top + fh * 1.4)], 0.0015) * cm, '#2a2a2a', bevel=0, shadow=0, outline=0)
    # heavy cornice
    cor = union(rect(x0 - 0.012, top - 0.028, x1 + 0.004, top + 0.006), poly([(x1, top - 0.028), (x1 + sw + 0.008, top - sk - 0.03), (x1 + sw + 0.008, top - sk + 0.004), (x1, top + 0.006)]))
    cv.shape(cor, '#8a5040', bevel=0.008, gloss=0.25, shadow=0.35)
    cv.flat(rect(x0 - 0.012, top - 0.002, x1 + 0.004, top + 0.006), '#3a1a12', 0.5)


def _cart(cv, x, base, s, d=1, col='#6a4a2a', horse='#4a3020'):
    """A horse-drawn cart."""
    hx = x + d * s * 0.55
    body = union(ell(hx, base - s * 0.42, s * 0.22, s * 0.10),
                 lines([((hx - s * 0.15, base - s * 0.4), (hx - s * 0.17, base)), ((hx - s * 0.08, base - s * 0.4), (hx - s * 0.06, base)),
                        ((hx + s * 0.08, base - s * 0.4), (hx + s * 0.10, base)), ((hx + s * 0.15, base - s * 0.4), (hx + s * 0.14, base))], s * 0.045),
                 line([(hx + d * s * 0.17, base - s * 0.46), (hx + d * s * 0.30, base - s * 0.62)], s * 0.08), ell(hx + d * s * 0.33, base - s * 0.63, s * 0.07, s * 0.04))
    cv.shape(body, horse, bevel=s * 0.03, gloss=0.3, shadow=0.3)
    cv.shape(rect(x - s * 0.32, base - s * 0.55, x + s * 0.30, base - s * 0.30), col, bevel=s * 0.03, gloss=0.2, shadow=0.3)
    cv.shape(line([(x + d * s * 0.30, base - s * 0.40), (hx - d * s * 0.1, base - s * 0.42)], s * 0.025), '#2a1a10', bevel=0, shadow=0, outline=0.3)
    cv.shape(ring(x - s * 0.05, base - s * 0.18, s * 0.16, s * 0.16, s * 0.04), '#2a1a10', bevel=0.003, shadow=0.2)


def hz_home_insurance_building():
    cv = Canvas(7204)
    if ICON:
        cv.fill(vgrad('#7a8694', '#d4d8dc', 0.0, 0.9))
        n = noise(cv.rng, 4, 3)
        cv.over('#eef0f2', np.clip((n - 0.5) * 2.4, 0, 1) * 0.35)
        cv.shape(rect(0.08, 0.60, 0.32, 0.90), '#8a7a6a', bevel=0.008, shadow=0.25)
        cv.shape(rects([(0.11 + 0.065 * i, 0.64 + 0.085 * j, 0.14 + 0.065 * i, 0.69 + 0.085 * j) for i in range(3) for j in range(3)]), '#3a3a40', bevel=0, shadow=0, outline=0.2)
        cv.shape(rect(0.84, 0.66, 0.93, 0.90), '#6a6a72', bevel=0.008, shadow=0.25)
        _hib(cv, 0.31, 0.90, 0.42, 0.12, 0.79, sk=0.03)
        cv.shape(band(0.90, 1.05), '#5a5650', bevel=0.004, shadow=0.2)
        return fin(cv, 'gold', 'gold')
    # --- splash: a Chicago street corner in 1885, smoky golden light
    K.sky(cv, 'smog', horizon=0.80, clouds=0.4)
    cv.add('#ffd890', blur(ell(1.05, 0.25, 0.3, 0.2), 0.1) * 0.4)
    for (a, b, t, c) in ((XMIN - 0.05, 0.05, 0.50, '#7a6050'), (0.05, 0.28, 0.58, '#8a7058'), (0.86, 1.02, 0.55, '#6e5a4a'), (1.02, XMAX + 0.05, 0.62, '#806450')):
        m = rect(a, t, b, 0.84)
        cv.shape(m, c, bevel=0.006, shadow=0.25, gloss=0.1)
        cv.shape(rect(a - 0.005, t - 0.012, b + 0.005, t + 0.004), darken(c, 0.3), bevel=0.003, shadow=0.1)
        wins = [(x, y, x + 0.025, y + 0.045) for x in np.arange(a + 0.02, b - 0.03, 0.05) for y in np.arange(t + 0.03, 0.74, 0.075)]
        cv.over('#2a2a30', rects(wins) * 0.85)
        cv.add('#ffc870', rects(wins[::3]) * 0.4)
    # chimney smoke drifting
    for (x, y) in ((-0.05, 0.48), (0.18, 0.56), (0.95, 0.53)):
        cv.shape(rect(x - 0.012, y - 0.04, x + 0.012, y + 0.01), '#5a4038', bevel=0.003, shadow=0.1)
        cv.over('#8a7a6a', blur(union(ell(x + 0.03, y - 0.08, 0.04), ell(x + 0.08, y - 0.13, 0.05), ell(x + 0.15, y - 0.16, 0.05)), 0.02) * 0.45)
    _hib(cv, 0.30, 0.84, 0.40, 0.13, 0.80, sk=0.03, cut=True)
    # street, sidewalks, cable-car tracks
    cv.shape(band(0.84, 0.87), '#9a948a', bevel=0.003, shadow=0.2)
    st = band(0.87, 1.05)
    cv.over(vgrad('#6a6258', '#3e3832', 0.87, 1.0), st)
    texture(cv, st, 0.2, 60)
    cv.over('#c8c0b0', lines([((XMIN - 0.05, 0.93), (XMAX + 0.05, 0.93)), ((XMIN - 0.05, 0.95), (XMAX + 0.05, 0.95))], 0.003) * 0.7)
    # a cable car on the left
    car = rrect(-0.20, 0.80, 0.08, 0.92, 0.01)
    cv.shape(car, '#c8402a', bevel=0.008, gloss=0.3, shadow=0.35)
    cv.shape(rect(-0.21, 0.79, 0.09, 0.81), '#3a2a20', bevel=0.003, shadow=0)
    cv.shape(rects([(-0.18 + 0.05 * i, 0.82, -0.15 + 0.05 * i, 0.86) for i in range(5)]), '#f0d890', bevel=0.002, shadow=0, outline=0.4)
    cv.shape(rect(-0.20, 0.885, 0.08, 0.895), '#e0b040', bevel=0, shadow=0, outline=0.3)
    cv.shape(ells([(-0.15, 0.93, 0.018, 0.018), (0.03, 0.93, 0.018, 0.018)]), '#1a1a1a', bevel=0.004, shadow=0)
    _cart(cv, 0.98, 0.97, 0.16, d=1, col='#7a5a32')
    _cart(cv, 1.14, 0.93, 0.12, d=-1, col='#5a4a3a', horse='#2a2018')
    # bowler-hatted clerks craning their necks
    for (x, b, d, c) in ((0.56, 1.0, -1, '#2a2a34'), (0.64, 0.995, 1, '#3a3028'), (0.73, 1.0, -1, '#30343e'), (0.22, 1.0, 1, '#2e2a26')):
        human(cv, x, b, 0.18, d=d, body=c, skin='#d0a888', hair=None, arm=0, arm2=10, lean=-0.25, hat='bowler')
    return fin(cv, 'gold', 'gold')


def _torre(cv, cx, base, h, w, sw, sky_hi='#f0a060'):
    """Torre Latinoamericana: slim glass shaft, setbacks at the crown, a tall antenna mast."""
    sk = sw * 0.35
    y1 = base - h * 0.78
    tiers = [(w, base, y1), (w * 0.82, y1, y1 - h * 0.05), (w * 0.62, y1 - h * 0.05, y1 - h * 0.09), (w * 0.40, y1 - h * 0.09, y1 - h * 0.12)]
    for (ww, yb, yt) in tiers:
        x0, x1 = cx - ww / 2, cx + ww / 2
        swk = sw * ww / w
        fr = rect(x0, yt, x1, yb)
        sd = poly([(x1, yt), (x1 + swk, yt - sk), (x1 + swk, yb - sk), (x1, yb)])
        cv.mul(blur(shift(union(fr, sd), 0.012, 0.02), 0.02), 0.3)
        cv.shape(fr, vgrad(mix('#4a9ab8', sky_hi, 0.35), '#2a5a74', yt, yb), bevel=0.004, gloss=0.4, shadow=0, outline=0.55)
        cv.shape(sd, vgrad('#2a6a84', '#16384c', yt, yb), bevel=0.003, gloss=0.2, shadow=0, outline=0.55)
        nfl = max(2, int((yb - yt) / mw(0.04, 0.012)))
        g = [((x0, yt + (yb - yt) * i / nfl), (x1, yt + (yb - yt) * i / nfl)) for i in range(1, nfl)]
        g += [((x1, yt + (yb - yt) * i / nfl), (x1 + swk, yt + (yb - yt) * i / nfl - sk)) for i in range(1, nfl)]
        g += [((x, yt), (x, yb)) for x in np.linspace(x0, x1, 7)[1:-1]]
        cv.over('#c8d4dc', lines(g, mw(0.005, 0.0018)) * union(fr, sd) * 0.55)
        cv.add('#ffe0b0', blur(rect(x0, yt, x0 + ww * 0.3, yb), 0.01) * fr * 0.25)
        cv.shape(poly([(x0, yt), (x1, yt), (x1 + swk, yt - sk), (x0 + swk, yt - sk)]), '#c8ccd0', bevel=0.002, shadow=0, outline=0.4)
    mt = y1 - h * 0.12
    cv.shape(rect(cx - w * 0.07, mt - h * 0.05, cx + w * 0.07, mt), '#c8ccd2', bevel=0.003, gloss=0.4, shadow=0.2, outline=0.5)
    cv.shape(lattice(cx + sk * 0.2, mt - h * 0.05, h * 0.17, wb=0.12, wt=0.02, n=4, lw=mw(0.008, 0.003)), '#d8dce2', bevel=0, shadow=0.15, outline=0.45, ow=0.004)
    cv.shape(line([(cx + sk * 0.2, mt - h * 0.21), (cx + sk * 0.2, base - h)], mw(0.008, 0.003)), '#d8dce2', bevel=0, shadow=0, outline=0.4)
    glowdot(cv, cx + sk * 0.2, base - h, mw(0.008, 0.003), '#ff4a3a', g=3, strength=0.9)


def _bellas_artes(cv, cx, base, s):
    """A white marble palace with a great tiled dome (Palacio de Bellas Artes, generic)."""
    cv.shape(rect(cx - s * 0.6, base - s * 0.30, cx + s * 0.6, base), '#f0ece0', bevel=0.006, gloss=0.2, shadow=0.3)
    cv.over('#a8a090', rects([(cx - s * 0.55 + i * s * 0.11, base - s * 0.26, cx - s * 0.51 + i * s * 0.11, base - s * 0.04) for i in range(11)]) * 0.6)
    cv.shape(rect(cx - s * 0.22, base - s * 0.42, cx + s * 0.22, base - s * 0.29), '#ece6d6', bevel=0.004, shadow=0.2)
    cv.shape(ell(cx, base - s * 0.42, s * 0.22, s * 0.22) * (YN < base - s * 0.42), '#e8a03a', bevel=s * 0.08, gloss=0.5, shadow=0.2)
    cv.over('#b8601a', lines([((cx + s * 0.22 * math.cos(math.radians(a)), base - s * 0.42), (cx, base - s * 0.64)) for a in (30, 60, 90, 120, 150)], 0.002) * 0.6)
    cv.shape(union(ell(cx, base - s * 0.66, s * 0.05), poly([(cx - s * 0.03, base - s * 0.66), (cx, base - s * 0.76), (cx + s * 0.03, base - s * 0.66)])), '#f2d070', bevel=0.003, gloss=0.6, shadow=0.1)


def hz_torre_latinoamericana():
    cv = Canvas(7205)
    if ICON:
        K.sky(cv, 'dusk', horizon=0.9, clouds=0.25, sun=(0.80, 0.70, 0.06, '#ffd890'))
        cv.shape(rects([(0.08, 0.80, 0.30, 0.95), (0.66, 0.82, 0.92, 0.95)]), '#c06a44', bevel=0.006, shadow=0.2)
        cv.shape(union(ell(0.20, 0.80, 0.06, 0.06) * (YN < 0.80), rect(0.195, 0.72, 0.205, 0.745)), '#e8a03a', bevel=0.02, gloss=0.5, shadow=0.2)
        cv.shape(rect(0.76, 0.74, 0.80, 0.82), '#d89a6a', bevel=0.004, shadow=0.2)
        _torre(cv, 0.50, 0.93, 0.86, 0.22, 0.07)
        cv.shape(band(0.93, 1.05), '#7a4a34', bevel=0.004, shadow=0.2)
        return fin(cv, 'gold', 'gold')
    # --- splash: Mexico City at sunset
    hz = 0.70
    cv.fill(vgrad('#3a3a7a', '#f6b060', 0.0, hz))
    cv.add('#ffd890', blur(ell(1.05, 0.62, 0.2, 0.1), 0.08) * 0.6)
    n = noise(cv.rng, 4, 3)
    cv.over('#ffb890', np.clip((n - 0.55) * 2.4, 0, 1) * 0.35 * (YN < 0.5))
    # faint seismograph traces running across the sky like a heartbeat
    for (y0, a, ph) in ((0.18, 0.025, 0.0), (0.30, 0.018, 1.7)):
        pts = []
        for i, x in enumerate(np.arange(XMIN, XMAX, 0.012)):
            spike = math.exp(-((x - 0.15 - ph * 0.3) % 0.55 - 0.27) ** 2 / 0.0015)
            pts.append((x, y0 + (a * spike * (1 if i % 2 else -1)) + 0.002 * math.sin(x * 40)))
        cv.add('#fff0e0', lines([pts], 0.0025) * 0.35)
    # the volcanoes: Iztaccihuatl (the long ridge) and Popocatepetl (the cone)
    izta = poly(KS.crest([(0.56, hz + 0.01), (0.66, hz - 0.070), (0.715, hz - 0.128), (0.755, hz - 0.118), (0.815, hz - 0.196), (0.855, hz - 0.178), (0.915, hz - 0.180), (0.965, hz - 0.128),
                          (1.03, hz - 0.095), (1.12, hz + 0.01)], 5, rough=0.13), soft=1.0)
    cv.over(vgrad('#8d82b6', '#c39aa6', hz - 0.21, hz), izta)
    KS.rock_face(cv, izta, 5, snow=hz - 0.158, ribs=1.35)
    popo = KS.volcano(cv, 1.135, hz + 0.01, 0.300, 0.66, '#8c80b4', snow=hz - 0.178, seed=5, crater=0.075, hollow=1.28, haze=0.60, hazec='#d8a2a2')
    keep, cv.rng = cv.rng, np.random.default_rng(72051)
    K.puff(cv, 1.150, hz - 0.305, 0.020, n=6, col='#ecd2c4', drift=(0.034, -0.012), a=0.75)
    cv.rng = keep
    cv.add('#ffb070', inter(union(izta, popo), band(0, hz - 0.13)) * 0.15)
    cv.over('#d8a8a8', band(hz - 0.08, hz + 0.02) * 0.55)
    # the old centre: rows of low colonial houses, domes and bell towers
    for row in range(3):
        yb = hz + 0.03 + row * 0.045
        x = XMIN - 0.05
        while x < XMAX + 0.05:
            w = 0.05 + 0.06 * cv.rng.random()
            hgt = 0.035 + 0.04 * cv.rng.random()
            c = mix('#c87a52', '#f0d0a0', cv.rng.random())
            hm = rect(x, yb - hgt, x + w, yb + 0.06)
            cv.shape(hm, c, bevel=0.004, gloss=0.15, shadow=0.2, outline=0.45)
            cv.over(darken(c, 0.55), rects([(x + w * f, yb - hgt + 0.012, x + w * f + 0.008, yb - hgt + 0.026) for f in (0.2, 0.5, 0.75)]) * 0.8)
            cv.over('#ffd890', hm * 0.08 * (1 + row))
            x += w
    for (x, y, r) in ((-0.12, 0.70, 0.035), (0.10, 0.71, 0.03), (0.86, 0.71, 0.03), (1.12, 0.69, 0.04)):
        cv.shape(rect(x - r * 0.9, y, x + r * 0.9, y + 0.05), '#e0c8a0', bevel=0.004, shadow=0.2)
        cv.shape(ell(x, y, r, r) * (YN < y), '#d8a050', bevel=r * 0.4, gloss=0.4, shadow=0.15)
        cv.shape(rect(x + r * 1.1, y - r * 1.6, x + r * 1.6, y + 0.05), '#e0c8a0', bevel=0.003, shadow=0.15)
    _bellas_artes(cv, 0.18, 0.80, 0.34)
    # the tower
    _torre(cv, 0.58, 0.84, 0.80, 0.15, 0.05, sky_hi='#f6b060')
    # the green Alameda in front
    for i in range(22):
        x = XMIN + 0.02 + (0.48 - XMIN) * cv.rng.random()
        canopy(cv, x, 0.86 + 0.06 * cv.rng.random(), 0.04 + 0.03 * cv.rng.random(), '#3e7a34', n=6)
    cv.shape(band(0.86, 1.05) * (XN > 0.48), '#6a4a3a', bevel=0.004, shadow=0.2)
    x = 0.66
    while x < XMAX + 0.05:
        w = 0.07 + 0.06 * cv.rng.random()
        c = mix('#b86a46', '#e8c090', cv.rng.random())
        top_ = 0.80 + 0.03 * cv.rng.random()
        cv.shape(rect(x, top_, x + w, 0.90), c, bevel=0.004, gloss=0.15, shadow=0.25, outline=0.45)
        cv.over(darken(c, 0.55), rects([(x + w * f, top_ + 0.015, x + w * f + 0.012, top_ + 0.035) for f in (0.15, 0.45, 0.75)]) * 0.8)
        x += w
    rg = np.random.default_rng(72052)                     # the nearest streets: larger houses, the first lamps behind the windows
    for row, (yt, yb) in enumerate(((0.872, 0.965), (0.942, 1.06))):
        x = 0.495 + 0.02 * row
        while x < XMAX + 0.05:
            w = 0.10 + 0.035 * row + 0.055 * rg.random()
            c = mix(('#9a5238', '#b5764c', '#c79a6a', '#8a5a52')[int(rg.integers(4))], '#e8c49a', 0.45 * rg.random())
            t_ = yt + 0.022 * rg.random()
            cv.shape(rect(x, t_, x + w, yb + 0.02), c, bevel=0.005, gloss=0.12, shadow=0.35, outline=0.5)
            cv.shape(rect(x - 0.005, t_ - 0.006, x + w + 0.005, t_ + 0.007), lighten(c, 0.16), bevel=0.003, shadow=0.25, outline=0.4)
            n_ = max(2, int(w / 0.036))
            lit = rg.random(n_) < 0.4
            wins = [(x + w * (k + 0.5) / n_ - 0.0085, t_ + 0.024, x + w * (k + 0.5) / n_ + 0.0085, t_ + 0.054) for k in range(n_)]
            cv.over(darken(c, 0.62), rects(wins) * 0.92)
            on = [q for q, l in zip(wins, lit) if l]
            if on:
                cv.over('#ffd07a', rects(on) * 0.92)
                cv.glow(rects(on), '#ffb050', 0.010, 0.5)
            cv.over(lighten(c, 0.25), rects([(a - 0.004, d, b + 0.004, d + 0.004) for a, _, b, d in wins]) * 0.8)
            x += w
    return fin(cv, 'gold', 'gold')


def _bridge_drawing(cx, cy, s, w):
    """Ink lines of a stone bridge elevation with three flat segmental arches (mask)."""
    m = Z()
    x0, x1 = cx - s * 0.5, cx + s * 0.5
    deck = cy - s * 0.10
    m = union(m, lines([((x0, deck), (x1, deck)), ((x0, deck + s * 0.04), (x1, deck + s * 0.04)), ((x0, deck), (x0, cy + s * 0.12)), ((x1, deck), (x1, cy + s * 0.12))], w))
    span = s / 3.0
    for i in range(3):
        a = x0 + span * i + s * 0.03
        b = x0 + span * (i + 1) - s * 0.03
        c_ = (a + b) / 2
        hw = (b - a) / 2
        pts = [(c_ + hw * math.cos(math.radians(t)), cy + s * 0.12 - s * 0.14 * math.sin(math.radians(t)) ** 0.7) for t in range(0, 181, 10)]
        m = union(m, lines([pts], w))
        m = union(m, lines([((a, cy + s * 0.12), (a, cy + s * 0.2)), ((b, cy + s * 0.12), (b, cy + s * 0.2))], w))
    for k in range(3):
        y = cy + s * 0.22 + k * s * 0.05
        m = union(m, lines([[(x, y + s * 0.01 * math.sin(x * 60)) for x in np.linspace(x0 - s * 0.05, x1 + s * 0.05, 30)]], w * 0.7))
    return m


def hz_ecole_des_ponts():
    cv = Canvas(7206)
    if ICON:
        K.interior(cv, '#1a2234', '#3e4e6e', 0.5, 0.5)
        ang = 8
        paper = rot(union(rect(0.12, 0.16, 0.88, 0.84), Z()), ang, 0.5, 0.5)
        cv.shape(paper, '#f2e8cc', bevel=0.01, gloss=0.1, shadow=0.45)
        texture(cv, paper, 0.06, 24)
        ink = rot(_bridge_drawing(0.5, 0.46, 0.62, 0.014), ang, 0.5, 0.5)
        cv.over('#1c2c5a', ink * paper * 0.95)
        cv.over('#1c2c5a', rot(arc(0.5, 0.60, 0.20, 0.20, 200, 340, 0.006), ang, 0.5, 0.5) * 0.5)
        # brass dividers lying across the sheet
        hx, hy = 0.66, 0.24
        legs = union(poly([(hx - 0.022, hy), (hx + 0.012, hy + 0.01), (0.46, 0.80), (0.445, 0.79)]),
                     poly([(hx - 0.01, hy + 0.01), (hx + 0.024, hy), (0.83, 0.74), (0.815, 0.755)]))
        cv.shape(legs, '#d6a840', bevel=0.012, gloss=0.7, shadow=0.45)
        cv.shape(union(line([(0.455, 0.765), (0.446, 0.80)], 0.01), line([(0.818, 0.725), (0.828, 0.752)], 0.01)), '#c8d0d8', bevel=0.003, gloss=0.6, shadow=0, outline=0.5)
        cv.shape(ell(hx, hy, 0.04), '#e8bc50', bevel=0.014, gloss=0.8, shadow=0.3)
        cv.shape(ell(hx, hy, 0.012), '#7a5a1c', bevel=0.004, shadow=0, outline=0.4)
        cv.shape(line([(hx, hy - 0.04), (hx - 0.01, hy - 0.10)], 0.018), '#d6a840', bevel=0.006, gloss=0.6, shadow=0.3)
        return fin(cv, 'silver', 'silver')
    # --- splash: the drawing hall in Paris, 1750s
    fl = 0.78
    cv.fill(vgrad('#efe2c4', '#d8c49c', 0.0, fl))
    pil = rects([(x, 0.06, x + 0.05, fl) for x in (-0.22, 0.12, 0.62)])
    cv.shape(pil, '#f4ead2', bevel=0.01, gloss=0.2, shadow=0.25)
    cv.shape(band(0.0, 0.06), '#e2d0a8', bevel=0.01, shadow=0.3)
    cv.over('#c8b088', lines([((a, 0.30), (b, 0.30)) for (a, b) in ((-0.17, 0.12), (0.17, 0.62))] + [((a, 0.60), (b, 0.60)) for (a, b) in ((-0.17, 0.12), (0.17, 0.62))], 0.004) * 0.7)
    # plans of bridges and canals pinned on the wall
    for (a, t, b, bt, kind) in ((-0.15, 0.10, 0.06, 0.27, 'b'), (0.19, 0.09, 0.40, 0.26, 'c'), (0.43, 0.11, 0.58, 0.25, 'b')):
        sh = rect(a, t, b, bt)
        cv.shape(rect(a - 0.008, t - 0.008, b + 0.008, bt + 0.008), '#6a4a2a', bevel=0.004, shadow=0.3, outline=0.4)
        cv.shape(sh, '#f6eed6', bevel=0.003, shadow=0, outline=0.3)
        if kind == 'b':
            cv.over('#1c2c5a', _bridge_drawing((a + b) / 2, (t + bt) / 2 - 0.01, (b - a) * 0.8, 0.0025) * sh * 0.85)
        else:
            cx_, cy_ = (a + b) / 2, (t + bt) / 2
            cv.over('#1c2c5a', union(lines([((a + 0.02, cy_ - 0.02), (b - 0.02, cy_ - 0.05)), ((a + 0.02, cy_ + 0.02), (b - 0.02, cy_ - 0.01))], 0.0025),
                                     ring(cx_, cy_ - 0.02, 0.05, 0.025, 0.0025), lines([((cx_ - 0.03, cy_ - 0.045), (cx_ - 0.03, cy_ + 0.005)), ((cx_ + 0.03, cy_ - 0.045), (cx_ + 0.03, cy_ + 0.005))], 0.0025)) * sh * 0.85)
    # the tall window with the Seine beyond
    wx0, wx1, wy0, wy1 = 0.76, 1.10, 0.10, 0.70
    wm = union(rect(wx0, wy0 + 0.17, wx1, wy1), ell((wx0 + wx1) / 2, wy0 + 0.17, (wx1 - wx0) / 2, 0.17) * (YN < wy0 + 0.17))
    cv.shape(union(rect(wx0 - 0.025, wy0 + 0.17, wx1 + 0.025, wy1 + 0.02), ell((wx0 + wx1) / 2, wy0 + 0.17, (wx1 - wx0) / 2 + 0.025, 0.195) * (YN < wy0 + 0.17)),
             '#f6eed8', bevel=0.012, shadow=0.3)
    cv.over(vgrad('#6aa8e0', '#e8eef0', wy0, 0.46), wm)
    cv.over('#c8c0a8', rect(wx0, 0.42, wx1, 0.48) * wm)
    cv.over('#7a8a9a', rects([(wx0 + 0.02 + 0.05 * i, 0.395 - 0.02 * (i % 2), wx0 + 0.06 + 0.05 * i, 0.43) for i in range(6)]) * wm * 0.8)
    cv.over(vgrad('#5a8ab8', '#2a5a88', 0.48, wy1), rect(wx0, 0.48, wx1, wy1) * wm)
    cv.over('#d8cca8', (rect(wx0, 0.50, wx1, 0.53) - union(*[ell(wx0 + 0.04 + 0.08 * i, 0.535, 0.03, 0.02) for i in range(4)])).clip(0, 1) * wm)
    cv.shape(lines([(((wx0 + wx1) / 2, wy0), ((wx0 + wx1) / 2, wy1))] + [((wx0, y), (wx1, y)) for y in (0.30, 0.50)], 0.008) * blur(wm, 0.003), '#e8dcc0', bevel=0, shadow=0, outline=0.3)
    # warm light falling into the room
    cv.add('#ffe0a0', blur(poly([(wx0, 0.12), (wx1, 0.30), (0.60, 1.0), (0.05, 1.0)]), 0.05) * 0.18)
    # parquet floor
    fm = band(fl, 1.05)
    cv.over(vgrad('#8a5a34', '#5a3820', fl, 1.0), fm)
    cv.over('#3a2414', lines([((0.5 + (x - 0.5) * 0.3, fl), (x, 1.05)) for x in np.arange(-0.8, 1.9, 0.09)], 0.002) * fm * 0.6)

    def table(x0, x1, ty, legs=True):
        cv.shape(rect(x0, ty, x1, ty + 0.025), '#6a3e22', bevel=0.006, gloss=0.3, shadow=0.35)
        if legs:
            cv.shape(rects([(x0 + 0.02, ty + 0.025, x0 + 0.035, ty + 0.17), (x1 - 0.035, ty + 0.025, x1 - 0.02, ty + 0.17)]), '#4a2a16', bevel=0.004, shadow=0.3)
        cv.shape(poly([(x0, ty), (x1, ty), (x1 - 0.03, ty - 0.035), (x0 + 0.03, ty - 0.035)]), '#7a4a2a', bevel=0.004, shadow=0, outline=0.4)

    # left table: engineers bending over plans
    table(-0.24, 0.20, 0.74)
    for (a, b) in ((-0.20, -0.05), (0.0, 0.16)):
        sh = poly([(a, 0.738), (b, 0.738), (b - 0.02, 0.712), (a + 0.02, 0.712)])
        cv.shape(sh, '#f4ecd4', bevel=0.002, shadow=0.2, outline=0.4)
        cv.over('#1c2c5a', lines([((a + 0.02, 0.726), (b - 0.02, 0.726)), ((a + 0.03, 0.72), (b - 0.04, 0.72))], 0.002) * sh * 0.8)
    human(cv, -0.12, 0.98, 0.42, d=1, body='#4a3a6a', legs='#2a2a34', skin='#e0b898', wig='#f0ece4', arm=(110, 60), arm2=(90, 40), lean=0.55)
    human(cv, 0.10, 0.99, 0.43, d=-1, body='#6a2a2a', legs='#2a2a2a', skin='#d8ac88', wig='#e8e4dc', arm=(120, 80), arm2=None, lean=0.5)
    # centre table with the model of a flat-arched stone bridge
    table(0.26, 0.74, 0.70)
    mb = 0.665
    model = rect(0.32, mb - 0.07, 0.68, mb + 0.002)
    holes = Z()
    for i in range(3):
        c_ = 0.32 + 0.06 + 0.12 * i
        holes = union(holes, union(ell(c_, mb, 0.05, 0.035) * (YN < mb + 0.01), rect(c_ - 0.05, mb - 0.001, c_ + 0.05, mb + 0.01)))
    cv.shape(sub(model, holes), '#e6dcc4', bevel=0.006, gloss=0.3, shadow=0.35)
    cv.shape(rect(0.315, mb - 0.08, 0.685, mb - 0.068), '#d4c8ac', bevel=0.003, shadow=0.15)
    cv.shape(rect(0.30, mb + 0.0, 0.70, mb + 0.03), '#5a8ab8', bevel=0.004, gloss=0.4, shadow=0, outline=0.4)
    human(cv, 0.38, 0.99, 0.44, d=1, body='#2a4a3a', legs='#2a2a2a', skin='#e2bc9a', wig='#f4f0ea', arm=(100, 70), arm2=(60, 30), lean=0.25)
    # the director pointing at the model
    human(cv, 0.84, 1.0, 0.50, d=-1, body='#1c2c5a', legs='#1a1a24', skin='#dcb08c', wig='#f4f0ea', arm=(95, 92), arm2=(10, 40), lean=0.05)
    return fin(cv, 'silver', 'silver')


ICONS = {
    'hz_tech_brickmaking': hz_tech_brickmaking,
    'hz_tech_lime_mortar': hz_tech_lime_mortar,
    'hz_tech_the_arch': hz_tech_the_arch,
    'hz_tech_qanats': hz_tech_qanats,
    'hz_tech_canal_locks': hz_tech_canal_locks,
    'hz_tech_elevators': hz_tech_elevators,
    'hz_tech_earthquake_engineering': hz_tech_earthquake_engineering,
    'hz_covered_drains': hz_covered_drains,
    'hz_lime_kiln': hz_lime_kiln,
    'hz_plasterers_workshop': hz_plasterers_workshop,
    'hz_vault_builders_yard': hz_vault_builders_yard,
    'hz_qanat_channel': hz_qanat_channel,
    'hz_stepwell': hz_stepwell,
    'hz_canal_basin': hz_canal_basin,
    'hz_grain_elevator': hz_grain_elevator,
    'hz_shake_table_laboratory': hz_shake_table_laboratory,
    'hz_cloaca_maxima': hz_cloaca_maxima,
    'hz_qanat_of_gonabad': hz_qanat_of_gonabad,
    'hz_canal_du_midi': hz_canal_du_midi,
    'hz_home_insurance_building': hz_home_insurance_building,
    'hz_torre_latinoamericana': hz_torre_latinoamericana,
    'hz_ecole_des_ponts': hz_ecole_des_ponts,
}

if __name__ == '__main__':
    from sheet import run
    run('icons_r7_ta', 'r7_ta_raw_' + MODE, procs=6)
